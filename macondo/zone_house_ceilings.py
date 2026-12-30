"""Ceilings of the Buendia house: slim beams under painted boards, cane, coffers, pressed tin or a painted sky, every room another.  One entity per room.

A ceiling is seen from below, and the game lights faces that look down very weakly.  So the display is mirrored in y (scale s, -s, s): its faces then
count as looking up and stand in full light, and the shadows are painted here.  In the mirrored model the bottom of a thing is a 'down' face, a side
that the visitor sees from the south is a 'north' face, and so on."""
import math

import numpy as np
from scipy import ndimage

from . import furn, rp
from . import zone_house_kit as K
from .zone_house_kit import _AIRY, _FULL, _hash, _vn, hx, lime
from .zone_house_props import HANG

BW, BH = 5, 5                                   # a beam is 5 pixels wide and 5 deep (31 cm)


class C:
    """Coordinates of the painter in pixels: q across the beams, t along them; i, b, w = bay, place in the bay, width of the bay; j, d, l = the same along t (coffers)."""


# ------------------------------------------------------------------ painters: f(c) -> rgb
def boards(col, dark, w_=6, edge=None, wear=.5):
    """Boards laid across the beams, with a painted line along the beams if edge is a colour."""
    a, b = hx(col), hx(dark)
    def f(c):
        k = np.floor(c.t / w_); g = (.45 * _vn(c.q / 13 + k * 5, c.t * .9, 13) + .55 * _hash(k, c.i, 14)) * wear * 2; r = a * (1 - g[..., None] * .6) + b * g[..., None] * .6; r = np.where((np.floor(c.t) % w_ == 0)[..., None], b * .72, r)
        if edge: e = np.minimum(c.b, c.w - c.b); r = np.where(((e >= 5) & (e < 6))[..., None], hx(edge), r)
        return r
    return f


def cane(col='c8a868', dark='8a6a38', tie='5a4426'):
    """Canes side by side, their knots, and the twine that holds them."""
    a, b = hx(col), hx(dark)
    def f(c):
        k = np.floor(c.t / 3); m = np.floor(c.t) % 3; h = _hash(k, k * 0 + c.i, 21); g = .15 + .55 * h; r = a * (1 - g[..., None]) + b * g[..., None]; r = np.where((m == 0)[..., None], b * .52, np.where((m == 1)[..., None], np.minimum(r * 1.12, 255), r * .92))
        kn = (np.floor(c.q + h * 40) % 23 == 0) & (m > 0); r = np.where(kn[..., None], b * .8, r); x = np.floor(c.b) == np.floor(c.w / 2); return np.where((x & (np.floor(c.t) % 6 < 4))[..., None], hx(tie), r)
    return f


def stencil(base, rows, colours, dt=None, both=True):
    """Little picture in the middle of every bay, repeated along the beams."""
    n, m = len(rows), max(map(len, rows)); dt = dt or m + 3
    def f(c):
        r = base(c); u = np.floor(c.t).astype(int) % dt; v = np.floor(c.b - c.w / 2 + n / 2).astype(int)
        for ch, col in colours.items():
            M = np.zeros((n, m), bool)
            for j, row in enumerate(rows):
                for i, x in enumerate(row): M[j, i] = x == ch
            ok = (u < m) & (v >= 0) & (v < n); hit = ok & M[np.clip(v, 0, n - 1), np.clip(u, 0, m - 1)]; r = np.where(hit[..., None], hx(col), r)
        return r
    return f


def coffers(field, line, back, boss):
    """Sunk square panels: stepped frame, a flower in the middle."""
    F, L, K_, B_ = hx(field), hx(line), hx(back), hx(boss)
    def f(c):
        e = np.minimum(np.minimum(c.b, c.w - c.b), np.minimum(c.d, c.l - c.d)); x, y = np.abs(c.b - c.w / 2), np.abs(c.d - c.l / 2); g = (.88 + .2 * _vn(c.q / 5, c.t / 5, 31))[..., None]
        r = np.where((e < 5)[..., None], K_, F) * g; r = np.where(((e >= 4) & (e < 5))[..., None], L, r); r = np.where((e < 2.6)[..., None], r * .62, r); s = np.floor(x + y); o = np.maximum(x, y)
        r = np.where(((s == 6) & (o < 5))[..., None], L, r); r = np.where(((np.abs(x - y) < 1.01) & (o < 4.6) & (o > 1.4))[..., None], B_, r); return np.where((o < 1.6)[..., None], L, r)
    return f


def tin(col='ece4d0', dark='a89c82', light='ffffff'):
    """Pressed tin of the banana years: raised squares with a sun in each."""
    a, b, l = hx(col), hx(dark), hx(light)
    def f(c):
        n = 16; x, y = c.q % n, c.t % n; X, Y_ = x - n / 2, y - n / 2; R = np.hypot(X, Y_); th = np.arctan2(Y_, X); r = np.broadcast_to(a, c.q.shape + (3,)).copy() * (.96 + .06 * _vn(c.q / 9, c.t / 7, 33))[..., None]
        up = lambda m: np.where(m[..., None], l, r); dn = lambda m: np.where(m[..., None], b, r)
        r = dn((x < 1) | (y < 1)); r = up((x >= 1) & (x < 2) | (y >= 1) & (y < 2)); r = dn((np.abs(R - 5.6) < .55)); r = up((np.abs(R - 4.7) < .5)); r = dn((R < 4.2) & (R > 1.6) & (np.cos(th * 8) > .45)); r = up(R < 1.3); q = np.maximum(np.abs(X), np.abs(Y_)); return dn((q > 6.2) & (q < 7) & (np.abs(np.abs(X) - np.abs(Y_)) < 1.4))
    return f


def heaven(c):
    """The sky a would-be pope had painted over his bed: blue going gold, clouds in rows, rays, small wings."""
    u, v = (c.q - c.Q / 2) / c.Q * 2, (c.t - c.T / 2) / c.T * 2; R = np.hypot(u, v); th = np.arctan2(v, u); r = hx('3f78b8') * (1 - np.clip(1.15 - R, 0, 1))[..., None] + hx('f8dc8c') * np.clip(1.15 - R, 0, 1)[..., None]
    ray = (np.cos(th * 14) > .35) & (R > .2) & (R < .75 + .12 * np.cos(th * 5)); r = np.where(ray[..., None], r * .72 + hx('fff4c0') * .28, r); n = .6 * _vn(c.q / 13, c.t / 8, 35) + .4 * _vn(c.q / 4.4, c.t / 3.2, 36); g = n + .34 * np.clip(R - .62, 0, 1)
    for lo, col in ((.62, 'b8c8dc'), (.67, 'f0e4e4'), (.74, 'ffffff')): r = np.where((g > lo)[..., None], hx(col), r)
    r = np.where((R < .13)[..., None], hx('fffbe0'), r)
    for k in range(6):                                                                             # heads with wings, as in every church on the river
        a = k * math.pi / 3 + .4; x, y = np.abs(c.q - c.Q / 2 - math.cos(a) * c.Q * .29), c.t - c.T / 2 - math.sin(a) * c.T * .29; r = np.where(((x > 1.4) & (x < 5.2) & (np.abs(y + .4 - x * .3) < 1.5))[..., None], hx('fbf6ee') * (1 - .18 * ((np.floor(x) % 2)[..., None])), r); r = np.where((np.hypot(x, y) < 1.9)[..., None], hx('e8b490'), r); r = np.where(((np.hypot(x, y) < 2.2) & (y < -.7))[..., None], hx('b8742c'), r)
    return r


def stars(back='1c2856', gold='e8c050'):
    """Midnight blue with gilded stars in rows, as over an altar."""
    a, g = hx(back), hx(gold)
    def f(c):
        r = a * (.8 + .4 * _vn(c.q / 9, c.t / 8, 37))[..., None]; k = np.floor(c.t / 9); x, y = np.floor(c.q + (k % 2) * 6) % 12 - 5, np.floor(c.t) % 9 - 4; s = np.abs(x) + np.abs(y); r = np.where((((x == 0) | (y == 0)) & (s < 3))[..., None], g, r); return np.where((s == 0)[..., None], hx('fff4c8'), r)
    return f


def plaster(col='efeadc', dark='d6cfbd'):
    g = lime(col, dark, .7); return lambda c: g(c.q, c.t, c.Q, c.T)


def halves(one, two):
    """Another painter from the middle of the room on (the twins)."""
    return lambda c: np.where((c.q < c.Q / 2)[..., None], one(c), two(c))


def worn(base, amount=.4, moss=0., seed=3):
    """Damp rings, bare laths, mould."""
    def f(c):
        r = base(c); n = .6 * _vn(c.q / 12, c.t / 10, seed) + .4 * _vn(c.q / 3.6, c.t / 3.4, seed + 1); r = np.where((np.abs(n - .52) < .012)[..., None], r * .62 + hx('6a4a20') * .2, np.where((n > .52)[..., None], r * .78 + hx('7a5a2c') * .08, r)); r = np.where((n > 1 - amount * .5)[..., None], np.where((np.floor(c.t) % 4 < 1)[..., None], hx('1c140e'), hx('4a3826') * (.7 + .5 * _hash(c.q / 2, c.t / 4, 9))[..., None]), r)
        m = .5 * _vn(c.q / 7, c.t / 7, seed + 5) + .5 * _vn(c.q / 2, c.t / 2, seed + 6); return np.where((m > 1 - moss)[..., None], hx('46602c') * (.65 + .6 * _hash(c.q, c.t, 5))[..., None], r)
    return f


def beam(col, dark, line=None, dots=None, light=None):
    """Painter of a beam: g(k, s, face) with k = pixel along it, s = 0..4 across; face 0 underside, 1 side.  line: colour of the lines at its edges."""
    a, b = hx(col), hx(dark)
    def g(k, s, face, seed):
        n = .5 * _vn(k / 11 + seed * 7, s * 1.3, 41) + .5 * _vn(k / 4, s * .9 + seed, 42); r = a * (1 - n[..., None] * .7) + b * n[..., None] * .7
        if face == 0:
            r = np.where((s == 0)[..., None], r * .8, np.where((s == BW - 1)[..., None], np.minimum(r * 1.14, 255), r))
            if line: r = np.where(((s == 0) | (s == BW - 1))[..., None], hx(line) * (.9 + .16 * n[..., None]), r)
            if dots: r = np.where(((s == 2) & (np.floor(k) % 7 == 3))[..., None], hx(dots), r)
        else:
            r = r * (.62 + .09 * s)[..., None]
            if line: r = np.where((s == BH - 1)[..., None], hx(line) * .86, r)
        return r
    return g


# ------------------------------------------------------------------ building one
def _model(name, LX, LZ, solid, x0, z0, top, field, bm, axis, step, cross, lit, shade, shift):
    """Writes the mirrored model of a ceiling LX x LZ metres whose west and north edges lie x0, z0 and whose boards lie `top` metres from the point of the display; returns its scale."""
    W, H = round(LX * 16), round(LZ * 16); v, u = np.mgrid[0:H, 0:W] + .5
    c = C(); c.q, c.t, c.Q, c.T = (u, v, W, H) if axis == 'z' else (v, u, H, W); nb = max(1, round(c.Q / 16 / step)); nc = max(1, round(c.T / 16 / step))
    c.w, c.l = c.Q / nb, c.T / nc; q = c.q + shift * 16; c.i = np.floor(q / c.w); c.b = q - c.i * c.w; c.j = np.floor(c.t / c.l); c.d = c.t - c.j * c.l; img = np.clip(field(c), 0, 255) * lit
    e = np.minimum(np.minimum(u, W - u), np.minimum(v, H - v)) / 7; img *= (1 - shade * np.clip(1 - e, 0, 1) ** 1.5)[..., None]
    if bm:
        e = np.minimum(c.b, c.w - c.b); e = np.minimum(e, np.minimum(c.d, c.l - c.d)) if cross else e; img *= (1 - shade * np.clip(1 - (e - BW / 2) / 5, 0, 1) ** 1.4)[..., None]
    hole = ~np.repeat(np.repeat(solid, 16, 0), 16, 1)[:H, :W]
    if hole.any(): d = ndimage.distance_transform_edt(~hole); img = np.where(((d > 0) & (d < 1 + 2.4 * _vn(u / 2, v / 2, 8)))[..., None], img * .4, img)          # torn edge round an opening
    n1 = [k for k in np.arange(1, nb) * c.w - shift * 16 if 6 < k < c.Q - 6] if bm else []; n2 = list(np.arange(1, nc) * c.l) if bm and cross else []
    SW, SH = (W + 31) // 32 * 32 + 32, (H + 31) // 32 * 32 + 32; tex = np.zeros((SH, SW, 4), np.uint8); tex[..., 3] = 255; tex[:H, :W, :3] = np.clip(img, 0, 255)
    if bm:                                                                                     # strips of beam: below the picture along u, right of it along v; underside, then side
        for o, f_ in ((16, 0), (8, 1)):
            k, s = np.mgrid[0:SW, 0:BW]; tex[SH - o:SH - o + BW, :, :3] = np.clip(bm(k + .5, s, f_, 1) * lit, 0, 255).transpose(1, 0, 2)
            k, s = np.mgrid[0:SH - 32, 0:BW]; tex[:SH - 32, SW - o:SW - o + BW, :3] = np.clip(bm(k + .5, s, f_, 2) * lit, 0, 255)
    sc = max(1., max(-x0, x0 + LX, -z0, z0 + LZ) / 1.499); k = 16 / sc; el = []; f = (16 / SW, 16 / SH) * 2
    X, Z_, Y_ = lambda x: round((x0 + x) * k + 8, 4), lambda z: round((z0 + z) * k + 8, 4), lambda h: round(8 - (top + h) * k, 4)      # h: height above (below: negative) the blocks
    def face(a, b, side, uv, rot=0):
        fc = {'uv': [round(p * g, 4) for p, g in zip(uv, f)], 'texture': '#t'}
        if rot: fc['rotation'] = rot
        el.append({'from': [min(32., max(-16., q)) for q in a], 'to': [min(32., max(-16., q)) for q in b], 'faces': {side: fc}})
    T, runs = -.006, []; nz, nx = solid.shape
    for j in range(nz):
        i = 0
        while i < nx:
            if not solid[j, i]: i += 1; continue
            e = i
            while e < nx and solid[j, e]: e += 1
            m = [r for r in runs if r[0] == i and r[1] == e and r[3] == j]
            if m: m[0][3] = j + 1
            else: runs.append([i, e, j, j + 1])
            i = e
    for a, b, p, q in runs: b, q = min(b, LX), min(q, LZ); face([X(a), Y_(T), Z_(p)], [X(b), Y_(T) + .01, Z_(q)], 'down', [a * 16, q * 16, b * 16, p * 16])
    def stretches(n, ok):                                                                      # a beam between holes
        r, s = [], None
        for m in range(n + 1):
            if m < n and ok(m): s = m if s is None else s
            elif s is not None: r.append((s, m)); s = None
        return r
    for alongz, at in [(axis == 'z', p) for p in n1] + [(axis != 'z', p) for p in n2]:
        p = at / 16; low, hw = -BH / 16 + (0 if alongz == (axis == 'z') else .03), BW / 32; j, j2 = min(int(p), (nx if alongz else nz) - 1), max(0, int(p - .2)); n, L = (nz, LZ) if alongz else (nx, LX)
        for a, b in stretches(n, (lambda m: solid[m, j] and solid[m, j2]) if alongz else (lambda m: solid[j, m] and solid[j2, m])):
            a, b = a + (.18 if a else 0), min(L, b) - (.3 if b < n else 0)
            if alongz:
                xa, xb, U, S_ = p - hw, p + hw, SW - 16, SW - 8; face([X(xa), Y_(low), Z_(a)], [X(xb), Y_(low) + .01, Z_(b)], 'down', [U, b * 16, U + BW, a * 16])
                face([X(xb), Y_(T), Z_(a)], [X(xb) + .01, Y_(low), Z_(b)], 'west', [S_ + BH, b * 16, S_, a * 16], 90); face([X(xa) - .01, Y_(T), Z_(a)], [X(xa), Y_(low), Z_(b)], 'east', [S_ + BH, a * 16, S_, b * 16], 90)
            else:
                za, zb, U, S_ = p - hw, p + hw, SH - 16, SH - 8; face([X(a), Y_(low), Z_(za)], [X(b), Y_(low) + .01, Z_(zb)], 'down', [a * 16, U + BW, b * 16, U])
                face([X(a), Y_(T), Z_(zb)], [X(b), Y_(low), Z_(zb) + .01], 'north', [a * 16, S_ + BH, b * 16, S_]); face([X(a), Y_(T), Z_(za) - .01], [X(b), Y_(low), Z_(za)], 'south', [a * 16, S_ + BH, b * 16, S_])
    nm = 'house_ceil_' + name; rp.texture(f'item/{nm}', tex); rp.model(nm, el, {'t': f'item/{nm}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); return nm, (sc, -sc, sc)


def lay(w, name, x0, z0, x1, z1, y, field, bm=None, axis='z', step=1.25, cross=False, lit=.88, shade=.34, shift=0.):
    """Ceiling under the blocks of layer y over the cells x0..x1, z0..z1.  Cells without a block (or roof slab) stay open, beams end there.  axis: the way the beams run.  cross: beams both ways."""
    solid = np.array([[_FULL[w._get(x, y, z)] or w.name(x, y, z).endswith('_slab') for x in range(x0, x1 + 1)] for z in range(z0, z1 + 1)]); cx, cz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2
    _, ax, az = min([((x + .5 - cx) ** 2 + (z + .5 - cz) ** 2, x + .5, z + .5) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if _AIRY[w._get(x, y - 1, z)]])
    nm, s = _model(name, x1 - x0 + 1, z1 - z0 + 1, solid, x0 - ax, z0 - az, .5, field, bm, axis, step, cross, lit, shade, shift); w.prop(ax, y - .5, az, nm, s, extra='{view_range:1f}')


def slope(w, name, x0, x1, z0, y0, z1, y1, field, bm=None, extra='{view_range:1f}', **k):
    """Sloping ceiling between the free coordinates x0..x1, from height y0 at z0 down to height y1 at z1."""
    L = math.hypot(z1 - z0, y0 - y1); o = dict(axis='z', step=1.0, cross=False, lit=.88, shade=.3, shift=0.) | k
    nm, s = _model(name, x1 - x0, L, np.ones((math.ceil(L), math.ceil(x1 - x0)), bool), (x0 - x1) / 2, -L / 2, .02, field, bm, *(o[q] for q in ('axis', 'step', 'cross', 'lit', 'shade', 'shift')))
    a = math.atan2(y0 - y1, z1 - z0); w.prop((x0 + x1) / 2, (y0 + y1) / 2 - .02 * math.cos(a), (z0 + z1) / 2, nm, s, 0, math.degrees(a), extra)


# ------------------------------------------------------------------ what hangs from them
def hung(put):
    """Wrapper for the put functions of the prop modules: remembers what hangs."""
    def f(c, x, y, z, name, *a, **k):
        if k.get('on') == 'ceiling': HANG.append((x, y, z))
        return put(c, x, y, z, name, *a, **k)
    return f


def cords(w, rooms):
    """Ropes from the boards down to whatever hangs lower (HANG: tops of lamps, cages, hams), one model a room."""
    for n, (x0, z0, x1, z1, h) in rooms.items():
        P = [p for p in HANG if x0 - .5 <= p[0] <= x1 + 1.5 and z0 - .5 <= p[2] <= z1 + 1.5 and 70 + h - 1.3 < p[1] < 70 + h - .1]
        if not P: continue
        with K.melted(w, 'cords_' + n, 9):
            for x, y, z in P: furn._d(w, x, y - .03, z, 'stripped_dark_oak_log', (.04, 70 + h - y + .02, .04), vr=1); furn._d(w, x, 70 + h - .06, z, 'polished_blackstone', (.12, .06, .12), 45, vr=1)


# ------------------------------------------------------------------ the rooms
GARLAND = ['..p...', '.pop.g', '..p.g.', '.g.g..', 'g...g.']
LILY = ['....g....', '...gyg...', '.g.gyg.g.', '..ggggg..', '....g....']
FLOWER = ['..x..', '.xyx.', 'xy.yx', '.xyx.', '..x..']
VINE_ = ['..v......v..', '.vvv.ll.vvv.', '..v.l..l.v..', 'gggg....gggg']
ROOMS = dict(
    zaguan=dict(field=boards('e8dfc8', 'b8a884', 6, '2f5aa8'), bm=beam('6a4426', '3a2414', '2f5aa8'), axis='x', step=1.2),
    sala=dict(field=coffers('cfdcc8', 'c89a3e', '8a5a34', 'a8483a'), bm=beam('6a3a26', '3a1c12', 'c89a3e', 'e8c468'), step=1.25, cross=True),
    sala2=dict(field=boards('dfe4e2', 'a8b4b8', 6, '7f97ab'), bm=beam('8fa3b4', '5a7088', 'e4e8e6'), axis='x', step=1.3),
    dining=dict(field=coffers('d8a44c', '7a2c22', '5a2f1c', '4a6a3a'), bm=beam('5a3220', '2c160e', '8a3a2c', 'd8a24a'), axis='x', step=1.45, cross=True),
    kitchen=dict(field=cane('b48c50', '6a4a26', '3a2a18'), bm=beam('4a3220', '241810'), step=1.2, lit=.8),
    granary=dict(field=cane('b8985c', '745430'), bm=beam('6a4c30', '3a2818'), step=1.2, lit=.82),
    passage=dict(field=boards('dde4d6', '9ab0a0', 6, '5f8a72'), bm=beam('5f8a72', '3e5f50', 'dfe6da'), axis='x', step=1.2),
    ursula=dict(field=worn(boards('d6ccb4', '9a8a6c', 6), .12, 0, 11), bm=beam('6a5040', '3a2a22', '8a7a92'), axis='x', step=1.2, lit=.8),
    lab=dict(field=cane('b8924e', '70502a'), bm=beam('5a4028', '2e2014'), axis='x', step=1.2, lit=.8),
    twins=dict(field=halves(boards('f0dcc4', 'd0a890', 6, 'c86a50'), boards('e4e8e2', 'a8bccc', 6, '5a82a8')), bm=beam('a47c4e', '6a4a2c'), step=1.2),
    segundo=dict(field=stencil(boards('2f6a70', '1f4a50', 6), FLOWER, {'x': 'f0c860', 'y': 'e07a48'}, 9), bm=beam('d86c40', '9a4428', 'f0c860'), axis='x', step=1.25),
    amaranta=dict(field=stencil(boards('ece4ec', 'c4b4c8', 6), LILY, {'g': '7a9a7a', 'y': 'b090c8'}, 14), bm=beam('f0ece2', 'c8c0b0', 'a89cb4'), step=1.45),
    meme=dict(field=tin(), bm=None, shade=.26),
    fernanda=dict(field=coffers('3c3050', 'b8902e', '1c1420', '8a6a9a'), bm=beam('2c2026', '120c10', 'b8902e'), step=1.4, cross=True, lit=.74),
    pope=dict(field=heaven, bm=None, lit=.92, shade=.42),
    dolls=dict(field=stencil(boards('fdf6ec', 'e4d4c4', 6), GARLAND, {'p': 'e890a0', 'o': 'f4d060', 'g': '8ab08a'}, 7), bm=beam('f6f0e6', 'd8c8b8', 'e0909c'), step=1.45),
    bath=dict(field=worn(boards('dfe6da', 'a8b8ac', 6), .22, .06, 21), bm=beam('9a8464', '5c4a34'), axis='x', step=1.2),
    saints=dict(field=stars(), bm=beam('5a2028', '2c0e14', 'd8a83a', 'e8c050'), axis='x', step=1.7, lit=.84),
    gaston=dict(field=boards('f2f0e6', 'c8c8b8', 6, '3a7a88'), bm=beam('d8ac74', 'a07a48'), step=1.2),
    workshop=dict(field=worn(boards('d4b888', '9a7a4c', 6), .1, 0, 14), bm=beam('5c4028', '2e2014'), step=1.2, lit=.86),
    girls=dict(field=boards('eceadc', 'bcbcac', 6), bm=beam('9ab4a4', '6a8474', 'eceadc'), step=1.4),
    pots=dict(field=cane(), bm=beam('6a4c30', '3a2818'), axis='x', step=1.2, lit=.82),
    lobby_w=dict(field=boards('dcd2ba', 'a89878', 6), bm=beam('6a4c34', '3c2a1c'), axis='z', step=1.3),
    hall_w=dict(field=stencil(boards('e8dfc6', 'b8a47c', 6), FLOWER, {'x': 'b8863c', 'y': '3f7f8a'}, 16), bm=beam('8a5a30', '54341a', 'd8a850'), axis='z', step=1.35),
    hall_e=dict(field=coffers('d4c8d0', 'c89a3a', '5a4456', '7a6284'), bm=beam('4a3444', '281a26', 'c89a3a'), axis='z', step=1.47, cross=False),
    gallery=dict(field=cane('d0b074', '8c6c3c'), bm=beam('6a4a2e', '3c2816'), axis='z', step=1.2, lit=.9),
    melquiades=dict(field=stencil(boards('e8c88c', 'b88c50', 6), FLOWER, {'x': '9a5a28', 'y': 'fff0b8'}, 12), bm=beam('9a6030', '5c3418', 'e8bc60'), axis='x', step=1.25, lit=.97, shade=.22),
    old=dict(field=worn(stencil(boards('8a7a58', '4e4430', 6), FLOWER, {'x': '5a3a20', 'y': '9a8a60'}, 12), .5, .3, 31), bm=beam('4a3828', '221a12', '5a4a2c'), axis='x', step=1.25, lit=.66, shade=.5),
    lobby_e=dict(field=worn(boards('a89c80', '6a5c44', 6), .42, .3, 41), bm=beam('5a4634', '2c2018'), axis='z', step=1.35, lit=.7, shade=.5),
    sunk1=dict(field=worn(boards('b4ac94', '746a54', 6), .3, .2, 51), bm=beam('5a4634', '2c2018'), step=1.2, lit=.76, shade=.5),
    sunk2=dict(field=worn(boards('9c9078', '5c523e', 6), .5, .36, 61), bm=beam('4c3a2a', '241a12'), step=1.2, lit=.68, shade=.5),
    sunk3=dict(field=worn(boards('948a70', '564c38', 6), .55, .42, 71), bm=beam('4c3a2a', '241a12'), step=1.2, lit=.72, shade=.5),
    **{f'dream{i}': dict(field=plaster(), bm=None, shade=.3) for i in range(7)}, dream_out=dict(field=plaster(), bm=None, shade=.3))


def paint(w, rooms, names=None):
    for n, (x0, z0, x1, z1, h) in rooms.items():
        if n in ROOMS and (names is None or n in names or n[:5] in names): lay(w, n, x0, z0, x1, z1, 70 + h, **ROOMS[n])
