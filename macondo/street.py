"""The main street, drawn piece by piece by the zones it crosses, so that all pieces match."""
import numpy as np

from . import arch, flora

MAIN_Z = -23


def main_street(w, x0, x1, gaps=(), age=.4, lamps=True, trees=True):
    """Stretch of the main street from x0 to x1 (z -27..-19): earth carriageway z -25..-21 with ruts, swept strips with old
    almonds on both sides (north row z=-27 at x = 8 mod 12, south row z=-19 at x = 2 mod 12), oil lamps between them.
    gaps: x positions of doors or gates; no tree or lamp stands within 4 blocks of them. age: share of old, dusty, broken trees.
    Stop at x1=196 at the latest (river bank). Call it after levelling and before the houses; tree positions do not depend on where a zone starts."""
    y = lambda x, z: w.ground(x, z)
    for z0, z1 in ((-27, -26), (-20, -19)):
        w.shape(x0, 0, z0, x1, 0, z1, lambda X, Y, Z: X * 0 == 1, 'dirt')
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                h = y(x, z); r = np.random.default_rng((x + 600) * 4096 + z + 600).random()
                w.set(x, h, z, 'coarse_dirt' if r < .34 else 'packed_mud' if r < .74 else 'rooted_dirt' if r < .82 else 'grass_block')
                if w.name(x, h + 1, z) in arch._WEEDS: w.set(x, h + 1, z, 'air')
                if r > .90: w.set(x, h + 1, z, 'short_grass')
                elif r < .10: w.set(x, h + 1, z, 'leaf_litter[segment_amount=%d]' % (1 + int(r * 40) % 4))
    arch.road(w, [(x0, MAIN_Z), (x1, MAIN_Z)], 5, 'tierra')
    clear = lambda x: all(abs(x - g) > 4 for g in gaps)
    for x in range(x0, x1 + 1):
        for z, phase in ((-27, 8), (-19, 2)):
            if trees and x % 12 == phase and clear(x) and x0 + 1 <= x <= x1 - 1:
                r = np.random.default_rng(x * 31 + z + 9000); old = r.random() < age
                flora.almond(w, x, y(x, z), z, size=float(r.uniform(.78, 1.02)), old=old, limewash=not old and r.random() < .4, autumn=float(r.choice([0, .25, .4])), rng=r)
            if lamps and x % 24 == (14 if z == -27 else 20) and clear(x) and x0 + 1 <= x <= x1 - 1:
                arch.lamp(w.frame(x, y(x, z), z), 'aceite')
    for x in range(x0, x1 + 1):                                  # tufts whose ground became a root
        for z in (-27, -26, -20, -19):
            h = y(x, z)
            if w.name(x, h, z).endswith('_wood') and w.name(x, h + 1, z) in ('short_grass', 'leaf_litter'): w.set(x, h + 1, z, 'air')
