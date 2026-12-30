"""The gypsy camp, every March: x 108..186, z -112..-34, and the path from its north side into the jungle.

Every tent is two things.  A shell of wool blocks keeps light and people out and is what one sees from inside.  Over it lies
one large item model (class Big, written into the resource pack by build) with the cut cloth: sagging roofs, scallops, patches
with their stitches, ropes, pegs, flags.  So a whole tent roof is a single entity.
"""
import math
import zlib

import numpy as np

from . import arch as A, es, flora, furn as F, people, props_a as pa, props_b as pb, rp
from .arch import _h, noise
from .blocks import S

G = 66                                   # ground block of the camp
RAMP = pb.RAMP
TAU = math.tau
SHOWN = '{Tags:["gyp"],view_range:%.2ff,brightness:{sky:15,block:%d}}'          # the tag keeps stream.py from taking tents for indoor things


def rnd(*k):
    """The same number 0..1 for the same key, whatever was drawn before."""
    return (zlib.crc32(repr(k).encode()) % 100003) / 100003


def TWIST(al, ac, k): return RAMP['straw'][np.clip(np.rint(2.6 + 1.5 * ((np.floor(al * 16) + k) % 2)), 0, 6).astype(int)]


def pick(l, *k): return l[int(rnd(*k) * len(l)) % len(l)]


# ------------------------------------------------------------------ large models in metres
class Big:
    """A model as large as a tent.  Metres, x east, y up, z south, origin = where the entity stands (yaw 0).  Texture 16 px a metre."""
    ALL = {}

    def __init__(self, name): self.name, self.el = 'gyp_' + name, []

    def quad(self, a, b, c, d, paint, light=0, both=True, px=16, grow=.75):
        """Flat piece with the corners a top left, b top right, c bottom right, d bottom left as seen from its front.
        paint(s, t, P): s runs 0..1 from left to right, t from top to bottom, P the places in metres; gives RGBA."""
        a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); m = (a + b + c + d) / 4
        U = b - a + c - d; U /= np.linalg.norm(U); V = d - a + c - b; V -= U * (V @ U); V /= np.linalg.norm(V); N = np.cross(V, U)
        q = np.array([[(p - m) @ U, (p - m) @ V] for p in (a, b, c, d)]); lo, hi = q.min(0), q.max(0)
        if grow: lo, hi = lo - .5 / px, hi + .5 / px
        n = np.maximum(1, np.ceil((hi - lo) * px - 1e-6).astype(int)); mid = (lo + hi) / 2; lo, hi = mid - n / px / 2, mid + n / px / 2
        gy, gx = np.mgrid[0:n[1], 0:n[0]]; X = lo[0] + (gx + .5) / px; Y = lo[1] + (gy + .5) / px
        s, t = np.full(X.shape, .5), np.full(X.shape, .5)                       # invert the bilinear map
        for _ in range(6):
            fx = (1 - s) * (1 - t) * q[0, 0] + s * (1 - t) * q[1, 0] + s * t * q[2, 0] + (1 - s) * t * q[3, 0] - X
            fy = (1 - s) * (1 - t) * q[0, 1] + s * (1 - t) * q[1, 1] + s * t * q[2, 1] + (1 - s) * t * q[3, 1] - Y
            xs = (1 - t) * (q[1, 0] - q[0, 0]) + t * (q[2, 0] - q[3, 0]); xt = (1 - s) * (q[3, 0] - q[0, 0]) + s * (q[2, 0] - q[1, 0])
            ys = (1 - t) * (q[1, 1] - q[0, 1]) + t * (q[2, 1] - q[3, 1]); yt = (1 - s) * (q[3, 1] - q[0, 1]) + s * (q[2, 1] - q[1, 1])
            D = xs * yt - xt * ys; D = np.where(np.abs(D) < 1e-6, 1e-6, D); s = np.clip(s - (yt * fx - xt * fy) / D, -.5, 1.5); t = np.clip(t - (xs * fy - ys * fx) / D, -.5, 1.5)
        P = m + X[..., None] * U + Y[..., None] * V
        im = np.asarray(paint(np.clip(s, 0, 1), np.clip(t, 0, 1), P), np.uint8).copy(); in_ = np.full(X.shape, 1e9)
        for i in range(4):
            p0, p1 = q[i], q[(i + 1) % 4]; e = p1 - p0; L = np.linalg.norm(e)
            if L > 1e-6: in_ = np.minimum(in_, (e[0] * (Y - p0[1]) - e[1] * (X - p0[0])) / L)
        im[in_ < -grow / px] = 0
        self.el.append(dict(c=m + mid[0] * U + mid[1] * V, R=np.stack([U, N, V], 1), s=(n[0] / px, 0, n[1] / px), f={'up': im, **({'down': im[::-1]} if both else {})}, light=light)); return self

    def bar(self, p, q, t, mat, light=0, px=16, up=(0, 1, 0)):
        """Pole, rope or plank from p to q, t = thickness or (width, thickness); mat = ramp name, or paint(along m, across 0..1, side) -> tones or RGBA."""
        p, q = np.array(p, float), np.array(q, float); V = q - p; L = np.linalg.norm(V); V = V / L; w, h = (t, t) if np.isscalar(t) else t
        up = np.array(up, float) if abs(V @ np.array(up, float)) < .98 else np.array([1., 0, 0]); U = np.cross(up, V); U /= np.linalg.norm(U); N = np.cross(V, U)
        n = max(1, round(L * px)); f = {}
        for k, (face, wd) in enumerate((('up', w), ('down', w), ('west', h), ('east', h))):
            m = max(1, min(int(math.ceil(wd * px)), 24)); al, ac = np.meshgrid((np.arange(n) + .5) / px, (np.arange(m) + .5) / m, indexing='ij')
            v = mat(al, ac, k) if callable(mat) else 3.1 + noise(al * 1.7, ac * 3 + k * 5, p[0] * 9 + p[2] * 5, 1., 7) * 2.2 - 1 + (.5 if k == 0 else 0) - (.8 if k == 1 else 0)
            im = v if np.ndim(v) == 3 else pb.tone(CLOTH[mat], v)
            f[face] = im if k == 0 else im[::-1] if k == 1 else np.swapaxes(im, 0, 1) if k == 2 else np.swapaxes(im, 0, 1)[:, ::-1]
        e = f['up'][:1]; f['north'] = f['south'] = np.repeat(e, max(1, min(24, int(math.ceil(h * px)))), 0)
        self.el.append(dict(c=(p + q) / 2, R=np.stack([U, N, V], 1), s=(w, h, L), f=f, light=light)); return self

    def rope(self, p, q, sag=0., t=.045, mat=None, n=None):
        L = math.dist(p, q); n = n or (max(2, min(8, round(L / 2))) if sag else 1)
        P = [tuple(a + (b - a) * i / n - (4 * sag * (i / n) * (1 - i / n) if k == 1 else 0) for k, (a, b) in enumerate(zip(p, q))) for i in range(n + 1)]
        for a, b in zip(P, P[1:]): self.bar(a, b, t, mat or TWIST)
        return P

    def flag(self, x, y, z, size, colours, yaw=70, light=0):
        """Flag streaming from a pole at (x, y, z) = its upper corner."""
        o = np.array([x, y, z], float); w = size * .5
        for i in range(3):
            a = math.radians(yaw + (14, -16, 12)[i]); n = o + np.array([math.cos(a) * w, -.06 * size, math.sin(a) * w]); h0, h1 = size * (.8 - .16 * i), size * (.8 - .16 * (i + 1))
            def paint(s, t, P, i=i): return cloth(colours, stripe=.0, seed=i, plain=True)(s * w + i * w, t * h0, P, 0 if t is None else (t * len(colours)).astype(int))
            self.quad(o, n, n - [0, h1, 0], o - [0, h0, 0], paint, light); o = n
        return self

    def done(self):
        """Write model and texture; returns the scale the entity needs."""
        hd = lambda e: np.max(np.abs(e['c']) + np.array(e['s']) / 2); k = max(max(hd(e) for e in self.el) / 1.5, .05) * 1.0005; u = 16 / k
        arts, ids, out = [], {}, []
        for e in self.el:
            for t in e['f'].values():
                if (t.shape, t.tobytes()) not in ids: ids[(t.shape, t.tobytes())] = len(arts); arts.append(t)
        pos, T = pb._pack([t.shape[:2] for t in arts]); low = max(y + t.shape[0] for t, (x, y) in zip(arts, pos)); Th = T
        while Th // 2 >= low: Th //= 2                                           # no empty lower half in the atlas
        at = np.zeros((Th, T, 4), np.uint8); r, r2 = 16 / T, 16 / Th
        for t, (x, y) in zip(arts, pos): at[y:y + t.shape[0], x:x + t.shape[1]] = t
        rp.texture('item/' + self.name, at)
        for e in self.el:
            c = e['c'] * u + 8; h = np.array(e['s']) * u / 2; R = e['R']
            y = -math.asin(max(-1, min(1, R[2, 0]))); x, z = (math.atan2(R[2, 1], R[2, 2]), math.atan2(R[1, 0], R[0, 0])) if abs(R[2, 0]) < .99999 else (math.atan2(-R[1, 2], R[1, 1]), 0.)
            q = {'from': [round(float(v), 4) for v in c - h], 'to': [round(float(v), 4) for v in c + h], 'faces': {}}
            for f, t in e['f'].items():
                (px, py), (hh, ww) = pos[ids[(t.shape, t.tobytes())]], t.shape[:2]; i = .03
                q['faces'][f] = {'uv': [round(v * k_, 5) for v, k_ in ((px + i, r), (py + i, r2), (px + ww - i, r), (py + hh - i, r2))], 'texture': '#t'}
            q['rotation'] = {'x': round(math.degrees(x), 4), 'y': round(math.degrees(y), 4), 'z': round(math.degrees(z), 4), 'origin': [round(float(v), 4) for v in c]}
            if e['light']: q['light_emission'] = e['light']
            out.append(q)
        rp.model(self.name, out, {'t': 'item/' + self.name}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
        Big.ALL[self.name] = k; return k


def place(c, b, x, y, z, view=.7, block=None, sky=None):
    """Finish a Big drawn in the canvas' own coordinates and hang it at (x, y, z), an air cell in the middle of it, whose light it takes."""
    for e in b.el: e['c'] = e['c'] - np.array([x, y, z], float)
    k = b.done(); c.prop(x, y, z, b.name, k, 0, extra='{view_range:%.2ff%s}' % (view, '' if block is None else ',brightness:{sky:%d,block:%d}' % (15 if sky is None else sky, block)))


def show(c, x, y, z, name, yaw=0, view=2.4, block=0, natural=False, scale=1., extra=None):
    """Stand a Big model with its origin on the point (x, y, z)."""
    c.prop(x, y, z, 'gyp_' + name, Big.ALL['gyp_' + name] * scale, yaw, extra=extra or ('{view_range:%.2ff}' % view if natural else SHOWN % (view, block)))


# ------------------------------------------------------------------ painted cloth
CLOTH = {**{k: RAMP[k] for k in RAMP},
         'purple': pb._hex('1c0f2e 2f1748 48236b 63328c 7f4aa6 a070c0 c39fda'), 'plum': pb._hex('250a24 3f1239 5e1d52 7f2f6b 9e4a85 bd70a1 dba4c4'),
         'night': pb._hex('0a0a1c 11122c 1a1d41 262c5a 353e76 4b5796 6b79b4'), 'teal': pb._hex('08242a 0f3a40 185558 247474 3a9590 62b5a9 98d3c3'),
         'mustard': pb._hex('4a2c0c 70440f 986216 bd8221 d9a136 ebbf5c f7dc92'), 'rust2': pb._hex('32130c 531f12 7a301a a14524 c25f35 da8150 ecab7d'),
         'dirty': pb._hex('3b372f 524d42 6b6556 857e6c 9f9783 b7af9a cdc6b2'), 'mould': pb._hex('272b25 383e34 4c5345 62695a 7a8170 949a87 aeb3a0')}
GOLD = CLOTH['gold']


def tone(ramp, v): return pb.tone(CLOTH[ramp], v)


def cloth(cols, stripe=2., seed=0, patches=.14, extra=(), wear=.35, fold=1., seam=True, plain=False, dots=None, hem=None, height=None, foot=0.):
    """Painter of sewn canvas.  Returns f(S, T, P, index=None): S metres along the edge, T metres down the slope.
    cols: ramps of the stripes; patches: share of 1.3 m squares with a patch sewn on; dots: 'stars' or 'moons' in gold; foot: mud at the bottom (metres, needs height)."""
    pal = np.stack([CLOTH[k] for k in list(cols) + list(extra)]); n = len(cols); m = len(pal)
    def f(S_, T, P, index=None):
        i = index if index is not None else np.floor(S_ / stripe).astype(int); i = np.asarray(i) % n; sx = np.asarray(S_, float); ty = np.asarray(T, float)
        ix, iy = np.floor(sx * 16).astype(int), np.floor(ty * 16).astype(int)
        v = 3.25 + fold * 1.5 * (noise(sx * 2.2, ty * .32, seed + .5, 1., 3) - .5) + fold * .8 * (noise(sx * 5.5, ty * .8, seed + 3.5, 1., 4) - .5) + .12 * ((ix + iy) % 2) + wear * 1.4 * (noise(P[..., 0], P[..., 1], P[..., 2], 1.7, 5) - .5)
        if seam and stripe and index is None:
            d = np.mod(sx, stripe) * 16; e = (d < 1) | (d > stripe * 16 - 1); v = v - 1.3 * (d < 1) + .35 * (e & (iy % 4 < 2))
        if patches:
            gx, gy = np.floor(sx / 1.3).astype(int), np.floor(ty / 1.2).astype(int); has = _h(gx, gy, gx * 0 + seed, 61) < patches
            u, w = np.mod(sx, 1.3) / 1.3, np.mod(ty, 1.2) / 1.2; x0, x1 = .06 + .22 * _h(gx, gy, gx * 0 + seed, 62), .94 - .22 * _h(gx, gy, gx * 0 + seed, 63); y0, y1 = .05 + .25 * _h(gx, gy, gx * 0 + seed, 64), .95 - .25 * _h(gx, gy, gx * 0 + seed, 65)
            in_ = has & (u > x0) & (u < x1) & (w > y0) & (w < y1); rim = np.minimum(np.minimum(u - x0, x1 - u) * 1.3, np.minimum(w - y0, y1 - w) * 1.2) * 16
            i = np.where(in_, (i + 1 + (_h(gx, gy, gx * 0 + seed, 66) * (m - 1)).astype(int)) % m, i); v = np.where(in_, v + .35 - .3 * (np.mod(ix // 3 + iy // 3, 2) * (_h(gx, gy, gx * 0 + seed, 67) > .6)), v)
            v = np.where(in_ & (rim < 1.2), v - 1.7 * ((ix + iy) % 3 < 2), v)
        if foot and height is not None: v = v - 2.0 * np.clip((ty - (height - foot)) / foot, 0, 1) * (.55 + noise(sx, ty, seed, .7, 8))
        if hem: d = np.abs(ty - hem[0]); i = np.where(d < hem[1], m, i)
        c = np.concatenate([pal, CLOTH[hem[2]][None]]) if hem else pal
        out = c[i, np.clip(np.rint(v), 0, 6).astype(int)].copy()
        if dots:
            g = 1.15; cx, cy = np.floor(sx / g).astype(int), np.floor(ty / g).astype(int); q = _h(cx, cy, cx * 0 + seed, 71); ox, oy = (.3 + .4 * _h(cx, cy, cx * 0 + seed, 72)) * g, (.3 + .4 * _h(cx, cy, cx * 0 + seed, 73)) * g
            a, b = np.floor((np.mod(sx, g) - ox) * 16 + .5), np.floor((np.mod(ty, g) - oy) * 16 + .5); r = np.hypot(a, b); big = q > .72
            st = ((np.abs(a) + np.abs(b) <= np.where(big, 3, 1)) | (big & (((a == 0) & (np.abs(b) <= 5)) | ((b == 0) & (np.abs(a) <= 5))))) & (q > .25)
            if dots == 'moons': st = np.where((q > .6) & (q < .72), (r < 4.6) & (np.hypot(a - 2.2, b + 1) > 3.6), st)
            out[st] = GOLD[np.clip(np.rint(4.6 - .35 * r), 2, 6).astype(int)][st]
        return out
    return f


def scallops(cols, stripe, seed=0, drop=.62, per=2, trim='gold', tassel=True):
    """Painter of the hanging edge below an eave: rounded tongues with a braid."""
    pal = np.stack([CLOTH[k] for k in cols]); g = CLOTH[trim]
    def f(S_, T, P):
        w = stripe / per; u = np.mod(S_, w) / w * 2 - 1; e = drop * (.52 + .48 * np.sqrt(np.clip(1 - u * u, 0, 1))); k = np.floor(S_ / w).astype(int); i = k % len(cols)
        v = 3.2 + 1.4 * (noise(S_ * 3, T, seed, 1., 9) - .5) + .12 * (np.floor(S_ * 16 + T * 16) % 2) - .9 * (T < .07); out = pal[i, np.clip(np.rint(v), 0, 6).astype(int)].copy()
        rim = (e - T) * 16; out[rim < 1.6] = g[np.clip(np.rint(3.6 + 1.2 * np.sin(S_ * 30)), 0, 6).astype(int)][rim < 1.6]; dead = rim < 0
        if tassel: t = (np.abs(u) * w * 16 / 2 < 1.) & (T < e + .13); out[t & dead] = g[4]; dead &= ~t
        out[dead] = 0; return out
    return f


# ------------------------------------------------------------------ tents
class Tent:
    """A tent over the ridge (0, -a..a): round or square with one pole (a = 0), long with two.  Local frame: origin = ground block in the middle,
    the entrance looks south.  foot: outline as (x, z) corner points running anticlockwise seen from above, front side first (west to east)."""

    def __init__(self, name, foot, a=0., wall=3., top=8., sag=0., p=1.35, stripe=2., over=1.06):
        self.name, self.a, self.wall, self.top, self.sag, self.p, self.stripe, self.over = name, a, wall, top, sag, p, stripe, over
        self.foot = [np.array(q, float) for q in foot]; self.b = Big(name); self.pts, self.s = [], []; s = 0.
        for q, r in zip(self.foot, self.foot[1:] + self.foot[:1]):
            L = np.linalg.norm(r - q); n = max(1, round(L / stripe))
            for i in range(n): self.pts.append(q + (r - q) * i / n); self.s.append(s + L * i / n)
            s += L
        self.len = s; self.norm = []                                             # sides as (normal, distance) seen from the nearest ridge end
        for q, r in zip(self.foot, self.foot[1:] + self.foot[:1]):
            e = r - q; self.norm.append((np.array([-e[1], e[0]]) / np.linalg.norm(e), q))

    def ridge(self, z): return np.clip(z, -self.a, self.a)

    def t(self, x, z):
        """0 on the ridge, 1 on the outline."""
        R = self.ridge(z); t = np.zeros(np.shape(x))
        for n, q in self.norm:
            d = n[0] * q[0] + n[1] * (q[1] - R); t = np.maximum(t, (n[0] * x + n[1] * (z - R)) / np.maximum(d, 1e-6) * (d > .01))
        return t

    def h(self, t, z):
        u = np.clip((z + self.a) / (2 * self.a), 0, 1) if self.a else np.zeros(np.shape(z)); H = self.top - 4 * self.sag * u * (1 - u)
        f = np.where(t <= 1, np.clip(1 - np.minimum(t, 1), 0, 1) ** self.p, (1 - t) * .55); return 1 + self.wall + (H - self.wall) * f

    def at(self, i, t):
        E = self.pts[i % len(self.pts)]; R = np.array([0, float(self.ridge(E[1]))]); q = R + (E - R) * t; return np.array([q[0], float(self.h(np.array(t), np.array(R[1]))), q[1]])

    # -- blocks
    def shell(self, c, cols, floor=None, lining=None, seed=0, patch=.1):
        """The wool body.  cols: wool colours of the stripes; lining: one block for every inner side that is not on the outline."""
        m = int(max(np.abs(np.array(self.foot)).max(0))) + 2; r = np.arange(-m, m + 1); X, Z = np.meshgrid(r, r, indexing='ij'); T = np.zeros(X.shape); H = np.full(X.shape, 1e9)
        for dx in (-.5, .5):
            for dz in (-.5, .5): t = self.t(X + dx, Z + dz); T = np.maximum(T, t); H = np.minimum(H, self.h(np.minimum(t, 1.), self.ridge(Z + dz)))
        in_ = T <= 1.004; top = np.where(in_, np.floor(H - .03), 0).astype(int); self.low = {}; self.inside = {(int(x), int(z)) for x, z in zip(X[in_], Z[in_])}; self.wallc = set()
        wool = [k if k.endswith(('wool', 'terracotta', 'concrete')) else k + '_wool' for k in cols]; arc = np.array(self.pts + self.pts[:1]); ss = np.array(self.s + [self.len])
        for x, z in self.inside:
            i, j = x + m, z + m; nb = [top[i + 1, j], top[i - 1, j], top[i, j + 1], top[i, j - 1]]; edge = min(nb) == 0; tt = top[i, j]; lo = 1 if edge else min(tt - 1, min(nb))
            R = float(self.ridge(z)); q = np.array([x, z - R], float); k = float(self.t(np.array(float(x)), np.array(float(z)))) or 1e-6; e = q / k + (0, R)     # where the cloth of this place reaches the outline
            d = arc[1:] - arc[:-1]; u = np.clip(((e - arc[:-1]) * d).sum(1) / (d * d).sum(1), 0, 1); w = np.linalg.norm(arc[:-1] + d * u[:, None] - e, axis=1); g = int(np.argmin(w)); s = ss[g] + u[g] * (ss[g + 1] - ss[g])
            w = wool[int(s / self.stripe) % len(wool)]
            for y in range(lo, tt):
                c.set(x, y, z, w if rnd(self.name, x, y // 2, z) > patch or not edge else pick(wool, self.name, x, z)) if not (lining and not edge) else c.set(x, y, z, lining)
            self.low[(x, z)] = lo
            if edge: self.wallc.add((x, z))
            if floor and not edge: c.set(x, 0, z, floor(x, z))
        self.roof = {(x, z): int(top[x + m, z + m]) - 1 for x, z in self.inside}; return self

    def opening(self, c, x0, x1, h, side='s'):
        """Cut a doorway into the wall: x0..x1 along the front (or z along east/west), h high."""
        for x, z in self.wallc:
            if (side == 's' and z > 0 and x0 <= x <= x1) or (side == 'n' and z < 0 and x0 <= x <= x1) or (side == 'e' and x > 0 and x0 <= z <= x1) or (side == 'w' and x < 0 and x0 <= z <= x1):
                for y in range(1, h + 1): c.set(x, y, z, 'air')

    # -- cloth
    def roofs(self, cols, extra=(), rings=(0, .3, .62, 1), seed=0, patches=.14, dots=None, wear=.35, skip=None):
        n = len(self.pts); R = list(rings[:-1]) + [self.over]; pt = cloth(cols, self.stripe, seed, patches, extra, wear, dots=dots); L = [0.]
        for a, b in zip(R, R[1:]): L.append(L[-1] + float(np.linalg.norm(self.at(0, b) - self.at(0, a))))
        for i in range(n):
            s0, s1 = self.s[i], self.s[i + 1] if i + 1 < n else self.len; mid = (s0 + s1) / 2; st = self.stripe
            for k, (a, b) in enumerate(zip(R, R[1:])):
                if skip and skip(i, k): continue
                ct = lambda s, t, P: pt((np.floor(mid / st) + (s - .5) * .98 + .5) * st, L[k] + t * (L[k + 1] - L[k]), P)
                self.b.quad(self.at(i, a), self.at(i + 1, a), self.at(i + 1, b), self.at(i, b), ct)
        return self

    def lining(self, c, cols, dots=None, seed=0, frieze=('mustard', 'crimson'), trim='gold', stripe=None, patches=0., view=.9, block=None, rings=(.0, .18, .38, .6, .8, 1.), open_=lambda x, z: False):
        """Inner cloth hung just under the wool, with a scalloped border where it meets the walls: the ceiling one sees from inside.  Call when all blocks of the shell stand."""
        b = Big(self.name + '_lining'); n = len(self.pts); cell = {q: y for q, y in self.low.items() if q not in self.wallc}
        def reach(E):                                                            # how far out a point can go before it meets the wall
            R = np.array([0, float(self.ridge(E[1]))]); t = 1.
            while t > .3 and any((round(float((R + (E - R) * t)[0]) + dx), round(float((R + (E - R) * t)[1]) + dz)) not in cell for dx in (-.03, .03) for dz in (-.03, .03)): t -= .01
            return t
        lim = [reach(E) for E in self.pts]
        def under(t):                                                            # lowest wool over the whole ring t (0 pole, 1 wall)
            v = 99.
            for i in range(n):
                for u in (0, .12, .25, .37, .5, .63, .75, .88):
                    E = self.pts[i] * (1 - u) + self.pts[(i + 1) % n] * u; q = (lim[i] * (1 - u) + lim[(i + 1) % n] * u) * t; R = np.array([0, float(self.ridge(E[1]))]); x, z = R + (E - R) * q; v = min(v, cell.get((round(float(x)), round(float(z))), 9e9))
            return v - .06
        Y = [0.] * len(rings); Y[-1] = under(rings[-1])
        for k in range(len(rings) - 2, -1, -1): Y[k] = min((under(rings[k] + (rings[k + 1] - rings[k]) * u) - u * Y[k + 1]) / (1 - u) for u in np.arange(0, .92, .07))
        N = []
        for E, m in zip(self.pts, lim): R = np.array([0, float(self.ridge(E[1]))]); N.append([np.array([R[0] + (E[0] - R[0]) * t * m, y, R[1] + (E[1] - R[1]) * t * m]) for t, y in zip(rings, Y)])
        st = stripe or self.stripe; pt = cloth(cols, st, seed, patches, (), .3, 1.3, dots=dots); f2 = scallops(frieze, st, seed, .42, 2, trim); L = [0.]
        for a, e in zip(rings, rings[1:]): L.append(L[-1] + float(np.linalg.norm(N[0][0] - N[0][-1])) * (e - a) / (rings[-1] - rings[0]))
        for i in range(n):
            j = (i + 1) % n; s0 = self.s[i]; w = (self.s[i + 1] if i + 1 < n else self.len) - s0
            for k in range(len(rings) - 1):
                b.quad(N[j][k], N[i][k], N[i][k + 1], N[j][k + 1], lambda s, t, P: pt((np.floor((s0 + w / 2) / st) + (.5 - s) * .98 + .5) * st, L[k] + t * (L[k + 1] - L[k]), P), both=False)
            a, e = N[j][-1], N[i][-1]
            if not open_((a[0] + e[0]) / 2, (a[2] + e[2]) / 2): b.quad(a, e, e - [0, .55, 0], a - [0, .55, 0], lambda s, t, P: f2((1 - s) * w + s0, t * .55, P), grow=0)
        self.edge = float(Y[-1]); self._hang(c, b, max(2.5, float(N[0][0][1]) - 1.3), view, block); return self

    def _hang(self, c, b, y, view, block):
        for e in b.el: e['c'] = e['c'] - np.array([0, y, 0])
        k = b.done(); c.prop(.5, y, .5, b.name, k, 0, extra='{view_range:%.2ff%s}' % (view, '' if block is None else ',brightness:{sky:0,block:%d}' % block))

    def paper(self, c, wall, dado_, rail='gold', h=.85, extra=(), view=.8, seed=4, torn=0., only=lambda x, z: True, tag='', at=None):
        """Painted canvas on the inner side of the walls: stencil above (arguments of paper()), boards or a plain band below, a rail between.  Needs lining() first; doorways stay free.
        extra: more straight walls as (x0, z0, x1, z1), left to right for somebody who looks at them."""
        b = Big(self.name + '_paper' + tag); f = paper(*wall); segs = list(extra); H = self.edge - 1 + .04
        for (dx, dz) in ((0, -1), (0, 1), (1, 0), (-1, 0)):                      # the inner side of the wall cell looks this way
            line = {}
            for x, z in self.wallc:
                if only(x, z) and (x + dx, z + dz) in self.inside and (x + dx, z + dz) not in self.wallc and not c.is_air(x, 2, z): line.setdefault(z if dz else x, []).append(x if dz else z)
            for k, l in line.items():
                l = sorted(l); run = [[l[0], l[0]]]
                for q in l[1:]:
                    if q == run[-1][1] + 1: run[-1][1] = q
                    else: run.append([q, q])
                for q0, q1 in run:
                    if dz == 1: segs.append((q0, k + 1.012, q1 + 1, k + 1.012))
                    elif dz == -1: segs.append((q1 + 1, k - .012, q0, k - .012))
                    elif dx == 1: segs.append((k + 1.012, q1 + 1, k + 1.012, q0))
                    else: segs.append((k - .012, q0, k - .012, q1 + 1))
        for x0, z0, x1, z1 in segs:
            L = math.hypot(x1 - x0, z1 - z0); o = x0 * .83 + z0 * 1.31 + 40
            def paint(s, t, P):
                u, v = o + s * L, t * H; im = f(u, v); low = v > H - h; vv = v - (H - h); lo = tone(dado_, 3.0 + .8 * (noise(u * 5, vv * 2, seed, 1., 4) - .5) - 1.3 * (np.mod(u, .5) < .045) - 1.2 * np.clip((vv - h + .22) / .22, 0, 1)); im[low] = lo[low]
                r = (vv > -.02) & (vv < .1); im[r] = tone(rail, 3.6 + 1.6 * np.sin(u * 25))[r]; im[(vv >= .1) & (vv < .14)] = CLOTH[dado_][1]
                if torn: im[noise(u * 1.4, v * 1.4, 7., 1., 6) > 1 - torn] = 0; im[(noise(u * .9, v * .5, 9., 1., 8) > .66) & (im[..., 3] > 0)] = (im[(noise(u * .9, v * .5, 9., 1., 8) > .66) & (im[..., 3] > 0)] * [.72, .74, .68, 1]).astype(np.uint8)
                return im
            b.quad((x0, 1 + H, z0), (x1, 1 + H, z1), (x1, 1, z1), (x0, 1, z0), paint, px=24, grow=0, both=False)
        place(c, b, *(at or (.5, 2.6, min(2., self.foot[0][1] - 2.4))), view); return self

    def valance(self, cols, drop=.62, trim='gold', per=2, seed=0, tassel=True, gap=None):
        n = len(self.pts); f = scallops(cols, self.stripe, seed, drop, per, trim, tassel)
        for i in range(n):
            a, b = self.at(i, self.over), self.at(i + 1, self.over); s0 = self.s[i]; L = np.linalg.norm(b - a); q = max(1, round(L / self.stripe))
            if gap and gap(i): continue
            dn = np.array([0, drop + .15, 0]); m = (a + b) / 2; o = np.array([m[0], 0, m[2] - float(self.ridge(m[2]))]); o /= np.linalg.norm(o) + 1e-9
            self.b.quad(a + o * .01, b + o * .01, b - dn + o * .05, a - dn + o * .05, lambda s, t, P: f((np.floor(s0 / self.stripe + .01) + s * q) * self.stripe, t * (drop + .15), P), grow=0)
        return self

    def walls(self, cols, extra=(), seed=0, patches=.12, wear=.45, out=1.006, door=None, hem='gold', band=None):
        """Painted cloth over the wall blocks. door(P) -> True where it is cut away."""
        n = len(self.pts); H = self.wall + .1; f = cloth(cols, self.stripe, seed, patches, extra, wear, hem=(band, .1, hem) if band else None, height=H, foot=.55)
        for i in range(n):
            a, b = self.at(i, out), self.at(i + 1, out); a[1] = b[1] = 1 + H; mid = self.s[i] + np.linalg.norm(b - a) / 2
            def paint(s, t, P):
                im = f((np.floor(mid / self.stripe) + (s - .5) * .98 + .5) * self.stripe, t * H, P)
                if door is not None: im[door(P)] = 0
                return im
            self.b.quad(a, b, b - [0, H, 0], a - [0, H, 0], paint, both=False)
        return self

    def ropes(self, every=2, reach=2.3, skip=None, off=0):
        for i in range(off, len(self.pts), every):
            a = self.at(i, self.over - .02); E = self.pts[i]; o = np.array([E[0], 0, E[1] - float(self.ridge(E[1]))]); o /= np.linalg.norm(o); r = reach * (.9 + .25 * rnd(self.name, i)); q = a + o * r; q[1] = 1.12
            if skip and skip(E): continue
            self.b.bar(a, q, .045, TWIST); self.b.bar(q + o * .12 - [0, .3, 0], q - o * .04 + [0, .2, 0], .08, 'oak')
        return self

    def mast(self, z=0., up=1.6, flag=('red', 'gold'), size=1.5, yaw=60, ball=True, t=.16):
        y = float(self.h(np.array(0.), np.array(z))); self.b.bar((0, y - .5, z), (0, y + up, z), t, 'oak')
        n = 8                                                                     # collar of gathered cloth
        for i in range(4): a = i * TAU / 8 + .2; self.b.bar((-math.sin(a) * .26, y + .02, z - math.cos(a) * .26), (math.sin(a) * .26, y + .02, z + math.cos(a) * .26), (.2, .14), 'gold')
        if ball: self.b.bar((0, y + up, z), (0, y + up + .22, z), .24, 'gold')
        if flag: self.b.flag(.08, y + up - .08, z, size, flag, yaw)
        return self


def box_foot(hw, hl, cut=0.):
    """Rectangle with cut corners."""
    c = cut; P = [(-hw + c, hl), (hw - c, hl), (hw, hl - c), (hw, -hl + c), (hw - c, -hl), (-hw + c, -hl), (-hw, -hl + c), (-hw, hl - c)]
    return P if c else [(-hw, hl), (hw, hl), (hw, -hl), (-hw, -hl)]


def round_foot(r, n):
    """Regular polygon with one side to the south; r = distance of the sides."""
    q = r / math.cos(math.pi / n); return [(math.sin((k - .5) * TAU / n) * q, math.cos((k - .5) * TAU / n) * q) for k in range(n)]


# ------------------------------------------------------------------ painted boards and canvases
def pic(img):
    """Painter that lays a picture over a piece."""
    img = np.asarray(img, np.uint8); h, w = img.shape[:2]
    return lambda s, t, P: img[np.clip((t * h).astype(int), 0, h - 1), np.clip((s * w).astype(int), 0, w - 1)]


def boards(w, h, ramp, seed=0, plank=6, along='x', lift=0.):
    """Old painted boards as a picture, w x h dots."""
    y, x = np.mgrid[0:h, 0:w]; a, b = (x, y) if along == 'x' else (y, x); k = b // plank
    v = 3.2 + lift + 1.1 * (noise(a / 9., b / 2.2 + k * 7, seed, 1., 21) - .5) * 2 - 1.1 * (b % plank == 0) + .4 * (b % plank == 1) + .5 * (_h(k, k * 0, k * 0 + seed, 22) - .5)
    v = np.where(noise(a / 7., b / 1.6, seed + 9, 1., 23) > .86, v - 1.2, v); return pb.tone(CLOTH[ramp], v)


def ruled(i, y, text, col, line, m=5):
    """A short word in the smallest letters with a line to either side of it."""
    a, e = pb.latin(i, None, y, text, col, 'mini', 1); w = i.shape[1]
    if a - m > 6: i[y - 3, m:a - 3] = i[y - 3, e + 3:w - m] = pb.rgba(line)


def rosette(i, x, y, r, n, a='c93c33', b='fdcf47', c='fff6c0'):
    for k in range(n): q = TAU * k / n; pb.disc(i, x + math.cos(q) * r * .62, y + math.sin(q) * r * .62, r * .42, r * .42, a)
    pb.disc(i, x, y, r * .42, r * .42, b); pb.disc(i, x - .3, y - .3, max(1., r * .18), max(1., r * .18), c); return i


def leafy(i, x, y, s, m=1, col='53904f', hi='9ac355'):
    """Scroll with leaves, s dots long, to one side."""
    for k in range(int(s * 2)):
        t = k / (s * 2); X = x + m * t * s; Y = y - math.sin(t * 4.2) * s * .28; pb.disc(i, X, Y, 1., 1., col)
        if k % 7 == 3: pb.disc(i, X, Y - 2.2, 2.2, 1.3, hi if k % 2 else col); pb.disc(i, X + m, Y + 2.2, 2.0, 1.2, col)
    return i


def moon(i, x, y, r, col='fdcf47', bg=None):
    o = i.copy(); pb.disc(i, x, y, r, r, col); m = np.zeros(i.shape[:2] + (4,), np.uint8); pb.disc(m, x + r * .45, y - r * .15, r * .85, r * .85, 'ffffff'); i[m[..., 3] > 0] = o[m[..., 3] > 0]; return i


def star(i, x, y, r, col='fdcf47', n=5, q=.42):
    pb.poly(i, [(x + math.sin(k * math.pi / n) * (r if k % 2 == 0 else r * q), y - math.cos(k * math.pi / n) * (r if k % 2 == 0 else r * q)) for k in range(2 * n)], col); return i


def sun(i, x, y, r, col='fdcf47', dark='c27a17'):
    star(i, x, y, r * 1.7, dark, 12, .55); star(i, x, y, r * 1.5, col, 12, .6); pb.disc(i, x, y, r, r, 'ffe98a'); pb.disc(i, x, y, r * .86, r * .86, col)
    for s in (-1, 1): pb.disc(i, x + s * r * .36, y - r * .15, max(1, r * .12), max(1, r * .12), '5c2c0d')
    pb.line(i, x - r * .35, y + r * .4, x + r * .35, y + r * .4, 'a02429'); pb.line(i, x, y - r * .05, x, y + r * .15, dark); return i


def frame_(i, col='gold', w=2):
    h, W = i.shape[:2]; g = CLOTH[col]
    for k in range(w): i[k, k:W - k] = g[5 - k]; i[h - 1 - k, k:W - k] = g[2]; i[k:h - k, k] = g[4]; i[k:h - k, W - 1 - k] = g[3]
    return i


def panelling(L, H, body, trim, seed, holes=(), motifs=None, px=16):
    """Painted side of a wagon as a picture: frieze, framed panels with pictures, skirting.  holes: windows (m0, m1, y0, y1) from the left and from the bottom."""
    w, h = int(round(L * px)), int(round(H * px)); i = boards(w, h, body, seed, 5); g = CLOTH['gold']; t = CLOTH[trim]
    i[:7] = t[3]; i[0:1] = g[4]; i[7:9] = g[4]; i[9] = CLOTH[body][1]
    for x in range(0, w, 8): pb.disc(i, x + 4, 3.8, 2.6, 2.6, ''.join('%02x' % v for v in g[4][:3])); pb.disc(i, x + 4, 3.8, 1.1, 1.1, ''.join('%02x' % v for v in t[1][:3]))
    i[h - 8:] = t[2]; i[h - 9] = g[3]
    for x in range(0, w, 6): pb.poly(i, [(x, h - 1), (x + 3, h - 7), (x + 6, h - 1)], ''.join('%02x' % v for v in t[4][:3]))
    n = max(2, round(L / 1.55)); mot = motifs or ['rose', 'sun', 'bird', 'moon', 'rose', 'horse', 'star', 'hand']
    for k in range(n):
        x0, x1 = int(k * w / n) + 2, int((k + 1) * w / n) - 2; y0, y1 = 12, h - 12
        for q, c in ((0, g[4]), (1, t[1])): i[y0 + q, x0 + q:x1 - q] = c; i[y1 - q, x0 + q:x1 - q] = c; i[y0 + q:y1 - q, x0 + q] = c; i[y0 + q:y1 - q, x1 - q - 1] = c
        X, Y = (x0 + x1) / 2, (y0 + y1) / 2; hole = [o for o in holes if o[0] * px < X + 6 and o[1] * px > X - 6]
        if hole: continue
        m = mot[(k + seed) % len(mot)]; r = min(x1 - x0, y1 - y0) * .5
        if m == 'rose':
            leafy(i, X, Y + 8, r * .8, 1); leafy(i, X, Y + 8, r * .8, -1); rosette(i, X, Y, r * .42, 7); rosette(i, X - r * .62, Y - r * .35, r * .2, 5, 'eeabb2', 'fdcf47'); rosette(i, X + r * .62, Y - r * .35, r * .2, 5, 'eeabb2', 'fdcf47')
        elif m == 'sun': sun(i, X, Y, r * .45)
        elif m == 'moon': moon(i, X, Y, r * .55); star(i, X + r * .42, Y - r * .3, r * .2); star(i, X + r * .5, Y + r * .4, r * .13)
        elif m == 'star': star(i, X, Y, r * .75, 'fdcf47', 8, .45); star(i, X, Y, r * .4, 'c93c33', 8, .45); pb.disc(i, X, Y, 1.6, 1.6, 'fff6c0')
        elif m == 'bird': pb.paste(i, pb.sprite(BIRD, dict(r='c93c33', R='7f1624', y='fdcb45', b='3f6a9c', k='14101c', w='fafaf9', g='53904f')), int(X - 8), int(Y - 7)); leafy(i, X - r * .8, Y + 9, r * 1.6, 1)
        elif m == 'horse': pb.paste(i, pb.sprite(HORSE, dict(w='f0e6d0', W='c9b896', k='2a1c14', r='c93c33', y='fdcf47')), int(X - 9), int(Y - 8))
        elif m == 'hand': pb.paste(i, pb.sprite(HAND, dict(s='ecc4a2', S='c68b68', r='a82429', y='fdcf47', b='3060a1')), int(X - 5), int(Y - 8))
    for a, b, y0, y1 in holes: i[max(0, h - int(y1 * px)):h - int(y0 * px), int(a * px):int(b * px)] = 0
    wear = noise(np.arange(w)[None] / 5., np.arange(h)[:, None] / 3., seed, 1., 31) > .93; i[wear & (i[..., 3] > 0)] = RAMP['oak'][3]; return i


BIRD = ['.......rrr......', '......rrwkr.....', '......rrrryy....', '.....rrRRr......', '....rrRRRr......', '...yyrRRRr......', '..bbyyRRr.......', '.bbbbyyr........', 'bbb.bbyr........', 'bb...rr.........', 'b...rrr.........', '...rrr..........', '...rr...........', '..rr............', '..r.............']
HORSE = ['.............kw...', '............kwww..', '............kwwkw.', '...........kkwwwww', 'k.........kkwwwWw.', 'kk.wwwwwwwkwwww...', 'kkwwwwrryyrwwww...', '.kwwwwrryyrwwwW...', '.kwwwwrryyrwwW....', '.kwwwwwwwwwwwW....', '..wwWWWWWWWwww....', '..wwW.....Wwww....', '..ww.......w.ww...', '.ww........w..ww..', '.w.........w...w..', '.kk........kk..kk.']
HAND = ['....s.......', '..s.s.s.....', '..s.s.s.....', '..s.s.s.s...', '..sSsSs.s...', '..sSsSsSs...', 's.sSsSsSs...', 'ss.sssssS...', '.sssrrrsS...', '..srykyrS...', '..ssrrrsS...', '...ssssS....', '...sssS.....', '..yyyyyy....', '..bbbbbb....']


def wheel(b, x, y, z, r, ramp='crimson', n=14, sp=8, t=.13):
    """Spoked wheel in the plane x = const, hub at (x, y, z)."""
    for k in range(n):
        a0, a1 = TAU * k / n, TAU * (k + 1) / n; q = r - t / 2; p = [(x, y + math.cos(a) * q, z + math.sin(a) * q) for a in (a0, a1)]; e = np.array(p[1]) - p[0]; e = e / np.linalg.norm(e) * .02
        b.bar(np.array(p[0]) - e, np.array(p[1]) + e, (t, t), ramp, up=(1, 0, 0)); b.bar(np.array(p[0]) + [0, math.cos(a0) * t * .55, math.sin(a0) * t * .55], np.array(p[1]) + [0, math.cos(a1) * t * .55, math.sin(a1) * t * .55], (.1, .035), 'iron', up=(1, 0, 0))
    for k in range(sp // 2): a = TAU * k / sp + .2; d = np.array([0, math.cos(a) * (r - t), math.sin(a) * (r - t)]); b.bar(np.array([x, y, z]) - d, np.array([x, y, z]) + d, (.075, .075), 'mustard', up=(1, 0, 0))
    b.bar((x - .14, y, z), (x + .14, y, z), .24, 'mustard'); b.bar((x - .17, y, z), (x + .17, y, z), .1, 'iron')


class Wagon:
    """Living wagon.  Local frame: long side along z, door in the south end, body on wheels.  Free cells: x x0..x1, z z0..z1, y 2..4 (floor surface at y = 2)."""

    def __init__(self, c, name, n=7, iw=3, body='crimson', trim='teal', canvas=('green',), planks='spruce', wall='red_terracotta', seed=0, windows=((-1, 'w'), (-1, 'e')), door='spruce', motifs=None, chimney=None, steps=True, porch=1, shafts=True, broken=False):
        self.c, self.iw = c, iw; x0, x1 = self.x0, self.x1 = -(iw // 2), -(iw // 2) + iw - 1; z0, z1 = self.z0, self.z1 = -(n // 2), -(n // 2) + n - 1; X = self.cx = (x0 + x1 + 1) / 2; Z = self.cz = (z0 + z1 + 1) / 2
        hw, hl = iw / 2 + 1, n / 2 + 1; self.hw, self.hl = hw, hl
        c.fill(x0 - 1, 1, z0 - 1, x1 + 1, 1, z1 + 1 + porch, f'{planks}_slab[type=top]'); c.fill(x0, 1, z0, x1, 1, z1, f'{planks}_slab[type=top]')
        c.walls(x0 - 1, 2, z0 - 1, x1 + 1, 4, z1 + 1, wall); c.fill(x0 - 1, 5, z0 - 1, x1 + 1, 5, z1 + 1, wall); c.clear(x0, 2, z0, x1, 4, z1); c.fill(x0, 5, z0, x1, 5, z1, f'{planks}_slab[type=top]')
        dx = [0] if iw % 2 else [-1, 0]
        for k, x in enumerate(dx): c.door(x, 2, z1 + 1, 'north', door, 'left' if k == 0 else 'right', open=False)
        self.doors = [(x, z1 + 1) for x in dx]; b = self.b = Big('wagon_' + name); holes = {'w': [], 'e': []}
        self.windows = windows
        for z, sd, *_ in windows:
            x = x0 - 1 if sd == 'w' else x1 + 1; c.set(x, 3, z, 'air'); c.set(x, 4, z, 'air'); u = (z - (z0 - 1)) if sd == 'w' else ((z1 + 1) - z); holes[sd].append((u, u + 1, 1, 3))
        L, H = 2 * hl, 3.
        for sd, sg in (('w', -1), ('e', 1)):
            im = panelling(L, H, body, trim, seed + (sg > 0), [(a, b_, y0, y1) for a, b_, y0, y1 in holes[sd]], motifs); f = sg * (hw + .03)
            a, e = (-hl, hl) if sg < 0 else (hl, -hl); o = .04 * (1 if a < e else -1); b.quad((f, 5, a - o), (f, 5, e + o), (f, 2, e + o), (f, 2, a - o), pic(im), both=False, grow=0)
            for u0, u1, y0, y1 in holes[sd]:                                     # shutters folded back, sill, hood
                for o in (u0 - .5, u1 + .5):
                    zz = a + (o if sg < 0 else -o); im2 = boards(8, 32, trim, seed + 5, 4, 'y'); frame_(im2, 'gold', 1); im2[15:17] = CLOTH['gold'][3]; q = f + sg * .05
                    b.quad((q, 2 + y1, zz - .24 * -sg), (q, 2 + y1, zz + .24 * -sg), (q, 2 + y0, zz + .24 * -sg), (q, 2 + y0, zz - .24 * -sg), pic(im2), grow=0)
                zz = a + ((u0 + u1) / 2 if sg < 0 else -(u0 + u1) / 2); b.bar((f + sg * .12, 2 + y0 - .06, zz - .95), (f + sg * .12, 2 + y0 - .06, zz + .95), (.3, .1), 'gold')
        for sg in (-1, 1):                                                       # the two ends
            f = sg * (hl + .03); a, e = (-hw, hw) if sg > 0 else (hw, -hw); im = panelling(2 * hw, H, body, trim, seed + 3, [], ['moon', 'star', 'sun'] if sg < 0 else ['rose'])
            if sg > 0: im[-32:, int((hw - len(dx) / 2) * 16):int((hw + len(dx) / 2) * 16)] = 0
            b.quad((a, 5, f), (e, 5, f), (e, 2, f), (a, 2, f), pic(im), both=False, grow=0)
        # bow roof
        ov, m, R = .42, 9, 2.15; arc = lambda u: (math.sin(u * math.pi / 2) * (hw + ov), 5.02 + R * math.cos(u * math.pi / 2)); pt = cloth(canvas, 40, seed + 11, .13, ('mustard', 'crimson', 'linen'), .4, seam=False); z_a, z_b = -hl - .35, hl + porch + .15; s = 0.
        for k in range(m):
            (xa, ya), (xb, yb) = arc(-1 + 2 * k / m), arc(-1 + 2 * (k + 1) / m); d = math.hypot(xb - xa, yb - ya)
            # seen from outside: left edge towards smaller x when looking north
            b.quad((xa, ya, z_a), (xb, yb, z_a), (xb, yb, z_b), (xa, ya, z_b), lambda s_, t, P, s=s, d=d: pt(t * (z_b - z_a) + 50, s + s_ * d, P)); s += d
            for sg, f in ((1, hl + .05), (-1, -hl - .05)):                       # closed ends under the bow
                q0, q1 = (xa, xb) if sg > 0 else (xb, xa); h0, h1 = (ya, yb) if sg > 0 else (yb, ya)
                fan = lambda s_, t, P: pb.tone(CLOTH[trim], 3.2 + 1.3 * np.sin(np.degrees(np.arctan2(P[..., 0], P[..., 1] - 5)) / 7.) - .8 * (np.hypot(P[..., 0], P[..., 1] - 5) < .5)); b.quad((q0, h0 - .02, f), (q1, h1 - .02, f), (q1, 5, f), (q0, 5, f), fan, both=False)
            b.bar((xa, ya + .02, z_b), (xb, yb + .02, z_b), (.1, .16), 'gold')
        fz = scallops((trim, body), 1., seed, .34, 2, 'gold', False)
        for sg in (-1, 1): x = sg * (hw + ov); a, e = (z_a, z_b) if sg < 0 else (z_b, z_a); b.quad((x, 5.06, a), (x, 5.06, e), (x, 4.66, e), (x, 4.66, a), lambda s_, t, P: fz(s_ * (z_b - z_a), t * .4, P), grow=0)
        for sg in (-1, 1): b.bar((sg * (hw - .1), 2, hl + porch - .1), (sg * (hw - .1), 5.6, hl + porch - .1), .12, 'gold')
        # undercarriage
        for sg in (-1, 1): b.bar((sg * (hw - .5), 1.35, -hl), (sg * (hw - .5), 1.35, hl), .2, 'walnut')
        rz = [(-hl + 1.5, .94), (hl - 1.5, .8)]
        for zz, r in rz:
            b.bar((-hw - .1, r + .96, zz), (hw + .1, r + .96, zz), .14, 'iron')
            for sg in (-1, 1):
                if broken and zz > 0 and sg > 0: continue
                wheel(b, sg * (hw + .2), r + 1.02, zz, r, trim if trim != 'teal' else 'crimson')
        if shafts:
            for sg in (-1, 1): b.bar((sg * .75, 1.3, -hl), (sg * .6, 1.1, -hl - 2.6), .1, 'oak')
        if chimney:
            x, z = chimney; b.bar((x - X + .5, 5.6, z - Z + .5), (x - X + .5, 8.1, z - Z + .5), .22, 'iron'); b.bar((x - X + .5, 8.1, z - Z + .5), (x - X + .5, 8.25, z - Z + .5), .42, 'iron')
        if steps:
            for x in dx: c.set(x, 1, z1 + 2 + porch, f'{planks}_stairs[facing=north]')
        b.done(); show(c, X, 0, Z, 'wagon_' + name)


def sheet(name, img, w, px=32, rod=True, light=0, fray=True):
    """Painted canvas on a pole, w metres wide, its upper edge at the origin, looking south."""
    img = np.asarray(img, np.uint8).copy(); h = img.shape[0] / img.shape[1] * w; b = Big(name)
    if fray:
        n = img.shape[0]
        for x in range(img.shape[1]): k = int(3 * rnd(name, x // 3)); img[n - k:, x] = 0
    b.quad((-w / 2, 0, .02), (w / 2, 0, .02), (w / 2, -h, .06), (-w / 2, -h, .06), pic(img), light, px=px, grow=0)
    if rod: b.bar((-w / 2 - .15, .02, 0), (w / 2 + .15, .02, 0), .09, 'oak'); [b.bar((s * w / 2 + s * .15, .02, 0), (s * w / 2 + s * .22, .02, 0), .14, 'gold') for s in (-1, 1)]
    b.done(); return h


# ------------------------------------------------------------------ small things of the camp (props_b's model builder; design unit 1/16 m)
def glass(color, a): return pb.flat(color, a)


def ball_(m, x, y, z, r, mat, light=0, n=4):
    """Ball of stacked eight-sided slices."""
    for k in range(n):
        y0 = -r + 2 * r * k / n; y1 = y0 + 2 * r / n; q = max(abs(y0 + y1) / 2 / r, 0); m.cyl((x, z), r * math.sqrt(max(.08, 1 - q * q)), y + y0, y + y1, mat, light=light)


def things():
    """Writes the camp's own small models; returns {name: usual scale}."""
    M, B = pb.M, pb; W, OK, IR, ST, BR, CO, GO = pb.WALNUT, pb.OAK, pb.IRON, pb.STEEL, pb.BRASS, pb.COPPER, pb.GOLD; out = {}
    def end(m, s): m.done(s); out[m.name] = s
    m = M('gyp_kettledrum'); m.cyl((0, 0), 5.4, 3, 5, CO); m.cyl((0, 0), 8.2, 5, 8, CO); m.cyl((0, 0), 9.4, 8, 15, CO); m.cyl((0, 0), 9.9, 13.6, 15.6, BR); m.cyl((0, 0), 9.1, 15.4, 16, B.IVORY)
    for k in range(8): m.box((-.5, 9, 9.4), (.5, 14, 10.3), BR, ('y', 45 * k, (0, 0, 0)))
    for k in range(3): m.rod((math.sin(k * 2.1) * 5, 4, math.cos(k * 2.1) * 5), 'x' if k else 'z', 157.5 if k != 1 else 202.5, 5.5, 1, OK)
    m.box((-6, 16.05, -1), (4, 16.9, -.2), OK, ('y', 22.5, (0, 0, 0))).cyl((-7, -.6), 1.2, 16, 17.8, B.LINEN); end(m, 1.)
    m = M('gyp_pipe'); m.cyl((0, 0), .9, -10, 8, W, axis='x'); m.cyl((0, 0), 1.4, 7, 9, BR, axis='x'); m.cyl((0, 0), 2.2, 9, 11, W, axis='x'); m.cyl((0, 0), 3, 11, 12.4, BR, axis='x'); m.cyl((0, 0), .4, -12.5, -10, BR, axis='x')
    for k in range(5): m.box((-7 + k * 2.6, .7, -.4), (-6.2 + k * 2.6, 1, .4), B.flat('100a08'))
    end(m, .6)
    m = M('gyp_tambourine'); m.ring((0, 0, 0), 8, 1, 3, OK, axis='z'); m.cyl((0, 0), 7.4, -.3, .3, B.IVORY, axis='z')
    for k in range(4): m.box((-1.2, 6.6, -.8), (1.2, 8.4, .8), BR, ('z', 90 * k + 45, (0, 0, 0)))
    end(m, .5)
    m = M('gyp_crystal'); m.cyl((0, 0), 6, 0, 1.4, W); m.cyl((0, 0), 4, 1.4, 3, GO); m.cyl((0, 0), 2.6, 3, 4, W)
    ball_(m, 0, 10, 0, 7, glass('a9d4f0', 120), light=7); ball_(m, .6, 9.4, -.4, 3.4, glass('f3c9ff', 170), light=12, n=3); end(m, .42)
    m = M('gyp_dice'); f = lambda n: _die(n)
    for x, z, r, a, b in ((-3, -1, 22.5, 6, 2), (3, 2, -22.5, 1, 4), (.5, -6, 45, 3, 5)): m.box((x - 2, 0, z - 2), (x + 2, 4, z + 2), None, ('y', r, (x, 0, z)), paint={'up': f(a), 'south': f(b), 'north': f(5), 'west': f(3), 'east': f(4), 'down': f(1)})
    end(m, .35)
    m = M('gyp_egg'); G_ = B.Mat('gold', B._glaze, .4)
    for y0, y1, r in ((0, 1, 1.8), (1, 3.4, 2.9), (3.4, 5, 2.4), (5, 6.2, 1.4)): m.cyl((0, 0), r, y0, y1, G_, light=3)
    end(m, .35)
    m = M('gyp_eggs'); m.cyl((0, 0), 9, 0, 2, B.WICKER); m.ring((0, 3, 0), 10.4, 1.4, 4, B.WICKER)
    for x, z, y in ((-4, -3, 1.6), (3.6, -4, 1.4), (-.4, 3.8, 1.7), (5.4, 3, 1.3), (-6, 3.6, 1.2), (.2, -.8, 4)): m.cyl((x, z), 2.3, y, y + 2.4, G_, light=3); m.cyl((x, z), 1.5, y + 2.4, y + 3.8, G_, light=3)
    end(m, .5)
    # iron that flies towards the magnets
    m = M('gyp_nail'); m.box((-.6, -5, -.6), (.6, 5.6, .6), IR).box((-1.5, 5.4, -1.5), (1.5, 6.4, 1.5), IR).box((-.35, -6.6, -.35), (.35, -5, .35), ST); end(m, .3)
    m = M('gyp_nail_bent'); m.box((-.6, 0, -.6), (.6, 5.6, .6), B.RUST).box((-1.5, 5.4, -1.5), (1.5, 6.4, 1.5), B.RUST); m.rod((0, .3, 0), 'z', 135, 6, 1.1, B.RUST); end(m, .3)
    m = M('gyp_hinge'); m.box((-9, -2.4, 0), (-.6, 2.4, .8), IR).box((.6, -2.4, 0), (9, 2.4, .8), IR, ('y', -22.5, (0, 0, .4))); m.cyl((0, .5), 1, -3, 3, ST)
    for x in (-7, -3.4): m.box((x - .5, -.5, .7), (x + .5, .5, 1.2), ST)
    end(m, .4)
    m = M('gyp_tongs'); [m.rod((0, 0, s * .6), 'z', 22.5 * s, 14, (1.1, 1), IR) for s in (-1, 1)]; [m.rod((0, 0, s * .6), 'z', 180 + 22.5 * s, 7, (1.2, 1), IR) for s in (-1, 1)]; m.cyl((0, 0), 1.3, -1.4, 1.4, ST, axis='z'); end(m, .5)
    m = M('gyp_horseshoe')
    for k in range(6): m.box((-2.9, 5, -.6 + .02 * (k % 2)), (2.9, 7.2, .6 - .02 * (k % 2)), IR, ('z', -112.5 + 45 * k, (0, 0, 0)))
    end(m, .45)
    m = M('gyp_key'); m.ring((0, 8, 0), 3, 1, 1.2, BR, axis='z'); m.box((-.6, -7, -.6), (.6, 5.2, .6), BR).box((.4, -6.6, -.4), (3, -5.4, .4), BR).box((.4, -4.2, -.4), (2.3, -3.2, .4), BR); end(m, .35)
    m = M('gyp_pan'); m.cyl((0, 0), 7.4, 0, .8, IR); m.ring((0, 1.4, 0), 8, .9, 2.6, IR); m.box((7.4, 1.4, -.8), (19, 2.4, .8), IR); end(m, .6)
    m = M('gyp_pot'); m.cyl((0, 0), 6, 0, 1.4, IR); m.cyl((0, 0), 8, 1.4, 9, IR, cap=False); m.ring((0, 9.4, 0), 8.8, 1.8, 1.2, ST); m.cyl((0, 0), 7, 8, 8.2, B.flat('0a0a0e')); m.ring((0, 10, 0), 9, .7, .8, ST, axis='z', skip=(3, 4, 5)); end(m, .6)
    m = M('gyp_ladle'); m.cyl((0, 0), 2.8, 0, 2.6, ST); m.box((2, 2, -.4), (3, 17, .4), ST).box((2, 16.4, -.4), (5, 17.2, .4), ST); end(m, .5)
    m = M('gyp_sickle'); m.box((-.9, -9, -.9), (.9, 0, .9), OK)
    P = np.array([0., 0, 0])
    for k in range(6): P = m.rod(P, 'z', 45 - 22.5 * k * 1., 3.6, (1.7 - .15 * k, .4), ST)
    end(m, .55)
    m = M('gyp_specs')
    for s in (-1, 1): m.ring((s * 4, 0, 0), 3, .6, .6, IR, axis='z'); m.box((s * 7, .4, -9), (s * 7.4, .9, 0), IR); m.cyl((s * 4, 0), 2.5, -.1, .1, glass('cfe6f2', 90), axis='z')
    m.box((-1.4, .6, -.3), (1.4, 1.2, .3), IR); end(m, .32)
    # the machine against bad memories
    m = M('gyp_funnel'); m.cyl((0, 0), 6.6, 0, 3, CO); m.cyl((0, 0), 5.6, 3, 5.6, CO); m.cyl((0, 0), 4, 5.6, 8, CO); m.cyl((0, 0), 2, 8, 14, CO); m.ring((0, .6, 0), 7.4, 1, 1.4, BR)
    for k in range(8): m.box((-.5, 1, 6.4), (.5, 2, 7), BR, ('y', 45 * k, (0, 0, 0)))
    end(m, .9)
    for q, (nm, c1, c2) in enumerate((('a', 'f2a0c4', 'fff0f6'), ('b', '6f9ad9', 'd6ecff'), ('c', '8fcf6a', 'f0ffd0'), ('d', 'c49bf0', 'f6e8ff'), ('e', 'f0b54a', 'fff3c0'), ('f', '3b3f55', '8a8fae'))):
        m = M('gyp_memory_' + nm); m.cyl((0, 0), 5, 0, 1, W)
        for y, r, d in ((2, 2.2, 0), (4.5, 2.9, 1), (7.2, 2.1, -.8), (9.4, 1.3, .6)): m.cyl((d, -d), r, y, y + 2.2, glass(c1, 200), light=9)
        m.cyl((-.6, 1), 1.1, 5, 8, glass(c2, 230), light=13); m.cyl((0, 0), 4.6, 1, 12, glass('d8ecf4', 60)); m.cyl((0, 0), 3, 12, 13.4, OK); m.box((-2.6, 4.4, 4.7), (2.6, 7.2, 4.9), B.PAPER); end(m, .5)
    # the man who became a snake
    m = M('gyp_snakeman'); skin = B.Mat('olive', B._scales, .4, .3); bel = B.Mat('yellow', B._scales, .4, -.6)
    for k, (r, y, w) in enumerate(((19, 0, 5), (14.5, 4.2, 5), (10, 8.4, 5))): m.ring((0, y + 2.4, 0), r + w / 2, w, 4.8, skin, n=16 if k == 0 else 8)
    P = np.array([0., 10, -4])
    for a, L in ((22.5, 7), (0, 7), (-22.5, 5)): P = m.rod(P, 'x', a, L, 5.2, skin)
    f = m.n(); x, y, z = P; m.box((-5, y, z - 4.4), (5, y + 10, z + 4.6), skin, paint={'south': _snakeface()}); m.box((-7.6, y + 9.6, z - 7), (7.6, y + 10.6, z + 7), B.BLACK).box((-4.6, y + 10.6, z - 4.2), (4.6, y + 15.4, z + 4.2), B.BLACK).box((-4.8, y + 10.7, z - 4.4), (4.8, y + 12, z + 4.4), B.CRIMSON)
    m.box((-2.4, y - 1.4, z + 2.9), (2.4, y + .4, z + 3.5), B.CRIMSON).box((-.9, y - 7, z + 1.4), (.9, y - .8, z + 3.4), B.CRIMSON); m.rod((-18, 2.4, -6), 'x', -67.5, 13, (3, 3), skin); end(m, 1.15)
    # orrery
    m = M('gyp_orrery'); m.cyl((0, 0), 5, -1, 0, BR); m.box((-.5, -11, -.5), (.5, 0, .5), BR); ball_(m, 0, -11, 0, 3.6, B.Mat('gold', B._glaze, .3), light=11)
    for r, a, R_, mt in ((8, 22.5, 1.4, 'blue'), (12.5, 0, 1.9, 'red'), (17, -22.5, 1.6, 'green'), (21, 0, 2.6, 'orange')):
        i = m.n(); m.ring((0, -11, 0), r, .5, .5, BR, n=16 if r > 12 else 8); q = r * .383 + r * .3; ball_(m, r * .707, -11, r * .707 * (-1 if r > 12 and r < 20 else 1), R_, B.Mat(mt, B._glaze, .3), n=3)
    end(m, 1.1)
    m = M('gyp_mercury'); [ball_(m, x, r, z, r, B.Mat('silver', B._glaze, .3), n=2) for x, z, r in ((0, 0, 2.4), (5, 2, 1.4), (-4, 3, 1.1), (2, -5, .9))]; end(m, .3)
    m = M('gyp_barbell'); m.box((-20, 4.4, -.7), (20, 5.8, .7), ST)
    for s in (-1, 1): ball_(m, s * 17, 5.1, 0, 5.1, B.Mat('iron', B._glaze, .3))
    end(m, .75)
    m = M('gyp_ring'); m.ring((0, 0, 0), 5, 1.2, 1.2, CO, n=8, axis='z', skip=(4,)); end(m, .3)
    m = M('gyp_basket'); m.cyl((0, 0), 7.4, 0, 1, B.WICKER); m.ring((0, 5, 0), 9, 1.1, 9, B.WICKER); m.cyl((0, 0), 7.6, 1, 6.4, B.CRIMSON); end(m, .7)
    m = M('gyp_slippers')
    for s in (-1, 1): m.box((s * 3 - 1.7, 0, -5), (s * 3 + 1.7, .8, 4), B.LEATHER).box((s * 3 - 1.8, .8, -1), (s * 3 + 1.8, 2.4, 4.4), B.CRIMSON).box((s * 3 - .6, 1.6, 4), (s * 3 + .6, 3.6, 5.4), B.GOLDP)
    end(m, .5)
    es.picture('gyp_syrup', '隐'); es.picture('gyp_syrup_gone', '隐'); m = M('gyp_syrup'); m.cyl((0, 0), 3.6, 0, 7, glass('c98a2c', 190), light=4); m.cyl((0, 0), 2, 7, 9, glass('c98a2c', 150)); m.cyl((0, 0), 1.3, 9, 12, glass('d8ecf4', 120)); m.cyl((0, 0), 1.5, 12, 13.4, OK); m.box((-2.8, 2, 3.4), (2.8, 5.4, 3.8), B.PAPER, paint={'south': _label('INVI-', 'SIBLE')}); end(m, .45)
    m = M('gyp_syrup_gone'); m.cyl((0, 0), 3.6, 0, 7, glass('eef6fa', 34)); m.cyl((0, 0), 1.3, 7, 12, glass('eef6fa', 34)); m.box((-2.8, 2, 3.4), (2.8, 5.4, 3.8), B.PAPER, paint={'south': _label('INVI-', 'SIBLE')}); end(m, .45)
    m = M('gyp_machine')                                                         # sews buttons on and brings a fever down
    m.box((-14, 0, -7), (14, 2, 7), W).box((-12, 2, -5.6), (12, 15, 5.6), W).box((-12.6, 15, -6), (12.6, 16.6, 6), W); m.cyl((-6, 10), 3.6, 5.6, 6.6, BR, axis='z'); m.cyl((-6, 10), 2.9, 6.6, 6.8, B.IVORY, axis='z'); m.box((-6.3, 10, 6.8), (-5.7, 12.4, 7), B.flat('a82429'))
    m.cyl((6, 9), 4.4, 5.6, 7, IR, axis='z'); m.cyl((6, 9), 1.2, 7, 9, BR, axis='z'); [m.box((5.6, 5, 7), (6.4, 13, 7.6), BR, ('z', a, (6, 9, 7))) for a in (0, 45, 90, 135)]
    m.box((-10, 16.6, -1), (-9, 27, 1), IR).box((-10, 25.6, -1), (2, 27, 1), IR).box((.6, 20, -.6), (1.4, 26, .6), ST); m.box((-3, 16.6, -4), (6, 17, 4), B.RED); [m.cyl((x, z), .8, 17, 17.4, B.IVORY) for x, z in ((-1, 0), (2, 2), (4, -2))]
    m.cyl((10, -1), 1.1, 16.6, 27, glass('e8f4f8', 110)); m.cyl((10, -1), .5, 16.6, 22, B.flat('c93c33'), light=6); m.cyl((10, -1), 1.6, 15.6, 17.4, B.flat('c93c33'), light=6)
    m.ring((14, 9, 0), 5, .9, 1.4, BR, axis='x'); end(m, 1.)
    m = M('gyp_wings')                                                           # feathers, straps, no brakes
    for s in (-1, 1):
        for k in range(6): m.rod((s * (2 + k * 1.2), 10 - k * .4, 0), 'z', -s * (67.5 if k < 2 else 90 if k < 4 else 112.5), 17 - k * 1.6, (3.2, .5), B.Mat('white' if k % 2 else 'linen', B._feather, .4))
    m.box((-2.4, 2, -.8), (2.4, 12, .8), B.LEATHER).box((-3.6, 9, -1), (3.6, 10.6, 1), B.LEATHER); end(m, 1.05)
    for q in ('red', 'yellow', 'blue', 'green'): m = M('gyp_ball_' + q); ball_(m, 0, 5, 0, 5, B.Mat(q, B._glaze, .3), n=5); end(m, .5)
    fur, face = B.Mat('leather', B._fur, .4), B.Mat('skin', B._fur, .3)               # the one who knows what you think
    m = M('gyp_monkey'); m.box((-3.4, 0, -4), (3.4, 9, 3), fur).box((-2.6, 1, 3), (2.6, 8, 3.6), B.Mat('linen', B._fur, .3)).box((-3.7, 5.4, -4.3), (3.7, 9.3, 3.3), B.RED).box((-.5, 5.4, 3.3), (.5, 9.3, 3.8), B.GOLDP)
    m.box((-3.8, 9.3, -3.6), (3.8, 16, 3.4), fur).box((-3, 9.8, 3.4), (3, 13, 4.8), face).box((-3, 13, 3.4), (3, 15, 4), face)
    for s in (-1, 1): m.box((s * 3.8, 11.4, -1.4), (s * 6, 14.6, .2), face).box((s * 1.6 - .7, 13.2, 3.9), (s * 1.6 + .7, 14.5, 4.2), B.flat('fafaf9')).box((s * 1.4 - .4, 13.3, 4.1), (s * 1.4 + .4, 14.2, 4.35), B.flat('14101c')).box((s * 2.9 - 1.5, 0, 2.4), (s * 2.9 + 1.5, 2.2, 8), fur).box((s * 2.9 - 1.3, 0, 8), (s * 2.9 + 1.3, 1.6, 10), face)
    m.rod((-4.2, 8.4, .5), 'x', 67.5, 5.4, (1.9, 1.9), fur); m.rod((-4.2, 6.4, 5.4), 'z', 0, 6.6, (1.7, 1.7), fur); m.box((-4.4, 12.4, 4.6), (-2.4, 14.4, 6.4), face)          # one finger at the temple
    m.rod((4.2, 8.4, 0), 'x', 135, 7, (1.9, 1.9), fur); m.box((-1.2, 10.6, 4.8), (1.2, 11, 5), B.flat('5a2018'))
    P = np.array([0., 1.4, -4.]); [P := m.rod(P, 'x', a, L, 1.5, fur) for a, L in ((-90, 5), (-45, 4), (0, 4), (45, 3), (90, 2.4))]
    m.cyl((0, 0), 2.6, 16, 18.6, B.RED); m.cyl((0, 0), 2.8, 16, 16.6, GO); m.box((-.3, 18.6, -.3), (.3, 19.2, .3), GO); end(m, .95)
    for q, mt in (('clay', B.Mat('rust', B._plaster if hasattr(B, '_plaster') else B._glaze, .5, .6)), ('white', B.Mat('plaster', B._glaze, .4))):
        m = M('gyp_jar_' + q); [m.cyl((0, 0), r, y0, y1, mt) for r, y0, y1 in ((2.6, 0, 1.2), (3.8, 1.2, 3), (4.4, 3, 6), (3.6, 6, 7.6), (2.3, 7.6, 9)) ]; m.cyl((0, 0), 2.9, 9, 10, mt); m.cyl((0, 0), 2., 9.8, 10.05, B.flat('140c08')); end(m, .55)
        m = M('gyp_bowl_' + q); [m.cyl((0, 0), r, y0, y1, mt) for r, y0, y1 in ((2.2, 0, .8), (3.8, .8, 2.2), (4.8, 2.2, 3.6))]; m.cyl((0, 0), 4., 3.4, 3.65, B.flat('2a1a10')); end(m, .55)
    m = M('gyp_bell'); m.cyl((0, 0), 4.6, 0, 1.4, BR); m.cyl((0, 0), 3.8, 1.4, 5, BR); m.cyl((0, 0), 2.6, 5, 7.4, BR); m.ring((0, 8.6, 0), 1.6, .5, .6, IR, axis='z'); m.box((-.5, -1.4, -.5), (.5, 1, .5), IR); end(m, .5)
    m = M('gyp_mirror'); m.box((-7, 0, 0), (7, 20, 1.2), W).box((-5.6, 1.6, 1.2), (5.6, 18.4, 1.4), B.Mat('silver', B._plate, .9, .8)).box((-3, 20, 0), (3, 22, 1.2), GO); end(m, .8)
    m = M('gyp_hay'); H_ = B.STRAW
    for r, y0, y1 in ((22, 0, 5), (19, 5, 9), (14.5, 9, 13), (9, 13, 16.5)): m.cyl((0, 0), r, y0, y1, H_)
    for k in range(14): a = k * 2.4; m.rod((math.sin(a) * (20 - k * .6), 2 + k * .9, math.cos(a) * (20 - k * .6)), 'z' if k % 2 else 'x', (45, -45, 67.5, -67.5)[k % 4], 7, .5, H_)
    end(m, 1.)
    return out


def _die(n):
    i = pb.canvas(8, 8, 'f6ecd6', 255); i[0] = i[:, 0] = pb.rgba('fffaee'); i[7] = i[:, 7] = pb.rgba('bc9d79')
    for x, y in {1: ((3, 3),), 2: ((1, 1), (5, 5)), 3: ((1, 1), (3, 3), (5, 5)), 4: ((1, 1), (5, 1), (1, 5), (5, 5)), 5: ((1, 1), (5, 1), (3, 3), (1, 5), (5, 5)), 6: ((1, 1), (5, 1), (1, 3), (5, 3), (1, 5), (5, 5))}[n]: i[y:y + 2, x:x + 2] = pb.rgba('a82429' if n in (1, 4) else '1a1a24')
    return i


def _label(*l): i = pb.canvas(20, 14, 'ebe1cb', 255); [pb.latin(i, None, 6 + 7 * k, t, '5a2018', 'mini', 1) for k, t in enumerate(l)]; return i


def _snakeface():
    return pb.sprite(['gggggGGGGG' * 2] * 3 + ['ggssssssssssssssssgg', 'gsssssssssssssssssSg', 'gsskkkksssssskkkkssg', 'gssssssssssssssssssg', 'gsswwyksssssswwykssg', 'gsswwyksssssswwykssg', 'gssssssssSsssssssssg', 'gsssssssSSSssssssssg', 'gssshhhhhhhhhhhhsssg',
                      'gsshhhhhhhhhhhhhhssg', 'gshhssssssssssshhhsg', 'gssssssrrrrrsssssssg', 'ggsssssssrsssssssSgg', 'gggsssssrsrssssssggg', 'GGGGssssssssssssGGGG', 'gGgGgGssssssssGgGgGg', 'GgGgGgGgGgGgGgGgGgGg'], dict(g='6b7550', G='515a3a', s='c6b68b', S='a07b5d', k='21161a', w='fafaf9', y='d2a03f', h='21161a', r='a82429'))


def put(c, x, y, z, name, yaw=0, s=1., pitch=0, block=None, view=.7):
    """One of things(): stands on height y.  s multiplies its usual size."""
    I = pb.BUILT['gyp_' + name]; k = I.scale * s; c.prop(x, y + I.rise * k, z, 'gyp_' + name, k, yaw, pitch, '{view_range:%.2ff%s}' % (view, '' if block is None else ',brightness:{sky:0,block:%d}' % block))


# ------------------------------------------------------------------ helpers for rooms
def folk():
    """More gypsies: the two skins of the library in other clothes."""
    import colorsys
    from PIL import Image
    d = rp.NS + '/textures/entity/people/'
    def dye(src, new, shift, sat=1., dark=1., keep=(12, 40)):
        for suf in ('', '_slim'):
            try: im = np.array(Image.open(d + src + suf + '.png').convert('RGBA')).astype(float)
            except FileNotFoundError: continue
            for y, x in zip(*np.nonzero(im[..., 3])):
                h, s, v = colorsys.rgb_to_hsv(*(im[y, x, :3] / 255)); deg = h * 360
                if s < .3 or (keep[0] < deg < keep[1] and s < .72): continue            # skin, hair and linen stay
                im[y, x, :3] = np.array(colorsys.hsv_to_rgb((h + shift) % 1, min(1, s * sat), min(1, v * dark))) * 255
            Image.fromarray(im.astype(np.uint8)).save(d + new + suf + '.png')
        people.PEOPLE[new] = dict(people.PEOPLE[src])
    dye('gypsy_man', 'gypsy_man_b', .55); dye('gypsy_man', 'gypsy_man_c', .28, .8); dye('gypsy_woman', 'gypsy_woman_b', .42, .9); dye('gypsy_woman', 'gypsy_woman_c', .75, .85); dye('gypsy_man', 'gypsy_man_d', .08, .35, .7)


def hat(c, x, y, z, name, size, yaw=0, block=10):
    """A hat without its owner, lying at height y."""
    b, t = F._size('hat_' + name); k = size / max(b[3] - b[0], b[5] - b[2]); X, Z = (b[0] + b[3]) / 2 * k, (b[2] + b[5]) / 2 * k; a = math.radians(yaw)
    c.prop(x - X * math.cos(a) + Z * math.sin(a), y - b[1] * k, z - X * math.sin(a) - Z * math.cos(a), 'hat_' + name, k, yaw + t, extra='{view_range:.6f,brightness:{sky:%d,block:%d}}' % (15 if block > 12 else 0, block))


def say(c, x, y, z, lines, facing='south', wood='spruce', color='white', **k): c.sign(x, y, z, lines, facing, wood=wood, color=color, **k)


def matted(c, cells, field, border=None, spot=None, y=1, every=3):
    """Carpet blocks with an edge and a lattice of spots."""
    s = set(cells); carpet(c, cells, y, lambda x, z: border if border and any((x + a, z + e) not in s for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1))) else spot if spot and x % every == 0 and z % every == 0 else field)


def light(c, x, y, z, l=7): c.is_air(x, y, z) and c.set(x, y, z, S('light', level=l))


def carpet(c, cells, y, pat):
    """Carpet blocks by a function pat(x, z) -> colour or None, where the floor is free."""
    for x, z in cells:
        k = pat(x, z)
        if k and c.is_air(x, y, z) and not c.is_air(x, y - 1, z): c.set(x, y, z, k if '_' in k and not k.startswith('light') else k + '_carpet')


def hang(c, x, y, z, kind='lantern', drop=1):
    """Lamp under the cloth: y = the cell of the chain's upper end."""
    for k in range(drop): c.set(x, y - k, z, 'iron_chain')
    c.set(x, y - drop, z, S(kind, hanging=True))


def rows(c, T, cells, block, top=None, y0=1):
    """Partition of cloth from the floor to the roof.  block: name or function(x, z, y)."""
    for x, z in cells:
        for y in range(y0, min(top or 99, T.roof.get((x, z), 0) - 0) + (0 if top is None else 1)):
            if c.is_air(x, y, z): c.set(x, y, z, block if isinstance(block, str) else block(x, z, y))


def item(c, x, y, z, id_, s=.5, yaw=0, flat=False, comp='{}', view=.5): F._i(c, x, y, z, id_, s, yaw, flat, comp, view)


def bit(c, x, y, z, state, s, yaw=0, pitch=0, view=.6, bright=None): F._d(c, x, y, z, state, s, yaw, pitch, view, bright)


def seat(c, x, y, z, id_, yaw=0, **k): people.put(c, x, y, z, id_, yaw=yaw, sit=True, **k)


def paper(base, a='crimson', leaf='leaf', step=.62, kind='sprig'):
    """Painter of stencilled wall paint: sprigs, stars or diamonds in a half-drop repeat, u metres along, v metres down."""
    B, C, D = CLOTH[base], CLOTH[a], CLOTH[leaf]
    def f(u, v, holes=()):
        X, Y = np.floor(u * 24).astype(int), np.floor(v * 24).astype(int); n = int(step * 24); r = np.floor(Y / n).astype(int); x = (X + (r % 2) * n // 2) % n - n // 2; y = Y % n - n // 2
        im = B[np.clip(np.rint(3.3 + .8 * (noise(u * 1.3, v * 1.1, 3., 1., 3) - .5) + .3 * (noise(u * 9, v * 2, 5., 1., 3) - .5)), 0, 6).astype(int)].copy()
        if kind == 'sprig': fl = np.hypot(x, y + 2) < 2.4; st = (x == 0) & (y > 0) & (y < 5) | (np.abs(np.abs(x) - 2) < 1) & (np.abs(y - 3) < 1); im[st] = D[3]; im[fl] = C[4]; im[(x == 0) & (y == -2)] = GOLD[5]
        elif kind == 'star': ax, ay = np.abs(x), np.abs(y); im[((ax == ay) & (ax < 4)) | ((np.minimum(ax, ay) < 2) & (np.maximum(ax, ay) < 4))] = C[3]; im[(ax + ay < 3) | ((np.minimum(ax, ay) == 0) & (np.maximum(ax, ay) < 7))] = C[5]; im[np.abs(np.abs(x) - n // 2) + np.abs(y) < 2] = D[5]
        elif kind == 'moon': im[(np.hypot(x, y) < 4.2) & (np.hypot(x - 2.2, y + .8) > 3.4)] = C[4]; im[(np.abs(x - n // 3) + np.abs(y - n // 3)) < 2] = D[5]
        elif kind == 'note': im[(np.hypot(x * .8, y - 2) < 1.9) | ((x == 2) & (y < 2) & (y > -5)) | ((x > 2) & (x < 5) & (y == x - 7))] = C[3]
        elif kind == 'drop': im[(np.hypot(x, (y - 1) * .9) < 2.6) | ((np.abs(x) < 1.5 + y * .5 + .6) & (y < 0) & (y > -4))] = C[4]; im[(x == -1) & (y == 1)] = D[5]
        elif kind == 'gear': d = np.hypot(x, y); im[((d < 3.6) & (d > 1.6)) | ((d < 5) & (d >= 3.6) & (np.mod(np.arctan2(y, x) + .2, .785) < .4))] = C[3]
        elif kind == 'ring': d = np.hypot(x, y); im[(d < 4.4) & (d > 2.8)] = C[4]; im[(np.abs(x) < 1) & (y > 3) & (y < 9)] = C[4]; im[(np.abs(y - 6) < 1) & (np.abs(x) < 3)] = C[4]
        else: d = np.abs(x) + np.abs(y); im[d == n // 2 - 1] = C[3]; im[d < 2] = D[4]
        for a0, a1, b0, b1 in holes: im[(u > a0) & (u < a1) & (v > b0) & (v < b1)] = 0
        return im
    return f


def curtain(b, x, z, sg, ramp, y0=2.98, y1=4.94, seed=3):
    """Pair of short curtains at a wagon window: inner wall face x, window cell z, sg = +1 for a wall on the west side."""
    g = cloth([ramp], 9, seed, .1, fold=1.7, seam=False); b.bar((x + sg * .07, y1, z - .18), (x + sg * .07, y1, z + 1.18), .035, 'gold')
    for a, e, q in ((z - .14, z + .24, .1), (z + .76, z + 1.14, -.1)): b.quad((x + sg * .06, y1, a), (x + sg * .06, y1, e), (x + sg * .09, y0, e - (.12 if q > 0 else 0)), (x + sg * .09, y0, a + (0 if q > 0 else .12)), lambda s, t, P: g(s * .4 + a, t * 2, P), grow=0)


def dado(b, x0, x1, z0, z1, ramp, trim, y0=2.0, h=.82, top=4.95, seed=5, wall=None, windows=()):
    """Inside of a wagon: boarded dado with a rail, stencilled wall and a painted border under the roof, on both long walls (inner faces x0 and x1).
    wall: arguments of paper(); windows: the wagon's list, they stay open and get curtains if a third item names the cloth."""
    if wall:
        pp = paper(*wall); H = top - .24 - (y0 + h)
        for x, a, e, sd in ((x0 + .015, z1, z0, 'w'), (x1 - .015, z0, z1, 'e')):
            ho = [((a - (q[0] + 1), a - q[0]) if sd == 'w' else (q[0] - a, q[0] + 1 - a)) + (-.3, y0 + h + H - 3.0) for q in windows if q[1] == sd]
            b.quad((x, top - .24, a), (x, top - .24, e), (x, y0 + h, e), (x, y0 + h, a), lambda s, t, P: pp(s * abs(e - a), t * H, ho), px=24, grow=0, both=False)
    for q in windows:
        if len(q) > 2: curtain(b, x0 if q[1] == 'w' else x1, q[0], 1 if q[1] == 'w' else -1, q[2])
    lo = lambda s, t, P: tone(ramp, 3.0 + .8 * (noise(P[..., 2] * 5, t * 2, seed, 1., 4) - .5) - 1.4 * (np.mod(P[..., 2], .5) < .05) + 1.6 * (t < .09)); hi = lambda s, t, P: tone(trim, 3 + 2 * np.sin(P[..., 2] * 15) * (np.abs(t - .5) < .33) - .8 * (np.abs(t - .5) > .4))
    for x, a, e in ((x0 + .02, z1, z0), (x1 - .02, z0, z1)):
        for y, k, f in ((y0 + h, h, lo), (top, .24, hi)): b.quad((x, y, a), (x, y, e), (x, y - k, e), (x, y - k, a), f, grow=0, both=False)


def ends(b, x0, x1, z0, z1, ramp, trim, wall, door=None, y0=2.0, h=.82, top=4.95):
    """The two short walls of a wagon in the same paint as the long ones; door = (x from, x to) stays free in the wall at z1."""
    pp = paper(*wall)
    for z, a, e in ((z0 + .015, x0, x1), (z1 - .015, x1, x0)):
        def f(s, t, P):
            x, y = P[..., 0], P[..., 1]; im = pp(np.abs(x - a), top - y); lo = y < y0 + h; im[lo] = tone(ramp, 3.0 + .8 * (noise(x * 5, y * 2, 5., 1., 4) - .5) - 1.4 * (np.mod(x, .5) < .05) + 1.6 * (y > y0 + h - .08))[lo]; hi = y > top - .24; im[hi] = tone(trim, 3 + 2 * np.sin(x * 15) * (np.abs(y - top + .12) < .08) - .8 * (np.abs(y - top + .12) > .1))[hi]
            if door and z > 0: g = np.maximum(np.maximum(door[0] - x, x - door[1]), y - 4); im[g < .1] = CLOTH[trim][3]; im[g <= 0] = 0
            return im
        b.quad((a, top, z), (e, top, z), (e, y0, z), (a, y0, z), f, px=24, both=False, grow=0)


def strips(b, x0, x1, y1, y0, z, cols, seed=0, w=.42, sway=.12):
    """Doorway of hanging cloth strips in the plane z."""
    n = max(1, round((x1 - x0) / w)); d = (x1 - x0) / n
    for k in range(n):
        a = x0 + k * d; q = (rnd(b.name, k, seed) - .5) * 2 * sway; f = cloth([cols[k % len(cols)]], 9., seed + k, 0, seam=False); lo = y0 + .25 * rnd(k, seed)
        b.quad((a, y1, z), (a + d, y1, z), (a + d + q * .4, lo, z + q), (a + q * .4, lo, z + q), lambda s, t, P: f(s * d + k, t * (y1 - lo), P), grow=0)


STARS = ('7fe3ff', 'ff9ad8', 'ffe27a', 'a6ff9e', 'ffb36b', 'c9a6ff', 'ffffff', 'ff8a8a')


def spark(col, a=255):
    c0 = pb.rgba(col, a)[:3].astype(float)
    def f(s, t, P):
        x, y = np.abs(s - .5) * 2, np.abs(t - .5) * 2; r = np.hypot(x, y); v = np.maximum(np.clip(1 - y - x * 7, 0, 1), np.clip(1 - x - y * 7, 0, 1)); v = np.maximum(v, np.clip(1 - r * 3.2, 0, 1)); al = np.clip(v * 2.2, 0, 1)
        im = np.zeros(s.shape + (4,)); im[..., :3] = c0 + (255 - c0) * np.clip(1 - r * 3.4, 0, 1)[..., None]; im[..., 3] = np.where(al > .12, 90 + 165 * al, np.clip(.5 - r, 0, 1) * 70); return im
    return f


def ray(col, a=46):
    c0 = pb.rgba(col)[:3]
    def f(s, t, P): im = np.zeros(s.shape + (4,)); im[..., :3] = c0; im[..., 3] = np.maximum(27, a * (1 - .7 * t)); return im
    return f


def beam(b, p, q, w0, w1, col, a=46, light=14, n=2):
    """Beam of light from p (w0 wide) to q (w1 wide), n crossed sheets."""
    p, q = np.array(p, float), np.array(q, float); V = q - p; V /= np.linalg.norm(V); U = np.cross(V, [0, 1, 0]) if abs(V[1]) < .95 else np.array([1., 0, 0]); U /= np.linalg.norm(U); W = np.cross(U, V)
    for k in range(n): d = U * math.cos(k * math.pi / n) + W * math.sin(k * math.pi / n); b.quad(p - d * w0 / 2, p + d * w0 / 2, q + d * w1 / 2, q - d * w1 / 2, ray(col, a), light, px=8, grow=0)


def canopy(b, z, out, ys, hw, cols, edge, pole='gold', stripe=.7, drop=.5, hem='gold'):
    """Sagging porch roof in front of a door: from the wall plane z outwards by the steps `out` at the heights ys, on two poles."""
    n = len(out); f = cloth(cols, stripe, 4, .06); v = scallops(edge, stripe, 3, drop, 1, hem)
    for k in range(n - 1): b.quad((-hw, ys[k], z + out[k]), (hw, ys[k], z + out[k]), (hw, ys[k + 1], z + out[k + 1]), (-hw, ys[k + 1], z + out[k + 1]), lambda s, t, P: f(s * 2 * hw, out[k] + t * (out[k + 1] - out[k]), P))
    e = z + out[-1]; y = ys[-1]; b.quad((-hw, y, e + .02), (hw, y, e + .02), (hw, y - drop - .15, e + .06), (-hw, y - drop - .15, e + .06), lambda s, t, P: v(s * 2 * hw, t * (drop + .15), P), grow=0)
    for sg in (-1, 1): b.bar((sg * (hw - .06), 1, e - .05), (sg * (hw - .06), y + .5, e - .05), .12, pole); b.bar((sg * (hw - .06), y + .5, e - .05), (sg * (hw - .06), y + .72, e - .05), .24, 'gold' if pole == 'gold' else pole)


def tied(b, z, w, h, col, cord='gold', seed=7):
    """Two door curtains, gathered at hip height.  w half width, h the height of the rail."""
    g = cloth([col], 9, seed, .1, seam=False); q = w - .18
    for sg in (-1, 1):
        A_ = [(sg * .05, h, z), (sg * w, h, z), (sg * (w + .02), 2.3, z + .1), (sg * (w - .4), 2.3, z + .12)]
        if sg < 0: A_ = [A_[1], A_[0], A_[3], A_[2]]
        b.quad(*A_, lambda s, t, P: g(s * w, t * (h - 2.3), P)); b.quad((sg * q - .22, 2.34, z + .12), (sg * q + .22, 2.34, z + .12), (sg * q + .4, 1.06, z + .24), (sg * q - .4, 1.06, z + .24), lambda s, t, P: g(s * .8, 2 + t * 1.3, P))
        b.bar((sg * q - .24, 2.34, z + .14), (sg * q + .24, 2.34, z + .14), .1, cord)


def pitch(w, name, x, z, turns, foot, wool, cols, extra=(), a=0., wall=3.5, top=8., sag=0., p=1.35, stripe=2., seed=0, dots=None, patches=.14, val=('mustard', 'crimson'), trim='gold', door=(-1, 1, 3), lining=None, floor=None,
          porch=None, flag=('crimson', 'gold'), drop=.55, wear=.35, curtain='crimson', ropes=2, reach=2.2, more=None, flags=None, holes=None, y=G):
    """Put up a tent: wool body, cloth, scallops, walls, ropes, mast, door.  porch = (out, ys, cols) for a canopy.  Returns (frame, Tent).  more(T): last touches to the model."""
    c = w.frame(x, y, z, turns); T = Tent(name, foot, a, wall, top, sag, p, stripe); hl = max(q[1] for q in foot); x0, x1, h = door
    T.shell(c, wool, floor or (lambda X, Z: pick(('packed_mud', 'packed_mud', 'coarse_dirt', 'rooted_dirt', 'dirt'), name, X, Z)), lining, seed); T.opening(c, x0, x1, h); hw = (x1 - x0 + 1) / 2; m = (x0 + x1) / 2
    T.roofs(cols, extra, seed=seed, patches=patches, dots=dots, wear=wear, skip=holes); T.valance(list(val), drop, trim, seed=seed)
    T.walls(cols, extra, seed=seed + 1, band=.45 if trim == 'gold' else None, wear=wear + .1, door=lambda P: (abs(P[..., 0] - m) < hw + .02) & (P[..., 1] < h + 1.02) & (P[..., 2] > hl - .3))
    T.ropes(ropes, reach, skip=lambda E: E[1] > hl - .4 and abs(E[0]) < hw + 1.2)
    for k, q in enumerate([0.] if not a else [a, -a]): T.mast(q, 1.5 - .3 * k, flag if k == 0 else (flags or flag[::-1]), 1.5 - .25 * k, 50 + 35 * k)
    if porch: canopy(T.b, hl, *porch)
    if curtain: tied(T.b, hl + .1, hw + .1, h + 1, curtain, trim)
    if more: more(T)
    T.b.done(); show(c, .5, 0, .5, name, view=3); return c, T


def free(T): return [q for q in T.inside if q not in T.wallc]


def label(c, x, y, z, text, s=.3, yaw=0, color='#2a1c10', view=.3): c.text(x, y, z, text, s, yaw, color=color, extra='{view_range:%.2ff}' % view)


# ------------------------------------------------------------------ 1  the tent of King Solomon
def ice_tent(w):
    c = w.frame(146, G + 1, -101); T = Tent('ice', box_foot(8.5, 9.5, 2.), a=4.5, wall=3.6, top=18.2, sag=3.6, p=1.42); C = ['purple', 'night', 'purple', 'night']
    T.shell(c, ['purple', 'blue', 'purple', 'black'], floor=lambda x, z: pick(('packed_mud', 'packed_mud', 'coarse_dirt', 'rooted_dirt'), x, z), lining='black_wool', seed=1); T.opening(c, -1, 1, 3)
    T.roofs(C, ('plum', 'mustard', 'crimson', 'teal'), seed=1, dots='stars', patches=.11); T.valance(['mustard', 'crimson'], seed=1)
    T.walls(C, ('plum', 'mustard'), seed=2, band=.5, door=lambda P: (abs(P[..., 0]) < 1.52) & (P[..., 1] < 4.02) & (P[..., 2] > 9)); T.ropes(skip=lambda E: E[1] > 9 and abs(E[0]) < 5); T.mast(4.5, 2.2, ('crimson', 'gold'), 2.5, 60); T.mast(-4.5, 2.0, ('gold', 'plum'), 2.1, 75)
    b = T.b
    canopy(b, 9.5, (0, 1.5, 2.9), (4.75, 4.3, 4.15), 2.8, ['crimson', 'mustard'], ['mustard', 'crimson']); tied(b, 9.62, 1.6, 4.0, 'plum'); b.done(); show(c, .5, 0, .5, 'ice', view=4)

    # partitions: hall in front, dark way along the west side, chamber under the high roof, two rooms at the back
    blk = lambda x, z, y: 'black_wool' if (x + z) % 4 else 'purple_wool'
    rows(c, T, [(x, 4) for x in range(-5, 8)], 'purple_wool'); rows(c, T, [(x, 4) for x in (-7, -6)], 'purple_wool', y0=4)
    rows(c, T, [(x, -5) for x in range(-7, 8) if x != 6], blk); rows(c, T, [(6, -5)], 'black_wool', y0=3)
    rows(c, T, [(-5, z) for z in (-4, -3, 2, 3)], 'black_wool'); rows(c, T, [(-5, z) for z in range(-2, 2)], 'black_wool', y0=4)
    c.fill(-7, 4, -4, -6, 4, 3, 'black_wool'); rows(c, T, [(0, z) for z in (-8, -6)], 'brown_wool'); rows(c, T, [(0, -7)], 'brown_wool', y0=3)
    T.edge = 4.55
    T.paper(c, ('plum', 'gold', 'sky', .8, 'star'), 'night', 'gold', extra=[(-5, 5.012, 8, 5.012)], only=lambda x, z: z > 4, tag='1', at=(.5, 2.6, 7.4)); T.edge = 4.2
    T.paper(c, ('rust2', 'mustard', 'linen', .6), 'leather', 'mustard', extra=[(0, -5.012, -7, -5.012), (-.012, -8, -.012, -7), (-.012, -6, -.012, -5)], only=lambda x, z: z < -5 and x < 0, tag='2', at=(-2.5, 3.4, -6.5))
    T.paper(c, ('sky', 'linen', 'blue', .5, 'drop'), 'grey', 'blue', extra=[(6, -5.012, 1, -5.012), (1.012, -7, 1.012, -8), (1.012, -5, 1.012, -6)], only=lambda x, z: z < -5 and x > 0, tag='3', at=(3.5, 3.4, -6.5))
    hall(c, T); dark_way(c); chamber(c, T); den(c, T); melt_shop(c, T)
    b = Big('iceback'); strips(b, 6, 7, 3, 1.2, -4.5, ['rust2'], 2, .5); b.quad((.5, 3, -6), (.5, 3, -7), (.5, 1.3, -7.02), (.5, 1.3, -6.1), lambda s, t, P: cloth(['mustard', 'crimson', 'mustard', 'teal'], .3, 3, 0, seam=False)(s, t * 1.7, P), grow=0); place(c, b, 3.5, 2.4, -6.5)
    return T


def hall(c, T):
    """Where one pays.  A sky of its own, the price, the king's things."""
    def way(X, Z):                                                               # red cloth from the door to the dark corner
        return ((np.abs(X - .5) < 1.45) & (Z > 5.0)) | ((X < 1.95) & (np.abs(Z - 6.0) < .95))
    def floor_(s, t, P):
        X, Z = P[..., 0], P[..., 2]; im = tone('purple', 2.7 + 1.2 * (noise(X * 3, 0 * X, Z * 9, 1., 3) - .5)); st = spots(X, Z, .8, 3); im[st] = GOLD[4]
        w_ = way(X, Z); d = ~(way(X - .16, Z) & way(X + .16, Z) & way(X, Z - .16) & way(X, Z + .16)); im[w_] = tone('crimson', 3.1 + 1.3 * (noise(X * 5, 0 * X, Z * 5, 1., 5) - .5))[w_]; im[w_ & d] = tone('gold', 3.4 + .8 * np.sin((X + Z) * 24))[w_ & d]
        e = np.minimum(np.minimum(X + 7, 8 - X), np.minimum(Z - 5, 9 - Z)); im[(e < .22) & (e > .08)] = GOLD[3]; return im
    rug(c, 'icehall', -7, 5, 8, 9, floor_, at=(.5, 2.5, 7.4))
    r = Big('icehall'); strips(r, -7, -5, 4, 1.15, 4.5, ['night', 'plum', 'night'], 3)
    for (x0, z0), (x1, z1) in (((-4.4, 5.5), (-1.2, 6.9)), ((-1.2, 6.9), (-1.2, 8.3))): r.rope((x0, 2.0, z0), (x1, 2.0, z1), .28, .06, 'crimson', 5)
    for x, z in ((-4.4, 5.5), (-1.2, 6.9), (-1.2, 8.3)): r.bar((x, 1, z), (x, 2.1, z), .09, 'gold'); r.bar((x, 2.1, z), (x, 2.24, z), .17, 'gold'); r.bar((x, 1.05, z), (x, 1.13, z), .36, 'gold')
    f2 = cloth(['mustard', 'plum'], .8, 9, 0)
    for k in range(4): x0, x1 = -5. + k * 3.25, -5. + (k + 1) * 3.25; [r.quad((x0 + (x1 - x0) * i / 4, 5.1, 5.06), (x0 + (x1 - x0) * (i + 1) / 4, 5.1, 5.06), (x0 + (x1 - x0) * (i + 1) / 4, 4.75 - .55 * math.sin(math.pi * (i + 1) / 4), 5.1), (x0 + (x1 - x0) * i / 4, 4.75 - .55 * math.sin(math.pi * i / 4), 5.1), lambda s, t, P, i=i, x0=x0: f2(x0 + s + i, t, P), grow=0) for i in range(4)]
    place(c, r, 0, 3.4, 6)
    i = boards(122, 92, 'walnut', 3, 11); frame_(i, 'gold', 2); s_ = '1c0f0c'; pb.latin(i, None, 13, 'LA CARPA DEL', 'dec189', 'game', 1, s_); pb.latin(i, None, 28, 'REY SALOMÓN', 'fdcf47', 'ROCKEB.TTF', 12, s_); i[32, 10:112] = pb.rgba('b0792a')
    for y, a, q, k, e in ((46, 'ENTRAR', '30', 'ff8a5a', 'REALES'), (61, 'TOCAR', '5', '7fe3ff', 'MÁS')): pb.latin(i, 9, y, a, 'f6ecd6', 'BOD_B.TTF', 11, s_); pb.latin(i, 77, y, q, k, 'ROCKEB.TTF', 14, s_, 'r'); pb.latin(i, 82, y, e, 'dec189', 'game', 1, s_)
    pb.latin(i, None, 75, 'NO SE DEVUELVE', 'c9a6ff', 'game', 1, s_); pb.latin(i, None, 85, 'LO LLORADO', 'c9a6ff', 'game', 1, s_)
    q = Big('hallboard'); es.picture('gyp_hallboard', '所罗门王的帐篷\n进门三十里亚尔 再摸五里亚尔\n看哭了 不退钱'); q.quad((-1.7, 4.05, 5.12), (2.1, 4.05, 5.12), (2.1, 1.2, 5.16), (-1.7, 1.2, 5.16), pic(i), light=2, px=32, grow=0); place(c, q, .2, 2.6, 5.5)
    F.table(c, 4, 1, 6, 'south', 3, 1, 'dark_oak', 'cloth', 'purple'); people.put(c, 4.5, 1, 5.5, 'gypsy_man_b', yaw=20, hat='fez')
    pb.put(c, 3.4, 2.06, 6.55, 'lottery_tickets', 10); put(c, 5.4, 2.06, 6.6, 'bell'); [item(c, 4.2 + .16 * k, 2.08 + .03 * (k % 2), 6.7 - .12 * (k % 3), 'gold_nugget', .22, k * 50, True) for k in range(6)]; pb.put(c, 4.7, 2.06, 6.3, 'candlestick'); light(c, 4, 2, 6, 10)
    hc = Big('icehall_sky'); sk = cloth(['night', 'plum'], 1.5, 8, 0, dots='stars', fold=1.2); fz = scallops(['mustard', 'plum'], .75, 3, .45, 1); h, l = 4.9, 3.93          # the hall has a sky of its own
    sky = lambda s, t, P: sk(P[..., 0] + 20, P[..., 2], P)
    for x0, x1 in ((-4.9, -1.2), (-1.2, 2.4), (2.4, 5.9)): hc.quad((x1, h, 5.03), (x0, h, 5.03), (x0, h, 6), (x1, h, 6), sky, both=False)
    hc.quad((-4.9, h, 5.03), (-6, l, 5.03), (-6, l, 7), (-4.9, h, 6), sky, both=False); hc.quad((7, l, 5.03), (5.9, h, 5.03), (5.9, h, 6), (7, l, 7), sky, both=False); hc.quad((5.9, h, 6), (-4.9, h, 6), (-6, l, 7), (7, l, 7), sky, both=False)
    for x0, x1, z0, z1 in ((-7, -6, 5.03, 8.98), (7, 8, 5.03, 8.98), (-6, 7, 7, 8.98)): hc.quad((x1, l, z0), (x0, l, z0), (x0, l, z1), (x1, l, z1), sky, both=False)
    for a, e in (((-6.98, 9), (-6.98, 5)), ((7.98, 5), (7.98, 9)), ((8, 8.97), (-7, 8.97))): hc.quad((a[0], l + .02, a[1]), (e[0], l + .02, e[1]), (e[0], l - .55, e[1]), (a[0], l - .55, a[1]), lambda s, t, P: fz(s * math.dist(a, e), t * .57, P), grow=0)
    for a, e in (((-4.9, 5.05), (-4.9, 6)), ((-4.9, 6), (5.9, 6)), ((5.9, 6), (5.9, 5.05))): hc.bar((a[0], h - .04, a[1]), (e[0], h - .04, e[1]), (.1, .07), 'gold')
    # the king's own things: his chair, his crown (gilt tin), his spoon
    for (x0, x1, y0, y1, z0, z1, m) in ((-6.6, -5.2, 1.06, 1.3, 7.0, 8.3, 'gold'), (-6.4, -5.4, 1.3, 1.95, 7.15, 8.1, 'mustard'), (-6.4, -5.4, 1.95, 2.08, 7.1, 8.0, 'crimson'), (-6.5, -5.3, 1.3, 3.5, 8.1, 8.3, 'gold'), (-6.3, -5.5, 2.1, 3.3, 8.05, 8.12, 'crimson'), (-6.6, -6.35, 1.95, 2.45, 7.0, 8.2, 'gold'), (-5.45, -5.2, 1.95, 2.45, 7.0, 8.2, 'gold')): hc.bar((x0, (y0 + y1) / 2, (z0 + z1) / 2), (x1, (y0 + y1) / 2, (z0 + z1) / 2), (z1 - z0, y1 - y0), m)
    for x in (-6.48, -5.32): hc.bar((x, 3.5, 8.2), (x, 3.72, 8.2), .2, 'gold')
    hc.quad((-6.2, 4.1, 8.2), (-5.6, 4.1, 8.2), (-5.6, 3.5, 8.2), (-6.2, 3.5, 8.2), spark('ffe27a'), 9, px=30, grow=0); place(c, hc, 0, 3.3, 6.6, 1.)
    c.set(-4, 1, 7, 'crimson_slab'); c.set(-3, 1, 8, 'dark_oak_planks'); bit(c, -2.5, 2.0, 8.5, 'purple_wool', (.6, .14, .6), 10); item(c, -2.5, 2.33, 8.5, 'golden_helmet', .55, 200); bit(c, -2.5, 2.0, 8.5, 'glass', (.8, .8, .8))
    F.bench(c, 5, 1, 8, 'north', 2, 'plank'); F.hat_stand(c, 6, 1, 5, None); hat(c, 6.5, 2.75, 5.5, 'raven', .7, 40)
    say(c, 3, 3, 5, ['金刚石', '不退 不换', '不外借'], 'south', 'dark_oak'); say(c, -3, 3, 5, ['国王本人', '今天不在', '（三千年了）'], 'south', 'dark_oak')
    hang(c, 0, 5, 5, 'lantern', 1); hang(c, -4, 5, 5, 'soul_lantern', 1); light(c, 5, 4, 7, 8); light(c, -3, 4, 6, 6)


ICE = np.array([2.35, 3.05, 0.])                                                 # middle of the block
LID = (np.array([3.6, 2.5, -1.75]), np.array([4.6, 5.0, 1.75]))                   # the open lid lets nothing through
VAULT = [(-4, 6.2), (-3, 6.92), (-2, 7.92), (-1, 8.92), (0, 10.6), (1, 10.6), (2, 8.92), (3, 7.92), (4, 6.92), (5, 4.92), (6, 3.92), (8, 3.92)]          # the cloth sky of the chamber, x and height, the same for all z
CROWD = [(.5, 1.5, 1.45, .27, 2.0), (.42, 1.5, .55, .22, 1.2), (-1.7, 1., 2.7, .22, 1.35), (1.15, 1.5, -2.55, .36, 2.3), (4.35, 1.5, -2.45, .26, 4.7), (4.35, 1.5, 2.45, .26, 4.7)]          # who stands in the light: x, y, z, half width, height


def roof_at(x): return np.interp(x, [q[0] for q in VAULT], [q[1] for q in VAULT])


def spots(X, Z, n, key):
    """Little stars in a loose lattice."""
    a, b = np.floor(X / n).astype(int), np.floor(Z / n).astype(int); h = lambda k: _h(a, b, a * 0 + key, k); u, v = X - (a + .25 + .5 * h(1)) * n, Z - (b + .25 + .5 * h(2)) * n; r = np.where(h(3) > .7, .12, .06)
    return ((np.abs(u) < .035) & (np.abs(v) < r)) | ((np.abs(v) < .035) & (np.abs(u) < r)) if n else X < -99


def net(u, v, key):
    """Meshes of light as at the bottom of a bright pool: 1 on the seams between irregular cells."""
    a, b = np.floor(u).astype(int), np.floor(v).astype(int); f1, f2 = np.full(np.shape(u), 9.), np.full(np.shape(u), 9.)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): d = np.hypot(a + i + .15 + .7 * _h(a + i, b + j, a * 0 + key, 5) - u, b + j + .15 + .7 * _h(a + i, b + j, a * 0 + key, 6) - v); f1, f2 = np.minimum(f1, d), np.minimum(np.maximum(f1, d), f2)
    return np.clip(1 - (f2 - f1) * 7, 0, 1) ** 2


def lit(im, P, dark=.24, gate=False):
    """Paint the light of the ice onto a picture: bright near it, coloured lines from the needles, the shadows of everybody who stands in the way.
    gate: the place lies in the dark way and only gets what falls through the opening."""
    V = P - ICE; d = np.linalg.norm(V, axis=-1) + 1e-6; az, el = np.arctan2(V[..., 2], V[..., 0]), np.arcsin(V[..., 1] / d); shade = np.zeros(d.shape)
    for oz in (-.9, 0., .9):                                                     # three points of the long block: soft edges
        A = ICE + [0, .15, oz]; D = P - A; hit = np.zeros(d.shape, bool)
        for x, y, z, r, h in CROWD:
            lo, hi = np.array([x - r, y, z - r]), np.array([x + r, y + h, z + r]); q = np.where(np.abs(D) < 1e-6, 1e-6, D); t0, t1 = (lo - A) / q, (hi - A) / q; a, b = np.minimum(t0, t1).max(-1), np.maximum(t0, t1).min(-1); hit |= (a < b) & (a > .02) & (a < .985)
        if gate:
            for x in (-4., -5.): t = (x - A[0]) / np.minimum(D[..., 0], -1e-6); z, y = A[2] + D[..., 2] * t, A[1] + D[..., 1] * t; hit |= (P[..., 0] < x) & ((np.abs(z) > 2) | (y > 4) | (y < 1))
        shade += hit / 3.
    g = 1.12 / (1 + (d / 4.6) ** 2) * (1 - (1. if gate else .72) * shade); m = dark + g
    r1 = net(az * np.cos(el) * 3.1, el * 3.1, 81) + .6 * net(az * np.cos(el) * 6.3 + 5, el * 6.3, 82)
    hue = np.stack([pb.rgba(q)[:3] for q in STARS]).astype(float)[np.floor(noise(np.cos(az) * 2.2, el * 2.6, np.sin(az) * 2.2, 1., 83) * 23).astype(int) % len(STARS)]; o = im.astype(float)
    o[..., :3] = np.clip(o[..., :3] * (m[..., None] * np.array([.93, .98, 1.13])) + (hue * .5 + 120) * (r1 * np.clip(g, 0, 1) * (1 - shade) * .4)[..., None], 0, 255); return np.where(im[..., 3:] > 0, o, 0).astype(np.uint8)


def hit_(v, O=None):
    """Where a ray from the ice in the direction v ends, and the two directions that span the surface there."""
    O = ICE if O is None else O; best = (99., None, None)
    def see_(t, a, b):
        nonlocal best
        if 1e-3 < t < best[0]: best = (t, np.array(a, float), np.array(b, float))
    if v[1] < 0: see_((1.05 - O[1]) / v[1], (1, 0, 0), (0, 0, 1))
    if abs(v[2]) > 1e-6: see_(((3.9 if v[2] > 0 else -3.9) - O[2]) / v[2], (1, 0, 0), (0, 1, 0))
    if v[0] > 0: see_((7.9 - O[0]) / v[0], (0, 0, 1), (0, 1, 0))
    if v[0] < 0:
        t = (-4. - O[0]) / v[0]; z, y = O[2] + v[2] * t, O[1] + v[1] * t; see_(t if not (abs(z) < 1.9 and y < 3.8) else (-6.93 - O[0]) / v[0], (0, 0, 1), (0, 1, 0))
    for (x0, y0), (x1, y1) in zip(VAULT, VAULT[1:]):
        n = np.array([y1 - y0, x0 - x1]); den = n @ v[:2]
        if abs(den) < 1e-9: continue
        t = (n @ (np.array([x0, y0 - .06]) - O[:2])) / den; x = O[0] + v[0] * t
        if x0 - 1e-6 <= x <= x1 + 1e-6: e = np.array([x1 - x0, y1 - y0, 0.]); see_(t, e / np.linalg.norm(e), (0, 0, 1))
    return best


def dark_way(c):
    """Eight steps in which the eyes forget the sun; a patch of coloured light on the wall shows where to turn."""
    d = Big('icedark'); nt = cloth(['night', 'plum', 'night'], 1.3, 5, 0, dots='stars', fold=1.5); b0 = lambda im, P: lit(im, P, .17, True)
    d.quad((-6.98, 4, 4), (-6.98, 4, -4), (-6.98, 1, -4), (-6.98, 1, 4), lambda s, t, P: b0(nt(P[..., 2] + 9, P[..., 1], P), P), 15, both=False, px=24, grow=0)
    d.quad((-5.02, 4, -4), (-5.02, 4, 4), (-5.02, 1, 4), (-5.02, 1, -4), lambda s, t, P: np.where((np.abs(P[..., 2]) < 2)[..., None], 0, b0(nt(P[..., 2] + 4, P[..., 1], P), P)).astype(np.uint8), 15, both=False, px=24, grow=0)
    d.quad((-7, 4, -3.98), (-5, 4, -3.98), (-5, 1, -3.98), (-7, 1, -3.98), lambda s, t, P: b0(nt(P[..., 0] + 9, P[..., 1], P), P), 15, both=False, px=24, grow=0)
    d.quad((-5, 3.98, -4), (-7, 3.98, -4), (-7, 3.98, 4), (-5, 3.98, 4), lambda s, t, P: b0(nt(P[..., 2] + 2, P[..., 0], P), P), 15, both=False, px=16, grow=0)
    d.quad((-7, 1.02, -4), (-4, 1.02, -4), (-4, 1.02, 4), (-7, 1.02, 4), lambda s, t, P: b0(tone('plum', 3.2 + 1.2 * (noise(P[..., 0] * 3, 0 * s, P[..., 2] * 8, 1., 5) - .5) + 1.4 * (np.abs(np.abs(P[..., 0] + 6) - .7) < .05)), P), 15, both=False, px=20, grow=0)
    for k in range(22):                                                          # needles of light that found the way round the corner
        s_ = rnd('dk', k); z = -3.7 + 5.4 * rnd('dq', k); e = .1 + .14 * rnd('ds', k) ** 2; y = 1.5 + 2.1 * rnd('dy', k); x = -6.95; col = STARS[k % 7]; d.quad((x, y + e, z + e), (x, y + e, z - e), (x, y - e, z - e), (x, y - e, z + e), spark(col), 15, px=32, grow=0, both=False)
    strips(d, -7, -5, 4, 1.2, 2.55, ['night', 'plum'], 8, .4, .14); place(c, d, -5.9, 2.5, 0, 1., 0)
    say(c, -7, 2, 3, ['慢一点', '眼睛要先', '忘掉太阳'], 'east', 'dark_oak'); say(c, -7, 3, -3, ['冷是', '正常的'], 'east', 'dark_oak')
    c.set(-7, 1, -4, 'dark_oak_stairs[facing=north]'); c.set(-6, 1, -4, 'dark_oak_stairs[facing=north]'); seat(c, -5.55, 1.5, -3.35, 'townswoman_b', 8); item(c, -6.5, 1.53, -3.4, 'white_carpet', .3, 20); bit(c, -6.6, 1.5, -3.45, 'white_wool', (.34, .03, .3), 24)
    say(c, -6, 3, -4, ['看完在此', '擦眼睛', '手帕共用'], 'south', 'dark_oak'); light(c, -6, 3, 1, 6); light(c, -6, 3, -3, 5)


def solomonic(b, x, z, y0, y1, r=.23):
    """One of the two columns of the temple, travelling size: twisted like a sweet."""
    n = int((y1 - y0) / .1); gd = lambda al, ac, k: tone('gold', 2.2 + 2.4 * np.abs(ac - .5) * 2 - .5 * (k % 2))
    for k in range(n):
        a = k * .19; q = (x + .07 * math.cos(k * .21), z + .07 * math.sin(k * .21)); b.bar((q[0], y0 + k * .1, q[1]), (q[0], y0 + (k + 1) * .1 + .005, q[1]), (r * 2 * .84, r * 2 * .84), gd, up=(math.cos(a), 0, math.sin(a)), px=24)
    for y, w, h in ((y0 - .42, .8, .2), (y0 - .24, .66, .16), (y0 - .09, .56, .14), (y1 + .06, .56, .12), (y1 + .2, .7, .16), (y1 + .36, .84, .16)): b.bar((x, y - h / 2, z), (x, y + h / 2, z), (w, w), 'gold' if w != .66 else 'mustard')
    for k in range(8): a = k * TAU / 8; b.bar((x + math.cos(a) * .3, y1 + .1, z + math.sin(a) * .3), (x + math.cos(a) * .4, y1 - .22, z + math.sin(a) * .4), (.1, .1), 'mustard')          # leaves of the capital
    b.bar((x, y1 + .44, z), (x, y1 + .74, z), .34, 'crimson'); b.bar((x, y1 + .74, z), (x, y1 + .9, z), .14, 'gold')          # a pomegranate


def chamber(c, T):
    """The climax: a block of ice in a pirate chest, and what its needles do to the light."""
    for x in range(0, 5):
        for z in range(-3, 3): c.set(x, 1, z, 'crimson_slab' if x == 0 else 'dark_oak_slab')
    q = Big('icesky'); O = ICE; nt = cloth(['night', 'plum'], 1.1, 4, 0, dots='stars', fold=1.5)
    def wall(P, u):                                                              # hangings with the king's stars over a border of arches and pomegranates
        y = P[..., 1]; im = nt(u, y, P); low = y < 2.25; b = tone('plum', 2.6 + 1.0 * (noise(u * 6, y * 2, 3., 1., 4) - .5)); im[low] = b[low]; X = np.mod(u, .9) - .45; r = np.hypot(X, np.maximum(0, y - 1.72)); arch = (np.abs(r - .34) < .035) & (y > 1.12); im[arch & low] = GOLD[4]
        pom = np.hypot(X, y - 1.55) < .13; im[pom & low] = CLOTH['crimson'][4]; im[(np.abs(X) < .04) & (y > 1.68) & (y < 1.78) & low] = GOLD[5]; im[(np.abs(X) < .025) & (y > 1.12) & (y < 1.42) & low] = CLOTH['leaf'][4]; im[(np.abs(y - 2.25) < .05) | (np.abs(y - 1.09) < .04)] = GOLD[3]; im[(np.abs(y - 2.25) < .05) & (np.mod(u, .12) < .06)] = GOLD[5]; return im
    for (x0, y0), (x1, y1) in zip(VAULT, VAULT[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        q.quad((x1, y1, -4), (x0, y0, -4), (x0, y0, 4), (x1, y1, 4), lambda s, t, P: lit(vault_(P, nt), P, .3), 15, both=False, px=16)
        q.quad((x0, y0, -3.94), (x1, y1, -3.94), (x1, 1, -3.94), (x0, 1, -3.94), lambda s, t, P: np.where(((P[..., 0] > 6) & (P[..., 0] < 7) & (P[..., 1] < 3))[..., None], 0, lit(wall(P, P[..., 0] + 20), P)).astype(np.uint8), 15, both=False, px=24, grow=0)
        q.quad((x1, y1, 3.94), (x0, y0, 3.94), (x0, 1, 3.94), (x1, 1, 3.94), lambda s, t, P: lit(wall(P, P[..., 0] + 40), P), 15, both=False, px=24, grow=0)
        for z in (-3.9, 3.9): q.bar((x0, y0 - .07, z), (x1, y1 - .07, z), (.09, .1), 'gold', 12)
    q.quad((7.94, 3.92, -4), (7.94, 3.92, 4), (7.94, 1, 4), (7.94, 1, -4), lambda s, t, P: lit(wall(P, P[..., 2] + 60), P), 15, both=False, px=24, grow=0)
    def west(s, t, P):
        im = wall(P, P[..., 2] + 80); y, z = P[..., 1], np.abs(P[..., 2]); e = np.maximum(z - 2, y - 4); im[(e < .22) & (e > .02)] = tone('gold', 3.6 + 1.2 * np.sin((y + P[..., 2]) * 20))[(e < .22) & (e > .02)]; im = lit(im, P); im[(e <= .02)] = 0; return im
    q.quad((-3.95, 6.2, 4), (-3.95, 6.2, -4), (-3.95, 1, -4), (-3.95, 1, 4), west, 15, both=False, px=24, grow=0)
    for z0, z1 in ((-2, -5e-3), (5e-3, 2)):                                      # curtains of the opening, drawn up to the sides
        g = cloth(['crimson'], 9, 7, .06, fold=1.6, seam=False); m = -1 if z0 < -1 else 1
        for k in range(4): a, e = (z0 + (z1 - z0) * k / 4, z0 + (z1 - z0) * (k + 1) / 4); lo = lambda z: 3.95 - .25 - 2.0 * (abs(z) / 2) ** 3; q.quad((-3.8 + .04 * (k % 2), 4.02, e), (-3.8 + .04 * ((k + 1) % 2), 4.02, a), (-3.8 + .04 * ((k + 1) % 2), lo(a), a), (-3.8 + .04 * (k % 2), lo(e), e), lambda s, t, P: lit(g(P[..., 2] + 9, t * 2, P), P, .3), 15, px=24, grow=0)
    def floor_(s, t, P):                                                         # a sun whose rays start under the chest
        X, Z = P[..., 0], P[..., 2]; r = np.hypot(X - O[0], Z); a = np.degrees(np.arctan2(Z, X - O[0])) % 360; k = np.floor(a / 11.25).astype(int); im = np.where((k % 2 == 0)[..., None], tone('night', 3.1 + (noise(X * 4, 0 * X, Z * 9, 1., 3) - .5)), tone('purple', 2.9 + (noise(X * 4, 0 * X, Z * 9, 1., 4) - .5)))
        w = np.abs(np.mod(a, 11.25) - 5.625); im[(k % 4 == 1) & (w < 3.2 - .42 * r)] = GOLD[4]; im[(np.abs(r - 4.75) < .06) | (np.abs(r - 5.15) < .035)] = GOLD[4]; b = np.mod(a, 11.25) - 5.6; im[(np.hypot(b * r * .0175, r - 4.95) < .09)] = CLOTH['crimson'][4]; im[spots(X, Z, 1.1, 8) & (r > 5.3)] = GOLD[4]
        e = np.minimum(np.minimum(X + 4, 8 - X), np.minimum(Z + 4, 4 - Z)); im[e < .3] = CLOTH['plum'][3]; im[(np.abs(e - .3) < .04)] = GOLD[4]; return lit(im, P, .3)
    q.quad((-4, 1.02, -4), (8, 1.02, -4), (8, 1.02, 4), (-4, 1.02, 4), floor_, 15, both=False, px=22, grow=0)
    jam = cloth(['plum'], 9, 6, 0, seam=False)
    for z in (-1.98, 1.98): A_, E = ((-3.96, z), (-5.02, z)); A_, E = (A_, E) if z < 0 else (E, A_); q.quad((A_[0], 4, z), (E[0], 4, z), (E[0], 1, z), (A_[0], 1, z), lambda s, t, P: lit(jam(P[..., 0], P[..., 1], P), P, .2), 15, both=False, px=20, grow=0)
    q.quad((-3.96, 3.97, -2), (-5.02, 3.97, -2), (-5.02, 3.97, 2), (-3.96, 3.97, 2), lambda s, t, P: lit(jam(P[..., 2], P[..., 0], P), P, .2), 15, both=False, px=20, grow=0)
    place(c, q, .5, 4.4, 2.6, 1.2, 15, 0)
    q = Big('columns'); [solomonic(q, 4.35, z, 2.02, 5.4) for z in (-2.45, 2.45)]
    for z in (-2.45, 2.45): q.quad((4.3, 7.0, z + .5), (4.3, 7.0, z - .5), (4.3, 6.1, z - .5), (4.3, 6.1, z + .5), spark('ffe27a'), 15, px=26, grow=0)
    q.rope((3.6, 5.6, -2.45), (3.6, 5.6, 2.45), .5, .07, 'crimson', 8); place(c, q, 4.4, 4.6, 0, 1., 13, 0)
    b = Big('chest'); chest_(b); b.done(); c.prop(2.35, 1.5, 0, 'gyp_chest', Big.ALL['gyp_chest'] * 1.15, 90, extra='{view_range:1.2f,brightness:{sky:0,block:13}}'); pa.put(c, 2.35, 2.02, 0, 'ice_block', 90, 1.31, extra='{brightness:{sky:15,block:15},view_range:1.4f}')
    c.fill(1, 2, -2, 3, 3, 1, 'barrier'); c.click(2.35, 1.7, 0, 'mac_ice', 3.5, 2.6)
    b = Big('icelight'); V = []; k = 0; EYE = np.array([-3.4, 2.64, -.9]) - O; EYE /= np.linalg.norm(EYE)          # no ray into the eyes of whoever arrives
    while len(V) < 96:                                                           # coloured stars, and most of the rays that made them: directions kept apart from each other
        k += 1; a = TAU * rnd('ra', k); h = -.5 + 1.45 * rnd('rh', k); v = np.array([math.cos(a) * math.sqrt(max(0, 1 - h * h)), h, math.sin(a) * math.sqrt(max(0, 1 - h * h))]) if abs(h) < 1 else np.array([0, 1., 0])
        if k < 3000 and any(v @ q > .984 for q in V): continue
        V.append(v)
    for k, v in enumerate(V):
        t, U, W = hit_(v); P = O + v * (t - .05); col = STARS[k * 5 % len(STARS)]; q0, q1 = np.minimum((LID[0] - O) / v, (LID[1] - O) / v).max(), np.maximum((LID[0] - O) / v, (LID[1] - O) / v).min()
        out = min(1.3 / (abs(v[0]) + 1e-9), 1.74 / (abs(v[2]) + 1e-9))                       # distance at which the ray leaves over the rim of the chest
        if v[1] * out < -.22 or (q0 < q1 and 0 < q1 and q0 < t) or (-.2 < P[0] < 5.2 and abs(P[2]) < 3.2 and P[1] < 1.6): continue
        if any((lambda lo, hi: lo < hi and hi > 0 and lo < t)(np.minimum((np.array([x - r, y, z - r]) - O) / v, (np.array([x + r, y + hh, z + r]) - O) / v).max(), np.maximum((np.array([x - r, y, z - r]) - O) / v, (np.array([x + r, y + hh, z + r]) - O) / v).min()) for x, y, z, r, hh in CROWD): continue
        e = .13 + .27 * rnd('e', k) ** 1.7; b.quad(P - U * e + W * e, P + U * e + W * e, P + U * e - W * e, P - U * e - W * e, spark(col), 15, px=26, grow=0)
        if k % 4 and v @ EYE < .93: beam(b, O + v * 1.1, P, .02 + .015 * rnd('w', k), .03 + .045 * rnd('w2', k), col, 105, 15, 2)
    place(c, b, 2.35, 5.2, 0, 1.2, 15, 10)
    [c.set(x, y, z, f'light[level={l}]') for x, y, z, l in ((-1, 3, 0, 14), (1, 4, 2, 14), (1, 5, -2, 14), (-3, 2, -2, 11), (-3, 2, 2, 11), (6, 2, 0, 10), (3, 5, 0, 14)) if c.is_air(x, y, z)]
    who = (('jose_arcadio_young', -86, {}), ('child_boy', -100, {}), ('child_boy', -118, dict(hat='straw')), ('gypsy_giant', 78, {}))
    for (x, y, z, *_), (i, yw, kw) in zip(CROWD, who): people.put(c, x, y if y > 1 else 1.02, z, i, yaw=yw, hand=False, **kw)
    g = Big('ankle'); g.rope((1.05, 1.66, -2.4), (-.1, 1.12, -3.4), .12, .07, 'iron', 7); g.bar((-.1, 1, -3.4), (-.1, 1.75, -3.4), .18, 'iron'); g.bar((.85, 1.63, -2.5), (1.2, 1.63, -2.5), (.32, .1), 'iron'); place(c, g, .4, 1.9, -3.2)
    say(c, -2, 2, 3, ['金刚石', '特大号 会出汗', '请勿议价'], 'north', 'dark_oak', 'yellow'); say(c, -2, 2, -4, ['摸一下五里亚尔', '手会疼', '疼就对了'], 'south', 'dark_oak', 'yellow')
    c.w.mark('gypsy_ice', *[float(v) for v in c.ptc(-3.4, 1.02, -.9)], yaw=278, pitch=-6, title='冰', line='三十里亚尔进门。摸一下，再加五个。')
    c.w.sound_spot(*c.ptc(2.35, 2, 0), 'event.ice_crackle', 260, 9, .8); c.w.emit(*c.ptc(2.35, 4.2, 0), 'snowflake', (.6, .15, 1.1), .008, 1, 6, 20); c.w.emit(*c.ptc(.9, 2.7, 0), 'white_smoke', (.1, .1, 1.1), .004, 1, 11, 16); c.w.emit(*c.ptc(0, 5, 0), 'end_rod', (2.4, 1.6, 2.4), 0, 1, 14, 20)


def vault_(P, f):
    """The night over Jerusalem as far as the cloth allows: stars, and some of them joined with gold thread."""
    X, Z = P[..., 0], P[..., 2]; im = f(Z + 20, X + 30, P)
    A = [(-3.2, -2.6), (-2.2, -1.2), (-.9, -1.9), (-1.2, .3), (.3, 1.1), (1.1, 2.6), (-2.6, 2.3), (-1.6, 3.2), (1.5, -.6), (2.4, -2.2), (3.6, -1.1), (3.1, .9), (4.6, 2.1), (.6, -3.1)]
    for a, b in ((0, 1), (1, 2), (1, 3), (3, 4), (4, 5), (6, 7), (4, 6), (8, 9), (9, 10), (10, 11), (11, 12), (2, 13), (8, 4)):
        (x0, z0), (x1, z1) = A[a], A[b]; u = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); im[(np.hypot(X - x0 - u * (x1 - x0), Z - z0 - u * (z1 - z0)) < .035) & (np.mod(u * 14, 1) < .7)] = GOLD[3]
    for x, z in A: im[(np.abs(X - x) + np.abs(Z - z) < .2) | ((np.abs(X - x) < .04) & (np.abs(Z - z) < .4)) | ((np.abs(Z - z) < .04) & (np.abs(X - x) < .4))] = GOLD[5]
    return im


def _round(X, Z, cx, cz, rx, rz): return np.hypot((X - cx) / rx, (Z - cz) / rz), np.degrees(np.arctan2(Z - cz, X - cx)) % 360


def _wool(ramp, X, Z, lift=0.): return tone(ramp, 3. + lift + 1.1 * (noise(X * 3, 0 * X, Z * 11, 1., 3) - .5) + .5 * (np.floor(Z * 26) % 2 - .5))


def floor_opera(s, t, P):
    """Oval, with a line of music running round the edge."""
    X, Z = P[..., 0], P[..., 2]; r, a = _round(X, Z, .5, 1.95, 4.05, 2.85); im = _wool('crimson', X, Z); q = np.cos(np.radians(a * 8)); im[(r < .62) & (r > .16) & (r < .4 + .2 * q)] = _wool('coral', X, Z)[(r < .62) & (r > .16) & (r < .4 + .2 * q)]; im[np.abs(r - .4 - .2 * q) < .016] = GOLD[4]; im[r < .15] = _wool('mustard', X, Z)[r < .15]; im[r < .06] = CLOTH['crimson'][2]
    band = (r > .7) & (r < .9); im[band] = _wool('linen', X, Z, .6)[band]; st = band & (np.mod((r - .73) / .036, 1) < .3) & (r < .875); im[st] = CLOTH['walnut'][3]
    for k in range(22): b = 360 / 22 * k + 5 * rnd('n', k); q_ = .75 + .1 * rnd('m', k); u, v = X - .5 - 4.05 * q_ * math.cos(math.radians(b)), Z - 1.95 - 2.85 * q_ * math.sin(math.radians(b)); im[(np.hypot(u, v * 1.3) < .1) | ((np.abs(u - .085) < .025) & (v < 0) & (v > -.38))] = CLOTH['black'][2]
    im[(np.abs(r - .69) < .014) | (np.abs(r - .905) < .014)] = GOLD[4]; e = r > .92; im[e] = np.where((np.mod(a, 7.5) < 3.75)[..., None], _wool('green', X, Z), _wool('mustard', X, Z))[e]; im[r > 1] = 0; return im


def floor_fortune(s, t, P):
    """The wheel of the twelve houses, read backwards."""
    X, Z = P[..., 0], P[..., 2]; r, a = _round(X, Z, .5, .5, 2.45, 2.45); k = np.floor(a / 30).astype(int); im = np.where((k % 2 == 0)[..., None], _wool('night', X, Z), _wool('plum', X, Z)); d = np.mod(a, 30) - 15; w = r * 2.45
    im[(np.abs(d) * w * .01745 < .05 * (k % 3 != 1)) & (np.abs(w - 1.75) < .24)] = GOLD[4]; im[(np.abs(w - 1.75) < .05) & (np.abs(d) * w * .01745 < .2)] = GOLD[4]; im[(np.hypot(d * w * .01745, w - 1.3) < .1 + .02 * (k % 3))] = CLOTH['sky'][4]; im[(np.hypot(d * w * .01745 - .06, w - 1.3) < .085) & (k % 2 == 1)] = CLOTH['plum'][3]
    im[(np.abs(np.mod(a + 15, 30) - 15) * w * .01745 < .02) & (w > .95)] = GOLD[3]
    for q in (.95, 2.05, 2.38): im[np.abs(w - q) < .025] = GOLD[4]
    im[(w > 2.05) & (w < 2.36) & (np.mod(a, 6) < 1)] = GOLD[5]; m = w < .93; im[m] = _wool('mustard', X, Z)[m]; im[(np.hypot(X - .5, Z - .5) < .7) & (np.hypot(X - .2, Z - .35) > .62)] = CLOTH['night'][2]; im[r > 1] = 0; return im


def floor_memory(s, t, P):
    """A rose carpet that has sat under the machine too long: round the chair it no longer knows its own pattern."""
    X, Z = P[..., 0], P[..., 2]; r, a = _round(X, Z, .5, .5, 3.35, 3.35); im = _wool('linen', X, Z, .3); u, v = np.mod(X * 1.1 + .5 * (np.floor(Z * 1.1) % 2), 1) - .5, np.mod(Z * 1.1, 1) - .5; f = np.hypot(u, v); im[f < .3] = _wool('leaf', X, Z)[f < .3]; im[f < .25] = _wool('pink', X, Z)[f < .25]; im[(f < .16) & (np.sin(np.arctan2(v, u) * 5 + f * 20) > 0)] = CLOTH['crimson'][4]; im[f < .05] = GOLD[4]
    e = r > .84; im[e] = np.where((np.mod(a, 12) < 6)[..., None], _wool('plum', X, Z), _wool('pink', X, Z))[e]; im[(np.abs(r - .84) < .012) | (np.abs(r - .965) < .012)] = GOLD[4]; g = np.clip(1.35 - np.hypot(X - .5, (Z + .1) * .9) / 1.65 + .7 * (noise(X * 2.2, 0 * X, Z * 2.2, 1., 6) - .5), 0, 1); plain = _wool('linen', X, Z, .9); im = np.where((g > (.35 + .3 * ((np.floor(X * 26) + np.floor(Z * 26)) % 2)))[..., None], plain, im); im[r > 1] = 0; return im


def floor_telescope(s, t, P):
    """The sky, laid out flat so that one can walk to the planets."""
    X, Z = P[..., 0], P[..., 2]; r, a = _round(X, Z, .5, .5, 3.4, 3.4); w = r * 3.4; im = _wool('night', X, Z); im[spots(X, Z, .7, 5)] = CLOTH['sky'][5]
    for q in (.95, 1.55, 2.2, 2.75): im[(np.abs(w - q) < .022) & (np.mod(a * q, 9) < 6)] = GOLD[4]
    for q, b, z_, m in ((.95, 40, .14, 'orange'), (1.55, 200, .2, 'sky'), (2.2, 115, .3, 'coral'), (2.75, 310, .22, 'leaf'), (2.75, 165, .15, 'pink')):
        u, v = X - .5 - q * math.cos(math.radians(b)), Z - .5 - q * math.sin(math.radians(b)); d = np.hypot(u, v); im[d < z_] = _wool(m, X, Z, .6)[d < z_]; im[(d < z_) & (u - v > z_ * .7)] = CLOTH[m][2]; im[np.abs(d - z_ * 1.35) < .015] = GOLD[5]
    c_ = np.abs(np.mod(a, 45) - 22.5) - 22.5; im[(w < .62) & (np.abs(c_) * w * .01745 < .16 * (1 - w / .62))] = GOLD[5]; im[w < .17] = CLOTH['orange'][5]; e = r > .9; im[e] = _wool('blue', X, Z)[e]; im[e & (np.mod(a, 10) < 1.2)] = GOLD[4]; im[(np.abs(r - .9) < .01) | (np.abs(r - .985) < .012)] = GOLD[4]; im[r > 1] = 0; return im


def floor_backstage(s, t, P):
    """Roses, worn through where she walks up and down before the second show."""
    X, Z = P[..., 0], P[..., 2]; im = _wool('plum', X, Z); u, v = np.mod(X * .9, 1) - .5, np.mod(Z * .9 + .5 * (np.floor(X * .9) % 2), 1) - .5; f = np.hypot(u, v); im[(f < .34) & (np.cos(np.arctan2(v, u) * 5) > -.2)] = _wool('leaf', X, Z)[(f < .34) & (np.cos(np.arctan2(v, u) * 5) > -.2)]; im[f < .24] = _wool('coral', X, Z)[f < .24]; im[(f < .15) & (np.sin(np.arctan2(v, u) * 3 + f * 30) > 0)] = CLOTH['crimson'][5]
    e = np.minimum(np.minimum(X + 4, 5 - X), np.minimum(Z + 8, -5 - Z)); im[e < .28] = _wool('mustard', X, Z)[e < .28]; im[(np.abs(e - .28) < .03)] = CLOTH['black'][2]; w_ = np.abs(Z + 5.9 + .15 * np.sin(X * 2)) + .5 * (noise(X * 2.5, 0 * X, Z * 2.5, 1., 9) - .5) < .22; im[w_] = _wool('dirty', X, Z)[w_]; return im


def straw_on(rx0, rz0, rx1, rz1, n=1.6, key=0, path=None):
    """Loose straw and sawdust over trodden earth: strokes here, thicker heaps there, clear ground between."""
    def f(s, t, P):
        X, Z = P[..., 0], P[..., 2]; im = np.zeros(X.shape + (4,), np.uint8); g = noise(X * 1.1, 0 * X, Z * 1.1, 1., 40 + key); f2 = noise(X * 9, 0 * X, Z * 9, 1., 41); dust = (g > .52) & (f2 > .56 - .5 * (g - .52)); im[dust] = tone('pine', 2.6 + 2 * f2)[dust]
        for k in range(int(n * (rx1 - rx0) * (rz1 - rz0) * 3)):
            x, z, a = rx0 + (rx1 - rx0) * rnd(key, 'x', k), rz0 + (rz1 - rz0) * rnd(key, 'z', k), 3.14 * rnd(key, 'a', k); u, v = (X - x) * math.cos(a) + (Z - z) * math.sin(a), -(X - x) * math.sin(a) + (Z - z) * math.cos(a); im[(np.abs(u) < .1 + .16 * rnd(key, 'l', k)) & (np.abs(v) < .022)] = CLOTH['straw'][2 + k % 4]
        if path is not None: im[path(X, Z)] = 0
        return im
    return f


FLOORS = dict(opera=floor_opera, fortune=floor_fortune, memory=floor_memory, telescope=floor_telescope, backstage=floor_backstage)


def rug(c, name, x0, z0, x1, z1, paint, y=1.02, px=26, at=None, view=.9, light=0):
    """A painted floor cloth, one flat piece.  paint(s, t, P) -> RGBA; clear dots let the ground show."""
    b = Big('rug_' + name); b.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), paint, light, both=False, px=px, grow=0); place(c, b, *(at or ((x0 + x1) / 2, y + 1.2, (z0 + z1) / 2)), view)


def chest_(b):
    """Pirate chest without fear of size: 3 x 2.2 m, its lid thrown back to the north."""
    W, D, H = 1.5, 1.12, .92
    im = boards(48, 17, 'oak', 5, 6, lift=-.6); iron = CLOTH['iron']
    for x in (0, 1, 2, 14, 15, 32, 33, 45, 46, 47): im[:, x] = iron[3 + x % 2]
    im[0:2] = iron[4]; im[-2:] = iron[2]; im[4:12, 21:27] = CLOTH['brass'][4]; im[5:11, 22:26] = CLOTH['brass'][2]; im[6:10, 23:25] = pb.rgba('100a08')
    for x in (1, 14, 33, 46): im[4::5, x] = CLOTH['brass'][5]
    sd = boards(36, 17, 'oak', 6, 6, lift=-.6); sd[:, :3] = iron[3]; sd[:, -3:] = iron[3]; sd[0:2] = iron[4]; sd[-2:] = iron[2]; sd[7:9, 12:24] = CLOTH['straw'][3]
    for a, e, p in (((-W, D), (W, D), im), ((W, -D), (-W, -D), im), ((W, D), (W, -D), sd), ((-W, -D), (-W, D), sd)): b.quad((a[0], H, a[1]), (e[0], H, e[1]), (e[0], 0, e[1]), (a[0], 0, a[1]), pic(p), grow=0, both=False)
    red = cloth(['crimson'], 9, 3, 0, seam=False); q = .1
    for a, e in (((W - q, D - q), (-W + q, D - q)), ((-W + q, -D + q), (W - q, -D + q)), ((W - q, -D + q), (W - q, D - q)), ((-W + q, D - q), (-W + q, -D + q))): b.quad((a[0], H, a[1]), (e[0], H, e[1]), (e[0], .1, e[1]), (a[0], .1, a[1]), lambda s, t, P: red(s * 3, t, P), grow=0, both=False)
    for a, e in (((-W, D - .05), (W, D - .05)), ((-W, -D + .05), (W, -D + .05)), ((W - .05, -D), (W - .05, D)), ((-W + .05, -D), (-W + .05, D))): b.bar((a[0], H + .02, a[1]), (e[0], H + .02, e[1]), (.14, .07), 'iron')
    b.quad((-W + q, .7, -D + q), (W - q, .7, -D + q), (W - q, .7, D - q), (-W + q, .7, D - q), lambda s, t, P: tone('straw', 3 + 2 * (noise(s * 20, t * 5, 1, 1., 3) - .5)), grow=0)
    for k in range(26): a, u = 6.28 * rnd('cs', k), rnd('cu', k); p = np.array([(-W + .15) + (2 * W - .3) * u, .72, (D - .16) * (1 if k % 2 else -1)]); b.bar(p, p + [.3 * math.cos(a), .06 + .16 * rnd('ch', k), .12 * math.sin(a)], (.03, .02), 'straw')
    # lid: half barrel, leaning back
    n = 5; ang = 1.92; R = D; o = np.array([0, H + .04, -D]); ca, sa = math.cos(ang), math.sin(ang)
    def L(x, u, h):                                                              # u from the hinge outwards, h above the closed lid's plane
        return np.array([x, o[1] + u * sa + h * ca, o[2] + u * ca - h * sa])
    P = [(D - D * math.cos(k * math.pi / n), .62 * math.sin(k * math.pi / n)) for k in range(n + 1)]; lid = boards(48, 12, 'oak', 9, 6, lift=-.5)
    for x in (0, 1, 2, 14, 15, 32, 33, 45, 46, 47): lid[:, x] = iron[3 + x % 2]
    for (u0, h0), (u1, h1) in zip(P, P[1:]): b.quad(L(W, u0, h0), L(-W, u0, h0), L(-W, u1, h1), L(W, u1, h1), pic(lid), grow=0, both=False); b.quad(L(-W + .08, u0, h0 - .08), L(W - .08, u0, h0 - .08), L(W - .08, u1, h1 - .08), L(-W + .08, u1, h1 - .08), lambda s, t, P_: red(s * 3, t * .6, P_), grow=0, both=False)
    for x in (-W, W):
        for (u0, h0), (u1, h1) in zip(P, P[1:]): b.quad(L(x, u0, h0), L(x, u1, h1), L(x, u1, 0), L(x, u0, 0), lambda s, t, P_: tone('oak', 2.2 + 1.2 * (noise(P_[..., 1] * 3, P_[..., 2] * 9, 1, 1., 5) - .5)), px=32, grow=.3)
    for (u, h) in ((0, 0), (2 * D, 0)): b.bar(L(-W, u, h), L(W, u, h), .1, 'iron')
    for sg in (-1, 1): b.rope(L(sg * (W - .1), 1.2, 0), (sg * (W - .1), H, .2), .06, .05, 'iron', 3)
    for sg in (-1, 1): b.bar((sg * W + sg * .05, .62, -.32), (sg * W + sg * .05, .62, .32), .1, 'iron')


def den(c, T):
    """Where the giant lives: a bed for two, a cup for a doll, a week of nose rings."""
    cells = [(x, z) for x, z in T.inside if (x, z) not in T.wallc and -7 <= x <= -1 and -8 <= z <= -6]; 
    def patch(s, t, P):                                                          # a floor of old tent cloth, one square for every town
        X, Z = P[..., 0] + 20, P[..., 2] + 20; a, b = np.floor(X / .6).astype(int), np.floor(Z / .6).astype(int); k = (_h(a, b, a * 0, 41) * 6).astype(int); pal = np.stack([CLOTH[q] for q in ('crimson', 'mustard', 'plum', 'leather', 'teal', 'linen')]); v = 2.7 + 1.2 * (noise(X * 6, 0 * X, Z * 6, 1., 3) - .5); u, w = np.mod(X, .6), np.mod(Z, .6)
        im = pal[k, np.clip(np.rint(v), 0, 6).astype(int)]; im[((u < .045) & (np.mod(w, .15) < .09)) | ((w < .045) & (np.mod(u, .15) < .09))] = CLOTH['linen'][5]; dot = np.hypot(u - .3, w - .3) < .1; im[dot & (_h(a, b, a * 0, 42) > .6)] = GOLD[4]; return im
    rug(c, 'den', -7, -8, 0, -5, patch)
    for x in (-5, -4, -3): c.set(x, 1, -8, 'hay_block[axis=x]')
    for x in (-5, -4, -3): c.set(x, 2, -8, 'red_carpet' if x > -5 else 'white_carpet')
    bit(c, -4.6, 2.02, -7.5, 'white_wool', (.7, .22, .7)); bit(c, -3.1, 1.95, -7.42, 'orange_wool', (1.7, .16, .95), 4); bit(c, -2.0, 1.02, -7.1, 'red_wool', (.5, .1, .8), 12)
    for k in range(7): put(c, -5.3 + k * .54, 2.95, -7.9, 'ring', 0, 1.25)
    bit(c, -3.7, 3.62, -7.95, 'spruce_planks', (3.8, .09, .1)); c.text(-3.7, 3.72, -7.9, '一   二   三   四   五   六   日', .55, 0, color='#dec189', extra='{view_range:.35f}')
    put(c, -4.4, 1.06, -5.9, 'barbell', 6); c.set(-1, 1, -8, 'water_cauldron[level=3]'); put(c, -.6, 1.6, -7.4, 'ladle', 30, 1.6)
    F.side_table(c, -6, 1, -6, 'east', 'spruce', 'crate'); pa.put(c, -5.5, 2.02, -5.6, 'coffee_cup', 40); item(c, -5.62, 2.04, -5.3, 'cookie', .3, 20, True); light(c, -6, 2, -6, 8); pb.put(c, -5.75, 2.0, -5.25, 'candlestick')
    F.embroidery(c, -2, 1, -7, 'south')
    d = Big('den_in'); i = pb.canvas(40, 50, '5e1d52', 255); pb.poly(i, [(6, 50), (12, 34), (28, 34), (34, 50)], '235636'); pb.disc(i, 20, 23, 9, 11, 'dca883'); pb.disc(i, 20, 13, 10, 6, '34241f'); [pb.disc(i, x, 21, 1.4, 1.2, '21161a') for x in (16, 24)]; pb.line(i, 16, 29, 24, 29, 'a82429'); [pb.line(i, *q, 'cf7a47') for q in ((18, 25, 17, 27), (17, 27, 20, 29), (20, 29, 23, 27), (23, 27, 22, 25))]; frame_(i, 'gold', 2)          # mother
    d.quad((-6.97, 3.5, -6.2), (-6.97, 3.5, -7.0), (-6.97, 2.5, -7.0), (-6.97, 2.5, -6.2), pic(i), px=50, grow=0)
    sh = cloth(['linen', 'sky'], .22, 5, .2, ('mustard',), seam=False); d.rope((-6.9, 3.6, -5.3), (-.6, 3.6, -5.3), .1, .03)          # his Sunday shirt, one of him in width
    d.quad((-4.9, 3.5, -5.28), (-3.1, 3.5, -5.28), (-3.2, 1.75, -5.22), (-4.8, 1.75, -5.22), lambda s, t, P: sh(s * 1.8, t * 1.8, P), grow=0)
    for sg in (-1, 1): x = -4 + sg * .9; d.quad((x - .02 if sg > 0 else x - .75, 3.5 if sg > 0 else 3.42, -5.28), (x + .75 if sg > 0 else x + .02, 3.42 if sg > 0 else 3.5, -5.28), (x + .72 if sg > 0 else x, 2.9, -5.25), (x if sg > 0 else x - .72, 2.9, -5.25), lambda s, t, P: sh(s * .8, t * .6, P), grow=0)
    d.quad((-2.5, 3.5, -5.27), (-2.05, 3.5, -5.27), (-2.05, 2.75, -5.25), (-2.5, 2.75, -5.25), lambda s, t, P: cloth(['crimson'], 9, 3, .3, ('mustard',), seam=False)(s * .5, t * .8, P), grow=0); place(c, d, -4, 2.8, -5.8, .6)
    pa.put(c, -2.75, 2.12, -7.35, 'toy_bear_clock', yaw=20, scale=.3); say(c, 1, 3, -7, ['巨人在家', '请低头', '（他也低）'], 'east', 'dark_oak')
    c.lectern(-1, 1, -6, 'north', '看门日记', '巨人', ['三月一日\n\n又有人问我是不是真的。\n我说是。\n他们摸的还是冰。', '三月二日\n\n铜环松了。\n隔壁的铁匠不敢量我的鼻子，用眼睛估的。', '三月三日\n\n一个孩子摸了冰，马上缩手，说烫。\n三十年来头一个说对的。', '三月四日\n\n绣完了第二朵玫瑰。\n针太小，我用两根指甲捏着。\n\n别告诉别人。'])
    sailcloth(c, 'den', -7, 0, ['leather', 'rust2', 'mustard'], 6)
    hang(c, -3, 4, -7, 'lantern', 1)


def sailcloth(c, name, x0, x1, cols, seed):
    """Low ceiling of old sails over the rooms behind the chamber."""
    b = Big('sail_' + name); f = cloth(cols, .9, seed, .2, ('mustard', 'teal'), .3, 1.3); Z = [-8, -7, -6, -5.02]; Y = [3.94, 3.86, 3.8, 3.94]
    for (z0, y0), (z1, y1) in zip(zip(Z, Y), zip(Z[1:], Y[1:])): b.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z1), (x1, y1, z1), lambda s, t, P: f(P[..., 0] + 20, P[..., 2] + 12, P), both=False)
    for x in np.linspace(x0 + .8, x1 - .8, 4): b.bar((x, 3.76, -8), (x, 3.76, -5.02), .09, 'oak')
    place(c, b, (x0 + x1) / 2, 2.6, -6.5, .7)


def melt_shop(c, T):
    """Behind the curtain: how one keeps the largest diamond in the world from running away."""
    cells = [(x, z) for x, z in T.inside if (x, z) not in T.wallc and 1 <= x <= 7 and -8 <= z <= -6]
    for x, z in cells: rnd('sd', x, z) < .45 and c.is_air(x, 1, z) and c.set(x, 0, z, 'smooth_sandstone')
    for k, (x, l) in enumerate(((1, 3), (2, 2), (3, 2), (4, 1), (5, 1))): c.set(x, 1, -8, f'water_cauldron[level={l}]')
    for x, t in ((1, '昨天的'), (2, '前天的'), (3, '上礼拜'), (4, '上个月'), (5, '第一块')): say(c, x, 2, -8, ['', t, '金刚石', ''], 'south', 'birch', 'blue')
    w = c.w; w.goldfish(*c.ptc(5.5, 1.62, -7.5), yaw=30)                              # the hidden one: at the bottom of the first miracle
    c.set(7, 1, -6, 'barrel[facing=up]'); c.set(7, 2, -6, 'snow[layers=3]'); item(c, 7.4, 2.6, -5.5, 'iron_axe', .7, 30); put(c, 5.0, 1.02, -5.6, 'tongs', 0, 1.3, 90)
    F.table(c, 3, 1, -6, 'north', 2, 1, 'spruce', 'trestle'); item(c, 3.0, 2.1, -5.6, 'ice', .28, 15); item(c, 3.42, 2.08, -5.35, 'ice', .18, 50); item(c, 3.7, 2.08, -5.6, 'ice', .12, 70); [item(c, 4.0 + .12 * k, 2.09, -5.7 + .1 * k, 'amethyst_shard', .22, 40 * k, True) for k in range(3)]; pb.put(c, 2.4, 2.06, -5.4, 'candlestick'); light(c, 2, 2, -6, 9)
    q = Big('sled'); im = boards(30, 12, 'oak', 3, 6); [q.bar((x, 1.12, -7.35), (x, 1.12, -6.25), .09, 'iron') for x in (6.05, 6.95)]       # tomorrow's miracle, under its blanket
    q.quad((5.95, 1.25, -7.35), (7.05, 1.25, -7.35), (7.05, 1.25, -6.25), (5.95, 1.25, -6.25), pic(im), grow=0); bl_ = cloth(['grey', 'sky'], .35, 5, .1, seam=False)
    for a, e in (((6.0, -7.3), (7.0, -7.3)), ((7.0, -7.3), (7.0, -6.6)), ((7.0, -6.6), (6.0, -6.6)), ((6.0, -6.6), (6.0, -7.3))): q.quad((e[0], 2.0, e[1]), (a[0], 2.0, a[1]), (a[0] * 1.02 - .13, 1.45, a[1]), (e[0] * 1.02 - .13, 1.4, e[1]), lambda s, t, P: bl_(s * 1., t * .6, P))
    q.quad((6.0, 2.0, -7.3), (7.0, 2.0, -7.3), (7.0, 2.0, -6.6), (6.0, 2.0, -6.6), lambda s, t, P: bl_(s, t * .7, P)); place(c, q, 6.5, 2.4, -6.2, .5); pa.put(c, 6.5, 1.27, -6.75, 'ice_block', yaw=0, scale=.42, extra='{view_range:.6f}')
    i = boards(44, 62, 'pine', 3, 11, 'y'); frame_(i, 'walnut', 1)                # how tall it was in every town
    for y, t in ((18, 'RIOHACHA'), (32, 'LA CIÉNAGA'), (45, 'PUEBLO 6'), (57, 'MACONDO')): i[y, 3:41] = pb.rgba('a82429'); pb.latin(i, None, y - 1, t, '3b2516', 'mini', 1)
    qh = Big('chart'); es.picture('gyp_chart', '里奥阿查 沼泽边 第六村 马孔多'); qh.quad((7.96, 3.45, -6.98), (7.96, 3.45, -5.78), (7.96, 1.75, -5.78), (7.96, 1.75, -6.98), pic(i), px=36, grow=0); place(c, qh, 7.6, 2.7, -6.4, .5)
    b_ = Big('saw'); b_.bar((2.2, 2.55, -5.05), (3.9, 2.35, -5.05), (.02, .16), 'steel', up=(0, 1, 0)); b_.bar((3.85, 2.5, -5.06), (4.15, 2.2, -5.06), .07, 'oak'); b_.rope((4.6, 3.0, -5.1), (4.6, 2.1, -5.1), 0, .05, 'iron'); b_.bar((4.45, 2.1, -5.1), (4.75, 2.1, -5.1), .05, 'iron'); place(c, b_, 3.4, 2.5, -5.4, .5)
    for k in range(3): bit(c, 1.5, 1.02 + .3 * k, -5.5, ('gray_wool', 'white_wool', 'brown_wool')[k], (.85 - .05 * k, .28, .8), 6 * k)
    say(c, 1, 3, -6, ['针：手工放', '每块一千根', '少一根都不闪'], 'north', 'spruce') if not c.is_air(1, 3, -5) else None; say(c, 4, 3, -6, ['别让国王知道', '它在变小'], 'north', 'spruce')
    sailcloth(c, 'shop', 1, 8, ['sky', 'linen', 'grey'], 9); hang(c, 4, 4, -7, 'lantern', 1); w.emit(*c.ptc(3, 1.9, -7.5), 'dripping_water', (1.6, .1, .1), 0, 1, 25, 12)


# ------------------------------------------------------------------ 2  the inventor
def inventor(w):
    c, T = pitch(w, 'inventor', 177, -70, 1, round_foot(6.6, 12), ['orange', 'brown'], ['rust2', 'mustard', 'rust2', 'linen'], ('teal', 'crimson', 'green'), wall=3.6, top=11.2, stripe=1.77, seed=11, patches=.2,
                 porch=((0, 1.3, 2.3), (4.75, 4.45, 4.1), 2.3, ['linen', 'teal'], ['teal', 'mustard']), val=('teal', 'linen'), flag=('teal', 'mustard'), curtain='rust2')
    fl = free(T); T.lining(c, ['mustard', 'rust2', 'mustard', 'linen'], seed=5, frieze=('teal', 'linen'), patches=.12); T.paper(c, ('mustard', 'leather', 'teal', .8, 'gear'), 'leather', 'teal')
    for x, z in fl: c.set(x, 0, z, 'spruce_planks' if x * x + z * z < 9 else 'oak_planks' if x * x + z * z < 14 and rnd('fl', x, z) < .5 else pick(('packed_mud', 'coarse_dirt', 'packed_mud'), 'st', x // 2, z // 2))
    rug(c, 'inventor', -5, -5, 6, 6, straw_on(-5, -5, 6, 6, .9, 7, lambda X, Z: np.hypot(X - .5, Z - .5) < 3), at=(-1.5, 2.4, 2.5), y=1.012); ornithopter(c)
    F.rug(c, -2, -4, 2, -1, 1, 'persian'); F.rug(c, -1, 2, 1, 5, 1, 'wayuu')
    c.fill(0, 1, 0, 0, T.roof[(0, 0)] - 1, 0, 'spruce_fence')                      # the pole with the lamp of the public tent
    c.set(0, 4, 1, 'spruce_fence'); c.set(0, 3, 1, 'lantern[hanging=true]'); c.set(-1, 5, 0, 'spruce_fence'); c.set(-1, 4, 0, 'lantern[hanging=true]')
    # bed and the game beside it
    F.bed_simple(c, 1, 1, -5, 'south', 'white', 'purple', 'spruce'); F.trunk(c, 2, 1, -4, 'south', 'chest', ['{Slot:4b,id:"minecraft:feather",count:12}', '{Slot:11b,id:"minecraft:clock",count:1}', '{Slot:15b,id:"minecraft:paper",count:3}'])
    F.table_low(c, -1, 1, -3, 'south', 2, 'spruce'); put(c, -.75, 1.57, -2.55, 'dice', 20); put(c, .2, 1.57, -2.3, 'dice', 70, .8); pb.put(c, -.1, 1.57, -2.75, 'money_bundle', 15, .13); [item(c, -.3 + .13 * k, 1.58 + .02 * (k % 2), -2.2 - .1 * (k % 3), 'gold_nugget', .2, 60 * k, True) for k in range(5)]
    bit(c, .62, 1.57, -2.75, 'glass', (.13, .3, .13)); bit(c, .62, 1.57, -2.75, 'brown_stained_glass', (.11, .2, .11))
    seat(c, -1.7, 1.42, -2.4, 'gypsy_man_c', -90, hat='straw'); bit(c, -1.7, 1, -2.4, 'barrel', (.62, .42, .62)); seat(c, 1.75, 1.42, -2.6, 'gypsy_man_d', 90); bit(c, 1.75, 1, -2.6, 'spruce_log', (.55, .42, .55)); bit(c, .1, 1.02, -1.15, 'red_wool', (.8, .18, .8), 20)
    say(c, -1, 3, -5, ['点子朝上', '算我的', '点子朝下', '算你的'], 'south', 'spruce')
    # machine that sews on buttons and brings the fever down
    F.table(c, 4, 1, 0, 'west', 2, 1, 'dark_oak', 'plain'); put(c, 4.4, 2.05, .9, 'machine', 90, .6); F.chair(c, 3, 1, 2, 'east', 'ladder'); bit(c, 3.55, 1.55, 2.5, 'light_blue_wool', (.5, .08, .55), 10); [bit(c, 3.45 + .1 * k, 1.62, 2.35 + .12 * k, 'bone_block', (.06, .03, .06)) for k in range(3)]
    b = Big('invsign'); es.picture('gyp_invsign', '钉扣子 退烧\n一机两用'); i = boards(96, 40, 'walnut', 4, 10); frame_(i, 'gold', 1); pb.latin(i, None, 12, 'PEGA BOTONES', 'fdcf47', 'BOD_B.TTF', 11, '1c0f0c'); pb.latin(i, None, 23, 'BAJA LA FIEBRE', 'fdcf47', 'BOD_B.TTF', 11, '1c0f0c'); pb.latin(i, None, 35, 'DOS EN UNO', '7fe3ff', 'game', 1, '1c0f0c')
    b.quad((5.93, 3.55, -1.0), (5.93, 3.55, 2.0), (5.93, 2.3, 2.0), (5.93, 2.3, -1.0), pic(i), px=32, grow=0); place(c, b, 5.6, 2.9, .5)
    # blueprint: how to fly without telling the ground
    q = pb.canvas(72, 60, '22427d', 255); q[1:-1:8] = pb.rgba('3060a1'); q[:, 1:-1:8] = pb.rgba('3060a1'); L = 'dcecf6'
    for sg in (-1, 1):
        for k in range(5): pb.line(q, 36, 26, 36 + sg * (30 - k * 3), 12 + k * 7, L)
        pb.line(q, 36 + sg * 30, 12, 36 + sg * 18, 40, L)
    pb.disc(q, 36, 17, 4, 4, L); pb.line(q, 36, 21, 36, 40, L); pb.line(q, 36, 40, 31, 50, L); pb.line(q, 36, 40, 41, 50, L); pb.latin(q, None, 10, 'VUELO No. 9', 'ffe98a', 'game', 1); pb.latin(q, None, 59, 'ATERRIZÓ', 'ff9a8a', 'game', 1)
    b = Big('invplan'); es.picture('gyp_invplan', '第九次 落地'); b.quad((-3.97, 3.5, -.99), (-3.97, 3.5, -2.99), (-3.97, 1.835, -2.99), (-3.97, 1.835, -.99), pic(q), px=36, grow=0); place(c, b, -3.6, 2.6, -2.0); b = Big('invwall')
    # perpetual wheel
    wheel(b, -4.6, 2.35, -2.5, .95, 'oak', 12, 12, .1); [b.bar((-4.6, 2.35 + math.cos(a) * .78, -2.5 + math.sin(a) * .78), (-4.6, 2.35 + math.cos(a + .5) * .55, -2.5 + math.sin(a + .5) * .55), .13, 'gold') for a in np.arange(0, 6.2, .785)]; b.bar((-4.95, 1, -2.95), (-4.7, 2.4, -2.5), .1, 'walnut'); b.bar((-4.95, 1, -2.05), (-4.7, 2.4, -2.5), .1, 'walnut')
    for x0, z0, x1, z1, s in ((-3.6, -3.4, 0.5, .5, .6), (3.8, -3.0, .5, .5, .5), (3.6, 3.4, .5, .5, .5)): b.rope((x0, 4.6, z0), (x1, 5.6, z1), s, .04)
    place(c, b, 0.5, 4.4, -.4, .8)
    put(c, -2.6, 2.7, -3.9, 'wings', 35, 1.1); say(c, -5, 2, -1, ['永动轮', '停了会儿', '别碰'], 'east', 'spruce'); F.workbench(c, -5, 1, 1, 'east', 3)
    # failures, sorted
    F.shelf(c, -3, 2, 4, 'north', [('clock', None), None, ('spyglass', None)], 'spruce'); F.shelf(c, 3, 2, 4, 'north', ['shears', 'compass', 'feather'], 'spruce'); say(c, -3, 3, 4, ['隐形钉子', '（在盒子里）', '（不在也是）'], 'north', 'spruce'); say(c, 3, 3, 4, ['左撇子剪刀', '右手专用', '半价'], 'north', 'spruce')
    F.prop(c, 3.2, 1.0, -3.6, 'clock_dancing', .75, 30); pb.put(c, 4.4, 1, -2.4, 'umbrella', 0, .5, extra='{view_range:.6f}'); c.set(4, 1, 3, 'barrel[facing=up]'); put(c, 4.5, 2.0, 3.5, 'bell', 0, 1.1); F.sack(c, -3.6, 1, 2.6, 'closed', .9); c.set(-2, 1, 4, 'barrel[facing=south]')
    [item(c, -4.3 + rnd('p', k) * 2.4, 1.1, 1.2 + rnd('q', k) * 1.8, pick(('paper', 'feather', 'iron_nugget', 'copper_nugget', 'string'), k), .3, k * 77, True) for k in range(9)]
    [light(c, x, 4, z, 7) for x, z in ((4, -2), (-4, 2), (3, 3), (-3, -3))]
    c.lectern(3, 1, -4, 'north', '发明登记簿', '发明家', ['第 41 号：不用马的马车\n结果：不走。\n\n第 42 号：不用车的马\n结果：成了。', '第 57 号：忘记时间的膏药\n贴上以后不记得贴过。\n已售出一贴，或者两贴。', '第 58 号：让钉子隐形的机器\n机器很好。\n钉子一颗也找不到了。', '第 60 号：会自己合上的书\n正文见下页。\n\n（下页粘住了）'])
    w.sound_spot(*c.ptc(4.5, 2, 1), 'event.goldsmith', 420, 8, .5); return c, T


def ornithopter(c):
    """Attempt ten hangs from the tent poles until the weather is right: seven metres of bat wing, a bicycle seat, no landing gear."""
    b = Big('ornithopter'); cl = cloth(['sky', 'linen'], .9, 6, .12, ('crimson', 'mustard'), .4, 1.5); O = np.array([.5, 3.82, 2.5])
    at_ = lambda x, y, z: O + [x, y, z]
    b.bar(at_(0, .1, -1.5), at_(0, 0, 1.5), .13, 'oak'); b.bar(at_(0, .1, -1.5), at_(0, .45, -2.0), .1, 'oak'); b.bar(at_(-.34, -.02, .25), at_(.34, -.02, .25), .08, 'walnut')
    for sg in (-1, 1):
        root = [at_(sg * .08, .1, -1.1), at_(sg * .08, .08, -.2), at_(sg * .08, .05, .7)]; elbow = at_(sg * 1.5, .36, -1.3); tips = [at_(sg * 3.2, -.22, -1.1), at_(sg * 3.0, -.26, .05), at_(sg * 2.25, -.2, .95), at_(sg * 1.2, -.06, 1.35)]
        b.bar(root[0], elbow, .09, 'oak'); b.bar(elbow, tips[0], .075, 'oak'); b.bar(elbow - [0, .06, 0], elbow + [0, .06, 0], .17, 'gold')
        ribs = [tips[0], tips[1], tips[2], tips[3], root[2]]
        for q in ribs[1:4]: b.bar(elbow, q, .05, 'pine')
        for k, (p0, p1) in enumerate(zip(ribs, ribs[1:])):                       # the skin between two ribs, scooped at the hem
            m = (p0 + p1) / 2 + (elbow - (p0 + p1) / 2) * .16
            for q0, q1 in ((p0, m), (m, p1)): b.quad(elbow, elbow + [1e-3, 0, 1e-3], q1, q0, lambda s, t, P: cl(P[..., 0] * sg + 9, P[..., 2] + 9, P), px=20)
        b.quad(root[0], elbow, root[2], root[1], lambda s, t, P: cl(P[..., 0] * sg + 9, P[..., 2] + 9, P), px=20)
        b.rope(at_(sg * .3, 1.05, -.9), elbow, 0, .03); b.rope(at_(sg * .3, 1.05, -.9), at_(0, .1, -.9), 0, .03); b.rope(at_(sg * .25, .85, .9), at_(0, .05, 1.2), 0, .03)
        b.rope(at_(sg * .3, -.55, .25), elbow - [0, .05, 0], .12, .025); b.bar(at_(sg * .18, -.62, .25), at_(sg * .4, -.62, .25), (.12, .05), 'leather')
        b.quad(at_(0, .05, 1.4), at_(sg * .75, .12, 2.1), at_(sg * .5, .08, 2.35), at_(0, .02, 2.0), lambda s, t, P: cl(P[..., 0] * 2 + 9, P[..., 2] + 9, P), px=20)
    b.bar(at_(0, 0, .1), at_(0, -.34, .1), .06, 'iron'); b.bar(at_(-.14, -.38, .1), at_(.14, -.38, .1), (.34, .1), 'leather'); wheel_ = 12
    for k in range(wheel_): a0, a1 = TAU * k / wheel_, TAU * (k + 1) / wheel_; b.bar(at_(.12, -.42 + .24 * math.cos(a0), .75 + .24 * math.sin(a0)), at_(.12, -.42 + .24 * math.cos(a1), .75 + .24 * math.sin(a1)), .045, 'gold')
    for a in (.3, 1.35, 2.4): b.bar(at_(.12, -.42 + .22 * math.cos(a), .75 + .22 * math.sin(a)), at_(.12, -.42 - .22 * math.cos(a), .75 - .22 * math.sin(a)), .035, 'gold')
    b.rope(at_(.12, -.2, .75), at_(.02, .02, .2), 0, .03, 'leather'); i = pb.canvas(58, 17, 'ebe1cb', 255); pb.latin(i, None, 8, 'DÉCIMO VUELO', '5a2018', 'mini', 1); pb.latin(i, None, 15, 'FALTA VIENTO', 'a82429', 'mini', 1); [b.rope(at_(-2.25 + x, -.6, .82 + x * .2), at_(-2.25 + x, -.22, .82 + x * .2), 0, .015) for x in (-.4, .4)]
    place(c, b, .5, 3.6, 2.6, .9); b = Big('ornitag'); es.picture('gyp_ornitag', '第十次 待风'); b.quad(at_(-2.7, -.6, .72), at_(-1.8, -.6, .92), at_(-1.8, -.86, .94), at_(-2.7, -.86, .74), pic(i), px=62, grow=0); place(c, b, *at_(-2.25, -.73, .83))


# ------------------------------------------------------------------ 3  the machine against bad memories
def memory(w):
    c, T = pitch(w, 'memory', 176, -55, 1, round_foot(4.6, 8), ['white', 'pink', 'white', 'light_gray'], ['pink', 'grey', 'pink', 'plum'], ('linen', 'sky'), wall=3.8, top=8.6, stripe=1.9, seed=23, patches=.1, dots=None,
                 porch=((0, 1.2, 2.1), (4.9, 4.65, 4.4), 2.0, ['pink', 'linen'], ['plum', 'linen']), val=('plum', 'linen'), flag=('pink', 'linen'), curtain='plum')
    fl = free(T); T.lining(c, ['linen', 'pink'], seed=9, frieze=('plum', 'pink')); T.paper(c, ('linen', 'pink', 'plum', .6), 'pink', 'plum'); rug(c, 'memory', -3, -3, 4, 4, FLOORS['memory'], at=(.5, 2.3, 1.6))
    F.barber_chair(c, 0, 1, -1, 'south', 'gray'); seat(c, .5, 1.62, -.45, 'townsman_b', 0); put(c, .5, 3.02, -.5, 'funnel', 0, .62)
    b = Big('mempipes'); b.rope((.5, 3.5, -.5), (.5, 4.2, -1.2), 0, .13, 'copper'); b.rope((.5, 4.2, -1.2), (.5, 3.5, -2.7), .1, .13, 'copper', 4)
    for sg in (-1, 1): b.rope((.5, 4.2, -1.2), (.5 + sg * 2.3, 3.45, -2.4), .35, .09, 'copper', 5); b.rope((.5 + sg * 2.3, 3.45, -2.4), (.5 + sg * 2.9, 2.5, -1.3), .1, .09, 'copper', 3)
    wheel(b, 3.05, 1.95, .3, .62, 'brass', 12, 6, .09); b.bar((3.05, 1.95, .3), (3.45, 1.95, .3), .1, 'iron'); b.bar((2.9, 2.4, .3), (2.7, 2.4, .3), .09, 'oak'); b.bar((2.9, 2.4, .3), (3.05, 1.95, .3), .06, 'iron')
    for k, (y, n) in enumerate(((2.1, 5), (3.05, 5))): b.bar((-1.55, y, -2.72), (2.55, y, -2.72), (.42, .07), 'walnut')
    place(c, b, .5, 3.2, -1.8, .7)
    i = boards(64, 34, 'plum', 4, 9); frame_(i, 'gold', 1); pb.latin(i, None, 14, 'OLVIDE', 'fdcf47', 'ROCKB.TTF', 12, '250a24'); pb.latin(i, None, 28, 'SUS PENAS', 'ffe9e4', 'BOD_B.TTF', 11, '250a24'); b = Big('memboard'); es.picture('gyp_memboard', '忘掉不愉快'); b.quad((-.5, 5.0, .1), (1.5, 5.0, .1), (1.5, 3.95, .2), (-.5, 3.95, .2), pic(i), px=32, grow=0, light=3); [b.rope((x, 4.95, .1), (x, 5.8, .1), 0, .03) for x in (-.2, 1.2)]; place(c, b, .5, 4.4, .5, .7)
    names = ('初恋', '摔跤', '欠账', '考试', '那封信', '她的婚礼', '姑妈', '你猜', '（空）', '昨天'); q = 0
    for y in (2.14, 3.09):
        for k in range(5): put(c, -1.15 + k * .82, y, -2.72, 'memory_' + 'abcdefafbd'[q], 8 * (k % 3) - 8, 1.7, block=11); label(c, -1.15 + k * .82, y - .2, -2.48, names[q], .42, 0, '#f3dfb0'); q += 1
    c.set(3, 1, 0, 'barrel[facing=west]'); people.put(c, 2.5, 1, 1.3, 'gypsy_woman_c', 200); put(c, -2.4, 1, -1.2, 'memory_c', 20, 1.7, block=10); put(c, 3.4, 1, -1.2, 'memory_f', 20, 1.5, block=8)
    c.set(-3, 1, 0, 'dark_oak_fence'); [hat(c, -2.5 + .02 * k, 2.0 + .2 * k, .5, h, (.55, .6, .6, .32)[k], 30 * k) for k, h in enumerate(('panama', 'straw', 'vueltiao', 'fez'))]; say(c, -3, 3, 1, ['忘在这儿的', '帽子', '不记得是谁'], 'east', 'cherry', 'black')
    F.chair(c, -2, 1, 2, 'east', 'cane'); pb.put(c, -1.15, 1, 2.8, 'umbrella_closed', 0, pitch=12)
    c.lectern(2, 1, 2, 'north', '来客登记', '记忆机', ['三月三日 第一次来：安东\n要忘：一个名字\n\n三月四日 第一次来：安东\n要忘：一个名字\n\n三月五日 第一次来：安东\n要忘：一个名字', '三月六日 第一次来：安东\n要忘：为什么每天都来\n\n三月七日 第一次来：安东\n要忘：（他没写。\n他说进门时还记得）'])
    say(c, 3, 3, 1, ['头一回来的', '打八折', '（每天都是）'], 'west', 'cherry', 'black')
    hang(c, -1, T.low[(-1, 2)] - 1, 2, 'lantern', 0); light(c, 2, 4, 1, 7); light(c, -2, 4, 0, 7); w.emit(*c.ptc(.5, 3.9, -.5), 'dust{color:[1.0,0.7,0.9],scale:0.7}', (.1, .1, .1), 0, 1, 14, 14); return c, T


# ------------------------------------------------------------------ 4  the woman who loses her head every night
def theatre(w):
    c, T = pitch(w, 'theatre', 164, -99, 0, box_foot(5.5, 8.5, 1.5), ['red', 'black', 'red', 'red'], ['crimson', 'linen', 'crimson', 'linen'], ('black', 'mustard', 'pink'), a=4., wall=3.8, top=10.8, sag=1.5, stripe=1.8, seed=31, patches=.1,
                 porch=((0, 1.6, 3), (4.95, 4.6, 4.35), 2.6, ['linen', 'crimson'], ['black', 'linen']), val=('black', 'mustard'), flag=('linen', 'crimson'), curtain='black')
    fl = free(T); T.lining(c, ['crimson', 'black', 'crimson', 'plum'], seed=9, frieze=('mustard', 'crimson'), dots=None); T.paper(c, ('crimson', 'black', 'mustard', .8, 'diamond'), 'black', 'gold', extra=[(4, -4.012, -3, -4.012)]); carpet(c, fl, 1, lambda x, z: 'red' if x == 0 and z > 0 else 'black' if z == 0 else None)
    for x, z in fl:
        if z > 0 and abs(x) > 0: c.set(x, 0, z, pick(('coarse_dirt', 'packed_mud', 'packed_mud', 'packed_mud'), 'th', x // 2, z // 2))
    rug(c, 'theatre', -4, .2, 5, 8, straw_on(-4, .2, 5, 8, 1.8, 3, lambda X, Z: np.abs(X - .5) < .5), at=(-2.5, 2.4, 3.6), y=1.012)
    c.fill(-4, 1, -3, 4, 1, -1, 'dark_oak_planks'); c.fill(-4, 1, -1, 4, 1, -1, 'spruce_planks'); c.clear(-4, 2, -3, 4, 2, -1)
    c.set(-4, 1, 0, 'dark_oak_stairs[facing=north]'); c.set(4, 1, 0, 'dark_oak_stairs[facing=north]'); [c.set(x, 1, 0, f'white_candle[candles={1 + (x + 9) % 3},lit=true]') for x in (-3, -2, -1, 1, 2, 3)]; c.set(0, 1, 0, 'air')
    for x in range(-3, 4): rows(c, T, [(x, -4)], 'black_wool')
    b = Big('stage'); red = cloth(['crimson'], 9, 5, 0, fold=1.6, seam=False); hem = scallops(['mustard', 'crimson'], .8, 5, .55, 1)
    for sg in (-1, 1):

        for k in range(3):
            o0, o1 = 4.95 - k * .5, 4.95 - (k + 1) * .5; A_ = (.5 + sg * o0, 6.6, -.02 + .06 * (k % 2)); E = (.5 + sg * o1, 6.6, -.02 + .06 * ((k + 1) % 2)); A_, E = (A_, E) if sg < 0 else (E, A_)
            b.quad(A_, E, (E[0], 2.05, E[2]), (A_[0], 2.05, A_[2]), lambda s, t, P: red(k * .5 + s * .5, t * 4.5, P), grow=0)
        b.bar((.5 + sg * 3.75, 3.2, .06), (.5 + sg * 4.5, 3.2, .06), .1, 'gold')
    for k in range(10): x0, x1 = -4.5 + k, -3.5 + k; b.quad((x0, 7.0, .08), (x1, 7.0, .08), (x1, 5.75, .12), (x0, 5.75, .12), lambda s, t, P: red(k + s, t, P), grow=0); b.quad((x0, 5.8, .14), (x1, 5.8, .14), (x1, 5.1, .16), (x0, 5.1, .16), lambda s, t, P: hem((k + s) * 1., t * .7, P), grow=0)
    i = pb.canvas(120, 72, '11122c', 255); yy, xx = np.mgrid[0:72, 0:120]; i[(yy > 30)] = pb.rgba('2f1748'); i[(yy > 44)] = pb.rgba('63328c'); i[yy > 52] = pb.rgba('a04a6a'); moon(i, 92, 18, 9, 'ffe98a'); [star(i, int(120 * rnd('sx', k)), int(34 * rnd('sy', k)), 1.6, 'fff6c0') for k in range(16)]
    for x, h, ww in ((8, 34, 16), (24, 24, 20), (40, 40, 12), (52, 20, 26)): i[72 - h:, x:x + ww] = pb.rgba('1a1024'); [pb.poly(i, [(x + q, 72 - h), (x + q + 4, 72 - h), (x + q + 4, 68 - h), (x + q, 68 - h)], '1a1024') for q in range(0, ww, 8)]; i[72 - h + 8:72 - h + 14, x + ww // 2:x + ww // 2 + 4] = pb.rgba('fdb93a')
    pb.poly(i, [(38, 32), (46, 14), (54, 32)], '1a1024'); pb.poly(i, [(0, 60), (40, 54), (120, 62), (120, 72), (0, 72)], '0e0a16'); b.quad((-2.95, 6.4, -2.95), (3.95, 6.4, -2.95), (3.95, 2.1, -2.95), (-2.95, 2.1, -2.95), pic(i), light=4, grow=0, px=24)
    k = boards(78, 48, 'walnut', 3, 8); frame_(k, 'gold', 1); pb.latin(k, None, 14, 'FUNCIÓN 9131', 'fdcf47', 'game', 1, '1c0f0c'); pb.latin(k, None, 27, 'DE 54.750', 'f6ecd6', 'game', 1, '1c0f0c'); pb.latin(k, None, 40, 'NO SE ACOSTUMBRA', 'ff8a8a', 'mini', 1, '1c0f0c'); q = Big('theatreboard'); es.picture('gyp_theatreboard', '第 9131 场 共 54750 场\n她还没习惯'); q.quad((-2.75, 3.62, -2.35), (-.6, 3.62, -2.35), (-.6, 2.32, -2.1), (-2.75, 2.32, -2.1), pic(k), light=5, px=36, grow=0); place(c, q, -1.7, 3.0, -1.9); b.bar((-2.5, 2, -2.2), (-2.35, 3.7, -2.42), .07, 'oak'); b.bar((-.85, 2, -2.2), (-1.0, 3.7, -2.42), .07, 'oak')
    for k in range(9):                                                           # painted apron of the stage
        q = panelling(1., 1., 'plum', 'crimson', k, (), [('sun', 'star', 'moon')[k % 3]], px=32); b.quad((-4 + k, 2.0, .03), (-3 + k, 2.0, .03), (-3 + k, 1.0, .03), (-4 + k, 1.0, .03), pic(q), px=32, grow=0, light=3); b.quad((-4 + k, 2.06, .06), (-3 + k, 2.06, .06), (-3 + k, 1.62, .08), (-4 + k, 1.62, .08), lambda s, t, P: hem((k + s) * 1., t * .5, P), grow=0, light=2)
    # block, sword
    b.bar((2.0, 2, -1.7), (2.0, 2.8, -1.7), .75, 'oak'); b.bar((2.25, 2.7, -1.95), (3.0, 4.35, -2.2), (.16, .04), 'steel'); b.bar((2.98, 4.3, -2.19), (3.12, 4.62, -2.24), .08, 'black'); b.bar((2.75, 4.32, -2.0), (3.25, 4.22, -2.38), .09, 'gold')
    place(c, b, .5, 4, .6, 1., 9, 4); put(c, 1.1, 2, -1.1, 'basket', 0, .95)
    F.chair(c, 0, 2, -2, 'south', 'velvet', seat='purple'); seat(c, .5, 2.48, -1.42, 'gypsy_woman_c', 12); bit(c, .5, 3.02, -1.42, 'red_wool', (.31, .07, .31), 12); people.put(c, 3.1, 2, -1.3, 'gypsy_man_d', 60, hand='{id:"minecraft:iron_sword",count:1}'); F.side_table(c, 3, 2, -3, 'south', 'dark_oak', 'drawer', 'candlestick'); light(c, 3, 3, -3, 10)
    for r_, z in enumerate((2, 4, 6)):
        for x0 in (-3, 3): F.bench(c, x0, 1, z, 'north', 3, 'plank', ('spruce', 'oak', 'dark_oak')[r_])
    seat(c, -2.4, 1.5, 2.5, 'townswoman_a', 175); seat(c, 4.2, 1.5, 4.5, 'worker_woman', 172); seat(c, 1.9, 1.5, 6.5, 'townsman_a', 186); seat(c, -.9, 1.5, 6.5, 'child_boy', 180); pb.put(c, 2.4, 1.0, 2.5, 'umbrella_closed', 0); item(c, -1.5, 1.55, 4.5, 'bread', .35, 30, True); hat(c, 3.4, 1.5, 2.5, 'plume', .55, 20)
    F.chandelier(c, 0, T.low[(0, 4)] - 1, 4, 'wheel', 2); hang(c, -3, T.low[(-3, 6)] - 1, 6, 'lantern', 0); light(c, 3, 3, 6, 7); light(c, 0, 5, -2, 14); [light(c, x, 3, -2, 12) for x in (-3, 4)]; [light(c, x, 1, 0, 11) for x in (-4, 0, 4)]
    say(c, -4, 3, 4, ['前排会溅到', '（是颜料）', '大概'], 'east', 'dark_oak'); say(c, 4, 3, 2, ['请勿喊', '“再来一次”'], 'west', 'dark_oak')
    # behind the stage
    bk = [q for q in fl if q[1] <= -5]; rug(c, 'backstage', -4, -8, 5, -5, FLOORS['backstage'], at=(-1.5, 2.6, -5.5))
    F.table(c, 0, 1, -7, 'south', 3, 1, 'dark_oak', 'cloth', 'pink'); put(c, .5, 2.06, -6.85, 'mirror', 0, .95); pb.put(c, -.5, 2.06, -6.4, 'candelabra'); item(c, 1.0, 2.08, -6.3, 'string', .4, 20, True); item(c, .75, 2.09, -6.25, 'iron_nugget', .16, 0, True); [bit(c, 1.35 + .14 * k, 2.06, -6.45, m, (.1, .12 + .05 * k, .1)) for k, m in enumerate(('pink_wool', 'white_wool', 'red_terracotta'))]; F.chair(c, 0, 1, -6, 'north', 'velvet', seat='red')
    cols = ('red', 'yellow', 'white', 'light_blue', 'magenta', 'lime', 'orange', 'purple', 'pink', 'cyan'); [bit(c, 4.9 - .03 * (k % 2), 1.95 + .1 * (k % 3), -5.95 + .29 * k, cols[k] + '_wool', (.05, .85 - .1 * (k % 3), .22)) for k in range(7)]; bit(c, 4.94, 2.8, -5.05, 'dark_oak_planks', (.1, .07, 2.1)); say(c, 4, 3, -6, ['周一到周日', '围巾', '（要系紧）'], 'west', 'dark_oak')
    F.cot(c, -4, 1, -6, 'south', 'white'); r = Big('rack'); r.bar((-2.6, 2.95, -4.3), (3.4, 2.95, -4.3), .07, 'oak')          # what the two of them wear
    for k, (h, m) in enumerate((('crimson', 1.5), ('black', 1.7), ('mustard', 1.2), ('plum', 1.55), ('linen', 1.35), ('teal', 1.6), ('black', 1.1))):
        x0 = -2.4 + k * .84; g = cloth([h], 9, 30 + k, .2, ('mustard', 'pink'), seam=False); r.quad((x0, 2.88, -4.32), (x0 + .5, 2.88, -4.28), (x0 + .66, 2.88 - m, -4.3 + .1 * (k % 2)), (x0 - .12, 2.88 - m, -4.36), lambda s, t, P: g(s * .7 + k, t * m, P)); r.bar((x0 + .25, 2.95, -4.3), (x0 + .25, 2.86, -4.3), .04, 'iron')
    place(c, r, .5, 2.4, -4.6, .6); F.trunk(c, -2, 1, -7, 'south', 'chest', ['{Slot:3b,id:"minecraft:string",count:64}', '{Slot:12b,id:"minecraft:shears",count:1}', '{Slot:14b,id:"minecraft:red_dye",count:9}'])
    c.lectern(3, 1, -7, 'south', '演出合同', '砍头表演', ['一、期限一百五十年。\n二、每晚一场，下雨也演。\n三、头自己带。', '四、观众看清了的，\n算演出事故。\n\n五、针线由剧团出。\n线用完了，用头发。', '六、看了不该看的东西的人，\n可以申请接班。\n目前没有人申请。'])
    say(c, 2, 3, -7, ['针 三根', '线 一轴', '每晚用完'], 'south', 'dark_oak'); say(c, -1, 3, -7, ['颈围 十三寸', '缝合后', '十二寸半'], 'south', 'dark_oak'); hang(c, 1, T.low[(1, -6)] - 1, -6, 'lantern', 1); light(c, -3, 3, -6, 8); return c, T


# ------------------------------------------------------------------ 5  the opera of the parrots
def opera(w):
    c, T = pitch(w, 'opera', 127, -99, 0, round_foot(5.6, 8), ['green', 'white', 'lime', 'white'], ['green', 'linen', 'leaf', 'linen'], ('coral', 'mustard'), wall=3.8, top=10.2, stripe=1.55, seed=41, patches=.12,
                 porch=((0, 1.3, 2.4), (4.95, 4.65, 4.35), 2.3, ['coral', 'linen'], ['coral', 'mustard']), val=('coral', 'mustard'), flag=('green', 'linen'), curtain='coral')
    fl = free(T); T.lining(c, ['linen', 'leaf', 'linen', 'coral'], seed=9, frieze=('coral', 'mustard')); T.paper(c, ('linen', 'green', 'coral', .7, 'note'), 'green', 'coral'); rug(c, 'opera', -3.6, -1, 4.6, 4.9, FLOORS['opera'], at=(.5, 2.4, 2.5))
    for x, z in fl:
        if z <= -2: c.set(x, 1, z, 'spruce_planks'); c.is_air(x, 2, z) or c.set(x, 2, z, 'air')
    b = Big('operaset'); i = pb.canvas(100, 66, '74a9d5', 255); yy, xx = np.mgrid[0:66, 0:100]; i[yy > 20] = pb.rgba('a5cbe3'); i[yy > 32] = pb.rgba('fcc9a1'); pb.poly(i, [(10, 46), (40, 14), (52, 14), (88, 46)], '6a5a8a'); pb.poly(i, [(40, 14), (44, 19), (48, 16), (52, 14), (56, 24), (47, 21), (38, 22)], 'e0603f')
    for k in range(9): pb.disc(i, 46 + 3 * k, 12 - k * 1.2, 3 + k * .5, 2 + k * .3, 'd6d7d6')
    i[44:54] = pb.rgba('3060a1'); i[46::3, ::2] = pb.rgba('74a9d5'); pb.poly(i, [(18, 48), (34, 48), (31, 52), (21, 52)], 'a82429'); pb.poly(i, [(26, 36), (26, 47), (34, 47)], 'fffaee'); i[54:] = pb.rgba('dcbf79')
    for x in (70, 78, 86): i[40:58, x:x + 3] = pb.rgba('fffaee'); i[38:40, x - 1:x + 4] = pb.rgba('d6cec5')
    i[34:38, 68:92] = pb.rgba('fffaee'); b.quad((-2.0, 6.0, -3.93), (3.0, 6.0, -3.93), (3.0, 2.05, -3.93), (-2.0, 2.05, -3.93), pic(i), light=4, px=20, grow=0)
    red = cloth(['coral'], 9, 5, 0, fold=1.6, seam=False); v = scallops(['coral', 'mustard'], .7, 6, .5, 1)
    for sg in (-1, 1): A_, E = ((.5 + sg * 3.45, 5.4, -1.0), (.5 + sg * 2.4, 5.4, -1.02)); A_, E = (A_, E) if sg < 0 else (E, A_); b.quad(A_, E, (E[0], 2.05, E[2]), (A_[0], 2.05, A_[2]), lambda s, t, P: red(s, t * 3.3, P), grow=0); b.bar((.5 + sg * 2.4, 3.2, -.97), (.5 + sg * 3.4, 3.2, -.97), .08, 'gold')
    for k in range(6): x0, x1 = -3.0 + k * 1.17, -3.0 + (k + 1) * 1.17; b.quad((x0, 5.75, -.95), (x1, 5.75, -.95), (x1, 5.1, -.92), (x0, 5.1, -.92), lambda s, t, P: v((k + s) * 1.17, t * .65, P), grow=0)
    for k in range(5): q = panelling(1., 1., 'green', 'coral', k, (), [('bird', 'rose')[k % 2]], px=32); b.quad((-2 + k, 2.0, -.98), (-1 + k, 2.0, -.98), (-1 + k, 1.0, -.98), (-2 + k, 1.0, -.98), pic(q), px=32, grow=0, light=2); b.quad((-2 + k, 2.05, -.95), (-1 + k, 2.05, -.95), (-1 + k, 1.6, -.93), (-2 + k, 1.6, -.93), lambda s, t, P: v((k + s) * 1.05, t * .5, P), grow=0)
    place(c, b, .5, 3.6, -1.2, .8)
    # the cast
    cast = ((-1.2, -2.9, 0, '男高音'), (.5, -3.1, 1, '女高音'), (2.2, -2.9, 3, '男低音'))
    for x, z, v_, t in cast: bit(c, x, 2, z, 'stripped_oak_log', (.12, 1.05, .12)); bit(c, x, 3.02, z, 'stripped_oak_log', (.7, .08, .1)); c.animal(x, 3.1, z, 'parrot', 0, '{Variant:%d,Silent:1b}' % v_); bit(c, x, 2.35, z + .1, 'birch_planks', (.72, .26, .05)); label(c, x, 2.38, z + .14, t, .34)
    [c.set(x, 2, -2, f'yellow_candle[candles={1 + abs(x) % 2 * 2},lit=true]') for x in (-2, 0, 2)]; people.put(c, .5, 1.06, .1, 'gypsy_man_c', 180, hat=False, hand='{id:"minecraft:stick",count:1}'); c.lectern(0, 1, -1, 'south', '总谱', '鹦鹉歌剧院', ['第一幕\n\n她死了。\n\n（全体：她死了！）', '第二幕\n\n她没死。\n\n（男高音：再来一次！）', '第三幕\n\n瓜子。\n\n（全体）']) if c.is_air(0, 1, -1) else None
    for x, z in ((-2, 1), (2, 1), (-3, 2), (3, 2)): F.chair(c, x, 1, z, 'north', 'stool', 'spruce') if (x, z) in fl else None
    # the hen
    c.set(4, 1, 0, 'barrel[facing=up]'); c.set(4, 2, 0, 'hay_block'); c.set(4, 3, 0, 'red_carpet'); c.animal(4.45, 3.1, .5, 'chicken', 90, '{Silent:1b}'); put(c, 3.5, 1.06, -.6, 'eggs', 20); put(c, 3.45, 1.06, 1.35, 'eggs', 70, .8); put(c, 3.9, 3.08, .1, 'egg', 0, .8); [put(c, 3.0 + .3 * rnd('eg', k), 1.06, .2 + .3 * k, 'egg', 0, .6) for k in range(2)]
    say(c, 4, 3, 1, ['今日九十七枚', '敲鼓催蛋', '勿敲太快'], 'west', 'birch', 'black'); put(c, 4.35, 1.3, 1.55, 'tambourine', 100, 1., 20)
    # the monkey who knows
    c.set(-4, 1, 0, 'barrel[facing=up]'); put(c, -3.5, 2.0, .5, 'monkey', 270, 1., block=11); say(c, -4, 3, 0, ['他知道', '你在想什么'], 'east', 'birch', 'black'); pp = boards(46, 34, 'black', 2, 40); frame_(pp, 'oak', 1); pb.latin(pp, None, 8, 'USTED', 'fafaf9', 'mini', 1); pb.latin(pp, None, 17, 'PIENSA:', 'fafaf9', 'game', 1); pb.latin(pp, None, 30, '¿SERÁ?', 'ffe98a', 'game', 1); q = Big('slate'); es.picture('gyp_slate', '你在想：真的吗'); q.quad((-2.86, 1.95, 1.75), (-2.86, 1.95, .55), (-2.7, 1.08, .55), (-2.7, 1.08, 1.75), pic(pp), px=38, grow=0); place(c, q, -2.6, 1.5, 1.2, .5)
    F.birdcage(c, -2, T.low[(-2, 2)] - 1, 2, 'hanging', 1); F.birdcage(c, 2, T.low[(2, 2)] - 1, 2, 'hanging', 0, bird=2); hang(c, 0, T.low[(0, 0)] - 1, 0, 'lantern', 3); light(c, 3, 3, 3, 7); light(c, -3, 3, 3, 7); light(c, 0, 4, -3, 9); light(c, 3, 3, -1, 7)
    [item(c, -3 + 6 * rnd('fx', k), 1.09 if rnd('fz', k) > .4 else 2.02, -3 + 6 * rnd('fz', k), 'feather', .35, 50 * k, True) for k in range(9)]; F.sack(c, 2.6, 1, 3.5, 'maize', .8); F.sack(c, -2.0, 1, 3.6, 'beans', .7)
    return c, T


# ------------------------------------------------------------------ 6  fortunes, backwards only
def fortune(w):
    c, T = pitch(w, 'fortune', 133, -44, 2, round_foot(3.6, 8), ['purple', 'black', 'blue', 'black'], ['plum', 'night', 'plum', 'night'], ('mustard', 'crimson'), wall=4.0, top=8.4, stripe=1.5, seed=51, patches=.08, dots='moons', door=(0, 0, 3),
                 val=('night', 'mustard'), flag=('night', 'gold'), curtain='mustard', reach=1.7)
    fl = free(T); T.lining(c, ['night', 'plum'], dots='stars', seed=9, frieze=('mustard', 'plum'), stripe=1.5); T.paper(c, ('plum', 'gold', 'sky', .9, 'moon'), 'night', 'gold'); rug(c, 'fortune', -2, -2, 3, 3, FLOORS['fortune'], at=(.5, 2.7, 1.7))
    F.table_round(c, 0, 1, -1, 'dark_oak', 'blue'); put(c, .5, 1.95, -.5, 'crystal', 0, 1.15); pb.put(c, .82, 1.95, -.25, 'playing_cards', 20, .13); F.lamp(c, 0, 2, -1, 11); item(c, .2, 1.97, -.3, 'gold_nugget', .16, 0, True)
    F.chair(c, 0, 1, -2, 'south', 'velvet', seat='purple'); seat(c, .5, 1.48, -1.42, 'gypsy_woman_b', 0); F.chair(c, 0, 1, 0, 'north', 'stool', seat='red_wool'); hat(c, 1.6, 1.03, .9, 'fruit', .55, 30)
    bit(c, -1.5, 1.06, -.6, 'red_wool', (.7, .25, .7), 20); c.animal(-1.5, 1.32, -.6, 'cat', 250, '{variant:"minecraft:all_black",Sitting:1b,Silent:1b}'); bit(c, 2.2, 1.06, -.9, 'orange_wool', (.75, .22, .75), 40); bit(c, 2.25, 1.28, -.95, 'purple_wool', (.6, .18, .6), 10)
    b = Big('palm'); es.picture('gyp_palm', '过去'); i = pb.canvas(56, 84, 'ebe1cb', 255); frame_(i, 'plum', 2); pb.paste(i, np.kron(pb.sprite(HAND, dict(s='dca883', S='a56b4d', r='dca883', y='dca883', b='dca883', k='dca883')), np.ones((4, 4, 1), np.uint8)), 6, 5)
    for a, e in (((16, 40), (34, 34)), ((14, 46), (36, 46)), ((22, 56), (24, 38))): pb.line(i, *a, *e, 'a82429')
    pb.latin(i, None, 80, 'PASADO', '5a2018', 'ROCKB.TTF', 11); b.quad((-1.97, 3.8, 1.3), (-1.97, 3.8, -.1), (-1.97, 1.7, -.1), (-1.97, 1.7, 1.3), pic(i), px=40, grow=0); place(c, b, -1.7, 2.75, .6)
    b = Big('fortune_in'); strips(b, 0, 1, 4, 1.4, 3.5, ['mustard', 'plum', 'crimson'], 2, .14, .1)
    for k in range(7): x, z, y = 1.6 * math.cos(k * 2.4) + .5, 1.5 * math.sin(k * 2.4) - .2, 3.75 - .35 * (k % 3); b.rope((x, 4.6, z), (x, y, z), 0, .02, 'gold'); m = ('ffe27a', 'c9a6ff', '7fe3ff')[k % 3]; b.quad((x - .2, y + .06, z), (x + .2, y + .06, z), (x + .2, y - .34, z), (x - .2, y - .34, z), (lambda m: lambda s, t, P: np.where((np.hypot(s - .5, t - .5) < .48)[..., None] & ((np.hypot(s - .68, t - .42) > .42)[..., None]), pb.rgba(m), 0))(m), 7, px=32, grow=0)
    place(c, b, .5, 3.0, .6, .6, 6)
    say(c, 2, 3, 0, ['只算过去', '准得很'], 'west', 'dark_oak', 'yellow'); say(c, -1, 3, -2, ['上一位客人', '听完就跑了', '帽子都没拿'], 'south', 'dark_oak', 'yellow')
    c.set(-1, 1, -2, 'purple_candle[candles=3,lit=true]'); c.set(1, 1, -2, 'decorated_pot'); c.set(2, 1, 0, 'magenta_candle[candles=4,lit=true]'); c.set(-2, 1, 1, 'blue_candle[candles=2,lit=true]'); light(c, 1, 3, 1, 6)
    w.emit(*c.ptc(1.5, 2.2, -1.4), 'smoke', (.05, .1, .05), 0, 1, 18, 10); return c, T


# ------------------------------------------------------------------ 7  the Armenian, or what is left of him
def armenian(w):
    c, T = pitch(w, 'armenian', 113, -93, 3, box_foot(3.5, 4.5, 1.), ['brown', 'orange', 'brown', 'brown'], ['leather', 'mustard', 'leather', 'linen'], ('teal', 'crimson'), a=1.2, wall=4.0, top=7.6, sag=.4, stripe=1.5, seed=61, patches=.24, wear=.6,
                 val=('linen', 'leather'), trim='straw', flag=('leather', 'mustard'), curtain='teal', reach=1.3, door=(-1, 1, 3))
    fl = free(T); T.lining(c, ['leather', 'mustard', 'linen'], seed=3, frieze=('teal', 'leather'), trim='straw', patches=.2); T.paper(c, ('straw', 'rust2', 'linen', .7, 'drop'), 'leather', 'teal'); carpet(c, fl, 1, lambda x, z: 'brown' if abs(x) == 2 and z < 3 else None)
    c.set(0, 0, 0, 'black_concrete')
    b = Big('tar'); tar = np.array([pb.rgba(q) for q in ('08070a', '100e12', '1b171d', '2d2830', '55505e', '8a8698')])
    def pool(s, t, P):
        X, Z = P[..., 0] - .6, P[..., 2] - .5; a = np.arctan2(Z, X); r = np.hypot(X, Z * 1.12); R = 1.5 + .32 * np.sin(a * 3 + 1) + .2 * np.sin(a * 5 + .4) + .1 * np.sin(a * 9); v = 1.2 + 2.2 * noise(X * 1.4, Z * 3.2, 1., 1., 5) + 2.8 * (noise(X * 2.2 + 3, Z * 5, 2., 1., 7) > .78) - .6
        im = tar[np.clip(np.rint(v), 0, 5).astype(int)]; im = np.where((r > R)[..., None], 0, im); return np.where(((r > R - .1) & (r <= R))[..., None], tar[0], im)
    b.quad((-1.6, 1.025, -1.6), (2.8, 1.025, -1.6), (2.8, 1.025, 2.6), (-1.6, 1.025, 2.6), pool, grow=0, px=24)
    for x, z, r in ((-.1, .1, .16), (1.1, .9, .12), (.9, -.2, .2), (.2, 1.2, .1)): b.bar((x, 1.0, z), (x, 1.0 + r * .7, z), r * 2, lambda al, ac, k: tar[np.clip(2 + 2 * (ac > .6), 0, 5).astype(int)])
    place(c, b, .5, 2.2, 0, .7)
    i = boards(74, 58, 'oak', 5, 9, lift=.6); frame_(i, 'walnut', 2); pb.latin(i, None, 15, 'EL MAESTRO', '5a2018', 'BOD_B.TTF', 11); pb.latin(i, None, 24, 'PROBÓ SU', '3b2516', 'mini', 1); pb.latin(i, None, 32, 'FÓRMULA NUEVA', '3b2516', 'mini', 1); pb.latin(i, None, 44, 'NO LO PISE', 'a82429', 'game', 1)
    b = Big('armboard'); es.picture('gyp_armboard', '师傅试了新配方\n别踩他'); b.quad((-.75, 3.5, -2.95), (1.55, 3.5, -2.95), (1.55, 1.7, -2.93), (-.75, 1.7, -2.93), pic(i), px=32, grow=0); place(c, b, .4, 2.6, -2.7, .7)
    hat(c, .15, 1.03, .6, 'fez', .36, 25); put(c, 1.05, .98, .35, 'slippers', -25, 1.1); w.emit(*c.ptc(.6, 1.3, .5), 'smoke', (.5, .05, .4), .005, 1, 9, 18); w.emit(*c.ptc(.7, 1.1, .4), 'dripping_obsidian_tear', (.6, .02, .5), 0, 1, 30, 10)
    # his stock: seven bottles, four of them already work
    for y in (1.9, 2.8): bit(c, -1.76, y, -.9, 'spruce_planks', (.46, .06, 3.6))
    for k in range(7): put(c, -1.74, 1.96, -2.4 + k * .5, 'syrup' if k in (0, 2, 5) else 'syrup_gone', -90, 1.25)
    for k in range(7): put(c, -1.74, 2.86, -2.4 + k * .5, 'syrup' if k in (1, 6) else 'syrup_gone', -90, 1.25)
    say(c, -2, 2, 2, ['隐身糖浆', '满架', '请数一数'], 'east', 'spruce')
    F.bed_simple(c, 2, 1, -3, 'south', 'white', 'orange', 'spruce'); F.side_table(c, 0, 1, -3, 'south', 'spruce', 'crate'); put(c, .3, 2.0, -2.5, 'syrup', 0, 1.1); item(c, .72, 2.02, -2.4, 'honey_bottle', .3, 0, True); pb.put(c, .7, 2.0, -2.75, 'candlestick'); light(c, 0, 2, -3, 10)
    c.set(2, 1, 1, 'cauldron'); put(c, 2.6, 1.7, 1.6, 'ladle', 60, 1.5); c.set(2, 1, 2, 'barrel[facing=up]'); F.sack(c, -1.4, 1, 3.4, 'salt', .75); item(c, 2.4, 2.05, 2.4, 'sugar', .45, 0, True); item(c, 2.65, 2.06, 2.7, 'honeycomb', .35, 70, True)
    c.lectern(-2, 1, 3, 'east', '隐身糖浆方', '亚美尼亚人', ['一份糖\n一份月亮晒过的水\n半份谁也没注意到的东西\n\n搅到看不见勺子。', '第一次：手看不见了。\n还能摸到。好。\n\n第二次：影子看不见了。\n人还在。退货一瓶。', '第三次：加倍。\n\n（以下字迹是黑的，\n很黏）'])
    hang(c, 0, T.low[(0, 2)] - 1, 2, 'lantern', 0); light(c, -1, 3, -2, 7); say(c, 2, 2, 0, ['喝了没反应', '说明有效', '你看不出来'], 'west', 'spruce'); return c, T


# ------------------------------------------------------------------ 8  the telescope at the tent door
def telescope(w):
    c, T = pitch(w, 'telescope', 161, -46, 2, round_foot(4.6, 8), ['white', 'light_blue', 'white', 'blue'], ['sky', 'linen', 'sky', 'blue'], ('crimson', 'mustard'), wall=3.7, top=8.8, stripe=1.9, seed=71, patches=.13,
                 porch=((0, 1.3, 2.2), (4.9, 4.65, 4.4), 2.0, ['linen', 'blue'], ['blue', 'mustard']), val=('blue', 'mustard'), flag=('blue', 'linen'), curtain='blue')
    fl = free(T); T.lining(c, ['night', 'blue'], dots='stars', seed=12, frieze=('mustard', 'night')); T.paper(c, ('sky', 'linen', 'gold', .75, 'star'), 'blue', 'gold'); rug(c, 'telescope', -3, -3, 4, 4, FLOORS['telescope'], at=(.5, 2.3, 1.8))
    pa.put(c, 1.6, 1, 6.7, 'telescope', yaw=-24, scale=1.25); people.put(c, 3.4, 1, 6.2, 'gypsy_man', 30, hat='vueltiao'); people.put(c, 1.0, 1, 5.55, 'townsman_b', -22); c.set(-3, 1, 6, 'spruce_fence'); c.sign(-3, 2, 6, ['看一眼', '五里亚尔', '近得吓人'], rot=0, wood='birch')
    v = Big('teleview'); im_ = np.array(__import__('PIL.Image', fromlist=['x']).open(rp.NS + '/textures/entity/people/gypsy_woman_slim.png').convert('RGBA')); face = im_[8:16, 8:16].copy(); over = im_[8:16, 40:48]; face[over[..., 3] > 128] = over[over[..., 3] > 128]; body = im_[20:23, 20:28]
    def seen(s, t, P):                                                           # what one sees through it: she stands sixty steps away, by the parrots
        x, y = (s - .5) * 2, (t - .5) * 2; r = np.hypot(x, y); g = np.clip(((t - .1) * 11).astype(int), 0, 7), np.clip(((s - .14) * 11).astype(int), 0, 7); im = np.zeros(s.shape + (4,), np.uint8); im[:] = pb.rgba('9ec4d8'); im[t > .72] = pb.rgba('6fa53c'); hd = (s > .14) & (s < .867) & (t > .1) & (t < .828); im[hd] = face[g][hd]; bd = (s > .14) & (s < .867) & (t >= .828); im[bd] = body[np.clip(((t - .828) * 11).astype(int), 0, 2), g[1]][bd]
        k = np.clip(1.12 - .55 * r ** 3, .25, 1.05) * (.97 + .06 * (np.floor(P[..., 1] * 40) % 2)); im = im.astype(float); im[..., :3] = np.clip(im[..., :3] * k[..., None], 0, 255); im[r > .97] = 0; return im.astype(np.uint8)
    v.quad((-.75, 2.55, .02), (.75, 2.55, .02), (.75, 1.05, .02), (-.75, 1.05, .02), seen, 6, both=False, px=48, grow=0); v.quad((.75, 2.55, -.03), (-.75, 2.55, -.03), (-.75, 1.05, -.03), (.75, 1.05, -.03), lambda s, t, P: np.where((np.hypot(s - .5, t - .5) < .5)[..., None], tone('walnut', 2.6 + 0 * s), 0), both=False, grow=0)
    for k in range(20): a0, a1 = TAU * k / 20, TAU * (k + 1) / 20; v.bar((.76 * math.cos(a0), 1.8 + .76 * math.sin(a0), 0), (.76 * math.cos(a1), 1.8 + .76 * math.sin(a1), 0), (.16, .1), 'gold', up=(0, 0, 1))
    for q in ((-.55, .35), (.55, .35), (0, -.6)): v.bar((q[0], 0, q[1]), (q[0] * .25, 1.2, q[1] * .1), .08, 'oak')
    v.done(); show(c, -1.2, 1, 6.6, 'teleview', 12, 1.8)
    # inside: everything far, brought near
    b = Big('teleroom'); i = pb.canvas(96, 84, '182a5a', 255); [pb.disc(i, 48, 54, r - q, r * .9 - q, k) for r in (30, 24, 18, 12) for q, k in ((0, 'ecc765'), (1, '182a5a'))]; pb.disc(i, 48, 54, 5, 5, 'fdcf47')
    for k in range(40): i[int(82 * rnd('ty', k)), int(94 * rnd('tx', k))] = pb.rgba('fffbd8')
    for r, a, q, m in ((12, .5, 2, 'ff8a5a'), (18, 2.2, 3, '74a9d5'), (24, 4.0, 2.4, 'a6d06a'), (30, 5.3, 4, 'e8a273')): pb.disc(i, 48 + r * math.cos(a), 54 + r * .9 * math.sin(a), q, q, m)
    frame_(i, 'gold', 2); pb.latin(i, None, 23, 'AÚN FALTA REGLA', 'ffe98a', 'game', 1); es.picture('gyp_teleroom', '尺子还不够长'); b.quad((-.9, 4.0, -2.96), (1.9, 4.0, -2.96), (1.9, 1.55, -2.94), (-.9, 1.55, -2.94), pic(i), px=34.2, grow=0, light=3); place(c, b, .5, 3, -2.6, .7)
    put(c, .5, 3.0, -.6, 'orrery', 15, .95, block=13); c.set(0, 2, -1, 'light[level=10]')
    F.desk(c, -3, 1, 0, 'east', 'dark_oak', ('oil_lamp',)); pa.put(c, -2.62, 2.04, 1.35, 'sextant', yaw=270); pa.put(c, -2.6, 2.04, -.2, 'compass_box', yaw=270); F.chair(c, -2, 1, 0, 'west', 'cane'); F.globe(c, 3.5, 2.0, -.4, .85); c.set(3, 1, -1, 'dark_oak_planks'); c.set(3, 1, 0, 'barrel[facing=west]'); c.set(3, 1, 1, 'barrel[facing=west]')
    for k, (t, col) in enumerate((('十里外的狗叫', '#5a2018'), ('邻村的早晨', '#5a2018'), ('海（很小）', '#5a2018'))): bit(c, 3.5, 2.0, .35 + .5 * k, 'glass', (.32, .42, .32)); bit(c, 3.5, 2.02, .35 + .5 * k, ('light_blue_stained_glass', 'orange_stained_glass', 'cyan_stained_glass')[k], (.24, .2 + .08 * k, .24), 0, 0, .5, 9); label(c, 3.2, 1.62 - .22 * k, 1.0, t, .4, 90, '#f3dfb0')
    say(c, 3, 3, 1, ['装瓶的远处', '开盖就跑'], 'west', 'birch', 'black'); F.cot(c, 1, 1, -3, 'south'); pa.put(c, -.6, 1.06, -2.4, 'book_stack', yaw=20, scale=.6); c.set(-1, 1, -3, 'dark_oak_planks'); pa.put(c, -.5, 2.0, -2.5, 'astrolabe', yaw=10); say(c, -3, 3, -1, ['一直往东走', '会撞见自己', '的后脑勺'], 'east', 'birch', 'black')
    item(c, 1.7, 1.45, -1.9, 'spyglass', .6, 40, True); item(c, -1.8, 1.08, 2.0, 'paper', .5, 30, True); item(c, 2.3, 1.08, 2.4, 'glass_pane', .4, 70, True); pa.put(c, 2.6, 1.06, 2.2, 'magnifying_glass', yaw=200, scale=.42); hang(c, 0, T.low[(0, 2)] - 1, 2, 'lantern', 0); light(c, 2, 4, 1, 6); return c, T


# ------------------------------------------------------------------ 9  what the magnets have collected so far
def store(w):
    c, T = pitch(w, 'store', 116, -43, 3, box_foot(3.5, 4.5, 1.), ['yellow', 'red', 'yellow', 'brown'], ['mustard', 'crimson', 'mustard', 'linen'], ('leather', 'teal'), a=1.4, wall=4.0, top=7.9, sag=.5, stripe=1.6, seed=81, patches=.18, val=('crimson', 'linen'), flag=('mustard', 'crimson'), curtain='leather', reach=1.6)
    fl = free(T); T.lining(c, ['linen', 'mustard', 'linen', 'crimson'], seed=3, frieze=('crimson', 'mustard')); T.paper(c, ('mustard', 'crimson', 'leather', .7, 'diamond'), 'leather', 'crimson'); [c.set(x, 0, z, 'spruce_planks' if x == 0 else pick(('packed_mud', 'coarse_dirt', 'gravel'), 'so', x, z)) for x, z in fl]
    F.counter(c, 0, 1, 0, 'south', 3, 'spruce'); say(c, 0, 3, -3, ['盘点中', '自己吸'], 'south', 'spruce'); F.scales(c, -.3, 2.1, .5, .8); put(c, 1.2, 2.1, .4, 'key', 0, 1.2, 90); item(c, .75, 2.12, .6, 'writable_book', .5, 10, True); light(c, 0, 2, 0, 9)
    b = Big('storewall')
    for y in (1.95, 2.85): b.bar((-1.95, y, -2.7), (2.95, y, -2.7), (.5, .07), 'oak')
    b.bar((-1.6, 3.75, -2.95), (2.6, 3.75, -2.95), .06, 'walnut'); b.bar((-1.97, 3.3, -2.0), (-1.97, 3.3, 2.2), .06, 'walnut'); b.bar((2.97, 3.3, -2.0), (2.97, 3.3, 2.2), .06, 'walnut'); place(c, b, .5, 2.4, -2, .7)
    for k, n in enumerate(('pot', 'pan', 'pot', 'ladle', 'horseshoe', 'pot')): put(c, -1.6 + .78 * k, 1.99, -2.7, n, 30 * k, .72)
    for k, n in enumerate(('key', 'horseshoe', 'pan', 'pot', 'horseshoe', 'key', 'specs')): put(c, -1.7 + .68 * k, 2.89, -2.7, n, 10 + 40 * k if n == 'pan' else 0, .75)
    for k in range(9): put(c, -1.92, 2.9 - .02 * k, -1.8 + .47 * k, ('hinge', 'sickle', 'tongs', 'hinge', 'ladle', 'horseshoe', 'hinge', 'tongs', 'sickle')[k], 270, .62)
    for k in range(8): put(c, 2.92, 2.85, -1.8 + .5 * k, ('tongs', 'pan', 'hinge', 'horseshoe', 'ladle', 'hinge', 'sickle', 'pan')[k], 90, .6, 90 if k in (1, 7) else 0)
    c.set(-2, 1, 2, 'barrel[facing=up]'); c.set(-2, 1, 1, 'barrel[facing=up]'); c.set(2, 1, 2, 'composter')
    for k in range(16): put(c, -1.5 + .7 * rnd('nx', k) - .3, 2.0, 1.3 + 1.6 * rnd('nz', k), 'nail' if k % 3 else 'nail_bent', 40 * k, .7, 90)
    for k in range(9): put(c, 2.2 + .6 * rnd('hx', k), 1.55 + .3 * rnd('hy', k), 2.2 + .6 * rnd('hz', k), pick(('hinge', 'horseshoe', 'key', 'nail'), 'hh', k), 70 * k, .7, 40)
    say(c, -2, 2, -1, ['钉子 按斤算', '弯的半价', '直的可疑'], 'east', 'spruce'); say(c, 2, 2, -1, ['来自前七个村', '不找零'], 'west', 'spruce')
    c.chest(2, 1, -2, 'west', ['{Slot:%db,id:"minecraft:iron_nugget",count:%d}' % (k, 5 + k) for k in range(0, 27, 4)]); F.sack(c, -1.4, 1, -1.5, 'coal', .8); hang(c, 0, T.low[(0, 2)] - 1, 2, 'lantern', 0); light(c, 0, 3, -2, 7)
    return c, T


# ------------------------------------------------------------------ 10  the troupe that came after the rain
def sad(w):
    c, T = pitch(w, 'sad', 178, -42, 1, box_foot(4.5, 4.5, 1.2), ['light_gray', 'gray', 'light_gray', 'white'], ['dirty', 'mould', 'dirty', 'ash'], ('leather', 'rust'), a=0., wall=3.6, top=7.0, stripe=1.8, seed=91, patches=.3, wear=.9, p=1.15, val=('mould', 'dirty'), trim='ash',
                 flag=('ash', 'dirty'), curtain='dirty', reach=1.9, drop=.4)
    fl = free(T); T.lining(c, ['dirty', 'mould', 'dirty'], seed=3, frieze=('mould', 'dirty'), trim='ash', patches=.25); T.paper(c, ('dirty', 'rust', 'mould', .7), 'mould', 'ash', torn=.2)
    for x, z in fl: c.set(x, 0, z, pick(('mud', 'packed_mud', 'mud', 'mud'), 'sad', x // 2, z // 2))
    def pools(s, t, P):                                                          # sky in the footprints of nobody
        X, Z = P[..., 0], P[..., 2]; f = np.min([np.hypot((X - x) / rx, (Z - z) / rz) + .45 * (noise(X * 1.7, 0 * X, Z * 1.7, 1., 5) - .5) for x, z, rx, rz in ((-1.7, 2.3, 1.2, .8), (1.2, 1.6, 1.5, .75), (-2.0, -.6, .8, 1.0), (2.8, -.4, .7, .9), (.4, 3.6, .9, .5))], 0); im = tone('grey', 1.2 + 1.7 * noise(X * .8, 0 * X, Z * 3.2, 1., 6)); im[(noise(X * 1.1, 0 * X, Z * 5, 1., 7) > .77)] = CLOTH['steel'][3]; im[f > .88] = CLOTH['ash'][0]; im[f > 1] = 0; return im
    rug(c, 'sad', -3, -3, 4, 4.4, pools, y=1.014, at=(.5, 2.4, 1.5)); c.set(0, 0, 1, 'spruce_planks')
    for x in range(-1, 2): c.set(x, 0, 3, 'spruce_planks'); c.set(x, 0, 0, 'spruce_planks')
    # the same magnets, tired
    c.set(0, 1, -2, 'barrel[facing=up]'); pa.put(c, .5, 2.0, -1.5, 'magnet_ingots', yaw=8, scale=.75); put(c, 1.2, 1.0, -.6, 'nail_bent', 30, 1., 90); put(c, -.3, 1.0, -.4, 'nail', 80, 1., 90); put(c, .1, 1.01, -.2, 'hinge', 10, .9, 90)
    F.table(c, -2, 1, -2, 'south', 2, 1, 'spruce', 'trestle'); pb.put(c, -1.9, 2.05, -1.5, 'dentures_glass', 0, .3); pb.put(c, -1.2, 2.05, -1.6, 'dentures_glass', 60, .2); item(c, -1.5, 2.06, -1.2, 'copper_nugget', .22, 0, True); pa.put(c, 2.6, 1.0, -1.7, 'magnifying_glass', yaw=-30, scale=.8)
    people.put(c, -1.4, 1, -2.6, 'gypsy_man_d', 0, hat='straw'); F.chair(c, 2, 1, 1, 'north', 'ladder', 'spruce'); F.chair(c, -1, 1, 1, 'north', 'ladder', 'spruce', yaw=12); c.animal(2.3, 1, 2.6, 'wolf', 140, '{Sitting:1b,Silent:1b,variant:"minecraft:pale"}')
    b = Big('sadboard'); i = boards(86, 65, 'ash', 5, 9, lift=.9); frame_(i, 'dirty', 1); pb.latin(i, None, 16, 'IMANES', '3b372f', 'ROCKB.TTF', 14); pb.latin(i, None, 29, 'LOS DE SIEMPRE', '3b372f', 'game', 1); pb.latin(i, None, 43, 'VER LA DENTADURA', '6b2a3f', 'mini', 1); pb.latin(i, None, 55, '50 CENTAVOS', '6b2a3f', 'game', 1); es.picture('gyp_sadboard', '磁铁 还是那两块\n看牙 五十分'); b.quad((.2, 3.5, -2.94), (2.85, 3.35, -2.94), (2.75, 1.4, -2.9), (.1, 1.5, -2.9), pic(i), px=32, grow=0); place(c, b, 1.5, 2.6, -2.8, .7)
    pb.put(c, 3.97, 1.9, .6, 'poster_circus', 90, .9, extra='{view_range:.6f}'); say(c, -3, 2, 0, ['今日收入', '零', '（一颗钮扣）'], 'east', 'pale_oak', 'black')
    for x, z, k in ((3, 2, 2), (-3, 2, 1)): c.set(x, 1, z, f'water_cauldron[level={k}]'); w.emit(*c.ptc(x + .5, 3.6, z + .5), 'dripping_water', (.1, 0, .1), 0, 1, 16, 14)
    F.straw_mat(c, -3, 1, -2, 'east', 'gray'); c.set(3, 1, 0, 'barrel[facing=south]'); F.birdcage(c, 2, T.low[(2, 1)] - 1, 1, 'hanging', 0, 'waxed_copper', None); hang(c, 0, T.low[(0, -1)] - 1, -1, 'soul_lantern', 0); light(c, 0, 3, 2, 6); light(c, -2, 3, -1, 5)
    c.lectern(2, 1, 3, 'west', '流水账', '末代团长', ['马孔多。雨停第三天。\n\n磁铁：没人记得见过。\n我们也没提。', '放大镜：太阳不够大。\n\n假牙：一位老先生看了很久，\n说他认识一个人也有。\n没付钱。', '收入：钮扣一颗。\n支出：把钮扣缝上。']); return c, T


# ------------------------------------------------------------------ 11  the presents for Jose Arcadio Buendia
def lab(w):
    c, T = pitch(w, 'lab', 116, -66, 2, box_foot(3.5, 4.5, .8), ['green', 'lime', 'green', 'brown'], ['green', 'mustard', 'green', 'leaf'], ('plum', 'crimson'), a=1.6, wall=4.0, top=8.2, sag=.5, stripe=1.55, seed=101, patches=.15, val=('plum', 'mustard'), flag=('plum', 'gold'), curtain='plum', reach=1.4)
    T.opening(c, -1, 0, 3, 'w'); fl = free(T); T.lining(c, ['mustard', 'leaf', 'linen', 'leaf'], seed=3, frieze=('plum', 'mustard')); T.paper(c, ('leaf', 'gold', 'plum', .85, 'ring'), 'walnut', 'gold'); [c.set(x, 0, z, 'spruce_planks' if (x + z) % 5 else 'stripped_spruce_wood') for x, z in fl]; F.rug(c, -1, -1, 1, 1, 1, 'green')
    F.athanor(c, 2, 1, -3, 'south'); F.table(c, 0, 1, -3, 'south', 3, 1, 'dark_oak'); pa.put(c, -.4, 2.05, -2.5, 'alembic', yaw=0, scale=.72); pa.put(c, .75, 2.05, -2.5, 'retort_stand', yaw=0); F.flasks(c, 1.35, 2.05, -2.3, 2, .4); light(c, 0, 3, -3, 10)
    F.shelf_row(c, 0, 3, -3, 'south', 3, 1, 'dark_oak', (F.bottle(0x7a3cc0), F.bottle(0x2f9f6f), F.bottle(0xd08a20), 'glass_bottle', 'amethyst_shard', 'redstone', 'glowstone_dust'))
    # seven metals in seven boxes
    F.table(c, 2, 1, 0, 'west', 3, 1, 'dark_oak'); names = (('金', 'gold_block'), ('银', 'iron_block'), ('铜', 'waxed_copper_block'), ('铁', 'gray_concrete'), ('锡', 'light_gray_concrete'), ('铅', 'polished_deepslate'), ('汞', None))
    for k, (n, m) in enumerate(names):
        z = -.85 + .45 * k; bit(c, 2.5, 2.05, z, 'spruce_planks', (.4, .1, .4)); bit(c, 2.5, 2.13, z, m, (.24, .16, .24), 20 * k) if m else put(c, 2.5, 2.14, z, 'mercury', 0, .8); label(c, 2.24, 2.06, z, n, .5, 90, '#f3dfb0')
    say(c, 2, 3, 0, ['七种金属', '七颗行星', '一只锅'], 'west', 'dark_oak', 'yellow'); c.set(-2, 1, -2, 'cauldron'); c.set(-2, 1, 2, 'dark_oak_planks'); pa.put(c, -1.5, 2.0, 2.5, 'astrolabe', yaw=-60); pb.put(c, -1.6, 2.02, 2.05, 'candlestick'); say(c, -2, 2, 1, ['礼品 勿拆', '收件人', '布恩迪亚'], 'east', 'dark_oak', 'yellow')
    bit(c, -1.5, 1.62, -1.5, 'brown_terracotta', (.7, .1, .7)); label(c, -1.02, 1.2, -1.5, '三十枚金币的锅巴', .34, 270, '#f3dfb0'); c.set(-2, 1, -3, 'barrel[facing=up]'); pa.put(c, -1.5, 2.0, -2.5, 'book_stack', yaw=20)
    c.set(2, 1, 3, 'chest[facing=west]'); pa.put(c, 1.4, 1.06, 2.9, 'compass_box', yaw=30, scale=.5)
    c.lectern(-1, 1, 3, 'north', '炼金说明书', '梅尔基亚德斯', ['装箱单\n\n火炉 一（会冒烟）\n长颈瓶 一（会碎）\n蒸馏器 一（自制）\n哲学家的蛋 一（未孵）', '用法\n\n把妻子的金币放进锅里。\n加热。\n把锅巴给妻子看。', '保修\n\n三天之内变不成金子的，\n可以换成耐心。'])
    hang(c, 0, T.low[(0, 1)] - 1, 1, 'lantern', 1); light(c, -1, 3, 0, 6); w.emit(*c.ptc(2.5, 4.0, -2.5), 'smoke', (.03, .1, .03), .004, 1, 12, 14); return c, T


# ------------------------------------------------------------------ the ground
RING = (146, -70.5, 20.5, 15.)                                                   # middle and half axes of the trodden ring


def relief(w):
    """The camp stands level; only King Solomon gets a mound, and the west edge keeps its bank."""
    H = w.height; W0, Z0 = 512, 512
    for z in range(-112, -33):
        for x in range(108, 187):
            q = ((x - 146) / 12.2) ** 4 + ((z + 100.6) / 13.0) ** 4 + (rnd('rl', x // 2, z // 2) - .5) * .22; bank = x + 2.2 * rnd('bk', z // 3)
            t = G + 1 if q < 1 else G + 1 if bank < 109.4 or x < 124 and z < -110.5 + 1.5 * rnd('bn', x // 3) else G; h = int(H[z + Z0, x + W0]); c = w.a[:, z + Z0, x + W0]
            if t == h: continue
            top = c[h]; c[min(h, t):max(h, t) + 1] = S('dirt'); c[t + 1:max(h, t) + 4] = 0; c[t] = top; H[z + Z0, x + W0] = t


# ------------------------------------------------------------------ 12  wagons and the lives in them
def melquiades_home(w):
    """His own wagon: a scholar's cell on wheels, with the wall of maps, the bed he has died in and the glass he keeps his teeth in."""
    c = w.frame(116, G, -78); W = Wagon(c, 'melquiades', 8, 4, 'green', 'plum', ('night', 'plum'), 'dark_oak', 'green_terracotta', 1, ((0, 'w', 'plum'), (0, 'e', 'plum'), (2, 'e', 'plum')), 'dark_oak', ['moon', 'star', 'hand', 'sun', 'bird', 'rose'], chimney=(1, -3))
    x0, x1, z0, z1 = W.x0, W.x1, W.z0, W.z1                                      # -2..1, -4..3
    F.rug(c, -1, -2, 0, 2, 2, 'persian')
    # bed across the back, books below, curtain
    for x in range(-2, 2): c.set(x, 2, z0, 'bookshelf' if x in (-1, 1) else 'barrel[facing=south]')
    for x in range(-2, 2): c.set(x, 3, z0, 'white_carpet')
    bit(c, 0, 3.06, -3.5, 'white_wool', (3.9, .16, .94)); bit(c, .35, 3.2, -3.47, 'purple_wool', (3.1, .12, .98)); bit(c, -1.55, 3.2, -3.5, 'white_wool', (.6, .2, .72)); bit(c, .8, 3.31, -3.45, 'green_wool', (1.0, .05, .99))
    b = Big('melq_in'); cu = cloth(['plum'], 9, 3, .1, ('gold',), fold=1.6, seam=False)
    for k in range(3): b.quad((-2 + k * .33, 5.4, -2.95 + .05 * (k % 2)), (-1.67 + k * .33, 5.4, -2.95 + .05 * ((k + 1) % 2)), (-1.72 + k * .28, 3.2, -2.95 + .05 * ((k + 1) % 2)), (-2 + k * .28, 3.2, -2.95 + .05 * (k % 2)), lambda s, t, P: cu(k * .33 + s * .33, t * 2.2, P), grow=0)
    va = scallops(['plum', 'mustard'], .8, 3, .42, 2)
    b.quad((-2, 5.48, -2.92), (2, 5.48, -2.92), (2, 4.95, -2.92), (-2, 4.95, -2.92), lambda s, t, P: va(s * 4, t * .53, P), grow=0)
    dado(b, -2, 2, z0, z1 + 1, 'walnut', 'gold', wall=('olive', 'mustard', 'green', .7, 'star'), windows=W.windows); ends(b, -2, 2, z0, z1 + 1, 'walnut', 'gold', ('olive', 'mustard', 'green', .7, 'star'), (-1, 1))
    for k in range(5): b.bar((-2, 5.38, -3 + 1.6 * k), (2, 5.38, -3 + 1.6 * k), (.14, .14), 'walnut')
    # maps, pinned one over the other
    def chart(i, sea, land, name):
        h, q = i.shape[:2]; i[:] = pb.rgba('dcbf79'); i[2:-2, 2:-2] = pb.rgba(sea); [pb.disc(i, q * rnd(name, k, 1), h * rnd(name, k, 2), 3 + 9 * rnd(name, k, 3), 2 + 7 * rnd(name, k, 4), land) for k in range(6)]; i[2:-2:8, 2:-2:2] = pb.rgba('b98a4a'); i[2:-2:2, 2:-2:8] = pb.rgba('b98a4a'); star(i, q - 9, 9, 6, 'a82429', 8, .4); return i
    place(c, b, 0, 4.2, -.6, .8)
    m1, m2, m3 = chart(pb.canvas(59, 40), 'c9e2ef', 'c9a45c', 'a'), chart(pb.canvas(40, 53), 'a5cbe3', '9ac355', 'b'), chart(pb.canvas(37, 32), 'f5ebd2', 'e2805f', 'c'); pb.latin(m1, None, 34, 'PORTUGAL', '7f1624', 'game', 1); pb.latin(m2, None, 43, 'AQUÍ', '7f1624', 'game', 1); pb.latin(m3, None, 27, 'Y AQUÍ', '7f1624', 'game', 1)
    for n, zh, m, px, x, q in (('a', '葡萄牙', m1, 32, -1.7, ((-1.95, 4.65, -1.0), (-1.95, 4.6, -2.8), (-1.95, 3.35, -2.8), (-1.95, 3.4, -1.0))), ('b', '此处', m2, 33, -1.7, ((-1.94, 4.6, 2.9), (-1.94, 4.6, 1.7), (-1.94, 3.0, 1.7), (-1.94, 3.0, 2.9))), ('c', '还有', m3, 32, 1.7, ((1.95, 4.62, -2.9), (1.95, 4.62, -1.75), (1.95, 3.65, -1.75), (1.95, 3.65, -2.9)))):
        b = Big('melq_map_' + n); es.picture('gyp_melq_map_' + n, zh); b.quad(*q, pic(m), px=px, grow=0); place(c, b, x, q[2][1] + .5, (q[0][2] + q[1][2]) / 2, .8)
    c.painting(1, 4, 1, 'west', 'macondo:flat_earth_orange')
    # the desk under the east window, everything he will give away
    for z in (-1, 0, 1): c.set(1, 2, z, 'dark_oak_slab[type=top]')
    c.set(1, 2, -1, 'barrel[facing=west]'); pb.put(c, 1.45, 3.0, -.55, 'dentures_glass', 20, .32, extra='{view_range:.8f}'); pa.put(c, 1.45, 3.0, .15, 'parchments', yaw=90, scale=.5); pa.put(c, 1.5, 3.0, .85, 'sextant', yaw=80, scale=.42); pa.put(c, 1.55, 3.0, 1.5, 'compass_box', yaw=100, scale=.34); pb.put(c, 1.72, 3.0, -.05, 'candlestick'); light(c, 1, 3, 0, 9)
    F.chair(c, 0, 2, 0, 'east', 'velvet', seat='green', yaw=-14); 
    c.set(-2, 2, 0, 'barrel[facing=up]'); c.set(-2, 2, -1, 'dark_oak_planks'); pa.put(c, -1.5, 3.0, -.5, 'astrolabe', yaw=-80, scale=.55); pa.put(c, -1.5, 3.0, .5, 'suitcase_gypsy', yaw=-90, scale=.55)
    c.set(-2, 2, 2, 'cauldron'); c.set(-2, 2, 3, 'dark_oak_planks'); pa.put(c, -1.5, 3.0, 3.45, 'book_stack', yaw=-70); pa.put(c, 1.2, 2.0, 3.3, 'water_pipe', yaw=60, scale=.55)
    hat(c, 1.5, 3.62, 3.75, 'raven', .74, 200); bit(c, 1.86, 3.0, 2.86, 'green_wool', (.1, .8, .55)); bit(c, 1.83, 3.72, 2.86, 'yellow_wool', (.1, .08, .3))
    for k, (x, z, i) in enumerate(((-1.0, -1.4, 'dried_kelp'), (.9, -1.4, 'feather'), (-.9, 1.8, 'sweet_berries'), (.6, 3.2, 'dead_bush'), (1.2, .2, 'bone'))): item(c, x, 4.95, z, i, .45, 40 * k)
    c.set(-1, 4, 1, 'lantern[hanging=true]'); light(c, 0, 4, -2, 6); light(c, 0, 4, 3, 7)
    c.lectern(-2, 2, 1, 'east', '死亡记录', '梅尔基亚德斯', ['在新加坡死于热病。\n\n葬在爪哇海，很深。\n有收据。', '回来的理由：\n\n那边没有人说话。', '注意\n\n如果有人问我的牙为什么又长回来了，\n把杯子藏好。'])
    say(c, 1, 4, W.z1 + 2, ['死过一次', '现在营业'], 'south', 'dark_oak', 'yellow'); return c, W


def family_home(w):
    """Seven people and a hen in a wagon for three."""
    c = w.frame(119, G, -37, 3); W = Wagon(c, 'family', 7, 3, 'crimson', 'teal', ('green', 'leaf'), 'spruce', 'red_terracotta', 2, ((-1, 'w', 'mustard'), (1, 'w', 'mustard'), (0, 'e', 'mustard')), 'spruce', ['rose', 'horse', 'bird', 'sun', 'rose'], chimney=(1, -3))
    F.rug(c, 0, -1, 0, 2, 2, 'wayuu', 'stripes')
    # three decks of beds at the back
    for y, col, cov in ((2.45, 'orange', 'yellow'), (3.55, 'light_blue', 'red'), (4.6, 'lime', 'purple')): bit(c, .5, y - .1, -2.5, 'spruce_planks', (2.96, .1, .96)); bit(c, .5, y, -2.5, 'white_wool', (2.9, .12, .9)); bit(c, .7, y + .12, -2.48, col + '_wool', (2.2, .1, .94)); bit(c, -.65, y + .12, -2.5, cov + '_wool', (.45, .15, .7))
    c.fill(-1, 2, -3, 1, 2, -3, 'spruce_slab[type=bottom]'); b = Big('family_in'); [b.bar((x, 2, -1.98), (x, 5.4, -1.98), .09, 'oak') for x in (-.94, 1.94)]; [b.bar((1.94, y, -1.98), (1.45, y, -1.98), .06, 'oak') for y in (2.4, 2.8, 3.2, 3.6, 4.0, 4.4)]; b.bar((1.45, 2, -1.98), (1.45, 4.7, -1.98), .07, 'oak')
    ln = cloth(['linen', 'pink', 'sky', 'mustard'], .5, 3, 0, seam=False); b.rope((-.95, 4.9, 1.6), (1.95, 4.9, .4), .12, .025)
    for k in range(5): u = .12 + .17 * k; x = -.95 + 2.9 * u; z = 1.6 - 1.2 * u; b.quad((x - .16, 4.82, z + .07), (x + .16, 4.82, z - .07), (x + .16, 4.4 - .1 * (k % 2), z - .07), (x - .16, 4.4 - .1 * (k % 2), z + .07), lambda s, t, P: ln(k * .5 + s * .4, t * .4, P), grow=0)
    dado(b, -1, 2, -3, 4, 'teal', 'crimson', wall=('coral', 'linen', 'green', .6), windows=W.windows); ends(b, -1, 2, -3, 4, 'teal', 'crimson', ('coral', 'linen', 'green', .6), (0, 1))
    place(c, b, .5, 3.6, -.4, .7)
    # stove side
    c.set(1, 2, 2, 'furnace[facing=west,lit=true]'); c.set(1, 3, 2, 'iron_trapdoor[half=bottom,facing=west]'); F.pot(c, 1.5, 3.2, 2.5, .5, True); pa.put(c, 1.3, 3.2, 2.15, 'coffee_pot', yaw=30, scale=.24); F.pan(c, 1.93, 4.1, 2.3, .4, yaw=90); F.pan(c, 1.93, 4.0, 2.8, .3, 'polished_blackstone', yaw=90)
    c.set(-1, 2, 1, 'spruce_slab[type=top]'); c.set(-1, 2, 2, 'spruce_slab[type=top]'); pa.put(c, -.5, 3.0, 1.4, 'bread_basket', yaw=80, scale=.36); [item(c, -.55 + .2 * (k % 2), 3.02, 1.85 + .16 * k, 'bowl', .28, 50 * k, True) for k in range(5)]; item(c, -.7, 3.05, 2.2, 'carrot', .3, 40, True)
    b = Big('cradle')                                                            # cradle hung from the roof
    b.quad((1.0, 3.35, -.3), (1.0, 3.35, .9), (1.12, 2.85, .8), (1.12, 2.85, -.2), lambda s, t, P: tone('wicker', 3.2 + ((s * 20).astype(int) + (t * 8).astype(int)) % 2)); b.quad((1.75, 3.35, .9), (1.75, 3.35, -.3), (1.63, 2.85, -.2), (1.63, 2.85, .8), lambda s, t, P: tone('wicker', 3.2 + ((s * 20).astype(int) + (t * 8).astype(int)) % 2)); b.quad((1.1, 3.2, -.25), (1.65, 3.2, -.25), (1.65, 3.12, .85), (1.1, 3.12, .85), lambda s, t, P: cloth(['mustard', 'crimson'], .2, 3, 0, seam=False)(s, t, P))
    for z in (-.3, .9): b.quad((1.0, 3.35, z), (1.75, 3.35, z), (1.63, 2.85, z), (1.12, 2.85, z), lambda s, t, P: tone('wicker', 3.2 + ((s * 12).astype(int) + (t * 8).astype(int)) % 2)); b.rope((1.0, 3.35, z), (1.37, 5.35, .3), 0, .03); b.rope((1.75, 3.35, z), (1.37, 5.35, .3), 0, .03)
    b.bar((1.37, 3.25, -.12), (1.37, 3.36, -.02), .2, 'skin'); place(c, b, 1.3, 3.9, .3, .6)
    people.put(c, .2, 2, .6, 'gypsy_woman', -60); c.animal(.6, 3.68, -2.35, 'cat', 30, '{variant:"minecraft:calico",Sitting:1b,Silent:1b}'); F.shelf(c, -1, 4, -1, 'east', ['bread', 'honey_bottle', 'apple'], 'spruce'); say(c, -1, 3, 2, ['睡觉轮流', '先到先睡', '爷爷除外'], 'east', 'spruce')
    light(c, 0, 4, 0, 9); light(c, 0, 3, 2, 7); c.set(0, 4, 1, 'lantern[hanging=true]'); pa.put(c, -.55, 2.0, 3.4, 'suitcase', yaw=80, scale=.5); item(c, .8, 2.04, .1, 'stick', .3, 10, True); return c, W


def musicians_home(w):
    c = w.frame(178, G, -109, 1); W = Wagon(c, 'musicians', 7, 3, 'blue', 'mustard', ('crimson', 'rust2'), 'oak', 'blue_terracotta', 3, ((-1, 'w', 'crimson'), (1, 'e', 'crimson')), 'oak', ['star', 'moon', 'bird', 'rose'], chimney=(-1, -3))
    F.rug(c, 0, -1, 0, 2, 2, 'persian', 'stripes'); [c.set(x, 2, -3, 'barrel[facing=south]') for x in (-1, 0, 1)]; bit(c, .5, 3.0, -2.5, 'white_wool', (2.9, .18, .92)); bit(c, .8, 3.18, -2.47, 'orange_wool', (2.2, .1, .96)); bit(c, -.6, 3.18, -2.5, 'red_wool', (.5, .18, .7))
    b = Big('music_in'); [b.bar((-1, 5.38, -3 + 1.7 * k), (2, 5.38, -3 + 1.7 * k), .12, 'oak') for k in range(5)]
    dado(b, -1, 2, -3, 4, 'mustard', 'blue', wall=('night', 'gold', 'sky', .75, 'star'), windows=W.windows); ends(b, -1, 2, -3, 4, 'mustard', 'blue', ('night', 'gold', 'sky', .75, 'star'), (0, 1))
    for k in range(5):                                                           # notes that did not fit into the song
        i = pb.canvas(20, 26, 'f5ebd2', 255); i[4::5] = pb.rgba('a08763'); [pb.disc(i, 3 + 5 * q, 5 + 14 * rnd('nt', k, q), 1.8, 1.4, '21161a') for q in range(4)]; y = 4.55 - .25 * (k % 2); z = -1.6 + .62 * k; b.quad((-.96, y, z + .5), (-.96, y + .03, z), (-.96, y - .6, z), (-.96, y - .62, z + .5), pic(i), px=40, grow=0)
    place(c, b, .5, 4.4, 0, .7); put(c, -.5, 2.0, .2, 'kettledrum', 0, .62); put(c, -.45, 2.0, 1.15, 'kettledrum', 40, .5); put(c, 1.86, 4.1, -1.3, 'tambourine', 90, 1.1); put(c, 1.86, 3.5, -.4, 'pipe', 90, 1.1); pb.put(c, 1.5, 2.95, .55, 'accordion', 90, .3); c.set(1, 2, 0, 'oak_slab[type=top]'); c.set(1, 2, 2, 'oak_slab[type=top]'); c.set(1, 2, 3, 'barrel[facing=up]')
    pa.put(c, 1.45, 3.0, 2.6, 'music_box', yaw=90, scale=.36); item(c, 1.5, 3.02, 3.3, 'glass_bottle', .35, 20, True); F.hat_stand(c, -1, 2, 3, 'hat_plume'); c.lectern(-1, 2, -1, 'east', '曲目', '乐队', ['一、进村（很响）\n二、出村（更响）\n三、收钱的时候（轻一点）', '四、有人哭的时候\n（同第一首，慢一倍）', '规定\n\n鼓手不许睡在鼓上。\n笛手不许说鼓手。'])
    c.set(0, 4, 1, 'lantern[hanging=true]'); light(c, 0, 4, -1, 8); light(c, 0, 3, 3, 6); item(c, .3, 3.32, -2.4, 'bread', .4, 60, True); return c, W


def bride_home(w):
    """Bridal wagon: wedding at noon, the groom juggles knives."""
    c = w.frame(184, G, -99, 0); W = Wagon(c, 'bride', 7, 3, 'pink', 'crimson', ('linen', 'pink'), 'birch', 'pink_terracotta', 4, ((-1, 'w', 'white'), (1, 'w', 'white')), 'birch', ['rose', 'bird', 'rose', 'star'], chimney=None, shafts=False)
    F.rug(c, 0, -1, 0, 2, 2, 'rose', 'stripes'); [c.set(x, 2, -3, 'birch_slab[type=top]') for x in (-1, 0, 1)]; bit(c, .5, 3.0, -2.5, 'white_wool', (2.9, .22, .92)); bit(c, .5, 3.22, -2.47, 'pink_wool', (2.92, .08, .98)); [bit(c, x, 3.25, -2.62, 'white_wool', (.6, .2, .5)) for x in (-.4, 1.4)]; 
    b = Big('bride_in'); g = cloth(['white', 'pink'], .5, 3, 0, fold=1.8, seam=False)
    for k in range(6): x0, x1 = -1 + k * .5, -.5 + k * .5; b.quad((x0, 5.45, -1.98), (x1, 5.45, -1.98), (x1, 4.9 - .35 * abs(k + 1 - 3), -1.95), (x0, 4.9 - .35 * abs(k - 3), -1.95), lambda s, t, P: g(k * .5 + s * .5, t * .8, P), grow=0)
    d = cloth(['white'], 9, 4, 0, fold=2, seam=False)                            # the dress on its hook
    b.quad((1.93, 4.75, .9), (1.93, 4.75, .5), (1.93, 3.9, .55), (1.93, 3.9, .85), lambda s, t, P: d(s * .4, t, P), grow=0); b.quad((1.9, 3.9, .95), (1.9, 3.9, .45), (1.72, 2.1, .1), (1.72, 2.1, 1.3), lambda s, t, P: d(s, 1 + t * 1.8, P), grow=0); b.bar((1.93, 4.6, 1.15), (1.93, 4.6, .25), .1, 'linen'); b.bar((1.95, 4.9, .7), (1.95, 4.72, .7), .04, 'gold')
    dado(b, -1, 2, -3, 4, 'coral', 'linen', wall=('linen', 'pink', 'leaf', .5), windows=W.windows); ends(b, -1, 2, -3, 4, 'coral', 'linen', ('linen', 'pink', 'leaf', .5), (0, 1))
    for k in range(8): b.rope((-1 + 3 * k / 7, 5.3, 3.7), (-1 + 3 * k / 7, 5.05, 3.7), 0, .03, 'pink')
    place(c, b, .5, 3.9, .2, .7); c.set(-1, 2, 1, 'birch_slab[type=top]'); c.set(-1, 2, 0, 'birch_slab[type=top]'); put(c, -.85, 3.0, .9, 'mirror', 270, .8); pb.put(c, -.4, 3.0, .35, 'candlestick'); light(c, -1, 3, 0, 9); [item(c, -.35, 3.02, 1.1 + .22 * k, i, .24, 60 * k, True) for k, i in enumerate(('gold_nugget', 'pink_petals', 'gold_ingot'))]; F.chair(c, 0, 2, 0, 'west', 'cane', yaw=10)
    people.put(c, .7, 2, 1.7, 'gypsy_woman_b', 100); c.set(-1, 2, 3, 'potted_pink_tulip'); c.set(1, 2, 3, 'chest[facing=west]'); [item(c, 1.55, 2.95 + .03 * k, 3.4, 'iron_sword', .5, 30 * k, True) for k in range(3)]; say(c, 1, 3, 2, ['新郎练刀', '勿在此时', '叫他名字'], 'west', 'birch', 'black'); c.set(0, 4, 2, 'lantern[hanging=true]'); light(c, 0, 4, -1, 7); [item(c, .2 + .7 * rnd('bp', k), 2.05, -.8 + 3 * rnd('bq', k), 'pink_petals', .3, 40 * k, True) for k in range(6)]; return c, W


def snake(w):
    """The man who did not listen to his parents, and the man who listens to him."""
    c = w.frame(177, G, -87, 1); W = Wagon(c, 'snake', 9, 3, 'mustard', 'green', ('leaf', 'mould'), 'dark_oak', 'yellow_terracotta', 5, ((-4, 'e'), (-3, 'e'), (-2, 'e'), (-1, 'e'), (3, 'w', 'green')), 'dark_oak', ['hand', 'star', 'moon', 'sun'], chimney=(1, 3))
    c.fill(-1, 2, 0, 1, 4, 0, 'yellow_terracotta'); c.door(0, 2, 0, 'north', 'copper', 'left')
    for z in range(-4, 0): c.set(2, 3, z, 'iron_bars'); c.set(2, 4, z, 'iron_bars')
    for x in range(-1, 2):
        for z in range(-4, 0): rnd('sn', x, z) < .8 and c.set(x, 1, z, 'dark_oak_slab[type=top]')
    b = Big('snake_in')
    for k in range(26): x, z = -.95 + 2.9 * rnd('hy', k), -3.95 + 3.9 * rnd('hz', k); a = 6 * rnd('ha', k); b.bar((x, 2.03, z), (x + .35 * math.cos(a), 2.05 + .05 * (k % 3), z + .35 * math.sin(a)), (.05, .02), 'straw')
    i = pb.canvas(51, 33, 'f5ebd2', 255); frame_(i, 'gold', 1); pb.latin(i, None, 10, 'ESCUELA', '5a2018', 'game', 1); pb.latin(i, None, 18, 'CONDUCTA:', '5a2018', 'mini', 1); pb.latin(i, None, 28, 'REGULAR', 'a82429', 'game', 1); q = Big('diploma'); es.picture('gyp_diploma', '小学 品行丙'); q.quad((-.97, 4.5, -1.1), (-.97, 4.5, -2.6), (-.97, 3.55, -2.6), (-.97, 3.55, -1.1), pic(i), px=34, grow=0); place(c, q, -.6, 4.0, -1.85)
    b.rope((-.95, 4.75, -3.2), (1.9, 4.75, -3.6), .15, .03); j = pb.canvas(20, 14, 'fdf8e8', 255); j[4::3, 2:-2] = pb.rgba('8a7a6a')
    for k in range(4): x = -.5 + .62 * k; b.quad((x - .2, 4.62, -3.3 - .06 * k), (x + .2, 4.62, -3.36 - .06 * k), (x + .2, 4.3, -3.36 - .06 * k), (x - .2, 4.3, -3.3 - .06 * k), pic(j), px=40, grow=0)
    tl = pb.canvas(92, 40)
    for k in range(58): x_, y_ = 3 + (k % 5) * 3 + (k // 5 % 4) * 22, 3 + (k // 20) * 13; pb.line(tl, x_, y_, x_, y_ + 8, '5b3a1c') if k % 5 < 4 else pb.line(tl, x_ - 13, y_ + 7, x_ - 1, y_ + 1, '5b3a1c')
    b.quad((1.9, 4.7, -.03), (-.9, 4.7, -.03), (-.9, 4.0, -.03), (1.9, 4.0, -.03), pic(tl), px=33, both=False, grow=0); b.quad((-.97, 3.35, -.3), (-.97, 3.35, -1.1), (-.97, 2.75, -1.1), (-.97, 2.75, -.3), pic(tl[:, :46]), px=40, both=False, grow=0)
    dado(b, -1, 2, 1, 5, 'green', 'crimson', wall=('mustard', 'green', 'leaf', .55, 'diamond'), windows=W.windows[-1:]); ends(b, -1, 2, 1, 5, 'green', 'crimson', ('mustard', 'green', 'leaf', .55, 'diamond'), (0, 1)); b.el.pop(-2); b.quad((-1, 4.95, 1.015), (2, 4.95, 1.015), (2, 4, 1.015), (-1, 4, 1.015), (lambda pp: lambda s, t, P: pp(P[..., 0] + 1, 4.95 - P[..., 1]))(paper('mustard', 'green', 'leaf', .55, 'diamond')), px=24, both=False, grow=0); place(c, b, .5, 4.0, -2, .7); put(c, .45, 2.0, -2.3, 'snakeman', -60, .78, view=1.2); c.click(.45, 2.0, -2.3, 'mac_gyp_snake', 1.7, 2.6)
    c.set(-1, 2, -4, 'cauldron'); c.set(-1, 2, -4, 'water_cauldron[level=2]'); item(c, 1.5, 2.04, -.6, 'leather_boots', .5, 30, True); F.table_low(c, -1, 2, -1, 'east', 1, 'spruce'); item(c, -.45, 2.58, -.5, 'writable_book', .4, 100, True); item(c, -.7, 2.6, -.3, 'feather', .3, 40, True); item(c, -.62, 2.58, -.8, 'ink_sac', .2, 0, True); item(c, 1.2, 2.04, -3.6, 'bowl', .4, 0, True); item(c, 1.28, 2.06, -3.6, 'egg', .22, 0, True); light(c, 0, 4, -2, 9); light(c, 1, 2, -1, 5)
    # keeper's half
    F.rug(c, 0, 1, 0, 4, 2, 'wayuu'); F.shelf(c, -1, 4, 1, 'east', [F.bottle(0x3f9f4f), F.bottle(0xc9b030), F.bottle(0x7a2f2f)], 'dark_oak'); pb.put(c, 1.45, 3.0, 1.5, 'snake', 90, .24); c.set(1, 2, 1, 'barrel[facing=up]'); c.set(1, 2, 2, 'dark_oak_slab[type=top]'); bit(c, 1.5, 3.0, 2.5, 'glass', (.4, .5, .4)); pb.put(c, 1.5, 3.03, 2.5, 'snake', 70, .11)
    c.fill(-1, 2, 3, -1, 2, 4, 'dark_oak_slab[type=bottom]'); bit(c, -.5, 2.5, 4.0, 'white_wool', (.92, .14, 1.9)); bit(c, -.5, 2.64, 3.8, 'green_wool', (.95, .08, 1.4)); bit(c, -.5, 2.64, 4.7, 'white_wool', (.7, .14, .4)); put(c, 1.5, 2.96, 3.45, 'pipe', 40, 1.1); c.set(1, 2, 3, 'dark_oak_slab[type=top]')
    c.lectern(1, 2, 4, 'west', '喂养须知', '捕蛇人', ['早：鸡蛋一枚\n午：鸡蛋一枚\n晚：不许看书，容易想家', '他识字。\n\n别在笼前谈论手提包。', '母亲来信四封。\n都写着：早就跟你说过。']); c.set(0, 4, 3, 'lantern[hanging=true]'); light(c, 0, 4, 1, 7)
    people.put(w, 178.5, G + 1, -81.6, 'gypsy_man_c', 200, hat='vueltiao'); w.set(174, G + 1, -83, 'spruce_fence'); w.sign(174, G + 2, -83, ['不听父母的话', '变成了蛇', '还是不听'], rot=0, wood='dark_oak', color='yellow'); return c, W


# ------------------------------------------------------------------ 13  the magnets, stopped in the middle of the act
def magnets(w):
    """A model kitchen without a front wall; everything iron in it is on its way to two ingots on a barrel."""
    c = w.frame(118, G, -55, 3); r = c.w.rng
    for x in range(-5, 6):
        for z in range(-5, 1): c.set(x, 0, z, 'spruce_planks' if z > -5 and (x * 3 + z) % 7 else 'packed_mud')
        for y in range(1, 4):
            if (x, y) in ((-3, 3), (1, 2), (3, 3), (4, 3), (-1, 3)): continue
            c.set(x, y, -5, 'packed_mud' if y == 1 else 'mud_bricks' if rnd('mw', x, y) < .25 else 'brown_mushroom_block')
    for x in (-5, 5):
        for z in (-4, -3, -2): c.set(x, 1, z, 'packed_mud'); z < -2 and c.set(x, 2, z, 'brown_mushroom_block')
        c.set(x, 3, -4, 'mud_brick_stairs[facing=north]'); c.fill(x, 1, 0, x, 4, 0, 'spruce_log'); c.fill(x, 4, -5, x, 4, -1, 'spruce_log[axis=z]')
    c.fill(0, 4, -5, 0, 4, 0, 'spruce_log[axis=z]'); c.fill(-5, 4, -5, 5, 4, -5, 'stripped_spruce_log[axis=x]')
    F.hearth(c, -3, 1, -4, 'south'); F.table(c, 2, 1, -2, 'south', 3, 1, 'spruce'); F.chair(c, 1, 1, -1, 'north', 'ladder', 'spruce', yaw=20); F.water_jars(c, 4, 1, -4, 'south'); F.sack(c, .2, 1, -3.4, 'maize', .8); F.sack(c, -.6, 1, -3.6, 'beans', .7)
    pa.put(c, 2.2, 2.05, -1.5, 'bread_basket', yaw=10, scale=.4); item(c, 3.2, 2.07, -1.4, 'bowl', .35, 0, True); c.set(-5, 2, -2, 'potted_fern'); F.straw_mat(c, -1, 1, -3, 'south', 'red')
    b = Big('magnets')                                                           # the awning over the kitchen
    st = cloth(['crimson', 'mustard'], 1.3, 8, .16, ('linen', 'teal')); X = [-6.6 + 1.32 * k for k in range(11)]; Z = (-6.2, -4.4, -2.4, -.2, 1.6); H = lambda x, z: 6.9 - .045 * x * x * .6 - .16 * (z + 2.3) ** 2 * .55 + .25 * math.sin(x * 1.3)
    for x0, x1 in zip(X, X[1:]):
        for z0, z1 in zip(Z, Z[1:]): b.quad((x0 + .5, H(x0, z0), z0 + .5), (x1 + .5, H(x1, z0), z0 + .5), (x1 + .5, H(x1, z1), z1 + .5), (x0 + .5, H(x0, z1), z1 + .5), lambda s, t, P: st((round((x0 + 6.6) / 1.32) + .01 + s * .98) * 1.3, z0 + t * (z1 - z0) + 8, P))
    v = scallops(['linen', 'teal'], 1.32, 3, .6, 2)
    for x0, x1 in zip(X, X[1:]): b.quad((x0 + .5, H(x0, 1.6), 2.13), (x1 + .5, H(x1, 1.6), 2.13), (x1 + .5, H(x1, 1.6) - .75, 2.2), (x0 + .5, H(x0, 1.6) - .75, 2.2), lambda s, t, P: v((x0 + 6.6) + s * 1.32, t * .75, P), grow=0)
    for sx in (-1, 1):
        for z, o in ((-6.2, -1.6), (1.6, 1.7)): h = H(sx * 6.5, z) + .5; b.bar((.5 + sx * 6.5, 1, z + .5), (.5 + sx * 6.5, h, z + .5), .16, 'oak'); b.bar((.5 + sx * 6.5, h, z + .5), (.5 + sx * 6.5, h + .25, z + .5), .26, 'gold'); q = (.5 + sx * 8.0, 1.05, z + .5 + o); b.bar((.5 + sx * 6.5, h - .2, z + .5), q, .045, TWIST); b.bar((q[0], .8, q[2]), (q[0], 1.4, q[2]), .09, 'oak')
    b.flag(.5 + 6.5, H(6.5, 1.6) + .7, 2.1, 1.3, ('crimson', 'gold'), 40); b.flag(.5 - 6.5, H(6.5, 1.6) + .7, 2.1, 1.3, ('teal', 'linen'), 60)
    i = boards(154, 63, 'crimson', 4, 12); frame_(i, 'gold', 2); pb.latin(i, None, 31, 'IMANES', 'fdcf47', 'ROCKEB.TTF', 20, '35081a', deep=2); pb.latin(i, None, 45, 'EL HIERRO TAMBIÉN', 'f6ecd6', 'game', 1, '35081a'); pb.latin(i, None, 56, 'TIENE ADÓNDE IR', 'f6ecd6', 'game', 1, '35081a')
    b.done(); show(c, 0, 0, 0, 'magnets', view=3); b = Big('magnetboard'); es.picture('gyp_magnetboard', '磁铁\n铁也有想去的地方')
    for sx in (18, 136): pb.disc(i, sx, 24, 10, 10, '8e98a3'); pb.disc(i, sx, 24, 5, 5, '570e20'); i[24:34, sx - 5:sx + 5] = pb.rgba('570e20'); i[24:34, sx - 10:sx - 4] = pb.rgba('8e98a3'); i[24:34, sx + 4:sx + 10] = pb.rgba('8e98a3'); i[30:34, sx - 10:sx - 4] = pb.rgba('f6ecd6'); i[30:34, sx + 4:sx + 10] = pb.rgba('f6ecd6')
    b.quad((-1.9, 7.75, 2.5), (2.9, 7.75, 2.5), (2.9, 5.8, 2.55), (-1.9, 5.8, 2.55), pic(i), px=32, grow=0); b.quad((2.9, 7.75, 2.45), (-1.9, 7.75, 2.45), (-1.9, 5.8, 2.45), (2.9, 5.8, 2.45), lambda s, t, P: tone('crimson', 2 + 0 * s), grow=0); [b.bar((x, 5.7, 2.4), (x, 7.8, 2.4), .1, 'oak') for x in (-1.4, 2.4)]; place(c, b, .5, 6.75, 2.9, 3, 0)
    # the podium
    for x in range(-2, 4):
        for z in range(2, 5): (x in (-2, 3) and z in (2, 4)) or c.set(x, 1, z, 'spruce_slab')
    c.set(0, 1, 3, 'spruce_planks'); c.set(0, 2, 3, 'barrel[facing=up]'); O = np.array([.5, 3.35, 3.5]); pa.put(c, .5, 3.0, 3.5, 'magnet_ingots', yaw=0, scale=.95, extra='{view_range:1.2f}')
    people.put(c, -1.0, 1.5, 3.3, 'melquiades', 12); people.put(c, 1.4, 1, 6.2, 'jose_arcadio_young', 170, hand=False); people.put(c, 2.9, 1, 6.6, 'ursula_young', 165); people.put(c, -.5, 1, 6.0, 'child_boy', 190)
    hat(c, 3.6, 1.0, 4.9, 'panama', .55, 30, 15); people.put(c, -3.2, 1, 5.3, 'gypsy_woman_b', 215); put(c, -2.5, 1.9, 5.6, 'tambourine', 40, .9, 80)
    q = Big('magnet_wall'); pale = pb._hex('b98a6a c79a78 d6ab88')
    def ghost(shape):
        def f(s, t, P):
            x, y = (s - .5) * 2, (t - .5) * 2; m = shape(x, y); im = np.zeros(s.shape + (4,), np.uint8); im[m] = pale[np.clip((noise(s * 6, t * 6, 1., 1., 3) * 3).astype(int), 0, 2)][m]; e = m & ~(shape(x + .1, y) & shape(x - .1, y) & shape(x, y + .1) & shape(x, y - .1)); im[e] = pb.rgba('8a5f48'); im[(np.hypot(x, y + .93) < .07)] = pb.rgba('21140e'); return im
        return f
    PAN = lambda x, y: (np.hypot(x, (y - .35) * 1.0) < .55) | ((np.abs(x) < .09) & (y < 0) & (y > -.85)); POT = lambda x, y: ((np.abs(x) < .6) & (y > -.2) & (y < .75)) | (np.abs(np.hypot(x, y + .15) - .55) < .07) & (y < 0); TON = lambda x, y: (np.abs(np.abs(x) - .12 - .22 * np.abs(y)) < .08) & (np.abs(y) < .85); LAD = lambda x, y: (np.hypot(x, y - .55) < .3) | ((np.abs(x) < .07) & (np.abs(y) < .85)); SIC = lambda x, y: (np.abs(np.hypot(x - .1, y + .1) - .6) < .1) & (x < .4) | ((np.abs(x + .1) < .08) & (y > .4) & (y < .95))
    for k, (x, y, sh, w_) in enumerate(((-1.9, 3.35, PAN, .8), (-.35, 2.5, POT, .75), (.45, 3.55, TON, .8), (1.9, 3.55, LAD, .8), (2.6, 2.75, PAN, .9), (3.55, 2.6, SIC, .8), (4.55, 2.6, POT, .7), (-4.4, 3.3, SIC, .75))): q.quad((x - w_ / 2, y + w_ / 2, -3.975), (x + w_ / 2, y + w_ / 2, -3.975), (x + w_ / 2, y - w_ / 2, -3.975), (x - w_ / 2, y - w_ / 2, -3.975), ghost(sh), px=32, both=False, grow=0)
    q.bar((-.9, 2.0, -3.78), (3.9, 2.0, -3.78), (.4, .07), 'oak'); [q.bar((x, 1.7, -3.95), (x, 1.98, -3.65), .06, 'walnut') for x in (-.7, 1.5, 3.7)]; place(c, q, 1, 2.6, -3.2, .8)
    [put(c, -.6 + .6 * k, 2.04, -3.76, m, 40 * k, z_) for k, (m, z_) in enumerate((('jar_clay', 1.), ('bowl_white', 1.), ('bowl_clay', .9), ('jar_white', .8), ('jar_clay', .75), ('bowl_clay', 1.1), ('jar_white', 1.05)))]; put(c, 1.2, 2.17, -3.76, 'bowl_white', 0, .8)
    c.click(.5, 2.9, 3.5, 'mac_gyp_magnets', 1.3, 1.)
    # everything iron: where it was, where it goes, and how far it has got
    a = Big('magnet_air'); kinds = ['nail'] * 34 + ['nail_bent'] * 8 + ['hinge'] * 8 + ['pot'] * 5 + ['pan'] * 5 + ['tongs'] * 3 + ['horseshoe'] * 4 + ['key'] * 6 + ['ladle'] * 4 + ['sickle'] * 3; n = len(kinds)
    for k, kind in enumerate(kinds):
        q = [rnd('mg', k, j) for j in range(7)]
        if kind in ('pot', 'pan', 'ladle'): S0 = np.array([-3.5 + 7.5 * q[0], 2.3 + 1.2 * q[1], -4.2 + 2.2 * q[2]])
        elif kind.startswith('nail'): S0 = np.array([-5 + 10.6 * q[0], 3.8 + .9 * q[1], -4.6 + 4.6 * q[2]])
        elif kind == 'hinge': S0 = np.array([5.4 if q[0] < .5 else -4.6, 1.5 + 2 * q[1], -4 + 3 * q[2]])
        elif kind == 'key': S0 = np.array([-1 + 5 * q[0], 2.0, 6.0 + .8 * q[2]])
        else: S0 = np.array([-5 + 11 * q[0], 1.4 + 2 * q[1], -3 + 3 * q[2]])
        u = .12 + .82 * q[3] ** .75; u = min(u, .93) if kind.startswith('nail') else min(u, .86); T_ = O + np.array([.7 * (q[4] - .5), .55 * (q[5] - .3), .5 * (q[6] - .5)]); P = S0 + (T_ - S0) * u; P[1] += 1.5 * u * (1 - u) * (.6 + q[4]); d = P - O; L = math.hypot(d[0], d[2])
        yaw = math.degrees(math.atan2(-d[0], d[2])) + 24 * (q[5] - .5); pitch = 90 - math.degrees(math.atan2(d[1], L)) + 26 * (q[6] - .5); s_ = {'nail': .95, 'nail_bent': .9, 'pot': .8, 'pan': .85}.get(kind, .9); I = pb.BUILT['gyp_' + kind]
        c.prop(P[0], P[1], P[2], 'gyp_' + kind, I.scale * s_, yaw, pitch, '{view_range:.9f}')
        if k % 2 == 0: e = (P - O) / np.linalg.norm(P - O); side = np.cross(e, [0, 1, 0]); side /= np.linalg.norm(side); A0, A1 = P + e * .3, P + e * (.8 + .7 * q[0]); wd = side * .018; a.quad(A0 - wd, A0 + wd, A1 + wd, A1 - wd, lambda s, t, P_: np.concatenate([np.full(s.shape + (3,), 235.), (110 * (1 - .7 * t))[..., None]], -1), px=12, grow=0)
    for k, (i_, x, y, z, yw, pt, s_) in enumerate((('shears', .3, 3.4, -.6, 30, 50, .5), ('bucket', -1.9, 2.7, 0.2, 80, 70, .6), ('iron_axe', 3.1, 3.3, .3, 200, 40, .7), ('iron_shovel', -3.4, 2.6, -1.2, 120, 60, .7), ('flint_and_steel', 1.9, 2.8, 4.6, 10, 30, .3), ('compass', .9, 2.5, 5.0, 40, 60, .3), ('minecart', -4.2, 1.9, -.9, 60, 10, .7), ('iron_horse_armor', 4.4, 2.5, -.4, 20, 20, .7))): c.item_display(x, y, z, i_, s_, yw, pt, extra='{view_range:.8f}')
    put(c, .9, 3.5, 5.3, 'specs', 170, 1.1)
    for k in range(9): x = -4.4 + 1.15 * k; z = -4.6 + .5 * (k % 3); bit(c, x, 4.98 + .18 * rnd('bd', k), -2.4, 'spruce_planks', (.8, .07, 4.4), 3 - 6 * rnd('bd2', k), 3 * rnd('bd3', k) + 1)       # roof boards working loose
    a.quad((-4.6, 3.1, -.35), (-3.7, 3.25, .1), (-3.75, 1.2, .25), (-4.65, 1.05, -.2), pic(boards(30, 64, 'oak', 3, 7, 'y')), px=32, grow=0); place(c, a, .5, 3.4, 1.2, .9, 0)     # a door that has lost its hinges
    say(c, -4, 2, -4, ['借来的厨房', '铁器齐全', '（刚才）'], 'south', 'spruce'); c.set(4, 1, 0, 'lantern[hanging=false]'); w.emit(*c.ptc(.5, 3.6, 3.3), 'electric_spark', (.5, .3, .4), 0, 1, 12, 24)
    # what the first pair cost
    w.animal(121.6, G + 1, -62.0, 'mule', 60, '{Silent:1b}'); w.animal(123.4, G + 1, -61.0, 'goat', 100, '{Silent:1b}'); w.animal(120.6, G + 1, -60.6, 'goat', 20, '{Silent:1b,Age:-24000}'); w.set(122, G + 1, -63, 'spruce_fence'); w.sign(122, G + 2, -63, ['两块磁铁换来', '骡子一头', '山羊几只', '他说很值'], rot=13, wood='spruce', color='white'); return c


# ------------------------------------------------------------------ 14  sweets, knives, glass and hay
def sweets(w):
    c = w.frame(139, G, -48, 3); b = Big('sweets'); f = cloth(['pink', 'linen'], .6, 3, .04, ('coral',)); v = scallops(['coral', 'linen'], .6, 3, .42, 1)
    P = [(-2.4, 5.0), (-.6, 4.85), (1.0, 4.35), (2.4, 3.95)]
    for (z0, y0), (z1, y1) in zip(P, P[1:]): b.quad((-2.6, y0, z0), (3.6, y0, z0), (3.6, y1, z1), (-2.6, y1, z1), lambda s, t, Q: f(s * 6.2, z0 + 3 + t * (z1 - z0), Q))
    b.quad((-2.6, 3.95, 2.42), (3.6, 3.95, 2.42), (3.6, 3.4, 2.46), (-2.6, 3.4, 2.46), lambda s, t, Q: v(s * 6.2, t * .55, Q), grow=0)
    for x in (-2.5, 3.5): b.bar((x, 1, 2.35), (x, 4.2, 2.35), .11, lambda al, ac, k: CLOTH['coral'][np.where(np.mod(al + ac * .1, .5) < .25, 5, 2)]); b.bar((x, 1, -2.3), (x, 5.2, -2.3), .11, 'oak')
    b.quad((3.5, 4.9, -2.28), (-2.5, 4.9, -2.28), (-2.5, 1.0, -2.28), (3.5, 1.0, -2.28), lambda s, t, Q: f(s * 6, t * 3.9, Q), grow=0); b.quad((-2.5, 4.9, -2.25), (3.5, 4.9, -2.25), (3.5, 1.0, -2.25), (-2.5, 1.0, -2.25), lambda s, t, Q: f(s * 6, t * 3.9, Q), grow=0)
    for k in range(7): x = -1.9 + .82 * k; b.rope((x, 3.95 + .0, 2.2), (x, 3.3 - .12 * (k % 2), 2.2), 0, .02); m = ('f2a0c4', '9ac355', 'fdcb45', 'c93c33')[k % 4]; y = 3.3 - .12 * (k % 2); b.quad((x - .16, y + .02, 2.2), (x + .16, y + .02, 2.2), (x + .16, y - .3, 2.2), (x - .16, y - .3, 2.2), (lambda m: lambda s, t, Q: np.where((np.hypot(s - .5, t - .5) < .5)[..., None], np.where(((np.degrees(np.arctan2(t - .5, s - .5)) + 300 * np.hypot(s - .5, t - .5)) % 90 < 45)[..., None], pb.rgba(m), pb.rgba('fffaf0')), 0))(m), px=40, grow=0)
    b.done(); show(c, 0, 0, 0, 'sweets', view=2)
    for x in range(-2, 3): c.set(x, 1, 1, 'cherry_planks' if x % 2 else 'pink_terracotta'); c.set(x, 1, -2, 'barrel[facing=south]' if x % 2 else 'cherry_planks')
    pa.put(c, -1.3, 2.0, 1.5, 'candy_animals_tray', scale=.72); pa.put(c, 2.2, 2.0, 1.45, 'candy_animals_tray', yaw=12, scale=.62); c.set(0, 2, 1, 'cake'); item(c, 1.3, 2.03, 1.55, 'cookie', .42, 20, True); item(c, 1.05, 2.03, 1.3, 'cookie', .42, 70, True)
    [c.set(x, 2, -2, k) for x, k in ((-2, 'honey_block'), (0, 'pink_stained_glass') , (2, 'decorated_pot'))]; [bit(c, -.5 + .32 * k - .1, 2.0, -1.4, m + '_stained_glass', (.24, .42, .24)) for k, m in enumerate(('lime', 'pink', 'yellow', 'red'))]; F.sack(c, 1.5, 2.0, -1.5, 'flour', .6)
    say(c, 0, 1, 2, ['绿公鸡 粉鱼', '黄小马', '吃了精神好', '（好得过头）'], 'south', 'cherry', 'black'); people.put(c, .6, 1, -.4, 'gypsy_woman_c', 0); people.put(c, .9, 1, 3.4, 'child_girl', 175); c.set(-2, 1, 0, 'lantern'); return c


def knives(w):
    c = w.frame(153, G, -47, 1); b = Big('knives'); f = cloth(['leather', 'linen'], .8, 3, .12, ('crimson',)); P = [(-2.6, 3.9), (-.8, 4.6), (1.0, 4.5), (2.5, 4.0)]
    for (z0, y0), (z1, y1) in zip(P, P[1:]): b.quad((-2.4, y0, z0), (3.4, y0, z0), (3.4, y1, z1), (-2.4, y1, z1), lambda s, t, Q: f(s * 5.8, z0 + 3 + t * (z1 - z0), Q))
    for x in (-2.3, 3.3):
        for z, h in ((-2.5, 3.95), (2.4, 4.05)): b.bar((x, 1, z), (x, h + .3, z), .11, 'oak')
        b.bar((x, 4.55, -.8), (x, 4.55, 1.0), .07, 'oak')
    # the board: a woman's outline in knives
    i = boards(64, 88, 'oak', 3, 9, 'y'); frame_(i, 'walnut', 2); pb.disc(i, 32, 22, 7, 8, 'dcbf79'); pb.poly(i, [(24, 32), (40, 32), (46, 78), (18, 78)], 'dcbf79'); pb.line(i, 24, 34, 12, 56, 'dcbf79', 3); pb.line(i, 40, 34, 52, 56, 'dcbf79', 3); star(i, 32, 48, 4, 'a82429')
    b.quad((-5.4, 3.9, -1.9), (-3.4, 3.9, -1.9), (-3.4, 1.1, -1.6), (-5.4, 1.1, -1.6), pic(i), px=32, grow=0); b.bar((-5.2, 1, -2.4), (-5.2, 3.6, -1.95), .1, 'walnut'); b.bar((-3.6, 1, -2.4), (-3.6, 3.6, -1.95), .1, 'walnut'); b.done(); show(c, 0, 0, 0, 'knives', view=2)
    for k, (x, y) in enumerate(((-4.4, 3.65), (-4.75, 3.4), (-4.05, 3.35), (-4.95, 2.9), (-3.85, 2.85), (-5.1, 2.3), (-3.7, 2.2), (-4.95, 1.6), (-3.9, 1.5), (-4.4, 1.28), (-3.55, 3.6))): c.item_display(x, y, -1.55, 'iron_sword', .5, 0, 0, extra='{view_range:.6f}') if k % 3 else put(c, x, y, -1.5, 'nail', 0, 1.1, 90)
    for x in (-1, 0, 1): c.set(x, 1, 1, 'spruce_planks' if x else 'barrel[facing=south]')
    [item(c, -1.15 + .4 * k, 2.03, 1.5, j, .55, 45 + 5 * k, True) for k, j in enumerate(('iron_sword', 'shears', 'iron_sword', 'iron_axe', 'iron_sword', 'flint', 'iron_sword'))]; c.set(2, 1, 0, 'grindstone[face=floor,facing=east]'); c.set(2, 1, -1, 'water_cauldron[level=2]')
    say(c, 0, 1, 2, ['刀 剪 磨快', '不快包退', '手指除外'], 'south', 'spruce'); c.set(-4, 1, 1, 'spruce_fence'); c.sign(-4, 2, 1, ['飞刀表演', '搭档今天', '请假'], rot=0, wood='spruce'); people.put(c, -4.2, 1, 3.4, 'gypsy_man_b', 178, hand='{id:"minecraft:iron_sword",count:1}'); c.set(2, 1, 1, 'lantern'); return c


def burning_glass(w):
    """The sun, a lens as wide as a drum, and the third heap of hay this morning."""
    x, z = 157.5, -66.5; [w.set(int(x) + a, G + 1, int(z) - 1 + e, 'spruce_slab') for a in (-1, 0, 1) for e in (-1, 0, 1)]; pa.put(w, x, G + 1.5, z, 'magnifying_glass', yaw=78, scale=1.35, extra='{view_range:2.0f}'); hx, hz = 152.6, -65.4
    put(w, hx, G + 1, hz, 'hay', 20, .85, view=2.2); w.block_display(hx, G + 1.75, hz, 'fire', (1.1, 1.25, 1.1), 20, extra='{view_range:2.0f,brightness:{sky:15,block:15}}'); w.block_display(hx + .5, G + 1.4, hz + .35, 'fire', (.7, .7, .7), 60, extra='{view_range:1.4f,brightness:{sky:15,block:15}}')
    b = Big('focus'); beam(b, (30, 18.6, -7.5), (5, 2.6, 0), 1.3, .95, 'fff6d0', 28, 14, 1); beam(b, (4.9, 2.6, 0), (.15, .95, 1.1), 1.0, .12, 'ffe58a', 44, 15, 2); b.done(); w.prop(hx, G + 1, -66.5, 'gyp_focus', Big.ALL['gyp_focus'], 0, extra=SHOWN % (1.6, 15))
    w.set(int(hx), G + 1, int(hz) - 1, 'light[level=13]'); w.emit(hx, G + 2.6, hz, 'campfire_cosy_smoke', (.25, .1, .25), .004, 1, 6, 64); w.emit(hx, G + 1.9, hz, 'flame', (.35, .15, .35), .012, 1, 4, 32); w.sound_spot(hx, G + 2, hz, 'event.fire_wood', 400, 10, .7)
    [decal(w, 'scorch', x_, z_, yw, k_) for x_, z_, yw, k_ in ((151.4, -61.4, 20, 1.), (155.6, -60.4, 140, .85), (148.8, -63.6, 250, .7))]          # the first two heaps, and the grass
    people.put(w, 159.4, G + 1, -68.4, 'gypsy_man_b', 60, hat='straw'); w.set(159, G + 1, -64, 'spruce_fence'); w.sign(159, G + 2, -64, ['放大镜', '晴天有效', '草堆自备'], rot=6, wood='spruce'); [w.set(q, G + 1, -61, 'water_cauldron[level=3]') for q in (158,)]; w.set(160, G + 1, -66, 'hay_block')


# ------------------------------------------------------------------ 15  carpets in the air
def carpets(w):
    def fly(x, y, z, yaw, who, s=1.3, tilt=0):
        pb.put(w, x, y, z, 'flying_carpet', yaw, s, tilt, extra='{view_range:3.0f,brightness:{sky:15,block:0}}'); a = math.radians(yaw)
        for k, (i, o, kw) in enumerate(who): seat(w, x - math.sin(a) * o, y + .56 * s, z + math.cos(a) * o, i, yaw, **kw)
    fly(140.6, 74.2, -61.5, 318, (('gypsy_man', .75, dict(hat='plume')), ('townswoman_b', -.65, {})), 1.35)
    fly(160.4, 77.8, -86.5, 255, (('child_boy', .6, dict(hat='straw')), ('child_girl', -.4, {})), 1.15)
    fly(134.6, 68.3, -74.4, 80, (('gypsy_man_c', .8, dict(hat='fez')),))
    # the landing stage, with everything a station needs
    for x in range(133, 138):
        for z in range(-78, -75): w.set(x, G + 1, z, 'spruce_slab')
    for x, z in ((133, -78), (137, -78)): w.set(x, G + 1, z, 'spruce_planks'); w.set(x, G + 2, z, 'spruce_fence'); w.set(x, G + 3, z, 'lantern')
    w.set(135, G + 1, -78, 'spruce_planks'); w.set(135, G + 2, -78, 'spruce_fence'); w.sign(135, G + 3, -78, ['飞毯站', '看自家屋顶', '付碎金子'], rot=0, wood='spruce', color='yellow')
    pa.put(w, 134.2, G + 1.5, -77.2, 'suitcase', yaw=20, scale=.5); w.emit(140.6, 74.0, -61.5, 'wax_off', (.8, .1, .8), 0, 1, 8, 48); w.emit(160.4, 77.6, -86.5, 'wax_off', (.8, .1, .8), 0, 1, 9, 48)


# ------------------------------------------------------------------ the show in the ring
def decal(w, name, x, z, yaw=0, s=1., view=1.6):
    """Something flat that lies on the trodden ground: burnt straw, ruts, litter."""
    if 'gyp_' + name not in Big.ALL:
        b = Big(name); hw, hl = DECALS[name][0]; b.quad((-hw, .012, -hl), (hw, .012, -hl), (hw, .012, hl), (-hw, .012, hl), DECALS[name][1], both=False, px=20, grow=0); b.done()
    show(w, x, G + 1, z, name, yaw, view, 0, scale=s)


def _scorch(s, t, P):
    X, Z = P[..., 0], P[..., 2]; r = np.hypot(X, Z) + .5 * (noise(X * 2, 0 * X, Z * 2, 1., 1) - .5); f = noise(X * 7, 0 * X, Z * 7, 1., 2); im = tone('ash', 1.4 + 2.6 * f + 1.4 * (f > .78)); im[(f > .5) & (r > .6)] = tone('leather', .8 + 2 * f)[(f > .5) & (r > .6)]; st = (np.abs(np.mod(X * 3 + Z * 1.4 * np.sign(X), 1) - .5) < .07) & (noise(X * 5, 0 * X, Z * 5, 1., 4) > .55); im[st & (r > .4)] = CLOTH['straw'][3]; im[r + .5 * (f - .5) > 1.12] = 0; return im


def _ruts(s, t, P):
    X, Z = P[..., 0], P[..., 2]; c_ = .16 * np.sin(Z * .7); q = np.abs(np.abs(X - c_) - .75); f = noise(X * 6, 0 * X, Z * 2, 1., 3); im = tone('leather', 3.2 + 1.3 * f); on = (q < .11 + .05 * f) & (f > .3); im[(q > .1) & on] = CLOTH['leather'][5]
    u, v = np.mod(Z + .4, 1.05) - .5, X - c_ - .16 * np.sign(np.mod(Z + .4, 2.1) - 1.05); d = np.hypot(u * 1.0, v * 1.2); hoof = (d < .15) & (d > .07) & (u > -.08); im[hoof] = CLOTH['leather'][3]; im[~(on | hoof)] = 0; return im


def _litter(s, t, P):
    X, Z = P[..., 0], P[..., 2]; im = np.zeros(X.shape + (4,), np.uint8); r = np.hypot(X, Z) / 2.9; pal = [pb.rgba(q) for q in ('c93c33', 'fdcf47', 'fafaf9', '3a9590', 'eeabb2', '7f4aa6', 'e2805f')]
    for k in range(150): x, z = 2.9 * math.sqrt(rnd('lx', k)) * math.cos(6.283 * rnd('lz', k)), 2.9 * math.sqrt(rnd('lx', k)) * math.sin(6.283 * rnd('lz', k)); im[(np.abs(X - x) < .05) & (np.abs(Z - z) < (.05 if k % 3 else .09))] = pal[k % 7]
    for k in range(60): x, z, a = 5.6 * rnd('sx', k) - 2.8, 5.6 * rnd('sz', k) - 2.8, 3.14 * rnd('sa', k); u, v = (X - x) * math.cos(a) + (Z - z) * math.sin(a), -(X - x) * math.sin(a) + (Z - z) * math.cos(a); im[(np.abs(u) < .2) & (np.abs(v) < .028)] = CLOTH['straw'][3 + k % 3]
    im[r > 1] = 0; return im


def _ringrug(s, t, P):
    """The acrobats' cloth: a sun that has been jumped on for thirty years."""
    X, Z = P[..., 0], P[..., 2]; r, a = _round(X, Z, 0, 0, 2.6, 2.6); k = np.floor(a / 15).astype(int); im = np.where((k % 2 == 0)[..., None], _wool('crimson', X, Z), _wool('linen', X, Z)); im[r > .86] = _wool('teal', X, Z)[r > .86]; im[(r > .86) & (np.mod(a, 15) < 4) & (r < .95)] = GOLD[4]; im[np.abs(r - .86) < .02] = GOLD[4]; m = r < .42; im[m] = _wool('mustard', X, Z)[m]; im[(r < .3) & (np.hypot(np.abs(X) - .3, Z + .12) < .09)] = CLOTH['walnut'][1]; im[(np.abs(np.hypot(X, Z + .05) - .5) < .05) & (Z > .2) & (np.abs(X) < .4)] = CLOTH['walnut'][1]
    dirt = noise(X * 1.6, 0 * X, Z * 1.6, 1., 8) > .72; im[dirt] = (im[dirt] * [.8, .74, .66, 1]).astype(np.uint8); im[r > 1] = 0; return im


DECALS = dict(scorch=((1.3, 1.3), _scorch), ruts=((1.1, 5.), _ruts), litter=((2.9, 2.9), _litter), ringrug=((2.6, 2.6), _ringrug))


def acrobats(w):
    """Jose Arcadio Buendia lost Melquiades between people with golden teeth and jugglers with six arms.  Here they are, in the middle of it."""
    y = G + 1; x, z = 142.6, -60.2; decal(w, 'ringrug', 141.4, -60.8, 15); sk = np.array(__import__('PIL.Image', fromlist=['x']).open(rp.NS + '/textures/entity/people/gypsy_man_c.png').convert('RGBA'))[20:32, 44:48]
    b = Big('arms')
    def limb(p, q, r0, r1):                                                      # a stretch of the figure's own arm: rows r0..r1 of its skin
        b.bar(p, q, .235, lambda al, ac, k: sk[np.clip((r0 + (r1 - r0) * al / max(al.max(), 1e-6)).astype(int), 0, 11), np.clip((ac * 4).astype(int), 0, 3)], px=17)
    for sg in (-1, 1):
        for (ex, ey, ez), (hx, hy, hz) in (((.66, 1.62, .12), (.52, 2.12, .3)), ((.84, 1.22, .16), (1.12, 1.62, .34))):
            e, h_ = np.array([sg * ex, ey, ez]), np.array([sg * hx, hy, hz]); limb((sg * .22, 1.24, 0), e, 0, 6); d = (h_ - e) / np.linalg.norm(h_ - e); limb(e - d * .1, h_, 5, 12); m = e + (h_ - e) * .62; b.bar(m - d * .04, m + d * .04, .27, 'gold')
    b.done(); show(w, x, y, z, 'arms', -28, 1.6); people.put(w, x, y, z, 'gypsy_man_c', -28, hat=False)
    a = math.radians(-28)
    for k in range(13):                                                          # thirteen things in the air; one of them had not been told
        q = TAU * k / 13 + .25; u, v, d = 1.35 * math.sin(q), 3.55 - 1.45 * math.cos(q), .3 + .16 * math.cos(q * 2); X, Z = x + u * math.cos(a) - d * math.sin(a), z + u * math.sin(a) + d * math.cos(a)
        if k == 6: w.animal(X, y + v - .2, Z, 'chicken', 40, '{Silent:1b,NoGravity:1b}')
        else: put(w, X, y + v, Z, ('ball_red', 'ball_yellow', 'horseshoe', 'ball_blue', 'ball_green', 'ball_red', 'pan', 'ball_yellow', 'egg', 'ball_blue', 'slippers', 'ball_green', 'ball_red')[k], 57 * k, (1., 1., 1., 1., 1., 1., .7, 1., 1.3, 1., 1., 1., 1.)[k], 30 * (k % 3), view=1.3)
    X, Z = 139.4, -61.4                                                          # four people on two pairs of feet
    for o, i, yw in ((-.55, 'gypsy_man', -40), (.55, 'gypsy_man_b', -26)): people.put(w, X + o * math.cos(a), y, Z + o * math.sin(a), i, yw, hat=False, hand=False)
    people.put(w, X, y + 1.41, Z, 'gypsy_woman', -34, hand=False); people.put(w, X, y + 3.29, Z, 'child_girl', -34, hand='{id:"minecraft:orange_tulip",count:1}')
    w.set(137, y, -58, 'spruce_fence'); w.sign(137, y + 1, -58, ['金牙杂技班', '六臂抛接', '别逗他们笑', '（晃眼）'], rot=14, wood='spruce', color='yellow'); hat(w, 143.7, y + .02, -57.7, 'panama', .5, 20, 15); [item(w, 143.6 + .1 * k, y + .12, -57.7 + .05 * (k % 2), 'gold_nugget', .16, 50 * k, True) for k in range(3)]
    for x_, z_, yw, i, kw in ((144.9, -56.9, 150, 'townsman_a', {}), (142.5, -56.0, 176, 'townswoman_a', {}), (141.6, -56.2, 184, 'child_boy', {}), (139.6, -56.8, 196, 'worker', dict(hand=False)), (145.9, -58.6, 118, 'child_girl', {}), (138.3, -57.6, 215, 'townswoman_b', {})): people.put(w, x_, y, z_, i, yaw=yw, **kw)
    # the rope: no net, no shoes
    A_, B_ = np.array([153.4, 0, -59.4]), np.array([163.0, 0, -62.4]); H = 5.2; b = Big('tightrope'); d = (B_ - A_) / np.linalg.norm(B_ - A_); n = np.array([-d[2], 0, d[0]]); L = np.linalg.norm(B_ - A_)
    stripe = lambda al, ac, k: np.where((np.mod(al + ac * .2 + k * .12, .9) < .45)[..., None], CLOTH['crimson'][3 + (k % 2)], CLOTH['linen'][3 + (k % 2)])
    for sg in (-1, 1):
        e = d * sg * L / 2
        for t in (-1, 1): b.bar(e + n * t * 1.25, e - n * t * .16 + [0, H + .35, 0], .15, stripe)
        b.bar(e + [0, H, 0], e + d * sg * 2.6 + [0, .05, 0], .05, TWIST); b.bar(e + d * sg * 2.6 + [0, -.3, 0], e + d * sg * 2.7 + [0, .3, 0], .1, 'oak'); b.flag(*(e + n * .16 * sg + [0, H + .9, 0]), .9, ('gold', 'crimson') if sg < 0 else ('teal', 'linen'), 60); b.bar(e + [0, H + .2, 0], e + [0, H + .95, 0], .07, 'oak')
    b.rope(-d * L / 2 + [0, H, 0], [0, H - .14, 0], .06, .06, None, 4); b.rope([0, H - .14, 0], d * L / 2 + [0, H, 0], .06, .06, None, 4); b.done(); M_ = (A_ + B_) / 2; w.prop(M_[0], y, M_[2], 'gyp_tightrope', Big.ALL['gyp_tightrope'], extra=SHOWN % (3, 0))
    people.put(w, M_[0], y + H - .1, M_[2], 'gypsy_woman_c', 253, hand='parasol'); w.set(151, y, -58, 'spruce_fence'); w.sign(151, y + 1, -58, ['不挂网', '不穿鞋', '不往下看'], rot=1, wood='spruce', color='white')
    pb.put(w, M_[0] - .4, y, M_[2] + 1.6, 'white_dog', 170, extra='{view_range:.9f}'); put(w, M_[0] + 1.1, y, M_[2] + .3, 'slippers', 200, 1.1)
    # a man on stilts, first to see who is coming
    X, Z = 143.4, -42.6; b = Big('stilts'); tr = cloth(['mustard', 'plum'], .16, 5, 0, seam=False, fold=1.6)
    for sg in (-1, 1):
        o = sg * .15; b.bar((o * 1.2, 0, .02 * sg), (o, 2.6, 0), .09, 'oak'); b.bar((o * 1.2, 0, 0), (o * 1.2, .1, 0), .16, 'leather')
        for q in range(4): c0, c1 = q * TAU / 4 + .785, (q + 1) * TAU / 4 + .785; r0, r1 = .19, .27; b.quad(*[(o * (1. if r == r0 else 1.15) + r * math.cos(cc), h, r * math.sin(cc)) for cc, r, h in ((c1, r0, 2.62), (c0, r0, 2.62), (c0, r1, .42), (c1, r1, .42))], lambda s, t, P: tr(s * .32 + q * .32, t * 2.2, P), grow=0)
    b.done(); show(w, X, y, Z, 'stilts', 14, 1.8); people.put(w, X, y + 2.6, Z, 'gypsy_man_d', 14, hat='plume', hand='{id:"minecraft:bell",count:1}')
    # a bed of nails, occupied
    X, Z = 131.6, -66.4; b = Big('nailbed'); [b.bar((-1.05, h, z_), (1.05, h, z_), (.3, .08), 'oak') for h in (.42,) for z_ in (-.36, 0, .36)]; [b.bar((x_, 0, z_), (x_, .4, z_), .1, 'oak') for x_ in (-.9, .9) for z_ in (-.4, .4)]
    for i_ in range(15):
        for j_ in range(6): b.bar((-.98 + .14 * i_, .46, -.44 + .176 * j_), (-.98 + .14 * i_, .6, -.44 + .176 * j_), .03, 'steel')
    b.done(); show(w, X, y, Z, 'nailbed', 0, 1.3); people.put(w, X - .95, y + .72, Z, 'gypsy_man_b', 180, pose='sleeping', hat=False, hand=False); w.set(133, y, -69, 'spruce_fence'); w.sign(133, y + 1, -69, ['钉床', '比客栈软', '只租半夜'], rot=4, wood='spruce'); bit(w, X + .1, y + .84, Z, 'cobblestone', (.42, .3, .4), 12)
    # what a thousand feet leave
    [decal(w, 'litter', x_, z_, yw, k_) for x_, z_, yw, k_ in ((146.5, -53.5, 0, 1.), (143.0, -57.4, 80, .8), (150.8, -68.5, 200, .9), (164.5, -74.2, 40, 1.), (135.6, -66.8, 130, .9), (146.0, -87.0, 300, .9), (128.6, -78.4, 10, .8), (158.6, -53.6, 230, .8))]
    [decal(w, 'ruts', x_, z_, yw, k_) for x_, z_, yw, k_ in ((145.6, -47.2, -6, 1.), (146.4, -34.0, 0, 1.), (131.6, -58.6, 52, 1.), (127.4, -70.8, -8, 1.), (131.4, -83.0, -48, 1.), (166.4, -66.2, 8, 1.), (161.8, -81.6, 40, 1.), (120.4, -103.4, -12, 1.))]


# ------------------------------------------------------------------ 16  fire, music, mast, gate
def centre(w):
    x, z = 142, -70                                                              # the fire
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            d = math.hypot(dx, dz)
            if d < 2.3: w.set(x + dx, G, z + dz, 'coarse_dirt' if d > 1.5 else 'gray_concrete_powder' if (dx + dz) % 2 else 'gravel')
            if 1.5 < d < 2.3 and rnd('fs', dx, dz) < .85: w.set(x + dx, G + 1, z + dz, pick(('cobblestone_slab', 'andesite_slab', 'stone_slab', 'mossy_cobblestone_slab'), 'ft', dx, dz))
    w.set(x, G + 1, z, 'campfire[facing=east]'); w.set(x + 1, G + 1, z, 'campfire[facing=north]'); w.set(x, G + 1, z + 1, 'campfire[facing=south]')
    b = Big('tripod'); [b.bar((math.sin(a) * 1.35, 0, math.cos(a) * 1.35), (0, 2.75, 0), .09, 'iron') for a in (.4, 2.5, 4.6)]; b.rope((0, 2.7, 0), (0, 1.75, 0), 0, .05, 'iron'); b.done(); w.prop(x + .9, G + 1, z + .8, 'gyp_tripod', Big.ALL['gyp_tripod'], extra=SHOWN % (1.4, 12)); put(w, x + .9, G + 1.95, z + .8, 'pot', 30, 1.25, view=1.2)
    for (a, e, ax, n) in ((138, -72, 'z', 3), (140, -66, 'x', 3), (146, -71, 'z', 3), (141, -75, 'x', 4)):                                                                     # logs to sit on
        for k in range(n): w.set(a + (k if ax == 'x' else 0), G + 1, e + (k if ax == 'z' else 0), f'stripped_{pick(("spruce", "oak", "jungle"), a)}_log[axis={ax}]')
    w.set(143, G + 1, -75, 'moss_carpet'); m = [(138.5, -70.6, 270, 'gypsy_man', 'straw'), (138.5, -71.8, 280, 'gypsy_man_c', None), (143.4, -74.5, 0, 'gypsy_man_b', 'plume')]
    for a, e, yw, i, h in m: seat(w, a, G + 2, e, i, yw, hat=h or False, hand=i == 'gypsy_man' and 'accordion' or False)
    put(w, 139.5, G + 1, -71.9, 'kettledrum', 90, 1.0, view=1.2); put(w, 141.4, G + 1, -66.6, 'kettledrum', 0, 1.05, view=1.2); put(w, 143.4, G + 2.75, -74.05, 'pipe', 80, 1.1, 0, view=1.)
    people.put(w, 145.2, G + 1, -67.2, 'gypsy_woman', 130); w.animal(147.4, G + 1, -72.4, 'wolf', 70, '{Sitting:1b,Silent:1b,variant:"minecraft:rusty"}')
    w.sound_spot(142.5, G + 2, -69.5, 'event.fire_wood', 400, 12, .8); w.sound_spot(142.5, G + 2, -70.5, 'event.accordion', 1100, 24, .7); w.sound_spot(146, G + 6, -76, 'event.gypsy_fanfare', 3600, 60, 2.5); w.click(139.0, G + 2, -70.6, 'mac_accordion', 1.2, 1.6); w.emit(142.8, G + 3.2, -69.4, 'campfire_cosy_smoke', (.15, .1, .15), .006, 1, 7, 80)
    # mast with its strings of flags
    mx, mz = 149.5, -76.5; w.set(149, G + 1, -77, 'spruce_log'); w.set(149, G + 2, -77, 'spruce_log'); [w.set(149 + a, G + 1, -77 + e, s) for a, e, s in ((1, 0, 'spruce_stairs[facing=west]'), (-1, 0, 'spruce_stairs[facing=east]'), (0, 1, 'spruce_stairs[facing=north]'), (0, -1, 'spruce_stairs[facing=south]'))]
    b = Big('mast'); T_ = 17.5; b.bar((0, 2, 0), (0, T_, 0), .34, lambda al, ac, k: np.where((np.mod(al + ac * .3 + k * .25, 1.6) < .8)[..., None], CLOTH['crimson'][3 + (k % 2)], CLOTH['linen'][3 + (k % 2)])); b.bar((0, T_, 0), (0, T_ + .5, 0), .55, 'gold'); b.flag(.15, T_ + 2.4, 0, 2.4, ('plum', 'gold', 'crimson'), 55); b.bar((0, T_, 0), (0, T_ + 2.6, 0), .12, 'oak')
    ends = [(143.3, 72.2, -90.0), (149.2, 72.2, -90.0), (164.0, 78.8, -96.0), (168.5, 71.0, -69.7), (161.3, 75.8, -45.5), (145.0, 74.9, -37.0), (124.6, 73.8, -52.6), (119.3, 72.6, -77.0), (127.5, 77.0, -98.5)]
    pal = ('crimson', 'mustard', 'teal', 'linen', 'plum', 'coral', 'green')
    for j, (ex, ey, ez) in enumerate(ends):
        p, q = np.array([0, T_ - .4, 0]), np.array([ex - mx, ey - G - 1, ez - mz]); L = math.dist(p, q); sag = .055 * L; at_ = lambda u: p + (q - p) * u - np.array([0, 4 * sag * u * (1 - u), 0]); nr = 7; P = [at_(k / nr) for k in range(nr + 1)]; [b.bar(a, e, .045, 'linen') for a, e in zip(P, P[1:])]; h = np.array([q[0], 0, q[2]]); h /= np.linalg.norm(h); n = int(L / 1.25)
        for k in range(1, n):
            a = at_(k / n); f = cloth([pal[(k + j) % 7]], 9, k, 0, seam=False); b.quad(a - h * .32, a + h * .32, a + h * .32 - [0, .72, 0], a - h * .32 - [0, .72, 0], (lambda f: lambda s, t, P_: np.where((np.abs(s - .5) < .5 * (1 - t))[..., None], f(s * .6, t * .7, P_), 0))(f), px=20, grow=0)
    b.done(); w.prop(mx, G + 1, mz, 'gyp_mast', Big.ALL['gyp_mast'], extra=SHOWN % (6, 0))


def gate(w):
    b = Big('gate'); pole = lambda al, ac, k: np.where((np.mod(al * 1.0 + ac * .35 + k * .25, 1.4) < .7)[..., None], CLOTH['teal'][3 + (k % 2)], CLOTH['mustard'][3 + (k % 2)])
    for sg in (-1, 1): b.bar((sg * 3.7, 0, 0), (sg * 3.7, 8.2, 0), .34, pole); b.bar((sg * 3.7, 8.2, 0), (sg * 3.7, 8.7, 0), .55, 'gold'); b.flag(sg * 3.7, 11.0, 0, 2.1, ('crimson', 'gold') if sg < 0 else ('plum', 'linen'), 65); b.bar((sg * 3.7, 8.7, 0), (sg * 3.7, 11.2, 0), .1, 'oak'); b.bar((sg * 3.7, 4.6, 0), (sg * 5.6, .1, 1.2), .05, TWIST); b.bar((sg * 3.7, 4.6, 0), (sg * 5.6, .1, -1.2), .05, TWIST)
    i = boards(205, 77, 'plum', 5, 12); s_ = '250a24'; pb.latin(i, None, 23, 'LLEGARON LOS', 'f6ecd6', 'ROCKB.TTF', 12, s_); pb.latin(i, None, 49, 'GITANOS', 'fdcf47', 'GOUDYSTO.TTF', 22, s_, deep=2); pb.latin(i, 93, 67, 'CADA MARZO', 'f6ecd6', 'ROCKB.TTF', 11, s_, 'r'); pb.latin(i, 111, 67, 'SE VE Y SE VA', 'f6ecd6', 'ROCKB.TTF', 11, s_); star(i, 102, 63, 4)
    frame_(i, 'gold', 3); sun(i, 102, 0, 9); [star(i, x, 11, 4) for x in (22, 40, 58, 146, 164, 182)]
    yy, xx = np.mgrid[0:77, 0:205]; i[yy < 10 - 10 * np.cos((xx - 102) / 102 * math.pi / 2)] = 0; q = Big('gateboard'); es.picture('gyp_gateboard', '吉卜赛人来了\n每年三月 看完就走'); q.quad((-3.2, 1.2, .1), (3.2, 1.2, .1), (3.2, -1.2, .1), (-3.2, -1.2, .1), pic(i), px=32, grow=0, both=False); q.done(); w.prop(146.5, G + 7.4, -36.5, 'gyp_gateboard', Big.ALL['gyp_gateboard'], extra=SHOWN % (5, 0)); b.quad((3.2, 7.6, -.02), (-3.2, 7.6, -.02), (-3.2, 5.2, -.02), (3.2, 5.2, -.02), lambda s, t, P: np.where((t > .02)[..., None], tone('oak', 2.6 + 1.2 * (noise(s * 6, t * 14, 1., 1., 4) - .5)), 0), grow=0, both=False)
    for y in (5.2, 7.4): b.bar((-3.7, y, 0), (3.7, y, 0), .13, 'oak')
    v = scallops(['crimson', 'mustard', 'teal'], .8, 5, .6, 1)
    b.quad((-3.4, 5.15, .1), (3.4, 5.15, .1), (3.4, 4.4, .12), (-3.4, 4.4, .12), lambda s, t, P: v(s * 6.8 + .6, t * .75, P), grow=0); b.done(); w.prop(146.5, G + 1, -36.5, 'gyp_gate', Big.ALL['gyp_gate'], extra=SHOWN % (5, 0))
    for x in (142, 150): w.set(x, G + 1, -37, 'spruce_fence'); w.set(x, G + 2, -37, 'spruce_fence')
    for x, k in ((141, 'lantern'), (151, 'lantern')): w.set(x, G + 1, -37, 'barrel[facing=up]'); w.set(x, G + 2, -37, k)


SHEETS = {}


def pictures():
    """Painted canvases that shout what is inside, one picture each (64 x 92 dots)."""
    def base(a, c, over, title, font='ROCKB.TTF', size=12):
        i = pb.canvas(64, 92, a, 255); yy, xx = np.mgrid[0:92, 0:64]; q = np.degrees(np.arctan2(yy - 56, xx - 32)) % 24; i[(q < 12) & (yy > 22)] = pb.rgba(c); i[:22] = pb.rgba('35081a'); frame_(i, 'gold', 2); i[21:23, 2:-2] = CLOTH['gold'][4]; ruled(i, 9, over, 'f6ecd6', 'fdcf47'); pb.latin(i, None, 20, title, 'ffe98a', font, size); return i
    P = pb; i = base('22427d', '3060a1', 'BLOQUE DE', 'HIELO', 'ROCKEB.TTF', 13); [P.poly(i, p, k) for p, k in (([(12, 44), (40, 38), (54, 46), (54, 76), (26, 84), (12, 74)], 'a5cbe3'), ([(12, 44), (40, 38), (54, 46), (26, 53)], 'e8f5f8'), ([(26, 53), (54, 46), (54, 76), (26, 84)], '7eaed2'))]; [P.line(i, 16 + 34 * rnd('i', k), 50 + 24 * rnd('j', k), 16 + 34 * rnd('k', k), 50 + 24 * rnd('l', k), ('fffaf9', 'ffe27a', 'ff9ad8', '7fe3ff')[k % 4]) for k in range(9)]; [star(i, x, y, 4, c, 4, .3) for x, y, c in ((10, 34, 'ffe27a'), (56, 36, 'ff9ad8'), (52, 84, 'a6ff9e'), (10, 82, 'c9a6ff'))]; SHEETS['ice'] = i
    i = base('570e20', '7f1624', 'LA MUJER', 'DECAPITADA', 'game', 1); P.disc(i, 32, 44, 10, 12, 'ecc4a2'); P.disc(i, 32, 38, 11, 8, '21161a'); i[40:56, 21:24] = P.rgba('21161a'); i[40:56, 41:44] = P.rgba('21161a'); [P.disc(i, x, 45, 1.6, 1.2, '21161a') for x in (28, 36)]; P.line(i, 30, 51, 34, 51, 'a82429', 2); P.poly(i, [(8, 88), (22, 64), (42, 64), (56, 88)], '367343'); P.disc(i, 32, 64, 6, 3, 'c93c33'); P.poly(i, [(4, 58), (58, 52), (60, 58), (6, 63)], 'd3dadf'); P.line(i, 4, 60, 60, 55, 'fffaf9'); SHEETS['theatre'] = i
    i = base('235636', '367343', 'EL HOMBRE', 'VÍBORA'); [P.disc(i, 32 + 15 * math.sin(k * .5), 86 - k * 1.5, 5, 4, ('a7bba4' if k % 4 else 'c93c33')) for k in range(26)]; P.disc(i, 32, 40, 9, 8, 'dca883'); [P.disc(i, x, 38, 1.5, 1.5, '21161a') for x in (28, 36)]; P.line(i, 26, 43, 38, 43, '21161a', 2); P.line(i, 32, 48, 32, 53, 'c93c33'); P.poly(i, [(20, 33), (44, 33), (40, 30), (39, 24), (25, 24), (24, 30)], '1a1a24'); SHEETS['snake'] = i
    i = base('1f6f78', '2f8f8f', 'ÓPERA DE', 'LOROS'); P.paste(i, np.kron(P.sprite(BIRD, dict(r='e0603f', R='a82429', y='fdcb45', b='3060a1', k='14101c', w='fafaf9', g='53904f')), np.ones((3, 3, 1), np.uint8)), 10, 36); [(P.disc(i, x, y, 2.6, 2, '21161a'), P.line(i, x + 2, y, x + 2, y - 8, '21161a')) for x, y in ((12, 40), (50, 60), (8, 70))]; SHEETS['opera'] = i
    i = base('2f1748', '48236b', 'MÁQUINA DEL', 'OLVIDO'); P.disc(i, 32, 58, 17, 22, 'd6ecff'); P.disc(i, 32, 60, 13, 16, 'f2a0c4'); P.disc(i, 28, 54, 6, 7, 'fff0f6'); P.disc(i, 37, 66, 5, 6, '6f9ad9'); i[32:38, 22:42] = P.rgba('946c3b'); pb.latin(i, None, 83, '?', '35081a', 'ROCKEB.TTF', 14); SHEETS['memory'] = i
    i = base('182a5a', '22427d', 'EL GRAN', 'CATALEJO', 'BOD_B.TTF', 11); P.disc(i, 32, 54, 22, 14, 'fafaf9'); P.disc(i, 32, 54, 12, 12, '3a9590'); P.disc(i, 32, 54, 6, 6, '100a08'); P.disc(i, 28, 50, 2.4, 2.4, 'fffbd8'); [P.line(i, 32 + 26 * math.cos(a), 54 + 20 * math.sin(a), 32 + 30 * math.cos(a), 54 + 27 * math.sin(a), 'fdcf47', 2) for a in np.arange(0, 6.2, .52)]; SHEETS['telescope'] = i
    i = base('70440f', '986216', 'EL', 'INVENTOR', 'BOD_B.TTF', 11); star(i, 26, 52, 17, 'c97a47', 10, .78); P.disc(i, 26, 52, 8, 8, '70440f'); star(i, 45, 74, 11, '97a2b1', 8, .76); P.disc(i, 45, 74, 5, 5, '986216'); P.paste(i, _die(6), 10, 74); P.paste(i, _die(1), 22, 78); SHEETS['inventor'] = i
    i = base('0a0a1c', '1a1d41', 'SE ADIVINA EL', 'PASADO'); moon(i, 32, 50, 17, 'fdcf47'); [star(i, x, y, 4) for x, y in ((14, 36), (52, 44), (50, 70), (12, 74))]; P.paste(i, P.sprite(HAND, dict(s='ecc4a2', S='c68b68', r='a82429', y='fdcf47', b='3060a1')), 27, 66); SHEETS['fortune'] = i
    for (k, i), zh in zip(SHEETS.items(), ('大冰块', '断头女郎', '人变蛇', '鹦鹉歌剧', '忘忧机', '千里镜', '发明家', '算过去')): sheet('sheet_' + k, i, 1.9, 64 / 1.9); es.picture('gyp_sheet_' + k, zh)


def hoarding(w, x, z, yaw, k, h=4.3):
    """Two poles with a painted canvas between them (yaw = where it looks)."""
    a = math.radians(yaw); b = 'post_' + k
    if 'gyp_' + b not in Big.ALL:
        m = Big(b); [m.bar((s * 1.12, 0, 0), (s * 1.12, h + .35, 0), .12, 'oak') for s in (-1, 1)]; [m.bar((s * 1.12, h * .55, 0), (s * 1.5, 0, -1.0), .07, 'oak') for s in (-1, 1)]; [m.bar((s * 1.12, h + .35, 0), (s * 1.12, h + .55, 0), .2, 'gold') for s in (-1, 1)]; m.done()
    y = w.ground(int(math.floor(x)), int(math.floor(z))) + 1; w.prop(x, y, z, 'gyp_' + b, Big.ALL['gyp_' + b], yaw, extra=SHOWN % (1.6, 0)); w.prop(x, y + h, z, 'gyp_sheet_' + k, Big.ALL['gyp_sheet_' + k], yaw, extra=SHOWN % (2.4, 0))


# ------------------------------------------------------------------ 17  behind the tents
def backstage(w):
    x, z = 176, -101                                                             # the kitchen: one pot for everybody
    for a, e in ((0, 0), (1, 0), (0, 1)): w.set(x + a, G + 1, z + e, 'campfire[facing=west]' if (a, e) == (0, 0) else 'cobblestone_slab')
    [w.set(x + a, G + 1, z + e, 'andesite_slab') for a, e in ((-1, 0), (0, -1))]; w.prop(x + .5, G + 1, z + .5, 'gyp_tripod', Big.ALL['gyp_tripod'], 40, extra=SHOWN % (1.2, 10)); put(w, x + .5, G + 1.95, z + .5, 'pot', 80, 1.35, view=1.1); w.emit(x + .5, G + 3.4, z + .5, 'campfire_cosy_smoke', (.1, .1, .1), .005, 1, 9, 70)
    F.table(w, 173, G + 1, -103, 'south', 3, 1, 'spruce', 'trestle'); pa.put(w, 172.4, G + 2.05, -102.5, 'soup_tureen', scale=.5); pa.put(w, 173.7, G + 2.05, -102.4, 'mango_basket', scale=.45); item(w, 174.4, G + 2.07, -102.6, 'iron_sword', .5, 70, True); item(w, 173.1, G + 2.07, -102.3, 'cooked_rabbit', .4, 20, True); people.put(w, 174.8, G + 1, -100.2, 'gypsy_woman_b', 260); w.set(171, G + 1, -103, 'barrel[facing=up]'); w.set(171, G + 1, -104, 'water_cauldron[level=3]'); F.sack(w, 172.0, G + 1, -104.6, 'rice', .85); F.sack(w, 172.9, G + 1, -104.8, 'beans', .75)
    b = Big('wash'); q = [(0, 0), (6.4, 1.6), (6.2, 8.0)]; h = 2.9                # washing between the wagons
    cols = ('crimson', 'linen', 'teal', 'mustard', 'white', 'plum', 'linen', 'coral', 'sky', 'white', 'green', 'pink')
    for j, ((x0, z0), (x1, z1)) in enumerate(zip(q, q[1:])):
        L = math.hypot(x1 - x0, z1 - z0); d = np.array([(x1 - x0) / L, 0, (z1 - z0) / L]); P0 = np.array([x0, h, z0]); b.rope((x0, h, z0), (x1, h, z1), .3, .03); n = int(L / 1.05)
        for k in range(n):
            u = (k + .6) / n; a = P0 + d * L * u - [0, 4 * .3 * u * (1 - u) + .02, 0]; wd = .32 + .22 * rnd('wa', j, k); hh = .7 + .8 * rnd('wb', j, k); f = cloth([cols[(k * 5 + j) % 12], cols[(k * 7 + 3 + j) % 12]], .3 if k % 3 == 0 else 9, k, .15, ('mustard',), seam=False); o = np.array([d[2], 0, -d[0]]) * .12 * (rnd('wc', j, k) - .3); b.quad(a - d * wd, a + d * wd, a + d * wd * .95 - [0, hh, 0] + o, a - d * wd * 1.05 - [0, hh, 0] + o, lambda s, t, P: f(s * wd * 2, t * hh, P), grow=0)
    for x_, z_ in q: b.bar((x_, 0, z_), (x_, h + .3, z_), .11, 'oak')
    b.done(); w.prop(172.9, G + 1, -98.4, 'gyp_wash', Big.ALL['gyp_wash'], extra=SHOWN % (1.8, 0))
    pb.put(w, 178.0, G + 1, -104.4, 'hammock_red', 0, 1.0, extra='{view_range:1.6f}'); [w.set(q_, G + 1 + y, -105, 'spruce_fence') for q_ in (176, 179) for y in (0, 1)]
    for k, (a, e) in enumerate(((172.5, -100.0), (178.2, -99.2), (175.3, -104.3), (179.6, -101.4))): w.animal(a, G + 1, e, 'chicken', 70 * k, '{Silent:1b}')
    w.animal(180.6, G + 1, -93.4, 'horse', 200, '{Silent:1b,Variant:3}'); w.animal(178.0, G + 1, -92.4, 'horse', 150, '{Silent:1b,Variant:0}'); [w.set(q_, G + 1, -91, 'spruce_fence') for q_ in (177, 178, 179, 180, 181)]; w.set(176, G + 1, -91, 'hay_block[axis=x]'); w.set(182, G + 1, -91, 'water_cauldron[level=3]')
    w.set(183, G + 1, -106, 'barrel[facing=east]'); w.set(183, G + 1, -107, 'barrel[facing=south]'); w.set(183, G + 2, -107, 'barrel[facing=east]')


def after_the_rain(w):
    """The corner of the last troupe: wet, late, nobody.  Everywhere else the rain is over; over them it still drips."""
    for x, z, r_ in ((169, -39, 1.5), (172, -48, 1.2), (183, -36, 1.2)): A.puddle(w, x, z, r_)
    w.set_biome(168, -52, 187, -34, 'macondo:rain'); w.emit(177.5, G + 11, -43, 'falling_water', (5.5, .5, 5.), 0, 7, 2, 40); w.emit(170, G + 8, -41, 'falling_water', (2.5, .3, 4.), 0, 3, 2, 40)
    b = Big('wreck'); wheel(b, 0, .95, 0, .95, 'ash', 14, 8); b.done(); w.prop(171.6, G + 1.05, -36.6, 'gyp_wreck', Big.ALL['gyp_wreck'], 20, -72, extra=SHOWN % (1.2, 0)); F.cart(w, 182, G + 1, -49, 'west', None, 'dark_oak')
    i = SHEETS['ice'].copy().astype(float); i[..., :3] = i[..., :3] * .42 + np.array([110, 106, 96.]) * .5; j = i.astype(np.uint8); j[(noise(np.arange(64)[None] / 6., np.arange(92)[:, None] / 5., 3., 1., 9) > .74)] = 0; sheet('sheet_old', j, 1.9, 64 / 1.9); es.picture('gyp_sheet_old', '大冰块'); hoarding(w, 169.4, -46.2, 110, 'old', 3.6)
    flora.dead_tree(w, 185, G, -44); w.set(170, G + 1, -40, 'pale_oak_fence'); w.sign(170, G + 2, -40, ['还是老节目', '磁铁 牙', '没有冰了'], rot=5, wood='pale_oak')


BARE = ((161.5, -53.5, 5), (127.5, -90.5, 4.5), (164.5, -88, 4.5), (168, -55, 4.5), (168.5, -70, 4.5), (122.5, -55, 6), (141, -59, 6.5), (157, -60.5, 5), (131.6, -66.4, 3.2), (152.5, -44.5, 5), (143, -48, 5), (133.5, -49.5, 3.5), (123, -43, 4), (120, -93, 3.5), (121.5, -62, 3.5), (135, -77, 4), (146, -88.5, 5.5), (171.5, -42, 4), (143.4, -42.6, 2.5))          # nobody lets the grass grow in front of his own door
PATHS = [([(146.5, -28), (146.5, -37), (145, -46), (146.5, -56)], 2.6, 1.0), ([(128, -82), (122.5, -90), (119.5, -99), (119.6, -108), (121.5, -119), (120, -130), (121, -141)], 1.5, .9), ([(127, -80), (121, -85.4), (112, -85.6), (107, -84), (104, -78)], 1.3, .8),
         ([(130, -62), (125, -56)], 1.6, .8), ([(126, -67), (121, -67)], 1., .7), ([(146, -86), (146, -91)], 2.4, .95), ([(159, -82), (164, -89)], 1.7, .85), ([(130, -81), (127, -92)], 1.5, .85), ([(166, -72), (170, -70)], 1.6, .85), ([(163.5, -60), (171, -55.5)], 1.5, .8),
         ([(158, -58), (161, -52)], 1.5, .85), ([(164, -79), (169, -86.5)], 1.4, .8), ([(146, -40), (156, -38.5), (166, -39.5), (173, -42)], 1.4, .75), ([(145, -46), (137, -49), (133.5, -48)], 1.3, .8), ([(145, -41), (131, -38.5), (125, -37)], 1.3, .75), ([(140, -51), (128, -47), (121.5, -43)], 1.2, .7),
         ([(165, -88), (171.5, -92), (173, -100), (172, -108)], 1.3, .7), ([(178, -101), (184, -94)], 1.2, .65), ([(116, -72), (117, -73)], 1.4, .6), ([(124, -84), (118, -92.5)], 1.2, .75), ([(150, -46), (147, -46)], 1.6, .8)]


def _seg(x, z, p, q):
    p, q = np.array(p, float), np.array(q, float); d = q - p; u = np.clip(((x - p[0]) * d[0] + (z - p[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(x - p[0] - d[0] * u, z - p[1] - d[1] * u)


def ground(w):
    """Everything between the tents: trodden ring and ways, aprons, scorched and wet places, tufts where nobody walks."""
    from scipy import ndimage as ndi
    x0, z0, x1, z1 = 103, -142, 187, -28; z, x = np.mgrid[z0:z1 + 1, x0:x1 + 1]; X, Z = x + .5, z + .5; H = w.height[z0 + 512:z1 + 513, x0 + 512:x1 + 513]; a = w.a[:, z0 + 512:z1 + 513, x0 + 512:x1 + 513]
    I, J = np.indices(H.shape); top = a[H, I, J]; over = a[H + 1, I, J]; soil = w.names_mask(top, ('grass_block', 'dirt', 'coarse_dirt')); from . import blocks as bl; clear = bl.IS_AIR[over] | w.names_mask(over, ('light', 'short_grass', 'spruce_fence', 'grindstone', 'lantern'))
    built = ~soil; near = ndi.distance_transform_edt(~built); cx, cz, rx, rz = RING; e = np.hypot((X - cx) / rx, (Z - cz) / rz); ring = np.abs(e - 1) * (rx + rz) / 2
    v = np.clip(1.12 - ring / 4.4, 0, 1.15); inner = np.where(e < 1, .34, 0.); v = np.maximum(v, inner)
    for pts, wd, k in PATHS:
        d = np.min([_seg(X, Z, p, q) for p, q in zip(pts, pts[1:])], 0); v = np.maximum(v, np.clip(k * 1.12 - np.maximum(0, d - wd * .35) / (wd * 1.5), 0, 1.15))
    camp = (X >= 108) & (Z >= -112) & (Z <= -33); v = np.maximum(v, np.where(camp, np.clip(.82 - near * .16, 0, .62), 0)); v = np.maximum(v, np.clip(.95 - np.hypot(X - 142.5, Z + 69.5) / 8, 0, 1)); v = np.maximum(v, np.clip(.8 - np.hypot(X - 176, Z + 101) / 11, 0, 1)); v = np.maximum(v, np.clip(.75 - np.hypot(X - 155, Z + 65) / 9, 0, 1)); v = np.maximum(v, np.clip(.8 - np.hypot(X - 125, Z + 55) / 9, 0, 1))
    for x_, z_, r_ in ((139.5, -48.5, 5.5), (152.5, -47, 6), (141.5, -59, 7), (156, -57.6, 6), (122, -55, 6), (131.6, -66.4, 4)): v = np.maximum(v, np.clip(1.05 - np.hypot(X - x_, Z - z_) / r_, 0, .8))
    big, mid, fine = noise(x, 0 * x, z, 6., 201), noise(x, 0 * x, z, 2.6, 202), noise(x, 0 * x, z, 1.2, 203); q = v + (big - .5) * .34 + (mid - .5) * .34 + (fine - .5) * .16; wet = np.clip(1.25 - np.hypot(X - 177, Z + 42) / 13, 0, 1) + (mid - .5) * .5
    ids = np.zeros(x.shape, int); lay = [(1.0, 'dirt_path'), (.76, 'packed_mud'), (.56, 'brown_mushroom_block'), (.43, 'coarse_dirt'), (.35, 'rooted_dirt'), (-9, 'grass_block')]
    for t, b in lay[::-1]: ids = np.where(q > t, S(b), ids)
    wl = [(.92, 'mud'), (.74, 'packed_mud'), (.55, 'gravel'), (.45, 'coarse_dirt'), (.2, 'podzol'), (-9, 'grass_block')]; wi = np.zeros(x.shape, int); qq = q * .7 + .42 * fine
    for t, b in wl[::-1]: wi = np.where(qq > t, S(b), wi)
    ids = np.where(wet > .5, wi, ids); far = ~camp & (v < .3); m = soil & ~far; m &= ~(w.names_mask(top, 'coarse_dirt') & (np.hypot(X - 142.5, Z + 69.5) < 3)) & clear | (soil & ~far & (ids == S('grass_block')))
    a[H[m], I[m], J[m]] = ids[m]; grass = (a[H, I, J] == S('grass_block')) & bl.IS_AIR[a[H + 1, I, J]] & (camp | (v > .02)) & (np.min([np.hypot(X - x_, Z - z_) - r_ for x_, z_, r_ in BARE], 0) + (mid - .5) * 1.6 > 0); g2 = noise(x, 0 * x, z, 4.2, 211); g3 = noise(x, 0 * x, z, 3.1, 212); r = _h(x, 0 * x, z, 213)
    put_ = lambda mk, s: a.__setitem__((H[mk] + 1, I[mk], J[mk]), S(s)); dry = wet > .4
    put_(grass & (r < .06 + .42 * (g2 > .58) + .3 * (v < .12)) & ~dry, 'short_grass'); put_(grass & (r > .93) & (g2 > .5) & ~dry, 'fern'); put_(grass & (g3 > .74) & (r < .55) & ~dry, 'wildflowers[flower_amount=2]'); put_(grass & (g3 > .78) & (r > .55) & (r < .7) & ~dry, 'wildflowers[flower_amount=4]')
    put_(grass & (g3 < .2) & (r > .6) & (r < .8) & ~dry, 'azure_bluet'); put_(grass & (r > .5) & (r < .56) & ~dry, 'short_dry_grass'); put_(grass & dry & (r < .5), 'short_dry_grass'); put_(grass & dry & (r > .9), 'tall_dry_grass'); put_(grass & (near < 1.6) & (r > .7) & (r < .86) & ~dry, 'bush')
    for zz, xx in zip(*np.nonzero(grass & (near > 2.5) & (r > .86) & (r < .9) & (g2 > .55) & ~dry & (e > 1.35) & (v < .3))): h = int(H[zz, xx]); bl.IS_AIR[a[h + 2, zz, xx]] and w.tall(x0 + int(xx), h + 1, z0 + int(zz), 'tall_grass')
    for zz, xx in zip(*np.nonzero(m & (v > .55) & bl.IS_AIR[a[H + 1, I, J]])):                     # one step up on a way: a stair of mud
        if 0 < zz < H.shape[0] - 1 and 0 < xx < H.shape[1] - 1:
            for d, dz, dx in (('north', -1, 0), ('south', 1, 0), ('west', 0, -1), ('east', 0, 1)):
                if H[zz + dz, xx + dx] == H[zz, xx] + 1 and v[zz + dz, xx + dx] > .5: a[H[zz, xx] + 1, zz, xx] = S('mud_brick_stairs', facing=d); break
    under = np.any([~bl.IS_AIR[a[H + k, I, J]] for k in range(3, 15)], 0)            # no dead leaves inside the tents
    litter = w.names_mask(a[H, I, J], ('coarse_dirt', 'packed_mud', 'rooted_dirt', 'podzol')) & bl.IS_AIR[a[H + 1, I, J]] & (r > .955) & camp & ~under; put_(litter, 'leaf_litter[segment_amount=2]')


def trees(w):
    flora.guayacan(w, 173, G, -94, size=.92); flora.mango(w, 111, G, -87, size=.72); flora.acacia(w, 158, G, -38, size=1.0); flora.acacia(w, 128, G, -52, size=.85); flora.bush(w, 134, G, -110); flora.bush(w, 185, G, -78, size=1.1); flora.thatch_palm(w, 185, G, -62, size=.9); flora.bush(w, 109, G + 1, -72)
    for f, x, z, k in ((flora.tree_fern, 116, -117, {}), (flora.banana, 125, -116, {}), (flora.elephant_ear, 123, -122, {}), (flora.heliconia, 117, -124, {}), (flora.guadua, 113, -128, dict(size=.8)), (flora.elephant_ear, 118, -133, {}), (flora.tree_fern, 125, -131, {}), (flora.heliconia, 124, -137, {}), (flora.banana, 115, -138, {}), (flora.bush, 126, -124, {})): f(w, x, w.ground(x, z), z, **k)
    flora.jungle_tree(w, 128, w.ground(128, -136), -136, form='umbrella'); flora.jungle_tree(w, 112, w.ground(112, -119), -119, form='layered', size=.9)
    for x, z in ((117, -110), (124, -119), (117, -128), (123, -139)): h = w.ground(x, z); w.set(x, h, z, 'coarse_dirt'); [w.set(x, h + k, z, 'spruce_fence') for k in (1, 2)]; w.set(x, h + 3, z, 'lantern')
    h = w.ground(122, -113); w.set(122, h, -113, 'coarse_dirt'); w.set(122, h + 1, -113, 'spruce_fence'); w.sign(122, h + 2, -113, ['往北', '树 树 树', '然后一条船'], rot=0, wood='spruce')


def leftovers(R):
    """What the people of each tent put down a minute ago."""
    def scatter(c, ids, n, x0, z0, x1, z1, y, s=.3, key=0):
        for k in range(n): item(c, x0 + (x1 - x0) * rnd(key, 'a', k), y + .004 * k, z0 + (z1 - z0) * rnd(key, 'b', k), ids[k % len(ids)], s, 360 * rnd(key, 'c', k), True)
    def scroll(c, x, y, z, yaw, l=.6, up=False): bit(c, x, y, z, 'white_terracotta' if l > .5 else 'smooth_sandstone', (.09, l, .09) if up else (l, .09, .09), yaw)
    c, T = R['memory']                                                           # a cake nobody can place, umbrellas, a bear, sweepings
    F.table_round(c, -1, 1, 3, 'birch', 'pink'); bit(c, -.5, 1.96, 3.5, 'cake', .62, 20); [bit(c, -.62 + .12 * k, 2.26, 3.44 + .06 * (k % 2), 'white_candle[lit=true]', .5, 30 * k) for k in range(3)]; label(c, -.5, 1.62, 3.0, '谁的生日？', .42, 180, '#5a2018'); pa.put(c, -2.6, 1.06, -.4, 'toy_bear_clock', yaw=-60, scale=.45); [pb.put(c, -2.75, 1.06, 1.5 + .22 * k, 'umbrella_closed', 90, pitch=-8) for k in range(3)]
    item(c, -2.3, 1.07, 2.3, 'leather_boots', .45, 200); bit(c, 1.9, 1.06, 2.9, 'spruce_planks', (.05, 1.5, .05), 0, 12); bit(c, 1.75, 1.06, 2.75, 'hay_block', (.34, .22, .14), 20); scatter(c, ('pink_petals', 'glowstone_dust', 'amethyst_shard'), 9, 1.0, 1.7, 2.1, 2.6, 1.07, .22, 'mem')
    bit(c, 1.6, 1.06, -1.9, 'birch_planks', (.7, .55, .45)); [put(c, 1.42 + .36 * k, 1.61, -1.9, 'memory_' + 'ae'[k], 10, 1.1, block=10) for k in range(2)]; put(c, 3.4, 2.0, .5, 'bell', 0, .8)
    c, T = R['telescope']                                                        # rolled skies, lenses, a small telescope that watches the big one
    c.set(-2, 1, 2, 'barrel[facing=up]'); [scroll(c, -1.62 + .1 * (k % 3), 1.75, 2.35 + .12 * (k // 3), 20 * k, .75 + .1 * (k % 2), True) for k in range(6)]; pa.put(c, .4, 1.06, 2.9, 'telescope', yaw=-30, scale=.42); pa.put(c, -2.5, 2.05, .55, 'parchments', yaw=270, scale=.42); pa.put(c, -2.45, 2.05, .1, 'coffee_cup', yaw=30)
    scatter(c, ('paper', 'glass_pane', 'paper', 'gold_nugget'), 7, -2.2, -1.6, .4, 1.8, 1.07, .32, 'tel'); [bit(c, 2.6 + .3 * k, 1.06, -2.0 + .2 * k, 'glass', (.3, .05, .3), 30 * k) for k in range(3)]; b = Big('paperstars')
    for k in range(9): a = k * .7; x, z = .5 + 2.1 * math.cos(a), .4 + 2.0 * math.sin(a); y = 3.75 - .3 * (k % 3); b.rope((x, 4.6, z), (x, y, z), 0, .015, 'linen'); im = pb.canvas(16, 16); star(im, 8, 8, 7, ('fdcf47', 'e8f5f8', 'ffb36b')[k % 3]); b.quad((x - .16, y, z), (x + .16, y, z), (x + .16, y - .32, z), (x - .16, y - .32, z), pic(im), 6, px=50, grow=0)
    place(c, b, .5, 3.6, .6, .6)
    c, T = R['inventor']                                                         # the sieve that does not leak, springs, coffee
    pa.put(c, -4.4, 2.05, 2.35, 'coffee_pot', yaw=60); pa.put(c, -4.35, 2.05, 1.9, 'coffee_cup', yaw=0); pa.put(c, -2.4, 1.02, 3.4, 'toy_monkey_drum', yaw=200, scale=.42); item(c, -1.9, 1.05, 3.2, 'clock', .3, 40, True); bit(c, 3.6, 2.0, 3.35, 'iron_trapdoor', (.5, .5, .5)); label(c, 3.95, 1.6, 2.94, '不漏水的筛子', .36, 180, '#f3dfb0')
    [bit(c, 2.4 + .1 * (k % 2), 1.02 + .07 * k, 4.0, 'waxed_copper_block', (.34 - .02 * k, .03, .34 - .02 * k), 25 * k) for k in range(7)]; scatter(c, ('copper_nugget', 'iron_nugget', 'paper', 'redstone', 'stick'), 14, 1.6, -1.2, 4.6, 2.8, 1.02, .24, 'inv'); scatter(c, ('paper',), 5, -2, .8, 1.4, 1.8, 1.04, .42, 'inv2')
    c, T = R['theatre']                                                          # drum for the bad moment, handbills, a wreath
    put(c, -3.4, 1.02, 1.6, 'kettledrum', 20, .85); item(c, -3.35, 1.93, 1.55, 'stick', .4, 60, True); scatter(c, ('paper', 'feather', 'paper', 'red_dye'), 10, -3.6, 1.6, 4.4, 7.4, 1.04, .34, 'the'); F.table(c, 3, 1, 7, 'north', 2, 1, 'dark_oak', 'cloth', 'black'); pb.put(c, 3.2, 2.06, 7.45, 'lottery_tickets', 180); pb.put(c, 4.2, 2.06, 7.5, 'candlestick'); light(c, 3, 2, 7, 9); item(c, 3.7, 2.07, 7.7, 'gold_nugget', .2, 0, True)
    [item(c, -2.6 + 1.3 * k, 2.03, -.5 - .3 * (k % 2), ('poppy', 'rose_bush', 'white_tulip', 'red_tulip')[k], .5, 70 * k, True) for k in range(4)]; item(c, 1.25, 2.55, -1.1, 'red_tulip', .3, 0); c.set(-4, 2, -3, 'dark_oak_planks'); c.set(-4, 3, -3, 'potted_dead_bush')
    [bit(c, 3.4, 1.02 + .42 * k, -4.6, m, (.55, .4, .5), 12 * k) for k, m in enumerate(('cherry_planks', 'black_concrete', 'purple_terracotta'))]; label(c, 3.4, 2.32, -4.3, '备用头 三只', .4, 180, '#ffe98a')
    c, T = R['opera']                                                            # bouquets for the soprano
    [item(c, -1.7 + .75 * k, 2.03, -1.7 - .5 * (k % 3), ('poppy', 'allium', 'orange_tulip', 'white_tulip', 'pink_tulip', 'dandelion')[k], .45, 80 * k, True) for k in range(6)]; scatter(c, ('wheat_seeds', 'pumpkin_seeds', 'feather', 'melon_seeds'), 14, -3, -.8, 3.6, 3.6, 1.08, .26, 'ope'); item(c, -1.6, 1.52, 1.4, 'spyglass', .4, 30, True); pb.put(c, 2.4, 1.5, 1.5, 'lottery_tickets', 40, .15)
    c, T = R['lab']                                                              # what the last demonstration left
    F.sack(c, 1.4, 1, -1.6, 'coal', .75); scatter(c, ('glass_pane', 'gunpowder', 'paper', 'charcoal', 'copper_nugget'), 12, -.8, -2.2, 1.8, 2.6, 1.05, .28, 'lab'); pb.put(c, 1.6, 2.05, -2.8, 'candlestick'); item(c, -.9, 2.06, -2.2, 'ghast_tear', .22, 0, True)
    c, T = R['fortune']                                                          # years in jars
    bit(c, 2.75, 2.2, -.2, 'dark_oak_planks', (.42, .06, 2.0)); [(bit(c, 2.72, 2.26, -.9 + .46 * k, 'glass', (.26, .34, .26)), bit(c, 2.72, 2.27, -.9 + .46 * k, q + '_stained_glass', (.2, .1 + .06 * k, .2), 0, 0, .5, 10)) for k, q in enumerate(('pink', 'lime', 'orange', 'white'))]; label(c, 2.52, 2.03, -.2, '去年的 春 夏 秋 冬', .34, 90, '#fdcf47'); scatter(c, ('paper', 'gold_nugget', 'amethyst_shard'), 7, -1.6, -.6, 2.4, 2.2, 1.08, .24, 'for')
    c, T = R['store'];  c.set(2, 1, -1, 'anvil[facing=north]'); scatter(c, ('iron_nugget', 'iron_nugget', 'flint'), 10, -.8, 1.4, 1.8, 3.6, 1.03, .22, 'sto')
    c, T = R['armenian']; scatter(c, ('sugar', 'glass_bottle', 'paper', 'honeycomb'), 8, -1.4, 1.9, 2.0, 3.8, 1.06, .3, 'arm'); F.hat_stand(c, 1, 1, -3, None); bit(c, 1.5, 2.55, -2.25, 'orange_wool', (.5, .7, .12))
    c, T = R['sad']; scatter(c, ('paper', 'dead_bush', 'string', 'paper'), 8, -2.4, -.6, 3.4, 3.2, 1.03, .32, 'sad'); pb.put(c, -2.4, 1.0, 2.9, 'umbrella', 60, .5, 180)
    # things that answer when they are touched (what they do stands in clicks.py)
    for n, x, y, z, tag, a, b in (('fortune', .5, 1.95, -.5, 'ball', .8, .8), ('opera', 4.45, 3.05, .5, 'hen', .9, .9), ('opera', -3.5, 2.0, .5, 'monkey', .9, 1.3), ('opera', .5, 3.0, -2.9, 'parrots', 3.2, .9), ('memory', 3.05, 1.3, .3, 'memory', 1., 1.4), ('telescope', 1.6, 1., 6.7, 'telescope', 1.2, 2.), ('inventor', 4.4, 2., .9, 'buttons', 1., 1.1), ('sad', -1.9, 2., -1.5, 'teeth', .6, .6)): R[n][0].click(x, y, z, 'mac_gyp_' + tag, a, b)


def build(w):
    w.tag = 'gypsies'; things(); folk(); pictures(); relief(w)
    ice_tent(w); leftovers({f.__name__: f(w) for f in (inventor, memory, theatre, opera, fortune, armenian, telescope, store, sad, lab)})
    for f in (melquiades_home, family_home, musicians_home, bride_home, snake, magnets, sweets, knives, burning_glass, carpets, acrobats, centre, gate, backstage, after_the_rain): f(w)
    for x, z, yaw, k in ((139.4, -86.0, 14, 'ice'), (157.6, -87.2, 12, 'theatre'), (170.6, -81.2, 60, 'snake'), (122.4, -91.4, -25, 'opera'), (169.2, -60.6, 80, 'memory'), (165.8, -51.6, 170, 'telescope'), (168.6, -75.4, 78, 'inventor'), (129.4, -49.4, 205, 'fortune')): hoarding(w, x, z, yaw, k)

    people.put(w, 124.6, G + 1, -88.4, 'gypsy_woman', 318); trees(w); ground(w)
    w.mark('gypsies', 147.5, G + 1, -51.5, yaw=180, pitch=-8, title='吉卜赛营地', line='磁铁先到，冰最后到。中间那些年都在这儿。')
