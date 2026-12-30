"""The forest inside the ship.  Flowers, leaves and hanging sprays are small shared pictures (one sheet), stuck together to plants, and the plants
of a whole stretch of deck are baked into one model: dense growth for a handful of entities.  Plants grow plumb although the ship leans."""
import math

import numpy as np

from . import blocks as bl, rp
from . import zone_galleon as Z
from .galleon_mesh import Skin, noise, ramp, _unit, PAGE

UP = np.array([0, Z.C_, -Z.S_])                                                        # the world's upwards, in ship coordinates
SHEET = {}


def _grid(w, h): j, i = np.mgrid[0:h, 0:w]; return (i + .5) / w * 2 - 1, (j + .5) / h * 2 - 1


def _petals(n, name, size, seed, wide=.62, frill=0., eye='sun', er=.17, lift=0., deep=0.):
    """Open flower seen from the front."""
    x, y = _grid(size, size); r = np.hypot(x, y); a = np.arctan2(y, x) + seed; s = 2 * math.pi / n; b = (a % s) / s - .5; L = .98 - frill * (.5 + .5 * np.sin(a * n * 3)); m = np.abs(b) * 2 < np.sqrt(np.clip(1 - ((r / L - .52) / .5) ** 2, 0, 1)) * (wide / .62) ** .6 * 1.15 * np.clip(1.6 - r, .2, 1); m |= r < .3
    t = 2.6 + lift + 2.9 * r - deep * (r < .42) + .8 * np.cos(b * math.pi * 2) - .9 * (np.abs(b) < .05) * (r < .7) + .7 * noise(x * 3 + seed, y * 3, 2.) - .7 * (np.abs(np.abs(b) - .5) < .08); c = ramp(name, t); e = r < er; c[e] = ramp(eye, 4. - 8 * r)[e]; return np.dstack([c, m * 255.])


def _leafy(w, h, name, seed, tip=1., lobes=0):
    x, y = _grid(w, h); t = (1 - y) / 2; W = np.sin(np.clip(t, 0, 1) ** (.75 * tip) * math.pi) ** .8; W = W * (1 - lobes * .35 * (np.sin(t * 24) > .2)); m = np.abs(x) < np.maximum(W, .16 * (t < .5)); s = 3. + 1.1 * t - .9 * (np.abs(x) < 1.2 / w) + .9 * (x < 0) - .6 * (np.abs((t * 9 + np.abs(x) * 2) % 1 - .5) < .16) + .5 * noise(x * 2, t * 5, seed); return np.dstack([ramp(name, s), m * 255.])


def _frond(w, h, name, seed):
    x, y = _grid(w, h); t = (1 - y) / 2; W = np.clip(np.sin(np.clip(t * .96 + .04, 0, 1) * math.pi) ** .7, 0, 1); q = (t * h / 3.2 + np.abs(x) * 1.6) % 1; m = (np.abs(x) < W) & (q < .62) | (np.abs(x) < 1.1 / w); return np.dstack([ramp(name, 2.7 + 1.5 * t + 1.2 * (q < .25) - .6 * (np.abs(x) < 1.1 / w)), m * 255.])


def _florets(w, h, name, seed, hang=False):
    """Spike of small flowers; hang: raceme, widest at the top."""
    im = np.zeros((h, w, 4)); r = np.random.default_rng(seed); st = ramp('fresh', 3.); im[:, w // 2 - (w > 6):w // 2 + 1] = [*st, 255]
    for j in np.arange(h - 1.5 if not hang else 1.5, .5 if not hang else h - 1, -1.15 if not hang else 1.15):
        t = 1 - j / h if not hang else j / h; W = (w / 2 - .6) * (1 - t) ** .45 if t > .04 else 0
        if not hang and t < .16: continue
        for q in range(max(1, int(W * 1.3))):
            x = w / 2 + r.uniform(-W, W); k = 1.25 if t < .75 else .8; yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx + .5 - x, yy + .5 - j); m = d < k; tone = 2.9 + 2.6 * r.random() - .8 * t; im[m] = np.concatenate([ramp(name, tone - .9 * d[m] + .7), np.full((m.sum(), 1), 255.)], 1)
    return im


def _bell(w, h, name, seed):
    x, y = _grid(w, h); t = (y + 1) / 2; W = .34 + .62 * t ** 2.4; m = (np.abs(x) < W) & (t < .93 + .07 * np.cos(x * 9)); return np.dstack([ramp(name, 3. + 2.2 * t + .9 * np.cos(x * 5 + seed) - 1. * (np.abs(x) < .06) + 1.6 * (t > .9)) * (1 - .35 * np.clip(.25 - t, 0, 1) * 4)[..., None] + np.array([30, 60, 20.]) * np.clip(.22 - t, 0, 1)[..., None] * 3, m * 255.])


def _twig(w, h, name): x, y = _grid(w, h); return np.dstack([ramp(name, 3.2 + noise(x, y * 6) - .8 * x), np.full(x.shape, 255.)])


COL = ('rose', 'scarlet', 'milk', 'peach', 'azure', 'sun', 'violet')


def sheet():
    """Paints all pictures and packs them on pages gal_flora_<n>."""
    P = {}
    for q, c in enumerate(COL):
        e = 'sun' if c != 'sun' else 'oxblood'
        for v in range(3): P['f5', c, v] = _petals(5, c, 11, v * .7 + q, .66, .10, e, .18, -.2); P['f8', c, v] = _petals(9, c, 9, v * .5 + q, .5, 0, 'sun' if c != 'sun' else 'oldoak', .32, .6)
        for v in range(2): P['star', c, v] = _petals(6, c, 17, v * .5, .5, 0, 'fresh', .10, -.5, .7); P['cam', c, v] = _petals(7, c, 13, v + q, .9, .05, e, .13, -.7, .5); P['spire', c, v] = _florets(8, 32, c, 7 * q + v); P['race', c, v] = _florets(10, 36, c, 9 * q + v + 50, True); P['bell', c, v] = _bell(9, 17, c, v)
        P['tiny', c, 0] = _petals(5, c, 6, q, .7, 0, 'sun' if c != 'sun' else 'oxblood', .3, .8)
    for v, g in enumerate(('leaf2', 'leaf', 'fresh', 'moss')): P['leaf', v] = _leafy(6, 15, g, v); P['ivy', v] = _leafy(8, 9, g, v, .7); P['big', v] = _leafy(17, 27, ('leaf2', 'leaf', 'verdigris', 'leaf2')[v], v, .8, v % 2); P['frond', v] = _frond(13, 40, g, v)
    x, y = _grid(15, 19); up_ = ((x + .15) / .85) ** 2 + ((y + .30) / .66) ** 2 < 1; lo = ((x + .35) / .62) ** 2 + ((y - .52) / .47) ** 2 < 1; m = up_ | lo; e = ~((((x + .22) / .72) ** 2 + ((y + .28) / .52) ** 2 < 1) | (((x + .42) / .48) ** 2 + ((y - .48) / .34) ** 2 < 1)); c = ramp('morpho', 3.7 + 1.5 * np.cos(np.arctan2(y, x + 1.1) * 11) * .5 - 1.2 * x + .5 * noise(x * 4, y * 4)); c[e] = ramp('morpho', np.array(.2)); P['wing', 0] = np.dstack([c, m * 255.]); sp = (np.hypot(x - .58, y + .62) < .10) | (np.hypot(x - .7, y + .28) < .09) | (np.hypot(x - .1, y - .82) < .09); P['wing', 0][sp & m, :3] = 235.
    P['stem', 0] = _twig(1, 16, 'fresh'); P['wood', 0] = _twig(3, 24, 'oldoak'); P['wood', 1] = _twig(3, 24, 'drift')
    pages, x, y, rh = [np.zeros((PAGE, PAGE, 4), np.uint8)], 0, 0, 0
    for k, im in sorted(P.items(), key=lambda t: -t[1].shape[0]):
        h, w = im.shape[:2]
        if x + w + 1 > PAGE: x, y, rh = 0, y + rh + 1, 0
        if y + h + 1 > PAGE: pages.append(np.zeros((PAGE, PAGE, 4), np.uint8)); x = y = rh = 0
        pages[-1][y:y + h, x:x + w] = np.clip(im, 0, 255).astype(np.uint8); SHEET[k] = (len(pages) - 1, x, y, w, h); x += w + 1; rh = max(rh, h)
    for n, pg in enumerate(pages): m = pg[..., 3] > 0; pg[~m, :3] = np.round(pg[m][:, :3].mean(0)); rp.texture(f'item/gal_flora_{n}', pg)


class Bed(Skin):
    """Plants made of the shared pictures."""
    def __init__(self, name, at, seed): super().__init__(name, at); self.r = np.random.default_rng(seed); self.up = UP; self.glow = None

    def stamp(self, c, U, V, key, light=None):
        if key not in SHEET: key = (*key[:-1], 0)
        pg, x, y, w, h = SHEET[key]; k = 16 / PAGE; self.facet(c, U, V, ('gal_flora_%d' % pg, [x * k, y * k, (x + w) * k, (y + h) * k]), True, light=light)

    def _frame(self, d):
        """Two directions square to d."""
        a = _unit(np.cross(d, (1, 0, 0) if abs(d[0]) < .8 else (0, 0, 1))); return a, np.cross(d, a)

    def leaf(self, p, d, l, w, key, droop=.0):
        """Leaf from p in direction d."""
        d = _unit(np.asarray(d, float)); s = np.cross(d, self.up); s = _unit(s) if np.linalg.norm(s) > .05 else np.array([1., 0, 0]); s = _unit(s + self.r.normal(0, .25, 3)); self.stamp(p + d * l / 2, s * w, -d * l, key)

    def bloom(self, p, d, size, key, light=None): light = light or self.glow; a, b = self._frame(_unit(d)); g = self.r.uniform(0, 6.28); self.stamp(p, (a * math.cos(g) + b * math.sin(g)) * size, (a * math.sin(g) - b * math.cos(g)) * size, key, light)

    def dirs(self, n, lo=.0, hi=1.):
        """n directions over the upper half, lo..hi = share of up."""
        g = self.r.uniform(0, 6.28); return [(lambda e, a: _unit(np.array([math.cos(a), 0, math.sin(a)]) * math.sqrt(1 - e * e) + self.up * e))(lo + (hi - lo) * (k + .5) / n, g + 2.39996 * k) for k in range(n)]

    def stalk(self, a, b, w=.035, key=('stem', 0)): d = b - a; s = _unit(np.cross(d, self.r.normal(0, 1, 3))); self.stamp((a + b) / 2, s * w, -d, key)

    def butterfly(self, p, n, head, k, fold=.35):
        """Blue morpho sitting with open wings: n = away from what it sits on, head = where it looks."""
        n, head = _unit(np.asarray(n, float)), _unit(np.asarray(head, float)); s = np.cross(head, n)
        for q in (-1, 1): d = _unit(s * q * math.cos(fold) + n * math.sin(fold)); self.stamp(p + n * .02 + d * k * .39, d * k * .78, -head * k, ('wing', 0), light=5)
        self.stamp(p + n * .03, s * .05 * k, -head * .62 * k, ('wood', 0))

    # -- plants: p = foot, k = size
    def bush(self, p, col, k=1., kind='f5'):
        r = self.r; H = .62 * k; c = p + self.up * H * .72
        for q in range(3): self.stalk(p + np.array([r.uniform(-.06, .06), 0, r.uniform(-.06, .06)]), c + r.normal(0, .12, 3), .05, ('wood', 0))
        for d in self.dirs(15, -.35, .98): self.leaf(c + d * .22 * k, d + self.up * .15, .42 * k, .19 * k, ('leaf', int(r.integers(3))))
        for d in self.dirs(int(7 + 3 * k), -.1, .95): self.bloom(c + d * (.56 * k) + r.normal(0, .03, 3), d, (.36 if kind == 'f5' else .42) * k ** .5, (kind, col, int(r.integers(3 if kind == 'f5' else 2))))

    def spire(self, p, col, k=1.):
        r = self.r
        for d in self.dirs(6, .1, .5): self.leaf(p, d, .55 * k, .17 * k, ('leaf', int(r.integers(3))))
        for q in range(5): f = p + np.array([r.uniform(-.24, .24), 0, r.uniform(-.24, .24)]) * k; h = r.uniform(.75, 1.25) * k; t = _unit(self.up + r.normal(0, .07, 3)); a, b = self._frame(t); v = int(r.integers(2)); [self.stamp(f + t * h / 2, s * .25 * k ** .5, -t * h, ('spire', col, v)) for s in (_unit(a + b), _unit(a - b))]

    def lily(self, p, col, k=1.):
        r = self.r
        for d in self.dirs(8, .15, .7): self.leaf(p, d, .62 * k, .15 * k, ('leaf', int(r.integers(3))))
        for q in range(4):
            h = p + self.up * r.uniform(.65, 1.05) * k + np.array([r.uniform(-.28, .28), 0, r.uniform(-.28, .28)]) * k; self.stalk(p, h)
            for d in self.dirs(int(r.integers(2, 4)), .1, .55): e = h + d * .12; self.bloom(e, d, .46 * k ** .5, ('star', col, int(r.integers(2)))); self.bloom(e + d * .025, d, .12, ('tiny', 'sun', 0))

    def daisy(self, p, col, k=1.):
        r = self.r
        for d in self.dirs(7, .2, .7): self.leaf(p, d, .26 * k, .09, ('leaf', 2))
        for q in range(9): h = p + self.up * r.uniform(.28, .62) * k + np.array([r.uniform(-.34, .34), 0, r.uniform(-.34, .34)]) * k; self.stalk(p + (h - p) * np.array([.55, 0, .55]), h, .03); self.bloom(h, _unit(self.up + r.normal(0, .3, 3)), .25, ('f8', col, int(r.integers(3))))

    def fern(self, p, _=None, k=1.):
        r = self.r; g = r.uniform(0, 6.28); v = int(r.integers(3)); n = 8
        for q in range(n):
            a = g + q * 2 * math.pi / n + r.normal(0, .15); o = np.array([math.cos(a), 0, math.sin(a)]); L = r.uniform(.75, 1.05) * k; s = np.cross(self.up, o); d1 = _unit(self.up * 1.25 + o * .75); d2 = _unit(self.up * .12 + o); d3 = _unit(o - self.up * .75); pts = [p, p + d1 * L * .5, p + d1 * L * .5 + d2 * L * .42, p + d1 * L * .5 + d2 * L * .42 + d3 * L * .3]; pg, X, Y, W, H = SHEET['frond', v]; cuts = (1., .60, .26, 0.)
            for i in range(3): m = (pts[i] + pts[i + 1]) / 2; k_ = 16 / PAGE; self.facet(m, s * .34 * k, pts[i] - pts[i + 1], ('gal_flora_%d' % pg, [X * k_, (Y + H * cuts[i + 1]) * k_, (X + W) * k_, (Y + H * cuts[i]) * k_]), True)

    def broad(self, p, _=None, k=1.):
        r = self.r; v = int(r.integers(4))
        for d in self.dirs(6, .25, .8): t = p + _unit(d + self.up * .4) * .45 * k; self.stalk(p, t, .045); e = _unit(d * np.array([1, .25, 1]) - self.up * .10); self.leaf(t - e * .05, e, .72 * k, .46 * k, ('big', v))

    def cover(self, p, col, k=1.):
        r = self.r
        for q in range(9): a = r.uniform(0, 6.28); d = r.uniform(.05, .52) * k; c = p + np.array([math.cos(a) * d, 0, math.sin(a) * d]); c = c + self.up * r.uniform(.04, .13); self.leaf(c, _unit(np.array([math.cos(a), 0, math.sin(a)]) + self.up * r.uniform(.1, .6)), .18, .15, ('ivy', int(r.integers(4))))
        for q in range(9): a = r.uniform(0, 6.28); d = r.uniform(0, .55) * k; self.bloom(p + np.array([math.cos(a) * d, 0, math.sin(a) * d]) + self.up * r.uniform(.10, .22), _unit(self.up + r.normal(0, .35, 3)), .17, ('tiny', col, 0))

    def raceme(self, p, col, k=1.):
        """Hanging sprays; p = the point they hang from."""
        r = self.r
        for d in self.dirs(9, -.5, .15): self.leaf(p, d, .40 * k, .17 * k, ('leaf', int(r.integers(3))))
        for q in range(6): f = p + np.array([r.uniform(-.42, .42), 0, r.uniform(-.42, .42)]) * k; h = r.uniform(.6, 1.2) * k; a, b = self._frame(self.up); g = r.uniform(0, 1.5); v = int(r.integers(2)); [self.stamp(f - self.up * h / 2, (a * math.cos(g + e) + b * math.sin(g + e)) * .31 * k ** .5, -self.up * h, ('race', col, v)) for e in (0, math.pi / 2)]

    def raceme_strand(self, p, col, h):
        a, b = self._frame(self.up); g = self.r.uniform(0, 1.5); v = int(self.r.integers(2)); [self.stamp(p - self.up * h / 2, (a * math.cos(g + e) + b * math.sin(g + e)) * .30, -self.up * h, ('race', col, v)) for e in (0, math.pi / 2)]

    def bells(self, p, col, k=1.):
        r = self.r
        for d in self.dirs(8, -.4, .2): self.leaf(p + d * .1, d - self.up * .25, .52 * k, .21 * k, ('leaf', int(r.integers(2))))
        for q in range(4):
            f = p + np.array([r.uniform(-.45, .45), 0, r.uniform(-.45, .45)]) * k - self.up * r.uniform(.05, .3); h = r.uniform(.42, .58) * k; self.stalk(p, f); a, b = self._frame(self.up); g = r.uniform(0, 6)
            for e in range(5): t = g + e * 2 * math.pi / 5; o = a * math.cos(t) + b * math.sin(t); d = _unit(-self.up + o * .26); self.stamp(f + d * h / 2 + o * .045, np.cross(o, self.up) * .24 * k, -d * h, ('bell', col, int(e % 2)))

    def climber(self, foot, n, h, col, curve, k=1.):
        """On a wall: foot(s) -> point at height s (0..h), n = normal of the wall; curve = its direction along the wall."""
        r = self.r; x = r.uniform(-.2, .2); s = 0.
        while s < h:
            p = foot(s) + curve * x + n * .06; x2 = x + r.uniform(-.3, .3); s2 = s + r.uniform(.22, .4); q = foot(min(s2, h)) + curve * x2 + n * .06; self.stalk(p, q, .05, ('wood', 1))
            for _ in range(5): e = p + (q - p) * r.random() + curve * r.uniform(-.42, .42) * k + n * r.uniform(.01, .09); d = _unit(curve * r.uniform(-1, 1) - self.up * r.uniform(-.2, .8)); self.stamp(e, _unit(np.cross(d, n)) * .26, -d * .28, ('ivy', int(r.integers(4))))
            for _ in range(int(r.integers(1, 4))): e = p + (q - p) * r.random() + curve * r.uniform(-.38, .38) * k + n * .12; self.bloom(e, _unit(n + r.normal(0, .3, 3)), .26, ('f5', col, int(r.integers(3))))
            x, s = x2, s2


KINDS = dict(bush=Bed.bush, spire=Bed.spire, lily=Bed.lily, daisy=Bed.daisy, fern=Bed.fern, broad=Bed.broad, cover=Bed.cover)


def forest(w, name, R, tall, low, hang, climb, way, seed, step=.72, up=1., avoid=()):
    """Fills the deck of room R with plants, thick at the sides, open where way(X, Z) says so.  tall, low, hang, climb: lists of (kind, colour)."""
    from .galleon_rooms import GROW
    from .galleon_skin import place, PORTAT
    r = np.random.default_rng(seed); cs = {}
    for x, y, z, X, Zz, hf in Z.cells(w, R.x0 - .4, R.x1 + .4, R.base, .7): cs[x, z] = y - .5 * hf
    n = max(1, round((R.x1 - R.x0) / 4.6)); edges = np.linspace(R.x0, R.x1, n + 1)
    def bay(X): return min(n - 1, max(0, int((X - R.x0) / (R.x1 - R.x0) * n)))
    beds = {}
    def bed(X, sd):
        k = (bay(X), sd)
        if k not in beds: m = (edges[k[0]] + edges[k[0] + 1]) / 2; beds[k] = Bed(f'gal_bed_{name}_{"psc"[sd]}{k[0]}', (m, float(R.floor(m)) + (1.5 if sd < 2 else 2.4), (-2.2, 2.2, 0)[sd]), seed * 100 + k[0] * 3 + sd)
        return beds[k]
    for X in np.arange(R.x0 + .35, R.x1 - .2, step):
        W = float(R.half(X, R.floor(X) + .5))
        for q in np.arange(-W + .25, W - .2, step * .9):
            Xx, Zz = X + r.uniform(-.25, .25), q + r.uniform(-.2, .2); e = way(Xx, Zz)
            if r.random() < e or any(math.hypot(Xx - a, Zz - b) < c for a, b, c in avoid): continue
            fl = float(R.floor(Xx)); c = np.floor(np.array(Z.free(Xx, fl + .4, Zz))).astype(int); y = cs.get((c[0], c[2]))
            if y is None: continue
            a = np.array(Z.free(Xx, fl, Zz)); p = np.array(Z.ship(a[0] - .5, y - .5, a[2] - .5)); s = abs(Zz) / max(W, 1); B = bed(Xx, int(Zz > 0)); room = float(R.ceil(Xx)) - p[1]
            if s > .52 and e < .3: kind, col = tall[int(r.integers(len(tall)))]; KINDS[kind](B, p, col, min(room / 1.35, r.uniform(.95, 1.35) * up))
            else: kind, col = low[int(r.integers(len(low)))]; KINDS[kind](B, p, col, r.uniform(.7, 1.) * up)
    for X in np.arange(R.x0 + .7, R.x1 - .4, 1.05):                                    # from the beams
        W = float(R.half(X, R.ceil(X) - .4))
        for sd in (-1, 1):
            if not hang or r.random() > .62: continue
            z = sd * r.uniform(1.5, max(1.6, W - .5)); y = float(R.ceil(X)) - .05
            if any(math.hypot(X - a, z - b) < c for a, b, c in avoid): continue
            kind, col = hang[int(r.integers(len(hang)))]; getattr(Bed, kind)(bed(X, int(z > 0)), np.array([X, y, z]), col, r.uniform(.75, 1.05))
    for X in np.arange(R.x0 + .5, R.x1 - .3, 1.15):                                    # up the sides
        for sd in (-1, 1):
            if not climb or r.random() > .6 or any(abs(X - px) < 1.1 for px, _ in PORTAT[sd]) and R.base == Z.GUN: continue
            if (Z.big_breach if sd < 0 else Z.small_breach)(np.float64(X), np.float64(R.floor(X) + 1.5), np.float64(sd * 5.)): continue
            foot = lambda s, X=X, sd=sd: (lambda Y: np.array([X, Y, sd * float(R.half(X, Y))]))(float(R.floor(X)) + s); kind, col = climb[int(r.integers(len(climb)))]; bed(X, int(sd > 0)).climber(foot, np.array([0, 0, -sd]), float(R.H(X)) * r.uniform(.55, .98), col, np.array([1., 0, 0]))
    for B in beds.values(): place(w, B, GROW)
    return len(beds)
