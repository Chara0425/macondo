"""The inside of the galleon: every deck has its own painted planking, beams, knees and bulkheads, leaning with the ship.
A room is a stretch of the hull between two decks; its side walls follow the curve of the ship, its pictures are drawn once for the whole
room (Art boards: x = along the wall, y = height above the floor) and cut up over the facets."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import blocks as bl
from . import zone_galleon as Z
from .galleon_mesh import Skin, noise, hsh, ramp, rgba, mixin, _unit, grain, planks, barnacles, mossy
from .galleon_skin import PORTAT, Art, place, timber, spar, cordage, OFF, SKY, WINS, DOOR, GX, panes, lady

IN = 1.58                                                                              # the lining lies this far inside the moulded side: every block corner is behind it
UNDER = 1.35                                                                           # ... and this far below a deck
FREE = '{view_range:.45f}'                                                            # rooms are drawn from 29 blocks, their flowers from 22
GROW = '{view_range:.35f}'


class Room:
    """base, top: the decks below and above; H: height of the lining."""
    def __init__(self, name, x0, x1, base, top, side, roof, beam='oldoak', step=1.33, seed=1.):
        self.name, self.x0, self.x1, self.base, self.top, self.side, self.roof, self.beam, self.step, self.seed = name, x0, x1, base, top, side, roof, beam, step, seed

    def floor(self, X): return self.base + Z.dsheer(X, self.base)
    def ceil(self, X): return self.top + np.minimum(np.minimum(Z.dsheer(np.asarray(X, float) - .62, self.top), Z.dsheer(np.asarray(X, float) + .62, self.top)), Z.dsheer(X, self.top)) - UNDER
    def half(self, X, Y): return np.maximum(Z.half(np.asarray(X, float), np.asarray(Y, float)) - IN, .3)
    def H(self, X): return self.ceil(X) - self.floor(X)


def world(P):
    X, Y, Q = P[:, 0], P[:, 1], P[:, 2]; return np.stack([Z.XS - X + .5, Z.YS + Y * Z.C_ - Q * Z.S_ + .5, Z.ZS - (Q * Z.C_ + Y * Z.S_) + .5], 1)


def airy(w, P):
    q = np.floor(world(P)).astype(int); return bl.IS_AIR[w.a[q[:, 1] - w.Y0, q[:, 2] - w.Z0, q[:, 0] - w.X0]]


def gap(w, P):
    """Is the deck above these points of a ceiling broken open?"""
    m = np.ones(len(P), bool)
    for d in (.62, .95, 1.22): m &= airy(w, P + np.array([0, d, 0]))
    return m


def lining(w, R):
    """Side walls, ceiling, beams on their knees."""
    xs = np.linspace(R.x0, R.x1, max(2, int(round((R.x1 - R.x0) / 1.15)) + 1)); n = max(1, int(round((R.x1 - R.x0) / 4.6))); parts = np.array_split(np.arange(len(xs) - 1), n); m = (R.x0 + R.x1) / 2
    from .galleon_skin import PORTAT
    for sd in (-1, 1):
        def sh(P, N, u, v, sd=sd):
            X, Y = P[:, 0], P[:, 1]; h = Y - R.floor(X); c = R.side(X, h, R.H(X), sd); a = np.full(X.shape, 255.)
            for px, py in PORTAT[sd]: g = np.maximum(np.abs(X - px) / .58, np.abs(Y - py) / .56); c = mixin(c, (g < 1.3) & (g >= 1), ramp('drift', 2.4 + grain(X + Y, X - Y))); a = np.where(g < 1, 0, a)
            i = np.floor(h / .34); rag = (hsh(i, R.seed + sd) - .5) * 1.3
            if sd < 0: a = np.where(Z.big_breach(X + rag * np.sign(X - 28.6), Y, np.full(X.shape, -5.)), 0, a)
            else: a = np.where(Z.small_breach(X + rag * .7 * np.sign(X - 36.5), Y, np.full(X.shape, 5.)), 0, a)
            return rgba(c, a)
        for q, ids in enumerate(parts):
            X = xs[np.r_[ids, ids[-1] + 1]]; mx = float(X.mean()); sk = Skin(f'gal_in_{R.name}_{"ps"[sd > 0]}{q}', (mx, float(R.floor(mx)) + 1.6, sd * max(.4, float(R.half(mx, R.floor(mx) + 1.6)) - 1.2)), 2.)
            pt = lambda x, t: (lambda Y: np.array([x, Y, sd * float(R.half(x, Y))]))(float(R.floor(x) - .35 + t * (R.H(x) + .45)))
            sk.surface(pt, X if sd < 0 else X[::-1], np.linspace(1, 0, 6), sh); place(w, sk, FREE)
    roof = lambda P, N, u, v: rgba(R.roof(P[:, 0], P[:, 2]), np.where(gap(w, P), 0, 255.))
    bs = np.arange(math.ceil((R.x0 + .3) / R.step) * R.step, R.x1 - .2, R.step); wood = timber(R.beam, .2, R.seed, 2, -.1); kn = timber(R.beam, .0, R.seed + 3, 2, -.05)
    for q, ids in enumerate(parts):
        X = xs[np.r_[ids, ids[-1] + 1]]; mx = float(X.mean()); sk = Skin(f'gal_in_{R.name}_c{q}', (mx, float(R.ceil(mx)) - .9, 0.), 2.); Wd = lambda x: float(R.half(x, R.ceil(x))) + .08
        sk.surface(lambda x, t: np.array([x, float(R.ceil(x)), t * Wd(x)]), X, np.linspace(1, -1, 5), roof)
        for x in bs[(bs >= X[0]) & (bs < X[-1])]:
            y = float(R.ceil(x)); W = float(R.half(x, y - .3)); zz = np.linspace(-W, W, 9); op = gap(w, np.stack([np.full(9, x), np.full(9, y), zz], 1)); mast = [abs(x - X0) < 1.25 for X0, _, _ in Z.MASTS]
            for a, b, o in zip(zz, zz[1:], op[1:] | op[:-1]):
                if o and abs((a + b) / 2) < 2.4 and R.top == Z.UPPER or any(mast) and abs((a + b) / 2) < 1.2: continue
                sk.bar((x, y - .13, a - .02), (x, y - .13, b + .02), .30, .27, wood, ends=False)
            for s in (-1, 1):                                                          # hanging knee: a bent timber under the end of the beam
                p = [(x, y - .22, s * (W - 1.05)), (x, y - .42, s * (W - .5)), (x, y - .85, s * (float(R.half(x, y - .85)) - .12)), (x, y - 1.5, s * (float(R.half(x, y - 1.5)) - .07))]; bad = any(Z.big_breach(x, np.float64(y - d), np.float64(-5.)) if s < 0 else Z.small_breach(x, np.float64(y - d), np.float64(5.)) for d in (.3, .9, 1.5))
                near = any(abs(x - px) < .8 for px, _ in PORTAT[s]) and R.base == Z.GUN
                if not bad and not near: [sk.bar(a, b, .2, .24, kn, up=(1, 0, 0) if i == 2 else (0, 1, 0), ends=i == 0) for i, (a, b) in enumerate(zip(p, p[1:]))]
        place(w, sk, FREE)


def bulkhead(w, name, X, face, base, top, art, high=0.):
    """Panelling before a wall across the ship: X = middle of the wall, face = +1 looks forward, -1 aft. art(z, h, H) -> colours."""
    x = X + face * .53; fl, ce = float(base + Z.dsheer(X, base)), float(top + Z.dsheer(X - face * .6 * (high > 0), top) - UNDER) + .06 + high; W = lambda Y: max(.3, float(Z.half(np.float64(X), np.float64(Y))) - (IN - .1 if not high else .08))
    doors = [(Z.ship(xw, y + 1, sum(zs) / len(zs)), len(zs)) for xw, zs, y in w.gal_doors if abs(Z.XS - xw - X) < .6]; doors = [d for d in doors if fl - 1 < d[0][1] < ce]
    def f(P, N, u, v):
        z, Y = P[:, 2], P[:, 1]; c = art(z, Y - fl, ce - fl); a = np.full(z.shape, 255.)
        for (_, dy, dz), n in doors:
            g = np.maximum(np.abs(z - dz) - n / 2 - .02, Y - dy - 1.08); c = mixin(c, (g < .26) & (g >= 0), ramp('oldoak', 3.2 + grain(z + Y, z - Y, 4.))); c = mixin(c, (g < .3) & (g > .22) | (g >= 0) & (g < .05), ramp('oldoak', 1.)); a = np.where((g < 0) & (Y > dy - 1.6), 0, a)
        return rgba(c, a)
    ys = np.linspace(ce, fl - .35, 5); mw = max(W(y) for y in ys); sk = Skin(f'gal_in_{name}', (X + face * 1.3, (fl + ce) / 2, 0), 2.)
    sk.surface(lambda t, y: np.array([x, y, -face * t * W(y)]), np.linspace(-1, 1, 5), ys, f); place(w, sk, FREE)


def carpet(w, name, x0, x1, base, art, px=2., skip=('moss_block', 'rooted_dirt', 'podzol', 'pale_moss_block', 'farmland', 'water', 'mud', 'coarse_dirt'), lift=.012, margin=1.):
    """Painted floor that follows the half steps of the deck: one facet a cell, a riser where the next one is lower. art(X, Z) -> colours."""
    cs = Z.cells(w, x0, x1, base, margin); top = {(x, z): y - .5 * hf for x, y, z, X, Zz, hf in cs if bl.STATE_NAME[w.get(x, y - 1, z)] not in skip}
    n = max(1, round((x1 - x0) / 4.5)); ax = lambda x, y, z: np.array(Z.ship(x - .5, y - .5, z - .5))
    f = lambda P, N, u, v: (lambda c: rgba(c * np.where(np.abs(N[:, 2]) > .7, .72, 1.)[:, None]))(art(P[:, 0], np.where(np.abs(N[:, 2]) > .7, P[:, 1] + np.round(P[:, 2]), P[:, 2]), P[:, 1]))
    for q in range(n):
        lo, hi = x0 + (x1 - x0) * q / n - .5 * (q == 0), x0 + (x1 - x0) * (q + 1) / n + .5 * (q == n - 1); part = [(k, y) for k, y in top.items() if lo <= Z.XS - k[0] < hi]
        if not part: continue
        X = (lo + hi) / 2; sk = Skin(f'gal_fl_{name}{q}', (X, float(base + Z.dsheer(X, base)) + 1.2, .4), px)
        for (x, z), y in part:
            e = lift; a, b, c = ax(x, y + e, z), ax(x + 1, y + e, z), ax(x, y + e, z + 1); d = b + c - a; m = (b + c) / 2; sk.facet(m, a - b, c - a, f) if np.cross(a - b, -(c - a))[1] > 0 else sk.facet(m, b - a, c - a, f)
            for dz in (-1, 1):
                t = top.get((x, z + dz))
                if t is None and w.is_air(x, int(math.floor(y - .4)), z + dz) and w.is_air(x, int(math.floor(y + .1)), z + dz): t = y - .5
                if t is not None and y - 1.1 < t < y - .1: zz = z + (dz > 0) + dz * e; p, r = ax(x, y + e, zz), ax(x + 1, y + e, zz); bt = ax(x, t, zz); sk.face((p + r) / 2 + (bt - p) / 2, r - p, bt - p, ax(x, y, zz + dz) - ax(x, y, zz), f)
        place(w, sk, FREE)


def reveals(w):
    """Inside of the gun ports: four boards from the lining to the planking."""
    from .galleon_skin import PORTAT
    red = lambda P, N, u, v: rgba(ramp('oxblood', 2.9 + .7 * grain(P[:, 2], P[:, 0] + P[:, 1], 5.)))
    for sd in (-1, 1):
        for g, part in enumerate(np.array_split(np.arange(len(PORTAT[sd])), 3)):
            L = [PORTAT[sd][i] for i in part]; mx = float(np.mean([p for p, _ in L])); sk = Skin(f'gal_reveal_{"ps"[sd > 0]}{g}', (mx, L[0][1] + .1, sd * 5.2), 2.)
            for px, py in L:
                b = float(Z.half(np.float64(px), np.float64(py))); z0, z1 = sd * (b - IN - .02), sd * (b + OFF + .03); zm = (z0 + z1) / 2; D = np.array([0, 0, z1 - z0])
                for s in (-1, 1): sk.face((px + s * .575, py, zm), D, (0, -1.08, 0), (-s, 0, 0), red); sk.face((px, py + s * .535, zm), D, (1.16, 0, 0), (0, -s, 0), red)
            place(w, sk, FREE)


# ------------------------------------------------------------------ pictures of the rooms
def damp(c, X, h, H, seed, low=.5, th=.45, kind='moss'):
    """Moss climbing from the floor and hanging in the corners under the beams."""
    m = noise(X / 1.5, h / 1., seed) * .8 + low * np.exp(-np.clip(h, 0, 9) / .45) + .25 * np.exp(-np.clip(H - h, 0, 9) / .3) - .12; return mossy(c, m, X, h, kind, th)


def old_side(kind, lift, seed, w_=.36, low=.55, frames=True, th=.42):
    """Bare ceiling planks with the frames showing through as rows of trenails."""
    def f(X, h, H, sd):
        t, r, s = planks(X, h, w_, seed + sd, 4.6); c = ramp(kind, t + lift - .5 * np.exp(-np.clip(h, 0, 9) / .7)); c = mixin(c, r > .9, ramp('drift', t + .3)); st = np.clip(noise(X * 2.7, 0 * X, seed) + .5 * noise(X * 8, 0 * X, seed), 0, 1) * np.clip(h / H, 0, 1); c = c * (1 - .35 * st)[:, None]
        tide = np.abs(h - 1.05 - .10 * noise(X, 0 * X, seed)) < .05; c = mixin(c, tide & (noise(X * 5, h * 9, 3.) > -.2), c * .5 + np.array([120, 118, 108.])); return damp(c, X, h, H, seed + sd * 3, low, th)
    return f


def boards(kind, lift, seed, w_=.42, moss=.6): return lambda X, z: mossy(ramp(kind, planks(X, z, w_, seed, 5.)[0] + lift), noise(X / 1.7, z / 1.5, seed + 4), X, z, 'moss', moss)


def gun_side(X, h, H, sd):
    """Oxblood below, limewash above, a black line between; tallies and numbers."""
    t, r, s = planks(X, h, .37, 5. + sd, 5.); g = (t - 3.4); lo = h < 1.62 + .02 * noise(X * 3, 0 * X); fl = noise(X / .8, h / .5, 9. + sd) + .45 * noise(X * 3.4, h * 5, 3.); c = np.where(lo[:, None], ramp('oxblood', 3.5 + .55 * g), ramp('lime', 4.6 + .35 * g - .8 * np.clip(noise(X / 1.1, h * .5, 4.), 0, 1))); c = mixin(c, fl > .52, ramp('bleach', 2.6 + .7 * g)); c = mixin(c, (fl > .45) & (fl <= .52), c * .72); c = mixin(c, np.abs(h - 1.66) < .055, ramp('soot', 2.4)); c = mixin(c, s, c * .6)
    return damp(c, X, h, H, 21. + sd, .75, .40)


def _doodles(d, p, r, L, H):
    """What sailors scratch into limewash: ships, fishes, hearts, a hand, suns, tallies, a house far away."""
    ink = 1; ln = lambda pts, w=2: d.line(p(*pts), fill=ink, width=w)
    def ship(x, y, s): ln([(x - s, y), (x - .8 * s, y - .3 * s), (x + .7 * s, y - .3 * s), (x + s, y + .15 * s), (x - s, y)]); [ln([(x + q * s, y), (x + q * s, y + 1.1 * s)]) for q in (-.4, .1, .55)]; [ln([(x + q * s - .25 * s, y + .3 * s), (x + q * s + .22 * s, y + .35 * s), (x + q * s + .18 * s, y + .9 * s), (x + q * s - .22 * s, y + .85 * s), (x + q * s - .25 * s, y + .3 * s)], 1) for q in (-.4, .1, .55)]
    def fish(x, y, s): a = np.linspace(0, 2 * math.pi, 18); ln([(x + s * math.cos(t), y + .4 * s * math.sin(t)) for t in a]); ln([(x + s, y), (x + 1.4 * s, y + .3 * s), (x + 1.4 * s, y - .3 * s), (x + s, y)]); d.point(p((x - .6 * s, y + .1 * s)), fill=ink)
    def heart(x, y, s): ln([(x, y - s), (x - s, y + .2 * s), (x - .6 * s, y + .7 * s), (x, y + .3 * s), (x + .6 * s, y + .7 * s), (x + s, y + .2 * s), (x, y - s)]); ln([(x - 1.3 * s, y - .5 * s), (x + 1.3 * s, y + .6 * s)], 1)
    def sun(x, y, s): a = np.linspace(0, 2 * math.pi, 15); ln([(x + s * math.cos(t), y + s * math.sin(t)) for t in a]); [ln([(x + 1.2 * s * math.cos(t), y + 1.2 * s * math.sin(t)), (x + 1.6 * s * math.cos(t), y + 1.6 * s * math.sin(t))]) for t in a[::2]]
    def tally(x, y, n):
        for q in range(n): X = x + .09 * q + .07 * (q // 5); (ln([(X, y), (X, y + .26)]) if q % 5 < 4 else ln([(X - .42, y + .03), (X - .02, y + .23)]))
    def house(x, y, s): ln([(x - s, y), (x - s, y + s), (x, y + 1.7 * s), (x + s, y + s), (x + s, y), (x - s, y)]); ln([(x - .2 * s, y), (x - .2 * s, y + .6 * s), (x + .25 * s, y + .6 * s), (x + .25 * s, y)]); ln([(x + 1.9 * s, y), (x + 1.9 * s, y + s)]); ln([(x + 1.9 * s + .5 * s * math.cos(t), y + 1.4 * s + .5 * s * math.sin(t)) for t in np.linspace(0, 6.3, 10)])
    def flower(x, y, s): ln([(x, y), (x + .1 * s, y + s)]); a = np.linspace(0, 2 * math.pi, 26); ln([(x + .1 * s + .38 * s * (.6 + .4 * math.cos(5 * t)) * math.cos(t), y + 1.3 * s + .38 * s * (.6 + .4 * math.cos(5 * t)) * math.sin(t)) for t in a], 1)
    kinds = [lambda x, y: ship(x, y, .42), lambda x, y: tally(x - .4, y, 17), lambda x, y: heart(x, y, .22), lambda x, y: fish(x, y, .32), lambda x, y: house(x, y - .2, .24), lambda x, y: sun(x, y, .2), lambda x, y: flower(x, y - .3, .5), lambda x, y: tally(x - .3, y, 9)]
    q = int(r.integers(8)); x = r.uniform(.4, 1.)
    while x < L - .5: kinds[q % 8](x, float(r.uniform(1.35, H - .8))); q += 1 + int(r.integers(2)) * 2; x += float(r.uniform(.8, 1.5))


def crew_boards(R):
    out = {}
    for sd in (-1, 1):
        A = Art(R.x0 - .2, 0, R.x1 + .2, 4.4, lambda x, y: ramp('lime', 4.5 + .4 * (planks(x, y, .37, 8. + sd, 5.)[0] - 3.4) - 1. * np.clip(noise(x / 1.2, y / 1.4, 3. + sd), 0, 1))); rr = np.random.default_rng(5 + sd); m = A.mask(lambda d: _doodles(d, lambda *pts: [((x) * A.res, (A.y1 - y) * A.res) for x, y in pts], rr, R.x1 - R.x0, 2.9)); A.c[m] = ramp('soot', 3.6 + 1.2 * A.n)[m]
        t = planks(A.X.ravel(), A.Y.ravel(), .37, 18. + sd, 5.)[0].reshape(A.X.shape); A.c = np.where((A.Y < .82)[..., None], ramp('bluworn', 2.6 + .5 * (t - 3.4)), A.c); A.c = np.where((np.abs(A.Y - .84) < .05)[..., None], ramp('drift', 1.8), A.c); out[sd] = A
    return lambda X, h, H, sd: damp(out[1 if sd > 0 else -1].sample(X, np.clip(h, .02, 4.3)), X, h, H, 31. + sd, .8, .42)


# --- the great cabin: a painted chart runs round it
def chart_art(L, H, seed, way=False, res=32):
    """Frieze: L long. Dado with raised lozenges, chart on old vellum with coast, monsters and ships, gilded cornice."""
    A = Art(0, 0, L, 4.4, lambda x, y: ramp('vellum', 4.5 + .5 * noise(x / 1.4, y / 1.1, seed) + .35 * noise(x * 6, y * 6, seed) + .2 * noise(x * 19, y * 19, seed)), res); y0, y1 = 1.12, 2.86; r = np.random.default_rng(int(seed * 10)); mid = (y0 + y1) / 2
    coast = mid + .15 + .42 * noise(A.X / 1.9, 0 * A.X, seed + 2.) + .20 * noise(A.X / .55, 0 * A.X, seed + 3.) + .07 * noise(A.X * 6, 0 * A.X, seed + 4.); land = A.Y > coast; sea = ~land; d = coast - A.Y
    A.c[sea] = (A.c * .42 + ramp('azure', 4.1 + .4 * noise(A.X * 2, A.Y * 2, 5.)) * .58)[sea]; wv = np.abs(((A.Y + .025 * np.sin(A.X * 26)) / .17) % 1 - .5) < .10; A.c[sea & wv & (noise(A.X * 1.7, A.Y * 3, seed + 7.) > .12)] *= .82
    for q in (.05, .11, .18): e = np.abs(d - q) < .014; A.c[e] = A.c[e] * .62
    A.c[np.abs(d) < .028] = ramp('soot', 3.); A.c[land] = (A.c * .72 + ramp('leaf2', 4.6) * .28)[land]
    rose = [(L * .16, y0 + .42), (L * .72, y0 + .36)]                                 # rhumb lines
    for x, y in rose:
        for a in np.arange(0, 2 * math.pi, math.pi / 8): m = A.line([(x, y), (x + 9 * math.cos(a), y + 9 * math.sin(a))], .02) & sea; A.c[m] = A.c[m] * .6 + ramp('oxblood', np.full(m.sum(), 3.)) * .3
    for x, y in rose:
        for q in range(16):
            a = q * math.pi / 8; k = (.34, .16, .24, .16)[q % 4]; b = .055; t = A.poly((x, y), (x + b * 1.4 * math.cos(a + .6), y + b * 1.4 * math.sin(a + .6)), (x + k * math.cos(a), y + k * math.sin(a))); A.c[t] = ramp('oxblood' if q % 2 == 0 else 'indigo', np.full(t.sum(), 3.4)); t = A.poly((x, y), (x + b * 1.4 * math.cos(a - .6), y + b * 1.4 * math.sin(a - .6)), (x + k * math.cos(a), y + k * math.sin(a))); A.c[t] = ramp('gildworn', np.full(t.sum(), 5.))
        A.c[A.ring(x, y, .37, .03)] = ramp('gildworn', np.full(int(A.ring(x, y, .37, .03).sum()), 3.6))
    ink = lambda m, n='soot', t=3.: A.c.__setitem__(m, ramp(n, t + .6 * A.n)[m])
    for x in np.arange(.5, L - .3, .62):                                               # little hills, palms and towns on the land
        x = float(x + r.uniform(-.15, .15)); g = float(coast[0, min(A.w - 1, int(x * A.res))]) + r.uniform(.22, .5); k = r.integers(4)
        if g > y1 - .22: continue
        if k == 0: ink(A.line([(x - .17, g), (x, g + .17), (x + .17, g)], .03)); ink(A.line([(x + .03, g + .13), (x + .13, g)], .02))
        elif k == 1: ink(A.line([(x, g), (x + .03, g + .2)], .03)); [ink(A.line([(x + .03, g + .2), (x + .03 + .13 * math.cos(a), g + .2 + .08 * math.sin(a) + .02)], .025), 'leaf2', 3.) for a in (0.2, 1., 2.1, 2.9)]
        elif k == 2: ink(A.rect(x - .12, g, x + .12, g + .12) & ~A.rect(x - .02, g, x + .02, g + .06), 'oxblood', 4.); ink(A.poly((x - .14, g + .12), (x - .06, g + .24), (x + .02, g + .12)), 'oxblood', 2.6); ink(A.line([(x + .08, g + .1), (x + .08, g + .28)], .03))
        else: [ink(A.disc(x + q, g + .06 + (q == 0) * .05, .06), 'leaf2', 3.4) for q in (-.1, 0, .1)]
    for x in np.arange(L * .30, L, L * .27):                                           # sea serpents, whales, ships
        k = int(r.integers(3)) if not way else int(round(x / (L * .27))) % 3; y = y0 + .3
        if k == 0: [ink((np.abs(np.hypot(A.X - x - .27 * q, (A.Y - y + .06) * 1.1) - .13) < .035) & (A.Y > y - .06), 'verdigris', 2.6) for q in (-1, 0, 1)]; ink(A.disc(x - .58, y + .1, .09, .07), 'verdigris', 2.6); ink(A.line([(x - .5, y + .02), (x - .46, y - .06)], .05), 'verdigris', 2.6); ink(A.line([(x - .66, y + .08), (x - .76, y + .05)], .02), 'oxblood', 4.)
        elif k == 1: ink(A.disc(x, y, .32, .14) & (A.Y > y - .07), 'indigo', 2.8); ink(A.poly((x + .28, y), (x + .5, y + .19), (x + .42, y + .02)), 'indigo', 2.8); [ink(A.line([(x - .16, y + .13), (x - .16 + q, y + .34), (x - .16 + 1.7 * q, y + .28)], .02), 'azure', 5.) for q in (-.07, .07)]
        else: ink(A.poly((x - .27, y + .04), (x - .2, y - .08), (x + .2, y - .08), (x + .3, y + .09)), 'oldoak', 3.); [ink(A.poly((x + q - .08, y + .1), (x + q + .09, y + .13), (x + q + .06, y + .37), (x + q - .07, y + .34)), 'lime', 5.) for q in (-.13, .08)]; ink(A.line([(x + .03, y), (x + .03, y + .46)], .02))
    if way:                                                                            # his course: out of the sea, over the coast, far into the land, and there a flower
        P = [(L * .08, y0 + .25), (L * .3, y0 + .62), (L * .46, y0 + .5), (L * .57, y0 + .9), (L * .62, y1 - .42)]; T = np.linspace(0, 1, 60); q = np.array(P); t = np.linspace(0, 1, len(P)); pts = [(float(np.interp(s, t, q[:, 0])), float(np.interp(s, t, q[:, 1])) + .04 * math.sin(s * 30)) for s in T]
        for a, b in zip(pts[::2], pts[1::2]): ink(A.line([a, b], .035), 'scarlet', 3.)
        x, y = P[-1]; [ink(A.disc(x + .10 * math.cos(a), y + .10 * math.sin(a), .07), 'rose', 4.4) for a in np.arange(0, 6.2, 1.2566)]; ink(A.disc(x, y, .05), 'sun', 5.)
    A.carve(A.rect(-1, y1, L + 1, y1 + .16), 'gildworn', 4.2, deep=2); A.flat(A.rect(-1, y1 + .16, L + 1, 4.4), 'indigo', 2.6, .8, .12); st = (hsh(np.floor(A.X / .36), np.floor(A.Y / .3), 3.) > .45); dx, dy = A.X / .36 - np.floor(A.X / .36) - .5, A.Y / .3 - np.floor(A.Y / .3) - .5; A.c[(A.Y > y1 + .2) & st & (np.abs(dx) * np.abs(dy) < .006) & (np.hypot(dx, dy) < .36)] = ramp('gildworn', np.array(5.4))
    A.flat(A.rect(-1, 0, L + 1, y0 - .1), 'redworn', 2.9, .7, .16); A.carve(A.rect(-1, y0 - .12, L + 1, y0), 'gildworn', 4.2, deep=2); A.carve(A.rect(-1, 0, L + 1, .17), 'oldoak', 3.2, deep=1)
    n = max(1, round(L / 1.12))
    for q in range(n): x = (q + .5) * L / n; a = L / n; A.carve(A.rect(x - a * .42, .25, x + a * .42, .93) & ~A.rect(x - a * .36, .31, x + a * .36, .87), 'gildworn', 3.9, deep=1); m = np.abs(A.X - x) / (a * .3) + np.abs(A.Y - .59) / .24; A.carve(m < 1, 'bluworn' if q % 2 else 'redworn', 3.8, deep=2); A.carve(A.disc(x, .59, .055), 'gildworn', 5., deep=1)
    return A


def starry(X, z, x0=4.6, z0=0., R=1.75, kind='indigo'):
    """Deckhead of the great cabin: night blue, gilded stars, a wind rose in the middle."""
    c = ramp(kind, 2.7 + .35 * (planks(X, z, .42, 3., 5.)[0] - 3.4) + .5 * noise(X / 1.2, z / 1.2, 4.)); i, j = np.floor(X / .47), np.floor(z / .47); r = hsh(i, j, 5.); dx, dy = X / .47 - i - .3 - .4 * r, z / .47 - j - .3 - .4 * hsh(i, j, 6.); c = mixin(c, (r > .42) & (np.abs(dx * dy) < .0045) & (np.hypot(dx, dy) < .30), ramp('gildworn', 5.2))
    q = np.hypot(X - x0, z - z0) / R; a = np.arctan2(z - z0, X - x0)
    c = mixin(c, q < 1.04, ramp('vellum', 4.4 + .4 * noise(X * 5, z * 5))); c = mixin(c, (np.abs(q - 1.) < .045) | (np.abs(q - .86) < .02), ramp('gildworn', 3.6)); c = mixin(c, (np.abs(q - .93) < .04) & (np.floor(a / (math.pi / 32)) % 2 == 0), ramp('oxblood', 2.6))
    for n, L, col, off in ((16, .56, 'verdigris', math.pi / 16), (8, .7, 'oxblood', math.pi / 8), (4, .84, 'indigo', math.pi / 4), (4, .84, 'gildworn', 0)):
        s = 2 * math.pi / n; b = (a + off * 0 + (off if n in (16, 8) or (n == 4 and off) else 0) + s / 2) % s - s / 2; w_ = np.clip(1 - q / L, 0, 1) * (.42 if n == 4 else .3) * (4 / n) ** .5; m = np.abs(b) * np.clip(q, .05, 9) < w_ * .42; c = mixin(c, m & (b >= 0), ramp(col, 3.6)); c = mixin(c, m & (b < 0), ramp(col, 2. if col != 'gildworn' else 5.4))
    c = mixin(c, q < .07, ramp('gildworn', 5.)); return mossy(c, noise(X / 1.6, z / 1.4, 14.) - .1, X, z, 'moss', .52)


def stern_inside(w, y0, y1, x, seed, ws, door=None, paint=None, holes=()):
    """Inside of the stern wall: panelling round the leaded windows."""
    W = lambda Y: max(.5, float(Z.half_t(np.float64(0), np.float64(Y))) - 1.02); A = Art(-5, y0, 5, y1 + .1, paint)
    for q, (cx, h, a, b) in enumerate(ws): A.carve(A.rect(cx - h - .22, a - .2, cx + h + .22, b + .2), 'gildworn', 4.2); A.carve(A.rect(cx - h - .08, a - .06, cx + h + .08, b + .06), 'oldoak', 3.4, deep=1); A.carve(A.rect(cx - h - .34, a - .32, cx + h + .34, a - .2), 'oldoak', 3.8)
    if door: cx, h, a, b = door; A.carve(A.rect(cx - h - .2, y0, cx + h + .2, b + .2), 'gildworn', 4.2); A.carve(A.rect(cx - h - .07, y0, cx + h + .07, b + .07), 'oldoak', 3.2, deep=1)
    def f(P, N, u, v):
        z, Y = P[:, 2], P[:, 1]; c = A.sample(z, Y); a = np.full(z.shape, 255.); c = mossy(c, noise(z / 1.3, Y / 1.1, seed) * .8 + .5 * np.exp(-(Y - y0) / .4) + .2 * np.exp(-(y1 - Y) / .3), z, Y, 'moss', .5)
        if door: cx, h, p, q = door; a = np.where((np.abs(z - cx) < h) & (Y < q), 0, a)
        for hy, hz in holes: g = np.maximum(np.abs(z - hz) / .56, np.abs(Y - hy) / .54); c = mixin(c, (g < 1.34) & (g >= 1), ramp('oxblood', 3.2)); a = np.where(g < 1, 0, a)
        for q, (cx, h, p, b) in enumerate(ws): m, cc, al = panes(z, Y, cx, h, p, b, q); c = np.where(m[:, None], cc, c); a = np.where(m, al, a)
        return rgba(c, a)
    sk = Skin(f'gal_in_stern{int(y0)}', (x + 1., (y0 + y1) / 2, 0), 2.); sk.surface(lambda t, y: np.array([x, y, -t * W(y)]), np.linspace(-1, 1, 5), np.linspace(y1, y0, 5), f); place(w, sk, FREE)


# --- pilot, galley, stores
CONST = [((-1.6, 1.9), (-1., 2.6), (-.2, 2.3), (.5, 2.9), (.9, 2.1)), ((1.4, 4.6), (1.9, 5.3), (1.2, 5.9), (2.2, 6.2), (1.9, 5.3)), ((-2.2, 4.9), (-1.5, 4.6), (-1.1, 5.3), (-.6, 4.9), (-1.1, 5.3), (-1.3, 6.1)), ((.1, 3.7), (.1, 4.9)), ((-.35, 4.35), (.5, 4.4)), ((2., 3.), (2.7, 3.4), (2.4, 2.4), (2., 3.))]


def pilot_sky(X, z):
    c = ramp('indigo', 1.9 + .35 * (planks(X, z, .42, 7., 5.)[0] - 3.4) + .5 * noise(X / 1.5, z / 1.5, 4.)); mk = noise(X / 1.8 + z / 3, (z - X * .35) / .8, 9.) + .4 * noise(X * 1.6, z * 1.6, 2.); band = np.abs(z - .5 * X + 1.6) < 1.; c = mixin(c, band & (mk > .1), c * .6 + ramp('bluworn', 4.4) * .4); i, j = np.floor(X / .2), np.floor(z / .2); r = hsh(i, j, 15.); d = np.hypot(X / .2 - i - .5, z / .2 - j - .5); c = mixin(c, (r > .72) & (d < .2), ramp('lime', 4.6 + 2 * (r - .72)))
    for s in CONST:
        for (z0, x0), (z1, x1) in zip(s, s[1:]): L = math.hypot(x1 - x0, z1 - z0); t = np.clip(((X - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / L ** 2, 0, 1); d = np.hypot(X - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0)); c = mixin(c, d < .02, ramp('gildworn', 3.6))
        for z0, x0 in s: d = np.hypot(X - x0, z - z0); e = np.abs((X - x0) * (z - z0)); c = mixin(c, (d < .15) & (e < .0012) | (d < .055), ramp('gildworn', 6.))
    return mossy(c, noise(X / 1.6, z / 1.4, 24.) - .1, X, z, 'moss', .55)


def pilot_boards(R):
    """Old oak with sheets pinned to it: tides, moons, sums that do not come out."""
    out = {}
    for sd in (-1, 1):
        A = Art(R.x0 - .3, 0, R.x1 + .3, 4.2, lambda x, y: ramp('oldoak', planks(x, y, .33, 60. + sd, 4.)[0] + .1)); r = np.random.default_rng(12 + sd); n = max(1, round((R.x1 - R.x0) / .95))
        A.carve(A.rect(-1, .98, 20, 1.1), 'oldoak', 4.4)
        for q in range(n):
            x = R.x0 + .5 + q * (R.x1 - R.x0 - 1.) / max(1, n - 1); y = 1.34 + r.uniform(0, .2); a, b = r.uniform(.26, .36), r.uniform(.62, .9); m = A.rect(x - a, y, x + a, y + b); A.carve(m, 'vellum', 5., deep=2); k = q % 4; ink = lambda m, n='soot', t=3.: A.c.__setitem__(m, ramp(n, t + .5 * A.n)[m])
            if k == 0: [ink(A.disc(x - a * .6 + a * .6 * (i % 3), y + b * (.78 - .28 * (i // 3)), .075), 'indigo', 2.4) or ink(A.disc(x - a * .6 + a * .6 * (i % 3) + .05 * (i - 4) / 2, y + b * (.78 - .28 * (i // 3)), .07), 'vellum', 6.) for i in range(9)]
            elif k == 1: [ink(A.rect(x - a * .8, y + b * q_, x - a * .8 + a * r.uniform(.6, 1.5), y + b * q_ + .02)) for q_ in np.arange(.12, .92, .1)]; ink(A.line([(x - a * .7, y + b * .15), (x + a * .7, y + b * .9)], .03), 'scarlet', 3.)
            elif k == 2: [ink(A.ring(x, y + b * .5, a * f, .02), 'oxblood', 3.) for f in (.3, .55, .8)]; [ink(A.disc(x + a * f * math.cos(g), y + b * .5 + a * f * math.sin(g), .04), 'gildworn', 3.) for f, g in ((.3, 1.), (.55, 3.), (.8, 5.2))]; ink(A.disc(x, y + b * .5, .05), 'sun', 4.)
            else: X = np.linspace(-a * .85, a * .85, 30); [ink(A.line([(x + p, y + b * h + .1 * math.sin(p * 14 + f)) for p in X], .02), 'azure', 2.) for h, f in ((.3, 0), (.5, 1), (.7, 2))]
            ink(A.disc(x, y + b - .04, .025), 'scarlet', 4.)
        out[sd] = A
    return lambda X, h, H, sd: damp(out[1 if sd > 0 else -1].sample(X, np.clip(h, .02, 4.1)), X, h, H, 41. + sd, .7, .44)


def azulejo(x, y, s=.25):
    """Blue and white tiles, five patterns and a few figures."""
    i, j = np.floor(x / s), np.floor(y / s); a, b = x / s - i - .5, y / s - j - .5; r = hsh(i, j, 7.); k = np.floor(r * 6); q = np.hypot(a, b); t = np.arctan2(b, a); c = ramp('milk', 4.6 + .5 * noise(x * 3, y * 3)); blue = np.zeros(x.shape, bool)
    blue |= (k == 0) & (q < .36 * (.62 + .38 * np.cos(4 * t))); blue |= (k == 1) & (np.abs(q - .3) < .06) | (k == 1) & (q < .11); blue |= (k == 2) & (np.abs(np.abs(a) + np.abs(b) - .34) < .06) | (k == 2) & (np.abs(a) + np.abs(b) < .13)
    blue |= (k == 3) & (((a + .02) / .28) ** 2 + ((b + .02) / .13) ** 2 < 1) | (k == 3) & (np.hypot(a + .26, b - .13) < .09) | (k == 3) & (np.abs(b + .22) < .035) & (np.abs(a) < .2); blue |= (k == 4) & ((np.abs(b + .16) < .05) & (np.abs(a) < .3) | (np.abs(a) < .035) & (b > -.16) & (b < .3) | (a > .04) & (a < .3 - b) & (b > -.08) & (b < .24)); blue |= (k == 5) & (q < .38 * (.5 + .5 * np.abs(np.cos(3 * t)))) & (q > .08)
    corner = np.hypot(np.abs(a) - .5, np.abs(b) - .5) < .13; c = mixin(c, blue | corner, ramp('azure', 1.6 + 1.6 * r + .6 * noise(x * 6, y * 6))); c = mixin(c, corner & (np.hypot(np.abs(a) - .5, np.abs(b) - .5) < .055), ramp('sun', 3.)); gone = (hsh(i, j, 9.) > .945); c = mixin(c, gone, ramp('vellum', 2.4 + noise(x * 8, y * 8))); c = mixin(c, (np.maximum(np.abs(a), np.abs(b)) > .465) & ~gone, ramp('lime', 2.6)); return c


def galley_side(X, h, H, sd):
    t = planks(X, h, .37, 80. + sd, 5.)[0]; c = ramp('lime', 4.3 + .4 * (t - 3.4)); so = np.clip((h - 1.6) / 1.6, 0, 1) * (.6 + .5 * noise(X / 1.1, h / .9, 3.)) * np.clip((X - 34) / 5, .25, 1); c = c * (1 - .72 * np.clip(so, 0, 1))[:, None]; m = (h < 1.52) & (h > .02); c = mixin(c, m, azulejo(X, h)); c = mixin(c, np.abs(h - 1.55) < .05, ramp('azure', 1.8)); return damp(c, X, h, H, 51. + sd, .5, .50)


def tinned(X, h, H, sd):
    """The bread room is lined with tin against the rats. The wheat did not mind."""
    i, j = np.floor(X / 1.05 + .5 * (np.floor(h / .8) % 2)), np.floor(h / .8); a, b = (X / 1.05 + .5 * (j % 2) - i), h / .8 - j; r = hsh(i, j, 3. + sd); c = ramp('tin', 3.4 + 1.2 * (r - .5) + .9 * noise(X * 1.2 + h, h * 1.7, r * 9) + .5 * np.sin((X + h * 1.4) * 5 + r * 6)); e = np.minimum(np.minimum(a, 1 - a) * 1.05, np.minimum(b, 1 - b) * .8); c = mixin(c, e < .03, ramp('tin', 1.6)); u = np.where(np.minimum(a, 1 - a) * 1.05 < np.minimum(b, 1 - b) * .8, h, X); c = mixin(c, (np.abs(e - .075) < .022) & (np.abs(u / .17 - np.floor(u / .17) - .5) < .16), ramp('tin', 5.4)); ru = noise(X / .9, h / .7, 7. + sd) + .4 * noise(X * 4, h * 4) + .5 * np.exp(-np.clip(h, 0, 9) / .4) > .55; c = mixin(c, ru, ramp('rust', 2.8 + 1.2 * noise(X * 5, h * 5))); return damp(c, X, h, H, 61. + sd, .5, .60)


def plain(kind, lift, seed, w_=.4, upright=True, th=.45, low=.6):
    """Bulkhead of boards."""
    return lambda z, h, H: damp(ramp(kind, planks(h, z, w_, seed, 4.)[0] + lift) if upright else ramp(kind, planks(z, h, w_, seed, 4.)[0] + lift), z, h, H, seed + 4, low, th)


def broadside(w):
    """What the guns fire today: flowers hanging out of every port."""
    from . import galleon_flora as V
    r = np.random.default_rng(55)
    for sd in (-1, 1):
        for g, part in enumerate(np.array_split(np.arange(len(PORTAT[sd])), 3)):
            L = [PORTAT[sd][i] for i in part]; m = float(np.mean([p for p, _ in L])); B = V.Bed(f'gal_port_{"ps"[sd > 0]}{g}', (m, L[0][1] - .2, sd * 8.4), 60 + g + 3 * sd); out = np.array([0, 0, float(sd)])
            for px, py in L:
                b = float(Z.half(np.float64(px), np.float64(py))) + OFF; col = ('rose', 'milk', 'scarlet', 'peach', 'violet', 'azure', 'sun')[int(r.integers(7))] if px > 33 or px < 9 else ('rose', 'scarlet', 'milk', 'rose', 'peach')[int(r.integers(5))]; p = np.array([px, py - .48, sd * (b - .15)])
                for k in range(5): d = _unit(out * r.uniform(.6, 1.2) + np.array([r.uniform(-.8, .8), r.uniform(-.5, .5), 0])); B.leaf(p + np.array([r.uniform(-.4, .4), 0, 0]), d, r.uniform(.3, .5), .19, ('leaf', int(r.integers(3))))
                for k in range(3): B.raceme_strand(p + np.array([r.uniform(-.42, .42), .04, sd * r.uniform(.16, .30)]), col, r.uniform(.5, 1.15))
                for k in range(6): d = _unit(out * 1.2 + np.array([r.uniform(-.7, .7), r.uniform(-.2, .7), 0])); B.bloom(p + np.array([r.uniform(-.42, .42), r.uniform(0, .34), sd * r.uniform(.1, .32)]), d, r.uniform(.24, .36), ('f5' if k % 3 else 'cam', col, int(r.integers(2))))
            place(w, B, SKY.replace('4f', '1.1f'))


def rooms(w):
    G, U, Q, P, F = Z.GUN, Z.UPPER, Z.QUARTER, Z.POOP, Z.FORE
    hold = Room('hold', 12.55, 34.45, 2., G, old_side('oldoak', .7, 2.), boards('oldoak', .5, 2.), 'oldoak', 1.6, 2.); bread = Room('bread', 5.2, 11.45, 2., G, tinned, boards('oldoak', .6, 3.), 'oldoak', 1.5, 3.); cable = Room('cable', 35.55, 41.4, 2., G, old_side('drift', .1, 4., .36, .8, th=.3), boards('drift', -.2, 4., moss=.4), 'drift', 1.5, 4.)
    gun = Room('gun', 9.55, 33.4, G, U, gun_side, boards('lime', .9, 5., .40, .62), 'oldoak', 1.33, 5.); gunroom = Room('gunroom', 1.4, 8.45, G, U, lambda X, h, H, sd: damp(np.where((h < 1.3)[:, None], ramp('verdigris', 2.2 + .5 * (planks(X, h, .37, 6. + sd)[0] - 3.4) + .6 * noise(X, h * 2, 3.)), old_side('oldoak', .5, 6.)(X, h, H, sd)), X, h, H, 71., .5, .5), boards('oldoak', .7, 6.), 'oldoak', 1.4, 6.)
    crew = Room('crew', 33.6, 42.3, G, U, None, boards('lime', .6, 7., .4, .6), 'oldoak', 1.4, 7.); crew.side = crew_boards(crew)
    cabin = Room('cabin', .2, 10.45, U, Q, None, starry, 'gildworn', 2.6, 8.); L = cabin.x1 - cabin.x0; arts = {-1: chart_art(L, 4, 1.7, True), 1: chart_art(L, 4, 4.4)}
    cabin.side = lambda X, h, H, sd: damp(arts[1 if sd > 0 else -1].sample(X - cabin.x0, np.clip(h * 4.05 / np.clip(H, 3, 9), .02, 4.3)), X, h, H, 81. + sd, .55, .50)
    steer = Room('steer', 11.55, 15.45, U, Q, lambda X, h, H, sd: damp(ramp('bleach', planks(h, X, .34, 9. + sd, 4.)[0] + .2 - .8 * (np.abs(h - 1.1) < .06)), X, h, H, 91. + sd, .8, .40), boards('bleach', .0, 9., .4, .45), 'drift', 1.3, 9.)
    pilot = Room('pilot', .1, 7.45, Q, P, None, pilot_sky, 'oldoak', 1.9, 10.); pilot.side = pilot_boards(pilot)
    galley = Room('galley', 34.6, 42.45, U, F, galley_side, lambda X, z: boards('soot', 1.4, 11., .4, .7)(X, z), 'soot', 1.5, 11.)
    for R in (hold, bread, cable, gun, gunroom, crew, cabin, steer, pilot, galley): lining(w, R)
    plant(w, {R.name: R for R in (hold, bread, cable, gun, gunroom, crew, cabin, steer, pilot, galley)})
    reveals(w); floors(w); sleepers(w, steer); open_decks(w); broadside(w)
    bulkhead(w, 'b_hold_a', 12, 1, 2., G, plain('oldoak', .5, 12.)); bulkhead(w, 'b_bread_f', 12, -1, 2., G, lambda z, h, H: tinned(z + 20, h, H, 1)); bulkhead(w, 'b_bread_a', 4.5, 1, 2., G, lambda z, h, H: tinned(z + 40, h, H, -1)); bulkhead(w, 'b_hold_f', 35, -1, 2., G, plain('oldoak', .5, 13.)); bulkhead(w, 'b_cable_a', 35, 1, 2., G, plain('drift', .1, 14., th=.3))
    bulkhead(w, 'b_gun_a', 9, 1, G, U, lambda z, h, H: gun_side(z + 60, h, H, 1)); bulkhead(w, 'b_gunroom_f', 9, -1, G, U, plain('oldoak', .6, 15., .33))
    ch = chart_art(9., 4, 7.7); bulkhead(w, 'b_cabin_f', 11, -1, U, Q, lambda z, h, H: damp(ch.sample(z + 4.5, np.clip(h * 4.05 / H, .02, 4.3)), z, h, H, 16., .5, .5)); bulkhead(w, 'b_steer_a', 11, 1, U, Q, plain('bleach', .1, 17., .34)); bulkhead(w, 'b_steer_f', 16, -1, U, Q, plain('bleach', .1, 18., .34))
    bulkhead(w, 'b_pilot_f', 8, -1, Q, P, plain('oldoak', .5, 19., .33)); bulkhead(w, 'b_galley_a', 34, 1, U, F, lambda z, h, H: galley_side(z + 90, h, H, 1)); bulkhead(w, 'b_galley_f', 43, -1, U, F, lambda z, h, H: galley_side(z + 70, h, H, -1))
    outer = lambda n, seed: (lambda z, h, H: facade(z, h, H, n, seed)); bulkhead(w, 'b_waist_a', 16, 1, U, Q, outer(0, 1.), 1.32); bulkhead(w, 'b_waist_f', 34, -1, U, F, outer(1, 2.), 1.32); bulkhead(w, 'b_quarter', 8, 1, Q, P, outer(2, 3.), 1.32); bulkhead(w, 'b_beak', 43, 1, U, F, outer(3, 4.), 1.32)
    stern_inside(w, G + .6, U + 1 - UNDER + .1, 1.60, 4., (), None, lambda x, y: np.where((y < G + 2.3)[:, None], ramp('verdigris', 2.4 + .6 * (planks(x, y, .37, 6.)[0] - 3.4)), ramp('oldoak', planks(x, y, .37, 67., 4.)[0] + .5)), [Z.ship(147, 74, q)[1:] for q in Z.CHASE])
    red = lambda x, y: ramp('redworn', 2.9 + .5 * noise(x * 2, y * 2, 4.)); stern_inside(w, U + .7, Q + 1 - UNDER, GX + 1.12, 5., WINS[:2], (DOOR[0], DOOR[1] - .02, DOOR[2], DOOR[3]), red); stern_inside(w, Q + .7, P + 1 - UNDER, GX + 1.12, 6., WINS[2:], None, lambda x, y: ramp('oldoak', planks(y, x, .33, 66., 4.)[0] + .2))


class Deck(Room):
    """An open deck: no lining, headroom for whatever wants to grow."""
    def __init__(self, name, x0, x1, base): super().__init__(name, x0, x1, base, None, None, None)
    def ceil(self, X): return self.floor(X) + 3.
    def half(self, X, Y): return np.maximum(Z.half(np.asarray(X, float), np.asarray(Y, float)) - .3, .3)


def open_decks(w):
    from . import galleon_flora as V
    U, Q, P, F = Z.UPPER, Z.QUARTER, Z.POOP, Z.FORE; fl = lambda s: [tuple(q.split(':')) if ':' in q else (q, None) for q in s.split()]; mast = lambda X, z: any(math.hypot(X - m, z) < 1.7 for m, _, _ in Z.MASTS)
    for n, x0, x1, b, s in (('waist', 16.7, 33.6, U, 91.), ('quarter', 8.6, 16.6, Q, 92.), ('poop', -.6, 8.6, P, 93.), ('fore', 33.6, 43.6, F, 94.)): carpet(w, n, x0, x1, b, deal_floor('bleach', 1.35, s, .5), 1.5, margin=.7)
    V.forest(w, 'waist', Deck('waist', 16.9, 33.3, U), fl('bush:milk spire:milk fern bush:rose lily:milk fern spire:azure broad'), fl('daisy:milk cover:rose daisy:rose cover:milk'), None, None, lambda X, z: 1. if mast(X, z) or abs(z - .3) < 1.6 and X < 27 or 26.6 < X < 33.4 and abs(z) < 2.6 or 26 < X < 34 and 2.2 < z < 3.9 or 16 < X < 21.8 and 1.6 < z < 5.2 or 26.6 < X < 33.4 and -5.6 < z < -2.6 else .35 if abs(z) < 3 else .08, 121, avoid=((25.6, .3, 2.),))
    V.forest(w, 'quarter', Deck('quarter', 8.8, 16.2, Q), fl('spire:violet bush:violet fern lily:violet bush:milk'), fl('daisy:violet cover:violet daisy:milk'), None, None, lambda X, z: 1. if mast(X, z) or abs(z - 1) < 1.3 or z > 1 and X > 14 or 8.6 < X < 15.4 and -4.3 < z < -.4 else .1, 122)
    V.forest(w, 'poop', Deck('poop', .2, 8., P), fl('lily:milk bush:rose fern spire:milk bush:milk'), fl('daisy:milk cover:milk'), None, None, lambda X, z: 1. if abs(z) < 1.5 or X > 6.6 else .15, 123)
    V.forest(w, 'fore', Deck('fore', 34.2, 42.8, F), fl('bush:peach daisy:sun lily:peach fern spire:peach'), fl('daisy:peach cover:sun daisy:milk'), None, None, lambda X, z: 1. if mast(X, z) or abs(z) < 1.3 or 33 < X < 36 and z < -2 else .15, 124)


def plant(w, R):
    """Every deck its own flowers."""
    from . import galleon_flora as V
    V.sheet(); mast = lambda X, z: any(math.hypot(X - m, z) < 1.7 for m, _, _ in Z.MASTS); fl = lambda s: [tuple(q.split(':')) if ':' in q else (q, None) for q in s.split()]
    V.forest(w, 'hold', R['hold'], fl('spire:violet spire:azure bush:azure fern bush:violet lily:milk broad spire:milk'), fl('cover:violet daisy:milk cover:azure lily:violet daisy:azure'), fl('raceme:violet raceme:azure raceme:milk bells:milk'), fl('v:azure v:violet v:milk'), lambda X, z: 1. if mast(X, z) or abs(z) < .95 or (24.8 < X < 32 and -7 < z < .6) or (27 < X < 34.4 and .3 < z < 3.6) else .25 if abs(z) < 1.5 else .06, 101)
    V.forest(w, 'gun', R['gun'], fl('bush:scarlet bush:rose lily:scarlet fern bush:rose spire:rose broad bush:milk'), fl('daisy:scarlet cover:rose daisy:rose cover:scarlet lily:rose'), fl('raceme:rose raceme:milk bells:peach raceme:rose'), fl('v:scarlet v:rose'), lambda X, z: 1. if mast(X, z) or abs(z) < 1. or (16 < X < 22.6 and -3.6 < z < 0) or (31.2 < X < 34 and 0 < z < 3.4) else .72 if min(abs(X - q) for q in Z.PORTS) < .85 and abs(z) < 3.4 else .3 if abs(z) < 1.6 else .05, 102)
    V.forest(w, 'bread', R['bread'], fl('daisy:sun daisy:scarlet spire:azure'), fl('daisy:scarlet daisy:azure cover:sun'), fl('raceme:sun raceme:milk'), fl('v:milk v:sun'), lambda X, z: 1. if abs(z + .2) < 1.1 else .62, 103)
    V.forest(w, 'cable', R['cable'], fl('fern broad fern lily:milk broad'), fl('cover:milk fern cover:azure'), fl('bells:milk raceme:milk'), fl('v:milk'), lambda X, z: 1. if mast(X, z) or (abs(z - .6) < 1. and X < 40) or (35.4 < X < 38 and z > 0) else .1, 104, avoid=((36.6, -2.3, 1.5), (40.9, .3, 1.2)))
    V.forest(w, 'gunroom', R['gunroom'], fl('fern broad bush:milk lily:milk fern spire:milk'), fl('cover:milk daisy:milk'), fl('raceme:milk bells:milk'), fl('v:milk'), lambda X, z: 1. if abs(z) < 1. or abs(abs(z) - 2.1) < .8 and X < 5.4 else .15, 105, avoid=((6.6, 2.6, .9), (7.4, -1.6, .6)))
    V.forest(w, 'crew', R['crew'], fl('bush:peach daisy:sun lily:peach fern spire:milk bush:sun'), fl('daisy:milk daisy:peach cover:sun'), fl('raceme:sun bells:peach'), fl('v:peach v:milk'), lambda X, z: 1. if mast(X, z) or abs(z) < 1. and X < 41 else .35 if abs(z) < 1.7 else .15, 106, up=.72, avoid=((34.8, -2.6, .8), (41.4, 1.6, .8)))
    V.forest(w, 'cabin', R['cabin'], fl('bush:milk lily:milk spire:rose fern bush:rose lily:rose'), fl('cover:milk daisy:milk cover:rose'), fl('raceme:milk raceme:rose bells:milk'), fl('v:milk v:rose'), lambda X, z: 1. if abs(z) < 1.6 and X > 6.3 or (6.2 < X < 9.4 and -4.4 < z < -1.6) or (4.6 < X < 8.2 and z > 2.2) or (X > 8.9 and z > 1.4) or X < 2.6 and abs(z) < 2.2 or X < 7.2 and abs(z) < 2.4 else .1, 107, avoid=((3.4, 3.3, .8), (6.2, -3.7, .9), (9.4, -1.2, .8), (8.6, 3., .6)))
    V.forest(w, 'steer', R['steer'], fl('spire:azure bush:azure lily:violet fern spire:violet'), fl('cover:azure daisy:azure cover:violet'), fl('raceme:azure raceme:violet'), fl('v:azure'), lambda X, z: 1. if mast(X, z) or abs(z - .4) < 1.3 else .25, 108, avoid=((12.2, -2.4, 1.), (15.2, -2.6, .6)))
    V.forest(w, 'pilot', R['pilot'], fl('spire:violet bush:violet lily:violet spire:milk fern'), fl('cover:violet daisy:milk'), fl('raceme:violet raceme:milk'), fl('v:violet'), lambda X, z: 1. if abs(z - .4) < 1.3 and X > 1.8 or X < 2.4 and abs(z) < 2. or (3.4 < X < 6.6 and -3.4 < z < -1.6) else .15, 109, avoid=((3., 2.2, .8), (7., -2.4, .6), (6.8, 2.6, .6)))
    V.forest(w, 'galley', R['galley'], fl('daisy:sun bush:sun lily:sun spire:peach fern daisy:peach'), fl('daisy:sun cover:sun daisy:milk'), fl('raceme:sun bells:sun'), fl('v:sun v:peach'), lambda X, z: 1. if mast(X, z) or 34 < X < 41 and .6 < z < 2.8 or X > 40 and abs(z) < 2.2 or X < 38 and z < -1.5 else .3 if abs(z) < 2 else .12, 110, avoid=((35.2, 3.2, .8), (39.8, 2.6, .8), (39.6, -3., .8), (40., 1.6, .6)))


def sleepers(w, R):
    """Steerage: here the blue butterflies spend the night, and it is always night for some of them."""
    from . import galleon_flora as V
    r = np.random.default_rng(77); B = V.Bed('gal_morphos', (13.4, float(R.floor(13.4)) + 2., .6), 7); up = lambda n: (lambda t: _unit(t - n * (t @ n)))(np.array([r.normal(0, .8), 1., r.normal(0, .8)]))
    for x, f, n in ((11.56, 1, 46), (15.44, -1, 34)):
        for _ in range(n):
            y = float(R.floor(13.) + r.uniform(.7, 3.)); W = float(R.half(x, y)); z = r.uniform(-W, W); m = np.array([float(f), 0, 0])
            if (abs(z + .4) < 1.0 if x < 12 else -.9 < z < 1.7) and y < R.floor(13.) + 2.5: continue
            B.butterfly(np.array([x, y, z]), m, up(m), r.uniform(.17, .36), r.uniform(.15, .7))
    for sd, n in ((1, 40), (-1, 16)):
        for _ in range(n): x = r.uniform(11.8, 15.2); y = float(R.floor(x) + r.uniform(.9, 3.)); m = np.array([0, -.1, -float(sd)]); B.butterfly(np.array([x, y, sd * (float(R.half(x, y)) - .02)]), m, up(_unit(m)), r.uniform(.17, .38), r.uniform(.15, .7))
    for _ in range(26): x = r.uniform(11.8, 15.2); m = np.array([0, -1., 0]); a = r.uniform(0, 6.28); B.butterfly(np.array([x, float(R.ceil(x)) - .02, r.uniform(-2.8, 3.2)]), m, np.array([math.cos(a), 0, math.sin(a)]), r.uniform(.17, .34), r.uniform(.15, .6))
    place(w, B, GROW)


# --- painted floors
def cabin_floor(X, z, Y):
    """Lozenges of bone white and oxblood under a carpet from Smyrna."""
    a, b = (X + z) / .74, (X - z) / .74; q = (np.floor(a) + np.floor(b)) % 2; e = np.minimum(np.minimum(a % 1, 1 - a % 1), np.minimum(b % 1, 1 - b % 1)); r = hsh(np.floor(a), np.floor(b), 4.); c = np.where((q > 0)[:, None], ramp('lime', 4.2 + .8 * r + .6 * noise(X * 2, z * 2)), ramp('oxblood', 2.1 + .8 * r + .6 * noise(X * 2, z * 2, 3.))); c = mixin(c, e < .04, ramp('oldoak', 1.6)); c = c * (1 - .16 * np.clip(noise(X / 1.1, z / 1.1, 6.), 0, 1))[:, None]
    dx, dz = np.abs(X - 4.7) - 2.45, np.abs(z) - 2.05; d = np.maximum(dx, dz); u, v = X - 4.7, z; k = np.floor(np.where(dx > dz, z, X) / .22) % 2
    m = d < 0; c = mixin(c, m, ramp('oxblood', 3.2 + .5 * noise(X * 7, z * 7))); c = mixin(c, m & (d > -.12), ramp('soot', 3.)); c = mixin(c, m & (d <= -.12) & (d > -.4), np.where((k > 0)[:, None], ramp('gildworn', 4.), ramp('indigo', 2.6))); c = mixin(c, m & (np.abs(d + .44) < .035), ramp('lime', 4.6)); c = mixin(c, m & (d <= -.62) & (d > -.72), ramp('gildworn', 3.6))
    p = np.hypot(u / 1.25, v / .95); t = np.arctan2(v / .95, u / 1.25); s = p / (1 + .16 * np.cos(8 * t)); inn = m & (d <= -.72); c = mixin(c, inn & (s < .98), ramp('indigo', 2.7)); c = mixin(c, inn & (np.abs(s - .98) < .045), ramp('gildworn', 4.6)); c = mixin(c, inn & (s < .62), ramp('oxblood', 4.)); c = mixin(c, inn & (np.abs(s - .62) < .035), ramp('lime', 5.)); c = mixin(c, inn & (s < .30), ramp('gildworn', 4.4)); c = mixin(c, inn & (s < .15), ramp('indigo', 3.)); fq = np.abs(np.sin(u * 7.) * np.sin(v * 7.)) > .86; c = mixin(c, inn & (s > 1.06) & fq, ramp('gildworn', 4.)); c = mixin(c, m & (np.abs(d) < .06) & (np.floor(np.where(dx > dz, z, X) / .06) % 2 == 0), ramp('vellum', 5.))
    return mossy(c, noise(X / 1.2, z / 1.1, 9.) - .15 + .3 * (np.abs(z) > 2.6), X, z, 'moss', .5)


def star_floor(X, z, Y):
    """The pilot had the sky on his ceiling and the wind rose on his floor."""
    c = ramp('oldoak', planks(X, z, .36, 71., 4.)[0] + .4); c = mixin(c, np.hypot(X - 4.6, z - .3) < 1.5, starry(X, z, 4.6, .3, 1.45, 'oldoak')); return mossy(c, noise(X / 1.2, z / 1.1, 19.) - .1 + .3 * (np.abs(z) > 2.), X, z, 'moss', .5)


def bricks_floor(X, z, Y):
    """Herring-bone of old red brick, ash before the range."""
    s = .30; a, b = X / s, z / s; i, j = np.floor(a), np.floor(b); k = (i - j) % 4; h = k < 2; u = np.where(h, a - i + (k == 1), b - j + (k == 2)); v = np.where(h, b - j, a - i); e = np.minimum(np.minimum(u, 2 - u), np.minimum(v, 1 - v)); r = hsh(np.where(h, i - (k == 1), i), np.where(h, j, j - (k == 2)), 5.); c = ramp('oxblood', 2.9 + 1.7 * (r - .4) + .5 * noise(X * 5, z * 5)) * .9 + 12.; c = mixin(c, e < .08, ramp('drift', 3.2)); c = c * (1 - .5 * np.clip((X - 37.6) / 3, 0, 1) * np.clip(.6 + noise(X, z, 3.), 0, 1))[:, None]; return mossy(c, noise(X / 1.1, z / 1.1, 29.) - .05 + .3 * (np.abs(z) > 2.6), X, z, 'moss', .45)


def deal_floor(kind, lift, seed, moss=.42): return lambda X, z, Y: mossy(ramp(kind, planks(X, z, .33, seed, 4.)[0] + lift), noise(X / 1.3, z / 1.1, seed) - .05 + .3 * (np.abs(z) > 2.4), X, z, 'moss', moss)


def armchair(w):
    """The captain's chair: turned walnut, stamped leather with brass nails, two carved finials."""
    y = Z.UPPER + 1.02; x, z = 2.62, 0.; sk = Skin('gal_in_chair', (x + .1, y + .9, .9), 3.); wood = spar('oldoak', .8, 5., -1., 3., 1); flat_ = timber('oldoak', .9, 6., 2, -2)
    def hide(P, N, u, v): a, b = (u - .5) * 2, (v - .5) * 2; e = np.maximum(np.abs(a), np.abs(b)); q = np.hypot(a, b * 1.1); f = q * (1 + .22 * np.cos(6 * np.arctan2(b, a))); c = ramp('oxblood', 3.6 + .7 * noise(P[:, 1] * 6, P[:, 2] * 6, P[:, 0]) - .9 * (np.abs(f - .55) < .06) - .9 * (f < .16)); s = np.where(np.abs(a) > np.abs(b), b, a); c = mixin(c, (e > .86) & (e < .95) & (np.abs(s * 7 - np.round(s * 7)) < .24), ramp('sun', 3.4)); return rgba(mossy(c, noise(P[:, 1] * 2.4, P[:, 2] * 2.4, 4.) - .1, P[:, 0] + P[:, 1], P[:, 2], 'moss', .42))
    for s in (-1, 1):
        sk.tube([(x + .40, y, s * .46), (x + .40, y + .10, s * .46), (x + .40, y + .16, s * .46), (x + .40, y + .42, s * .46), (x + .40, y + .52, s * .46), (x + .40, y + .84, s * .46)], [.05, .07, .045, .06, .045, .055], wood, 6)
        sk.tube([(x - .36, y, s * .46), (x - .38, y + .55, s * .46), (x - .56, y + 1.72, s * .46)], [.055, .055, .05], wood, 6); sk.tube([(x - .565, y + 1.70, s * .46), (x - .57, y + 1.77, s * .46), (x - .58, y + 1.87, s * .46), (x - .59, y + 1.98, s * .46)], [.04, .09, .07, .015], spar('gildworn', 1.2, 3., -1.), 6)
        sk.bar((x - .43, y + .88, s * .46), (x + .52, y + .84, s * .46), .13, .06, timber('oldoak', 1.2, 4., 0, -2)); sk.bar((x - .36, y + .16, s * .46), (x + .40, y + .16, s * .46), .06, .06, timber('oldoak', .6, 4., 0, -2))
    sk.bar((x + .02, y + .50, -.5), (x + .02, y + .50, .5), .86, .11, hide, up=(0, 1, 0)); sk.bar((x + .42, y + .30, -.46), (x + .42, y + .30, .46), .05, .16, flat_)
    c, V = np.array([x - .50, y + 1.24, 0]), np.array([.13, -.86, 0]); n = _unit(np.array([V[1], -V[0], 0])) * -1; sk.face(c + n * .035, (0, 0, .9), V, n, hide); sk.face(c - n * .035, (0, 0, .9), V, -n, hide); sk.bar(c - V / 2 + np.array([0, .03, -.46]), c - V / 2 + np.array([0, .03, .46]), .08, .09, flat_); sk.bar(c + V / 2 + np.array([0, 0, -.46]), c + V / 2 + np.array([0, 0, .46]), .07, .07, flat_); place(w, sk, FREE)


def floors(w):
    armchair(w)
    carpet(w, 'cabin', .4, 10.4, Z.UPPER, cabin_floor); carpet(w, 'pilot', .4, 7.4, Z.QUARTER, star_floor); carpet(w, 'galley', 34.6, 42.4, Z.UPPER, bricks_floor); carpet(w, 'steer', 11.6, 15.4, Z.UPPER, deal_floor('bleach', .1, 81.)); carpet(w, 'crew', 33.8, 42.2, Z.GUN, deal_floor('oldoak', .9, 82.)); carpet(w, 'gun', 9.6, 33.4, Z.GUN, deal_floor('oldoak', .9, 83.)); carpet(w, 'gunroom', 1.6, 8.4, Z.GUN, deal_floor('oldoak', .7, 84.)); carpet(w, 'hold', 12.6, 34.4, 2., deal_floor('oldoak', .3, 85., .3))


def facade(z, h, H, n, seed):
    """Fronts towards the open decks: white boards between fluted pilasters, a painted frieze under the edge of the deck above."""
    c = ramp('bleach', planks(z, h, .4, 100. + seed, 4.)[0] + 1.2); q = z / 1.55 + .5 * (n % 2); g = (q - np.floor(q) - .5) * 1.55; p = np.abs(g) < .19; c = mixin(c, p, ramp('bleach', 5.2 - 1.3 * (np.abs(np.abs(g) % .1 - .05) < .017) + .4 * noise(z * 6, h * 3))); c = mixin(c, np.abs(np.abs(g) - .2) < .022, ramp('drift', 1.4)); c = mixin(c, p & (np.abs(h - H + .75) < .1), ramp('gildworn', 4.6))
    fr = h > H - .62; i = np.floor(z / .62); a = np.abs(z / .62 - i - .5) * 2 + np.abs(h - H + .3) / .26; c = mixin(c, fr, ramp(('bluworn', 'redworn', 'indigo', 'verdigris')[n], 3. + .8 * noise(z * 2, h * 3, seed))); c = mixin(c, fr & (a < .9), ramp('gildworn', 4.6 - .9 * (a < .4))); c = mixin(c, (np.abs(h - H + .62) < .045), ramp('gildworn', 5.)); fl = noise(z / .8, h / .6, seed + 5) + .4 * noise(z * 4, h * 4) > .62; c = mixin(c, fr & fl, ramp('bleach', 3.6)); return damp(c, z, h, H, 110. + seed, .7, .42)
