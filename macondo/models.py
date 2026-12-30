"""Turns the game's block-state and model JSON into flat quad tables for the ray tracer.

Every state becomes one or more alternatives (random variants); an alternative is a run of quads.
A quad is origin + s*U + t*V with texture coordinates uv0 + s*uvU + t*uvV (texture pixels).
"""
import json
import math
import os
import pickle

import numpy as np
from PIL import Image

from . import blocks as bl

A = os.path.join(bl.ASSETS, 'assets', 'minecraft')
CACHE = os.path.join(bl.ASSETS, 'baked_v9.pkl')

DIRS = {'down': 0, 'up': 1, 'north': 2, 'south': 3, 'west': 4, 'east': 5}
NORMALS = np.array([[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]], float)

# tint kinds
NONE, GRASS, FOLIAGE, WATER_T, FIXED = 0, 1, 2, 3, 4
FIXED_TINT = {'spruce_leaves': 0x619961, 'birch_leaves': 0x80A755, 'lily_pad': 0x208030, 'leaf_litter': 0xA6743C, 'redstone_wire': 0xC01008,
              'attached_melon_stem': 0xE0C71C, 'attached_pumpkin_stem': 0xE0C71C, 'melon_stem': 0x9FD01C, 'pumpkin_stem': 0x9FD01C}
GRASS_TINTED = {'grass_block', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'potted_fern', 'sugar_cane', 'bush',
                'pink_petals', 'wildflowers'}


class Textures:
    def __init__(self):
        self.ids, self.data, self.off, self.wh, self.alpha = {}, [], [], [], []
        self.n = 0

    def get(self, name):
        name = name.split(':', 1)[-1]
        if name in self.ids: return self.ids[name]
        p = os.path.join(A, 'textures', name + '.png')
        im = np.array(Image.open(p).convert('RGBA')) if os.path.exists(p) else np.tile(np.array([255, 0, 255, 255], np.uint8), (16, 16, 1))
        h, w = im.shape[:2]
        if h > w and h % w == 0 and name.startswith('block/'): im = im[:w]; h = w       # first animation frame
        i = len(self.off)
        self.ids[name] = i
        self.off.append(self.n); self.wh.append((w, h)); self.n += w * h
        self.data.append(im.reshape(-1, 4))
        a = im[..., 3]
        self.alpha.append(0 if a.min() == 255 else (2 if ((a > 20) & (a < 235)).mean() > .2 else 1))   # 0 opaque 1 cutout 2 translucent
        return i


def _load(name, memo={}):
    name = name.split(':', 1)[-1]
    if name in memo: return memo[name]
    p = os.path.join(A, 'models', name + '.json')
    m = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    tex, el = {}, None
    if m.get('parent') and not m['parent'].startswith('builtin'):
        ptex, el = _load(m['parent']); tex.update(ptex)
    for k, v in m.get('textures', {}).items(): tex[k] = v['sprite'] if isinstance(v, dict) else v
    if 'elements' in m: el = m['elements']
    memo[name] = (tex, el)
    return memo[name]


def _tex(tex, ref):
    for _ in range(12):
        if not ref.startswith('#'): return tex[ref] if ref in tex else ref
        ref = tex.get(ref[1:], 'block/missing')
    return ref


def _rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]),
            'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def _face(d, a, b):
    """top-left corner, U, V of face d of box a..b, and its default uv (u0, v0, u1, v1)."""
    x1, y1, z1 = a; x2, y2, z2 = b
    dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
    if d == 'north': return (x2, y2, z1), (-dx, 0, 0), (0, -dy, 0), (16 - x2, 16 - y2, 16 - x1, 16 - y1)
    if d == 'south': return (x1, y2, z2), (dx, 0, 0), (0, -dy, 0), (x1, 16 - y2, x2, 16 - y1)
    if d == 'west': return (x1, y2, z1), (0, 0, dz), (0, -dy, 0), (z1, 16 - y2, z2, 16 - y1)
    if d == 'east': return (x2, y2, z2), (0, 0, -dz), (0, -dy, 0), (16 - z2, 16 - y2, 16 - z1, 16 - y1)
    if d == 'up': return (x1, y2, z1), (dx, 0, 0), (0, 0, dz), (x1, z1, x2, z2)
    return (x1, y1, z2), (dx, 0, 0), (0, 0, -dz), (x1, 16 - z2, x2, 16 - z1)


def quads_of(elements, tex, T, xr=0, yr=0, uvlock=False, tintf=None, zr=0):
    out = []
    R = _rot('y', -yr) @ _rot('x', -xr) @ _rot('z', -zr)
    for e in elements or []:
        a, b = np.array(e['from'], float), np.array(e['to'], float)
        er, eo = None, None
        if 'rotation' in e:
            r = e['rotation']; eo = np.array(r.get('origin', [8, 8, 8]), float)
            if 'axis' in r:
                er = _rot(r['axis'], r['angle'])
                if r.get('rescale'):
                    k = 1 / max(abs(math.cos(math.radians(r['angle']))), 1e-3); sc = np.array([k, k, k]); sc['xyz'.index(r['axis'])] = 1
                    er = er @ np.diag(sc)
            else: er = _rot('z', r.get('z', 0)) @ _rot('y', r.get('y', 0)) @ _rot('x', r.get('x', 0))
        for d, f in e['faces'].items():
            p, u, v, uv = _face(d, a, b)
            p, u, v = np.array(p, float), np.array(u, float), np.array(v, float)
            nrm = NORMALS[DIRS[d]]
            if er is not None: p = er @ (p - eo) + eo; u, v, nrm = er @ u, er @ v, er @ nrm
            p = R @ (p - 8) + 8; u, v, nrm = R @ u, R @ v, R @ nrm
            uv = f.get('uv', uv)
            c = [(uv[0], uv[1]), (uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1])]        # TL BL BR TR
            k = f.get('rotation', 0) // 90
            tl, bl_, tr = c[k % 4], c[(1 + k) % 4], c[(3 + k) % 4]
            uv0, uvu, uvv = np.array(tl, float), np.array(tr, float) - tl, np.array(bl_, float) - tl
            ax = int(np.argmax(np.abs(nrm)))
            if uvlock and er is None:                       # texture stays aligned with the world
                nd = 'xyz'[ax] + ('+' if nrm[ax] > 0 else '-')
                pm = {'y+': (lambda q: (q[0], q[2])), 'y-': (lambda q: (q[0], 16 - q[2])), 'z-': (lambda q: (16 - q[0], 16 - q[1])),
                      'z+': (lambda q: (q[0], 16 - q[1])), 'x-': (lambda q: (q[2], 16 - q[1])), 'x+': (lambda q: (16 - q[2], 16 - q[1]))}[nd]
                uv0 = np.array(pm(p)); uvu = np.array(pm(p + u)) - uv0; uvv = np.array(pm(p + v)) - uv0
            t = T.get(_tex(tex, f['texture']))
            w, h = T.wh[t]
            s = np.array([w / 16, h / 16])
            cull = -1
            if 'cullface' in f:
                n2 = R @ NORMALS[DIRS[f['cullface']]] if f['cullface'] in DIRS else None
                if n2 is not None: cull = int(np.argmax(NORMALS @ n2))
            tint = tintf(f.get('tintindex', -1)) if tintf else NONE
            out.append((p / 16, u / 16, v / 16, nrm / (np.linalg.norm(nrm) + 1e-9), uv0 * s, uvu * s, uvv * s, t, tint, cull, e.get('shade', True), e.get('light_emission', 0)))
    return out


def _box(a, b, t, uv=None, faces='down up north south west east'):
    """A box element with one texture key or a per-face dict."""
    fs = {}
    for f in faces.split():
        fs[f] = {'texture': t[f] if isinstance(t, dict) else t}
        if uv and f in uv: fs[f]['uv'] = uv[f]
    return {'from': list(a), 'to': list(b), 'faces': fs}


_SIGN_YR = {'north': 180, 'south': 0, 'west': 90, 'east': 270}
_FACE_YR = {'north': 0, 'east': 90, 'south': 180, 'west': 270}


def special(name, p):
    """Hand-made stand-ins for blocks the game draws with block-entity renderers. Returns (elements, y rotation, free angle)."""
    if name.endswith('chest') and name != 'chest_minecart':
        k = {'trapped_chest': 'trapped', 'ender_chest': 'ender', 'copper_chest': 'copper'}.get(name.replace('waxed_', ''), 'normal')
        if 'copper' in name: k = {'copper_chest': 'copper', 'exposed_copper_chest': 'copper_exposed', 'weathered_copper_chest': 'copper_weathered', 'oxidized_copper_chest': 'copper_oxidized'}[name.replace('waxed_', '')]
        x0, x1 = 1, 15
        if p.get('type') == 'left': x1 = 16
        if p.get('type') == 'right': x0 = 0
        t = f'entity/chest/{k}'
        q = 16 / 64
        uv = {'up': [14*q, 0, 28*q, 14*q], 'down': [28*q, 0, 42*q, 14*q], 'north': [14*q, 14*q, 28*q, 19*q], 'south': [42*q, 14*q, 56*q, 19*q], 'west': [0, 14*q, 14*q, 19*q], 'east': [28*q, 14*q, 42*q, 19*q]}
        uv2 = {'up': [14*q, 19*q, 28*q, 33*q], 'down': [28*q, 19*q, 42*q, 33*q], 'north': [14*q, 33*q, 28*q, 43*q], 'south': [42*q, 33*q, 56*q, 43*q], 'west': [0, 33*q, 14*q, 43*q], 'east': [28*q, 33*q, 42*q, 43*q]}
        return [_box((x0, 9, 1), (x1, 14, 15), t, uv), _box((x0, 0, 1), (x1, 10, 15), t, uv2), _box((7, 7, 0), (9, 11, 1), 'block/iron_block')], _FACE_YR[p['facing']], 0
    if name.endswith('_wall_hanging_sign') or name.endswith('_hanging_sign'):
        w = name.replace('_wall_hanging_sign', '').replace('_hanging_sign', '')
        pl = 'block/bamboo_planks' if w == 'bamboo' else f'block/{w}_planks'
        el = [_box((1, 0, 7), (15, 10, 9), pl), _box((2.5, 10, 7.8), (4, 16, 8.2), 'block/iron_chain'), _box((12, 10, 7.8), (13.5, 16, 8.2), 'block/iron_chain')]
        if 'wall' in name: el.append(_box((0, 14, 6), (16, 16, 10), pl)); return el, _FACE_YR[p['facing']], 0
        return el, 0, int(p['rotation']) * 22.5
    if name.endswith('_wall_sign'):
        w = name[:-10]; return [_box((0, 4.3, 14.3), (16, 12.3, 16), f'block/{w}_planks')], _FACE_YR[p['facing']], 0
    if name.endswith('_sign'):
        w = name[:-5]
        return [_box((0, 9.3, 7.2), (16, 17.3, 8.8), f'block/{w}_planks'), _box((7.2, 0, 7.2), (8.8, 9.3, 8.8), f'block/{w}_log')], 0, int(p['rotation']) * 22.5
    if name.endswith('_bed'):
        c = name[:-4]; wool = f'block/{c}_wool'
        el = [_box((0, 3, 0), (16, 9, 16), {'up': wool, 'down': 'block/oak_planks', 'north': wool, 'south': wool, 'west': wool, 'east': wool})]
        if p['part'] == 'head': el += [_box((1, 9, 1), (15, 10.2, 8), 'block/white_wool'), _box((0, 0, 0), (3, 3, 3), 'block/oak_planks'), _box((13, 0, 0), (16, 3, 3), 'block/oak_planks')]
        else: el += [_box((0, 0, 13), (3, 3, 16), 'block/oak_planks'), _box((13, 0, 13), (16, 3, 16), 'block/oak_planks')]
        return el, _FACE_YR[p['facing']], 0
    if name.endswith('_wall_banner'):
        w = f'block/{name[:-12]}_wool'; return [_box((1, -14, 14), (15, 13, 14.6), w), _box((0, 12.5, 13.6), (16, 14, 15.2), 'block/oak_planks')], _FACE_YR[p['facing']], 0
    if name.endswith('_banner'):
        w = f'block/{name[:-7]}_wool'; return [_box((1, 2, 9), (15, 29, 9.6), w), _box((7.3, 0, 7.3), (8.7, 28, 8.7), 'block/oak_planks'), _box((0, 28, 7.3), (16, 29.4, 8.7), 'block/oak_planks')], 0, int(p['rotation']) * 22.5
    if name.endswith('_wall_head') or name.endswith('_wall_skull'):
        return [_box((4, 4, 8), (12, 12, 16), 'block/bone_block_side')], _FACE_YR[p['facing']], 0
    if name.endswith('_head') or name.endswith('_skull'):
        return [_box((4, 0, 4), (12, 8, 12), 'block/bone_block_side')], 0, int(p.get('rotation', 0)) * 22.5
    if name == 'decorated_pot':
        t = 'block/terracotta'; return [_box((1, 0, 1), (15, 16, 15), t), _box((4.5, 16, 4.5), (11.5, 20, 11.5), t)], 0, 0
    if name.endswith('shulker_box'):
        t = f'block/{name}'; return [_box((0, 0, 0), (16, 16, 16), t)], 0, 0
    if name == 'bell':
        return [_box((5, 6, 5), (11, 13, 11), 'block/gold_block'), _box((4, 4, 4), (12, 6, 12), 'block/gold_block')], 0, 0
    if name.endswith('copper_golem_statue'):
        t = {'copper_golem_statue': 'copper_block', 'exposed_copper_golem_statue': 'exposed_copper', 'weathered_copper_golem_statue': 'weathered_copper', 'oxidized_copper_golem_statue': 'oxidized_copper'}[name.replace('waxed_', '')]
        t = 'block/' + t; return [_box((5, 0, 6), (11, 4, 10), t), _box((4, 4, 5), (12, 9, 11), t), _box((4, 9, 3), (12, 14, 12), t), _box((7.2, 14, 7.2), (8.8, 18, 8.8), t)], _FACE_YR[p['facing']], 0
    if name == 'conduit': return [_box((5, 5, 5), (11, 11, 11), 'block/conduit')], 0, 0
    return None


def bake():
    if os.path.exists(CACHE): return pickle.load(open(CACHE, 'rb'))
    T = Textures()
    n = bl.STATE_COUNT
    alts = [[] for _ in range(n)]
    seen = {}
    for sid in range(n):
        name = bl.STATE_NAME[sid]
        if not name or bl.IS_AIR[sid]: continue
        p = bl.STATE_PROPS[sid]

        def tintf(i, name=name, p=p):
            if name in FIXED_TINT and (i >= 0 or name == 'redstone_wire'):
                c = FIXED_TINT[name]
                if name == 'redstone_wire':
                    k = int(p['power']) / 15; r = k * .6 + (.4 if k > 0 else .3); g = max(0, k * k * .7 - .5); b = max(0, k * k * .6 - .7)
                    c = (int(r * 255) << 16) | (int(g * 255) << 8) | int(b * 255)
                return FIXED + c
            if i < 0: return NONE
            if name in GRASS_TINTED: return GRASS
            if name in ('cherry_leaves', 'pale_oak_leaves', 'azalea_leaves', 'flowering_azalea_leaves'): return NONE
            return FOLIAGE
        sp = special(name, p)
        if sp:
            el, yr, free = sp
            if free:
                for e in el: e['rotation'] = {'origin': [8, 8, 8], 'axis': 'y', 'angle': -free}
            alts[sid] = [quads_of(el, {}, T, 0, yr)]
            continue
        bs = json.load(open(os.path.join(A, 'blockstates', name + '.json'), encoding='utf-8')) if name not in seen else seen[name]
        seen[name] = bs

        def model_quads(v):
            tex, el = _load(v['model'])
            return quads_of(el, tex, T, v.get('x', 0), v.get('y', 0), v.get('uvlock', False), tintf, v.get('z', 0))
        if 'variants' in bs:
            for key, v in bs['variants'].items():
                if all(p.get(a) == b for a, b in (kv.split('=') for kv in key.split(',') if kv)):
                    vs = v if isinstance(v, list) else [v]
                    alts[sid] = [model_quads(x) for x in vs[:8]]
                    break
        else:
            def ok(w):
                if 'OR' in w: return any(ok(x) for x in w['OR'])
                if 'AND' in w: return all(ok(x) for x in w['AND'])
                return all((p.get(a) not in str(b)[1:].split('|')) if str(b).startswith('!') else (p.get(a) in str(b).lower().split('|')) for a, b in w.items())
            qs = []
            for part in bs['multipart']:
                if 'when' not in part or ok(part['when']):
                    v = part['apply']; qs += model_quads(v[0] if isinstance(v, list) else v)
            alts[sid] = [qs]

    # flatten
    qf, qi, astart, acount = [], [], [], []
    st_alt0 = np.zeros(n, np.int32); st_altn = np.zeros(n, np.int32)
    klass = np.zeros(n, np.uint8)              # 0 air, 1 opaque full cube, 2 general, 3 water, 4 lava
    facealt = []                               # per alternative: quad index for each of the six sides
    fullface = np.zeros((n, 6), bool)          # is this side of the block a complete 16x16 opaque face
    for sid in range(n):
        name = bl.STATE_NAME[sid]
        if not name or bl.IS_AIR[sid]: continue
        if name in ('water', 'bubble_column'): klass[sid] = 3; continue
        if name == 'lava': klass[sid] = 4; continue
        klass[sid] = 2
        st_alt0[sid] = len(astart); st_altn[sid] = max(1, len(alts[sid]))
        for ai, qs in enumerate(alts[sid] or [[]]):
            astart.append(len(qf)); acount.append(len(qs))
            faces = {}
            for q in qs:
                (o, u, v, nr, uv0, uvu, uvv, t, tint, cull, shade, emi) = q
                nd = int(np.argmax(NORMALS @ nr))
                ax = nd // 2 if False else [1, 1, 2, 2, 0, 0][nd]
                side = nd in (1, 3, 5)
                full = abs(NORMALS[nd] @ nr) > .999 and abs(o[ax] - (1 if side else 0)) < 1e-6 and abs(np.linalg.norm(u) - 1) < 1e-6 and abs(np.linalg.norm(v) - 1) < 1e-6
                if full and T.alpha[t] == 0:
                    fullface[sid, nd] = True
                    faces.setdefault(nd, []).append(len(qf))
                qf.append(np.concatenate([o, u, v, nr, uv0, uvu, uvv]))
                qi.append((t, tint, cull, 1 if shade else 0, emi, T.alpha[t]))
            facealt.append([faces.get(d, [0])[0] for d in range(6)])
            if ai == 0 and len(qs) == 6 and len(faces) == 6: klass[sid] = 1
    facequad = np.array(facealt, np.int32)
    out = dict(qf=np.array(qf, np.float32), qi=np.array(qi, np.int32), astart=np.array(astart, np.int32), acount=np.array(acount, np.int32),
               st_alt0=st_alt0, st_altn=st_altn, klass=klass, facequad=facequad, fullface=fullface,
               tdata=np.concatenate(T.data).astype(np.uint8), toff=np.array(T.off, np.int64), twh=np.array(T.wh, np.int32), tex_ids=T.ids)
    pickle.dump(out, open(CACHE, 'wb'))
    return out


# --------------------------------------------------------------- light properties
def light_tables(baked):
    """emission 0..15, and opacity class: 0 clear, 1 dims by one, 2 lit but does not pass light on, 3 blocks light."""
    n = bl.STATE_COUNT
    em = np.zeros(n, np.uint8); op = np.zeros(n, np.uint8)
    flat = {'glowstone': 15, 'sea_lantern': 15, 'shroomlight': 15, 'lantern': 15, 'soul_lantern': 10, 'torch': 14, 'wall_torch': 14, 'soul_torch': 10,
            'soul_wall_torch': 10, 'end_rod': 14, 'jack_o_lantern': 15, 'lava': 15, 'fire': 15, 'soul_fire': 10, 'ochre_froglight': 15, 'verdant_froglight': 15,
            'pearlescent_froglight': 15, 'glow_lichen': 7, 'crying_obsidian': 10, 'beacon': 15, 'magma_block': 3, 'enchanting_table': 7, 'brewing_stand': 1,
            'amethyst_cluster': 5, 'large_amethyst_bud': 4, 'medium_amethyst_bud': 2, 'conduit': 15, 'copper_torch': 14, 'copper_wall_torch': 14, 'firefly_bush': 2,
            'lava_cauldron': 15, 'ender_chest': 7}
    for i in range(n):
        name, p = bl.STATE_NAME[i], bl.STATE_PROPS[i]
        if not name: continue
        if name in flat: em[i] = flat[name]
        elif name.endswith('copper_lantern'): em[i] = 15
        elif name in ('campfire', 'soul_campfire') and p['lit'] == 'true': em[i] = 15 if name == 'campfire' else 10
        elif name == 'redstone_lamp' and p['lit'] == 'true': em[i] = 15
        elif name.endswith('copper_bulb') and p['lit'] == 'true': em[i] = 4 if 'oxidized' in name else 8 if 'weathered' in name else 12 if 'exposed' in name else 15
        elif name.endswith('candle') and p.get('lit') == 'true': em[i] = 3 * int(p['candles'])
        elif name.endswith('candle_cake') and p.get('lit') == 'true': em[i] = 3
        elif name in ('furnace', 'blast_furnace', 'smoker') and p['lit'] == 'true': em[i] = 13
        elif name in ('redstone_torch', 'redstone_wall_torch') and p['lit'] == 'true': em[i] = 7
        elif name in ('cave_vines', 'cave_vines_plant') and p['berries'] == 'true': em[i] = 14
        elif name == 'light': em[i] = int(p['level'])
        elif name == 'sea_pickle' and p['waterlogged'] == 'true': em[i] = 3 + 3 * int(p['pickles'])
        elif name == 'respawn_anchor': em[i] = [0, 3, 7, 11, 15][int(p['charges'])]
        if baked['klass'][i] == 1: op[i] = 3
        elif baked['klass'][i] == 3 or name.endswith('leaves') or p.get('waterlogged') == 'true': op[i] = 1
        if name.endswith('_stairs') or name.endswith('_slab') or name in ('dirt_path', 'farmland', 'grass_block', 'podzol', 'mycelium'): op[i] = 2
        if name.endswith('_slab') and p['type'] == 'double' or name in ('grass_block',): op[i] = 3
    return em, op
