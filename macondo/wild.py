"""Everything that grows between the built places: jungle, cloud forest, pastures, swamp and beaches."""
import numpy as np
from scipy import ndimage as ndi

from . import flora, terrain
from .blocks import S
from .world import World, X0, Z0

N = 1024


def built_mask(w, base, grow=3):
    """Columns that a zone has touched (anything differs from the bare terrain), widened by `grow` blocks."""
    m = np.zeros((N, N), bool)
    for y in range(40, 192): m |= np.asarray(w.a[y] != base.a[y])
    return ndi.binary_dilation(m, iterations=grow)


def clear_river(w, base):
    """A pale, even bed under the clear river: pebbles become sand, a few white stones stay."""
    names = np.array([any(k in n for k in ('swamp', 'grey_sea', 'ocean')) for n in w.biome_names])[w.biome].repeat(4, 0).repeat(4, 1)
    zz, xx = np.mgrid[:N, :N]; h = w.height; top = w.a[h, zz, xx]; r = np.random.default_rng(8).random((N, N))
    m = ~names & (w.a[h + 1, zz, xx] == S('water')) & (top == base.a[base.height, zz, xx]) & w.names_mask(top, ('gravel', 'diorite', 'polished_diorite', 'calcite'))
    w.a[h[m], zz[m], xx[m]] = np.where(r[m] < .86, S('sand'), np.where(r[m] < .95, S('calcite'), S('smooth_sandstone')))


def box_mask(x0, z0, x1, z1):
    m = np.zeros((N, N), bool); m[z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1] = True; return m


def tiles(x0, z0, x1, z1, step=256):
    for z in range(z0, z1, step):
        for x in range(x0, x1, step): yield x, z, min(x + step - 1, x1), min(z + step - 1, z1)


def grow(w, base, only=None):
    """Plant the wilderness. only: a box (x0, z0, x1, z1) to test one part."""
    keep = built_mask(w, base); xx, zz = terrain.XX, terrain.ZZ; keep |= np.maximum(np.abs(xx + .5), np.abs(zz + .5)) > 500
    rng = np.random.default_rng(1928); wob = terrain.noise(60, 51, 3); wob2 = terrain.noise(110, 52, 3)
    H = w.height; tagname = np.array(['swamp' in n for n in w.biome_names])
    swamp = tagname[w.biome].repeat(4, 0).repeat(4, 1)
    edge = (wob - .5) * 26
    sierra = xx + edge > 262
    jungle = (zz + edge < -140) & ~sierra & (zz > -500)
    coast = (H <= 65) & (zz < -395)
    town = (xx > -345) & (xx < 262) & ~jungle & ~swamp
    west = (xx <= -345) & ~jungle & ~swamp
    south_wood = town & (zz + edge > 215)
    parts = [('jungle', jungle & ~coast & ~swamp), ('sierra', sierra & (H < 178) & ~coast), ('swamp', swamp), ('coast', coast), ('meadow', (town & ~south_wood)), ('southwood', south_wood), ('west', west)]
    if only: b = box_mask(*only); parts = [(n, m & b) for n, m in parts]
    for name, m in parts:
        if not m.any(): continue
        z, x = np.nonzero(m); bx = (int(x.min()) + X0, int(z.min()) + Z0, int(x.max()) + X0, int(z.max()) + Z0)
        for t in tiles(*bx):
            sub = m[t[1] - Z0:t[3] - Z0 + 1, t[0] - X0:t[2] - X0 + 1]
            if not sub.any(): continue
            k = dict(box=t, mask=sub, keep=keep, rng=rng)
            if name == 'jungle': flora.jungle(w, density=.95, clearings=.10, **k)
            elif name == 'sierra': flora.mountain_forest(w, density=.8, **k)
            elif name == 'swamp': flora.swamp_growth(w, density=.9, **k)
            elif name == 'coast': flora.beach_growth(w, density=.7, palms=.5, **k)
            elif name == 'meadow': flora.meadow(w, density=1.0, trees=.42, **k)
            elif name == 'southwood': flora.jungle(w, density=.6, clearings=.3, ceibas=True, **k)
            else: flora.meadow(w, density=1.1, trees=.25, **k)
