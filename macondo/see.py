"""USE THIS TO LOOK AT INTERIORS.  Preview that also draws displays, props, paintings, item frames and shelf contents (render.py leaves entities out).
Same call as render.shot / render.iso: ev.shot(w, out, cam=, look=, fov=...), ev.iso(w, out, box=, side='sw', tilt=35)."""
import json, math, os, sys
from .paths import font as font_of
import numpy as np
from numba import njit, prange
from PIL import Image
from . import blocks as bl, models, render as R, rp

B = R._B
SIZES = {}
_LP = 'remedios_daguerreotype 1x2 · colonel_portrait 1x2 · ursula_portrait 1x1 · founders_portrait 2x2 · map_of_macondo 3x2 · parchment_sanskrit 2x2 · parchment_genealogy 3x3 · company_poster 1x2 · lottery_divine_providence 1x1 · timetable 1x1 · cinema_poster_a 1x2 · cinema_poster_b 1x2 · cinema_screen 4x3 · carnival_queen 2x2 · wanted_liberals 1x1 · peso_wall 2x2 · peso_wall_small 1x1 · saint_a 1x2 · saint_b 1x2 · flat_earth_orange 2x1 · anatomy_chart 1x2 · cotes_raffle 2x1 · fernanda_arms 1x1 · ice_factory_poster 1x2 · butterflies_case 2x1 · station_clock 1x1'
for q in _LP.split('·'):
    n, s = q.split(); SIZES['macondo:' + n] = tuple(int(v) for v in s.split('x'))


class Tex:
    """Texture table: block textures of the baked set first, then whatever items and props need."""
    def __init__(self):
        self.data = [B['tdata']]; self.off = list(B['toff']); self.wh = [tuple(v) for v in B['twh']]; self.n = len(B['tdata']); self.ids = {}; self.dirty = True

    def add(self, key, im):
        h, w = im.shape[:2]
        if h > w and h % w == 0: im = im[:w]; h = w
        self.ids[key] = len(self.off); self.off.append(self.n); self.wh.append((w, h)); self.n += w * h; self.data.append(im.reshape(-1, 4)); return self.ids[key]

    def get(self, ref):
        if ref in self.ids: return self.ids[ref]
        ns, n = ref.split(':') if ':' in ref else ('minecraft', ref)
        p = os.path.join(rp.NS if ns == 'macondo' else models.A, 'textures', n + '.png')
        im = np.array(Image.open(p).convert('RGBA')) if os.path.exists(p) else np.tile(np.array([190, 60, 190, 255], np.uint8), (16, 16, 1))
        return self.add(ref, im)

    def flat(self, color):
        k = ('flat', color)
        return self.ids[k] if k in self.ids else self.add(k, np.tile(np.array(color, np.uint8), (16, 16, 1)))

    def pack(self): return np.concatenate(self.data).astype(np.uint8), np.array(self.off, np.int64), np.array(self.wh, np.int32)


T = Tex()


def _ry(d): return models._rot('y', d)


def _state_quads(sid):
    ai = B['st_alt0'][sid]; q0 = B['astart'][ai]; q = B['qf'][q0:q0 + B['acount'][ai]].astype(float); qi = B['qi'][q0:q0 + B['acount'][ai]]
    return [(o[0:3], o[3:6], o[6:9], o[9:12], o[12:14], o[14:16], o[16:18], int(i[0]), int(i[1]), int(i[3]), int(i[4])) for o, i in zip(q, qi)]


def _from_models(qs, tint=0):
    return [(q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], tint if q[8] else 0, 1 if q[10] else 0, q[11]) for q in qs]


def _box(a, b, tex, uv=None):
    return _from_models(models.quads_of([models._box(a, b, tex, uv)], {}, T))


def _resolve(ref, ns_default='minecraft'):
    ns, n = ref.split(':') if ':' in ref else ('minecraft', ref)
    if ns == 'macondo': return json.load(open(os.path.join(rp.NS, 'models', n + '.json'), encoding='utf-8'))
    return json.load(open(os.path.join(models.A, 'models', n + '.json'), encoding='utf-8'))


def _item_model(ref):
    """textures, elements, display chain, generated?"""
    m = _resolve(ref); tex, el, disp, gen = {}, None, {}, False
    par = m.get('parent')
    if par:
        if par.endswith('builtin/generated') or par.endswith('item/generated') or par.endswith('item/handheld'):
            gen = True
            if not par.endswith('builtin/generated'): t2, el, disp, _ = _item_model(par)
        elif not par.startswith('builtin'):
            t2, el, disp, gen = _item_model(par); tex.update(t2)
    for k, v in m.get('textures', {}).items(): tex[k] = v['sprite'] if isinstance(v, dict) else v
    if 'elements' in m: el = m['elements']; gen = False
    disp = {**disp, **m.get('display', {})}
    return tex, el, disp, gen


def _gen_quads(tex, tints):
    """Flat item picture as a thin plate, front to the south."""
    out = []
    for i in range(5):
        if f'layer{i}' not in tex: break
        t = T.get(tex[f'layer{i}']); w, h = T.wh[t]; tint = tints[i] if i < len(tints) else 0
        z = .5 + 1 / 32 + i * .001
        out.append((np.array([0, 1, z]), np.array([1., 0, 0]), np.array([0, -1., 0]), np.array([0, 0, 1.]), np.zeros(2), np.array([w, 0.]), np.array([0, float(h)]), t, tint, 1, 0))
        z = .5 - 1 / 32 - i * .001
        out.append((np.array([0, 1, z]), np.array([1., 0, 0]), np.array([0, -1., 0]), np.array([0, 0, -1.]), np.zeros(2), np.array([w, 0.]), np.array([0, float(h)]), t, tint, 1, 0))
    return out


_memo = {}


def item_quads(item, comp, ctx='fixed'):
    """Quads in block units around the item's centre (0,0,0), front as the display context leaves it."""
    im = str(comp.get('minecraft:item_model', item)) if comp else item
    if ':' not in im: im = 'minecraft:' + im
    col = 0
    if comp and 'minecraft:potion_contents' in comp and 'custom_color' in comp['minecraft:potion_contents']: col = 4 + int(comp['minecraft:potion_contents']['custom_color'])
    if comp and 'minecraft:dyed_color' in comp: col = 4 + int(comp['minecraft:dyed_color'])
    key = (im, ctx, col)
    if key in _memo: return _memo[key]
    ns, n = im.split(':'); disp = {}
    p = os.path.join(rp.NS if ns == 'macondo' else models.A, 'items', n + '.json')
    if not os.path.exists(p):
        qs = _box((2, 2, 2), (14, 14, 14), 'macondo:missing')
    else:
        d = json.load(open(p, encoding='utf-8'))['model']
        while d['type'].split(':')[-1] not in ('model', 'special'):
            d = d.get('fallback') or d.get('on_false') or (d.get('models') or [None])[0] or (d.get('entries') or d['cases'])[0]['model']
        if d['type'].endswith('special'):
            sp = models.special(n, bl.STATE_PROPS[bl.state_of(n)])
            el, yr, free = sp; qs = _from_models(models.quads_of(el, {}, T, 0, yr)); disp = _item_model(d['base'])[2]
        else:
            tex, el, disp, gen = _item_model(d['model'])
            tints = []
            for t in d.get('tints', []):
                v = t.get('default', t.get('value', -1)); v = v if isinstance(v, int) else -1
                tints.append(col if col and t['type'].split(':')[-1] in ('potion', 'dye') else 4 + (v & 0xFFFFFF))
            if gen: qs = _gen_quads(tex, tints)
            else: qs = _from_models(models.quads_of(el, tex, T, tintf=lambda i: 0 if i < 0 else 2), 2)
    dc = disp.get(ctx) or (disp.get('fixed') if ctx == 'on_shelf' else None) or {}
    r = dc.get('rotation', [0, 0, 0]); s = np.array(dc.get('scale', [1, 1, 1]), float); tr = np.array(dc.get('translation', [0, 0, 0]), float) / 16
    if ctx == 'on_shelf' and 'on_shelf' not in disp: r, s, tr = [0, 0, 0], np.ones(3), np.zeros(3)
    M = models._rot('x', r[0]) @ models._rot('y', r[1]) @ models._rot('z', r[2])
    out = []
    for (o, u, v, nn, *rest) in qs:
        out.append((M @ ((o - .5) * s) + tr, M @ (u * s), M @ (v * s), M @ nn, *rest))
    _memo[key] = out; return out


def _snbt(v): return v


def gather(w, lo, hi):
    """Quads of all entities in a box, plus shelf items: arrays for the kernel."""
    G = []      # (quads transformed, light position)
    def put(qs, M, S_, t, lp, br=None):
        out = []
        for (o, u, v, n, uv0, uu, vv, tx, tint, shade, emi) in qs:
            U, V = M @ (u * S_), M @ (v * S_); N = np.cross(U, V); L = np.linalg.norm(N)
            if L < 1e-12: continue
            N = N / L; n2 = M @ (n / S_); N = N if N @ n2 > 0 else -N
            out.append((M @ (o * S_) + t, U, V, N, uv0, uu, vv, tx, tint, shade, emi))
        if out: G.append((out, lp, br))
    ents = []
    for e in w.ents:                                        # riders (seated people) as figures .6 below their seat
        if 'transformation' in e or not e['id'].endswith('_display') or e['id'].endswith('text_display'): ents.append(e)
        for q in e.get('Passengers', []): ents.append({**q, 'Pos': [e['Pos'][0], float(e['Pos'][1]) - .6, e['Pos'][2]]})
    for e in ents:
        p = np.array([float(v) for v in e['Pos']])
        if np.any(p < lo) or np.any(p > hi): continue
        i = e['id'].split(':')[1]; yaw, pitch = [float(v) for v in e.get('Rotation', [0, 0])]
        M = models._rot('y', -yaw) @ models._rot('x', 0 if i == 'mannequin' else pitch)
        if i in ('block_display', 'item_display'):
            tr = e['transformation']; t = np.array([float(v) for v in tr['translation']]); s = np.array([float(v) for v in tr['scale']])
            lq = [float(v) for v in tr['left_rotation']]; M2 = _q(lq); rq = _q([float(v) for v in tr['right_rotation']])
            if i == 'block_display':
                b = e['block_state']; sid = bl.state_of(b['Name'][10:], b.get('Properties'))
                put(_state_quads(sid), M @ M2 @ np.diag(s) @ rq, np.ones(3), p + M @ t, p, e.get('brightness'))
            else:
                it = e['item']; qs = item_quads(it['id'], it.get('components'), e.get('item_display', 'none'))
                put(qs, M @ M2 @ np.diag(s) @ rq @ _ry(180), np.ones(3), p + M @ t, p, e.get('brightness'))
        elif i == 'painting':
            v = e['variant']; f = int(e['facing']); X, Y, Z = [int(q) for q in e['block_pos']]
            wd, hg = SIZES.get(v) or _psize(v)
            y0 = {0: 0, 1: 90, 2: 180, 3: 270}[f]; M = models._rot('y', -y0)
            key = (v if v.startswith('macondo') else 'minecraft') ; ref = v.split(':'); t = T.get(f'{ref[0]}:painting/{ref[1]}'); tw, th = T.wh[t]
            ox = -.5 if wd % 2 else 0.; oy = -.5 if hg % 2 else 0.
            # left edge seen from the front: centre offset half a block to the viewer's ... (game: even sizes shift by half a block)
            cx = 0. if wd % 2 else .5; cy = 0. if hg % 2 else .5
            z = -.5 + 1 / 16
            qs = [(np.array([cx - wd / 2, cy + hg / 2, z]), np.array([float(wd), 0, 0]), np.array([0, -float(hg), 0]), np.array([0, 0, 1.]), np.zeros(2), np.array([tw, 0.]), np.array([0, float(th)]), t, 0, 1, 0)]
            put(qs, M, np.ones(3), np.array([X + .5, Y + .5, Z + .5]), np.array([X + .5, Y + .5, Z + .5]))
        elif i in ('item_frame', 'glow_item_frame'):
            f = int(e['Facing']); M = {0: models._rot('x', 90), 1: models._rot('x', -90), 2: _ry(180), 3: np.eye(3), 4: _ry(-90), 5: _ry(90)}[f]
            c = np.array([int(q) + .5 for q in e['block_pos']])
            if not int(e['Invisible']): put([(q[0] - .5, *q[1:]) for q in _box((2, 2, 0), (14, 14, 1), 'minecraft:block/birch_planks')] + [(q[0] - .5, *q[1:]) for q in _box((3, 3, .9), (13, 13, 1.1), 'minecraft:block/item_frame')], M, np.ones(3), c, c)
            if e.get('Item'):
                qs = item_quads(e['Item']['id'], e['Item'].get('components'), 'fixed')
                put([(q[0] * .5 + np.array([0, 0, -.5 + 1.6 / 16]), q[1] * .5, q[2] * .5, *q[3:]) for q in [(_ry(180) @ a, _ry(180) @ b_, _ry(180) @ c_, _ry(180) @ d, *r) for a, b_, c_, d, *r in qs]], M @ models._rot('z', -45 * int(e.get('ItemRotation', 0))), np.ones(3), c, c)
        elif i == 'text_display':
            from PIL import ImageDraw
            tx = e['text']; tx = {'text': tx} if isinstance(tx, str) else tx if isinstance(tx, dict) else {'text': ''.join(q if isinstance(q, str) else q.get('text', '') for q in tx)}; ls = tx['text'].split('\n'); col = tx.get('color', 'white'); col = {'gold': '#FFAA00', 'white': '#FFFFFF', 'black': '#000000'}.get(col, col)
            fo = font_of('simsun.ttc', 16); wd = max(int(fo.getlength(l)) for l in ls) + 2; im_ = Image.new('RGBA', (wd, 20 * len(ls)), (0, 0, 0, 0)); dr = ImageDraw.Draw(im_); dr.fontmode = '1'
            for k, l in enumerate(ls): dr.text(((wd - fo.getlength(l)) / 2, 20 * k + 1), l, font=fo, fill=col)
            t_ = T.add(('text', len(T.off)), np.array(im_.crop((0, 0, max(im_.width, im_.height), im_.height)))) if im_.height > im_.width else T.add(('text', len(T.off)), np.array(im_))
            W0, H0 = T.wh[t_]; s0 = float(e['transformation']['scale'][0]) * .0125
            put([(np.array([-W0 * s0 / 2, H0 * s0, 0]), np.array([W0 * s0, 0, 0]), np.array([0, -H0 * s0, 0]), np.array([0, 0, 1.]), np.zeros(2), np.array([W0, 0.]), np.array([0, float(H0)]), t_, 0, 0, 0)], M, np.ones(3), p, p)
        elif i in ('parrot', 'chicken', 'mule', 'horse', 'cow', 'donkey', 'cat', 'pig'):
            a_, b_ = {'parrot': (.3, .8), 'chicken': (.4, .7), 'cat': (.4, .5)}.get(i, (1.1, 1.5)); s0 = float(e['attributes'][0]['base']) if 'attributes' in e else 1.
            col = [(200, 30, 30, 255), (40, 80, 200, 255), (60, 170, 40, 255), (230, 200, 40, 255), (140, 140, 140, 255)][int(e.get('Variant', 0)) % 5] if i == 'parrot' else (150, 110, 80, 255)
            put([(*q[:7], T.flat(col), *q[8:]) for q in [((q[0] - np.array([.5, 0, .5])) * np.array([a_ * s0, b_ * s0, a_ * s0 * (1 if b_ < 1 else 1.8)]), q[1] * a_ * s0 if abs(q[1][1]) < .5 else q[1] * b_ * s0, q[2] * (b_ if abs(q[2][1]) > .5 else a_) * s0, *q[3:]) for q in _box((0, 0, 0), (16, 16, 16), 'minecraft:block/stone')]], M, np.ones(3), p, p)
        elif i == 'mannequin':
            t = T.flat((120, 105, 95, 255)); s_ = T.flat((205, 160, 130, 255))
            k = lambda a, b, tt: [(*q[:7], tt, *q[8:]) for q in _box(a, b, 'minecraft:block/stone')]
            qs = k((4, 0, 6), (12, 12, 10), t) + k((4, 12, 6), (12, 24, 10), t) + k((0, 12, 6), (4, 24, 10), t) + k((12, 12, 6), (16, 24, 10), t) + k((4, 24, 4), (12, 32, 12), s_)
            put([(q[0] - np.array([.5, 0, .5]), *q[1:]) for q in qs], M * .9375, np.ones(3), p, p)
    for (x, y, z), d in w.be.items():
        if not (lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and lo[2] <= z <= hi[2]): continue
        s = w._get(x, y, z); n = bl.STATE_NAME[s]
        if n.endswith('_shelf') and 'Items' in d:
            f = bl.STATE_PROPS[s]['facing']; M = _ry({'south': 0, 'west': -90, 'north': 180, 'east': 90}[f]); c = np.array([x + .5, y + .5, z + .5])
            low = int(d.get('align_items_to_bottom', 0))
            for it in d['Items']:
                k = int(it['Slot']); qs = item_quads(it['id'], it.get('components'), 'on_shelf')
                qs = [(_ry(180) @ a * .25, _ry(180) @ b_ * .25, _ry(180) @ c_ * .25, _ry(180) @ d_, *r) for a, b_, c_, d_, *r in qs] if any(True for _ in ()) else [(a * .25, b_ * .25, c_ * .25, d_, *r) for a, b_, c_, d_, *r in qs]
                ymin = min(min(a[1], a[1] + b_[1] + c_[1], a[1] + c_[1]) for a, b_, c_, *_ in qs)
                off = np.array([(k - 1) * .3125, (-.25 - ymin) if low else 0., -.25])
                put([(a + off, *r) for a, *r in qs], M, np.ones(3), c, c + 0)
    return G


def _q(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _psize(v):
    ns, n = v.split(':'); p = os.path.join(rp.NS if ns == 'macondo' else models.A, 'textures', 'painting', n + '.png')
    im = Image.open(p); k = 16; return max(1, im.width // k), max(1, im.height // k)


@njit(parallel=True, cache=True)
def _ents(a, tables, clip, G, F, O, DX, DY, DZ, ortho, out, aabb, qa, qn, QF, QI, QL, td, to, twh, depth):
    n = DX.shape[0]; m = aabb.shape[0]
    for i in prange(n):
        hit = np.zeros(16)
        if ortho: ox, oy, oz = O[i, 0], O[i, 1], O[i, 2]
        else: ox, oy, oz = O[0, 0], O[0, 1], O[0, 2]
        dx, dy, dz = DX[i], DY[i], DZ[i]
        h = R._trace(a, tables, clip, G, F, ox, oy, oz, dx, dy, dz, 1400., False, hit)
        tmax = hit[0] if h > 0 else 1e9
        depth[i] = tmax
        ix = 1 / dx if abs(dx) > 1e-12 else 1e12; iy = 1 / dy if abs(dy) > 1e-12 else 1e12; iz = 1 / dz if abs(dz) > 1e-12 else 1e12
        # up to 6 nearest layers, blended far to near
        lt = np.full(6, 1e9); lc = np.zeros((6, 4)); k = 0
        for e in range(m):
            t0 = (aabb[e, 0] - ox) * ix; t1 = (aabb[e, 3] - ox) * ix
            if t0 > t1: t0, t1 = t1, t0
            u0 = (aabb[e, 1] - oy) * iy; u1 = (aabb[e, 4] - oy) * iy
            if u0 > u1: u0, u1 = u1, u0
            v0 = (aabb[e, 2] - oz) * iz; v1 = (aabb[e, 5] - oz) * iz
            if v0 > v1: v0, v1 = v1, v0
            t0 = max(t0, u0, v0); t1 = min(t1, u1, v1)
            if t1 < 0 or t0 > t1 + 1e-6 or t0 > tmax: continue
            for q in range(qa[e], qa[e] + qn[e]):
                o = QF[q]
                dn = dx * o[9] + dy * o[10] + dz * o[11]
                if abs(dn) < 1e-9: continue
                th = ((o[0] - ox) * o[9] + (o[1] - oy) * o[10] + (o[2] - oz) * o[11]) / dn
                if th < .02 or th > tmax - 1e-4: continue
                px = ox + dx * th - o[0]; py = oy + dy * th - o[1]; pz = oz + dz * th - o[2]
                uu = o[3] * o[3] + o[4] * o[4] + o[5] * o[5]; vv = o[6] * o[6] + o[7] * o[7] + o[8] * o[8]
                s = (px * o[3] + py * o[4] + pz * o[5]) / uu
                if s < 0 or s > 1: continue
                t = (px * o[6] + py * o[7] + pz * o[8]) / vv
                if t < 0 or t > 1: continue
                tx = QI[q, 0]; w = twh[tx, 0]; hh = twh[tx, 1]
                iu = min(max(int(o[12] + s * o[14] + t * o[16]), 0), w - 1); iv = min(max(int(o[13] + s * o[15] + t * o[17]), 0), hh - 1)
                p = to[tx] + iv * w + iu; al = td[p, 3] / 255.
                if al < .1: continue
                if al > .92: al = 1.
                r, g, b = td[p, 0] / 255., td[p, 1] / 255., td[p, 2] / 255.
                ti = QI[q, 1]
                if ti == 1: r *= .55; g *= .72; b *= .32
                elif ti == 2: r *= .42; g *= .62; b *= .25
                elif ti >= 4: c = ti - 4; r *= ((c >> 16) & 255) / 255.; g *= ((c >> 8) & 255) / 255.; b *= (c & 255) / 255.
                ny = o[10]; sg = -1. if dn > 0 else 1.
                sh = 1.
                if QI[q, 2]: sh = 1.0 if ny * sg > .7 else .55 if ny * sg < -.7 else (.82 if abs(o[11]) > abs(o[9]) else .66)
                # insert sorted
                j = 5
                if th >= lt[5]: continue
                while j > 0 and lt[j - 1] > th: lt[j] = lt[j - 1]; lc[j] = lc[j - 1]; j -= 1
                lt[j] = th; lc[j, 3] = al
                lc[j, 0] = r ** 2.2 * QL[q, 0] * sh; lc[j, 1] = g ** 2.2 * QL[q, 1] * sh; lc[j, 2] = b ** 2.2 * QL[q, 2] * sh
        for j in range(5, -1, -1):
            if lt[j] < 1e8:
                al = lc[j, 3]
                for c in range(3): out[i, c] = out[i, c] * (1 - al) + lc[j, c] * al
                if al > .5: depth[i] = lt[j]


def _go(*a, **k):
    with R._turn(): return _picture(*a, **k)


def _picture(w, O, D, W_, H_, ss, ortho, clip, time, fog, out_path, light_box, exposure, rain):
    a = w.a; ox, oy, oz = w.X0, w.Y0, w.Z0; org = np.array([ox, oy, oz], float)
    full = np.array([0, 0, 0, a.shape[2] - 1, a.shape[0] - 1, a.shape[1] - 1], np.int64)
    c = full if clip is None else np.array([clip[0] - ox, clip[1] - oy, clip[2] - oz, clip[3] - ox, clip[4] - oy, clip[5] - oz], np.int64)
    lb = np.array(light_box) - np.array([ox, oy, oz, ox, oy, oz])
    x0, y0, z0 = [int(max(0, v)) for v in lb[:3]]
    x1, y1, z1 = int(min(a.shape[2] - 1, lb[3])), int(min(a.shape[0] - 1, lb[4])), int(min(a.shape[1] - 1, lb[5]))
    sub = np.array(a[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1])
    L = np.stack([R._flood(sub, R._EM, R._OP, True), R._flood(sub, R._EM, R._OP, False)], -1)
    sun, sunc, sky, hor, amb = R._sun(time)
    if rain: sunc = sunc * 0; g = float(amb.mean()); sky = np.array([.30, .33, .36]) * (g * 2.2); hor = np.array([.40, .43, .45]) * (g * 2.2); amb = np.array([.9, .95, 1.]) * g * 1.15
    out = np.empty((D.shape[0], 3)); O = np.atleast_2d(np.asarray(O, float)) - org
    G = R._grid(w); blk = np.array([1.25, .82, .48]); D = np.ascontiguousarray(D)
    dx, dy, dz = np.ascontiguousarray(D[:, 0]), np.ascontiguousarray(D[:, 1]), np.ascontiguousarray(D[:, 2])
    R._render(a, R._tables, c, G, R._PLANTS, R._OP, L, np.array([x0, y0, z0]), O, dx, dy, dz, ortho, sun, sunc, sky, hor, amb, blk, fog, out, .012)
    lo = np.array([x0, y0, z0], float) + org; hi = np.array([x1, y1, z1], float) + org
    if clip is not None: lo = np.maximum(lo, np.array(clip[:3]) - .2); hi = np.minimum(hi, np.array(clip[3:]) + 1.2)
    ents = gather(w, lo, hi)
    if ents:
        aabb, qa, qn, QF, QI, QL = [], [], [], [], [], []
        for qs, lp, br in ents:
            P = np.array([q[0] + s * q[1] + t * q[2] for q in qs for s in (0, 1) for t in (0, 1)]) - org
            aabb.append([*(P.min(0) - 1e-4), *(P.max(0) + 1e-4)]); qa.append(len(QF)); qn.append(len(qs))
            l = lp - org; ix, iy, iz = [int(math.floor(v)) for v in l]
            sl, bk = L[min(max(iy - y0, 0), L.shape[0] - 1), min(max(iz - z0, 0), L.shape[1] - 1), min(max(ix - x0, 0), L.shape[2] - 1)]
            if br: sl, bk = int(br['sky']), int(br['block'])
            bf = .8 ** (15 - int(bk)) if bk > 0 else 0.; sf = .8 ** (15 - int(sl))
            for q in qs:
                li = amb * sf + blk * bf + .012
                if q[10]: li = np.maximum(li, [1.1, 1.05, .9])
                QF.append(np.concatenate([q[0] - org, q[1], q[2], q[3], q[4], q[5], q[6]])); QI.append((q[7], q[8], q[9])); QL.append(li)
        td, to, twh = T.pack(); depth = np.empty(D.shape[0])
        _ents(a, R._tables, c, G, R._PLANTS, O, dx, dy, dz, ortho, out, np.array(aabb), np.array(qa), np.array(qn), np.array(QF), np.array(QI, np.int64), np.array(QL), td, to, twh, depth)
    img = out.reshape(H_, ss, W_, ss, 3).mean((1, 3)) * exposure
    lum = (img * [.2126, .7152, .0722]).sum(-1, keepdims=True)
    img = 1 - np.exp(-1.25 * (img * .86 + lum * .14)); img = np.clip(img, 0, 1) ** (1 / 2.2)
    im = Image.fromarray((img * 255 + .5).astype(np.uint8))
    if out_path: im.save(out_path, quality=92) if str(out_path).lower().endswith('jpg') else im.save(out_path)
    return im


def shot(w, out, cam, look=None, yaw=None, pitch=0, fov=70, size=(1280, 720), time=3000, ss=2, clip=None, fog=.0021, light=72, exposure=1.0, rain=False):
    old = R._go; R._go = _go
    try: return R.shot(w, out, cam, look, yaw, pitch, fov, size, time, ss, clip, fog, light, exposure, rain)
    finally: R._go = old


def iso(w, out, box, side='sw', scale=None, time=3000, ss=2, tilt=35, clip=None, exposure=1.0, rain=False):
    old = R._go; R._go = _go
    try: return R.iso(w, out, box, side, scale, time, ss, tilt, clip, exposure, rain)
    finally: R._go = old
