"""3D props, first half: goldfish ... suitcase_gypsy.  build() writes every model and its textures into the resource pack.

    from macondo import props_a
    props_a.build()                                                  # once, when the pack is made
    props_a.put(w, 60.5, 69, 12.5, 'pianola', yaw=90)                # stands on height 69, keyboard to the west
    props_a.put(w, 60.5, 71, 8, 'cuckoo_clock', on='wall')           # back on the wall plane z=8, looking south
    props_a.put(w, 60.5, 73, 20.5, 'bird_cage_tall', on='ceiling')   # hangs from height 73

Modelling space of every function below: x and z centred on 0, y up from the floor, 16 units = 1 metre, front to the south (+z).
Textures are painted per face at two texels per unit (32 px per metre): a material gives the grain, weave or glaze,
then ray-cast contact shadow, edge light and a limited colour ramp with hue shift are laid over it.  Pages are 32x32.
"""
import contextlib
import glob
import math
import os

import numba as nb
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from . import models, rp

PAGE = 32
FACES = ('down', 'up', 'north', 'south', 'west', 'east')
T8, T16 = math.tan(math.pi / 8), math.tan(math.pi / 16)


# ------------------------------------------------------------------ colour and noise
def R(keys, n=9):
    """Colour ramp, dark to light, from hex keys."""
    k = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in keys.split()], float)
    x = np.linspace(0, len(k) - 1, n)
    return np.stack([np.interp(x, np.arange(len(k)), k[:, i]) for i in range(3)], 1)


def h3(x, y, z, s=0):
    """Hash of integers to 0..1."""
    x, y, z = (np.asarray(np.floor(q), np.int64) for q in (x, y, z))
    n = np.atleast_1d(((x * 374761393 + y * 668265263 + z * 1440662683 + s * 1274126177) & 0xffffffff)).astype(np.uint64)
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 15)) * 2246822519) & 0xffffffff
    r = ((n ^ (n >> 16)) & 0xffff) / 65535.
    return r if max(np.ndim(x), np.ndim(y), np.ndim(z)) else float(r[0])


def vn(x, y, z, s=0):
    """Smooth value noise, 0..1."""
    fx, fy, fz = np.floor(x), np.floor(y), np.floor(z)
    tx, ty, tz = (t * t * (3 - 2 * t) for t in (x - fx, y - fy, z - fz))
    r = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                r = r + h3(fx + i, fy + j, fz + k, s) * (tx if i else 1 - tx) * (ty if j else 1 - ty) * (tz if k else 1 - tz)
    return r


def _n(v):
    """Unit vectors."""
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


L1, L2 = _n(np.array([-.45, .62, .64])), _n(np.array([.62, .5, -.6]))


# ------------------------------------------------------------------ materials
class Mat:
    """ramps: list of colour ramps; fn(c) returns the level 0..1 per texel, or (level, ramp index), or (level, ramp index, alpha)."""
    def __init__(self, ramps, fn, bev=1., ao=1., alpha=255, gloss=0., form=.22, solid=True, dith=.5):
        self.ramps = [R(r) if isinstance(r, str) else r for r in (ramps if isinstance(ramps, (list, tuple)) else [ramps])]
        self.fn, self.bev, self.ao, self.alpha, self.gloss, self.form, self.solid, self.dith = fn, bev, ao, alpha, gloss, form, solid, dith; self.hollow = False


def _cross(c):
    """Position along the grain and the two positions across it."""
    o = [k for k in range(3) if k != c.ax]
    return c.L[..., c.ax], c.L[..., o[0]], c.L[..., o[1]]


def wood(ramp, plank=0, rough=1., base=.5, knots=0):
    """Grain along the longest side (or grain=), rings on the end grain, optional plank seams every `plank` units."""
    def fn(c):
        a, b, d = _cross(c); s = c.s
        if c.round and not c.kind and abs(c.n0[c.ax]) > .5:
            r = np.linalg.norm(c.W - c.ctr, axis=-1); return base + .02 + .12 * np.sin(r * 3.4) + rough * .2 * (vn(c.W[..., 0] / 3, c.W[..., 1], c.W[..., 2] * 1.6, 3) - .5)
        if abs(c.n0[c.ax]) > .5:
            r = np.hypot(b - c.C[[k for k in range(3) if k != c.ax][0]] + 1.3, d - c.C[[k for k in range(3) if k != c.ax][1]] + .7)
            return base - .1 + .14 * np.sin(r * 3.2) + .1 * (vn(b * 2, d * 2, 0, s) - .5)
        lev = base + rough * (.46 * (vn(a / 7, b * 1.9, d * 1.9, s) - .5) + .34 * (vn(a / 15, b / 2.2, d / 2.2, s + 1) - .5))
        lev = lev - .17 * rough * (vn(a / 11, b * 1.4, d * 1.4, s + 2) < .24)
        if knots:
            for k in range(knots):
                ka = c.C[c.ax] + (h3(k, 1, 1, s) - .5) * c.S[c.ax] * .8; o = [q for q in range(3) if q != c.ax]
                kb = c.C[o[0]] + (h3(k, 2, 1, s) - .5) * c.S[o[0]] * .7; kd = c.C[o[1]] + (h3(k, 3, 1, s) - .5) * c.S[o[1]] * .7
                q = np.sqrt(((a - ka) / 1.6) ** 2 + (b - kb) ** 2 * (c.S[o[0]] > .6) + (d - kd) ** 2 * (c.S[o[1]] > .6))
                lev = lev - .3 * (q < .55) + .12 * ((q >= .55) & (q < 1.1)) - .1 * ((q >= 1.1) & (q < 1.6))
        if plank:
            q = b if c.S[[k for k in range(3) if k != c.ax][0]] > c.S[[k for k in range(3) if k != c.ax][1]] else d
            q = q - q.min() + c.off; m = np.floor(q / plank)
            lev = lev + .2 * (h3(m, 5, 5, s) - .5) - .3 * (q % plank < .5) + .09 * ((q % plank >= .5) & (q % plank < 1))
        return lev
    return Mat(ramp, fn, form=.3)


def metal(ramp, brush=.08, base=.45, patina=None, shine=1.):
    """Polished metal: soft reflections on round parts, a diagonal sheen on flat ones, fine brushing, optional tarnish ramp in the corners."""
    def fn(c):
        N = c.N
        if c.kind == 'y':
            ph = np.arctan2(N[..., 2], N[..., 0])
            lob = lambda p, k: np.clip(np.cos(ph - p), 0, 1) ** k
            lev = base - .14 + shine * (.6 * lob(2.2, 14) + .25 * lob(1.75, 60) + .45 * lob(-.75, 14) + .22 * lob(.55, 9) + .25 * lob(-2.4, 9)) + .34 * N[..., 1]
        elif c.kind:
            lev = np.interp(N[..., 1], [-1, -.6, -.15, .25, .6, .85, 1], [.34, .3, .12, .46, .98, .74, .62]) * shine + (1 - shine) * base
            if c.kind == 's': lev = .25 + .3 * (N[..., 1] * .5 + .5) + .65 * np.clip(N @ L1, 0, 1) ** 9 + .5 * np.clip(N @ L2, 0, 1) ** 9
        else:
            q = (c.u + c.v * .55 + c.off) / 9 % 1
            if c.round:
                q = np.linalg.norm(c.W - c.ctr, axis=-1)
                lev = base + (.16 if c.n[1] > .6 else -.1 if c.n[1] < -.6 else .05) + shine * .1 * np.sin(q * 2.4) + .12 * shine * np.sin(3 * np.arctan2(c.W[..., 2] - c.ctr[2], c.W[..., 0] - c.ctr[0]) + 1)
            else:
                lev = base + (.1 if c.n[1] > .6 else -.12 if c.n[1] < -.6 else 0) + shine * (.24 * ((q > .12) & (q < .25)) + .12 * ((q > .32) & (q < .37)) - .07 * (q > .72))
        if min(c.w, c.h) > 3: lev = lev + brush * 1.5 * (h3(c.j, 3, 3, c.s) - .5) + brush * .5 * (h3(c.i // 4, c.j, 3, c.s) - .5)
        if patina is None: return lev
        w = vn(c.W[..., 0] / 2.3, c.W[..., 1] / 1.8, c.W[..., 2] / 2.3, c.s) * .75 + (1 - c.open) * .9
        return lev, (w > .86).astype(int)
    return Mat([ramp] + ([patina] if patina else []), fn, form=0, bev=1.2, dith=.15)


def flat(ramp, base=.55, mottle=.18, scale=2.5, gloss=0., bev=1., form=.3, alpha=255, ao=1.):
    """Painted, enamelled, plastered or fruit surface with soft mottling."""
    def fn(c):
        return base + mottle * (vn(c.W[..., 0] / scale, c.W[..., 1] / scale, c.W[..., 2] / scale, c.s) - .5) * 2
    return Mat(ramp, fn, gloss=gloss, bev=bev, form=form, alpha=alpha, ao=ao, solid=alpha > 200)


def fur(ramp, base=.5):
    """Short hair: small downward strokes over soft patches."""
    def fn(c):
        st = h3(c.i, (c.j + np.floor(h3(c.i, 9, 9, c.s) * 4)) // 4, 1, c.s); k = (c.j + np.floor(h3(c.i, 9, 9, c.s) * 4)) % 4
        return base + .2 * (st - .5) + .07 * (k == 0) - .07 * (k == 3) + .16 * (vn(c.W[..., 0] / 3, c.W[..., 1] / 3, c.W[..., 2] / 3, 4) - .5)
    return Mat(ramp, fn, bev=.8, dith=0)


def china(ramp, ink=None, pattern=None, base=.7):
    """Glazed china. pattern(c) gives how much ink (0..1) each texel takes; ink is the ramp of the painted colour."""
    def fn(c):
        lev = base + .05 * (vn(c.W[..., 0] / 3, c.W[..., 1] / 3, c.W[..., 2] / 3, c.s) - .5)
        if pattern is None: return lev
        k = np.clip(pattern(c), 0, 1)
        return np.where(k > .28, 1 - k * .75 + (lev - base), lev), (k > .28).astype(int)
    return Mat([ramp] + ([ink] if ink else []), fn, gloss=.5, form=.3, bev=.8)


def cloth(ramp, fold='y', freq=3., depth=.24, base=.56, weave=.05):
    """Cloth with folds running along the axis `fold`."""
    k = 'xyz'.index(fold); o = [q for q in range(3) if q != k]
    def fn(c):
        w = c.W; along = w[..., k]; x = w[..., o[0]] + w[..., o[1]] * .8
        ph = x * 2 * math.pi / freq + 1.6 * vn(along / 5, x / 6, 0, c.s) + 2.5 * vn(x / 9, along / 11, 3, 7)
        lev = base + depth * (np.sin(ph) * .75 + .4 * np.sin(ph * 1.7 + 1)) * (.65 + .5 * vn(along / 6, x / 3, 1, 9))
        return lev + weave * ((c.i + c.j) % 2 - .5)
    return Mat(ramp, fn, bev=.6, form=.2)


def leather(ramp, stitch=None, base=.46, wear=.3):
    """Leather: cloudy, worn light along the edges, with an optional seam of stitches."""
    def fn(c):
        lev = base + .3 * (vn(c.W[..., 0] / 3.4, c.W[..., 1] / 3.4, c.W[..., 2] / 3.4, c.s) - .5) + .12 * (vn(c.W[..., 0] * 1.1, c.W[..., 1] * 1.1, c.W[..., 2] * 1.1, c.s + 4) - .5)
        e = np.minimum(np.minimum(c.i, c.w - 1 - c.i), np.minimum(c.j, c.h - 1 - c.j))
        lev = lev + wear * (e == 0) * (.35 + vn(c.W[..., 0] / 1.5, c.W[..., 1] / 1.5, c.W[..., 2] / 1.5, c.s + 2)) * .7
        r = np.zeros(lev.shape, int)
        if stitch and min(c.w, c.h) >= 7:
            st = (e == 2) & ((c.i + c.j) % 3 != 0); r[st] = 1; lev = np.where(st, .7, lev - .12 * (e == 2))
        return lev, r
    return Mat([ramp] + ([stitch] if stitch else []), fn, bev=.8, gloss=.12)


def wicker(ramp, k=2, base=.55):
    """Basket weave of strands k texels wide."""
    def fn(c):
        i, j = c.i + c.oi, c.j + c.oj; hor = (i // k + j // k) % 2 == 0
        a, b = np.where(hor, j % k, i % k), np.where(hor, i % (2 * k), j % (2 * k))
        lev = base + np.where(a == 0, .17, -.12) - np.where(hor, 0, .1) + .12 * (h3(np.where(hor, i // (2 * k), i // k), np.where(hor, j // k, j // (2 * k)), hor, c.s) - .5)
        return lev - .1 * (b == 0)
    return Mat(ramp, fn, bev=.7, form=.25)


def paper(ramp, lines=None, base=.68):
    """Old paper, browner towards the edges; lines=(period, density) writes rows of illegible script."""
    def fn(c):
        e = np.minimum(np.minimum(c.i, c.w - 1 - c.i), np.minimum(c.j, c.h - 1 - c.j))
        lev = base + .2 * (vn(c.W[..., 0] / 2.6, c.W[..., 1] / 2.6, c.W[..., 2] / 2.6, c.s) - .5) - .14 * (e == 0) * (min(c.w, c.h) > 4)
        if lines and min(c.w, c.h) > 6:
            p, dn = lines; row = c.j // p
            ink = (c.j % p == p // 2) & (e > 1) & (h3(c.i, row, 0, c.s) < dn) & (c.i < c.w * (.75 + .25 * h3(row, 1, 0, c.s)))
            lev = np.where(ink, .02 + .16 * h3(c.i, c.j, 5, c.s), lev)
        return lev
    return Mat(ramp, fn, bev=.4, form=.15)


def pages(ramp='9b7b4a c9aa73 e9d6a6 fbf1d2'):
    """The cut edge of a book block: thin parallel lines."""
    return Mat(ramp, lambda c: .6 + .26 * (h3(c.j, 1, 1, c.s) - .5) + .1 * (h3(c.i // 3, c.j, 1, c.s) - .5), bev=.2, form=0)


def glass(ramp, a0=52, a1=215, edge=120):
    """Clear glass: nearly nothing in the middle, bright at the rims and on two streaks."""
    def fn(c):
        e = np.minimum(np.minimum(c.i, c.w - 1 - c.i), np.minimum(c.j, c.h - 1 - c.j)) if not c.kind else np.minimum(c.j, c.h - 1 - c.j) + 1
        if c.kind == 'y':
            ph = np.arctan2(c.N[..., 2], c.N[..., 0]); hi = np.maximum(np.cos(ph - 2.25), np.cos(ph + .85)) > .982
        elif c.kind: hi = np.maximum(c.N @ L1, c.N @ L2) > .95
        else: q = (c.i + c.j) % 13; hi = (q == 3) | (q == 4) | (q == 7)
        if c.round and not c.kind: return .5, 0, a0
        lev = .5 + .5 * hi + .22 * (e == 0) + .2 * c.N[..., 1]
        return lev, 0, np.where(hi, a1, np.where(e == 0, edge, a0))
    m = Mat(ramp, fn, bev=0, ao=0, form=0, solid=False, dith=0); m.hollow = True; return m


def dots(m, ramp2, dens=.12, lev=.6, size=1):
    """Material m with specks of a second colour."""
    def fn(c):
        r = m.fn(c); l, i = (r[0], r[1]) if isinstance(r, tuple) else (r, np.zeros(c.i.shape, int))
        k = h3(c.i // size, c.j // size, c.s, 11) < dens
        return np.where(k, lev, l), np.where(k, len(m.ramps), i)
    q = Mat(list(m.ramps) + [ramp2], fn); q.bev, q.ao, q.gloss, q.form, q.solid = m.bev, m.ao, m.gloss, m.form, m.solid
    return q


# ------------------------------------------------------------------ geometry
@nb.njit(parallel=True, fastmath=True, cache=True)
def _occl(P, N, lo, hi, Rm, o, dirs, far, floor):
    """Share of the sky each point still sees within `far` units, and whether it lies inside a box."""
    n = P.shape[0]; out = np.zeros(n); ins = np.zeros(n, np.bool_)
    for i in nb.prange(n):
        nx, ny, nz = N[i]
        if abs(ny) < .9: tx, ty, tz = -nz, 0., nx
        else: tx, ty, tz = 1., 0., 0.
        l = math.sqrt(tx * tx + ty * ty + tz * tz); tx /= l; ty /= l; tz /= l
        bx, by, bz = ny * tz - nz * ty, nz * tx - nx * tz, nx * ty - ny * tx
        l = math.sqrt(bx * bx + by * by + bz * bz); bx /= l; by /= l; bz /= l
        sx, sy, sz = by * nz - bz * ny, bz * nx - bx * nz, bx * ny - by * nx
        for k in range(lo.shape[0]):
            q0 = P[i, 0] - o[k, 0]; q1 = P[i, 1] - o[k, 1]; q2 = P[i, 2] - o[k, 2]; ok = True
            for m in range(3):
                q = Rm[k, 0, m] * q0 + Rm[k, 1, m] * q1 + Rm[k, 2, m] * q2 + o[k, m]
                if q <= lo[k, m] + 1e-3 or q >= hi[k, m] - 1e-3: ok = False; break
            if ok: ins[i] = True; break
        if ins[i]: out[i] = .3; continue
        occ = 0.
        for r in range(dirs.shape[0]):
            a, b, c = dirs[r]
            dx, dy, dz = a * sx + b * bx + c * nx, a * sy + b * by + c * ny, a * sz + b * bz + c * nz
            best = far
            if floor and dy < -1e-6: best = min(best, max(0., -P[i, 1] / dy))
            for k in range(lo.shape[0]):
                q0 = P[i, 0] - o[k, 0]; q1 = P[i, 1] - o[k, 1]; q2 = P[i, 2] - o[k, 2]; t0 = 0.; t1 = best
                for m in range(3):
                    q = Rm[k, 0, m] * q0 + Rm[k, 1, m] * q1 + Rm[k, 2, m] * q2 + o[k, m]; e = Rm[k, 0, m] * dx + Rm[k, 1, m] * dy + Rm[k, 2, m] * dz
                    if abs(e) < 1e-9:
                        if q < lo[k, m] or q > hi[k, m]: t1 = -1.; break
                    else:
                        u = (lo[k, m] - q) / e; v = (hi[k, m] - q) / e
                        if u > v: u, v = v, u
                        t0 = max(t0, u); t1 = min(t1, v)
                        if t0 > t1: break
                if t0 <= t1 and t1 > 0 and t0 < best: best = t0
            occ += 1 - best / far
        out[i] = 1 - occ / dirs.shape[0]
    return out, ins


_k = np.arange(48) + .5
_DIRS = np.stack([np.sqrt(_k / 48) * np.cos(_k * 2.399963), np.sqrt(_k / 48) * np.sin(_k * 2.399963), np.sqrt(1 - _k / 48)], 1)


class _C: pass


class Prop:
    """Collects boxes, then paints and writes the model."""
    def __init__(self, name, d=2, far=5., floor=True):
        self.name, self.d, self.far, self.floor, self.b, self.M, self.raw, self.tex = name, d, far, floor, [], np.eye(4), [], {}

    # -- placement
    @contextlib.contextmanager
    def at(self, x=0, y=0, z=0, axis=None, angle=0):
        """Everything drawn inside is moved by x, y, z, after being turned about `axis` by a multiple of 22.5 degrees."""
        old = self.M; m = np.eye(4); m[:3, 3] = x, y, z
        if axis: m[:3, :3] = models._rot(axis, angle)
        self.M = old @ m; yield self; self.M = old

    # -- primitives
    def box(self, a, b, mat, rot=None, faces=None, light=None, grain=None, art=None, d=None, rnd=None, off=0., keep=False, seed=None):
        """Box from a to b. rot=(axis, angle[, origin]). art={'south': draw(d, w, h)} paints on a face in texels. rnd=(axis or 's', centre, slope) shades it as part of a round body."""
        a, b = np.array(a, float), np.array(b, float); a, b = np.minimum(a, b), np.maximum(a, b)
        M = self.M
        if rot:
            o = np.array(rot[2] if len(rot) > 2 else (a + b) / 2, float); m = np.eye(4); m[:3, :3] = models._rot(rot[0], rot[1]); m[:3, 3] = o - m[:3, :3] @ o; M = M @ m
        for ax in 'xyz':
            for an in (0, 22.5, -22.5, 45, -45):
                q = models._rot(ax, an); S = q.T @ M[:3, :3]
                if np.abs(np.abs(S) - np.abs(S).round()).max() < 1e-6: break
            else: continue
            break
        else: raise ValueError(f'{self.name}: rotation is not a multiple of 22.5 degrees about one axis')
        S = S.round(); c = M[:3, :3] @ ((a + b) / 2) + M[:3, 3]; s = np.abs(S) @ (b - a)
        fm = {}
        for i, f in enumerate(FACES):
            v = S @ models.NORMALS[i]; fm[f] = FACES[int(np.argmax(models.NORMALS @ v))]
        e = {'a': c - s / 2, 'b': c + s / 2, 'R': q, 'rot': (ax, an) if an else None, 'c': c, 'mat': mat, 'light': light, 'd': d or self.d, 'off': off, 'keep': keep,
             'faces': [fm[f] for f in (faces.split() if faces else FACES)], 'art': {fm[k]: v for k, v in (art or {}).items()}, 'seed': len(self.b) * 7 + 3 if seed is None else seed,
             'grain': int(np.argmax(np.abs(S @ np.eye(3)['xyz'.index(grain)]))) if grain else int(np.argmax(s)), 'rnd': None}
        if rnd:
            rc = M[:3, :3] @ np.array(rnd[1], float) + M[:3, 3]
            e['rnd'] = ('s', None, rc, 0) if rnd[0] == 's' else (None, M[:3, :3] @ np.eye(3)['xyz'.index(rnd[0])], rc, rnd[2] if len(rnd) > 2 else 0)
        self.b.append(e); return e

    def cube(self, x, y, z, w, h, d, mat, **k):
        """Box w wide, h high, d deep whose bottom centre is at x, y, z."""
        return self.box((x - w / 2, y, z - d / 2), (x + w / 2, y + h, z + d / 2), mat, **k)

    def rod(self, axis, c, lo, hi, r, mat, n=None, slope=0, caps='both', **k):
        """Prism of n = 4, 8 or 16 sides (n = 2, 3: stepped round of upright boxes, may be tilted; default by size) along `axis` from lo to hi around c = the two other coordinates in x, y, z order. slope tilts the shading of a taper."""
        n = n or (4 if r < 1.05 else 2 if r < 2 else 8)
        if n > 4 and self._tilted(axis): n = 3
        if mat.hollow and n > 4: caps = 'none'
        ia = 'xyz'.index(axis); o = [q for q in range(3) if q != ia]; t = {2: 0, 3: 0, 4: 1, 8: T8, 16: T16}[n]
        ang = {2: (), 3: (), 4: (0,), 8: (0, 45), 16: (0, 22.5, 45, -22.5)}[n]
        ctr = np.zeros(3); ctr[o[0]], ctr[o[1]] = c; ctr[ia] = (lo + hi) / 2; e = 0
        fc = [{0: ('west', 'east'), 1: ('down', 'up'), 2: ('north', 'south')}[q] for q in range(3)]
        cap = {'both': fc[ia], 'none': (), 'lo': fc[ia][:1], 'hi': fc[ia][1:]}[caps]; g = k.pop('grain', axis)
        if n < 4:
            for hu, hv in ((r, r * .45), (r * .45, r), (r * .77, r * .77)) if n == 3 else ((r, r * .6), (r * .6, r)):
                a, b = ctr.copy(), ctr.copy(); a[ia], b[ia] = lo - e * .012, hi + e * .012; a[o[0]] -= hu; b[o[0]] += hu; a[o[1]] -= hv; b[o[1]] += hv
                self.box(a, b, mat, faces=' '.join(fc[o[0]] + fc[o[1]] + tuple(cap)), rnd=(axis, ctr, slope), grain=g, **k); e += 1
        for an in ang:
            for q in ((0, 1),) if n == 4 else ((0, 1), (1, 0)):
                a, b = ctr.copy(), ctr.copy(); a[ia], b[ia] = lo - e * .012, hi + e * .012
                a[o[q[0]]] -= r; b[o[q[0]]] += r; a[o[q[1]]] -= r * t; b[o[q[1]]] += r * t
                f = ' '.join(fc[o[q[0]]] + (fc[o[q[1]]] if n == 4 else ()) + tuple(cap))
                self.box(a, b, mat, rot=(axis, an, ctr) if an else None, faces=f, rnd=(axis, ctr, slope), grain=g, **k); e += 1

    def _tilted(self, axis):
        m = np.abs(self.M[:3, :3]); return np.abs(m - m.round()).max() > 1e-6 and m[:, 'xyz'.index(axis)].max() < .999

    def lathe(self, x, z, prof, mat, n=None, **k):
        """Turned body: prof = [(y0, y1, radius), ...] stacked discs around the vertical axis; shading follows the profile."""
        for i, (y0, y1, r) in enumerate(prof):
            up = prof[i + 1][2] if i + 1 < len(prof) else r; dn = prof[i - 1][2] if i else r
            self.rod('y', (x, z), y0, y1, r, mat, n, slope=math.atan2(dn - up, max(y1 - y0, .5) * 2), **k)

    def ring(self, axis, c, r, w, lo, hi, mat, n=8, only=None, **k):
        """Ring of n = 4, 8 or 16 straight pieces: outer radius r, wall w, along `axis` from lo to hi. only = indices of the pieces to draw (0 = +first axis, counting on)."""
        ia = 'xyz'.index(axis); o = [q for q in range(3) if q != ia]; t = {4: 1, 8: T8, 16: T16}[n]
        ctr = np.zeros(3); ctr[o[0]], ctr[o[1]] = c
        if self._tilted(axis):                                          # stepped ring of upright boxes
            for i in range(8) if only is None else only:
                a, b = np.zeros(3), np.zeros(3); a[ia], b[ia] = lo, hi; x, y = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)][i]
                for q, v in ((0, x), (1, y)):
                    if x and y: a[o[q]], b[o[q]] = sorted((v * r * .48, v * max(r * .8, r * .48 + w * .6)))
                    elif v: a[o[q]], b[o[q]] = sorted((v * (r - w), v * r))
                    else: a[o[q]], b[o[q]] = -r * .5, r * .5
                self.box(ctr + a, ctr + b, mat, rnd=(axis, ctr), **k)
            return
        for i in range(n) if only is None else only:
            a, b = np.zeros(3), np.zeros(3); a[ia], b[ia] = lo - (i % 2) * .015, hi + (i % 2) * .015
            a[o[0]], b[o[0]] = r - w, r; a[o[1]], b[o[1]] = -r * t, r * t - (w if n == 4 else 0)
            sg = -1 if axis == 'y' else 1
            with self.at(*ctr, axis=axis, angle=sg * i * 360 / n): self.box(a, b, mat, rnd=(axis, (0, 0, 0)), **k)

    def ball(self, x, y, z, r, mat, steps=4, n=None, sy=1., **k):
        """Ball (or egg with sy) made of discs."""
        for i in range(steps):
            y0, y1 = -1 + 2 * i / steps, -1 + 2 * (i + 1) / steps; m = (y0 + y1) / 2
            q = r * math.sqrt(1 - m * m) * (1.04 if steps > 2 else 1.1)
            m0 = len(self.b); self.rod('y', (x, z), y + y0 * r * sy, y + y1 * r * sy, q, mat, n, **k)
            for e in self.b[m0:]: e['rnd'] = ('s', None, self.M[:3, :3] @ np.array([x, y, z]) + self.M[:3, 3], 0)

    def plane(self, axis, at, a, b, art, d=None, light=None, back=True, rot=None, shade=0.):
        """Flat picture with transparent parts, seen from both sides. axis = its normal; a, b = corners in the two other coordinates. art(d, w, h) draws in texels as seen from +axis."""
        ia = 'xyz'.index(axis); o = [q for q in range(3) if q != ia]; p, q = np.zeros(3), np.zeros(3); p[ia] = q[ia] = at
        p[o[0]], q[o[0]] = sorted((a[0], b[0])); p[o[1]], q[o[1]] = sorted((a[1], b[1]))
        f, g = {'x': ('east', 'west'), 'y': ('up', 'down'), 'z': ('south', 'north')}[axis]
        flip = (lambda im: im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)) if axis == 'y' else (lambda im: im.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
        ar = {f: art}
        if back: ar[g] = (art, flip)
        e = self.box(p, q, None, faces=f + (' ' + g if back else ''), art=ar, d=d, light=light, rot=rot, keep=True); e['shade'] = shade; return e

    # -- painting
    def _solid(self):
        s = [e for e in self.b if e['mat'] is not None and e['mat'].solid]
        s = s or [dict(a=np.full(3, 900.), b=np.full(3, 901.), R=np.eye(3), c=np.full(3, 900.))]
        return [np.array([e[k] for e in s], float) for k in ('a', 'b', 'R', 'c')]

    def _face(self, e, f):
        p, u, v, _ = models._face(f, e['a'], e['b']); p, u, v = np.array(p), np.array(u, float), np.array(v, float)
        w, h = max(1, round(np.linalg.norm(u) * e['d'])), max(1, round(np.linalg.norm(v) * e['d']))
        i, j = np.meshgrid(np.arange(w), np.arange(h)); c = _C(); c.w, c.h, c.i, c.j, c.face = w, h, i, j, f
        s, t = (i + .5) / w, (j + .5) / h; c.u, c.v = s * np.linalg.norm(u), t * np.linalg.norm(v)
        c.L = p + s[..., None] * u + t[..., None] * v; c.W = (c.L - e['c']) @ e['R'].T + e['c']
        c.n0 = models.NORMALS[FACES.index(f)]; c.n = e['R'] @ c.n0; c.p, c.uv, c.vv = p, u, v
        c.ax, c.s, c.off, c.C, c.S = e['grain'], e['seed'], e['off'], e['c'], e['b'] - e['a']
        g = c.L * e['d']; c.oi = int(round(g[0, 0] @ np.abs(_n(u[None])[0]) - .5)) if np.abs(u).sum() else 0
        c.oj = int(round(-g[0, 0] @ np.abs(_n(v[None])[0]) + .5)) if np.abs(v).sum() else 0
        c.oi, c.oj = c.oi % 840, c.oj % 840
        c.kind, c.N, c.round = None, np.broadcast_to(c.n, c.W.shape), e['rnd'] is not None; c.ctr = e['rnd'][2] if e['rnd'] else e['c']
        if e['rnd']:
            k, ax, ctr, sl = e['rnd']; rel = c.W - ctr
            if k == 's': c.kind, c.N = 's', _n(rel)
            elif abs(c.n @ ax) < .5:
                rad = _n(rel - (rel @ ax)[..., None] * ax); c.kind = 'xyz'[int(np.argmax(np.abs(ax)))] if np.abs(ax).max() > .95 else 'o'
                c.N = rad * math.cos(sl) + ax * math.sin(sl) * (1 if ax[1] >= 0 else -1)
        return c

    def paint(self):
        lo, hi, Rm, o = self._solid(); todo = []; pts, nrm = [], []; n = 0
        def add(P, N):
            nonlocal n
            pts.append(P.reshape(-1, 3)); nrm.append(np.broadcast_to(N, P.shape).reshape(-1, 3)); n += pts[-1].shape[0]; return n - pts[-1].shape[0], P.shape[:-1]
        for e in self.b:
            for f in e['faces']:
                c = self._face(e, f); E = []
                su, sv = _n(e['R'] @ c.uv), _n(e['R'] @ c.vv); hu, hv = np.linalg.norm(c.uv) / c.w / 2 + .3, np.linalg.norm(c.vv) / c.h / 2 + .3
                for P, D in ((c.W[0], -sv * hv), (c.W[-1], sv * hv), (c.W[:, 0], -su * hu), (c.W[:, -1], su * hu)):
                    E.append((add(P + D - c.n * .2, c.n), add(P + D + c.n * .2, c.n), D))
                todo.append((e, f, c, add(c.W + c.n * .07, c.n), E))
        op, ins = _occl(np.concatenate(pts), np.concatenate(nrm).copy(), lo, hi, Rm, o, _DIRS, self.far, self.floor)
        get = lambda A, r: A[r[0]:r[0] + int(np.prod(r[1]))].reshape(r[1])
        for e, f, c, r, E in todo:
            inside = get(ins, r)
            if inside.all() and not e['keep']: continue
            c.open = get(op, r).copy()
            if inside.any() and not inside.all():                      # texels half covered by a neighbour take the shade next to them
                idx = ndimage.distance_transform_edt(inside, return_distances=False, return_indices=True); c.open = np.where(inside, c.open[tuple(idx)] * .85, c.open)
            yield e, f, self._shade(e, f, c, [(~get(ins, x) & ~get(ins, y), D) for x, y, D in E])

    def _shade(self, e, f, c, edges):
        m = e.get('mat2', {}).get(f, e['mat']); img = np.zeros((c.h, c.w, 4))
        if m is not None:
            res = m.fn(c); res = res if isinstance(res, tuple) else (res,)
            lev = np.broadcast_to(np.asarray(res[0], float), (c.h, c.w)).copy(); ri = np.broadcast_to(res[1] if len(res) > 1 else 0, (c.h, c.w)).astype(int)
            al = res[2] if len(res) > 2 else m.alpha
            if c.kind and m.form: lev += m.form * (np.maximum(c.N @ L1, .85 * (c.N @ L2)) - .45)
            if c.kind and m.gloss: lev += m.gloss * np.maximum(np.clip(c.N @ L1, 0, 1) ** 30, .8 * np.clip(c.N @ L2, 0, 1) ** 30)
            if not c.kind and m.gloss: q = (c.u + c.v * .6 + c.off) / 8 % 1; lev += m.gloss * .5 * ((q > .15) & (q < .27))
            B = np.zeros((c.h, c.w)); up = c.n[1]; ax = e['rnd'][1] if e['rnd'] else None
            for k, (ok, D) in enumerate(edges):
                if c.kind and (ax is None or abs(_n(D) @ ax) < .5): continue
                hz = _n(D)[1]; g = .1 if up > .7 else 0 if up < -.7 else (.16 if hz > .5 else -.1 if hz < -.5 else (.06 if k == 2 else -.02))
                sl = [(0, slice(None)), (-1, slice(None)), (slice(None), 0), (slice(None), -1)][k]; nt = c.h if k < 2 else c.w
                B[sl] += g * ok * (1 if nt > 2 else .6)
            lev += m.bev * np.clip(B, -.12, .2) - m.ao * .62 * (1 - c.open) ** 1.15 + m.ao * .05
            nr = len(m.ramps[0]); lev += m.dith * (h3(c.i, c.j, FACES.index(f), c.s) - .5) / (nr - 1) * (min(c.w, c.h) > 2)
            k = np.clip(np.round(lev * (nr - 1)), 0, nr - 1).astype(int); img[..., :3] = np.stack(m.ramps)[np.minimum(ri, len(m.ramps) - 1), k]; img[..., 3] = al
        if f in e['art']:
            fn = e['art'][f]; flip = None
            if isinstance(fn, tuple): fn, flip = fn
            im = Image.new('RGBA', (c.w, c.h), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), c.w, c.h); im = flip(im) if flip else im
            a = np.asarray(im, float); k = a[..., 3:] / 255; dark = 1 - .55 * (1 - c.open) ** 1.1 if m is not None else 1 - e.get('shade', 0) * (1 - c.open)
            rgb = a[..., :3] * dark[..., None] if m is not None or e.get('shade') else a[..., :3]
            img[..., :3] = img[..., :3] * (1 - k) + rgb * k; img[..., 3:] = np.maximum(img[..., 3:], a[..., 3:])
        if img[..., 3].min() < 1 and img[..., 3].max() > 0:             # no dark fringe around cut-outs
            idx = ndimage.distance_transform_edt(img[..., 3] < 1, return_distances=False, return_indices=True); img[..., :3] = img[tuple(idx)][..., :3]
        return np.clip(np.round(img), 0, 255).astype(np.uint8)

    # -- writing
    def _settle(self):
        """Moves a face outwards by a hair where it would lie in the same plane as a face of an earlier box, so nothing flickers."""
        seen = []
        for e in self.b:
            for f in e['faces']:
                k = FACES.index(f); n0 = models.NORMALS[k]; ax = int(np.argmax(np.abs(n0))); up = n0[ax] > 0; o = [q for q in range(3) if q != ax]; n = e['R'] @ n0
                a, b = e['a'].copy(), e['b'].copy(); flat_ = abs(a[ax] - b[ax]) < 1e-9
                C = np.zeros((4, 3)); C[:, ax] = (b if up else a)[ax]
                for i, (u, v) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))): C[i, o[0]] = (a, b)[u][o[0]]; C[i, o[1]] = (a, b)[v][o[1]]
                W = (C - e['c']) @ e['R'].T + e['c']; lo, hi, d = W.min(0) + .02, W.max(0) - .02, float(W[0] @ n); d0 = d
                near = [t for t in seen if t[0] @ n > .9999 and abs(t[1] - d) < .3 and (np.where(np.abs(n) > .99, 1, np.minimum(hi, t[3]) - np.maximum(lo, t[2])) > 0).all()]
                while any(abs(t[1] - d) < .0115 for t in near): d += .012
                if d > d0:
                    if up or flat_: e['b'][ax] += (d - d0) * (1 if up else -1)
                    if not up or flat_: e['a'][ax] -= (d - d0) * (-1 if up else 1)
                seen.append((n, d, lo, hi))

    def write(self):
        """Paint all faces, pack them into 32x32 pages, write textures and model; returns (min corner, max corner) in modelling space."""
        self._settle()
        ends = lambda e: np.array([[(e['a'], e['b'])[(k >> q) & 1][q] for q in range(3)] for k in range(8)])
        Q = np.concatenate([(ends(e) - e['c']) @ e['R'].T + e['c'] for e in self.b] + [np.array(r[:2], float) for r in self.raw])
        lo, hi = Q.min(0), Q.max(0); sh = np.array([8, 8 - (lo[1] + hi[1]) / 2, 8])
        tiles, ids, el, by = [], {}, [], {}
        for e, f, im in self.paint(): by.setdefault(id(e), (e, {}))[1][f] = im
        for e, fs in by.values():
            cuts = []
            for q in range(3):
                n = max(1, math.ceil(round((e['b'][q] - e['a'][q]) * e['d']) / PAGE)); st = PAGE / e['d']
                cuts.append([e['a'][q] + k * st for k in range(n)] + [e['b'][q]])
            for ix in range(len(cuts[0]) - 1):
                for iy in range(len(cuts[1]) - 1):
                    for iz in range(len(cuts[2]) - 1):
                        a = np.array([cuts[0][ix], cuts[1][iy], cuts[2][iz]]); b = np.array([cuts[0][ix + 1], cuts[1][iy + 1], cuts[2][iz + 1]]); fc = {}
                        for f, im in fs.items():
                            ax = np.argmax(np.abs(models.NORMALS[FACES.index(f)])); side = models.NORMALS[FACES.index(f)][ax]
                            if (side > 0 and abs(b[ax] - e['b'][ax]) > 1e-6) or (side < 0 and abs(a[ax] - e['a'][ax]) > 1e-6): continue
                            p, u, v, _ = (np.array(x, float) for x in models._face(f, e['a'], e['b'])); p2, u2, v2, _ = (np.array(x, float) for x in models._face(f, a, b))
                            H, W = im.shape[:2]
                            rng = lambda q, q2, L: (0, L) if np.linalg.norm(q) < 1e-9 else (int(round((p2 - p) @ q / (q @ q) * L)), int(round(((p2 - p) @ q + np.linalg.norm(q2) * np.linalg.norm(q)) / (q @ q) * L)))
                            x0, x1 = rng(u, u2, W); y0, y1 = rng(v, v2, H); t = im[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]
                            if t[..., 3].max() == 0: continue
                            key = (t.shape, t.tobytes())
                            if key not in ids: ids[key] = len(tiles); tiles.append(t)
                            fc[f] = ids[key]
                        if fc: el.append((e, a, b, fc))
        pos, npg = _pack([t.shape[:2] for t in tiles]); out = []
        for k in range(npg):
            pg = np.zeros((PAGE, PAGE, 4), np.uint8); used = np.zeros((PAGE, PAGE), bool)
            for t, (g, x, y) in zip(tiles, pos):
                if g == k: pg[y:y + t.shape[0], x:x + t.shape[1]] = t; used[y:y + t.shape[0], x:x + t.shape[1]] = True
            if not used.all(): pg = pg[tuple(ndimage.distance_transform_edt(~used, return_distances=False, return_indices=True))]
            rp.texture(f'item/{self.name}_{k}', pg)
        for old in glob.glob(os.path.join(rp.NS, 'textures', 'item', f'{self.name}_*.png')):       # pages of an earlier, larger version
            k = os.path.basename(old)[len(self.name) + 1:-4]
            if k.isdigit() and int(k) >= npg: os.remove(old)
        for e, a, b, fc in el:
            uv = {}; tx = {}
            for f, t in fc.items():
                g, x, y = pos[t]; h, w = tiles[t].shape[:2]; uv[f] = [x * 16 / PAGE, y * 16 / PAGE, (x + w) * 16 / PAGE, (y + h) * 16 / PAGE]; tx[f] = f'#{g}'
            r4 = lambda v: [round(float(q), 4) for q in v]
            out.append(rp.box(r4(a + sh), r4(b + sh), tx, ' '.join(fc), (*e['rot'], r4(e['c'] + sh)) if e['rot'] else None, uv, e['light']))
        for a, b, fc, uv in self.raw:                                   # faces with a texture of their own (animations)
            out.append(rp.box([round(float(q), 4) for q in np.array(a) + sh], [round(float(q), 4) for q in np.array(b) + sh], fc, ' '.join(fc), None, uv))
        rp.model(self.name, out, {**{str(k): f'item/{self.name}_{k}' for k in range(npg)}, **self.tex},
                 {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})             # an item display turns its model half round; turned back here, so yaw 0 faces south
        self.count, self.elements, self.pages = len(by), len(out), npg
        return lo, hi


def _pack(sizes):
    """Shelf-free packing of rectangles into square pages: first free place, largest first."""
    pos = [None] * len(sizes); occ = []
    for i in sorted(range(len(sizes)), key=lambda q: (-max(sizes[q]), -sizes[q][0] * sizes[q][1])):
        h, w = sizes[i]
        for g in range(len(occ) + 1):
            if g == len(occ): occ.append(np.zeros((PAGE, PAGE), bool))
            S = np.zeros((PAGE + 1, PAGE + 1), int); S[1:, 1:] = occ[g].cumsum(0).cumsum(1)
            free = S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w] == 0
            if free.any():
                y, x = np.argwhere(free)[0]; occ[g][y:y + h, x:x + w] = True; pos[i] = (g, int(x), int(y)); break
    return pos, len(occ)


# ------------------------------------------------------------------ colours
MAHOG, WALNUT, OAK, PINE = '2a0f10 4a1c17 6e2c1d 944326 b8653a d98f5a', '23140f 3d2417 5c3a22 7d5430 9f7444 c29a64', '3b2415 5f3e20 87602f b08745 cfab62 e8cf8e', '6a4020 93612f bb8744 dcae66 f2d08f fdeab8'
EBONY, JAPAN = '120c10 221820 352731 4d3a44 6b5560 97808a', '07080d 12131c 20222f 34384a 59607a 9aa5c0'
BRASS, GOLD, SILVER = '3a2210 6b4416 a0701f d19d35 f0c95c fdeb9e fffbe0', '5a2c08 97500b d0800f f3b21c ffdb4a fff3a0 ffffe8', '2b2f3f 4e5568 7c8598 abb4c0 d4dae0 f2f6f8 ffffff'
COPPER, VERDI, IRON = '3a120d 6e2718 a54526 d26c3a f09a5c ffcc98 ffefdc', '1f3b36 2f5f54 4a8a78 75b39c a6d6bd', '0f1116 1e2129 31353f 4a505c 6d7480 9aa2ab'
RUST, STEEL = '2a120c 4b2113 74361a 9d5427 c07b41', '1d2430 38424f 5a6673 828e99 aab5bc d3dbdf f6fafa'
CHINA, CREAM, BLUE = '7486b4 a3b4d8 cbd8ea e6eef5 f7fbfd ffffff', '9c7f63 c4a886 e0cbaa f1e4c8 fbf5e4 ffffff', '121c58 1d3a8c 2c5bbd 5487d8 8cb4ea'
PAPER, VELLUM = '8a6a3c b5935a d6b97e ead6a2 f6ead0 fffaf0', '6f4a24 9c6f39 c39a58 dfbd7d f0d9a4 fbeecb'
LEATH, LRED, LBLACK, LGREEN = '2c140c 4c2414 723a1e 98562c bd7a42 dda468', '2e0a10 571420 862430 b03c3c d0645a eb9a84', '0d0b10 1d1a22 312c36 4a434e 6d6470 9a90a0', '0d2018 173626 28553a 437a52 6fa274 a3cc9a'
LINEN, VELVET, NAVY, SAND = '8d8fae b4b6cc d4d5e0 ebebef fbfaf6 ffffff', '2c0618 560b22 8a1429 b9252f dc4a3e f07c5e', '0d1230 1a2450 2a3a76 41589e 6a86c4 a3bbe4', '7d6440 a88a58 cdb07a e6d0a0 f6e8c8'
WICK, ROPE = '4d2c14 7c4d22 ab7634 d09d50 ebc77c fae6b0', '5b4326 86683c b08f58 d2b57c ecd8a8'
ROSE, SKYB = '5e1838 93284f c54a6c e67c8e f8b5b4 ffe0d8', '2f4d86 4d78b8 77a6dc a8cdf0 d8edfb'
GLASSW, GLASSG, ICE = '9fc6d2 c6e2e8 e4f4f5 ffffff', '3f7a62 72b08c b4dcbc f2fff0', '5f9ccc 8cc3e6 b5dff3 d9f2fb f6fdff ffffff'
BANANA, BANGR, LEAF = '8a5a14 c48a1c edba28 ffdc48 fff08a', '2f5c1c 4f8427 7db038 abd052 d6ea84', '12371f 1d5a2c 318040 55a852 8fd070'
RED, BLUEP, YELP = '4a0b14 851522 bf2430 e34b42 f58a6c', '0e2a6a 164ca4 2478d2 4aa8ec 90d8f8', 'a45c0c dc9414 fbc824 ffe75a fff8a8'
BREAD, CARAM, PINK = '5e2c10 8d4a1a bd7328 dfa048 f4cc7e fdeab4', '6e2408 a63f0c d8681a f39a34 ffc866 fff0b0', 'a8325c d85a80 f28aa0 ffbcc0 ffe6e0'
FISHB, PLUM = '22354e 3b587a 6485a6 98b6cc cfe2ea f8ffff', '2a1030 4a1c4c 74306c a24c8a cf80ac'

M_BRASS, M_GOLD, M_SILVER = metal(BRASS), metal(GOLD, base=.52), metal(SILVER, base=.5)
M_OLDBRASS, M_COPPER = metal(BRASS, patina='4a3a1c 6e6030 93904e b3b878', base=.4), metal(COPPER, patina=VERDI)
M_IRON, M_STEEL, M_JAPAN = metal(IRON, shine=.5, base=.42), metal(STEEL), metal(JAPAN, brush=.02, shine=.8, base=.3)
W_MAHOG, W_WALNUT, W_OAK, W_PINE, W_EBONY = wood(MAHOG), wood(WALNUT), wood(OAK), wood(PINE), wood(EBONY)


# ------------------------------------------------------------------ small shared parts
ALL = {}


def prop(name, scale=1., d=2, **k):
    """Registers a drawing function under a prop id with its usual scale."""
    def dec(fn): ALL[name] = (fn, scale, d, k); return fn
    return dec


def hx(s, a=255):
    """Hex colour to RGBA."""
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def sprite(rows, pal, x=0, y=0):
    """Art from letters: rows of text, pal = {letter: hex}; other letters stay clear."""
    def art(d, w, h):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in pal: d.point((x + i, y + j), hx(pal[ch]))
    return art


def flame(p, x, y, z, s=1.):
    """Small candle or lamp flame, glowing."""
    p.cube(x, y, z, .9 * s, 1.1 * s, .9 * s, flat('e8641c f59a2c ffc94a', bev=0, ao=0), light=15)
    p.cube(x, y + .9 * s, z, .55 * s, 1.2 * s, .55 * s, flat('ffc94a ffe88a fffbd8', bev=0, ao=0), light=15)


# ------------------------------------------------------------------ the gypsies' wonders and the workshop
def _scales():
    """Gold fish scales in one lattice over all plates of the body: dark rims, a glint on each."""
    t = np.array([[-.3, .02, .16, .02], [-.3, .04, .1, .0], [.0, -.24, -.3, -.24]])
    def fn(c):
        X = np.floor(c.W[..., 0] * 2).astype(int); Y = np.floor(-c.W[..., 1 if abs(c.n[1]) < .5 else 2] * 2).astype(int); ny = c.N[..., 1]
        return np.interp(ny, [-1, -.5, 0, .5, 1], [.3, .36, .52, .72, .66]) + t[Y % 3, (X + 2 * (Y // 3 % 2)) % 4] * (1 if abs(c.n[0]) < .5 else 0)
    return Mat(GOLD, fn, form=0, bev=.4, ao=.8, dith=0)


def _head():
    """Plain gold of the head plates, bright on top."""
    return Mat(GOLD, lambda c: np.interp(c.N[..., 1], [-1, -.5, 0, .4, .7, 1], [.3, .38, .55, .74, .95, .76]), form=0, bev=.8, ao=.8, dith=.1)


def _ribs(m, k=2):
    """Fine ridges, for fins."""
    def fn(c): return m.fn(c) + np.where((c.i if c.w > c.h else c.j) % k == 0, -.2, .06)
    return Mat(m.ramps, fn, form=0, bev=1.2)


def _fish_body(p, x0, x1, mat):
    """The plates of a gold fish between x0 and x1 (nose -10, tail root 6)."""
    prof = [(-10, -9, 1.3, .8), (-9, -7.5, 2.4, 1.3), (-7.5, -5.5, 3.3, 1.8), (-5.5, -3.5, 4.0, 2.2), (-3.5, -1.5, 4.3, 2.4), (-1.5, .5, 4.1, 2.3), (.5, 2.5, 3.5, 2.0), (2.5, 4.5, 2.7, 1.5), (4.5, 6, 1.8, 1.0)]
    for i, (a, b, h, t) in enumerate(prof):
        if b <= x0 or a >= x1: continue
        e = .18 if i % 2 else 0
        m = _head() if b <= -5.5 else mat
        p.box((a, 6 - h - e, -t * .62 - e), (b + .4, 6 + h + e, t * .62 + e), m, rnd=('x', (0, 6, 0)), grain='x')
        p.box((a, 6 - h * .68 - e, -t - e), (b + .4, 6 + h * .68 + e, t + e), m, rnd=('x', (0, 6, 0)), grain='x')


@prop('goldfish', 0.18)
def goldfish(p):
    """The colonel's little gold fish, jointed, with ruby eyes. 23 wide, 6 deep, 12 high, head to the west, side to the front; stands on its belly fins."""
    _fish_body(p, -10, 6, _scales()); fin = _ribs(M_GOLD)
    for s in (1, -1):                                                    # eyes, gill covers, side fins
        p.box((-8.2, 6.2, s * 1.2), (-6.4, 8, s * 2.0), M_GOLD); p.box((-7.8, 6.6, s * 1.9), (-6.8, 7.6, s * 2.45), flat('5a0618 b0102c f0304a ff9aa0', gloss=1), light=5)
        p.box((-5.6, 3.6, s * 2.0), (-5, 8, s * 2.6), M_GOLD)
        p.box((-4.4, 4.2, s * 2.3), (-.8, 5.8, s * 2.8), fin, rot=('z', -22.5, (-4.4, 5, 0)))
        p.box((-3.5, .6, s * .8), (-1.6, 2.2, s * 1.4), fin); p.box((-2.8, 0, s * .9), (-1, 1, s * 1.5), fin)
    p.box((-10.6, 5.2, -.8), (-9.8, 5.9, .8), M_GOLD); p.box((-10.5, 6.2, -.7), (-9.8, 6.9, .7), M_GOLD)
    for x0, x1, y in ((-5, 2, 10.6), (-4, 1.6, 11.4), (-3, .6, 12.1)): p.box((x0, y - 1, -.4), (x1, y, .4), fin)
    p.box((.6, 1.7, -.4), (3, 3.2, .4), fin)
    p.box((5.6, 4.9, -.7), (7.2, 7.1, .7), M_GOLD)
    for s in (1, -1):                                                    # tail like an open fan
        p.box((6.4, 6 + s * .2 - 1, -.45), (12.6, 6 + s * .2 + 1, .45), fin, rot=('z', s * 45, (6.4, 6, 0)))
        p.box((6.4, 6 + s * .5 - 1, -.4), (12, 6 + s * .5 + 1, .4), fin, rot=('z', s * 22.5, (6.4, 6, 0)))
        p.box((11.4, 6 + s * .3 - 1.4, -.35), (13.6, 6 + s * .3 + .8, .35), fin, rot=('z', s * 45, (6.4, 6, 0)))


@prop('goldfish_unfinished', 0.3)
def goldfish_unfinished(p):
    """A gold fish half made on the goldsmith's steel block: scaled head, wire ribs behind, tail, loose scales, tweezers and hammer beside it. 31 wide, 21 deep, 12 high."""
    p.box((-13, 0, -6), (11, 2, 6), W_WALNUT); p.box((-12, 2, -5), (10, 3, 5), M_STEEL); p.box((-12.6, .0, -6.4), (-11, 1.2, 6.4), W_WALNUT)
    with p.at(0, 1.6, 0):
        _fish_body(p, -10, -1.6, _scales())
        for s in (1, -1):
            p.box((-8.2, 6.2, s * 1.2), (-6.4, 8, s * 2.0), M_GOLD)
            p.box((-7.8, 6.6, s * 1.9), (-6.8, 7.6, s * 2.4), flat('5a0618 b0102c f0304a ff9aa0', gloss=1), light=4)
            p.box((-5.6, 3.6, s * 2.0), (-5, 8, s * 2.6), M_GOLD)
        p.box((-1.6, 5.6, -.4), (7, 6.4, .4), M_GOLD)                    # wire spine and ribs
        for x, h, t in ((0, 3.9, 2.2), (1.8, 3.3, 1.9), (3.6, 2.5, 1.4), (5.4, 1.7, .9)):
            for s in (1, -1): p.box((x, 6 - h, s * t), (x + .5, 6 + h, s * (t - .5)), M_BRASS); p.box((x, 6 + s * h, -t), (x + .5, 6 + s * (h - .5), t), M_BRASS)
    for i, (x, z) in enumerate(((3, 3.6), (5.5, 4), (7.6, 2.8), (6.2, -3.4), (8.6, -2), (1, 4.2))):
        p.box((x, 3, z), (x + 1.4, 3.35, z + 1.2), M_GOLD, rot=('y', (22.5, -22.5, 45)[i % 3]))
    p.box((8.2, 3, .2), (9.6, 3.6, 1.6), M_GOLD)                         # tail plate
    with p.at(3, 0, 7.6, 'y', 22.5): p.box((-8, 0, -.8), (3, .8, 0), M_STEEL); p.box((-8, 0, .7), (3, .8, 1.4), M_STEEL); p.box((2.4, 0, -.8), (4, 1, 1.4), M_STEEL)
    with p.at(12.5, 0, 0, 'y', -22.5): p.rod('z', (0, 1.2), -7, 5, .7, W_OAK, 4); p.rod('x', (1.3, -7.5), -2.6, 2.6, 1.3, M_STEEL, 8)


def _ice():
    """Clear blue ice with cracks and long sheens."""
    def fn(c):
        x, y, z = (c.W[..., k] for k in range(3)); e = np.minimum(np.minimum(c.i, c.w - 1 - c.i), np.minimum(c.j, c.h - 1 - c.j))
        cr = np.abs(vn(c.u / 5, c.v / 5, 0, c.s) - .5) < .022; fr = vn(c.u / 3, c.v / 9, 2, c.s)
        q = (c.u + c.v * .8) / 13 % 1; sh = (q > .2) & (q < .3) | (q > .36) & (q < .39)
        lev = .36 + .34 * (fr - .5) + .4 * cr + .32 * sh + .4 * (e == 0) + .15 * (e == 1)
        return lev, 0, np.clip(138 + 90 * cr + 60 * sh + 100 * (e == 0) + 50 * (e == 1) + 90 * (fr - .5), 96, 240)
    return Mat('3f86c4 64a8dc 94cbec c2e6f6 eefaff ffffff', fn, bev=0, ao=0, form=0, solid=False)


@prop('ice_block', 1.)
def ice_block(p):
    """The block of ice, 2 x 1.5 x 1.5 m, on two beams in its own meltwater, full of needles that break the light into small coloured stars; glows a little."""
    for z in (-7, 7): p.box((-15, 0, z - 1.5), (15, 2, z + 1.5), W_OAK)
    def water(d, w, h):
        rng = np.random.default_rng(4); y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x - w / 2) / w * 2, (y - h / 2) / h * 2) + .3 * (vn(x / 7., y / 7., 0, 3) - .5)
        for j in range(h):
            for i in range(w):
                if r[j, i] < .93: d.point((i, j), (188, 226, 240, 120) if r[j, i] > .86 else (150, 200, 224, 90) if (i + j * 2) % 17 > 2 else (236, 250, 255, 150))
    p.plane('y', .06, (-17, -14), (17, 14), water, d=1, back=False)
    p.box((-15.5, 2, -11.5), (15.5, 25, 11.5), _ice(), light=6, seed=5)
    n = flat(ICE, base=.86, mottle=.2, bev=0, ao=0)
    core = Mat(ICE, lambda c: (.8 + .3 * (vn(c.W[..., 0] / 3, c.W[..., 1] / 3, c.W[..., 2] / 3, 4) - .5), 0, np.clip(230 * (vn(c.W[..., 0] / 5, c.W[..., 1] / 4, c.W[..., 2] / 5, 9) - .34), 0, 150)), bev=0, ao=0, form=0, solid=False)
    p.box((-9, 6, -5), (9, 20, 5), core, light=8)
    def crack(d, w, h):                                                 # frozen fissures
        r = np.random.default_rng(3)
        for x0 in (w * .2, w * .55, w * .8):
            x = x0
            for y in range(h):
                x += r.uniform(-.9, .9); d.point((x, y), (240, 252, 255, 190)); d.point((x + 1, y), (190, 228, 244, 110))
                r.random() < .22 and d.line((x, y, x + r.uniform(-6, 6), y + r.uniform(1, 5)), fill=(222, 244, 252, 130))
    with p.at(4, 13.5, 0, 'y', 45): p.plane('z', 0, (-10, -10), (9, 10), crack, light=9)
    with p.at(-6, 13.5, 1, 'y', -22.5): p.plane('z', 0, (-8, -10), (9, 10), crack, light=9)
    rng = np.random.default_rng(12); ax = 'xyz'
    for k in range(20):                                                 # inner needles
        c = np.array([rng.uniform(-11, 11), rng.uniform(6, 20), rng.uniform(-8, 8)]); L = rng.uniform(4, 9); s = np.array([.22, .22, .22]); a = k % 3; s[a] = L / 2
        c[a] = np.clip(c[a], (-15 + L / 2, 2.5 + L / 2, -11 + L / 2)[a], (15 - L / 2, 24.5 - L / 2, 11 - L / 2)[a])
        r = [q for q in range(3) if q != a][k // 3 % 2]
        p.box(c - s, c + s, n, rot=(ax[r], (22.5, -45, 45, -22.5)[k % 4] if L < 7 else (22.5, -22.5)[k % 2]), light=11)
    for k, col in enumerate(('ff9ac0 ffd8e6', 'ffb04a ffe8b0', '7ae0ff d8faff', 'ffe25a fffbd0', 'c0a0ff ece0ff', '8affc0 e0fff0', 'ff8a6a ffd8c8', 'ffe25a fffbd0', '7ae0ff d8faff')):
        x, y, z = ((-9, 19, 10.7), (4, 8, 10.7), (10.5, 20, 10.7), (14.7, 14, 3), (14.7, 21, -6), (-5, 13, 10.7), (6, 17, -10.7), (-14.7, 17, -3), (-8, 9, -10.7))[k]
        m = flat(col, base=.7, bev=0, ao=0)
        for w, h, t in ((2.4, .5, .5), (.5, 2.4, .5), (.5, .5, 2.4)): p.cube(x, y - h / 2, z, w, h, t, m, light=15)
    def frost(d, w, h):
        y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x) / w, np.minimum(y, h - 1 - y) / h); v = vn(x / 4., y / 4., 0, 7) * .9 + .55 - e * 2.6
        for b in range(h):
            for a in range(w):
                if v[b, a] > .62: d.point((a, b), (246, 253, 255, 225 if v[b, a] > .8 else 130))
    p.plane('y', 25.15, (-15, -11), (15, 11), frost, back=False, light=6)


@prop('magnet_ingots', 0.7)
def magnet_ingots(p):
    """Melquiades' two magnetised iron ingots with a pan, a pot, a key, a horseshoe, tongs and bristling nails clinging to them. 28 wide, 19 deep, 17 high."""
    M = metal('252a34 414a58 5f6a7a 828e9c a8b3bd d2dade', shine=.7, base=.5, brush=.04); dk = flat('0f1116 1e2129 31353f')
    def ingot():
        p.box((-9.4, 0, -4.5), (9.4, 1, 4.5), M); p.box((-9, 1, -2.4), (9, 5, 2.4), M)
        for s in (1, -1): p.box((-9.2, .7, s * 2.7), (9.2, 5.2, s * 4.5), M, rot=('x', -s * 22.5, (0, .9, s * 4.5)))
        p.box((-5, 4.9, -1.2), (5, 5.1, 1.2), dk); p.box((-4.6, 5, -.5), (4.6, 5.3, .5), M)
    with p.at(1, 0, 4): ingot()
    with p.at(-1.6, 0, -5.4): ingot()
    with p.at(-11, 5, -4.6):                                             # frying pan stuck to the west end of the far one
        p.rod('x', (0, 0), -.2, .8, 4.2, M_IRON); p.ring('x', (0, 0), 4.5, .7, -1.4, .3, M_IRON); p.box((-.9, 3.8, -.7), (-.1, 12, .7), M_IRON)
        p.box((-1, 10.6, -.35), (0, 11.4, .35), dk)
    with p.at(10.4, 3.4, 4):                                             # copper pot on its side
        p.rod('x', (0, 0), 0, 5, 3, M_COPPER); p.ring('x', (0, 0), 3.4, .7, 4.6, 5.6, M_COPPER); p.box((5.03, -2.2, -2.2), (5.1, 2.2, 2.2), flat('24100c 3a1a12', bev=0))
        p.box((1.6, 2.9, -.4), (4.2, 4.1, .4), M_IRON)
    nail = metal(STEEL, base=.55, brush=0)
    def spike(x, y, z, axis, a, L):
        r = (axis, a, (x, y, z)); p.box((x - .22, y, z - .22), (x + .22, y + L, z + .22), nail, rot=r)
        p.box((x - .6, y + L, z - .6), (x + .6, y + L + .4, z + .6), nail, rot=r)
    for x, z, ax, a, L in ((-6.6, 4, 'z', 22.5, 3), (-5.4, 4.6, 'z', 0, 3.8), (-4.4, 3.4, 'x', 22.5, 3.2), (-3.2, 4.4, 'z', -22.5, 3), (4, 3.6, 'z', 22.5, 3.4), (5.2, 4.6, 'x', 22.5, 2.8), (6.6, 4, 'z', -22.5, 3.6)):
        spike(x, 5, z, ax, a, L)
    for x, y, a in ((-6, 3.4, 90), (0, 2.6, 67.5), (6, 3.6, 90)):
        p.box((x - .22, y, -2.6), (x + .22, y + .44, 1.6), nail); p.box((x - .6, y - .4, 1.4), (x + .6, y + .8, 1.8), nail)
    with p.at(4.6, 2.7, 7.4, 'x', -22.5):
        H = flat(RUST, base=.62); p.ring('z', (0, 0), 2.6, .9, 0, .9, H, only=(0, 1, 2, 3, 4)); p.box((1.7, -2.4, 0), (2.6, -1, .9), H)
        p.box((-2.6, -2.4, 0), (-1.7, -1, .9), H)
    with p.at(-4.6, 2.8, 7.3, 'x', -22.5):
        p.ring('z', (0, 0), 1.3, .5, 0, .6, M_BRASS); p.box((1.1, -.3, 0), (5, .3, .6), M_BRASS); p.box((3.6, -1.4, 0), (4.1, 0, .6), M_BRASS)
        p.box((4.5, -1.6, 0), (5, 0, .6), M_BRASS)
    with p.at(0, 5.3, -5.4):                                             # tongs lying on the far one
        for s in (1, -1): p.box((-8.4, 0, -.4), (6.6, .8, .4), M_IRON, rot=('y', s * 22.5, (2.4, 0, 0)))


@prop('telescope', 0.9)
def telescope(p):
    """Brass telescope on a wooden tripod, raised towards the front. 19 wide, 26 deep, 31 high."""
    for s in (1, -1):
        p.box((s * 1.6 - .8, -2.2, -.8), (s * 1.6 + .8, 17, .8), W_OAK, rot=('z', s * 22.5, (s * 1.6, 17, 0)))
        p.box((s * 1.6 - 1, 5, -1), (s * 1.6 + 1, 6, 1), M_OLDBRASS, rot=('z', s * 22.5, (s * 1.6, 17, 0)))
    p.box((-.8, -2.2, -2.4), (.8, 17, -.8), W_OAK, rot=('x', 22.5, (0, 17, -1.6))); p.box((-1, 5, -2.6), (1, 6, -.6), M_OLDBRASS, rot=('x', 22.5, (0, 17, -1.6)))
    p.box((-5.6, 7, -.4), (5.6, 7.8, .4), W_OAK); p.box((-.4, 7, -5.4), (.4, 7.8, 0), W_OAK)
    p.lathe(0, -.5, [(15.4, 17, 2.6), (17, 18, 1.6), (18, 19.6, 2)], M_BRASS)
    p.ring('x', (20.6, -.5), 2.6, .8, -2.6, -1.9, M_BRASS, only=(4, 5, 3, 2, 6)); p.ring('x', (20.6, -.5), 2.6, .8, 1.9, 2.6, M_BRASS, only=(4, 5, 3, 2, 6))
    with p.at(0, 21.4, -.5, 'x', -22.5):
        p.rod('z', (0, 0), -6, 7, 2.1, W_MAHOG, 3, grain='z'); p.rod('z', (0, 0), 6, 13, 2.5, M_BRASS, 3); p.rod('z', (0, 0), 12.4, 14, 3, M_BRASS, 3)
        p.rod('z', (0, 0), -7, -5.5, 2.4, M_BRASS, 3); p.rod('z', (0, 0), -1, 0, 2.35, M_BRASS, 3); p.rod('z', (0, 0), -10, -7, 1.6, M_BRASS, 3)
        p.rod('z', (0, 0), -11.4, -10, 1.1, M_BRASS, 3); p.rod('z', (0, 0), -12.2, -11.4, 1.7, M_BRASS, 3)
        p.box((-1.9, -1.9, 14), (1.9, 1.9, 14.1), glass('27405e 5c8fb8 bfe4f2 ffffff', 190, 255, 220))
        p.rod('z', (0, 3.1), -4, 3, .55, M_BRASS, 4); p.box((-.3, 2, -3), (.3, 3, -2.4), M_BRASS); p.box((-.3, 2, 1.6), (.3, 3, 2.2), M_BRASS)
        p.box((2, -.5, -4.6), (3.2, .5, -3.6), M_BRASS); p.box((3.2, -1, -5.1), (3.8, 1, -3.1), M_BRASS)
    p.box((-1.2, 14.6, 1.6), (1.2, 16.4, 2.2), M_BRASS)


@prop('magnifying_glass', 0.8)
def magnifying_glass(p):
    """The giant burning lens, wide as a drum, swivelling in a wooden fork. 24 wide, 10 deep, 24 high."""
    p.lathe(0, 0, [(0, 1, 5), (1, 2, 4.4), (2, 2.8, 3)], W_MAHOG); p.lathe(0, 0, [(2.8, 4, 1.2), (4, 5, 1.8), (5, 6, 1.1)], W_MAHOG)
    p.box((-9, 6, -1), (9, 7.6, 1), W_MAHOG); p.ring('y', (0, 0), 1.9, .6, 5.6, 6.1, M_BRASS)
    for s in (1, -1):
        p.box((s * 9, 6, -1), (s * 10.6, 14.6, 1), W_MAHOG); p.box((s * 8.8, 13.4, -1.2), (s * 10.8, 15.8, 1.2), M_BRASS)
        p.rod('x', (15, 0), *sorted((s * 8.4, s * 11.6)), .7, M_BRASS, 4); p.rod('x', (15, 0), *sorted((s * 11.4, s * 12.2)), 1.2, M_BRASS)
        p.cube(s * 9.8, 15.8, 0, 1, .8, 1, W_MAHOG)
    with p.at(0, 15, 0):
        p.ring('z', (0, 0), 8.6, 1.3, -1, 1, M_BRASS, 16); p.ring('z', (0, 0), 8.9, .5, -.4, .4, M_BRASS, 16)
        g = glass('8fd0dc c4ecf0 f0ffff ffffff', 64, 200, 130)
        def lens(d, w, h):
            y, x = np.mgrid[0:h, 0:w]; r = np.hypot(x - w / 2 + .5, y - h / 2 + .5) / w * 2; q = (x + y) % 40
            for j in range(h):
                for i in range(w):
                    if r[j, i] > 1.02: continue
                    v = (150, 210, 226, 70)
                    if r[j, i] > .9: v = (210, 244, 250, 150)
                    elif .62 < r[j, i] < .72 and i < w / 2 and j < h / 2: v = (255, 255, 255, 215)
                    elif .66 < r[j, i] < .72 and i > w * .6 and j > h * .55: v = (235, 252, 255, 160)
                    elif r[j, i] < .5: v = (190, 236, 244, 48)
                    d.point((i, j), v)
        for z in (.45, -.45): p.plane('z', z, (-7.5, -7.5), (7.5, 7.5), lens)


FIRE = flat('8a1c0a d8400f f58a1c ffd24a fff3b0', base=.55, mottle=.6, scale=1.1, bev=0, ao=0)
M_BLUECHINA = china(CHINA, BLUE, lambda c: ((c.j % 4 == 1) & (c.i % 3 != 0)) * .8 + ((c.i + c.j) % 7 == 0) * .5)


def liquid(ramp, alpha=225):
    """Coloured liquid: soft, lighter on top."""
    return Mat(ramp, lambda c: .5 + .3 * c.N[..., 1], bev=0, ao=0, form=.5, alpha=alpha, solid=False)


CORK = flat('5a3a1c 8a6234 b98c52 d9b47c', mottle=.4, scale=.8)


@prop('alembic', 0.9)
def alembic(p):
    """Copper still on an iron tripod over embers, its beak running down into a glass flask on a stool. 24 wide, 14 deep, 20 high."""
    with p.at(-5.5):
        for x, z in ((-4.4, -3.6), (4.4, -3.6), (0, 4.8)): p.box((x - .5, 0, z - .5), (x + .5, 6.4, z + .5), M_IRON)
        p.rod('y', (0, 0), 6, 6.9, 5.7, M_IRON)
        for x, z, w, a in ((-2, 1, 5, 22.5), (1.4, -1, 6, -45), (.4, 1.4, 6, 0)): p.cube(x, .2 + (a != 0) * .9, z, w, 1.1, 1.2, W_EBONY, rot=('y', a))
        p.cube(0, 0, 0, 7, .5, 7, flat('2a2426 4a4244 746a68 a59a92', mottle=.5, scale=.8)); p.cube(-.6, .5, .4, 3.4, .9, 2.6, FIRE, light=14);
        flame(p, -1.2, 1.6, .6, 1.8); flame(p, 1, 1.5, -.4, 1.3)
        p.lathe(0, 0, [(6.9, 8.2, 4.7), (8.2, 12.2, 5.6), (12.2, 14.2, 4.4)], M_COPPER); p.rod('y', (0, 0), 9.8, 10.6, 5.9, M_BRASS)
        p.rod('y', (0, 0), 14.2, 15, 3, M_BRASS); p.lathe(0, 0, [(15, 17.8, 3.6), (17.8, 19.4, 2.6)], M_COPPER); p.cube(0, 19.4, 0, 1.8, 1, 1.8, M_BRASS)
        with p.at(2.6, 17.2, 0, 'z', 22.5): p.rod('x', (0, 0), 0, 4.4, 1.3, M_COPPER, 2)
        with p.at(6.2, 18.7, 0, 'z', -22.5): p.rod('x', (0, 0), -.4, 4, 1.15, M_COPPER, 2); p.rod('x', (0, 0), 3, 3.7, 1.25, M_BRASS, 4)
        with p.at(9.6, 17.2, 0, 'z', -45): p.rod('x', (0, 0), -.2, 6, 1, M_COPPER, 2); p.rod('x', (0, 0), 5.2, 6, 1.25, M_BRASS, 2)
        p.rod('y', (13.9, 0), 9.8, 13.2, .8, M_COPPER)
        for s in (1, -1): p.box((-1.5, 10.9, s * 5.8), (1.5, 11.6, s * 6.8), M_BRASS)
    with p.at(8.4):
        p.cube(0, 3.2, 0, 8.4, 1, 8.4, W_OAK)
        for x in (-3.2, 3.2): p.cube(x, 0, 0, 1.1, 3.2, 7.2, W_OAK)
        p.lathe(0, 0, [(4.25, 6.8, 2.7)], liquid('1c5a4a 2c9470 5cd09a b8ffd0'), light=5)
        p.lathe(0, 0, [(4.2, 7.8, 3.3), (7.8, 9, 2.2)], glass(GLASSW)); p.rod('y', (0, 0), 9, 10.8, 1.3, glass(GLASSW), 8)
        p.ring('y', (0, 0), 1.7, .5, 10.4, 11, glass(GLASSW, 150, 230, 170), 4)


@prop('retort_stand', 0.6)
def retort_stand(p):
    """Iron stand holding a glass retort over a spirit lamp, a beaker under its beak. 23 wide, 10 deep, 23 high."""
    p.box((-9, 0, -4.6), (2, 1, 4.6), M_IRON); p.box((-9.4, 0, -5), (-7.6, .7, 5), M_IRON); p.box((.6, 0, -5), (2.4, .7, 5), M_IRON)
    p.rod('y', (-7, -3), 1, 22, .5, M_STEEL, 4); p.cube(-7, 22, -3, 1.4, .8, 1.4, M_BRASS)
    for y in (9.6, 17.4): p.cube(-7, y, -3, 2, 1.6, 2, M_BRASS); p.rod('z', (-7, y + .8), -2, .6, .35, M_BRASS, 4)
    p.box((-7.4, 10, -2.6), (-3.4, 10.7, -1.9), M_IRON, rot=('y', -45, (-7, 10, -2.6))); p.ring('y', (-2.4, 0), 3.6, .6, 10, 10.7, M_IRON)
    p.box((-7.3, 17.8, -2.7), (-2.2, 18.5, -2), M_IRON, rot=('y', -45, (-7, 18, -2.7)));
    liq = liquid('6a2408 b8541a f08c34 ffd07a')
    p.lathe(-2.4, 0, [(10.6, 13.6, 3.4)], liq, light=4)
    p.lathe(-2.4, 0, [(10.6, 14.8, 4), (14.8, 16.2, 3), (16.2, 17.4, 2)], glass(GLASSW)); p.rod('y', (-2.4, 0), 17.4, 18.6, 1.7, M_BRASS)
    p.rod('y', (-2.4, 0), 18.2, 19.8, 1.1, CORK)
    with p.at(.2, 15.4, 0): p.rod('x', (0, 0), -.4, 2.2, 1.5, glass(GLASSW), 2)
    with p.at(2.2, 15.3, 0, 'z', -22.5): p.rod('x', (0, 0), -.2, 4.4, 1.2, glass(GLASSW), 2)
    with p.at(6, 13.7, 0, 'z', -45): p.rod('x', (0, 0), 0, 5.6, .9, glass(GLASSW), 4)
    with p.at(-2.4, 1, 0):
        p.lathe(0, 0, [(0, 2.6, 2.6), (2.6, 3.4, 1.6)], glass('7a96d8 a8c4f0 d8e8ff ffffff', 90, 230, 150)); p.lathe(0, 0, [(.3, 1.9, 2)], liquid('3a2a8a 5a4ac8 8a80f0'))
        p.rod('y', (0, 0), 3.4, 4.4, .9, M_BRASS); flame(p, 0, 4.4, 0, 1.6)
        p.cube(0, 4.6, 0, 2.2, 1.6, 2.2, flat('3c5cff 6a98ff a8d0ff', bev=0, ao=0, alpha=110), light=12)
    p.ring('y', (10.2, 0), 2.7, .4, .5, 6.4, glass(GLASSW)); p.ring('y', (10.2, 0), 3, .5, 6.4, 6.9, glass(GLASSW, 160, 235, 180))
    p.rod('y', (10.2, 0), .5, 2.8, 2.25, liq, light=3); p.cube(10.1, 8, 0, .5, .8, .5, liq, light=6)


def _rete(d, w, h):
    """Openwork star map of the astrolabe, bright with a cast shadow."""
    def draw(g, k):
        for o, b, m in ((k, hx('4a2c0c'), hx('4a2c0c')), (0, hx('fff3a0'), hx('f0c95c'))):
            C = w * k / 2 + o; q = w * k / 2; el = lambda x, y, r, c, t: g.ellipse((x - r, y - r, x + r, y + r), outline=c, width=int(t * k))
            el(C, C, q - o - k * .2, m, 2); el(C, C + q * .24, q * .52, b, 1.7); g.line((C, C + q * .76, C, C + q), fill=m, width=int(k * 2)); g.line((C - q * .9, C, C + q * .9, C), fill=m, width=int(k * 1.5))
            for a, r, e in ((-158, .72, .52), (-122, .78, .5), (-90, .62, .3), (-58, .8, .5), (-20, .74, .5), (28, .78, .56), (152, .78, .56), (62, .3, .1), (118, .3, .1)):
                x, y = C + math.cos(math.radians(a)) * r * q, C + math.sin(math.radians(a)) * r * q; u, v = C + math.cos(math.radians(a + 14)) * e * q, C + math.sin(math.radians(a + 14)) * e * q
                g.line((u, v, x, y), fill=m, width=int(k * 1.5)); g.polygon((x - k * 1.7, y, x, y - k * 2.2, x + k * 1.7, y, x, y + k * 1.7), fill=b)
    blend(d, soft(w, h, draw, 6, 1))


def _plate(d, w, h):
    """Engraved plate under the star map."""
    c = w / 2 - .5
    for x in range(w):
        for y in range(h):
            r = math.hypot(x - c, y - c)
            if r <= w / 2: d.point((x, y), hx('b07c2c' if (x + y) % 23 not in (3, 4, 5, 8) else 'cb9840'))
    def draw(g, k):
        C = w * k / 2; m = hx('7a4e1a')
        for q, r in ((.02, .24), (.14, .42), (.28, .6), (.44, .78)): g.arc((C - r * C, C + q * C - r * C, C + r * C, C + q * C + r * C), 150, 390, fill=m, width=int(k * 1.2))
        for a in range(0, 360, 10): g.line((C + math.cos(math.radians(a)) * C * .86, C + math.sin(math.radians(a)) * C * .86, C + math.cos(math.radians(a)) * C, C + math.sin(math.radians(a)) * C), fill=m, width=int(k * 1.2))
    blend(d, soft(w, h, draw, 6, 1))


@prop('astrolabe', 0.5)
def astrolabe(p):
    """Brass astrolabe with an open star map and pointer, hanging in a small walnut stand. 22 wide, 8 deep, 24 high."""
    p.box((-9, 0, -4), (9, 1.2, 4), W_WALNUT); p.box((-8, 1.2, -3), (8, 2, 3), W_WALNUT)
    for s in (1, -1):
        p.box((s * 9.2, 1.4, -.8), (s * 10.6, 22, .8), W_WALNUT); p.box((s * 7.4, 2, -.7), (s * 9.4, 3.4, .7), W_WALNUT); p.ball(s * 9.9, 23, 0, 1.1, M_BRASS, 3)
    p.box((-10.6, 21, -.7), (10.6, 22.4, .7), W_WALNUT); p.cube(0, 22.4, 0, 3, 1.4, 1.2, W_WALNUT)
    with p.at(0, 10.4, 0):
        p.ring('z', (0, 0), 8.2, .9, -.9, .9, M_BRASS, 16)
        p.plane('z', .1, (-7.8, -7.8), (7.8, 7.8), _plate, d=3); p.plane('z', .8, (-7.6, -7.6), (7.6, 7.6), _rete, d=3)
        p.plane('z', -.5, (-7.6, -7.6), (7.6, 7.6), _rete, d=3)
        p.box((-7.4, -.4, .95), (7.4, .4, 1.35), M_SILVER, rot=('z', 45)); p.rod('z', (0, 0), .9, 1.9, .8, M_SILVER)
        p.box((-.5, -6.8, -1.3), (.5, 6.8, -.9), M_BRASS, rot=('z', -45))
        p.box((-1.9, 8, -.7), (1.9, 9.2, .7), M_BRASS); p.box((-1, 9.2, -.6), (1, 10, .6), M_BRASS); p.ring('z', (0, 10.6), 1.3, .5, -.25, .25, M_BRASS)


@prop('sextant', 0.4)
def sextant(p):
    """Navigator's sextant: ivory scale, index arm, mirrors, coloured shades and small telescope, propped on a mahogany foot. 28 wide, 8 deep, 22 high."""
    p.box((-7, 0, -3.4), (7, 1.4, 3.4), W_MAHOG); p.box((-6, 1.4, -1.6), (6, 2.4, 1.6), W_MAHOG)
    with p.at(0, 19, 0):
        for i in (10, 11, 12, 13, 14): p.ring('z', (0, 0), 16.4, 2.2, -.7, .7, M_BRASS, 16, only=(i,));
        for i in (10, 11, 12, 13, 14):
            p.ring('z', (0, 0), 16, .9, .7, .95, Mat(CREAM, lambda c: np.where((c.i if c.w > c.h else c.j) % 3 == 0, .1, .8), bev=0), 16, only=(i,))
        for s in (1, -1): p.box((-.7, -14.8, -.6), (.7, .4, .6), M_BRASS, rot=('z', s * 45, (0, 0, 0)))
        p.box((-7.6, -8.4, -.5), (7.6, -7.4, .5), M_BRASS); p.rod('z', (0, 0), -1.1, 1.3, 1.7, M_BRASS); p.rod('z', (0, 0), 1.2, 2, .8, M_GOLD)
        p.box((-.8, -16.4, 1), (.8, 0, 1.5), M_BRASS, rot=('z', 22.5, (0, 0, 0))); p.box((-1.3, -16.9, .9), (1.3, -13.6, 1.8), M_BRASS, rot=('z', 22.5, (0, 0, 0)))
        p.box((-.7, -15.6, 1.8), (.7, -14.4, 2), M_SILVER, rot=('z', 22.5, (0, 0, 0)))
        p.box((-1.6, -.2, 1.5), (1.6, 2.9, 2), M_BRASS, rot=('z', 22.5, (0, 0, 0)))
        p.box((-1.2, .2, 2), (1.2, 2.6, 2.15), glass('6a90b0 b8d8ea ffffff', 230, 255, 235), rot=('z', 22.5, (0, 0, 0)))
        p.box((-6.8, -7, .6), (-6, -3.6, 3.6), M_BRASS); p.box((-6, -6.6, .9), (-5.7, -4, 3.3), glass('6a90b0 b8d8ea ffffff', 220, 255, 235))
        for k, col in enumerate(('7a1020 d02c3a ff8a80', '1c5a34 38a05c a8f0b0', '14306a 2c62c0 9cc8ff')):
            p.box((-4.6 + k * 1.1, -5.6 + k * .9, .6), (-4.2 + k * 1.1, -3 + k * .9, 3.2), Mat(col, lambda c: .5 + .3 * ((c.i + c.j) % 5 == 0), alpha=190, bev=1, ao=0, solid=False))
        p.rod('x', (-5.3, 2.6), 3.4, 9.6, 1.25, M_BRASS, 8); p.rod('x', (-5.3, 2.6), 8.6, 9.8, 1.7, M_BRASS, 8); p.rod('x', (-5.3, 2.6), 1.6, 3.6, .9, M_BRASS)
        p.box((4.6, -7.6, .5), (5.8, -6, 2.6), M_BRASS)
        p.box((-3.8, -12, -2.6), (3.8, -10.8, -1.4), W_EBONY); p.box((-3.6, -12, -1.6), (-2.8, -10.8, -.5), M_BRASS); p.box((2.8, -12, -1.6), (3.6, -10.8, -.5), M_BRASS)


def _card(d, w, h):
    """Compass card with a star of eight points."""
    c = w / 2 - .5
    for x in range(w):
        for y in range(h):
            dx, dy = x - c, y - c; r = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx)) % 90
            if r > w / 2 - .4: continue
            v = 'f3e6c4' if r < w / 2 - 3 else 'e2cd9c'
            if r > w / 2 - 3 and int((math.degrees(math.atan2(dy, dx)) % 360 + 4) / 15) % 2 == 0: v = '6a4a28'
            q = r * (abs(math.sin(math.radians(a if a < 45 else 90 - a))) * 2.6 + .42 * math.cos(math.radians(a if a < 45 else 90 - a)) )
            if q < w * .17 and r < w / 2 - 3: v = '1d3a8c' if (a < 45) else '8cb4ea'
            q2 = math.hypot(dx, dy); b = abs(((math.degrees(math.atan2(dy, dx)) % 90) - 45))
            if v == 'f3e6c4' and q2 * (math.sin(math.radians(b)) * 3 + .5) < w * .13: v = 'b03c3c'
            d.point((x, y), hx(v))
    d.rectangle((c - .5, 0, c + .5, 1), hx('b02430'))


@prop('compass_box', 0.4)
def compass_box(p):
    """Ship's compass in an open mahogany box, card floating in brass rings under the lid's mirror. 16 wide, 22 deep, 17 high."""
    p.box((-8, 0, -8), (8, 1, 8), W_MAHOG)
    for s in (1, -1):
        p.box((s * 7, 1, -8), (s * 8, 6.4, 8), W_MAHOG); p.box((-7, 1, s * 7), (7, 6.4, s * 8), W_MAHOG); p.box((s * 6.4, 5.2, s * 8), (s * 8.05, 6.45, s * 8.05), M_BRASS)
    for x in (-8, 8):
        for z in (-8, 8): p.cube(x * .92, 0, z * .92, 1.7, 1.6, 1.7, M_BRASS)
    p.box((-7, 1, -7), (7, 1.6, 7), cloth(NAVY, 'x', 4))
    p.rod('y', (0, 0), 1.6, 5, 5, M_BRASS); p.ring('y', (0, 0), 6, .6, 4, 4.8, M_BRASS, 16); p.ring('y', (0, 0), 5.2, .7, 4.8, 5.9, M_BRASS, 16)
    for s in (1, -1): p.box((s * 5.9, 4, -.4), (s * 7, 4.7, .4), M_BRASS); p.box((-.4, 4, s * 5), (.4, 4.7, s * 6), M_BRASS)
    p.plane('y', 5.15, (-4.75, -4.75), (4.75, 4.75), _card, back=False, d=3.2)
    for s, col in ((1, 'e8eef4 ffffff'), (-1, '8a1420 d03040 f07060')): p.box((-.35, 5.5, 0), (.35, 5.8, s * 3.8), flat(col), rot=('y', 22.5, (0, 5.6, 0)))
    p.cube(0, 5.3, 0, 1, .8, 1, M_GOLD)
    p.box((-2, 2.4, 8), (2, 4.4, 8.4), M_BRASS); p.box((-.4, 2.8, 8.4), (.4, 3.8, 8.6), flat('0b0c10 15171c'))
    with p.at(0, 6.4, -8, 'x', -22.5):
        p.box((-8, 0, -1), (8, 10.6, 0), W_MAHOG); p.box((-8, 0, 0), (-7, 10.6, 1), W_MAHOG); p.box((7, 0, 0), (8, 10.6, 1), W_MAHOG)
        p.box((-7, 9.6, 0), (7, 10.6, 1), W_MAHOG); p.box((-7, 0, 0), (7, .8, 1), W_MAHOG)
        def mir(d, w, h):
            d.rectangle((0, 0, w, h), hx('a8c0cc')); d.rectangle((0, 0, w - 1, h - 1), outline=hx('6b4416'))
            for k in range(-h, w, 9): d.line((k, h, k + h, 0), hx('d4e6ec')); d.line((k + 2, h, k + 2 + h, 0), hx('c0d6de'))
            d.rectangle((0, 0, w - 1, h - 1), outline=hx('d19d35')); d.rectangle((1, 1, w - 2, h - 2), outline=hx('6b4416'))
        p.box((-5.6, 1.8, 0), (5.6, 8.8, .3), M_BRASS, art={'south': mir})
    for x in (-5, 5): p.box((x - 1, 5.4, -8.5), (x + 1, 7, -7.9), M_BRASS)


@prop('water_pipe', 0.6)
def water_pipe(p):
    """Melquiades' water pipe: blue glass bowl, brass stem, glowing coals, hose coiled round the foot. 21 wide, 19 deep, 26 high."""
    p.lathe(0, 0, [(0, .8, 3.6), (.8, 1.6, 2.8)], M_BRASS)
    p.lathe(0, 0, [(1.6, 3, 3), (3, 6.4, 4.1), (6.4, 8.6, 3), (8.6, 11, 1.6)], china('0a1c52 16388c 2a62c8 5c9cec b0dcff ffffff', GOLD, lambda c: ((((c.i - c.w // 2 + c.j) % 6 == 0) | ((c.i - c.w // 2 - c.j) % 6 == 0)) & (c.h > 3) & (abs(c.n[1]) < .5)) * .5, base=.42))
    p.lathe(0, 0, [(11, 12.4, 2), (12.4, 13, 1), (13, 14.4, 1.8), (14.4, 17, .9), (17, 18, 1.5), (18, 20.4, .9), (20.4, 21.4, 3)], M_BRASS)
    p.lathe(0, 0, [(21.4, 22.6, 1.4), (22.6, 24.4, 2)], flat('4a1a12 74301e 9d4a2c c26a40 dd9264')); p.ring('y', (0, 0), 2.4, .6, 24, 25, M_BRASS)
    for x, z, h in ((-.6, -.3, 1.3), (.7, .4, 1)): p.cube(x, 24.4, z, 1.5, h, 1.4, FIRE, light=15)
    p.box((1.2, 13, -.5), (4.2, 14, .5), M_BRASS); p.box((3.6, 12.6, -.7), (4.8, 14.4, .7), M_BRASS)
    hose = Mat([R(VELVET), R(GOLD)], lambda c: (np.where((c.i if c.w > c.h else c.j) % 6 == 0, .55, .5 + .2 * ((c.i if c.w > c.h else c.j) % 2)), ((c.i if c.w > c.h else c.j) % 6 == 0).astype(int)))
    with p.at(4.8, 13.5, 0, 'z', -45): p.rod('x', (0, 0), -.4, 3.4, .65, hose, 2)
    p.rod('y', (7.4, 0), 2.4, 11.4, .7, hose, 8);
    with p.at(7.3, 2.6, 0, 'z', -45): p.rod('x', (0, 0), -.3, 2.6, .65, hose, 2)
    for i in range(0, 13): p.ring('y', (0, 0), 9.6, 1.3, .05, 1.3, hose, 16, only=(i,), grain=None)
    with p.at(1.6, .7, -8.9):
        p.box((0, -.6, -.6), (4.4, .6, .6), hose, rot=('z', 22.5, (0, 0, 0))); p.box((4, .8, -.8), (6, 2.6, .8), M_BRASS)
        p.box((5.4, 1.4, -.5), (8.6, 2.2, .5), flat(CREAM)); p.box((8.4, 1.1, -.7), (9.4, 2.5, .7), W_EBONY)


VPAPER = paper(VELLUM)


def _script(d, w, h, seed=1, ink='6a4428', gap=4, m=4):
    """Rows of close, unreadable writing with ragged ends."""
    r = np.random.default_rng(seed)
    for y in range(m, h - m, gap):
        x = m; end = w - m - int(r.integers(0, w // 5))
        while x < end:
            n = min(int(r.integers(1, 6)), end - x); d.line((x, y, x + n - 1, y), fill=hx(ink))
            if n > 1 and r.random() < .6: d.point((x + int(r.integers(0, n)), y + (1 if r.random() < .7 else -1)), hx(ink))
            x += n + 1 + int(r.random() < .3)


@prop('parchments', 0.5)
def parchments(p):
    """Melquiades' parchments: two curling sheets of close script, one rolled up with a ribbon, a quill in its ink pot. 27 wide, 22 deep, 9 high; lies flat."""
    with p.at(-3.5, 0, 1, 'y', 22.5):
        p.box((-7, 0, -8), (7, .35, 8), VPAPER, art={'up': lambda d, w, h: _script(d, w, h, 3)}, d=3); p.rod('x', (.9, -8), -7, 7, .9, VPAPER)
        p.rod('x', (.8, 8), -7, 7, .8, VPAPER)
    p.box((-6, .5, -6.4), (6, .8, 7), VPAPER, art={'up': lambda d, w, h: _script(d, w, h, 5)}, d=3); p.rod('x', (1.3, -6.8), -6, 6, .95, VPAPER)
    p.box((-6, .5, 6.6), (6, 1.4, 7.1), VPAPER); p.box((-6, 1.1, 6), (6, 1.4, 6.8), VPAPER)
    with p.at(9.2, 0, -1, 'y', -22.5):
        p.rod('z', (0, 1.5), -7.4, 7.4, 1.5, VPAPER); p.rod('z', (0, 1.5), -7.8, 7.8, .8, paper('5a3a1c 8a6234 b98c52 d9b47c'))
        p.rod('z', (0, 1.5), -.8, .8, 1.75, cloth(VELVET, 'x', 2)); p.box((-1.4, 3.1, -.9), (0, 3.7, .9), flat(VELVET)); p.box((.2, 3.1, -.7), (1.4, 3.7, .7), flat(VELVET))
        p.box((1.3, 1.6, .2), (2.2, 2.4, 2.8), flat(VELVET))
        p.rod('z', (-2.9, 1.2), -6.2, 5.4, 1.2, VPAPER)
    with p.at(8.4, 0, 8):
        p.lathe(0, 0, [(0, 1.8, 1.7), (1.8, 2.4, 1.1), (2.4, 2.9, 1.4)], flat('0a1430 142250 24408c 5a80d0', gloss=.8))
        p.box((-.35, 2, -.35), (.35, 6, .35), flat(CREAM), rot=('z', -22.5, (0, 2, 0)))
        p.box((-.2, 5, -1), (.9, 9, .9), Mat(LINEN, lambda c: .8 - .35 * ((c.i + c.j) % 3 == 0)), rot=('z', -22.5, (0, 2, 0)))


def book(p, x, y, z, w, h, t, ramp, a=0, gilt='f0c95c', open_=False):
    """A closed book lying flat: w wide (spine to the south), t deep, h thick, turned by a."""
    L = leather(ramp)
    def spine(d, W, H):
        for q in (.14, .82): d.line((W * q, 0, W * q, H), hx(gilt)); d.line((W * q + 1, 0, W * q + 1, H), hx('8a5c1e'))
        d.rectangle((int(W * .32), 1, int(W * .68), H - 2), hx('5a1420' if gilt == 'f0c95c' else '1a2450'), hx(gilt))
        [d.point((i, H // 2), hx('fdeb9e')) for i in range(int(W * .32) + 2, int(W * .68) - 1) if i % 4 != 3]
    def cover(d, W, H):
        d.rectangle((2, 2, W - 3, H - 3), outline=hx(gilt)); d.rectangle((W // 2 - 1, H // 2 - 1, W // 2 + 1, H // 2 + 1), hx(gilt))
        d.point((W // 2, H // 2), hx('8a5c1e'))
        for q in ((3, 3), (W - 4, 3), (3, H - 4), (W - 4, H - 4)): d.point(q, hx(gilt))
    with p.at(x, y, z, 'y', a):
        p.box((-w / 2, 0, -t / 2), (w / 2, .5, t / 2), L); p.box((-w / 2, h - .5, -t / 2), (w / 2, h, t / 2), L, art={'up': cover})
        p.box((-w / 2, 0, t / 2 - .05), (w / 2, h, t / 2 + .55), L, art={'south': spine}); p.box((-w / 2 + .5, .5, -t / 2 + .5), (w / 2 - .5, h - .5, t / 2), pages())


@prop('book_stack', 0.45)
def book_stack(p):
    """Six old leather books in a leaning pile, an open one on top with spectacles. 18 wide, 16 deep, 15 high."""
    book(p, 0, 0, 0, 17, 3.2, 12.5, LEATH); book(p, -.6, 3.2, .4, 15, 2.4, 11, LGREEN, 0); book(p, .6, 5.6, -.4, 14.5, 2.8, 10.5, LRED, 22.5)
    book(p, -.6, 8.4, .2, 13, 2, 10, NAVY); book(p, .5, 10.4, .2, 13, 2.4, 9.5, LEATH, -22.5, 'd4dae0')
    with p.at(0, 12.8, .3):
        L = leather(LBLACK); p.box((-7.4, 0, -4.6), (7.4, .4, 4.6), L)
        for s in (1, -1):
            sh = lambda d, w, h, s=s: _script(d, w, h, 9 + s, '7a5a40', 3, 2)
            p.box((s * .1, .4, -4.2), (s * 6.8, 1.3, 4.2), pages()); p.box((s * .5, 1.3, -4.2), (s * 6.2, 1.8, 4.2), paper(PAPER), art={'up': sh})
            p.ring('y', (s * 2 + .8, 1), 1.5, .4, 1.8, 2.2, M_GOLD)
        p.box((-.3, 1.4, -4.3), (.3, 1.9, 4.6), flat(VELVET)); p.box((-.4, .2, 4.4), (.4, 1.9, 4.8), flat(VELVET)); p.box((-.2, 1.85, .8), (1.8, 2.25, 1.2), M_GOLD)


@prop('daguerreotype_camera', 0.9)
def daguerreotype_camera(p):
    """Melquiades' daguerreotype camera on its tripod: sliding wooden box, leather bellows, brass lens to the south, focusing cloth behind. 20 wide, 22 deep, 31 high."""
    for s in (1, -1):
        p.box((s * 2 - .8, -1.4, -.8 + 2), (s * 2 + .8, 17.4, .8 + 2), W_OAK, rot=('z', s * 22.5, (s * 2, 17.4, 2)))
        p.box((s * 2 - 1.05, 6, .95), (s * 2 + 1.05, 7.2, 3.05), M_OLDBRASS, rot=('z', s * 22.5, (s * 2, 17.4, 2)))
    p.box((-.8, -1.4, -3.4), (.8, 17.4, -1.8), W_OAK, rot=('x', 22.5, (0, 17.4, -2.6)))
    p.box((-1.05, 6, -3.65), (1.05, 7.2, -1.55), M_OLDBRASS, rot=('x', 22.5, (0, 17.4, -2.6)))
    p.box((-4, 16.6, -4), (4, 17.8, 4), W_OAK); p.rod('y', (0, 0), 15.4, 16.6, 1.6, M_BRASS); p.box((-4.6, 17.8, -8), (4.6, 18.8, 8.4), W_MAHOG)
    p.box((-4.7, 17.9, 7), (4.7, 18.9, 8.5), M_BRASS)
    p.box((-5.4, 18.8, -7.6), (5.4, 29.6, -2), W_MAHOG); p.box((-5.7, 18.8, -3), (5.7, 29.9, -1.8), W_WALNUT)
    bel = leather('1a0a10 34121c 5a1c28 86303a b05a58', wear=.6)
    for i in range(6): e = .55 if i % 2 else 0; q = 4.6 - i * .22; p.box((-q - e, 24.2 - q - e, -1.8 + i), (q + e, 24.2 + q + e, -.8 + i), bel)
    p.box((-5, 18.8, 4.2), (5, 29.2, 5.6), W_MAHOG); p.box((-3.4, 20.8, 5.6), (3.4, 27.6, 6), M_BRASS)
    p.rod('z', (0, 24.2), 6, 8, 2.9, M_BRASS); p.rod('z', (0, 24.2), 8, 10.4, 2.4, M_BRASS); p.ring('z', (0, 24.2), 3, .7, 10.2, 11.4, M_BRASS)
    def eye(d, w, h):
        for x in range(w):
            for y in range(h):
                r = math.hypot(x - w / 2 + .5, y - h / 2 + .5) / w * 2
                if r < 1.05: d.point((x, y), hx('0c1020' if r > .75 else '1c2c50' if r > .4 or x + y > w else '4a78b8'))
        d.point((w * .35, h * .3), hx('ffffff')); d.point((w * .35 + 1, h * .3), hx('c8e4ff'))
    p.plane('z', 10.45, (-2.3, 21.9), (2.3, 26.5), eye, back=False, d=3)
    p.box((2.6, 23.6, 8.6), (3.8, 24.8, 9.6), M_BRASS); p.box((-1.2, 29.6, -5.5), (1.2, 30.4, -4.5), M_BRASS)
    for s in (1, -1): p.box((s * 5.4, 23, -5.6), (s * 5.9, 24.4, -4.2), M_BRASS)
    v = cloth('0a0810 17121f 2a2236 453a54 6a5f7c', 'y', 2.6, base=.42)
    p.box((-6, 29.4, -10), (6, 30.4, -3.6), cloth('0a0810 17121f 2a2236 453a54 6a5f7c', 'z', 2.6, base=.5)); p.box((-6, 19, -10.6), (6, 30, -9.6), v)
    p.box((-6.4, 20.6, -10), (-5.4, 30, -4), v); p.box((5.4, 17.8, -10), (6.4, 30, -4.4), v); p.box((-3.6, 14.4, -10.9), (4.6, 19.4, -10), v)


# ------------------------------------------------------------------ music and clockwork
def soft(w, h, draw, k=4, steps=4):
    """Draws on a k times larger canvas and brings it down to w x h with few alpha steps: smooth curves, still pixel art."""
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), k)
    a = np.asarray(im, float).reshape(h, k, w, k, 4); al = a[..., 3:].sum((1, 3)); rgb = (a[..., :3] * a[..., 3:]).sum((1, 3)) / np.maximum(al, 1)
    al = np.round(al / (255 * k * k) * steps) / steps * 255
    return Image.fromarray(np.concatenate([rgb, al], -1).astype(np.uint8), 'RGBA')


def blend(d, im, x=0, y=0):
    """Lays a small picture over the canvas of d."""
    d._image.alpha_composite(im, (x, y))


ROMAN = ('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')


def dial(face, ink, hour, minute, numerals=False, rim=None, hands=True):
    """Art for a clock dial filling the face: ticks or Roman numerals, blued hands."""
    fr = R(face, 5)
    def art(d, w, h):
        c = w / 2
        for x in range(w):
            for y in range(h):
                r = math.hypot(x + .5 - c, y + .5 - c)
                if r > c: continue
                k = (3.4 if .58 < r / c < .88 else 2.6) if numerals and w > 40 else 2.6 + 1.6 * (-(x + .5 - c) * .5 - (y + .5 - c) * .8) / c + (.5 if r > c * .62 else 0) - .7 * (r > c * .93)
                d.point((x, y), tuple(int(q) for q in fr[int(np.clip(round(k), 0, 4))]) + (255,))
        def draw(g, k):
            C = c * k; col = hx(ink); pol = lambda a, r: (C + math.sin(math.radians(a)) * r * C, C - math.cos(math.radians(a)) * r * C)
            for i in range(12):
                a = i * 30
                if numerals:
                    s = ROMAN[i]; wd = {'I': .044, 'V': .092, 'X': .092}; tot = sum(wd[q] for q in s) + .014 * (len(s) - 1); x = -tot / 2; r0, r1 = .6, .85
                    def seg(xa, ra, xb, rb, t):
                        p = [(xa - t, ra), (xa + t, ra), (xb + t, rb), (xb - t, rb)]; an = math.radians(a)
                        g.polygon([(C + (math.cos(an) * u + math.sin(an) * v) * C, C + (math.sin(an) * u - math.cos(an) * v) * C) for u, v in p], fill=col)
                    for q in s:
                        m = wd[q]
                        if q == 'I': seg(x + m / 2, r0, x + m / 2, r1, .018)
                        elif q == 'V': seg(x + m / 2, r0, x + .012, r1, .02); seg(x + m / 2, r0, x + m - .012, r1, .012)
                        else: seg(x + m - .012, r0, x + .012, r1, .02); seg(x + .012, r0, x + m - .012, r1, .012)
                        x += m + .014
                else: g.line([pol(a, .70 if i % 3 else .6), pol(a, .86)], fill=col, width=int(k * (1 if i % 3 else 1.5)))
            if numerals:
                for i in range(60): g.line([pol(i * 6, .9), pol(i * 6, .95)], fill=col, width=int(k * (1.6 if i % 5 == 0 else .8)))
                for rr in (.895, .955): g.ellipse([C - rr * C, C - rr * C, C + rr * C, C + rr * C], outline=col, width=max(1, int(k * .5)))
            if hands:
                t = max(k * 1.1, C * .05); g.line([pol(hour * 30 + minute / 2 + 180, .12), pol(hour * 30 + minute / 2, .48)], fill=col, width=int(t * 1.25))
                g.line([pol(minute * 6 + 180, .14), pol(minute * 6, .74)], fill=col, width=int(t))
                g.ellipse([C - C * .09, C - C * .09, C + C * .09, C + C * .09], fill=hx('d19d35'))
        blend(d, soft(w, h, draw))
    return art


def carved(ink='2a0f10', lit='d98f5a', kind='panel'):
    """Art for a wooden panel: sunk frame, or with a marquetry flower in the middle."""
    def art(d, w, h):
        d.rectangle((1, 1, w - 2, h - 2), outline=hx(ink, 170)); d.line((2, 2, w - 3, 2), fill=hx('14060a', 150)); d.line((2, h - 2, w - 2, h - 2), fill=hx(lit, 190))
        d.line((w - 2, 2, w - 2, h - 2), fill=hx(lit, 120))
        if kind == 'panel': return
        cx, cy = w // 2, h // 2; g, k, r = hx('e8b85c'), hx('8a5c1e'), hx('c9543a'); s = min(w, h) // 2 - 3
        for sx in (-1, 1):
            for t in range(1, s * 2 + (w > h) * 2): x, y = cx + sx * t, cy + round(math.sin(t * .75) * 1.6); d.point((x, y), g); (t % 3 == 0) and d.point((x, y - 1), k)
        for sy in (-1, 1):
            for t in range(1, s): d.point((cx + round(math.sin(t * .9) * 1.2), cy + sy * t), g)
        d.rectangle((cx - 1, cy - 1, cx + 1, cy + 1), fill=r); d.point((cx, cy), g)
        for q in ((-2, 0), (2, 0), (0, -2), (0, 2)): d.point((cx + q[0], cy + q[1]), g)
    return art


def _roll(d, w, h):
    """Perforated paper of a piano roll."""
    r = np.random.default_rng(6); d.rectangle((0, 0, w, h), hx('ead6a2')); d.line((0, 0, 0, h), fill=hx('b5935a')); d.line((w - 1, 0, w - 1, h), fill=hx('b5935a'))
    for x in range(2, w - 2):
        y = int(r.integers(0, 5))
        while y < h:
            n = int(r.integers(1, 5))
            if r.random() < .42: d.line((x, y, x, min(h, y + n - 1)), fill=hx('4a2c18'))
            y += n + int(r.integers(2, 6))


def _keys(d, w, h):
    """White keys, two texels each."""
    for x in range(w): d.line((x, 0, x, h), fill=hx('d8cba8' if x % 2 else 'fffaf0'))
    d.line((0, h - 1, w, h - 1), fill=hx('d4bf94'))


def _blacks(d, w, h):
    """Black keys in the pattern of an octave."""
    for x in range(1, w - 1):
        if x % 14 in (1, 3, 7, 9, 11): d.line((x, 0, x, h), fill=hx('120c10')); d.point((x, h - 1), hx('4d3a44')); d.point((x, 0), hx('2a2026'))


def _pianola(p, opened):
    """Case, keyboard and pedals; then either the closed front or the bare works."""
    W = W_MAHOG
    p.box((-12, 0, -5), (12, 1.4, 2.4), W); p.box((-11, 1.4, -4.6), (11, 9, 1.2), W)
    for s in (1, -1):
        p.box((s * 11, 1.4, -5), (s * 12, 20, 2), W); p.box((s * 10.6, 9, 2), (s * 12, 12.4, 6), W); p.rod('y', (s * 11.2, 5), 1, 9, .7, W)
        p.cube(s * 11.2, 0, 5, 1.8, 1, 1.8, W); p.cube(s * 11.2, 4.4, 5, 1.8, 1.2, 1.8, W); p.box((s * 10.6, 0, 2.4), (s * 11.8, .8, 4.2), W)
    p.box((-10.6, 9, 1.2), (10.6, 10.6, 6), W); p.box((-10.6, 10.6, 1.6), (10.6, 11.2, 5.6), flat(CREAM, bev=0), art={'up': _keys, 'south': _keys})
    p.box((-10.6, 11.2, 1.7), (10.6, 11.7, 4.1), None, art={'up': _blacks, 'south': _blacks}, faces='up south')
    p.box((-9.6, 2.4, 1.2), (-3.2, 8, 1.5), W, art={'south': carved()}); p.box((3.2, 2.4, 1.2), (9.6, 8, 1.5), W, art={'south': carved()})
    p.box((-2.8, 1.2, 1.2), (2.8, 7, 1.5), flat('120c10 221820 352731'))
    for s in (1, -1):
        p.box((s * .3, 1.2, 1.3), (s * 2.5, 1.9, 6), M_BRASS, rot=('x', 22.5, (0, 1.6, 1.4)))
        p.box((s * .5, 1.9, 2), (s * 2.3, 2.2, 5.6), flat(LBLACK), rot=('x', 22.5, (0, 1.6, 1.4)))
    p.box((-12.5, 20, -5.4), (12.5, 21.2, 2.4), W); p.box((-12.2, 19.4, -5), (12.2, 20, 2.1), W)
    if not opened:
        p.box((-11, 10.6, -4.6), (11, 19.4, 1), W); p.box((-11, 11.2, 1), (11, 12.8, 1.6), W)
        p.box((-4.6, 13.2, 1), (4.6, 19, 1.35), flat('160a0c 2a1416 43211f'))
        p.rod('x', (18, 1.4), -3.6, 3.6, .8, flat(PAPER)); p.rod('x', (14.2, 1.4), -3.6, 3.6, .8, flat(PAPER))
        p.box((-3.4, 14.2, 1.7), (3.4, 18, 1.9), None, art={'south': _roll}, faces='south')
        for y in (18, 14.2): p.rod('x', (y, 1.4), -4.3, 4.3, .4, M_BRASS)
        for s in (1, -1):
            p.box((s * 4.6, 13, 1), (s * 5.4, 19.2, 2), W); p.box((s * 5.6, 13.2, 1), (s * 10.6, 19, 1.4), W, art={'south': carved(kind='flower')})
            p.box((s * 7.6, 14, 1.4), (s * 8.4, 14.8, 3.4), M_BRASS); p.cube(s * 8, 14.8, 3, 2.2, .5, 2.2, M_BRASS); p.cube(s * 8, 15.3, 3, .9, 2.4, .9, flat(CREAM))
            flame(p, s * 8, 17.7, 3, .8)
        p.box((-5.4, 12.6, 1), (5.4, 13.2, 2.2), W)
        def lace(d, w, h):
            for x in range(w):
                for y in range(h):
                    e = min(y, h - 1 - y, x, w - 1 - x); v = e == 0 and (x + y) % 2 or e == 1 or e > 2 and (x + y) % 4 != 0 or e == 2 and (x + y) % 3
                    if v: d.point((x, y), hx('fbfaf6' if (x * 3 + y) % 5 else 'd4d5e0'))
        p.box((-7, 21.2, -3.6), (7, 21.4, 2.6), None, faces='up', art={'up': lace}); p.box((-7, 19.6, 2.42), (7, 21.35, 2.5), None, faces='south', art={'south': lace})
        p.lathe(-4.5, -.6, [(21.3, 22, 1.2), (22, 24, 1.8), (24, 24.8, 1)], M_BLUECHINA);
        for x, y, z, c in ((-5.3, 25.4, -.6, YELP), (-3.7, 25.8, 0, YELP), (-4.4, 26.6, -1.2, ROSE)):
            p.cube(x, y, z, 1.5, 1.2, 1.5, flat(c)); p.box((x * .5 - 2.25 - .15, 24, z - .15), (x * .5 - 2.25 + .15, 25.8, z + .15), flat(LEAF))
        with p.at(5, 21.4, -.6):
            p.cube(0, 0, 0, 2.8, .6, 2.8, W_WALNUT); p.cube(0, .6, 0, 2.2, 1.6, 2.2, W_WALNUT); p.cube(0, 2.2, 0, 1.6, 1.8, 1.6, W_WALNUT)
            p.cube(0, 4, 0, .9, .8, .9, W_WALNUT); p.box((-.15, .8, 1.15), (.15, 4.4, 1.35), M_SILVER, rot=('z', 22.5, (0, .8, 1.2)))
        return
    # opened: iron frame with strings, hammers, bellows and tubes; its pieces all over the floor
    p.box((-11, 10.6, -5), (11, 19.4, -3.8), W); p.box((-11, 10.6, -3.8), (11, 19.4, -3.3), metal(GOLD, shine=.5, base=.36))
    def strings(d, w, h):
        for x in range(w):
            if x % 2 == 0: d.line((x, 0, x + (3 if x > w * .3 else -3), h), fill=hx('f2f6f8' if x > w * .3 else 'e09a50'))
        d.line((w * .3, 0, w * .3 + 2, h), fill=hx('6b4416'), width=2); d.line((w * .68, 0, w * .68, h), fill=hx('6b4416'), width=2)
        for x in range(1, w, 2): d.point((x, 1), hx('1e2129'))
    p.box((-10.6, 11, -2.9), (10.6, 19.2, -2.8), None, faces='south', art={'south': strings})
    def ham(d, w, h):
        for x in range(1, w - 1, 2):
            if x in (13, 25, 31): continue
            d.line((x, 0, x, 1), fill=hx('f6e8c8')); d.point((x, 2), hx('b9252f')); d.line((x, 3, x, h), fill=hx('cfab62'))
    p.box((-10.4, 12.4, -1.2), (10.4, 16.4, -.6), None, faces='south up', art={'south': ham, 'up': lambda d, w, h: [d.line((x, 0, x, h), fill=hx('f6e8c8')) for x in range(1, w - 1, 2) if x not in (13, 25, 31)]})
    p.box((-11, 11.2, -2.4), (11, 12.4, .4), W_OAK); p.box((-11, 18, -2.4), (-8, 19, 0), M_BRASS); p.rod('x', (17.6, .6), -4, 4, .9, flat(PAPER))
    p.rod('x', (17.6, .6), -4.8, 4.8, .45, M_BRASS)
    p.box((-3.4, 9, .8), (3.4, 17.6, 1), None, faces='south north', art={'south': _roll, 'north': _roll})
    p.box((-3.4, 11.5, 1), (3.4, 11.8, 7.4), None, faces='up', art={'up': _roll})
    p.box((-3.4, 3.4, 7.2), (3.4, 11.8, 7.4), None, faces='south north', art={'south': _roll, 'north': _roll})
    for k, x in enumerate((4.6, 6, 7.4, 8.8)):
        p.box((x, 12.4, -.4), (x + .6, 17 - k * .9, .2), flat('8a3c2c b85c40 d98a64'))
        p.box((x, 16.4 - k * .9, -3), (x + .6, 17 - k * .9, .2), flat('8a3c2c b85c40 d98a64'))
    p.box((-9.4, 12.4, -.4), (-5.6, 14.6, 1.4), leather(LEATH)); p.box((-9.6, 14.6, -.6), (-5.4, 15.2, 1.6), W_PINE)
    p.box((-11.4, 0, 6.8), (-2.4, 7.8, 7.6), W, rot=('x', -22.5, (-7, 0, 7)), art={'south': carved(kind='flower')})        # front panel leaning
    for x, z, a, m in ((6.4, 9, 22.5, W_PINE), (3.6, 10.4, -45, W_PINE), (8.8, 8, -22.5, W_PINE), (-.6, 9.6, 45, W_PINE)):
        p.box((x - 2.6, 0, z - .35), (x + 1.4, .5, z + .35), m, rot=('y', a, (x, 0, z)))
        p.box((x + 1.4, 0, z - .35), (x + 2.6, .6, z + .35), flat(CREAM), rot=('y', a, (x, 0, z)))
    for x, z in ((5, 7.4), (1.6, 8.2), (9.6, 10.6), (7.6, 11), (2, 11.4)): p.cube(x, 0, z, .7, .5, .7, M_BRASS, rot=('y', 22.5))


@prop('pianola', 1.)
def pianola(p):
    """The upright player piano, doors open on its roll, candles lit, lace and flowers on top. 25 wide, 11 deep, 28 high; keyboard to the south, back flat."""
    _pianola(p, False)


@prop('pianola_open_guts', 1.)
def pianola_open_guts(p):
    """The pianola after Jose Arcadio Buendia has taken it apart: strings, hammers and tubes bare, roll spilling out, pieces on the floor. 25 wide, 18 deep, 22 high."""
    _pianola(p, True)


@prop('piano_roll', 0.35)
def piano_roll(p):
    """A perforated roll half unwound beside its box. 29 wide, 18 deep, 6 high."""
    with p.at(-3.6):
        p.rod('x', (3, -4), -8, 8, 2.8, paper(PAPER, base=.6)); p.rod('x', (3, -4), -8.8, 8.8, 1.2, W_EBONY)
        for s in (1, -1): p.rod('x', (3, -4), *sorted((s * 8, s * 8.5)), 3, W_EBONY)
        p.box((-7.6, .0, -4), (7.6, .3, 8.6), None, faces='up south', art={'up': _roll, 'south': lambda d, w, h: d.rectangle((0, 0, w, h), hx('d6b97e'))}, d=2)
        p.box((-7.6, .3, 7.4), (7.6, 1, 8.6), None, faces='up south north', art={'up': _roll, 'south': _roll, 'north': _roll}, d=2)
    with p.at(10.6, 0, 1, 'y', 22.5):
        p.box((-2.6, 0, -8), (2.6, 4.4, 8), leather(LGREEN))
        p.box((-2.9, 3.4, -8.3), (2.9, 5.2, 8.3), leather(LRED), art={'up': lambda d, w, h: (d.rectangle((2, 8, w - 3, h - 9), hx('f0e0b8')), d.rectangle((2, 8, w - 3, h - 9), outline=hx('d19d35')), [d.line((4, y, w - 5 - y % 3, y), fill=hx('6a4a34')) for y in range(11, h - 11, 3)])})


@prop('music_box', 0.4)
def music_box(p):
    """Pietro Crespi's music box, lid up: pinned brass cylinder, steel comb, painted lid. 20 wide, 16 deep, 16 high."""
    p.box((-9, 0, -5.6), (9, 1.2, 5.6), W_MAHOG)
    for s in (1, -1): p.box((s * 8, 1.2, -5.6), (s * 9, 6, 5.6), W_MAHOG)
    p.box((-8, 1.2, 4.6), (8, 6, 5.6), W_MAHOG, art={'south': carved(kind='flower')}); p.box((-8, 1.2, -5.6), (8, 6, -4.6), W_MAHOG)
    for x in (-8, 8): p.cube(x, 0, 5, 2.4, 1.4, 1.8, W_EBONY); p.cube(x, 0, -5, 2.4, 1.4, 1.8, W_EBONY)
    p.box((-8, 1.2, -4.6), (8, 2, 4.6), M_OLDBRASS)
    def pin(c): l = np.interp(c.N[..., 1], [-1, 0, .6, 1], [.15, .3, .66, .5]); k = h3(c.i, c.j, FACES.index(c.face), c.s) < .16; return np.where(k, 1., l), k.astype(int)
    p.rod('x', (4, -1.4), -6, 6, 2, Mat([R(BRASS), R('2a1608 5a3a14 fffbe0')], pin, bev=0, dith=0), 8); p.rod('x', (4, -1.4), -7.4, -6, 1, M_BRASS, 2)
    p.rod('x', (4, -1.4), 6, 6.8, 2.3, M_BRASS, 8); p.rod('x', (4, -1.4), 6.8, 7.6, 1, M_BRASS, 2)
    comb = Mat(STEEL, lambda c: np.where((c.i if c.w > c.h else c.j) % 2 == 0, .85, .4), bev=.4); p.box((-6, 3.8, .8), (6, 4.2, 3.6), comb)
    p.box((-6.4, 2, 3), (6.4, 4.4, 4.4), M_STEEL)
    for x in (-5, 0, 5): p.cube(x, 4.4, 3.7, .8, .4, .8, M_GOLD)
    with p.at(0, 6, -5.6, 'x', -22.5):
        p.box((-9, 0, -1), (9, 10.6, .4), W_MAHOG); p.box((-9, 0, .4), (-8, 10.6, 1.4), W_MAHOG); p.box((8, 0, .4), (9, 10.6, 1.4), W_MAHOG)
        p.box((-8, 9.6, .4), (8, 10.6, 1.4), W_MAHOG)
        def scene(d, w, h):                                              # a painted evening: moon, water, a couple dancing
            for y in range(h):
                d.line((0, y, w, y), fill=hx(('1c2c5c', '2a4480', '4a6cb0', '7f98cc', 'c9a6b8', 'f0c090')[min(5, y * 9 // h)] if y < h * .62 else ('24507a', '2e6a90', '24507a')[y % 3]))
            d.ellipse((w * .72, 1, w * .72 + 4, 5), fill=hx('fff6d0')); d.line((w * .74, h * .66, w * .78, h * .66), fill=hx('fff6d0'))
            d.rectangle((0, h - 3, w, h), hx('2f5c1c')); d.rectangle((0, h - 3, w, h - 3), hx('7db038'))
            x = int(w * .36); d.rectangle((x, h - 10, x + 1, h - 4), hx('14161f')); d.point((x, h - 11), hx('e8b98c')); d.point((x + 1, h - 11), hx('5a2c10'))
            d.rectangle((x + 2, h - 9, x + 3, h - 7), hx('e67c8e')); d.polygon((x + 2, h - 7, x + 1, h - 3, x + 6, h - 3), fill=hx('f8b5b4'))
            d.point((x + 2, h - 10), hx('f0c8a0')); d.point((x + 3, h - 10), hx('2a1008'))
            d.rectangle((w - 7, h - 12, w - 6, h - 3), hx('5a3a1c'))
            for q in ((-3, 0), (-2, -1), (-1, -1), (0, -1), (1, -1), (2, 0), (3, 1), (-4, 1), (-2, 1), (1, 1)): d.point((w - 6 + q[0], h - 12 + q[1]), hx('318040'))
            d.rectangle((0, 0, w - 1, h - 1), outline=hx('f0c95c'))
        p.box((-7.4, .6, .4), (7.4, 9.2, .6), W_MAHOG, art={'south': scene})
    p.box((9, 2.6, -.6), (10.4, 3.2, 0), M_STEEL); p.box((10.4, 1.4, -.7), (10.9, 4.4, .1), M_BRASS); p.box((-1, 3.6, 5.6), (1, 5, 5.9), M_BRASS)


SKIN = flat('8a4a34 b87050 dca07c f2c8a4 ffe4c8', mottle=.06)


@prop('toy_ballerina', 0.35)
def toy_ballerina(p):
    """Clockwork ballerina turning on one toe on a drum with a key. 14 wide, 14 deep, 29 high; faces south."""
    p.lathe(0, 0, [(0, 1, 6), (1, 5, 5.2), (5, 6, 5.8)], flat('12305e 1d4a8c 2f70c0 5c9ce0 a8d4fa', gloss=.35)); p.rod('y', (0, 0), 3.4, 4, 5.4, M_GOLD)
    p.rod('y', (0, 0), 1.6, 2.2, 5.4, M_GOLD); p.lathe(0, 0, [(6, 6.6, 3.4)], M_GOLD)
    p.box((5.2, 2.4, -.4), (7, 3.2, .4), M_BRASS); p.box((6.8, 1.2, -.4), (7.4, 4.4, .4), M_BRASS); p.box((6.8, 1.2, -1.6), (7.4, 2.4, 1.6), M_BRASS)
    p.box((6.8, 3.4, -1.6), (7.4, 4.4, 1.6), M_BRASS)
    st = flat(ROSE, base=.72); p.box((-.6, 6.6, -.4), (.4, 8.6, .8), flat('a8325c d85a80 f28aa0')); p.box((-.8, 8.4, -.8), (.8, 16, .8), st)
    p.box((.2, 12.2, -.7), (6, 13.6, .7), st, rot=('z', -22.5, (.4, 13.4, 0))); p.box((4.8, 8.4, -.6), (6, 12.2, .6), st, rot=('z', -45, (5.4, 11.4, 0)))
    p.box((1.6, 9.4, -.5), (3, 10.4, .6), flat('a8325c d85a80 f28aa0'))
    tu = Mat(PINK, lambda c: (.72 + .24 * np.where(c.i % 3 == 0, -1, .4)) if c.kind else .74 + .2 * np.sin(np.arctan2(c.W[..., 2], c.W[..., 0]) * 12) - .14 * (np.hypot(c.W[..., 0], c.W[..., 2]) > 6), bev=.6)
    p.rod('y', (0, 0), 15.2, 15.7, 5.6, tu); p.rod('y', (0, 0), 15.9, 16.5, 6.8, tu, 16); p.rod('y', (0, 0), 16.7, 17.2, 5, tu); p.rod('y', (0, 0), 17.2, 17.7, 3, tu)
    p.box((-1.5, 17.4, -1), (1.5, 19, 1), flat(ROSE, base=.6))
    p.box((-1.9, 19, -1.2), (1.9, 21.6, 1.2), flat(ROSE, base=.6), art={'south': lambda d, w, h: [d.point((w // 2 - 1 + k % 2, k), hx('fff3a0')) for k in range(1, h)]})
    p.box((-1.6, 21.6, -.9), (1.6, 22.2, .9), SKIN); p.box((-.7, 22.2, -.6), (.7, 23.2, .6), SKIN)
    for s in (1, -1):
        p.box((s * 1.6, 20.6, -.5), (s * 5.2, 21.6, .5), SKIN, rot=('z', s * 45, (s * 1.8, 21, 0))); p.box((s * 3.9, 23.2, -.5), (s * 4.8, 27.4, .5), SKIN)
        p.box((s * 1.6, 27, -.45), (s * 4.7, 27.8, .45), SKIN, rot=('z', -s * 22.5, (s * 4.4, 27.4, 0)))
    def face(d, w, h):
        for x in (w // 2 - 2, w // 2 + 1): d.point((x, h // 2 - 1), hx('2a1008')); d.point((x, h // 2), hx('3c6aa8')); d.point((x, h // 2 - 2), hx('5a2c10'))
        d.line((w // 2 - 1, h - 2, w // 2, h - 2), fill=hx('d03048')); d.point((1, h - 3), hx('f49a90')); d.point((w - 2, h - 3), hx('f49a90'))
    p.box((-1.7, 23, -1.6), (1.7, 26.4, 1.6), SKIN, art={'south': face}); hair = flat('2a0f10 4a1c17 6e2c1d 944326 b8653a')
    p.box((-1.95, 25.6, -1.85), (1.95, 27, 1.85), hair); p.box((-1.95, 23.6, -1.95), (1.95, 26, -.6), hair); p.cube(0, 27, -.4, 1.7, 1.5, 1.7, hair)
    p.ring('y', (0, -.4), 1.2, .5, 26.9, 27.3, M_GOLD, 4); p.box((-.3, 26.8, 1.6), (.3, 27.4, 2), M_GOLD)


FUR = fur('2c1408 4c2510 74401c 9a5e2c c08444')


@prop('toy_monkey_drum', 0.4)
def toy_monkey_drum(p):
    """Tin clockwork monkey in fez and braided jacket, beating the drum between its knees. 13 wide, 17 deep, 22 high; faces south."""
    jk = flat('4a0b14 851522 bf2430 e34b42 f58a6c', base=.5, gloss=.2)
    p.box((-5, 0, -5), (5, 1.6, 4), W_WALNUT); p.box((-4.4, 1.6, -4.4), (4.4, 2.2, 3), flat(LGREEN))
    p.box((-3.2, 2.2, -3.6), (3.2, 6, 1), flat(NAVY, base=.5))
    p.box((-3.6, 6, -3.6), (3.6, 11.4, 1), jk, art={'south': lambda d, w, h: ([d.line((3, y, w - 4, y), fill=hx('f0c95c')) for y in range(1, h, 3)], d.line((w // 2, 0, w // 2, h), fill=hx('6b4416')), [d.point((w // 2, y), hx('fffbe0')) for y in range(1, h, 3)])})
    for s in (1, -1):
        p.box((s * 2, 2.2, -1), (s * 4.6, 4.6, 5), flat(NAVY, base=.5), rot=('y', s * 22.5, (s * 2.6, 3, -1))); p.box((s * 3.8, 1.6, 4.4), (s * 6.2, 3.6, 7.4), FUR)
        p.box((s * 3.8, 1.6, 6), (s * 6.2, 2.4, 8), FUR)
        p.box((s * 3.4, 8.6, -2.6), (s * 5.4, 11.2, -.2), jk); p.cube(s * 4.4, 11.2, -1.4, 2.6, .5, 2.8, M_GOLD)
        p.box((s * 3.8, 8.4, -1.8), (s * 5.4, 10, 4.6), jk, rot=('x', (22.5, -22.5)[s > 0], (s * 4.5, 9.6, -1)))
    for s, y in ((1, 12.4), (-1, 7.2)):
        p.box((s * 3.6, y - .8, 3.6), (s * 5.6, y + 1, 5.4), FUR); p.box((s * 4.2, y - .2, 4), (s * 4.8, y + .4, 10), W_PINE, rot=('y', -s * 22.5, (s * 4.5, y, 4.4)))
        p.cube(s * (4.5 - 2.1), y - .5, 9.4, 1.3, 1.3, 1.3, flat(CREAM))
    with p.at(0, 0, 7.6):                                                # the drum
        dr = Mat([R(BLUEP), R(GOLD), R(RED)], lambda c: (np.where((c.i + c.j) % 6 == 0, .8, .5), np.where((c.i + c.j) % 6 == 0, 1, 0)), gloss=.3)
        p.rod('y', (0, 0), .6, 5.6, 3.6, dr); p.rod('y', (0, 0), 0, 1.2, 3.9, flat(RED, gloss=.3)); p.rod('y', (0, 0), 5, 6, 3.9, flat(RED, gloss=.3))
        p.rod('y', (0, 0), 6, 6.2, 3.4, flat(CREAM, base=.8))
    p.box((-3.4, 12, -4), (3.4, 18, 1.2), FUR); mz = flat('8a5434 b98058 dcaa80 f2d0a8', base=.6)
    def face(d, w, h):
        c = w // 2
        for x in (c - 3, c + 1): d.rectangle((x, 2, x + 1, 4), hx('fffaf0')); d.point((x + (x < c), 3), hx('120c10')); d.point((x + (x < c), 4), hx('120c10'))
        d.line((c - 4, 0, c - 2, 0), fill=hx('2c1408')); d.point((c - 1, 1), hx('2c1408')); d.point((c, 1), hx('2c1408')); d.line((c + 1, 0, c + 3, 0), fill=hx('2c1408'))
    p.box((-2.8, 14.4, 1.2), (2.8, 17.4, 1.7), mz, art={'south': face})
    p.box((-2.6, 12.2, 1.2), (2.6, 14.6, 2.8), mz, art={'south': lambda d, w, h: (d.line((1, h - 2, w - 2, h - 2), fill=hx('7a1c1c')), d.line((2, h - 1, w - 3, h - 1), fill=hx('fffaf0')), d.point((w // 2 - 1, 1), hx('4c2510')), d.point((w // 2 + 1, 1), hx('4c2510')))})
    for s in (1, -1): p.box((s * 3.4, 14, -2), (s * 4.8, 17, -.6), mz)
    p.box((-2.4, 18, -3.2), (2.4, 21.6, .6), flat(VELVET, base=.58)); p.box((-2.6, 18, -3.4), (2.6, 18.7, .8), M_GOLD); p.box((-.3, 21.6, -1.6), (.3, 22.1, -1), M_GOLD)
    p.box((-.2, 21.7, -1.5), (3, 22, -1.1), M_GOLD); p.box((2.6, 19, -1.7), (3.3, 22, -.9), Mat(GOLD, lambda c: .4 + .3 * (c.i % 2)))
    p.box((-.4, 7, -5.4), (.4, 7.8, -3.6), M_BRASS); p.box((-2, 6.4, -5.9), (2, 8.4, -5.3), M_BRASS)


@prop('toy_bear_clock', 0.4)
def toy_bear_clock(p):
    """Clockwork bear with a clock in its belly and a key in its side. 16 wide, 15 deep, 22 high; faces south."""
    F = fur('3a1e0c 5e3414 86521f b07a34 d6a354', .54); M = flat('8a5a2c b8874a dcb078 f4d8a8', base=.6)
    p.lathe(0, 0, [(0, 1.4, 7), (1.4, 2, 6.4)], flat(LGREEN, gloss=.3)); p.rod('y', (0, 0), .4, .9, 7.2, M_GOLD)
    p.box((-4.6, 2, -3.6), (4.6, 13, 3), F); p.box((-5.2, 3.4, -4), (5.2, 11, 3.2), F); p.box((-4, 2.6, 3), (4, 11.4, 3.7), F)
    p.ring('z', (0, 7.2), 4, .8, 3.4, 4.7, M_BRASS, 16); p.plane('z', 4.2, (-3.5, 3.7), (3.5, 10.7), dial('d4d5e0 ebebef fbfaf6 ffffff', '14161f', 10, 10), back=False, d=3)
    for s in (1, -1):
        p.box((s * 2.2, 2, 2), (s * 5.4, 5, 6.4), F); p.box((s * 2.4, 2, 6.4), (s * 5.2, 5.6, 7.2), F); p.box((s * 3, 2.8, 7.2), (s * 4.6, 4.6, 7.5), M)
        p.box((s * 4.6, 8.4, -1.4), (s * 6.8, 13, 1.4), F, rot=('z', s * 22.5, (s * 5, 12.4, 0))); p.box((s * 6, 6.6, -.8), (s * 8, 9.4, 3), F)
        p.box((s * 6.2, 6.8, 3), (s * 7.8, 8.8, 3.5), M)
    p.box((-4.4, 13, -3), (4.4, 20, 3.4), F); p.box((-4.8, 14.4, -2.4), (4.8, 18.6, 2.8), F)
    for s in (1, -1):
        p.box((s * 2.6, 19, -1), (s * 5.4, 22.2, .8), F); p.box((s * 3.2, 19.8, .8), (s * 4.8, 21.6, 1.1), M)
        p.box((s * 1.6, 17, 3.4), (s * 2.8, 18.2, 3.8), flat('0b0c10 1a1a20 2c2a32'), art={'south': lambda d, w, h: d.point((0, 0), hx('ffffff'))})
    p.box((-2.2, 13.6, 3.4), (2.2, 16.6, 5.4), M, art={'south': lambda d, w, h: (d.line((w // 2, 2, w // 2, h - 3), fill=hx('5e3414')), d.line((w // 2 - 2, h - 2, w // 2 + 2, h - 2), fill=hx('5e3414')))})
    p.box((-1, 15.8, 5.2), (1, 17, 5.9), flat('120c10 221820 4d3a44'))
    p.box((-3, 12.4, 3), (-.5, 14, 4.4), flat(RED, gloss=.2)); p.box((.5, 12.4, 3), (3, 14, 4.4), flat(RED, gloss=.2))
    p.box((-.7, 12.6, 3.2), (.7, 13.8, 4.7), flat('851522 bf2430 e34b42'))
    p.box((-7, 8.6, -2.6), (-5, 9.4, -1.8), M_BRASS); p.box((-7.6, 7.4, -4), (-6.9, 10.6, -.4), M_BRASS)


@prop('wall_clock', 0.7)
def wall_clock(p):
    """Regulator clock with a brass pendulum behind glass. 12 wide, 5 deep, 32 high; hangs on a wall, back at the north side."""
    W = W_WALNUT; p.box((-5, 2.6, -2.4), (5, 24, -1.6), W)
    for s in (1, -1):
        p.box((s * 4.2, 2.6, -1.6), (s * 5, 24, 1.8), W); p.rod('y', (s * 5, 1.6), 5, 13, .55, W); p.rod('y', (s * 5, 1.6), 13, 13.8, .85, M_BRASS)
        p.rod('y', (s * 5, 1.6), 4.2, 5, .85, M_BRASS); p.cube(s * 5, 2.4, 1.4, 1.6, 1.8, 1.8, W); p.cube(s * 4.9, 13.8, 1.4, 1.4, 1, 1.8, W)
    p.box((-5.4, 1.8, -2.4), (5.4, 2.8, 2.4), W); p.box((-4, .8, -2.4), (4, 1.8, 1.8), W); p.box((-2, 0, -2.4), (2, .8, 1.2), W); p.ball(0, -.7, -.4, .8, M_BRASS, 2)
    p.box((-5.6, 24, -2.4), (5.6, 25, 2.4), W); p.box((-4.6, 25, -2.4), (4.6, 26, 1.8), W); p.box((-3, 26, -2.4), (3, 27.4, 1.2), W, art={'south': carved(kind='flower')})
    p.box((-1.4, 27.4, -2.4), (1.4, 28.6, .8), W); p.cube(0, 28.6, -.6, 1.4, 1.4, 1.4, M_BRASS)
    for s in (1, -1): p.cube(s * 4.8, 25, 1.2, 1.2, 2.2, 1.2, W); p.cube(s * 4.8, 27.2, 1.2, .9, .9, .9, M_BRASS)
    p.box((-4.2, 14.4, -1.6), (4.2, 24, .8), W); p.ring('z', (0, 19.2), 4.3, .8, .8, 1.9, M_BRASS, 16)
    p.plane('z', 1.05, (-3.8, 15.4), (3.8, 23), dial('c4a886 f1e4c8 fbf5e4 ffffff', '14161f', 11, 58, True), back=False, d=4)
    p.box((-.2, 6, -.4), (.2, 14.4, -.1), M_BRASS); p.rod('z', (0, 6), -.5, .1, 1.9, M_BRASS, 8)
    p.box((-4, 3, 1.2), (4, 14, 1.4), glass(GLASSW, 26, 130, 90), faces='south north')
    for x in (-2.4, 2.4): p.box((x - .1, 9, -1), (x + .1, 14.4, -.8), M_BRASS); p.rod('y', (x, -.8), 6.2, 9.4, .6, M_BRASS)
    p.box((-4.2, 13.8, .6), (4.2, 14.6, 1.8), W)


@prop('cuckoo_clock', 0.6)
def cuckoo_clock(p):
    """Carved cuckoo clock, bird out of its door, chains with fir-cone weights, swinging leaf. 18 wide, 10 deep, 30 high; hangs on a wall, back at the north side."""
    W = wood('23140f 432616 6a3f20 94602f c08a48 e4b870')
    lf = Mat(['1d3318 34552a 547d38 82a850 b8cf78', '4a2414 7a4424 a8683a d09a5c'], lambda c: (.55 + .25 * ((c.i - c.j) % 4 == 0) - .2 * (c.i % 5 == 0), 0))
    p.box((-5.4, 10, -3), (5.4, 21.4, 2.4), W); p.box((-6, 9.2, -3), (6, 10.2, 3), W)
    p.box((-4.4, 21, -3), (4.4, 22.6, 2.4), W); p.box((-3, 22.6, -3), (3, 24, 2.4), W); p.box((-1.4, 24, -3), (1.4, 25.4, 2.4), W)
    sh = wood('2a0f10 5a2418 8a3f22 b8653a d98f5a', plank=2.2)
    for s in (1, -1): p.box((s * -.8, 25.2, -3.2), (s * 10.4, 26.4, 4), sh, rot=('z', -s * 45, (0, 26.4, 0)), grain='z')
    p.box((-.9, 25.6, -3), (.9, 28, 4.3), W); p.ball(0, 28.7, 3, .8, M_BRASS, 2)
    p.box((-3.2, 11, 2.4), (3.2, 17.4, 2.9), W); p.ring('z', (0, 14.2), 3.6, .7, 2.7, 3.4, W_EBONY, 16)
    p.plane('z', 3, (-3.1, 11.1), (3.1, 17.3), dial('2a140c 4a2414 6a3820 8a5030', 'fbf5e4', 12, 0), back=False, d=4)
    p.box((-1.9, 18, 2.4), (1.9, 21.8, 2.7), flat('0b0608 1a0e10 2c181a'))                              # door and bird
    for s in (1, -1): p.box((s * 1.9, 18, 2.6), (s * 2.3, 21.8, 4.6), W); p.box((s * 1.7, 22, 2.4), (s * 2.6, 22.6, 3), lf)
    p.box((-.9, 18.6, 2.6), (.9, 20.4, 5.6), flat(SKYB, base=.5)); p.box((-.7, 20, 4.4), (.7, 21.6, 6), flat(SKYB, base=.55))
    p.box((-.3, 20.5, 6), (.3, 21, 6.9), flat(YELP)); p.box((-.6, 18.7, 5.6), (.6, 19.8, 5.9), flat('d8552a fbb23c')); p.box((-1.2, 19, 3), (-.9, 20, 5), flat(NAVY))
    p.box((.9, 19, 3), (1.2, 20, 5), flat(NAVY)); p.box((-1.2, 17.8, 2.6), (1.2, 18.4, 6), W)
    for s in (1, -1): p.box((s * .7, 20.9, 5.2), (s * .75, 21.3, 5.6), flat('0b0c10 0b0c10'))
    for x, y, a in ((-6.6, 12, 22.5), (-6.8, 16, -22.5), (6.6, 12, -22.5), (6.8, 16, 22.5)):
        p.box((x - 1.6, y, 1.6), (x + 1.6, y + 3.4, 2.4), lf, rot=('z', a)); p.box((x - .8, y - 1, 2.2), (x + .8, y + 2.6, 2.9), lf, rot=('z', a))
    p.box((-3.6, 7.4, 1.8), (3.6, 9.4, 2.8), lf); p.box((-1.6, 6.4, 2), (1.6, 8.4, 3), lf); p.box((-.8, 8, 2.6), (.8, 9.4, 3.5), flat(RED));
    chain = Mat(BRASS, lambda c: np.where(c.j % 2 == 0, .85, .3), bev=0)
    cone = Mat('2a160c 4c2a14 7a4a22 a87438 d0a25c', lambda c: .5 + np.where((c.i + (c.j // 2) % 2) % 2 == 0, .18, -.2) - .12 * (c.j % 2))
    for x, y in ((-2.6, 2.4), (2.6, 0)): p.box((x - .2, y + 3.6, -.2), (x + .2, 9.4, .2), chain); p.cube(x, y, 0, 1.4, 4, 1.4, cone); p.cube(x, y + .6, 0, 2, 2.6, 2, cone)
    p.box((-.2, 3, .6), (.2, 9.4, .9), W, rot=('z', 22.5, (0, 9.4, 0))); p.box((-1.4, 1.6, .4), (1.4, 4.2, 1.1), lf, rot=('z', 22.5, (0, 9.4, 0)))


@prop('tower_clock_face', 1.)
def tower_clock_face(p):
    """Church tower clock: enamel dial with Roman numerals, iron hands at a quarter past seven, bronze rim. 48 wide, 3 deep, 48 high; back at the north side."""
    bz = metal('2c1c10 4e3318 7a5626 a88040 cfae6a f0dca0', patina=VERDI, base=.42); p.ring('z', (0, 24), 23.98, 2.2, -1.5, 1.2, bz, 16)
    f = dial('b4b6cc d4d5e0 ebe6da fbf5e4 fffdf4', '1a1e30', 0, 0, True, hands=False)
    p.plane('z', -.6, (-22.4, 1.6), (22.4, 46.4), f, back=False)
    p.rod('z', (0, 24), -.6, .2, 5.2, bz, 16)
    ir = metal('07080d 12131c 20222f 34384a 59607a', shine=.6, base=.4)
    with p.at(0, 24, 0, 'z', 135): p.box((-1.3, -4, .5), (1.3, 10, 1), ir); p.box((-2.3, 7.4, .5), (2.3, 10.4, .95), ir); p.box((-.7, 10, .5), (.7, 14, 1), ir)
    with p.at(0, 24, 0, 'z', -90): p.box((-.9, -5, 1), (.9, 17.4, 1.5), ir); p.box((-1.6, -7.6, 1), (1.6, -4.4, 1.45), ir); p.box((-.4, 17, 1), (.4, 19.6, 1.5), ir)
    p.rod('z', (0, 24), .2, 1.5, 2, M_BRASS, 8)


# ------------------------------------------------------------------ birds, chairs, needlework, machines
def _bars(col, lit, step=3, frame=True, cross=()):
    """Art: upright wires every `step` texels, cross wires at the given heights (0..1)."""
    def art(d, w, h):
        for x in range(0, w):
            if (x - w // 2) % step == 0: d.line((x, 0, x, h), fill=hx(col)); [d.point((x, y), hx(lit)) for y in range(0, h, 5)]
        for q in cross: y = min(h - 1, int(q * h)); d.line((0, y, w, y), fill=hx(lit))
        if frame: d.line((0, 0, w, 0), fill=hx(lit)); d.line((0, h - 1, w, h - 1), fill=hx(col))
    return art


def _small_bird(p, x, y, z, body, wing, belly, a=0, k=1.):
    """A canary-sized bird on its perch, 4.5 units long at k = 1."""
    b = lambda a_, b_, m: p.box([q * k for q in a_], [q * k for q in b_], m)
    with p.at(x, y, z, 'y', a):
        b((-.8, 0, -1.2), (.8, 1.7, 1), flat(body, base=.6)); b((-.6, .1, .9), (.6, 1.3, 1.2), flat(belly, base=.65))
        b((-.7, 1.5, 0), (.7, 2.9, 1.4), flat(body, base=.66)); b((-.2, 1.9, 1.4), (.2, 2.3, 2), flat('a45c0c dc9414 fbc824'))
        b((-1.05, .4, -1.4), (1.05, 1.4, .3), flat(wing)); b((-.4, .3, -2.8), (.4, .8, -1.1), flat(wing)); b((-.8, 2.1, .7), (.8, 2.5, 1.05), flat('0b0c10 15171c'))


@prop('bird_cage_small', 0.6)
def bird_cage_small(p):
    """Cane cage with a troupial, water cup and swing; ring on top to hang it. 13 wide, 11 deep, 16 high."""
    B = wood('5a3c14 86602a b58c44 d8b468 f2dc98', rough=.7)
    p.box((-6.4, 0, -5.4), (6.4, .9, 5.4), B); p.box((-5.6, .9, -4.6), (5.6, 1.1, 4.6), flat(SAND, mottle=.5, scale=.6))
    for x in (-6, 6):
        for z in (-5, 5): p.box((x - .45, 0, z - .45), (x + .45, 11, z + .45), B)
    for y in (3, 10.2):
        for s in (1, -1): p.box((-6, y, s * 5 - .3), (6, y + .6, s * 5 + .3), B); p.box((s * 6 - .3, y, -5), (s * 6 + .3, y + .6, 5), B)
    ar = _bars('9a7034', 'f2dc98', 4, False)
    for s in (1, -1): p.plane('z', s * 5, (-6, .9), (6, 10.6), ar); p.plane('x', s * 6, (.9, -5), (10.6, 5), ar)
    p.box((-5, 10.8, -4), (5, 11.6, 4), B); p.plane('y', 11, (-6, -5), (6, 5), _bars('86602a', 'd8b468', 3, False)); p.box((-3.4, 11.6, -2.6), (3.4, 12.6, 2.6), B)
    p.box((-1.4, 12.6, -1.2), (1.4, 13.4, 1.2), B)
    p.ring('z', (0, 14.7), 1.5, .5, -.25, .25, M_BRASS)
    p.box((-.25, 3.4, -4.8), (.25, 3.9, 4.8), B); _small_bird(p, 0, 3.9, .2, 'b85a08 e88a14 ffb42c ffd868', '0d0b10 1d1a22 4a434e f2f6f8', 'dc9414 fbc824 ffe75a', 90, 1.45)
    p.box((3.6, 1.1, 1.6), (5.4, 2.6, 3.6), flat(CHINA)); p.box((3.8, 2.6, 1.8), (5.2, 2.65, 3.4), flat(SKYB)); p.box((-4.6, 1.1, 1.8), (-2.6, 2, 3.6), W_OAK)
    p.box((-5.2, 3.2, 5), (-1.6, 8.4, 5.5), None, faces='south', art={'south': lambda d, w, h: d.rectangle((0, 0, w - 1, h - 1), outline=hx('d8b468'))})
    p.cube(-1.8, 5.4, 5.3, .7, .9, .7, M_BRASS)


@prop('bird_cage_tall', 0.7)
def bird_cage_tall(p):
    """Domed brass cage with two canaries and a swing, on three ball feet; ring on top to hang it. 16 wide, 16 deep, 29 high."""
    p.rod('y', (0, 0), 1, 3.6, 7.4, flat(LGREEN, gloss=.3)); p.rod('y', (0, 0), 3.6, 4.2, 7.8, M_BRASS)
    for x, z in ((-5, 4), (5, 4), (0, -6)): p.cube(x, 0, z, 1.6, 1.2, 1.6, M_BRASS)
    p.plane('y', 4.25, (-6.6, -6.6), (6.6, 6.6), lambda d, w, h: [d.point((x, y), hx(('e6d0a0', 'cdb07a', 'f6e8c8')[(x * 7 + y * 3 + x * y) % 3])) for x in range(w) for y in range(h) if math.hypot(x - w / 2 + .5, y - h / 2 + .5) < w / 2], back=False)
    r = 7; ar = _bars('a0701f', 'fdeb9e', 3, False, (.5,));
    for i in range(8):
        with p.at(0, 0, 0, 'y', i * 45): p.plane('z', r, (-r * T8, 4.2), (r * T8, 17), ar)
    p.ring('y', (0, 0), 7.3, .7, 16.6, 17.4, M_BRASS); p.ring('y', (0, 0), 7.25, .5, 10.4, 10.9, M_BRASS)
    def dome(d, w, h):
        def draw(g, k):
            for q, c in ((.98, 'f0c95c'), (.62, 'd19d35'), (.28, 'a0701f')):
                W, H = w * k, h * k
                g.arc([W / 2 - q * W / 2, H * (1 - .5 - q * .0) - H * .5, W / 2 + q * W / 2, H * 1.5 + H * .5 - H * .0], 180, 360, fill=hx(c), width=int(k * 1.5))
        blend(d, soft(w, h, draw, 4, 1))
    for i in range(4):
        with p.at(0, 0, 0, 'y', i * 45): p.plane('z', 0, (-7.2, 17), (7.2, 25), dome)
    p.lathe(0, 0, [(24.4, 25.2, 2), (25.2, 26.4, 1.2)], M_BRASS); p.ring('z', (0, 27.8), 1.6, .5, -.3, .3, M_BRASS)
    p.box((-6.6, 7.6, -.3), (6.6, 8.2, .3), W_OAK); p.box((-.3, 12.4, -4), (.3, 13, 4), W_OAK); p.box((-.1, 13, 3.4), (.1, 22, 3.6), M_BRASS)
    p.box((-.1, 13, -3.6), (.1, 22, -3.4), M_BRASS)
    _small_bird(p, 2.4, 8.1, 0, YELP, 'a45c0c dc9414 fbc824 ffe75a', 'fbc824 ffe75a fff8a8', -45)
    _small_bird(p, 0, 12.9, -1, YELP, 'c4a886 f1e4c8 ffffff', 'ffe75a fff8a8 ffffff', 90)
    p.cube(3.6, 4.3, 3, 2.4, 1.4, 2.4, flat(CHINA)); p.cube(3.6, 5.7, 3, 1.8, .05, 1.8, flat(SKYB))


@prop('macaw_perch', 0.9)
def macaw_perch(p):
    """Scarlet macaw on a turned stand with seed cups and a chain. 20 wide, 11 deep, 30 high; faces south."""
    p.lathe(0, 0, [(0, 1, 5.4), (1, 1.8, 4.4)], W_WALNUT); p.lathe(0, 0, [(1.8, 3, 1.5), (3, 12, .8), (12, 13.2, 1.3), (13.2, 15, .8)], W_WALNUT)
    p.box((-9, 14.6, -.7), (9, 16, .7), wood(OAK, knots=2))
    for s in (1, -1):
        p.box((s * 7.4, 15.6, -1.4), (s * 10.2, 16, 1.4), M_BRASS); p.box((s * 7.4, 16, -1.4), (s * 10.2, 17.8, 1.4), M_BRASS)
        p.box((s * 7.8, 17.8, -1), (s * 9.8, 17.85, 1), flat('7a5a28 e0c070 2c1c10 f6e8c8', mottle=1.4, scale=.6))
    r = flat('5a0c12 9a1618 d82a22 f4543a ff9468', base=.6, mottle=.3, scale=1.2); bl = flat('0e2a6a 1650b0 2880dc 58b4f0', base=.55, mottle=.3); y = flat(YELP, base=.6)
    w = flat('c4b8b0 ece4dc ffffff')
    fe = Mat(['5a0c12 9a1618 d82a22 f4543a ff9468', 'a45c0c dc9414 fbc824 ffe75a fff8a8', '0e2a6a 164ca4 2478d2 4aa8ec 90d8f8'], lambda c: (.55 + .22 * ((c.i + 2 * (c.j // 2 % 2)) % 4 == 0) - .24 * (c.j % 2 == 1) * ((c.i + 2 * (c.j // 2 % 2)) % 4 == 2), np.clip((c.v / c.S[1] * 3.4).astype(int), 0, 2) if c.S[1] > 4 else np.zeros(c.i.shape, int)))
    with p.at():
        p.box((-2.2, 17.6, -2.2), (2.2, 25, 2.2), r); p.box((-1.8, 16.8, -1.6), (1.8, 18, 1.6), r); p.box((-1.9, 19, 2.2), (1.9, 24.4, 2.7), r)
        for s in (1, -1):
            p.box((s * 2, 16.6, -2.6), (s * 3.1, 24.4, 1.6), fe); p.box((s * 1.2, 13, -3.2), (s * 2.7, 18, -.8), bl)
            p.box((s * .5, 15.8, .2), (s * 1.5, 17, 1.4), flat('2a262c 4a434e 7a7280'))
        p.box((-1.4, 11, -3.4), (1.4, 18.6, -2), r)
        p.box((-1, 5.6, -3.2), (1, 12, -2.4), Mat(['5a0c12 9a1618 d82a22 f4543a', BLUEP], lambda c: (.55 + .2 * (c.i % 2) - .1 * (c.j % 3 == 0), (c.v > c.S[1] * .55).astype(int))))
        p.box((-1.8, 24, -1.8), (1.8, 26, 1.8), r)
        with p.at(.2, 25.4, .2):
            p.box((-1.9, 0, -2), (1.9, 4, 1.8), r); p.box((-1.5, 3.6, -1.6), (1.5, 4.5, 1.2), r)
            for s in (1, -1):
                p.box((s * 1.9, .6, -.6), (s * 2.1, 3, 1.8), w, art={'east' if s > 0 else 'west': lambda d, W, H, s=s: (d.point((W // 2, 1), hx('120c10')), d.line((0, 3, W, 3), fill=hx('d82a22')))})
            p.box((-1.1, 1.2, 1.8), (1.1, 3.4, 3.4), flat('b8a890 ece0c8 fffaf0')); p.box((-.8, .1, 3), (.8, 2.8, 4.2), flat('b8a890 ece0c8 fffaf0'))
            p.box((-.6, -.8, 3.4), (.6, .6, 4.1), flat('120c10 2a262c 4a434e')); p.box((-.7, .2, 1.8), (.7, 1.2, 2.9), flat('120c10 2a262c 4a434e'))
    ch = Mat(STEEL, lambda c: np.where((c.i + c.j) % 2 == 0, .8, .25), bev=0); p.box((1.1, 11.4, .8), (1.5, 15.9, 1.1), ch); p.box((1.1, 11.2, .8), (3.6, 11.6, 1.1), ch)
    p.box((3.4, 11.4, .8), (3.8, 14.8, 1.1), ch)


@prop('wicker_rocking_chair', 0.8)
def wicker_rocking_chair(p):
    """Viennese wicker rocking chair with a red cushion. 16 wide, 23 deep, 25 high; faces south."""
    F = wood('3b2010 6a3c1a 9a6028 c4883e e8b868', rough=.8); K = wicker('6a4018 9a6828 c8923e e6b860 fae0a0', base=.6)
    for s in (1, -1):
        x = s * 7.2
        p.box((x - .6, .6, -5), (x + .6, 1.8, 5), F); p.box((x - .6, .6, 4.4), (x + .6, 1.8, 10.4), F, rot=('x', -22.5, (x, .6, 4.8)))
        p.box((x - .6, .6, -11.4), (x + .6, 1.8, -4.4), F, rot=('x', 22.5, (x, .6, -4.8)))
        p.box((x - .6, 1.6, 4.2), (x + .6, 13, 5.4), F); p.box((x - .6, 1.6, -5.4), (x + .6, 9, -4.2), F); p.box((x - .9, 12.6, -5.4), (x + .9, 13.8, 6.4), F)
        p.box((x - .3, 8.6, -4.6), (x + .3, 12.6, 4.6), K)
        p.box((x - .9, 11.4, 5.6), (x + .9, 13.4, 6.8), F)
    p.box((-6.8, 3.6, 4.4), (6.8, 4.4, 5.2), F); p.box((-6.8, 3.6, -5.2), (6.8, 4.4, -4.4), F)
    p.box((-7.4, 7.2, -5.4), (7.4, 8.4, 6), F); p.box((-6.8, 8.4, -4.8), (6.8, 8.8, 5.4), K)
    p.box((-7, 4.8, 5.4), (7, 7.2, 5.7), None, faces='south north', art={'south': (lambda d, w, h: [(d.line((x, 0, x + h, h), fill=hx('c8923e')), d.line((x + h, 0, x, h), fill=hx('9a6828'))) for x in range(-h, w, h)])})
    p.box((-6, 8.8, -4.4), (6, 10.6, 5), cloth(VELVET, 'x', 5, .12, .6));
    with p.at(0, 8.4, -4.8, 'x', -22.5):
        for s in (1, -1): p.box((s * 7, -1, -.7), (s * 8, 17, .5), F); p.cube(s * 7.5, 17, -.1, 1.5, 1.4, 1.5, F)
        p.box((-7, 1, -.4), (7, 14, .2), K); p.box((-7.4, 14, -.7), (7.4, 15.2, .5), F); p.box((-5.6, 15.2, -.6), (5.6, 16.6, .4), F)
        p.box((-3, 16.6, -.6), (3, 17.8, .4), F); p.box((-7, -.4, -.6), (7, .8, .4), F)
        p.box((-5, 1.4, .2), (5, 8, 1.6), cloth(VELVET, 'y', 5, .12, .6)); p.cube(0, 4.4, 1.5, .8, .8, .5, M_GOLD)
        p.box((-4.6, 8.6, .22), (4.6, 13.4, .3), None, faces='south', art={'south': lambda d, w, h: [d.polygon((w / 2, 0, w - 1, h / 2, w / 2, h - 1, 0, h / 2), outline=hx('6a4018')), d.polygon((w / 2, 3, w - 5, h / 2, w / 2, h - 4, 4, h / 2), outline=hx('6a4018'))]})


@prop('bentwood_chair', 0.65)
def bentwood_chair(p):
    """Viennese bentwood chair with a cane seat. 13 wide, 13 deep, 27 high; faces south."""
    F = wood('1c0a08 3a1610 5e2818 84401f b0642e d89454', rough=.7)
    p.rod('y', (0, 0), 12.4, 14, 6.2, F, 16); p.ring('y', (0, 0), 6.5, 1.2, 13, 14.3, F, 16)
    def cane(d, w, h):
        for x in range(w):
            for y in range(h):
                if math.hypot(x - w / 2 + .5, y - h / 2 + .5) > w / 2 - .2: continue
                k = 'e6c884' if x % 3 == 0 or y % 3 == 0 else 'c8a050' if (x + y) % 3 == 0 else '7a5424'; d.point((x, y), hx('f6e2ac' if x % 3 == 0 and y % 3 == 0 else k))
    p.plane('y', 14.12, (-5.2, -5.2), (5.2, 5.2), cane, back=False)
    for s in (1, -1):
        p.box((s * 3.4 - .6, 0, 3.6), (s * 3.4 + .6, 13, 4.8), F); p.box((s * 3.4 - .8, 11, 3.4), (s * 3.4 + .8, 12.4, 5), F)
        p.box((s * 3.6 - .6, -.4, -5.2), (s * 3.6 + .6, 13, -4), F)
        p.box((s * 4.2 - .6, 13, -5.4), (s * 4.2 + .6, 22.4, -4.2), F)
    p.ring('y', (0, 0), 4.9, .8, 6, 6.8, F, 16)
    p.ring('z', (0, 22.2), 4.8, 1.2, -5.4, -4.2, F, 16, only=range(0, 9));
    p.ring('z', (0, 20), 2.9, .8, -5.2, -4.4, F, 16, only=range(0, 9))
    for s in (1, -1): p.box((s * 2.1, 14, -5.2), (s * 2.9, 20.2, -4.4), F)


@prop('sewing_machine', 0.8)
def sewing_machine(p):
    """Treadle sewing machine, black lacquer with gold flowers, on a cast-iron stand, a seam of red cloth under the needle. 25 wide, 14 deep, 29 high; seamstress sits to the south."""
    I = M_JAPAN
    def scroll(d, w, h):
        def draw(g, k):
            c, l = hx('20222f'), hx('59607a'); W, H = w * k, h * k; t = int(k * 1.5)
            g.line((W * .5, H, W * .12, H * .05), fill=c, width=t); g.line((W * .5, H, W * .88, H * .05), fill=c, width=t)
            for q, r in ((.25, .3), (.5, .24), (.76, .16)):
                for sx in (-1, 1):
                    x = W * (.5 + sx * .26 * (1 - q * .7)); R0 = W * r * .62; g.arc((x - R0, H * q - R0, x + R0, H * q + R0), 0, 360, fill=l if sx < 0 else c, width=t)
            g.line((W * .1, H * .06, W * .9, H * .06), fill=l, width=t); g.line((W * .5, H * .1, W * .5, H), fill=l, width=t)
        blend(d, soft(w, h, draw, 4, 2))
    for s in (1, -1):
        for dx in (-.25, .25): p.plane('x', s * 8 + dx, (1, -5.4), (14.6, 5.4), scroll)
        p.box((s * 8 - .7, 0, -6), (s * 8 + .7, 1.2, 6), I); p.box((s * 8 - .5, 13.8, -5.4), (s * 8 + .5, 15, 5.4), I)
        for z in (-4.7, 4.7): p.box((s * 8 - .55, 1.2, z - .5), (s * 8 + .55, 14, z + .5), I)
    p.box((-8, 7, -4.8), (8, 7.8, -4), I); p.box((-8, 2.2, 3.4), (8, 2.8, 4), I)
    p.box((-5, 2.6, -2.4), (4.6, 3.2, 3), I, rot=('x', 22.5, (0, 3, 0)), art={'up': lambda d, w, h: [d.line((x, 1, x, h - 2), fill=hx('59607a')) for x in range(2, w - 1, 3)]})
    p.ring('x', (7, -2.6), 4.4, .8, 5.4, 6.2, I, 16); p.box((5.5, 2.8, -2.9), (6.1, 11.2, -2.3), I); p.box((5.5, 6.7, -6.8), (6.1, 7.3, 1.6), I)
    p.cube(5.8, 6.2, -2.6, 1.4, 1.6, 1.6, M_BRASS)
    p.box((5.9, 11, -1), (6.1, 19, -.8), leather(LEATH))
    p.box((-12.4, 15, -6.4), (12.4, 16.4, 6.4), W_OAK); p.box((-12.4, 12.6, 4.4), (-7.4, 15, 6.2), W_OAK); p.box((7.4, 12.6, 4.4), (12.4, 15, 6.2), W_OAK)
    for x in (-9.9, 9.9): p.cube(x, 13.4, 6.4, 1, 1, .7, M_BRASS)
    def gold(d, w, h):
        g, r, m = hx('f0c95c'), hx('d04a3a'), hx('4a8a5a'); d.rectangle((1, 1, w - 2, h - 2), outline=hx('a0701f'))
        for x in range(3, w - 3):
            y = h // 2 + round(math.sin(x * .8) * (h * .2)); d.point((x, y), g); x % 4 == 0 and d.point((x, y - 1), r); x % 4 == 2 and d.point((x, y + 1), m)
    J = metal(JAPAN, brush=0, shine=.8, base=.26)
    p.box((-7, 16.4, -2.6), (7, 18, 2.8), J, art={'south': gold}); p.box((3.6, 18, -1.6), (7, 24.6, 1.6), J, art={'south': gold})
    p.box((-5.4, 22.4, -1.4), (3.6, 25, 1.4), J, art={'south': gold, 'north': gold}); p.box((-4, 24.8, -1.2), (6.4, 25.6, 1.2), J)
    p.box((-7.4, 20.8, -1.5), (-5, 25.4, 1.5), J)
    p.box((-7.5, 21.2, 1.5), (-5.1, 25, 1.75), M_SILVER, art={'south': lambda d, w, h: [d.point((x, y), hx('7c8598')) for x in range(w) for y in range(h) if (x + y) % 3 == 0 and 0 < x < w - 1]})
    p.box((-6.5, 18.2, -.3), (-5.9, 21, .3), M_STEEL); p.box((-6.8, 18.2, -.6), (-5.6, 18.6, .8), M_STEEL); p.box((-6.3, 25.4, -.2), (-6, 26.6, .2), M_STEEL)
    p.box((-7.4, 18, -1.6), (-4, 18.12, 1.6), M_STEEL)
    p.rod('x', (22.4, 0), 7, 7.8, 1.4, M_JAPAN, 2); p.ring('x', (21.6, 0), 3.2, .8, 7.7, 8.6, M_STEEL, 8); p.rod('x', (21.6, 0), 7.6, 8.4, 2.5, J, 8)
    p.rod('x', (21.6, 0), 8.3, 9.2, .9, M_BRASS, 2)
    p.rod('y', (1.2, 0), 25.6, 28, .8, flat(RED), 2); p.box((1.05, 25.6, -.15), (1.35, 28.6, .15), M_STEEL); p.box((-5.8, 25.8, -.1), (1.2, 26, .1), flat(RED))
    c = cloth('5a0c12 9a1618 d82a22 f4543a ff9468', 'x', 2.6, .2, .55); p.box((-10.6, 16.4, -4.4), (-4.6, 16.75, 6.6), c)
    p.box((-10.6, 11.4, 6.4), (-4.6, 16.75, 6.8), cloth('5a0c12 9a1618 d82a22 f4543a ff9468', 'y', 2.2, .24, .55)); p.box((-7.3, 18.1, -4), (-4.4, 18.3, 5), c)
    p.box((-7.3, 16.6, 2.8), (-4.4, 18.3, 5), c)
    p.box((8.4, 16.4, 2.4), (11.4, 16.7, 2.9), M_STEEL, rot=('y', 22.5)); p.box((8.4, 16.4, 3), (11.4, 16.7, 3.5), M_STEEL, rot=('y', -22.5))
    p.box((7.4, 16.4, 1.6), (8.6, 16.75, 2.4), M_BRASS); p.box((7.4, 16.4, 3.5), (8.6, 16.75, 4.3), M_BRASS)


def _flowers(d, w, h, white=False):
    """Embroidered bouquet, coloured or white on white."""
    g = ('2f7a40', '55a852') if not white else ('b4b6cc', 'd4d5e0')
    cs = (('b9252f', 'f07c5e', 'ffd75e'), ('2c5bbd', '8cb4ea', 'fff3a0'), ('c54a6c', 'f8b5b4', 'fbc824'), ('dc9414', 'ffe75a', 'b9252f')) if not white else (('b4b6cc', 'ffffff', '8d8fae'),) * 4
    r = np.random.default_rng(3); cx, cy = w // 2, h // 2
    for k in range(9):
        a = k * 2.4; R0 = (k ** .5) * min(w, h) * .15; x, y = int(cx + math.cos(a) * R0 * w / min(w, h)), int(cy + math.sin(a) * R0 * .9)
        d.line((cx, h - 4, x, y), fill=hx(g[0])); q = (int(x * .6 + cx * .4), int(y * .6 + (h - 4) * .4)); d.point((q[0] + 1, q[1]), hx(g[1]))
        d.point((q[0] + 2, q[1] - 1), hx(g[1])); d.point((q[0] - 1, q[1]), hx(g[1]))
    for k in range(9):
        a = k * 2.4; R0 = (k ** .5) * min(w, h) * .15; x, y = int(cx + math.cos(a) * R0 * w / min(w, h)), int(cy + math.sin(a) * R0 * .9); c = cs[k % 4]
        for u, v in ((0, -2), (0, 2), (-2, 0), (2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): d.point((x + u, y + v), hx(c[1] if u + v < 0 else c[0]))
        for u, v in ((0, -1), (0, 1), (-1, 0), (1, 0)): d.point((x + u, y + v), hx(c[1]))
        d.point((x, y), hx(c[2]))


@prop('embroidery_frame', 0.85)
def embroidery_frame(p):
    """Rebeca and Amaranta's embroidery frame, linen half covered with flowers, skeins of silk hanging from it, work basket below. 23 wide, 13 deep, 20 high; worked from the south."""
    F = W_WALNUT
    for s in (1, -1):
        p.box((s * 9.4, 0, -5), (s * 10.8, 1.4, 6), F); p.box((s * 9.5, 1.4, -.8), (s * 10.7, 13, .8), F); p.cube(s * 10.1, 6, 0, 1.8, 1.4, 2.2, F)
        p.rod('x', (13, 0), *sorted((s * 9, s * 11.6)), .7, M_BRASS)
    p.box((-9.6, 3.4, -.5), (9.6, 4.6, .5), F)
    L = Mat(LINEN, lambda c: .8 + .1 * ((c.i + c.j) % 2) - .08 * (vn(c.u / 3, c.v / 3, 0, 1) > .6), bev=0)
    with p.at(0, 13, 0, 'x', 45):
        for s in (1, -1): p.box((-10.6, -.7, s * 8 - .7), (10.6, .7, s * 8 + .7), F); p.box((s * 8 - .6, -.6, -8), (s * 8 + .6, .6, 8), F)
        p.box((-7.4, .1, -7.3), (7.4, .3, 7.3), L, art={'up': lambda d, w, h: (_flowers(d, w, h), d.rectangle((2, 2, w - 3, h - 3), outline=hx('c54a6c', 90)))})
        for s in (1, -1):
            for k in range(3): p.box((k * 4.8 - 5.2, .1, s * 7.1), (k * 4.8 - 4.6, .35, s * 8.1), flat(ROPE))
        p.box((3, .3, 1), (3.3, .6, 4), M_SILVER)
    for k, c in enumerate((RED, BLUEP, YELP, LGREEN)): p.box((5.2 + k * 1.3, 1.8 - k % 2 * .6, .5), (6.2 + k * 1.3, 4.9, 1.1), cloth(c, 'y', 1, .3))
    with p.at(-4, 0, 2.6):
        p.cube(0, 0, 0, 7, 3, 5, wicker(WICK)); p.cube(0, 2.6, 0, 7.6, .8, 5.6, wicker(WICK, base=.65)); p.cube(-1.8, 2.8, -.6, 2.2, 1.8, 2.2, cloth(RED, 'x', 1, .3))
        p.cube(.8, 2.8, .6, 2.4, 1.6, 2.2, cloth(BLUEP, 'z', 1, .3)); p.cube(2.2, 2.8, -1.2, 1.7, 1.8, 1.7, cloth(YELP, 'x', 1, .3))
        p.box((-.2, 3, 0), (.1, 6, .3), M_STEEL, rot=('z', 22.5))


@prop('shroud_frame', 0.95)
def shroud_frame(p):
    """The upright frame with Amaranta's shroud: white linen worked white on white, the finished end folding down into a basket. 30 wide, 14 deep, 31 high; worked from the south."""
    F = wood('1c0a08 3a1610 5e2818 84401f b0642e d89454', rough=.8); L = lambda ax='y', dp=.1: cloth('9a94a8 bdb6bc dcd4cc ece6da f6f1e6 fdfaf4', ax, 5, dp, .64)
    for s in (1, -1):
        p.box((s * 12.6, 0, -5.4), (s * 14.4, 1.6, 5.4), F); p.box((s * 12.8, 1.6, -.9), (s * 14.2, 28, .9), F); p.cube(s * 13.5, 28, 0, 1.8, 1, 2.2, F)
        p.ball(s * 13.5, 29.8, 0, .9, M_BRASS, 2)
        p.box((s * 13, 1.4, -4.6), (s * 14, 3.4, 4.6), F); p.ring('x', (25, 0), 1.9, .7, *sorted((s * 14.3, s * 15)), F)
    p.rod('x', (25, 0), -14.8, 14.8, 1.1, F, 2); p.rod('x', (25, 0), -11.4, 11.4, 1.7, L('x'), 8); p.rod('x', (7.4, 0), -14.8, 14.8, 1, F, 4)
    p.box((-12.8, 14.6, -1.8), (12.8, 15.8, -.9), F)
    def emb(d, w, h):
        c = {'a': 'a2a6c6', 'w': 'ffffff', 'o': 'd4d5e0', 's': 'bcc0d8'}; ros = ('..aaa..', '.awowa.', 'awwawwa', 'aoawaoa', 'awwawwa', '.awowa.', '..aaa..')
        done = int(h * .74)
        for x in (2, w - 4): d.line((x, 0, x, h), fill=hx(c['a'])); [d.point((x + 1, y), hx(c['w' if y % 2 else 'a'])) for y in range(h)]
        for y in range(0, done - 1):                                       # trellis with a rosette on every crossing
            for x in range(6, w - 6):
                u, v = (x - w // 2) % 14, (y - 4) % 14; m = min(abs(u - v), abs(u + v - 14))
                if m == 0: d.point((x, y), hx(c['a' if (x + y) % 3 else 'w']))
                elif m == 1: d.point((x, y), hx(c['w']))
        for a in range(-2, 3):
            for b in range(0, done // 7 + 1):
                x, y = w // 2 + a * 7, 4 + b * 7
                if (a + b) % 2 == 0 and 8 < x < w - 8 and y < done - 4: sprite(ros, c, x - 3, y - 3)(d, w, h)
        d.line((4, done + 2, w * .55, done + 2), fill=hx(c['a'])); [d.point((x, done + 3), hx(c['s'])) for x in range(4, int(w * .55), 2)]
    p.box((-11, 7.6, 1), (11, 25.6, 1.3), L(), art={'south': emb, 'north': emb})
    p.box((-11, 3, 1.4), (11, 8.2, 2), L('y', .2)); p.box((-10.4, 1.2, 1.8), (10.4, 4, 4.6), L('x', .2)); p.box((-9.6, 2.6, 4), (9.6, 3.8, 7.4), L('x', .2))
    p.box((-10.4, 0, 1.6), (10.4, 1.4, 8.4), wicker(WICK)); p.box((-10.8, 1, 8), (10.8, 2.8, 8.8), wicker(WICK, base=.65))
    for s in (1, -1): p.box((s * 10.2, .6, 1.6), (s * 11, 2.8, 8.4), wicker(WICK, base=.65))
    p.box((1.6, 12.4, 1.3), (1.9, 12.7, 3.6), M_SILVER, rot=('x', 22.5)); p.box((1.7, 8, 2.8), (1.8, 12.4, 2.9), flat(LINEN, base=.9))


@prop('gramophone', 0.6)
def gramophone(p):
    """Gramophone with a painted flower horn turned to the south, record and crank. 19 wide, 15 deep, 25 high."""
    W = W_MAHOG; p.box((-6.6, 0, -8), (6.6, 1.2, 5.2), W)
    p.box((-6, 1.2, -7.4), (6, 5.8, 4.6), W, art={'south': carved(kind='flower'), 'east': carved(), 'west': carved()}); p.box((-6.6, 5.8, -8), (6.6, 6.8, 5.2), W)
    for x in (-5.6, 5.6):
        for z in (-7, 4.2): p.cube(x, 1.2, z, 1.2, 4.6, 1.2, W);
    p.rod('y', (0, -.6), 6.8, 7.2, 4.6, flat(LGREEN));
    def rec(d, w, h):
        for x in range(w):
            for y in range(h):
                r = math.hypot(x - w / 2 + .5, y - h / 2 + .5) / w * 2; a = math.atan2(y - h / 2 + .5, x - w / 2 + .5)
                if r > 1: continue
                v = '1d1a22' if int(r * w * .5) % 2 else '120f16'
                if abs(math.sin(a - .7)) > .93 and r > .35: v = '4a434e' if int(r * w * .5) % 2 else '312c36'
                if r < .34: v = 'b9252f' if r > .1 else 'f0c95c'
                if .2 < r < .26: v = 'f0c95c'
                d.point((x, y), hx(v))
    p.plane('y', 7.35, (-4.6, -5.2), (4.6, 4), rec, back=False, d=3); p.ring('y', (0, -.6), 4.6, .5, 7.1, 7.4, flat(LBLACK, gloss=.3))
    p.cube(0, 7.3, -.6, .5, .6, .5, M_BRASS)
    p.box((6.6, 3, -2), (8.4, 3.7, -1.3), M_STEEL); p.box((8, 1, -2), (8.7, 3.7, -1.3), M_STEEL); p.box((8, .6, -2.1), (10.4, 1.7, -1.2), W_EBONY)
    p.box((-1, 6.8, -8), (1, 12, -6.6), M_BRASS); p.rod('y', (0, -7.2), 11.6, 13.2, 1.5, M_BRASS, 2); p.box((-.4, 8.4, -6.8), (.4, 9.2, -2.4), M_BRASS)
    p.rod('x', (8.8, -2.4), -.5, .5, 1, M_SILVER, 2); p.box((-.15, 7.3, -2.5), (.15, 8.2, -2.2), M_STEEL)
    out = [flat('1a1440 2c2468 463c98 6c60c4 9c92e4 d0c8fa', base=b, gloss=.3) for b in (.42, .46, .5, .54, .58)]
    p.rod('z', (0, 13), -7.6, -4.4, 1.1, M_BRASS, 2); p.rod('z', (0, 13.3), -4.4, -1.8, 1.5, out[0], 2); p.rod('z', (0, 13.7), -1.8, .6, 2.1, out[1])
    rng = ((0, 14.2, 3.2, 1.8, .6, 2.6), (1, 14.9, 4.9, 2.7, 2.6, 4.3), (2, 15.6, 6.7, 3, 4.3, 5.6), (4, 16.2, 8.4, 3, 5.6, 6.5))
    for k, y, r, w, z0, z1 in rng:
        inn = Mat(['3a0c30 7a1c50 c03c74 ec6c94 ffb0bc ffe4dc'], lambda c, k=k: .2 + k * .17 + .1 * (c.v / max(c.S[1], 1)) + .16 * (np.abs(c.u - c.u.mean()) < .5) - .12 * (c.i == 0))
        for i in range(8):
            t = T8
            with p.at(0, y, 0, 'z', i * 45):
                p.box((r - w, -r * t, z0), (r, r * t, z1 + (i % 2) * .02), out[k], rnd=('z', (0, 0, 0)), faces='east west south north')
                p.b[-1]['mat2'] = {'south': inn, p.b[-1]['faces'][1]: inn}
    p.ring('z', (0, 16.2), 8.8, .7, 5.9, 6.7, M_GOLD, 8)
    p.plane('z', .7, (-1.9, 12), (1.9, 15.8), lambda d, w, h: d.rectangle((0, 0, w, h), hx('1a0616')), back=False)


@prop('ceiling_fan', 0.8)
def ceiling_fan(p):
    """Four-bladed ceiling fan, turning (animated). 46 wide, 46 deep, 18 high; hangs from its top, blades 11 below the ceiling."""
    p.lathe(0, 0, [(12.4, 13.2, 3), (13.2, 14, 3.6)], M_BRASS); p.rod('y', (0, 0), 6, 12.4, .7, M_BRASS)
    p.lathe(0, 0, [(5.2, 6, 2), (4.4, 5.2, 3.2), (3.4, 4.4, 3.8)][::-1], M_OLDBRASS); p.lathe(0, 0, [(.4, 1.2, 1.6), (1.2, 2.2, 3)], M_OLDBRASS)
    p.rod('y', (0, 0), 2.2, 3.4, 2.4, W_WALNUT); p.box((1.2, -3.4, -.15), (1.5, .6, .15), Mat(BRASS, lambda c: np.where(c.j % 2 == 0, .85, .3), bev=0))
    p.cube(1.35, -4.4, 0, .9, 1.2, .9, W_WALNUT); p.cube(0, -.2, 0, 1.4, .8, 1.4, M_BRASS)
    N, S = 8, 64; wr = R('4a2414 6e3a1c 94562a b87a40 d8a060', 5); fr = []
    for t in range(N):
        k = 4; y, x = np.mgrid[0:S * k, 0:S * k]; x, y = (x + .5) / k - S / 2, (y + .5) / k - S / 2; r = np.hypot(x, y) * 46 / S; a = np.degrees(np.arctan2(y, x))
        img = np.zeros((S * k, S * k, 4))
        for m, al in ((0, 1.), (-5, .35), (-10, .16)):
            q = (a - (t * 90 / N + m)) % 90; q = np.where(q > 45, q - 90, q); la = r * np.cos(np.radians(q)); ac = r * np.sin(np.radians(q)); W = 2.5 + (la - 6) * .06
            bl = (la > 7) & (r < 22.8) & (np.abs(ac) < W); arm = (la > 2) & (la <= 8.4) & (np.abs(ac) < .9)
            lv = np.clip(np.round(2.2 + 1.5 * (vn(la / 7, ac * 1.6, 0, 4) - .5) + (ac < -W + .7) * 1.2 - (ac > W - .7) * 1.2 - (la < 7.6) * 1), 0, 4).astype(int)
            c = np.where(arm[..., None], np.array([[209, 157, 53]]) + 40 * (ac[..., None] < 0), wr[lv]); w = (bl | arm) * al; z = w > img[..., 3]
            img[z] = np.concatenate([c, w[..., None]], -1)[z]
        a4 = img.reshape(S, k, S, k, 4); al = a4[..., 3].sum((1, 3)); rgb = (a4[..., :3] * a4[..., 3:]).sum((1, 3)) / np.maximum(al, 1e-6)[..., None]; al = al / k / k
        al = np.where(al > .8, 1, np.round(al * 5) / 5)
        idx = ndimage.distance_transform_edt(al < .05, return_distances=False, return_indices=True); rgb = rgb[tuple(idx)]
        fr.append(np.concatenate([rgb, al[..., None] * 255], -1).astype(np.uint8))
    for q, (u, v) in enumerate(((0, 0), (32, 0), (0, 32), (32, 32))):
        rp.texture(f'item/ceiling_fan_blades_{q}', np.concatenate([f[v:v + 32, u:u + 32] for f in fr]), frametime=1); p.tex[f'b{q}'] = f'item/ceiling_fan_blades_{q}'
        x, z = (u // 32) * 23 - 23, (v // 32) * 23 - 23
        for y in (2.9, 2.65, 2.4): p.raw.append(((x, y, z), (x + 23, y, z + 23), {'up': f'#b{q}', 'down': f'#b{q}'}, {'up': [0, 0, 16, 16], 'down': [0, 16, 16, 0]}))


@prop('typewriter', 0.35)
def typewriter(p):
    """Black typewriter with cream keys, a letter half written in the carriage. 22 wide, 18 deep, 17 high; typist to the south."""
    J = metal(JAPAN, brush=0, shine=.7, base=.28); p.box((-8, 0, -8), (8, 2, 7), J); p.box((-8.2, 0, -8.2), (8.2, .8, 7.6), J)
    for s in (1, -1): p.box((s * 6.6, 2, -7.6), (s * 8, 8, 2), J); p.box((s * 6.6, 2, 2), (s * 8, 5, 4.6), J); p.box((s * 6.6, 2, 4.6), (s * 8, 3.4, 7), J)
    p.box((-6.6, 2, -7.6), (6.6, 8, -3), J, art={'south': lambda d, w, h: [d.line((w / 2 + (x - w / 2) * .5, h, x, 1), fill=hx('aab5bc' if x % 4 else '5a6673')) for x in range(2, w - 1, 2)]})
    p.box((-6.6, 6.6, -3), (6.6, 8, 2), J, art={'up': lambda d, w, h: [d.line((w / 2 + (x - w / 2) * .55, h, x, 0), fill=hx('d3dbdf' if x % 3 else '828e99')) for x in range(1, w, 2)], 'south': lambda d, w, h: (d.line((4, h // 2, w - 5, h // 2), fill=hx('f0c95c')), [d.point((x, h // 2 - 1), hx('d19d35')) for x in range(6, w - 6, 3)], d.point((4, h // 2 - 1), hx('f0c95c')), d.point((w - 5, h // 2 - 1), hx('f0c95c')))})
    def keys(k):
        def up(d, w, h):
            for x in range(k % 2, w - 1, 3):
                d.rectangle((x, 0, x + 1, h - 1), hx('fbf5e4')); d.point((x + 1, h - 1), hx('c4a886')); d.point((x + (x // 3) % 2, 0), hx('3a2a28'))
        def so(d, w, h):
            for x in range(k % 2, w - 1, 3): d.rectangle((x, 0, x + 1, 0), hx('b09468')); d.line((x + (k // 2) % 2, 1, x + (k // 2) % 2, h), fill=hx('828e99'))
        return {'up': up, 'south': so, 'north': so}
    for k in range(4): p.box((-6, 2 + (3 - k) * 0, -.2 + k * 1.8 + .6), (6, 6.3 - k * 1.05, .9 + k * 1.8 + .5), None, faces='up south north', art=keys(k))
    p.box((-3.6, 2.6, 6.4), (3.6, 3.1, 7.2), W_EBONY)
    for s in (1, -1):
        p.rod('y', (s * 4.6, -4.6), 8, 9.2, 1.9, M_STEEL, 8); p.rod('y', (s * 4.6, -4.6), 9.2, 9.5, 1.3, flat(LBLACK), 2); p.cube(s * 4.6, 9.4, -4.6, .5, .5, .5, M_BRASS)
    p.box((-10, 8, -7.8), (10, 9.2, -6.2), M_STEEL); p.rod('x', (10.4, -6.6), -8.8, 8.8, 1.5, flat('0b0c10 15171c 26262e 3c3c46', gloss=.4), 8)
    for s in (1, -1): p.rod('x', (10.4, -6.6), *sorted((s * 8.8, s * 9.6)), 1.8, M_STEEL, 8); p.rod('x', (10.4, -6.6), *sorted((s * 9.6, s * 10.8)), 1.1, W_EBONY, 2)
    p.box((-10.2, 9, -5.4), (-9.6, 9.8, -1.8), M_STEEL); p.box((-10.6, 9, -2.2), (-9.2, 9.8, -1.4), M_STEEL)
    pp = paper(PAPER, base=.8)
    p.box((-5.6, 11.4, -7.6), (5.6, 17.4, -7.3), pp, art={'south': lambda d, w, h: [d.line((3, y, 3 + int((w - 7) * q), y), fill=hx('6a5a5c')) for y, q in ((3, .4), (5, .95), (7, .9), (9, .97), (11, .5))]}, rot=('x', -22.5, (0, 11.4, -7.4)))
    p.box((-5.6, 8.6, -5.1), (5.6, 11.4, -4.95), pp, art={'south': lambda d, w, h: d.line((3, 1, w * .6, 1), fill=hx('6a5a5c'))})
    p.box((-6.6, 10.6, -5.2), (6.6, 11, -4.7), M_STEEL); p.cube(7.3, 8, -5, 1.6, 1.2, 1.6, M_BRASS)


# ------------------------------------------------------------------ the house, its table and its luggage
ROSEBUD = ('..aba..', '.abhba.', 'lahhhal', 'llaball', '.l.a.l.')
SPRAY = ('.a...', 'aha.l', '.a.l.', 'l.l..', '.l...')


def flowered(ramp=CHINA, petal=ROSE, leaf='1d5a2c 318040 55a852', heart='dc9414 fbc824'):
    """China with a painted rose on every facet that is large enough, small sprays on the others."""
    def fn(c):
        lev = .74 + .06 * (vn(c.W[..., 0] / 3, c.W[..., 1] / 3, c.W[..., 2] / 3, 1) - .5); r = np.zeros(lev.shape, int)
        if abs(c.n[1]) > .7 or c.n @ (c.W.mean((0, 1)) - c.ctr) < 0 or c.w < 5 or c.h < 3: return lev, r
        sp = ROSEBUD if c.w >= 8 and c.h >= 5 else SPRAY; x0, y0 = (c.w - len(sp[0])) // 2, (c.h - len(sp)) // 2
        for y, row in enumerate(sp):
            for x, ch in enumerate(row):
                if 0 <= y + y0 < c.h and 0 <= x + x0 < c.w and ch in 'abhl':
                    lev[y + y0, x + x0], r[y + y0, x + x0] = {'a': (.42, 1), 'b': (.7, 1), 'h': (.85 if sp is SPRAY else .55, 2), 'l': (.6, 3)}[ch]
        return lev, r
    return Mat([ramp, petal, heart, leaf], fn, gloss=.45, form=.3, bev=.8)


@prop('chamberpot', 0.35)
def chamberpot(p):
    """China chamber pot with painted roses and a gilt rim. 16 wide, 13 deep, 9 high; handle to the east."""
    m = flowered(); p.lathe(0, 0, [(0, .8, 3.8), (.8, 1.8, 3.2), (1.8, 3.4, 4.8), (3.4, 5, 5.6)], m)
    p.ring('y', (0, 0), 5.8, 1, 5, 8, m); p.ring('y', (0, 0), 6.5, 1.9, 8, 8.8, m); p.ring('y', (0, 0), 6.65, .5, 8.3, 9, M_GOLD); p.rod('y', (0, 0), .9, 1.3, 3.5, M_GOLD)
    p.box((5.4, 6.6, -.7), (8.6, 7.8, .7), china(CHINA)); p.box((7.6, 3.4, -.7), (8.8, 7, .7), china(CHINA)); p.box((5.2, 2.8, -.7), (8.2, 4, .7), china(CHINA))
    p.box((7.4, 7.8, -.5), (8.6, 8.1, .5), M_GOLD)


@prop('chamberpot_gold', 0.35)
def chamberpot_gold(p):
    """Fernanda's gold chamber pot with the family arms, on lion feet. 17 wide, 14 deep, 11 high; arms to the south."""
    m = metal(GOLD, base=.62); p.rod('y', (0, 0), 1.6, 2.6, 3.4, m); p.lathe(0, 0, [(2.6, 4.2, 4.9), (4.2, 7, 5.8)], m); p.ring('y', (0, 0), 6, 1, 7, 9.6, m)
    p.ring('y', (0, 0), 6.9, 2, 9.6, 10.6, m); p.rod('y', (0, 0), 6.6, 7.2, 6.1, metal(GOLD, base=.35))
    p.rod('y', (0, 0), 7, 7.1, 5, flat('5a2c08 97500b d0800f'))
    for x, z in ((-3.6, 2.8), (3.6, 2.8), (-3.6, -2.8), (3.6, -2.8)): p.cube(x, 0, z, 1.6, 2, 1.6, m)
    for s in (1, -1): p.box((s * 5.8, 8, -.6), (s * 8.4, 9, .6), m); p.box((s * 7.6, 5, -.6), (s * 8.6, 8.4, .6), m); p.box((s * 5.6, 4.6, -.6), (s * 8.2, 5.6, .6), m)
    def arms(d, w, h):
        d.polygon((0, 1, w - 1, 1, w - 1, h * .6, w // 2, h - 1, 0, h * .6), fill=hx('97500b'))
        d.polygon((1, 2, w - 2, 2, w - 2, h * .6, w // 2, h - 2, 1, h * .6), fill=hx('fbf5e4'))
        d.rectangle((1, 2, w // 2 - 1, h // 2 - 1), hx('b9252f')); d.rectangle((w // 2, h // 2, w - 3, h // 2 + 2), hx('1d3a8c'))
        d.point((w // 2, h // 2 + 3), hx('1d3a8c'))
        d.line((w // 2, 2, w // 2, h - 3), fill=hx('d0800f')); d.line((1, h // 2, w - 2, h // 2), fill=hx('d0800f')); d.point((3, 4), hx('ffdb4a'))
        d.point((w - 4, 4), hx('12371f')); d.point((w - 5, 5), hx('12371f'))
        for x in (1, w // 2, w - 2): d.point((x, 0), hx('fff3a0'))
    p.plane('z', 6.1, (-2.75, 3.2), (2.75, 9.2), arms, back=False)
    p.box((-1.4, 9.3, 6.2), (1.4, 10.4, 7.1), m)


@prop('chamberpot_stack', 0.6)
def chamberpot_stack(p):
    """Two leaning piles of nested chamber pots, six of the seventy-two. 23 wide, 15 deep, 18 high."""
    def pile(x, z, n, tilt, pet):
        for i in range(n):
            dx, dz = math.sin(i * 1.7 + x) * .4 + tilt * i * .3, math.cos(i * 2.3 + z) * .35; y = i * 3.4; m = flowered(petal=pet[i % len(pet)]); X, Z = x + dx, z + dz
            p.rod('y', (X, Z), y + (.6 if i else 0), y + 4.5, 4 if i else 3.6, m)
            if i < n - 1: p.rod('y', (X, Z), y + 4.4, y + 5.2, 5, china(CHINA, BLUE, lambda c: (c.j == 0) * .8 * (abs(c.n[1]) < .5)))
            else:
                p.ring('y', (X, Z), 4.4, .8, y + 4.5, y + 6.8, china(CHINA))
                p.ring('y', (X, Z), 5.1, 1.5, y + 6.8, y + 7.5, china(CHINA, BLUE, lambda c: (c.j == 0) * .8 * (abs(c.n[1]) < .5)))
            a = (i * 135 + int(x) * 45) % 360
            with p.at(X, 0, Z, 'y', a): p.box((4.6, y + 2.2, -.55), (6.6, y + 4.3, .55), china(CHINA))
    pile(-5.6, -1, 4, .4, (ROSE, BLUE, YELP)); pile(6, 1.6, 2, -.3, (BLUE, ROSE))


@prop('oil_lamp', 0.4)
def oil_lamp(p):
    """Paraffin lamp, lit: brass foot, painted glass font, tall chimney. 10 wide, 9 deep, 26 high; gives off its own glow (place a light block with it)."""
    p.lathe(0, 0, [(0, 1, 4.4), (1, 2, 3.4), (2, 4, 1.2), (4, 5, 1.9)], M_BRASS)
    p.lathe(0, 0, [(5, 6.4, 3.4), (6.4, 9, 4.6), (9, 10.4, 3.4)], Mat(['5e1838 93284f c54a6c e67c8e f8b5b4 ffe0d8', GOLD], lambda c: (np.where((c.i + c.j) % 7 == 0, .7, .45 + .06 * c.N[..., 1]), ((c.i + c.j) % 7 == 0).astype(int)), gloss=.7, bev=.5), light=3)
    p.rod('y', (0, 0), 10.4, 11.4, 2, M_BRASS); p.rod('y', (0, 0), 11.4, 12.6, 3.1, M_BRASS); p.box((2, 10.6, -.3), (4.6, 11.2, .3), M_BRASS)
    p.box((4.4, 10, -.9), (5, 11.8, .9), M_BRASS)
    p.cube(0, 12.6, 0, 2, .5, .8, M_BRASS); f = lambda r: flat(r, bev=0, ao=0)
    p.cube(0, 13.1, 0, 1.8, 1.6, .9, f('e8641c f59a2c ffc94a'), light=15); p.cube(0, 14.7, 0, 1.3, 1.7, .8, f('ffc94a ffe88a fffbd8'), light=15)
    p.cube(.1, 16.4, 0, .7, 1.4, .6, f('fff0a8 fffbe8 ffffff'), light=15)
    g = glass('ffdf9a fff0c4 fffbe8 ffffff', 74, 235, 150); p.lathe(0, 0, [(12.6, 14, 1.9), (14, 17.6, 2.7), (17.6, 19, 2.1), (19, 25.6, 1.5 + .55)], g, light=9)
    p.ring('y', (0, 0), 2.2, .5, 25.4, 26, glass('ffe8b8 fff6dc ffffff', 150, 230, 180), light=8)


@prop('coffee_pot', 0.3)
def coffee_pot(p):
    """Blue enamelled coffee pot, chipped at the rim, lid knob of wood. 18 wide, 10 deep, 15 high; spout to the west."""
    m = dots(flat('12305e 1d4a8c 2f70c0 5c9ce0 a8d4fa', gloss=.6, mottle=.08), 'c8d8ea ffffff', .07); k = flat('0b0c10 1d1a22 312c36 5a5668', gloss=.4)
    p.lathe(0, 0, [(0, 4.4, 4.9), (4.4, 8, 4.5), (8, 11.4, 4.1)], m); p.rod('y', (0, 0), 0, .5, 5.15, k); p.rod('y', (0, 0), 11.2, 11.8, 4.3, k)
    p.lathe(0, 0, [(11.8, 12.8, 3.6), (12.8, 13.6, 2.3)], m); p.cube(0, 13.6, 0, .8, .7, .8, k); p.cube(0, 14.2, 0, 1.5, 1.2, 1.5, W_WALNUT)
    with p.at(-4.2, 4.6, 0, 'z', -45): p.box((-4.6, -.9, -.9), (.6, .9, .9), m)
    p.box((-9.2, 7.4, -.75), (-7.2, 11, .75), m); p.box((-10, 10, -.8), (-7.6, 11.2, .8), k)
    p.box((3.6, 9.6, -.6), (7.4, 10.8, .6), k); p.box((6.4, 3.8, -.6), (7.6, 9.8, .6), k); p.box((4.2, 2.6, -.6), (7.2, 3.8, .6), k)
    p.box((3, 11.6, -.5), (5.2, 12.4, .5), k)


@prop('coffee_cup', 0.2)
def coffee_cup(p):
    """Little cup of black coffee on its saucer, with a spoon. 13 wide, 14 deep, 7 high; handle to the east."""
    b = china(CHINA, BLUE, lambda c: np.maximum((c.j == 1) | ((c.i % 4 == 1) & (c.j % 4 == 3)), ((c.i % 4 != 1) & (c.j % 4 == 2)) * .4) * (abs(c.n[1]) < .5))
    p.rod('y', (0, 0), 0, .7, 3.6, china(CHINA))
    p.rod('y', (0, 0), .7, 1.4, 6.4, china(CHINA, BLUE, lambda c: (np.abs(np.hypot(c.W[..., 0], c.W[..., 2]) - 5.4) < .3) * .8))
    p.rod('y', (0, 0), 1.4, 2.2, 2.4, china(CHINA)); p.rod('y', (0, 0), 2.2, 4, 3.4, b); p.ring('y', (0, 0), 3.9, .7, 4, 6.8, b)
    p.ring('y', (0, 0), 4, .35, 6.7, 7, M_GOLD)
    def cof(d, w, h):
        for x in range(w):
            for y in range(h):
                r = math.hypot(x - w / 2 + .5, y - h / 2 + .5) / w * 2
                if r < 1.08: d.point((x, y), hx('6a3a1a' if r > .84 else '9c6234' if (x + 2 * y) % 9 == 0 and r > .4 else '2c140a' if x + y > w * .75 else '40200f'))
    p.plane('y', 6, (-3.4, -3.4), (3.4, 3.4), cof, back=False)
    p.box((3.6, 5.4, -.4), (5.8, 6.2, .4), b); p.box((5, 3.6, -.4), (5.8, 5.6, .4), b); p.box((3.4, 3.2, -.4), (5.4, 4, .4), b)
    with p.at(0, 1.45, 5, 'y', 22.5): p.box((-3, 0, -.3), (4.6, .35, .3), M_SILVER); p.box((-5.2, 0, -.8), (-2.8, .4, .8), M_SILVER)


@prop('soup_tureen', 0.4)
def soup_tureen(p):
    """Blue-and-white soup tureen with lid and ladle on its dish. 18 wide, 17 deep, 17 high."""
    b = china(CHINA, BLUE, lambda c: np.where(abs(c.n[1]) > .6, (np.abs(np.hypot(c.W[..., 0], c.W[..., 2]) % 2.6 - 1.3) < .3) * .5, _vine(c)))
    p.rod('y', (0, 0), 0, .8, 5, china(CHINA))
    p.rod('y', (0, 0), .8, 1.6, 8.6, china(CHINA, BLUE, lambda c: (np.abs(np.hypot(c.W[..., 0], c.W[..., 2]) - 7.6) < .35) * .8 + (np.abs(np.hypot(c.W[..., 0], c.W[..., 2]) - 6.8) < .3) * .35), 16)
    p.lathe(0, 0, [(1.6, 2.6, 3.2), (2.6, 4.4, 5.4), (4.4, 8, 6.6)], b); p.rod('y', (0, 0), 8, 8.8, 7.1, china(CHINA, BLUE, lambda c: (c.j == 1) * .7))
    p.lathe(0, 0, [(8.8, 10.2, 6), (10.2, 11.6, 4.6), (11.6, 12.6, 2.6)], b)
    p.cube(0, 12.6, 0, 1.2, .8, 1.2, china(CHINA)); p.cube(0, 13.4, 0, 2.2, 1.6, 2.2, flat(ROSE, gloss=.5)); p.cube(0, 13.2, 0, 3, .6, 1, flat(LEAF, gloss=.4))
    p.cube(0, 13.2, 0, 1, .6, 3, flat(LEAF, gloss=.4)); p.cube(0, 15, 0, 1.2, .6, 1.2, flat(ROSE, base=.75, gloss=.5))
    for s in (1, -1):
        p.box((s * 6.2, 6.6, -1.4), (s * 9, 7.6, 1.4), china(BLUE)); p.box((s * 8.2, 4.6, -1.4), (s * 9.2, 7.2, 1.4), china(BLUE))
        p.box((s * 6, 4.2, -1.4), (s * 8.8, 5, 1.4), china(BLUE))
    with p.at(4.2, 10, 2.4, 'z', -22.5): p.box((-.4, -1.4, -.35), (.4, 6.4, .35), M_SILVER); p.box((-.7, 6, -.5), (1.6, 6.8, .5), M_SILVER)


def _vine(c):
    """Ink of a scrolling vine with a border, for the tureen."""
    s = np.arctan2(c.W[..., 2], c.W[..., 0]) * 14; y = c.j; w = c.h
    line = np.abs(y - (w / 2 - .5) - np.sin(s * .55) * w * .26) < .75; fl = (np.abs((s + 5.7) % 11.4 - 5.7) + np.abs(y - w / 2 + .5) * .9 < 2.4)
    return np.where(fl, np.where(np.abs((s + 5.7) % 11.4 - 5.7) + np.abs(y - w / 2 + .5) < 1, .3, .8), np.where(line, .6, np.where((np.sin(s * 1.1 + 1) > .86) & (np.abs(y - w / 2) < w * .34), .4, 0)))


@prop('plate_setting', 0.45)
def plate_setting(p):
    """A place laid for the family table: blue-rimmed plate, silver, napkin in its ring, glass of water. 25 wide, 17 deep, 9 high; diner to the south."""
    def rim(c):
        r = np.hypot(c.W[..., 0], c.W[..., 2]); a = np.arctan2(c.W[..., 2], c.W[..., 0]) * 12
        return ((np.abs(r - 6.3) < .3) * .9 + ((np.abs(r - 5.3) < .55) & (np.sin(a) > .2)) * .6 + (np.abs(r - 4.2) < .28) * .4) * (abs(c.n[1]) > .5)
    p.rod('y', (0, 0), 0, .6, 4, china(CHINA)); p.rod('y', (0, 0), .6, 1.2, 6.8, china(CHINA), 16)
    def pl(d, w, h):
        for x in range(w):
            for y in range(h):
                u, v = (x + .5) / w * 13.4 - 6.7, (y + .5) / h * 13.4 - 6.7; r = math.hypot(u, v); a = math.atan2(v, u)
                if r > 6.7: continue
                k = 'f7fbfd'
                if r > 6.2: k = '1d3a8c'
                elif r > 4.6: k = '2c5bbd' if math.sin(a * 14) > .45 and 4.9 < r < 5.9 else '8cb4ea' if math.sin(a * 14 + 2.2) > .7 else 'e6eef5'
                elif r > 4.2: k = '5487d8'
                elif r > 3.7: k = 'cbd8ea' if v < 0 else 'ffffff'
                elif abs(u) + abs(v) < 1.6: k = '2c5bbd' if (x + y) % 2 else '8cb4ea'
                d.point((x, y), hx(k))
    p.plane('y', 1.34, (-6.7, -6.7), (6.7, 6.7), pl, back=False)
    p.box((-9.4, 0, -1), (-8.8, .5, 5.6), M_SILVER); p.box((-10, 0, -2.2), (-8.2, .5, -1), M_SILVER)
    for x in (-10, -9.3, -8.6): p.box((x, 0, -5), (x + .4, .5, -2.2), M_SILVER)
    p.box((8, 0, -.2), (8.8, .5, 5.6), M_SILVER); p.box((7.8, 0, -5.4), (8.9, .4, -.2), M_STEEL); p.box((10, 0, -1.6), (10.6, .5, 5.6), M_SILVER)
    p.box((9.5, 0, -4.4), (11.1, .55, -1.6), M_SILVER)
    p.rod('z', (-12.2, 1.1), -5, 4, 1.1, cloth(LINEN, 'z', 2, .16, .7), 2); p.rod('z', (-12.2, 1.1), -1.4, .4, 1.4, M_SILVER, 2)
    g = glass(GLASSW, 60); p.rod('y', (9.4, -7.6), 0, .5, 2, glass(GLASSW, 110, 220, 160), 8); p.rod('y', (9.4, -7.6), .5, 3, .4, glass(GLASSW, 150, 230, 180))
    p.rod('y', (9.4, -7.6), 3, 5.8, 1.9, liquid('5a94b8 8cc4dc c4e8f2', 150), 8); p.ring('y', (9.4, -7.6), 2.2, .3, 3, 8.4, g)


SUGAR = lambda r: Mat(r, lambda c: .5 + .3 * (vn(c.W[..., 0] / 1.6, c.W[..., 1] / 1.6, c.W[..., 2] / 1.6, 2) - .5) + .28 * (((c.i + c.j) % 7) == 2), bev=1.3, gloss=.5, form=0)


@prop('candy_animals_tray', 0.4)
def candy_animals_tray(p):
    """Ursula's candy animals, the ones that carried the sleepless sickness: green roosters, pink fish, yellow ponies on a lined tray. 25 wide, 17 deep, 8 high."""
    p.box((-12, 0, -8), (12, .8, 8), W_OAK)
    for s in (1, -1): p.box((-12.4, .4, s * 7.4), (12.4, 1.8, s * 8.4), W_OAK); p.box((s * 11.4, .4, -7.4), (s * 12.4, 1.8, 7.4), W_OAK)
    p.box((-11.2, .8, -7.2), (11.2, 1.1, 7.2), Mat(LINEN, lambda c: .85 - .25 * ((c.i + c.j) % 4 == 0) * ((c.i - c.j) % 4 == 0), bev=0))
    st = flat('c49a5a e8c88a fdeab8')
    def rooster(x, z, r, a):
        with p.at(x, 1.1, z, 'y', a):
            m = SUGAR(r); p.cube(0, 0, 0, .5, 2, .5, st); p.box((-1.6, 1.6, -.8), (1.4, 4, .8), m); p.box((.6, 3.6, -.7), (2.2, 6.4, .7), m)
            p.box((2.2, 4.6, -.35), (3, 5.2, .35), SUGAR(YELP)); p.box((.8, 6.4, -.3), (2.2, 7.2, .3), SUGAR(RED)); p.box((1.8, 3.4, -.3), (2.5, 4.5, .3), SUGAR(RED))
            p.box((-3.2, 2.8, -.5), (-1.4, 6, .5), m); p.box((-3.8, 4.4, -.4), (-2.8, 6.6, .4), m)
    def fish(x, z, r, a):
        with p.at(x, 1.1, z, 'y', a):
            m = SUGAR(r); p.cube(0, 0, 0, .5, 2, .5, st); p.box((-1.6, 2, -.7), (1.8, 4.6, .7), m); p.box((-1, 1.5, -.5), (.8, 5.3, .5), m)
            p.box((1.8, 2.7, -.5), (2.9, 3.9, .5), m); p.box((-2.6, 2.8, -.45), (-1.6, 3.8, .45), m); p.box((-3.9, 3.5, -.35), (-2.2, 5.4, .35), m)
            p.box((-3.9, 1.2, -.35), (-2.2, 3.1, .35), m); p.box((.8, 3.4, -.85), (1.4, 4, .85), flat('120c10 221820'))
    def pony(x, z, r, a):
        with p.at(x, 1.1, z, 'y', a):
            m = SUGAR(r); p.box((-2, 2, -.8), (1.8, 3.8, .8), m); p.box((1, 3.4, -.6), (2.2, 6, .6), m); p.box((1.6, 5, -.55), (3.4, 6.2, .55), m)
            p.box((.6, 3.8, -.3), (1.1, 6.6, .3), SUGAR(CARAM)); p.box((-2.8, 1.6, -.3), (-2, 3.8, .3), SUGAR(CARAM))
            for u in (-1.6, 1.2): p.box((u - .4, 0, -.8), (u + .4, 2, -.1), m); p.box((u - .4, 0, .1), (u + .4, 2, .8), m)
    G1, G2 = '1c5a34 2c8c50 5cc87c a8f0b0', '3a6a1c 62a02c 98d04c d4f48c'; P2, Y2 = 'b0486c e07a94 ffaabc ffd8dc', 'b07a10 e0ac20 ffd84c fff2a0'
    rooster(-7.4, 3.4, G1, 0); fish(-1, 4.2, PINK, 22.5); pony(6, 3.6, YELP, 0); fish(-8, -3.2, P2, -22.5); rooster(-1, -3.4, G2, 180); pony(6.8, -3.6, Y2, 180)


@prop('bread_basket', 0.45)
def bread_basket(p):
    """Wicker basket lined with checked cloth, loaves, rolls and a long stick. 26 wide, 15 deep, 11 high."""
    K = wicker(WICK); p.box((-9, 0, -5.4), (9, 1, 5.4), K)
    for i, (a, b) in enumerate(((0, 0), (.6, 2.4))):
        for s in (1, -1):
            p.box((-9.6 - a, 1 + b, s * (5.4 + a)), (9.6 + a, 3.4 + b, s * (6.4 + a)), K); p.box((s * (8.8 + a), 1 + b, -5.4 - a), (s * (9.8 + a), 3.4 + b, 5.4 + a), K)
    for s in (1, -1):
        p.box((-10.8, 5.6, s * 5.8), (10.8, 6.6, s * 7.4), wicker(WICK, base=.7)); p.box((s * 9.2, 5.6, -5.8), (s * 10.8, 6.6, 5.8), wicker(WICK, base=.7))
        p.box((s * 10.6, 4.4, -2), (s * 12, 5.4, 2), wicker(WICK, base=.65)); p.box((s * 10.6, 6.4, -2), (s * 12, 7.4, 2), wicker(WICK, base=.65))
        p.box((s * 11.4, 5.2, -2), (s * 12.2, 6.6, 2), wicker(WICK, base=.65))
    ck = Mat([LINEN, RED], lambda c: (.72 - .1 * ((c.i // 2 + c.j // 2) % 2), (((c.i // 2) % 3 == 0) | ((c.j // 2) % 3 == 0)).astype(int)), bev=.6)
    p.box((-9, 4, -5.6), (9, 5.4, 5.6), ck); p.box((-6, 5.4, 5.6), (0, 6.9, 7.7), ck); p.box((-6, 2.6, 7.4), (0, 6.9, 7.75), ck); p.box((3, 5.4, -7.6), (8, 6.8, -5.4), ck)
    B = flat(BREAD, mottle=.3, scale=1.6, base=.5); C = flat(BREAD, mottle=.2, base=.85)
    with p.at(-3.6, 5, 0, 'y', 22.5):                                    # round-topped loaf with cuts
        p.box((-4.4, 0, -2.6), (4.4, 3, 2.6), B); p.box((-4.9, .4, -2), (4.9, 2.6, 2), B); p.box((-3.8, 3, -2), (3.8, 4, 2), B)
        for x in (-2.4, 0, 2.4): p.box((x - .5, 3.8, -1.5), (x + .5, 4.25, 1.5), C)
    with p.at(3, 5.4, 3, 'z', 22.5): p.rod('x', (0, 0), -4, 11, 1.4, B, 2); [p.box((x - .5, 1.2, -.7), (x + .4, 1.6, .7), C) for x in (-1, 2, 5, 8)]
    for x, z, y, a in ((4.4, -2.6, 5, 0), (7.4, -.2, 5, 45), (.6, 3.8, 5, 22.5), (1.6, -3.4, 5, -22.5)):
        with p.at(x, y, z, 'y', a): p.cube(0, 0, 0, 3.6, 1.6, 3.6, B); p.cube(0, 1.4, 0, 2.6, 1, 2.6, B); p.cube(0, 2.35, 0, 1.6, .15, .5, C)


def _peel(r=BANANA):
    """Banana skin: ridge light, freckles, green towards the stalk."""
    def fn(c):
        k = h3(c.i // 1, c.j // 2, c.s, 5) < .05; return .58 + .12 * (c.i == 0) - .12 * (c.i == c.w - 1) + .1 * (vn(c.L[..., 2] / 3, c.L[..., 0], 0, 2) - .5), k.astype(int)
    return Mat([r, '6a3c10 8a5a1c a8782a'], fn, bev=.8, form=0, gloss=.12)


@prop('banana_bunch', 0.35)
def banana_bunch(p):
    """A hand of nine ripe bananas lying down. 22 wide, 13 deep, 5 high; tips to the south."""
    with p.at(0, 3.4, -5):
        p.box((-3.4, -1, -1.4), (3.4, .9, .8), flat('3a3014 5a5a20 86902e b4bc4c')); p.cube(0, -1.4, -1.6, 2.6, 2.8, 1.6, flat('2c1a10 4a3018 6a4a24'))
        for i, (x, a, y) in enumerate(((-3.4, -45, 0), (-2.4, -22.5, .2), (-.9, 0, 0), (.9, 0, .1), (2.4, 22.5, .2), (3.4, 45, 0))):
            k = _peel(BANANA)
            with p.at(x, y - .9, 0, 'y', a):
                L = 1 if a else 1.06; p.box((-.4, -.3, 0), (.4, .4, 1.6), flat('4f8427 7db038 abd052')); p.box((-.95, -1.2, 1.4), (.95, .7, 8 * L), k)
                p.box((-.75, -.9, 8 * L), (.75, .5, 9.6 * L), k); p.box((-.35, -.4, 9.6 * L), (.35, .2, 10.3 * L), flat('2c1a10 4a3018'))
                p.box((-.75, .5, 2.6), (.75, 1.1, 6.6), k)
        for x, a in ((-2, -22.5), (0, 0), (2, 22.5)):
            with p.at(x, 1.1, -.2, 'y', a):
                k = _peel(BANANA); p.box((-.9, -.5, .6), (.9, 1.2, 6.4), k); p.box((-.7, 1.2, 1.8), (.7, 1.8, 5.4), k); p.box((-.7, -.2, 6.4), (.7, 1, 7.8), k)
                p.box((-.35, .2, 7.8), (.35, .7, 8.4), flat('2c1a10 4a3018'))


@prop('banana_stem', 0.5)
def banana_stem(p):
    """A whole green stem of bananas as the company ships it, purple flower at the end. 21 wide, 21 deep, 46 high; hang it by the top or stand it on a waggon."""
    g = wood('2c4a18 4a7428 74a03c a4c45c', rough=.6); p.rod('y', (0, 0), 9, 46.6, 1.2, g, 2); p.box((-1.5, 45.4, -1.5), (1.5, 46.9, 1.5), flat('8a9a4c c4cc80 ece8b0'))
    p.rod('y', (0, 0), 10.4, 39.6, 4.4, flat(BANGR, base=.26), 8)
    lt, md, dk, ed, tip = (hx(q) for q in ('c4e070', '96c844', '6ea032', '34581a', '3a2814'))
    def fingers(d, w, h, top=False):                                    # one row of fingers, tips apart
        n = max(1, round(w / 4)); x0 = (w - n * 4) // 2
        for i in range(n + 1):
            x = x0 + i * 4
            if top:
                d.rectangle((x + 1, 0, x + 2, h), md); d.point((x + 1, h - 1), tip); d.point((x + 2, h - 1), tip); d.line((x, 0, x, h // 2), fill=dk)
                d.line((x + 3, 0, x + 3, h // 2), fill=ed); continue
            for y in range(h):
                q = 1 if y > h * .72 else 0
                if y > 1: d.point((x, y), md if q else lt); d.point((x + 3, y), ed)
                d.point((x + 1, y), tip if y == 0 else dk if q else lt if y < 4 else md)
                d.point((x + 2, y), tip if y == 0 else ed if q and y > h * .88 else dk if q else md)
    for k in range(6):
        y = 37.4 - k * 5.4; r = (6, 7.4, 8.2, 8.2, 7.4, 6.2)[k]; art = {'south': fingers, 'north': fingers, 'up': lambda d, w, h: fingers(d, w, h, True)}
        for i in range(8):
            with p.at(0, 0, 0, 'y', i * 45 + (90 if k % 2 else 0)):
                p.box((-r * T8 - .5, y, r - 2.4), (r * T8 + .5, y + 7.4, r - .6), None, rot=('x', 22.5, (0, y, r - 2.4)) if i % 2 == 0 else None, faces='south north up', art=art)
    p.rod('y', (0, 0), 7.4, 9.4, 1.9, flat(PLUM, base=.4), 2); p.lathe(0, 0, [(.8, 2, 1), (2, 5, 2.1), (5, 7.6, 2.5)], flat(PLUM, base=.52, mottle=.3), 8)
    p.box((-2, 6.4, 1.6), (2, 7.4, 4.6), flat(PLUM, base=.6), rot=('x', -22.5, (0, 7, 2))); p.box((-1.3, 7.4, 1.2), (1.3, 8.6, 2.4), flat('dcae66 f2d08f fdeab8'))


def _mango(p, x, y, z, a, s=1.):
    """One mango lying at x, y, z, turned by a; 6 long at s = 1."""
    sd = int(abs(x * 7 + z * 13 + a))
    m = Mat(['7a1c20 b4322a de5a2c f48c34 ffbe48 ffe07a fff2b0', '4a6a1c 6a902a 96b03a c4cc50 e8dc70 f8eea0'], lambda c: (.36 + .3 * vn(c.W[..., 0] / 2.6 + sd, c.W[..., 1] / 2.6, c.W[..., 2] / 2.6, sd) + .26 * c.N[..., 1] - .3 * (h3(c.i, c.j, sd, 3) < .03), ((vn(c.W[..., 0] / 2.2, c.W[..., 1] / 2.2, c.W[..., 2] / 2.2, sd + 5) + .25 * c.N[..., 1] * (1 if sd % 3 else -1)) > .66).astype(int)), gloss=.25, bev=0, form=.2)
    with p.at(x, y, z, 'y', a):
        for u, h0, h1, t in ((2.9, 1.1, 3.1, 1.3), (2.4, .5, 3.7, 1.9), (1.6, 0, 4.2, 1.5), (1.7, .9, 3.3, 2.4)):
            p.box((-u * s, h0 * s, -t * s), (u * s, h1 * s, t * s), m, rnd=('s', (0, 2.1 * s, 0)))
        p.box((2.4 * s, 2.4 * s, -.3), (3.2 * s, 3 * s, .3), flat('3a2a14 5a4020'))


@prop('mango_basket', 0.5)
def mango_basket(p):
    """Round basket heaped with ripe mangoes, a few leaves among them. 18 wide, 18 deep, 14 high."""
    K = wicker(WICK); p.rod('y', (0, 0), 0, 1.4, 6.4, K); p.rod('y', (0, 0), 1.4, 4.4, 7.4, K); p.rod('y', (0, 0), 4.4, 7, 8.2, K)
    p.ring('y', (0, 0), 8.9, 1.6, 7, 8.4, wicker(WICK, base=.7))
    for x, y, z, a in ((-4.4, 6.6, 2.4, 22.5), (.4, 6.6, 4.4, -22.5), (4.8, 6.6, 1.6, 45), (3, 6.6, -3.8, 0), (-3, 6.6, -4, -45), (-1.4, 9.4, .8, 0), (2.4, 9.8, -.6, -45), (-.6, 9.2, -3, 22.5)):
        _mango(p, x, y, z, a)
    lf = Mat(LEAF, lambda c: .55 + .2 * ((c.j if c.w > c.h else c.i) == (c.h if c.w > c.h else c.w) // 2) - .12 * (((c.i + c.j) % 3) == 0), bev=.8)
    for x, y, z, a in ((-6, 9.8, -1, 22.5), (4.8, 10.6, 3.6, -45), (0, 13.2, -1, 0)): p.box((x - 3, y, z - .9), (x + 3, y + .3, z + .9), lf, rot=('y', a))


@prop('fish_string', 0.7)
def fish_string(p):
    """The day's catch: four river fish strung through the gills on a pole. 24 wide, 2 deep, 23 high; hangs from the pole (rests on nothing)."""
    p.rod('x', (24, 0), -12, 12, .7, wood('3b2415 5f3e20 87602f b08745 cfab62', knots=3))
    def fish(x, y, h, r, bel, a):
        def sc(c):
            b = np.clip(1 - np.abs(c.L[..., 0] - x) * .0, 0, 1); q = np.where(abs(c.n0[0]) > .5, c.n0[0], (c.L[..., 0] - x) / 2.4)
            return .55 - .34 * q + .1 * ((c.i + 2 * (c.j // 2 % 2)) % 4 == 0) - .12 * ((c.j % 2 == 1) & ((c.i + 2 * (c.j // 2 % 2)) % 4 == 2)), 0
        m = Mat([r], sc, gloss=.3, form=0)
        with p.at(x * 0, 0, 0):
            p.box((x - .15, y, -.15), (x + .15, 24.5, .15), flat(ROPE)); p.rod('x', (24, 0), x - .5, x + .5, .95, flat(ROPE), 4)
            T = y - h; p.box((x - 1.1, y - 2, -.7), (x + 1.1, y + .4, .7), m); p.box((x - 1.9, y - h * .3, -.95), (x + 1.9, y - 1.4, .95), m)
            p.box((x - 2.4, y - h * .62, -1.1), (x + 2.4, y - h * .26, 1.1), m); p.box((x - 1.6, y - h * .8, -.8), (x + 1.6, y - h * .6, .8), m)
            p.box((x - .8, T + 1.6, -.5), (x + .8, y - h * .78, .5), m)
            fin = Mat([bel], lambda c: .5 + .25 * (c.i % 2)); p.box((x - 1.3, T - 1.6, -.25), (x + .3, T + 2.2, .25), fin, rot=('z', -22.5, (x, T + 2, 0)))
            p.box((x - .3, T - 1.6, -.22), (x + 1.3, T + 2.2, .22), fin, rot=('z', 22.5, (x, T + 2, 0))); p.box((x + 2.3, y - h * .6, -.2), (x + 3.4, y - h * .3, .2), fin)
            p.box((x - 3.1, y - h * .55, -.2), (x - 2.3, y - h * .4, .2), fin)
            for s in (1, -1):
                p.box((x - .5, y - 1.2, s * .7), (x + .5, y - .2, s * .85), flat('f0c95c fdeb9e'))
                p.box((x - .25, y - .95, s * .85), (x + .25, y - .45, s * .95), flat('0b0c10 0b0c10')); p.box((x - 1.5, y - 3.6, s * .95), (x - 1.1, y - 1.8, s * 1.1), fin)
    fish(-8.6, 21.4, 14, FISHB, 'a8323c d85a50 f49a80', 0); fish(-2.8, 20.6, 17.6, '3a3a24 5e6034 8a8c4c b8b878 e6e2b8 fbf8e0', 'b0641c dc9a3c f4cc7c', 0)
    fish(3.4, 21.6, 12.4, '5a3a4c 8a5c6c b88a94 dcb8b8 f6e4de ffffff', 'a8323c d85a50 f49a80', 0); fish(8.8, 20.8, 15.4, FISHB, '4a6a84 7ea0b4 bcd4dc', 0)


def _case(p, w, h, t, ramp, stitch='dda468', strap=LEATH, handle=True, y=0, labels=()):
    """Upright leather suitcase standing on its long edge."""
    L = leather(ramp, stitch); S = leather(strap); p.box((-w / 2, y, -t / 2), (w / 2, y + h, -.25), L); p.box((-w / 2, y, .25), (w / 2, y + h, t / 2), L)
    p.box((-w / 2 + .5, y + .4, -.25), (w / 2 - .5, y + h - .5, .25), M_BRASS)
    for x in (-w * .28, w * .28):
        p.box((x - .9, y - .25, -t / 2 - .35), (x + .9, y + h + .35, t / 2 + .35), S)
        p.box((x - 1.1, y + h * .62, t / 2 + .3), (x + 1.1, y + h * .62 + 2, t / 2 + .75), M_BRASS)
        p.box((x - .5, y + h * .62 + .5, t / 2 + .7), (x + .5, y + h * .62 + 1.5, t / 2 + .85), S)
    for sx in (1, -1):
        for yy in (y, y + h - 1.9):
            for sz in (1, -1): p.box((sx * (w / 2 - 1.8), yy - .12, sz * (t / 2 - 1.4)), (sx * (w / 2 + .15), yy + 2, sz * (t / 2 + .15)), M_BRASS)
    if handle:
        for s in (1, -1): p.box((s * 2.2, y + h, -.6), (s * 3.2, y + h + 1.6, .6), M_BRASS)
        p.box((-3.2, y + h + 1.2, -.7), (3.2, y + h + 2.3, .7), S)
    for s in (1, -1): p.box((s * w * .13 - .8, y + h - 1.2, t / 2 - .1), (s * w * .13 + .8, y + h + .15, t / 2 + .4), M_BRASS)


def _sticker(kind):
    """Travel label."""
    def art(d, w, h):
        if kind == 'ship':
            d.rectangle((0, 0, w - 1, h - 1), hx('f6ead0')); d.rectangle((1, 1, w - 2, h // 2), hx('7fb4d8')); d.rectangle((1, h // 2 + 1, w - 2, h - 2), hx('24608c'))
            d.rectangle((3, h // 2 - 1, w - 4, h // 2 + 1), hx('1d1a22')); d.rectangle((4, h // 2 - 3, w - 6, h // 2 - 2), hx('fffaf0'))
            d.point((w // 2, h // 2 - 4), hx('b9252f')); d.point((w // 2 - 2, h // 2 - 4), hx('b9252f'))
        elif kind == 'palm':
            d.ellipse((0, 0, w - 1, h - 1), fill=hx('f3b21c')); d.ellipse((1, 1, w - 2, h - 2), fill=hx('f08430'))
            d.line((w // 2, h // 2, w // 2 - 1, h - 3), fill=hx('4a2414'))
            [d.point((w // 2 + u, h // 2 + v), hx('12371f')) for u, v in ((-3, 0), (-2, -1), (-1, -1), (0, -2), (1, -1), (2, -1), (3, 0), (-1, 0), (1, 0))]
        else:
            d.polygon((w // 2, 0, w - 1, h // 2, w // 2, h - 1, 0, h // 2), fill=hx('f6ead0'))
            d.polygon((w // 2, 2, w - 3, h // 2, w // 2, h - 3, 2, h // 2), fill=hx('b03c3c')); d.line((w // 2 - 2, h // 2, w // 2 + 2, h // 2), fill=hx('f6ead0'))
    return art


@prop('suitcase', 0.6)
def suitcase(p):
    """Leather travelling case with straps, brass corners and hotel labels. 20 wide, 8 deep, 17 high; stands upright."""
    _case(p, 20, 14, 7, LEATH); p.plane('z', 3.62, (-1.6, 5.4), (3, 9), _sticker('ship'), back=False, d=4)
    p.plane('z', 3.63, (-3.6, 2), (-.2, 5.4), _sticker('palm'), back=False, d=4); p.plane('z', 3.62, (1.2, 1.6), (4, 4.6), _sticker('x'), back=False, d=4)
    p.plane('z', -3.62, (-2.4, 5), (2, 9), _sticker('palm'), d=4)


@prop('trunk_stack', 0.8)
def trunk_stack(p):
    """Travelling trunks piled up: domed steamer trunk, flat trunk, small case and hat box. 24 wide, 14 deep, 27 high."""
    C = flat('1c3a3a 2c5a56 47807a 74aca0 aed6c6', mottle=.2, bev=.8); W = W_OAK
    p.box((-11, 0, -6.4), (11, 8, 6.4), C); p.box((-11, 8, -6.4), (11, 9.6, 6.4), C); p.box((-11, 9.6, -5.2), (11, 11, 5.2), C)
    p.box((-11.2, 7.6, -6.6), (11.2, 8.4, 6.6), M_OLDBRASS)
    for x in (-10.6, -4, 4, 10.6): p.box((x - .8, -.1, -6.8), (x + .8, 9.8, 6.8), W); p.box((x - .8, 9.6, -5.6), (x + .8, 11.4, 5.6), W)
    p.box((-11.4, 0, -6.9), (11.4, 1.4, 6.9), M_OLDBRASS); p.box((-1.4, 5.8, 6.4), (1.4, 9.2, 7.2), M_BRASS); p.box((-.3, 6.4, 7.2), (.3, 7.4, 7.35), flat('0b0c10 15171c'))
    for s in (1, -1):
        p.box((s * 11.2, 4.6, -2), (s * 12, 5.6, 2), leather(LEATH)); p.box((s * 11, 3.8, -2.6), (s * 11.7, 6.2, -1.6), M_BRASS)
        p.box((s * 11, 3.8, 1.6), (s * 11.7, 6.2, 2.6), M_BRASS)
    p.plane('z', 6.55, (5.2, 2.6), (9.4, 6), _sticker('ship'), back=False, d=4); p.plane('z', 6.55, (-9.2, 2.2), (-5.4, 6), _sticker('x'), back=False, d=4)
    with p.at(.8, 11.4, -.2, 'y', 0):
        L = leather(LRED, 'eb9a84'); p.box((-8.4, 0, -4.8), (8.4, 6.6, 4.8), L); p.box((-8.7, 4.4, -5.1), (8.7, 5, 5.1), M_BRASS)
        for x in (-5, 5): p.box((x - .8, -.05, -5.15), (x + .8, 6.9, 5.15), leather(LEATH)); p.box((x - 1, 2.4, 5.1), (x + 1, 4.2, 5.5), M_BRASS)
        for sx in (1, -1):
            for sz in (1, -1): p.box((sx * 7, -.1, sz * 3.4), (sx * 8.6, 1.6, sz * 5), M_BRASS); p.box((sx * 7, 5.2, sz * 3.4), (sx * 8.6, 6.75, sz * 5), M_BRASS)
        p.plane('z', 4.92, (-2.6, .8), (2, 4), _sticker('palm'), back=False, d=4)
    H = Mat(['8a5c74 c08aa0 e8b8c4 fbdcdc fff4f0', PLUM], lambda c: (.6, ((c.i + c.oi) % 6 < 2).astype(int) if abs(c.n[1]) < .5 else 0), bev=.8)
    p.rod('y', (-3, 0), 18.3, 24, 4.6, H); p.rod('y', (-3, 0), 24, 25.8, 5, flat(PLUM, base=.5)); p.box((-3.6, 25.8, -4.6), (-2.4, 26.1, 4.6), flat(ROSE, base=.65))
    p.box((-5, 26, -.9), (-1, 27.2, .9), flat(ROSE, base=.65))
    with p.at(6.2, 18.3, 0, 'y', -22.5): _case(p, 9, 6, 3.6, NAVY, None, LBLACK, True)


@prop('suitcase_gypsy', 0.6)
def suitcase_gypsy(p):
    """Melquiades' patched suitcase, thrown open: star map in the lid, flasks, a false set of teeth in its glass, a lens, a rolled map and coins. 20 wide, 20 deep, 17 high; opens to the south."""
    L = leather('2a1a14 4a3022 705038 987450 c49c70', 'e0c090'); V = cloth('1c0a30 34165a 54288a 7c48b4 ac7edc', 'x', 4, .16, .5)
    p.box((-10, 0, -6), (10, 1, 6.6), L)
    for s in (1, -1): p.box((s * 9, 1, -6), (s * 10, 5.6, 6.6), L); p.box((-9, 1, (5.6, -6)[s < 0]), (9, 5.6, (6.6, -5)[s < 0]), L)
    p.box((-9, 1, -5), (9, 2.4, 5.6), V)
    for sx in (1, -1):
        p.box((sx * 8.4, -.1, 5.2), (sx * 10.2, 1.8, 6.8), M_OLDBRASS); p.box((sx * 8.4, 4, 5.2), (sx * 10.2, 5.75, 6.8), M_OLDBRASS)
        p.box((sx * 5 - .9, -.1, 6.4), (sx * 5 + .9, 4.4, 7), leather(LEATH)); p.box((sx * 5 - 1.1, 3.6, 6.6), (sx * 5 + 1.1, 5.4, 7.2), M_OLDBRASS)
    p.box((-2.6, 3.4, 7), (2.6, 4.4, 8.2), leather(LEATH)); p.box((-3.2, 3.2, 6.6), (-2.2, 4.6, 8), M_OLDBRASS); p.box((2.2, 3.2, 6.6), (3.2, 4.6, 8), M_OLDBRASS)
    p.box((-9.2, 1.4, 6.6), (-6.4, 4, 6.75), cloth(RED, 'y', 2, .1)); p.box((1, .4, 6.6), (3.6, 2.8, 6.75), cloth('17555a 26807f 45aca0', 'x', 2, .1))
    def stars(d, w, h):
        d.rectangle((0, 0, w, h), hx('1a1c4c')); r = np.random.default_rng(8); g, b = hx('f0c95c'), hx('8cb4ea')
        def draw(gr, k):
            C, D, H = w * k / 2, h * k / 2, h * k
            for q in (.44, .31, .18): gr.ellipse((C - H * q, D - H * q, C + H * q, D + H * q), outline=hx('a0701f'), width=int(k))
            for t in range(8):
                gr.line((C + math.cos(t * .785) * H * .1, D + math.sin(t * .785) * H * .1, C + math.cos(t * .785) * H * (.5 if t % 2 else .47), D + math.sin(t * .785) * H * (.5 if t % 2 else .47)), fill=hx('4a4474'), width=int(k * .8))
            gr.ellipse((C - H * .09, D - H * .09, C + H * .09, D + H * .09), fill=g)
            for a, q, c in ((.6, .44, 'e0583a'), (2.5, .31, '8cb4ea'), (4.4, .44, 'a8f0b0'), (5.6, .18, 'ffb0bc'), (3.5, .44, 'fff3a0')):
                x, y = C + math.cos(a) * H * q, D + math.sin(a) * H * q; gr.ellipse((x - k * 1.5, y - k * 1.5, x + k * 1.5, y + k * 1.5), fill=hx(c))
        blend(d, soft(w, h, draw, 4, 2))
        P = [(4, 5), (9, 10), (7, 16), (12, 21), (4, 24)]; d.line(P, fill=hx('4a5a9c')); [d.point(q, hx('ffffff')) for q in P]
        P = [(w - 5, 4), (w - 10, 9), (w - 6, 15), (w - 9, 23)]; d.line(P, fill=hx('4a5a9c')); [d.point(q, hx('ffffff')) for q in P]
        for _ in range(40): d.point((int(r.integers(1, w - 1)), int(r.integers(1, h - 1))), (b, g, hx('ffffff'))[int(r.integers(0, 3))])
        d.rectangle((0, 0, w - 1, h - 1), outline=g)
    with p.at(0, 5.6, -6, 'x', -22.5):
        p.box((-10, 0, -1), (10, 11.6, 0), L); p.box((-10, 0, 0), (-9, 11.6, 2), L); p.box((9, 0, 0), (10, 11.6, 2), L); p.box((-9, 10.6, 0), (9, 11.6, 2), L)
        p.box((-9, 0, 0), (9, 10.6, .3), V, art={'south': stars}, d=3)
        p.box((-7.6, 4, -1.15), (-3.6, 8, -1), cloth('8a5a14 c48a1c edba28', 'y', 2, .1)); p.box((2, 2, -1.15), (6.4, 5.4, -1), cloth(LGREEN, 'x', 2, .1))
        for sx in (1, -1): p.box((sx * 8.4, 10, -1.2), (sx * 10.2, 11.8, .6), M_OLDBRASS)
    # contents
    with p.at(-6.2, 2.4, 2.4):
        p.rod('y', (0, 0), 0, 3.4, 1.9, liquid('5a94b8 8cc4dc c4e8f2', 150), 8); p.ring('y', (0, 0), 2.2, .35, 0, 4.8, glass(GLASSW))
        p.box((-1.1, .6, -.7), (1.1, 1.3, .9), flat(ROSE)); p.box((-1, 1.3, .3), (1, 1.8, .9), flat('f1e4c8 ffffff')); p.box((-1.1, 2.3, -.7), (1.1, 3, .9), flat(ROSE))
        p.box((-1, 1.9, .3), (1, 2.4, .9), flat('f1e4c8 ffffff'))
    p.cube(-1.6, 2.4, 3, 2.4, 3.6, 2.4, liquid('1c5a4a 2c9470 5cd09a b8ffd0'), light=5); p.cube(-1.6, 6, 3, 1.2, 1.4, 1.2, glass(GLASSG, 120, 220, 170))
    p.cube(-1.6, 7.4, 3, 1, .9, 1, CORK)
    with p.at(4.6, 3.4, 1, 'y', 22.5):
        p.rod('x', (0, -2.6), -4.6, 4.6, 1.3, VPAPER, 2); p.rod('x', (0, -2.6), -.6, .6, 1.5, flat(VELVET), 2); p.rod('x', (.2, .2), -4, 4.2, 1.1, paper(PAPER), 2)
    p.box((1.4, 2.4, 3), (5.6, 4.2, 5.4), leather(LGREEN)); p.box((1.7, 2.7, 3.1), (5.8, 3.9, 5.5), pages()); p.box((6.6, 2.4, 3.6), (8.2, 2.9, 5.2), M_GOLD)
    p.box((7, 2.9, 3.9), (8.5, 3.3, 5.4), M_GOLD)
    p.box((-5.6, 2.4, -3.6), (-1.4, 4.6, -.6), M_COPPER); p.ring('z', (-6.8, 6.4), 2.1, .5, -3.4, -2.8, M_BRASS)
    p.plane('z', -3.1, (-8.4, 4.8), (-5.2, 8), lambda d, w, h: [d.point((x, y), hx('c4ecf0', 120 if (x + y) % 5 else 230)) for x in range(w) for y in range(h) if math.hypot(x - w / 2 + .5, y - h / 2 + .5) < w / 2])
    p.box((-7.1, 2.4, -3.4), (-6.5, 4.4, -2.8), W_EBONY)


# ------------------------------------------------------------------ standing them in the world, and writing the pack
# extent of each model around the display position, in units of 1/16 block at scale 1: x0, y0, z0, x1, y1, z1
BOUNDS = {
    'goldfish': (-10.6, -6.2, -2.8, 12.3, 6.2, 2.8), 'goldfish_unfinished': (-13, -6, -9.1, 18.3, 6, 12), 'ice_block': (-17, -12.6, -14, 17, 12.6, 14),
    'magnet_ingots': (-12.4, -8.5, -10, 16, 8.5, 9.2), 'telescope': (-9.7, -15.3, -12.4, 9.7, 15.3, 13.6), 'magnifying_glass': (-12.2, -12, -5, 12.2, 12, 5),
    'alembic': (-11.4, -10.2, -6.8, 12.6, 10.2, 6.8), 'retort_stand': (-9.4, -11.4, -5, 13.2, 11.4, 5), 'astrolabe': (-11, -12.1, -4, 11, 12.1, 4),
    'sextant': (-13.9, -11.1, -3.4, 13.9, 11.1, 4.3), 'compass_box': (-8.2, -8.3, -13, 8.2, 8.3, 8.6), 'water_pipe': (-9.6, -12.9, -9.7, 11, 12.9, 9.6),
    'parchments': (-13.4, -4.4, -9.9, 13.4, 4.4, 11.8), 'book_stack': (-8.5, -7.5, -8, 9.5, 7.5, 7.7), 'daguerreotype_camera': (-9.9, -15.3, -10.9, 9.9, 15.3, 11.4),
    'pianola': (-12.5, -14.2, -5.4, 12.5, 14.2, 6), 'pianola_open_guts': (-12.5, -10.9, -5.4, 12.5, 10.9, 12.5), 'piano_roll': (-12.4, -3, -7.8, 16.5, 3, 9.8),
    'music_box': (-9.2, -8.2, -10.6, 10.9, 8.2, 5.9), 'toy_ballerina': (-6.8, -14.4, -6.8, 7.4, 14.4, 6.8), 'toy_monkey_drum': (-6.7, -11.1, -5.9, 6.7, 11.1, 11.5),
    'toy_bear_clock': (-8.2, -11.1, -7.2, 8.2, 11.1, 7.5), 'wall_clock': (-5.8, -15.8, -2.4, 5.8, 15.8, 2.5), 'cuckoo_clock': (-8.9, -14.8, -3.2, 8.9, 14.8, 6.9),
    'tower_clock_face': (-24, -24, -1.5, 24, 24, 1.5), 'bird_cage_small': (-6.5, -8.1, -5.5, 6.5, 8.1, 5.6), 'bird_cage_tall': (-7.8, -14.7, -7.8, 7.8, 14.7, 7.8),
    'macaw_perch': (-10.2, -15, -5.4, 10.2, 15, 5.4), 'wicker_rocking_chair': (-8.2, -12.6, -12.6, 8.2, 12.6, 10), 'bentwood_chair': (-6.5, -13.7, -6.5, 6.5, 13.7, 6.5),
    'sewing_machine': (-12.4, -14.3, -7, 12.4, 14.3, 6.8), 'embroidery_frame': (-11.6, -9.8, -6.6, 11.6, 9.8, 6.6), 'shroud_frame': (-15, -15.3, -5.4, 15, 15.3, 8.8),
    'gramophone': (-8.8, -12.5, -8.7, 10.4, 12.5, 6.7), 'ceiling_fan': (-23, -9.2, -23, 23, 9.2, 23), 'typewriter': (-10.8, -8.5, -9.9, 10.8, 8.5, 7.6),
    'chamberpot': (-6.7, -4.5, -6.7, 8.8, 4.5, 6.7), 'chamberpot_gold': (-8.6, -5.3, -6.9, 8.6, 5.3, 7.1), 'chamberpot_stack': (-12, -8.9, -6.4, 11.4, 8.9, 8.2),
    'oil_lamp': (-4.6, -13, -4.6, 5, 13, 4.6), 'coffee_pot': (-10, -7.7, -5.2, 7.6, 7.7, 5.2), 'coffee_cup': (-6.4, -3.5, -6.4, 6.4, 3.5, 7.7),
    'soup_tureen': (-9.2, -8.3, -8.6, 9.2, 8.3, 8.6), 'plate_setting': (-13.6, -4.4, -9.8, 11.6, 4.4, 6.8), 'candy_animals_tray': (-12.4, -4.2, -8.4, 12.4, 4.2, 8.4),
    'bread_basket': (-12.2, -5.5, -7.6, 13.7, 5.5, 7.8), 'banana_bunch': (-10.9, -2.5, -7.4, 10.9, 2.5, 5.9), 'banana_stem': (-10.3, -23.1, -10.3, 10.3, 23.1, 10.3),
    'mango_basket': (-9.1, -7, -8.9, 8.9, 7, 8.9), 'fish_string': (-12, -11.7, -1.1, 12.2, 11.7, 1.1), 'suitcase': (-10.2, -8.3, -3.9, 10.2, 8.3, 4.3),
    'trunk_stack': (-12, -13.7, -6.9, 12, 13.7, 7.3), 'suitcase_gypsy': (-10.2, -8.6, -11.6, 10.2, 8.6, 8.2),
}


def put(c, x, y, z, name, yaw=0, scale=None, pitch=0, extra='{}', on='floor'):
    """Puts prop `name` on canvas c (world or frame) so that it touches something; same order of arguments as props_b.put.
    on='floor': its lowest point stands at height y, its middle over (x, z); on='ceiling': its highest point hangs at height y;
    on='wall': its back touches the wall plane at (x, z) and y is its middle; on='middle': no shift.
    yaw is the way the front looks: 0 south, 90 west, 180 north, 270 east. scale: the usual one of the prop unless given."""
    s = scale or ALL[name][1]; b = BOUNDS[name]
    if on == 'floor': y -= b[1] / 16 * s
    if on == 'ceiling': y -= b[4] / 16 * s
    if on == 'wall': d = -b[2] / 16 * s + .005; x -= math.sin(math.radians(yaw)) * d; z += math.cos(math.radians(yaw)) * d
    c.prop(x, y, z, name, s, yaw, pitch, extra)


def build(names=None):
    """Writes models, item definitions and textures of all props (or of the given ids) into the resource pack; returns {id: facts}."""
    out = {}
    for n in names or ALL:
        fn, scale, d, k = ALL[n]; p = Prop(n, d, **k); fn(p); lo, hi = p.write(); m = np.array([0, (lo[1] + hi[1]) / 2, 0])
        out[n] = dict(scale=scale, bounds=[round(float(q), 1) for q in (*(lo - m), *(hi - m))], boxes=p.count, elements=p.elements, pages=p.pages)
    return out
