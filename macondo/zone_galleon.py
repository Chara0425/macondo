"""The ship in the jungle: path from the gypsy camp, enchanted region, clearing with the galleon, gorge, ash-grey sea.

Ship coordinates (X, Y, Z): X blocks forward of the sternpost, Y above the keel square to the decks, Z to starboard.  The bow looks
west, starboard is north, and the whole ship leans 6 degrees to starboard: `ship()` and `free()` go to and fro.  `Heel` is a canvas that
takes upright drawings (furniture, props) and leans them with the ship."""
import itertools
import math

import numpy as np

from . import arch as A
from . import blocks as bl
from . import flora
from . import furn as F
from . import galleon_props as G
from . import models, nbt, people, props_a, props_b, smooth as sm
from .blocks import S, AIR
from .props_b import noise
from .world import Canvas, X0 as WX0, Z0 as WZ0

XS, YS, ZS = 147., 64.5, -303.                     # block-centre coordinates of the keel line under the sternpost
PHI = math.radians(6); C_, S_ = math.cos(PHI), math.sin(PHI)
BOX = (76, 64, -320, 152, 116, -286)               # everything of the ship
HULL = (90, 64, -315, 152, 92, -290)


def ship(x, y, z):
    n, d = ZS - z, y - YS; return XS - x, d * C_ + n * S_, n * C_ - d * S_


def free(X, Y, Z):
    """Entity position of a point of the ship."""
    return XS - X + .5, YS + Y * C_ - Z * S_ + .5, ZS - (Z * C_ + Y * S_) + .5


def cell(X, Y, Z): return tuple(int(math.floor(v)) for v in free(X, Y, Z))


def sheer(X): return .0034 * (np.asarray(X, float) - 21) ** 2


def dsheer(X, base):
    """Rise of a deck at X; the floors of the after cabins are laid level."""
    s = sheer(X); flat = {GUN: 9, UPPER: 11, QUARTER: 8, POOP: 8.7}.get(base); return s if flat is None else np.where(np.asarray(X) < flat, 1., s)


def half_t(t, Y):
    """Half breadth at the share t (0 stern .. 1 stem) of the length the hull has at height Y."""
    plan = np.where(t < .55, .68 + .32 * np.sin(np.clip(t / .55, 0, 1) * np.pi / 2) ** .9, np.sqrt(np.clip(1 - np.clip((t - .55) / .45, 0, 1) ** 2.4, 0, 1)))
    run = np.clip(t / .30, 0, 1) ** .8; low = np.clip(Y / 7, 0, 1)
    under = (.5 * run + (1 - .5 * run) * (1 - (1 - low) ** 2.4)) * (run * (1 - low) + low); above = 1 - .22 * np.clip((Y - 7) / 13, 0, 1)
    return 6.7 * plan * np.where(Y < 7, under, above)


def half(X, Y):
    """Half breadth of the hull, 0 outside."""
    x0 = np.where(Y < 9, 3.3 * (1 - np.clip(Y / 9, 0, 1)), -(Y - 9) * .12); x1 = 40 + 8 * np.clip(Y / 11, 0, 1) ** .55
    return np.where((X >= x0) & (X <= x1) & (Y >= 0), half_t(np.clip((X - x0) / (x1 - x0), 0, 1), Y), 0)


GUN, UPPER, QUARTER, POOP, FORE = 6.8, 11.57, 16.5, 20.5, 16.1                        # deck surfaces amidships; the sheer comes on top
QX, PX, FX, BX = 16.5, 8.5, 33.5, 43.4                                                # quarterdeck ends, poop ends, forecastle begins, ends


def rail(X, Z=0.):
    r = np.select([X < PX, X < QX, X < FX, X < BX], [POOP + 1.5, QUARTER + 1.5, UPPER + 1.4, FORE + 1.4], UPPER + .6)
    for a, h in ((PX, 1.6), (QX, 1.8)): r = r + h * np.clip(1 - (X - a) / 1.6, 0, 1) ** 2 * (X >= a)                    # scrolls where the side steps down
    r = r + 1.6 * np.clip(1 - (FX - X) / 1.6, 0, 1) ** 2 * (X < FX) * (X > QX)
    r = r + np.where(X < 1.2, 1.5 * np.cos(np.clip(np.asarray(Z) / 4.6, -1, 1) * np.pi / 2) ** .7, 0)                  # taffrail
    return r + sheer(X)


# ------------------------------------------------------------------ drawing in ship coordinates
def _grid(box):
    x0, y0, z0, x1, y1, z1 = box; ys, zs, xs = np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1].astype(float); return xs, ys, zs


def solid(w, box, inside, fams, pick=None, hollow=None, only=None, fat=False):
    """macondo.smooth in ship coordinates; fams = [(full, stairs, slab), ...], pick(X, Y, Z) -> number of the family of each block.
    inside / hollow get (X, Y, Z, Xc, Yc, Zc): the sample point and the middle of its block."""
    xs, ys, zs = _grid(box); c = ship(xs, ys, zs); m = np.zeros(xs.shape, int)
    for bit, (dy, dz, dx) in enumerate(itertools.product((-.25, .25), repeat=3)):
        p = ship(xs + dx, ys + dy, zs + dz); v = inside(*p, *c)
        if hollow is not None: v = v & ~hollow(*p, *c)
        m |= v.astype(int) << bit
    if fat: m[(m & 240) == 240] = 255                                                   # no half blocks hanging under a deck
    k = np.zeros(xs.shape, int) if pick is None else pick(*c)
    for code in np.unique(m):
        b = sm._BEST[int(code)]
        if b is None: continue
        for f in np.unique(k[m == code]):
            full, stairs, slab = fams[f]; q = (m == code) & (k == f); X, Y, Z = (a[q].astype(int) for a in (xs, ys, zs))
            if b[0] == 'full': w.paint(X, Y, Z, full, only)
            elif b[0] == 'slab': w.paint(X, Y, Z, S(slab, type=b[1]), only)
            else: w.paint(X, Y, Z, S(stairs, facing=b[1], half=b[2], shape=b[3]), only); w.keep(X, Y, Z)


def where(box, cond):
    """World cells whose middles satisfy cond(X, Y, Z)."""
    xs, ys, zs = _grid(box); m = cond(*ship(xs, ys, zs)); return xs[m].astype(int), ys[m].astype(int), zs[m].astype(int)


def fill(w, box, cond, s, only=None): w.paint(*where(box, cond), s, only)


STRIP = ('stripped_spruce_wood[axis=x]', 'spruce_stairs', 'spruce_slab')
PALE = ('pale_oak_planks', 'pale_oak_stairs', 'pale_oak_slab')
WHITE = ('stripped_pale_oak_wood[axis=x]', 'pale_oak_stairs', 'pale_oak_slab')
DARK = ('pale_oak_wood[axis=x]', 'tuff_stairs', 'tuff_slab')
DARKV = ('pale_oak_wood', 'tuff_stairs', 'tuff_slab')
DARKZ = ('pale_oak_wood[axis=z]', 'tuff_stairs', 'tuff_slab')
CALC = ('calcite', 'diorite_stairs', 'diorite_slab')
BRAIN = ('dead_brain_coral_block', 'andesite_stairs', 'andesite_slab')
BUBBLE = ('dead_bubble_coral_block', 'tuff_stairs', 'tuff_slab')
MOSSY = ('mossy_cobblestone', 'mossy_cobblestone_stairs', 'mossy_cobblestone_slab')
MOSS = ('moss_block', 'mossy_cobblestone_stairs', 'mossy_cobblestone_slab')
PMOSS = ('pale_moss_block', 'andesite_stairs', 'andesite_slab')
BONE = ('bone_block[axis=x]', 'polished_diorite_stairs', 'polished_diorite_slab')
STEM = ('mushroom_stem', 'pale_oak_stairs', 'pale_oak_slab')
SPRUCE = ('spruce_planks', 'spruce_stairs', 'spruce_slab')
DOAK = ('dark_oak_planks', 'dark_oak_stairs', 'dark_oak_slab')
BRICK = ('bricks', 'brick_stairs', 'brick_slab')
MUDB = ('mud_bricks', 'mud_brick_stairs', 'mud_brick_slab')
RED = ('pink_terracotta', 'pale_oak_stairs', 'pale_oak_slab')
BLUE = ('light_blue_terracotta', 'pale_oak_stairs', 'pale_oak_slab')
GOLD = ('yellow_terracotta', 'pale_oak_stairs', 'pale_oak_slab')
COPPER = ('waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper_stairs', 'waxed_oxidized_cut_copper_slab')
FAMS = [PALE, WHITE, DARK, CALC, BRAIN, BUBBLE, MOSSY, MOSS, PMOSS, BONE, STEM, SPRUCE, RED, BLUE, GOLD, DARKV, DARKZ, COPPER, STRIP, DOAK, BRICK, MUDB]
PORTS = (8, 12, 16, 20, 24, 33, 37)                                                   # gun ports, X; both sides (the breach has eaten one)
RIBS = tuple(range(6, 44, 4))
MASTS = ((23., 46.5, 1.), (38., 41., .95), (13., 38.5, .8))                          # X, top, radius of main, fore and mizzen


CORNERS = [(dx, dy * C_ - dz * S_, -dz * C_ - dy * S_) for dx in (-.5, .5) for dy in (-.5, .5) for dz in (-.5, .5)]


def within(Xc, Yc, Zc, over=.40):
    """Blocks that lie with all their corners behind the smooth planking of galleon_skin."""
    m = np.ones(np.shape(Xc), bool)
    aft = np.where(Yc < 9, 3.3 * (1 - np.clip(Yc / 9, 0, 1)), -(Yc - 9) * .12)
    for a, b, c in CORNERS: m &= np.abs(Zc + c) <= half(np.maximum(Xc + a, aft + .45), Yc + b) + over
    return m & (Xc >= aft + .06)


def deckline(X): return np.select([X < PX, X < QX, X < FX, X < BX], [POOP, QUARTER, UPPER, FORE], UPPER) + sheer(X)


def hull(w):
    """The body of the ship; above the decks the sides are too thin for blocks: barriers stand there and galleon_skin draws them."""
    out = lambda X, Y, Z, Xc, Yc, Zc: np.where(Yc > 3.4, within(Xc, Yc, Zc), np.abs(Z) <= half(X, Y) - .15) & (Yc <= deckline(Xc) + .35) & ((half(X, Y) > 0) | (Xc < 4))
    inn = lambda X, Y, Z, Xc, Yc, Zc: np.where(Yc > 3.4, np.abs(Zc) <= half(Xc, Yc) - 1., np.abs(Z) <= half(X, Y - .5) - 1.) & (Y > 1.1) & (X > np.where(Yc < 9, 4.6 - .36 * Yc, 1.1 - (Yc - 9) * .12)) & (half(X + 1.2, Y) > .9)
    fill(w, HULL, lambda X, Y, Z: (np.abs(Z) <= half(X, Y)) & (Y > 1.1), AIR)
    solid(w, HULL, out, FAMS, lambda X, Y, Z: np.where(noise(X / 3, Y * 1.1, Z / 3) > .25, 11, 19), hollow=inn)
    w.gal_rail = where(HULL, lambda X, Y, Z: (np.abs(Z) <= half(X, Y) + .35) & (np.abs(Z) > half(X, Y) - .75) & (Y > deckline(X) + .35) & (Y < np.maximum(rail(X), deckline(X) + 1.5)) & (half(X, Y) > 0) & (X < 46.5))


def deck(w, x0, x1, base, fams, pick, holes=None, thick=.52):
    f = lambda X, Y, Z, Xc, Yc, Zc: (np.abs(Zc) <= half(Xc, Yc) - .9) & (np.abs(Y - base - dsheer(Xc, base) + thick / 2) < thick / 2) & (Xc >= x0) & (Xc <= x1) & (Y > 1)
    solid(w, HULL, f if holes is None else (lambda *a: f(*a) & ~holes(a[3], a[5])), fams, pick, fat=True)


def _deckpick(a, b, c, t1=.45, t2=-.5):
    """Boards in long runs: family a, runs of b and c."""
    return lambda X, Y, Z: np.select([noise(X / 7, np.floor(Z) * 2.7, Y / 3) > t1, noise(X / 7, np.floor(Z) * 2.7, Y / 3) < t2], [b, c], a)


def main_hatch(X, Z): return (X > 27.4) & (X < 32.6) & (np.abs(Z) < 2.3)
def aft_hatch(X, Z): return (X > 16.9) & (X < 21.6) & (Z > -3.6) & (Z < -1.5)
def broken(X, Z, k, t=.62): return noise(X / 2.6, Z / 1.7, k) > t


def _upperfloor(X, Y, Z):
    out = _deckpick(0, 1, 10)(X, Y, Z); i = np.rint(X).astype(int); j = np.rint(Z * C_ + Y * S_).astype(int)
    out = np.where(X < 11, np.where((i + j) % 2 == 0, 19, 0), out); out = np.where((X >= 11) & (X < 16), _deckpick(11, 18, 18)(X, Y, Z), out)
    return np.where(X > 34, 20, out)


def _quarterfloor(X, Y, Z): return np.where(X < 8, _deckpick(11, 18, 19, .3, -.4)(X, Y, Z), _deckpick(0, 1, 10)(X, Y, Z))


def decks(w):
    deck(w, 2, 44, 2., FAMS, _deckpick(11, 7, 18, .55, -.5), thick=.9)
    deck(w, 2, 44, GUN, FAMS, _deckpick(11, 18, 18, .55, -.6), lambda X, Z: main_hatch(X, Z) | (broken(X, Z, 3.) & (X > 9) & (X < 40) & (np.abs(Z) > 1.2)))
    deck(w, 1, 44, UPPER, FAMS, _upperfloor, lambda X, Z: main_hatch(X, Z) | aft_hatch(X, Z) | (broken(X, Z, 8., .56) & (X > QX + 1) & (X < FX - 1)))
    deck(w, 0, QX + .3, QUARTER, FAMS, _quarterfloor, lambda X, Z: broken(X, Z, 23., .5) & (X > PX + 1) & (X < 13.4) & (Z > 1.9))
    deck(w, 0, PX + .3, POOP, FAMS, _deckpick(0, 1, 10), lambda X, Z: broken(X, Z, 41., .72) & (X < 6) & (X > 2))
    deck(w, FX - .3, BX + .5, FORE, FAMS, _deckpick(0, 1, 10), lambda X, Z: broken(X, Z, 33., .6) & (X > FX + 1.5))


def bulkheads(w):
    """The walls across the ship: quarterdeck front, poop front, forecastle back and front, great cabin, gun room."""
    def wall(X, y0, y1, plain=False):
        xs, ys, zs = where(HULL, lambda x, Y, Z: (np.abs(x - X) < .5) & (np.abs(Z) < half(x, Y) - .5) & (Y > y0 + dsheer(X, y0)) & (Y < y1 + sheer(X) + .6))
        for x, y, z in zip(xs, ys, zs):
            if not w.is_air(x, y, z): continue
            c = int(z - (ZS - round((y0 + 1.5) * S_)))
            if plain: k = 'stripped_spruce_log' if c % 3 == 0 else 'spruce_planks'
            else: k = 'pale_oak_planks'
            w.set(x, y, z, k)
    wall(16, UPPER, QUARTER - .4); wall(11, UPPER, QUARTER - .4); wall(8, QUARTER, POOP - .4); wall(34, UPPER, FORE - .4); wall(43, UPPER, FORE - .4)
    wall(9, GUN, UPPER - .4, True); wall(12, 2., GUN - .4, True); wall(35, 2., GUN - .4, True)


def ports(w):
    """Gun ports with their lids standing up; returns [(X, side, x, y, z)] of the hole cells."""
    out = []
    for X in PORTS:
        for s in (-1, 1):
            if s < 0 and X == 28: continue
            Y = GUN + sheer(X) + 1.05; h = float(half(np.float64(X), np.float64(Y))); x, y, z = cell(X, Y, s * (h - .3)); d = -s                      # d: world z step outwards
            while not w.is_air(x, y, z + d): z += d
            for q in range(3): w.set(x, y, z - q * d, 'air') if q == 0 or bl.STATE_NAME[w.get(x, y, z - q * d)].startswith(('pale_oak', 'stripped_pale', 'mushroom', 'calcite', 'tuff', 'moss', 'dead', 'bone', 'diorite')) else None
            out.append((X, s, x, y, z))
    return out


def big_breach(X, Y, Z): return (Z < -2.6) & (((X - 28.6) / 3.3) ** 2 + ((Y - 4.4) / 3.9) ** 2 + .42 * noise(X / 1.3, Y / 1.3, 77.) < 1) & (Y * C_ - Z * S_ > 2.02) & (Z > -8.5)
def small_breach(X, Y, Z): return (Z > 2.6) & (((X - 36.5) / 1.7) ** 2 + ((Y - 3.9) / 2.5) ** 2 + .3 * noise(X, Y, 7.) < 1) & (Y * C_ - Z * S_ > 2.02) & (Z < 8.5)


def breach(w):
    """The hole in the port side: natural way in. A second, smaller one to starboard where a root has pushed the planks out."""
    fill(w, HULL, big_breach, AIR); fill(w, HULL, small_breach, AIR)


CHASE = (-302, -306)                                                                    # z of the two stern ports of the gun room


def stern(w):
    """Block core of the flat stern: wall, double door to the gallery, openings behind the painted windows, the gallery floor in half steps."""
    g = 77; w.clear(149, 73, -313, 154, 92, -295)
    for y in range(74, 88):
        x = 147 if y < g else 148
        for z in range(-312, -294):
            Xc, Yc, Zc = ship(x, y, z)
            if max(abs(Zc + c) - float(half_t(np.float64(0), np.float64(Yc + b))) for a, b, c in CORNERS) < .43 and Yc < POOP + 1.9: w.set(x, y, z, 'pale_oak_planks') if Yc < POOP + 1.05 else w.gal_cores.append((x, y, z))
    inside = lambda x, y, z: (lambda X, Y, Z: abs(Z) < float(half_t(np.float64(0), np.float64(Y))) - 1.)(*ship(x, y, z))
    for x in (145, 146, 147):
        for z in range(-312, -294):
            for y in (*range(g + 1, g + 5), *range(g + 5, g + 9)):
                if inside(x, y, z): w.set(x, y, z, 'air')
            for y, k in ((g, 'dark_oak_planks'), (g + 5, 'spruce_slab')):
                if x > 145 and inside(x, y, z): w.set(x, y, z, k)
    for z in CHASE: w.set(147, 74, z, 'air'); [w.set(147 - k, 74, z, 'air') for k in range(1, 4)]
    w.clear(146, 73, -306, 146, 75, -302)
    for q, z in enumerate((-304, -305)): w.set(148, g, z, 'pale_oak_planks'); w.door(148, g + 1, z, 'east', 'pale_oak', ('right', 'left')[q], True)
    for z in (-302, -307): w.fill(148, g + 2, z, 148, g + 3, z, 'barrier')
    for z in (-303, -305, -307): w.fill(148, g + 6, z, 148, g + 8, z, 'barrier')
    for a in range(-4, 6):                                                              # gallery floor, leaning in half steps
        for x in (149, 150): w.set(x, g + (a < -2), -304 - a, S('pale_oak_slab', type='top' if -3 < a < 3 else 'bottom'))
        w.fill(151, g, -304 - a, 151, g + 2, -304 - a, 'barrier')
    for z in (-299, -310): w.fill(149, g, z, 151, g + 2, z, 'barrier')


def beam(w, p, q, fam=DARK, axis='x', only=None):
    """Spar one block thick between two points of the ship, climbing in half steps."""
    a, b = np.array(free(*p)), np.array(free(*q)); i = 0 if axis == 'x' else 2
    if a[i] > b[i]: a, b = b, a
    for v in range(int(math.floor(a[i])), int(math.floor(b[i])) + 1):
        t = np.clip((v + .5 - a[i]) / (b[i] - a[i]), 0, 1); c = a + (b - a) * t; c[i] = v + .5; x, z = int(math.floor(c[0])), int(math.floor(c[2])); lo = round((c[1] - .5) * 2) / 2; y = int(math.floor(lo))
        if lo == y: w.paint([x], [y], [z], fam[0], only)
        else: w.paint([x], [y], [z], S(fam[2], type='top'), only); w.paint([x], [y + 1], [z], S(fam[2], type='bottom'), only)


YARDS = [(23., 26., 12.6, .56), (23., 38.2, 7.4, .46), (38., 23.6, 10.4, .54), (38., 34.2, 6.2, .44)]               # X of the mast, Y, half length, radius
TOPS = [(23., 29.2, 2.7), (38., 26.4, 2.4), (13., 30.2, 1.8)]


def cock(y): return -.012 if y == 34.2 else .02 if y == 26. else 0.                      # some yards hang askew


def brace(y):
    """The yards swing round their masts as the last wind left them: cosine and sine of the angle, by the height of the yard."""
    a = math.radians({26.: 27, 38.2: 34, 23.6: 38, 34.2: 21}.get(y, 0)); return math.cos(a), math.sin(a)


def lubber(X, Z_, X0): return (X0 == 23.) & (np.abs(X - 21.) < .62) & (np.abs(Z_ + .1) < .8)      # hole for the ladder in the main top


def masts(w):
    """Cores of the masts, one block thick inside the round timber of galleon_skin, and the floors of the tops."""
    for X, top, r in MASTS:
        y1 = {23.: 30.5, 38.: 27.6}.get(X, 31.)
        w.gal_cores += list(zip(*where(BOX, lambda x, Y, Z: (np.abs(x - X) < .5) & (np.abs(Z) < .52) & (Y > (GUN if X == 13. else 1.5)) & (Y < y1))))
    for X, y, r in TOPS:
        fill(w, BOX, lambda x, Y, Z: ((x - X) ** 2 + Z ** 2 < (r - .3) ** 2) & (np.abs(Y - y + .85) < .5) & ~lubber(x, Z, X), 'pale_oak_planks', only=['air'])
        fill(w, BOX, lambda x, Y, Z: (np.abs(np.hypot(x - X, Z) - r) < .6) & (np.abs(Y - y - .4) < .9), 'barrier', only=['air'])


# ------------------------------------------------------------------ things that lean with the ship
_RX = models._rot('x', -math.degrees(PHI))


def _quat(M):
    """Rotation matrix -> quaternion x, y, z, w."""
    q = np.zeros(4); t = np.trace(M)
    if t > 0: k = math.sqrt(t + 1) * 2; q[:] = (M[2, 1] - M[1, 2]) / k, (M[0, 2] - M[2, 0]) / k, (M[1, 0] - M[0, 1]) / k, k / 4
    else:
        i = int(np.argmax(np.diag(M))); j, l = (i + 1) % 3, (i + 2) % 3; k = math.sqrt(1 + M[i, i] - M[j, j] - M[l, l]) * 2
        q[i], q[j], q[l], q[3] = k / 4, (M[j, i] + M[i, j]) / k, (M[l, i] + M[i, l]) / k, (M[l, j] - M[j, l]) / k
    return q


class Heel(Canvas):
    """Draws upright, stands leaning.  Same axes as the world, but level with the decks: height y means 65 + Y of the ship, the keel line is
    z = -302.5.  Blocks become block displays (no collision), displays and props lean, people and animals only move to their place."""
    def __init__(self, w, ox=0, oy=0, oz=0, k=0, mir=False): super().__init__(w, ox, oy, oz, k, mir)

    def frame(self, x, y, z, turns=0, mirror=False):
        c = Canvas.frame(self, x, y, z, turns, mirror); return Heel(self.w, c.ox, c.oy, c.oz, c.k, c.mir)

    def set(self, x, y, z, s, nbt_text=None):
        if bl.STATE_NAME[S(s)] == 'light': X, Y, Z = self.pt(x, y, z); c = cell(XS - X, Y - 65 + .5, -(Z + 303)); return self.w.set(*c, s) if self.w.is_air(*c) else None
        if bl.IS_AIR[S(s)]: return
        self.block_display(x + .5, y, z + .5, s)

    def fill(self, x0, y0, z0, x1, y1, z1, s):
        for x, y, z in itertools.product(range(x0, x1 + 1), range(y0, y1 + 1), range(z0, z1 + 1)): self.set(x, y, z, s)

    def entity(self, x, y, z, text, yaw=0, pitch=0):
        d = nbt.snbt(text) if isinstance(text, str) else dict(text); u = self.ptc(x, y, z); yaw = self.yaw(yaw); p = free(XS + .5 - u[0], u[1] - YS - .5, ZS + .5 - u[2])
        if d['id'].endswith('_display') and isinstance(d.get('transformation'), dict):
            t = d['transformation']; M = _RX @ models._rot('y', -yaw) @ models._rot('x', pitch); lq = [float(v) for v in t['left_rotation']]; L = M @ _qm(lq); tr = M @ np.array([float(v) for v in t['translation']])
            d['transformation'] = {**t, 'left_rotation': [nbt.Float(float(v)) for v in _quat(L)], 'translation': [nbt.Float(float(v)) for v in tr]}; yaw = pitch = 0
            if d['id'] != 'minecraft:text_display':                                    # the light comes from the cell of the position: lift it out of the floor
                q = list(p); k = 0
                while k < 5 and not bl.IS_AIR[self.w._get(*(int(math.floor(v)) for v in q))] and FULL[self.w._get(*(int(math.floor(v)) for v in q))]: q[1] += .25; k += 1
                if 'brightness' not in d and not bl.IS_AIR[self.w._get(*(int(math.floor(v)) for v in q))]: d['brightness'] = {'sky': nbt.Int(6), 'block': nbt.Int(9)}              # standing in a step or a plant: no light of its own there
                if k and k < 5: d['transformation']['translation'][1] = nbt.Float(float(d['transformation']['translation'][1]) - (q[1] - p[1])); p = q
        d['Pos'] = [nbt.Double(float(v)) for v in p]; d['Rotation'] = [nbt.Float(yaw), nbt.Float(pitch)]; self.w.add_entity(d)


def _qm(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def up(X, Y, Z):
    """Heel coordinates of a point of the ship."""
    return XS + .5 - X, YS + .5 + Y, ZS + .5 - Z


FAR = '{view_range:4f,Tags:["gal_far"]}'                                             # the tag keeps them out of the streamed small things: seen from everywhere


# ------------------------------------------------------------------ rigging and what grows in it
def hang(w, x, y, z, what, n=1):
    """Something hanging under the block above (x, y, z), n cells long at the most."""
    for k in range(n):
        if not w.is_air(x, y - k, z): n = k; break
    for k in range(n):
        last = k == n - 1
        if what == 'moss': w.set(x, y - k, z, S('pale_hanging_moss', tip=last))
        elif what == 'berries': w.set(x, y - k, z, S('cave_vines' if last else 'cave_vines_plant', berries=bool((k + x) % 3 == 0)))
        elif what == 'chain': w.set(x, y - k, z, 'iron_chain')
        else: w.set(x, y - k, z, what); break


FULL = models.bake()['fullface'].all(1)
CARRY = np.array([n is not None and n.endswith(('_wood', '_log', 'moss_block')) for n in bl.STATE_NAME])


def blob(w, c, r, mix, holes=.18, only=('air',)):
    """Ragged mass of leaves."""
    keys = list(mix); p = np.array(list(mix.values()), float); ids = np.array([S(k, persistent=True) if k.endswith('leaves') else S(k) for k in keys])
    x0, y0, z0 = (int(math.floor(a - b)) for a, b in zip(c, r)); x1, y1, z1 = (int(math.ceil(a + b)) for a, b in zip(c, r)); ys, zs, xs = np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1]
    d = ((xs - c[0]) / r[0]) ** 2 + ((ys - c[1]) / r[1]) ** 2 + ((zs - c[2]) / r[2]) ** 2 + .38 * noise(xs / 1.9, ys / 1.6, zs / 1.9); m = (d < 1) & (w.rng.random(d.shape) > holes)
    pick = ids[w.rng.choice(len(ids), size=int(m.sum()), p=p / p.sum())]; w.paint(xs[m], ys[m], zs[m], lambda *a: pick, list(only))


GREEN = {'jungle_leaves': 5, 'azalea_leaves': 3, 'flowering_azalea_leaves': 1.4, 'oak_leaves': 1}
PINK = {'cherry_leaves': 9, 'flowering_azalea_leaves': 1, 'pale_oak_leaves': 1.2}


def growth(w):
    """Leaves in the tops, orchids along the spars."""
    r = w.rng
    for X, Y, Z, rx, ry in ((23, 28.6, 2.2, 1.9, 1.1), (38, 25.8, -1.9, 1.8, 1.1), (13., 29.6, 1.2, 1.5, 1.)):
        x, y, z = cell(X, Y, Z); blob(w, (x, y, z), (rx, ry, rx), GREEN, .26)
        for _ in range(9): q = r.integers(-2, 3, 2); yy = y - 2; hang(w, x + int(q[0]), yy, z + int(q[1]), ['moss', 'berries', 'moss'][r.integers(3)], int(r.integers(2, 6))) if not w.is_air(x + int(q[0]), yy + 1, z + int(q[1])) else None
    h = Heel(w)
    for X, Y, Z, n, k, yaw in ((24.4, 26.4, -10.2, 'pink', 2., 20), (24.4, 26.4, -3.4, 'white', 2.1, 0), (24.6, 26.4, 4.6, 'pink', 1.9, 200), (39.4, 24.0, -8.6, 'white', 2., -20), (39.4, 24.0, 1.8, 'pink', 2., 0), (24.4, 38.6, 1.4, 'white', 1.8, 40), (47, 20.4, 0, 'pink', 2., 40), (54.6, 23.9, 0, 'white', 1.8, 0),
                               (23, 29.0, -1.9, 'pink', 1.8, 0), (38, 26.2, -1.7, 'white', 1.7, 0), (6, 34.0, .9, 'pink', 1.9, 0), (57.4, 23.6, -3.6, 'white', 1.6, 0), (18.6, 23.4, .9, 'white', 1.6, 0)):
        G.put(h, *up(X, Y, Z), 'gal_orchid_' + n, yaw, k, extra=FAR)
    for X, Y, Z, k in ((24.5, 25.6, -10.8, 1.7), (24.5, 25.6, 1.2, 1.9), (39.5, 23.3, -9.2, 1.7), (39.5, 23.3, 9.2, 1.6), (24.5, 37.8, 6.4, 1.6), (52, 21.6, 0, 1.8), (4, 35, .9, 1.7), (59, 25., 0, 1.6)):
        G.put(h, *up(X, Y - 2 * k, Z), 'gal_orchid_hang', 0, k, extra=FAR)


STEM = [(30.4, 1.6, -.5), (30.1, 6, -.9), (30.8, 11, -.2), (30.2, 16, -.7), (29.8, 19.4, -.3)]
BOUGHS = [((30.2, 15, -.6), (34.5, 20.4, -3.4)), ((30.2, 16.4, -.6), (26.6, 21.6, 2.8)), ((29.9, 18, -.4), (29, 23.4, -4)), ((30, 17, -.5), (33, 22.6, 3.4)), ((29.8, 19, -.3), (30, 25.4, .4))]


def blossom(w):
    """The tree that grew up from the hold through the main hatch, in flower above the waist (stem and boughs: galleon_skin.tree)."""
    r = w.rng
    for q in np.concatenate([np.linspace(p, q, 14) for p, q in zip(STEM, STEM[1:])]): w.gal_cores.append(cell(*q)); w.set(*cell(*q), 'air')
    for _, e in BOUGHS: blob(w, cell(*e), (3.3, 2., 3.3), PINK, .16)
    blob(w, cell(30, 23.6, -.4), (4.6, 2.4, 4.6), PINK, .2)
    a = w._view(110, 82, -312, 124, 96, -296)
    for y, z, x in np.argwhere(np.isin(a, [S('cherry_leaves', persistent=True)])):
        x, y, z = x + 110, y + 82, z - 312
        if w.is_air(x, y - 1, z) and r.random() < .10: hang(w, x, y - 1, z, 'moss', int(r.integers(1, 4)))


def carved(w):
    """Figurehead, lanterns on the taffrail, anchor."""
    h = Heel(w); pass
    for z, k in ((-3.35, 1.4), (3.35, 1.4), (0, 1.8)):
        y = float(galleon_skin.transom_top(np.float64(z))) + .1; G.put(h, *up(-1.6, y, z), 'gal_lantern', 0, k, extra=FAR); c = cell(-1.6, y + 1.2, z); w.set(*c, S('light', level=13)) if w.is_air(*c) else None
    G.put(h, *up(43.6, 6.2, -7.2), 'gal_anchor', 12, 1.35, extra=FAR)


# ------------------------------------------------------------------ inside
TREAD = np.array([n is not None and (bool(FULL[i]) or n.endswith(('_slab', '_stairs')) or n in ('water', 'farmland', 'barrel', 'mangrove_roots')) for i, n in enumerate(bl.STATE_NAME)])


def floor(w, X, Z, base):
    """The cell on the deck `base` at (X, Z), cleared of plants, and whether the floor below it is only half a block high: (x, y, z, half)."""
    x, y, z = cell(X, base + float(dsheer(X, base)) + 1.3, Z)
    for _ in range(4):
        if TREAD[w.get(x, y - 1, z)] and not TREAD[w.get(x, y, z)]: break
        y -= 1
    n = bl.STATE_NAME[w.get(x, y, z)]
    if n in SMALL:
        if w.name(x, y + 1, z) == n: w.set(x, y + 1, z, 'air')
        w.set(x, y, z, 'air')
    s = w.get(x, y - 1, z); return x, y, z, bl.STATE_PROPS[s].get('type') == 'bottom'


def cells(w, x0, x1, base, margin=1.25):
    """All floor cells of a deck between x0 and x1: (x, y, z, X, Z, half)."""
    out = []
    for x in range(int(XS - x1), int(XS - x0) + 1):
        for z in range(-314, -291):
            X = XS - x; n = ZS - z; Y = base + float(dsheer(X, base)) + .4; Z = (n - Y * S_) / C_
            if abs(Z) > float(half(np.float64(X), np.float64(Y))) - margin: continue
            y = int(math.floor(65 + (Y + .8) * C_ - Z * S_)) + 1
            for _ in range(4):
                if w.is_air(x, y, z) and not w.is_air(x, y - 1, z): break
                y -= 1
            else: continue
            s = w.get(x, y - 1, z)
            if abs(y - (65 + (Y - .4) * C_ - Z * S_)) < 1.1: out.append((x, y, z, X, Z, bl.STATE_PROPS[s].get('type') == 'bottom'))
    return out


def spot(w, X, Z, base):
    """The whole plank of a deck nearest to (X, Z): where a sign can stand."""
    return min((c for c in cells(w, X - 3, X + 3, base) if FULL[w.get(c[0], c[1] - 1, c[2])]), key=lambda c: math.hypot(c[3] - X, c[4] - Z))[:3]


TALL = ('lilac', 'rose_bush', 'peony', 'sunflower', 'large_fern', 'tall_grass')


def garden(w, x0, x1, base, mix, keep, cover=.8, soil=('moss_block', 'rooted_dirt', 'moss_block', 'podzol', 'pale_moss_block'), seed=0., heap=.35, low=lambda X, Z: False, bare=False):
    """Flowers over a deck, thick along the sides, thin near what `keep(X, Z)` (>0 = way, share of bareness) leaves free. Returns the way cells."""
    r = w.rng; keys = list(mix); p = np.array(list(mix.values()), float); p /= p.sum(); way = []
    for x, y, z, X, Z, hf in cells(w, x0, x1, base):
        k = keep(X, Z)
        if k >= 1: way.append((x, y, z, X, Z, hf)); continue
        f = noise(np.float64(x / 2.3), np.float64(z / 2.3), seed + 3.); u = r.random(); name = bl.STATE_NAME[w.get(x, y - 1, z)]
        if u > cover * (1 - k) + .25 * f: 
            if u < .97 and not hf and r.random() < .35: w.set(x, y, z, 'moss_carpet' if f > 0 else 'pale_moss_carpet')
            continue
        if bare:
            if u < .3 and not hf and w.is_air(x, y, z): w.set(x, y, z, 'moss_carpet' if f > 0 else 'pale_moss_carpet')
            continue
        q = soil[int(np.clip((f * .5 + .5) * len(soil), 0, len(soil) - 1))]
        w.set(x, y - 1, z, q)
        lo = low(X, Z)
        if f > heap and not lo and w.is_air(x, y + 1, z) and w.is_air(x, y + 2, z) and abs(Z) > 2.4: w.set(x, y, z, q); y += 1
        g = noise(np.float64(x / 1.9 + 9), np.float64(z / 1.9), seed + 13.); n = keys[int(np.searchsorted(np.cumsum(p), np.clip(.5 + .42 * g + .25 * (r.random() - .5), 0, .999)))]
        if lo and (n in TALL or n in ('fern', 'flowering_azalea', 'azalea', 'big_dripleaf')): n = ['pink_petals', 'moss_carpet', 'poppy' if 'poppy' in mix else 'azure_bluet'][int(r.integers(3))]
        if n in TALL:
            if w.is_air(x, y + 1, z): w.tall(x, y, z, n)
            else: w.set(x, y, z, 'fern')
        elif n in ('pink_petals', 'wildflowers'): w.set(x, y, z, S(n, flower_amount=int(r.integers(2, 5)), facing=['north', 'east', 'south', 'west'][int(r.integers(4))]))
        elif n == 'big_dripleaf' and w.is_air(x, y + 1, z): w.set(x, y, z, 'big_dripleaf_stem'); w.set(x, y + 1, z, S('big_dripleaf', facing=['north', 'east', 'south', 'west'][int(r.integers(4))]))
        else: w.set(x, y, z, n)
    return way


def ceiling(w, x0, x1, base, high, mix, share=.2, avoid=lambda X, Z: False):
    """Things hanging from the deck above."""
    r = w.rng; keys = list(mix); p = np.array(list(mix.values()), float); p /= p.sum()
    for x, y, z, X, Z, hf in cells(w, x0, x1, base, .9):
        if r.random() > share or avoid(X, Z): continue
        t = y
        while t < y + high + 1 and w.is_air(x, t + 1, z): t += 1
        if t < y + 2 or not FULL[w.get(x, t + 1, z)] or not w.is_air(x, t, z): continue
        n = keys[int(r.choice(len(keys), p=p))]; l = int(r.integers(1, max(2, t - y - 0)))
        hang(w, x, t, z, n, min(l, 1 if abs(Z) < 1.3 else 3))


def doorway(w, xw, zs, base, facing, kind='pale_oak', open=False, leaf=True):
    """Door(s) in a wall across the ship at world x = xw, on a raised sill; facing = the way in."""
    X = XS - xw; ys = [floor(w, X + d, (ZS - z - (base + 1) * S_), base)[1] for z in zs for d in (-1, 1)]; y = int(np.median(ys))
    w.gal_doors.append((xw, zs, y))
    for q, z in enumerate(zs):
        w.set(xw, y - 1, z, 'pale_oak_planks'); w.clear(xw, y, z, xw, y + 1, z)
        for d in (-1, 1):                                                               # no half step inside the door frame
            if bl.STATE_PROPS[w.get(xw + d, y, z)].get('type') == 'bottom': w.set(xw + d, y, z, 'air')
        if leaf: w.door(xw, y, z, facing, kind, ('left' if (q == 0) == (facing == 'west') else 'right') if len(zs) > 1 else 'left', open)
    return y


def rootstair(w, x, y, zs, dx, n, wood='mangrove'):
    """Stairs of roots: n steps from x upwards in direction dx, over the cells zs."""
    f = 'east' if dx > 0 else 'west'; r = w.rng
    for i in range(n):
        for q, z in enumerate(zs):
            X = x + dx * i; w.clear(X, y + i, z, X, y + i + 3, z); w.set(X, y + i, z, S('spruce_stairs', facing=f)); w.keep([X], [y + i], [z])
            for k in range(y + i - 1, y - 1, -1):
                if w.is_air(X, k, z): w.set(X, k, z, 'spruce_planks')
    w.gal_stairs.append((x, y, zs, dx, n))


def firefly_lamp(w, X, Y, Z, k=.55, level=13):
    """Ship's lantern on a chain that hangs plumb though the ship does not; fireflies in it."""
    x, y, z = cell(X, Y, Z); t = y
    while w.is_air(x, t + 1, z) and t < y + 3: t += 1
    for q in range(y + 1, t + 1): w.set(x, q, z, 'iron_chain') if t < y + 3 else None
    G.put(w, x + .5, y + 1 - 2 * k, z + .5, 'gal_lantern', 20, k); w.set(x, y, z, S('light', level=level))


def shaft(w, X, Y, Z, h, wd=1., lean=14, yaw=0):
    """Light falling through a gap from (X, Y, Z) down h blocks."""
    x, y, z = free(X, Y, Z); a = math.radians(lean); w.prop(x + math.sin(a) * h / 2 * math.sin(math.radians(yaw)) * -1, y - h / 2, z, 'gal_shaft', (wd, h / 3 / math.cos(a) * 1., wd), yaw, lean, extra='{brightness:{sky:15,block:15},view_range:1f}')


def onwall(w, x, Z, base, h, face, items, wood='dark_oak'):
    """A shelf on a wall across the ship: x = the cell before the wall."""
    X = XS - x; Y = base + float(dsheer(X, base)) + .5; z = int(round(ZS - (Z * C_ + Y * S_))); y = int(math.floor(65 + Y * C_ - Z * S_)) + h; dx = {'east': -1, 'west': 1}[face]
    if FULL[w.get(x + dx, y, z)]: w.set(x, y, z, 'air'); F.shelf(w, x, y, z, face, items, wood)


def dim(w, i0):
    """arch.slat and arch.rope are made for daylight; below deck they take the light of the room."""
    for e in w.ents[i0:]:
        b = e.get('brightness')
        if b and int(b['sky']) == 15 and int(b['block']) < 15: del e['brightness']


def morphos(w, pts, resting=False, k=.34):
    for q, (x, y, z) in enumerate(pts): G.put(w, x, y, z, ['gal_morpho', 'gal_morpho_b', 'gal_whitefly'][q % 3] if not resting else 'gal_morpho_rest', float(w.rng.uniform(0, 360)), k * float(w.rng.uniform(.8, 1.2)))


SMALL = {'moss_carpet', 'pale_moss_carpet', 'fern', 'big_dripleaf', 'brown_mushroom'}


def mastway(X, Z): return any(math.hypot(X - m, Z) < (2.5 if m != 13. else 1.6) for m, _, _ in MASTS)


STARS = {'blue_orchid': 5, 'allium': 4, 'cornflower': 5, 'lilac': 2, 'lily_of_the_valley': 2.4, 'fern': 3, 'large_fern': 2, 'azure_bluet': 1.5}
ROSES = {'rose_bush': 2.4, 'peony': 2, 'red_tulip': 4, 'poppy': 4, 'pink_tulip': 3, 'fern': 3, 'flowering_azalea': 1.4, 'large_fern': 1}
EMBER = {'orange_tulip': 4, 'oxeye_daisy': 4, 'azure_bluet': 2, 'torchflower': 1.6, 'fern': 3, 'white_tulip': 2.4}
WHITES = {'white_tulip': 4, 'lily_of_the_valley': 4, 'pink_tulip': 2.4, 'peony': 1.4, 'fern': 1.6, 'pink_petals': 3}
VIOLETS = {'allium': 5, 'lilac': 2, 'cornflower': 2, 'fern': 1.6, 'pink_petals': 1}
SUNS = {'sunflower': 1.6, 'torchflower': 3, 'orange_tulip': 3, 'dandelion': 2, 'wildflowers': 2, 'fern': 1.6}
SHADE = {'fern': 5, 'large_fern': 4, 'lily_of_the_valley': 3, 'brown_mushroom': 1, 'white_tulip': 2, 'moss_carpet': 2, 'big_dripleaf': 1.4}
for _m in (STARS, ROSES, EMBER, WHITES, VIOLETS, SUNS, SHADE): SMALL |= set(_m)
HANGING = {'moss': 3, 'hanging_roots': 3, 'spore_blossom': 2, 'berries': 1.2}


def hold(w, L=None):
    """Hold: no treasure. Violets and blue orchids over the ballast, casks and olive jars, the tree, the stairs of roots, frogs in the bilge."""
    h = Heel(w); r = w.rng
    way = lambda X, Z: 1. if mastway(X, Z) or (abs(Z) < 1.2 and 13 < X < 34) or (24.5 < X < 32 and -7 < Z < .6 and abs(X - 28.6) < 2.2) or (27 < X < 34.4 and .4 < Z < 3.4) else .55 if abs(Z) < 1.9 else 0.
    rootstair(w, 119, 67, (-305, -306), -1, 5)
    # bilge pool on the low side
    pool = [c for c in cells(w, 18, 25, 2.) if c[4] > 1.9 and noise(np.float64(c[0] / 2.), np.float64(c[2] / 2.), 6.) > -.5]
    for x, y, z, X, Z, hf in pool:
        yy = 66
        if all(not w.is_air(x + a, yy, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and not w.is_air(x, yy - 1, z): w.clear(x, yy + 1, z, x, yy + 1, z); w.set(x, yy, z, 'water'); w.set(x, yy - 1, z, 'mud') if yy - 1 >= 65 else None; w.set(x, yy + 1, z, 'lily_pad') if r.random() < .33 else None
    garden(w, 13, 34, 2., STARS, way, 1., seed=1., bare=True, heap=.2)
    ceiling(w, 13, 34, 2., 4, HANGING, .3, lambda X, Z: 26 < X < 33 and Z > .5)
    # casks in their cradles along the port side aft, some burst and in bloom
    for X, Z, k in ((14, -3.3, 0), (15.2, -3.4, 1), (16.4, -3.5, 0), (17.6, -3.6, 1), (14.6, -2.2, 1), (16.8, -2.3, 0)):
        x, y, z, hf = floor(w, X, Z, 2.); w.set(x, y, z, S('barrel', facing='north')) if w.get(x, y, z) is not None else None
        if k and w.is_air(x, y + 1, z): w.set(x, y + 1, z, S('barrel', facing='up'))
    for X, Z in ((19, -3.6), (20.2, -3.9), (21.4, -3.6), (19.6, -2.7), (13.4, 2.2), (14.4, 2.6), (15.6, 2.4)):
        x, y, z, hf = floor(w, X, Z, 2.); w.set(x, y, z, 'decorated_pot[facing=%s]' % ['north', 'east', 'south'][int(r.integers(3))])
    x, y, z, hf = floor(w, 16.6, 2.6, 2.); w.set(x, y - 1, z, 'spruce_planks'); w.chest(x, y, z, 'south', ['{Slot:%db,id:"minecraft:%s",count:%d}' % (q, k, n) for q, (k, n) in enumerate((('poppy', 7), ('blue_orchid', 12), ('allium', 3), ('oxeye_daisy', 30), ('lily_of_the_valley', 1), ('wildflowers', 64), ('pink_petals', 9), ('cornflower', 17)))] +
                                                   [w.book_item('货物清单', '账房', ['一，花。\n二，花。\n三，见第一条。\n四，压舱石若干。\n\n黄金：无。\n（底舱也翻过。）'], 13)])
    w.sign(*spot(w, 18.1, 1.5, 2.), ['这里没有', '金子', '我们也翻过'], rot=3, wood='pale_oak')
    for X, Z, n, k in ((15, 3.2, 'gal_nest', .8), (22.5, -3.7, 'gal_orchid_pink', 1.1), (27, -4.4, 'gal_orchid_white', 1.2), (32.6, -3.8, 'gal_orchid_pink', 1.1), (33.6, 1., 'gal_boots', .75)):
        x, y, z, hf = floor(w, X, Z, 2.); G.put(w, x + .5, y - .5 * hf, z + .5, n, float(r.uniform(-40, 40)), k)
    for X, Z, k in ((22.6, -2.7, 'coffee'), (23.7, -3.2, 'beans'), (25., -3.9, 'maize'), (13.4, -1.7, 'salt')):
        x, y, z, hf = floor(w, X, Z, 2.); w.set(x, y, z, 'air') if bl.STATE_NAME[w.get(x, y, z)] not in ('barrel', 'decorated_pot') else None; F.sack(w, x + .5, y - .5 * hf, z + .5, kind=k, s=1.05, yaw=float(r.uniform(0, 360))); w.block_display(x + .55, y + .62 - .5 * hf, z + .45, ['cornflower', 'allium', 'blue_orchid'][int(r.integers(3))], .75, float(r.uniform(0, 90)))
    for X, Z in ((24.4, 3.3), (26, -1.7)): x, y, z = cell(X, 5.6, Z); A.slat(w, (x + .5, y + .9, z + .5), (x + .5, y - .6, z + .5), 'light_gray_wool', .06, .06); w.block_display(x + .5, y - .95, z + .5, 'iron_chain', .4)
    firefly_lamp(w, 17., 4.9, .2, .5); firefly_lamp(w, 25., 5., .9, .5); shaft(w, 30.2, 12.4, -1.4, 10.4, 3.6, 10); shaft(w, 28.4, 8.4, 1.2, 6.4, 2.4, 14, 40); shaft(w, 21., 6.4, 1.2, 4.4, 1.5, 12, 70)
    for X, Y, Z in ((14.5, 4, 2), (20.5, 4.2, -1.8), (28, 4.8, -4), (33, 4, -2)): x, y, z = cell(X, Y, Z); w.set(x, y, z, S('light', level=7)) if w.is_air(x, y, z) else None
    for X, Z, yw in ((20.6, 2.2, 30), (23.4, 3., -100), (18.6, 3.2, 170)): x, y, z, hf = floor(w, X, Z, 2.); w.animal(x + .5, y - .5 * hf + (.05 if bl.STATE_NAME[w.get(x, y - 1, z)] == 'water' else 0), z + .5, 'frog', yw, '{variant:"minecraft:warm"}') if w.is_air(x, y, z) or 1 else None
    morphos(w, [free(X, Y, Z) for X, Y, Z in ((28, 4.6, -2.4), (29.6, 5.6, -3.4), (26.4, 4, .2), (22, 4.4, -1), (31.8, 6.4, 1.4), (30, 8.4, 1.6))])


def breadroom(w):
    """Bread room behind the hold: the sacks burst, the flour went back to being wheat."""
    h = Heel(w); r = w.rng; doorway(w, 135, (-303,), 2., 'east', 'spruce', open=True); way = lambda X, Z: 1. if abs(Z + .2) < .8 else 0.
    for x, y, z, X, Z, hf in cells(w, 5, 11, 2.):
        if way(X, Z) >= 1: continue
        w.set(x, y - 1, z, 'farmland[moisture=7]'); w.set(x, y, z, S('wheat', age=int(np.clip(7 - r.exponential(.8), 3, 7)))) if w.is_air(x, y, z) else None
    for X, Z, k in ((10.6, 1.8, 'barrel[facing=up]'), (10.6, -2., 'barrel[facing=south]'), (9.4, 2.2, 'composter[level=7]'), (5.6, .8, 'hay_block')):
        x, y, z, hf = floor(w, X, Z, 2.); w.set(x, y - 1, z, 'spruce_planks'); w.set(x, y, z, k)
    for X, Z, k in ((8, 1.4, 'flour'), (6.8, -1.6, 'flour'), (8.8, -1.8, 'maize')): u = up(X, 2. + float(sheer(X)), Z); F.sack(h, *u, kind=k, s=1.05, yaw=float(r.uniform(-60, 60)))
    x, y, z, hf = floor(w, 9.6, -1.6, 2.)
    ceiling(w, 5, 11, 2., 4, {'hanging_roots': 3, 'moss': 2}, .3); firefly_lamp(w, 8., 4.8, -.2, .42, 14); x, y, z = cell(5.6, 4, 0); w.set(x, y, z, S('light', level=7)) if w.is_air(x, y, z) else None
    x, y, z, hf = floor(w, 5.2, -.4, 2.); w.sign(x, y, z, ['面包房', '面粉受了潮', '又长回', '麦子去了'], rot=12, wood='spruce')
    w.entity(*free(7.6, 3.2 + float(sheer(7.6)), 1.6), '{id:"minecraft:rabbit",RabbitType:0,NoAI:1b,PersistenceRequired:1b,Invulnerable:1b,Silent:1b}', 100)


def cabletier(w):
    """Cable tier in the bow: the anchor cable coiled down, a rattlesnake coiled in the coil, ferns; the small breach towards the gorge."""
    r = w.rng; doorway(w, 112, (-304, -305), 2., 'west', 'spruce', leaf=False); way = lambda X, Z: 1. if mastway(X, Z) or (abs(Z - .6) < 1.1 and X < 40) or (35.4 < X < 38 and Z > 0) else 0.
    for X, Z, k in ((36.6, -2.3, 1.05), (40.9, .3, .85)): x, y, z, hf = floor(w, X, Z, 2.); [w.set(x + a, y - 1, z + b, 'spruce_planks') for a in (-1, 0, 1) for b in (-1, 0, 1) if not w.is_air(x + a, y - 1, z + b)]; G.put(w, x + .5, y, z + .5, 'gal_coil', 40 * X, k); w.set(x, y, z, S('light', level=6))
    x, y, z, hf = floor(w, 40.9, .3, 2.); props_b.put(w, x + .5, y + .45, z + .5, 'snake', -90, .34)
    garden(w, 36, 42, 2., SHADE, lambda X, Z: max(way(X, Z), 1. if math.hypot(X - 36.6, Z + 2.3) < 1.5 or math.hypot(X - 40.9, Z - .3) < 1.2 else 0), .95, seed=4., bare=True); ceiling(w, 36, 42, 2., 4, {'moss': 3, 'hanging_roots': 3, 'berries': 1.6}, .3)
    firefly_lamp(w, 38., 5.1, 1.2, .42, 11); x, y, z, hf = floor(w, 39.6, 1.6, 2.); w.animal(x + .5, y - .5 * hf, z + .5, 'frog', 60, '{variant:"minecraft:warm"}')
    x, y, z, hf = floor(w, 36.2, -2.4, 2.); w.sign(x, y, z, ['锚链舱', '缆绳盘好了', '蛇也盘好了'], rot=9, wood='pale_oak')


def gundeck(w):
    """Gun deck: ten bronze guns in a bed of roses, rammers under the beams, shot in the racks, lanterns full of fireflies."""
    h = Heel(w); r = w.rng; rootstair(w, 130, 72, (-301, -302), -1, 5)
    gun = lambda X, Z: min(abs(X - q) for q in PORTS) < .95 and abs(Z) > 2; way = lambda X, Z: 1. if mastway(X, Z) or abs(Z) < 1.35 or gun(X, Z) or (16 < X < 22.6 and -3.6 < Z < 0) or (31.4 < X < 34 and Z > 0 and Z < 3) else .3 if abs(Z) < 2.2 else 0.
    garden(w, 9.8, 33.6, GUN, ROSES, way, 1., seed=7., bare=True, heap=.5, low=lambda X, Z: abs(Z) < 2.9)
    names = ['胖姑娘', '聋子', '迟到', '左撇子', '寡妇', '祖父', '星期三', '哑巴', '失眠', '最后一个', '第二个', '没名字']
    for X, sd, x, y, z in w.gal_ports:
        if not 10 < X < 34: continue
        hb = float(half(np.float64(X), np.float64(GUN + 1 + sheer(X)))); u = up(X, GUN + float(sheer(X)), sd * (hb - 1.72)); q = floor(w, X, sd * (hb - 2), GUN)
        for d in range(0, 4): a = z + (1 if sd > 0 else -1) * d; w.set(x, q[1], a, 'air') if d and bl.STATE_NAME[w.get(x, q[1], a)] not in FAMNAMES else None
        G.put(h, *u, 'gal_cannon', 180 if sd > 0 else 0, 1.12); e = GUN + float(sheer(X))
        for d in (-1, 1): A.rope(h, up(X + d * .42, e + .75, sd * (hb - 2.9)), up(X + d * 1.0, e + .95, sd * (hb - 1.6)), .12, 'brown_terracotta', .06, 2)
        F.pot(h, *up(X + .85, e, sd * (hb - 3.2)), s=.34) if int(X) % 8 == 0 else None
        i = names.pop(0); q = up(X, e + 2.05, sd * (float(half(np.float64(X), np.float64(e + 2.2))) - 1.66)); h.block_display(q[0], q[1] - .06, q[2] - sd * .02, 'dark_oak_planks', (1.1, .34, .05)); h.text(q[0], q[1], q[2] + sd * .02, i, .62, yaw=0 if sd > 0 else 180, color='#d8c48c')
    for X, Z, yw in ((14, 1.75, 90), (18, 1.8, 90), (26, -1.8, 90), (22, 2., 90)): G.put(h, *up(X, GUN + float(sheer(X)), Z), 'gal_shot', yw + 180 * (Z > 0), .85)
    for X in (14.4, 20.4, 25.4): A.slat(h, up(X - 2., UPPER + float(sheer(X)) - 1.75, 2.6), up(X + 2., UPPER + float(sheer(X)) - 1.75, 2.6), 'stripped_spruce_log', .09, .09); h.block_display(*up(X + 2.05, UPPER + float(sheer(X)) - 1.95, 2.6), 'light_gray_wool', (.3, .3, .3))      # rammers and sponges
    ceiling(w, 10, 33.6, GUN, 4, {'moss': 3, 'hanging_roots': 3, 'spore_blossom': 2.4, 'berries': .8}, .3, lambda X, Z: 16 < X < 22 and Z < 0 or abs(Z) < .8)
    for X, Z in ((13., .3), (24.6, -.9), (32.8, -1.6)): firefly_lamp(w, X, UPPER - 1.7 + float(sheer(X)), Z, .5)
    shaft(w, 19, 11.8, -2.4, 4.8, 2.2, 10); shaft(w, 25.6, 11.6, 2.4, 4.6, 1.6, 14, 80); shaft(w, 32, 11.8, -3, 4.8, 1.8, 12, 20)
    for X, Y, Z in ((12, 9, -3), (16, 9, 3.4), (22, 9, -3.4), (27, 9.2, 3), (30, 9.2, -3.6), (33, 9.4, 1)): x, y, z = cell(X, Y, Z); w.set(x, y, z, S('light', level=7)) if w.is_air(x, y, z) else None
    w.sign(*spot(w, 20.6, 1.7, GUN), ['十二磅炮', '最后开火', '是哪年？', '玫瑰记不清'], rot=6, wood='pale_oak')
    for X, Z, n, k, yw in ((25.6, 1.7, 'gal_orchid_white', 1., 30), (11.2, -2., 'gal_boots', .75, 200), (15.8, 2.2, 'gal_orchid_pink', .9, 0)): x, y, z, hf = floor(w, X, Z, GUN); G.put(w, x + .5, y - .5 * hf, z + .5, n, yw, k)
    morphos(w, [free(X, Y, Z) for X, Y, Z in ((13, 9.4, 1.2), (17, 9.8, 1.4), (24, 9.2, 1.9), (28.6, 9.6, 2.6))])


FAMNAMES = {f[0].split('[')[0] for f in FAMS} | {'spruce_slab', 'pale_oak_slab'}


def gunroom(w):
    """Gun room aft: the great tiller under the beams, two stern guns, helmets on their pegs with plants in them, a puddle and its frogs."""
    h = Heel(w); r = w.rng; doorway(w, 138, (-304,), GUN, 'east', 'spruce', open=True)
    garden(w, 2, 8.4, GUN, SHADE, lambda X, Z: 1. if abs(Z) < 1. and X > 1.5 or abs(abs(Z) - 2.1) < .9 and X < 5.4 else 0., 1., seed=11., bare=True, low=lambda X, Z: X < 6); s = float(sheer(2))
    for Z in (-2.1, 2.1): G.put(h, *up(3.4, GUN + s, Z), 'gal_cannon', -90, .95)
    A.slat(h, up(.8, GUN + s + 2.75, 0), up(8, GUN + s + 2.6, 0), 'stripped_pale_oak_wood', .42, .36); A.slat(h, up(5., GUN + s + 2.4, -2.8), up(5., GUN + s + 2.4, 2.8), 'pale_oak_wood', .3, .2)
    for q, (Z, k) in enumerate(((-2.9, 'gal_morion'), (-1.7, 'gal_morion'), (1.9, 'gal_morion'))): u = up(8.35, GUN + float(sheer(8)) + 1.5, Z); h.block_display(u[0], u[1] - .12, u[2], 'spruce_planks', (.5, .1, .7)); G.put(h, *u, k, 90, .55)
    for Z, a in ((-2.6, 12), (-2.2, 2), (2.6, -10), (3., 4)): A.slat(h, up(8.3, GUN + 1.2, Z), up(8.45, GUN + 4.4, Z + a / 40), 'spruce_wood', .07, .07); h.block_display(*up(8.45, GUN + 4.3, Z + a / 40), 'iron_block', (.06, .34, .12))
    ceiling(w, 2, 8.4, GUN, 4, {'moss': 3, 'hanging_roots': 2, 'berries': 1.}, .22, lambda X, Z: abs(Z) < 1); firefly_lamp(w, 6.4, GUN + s + 2.5, 1.2, .42, 12)
    x, y, z, hf = floor(w, 6.6, 2.6, GUN); w.set(x, y - 1, z, 'spruce_planks'); w.set(x, y, z, 'water_cauldron[level=3]'); w.animal(x + .5, y + .9, z + .5, 'frog', 30, '{variant:"minecraft:warm"}')
    x, y, z, hf = floor(w, 7.4, -1.6, GUN); w.sign(x, y, z, ['舵柄', '往左推', '森林也往左'], rot=13, wood='spruce')


def crew(w):
    """Crew's quarters under the forecastle: seven hammocks, seven nests. One of them holds no eggs."""
    h = Heel(w); r = w.rng; way = lambda X, Z: 1. if mastway(X, Z) or abs(Z) < 1.1 and X < 41 else .4 if abs(Z) < 1.8 else 0.
    garden(w, 34, 42, GUN, EMBER, way, .9, seed=15., bare=True, low=lambda X, Z: abs(Z) < 2.6); b = lambda X: UPPER + float(sheer(X)) - 1.2
    nests = [(36.2, -3.9, 0, 'gal_nest'), (36.2, 3.7, .5, 'fish'), (36.4, -2.4, 1.1, 'fern'), (36.4, 2.5, 1.2, 'gal_nest'), (40., -2.7, .2, 'gal_nest'), (40., 2.5, .3, 'white'), (40.2, 1.3, 1.1, 'gal_nest')]
    for q, (X, Z, dy, k) in enumerate(nests):
        Y = GUN + float(sheer(X)) + .35 + dy; u = up(X, Y, Z); props_b.put(h, *u, ['hammock_white', 'hammock_red', 'hammock_white'][q % 3], 0, 1.05)
        for s_ in (-1, 1): p = up(X + s_ * 1.55, Y + 1.45, Z); A.slat(h, p, (p[0] - s_ * .25, up(0, b(X) + .25, 0)[1], p[2]), 'light_gray_wool', .05, .05)
        c = (u[0], u[1] + .42, u[2])
        if k == 'gal_nest': G.put(h, *c, 'gal_nest', 40 * q, .78)
        elif k == 'fish': G.put(h, *c, 'gal_nest', 200, .8); x, y, z = free(X, Y + .86, Z); w.goldfish(x, y, z, 40)
        elif k == 'fern': h.block_display(*c, 'moss_block', (.8, .16, .5)); h.block_display(c[0], c[1] + .16, c[2], 'fern', .8); h.block_display(c[0] + .3, c[1] + .16, c[2] - .05, 'orange_tulip', .7)
        else: h.block_display(*c, 'moss_block', (.8, .16, .5)); G.put(h, c[0], c[1] + .12, c[2], 'gal_orchid_white', 0, .9)
    # table swung on ropes, a game that is still going on
    for X, Z, n, k in ((34.8, 1.9, 'gal_boots', .75), (41.6, -1.2, 'gal_boots', .7), (39, 1.9, 'gal_boots', .75)): x, y, z, hf = floor(w, X, Z, GUN); G.put(w, x + .5, y - .5 * hf, z + .5, n, float(r.uniform(0, 360)), k)
    for X, Z, it in ((34.8, -2.6, ('bread', 'poppy')), (41.4, 1.6, ('compass', 'oxeye_daisy'))):
        x, y, z, hf = floor(w, X, Z, GUN); w.set(x, y - 1, z, 'spruce_planks'); w.chest(x, y, z, 'north' if Z > 0 else 'south', ['{Slot:%db,id:"minecraft:%s",count:1}' % (3 + 4 * q, k) for q, k in enumerate(it)])
    x, y, z, hf = floor(w, 34.8, -2.6, GUN); props_b.put(w, x + .5, y + .9, z + .5, 'playing_cards', 20); props_b.put(h, *up(41.9, GUN + float(sheer(42)) + 1.25, -.3), 'sheets_line', 90, .72)
    onwall(w, 112, -3.4, GUN, 1, 'west', ('bread', 'bowl', 'candle'), 'spruce'); onwall(w, 112, 3.3, GUN, 2, 'west', ('potato', 'glass_bottle', 'feather'), 'spruce')
    ceiling(w, 34, 42, GUN, 4, {'moss': 3, 'hanging_roots': 2, 'berries': 1.4, 'spore_blossom': 1}, .14, lambda X, Z: abs(Z) > 1.6); firefly_lamp(w, 35.6, UPPER - 1.6 + float(sheer(36)), .1, .45); x, y, z = cell(41, GUN + 4, -.4); w.set(x, y, z, S('light', level=9)) if w.is_air(x, y, z) else None
    for X, Y, Z, v, yw in ((36.2, GUN + 3.2, -3.9, 2, 120), (40.2, GUN + 3.4, 1.3, 4, -60), (39.7, GUN + 2.7, -2.7, 0, 60)): w.animal(*free(X, Y, Z), 'parrot', yw, '{Variant:%d,Sitting:1b,Silent:1b}' % v)
    x, y, z, hf = floor(w, 41.8, .2, GUN); w.sign(x, y, z, ['水手舱', '床位七张', '租给鸟了'], rot=4, wood='pale_oak')


def greatcabin(w):
    """The captain's cabin.  He is still at his table, in his good coat; what grew out of the collar is a bouquet."""
    h = Heel(w); r = w.rng; doorway(w, 136, (-304,), UPPER, 'east', 'dark_oak', open=False); fy = 65 + UPPER + 1.; U = lambda X, Z, dy=0.: (XS + .5 - X, fy + dy, ZS + .5 - Z); V = lambda X, Z, dy=0.: (XS - X, fy + dy, ZS - Z)
    way = lambda X, Z: 1. if abs(Z) < 1.6 and X > 6.3 or (6.2 < X < 9.4 and -4.4 < Z < -1.6) or (4.6 < X < 8.2 and Z > 2.5) or (X > 8.9 and Z > 1.4) or (abs(Z) > 1.9 and abs(Z) < 2.8 and 1.4 < X < 7) or X < 2.4 and abs(Z) < 3 else 1. if X < 7 and abs(Z) < 2 else .2 if abs(Z) < 2.7 else 0.
    garden(w, 1, 10.4, UPPER, WHITES, way, 1., seed=21., bare=True, heap=.3, low=lambda X, Z: abs(Z) < 2.5)
    # table, chart, instruments
    F.table(h, *V(4.7, 0), 'east', 3, 2, 'dark_oak', 'plain'); t = 1.05
    for X, Z, n, yw, k, m in ((4.9, .15, 'gal_chart', 97, .66, G), (4.2, -1.25, 'candlestick', 0, None, props_b), (5.5, 1.15, 'gal_glass', 20, .5, G), (4.1, 1.25, 'astrolabe', 60, .42, props_a), (5.6, -1.2, 'compass_box', -110, .32, props_a), (5.7, -.45, 'parchments', 60, .3, props_a)): m.put(h, *U(X, Z, t), n, yw, k)
    G.put(h, *U(2.85, 0, .08), 'gal_captain', 90, .98)
    F.chair(h, *V(6.9, 2.35), 'north', 'velvet', 'dark_oak', 'red', yaw=25)
    # bed, books, sideboard; everything loose has slid to starboard
    F.bed_canopy(h, *V(8.1, -2.9), 'north', 'dark_oak', 'white', 'green', 'white', 42); h.block_display(*U(7.6, -2.3, .62), 'moss_carpet', (1.5, 1, 1.5)); h.block_display(*U(7.9, -2.2, .66), 'fern', .9, 20); h.block_display(*U(7.1, -2.9, .66), 'white_tulip', .8); h.block_display(*U(7.3, -1.9, .66), 'lily_of_the_valley', .8, 40)
    F.bookcase(h, *V(9.9, 2.9), 'east', 2, 3, 'dark_oak', .5); F.sideboard(h, *V(6.4, 3.35), 'south', 'dark_oak', 3)
    for X, Z, n, yw, k, m in ((8.6, 3., 'book_stack', 40, .5, props_a), (4.4, 3.4, 'suitcase_gypsy', 200, .5, props_a), (8., 2.5, 'gal_orchid_white', 0, .9, G)): m.put(h, *U(X, Z), n, yw, k) if n != 'suitcase_gypsy' else None
    F.globe(h, *U(3.4, 3.3), .75); h.block_display(*U(3.4, 3.3, .5), 'moss_carpet', (.42, .8, .42)); F.trunk(w, *floor(w, 6.2, -3.7, UPPER)[:3], 'north', items=['{Slot:4b,id:"minecraft:flower_pot",count:1}', '{Slot:12b,id:"minecraft:wheat_seeds",count:33}', '{Slot:13b,id:"minecraft:torchflower_seeds",count:2}'])
    w.painting(137, 80, -307, 'east', 'macondo:flat_earth_orange'); pass
    for a in (-1, 1): x, y, z = V(1.25, a * 2.9); F.curtains(h, x, y, z, 'west', 2, 3, 'pink', .55, False, 'dark_oak')
    ceiling(w, 1, 10.4, UPPER, 3, {'moss': 3, 'spore_blossom': 3, 'hanging_roots': 1}, .4, lambda X, Z: abs(Z) < 1.7 and X > 2)
    firefly_lamp(w, 7., UPPER + 3.15, -1.3, .6, 14); x, y, z = cell(3, UPPER + 3, 0); w.set(x, y, z, S('light', level=10))
    x, y, z, hf = floor(w, 9.4, -1.2, UPPER); w.set(x, y - 1, z, 'pale_oak_planks'); w.lectern(x, y, z, 'south', '航海日志', '船长', ['九月三日\n顺风。\n船向西。\n海向东。', '九月十九日\n起雾。\n雾散以后没有海了。\n罗盘照旧指北。', '九月二十日\n抛锚。\n锚落在一棵棕榈树上。\n大副说这不合规矩。', '十一月\n大炮发芽。\n炮长请假去浇水。', '某月\n淡水充足。\n敌情：无。\n蜜蜂：多。', '某年\n船员陆续上岸，\n因为岸一直在这儿。\n我留下看船。', '最后一页\n领口有点痒。'])
    onwall(w, 137, -3.4, UPPER, 2, 'east', ('spyglass', 'honey_bottle', 'candle'))
    morphos(w, [free(3.2, UPPER + 2.7, .9), free(6, UPPER + 3., -1.4)])


def steerage(w):
    """Steerage: the whipstaff, the binnacle, and a wall where blue butterflies sleep."""
    h = Heel(w); r = w.rng; y = doorway(w, 131, (-304, -305), UPPER, 'east', 'pale_oak', open=True); fy = 65 + UPPER + float(sheer(13.5)); U = lambda X, Z, dy=0.: (XS + .5 - X, fy + dy, ZS + .5 - Z)
    garden(w, 11.8, 15.6, UPPER, {**SHADE, 'blue_orchid': 4, 'cornflower': 3}, lambda X, Z: 1. if abs(Z - .4) < 1.5 else .3 if abs(Z) < 2.2 else 0., 1., seed=25., bare=True, heap=.35, low=lambda X, Z: Z > 1.2)
    A.slat(h, U(14.7, 2.2, .1), U(14.5, 1.8, 2.3), 'stripped_pale_oak_wood', .13, .13); h.block_display(*U(14.7, 2.2), 'dark_oak_planks', (.6, .22, .6)); h.block_display(*U(14.5, 1.8, 2.24), 'pale_oak_wood', (.18, .2, .18))
    F.side_table(h, XS - 12.2, fy, ZS + 2.1, 'west', 'dark_oak'); props_a.put(h, *U(12.2, -2.1, .95), 'compass_box', 90, .42); G.put(h, *U(12.1, -2.75, .95), 'gal_glass', 0, .4)
    for q, (Z, c) in enumerate(((-1.7, 'blue_wool'), (-2.5, 'brown_wool'))): u = U(11.62, Z, 1.05); h.block_display(u[0], u[1], u[2], c, (.12, 1., .5)); h.block_display(u[0] - .1, u[1] + .5, u[2], 'moss_carpet', (.2, .6, .4)); h.block_display(u[0], u[1] + 1.02, u[2], 'dark_oak_planks', (.1, .08, .7))
    onwall(w, 135, -3.1, UPPER, 1, 'west', ('clock', 'spyglass', 'candle'), 'pale_oak')
    ceiling(w, 11.8, 15.6, UPPER, 3, {'moss': 2, 'hanging_roots': 2, 'spore_blossom': 1}, .45, lambda X, Z: abs(Z - .4) < 1.5)
    firefly_lamp(w, 14.6, UPPER + 3. + .1, -2., .45, 13); shaft(w, 13.8, QUARTER + .3, 1.6, 3.8, 1.7, 14); x, yy, z, hf = floor(w, 15.2, -2.6, UPPER); w.sign(x, yy, z, ['舵杆', '左满舵', '没人喊回正'], rot=2, wood='dark_oak')
    morphos(w, [free(13.6, UPPER + 1.9, 1.6), free(14.8, UPPER + 2.4, .6)], k=.4)


def pilot(w):
    """The pilot's cabin on the quarterdeck: stars on paper, violets in the bunk, a calendar scratched into the wall."""
    h = Heel(w); r = w.rng; doorway(w, 139, (-306,), QUARTER, 'east', 'pale_oak'); fy = 65 + QUARTER + 1.; U = lambda X, Z, dy=0.: (XS + .5 - X, fy + dy, ZS + .5 - Z); V = lambda X, Z, dy=0.: (XS - X, fy + dy, ZS - Z)
    garden(w, 1, 7.6, QUARTER, VIOLETS, lambda X, Z: 1. if abs(Z - .4) < 1.3 and X > 2.2 else .3 if abs(Z) < 1.6 else 0., 1., seed=31., bare=True, heap=.3, low=lambda X, Z: abs(Z) < 2.)
    F.desk(h, *V(1.35, 0), 'west', 'dark_oak', (), 3); F.chair(h, *V(2.5, .2), 'east', 'ladder', 'dark_oak', yaw=12)
    for X, Z, n, yw, k, m in ((1.3, .9, 'sextant', 60, .4, props_a), (1.4, -.2, 'parchments', 95, .45, props_a), (1.3, -1.1, 'book_stack', 100, .36, props_a), (1.5, .35, 'gal_glass', 0, .36, G)): m.put(h, *U(X, Z, 1.02), n, yw, k)
    for q, X in enumerate((4.3, 5.3)): h.block_display(*U(X, -2.5), 'spruce_planks', (1, .4, 1.1)); h.block_display(*U(X, -2.5, .4), 'white_wool', (1, .14, 1)); h.block_display(*U(X, -2.5, .54), 'moss_carpet', (1, 1, 1)); h.block_display(*U(X - .2, -2.3, .58), ['allium', 'cornflower'][q], .85, 30 * q); h.block_display(*U(X + .3, -2.8, .58), ['cornflower', 'allium'][q], .8, 50)
    h.block_display(*U(6., -2.5), 'dark_oak_planks', (.12, .95, 1.1)); h.block_display(*U(3.75, -2.5), 'dark_oak_planks', (.12, .7, 1.1)); h.block_display(*U(5.65, -2.5, .54), 'white_wool', (.4, .16, .7))
    w.prop(140.18, 84.35, -303.9, 'gal_chart', .62, -90, 90)
    props_a.put(h, *U(3., 2.2), 'telescope', -70, .8)
    for q in range(5): A.slat(h, U(7.45, -1.9 + .16 * q, 1.5), U(7.45, -1.9 + .16 * q, 1.85), 'white_concrete', .03, .02) if q < 4 else A.slat(h, U(7.45, -2.0, 1.55), U(7.45, -1.3, 1.8), 'white_concrete', .03, .02)
    for q in range(5): A.slat(h, U(7.45, -1. + .16 * q, 1.5), U(7.45, -1. + .16 * q, 1.85), 'white_concrete', .03, .02) if q < 3 else None
    x, y, z, hf = floor(w, 7., -2.4, QUARTER); w.sign(x, y, z, ['领航员记', '第七天', '第七天', '第七天'], rot=13, wood='dark_oak')
    x, y, z, hf = floor(w, 6.8, 2.6, QUARTER); w.set(x, y - 1, z, 'pale_oak_planks'); w.set(x, y, z, 'decorated_pot')
    ceiling(w, 1, 7.6, QUARTER, 3, {'moss': 2, 'spore_blossom': 2, 'hanging_roots': 1}, .4, lambda X, Z: abs(Z) < 1.5); firefly_lamp(w, 5.4, QUARTER + 3.2, .2, .48, 13)
    for Z, hh, it in ((-1.6, 2, ('clock', 'feather', 'spyglass')), (-2.7, 1, ('book', 'ink_sac', 'compass')), (3., 1, ('glass_bottle', 'nautilus_shell', 'pointed_dripstone'))): onwall(w, 140, Z, QUARTER, hh, 'east', it)
    w.animal(*free(5, QUARTER + 1.95, -1.9), 'parrot', 80, '{Variant:2,Sitting:1b,Silent:1b}'); morphos(w, [free(4, QUARTER + 2.4, 1.)])


def galley(w):
    """Galley in the forecastle: the bees have rented the oven; honey runs where the soup was."""
    h = Heel(w); r = w.rng; doorway(w, 113, (-306,), UPPER, 'west', 'pale_oak', open=True); s = float(sheer(39)); U = lambda X, Z, dy=0.: (XS + .5 - X, 65 + UPPER + float(sheer(X)) + dy, ZS + .5 - Z)
    way = lambda X, Z: 1. if mastway(X, Z) and X < 39.6 or 35 < X < 41 and .8 < Z < 2.8 else .2 if abs(Z) < 2.4 else 0.
    garden(w, 34.8, 42.4, UPPER, SUNS, way, 1., seed=35., bare=True, heap=.35, low=lambda X, Z: abs(Z) < 2.2)
    # brick range across the bow end
    for Z in (-2, -1, 0, 1):
        x, y, z, hf = floor(w, 41.4, Z, UPPER); y0 = y
        w.set(x, y - 1, z, 'bricks'); w.set(x, y, z, ['bee_nest[facing=east,honey_level=5]', 'bricks', 'honeycomb_block', 'mud_bricks'][Z + 2]); w.set(x - 1, y, z, 'bricks'); w.set(x - 1, y + 1, z, ['honeycomb_block', 'bricks', 'bee_nest[facing=east,honey_level=5]', 'bricks'][Z + 2]); w.set(x, y + 1, z, ['brick_slab', 'cauldron', 'honey_block', 'brick_slab'][Z + 2])
        if w.is_air(x - 1, y + 2, z): w.set(x - 1, y + 2, z, ['brick_stairs[facing=west]', 'honeycomb_block', 'bricks', 'brick_stairs[facing=west]'][Z + 2])
    for Z, k in ((-2, .34), (-.4, .4), (.6, .3), (1.4, .36)): x, y, z = U(40.8, Z, 2.45); F.pan(h, x, y, z, k)
    F.table(h, XS - 36, 65 + UPPER + float(sheer(36)), ZS + 2.4, 'north', 3, 1, 'spruce', 'trestle')
    for X, Z, n, yw, k, m in ((35.2, -2.3, 'bread_basket', 20, .42, props_a), (36.2, -2.5, 'soup_tureen', 0, .4, props_a), (37., -2.35, 'coffee_pot', 80, .3, props_a)): m.put(h, *U(X, Z, 1.05), n, yw, k)
    h.block_display(*U(36.2, -2.5, 1.36), 'torchflower', .5); h.block_display(*U(35.2, -2.3, 1.2), 'orange_tulip', .55, 30)
    for X, Z, k in ((35.2, 3.2, 'barrel[facing=up]'), (39.8, 2.6, 'barrel[facing=south]'), (39.6, -3., 'composter[level=8]')): x, y, z, hf = floor(w, X, Z, UPPER); w.set(x, y - 1, z, 'pale_oak_planks'); w.set(x, y, z, k)
    F.water_jars(h, XS - 35.3, 65 + UPPER + float(sheer(35)), ZS - 3.7, 'west', 'spruce')
    for X, Z in ((36.4, -3.6), (37.2, -3.7), (39.6, 3.2)):
        for q in range(5): h.block_display(*U(X + .06 * (q % 2), Z + .05 * (q % 3), 2.35 - .2 * q), ['white_wool', 'pink_terracotta', 'orange_terracotta'][int(X * 5) % 3], .17, 30 * q)
    ceiling(w, 34.8, 42.4, UPPER, 3, {'hanging_roots': 3, 'moss': 1.4, 'berries': 1.6}, .36, lambda X, Z: mastway(X, Z)); firefly_lamp(w, 35.6, FORE - 2.1 + s, 2.6, .42, 13); shaft(w, 37.4, FORE + s, -1.8, 3.8, 1.7, 12)
    for Z, hh, it in ((-1.4, 2, ('honey_bottle', 'honeycomb', 'honey_bottle')), (-2.6, 2, ('bowl', 'baked_potato', 'honey_bottle')), (-3.6, 1, ('dried_kelp', 'bread', 'glass_bottle')), (3.8, 1, ('honey_bottle', 'honey_bottle', 'honey_bottle'))): onwall(w, 112, Z, UPPER, hh, 'west', it, 'spruce')
    x, y, z, hf = floor(w, 40., 1.6, UPPER); w.sign(x, y, z, ['厨房', '今日例汤：', '蜂蜜'], rot=4, wood='spruce')
    for X, Z, dy, yw in ((40, -.6, 1.7, 100), (38.6, 1.8, 1.4, 30), (40.2, .9, 2.3, 200), (36.6, -1.6, 1.8, -60)): w.animal(*free(X, UPPER + s + dy, Z), 'bee', yw, '{HasNectar:1b,Silent:1b,NoGravity:1b}')


def topsides(w):
    """The open decks: garden in the waist under the tree, capstan, bell, hen coops, poop with its lanterns, ladder to the main top."""
    h = Heel(w); r = w.rng
    rootstair(w, 126, 76, (-307, -308), 1, 5); rootstair(w, 135, 82, (-301, -302), 1, 4); rootstair(w, 118, 77, (-300, -301), -1, 5)
    way = lambda X, Z: 1. if mastway(X, Z) or abs(Z - .3) < 1.5 and X < 27 or (26 < X < 34 and 2.2 < Z < 4) or (17 < X < 21.8 and Z > 2.2 and Z < 5.2) or aft_hatch(X, Z) or (26.6 < X < 33.4 and -6 < Z < -2.9) else .25
    garden(w, 16.8, 33.4, UPPER, {**WHITES, **{'blue_orchid': 2, 'fern': 5, 'large_fern': 2.4, 'pink_petals': 6, 'oxeye_daisy': 2}}, way, 1.15, seed=41., bare=True, heap=.5, low=lambda X, Z: abs(Z) < 3.6)
    garden(w, 8.8, 16., QUARTER, {**VIOLETS, 'fern': 5, 'large_fern': 2, 'pink_petals': 3}, lambda X, Z: 1. if mastway(X, Z) or abs(Z - 1) < 1.2 or (Z > 1 and X > 14) or (8.8 < X < 15.4 and -4.3 < Z < -.4) else .3, .8, seed=43., bare=True, heap=.9, low=lambda X, Z: True)
    garden(w, 1, 8, POOP, {**WHITES, 'fern': 6}, lambda X, Z: 1. if abs(Z) < 1.4 or X > 6.6 else .3, .8, seed=45., bare=True, heap=.9, low=lambda X, Z: abs(Z) < 2)
    garden(w, 34, 42.6, FORE, {**EMBER, 'fern': 6}, lambda X, Z: 1. if mastway(X, Z) or abs(Z) < 1.2 else .3, .8, seed=47., bare=True, heap=.9, low=lambda X, Z: abs(Z) < 2.4)
    for base, x0, x1, n in ((UPPER, 17, 33, 54), (QUARTER, 9, 16, 14), (FORE, 34, 42, 16)):                                            # fallen blossom, moss and leaves on the boards
        free_ = [c for c in cells(w, x0, x1, base) if w.is_air(c[0], c[1], c[2]) and FULL[w.get(c[0], c[1] - 1, c[2])] or c[5]]
        for i in r.permutation(len(free_))[:n]:
            x, y, z, X, Z, hf = free_[i]; u = r.random()
            if u < .62: w.block_display(x + .5, y - .5 * hf + .003, z + .5, S('pink_petals', flower_amount=int(r.integers(2, 5))), 1., float(90 * r.integers(4)))
            elif not hf and w.is_air(x, y, z): w.set(x, y, z, 'moss_carpet' if u < .82 else S('leaf_litter', segment_amount=int(r.integers(1, 5))))
    x, y, z, hf = floor(w, 25.6, .3, UPPER); w.set(x, y, z, 'air'); w.gal_cores += [(x, y, z), (x, y + 1, z)]; w.gal_capstan = (x + .5, y - .5 * hf, z + .5)
    x, y, z, hf = floor(w, 11.6, 3.4, QUARTER); w.set(x, y - 1, z, 'pale_oak_planks')
    for X, Z, n, k, yw in ((18.4, 3.9, 'gal_orchid_pink', 1.2, 0), (31.8, 4.6, 'gal_orchid_white', 1.3, 30), (24.8, -4.2, 'gal_orchid_pink', 1.2, 0), (15, -3.2, 'gal_orchid_white', 1.2, 0), (4.4, 2.2, 'gal_orchid_pink', 1.1, 0), (41, -2, 'gal_orchid_white', 1.1, 0)):
        x, y, z, hf = floor(w, X, Z, UPPER if 17 < X < 33.4 else QUARTER if 9 < X < 17 else POOP if X < 9 else FORE); G.put(w, x + .5, y - .5 * hf, z + .5, n, yw, k)
    w.sign(*spot(w, 20.4, 2.6, UPPER), ['本船停靠', '内陆十二公里', '请自备海'], rot=13, wood='pale_oak')
    # ladder up the after side of the main mast to the main top
    y0 = floor(w, 21., .6, UPPER)[1]; col = {y: int(round(ZS - (y - YS) * S_)) for y in range(y0 - 1, 97)}
    for y in range(y0, 96):
        for zz in {col[y], col[y - 1], col[min(y + 1, 96)]}:
            w.set(125, y, zz, 'spruce_wood'); w.gal_cheek.append((y, zz)); w.set(126, y, zz, S('ladder', facing='east'))
    x, y, z = cell(23, 30.2, 1.6); G.put(w, x + .5, floor_at(w, x, y, z), z + .5, 'gal_nest', 30, 1.0); x, y, z = cell(24.2, 30.2, -1.2); w.animal(x + .5, floor_at(w, x, y, z), z + .5, 'parrot', 200, '{Variant:4,Sitting:1b,Silent:1b}')


def corners_(w):
    """Three small jokes in far corners: the lookout's report, the officers' `garden`, a letter in the boat's cask."""
    h = Heel(w); x, _, z = cell(24.8, 29.2, .5); y = next(q for q in range(97, 90, -1) if not w.is_air(x, q - 1, z) and w.is_air(x, q, z)); w.sign(x, y, z, ['瞭望员报告：', '看见陆地', '四面都是'], rot=6, wood='pale_oak')
    # on Spanish ships the officers' closet at the end of the stern gallery is called the garden
    x, y, z = 149, 77, -309
    for a, b, s_ in ((0, .5, (1., .46, .9)),): h.block_display(*up(-2., 13.0, 4.45), 'pale_oak_planks', (1., .5, .8))
    h.block_display(*up(-2., 13.5, 4.45), 'dark_oak_trapdoor', (.62, .5, .62)); G.put(h, *up(-2., 13.5, 4.45), 'gal_orchid_white', 30, 1.1); w.sign(150, 78, -308, ['军官厕所', '船上叫它', '“花园”', '现在真是了'], rot=5, wood='pale_oak')


def floor_at(w, x, y, z):
    for _ in range(5):
        if not w.is_air(x, y - 1, z): break
        y -= 1
    return y - (.5 if bl.STATE_PROPS[w.get(x, y - 1, z)].get('type') == 'bottom' else 0)


# ------------------------------------------------------------------ the land
LAND = (44, -440, 188, -139)                                                            # x0, z0, x1, z1 of everything this zone may touch
WAY = [(121, -139), (121, -148), (116, -160), (119, -172), (127, -184), (123, -197), (127, -209), (135, -219), (132, -231), (134.5, -243), (140, -252), (136, -261), (131, -270), (130, -283), (124, -291), (119, -297)]
ROUND = [(131, -276), (142, -288), (153, -294), (156, -306), (147, -315), (132, -318), (119, -320), (113, -325)]
GORGE = [(113, -325), (112.5, -338), (116, -352), (112, -366), (104, -378), (107, -392), (113, -402), (108, -414), (104, -424)]
BROOK = [(178, -304), (169, -298), (160, -288), (148, -282.5), (134, -284), (120, -282.5), (106, -285), (94, -290), (86, -299), (87, -310), (95, -320), (105, -327), (108, -333)]


def curve(pts, step=.5):
    from scipy.interpolate import PchipInterpolator
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; from scipy.interpolate import CubicSpline
    q = np.arange(0, t[-1], step); return np.stack([CubicSpline(t, p[:, 0])(q), CubicSpline(t, p[:, 1])(q)], 1)


def near(path):
    """Distance of every column of LAND to a path, and the running number of its nearest point."""
    from scipy.spatial import cKDTree
    x0, z0, x1, z1 = LAND; zz, xx = np.mgrid[z0:z1 + 1, x0:x1 + 1]; d, i = cKDTree(path).query(np.stack([xx.ravel(), zz.ravel()], 1)); return d.reshape(xx.shape), i.reshape(xx.shape)


class Land:
    """Heights and surface of the zone's own piece of terrain, changed on paper first, then dug."""
    def __init__(self, w):
        x0, z0, x1, z1 = LAND; self.w = w; self.zz, self.xx = np.mgrid[z0:z1 + 1, x0:x1 + 1]; self.H = w.height[z0 - WZ0:z1 - WZ0 + 1, x0 - WX0:x1 - WX0 + 1].astype(int); self.N = self.H.astype(float).copy(); self.H0 = self.H.copy()
        self.top = np.full(self.H.shape, -1); self.slab = np.zeros(self.H.shape, int); self.water = np.full(self.H.shape, -1); self.touch = np.zeros(self.H.shape, bool)
        self.n1, self.n2, self.n3 = (noise(self.xx / k, self.zz / k, k) for k in (9., 3.7, 1.7))

    def at(self, x, z): return int(z) - LAND[1], int(x) - LAND[0]

    def dig(self):
        w = self.w; x0, z0 = LAND[:2]; N = np.rint(self.N).astype(int); a = w.a
        for j, i in np.argwhere((N != self.H) | (self.top >= 0) | (self.water >= 0)):
            x, z, h, n = i + x0 - WX0, j + z0 - WZ0, self.H[j, i], N[j, i]; c = a[:, z, x]
            if n > h: c[h:n] = S('dirt')
            else: c[n + 1:max(h, n) + 14] = AIR                                  # boulders of the bare terrain go with their ground
            c[n] = self.top[j, i] if self.top[j, i] >= 0 else S('grass_block'); c[n + 1:n + 3] = AIR
            if self.water[j, i] >= 0: c[n + 1:self.water[j, i] + 1] = S('water')
            elif n < 62 and j < -405 - z0: c[n + 1:63] = S('water')
        w.height[z0 - WZ0:z0 - WZ0 + N.shape[0], x0 - WX0:x0 - WX0 + N.shape[1]] = N; self.H = N; self.N = N.astype(float)

    def paint(self, m, mix, field=None):
        """Surface of the masked columns; mix from the dark end of the field to the light end."""
        ids = np.array([S(k) for k in mix]); c = np.cumsum(list(mix.values()), dtype=float); c /= c[-1]; f = self.n2 * .7 + self.n3 * .5 if field is None else field
        self.top[m] = ids[np.minimum(np.searchsorted(c, np.clip(f * .5 + .5, 0, .999)[m]), len(ids) - 1)]


def land(w):
    L = Land(w); x, z = L.xx, L.zz; way, rnd, gor, bro = curve(WAY), curve(ROUND), curve(GORGE), curve(BROOK); (dw, iw), (dr, ir), (dg, ig), (db, ib) = near(way), near(rnd), near(gor), near(bro); L.d = dict(way=dw, round=dr, gorge=dg, brook=db); L.i = dict(way=iw, gorge=ig, brook=ib); L.way, L.gorge, L.brook = way, gor, bro
    from scipy.ndimage import gaussian_filter1d
    base = lambda P: np.array([L.H[L.at(round(a), round(b))] for a, b in P], float)
    # the way in: a worn, slightly sunken path that follows the hill in half steps
    pw = gaussian_filter1d(base(way), 9); pw[: 10] = 66; k = np.clip((dw - 1.7) / 3.5, 0, 1); sink = np.interp(iw, [60, 90, 170, 190], [0, 1.2, 1.2, 0]); L.N = np.where(dw < 5.2, (pw[iw] - sink * np.clip(1 - dw / 3, 0, 1)) * (1 - k) + L.N * k, L.N)
    L.pw = pw; dark = np.interp(way[:, 1], [-242, -234, -186, -178], [0, 1, 1, 0]); L.dark = dark[iw]                       # share of darkness along the way
    ban = pw[iw] - 1 + 6.4 * np.clip((dw - 2.6 - .7 * L.n2) / 3.6, 0, 1) ** .8; far = np.clip((dw - 9) / 6, 0, 1); q = (dw < 15) & (L.dark > .02) & (dw > 2)
    L.N = np.where(q, np.maximum(L.N, (ban * (1 - far) + L.N * far) * L.dark + L.N * (1 - L.dark)), L.N)
    clear = np.hypot((x - 121) / 44, (z + 299) / 29) + .10 * L.n1 < 1.; L.clear = clear
    L.N = np.where(clear, np.clip(L.N, 65.6, 67.4), L.N); foot = (np.abs(z + 303) < 9) & (x > 96) & (x < 150); L.N[foot] = 66
    L.N = np.where(dr < 1.8, 66, L.N); pad = np.hypot((x - 149) / 8.5, (z + 270) / 6.2) + .12 * L.n2 < 1; L.N[pad] = 66; L.pad = pad
    # beach: long low terraces down to the grey water
    wob = 4 * noise(x / 24., 0. * x, 61.) + 1.5 * noise(x / 9., z / 14., 62.); bh = 61.4 + np.clip((z + 431.5 + wob) / 5.4, -2.2, 3.6); bw = np.clip((x - 50) / 9., 0, 1) * np.clip((174 - x) / 9., 0, 1); L.beach = (z < -408) & (bw > 0) & (L.H > 57)
    q = L.beach & (z < -410 - 1.5 * L.n2); L.N[q] = np.where(L.H[q] > 66, np.minimum(L.H[q], bh[q] + np.maximum(0, -410 - 6 - z[q]) * 0 + np.maximum(0, L.H[q] - 66) * np.clip((z[q] + 418) / 8., 0, 1)), bh[q] * bw[q] + L.H[q] * (1 - bw[q])); L.beachN = np.rint(L.N)
    # gorge
    fl = np.select([gor[:, 1] > -346, gor[:, 1] > -373, gor[:, 1] > -403], [66., 65., 64.], 63.); wf = 3.7 + .7 * L.n2 + .5 * L.n1; wall = fl[ig] + np.maximum(0, dg - wf) * 3.1 + 1.5 * np.floor(np.maximum(0, dg - wf) / 2.2) * (L.n2 > .1) + 1.2 * L.n3 * (dg > wf)
    L.N[(dg < 2.6) & (z < -321) & (z > -331)] = 66; m = (ig > 8) & (dg < 14) & (z < -329) & (L.H >= 62); L.N = np.where(m, np.minimum(L.N, wall), L.N); L.fl = fl; L.inside = m & (dg <= wf); L.wall = m & (dg > wf) & (wall < L.H + .5)
    # brook: clearing at y 65, then along the west side of the gorge, one step lower at a time
    hw = np.where(ib > 60, 2.1 + .8 * noise(ib / 14., 0., 3.) + .4 * L.n3, 1.3); inb = (db < hw); up_ = np.interp(ib, [0, 14, 26, 40], [69, 68, 67, 65.2]); lev = np.floor(up_).astype(int); lev[ib >= 38] = 65
    bank = (db >= hw) & (db < hw + 2.2); L.N[bank] = np.clip(L.N[bank], lev[bank], lev[bank] + 2)
    L.N[inb] = lev[inb] - 1 - (db[inb] < hw[inb] - 1.3); L.water[inb] = lev[inb]; L.brookmask = inb
    side = np.gradient(gor, axis=0); nrm = np.stack([side[:, 1], -side[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None]; low = gor + nrm * 2.5; dl, il = near(low); g = L.inside & (dl < 1.35 + .35 * L.n3) & ~inb & (z < -331) & (L.H >= 62); wl = fl[il] - 1
    L.N[g] = wl[g] - 1; L.water[g] = wl[g].astype(int); L.gorgewater = g; L.low = low
    mouth = (dg < 2.2) & (z < -322) & (z > -345) & ~g; L.N[mouth] = 66; L.water[mouth] = -1; L.brookmask = L.brookmask & ~mouth; inb = inb & ~mouth
    near_ = L.inside & ~g; L.N[near_] = np.maximum(L.N[near_], fl[ig][near_])
    # beach end of the gorge: the brook fans out into the sea
    # surfaces
    L.paint(clear, {'podzol': 2, 'moss_block': 3, 'grass_block': 6, 'pale_moss_block': 1.6}, L.n1 * .8 + L.n3 * .3)
    halo = np.maximum(np.abs(z + 303) - 5, 0) + np.maximum(np.abs(x - 122) - 25, 0); L.paint(clear & (halo + 2.4 * L.n2 < 5.5), {'mossy_cobblestone': 2, 'moss_block': 2, 'pale_moss_block': 4, 'gravel': 1.4, 'calcite': 1})
    path = ((dw < 1.5 + .35 * L.n3) & (z < -134)) | ((dr < 1.35 + .4 * L.n3) & ~inb); L.paint(path, {'rooted_dirt': 3, 'coarse_dirt': 3, 'packed_mud': 3, 'podzol': 1}); L.path = path
    L.paint(pad, {'podzol': 2, 'coarse_dirt': 3, 'packed_mud': 4, 'rooted_dirt': 1}); L.paint(inb | g, {'mossy_cobblestone': 1, 'gravel': 4, 'clay': 1, 'sand': 1.5, 'andesite': 1}); L.paint(bank & (L.n3 > -.1), {'moss_block': 2, 'gravel': 2, 'mossy_cobblestone': 1, 'mud': 1.5})
    sandy = near_ & (z < -409) | inb & (z < -409) | g & (z < -409) | (dg < 9) & (z < -410) & (L.H >= 62) | L.beach & (z < -409); L.sandy = sandy
    L.paint(near_ & (z < -331), {'mossy_cobblestone': 2, 'gravel': 3, 'coarse_dirt': 2, 'moss_block': 1.6, 'andesite': 1}); L.paint(L.wall & (L.N < L.H - 2), {'moss_block': 3, 'stone': 1, 'mossy_cobblestone': 2, 'grass_block': 2, 'podzol': 1})
    L.paint(sandy, {'gravel': 2.2, 'light_gray_concrete_powder': 4.6, 'sand': 1.2, 'dead_bubble_coral_block': .5}, noise(x / 13., z / 2.4, 71.) * .9 + L.n3 * .35)
    # the way: half steps where the hill climbs
    L.dig()
    steps(w, L); gorge_skin(w, L); cascades(w, L)
    return L


def steps(w, L):
    """Slabs on the path where the wanted height lies between two blocks, so that nobody has to jump."""
    for P, iw, dw in ((L.pw, L.i['way'], L.d['way']),):
        for j, i in np.argwhere((dw < 1.7) & (L.zz < -140) & (L.zz > -272)):
            x, z = i + LAND[0], j + LAND[1]; h = int(L.H[j, i]); hi = max(int(L.H[j + b, i + a]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if L.path[j + b, i + a])
            if hi == h + 1 and (w.is_air(x, h + 1, z) or w.name(x, h + 1, z).endswith(('_carpet', 'litter', 'light'))): w.set(x, h + 1, z, ['mud_brick_slab', 'spruce_slab', 'mossy_cobblestone_slab', 'mud_brick_slab'][int(w.rng.integers(4))]); L.slab[j, i] = 1


def gorge_skin(w, L):
    """Rock and earth in bands on every open face of the gorge, roots and creepers under its rim."""
    r = w.rng; ids = {k: S(k) for k in ('stone', 'andesite', 'tuff', 'mossy_cobblestone', 'cobblestone', 'moss_block', 'packed_mud', 'rooted_dirt', 'dirt', 'coarse_dirt', 'diorite', 'mud')}
    m = (L.d['gorge'] < 15) & (L.zz < -326); x0, z0 = LAND[:2]
    for j, i in np.argwhere(m[1:-1, 1:-1]):
        j, i = j + 1, i + 1; x, z, h = i + x0, j + z0, int(L.H[j, i]); lo = min(int(L.H[j + b, i + a]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        rim = max(int(L.H[max(0, j - 7):j + 8, max(0, i - 7):i + 8].max()), h)
        for y in range(lo + 1 if lo < h else h + 1, h + 1):
            d = rim - y; v = noise(x / 6. + z / 9., y / 1.3, 5.) + .3 * noise(x / 1.7, y / 1.5, z / 1.7)
            if y == h and d > 1 and r.random() < .5: continue
            n = 'rooted_dirt' if d < 2 else 'packed_mud' if d < 5 and v > -.1 else 'coarse_dirt' if d < 6 and v < -.4 else 'moss_block' if v > .72 else 'tuff' if v > .35 else 'andesite' if v > -.05 else 'stone' if v > -.4 else 'mossy_cobblestone' if v > -.95 else 'diorite'
            if L.sandy[j, i] or z < -409: n = ['gravel', 'tuff', 'andesite', 'gravel'][int(np.clip(2 + 2 * v, 0, 3))] if y < h or not L.sandy[j, i] else bl.STATE_NAME[w.get(x, y, z)]
            w.a[y - w.Y0, z - w.Z0, x - w.X0] = S(n)
    for j, i in np.argwhere(m[1:-1, 1:-1]):
        j, i = j + 1, i + 1; x, z, h = i + x0, j + z0, int(L.H[j, i])
        for a, b, f in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
            n = int(L.H[j + b, i + a])
            if n < h - 2 and r.random() < .17:
                y = h - int(r.integers(0, 3)); k = int(r.integers(2, 8))
                for q in range(k):
                    if y - q <= n + 1 or not w.is_air(x + a, y - q, z + b) or w.is_air(x, y - q, z): break
                    w.set(x + a, y - q, z + b, S('vine', **{f: True}))


def cascades(w, L):
    """Little falls: where the water steps down, the lower stretch gets a falling cell in front of the higher one. Two threads of rain water from the rim."""
    x0, z0 = LAND[:2]; W = L.water
    for j, i in np.argwhere(W[1:-1, 1:-1] >= 0):
        j, i = j + 1, i + 1
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in range(W[j, i] + 1, W[j + b, i + a] + 1):
                if w.is_air(i + x0, y, j + z0): w.set(i + x0, y, j + z0, 'water[level=8]')
    r = w.rng; L.falls = []
    for q in (44, 92, 128):
        gx, gz = L.gorge[q]; t = L.low[q] - L.gorge[q]; t /= np.linalg.norm(t); x, z = L.low[q]; xx, zz = int(round(x)), int(round(z)); fy = int(L.fl[q])
        for s in np.arange(0, 9, .5):                                                   # find the wall behind the water
            X, Z = int(round(x + t[0] * s)), int(round(z + t[1] * s))
            if L.H[L.at(X, Z)] > fy + 7: break
        X0, Z0 = int(round(x + t[0] * (s - .5))), int(round(z + t[1] * (s - .5))); top = int(L.H[L.at(X, Z)]); h0 = int(L.H[L.at(X0, Z0)]); base = max(h0, int(L.water[L.at(X0, Z0)]))
        for y in range(base + 1, top + 1): w.set(X0, y, Z0, 'water[level=8]') if w.is_air(X0, y, Z0) or bl.STATE_NAME[w.get(X0, y, Z0)] == 'vine' else None
        w.set(X, top, Z, 'water'); w.set(X, top - 1, Z, 'mossy_cobblestone'); L.falls.append((X0 + .5, base + 1, Z0 + .5))
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (X + a, Z + b) != (X0, Z0) and w.is_air(X + a, top, Z + b): w.set(X + a, top, Z + b, 'moss_block')
        if w.is_air(X0, top, Z0): w.set(X0, top, Z0, 'water[level=8]')


def stones(w, L):
    """The bed of the ship: boulders big and small packed under the turn of the bilge; stepping stones in the brook."""
    r = w.rng; fam = [('mossy_cobblestone', 'mossy_cobblestone_stairs', 'mossy_cobblestone_slab'), ('stone', 'stone_stairs', 'stone_slab'), ('andesite', 'andesite_stairs', 'andesite_slab'), ('tuff', 'tuff_stairs', 'tuff_slab'), ('diorite', 'diorite_stairs', 'diorite_slab')]
    F_ = [dict(full=a, stairs=b, slab=c) for a, b, c in fam]; free_ = ['air', 'grass_block', 'dirt', 'moss_block', 'podzol', 'pale_moss_block', 'mossy_cobblestone', 'gravel', 'calcite', 'coarse_dirt', 'packed_mud', 'rooted_dirt']
    def egg(x, z, rx, ry, rz, k, sink=.35): sm.ball(w, x, L.H[L.at(x, z)] + ry * (1 - 2 * sink), z, rx, ry, rz, F_[k], float(r.uniform(-.6, .6)), only=free_)
    for X in np.arange(-1, 47, 2.6):
        for sd in (-1, 1):
            if (sd < 0 and 23.5 < X < 33.5) or (sd > 0 and 33 < X < 40): continue
            hb = float(half(np.float64(np.clip(X, 4, 45)), np.float64(2.2))); k = r.uniform(1.2, 3.) * (1.15 if sd > 0 else .9); o = hb + k * .62 + r.uniform(0, .8)
            egg(XS - X + r.uniform(-.6, .6), ZS - sd * o, k * r.uniform(.9, 1.4), k * r.uniform(.7, 1.05), k, int(r.integers(4)))
            for _ in range(int(r.integers(1, 4))): q = r.uniform(.6, 1.2); egg(XS - X + r.uniform(-2, 2), ZS - sd * (o + k + r.uniform(0, 3)), q * 1.2, q * .8, q, int(r.integers(5)), .4)
    for x, z, k in ((101, -292, 1.8), (156, -300, 2.4), (160, -311, 1.7), (90, -293, 1.5), (83, -305, 2.6), (99, -316, 2.), (139, -279, 1.3), (111, -279, 1.6), (150, -318, 2.2), (165, -292, 2.1), (170, -300, 2.4), (173, -307, 1.9), (126, -322, 1.4)):
        egg(x, z, k * 1.2, k * .8, k, int(r.integers(4)), .3)
    for d in (L.d['way'], L.d['round']):
        for j, i in np.argwhere((d < 1.15) & (L.water >= 0) & (L.zz > -320)):
            x, z, y = i + LAND[0], j + LAND[1], int(L.water[j, i]); k = fam[int((x * 7 + z * 3) % 4)]; w.set(x, y, z, k[0]); w.set(x, y + 1, z, k[2]) if L.H[L.at(x, z)] < y else None
            L.water[j, i] = -1; L.path[j, i] = True


def clearing(w, L):
    """Trees round the clearing and along the way, plants inside it."""
    r = w.rng; x, z, H = L.xx, L.zz, L.H; dw, dr = L.d['way'], L.d['round']; full = np.zeros((1024, 1024), bool); sl = (slice(LAND[1] - WZ0, LAND[3] - WZ0 + 1), slice(LAND[0] - WX0, LAND[2] - WX0 + 1))
    t = np.clip((-240 - z) / 56, 0, 1); view = (z < -238) & (z > -300) & (x > 130 - 36 * t) & (x < 138 + 16 * t)                     # nothing tall between the ledge and the ship
    L.view = view
    cl = (np.hypot((x - 121) / 42, (z + 299) / 26.5) < 1) | (np.hypot((x - 154) / 14, (z + 300) / 13) < 1) | (np.hypot((x - 90) / 13, (z + 297) / 14) < 1); keep = cl | (dw < 2.6) | (dr < 2.4) | (L.brookmask) | L.pad | view | (L.inside | L.wall) & (L.d['gorge'] < 7) | (L.d['gorge'] < 3.6) | ((x > 78) & (x < 98) & (np.abs(z + 304) < 7))
    k = np.ones((1024, 1024), bool); k[sl] = keep; L.keep = k
    for a, b, q in ((167, -323, 1.05), (79, -327, 1.1), (71, -281, .95), (163, -254, .9)): flora.ceiba(w, a, int(H[L.at(a, b)]), b, q)
    big = [(97, -281), (104, -276)]
    ring = (z > -412) & ((z < -178) | (np.abs(x - 121) > 15) & (z < -146)) & (x > 46) & (x < 186) & ~((dw < 11.5) & (L.dark > .2)) & ~((dw < 7) & (z > -182)); m = np.zeros((1024, 1024), bool); m[sl] = ring & ~keep; flora.jungle(w, (46, -412, 186, -146), 1.0, k, m, ceibas=False, clearings=.05)
    for a, b, q in ((97, -281, 1.), (104, -276, 1.2), (88, -290, .8), (162, -281, 1.1), (158, -318, 1.), (143, -322, .9), (102, -322, 1.1), (84, -296, .8), (107, -270, 1.), (166, -305, 1.2)):
        if not keep[L.at(a, b)] or cl[L.at(a, b)]: flora.thatch_palm(w, a, int(H[L.at(a, b)]), b, q)
    for a, b, q in ((92, -283, 1.), (101, -274, 1.1), (157, -279, .8), (164, -297, 1.), (96, -324, 1.), (136, -323, .9), (86, -318, 1.1), (155, -322, 1.), (108, -280, .7)): flora.tree_fern(w, a, int(H[L.at(a, b)]), b, q)
    for a, b in ((125, -279), (137, -287), (113, -287), (98, -286), (152, -286), (157, -304), (160, -315), (90, -309), (92, -302), (122, -323), (146, -322), (104, -318), (141, -275), (109, -271)): (flora.heliconia if r.random() < .45 else flora.elephant_ear)(w, a, int(H[L.at(a, b)]), b, float(r.uniform(.8, 1.2)))
    # small plants in drifts
    wet = np.exp(-L.d['brook'] / 3.); fld = L.n1 * .8 + L.n2 * .5; near_ship = np.abs(z + 303) < 13
    for j, i in np.argwhere(L.clear | view & (dw > 1.8)):
        X, Z = i + LAND[0], j + LAND[1]; y = int(H[j, i]) + 1
        if L.path[j, i] or L.water[j, i] >= 0 or not w.is_air(X, y, Z) or L.pad[j, i] and r.random() < .8: continue
        n = bl.STATE_NAME[w.get(X, y - 1, Z)]; u, f = r.random(), fld[j, i]
        if n not in SOIL:
            if u < .16: w.set(X, y, Z, 'pale_moss_carpet' if u < .1 else 'moss_carpet')
            continue
        if u > .42 + .3 * wet[j, i] + .25 * (f > .4): continue
        if n == 'pale_moss_block': q = ['pale_moss_carpet', 'fern', 'white_tulip', 'lily_of_the_valley', 'azure_bluet', 'short_grass'][int(r.integers(6))]
        elif f > .55: q = ['pink_petals', 'azure_bluet', 'lily_of_the_valley', 'oxeye_daisy', 'fern'][int(r.integers(5))]
        elif f > .0: q = ['fern', 'large_fern', 'short_grass', 'fern', 'tall_grass', 'bush'][int(r.integers(6))]
        else: q = ['short_grass', 'fern', 'moss_carpet', 'large_fern', 'short_grass', 'leaf_litter', 'azalea'][int(r.integers(7))]
        if q in ('large_fern', 'tall_grass'): w.tall(X, y, Z, q) if w.is_air(X, y + 1, Z) else None
        elif q == 'pink_petals': w.set(X, y, Z, S(q, flower_amount=int(r.integers(1, 5)), facing=['north', 'east', 'south', 'west'][int(r.integers(4))]))
        elif q == 'leaf_litter': w.set(X, y, Z, S(q, segment_amount=int(r.integers(1, 5)), facing=['north', 'east', 'south', 'west'][int(r.integers(4))]))
        else: w.set(X, y, Z, q)
    for j, i in np.argwhere((L.inside | L.wall) & (z > -408) & (L.water < 0)):
        X, Z = i + LAND[0], j + LAND[1]; y = int(H[j, i]) + 1; u = r.random(); edge = L.d['gorge'][j, i] > 2.2
        if not w.is_air(X, y, Z) or u > (.42 if edge else .09): continue
        if bl.STATE_NAME[w.get(X, y - 1, Z)] not in SOIL: 
            if u < .2: w.set(X, y - 1, Z, 'moss_block')
            else: w.set(X, y, Z, 'moss_carpet'); continue
        q = ['fern', 'large_fern', 'fern', 'white_tulip', 'moss_carpet', 'lily_of_the_valley', 'big_dripleaf', 'fern', 'pink_petals', 'azalea'][int(r.integers(10))] if edge else ['moss_carpet', 'leaf_litter'][int(r.integers(2))]
        w.tall(X, y, Z, q) if q == 'large_fern' and w.is_air(X, y + 1, Z) else w.set(X, y, Z, 'fern' if q == 'large_fern' else q)
    tidy(w, L)
    for j, i in np.argwhere(L.water >= 0):                                               # lily pads and reeds in the slack corners
        X, Z, y = i + LAND[0], j + LAND[1], int(L.water[j, i])
        if L.d['brook'][j, i] > 1.4 and r.random() < .10 and w.is_air(X, y + 1, Z) and Z > -322: w.set(X, y + 1, Z, 'lily_pad')


def _at(L, k, off):
    """Point `off` blocks to the left (west side when walking north) of point k of the way in, and the ground there."""
    p, q = L.way[k], L.way[min(k + 2, len(L.way) - 1)]; t = (q - p) / np.linalg.norm(q - p); x, z = p[0] + t[1] * off, p[1] - t[0] * off; return x, z, int(L.H[L.at(round(x), round(z))])


def oranges(w, L):
    """First stretch: wild orange trees in the morning."""
    r = w.rng; zs = L.way[:, 1]
    for z0, off, q in ((-141, -5.5, 1.), (-145, 5, 1.15), (-150, -6.2, 1.1), (-154, 4.6, .9), (-158, -4.8, 1.2), (-163, 6.4, 1.1), (-166, -5.6, .95), (-171, 5, 1.2), (-174, -6.8, 1.1), (-148, 11, 1.), (-156, -12, 1.1), (-168, 12, 1.), (-143, -12, .9), (-164, -12.4, 1.)):
        k = int(np.argmin(np.abs(zs - z0))); x, z, y = _at(L, k, off); flora.orange_tree(w, int(round(x)), y, int(round(z)), q)
        for _ in range(2 if abs(off) < 8 else 0):
            a, b = x + r.uniform(-3, 3), min(z + r.uniform(-3, 3), -139.6); y2 = int(L.H[L.at(math.floor(a), math.floor(b))]) + 1
            if w.is_air(math.floor(a), y2, math.floor(b)): G.put(w, a, y2, b, 'gal_oranges', float(r.uniform(0, 360)))
    ok = (L.zz > -180) & (L.zz < -139) & (L.d['way'] < 17) & ~L.path
    for j, i in np.argwhere(ok):
        x, z, y = i + LAND[0], j + LAND[1], int(L.H[j, i]) + 1; u, f = r.random(), L.n1[j, i] + .5 * L.n2[j, i]; n = bl.STATE_NAME[w.get(x, y - 1, z)]
        if not w.is_air(x, y, z) or n not in SOIL or u > .55: continue
        q = ['azure_bluet', 'white_tulip', 'oxeye_daisy', 'short_grass'][int(r.integers(4))] if f > .5 else ['short_grass', 'tall_grass', 'fern', 'short_grass', 'bush'][int(r.integers(5))] if f > -.3 else ['leaf_litter', 'short_grass', 'large_fern', 'orange_tulip'][int(r.integers(4))]
        if q in ('large_fern', 'tall_grass'): w.tall(x, y, z, q) if w.is_air(x, y + 1, z) else None
        elif q == 'leaf_litter': w.set(x, y, z, S(q, segment_amount=int(r.integers(1, 5))))
        else: w.set(x, y, z, q)


def enchanted(w, L):
    """The region without sun: a hollow way roofed by roots and leaves; fireflies, blood-red lilies, golden salamanders."""
    r = w.rng; x0, z0 = LAND[:2]; dw, dk = L.d['way'], L.dark; pw = L.pw[L.i['way']]; ks = np.nonzero((L.way[:, 1] < -178) & (L.way[:, 1] > -238))[0]
    roof = pw + 7.6 + 1.1 * L.n1 - np.clip(dw / 9, 0, 1) ** 2 * 1.5; L.roof = roof
    # great roots and trunks standing in the banks, meeting overhead
    for n, k in enumerate(ks[::13]):
        for sd in (-1, 1):
            o = sd * float(r.uniform(3.6, 5.2)); x, z, y = _at(L, int(k), o); wood = ['dark_oak_wood', 'mangrove_wood', 'dark_oak_wood', 'jungle_wood'][int(r.integers(4))]; top = L.pw[k] + 8.5; rr = float(r.uniform(.75, 1.35)); cx, cz, _ = _at(L, int(k) + int(r.integers(-4, 5)), sd * 1.2)
            for h in np.arange(y - 3, top + 3, 1.):
                t = np.clip((h - L.pw[k] - 3) / 6, 0, 1) ** 1.6; a, b = x + (cx - x) * t, z + (cz - z) * t; q = rr * (1.5 if h < y + 1 else 1 - .3 * t)
                w.disc(a, int(h), b, q, wood)
            for _ in range(4):
                a = r.uniform(0, 6.28); l = r.uniform(2, 4); w.line((round(x), y + 1, round(z)), (round(x + l * math.cos(a)), y - 1, round(z + l * math.sin(a))), wood)
    ids = [S(k, persistent=True) for k in ('dark_oak_leaves', 'jungle_leaves', 'dark_oak_leaves', 'mangrove_leaves', 'azalea_leaves')]
    for j, i in np.argwhere((dk > .25) & (dw < 11)):
        x, z = i + x0, j + z0; c = int(round(roof[j, i] + (1 - dk[j, i]) * 3)); g = int(L.H[j, i])
        for y in range(c, c + 5):
            if y <= g + 1: continue
            if w.is_air(x, y, z): w.set(x, y, z, ['moss_block', 'mangrove_roots', 'moss_block', 'rooted_dirt'][int(r.integers(4))] if y == c + 2 and dk[j, i] > .5 else ids[int(r.integers(5))])
        if c - g > 3 and r.random() < .30: hang(w, x, c - 1, z, ['hanging_roots', 'moss', 'hanging_roots', 'berries', 'spore_blossom'][int(r.choice(5, p=[.4, .33, .1, .05, .12]))], int(r.integers(1, 4)))
    for n, k in enumerate(ks[::4]):                                                      # crowns over the roof, so that it looks like forest from above
        x, z, _y = _at(L, int(k), float(r.uniform(-9, 9))); y = int(L.pw[k]) + 13; q = float(r.uniform(2.6, 5)); blob(w, (round(x), y + int(q * .4), round(z)), (q, q * .55, q), {'jungle_leaves': 5, 'dark_oak_leaves': 3, 'azalea_leaves': 2} if n % 7 else PINK, .14)
        for dy in range(-2, 2): w.set(round(x), y + dy, round(z), 'dark_oak_wood')
    for _ in range(26):                                                                 # puddles beside the way
        k = int(r.choice(ks)); x, z, y = _at(L, k, float(r.choice([-1, 1])) * r.uniform(1.4, 3)); x, z = round(x), round(z)
        if all(int(L.H[L.at(x + a, z + b)]) >= y and not w.is_air(x + a, y, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and y == int(L.H[L.at(x, z)]): w.set(x, y, z, 'water'); w.set(x, y + 1, z, 'air'); w.set(x, y - 1, z, 'mud')
    n_l = n_s = 0
    for j, i in np.argwhere((dk > .3) & (dw < 9)):
        x, z, y = i + x0, j + z0, int(L.H[j, i]) + 1; g = w.get(x, y - 1, z); n = bl.STATE_NAME[g]
        if n in SOIL and not L.path[j, i]: w.set(x, y - 1, z, ['moss_block', 'podzol', 'mud', 'rooted_dirt', 'moss_block'][int(np.clip(2.5 + 2.6 * L.n2[j, i], 0, 4))])
        if not w.is_air(x, y, z) or n == 'water' or L.slab[j, i]: continue
        u = r.random()
        if L.path[j, i] and dw[j, i] < 1.2:
            if u < .16: w.set(x, y, z, S('leaf_litter', segment_amount=int(r.integers(1, 5))) if u < .1 else 'moss_carpet')
            continue
        if L.n1[j, i] > -.05 and u < (.34 if dw[j, i] < 5 else .1) and n_l < 96: G.put(w, x + r.uniform(.3, .7), y, z + r.uniform(.3, .7), 'gal_lily', float(r.uniform(0, 360)), float(r.uniform(.62, 1.05))); n_l += 1; w.set(x, y, z, S('light', level=int(r.integers(3, 7))))
        elif .34 < u < .39 and n_s < 22 and dw[j, i] < 4.2: G.put(w, x + .5, y, z + .5, 'gal_salamander', float(r.uniform(0, 360)), float(r.uniform(.36, .5))); n_s += 1; w.set(x, y, z, S('light', level=5))
        elif u < .52: q = ['fern', 'large_fern', 'moss_carpet', 'large_fern', 'brown_mushroom', 'fern', 'red_mushroom', 'crimson_roots', 'big_dripleaf'][int(r.integers(9))]; w.tall(x, y, z, q) if q == 'large_fern' and w.is_air(x, y + 1, z) else w.set(x, y, z, q if q != 'large_fern' else 'fern')
        elif u < .56: w.set(x, y, z, 'firefly_bush')
    for k in ks[::9]:                                                                   # glow on trunks and roots, fireflies in the air
        for sd in (-1, 1):
            x, z, y = _at(L, int(k), sd * r.uniform(1.5, 3)); X, Z, Y = round(x), round(z), int(L.pw[k]) + int(r.integers(3, 6))
            if w.is_air(X, Y, Z): w.set(X, Y, Z, S('light', level=6)); w.emit(X + .5, Y - .5, Z + .5, 'firefly', (2.2, 1.6, 2.2), 0, 1, 7, 40)
            for _ in range(5): q = r.normal(0, 1.1, 3); a = (X + .5 + q[0], Y - .4 + abs(q[1]), Z + .5 + q[2]); w.block_display(*a, 'shroomlight', float(r.uniform(.035, .07)), extra='{brightness:{sky:15,block:15},view_range:.7f}') if w.is_air(*(int(math.floor(v)) for v in a)) else None
    a = w._view(100, 60, -240, 152, 100, -176); 
    for y, z, x in np.argwhere(np.isin(a, [S(k) for k in ('dark_oak_wood', 'mangrove_wood', 'jungle_wood')])):
        if r.random() < .10:
            X, Y, Z = x + 100, y + 60, z - 240; d, f = [((1, 0), 'west'), ((-1, 0), 'east'), ((0, 1), 'north'), ((0, -1), 'south')][int(r.integers(4))]
            if w.is_air(X + d[0], Y, Z + d[1]): w.set(X + d[0], Y, Z + d[1], S('glow_lichen', **{f: True}) if r.random() < .6 else S('vine', **{f: True}))
    for j, i in np.argwhere((dw < 1.45) & (L.zz < -140) & (L.zz > -262)):                # the trodden middle stays free, and every step gets its slab
        x, z, y = i + x0, j + z0, int(L.H[j, i])
        for h in range(y + 1, y + 4):
            n = w.name(x, h, z)
            if not w.is_air(x, h, z) and not (h == y + 1 and n.endswith(('_slab', '_carpet', 'litter', 'light'))): w.set(x, h, z, 'air')
    steps(w, L)
    # the helmet: half swallowed by a root, bones of the hand that held it
    k = int(np.argmin(np.abs(L.way[:, 1] + 212))); x, z, y = _at(L, k, 2.6); X, Z = round(x), round(z); w.fill(X, y + 1, Z, X, y + 2, Z, 'air'); w.set(X, y + 1, Z, 'mossy_cobblestone'); G.put(w, X + .5, y + 2, Z + .5, 'gal_morion', 60, .8); w.set(X, y + 2, Z, S('light', level=9)); [w.block_display(X + a, L.H[L.at(math.floor(X + a), math.floor(Z + b))] + 1.02, Z + b, 'bone_block', (.13, .13, l), yaw) for a, b, l, yaw in ((-.4, .9, .7, 40), (-.2, 1.4, .55, 100), (-.5, -.3, .6, 10), (-.7, .4, .4, -50))]
    x, z, y = _at(L, k + 3, 1.9); w.sign(round(x), int(L.H[L.at(round(x), round(z))]) + 1, round(z), ['头盔一顶', '原主人走了', '现在住着', '一丛蕨'], rot=12, wood='mangrove'); L.helmet = (X, y, Z)


def tidy(w, L):
    """Small plants whose ground has become root or rock go again, both halves."""
    from . import connect as C
    x0, z0, x1, z1 = LAND; ids = np.array([n in C._plants for n in bl.STATE_NAME]); y0, y1 = 60, 100
    for _ in range(2):
        a = w._view(x0, y0, z0, x1, y1, z1)
        for y, z, x in np.argwhere(ids[a]):
            x, y, z = x + x0, y + y0, z + z0; s = w.get(x, y, z); n = bl.STATE_NAME[s]; b = bl.STATE_NAME[w.get(x, y - 1, z)]; h = bl.STATE_PROPS[s].get('half')
            if n not in C._plants: continue
            if h == 'upper': bad = b != n
            else: bad = b not in C._soil or (h == 'lower' and bl.STATE_NAME[w.get(x, y + 1, z)] != n)
            if bad:
                if h != 'upper' and b in ('packed_mud', 'andesite', 'gravel', 'mossy_cobblestone', 'stone', 'tuff', 'coarse_dirt', 'clay', 'sand') and h is None: w.set(x, y - 1, z, 'rooted_dirt')
                else: w.set(x, y, z, 'air')
    c = np.array([n is not None and n.endswith('_carpet') for n in bl.STATE_NAME]); a = w._view(x0, y0, z0, x1, y1, z1)
    for y, z, x in np.argwhere(c[a]):
        x, y, z = x + x0, y + y0, z + z0
        if w.is_air(x, y - 1, z) and bl.STATE_PROPS[w.get(x, y, z)].get('bottom', 'true') == 'true': w.set(x, y, z, 'air')


SOIL = {'grass_block', 'dirt', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'pale_moss_block', 'mud', 'muddy_mangrove_roots'}


# ------------------------------------------------------------------ the expedition, the sea
def slingshot(w, x, y, z, yaw, color='white'):
    """Hammock between two rough posts."""
    F.hammock(w.frame(x, y, z, 0 if yaw == 0 else 1), 0, 0, 0, color=color, w=3, posts=True)


def camp(w, L):
    """The founders' expedition, three weeks out: hammocks, a fire, salted macaws, the map, the compass that lies."""
    y = 67; r = w.rng; pad = np.argwhere(L.pad)
    w.set(149, y, -270, S('campfire', lit=True, signal_fire=False)); [w.set(149 + a, y - 1, -270 + b, 'coarse_dirt') for a in (-1, 0, 1) for b in (-1, 0, 1)]
    for a, b, k in ((-1, -1, 'cobblestone_slab'), (1, 1, 'mossy_cobblestone_slab'), (-1, 1, 'andesite_slab'), (1, -1, 'cobblestone_slab')): w.set(149 + a, y, -270 + b, k)
    for x in (147, 151): w.set(x, y, -270, 'spruce_fence'); w.set(x, y + 1, -270, 'spruce_fence')
    A.slat(w, (147.5, y + 1.95, -269.5), (151.5, y + 1.95, -269.5), 'stripped_spruce_log', .1, .1)
    G.put(w, 149.2, y + .75, -269.5, 'gal_macaw', 0, .7)
    for q, x in enumerate((144.4, 145.4, 146.3)): G.put(w, x, y + 1.0, -275.5, 'gal_macaw', 20 * q, .7)
    w.fill(144, y, -276, 144, y + 2, -276, 'jungle_fence'); w.fill(147, y, -276, 147, y + 2, -276, 'jungle_fence'); A.rope(w, (144.5, y + 2.6, -275.5), (147.5, y + 2.6, -275.5), .12, 'brown_terracotta', .05, 3)
    slingshot(w, 153, y, -274, 0, 'red'); slingshot(w, 154, y, -267, 0, 'white'); slingshot(w, 144, y, -266, 1, 'white')
    # map table: a crate, the sketch, instruments
    w.barrel(146, y, -273, 'up'); w.set(145, y, -273, 'spruce_slab[type=top]'); G.put(w, 145.55, y + 1.0, -272.45, 'gal_sketch', 170, .72); props_a.put(w, 146.6, y + 1.0, -272.8, 'compass_box', 200); props_a.put(w, 145.1, y + 1.03, -272.85, 'sextant', 150, .32)
    w.click(146.5, y + 1.0, -272.5, 'mac_compass', .9, .6)
    w.sign(147, y, -272, ['指南针：', '北在这边', '昨天它说', '在那边'], rot=1, wood='jungle')
    w.lectern(143, y, -270, 'east', '远征日志', '无名氏', ['第一天\n沿河边走。石头很滑。\n大家都说北方不远。', '第四天\n野橙子路。\n吃橙子。\n很多橙子。', '第八天\n橙子吃完了。\n打下一只金刚鹦鹉。\n肉是蓝的。', '第十天\n树把天盖上了。\n有人说看见太阳，\n是萤火虫。', '第十七天\n还是没有天。\n砍开的路身后又长好。\n所以只能往前。', '第二十一天\n早上，一条船。\n船在树林里。\n没有人问它怎么来的。', '他说：有船就有海。\n我们说：船在这儿，\n说不定是海走了。'])
    for x, z, k, yaw in ((147.3, -267.2, 'suitcase', 30), (156.6, -271.4, 'trunk_stack', -60)): props_a.put(w, x, y, z, k, yaw)
    F.sacks(w.frame(152, y, -277, 0), 0, 0, 0, w=2, kinds=('flour', 'beans')); w.barrel(156, y, -273, 'up'); w.set(156, y, -272, 'decorated_pot'); w.pot(156, y + 1, -273, '')
    for x, z in ((151, -266), (146, -278)): flora.stump(w, x, 66, z, .8)
    for x, z, h, k in ((139, -276, 3, 'bamboo'), (141, -273, 2, 'bamboo'), (137, -279, 1, 'bamboo'), (140, -278, 2, 'bamboo')): w.fill(x, y, z, x, y + h - 1, z, S(k, leaves='none', stage=0))                 # machete cuts
    people.put(w, 142.5, y + .5, -279.5, 'jose_arcadio_young', yaw=140, sit=True, hand=False, extra='{Tags:["mac_founder"]}'); w.set(142, y, -280, 'mossy_cobblestone_slab')
    for x in range(139, 147):                                                            # nothing tall between him and the ship
        for z in range(-285, -274):
            for h in (68, 67, 66):
                if w.name(x, h, z) in ('large_fern', 'tall_grass', 'fern', 'bush', 'azalea'): w.set(x, h, z, 'air')
    people.put(w, 147.6, y + .5, -271.6, 'townsman_b', yaw=-60, sit=True, hand='{id:"minecraft:stick",count:1}')
    people.put(w, 139.5, y, -275.5, 'worker', yaw=150); people.put(w, 144.6, y, -271.2, 'townsman_a', yaw=170, hand=False)
    people.put(w, 151.5, y, -285.6, 'worker', yaw=130, hat=False, hand=False)
    w.sound_spot(149.5, y, -269.5, 'event.fire_wood', 400, 14); w.emit(149.5, y + 1.2, -269.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 12, 60)


def sea(w, L):
    """The end of the road: grey foam, driftwood, dead coral, what is left of a boat, and his chair looking at it."""
    r = w.rng; H = lambda x, z: int(w.height[int(math.floor(z)) - WZ0, int(math.floor(x)) - WX0]); shore = {}
    for x in range(56, 168):
        shore[x] = next((z for z in range(-409, -438, -1) if (L.beachN[max(0, z - 2 - LAND[1]):z - LAND[1] + 1, x - LAND[0]] < 62).all()), -434)
    L.shore = shore
    # tide line and coral
    dead = ['dead_brain_coral_block', 'dead_tube_coral_block', 'dead_bubble_coral_block', 'dead_horn_coral_block', 'dead_fire_coral_block']; fan = ['dead_brain_coral_fan', 'dead_tube_coral_fan', 'dead_horn_coral_fan', 'dead_fire_coral', 'dead_tube_coral', 'dead_brain_coral', 'dead_bubble_coral_fan']
    cx, cz = 112, shore[112] + 5
    for x in range(58, 166):
        for z in range(shore[x] - 8, shore[x] + 13):
            h = H(x, z); d = z - shore[x]; q = noise(np.float64(x / 4.), np.float64(z / 3.), 8.); u = r.random()
            if abs(x - cx) < 5 and -4 < z - cz < 9 or abs(x - 121) < 8 and 1 < z - shore[121] < 11 or abs(x - 101) < 8 and 1 < z - shore[101] < 12: continue
            if h >= 62 and w.is_air(x, h + 1, z):
                n = bl.STATE_NAME[w.get(x, h, z)]
                if n not in ('sand', 'gravel', 'light_gray_concrete_powder', 'dead_bubble_coral_block'): continue
                if q > .42 and u < .20: w.set(x, h + 1, z, S(fan[int(r.integers(7))], waterlogged=False))
                elif q < -.45 and u < .12: w.set(x, h + 1, z, ['short_dry_grass', 'dead_bush'][int(r.integers(2))] if n in ('sand', 'gravel') else 'air')
            elif 59 <= h < 62 and u < .05: [w.set(x, y, z, dead[int(r.integers(5))]) for y in range(h + 1, min(62, h + int(r.integers(2, 4))))]
    for x in range(58, 166):                                                             # the grey steps of the sand rounded off
        for z in range(shore[x] - 1, -408):
            h = H(x, z)
            if h < 62 or not w.is_air(x, h + 1, z) or L.at(x, z)[0] < 0 or L.water[L.at(x, z)] >= 0: continue
            if any(H(x + a, z + b) == h + 1 and not w.is_air(x + a, h + 1, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): w.set(x, h + 1, z, ['tuff_slab', 'andesite_slab', 'andesite_slab', 'tuff_slab'][int(np.clip(2 + 2.4 * noise(np.float64(x / 3.), np.float64(z / 3.), 2.), 0, 3))])
    def y_(x, z):
        x, z = int(math.floor(x)), int(math.floor(z)); h = H(x, z) + 1
        if bl.STATE_NAME[w.get(x, h, z)].endswith('_slab'): w.set(x, h, z, 'air')
        return h
    G.put(w, 134.5, y_(134, shore[134] + 5) - .5, shore[134] + 5.5, 'gal_anchor', 30, 1.3, pitch=24, extra=FAR)
    # his chair, his map
    y = y_(cx, cz); F.chair(w, cx, y, cz, 'north', 'hide', yaw=-8); L.chair = (cx, y, cz)
    w.set(cx - 2, y_(cx - 2, cz), cz, 'pale_oak_fence'); w.set(cx - 2, y_(cx - 2, cz) + 1, cz, 'pale_oak_fence'); w.prop(cx - 1.5, y_(cx - 2, cz) + 1.1, cz + .66, 'gal_mapcross', .9, 0); w.sign(cx + 2, y_(cx + 2, cz + 1), cz + 1, ['海。', '颜色像灶灰', '不太干净', '走了四天'], rot=0, wood='pale_oak')
    props_a.put(w, cx + 1.4, y_(cx + 1, cz), cz + .3, 'coffee_cup', 40, .3)
    for q in range(7): x, z = cx + .3 + .35 * (q % 2) + .12 * q, cz + 1.6 + .8 * q; w.block_display(x, y_(x, z) + .005, z, 'mud', (.16, .01, .34), yaw=float(170 + 8 * (q % 2)))              # footprints coming, none going
    for x, z, k, yw in ((95, 3, 'crab', 30), (113, 2, 'crab', 200), (130, 4, 'crab', 100), (86, -1, 'heron_white', 150), (148, -1, 'heron_white', 210), (117, 0, 'heron_white', 90)):
        Z = shore[x] + z; h = H(x, Z); props_b.put(w, x + .5, (h + 1) if h >= 62 else max(61.6, h + 1.), Z + .5, k, yw)


def life(w, L):
    """Creatures, sounds, mist, marks."""
    r = w.rng; H = lambda x, z: int(w.height[int(math.floor(z)) - WZ0, int(math.floor(x)) - WX0]) + 1
    for x, z, v, yw, dy in ((104.5, -268.5, 0, 40, 0), (137.5, -286.5, 1, 120, 0)): w.animal(x, H(x, z), z, 'parrot', yw, '{Variant:%d,Silent:1b}' % v)
    for X, Y, Z, v, yw in ((24.5, 27.05, -8.4, 0, 200), (24.5, 27.05, -7.3, 0, 150), (39.5, 24.6, 6.2, 3, -30), (57.5, 23.95, 3.8, 1, 60), (3.4, 23.2, 2.8, 2, -90)): w.animal(*free(X, Y, Z), 'parrot', yw, '{Variant:%d,Silent:1b}' % v)
    for x, z, k, yw in ((93.5, -290.5, 'heron_white', 60), (128.5, -285.5, 'heron_pink', 200), (149.5, -284.5, 'heron_white', -40), (86.5, -303.5, 'heron_white', 100)):
        h = int(w.height[int(math.floor(z)) - WZ0, int(math.floor(x)) - WX0]); props_b.put(w, x, max(h + 1, 65.4 if w.name(int(x), 65, int(math.floor(z))) == 'water' else 0), z, k, yw, .46)
    for x, z in ((117.5, -286.5), (102.5, -287.5), (91.5, -298.5), (134.5, -289.5)): w.animal(x, H(x, z), z, 'frog', float(r.uniform(0, 360)), '{variant:"minecraft:warm"}')
    for x, z in ((112.5, -160.5), (124.5, -152.5)): w.animal(x, H(x, z) + 1.6, z, 'bee', float(r.uniform(0, 360)), '{Silent:1b,NoGravity:1b}')
    morphos(w, [(x, H(x, z) + dy, z) for x, z, dy in ((126.5, -276.5, 1.6), (113.5, -290.5, 1.8), (137.5, -282.5, 2.2), (107.5, -335.5, 2.4), (111.5, -362.5, 3.4), (106.5, -384.5, 2.2), (133.5, -250.5, 1.7), (120.5, -292.5, 2.4), (155.5, -297.5, 1.9))], k=.42)
    # mist lies in the hollow and over the brook
    for x, z, y, k in ((118, -284, 66.55, 14), (142, -285, 66.7, 13), (98, -291, 66.6, 13), (88, -306, 66.8, 11), (124, -275, 67.7, 14), (155, -296, 67.5, 12), (104, -322, 67.6, 10), (113, -346, 67.2, 6), (150, -309, 67.7, 11)): w.prop(x + .5, y, z + .5, 'gal_mist', (k, 1, k * .8), float(r.uniform(0, 360)), extra=FAR)
    for x, z in ((118, -285), (96, -290), (146, -286), (112, -350), (108, -384)): w.emit(x + .5, 67.2, z + .5, 'white_smoke', (6, .3, 3), .002, 1, 14, 60)
    for x, y, z in L.falls: w.emit(x, y + .3, z, 'splash', (.3, .1, .3), 0, 2, 3, 24); w.emit(x, y + .4, z, 'cloud', (.2, .1, .2), .01, 1, 16, 24)
    x, y, z = free(30, 21, -.4); w.emit(x, y, z, 'cherry_leaves', (4, 1, 4), 0, 1, 9, 48); x, y, z = free(30, 6, 0); w.emit(x, y, z, 'white_ash', (3, 3, 2), 0, 2, 6, 24); w.emit(*free(20, 8.6, 0), 'white_ash', (7, 1, 3), 0, 1, 6, 24)
    for X, Y, Z in ((38.6, UPPER + 2.4, 0), (40.6, UPPER + 2.2, .4)): w.emit(*free(X, Y, Z), 'falling_honey', (.8, .1, 1.4), 0, 1, 24, 16)
    w.sound_spot(*free(23, 24, -4), 'event.sheet_flap', 460, 30, 1.6); w.sound_spot(*free(13.6, 13, 1), 'event.wings', 160, 9); w.sound_spot(*free(30, 5, 0), 'event.wings', 220, 9)
    w.sound_spot(112.5, 66, -352.5, 'place.river', 600, 22); w.sound_spot(134.5, 66, -284.5, 'place.river', 600, 16)
    w.set_biome(100, -240, 151, -182, 'macondo:night_jungle'); w.set_biome(52, -440, 172, -412, 'macondo:grey_sea')
    def stand(x, z):                                                                     # height of the feet at a viewpoint, plants out of the way
        for y in range(H(x, z), H(x, z) + 3):
            if not w.is_air(x, y, z) and not w.name(x, y, z).endswith('_slab'): w.set(x, y, z, 'air')
        return floor_at(w, x, H(x, z) + 2, z)
    x, z = 134, -243; w.mark('galleon', x + .5, stand(x, z), z + .5, yaw=168, pitch=4, title='林子里的船', line='离海还有四天路。帆索上开着兰花。')
    x, y, z, hf = floor(w, 14.4, .3, 2.); w.mark('galleon_hold', x + .5, y - .5 * hf, z + .5, yaw=92, pitch=-3, title='船舱', line='没有金子。花很多。')
    x, y, z = L.chair; w.mark('grey_sea', x + 2.5, stand(x + 2, z + 8), z + 8.5, yaw=177, pitch=3, title='灰海', line='他走了这么远，来看这个。')


def railing(w):
    holes = {(x, y, z - k * d) for X, s, x, y, z in w.gal_ports for d in (-1, 1) for k in range(3)}
    gaps = where(HULL, lambda X, Y, Z: (np.abs(Z) <= half(X, Y) + .1) & (np.abs(Z) > half(X, Y) - 1.) & (Y > 2.2) & (Y <= deckline(X) + .35) & (half(X, Y) > 0) & (X > 1) & (X < 46) & ~big_breach(X, Y, Z) & ~small_breach(X, Y, Z))
    gap = {QX: (2., 4.7), PX: (-3.9, -1.2), FX: (-4.9, -2.2), BX: (0., 0.)}                          # where the stairs come up
    edge = [q for e, (a, b) in gap.items() for q in zip(*where(HULL, lambda X, Y, Z: (np.abs(X - e + (.4 if e != FX else -.4)) < .5) & (np.abs(Z) < half(X, Y)) & ((Z < a) | (Z > b)) & (np.abs(Y - deckline(np.where(e == FX, X + .6, X - .6)) - .9) < .6)))]
    for x, y, z in (*zip(*w.gal_rail), *zip(*gaps), *w.gal_cores, *edge):
        if bl.STATE_NAME[w.get(x, y, z)] == 'air' and (x, y, z) not in holes: w.set(x, y, z, 'barrier')


def lit(w):
    """Displays whose anchor lies inside a solid block would be black: they get a light of their own."""
    for e in w.ents:
        if e.get('_zone') != 'galleon' or not e['id'].endswith('_display') or 'transformation' not in e or 'brightness' in e: continue
        x, y, z = (int(math.floor(float(v))) for v in e['Pos'])
        if FULL[w.get(x, y, z)]: in_ = 98 < x < 150 and -312 < z < -294 and y < 87; e['brightness'] = {'sky': nbt.Int(6 if in_ else 15), 'block': nbt.Int(9 if in_ else 0)}


def build(w):
    w.tag = 'galleon'; keep, w.rng = w.rng, np.random.default_rng(1600)                    # its own dice: the same ship whatever was built before
    G.build(); L = land(w); stones(w, L)
    w.gal_cores, w.gal_cheek = [], []; hull(w); decks(w); bulkheads(w); stern(w); breach(w); w.gal_ports = ports(w); masts(w)
    i0 = len(w.ents); w.gal_doors, w.gal_stairs = [], []
    for room in (hold, breadroom, cabletier, gundeck, gunroom, crew, greatcabin, steerage, pilot, galley, topsides, corners_): room(w)
    dim(w, i0); blossom(w); growth(w); carved(w); railing(w)
    for place in (oranges, enchanted, clearing, camp, sea, life): place(w, L)
    galleon_skin.dress(w); galleon_shore.everything(w, L); galleon_mesh.remember(); lit(w); w.rng = keep


from . import galleon_mesh, galleon_shore, galleon_skin                                  # noqa: E402  (it needs the shapes above)
