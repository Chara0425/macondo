"""Plants of the Colombian Caribbean, block by block.

Every plant is a function  name(w, x, y, z, size=1.0, ...)  where (x, y, z) is the ground block under the middle of the
stem (the plant starts at y + 1; roots go into y).  w may be the World or any frame.  Every call gives another
individual (random numbers from w.w.rng).  Leaves only ever fill air and small plants, wood also cuts through leaves, so a
tree can stand beside a house without eating it.  Trunks reach down by themselves where the ground falls away.

Area functions (jungle, mountain_forest, meadow, swamp_growth, beach_growth, lawn, ...) work on the World in world
coordinates; they take a box (x0, z0, x1, z1) or a boolean mask, and `keep`, a boolean array where nothing may grow.

Red, orange and yellow leaves: oak/jungle/acacia/dark oak/mangrove leaves take the biome's foliage colour, azalea,
birch, spruce, cherry and pale oak leaves do not.  tint() gives the 4x4 columns under a crown a copy of their biome with
another foliage colour, so one tree can carry red and green leaves.  Paint the zone's biomes first, or call
retint(w) after painting them.
"""
import math

import numpy as np
from scipy import ndimage as ndi

from . import biomes
from . import blocks as bl
from .blocks import S, STATE_NAME, STATE_PROPS
from .world import X0, X1, Y0, Y1, Z0, Z1

# ------------------------------------------------------------------------------------------------ tables
_SOFT = ('short_grass', 'fern', 'tall_grass', 'large_fern', 'leaf_litter', 'wildflowers', 'pink_petals', 'bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'dandelion', 'poppy',
         'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'rose_bush', 'peony', 'lilac',
         'sunflower', 'firefly_bush', 'vine', 'moss_carpet', 'pale_moss_carpet', 'brown_mushroom', 'red_mushroom', 'hanging_roots', 'azalea', 'flowering_azalea', 'seagrass', 'tall_seagrass', 'snow',
         'small_dripleaf', 'pale_hanging_moss', 'weeping_vines', 'weeping_vines_plant', 'glow_lichen', 'resin_clump', 'spore_blossom', 'crimson_roots')
SOIL = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'pale_moss_block', 'mud', 'muddy_mangrove_roots', 'packed_mud', 'clay', 'sand', 'gravel', 'dirt_path', 'farmland', 'mycelium',
        'stone', 'andesite', 'granite', 'diorite', 'tuff', 'cobblestone', 'mossy_cobblestone')
_names = lambda *n: bl.ids_where(lambda a, p, s=set(n): a in s)
_leafy = bl.ids_where(lambda n, p: n.endswith('leaves'))
_soft = _names(*_SOFT)
_water = _names('water', 'seagrass', 'tall_seagrass', 'bubble_column')
_wet = bl.HAS_WATER
_soil = _names(*SOIL)
_plantable = _names('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'muddy_mangrove_roots', 'mycelium', 'pale_moss_block')
_wood = bl.ids_where(lambda n, p: n.endswith(('_wood', '_log', '_hyphae', '_stem')) and 'axis' in p or n in ('mangrove_roots', 'muddy_mangrove_roots'))
_R = np.zeros((5, bl.STATE_COUNT), bool)       # what a block of class k may replace: 0 leaves/ornaments, 1 wood, 2 roots in the ground, 3 anything, 4 moss on branches
_R[0] = (bl.IS_AIR | _soft) & ~_water
_R[1] = bl.IS_AIR | _soft | _leafy | _water
_R[2] = _R[1] | _soil
_R[3] = True
_R[4] = _R[1] | _wood | _names('bamboo')
_upper = bl.ids_where(lambda n, p: p.get('half') == 'upper' and not n.endswith('_door'))
_lower = bl.ids_where(lambda n, p: p.get('half') == 'lower' and not n.endswith('_door'))
_rooted = _names('short_grass', 'fern', 'tall_grass', 'large_fern', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip',
                 'white_tulip', 'pink_tulip', 'rose_bush', 'peony', 'lilac', 'sunflower', 'wildflowers', 'pink_petals', 'bush', 'firefly_bush', 'torchflower') & ~_upper      # plants that need earth below
_earth = _plantable | _names('farmland')
_WL = np.arange(bl.STATE_COUNT)                # the waterlogged twin of a state, where there is one
for _i in range(bl.STATE_COUNT):
    if STATE_NAME[_i] and STATE_PROPS[_i].get('waterlogged') == 'false': _WL[_i] = bl.with_props(_i, waterlogged=True)

L = lambda n: S(n + '_leaves[persistent=true]')
OAK, JUNGLE, ACACIA, DARK, MANGROVE, BIRCH, SPRUCE, AZALEA, FLOWER, CHERRY, PALE = (L(n) for n in (
    'oak', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'birch', 'spruce', 'azalea', 'flowering_azalea', 'cherry', 'pale_oak'))
DIRS = ((0, -1, 'north'), (1, 0, 'east'), (0, 1, 'south'), (-1, 0, 'west'))
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}

EPIPHYTE = {'fern': 6, 'short_grass': 2, 'azalea': 2, 'blue_orchid': .6, 'pink_tulip': 1, 'allium': .8, 'lily_of_the_valley': .7}

_n = np.random.default_rng(1967)
_fine = ndi.gaussian_filter(_n.standard_normal((64, 64, 64)), .8, mode='wrap'); _fine /= _fine.std()
_coarse = ndi.gaussian_filter(_n.standard_normal((64, 64, 64)), 2.2, mode='wrap'); _coarse /= _coarse.std()
_NOISE = (_coarse * .72 + _fine * .5).astype(np.float32)


def noise2(shape, sigma, rng):
    """Smooth random field, mean 0, spread 1."""
    k = max(1, int(sigma // 4)); s = (shape[0] // k + 3, shape[1] // k + 3)
    f = ndi.gaussian_filter(rng.standard_normal(s), sigma / k, mode='wrap')
    if k > 1: f = ndi.zoom(f, k, order=1)
    f = f[:shape[0], :shape[1]]
    return (f - f.mean()) / (f.std() + 1e-9)


def _mix(rng, m, n):
    """n states drawn from a mix {state: weight}, or one state repeated."""
    if not isinstance(m, dict): return np.full(n, S(m))
    ids = np.array([S(k) for k in m]); p = np.array(list(m.values()), float)
    return ids[rng.choice(len(ids), size=n, p=p / p.sum())]


def _patch(m, u):
    """States of a mix picked by a smooth field u in 0..1."""
    c = np.cumsum(list(m.values())) / sum(m.values()); return np.array([S(k) for k in m])[np.minimum(np.searchsorted(c, u), len(m) - 1)]


# ------------------------------------------------------------------------------------------------ a plant being drawn
class Plant:
    """Small block array around (0, 0, 0) = the ground block; put() stamps it. Also remembers which cells are wood."""

    def __init__(self, rng, r=12, h=24, deep=6):
        self.rng, self.r, self.deep = rng, r, deep
        self.a = np.zeros((h + deep + 1, 2 * r + 1, 2 * r + 1), np.uint16)
        self.k = np.zeros(self.a.shape, np.uint8)
        self.o = rng.integers(0, 64, 3)

    def ok(self, x, y, z): return abs(x) <= self.r and abs(z) <= self.r and -self.deep <= y < self.a.shape[0] - self.deep

    def set(self, x, y, z, s, cls=0):
        if self.ok(x, y, z): self.a[y + self.deep, z + self.r, x + self.r] = S(s); self.k[y + self.deep, z + self.r, x + self.r] = cls

    def get(self, x, y, z): return int(self.a[y + self.deep, z + self.r, x + self.r]) if self.ok(x, y, z) else 0

    def _grid(self, lo, hi):
        lo = [max(int(math.floor(v)), m) for v, m in zip(lo, (-self.r, -self.deep, -self.r))]
        hi = [min(int(math.ceil(v)), m) for v, m in zip(hi, (self.r, self.a.shape[0] - self.deep - 1, self.r))]
        sl = (slice(lo[1] + self.deep, hi[1] + self.deep + 1), slice(lo[2] + self.r, hi[2] + self.r + 1), slice(lo[0] + self.r, hi[0] + self.r + 1))
        y, z, x = np.mgrid[lo[1]:hi[1] + 1, lo[2]:hi[2] + 1, lo[0]:hi[0] + 1].astype(np.float32) if all(b >= a for a, b in zip(lo, hi)) else np.zeros((3, 0, 0, 0), np.float32)
        return sl, x, y, z

    def _noise(self, shape):
        o = self.rng.integers(0, 64, 3)
        return _NOISE[np.ix_(*[(np.arange(n) + k) % 64 for n, k in zip(shape, o)])]

    # -- wood
    def limb(self, pts, r0, r1, wood, cls=1, joined=False):
        """Branch or trunk along points (x, y, z), radius running from r0 to r1. Bark on all sides; the grain follows the branch.
        joined: thin branches never step over a corner (for bare trees, where one would see it; upright stems never do)."""
        pts = [np.array(p, float) for p in pts]
        seg = [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])]; total = sum(seg) or 1; done = 0; last = None
        for a, b, l in zip(pts, pts[1:], seg):
            n = max(1, int(math.ceil(max(abs(b - a)) * 1.0))) if max(r0, r1) < .8 else max(1, int(l * 2))
            d = b - a; ax = 'xyz'[int(np.argmax(np.abs(d)))]; ids = wood if isinstance(wood, dict) else {wood: 1}
            for i in range(n + 1):
                p = a + d * i / n; r = r0 + (r1 - r0) * (done + l * i / n) / total
                if r < .8:
                    c = [int(round(v)) for v in p]
                    if (joined or ax == 'y') and last: self.twig(last, c, S(self._pick(ids), axis=ax), cls)
                    self.set(*c, S(self._pick(ids), axis=ax), cls); last = c; continue
                sl, x, y, z = self._grid(p - r - 1, p + r + 1)
                m = (x - p[0]) ** 2 + ((y - p[1]) * 1.0) ** 2 + (z - p[2]) ** 2 <= r * r
                c = int(m.sum())
                v = np.array([S(k, axis=ax) for k in ids]); w = np.cumsum(list(ids.values())) / sum(ids.values())
                n_ = _NOISE[tuple((np.rint(q[m]).astype(int) + int(o)) % 64 for q, o in zip((y, z, x), self.o))]        # patches, not pepper
                self.a[sl][m] = v[np.minimum(np.searchsorted(w, np.clip(n_ * .28 + .5, 0, .999)), len(v) - 1)]; self.k[sl][m] = cls
            done += l

    def twig(self, a, b, s, cls=1):
        """Thin branch of fences: always steps sideways or up, never diagonally, so the pieces join."""
        p = [int(round(v)) for v in a]; q = [int(round(v)) for v in b]; self.set(*p, s, cls)
        while p != q:
            i = max(range(3), key=lambda j: abs(q[j] - p[j]) + self.rng.random() * .9); p[i] += 1 if q[i] > p[i] else -1
            if self.get(*p) == 0 or _leafy[self.get(*p)]: self.set(*p, s, cls)

    def frond(self, c, ang, length, rise, droop, leaf, fringe=.0, start=0):
        """One arching palm leaf from c: rises first, then bends over. fringe: chance of leaflets hanging below each piece."""
        n = int(length * 3); last = None; side = 'x' if abs(math.cos(ang)) > abs(math.sin(ang)) else 'z'
        for i in range(start, n + 1):
            t = i / n; h = length * (t - .12 * t * t) * .98; yy = c[1] + 4 * rise * t * (1 - t) * .95 - droop * t ** 2.2
            q = (int(round(c[0] + h * math.cos(ang))), int(round(yy)), int(round(c[2] + h * math.sin(ang))))
            if q == last: continue
            if self.get(*q) == 0: self.set(*q, leaf if not isinstance(leaf, dict) else int(_mix(self.rng, leaf, 1)[0]))
            if last and t > .35 and self.rng.random() < fringe and self.get(q[0], q[1] - 1, q[2]) == 0 and self.ok(q[0], q[1] - 1, q[2]):
                self.set(q[0], q[1] - 1, q[2], S('vine', **({'north': True, 'south': True} if side == 'x' else {'east': True, 'west': True})))
            last = q
        return last

    def epiphytes(self, chance=.12, ymin=5, moss=.5):
        """Gardens on the upper side of branches: moss with ferns, orchids and bromeliads."""
        y = np.arange(self.a.shape[0])[:, None, None] - self.deep
        m = (self.k == 1) & _wood[self.a] & self._nb(self.a == 0, 1, 0, 0) & self._nb(self.a == 0, 2, 0, 0) & (y >= ymin)
        for yy, zz, xx in self._spots(m, chance):
            u = self.rng.random()
            if u < moss: self.a[yy, zz, xx] = S('moss_block'); self.k[yy, zz, xx] = 4; self.a[yy + 1, zz, xx] = int(_mix(self.rng, EPIPHYTE, 1)[0])
            elif u < moss + .3: self.a[yy + 1, zz, xx] = S('moss_carpet')
            else: self.a[yy + 1, zz, xx] = int(_mix(self.rng, {'azalea': 3, 'flowering_azalea': 2}, 1)[0])
        return self

    def fruit(self, age, chance=.04, ymin=2, host=None):
        """Cocoa pods hung on the side of leaves (or of `host` blocks): age 0 green, 1 yellowish, 2 orange. A list picks at random."""
        h = (_leafy if host is None else host)[self.a]; y = np.arange(self.a.shape[0])[:, None, None] - self.deep
        for dx, dz, f in DIRS:
            for yy, zz, xx in self._spots((self.a == 0) & self._nb(h, 0, dz, dx) & self._nb(self.a == 0, -1, 0, 0) & (y >= ymin), chance):
                self.a[yy, zz, xx] = S('cocoa', facing=f, age=int(self.rng.choice(np.atleast_1d(age))))
        return self

    def _pick(self, ids):
        k = list(ids); w = np.array(list(ids.values()), float); return k[self.rng.choice(len(k), p=w / w.sum())]

    # -- leaves
    def blob(self, cx, cy, cz, rx, ry, rz=None, leaf=None, rough=.3, gap=.06, under=.55, hollow=.0, only=None):
        """Cloud of leaves: an ellipsoid with a ragged skin and a flat belly (under = share of ry below the middle).
        leaf = (dark, middle, light): three mixes, from the shaded belly to the sunny top."""
        rz = rx if rz is None else rz
        sl, x, y, z = self._grid((cx - rx * 1.4, cy - ry * under - 1, cz - rz * 1.4), (cx + rx * 1.4, cy + ry * 1.4 + 1, cz + rz * 1.4))
        if x.size == 0: return
        ny = (y - cy) / np.where(y >= cy, ry, max(ry * under, .45)); n = self._noise(x.shape)
        d = np.sqrt(((x - cx) / rx) ** 2 + ny ** 2 + ((z - cz) / rz) ** 2)
        m = (d + rough * n * .6 < 1) & (self.rng.random(x.shape) > gap) & (self.a[sl] == 0)
        if hollow: m &= (d > hollow) | (self.rng.random(x.shape) < .25)
        t = np.clip(ny, -1, 1) * .6 + n * .22 + self.rng.normal(0, .16, x.shape)
        dark, mid, light = leaf
        u = np.clip(self._noise(x.shape) * .3 + .5 + self.rng.normal(0, .05, x.shape), 0, .999)          # kinds of leaf come in patches
        ids = np.where(t < -.18, _patch(dark, u), np.where(t < .42, _patch(mid, u), _patch(light, u)))
        self.a[sl][m] = ids[m]; self.k[sl][m] = 0

    # -- finishing touches (all look at the finished array)
    def _nb(self, m, dy, dz, dx):
        """m shifted: value of the neighbour at (dy, dz, dx)."""
        o = np.zeros_like(m); H, D, W = m.shape
        o[max(0, -dy):H - max(0, dy), max(0, -dz):D - max(0, dz), max(0, -dx):W - max(0, dx)] = m[max(0, dy):H + min(0, dy), max(0, dz):D + min(0, dz), max(0, dx):W + min(0, dx)]
        return o

    def _spots(self, m, chance):
        q = np.argwhere(m & (self.rng.random(m.shape) < chance)); self.rng.shuffle(q); return q

    def vines(self, chance=.05, lo=2, hi=7, ymin=2, on='leaves', stop=1):
        """Curtains of vine from the skirts of the crown (on='leaves') or up the trunk (on='wood')."""
        host = _leafy[self.a] if on == 'leaves' else _wood[self.a]
        y = np.arange(self.a.shape[0])[:, None, None] - self.deep
        for dx, dz, f in DIRS:
            m = (self.a == 0) & self._nb(host, 0, dz, dx) & (y >= ymin)
            if on == 'leaves': m &= ~self._nb(host, -1, 0, 0) & ~self._nb(host, -1, dz, dx)
            for yy, zz, xx in self._spots(m, chance):
                s = S('vine', **{f: True})
                for i in range(int(self.rng.integers(lo, hi + 1))):
                    if yy - i < self.deep + stop or self.a[yy - i, zz, xx]: break
                    self.a[yy - i, zz, xx] = s
        return self

    def hang(self, state, chance=.03, under=None, length=1, ymin=3):
        """Hang something under leaves or wood: state, or (body, tip) for columns of a random length up to `length`."""
        host = (_leafy | _wood)[self.a] if under is None else under[self.a]
        y = np.arange(self.a.shape[0])[:, None, None] - self.deep
        m = (self.a == 0) & self._nb(host, 1, 0, 0) & (y >= ymin)
        for yy, zz, xx in self._spots(m, chance):
            n = int(self.rng.integers(1, length + 1)); body, tip = state if isinstance(state, tuple) else (state, state)
            free = 0
            while free < n and yy - free > self.deep + 1 and self.a[yy - free, zz, xx] == 0: free += 1
            for i in range(free): self.a[yy - i, zz, xx] = S(tip if i == free - 1 else body)
        return self

    def top(self, state, chance=.03, host=None, ymin=1):
        """Put something on top of leaves or wood."""
        h = (_leafy if host is None else host)[self.a]
        y = np.arange(self.a.shape[0])[:, None, None] - self.deep
        m = (self.a == 0) & self._nb(h, -1, 0, 0) & (y >= ymin); q = self._spots(m, chance)
        if len(q): self.a[q[:, 0], q[:, 1], q[:, 2]] = _mix(self.rng, state, len(q))
        return self

    def stamp(self):
        y, z, x = np.nonzero(self.a); ids = self.a[y, z, x].astype(np.int64); k = self.k[y, z, x].copy()
        y = y - self.deep; z = z - self.r; x = x - self.r
        k[(k == 1) & (y <= 0)] = 2
        f = (k == 1) & (y == 1)
        return Stamp(x, y, z, ids, k, (x[f], z[f], ids[f]))

    def put(self, w, x, y, z): self.stamp().put(w, x, y, z); return self


class Stamp:
    """A finished plant as flat arrays, quick to copy many times."""

    def __init__(self, x, y, z, ids, k, foot):
        self.x, self.y, self.z, self.ids, self.k, self.foot = x, y, z, ids, k, foot
        self.radius = float(np.sqrt((x.astype(float) ** 2 + z ** 2).max())) if len(x) else 0; self.height = int(y.max()) if len(y) else 0

    def put(self, w, x, y, z, turns=None, mirror=None, keep=None, clear=6):
        """Stamp with the stem at (x, y, z). keep: boolean [z, x] of the whole map: there, nothing within `clear` blocks above the ground."""
        c = w if turns is None else w.frame(x, y, z, turns, bool(mirror))
        if turns is not None: x = y = z = 0
        _stamp(c, self.x + x, self.y + y, self.z + z, self.ids, self.k, keep, clear)
        fx, fz, fi = self.foot
        for d in range(0, -6, -1):                       # the trunk goes on downwards until it meets the ground
            if not len(fx): break
            m = _stamp(c, fx + x, np.full(len(fx), y + d), fz + z, fi, np.full(len(fx), 1), keep, 999)
            fx, fz, fi = fx[m], fz[m], fi[m]


def _world(c, xs, ys, zs):
    X, Z = (-xs if c.mir else xs), zs
    for _ in range(c.k): X, Z = -Z, X
    return X + c.ox, ys + c.oy, Z + c.oz


def _stamp(c, xs, ys, zs, ids, k, keep=None, clear=0):
    """Write blocks by class (see _R), waterlogging what stands in water. Returns which ones were written."""
    X, Y, Z = _world(c, xs, ys, zs); a = c.w.a
    ok = (X >= X0) & (X < X1) & (Y >= Y0) & (Y < Y1) & (Z >= Z0) & (Z < Z1)
    X, Y, Z = np.where(ok, X, X0) - X0, np.where(ok, Y, Y0) - Y0, np.where(ok, Z, Z0) - Z0
    cur = a[Y, Z, X]; ok &= _R[k, cur]
    if keep is not None: ok &= ~(keep[Z, X] & (Y + Y0 <= c.w.height[Z, X] + clear))
    ids = c.rot[ids]; ids = np.where(_wet[cur], _WL[ids], ids)
    Y, Z, X = Y[ok], Z[ok], X[ok]; a[Y, Z, X] = ids[ok]
    for d in (0, 1): u = np.minimum(Y + d, Y1 - Y0 - 1); m = _rooted[a[u, Z, X]] & ~_earth[a[u - 1, Z, X]]; a[u[m], Z[m], X[m]] = 0       # nothing stands on wood or stone
    for d in (1, 2): u = np.minimum(Y + d, Y1 - Y0 - 1); m = _upper[a[u, Z, X]] & ~_lower[a[u - 1, Z, X]]; a[u[m], Z[m], X[m]] = 0       # no halves of tall plants left over
    u = np.maximum(Y - 1, 0); m = _lower[a[u, Z, X]] & ~_upper[a[Y, Z, X]]; a[u[m], Z[m], X[m]] = 0
    return ok


# ------------------------------------------------------------------------------------------------ leaf colours by biome
TINTS = {'red': 0xFF3A1C, 'orange': 0xFF7A1C, 'yellow': 0xFFD21E, 'magenta': 0xFF2E9E, 'bluegrass': None}
TINTED = {}                     # name of a tinted biome -> name of the biome it is a copy of (for whoever writes the datapack)


def tint(w, x, z, r, kind='red', remember=True):
    """Give the 4x4 columns within r of (x, z) another foliage colour. kind: red, orange, yellow, magenta (leaves), bluegrass (grass)."""
    X, _, Z = w.pt(x, 0, z); W = w.w
    if remember: W.__dict__.setdefault('tints', []).append((X, Z, r, kind))
    for cz in range((Z - int(r) - Z0) // 4, (Z + int(r) - Z0) // 4 + 1):
        for cx in range((X - int(r) - X0) // 4, (X + int(r) - X0) // 4 + 1):
            if not (0 <= cz < 256 and 0 <= cx < 256) or math.hypot(cx * 4 + 1.5 + X0 - X, cz * 4 + 1.5 + Z0 - Z) > r + 1: continue
            _tint_cell(W, cz, cx, kind)


def _tint_cell(W, cz, cx, kind):
    base = W.biome_names[W.biome[cz, cx]]
    if base in TINTED: base = TINTED[base]
    name = 'macondo:' + base.split(':')[-1] + '_' + kind
    if name not in biomes.render.BIOME_COLORS:
        g, f, wa = biomes.render.BIOME_COLORS[base]
        if kind == 'bluegrass': g = 0x56A79B
        biomes.own(name[8:], g, TINTS[kind] or f, wa); TINTED[name] = base
        from . import mechanics                                                # same sky and sound as the biome it is a copy of
        if base[8:] in mechanics._AIR: mechanics._AIR[name[8:]] = mechanics._AIR[base[8:]]
    if name not in W.biome_names: W.biome_names.append(name)
    W.biome[cz, cx] = W.biome_names.index(name)


def retint(w):
    """Apply all remembered tints again, after the zone biomes have been painted over them."""
    for X, Z, r, kind in w.w.__dict__.get('tints', []): tint(w.w, X, Z, r, kind, remember=False)


_GREENS = [({DARK: 2, MANGROVE: 2}, {JUNGLE: 3, OAK: 1}, {JUNGLE: 2, ACACIA: 2}), ({MANGROVE: 1}, {MANGROVE: 1, DARK: 2}, {OAK: 1, JUNGLE: 1}), ({DARK: 1, BIRCH: 1}, {AZALEA: 2, OAK: 1}, {AZALEA: 3, JUNGLE: 1}),
           ({SPRUCE: 1, DARK: 1}, {DARK: 1, OAK: 2}, {ACACIA: 1}), ({BIRCH: 1}, {BIRCH: 1, OAK: 2}, {JUNGLE: 1})]


# ------------------------------------------------------------------------------------------------ street and yard trees
def _fan(rng, n, jitter=.25):
    """n directions around the compass, unevenly spaced."""
    a0 = rng.uniform(0, 2 * math.pi)
    return [a0 + 2 * math.pi * (i + rng.uniform(-jitter, jitter)) / n for i in range(n)]


def _rng(w, rng): return w.w.rng if rng is None else rng


def almond(w, x, y, z, size=1.0, old=False, limewash=False, autumn=.35, rng=None):
    """Tropical almond (Terminalia catappa): flat tiers of leaves one above the other like a pagoda, clear stem of 4-5 blocks.
    Size 1: 11-14 high, crown 11-12 wide (.75: 8-10 high, 9 wide). autumn: share of the crown with red and orange leaves (0 = none; this colours the 4x4
    columns under that side of the crown). old=True: the dusty, half broken tree of the later years. limewash: white-painted
    foot. Origin: ground under the stem."""
    r = _rng(w, rng); p = Plant(r, int(9 * size) + 3, int(18 * size) + 5)
    bark = 'pale_oak_wood' if old else 'acacia_wood'
    leaf = (({AZALEA: 1, BIRCH: 2}, {AZALEA: 3, PALE: 2}, {AZALEA: 2, PALE: 3}) if old else ({MANGROVE: 1, AZALEA: 1, BIRCH: 1}, {AZALEA: 5, BIRCH: 1}, {AZALEA: 1}))
    stem = 5 if size >= .9 else 4; tiers = max(2, int(round(3.1 * size + r.uniform(-.3, .55))))
    lean = r.uniform(-1, 1, 2); hs = [stem + 1 + i * 3 - max(0, i - 2) * .6 for i in range(tiers)]; top = hs[-1] + 1
    axis = lambda yy: (lean[0] * (yy / top) ** 1.5, lean[1] * (yy / top) ** 1.5)
    p.limb([(axis(t)[0], t, axis(t)[1]) for t in np.linspace(0, top, 6)], .5, .5, bark)
    for dx, dz, f in DIRS:                                                    # flared foot
        if r.random() < .8: p.set(dx, 0, dz, S(bark), 1)
        if old and not limewash and r.random() < .5: p.set(dx, 1, dz, S(bark), 1)
    warm = r.uniform(0, 2 * math.pi)
    for i, h in enumerate(hs):
        R = (5.9 - 1.35 * i) * size * r.uniform(.93, 1.06); cx, cz = axis(h)
        n = max(3, int(round(5.4 - .7 * i)))
        for a in _fan(r, n, .16):
            c, s = math.cos(a), math.sin(a)
            if old and r.random() < .33:                                       # broken stump of a branch
                p.limb([(cx, h, cz), (cx + 2 * c, h, cz + 2 * s)], .5, .5, bark); continue
            q = R * r.uniform(.84, 1.06)
            p.limb([(cx, h, cz), (cx + q * .5 * c, h, cz + q * .5 * s)], .5, .5, bark)
            for u, rad in ((.5, .32), (.85, .30)):
                rr = max(1.2, R * rad * r.uniform(.9, 1.15)) * (.85 if old else 1)
                p.blob(cx + q * u * c, h + .1, cz + q * u * s, rr, .92, None, leaf, .28, .18 if old else .03, .4)
        if i == len(hs) - 1: p.blob(cx, h + 1.1, cz, 1.6 * size, 1.1, None, leaf, .3, .05, .6)
    if old: p.hang(S('hanging_roots'), .03).hang(('pale_hanging_moss[tip=false]', 'pale_hanging_moss[tip=true]'), .05, None, 3)
    if autumn:                                                                # one side of the tree is turning
        zz, xx = np.mgrid[-p.r:p.r + 1, -p.r:p.r + 1]
        d = np.cos(np.arctan2(zz, xx) - warm); side = (d > 1 - 2 * autumn)[None] & (np.hypot(xx, zz) > 1.5)[None]
        m = _leafy[p.a] & side & (p._noise(p.a.shape) > .1); p.a[m] = _mix(r, {OAK: 3, JUNGLE: 2, ACACIA: 1}, int(m.sum()))
    if limewash:
        m = p.k[p.deep + 1:p.deep + 3] == 1; p.a[p.deep + 1:p.deep + 3][m] = S('stripped_pale_oak_wood')
    p.put(w, x, y, z)
    if autumn:
        c = p.r * .55; tint(w, int(round(x + c * math.cos(warm))), int(round(z + c * math.sin(warm))), c * .9, 'red')


def chestnut(w, x, y, z, side='south', size=1.0, rope=True, rng=None):
    """The gigantic chestnut of the Buendia yard: trunk 5 thick on a skirt of roots, crown about 32 wide, 28 high, branches
    start at 7 so the yard below stays open. On `side` (south or north) the bark is flat and worn, with ropes and a little stool
    where the old man is tied (block displays, not drawn by the renderer), deep leaf litter all round. Returns {'man': (x, y, z, yaw)}: where to put him, back to the bark. Origin: ground under the trunk."""
    r = _rng(w, rng); p = Plant(r, int(19 * size) + 3, int(31 * size) + 5)
    bark = {'oak_wood': 5, 'mangrove_wood': 1}
    greens = [({DARK: 2, MANGROVE: 3}, {JUNGLE: 3, OAK: 2}, {JUNGLE: 2, ACACIA: 2}), ({MANGROVE: 1}, {OAK: 1, DARK: 1}, {AZALEA: 2, JUNGLE: 2}), ({DARK: 1}, {JUNGLE: 1, ACACIA: 1}, {ACACIA: 1, OAK: 1})]
    f = 1 if side == 'south' else -1; k = size
    p.limb([(0, 0, 0), (0, 2, 0), (.3, 6, -.2 * f), (0, 10 * k, -.3 * f), (.5, 16 * k, 0)], 2.75, 1.4, bark)
    p.limb([(0, 0, 0), (0, 2.2, 0)], 3.1, 2.4, bark)
    for a in _fan(r, 11, .3):                                                 # roots, none on the man's side
        if f * math.sin(a) > .72: continue
        l = r.uniform(4.5, 8.5); b = a + r.uniform(-.35, .35); c, s = math.cos(a), math.sin(a); e = (l * math.cos(b), l * math.sin(b))
        p.limb([(1.9 * c, 2.6, 1.9 * s), (3 * c, 1.2, 3 * s), (.62 * e[0], .5, .62 * e[1])], 1.0, .8, bark)
        p.limb([(.55 * e[0], 1, .55 * e[1]), (.8 * e[0], .6, .8 * e[1]), (e[0], 0, e[1]), (e[0] * 1.2, 0, e[1] * 1.2)], .5, .5, bark)
    tips = []
    for i, a in enumerate(_fan(r, 7, .16)):                                   # great limbs, low and wide, leaving the trunk at different heights
        l = r.uniform(10.5, 13) * k; h = (6.2 + 1.9 * (i % 3) + r.uniform(-.4, .4)) * k; up = r.uniform(12.2, 14.6) * k - h; c, s = math.cos(a), math.sin(a); b = a + r.uniform(-.25, .25)
        m = (l * .55 * c, h + up * .5, l * .55 * s); e = (l * math.cos(b), h + up, l * math.sin(b))
        p.limb([(0, h - .6, 0), (l * .28 * c, h + .1, l * .28 * s), m, e], 1.05, .5, bark); tips.append((e, 3.9))
        for j in (-1, 1):                                                     # side branches
            g = b + j * r.uniform(.36, .55); q = l * r.uniform(.72, .98); t = (q * math.cos(g), h + up * r.uniform(.75, 1.25), q * math.sin(g))
            p.limb([m, t], .5, .5, bark); tips.append((t, 3.1))
    for i, a in enumerate(_fan(r, 6, .16)):                                   # upper storey
        l = r.uniform(5.5, 8) * k; h = r.uniform(17, 20) * k; e = (l * math.cos(a), h, l * math.sin(a)); p.limb([(.2, 12 * k, 0), (e[0] * .5, h - 2.5, e[2] * .5), e], 1.0, .5, bark); tips.append((e, 3.6))
    for a in _fan(r, 3): e = (2.6 * math.cos(a) * k, r.uniform(23, 25) * k, 2.6 * math.sin(a) * k); p.limb([(.5, 15.5 * k, 0), e], .9, .5, bark); tips.append((e, 3.4))
    for (cx, cy, cz), q in tips:                                              # every branch carries its own cloud, sky between them
        leaf = greens[r.integers(3)]; q *= k * r.uniform(.92, 1.12); p.blob(cx, cy + .5, cz, q, q * .56, None, leaf, .36, .05, .5, .4)
        for _ in range(3): g = r.uniform(0, 2 * math.pi); p.blob(cx + q * math.cos(g), cy + r.uniform(-.6, .9), cz + q * math.sin(g), q * .45, q * .32, None, leaf, .35, .08, .6)
    p.epiphytes(.05, 6); p.hang('hanging_roots', .006, _wood, 1, 6); p.vines(.012, 2, 6, 5)
    zf = 3                                                                    # flat worn bark where he sits
    for yy in range(1, 5):
        for xx in (-1, 0, 1):
            p.set(xx, yy, f * (zf - 1), S('mangrove_wood'), 1); p.set(xx, yy, f * zf, S('air'), 0); p.a[yy + p.deep, f * zf + p.r, xx + p.r] = 0
    p.set(0, 2, f * (zf - 1), S('stripped_dark_oak_wood'), 1); p.set(0, 3, f * (zf - 1), S('stripped_dark_oak_wood'), 1)
    st = p.stamp(); st.put(w, x, y, z)
    for zz in range(1, 7):                                                    # trodden earth
        for xx in range(-4, 5):
            Z = z + f * (zf - 1 + zz)
            if xx * xx + (zz - 1) ** 2 < 15 + r.uniform(-6, 5) and w.name(x + xx, y, Z) in SOIL: w.set(x + xx, y, Z, r.choice(['coarse_dirt', 'packed_mud', 'rooted_dirt', 'coarse_dirt', 'dirt_path']))
    for _ in range(int(420 * k * k)):                                         # it sheds a deep litter
        a, d = r.uniform(0, 6.3), 15 * k * math.sqrt(r.random()); xx, zz = int(round(x + d * math.cos(a))), int(round(z + d * math.sin(a))); yy = w.ground(xx, zz)
        if w.is_air(xx, yy + 1, zz) and STATE_NAME[w.get(xx, yy, zz)] in _PETAL_SOIL + ('packed_mud',): w.set(xx, yy + 1, zz, S('leaf_litter', facing=DIRS[r.integers(4)][2], segment_amount=int(r.integers(1, 5))))
    man = (x + .5, y + 1, z + (zf + .2 if f > 0 else -zf + .8), 0 if f > 0 else 180)
    w.block_display(x + 1.75, y + 1, z + .5 + f * (zf + .1), 'spruce_planks', (.42, .36, .42), 14)            # his stool
    if rope:
        face = z + (zf if f > 0 else 1 - zf); t = 'stripped_birch_log'
        for i, h in enumerate((.72, .98, 1.22, 1.3)):
            yy = y + 1 + h
            w.block_display(x + .5, yy, face + f * .36, t, (1.1, .055, .055))                              # across his chest
            for q in (-1, 1):
                w.block_display(x + .5 + q * .55, yy, face + f * .19, t, (.055, .055, .36)); w.block_display(x + .5 + q * 1.71, yy, face + f * .03, t, (2.37, .055, .055))                 # along the bark and in behind the first root
    return {'man': man}


def palm_shelter(w, x, y, z, width=5, fresh=.8, rng=None):
    """Palm-leaf shelter: a little gable of overlapping leaves on six crooked poles (built over the old man under the chestnut).
    width (odd) along x plus one block of eaves, 7 deep with the eaves, ridge along x at 5 high, 3 high at the eaves, open all round.
    fresh: share of green leaves, the rest hang torn. Origin: ground block in the middle."""
    r = _rng(w, rng); a = width // 2; post = 'jungle_fence'
    for xx in (-a, a):
        for zz, h in ((-2, 3), (2, 3), (0, 4)): w.fill(x + xx, y + 1, z + zz, x + xx, y + h, z + zz, post)
    w.fill(x - a, y + 4, z, x + a, y + 4, z, post)
    for zz in (-2, 2): w.fill(x - a, y + 3, z + zz, x + a, y + 3, z + zz, post)
    for xx in range(-a - 1, a + 2):
        w.set(x + xx, y + 5, z, S('big_dripleaf', facing='east' if r.random() < .5 else 'west', tilt='none'))
        for f, q in (('south', 1), ('north', -1)):
            for i in (1, 2, 3):
                if r.random() < (.02, .05, .16)[i - 1]: continue
                w.set(x + xx, y + 6 - i, z + q * i, S('big_dripleaf', facing=f, tilt='full' if r.random() < .9 else 'partial'))
            if r.random() > fresh and w.is_air(x + xx, y + 2, z + q * 3): w.set(x + xx, y + 2, z + q * 3, r.choice(['hanging_roots', 'pale_hanging_moss']))


def ceiba(w, x, y, z, size=1.0, vines=True, rng=None):
    """Ceiba, the giant of the forest: grey column on thin buttress walls, umbrella crown of flat clouds, gardens on the limbs.
    Size .8-1.2 = 30-45 high, crown 30-36 wide, buttresses reach 7 from the middle. Origin: ground under the trunk."""
    r = _rng(w, rng); H = 37 * size; p = Plant(r, int(20 * size) + 3, int(H) + 8)
    bark = {'acacia_wood': 5, 'pale_oak_wood': 3}; leaf = ({DARK: 2, MANGROVE: 2}, {JUNGLE: 2, OAK: 2}, {ACACIA: 2, AZALEA: 1})
    sway = r.uniform(-1.4, 1.4, 2); ax = lambda t: (sway[0] * math.sin(t * 2.4), sway[1] * math.sin(t * 2.4))
    p.limb([(*ax(t)[:1], t * H * .8, ax(t)[1]) for t in np.linspace(0, 1, 9)], 1.75, 1.15, bark)
    for a in _fan(r, 7, .2):                                                  # buttresses: thin walls with a hollow curve
        l = r.uniform(5.2, 7.2); top = r.uniform(7, 11) * size; bend = r.uniform(-.35, .35); last = None
        for d in np.arange(1.2, l + 3.5, .34):
            b = a + bend * (d / l) ** 1.6; q = (int(round(d * math.cos(b))), int(round(d * math.sin(b)))); hh = top * max(0, 1 - (d - 1) / l) ** 1.7
            cells = [q] + ([(q[0], last[1])] if last and q[0] != last[0] and q[1] != last[1] else [])
            for cx, cz in cells:
                for yy in range(-1, int(round(hh)) + 1): p.set(cx, yy, cz, S('acacia_wood', axis='y'), 1)
            last = q
    limbs = []
    for h0, n, l0, up in ((.55, 5, 13.5, 3.5), (.68, 5, 11.5, 5), (.8, 5, 7.5, 6)):
        for a in _fan(r, n, .22):
            h = H * h0 + r.uniform(-1.5, 1.5); l = l0 * size * r.uniform(.85, 1.12); u = up * size * r.uniform(.8, 1.2); c, s = math.cos(a), math.sin(a); g = a + r.uniform(-.3, .3); o = ax(h / H / .8)
            m = (o[0] + l * .5 * c, h + u * .35, o[1] + l * .5 * s); e = (l * math.cos(g), h + u, l * math.sin(g))
            p.limb([(o[0], h - 1, o[1]), m, e], .95, .5, bark); limbs.append((e, 3.7))
            for j in (-1, 1):
                b = g + j * r.uniform(.35, .6); q = l * r.uniform(.7, 1); t = (q * math.cos(b), h + u * r.uniform(.8, 1.2), q * math.sin(b)); p.limb([m, t], .55, .5, bark); limbs.append((t, 2.9))
    limbs.append(((ax(1)[0], H * .8 + 6 * size, ax(1)[1]), 4))
    p.limb([(ax(1)[0], H * .8, ax(1)[1]), (ax(1)[0], H * .8 + 5 * size, ax(1)[1])], .9, .5, bark)
    for (cx, cy, cz), q in limbs:
        q *= size * r.uniform(.9, 1.15); p.blob(cx, cy + .6, cz, q, q * .46, None, leaf, .36, .06, .45, .35)
        for _ in range(2): g = r.uniform(0, 6.3); p.blob(cx + q * math.cos(g), cy + r.uniform(-.4, .8), cz + q * math.sin(g), q * .5, q * .3, None, leaf, .35, .08, .5)
    p.epiphytes(.1, 10)
    if vines: p.vines(.02, 4, 14, 6); p.vines(.03, 2, 9, 6, 'wood'); p.hang(('pale_hanging_moss[tip=false]', 'pale_hanging_moss[tip=true]'), .02, _wood, 4, 14)
    p.put(w, x, y, z)


def macondo_tree(w, x, y, z, size=1.0, rng=None):
    """The macondo (Cavanillesia platanifolia), the tree the town is named after: smooth silver column with rings, swollen in the middle,
    bare up to a small flat crown far above the forest. 34-40 high, crown 15 wide, trunk 4 thick. Origin: ground under the trunk."""
    r = _rng(w, rng); h = r.uniform(33, 37) * size; p = Plant(r, 11, int(h) + 7); s = r.uniform(-.35, .35, 2); tips = []
    for i in np.arange(0, h, .5):
        t = i / h; q = (1.55 + .55 * math.sin(math.pi * min(1, t * 1.15)) + (.8 if i < 1 else 0) - .9 * max(0, t - .7) / .3) * size; c = (s[0] * math.sin(t * 3), i, s[1] * math.sin(t * 3)); p.limb([c, c], max(q, .8), max(q, .8), 'acacia_wood')
    y_ = np.arange(p.a.shape[0])[:, None, None] - p.deep; ring = (y_ % 4 == 1) & (p.k == 1); p.a[(p.k == 1) & ~ring] = S('clay'); p.a[ring] = S('andesite')
    for a in _fan(r, 6): p.limb([(1.6 * math.cos(a), 1, 1.6 * math.sin(a)), (3.4 * math.cos(a), 0, 3.4 * math.sin(a))], .5, .5, 'acacia_wood')
    for a in _fan(r, 6, .2): l = r.uniform(3.8, 6); e = (l * math.cos(a), h + r.uniform(-1, 1.6), l * math.sin(a)); p.limb([(0, h - 2.5, 0), e], .5, .5, 'acacia_wood'); tips.append((e, 2.4))
    tips.append(((0, h + 1.5, 0), 2.8)); leaf = _GREENS[0]
    for (cx, cy, cz), q in tips: p.blob(cx, cy + .5, cz, q * r.uniform(.9, 1.2), q * .5, None, leaf, .36, .08, .5)
    p.put(w, x, y, z)


def acacia(w, x, y, z, size=1.0, bloom=.3, rng=None):
    """Thorny acacia, the first street tree of the village: thin crooked stem, light flat crown, yellow pompoms (bloom = share; tints the
    columns below). 5-7 high, 7-8 wide, clear height 3. Origin: stem."""
    r = _rng(w, rng); p = Plant(r, 7, 13); h = r.uniform(4.2, 5.4) * size; s = r.uniform(-1, 1, 2); tips = []; m = {AZALEA: 2, BIRCH: 1}
    p.limb([(0, 0, 0), (s[0], h * .5, s[1]), (0, h * .8, 0)], .5, .5, 'acacia_wood')
    for a in _fan(r, 5, .25): e = (r.uniform(2, 3) * size * math.cos(a), h + r.uniform(-.6, .6), r.uniform(2, 3) * size * math.sin(a)); p.limb([(0, h * .9, 0), (e[0] * .8, e[1] + .7, e[2] * .8)], .5, .5, 'acacia_wood'); tips.append(e)
    for e in tips + [(0, h + .8, 0)]: p.blob(e[0], e[1] + .4, e[2], 1.8 * size, 1, None, (m, m, m), .42, .14, .5)
    if bloom: k = _leafy[p.a] & (p._noise(p.a.shape) > .52 - bloom); p.a[k] = _mix(r, {JUNGLE: 1, ACACIA: 1}, int(k.sum()))
    p.put(w, x, y, z)
    if bloom: tint(w, x, z, 4.5 * size, 'yellow')


# ------------------------------------------------------------------------------------------------ palms
_PALM = {JUNGLE: 3, ACACIA: 1}


def royal_palm(w, x, y, z, size=1.0, rng=None):
    """Royal palm: smooth pale column 13-19 high with a green shaft under the plume of arching leaves. Crown 11 wide. Origin: stem."""
    r = _rng(w, rng); h = int(round(r.uniform(14, 17) * size)); p = Plant(r, 8, h + 8)
    for yy in range(1, h + 1): p.set(0, yy, 0, S('acacia_wood') if yy % 5 and yy > 1 else S('pale_oak_wood'), 1)
    for dx, dz, _ in DIRS: p.set(dx, 0, dz, S('pale_oak_wood'), 1)
    for yy in (h + 1, h + 2): p.set(0, yy, 0, S('bamboo_block'), 1)
    _plume(p, (0, h + 3, 0), r.uniform(6, 6.8), 1.7, 2.6)
    p.set(0, h + 3, 0, JUNGLE); p.set(0, h + 4, 0, JUNGLE); p.set(0, h + 5, 0, ACACIA)
    for dx, dz, f in DIRS:
        if r.random() < .7: p.set(dx, h, dz, S('hanging_roots'))
    p.put(w, x, y, z)


def _plume(p, c, length, rise, droop, leaf=_PALM, fringe=.3, upright=4):
    """Crown of a feather palm: eight long arching leaves in a star, a few short upright ones in the middle."""
    r = p.rng; a0 = r.uniform(-.2, .2)
    for i in range(8):
        a = a0 + i * math.pi / 4 + r.uniform(-.13, .13); diag = i % 2; p.frond(c, a, length * r.uniform(.92, 1.08), rise * r.uniform(.8, 1.25), droop * r.uniform(.75, 1.2) + (.7 if diag else 0), leaf, fringe)
    for a in _fan(r, upright, .2): p.frond((c[0], c[1] + 1, c[2]), a, length * .55, rise * 1.1, -.4, leaf, 0)


def coconut(w, x, y, z, size=1.0, lean=None, nuts=True, rng=None):
    """Coconut palm: thin ringed stem 9-13 high that leans over in a curve, drooping star of leaves 13 wide, nuts under it.
    lean: angle in degrees it bends towards (0 east, 90 south), None = any. Origin: foot of the stem; the crown stands 3-5 blocks aside."""
    r = _rng(w, rng); h = int(round(r.uniform(9, 12.5) * size)); a = math.radians(lean) if lean is not None else r.uniform(0, 2 * math.pi); off = r.uniform(2.6, 5) * size
    p = Plant(r, int(off) + 9, h + 8); q = [0, 1, 0]; wall = S('mud_brick_wall'); p.set(0, 1, 0, wall, 1)
    for yy in range(2, h + 1):                                                # one step aside at most per block of height
        e = off * (1 - (1 - (yy - 1) / (h - 1)) ** 1.5); g = (e * math.cos(a), 0, e * math.sin(a)); p.set(q[0], yy, q[2], wall, 1); j = 0 if abs(g[0] - q[0]) > abs(g[2] - q[2]) else 2
        if abs(g[j] - q[j]) > .55: q[j] += 1 if g[j] > q[j] else -1; p.set(q[0], yy, q[2], wall, 1)
    p.set(int(round(-math.cos(a))), 0, int(round(-math.sin(a))), S('packed_mud'), 1)
    c = (q[0], h + 1, q[2]); _plume(p, c, r.uniform(5.8, 6.6), 1.3, 3.6); p.set(*c, JUNGLE); p.set(c[0], h + 2, c[2], JUNGLE)
    if nuts:
        for dx, dz, f in DIRS:
            if r.random() < .85: p.set(q[0] + dx, h, q[2] + dz, S('cocoa', facing=OPP[f], age=int(r.integers(1, 3))))
    p.put(w, x, y, z)


def thatch_palm(w, x, y, z, size=1.0, rng=None):
    """Fan palm whose leaves cover the roofs: rough stem 4-7 high in a shirt of dead leaves, round crown 7 wide. Origin: stem."""
    r = _rng(w, rng); h = int(round(r.uniform(4, 6.4) * size)); p = Plant(r, 7, h + 7)
    for yy in range(1, h + 1): p.set(0, yy, 0, S('spruce_wood' if yy > h - 2 else 'jungle_wood'), 1)
    leaf = {AZALEA: 2, JUNGLE: 1}
    for ring, (n, l, rise, droop) in enumerate(((8, 3.7, 1.5, 1.8), (4, 2.7, 2.8, .2), (5, 3.0, .2, 2.6))):
        for a in _fan(r, n, .12): p.frond((0, h + 1, 0), a, l * r.uniform(.9, 1.1), rise, droop, leaf, .25)
    p.blob(0, h + 1.4, 0, 1.2, 1.3, None, ({BIRCH: 1}, leaf, leaf), .2)
    for dx, dz, f in DIRS:
        for yy in (h, h - 1):
            if p.get(dx, yy, dz) == 0 and r.random() < .75: p.set(dx, yy, dz, S('hanging_roots') if r.random() < .6 else S('pale_hanging_moss[tip=true]'))
    p.put(w, x, y, z)


# ------------------------------------------------------------------------------------------------ yard and fruit trees
def _dome(p, base, tips, leaf, squash, hollow=.4, extra=2, gap=.05, rough=.34):
    r = p.rng
    for (cx, cy, cz), q in tips:
        p.blob(cx, cy, cz, q, q * squash, None, leaf, rough, gap, .6, hollow)
        for _ in range(extra): g = r.uniform(0, 6.3); p.blob(cx + q * .9 * math.cos(g), cy + r.uniform(-.5, .8), cz + q * .9 * math.sin(g), q * .5, q * .5 * squash + .3, None, leaf, rough, gap, .6)


def mango(w, x, y, z, size=1.0, fruit=True, rng=None):
    """Mango: short thick stem and a dense dark dome 13-14 wide, 11 high, hung with fruit. Clear height 3. Origin: ground under the stem."""
    r = _rng(w, rng); p = Plant(r, int(9 * size) + 2, int(14 * size) + 4); bark = {'dark_oak_wood': 2, 'spruce_wood': 2}
    leaf = ({MANGROVE: 1}, {MANGROVE: 1, DARK: 1}, {DARK: 2, JUNGLE: 1, AZALEA: .8}); tips = []
    p.limb([(0, 0, 0), (r.uniform(-.5, .5), 3 * size, r.uniform(-.5, .5)), (0, 7 * size, 0)], 1.0 * size, .6, bark)
    for a in _fan(r, 5): p.set(int(round(1.5 * math.cos(a))), 1 if r.random() < .4 else 0, int(round(1.5 * math.sin(a))), S('spruce_wood'), 1)
    for a in _fan(r, 6, .2):
        l = r.uniform(3.6, 4.7) * size; h = r.uniform(5, 6.6) * size; e = (l * math.cos(a), h, l * math.sin(a)); p.limb([(0, 3 * size, 0), (e[0] * .5, h - 1, e[2] * .5), e], .6, .5, bark); tips.append((e, 2.9 * size * r.uniform(.92, 1.1)))
    for a in _fan(r, 3): tips.append(((2 * size * math.cos(a), r.uniform(8, 9) * size, 2 * size * math.sin(a)), 3 * size))
    _dome(p, 0, tips, leaf, .8, .4, 2, .03, .3)
    if fruit: p.fruit([1, 2, 2], .10, 3)
    p.put(w, x, y, z)


def _small_tree(w, x, y, z, size, rng, bark, leaf, fruit, chance, hgt, rad):
    r = _rng(w, rng); p = Plant(r, 7, int(9 * size) + 6); h = hgt * size * r.uniform(.9, 1.15); tips = []
    p.twig((0, 1, 0), (0, h + 1, 0), bark)
    for a in _fan(r, 4, .25): l = rad * .55 * size; e = (l * math.cos(a), h + r.uniform(-.2, .9), l * math.sin(a)); p.twig((0, h + .6, 0), e, bark); tips.append((e, rad * .62 * size))
    tips.append(((0, h + 1.5 * size, 0), rad * .62 * size)); _dome(p, 0, tips, leaf, .85, 0, 1, .06, .34)
    p.fruit(fruit, chance, 2)
    p.put(w, x, y, z)


def guava(w, x, y, z, size=1.0, rng=None):
    """Guava: small crooked tree with smooth reddish bark, 6 high, 5-6 wide, yellow-green fruit. Origin: stem."""
    _small_tree(w, x, y, z, size, rng, 'jungle_fence', ({BIRCH: 1}, {AZALEA: 2, OAK: 1}, {AZALEA: 1}), [0, 1, 1], .12, 3.1, 2.9)


def orange_tree(w, x, y, z, size=1.0, rng=None):
    """Orange tree: tight round dark crown 5-6 wide on a short stem, 6 high, full of oranges. Origin: stem."""
    _small_tree(w, x, y, z, size, rng, 'oak_fence', ({MANGROVE: 1}, {MANGROVE: 1, DARK: 2}, {DARK: 1, JUNGLE: 1}), [2], .2, 2.9, 3.1)


def soursop(w, x, y, z, size=1.0, rng=None):
    """Soursop (guanabana): slim upright tree 7 high, 5 wide, big green fruit on the lower branches. Origin: stem."""
    _small_tree(w, x, y, z, size, rng, 'spruce_fence', ({DARK: 1}, {JUNGLE: 2, OAK: 1}, {JUNGLE: 1, ACACIA: 1}), [0, 0, 1], .12, 4.0, 2.6)


def _flower_crown(w, x, y, z, size, r, bark, leaf, kind, flat, petals, H):
    p = Plant(r, int(11 * size) + 3, int(14 * size) + 5); tips = []; fork = 3.6 * size
    p.limb([(0, 0, 0), (r.uniform(-.7, .7), fork, r.uniform(-.7, .7))], 1.0 * size if size > .8 else .5, .6, bark)
    for a in _fan(r, 6): p.limb([(0, 1, 0), (1.9 * math.cos(a), 0, 1.9 * math.sin(a))], .5, .5, bark)
    for i, a in enumerate(_fan(r, 6, .2)):
        l = r.uniform(5.6, 7.4) * size; h = H * size * r.uniform(.88, 1.06); c, s = math.cos(a), math.sin(a); m = (l * .45 * c, h - 1.4, l * .45 * s); e = (l * c, h, l * s)
        if i % 2 == 0: g = a + .5; m = (l * .42 * math.cos(g), h - 1.2, l * .42 * math.sin(g)); p.limb([(0, fork - .4, 0), m, e], .5, .5, bark); mm = m
        else: p.limb([mm, e], .5, .5, bark)
        tips.append((e, 2.9 * size)); g = a + r.uniform(.35, .6) * r.choice([-1, 1]); tips.append(((l * .85 * math.cos(g), h + r.uniform(0, 1), l * .85 * math.sin(g)), 2.3 * size))
    p.limb([(0, fork, 0), (0, H * size, 0)], .5, .5, bark)
    for a in _fan(r, 4): t = (2.6 * size * math.cos(a), H * size + r.uniform(1, 2.2), 2.6 * size * math.sin(a)); tips.append((t, 2.8 * size))
    for (cx, cy, cz), q in tips: p.blob(cx, cy + .4, cz, q * r.uniform(.9, 1.15), q * flat, None, leaf, .36, .07, .5)
    p.put(w, x, y, z); tint(w, x, z, p.r * .82, kind)
    if petals:
        for _ in range(int(120 * size * size)):
            a, d = r.uniform(0, 6.3), abs(r.normal(0, .5)) * p.r; xx, zz = int(round(x + d * math.cos(a))), int(round(z + d * math.sin(a))); yy = w.ground(xx, zz)
            if w.is_air(xx, yy + 1, zz) and STATE_NAME[w.get(xx, yy, zz)] in _PETAL_SOIL: w.set(xx, yy + 1, zz, S(petals, facing=r.choice(['north', 'south', 'east', 'west']), **({'flower_amount': int(r.integers(1, 5))} if petals != 'leaf_litter' else {'segment_amount': int(r.integers(1, 5))})))
    return p


_PETAL_SOIL = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud')


def flamboyant(w, x, y, z, size=1.0, petals=True, rng=None):
    """Flamboyant (royal poinciana) in flower: flat scarlet umbrella 16-18 wide, 10 high, on grey twisted limbs; clear height 4.
    Colours the biome columns below it red (tint). Origin: ground under the stem."""
    r = _rng(w, rng); _flower_crown(w, x, y, z, size, r, 'acacia_wood', ({OAK: 2, ACACIA: 1}, {OAK: 3, JUNGLE: 2}, {JUNGLE: 3, ACACIA: 2, OAK: 1}), 'red', .5, 'pink_petals' if petals else None, 7.4)


def guayacan(w, x, y, z, size=1.0, petals=True, rng=None):
    """Guayacan in flower: leafless, all golden yellow, airy round crown 14-16 wide, 13 high, yellow petals on the ground.
    Colours the biome columns below it yellow (tint). Origin: ground under the stem."""
    r = _rng(w, rng); _flower_crown(w, x, y, z, size, r, 'pale_oak_wood', ({JUNGLE: 3, OAK: 1}, {JUNGLE: 3, ACACIA: 1}, {JUNGLE: 1}), 'yellow', .72, 'wildflowers' if petals else None, 8.6)


# ------------------------------------------------------------------------------------------------ forest trees
FORMS = ('emergent', 'cauliflower', 'strangler', 'layered', 'leaner', 'column', 'twin', 'umbrella', 'blossom')


def jungle_tree(w, x, y, z, form=None, size=1.0, vines=1.0, rng=None):
    """A tree of the rain forest. form: emergent (30 high, bare grey pole, flat crown 18 wide) · cauliflower (20 high, lumpy dome 15
    wide) · strangler (fig on a cage of roots you can walk into, 21 high, 18 wide) · layered (17 high, floors of leaves 13 wide) ·
    leaner (15 high, bent stem, crown to one side) · column (22 high, narrow 8 wide, leafy almost to the ground) · twin (two stems,
    19 high, 14 wide) · umbrella (understorey, 9 high, 11 wide) · blossom (17 high, pink flowers). None = any. vines: how much hangs
    and climbs. Origin: ground under the stem."""
    _jungle(_rng(w, rng), form, size, vines).put(w, x, y, z)


def _jungle(r, form, size, vines=1.0):
    form = form or FORMS[r.integers(len(FORMS))]; k = size; leaf = _GREENS[r.integers(len(_GREENS))]
    bark = [{'jungle_wood': 1}, {'acacia_wood': 3, 'pale_oak_wood': 2}, {'dark_oak_wood': 1, 'spruce_wood': 2}, {'mangrove_wood': 3, 'oak_wood': 2}][r.integers(4)]
    big = {'emergent': (13, 36), 'cauliflower': (11, 26), 'strangler': (13, 27), 'layered': (10, 22), 'leaner': (13, 21), 'column': (7, 28), 'twin': (12, 25), 'umbrella': (8, 13), 'blossom': (10, 23)}[form]
    p = Plant(r, int(big[0] * k) + 2, int(big[1] * k) + 3); tips = []; pol = lambda l, a, h: (l * math.cos(a), h, l * math.sin(a)); main = sorted(bark, key=bark.get)[-1]
    def flare(n, l, up, rad=.5):
        for a in _fan(r, n, .25): p.limb([pol(.6, a, up), pol(l * .5, a, up * .45), pol(l, a, 0), pol(l * 1.5, a + r.uniform(-.3, .3), 0)], rad, .5, bark)
    if form == 'emergent':
        h = r.uniform(27, 31) * k; s = r.uniform(-1, 1, 2); p.limb([(0, 0, 0), (s[0], h * .5, s[1]), (0, h * .86, 0)], 1.15 * k, .75, bark); flare(5, 3.2, 5)
        for lv, n, l in ((.72, 4, 7.5), (.84, 4, 6)):
            for a in _fan(r, n, .22): e = pol(l * k * r.uniform(.85, 1.15), a, h * lv + r.uniform(2, 3.5)); p.limb([(0, h * lv - 1, 0), pol(l * .4, a, h * lv + .6), e], .6, .5, bark); tips.append((e, 3.3 * k, .42))
        tips.append(((0, h * .9 + 1, 0), 3.8 * k, .5))
    elif form == 'cauliflower':
        h = r.uniform(17, 20) * k; s = r.uniform(-1.4, 1.4, 2); p.limb([(0, 0, 0), (s[0], h * .4, s[1]), (0, h * .72, 0)], .95 * k, .6, bark); flare(4, 2.4, 3)
        for a in _fan(r, 6, .2): e = pol(r.uniform(4, 5.4) * k, a, h * r.uniform(.66, .8)); p.limb([(0, h * .5, 0), e], .5, .5, bark); tips.append((e, 3 * k, .72))
        for a in _fan(r, 4): tips.append((pol(2.4 * k, a, h * r.uniform(.86, .96)), 3 * k, .8))
    elif form == 'strangler':
        h = r.uniform(18, 21) * k; n = 7; a0 = r.uniform(0, 6)
        for i in range(n):                                                    # roots twisting round a hollow
            a = a0 + i * 6.283 / n; tw = r.uniform(.4, .9) * r.choice([-1, 1]); q = r.uniform(2.4, 3.2)
            p.limb([pol(q + 2.2, a, 0), pol(q + .4, a + tw * .2, 1.2), pol(q - .5, a + tw * .5, 5 * k), pol(1.3, a + tw, 9 * k), pol(.6, a + tw * 1.3, 12 * k)], .5, .62, bark)
        p.limb([(0, 9 * k, 0), (0, h * .75, 0)], 1.3, .8, bark)
        for a in _fan(r, 7, .2):
            e = pol(r.uniform(6, 8.4) * k, a, h * r.uniform(.6, .76)); p.limb([(0, h * .5, 0), pol(3 * k, a, h * .58), e], .7, .5, bark); tips.append((e, 3.2 * k, .5))
            if r.random() < .75: g = r.uniform(3.4, 6); p.limb([pol(g, a, h * .6), pol(g, a, 0)], .5, .5, bark)
        for a in _fan(r, 4): tips.append((pol(3 * k, a, h * r.uniform(.84, .92)), 3.4 * k, .6))
    elif form == 'layered':
        h = r.uniform(14.5, 17) * k; p.limb([(0, 0, 0), (r.uniform(-1, 1), h * .5, r.uniform(-1, 1)), (0, h, 0)], .8 * k, .5, bark); flare(4, 2, 2.4)
        for i, (lv, l) in enumerate(((.42, 5.6), (.6, 4.8), (.77, 3.8), (.93, 2))):
            for a in _fan(r, 5 - (i > 1), .25): e = pol(l * k * r.uniform(.8, 1.1), a, h * lv + r.uniform(-.4, .6)); p.limb([(0, h * lv, 0), e], .5, .5, bark); tips.append((e, 2.3 * k, .4))
        tips.append(((0, h + .6, 0), 2.2 * k, .6))
    elif form == 'leaner':
        h = r.uniform(12, 15) * k; a = r.uniform(0, 6.3); l = r.uniform(4, 6) * k; top = pol(l, a, h * .8)
        p.limb([(0, 0, 0), pol(l * .15, a, h * .3), pol(l * .55, a, h * .6), top], .85 * k, .55, bark); flare(4, 2, 2)
        for g in _fan(r, 5, .25): e = (top[0] + 3.6 * k * math.cos(g), top[1] + r.uniform(0, 2), top[2] + 3.6 * k * math.sin(g)); p.limb([top, e], .5, .5, bark); tips.append((e, 2.9 * k, .55))
        tips.append(((top[0], h * .8 + 2.6, top[2]), 3 * k, .6)); m = pol(l * .3, a + math.pi, h * .72); p.limb([pol(l * .4, a, h * .5), m], .5, .5, bark); tips.append((m, 2.2 * k, .6))
    elif form == 'column':
        h = r.uniform(19, 23) * k; p.limb([(0, 0, 0), (r.uniform(-.8, .8), h * .5, 0), (0, h * .92, 0)], .75 * k, .5, bark); flare(4, 1.8, 2); g = r.uniform(0, 6)
        for i, lv in enumerate(np.arange(.3, .98, .085)): g += 2.4; e = pol((2.6 - 1.4 * lv) * k, g, h * lv); p.limb([(0, h * lv - .6, 0), e], .5, .5, bark); tips.append((e, (2.7 - .9 * lv) * k, .62))
        tips.append(((0, h, 0), 1.7 * k, 1.1))
    elif form == 'twin':
        h = r.uniform(16, 19) * k; a = r.uniform(0, 6.3); flare(5, 2.4, 2.5)
        for q in (0, math.pi):
            t = pol(3.6 * k, a + q, h * r.uniform(.68, .85)); p.limb([(0, 0, 0), pol(.5, a + q, 3 * k), pol(2 * k, a + q, h * .4), t], .8 * k, .5, bark)
            for g in _fan(r, 5, .25): e = (t[0] + 2.9 * k * math.cos(g), t[1] + r.uniform(-1, 1.5), t[2] + 2.9 * k * math.sin(g)); p.limb([(t[0], t[1] - 2, t[2]), e], .5, .5, bark); tips.append((e, 2.6 * k, .6))
            tips.append(((t[0], t[1] + 2, t[2]), 2.8 * k, .7))
    elif form == 'umbrella':
        h = r.uniform(7.5, 9.5) * k; s = r.uniform(-1, 1, 2); p.limb([(0, 0, 0), (s[0], h * .5, s[1]), (0, h * .8, 0)], .5, .5, bark)
        for a in _fan(r, 5, .22): e = pol(r.uniform(3, 4) * k, a, h + r.uniform(-1, .2)); p.limb([(0, h * .68, 0), (e[0] * .8, e[1] + .3, e[2] * .8)], .5, .5, bark); tips.append((e, 2.1 * k, .42))
        tips.append(((0, h + .6, 0), 2.4 * k, .5))
    else:
        h = r.uniform(14, 17) * k; leaf = ({CHERRY: 3, AZALEA: 1, FLOWER: 1}, {CHERRY: 5, FLOWER: 1}, {CHERRY: 1}); s = r.uniform(-1.2, 1.2, 2)
        p.limb([(0, 0, 0), (s[0], h * .45, s[1]), (0, h * .75, 0)], .8 * k, .5, bark); flare(4, 2, 2)
        for a in _fan(r, 6, .22): e = pol(r.uniform(4, 5.4) * k, a, h * r.uniform(.68, .85)); p.limb([(0, h * .5, 0), e], .5, .5, bark); tips.append((e, 2.7 * k, .55))
        for a in _fan(r, 3): tips.append((pol(2 * k, a, h * .97), 2.8 * k, .6))
    for (cx, cy, cz), q, sq in tips:
        q *= r.uniform(.9, 1.15); p.blob(cx, cy + .5, cz, q, q * sq, None, leaf, .36, .07, .55, .45 if q > 2.8 else 0)
        for _ in range(2): g = r.uniform(0, 6.3); p.blob(cx + q * .95 * math.cos(g), cy + r.uniform(-.5, .8), cz + q * .95 * math.sin(g), q * .48, q * .3 + .2, None, leaf, .35, .1, .55)
    if form != 'umbrella': p.epiphytes(.07, 5)
    if vines:
        p.vines(.022 * vines, 3, 12 if h > 14 else 6, 4); p.vines(.035 * vines, 2, 7, 1, 'wood'); p.hang('hanging_roots', .02 * vines, _wood, 1, 5)
        if form in ('emergent', 'strangler', 'cauliflower', 'leaner'): p.hang('spore_blossom', .012, _wood, 1, 6)
        if r.random() < .25: p.hang(('pale_hanging_moss[tip=false]', 'pale_hanging_moss[tip=true]'), .03 * vines, _wood, 3, 6)
    return p


def cecropia(w, x, y, z, size=1.0, rng=None):
    """Cecropia: thin ringed white stem, candelabra of bare branches, each ending in a parasol of big lobed leaves.
    11-14 high, 11 wide. Origin: stem."""
    r = _rng(w, rng); h = r.uniform(9.5, 12) * size; p = Plant(r, 8, int(h) + 8); tips = [(0, h, 0)]
    p.limb([(0, 0, 0), (0, h, 0)], .5, .5, 'birch_wood')
    for dx, dz, _ in DIRS:
        if r.random() < .5: p.set(dx, 1, dz, S('birch_wood'), 1); p.set(dx, 0, dz, S('birch_wood'), 1)
    for i, a in enumerate(_fan(r, 5, .2)):
        g = h * r.uniform(.5, .82); l = r.uniform(2.6, 3.8); e = (l * math.cos(a), g + r.uniform(1.4, 2.6), l * math.sin(a)); p.twig((0, g, 0), (e[0], g, e[2]), 'birch_fence'); p.twig((e[0], g, e[2]), e, 'birch_fence'); p.set(0, int(round(g)), 0, S('birch_wood'), 1); tips.append(e)
    for e in tips:
        q = [int(round(v)) for v in e]; p.set(q[0], q[1] + 1, q[2], AZALEA)
        for dx, dz, f in DIRS:
            for i, (t, dy) in enumerate((('none', 0), ('full', 0))):
                if p.get(q[0] + dx * (i + 1), q[1] + 1, q[2] + dz * (i + 1)) == 0: p.set(q[0] + dx * (i + 1), q[1] + 1, q[2] + dz * (i + 1), S('big_dripleaf', facing=f, tilt=t))
        for (dx, dz), f in zip(((1, 1), (-1, 1), (-1, -1), (1, -1)), ('south', 'west', 'north', 'east')):
            if p.get(q[0] + dx, q[1] + 1, q[2] + dz) == 0: p.set(q[0] + dx, q[1] + 1, q[2] + dz, S('big_dripleaf', facing=f, tilt='partial'))
    p.put(w, x, y, z)


def tree_fern(w, x, y, z, size=1.0, rng=None):
    """Tree fern: dark fibrous stem 3-6 high under a wheel of arching fronds 7-8 wide. Origin: stem."""
    r = _rng(w, rng); h = int(round(r.uniform(3, 5.5) * size)); p = Plant(r, 6, h + 5)
    for yy in range(1, h + 1): p.set(0, yy, 0, 'mangrove_roots', 1)
    leaf = {JUNGLE: 2, OAK: 1}
    for i in range(8):
        a = i * math.pi / 4 + r.uniform(-.12, .12); l = 2 if i % 2 == 0 else 1.5 * 1.414; e = p.frond((0, h + 1, 0), a, l * 1.15, .5, .2, leaf, 0); dx, dz = int(round(1.05 * math.cos(a))), int(round(1.05 * math.sin(a)))
        v = S('vine', **({'north': True, 'south': True} if abs(dx) > abs(dz) else {'east': True, 'west': True} if abs(dz) > abs(dx) else {'north': dz < 0, 'south': dz > 0, 'east': dx > 0, 'west': dx < 0}))
        for j in range(int(r.integers(1, 3))):
            if p.get(e[0] + dx, e[1] - j, e[2] + dz) == 0: p.set(e[0] + dx, e[1] - j, e[2] + dz, v)
    p.set(0, h + 1, 0, 'moss_block', 1); p.set(0, h + 2, 0, 'fern')
    p.put(w, x, y, z)


def mangrove(w, x, y, z, size=1.0, depth=0, rng=None):
    """Red mangrove on stilt roots: the stem starts in the air on arching legs 6-8 wide. 11-13 high above the water line.
    Origin: the mud block under the middle; depth = blocks of water above it (roots stand waterlogged in it)."""
    r = _rng(w, rng); b = depth + int(round(3 * size)) + 1; h = b + r.uniform(5.5, 7.5) * size; p = Plant(r, int(8 * size) + 2, int(h) + 7); tips = []
    s = r.uniform(-1.2, 1.2, 2); p.limb([(0, b - 1, 0), (s[0], (b + h) / 2, s[1]), (0, h, 0)], .5, .5, 'mangrove_wood'); root = S('mangrove_roots')
    for a in _fan(r, 7, .25):                                                 # arching stilts
        l = r.uniform(2.4, 4.4) * size; t = r.uniform(b - 1.5, b + 1.5); last = None
        for q in np.linspace(0, 1, 26):
            c = (int(round(l * q * math.cos(a))), int(round(t - t * q ** 2.1 * 1.02)), int(round(l * q * math.sin(a))))
            if c == last: continue
            if p.get(*c) == 0: p.set(*c, root, 1)
            last = c
        p.set(last[0], -1, last[2], root, 1)
    for a in _fan(r, 6, .22): l = r.uniform(3, 4.6) * size; e = (l * math.cos(a), h + r.uniform(-1.6, .6), l * math.sin(a)); p.limb([(0, h - 2.4, 0), e], .5, .5, 'mangrove_wood'); tips.append((e, 2.4 * size))
    tips.append(((0, h + 1.2, 0), 2.8 * size)); _dome(p, 0, tips, ({MANGROVE: 1}, {MANGROVE: 2, OAK: 1}, {OAK: 1, AZALEA: 1}), .6, .3, 2, .07, .36)
    p.hang('mangrove_propagule[hanging=true,age=4]', .10, _leafy, 1, depth + 3); p.vines(.015, 2, 5, depth + 2)
    p.put(w, x, y, z)


def guadua(w, x, y, z, size=1.0, rng=None):
    """Clump of guadua bamboo: about 30 canes 9-16 high, the outer ones bending out into feathery tips. 5 wide at the foot, 13 at the top.
    Origin: middle of the clump."""
    r = _rng(w, rng); p = Plant(r, 9, int(18 * size) + 4); seen = set(); leaf = {JUNGLE: 1, ACACIA: 1}
    for _ in range(int(75 * size)):
        a, d = r.uniform(0, 6.3), 2.8 * size * math.sqrt(r.random()); c = (int(round(d * math.cos(a))), int(round(d * math.sin(a))))
        if c in seen: continue
        seen.add(c); h = int(r.uniform(9, 15.5) * size * (1.1 - .1 * d)); out = r.random() < .3 + .16 * d; q = c
        for yy in range(1, h + 1):
            lv = 'large' if yy > h - 3 else 'small' if yy > h - 6 and r.random() < .8 else 'none'
            if out and yy > h - 4 and (yy - h) % 2 == 0: q = (int(round(q[0] + math.cos(a) * .9)), int(round(q[1] + math.sin(a) * .9)))
            if p.get(q[0], yy, q[1]) == 0: p.set(q[0], yy, q[1], S('bamboo', age=1, leaves=lv))
        if out: p.frond((q[0], h + 1, q[1]), a + r.uniform(-.3, .3), r.uniform(2.4, 4), .5, r.uniform(1.6, 3), leaf, .45)
        elif r.random() < .5: p.blob(q[0], h + .5, q[1], 1.3, 1, None, (leaf, leaf, leaf), .5, .25)
    p.put(w, x, y, z)


def dead_tree(w, x, y, z, size=1.0, fungus=True, rng=None):
    """Bare dead tree, grey and broken off, 9-13 high, forked branches, bracket fungus, grey beards of moss. Origin: stem."""
    r = _rng(w, rng); h = r.uniform(8, 11.5) * size; p = Plant(r, 10, int(h) + 8); bark = 'pale_oak_wood'; s = r.uniform(-1.5, 1.5, 2)
    ax = lambda t: (s[0] * math.sin(t * 2.6), t * h, s[1] * math.sin(t * 2.6)); p.limb([ax(t) for t in np.linspace(0, 1, 6)], .95 * size, .5, bark)
    for a in _fan(r, 5, .3): p.limb([(0, 1.2, 0), (2.2 * math.cos(a), 0, 2.2 * math.sin(a))], .5, .5, bark, joined=True)
    for i, a in enumerate(_fan(r, 5, .35)):
        t = r.uniform(.42, .9); o = ax(t); l = r.uniform(2.6, 4.8) * size * (1.2 - .5 * t); m = (o[0] + l * .55 * math.cos(a), o[1] + 1, o[2] + l * .55 * math.sin(a)); p.limb([o, m], .5, .5, bark, joined=True)
        for g in (-.5, .5): e = (m[0] + l * .5 * math.cos(a + g), m[1] + r.uniform(1, 2.6), m[2] + l * .5 * math.sin(a + g)); p.limb([m, e], .5, .5, bark, joined=True) if g > 0 or r.random() < .45 else p.twig(m, (m[0], m[1] + 2, m[2]), 'dark_oak_fence')
    p.vines(.05, 2, 5, 1, 'wood'); p.hang(('pale_hanging_moss[tip=false]', 'pale_hanging_moss[tip=true]'), .16, _wood, 4, 5)
    if fungus:
        for dx, dz, f in DIRS:
            for yy in range(1, 6):
                if r.random() < .3 and _wood[p.get(dx, yy, dz)] and p.get(dx * 2, yy, dz * 2) == 0: p.set(dx * 2, yy, dz * 2, S('pale_oak_slab', type='top' if r.random() < .5 else 'bottom'))
    p.put(w, x, y, z)


def fallen_log(w, x, y, z, length=8, thick=1, angle=None, rng=None):
    """Mossy trunk lying on the ground: length blocks long, thick 1 or 2 (2 = hollow, 3 wide). angle in degrees (0 east, 90 south),
    None = any. Origin: ground block under its middle. On slopes it follows the ground at its two ends."""
    r = _rng(w, rng); a = math.radians(angle) if angle is not None else r.uniform(0, 6.3); wood = {'mangrove_wood': 2, 'spruce_wood': 1, 'dark_oak_wood': 1}; p = Plant(r, length // 2 + 5, 9, 8); c, s = math.cos(a), math.sin(a)
    x_ = abs(c) > abs(s); c, s = (np.sign(c), s * .35) if x_ else (c * .35, np.sign(s)); L2 = length / 2
    g = [w.ground(int(round(x + t * L2 * c)), int(round(z + t * L2 * s))) - y for t in (-1, 1)]
    if thick == 1: p.limb([(-L2 * c, g[0] + 1, -L2 * s), (L2 * c, g[1] + 1, L2 * s)], .5, .5, wood)
    else:
        p.limb([(-L2 * c, g[0] + 2, -L2 * s), (L2 * c, g[1] + 2, L2 * s)], 1.5, 1.45, wood)
        for t in np.linspace(-1, 1, 40):
            q = (int(round(t * L2 * c)), int(round(g[0] + (g[1] - g[0]) * (t + 1) / 2 + 2)), int(round(t * L2 * s)))
            if p.ok(*q): p.a[q[1] + 8, q[2] + p.r, q[0] + p.r] = 0; p.k[q[1] + 8, q[2] + p.r, q[0] + p.r] = 0
    e = (L2 * c, g[1] + thick, L2 * s)                                        # roots torn out of the ground at one end
    for b in _fan(r, 3 + 2 * (thick > 1), .3): p.set(*(int(round(v)) for v in (e[0] + c - thick * s * math.cos(b), e[1] + thick * .9 * math.sin(b), e[2] + s + thick * c * math.cos(b))), 'mangrove_roots', 1)
    p.top({'moss_carpet': 6, 'brown_mushroom': 1, 'red_mushroom': .5, 'azalea': .5}, .55, _wood, -6); p.vines(.12, 1, 2, -6, 'wood')
    st = p.stamp(); st.foot = (st.foot[0][:0],) * 3; st.put(w, x, y, z)


def stump(w, x, y, z, size=1.0, rng=None):
    """Cut or rotted stump 1-3 wide, 1-2 high, with roots, moss and mushrooms. Origin: middle."""
    r = _rng(w, rng); p = Plant(r, 5, 5); wood = ['oak', 'jungle', 'spruce', 'mangrove'][r.integers(4)]; big = size >= 1.2
    for xx in range(-big, big + 1):
        for zz in range(-big, big + 1):
            for yy in range(0, 2 + (r.random() < .35)):
                if not (big and abs(xx) == abs(zz) == 1 and r.random() < .5): p.set(xx, yy, zz, S(f'{wood}_log', axis='y'), 1)
    for a in _fan(r, 5, .3): p.limb([((.8 + big) * math.cos(a), 1 if r.random() < .5 else 0, (.8 + big) * math.sin(a)), ((2 + big) * math.cos(a), 0, (2 + big) * math.sin(a))], .5, .5, f'{wood}_wood')
    p.top({'moss_carpet': 3, 'brown_mushroom': 1, 'red_mushroom': 1}, .5, _wood, 1); p.put(w, x, y, z)


# ------------------------------------------------------------------------------------------------ garden plants
_TALL = ('tall_grass', 'large_fern', 'rose_bush', 'peony', 'lilac', 'sunflower', 'pitcher_plant')
BEDS = {                                       # mixes for shrub(), flower_bed() and pots of your own
    'begonia': {'flowering_azalea': 2, 'pink_tulip': 2.5, 'red_tulip': 1.5, 'azalea': 1, 'peony': 1.4, 'fern': 1.2},
    'fern': {'fern': 4, 'large_fern': 3, 'azalea': .7, 'bush': .5},
    'rose': {'rose_bush': 4, 'poppy': 1.2, 'red_tulip': 1, 'bush': .6, 'azalea': .4},
    'oregano': {'bush': 3, 'short_grass': 2, 'fern': 1, 'lily_of_the_valley': 1, 'azure_bluet': .6},
    'jasmine': {'azalea': 1.6, 'white_tulip': 2, 'lily_of_the_valley': 2, 'oxeye_daisy': 1.2, 'azure_bluet': 1},
    'dahlia': {'peony': 3, 'lilac': 3, 'pink_tulip': 1.5, 'allium': 1, 'azalea': .5},
    'yellow': {'dandelion': 3, 'orange_tulip': 1.6, 'wildflowers[flower_amount=4]': 3, 'short_grass': 1},
    'mixed': {'red_tulip': 1, 'orange_tulip': 1, 'pink_tulip': 1, 'allium': 1, 'cornflower': 1, 'oxeye_daisy': 1, 'azure_bluet': 1, 'dandelion': 1, 'poppy': 1, 'peony': .7, 'lilac': .5, 'sunflower': .3, 'fern': 1},
    'wild': {'short_grass': 5, 'tall_grass': 2, 'fern': 1, 'wildflowers[flower_amount=4]': 1.4, 'dandelion': .5, 'oxeye_daisy': .5, 'bush': .8}}


def plant(w, x, y, z, s):
    """Set one small plant at (x, y, z); knows the two-block ones."""
    if isinstance(s, str) and s in _TALL: w.tall(x, y, z, s)
    else: w.set(x, y, z, s)


def _soil_at(w, x, y, z, soil='rooted_dirt'):
    if not _plantable[w.get(x, y, z)]: w.set(x, y, z, soil)


def shrub(w, x, y, z, kind='begonia', r=1, rng=None):
    """Clump of garden plants about 2r+1 wide on the ground block y: begonia (pink and red), fern, rose, oregano (herbs), jasmine
    (white), dahlia (tall, pink and lilac), yellow (yellow-orange daisies), mixed, wild; see BEDS. r = 0 is a single plant. Turns the ground below into soil where needed. Origin: middle."""
    g = _rng(w, rng); m = BEDS[kind]; ks = list(m); pr = np.array(list(m.values())); pr = pr / pr.sum()
    for xx in range(-r, r + 1):
        for zz in range(-r, r + 1):
            if (xx or zz) and (math.hypot(xx, zz) > r + g.uniform(-.2, .6) or g.random() < .12) or not w.is_air(x + xx, y + 1, z + zz): continue
            k = ks[g.choice(len(ks), p=pr)]
            if (k in _TALL) and not w.is_air(x + xx, y + 2, z + zz): k = 'fern'
            _soil_at(w, x + xx, y, z + zz); plant(w, x + xx, y + 1, z + zz, k)


def begonia(w, x, y, z, r=1, rng=None):
    """Begonias: pink and red flowers between dark leaves, 2r+1 wide, 1-2 high. Origin: middle, ground block."""
    shrub(w, x, y, z, 'begonia', r, rng)


def ferns(w, x, y, z, r=1, rng=None):
    """Ferns, 2r+1 wide, 1-2 high. Origin: middle, ground block."""
    shrub(w, x, y, z, 'fern', r, rng)


def roses(w, x, y, z, r=1, rng=None):
    """Red rose bushes, 2r+1 wide, 2 high. Origin: middle, ground block."""
    shrub(w, x, y, z, 'rose', r, rng)


def oregano(w, x, y, z, r=1, rng=None):
    """Herb patch (oregano, small white flowers), 2r+1 wide, 1 high. Origin: middle, ground block."""
    shrub(w, x, y, z, 'oregano', r, rng)


def _drip(p, x, y, z, f, tilt='none'):
    if p.get(x, y, z) == 0: p.set(x, y, z, S('big_dripleaf', facing=f, tilt=tilt))


def _banana(r, stage=3, bunch=True):
    p = Plant(r, 5, 12, 3); stem = S('bamboo_fence')
    if stage == 1:
        h = int(r.integers(1, 3)); [p.set(0, yy, 0, stem, 1) for yy in range(1, h + 1)]
        for i in r.permutation(4)[:int(r.integers(3, 5))]:
            dx, dz, f = DIRS[i]; _drip(p, dx, h, dz, f, 'full' if r.random() < .5 else 'partial')
        p.set(0, h + 1, 0, S('big_dripleaf', facing=DIRS[r.integers(4)][2], tilt='partial')); return p
    h = int(r.integers(3, 5)) if stage == 2 else int(r.integers(4, 6))
    for yy in range(1, h + 1): p.set(0, yy, 0, stem, 1)
    p.set(0, h + 1, 0, 'big_dripleaf_stem[facing=south]'); p.set(0, h + 2, 0, S('big_dripleaf', facing=DIRS[r.integers(4)][2], tilt='partial'))
    for i, (dx, dz, f) in enumerate(DIRS):                                    # upper ring: long leaves that rise, then break over
        up = h + 1 if r.random() < .8 else h; n = 2 if r.random() < .8 else 1
        for j in range(1, n + 1): _drip(p, dx * j, up, dz * j, f, 'none' if j < n else 'full')
        if n == 2 and r.random() < .7: _drip(p, dx * 3, up - 1, dz * 3, f, 'full')
    for i, (dx, dz) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):       # lower ring, turned an eighth
        f = DIRS[(i + int(r.integers(1, 3))) % 4][2]; q = {'north': (0, -1), 'east': (1, 0), 'south': (0, 1), 'west': (-1, 0)}[f]
        if q[0] * dx < 0 or q[1] * dz < 0: f = OPP[f]; q = (-q[0], -q[1])
        if r.random() < .5: _drip(p, dx, h, dz, f, 'full')
        else: _drip(p, dx, h, dz, f, 'partial'); _drip(p, dx + q[0], h - 1, dz + q[1], f, 'full')
    side = int(r.integers(4)); dx, dz, f = DIRS[side]
    if stage == 3 and bunch:                                                  # bunch and flower on one side
        n = h - 3                                                             # one or two hands of fruit, never down to the ground
        for j in range(n): p.set(dx, h - 1 - j, dz, S('cocoa', facing=OPP[f], age=int(j > 0 and r.random() < .4)))
        p.set(dx, h - 1 - n, dz, 'medium_amethyst_bud[facing=down]')
        if r.random() < .5: p.set(-dz, h - 1, dx, S('cocoa', facing=OPP[DIRS[(side + 1) % 4][2]], age=0))
    if r.random() < .12: dx, dz, f = DIRS[(side + 2) % 4]; p.set(dx, h - 1, dz, 'hanging_roots')             # a dry leaf
    if r.random() < .5: q = DIRS[r.integers(4)]; p.set(q[0], 1, q[1], S('big_dripleaf', facing=q[2], tilt='partial'))       # a sucker
    return p


def banana(w, x, y, z, stage=3, bunch=True, rng=None):
    """Banana plant, about 30 blocks. stage 1: young shoot 2-3 high, 3 wide · 2: grown 5-6 high, 5-7 wide · 3: bearing, 6-7 high, 7 wide,
    green bunch with the purple flower hanging below. Clear height under the leaves 2-3. Origin: ground block under the stem."""
    _banana(_rng(w, rng), stage, bunch).put(w, x, y, z)


def heliconia(w, x, y, z, size=1.0, rng=None):
    """Heliconia clump: upright paddle leaves and red-orange flowers, 3-5 wide, 2-4 high. Origin: middle, ground block."""
    r = _rng(w, rng); n = int(round(7 * size)); seen = {}
    for i in range(n):
        d = 1.6 * size * math.sqrt(i / n); a = i * 2.4 + r.uniform(-.4, .4); q = (int(round(d * math.cos(a))), int(round(d * math.sin(a))))
        if q in seen or not w.is_air(x + q[0], y + 1, z + q[1]): continue
        h = max(1, int(round((3.2 - d) * size * r.uniform(.8, 1.2)))); f = DIRS[r.integers(4)][2]; seen[q] = h
        if i % 3 == 2: _soil_at(w, x + q[0], y, z + q[1]); w.set(x + q[0], y + 1, z + q[1], 'torchflower'); continue
        for yy in range(1, h): w.set(x + q[0], y + yy, z + q[1], S('big_dripleaf_stem', facing=f))
        w.set(x + q[0], y + h, z + q[1], S('big_dripleaf', facing=f, tilt=['partial', 'full', 'partial'][r.integers(3)]))
        for dx, dz, g in DIRS:
            if h > 2 and r.random() < .5 and w.is_air(x + q[0] + dx, y + h - 1, z + q[1] + dz) and w.is_air(x + q[0] + dx, y + h, z + q[1] + dz): w.set(x + q[0] + dx, y + h - 1, z + q[1] + dz, 'weeping_vines[age=0]'); break


def elephant_ear(w, x, y, z, size=1.0, rng=None):
    """Elephant ears: 4-8 broad leaves on stalks 1-3 high, 3-5 wide. May stand in shallow water. Origin: middle, ground block."""
    r = _rng(w, rng)
    for i in range(int(round(7 * size))):
        d = 1.9 * size * math.sqrt(i / 7); a = i * 2.4 + r.uniform(-.5, .5); q = (x + int(round(d * math.cos(a))), z + int(round(d * math.sin(a)))); gy = w.ground(*q) if abs(w.ground(*q) - y) < 3 else y
        h = int(r.integers(1, 4 - (d > 1.2))); f = DIRS[int(((math.degrees(a) + 90 + 45) % 360) // 90)][2]
        while _wet[w.get(q[0], gy + h, q[1])]: h += 1
        if not all(bl.IS_AIR[w.get(q[0], gy + yy, q[1])] or _water[w.get(q[0], gy + yy, q[1])] for yy in range(1, h + 1)): continue
        for yy in range(1, h): w.set(q[0], gy + yy, q[1], S('big_dripleaf_stem', facing=f, waterlogged=bool(_wet[w.get(q[0], gy + yy, q[1])])))
        w.set(q[0], gy + h, q[1], S('big_dripleaf', facing=f, tilt=['none', 'partial', 'partial'][r.integers(3)]))


def hedge(w, x0, z0, x1, z1, y, height=2, kind='green', rng=None):
    """Clipped hedge over the box, from y + 1 up, with a slightly uneven top. kind: green, hibiscus (pink flowers), croton (reddish: tinted)."""
    r = _rng(w, rng); m = {'green': {JUNGLE: 2, OAK: 1, AZALEA: 1}, 'hibiscus': {FLOWER: 3, AZALEA: 2, CHERRY: .6}, 'croton': {OAK: 2, AZALEA: 2}}[kind]
    w.mix(x0, y + 1, z0, x1, y + height, z1, m)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if r.random() < .16: w.set(x, y + height, z, 'azalea' if kind != 'hibiscus' else 'flowering_azalea')
    if kind == 'croton': tint_box(w, x0, z0, x1, z1, 'orange')


def flower_bed(w, x0, z0, x1, z1, y, kind='mixed', border=None, fill=.9, rng=None):
    """Bed over the box with plants in drifts of the same sort. border: a slab or wall block laid around it at y + 1 (outside the box)."""
    r = _rng(w, rng); ks = list(BEDS[kind]); u = np.clip(noise2((z1 - z0 + 1, x1 - x0 + 1), 1.3, r) * .3 + .5 + r.normal(0, .08, (z1 - z0 + 1, x1 - x0 + 1)), 0, .999)
    c = np.cumsum(list(BEDS[kind].values()), dtype=float); c /= c[-1]; w.fill(x0, y, z0, x1, y, z1, 'rooted_dirt'); w.replace(x0, y, z0, x1, y, z1, 'rooted_dirt', {'grass_block': 2, 'podzol': 1}, .8)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if r.random() < fill and w.is_air(x, y + 1, z): plant(w, x, y + 1, z, ks[int(np.searchsorted(c, u[z - z0, x - x0]))])
    if border: w.walls(x0 - 1, y + 1, z0 - 1, x1 + 1, y + 1, z1 + 1, border)


def tint_box(w, x0, z0, x1, z1, kind):
    """tint() for all 4x4 columns whose middle lies in a box."""
    a, b = w.pt(x0, 0, z0), w.pt(x1, 0, z1); W = w.w; q = (min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2])); W.__dict__.setdefault('tint_boxes', []).append((q, kind)); _tint_box(W, q, kind)


def _tint_box(W, q, kind):
    for cz in range((q[1] - Z0 + 1) // 4, (q[3] - Z0 - 1) // 4 + 1):
        for cx in range((q[0] - X0 + 1) // 4, (q[2] - X0 - 1) // 4 + 1): _tint_cell(W, cz, cx, kind)


def lawn(w, x0, z0, x1, z1, keep=None, mask=None, rng=None):
    """The clipped bluish lawn of the American houses: clears weeds, lays fresh turf and gives the columns bluish grass (tint). World only."""
    v = _columns(w, (x0, z0, x1, z1), mask, keep); m = v['ok'] | _names('sand', 'gravel', 'podzol')[v['top']] & v['free'] & v['mask']; zz, xx = np.nonzero(m); h = v['h'][m]
    w.a[h, zz + v['z'], xx + v['x']] = S('grass_block'); q = w.a[h + 1, zz + v['z'], xx + v['x']]; w.a[h + 1, zz + v['z'], xx + v['x']] = np.where(_soft[q], 0, q); q = w.a[h + 2, zz + v['z'], xx + v['x']]; w.a[h + 2, zz + v['z'], xx + v['x']] = np.where(_soft[q], 0, q)
    r = _rng(w, rng); s = r.random(len(h)) < .012; w.a[h[s] + 1, zz[s] + v['z'], xx[s] + v['x']] = _mix(r, {'azure_bluet': 1, 'cornflower': .4, 'short_grass': 3}, int(s.sum())); tint_box(w, x0, z0, x1, z1, 'bluegrass')


CROPS = ('cassava', 'yam', 'aubergine', 'maize', 'melon', 'beans', 'pumpkin', 'cabbage')


def vegetables(w, x0, z0, x1, z1, crop='cassava', along='x', rng=None):
    """Kitchen garden over the box: tilled ridges every second row running `along` x or z, trodden earth between them. crop: cassava,
    yam (on poles), aubergine, maize (3 high), melon, beans (on poles), pumpkin, cabbage. Follows the ground."""
    r = _rng(w, rng)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            y = w.ground(x, z); row = (z - z0 if along == 'x' else x - x0) % 2; i = x - x0 if along == 'x' else z - z0
            if not (_soil[w.get(x, y, z)] and _R[0][w.get(x, y + 1, z)]): continue
            if row: w.set(x, y, z, r.choice(['coarse_dirt', 'coarse_dirt', 'packed_mud', 'rooted_dirt'])); w.set(x, y + 1, z, 'air'); continue
            w.set(x, y, z, 'farmland[moisture=7]'); w.set(x, y + 1, z, 'air'); u = r.random()
            if crop == 'cassava': w.set(x, y + 1, z, 'azalea') if u < .75 else w.tall(x, y + 1, z, 'large_fern') if u < .9 else None
            elif crop == 'maize':
                if u < .92: w.set(x, y + 1, z, 'sugar_cane'); w.set(x, y + 2, z, 'sugar_cane'); w.set(x, y + 3, z, 'short_dry_grass' if u < .6 else 'air')
            elif crop == 'aubergine': w.set(x, y + 1, z, 'potatoes[age=7]' if u < .45 else 'allium' if u < .7 else 'beetroots[age=3]' if u < .95 else 'air')
            elif crop == 'cabbage': w.set(x, y + 1, z, 'beetroots[age=2]' if u < .3 else 'potatoes[age=4]' if u < .9 else 'air')
            elif crop in ('melon', 'pumpkin'):
                if u < .3: w.set(x, y + 1, z, crop)
                else: w.set(x, y + 1, z, f'{crop}_stem[age=7]' if u < .75 else 'air')
            else:
                if i % 2 == 0:
                    for yy in range(1, 4 if crop == 'yam' else 3): w.set(x, y + yy, z, 'bamboo_fence')
                else:
                    f = ('west', 'east') if along == 'x' else ('north', 'south')
                    for yy in range(1, 4 if crop == 'yam' else 3):
                        if r.random() < .85: w.set(x, y + yy, z, S('vine', **{f[0]: True, f[1]: r.random() < .5}))
    if crop in ('melon', 'pumpkin'):                                          # stems lean over to a fruit beside them
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                y = w.ground(x, z) + 1
                if w.name(x, y, z) == crop + '_stem':
                    for dx, dz, f in DIRS:
                        if w.name(x + dx, y, z + dz) == crop: w.set(x, y, z, S(f'attached_{crop}_stem', facing=f)); break


# ------------------------------------------------------------------------------------------------ climbers
def wall_cells(w, x0, y0, z0, x1, y1, z1, facing):
    """Air cells in front of a wall for bougainvillea() and wall_vines(): the box is the layer of air right before the wall, facing the
    way the wall looks. Only cells with something solid behind them are returned, as (x, y, z, facing)."""
    from .world import VEC
    dx, dz = VEC[facing]; out = []
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if _R[0][w.get(x, y, z)] and not (_R[0][w.get(x - dx, y, z - dz)] or _wet[w.get(x - dx, y, z - dz)]): out.append((x, y, z, facing))
    return out


def wall_vines(w, cells, density=.5, hang=3, rng=None):
    """Creeper on a wall. cells: (x, y, z, facing) of the air in front of it (see wall_cells). Hangs from the top in tongues of uneven
    length, a few holes in it; hang: blocks it may trail below the cells."""
    r = _rng(w, rng); col = {}
    for x, y, z, f in cells: col.setdefault((x, z, f), []).append(y)
    o = r.integers(0, 64, 3)
    for (x, z, f), ys in col.items():
        ys = sorted(ys, reverse=True); n = _NOISE[o[0], (z + o[1]) % 64, (x + o[2]) % 64] * .32 + r.normal(0, .14); k = int(round(len(ys) * np.clip(density + n, 0, 1))); s = S('vine', **{OPP[f]: True})
        for y in ys[:k]:
            if r.random() < .94 and _R[0][w.get(x, y, z)]: w.set(x, y, z, s)
        if k == len(ys):
            for i in range(1, int(r.integers(0, hang + 1)) + 1):
                if not _R[0][w.get(x, ys[-1] - i, z)]: break
                w.set(x, ys[-1] - i, z, s)


def bougainvillea(w, cells, density=.75, color='pink', rng=None):
    """Bougainvillea climbing a wall, a post or an arch. cells: list of (x, y, z) or (x, y, z, facing) of the air it may fill, facing =
    the way the wall looks (vines cling to it; without it only leaves). Heavy with flowers at the top, green and thin to the foot, trailing
    ends and hanging blossoms. color: pink, white; magenta and orange are stronger but tint the columns 3 blocks around, other leaves too."""
    r = _rng(w, rng); cells = [tuple(c) + (None,) * (4 - len(c)) for c in cells]; c = np.array([q[:3] for q in cells]); lo, hi = c[:, 1].min(), c[:, 1].max(); o = r.integers(0, 64, 3)
    f1 = _NOISE[(c[:, 1] + o[0]) % 64, (c[:, 2] + o[1]) % 64, (c[:, 0] + o[2]) % 64]; up = (c[:, 1] - lo) / max(hi - lo, 1)
    n = f1 * .42 + up * .9 + r.normal(0, .1, len(c)); lim = np.quantile(n, 1 - density)
    m = {'magenta': {JUNGLE: 4, CHERRY: 1.3}, 'pink': {CHERRY: 1}, 'white': {PALE: 1}, 'orange': {OAK: 3, JUNGLE: 2}}[color]; green = {'magenta': {AZALEA: 3, FLOWER: 3}, 'pink': {FLOWER: 2, AZALEA: 2}, 'white': {AZALEA: 1}, 'orange': {AZALEA: 1}}[color]; have = {}
    for (x, y, z, f), v, u in zip(cells, n, up):
        if v < lim or not _R[0][w.get(x, y, z)]: continue
        if v < lim + .2 and f: w.set(x, y, z, S('vine', **{OPP[f]: True})); continue
        w.set(x, y, z, int(_mix(r, m if v > lim + .42 else green, 1)[0])); have[x, y, z] = f
    if color in ('magenta', 'orange'):
        for x, z in {(q[0] // 4 * 4 + 1, q[2] // 4 * 4 + 1) for q in have}: tint(w, x, z, 3, color)
    for (x, y, z), f in have.items():
        if w.is_air(x, y - 1, z) and r.random() < .55:
            if color in ('magenta', 'pink') and r.random() < .5: w.set(x, y - 1, z, 'spore_blossom')
            else:
                s = S('vine', **{OPP[f] if f else 'south': True}); [w.set(x, y - i, z, s) for i in range(1, int(r.integers(2, 4))) if w.is_air(x, y - i, z)]
        if y == hi and w.is_air(x, y + 1, z) and r.random() < .3: w.set(x, y + 1, z, int(_mix(r, m, 1)[0]))


# ------------------------------------------------------------------------------------------------ whole areas
def _columns(w, box, mask=None, keep=None, on=None):
    """Ground of a box as arrays [z, x]: h (surface index), top (its state), free (nothing built above), ok (plants may stand), d (distance to keep)."""
    if mask is not None and box is None: zz, xx = np.nonzero(mask); box = (xx.min() + X0, zz.min() + Z0, xx.max() + X0, zz.max() + Z0)
    x0, z0, x1, z1 = max(box[0], X0), max(box[1], Z0), min(box[2], X1 - 1), min(box[3], Z1 - 1); sl = (slice(z0 - Z0, z1 - Z0 + 1), slice(x0 - X0, x1 - X0 + 1)); n = (z1 - z0 + 1, x1 - x0 + 1)
    cut = lambda m, d: np.full(n, d) if m is None else (np.asarray(m, bool)[sl] if m.shape == (Z1 - Z0, X1 - X0) else np.asarray(m, bool))
    h = w.height[sl].astype(np.int64) - Y0; zz, xx = np.mgrid[:n[0], :n[1]]; g = lambda d: w.a[h + d, zz + sl[0].start, xx + sl[1].start]
    top, up = g(0), g(1); m = cut(mask, True); k = cut(keep, False); free = _R[0][up]; big = np.zeros((Z1 - Z0, X1 - X0), bool); big[sl] = k
    d = ndi.distance_transform_edt(~k) if k.any() else np.full(n, 99.); ok = (_plantable if on is None else on)[top] & free & m & ~k
    return dict(x=sl[1].start, z=sl[0].start, h=h, top=top, up=up, mask=m & ~k, free=free, ok=ok, d=d, keep=big if k.any() else None, n=n, steep=np.maximum(ndi.maximum_filter(h, 3) - h, h - ndi.minimum_filter(h, 3)))


def _scatter(rng, ok, gap, n=None):
    """Random points of a mask at least gap apart (array or number); returns z, x."""
    q = np.argwhere(ok); q = q[rng.permutation(len(q))]; g = np.broadcast_to(gap, ok.shape); taken = np.zeros(ok.shape, bool); out = []
    n = len(q) if n is None else n; r = int(np.ceil(g.max())); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; dd = np.hypot(yy, xx)
    for z, x in q:
        if taken[z, x]: continue
        out.append((z, x))
        if len(out) >= n: break
        a, b, c, d = max(0, z - r), min(ok.shape[0], z + r + 1), max(0, x - r), min(ok.shape[1], x + r + 1)
        taken[a:b, c:d] |= dd[a - z + r:b - z + r, c - x + r:d - x + r] < g[z, x]
    return np.array(out, int).reshape(-1, 2)


_pools = {}


def pool(name, make, n, seed=0):
    """n ready-made stamps of a plant, built once: make(rng, i) returns a Plant."""
    if name not in _pools: r = np.random.default_rng([1967, seed, *name.encode()]); _pools[name] = [make(r, i).stamp() for i in range(n)]
    return _pools[name]


class _Trap:
    """Stands in for a canvas so that the plant functions above can be caught as stamps."""
    def __init__(self, r): self.w = self; self.rng = r; self.p = None


def _caught(fn, **kw):
    """make() for pool(): runs a plant function and catches the Plant it would have put."""
    def make(r, i):
        got = []; put = Plant.put; Plant.put = lambda self, *a: got.append(self) or self
        try: fn(_Trap(r), 0, 0, 0, **{k: (v[i % len(v)] if isinstance(v, list) else v) for k, v in kw.items()})
        finally: Plant.put = put
        return got[0]
    return make


def _stand(w, v, rng, pts, pools, probs, overhang=3.5, sink=0):
    """Plant stamps on points, each drawn from one of the pools, small enough for its distance to keep-out ground."""
    pr = np.array(probs, float); pr /= pr.sum(); used = []
    for z, x in pts:
        for _ in range(5):
            s = pools[rng.choice(len(pools), p=pr)]; s = s[rng.integers(len(s))]
            if s.radius <= v['d'][z, x] + overhang: break
        else: continue
        s.put(w, x + v['x'] + X0, int(v['h'][z, x]) + Y0 - sink, z + v['z'] + Z0, int(rng.integers(4)), bool(rng.integers(2)), v['keep']); used.append((z, x, s))
    return used


def _floor(w, v, rng, ok, mix, cover, noise=None):
    """One layer of small plants: mix {state: weight}, two-block plants by name; cover = share of columns (number or array)."""
    zz, xx = np.nonzero(ok & (rng.random(ok.shape) < cover)); h = v['h'][zz, xx]; Zs, Xs = zz + v['z'], xx + v['x']; keys = list(mix); c = np.cumsum(list(mix.values()), dtype=float); c /= c[-1]
    u = rng.random(len(zz)) if noise is None else np.clip(noise[zz, xx] * .28 + .5 + rng.normal(0, .12, len(zz)), 0, .9999); k = np.minimum(np.searchsorted(c, u), len(keys) - 1); f = w.a[h + 1, Zs, Xs] == 0
    for i, name in enumerate(keys):
        m = (k == i) & f; n = int(m.sum())
        if not n: continue
        if name in _TALL: m &= w.a[h + 2, Zs, Xs] == 0; w.a[h[m] + 1, Zs[m], Xs[m]] = S(name, half='lower'); w.a[h[m] + 2, Zs[m], Xs[m]] = S(name, half='upper')
        elif name in ('leaf_litter', 'wildflowers', 'pink_petals'):
            ids = np.array([S(name, facing=d, **{'segment_amount' if name == 'leaf_litter' else 'flower_amount': q}) for d in ('north', 'east', 'south', 'west') for q in (2, 3, 4, 4)]); w.a[h[m] + 1, Zs[m], Xs[m]] = ids[rng.integers(0, 16, n)]
        else: w.a[h[m] + 1, Zs[m], Xs[m]] = S(name)


def _paint_ground(w, v, m, state):
    zz, xx = np.nonzero(m); w.a[v['h'][zz, xx], zz + v['z'], xx + v['x']] = S(state) if not isinstance(state, dict) else _mix(w.rng, state, len(zz))


def _shade(w, v):
    """How many of the 24 blocks above the ground hold leaves, smoothed: 0 open sky .. 1 deep shade."""
    zz, xx = np.mgrid[:v['n'][0], :v['n'][1]]; s = np.zeros(v['n'], np.float32)
    for d in range(4, 30, 2): s += _leafy[w.a[np.minimum(v['h'] + d, Y1 - Y0 - 1), zz + v['z'], xx + v['x']]]
    return ndi.uniform_filter(np.minimum(s / 2, 1), 3)


JUNGLE_FLOOR = {'fern': 9, 'large_fern': 6, 'short_grass': 6, 'leaf_litter': 9, 'bush': 3, 'tall_grass': 2.5, 'azalea': 1.4, 'moss_carpet': 2, 'flowering_azalea': .4, 'brown_mushroom': .7, 'red_mushroom': .3, 'firefly_bush': .25, 'blue_orchid': .3, 'lily_of_the_valley': .2}


def _bits(w, v, rng, ok, share, fns):
    """Bigger floor plants one by one: share = part of the columns; fns = [(weight, function(x, y, z), reach)]."""
    n = int(ok.sum() * share); q = np.argwhere(ok); q = q[rng.permutation(len(q))[:n]]; pr = np.array([f[0] for f in fns], float); pr /= pr.sum()
    for (z, x), i in zip(q, rng.choice(len(fns), size=len(q), p=pr)):
        if v['d'][z, x] <= (fns[i][2] if len(fns[i]) > 2 else 3): continue
        fns[i][1](int(x) + v['x'] + X0, int(v['h'][z, x]) + Y0, int(z) + v['z'] + Z0)


def _jungle_pools():
    f = {n: pool('j_' + n, lambda r, i, n=n: _jungle(r, n, [.85, 1, 1.1, .95][i % 4]), 4) for n in FORMS}
    f['macondo'] = pool('j_macondo', _caught(macondo_tree, size=[.9, 1]), 3)
    f['small'] = pool('j_small', lambda r, i: _jungle(r, ('umbrella', 'layered', 'cauliflower', 'column')[i % 4], (.95, .5, .5, .5)[i % 4]), 8)
    f['ceiba'] = pool('j_ceiba', _caught(ceiba, size=[.8, .95]), 2); f['palm'] = pool('j_palm', _caught(thatch_palm, size=[.8, 1, 1.25, .6]), 5); f['royal'] = pool('j_royal', _caught(royal_palm, size=[.8, 1, 1.15]), 4)
    f['fern'] = pool('j_fern', _caught(tree_fern, size=[.7, .9, 1.1]), 5); f['cecropia'] = pool('j_cecropia', _caught(cecropia, size=[.8, 1]), 4); f['guadua'] = pool('j_guadua', _caught(guadua, size=[.9, 1.05]), 3)
    f['banana'] = pool('j_banana', lambda r, i: _banana(r, 1 + i % 3, i % 2 == 0), 9); f['dead'] = pool('j_dead', _caught(dead_tree), 4)
    return f


def jungle(w, box=None, density=1.0, keep=None, mask=None, ceibas=True, clearings=.12, rng=None):
    """Rain forest over sloping ground: surface of moss, podzol and roots, four storeys (giants, canopy, palms and tree ferns, shrubs)
    and a floor of ferns, litter and mushrooms. World coordinates. box = (x0, z0, x1, z1); mask / keep = boolean [z, x] of the box or
    of the whole map (1024 x 1024). Nothing below 6 blocks reaches into `keep`, crowns lean over its rim by 3-4. clearings: share of open
    ground with grass, flowers and light. density 1 = closed canopy. About 5 s for 300 x 250."""
    r = _rng(w, rng); v = _columns(w, box, mask, keep); n = v['n']; a, b, c = noise2(n, 5, r), noise2(n, 2, r), noise2(n, 14, r); f = _jungle_pools()
    open_ = c > np.quantile(c, 1 - clearings) if clearings else np.zeros(n, bool); ok = v['ok']
    _paint_ground(w, v, ok & (a > .75) & ~open_, 'podzol'); _paint_ground(w, v, ok & (a < -.8) & ~open_, 'moss_block'); _paint_ground(w, v, ok & (b > 1.5) & ~open_, {'rooted_dirt': 2, 'coarse_dirt': 1, 'mud': 1})
    good = ok & (v['steep'] < 4)
    big = _scatter(r, good & ~open_ & (v['d'] > 8), 26 / density ** .5) if ceibas else np.zeros((0, 2), int); near = np.ones(n, bool); near[tuple(big.T)] = False; near = ndi.distance_transform_edt(near) if len(big) else np.full(n, 99.)
    _stand(w, v, r, big, [f['emergent'], f['ceiba'], f['strangler'], f['macondo']], [5, 2, 2, 1.3])
    pts = _scatter(r, good & ~open_ & (near > 5) & (v['d'] > 1.5), np.where(c < -.4, 5.6, 7.2) / density ** .5)
    _stand(w, v, r, pts, [f[k] for k in ('cauliflower', 'strangler', 'layered', 'leaner', 'column', 'twin', 'umbrella', 'blossom', 'cecropia', 'royal', 'guadua', 'small')], [5, .7, 2.5, 2.5, 2.5, 3, 2, .45, 1, 1, .8, 3])
    near = np.ones(n, bool); near[tuple(pts.T)] = False; near = ndi.distance_transform_edt(near) if len(pts) else np.full(n, 99.)
    pts = _scatter(r, good & (near > 2.2) & (v['d'] > 1.2), np.where(open_, 11, 6.2) / density ** .5); _stand(w, v, r, pts, [f['palm'], f['fern'], f['small'], f['banana'], f['dead']], [4, 4, 2, 2.2, .3])
    F = lambda fn, **k: lambda x, y, z: fn(w, x, y, z, rng=r, **k)
    _bits(w, v, r, good, .009 * density, [(3, F(heliconia)), (4, F(elephant_ear)), (1.6, F(shrub, kind='fern')), (.9, F(stump)), (.9, F(fallen_log, length=int(r.integers(5, 10))), 8), (.35, F(fallen_log, length=11, thick=2), 9)])
    ok = _columns(w, box, mask, keep)['ok']; sh = _shade(w, v); _floor(w, v, r, ok & (sh > .3), JUNGLE_FLOOR, .62); _floor(w, v, r, ok & (sh <= .3), {'short_grass': 9, 'tall_grass': 5, 'fern': 4, 'bush': 3, 'wildflowers': 2, 'large_fern': 2, 'dandelion': .4, 'pink_tulip': .3, 'firefly_bush': .3, 'peony': .4, 'azalea': 1}, .72)


def mountain_forest(w, box=None, density=1.0, keep=None, mask=None, treeline=150, rng=None):
    """Cloud forest of the sierra: smaller mossy trees, tree ferns, slender wax palms, grey beards of moss, thinning out with height into
    grassland with frailejones above `treeline`. World coordinates; box, mask, keep as in jungle()."""
    r = _rng(w, rng); v = _columns(w, box, mask, keep); n = v['n']; a, b, c = noise2(n, 6, r), noise2(n, 2, r), noise2(n, 15, r); f = _jungle_pools(); ok = v['ok']; y = v['h'] + Y0
    cloud = pool('m_cloud', lambda r, i: _mossy(r, ('cauliflower', 'twin', 'layered', 'leaner', 'umbrella', 'column')[i % 6], (.72, .7, .75, .7, 1, .75)[i % 6]), 12); wax = pool('m_wax', _caught(wax_palm), 4)
    up = np.clip((y - (treeline - 25)) / 30, 0, 1); high = r.random(n) < up; _paint_ground(w, v, ok & (a < -.5) & ~high, 'moss_block'); _paint_ground(w, v, ok & (a > .9), 'podzol'); _paint_ground(w, v, ok & (b > 1.6), {'coarse_dirt': 2, 'mossy_cobblestone': 1, 'andesite': 1})
    ok = ok & _plantable[_columns(w, box, mask, keep)['top']]; good = ok & (v['steep'] < 5); pts = _scatter(r, good & ~high & (v['d'] > 1.5), (6.4 + 4 * up + (c > .9) * 6) / density ** .5)
    _stand(w, v, r, pts, [cloud, f['small'], wax, f['fern'], f['emergent'], f['cecropia']], [9, 2, 1.8, 2.5, .3, .6]); near = np.ones(n, bool); near[tuple(pts.T)] = False; near = ndi.distance_transform_edt(near) if len(pts) else np.full(n, 99.)
    _stand(w, v, r, _scatter(r, good & ~high & (near > 2.2), 7 / density ** .5), [f['fern'], f['palm']], [4, 1])
    frail = pool('m_frail', _caught(frailejon), 5); _stand(w, v, r, _scatter(r, good & high & (up > .4), np.where(c > 0, 3.2, 7)), [frail], [1])
    F = lambda fn, **k: lambda x, y, z: fn(w, x, y, z, rng=r, **k); _bits(w, v, r, good & ~high, .006 * density, [(3, F(shrub, kind='fern')), (1, F(stump)), (1.2, F(fallen_log, length=6), 6), (1.5, F(elephant_ear))])
    ok = _columns(w, box, mask, keep)['ok']; sh = _shade(w, v); _floor(w, v, r, ok & ~high & (sh > .25), {'fern': 9, 'large_fern': 6, 'moss_carpet': 6, 'leaf_litter': 6, 'short_grass': 5, 'bush': 2, 'azalea': 1.3, 'brown_mushroom': .8, 'allium': .15}, .62)
    _floor(w, v, r, ok & ~high & (sh <= .25), {'short_grass': 9, 'tall_grass': 4, 'fern': 5, 'bush': 3, 'large_fern': 2, 'lily_of_the_valley': .5, 'allium': .5}, .7); _floor(w, v, r, ok & high, {'short_grass': 9, 'short_dry_grass': 4, 'tall_dry_grass': 2.5, 'tall_grass': 2, 'bush': 1.4, 'azure_bluet': .7, 'oxeye_daisy': .4, 'dandelion': .3}, .66)


def _mossy(r, form, size):
    p = _jungle(r, form, size, .5); p.epiphytes(.2, 3, .8); return p.hang(('pale_hanging_moss[tip=false]', 'pale_hanging_moss[tip=true]'), .05, None, 4, 3)


def wax_palm(w, x, y, z, size=1.0, rng=None):
    """Wax palm of the mountains: extremely slender white ringed stem 17-24 high, small round plume 9 wide. Origin: stem."""
    r = _rng(w, rng); h = int(round(r.uniform(17, 22) * size)); p = Plant(r, 7, h + 7)
    for yy in range(1, h + 1): p.set(0, yy, 0, 'diorite_wall' if yy % 3 else 'andesite_wall', 1)
    _plume(p, (0, h + 1, 0), r.uniform(4.3, 5), 1.5, 2, {JUNGLE: 1, DARK: 1}, .2); p.put(w, x, y, z)


def frailejon(w, x, y, z, size=1.0, rng=None):
    """Frailejon of the high grassland: stem in a coat of dead leaves 1-3 high, silver rosette 3 wide, yellow flowers. Origin: stem."""
    r = _rng(w, rng); h = int(r.integers(1, 4)); p = Plant(r, 3, 7)
    for yy in range(1, h + 1): p.set(0, yy, 0, 'mud_brick_wall', 1)
    p.set(0, h + 1, 0, PALE)
    if r.random() < .6: p.set(0, h + 2, 0, 'tall_dry_grass')
    p.put(w, x, y, z)


def meadow(w, box=None, density=1.0, keep=None, mask=None, trees=.35, dry=0.0, rng=None):
    """Grassland and pasture: drifts of flowers and tall grass, bushes, single shade trees (trees = 0 for none; guava, saman-like umbrellas,
    royal palms, guayacan). dry 0..1 turns it into the parched savanna of late summer. World coordinates; box, mask, keep as in jungle()."""
    r = _rng(w, rng); v = _columns(w, box, mask, keep); n = v['n']; a, b, c = noise2(n, 7, r), noise2(n, 3, r), noise2(n, 10, r); ok = v['ok']; f = _jungle_pools()
    _paint_ground(w, v, ok & (b > 1.7), {'coarse_dirt': 2, 'rooted_dirt': 1}); ok = ok & (v['steep'] < 6)
    if trees:
        fruit = pool('t_fruit', _caught(guava, size=[.9, 1.1]), 3) + pool('t_orange', _caught(orange_tree), 2) + pool('t_mango', _caught(mango, size=[.75, .95]), 3); pts = _scatter(r, ok & (v['d'] > 3), 17 / max(trees * 3, .2) ** .5)
        _stand(w, v, r, pts, [f['umbrella'], fruit, f['royal'], f['palm'], f['twin'], f['guadua']], [3, 2.5, 1.2, 1.5, .8, .4])
    F = lambda fn, **k: lambda x, y, z: fn(w, x, y, z, rng=r, **k); _bits(w, v, r, ok, .0025 * density, [(2, F(shrub, kind='wild')), (2, F(bush)), (.5, F(stump)), (.6, F(shrub, kind='fern'))])
    ok = _columns(w, box, mask, keep)['ok']; g = {'short_grass': 9 - 4 * dry, 'tall_grass': 4 - 1.5 * dry, 'fern': 1.2 * (1 - dry) + .01, 'bush': .8, 'short_dry_grass': 4.5 * dry + .01, 'tall_dry_grass': 2 * dry + .01, 'dead_bush': .5 * dry + .01}
    for sp, k in (('wildflowers', 2.2), ('oxeye_daisy', 1.2), ('poppy', .8), ('dandelion', 1), ('azure_bluet', 1), ('cornflower', .6), ('allium', .5), ('orange_tulip', .5), ('sunflower', .25)):   # every flower has its own drifts
        _floor(w, v, r, ok & (noise2(n, 3.5, r) > 1.55), {sp: 1}, .3 * k * density * (1 - .7 * dry))
    _floor(w, v, r, ok, g, np.clip(.45 + .18 * a, .1, .85) * min(density, 1.6))


def bush(w, x, y, z, size=1.0, leaf=None, rng=None):
    """Round wild bush of leaves 2-4 wide, 1-3 high, some with flowers. leaf: one of the leaf states of this module. Origin: middle."""
    r = _rng(w, rng); p = Plant(r, 4, 6, 2); leaf = leaf if leaf is not None else [JUNGLE, OAK, AZALEA, FLOWER, MANGROVE, DARK][r.integers(6)]; m = {leaf: 5, AZALEA: 1}
    p.blob(0, .9, 0, r.uniform(1.1, 1.9) * size, r.uniform(1, 1.8) * size, None, (m, m, m), .35, .1, .9); p.a[:p.deep + 1] = 0; p.put(w, x, y, z)


def swamp_growth(w, box=None, density=1.0, keep=None, mask=None, water=62, trees=1.0, rng=None):
    """The great swamp: mangroves on stilts in water up to 4 deep, reed islands, lily pads in rafts, drowned dead trees with grey moss, mud and
    elephant ears on the banks. Works on water columns and wet land up to 4 above it. World coordinates; box, mask, keep as in jungle()."""
    r = _rng(w, rng); v = _columns(w, box, mask, keep); n = v['n']; a, b, c = noise2(n, 4, r), noise2(n, 1.6, r), noise2(n, 12, r); y = v['h'] + Y0; dep = water - y; zz, xx = np.mgrid[:n[0], :n[1]]; Y = water - Y0
    wet = v['mask'] & (dep > 0) & _names('water')[w.a[Y, zz + v['z'], xx + v['x']]] & (w.a[Y + 1, zz + v['z'], xx + v['x']] == 0); land = v['ok'] & (y <= water + 4)
    _paint_ground(w, v, land & (y <= water + 1) & (a > -.3), {'mud': 4, 'muddy_mangrove_roots': 1, 'grass_block': 1}); _paint_ground(w, v, land & (y > water + 1) & (a > .8), {'mud': 1, 'moss_block': 1, 'podzol': 1})
    isl = wet & (dep <= 3) & (a > 1.0 - .25 * density) & (b > -.4)                                                 # reed islands: mud up to the water line
    for d in range(1, 4): m = isl & (dep >= d); q = np.nonzero(m); w.a[Y - (dep[m] - d), q[0] + v['z'], q[1] + v['x']] = _mix(r, {'mud': 5, 'muddy_mangrove_roots': 2}, len(q[0]))
    q = np.nonzero(isl); hh = np.clip((2 + b[isl] + r.normal(0, .6, len(q[0]))).round().astype(int), 0, 4) * (r.random(len(q[0])) < .78)
    for d in range(4): m = hh > d; w.a[Y + 1 + d, q[0][m] + v['z'], q[1][m] + v['x']] = S('sugar_cane')
    if trees:
        man = [[_deep(d, i) for i in range(6)] for d in range(5)]; pts = _scatter(r, (wet & ~isl & (dep <= 4) & (c > .05) | land & (c > -.4)) & (v['d'] > 3), np.where(c > .8, 6.5, 9) / (density * trees) ** .5)       # groves with open water between them
        for z, x in pts:
            d = int(np.clip(dep[z, x], 0, 4)); s = man[d][r.integers(6)]
            if s.radius <= v['d'][z, x] + 3.5: s.put(w, x + v['x'] + X0, int(y[z, x]), z + v['z'] + Z0, int(r.integers(4)), bool(r.integers(2)), v['keep'], 6 + d)
        dead = pool('j_dead', _caught(dead_tree), 4); _stand(w, v, r, _scatter(r, wet & (dep <= 4) & (v['d'] > 3), 26 / density ** .5), [dead], [1])
    pad = wet & ~isl & (w.a[Y + 1, zz + v['z'], xx + v['x']] == 0) & _names('water')[w.a[Y, zz + v['z'], xx + v['x']]]; m = pad & (noise2(n, 3, r) > .75) & (r.random(n) < .55 * density); q = np.nonzero(m); w.a[Y + 1, q[0] + v['z'], q[1] + v['x']] = S('lily_pad')
    F = lambda fn, **k: lambda x, y, z: fn(w, x, y, z, rng=r, **k); _bits(w, v, r, land | (wet & (dep <= 2) & ~isl), .008 * density, [(4, F(elephant_ear)), (1, F(fallen_log, length=7), 7), (.6, F(heliconia))])
    sg = wet & (r.random(n) < .25) & (dep >= 2); q = np.nonzero(sg); m = _names('water')[w.a[v['h'][sg] + 1, q[0] + v['z'], q[1] + v['x']]] & _soil[w.a[v['h'][sg], q[0] + v['z'], q[1] + v['x']]]; w.a[v['h'][sg][m] + 1, q[0][m] + v['z'], q[1][m] + v['x']] = S('seagrass')
    ok = _columns(w, box, mask, keep)['ok'] & (y <= water + 4); _floor(w, v, r, ok, {'short_grass': 7, 'fern': 5, 'tall_grass': 5, 'large_fern': 3, 'bush': 2, 'leaf_litter': 2, 'firefly_bush': 1, 'blue_orchid': 1.4, 'brown_mushroom': .6, 'moss_carpet': 1}, .6)


def _deep(d, i): return pool(f's_mangrove{d}', _caught(mangrove, depth=d, size=[.7, 1, 1.3, .9, 1.1, .8]), 6)[i]


def beach_growth(w, box=None, density=1.0, keep=None, mask=None, palms=1.0, rng=None):
    """Upper beach: leaning coconut palms in groups, low sea-grape bushes, dry grass, driftwood. Stands on sand (and on grass behind it), well away
    from the water line. World coordinates; box, mask, keep as in jungle()."""
    r = _rng(w, rng); sand = _names('sand', 'grass_block', 'dirt', 'coarse_dirt', 'gravel'); v = _columns(w, box, mask, keep, sand); n = v['n']; a, c = noise2(n, 4, r), noise2(n, 12, r); y = v['h'] + Y0; ok = v['ok'] & (y > 62)
    dry = ndi.distance_transform_edt(y > 62); back = ok & (dry > 3.5)
    if palms: _stand(w, v, r, _scatter(r, back & (c > -.6), np.where(c > .5, 5.5, 12) / palms ** .5), [pool('b_coco', _caught(coconut, size=[.8, 1, 1.1, .9]), 8)], [1])
    F = lambda fn, **k: lambda x, y, z: fn(w, x, y, z, rng=r, **k); _bits(w, v, r, back, .006 * density, [(4, F(bush, leaf=AZALEA)), (2, F(bush, leaf=OAK)), (1.4, F(fallen_log, length=5), 6)])
    v2 = _columns(w, box, mask, keep, sand); back = back & v2['ok']; s = _names('sand', 'gravel')[v2['top']]; _floor(w, v, r, back & s, {'short_dry_grass': 6, 'tall_dry_grass': 4, 'dead_bush': 1, 'leaf_litter': 1}, np.clip((a - .3) * .5, 0, .6) * density); _floor(w, v, r, back & ~s, {'short_grass': 5, 'tall_grass': 2, 'short_dry_grass': 0.01, 'bush': 1, 'wildflowers': .6}, .5 * density)


def reeds(w, box=None, density=.7, keep=None, mask=None, water=62, rng=None):
    """Belt of cane 2-4 high on every bank block that touches water (one or two rows). World coordinates; box, mask, keep as in jungle()."""
    r = _rng(w, rng); v = _columns(w, box, mask, keep, _plantable | _names('sand')); y = v['h'] + Y0; wet = y < water; m = v['ok'] & (y <= water + 1) & (y >= water) & ndi.binary_dilation(wet, iterations=2) & (noise2(v['n'], 3, r) > 1 - 2 * density) & (r.random(v['n']) < .85)
    zz, xx = np.nonzero(m); h = v['h'][m]; k = r.integers(2, 5, len(h))
    for d in range(1, 5): q = k >= d; w.a[h[q] + d, zz[q] + v['z'], xx[q] + v['x']] = S('sugar_cane')


def lilies(w, box=None, density=.5, keep=None, mask=None, water=62, rng=None):
    """Rafts of lily pads on still water. World coordinates; box, mask, keep as in jungle()."""
    r = _rng(w, rng); v = _columns(w, box, mask, keep); zz, xx = np.nonzero(v['mask'] & (noise2(v['n'], 2.6, r) > 1.2 - 1.6 * density) & (r.random(v['n']) < .6)); Y = water - Y0
    m = _names('water')[w.a[Y, zz + v['z'], xx + v['x']]] & (w.a[Y + 1, zz + v['z'], xx + v['x']] == 0); w.a[Y + 1, zz[m] + v['z'], xx[m] + v['x']] = S('lily_pad')


def banana_rows(w, box=None, spacing=4, along='z', keep=None, mask=None, young=.12, jitter=.35, rng=None):
    """Plantation: banana plants in rows `along` z or x, `spacing` blocks apart (4 = leaves just meet), all ages mixed, litter between them.
    Uses ready-made stamps: thousands of plants in seconds. World coordinates; box, mask, keep as in jungle(). Returns the plants' (x, y, z)."""
    r = _rng(w, rng); v = _columns(w, box, mask, keep); f = [pool('p_b1', lambda r, i: _banana(r, 1), 4), pool('p_b2', lambda r, i: _banana(r, 2), 6), pool('p_b3', lambda r, i: _banana(r, 3), 12)]; out = []
    for i in range(1, v['n'][0] - 1, spacing):
        for j in range(1, v['n'][1] - 1, spacing):
            q = r.random(2) < jitter; z, x = i + int(q[0]) * int(r.integers(-1, 2)) * (along == 'z'), j + int(q[1]) * int(r.integers(-1, 2)) * (along == 'x')
            if not v['ok'][z, x] or v['d'][z, x] < 2.5: continue
            k = 0 if r.random() < young else 1 if r.random() < .3 else 2; s = f[k][r.integers(len(f[k]))]; X, Yy, Z = x + v['x'] + X0, int(v['h'][z, x]) + Y0, z + v['z'] + Z0; s.put(w, X, Yy, Z, int(r.integers(4)), bool(r.integers(2)), v['keep'], 4); out.append((X, Yy, Z))
    _paint_ground(w, v, v['ok'] & (noise2(v['n'], 2, r) > .7), {'coarse_dirt': 1, 'rooted_dirt': 1, 'podzol': 1, 'mud': 1}); _floor(w, v, r, _columns(w, box, mask, keep)['ok'], {'leaf_litter': 6, 'short_grass': 5, 'fern': 1.5, 'bush': .7}, .34); return out
