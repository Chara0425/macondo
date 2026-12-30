"""Furniture and interiors.

Every piece is a function  name(c, x, y, z, face='south', ...):
  c      any Canvas (the world or a frame of it)
  y      the first air layer above the floor, i.e. the block in which a chair stands
  face   the way the front of the piece looks (a chair: the way the sitter looks)
"wall piece"  origin (x, z) = the cell that touches the wall behind it, in the middle of its width; it grows to the front.
"free piece"  origin (x, z) = its middle cell.  "hung piece"  y = the cell just under the ceiling.
Even widths have the extra cell on the piece's own +x side (its left hand when it looks at you from the front: east for face='south').
Fine parts are block displays, everything one bumps into is a real block.  Props come from the map's resource pack: build the pack first.
"""
import functools
import inspect
import itertools
import json
import math
import os

from . import blocks as bl
from . import models, nbt, rp
from .blocks import S

_T = {'south': 0, 'west': 1, 'north': 2, 'east': 3}


_FULL = models.bake()['klass']
SKIP = 0.                  # leave out display parts whose longest side is under this (metres): .15 drops knobs and handles, for rows of equal houses


# ------------------------------------------------------------------ small tools
def _f(c, x, y, z, face): return c.frame(x, y, z, _T[face])


def _w(n):
    """Cells of a piece n wide, middle at 0."""
    return range(-((n - 1) // 2), n // 2 + 1)


def _d(f, x, y, z, state, s, yaw=0, pitch=0, vr=.5, bright=None):
    """Block model standing with its bottom centre on (x, y, z), scaled by s."""
    s = (s,) * 3 if isinstance(s, (int, float)) else s
    if max(s) < SKIP: return
    vr *= min(1, .3 + .75 * max(s))              # small parts vanish first: a knob at 12 blocks, a table at 30
    if not pitch and _FULL[f.w._get(*(math.floor(q) for q in f.ptc(x, y, z)))] == 1:                # a display takes the light of the cell it stands in:
        f.block_display(x, y + s[1] + .01, z, state, s, yaw, 0, (-.5, -1 - .01 / s[1], -.5), '{view_range:%.2ff}' % vr); return      # inside a solid block hold it by its top
    e = '' if pitch else 'width:%.2ff,height:%.2ff,' % (1.45 * max(s[0], s[2]), s[1])       # lets the game skip what is out of view
    if bright is not None: e += 'brightness:{sky:0,block:%d},' % bright
    f.block_display(x, y, z, state, s, yaw, pitch, extra='{%sview_range:%.2ff}' % (e, vr))


def _px(f, *parts, vr=.5, at=(0, 0, 0)):
    """Boxes in pixels of the origin cell (x0, y0, z0, x1, y1, z1, block), 16 to the metre."""
    for x0, y0, z0, x1, y1, z1, s in parts:
        _d(f, at[0] + (x0 + x1) / 32, at[1] + y0 / 16, at[2] + (z0 + z1) / 32, s, ((x1 - x0) / 16, (y1 - y0) / 16, (z1 - z0) / 16), vr=vr)


def _i(f, x, y, z, item, s=.5, yaw=0, flat=False, comp='{}', vr=.35):
    """Item picture: upright and looking south, or lying flat with its top to the north."""
    f.item_display(x, y + (.016 * s if flat else 0), z, item, s, yaw, -90 if flat else 0, components=comp, extra='{view_range:%.2ff}' % vr)


_bounds = {}


def _size(name):
    """Bounds of a prop in metres around the display's own point, and the turn that brings its front to the south."""
    if name not in _bounds:
        p = os.path.join(rp.NS, 'models', 'item', name + '.json')
        if not os.path.exists(p): return (-.5, -.5, -.5, .5, .5, .5), 180
        m = json.load(open(p, encoding='utf-8')); lo, hi = [9e9] * 3, [-9e9] * 3
        for e in m['elements']:
            R, o = _turn(e.get('rotation'))
            for i in range(8):
                v = [e['to' if i >> k & 1 else 'from'][k] - o[k] for k in range(3)]
                v = [sum(R[a][b] * v[b] for b in range(3)) + o[a] for a in range(3)]
                lo = [min(a, b) for a, b in zip(lo, v)]; hi = [max(a, b) for a, b in zip(hi, v)]
        t = m['display']['fixed'].get('rotation', [0, 0, 0])[1]
        _bounds[name] = tuple((v - 8) / 16 for v in lo + hi), 180 - t
    return _bounds[name]


def _turn(r):
    if not r: return ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (8, 8, 8)
    ang = (r['axis'], r['angle']) if 'axis' in r else max((('x', r.get('x', 0)), ('y', r.get('y', 0)), ('z', r.get('z', 0))), key=lambda t: abs(t[1]))
    return models._rot(*ang), r.get('origin', (8, 8, 8))


def prop(c, x, y, z, name, size, yaw=0, hang=False, vr=.6):
    """One of the map's props, standing on height y (hang=True: hanging from height y) with its middle over (x, z).
    size = its longest side in metres; yaw 0 = front to the south."""
    b, t = _size(name); k = size / max(b[3] - b[0], b[4] - b[1], b[5] - b[2])
    cx, cz = (b[0] + b[3]) / 2 * k, (b[2] + b[5]) / 2 * k; a = math.radians(yaw)
    dx, dz = cx * math.cos(a) - cz * math.sin(a), cx * math.sin(a) + cz * math.cos(a)
    c.prop(x - dx, y - (b[4] if hang else b[1]) * k, z - dz, name, k, yaw + t, extra='{view_range:%.2ff}' % vr)


def shelf(c, x, y, z, face='south', items=(), wood='dark_oak', low=True):
    """One wall shelf block with up to three things on it. items: ids, (id, components) pairs or None."""
    out = []
    for k, it in enumerate(items):
        if it is None: continue
        i, comp = it if isinstance(it, tuple) else (it, None)
        d = {'Slot': nbt.Byte(k), 'id': i if ':' in i else 'minecraft:' + i, 'count': 1}
        if comp: d['components'] = nbt.snbt(comp) if isinstance(comp, str) else comp
        out.append(d)
    c.set(x, y, z, S(f'{wood}_shelf', facing=face), {'Items': out, 'align_items_to_bottom': nbt.Byte(1 if low else 0)})


def bottle(color):
    """Item of a glass bottle with coloured contents, for shelf(): color as 0xRRGGBB."""
    return 'potion', '{"minecraft:potion_contents":{custom_color:%d}}' % color


def lamp(c, x, y, z, level=12):
    """Invisible light, for lamps that are displays or props."""
    c.set(x, y, z, S('light', level=level))


def _st(wood): return f'stripped_{wood}_log' if wood not in ('bamboo', 'crimson', 'warped') else f'stripped_{wood}_block' if wood == 'bamboo' else f'stripped_{wood}_stem'


# ------------------------------------------------------------------ chairs and benches
def chair(c, x, y, z, face='south', kind='ladder', wood='dark_oak', seat=None, yaw=0):
    """One chair, 1x1, free piece; face = the way the sitter looks. yaw turns the light kinds a little (degrees).
    kind: 'ladder' (slats), 'cane' (tall, light seat and back), 'hide' (the Caribbean taburete, cowhide on a frame), 'velvet' (parlour, wool of
    colour `seat`), 'stool', 'arm' (upholstered armchair, colour `seat`), 'stair' (one stair block), 'bentwood' (prop), 'wicker' (rocking-chair prop)."""
    f = _f(c, x, y, z, face); p = _st(wood)
    def px(*parts):
        for x0, y0, z0, x1, y1, z1, s in parts:
            a = math.radians(yaw); u, v = (x0 + x1) / 32 - .5, (z0 + z1) / 32 - .5
            _d(f, .5 + u * math.cos(a) - v * math.sin(a), y0 / 16, .5 + u * math.sin(a) + v * math.cos(a), s, ((x1 - x0) / 16, (y1 - y0) / 16, (z1 - z0) / 16), yaw)
    if kind == 'stair': f.set(0, 0, 0, f'{wood}_stairs[facing=north]'); return
    if kind == 'bentwood': prop(f, .5, 0, .5, 'bentwood_chair', 1.0, yaw); return
    if kind == 'wicker': prop(f, .5, 0, .5, 'wicker_rocking_chair', 1.35, yaw); return
    if kind == 'arm':
        w = f'{seat or "red"}_wool'
        px((1.5, 2, 2, 14.5, 7.5, 14, w), (1.5, 2, 1, 14.5, 18, 4.5, w), (0, 1.5, 1.5, 2.8, 11, 14.5, w), (13.2, 1.5, 1.5, 16, 11, 14.5, w),
           (3, 7.5, 4.5, 13, 9, 13.5, f'{seat or "red"}_terracotta'), (.6, 0, 1.6, 15.4, 2, 14, p)); return
    if kind == 'stool':
        px((3.5, 6.5, 3.5, 12.5, 8, 12.5, seat or p), (4, 0, 4, 5.5, 6.5, 5.5, p), (10.5, 0, 4, 12, 6.5, 5.5, p), (4, 0, 10.5, 5.5, 6.5, 12, p), (10.5, 0, 10.5, 12, 6.5, 12, p)); return
    h = {'ladder': 17, 'cane': 20, 'hide': 16, 'velvet': 19}[kind]
    s = {'ladder': p, 'cane': 'birch_planks', 'hide': seat or 'brown_mushroom_block', 'velvet': f'{seat or "red"}_wool'}[kind]
    px((3, 0, 2.6, 4.4, h, 4, p), (11.6, 0, 2.6, 13, h, 4, p), (3, 0, 11.6, 4.4, 7, 13, p), (11.6, 0, 11.6, 13, 7, 13, p),
       (2.6, 7, 2.8, 13.4, 8.6 if kind != 'velvet' else 9.2, 13.4, s))
    if kind == 'ladder': px((4.4, 10, 2.9, 11.6, 12, 3.7, p), (4.4, 14, 2.9, 11.6, 16.4, 3.7, p))
    if kind == 'hide': px((4.4, 9.6, 2.9, 11.6, 15.6, 3.8, s))
    if kind in ('cane', 'velvet'): px((4.4, 11, 2.7, 11.6, h - 1.6, 3.8, s), (2.6, h - 1.6, 2.4, 13.4, h, 4.2, p))


def bench(c, x, y, z, face='south', w=3, kind='plank', wood='spruce', seat=None):
    """Bench w blocks long, 1 deep, free piece. kind: 'plank' (a board on two trestles), 'settle' (stairs with closed ends), 'waiting' (slatted back, iron legs)."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0], _w(w)[-1]
    if kind == 'settle':
        for i in _w(w): f.set(i, 0, 0, f'{wood}_stairs[facing=north]')
        _px(f, (a * 16 - .8, 0, .5, a * 16 + .8, 13, 15.5, _st(wood)), (b * 16 + 15.2, 0, .5, b * 16 + 16.8, 13, 15.5, _st(wood))); return
    p = _st(wood); L, R = a * 16 + 1, b * 16 + 15
    if kind == 'plank':
        _px(f, (L, 6.6, 4, R, 8.2, 12, seat or f'{wood}_planks'), (L + 3, 0, 5, L + 4.6, 6.6, 11, p), (R - 4.6, 0, 5, R - 3, 6.6, 11, p), (L + 4.6, 2.6, 7.4, R - 4.6, 3.8, 8.6, p)); return
    m = 'polished_blackstone'
    _px(f, (L, 7.4, 3.5, R, 8.6, 6.8, p), (L, 7.4, 7.3, R, 8.6, 10.6, p), (L, 7.4, 11.1, R, 8.6, 14, p), (L, 11, 2, R, 13.4, 3, p), (L, 14.2, 1.6, R, 16.6, 2.6, p),
        (L + 1, 0, 3, L + 2, 7.4, 13, m), (R - 2, 0, 3, R - 1, 7.4, 13, m), (L + 1, 7.4, 1.6, L + 2, 16.6, 2.4, m), (R - 2, 7.4, 1.6, R - 1, 16.6, 2.4, m),
        (L + .8, 11, 3, L + 1.8, 12, 13, m), (R - 1.8, 11, 3, R - .8, 12, 13, m))


def sofa(c, x, y, z, face='south', w=3, color='green', wood='dark_oak'):
    """Upholstered settee w blocks wide, 1 deep, wall piece: carved back rail, cushions, bolsters."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; s = f'{color}_wool'; p = _st(wood)
    _px(f, (a + 1, 0, 2, a + 3, 3, 4, p), (b - 3, 0, 2, b - 1, 3, 4, p), (a + 1, 0, 12, a + 3, 3, 14, p), (b - 3, 0, 12, b - 1, 3, 14, p), (a + .6, 2.6, 1.6, b - .6, 5, 14.6, p),
        (a + 2, 8, 1.6, b - 2, 18, 4.4, s), (a + 1, 17.4, 1, b - 1, 19.2, 4.8, p), (a + 5 * w, 19.2, 1.2, b - 5 * w, 20.8, 4.6, p),
        (a, 5, 2, a + 2.6, 12, 14.4, p), (b - 2.6, 5, 2, b, 12, 14.4, p))
    for i in _w(w): _px(f, (i * 16 + .4 + (2.2 if i * 16 == a else 0), 5, 3, i * 16 + 15.6 - (2.2 if i * 16 + 16 == b else 0), 8.8, 14.2, s))
    _px(f, (a + 2.8, 8.8, 5, a + 6.6, 12.6, 13, f'{color}_terracotta'), (b - 6.6, 8.8, 5, b - 2.8, 12.6, 13, f'{color}_terracotta'))


def rocking_chair(c, x, y, z, face='south', yaw=0):
    """Wicker rocking chair (prop), 1x1, free piece."""
    prop(_f(c, x, y, z, face), .5, 0, .5, 'wicker_rocking_chair', 1.35, yaw)


def hammock(c, x, y, z, face='south', color='red', w=3, posts=False):
    """Hammock slung along x, w metres from rope end to rope end (3 to 6: the distance between the two walls or posts); free piece, origin on the floor under its middle.
    color 'red' or 'white' = the prop, stretched to w; any other wool colour = striped cloth made of displays, w=3. posts=True adds its own two posts (then keep w at 3.4 for 4 cells)."""
    f = _f(c, x, y, z, face)
    if posts:
        for e in (-1, 1): _px(f, (8 + e * (w * 8 + 1.4) - 1.6, 0, 6.4, 8 + e * (w * 8 + 1.4) + 1.6, 32, 9.6, _st('spruce')))
    if color in ('red', 'white'):
        b, t = _size(f'hammock_{color}'); k = w / (b[3] - b[0]); f.prop(.5, .5 - b[1], .5, f'hammock_{color}', (k, 1, 1), t, extra='{view_range:.8f}'); return
    n = 6; L = w * 16; xs = [L * (i / n - .5) for i in range(n + 1)]; ys = [9 + 17 * (2 * i / n - 1) ** 2 for i in range(n + 1)]
    for i in range(n):
        dx, dy = xs[i + 1] - xs[i], ys[i + 1] - ys[i]; ln = math.hypot(dx, dy); mx, my = (xs[i] + xs[i + 1]) / 2, (ys[i] + ys[i + 1]) / 2
        for k, (z0, z1, s) in enumerate(((2.5, 6, color), (6, 10, 'white'), (10, 13.5, color))):
            tilt = .9 if k != 1 else 0
            f.block_display(.5 + mx / 16, (my + tilt) / 16, (z0 + z1) / 32, f'{s}_wool', ((z1 - z0) / 16, .05, ln / 16 + .02), 90, math.degrees(math.atan2(dy, dx)) , extra='{view_range:.6f}')


# ------------------------------------------------------------------ tables
def table(c, x, y, z, face='south', w=2, d=1, wood='spruce', kind='plain', cloth='white'):
    """Table w long (x) and d deep, one block high, free piece; things stand on it at y+1.05.
    kind: 'plain' (boards on turned legs), 'trestle' (rough, crossed feet), 'cloth' (cloth over the edges, colour `cloth`), 'stone' (thick slab on two blocks)."""
    f = _f(c, x, y, z, face); X, Z = _w(w), _w(d); a, b, t, u = X[0] * 16, X[-1] * 16 + 16, Z[0] * 16, Z[-1] * 16 + 16; p = _st(wood)
    if kind == 'stone':
        for i in X:
            for k in Z: f.set(i, 0, k, 'smooth_stone_slab[type=top]')
        _px(f, (a + 3, 0, t + 3, a + 9, 8, u - 3, 'stone_bricks'), (b - 9, 0, t + 3, b - 3, 8, u - 3, 'stone_bricks')); return
    base = 'spruce_trapdoor' if wood in ('spruce', 'oak', 'jungle', 'acacia', 'bamboo') else 'dark_oak_trapdoor'
    for i in X:
        for k in Z: f.set(i, 0, k, f'{base}[half=top,facing=north]')
    n = max(1, round(w / 2)); q = (b - a + 1) / n
    if kind == 'cloth':
        for j in range(n): _px(f, (a - .6 + j * (q + .2 / n), 10, t - .6, a - .6 + (j + 1) * (q + .2 / n), 16.5, u + .6, f'{cloth}_wool'))
    else:
        for j in range(n): _px(f, (a - .5 + j * q, 15.6, t - .5, a - .5 + (j + 1) * q, 16.7, u + .5, f'{wood}_planks'))
        _px(f, (a + 1, 11.4, t + 1, b - 1, 13, t + 2, p), (a + 1, 11.4, u - 2, b - 1, 13, u - 1, p))
    if kind == 'trestle':
        for e in (a + 5, b - 7): _px(f, (e, 0, t + 1, e + 2, 1.6, u - 1, p), (e, 1.6, (t + u) / 2 - 2, e + 2, 13, (t + u) / 2 + 2, p))
        _px(f, (a + 7, 5, (t + u) / 2 - 1, b - 7, 7, (t + u) / 2 + 1, p)); return
    for e in (a + 1, b - 3.2):
        for g in (t + 1, u - 3.2): _px(f, (e, 0, g, e + 2.2, 13, g + 2.2, p))


def table_round(c, x, y, z, wood='dark_oak', cloth=None, size=16, h=15):
    """Small round table on one leg, 1x1, free piece; size and height h in pixels, top at y + h/16. cloth: a wool colour that falls to the floor."""
    r = size / 2; p = _st(wood); top = f'{wood}_planks'
    def ring(y0, y1, k, s): _px(c.frame(x, y, z), (8 - r * k, y0, 8 - r * k * .5, 8 + r * k, y1, 8 + r * k * .5, s), (8 - r * k * .5, y0, 8 - r * k, 8 + r * k * .5, y1 - .02, 8 + r * k, s), (8 - r * k * .8, y0, 8 - r * k * .8, 8 + r * k * .8, y1 - .04, 8 + r * k * .8, s))
    if cloth: ring(.4, h, 1, f'{cloth}_wool'); ring(h - 4, h + .3, 1.06, 'white_wool'); return
    ring(h - 1.4, h, 1, top)
    _px(c.frame(x, y, z), (6.9, 1.4, 6.9, 9.1, h - 1.4, 9.1, p), (3.5, 0, 6.8, 12.5, 1.6, 9.2, p), (6.8, 0, 3.5, 9.2, 1.5, 12.5, p))


def table_low(c, x, y, z, face='south', w=2, wood='dark_oak'):
    """Low table w x 1, half a block high, free piece; things stand at y+.56."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16 + 1, _w(w)[-1] * 16 + 15; p = _st(wood)
    for i in _w(w): f.set(i, 0, 0, f'{wood}_slab')
    _px(f, (a - .8, 7.6, .2, b + .8, 9, 15.8, f'{wood}_planks'))


def dining_table(c, x, y, z, face='south', seats=16, wood='dark_oak', cloth='white', chairs='cane', places=True, d=2):
    """Long laid table, long side along x, free piece. seats: an even number, one at each end and the rest along the sides, so it is (seats-2)/2 long;
    16 seats: 7 x 2 table, 9 x 4 with the chairs. chairs: a kind of chair() or None. Origin: middle cell of the back row of the table."""
    f = _f(c, x, y, z, face); w = (seats - 2) // 2; X = _w(w); a, b = X[0], X[-1]; tz = d / 2
    t = f.frame(0, 0, 0)
    table(t, 0, 0, (d - 1) // 2, 'south', w, d, wood, 'cloth' if cloth else 'plain', cloth or 'white'); top = 1.045
    if cloth: _px(f, (a * 16 + 2, 16.5, d * 8 - 2.5, b * 16 + 14, 16.8, d * 8 + 2.5, 'red_wool'))
    if chairs:
        for i in X: chair(f, i, 0, -1, 'south', chairs, wood); chair(f, i, 0, d, 'north', chairs, wood)
        chair(f, a - 1, 0, 0, 'east', chairs, wood); chair(f, b + 1, 0, d - 1, 'west', chairs, wood)
    if places:
        for i in X:
            prop(f, i + .5, top, .27, 'plate_setting', .62, 180, vr=.4); prop(f, i + .5, top, d - .27, 'plate_setting', .62, 0, vr=.4)
        prop(f, a + .22, top, tz, 'plate_setting', .6, 90, vr=.4); prop(f, b + .78, top, tz, 'plate_setting', .6, -90, vr=.4)
        prop(f, .5, top, tz, 'soup_tureen', .5, vr=.4); prop(f, .5 + w * .25, top, tz, 'candelabra', .62, vr=.4); prop(f, .5 - w * .25, top, tz, 'candelabra', .62, vr=.4)
        if w > 4: prop(f, .5 + w * .125, top, tz, 'bread_basket', .42, vr=.4); _d(f, .5 - w * .125, top, tz, 'potted_red_tulip', .7)


def side_table(c, x, y, z, face='south', wood='dark_oak', kind='drawer', thing=None):
    """Bedside or hall table, 1x1, wall piece, top at y+.94. kind 'drawer' or 'crate'. thing: a prop to put on it ('oil_lamp', 'candlestick', ...)."""
    f = _f(c, x, y, z, face); p = _st(wood)
    if kind == 'crate': f.set(0, 0, 0, 'barrel[facing=up]'); h = 1
    else:
        h = .94
        _px(f, (1, 13.6, 0, 15, 15, 14.4, f'{wood}_planks'), (2, 8, .8, 14, 13.6, 13.4, p), (3, 9, 13.4, 13, 12.8, 14, f'{wood}_planks'), (7.3, 10.3, 14, 8.7, 11.6, 14.9, 'gold_block'),
            (2, 0, 1, 3.4, 8, 2.4, p), (12.6, 0, 1, 14, 8, 2.4, p), (2, 0, 12, 3.4, 8, 13.4, p), (12.6, 0, 12, 14, 8, 13.4, p), (2.4, 3, 1.6, 13.6, 4, 13, p))
    if thing: prop(f, .5, h, .45, thing, .55, vr=.4)
    if thing in ('oil_lamp', 'candlestick'): lamp(f, 0, 1, 0, 10)


def desk(c, x, y, z, face='south', wood='dark_oak', items=('oil_lamp',), w=3):
    """Writing desk w (3) wide, 1 deep, wall piece: two pedestals with drawers, green leather top, papers, inkwell. The sitter's chair belongs at z+1, looking 'north'."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0], _w(w)[-1]; p = _st(wood)
    for i in _w(w): f.set(i, 0, 0, f'{"dark_oak" if wood != "spruce" else "spruce"}_trapdoor[half=top,facing=north]')
    _px(f, (a * 16 - .4, 15, 0, b * 16 + 16.4, 16.5, 16.6, f'{wood}_planks'), (a * 16 + 3, 16.5, 3.5, b * 16 + 13, 16.7, 15, 'green_terracotta'))
    for e in (a * 16, b * 16):
        _px(f, (e + .5, 0, 1, e + 15.5, 15, 15.4, p), *((e + 1.6, 1.4 + k * 4.5, 15.4, e + 14.4, 5.2 + k * 4.5, 16.1, f'{wood}_planks') for k in range(3)),
            *((e + 7.3, 2.6 + k * 4.5, 16.1, e + 8.7, 3.8 + k * 4.5, 16.8, 'gold_block') for k in range(3)))
    top = 1.045
    _i(f, .5, top, .62, 'paper', .5, 8, True); _i(f, .78, top + .012, .55, 'writable_book', .42, -14, True); _d(f, 1.05, top, .3, 'black_candle', .55); _i(f, 1.05, top + .2, .3, 'feather', .3, 20)
    for k, it in enumerate(items): prop(f, a + .5 + k * .75 if k < 1 else b + .45, top, .42, it, .55, vr=.4)
    if 'oil_lamp' in items: lamp(f, a, 1, 0, 11)


# ------------------------------------------------------------------ beds
def bed_simple(c, x, y, z, face='south', color='white', blanket='brown', wood='spruce', head=True):
    """Single bed, 1 x 2, wall piece: the head end touches the wall, the foot looks to `face`. blanket: wool colour of the cover."""
    f = _f(c, x, y, z, face); f.bed(0, 0, 1, 'north', color); p = _st(wood)
    _px(f, (-.3, 5, 10, 16.3, 9.6, 31.6, f'{blanket}_wool'), (-.3, 9.1, 9, 16.3, 10.1, 13, 'white_wool'))
    if head: _px(f, (0, 0, 0, 1.6, 17, 1.6, p), (14.4, 0, 0, 16, 17, 1.6, p), (1.6, 10, .3, 14.4, 15.6, 1.3, f'{wood}_planks'), (0, 0, 30.6, 1.6, 11, 32.2, p), (14.4, 0, 30.6, 16, 11, 32.2, p), (1.6, 6, 31, 14.4, 9, 32, f'{wood}_planks'))


def cot(c, x, y, z, face='south', cloth='white'):
    """Folding canvas cot of the poor, 1 x 2, wall piece: crossed legs, sagging canvas, a folded sheet."""
    f = _f(c, x, y, z, face); p = _st('spruce')
    _px(f, (1, 7, 1, 2.6, 8.6, 31, p), (13.4, 7, 1, 15, 8.6, 31, p), (2.6, 6.8, 1.4, 13.4, 7.6, 30.6, f'{cloth}_wool'), (3, 7.6, 2, 13, 9.8, 7.6, 'white_wool'), (2.4, 7.4, 22, 13.6, 9, 30, 'light_gray_wool'))
    for e in (5, 26): _px(f, (3, 0, e, 4.6, 7, e + 1.6, p), (11.4, 0, e, 13, 7, e + 1.6, p), (3, 2, e + .3, 13, 3.2, e + 1.3, p))


def straw_mat(c, x, y, z, face='south', blanket='red'):
    """Sleeping mat (petate) on the floor, 1 x 2, wall piece, with a rolled blanket."""
    f = _f(c, x, y, z, face)
    _px(f, (.6, 0, .5, 15.4, .9, 31, 'bamboo_mosaic'), (2, .9, 2, 14, 3.4, 6.4, 'white_wool'), (1.4, .9, 18, 14.6, 1.9, 29, f'{blanket}_wool'))


def _double(f, color, blanket, sheet='white'):
    """Two beds side by side with one cover, cells x 0..1, z 0..1."""
    for i in (0, 1): f.bed(i, 0, 1, 'north', color)
    _px(f, (-.4, 4, 11, 32.4, 9.8, 32.2, f'{blanket}_wool'), (-.4, 9.2, 10, 32.4, 10.4, 14.6, f'{sheet}_wool'), (2, 9, 1.6, 14.6, 12, 8, 'white_wool'), (17.4, 9, 1.6, 30, 12, 8, 'white_wool'))


def bed_brass(c, x, y, z, face='south', color='white', blanket='white', metal='gold_block'):
    """Double brass bed, 2 x 2 (x and x+1), wall piece with the head to the wall: posts with knobs, rails, rods."""
    f = _f(c, x, y, z, face); _double(f, color, blanket)
    for z0, h in ((-.2, 22), (32, 15)):
        for e in (-.6, 31): _px(f, (e, 0, z0, e + 1.6, h, z0 + 1.6, metal), (e - .5, h, z0 - .5, e + 2.1, h + 2.6, z0 + 2.1, metal))
        _px(f, (1, h - 2.4, z0 + .3, 31, h - 1.2, z0 + 1.3, metal), (1, 8.6, z0 + .3, 31, 9.6, z0 + 1.3, metal))
        for k in range(5): _px(f, (5.4 + k * 5, 9.6, z0 + .45, 6.2 + k * 5, h - 2.4 + (1.2 if k == 2 else 0), z0 + 1.15, metal))


def bed_canopy(c, x, y, z, face='south', wood='dark_oak', color='white', blanket='red', drape='white', h=44):
    """Double four-poster, 2 x 2 (x and x+1), nearly 3 high, wall piece with the head to the wall: carved headboard, cloth roof, valance, gathered curtains.
    h: height in pixels, needs a clear 3 blocks."""
    f = _f(c, x, y, z, face); _double(f, color, blanket); p = _st(wood); w = f'{drape}_wool'
    _px(f, (0, 0, -.2, 32, 22, 1.4, f'{wood}_planks'), (5, 22, -.2, 27, 25, 1.4, p), (11, 25, -.2, 21, 27, 1.4, p), (0, 3, 31, 32, 8, 32.8, p))
    for e in (-1, 30.6):
        for g in (-.4, 31.2): _px(f, (e, 0, g, e + 2.4, h, g + 2.4, p), (e - .5, 12, g - .5, e + 2.9, 14, g + 2.9, p))
    _px(f, (-1.6, h, -1, 33.6, h + 1.6, 34.2, p), (-1.2, h + 1.6, -.6, 33.2, h + 2.6, 33.8, w),
        (-1.8, h - 5, 33.4, 33.8, h + .4, 34.4, w), (-2, h - 5, -.8, -1, h + .4, 34, w), (33, h - 5, -.8, 34, h + .4, 34, w))
    for e, k in ((-1.8, 1), (30, -1)): _px(f, (e, 1, 30, e + 3.8, h - 4, 34, w), (e, 1, 1.4, e + 3.4, h - 4, 7, w), (e - .4, 15, 29.6, e + 4.2, 17, 34.4, f'{blanket}_wool'))


def bed_net(c, x, y, z, face='south', double=True, color='white', blanket='white', wood='dark_oak', net='glass', h=42):
    """Bed under a mosquito net, 2 x 2 (or 1 x 2 with double=False), 3 high, wall piece. net: 'glass' = clear tulle walls on a frame, 'prop' = the net hanging from a hoop (3.5 high over a double bed, 2.9 over a single one)."""
    f = _f(c, x, y, z, face); W = 32 if double else 16; p = _st(wood)
    if double: _double(f, color, blanket)
    else: bed_simple(f, 0, 0, 0, 'south', color, blanket, wood, False)
    _px(f, (0, 0, -.2, W, 18, 1.2, f'{wood}_planks'), (3, 18, -.2, W - 3, 20, 1.2, p))
    if net == 'prop': prop(f, W / 32, .05, 1.05, 'mosquito_net', 3.5 if double else 2.9, 0 if double else 90, vr=.8); return
    g = 'white_stained_glass'
    for e in (-1.2, W): _px(f, (e, 0, 32, e + 1.2, h, 33.2, p), (e, 0, -.2, e + 1.2, h, 1, p), (e, h - 1.2, .8, e + 1.2, h, 32, p))
    _px(f, (0, h - 1.2, 32, W, h, 33.2, p), (0, h - 1.2, -.2, W, h, 1, p))
    _px(f, (-.7, .4, .4, -.4, h - .4, 32.4, g), (W + .4, .4, .4, W + .7, h - .4, 32.4, g), (-.6, h - .2, .2, W + .6, h, 32.8, g), (-.6, .4, 32.5, W * .32, h - .4, 32.8, g), (W * .68, .4, 32.5, W + .6, h - .4, 32.8, g))
    _px(f, (-1, 0, 31, 2.4, h - 6, 34, 'white_wool'), (W - 2.4, 0, 31, W + 1, h - 6, 34, 'white_wool'))


def bed_child(c, x, y, z, face='south', blanket='light_blue', toy=True):
    """Child's bed, white painted wood, 1 x 2, wall piece."""
    f = _f(c, x, y, z, face); f.bed(0, 0, 1, 'north', 'white'); p = 'stripped_pale_oak_log'
    _px(f, (-.3, 5, 11, 16.3, 9.6, 31, f'{blanket}_wool'), (-.3, 9.2, 9.6, 16.3, 10.2, 13.6, 'white_wool'), (2.6, 9, 2, 13.4, 11.6, 7.6, 'white_wool'))
    for g, h in ((-.2, 18), (30.8, 13)): _px(f, (-.6, 0, g, 1, h, g + 1.6, p), (15, 0, g, 16.6, h, g + 1.6, p), (1, h - 7, g + .4, 15, h - 1.4, g + 1.2, 'pale_oak_planks'), (4, h - 1.4, g + .4, 12, h + .6, g + 1.2, 'pale_oak_planks'))
    if toy: prop(f, .5, .6, 1.5, 'toy_monkey_drum', .4, 20, vr=.4)


def crib(c, x, y, z, face='south', blanket='pink', veil=True):
    """Cradle with rails and a small veil, 1 x 2 (length along z), wall piece."""
    f = _f(c, x, y, z, face); p = 'stripped_pale_oak_log'; q = 'pale_oak_planks'
    _px(f, (1, 5, 2, 15, 7, 28, q), (1.6, 7, 2.6, 14.4, 9, 27.4, 'white_wool'), (1.8, 9, 12, 14.2, 9.8, 27, f'{blanket}_wool'), (3.4, 9, 4, 12.6, 10.6, 8.6, 'white_wool'))
    for e in (.4, 14.2):
        for g in (1.4, 27.2): _px(f, (e, 1, g, e + 1.4, 17, g + 1.4, p))
        _px(f, (e + .2, 14.6, 2.8, e + 1.2, 16, 27.2, p), *((e + .4, 7, 5.6 + k * 4.2, e + 1, 14.6, 6.2 + k * 4.2, p) for k in range(5)))
    for g in (1.6, 27.4): _px(f, (1.8, 8, g, 14.2, 15.4, g + 1, q), (.4, 0, g - 1, 15.6, 1.4, g + 2, p))
    if veil: _px(f, (7.4, 16, 1, 8.6, 34, 2.2, p), (7.4, 33, 2.2, 8.6, 34, 9, p), (.2, 14, 1.8, 1, 32, 12, 'white_stained_glass'), (15, 14, 1.8, 15.8, 32, 12, 'white_stained_glass'), (.2, 32, 1.8, 15.8, 32.6, 12, 'white_wool'))


def hospital_bed(c, x, y, z, face='south', chart=True):
    """White iron bed with a chart, 1 x 2, wall piece."""
    f = _f(c, x, y, z, face); f.bed(0, 0, 1, 'north', 'white'); m = 'iron_block'
    _px(f, (-.2, 5, 12, 16.2, 9.5, 31, 'white_wool'), (2.6, 9, 2, 13.4, 11.4, 7.6, 'white_wool'), (-.2, 9.2, 10.4, 16.2, 10, 13.4, 'light_gray_wool'))
    for g, h in ((-.2, 20), (31.2, 14)):
        _px(f, (-.4, 0, g, .6, h, g + 1, m), (15.4, 0, g, 16.4, h, g + 1, m), (-.4, h - 1, g, 16.4, h, g + 1, m), (.6, 8, g + .2, 15.4, 8.7, g + .8, m), *((3.6 + k * 4, 8.7, g + .25, 4.2 + k * 4, h - 1, g + .75, m) for k in range(3)))
    if chart: _i(f, .5, .62, 2.05, 'paper', .34)


# ------------------------------------------------------------------ cupboards and shelves
def wardrobe(c, x, y, z, face='south', wood='dark_oak', dresses=('red', 'black', 'white')):
    """Wardrobe, 2 wide (x and x+1), 1 deep, 2.6 high, wall piece. Its doors open; clothes hang inside."""
    f = _f(c, x, y, z, face); p = _st(wood); q = f'{wood}_planks'
    f.door(0, 0, 0, 'north', wood, 'left'); f.door(1, 0, 0, 'north', wood, 'right')
    _px(f, (0, 0, 0, 1.2, 32, 13, q), (30.8, 0, 0, 32, 32, 13, q), (-.6, 32, -.2, 32.6, 34.4, 17, p), (-1.4, 34.4, -.2, 33.4, 36.4, 18, q), (7, 36.4, 13, 25, 39, 16.4, p), (11, 39, 13.4, 21, 41, 16, p),
        (0, 0, 13, 32, 1.6, 16.8, p), (2, 28, 5.6, 30, 28.8, 6.4, p))
    for k, col in enumerate(dresses): _px(f, (5 + k * 8, 10 - k % 2 * 3, 3, 10.5 + k * 8, 25, 9, f'{col}_wool'), (6.6 + k * 8, 25, 4.6, 8.9 + k * 8, 28, 7.4, f'{col}_wool'), vr=.2)


def chest_of_drawers(c, x, y, z, face='south', wood='dark_oak', w=2, mirror=False, items=True):
    """Chest of drawers w wide, 1 deep, 1 high, wall piece, with doily, vase and optional gilt mirror above (needs 3 high)."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; q = f'{wood}_planks'; p = _st(wood)
    for i in _w(w): f.set(i, 0, 0, q)
    _px(f, (a - .8, 16, 0, b + .8, 17, 17.4, p), (a - .4, 0, 15.6, b + .4, 1.6, 17, p))
    for k in range(3):
        for i in _w(w): _px(f, (i * 16 + 1, 2.4 + k * 4.6, 15.8, i * 16 + 15, 6.2 + k * 4.6, 16.7, p), (i * 16 + 7.2, 3.7 + k * 4.6, 16.7, i * 16 + 8.8, 4.9 + k * 4.6, 17.5, 'gold_block'))
    if items:
        _px(f, (a + 5, 17, 4, b - 5, 17.25, 13, 'white_wool')); _d(f, a / 16 + .5, 1.075, .5, 'potted_white_tulip', .75); prop(f, b / 16 - .45, 1.07, .5, 'candlestick', .45, vr=.4)
    if mirror: mirror_wall(f, 0, 1, 0, 'south', 2 if w % 2 == 0 else 1, y0=5)


def mirror_wall(c, x, y, z, face='south', w=1, y0=0, frame='gold_block', h=24):
    """Gilt mirror on the wall behind, w wide, h pixels high, starting y0 pixels above the cell's floor; wall piece, 1 pixel deep."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16 + 2, _w(w)[-1] * 16 + 14
    _px(f, (a, y0, 0, b, y0 + h, .7, frame), (a + 1.6, y0 + 1.6, .7, b - 1.6, y0 + h - 1.6, .95, 'light_blue_stained_glass'), (a + 1.6, y0 + 1.6, .6, b - 1.6, y0 + h - 1.6, .8, 'white_concrete'),
        ((a + b) / 2 - 4, y0 + h, 0, (a + b) / 2 + 4, y0 + h + 2, .9, frame))


def bookcase(c, x, y, z, face='south', w=3, h=3, wood='dark_oak', gaps=.35, cornice=True):
    """Wall of books w wide, h high, 1 deep, wall piece: bookshelves mixed with half-empty ones (share `gaps`), wooden cornice and plinth."""
    f = _f(c, x, y, z, face); r = c.w.rng; a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16
    for i in _w(w):
        for j in range(h):
            if r.random() < gaps: f.set(i, j, 0, S('chiseled_bookshelf', facing='south', **{f'slot_{k}_occupied': bool(r.random() < .72) for k in range(6)}))
            else: f.set(i, j, 0, 'bookshelf')
    p = _st(wood)
    _px(f, (a - 1, 0, 0, a + .6, h * 16, 16.8, p), (b - .6, 0, 0, b + 1, h * 16, 16.8, p), (a - .6, 0, 15.8, b + .6, 1.4, 17.2, p), vr=.7)
    if cornice: _px(f, (a - 1.6, h * 16 - .6, 0, b + 1.6, h * 16 + 1.4, 17.6, p), (a - 2.4, h * 16 + 1.4, 0, b + 2.4, h * 16 + 3, 18.6, f'{wood}_planks'), vr=.7)


def shelf_row(c, x, y, z, face='south', w=3, rows=2, wood='spruce', things=('bread', 'honey_bottle', 'decorated_pot'), fill=.9, gap=1):
    """Wall shelves w wide and `rows` high (gap blocks apart, first one at y), wall piece, filled at random from `things` (item ids or bottle(colour))."""
    f = _f(c, x, y, z, face); r = c.w.rng
    for j in range(rows):
        for i in _w(w): shelf(f, i, j * gap, 0, 'south', [things[int(r.integers(len(things)))] if r.random() < fill else None for _ in range(3)], wood)


def sideboard(c, x, y, z, face='south', wood='dark_oak', w=3, china=True):
    """Buffet w wide, 1 deep, wall piece, 1 high and with china=True two plate shelves above (3 high)."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; p = _st(wood)
    for i in _w(w):
        f.set(i, 0, 0, f'{wood}_planks')
        _px(f, (i * 16 + 1.2, 2.4, 15.7, i * 16 + 14.8, 10.6, 16.6, p), (i * 16 + 3.6, 4.6, 16.4, i * 16 + 12.4, 8.6, 16.9, f'{wood}_planks'), (i * 16 + 1.2, 11.4, 15.7, i * 16 + 14.8, 14.8, 16.6, p), (i * 16 + 7.3, 12.6, 16.6, i * 16 + 8.7, 13.8, 17.4, 'gold_block'))
    _px(f, (a - 1, 16, 0, b + 1, 17.2, 17.6, p), (a - .6, 0, 15.6, b + .6, 1.6, 17.2, p))
    prop(f, .5, 1.08, .55, 'soup_tureen', .5, vr=.4); prop(f, a / 16 + .4, 1.08, .55, 'coffee_pot', .4, 30, vr=.4)
    if china:
        shelf_row(f, 0, 2, 0, 'south', w, 1, wood, ('bowl', 'flower_pot', 'white_shulker_box', 'glass_bottle'), 1)
        _px(f, (a - 1, 17, 0, a + .4, 49, 5.6, p), (b - .4, 17, 0, b + 1, 49, 5.6, p), (a - 1.6, 48, 0, b + 1.6, 50, 6.6, p))
        for i in range(w * 2): _d(f, a / 16 + .25 + i * .5, 1.12, .14, 'heavy_weighted_pressure_plate' if i % 2 else 'birch_pressure_plate', (.44, .5, .44), 0, 82)


def trunk(c, x, y, z, face='south', kind='chest', items=()):
    """Clothes chest at a bed's foot, 1x1, free piece; a real chest with `items` in it."""
    _f(c, x, y, z, face).chest(0, 0, 0, 'south', items, kind)


# ------------------------------------------------------------------ kitchen
def _candle(f, x, y, z, s=.9, lit=True, color=''):
    """Candle on a display (real candles need a block below), with a flame that glows."""
    _d(f, x, y, z, f'{color}{"_" if color else ""}candle', (s, s * .85, s), bright=14 if lit else None)
    if lit: _d(f, x, y + s * .85 * 6.4 / 16, z, 'ochre_froglight', (s * .045, s * .13, s * .045), 45, bright=15)


def _fire(f, x, y, z, s=.6, logs=True):
    """Burning wood without smoke or sound: displays; bottom centre at (x, y, z)."""
    if logs:
        for k, (dx, a) in enumerate(((-.12, 78), (.12, 100), (0, 90))): f.block_display(x, y + (.13 if k == 2 else 0) * s / .6, z + dx, 'dark_oak_log[axis=x]', (s * 1.1, s * .24, s * .24), a - 90, extra='{view_range:.5f}')
    _d(f, x, y + .1 * s, z, 'fire', (s, s * .8, s), 0, bright=15)


def pot(c, x, y, z, s=.4, lid=False):
    """Black iron cooking pot (a small cauldron), bottom centre at the free point (x, y, z)."""
    _d(c, x, y, z, 'cauldron', (s, s * .85, s)); _d(c, x, y + s * .66, z, 'brown_concrete' if not lid else 'polished_blackstone', (s * .78, .02, s * .78))


def pan(c, x, y, z, s=.36, metal='waxed_copper_block', yaw=0):
    """Pan hanging flat against a wall, bottom to the viewer (south): centre of the disc at (x, y, z), handle up."""
    for a, b in ((s, s * .56), (s * .56, s), (s * .84, s * .84)): _d(c, x, y - b / 2, z, metal, (a, b, .045 + a * .02), yaw)
    _d(c, x, y + s * .45, z, 'polished_blackstone', (.045, s * .75, .03), yaw)


def stove(c, x, y, z, face='south', w=5, body='bricks', plaster='calcite', wood='dark_oak', pots=True):
    """Kitchen range of a big house, w (5 or more) wide, 1 deep, 4 high, wall piece: two fires under a stone top, a bread oven at each end,
    plastered hood with a beam and copper pans. Leave the ceiling at y+4 or run a chimney up from (0, y+4)."""
    f = _f(c, x, y, z, face); X = list(_w(w)); a, b = X[0], X[-1]; st = 'brick_stairs' if body == 'bricks' else 'mud_brick_stairs'; hs = 'smooth_quartz_stairs' if plaster in ('calcite', 'smooth_quartz') else st
    for i in X:
        f.set(i, 0, 0, body)
        if i in (a, b): f.fill(i, 1, 0, i, 2, 0, body); f.set(i, 3, 0, f'{st}[facing=north]')
        else:
            f.set(i, 2, 0, f'{hs}[facing=north,half=top]'); f.set(i, 3, 0, f'{hs}[facing=north]' if i in (a + 1, b - 1) else plaster)
    mid = X[1:-1]; m = 'coal_block'
    for i in (mid[0], mid[-1]):                                                     # fire holes in the front
        _px(f, (i * 16 + 2, 1.6, 15.6, i * 16 + 14, 11, 16.15, m), (i * 16 + 4, 11, 15.6, i * 16 + 12, 12.6, 16.15, m), (i * 16 + 1, 0, 15.8, i * 16 + 15, 1.6, 18, 'smooth_stone'))
        _d(f, i + .5, .1, 1.012, 'fire', (.62, .5, .04), bright=15); f.block_display(i + .5, .1, 1.06, 'dark_oak_log[axis=x]', (.6, .12, .12), extra='{view_range:.5f}')
    _px(f, (mid[0] * 16 - .3, 16, 0, mid[-1] * 16 + 16.3, 17.2, 17.4, 'smooth_stone'))
    for i in (mid[0], mid[-1]): _px(f, (i * 16 + 2, 17.2, 3, i * 16 + 14, 17.6, 14, 'polished_blackstone'))
    for i in (a, b):                                                                # oven mouths, wood stacks below
        _px(f, (i * 16 + 2.5, 18, 15.6, i * 16 + 13.5, 26, 16.15, m), (i * 16 + 4.5, 26, 15.6, i * 16 + 11.5, 28, 16.15, m), (i * 16 + 1.6, 16.6, 15.6, i * 16 + 14.4, 18, 18, 'smooth_stone'),
            (i * 16 + 3, 18, 16.1, i * 16 + 13, 20.4, 16.35, 'magma_block'), (i * 16 + 1, 1, 15.5, i * 16 + 15, 13.6, 16.1, m))
        for k in range(5): _d(f, i + (.24, .5, .76, .37, .63)[k], (.08, .08, .08, .32, .32)[k], .9, 'oak_log[axis=z]', (.25, .25, .34))
    _px(f, (mid[0] * 16 - 1, 39, 12.6, mid[-1] * 16 + 17, 42, 17.6, _st(wood)), vr=.8)     # beam with pans
    n = 2 * len(mid)
    for k in range(n): px = mid[0] + .28 + k * (len(mid) - .56) / (n - 1); pan(f, px, 2.02 - .12 * (k % 2), 1.13, .24 + .1 * ((k * 5) % 3) / 2, 'waxed_copper_block' if k % 3 else 'polished_blackstone')
    if pots: pot(f, mid[0] + .45, 1.1, .5, .52); pot(f, mid[-1] + .5, 1.1, .55, .42, True); prop(f, .5, 1.08, .6, 'coffee_pot', .42, -30, vr=.4)
    lamp(f, mid[0], 1, 0, 11); lamp(f, mid[-1], 1, 0, 11)


def hearth(c, x, y, z, face='south', smoke=True):
    """Cooking place of a hut, 2 wide (x and x+1), 1 deep, wall piece: adobe bench, open fire with a hanging pot, grinding stone, gourds."""
    f = _f(c, x, y, z, face); p = _st('spruce')
    f.set(0, 0, 0, 'packed_mud'); f.set(1, 0, 0, 'mud_bricks')
    _px(f, (-.6, 13.4, 0, 32.6, 16.4, 17, 'packed_mud'), (3, 2, 15.5, 13, 10, 16.2, 'coal_block'))
    f.set(0, 1, 0, 'campfire[lit=true]') if smoke else (_fire(f, .5, 1.02, .5, .6), lamp(f, 0, 1, 0, 13))
    for k, (u, v) in enumerate(((1.5, 3), (13.5, 3), (1.5, 13.6), (13.5, 13.6))): _px(f, (u - 1.6, 16.4, v - 1.6, u + 1.6, 19.4 + k % 2, v + 1.6, 'cobblestone'))
    _px(f, (-.6, 16, 7, .8, 45, 8.4, p), (15.2, 16, 7, 16.6, 45, 8.4, p), (-1.4, 44, 7, 17.4, 45.6, 8.4, p), (7.7, 37, 7.4, 8.3, 44, 8, 'polished_blackstone')); pot(f, .5, 1.8, .47, .52)
    _d(f, 1.45, 1.06, .42, 'stone', (.5, .16, .72), 8); _d(f, 1.45, 1.22, .3, 'stone', (.52, .09, .1), 8); _d(f, 1.45, 1.22, .56, 'yellow_concrete_powder', (.34, .02, .3), 8)
    _d(f, 1.84, 1.03, .8, 'flower_pot', .5)


def kitchen_table(c, x, y, z, face='south', w=3, d=2, wood='spruce'):
    """Big work table with food, w x d, free piece."""
    table(c, x, y, z, face, w, d, wood); f = _f(c, x, y, z, face); a = _w(w)[0]; t = 1.05; r = c.w.rng; z1 = _w(d)[0]
    _d(f, a + .55, t, z1 + .5, 'birch_pressure_plate', (.8, .8, .6), 6); _i(f, a + .5, t + .06, z1 + .5, 'bread', .5, 20, True); _i(f, a + .8, t + .07, z1 + .62, 'iron_sword', .4, 60, True)
    prop(f, a + w - .55, t, z1 + .45, 'mango_basket', .6, 20, vr=.4); _d(f, a + 1.5, t, z1 + .35, 'decorated_pot', .4); _i(f, a + 1.35, t, z1 + .8, 'carrot', .36, 40, True); _i(f, a + 1.75, t, z1 + .82, 'potato', .34, -20, True)
    if d > 1: _i(f, a + .5, t, z1 + 1.5, 'cooked_chicken', .5, 10, True); _d(f, a + w - .5, t, z1 + 1.45, 'composter[level=0]', (.42, .3, .42), 12); _d(f, a + w - .5, t + .2, z1 + 1.45, 'red_concrete_powder', (.34, .08, .34), 12); _i(f, a + 1.55, t, z1 + 1.55, 'cod', .5, 70, True)


SACK = {'coffee': ('stripped_jungle_wood', 'brown_concrete_powder'), 'rice': ('mushroom_stem', 'white_concrete_powder'), 'maize': ('stripped_jungle_wood', 'yellow_concrete_powder'),
        'beans': ('stripped_jungle_wood', 'red_concrete_powder'), 'flour': ('mushroom_stem', 'snow_block'), 'salt': ('mushroom_stem', 'calcite'), 'coal': ('packed_mud', 'coal_block'), 'closed': ('stripped_jungle_wood', None)}


def sack(c, x, y, z, kind='coffee', s=1., yaw=0):
    """Open sack standing on (x, y, z) (a free point, middle of the sack), about .75 wide and .8 high at s=1. kind: coffee rice maize beans flour salt coal closed."""
    b, fill = SACK[kind]
    def q(y0, h, w, d, m, a=0): _d(c, x, y + y0 * s, z, m, (w * s, h * s, d * s), yaw + a)
    q(0, .1, .6, .54, b); q(.06, .4, .74, .62, b); q(.1, .3, .62, .74, b); q(.44, .16, .6, .54, b)
    if fill: q(.58, .1, .7, .62, b); q(.6, .1, .54, .48, fill); q(.66, .07, .3, .28, fill, 30)
    else: q(.58, .1, .36, .3, b); q(.66, .05, .22, .2, 'packed_mud'); q(.7, .14, .34, .2, b, 15)


def sacks(c, x, y, z, face='south', w=3, kinds=('coffee', 'rice', 'maize', 'beans')):
    """Row of open sacks along a wall, w wide, 1 deep, wall piece, some closed ones lying on top."""
    f = _f(c, x, y, z, face); r = c.w.rng
    for i in _w(w):
        sack(f, i + .5, 0, .48, kinds[int(r.integers(len(kinds)))], .95 + .15 * r.random(), float(r.uniform(-12, 12)))
        if i % 2 and w > 2: sack(f, i + .95, .78, .34, 'closed', .8, float(r.uniform(-20, 20)))


def pantry(c, x, y, z, face='south', w=3, wood='spruce'):
    """Larder w wide, 1 deep, 3 high, wall piece: big jars and sacks on the floor, two shelves of small jars, things hanging from the top board."""
    f = _f(c, x, y, z, face); r = c.w.rng; X = _w(w)
    for k, i in enumerate(X):
        if k % 2 == 0: f.set(i, 0, 0, 'decorated_pot[facing=south]')
        else: sack(f, i + .5, 0, .5, ('flour', 'maize', 'beans')[k // 2 % 3])
    shelf_row(f, 0, 1, 0, 'south', w, 2, wood, ('honey_bottle', 'decorated_pot', bottle(0x7a1f12), bottle(0xd8a030), 'orange_shulker_box', 'bread', 'brown_candle', 'white_shulker_box', 'red_mushroom_block'), .95)
    a, b = X[0] * 16, X[-1] * 16 + 16; _px(f, (a, 47, 0, b, 48.6, 14, f'{wood}_planks'), (a - .8, 0, 0, a + .5, 48, 5, _st(wood)), (b - .5, 0, 0, b + .8, 48, 5, _st(wood)))
    for k, i in enumerate(X):
        u = i + .5
        if k % 3 == 0: _px(f, (u * 16 - .2, 42, 9, u * 16 + .2, 47, 9.4, 'white_wool')); _d(f, u, 2.2, .58, 'red_terracotta', (.24, .42, .22)); _d(f, u, 2.12, .58, 'bone_block', (.07, .1, .07))         # ham
        elif k % 3 == 1:
            for j in range(4): _d(f, u + (.06 if j % 2 else -.06), 2.42 + j * .12, .6, 'bone_block', .13, 30)                                                                              # garlic
        else: prop(f, u, 2.95, .58, 'banana_bunch', .6, hang=True, vr=.4)


def water_jars(c, x, y, z, face='south', wood='spruce'):
    """Water stand (tinajero), 1 wide, 1 deep, 2.6 high, wall piece: a porous stone drips into a big clay jar; fern, dipper, tin cup."""
    f = _f(c, x, y, z, face); p = _st(wood)
    _px(f, *((e, 0, g, e + 1.6, 40, g + 1.6, p) for e in (0, 14.4) for g in (.6, 13.8)), (-.6, 40, 0, 16.6, 41.6, 16, f'{wood}_planks'), (0, 21, 1, 16, 22.4, 15.4, f'{wood}_planks'),
        (2, 26, 2.6, 14, 34, 14, 'dripstone_block'), (3.6, 23.4, 4.4, 12.4, 26, 12.2, 'dripstone_block'), (6, 22, 6.6, 10, 23.4, 10, 'dripstone_block'), (3.4, 33.8, 4, 12.6, 34.3, 12.6, 'blue_ice'))
    f.set(0, 0, 0, 'decorated_pot[facing=south]'); _d(f, .5, 2.6, .5, 'fern', .8); _d(f, .88, 1.42, .84, 'moss_block', (.2, .05, .16)); _d(f, .2, 1.4, .84, 'iron_block', (.12, .14, .12), 20)


def washbasin(c, x, y, z, face='south', wood='dark_oak', mirror=True):
    """Washstand, 1 wide, 1 deep, 3 high with its mirror, wall piece: marble top, china bowl and jug, towel, chamber pot below."""
    f = _f(c, x, y, z, face); p = _st(wood); w = 'smooth_quartz'
    _px(f, *((e, 0, g, e + 1.4, 12, g + 1.4, p) for e in (1.4, 13.2) for g in (1.4, 12)), (1.6, 3, 1.6, 14.4, 4, 13.2, f'{wood}_planks'), (1, 9, 1, 15, 12.2, 13.8, f'{wood}_planks'), (.4, 12.2, .2, 15.6, 13.6, 14.6, 'calcite'), (.4, 13.6, .1, 15.6, 17, 1, 'calcite'),
        (4, 13.6, 4, 12, 14.4, 12, w), (3, 14.4, 3, 13, 16.8, 4, w), (3, 14.4, 12, 13, 16.8, 13, w), (3, 14.4, 4, 4, 16.8, 12, w), (12, 14.4, 4, 13, 16.8, 12, w), (4, 15.4, 4, 12, 15.9, 12, 'light_blue_stained_glass'),
        (15.2, 4, 3, 16.2, 12, 11, 'white_wool'), (15.4, 6, 2.9, 16.4, 7, 11.1, 'red_wool'))
    _px(f, (1, 13.6, 1.4, 4, 18.6, 4.4, w), (1.6, 18.6, 2, 3.4, 20.4, 3.8, w), (1.2, 20.4, 1.6, 3.8, 21.2, 4.6, w), (.9, 15.4, 1.3, 4.1, 16.4, 4.5, 'blue_wool'))
    prop(f, .5, .25, .45, 'chamberpot', .42, vr=.3)
    if mirror: _px(f, (3.4, 24, 0, 12.6, 40, .8, p), (4.6, 25.2, .8, 11.4, 38.8, 1, 'white_concrete'), (4.6, 25.2, 1, 11.4, 38.8, 1.2, 'light_blue_stained_glass'), (6, 40, 0, 10, 41.6, 1, p))


# ------------------------------------------------------------------ textiles, floors, screens
RUG = {'persian': ('red', 'black', 'orange', 'white', 'blue'), 'blue': ('blue', 'white', 'yellow', 'light_gray', 'red'), 'green': ('green', 'brown', 'yellow', 'white', 'red'),
       'rose': ('pink', 'white', 'magenta', 'light_gray', 'green'), 'wayuu': ('red', 'black', 'yellow', 'white', 'orange'), 'straw': ('yellow', 'brown', 'white', 'orange', 'brown'), 'brown': ('brown', 'black', 'orange', 'yellow', 'red')}


def rug(c, x0, z0, x1, z1, y, pattern='persian', kind=None):
    """Carpet over the cells x0..x1, z0..z1 lying in layer y (the first air layer). pattern: a key of RUG = field, border, line, light, accent.
    kind: 'medallion' (woven borders and lozenges, muted colours, thin displays; default), 'stripes' (across the length, default for 'wayuu'), 'hide' (a spotted cow skin),
    'blocks' (real carpet blocks: border and lozenge, for big halls), 'runner' (real carpet blocks with an edge line)."""
    A, B, C, D, E = RUG[pattern]; w, d = x1 - x0 + 1, z1 - z0 + 1; mx, mz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2; m = min(w, d); r = c.w.rng
    kind = kind or ('stripes' if pattern == 'wayuu' else 'medallion'); t = lambda q: f'{q}_terracotta'
    if kind in ('blocks', 'runner'):
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        for i in range(x0, x1 + 1):
            for k in range(z0, z1 + 1):
                e = min(i - x0, x1 - i, k - z0, z1 - k); n = abs(i - cx) / (w / 2 - 1) + abs(k - cz) / (d / 2 - 1) if m >= 5 else 9
                c.set(i, y, k, f'{B if e == 0 else A if kind == "runner" else D if n < .4 else E if n < .75 else C if e == 1 and (i + k) % 2 else A}_carpet')
        return
    def lay(n, x, z, sx, sz, q, yaw=0): _d(c, x, y + .002, z, q, (sx, .008 + .008 * n, sz), yaw, vr=.8)
    if kind == 'hide':
        for n, (u, v, a, b, g) in enumerate(((0, .02, .5, .66, 0), (0, -.06, .6, .4, 4), (-.02, .16, .62, .32, -5), (-.27, .3, .16, .26, 38), (.27, .31, .16, .26, -38), (-.27, -.27, .14, .24, -34), (.28, -.26, .14, .24, 36), (0, -.38, .22, .2, 45), (0, .42, .06, .26, 6))): lay(n * .3, mx + u * w, mz + v * d, a * w, b * d, 'brown_terracotta', g)
        for n, (u, v, a, b, g) in enumerate(((-.12, .1, .2, .3, 14), (-.16, .16, .22, .16, -20), (.15, -.12, .16, .22, -24), (.2, -.06, .14, .12, 10), (.1, .24, .12, .09, 30), (0, -.36, .07, .16, 0))): lay(3 + n * .3, mx + u * w, mz + v * d, a * w, b * d, 'white_terracotta', g)
        return
    L = d >= w; W_, D_ = w - .3, d - .3
    lay(0, mx, mz, W_ + (0 if L else .16), D_ + (.16 if L else 0), 'white_wool'); lay(1, mx, mz, W_, D_, t(B))
    if kind == 'stripes':
        ln = D_ if L else W_; n = max(7, int(ln * 2.4)) | 1; q = ln / n; seq = (A, C, A, D, A, E, A, C, A, B)
        for k in range(n):
            o = -ln / 2 + (k + .5) * q; col = seq[min(k, n - 1 - k) % 10]; h = q * (1.02 if col == A else .6)
            lay(2 if col == A else 3, mx if L else mx + o, mz + o if L else mz, W_ if L else h, h if L else D_, t(col))
        return
    b = .13 * m ** .5
    lay(2, mx, mz, W_ - b, D_ - b, t(C)); lay(3, mx, mz, W_ - b * 1.6, D_ - b * 1.6, t(B)); lay(4, mx, mz, W_ - b * 3.4, D_ - b * 3.4, t(D)); lay(5, mx, mz, W_ - b * 3.8, D_ - b * 3.8, t(A))
    iw, idd = W_ - b * 3.8, D_ - b * 3.8; k = min(iw, idd); n = max(1, round(max(iw, idd) / k)); 
    for j in range(n):
        o = (j - (n - 1) / 2) * max(iw, idd) / n; X, Z = (mx, mz + o) if L else (mx + o, mz); s = k * .6 if n == 1 else k * .56
        for q, f_, col in ((6, 1, B), (7, .86, E), (8, .56, D), (9, .44, A), (10, .2, C)): lay(q, X, Z, s * f_, s * f_, t(col), 45)
        if k > 1.2: lay(11, X, Z, s * .62, .05, t(C)); lay(12, X, Z, .05, s * .62, t(C))
    for u in (-1, 1):
        for v in (-1, 1): lay(6, mx + u * (iw / 2 - b * .8), mz + v * (idd / 2 - b * .8), b * 1.1, b * 1.1, t(E), 45); lay(7, mx + u * (iw / 2 - b * .8), mz + v * (idd / 2 - b * .8), b * .55, b * .55, t(D), 45)


def tiles(c, x0, z0, x1, z1, y, pattern='star', border='polished_blackstone'):
    """Cement-tile floor laid INTO the floor layer y over x0..x1, z0..z1 (replaces blocks). pattern: 'star' (grey-white-teal), 'blue', 'sun' (yellow and brown),
    'check' (black and white), 'brick' (red clay, laid in rings), 'diamond' (clay with white crosses). border: block of the outer ring or None."""
    g = {'star': 'light_gray', 'blue': 'light_blue', 'sun': 'brown'}.get(pattern)
    for i in range(x0, x1 + 1):
        for k in range(z0, z1 + 1):
            u, v = i - x0, k - z0
            if g: s = f'{g}_glazed_terracotta[facing={(("south", "west"), ("east", "north"))[v % 2][u % 2]}]'
            elif pattern == 'check': s = 'polished_blackstone' if (u + v) % 2 else 'calcite'
            elif pattern == 'diamond': s = 'smooth_quartz' if (u + v) % 4 == 0 and (u - v) % 4 == 0 else 'polished_granite' if (u + v) % 2 else 'terracotta'
            else: s = ('terracotta', 'bricks', 'terracotta', 'polished_granite')[min(u, x1 - i, v, z1 - k) % 4]
            if border and (i in (x0, x1) or k in (z0, z1)): s = border
            c.set(i, y, k, s)


def curtains(c, x, y, z, face='south', w=3, h=3, color='red', open=.3, sheer=True, wood='dark_oak'):
    """Curtains in front of a window, w wide, h high from the floor layer y, wall piece (the cell in front of the window wall, half a block deep).
    open: share of the width that stays free in the middle. sheer: a thin white veil across."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; s = f'{color}_wool'; H = h * 16; n = max(2, round((b - a) * (1 - open) / 2 / 5)); q = (b - a) * (1 - open) / 2 / n
    _px(f, (a - 2, H - 3, 2.4, b + 2, H - 1.8, 3.6, _st(wood)), (a - 3, H - 3.4, 2, a - 2, H - 1.4, 4, 'gold_block'), (b + 2, H - 3.4, 2, b + 3, H - 1.4, 4, 'gold_block'), (a - 1, H - 7, 4.2, b + 1, H - .4, 5.2, s), (a - 1, H - 8, 4.4, b + 1, H - 7, 5.1, 'yellow_wool'), vr=.7)
    for k in range(n):
        g = .2 + 1.3 * (k % 2)
        _px(f, (a + k * q, .4, 1.6 + g, a + (k + 1) * q + .3, H - 3, 3.4 + g, s), (b - (k + 1) * q - .3, .4, 1.6 + g, b - k * q, H - 3, 3.4 + g, s), vr=.7)
    m = n * q; _px(f, (a - .3, H * .42, 1.4, a + m + .6, H * .42 + 1.6, 5.4, 'yellow_wool'), (b - m - .6, H * .42, 1.4, b + .3, H * .42 + 1.6, 5.4, 'yellow_wool'))
    if sheer: _px(f, (a + m, .4, 1.4, b - m, H - 3, 1.7, 'white_stained_glass'))


def divider(c, x, y, z, face='south', panels=4, cloth='pink_glazed_terracotta', wood='dark_oak'):
    """Folding screen of `panels` leaves, about .75 wide each, 1.9 high, zigzag along x, free piece."""
    f = _f(c, x, y, z, face); t = 28; L = .76; x0 = .5 - panels * L * math.cos(math.radians(t)) / 2
    for k in range(panels):
        yaw = t if k % 2 else -t; dx = L * math.cos(math.radians(t)); cx = x0 + (k + .5) * dx
        _d(f, cx, .06, .5, _st(wood), (L, 1.86, .05), yaw)
        for j in (0, 1): _d(f, cx, .2 + j * .82, .5, cloth, (L - .16, .78, .075), yaw)


def ladder_towel(c, x, y, z, face='south'):
    """Towel ladder leaning on the wall, 1 wide, 2 high, wall piece."""
    f = _f(c, x, y, z, face); f.block_display(.5, 0, .42, 'ladder[facing=south]', (.7, 1.8, .5), 0, 0, extra='{view_range:.4f}'); _px(f, (3.4, 12, 2, 12.6, 21, 3.4, 'white_wool'), (4.4, 5, 2, 11.6, 12, 3.2, 'light_blue_wool'))


# ------------------------------------------------------------------ lights
def chandelier(c, x, y, z, kind='brass', drop=1, arms=8):
    """Hanging light, y = the cell under the ceiling, `drop` cells of chain above the lamp body (which fills the next cell down, about 1.5 wide).
    kind: 'brass' (candles on curved arms), 'crystal' (two rings, glass drops), 'wheel' (cart wheel with oil lanterns, for inns), 'iron' (forged ring, church), 'electric' (globes, 1900s)."""
    f = c.frame(x, y, z); ch = 'waxed_copper_chain' if kind in ('brass', 'crystal', 'electric') else 'iron_chain'
    for k in range(drop): f.set(0, -k, 0, ch)
    b = -drop; m = {'brass': 'gold_block', 'crystal': 'gold_block', 'electric': 'gold_block', 'iron': 'polished_blackstone', 'wheel': _st('spruce')}[kind]
    R = {'brass': .72, 'crystal': .78, 'iron': .95, 'wheel': .9, 'electric': .62}[kind]; lamp(f, 0, b, 0, 15)
    lv = (.42, .42) if kind != 'crystal' else (.3, .62)
    _d(f, .5, b + .1, .5, m, (.09, .92, .09)); _d(f, .5, b + .18, .5, m, (.24, .2, .24), 45); _d(f, .5, b, .5, m, .12, 45)
    n = arms // 2
    for k in range(n): _d(f, .5, b + lv[0], .5, m, (2 * R, .055, .055), k * 180 / n)
    for k in range(arms):
        t = k * 2 * math.pi / arms; px, pz = .5 + R * math.cos(t), .5 + R * math.sin(t)
        if kind == 'wheel':
            if k % 2 == 0: _d(f, px, b - .3, pz, 'lantern[hanging=true]', .75, bright=15)
        elif kind == 'electric': _d(f, px, b + lv[0], pz, m, (.1, .14, .1), 45); _d(f, px, b + lv[0] - .22, pz, 'pearlescent_froglight', .2, 45, bright=15)
        else: _d(f, px, b + lv[0] + .03, pz, m, (.15, .04, .15), 45); _candle(f, px, b + lv[0] + .07, pz)
        if kind == 'crystal': _d(f, px, b + lv[0] - .26, pz, 'light_blue_stained_glass', (.07, .22, .07), 45, bright=13)
        if kind in ('wheel', 'iron'):                                                   # the rim
            u = t + math.pi / arms; _d(f, .5 + R * math.cos(math.pi / arms) * math.cos(u), b + lv[0] - .02, .5 + R * math.cos(math.pi / arms) * math.sin(u), m, (2 * R * math.sin(math.pi / arms) + .06, .09, .07), math.degrees(u) + 90)
    if kind == 'crystal':
        for k in range(4): t = (k + .5) * math.pi / 2; px, pz = .5 + .42 * math.cos(t), .5 + .42 * math.sin(t); _candle(f, px, b + .7, pz); _d(f, px, b + .46, pz, 'light_blue_stained_glass', (.07, .22, .07), 45, bright=13)
        for k in (0, 1): _d(f, .5, b + .66, .5, m, (.88, .045, .045), 45 + 90 * k)


def wall_lamp(c, x, y, z, face='south', kind='sconce'):
    """Light on the wall behind the cell. kind: 'sconce' (brass, two candles), 'lantern' (iron arm), 'oil' (glass chimney on a shelf), 'electric' (globe of 1910)."""
    f = _f(c, x, y, z, face); g = 'gold_block'; lamp(f, 0, 0, 0, {'sconce': 11, 'lantern': 13, 'oil': 11, 'electric': 14}[kind])
    if kind == 'sconce':
        _px(f, (6.4, 4, 0, 9.6, 12, .8, g), (3, 5, 3.4, 13, 6, 4.4, g), (7.4, 5.2, .8, 8.6, 6, 4, g))
        for e in (3.4, 12.6): _px(f, (e - 1.4, 6, 2.5, e + 1.4, 6.6, 5.3, g)); _candle(f, e / 16, .41, .24)
    elif kind == 'lantern': _px(f, (7.2, 6, 0, 8.8, 15, .8, 'polished_blackstone'), (7.5, 13.4, .8, 8.5, 14.4, 9, 'polished_blackstone'), (7.6, 9, .8, 8.4, 13.4, 1.6, 'polished_blackstone')); _d(f, .5, .2, .5, 'lantern[hanging=true]', .8, bright=15)
    elif kind == 'oil': _px(f, (4, 3, 0, 12, 4, 7, _st('dark_oak')), (6, 4, 2, 10, 6.6, 6, g), (6.6, 6.6, 2.6, 9.4, 8, 5.4, 'orange_stained_glass')); _d(f, .5, .5, .25, 'pearlescent_froglight', (.12, .2, .12), bright=15); _d(f, .5, .42, .25, 'glass', (.2, .5, .2))
    else: _px(f, (6.4, 6, 0, 9.6, 10, .8, g), (7.4, 7.4, .8, 8.6, 8.6, 5, g), (7, 8.6, 3.4, 9, 9.6, 5.4, g)); _d(f, .5, .6, .275, 'pearlescent_froglight', .28, 45, bright=15)


def oil_lamp(c, x, y, z, size=.55, level=11):
    """Table oil lamp (prop) standing on the free point (x, y, z), with real light in that cell."""
    prop(c, x, y, z, 'oil_lamp', size, vr=.5); lamp(c, math.floor(x), math.floor(y + .02), math.floor(z), level)


def candles(c, x, y, z, n=3, color='white', lit=True):
    """Group of n (1-4) real candles on the block below."""
    c.set(x, y, z, f'{color}_candle[candles={n},lit={"true" if lit else "false"}]')


# ------------------------------------------------------------------ walls
PICTURES = {'family': (('founders_portrait', 0, 1), ('remedios_daguerreotype', -2, 0), ('ursula_portrait', 2, 1), ('minecraft:plant', 2, 0)),
            'colonel': (('colonel_portrait', 0, 0), ('wanted_liberals', -1, 1), ('minecraft:prairie_ride', 1, 0)),
            'saints': (('saint_a', -1, 0), ('saint_b', 1, 0), ('lottery_divine_providence', 0, 1)), 'modest': (('minecraft:plant', 0, 1), ('lottery_divine_providence', 1, 0)),
            'still': (('minecraft:baroque', 0, 0), ('minecraft:plant', -1, 1), ('minecraft:sunset', 2, 1)), 'big': (('minecraft:tides', 0, 1),),
            'company': (('company_poster', -1, 0), ('timetable', 1, 1), ('station_clock', 1, 0)), 'map': (('map_of_macondo', 0, 0),),
            'scholar': (('flat_earth_orange', 0, 1), ('parchment_sanskrit', -3, 0), ('anatomy_chart', 2, 0)), 'cinema': (('cinema_poster_a', -1, 0), ('cinema_poster_b', 1, 0)),
            'butterflies': (('butterflies_case', 0, 0),), 'fernanda': (('fernanda_arms', 0, 1), ('saint_a', 1, 0))}


def pictures(c, x, y, z, face='south', group='family'):
    """Group of paintings on the wall behind; y = the row of eyes (bottom row of the group); a key of PICTURES. Up to 5 wide, 2 to 3 high."""
    f = _f(c, x, y, z, face)
    for n, i, j in PICTURES[group]: f.painting(i, j, 0, 'south', n if ':' in n else 'macondo:' + n)


def clock(c, x, y, z, face='south', kind='case'):
    """Clock, wall piece. kind: 'case' (standing long-case clock, 1 wide, 2.5 high, y = floor), 'wall' or 'cuckoo' (props hung in the cell)."""
    f = _f(c, x, y, z, face)
    if kind != 'case': prop(f, .5, .1, .14, 'wall_clock' if kind == 'wall' else 'cuckoo_clock', .85, vr=.6); return
    p = _st('dark_oak'); q = 'dark_oak_planks'
    _px(f, (2, 0, .4, 14, 8, 10, q), (3.4, 8, 1, 12.6, 26, 8.6, p), (2.2, 26, .4, 13.8, 37, 9.8, q), (1.4, 37, 0, 14.6, 38.4, 10.6, p), (5, 38.4, 2, 11, 40.4, 9, p), (1.4, 0, 0, 14.6, 1.6, 10.8, p),
        (4, 27.4, 9.8, 12, 35.6, 10.2, 'white_concrete'), (4.8, 10, 8.6, 11.2, 24, 8.9, 'black_concrete'), (7.7, 14, 8.9, 8.3, 23, 9.1, 'gold_block'), (6.6, 12, 8.9, 9.4, 14.8, 9.2, 'gold_block'), (3.4, 26.8, 9.6, 12.6, 27.4, 10.3, 'gold_block'), (3.4, 35.6, 9.6, 12.6, 36.2, 10.3, 'gold_block'))
    _i(f, .5, 31.5 / 16, .665, 'clock', .5)


def crucifix(c, x, y, z, face='south', size=.8):
    """Wooden crucifix on the wall behind the cell, `size` high (.8), its foot a little above the cell's floor. (The prop 'crucifix' stands on a table.)"""
    f = _f(c, x, y, z, face); k = size / .8; q = lambda x0, y0, z0, x1, y1, z1, m: (8 + (x0 - 8) * k, 1 + y0 * k, z0 * k, 8 + (x1 - 8) * k, 1 + y1 * k, z1 * k, m); w = _st('dark_oak'); b = 'bone_block'
    _px(f, q(7.3, 0, 0, 8.7, 12.8, 1, w), q(3.8, 8.6, 0, 12.2, 9.9, .9, w), q(7.4, 3.4, .9, 8.6, 9.4, 1.8, b), q(4.8, 8.8, .9, 11.2, 9.5, 1.5, b), q(7.5, 9.4, 1, 8.5, 10.6, 2, 'brown_terracotta'), q(7.2, 5.6, .8, 8.8, 6.8, 2, 'white_wool'), q(7.2, 11.4, .9, 8.8, 12.2, 1.2, 'white_concrete'))


def wall_plates(c, x, y, z, face='south', w=3):
    """Painted plates on the wall in a loose arc, w wide, 1 high, wall piece; goes over a sideboard."""
    f = _f(c, x, y, z, face); n = w * 2 - 1; m = (_w(w)[0] + _w(w)[-1] + 1) / 2
    for k in range(n):
        t = k - (n - 1) / 2; u, v = m + t * .5, .6 - .04 * t * t; b = 'light_blue_glazed_terracotta' if k % 2 else 'blue_terracotta'
        for a, h in ((.36, .2), (.2, .36), (.3, .3)): _d(f, u, v - h / 2, .02, 'white_concrete', (a, h, .03 + .002 * a))
        _d(f, u, v - .09, .035, b, (.18, .18, .03))


# ------------------------------------------------------------------ birds
def birdcage(c, x, y, z, kind='hanging', drop=0, metal=None, bird=3, s=1.):
    """Bird cage, 1x1. kind 'hanging': y = cell under the ceiling, `drop` cells of chain above it. 'standing': on a foot, y = floor cell, 2 blocks high.
    metal None (default) = the finely made props: a brass dome cage when bird is even, a wicker box when odd, bird included, one entity.
    metal 'waxed_copper' (or another *_bars family) = a cage of bars with a LIVE small parrot in it: bird 0 red, 1 blue, 2 green, 3 yellow-blue, 4 grey, None for empty; s: its size."""
    f = c.frame(x, y, z); y0 = -drop + .02
    if metal is None:
        n, h = ('bird_cage_small', .8) if (bird or 0) % 2 else ('bird_cage_tall', 1.15)
        if kind == 'standing': _px(f, (7.3, 1, 7.3, 8.7, 13, 8.7, _st('dark_oak')), (4, 0, 7, 12, 1.4, 9, _st('dark_oak')), (7, 0, 4, 9, 1.3, 12, _st('dark_oak')), (4.6, 13, 4.6, 11.4, 14, 11.4, 'dark_oak_planks')); prop(f, .5, .875, .5, n, h * s, 25); return
        for k in range(drop): f.set(0, -k, 0, 'iron_chain')
        prop(f, .5, 1 - drop, .5, n, h * s, 25, hang=True); return
    if kind == 'standing': y0 = .85; _px(f, (7.3, 1, 7.3, 8.7, 14, 8.7, 'gold_block'), (4, 0, 7, 12, 1.2, 9, 'gold_block'), (7, 0, 4, 9, 1.1, 12, 'gold_block'))
    else:
        for k in range(drop): f.set(0, -k, 0, f'{metal}_chain')
    m = f'{metal}_bars[east=true,west=true]'; q = .72 * s; h = .56 * s; bl_ = f'{metal}_block'
    _d(f, .5, y0, .5, bl_, (q + .06, .05, q + .06)); _d(f, .5, y0 + h + .03, .5, bl_, (q + .05, .035, q + .05))
    for k in range(4):
        a = k * math.pi / 2; _d(f, .5 + math.sin(a) * q / 2, y0 + .04, .5 + math.cos(a) * q / 2, m, (q, h, .6), -k * 90)
        _d(f, .5 + math.sin(a) * q * .27, y0 + h + .05, .5 + math.cos(a) * q * .27, m, (q * .56, h * .3, .5), -k * 90)
    _d(f, .5, y0 + h * 1.34 + .04, .5, bl_, (q * .62, .035, q * .62)); _d(f, .5, y0 + h * 1.34 + .06, .5, 'gold_block', (.05, max(.05, 1 - (h * 1.34 + .1) if kind == 'hanging' else .08), .05))
    _d(f, .5, y0 + h * .28, .5, _st('oak'), (q * .9, .035, .035), 30)
    if bird is not None: f.animal(.5, y0 + h * .3 if s < 1.2 else y0 + .06, .5, 'parrot', 30, '{Variant:%d,Silent:1b,NoGravity:1b,attributes:[{id:"minecraft:scale",base:%.2f}]}' % (bird, .55 * s))


def aviary(c, x, y, z, w=3, d=3, h=3, metal='waxed_copper', birds=4):
    """Big cage of copper bars one walks around, w x d cells, h high, free piece: perch across, copper roof, a flowering pot, live parrots."""
    f = c.frame(x, y, z); X, Z = _w(w), _w(d); a, b, t, u = X[0], X[-1], Z[0], Z[-1]; r = c.w.rng
    f.walls(a, 0, t, b, h - 1, u, f'{metal}_bars'); f.fill(a, h, t, b, h, u, 'waxed_cut_copper_slab')
    if w > 2 and d > 2: f.fill(a + 1, h, t + 1, b - 1, h, u - 1, 'waxed_copper_grate'); f.set((a + b) // 2, h + 1, (t + u) // 2, 'waxed_lightning_rod')
    f.set((a + b) // 2, 0, (t + u) // 2, 'potted_flowering_azalea_bush'); f.fill(a + 1, h - 2, (t + u) // 2, b - 1, h - 2, (t + u) // 2, 'iron_chain[axis=x]')
    for k in range(birds): f.animal(a + 1 + r.random() * (w - 2), h - 1.4 if k % 2 else .05, t + 1 + r.random() * (d - 2), 'parrot', float(r.uniform(0, 360)), '{Variant:%d,Silent:1b,NoGravity:1b,attributes:[{id:"minecraft:scale",base:.7}]}' % (k % 5))


# ------------------------------------------------------------------ music
def pianola(c, x, y, z, face='south', open=False, stool=True):
    """The pianola (prop), 2 wide (x and x+1), wall piece, with a stool in front (z+1). open: with its insides showing."""
    f = _f(c, x, y, z, face); prop(f, 1, 0, .42, 'pianola_open_guts' if open else 'pianola', 1.75, vr=.8)
    if stool: chair(f, 0, 0, 1, 'north', 'stool', 'dark_oak', 'red_wool', 20)


def piano(c, x, y, z, face='south', wood='dark_oak', stool=True):
    """Upright piano, 2 wide (x and x+1), 1.4 high, wall piece: keys, brass candle arms, open score."""
    f = _f(c, x, y, z, face); p = _st(wood); q = f'{wood}_planks'
    _px(f, (1, 0, 1, 31, 12, 9, p), (1, 12, 1, 31, 21, 8, q), (.4, 21, .4, 31.6, 22.4, 9, p), (1, 10, 8, 31, 12.4, 15.6, p), (3, 12.4, 9.4, 29, 13.1, 15.2, 'white_concrete'), (3, 13.1, 9.4, 29, 13.7, 12, 'black_concrete'),
        (1, 12.4, 8, 3, 14, 15.6, p), (29, 12.4, 8, 31, 14, 15.6, p), (2, 0, 13.4, 3.8, 10, 15.2, p), (28.2, 0, 13.4, 30, 10, 15.2, p), (9, 14.4, 8, 23, 15.2, 9.6, p), (13.4, .6, 9, 15, 1.2, 11.6, 'gold_block'), (17, .6, 9, 18.6, 1.2, 11.6, 'gold_block'))
    for k in range(9): _px(f, (5.4 + k * 2.6, 13.1, 11.9, 5.7 + k * 2.6, 13.2, 15.1, 'gray_concrete'))
    for e in (5, 27): _px(f, (e - .3, 17, 8, e + .3, 17.6, 11, 'gold_block'), (e - 1, 17.6, 9.8, e + 1, 18, 11.8, 'gold_block')); _candle(f, e / 16, 1.12, .675)
    _d(f, 1, .95, .6, 'white_concrete', (.62, .34, .02), 0, -14); lamp(f, 0, 1, 0, 9)
    if stool: chair(f, 0, 0, 1, 'north', 'stool', wood, 'red_wool')


def clavichord(c, x, y, z, face='south'):
    """Slim painted keyboard instrument on thin legs, lid open, 2 wide (x and x+1), 1.6 high, wall piece."""
    f = _f(c, x, y, z, face); p = 'stripped_mangrove_log'
    _px(f, (1, 9, 2, 31, 13, 13, p), (2, 13, 9, 30, 13.6, 13, 'white_concrete'), (2, 13.6, 9, 30, 14.1, 10.8, 'black_concrete'), (2, 13, 3, 30, 13.2, 9, 'gold_block'), (1, 13, 1.2, 31, 25, 2, p), (2.4, 14.4, 2, 29.6, 23.6, 2.3, 'cyan_glazed_terracotta'),
        *((e, 0, g, e + 1.3, 9, g + 1.3, p) for e in (2, 28.7) for g in (3, 11)))


# ------------------------------------------------------------------ crafts
def sewing_corner(c, x, y, z, face='south', cloth=('red', 'yellow', 'white', 'blue')):
    """Sewing corner, 3 wide, 1 deep (a chair stands in z+1), wall piece: machine on its table, shelf of thread and cloth, dressmaker's figure, wool basket."""
    f = _f(c, x, y, z, face); prop(f, .5, 0, .5, 'sewing_machine', 1.45, vr=.6); chair(f, 0, 0, 1, 'north', 'cane')
    p = _st('dark_oak')
    q = f'{cloth[0]}_wool'
    _px(f, (23.5, 0, 7.5, 24.5, 9, 8.5, p), (20.5, 0, 7.4, 27.5, .9, 8.6, p), (23.4, 0, 4.5, 24.6, .9, 11.5, p), (17.6, 2, 3.6, 30.4, 7, 12.4, q), (18.8, 7, 4.4, 29.2, 11, 11.6, q), (20.4, 11, 5.2, 27.6, 14, 10.8, q), (21.2, 14, 5.8, 26.8, 16.4, 10.2, 'mushroom_stem'),
        (20, 16.4, 5, 28, 21, 11.4, 'mushroom_stem'), (20.6, 21, 5.6, 27.4, 23.4, 10.6, 'mushroom_stem'), (22.6, 23.4, 7, 25.4, 25, 9.4, p), (20.8, 13.4, 5.4, 27.2, 14.6, 10.6, f'{cloth[1]}_wool'), (17.2, 2, 3.2, 30.8, 3, 12.8, 'white_wool'))
    _d(f, -.5, 0, .55, 'composter[level=0]', (.75, .5, .7), 10)
    for k, s in enumerate(cloth): _d(f, -.68 + .34 * (k % 2), .3 + .1 * (k // 2), .42 + .26 * (k // 2), f'{s}_wool', .27, 20 * k)
    shelf(f, -1, 2, 0, 'south', [f'{cloth[2]}_wool', f'{cloth[3]}_candle', f'{cloth[0]}_wool'], 'dark_oak'); shelf(f, 0, 2, 0, 'south', [f'{cloth[1]}_candle', 'shears', f'{cloth[0]}_candle'], 'dark_oak')


def embroidery(c, x, y, z, face='south', shroud=False):
    """Embroidery frame (prop) with a chair and wool basket, 2 deep (frame at z, chair at z+1), free piece. shroud=True: the long shroud frame."""
    f = _f(c, x, y, z, face); prop(f, .5, 0, .5, 'shroud_frame' if shroud else 'embroidery_frame', 1.6 if shroud else 1.25, vr=.6); chair(f, 0, 0, 1, 'north', 'cane')
    _d(f, 1.35, 0, 1.3, 'composter[level=0]', (.42, .32, .42), 15); _d(f, 1.3, .16, 1.25, 'white_wool', .2, 30); _d(f, 1.44, .16, 1.38, 'black_wool', .18, 50)


def goldsmith_bench(c, x, y, z, face='south', fish=True):
    """Goldsmith's table, 3 wide, 1 deep, wall piece (chair at z+1, looking north): leather apron under the notch, tiny anvil, burner, trays of gold, tools on the wall, a finished fish."""
    f = _f(c, x, y, z, face); w = 'spruce'; table(f, 0, 0, 0, 'south', 3, 1, 'dark_oak', 'trestle'); t = 1.05; p = _st('dark_oak')
    _px(f, (3, 6, 15.8, 13, 13, 16.6, 'brown_terracotta'), (4.5, 16.7, 8.4, 11.5, 17, 16.2, 'brown_terracotta'))
    _d(f, .5, t, .3, 'anvil[facing=east]', .3); prop(f, .56, t + .02, .72, 'goldfish_unfinished', .28, 20, vr=.35)
    _d(f, -.55, t, .4, 'birch_pressure_plate', (.6, .7, .5), 5)
    for k in range(5): _d(f, -.7 + .08 * k, t + .045, .32 + .07 * (k * 3 % 4), 'gold_block', .06, 25 * k)
    if fish: prop(f, -.2, t, .72, 'goldfish', .24, -30, vr=.35)
    _px(f, (24, 16.8, 5, 29, 19.4, 10, 'bricks'), (25, 19.4, 6, 28, 20, 9, 'magma_block')); _d(f, 1.66, 1.25, .47, 'flower_pot', .3); _d(f, 1.66, 1.4, .47, 'gold_block', (.09, .02, .09), bright=14)
    _d(f, 1.25, t, .68, 'black_candle', .5); _i(f, 1.05, t, .74, 'shears', .3, 50, True); _i(f, .1, t, .3, 'iron_ingot', .26, 15, True); _i(f, -.9, t, .74, 'gold_ingot', .26, -20, True)
    _px(f, (-15, 34, 0, 31, 35.4, 2.4, p))
    for k, it in enumerate(('iron_pickaxe', 'shears', 'iron_shovel', 'brush', 'iron_axe', 'tripwire_hook', 'iron_hoe')): _i(f, -.78 + k * .43, 1.92, .1, it, .42)
    shelf(f, -1, 2, 0, 'south', ['decorated_pot', bottle(0xE8E0C0), None], 'dark_oak'); shelf(f, 1, 2, 0, 'south', [bottle(0x305020), 'clock', 'gold_block'], 'dark_oak')
    prop(f, 1.7, t, .8, 'magnifying_glass', .28, 200, vr=.3); oil_lamp(f, -.9, t, .28, .5)


def athanor(c, x, y, z, face='south'):
    """Alchemist's tower furnace, 1 x 1, 2.4 high, free piece: brick drum with a glowing slit, domed cap, small chimney; an egg-shaped flask on top."""
    f = _f(c, x, y, z, face)
    for r_, y0, y1 in ((7.8, 0, 18), (6.8, 18, 24)): _px(f, (8 - r_, y0, 8 - r_ * .55, 8 + r_, y1, 8 + r_ * .55, 'bricks'), (8 - r_ * .55, y0, 8 - r_, 8 + r_ * .55, y1 - .05, 8 + r_, 'bricks'), (8 - r_ * .8, y0, 8 - r_ * .8, 8 + r_ * .8, y1 - .1, 8 + r_ * .8, 'bricks'))
    _px(f, (3, 24, 3, 13, 27, 13, 'mud_bricks'), (5, 27, 5, 11, 29, 11, 'mud_bricks'), (5.4, 3, 15.4, 10.6, 9, 16.1, 'coal_block'), (5.8, 3, 15.8, 10.2, 5.4, 16.3, 'magma_block'), (5.4, 13, 15.4, 10.6, 15.4, 16.1, 'magma_block'), (0, 11, 3.6, 16, 12, 12.4, 'polished_blackstone'), (3.6, 11, 0, 12.4, 12, 16, 'polished_blackstone'))
    _d(f, .5, .2, 1.02, 'fire', (.26, .24, .05), bright=15); _d(f, .5, 1.8, .5, 'orange_stained_glass', .24, 45, bright=12); _d(f, .5, 2.02, .5, 'glass', (.09, .3, .09)); lamp(f, 0, 2, 0, 9)


def flasks(c, x, y, z, n=4, w=.9):
    """n glass flasks with coloured liquids in a row around the free point (x, y, z), over w metres along x."""
    r = c.w.rng; col = ('green', 'red', 'yellow', 'purple', 'light_blue', 'orange', 'lime', 'magenta')
    for k in range(n):
        u = x - w / 2 + (k + .5) * w / n; v = z + float(r.uniform(-.06, .06)); s = float(r.uniform(.8, 1.15)); q = col[int(r.integers(len(col)))]
        if r.random() < .6: _d(c, u, y, v, f'{q}_stained_glass', (.17 * s, .13 * s, .17 * s), 45 * (k % 2)); _d(c, u, y, v, 'glass', (.2 * s, .2 * s, .2 * s), 45 * (k % 2)); _d(c, u, y + .19 * s, v, 'glass', (.07, .17 * s, .07))
        else: _d(c, u, y, v, f'{q}_stained_glass', (.09, .2 * s, .09)); _d(c, u, y, v, 'glass', (.11, .34 * s, .11)); _d(c, u, y + .34 * s, v, 'brown_terracotta', (.07, .05, .07))


def alchemy_lab(c, x, y, z, face='south'):
    """Alchemist's workshop along a wall, 5 wide, 1 deep (stool in z+1), 3 high, wall piece: athanor, table with still, retort, mortar, flasks, notes; shelves of potions; brewing stand, books, magnets on the floor."""
    f = _f(c, x, y, z, face); athanor(f, -2, 0, 0); table(f, 0, 0, 0, 'south', 3, 1, 'dark_oak', 'trestle'); t = 1.05
    prop(f, -.45, t, .45, 'alembic', .85, vr=.6); prop(f, 1.1, t, .4, 'retort_stand', .7, vr=.6); flasks(f, .32, t, .3, 3, .6)
    _d(f, .35, t, .74, 'flower_pot', .5); _i(f, .7, t, .78, 'writable_book', .4, 15, True); _i(f, 1.65, t, .74, 'paper', .4, -30, True); prop(f, 1.7, t, .3, 'book_stack', .4, vr=.4)
    f.set(2, 0, 0, 'barrel[facing=up]'); f.set(2, 1, 0, 'brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]')
    pot_ = (bottle(0x2F7A2F), bottle(0xB02A20), bottle(0xE0B030), bottle(0x6A3FA0), bottle(0x3F9FC0), 'glass_bottle', 'honey_bottle', 'skeleton_skull', 'dragon_breath', 'decorated_pot', 'raw_gold_block', 'amethyst_block')
    r = c.w.rng
    for i in (-1, 0, 1, 2): shelf(f, i, 2, 0, 'south', [pot_[int(r.integers(len(pot_)))] for _ in range(3)], 'dark_oak')
    chair(f, 0, 0, 1, 'north', 'stool'); prop(f, -1.5, 0, 1.35, 'magnet_ingots', .5, 30, vr=.4)


def spinning_loom(c, x, y, z, face='south', color='red'):
    """Hand loom, 2 wide (x and x+1), 1 deep, 1.7 high, free piece, a half-woven hammock cloth in it."""
    f = _f(c, x, y, z, face); p = _st('spruce'); s = f'{color}_wool'
    _px(f, *((e, 0, g, e + 2, 27, g + 2, p) for e in (1, 29) for g in (2, 12)), (1, 25, 2, 3, 27, 14, p), (29, 25, 2, 31, 27, 14, p), (3, 24, 2.4, 29, 26, 4, p), (3, 9, 12.4, 29, 11, 14, p), (3, 18, 7, 29, 19.4, 8.6, p), (3, 3, 7, 29, 4.4, 8.6, p))
    for k, (q, a, b) in enumerate(((s, 4, 9), ('white_wool', 9, 11), (s, 11, 16), ('yellow_wool', 16, 18), (s, 18, 23), ('white_wool', 23, 25), (s, 25, 28))):
        f.block_display((a + b) / 32, 10.4 / 16, 13 / 16, q, ((b - a) / 16, .5, .03), 0, -35, extra='{view_range:.5f}'); f.block_display((a + b) / 32, 1.02, .5, 'white_wool' if k % 2 else 'bone_block', ((b - a) / 16 - .05, .6, .015), 0, -35, extra='{view_range:.5f}')


# ------------------------------------------------------------------ shops
def _jar(f, x, y, z, color='blue', s=1., body='white_concrete'):
    """Porcelain apothecary jar, bottom centre at (x, y, z), .3 wide and .5 high at s=1."""
    _d(f, x, y, z, body, (.2 * s, .04 * s, .2 * s), 45); _d(f, x, y + .03 * s, z, body, (.27 * s, .28 * s, .27 * s)); _d(f, x, y + .05 * s, z, body, (.27 * s, .24 * s, .27 * s), 45)
    _d(f, x, y + .12 * s, z, f'{color}_concrete', (.285 * s, .1 * s, .285 * s)); _d(f, x, y + .31 * s, z, f'{color}_concrete', (.23 * s, .05 * s, .23 * s)); _d(f, x, y + .36 * s, z, 'gold_block', (.07 * s, .06 * s, .07 * s), 45)


def _glass_bottle(f, x, y, z, color='green', s=1.):
    """Standing bottle of coloured glass, .11 wide, .36 high at s=1."""
    _d(f, x, y, z, f'{color}_stained_glass', (.11 * s, .23 * s, .11 * s)); _d(f, x, y, z, f'{color}_terracotta', (.09 * s, .15 * s, .09 * s)); _d(f, x, y + .23 * s, z, f'{color}_stained_glass', (.05 * s, .12 * s, .05 * s)); _d(f, x, y + .35 * s, z, 'brown_terracotta', (.045 * s, .03 * s, .045 * s))


def _panels(f, i, wood, y0=2.4, y1=13.4, z=15.7):
    """Framed panel on the front of the full block in cell i."""
    p = _st(wood); _px(f, (i * 16 + 1.4, y0, z, i * 16 + 14.6, y1, z + .9, p), (i * 16 + 3.6, y0 + 2, z + .8, i * 16 + 12.4, y1 - 2, z + 1.3, f'{wood}_planks'))


def counter(c, x, y, z, face='south', w=4, wood='dark_oak', glass=(), top=None):
    """Shop counter w long, 1 deep, 1 high, free piece, panelled side to the customers (`face`). glass: cells (as -1, 0, 1 ...) that are show cases with small goods inside.
    Things stand on it at y+1.1."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; p = _st(wood); t = top or p; r = c.w.rng
    goods = ('gold_nugget', 'clock', 'cookie', 'emerald', 'shears', 'feather', 'amethyst_shard', 'compass', 'red_dye', 'bread', 'name_tag', 'heart_of_the_sea')
    for i in _w(w):
        if i in glass:
            f.set(i, 0, 0, f'{wood}_slab'); _px(f, (i * 16 + .2, 8, .2, i * 16 + 15.8, 15.8, 15.8, 'glass'), (i * 16 + .6, 8, .6, i * 16 + 15.4, 8.3, 15.4, 'red_wool'), (i * 16 + 1.4, 2, 15.7, i * 16 + 14.6, 6.4, 16.4, p))
            for k in range(6): _i(f, i + .22 + .28 * (k % 3), .53, .3 + .4 * (k // 3), goods[int(r.integers(len(goods)))], .24, float(r.uniform(-30, 30)), True)
            _px(f, (i * 16 - .4, 15.4, -.4, i * 16 + .6, 16.8, 16.6, 'gold_block'), (i * 16 + 15.4, 15.4, -.4, i * 16 + 16.4, 16.8, 16.6, 'gold_block'), (i * 16, 15.4, 15.6, i * 16 + 16, 16.8, 16.6, 'gold_block'), (i * 16, 15.6, .2, i * 16 + 16, 16.4, 15.6, 'glass'))
        else: f.set(i, 0, 0, f'{wood}_planks'); _panels(f, i, wood); _px(f, (i * 16 - (.8 if i * 16 == a else 0), 16, -.8, i * 16 + 16 + (.8 if i * 16 + 16 == b else 0), 17.4, 17.6, t))
    _px(f, (a - .5, 0, 15.6, b + .5, 1.8, 17, p))


def scales(c, x, y, z, s=1.):
    """Brass balance, free point (x, y, z) = its foot, .7 wide, .6 high."""
    g = 'gold_block'; _d(c, x, y, z, 'dark_oak_planks', (.5 * s, .05 * s, .2 * s)); _d(c, x, y + .05 * s, z, g, (.045 * s, .5 * s, .045 * s)); _d(c, x, y + .5 * s, z, g, (.66 * s, .035 * s, .035 * s)); _d(c, x, y + .54 * s, z, g, .08 * s, 45)
    for k, h in ((-1, .16), (1, .22)):
        _d(c, x + .3 * k * s, y + h * s, z, g, (.012 * s, (.5 - h) * s, .012 * s)); _d(c, x + .3 * k * s, y + h * s, z, 'light_weighted_pressure_plate', .24 * s)
    _d(c, x - .3 * s, y + .18 * s, z, 'brown_concrete_powder', .09 * s, 20); _d(c, x + .3 * s, y + .235 * s, z, 'polished_blackstone', (.05 * s, .08 * s, .05 * s))


def cash_register(c, x, y, z, face='south', s=.8):
    """Ornate brass cash register, free point (x, y, z) = its foot; keys on the `face` side."""
    f = c.frame(0, 0, 0); a = {'south': 0, 'west': 90, 'north': 180, 'east': 270}[face]; t = math.radians(a)
    def q(u, v, w, sx, sy, sz, m): _d(f, x + (u * math.cos(t) - w * math.sin(t)) * s, y + v * s, z + (u * math.sin(t) + w * math.cos(t)) * s, m, (sx * s, sy * s, sz * s), a)
    q(0, 0, 0, .7, .14, .6, 'dark_oak_planks'); q(0, .14, -.06, .62, .34, .44, 'gold_block'); q(0, .48, -.12, .66, .26, .2, 'gold_block'); q(0, .54, -.015, .5, .14, .02, 'black_concrete'); q(0, .74, -.12, .3, .06, .16, 'gold_block')
    for k in range(3): q(0, .16 + .09 * k, .2 - .045 * k, .5, .04, .05, 'white_concrete')
    q(.38, .24, 0, .04, .04, .2, 'polished_blackstone')


def shop_shelves(c, x, y, z, face='south', w=5, h=3, wood='spruce', kind='general', sign=None):
    """Shop wall w wide, h (3 or 4) high, 1 deep, wall piece: panelled base with drawers, shelves above, pillars, cornice.
    kind: 'general' (tins, bottles, pots, food), 'pharmacy' (white base, porcelain jars, small bottles), 'cloth' (bolts of cloth), 'spices', 'books' (loose books), 'toys'.
    sign: one line of Chinese for the cornice."""
    f = _f(c, x, y, z, face); X = list(_w(w)); a, b = X[0] * 16, X[-1] * 16 + 16; p = _st(wood); r = c.w.rng; H = h * 16
    base = f'{wood}_planks'; acc = 'gold_block' if kind in ('pharmacy', 'cloth') else 'polished_blackstone'
    for i in X:
        f.set(i, 0, 0, base)
        for k in (0, 1): _px(f, (i * 16 + 1, 2.4 + 6.6 * k, 15.7, i * 16 + 15, 8.2 + 6.6 * k, 16.5, p))
        _px(f, (i * 16 + 4, 5, 16.5, i * 16 + 12, 5.8, 17, acc), (i * 16 + 4, 11.6, 16.5, i * 16 + 12, 12.4, 17, acc))
    _px(f, (a - .8, 16, 0, b + .8, 17.2, 17.6, p), (a - .6, 0, 15.6, b + .6, 1.8, 17.2, p))
    things = {'general': (bottle(0x8a4a18), bottle(0x2F7A2F), 'honey_bottle', 'orange_shulker_box', 'red_shulker_box', 'yellow_shulker_box', 'green_shulker_box', 'decorated_pot', 'bread', 'white_candle', 'lantern', 'flower_pot', 'barrel', 'cauldron', 'brown_shulker_box'),
              'pharmacy': ('white_shulker_box', 'light_blue_shulker_box', 'white_shulker_box', bottle(0xB02A20), bottle(0x2F7A2F), bottle(0x3F9FC0), bottle(0xD8A030), 'decorated_pot', 'glass_bottle', 'cyan_shulker_box'),
              'spices': ('decorated_pot', 'orange_concrete_powder', 'yellow_concrete_powder', 'red_concrete_powder', 'brown_concrete_powder', 'glass_bottle', 'cocoa_beans', 'honey_bottle', 'white_candle'),
              'books': ('book', 'enchanted_book', 'writable_book', 'knowledge_book', 'book', 'bookshelf'), 'toys': ('slime_ball', 'firework_rocket', 'clock', 'goat_horn', 'note_block', 'flower_pot', 'red_candle', 'tnt', 'lapis_block', 'bell', 'spyglass', 'arrow')}
    for j in range(1, h):
        for i in X:
            if kind == 'cloth':
                cols = ('red', 'blue', 'white', 'yellow', 'green', 'black', 'pink', 'light_blue', 'purple', 'orange', 'cyan', 'brown', 'magenta')
                _px(f, (i * 16, j * 16 + (1 if j == 1 else 0), 0, i * 16 + 16, j * 16 + 1.2 + (1 if j == 1 else 0), 13, p))
                for k in range(3):
                    s = cols[int(r.integers(len(cols)))]; y0 = j * 16 + 1.8 + (1 if j == 1 else 0) + k * 4.4; e = float(r.uniform(-.8, .8))
                    if r.random() < .93: _px(f, (i * 16 + 1.2 + e, y0, 2, i * 16 + 14.6 + e, y0 + 4, 12.4 + e, f'{s}_{"wool" if r.random() < .45 else "terracotta"}'))
            else:
                th = things[kind]; shelf(f, i, j, 0, 'south', [th[int(r.integers(len(th)))] if r.random() < .93 else None for _ in range(3)], wood)
    if kind == 'cloth': _px(f, (a, 17, 0, b, H, .8, base), vr=.8)
    ends = [a + 16 * k for k in range(0, w + 1) if k in (0, w) or (w > 3 and k == w // 2 and kind != 'pharmacy') or (kind == 'pharmacy' and w > 4 and k in (w // 2, w - w // 2))]
    for e in ends: _px(f, (e - 1, 17, 0, e + 1, H, 7 if kind != 'cloth' else 13.6, p), vr=.8)
    _px(f, (a - 1.4, H, 0, b + 1.4, H + 2.4, 9 if kind != 'cloth' else 14.6, p), (a - 2.4, H + 2.4, 0, b + 2.4, H + 4, 10.4 if kind != 'cloth' else 16, base), vr=.8)
    if kind == 'pharmacy':
        for k in range(w * 2 - 1): _jar(f, X[0] + .75 + k * .5, h + .25, .34, ('blue', 'green', 'red', 'blue', 'yellow')[k % 5], .8 + .25 * (k % 2 == 0))
    if sign:
        _px(f, ((a + b) / 2 - 7 * len(sign), H + 5, 1, (a + b) / 2 + 7 * len(sign), H + 15, 2.4, 'black_concrete'), ((a + b) / 2 - 7 * len(sign) - .8, H + 4.4, .8, (a + b) / 2 + 7 * len(sign) + .8, H + 5.6, 2.8, 'gold_block'), ((a + b) / 2 - 7 * len(sign) - .8, H + 14.6, .8, (a + b) / 2 + 7 * len(sign) + .8, H + 15.6, 2.8, 'gold_block')) if kind != 'pharmacy' else None
        f.text((a + b) / 32, h + (.43 if kind != 'pharmacy' else -.06), .17 if kind != 'pharmacy' else .66, sign, 1.6 if kind != 'pharmacy' else .9, 0, 0, 'gold', extra='{view_range:.6f}')


def book_piles(c, x, y, z, w=1, d=1, h=1.1):
    """Untidy piles of books filling cells w x d from (x, z) to the +x, +z side, up to h high."""
    r = c.w.rng; col = ('red', 'brown', 'green', 'blue', 'black', 'yellow', 'gray', 'orange', 'white', 'cyan')
    for i in range(w):
        for k in range(d):
            for u, v in ((.27, .3), (.74, .26), (.3, .76), (.76, .74)):
                yy = 0; top = h * r.uniform(.25, 1)
                while yy < top:
                    t = float(r.uniform(.07, .16)); _d(c, x + i + u, y + yy, z + k + v, f'{col[int(r.integers(10))]}_terracotta', (float(r.uniform(.3, .42)), t, float(r.uniform(.24, .32))), float(r.uniform(-16, 16)) + 90 * int(r.integers(2)), vr=.4)
                    yy += t


def bookshop_table(c, x, y, z, face='south', w=3):
    """Table w x 1 covered with books in piles, free piece."""
    table(c, x, y, z, face, w, 1, 'spruce'); f = _f(c, x, y, z, face)
    for i in _w(w): book_piles(f, i, 1.05, 0, 1, 1, .5)


def bar_counter(c, x, y, z, face='south', w=5, wood='dark_oak', stools=True):
    """Bar w long, 1 deep, panelled front with brass foot rail, metal top, glasses; stools in the row in front (z+1); free piece."""
    counter(c, x, y, z, face, w, wood, (), 'waxed_copper_block'); f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; r = c.w.rng
    _px(f, (a, 4, 19, b, 5, 20, 'gold_block'), *((e, 4.2, 16.6, e + .8, 5, 19, 'gold_block') for e in range(a + 3, b, 16)))
    for i in _w(w):
        for k in range(2):
            if r.random() < .6: _d(f, i + float(r.uniform(.1, .9)), 1.09, float(r.uniform(.3, .85)), 'glass', (.09, .12, .09)); 
        if r.random() < .4: _glass_bottle(f, i + .5, 1.09, .4, ('green', 'brown', 'orange')[int(r.integers(3))])
    if stools:
        for i in _w(w):
            if i % 2 == 0: _px(f, (i * 16 + 3.4, 10.6, 19.4, i * 16 + 12.6, 12, 28.6, 'red_terracotta'), (i * 16 + 3, 9.6, 19, i * 16 + 13, 10.6, 29, _st(wood)), (i * 16 + 7.2, 1, 23.2, i * 16 + 8.8, 9.6, 24.8, 'polished_blackstone'), (i * 16 + 4.4, 0, 20.4, i * 16 + 11.6, 1, 27.6, 'polished_blackstone'), (i * 16 + 4, 4, 23.6, i * 16 + 12, 4.6, 24.4, 'gold_block'))


def bar_back(c, x, y, z, face='south', w=5, wood='dark_oak', sign=None, low=False):
    """Back of a bar, w wide, 1 deep, 3.2 high, wall piece (low: its name under the cornice instead of on it, where a beam would hide it): cupboards, tapped barrels at the ends, shelves of bottles around a gilt mirror."""
    f = _f(c, x, y, z, face); X = list(_w(w)); a, b = X[0] * 16, X[-1] * 16 + 16; p = _st(wood); r = c.w.rng; mid = [i for i in X if abs(i - (X[0] + X[-1]) / 2) < 1.1] if w > 4 else []
    drinks = (bottle(0x8a4a18), bottle(0xC87A20), bottle(0x2F7A2F), bottle(0xE8D8A0), bottle(0x701818), 'glass_bottle', 'honey_bottle')
    for i in X:
        f.set(i, 0, 0, f'{wood}_planks'); _panels(f, i, wood)
        if i in (X[0], X[-1]): f.set(i, 1, 0, 'barrel[facing=south]'); _px(f, (i * 16 + 7, 19.4, 16, i * 16 + 9, 20.8, 19, 'gold_block'), (i * 16 + 7.4, 20.8, 17.6, i * 16 + 8.6, 22.6, 18.4, 'gold_block')); shelf(f, i, 2, 0, 'south', [drinks[int(r.integers(7))] for _ in range(3)], wood)
        elif i not in mid:
            for j in (1, 2): shelf(f, i, j, 0, 'south', [drinks[int(r.integers(7))] for _ in range(3)], wood)
        for k in range(3):
            if i not in (X[0], X[-1]) and r.random() < .75: _glass_bottle(f, i + .2 + .3 * k, 1.07, .72, ('green', 'brown', 'orange', 'red', 'white')[int(r.integers(5))], float(r.uniform(.85, 1.15)))
    if mid: u, v = mid[0] * 16, mid[-1] * 16 + 16; _px(f, (u + .6, 18, 0, v - .6, 46, .8, 'gold_block'), (u + 2.4, 20, .8, v - 2.4, 44.4, 1, 'white_concrete'), (u + 2.4, 20, 1, v - 2.4, 44.4, 1.3, 'light_blue_stained_glass')); lamp(f, mid[len(mid) // 2], 2, 0, 10)
    _px(f, (a - .8, 16, 0, b + .8, 17.2, 17.4, p), (a - .6, 0, 15.6, b + .6, 1.6, 17, p), (a - 1.4, 48, 0, b + 1.4, 50.4, 10, p), (a - 2.2, 50.4, 0, b + 2.2, 52, 11, f'{wood}_planks'), *((e - .8, 17, 0, e + .8, 48, 6.4, p) for e in (a, b, *((mid[0] * 16, mid[-1] * 16 + 16) if mid else ()))), vr=.8)
    if sign and low: _px(f, (a + 5, 41.5, 10.4, b - 5, 47.6, 11.2, p)); f.text((a + b) / 32, 2.66, .72, sign, 1., 0, 0, 'gold', extra='{view_range:.6f}')
    elif sign: f.text((a + b) / 32, 3.0, .7, sign, 1.1, 0, 0, 'gold', extra='{view_range:.6f}')


def billiard_table(c, x, y, z, face='south', cues=True):
    """Billiard table, 4 x 2 cells (x -1..2, z 0..1), 1.1 high, free piece: green cloth, carved legs, balls in play."""
    f = _f(c, x, y, z, face); p = _st('mangrove'); q = 'mangrove_planks'; r = c.w.rng
    for i in range(-1, 3):
        for k in (0, 1): f.set(i, 0, k, 'mangrove_slab[type=top]'); f.set(i, 1, k, 'green_carpet')
    _px(f, (-17, 9, -1, 49, 18.6, 1.4, p), (-17, 9, 30.6, 49, 18.6, 33, p), (-17, 9, 1.4, -14.6, 18.6, 30.6, p), (46.6, 9, 1.4, 49, 18.6, 30.6, p), (-14.6, 16.8, 1.4, 46.6, 18.2, 2.4, 'green_wool'), (-14.6, 16.8, 29.6, 46.6, 18.2, 30.6, 'green_wool'))
    for u in (-14.6, 16, 46.6):
        for v in (2, 30): _px(f, (u - 1.3, 17.2, v - 1.3, u + 1.3, 18.7, v + 1.3, 'black_concrete'), (u - 1.6, 5, v - 1.6 - (.6 if v < 9 else -.6), u + 1.6, 9.5, v + 1.6 - (.6 if v < 9 else -.6), 'gold_block'))
    for u in (-13, 41):
        for v in (3, 25): _px(f, (u, 0, v, u + 4, 9, v + 4, q), (u - .8, 5, v - .8, u + 4.8, 8.6, v + 4.8, p), (u - .6, 0, v - .6, u + 4.6, 1.6, v + 4.6, p))
    for k, m in enumerate(('red', 'white', 'yellow', 'blue', 'black', 'green', 'orange', 'purple')): _d(f, float(r.uniform(-.7, 2.7)), 1.066, float(r.uniform(.25, 1.75)), f'{m}_concrete', .085, 45 * (k % 2))
    if cues: _d(f, 1.2, 1.15, .9, 'birch_planks', (1.9, .03, .03), 24)


def cue_rack(c, x, y, z, face='south'):
    """Billiard cues on the wall with a score board, 1 wide, 2 high, wall piece."""
    f = _f(c, x, y, z, face); p = _st('mangrove'); _px(f, (1, 6, 0, 15, 8, 4, p), (1, 26, 0, 15, 27.6, 3, p), *((2.6 + k * 2.6, 7.6, 2, 3.4 + k * 2.6, 31, 2.8, 'birch_planks') for k in range(5)), (2, 29, 0, 14, 37, .8, 'black_concrete'), (1, 37, 0, 15, 38, 1.2, p))


def barber_chair(c, x, y, z, face='south', color='red'):
    """Barber's chair, 1x1 (foot rest reaches 6 pixels to the front), 1.6 high, free piece; the sitter looks to `face`."""
    f = _f(c, x, y, z, face); w = f'{color}_terracotta'; m = 'iron_block'
    _px(f, (3, 0, 3, 13, 1.4, 13, m), (6, 1.4, 6, 10, 7, 10, m), (2.4, 7, 2.6, 13.6, 8, 14, 'gold_block'), (2.8, 8, 3, 13.2, 10.6, 14, w), (3, 10, 1.6, 13, 22, 4, w), (4.6, 22.6, 1.8, 11.4, 26, 3.8, w), (7.4, 21, 2, 8.6, 23, 3, m),
        (.8, 13, 3, 2.8, 14.4, 13, 'dark_oak_planks'), (13.2, 13, 3, 15.2, 14.4, 13, 'dark_oak_planks'), (1.4, 8, 10.6, 2.2, 13, 11.6, 'gold_block'), (13.8, 8, 10.6, 14.6, 13, 11.6, 'gold_block'), (4, 5, 14, 5, 8, 19, m), (11, 5, 14, 12, 8, 19, m), (3, 2.6, 18, 13, 3.8, 22, 'gold_block'), (3.8, 3.8, 18.4, 12.2, 4.2, 21.6, 'black_concrete'))


def barber_corner(c, x, y, z, face='south', chairs=1):
    """Barber's wall, 3 wide per chair, 3 deep (chairs in z+1, room to sit until z+2), wall piece: marble shelf, big mirror, bottles, towels, brushes, striped pole; the chairs look at the mirror."""
    f = _f(c, x, y, z, face)
    for j in range(chairs):
        o = j * 3; g = f.frame(o, 0, 0)
        for i in (-1, 0, 1): g.set(i, 0, 0, 'dark_oak_slab[type=top]'); _panels(g, i, 'dark_oak', 9, 15, 15.5)
        _px(g, (-16, 16, 0, 32, 17.2, 13, 'calcite'), (-13, 0, 2, -11, 8, 12, _st('dark_oak')), (27, 0, 2, 29, 8, 12, _st('dark_oak'))); mirror_wall(g, 0, 1, 0, 'south', 3, 4, h=28); lamp(g, 0, 2, 0, 12)
        for k, col in enumerate(('green', 'blue', 'orange', 'red', 'white')): _glass_bottle(g, -.7 + k * .2, 1.08, .25, col, .8)
        _d(g, 1.1, 1.08, .4, 'white_wool', (.3, .1, .22), 10); _d(g, 1.1, 1.18, .4, 'white_wool', (.28, .08, .2), 4); _i(g, .7, 1.08, .55, 'shears', .3, 40, True); _i(g, .45, 1.08, .5, 'brush', .3, -30, True); _d(g, 1.6, 1.08, .4, 'cauldron', .24)
        barber_chair(g, 0, 0, 2, 'north')
    e = 3 * chairs - 1
    for k in range(6): _d(f, e + .1, 1.1 + k * .22, .2, ('red_concrete', 'white_concrete', 'blue_concrete')[k % 3], (.2, .22, .2), 45)
    _d(f, e + .1, 2.42, .2, 'gold_block', (.26, .1, .26), 45); _d(f, e + .1, 1.0, .2, 'gold_block', (.26, .1, .26), 45)


def cinema_seats(c, x, y, z, face='north', w=6):
    """Row of w plush seats, 1 deep, free piece; the public looks to `face`."""
    f = _f(c, x, y, z, face)
    for i in _w(w): f.set(i, 0, 0, 'mangrove_stairs[facing=north]'); _px(f, (i * 16 + 1.4, 8, 5, i * 16 + 14.6, 9.2, 15.6, 'red_wool'), (i * 16 + 1.4, 9.2, 7.6, i * 16 + 14.6, 17.4, 9, 'red_wool'))
    for i in list(_w(w)) + [_w(w)[-1] + 1]: _px(f, (i * 16 - .9, 8, 2, i * 16 + .9, 13, 15.4, 'dark_oak_planks'), (i * 16 - 1, 13, 7, i * 16 + 1, 14, 15.6, 'gold_block'))


def cinema_screen(c, x, y, z, face='south', curtain='red'):
    """Screen with its little stage, 8 wide, 1 deep, 5.3 high, wall piece (needs a solid wall behind the 4 x 3 picture at x -1..2, y+1..3): gilded frame, drawn curtains, footlights."""
    f = _f(c, x, y, z, face); s = f'{curtain}_wool'; g = 'gold_block'
    for i in range(-3, 5): f.set(i, 0, 0, 'dark_oak_planks'); _panels(f, i, 'dark_oak', 3, 13)
    _px(f, (-48.8, 16, 0, 80.8, 17.4, 17.8, _st('dark_oak'))); f.painting(0, 2, 0, 'south', 'macondo:cinema_screen')
    _px(f, (-18, 17.4, 0, -16, 66, 1.4, 'black_concrete'), (48, 17.4, 0, 50, 66, 1.4, 'black_concrete'), (-18, 64, 0, 50, 66, 1.4, 'black_concrete'), vr=.9)
    for e, k in ((-48, 1), (50, 1)):
        for n in range(6): _px(f, (e + n * 5, 17.4, 3 + 2 * (n % 2), e + n * 5 + 5.2, 74, 6 + 2 * (n % 2), s), vr=.9)
        _px(f, (e - .3, 34, 2.6, e + 30.4, 36.6, 8.6, g), vr=.9)
    for n in range(8): _px(f, (-48 + n * 16, 66 - 2 * (n % 2), 7, -31.6 + n * 16, 80, 9.4, s), (-48 + n * 16, 65 - 2 * (n % 2), 6.9, -31.6 + n * 16, 66.4 - 2 * (n % 2), 9.6, g), vr=.9)
    _px(f, (-50, 79, 0, 82, 84, 11, 'mangrove_planks'), (-51, 84, 0, 83, 86, 12.4, g), vr=.9)
    for n in range(6): _px(f, (-20 + n * 13, 17.4, 14, -16 + n * 13, 19.6, 17, g)); _d(f, -1.12 + n * .8125, 1.1, .84, 'ochre_froglight', (.16, .1, .06), bright=15)
    lamp(f, 0, 1, 1, 10)


def projector(c, x, y, z, face='north'):
    """Hand-cranked film projector on a tripod, 1x1, 2 high, free piece, lens to `face`."""
    f = _f(c, x, y, z, face); m = 'polished_blackstone'; g = 'gold_block'
    _px(f, (6.4, 11, 6.4, 9.6, 18, 9.6, _st('oak')), (5, 18, 2, 11, 25, 13, m), (6.6, 19.6, 13, 9.4, 22.4, 17.4, g), (10.9, 20, 6, 12.6, 21, 7, g), (12.4, 20, 6, 13, 23.4, 7, g), (6, 25, 6, 10, 26.6, 10, g))
    for k in range(3): a = 90 + 120 * k; f.block_display(.5 + .22 * math.cos(math.radians(a)), .36, .5 + .22 * math.sin(math.radians(a)), 'stripped_oak_log', (.07, .8, .07), a - 90, -32, (-.5, -.5, -.5), '{view_range:.5f}')
    for yy, zz in ((1.9, .3), (1.86, .72)): _wheel(f, .5, yy, zz, .21, .1, 'black_concrete', 'iron_block', 4)
    _d(f, .5, 1.24, 1.1, 'ochre_froglight', .1, 45, bright=15)


def _wheel(f, x, y, z, r, w=.1, rim=None, hub=None, spokes=4, yaw=0):
    """Upright wheel with its axle along x, centre at (x, y, z), radius r, w thick."""
    rim = rim or _st('spruce'); n = 8; m = (-.5, -.5, -.5); L = 2 * r * math.tan(math.pi / n)
    for k in range(n):
        a = (k + .5) * 2 * math.pi / n; p = -math.degrees(a) - 90; p = (p + 90) % 180 - 90
        f.block_display(x, y + (r - w * .4) * math.sin(a), z + (r - w * .4) * math.cos(a), rim, (w, w * .9, L), yaw, p, m, '{view_range:.6f}')
    for k in range(spokes): p = k * 180 / spokes; p = (p + 90) % 180 - 90; f.block_display(x, y, z, rim, (w * .5, w * .5, 2 * r - w), yaw, p, m, '{view_range:.6f}')
    f.block_display(x, y, z, hub or rim, (w * 1.6, w * 1.8, w * 1.8), yaw, 45, m, '{view_range:.6f}')


# ------------------------------------------------------------------ school
def school_desk(c, x, y, z, face='north', things=True):
    """Double school desk with its bench, 2 wide (x and x+1), 2 deep: desk in row z, bench in row z-1 behind it. The pupils look to `face`."""
    f = _f(c, x, y, z, face); q = 'oak_planks'; p = _st('oak')
    for i in (0, 1): f.set(i, 0, 0, 'spruce_trapdoor[half=top,facing=north]')
    _px(f, (-.4, 13.6, 1, 32.4, 15.4, 16.4, q), (0, 9, 3, 32, 13.4, 14, p), (1, 0, 4, 2.6, 9, 12, p), (29.4, 0, 4, 31, 9, 12, p), (15.4, 13.4, 1.6, 16.6, 15.6, 16, p), (.6, 1, -12, 2.2, 2.4, 6, p), (29.8, 1, -12, 31.4, 2.4, 6, p))
    _px(f, (.4, 7, -12, 31.6, 8.4, -3, q), (1.4, 0, -10, 3, 7, -5, p), (29, 0, -10, 30.6, 7, -5, p), (.4, 12, -12.6, 31.6, 15.6, -11.4, q), (1.4, 8.4, -12.4, 2.6, 15.6, -11.6, p), (29.4, 8.4, -12.4, 30.6, 15.6, -11.6, p))
    if things: _px(f, (3, 15.4, 4, 12, 15.9, 11, 'black_concrete'), (2.4, 15.35, 3.4, 12.6, 15.7, 11.6, p)); _i(f, 1.45, .97, .5, 'writable_book', .42, 8, True); _d(f, 1, .96, .85, 'black_candle', .4)


def blackboard(c, x, y, z, face='south', w=3, lines=('日 月 水 火', '山 石 田 土'), stand=True):
    """Blackboard w wide, 1.6 high, its lower edge .9 above the floor layer y, wall piece, chalk writing, ledge, pointer; stand=True adds a globe on a stool beside its -x end."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16 + 1, _w(w)[-1] * 16 + 15; p = _st('oak')
    _px(f, (a, 15, 0, b, 41, .9, p), (a + 1.6, 16.6, .9, b - 1.6, 39.4, 1.2, 'black_terracotta'), (a, 14, 0, b, 15.2, 3, p), (a + 8, 15.2, 1.4, a + 10, 15.7, 2, 'white_concrete'), (a + 13, 15.2, 1.4, a + 14.4, 15.7, 2, 'yellow_concrete'), (b - 7, 15.2, 1.2, b - 3, 16.6, 2.6, 'brown_wool'), (b - 1, 6, 1.4, b, 38, 2.2, 'birch_planks'))
    f.text((a + b) / 32 - .06 * (w < 3), 1.62 - .16 * len(lines), .085, list(lines), 1.15 if w > 2 else .92, 0, 0, 'white', opacity=215, extra='{view_range:.6f}')
    if stand:
        g = f.frame(_w(w)[0] - 1, 0, 0); chair(g, 0, 0, 0, 'south', 'stool', 'oak'); globe(g, .5, .5, .5, .5)


def globe(c, x, y, z, s=.5):
    """Terrestrial globe, free point (x, y, z) = its foot, s high."""
    _d(c, x, y, z, 'dark_oak_planks', (.5 * s, .06 * s, .5 * s), 45); _d(c, x, y + .06 * s, z, 'gold_block', (.07 * s, .2 * s, .07 * s)); r = .62 * s
    for a, b, d in ((r, r * .56, r * .56), (r * .56, r, r * .56), (r * .56, r * .56, r), (r * .82, r * .82, r * .82)): _d(c, x, y + .62 * s - b / 2, z, 'blue_terracotta', (a, b, d))
    for u, v, w, q in ((.3, .1, .16, 'green'), (-.2, .16, .3, 'yellow'), (.05, -.2, .32, 'green'), (-.3, -.1, -.12, 'orange'), (.12, .28, .1, 'white')): _d(c, x + u * r, y + .62 * s + v * r - .1 * r, z + w * r, f'{q}_terracotta', (.34 * r, .26 * r, .34 * r))
    _d(c, x, y + .2 * s, z, 'gold_block', (.03 * s, .84 * s, .03 * s))


# ------------------------------------------------------------------ church
def pew(c, x, y, z, face='north', w=4, wood='dark_oak'):
    """Church pew w long, 1 deep, free piece; the people look to `face`. Carved ends, book ledge and kneeler on its back for the row behind."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; p = _st(wood)
    for i in _w(w): f.set(i, 0, 0, f'{wood}_stairs[facing=north]')
    for e in (a - .9, b - .9): _px(f, (e, 0, .2, e + 1.8, 19, 9, p), (e, 0, 9, e + 1.8, 12.6, 15.8, p), (e - .3, 19, 0, e + 2.1, 20.4, 9.4, f'{wood}_planks'))
    _px(f, (a + 1, 16, 0, b - 1, 17.4, 3, p), (a + 1, 11.4, -2.4, b - 1, 12.4, .4, p))


def altar(c, x, y, z, face='south', w=3, frontal='white', crucifix_=True):
    """Altar table w (3 or 5) wide, 1 deep, 1 high with six candlesticks, tabernacle, missal, flowers; free piece, the priest's side is its back (z-1). face = towards the people."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; g = 'gold_block'
    for i in _w(w): f.set(i, 0, 0, 'smooth_quartz')
    _px(f, (a - 1.4, 14.4, -1.2, b + 1.4, 16.8, 17.4, 'calcite'), (a + .4, 0, 15.6, b - .4, 1.6, 17, 'calcite'), (a - 1.6, 16.8, 2, b + 1.6, 17.2, 17.6, 'white_wool'), (a - 1.7, 9.6, 2, a - 1.2, 17, 17.4, 'white_wool'), (b + 1.2, 9.6, 2, b + 1.7, 17, 17.4, 'white_wool'),
        (a + 3, 2, 15.8, b - 3, 14.2, 16.6, f'{frontal}_wool' if frontal != 'gold' else g), (a + 3, 11.4, 16.4, b - 3, 14.4, 16.9, g), (a + 3, 1.8, 16.4, b - 3, 2.8, 16.9, g), ((a + b) / 2 - .8, 4, 16.5, (a + b) / 2 + .8, 11, 17.1, g), ((a + b) / 2 - 3, 7.6, 16.5, (a + b) / 2 + 3, 9.2, 17.1, g))
    m = (a + b) / 32; _px(f, (m * 16 - 3.4, 17.2, 3, m * 16 + 3.4, 25, 9, g), (m * 16 - 4, 25, 2.4, m * 16 + 4, 26, 9.6, g), (m * 16 - 2.4, 18, 9, m * 16 + 2.4, 24, 9.3, 'red_terracotta'))
    if crucifix_: prop(f, m, 1.62, .4, 'crucifix', .7, vr=.6)
    for k in range(6):
        u = a / 16 + .2 + k * ((w / 2 - .52) / 2) if k < 3 else b / 16 - .2 - (5 - k) * ((w / 2 - .52) / 2); h = .22 + .07 * (k if k < 3 else 5 - k)
        _d(f, u, 1.07, .32, g, (.13, .03, .13), 45); _d(f, u, 1.09, .32, g, (.045, h, .045)); _d(f, u, 1.09 + h, .32, g, (.12, .025, .12), 45); _candle(f, u, 1.11 + h, .32, .85)
    _d(f, a / 16 + .55, 1.075, .72, 'oxeye_daisy', .55); _d(f, b / 16 - .5, 1.075, .72, 'potted_white_tulip', .55); _i(f, m + .55, 1.09, .75, 'writable_book', .42, -12, True)
    lamp(f, _w(w)[0], 1, 0, 12); lamp(f, _w(w)[-1], 1, 0, 12)


def _niche(f, i, y0, h, what, back='cyan_terracotta', size=None):
    """Saint's niche in the empty cells (i, y0..y0+h-1, 0): painted back, gilt arch, plinth, statue or panel, light."""
    g = 'gold_block'; o = i * 16
    _px(f, (o, y0 * 16, 0, o + 16, (y0 + h) * 16, .6, back), (o, (y0 + h) * 16 - 4, .6, o + 3, (y0 + h) * 16, 14, g), (o + 13, (y0 + h) * 16 - 4, .6, o + 16, (y0 + h) * 16, 14, g), (o + 3, (y0 + h) * 16 - 1.6, .6, o + 13, (y0 + h) * 16, 14, g), (o + 2, y0 * 16, 2, o + 14, y0 * 16 + 2.6, 13, 'smooth_sandstone'), vr=.9)
    if what.startswith('painting:'): f.painting(i, y0, 0, 'south', what[9:])
    else: prop(f, i + .5, y0 + .165, .48, what, size or h * .84, vr=.9)
    lamp(f, i, y0 + h - 1, 0, 10)


def retable(c, x, y, z, face='south', saints=('saint_joseph_whole', 'virgin', 'saint_joseph_whole'), wood='mangrove', gild='smooth_sandstone'):
    """Carved and gilded altarpiece, 7 wide (x -3..3), 1 deep, 9.5 high, wall piece: three niches between columns, upper storey with crucifix, scrolls, sunburst.
    saints: three props (or 'painting:macondo:saint_a')."""
    f = _f(c, x, y, z, face); g = 'gold_block'; w = f'{wood}_planks'; p = _st(wood); sd = gild if gild.startswith('smooth') else gild
    f.fill(-3, 0, 0, 3, 0, 0, w); 
    for i in range(-3, 4): _panels(f, i, wood, 3, 13.6)
    _px(f, (-49, 0, 0, 65, 2, 17.6, p), (-49, 15, 0, 65, 17.4, 18, g), vr=.9)
    for i in (-3, -1, 1, 3): _column(f, i, 1, 3, gild, g, p)
    f.fill(-2, 4, 0, -2, 4, 0, w); f.fill(2, 4, 0, 2, 4, 0, w)
    for i in (-2, 2): _px(f, (i * 16, 48, 0, i * 16 + 16, 64, 6, w), (i * 16 + 2, 50, 6, i * 16 + 14, 61, 6.8, g), (i * 16 + 3.4, 51.4, 6.6, i * 16 + 12.6, 59.6, 7.2, 'blue_terracotta'), vr=.9); f.set(i, 4, 0, w)
    _niche(f, -2, 1, 2, saints[0], 'light_blue_terracotta'); _niche(f, 2, 1, 2, saints[2], 'light_blue_terracotta'); _niche(f, 0, 1, 3, saints[1], 'blue_terracotta', 2.3)
    for i in (-3, -1, 0, 1, 3): f.set(i, 4, 0, w)
    _px(f, (-50, 63, 0, 66, 66, 19, p), (-51, 66, 0, 67, 68, 20.4, g), (-49, 72, 0, 65, 73, 17.2, g), vr=.9)
    for i in (-3, -2, -1, 0, 1, 2, 3): _px(f, (i * 16 + 5, 68.4, 15.8, i * 16 + 11, 71.6, 17, g), vr=.9)
    for i in (-1, 1): _column(f, i, 5, 2, gild, g, p)
    _px(f, (0, 80, 0, 16, 112, .8, 'red_terracotta'), vr=.9); prop(f, .5, 5.1, .3, 'crucifix', 1.75, vr=.9); lamp(f, 0, 6, 0, 10)
    for e, k in ((-3, 1), (3, -1)):                                                  # scrolls beside the upper storey
        f.set(e + k, 5, 0, w); f.set(e, 5, 0, f'{wood}_slab')
        _px(f, (e * 16 + 4, 88, 2, e * 16 + 12, 100, 12, g), (e * 16 + 5, 100, 3, e * 16 + 11, 104, 11, p), (e * 16 + 6.4, 104, 5, e * 16 + 9.6, 110, 9, g), ((e + k) * 16 + (0 if k > 0 else 4), 96, 1, (e + k) * 16 + (12 if k > 0 else 16), 100, 13, g), ((e + k) * 16 + (6 if k > 0 else 0), 100, 1, (e + k) * 16 + (16 if k > 0 else 10), 106, 12, p), vr=.9)
    f.fill(-1, 7, 0, 1, 7, 0, w); _px(f, (-18, 111, 0, 34, 114, 18.6, p), (-19, 114, 0, 35, 116, 20, g), (-17, 122, 0, 33, 125, 18, g), (-8, 125, 0, 24, 130, 12, p), (-9, 130, 0, 25, 132, 13.4, g), vr=.9)
    for k in range(8): f.block_display(.5, 8.75, .34, g, (.09, 1.9 if k % 2 == 0 else 1.35, .06), 0, 0, (-.5, -.5, -.5), '{view_range:.9f}') if k == 0 else _ray(f, .5, 8.75, .34 + k * .004, 1.9 if k % 2 == 0 else 1.35, k * 22.5, g)
    _d(f, .5, 8.42, .42, 'ochre_froglight', (.5, .66, .1), bright=13, vr=.9); _d(f, .5, 8.52, .42, 'ochre_froglight', (.66, .46, .1), bright=13, vr=.9); _d(f, .5, 8.6, .46, 'white_wool', (.24, .2, .12), vr=.9)


def _ray(f, x, y, z, L, deg, m, w=.09):
    """Bar of length L through (x, y), turned by deg in the wall plane (needs a true roll, so it writes the display's own rotation)."""
    a = math.radians(deg) / 2; s = S(m)
    f.entity(x, y, z, {'id': 'minecraft:block_display', 'block_state': {'Name': 'minecraft:' + bl.STATE_NAME[s], **({'Properties': dict(bl.STATE_PROPS[s])} if bl.STATE_PROPS[s] else {})}, 'view_range': nbt.Float(.9),
        'transformation': {'left_rotation': [nbt.Float(0), nbt.Float(0), nbt.Float(math.sin(a)), nbt.Float(math.cos(a))], 'right_rotation': [nbt.Float(0)] * 3 + [nbt.Float(1)],
                           'translation': [nbt.Float(-w / 2 * math.cos(2 * a) + L / 2 * math.sin(2 * a)), nbt.Float(-w / 2 * math.sin(2 * a) - L / 2 * math.cos(2 * a)), nbt.Float(-.03)], 'scale': [nbt.Float(w), nbt.Float(L), nbt.Float(.06)]}})


def _column(f, i, y0, h, stone, g, p):
    """Engaged column with base, bands and capital in the cells (i, y0..y0+h-1, 0)."""
    a, b = y0 * 16, (y0 + h) * 16; o = i * 16
    _px(f, (o, a, 0, o + 16, b, 4, p), (o + 1.6, a, 2, o + 14.4, a + 5, 15.6, p), (o + 1, a + 5, 2, o + 15, a + 6.4, 16.2, g), (o + 3.6, a + 6.4, 4, o + 12.4, b - 7, 13, stone), (o + 5, a + 6.4, 4, o + 11, b - 7, 14.2, stone), (o + 2.4, a + 6.4, 4, o + 13.6, b - 7, 11.4, stone),
        (o + 2, b - 7, 3, o + 14, b - 5.6, 15, g), (o + 1.4, b - 5.6, 2, o + 14.6, b - 2, 15.6, stone), (o + .6, b - 2, 1, o + 15.4, b, 16.6, g), vr=.9)
    m = (a + b) / 2 - 2; _px(f, (o + 2, m, 4, o + 14, m + 2, 14.8, g), vr=.9)
    f.fill(i, y0, 0, i, y0 + h - 1, 0, 'barrier')


def side_altar(c, x, y, z, face='south', saint='virgin', color='light_blue'):
    """Side altar, 3 wide, 1 deep, 4.4 high, wall piece: laced table, statue under a gilt arch, candles, flowers, votive lights. saint: a prop or 'painting:<variant>'."""
    f = _f(c, x, y, z, face); g = 'gold_block'; w = 'smooth_quartz'
    for i in (-1, 0, 1): f.set(i, 0, 0, w)
    _px(f, (-17, 14.6, 0, 33, 16.8, 17.4, 'calcite'), (-15, 9, 15.8, 31, 16, 17.8, 'white_wool'), (-15, 8, 15.7, 31, 9.2, 17.9, 'yellow_wool'), (-16.4, 0, 15.6, 32.4, 1.6, 17, 'calcite'))
    _niche(f, 0, 1, 2, saint, f'{color}_terracotta')
    for o in (-10, 16): _px(f, (o, 17, 0, o + 10, 48, 1.4, f'{color}_terracotta'), (o + 2.4, 17, 1, o + 7.6, 44, 6, 'smooth_sandstone'), (o + 1.4, 17, 1, o + 8.6, 20, 7, g), (o + 1.4, 44, 1, o + 8.6, 48, 7, g))
    _px(f, (-12, 48, 0, 28, 51, 9, 'smooth_sandstone'), (-13, 51, 0, 29, 52.6, 10, g), (-6, 52.6, 0, 22, 57, 7, 'smooth_sandstone'), (-7, 57, 0, 23, 58.4, 8, g), (2, 58.4, 0, 14, 63, 6, 'smooth_sandstone'), (1, 63, 0, 15, 64.2, 7, g), (7.4, 64.2, 2, 8.6, 71, 3.2, g), (5.4, 67, 2, 10.6, 68.2, 3.2, g))
    for k, (u, h) in enumerate(((-.8, .3), (-.5, .2), (1.5, .2), (1.8, .3))): _d(f, u, 1.06, .7, g, (.11, .03, .11), 45); _d(f, u, 1.08, .7, g, (.04, h, .04)); _candle(f, u, 1.08 + h, .7, .85)
    _d(f, -.15, 1.06, .85, 'potted_red_tulip', .5); _d(f, 1.15, 1.06, .85, 'potted_oxeye_daisy', .5); lamp(f, -1, 1, 0, 11); lamp(f, 1, 1, 0, 11)


def candle_stand(c, x, y, z, face='south'):
    """Iron rack of votive lights in red glasses, 1 wide, 1 deep, 1.2 high, free piece."""
    f = _f(c, x, y, z, face); m = 'polished_blackstone'; r = c.w.rng
    for k in range(3):
        y0 = 9 + k * 3.4; z0 = 11 - k * 4; _px(f, (.6, y0, z0, 15.4, y0 + .8, z0 + 3.4, m))
        for j in range(5):
            _px(f, (1.6 + j * 2.8, y0 + .8, z0 + .7, 3.4 + j * 2.8, y0 + 3, z0 + 2.5, 'red_stained_glass'))
            if r.random() < .8: _d(f, (2.5 + j * 2.8) / 16, (y0 + 1.4) / 16, (z0 + 1.6) / 16, 'ochre_froglight', (.03, .09, .03), 45, bright=15)
    _px(f, (.6, 0, 1, 1.4, 16, 2, m), (14.6, 0, 1, 15.4, 16, 2, m), (.6, 0, 13, 1.4, 9, 14, m), (14.6, 0, 13, 15.4, 9, 14, m), (5, 3, 6, 11, 6, 10, 'dark_oak_planks')); lamp(f, 0, 1, 0, 9)


def confessional(c, x, y, z, face='south', wood='dark_oak'):
    """Confessional, 3 wide, 1 deep, 3.3 high, wall piece: priest's seat behind a purple curtain in the middle, a lattice and kneeler on each side."""
    f = _f(c, x, y, z, face); q = f'{wood}_planks'; p = _st(wood)
    for i in (-1, 1): f.fill(i, 0, 0, i, 1, 0, q)
    f.set(0, 0, 0, f'{wood}_stairs[facing=north]')
    for i in (-1, 1):
        o = i * 16; _px(f, (o + 1, 1, 15.6, o + 15, 14, 16.4, p), (o + 3, 3, 16.2, o + 13, 12, 16.8, q), (o + 2, 0, 16.4, o + 14, 3, 21, p), (o + 2, 3, 16.6, o + 14, 4, 20.6, 'red_wool'), (o + 1, 15, 15.6, o + 15, 31.4, 16.4, p)); f.block_display(o / 16 + .5, 1.08, 1.17, 'oak_trapdoor[open=true,facing=south]', (.6, .75, .3), 0, 0, extra='{view_range:.6f}')
    _px(f, (-17, 0, 0, -15, 33, 17.4, p), (31, 0, 0, 33, 33, 17.4, p), (-1, 0, 0, 1, 33, 17.4, p), (15, 0, 0, 17, 33, 17.4, p), (1, 0, 14, 15, 13, 15.4, q), (1, 13, 13, 15, 14.4, 16.6, p), (1, 14, 13.4, 6, 32, 15.4, 'purple_wool'), (10, 14, 13.4, 15, 32, 15.4, 'purple_wool'), (1, 28, 14, 15, 33, 16, 'purple_wool'),
        (-18, 32, 0, 34, 35, 18.6, p), (-19.4, 35, 0, 35.4, 37, 20, q), (-6, 37, 0, 22, 42, 14, p), (-7, 42, 0, 23, 43.6, 15.4, q), (0, 43.6, 0, 16, 47, 11, p), (7.4, 47, 4, 8.6, 55, 5.2, 'gold_block'), (5, 51, 4, 11, 52.2, 5.2, 'gold_block'), vr=.8)
    f.set(0, 2, 0, 'barrier'); f.set(-1, 2, 0, 'barrier'); f.set(1, 2, 0, 'barrier')


def _oct(f, r, y0, y1, m, cx=8, cz=8):
    """Eight-sided drum of radius r pixels between heights y0 and y1."""
    _px(f, (cx - r, y0, cz - r * .42, cx + r, y1, cz + r * .42, m), (cx - r * .42, y0, cz - r, cx + r * .42, y1 - .03, cz + r, m), (cx - r * .73, y0, cz - r * .73, cx + r * .73, y1 - .06, cz + r * .73, m))


def font(c, x, y, z, stone='calcite'):
    """Baptismal font on two steps, 1.7 wide, 1.4 high, free piece (blocks the one cell)."""
    f = c.frame(x, y, z); f.set(0, 0, 0, 'barrier')
    for r, a, b, m in ((13.4, 0, 3, 'smooth_stone'), (10.6, 3, 5.4, 'smooth_stone'), (4.6, 5.4, 13, stone), (6, 8.4, 9.6, 'gold_block'), (7.4, 13, 15.6, stone), (9.6, 15.6, 20.4, stone), (10.2, 20.4, 21.6, 'gold_block'), (8.4, 21.4, 21.9, 'light_blue_stained_glass')): _oct(f, r, a, b, m)
    _i(f, .95, 1.37, .3, 'nautilus_shell', .32, 30, True)


def pulpit(c, x, y, z, face='south', wood='dark_oak'):
    """Pulpit hung on a wall, wall piece, 4 wide (x -1..2), 2 deep, 5.6 high: eight-sided basket on a foot with its floor at y+2, stair along the wall on its +x side, sounding board above."""
    f = _f(c, x, y, z, face); q = f'{wood}_planks'; p = _st(wood); g = 'gold_block'
    f.set(0, 1, 0, f'{wood}_slab[type=top]'); f.set(1, 1, 0, f'{wood}_stairs[facing=west]'); f.set(2, 0, 0, f'{wood}_stairs[facing=west]'); f.set(1, 0, 0, q); f.set(0, 1, 1, f'{wood}_slab[type=top]')
    for r, a, b, m in ((3, 0, 12, p), (4.6, 0, 2, q), (4.2, 11, 13, g), (7, 14, 20, p), (11, 20, 26, q), (15.4, 26, 32.4, p)): _oct(f, r, a, b, m, 8, 14)
    def side(cx, cz, w, yaw): _d(f, cx / 16, 2.0, cz / 16, q, (w / 16, .9, .1), yaw); _d(f, cx / 16, 2.12, cz / 16, g, (w / 16 * .6, .62, .13), yaw); _d(f, cx / 16, 2.16, cz / 16, 'red_terracotta', (w / 16 * .48, .54, .15), yaw); _d(f, cx / 16, 2.9, cz / 16, p, (w / 16 + .08, .1, .2), yaw)
    side(8, 29, 13, 0); side(-7, 14, 13, 90); side(-2.6, 24.6, 13, 45); side(18.6, 24.6, 13, -45); _px(f, (16, 32, 16, 17.6, 48, 20, q))
    _px(f, (30, 0, 14.4, 31.6, 24, 16, p), (16, 40, 14.6, 17.4, 46, 16, p), (4, 47.6, 24, 12, 48.6, 30, 'red_wool')); _i(f, .5, 3.05, 1.7, 'writable_book', .45, 0, True)
    f.block_display(1.5, 1.95, .97, p, (.08, .08, 1.5), 90, -45, (-.5, -.5, -.5), '{view_range:.7f}')
    for r, a, b, m in ((17, 78, 81, p), (18, 81, 82.4, g), (12, 82.4, 86, q), (7, 86, 90, p), (2, 90, 96, g)): _oct(f, r, a, b, m, 8, 13)
    _px(f, (1, 48, 0, 15, 80, 1.4, p), (4.6, 54, 1.4, 11.4, 74, 1.8, g))


def organ(c, x, y, z, face='south', wood='dark_oak'):
    """Church organ, 5 wide, 2 deep (the bench stands in z+1), 6 high, wall piece: panelled case, two rows of keys, towers of tin pipes, gilded crests."""
    f = _f(c, x, y, z, face); q = f'{wood}_planks'; p = _st(wood); g = 'gold_block'
    for i in range(-2, 3): f.fill(i, 0, 0, i, 1, 0, q)
    for i in (-2, -1, 1, 2): _panels(f, i, wood, 3, 14); _px(f, (i * 16 + 1.4, 18, 15.7, i * 16 + 14.6, 30, 16.6, p), (i * 16 + 3.6, 20, 16.4, i * 16 + 12.4, 28, 17, q))
    _px(f, (-33, 0, 0, 49, 2, 17.6, p), (-33, 30.6, 0, 49, 33, 18.6, p), (-34, 33, 0, 50, 34.2, 19.6, g), (0, 12, 15.6, 16, 14, 24, p), (.8, 14, 16, 15.2, 14.8, 23.4, 'white_concrete'), (.8, 14.8, 16, 15.2, 15.3, 19.6, 'black_concrete'), (0, 15.6, 15.6, 16, 17, 20, p), (.8, 17, 15.8, 15.2, 17.7, 19.6, 'white_concrete'), (.8, 17.7, 15.8, 15.2, 18.1, 17.4, 'black_concrete'),
        (0, 0, 21.6, 1.6, 12, 23.2, p), (14.4, 0, 21.6, 16, 12, 23.2, p), (2, 19, 15.8, 14, 26, 16.6, 'white_wool'), (.4, .6, 17, 15.6, 1.4, 21, p), vr=.8)
    for e in (-1.6, 17.6): _d(f, e / 16, 1.06, 1.1, 'gold_block', .1); _candle(f, e / 16, 1.12, 1.1, .8)
    def pipe(u, h, w, zz=9): _px(f, (u - w / 2, 34.2, zz - w / 2, u + w / 2, 34.2 + h, zz + w / 2, 'iron_block'), (u - w / 2 - .1, 36.6, zz + w / 2 - .3, u + w / 2 + .1, 38, zz + w / 2 + .15, 'black_concrete'), vr=.9)
    for u, t in ((-26, 44), (8, 54), (42, 44)):                                      # round towers
        for k in range(-2, 3): pipe(u + k * 4.6, t - 8 - abs(k) * 5, 3.8, 13 - abs(k) * 2.4)
        _px(f, (u - 12, 34.2 + t - 6, 0, u + 12, 34.2 + t - 2, 17, p), (u - 13, 34.2 + t - 2, 0, u + 13, 34.2 + t, 18.4, g), (u - 7, 34.2 + t, 2, u + 7, 34.2 + t + 4, 12, p), (u - 2, 34.2 + t + 4, 4, u + 2, 34.2 + t + 8, 8, g), vr=.9)
        _px(f, (u - 13, 34.2, 0, u - 11.4, 34.2 + t - 6, 13, p), (u + 11.4, 34.2, 0, u + 13, 34.2 + t - 6, 13, p), vr=.9)
    for s_ in (-1, 1):
        for k in range(3): pipe(8 + s_ * (14.6 + 2.6 * k), 18 + 4 * abs(k - 1), 2, 8)
        _px(f, (8 + s_ * 17 - 4, 62, 2, 8 + s_ * 17 + 4, 65, 12, g), vr=.9)
    _px(f, (-33, 34, 0, 49, 80, 1, q), vr=.9); bench(f, 0, 0, 2, 'north', 1, 'plank', wood)


def bier(c, x, y, z, face='south', open=False):
    """Coffin on two trestles with four tall candles around it, 1 x 2 (z..z+1), free piece."""
    f = _f(c, x, y, z, face); p = _st('dark_oak'); q = 'dark_oak_planks'
    _px(f, (1, 0, 5, 15, 7, 7, p), (1, 0, 25, 15, 7, 27, p), (1.6, 7, .6, 14.4, 12.6, 31.4, q), (.8, 12.6, 0, 15.2, 13.8, 32, p) if not open else (2.4, 12, 1.6, 13.6, 12.8, 30.4, 'white_wool'), (7.2, 13.8, 6, 8.8, 14.6, 22, 'gold_block'), (4, 13.8, 10, 12, 14.6, 11.6, 'gold_block'))
    for u in (-.25, 1.25):
        for v in (.1, 1.9): _d(f, u, 0, v, 'polished_blackstone', (.22, .04, .22), 45); _d(f, u, .04, v, 'gold_block', (.06, .8, .06)); _d(f, u, .84, v, 'gold_block', (.16, .03, .16), 45); _candle(f, u, .87, v, 1.)


# ------------------------------------------------------------------ station and offices
def ticket_office(c, x, y, z, face='south', w=3, sign='售票处', wood='oak'):
    """Ticket counter closing a room, w wide, 1 deep, 3 high, free piece (its back is the clerk's side): panels, brass grille with a hatch, lettered board."""
    f = _f(c, x, y, z, face); X = list(_w(w)); a, b = X[0] * 16, X[-1] * 16 + 16; p = _st(wood)
    for i in X:
        f.set(i, 0, 0, f'{wood}_planks'); _panels(f, i, wood); f.set(i, 2, 0, f'{wood}_planks')
        f.set(i, 1, 0, 'waxed_copper_bars[east=true,west=true]')
    _px(f, (a - .8, 15.6, -2, b + .8, 17.2, 19, p), (a - .6, 0, 15.6, b + .6, 1.6, 17, p), (a - 1, 31, -.8, b + 1, 33, 17, p), (a - 1, 46.6, -1, b + 1, 48.6, 17.4, p), (a + 1.4, 35, 15.8, b - 1.4, 45, 16.8, 'green_terracotta'), (1, 17, 6.6, 15, 22.6, 9.4, 'gold_block'), (2.4, 17, 6.2, 13.6, 21.4, 9.8, 'black_concrete'))
    f.text((a + b) / 32, 2.32, 1.07, sign, 1.4, 0, 0, '#F2E2B0', extra='{view_range:.8f}')
    _i(f, .5, 1.08, .9, 'paper', .3, 20, True); prop(f, X[0] + .4, 1.08, -.0 + .2, 'oil_lamp', .4, vr=.4)


def telegraph_desk(c, x, y, z, face='south', w=3):
    """Telegraphist's desk, w wide, 1 deep, wall piece (chair at z+1 looking north): key and tape machine, piles of forms, pigeonholes, wires with insulators running up the wall."""
    f = _f(c, x, y, z, face); desk(f, 0, 0, 0, 'south', 'oak', (), w); a, b = _w(w)[0], _w(w)[-1]; prop(f, .5, 1.05, .45, 'telegraph', .62, vr=.5)
    _d(f, b + .5, 1.05, .4, 'white_concrete', (.3, .1, .22), 8); _i(f, b + .5, 1.15, .4, 'paper', .34, 30, True); oil_lamp(f, a + .3, 1.05, .35, .5)
    f.set(a, 2, 0, S('chiseled_bookshelf', facing='south', **{f'slot_{k}_occupied': k % 2 == 0 for k in range(6)})); f.set(b, 2, 0, S('chiseled_bookshelf', facing='south', **{f'slot_{k}_occupied': k in (1, 2) for k in range(6)}))
    _px(f, (5, 17, 0, 5.5, 60, .5, 'black_concrete'), (10, 17, 0, 10.5, 60, .5, 'black_concrete'), (4, 40, 0, 12, 48, 2, 'oak_planks'), (5, 42, 2, 7, 45, 3.6, 'white_concrete'), (9, 42, 2, 11, 45, 3.6, 'white_concrete'))


def luggage(c, x, y, z, face='south', w=2):
    """Travellers' trunks, cases and a hat box, w wide, 1 deep, free piece."""
    f = _f(c, x, y, z, face); X = _w(w); prop(f, X[0] + .5, 0, .5, 'trunk_stack', 1.15, vr=.5)
    for k, i in enumerate(X[1:]): prop(f, i + .5, 0, .5, 'suitcase' if k % 2 else 'suitcase_gypsy', .85, 15 - 30 * (k % 2), vr=.5); _oct(f.frame(i, 0, 0), 4, 9.5, 14, 'cyan_terracotta') if k == 1 else None


def safe(c, x, y, z, face='south'):
    """Iron safe, 1x1, 1.2 high, wall piece."""
    f = _f(c, x, y, z, face); f.set(0, 0, 0, 'polished_deepslate'); g = 'gold_block'; m = 'green_terracotta'
    _px(f, (.6, 0, .6, 3.6, 1.6, 17, 'polished_blackstone'), (-.2, 1.4, -.1, 16.2, 19, 16, 'gray_concrete'), (1.2, 2.8, 15.8, 14.8, 17.6, 17, m), (1.8, 3.4, 16.9, 14.2, 3.9, 17.2, g), (1.8, 16.6, 16.9, 14.2, 17.1, 17.2, g), (1.8, 3.4, 16.9, 2.3, 17.1, 17.2, g), (13.7, 3.4, 16.9, 14.2, 17.1, 17.2, g), (.4, 5, 16, 1.4, 7.4, 17.6, g), (.4, 13, 16, 1.4, 15.4, 17.6, g), (9.6, 12, 17, 11.6, 14, 17.8, g))
    for k in range(3): _ray(f, .4, .56, 1.1, .34, 60 * k + 15, g, .035)
    _d(f, .4, .51, 1.12, g, (.1, .1, .05))


def filing_cabinet(c, x, y, z, face='south', h=2, color='oak_planks'):
    """Filing cabinet, 1x1, h blocks high, wall piece: two drawers a block, brass handles and labels."""
    f = _f(c, x, y, z, face); f.fill(0, 0, 0, 0, h - 1, 0, color); p = _st('oak') if color == 'oak_planks' else color
    for k in range(2 * h): _px(f, (1, k * 8 + 1, 15.7, 15, k * 8 + 7.4, 16.7, p), (5, k * 8 + 2.4, 16.7, 11, k * 8 + 3.4, 17.6, 'gold_block'), (5.6, k * 8 + 4.8, 16.7, 10.4, k * 8 + 6.6, 17, 'white_concrete'))


def typewriter_desk(c, x, y, z, face='south', wood='oak'):
    """Clerk's desk of 1920, 3 wide, 1 deep, wall piece with a swivel chair at z+1: typewriter, papers, telephone, green lamp."""
    f = _f(c, x, y, z, face); desk(f, 0, 0, 0, 'south', wood, (), 3); prop(f, .45, 1.05, .5, 'typewriter', .55, vr=.5); g = 'gold_block'
    _px(f, (-13, 16.7, 4, -7, 17.6, 9, g), (-10.6, 17.6, 6, -9.6, 26, 7, g), (-15, 26, 3, -5, 28.6, 10, 'green_stained_glass'), (-14, 26.2, 4, -6, 28.2, 9, 'green_terracotta')); _d(f, -.63, 1.55, .4, 'ochre_froglight', (.4, .05, .2), bright=15); lamp(f, -1, 1, 0, 12)
    _px(f, (24, 16.7, 4, 28, 18, 8, 'black_concrete'), (25.4, 18, 5.4, 26.6, 24, 6.6, 'black_concrete'), (24.6, 24, 4.6, 27.4, 26, 9, 'black_concrete'), (22.6, 19, 5.4, 24, 24.6, 6.6, 'black_concrete')); _d(f, 1.25, 1.05, .66, 'white_concrete', (.24, .06, .32), 12)
    swivel_chair(f, 0, 0, 1, 'north')


def swivel_chair(c, x, y, z, face='south', color='green'):
    """Oak office chair on a turning foot, 1x1, free piece."""
    f = _f(c, x, y, z, face); p = _st('oak')
    _px(f, (2, .6, 7, 14, 1.8, 9, p), (7, .6, 2, 9, 1.7, 14, p), (7.2, 1.8, 7.2, 8.8, 7, 8.8, 'polished_blackstone'), (2.6, 7, 2.6, 13.4, 8.4, 13.4, p), (3.4, 8.4, 3.4, 12.6, 9.2, 12.8, f'{color}_terracotta'), (2.4, 14, 1.8, 13.6, 18, 3, p), (2.6, 8, 2, 3.8, 18, 3, p), (12.2, 8, 2, 13.4, 18, 3, p), (5.6, 8, 2.1, 6.4, 14, 2.9, p), (9.6, 8, 2.1, 10.4, 14, 2.9, p), (1.4, 12, 2.4, 2.8, 13.2, 10, p), (13.2, 12, 2.4, 14.6, 13.2, 10, p))


def map_wall(c, x, y, z, face='south'):
    """Wall map (3 x 2 painting) in a wooden frame with coloured pins, 3 wide, wall piece; y = its lower row."""
    f = _f(c, x, y, z, face); f.painting(0, 0, 0, 'south', 'macondo:map_of_macondo'); p = _st('oak')
    _px(f, (-17, -1, 0, 33, .4, 1.6, p), (-17, 31.6, 0, 33, 33, 1.6, p), (-17.4, -1, 0, -15.8, 33, 1.6, p), (31.8, -1, 0, 33.4, 33, 1.6, p))
    for u, v, m in ((-9, 20, 'red'), (4, 12, 'red'), (15, 22, 'yellow'), (24, 9, 'red')): _px(f, (u, v, 1, u + .9, v + .9, 2.6, f'{m}_concrete'))


def fan(c, x, y, z, light=True):
    """Ceiling fan (prop), hung piece: y = the cell under the ceiling."""
    prop(c, x + .5, y + 1, z + .5, 'ceiling_fan', 1.9, hang=True, vr=.8)
    if light: lamp(c, x, y, z, 13)


def hat_stand(c, x, y, z, hat='hat_panama'):
    """Coat and hat stand, 1x1, 1.9 high, free piece. hat: a hat prop ('hat_panama', 'hat_vueltiao', 'pith_helmet') or None."""
    f = c.frame(x, y, z); p = _st('dark_oak'); _px(f, (7.2, 0, 7.2, 8.8, 30, 8.8, p), (3, 0, 7, 13, 1.2, 9, p), (7, 0, 3, 9, 1.1, 13, p), (4, 25, 7.5, 12, 26, 8.5, p), (7.5, 27, 4, 8.5, 28, 12, p), (9, 12, 6, 14, 25, 10.4, 'gray_wool'))
    if hat: prop(f, .5, 1.74, .3, hat, .5, vr=.4)


# ------------------------------------------------------------------ bathroom
def bathtub(c, x, y, z, face='south', tap=True):
    """Claw-foot bath (prop), 2 wide (x and x+1), 1 deep, wall piece, with brass pipes and taps on the wall."""
    f = _f(c, x, y, z, face); prop(f, 1, 0, .5, 'bathtub', 1.9, vr=.6); g = 'gold_block'
    if tap: _px(f, (29, 0, .4, 30, 26, 1.4, g), (31, 0, .4, 32, 26, 1.4, g), (28.4, 17, .4, 32.6, 18.2, 4.6, g), (30, 15, 3.6, 31, 17, 4.6, g), (27.6, 18, 1.4, 29.4, 19.6, 3, 'white_concrete'), (31.6, 18, 1.4, 33.4, 19.6, 3, 'white_concrete'))


def cistern(c, x, y, z, w=2, d=2, wall='smooth_quartz', gourd=True):
    """Bathing tank of the old houses: water basin w x d inside a wall one block high, cells x-1..x+w, z-1..z+d; origin = first water cell; free piece."""
    c.walls(x - 1, y, z - 1, x + w, y, z + d, wall); c.fill(x, y, z, x + w - 1, y, z + d - 1, 'water'); f = c.frame(x, y, z)
    _px(f, (-17, 16, -17, w * 16 + 17, 17.4, .6, 'calcite'), (-17, 16, d * 16 - .6, w * 16 + 17, 17.4, d * 16 + 17, 'calcite'), (-17, 16, .6, .6, 17.4, d * 16 - .6, 'calcite'), (w * 16 - .6, 16, .6, w * 16 + 17, 17.4, d * 16 - .6, 'calcite'))
    if gourd: _d(f, -.5, 1.09, .5, 'flower_pot', .7); _i(f, w + .4, 1.1, .4, 'bowl', .5, 30, True); _d(f, w + .5, 1.09, d + .4, 'white_wool', (.5, .16, .36), 12)


def basin(c, x, y, z, face='south', mirror=True):
    """Pedestal washbasin of 1920 with brass taps, mirror, shelf and towel ring, 1 wide, 1 deep, 2.6 high, wall piece."""
    f = _f(c, x, y, z, face); w = 'smooth_quartz'; g = 'gold_block'
    _px(f, (5.4, 0, 2.6, 10.6, 10, 7.4, w), (4.4, 0, 1.6, 11.6, 1.4, 8.4, w), (2, 10, .4, 14, 13, 12, w), (1, 13, 0, 15, 14.4, 13, w), (1, 14.4, 0, 15, 16, 3, w), (1, 14.4, 11.8, 15, 15.4, 13, w), (1, 14.4, 3, 2.4, 15.4, 11.8, w), (13.6, 14.4, 3, 15, 15.4, 11.8, w), (2.4, 14.4, 3, 13.6, 14.9, 11.8, 'light_blue_stained_glass'),
        (3.6, 16, 1.4, 4.6, 18, 2.4, g), (11.4, 16, 1.4, 12.4, 18, 2.4, g), (3.6, 17, 1.4, 4.6, 17.8, 5, g), (11.4, 17, 1.4, 12.4, 17.8, 5, g), (15.6, 8, 1, 16.4, 15, 7, 'white_wool'))
    if mirror: _px(f, (2, 23, 0, 14, 40, .7, g), (3.2, 24.2, .7, 12.8, 38.8, .9, 'white_concrete'), (3.2, 24.2, .9, 12.8, 38.8, 1.1, 'light_blue_stained_glass'), (1.6, 20.4, 0, 14.4, 21.2, 4.4, 'glass'))


def toilet(c, x, y, z, face='south'):
    """Water closet of 1920 with a high wooden tank and pull chain, 1 wide, 1 deep, 3 high, wall piece."""
    f = _f(c, x, y, z, face); w = 'smooth_quartz'; p = _st('oak'); g = 'gold_block'
    _px(f, (5, 0, 3, 11, 5, 11, w), (3.6, 5, 2, 12.4, 7.6, 13.4, w), (3, 7.6, 1.6, 13, 8.8, 14, p), (5, 8.7, 4, 11, 9, 11.6, 'light_blue_terracotta'), (3.4, 8.8, 1.2, 12.6, 18.6, 2.2, p), (7.4, 8.8, 0, 8.6, 32, 1.2, g), (2, 32, 0, 14, 41, 6, p), (1.6, 41, 0, 14.4, 42, 6.6, 'oak_planks'), (13.4, 20, 3, 13.7, 34, 3.3, g), (13, 18.6, 2.6, 14.1, 20, 3.7, 'white_concrete'))


def shower(c, x, y, z, face='south', curtain=True):
    """Barrel shower on its wooden stand (prop), 1.3 wide, 2.7 high, needs 3 clear, wall piece; cloth screen on one side."""
    f = _f(c, x, y, z, face); prop(f, .5, 0, .6, 'shower_barrel', 2.75, vr=.7)
    if curtain: _px(f, (-3.6, 4, 2, -2.6, 25, 12, 'white_wool'), (-3.2, 25, 1, -2.2, 26, 19, 'gold_block'), (-3.4, 4, 12, -2.4, 25, 15, 'white_wool'))


# ------------------------------------------------------------------ workshops, stables, yards
def workbench(c, x, y, z, face='south', w=3):
    """Carpenter's bench w wide, 1 deep, wall piece: vice, plane, axe, boards, shavings; tool board above (2.6 high in all)."""
    f = _f(c, x, y, z, face); table(f, 0, 0, 0, 'south', w, 1, 'spruce', 'trestle'); a, b = _w(w)[0], _w(w)[-1]; t = 1.05
    _px(f, (a * 16 + 2, 12, 16, a * 16 + 10, 17, 17.6, 'oak_planks'), (a * 16 + 5.4, 13.6, 17.6, a * 16 + 6.6, 14.8, 21, 'iron_block'), (a * 16 + 3.6, 13.8, 20.4, a * 16 + 8.4, 14.6, 21.2, _st('oak')))
    _d(f, .55, t, .45, 'birch_planks', (1.5, .05, .22), 6); _d(f, .4, t + .05, .5, 'birch_planks', (1.1, .05, .16), -9); _d(f, b + .4, t, .6, _st('dark_oak'), (.34, .1, .12), 30); _d(f, b + .36, t + .1, .6, _st('dark_oak'), (.06, .1, .06), 30); _i(f, a + .45, t, .5, 'iron_axe', .5, 40, True)
    r = c.w.rng
    for k in range(5): _d(f, float(r.uniform(a, b + 1)), 0.005, float(r.uniform(.2, 1.4)), 'birch_planks', (.14, .02 + .004 * k, .1), float(r.uniform(0, 90)), vr=.3)
    tool_rack(f, 0, 1, 0, 'south', w); 


def tool_rack(c, x, y, z, face='south', w=2, tools=('iron_axe', 'iron_pickaxe', 'shears', 'iron_shovel', 'iron_hoe', 'brush', 'iron_sword'), size=.6):
    """Board with tools on pegs, w wide, 1 high (hangs in the upper half of cell y and the lower half of y+1), wall piece."""
    f = _f(c, x, y, z, face); a, b = _w(w)[0] * 16, _w(w)[-1] * 16 + 16; r = c.w.rng
    _px(f, (a + 1, 8, 0, b - 1, 24, .7, 'spruce_planks'), (a + .4, 23.4, 0, b - .4, 24.8, 1.4, _st('spruce')), (a + .4, 7.4, 0, b - .4, 8.8, 1.4, _st('spruce'))); n = int(w * 1.7)
    for k in range(n): _i(f, a / 16 + .3 + k * (w - .6) / max(1, n - 1), 1.0, .085, tools[(k * 3 + w) % len(tools)], size)


def field_tools(c, x, y, z, face='south', w=2):
    """Hoes, shovels and machetes leaning against a wall, w wide, wall piece."""
    f = _f(c, x, y, z, face); r = c.w.rng
    for k in range(w * 2):
        u = _w(w)[0] + .3 + k * .5; m = ('iron_shovel', 'iron_hoe', 'iron_axe', 'iron_pickaxe')[k % 4]
        f.block_display(u, 0, .3, _st('oak'), (.05, 1.5 + .1 * (k % 3), .05), 0, -8, extra='{view_range:.4f}'); f.block_display(u, 1.38 + .1 * (k % 3) if k % 2 else 0, .14 if k % 2 else .32, 'iron_block', (.2, .22, .03) if k % 2 == 0 else (.3, .07, .06), 0, -8, extra='{view_range:.4f}')


def forge(c, x, y, z, face='south'):
    """Smithy, 3 wide, 3 deep in all, 4 high, wall piece: brick hearth with glowing coals under a hood, bellows, tongs; anvil and a cauldron of water in the row z+2."""
    f = _f(c, x, y, z, face); b = 'bricks'
    f.set(0, 0, 0, b); f.set(1, 0, 0, b); f.set(0, 2, 0, 'brick_stairs[facing=north,half=top]'); f.set(1, 2, 0, 'brick_stairs[facing=north,half=top]'); f.set(0, 3, 0, 'brick_stairs[facing=north]'); f.set(1, 3, 0, 'brick_stairs[facing=north]')
    _px(f, (-.4, 16, 0, 2, 19, 16.4, b), (30, 16, 0, 32.4, 19, 16.4, b), (2, 16, 14.4, 30, 18.6, 16.4, b), (2, 16, 0, 30, 17.4, 14.4, 'coal_block'), (9, 17.2, 4, 23, 18.6, 12, 'magma_block'), (-.6, 30.6, 14, 32.6, 32.6, 17.4, 'polished_blackstone')); _d(f, 1, 1.1, .5, 'fire', (.7, .4, .5), bright=15); lamp(f, 0, 1, 0, 14); lamp(f, 1, 1, 0, 14)
    p = _st('spruce'); _px(f, (-15, 12, 3, -4, 14, 13, p), (-14, 14, 4, -5, 17, 12, 'brown_terracotta'), (-15, 17, 3, -4, 18.6, 13, p), (-4, 14.4, 7, 1, 16.6, 9, 'iron_block'), (-13, 0, 5, -11, 12, 7, p), (-8, 0, 9, -6, 12, 11, p), (-17, 17.4, 7.4, -15, 18.2, 8.6, p))
    f.set(1, 0, 2, 'anvil[facing=east]'); f.set(-1, 0, 2, 'water_cauldron[level=3]'); _d(f, 1.75, .02, 1.7, 'oak_log', .3); _i(f, 1.5, 1.01, 2.5, 'iron_sword', .5, 60, True); f.block_display(.4, 1.12, .95, 'polished_blackstone', (.04, .04, .7), 12, -14, extra='{view_range:.4f}')


def barrels(c, x, y, z, face='south', w=3, h=2):
    """Pyramid of barrels lying on their sides, w wide at the bottom, h rows, 1 deep, wall piece."""
    f = _f(c, x, y, z, face)
    for j in range(h):
        n = w - j
        for k in range(n):
            u = _w(w)[0] + j * .5 + k
            if j % 2 == 0: f.set(int(u), j, 0, 'barrel[facing=south]')
            else: _d(f, u + .5, j, .5, 'barrel[facing=south]', 1.)
    if h > 1: _px(f, (_w(w)[0] * 16 - 1, 0, 12, _w(w)[0] * 16 + 2, 3, 16.4, 'spruce_planks'), (_w(w)[-1] * 16 + 14, 0, 12, _w(w)[-1] * 16 + 17, 3, 16.4, 'spruce_planks'))


def crates(c, x, y, z, w=2, d=2, h=2, fill='banana_bunch', chance=.75):
    """Stack of slatted crates over the cells x..x+w-1, z..z+d-1, up to h high, the top ones full of `fill` (a prop) or 'mango' 'orange' (coloured fruit)."""
    r = c.w.rng
    for i in range(w):
        for k in range(d):
            n = h if r.random() < chance else max(1, h - 1)
            for j in range(n): c.set(x + i, y + j, z + k, 'composter[level=0]')
            if fill in ('mango', 'orange'):
                _d(c, x + i + .5, y + n - .3, z + k + .5, 'orange_concrete_powder', (.86, .2, .86), vr=.6)
                for q in range(5): _d(c, x + i + .2 + .15 * q, y + n - .12, z + k + .25 + .5 * (q % 2), 'orange_terracotta' if fill == 'mango' else 'orange_concrete', .17, 30 * q)
            else:
                _d(c, x + i + .5, y + n - .34, z + k + .5, 'hay_block', (.86, .25, .86), vr=.6)
                for q in (0, 1): prop(c, x + i + .32 + .36 * q, y + n - .16, z + k + .5 + .1 * (1 - 2 * q), fill, .72, 100 * q + float(r.uniform(-20, 20)), vr=.7)


def cart(c, x, y, z, face='south', load='hay', wood='spruce'):
    """Two-wheeled ox cart standing level, 2 wide with its wheels, 3 long (z -1..1) and the pole 2 more to the front, free piece. load: 'hay', 'crates', 'sacks', 'wood' or None."""
    f = _f(c, x, y, z, face); q = f'{wood}_planks'; p = _st(wood)
    for k in (-1, 0, 1): f.set(0, 0, k, f'{wood}_trapdoor[half=top,facing=north]')
    _px(f, (-3, 14, -17, 19, 16, 33, q), (-3, 16, -17, -1.4, 23, 33, q), (17.4, 16, -17, 19, 23, 33, q), (-3, 16, -17, 19, 22, -15.6, q), (2, 12, -18, 4, 14, 48, p), (12, 12, -18, 14, 14, 48, p), (0, 12, 60, 16, 14, 62.4, p), (7, 12, 46, 9, 13.8, 64, p), (-7, 11, 7, 23, 13, 9, 'iron_block'), *((e, 23, g, e + 1.4, 29, g + 1.4, p) for e in (-3, 17.6) for g in (-16, 7, 31)))
    for u in (-.36, 1.36): _wheel(f, u, .74, .5, .74, .12, p, 'polished_blackstone')
    if load == 'hay': f.fill(0, 1, -1, 0, 1, 1, 'hay_block[axis=z]'); _d(f, .5, 1.92, .6, 'hay_block[axis=x]', (1.1, .5, 1.6), 9)
    if load == 'crates': crates(f, 0, 1, -1, 1, 3, 1)
    if load == 'sacks': [sack(f, .5, 1, k * .8 - .4, 'closed', 1., 20 * k) for k in range(3)]; sack(f, .5, 1.7, .5, 'closed', .9, 50)
    if load == 'wood': [_d(f, .02 + .32 * k + .16 * j, 1 + .29 * j, .5, 'jungle_log[axis=z]', (.31, .31, 2.6), 2 * k - 2) for j in range(3) for k in range(4 - j)]


def stall(c, x, y, z, face='south', w=3, d=3, wood='spruce', animal=None):
    """Stable box over cells x..x+w-1, z..z+d-1 (origin = back corner on the -x side): boarded sides 2 high, gate in the front row, straw, hay rack and trough at the back.
    animal: 'mule', 'horse', 'cow', 'donkey', 'pig' ... or None."""
    f = _f(c, x, y, z, face); r = c.w.rng
    for e in (-1, w):
        f.fill(e, 0, 0, e, 0, d - 1, f'{wood}_planks'); f.fill(e, 1, 0, e, 1, d - 1, f'{wood}_fence')
        for k in (0, d - 1): _d(f, e + .5, 0, k + .5, _st(wood), (.32, 2.75, .32), vr=.8)
        f.set(e, 0, d - 1, f'{wood}_fence')
    _px(f, (-14, 42, (d - 1) * 16 + 6, w * 16 + 14, 45, (d - 1) * 16 + 10, _st(wood)))
    f.fill(0, 0, d - 1, w - 1, 0, d - 1, f'{wood}_fence'); f.set(w // 2, 0, d - 1, f'{wood}_fence_gate[facing=south]')
    for i in range(w):
        for k in range(d - 1):
            if r.random() < .75: _d(f, i + .5, .002, k + .5, 'hay_block', (.9, .03 + .01 * ((i + k) % 3), .9), 90 * int(r.integers(2)))
    f.set(0, 0, 0, 'water_cauldron[level=3]'); f.set(w - 1, 0, 0, 'composter[level=0]'); _d(f, w - .5, .6, .5, 'hay_block', (.84, .5, .84))
    f.set(1, 1, 0, f'{wood}_trapdoor[facing=south,open=true]') if w > 2 else None; _d(f, 1.5, 1.05, .34, 'hay_block[axis=x]', (.9, .6, .2)) if w > 2 else None
    if animal: f.animal(w / 2, 0, 1.4, animal, 15, '{Silent:1b}' if animal != 'horse' else '{Silent:1b,Variant:3}')


def chicken_coop(c, x, y, z, face='south', wood='oak', hens=3):
    """Raised hen house, 3 wide, 2 deep (z 0..1), 3 high, free piece: slatted front, ladder, nests with eggs, thatched lid; hens around it."""
    f = _f(c, x, y, z, face); q = f'{wood}_planks'; p = _st(wood)
    for i in (-1, 1):
        for k in (0, 1): f.set(i, 0, k, f'{wood}_fence')
    f.fill(-1, 1, 0, 1, 1, 0, q); f.set(-1, 1, 1, f'{wood}_trapdoor[facing=south,open=false,half=bottom]') ; f.set(0, 1, 1, f'{wood}_trapdoor[facing=south,open=false,half=bottom]'); f.set(1, 1, 1, f'{wood}_trapdoor[facing=south,open=false,half=bottom]')
    _px(f, (-17, 16, 0, -15.6, 32, 32, q), (31.6, 16, 0, 33, 32, 32, q), *((-14 + k * 4.2, 19, 30.6, -13 + k * 4.2, 32, 31.4, p) for k in range(4)), *((17.6 + k * 4.2, 19, 30.6, 18.6 + k * 4.2, 32, 31.4, p) for k in range(4)), (-1, 19, 30.4, .4, 32, 31.6, p), (15.6, 19, 30.4, 17, 32, 31.6, p), (-16, 30.6, 30.2, 32, 32, 31.8, p), (-16, 19, 18, 32, 20.4, 30, 'hay_block'))
    f.fill(-2, 2, 0, 2, 2, 0, f'{wood}_slab'); f.fill(-2, 2, 1, 2, 2, 1, f'{wood}_slab'); _px(f, (-26, 40, -4, 42, 43, 17, 'hay_block[axis=x]'), (-26, 40, 17, 42, 42, 38, 'hay_block[axis=x]'), (-26, 43, 6, 42, 46, 26, 'hay_block[axis=x]'))
    f.block_display(.5, .56, 2.55, q, (.5, .06, 1.6), 0, 38, (-.5, -.5, -.5), '{view_range:.5f}'); 
    for k in range(4): f.block_display(.5, .3 + k * .22, 2.9 - k * .28, p, (.5, .05, .05), 0, 38, (-.5, -.5, -.5), '{view_range:.5f}')
    for k in range(3): _i(f, -.55 + k * .22, 1.3, 1.5, 'egg', .22)
    for k in range(hens): f.animal((-1.4, 2.3, 1.6, -.6)[k % 4], 0, (2.4, 1.8, 3.2, 3.4)[k % 4], 'chicken', (30, 200, 110, 320)[k % 4], '{Silent:1b,variant:"minecraft:warm"}')


def dovecote(c, x, y, z, wood='spruce', doves=4):
    """Pigeon house on a post, 1x1 at the foot, 1.8 wide above, 4.6 high, free piece: holes with perches on four sides, thatched cap, white doves."""
    f = c.frame(x, y, z); q = 'white_terracotta'; p = _st(wood)
    f.fill(0, 0, 0, 0, 1, 0, f'{wood}_fence'); f.set(0, 2, 0, q); _px(f, (4.6, 0, 4.6, 11.4, 32, 11.4, p), (3, 0, 3, 13, 3, 13, 'cobblestone'), (-3, 29, 6.4, 19, 32, 9.6, p), (6.4, 29, -3, 9.6, 32, 19, p), vr=.8)
    _px(f, (-5, 32, -5, 21, 34, 21, p), (-3, 34, -3, 19, 58, 19, q), (-4, 45, -4, 20, 46.4, 20, p), (-7, 58, -7, 23, 60, 23, 'hay_block'), (-4, 60, -4, 20, 64, 20, 'hay_block'), (0, 64, 0, 16, 68, 16, 'hay_block'), (5, 68, 5, 11, 72, 11, 'hay_block'), vr=.8)
    for k in range(4):
        g = f.frame(0, 0, 0, k)
        for u in (1.6, 10.4):
            for v in (36, 48): _px(g, (u, v, 19, u + 4, v + 6, 19.3, 'black_concrete'), (u - .4, v - 1.2, 19, u + 4.4, v, 22, p), vr=.7)
    for k in range(doves):
        u, v, h, a = ((1.55, .9, 2.98, 40), (-.5, .3, 2.98, 100), (.3, 1.35, 3.76, 10), (.8, -.35, 3.76, 200), (.5, .5, 4.5, 60))[k % 5]; dove(f, u, h, v, a)


def dove(c, x, y, z, yaw=0):
    """White dove, free point (x, y, z) = its feet."""
    a = math.radians(yaw); fx, fz = -math.sin(a), math.cos(a); w = 'white_concrete'
    _d(c, x, y + .04, z, w, (.12, .13, .24), yaw); _d(c, x + fx * .11, y + .13, z + fz * .11, w, (.09, .12, .09), yaw); _d(c, x + fx * .17, y + .18, z + fz * .17, 'orange_concrete', (.025, .025, .05), yaw); _d(c, x - fx * .17, y + .08, z - fz * .17, w, (.09, .03, .14), yaw); _d(c, x, y, z, 'orange_terracotta', (.06, .05, .03), yaw)


# ------------------------------------------------------------------ plants
def plant(c, x, y, z, kind='fern', s=1.9):
    """Big house plant in a clay pot (a potted plant drawn s times its size), 1x1, free piece. kind: fern, azalea_bush, flowering_azalea_bush, bamboo, oxeye_daisy, red_tulip, crimson_roots,
    jungle_sapling, cactus, lily_of_the_valley ... (any potted_*); 'palm' = an areca palm in a round clay pot, 2 high."""
    f = c.frame(x, y, z)
    if kind == 'palm':
        _oct(f, 5.6, 0, 8, 'terracotta'); _oct(f, 6.2, 7, 9, 'terracotta'); _d(f, .5, .5, .5, 'coarse_dirt', (.6, .08, .6))
        for k in range(3): _d(f, .5 + .08 * math.cos(k * 2.1), .5, .5 + .08 * math.sin(k * 2.1), _st('jungle'), (.05, .7 + .12 * k, .05))
        for k in range(4): _d(f, .5, 1.02 + .1 * (k % 2), .5, 'large_fern[half=upper]' if k % 2 else 'fern', (1.25, 1.1, 1.25), 22 * k + 10)
        return
    _d(f, .5, 0, .5, f'potted_{kind}', s, 0, vr=.6)


# ------------------------------------------------------------------ rooms
def _r(x, z, k):
    for _ in range(k): x, z = -z, x
    return x, z


class _Room:
    """Floor plan of a room while it is being filled: used cells, cells to keep free, doors, windows."""
    def __init__(s, c, x0, z0, x1, z1, y, h, rng, doors, windows):
        s.c, s.x0, s.z0, s.x1, s.z1, s.y, s.h, s.rng = c, x0, z0, x1, z1, y, h, rng
        s.W, s.D = x1 - x0 + 1, z1 - z0 + 1; s.used, s.keep, s.tall, s.soft, s.hung = set(), set(), set(), set(), set(); s.doors = []; s.win = set(windows)
        for dx, dz in doors:
            ix, iz = min(max(dx, x0), x1), min(max(dz, z0), z1); s.keep.add((ix, iz)); s.doors.append((ix, iz)); s.win.add((dx, dz))
            sx, sz = (ix > dx) - (ix < dx), (iz > dz) - (iz < dz)
            if s.W * s.D > 16: s.keep.add((min(max(ix + sx, x0), x1), min(max(iz + sz, z0), z1)))
        s.far = lambda x, z: min([abs(x - a) + abs(z - b) for a, b in s.doors] or [9])

    def ok(s, cells, soft=True):
        return all(s.x0 <= x <= s.x1 and s.z0 <= z <= s.z1 and (x, z) not in s.used and (x, z) not in s.keep and not (soft and (x, z) in s.soft) for x, z in cells)

    def open(s, more=()):
        """Can one still walk from the first door to the others and to nearly all free cells?"""
        block = s.used | set(more); free = {(x, z) for x in range(s.x0, s.x1 + 1) for z in range(s.z0, s.z1 + 1)} - block
        start = s.doors[0] if s.doors else next(iter(free), None)
        if start not in free: return False
        seen, todo = {start}, [start]
        while todo:
            x, z = todo.pop()
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q in free and q not in seen: seen.add(q); todo.append(q)
        return all(d in seen for d in s.doors) and len(seen) >= .85 * len(free)

    def wall(s, xs, depth, fn, tall=False, like='any', front=1, face=None, chance=1.):
        """Put a wall piece somewhere sensible. xs: its cells along x (local), depth: rows it fills, front: free rows wanted before it.
        like: 'corner', 'middle', 'far' (from the doors), 'near', 'any'. fn(frame) draws it. Returns the place (x, z, k) or None."""
        if s.rng.random() > chance: return None
        best = None
        for k in range(4):
            if face and _T[face] != k: continue
            nx, nz = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}[k]                    # towards the wall behind
            for i in range(s.W if k % 2 == 0 else s.D):
                px, pz = {0: (s.x0 + i, s.z0), 1: (s.x1, s.z0 + i), 2: (s.x0 + i, s.z1), 3: (s.x0, s.z0 + i)}[k]
                at = lambda lx, lz: tuple(a + b for a, b in zip((px, pz), _r(lx, lz, k)))
                cells = [at(a, b) for a in xs for b in range(depth)]; fr = [at(a, b) for a in xs for b in range(depth, depth + front)]
                if not s.ok(cells) or not all(s.x0 <= x <= s.x1 and s.z0 <= z <= s.z1 and (x, z) not in s.used for x, z in fr): continue
                back = [at(a, 0) for a in xs]
                if tall and any((x + nx, z + nz) in s.win or (x, z) in s.win for x, z in back): continue
                if not s.open(cells): continue
                L = s.W if k % 2 == 0 else s.D; ends = [at(min(xs), 0), at(max(xs), 0)]; t = [q[0] - s.x0 if k % 2 == 0 else q[1] - s.z0 for q in ends]
                side = min(min(t), L - 1 - max(t)); mid = abs((t[0] + t[1]) / 2 - (L - 1) / 2); far = min(s.far(*q) for q in cells)
                score = {'corner': -2.2 * side + .3 * far, 'middle': -1.6 * mid + .25 * far + .35 * L, 'far': 1.2 * far - .3 * side, 'near': -1.2 * far, 'any': .3 * far - .5 * side}[like] + s.rng.random() * .8
                if any((x + nx, z + nz) in s.win for x, z in back): score -= 1.5
                if best is None or score > best[0]: best = (score, px, pz, k, cells, fr)
        if best is None: return None
        _, px, pz, k, cells, fr = best; s.used |= set(cells); s.soft |= set(fr) if front else set()
        if tall: s.tall |= set(cells)
        fn(s.c.frame(px, s.y, pz, k)); return px, pz, k

    def centre(s, w, d, fn, gap=1, turn=None):
        """Put a free piece w x d (cells 0..w-1, 0..d-1 of the frame fn gets) as near the middle as it goes, long side along the room; gap = free ring wanted."""
        best = None
        for k in ((0, 1) if turn is None else (turn,)):
            a, b = (w, d) if k == 0 else (d, w)
            for x in range(s.x0, s.x1 - a + 2):
                for z in range(s.z0, s.z1 - b + 2):
                    cells = [(x + i, z + j) for i in range(a) for j in range(b)]
                    ring = [(x + i, z + j) for i in range(-gap, a + gap) for j in range(-gap, b + gap) if not (0 <= i < a and 0 <= j < b)]
                    if not s.ok(cells, False) or any((p in s.used) for p in ring) or not s.open(cells): continue
                    sc = -abs(x + a / 2 - (s.x0 + s.x1 + 1) / 2) - abs(z + b / 2 - (s.z0 + s.z1 + 1) / 2) + (2.5 if (a > b) == (s.W > s.D) and a != b else 0)
                    if best is None or sc > best[0]: best = (sc, x, z, k, cells, a, b)
        if best is None: return None
        _, x, z, k, cells, a, b = best; s.used |= set(cells)
        fn(s.c.frame(x, s.y, z) if k == 0 else s.c.frame(x + a - 1, s.y, z, 1)); return x, z, a, b

    def floor(s, fn, chance=1.):
        """Put a 1x1 thing in a corner or along a wall where it is not in the way."""
        if s.rng.random() > chance: return None
        best = None
        for x in range(s.x0, s.x1 + 1):
            for z in range(s.z0, s.z1 + 1):
                e = (x in (s.x0, s.x1)) + (z in (s.z0, s.z1))
                if e and s.ok([(x, z)], e < 2) and s.open([(x, z)]):
                    sc = 2 * e + .1 * s.far(x, z) + s.rng.random()
                    if best is None or sc > best[0]: best = (sc, x, z)
        if best is None: return None
        _, x, z = best; s.used.add((x, z)); ks = [k for k, on in ((0, z == s.z0), (1, x == s.x1), (2, z == s.z1), (3, x == s.x0)) if on]
        fn(s.c.frame(x, s.y, z, ks[int(s.rng.integers(len(ks)))])); return x, z                                   # its front looks into the room

    def hang(s, xs, fn, up=1, near_mid=True, tall=1):
        """Hang something on a free stretch of wall (cells xs along it), `up` cells above the floor layer: not over tall pieces, windows, doors or other pictures. tall: rows it covers."""
        best = None
        for k in range(4):
            nx, nz = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}[k]; L = s.W if k % 2 == 0 else s.D
            for i in range(L):
                px, pz = {0: (s.x0 + i, s.z0), 1: (s.x1, s.z0 + i), 2: (s.x0 + i, s.z1), 3: (s.x0, s.z0 + i)}[k]
                cells = [tuple(a + b for a, b in zip((px, pz), _r(lx, 0, k))) for lx in xs]
                if any(not (s.x0 <= x <= s.x1 and s.z0 <= z <= s.z1) or (x, z) in s.tall or (x + nx, z + nz) in s.win or (x, z, k) in s.hung for x, z in cells): continue
                if up + tall > s.h: continue
                sc = -2.5 * sum((q, r_, k) in s.hung for q, r_ in [(x + a, z + b) for x, z in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (3, 0), (-3, 0), (0, 3), (0, -3))]) - .8 * sum(h[2] == k for h in s.hung) - .5 * abs(i + (min(xs) + max(xs)) / 2 * (1 if k in (0, 1) else -1) - (L - 1) / 2) * near_mid + .1 * L + s.rng.random()
                if best is None or sc > best[0]: best = (sc, px, pz, k, cells)
        if best is None: return None
        _, px, pz, k, cells = best; s.hung |= {(x, z, k) for x, z in cells}; fn(s.c.frame(px, s.y + up, pz, k)); return px, pz, k

    def ceiling(s, fn, at=None):
        """Something under the ceiling over the middle of the room (or over `at`)."""
        x, z = at or ((s.x0 + s.x1) // 2, (s.z0 + s.z1) // 2); fn(s.c.frame(x, s.y + s.h - 1, z))


def room(c, x0, z0, x1, z1, y, kind, rng=None, doors=(), windows=(), h=4, face=None, fill=7):
    """Furnish the rectangle of FREE floor cells x0..x1, z0..z1 (walls not included). y = first air layer above the floor, h = clear height to the ceiling.
    doors: door cells (x, z), in the wall ring or inside: the cells before them stay free and all doors stay connected.  windows: cells (x, z) of the wall ring where no tall piece may stand.
    fill: level of invisible fill lights under the ceiling, one per 4 blocks (0 = none, for rooms that should stay dark).
    face: way the main wall looks for shops, chapel, bar, classroom (default: chosen away from the doors).
    kinds: hut, bedroom_poor, bedroom_rich, bedroom_child, parlour, dining, kitchen_poor, kitchen_rich, workshop, study, store, shop_general, shop_cloth, bar, office, classroom, chapel,
    bungalow_living, bungalow_bedroom, bathroom; also pharmacy, bookshop, goldsmith, alchemy, sewing, hospital, barber, dream (iron bed, wicker chair, a small Virgin, a lamp, nothing else).
    Returns the plan object (its .used set tells which cells are taken) so that a builder can add people or props in free cells."""
    s = _Room(c, x0, z0, x1, z1, y, h, rng or c.w.rng, doors, windows)
    if face is None and s.doors:
        d = doors[0]; face = 'south' if d[1] > z1 else 'north' if d[1] < z0 else 'west' if d[0] < x0 else 'east' if d[0] > x1 else 'south'       # main wall opposite the first door, looking at it
    s.main = face or 'south'; _KINDS[kind](s); yy = y + min(h - 1, 4)
    for i in range(x0 + min(1, s.W - 1), x1 + 1, 4):
        for k in range(z0 + min(1, s.D - 1), z1 + 1, 4):
            if fill and c.name(i, yy, k) == 'air': lamp(c, i, yy, k, fill)
    return s


def _pick(s, *a): return a[int(s.rng.integers(len(a)))]
def _span(n): return tuple(_w(n))


def _lamps(s, kind, n=2, up=1):
    for _ in range(n): s.hang((0,), lambda f: wall_lamp(f, 0, 0, 0, 'south', kind), up, False)


_PIC = {'sunset': (2, 1), 'baroque': (2, 2), 'cotan': (3, 3), 'tides': (3, 3), 'finding': (4, 2), 'prairie_ride': (1, 2), 'flat_earth_orange': (2, 1), 'butterflies_case': (2, 1), 'cotes_raffle': (2, 1), 'carnival_queen': (2, 2), 'founders_portrait': (2, 2), 'peso_wall': (2, 2),
        'parchment_sanskrit': (2, 2), 'map_of_macondo': (3, 2), **{q: (1, 2) for q in ('colonel_portrait', 'remedios_daguerreotype', 'saint_a', 'saint_b', 'company_poster', 'anatomy_chart', 'cinema_poster_a', 'cinema_poster_b', 'ice_factory_poster')}}
_CALM = ('plant', 'sunset', 'baroque', 'prairie_ride')
_VANILLA = {'plant', 'sunset', 'baroque', 'prairie_ride', 'cotan', 'tides', 'finding', 'alban'}


def _paint(s, n=2, names=_CALM, up=1):
    """Up to n pictures from `names` (own ones without namespace, calm old-looking vanilla ones from _VANILLA) on free walls."""
    for m in s.rng.permutation(len(names))[:n]:
        q = names[int(m)]; w, h = _PIC.get(q, (1, 1)); v = ('minecraft:' if q in _VANILLA else 'macondo:') + q
        s.hang(_span(w), lambda f: f.painting(0, (h - 1) // 2, 0, 'south', v), up, tall=h)


def _curt(s, color, sheer=True):
    """Curtains before each run of window cells."""
    done = set()
    for x, z in sorted(s.win):
        if (x, z) in done: continue
        k = 0 if z < s.z0 else 2 if z > s.z1 else 1 if x > s.x1 else 3; run = [(x, z)]
        while True:
            a, b = run[-1]; n = (a + 1, b) if k % 2 == 0 else (a, b + 1)
            if n not in s.win: break
            run.append(n)
        done |= set(run); ins = [(min(max(a, s.x0), s.x1), min(max(b, s.z0), s.z1)) for a, b in run]
        if any(q in s.doors for q in ins): continue
        m = ins[(len(ins) - 1) // 2 if k in (0, 1) else len(ins) // 2]; f = s.c.frame(m[0], s.y, m[1], k)
        low = any(q in s.used for q in ins); curtains(f, 0, 1 if low else 0, 0, 'south', len(run), min(3, s.h) - low, color, .35 if len(run) > 1 else .1, sheer)


def _rug(s, pattern, w=None, d=None, kind=None, at=None):
    w, d = min(w or s.W - 2, s.W - 1), min(d or s.D - 2, s.D - 1)
    if min(w, d) < 2: return
    x, z = at or ((s.x0 + s.x1 + 1 - w) // 2, (s.z0 + s.z1 + 1 - d) // 2); rug(s.c, x, z, x + w - 1, z + d - 1, s.y, pattern, kind)


def _hut(s):
    s.wall((0, 1), 1, lambda f: hearth(f, 0, 0, 0), True, 'corner'); s.wall((0,), 1, lambda f: water_jars(f, 0, 0, 0), True, 'any')
    _rug(s, 'wayuu', 3, 2, 'stripes')
    s.wall((0,), 2, lambda f: _pick(s, cot, cot, lambda *a: bed_simple(*a, 'south', 'white', _pick(s, 'brown', 'red', 'green')))(f, 0, 0, 0), False, 'corner'); 
    if s.W * s.D > 30: s.wall((-1, 0, 1, 2), 1, lambda f: hammock(f.frame(0, 0, 0), .5, 0, 0, 'south', _pick(s, 'red', 'white'), 3.4, True), False, 'any', 1, None, .7)
    if s.W * s.D > 24: s.wall((0,), 2, lambda f: straw_mat(f, 0, 0, 0, 'south', _pick(s, 'red', 'yellow', 'blue')), False, 'far', 0)
    def tab(f): table(f, 0, 0, 0, 'south', 2, 1, 'spruce', 'trestle'); prop(f, .55, 1.05, .5, 'oil_lamp', .5, vr=.4); lamp(f, 0, 1, 0, 12); _d(f, 1.3, 1.05, .5, 'flower_pot', .5); _i(f, 1.65, 1.05, .6, 'bread', .4, 30, True); chair(f, 0, 0, 1, 'north', 'hide', 'spruce', None, 12); chair(f, 1, 0, 1, 'north', 'hide', 'spruce', None, -20)
    s.wall((0, 1), 2, tab, False, 'middle', 0) or s.wall((0, 1), 1, lambda f: table(f, 0, 0, 0, 'south', 2, 1, 'spruce', 'trestle'), False, 'any', 0)
    s.wall((0,), 1, lambda f: trunk(f, 0, 0, 0), False, 'corner', 1, None, .8); s.floor(lambda f: sack(f, .5, 0, .5, 'maize', 1, 15)); s.floor(lambda f: f.set(0, 0, 0, 'decorated_pot'), .7); s.floor(lambda f: plant(f, 0, 0, 0, 'fern', 1.7), .5)
    s.hang((0,), lambda f: clock(f, 0, 0, 0, kind='cuckoo'), 1); s.hang((0,), lambda f: crucifix(f, 0, 0, 0, 'south', .6), 1); s.hang((0,), lambda f: _i(f, .5, .45, .07, 'iron_sword', .8), 1); s.hang((0, 1), lambda f: shelf_row(f, 0, 0, 0, 'south', 2, 1, 'spruce', ('decorated_pot', 'bowl', 'bread', 'flower_pot', 'honey_bottle')), 1)
    s.ceiling(lambda f: birdcage(f, 0, 0, 0, drop=max(0, s.h - 3), bird=int(s.rng.integers(5))), at=(s.x0 + 1, s.z1 - 1) if s.W > 3 else None)


def _bedroom_poor(s):
    s.wall((0,), 2, lambda f: bed_simple(f, 0, 0, 0, 'south', 'white', _pick(s, 'brown', 'red', 'green', 'light_blue')), False, 'corner')
    s.wall((0,), 1, lambda f: side_table(f, 0, 0, 0, 'south', 'spruce', 'crate', 'oil_lamp'), False, 'any', 1); 
    if s.W * s.D > 14: s.wall((0,), 2, lambda f: cot(f, 0, 0, 0), False, 'corner', 1, None, .5)
    s.wall((0,), 1, lambda f: trunk(f, 0, 0, 0), False, 'any'); s.wall((0,), 1, lambda f: washbasin(f, 0, 0, 0, 'south', 'spruce'), True, 'any'); s.floor(lambda f: chair(f, 0, 0, 0, _pick(s, 'south', 'east', 'west'), 'hide', 'spruce'))
    _rug(s, 'straw', 2, 3); s.hang((0,), lambda f: crucifix(f, 0, 0, 0, 'south', .7), 1); _paint(s, 1, ('plant', 'plant', 'ursula_portrait')); s.hang((0,), lambda f: wall_lamp(f, 0, 0, 0, 'south', 'oil'), 1); s.floor(lambda f: plant(f, 0, 0, 0, 'fern', 1.6), .4)


def _bedroom_rich(s):
    big = s.W * s.D >= 24; _rug(s, _pick(s, 'persian', 'green', 'blue'), min(5, s.W - 2), min(6, s.D - 2)); col = _pick(s, 'red', 'green', 'blue', 'white')
    b = _pick(s, bed_canopy, bed_canopy, bed_brass, bed_net)
    if s.h < 3: b = bed_brass
    def bed(f):
        side_table(f, -1, 0, 0, 'south', 'dark_oak', 'drawer', 'oil_lamp'); side_table(f, 2, 0, 0, 'south', 'dark_oak', 'drawer', 'candlestick')
        b(f, 0, 0, 0, 'south', **({'blanket': col} if b is not bed_net else {})); s_ = f.frame(0, 0, 0); 
    if not s.wall((-1, 0, 1, 2), 2, bed, True, 'middle'): s.wall((0, 1), 2, lambda f: b(f, 0, 0, 0), True, 'any')
    s.wall((0, 1), 1, lambda f: wardrobe(f, 0, 0, 0), True, 'any') if s.h >= 3 else None
    s.wall((0, 1), 1, lambda f: chest_of_drawers(f, 0, 0, 0, 'south', 'dark_oak', 2, True), True, 'middle'); s.wall((0,), 1, lambda f: washbasin(f, 0, 0, 0), True, 'corner')
    if big: s.wall((0,), 1, lambda f: chair(f, 0, 0, 0, 'south', 'arm', 'dark_oak', col), False, 'corner'); s.wall((0,), 1, lambda f: trunk(f, 0, 0, 0), False, 'any'); s.floor(lambda f: plant(f, 0, 0, 0, _pick(s, 'palm', 'fern', 'azalea_bush')))
    s.floor(lambda f: chair(f, 0, 0, 0, _pick(s, 'south', 'north'), 'velvet', 'dark_oak', col, 15), .7); _curt(s, col); _paint(s, 2, ('ursula_portrait', 'lottery_divine_providence', 'remedios_daguerreotype', 'sunset', 'prairie_ride')); s.hang((0,), lambda f: crucifix(f, 0, 0, 0, 'south', .8), 1)
    _lamps(s, 'sconce', 2) 
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'brass', s.h - 3, 6))


def _bedroom_child(s):
    _rug(s, 'rose', min(4, s.W - 1), min(4, s.D - 1)); s.wall((0,), 2, lambda f: bed_child(f, 0, 0, 0, 'south', 'light_blue'), False, 'corner'); 
    if s.W * s.D > 15: s.wall((0,), 2, lambda f: _pick(s, crib, lambda *a: bed_child(*a, 'south', 'pink'))(f, 0, 0, 0), False, 'corner')
    s.wall((0, 1), 1, lambda f: (chest_of_drawers(f, 0, 0, 0, 'south', 'pale_oak', 2, False, False), prop(f, .3, 1.07, .5, 'toy_bear_clock', .5, vr=.4), prop(f, 1, 1.07, .5, 'music_box', .35, vr=.4), prop(f, 1.6, 1.07, .5, 'toy_ballerina', .45, vr=.4)), False, 'middle')
    s.wall((0, 1), 1, lambda f: bookcase(f, 0, 0, 0, 'south', 2, 2, 'pale_oak', .8), True, 'any'); s.wall((0,), 1, lambda f: trunk(f, 0, 0, 0), False, 'any')
    def play(f): table_round(f, 0, 0, 0, 'pale_oak', None, 14, 9); prop(f, .5, .57, .5, 'candy_animals_tray', .5, vr=.4)
    s.centre(1, 1, play, 1); r = s.rng
    for t, z_ in (('toy_monkey_drum', .4), ('aeroplane_toy', .55), ('toy_ballerina', .4)):
        x, z = float(r.uniform(s.x0 + 1, s.x1)), float(r.uniform(s.z0 + 1, s.z1))
        if (math.floor(x), math.floor(z)) not in s.used: prop(s.c, x, s.y + .1, z, t, z_, float(r.uniform(0, 360)), vr=.4)
    _curt(s, 'light_blue'); s.ceiling(lambda f: birdcage(f, 0, 0, 0, drop=max(0, s.h - 3), bird=3), (s.x1 - 1 if s.W > 3 else s.x1, s.z0 + 1 if s.D > 3 else s.z0)); _paint(s, 2, ('plant', 'butterflies_case', 'plant', 'lottery_divine_providence')); _lamps(s, 'oil', 1)


def _parlour(s):
    col = _pick(s, 'green', 'red', 'blue'); w = min(5, s.W - 2); d = min(5, s.D - 2); L = s.W >= s.D
    if s.wall((0, 1), 2, lambda f: _pick(s, pianola, pianola, piano)(f, 0, 0, 0), True, 'middle', 0) is None: s.wall((0, 1), 1, lambda f: clavichord(f, 0, 0, 0), True, 'any')
    def group(f):                                                                      # 5 x 4: rug, low table, sofa and chairs round it
        rug(f, 0, 0, 4, 3, 0, 'persian' if col != 'blue' else 'blue'); sofa(f, 2, 0, 0, 'south', 3, col); table_round(f, 2, 0, 2, 'dark_oak', None, 16, 9)
        prop(f, 2.5, .58, 2.5, 'coffee_pot', .36, 30, vr=.4); prop(f, 2.75, .58, 2.75, 'coffee_cup', .16, 0, vr=.3); prop(f, 2.2, .58, 2.7, 'coffee_cup', .16, 90, vr=.3)
        chair(f, 0, 0, 2, 'east', 'arm', 'dark_oak', col); chair(f, 4, 0, 2, 'west', 'wicker')
    if not s.centre(5, 4, group, 1): s.wall((-1, 0, 1), 1, lambda f: sofa(f, 0, 0, 0, 'south', 3, col), False, 'any'); s.centre(1, 1, lambda f: (table_round(f, 0, 0, 0), oil_lamp(f, .5, .95, .5)), 1); _rug(s, 'persian', 3, 3)
    s.wall((-1, 0, 1), 1, lambda f: sideboard(f, 0, 0, 0, china=s.h > 3), True, 'any'); s.wall((0,), 1, lambda f: clock(f, 0, 0, 0), True, 'any')
    if s.W * s.D > 30: s.wall((0, 1), 1, lambda f: chest_of_drawers(f, 0, 0, 0, 'south', 'dark_oak', 2, True), True, 'any'); s.wall((0,), 1, lambda f: chair(f, 0, 0, 0, 'south', 'velvet', 'dark_oak', col), False, 'any'); s.wall((0,), 1, lambda f: chair(f, 0, 0, 0, 'south', 'velvet', 'dark_oak', col), False, 'any'); s.floor(lambda f: _pick(s, lambda f: birdcage(f, 0, 0, 0, 'standing', bird=2), lambda f: prop(f, .5, 0, .5, 'macaw_perch', 1.6))(f))
    s.floor(lambda f: plant(f, 0, 0, 0, 'palm')); s.floor(lambda f: plant(f, 0, 0, 0, 'fern', 2)); s.floor(lambda f: side_table(f, 0, 0, 0, 'south', 'dark_oak', 'drawer', 'gramophone'), .5); _curt(s, col)
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'crystal', s.h - 3))
    s.hang((0, 1), lambda f: f.painting(0, 0, 0, 'south', 'macondo:founders_portrait'), 1, tall=2); _paint(s, 3, ('ursula_portrait', 'colonel_portrait', 'remedios_daguerreotype', 'sunset', 'baroque')); _lamps(s, 'sconce', 2)


def _dining(s):
    L = max(s.W, s.D); w = min(7, L - 6); w = max(1, w); seats = 2 * w + 2; short = min(s.W, s.D); d = 2 if short >= 6 else 1
    cloth = _pick(s, 'white', 'white', 'yellow'); fine = s.W * s.D >= 24
    def tab(f):
        o = (w - 1) // 2 + 1
        dining_table(f, o, 0, 1, 'south', seats, 'dark_oak', cloth, 'cane' if fine else 'ladder', True, d)
    at = s.centre(w + 2, d + 2, tab, 0) or s.centre(w, 1, lambda f: table(f, (w - 1) // 2, 0, 0, 'south', w, 1, 'dark_oak'), 0)
    s.wall((-1, 0, 1), 1, lambda f: sideboard(f, 0, 0, 0, china=s.h > 3), True, 'middle', 0); s.wall((0,), 1, lambda f: clock(f, 0, 0, 0), True, 'any', 0); s.wall((0,), 1, lambda f: side_table(f, 0, 0, 0, 'south', 'dark_oak', 'drawer', 'mango_basket'), False, 'corner', 0)
    if s.W * s.D > 45: s.wall((-1, 0, 1), 1, lambda f: sideboard(f, 0, 0, 0, china=False), False, 'middle', 0); s.wall((0,), 1, lambda f: water_jars(f, 0, 0, 0, 'south', 'dark_oak'), True, 'corner', 0)
    s.floor(lambda f: plant(f, 0, 0, 0, 'palm')); s.floor(lambda f: plant(f, 0, 0, 0, 'fern', 2)); _curt(s, _pick(s, 'red', 'green'))
    if s.h > 3 and at:
        n = 2 if w > 5 else 1
        for k in range(n):
            x, z, a, b = at; t = (k + .5) / n; s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'brass', s.h - 3), (int(x + a * (t if a > b else .5)), int(z + b * (t if b > a else .5))))
    s.hang((0, 1), lambda f: f.painting(0, 0, 0, 'south', 'macondo:founders_portrait'), 1, tall=2); _paint(s, 3, ('sunset', 'baroque', 'plant', 'ursula_portrait', 'colonel_portrait')); _lamps(s, 'sconce', 3)


def _strings(s, n=2):
    """Things that dry under a kitchen ceiling."""
    for _ in range(n):
        x, z = int(s.rng.integers(s.x0, s.x1 + 1)), int(s.rng.integers(s.z0, s.z1 + 1))
        if (x, z) not in s.tall and (x, z) not in s.doors: t = _pick(s, 'banana_stem', 'fish_string', 'banana_stem'); prop(s.c, x + .5, s.y + s.h, z + .5, t, 1.1, float(s.rng.uniform(0, 360)), hang=True, vr=.5)


def _kitchen_poor(s):
    s.wall((0, 1), 1, lambda f: hearth(f, 0, 0, 0), True, 'corner'); s.wall((0,), 1, lambda f: water_jars(f, 0, 0, 0), True, 'any'); s.wall((0, 1), 1, lambda f: pantry(f, 0, 0, 0, 'south', 2), True, 'any')
    s.centre(2, 1, lambda f: kitchen_table(f, 0, 0, 0, 'south', 2, 1), 1) or s.wall((0, 1), 1, lambda f: kitchen_table(f, 0, 0, 0, 'south', 2, 1), False, 'any')
    s.wall((0, 1), 1, lambda f: sacks(f, 0, 0, 0, 'south', 2), False, 'any', 0); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'stool', 'spruce')); s.floor(lambda f: f.set(0, 0, 0, 'decorated_pot'), .8); s.floor(lambda f: f.barrel(0, 0, 0), .6)
    s.hang((0, 1), lambda f: shelf_row(f, 0, 0, 0, 'south', 2, 1, 'spruce', ('decorated_pot', 'bowl', 'flower_pot', 'honey_bottle')), 1); s.hang((0,), lambda f: wall_lamp(f, 0, 0, 0, 'south', 'oil'), 1); _strings(s, 2)
    s.hang((0,), lambda f: [pan(f, .25 + .25 * k, .5 - .1 * (k % 2), .06, .26, ('waxed_copper_block', 'polished_blackstone', 'waxed_copper_block')[k]) for k in range(3)], 1)


def _kitchen_rich(s):
    n = 7 if max(s.W, s.D) >= 9 else 5
    if s.h >= 4: s.wall(_span(n), 1, lambda f: (stove(f, 0, 0, 0, 'south', n), [f.fill(0, k, 0, 0, k, 0, 'calcite') for k in range(4, s.h)]), True, 'middle') or s.wall(_span(5), 1, lambda f: stove(f, 0, 0, 0), True, 'any')
    else: s.wall((0, 1), 1, lambda f: hearth(f, 0, 0, 0, 'south', False), True, 'middle')
    L = max(s.W, s.D); w = min(4, L - 5) if L > 6 else 2; d = 2 if min(s.W, s.D) >= 6 else 1; s.centre(w, d, lambda f: kitchen_table(f, (w - 1) // 2, 0, 0, 'south', w, d, 'oak'), 1)
    s.wall((-1, 0, 1), 1, lambda f: pantry(f, 0, 0, 0, 'south', 3, 'dark_oak'), True, 'any') or s.wall((0, 1), 1, lambda f: pantry(f, 0, 0, 0, 'south', 2, 'dark_oak'), True, 'any'); s.wall((0,), 1, lambda f: water_jars(f, 0, 0, 0, 'south', 'dark_oak'), True, 'any'); s.wall((-1, 0, 1), 1, lambda f: sideboard(f, 0, 0, 0), True, 'any')
    s.wall((-1, 0, 1), 1, lambda f: sacks(f, 0, 0, 0), False, 'corner', 0); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'stool')); s.floor(lambda f: f.barrel(0, 0, 0)); s.floor(lambda f: f.set(0, 0, 0, 'decorated_pot')); s.floor(lambda f: crates(f, 0, 0, 0, 1, 1, 1, 'mango'))
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'wheel', s.h - 3))
    s.hang((0, 1), lambda f: shelf_row(f, 0, 0, 0, 'south', 2, 1, 'dark_oak', ('decorated_pot', 'bowl', 'flower_pot', 'honey_bottle')), 1); _lamps(s, 'lantern', 2); _strings(s, 3)


def _workshop(s):
    n = 3 if max(s.W, s.D) > 4 else 2; s.wall(_span(n), 1, lambda f: workbench(f, 0, 0, 0, 'south', n), True, 'middle'); 
    if s.W * s.D > 30 and s.h > 3: s.wall((-1, 0, 1), 3, lambda f: forge(f, 0, 0, 0), True, 'corner')
    s.wall((0, 1), 1, lambda f: barrels(f, 0, 0, 0, 'south', 2, 1), False, 'any', 0); s.wall((0, 1), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', 2, 3, 'spruce', 'general'), True, 'any', chance=.8)
    s.wall((0, 1), 1, lambda f: [_d(f, .2 + .28 * k, 0, .3 + .06 * (k % 2), 'spruce_planks' if k % 2 else 'oak_planks', (.24, 2.1 + .12 * (k % 3), .06), 3 * k - 6) for k in range(6)], False, 'any', 0)      # boards against the wall
    s.centre(2, 1, lambda f: (table(f, 0, 0, 0, 'south', 2, 1, 'spruce', 'trestle'), chair(f.frame(0, 1.05, 0), 0, 0, 0, 'south', 'ladder', 'oak', None, 25), _i(f, 1.5, 1.05, .5, 'iron_axe', .5, 30, True)), 1); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'stool', 'spruce')); s.floor(lambda f: f.set(0, 0, 0, 'grindstone[face=floor,facing=south]')); s.wall((0, 1), 1, lambda f: field_tools(f, 0, 0, 0), False, 'any', 0)
    s.hang((0, 1), lambda f: tool_rack(f, 0, 0, 0), 1); _lamps(s, 'lantern', 2)
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'wheel', s.h - 3, 4))


def _study(s):
    hh = min(3, s.h - 1); _rug(s, _pick(s, 'green', 'brown', 'persian'), min(5, s.W - 2), min(5, s.D - 2)); n = 5 if max(s.W, s.D) >= 7 else 3
    s.wall(_span(n), 1, lambda f: bookcase(f, 0, 0, 0, 'south', n, hh), True, 'middle'); s.wall((-1, 0, 1), 2, lambda f: (desk(f, 0, 0, 0, items=('oil_lamp', 'book_stack')), chair(f, 0, 0, 1, 'north', 'velvet', 'dark_oak', 'green', 14)), False, 'middle', 0)
    s.wall((0, 1), 1, lambda f: bookcase(f, 0, 0, 0, 'south', 2, hh), True, 'any'); s.wall((0,), 1, lambda f: chair(f, 0, 0, 0, 'south', 'arm', 'dark_oak', 'green'), False, 'corner'); s.floor(lambda f: (table_round(f, 0, 0, 0), globe(f, .5, .94, .5, .55)))
    s.wall((0,), 1, lambda f: (side_table(f, 0, 0, 0), prop(f, .5, .95, .5, _pick(s, 'astrolabe', 'telescope', 'sextant'), .55, vr=.4)), False, 'any'); s.floor(lambda f: book_piles(f, 0, 0, 0, 1, 1, .9)); s.floor(lambda f: plant(f, 0, 0, 0, 'fern'), .5); _curt(s, 'green', False)
    s.hang((-1, 0, 1), lambda f: map_wall(f, 0, 0, 0), 1, tall=2) if s.h > 3 else None; _paint(s, 2, ('flat_earth_orange', 'anatomy_chart', 'lottery_divine_providence', 'colonel_portrait')); _lamps(s, 'oil', 2)
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'brass', s.h - 3, 6))


def _store(s):
    s.wall((-1, 0, 1), 1, lambda f: barrels(f, 0, 0, 0), True, 'any'); s.wall((0, 1), 2, lambda f: crates(f, 0, 0, 0, 2, 2, 2), True, 'corner'); s.wall((-1, 0, 1), 1, lambda f: sacks(f, 0, 0, 0), False, 'any'); s.wall((0, 1), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', 2, 3, 'spruce', 'general'), True, 'any'); s.wall((0, 1), 1, lambda f: pantry(f, 0, 0, 0, 'south', 2), True, 'any')
    if s.W * s.D > 24: s.wall((0, 1), 1, lambda f: crates(f, 0, 0, 0, 2, 1, 2, 'mango'), True, 'any'); s.wall((-1, 0, 1), 1, lambda f: sacks(f, 0, 0, 0, 'south', 3, ('coal', 'beans', 'coffee')), False, 'any'); s.centre(2, 2, lambda f: (crates(f, 0, 0, 0, 2, 1, 1, 'orange'), [sack(f, .5 + k, 0, 1.5, 'coffee', 1, 20 * k) for k in (0, 1)]), 1)
    s.wall((0,), 1, lambda f: trunk(f, 0, 0, 0), False, 'any', 0); s.wall((0, 1), 1, lambda f: field_tools(f, 0, 0, 0), False, 'any', 0); s.floor(lambda f: luggage(f, 0, 0, 0, 'south', 1), .5); _lamps(s, 'lantern', 2); _strings(s, 2)


def _shop(s, kind, wood='dark_oak', sign=None, extra=None):
    """Shelves over the main wall, counter two cells before them, goods along the sides."""
    along = s.W if s.main in ('south', 'north') else s.D; dep = s.D if along == s.W and s.main in ('south', 'north') else s.W; n = min(along, 9); n -= (n % 2 == 0); hh = 3 if s.h < 5 else 4
    p = s.wall(_span(n), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', n, hh if s.h > 3 else 2, wood, kind, sign if s.h > 4 or kind == 'pharmacy' else None), True, 'middle', 0, s.main)
    if p and dep >= 5:
        px, pz, k = p; f = s.c.frame(px, s.y, pz, k); X = [i for i in range(-(n // 2), n // 2 + 1)][:-1]                                # a gap at one end lets the shopkeeper through
        cells = {tuple(a + b for a, b in zip((px, pz), _r(i, 3 if dep > 5 else 2, k))) for i in X}; X = [i for i in X if tuple(a + b for a, b in zip((px, pz), _r(i, 3 if dep > 5 else 2, k))) not in s.keep]; zz = 3 if dep > 5 else 2; m = len(X); o = X[(m - 1) // 2]
        gl = tuple(i for i in _w(m) if i % 3 == 0) if kind not in ('general', 'spices') else (); counter(f, o, 0, zz, 'south', m, wood, gl)
        s.used |= {tuple(a + b for a, b in zip((px, pz), _r(i, zz, k))) for i in X}; s.soft |= {tuple(a + b for a, b in zip((px, pz), _r(i, q, k))) for i in X for q in range(1, zz)} | {tuple(a + b for a, b in zip((px, pz), _r(i, zz + 1, k))) for i in X}
        scales(f, o + 1.2, 1.09, zz + .5, .9); cash_register(f, X[0] + .5, 1.09, zz + .5, 'north', .75)
        for q in X[2::2]: prop(f, q + .5, 1.09, zz + .5, _pick(s, 'book_stack', 'coffee_pot', 'candy_animals_tray', 'music_box', 'bread_basket') if kind != 'pharmacy' else 'magnifying_glass', .42, float(s.rng.uniform(-30, 30)), vr=.4)
    if extra: extra(s)


def _shop_general(s):
    def more(s):
        s.wall((-1, 0, 1), 1, lambda f: sacks(f, 0, 0, 0), False, 'any', 1); s.wall((0, 1), 1, lambda f: barrels(f, 0, 0, 0, 'south', 2, 2), True, 'any', 1); s.wall((0, 1), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', 2, 3, 'spruce', 'spices'), True, 'any'); s.floor(lambda f: crates(f, 0, 0, 0, 1, 1, 1, 'mango')); s.floor(lambda f: crates(f, 0, 0, 0, 1, 1, 1)); s.wall((0, 1), 1, lambda f: field_tools(f, 0, 0, 0), False, 'near', 0); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'hide'))
        _strings(s, 3); _lamps(s, 'lantern', 2); _paint(s, 1, ('company_poster', 'ice_factory_poster', 'lottery_divine_providence'))
        if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'wheel', s.h - 3))
    _shop(s, 'general', 'spruce', '杂货', more)


def _shop_cloth(s):
    def more(s):
        w = min(3, s.W - 2); s.wall((-1, 0, 1), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', 3, 3, 'dark_oak', 'cloth'), True, 'any'); s.wall((-1, 0, 1), 2, lambda f: sewing_corner(f, 0, 0, 0), True, 'corner', 0); s.wall((0, 1), 1, lambda f: (table(f, 0, 0, 0, 'south', 2, 1, 'dark_oak'), [_d(f, .35 + .42 * k, 1.05 + .0 * k, .5, f'{q}_wool', (.36, .16 + .1 * (k % 3), .8), 4 * k) for k, q in enumerate(('red', 'blue', 'white', 'yellow'))]), False, 'any')
        s.floor(lambda f: divider(f, 0, 0, 0, 'south', 2, 'light_blue_glazed_terracotta'), .4); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'velvet', 'dark_oak', 'green')); s.wall((0,), 1, lambda f: mirror_wall(f, 0, 0, 0, 'south', 1, 5, h=30), True, 'any'); _rug(s, 'persian', 3, 2, None, None); _lamps(s, 'sconce', 2)
        if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'brass', s.h - 3))
    _shop(s, 'cloth', 'dark_oak', '绸布庄', more)


def _pharmacy(s):
    def more(s):
        s.wall((0, 1), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', 2, 3, 'pale_oak', 'pharmacy'), True, 'any'); s.wall((-1, 0, 1), 1, lambda f: bench(f, 0, 0, 0, 'south', 3, 'waiting', 'oak'), False, 'middle'); s.floor(lambda f: plant(f, 0, 0, 0, 'palm')); s.floor(lambda f: plant(f, 0, 0, 0, 'fern')); _paint(s, 2, ('anatomy_chart', 'plant')); s.hang((0,), lambda f: clock(f, 0, 0, 0, kind='wall'), 1); _lamps(s, 'electric', 2)
        if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'electric', s.h - 3))
    _shop(s, 'pharmacy', 'pale_oak', '药房', more)


def _bookshop(s):
    hh = min(4, s.h - 1)
    for f_ in ('south', 'north', 'east', 'west'):
        L = s.W if f_ in ('south', 'north') else s.D
        for n in (7, 5, 3, 2):
            if n <= L and s.wall(_span(n), 1, lambda f: bookcase(f, 0, 0, 0, 'south', n, hh, 'dark_oak', .5), True, 'middle', 1, f_): break
    w = max(1, min(4, max(s.W, s.D) - 4)); s.centre(w, 1, lambda f: bookshop_table(f, (w - 1) // 2, 0, 0, 'south', w), 1); s.wall((-1, 0, 1), 2, lambda f: (desk(f, 0, 0, 0, wood='spruce', items=('oil_lamp', 'book_stack')), chair(f, 0, 0, 1, 'north', 'hide', 'spruce')), False, 'any', 0)
    for _ in range(4): s.floor(lambda f: book_piles(f, 0, 0, 0, 1, 1, float(s.rng.uniform(.6, 1.6))))
    s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'stool')); _lamps(s, 'oil', 2)
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'wheel', s.h - 3, 4))


def _bar(s):
    along = s.W if s.main in ('south', 'north') else s.D; dep = s.D if along == s.W and s.main in ('south', 'north') else s.W; n = min(along - 1, 8) if along > 4 else along
    p = s.wall(_span(n), 1, lambda f: bar_back(f, 0, 0, 0, 'south', n), True, 'corner', 0, s.main)
    if p and dep >= 6:
        px, pz, k = p; f = s.c.frame(px, s.y, pz, k); at = lambda i, q: tuple(a + b for a, b in zip((px, pz), _r(i, q, k))); X = [i for i in _w(n) if at(i, 2) not in s.keep][:-1] if n >= along - 1 else list(_w(n)); X = [i for i in X if at(i, 3) not in s.keep]
        bar_counter(f, X[(len(X) - 1) // 2], 0, 2, 'south', len(X)); s.used |= {at(i, q) for i in X for q in (2, 3)}; s.soft |= {at(i, q) for i in X for q in (1, 4)}
    if s.W * s.D > 70: s.centre(6, 4, lambda f: billiard_table(f, 2, 0, 1), 0) and s.hang((0,), lambda f: cue_rack(f, 0, 0, 0), 1, tall=2)
    def tab(f): table_round(f, 1, 0, 1); chair(f, 0, 0, 1, 'east', 'cane', yaw=10); chair(f, 2, 0, 1, 'west', 'cane', yaw=-12); _glass_bottle(f, 1.45, .94, 1.4, 'green'); _d(f, 1.65, .94, 1.6, 'glass', (.09, .12, .09)); prop(f, 1.4, .945, 1.65, _pick(s, 'dominoes', 'playing_cards', 'coffee_cup'), .3, 20, vr=.3)
    def tab(f, t=tab): chair(f, 1, 0, 2, 'north', 'cane'); t(f)
    for _ in range(4): s.centre(3, 3, tab, 0)
    s.wall((-1, 0, 1), 1, lambda f: bench(f, 0, 0, 0, 'south', 3, 'settle', 'dark_oak'), False, 'any', 0); s.wall((0, 1), 2, lambda f: pianola(f, 0, 0, 0), True, 'any', 0, None, .6); s.floor(lambda f: f.barrel(0, 0, 0)); s.floor(lambda f: plant(f, 0, 0, 0, 'palm'), .6)
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'wheel', s.h - 3))
    _paint(s, 3, ('cinema_poster_a', 'cotes_raffle', 'lottery_divine_providence', 'baroque', 'cinema_poster_b')); _lamps(s, 'lantern', 2)


def _office(s):
    _rug(s, 'green', min(4, s.W - 2), min(4, s.D - 2)); s.wall((-1, 0, 1), 2, lambda f: typewriter_desk(f, 0, 0, 0), False, 'middle', 0); s.wall((0,), 1, lambda f: safe(f, 0, 0, 0), False, 'corner'); s.wall((0,), 1, lambda f: filing_cabinet(f, 0, 0, 0), True, 'any'); s.wall((0,), 1, lambda f: filing_cabinet(f, 0, 0, 0), True, 'any'); s.floor(lambda f: hat_stand(f, 0, 0, 0))
    if s.W * s.D > 24: s.centre(3, 3, lambda f: (table(f, 1, 0, 1, 'south', 3, 1, 'dark_oak'), swivel_chair(f, 1, 0, 0, 'south'), chair(f, 0, 0, 2, 'north', 'cane'), chair(f, 2, 0, 2, 'north', 'cane'), oil_lamp(f, .3, 1.05, 1.5), prop(f, 1.5, 1.05, 1.45, 'telegraph', .5, vr=.4), _i(f, 2.3, 1.05, 1.5, 'paper', .5, 12, True), _i(f, 2.5, 1.06, 1.6, 'writable_book', .4, -20, True)), 0); s.wall((-1, 0, 1), 1, lambda f: bookcase(f, 0, 0, 0, 'south', 3, 2, 'oak', .7), True, 'any')
    s.hang((-1, 0, 1), lambda f: map_wall(f, 0, 0, 0), 1, tall=2); s.wall((0, 1), 1, lambda f: bench(f, 0, 0, 0, 'south', 2, 'waiting', 'oak'), False, 'near'); s.floor(lambda f: plant(f, 0, 0, 0, 'palm')); s.hang((0,), lambda f: clock(f, 0, 0, 0, kind='wall'), 1); _paint(s, 2, ('company_poster', 'timetable', 'sunset'))
    if s.h > 2: s.ceiling(lambda f: fan(f, 0, 0, 0))
    _lamps(s, 'electric', 2)


def _classroom(s):
    along = s.W if s.main in ('south', 'north') else s.D; dep = s.D if s.main in ('south', 'north') else s.W; n = 5 if along >= 8 else 3 if along >= 5 else 2
    p = s.wall(_span(n), 1, lambda f: blackboard(f, 0, 0, 0, 'south', n, stand=False), True, 'middle', 0, s.main); k = _T[s.main]
    if p:
        px, pz, k = p; at = lambda i, q: tuple(a + b for a, b in zip((px, pz), _r(i, q, k))); f = s.c.frame(px, s.y, pz, k); s.used -= {at(i, 0) for i in _w(n)}; s.soft |= {at(i, q) for i in range(-9, 10) for q in range(1 if along < 6 else 0, 2)}
        lo = -[i for i in range(20) if s.ok([at(-i, 0)], False) or at(-i, 0) in s.keep][-1]; hi = [i for i in range(20) if s.ok([at(i, 0)], False) or at(i, 0) in s.keep][-1]
        if at(lo, 1) not in s.keep: table(f, lo, 0, 1, 'south', 1, 1, 'oak'); globe(f, lo + .5, 1.05, 1.5, .5); s.used.add(at(lo, 1))
        for q in range(4, dep, 3):
            i = lo
            while i + 1 <= hi:
                cells = [at(a, b) for a in (i, i + 1) for b in (q - 1, q)]
                if s.ok(cells, False) and s.open(cells): school_desk(f, i + 1, 0, q - 1, 'north'); s.used |= set(cells)
                i += 3
    s.wall((0, 1), 1, lambda f: bookcase(f, 0, 0, 0, 'south', 2, 2, 'oak', .8), True, 'corner'); s.floor(lambda f: plant(f, 0, 0, 0, 'fern')); s.hang((-1, 0, 1), lambda f: map_wall(f, 0, 0, 0), 1, tall=2); _paint(s, 2, ('anatomy_chart', 'lottery_divine_providence', 'plant')); s.hang((0,), lambda f: clock(f, 0, 0, 0, kind='wall'), 1); _lamps(s, 'oil', 2)
    if s.h > 3: s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'wheel', s.h - 3, 4))


def _chapel(s):
    along = s.W if s.main in ('south', 'north') else s.D; dep = s.D if s.main in ('south', 'north') else s.W; k = _T[s.main]
    if along >= 7 and s.h >= 10: p = s.wall(_span(7), 1, lambda f: retable(f, 0, 0, 0), True, 'middle', 0, s.main); front = 4
    elif s.h >= 5: p = s.wall((-1, 0, 1), 1, lambda f: side_altar(f, 0, 0, 0), True, 'middle', 0, s.main); front = 2
    else: p = s.wall((-1, 0, 1), 1, lambda f: altar(f, 0, 0, 0), False, 'middle', 0, s.main); front = 2
    if not p: s.wall((0,), 1, lambda f: side_table(f, 0, 0, 0, thing='crucifix'), False, 'any'); s.floor(lambda f: candle_stand(f, 0, 0, 0)); _paint(s, 2, ('saint_a', 'saint_b')); return            # too small for an altar
    px, pz, k = p; at = lambda i, q: tuple(a + b for a, b in zip((px, pz), _r(i, q, k))); f = s.c.frame(px, s.y, pz, k); L = [i for i in range(-20, 21) if s.x0 <= at(i, 0)[0] <= s.x1 and s.z0 <= at(i, 0)[1] <= s.z1]; lo, hi = L[0], L[-1]
    if front == 4: altar(f, 0, 0, 3, 'south', 3 if along < 9 else 5); s.used |= {at(i, 3) for i in _w(3 if along < 9 else 5)}; f.fill(-1, 0, 4, 1, 0, 5, 'red_carpet')
    for q in range(1 if front == 2 else 4, dep):
        if at(0, q) not in s.keep and front == 2 or q > 5: f.set(0, 0, q, 'red_carpet')
    n = min(4, (along - 1) // 2 - (1 if along > 8 else 0))
    for q in range(front + 2, dep - 1, 2):
        for a in ((-n, -1), (1, n)):
            cells = [at(i, q) for i in range(a[0], a[1] + 1)]
            if n >= 2 and s.ok(cells) and s.open(cells): pew(f, a[0] + n // 2, 0, q, 'north', n); s.used |= set(cells)                # cells a0..a1 hold a pew n long
    s.wall((0,), 1, lambda f: candle_stand(f, 0, 0, 0), False, 'any', 0); s.floor(lambda f: plant(f, 0, 0, 0, 'fern')); 
    if along >= 7: s.floor(lambda f: font(f, 0, 0, 0))
    if along >= 9 and s.h >= 4: s.wall((-1, 0, 1), 1, lambda f: confessional(f, 0, 0, 0), True, 'any'); s.wall((-1, 0, 1), 1, lambda f: side_altar(f, 0, 0, 0, saint='saint_joseph_whole'), True, 'any') if s.h > 4 else None
    _paint(s, 4, ('saint_a', 'saint_b', 'saint_a', 'saint_b')); _lamps(s, 'sconce', 4); s.ceiling(lambda f: chandelier(f, 0, 0, 0, 'iron', max(1, s.h - 5) if s.h > 4 else 1)) if s.h > 3 else None


def _bungalow_living(s):
    def group(f): rug(f, 0, 0, 4, 3, 0, 'blue'); sofa(f, 2, 0, 0, 'south', 3, 'white', 'pale_oak'); table_round(f, 2, 0, 2, 'pale_oak', None, 16, 9); prop(f, 2.5, .58, 2.5, 'chess_board', .5, vr=.4); chair(f, 0, 0, 2, 'east', 'wicker'); chair(f, 4, 0, 2, 'west', 'wicker')
    s.centre(5, 4, group, 1) or (s.wall((-1, 0, 1), 1, lambda f: sofa(f, 0, 0, 0, 'south', 3, 'white', 'pale_oak'), False, 'middle'), s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'wicker')))
    s.wall((-1, 0, 1), 1, lambda f: bookcase(f, 0, 0, 0, 'south', 3, min(3, s.h - 1), 'pale_oak', .6), True, 'any'); s.wall((0, 1), 1, lambda f: (counter(f, 0, 0, 0, 'south', 2, 'pale_oak'), prop(f, .5, 1.1, .5, 'gramophone', .75, vr=.5), _glass_bottle(f, 1.3, 1.1, .4, 'orange'), _glass_bottle(f, 1.5, 1.1, .55, 'green'), _d(f, 1.7, 1.1, .5, 'glass', (.09, .12, .09))), False, 'any')
    s.wall((-1, 0, 1), 2, lambda f: (desk(f, 0, 0, 0, wood='pale_oak', items=('typewriter',)), chair(f, 0, 0, 1, 'north', 'cane', 'pale_oak')), False, 'any', 0) if s.W * s.D > 30 else None
    for q in ('palm', 'fern', 'flowering_azalea_bush'): s.floor(lambda f: plant(f, 0, 0, 0, q))
    s.floor(lambda f: hat_stand(f, 0, 0, 0)); s.hang((0, 1), lambda f: f.painting(0, 0, 0, 'south', 'macondo:butterflies_case'), 1); _paint(s, 2, ('company_poster', 'sunset', 'plant', 'lottery_divine_providence')); _curt(s, 'white'); s.ceiling(lambda f: fan(f, 0, 0, 0)) if s.h > 2 else None; _lamps(s, 'electric', 3)


def _bungalow_bedroom(s):
    _rug(s, 'blue', min(5, s.W - 2), min(5, s.D - 2))
    def bed(f): side_table(f, -1, 0, 0, 'south', 'pale_oak', 'drawer', 'oil_lamp'); side_table(f, 2, 0, 0, 'south', 'pale_oak', 'drawer', 'book_stack'); bed_net(f, 0, 0, 0, 'south', True, 'white', 'light_blue', 'pale_oak')
    s.wall((-1, 0, 1, 2), 2, bed, True, 'middle') or s.wall((0, 1), 2, lambda f: bed_net(f, 0, 0, 0, wood='pale_oak'), True, 'any')
    s.wall((0, 1), 1, lambda f: wardrobe(f, 0, 0, 0, 'south', 'pale_oak', ('white', 'light_blue', 'pink')), True, 'any'); s.wall((0, 1), 1, lambda f: chest_of_drawers(f, 0, 0, 0, 'south', 'pale_oak', 2, True), True, 'middle'); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'wicker')); s.floor(lambda f: plant(f, 0, 0, 0, 'palm')); s.floor(lambda f: luggage(f, 0, 0, 0, 'south', 1), .6)
    s.ceiling(lambda f: fan(f, 0, 0, 0)) if s.h > 3 else None; _curt(s, 'white'); _paint(s, 2, ('sunset', 'plant', 'butterflies_case', 'lottery_divine_providence')); _lamps(s, 'electric', 2)


def _bathroom(s):
    s.wall((0, 1), 1, lambda f: bathtub(f, 0, 0, 0), False, 'any'); s.wall((0,), 1, lambda f: basin(f, 0, 0, 0), True, 'middle'); s.wall((0,), 1, lambda f: toilet(f, 0, 0, 0), True, 'corner') if s.h > 2 else None; s.wall((0,), 1, lambda f: shower(f, 0, 0, 0), True, 'corner') if s.W * s.D > 15 and s.h > 2 else None
    s.wall((0,), 1, lambda f: ladder_towel(f, 0, 0, 0), True, 'any', 0); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'stool', 'pale_oak', 'white_wool'), .8); s.floor(lambda f: plant(f, 0, 0, 0, 'fern', 1.7), .7); _lamps(s, 'electric', 2); _curt(s, 'white'); s.hang((0,), lambda f: shelf(f, 0, 0, 0, 'south', ['white_candle', bottle(0x3F9FC0), 'white_wool'], 'pale_oak'), 1)
    if s.W * s.D > 8: x, z = (s.x0 + s.x1) // 2, (s.z0 + s.z1) // 2; _d(s.c, x + .5, s.y + .002, z + .5, 'light_blue_wool', (1.1, .03, .7), 0)


def _goldsmith(s):
    s.wall((-1, 0, 1), 2, lambda f: (goldsmith_bench(f, 0, 0, 0), chair(f, 0, 0, 1, 'north', 'hide', 'dark_oak')), True, 'middle', 0); s.wall((0, 1), 1, lambda f: (chest_of_drawers(f, 0, 0, 0, 'south', 'dark_oak', 2, False, False), [prop(f, .35 + .42 * k, 1.07, .5, 'goldfish', .26, 30 * k, vr=.35) for k in range(4)]), False, 'any'); s.wall((0,), 2, lambda f: cot(f, 0, 0, 0), False, 'corner', 1, None, .7)
    _rug(s, 'brown', 3, 3, 'hide'); s.floor(lambda f: athanor(f, 0, 0, 0)); s.floor(lambda f: f.set(0, 0, 0, 'water_cauldron[level=2]')); s.floor(lambda f: plant(f, 0, 0, 0, 'fern')); s.floor(lambda f: trunk(f, 0, 0, 0)); s.wall((0, 1), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', 2, 3, 'dark_oak', 'spices'), True, 'any'); _paint(s, 1, ('wanted_liberals', 'remedios_daguerreotype')); _lamps(s, 'oil', 2)


def _alchemy(s):
    _rug(s, 'brown', min(4, s.W - 2), min(3, s.D - 3))
    s.wall((-2, -1, 0, 1, 2), 2, lambda f: alchemy_lab(f, 0, 0, 0), True, 'middle', 0); s.wall((0, 1), 1, lambda f: bookcase(f, 0, 0, 0, 'south', 2, min(3, s.h - 1)), True, 'any'); s.wall((-1, 0, 1), 2, lambda f: (desk(f, 0, 0, 0, items=('oil_lamp', 'astrolabe')), chair(f, 0, 0, 1, 'north', 'ladder')), False, 'any', 0); s.floor(lambda f: (table_round(f, 0, 0, 0), prop(f, .5, .94, .5, 'telescope', .8, 30, vr=.4)))
    s.wall((0, 1), 1, lambda f: (table(f, 0, 0, 0, 'south', 2, 1, 'dark_oak'), flasks(f, .6, 1.05, .4, 4, .9), prop(f, 1.5, 1.05, .5, 'parchments', .6, 10, vr=.4)), False, 'any'); s.centre(1, 1, lambda f: (table_round(f, 0, 0, 0, 'dark_oak', None, 18, 14), prop(f, .5, .88, .5, _pick(s, 'magnifying_glass', 'astrolabe', 'compass_box'), .6, 30, vr=.4)), 1); s.floor(lambda f: prop(f, .5, 0, .5, 'water_pipe', .9, vr=.4)); s.floor(lambda f: book_piles(f, 0, 0, 0)); _paint(s, 2, ('flat_earth_orange', 'anatomy_chart', 'lottery_divine_providence')); _lamps(s, 'oil', 2)
    if s.h > 3: s.ceiling(lambda f: prop(f, .5, 1, .5, 'crocodile', 1.9, 30, True))


def _sewing(s):
    _rug(s, 'rose', min(4, s.W - 2), min(4, s.D - 2)); s.wall((-1, 0, 1), 2, lambda f: sewing_corner(f, 0, 0, 0), True, 'middle', 0); s.centre(2, 2, lambda f: embroidery(f, 0, 0, 0), 1); s.wall((-1, 0, 1), 1, lambda f: shop_shelves(f, 0, 0, 0, 'south', 3, 3, 'dark_oak', 'cloth'), True, 'any'); s.wall((0, 1), 1, lambda f: spinning_loom(f, 0, 0, 0), True, 'any'); s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'wicker')); s.floor(lambda f: plant(f, 0, 0, 0, 'flowering_azalea_bush')); s.floor(lambda f: birdcage(f, 0, 0, 0, 'standing')); _curt(s, 'white'); _paint(s, 2); _lamps(s, 'oil', 2)


def _hospital(s):
    for f_ in (('south', 'north') if s.W >= s.D else ('east', 'west')):
        for _ in range(8):
            if not s.wall((0, 1), 2, lambda f: (hospital_bed(f, 0, 0, 0), side_table(f, 1, 0, 0, 'south', 'pale_oak')), False, 'any', 1, f_): break
    s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'cane', 'pale_oak')); s.hang((0,), lambda f: crucifix(f, 0, 0, 0), 1); s.hang((0,), lambda f: clock(f, 0, 0, 0, kind='wall'), 1); _paint(s, 1, ('anatomy_chart',)); _lamps(s, 'electric', 3); s.ceiling(lambda f: fan(f, 0, 0, 0)) if s.h > 2 else None; _curt(s, 'white')


def _barber(s):
    n = 2 if max(s.W, s.D) >= 8 else 1; s.wall(tuple(range(-1, 3 * n - 1)), 3, lambda f: barber_corner(f, 0, 0, 0, 'south', n), True, 'middle', 0); s.wall((-1, 0, 1), 1, lambda f: bench(f, 0, 0, 0, 'south', 3, 'waiting', 'oak'), False, 'any'); s.floor(lambda f: hat_stand(f, 0, 0, 0)); s.floor(lambda f: plant(f, 0, 0, 0, 'fern')); _paint(s, 3, ('cinema_poster_a', 'carnival_queen', 'plant', 'baroque')); _lamps(s, 'electric', 2); s.ceiling(lambda f: fan(f, 0, 0, 0)) if s.h > 2 else None


def _dream(s):
    """The room the old founder dreamt, always the same: iron bed, wicker chair, a small Virgin on the back wall."""
    s.wall((0, 1), 2, lambda f: (bed_brass(f, 0, 0, 0, 'south', 'white', 'white', 'polished_blackstone'), f.painting(0, 2, 0, 'south', 'macondo:saint_b') if s.h > 3 else None), False, 'middle', 1, s.main) and None; s.floor(lambda f: chair(f, 0, 0, 0, 'south', 'wicker')); s.hang((0,), lambda f: wall_lamp(f, 0, 0, 0, 'south', 'oil'), 1)


_KINDS = {k[1:]: v for k, v in list(globals().items()) if k in ('_hut', '_bedroom_poor', '_bedroom_rich', '_bedroom_child', '_parlour', '_dining', '_kitchen_poor', '_kitchen_rich', '_workshop', '_study', '_store', '_shop_general', '_shop_cloth', '_bar',
          '_office', '_classroom', '_chapel', '_bungalow_living', '_bungalow_bedroom', '_bathroom', '_pharmacy', '_bookshop', '_goldsmith', '_alchemy', '_sewing', '_hospital', '_barber', '_dream')}


# ------------------------------------------------------------------ one call, one thing
_calls = itertools.count(1)
_ONE = """chair bench sofa rocking_chair hammock table table_round table_low side_table desk bed_simple cot straw_mat bed_brass bed_canopy bed_net bed_child crib hospital_bed wardrobe chest_of_drawers mirror_wall
    bookcase shelf_row sideboard pot pan stove hearth kitchen_table sack pantry water_jars washbasin curtains divider ladder_towel chandelier wall_lamp clock crucifix wall_plates birdcage pianola piano clavichord
    sewing_corner embroidery goldsmith_bench athanor flasks alchemy_lab spinning_loom counter scales cash_register shop_shelves book_piles bookshop_table bar_counter bar_back billiard_table cue_rack barber_chair
    barber_corner cinema_seats projector school_desk blackboard globe pew altar side_altar candle_stand confessional font pulpit bier ticket_office telegraph_desk safe filing_cabinet typewriter_desk swivel_chair
    map_wall hat_stand bathtub basin toilet shower workbench tool_rack field_tools forge barrels crates cart chicken_coop dovecote dove plant""".split()


def kind_of(name, args):
    """What the catalogue calls the thing a call makes: chair(kind='cane') is a chair_cane."""
    p = inspect.signature(globals()[name]).parameters; k = args.get('kind', p['kind'].default) if 'kind' in p else ''
    return {'crucifix': 'crucifix_wall'}.get(name, name) + (f'_{k}' if k else '')


def _one(name, fn):
    """Everything one call puts down is marked as one thing, unless it reaches over more than 4 blocks: then what it is made of keeps its own marks."""
    @functools.wraps(fn)
    def call(c, *a, **k):
        n = len(c.w.ents); r = fn(c, *a, **k); new = [e for e in c.w.ents[n:] if 'transformation' in e]
        if len(new) > 1 or new and new[0]['id'] == 'minecraft:block_display':
            P = [[float(v) for v in e['Pos']] for e in new]; i = next(_calls)
            if max(max(q) - min(q) for q in zip(*P)) <= 4:
                for e in new: e['_obj'], e['_kind'] = i, kind_of(name, inspect.signature(fn).bind(c, *a, **k).arguments)
        return r
    return call


for _n in _ONE: globals()[_n] = _one(_n, globals()[_n])
