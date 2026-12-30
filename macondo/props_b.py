"""Props, second half: item models from rifles_stack to parasol_white_table (names as in LISTS.md, plus a few variants).

    import macondo.props_b as pb
    pb.build()                                          # writes every model and texture into the pack
    pb.put(c, x, y, z, 'bicycle', yaw=90)               # stands the prop on a floor whose surface is at y, in real size

Every model faces south. INFO[name] = (scale for real size, rise, (width, height, depth) in model pixels); rise is the
height of the display above the floor at scale 1, so a prop used by hand is w.prop(x, y + rise * s, z, name, s, yaw).
A model is a list of boxes whose every face gets its own pixels: a material (tone ramp + pattern) is evaluated on the
face, edges are lit, and the result is packed into one square texture per model at two texels per model pixel.
"""
import math
from .paths import font as font_of
import zlib
from types import SimpleNamespace as NS

import numpy as np
from PIL import Image, ImageDraw

from . import es, models, rp

ALL = 'down up north south west east'


# ------------------------------------------------------------------ tone ramps, dark to light, hue shifted
def _hex(s): return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255] for h in s.split()], np.uint8)


RAMP = {k: _hex(v) for k, v in {
    'brass':    '35200f 57361a 82561f b0792a d2a03f ecc765 fdeeaa',
    'gold':     '5c2c0d 8e4d10 c27a17 e8a526 fdcf47 ffe98a fffbd8',
    'silver':   '252a38 444c5e 6d778a 97a2b1 bfc9d3 e0e8ec fcfefe',
    'iron':     '101218 1d2028 2d313b 41464f 595f69 7b828b a9b0b6',
    'steel':    '2b303c 474f5d 69727f 8e98a3 b1bac2 d3dadf f4f8f9',
    'copper':   '32140f 562318 823a22 ad5630 cf7a47 e8a273 fbd2ac',
    'walnut':   '1c0f0c 301a12 47281a 613a22 7d4e2c 986838 b4854c',
    'mahogany': '230c0d 3c1413 5a2018 78301f 95452a b1613b cb8456',
    'oak':      '3b2516 573a20 77532d 946c3b b0884d c8a466 dec189',
    'pine':     '5a3a22 7a5430 9b7341 b99256 d2ae70 e6c98f f6e3b4',
    'black':    '08080e 101018 1a1a24 262632 363643 4c4c59 6e6e78',
    'leather':  '24120e 3b1f15 57301d 754528 925d37 ae7a4c c99b6c',
    'white':    '7f89a8 a3aec6 c3ccdc dce2eb eef1f4 fafaf9 ffffff',
    'linen':    '8a7a6a a8977f c4b498 dacdb2 ebe1cb f6f0e0 fffdf4',
    'plaster':  '7d7482 a1979b beb5b1 d6cec5 e8e1d6 f5f0e6 fffdf6',
    'ivory':    '6f5440 96765a bc9d79 d8bf9a eadabb f6ecd6 fffaee',
    'paper':    '7a6248 a08763 c0a882 d9c5a0 eadabb f5ebd2 fdf8e8',
    'enamel':   '7c89a0 a0adbf c3cdd8 dee5ea eff3f4 fafcfb ffffff',
    'red':      '35081a 570e20 7f1624 a82429 c93c33 e0603f f3936a',
    'crimson':  '2b0a1c 480f24 6d182c 932533 b43b3e cf5d54 e88c79',
    'orange':   '5a1d12 8a3212 b85016 db751f f09b34 fbc05c ffe49b',
    'yellow':   '6e3f0c a0660f cf9417 efbd25 fcdb45 ffee80 fffbcb',
    'green':    '0e2620 173c2a 235636 367343 53904f 7dad62 b0cd85',
    'leaf':     '14301c 1f4a22 316828 4c8731 6fa53c 9ac355 cbe084',
    'blue':     '101a3c 182a5a 22427d 3060a1 4884be 74a9d5 abcfe8',
    'sky':      '2b4a78 3f6a9c 5a8dbb 7eaed2 a5cbe3 c9e2ef e8f5f8',
    'pink':     '6b2a3f 93405a bc6078 da8596 eeabb2 f9cdcd ffe9e4',
    'coral':    '71242e 9e3a3c c65a4c e2805f f3a57c fcc9a1 ffe7cd',
    'skin':     '5a3226 7f4c37 a56b4d c68b68 dca883 ecc4a2 f8dfc6',
    'hair':     '120c0e 21161a 34241f 4b3627 644a33 806343 a08259',
    'grey':     '23232d 3a3b46 555661 73757d 93959a b4b6b8 d6d7d6',
    'straw':    '5e4220 836131 a78345 c5a25c dcbf79 eed89c fbeec4',
    'wicker':   '43270f 65401c 895f2c ab7f40 c79d58 debb7a f0d9a4',
    'rust':     '25130f 41201a 63321f 874a27 a96735 c48a50 dcb27a',
    'sage':     '1f2b29 31443e 476156 607d6c 809a85 a7bba4 d2dcc8',
    'olive':    '181a13 272b1d 3a402a 515a3a 6b7550 8b946b b3b993',
    'croc':     '14180f 232a18 363f22 4c562e 68713e 8a9156 b2b67c',
    'belly':    '6f6244 938358 b4a472 cfc18f e3d8ae f1ead0 fcf8ea',
    'ash':      '1b1a1f 2d2b30 434045 5d595c 7b7676 9c9795 bfbab5',
}.items()}


# ------------------------------------------------------------------ smooth noise, used stretched and quantised, never as grain
_L = np.random.default_rng(1967).random((64, 64, 64)) * 2 - 1


def noise(x, y, z=0.):
    """Smooth value noise in -1..1 at arrays of positions; features are about one unit big."""
    x, y, z = np.broadcast_arrays(np.asarray(x, float), y, z); r = 0
    i, j, k = (np.floor(q).astype(int) for q in (x, y, z)); f, g, h = x - i, y - j, z - k
    f, g, h = (q * q * (3 - 2 * q) for q in (f, g, h))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r + _L[(i + a) % 64, (j + b) % 64, (k + c) % 64] * (f if a else 1 - f) * (g if b else 1 - g) * (h if c else 1 - h)
    return np.clip(r * 1.5, -1, 1)


def _bump(s, m, w): return np.exp(-((s - m) / w) ** 2)


# ------------------------------------------------------------------ materials
class Mat:
    """ramp: name in RAMP or an array of colours. fn(c) returns tones (0..6, 3 = middle). edge: how much the rims of a face catch the light."""
    def __init__(self, ramp, fn, edge=.8, lift=0.):
        self.ramp, self.fn, self.edge, self.lift = RAMP[ramp] if isinstance(ramp, str) else ramp, fn, edge, lift

    def __call__(self, c):
        v = np.asarray(self.fn(c), float) * np.ones((c.h, c.w)) + self.lift + c.lift + .4 * (abs(c.N[0]) > .8)      # the game lights east and west sides only half
        e = self.edge if c.edge is None else c.edge
        if e and c.face != 'down':
            r = np.zeros_like(v)
            if c.w > 2: r[:, 0] = e * (.8 if c.face == 'up' else .45); r[:, -1] = -e * .45
            if c.h > 2: r[-1] = -e * .8; r[0] = e
            v = v + r
        v = np.clip(np.rint(v), 0, len(self.ramp) - 1).astype(int)
        return self.ramp[v].copy()


def _wood(c):
    a, b = c.along, c.across
    if c.end:
        r = np.hypot(c.u - c.w * .4, c.v - c.h * 1.3) * .9
        return 2.6 + 1.1 * np.sin(r + noise(c.u / 3, c.v / 3, c.k))
    n = noise(a / 11, b * 1.1, c.k) * 1.3 + noise(a / 5, b * 2.3, c.k + 9) * .6
    return 3 + n - 1.1 * (noise(a / 15, b * 1.7, c.k + 21) > .62)


def _metal(c):
    """Turned or drawn metal: a hard highlight, a dark core and reflected light, running along the part."""
    s = c.s if not c.end else np.hypot((c.u + .5) / c.w - .35, (c.v + .5) / c.h - .35)
    v = 2.7 + 2.9 * _bump(s, .27, .15) - 1.3 * _bump(s, .68, .2) + .5 * (s > .93)
    return v + .45 * noise(c.along / 7, c.across * 2.6, c.k)


def _plate(c):
    """Sheet metal: broad diagonal reflections instead of a round highlight."""
    d = (c.u + c.v * 1.4) / 9
    return 3.1 + 1.1 * np.sin(d + 1.2 * noise(c.X / 9, c.Y / 9, c.Z / 9 + c.k)) + .3 * noise(c.along / 6, c.across * 3, c.k)


def _paint(c):
    """Old gloss paint on wood or iron: calm, a few long reflections."""
    return 3.3 + .75 * noise(c.along / 13, c.across / 3.2, c.k) + .35 * noise(c.along / 5, c.across * 1.5, c.k + 3)


def _cloth(c):
    f = noise(c.across / 2.6, c.along / 16, c.k) * 1.5 + noise(c.across / 1.2, c.along / 9, c.k + 5) * .5
    return 3 + f + .13 * ((c.iu + c.iv) % 2 - .5)


def _flatcloth(c): return 3.3 + .8 * noise(c.X / 5, c.Y / 5, c.Z / 5 + c.k) + .3 * ((c.iu + c.iv) % 2 - .5)


def _leather(c):
    n = noise(c.X / 2.2, c.Y / 2.2, c.Z / 2.2 + c.k)
    return 3.1 + .75 * n + .5 * noise(c.X / 6, c.Y / 6, c.Z / 6 + c.k) - .7 * (noise(c.X * .9, c.Y * .9, c.Z * .9 + 13) > .62)


def _plaster(c): return 4.2 + .9 * noise(c.X / 6, c.Y / 6, c.Z / 6 + c.k) - .9 * (noise(c.X / 1.6, c.Y / 1.6, c.Z / 1.6 + 30) > .72)


def _glaze(c):
    """Enamel and china: almost flat, one soft window reflection."""
    s, t = (c.u + .5) / c.w, (c.v + .5) / c.h
    return 4.1 + .5 * noise(c.X / 7, c.Y / 7, c.Z / 7 + c.k) + 1.3 * _bump(s, .28, .14) * (t < .62) - .9 * _bump(s, .9, .2)


def _smooth(c): return 3.2 + .8 * noise(c.X / 4, c.Y / 4, c.Z / 4 + c.k)


def _wicker(c):
    q = (c.iu // 3 + c.iv // 2) % 2; e = np.where(q == 0, c.iv % 2, c.iu % 3)
    return 3.2 + np.where(q == 0, .9 - 1.5 * e, 1.1 - 1.2 * e) + .4 * noise(c.X / 3, c.Y / 3, c.Z / 3)


def _tile4(c, T):
    """Staggered 4 x 4 cells."""
    r = c.iv // 4; return np.array(T)[c.iv % 4, (c.iu + 2 * (r % 2)) % 4]


def _scales(c):
    return 3 + .8 * _tile4(c, [[.3, .7, .7, .3], [0, .4, .4, 0], [-.7, .1, .1, -.7], [-1, -.6, -.6, -1]]) + 1.5 * noise(c.X / 6, c.Y / 6, c.Z / 6 + c.k)


def _feather(c):
    return 3.5 + _tile4(c, [[.3, .5, .5, .3], [-.1, .4, .4, -.1], [-.9, .2, .2, -.9], [0, -.8, -.8, 0]]) + .8 * noise(c.X / 5, c.Y / 5, c.Z / 5 + c.k)


def _fur(c):
    n = noise(c.across * 1.1, c.along / 3.2, c.k) * .9 + noise(c.across / 3, c.along / 6, c.k + 4) * .9
    return 3.4 + n


def _straw(c):
    return 3.2 + .9 * noise(c.along / 6, c.across * 1.9, c.k) + np.where((c.iv + c.iu // 4) % 3 == 0, -.9, .25)


BRASS, GOLD, SILVER, IRON, STEEL, COPPER = (Mat(k, _metal, .7) for k in 'brass gold silver iron steel copper'.split())
BRASSP, GOLDP, SILVERP, IRONP, RUST = (Mat(k, _plate, .9) for k in 'brass gold silver iron rust'.split())
WALNUT, MAHOGANY, OAK, PINE, EBONY = (Mat(k, _wood, .9) for k in 'walnut mahogany oak pine black'.split())
LEATHER, BLEATHER = Mat('leather', _leather, .9), Mat('black', _leather, .9)
WHITE, LINEN, RED, CRIMSON, BLACK, BLUE, SKY, GREEN, YELLOW, PINK, GREY, ORANGE = (
    Mat(k, _cloth, .5) for k in 'white linen red crimson black blue sky green yellow pink grey orange'.split())
PLASTER, IVORY, PAPER, SKIN = Mat('plaster', _plaster, .7), Mat('ivory', _smooth, .7), Mat('paper', _flatcloth, .5), Mat('skin', _smooth, .4)
ENAMEL, WICKER, STRAW, HAIR = Mat('enamel', _glaze, .7), Mat('wicker', _wicker, .3), Mat('straw', _straw, .5), Mat('hair', _fur, .4)
PAINTW, PAINTB, PAINTR, PAINTG, PAINTY = (Mat(k, _plate, .9) for k in 'enamel blue red green yellow'.split())


def _round(mat, i, o):
    """The same material on a cylinder: light and dark follow the direction a side looks, rims only at the two ends."""
    def fn(c):
        az = math.atan2(c.N[o[0]], c.N[o[1]]); t = c.along - c.along.min(); z = t.max()
        if mat.fn is _metal: v = 2.9 + 2.1 * math.cos(2 * (az + .62)) + .4 * noise(c.along / 7, c.across * 2.6, c.k)
        else: v = mat.fn(c) + .55 * math.cos(2 * (az + .62))
        return v + (mat.edge * ((t > z - .3) * 1. - .9 * (t < .3)) if z > 1.2 else 0)
    return Mat(mat.ramp, fn, 0, mat.lift)


def _cap(mat, p, r, o):
    """End of a cylinder: rings round its centre, the outermost lit."""
    def fn(c):
        q = np.hypot(c.W[..., o[0]] - p[o[0]], c.W[..., o[1]] - p[o[1]]) / r
        g = .9 * np.sin(q * r * 2.4) if mat.fn is _wood else .5 * noise(c.W[..., o[0]] / 3, c.W[..., o[1]] / 3, c.k)
        if mat.fn in (_metal, _plate): g = 1.25 * np.cos(2 * np.arctan2(c.W[..., o[0]] - p[o[0]], c.W[..., o[1]] - p[o[1]]) + 1.3) + .25 * np.sin(q * r * 4)   # turned metal
        return 3.2 + g + (.9 * (q > 1 - .55 / r) - .5 * ((q > 1 - 1.2 / r) & (q <= 1 - .55 / r)) if r > 1.4 else .4)
    return Mat(mat.ramp, fn, 0, mat.lift)


def flat(color, a=255):
    """One plain colour, for parts a pixel or two big."""
    r = np.tile(np.array([int(color[i:i + 2], 16) for i in (0, 2, 4)] + [a], np.uint8), (7, 1))
    return Mat(r, lambda c: 3, 0)


# ------------------------------------------------------------------ the model being built
def _corners(f, a, b):
    p, u, v, _ = models._face(f, a, b); p, u, v = (np.array(q, float) for q in (p, u, v))
    return [p, p + v, p + u + v, p + u]                                # TL BL BR TR


_NORM = {'down': (0, -1, 0), 'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0)}
_UV = [(0, 0), (0, 1), (1, 1), (1, 0)]


def _face_of(n): return max(_NORM, key=lambda k: np.dot(_NORM[k], n))


class M:
    """A model under construction. Design space: x, z centred on 0, y = 0 is the floor, one unit = one pixel (1/16 block)."""
    def __init__(self, name, d=2):
        self.name, self.d, self.el, self.refs, self.k = name, d, [], {}, zlib.crc32(name.encode()) % 61

    def box(self, a, b, mat, rot=None, faces=ALL, paint=None, light=0, grain=None, d=None, edge=None, lift=0., k=None, cut=0):
        """Box from a to b. rot = (axis, any multiple of 22.5 degrees, pivot). paint = {face: picture or (animated ref, uv) or material}.
        grain: axis the pattern runs along (default: the longest side). cut: texels removed from the corners of thin sheets."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); s = b - a; d = d or self.d
        g = 'xyz'.index(grain) if grain else int(np.argmax(s)); paint = paint or {}
        if 'all' in paint: paint = {**{f: paint['all'] for f in ALL.split()}, **paint}
        if 'sides' in paint: paint = {**{f: paint['sides'] for f in 'north south west east'.split()}, **paint}
        e = {'a': a, 'b': b, 'rot': None, 'f': {}, 'light': light, 'g': len(self.el)}
        k = self.k + len(self.el) * 3.7 if k is None else k
        for f in faces.split():
            ax = int(np.argmax(np.abs(_NORM[f]))); ua, va = [(2, 1), (0, 2), (0, 1)][ax]
            if s[ua] <= 0 or s[va] <= 0: continue
            t = paint.get(f, mat)
            if isinstance(t, tuple): e['f'][f] = (t[0], [(t[1][0] + p * (t[1][2] - t[1][0]), t[1][1] + q * (t[1][3] - t[1][1])) for p, q in _UV]); continue
            if isinstance(t, Mat):
                w, h = max(1, round(s[ua] * d)), max(1, round(s[va] * d)); iv, iu = np.mgrid[0:h, 0:w]
                TL, BL, _, TR = _corners(f, a, b); P = TL + (iu + .5)[..., None] / w * (TR - TL) + (iv + .5)[..., None] / h * (BL - TL)
                end = ax == g; along = P[..., g] if not end else P[..., ua]; cr = va if (ua == g and not end) else (ua if not end else va)
                oth = 3 - g - cr if not end else g
                sc = ((iv + .5) / h if cr == va else (iu + .5) / w)
                c = NS(w=w, h=h, iu=iu + int(a[ua] * d) % 12, iv=iv, u=iu, v=iv, X=P[..., 0], Y=P[..., 1], Z=P[..., 2], face=f, along=along,
                       across=P[..., cr] + .37 * P[..., oth], s=sc, end=end, k=k, lift=lift, edge=edge, W=self._world(P, rot),
                       N=(models._rot(rot[0], rot[1]) if rot else np.eye(3)) @ np.array(_NORM[f], float))
                t = t(c)
                if cut:
                    m = np.minimum(iu, w - 1 - iu) + np.minimum(iv, h - 1 - iv) < cut; t[m, 3] = 0
            e['f'][f] = (np.asarray(t, np.uint8), list(_UV))
        self.el.append(e)
        if rot: self.turn(len(self.el) - 1, *rot)
        return self

    @staticmethod
    def _world(P, rot):
        if not rot: return P
        o = np.array(rot[2], float); return (P - o) @ models._rot(rot[0], rot[1]).T + o

    # -- moving parts about: everything from element number i on
    def n(self): return len(self.el)

    def shift(self, i, x=0, y=0, z=0):
        t = np.array([x, y, z], float)
        for e in self.el[i:]:
            e['a'], e['b'] = e['a'] + t, e['b'] + t
            if e['rot']: e['rot'] = (*e['rot'][:2], e['rot'][2] + t)
        return self

    def turn(self, i, axis, deg, pivot=(0, 0, 0)):
        """Rotate parts. Any multiple of 90 works; otherwise parts already rotated must share the axis."""
        p = np.array(pivot, float); R = models._rot(axis, deg)
        for e in self.el[i:]:
            if e['rot'] is None: th, q = deg, p
            elif e['rot'][0] == axis:
                q = R @ (e['rot'][2] - p) + p; t = q - e['rot'][2]; e['a'], e['b'], th = e['a'] + t, e['b'] + t, e['rot'][1] + deg
            else:
                ax, th, o = e['rot']; self._quarter(e, axis, round(deg / 90), p); v = models._rot(axis, 90 * round(deg / 90)) @ np.eye(3)['xyz'.index(ax)]
                e['rot'] = ('xyz'[int(np.argmax(np.abs(v)))], th * np.sign(v.sum()), R @ (o - p) + p); continue
            r = round(th / 90); f = th - 90 * r
            self._quarter(e, axis, r, q); e['rot'] = (axis, f, q) if abs(f) > .1 else None
        return self

    @staticmethod
    def _quarter(e, axis, r, p):
        if r % 4 == 0: return
        R = np.rint(models._rot(axis, 90 * r)); c = {f: [R @ (q - p) + p for q in _corners(f, e['a'], e['b'])] for f in e['f']}
        A, B = R @ (e['a'] - p) + p, R @ (e['b'] - p) + p; e['a'], e['b'] = np.minimum(A, B), np.maximum(A, B); M._reface(e, R, c)

    @staticmethod
    def _reface(e, R, c):
        """Hang the pictures on the faces they arrive at, corner by corner."""
        new = {}
        for f, (t, uv) in e['f'].items():
            g = _face_of(R @ np.array(_NORM[f])); n = _corners(g, e['a'], e['b'])
            new[g] = (t, [uv[min(range(4), key=lambda j: np.abs(c[f][j] - q).sum() + 1e-6 * j)] for q in n])
        e['f'] = new

    def mirror(self, i, axis='x', at=0.):
        """Add mirrored copies of everything from element i on, about the plane axis = at."""
        j = 'xyz'.index(axis); R = np.eye(3); R[j, j] = -1; t = np.zeros(3); t[j] = 2 * at
        for o in self.el[i:]:
            e = {**o, 'f': dict(o['f'])}; c = {f: [R @ q + t for q in _corners(f, e['a'], e['b'])] for f in e['f']}
            A, B = R @ e['a'] + t, R @ e['b'] + t; e['a'], e['b'] = np.minimum(A, B), np.maximum(A, B); self._reface(e, R, c)
            if e['rot']: e['rot'] = (e['rot'][0], e['rot'][1] * (1 if e['rot'][0] == axis else -1), R @ e['rot'][2] + t)
            self.el.append(e)
        return self

    def copy(self, i, j=None):
        """Copy the parts i..j; returns the number of the first copy."""
        k = len(self.el); self.el += [{**e, 'f': dict(e['f'])} for e in self.el[i:j]]; return k

    # -- round shapes
    def cyl(self, c, r, y0, y1, mat, n=8, axis='y', cap=True, capmat=None, paint=None, skip='', **kw):
        """Cylinder of n = 8 or 16 sides about `axis`; c = its centre in the two other axes (in x, y, z order). The caps differ in height by a hair, against flicker. skip: hidden sides to leave out."""
        w = r * math.tan(math.pi / n); i = 'xyz'.index(axis); o = [j for j in range(3) if j != i]; q = 0
        first = len(self.el); piv = np.zeros(3); piv[o[0]], piv[o[1]] = c; cm = capmat or _cap(mat, piv, r, o); rm = _round(mat, i, o) if mat.fn else mat
        paint = {**{f: cm for f in _NORM if _NORM[f][i]}, **(paint or {})}
        for t in ([0, 45] if n == 8 else [0, 22.5, 45, -22.5]):
            for m in (0, 1):
                a, b = np.zeros(3), np.zeros(3); s = (r, w) if m == 0 else (w, r); e = .02 * q
                a[i], b[i] = y0 + e, y1 - e; a[o[0]], b[o[0]] = c[0] - s[0], c[0] + s[0]; a[o[1]], b[o[1]] = c[1] - s[1], c[1] + s[1]
                fs = [f for f in _NORM if (_NORM[f][o[m]] or (cap and _NORM[f][i])) and f not in skip]
                self.box(a, b, rm, (axis, t, piv) if t else None, ' '.join(fs), paint=paint, grain=axis, **kw); q += 1
        for e in self.el[first:]: e['g'] = first
        return self

    def ring(self, c, r, t, h, mat, n=8, axis='y', skip=(), **kw):
        """Hoop of n flat pieces: c = centre (x, y, z), r = outer radius, t = wall thickness, h = size along the axis (centred)."""
        i = 'xyz'.index(axis); o = [j for j in range(3) if j != i]; c = np.array(c, float); w = r * math.tan(math.pi / n)
        for q in range(n):
            if q in skip: continue
            a, b = c.copy(), c.copy(); a[i] -= h / 2 - .02 * (q % 2); b[i] += h / 2 - .02 * (q % 2); a[o[0]] -= w; b[o[0]] += w; a[o[1]] += r - t; b[o[1]] += r
            self.box(a, b, mat, (axis, 360 / n * q, c), **kw); self.el[-1]['g'] = self.n() - 1 - q
        return self

    def rod(self, p, axis, deg, length, t, mat, **kw):
        """Straight bar from p, pointing up (+y) and then turned by deg about `axis` ('x' or 'z'); t = thickness or (tx, tz). Returns its far end."""
        t = (t, t) if np.isscalar(t) else t; p = np.array(p, float)
        self.box((p[0] - t[0] / 2, p[1], p[2] - t[1] / 2), (p[0] + t[0] / 2, p[1] + length, p[2] + t[1] / 2), mat, (axis, deg, p) if deg else None, **kw)
        return p + models._rot(axis, deg) @ np.array([0, length, 0])

    def sheet(self, a, b, img, rot=None, both=True, light=0, faces=None):
        """Flat picture (RGBA) without thickness: a and b differ in two axes. Seen from both sides."""
        s = np.abs(np.array(b, float) - a); ax = int(np.argmin(s)); f = ['west east', 'down up', 'north south'][ax]
        i = img[0] if isinstance(img, tuple) else np.asarray(img, np.uint8)
        fl = img if isinstance(img, tuple) else i[:, ::-1] if ax != 1 else i[::-1]
        fr = f.split(); return self.box(a, b, None, rot, faces or f, {fr[1]: img, fr[0]: (img[0], [img[1][j] for j in ((2, 1, 0, 3) if ax != 1 else (0, 3, 2, 1))]) if isinstance(img, tuple) else fl}, light)

    def anim(self, key, frames, ticks):
        """Animated texture from a list of equal square pictures; use the result in paint= as (ref, (0, 0, 1, 1))."""
        rp.texture(f'item/pb_{self.name}_{key}', np.concatenate([np.asarray(f, np.uint8) for f in frames]), frametime=ticks)
        self.refs[key] = f'item/pb_{self.name}_{key}'; return key

    # -- writing
    def bounds(self):
        P = []
        for e in self.el:
            R, o = (models._rot(*e['rot'][:2]), e['rot'][2]) if e['rot'] else (np.eye(3), 0)
            P += [R @ (np.array([x, y, z]) - o) + o for x in (e['a'][0], e['b'][0]) for y in (e['a'][1], e['b'][1]) for z in (e['a'][2], e['b'][2])]
        return np.min(P, 0), np.max(P, 0)

    def done(self, scale=1., rest=False):
        """Centre, pack the pictures, write. scale: for real size. rest: it touches the floor with its lowest point instead of y = 0."""
        lo, hi = self.bounds(); my = (lo[1] + hi[1]) / 2; sh = np.array([8, 8 - my, 8])
        arts, ids = [], {}
        for e in self.el:
            for t, _ in e['f'].values():
                if not isinstance(t, str) and (t.shape, t.tobytes()) not in ids: ids[(t.shape, t.tobytes())] = len(arts); arts.append(t)
        pos, S = _pack([t.shape[:2] for t in arts]); at = np.zeros((S, S, 4), np.uint8); out = []
        for t, (x, y) in zip(arts, pos): at[y:y + t.shape[0], x:x + t.shape[1]] = t
        tex = {'t': f'item/pb_{self.name}', **self.refs}; rp.texture(tex['t'], at)
        for e in self.el:
            z = ((e['g'] * .618) % 1 - .5) * .024; flat_ = e['b'] - e['a'] <= 0             # a hair of difference between boxes, so that faces in one plane never flicker
            A, B = np.clip(e['a'] + sh + np.where(flat_, z, -z), -16, 32), np.clip(e['b'] + sh + z, -16, 32)
            q = {'from': [round(float(v), 4) for v in A], 'to': [round(float(v), 4) for v in B], 'faces': {}}
            for f, (t, uv) in e['f'].items():
                if isinstance(t, str): x, y, w, h, z = 0, 0, 16, 16, 0
                else: (x, y), (h, w) = pos[ids[(t.shape, t.tobytes())]], t.shape[:2]; k = 16 / S; x, y, w, h, z = x * k, y * k, w * k, h * k, .02 * k
                c = [(x + z + u * (w - 2 * z), y + z + v * (h - 2 * z)) for u, v in uv]        # wanted at TL BL BR TR
                us, vs = [p[0] for p in c], [p[1] for p in c]
                for r in range(4):                                                             # find the uv rectangle + rotation that says the same
                    u0, v0 = c[-r % 4]; u1, v1 = c[(2 - r) % 4]
                    d = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
                    if all(abs(d[(j + r) % 4][0] - c[j][0]) + abs(d[(j + r) % 4][1] - c[j][1]) < 1e-6 for j in range(4)): break
                q['faces'][f] = {'uv': [round(v, 4) for v in (u0, v0, u1, v1)], 'texture': '#' + (t if isinstance(t, str) else 't'), **({'rotation': 90 * r} if r else {})}
            if e['rot']: q['rotation'] = {'axis': e['rot'][0], 'angle': float(e['rot'][1]), 'origin': [round(float(v), 4) for v in e['rot'][2] + sh]}
            if e['light']: q['light_emission'] = e['light']
            out.append(q)
        rp.model(self.name, out, tex, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})        # the game turns item displays half round; this turns them back
        BUILT[self.name] = NS(scale=scale, rise=(my - (lo[1] if rest else 0)) / 16, size=tuple(round(float(v), 1) for v in hi - lo), boxes=len(out), tex=S, lo=lo, hi=hi)
        return self


BUILT = {}


def _pack(sizes):
    """Shelf packing into the smallest square of side 16, 32, 64 ..."""
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][0], -sizes[i][1])); S = 16
    while True:
        x = y = sh = 0; pos = [None] * len(sizes)
        for i in order:
            h, w = sizes[i]
            if x + w > S: x, y, sh = 0, y + sh, 0
            if w > S or y + h > S: break
            pos[i] = (x, y); x += w; sh = max(sh, h)
        else: return pos, S
        S *= 2


# ------------------------------------------------------------------ pictures
def rgba(c, a=255): return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)] + [a], np.uint8)


def canvas(w, h, c='000000', a=0):
    i = np.empty((h, w, 4), np.uint8); i[:] = rgba(c, a); return i


def tone(ramp, v):
    """Picture from an array of tones 0..6."""
    r = RAMP[ramp] if isinstance(ramp, str) else ramp; return r[np.clip(np.rint(v), 0, len(r) - 1).astype(int)].copy()


def sprite(rows, pal):
    """Picture from text: every letter is a colour of pal ('d': 'aa3322'), '.' is transparent."""
    i = canvas(max(map(len, rows)), len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal: i[y, x] = rgba(pal[ch])
    return i


def paste(i, s, x, y):
    h, w = s.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(i.shape[1], x + w), min(i.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return i
    p = s[y0 - y:y1 - y, x0 - x:x1 - x]; m = p[..., 3] > 0; i[y0:y1, x0:x1][m] = p[m]; return i


def write(i, x, y, text, color, font='simsun.ttc', size=12, gap=0):
    """Pixel lettering, no smoothing. Returns the x after the last letter."""
    f = font_of(font, size)
    for ch in text:
        im = Image.new('1', (size + 4, size + 6)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((0, 0), ch, font=f, fill=1); m = np.array(im)
        s = canvas(m.shape[1], m.shape[0]); s[m] = rgba(color); paste(i, s, x, y); x += int(round(f.getlength(ch))) + gap
    return x


def _line_of(text, font, size, gap):
    """(ink, row the letters stand on) of one line of Latin letters."""
    if font in ('game', 'mini'):                         # the game's own 5 x 7 letters, or the paintings' 3 x 5; size magnifies them
        if font == 'game': from . import shapes; A = shapes._ascii(); G = [(A[c][0][::2, ::2], A[c][1] // 2 - 1, 7 + shapes._HIGH.get(c, 0) // 2) for c in text]
        else: from . import people; G = [(np.array([[q == '#' for q in r] for r in rows], bool), len(rows[0]), 5 + up) for rows, up in map(people.small, text)]
        H = 16; m = np.zeros((H + 6, sum(w + 1 + gap for _, w, _ in G) + 12), bool); x = 0
        for g, w, up in G: q = g[:H + 6 - (H - up)]; m[H - up:H - up + q.shape[0], x:x + q.shape[1]] |= q; x += w + 1 + gap
        return np.kron(m, np.ones((size, size), bool)), H * size
    f = font_of(font, size); ref = 'I ÁOg  '; n0, n1 = int(f.getlength('I ')), int(f.getlength(ref)) - size // 5; out = np.zeros((size * 3, int(f.getlength(text)) + gap * len(text) + 2 * size), bool)
    for n, t in enumerate(text if gap else [text]):      # the letters before it keep every line at the same height: alone, one with an O would sit a row higher
        im = Image.new('1', (n1 + int(f.getlength(t)) + 2 * size, size * 3)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((0, size), ref + t, font=f, fill=1); a = np.array(im); H = int(np.nonzero(a[:, :n0].any(1))[0][-1]) + 1; a = a[:, n1:]
        x = round(f.getlength(text[:n])) + n * gap; a = a[:, :out.shape[1] - x]; out[:, x:x + a.shape[1]] |= a
    return out, H


def latin(i, x, y, text, color, font='ROCKB.TTF', size=12, shade=None, at='l', gap=0, deep=1):
    """A line of Spanish set as one piece, no smoothing. y: the row under the letters; accents rise above the capitals by themselves. at: x is the left end of
    the ink, its middle ('m') or its right end ('r'); x None: the middle of the picture. shade: colour of the letters' thickness, deep dots to the lower right. Returns (left, right)."""
    m, H = _line_of(text, font, size, gap); c = np.nonzero(m.any(0))[0]; r = np.nonzero(m.any(1))[0]; m = m[r[0]:r[-1] + 1, c[0]:c[-1] + 1]; w = m.shape[1]
    if x is None: x, at = i.shape[1] / 2, 'm'
    x = int(math.floor(x - (w / 2 if at == 'm' else w if at == 'r' else 0) + .5)); y += int(r[0]) - H
    for dx, dy, col in [*((n - a, n, shade) for n in range(deep if shade else 0, 0, -1) for a in (0, 1)), (0, 0, color)]: s = canvas(w, m.shape[0]); s[m] = rgba(col); paste(i, s, x + dx, y + dy)
    return x, x + w


_DIGITS = {'0': ('###', '#.#', '#.#', '#.#', '###'), '1': ('.#.', '##.', '.#.', '.#.', '###'), '2': ('###', '..#', '###', '#..', '###'), '3': ('###', '..#', '.##', '..#', '###'),
           '4': ('#.#', '#.#', '###', '..#', '..#'), '5': ('###', '#..', '###', '..#', '###'), '6': ('###', '#..', '###', '#.#', '###'), '7': ('###', '..#', '.#.', '.#.', '.#.'),
           '8': ('###', '#.#', '###', '#.#', '###'), '9': ('###', '#.#', '###', '..#', '###')}


def digits(i, x, y, text, color):
    for ch in text: paste(i, sprite(_DIGITS[ch], {'#': color}), x, y); x += 4
    return i


def line(i, x0, y0, x1, y1, color, w=1):
    c = rgba(color) if isinstance(color, str) else color; n = int(max(abs(x1 - x0), abs(y1 - y0), 1) * 2)
    for t in np.linspace(0, 1, n + 1):
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; X, Y = int(np.floor(x - (w - 1) / 2 + .5)), int(np.floor(y - (w - 1) / 2 + .5))
        i[max(0, Y):max(0, Y + w), max(0, X):max(0, X + w)] = c
    return i


def disc(i, cx, cy, rx, ry, color):
    yy, xx = np.mgrid[0:i.shape[0], 0:i.shape[1]]; m = ((xx + .5 - cx) / rx) ** 2 + ((yy + .5 - cy) / ry) ** 2 <= 1
    i[m] = rgba(color) if isinstance(color, str) else color[m] if color.ndim == 3 else color; return i


# ================================================================== war
def _rifle(m, bayonet=True):
    """Bolt-action rifle standing on its butt at the origin, barrel up, trigger side to +z; 40 px long."""
    i = m.n(); W, S = WALNUT, IRON
    m.box((-1, 0, -1.3), (1, .6, 3.2), STEEL).box((-1, .6, -1.2), (1, 8, 3.1), W, grain='y').box((-.95, 8, -1.2), (.95, 11, 2.3), W, grain='y')
    m.box((-.9, 11, -1.1), (.9, 15, 1.2), W, grain='y').box((-.95, 15, -.5), (.95, 31, 1.2), W, grain='y')
    m.box((-.8, 13.5, -1.5), (.8, 20, -.5), S, grain='y').box((-.45, 20, -1.4), (.45, 39.6, -.5), S, grain='y')
    m.box((-.4, 12.6, 1.2), (.4, 15.6, 2.2), S, grain='y', paint={f: flat('1d2028') for f in ('west', 'east')}).box((-.7, 15.6, 1.2), (.7, 18.4, 2), S)
    m.box((.8, 16.4, -1.3), (2.6, 17.1, -.7), STEEL).box((2.3, 16.1, -1.6), (3.2, 17.4, -.4), STEEL)
    for y in (23, 29.6): m.box((-1.1, y, -1.6), (1.1, y + 1, 1.4), STEEL)
    m.box((-.2, 38.2, -2.1), (.2, 39.2, -1.4), S).box((-.3, 4, 1.8 + 1.4), (.3, 5, 3.8), STEEL)
    m.box((-.5, 4.6, 3.3), (.5, 19.4, 3.6), LEATHER, grain='y'); m.rod((0, 19.3, 3.45), 'x', -22.5, 4.9, (1, .3), LEATHER)
    if bayonet: m.box((-.25, 38.5, -.4), (.25, 48.5, .3), STEEL, grain='y').box((-.5, 37.5, -.6), (.5, 38.7, .5), BRASS)
    return i


def rifles_stack():
    """Four army rifles piled in a pyramid, muzzles crossed, two cartridge belts on the ground beside them; stands on the floor."""
    m = M('rifles_stack')
    i = _rifle(m, False); m.shift(i, x=1.3, z=14.2); m.turn(i, 'x', -22.5, (0, 0, 14.2)); j = m.n()
    for q in (90, 180, 270): k = m.copy(i, j); m.turn(k, 'y', q)
    b = _belt(m, 6); m.shift(b, -7, .1, 6); b = _belt(m, 4); m.turn(b, 'y', 90); m.shift(b, 5, .1, -4)
    return m.done(.5)


def _belt(m, n):
    """Leather cartridge belt lying flat along x from 0: n loops with brass rounds."""
    i = m.n(); m.box((-1.5, 0, 0), (n * 1.5 + 1, .5, 3), LEATHER, grain='x')
    for q in range(n): m.box((q * 1.5, .5, .5), (q * 1.5 + .9, 1.2, 3.4), BRASS, grain='z', paint={'south': flat('cf7a47')})
    return i


def sabre():
    """Cavalry sabre with a curved blade and brass knuckle bow, seen flat from the south, point to the east; hang it on a wall or lay it down with pitch=90."""
    m = M('sabre')
    def blade(c):
        r = [4.6, 3.2, 2.4, 1.6, 3.4, 5.6] if c.h > 5 else [4.6, 3, 1.8, 3.4, 5.6]
        return np.array(r)[np.minimum((c.v / c.h * len(r)).astype(int), len(r) - 1)] + .5 * noise(c.X / 11, 0)
    B = Mat('steel', blade, 0)
    f = lambda x: 9.3 + .0023 * (x + 13) ** 2
    for q in range(17):
        x = -13 + 2 * q; w = 1.5 if q < 10 else 1.25; y = round(f(x + 1) * 2) / 2; m.box((x, y - w, -.32), (x + 2, y + w, .32), B, paint={'up': flat('8e98a3'), 'down': flat('d3dadf'), 'west': flat('8e98a3'), 'east': flat('8e98a3')})
    y = f(22); m.box((21, y - .4, -.3), (22.4, y + 1.1, .3), B).box((22.4, y + .3, -.25), (23.6, y + 1.1, .25), STEEL)
    k = m.n()
    m.box((-14, 5.6, -2.3), (-13, 13.2, 2.3), BRASSP).box((-14.3, 7.2, -1.1), (-12.6, 11.6, 1.1), BRASS)
    m.box((-15.4, 7.8, -.95), (-14, 11, .95), BLEATHER)
    for q in range(5): m.box((-16.2 - 1.6 * q, 7.75 + .14 * q, -1), (-15 - 1.6 * q, 10.95 + .1 * q, 1), BLEATHER).box((-16.6 - 1.6 * q, 7.6 + .14 * q, -1.1), (-16.2 - 1.6 * q, 11.05 + .1 * q, 1.1), GOLD)
    m.box((-24, 8, -1.3), (-22.4, 11.8, 1.3), BRASS).box((-23.6, 11.8, -.8), (-22.6, 12.4, .8), BRASS)
    m.rod((-13.6, 5.9, 0), 'z', 90 + 22.5, 3.4, (.9, 1.5), BRASS); m.box((-22.2, 4.1, -.75), (-16.6, 5, .75), BRASS); m.rod((-22, 4.6, 0), 'z', 22.5, 4.2, (.9, 1.5), BRASS)
    m.box((-22.6, 1.6, -.25), (-22, 8, .25), RED).box((-23.1, -.6, -.7), (-21.5, 1.8, .7), GOLD).box((-23.4, -3.4, -.9), (-21.2, -.6, .9), Mat('red', _fur, .5))
    return m.done(.42)


def machine_gun_tripod():
    """Water-cooled machine gun on its tripod, muzzle to the south, belt feeding from an ammunition box on the left, spent cases below."""
    m = M('machine_gun_tripod'); G, D = Mat('olive', _plate, .8), IRON
    m.cyl((0, 17), 2.9, 1, 17, Mat('olive', _wood, .8), axis='z'); m.cyl((0, 17), 3.15, 16.4, 18, BRASS, axis='z'); m.cyl((0, 17), 3.15, -.2, 1.4, BRASS, axis='z')
    m.box((-.8, 16.2, 18), (.8, 17.8, 22.4), D, grain='z').box((-1.2, 15.8, 22), (1.2, 18.2, 23.4), D)
    m.box((-2.3, 13.6, -13), (2.3, 19.4, 0), D, grain='z').box((-2.6, 19.4, -12), (2.6, 20.2, -1), IRONP).box((-2.7, 14.6, -8), (2.7, 17.8, -5.2), IRONP)
    m.box((-.4, 20.2, -10.4), (.4, 23.4, -9.8), STEEL).box((-1.1, 22.6, -10.5), (1.1, 23.6, -9.7), D).box((-.3, 20, 15.6), (.3, 22, 16.2), D)
    m.box((-.7, 13, -15.2), (.7, 14.2, -13), D).box((-2.2, 14, -14.2), (2.2, 15, -13.2), BRASS)
    for x in (-2, 2): m.cyl((x, -14.6), .7, 14, 19, WALNUT)
    m.box((-2.8, 18.4, -15.2), (2.8, 19.4, -14), D).box((2.3, 16.4, -9.4), (3.8, 17.2, -8.6), STEEL).box((3.5, 16, -9.7), (4.4, 17.6, -8.3), BRASS)
    m.cyl((0, -2), 1.9, 10.6, 13.6, D); m.cyl((0, -2), 2.6, 9.6, 10.8, IRONP)
    for s in (-1, 1):
        e = m.rod((s * 1.2, 10.6, -.6), 'z', -s * 135, 13.4, (1.6, 1.5), D); m.box((e[0] - 1.6, 0, -2.2), (e[0] + 1.6, .9, 1), IRONP)
        m.rod((s * 5.4, 6.2, -.6), 'z', s * 90, 5.4, .7, STEEL)
    e = m.rod((0, 10.8, -3), 'x', -135, 14, 1.7, D); m.box((-2, 0, e[2] - 1), (2, .9, e[2] + 1.6), IRONP)
    m.rod((0, 6.4, -.6), 'x', -90, 7, .8, STEEL)
    m.box((-11.4, 0, -9.6), (-5.6, 7, -3.4), G).box((-11.7, 6.2, -9.9), (-5.3, 7.2, -9), G).box((-11.6, 2.4, -3.5), (-5.4, 3.4, -3.3), STEEL).box((-9.4, 7.2, -9.7), (-7.6, 7.7, -9.1), LEATHER)
    belt = canvas(5, 40)
    for y in range(40): belt[y] = [rgba('cf7a47'), rgba('d2a03f'), rgba('ecc765'), rgba('b0792a'), rgba('82561f')] if y % 3 else rgba('d8bf9a')
    m.box((-8, 7, -7.8), (-7.5, 11, -5.4), LINEN, paint={'west': belt[:8].repeat(1, 1), 'east': belt[:8]})
    m.rod((-7.75, 10.8, -6.6), 'z', -45, 7.8, (.5, 2.4), LINEN, paint={'west': belt[:16], 'east': belt[:16]})
    m.box((2.5, 14.6, -7.6), (6.2, 15.1, -5.6), LINEN, paint={'up': belt[:7].transpose(1, 0, 2)})
    m.rod((0, 14.6, 4), 'z', 180 - 45, 9, .9, Mat('black', _smooth, .3)); m.box((5.6, 0, 1.2), (10.4, 7.4, 6), G).cyl((8, 3.6), 1, 7.4, 8.2, BRASS)
    m.box((6, 7.4, 3.6), (6.9, 9, 4.5), Mat('black', _smooth, .3))
    for x, z, a in ((4, -8, 0), (6.4, -10.5, 45), (3, -12, -22.5), (7.6, -6.4, 22.5)): m.box((x, 0, z), (x + .7, .7, z + 2.4), BRASS, ('y', a, (x, 0, z)), grain='z')
    return m.done(.5)


# ================================================================== games and paper
def chess_board():
    """Chess board in the middle of a game (the end of Anderssen's Immortal Game), ivory against ebony; white plays from the south."""
    m = M('chess_board'); Q = 3
    top = canvas(48, 48)
    for y in range(8):
        for x in range(8):
            v = 2.9 + noise(np.arange(6)[None] / 7 + x * 3, np.arange(6)[:, None] * 1.0 + y * 5) + .3; top[y * 6:y * 6 + 6, x * 6:x * 6 + 6] = tone('pine' if (x + y) % 2 == 0 else 'walnut', v + (0 if (x + y) % 2 == 0 else -.3))
    m.box((-12, 1.6, -12), (12, 2, 12), WALNUT, faces='up', paint={'up': top}); m.box((-13.4, 0, -13.4), (13.4, 1.7, 13.4), MAHOGANY, faces='down north south west east')
    for s in (-1, 1): m.box((-13.4, 1.7, s * 12.7 - .7), (13.4, 2.2, s * 12.7 + .7), MAHOGANY, faces='up north south').box((s * 12.7 - .7, 1.7, -12), (s * 12.7 + .7, 2.2, 12), MAHOGANY, faces='up west east')
    m.box((-1.2, .6, 13.4), (1.2, 1.3, 13.6), BRASS)
    W, B = Mat('ivory', _smooth, .9, .6), Mat('mahogany', _smooth, .9, -1.2)
    for r, row in enumerate('r1bk3r p2pBpNp n4n2 1p1NP2P 6P1 3P4 P1P1K3 q5b1'.split()):
        f = 0
        for ch in row:
            if ch.isdigit(): f += int(ch); continue
            x, z, T, t = (f - 3.5) * Q, (r - 3.5) * Q, W if ch.isupper() else B, ch.lower(); f += 1
            h = {'p': 2, 'r': 2.4, 'n': 2, 'b': 3.2, 'q': 4.1, 'k': 4.3}[t]; w = .75 if t == 'p' else .95
            m.box((x - w, 2, z - w), (x + w, 2.6, z + w), T)
            if t == 'p': m.box((x - .45, 2.6, z - .45), (x + .45, 4.3, z + .45), T, grain='y')
            elif t == 'r': m.box((x - .55, 2.6, z - .55), (x + .55, 4.4, z + .55), T, grain='y').box((x - .85, 4.4, z - .85), (x + .85, 5.4, z + .85), T)
            elif t == 'n': m.box((x - .5, 2.6, z - .7), (x + .5, 5, z + .6), T, grain='y').box((x - .45, 4.2, z + (.4 if T is B else -1.4)), (x + .45, 5.4, z + (1.4 if T is B else -.4)), T)
            elif t == 'b': m.box((x - .5, 2.6, z - .5), (x + .5, 5.2, z + .5), T, grain='y').box((x - .3, 5.2, z - .3), (x + .3, 6.1, z + .3), T)
            else:
                m.box((x - .6, 2.6, z - .6), (x + .6, 5.9, z + .6), T, grain='y').box((x - .85, 5.9, z - .85), (x + .85, 6.8, z + .85), T)
                m.box((x - .2, 6.8, z - .2), (x + .2, 8.2, z + .2), GOLD) if t == 'k' else m.box((x - .35, 6.8, z - .35), (x + .35, 7.5, z + .35), T)
    return m.done(.3)


def _domino(a, b):
    """Face of a domino, 9 x 18 dots, a above b."""
    i = tone('ivory', 4.6 + .5 * noise(np.arange(9)[None] / 4 + a, np.arange(18)[:, None] / 4 + b)); i[0] = i[:, 0] = RAMP['ivory'][6]; i[-1] = i[:, -1] = RAMP['ivory'][2]
    P = {0: '', 1: 'c', 2: 'ai', 3: 'aci', 4: 'agxi', 5: 'agcxi', 6: 'agxibh'}; at = {'a': (2, 2), 'x': (6, 2), 'c': (4, 4), 'g': (2, 6), 'i': (6, 6), 'b': (2, 4), 'h': (6, 4)}
    i[8:10, 1:-1] = RAMP['ivory'][1]; i[8, 1:-1] = RAMP['brass'][4]
    for n, y in ((a, 0), (b, 9)):
        for q in P[n]: X, Y = at[q]; i[y + Y - (y > 0) + 0, X] = rgba('14101c')
    return i


def dominoes():
    """A game of ivory dominoes: the chain on the table, two hands standing on edge, sleeping tiles and the box. The south player's tiles show their faces."""
    m = M('dominoes'); E = Mat('ivory', _smooth, .6, .5); back = tone('black', 2.4 + .8 * noise(np.arange(9)[None] / 5, np.arange(18)[:, None] / 5)); back[1, 1:-1] = back[-2, 1:-1] = back[1:-1, 1] = back[1:-1, -2] = RAMP['black'][4]; back[8:10, 4:5] = RAMP['brass'][5]
    def tile(x, z, a, b, along, turn=0, face=True, y=0):
        """Lying tile with its centre at x, z. along 'x': a on the west; 'z': a on the north."""
        f = _domino(a, b) if face else back; i = m.n(); s = (1.42, 2.92)
        m.box((x - s[0], y, z - s[1]), (x + s[0], y + .55, z + s[1]), EBONY, grain='z', paint={'up': back if not face else f}, faces='down north south west east' if face else ALL)
        if face: m.box((x - s[0], y + .55, z - s[1]), (x + s[0], y + 1.15, z + s[1]), E, grain='z', paint={'up': f}, faces='up north south west east')
        if along == 'x': m.turn(i, 'y', 90, (x, 0, z))
        if turn: m.turn(i, 'y', turn, (x, 0, z))
    tile(-11, -1, 3, 6, 'x'); tile(-6.5, -1, 6, 6, 'z'); tile(-2, -1, 6, 4, 'x'); tile(2.5, -1, 4, 4, 'z'); tile(7, -1, 4, 1, 'x'); tile(11.5, .5, 1, 5, 'z'); tile(10, 5, 2, 5, 'x'); tile(4, 5, 0, 2, 'x'); tile(-2, 5, 5, 0, 'x')
    for q, (a, b) in enumerate(((3, 2), (6, 1), (0, 0), (5, 5))):
        x = -5 + 3.05 * q; m.box((x - 1.42, 0, 11), (x + 1.42, 5.84, 11.6), E, grain='y', paint={'south': _domino(a, b)}, faces='up south west east').box((x - 1.42, 0, 10.45), (x + 1.42, 5.84, 11), EBONY, grain='y', faces='up north west east')
    for q in range(5):
        x = -6 + 3.05 * q; m.box((x - 1.42, 0, -11.6), (x + 1.42, 5.84, -11), EBONY, grain='y', paint={'south': back}, faces='up south west east').box((x - 1.42, 0, -12.15), (x + 1.42, 5.84, -11.6), E, grain='y', faces='up north west east', paint={'north': _domino((q * 2 + 1) % 7, (q * 3) % 7)})
    tile(-12, 9, 0, 0, 'z', 22.5, False); tile(-9.2, 12, 0, 0, 'z', -45, False); tile(-13, 13.6, 0, 0, 'x', 22.5, False)
    m.box((9.4, 0, 9), (14.4, .6, 18), MAHOGANY).box((9.4, .6, 9), (10, 2.4, 18), MAHOGANY).box((13.8, .6, 9), (14.4, 2.4, 18), MAHOGANY).box((10, .6, 9), (13.8, 2.4, 9.6), MAHOGANY).box((10, .6, 17.4), (13.8, 2.4, 18), MAHOGANY)
    m.box((10, 1.9, 12.8), (13.8, 2.6, 19.8), MAHOGANY, paint={'up': _lid(8, 14)})
    return m.done(.25)


def _lid(w, h):
    i = tone('mahogany', 3 + noise(np.arange(w)[None] * 1.1, np.arange(h)[:, None] / 9)); i[2:4, 2:-2] = RAMP['brass'][4]; i[h // 2:h // 2 + 3, w // 2 - 1:w // 2 + 1] = RAMP['brass'][5]; return i


def _pips(i, s, n, x0=3, x1=21, y0=6, y1=30):
    """n copies of a small picture spread over a card like suit marks."""
    P = {1: [(1, 1)], 2: [(1, 0), (1, 2)], 3: [(1, 0), (1, 1), (1, 2)], 4: [(0, 0), (2, 0), (0, 2), (2, 2)], 5: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)],
         6: [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2)], 7: [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2), (1, .5)]}[n]; h, w = s.shape[:2]
    for a, b in P: paste(i, s, int(round(x0 + (x1 - x0 - w) * a / 2)), int(round(y0 + (y1 - y0 - h) * b / 2)))
    return i


COIN = sprite(['..ooo..', '.oyyyo.', 'oyroryo', 'oyoyoyo', 'oyroryo', '.oyyyo.', '..ooo..'], dict(o='b0792a', y='fdcf47', r='c93c33'))
CUP = sprite(['ooooooo', 'oyyyrro', '.oyyro.', '.oyyro.', '..oro..', '..oyo..', '.oyrro.'], dict(o='8e4d10', y='fdcf47', r='c93c33'))
SWORD = sprite(['.b.', '.w.', 'bwb', 'bwb', 'bwb', 'bwb', 'yyy', '.r.', '.y.'], dict(b='4884be', w='c9e2ef', y='c27a17', r='a82429'))
CLUB = sprite(['.gg.', 'gGGg', 'gGLg', 'rGGg', 'gGg.', 'gGr.', 'gGg.', '.g..'], dict(g='235636', G='53904f', L='b0cd85', r='c93c33'))


def _card(n, suit):
    """Spanish playing card, 24 x 36 dots: n 1-7, or 10 page, 11 horseman, 12 king."""
    i = canvas(24, 36, 'f6ecd6', 255); i[0] = i[-1] = rgba('d8bf9a'); i[:, 0] = i[:, -1] = rgba('d8bf9a'); s = [COIN, CUP, SWORD, CLUB]['ocsb'.index(suit)]
    i[2, 2:-2] = i[-3, 2:-2] = rgba('3060a1'); i[2:-2, 2] = i[2:-2, -3] = rgba('3060a1')
    for q in range(' cs'.count(suit) * (1 if suit == 'c' else 2) + (3 if suit == 'b' else 0)): i[2, 9 + 2 * q] = i[-3, 9 + 2 * q] = rgba('f6ecd6')
    if n == 1: paste(i, np.kron(s, np.ones((2, 2, 1), np.uint8)) if suit != 's' else np.kron(s, np.ones((3, 3, 1), np.uint8)), 12 - s.shape[1] * (2 if suit != 's' else 3) // 2, 18 - s.shape[0] * (2 if suit != 's' else 3) // 2)
    elif n < 8: _pips(i, s, n)
    else:
        robe, dark = {'o': ('c93c33', '7f1624'), 'c': ('4884be', '22427d'), 's': ('53904f', '235636'), 'b': ('8a3aa0', '4f1f66')}[suit]
        for y in range(15, 33): w = 3 + (y - 15) // 4; i[y, 12 - w:12 + w] = rgba(robe); i[y, 12 + w - 2:12 + w] = rgba(dark); i[y, 11:13] = rgba('fdcf47')
        i[9:15, 9:15] = rgba('ecc4a2'); i[9:15, 14] = rgba('a56b4d'); i[11, 10] = i[11, 12] = rgba('21161a'); i[13:16, 10:14] = rgba('6f5440') if n == 12 else i[13:16, 10:14]
        i[15:17, 7:17] = rgba('fafaf9'); i[7:9, 8:16] = rgba('fdcf47') if n == 12 else rgba(dark)
        if n == 12: i[5:7, 8:16:3] = rgba('ffe98a'); i[5:7, 15] = rgba('c27a17')
        if n == 11: i[24:31, 4:20] = rgba('eef1f4'); i[20:26, 17:21] = rgba('eef1f4'); i[21, 19] = rgba('21161a'); i[30:33, 5:7] = i[30:33, 16:18] = rgba('a3aec6')
        paste(i, s, 4, 8 if suit != 's' else 6)
    return i


def _card_back():
    i = canvas(24, 36, 'f6ecd6', 255); yy, xx = np.mgrid[0:36, 0:24]; m = (xx > 1) & (xx < 22) & (yy > 1) & (yy < 34)
    i[m] = rgba('932533'); i[m & ((xx + yy) % 4 == 0)] = rgba('e0603f'); i[m & ((xx - yy) % 4 == 0)] = rgba('570e20'); i[m & ((xx + yy) % 8 == 0) & ((xx - yy) % 8 == 0)] = rgba('fdcf47'); return i


def playing_cards():
    """Pilar Ternera's Spanish cards laid out in a cross on a small fringed cloth, the pack beside them. Lies on a table."""
    m = M('playing_cards'); cl = tone('crimson', 2.6 + .5 * noise(np.arange(60)[None] / 9, np.arange(60)[:, None] / 9) + .35 * ((np.arange(60)[None] + np.arange(60)[:, None]) % 2))
    yy, xx = np.mgrid[0:60, 0:60]; q = np.minimum.reduce([xx, yy, 59 - xx, 59 - yy]); cl[q == 3] = RAMP['gold'][4]; cl[(q == 5) & ((xx + yy) % 3 > 0)] = RAMP['gold'][3]; cl[(q == 8) & ((xx + yy) % 6 == 0)] = RAMP['gold'][5]
    m.box((-15, 0, -15), (15, .3, 15), CRIMSON, paint={'up': cl})
    fr = canvas(60, 5)
    for x in range(60): fr[:3 + (x * 7 % 3), x] = RAMP['gold'][3 + (x % 2)] if x % 3 else 0
    for k in range(4): j = m.n(); m.sheet((-15, .15, 15), (15, .15, 17.4), fr); m.turn(j, 'y', 90 * k)
    back = _card_back(); C = Mat('ivory', _smooth, .3, .5)
    def card(x, z, img, a=0, y=.3): i = m.n(); m.box((x - 3, y, z - 4.5), (x + 3, y + .22, z + 4.5), C, faces='up north south west east', paint={'up': img}); m.turn(i, 'y', a, (x, 0, z)) if a else None
    card(-4, 0, _card(12, 's')); card(-4, 0, _card(1, 'o'), 90, .56); card(-4, -9.8, _card(3, 'b')); card(-4, 9.8, _card(7, 'c')); card(-11, 0, _card(5, 's')); card(3, 0, _card(11, 'o'))
    card(10.2, -9.4, _card(6, 'o')); card(10.6, 1, _card(10, 'c'), 22.5); card(-11.4, -10, back, -22.5)
    side = tone('ivory', np.array([[4], [2.4], [5], [3], [5], [2.4], [4.4], [3]]) + np.zeros((1, 24)))
    m.box((7.4, .3, 7), (13.4, 2.4, 16 - .5), C, paint={'up': back, 'south': side, 'north': side, 'west': np.tile(side, (1, 2, 1))[:, :34], 'east': np.tile(side, (1, 2, 1))[:, :34]})
    return m.done(.2)


ANIMAL = {'pig': ['.........g.', '.gggggggGgg', 'gggggggggGk', 'gGgggggggll', '.ggggggggg.', '.gg.gg.gg..', '.gG.gG.gG..'],
          'hen': ['.b.....r...', '.bb...brk..', '.bbbbbbbyy.', '.BbbbbbbR..', '..BbbbbB...', '....y.y....', '...yy.yy...'],
          'cow': ['........h.h', 'rrrrrrrr.rr', 'rrRrrrrrrkr', 'rrrrrRrrrll', '.rrrrrrrr..', '.rr.rr.rr..', '.rR.rR.rR..']}


def _ticket(kind, num, ramp):
    """Raffle ticket, 56 x 32 dots."""
    i = tone(ramp, 5 + .5 * noise(np.arange(56)[None] / 9, np.arange(32)[:, None] / 6)); ink = RAMP[ramp][1]
    i[1, 1:-1] = i[-2, 1:-1] = ink; i[1:-1, 1] = i[1:-1, -2] = ink; i[3, 3:-3:2] = i[-4, 3:-3:2] = ink; i[3:-3:2, 3] = i[3:-3:2, -4] = ink; i[4:28:3, 0] = i[4:28:3, -1] = 0
    dark = ''.join(f'{v:02x}' for v in ink[:3]); latin(i, None, 12, 'DIVINA', dark, 'game', 1); latin(i, None, 18, 'PROVIDENCIA', dark, 'mini', 1); a = sprite(ANIMAL[kind], dict(g='367343', G='173c2a', k='14101c', l='eeabb2', r='c93c33', R='7f1624', b='3060a1', B='182a5a', y='cf9417', h='573a20'))
    paste(i, a, 6, 19); digits(i, 28, 21, num, 'a82429'); i[27, 26:50] = ink; return i


es.picture('lottery_tickets', '神意彩票')


def lottery_tickets():
    """Aureliano Segundo's raffle: pads of numbered tickets (red cow, green pig, blue hen), loose ones, the rubber stamp, an ink pad and a few coins. Lies on a table."""
    m = M('lottery_tickets'); P = Mat('paper', _smooth, .3)
    def t(x, z, y, h, img, a=0):
        i = m.n(); n = max(1, round(h * 2)); e = tone('paper', np.where(np.arange(n)[:, None] % 2, 3., 5.) + np.zeros((1, 20)))
        m.box((x - 5.6, y, z - 3.2), (x + 5.6, y + h, z + 3.2), P, paint={'up': img, 'south': e, 'north': e, 'east': e[:, :12], 'west': e[:, :12]}); m.turn(i, 'y', a, (x, 0, z)) if a else None
    A, B, C, D = _ticket('pig', '0427', 'pink'), _ticket('hen', '1100', 'sky'), _ticket('cow', '0085', 'yellow'), _ticket('hen', '0913', 'linen')
    t(-7.4, -6, 0, 3, A); t(-6.2, 2, 0, 2, B, 22.5); t(5, -7.4, 0, 1, C, -22.5); t(3.4, .6, 0, .25, D); t(-1.4, 6.6, .02, .25, C, 45); t(8.4, 6.4, 0, .25, A, -22.5); t(6.6, 4.4, .3, .25, B, 22.5)
    m.box((-12.6, 3, -6.6), (-2.2, 3.5, -5.6), RED, faces='up north south west east').box((-12.8, 0, -6.6), (-12.6, 3.5, -5.6), RED).box((-2.2, 0, -6.6), (-2, 3.5, -5.6), RED)
    m.box((-13.4, 0, 8), (-6.6, 1.2, 13), IRONP, faces='down north south west east').box((-13.4, 1.2, 8), (-6.6, 1.5, 13), IRONP, paint={'up': _pad()})
    j = m.n(); m.box((-1.6, 0, 10.6), (3, .7, 13), CRIMSON).box((-1.8, .7, 10.4), (3.2, 2, 13.2), OAK); m.cyl((.7, 11.8), .85, 2, 4.4, MAHOGANY).cyl((.7, 11.8), 1.35, 4.2, 6.2, MAHOGANY); m.turn(j, 'y', -22.5, (.7, 0, 11.8))
    for x, z, y in ((10.6, 11.6, 0), (10.9, 11.4, .4), (8.4, 13, 0), (12.6, 13.4, 0)): m.box((x - .9, y, z - .9), (x + .9, y + .38, z + .9), GOLDP, ('y', 45, (x, 0, z)) if x > 10.7 else None)
    return m.done(.22)


def _pad(): i = tone('iron', 4 + np.zeros((10, 14))); i[1:-1, 1:-1] = tone('crimson', 2.4 + noise(np.arange(12)[None] / 3, np.arange(8)[:, None] / 3)); return i


# ================================================================== music, flight, cloth
def accordion():
    """Francisco the Man's button accordion, bellows drawn, red lacquer and brass; the player's right hand is on the east side. Upright, front to the south."""
    m = M('accordion'); R = Mat('red', _plate, 1.0, -.3); grill = tone('gold', np.zeros((20, 14)) + 4)
    for y in range(20):
        for x in range(14):
            if min(x, y, 13 - x, 19 - y) > 0: grill[y, x] = RAMP['red'][1] if (abs(x - 6.5) + y) % 4 < 1.6 else RAMP['gold'][3 + (y % 2)]
    pearl = tone('ivory', np.array([[5, 6, 6, 4], [6, 6, 5, 3], [5, 5, 4, 3], [4, 3, 3, 2]]))
    for s, (x0, x1) in ((-1, (-15, -8.6)), (1, (6.6, 13))):
        m.box((x0, 0, -4.6), (x1, 17, 4.6), R)
        for y in (-.25, 16.05): m.box((x0 - .25, y, -4.85), (x1 + .25, y + 1.2, 4.85), BRASSP)
        m.box((x0 + .7, 3.4, 4.6), (x1 - .7, 13.4, 5.2), GOLD, paint={'south': grill})
        for y in (1.6, 14.4): m.box((x0 + 2, y, 4.6), (x1 - 2, y + 1, 4.9), GOLDP)
    m.box((13, 1.6, -3.6), (15.2, 15.4, 2.4), Mat('black', _plate, .9, .4)); m.box((15.2, 2, -3.2), (15.6, 15, 2), GOLDP)
    for q in range(8):
        for z in (-2.4, .1): m.box((15.6, 2.6 + 1.56 * q, z), (16.5, 3.8 + 1.56 * q, z + 1.2), IVORY, paint={'east': pearl})
    m.box((-16, 3, -2.6), (-15, 14, -1), LEATHER, grain='y').box((-16.4, 4, -2.6), (-15.9, 13, -1), LEATHER, grain='y')
    for y in (5, 7.4, 9.8): m.box((-15.8, y, .8), (-15, y + 1.1, 1.9), IVORY, paint={'west': pearl})
    n = 9; w = 15.2 / n
    for q in range(n):
        x = -8.6 + w * q; dark = q % 2; o = .9 if dark else 0
        fold = Mat('black' if dark else 'crimson', _smooth, .7, .2 if dark else 0); m.box((x, 1 + o, -4 + o), (x + w, 16 - o, 4 - o), fold, grain='y')
        if not dark:
            for y in (.85, 14.9): m.box((x - .06, y, 2.8), (x + w + .06, y + 1.3, 4.15), GOLD)
    m.box((-14, 17.2, -2.2), (-9.6, 18.2, -1.2), LEATHER, grain='x').box((8, 17.2, -2.2), (12, 18.2, -1.2), LEATHER, grain='x')
    return m.done(.36)


def ribbon(m, axis, p, lens, angles, a0, a1, t, img=None, back=None, mat=None, **kw):
    """Strip of flat pieces that bends up and down: runs along +z or +x from p = (start along the axis, height); angles = climb of each piece in degrees.
    a0..a1: its extent sideways. img: one picture for the whole upper side (rows run along z), cut into pieces; back: the under side as seen from above. Returns the points."""
    s, y = p; tot = sum(lens); q = 0; pts = [(s, y)]; back = img if back is None else back
    for L, an in zip(lens, angles):
        ro = ('x', -an, (0, y, s)) if axis == 'z' else ('z', an, (s, y, 0)); e = .06 if t else 0
        a, b = ((a0, y - t / 2, s - e), (a1, y + t / 2, s + L + e)) if axis == 'z' else ((s - e, y - t / 2, a0), (s + L + e, y + t / 2, a1)); pa = {}
        if img is not None:
            N = img.shape[0 if axis == 'z' else 1]; r0, r1 = int(round(N * q / tot)), int(round(N * (q + L) / tot))
            cut = (lambda i: i[r0:r1]) if axis == 'z' else (lambda i: i[:, r0:r1]); pa = {'up': cut(img), 'down': cut(back)[::-1]}
        m.box(a, b, mat, ro if an else None, faces='down up' if not t else ALL, paint=pa, **kw)
        s, y, q = s + L * math.cos(math.radians(an)), y + L * math.sin(math.radians(an)), q + L; pts.append((s, y))
    return pts


def _persian(w, h):
    """Carpet, w x h dots (long side down): crimson field, navy borders, medallion."""
    yy, xx = np.mgrid[0:h, 0:w]; u, v = np.abs(xx - (w - 1) / 2), np.abs(yy - (h - 1) / 2); d = np.minimum(w / 2 - .5 - u, h / 2 - .5 - v).astype(int)
    al = np.where(w / 2 - u < h / 2 - v, yy, xx); wv = .35 * ((xx + yy) % 2) + .5 * noise(xx / 14, yy / 14)
    i = tone('crimson', 3 + wv); f = (d > 11)
    i[f & ((u.astype(int) + v.astype(int)) % 10 == 0) & (u.astype(int) % 5 == 0)] = RAMP['gold'][4]; i[f & ((u.astype(int) - v.astype(int)) % 10 == 5) & (u.astype(int) % 5 == 0)] = RAMP['sky'][3]
    r = u / (w * .30) + v / (h * .27); st = np.floor(r * 7).astype(int)
    for k, (ra, tn) in enumerate((('gold', 4), ('crimson', 4), ('blue', 2), ('sky', 4), ('blue', 1), ('gold', 3), ('gold', 5))): i[(st == k)] = RAMP[ra][tn]
    i[(st == 4) & ((u.astype(int) + v.astype(int)) % 3 == 0)] = RAMP['gold'][4]
    cor = (d > 11) & ((w / 2 - 12 - u) + (h / 2 - 12 - v) < w * .24); i[cor] = tone('blue', 1.6 + wv)[cor]; i[cor & ((u.astype(int) + 2 * v.astype(int)) % 5 == 0)] = RAMP['coral'][4]
    i[d == 11] = RAMP['gold'][4]; b = (d >= 4) & (d <= 10); i[b] = tone('blue', 1.4 + wv)[b]; i[b & (np.abs(al % 10 - 5) + np.abs(d - 7) < 3)] = RAMP['crimson'][4]; i[b & (np.abs(al % 10 - 5) + np.abs(d - 7) < 1)] = RAMP['gold'][5]
    i[b & (al % 10 == 0) & ((d == 6) | (d == 8))] = RAMP['leaf'][5]; i[d == 3] = RAMP['gold'][4]; i[d == 2] = RAMP['crimson'][3]; i[(d == 1)] = RAMP['gold'][3]; i[(d == 1) & (al % 3 == 0)] = RAMP['blue'][1]; i[d == 0] = RAMP['crimson'][1]
    return i


def _fringe(w, h, ramp, step=3):
    i = canvas(w, h)
    for x in range(w):
        if x % step != step - 1: i[:h - (x * 5 % 7) // 3, x] = RAMP[ramp][4 - (x % step) + (x // step % 2)]
    i[0] = RAMP[ramp][5]; return i


def flying_carpet():
    """Flying carpet riding a wave of air, 1.8 blocks wide and 3 long, travelling south; its front end curls up. Real size at scale 1; its under side is painted too."""
    m = M('flying_carpet'); L = [5.3, 5.3, 5.3, 5.3, 5.3, 5.3, 5.3, 4.4]; A = [22.5, 0, -22.5, -22.5, 0, 22.5, 22.5, 45]; img = _persian(56, 2 * int(sum(L)))
    dk = img.copy(); dk[..., :3] = (dk[..., :3] * np.array([.62, .6, .7])).astype(np.uint8)
    P = ribbon(m, 'z', (-20.6, 7), L, A, -14, 14, .7, img, dk, CRIMSON); fr = _fringe(56, 6, 'linen')
    s, y = P[0]; m.sheet((-14, y, s - 3), (14, y, s), fr[::-1], ('x', 22.5, (0, y, s))); s, y = P[-1]; m.sheet((-14, y, s), (14, y, s + 3), fr, ('x', -22.5, (0, y, s)))
    for x in (-13.6, 13.6):
        for s, y in (P[0], P[-1]): m.box((x - .5, y - 2, s - .5), (x + .5, y, s + .5), GOLD).box((x - .8, y - 5, s - .8), (x + .8, y - 2, s + .8), Mat('red', _fur, .5), grain='y')
    return m.done(1.)


def _canopy(m, y, r, prof, mat, under=None):
    """Umbrella dome of eight-sided steps: prof = [(radius share, height)], y = height of the rim."""
    for (a, h0), (b, h1) in zip(prof, prof[1:]): m.cyl((0, 0), r * a, y + h0, y + h1, mat, capmat=mat, paint={'down': under} if under and a == 1 else None, skip='' if a == 1 else 'down')


def _gores(ramps, seam=1.2, folds=.5):
    """Umbrella cloth: eight wedges seen from above, a rib line between them. ramps: one ramp or two alternating."""
    pal = np.concatenate([RAMP[r] for r in ramps])
    def fn(c):
        x, z = c.W[..., 0], c.W[..., 2]; a = np.degrees(np.arctan2(z, x)) % 360; q = ((a + 22.5) // 45).astype(int) % 8; d = np.abs((a % 45) - 22.5); r = np.hypot(x, z)
        v = 3 + folds * np.cos(np.radians((a + 22.5) % 45 * 8)) + .35 * noise(x / 5, z / 5, c.k) + .4 * np.cos(np.radians(a + 40)); v = np.where(d * np.radians(1) * r < .42, 3 + seam, v); v = v + (1.1 if abs(c.N[1]) < .5 else -.35)
        return np.clip(v, 0, 6) + 7 * (q % len(ramps))
    return Mat(pal, fn, 0)


DOME = [(1, 0), (.97, 1.1), (.86, 2.2), (.69, 3.2), (.47, 4), (.22, 4.6), (.1, 5)]


def umbrella():
    """Open black umbrella held upright; crook handle at the bottom. For the rainy years: into a hand, or upside down (pitch=180) on a floor to dry."""
    m = M('umbrella'); cl = _gores(['black'], 1.7, .6); un = Mat('black', lambda c: 1.6 + 1.6 * (np.abs((np.degrees(np.arctan2(c.W[..., 2], c.W[..., 0])) % 45) - 22.5) < 3), 0)
    _canopy(m, 26, 15, DOME, cl, un); drop = canvas(25, 4); xx = np.arange(25)
    for y in range(4): drop[y, np.abs(xx - 12) > y * 3 - 4 + (y == 0) * 4 - (y < 2) * 9] = RAMP['black'][3 - y // 2]
    w = 15 * math.tan(math.pi / 8)
    for k in range(8): m.box((-w, 24, 14.95), (w, 26.1, 14.95), None, ('y', 45 * k, (0, 0, 0)), faces='south north', paint={'south': drop, 'north': drop})
    m.box((-.3, 30.8, -.3), (.3, 34, .3), STEEL); m.box((-.4, 5, -.4), (.4, 26, .4), STEEL, grain='y'); m.box((-.9, 21, -.9), (.9, 22, .9), IRON)
    for k in range(4): j = m.n(); m.rod((0, 21.6, 0), 'z', 67.5, 13.4, .35, STEEL); m.turn(j, 'y', 90 * k)
    m.box((-.7, 1.6, -.7), (.7, 6.6, .7), OAK, grain='y').box((-.75, 6.2, -.75), (.75, 7, .75), BRASS); m.rod((0, 1.9, 0), 'z', 135, 2, 1.4, OAK); m.box((-3.4, .1, -.7), (-1, 1.5, .7), OAK, grain='x'); m.rod((-3.2, .8, 0), 'z', 45, 2, 1.4, OAK); m.box((-5.2, 1.7, -.7), (-3.9, 4, .7), OAK, grain='y')
    return m.done(.55)


def umbrella_closed():
    """The same umbrella rolled up, standing on its tip (lean it with pitch); 1 m long."""
    m = M('umbrella_closed'); m.box((-.35, 0, -.35), (.35, 3, .35), STEEL); C = Mat('black', _cloth, .5, .3)
    for r, a, b in ((.8, 2.4, 6), (1.3, 6, 12), (1.8, 12, 22), (2.2, 22, 27), (1.7, 27, 28.4)): m.cyl((0, 0), r, a, b, C)
    m.cyl((0, 0), 2.35, 18, 19, LEATHER); m.box((1.9, 17.6, -.7), (2.8, 19.4, .7), BRASS)
    for k in range(4): j = m.n(); m.box((1.2, 27.8, -.3), (3, 28.4, .3), STEEL); m.turn(j, 'y', 90 * k + 45)
    m.box((-.4, 28, -.4), (.4, 32, .4), STEEL, grain='y').box((-.7, 31.6, -.7), (.7, 36, .7), OAK, grain='y').box((-.75, 31.2, -.75), (.75, 32, .75), BRASS)
    m.rod((0, 35.6, 0), 'z', 45, 2.2, 1.4, OAK); m.box((-3.8, 36.2, -.7), (-1.2, 37.6, .7), OAK, grain='x'); m.rod((-3.6, 36.9, 0), 'z', 135, 2.2, 1.4, OAK); m.box((-5.8, 33.4, -.7), (-4.4, 35.8, .7), OAK, grain='y')
    return m.done(.45)


def _hammock(name, base, stripes, lace):
    m = M(name); L = [8, 11, 8, 8, 11, 8]; A = [-45, -22.5, 0, 0, 22.5, 45]; n = 2 * sum(L[1:5]); w = 20
    yy, xx = np.mgrid[0:w, 0:n]; v = 3.2 + .7 * noise(xx / 16, yy / 2.4) + .45 * ((xx + yy) % 2) - .1; im = tone(base, v)
    for r, (ramp, t) in stripes.items():
        for q in (r, w - 1 - r): im[q] = tone(ramp, t + .6 * noise(xx[q] / 9, 3) + .4 * (xx[q] % 2))
    for x in range(6, n - 7, 14):                                         # woven lozenges down the middle
        for a in range(-3, 4):
            b = 3 - abs(a); im[w // 2 + a, x + 3 - b:x + 4 + b:max(1, 2 * b)] = RAMP[lace[0]][5]
        im[w // 2 - 1:w // 2 + 1, x + 3] = RAMP[lace[1]][4]
    dk = im.copy(); dk[..., :3] = (dk[..., :3] * [.66, .62, .72]).astype(np.uint8); C = Mat(base, _cloth, .4)
    P = [(-23.82, 21.6)]
    for l, a in zip(L, A): P.append((P[-1][0] + l * math.cos(math.radians(a)), P[-1][1] + l * math.sin(math.radians(a))))
    ribbon(m, 'x', P[1], L[1:5], A[1:5], -5, 5, .5, im, dk, C)
    side = im[:4]; fr = canvas(n, 10); fc = RAMP[lace[0] if lace[0] != 'linen' else 'white']
    for x in range(n):                                                    # knotted fringe
        fr[0:2, x] = fc[4 - x % 2]; t = x % 8
        for y in range(2, 10):
            if t in ((y - 2) // 2, 7 - (y - 2) // 2) and y < 8 or (y >= 7 and t in (3, 4)) or (y == 9 and t in (3, 4, 2)): fr[y, x] = fc[4 - (y + x) % 2 - (y > 7)]
    for s_ in (-1, 1):
        for (z, dy, dz) in ((5, .9, 2.4), (7, 2.2, 1.8)): ribbon(m, 'x', (P[1][0], P[1][1] + dy), L[1:5], A[1:5], min(s_ * z, s_ * (z + dz)), max(s_ * z, s_ * (z + dz)), .5, im[int(z):int(z) + 4], dk[:4], C)
        q = 0
        for i in range(1, 5):
            r = P[i]; f = fr[:, 2 * q:2 * (q + L[i])]; q += L[i]; z = s_ * 8.9; ro = ('z', A[i], (*r, 0)) if A[i] else None; m.sheet((r[0], r[1] - 2.7, z), (r[0] + L[i], r[1] + 2.3, z), f if s_ > 0 else f, ro)
    cl = canvas(16, 36); rc = RAMP['linen']
    for t in np.linspace(0, 1, 9):
        for x in range(16): y = 17.5 + (t - .5) * 34 * (x / 15) ** .8; cl[int(np.clip(y, 0, 35)), x] = rc[3 + (x // 2) % 3]
    m.sheet((P[0][0], P[0][1] + .9, -9), (P[0][0] + 8, P[0][1] + .9, 9), cl, ('z', -45, (*P[0], 0))); m.sheet((P[6][0] - 8, P[6][1] + .9, -9), (P[6][0], P[6][1] + .9, 9), cl[:, ::-1], ('z', 45, (*P[6], 0)))
    for s_ in (-1, 1): m.box((s_ * 23.6 - .4, 21, -1), (s_ * 23.6 + .4, 23.4, 1), IRON, faces='up down north south west east').box((s_ * 22.4 - .8, 21, -.6), (s_ * 22.4 + .8, 22.2, .6), LINEN)
    return m.done(1.)


def hammock_red():
    """Red striped hammock with a knotted fringe, 3 blocks long (east-west), its iron rings at both ends 1.4 blocks above the floor: hang it between two posts 3 blocks apart. Real size at scale 1."""
    return _hammock('hammock_red', 'red', {0: ('gold', 4), 2: ('blue', 2.4), 3: ('sky', 4), 5: ('orange', 4), 7: ('green', 3)}, ('gold', 'sky'))


def hammock_white():
    """The colonel's white cotton hammock with crocheted fringe; same shape as the red one."""
    return _hammock('hammock_white', 'white', {0: ('linen', 4), 3: ('linen', 3), 6: ('sky', 5)}, ('linen', 'linen'))


def _bedsheet(w, h, k=0, ends='', sides='', along=0, waves=1):
    """White bed linen, w x h dots: soft blue folds, a stitched hem, lace on the ends, a hem on the sides (n s w e). along=1: folds run across the length. waves: the hem swings in and out."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float); a, b = (xx, yy) if not along else (yy, xx)
    v = 5.3 + 2.1 * noise(a / 5 + .8 * noise(b / 17, a / 17, k), b / 34, k) + .7 * noise(a / 2.4, b / 20, k + 7); i = tone('white', np.clip(v, 1.4, 6))
    d = {'n': yy, 's': h - 1 - yy, 'w': xx, 'e': w - 1 - xx}
    for e, q in d.items():
        t = xx if e in 'ns' else yy
        if e in ends:
            i[q == 5] = RAMP['white'][2]; sc = (t % 6); i[(q < 5) & (q >= 2) & ((t + q) % 2 == 0)] = 0; i[(q < 2) & ((sc < 1 + q * 0) | ((q == 0) & (sc > 4)))] = 0; i[(q == 1) & (sc == 3)] = 0; i[(q < 5) & (i[..., 3] > 0)] = RAMP['white'][5]
        elif e in sides: n = np.rint(1.6 + 1.7 * np.sin(t / 8.5 + k)) if waves else 0 * t; i[q == n + 2] = RAMP['white'][2]; i[(q >= n) & (q < n + 2)] = RAMP['white'][5]; i[q < n] = 0
    return i


def _sail(i, sway, lift, turns, ph):
    """A sheet picture caught by the wind: rows swing sideways by up to sway dots, columns up and down by up to lift dots."""
    h, w = i.shape[:2]; o = canvas(w + 2 * sway, h)
    for y in range(h): d = sway + int(round(sway * math.sin(2 * math.pi * turns * y / h + ph))); o[y, d:d + w] = i[y]
    r = canvas(o.shape[1], h + 2 * lift)
    for x in range(o.shape[1]): d = lift + int(round(lift * math.sin(math.pi * 1.6 * x / o.shape[1] + ph * 1.7))); r[d:d + h, x] = o[:, x]
    return r


def sheets_ascending():
    """Bed sheets rising like sails on a wind of light, 3 blocks wide and 2.8 high, for Remedios the Beauty: she floats in the open middle (x 0, z 1), seen from the south between the two front sheets. Real size at scale 1; glows softly."""
    m = M('sheets_ascending')
    ribbon(m, 'z', (-8, 1), [6] * 7, [67.5, 90, 112.5, 112.5, 90, 67.5, 90], -16, 16, 0, _sail(_bedsheet(50, 74, 1, 'ns', 'we', 0, 0), 7, 5, 1.1, .6), None, light=5)
    ribbon(m, 'z', (8, 11), [5] * 6, [112.5, 90, 67.5, 67.5, 90, 112.5], -24, -6, 0, _sail(_bedsheet(26, 52, 11, 'ns', 'we', 0, 0), 5, 4, .9, 2.2), None, light=5)
    ribbon(m, 'z', (5, .5), [4.8] * 6, [67.5, 67.5, 90, 112.5, 112.5, 90], 6, 23, 0, _sail(_bedsheet(26, 50, 23, 'ns', 'we', 0, 0), 4, 4, 1, 4.4), None, light=5)
    return m.done(1.)


def sheets_line():
    """A washing line 3 blocks long (east-west) with three sheets and a pillowcase, stirred by the wind; the rope hangs 2 blocks above the floor. Real size at scale 1."""
    m = M('sheets_line'); m.box((-24, 31.6, -.25), (-12, 32.1, .25), LINEN, grain='x').box((-12, 31.2, -.25), (12, 31.7, .25), LINEN, grain='x').box((12, 31.6, -.25), (24, 32.1, .25), LINEN, grain='x')
    for k, (x0, x1, y, bot, a) in enumerate(((-22, -9.4, 31.9, 6, 22.5), (-8.4, 6.6, 31.5, 3, 22.5), (15, 22.6, 31.9, 17, 22.5))):
        w = x1 - x0; im = _bedsheet(int(w * 2), int((y - bot) * 2), 5 * k + 2, 's', 'we', 0, 0); h = im.shape[0]; im[:4] = tone('white', 5.4 + 0 * im[:4, :, 0]); im[4] = RAMP['white'][2]; r = [0, h // 4, h * 3 // 5, h]
        Y = y; Z = 0.
        for q, an in enumerate(((0, a, 0), (0, 0, a), (a, 0, 0))[k]):
            c = im[r[q]:r[q + 1]]; hh = c.shape[0] / 2; m.sheet((x0, Y - hh, Z + .3), (x1, Y, Z + .3), c, ('x', -an, (0, Y, Z + .3)) if an else None); t = math.radians(an); Y -= hh * math.cos(t); Z += hh * math.sin(t)
        m.box((x0, y - 1.6, -.35), (x1, y + .3, -.35 + .05), WHITE, faces='north up', edge=0)
        for x in (x0 + 1, (x0 + x1) / 2, x1 - 1.8): m.box((x, y - 1, -.55), (x + .8, y + 1.3, .75), OAK, grain='y')
    x0, x1, y = 7.6, 14.2, 31.5; im = _bedsheet(13, 18, 31, '', 'we', 0, 0); im[14:16] = RAMP['sky'][4]; m.box((x0, y - 9, -.6), (x1, y + .1, .6), WHITE, ('x', 22.5, (0, y, 0)), paint={'south': im, 'north': im[:, ::-1]})
    for x in (x0 + 1, x1 - 1.8): m.box((x, y - 1, -.55), (x + .8, y + 1.3, .75), OAK, grain='y')
    return m.done(1.)


# ================================================================== house, church
def bedpan():
    """White enamel bedpan with a blue rim and a chipped edge, handle to the south."""
    m = M('bedpan'); B = Mat('blue', _smooth, .8, -.3); E = Mat('enamel', _smooth, .6, .5); m.cyl((0, -2), 9.4, 0, .8, E)
    m.ring((0, 2.6, -2), 10, 1, 4.4, E); m.ring((0, 5.1, -2), 10.9, 2.8, .7, E); m.ring((0, 5.1, -2), 11.3, .5, 1, B)
    m.box((-2.6, 1.2, 7.6), (2.6, 4.6, 12.6), E, grain='z').box((-2.9, .9, 12.4), (2.9, 4.9, 13.6), B).box((-1.7, 2, 13.5), (1.7, 3.8, 13.7), flat('0e0f16')).box((-3.4, 3.8, 6.6), (3.4, 5.2, 8.8), E)
    m.box((9.6, 2.2, -3), (10.05, 3.6, -1.4), Mat('iron', _smooth, .3))                     # a chip in the enamel
    return m.done(.32)


def _ctx(w, h):
    iv, iu = np.mgrid[0:h, 0:w]; return dict(N=np.array([0, 0, 1.]), w=w, h=h, iu=iu, iv=iv, u=iu, v=iv, X=iu / 2, Y=iv / 2, Z=iu * 0., face='south', along=iv / 2, across=iu / 2, s=iu / w, end=False, k=1, lift=0, edge=None)


def _flame(m, x, y, z, s=1.):
    """Burning candle flame standing on (x, y, z), 2.4 x 4.8 px at s = 1, animated, full light."""
    if 'flame' not in m.refs:
        fr = []
        for t in range(8):
            i = canvas(16, 16); a = 2 * math.pi * t / 8
            for y_ in range(16):
                q = (15 - y_) / 15; w = 3.9 * math.sin(math.pi * min(1, q * .86 + .13)) ** 1.1 * (1 - q * .55) + .3; o = 8 + 1.1 * math.sin(a + q * 3.2) * q ** 1.5; top = .93 + .07 * math.sin(a * 2 + 1)
                for x_ in range(16):
                    d = abs(x_ + .5 - o) / w
                    if d < 1 and q < top: e = d + max(0, q - .62) * 1.3; i[y_, x_] = rgba('fffbd8') if e < .42 and q > .12 else rgba('ffe98a') if e < .66 else rgba('fdb93a') if e < .9 or q > .4 else rgba('e8742a')
                    if d < .8 and q < .12: i[y_, x_] = rgba('5a7fd0')
            fr.append(i)
        rp.texture('item/pb_flame', np.concatenate(fr), frametime=2); m.refs['flame'] = 'item/pb_flame'
    f = ('flame', (0, 0, 1, 1)); w, h = 2.4 * s, 4.8 * s
    m.sheet((x - w, y, z), (x + w, y + h, z), f, ('y', 45, (x, y, z)), light=15); m.sheet((x, y, z - w), (x, y + h, z + w), f, ('y', 45, (x, y, z)), light=15)


def _candle(m, x, y, z, h, r=1.05, s=1.):
    W = Mat('linen', _smooth, .5, 1.2); m.box((x - r, y, z - r), (x + r, y + h, z + r), W, grain='y', light=4); m.box((x - r * .3, y + h, z - r * .3), (x + r * .3, y + h + .9 * s, z + r * .3), flat('21161a'))
    m.box((x + r * .3, y + h - 3.2, z + r), (x + r * .85, y + h - .2, z + r + .35), W, grain='y', light=4).box((x - r - .35, y + h - 2.1, z - r * .5), (x - r, y + h - .1, z + r * .2), W, grain='y', light=4)
    _flame(m, x, y + h + .5 * s, z, s)


def candlestick():
    """Silver candlestick with one lit candle, wax running down; 35 cm high in real size."""
    m = M('candlestick'); S = SILVER; m.cyl((0, 0), 6, 0, 1.2, S); m.cyl((0, 0), 4.6, 1.2, 2.2, S); m.cyl((0, 0), 2.6, 2.2, 3.4, S)
    m.box((-.9, 3.4, -.9), (.9, 13, .9), S, grain='y'); m.cyl((0, 0), 1.9, 5, 6.8, S); m.cyl((0, 0), 1.5, 9.6, 10.6, S); m.cyl((0, 0), 2, 12.4, 13.6, S); m.cyl((0, 0), 3.8, 13.6, 14.2, S); m.cyl((0, 0), 1.7, 14.2, 15.6, S)
    _candle(m, 0, 15.6, 0, 8.4); return m.done(.2)


def candelabra():
    """Fernanda's silver candelabra: five lit candles on curved arms, 60 cm high in real size."""
    m = M('candelabra'); S = SILVER; m.cyl((0, 0), 6.4, 0, 1.3, S); m.cyl((0, 0), 4.4, 1.3, 2.4, S); m.box((-1, 2.4, -1), (1, 22, 1), S, grain='y')
    for y, r in ((3.6, 2), (11, 1.9), (18.6, 1.8)): m.box((-r, y, -r), (r, y + 1.5, r), S)
    for sx in (-1, 1):
        for (r, y0) in ((6.4, 13), (12.8, 10.4)):
            j = m.n(); m.box((sx, y0, -.55), (sx * (r - 2.2), y0 + 1.1, .55), S, grain='x'); m.rod((sx * (r - 2.6), y0 + .5, 0), 'z', -sx * 45, 3.7, 1.1, S); m.box((sx * r - .55, y0 + 2.6, -.55), (sx * r + .55, 19, .55), S, grain='y')
            m.box((sx * r - 1.9, 19, -1.9), (sx * r + 1.9, 19.6, 1.9), S).box((sx * r - 1.2, 19.6, -1.2), (sx * r + 1.2, 20.8, 1.2), S); _candle(m, sx * r, 20.8, 0, 6 + (r > 7), .85, .8)
    m.box((-1.9, 22, -1.9), (1.9, 22.6, 1.9), S).box((-1.2, 22.6, -1.2), (1.2, 23.8, 1.2), S); _candle(m, 0, 23.8, 0, 7, .85, .8); return m.done(.28)


FACES = {'man': (['hhhhhhhhh', 'hhHhhhHhh', 'hsssssssh', 'sbbsssbbs', 'sekssseks', 'sssSSsssS', 'ssssNsssS', 'hhhmmmhhh', 'hHhhhhhHh', '.hHhhhHh.', '..hhHhh..'], dict(h='4b3627', H='21161a', s='ecc4a2', S='dca883', N='c68b68', b='34241f', e='f8dfc6', k='21161a', m='a56b4d')),
         'maid': (['ssssSSSSS', 'sssssssss', 'sssssssss', 'sbbsssbbs', 'sssssssss', 'skkssskks', 'srssNssrs', 'srssNssrs', 'sssrrrsss', '.sssssss.', '..SSSSS..'], dict(s='f8dfc6', S='dca883', N='dca883', b='7f4c37', k='34241f', r='da8596'))}


def _face(kind): return sprite(*FACES[kind])


def _worn(mat, wear=.5, k=0, under=None):
    """Painted plaster: the paint has come off in patches."""
    under = under or PLASTER
    class W(Mat):
        def __call__(self, c):
            i, u = mat(c), under(c); n = noise(c.X / 2.3 + k, c.Y / 2.6, c.Z / 2.3); m = n > wear; i[m] = u[m]; r = (n > wear - .09) & ~m; i[r] = (i[r] * [.72, .68, .74, 1]).astype(np.uint8); return i
    w = W(mat.ramp, mat.fn, mat.edge, mat.lift); return w


def _halo(d, rays=True):
    i = canvas(d, d); yy, xx = np.mgrid[0:d, 0:d]; c = (d - 1) / 2; r = np.hypot(xx - c, yy - c); a = np.degrees(np.arctan2(yy - c, xx - c)) % 30
    i[r < c + .4] = RAMP['gold'][4]; i[(r < c + .4) & (np.abs(a - 15) < 4)] = RAMP['gold'][2]; i[(r > c - .9) & (r < c + .4)] = RAMP['gold'][5]; i[r < c * .62] = RAMP['gold'][3]
    if rays: i[(r > c - .9) & (np.abs(a - 15) > 11)] = 0
    return i


def _saint_joseph(name, broken):
    m = M(name); R, C, T = _worn(Mat('sage', _cloth, .5), .6, 3), _worn(Mat('oak', _cloth, .6, .2), .62, 9), _worn(GOLDP, .66, 5); SK = Mat('skin', _smooth, .4, .4)
    m.cyl((0, 0), 8.4, 0, 1.6, _worn(Mat('oak', _wood, .8), .7)); m.cyl((0, 0), 7.7, 1.6, 2.4, T); m.cyl((0, 0), 6.9, 2.4, 3.4, PLASTER)
    m.cyl((0, 0), 5.3, 3.4, 11, R); m.cyl((0, 0), 4.7, 11, 20, R); m.box((-4.4, 20, -2.8), (4.4, 29.6, 2.8), R, grain='y').box((-5.3, 26.4, -2.3), (5.3, 29.8, 2.3), R)
    for x in (-2.4, 1.2): m.box((x, 3.4, 5), (x + 1.4, 4.4, 6.6), LEATHER)
    m.box((-4.7, 19.4, -3.1), (4.7, 20.8, 3.1), T, grain='x').box((.6, 13, 4.6), (1.7, 20, 5), T, grain='y')
    m.box((-5.6, 6, -5.7), (5.6, 29, -2.7), C, grain='y').box((3.6, 8, -3.2), (6.2, 28.6, 3.4), C, grain='y').box((-6.2, 16, -3.2), (-4.2, 29.6, 2.6), C, grain='y'); m.box((-5.8, 28.6, -3.4), (5.8, 30.3, 2.6), C)
    for q in range(5): m.box((4.9 - 1.5 * q, 12.6 + 1.7 * q, 3.2 + .3 * q), (6.3 - 1.5 * q, 21 + .9 * q - 1.2 * (q == 4), 4.7 + .25 * q - .3 * (q > 2)), C, grain='y')      # cloak gathered over the arm
    j = m.n(); m.box((-7.2, 20.8, -1.6), (-4.4, 28.6, 1.4), R, grain='y'); m.box((-7, 20.6, .6), (-4.6, 23.2, 6), R, ('x', -22.5, (0, 21.6, .6)), grain='z').box((-6.8, 22.8, 5.4), (-4.8, 25, 7.6), SK)
    m.box((4.6, 20.8, -1.4), (7, 28.4, 1.4), C, grain='y'); m.box((1.4, 22, 2.8), (6.6, 24.6, 4.6), R, grain='x').box((-.4, 22.4, 3), (1.6, 24.4, 4.8), SK)
    m.box((-6.1, 5, 6.2), (-5.4, 35, 6.9), Mat('oak', _wood, .7), grain='y')                # the flowering staff
    lily = sprite(['.w.....w.', 'www.y.www', '.ww.w.ww.', '..wwyww..', '.w.www.w.', 'wwy.g.yww', '.w.ggg.w.', '...gg....', '..gg.g...', '....g....'], dict(w='fafaf9', y='efbd25', g='4c8731'))
    m.sheet((-8, 33, 6.55), (-3.5, 38, 6.55), lily).sheet((-5.75, 33, 4.3), (-5.75, 38, 8.8), lily)
    m.box((-1.6, 29.8, -1.4), (1.6, 31, 1.6), SK); f = _face('man'); hb = Mat('hair', _fur, .4)
    m.box((-2.35, 30.6, -2.2), (2.35, 36, 2.3), hb, paint={'south': f}).box((-2.7, 32.4, -2.6), (2.7, 36.6, 1.2), hb, grain='y').box((-1.6, 29.6, 1.4), (1.6, 32.3, 2.9), hb, grain='y', paint={'south': sprite(['hhmmmhh', 'hHhhhHh', '.hhHhh.', '.HhhhH.', '..hHh..'], dict(h='4b3627', H='21161a', m='a56b4d'))})
    m.box((-2.75, 28.6, -2.9), (2.75, 32.6, -.6), hb, grain='y'); m.sheet((-5.2, 29.6, -2.95), (5.2, 40, -2.95), _halo(21))
    if broken:
        hole = canvas(17, 27); rng = np.random.default_rng(4); e = [5, 4, 6, 7, 6, 8, 7, 8, 8, 7, 8, 8, 7, 8, 7, 8, 7, 6, 7, 6, 5, 6, 5, 4, 4, 3, 2]
        for y in range(27):
            for x in range(17):
                d = e[y] - abs(x - 8 - (y % 5 == 2))
                if d > 0: hole[y, x] = rgba('5b4a55') if d <= 1 else rgba('1a1013') if y < 9 else RAMP['gold'][int(np.clip(2.4 + 1.8 * _L[x // 2, y // 2, 5] + 1.2 * ((x + y) % 3 == 0) + (y - 9) / 14, 1, 6))]
                elif d == 0: hole[y, x] = rgba('fff9ec')
        m.sheet((-1.4, 5, 5.42), (7.1, 18.5, 5.42), hole, light=4)
        G = GOLDP
        for k, (x, y, z, a) in enumerate(((3, 5.2, 5.6, 0), (4.6, 5, 5.5, 45), (1.4, 5, 5.9, 22.5), (3.4, 6, 5.5, 45), (2.4, 3.4, 6.4, 45), (4.8, 3.4, 6.2, 0), (6.2, 2.4, 6, 22.5), (0, 0, 9.6, 45), (2, 0, 10.4, 0), (4.2, 0, 9.4, 22.5), (3, .55, 9.9, 45), (7.6, 0, 8, 0), (5.8, 0, 11.6, 45), (-3, 0, 10.8, 22.5), (9, 0, 5.4, 45))):
            m.box((x - 1, y, z - 1), (x + 1, y + .55, z + 1), G, ('y', a, (x, y, z)) if a else None, light=3)
        for x, z, a, w in ((-5.6, 9.6, 45, 2), (8.6, 10.6, -22.5, 1.5), (-8, 7.4, 22.5, 1.2)): m.box((x - w, 0, z - 1), (x + w, .8, z + 1), PLASTER, ('y', a, (x, 0, z)), paint={'up': R(NS(**_ctx(int(w * 4), 4)))})
    return m.done(.68)


def saint_joseph():
    """Life-size plaster Saint Joseph, broken open below the belt: the hollow is full of gold coins and they run out over the floor. 1.7 m in real size."""
    return _saint_joseph('saint_joseph', True)


def saint_joseph_whole():
    """The same plaster saint before anyone knew what was in it: intact, paint a little worn."""
    return _saint_joseph('saint_joseph_whole', False)


def virgin():
    """Plaster Virgin in a blue mantle on a cloud with a crescent moon, gold crown, halo of stars. 1.5 m in real size, or small for a niche (scale .25)."""
    m = M('virgin'); D, B = Mat('white', _cloth, .5, -.2), Mat('blue', _cloth, .6, .5); SK = Mat('skin', _smooth, .4, .8); T = GOLDP
    m.cyl((0, 0), 8, 0, 1.4, _worn(Mat('walnut', _wood, .8), .8)); m.cyl((0, 0), 7.2, 1.4, 2.2, T); cl = Mat('sky', _smooth, .8, 1.4)
    for x, y, z, r in ((-4.2, 2.2, 1, 3), (4.2, 2.2, .6, 3.2), (0, 2.2, 3, 3.4), (0, 2.2, -3, 3.4), (-6, 2.2, -1.6, 1.8), (6, 2.2, 2.2, 1.7)): m.box((x - r, y, z - r * .85), (x + r, y + 2.6 + r * .3, z + r * .85), cl)
    m.box((-5.4, 5.4, 4.6), (5.4, 6.6, 5.6), T, grain='x'); m.rod((-5.2, 5.6, 5.1), 'z', 45, 3.4, 1, T); m.rod((5.2, 5.6, 5.1), 'z', -45, 3.4, 1, T)
    m.cyl((0, .4), 4.2, 5, 14, D); m.cyl((0, .4), 3.7, 14, 21, D); m.box((-3.4, 21, -2), (3.4, 29, 2.4), D, grain='y').box((-3.6, 20.4, -2.2), (3.6, 21.6, 2.7), T, grain='x').box((-.8, 12, 4.4), (.8, 20.6, 4.75), T, grain='y')
    m.box((-5.6, 5.2, -4.4), (5.6, 30, -1.8), B, grain='y'); i = m.n()
    m.box((3.3, 6.4, -2.6), (5.8, 28, 3.2), B, grain='y').box((2.8, 7.4, 2.8), (4.6, 20, 4.4), B, grain='y').box((2.72, 7.2, 4.2), (3.1, 20, 4.6), T, grain='y').box((3.2, 24, -1.6), (5.6, 29.4, 1.8), B, grain='y')
    m.box((3, 21.4, .6), (5.4, 24.6, 5), D, ('x', -22.5, (0, 22, .6)), grain='z'); m.mirror(i)
    m.box((-.95, 23.2, 4.4), (.95, 27.6, 5.8), SK, grain='y', paint={'south': tone('skin', np.array([[5, 5, 4, 5]] * 7 + [[4, 4, 3, 4]]))}).box((-2.6, 23.4, 3.4), (2.6, 25, 5), D, grain='x')
    m.box((-1.2, 28.6, -1), (1.2, 30.4, 1.6), SK); m.box((-2.3, 30, -1.8), (2.3, 35.5, 2.3), SK, paint={'south': _face('maid')}).box((-2.5, 31, 1.5), (-1.7, 35.6, 2.45), HAIR, grain='y').box((1.7, 31, 1.5), (2.5, 35.6, 2.45), HAIR, grain='y')
    m.box((-3.1, 29, -2.8), (3.1, 36.4, 1.7), B, grain='y', faces='up north west east').box((-3.15, 35.4, -2.6), (3.15, 36.7, 2.6), B).box((-3.2, 35.3, 2.4), (3.2, 35.9, 2.75), T, grain='x')
    m.box((-2.3, 36.7, -2.1), (2.3, 38, 2.1), T)
    for x in (-1.9, 0, 1.9): m.box((x - .4, 38, 1.4), (x + .4, 39.2, 2), T).box((x - .25, 39.1, 1.45), (x + .25, 39.6, 1.95), flat('c93c33'))
    st = canvas(27, 27); star = sprite(['..y..', '.yYy.', 'yYYYy', '.yYy.', '..y..'], dict(y='fdcf47', Y='fffbd8'))
    for q in range(11): a = math.radians(-60 + 300 / 10 * q + 150); paste(st, star, int(round(13 + 10.6 * math.cos(a))) - 2, int(round(13 + 10.6 * math.sin(a))) - 2)
    yy, xx = np.mgrid[0:27, 0:27]; r = np.hypot(xx - 13, yy - 13); st[(np.abs(r - 8) < .6)] = RAMP['gold'][4]
    m.sheet((-6.75, 27, -2.9), (6.75, 40.5, -2.9), st, light=6); return m.done(.62)


def crucifix():
    """Altar crucifix: dark wood with silver ends, ivory Christ; stands on a table. 60 cm wide in real size at scale .4."""
    m = M('crucifix'); W, I, S = WALNUT, Mat('ivory', _smooth, .5, .2), SILVER
    m.cyl((0, 0), 7, 0, 1.6, W); m.box((-4.2, 1.6, -3.4), (4.2, 3.4, 3.4), W).box((-4.4, 3, -3.6), (4.4, 3.6, 3.6), S, grain='x').box((-2.4, 3.6, -2), (2.4, 5.4, 2), W)
    m.box((-1.1, 5, -.8), (1.1, 39, .8), W, grain='y').box((-10.6, 28.4, -.8), (10.6, 30.6, .8), W, grain='x')
    for x, y, a, b in ((0, 39.6, 1.6, 1.3), (-11.4, 29.5, 1.3, 1.6), (11.4, 29.5, 1.3, 1.6)): m.box((x - a, y - b, -1.1), (x + a, y + b, 1.1), S)
    m.box((-2, 34.6, .8), (2, 36.4, 1.1), PAPER, paint={'south': sprite(['pppppppp', 'pkpkkpkp', 'pkpkkpkp', 'pppppppp'], dict(p='f5ebd2', k='21161a'))})
    ribs = tone('ivory', np.array([[5, 5, 4, 4, 5, 5], [5, 4, 5, 5, 3, 5], [4, 5, 3, 4, 5, 4], [5, 3, 5, 5, 3, 4], [4, 5, 3, 4, 5, 3], [4, 4, 4, 4, 4, 3], [4, 4, 5, 4, 4, 3], [4, 4, 3, 4, 3, 3], [4, 4, 4, 4, 3, 3]]))
    m.box((-1.6, 21.8, 1), (1.6, 27.4, 2.5), I, paint={'south': ribs}).box((-1.5, 19.6, .9), (1.5, 22, 2.6), I); m.box((-1.9, 18.4, .8), (1.9, 21, 2.9), LINEN, grain='x').box((1.5, 16.8, 1.2), (2.5, 20.4, 2.4), LINEN, grain='y')
    for sx in (-1, 1): e = m.rod((sx * 1.2, 26.6, 1.6), 'z', -sx * 67.5, 8.8, (1, 1), I, grain='y'); m.box((sx * 9.6 - .6, 29.5, .9), (sx * 9.6 + .6, 30.7, 2), I).box((sx * 9.6 - .25, 29.8, 1.9), (sx * 9.6 + .25, 30.3, 2.4), IRON)
    m.box((-1.4, 11.6, 1), (0, 18.6, 2.5), I, grain='y').box((0, 11.6, 1.2), (1.4, 18.6, 2.7), I, grain='y').box((-1, 9.2, 1.2), (1, 11.8, 2.8), I, grain='y').box((-.3, 10, 2.7), (.3, 10.6, 3.2), IRON).box((-1.5, 8.4, .8), (1.5, 9.3, 2.8), W)
    j = m.n(); m.box((-1.3, 27.6, 1.4), (1.3, 31, 4), I, paint={'south': sprite(['ttttt', 'tstst', 'sbsbs', 'ssSss', 'hsNsh', 'hhmhh', '.hhh.'], dict(t='57361a', s='eadabb', S='d8bf9a', b='4b3627', N='bc9d79', h='4b3627', m='96765a'))}).box((-1.6, 29.9, 1.1), (1.6, 31.2, 4.3), Mat('oak', _straw, .4, -1.2)).box((-1.5, 27.6, 1), (1.5, 31, 2.2), HAIR, grain='y'); m.turn(j, 'z', -22.5, (0, 27.6, 2))
    sk = sprite(['iiiiii', 'ikiiki', 'ikiiki', 'iikkii', '.iiii.', '.kiki.'], dict(i='eadabb', k='21161a')); m.box((-1.4, 5.4, 1.2), (1.4, 8, 3), I, paint={'south': sk}); return m.done(.4)


def censer():
    """Brass censer hanging from its chains, embers glowing through the pierced lid, thin smoke rising. Its ring is the highest point: hang it there, 1 m long at scale .4."""
    m = M('censer'); B = BRASS
    m.cyl((0, 0), 1.9, 0, .9, B); m.cyl((0, 0), 1.1, .9, 2.2, B); m.cyl((0, 0), 3.2, 2.2, 3.6, B); m.cyl((0, 0), 4.6, 3.6, 7, B); m.cyl((0, 0), 5.1, 6.6, 7.6, B)
    pat = tone('brass', np.array([[4, 5, 5, 4, 5, 5, 4, 3], [4, 0, 5, 4, 5, 0, 4, 3], [0, 0, 0, 4, 0, 0, 0, 3], [4, 0, 5, 4, 5, 0, 4, 3], [4, 0, 5, 4, 4, 0, 4, 2], [3, 3, 3, 3, 3, 3, 3, 2]])); em = pat[:, :, 0] == RAMP['brass'][0][0]; pat[em] = rgba('ff9a3a'); pat[2, [1, 5]] = rgba('ffe28a')
    m.cyl((0, 0), 4.5, 7.6, 10.6, B, paint={f: pat for f in 'north south west east'.split()}, light=7); m.cyl((0, 0), 3.5, 10.6, 12.6, B); m.cyl((0, 0), 2.1, 12.6, 14, B); m.box((-.6, 14, -.6), (.6, 15.8, .6), B)
    ch = canvas(3, 48)
    for y in range(48):
        if y % 4 < 2: ch[y, 1] = RAMP['brass'][5 - y % 2]
        else: ch[y, 0], ch[y, 2] = RAMP['brass'][4], RAMP['brass'][2]
    for k in range(4):
        j = m.n(); m.sheet((-.75, 7.2, 5.1), (.75, 21, 5.1), ch[:28], ('x', -22.5, (0, 7.2, 5.1))); m.box((-.7, 6.6, 4.8), (.7, 7.8, 5.9), B); m.turn(j, 'y', 90 * k)
    m.cyl((0, 0), 1.6, 19.4, 20.4, B); m.sheet((-.75, 20.4, 0), (.75, 34, 0), ch[:28]).sheet((0, 20.4, -.75), (0, 34, .75), ch[2:30]); m.ring((0, 35.8, 0), 2.1, .7, .7, B, axis='z')
    fr = []
    for t in range(16):
        i = canvas(16, 32); yy, xx = np.mgrid[0:32, 0:16]
        for q, (o, s_) in enumerate(((5.5, 1), (10, -1))):
            y = (31 - yy) / 31; x = o + s_ * 2.4 * np.sin(y * 7 - 2 * math.pi * t / 16 + q * 2) * y; w = .5 + 2 * y; d = np.abs(xx + .5 - x) / w; al = np.where(d < 1, (1 - d * .6) * np.sin(np.pi * np.clip(y * .96 + .04, 0, 1)) ** .7 * 120, 0); m_ = al > i[..., 3]; i[m_] = np.dstack([np.full_like(al, 226), np.full_like(al, 224), np.full_like(al, 232), al]).astype(np.uint8)[m_]
        fr.append(np.concatenate([np.pad(i, ((0, 0), (8, 8), (0, 0)))]))
    m.anim('smoke', fr, 3); m.sheet((-8, 13, 0), (8, 29, 0), ('smoke', (0, 0, 1, 1)), ('y', 45, (0, 0, 0)), light=3).sheet((0, 13, -8), (0, 29, 8), ('smoke', (0, 0, 1, 1)), ('y', 45, (0, 0, 0)), light=3)
    return m.done(.4)


def _bloom(kind='rose'):
    """Small flower seen from above, 8 x 8."""
    P = {'rose': ('..wWw...|.wWpWww.|wWpPpWw.|WpPpPpWw|wWpPpWWw|.wWpWwg.|gg.ww.gg|.g......', dict(w='ffffff', W='e6eaf4', p='ffe9e4', P='f9cdcd', g='4c8731')), 'yellow': ('...yy...|..yYYy..|.yYooYy.|yYoOOoYy|.yYooYy.|..yYYyg.|.g.yy.gg|gg....g.', dict(y='fcdb45', Y='ffee80', o='f09b34', O='8a3212', g='4c8731'))}[kind]
    return sprite(P[0].split('|'), P[1])


def coffin_child():
    """Small white coffin with gold trim, satin frill and a garland of flowers on the lid; long side to the south, head to the west. 1.2 m long in real size; put it on a table or two chairs."""
    m = M('coffin_child'); W, G = Mat('white', _plate, .7, .6), GOLDP; H = 7.2
    for x0, x1, z in ((-20, -14, 5), (-14, 6, 6.6), (6, 14, 5.6), (14, 20, 4.6)):
        m.box((x0, .8, -z), (x1, H, z), W, grain='x'); m.box((x0 - .3, 0, -z - .35), (x1 + .3, 1, z + .35), G, grain='x')
        fr = canvas(int((x1 - x0) * 2), 5)
        for x in range(fr.shape[1]): fr[0:3 + (x % 4 in (1, 2)), x] = RAMP['white'][5 - (x % 4 == 0) * 2]; fr[0, x] = RAMP['gold'][4]
        for s_ in (-1, 1): m.box((x0 - .3, H, s_ * z - .55 if s_ < 0 else z - .1), (x1 + .3, H + .7, s_ * z + .1 if s_ < 0 else z + .55), G, grain='x'); m.sheet((x0, H - 2.4, s_ * (z + .12)), (x1, H + .1, s_ * (z + .12)), fr)
    for x, z in ((-20, 5), (20, 4.6)): m.box((x - .55 if x < 0 else x - .1, H, -z), (x + .1 if x < 0 else x + .55, H + .7, z), G, grain='z')
    for x0, x1, z in ((-19.4, -13.6, 4.4), (-13.6, 5.6, 6), (5.6, 13.6, 5), (13.6, 19.4, 4)): m.box((x0, H + .3, -z), (x1, H + 1.8, z), W, grain='x').box((x0 + .8, H + 1.8, -z + 1.2), (x1 + .8 * (x1 < 19), H + 3, z - 1.2), W, grain='x')
    m.box((-12, H + 3, -.7), (4, H + 3.5, .7), G, grain='x').box((-8.2, H + 3, -3.6), (-6.8, H + 3.5, 3.6), G, grain='z')
    for x in (-9, 1.6):
        for s_ in (-1, 1): m.box((x, 3.4, s_ * 6.6 - (.5 if s_ < 0 else 0)), (x + 1, 4.6, s_ * 6.6 + (.5 if s_ > 0 else 0)), G).box((x + 3.4, 3.4, s_ * 6.6 - (.5 if s_ < 0 else 0)), (x + 4.4, 4.6, s_ * 6.6 + (.5 if s_ > 0 else 0)), G).box((x - .3, 2.6, s_ * 7.3 - .3), (x + 4.7, 3.4, s_ * 7.3 + .3), G, grain='x')
    A, B = _bloom(), _bloom('yellow')
    for k, (x, z, a, y) in enumerate(((7.4, 0, 0, 0), (9.4, 2, 45, .3), (9.6, -2.2, 22.5, .5), (11.8, .4, -22.5, .2), (6, 2.6, 45, .4), (6.2, -2.6, -22.5, .2), (13.6, -1.6, 45, .4), (13.4, 1.8, 0, .1), (4.4, .4, 22.5, .6))):
        F = B if k % 3 == 1 else A; m.box((x - 1, H + 3, z - 1), (x + 1, H + 3.9 + y, z + 1), Mat('white' if F is A else 'yellow', _smooth, .4), ('y', a, (x, 0, z)) if a else None); m.sheet((x - 2, H + 4 + y, z - 2), (x + 2, H + 4 + y, z + 2), F, ('y', a, (x, 0, z)) if a else None)
    return m.done(.5)


# ================================================================== clockwork, water, paper
def _gear(n, spokes, turns, ramp='brass', size=32):
    """Toothed wheel picture turned by `turns` of a full turn; n teeth."""
    yy, xx = np.mgrid[0:size, 0:size]; c = (size - 1) / 2; r = np.hypot(xx - c, yy - c) / (size / 2); a = (np.arctan2(yy - c, xx - c) / (2 * math.pi) - turns) % 1
    i = canvas(size, size); R = RAMP[ramp]; tooth = (a * n) % 1 < .55; body = (r < .84) | ((r < 1) & tooth); sp = np.abs(((a * spokes) % 1) - .5) / spokes * 2 * math.pi * r < .085
    body &= ~((r > .3) & (r < .62) & ~sp); lit = np.cos(np.arctan2(yy - c, xx - c) + 2.4)
    v = 3.2 + 1.2 * lit * (r > .6) + .6 * (r < .3) - 1.2 * ((r > .62) & (r < .68)); i[body] = tone(ramp, v)[body]; i[r < .1] = R[1]; return i


def clock_dancing():
    """The clockwork ballerina coupled to the works of a clock, dancing without rest: turning wheels, a dial, and a dancer who really spins. 45 cm high in real size."""
    m = M('clock_dancing'); W, B = MAHOGANY, BRASSP; m.box((-10, 0, -7), (10, 1.4, 7), W).box((-9, 1.4, -6), (9, 2.6, 6), W)
    m.box((-7.6, 2.6, -4.2), (7.6, 17, -3.6), B, grain='y')
    for x in (-6.8, 6.8):
        for z in (-3.6, 3.6): m.box((x - .6, 2.6, z - .6), (x + .6, 17, z + .6), BRASS, grain='y') if z > 0 else None
    N = 8; wheel = lambda key, n, sp, d, x, y, z, r: (m.anim(key, [_gear(n, sp, d * t / N / sp) for t in range(N)], 2), m.sheet((x - r, y - r, z), (x + r, y + r, z), (key, (0, 0, 1, 1))), m.sheet((x - r, y - r, z - .45), (x + r, y + r, z - .45), (key, (0, 0, 1, 1))))
    wheel('big', 20, 5, 1, -2.4, 8, -1.6, 5.2); wheel('mid', 12, 4, -1, 4.2, 6.2, -.4, 3.4); wheel('top', 12, 4, 1, 3.4, 12.6, -2.4, 3.6)
    m.box((-3, 7.4, -3.6), (-1.8, 8.6, 1), STEEL, grain='z').box((3.7, 5.7, -3.6), (4.7, 6.7, .4), STEEL, grain='z')
    dial = canvas(20, 20); disc(dial, 10, 10, 10, 10, 'd2a03f'); disc(dial, 10, 10, 8.9, 8.9, 'f6f0e0')
    for q in range(12): a = q * math.pi / 6; dial[int(10 + 7.3 * math.sin(a)), int(10 + 7.3 * math.cos(a))] = rgba('21161a')
    line(dial, 10, 10, 10, 4, '21161a'); line(dial, 10, 10, 14, 12, '21161a'); m.sheet((-6.4, 10.4, 3.9), (-.4, 16.4, 3.9), dial).box((-3.7, 12.9, -3.4), (-3.1, 13.5, 3.8), STEEL, grain='z')
    m.box((-8.2, 16.4, -4.8), (8.2, 17.4, 4.8), W, grain='x'); m.cyl((0, 0), 4.4, 17.4, 18.2, BRASS); m.box((8.8, 6, -.4), (11.4, 6.8, .4), STEEL).box((11, 4.4, -.5), (11.8, 8.4, .5), BRASS)
    SK = Mat('skin', _smooth, .2, 1.4); TU = Mat('pink', lambda c: 4.4 + 1.1 * np.sin(np.arctan2(c.W[..., 0], c.W[..., 2]) * 14) - .8 * (np.hypot(c.W[..., 0], c.W[..., 2]) < 2), .3)
    m.box((-.45, 18.2, -.45), (.45, 19.6, .45), Mat('pink', _smooth, .2)).box((-.6, 19.6, -.6), (.6, 25.4, .6), Mat('white', _smooth, .3), grain='y')
    m.cyl((0, 0), 4.3, 25.3, 25.9, TU, capmat=TU); m.box((-2.6, 25.9, -2.6), (2.6, 26.4, 2.6), TU)
    m.box((-1.1, 26.2, -.9), (1.1, 29.8, .9), Mat('pink', _cloth, .4, -.4), grain='y').box((-.4, 29.8, -.4), (.4, 30.6, .4), SK)
    sw = canvas(16, 16); sw[:6, :6] = sprite(['hhhhhh', 'hssssh', 'sbssbs', 'sksskS', 'psssps', 'ssrrsS'], dict(h='34241f', s='f8dfc6', S='dca883', b='4b3627', k='21161a', p='eeabb2', r='c93c33')); sw[:6, 6:10] = tone('hair', np.array([[4, 3, 2, 3]] * 6)); sw[:6, 10:] = tone('hair', np.array([[4, 4, 3, 3, 2, 2]] * 6))
    sw[8:, :4] = tone('skin', np.array([[6, 6, 5, 4]] * 8)); sw[8:, 4:8] = tone('white', np.array([[6, 5, 5, 3]] * 8)); sw[8:, 8:12] = tone('pink', np.array([[5, 4, 4, 2]] * 8))
    for k in range(8):
        key = m.anim(f'pose{k}', [sw if t == k else canvas(16, 16) for t in range(8)], 4); u = lambda x, y, w, h: (key, (x / 16, y / 16, (x + w) / 16, (y + h) / 16)); face, hair, back, sk, wh, pk = u(0, 0, 6, 6), u(6, 0, 4, 6), u(10, 0, 6, 6), u(0, 8, 4, 8), u(4, 8, 4, 8), u(8, 8, 4, 8)
        i = m.n(); m.box((-1.4, 30.4, -1.3), (1.4, 33.4, 1.4), None, paint={'all': hair, 'south': face}).box((-.7, 32.8, -2), (.7, 34.2, -.6), None, paint={'all': back})
        m.box((-.5, 24, -8.6), (.5, 25, -.8), None, paint={'all': wh}).box((-.45, 24.1, -10), (.45, 24.9, -8.6), None, paint={'all': pk})
        m.box((-.4, 28.8, .8), (.4, 29.6, 6), None, paint={'all': sk}).box((1, 28.8, -.4), (5.6, 29.5, .4), None, paint={'all': sk}); m.turn(i, 'y', 45 * k)
    return m.done(.2)


def _glass(tint='dcf0f8', a=28):
    """Clear glass: faint body, bright edges and one diagonal glint."""
    pal = np.array([rgba(tint, a), rgba('ffffff', 130), rgba('eaf6fb', 60)], np.uint8)
    class G(Mat):
        def __call__(self, c):
            i = np.empty((c.h, c.w, 4), np.uint8); i[:] = pal[0]; d = c.iu * 1. + c.iv * .6 - c.h * .25; i[(d > c.w * .22) & (d < c.w * .22 + 1.2) & (c.iv > 1) & (c.iv < c.h * .7)] = pal[1]
            if c.w > 2: i[:, 0] = i[:, -1] = pal[2]
            return i
    return G('white', None)


def dentures_glass():
    """Melquiades' false teeth in a glass of water, and the plant with tiny yellow flowers that took root in them. 25 cm high in real size; clear parts are translucent."""
    m = M('dentures_glass'); GM = Mat('coral', _smooth, .8, -.4)
    tee = lambda n: tone('ivory', np.array([[6, 6, 3] * n, [6, 6, 3] * n, [6, 5, 2] * n]))
    def denture(y, up):
        i = m.n(); a, b, c, d = (y, y + 1.3, y + 1.3, y + 2.6) if up else (y + 1.3, y + 2.6, y, y + 1.3)
        m.box((-2.9, a, 1.2), (2.9, b, 3), GM).box((-3.1, c, 1.6), (3.1, d, 3.25), IVORY, paint={'south': tee(6), 'up': tee(6)[:1], 'down': tee(6)[:1]})
        for sx in (-1, 1): m.box((sx * 3.3 - .7, a, -2.8), (sx * 3.3 + .7, b, 1.8), GM).box((sx * 3.4 - .75, c, -2.6), (sx * 3.4 + .75, d, 1.9), IVORY, paint={'east': tee(4), 'west': tee(4)})
        if not up: m.box((-2.6, b - .7, -2.4), (2.6, b, 1.2), GM)
        return i
    denture(1.5, True); i = denture(4.7, False); m.turn(i, 'x', -22.5, (0, 5.2, -2.6))
    lf = sprite(['g...g...g...g...', '.g.g..g..g.g..g.', '..gGgg.gg.g.gg..', '.g.gGgGgGgGgGg.g', 'g.g..g..g..g..g.', '...g..g...g..g..'], dict(g='4c8731', G='316828'))
    st = canvas(12, 34)
    for y in range(34): x = 6 + 2.4 * math.sin(y / 6.); st[y, int(x)] = rgba('4c8731') if y % 3 else rgba('6fa53c'); st[y, int(x) + 1] = rgba('1f4a22') if y % 2 else st[y, int(x) + 1]
    for y in range(4, 32, 5): paste(st, sprite(['.gG', 'gG.'] if y % 2 else ['Gg.', '.Gg'], dict(g='6fa53c', G='316828')), 1 + 5 * (y % 2), y)
    m.sheet((-3, 6, -.6), (3, 23, -.6), st).sheet((1.4, 5.5, -3.4), (1.4, 22.5, 2.6), st[:, ::-1]).sheet((-4, 7.4, 0), (4, 10.4, 0), lf).sheet((0, 8, -4), (0, 11, 4), lf)
    fl = sprite(['.yy.yy.', 'yYyyYyy', 'yyYoYyy', '.yooOy.', 'yyYoYyy', 'yYy.yYy', '.y...y.'], dict(y='fcdb45', Y='ffee80', o='f09b34', O='8a3212'))
    for x, y, z, a in ((-.4, 22.8, -.6, 0), (1.4, 21.4, 1.6, 45), (-2.4, 19.6, -.4, -22.5), (3.2, 17.4, -1, 22.5), (.4, 18.4, 1.8, 0), (-3.6, 16.4, 1.4, 45)):
        m.box((x - .75, y - .5, z - .75), (x + .75, y + .5, z + .75), Mat('yellow', _smooth, .5, .6), ('y', a, (x, y, z)) if a else None); m.sheet((x - 1.75, y + .55, z - 1.75), (x + 1.75, y + .55, z + 1.75), fl, ('y', a, (x, y, z)) if a else None)
    for x, y, z, l in ((3.2, 17, -1, 7.6), (-3.6, 16, 1.4, 6)): m.box((x - .2, y - l, z - .2), (x + .2, y, z + .2), Mat('leaf', _smooth, .2, -.6), grain='y')
    wat = np.tile(rgba('8fcfe0', 40), (7, 1)).astype(np.uint8); wat[4:, 3] = 74; m.cyl((0, 0), 4.7, 1.1, 12.2, Mat(wat, lambda c: 3 + (noise(c.X / 2, c.Y / 5, c.Z / 2) > .4), 0), capmat=Mat(wat, lambda c: 4 + (noise(c.X / 2, c.Z / 2) > .3), 0))
    G = _glass(); m.cyl((0, 0), 5.3, 0, 15.4, G, cap=False); m.cyl((0, 0), 5.2, 0, 1, _glass('d8eef6', 120), capmat=Mat(np.tile(rgba('d8eef6', 110), (7, 1)).astype(np.uint8), lambda c: 3, 0))
    m.ring((0, 15.6, 0), 5.45, .5, .5, Mat(np.tile(rgba('f4fbfd', 190), (7, 1)).astype(np.uint8), lambda c: 3, 0)); return m.done(.17)


def ash_cross():
    """The cross of ash that never washed off: a smudge facing south, 16 pixels high. On a forehead use scale .1 to .15 and set it a hair in front; on a wall any size."""
    m = M('ash_cross'); i = canvas(32, 32); yy, xx = np.mgrid[0:32, 0:32]
    v = np.abs(xx - 15.5 - 1.2 * noise(yy / 5, 3)) - (3.1 + 1.1 * noise(yy / 3.1, 9)) * (1 - .25 * (yy > 24)); h = np.abs(yy - 11.5 - 1.1 * noise(xx / 5, 13)) - (2.9 + 1.2 * noise(xx / 3.3, 19)); d = np.where((yy > 1) & (yy < 30), v, 9); e = np.where((xx > 4) & (xx < 27), h, 9); d = np.minimum(d, e); g = noise(xx / 1.7, yy / 1.7, 4)
    for lim, a, t in ((2.2, 70, 3), (1.0, 130, 2), (0, 205, 1), (-1.3, 240, 0)): q = (d + g * 1.1) < lim; i[q] = tone('ash', t + .9 * (g > .35))[q]; i[q, 3] = a
    m.sheet((-8, 0, 0), (8, 16, 0), i, faces='south'); rng = np.random.default_rng(8)
    for k in range(14):
        x, y = ((rng.uniform(-1.2, 1.2), rng.uniform(1.5, 14.5)) if k % 2 else (rng.uniform(-5, 5), 10.2 + rng.uniform(-1, 1))); w = rng.uniform(.3, .8); m.box((x - w, y - w * .6, 0), (x + w, y + w * .6, .15 + .2 * w), Mat('ash', _smooth, .5, -1.4), ('z', [0, 22.5, 45, -22.5][k % 4], (x, y, 0)) if k % 4 else None)
    return m.done(.15)


def _peso(num='4711'):
    """One-peso note, 48 x 24 dots."""
    yy, xx = np.mgrid[0:24, 0:48]; i = tone('leaf', 5.6 + .5 * np.sin(xx / 2.1 + 2 * np.sin(yy / 3.)) - .3 * (yy % 3 == 0)); D = RAMP['green'][1]; i[1, 1:-1] = i[-2, 1:-1] = D; i[1:-1, 1] = i[1:-1, -2] = D; i[0] = i[-1] = RAMP['paper'][5]; i[:, 0] = i[:, -1] = RAMP['paper'][5]
    disc(i, 24, 12, 8.5, 9, '235636'); disc(i, 24, 12, 7.4, 8, 'cbe084'); paste(i, sprite(['.hhhhh.', 'hhhhhhh', 'hsssssh', 'hbssbs.', '.sssSs.', '.hhhhs.', '..sss..', '.ccccc.', 'ccccccc', 'ccccccc'], dict(h='173c2a', s='b0cd85', S='7dad62', b='0e2620', c='367343')), 21, 6)
    for x in (4, 37): paste(i, sprite(['..##.', '.###.', '..##.', '..##.', '..##.', '..##.', '.####'], {'#': '173c2a'}), x + (x > 9), 3)
    digits(i, 31, 16, num, 'a82429'); line(i, 4, 18, 13, 18, '367343'); line(i, 4, 20, 11, 20, '367343'); return i


def money_bundle():
    """Bundles of one-peso notes with paper bands, a roll tied with string and loose notes, enough to paper a house. For a table or a floor."""
    m = M('money_bundle'); P = Mat('leaf', _smooth, .3)
    def b(x, y, z, h, a=0, band=True, num='4711'):
        i = m.n(); n = max(1, round(h * 2)); e = lambda w: tone('sage', np.where(np.arange(n)[:, None] % 2, 3.4, 5.2) + .5 * noise(np.arange(w)[None] / 3, np.arange(n)[:, None] * 3.))
        m.box((x - 6, y, z - 3), (x + 6, y + h, z + 3), P, paint={'up': _peso(num), 'south': e(24), 'north': e(24), 'east': e(12), 'west': e(12)})
        if band: m.box((x - 1.4, y - .02, z - 3.15), (x + 1.4, y + h + .12, z + 3.15), PAPER, grain='z', lift=.6)
        if a: m.turn(i, 'y', a, (x, 0, z))
    for x, y, z, a, q in ((-6.4, 0, -4, 0, '1899'), (6.2, 0, -4.6, 0, '0317'), (-6.6, 2.3, -3.8, 0, '2041'), (5.8, 2.3, -4.2, 22.5, '5512'), (-5.4, 4.6, -3.6, -22.5, '7730'), (-7, 0, 4.8, 22.5, '0608')): b(x, y, z, 2.2, a, True, q)
    for x, z, a, y in ((4, 4.4, -22.5, 0), (9, 6.8, 45, .1), (-.6, 9.4, 0, .2), (3.4, 9, 22.5, .3)): b(x, y, z, .12, a, False, '1967')
    rl = lambda c: 4.4 + 1.2 * np.cos(np.hypot(c.W[..., 1] - 1.9, c.W[..., 2] - 4.8) * 4.4)      # the note rolled up, seen from the end
    m.cyl((1.9, 4.8), 1.8, 5, 13, Mat('leaf', _smooth, .5, 1), axis='x', paint={f: Mat('leaf', rl, 0) for f in ('west', 'east')}); m.cyl((1.9, 4.8), 1.95, 8.4, 9.4, Mat('red', _smooth, .4), axis='x'); return m.done(.24)


def poly(i, pts, color):
    im = Image.new('1', (i.shape[1], i.shape[0])); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1); m = np.array(im); i[m] = rgba(color) if isinstance(color, str) else color[m]; return i


def _poster(name, art):
    """A sheet of printed paper 1 x 1.5 blocks nailed to a wall, its lower edge curling away; hang its back (z = 0 side) against the wall."""
    m = M(name); h = art.shape[0]; old = noise(np.arange(64)[None] / 7, np.arange(h)[:, None] / 7, 8) > .52; art[old & (np.arange(h)[:, None] % 3 < 2)] = (art[old & (np.arange(h)[:, None] % 3 < 2)] * [.94, .91, .84, 1]).astype(np.uint8)
    for x, y, r in ((0, 0, 3), (63, 0, 2), (0, h - 1, 2), (63, h - 1, 5)): yy, xx = np.mgrid[0:h, 0:64]; art[np.abs(xx - x) + np.abs(yy - y) < r] = 0
    art[h // 2: h // 2 + 3, 0] = 0; art[20:22, 63] = 0; bk = tone('paper', 3.6 + .7 * noise(np.arange(64)[None] / 9, np.arange(h)[:, None] / 9)); bk[art[..., 3] == 0] = 0
    m.box((-8, 4, 0), (8, 24, .14), PAPER, paint={'south': art[:80], 'north': bk[:80, ::-1]}, faces='north south'); m.box((-8, 0, .14), (8, 4, .14), None, ('x', -22.5, (0, 4, .14)), faces='north south', paint={'south': art[80:], 'north': bk[80:, ::-1]})
    for x, y in ((-7, 23), (7, 23.1), (-7.1, 5), (7, 5.2), (0, 23.2)): m.box((x - .35, y - .35, .05), (x + .35, y + .35, .5), IRON)
    return m.done(1.)


es.picture('poster_circus', '大马戏\n今晚广场')


def poster_circus():
    """Poster of the circus that paraded past the colonel: elephant with a golden woman, bear with a spoon. 1 x 1.45 blocks, thin, faces south; its back is the wall side."""
    i = canvas(64, 96, 'f0d9a0', 255); yy, xx = np.mgrid[0:96, 0:64]; a = np.degrees(np.arctan2(yy - 52, xx - 32)) % 30; i[a < 15] = rgba('e8a94e'); r = np.hypot(xx - 32, yy - 52); i[(r < 27)] = rgba('f7e7b8'); i[(r < 27) & (a < 15)] = rgba('f3cf7e')
    i[72:] = rgba('7f1624'); i[72:74] = rgba('fdcf47'); poly(i, [(0, 72), (64, 72), (64, 78), (54, 75), (32, 73), (10, 75), (0, 78)], 'c27a17')
    # elephant
    E, Ed, El = '7d7f96', '4c4c66', 'a9abc0'
    for x in (15, 21, 30, 36): i[62:77, x:x + 5] = rgba(E if x in (15, 36) else Ed); i[75:77, x:x + 5] = rgba('d8d3dc')
    disc(i, 27, 56, 15, 11, E); disc(i, 26, 52, 12, 6, El); disc(i, 27, 58, 14, 8, E); disc(i, 43, 48, 8, 8, E); disc(i, 41, 45, 4, 3, El); line(i, 12, 54, 9, 64, Ed); i[63:66, 8:10] = rgba(Ed)
    for q in range(26): t = q / 25; X, Y = 48 + 8 * math.sin(t * 2.6), 51 - 2 * t + 14 * math.sin(t * 3.0) * (1 - t) - 17 * t * t; disc(i, X, Y, 3.2 - 1.7 * t, 3.2 - 1.7 * t, E if q % 3 else El)
    disc(i, 37, 49, 5, 7.4, Ed); disc(i, 36.4, 48.4, 4, 6.4, '66687f'); i[46, 45:47] = rgba('21161a'); line(i, 47, 54, 53, 56, 'fffaee', 2)
    poly(i, [(17, 46), (34, 46), (36, 60), (15, 60)], 'c93c33'); i[58:60, 15:36] = rgba('fdcf47'); i[46:48, 17:34] = rgba('fdcf47'); i[60:62, 16:36:3] = rgba('fdcf47'); disc(i, 25.5, 53, 3.5, 3.5, 'fdcf47'); disc(i, 25.5, 53, 1.8, 1.8, '22427d')
    poly(i, [(39, 40), (47, 40), (46, 43), (40, 43)], 'c93c33')
    lady = sprite(['....y....', '...yYy...', '...hhh...', '..hssh...', '...ss..Y.', '..YyYyYs.', '.sYyYyY..', '.s.YyYo..', 's..yYyo..', '..yYyYyo.', '..yYyYyYo', '.yYyYyYyo'], dict(y='fdcf47', Y='ffe98a', o='c27a17', h='34241f', s='ecc4a2')); paste(i, lady, 38, 29)
    bear = sprite(['.b.ww.b..', 'bbwwwwbb.', '.wbbbbw..', '.bkbbkb..', '.bbnnbb.y', '..bbbb..y', '.rrrrrrby', 'brwwwwrby', 'brwwwwr.y', '.rwwwwr..', '.rwwwwr..', '.rrrrrr..', '.bb..bb..', 'yyy..yyy.'], dict(b='6f4424', w='fafaf9', k='21161a', n='34241f', r='3060a1', y='e8c892')); paste(i, bear, 51, 62)
    clown = sprite(['...r...', '..rrr..', '.owwwo.', '.okwko.', '..wrw..', 'yyrrryy', '..yby..', '.bbybb.', '.yb.yb.', 'rr...rr'], dict(r='c93c33', w='fafaf9', o='f09b34', k='21161a', y='fcdb45', b='4884be')); paste(i, clown, 2, 67)
    for x, y in ((6, 30), (56, 28), (10, 42), (58, 44)): paste(i, sprite(['..y..', '.yYy.', 'yYYYy', '.yYy.', '.y.y.'], dict(y='c93c33', Y='fdcf47')), x - 2, y - 2)
    i[:24] = rgba('a82429'); i[23:25] = rgba('fdcf47'); i[25] = rgba('570e20')
    for x in range(0, 64, 8): disc(i, x + 4, 26, 4.2, 4.2, 'a82429' if x // 8 % 2 else 'f7e7b8')
    a, e = latin(i, None, 8, 'GRAN', 'f7e7b8', 'mini', 1); i[5, 4:a - 3] = i[5, e + 3:60] = rgba('fdcf47'); latin(i, None, 22, 'CIRCO', 'ffe98a', 'ROCKEB.TTF', 16, '570e20', deep=2)
    latin(i, None, 87, 'ESTA NOCHE', 'ffe98a', 'game', 1); latin(i, None, 94, 'EN LA PLAZA', 'f7e7b8', 'mini', 1); i[0] = i[-1] = rgba('f6ecd6'); i[:, 0] = i[:, -1] = rgba('f6ecd6'); return _poster('poster_circus', i)


es.picture('poster_company', '香蕉公司\n招工 日结')


def poster_company():
    """Recruiting poster of the banana company: a hand of bananas, a white ship, palms and a big sun. 1 x 1.45 blocks, thin, faces south; its back is the wall side."""
    i = canvas(64, 96, '2f8f8f', 255); yy, xx = np.mgrid[0:96, 0:64]
    for y, c in ((0, '1f6f78'), (22, '2f8f8f'), (30, '67b3a0'), (37, 'b8d6a8'), (43, 'f0e2a8')): i[y:] = rgba(c)
    r = np.hypot(xx - 40, yy - 46); a = np.degrees(np.arctan2(yy - 46, xx - 40)) % 24; i[(a < 9) & (yy < 50) & (yy > 21) & (r > 15)] = (i[(a < 9) & (yy < 50) & (yy > 21) & (r > 15)] * .8 + np.array([250, 232, 170, 255]) * .2).astype(np.uint8); disc(i, 40, 46, 14, 14, 'f6b04a'); disc(i, 40, 46, 11.5, 11.5, 'fbd06a')
    i[50:] = rgba('1f6f86'); i[50:52] = rgba('8fd0c0')
    for q, (x, y, w) in enumerate(((3, 55, 9), (20, 53, 12), (44, 56, 14), (30, 59, 8), (50, 61, 10), (8, 61, 8))): i[y, x:x + w] = rgba('6cc0bc')
    poly(i, [(26, 48), (60, 48), (56, 55), (30, 55)], 'fafaf9'); i[53:55, 29:58] = rgba('c93c33'); i[44:48, 34:54] = rgba('eef1f4'); i[45, 35:54:3] = rgba('22427d'); i[50, 30:58:3] = rgba('22427d')
    for x in (38, 45): i[37:44, x:x + 4] = rgba('fcdb45'); i[37:39, x:x + 4] = rgba('21161a')
    for q in range(12): disc(i, 40 - q * 2.2, 34 - q * .7, 1.6 + q * .24, 1.4 + q * .2, 'e6eaf4' if q % 3 else 'c3ccdc')
    line(i, 31, 40, 31, 48, '573a20'); line(i, 57, 41, 57, 48, '573a20')
    poly(i, [(0, 60), (18, 58), (64, 66), (64, 96), (0, 96)], '235636'); poly(i, [(0, 66), (30, 64), (64, 72), (64, 96), (0, 96)], '173c2a')
    def palm(x, y, h, k):
        line(i, x, y, x + 2, y - h, '573a20', 2)
        for an in (200, 225, 250, 290, 320, 345):
            for t in np.linspace(0, 1, 12): X, Y = x + 2 + k * t * math.cos(math.radians(an)), y - h + k * t * math.sin(math.radians(an)) + 7 * t * t * k / 12; disc(i, X, Y, 1.6 * (1 - t) + .8, 1.1, '367343' if an > 270 else '1f4a22')
    palm(6, 66, 26, 11); palm(16, 64, 15, 8)
    for (cx, cy), (tx, ty) in (((36, 68), (58, 62)), ((34, 76), (57, 70)), ((28, 80), (50, 76)), ((21, 80), (40, 80)), ((15, 76), (28, 80))):      # the hand of bananas, the nearest last
        P = [((1 - t) ** 2 * 15 + 2 * t * (1 - t) * cx + t * t * tx, (1 - t) ** 2 * 59 + 2 * t * (1 - t) * cy + t * t * ty) for t in np.linspace(0, 1, 44)]
        for w0, w1, c, up in ((1.5, 2.8, '57301d', 0), (.8, 2.6, 'cf9417', 0), (.5, 2.1, 'fcdb45', .8), (0, .8, 'fffbcb', 1.6)):
            for n, (X, Y) in enumerate(P): t = n / 43; w = w0 + w1 * math.sin(math.pi * min(1, .1 + t * .84)) ** .7; disc(i, X, Y - up, w, w, c if .16 < t < .93 else '57301d' if t >= .93 else '6fa53c') if c != 'fffbcb' or .3 < t < .8 else None
    poly(i, [(7, 50), (14, 49), (20, 58), (19, 66), (12, 65)], '316828'); poly(i, [(8, 51), (12, 50), (17, 58), (14, 62)], '9ac355'); i[49:51, 7:14] = rgba('57301d')
    i[:24] = rgba('f6ecd6'); i[23] = rgba('c93c33'); i[21] = rgba('c93c33'); latin(i, None, 11, 'COMPAÑÍA', 'c93c33', 'BOD_B.TTF', 11); latin(i, None, 20, 'BANANERA', 'c93c33', 'BOD_B.TTF', 11)
    i[80:] = rgba('c93c33'); i[80] = rgba('f6ecd6'); latin(i, None, 89, 'TRABAJO', 'ffee80', 'BOD_B.TTF', 11); latin(i, None, 95, 'PAGO DIARIO', 'fafaf9', 'mini', 1); i[0] = i[-1] = rgba('f6ecd6'); i[:, 0] = i[:, -1] = rgba('f6ecd6'); return _poster('poster_company', i)


# ================================================================== animals
def _wing(size=32):
    """Right wing of a yellow butterfly, body side left, head side down (south)."""
    i = canvas(size, size); yy, xx = np.mgrid[0:size, 0:size]; k = size / 32; x, y = xx / k, yy / k
    f = ((x - 13) / 15.5) ** 2 + ((y - 20.5 + x * -.12) / 8.8) ** 2 < 1; f |= (np.abs(y - 22) < 5 + x * .06) & (x < 14); h = ((x - 8.5) / 9.6) ** 2 + ((y - 7.5) / 7.8) ** 2 < 1; w = f | h
    r = np.hypot(x + 1, y - 15); a = np.degrees(np.arctan2(y - 15, x + 1)); v = 4.4 - .055 * r + .5 * (h & ~f) + .35 * noise(x / 5, y / 5); i[w] = tone('yellow', v)[w]
    i[w & (np.abs((a % 17) - 8.5) < 24 / np.maximum(r, 6)) & (r > 5)] = RAMP['yellow'][3]; e = w & ~(np.roll(w, 1, 0) & np.roll(w, -1, 0) & np.roll(w, -1, 1)); e2 = w & (r > 25.5) & f
    i[e2] = tone('orange', 3.4 - (r > 27.5))[e2]; i[e] = RAMP['hair'][3]; i[w & (np.hypot(x - 15, y - 19) < 1.3)] = RAMP['orange'][2]; i[w & (np.hypot(x - 10, y - 5) < 1.3)] = RAMP['orange'][3]; i[~w] = 0; return i


def _butterfly(name, phase, ticks, cyc=(67.5, 45, 22.5, 0, -22.5, 0, 22.5, 45)):
    m = M(name); D = Mat('hair', _fur, .5, .3); w = _wing(); blank = canvas(32, 32); s = 7.6
    m.box((-.55, -.55, -3.6), (.55, .5, .6), D, grain='z').box((-.75, -.6, .4), (.75, .75, 2.8), Mat('yellow', _fur, .4, -1.4), grain='z').box((-.6, -.4, 2.8), (.6, .7, 4), D)
    for x in (-.35, .35): m.box((x - .1, .5, 4), (x + .1, .7, 7), D, ('y', 22.5 if x > 0 else -22.5, (x, .5, 4))).box((x * 2.9 - .22, .4, 6.4), (x * 2.9 + .22, .85, 6.9), D)
    for x in (-.62, .42): m.box((x, .1, 3.2), (x + .2, .5, 3.7), flat('fdcf47'))
    for a in sorted(set(cyc)):
        key = m.anim(f'w{int((a + 90) * 10)}', [w if cyc[(t + phase) % len(cyc)] == a else blank for t in range(len(cyc))], ticks) if len(cyc) > 1 else None
        i = m.n(); m.sheet((.3, .2, -s), (.3 + 2 * s, .2, s), (key, (0, 0, 1, 1)) if key else w, ('z', a, (.3, .2, 0))); m.mirror(i)
    return m.done(.3, len(cyc) == 1)


def butterfly():
    """Yellow butterfly of Mauricio Babilonia, beating its wings (the wings really move). Flies south. Drawn 1.9 blocks wide: use scale .2 to .35 in the air; its middle is its body."""
    return _butterfly('butterfly', 0, 2)


def butterfly_b():
    """The same out of step and slower, so that a cloud of them does not beat in time."""
    return _butterfly('butterfly_b', 3, 3)


def butterfly_c():
    """A third rhythm: gliding between short beats."""
    return _butterfly('butterfly_c', 0, 2, (22.5, 22.5, 22.5, 22.5, 45, 67.5, 45, 0, -22.5, 0, 22.5, 22.5))


def butterfly_rest():
    """Yellow butterfly sitting with half-raised wings, no animation: for lamps, screens, walls (pitch=90, head down) and the dead one on the floor."""
    return _butterfly('butterfly_rest', 0, 0, (45,))


def _leg(m, s, p, a1, l1, a2, l2, t, mat, tip=None):
    """Jointed leg sideways from p on side s (+1 east): first piece climbs by a1 degrees from the horizontal, second falls to a2."""
    e = m.rod(p, 'z', -s * (90 - a1), l1, t, mat); return m.rod(e, 'z', -s * (90 - a2), l2, t * .8, tip or mat)


def scorpion():
    """Black scorpion, sting raised, claws open to the south. Drawn 1.8 blocks long: scale .12 is a big real one, .2 to .3 reads well on a floor or wall."""
    m = M('scorpion'); B = Mat('black', _plate, 1.4, .4); A = Mat('hair', _smooth, .9, -.2); sg = Mat('rust', _smooth, .8, -.6)
    m.box((-3, 2.2, 2), (3, 4.6, 7.4), B, grain='z').box((-2.3, 2.4, 7.2), (2.3, 4.2, 8.6), B)
    for x in (-.9, .3): m.box((x, 4.5, 5.6), (x + .6, 5, 6.2), flat('b8501f'))
    for q, (w, h) in enumerate(((3.2, 4.9), (3.5, 5.1), (3.4, 5), (3, 4.7), (2.4, 4.4))): m.box((-w, 2, 2 - 2.2 * (q + 1)), (w, h, 2.15 - 2.2 * q), B, grain='x')
    y, z = 3.4, -8.8
    for q, (an, l) in enumerate(((22.5, 3.4), (45, 3.4), (67.5, 3.4), (112.5, 3.4), (157.5, 3.2))):       # tail climbing over the back
        w = 1.45 - .08 * q; t = math.radians(an); m.box((-w, y - w, z - l), (w, y + w, z + .3), B, ('x', an, (0, y, z)), grain='z'); y, z = y + l * math.sin(t), z - l * math.cos(t)
    m.box((-1.6, y - 1.6, z - .4), (1.6, y + 1.3, z + 2.4), sg, ('x', 22.5, (0, y, z))); m.rod((0, y - .4, z + 2), 'x', 135, 3, .8, IRON)
    for s_ in (-1, 1):
        for q, z0 in enumerate((5.8, 3.4, 1, -1.6)): _leg(m, s_, (s_ * 2.8, 3, z0 - .4), 45 if q % 2 else 22.5, 3.6 + .3 * q, -45, 6.4 if q % 2 else 5.6, .8, A)
        i = m.n(); m.box((s_ * 2, 2.8, 7), (s_ * 2 + 1.3 * s_, 4, 11), B, ('y', s_ * 45, (s_ * 2, 3, 7)), grain='z')
        x, z0 = s_ * 5.6, 9.6; m.box((x - .9, 2.7, z0 - .4), (x + .9, 4.3, z0 + 3), B, grain='z').box((x - 1.7, 2.4, z0 + 2.6), (x + 1.7, 5, z0 + 6.6), B, grain='z')
        m.box((x + (.5 if s_ > 0 else -1.6), 2.8, z0 + 6.4), (x + (1.6 if s_ > 0 else -.5), 4.4, z0 + 10.6), B, grain='z').box((x - (1.6 if s_ > 0 else -.6), 2.9, z0 + 6.4), (x - (.6 if s_ > 0 else -1.6), 4.1, z0 + 9.8), A, ('y', -s_ * 22.5, (x - s_ * 1.1, 3, z0 + 6.4)), grain='z')
    return m.done(.2)


_ANT = [sprite(r, dict(b='7f1624', d='35081a', h='a82429', l='8a4a3a')) for r in (['..d..', '.dbd.', '.dbd.', 'l.d.l', '.lhl.', 'l.hl.', '.lh.l', '.dbd.', '.l.l.'], ['..d..', '.dbd.', '.dbd.', '.ld..', 'l.hl.', '.lh.l', 'l.hl.', '.dbd.', 'l...l'])]


def ants_trail():
    """Trail of red ants on the march to the south, some carrying leaf and crumbs: a flat animated picture 1 x 1 block, repeats seamlessly north-south; lies .05 pixel above the floor. On a wall facing south: pitch=90 marches down, yaw=180 with pitch=-90 marches up. Scale .5 looks right."""
    m = M('ants_trail'); fr = []
    for t in range(32):
        i = canvas(32, 32)
        for q, (x, y0, cargo) in enumerate(((4, 3, 0), (11, 0, 'leaf'), (5, 14, 0), (13, 11, 0), (20, 6, 'leaf'), (6, 24, 'crumb'), (12, 21, 0), (21, 17, 0), (19, 27, 0), (25, 1, 0), (26, 13, 'crumb'), (25, 23, 0))):
            y = (y0 + t) % 32; X = x + int(round(1.4 * math.sin(2 * math.pi * y / 32 + q))); a = _ANT[(t + q) % 2]
            for d in (-32, 0, 32):
                paste(i, a, X, y + d)
                if cargo: paste(i, sprite(['.gg', 'gGg', 'gg.'], dict(g='6fa53c', G='316828')) if cargo == 'leaf' else sprite(['ww', 'wW'], dict(w='fafaf9', W='c4b498')), X + 1, y + d + 8)
        fr.append(i)
    m.anim('march', fr, 2); m.box((-8, .05, -8), (8, .05, 8), None, faces='up', paint={'up': ('march', (0, 0, 1, 1))}); m.box((-.05, 0, -.05), (.05, .02, .05), flat('57301d'), faces='up'); return m.done(.5)


def ants_cluster():
    """Swarm of big red ants, the ground below alive with small ones (animated). Lies on the floor round a crumb of sweet bread, .7 block across at scale .5; the end of a trail."""
    m = M('ants_cluster'); rng = np.random.default_rng(12); fr = []; P = [(rng.uniform(3, 29), rng.uniform(3, 29), rng.integers(4)) for _ in range(34)]; P = [q for q in P if math.hypot(q[0] - 16, q[1] - 16) < 14]
    for t in range(8):
        i = canvas(32, 32)
        for q, (x, y, r) in enumerate(P): a = np.rot90(_ANT[(t + q) % 2], r); d = [(0, 1), (1, 0), (0, -1), (-1, 0)][r]; w = abs(((t + q) % 8) - 4) - 2; paste(i, a, int(x + d[0] * w) - 3, int(y + d[1] * w) - 3)
        fr.append(i)
    m.anim('swarm', fr, 3); m.box((-8, .05, -8), (8, .05, 8), None, faces='up', paint={'up': ('swarm', (0, 0, 1, 1))})
    H, D = Mat('red', _smooth, 1, .4), Mat('crimson', _plate, 1.4, -.8); L = sprite(['l....l....l', '.l...l...l.', '..l..l..l..', '...l.l.l...', '....lll....', '...l.l.l...', '..l..l..l..', '.l...l...l.', 'l....l....l'], dict(l='480f24'))
    m.box((-2, 0, -1.6), (2, 1.8, 1.8), Mat('straw', _smooth, .8, .8)).box((-1.4, 1.8, -1), (1, 2.6, 1.2), Mat('straw', _smooth, .8, .8))       # a crumb of sweet bread
    for q, (r, a) in enumerate(((4.4, 0), (4.5, 45), (4.3, 112.5), (4.6, 157.5), (4.4, 202.5), (4.5, 270), (4.4, 315), (9, 22.5), (9.2, 90), (8.8, 247.5), (8.8, 180))):
        i = m.n(); y = .7; m.box((-.75, y, r + 1), (.75, y + 1.3, r + 3), D, grain='z').box((-.35, y + .1, r - .6), (.35, y + .8, r + 1.1), H, grain='z').box((-.6, y + .1, r - 1.8), (.6, y + 1.1, r - .5), H)
        m.sheet((-2.3, y + .3, r - 1.4), (2.3, y + .3, r + 1.6), L).sheet((-.9, y + .9, r - 3), (.9, y + .9, r - 1.8), sprite(['l..l', 'l..l', '.ll.'], dict(l='480f24'))); m.turn(i, 'y', a)
    return m.done(.5)


def _tropical(name, body, band, fin, k=0):
    m = M(name); hs = [1.7, 3.2, 4.4, 5.1, 5.3, 5, 4.2, 3.1, 2]; ws = [.8, 1.25, 1.65, 1.8, 1.8, 1.6, 1.3, .9, .6]; R, B, F = RAMP[body], RAMP[band], RAMP[fin]
    pal = np.concatenate([R, B])
    def skin(c):
        z = c.W[..., 2]; y = np.abs(c.W[..., 1]) if c.W.ndim else 0; st = (np.abs(z - 4.6 - y * .12) < .9) | (np.abs(z - .4 - y * .18) < 1.25) | (np.abs(z + 5.2) < .8); v = 3.8 + .28 * c.W[..., 1] + .5 * ((np.floor(z * 2) + np.floor(c.W[..., 1] * 2)) % 2 == 0) * (y < 4); return np.clip(v, 0, 6) + 7 * st
    S = Mat(pal, skin, 0)
    for q, (h, w) in enumerate(zip(hs, ws)): z = 7.6 - 1.8 * q; m.box((-w, -h, z - 1.8), (w, h, z + .1), S, grain='y')
    m.box((-.5, -.9, 7.6), (.5, .7, 8.6), Mat(body, _smooth, .4, .8))
    for x in (-1, 1): m.box((x * 1.35 - .15, .6, 4.9 - .2), (x * 1.35 + .15 + .02 * x, 2, 6.1), flat('fafaf9'), paint={'east': sprite(['wkk', 'kkk', 'wkw'], dict(w='fafaf9', k='14101c')), 'west': sprite(['kkw', 'kkk', 'wkw'], dict(w='fafaf9', k='14101c'))})
    def fan(w, h, f):
        i = canvas(w, h); yy, xx = np.mgrid[0:h, 0:w]; ok = f(xx / (w - 1), yy / (h - 1)); v = 4.6 - 1.1 * ((xx + yy // 3) % 3 == 0) - 1.2 * (yy < 2); i[ok] = tone(fin, v)[ok]; i[ok & ~np.roll(ok, 1, 0)] = B[2]; return i
    up = fan(26, 14, lambda x, y: (1 - y) < np.minimum(1.25 * np.sin(np.pi * np.clip(x * .82 + .02, 0, 1)) ** .8, 1 - (.5 - x) * 1.5 * (x < .5)) * (.45 + .6 * (1 - x) ** .4)); m.sheet((0, 4, -7.4), (0, 10.4, 5.6), up); m.sheet((0, -10, -7.4), (0, -3.8, 5), up[::-1])
    tl = canvas(16, 16); yy, xx = np.mgrid[0:16, 0:16]; t = np.abs(yy - 7.5) / 7.5; ok = (t <= .25 + .75 * xx / 15) & (xx <= 9.5 + 6 * t ** 1.4); tl[ok] = tone(fin, 4.6 - 1.1 * ((yy + xx // 4) % 3 == 0))[ok]; tl[ok & ~np.roll(ok, -1, 1)] = B[2]; 
    cyc = (-22.5, 0, 22.5, 0)                                             # tail beat; the picture reads from the body to the tail end
    for a in (-22.5, 0, 22.5): key = m.anim(f't{int(a + 30)}', [tl if cyc[(q + k) % 4] == a else canvas(16, 16) for q in range(4)], 3); m.sheet((0, -4.4, -15.6), (0, 4.4, -8), (key, (0, 0, 1, 1)), ('y', a, (0, 0, -8)))
    pf = canvas(6, 5); pf[:] = tone(fin, np.array([[5, 4, 5, 4, 3, 0]] * 5)); pf[0, 4:] = pf[4, 3:] = pf[:, 5] = 0
    for x in (-1, 1): i = m.n(); m.sheet((x * 1.9, -1.6, -1), (x * 1.9, 1, 2.2), pf if x < 0 else pf[:, ::-1], ('y', x * 45 * -1, (x * 1.8, 0, 2.2)))
    return m.done(.3)


def fish_tropical():
    """Yellow and blue reef fish swimming south, its tail beats. Drawn 1.5 blocks long, use scale .3; its middle is its body, so float it anywhere (also through the rooms in the rain)."""
    return _tropical('fish_tropical', 'yellow', 'blue', 'orange')


def fish_tropical_red():
    """The same fish in red and white, out of step."""
    return _tropical('fish_tropical_red', 'red', 'white', 'coral', 1)


def fish_tropical_blue():
    """The same fish in blue and yellow, out of step."""
    return _tropical('fish_tropical_blue', 'blue', 'yellow', 'sky', 2)


def crab():
    """Red land crab, claws raised, facing south. Drawn 1.9 blocks wide, scale .25 is a big real one."""
    m = M('crab'); C, L = Mat('red', _smooth, 1, .2), Mat('orange', _smooth, .9, -1); U = Mat('belly', _smooth, .6)
    m.box((-6, 4, -3.8), (6, 8, 4), C, grain='x').box((-7.2, 5, -2.6), (7.2, 7.4, 3), C, grain='x').box((-4.8, 8, -3), (4.8, 8.8, 3.2), C, grain='x').box((-5, 3.2, -3), (5, 4.2, 3.4), U)
    m.box((-4.4, 4.2, 4), (4.4, 6.4, 4.6), U, paint={'south': sprite(['bbbbbbbbbbbbbbbbb', 'bdbbdbbkkkbbdbbdb', 'bbdbbbkbbbkbbbdbb', 'bbbbbbbbbbbbbbbbb'], dict(b='e3d8ae', d='b4a472', k='57301d'))})
    for q in range(5): m.box((-3.6 + 1.6 * q, 8.7, -1.6 + abs(q - 2) * .6), (-2.8 + 1.6 * q, 9.05, -.4 + abs(q - 2) * .6), L)
    for s_ in (-1, 1):
        m.box((s_ * 1.8 - .4, 7.6, 3.4), (s_ * 1.8 + .4, 10, 4.2), C, grain='y').box((s_ * 1.8 - .75, 9.8, 3.1), (s_ * 1.8 + .75, 11.2, 4.6), Mat('black', _plate, 1.6, .4))
        for q, (z, a1, l1, a2, l2) in enumerate(((2.4, 45, 4.4, -45, 6.6), (.4, 22.5, 6.2, -45, 5.4), (-1.6, 45, 5.2, -45, 7.4), (-3.6, 22.5, 4.6, -67.5, 4.6))): e = _leg(m, s_, (s_ * 5.6, 5, z), a1, l1, a2, l2, 1.1, C, L); m.box((e[0] - .4, min(0, e[1]), e[2] - .4), (e[0] + .4, e[1] + .6, e[2] + .4), L, grain='y')
        m.box((s_ * 5.4 - 1, 4.6, 3), (s_ * 5.4 + 1, 6.4, 7), C, ('y', s_ * 22.5, (s_ * 5.4, 5, 3)), grain='z'); k = 1.15 if s_ > 0 else .85; x = s_ * 8
        m.box((x - 2 * k, 4.4, 6.4), (x + 2 * k, 4.4 + 4.6 * k, 6.4 + 3 * k), C, grain='y').box((x - 1.8 * k, 4.4 + 4.4 * k, 6.6), (x - .3 * k, 4.4 + 8.4 * k, 6.2 + 2.6 * k), C, grain='y').box((x + .5 * k, 4.4 + 4.4 * k, 6.8), (x + 1.7 * k, 4.4 + 7.6 * k, 6 + 2.6 * k), L, ('z', -s_ * 0, (x, 8, 6)), grain='y')
        m.box((x - .5 * k, 4.4 + 5 * k, 7), (x - .2 * k, 4.4 + 7.6 * k, 8), Mat('belly', _smooth, .3, 1), grain='y')
    return m.done(.25)


def crocodile():
    """Caiman as fat as a pig, jaws ajar, facing south, tail swung to the east; 2.8 m long at scale 1, belly on the ground."""
    m = M('crocodile'); C, U = Mat('croc', _scales, .8, .2), Mat('belly', _smooth, .5); D = Mat('croc', _plate, 1.1, -.8); T = sprite(['w.w..w.w.w..w.w.', 'w.w..w.w.w..w.w.'], dict(w='fffaee')); T = np.concatenate([T, T[:1]])
    m.box((-6, .4, -9), (6, 2.4, 4.2), U, grain='z').box((-7.2, 1.8, -8), (7.2, 6.6, 4.6), C, grain='z').box((-6, 6.4, -9.4), (6, 8.2, 5), C, grain='z').box((-5, 1.2, -11.4), (5, 6.8, -8), C, grain='z').box((-5.2, 1.2, 4.4), (5.2, 7, 8), C, grain='z')
    for x in (-3.8, -1.4, 1, 3.4):
        for q in range(4): m.box((x - .1, 8.1, -8.4 + 3.4 * q + (x > 0) * .8), (x + .9, 9.1 - (abs(x) > 3) * .3, -6.2 + 3.4 * q + (x > 0) * .8), D, grain='z')
    m.box((-3.6, .8, 7.4), (3.6, 2.6, 21.6), C, grain='z', paint={'up': Mat('pink', _smooth, .6, -.6), 'down': U}).box((-3.9, 2, 7), (3.9, 6.6, 11.4), C, grain='z')
    i = m.n(); m.box((-3.2, 3.4, 10.8), (3.2, 5.4, 22), C, grain='z', paint={'down': Mat('pink', _smooth, .6, -.8)}).box((-2.6, 5.3, 19.6), (2.6, 6.2, 22.2), C)
    for x in (-3.22, 3.22): m.sheet((x, 2.2, 11.4), (x, 3.5, 21.6), T)
    m.sheet((-3, 2.2, 21.95), (3, 3.5, 21.95), T[:, :12])
    for x in (-1.5, .7): m.box((x, 6.1, 20.6), (x + .8, 6.7, 21.6), flat('14180f'))
    m.turn(i, 'x', -22.5, (0, 3.6, 10.8))
    for x in (-3.55, 3.55): m.sheet((x, 2.5, 11.6), (x, 3.7, 21.2), T[::-1])
    for s_ in (-1, 1):
        m.box((s_ * 2.6 - 1.2, 6.4, 8), (s_ * 2.6 + 1.2, 8.4, 10.8), C).box((s_ * 3.85 - .1, 6.8, 8.7), (s_ * 3.85 + .1, 7.9, 10.3), flat('fcdb45'), paint={'east': sprite(['yky', 'yky'], dict(y='fcdb45', k='14101c')), 'west': sprite(['yky', 'yky'], dict(y='fcdb45', k='14101c'))})
        for z, l in ((3, 5), (-7.6, 5.6)): e = m.rod((s_ * 6, 3.8, z), 'z', -s_ * 112.5, l, (2.6, 3.4), C); m.box((e[0] - 1.3, 0, z - 1.2), (e[0] + 1.3, e[1] + .8, z + 2), C, grain='y').box((e[0] - 1.6, 0, z + 1.8), (e[0] + 1.6, .8, z + 4), D, grain='z')
    x, z = 0., -10.6
    for q, (a, l, w, h) in enumerate(((0, 3.4, 3.8, 5.8), (-22.5, 4, 3, 5), (-45, 4.4, 2.2, 4.2), (-67.5, 5, 1.5, 3.4), (-90, 5, .8, 2.6))):
        ro = ('y', a, (x, 0, z)) if a else None; m.box((x - w, .4, z - l), (x + w, h, z + .8), C, ro, grain='z'); cr = canvas(int(l * 2), 4)
        for c_ in range(cr.shape[1]): cr[(c_ % 4) // 1 if c_ % 4 < 3 else 2:, c_] = RAMP['croc'][1 + c_ % 2]
        for o in ((-w * .6, w * .6) if q < 3 else (0,)): m.sheet((x + o, h, z - l), (x + o, h + 1.8, z), cr, ro)
        t = math.radians(a); x, z = x - l * math.sin(t), z - l * math.cos(t)
    return m.done(1.)


def _plumes(w, h, ramp, n=5, t0=5):
    i = canvas(w, h)
    for q in range(n):
        for t in np.linspace(0, 1, h * 3): x = w * (.5 + (q / (n - 1) - .5) * (.45 + .5 * t)); y = t * (h - 1) * (1 - .22 * abs(q - (n - 1) / 2)); i[int(y), int(np.clip(x, 0, w - 1))] = RAMP[ramp][int(t0 - (q % 2))]
    return i


def heron_white():
    """White heron standing tall in shallow water, facing south; 1 m high in real size."""
    m = M('heron_white'); F, W = Mat('white', _fur, .4, .5), Mat('white', _feather, .5, 1); L = Mat('black', _smooth, .5, .5); BK = Mat('orange', _smooth, .5, .6)
    for s_, z in ((-1, 1.6), (1, -1)):
        m.box((s_ * 1.6 - .35, 0, z - .35), (s_ * 1.6 + .35, 13, z + .35), L, grain='y').box((s_ * 1.6 - .6, 6.4, z - .6), (s_ * 1.6 + .6, 7.6, z + .6), L).box((s_ * 1.6 - .3, 0, z), (s_ * 1.6 + .3, .5, z + 3), L, grain='z')
        for a in (-45, 45): m.box((s_ * 1.6 - .3, 0, z), (s_ * 1.6 + .3, .45, z + 2.6), L, ('y', a, (s_ * 1.6, 0, z)), grain='z')
        m.box((s_ * 1.6 - .9, 11.6, z - .9), (s_ * 1.6 + .9, 15, z + .9), F, grain='y')
    i = m.n(); m.box((-3.2, 14, -5), (3.2, 19.6, 4), F, grain='z').box((-2.4, 13.4, -4), (2.4, 14.4, 3), F, grain='z').box((-2.5, 14.6, 3.6), (2.5, 19, 6), F, grain='y')
    for s_ in (-1, 1): m.box((s_ * 3.5 - .5, 14.6, -7.6), (s_ * 3.5 + .5, 19.4, 3), W, grain='z').box((s_ * 2.9 - .5, 15.4, -10.4), (s_ * 2.9 + .5, 18.4, -7.2), W, grain='z')
    m.box((-2, 15.4, -9), (2, 17.6, -4.6), W, grain='z'); m.sheet((-3.4, 19.7, -13), (3.4, 19.7, -2), _plumes(14, 22, 'white')[::-1]); m.turn(i, 'x', -22.5, (0, 15, 0))
    e = m.rod((0, 18.6, 3.4), 'x', 45, 6, 2.8, F); e = m.rod((0, e[1] - .8, e[2] - .5), 'x', 0, 4.4, 2.1, F); e = m.rod((0, e[1] - .5, e[2]), 'x', -22.5, 7, 1.8, F); e = m.rod((0, e[1] - .4, e[2]), 'x', 0, 3.4, 1.7, F)
    y, z = e[1], e[2]; m.box((-1.2, y - .8, z - 1.6), (1.2, y + 1.6, z + 2.4), F, grain='z').box((-.7, y - .3, z + 2.3), (.7, y + .8, z + 5.4), BK, grain='z').box((-.4, y - .2, z + 5.3), (.4, y + .5, z + 9.4), BK, grain='z')
    for x in (-1.22, 1.22): m.box((x - .06, y + .4, z + .8), (x + .06, y + 1.1, z + 1.6), flat('fcdb45'), paint={'east': sprite(['yk'], dict(y='fcdb45', k='14101c')), 'west': sprite(['ky'], dict(y='fcdb45', k='14101c'))})
    m.sheet((-.8, y + 1.5, z - 6), (.8, y + 1.5, z - 1), _plumes(4, 10, 'white', 3)[::-1]); return m.done(.42)


def heron_pink():
    """Rose-coloured heron fishing, neck bent down, one foot lifted, facing south; .5 m high in real size."""
    m = M('heron_pink'); F, W = Mat('pink', _fur, .4, .9), Mat('pink', _feather, .5, .1); L = Mat('crimson', _smooth, .5, .8); BK = Mat('grey', _smooth, .5, .2)
    m.box((1.2, 0, -.6), (1.9, 13, .1), L, grain='y').box((.95, 6.2, -.85), (2.15, 7.4, .35), L).box((1.25, 0, 0), (1.85, .5, 3), L, grain='z')
    for a in (-45, 45): m.box((1.25, 0, 0), (1.85, .45, 2.6), L, ('y', a, (1.5, 0, -.2)), grain='z')
    m.box((.6, 11.6, -1.2), (2.5, 15, .8), F, grain='y').box((-2.5, 11.6, -1.2), (-.6, 14.6, 1.4), F, grain='y'); e = m.rod((-1.5, 12.2, .6), 'x', 135, 5.4, .7, L); e = m.rod((-1.5, e[1], e[2]), 'x', 202.5, 6, .7, L); m.box((-1.8, e[1] - .4, e[2] - 2.2), (-1.2, e[1] + .2, e[2] + .4), L)
    m.box((-3.2, 14, -6), (3.2, 19.4, 4), F, grain='z').box((-2.4, 13.4, -5), (2.4, 14.4, 3), F, grain='z').box((-2.4, 14.2, 3.6), (2.4, 18.4, 6.2), F, grain='y')
    for s_ in (-1, 1): m.box((s_ * 3.5 - .5, 14.4, -8.6), (s_ * 3.5 + .5, 19, 3), W, grain='z').box((s_ * 3 - .5, 15, -11.4), (s_ * 3 + .5, 17.8, -8.2), Mat('crimson', _feather, .5, .8), grain='z')
    m.box((-2, 15.2, -10), (2, 17, -5.4), W, grain='z'); m.sheet((-3, 19.5, -9), (3, 19.5, 0), _plumes(12, 18, 'pink', 5, 6)[::-1])
    e = m.rod((0, 16.6, 4.6), 'x', 67.5, 4.2, 3.4, F); e = m.rod((0, e[1] - .1, e[2] - .9), 'x', 112.5, 4.2, 2.7, F); e = m.rod((0, e[1] + .3, e[2] - .6), 'x', 135, 4.4, 2.2, F); e = m.rod((0, e[1] + .3, e[2] - .3), 'x', 180, 5, 1.9, F)
    y, z = e[1], e[2]; i = m.n(); m.box((-1.2, y - 1, z - 1.4), (1.2, y + 1.4, z + 2.4), F, grain='z').box((-.7, y - .6, z + 2.3), (.7, y + .5, z + 6), BK, grain='z').box((-1.1, y - .5, z + 5.8), (1.1, y + .3, z + 9), BK, grain='z')
    for x in (-1.22, 1.22): m.box((x - .06, y + .2, z + .8), (x + .06, y + .9, z + 1.6), flat('fcdb45'), paint={'east': sprite(['yk'], dict(y='fcdb45', k='14101c')), 'west': sprite(['ky'], dict(y='fcdb45', k='14101c'))})
    m.turn(i, 'x', 45, (0, y, z)); return m.done(.42)


def turtle_gold():
    """Turtle with a shell of chased gold and small rubies, facing south; 60 cm long in real size."""
    m = M('turtle_gold'); S = Mat('sage', _scales, .7, -.3)
    def plate(w, h, gem):
        i = np.zeros((h, w)); yy, xx = np.mgrid[0:h, 0:w]; q = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]); t = np.array([5.2, 2.2, 4.4, 3.4, 5, 4, 5.4, 5])[np.minimum(q, 7)] + .5 * noise(xx / 4, yy / 4, w) - .5 * (yy > h * .6); i = tone('gold', t)
        if gem: disc(i, w / 2, h / 2, 1.8, 1.8, '7f1624'); disc(i, w / 2, h / 2, 1.3, 1.3, 'c93c33'); i[int(h / 2 - 1), int(w / 2 - 1)] = rgba('f3936a')
        return i
    SE = Mat('gold', _smooth, .8, -1.8); m.cyl((0, 0), 11.2, 2.6, 4.2, GOLD, n=16); m.box((-7.2, 3, -8.2), (7.2, 6.6, 8.2), SE).box((-3.4, 6, -6.6), (3.4, 8.7, 6.6), SE).box((-6, 5, -5), (6, 7.4, 5), SE)
    P = lambda a, b, ro=None, gem=True: m.box(a, b, GOLDP, ro, paint={'up': plate(int(round((b[0] - a[0]) * 2)), int(round((b[2] - a[2]) * 2)), gem)})
    P((-3, 8.6, -2.9), (3, 9.7, 2.9)); P((-2.8, 8.6, 3), (2.8, 9.7, 8.2), ('x', 22.5, (0, 9.7, 3))); P((-2.8, 8.6, -8.2), (2.8, 9.7, -3), ('x', -22.5, (0, 9.7, -3))); P((-2.6, 6.6, 7.4), (2.6, 7.6, 10.6), ('x', 45, (0, 7.6, 7.6)), False); P((-2.6, 6.6, -10.6), (2.6, 7.6, -7.4), ('x', -45, (0, 7.6, -7.6)), False)
    for s_ in (-1, 1):
        for z, l, y in ((0, 2.75, 9.4), (4.95, 1.95, 8.9), (-4.95, 1.95, 8.9)): a, b = sorted((s_ * 3.1, s_ * (8 - (l < 2) * .5))); P((a, y - 1, z - l), (b, y, z + l), ('z', -s_ * 22.5, (s_ * 3.1, 9.6, 0)), l > 2)
        for z, l in ((0, 2.3), (4.4, 1.9), (-4.4, 1.9)): a, b = sorted((s_ * 7.5, s_ * (11 - (l < 2) * .5))); P((a, 6.2, z - l), (b, 7.2, z + l), ('z', -s_ * 45, (s_ * 7.6, 7.3, 0)), False)
    m.cyl((0, 0), 9.6, 1.6, 2.7, Mat('belly', _smooth, .5))
    for s_ in (-1, 1):
        for z, a in ((6.4, 45), (-6.8, 135)): i = m.n(); m.box((-1.7, .4, 0), (1.7, 3, 7), S, grain='z').box((-1.9, 0, 5.6), (1.9, 2, 8), S, grain='z'); m.turn(i, 'y', s_ * a); m.shift(i, s_ * 5, 0, z)
    m.box((-1.5, 2.4, 9), (1.5, 5, 14.4), S, grain='z').box((-2, 2.8, 13.4), (2, 6.6, 17.6), S, grain='z').box((-1.6, 2.6, 17.2), (1.6, 5, 18.6), S)
    for x in (-2, 2): m.box((x - .12, 4.6, 15), (x + .12, 5.9, 16.3), flat('14101c'), paint={f: sprite(['ggg', 'gkw', 'gkk'], dict(g='d2dcc8', k='14101c', w='ffffff')) for f in ('east', 'west')})
    m.box((-1.7, 3.3, 18.62), (1.7, 3.6, 18.7), flat('1f2b29')).box((-.6, 1.8, -14), (.6, 3, -10), S, grain='z'); return m.done(.35)


def snake():
    """Rattlesnake coiled to strike, twelve rings on its rattle, facing south; 50 cm across in real size."""
    m = M('snake'); pal = np.concatenate([RAMP['straw'], RAMP['hair']])
    def coil(r0, ph):
        def fn(c):
            x, z, y = c.W[..., 0], c.W[..., 2], c.W[..., 1]; a = np.arctan2(z, x) + ph; r = np.hypot(x, z); s_ = a * r0; q = np.abs((s_ / 5.2) % 1 - .5) * 2; d = np.abs(r - r0) / 1.8 if abs(c.N[1]) > .5 else .55 + np.abs(y - y.max()) / 3.2; f = q + d * .9
            v = np.where(f < .75, 7 + 2.2 + .6 * (f < .35), np.where(f < 1.0, 5.6, 3 + .7 * noise(x, y, z) - .8 * (d > 1.2))); return v
        return Mat(pal, fn, 0)
    for r, y, ph in ((10.4, 0, 0), (7.6, 2.4, .5)): m.ring((0, y + 1.7, 0), r, 3.6, 3.4, coil(r - 1.8, ph), n=16)
    m.ring((0, 5.6, 0), 5, 3.2, 3, coil(3.4, .2), n=8, skip=(0, 1)); K = Mat(pal, lambda c: np.where(np.abs((c.along / 3.4) % 1 - .5) * 2 + np.abs(c.s - .5) * 1.6 < .8, 9.3, 3.3 + .5 * noise(c.X, c.Y, c.Z)), 0); BL = Mat('belly', _wood, .3)
    e = m.rod((0, 6, 3.4), 'x', -45, 5, 2.8, K); e = m.rod((0, e[1] - .6, e[2] + .3), 'x', 0, 5.4, 2.6, K, paint={'south': BL}); e = m.rod((0, e[1] - .6, e[2]), 'x', 45, 4.4, 2.5, K); y, z = e[1], e[2]
    m.box((-2.3, y - 1.4, z - 1.2), (2.3, y + 1.2, z + 3), Mat('straw', _scales, .5, -.2), grain='z').box((-1.5, y - 1.2, z + 2.8), (1.5, y + .9, z + 5.4), Mat('straw', _scales, .5), grain='z').box((-1.4, y - 1.9, z + .4), (1.4, y - 1.3, z + 5), BL, grain='z')
    for x in (-2.3, 2.3): m.box((x - .12, y - .1, z + 1), (x + .12, y + .9, z + 2), flat('fcdb45'), paint={f: sprite(['yk', 'yk'], dict(y='fcdb45', k='14101c')) for f in ('east', 'west')}).box((x - .16, y - .3, z - 1), (x + .16, y + .2, z + 1), flat('4b3627'))
    m.sheet((-.9, y - .6, z + 5.4), (.9, y - .6, z + 9), sprite(['r..r', 'r..r', '.rr.', '.rr.', '.rr.', '.rr.', '.rr.'], dict(r='c93c33'))[::-1])
    e = m.rod((-6.6, 3.4, -5), 'z', 22.5, 4.6, 2, K)
    x, y = e[0], e[1]
    for q in range(6): w = 1.25 - .13 * q; m.box((x - w, y + 1.15 * q, -5 - w), (x + w, y + 1.15 * q + .5, -5 + w), IVORY).box((x - w * .75, y + 1.15 * q + .5, -5 - w * .75), (x + w * .75, y + 1.15 * q + 1.15, -5 + w * .75), OAK)
    return m.done(.36)


def white_dog():
    """The big gentle white dog of the Golden Child, sitting, facing south; 80 cm high in real size."""
    m = M('white_dog'); F = Mat('linen', _fur, .4, .9); D = Mat('straw', _fur, .4, .2); N = Mat('black', _smooth, .6, .4)
    m.box((-5, 1, -9), (5, 9.4, 0), F, grain='y').box((-5.6, .6, -7.6), (5.6, 7, -.6), F, grain='z'); m.box((-4.2, 4.4, -5), (4.2, 18, 2.6), F, ('x', 22.5, (0, 5, -4)), grain='y').box((-4, 8.6, -1), (4, 16.4, 5), F, grain='y').box((-3.2, 7.6, 4.4), (3.2, 14.8, 6), F, grain='y').box((-3.7, 14.6, -2.2), (3.7, 18, 4.9), F, grain='y')
    for s_ in (-1, 1):
        m.box((s_ * 5.4 - 1.5, 0, -7), (s_ * 5.4 + 1.5, 5.4, .6), F, grain='z').box((s_ * 5.4 - 1.4, 0, .2), (s_ * 5.4 + 1.4, 1.8, 3.6), F, grain='z').box((s_ * 2.7 - 1.4, 0, 1.6), (s_ * 2.7 + 1.4, 9.4, 4.6), F, grain='y').box((s_ * 2.7 - 1.6, 0, 2), (s_ * 2.7 + 1.6, 1.7, 6.4), F, grain='z', paint={'south': tone('linen', np.array([[6, 6, 4, 6, 4, 6], [6, 5, 3, 5, 3, 5], [5, 5, 2, 5, 2, 5]]))})
    m.box((-3.4, 16.6, -.6), (3.4, 19.4, 4.6), F, grain='y').box((-3.7, 17, -1), (3.7, 18.1, 5), Mat('crimson', _leather, .8), grain='x').box((-.7, 15.6, 4.8), (.7, 17.2, 5.4), GOLDP)
    m.box((-4, 19, -1.4), (4, 26, 5.4), F, grain='y').box((-3.4, 25.6, -.8), (3.4, 26.8, 4.4), F).box((-2.2, 19.4, 5), (2.2, 22.8, 10), F, grain='z').box((-1.6, 18.6, 5), (1.6, 19.7, 9), F, grain='z').box((-1.1, 21.7, 9.2), (1.1, 23.2, 10.6), N)
    m.box((-.9, 16.6, 8), (.9, 19, 8.7), Mat('pink', _smooth, .6, -.2), grain='y').box((-1.7, 19.45, 10), (1.7, 19.75, 10.08), flat('4b3627')).box((-.15, 19.6, 10), (.15, 21.7, 10.1), flat('4b3627'))
    for s_ in (-1, 1):
        m.box((s_ * 2.2 - .7, 22.7, 5.3), (s_ * 2.2 + .7, 24.1, 5.6), flat('21161a'), paint={'south': sprite(['kwk', 'kkk', 'hkh'], dict(k='21161a', w='ffffff', h='573a20'))}).box((s_ * 2.2 - .7, 24.6, 5.3), (s_ * 2.2 + .7, 25, 5.7), F)
        m.box((s_ * 4.5 - .6, 19.6, -.4), (s_ * 4.5 + .6, 25.6, 3), D, ('z', s_ * 22.5, (s_ * 4, 25.4, 0)), grain='y')
    i = m.n(); m.box((3, .4, -11.4), (5.6, 2.8, -7), F, grain='z').box((4.6, .4, -12), (9.6, 2.6, -9.4), F, grain='x').box((8.6, .4, -11.4), (10.6, 2.4, -5), F, grain='z').box((8.8, .5, -5.4), (10.3, 2.1, -2.8), D, grain='z'); return m.done(.48)


def _sickle(w, h, k=0):
    """Curved cock's tail plumes, 7 of them, rooted at the lower right corner."""
    i = canvas(w, h)
    for q in range(8):
        a = math.radians(96 + 13 * q); L = (h * .98, h * 1.0, h * .98, h * .92, h * .84, h * .74, h * .62, h * .5)[q]
        for t in np.linspace(0, 1, 110):
            x = w - 3 + math.cos(a) * L * t * .9 - 5.5 * t * t; y = h - 3 - math.sin(a) * L * t + L * .42 * t ** 3.2; r = 1.5 * math.sin(math.pi * min(1, t * .85 + .13)) + .35
            disc(i, x, y, r, r, RAMP['green'][(1, 3, 2, 4)[(q + k) % 4]] if t < .97 else RAMP['sky'][2]); X, Y = int(x + r * .3), int(y - r * .4)
            if 0 <= X < w and 0 <= Y < h and .1 < t < .85 and int(t * 40) % 3: i[Y, X] = RAMP['green'][5] if q % 2 else RAMP['sky'][3]
    return i


def rooster_fighting():
    """Fighting cock with cropped comb and steel spurs, neck stretched, facing south; 60 cm high in real size."""
    m = M('rooster_fighting'); H = Mat('orange', _feather, .4, .2); B = Mat('mahogany', _feather, .5, .3); BK = Mat('green', _feather, .5, -1); L = Mat('yellow', _smooth, .6, -.9); R = Mat('red', _smooth, .7, .4)
    for s_, z in ((-1, 2), (1, -1.6)):
        x = s_ * 2; m.box((x - .5, 0, z - .5), (x + .5, 7.6, z + .5), L, grain='y').box((x - 1.3, 6.6, z - 1.6), (x + 1.3, 11, z + 1.6), B, grain='y').box((x - .45, 0, z), (x + .45, .7, z + 3.6), L, grain='z').box((x - .4, 0, z - 2), (x + .4, .7, z), L, grain='z')
        for a in (-45, 45): m.box((x - .4, 0, z), (x + .4, .65, z + 3), L, ('y', a, (x, 0, z)), grain='z')
        m.box((x - .3, 2.6, z - 2.6), (x + .3, 3.2, z - .4), STEEL, grain='z')
    i = m.n(); m.box((-3.6, 9.4, -6), (3.6, 15.4, 4.4), B, grain='z').box((-2.8, 8.4, -4), (2.8, 9.8, 4), BK, grain='z').box((-2.9, 9.4, 4), (2.9, 15.6, 6.4), BK, grain='y').box((-2.6, 11, -8.4), (2.6, 16, -5.6), H, grain='z')
    for s_ in (-1, 1): m.box((s_ * 4 - .5, 10.4, -5), (s_ * 4 + .5, 15, 3.4), B, grain='z').box((s_ * 4.2 - .5, 10, -7.4), (s_ * 4.2 + .5, 13.2, -1), BK, grain='z').box((s_ * 4.3 - .5, 12.8, -4), (s_ * 4.3 + .5, 14, 2.6), H, grain='z')
    m.turn(i, 'x', -22.5, (0, 11, 0)); t = _sickle(30, 30)
    for x, k in ((0, 0), (-1.3, 1), (1.3, 2)): m.sheet((x, 9.6 - (k > 0) * 1.4, -21.4 + (k > 0) * 1.5), (x, 24.6 - (k > 0) * 1.4, -6.4 + (k > 0) * 1.5), _sickle(30, 30, k)[:, ::-1])
    e = m.rod((0, 14, 4.4), 'x', 22.5, 5.4, (4.6, 4.2), H, grain='y'); e = m.rod((0, e[1] - .8, e[2] - .2), 'x', 0, 5, (3.4, 3), H, grain='y'); y, z = e[1], e[2]
    m.box((-1.7, y - .6, z - 1.6), (1.7, y + 2.6, z + 2.4), R).box((-1.4, y + 2, z - 1.8), (1.4, y + 3, z + 1.4), H, grain='z').box((-.35, y + 2.8, z - .8), (.35, y + 3.7, z + 2.2), R, grain='z').box((-.6, y + .3, z + 2.2), (.6, y + 1.5, z + 4.4), L, grain='z').box((-.4, y - .2, z + 4), (.4, y + 1, z + 4.7), L)
    for x in (-1.72, 1.72): m.box((x - .08, y + 1, z + .6), (x + .08, y + 2, z + 1.6), flat('fcdb45'), paint={f: sprite(['yy', 'yk'], dict(y='f09b34', k='14101c')) for f in ('east', 'west')})
    for x in (-.9, .5): m.box((x, y - 1.8, z + 1.6), (x + .5, y - .5, z + 2.5), R, grain='y')
    return m.done(.36)


# ================================================================== railway, company, inventions
def signal_lamp():
    """Railwayman's signal lantern, red bull's-eye lit to the south, green glass to the east, carrying handle; 35 cm high in real size."""
    m = M('signal_lamp'); K, B = Mat('black', _plate, 1.2, .5), BRASS; m.box((-6, 0, -6), (6, 1.4, 6), K).box((-5, 1.4, -5), (5, 13.4, 5), K, grain='y').box((-5.6, 12.8, -5.6), (5.6, 14, 5.6), B, grain='x')
    m.box((-4.2, 14, -4.2), (4.2, 15.4, 4.2), K).cyl((0, 0), 3, 15.4, 18.4, K); m.cyl((0, 0), 4, 18.2, 19.2, B); m.cyl((0, 0), 2.2, 19.2, 20.2, K)
    for k in range(4): j = m.n(); m.box((-.8, 16, 3), (.8, 17.6, 3.06), flat('fdb93a'), faces='south', light=12); m.turn(j, 'y', 90 * k)
    def lens(ramp, core):
        i = canvas(16, 16); yy, xx = np.mgrid[0:16, 0:16]; r = np.hypot(xx - 7.5, yy - 7.5); v = 5.6 - .42 * r + 1.0 * (np.floor(r) % 3 == 1); i[r < 8] = tone(ramp, v)[r < 8]; i[r < 2.3] = rgba(core); i[3:5, 3:6] = rgba('ffffff'); return i
    for ax, a, ramp, core in (('s', 0, 'red', 'ffe9c0'), ('e', 90, 'green', 'e8ffd0'), ('w', -90, 'yellow', 'ffffff')):
        j = m.n(); m.cyl((0, 7.4), 4.3 if ax == 's' else 3.2, 4.8, 6.6 if ax == 's' else 5.6, B, axis='z'); r = 3.5 if ax == 's' else 2.6; z = 6.62 if ax == 's' else 5.62; m.box((-r, 7.4 - r, z - .4), (r, 7.4 + r, z + .3), None, faces='south', paint={'south': lens(ramp, core)}, light=15); m.turn(j, 'y', a)
    m.box((-3.6, 3, -5.4), (3.6, 11.4, -5), K, paint={'north': tone('black', np.pad(np.full((15, 12), 3.2), 1, constant_values=4.6))}).box((2.6, 6.6, -5.8), (3.4, 8, -5.3), B)
    for x in (-5.6, 5.6): m.box((x - .5, 9.6, -.5), (x + .5, 21, .5), IRON, grain='y')
    m.rod((-5.6, 20.8, 0), 'z', -45, 4, .9, IRON); m.rod((5.6, 20.8, 0), 'z', 45, 4, .9, IRON); m.box((-2.9, 23, -.5), (2.9, 24, .5), IRON, grain='x').box((-2.2, 22.7, -.8), (2.2, 24.3, .8), OAK, grain='x'); return m.done(.23)


def _spokes(size, n, hub, rim, ramp, w=1.):
    """Wheel picture: rim, n spokes, hub; radius shares hub and rim (inner edge of the rim)."""
    i = canvas(size, size); yy, xx = np.mgrid[0:size, 0:size]; c = (size - 1) / 2; r = np.hypot(xx - c, yy - c) / (size / 2); a = np.arctan2(yy - c, xx - c); d = np.abs(((a / (2 * math.pi) * n) % 1) - .5) / n * 2 * math.pi * r * size / 2
    lit = .9 * np.cos(a + 2.2); ok = (r < hub) | ((r > rim) & (r <= 1)) | ((d < w * .5 + .1) & (r < 1)); v = np.where(r > rim, 3.4 + lit, np.where(r < hub, 4, 3.6 - (r < hub + .12))); i[ok] = tone(ramp, v)[ok]; return i


def luggage_cart():
    """Station luggage cart with spoked wheels, loaded with trunks, a hat box, a mail bag and a parcel; pulled by the bar at its east end. 2.4 m long at scale 1, long side to the south."""
    m = M('luggage_cart'); W = Mat('oak', _wood, .9); G = Mat('green', _wood, .8, .2); R = 4.4; w = _spokes(24, 8, .24, .76, 'oak')
    for x in (-11, 9):
        for s_ in (-1, 1):
            z = s_ * 7.6; m.cyl((x, 4.4), R, z - .5, z + .5, IRON, axis='z', cap=False); m.sheet((x - R, 0, z + .35), (x + R, 2 * R, z + .35), w).sheet((x - R, 0, z - .35), (x + R, 2 * R, z - .35), w); m.box((x - .8, 3.6, z - .9), (x + .8, 5.2, z + .9), IRON)
        m.box((x - .6, 3.8, -7), (x + .6, 5, 7), IRON, grain='z').box((x - 1.4, 5, -5.4), (x + 1.4, 7.6, 5.4), W, grain='z')
    m.box((-18, 7.6, -9), (17, 9.2, 9), G, grain='x').box((-18.4, 7.4, -9.4), (-17.4, 9.6, 9.4), IRON, grain='z').box((16.4, 7.4, -9.4), (17.4, 9.6, 9.4), IRON, grain='z')
    for z in (-8.2, 8.2): m.box((-17.8, 9.2, z - .6), (-16.6, 20, z + .6), W, grain='y')
    for y in (13, 18.6): m.box((-17.6, y, -9), (-16.8, y + 1.4, 9), W, grain='z')
    m.box((17.2, 7.8, -.7), (19, 9, .7), IRON); e = m.rod((18.4, 8.4, 0), 'z', -45, 6.8, 1.2, W); m.box((e[0] - .6, e[1] - .6, -4), (e[0] + .6, e[1] + .6, 4), IRON, grain='z')
    def trunk(x0, y0, z0, x1, y1, z1, mat, strap):
        m.box((x0, y0, z0), (x1, y1, z1), mat, grain='x')
        for x in (x0 + 1.4, x1 - 2.6): m.box((x, y0 - .02, z0 - .2), (x + 1.2, y1 + .25, z1 + .25), strap, grain='y')
        for x in (x0 - .15, x1 - .9): m.box((x, y1 - 1, z1 - .85), (x + 1.05, y1 + .15, z1 + .2), BRASS)
        m.box(((x0 + x1) / 2 - .9, (y0 + y1) / 2, z1), ((x0 + x1) / 2 + .9, (y0 + y1) / 2 + 1.8, z1 + .4), BRASS)
    trunk(-15.8, 9.2, -7.6, -1.6, 18, 5.6, Mat('blue', _paint, .9, -.5), LEATHER); trunk(-.4, 9.2, -7, 12.4, 16, 3, Mat('leather', _leather, .9, .3), Mat('black', _leather, .6, .6)); trunk(-13.6, 18.2, -5.4, -3.4, 23.4, 2.6, Mat('straw', _wicker, .6, -.4), LEATHER)
    lab = sprite(['wwwwwwww', 'wrrrrrrw', 'wwbbbbww', 'wyyyyyyw', 'wwwwwwww'], dict(w='f6ecd6', r='c93c33', b='22427d', y='efbd25')); m.box((-13, 11.6, 5.6), (-9, 14.2, 5.72), PAPER, paint={'south': lab}).box((8.2, 11, 3), (11, 12.8, 3.12), PAPER, paint={'south': lab[:4]})
    m.cyl((6.6, -2), 4.2, 16, 20.8, Mat('coral', _smooth, .7, .6)); m.cyl((6.6, -2), 4.5, 20, 21.8, Mat('coral', _smooth, .7, 0)); m.box((2.2, 16.1, -2.5), (11, 22, -1.5), CRIMSON, grain='y')
    m.box((7.2, 9.2, 4), (15.6, 14.4, 8.4), Mat('linen', _leather, .5, -.6)).box((8.2, 14.2, 4.8), (14.4, 15.6, 7.6), Mat('linen', _leather, .5, -.6)).box((9.6, 15.4, 5.4), (12.8, 17, 7), Mat('linen', _cloth, .5, -.4)).box((9.4, 15.2, 5.2), (13, 15.8, 7.2), LEATHER)
    m.box((13, 9.2, -7), (16, 14, -1), Mat('paper', _smooth, .7, -.6)).box((12.95, 11.2, -7.05), (16.05, 11.7, -.95), LINEN, grain='z').box((14.2, 9.2, -7.06), (14.7, 14.05, -.94), LINEN, grain='z'); return m.done(1.)


def telegraph():
    """Telegraph set on a polished board: key, sounder with its two green coils, and the tape register letting out its paper strip; operator sits to the south. 60 cm wide in real size, on a table."""
    m = M('telegraph'); W, B = MAHOGANY, BRASS; m.box((-15, 0, -8.4), (15, 1.4, 8.4), W, grain='x').box((-14.2, 1.4, -7.6), (14.2, 2, 7.6), W, grain='x')
    m.box((3.4, 2, -1), (9.4, 2.7, 6), BRASSP); m.box((4.4, 2.7, .6), (5.2, 5.4, 1.8), B).box((7.6, 2.7, .6), (8.4, 5.4, 1.8), B).box((4, 4.2, .9), (8.8, 4.9, 1.5), STEEL, grain='x')      # key
    m.box((5.9, 4.1, -3.6), (6.9, 5, 6.4), B, grain='z').cyl((6.4, 6), .7, 3, 5.8, STEEL); m.cyl((6.4, 6), 1.7, 5.4, 6.4, EBONY); m.cyl((6.4, 6), 1.2, 6.4, 7, EBONY); m.box((5.7, 2.7, -3.6), (7.1, 4.2, -2.6), STEEL)
    C = Mat('green', _wood, .9, .3)                                      # sounder
    for x in (-1.6, -5): m.cyl((x, -3.4), 1.6, 2.6, 7.4, C); m.box((x - 1.6, 2, -5), (x + 1.6, 2.7, -1.8), EBONY).box((x - 1.6, 7.2, -5), (x + 1.6, 7.9, -1.8), EBONY)
    m.box((-6.8, 8.3, -4), (.2, 9.1, -2.8), STEEL, grain='x').box((-7.2, 2, -4.4), (-6.4, 10, -2.4), B, grain='y').box((-4, 8.7, -3.8), (-2.6, 9.5, -.6), B, grain='z')
    m.cyl((-9.6, 9), 4.6, -5, -3.8, B, axis='z'); m.cyl((-9.6, 9), 3.8, -3.9, -2.2, PAPER, axis='z', capmat=Mat('paper', lambda c: 4 + 1.3 * np.sin(np.hypot(c.W[..., 0] + 9.6, c.W[..., 1] - 9) * 5), 0)); m.box((-10.4, 8.2, -2.3), (-8.8, 9.8, -1.4), B); m.box((-10.4, 2, -5.4), (-8.8, 9, -4.6), B, grain='y')      # reel
    m.box((-13, 2, -.6), (-6, 6.4, 2.4), BRASSP).box((-12.4, 6.4, -.2), (-6.6, 7, 2), W); m.box((-10.6, 7, 0), (-8.6, 7.8, 1.8), B); g = _gear(12, 4, .03); m.sheet((-12, 2.5, 2.45), (-8.4, 6.1, 2.45), g).sheet((-9, 3, 2.6), (-6.4, 5.6, 2.6), _gear(10, 4, .1))
    tape = tone('paper', np.full((60, 3), 5.4)); tape[:, 0] = tape[:, 2] = RAMP['paper'][4]
    for y0, l in zip((2, 5, 7, 12, 15, 20, 22, 24, 29, 33, 35, 40, 43, 48, 50, 54), (2, 1, 3, 2, 3, 1, 1, 3, 3, 1, 3, 1, 3, 1, 1, 3)): tape[y0:y0 + l, 1] = rgba('21161a')
    ribbon(m, 'z', (-2.4, 5.6), [3.4, 3, 3.2, 3.2, 3.2, 3.4], [0, -22.5, -45, 0, -45, 0], -8.8, -7.4, 0, tape); m.sheet((-8.8, 5.6, -2.4), (-7.4, 8.6, -2.4), tape[:6])
    for x, z in ((12.2, -5.6), (12.2, -2.8), (12.2, 0)): m.box((x - .8, 2, z - .8), (x + .8, 3.4, z + .8), B, ('y', 45, (x, 0, z))).box((x - .35, 3.4, z - .35), (x + .35, 4.6, z + .35), B)
    m.box((.2, 2, -5.7), (12, 2.4, -5.3), Mat('green', _smooth, .2), grain='x').box((9.4, 2, -.3), (12, 2.4, .1), Mat('green', _smooth, .2), grain='x').box((-6.4, 2, -6.3), (.4, 2.4, -5.9), Mat('red', _smooth, .2), grain='x').box((-1, 2, 4.4), (2.6, 2.3, 7.2), PAPER, ('y', 22.5, (0, 2, 5)), paint={'up': _form()}); return m.done(.32)


def _form():
    i = tone('paper', np.full((12, 14), 5.4)); i[1, 1:-1] = rgba('a82429')
    for y in (3, 5, 7, 9): i[y, 2:9 + y % 4] = rgba('595f69')
    return i


def pith_helmet():
    """Mr Herbert's cork helmet with its folded cloth band. Drawn 26 pixels long: on a table scale .3; on a person's head scale .42, its rim at the eyebrows."""
    m = M('pith_helmet'); C = Mat('linen', _smooth, .6, 1.1); U = Mat('green', _smooth, .4, .4)
    for r, y, z in ((9.8, 2.1, 0), (11, 1.2, 1.8), (11, 1.23, -1.8)): m.cyl((0, z), r, y, y + 1.1, C, n=16, paint={'down': U})
    for r, y0, y1, n in ((7.6, 3, 9.4, 16), (6.9, 9.4, 11.2, 8), (5.5, 11.2, 12.6, 8), (3.4, 12.6, 13.5, 8)): m.cyl((0, 0), r, y0, y1, C, n=n)
    pl = Mat('oak', lambda c: 4.7 + np.array([.8, .2, -1.1])[c.iv % 3] + .5 * noise(c.X / 2, c.Y * 2, c.Z / 2), 0); m.cyl((0, 0), 8.05, 2.9, 6.2, pl, n=16)      # folded cloth band
    m.box((-1, 13.4, -1), (1, 14.6, 1), C).box((7.7, 3.4, -.9), (8.6, 5.4, .9), pl)
    for x in (-3, 2.4): m.box((x, 9.36, 6.6 - .2), (x + .6, 9.9, 7.2), BRASS)
    return m.done(.3, True)


def bathtub():
    """Enamelled bath on brass lion's feet, half full of water with a skin of suds, taps at the east end; 1.75 m long in real size."""
    m = M('bathtub'); E = Mat('enamel', _smooth, .5, .6); O = Mat('sage', _paint, .7, 1.2); L, Z = 20, 9.6
    m.box((-L + 4, 4.6, -Z + 1), (L - 4, 6, Z - 1), O).box((-L + 3, 6, -Z + 2), (L - 3, 6.6, Z - 2), E, faces='up')
    pn = lambda a, b, ro=None, out='south': m.box(a, b, O, ro, paint={{'south': 'north', 'north': 'south', 'east': 'west', 'west': 'east'}[out]: E})
    for s_, o in ((-1, 'north'), (1, 'south')): pn((-L + 4, 5, s_ * Z - (1 if s_ > 0 else 0)), (L - 4, 16.6, s_ * Z + (0 if s_ > 0 else 1)), None, o); m.box((-L + 4.4, 16.4, s_ * Z - 1), (L - 4.4, 17.8, s_ * Z + 1), E, grain='x')
    for s_, o in ((-1, 'west'), (1, 'east')): pn((s_ * L - (1 if s_ > 0 else 0), 5, -Z + 4), (s_ * L + (0 if s_ > 0 else 1), 16.6, Z - 4), None, o); m.box((s_ * L - 1, 16.4, -Z + 4.4), (s_ * L + 1, 17.8, Z - 4.4), E, grain='z')
    d = 4 * math.sqrt(2)
    for a, x, z in ((45, L - 2, Z - 2), (-45, -L + 2, Z - 2), (135, L - 2, -Z + 2), (-135, -L + 2, -Z + 2)):
        i = m.n(); pn((-d / 2, 5.02, -1), (d / 2, 16.58, 0), None, 'south'); m.box((-d / 2 - .5, 16.42, -1), (d / 2 + .5, 17.76, 1), E, grain='x'); m.turn(i, 'y', a); m.shift(i, x, 0, z)
    for x in (-13.6, 13.6):
        for s_ in (-1, 1): m.box((x - 1.5, 2, s_ * 7 - 1.5), (x + 1.5, 5.4, s_ * 7 + 1.5), BRASS, grain='y').box((x - 1.9, 0, s_ * 7.6 - 1.9), (x + 1.9, 2, s_ * 7.6 + 1.9), BRASSP).box((x - 1.6, 0, s_ * 9.6 - .7), (x + 1.6, 1.2, s_ * 9.6 + .7), BRASS)
    m.box((L - .4, 17.6, -.8), (L + .8, 22.6, .8), BRASS, grain='y').box((L - 5, 21.4, -.8), (L + .8, 23, .8), BRASS, grain='x').box((L - 5, 19.8, -.7), (L - 3.6, 21.6, .7), BRASS)
    for z in (-3.4, 3.4): m.box((L - .6, 17.6, z - .7), (L + .8, 20, z + .7), BRASS).box((L - .9, 20, z - 1.7), (L + 1.1, 20.7, z + 1.7), BRASS).box((L - .5, 20.7, z - .6), (L + .7, 21.3, z + .6), IVORY)
    wp = canvas(80, 38); yy, xx = np.mgrid[0:38, 0:80]; n = noise(xx / 8, yy / 8, 3) + .4 * noise(xx / 3, yy / 3, 7); wp[:] = rgba('7fc4d8', 150); wp[(np.abs(n) < .09)] = rgba('c9e2ef', 175); f = n > .42; wp[f] = tone('white', 5 + .8 * noise(xx / 2, yy / 2))[f]; wp[(n > .35) & ~f] = rgba('dce2eb', 215); c_ = np.minimum(xx, 79 - xx) + np.minimum(yy, 37 - yy) < 7; wp[c_] = 0
    m.box((-L + .9, 13.6, -Z + .9), (L - .9, 13.6, Z - .9), None, faces='up', paint={'up': wp}); return m.done(.7)


def shower_barrel():
    """Yard shower: a hooped barrel on four posts, a pipe with a rose, a pull chain, duckboards below and drops falling (animated). 2.8 m high at scale 1; open on every side."""
    m = M('shower_barrel'); P, W = Mat('oak', _wood, .9, -.4), Mat('walnut', _wood, .8, .5)
    for x in (-8.4, 8.4):
        for z in (-8.4, 8.4): m.box((x - 1, 0, z - 1), (x + 1, 29, z + 1), P, grain='y')
    for z in (-8.4, 8.4): m.box((-10.6, 27, z - .8 + (1.2 if z > 0 else -1.2)), (10.6, 29, z + .8 + (1.2 if z > 0 else -1.2)), P, grain='x')
    for q in range(5): m.box((-9.8 + 4 * q, 29, -10.4), (-6.4 + 4 * q, 30, 10.4), P, grain='z')
    for s_ in (-1, 1): e = m.rod((s_ * 8.4, 20.6, -8.4), 'z', s_ * 45, 9.4, 1.3, P); m.rod((s_ * 8.4, 20.6, 8.4), 'z', s_ * 45, 9.4, 1.3, P); m.box((s_ * 8.4 - .7, 8, -8), (s_ * 8.4 + .7, 9.6, 8), P, grain='z')
    st = Mat('walnut', lambda c: _wood(c) + .9 - 1.6 * ((c.iu % 4 == 0) if c.face != 'up' else 0), .8); m.cyl((0, 0), 7, 30, 42.6, st, n=8); m.cyl((0, 0), 7.5, 33.4, 38.8, st)
    for y, r in ((31, 7.3), (34, 7.8), (37.4, 7.8), (40.8, 7.3)): m.cyl((0, 0), r, y, y + 1.1, Mat('iron', _metal, .7, .5), cap=False)
    m.cyl((0, 0), 6, 42.5, 42.7, Mat('sky', _smooth, 0, -.6), capmat=Mat('sky', lambda c: 2.4 + 1.6 * (noise(c.W[..., 0] / 2, c.W[..., 2] / 2) > .3), 0))
    m.box((-.8, 24.4, -.8), (.8, 29.2, .8), COPPER, grain='y').box((-1.4, 26.4, -1.4), (1.4, 27.4, 1.4), BRASS); m.cyl((0, 0), 2, 23.6, 24.6, COPPER); m.cyl((0, 0), 3, 22.8, 23.7, COPPER)
    ch = canvas(3, 24)
    for y in range(24): ch[y, 1 if y % 4 < 2 else slice(0, 3, 2)] = RAMP['brass'][5 - y % 3]
    m.box((.8, 26.6, -.3), (4, 27.2, .3), BRASS, grain='x').sheet((3.2, 15, 0), (4.6, 27, 0), ch).box((3.2, 13, -.7), (4.6, 15, .7), OAK, grain='y')
    fr = []
    for t in range(8):
        i = canvas(32, 32); rng = np.random.default_rng(3)
        for q in range(26): x = int(rng.integers(6, 26)); y = (int(rng.integers(0, 32)) + 4 * t) % 32; x = int(16 + (x - 16) * (.6 + .4 * y / 32)); i[y:y + 3, x] = rgba('c9e2ef', 200); i[min(31, y + 3), x] = rgba('ffffff', 230)
        fr.append(i)
    m.anim('drops', fr, 1); r = ('drops', (0, 0, 1, 1)); m.sheet((-6, 1.6, 0), (6, 22.8, 0), r, ('y', 45, (0, 0, 0))).sheet((0, 1.6, -6), (0, 22.8, 6), r, ('y', 45, (0, 0, 0)))
    for q in range(5): m.box((-6.6 + 2.9 * q, .9, -7), (-4.8 + 2.9 * q, 1.6, 7), P, grain='z')
    for z in (-5, 5): m.box((-7, 0, z - .8), (7, .9, z + .8), P, grain='x')
    m.box((9.4, 14, -3), (10, 20, 3), P, grain='z').box((9.9, 13, -2.6), (10.5, 19, 2), Mat('white', _cloth, .5), grain='y'); return m.done(1.)


def bicycle():
    """Gaston's velocipede, heading south: wire wheels, sprung leather saddle, brass lamp. 1.75 m long in real size, standing on its wheels."""
    m = M('bicycle'); K, S = Mat('black', _metal, .5, .5), STEEL; R = 9.6; w = _spokes(38, 14, .13, .87, 'steel', .7)
    for zc in (-12.4, 12.8):
        m.ring((0, R, zc), R, 1.2, 1.3, Mat('iron', _smooth, .5, -.4), n=16, axis='x'); r = R - .9; m.sheet((0, R - r, zc - r), (0, R + r, zc + r), w); m.box((-1.5, R - .6, zc - .6), (1.5, R + .6, zc + .6), S, grain='x')
    t = 1.05; m.rod((0, 9, -1), 'x', -22.5, 16.4, t, K); top = (0, 24.2, -7.3)                          # seat tube
    for x in (-.95, .95): m.rod((x, R, 12.8), 'x', -22.5, 13.4, .7, K); m.rod((x, R, -12.4), 'x', 22.5, 12.8, .55, K); m.box((x - .3, 8.7, -12.6), (x + .3, 9.3, -1), K, grain='z')
    m.rod((0, 21.6, 7.8), 'x', -22.5, 6.6, 1.3, K); m.box((-.5, 20.8, -6.2), (.5, 21.9, 8.2), K, grain='z'); m.rod((0, 9, -1), 'x', 45, 13.8, t, K); m.box((-1.3, 20.6, 7), (1.3, 21.8, 9), K)
    m.box((-.4, 27, 4.6), (.4, 27.9, 7.6), S, grain='z').box((-6.6, 27, 7), (6.6, 27.9, 7.9), S, grain='x')
    for s_ in (-1, 1): m.box((s_ * 6.4 - .45, 27.02, 2), (s_ * 6.4 + .45, 27.88, 7.6), S, grain='z').box((s_ * 6.4 - .75, 26.7, -1.6), (s_ * 6.4 + .75, 28.2, 2.6), LEATHER, grain='z')
    m.box((-2.6, 25, -11.4), (2.6, 26.4, -7), LEATHER, grain='z').box((-1.4, 25, -7.2), (1.4, 26.2, -3.4), LEATHER, grain='z')
    for x in (-1.7, 1.1): m.box((x, 23.6, -10.6), (x + .6, 25, -10), S).box((x, 23.6, -10.4), (x + .6, 24.1, -7), S)
    ch = _spokes(18, 5, .3, .78, 'steel', 1.3); m.sheet((1.5, 6, -4), (1.5, 12, 2), ch); m.box((1.25, 11.4, -12.4), (1.75, 11.9, -1), IRON, grain='z').box((1.25, 6.4, -12.4), (1.75, 6.9, -1), IRON, grain='z'); m.sheet((1.5, R - 1.6, -14), (1.5, R + 1.6, -10.8), _spokes(10, 4, .4, .6, 'steel'))
    m.box((-2.2, 8.4, -1.6), (2.2, 9.6, -.4), S, grain='x').rod((2, 9, -1), 'x', 45, 4.4, .7, S); m.rod((-2, 9, -1), 'x', 225, 4.4, .7, S); m.box((1.8, 11.4, 1.2), (4.6, 12.4, 3), Mat('black', _smooth, .6, .6)).box((-4.6, 5.4, -5), (-1.8, 6.4, -3.2), Mat('black', _smooth, .6, .6))
    m.box((-1.5, 22.6, 9), (1.5, 26, 12), BRASS, grain='z').box((-1.8, 22.3, 11.8), (1.8, 26.3, 12.6), BRASS).box((-1.2, 23, 12.6), (1.2, 25.6, 12.7), flat('ffe9a8'), light=9)
    for z, a in ((-12.4, 0), (-12.4, -45), (-12.4, -90)): m.box((-1, R + R + .4, z - 4), (1, R + R + .8, z + 4), K, ('x', a, (0, R, z)) if a else None, grain='z')
    return m.done(.64)


def aeroplane_toy():
    """Tin biplane, nose to the south, its propeller turning (animated); red and cream. As a toy or model use scale .25; at scale 1.6 it is almost a real small aeroplane 4.5 blocks wide."""
    m = M('aeroplane_toy'); R, C, T = Mat('red', _paint, .9, .3), Mat('linen', _paint, .8, .8), Mat('oak', _wood, .7)
    m.box((-2.4, 7, -4), (2.4, 12, 10), R, grain='z').box((-2, 7.4, -12), (2, 11.4, -4), R, grain='z').box((-1.3, 8, -20), (1.3, 11, -12), R, grain='z').box((-2, 12, -1), (2, 12.8, 9), C, grain='z')
    m.cyl((0, 9.5), 2.9, 10, 13.2, Mat('steel', _metal, .7), axis='z'); m.cyl((0, 9.5), 1.2, 13.2, 15, BRASS, axis='z')
    for a in range(4): j = m.n(); m.box((-.6, 12, 10.6), (.6, 14, 12.4), IRON, grain='y'); m.turn(j, 'z', 45 + 90 * a, (0, 9.5, 0))
    def wing(w, h):
        i = tone('linen', 4.8 + .4 * noise(np.arange(w)[None] / 6, np.arange(h)[:, None] / 4)); i[:, ::6] = RAMP['linen'][3]; i[:2] = tone('red', np.full((2, w), 3.6)); i[-1] = RAMP['linen'][2]
        for x in (0, 1, 2, 3, 4, w - 5, w - 4, w - 3, w - 2, w - 1): i[:, x] = RAMP['red'][3 + (x % 3 == 0)]
        for cx in (13, w - 14): disc(i, cx + .5, h / 2, 5, 5, '22427d'); disc(i, cx + .5, h / 2, 3.4, 3.4, 'fcdb45'); disc(i, cx + .5, h / 2, 1.7, 1.7, 'c93c33')
        return i
    W = wing(92, 14)[::-1]; m.box((-23, 17.4, 1.6), (23, 18.3, 8.6), C, grain='x', paint={'up': W, 'down': W[::-1]}); W2 = wing(80, 13)[::-1]; m.box((-20, 7.2, .4), (20, 8.1, 6.9), C, grain='x', paint={'up': W2, 'down': W2[::-1]})
    for s_ in (-1, 1):
        for z in (2.2, 7): m.box((s_ * 16 - .35, 8, z - .35), (s_ * 16 + .35, 17.5, z + .35), T, grain='y')
        m.rod((s_ * 2, 12, 2.6), 'z', -s_ * 22.5, 5.8, .6, T); m.rod((s_ * 2, 12, 6.8), 'z', -s_ * 22.5, 5.8, .6, T); m.rod((s_ * 6.6, 8, 4.6), 'z', -s_ * 45, 13, .18, STEEL)
        m.rod((s_ * 1.6, 7.6, 5.4), 'z', -s_ * 157.5, 4.8, .7, T); m.cyl((2.6, 5.4), 2.5, s_ * 3.9 - .7, s_ * 3.9 + .7, Mat('black', _smooth, .5, .5), axis='x'); m.box((s_ * 3.9 - .85, 1.7, 4.5), (s_ * 3.9 + .85, 3.5, 6.3), BRASS)
    m.box((-3.9, 2.3, 5.1), (3.9, 2.9, 5.7), STEEL, grain='x'); tl = tone('linen', 4.8 + .4 * noise(np.arange(30)[None] / 5, np.arange(9)[:, None] / 4)); tl[:, ::5] = RAMP['linen'][3]; tl[-2:] = RAMP['red'][3]; m.box((-7.6, 10.2, -21.6), (7.6, 10.8, -17), C, grain='x', paint={'up': tl[::-1], 'down': tl})
    fin = tone('red', np.array([[3.6 + (x % 4 == 0) for x in range(11)]] * 11)); yy, xx = np.mgrid[0:11, 0:11]; fin[(xx < 4 - yy * .4 + 2) & (yy < 5) & (xx < 5 - yy)] = 0; m.box((-.3, 10.8, -22), (.3, 16.4, -16.4), None, faces='west east', paint={'east': fin, 'west': fin[:, ::-1]})
    m.box((-1.5, 11.95, -3.4), (1.5, 12.7, 1.2), Mat('black', _smooth, .6, .2)).box((-1.8, 12, 1), (1.8, 14, 1.3), flat('c9e2ef', 130), faces='north south').box((-.9, 11.8, -3), (.9, 14.4, -1.4), LEATHER).box((-.5, 7, -19.8), (.5, 8.2, -18.6), IRON)
    fr = []
    for t in range(4):
        i = canvas(32, 32); yy, xx = np.mgrid[0:32, 0:32]; r = np.hypot(xx - 15.5, yy - 15.5); a = np.arctan2(yy - 15.5, xx - 15.5) - t * math.pi / 4
        i[(r < 15.5) & (r > 3)] = rgba('d2b27a', 38)
        for da, al in ((0, 255), (-.22, 120), (-.44, 70)): q = (np.abs(np.sin(a - da)) * r < 1.5 + .05 * r) & (r < 15.3); q2 = q & (i[..., 3] < al); i[q2] = np.append(RAMP['oak'][4][:3], al)
        i[(r > 13) & (i[..., 3] == 255)] = RAMP['yellow'][4]; fr.append(i)
    m.anim('prop', fr, 1); m.sheet((-8, 1.5, 14.2), (8, 17.5, 14.2), ('prop', (0, 0, 1, 1))); return m.done(.25)


def cockpit_scale():
    """Balance for weighing fighting cocks: the bird's canvas sling on the west side, a brass pan with iron weights on the east, a slate with the figures on the post. 1.7 m high in real size."""
    m = M('cockpit_scale'); W, B = Mat('walnut', _wood, .9, .3), BRASS; m.box((-9, 0, -2), (9, 2, 2), W, grain='x').box((-2, 0, -8), (2, 1.9, 8), W, grain='z').box((-1.4, 2, -1.4), (1.4, 37, 1.4), W, grain='y').box((-2, 34, -2), (2, 35.2, 2), B)
    for a, s_ in ((45, 1), (-45, -1)): m.rod((s_ * 6.2, 1.8, 0), 'z', s_ * 45, 7.6, 1.4, W); m.rod((0, 1.8, s_ * 6.2), 'x', -s_ * 45, 7.6, 1.4, W)
    m.box((-1.1, 36.8, -1.1), (1.1, 40.6, 1.1), B, grain='y').box((-.5, 40.6, -.5), (.5, 42.6, .5), B); j = m.n(); m.box((-17.6, 38, 1.2), (17.6, 39.6, 2.2), B, grain='x').box((-1.2, 37.4, 1.1), (1.2, 40.2, 2.7), STEEL).box((-.25, 32.4, 2.3), (.25, 38, 2.7), STEEL, grain='y')
    sc = canvas(16, 9); yy, xx = np.mgrid[0:9, 0:16]; r = np.hypot(xx - 7.5, yy + 1); sc[(r < 9) & (r > 5)] = rgba('f6ecd6'); sc[(r < 9) & (r > 7) & (xx % 2 == 0)] = rgba('21161a'); m.sheet((-4, 30.2, 2), (4, 34.7, 2), sc)
    for x in (-16.8, 16.8): m.box((x - .7, 36.6, 1), (x + .7, 39.8, 2.4), STEEL)
    ch = canvas(3, 40)
    for y in range(40): ch[y, 1 if y % 4 < 2 else slice(0, 3, 2)] = RAMP['steel'][5 - y % 3]
    for x, y0 in ((-16.8, 22), (16.8, 17)):
        for a in (-22.5, 22.5): L = (36.6 - y0) / math.cos(math.radians(22.5)); m.sheet((x - .75, 36.6 - L, 1.7), (x + .75, 36.6, 1.7), ch[:int(L * 2)], ('z', a, (x, 36.6, 1.7)))
    cv = Mat('linen', _cloth, .5, -.6); m.box((-23.4, 21, -.4), (-22.4, 22.4, 3.8), OAK, grain='z').box((-11.2, 21, -.4), (-10.2, 22.4, 3.8), OAK, grain='z')
    m.box((-22.4, 15.6, -.6), (-21.4, 21.4, 4), cv, ('z', 22.5, (-22, 21.4, 0)), grain='y').box((-12.2, 15.6, -.6), (-11.2, 21.4, 4), cv, ('z', -22.5, (-11.6, 21.4, 0)), grain='y').box((-20.4, 14.8, -.8), (-13.2, 16.4, 4.2), cv, grain='x')
    H, G = Mat('orange', _feather, .4), Mat('green', _feather, .5, -.8)                    # the cock sitting in the sling
    m.box((-20, 16.4, -.2), (-14, 20.4, 3.6), Mat('mahogany', _feather, .5, .4), grain='x').box((-21.4, 18.6, .4), (-18.6, 22.4, 3), G, ('z', 22.5, (-19.4, 19, 0)), grain='y').box((-15.6, 19, .5), (-13.2, 24, 2.9), H, grain='y').box((-15.4, 23.6, .6), (-12.9, 26, 2.8), Mat('red', _smooth, .6, .3)).box((-13, 24, 1.3), (-11.8, 25, 2.1), Mat('yellow', _smooth, .5)).box((-15, 26, 1.4), (-13.2, 27, 2), Mat('red', _smooth, .5, .8))
    m.box((-13.9, 24.7, 2.8), (-13.2, 25.4, 2.86), flat('14101c'))
    m.cyl((16.8, 1.7), 6.4, 16.2, 17.2, B); m.ring((16.8, 17.6, 1.7), 6.7, .6, 1, B)
    for x, z, h, r in ((15, .4, 4.2, 1.7), (18.8, 3, 3, 1.4), (18.6, -.6, 2.2, 1.1)): m.box((x - r, 17.2, z - r), (x + r, 17.2 + h, z + r), Mat('iron', _metal, .9, .4), grain='y').box((x - .5, 17.2 + h, z - .5), (x + .5, 18 + h, z + .5), IRON)
    sl = tone('iron', np.full((14, 14), 1.6)); sl[0] = sl[-1] = RAMP['oak'][4]; sl[:, 0] = sl[:, -1] = RAMP['oak'][4]; digits(sl, 2, 2, '4', 'e0e8ec'); digits(sl, 7, 2, '1', 'e0e8ec'); digits(sl, 2, 8, '3', 'e0e8ec'); digits(sl, 7, 8, '9', 'f3936a'); m.box((-3.5, 22, 1.4), (3.5, 29, 1.9), OAK, paint={'south': sl}); return m.done(.64)


def mosquito_net():
    """Mosquito net over a bed: hangs from a ring near the ceiling, falls round a bed 2 blocks long (east-west) and 1 wide, drawn open on the south side. 2.9 m high at scale 1; the bed is not part of it. See-through."""
    m = M('mosquito_net')
    def net(w, h, wl, wr, k, hem=False, slope=None):
        """w x h dots; slope = (half width at the top, at the bottom) in dots cuts it to a trapezoid."""
        i = canvas(w, h); yy, xx = np.mgrid[0:h, 0:w]; f = noise(xx / 3.4 + k, yy / 40, k); th = (xx % 2 == 0) | (yy % 2 == 0); al = 62 + 34 * f + 26 * ((xx + yy) % 2 == 0) + 60 * (f > .55); v = 4.7 + 1.2 * f; i[:] = tone('white', v); i[..., 3] = np.clip(al, 30, 190)
        if slope: hw = slope[0] + (slope[1] - slope[0]) * yy / (h - 1); d = hw - np.abs(xx - (w - 1) / 2); i[d < -.5] = 0; i[(d >= -.5) & (d < 1), 3] = 150
        else: i[:, [0, -1], 3] = 170
        if hem: i[-3:, :, 3] = 225; i[-3, :] = RAMP['white'][3]; i[-1, (xx[0] % 4) == 0] = 0
        return i
    X0, Z0 = 5, 5; t = math.tan(math.radians(22.5)); H = 45; ye = H - (18 - X0) / t; yn = H - (12 - Z0) / t        # east-west slopes end at ye, north-south ones at yn
    Le, Ln = (18 - X0) / math.sin(math.radians(22.5)), (12 - Z0) / math.sin(math.radians(22.5))
    for s_ in (-1, 1):
        # end panels: slope to ye, then straight; as wide as the long sides allow
        n1 = net(48, int(Le * 2), 0, 0, 3 + s_, slope=None); yy, xx = np.mgrid[0:n1.shape[0], 0:48]; hw = np.minimum(Z0 + yy / 2 * math.cos(math.radians(22.5)) * t, 12) * 2; d = hw - np.abs(xx - 23.5); n1[d < -.5] = 0; n1[(d >= -.5) & (d < 1), 3] = 150
        m.sheet((s_ * X0, H - Le, -12), (s_ * X0, H, 12), n1, ('z', s_ * 22.5, (s_ * X0, H, 0))); m.sheet((s_ * 18, 1, -12), (s_ * 18, ye, 12), net(48, int((ye - 1) * 2), 0, 0, 7 + s_, True))
    b = net(72, int(Ln * 2), 0, 0, 12, slope=(X0 * 2, (X0 + (H - yn) * t) * 2)); m.sheet((-18, H - Ln, -Z0), (18, H, -Z0), b, ('x', 22.5, (0, H, -Z0))); m.sheet((-18, H - Ln, Z0), (18, H, Z0), b[:, ::-1], ('x', -22.5, (0, H, Z0)))
    def side(k, part):
        h = int((yn - 1) * 2); i = net(72, h, 0, 0, k, True); yy, xx = np.mgrid[0:h, 0:72]; hw = np.minimum(X0 + (H - yn + yy / 2) * t, 18) * 2; d = hw - np.abs(xx - 35.5); i[d < -.5] = 0; i[(d >= -.5) & (d < 1) & (i[..., 3] > 0), 3] = 150
        if part:                                                                          # parted curtain, gathered to both sides
            g = np.clip((yy / h) * 34, 0, 26) + 2 * np.sin(yy / 5); q = np.abs(xx - 35.5) < g; i[q] = 0; e = (np.abs(xx - 35.5) < g + 5) & ~q & (i[..., 3] > 0); i[e, 3] = 170 + 40 * (xx[e] % 2); i[(np.abs(xx - 35.5) < g + 1.4) & ~q & (i[..., 3] > 0)] = RAMP['white'][5]
        return i
    m.sheet((-18, 1, -12), (18, yn, -12), side(20, False)); m.sheet((-18, 1, 12), (18, yn, 12), side(31, True))
    m.ring((0, H + .3, 0), 5.6, .8, 1, OAK, n=8); fl = canvas(24, 6)
    for x in range(24): fl[:4 + (x % 4 in (1, 2)), x] = RAMP['white'][5 - (x % 4 == 0) * 2]
    for k in range(4): j = m.n(); m.sheet((-5.2, H - 2.6, 5.3), (5.2, H + .4, 5.3), fl); m.turn(j, 'y', 90 * k)
    for k in range(4): j = m.n(); m.box((-.2, H + .6, 4.6), (.2, H + .9, 5.2), LINEN); m.turn(j, 'y', 90 * k)
    m.box((-5, H + .6, -.2), (5, H + .9, .2), LINEN, grain='x').box((-.2, H + .62, -5), (.2, H + .92, 5), LINEN, grain='z').box((-.25, H + .6, -.25), (.25, H + 3, .25), LINEN, grain='y'); m.box((-.9, H + 1.2, -.5), (.9, H + 2.2, .5), Mat('sky', _cloth, .6, .6)).rod((.6, H + 1.6, .4), 'z', 157.5, 3, (.7, .3), Mat('sky', _cloth, .5, .4)); m.rod((-.6, H + 1.6, .4), 'z', -157.5, 2.6, (.7, .3), Mat('sky', _cloth, .5, .4))
    return m.done(1.)


def parasol_white_table():
    """White wrought-iron table of the banana company's terraces under a striped parasol, a jug of lemonade and two glasses on it. 2.4 m across, 2.8 m high at scale 1; chairs are up to you."""
    m = M('parasol_white_table'); W = Mat('enamel', _paint, .7, .9); cl = _gores(['white', 'leaf'], .6, .4); R = 19.4
    lat = lambda c: np.where((np.floor(c.W[..., 0] / 1.1 + 50) + np.floor(c.W[..., 2] / 1.1 + 50)) % 2 == 0, 5.2, 3.4) + (np.hypot(c.W[..., 0], c.W[..., 2]) > 8.6) * 1.
    m.cyl((0, 0), 9.6, 11.4, 12.2, W, capmat=Mat('enamel', lat, 0)); m.cyl((0, 0), 9.9, 11, 11.8, W, cap=False)
    for k in range(4): j = m.n(); m.rod((2.2, 5.8, 0), 'z', -45, 7.6, .9, W); m.rod((2.2, 6.2, 0), 'z', -135, 7.2, .9, W); m.box((6.4, 0, -.9), (8.4, .9, .9), W); m.turn(j, 'y', 90 * k)
    m.cyl((0, 0), 2.6, 5.4, 6.6, W); m.box((-.7, 1, -.7), (.7, 41, .7), W, grain='y'); m.cyl((0, 0), 4, 0, 1.6, W); m.box((-1.2, 32, -1.2), (1.2, 33.4, 1.2), BRASS)
    un = Mat(np.concatenate([RAMP['white'], RAMP['leaf']]), lambda c: 2.4 + 7 * (((np.degrees(np.arctan2(c.W[..., 2], c.W[..., 0])) + 22.5) // 45) % 2) + .8 * (np.abs(np.degrees(np.arctan2(c.W[..., 2], c.W[..., 0])) % 45 - 22.5) < 2), 0)
    _canopy(m, 36, R, [(1, 0), (.93, 1.2), (.8, 2.5), (.62, 3.8), (.42, 4.9), (.2, 5.8), (.1, 6.2)], cl, un); w = R * math.tan(math.pi / 8)
    for k in range(8):
        dr = canvas(33, 6); c = RAMP['white' if (k + 2) % 2 == 0 else 'leaf']
        for x in range(33): h = 3 + int(round(2.2 * abs(math.sin((x + .5) / 33 * math.pi * 3)))); dr[:h, x] = c[4 - (x % 3 == 0)]; dr[h - 1, x] = c[2]
        m.box((-w, 33.6, R - .05), (w, 36.6, R - .05), None, ('y', 45 * k, (0, 0, 0)) if k else None, faces='south north', paint={'south': dr, 'north': dr})
    m.box((-.5, 42, -.5), (.5, 44.6, .5), BRASS, grain='y')
    G, J = _glass('f4fbfd', 60), np.tile(rgba('f3e27a', 170), (7, 1)).astype(np.uint8); LJ = Mat(J, lambda c: 3, 0); m.box((3.6, 12.3, 2), (6, 15, 4.4), LJ).box((3.3, 12.2, 1.7), (6.3, 17, 4.7), G, faces='north south west east').box((6.3, 13, 2.8), (7.2, 16, 3.6), G)
    for x, z in ((-5, 3.6), (-2.6, -5.4)): m.box((x - .7, 12.3, z - .7), (x + .7, 13.8, z + .7), LJ).box((x - .9, 12.2, z - .9), (x + .9, 14.8, z + .9), G, faces='north south west east').box((x + .1, 13, z), (x + .4, 16, z + .3), Mat('red', _smooth, .2), ('z', -22.5, (x, 13, z)))
    return m.done(1.)


# ================================================================== catalogue
NAMES = """rifles_stack sabre machine_gun_tripod chess_board dominoes playing_cards lottery_tickets accordion flying_carpet umbrella umbrella_closed
hammock_red hammock_white sheets_ascending sheets_line bedpan candlestick candelabra crucifix saint_joseph saint_joseph_whole virgin censer coffin_child clock_dancing
dentures_glass ash_cross money_bundle poster_circus poster_company butterfly butterfly_b butterfly_c butterfly_rest scorpion ants_trail ants_cluster
fish_tropical fish_tropical_red fish_tropical_blue crab crocodile heron_white heron_pink turtle_gold snake white_dog rooster_fighting signal_lamp luggage_cart
telegraph pith_helmet bathtub shower_barrel bicycle aeroplane_toy cockpit_scale mosquito_net parasol_white_table""".split()


# name: (scale for real size, rise at scale 1, (width, height, depth) in pixels)
INFO = {
    'rifles_stack': (0.5, 1.122, (34.3, 36.9, 34.3)),
    'sabre': (0.42, 0.308, (47.6, 16.6, 4.6)),
    'machine_gun_tripod': (0.5, 0.738, (24.6, 23.6, 38.7)),
    'chess_board': (0.3, 0.256, (26.8, 8.2, 27.0)),
    'dominoes': (0.25, 0.182, (30.6, 5.8, 32.0)),
    'playing_cards': (0.2, 0.075, (34.8, 2.4, 34.8)),
    'lottery_tickets': (0.22, 0.194, (28.2, 6.2, 27.2)),
    'accordion': (0.36, 0.561, (32.9, 18.4, 10.1)),
    'flying_carpet': (1.0, 0.478, (28.8, 11.3, 43.7)),
    'umbrella': (0.55, 1.062, (30.0, 34.0, 30.0)),
    'umbrella_closed': (0.45, 1.177, (8.6, 37.7, 4.7)),
    'hammock_red': (1.0, 1.014, (48.0, 14.4, 18.0)),
    'hammock_white': (1.0, 1.014, (48.0, 14.4, 18.0)),
    'sheets_ascending': (1.0, 1.302, (47.0, 40.7, 20.2)),
    'sheets_line': (1.0, 1.159, (48.0, 29.3, 8.7)),
    'bedpan': (0.32, 0.175, (22.6, 5.6, 27.0)),
    'candlestick': (0.2, 0.916, (12.0, 29.3, 12.0)),
    'candelabra': (0.28, 1.095, (29.4, 35.0, 12.8)),
    'crucifix': (0.4, 1.278, (25.4, 40.9, 14.0)),
    'saint_joseph': (0.68, 1.250, (19.9, 40.0, 21.4)),
    'saint_joseph_whole': (0.68, 1.250, (16.8, 40.0, 17.2)),
    'virgin': (0.62, 1.266, (16.0, 40.5, 16.0)),
    'censer': (0.4, 1.184, (11.8, 37.9, 11.8)),
    'coffin_child': (0.5, 0.369, (41.1, 11.8, 15.2)),
    'clock_dancing': (0.2, 1.069, (21.8, 34.2, 20.0)),
    'dentures_glass': (0.17, 0.730, (11.6, 23.4, 10.9)),
    'ash_cross': (0.15, 0.500, (16.0, 16.0, 0.3)),
    'money_bundle': (0.24, 0.215, (29.1, 7.0, 23.3)),
    'poster_circus': (1.0, 0.760, (16.0, 23.7, 1.7)),
    'poster_company': (1.0, 0.760, (16.0, 23.7, 1.7)),
    'butterfly': (0.3, 0.270, (31.0, 19.9, 15.2)),
    'butterfly_b': (0.3, 0.270, (31.0, 19.9, 15.2)),
    'butterfly_c': (0.3, 0.270, (31.0, 19.9, 15.2)),
    'butterfly_rest': (0.3, 0.361, (22.1, 11.5, 15.2)),
    'scorpion': (0.2, 0.505, (21.7, 15.8, 37.1)),
    'ants_trail': (0.5, 0.002, (16.0, 0.1, 16.0)),
    'ants_cluster': (0.5, 0.081, (23.4, 2.6, 23.2)),
    'fish_tropical': (0.3, 0.013, (8.3, 20.4, 24.2)),
    'fish_tropical_red': (0.3, 0.013, (8.3, 20.4, 24.2)),
    'fish_tropical_blue': (0.3, 0.013, (8.3, 20.4, 24.2)),
    'crab': (0.25, 0.439, (31.1, 14.1, 14.0)),
    'crocodile': (1.0, 0.331, (27.0, 10.6, 45.7)),
    'heron_white': (0.42, 1.157, (8.0, 37.0, 27.7)),
    'heron_pink': (0.42, 0.618, (8.0, 19.8, 31.6)),
    'turtle_gold': (0.35, 0.303, (24.0, 9.7, 32.7)),
    'snake': (0.36, 0.564, (20.8, 18.0, 22.7)),
    'white_dog': (0.48, 0.838, (17.8, 26.8, 22.6)),
    'rooster_fighting': (0.36, 0.840, (9.6, 26.9, 32.4)),
    'signal_lamp': (0.23, 0.759, (12.2, 24.3, 12.9)),
    'luggage_cart': (1.0, 0.739, (42.2, 23.6, 18.8)),
    'telegraph': (0.32, 0.423, (30.0, 13.7, 23.3)),
    'pith_helmet': (0.3, 0.419, (22.0, 13.4, 25.6)),
    'bathtub': (0.7, 0.719, (42.2, 23.0, 21.3)),
    'shower_barrel': (1.0, 1.334, (21.2, 42.7, 20.8)),
    'bicycle': (0.64, 0.881, (14.3, 28.2, 45.2)),
    'aeroplane_toy': (0.25, 0.575, (46.0, 18.2, 37.0)),
    'cockpit_scale': (0.64, 1.331, (49.2, 42.6, 16.4)),
    'mosquito_net': (1.0, 1.531, (36.0, 47.0, 24.0)),
    'parasol_white_table': (1.0, 1.394, (38.8, 44.6, 38.8)),
}


def build(names=NAMES):
    """Write all models and textures of this module into the resource pack (a few seconds). Needs fonts of Windows for the lettering."""
    for n in names: globals()[n]()


def put(c, x, y, z, name, yaw=0, scale=None, pitch=0, extra='{}'):
    """Stand a prop on canvas or world c: (x, z) is its middle, y the height of the surface it stands on (floor block + 1, slab + .5, table top ...).
    scale: default is real size (INFO). For wall and hanging pieces read the notes in the docs and use w.prop instead."""
    s, rise, _ = INFO[name]; s = scale or s; c.prop(x, y + rise * s, z, name, s, yaw, pitch, extra)
