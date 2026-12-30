"""Smooth bodies for the founding village: models made of small flat facets that may lean any way (allowed since 1.21.11).
Egg stones, stones split for the canal, wet linen lying over them, hammocks, a draped net, sheets.

Modelling space: 16 units = 1 metre, origin = the point where the display stands, front to the south.  Every facet carries its own piece of
picture, painted by a function of its place in space, so patterns run on from facet to facet.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import rp
from .props_a import h3, vn

PAGE = 128
MESH = {}


def mesh(name, px=2, k=1.):
    """px: texels per unit; k: size in the model file (big pieces are written smaller and shown 1/k times as large)."""
    def dec(fn): MESH[name] = (fn, px, k); return fn
    return dec


def build(names=None):
    for n in names or MESH: fn, px, *k = MESH[n]; m = Mesh(n, px, *k); fn(m); m.write()


def _unit(v): return v / max(np.linalg.norm(v), 1e-9)


class Mesh:
    """Facets with pictures.  shade(P, N, u, v) gets arrays (points, normal, parameters) and returns RGBA 0..255."""
    def __init__(self, name, px=2, k=1.): self.name, self.px, self.k, self.q = name, px, k, []

    def facet(self, c, U, V, shade, two=True, uv=(0, 1, 0, 1), light=None, only=None):
        """One flat piece: middle c, picture's right edge vector U, picture's down edge vector V (made square to U)."""
        c, U, V = (np.asarray(a, float) for a in (c, U, V)); n = _unit(np.cross(U, -V)); x = _unit(U); y = np.cross(n, x); w, h = np.linalg.norm(U), max(abs(V @ y), .02)
        if only is not None:                                                    # room for the whole cell, however skewed, and half a texel round it
            q = np.array([((k - c) @ x, (k - c) @ y) for k in only]); lo, hi = q.min(0) - .6 / self.px, q.max(0) + .6 / self.px; c = c + x * (lo[0] + hi[0]) / 2 + y * (lo[1] + hi[1]) / 2; W, H = hi - lo
            a, b = (uv[0] + uv[1]) / 2, (uv[2] + uv[3]) / 2; uv = (a + (uv[0] - a) * W / w, a + (uv[1] - a) * W / w, b + (uv[2] - b) * H / h, b + (uv[3] - b) * H / h); w, h = W, H
        tw, th = max(1, round(w * self.px)), max(1, round(h * self.px)); i, j = np.meshgrid((np.arange(tw) + .5) / tw, (np.arange(th) + .5) / th)
        P = c + (i[..., None] - .5) * w * x + (.5 - j[..., None]) * h * y
        im = np.asarray(shade(P, n, uv[0] + (uv[1] - uv[0]) * i, uv[2] + (uv[3] - uv[2]) * j), float)
        if n[1] > max(abs(n[0]), abs(n[2])) and not self.name.startswith(('vil_egg', 'vil_pebble')): im = im * np.array([1, 1, 1, 0]) * (1 - (.28 if n[1] > .7 else .14) * min((1 - n[1]) / .35, 1)) + im * np.array([0, 0, 0, 1])     # the game lights a facet like the nearest of six sides: ease the step from top to flank
        if only is not None:                                                    # cut to the four-cornered cell it stands for, a texel over
            q = [((k - c) @ x, (k - c) @ y) for k in only]; a, b = (i - .5) * w, (.5 - j) * h; e = .7 / self.px; ar = sum(q[k][0] * q[(k + 1) % 4][1] - q[(k + 1) % 4][0] * q[k][1] for k in range(4)); g = 1 if ar > 0 else -1
            for k in range(4):
                (x0, y0), (x1, y1) = q[k], q[(k + 1) % 4]; l = math.hypot(x1 - x0, y1 - y0)
                if l > .05: im[..., 3] = np.where(g * ((x1 - x0) * (b - y0) - (y1 - y0) * (a - x0)) / l < -e, 0, im[..., 3])
        im = np.clip(im, 0, 255).astype(np.uint8)
        if im[..., 3].max() == 0: return
        self.q.append((c, np.stack([x, y, n], 1), w, h, im, two, light))

    def surface(self, f, us, vs, shade, two=True, light=None):
        """Skin over the points f(u, v): one facet per cell of the grid us x vs."""
        P = [[np.asarray(f(u, v), float) for v in vs] for u in us]
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                a, b, c, d = P[i][j], P[i + 1][j], P[i][j + 1], P[i + 1][j + 1]; U = ((b + d) - (a + c)) / 2; V = ((c + d) - (a + b)) / 2
                if np.linalg.norm(np.cross(U, V)) < 1e-6: continue
                wu = max(np.linalg.norm(b - a), np.linalg.norm(d - c)); x = _unit(U); V = V - (V @ x) * x
                self.facet((a + b + c + d) / 4, x * wu, V, shade, two, (us[i], us[i + 1], vs[j], vs[j + 1]), light, (a, b, d, c))

    def tube(self, pts, r, shade, n=5, light=None):
        """Round cord through points."""
        pts = [np.asarray(p, float) for p in pts]
        for a, b in zip(pts, pts[1:]):
            t = _unit(b - a); s = _unit(np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0))); q = np.cross(t, s)
            for k in range(n):
                g = (k + .5) * 2 * math.pi / n; o = s * math.cos(g) + q * math.sin(g); e = -s * math.sin(g) + q * math.cos(g)
                self.facet((a + b) / 2 + o * r, (b - a) * 1.04, np.cross(t, o) * (2 * r * math.tan(math.pi / n) * 1.04) * (1 if np.cross(b - a, -np.cross(t, o)) @ o > 0 else -1), shade, False, light=light)

    def block(self, a, b, shade, light=None):
        """Upright box, six facets."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); c = (a + b) / 2; d = b - a; X, Y, Z = np.eye(3)
        for n, U, V, s in ((Z, X, -Y, d[2]), (-Z, -X, -Y, d[2]), (X, -Z, -Y, d[0]), (-X, Z, -Y, d[0]), (Y, X, Z, d[1]), (-Y, X, -Z, d[1])):
            self.facet(c + n * s / 2, U * abs(U @ d), V * abs(V @ d), shade, False, light=light)

    def move(self, d): self.q = [(c + np.asarray(d, float), *r) for c, *r in self.q]

    def write(self):
        order = sorted(range(len(self.q)), key=lambda i: (-self.q[i][4].shape[0], -self.q[i][4].shape[1])); pages, pos = [], {}; x = y = rh = PAGE
        for i in order:                                                     # rows, tallest first
            im = self.q[i][4]; h, w = im.shape[:2]
            if x + w > PAGE: x, y = 0, y + rh; rh = h
            if y + h > PAGE: pages.append(np.zeros((PAGE, PAGE, 4), np.uint8)); x = y = 0; rh = h
            pages[-1][y:y + h, x:x + w] = im; pos[i] = (len(pages) - 1, x, y, w, h); x += w
        for k, pg in enumerate(pages):
            m = pg[..., 3] > 0
            if m.any() and not m.all(): pg[~m, :3] = np.round(pg[m][:, :3].mean(0))                                          # no dark fringe when the picture shrinks in the distance
            rp.texture(f'item/{self.name}_{k}', pg)
        r4 = lambda v: [round(float(a), 4) for a in v]; el = []; k = 16 / PAGE
        for i, (c, R, w, h, im, two, light) in enumerate(self.q):
            g, x, y, tw, th = pos[i]; uv = [x * k, y * k, (x + tw) * k, (y + th) * k]; o = c * self.k + 8; w, h = w * self.k, h * self.k
            e = {'from': r4((o[0] - w / 2, o[1] - h / 2, o[2] - .03 * two)), 'to': r4((o[0] + w / 2, o[1] + h / 2, o[2])), 'faces': {'south': {'uv': uv, 'texture': f'#{g}'}}}
            if two: e['faces']['north'] = {'uv': [uv[2], uv[1], uv[0], uv[3]], 'texture': f'#{g}'}
            b = math.asin(max(-1, min(1, -R[2, 0]))); a, t = math.atan2(R[2, 1], R[2, 2]), math.atan2(R[1, 0], R[0, 0])             # R = Rz(t) Ry(b) Rx(a), the order of the client
            if abs(R[2, 0]) > .99999: a, t = math.atan2(-R[0, 1] * math.copysign(1, R[2, 0]), R[1, 1]), 0.
            q = [round(math.degrees(v), 3) for v in (a, b, t)]
            if any(q): e['rotation'] = {'origin': r4(o), 'x': q[0], 'y': q[1], 'z': q[2]}
            if light: e['light_emission'] = light
            el.append(e)
        rp.model(self.name, el, {str(g): f'item/{self.name}_{g}' for g in range(len(pages))}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
        self.pages = len(pages); return len(el)


# ------------------------------------------------------------------ the white stones
A, B = 20., 20.                                  # half length and half height of the unit egg in units; displays stretch it to size


def _egg(u, v):
    """Unit egg, long along x, one end blunter: u goes round the upright axis 0..1, v from the top to the bottom 0..1."""
    t, g = math.pi * v, 2 * math.pi * u; x, y, z = math.sin(t) * math.cos(g), math.cos(t), math.sin(t) * math.sin(g); k = 1 - .15 * x
    return np.array([x * A, y * k * B, z * k * B])


def _white(P, N, *_):
    """Polished river stone: white above, blue-grey towards the foot, softly clouded, now and then a vein."""
    p = P / 20.; x, y, z = p[..., 0], p[..., 1], p[..., 2]
    l = 246 - 26 * np.clip(-y - .1, 0, 1) - 13 * (vn(x * 1.7 + 9, y * 2.6 + 9, z * 1.7 + 9, 11) - .5) - 6 * (vn(P[..., 0] / 2.2 + 50, P[..., 1] / 2.2 + 50, P[..., 2] / 2.2 + 50, 4) - .5)
    if N[1] > .7: l = l * (1.16 - .2 * (1 - np.clip(y / .75, 0, 1)) - .16)                                                     # lit from above: brightest on the crown, on the shoulder nearly as dark as the flank
    w = np.abs(vn(x * 1.3 + 4 + y * .7, y * 1.6 + 7, z * 1.3 + 3, 21) - .5); vein = np.clip(1 - w / .022, 0, 1) * 13
    return np.stack([l - vein * 1.2 - 8 * np.clip(-y, 0, 1), l - vein - 4 * np.clip(-y, 0, 1), l + 4 - vein * .6, np.full(l.shape, 255.)], -1)


def _skin(m, shade, nu=16, nv=9):
    """Every ring has the same number of facets, so that their corners meet. Round against the clock, or the facets would face inwards."""
    m.surface(_egg, [1 - i / nu for i in range(nu + 1)], [i / nv for i in range(nv + 1)], shade, False)


@mesh('vil_egg', 2)
def egg(m): _skin(m, _white)


@mesh('vil_pebble', 1.5, .8)
def pebble(m): _skin(m, _white, nu=9, nv=5)


def _cut(P): return P @ _unit(np.array([.42, .9, .12])) + 1.6 * (vn(P[..., 0] / 5 + 9, P[..., 1] / 5 + 9, P[..., 2] / 5 + 9, 5) - .5)


def _inside(P, N, *_):
    """Broken face: sugar-white crystals, a faint grey ring or two."""
    p = P / 20.; d = np.sqrt((p[..., 0] / 1.05) ** 2 + (p[..., 2]) ** 2) + .1 * (vn(p[..., 0] * 3 + 5, p[..., 2] * 3 + 5, 0, 7) - .5)
    ring = (np.sin(d * 17) > .8) * 9 + 12 * np.clip(d - .75, 0, 1); chip = vn(p[..., 0] * 3.5 + 70, p[..., 2] * 3.5 + 70, 0, 5); g = vn(p[..., 0] * 9 + 30, p[..., 1] * 9 + 30, p[..., 2] * 9 + 30, 9); l = 222 - ring + 20 * (g > .7) - 22 * (g < .24) + 26 * (chip - .5)
    return np.stack([l - 4, l - 1, l + 6, np.full(l.shape, 255.)], -1)


@mesh('vil_egg_split', 2)
def egg_split(m):
    """The part that stayed: egg cut by a leaning, uneven plane; drill holes and two wedges along the break."""
    H = 7.
    _skin(m, lambda P, N, *q: np.concatenate([_white(P, N)[..., :3] - 24 * (np.abs(_cut(P) - H) < .9)[..., None], ((_cut(P) < H) * 255.)[..., None]], -1), nu=18, nv=14)
    n = _unit(np.array([.42, .9, .12])); a = _unit(np.cross(n, (0, 0, 1))); b = np.cross(a, n)
    def alive(P): q = P / 20.; x = np.clip(q[..., 0], -1, 1); return q[..., 1] ** 2 + q[..., 2] ** 2 < (1 - x * x) * (1 - .15 * x) ** 2
    def f(u, v): p = n * H + a * u + b * v; return p + n * 2.6 * (float(vn(u / 4 + 20, v / 4 + 20, 0, 3)) - .5)
    g = np.linspace(-23, 23, 13); m.surface(f, g, g[::-1], lambda P, N, *q: np.concatenate([_inside(P, N)[..., :3], (alive(P) * 255.)[..., None]], -1), True)
    for t in (-9, -3.5, 3, 8.5): p = n * (H + .6) + a * t * 1.1 - b * (13.4 - abs(t) * .35); m.block(p - (.7, 2.2, .7), p + (.7, 1.4, .7), lambda P, N, *q: np.stack([np.full(P.shape[:2], v) for v in (74., 66., 60., 255.)], -1))


@mesh('vil_egg_cap', 2)
def egg_cap(m):
    """What came off: a bowl of stone lying on its back, broken face up."""
    n = _unit(np.array([.42, .9, .12])); H = 9.
    x = _unit(np.cross(n, (0, 0, 1))); R = np.stack([x, -n, np.cross(x, -n)])                                               # broken face looks up
    k = Mesh('tmp', m.px); _skin(k, lambda P, N, *q: np.concatenate([_white(P, N)[..., :3] - 30, ((_cut(P) > H) * 255.)[..., None]], -1), nu=16, nv=14)
    def alive(P): q = P / 20.; a = np.clip(q[..., 0], -1, 1); return q[..., 1] ** 2 + q[..., 2] ** 2 < (1 - a * a) * (1 - .15 * a) ** 2
    a = x; b = np.cross(a, n); f = lambda u, v: n * H + a * u + b * v - n * 2.2 * float(vn(u / 4 + 40, v / 4 + 40, 0, 6))
    g = np.linspace(-21, 21, 11); k.surface(f, g, g[::-1], lambda P, N, *q: np.concatenate([_inside(P, N)[..., :3], (alive(P) * 255.)[..., None]], -1), True)
    o = n * 20
    for c, Q, w, h, im, two, light in k.q: m.q.append((R @ (c - o), R @ Q, w, h, im, two, light))


@mesh('vil_egg_cracked', 2)
def egg_cracked(m):
    """The biggest one.  Weeks of work have given it a crack."""
    def sh(P, N, *q):
        c = _white(P, N); y = P[..., 1]; x = P[..., 0]; z = P[..., 2]; w = 4.2 * np.sin(y * .42) + 2.6 * np.sin(y * .95 + 1) + 1.4 * np.sin(y * 2.1); d = np.abs(z - w * .7 + 1); f = (x < 0) & (y > -11)
        dark = f & (d < .85 * np.clip(1.25 - np.abs(y - 3) / 16, .25, 1)); d2 = np.abs(z - (y - 4) * .8 - 2.4); dark |= f & (y > 4) & (y < 15) & (d2 < .42); d3 = np.abs(z + (y + 1) * .7 + 1); dark |= f & (y < -1) & (y > -9) & (d3 < .4)
        c[..., :3] = np.where(dark[..., None], (46, 44, 52), np.where((f & (d < 1.7))[..., None], c[..., :3] - 26, c[..., :3])); return c
    _skin(m, sh, nu=18, nv=12)


def _linen(cols, stripe=0):
    """Wet cloth over the top of an egg: lies on it, runs out in folds and a wavy hem."""
    cols = [np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) for h in cols]
    def sh(P, N, u, v):
        g = np.arctan2(P[..., 2], P[..., 0]); r = np.hypot(P[..., 0] / 1.15, P[..., 2]); hem = 12.6 + 1.5 * np.sin(g * 5 + 1) + 1.1 * np.sin(g * 3)
        f = .5 + .5 * np.sin(g * 11 + r * .1); l = np.clip((r - 5) / 9, 0, 1) * f * 34 + 10 * (np.floor(P[..., 0] * 2) + np.floor(P[..., 2] * 2)) % 2 * 3
        c = np.where((stripe > 0) & (np.floor((P[..., 0] + 40) / 3.1) % 3 < 1), 1, 0)[..., None]; q = cols[0] * (1 - c) + cols[-1] * c
        return np.concatenate([q - l[..., None] - 22 * (np.abs(r - hem + .7) < .35)[..., None], ((r < hem) * 255.)[..., None]], -1)
    return sh


for _n_, _c, _s in (('red', ('c23a34', 'f0dcc0'), 1), ('white', ('f4f2ea',), 0), ('blue', ('5d8fc4', 'e8eef2'), 1), ('yellow', ('e6b93c', 'b8482e'), 1)):
    def _f(m, sh=_linen(_c, _s)):
        def top(u, v):
            x, z = u, v; k = 1 - .15 * x / A; y = math.sqrt(max(1 - (x / A) ** 2 - (z / k / B) ** 2, 0)) * k * B; return np.array([x, y + .55 + .25 * math.sin(x * .9 + z * .5), z])
        g = np.linspace(-15.4, 15.4, 12); m.surface(top, g, g[::-1] * .96, sh, True)
    MESH[f'vil_linen_{_n_}'] = (_f, 2)


# ------------------------------------------------------------------ cloth and cord
ROPE = np.array([196, 162, 104.])


def rope(P, N, u, v):
    q = np.floor((P @ np.array([1., 1.3, .7])) * 1.1) % 2; l = 1 - .22 * q; return np.concatenate([ROPE * l[..., None], np.full(P.shape[:2] + (1,), 255.)], -1)


def _rgb(*hx): return [np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) for h in hx]


def child_hammock(m, seq, cols, hair, foot, sag=10.5):
    """Hammock with a sleeping child: cloth hangs in one curve, wraps the child, tassels at the rim.  42 units between the rings, rings at y 18."""
    cols = _rgb(*cols); L = 15.
    y0 = lambda s: 14.5 - sag * (1 - (s / L) ** 2) ** .9 if abs(s) < L else 14.5
    wd = lambda s: 1.1 + 5.6 * max(1 - (s / L) ** 2, 0) ** .55
    def f(u, v): return np.array([u, y0(u) + (v ** 2) * (2.2 + 3.4 * max(1 - (u / L) ** 2, 0)), v * wd(u)])
    def sh(P, N, u, v):
        k = np.array([int(seq[int(i) % len(seq)]) for i in np.floor((v.ravel() + 1) / 2 * 17)]).reshape(v.shape); c = np.stack(cols)[k]; fold = .86 + .14 * np.sin(v * 17 + u * .25); w = 1 - .1 * ((np.floor(P[..., 0] * 2) + np.floor(P[..., 2] * 2)) % 2)
        return np.concatenate([c * (fold * w)[..., None], np.full(v.shape + (1,), 255.)], -1)
    m.surface(f, np.linspace(-L, L, 13), np.linspace(1, -1, 8), sh, True)
    for s in (1, -1):
        for v in (-1, -.5, 0, .5, 1): p = f(s * L * .97, v); m.tube([p, (s * 21, 18, 0)], .22, rope, 3)
        m.tube([(s * 20.6, 17.9, 0), (s * 22, 18.4, 0)], .5, rope, 4)
    for i in range(11):                                                      # tassels
        u = -11 + i * 2.2
        for v in (1, -1): p = f(u, v); m.facet(p + (0, -1.1, v * .25), (1.1, 0, 0), (0, -2.6, 0), lambda P, N, a, b, q=i: np.concatenate([np.broadcast_to(cols[q % len(cols)], a.shape + (3,)) * (.8 + .2 * (np.floor(a * 3) % 2))[..., None], ((np.floor(a * 5) % 2 == 0) * 255.)[..., None]], -1))
    sk, hr, wh = (np.array(c, float) for c in ((150, 98, 66), hair, (238, 234, 222))); y = y0(0) + .4
    flat = lambda c, n=.12: lambda P, N, u, v: np.concatenate([np.broadcast_to(c, u.shape + (3,)) * (1 - n * h3(P[..., 0] * 2, P[..., 1] * 2, P[..., 2] * 2, 3) - .16 * (N[1] < -.3))[..., None], np.full(u.shape + (1,), 255.)], -1)
    def body(u, v): t = (u + 5.6) / 15.; r = (2.9 - 1.3 * t) * (math.sin(math.pi * min(max(t, .04), .96)) ** .35); g = math.pi * v; return np.array([u, y0(u) * .55 + y * .45 + .5 + r * math.sin(g) * 1.05, r * 1.35 * math.cos(g)])
    m.surface(body, np.linspace(-5.6, 9.4, 9), np.linspace(0, 1, 8), lambda P, N, u, v: np.concatenate([wh * (1 - .18 * (np.sin(u * 1.4 + np.sin(v * 9)) > .55) - .05 * (np.floor(P[..., 0] * 2) % 2))[..., None], np.full(u.shape + (1,), 255.)], -1), True)
    def head(u, v): t = math.pi * v; g = 2 * math.pi * u; return np.array([-7.7 + 2.05 * math.cos(t), y0(-7.7) + 2.9 + 2. * math.sin(t) * math.sin(g), 2. * math.sin(t) * math.cos(g)])
    def face(P, N, u, v):
        q = P - np.array([-7.7, y0(-7.7) + 2.9, 0]); c = np.where(((q[..., 0] < -.7) | (q[..., 1] < -.4))[..., None], hr, sk); eye = (np.abs(q[..., 0] + .1) < .28) & (np.abs(np.abs(q[..., 2]) - .8) < .42) & (q[..., 1] > 0); lip = (np.abs(q[..., 0] - 1.1) < .25) & (np.abs(q[..., 2]) < .4) & (q[..., 1] > 0)
        c = np.where(eye[..., None], (60, 30, 20), np.where(lip[..., None], (170, 84, 74), c)); return np.concatenate([c, np.full(u.shape + (1,), 255.)], -1)
    m.surface(head, np.linspace(0, 1, 11), np.linspace(0, 1, 7), face, True)
    if foot: m.tube([(6.4, y0(6.4) + 3.4, 2), (7.2, y0(6) + 4.6, 5.4), (7.4, y0(6) + 1.6, 7.6)], .85, flat(sk), 5); m.tube([(7.4, y0(6) + 1.6, 7.6), (7.4, y0(6) + 1.3, 9.6)], .8, flat(sk), 5)
    m.move((0, -9, 0))


for _i, (_seq, _cl, _h, _ft) in enumerate((('01012101012101010', ('c0342c', 'e9b23a', 'f3ead2'), (30, 22, 20), 1), ('00100200100200100', ('1f8a86', 'f3ead2', 'e07a2c'), (66, 40, 24), 0), ('10021001200210021', ('e9b23a', 'a8322a', 'f6efda'), (26, 20, 20), 0), ('01202101202101202', ('6d3a86', 'e2a43a', 'd8d2ea'), (84, 50, 28), 1))):
    MESH[f'vil_hammock_child_{_i}'] = (lambda m, a=_seq, b=_cl, c=_h, d=_ft: child_hammock(m, a, b, c, d), 2.5)


def _net(P, N, u, v):
    """Knotted twine, square meshes a hand wide; u, v in units along the cloth."""
    a, b = np.floor((u + 60) * 3) % 7 < 1, np.floor((v + 60) * 3) % 7 < 1; c = np.where((a & b)[..., None], (150, 118, 66), (208, 186, 134)); return np.concatenate([c, ((a | b) * 255.)[..., None]], -1)


@mesh('vil_net_drape', 3, .5)
def net_drape(m):
    """Cast net hung up to dry between the two tie poles, belly down to head height, one end reaching the floor.
    Origin = middle of the pole at the back; poles at z 0 and z 35, y 0."""
    sag = lambda t: -13. * math.sin(math.pi * t) ** .9
    def belly(u, v): return np.array([u * (1 - .06 * math.sin(math.pi * v / 38.)), sag(v / 38.) - .9 * math.cos(u * .42) * math.sin(math.pi * v / 38.), v / 38. * 35.2])
    m.surface(belly, np.linspace(-15, 15, 8), np.linspace(0, 38, 9), _net, True)
    def tail(u, v): return np.array([u * (1 - .012 * v) + math.sin(v * .16) * .8, -v, -.6 - .07 * v + 1.1 * math.cos(u * .6 + v * .02)])
    m.surface(tail, np.linspace(-15, 15, 9), np.linspace(0, 47, 8), _net, True)
    cork = lambda P, N, u, v: np.concatenate([np.array([176, 118, 62.]) * (1 - .3 * h3(P[..., 0] * 2, P[..., 1] * 2, P[..., 2] * 2, 5))[..., None], np.full(u.shape + (1,), 255.)], -1)
    lead = lambda P, N, u, v: np.concatenate([np.broadcast_to((92., 94, 104), u.shape + (3,)) * (.8 + .2 * (N[1] > .3)), np.full(u.shape + (1,), 255.)], -1)
    for s in (-15, 15):
        P = [belly(s, v) for v in np.linspace(0, 38, 9)]; m.tube(P, .3, rope, 3); [m.tube([p - (0, 0, 1.1), p + (0, 0, 1.1)], 1.15, cork, 6) for p in P[1:-1:2]]
    P = [tail(u, 47) for u in np.linspace(-15, 15, 9)]; m.tube(P, .3, rope, 3); [m.block(p - (.6, .9, .6), p + (.6, .6, .6), lead) for p in P]
    m.move((0, 24, -16))                                                     # the display stands in the middle: 1.5 m under the pole, 1 m before it


@mesh('vil_sheet_over', 2)
def sheet_over(m):
    """A bed sheet thrown over something that is not a clothes stand: two points hold it up, the rest falls in folds.  30 wide, 20 deep, 24 high, open at the back."""
    def f(u, v):
        t = u / 15; top = 24 - 3.2 * (1 - math.cos(math.pi * (abs(t) - .6) / .6)) * (1 if abs(t) < .6 else .5) / 2; d = max(0., v - 8); k = min(d / 7, 1)
        return np.array([u, max(top - d * .97, 1.5), -4 + min(v, 8.) + d * .15 + 1.3 * math.sin(u * .62 + 1) * k])
    def sh(P, N, u, v):
        fold = .9 + .1 * np.sin(u * .62 + 2.4) * np.clip((v - 8) / 7, 0, 1); hem = np.abs(v - 20.2) < .5; c = np.array([240, 236, 224.]) * (fold - .1 * hem)[..., None]
        patch = (np.abs(u + 7) < 2.4) & (np.abs(v - 18) < 2.2); c = np.where(patch[..., None], np.array([126, 160, 190.]) * (.9 + .1 * (np.floor(u * 2) % 2))[..., None], c); return np.concatenate([c, np.full(u.shape + (1,), 255.)], -1)
    m.surface(f, np.linspace(-15, 15, 25), np.linspace(0, 21, 8), sh, True); m.move((0, -10, 0))


# ------------------------------------------------------------------ things lying flat: drawn pictures
def decal(name, w, h, art, px=3):
    """Picture w x h units lying on the floor (up = back of the room), a hair above it."""
    def fn(m):
        W, H = round(w * px), round(h * px); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); art(ImageDraw.Draw(im), W, H); q = np.asarray(im, float)
        def sh(P, N, u, v): return q[np.clip((v * H).astype(int), 0, H - 1), np.clip((u * W).astype(int), 0, W - 1)]
        k = max(1, math.ceil(max(W, H) / PAGE))
        for i in range(k):
            for j in range(k): a, b = (i + .5) / k, (j + .5) / k; m.facet(((a - .5) * w, .16, (b - .5) * h), (w / k, 0, 0), (0, 0, h / k), sh, False, (i / k, (i + 1) / k, j / k, (j + 1) / k))
    MESH[name] = (fn, px)


def ants(d, W, H):
    """One ant after another from the door (below) to the sugar (above left), each with a grain; those going back have none."""
    r = np.random.default_rng(4); f = lambda t: (W * (.62 - .5 * t + .1 * math.sin(t * 9)), H * (1 - t) - 1)
    for i in range(64):
        t = (i + r.uniform(-.2, .2)) / 64; back = i % 3 == 2; x, y = f(min(max(t, 0), .985)); X, Y = f(min(t + .01, 1)); a = math.atan2(Y - y, X - x) + (math.pi if back else 0); x += 3 if back else 0; c, s = math.cos(a), math.sin(a); k = (52, 18, 12, 255)
        for q in (-1.6, 0, 1.6): d.point((x + q * c, y + q * s), fill=k)
        for q in (-1, 1): d.point((x - q * s, y + q * c), fill=(96, 44, 30, 255))
        if not back: d.point((x + 2.7 * c, y + 2.7 * s), fill=(250, 248, 240, 255))
    for _ in range(240): a, q = r.uniform(0, 6.3), abs(r.normal(0, W * .06)); d.point((W * .16 + q * math.cos(a) * 1.4, H * .07 + q * math.sin(a)), fill=(250, 248, 242, 255))


def hopscotch(d, W, H):
    c = (232, 226, 210, 235); u = H // 7; r = np.random.default_rng(2)
    for k, xs in enumerate(((0,), (0,), (-1, 1), (0,), (-1, 1), (0,))):
        for x in xs:
            a = W // 2 + x * u // 2 - u // 2; b = H - (k + 1) * u - 2
            for q in range(u): [d.point(p, fill=c) for p in ((a + q, b + int(r.integers(0, 2))), (a + q, b + u - int(r.integers(0, 2))), (a + int(r.integers(0, 2)), b + q), (a + u - int(r.integers(0, 2)), b + q)) if r.random() < .85]
            n = (k * 7 + x) % 5; [d.line((a + 6 + i * 3, b + 6, a + 6 + i * 3, b + u - 6), fill=c) for i in range(1 + n % 3)]
    d.arc((W // 2 - u // 2, 2, W // 2 + u // 2, 2 + u), 0, 360, fill=c)


def stamps(d, W, H):
    """Six stamps, drawn in advance: cock, fish, sun, boat, heart, hand."""
    from . import village_walls as v
    P = [((196, 84, 60), v.COCK, dict(g=(250, 240, 214), r=(250, 240, 214), y=(250, 240, 214), w=(250, 240, 214))), ((78, 118, 150), v.FISH, dict(p=(250, 240, 214), w=(210, 220, 224))), ((206, 156, 60), None, None), ((92, 124, 78), None, None), ((214, 130, 134), v.HEART, dict(r=(150, 30, 40))), ((120, 92, 140), v.HAND, dict(h=(250, 240, 214)))]
    for i, (bg, rows, pal) in enumerate(P):
        x, y = 3 + i % 3 * 21, 3 + i // 3 * 25; d.rectangle((x, y, x + 17, y + 21), fill=(246, 238, 214, 255)); [d.point((x + a, b), fill=(0, 0, 0, 0)) for a in range(0, 18, 2) for b in (y, y + 21)]; [d.point((a, y + b), fill=(0, 0, 0, 0)) for b in range(0, 22, 2) for a in (x, x + 17)]; d.rectangle((x + 2, y + 2, x + 15, y + 19), fill=(*bg, 255))
        if rows: v.spr(d, rows, pal, x + 9 - len(rows[0]) / 2, y + 11 - len(rows) / 2)
        elif i == 2: v.sun(d, x + 8.5, y + 10.5, 2, (250, 240, 214), 8, 1)
        else: d.polygon(((x + 4, y + 13), (x + 13, y + 13), (x + 11, y + 16), (x + 6, y + 16)), fill=(250, 240, 214, 255)); d.polygon(((x + 9, y + 4), (x + 9, y + 11), (x + 13, y + 11)), fill=(250, 240, 214, 255))


def imprint(d, W, H):
    """Where the armour lay: head to the left, one arm out, rust gone into the clay round it."""
    r = np.random.default_rng(15); m = H / 2
    for _ in range(420):
        x, y = r.normal(W * .5, W * .2), r.normal(m, H * .16); q = r.uniform(1, 3.4); d.ellipse((x - q, y - q, x + q, y + q), fill=(132 + int(r.integers(-14, 14)), 66, 34, 200))
    for k, c in ((2, (150, 108, 78, 255)), (0, (70, 46, 34, 255))):                                    # a raised rim, then the hollow
        E = lambda a, b, c_, e: d.ellipse((a - k, b - k, c_ + k, e + k), fill=c); B = lambda *p: d.line(p, fill=c, width=int(H * .13) + 2 * k)
        E(W * .1, m - H * .12, W * .24, m + H * .12); d.rounded_rectangle((W * .26 - k, m - H * .2 - k, W * .52 + k, m + H * .2 + k), 5, fill=c); d.rectangle((W * .22 - k, m - H * .05 - k, W * .28, m + H * .05 + k), fill=c)
        B(W * .5, m - H * .1, W * .9, m - H * .15); B(W * .5, m + H * .1, W * .9, m + H * .16); B(W * .3, m - H * .2, W * .42, m - H * .36, W * .56, m - H * .38); B(W * .3, m + H * .2, W * .36, m + H * .4, W * .22, m + H * .44)
    for i in range(5): x = W * (.31 + i * .04); d.line((x, m - H * .12, x, m + H * .12), fill=(96, 66, 48, 255))
    for _ in range(26): d.point((r.uniform(W * .15, W * .85), r.uniform(H * .2, H * .8)), fill=(176, 92, 48, 255))


decal('vil_imprint', 38, 24, imprint); decal('vil_ants', 34, 40, ants); decal('vil_hopscotch', 26, 42, hopscotch, 2); decal('vil_stamps', 66 / 3, 52 / 3, stamps)


@mesh('vil_carpet', 2)
def carpet(m):
    """The gypsies' flying carpet, front end to the south, waves running through it, tassels streaming behind.  26 wide, 40 long."""
    f = lambda u, v: np.array([u, 1.5 * math.sin(v * .3) + .9 * math.sin(u * .22 + v * .12) + .02 * v * v * .1, v])
    col = _rgb('8c1f2c', '1f3560', 'd9a441', 'efe2c4', '2f6e62')
    def sh(P, N, u, v):
        a, b = np.abs(u), np.abs(v); c = np.zeros(u.shape, int); c = np.where((a > 11.4) | (b > 18.2), 2, np.where((a > 8.6) | (b > 15.4), 1, c)); q = (np.floor(u) + np.floor(v)) % 4 < 2; c = np.where((c == 1) & q & ((a < 10.6) & (b < 17.4)), 3, c)
        d = np.floor(np.abs((v + 40) % 14 - 7)) + np.floor(a * 1.0); c = np.where((c == 0) & (d < 6), 4, c); c = np.where((c == 4) & (d < 4), 2, c); c = np.where((c == 2) & (d < 2) & (a < 8), 0, c); w = .92 + .08 * ((np.floor(P[..., 0] * 2) + np.floor(P[..., 2] * 2)) % 2)
        return np.concatenate([np.stack(col)[c] * w[..., None], np.full(u.shape + (1,), 255.)], -1)
    m.surface(f, np.linspace(-13, 13, 8), np.linspace(-20, 20, 15), sh, True)
    for i in range(14):
        for s in (1, -1): p = f(-12.4 + i * 1.9, s * 20); m.facet(p + (0, -.2 - .3 * (i % 2), s * 1.4), (.9, 0, 0), (0, -.4, -2.8 * -s), lambda P, N, u, v, c=col[(2, 3)[i % 2]]: np.concatenate([np.broadcast_to(c, u.shape + (3,)), ((np.floor(u * 3) != 1) * 255.)[..., None]], -1))
