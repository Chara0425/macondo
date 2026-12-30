"""The furniture of the town as things to hold, craft and place: the list of them, their shapes, names and recipes.

Every line of TABLE (catalog_table.py) is  id | name | how it is made and what it does | recipe:
  =chair(kind='cane')   a call of furn.py, run once in an empty world, front to the south; without it the prop called like the id
  @.8                   size of the prop
  w c                   hangs on a wall, from a ceiling (otherwise it stands on the floor)
  -                     one can walk through it even if it is big
  l12                   light it gives              mac_x  what a click does (clicks.py)
  metal glass ...       what it sounds like (STUFF), wood if not said
  look30,-60            tilt and turn of the picture in the inventory; cut.5: it shows only the lower half; sharp: drawn from the full pictures, for bars and nets
Recipes: rows with / between them, . = empty, letters from KEYS or given behind ;
write(folder) writes catalog.json, item definitions, names, recipes and says which shapes modpack.write must export.
"""
import ast
import json
import os
import shutil

import numpy as np
from numba import njit
from scipy.ndimage import binary_closing, binary_fill_holes

from . import blocks as bl, connect, furn, models, nbt, objects, shapes
from .catalog_table import ALSO, TABLE
from .world import World, X0, X1, Y0, Y1, Z0, Z1

KEYS = dict(P='#planks', L='#logs', S='stick', Z='#wooden_slabs', W='white_wool', w='#wool', T='string', I='iron_ingot', n='iron_nugget', C='copper_ingot', c='copper_nugget', G='gold_ingot', N='gold_nugget',
            D='glass', d='glass_pane', B='brick', Q='quartz', q='quartz_block', K='book', A='paper', F='feather', H='leather', O='#candles', t='torch', X='chest', U='bucket', M='wheat', m='hay_block', Y='clay_ball',
            R='redstone', J='ink_sac', b='bone', g='glass_bottle', k='flower_pot', s='smooth_stone', i='iron_bars', h='iron_chain', r='red_wool', y='yellow_dye', V='vine', e='emerald', l='lantern', o='note_block', p='amethyst_shard')
STUFF = dict(wood='oak_planks', metal='iron_block', glass='glass', cloth='white_wool', clay='white_terracotta', stone='stone', plant='oak_leaves', paper='bookshelf')      # what it sounds like; the crumbs when it breaks
COMMON = {'P', 'S', 'W', 'w', 'T', 'Z', 'L', 'n', 'N'}                         # not what one learns a recipe from, if there is anything else
LORE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lore.json'), encoding='utf-8'))          # id -> what stands under the name
OTHERS = {'item.macondo.parchment': '羊皮卷', 'item.macondo.album': '银版相册', 'entity.macondo.person': '镇上的人', 'entity.macondo.butterflies': '黄蝴蝶', 'entity.macondo.shoal': '游进屋里的鱼', 'entity.macondo.ascent': '升天的美人儿蕾梅黛丝', 'entity.macondo.goldfish': '小金鱼', 'entity.macondo.gale': '最后那阵风'}
_EMIT = models.light_tables(models.bake())[0]
_I3 = np.eye(3)


def _call(src):
    """"chair(kind='cane')" -> ('chair', [], {'kind': 'cane'})"""
    t = ast.parse(src, mode='eval').body; return t.func.id, [ast.literal_eval(a) for a in t.args], {k.arg: ast.literal_eval(k.value) for k in t.keywords}


def entries():
    out, group = [], None
    for line in TABLE.strip().split('\n'):
        q = [s.strip() for s in line.split('|')]
        if not q[0]: continue
        if q[0][0] == '#': group = dict(id=q[0][1:].strip(), name=q[1], icon=q[2]); continue
        e = dict(id=q[0], name=q[1], group=group, recipe=q[3], note=q[4] if len(q) > 4 else '', call=None, scale=1., mount='floor', walk=False, light=0, click='', stuff='wood', look=None, cut=0, sharp=False)
        rest = q[2]
        if '=' in rest: i = rest.index('='); e['call'] = _call(rest[i + 1:rest.rindex(')') + 1]); rest = rest[:i] + rest[rest.rindex(')') + 1:]
        for t in rest.split():
            if t in 'wc': e['mount'] = {'w': 'wall', 'c': 'ceiling'}[t]
            elif t == '-': e['walk'] = True
            elif t[0] == '@': e['scale'] = float(t[1:])
            elif t[:4] == 'look': e['look'] = [int(v) for v in t[4:].split(',')]
            elif t == 'sharp': e['sharp'] = True
            elif t[:3] == 'cut': e['cut'] = float(t[3:])
            elif t[0] == 'l' and t[1:].isdigit(): e['light'] = int(t[1:])
            elif t.startswith('mac_'): e['click'] = t
            elif t in STUFF: e['stuff'] = t
            else: raise ValueError(line)
        out.append(e)
    return out


# ---------------------------------------------------------------- shapes
_w = None


def _water():
    """The surface of still water in a cell."""
    if 'water' not in shapes.SHAPES:
        s = shapes.SHAPES['water'] = shapes.Shape(); s.n = 1; s.P = np.array([[[0, .88, 0], [0, .88, 1], [1, .88, 1], [1, .88, 0]]]); s.uv = np.array([[[0, 0], [0, 16], [16, 16], [16, 0]]], float); s.N = np.array([[0, 1., 0]]); s.tex = ['minecraft:block/water_still']
        s.shade, s.emi, s.glass, s.tint = np.array([True]), np.array([0]), np.array([True]), np.array([16 + 0x3F76E4])
    return 'water'


def drawn(fn):
    """Runs fn(world) at 0 64 0 in an empty world: ([(shape, A, t, light)], how many of them are displays: these come first, light)."""
    global _w
    if _w is None: _w = World(np.zeros((Y1 - Y0, Z1 - Z0, X1 - X0), np.uint16), np.zeros((Z1 - Z0, X1 - X0), np.int16), np.zeros((256, 256), np.uint8), ['plains'])
    w = _w; w.rng = np.random.default_rng(7); w.ents, w.be, w.fixed = [], {}, set(); v = w._view(-12, 56, -12, 12, 80, 12); v[...] = 0; fn(w); connect.join(w, (-12, 56, -12, 12, 80, 12))
    ps = [q for e in w.ents if objects.still(e) for q in shapes.placed(e) if shapes.SHAPES[q[0]].n]; light = 0; n0 = len(ps)
    for y, z, x in zip(*np.nonzero(v)):
        s = int(v[y, z, x]); p = np.array([x - 12., y + 56, z - 12]); n = bl.STATE_NAME[s]
        if n == 'light': light = max(light, int(bl.STATE_PROPS[s]['level'])); continue
        if n == 'barrier': continue
        if n == 'water':
            if v[y + 1, z, x] == 0: ps.append((_water(), _I3, p, 0))
            continue
        if n == 'decorated_pot': ps += shapes.pot(s, p); continue
        k, h = shapes.block(s); light = max(light, int(_EMIT[s]))
        if h.n: ps.append((k, _I3, p, 0))
        if n.endswith('_shelf'): ps += shapes.shelf(s, w.be.get(tuple(int(i) for i in p), {}), p)
    return [(k, A, t - (0, 64, 0), l) for k, A, t, l in ps], n0, light


def pieces(e):
    """Pieces of an entry where they belong, how many of them are displays, its light, the cells it fills or None if it stands anywhere."""
    if e['call']:
        n, a, k = e['call']; ps, n0, light = drawn((lambda w: w.painting(0, 64, 0, 'south', 'macondo:' + a[0])) if n == 'painting' else lambda w: getattr(furn, n)(w, 0, 64, 0, *a, **k))
    else: ps, n0, light = [(shapes.item('macondo:' + e['id'])[0], models._rot('y', 180) * e['scale'], np.zeros(3), 0)], 1, 0
    lo, hi = objects._bounds(ps); d = hi - lo; whole = lambda v: max(1, int(np.ceil(v - .2))); cells = None
    if e['mount'] == 'floor':
        if e['call'] and max(d[0], d[2]) > .8 or max(d[0], d[2]) > .9:
            if e['call']: a, b = np.floor(lo + .2), np.ceil(hi - .2); cells = [int(max(1, b[0] - a[0])), int(max(1, b[2] - a[2]))]; m = np.array([(a[0] + max(b[0], a[0] + 1)) / 2, 0, (a[2] + max(b[2], a[2] + 1)) / 2])
            else:
                cells = [whole(d[0]), whole(d[2])]; m = (lo + hi) / 2
                if d[1] > .7 and d[2] < .95 and d[0] > 1.25 * d[2]: m[2] = lo[2] - .02 + cells[1] / 2                      # made to stand against a wall
        else: m = (lo + hi) / 2
        m[1] = 0 if e['call'] else lo[1]
    elif e['mount'] == 'wall': m = (lo + hi) / 2; m[2] = 0 if e['call'] else lo[2] - .002; cells = [whole(d[0]), whole(d[1])] if max(d[0], d[1]) > .9 else None
    else: m = (lo + hi) / 2; m[1] = hi[1]
    if e['call'] and e['call'][0] == 'painting': m[2] = lo[2]
    return [(k, A, t - m, l) for k, A, t, l in ps], n0, max(light, e['light']), cells


# ---------------------------------------------------------------- what one bumps into and points at
U = 1 / 16


@njit(cache=False)
def _rays(P, N, n, out):
    """Marks what is solid along the second axis: rays through the middle of every column of the grid n, P in grid units."""
    most = 128; h = np.zeros((n[0], n[2], most)); up = np.zeros((n[0], n[2], most), np.bool_); cnt = np.zeros((n[0], n[2]), np.int64)
    for q in range(len(P)):
        if abs(N[q, 1]) < .06 * np.sqrt((N[q] ** 2).sum()): continue
        x, z = P[q, :, 0] - .5, P[q, :, 2] - .5
        for i in range(max(0, int(np.ceil(x.min()))), min(n[0] - 1, int(np.floor(x.max()))) + 1):
            for k in range(max(0, int(np.ceil(z.min()))), min(n[2] - 1, int(np.floor(z.max()))) + 1):
                a = b = True
                for j in range(4):
                    l = (j + 1) % 4; c = (x[l] - x[j]) * (k - z[j]) - (z[l] - z[j]) * (i - x[j]); a &= c >= -1e-6; b &= c <= 1e-6
                if (a or b) and cnt[i, k] < most:
                    y = P[q, 0, 1] - (N[q, 0] * (i - x[0]) + N[q, 2] * (k - z[0])) / N[q, 1]; j = cnt[i, k]
                    while j and (h[i, k, j - 1] > y + 1e-4 or abs(h[i, k, j - 1] - y) <= 1e-4 and up[i, k, j - 1] and N[q, 1] < 0): h[i, k, j] = h[i, k, j - 1]; up[i, k, j] = up[i, k, j - 1]; j -= 1
                    h[i, k, j] = y; up[i, k, j] = N[q, 1] > 0; cnt[i, k] += 1
    for i in range(n[0]):
        for k in range(n[2]):
            for j in range(cnt[i, k]):
                y1 = h[i, k, j]; y0 = y1 - 1 if up[i, k, j] and j == 0 else h[i, k, j - 1] if j and not (up[i, k, j - 1] and not up[i, k, j]) else y1
                if y1 > y0:
                    for y in range(max(0, int(np.floor(y0 + .3))), min(n[1], max(int(np.floor(y0 + .3)) + 1, int(np.ceil(y1 - .3))))): out[i, y, k] = True


def solid(ps, lo, hi):
    """What of the box lo..hi is wood and what is air, one cell to a pixel [y, z, x], and the heights of the flat tops."""
    n = np.maximum(np.ceil((hi - lo) / U - .02).astype(int), 1); P = np.concatenate([(shapes.SHAPES[k].P @ A.T + t - lo) / U for k, A, t, _ in ps]); N = np.concatenate([shapes.SHAPES[k].N @ np.linalg.inv(A) for k, A, _, _ in ps]); f = np.zeros((n[1], n[2], n[0]), bool)
    for a in ((0, 1, 2), (1, 0, 2), (0, 2, 1)): o = np.zeros(n[list(a)], bool); _rays(P[..., a], N[:, a], n[list(a)], o); f |= np.transpose(o, [a.index(q) for q in (1, 2, 0)])
    flat = N[:, 1] > .95 * np.linalg.norm(N, axis=1); return binary_fill_holes(np.pad(f, 1))[1:-1, 1:-1, 1:-1], np.unique(np.round(P[flat, :, 1].mean(1), 2))


def _merge(g):
    """Few boxes that fill a grid of true cells [y, z, x]."""
    g = g.copy(); out = []
    while g.any():
        y, z, x = (int(q[0]) for q in np.nonzero(g)); best = None
        for order in ('xzy', 'zxy', 'yxz', 'yzx', 'xyz'):
            e = dict(x=x + 1, y=y + 1, z=z + 1)
            for o in order:
                while e[o] < dict(y=g.shape[0], z=g.shape[1], x=g.shape[2])[o]:
                    f = dict(e); f[o] += 1
                    if not g[y:f['y'], z:f['z'], x:f['x']].all(): break
                    e = f
            v = (e['x'] - x) * (e['y'] - y) * (e['z'] - z)
            if best is None or v > best[0]: best = (v, e)
        e = best[1]; g[y:e['y'], z:e['z'], x:e['x']] = False; out.append((x, y, z, e['x'], e['y'], e['z']))
    return out


def loose(ps, lo, hi, b):
    """Do these boxes miss so much of a thin or open thing (a net, a wheel of lamps, a line of washing) that one would look straight through it?"""
    f, _ = solid(ps, lo, hi); m = np.zeros(f.shape, bool)
    for x0, y0, z0, x1, y1, z1 in b: i, j, k = (np.floor((np.array(q) - lo) / U + .3).astype(int) for q in ((x0, y0, z0), (x1, y1, z1), (0, 0, 0))); m[max(i[1], 0):j[1] + 1, max(i[2], 0):j[2] + 1, max(i[0], 0):j[0] + 1] = True
    return (f & m).sum() < .75 * f.sum()


def parts(ps, lo, hi, most=9):
    """A handful of boxes [x0 y0 z0 x1 y1 z1] that follow the shape: seat and back, not one block of air."""
    if max(hi - lo) < .55: return []
    f, tops = solid(ps, lo, hi)
    if max(hi[0] - lo[0], hi[2] - lo[2]) < 1.3 and lo[1] > -.1: low = np.argmax(f, 0); f[(np.arange(len(f))[:, None, None] < low) & (low < 10) & f.any(0)] = True      # no crawling under chairs
    for gap, c, q, need in ((0, 2, 2, .3), (0, 4, 2, .26), (7, 2, 2, .3), (7, 4, 2, .26), (7, 4, 4, .22), (10, 8, 4, .2), (14, 8, 8, .18), (18, 16, 8, .15)):
        g = f | binary_closing(np.pad(f, ((gap, gap), (0, 0), (0, 0))), np.ones((gap + 1, 1, 1)))[gap:-gap] if gap else f
        v = np.pad(g, [(0, -g.shape[0] % q), (0, -g.shape[1] % c), (0, -g.shape[2] % c)]); v = v.reshape(v.shape[0] // q, q, v.shape[1] // c, c, v.shape[2] // c, c).mean((1, 3, 5)) >= need; b = _merge(v)
        if 0 < len(b) <= most: break
    else: return []
    out = []
    for x0, y0, z0, x1, y1, z1 in b:
        o = (y0 * q, z0 * c, x0 * c); y, z, x = np.nonzero(g[o[0]:y1 * q, o[1]:z1 * c, o[2]:x1 * c])
        if not len(x): continue
        top = o[0] + y.max() + 1; near = tops[np.abs(tops - top) < 1.2]; top = near[np.abs(near - top + .3).argmin()] if len(near) else top
        r = np.clip([lo[0] + (o[2] + x.min()) * U, lo[1] + (o[0] + y.min()) * U, lo[2] + (o[1] + z.min()) * U, lo[0] + (o[2] + x.max() + 1) * U, lo[1] + top * U, lo[2] + (o[1] + z.max() + 1) * U], [*lo, *lo], [*hi, *hi]); out.append([round(float(v), 3) for v in r])
    return out if len(out) > 1 or np.prod(np.array(out[0][3:]) - out[0][:3]) < .9 * np.prod(hi - lo) else []


# ---------------------------------------------------------------- recipes
def _item(s): return s if ':' in s else '#minecraft:' + s[1:] if s[0] == '#' else 'minecraft:' + s


def recipe(e):
    """(recipe, the thing one learns it from)"""
    rows, *over = e['recipe'].split(';')
    key = {**KEYS, **dict(o.split('=') for o in over)}; res = {'id': 'macondo:' + e['id'], 'count': 1}; cat = 'building' if e['group']['id'] in ('seat', 'room', 'kitchen') else 'misc'
    pat = [r.replace('.', ' ') for r in rows.split('/')]; w = max(len(r) for r in pat); pat = [r.ljust(w) for r in pat]; used = [c for c in dict.fromkeys(''.join(pat)) if c != ' ']; own = [o.split('=')[0] for o in over]
    first = next((c for c in used if c in own), None) or next((c for c in used if c not in COMMON), used[0])
    return {'type': 'minecraft:crafting_shaped', 'category': cat, 'pattern': pat, 'key': {c: _item(key[c]) for c in used}, 'result': res, 'show_notification': False}, _item(key[first])


def _json(folder, path, data):
    p = os.path.join(folder, *path.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, separators=(',', ':'))


def _learn(folder, name, need):
    """A recipe shows up in the book once one holds what it is made of."""
    r = 'macondo:' + name; need = need if isinstance(need, list) else [need]
    _json(folder, f'data/macondo/advancement/recipes/{name}.json', {'parent': 'minecraft:recipes/root', 'criteria': {'has_the_recipe': {'trigger': 'minecraft:recipe_unlocked', 'conditions': {'recipe': r}}, **{f'has_{i}': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': q}]}} for i, q in enumerate(need)}},
        'requirements': [['has_the_recipe', *(f'has_{i}' for i in range(len(need)))]], 'rewards': {'recipes': [r]}})


BASE = {'gui_light': 'side', 'display': {
    'gui': {'rotation': [0, 0, 0]}, 'ground': {'translation': [0, 3, 0], 'scale': [.5, .5, .5]}, 'fixed': {'rotation': [0, 180, 0], 'scale': [.85, .85, .85]}, 'head': {'translation': [0, 14, 0]}, 'on_shelf': {},
    'thirdperson_righthand': {'rotation': [75, -30, 0], 'translation': [0, 2.5, 0], 'scale': [.42, .42, .42]}, 'firstperson_righthand': {'rotation': [6, -32, 0], 'translation': [-1, 3.6, 0], 'scale': [.42, .42, .42]}, 'firstperson_lefthand': {'rotation': [6, 32, 0], 'translation': [-1, 3.6, 0], 'scale': [.42, .42, .42]}}}


def write(folder):
    """folder: the mod's resources. Returns the shapes the catalogue needs."""
    for d in ('assets/macondo/items', 'data/macondo/recipe', 'data/macondo/advancement'): shutil.rmtree(os.path.join(folder, *d.split('/')), ignore_errors=True)
    out, names, groups, keys = [], {}, {}, {}
    for e in entries():
        ps, n0, light, cells = pieces(e); lo, hi = objects._bounds(ps); d = hi - lo; base = furn.kind_of(e['call'][0], e['call'][2]) if e['call'] and e['call'][0] != 'painting' else e['id']; keys.update((q[0], 1) for q in ps)
        hard = e['mount'] == 'floor' and not e['walk'] and bool(d[1] > .4 and max(d[0], d[2]) > .35); f8 = lambda v: [round(float(q), 3) for q in v]; pt = parts(ps, lo, hi); open_ = bool(pt) and bool(loose(ps, lo, hi, pt)); pt = pt if hard or not open_ else []; g = e['group']; groups.setdefault(g['id'], g)
        thing = {'k': e['id'], 'p': [{'m': k, 't': [int(v) for v in np.frombuffer(np.concatenate([A, t[:, None]], 1).astype('>f4').tobytes(), '>i4')], **({'l': int(l)} if l else {})} for k, A, t, l in ps], 'b': f8([*lo, *hi])}
        if pt: thing['h'] = [v for b in pt for v in b]
        if e['click']: thing['c'] = e['click']
        if hard: thing['f'] = objects.HARD + 16 * open_
        out.append({'id': e['id'], 'group': g['id'], **({'mount': e['mount']} if e['mount'] != 'floor' else {}), **({'light': light} if light else {}), **({'cells': cells} if cells else {}), **({'of': base} if base != e['id'] else {}), **({'shown': n0} if n0 < len(ps) else {}), **({'stuff': e['stuff']} if e['stuff'] != 'wood' else {}), **({'look': e['look']} if e['look'] else {}), **({'cut': e['cut']} if e['cut'] else {}), **({'sharp': True} if e['sharp'] else {}), 'thing': thing})
        names['item.macondo.' + e['id']] = e['name']; _json(folder, f'assets/macondo/items/{e["id"]}.json', {'model': {'type': 'minecraft:special', 'base': 'macondo:item/' + e['stuff'], 'model': {'type': 'macondo:thing', 'kind': e['id']}}})
        if note := e['note'] or LORE.get(e['id']): names[f'item.macondo.{e["id"]}.note'] = note
        r, need = recipe(e); _json(folder, f'data/macondo/recipe/{e["id"]}.json', r); _learn(folder, e['id'], need)
    assert len(set(names.values())) == len(names), [n for n in names.values() if list(names.values()).count(n) > 1]
    _json(folder, 'data/macondo/catalog.json', {'groups': [{'id': g['id'], 'icon': g['icon']} for g in groups.values()], 'things': out})
    for s, t in STUFF.items(): _json(folder, f'assets/macondo/models/item/{s}.json', {**BASE, 'textures': {'particle': 'minecraft:block/' + t}})
    _json(folder, 'assets/macondo/items/bundle.json', {'model': {'type': 'minecraft:special', 'base': 'macondo:item/cloth', 'model': {'type': 'macondo:thing'}}})
    _json(folder, 'data/macondo/recipe/gold_nugget_from_goldfish.json', {'type': 'macondo:melting', 'category': 'misc', 'cookingtime': 200, 'experience': 0, 'ingredient': 'macondo:goldfish', 'result': {'id': 'minecraft:gold_nugget', 'count': 8}}); _learn(folder, 'gold_nugget_from_goldfish', 'macondo:goldfish')
    names.update({**OTHERS, 'block.macondo.thing': '马孔多的东西', 'item.macondo.bundle': '一包东西', 'macondo.hint.wall': '这个得挂墙上。', 'macondo.hint.ceiling': '这个得从上面吊下来。', 'macondo.hint.floor': '这个得站在什么上面。', 'macondo.hint.room': '这儿放不下。', **{'item.macondo.' + k: v for k, v in (l.split(' ', 1) for l in ALSO.strip().split('\n'))}, **{'itemGroup.macondo.' + g['id']: g['name'] for g in groups.values()}})
    _json(folder, 'assets/macondo/lang/zh_cn.json', names)                      # the other languages: tongues.py
    return list(keys)


def reach(w):
    """After objects.settle(w): things and answering boxes bigger than their cell can be pointed at from the free cells they reach into as well (as ThingBlockEntity does it for what a player puts down). Returns how many cells that takes."""
    more, known = {}, {e['id'] for e in entries()} | {l.split(' ')[0] for l in ALSO.strip().split('\n')}
    for (x, y, z), d in w.be.items():
        for t in d.get('T', []):
            if int(t.get('f', 0)) & objects.FIXED and t['p'] or t['p'] and t.get('k') not in known: continue
            b = [float(v) for v in t['b']]
            for i in range(int(np.floor(b[0] + .13)), int(np.floor(max(b[3] - .13, b[0] + .13))) + 1):
                for j in range(int(np.floor(b[1] + .13)), int(np.floor(max(b[4] - .13, b[1] + .13))) + 1):
                    for k in range(int(np.floor(b[2] + .13)), int(np.floor(max(b[5] - .13, b[2] + .13))) + 1):
                        if (i, j, k) != (0, 0, 0): more.setdefault((x + i, y + j, z + k), set()).add((512 - i) << 20 | (512 - j) << 10 | (512 - k))
    n = 0
    for (x, y, z), g in more.items():
        s = w._get(x, y, z)
        if s != 0 and s < objects.THING and bl.STATE_NAME[s] != 'light': continue
        w.a[y - Y0, z - Z0, x - X0] = objects._host_state(s); w.be.setdefault((x, y, z), {'T': []})['R'] = nbt.IntArray(sorted(g)); n += 1
    for (x, y, z), d in list(w.be.items()):                                     # a cell whose only box went elsewhere is empty again
        i = (y - Y0, z - Z0, x - X0); s = int(w.a[i]) - objects.THING
        if d.get('T') == [] and 'R' not in d and s in (0, 16): w.a[i] = objects._WATER if s else 0; del w.be[x, y, z]
    return n
