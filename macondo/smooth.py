"""Rounded shapes at half-block resolution: every block becomes a full block, slab, stair or corner stair,
whichever matches the wanted solid best.  Good for boulders, hulls, domes, vaults, statues, hills of tiles.

    smooth(c, x0, y0, z0, x1, y1, z1, inside, 'smooth_quartz')      # family with _stairs and _slab
    smooth(..., inside, {'full': {'calcite': 2, 'smooth_quartz': 3}, 'stairs': 'smooth_quartz_stairs', 'slab': 'smooth_quartz_slab'})

inside(x, y, z) gets arrays of points in local coordinates where a block (i, j, k) spans i-.5..i+.5 (centre = integer).
"""
import itertools

import numpy as np

from .blocks import S, AIR, STATE_PROPS, BLOCK_PROPS


def _shapes():
    """8-bit occupancy (bit = x + 2*z + 4*y of the half cells) -> kind."""
    t = {255: ('full',), 15: ('slab', 'bottom'), 240: ('slab', 'top')}
    quarter = {'north': [0, 1], 'south': [2, 3], 'west': [0, 2], 'east': [1, 3]}          # cells (x + 2z) on that side
    cw = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
    ccw = {v: k for k, v in cw.items()}
    for half, base, other in (('bottom', 15, 4), ('top', 240, 0)):
        for f in quarter:
            for shape in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
                side = {'left': ccw[f], 'right': cw[f]}.get(shape.split('_')[-1])
                cells = set(quarter[f])
                if shape.startswith('inner'): cells |= set(quarter[side])
                if shape.startswith('outer'): cells &= set(quarter[side])
                m = base
                for q in cells: m |= 1 << (q + other)
                t.setdefault(m, ('stairs', f, half, shape))
    return t


_T = _shapes()
_BEST = {}
for _m in range(256):
    if _m in _T: _BEST[_m] = _T[_m]; continue
    n = bin(_m).count('1')
    if n <= 2: _BEST[_m] = None; continue
    _k = min(_T, key=lambda t: (bin(t ^ _m).count('1'), abs(bin(t).count('1') - n)))
    _BEST[_m] = _T[_k] if bin(_k ^ _m).count('1') < n else None


def smooth(c, x0, y0, z0, x1, y1, z1, inside, family, only=None, hollow=None):
    """Draw the solid. `only`: replace just these block names (default: anything). hollow: a second inside() that is left untouched."""
    if isinstance(family, str): family = {'full': family, 'stairs': family.rstrip('s') + '_stairs' if family.rstrip('s') + '_stairs' in BLOCK_PROPS else family + '_stairs',
                                          'slab': family.rstrip('s') + '_slab' if family.rstrip('s') + '_slab' in BLOCK_PROPS else family + '_slab'}
    ys, zs, xs = np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1]
    m = np.zeros(xs.shape, int)
    for bit, (dy, dz, dx) in enumerate(itertools.product((-.25, .25), repeat=3)):
        p = (xs + dx, ys + dy, zs + dz)
        v = np.asarray(inside(*p)).astype(bool)
        if hollow is not None: v &= ~np.asarray(hollow(*p)).astype(bool)
        m |= v.astype(int) << bit
    for code in np.unique(m):
        b = _BEST[int(code)]
        if b is None: continue
        q = m == code; X, Y, Z = xs[q], ys[q], zs[q]
        if b[0] == 'full': c.paint(X, Y, Z, family['full'], only)
        elif b[0] == 'slab': c.paint(X, Y, Z, S(family['slab'], type=b[1]), only)
        else:
            c.paint(X, Y, Z, S(family['stairs'], facing=b[1], half=b[2], shape=b[3]), only)
            c.keep(X, Y, Z)


def ball(c, cx, cy, cz, rx, ry, rz, family, tilt=0.0, only=None):
    """Smooth ellipsoid (an egg stone when ry < rx). tilt turns it in the ground plane, radians."""
    ct, st = np.cos(tilt), np.sin(tilt); r = max(rx, rz)
    def inside(x, y, z):
        a, b = (x - cx) * ct + (z - cz) * st, -(x - cx) * st + (z - cz) * ct
        return (a / rx) ** 2 + ((y - cy) / ry) ** 2 + (b / rz) ** 2 <= 1
    smooth(c, int(np.floor(cx - r)), int(np.floor(cy - ry)), int(np.floor(cz - r)), int(np.ceil(cx + r)), int(np.ceil(cy + ry)), int(np.ceil(cz + r)), inside, family, only)
