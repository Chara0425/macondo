"""The founding village at first light: twenty equal houses of mud and wild cane, seventy-two steps from the water, every one of them.

The layout is the founder's rule made exact.  One street runs north-south at x = CS, three lanes lead from it to the river.
A house at height z of the street is set back from it so far that  threshold -> street -> lane -> water  is N steps (one step = one block,
no diagonals).  steps(w) walks it over the finished blocks, fences included, and returns the twenty numbers.
"""
import math

import numpy as np

from . import arch, flora, furn as F, people, street, terrain, village_walls as walls          # terrain names the colours of the map's own biomes
from .arch import noise
from .blocks import S, AIR

N, CS, XE = 72, 142, 144                                                   # steps, middle of the street, its eastern edge
LANES = [(-3, 192), (33, 186), (69, 190)]                                  # z of the lane, x of the first water block at its foot
G = 66                                                                     # surface block of the village; house floors lie one higher
WEST = [-12, -3, 6, 15, 24, 33, 42, 51, 60, 69, 78, 87]                    # z of the front doors
EAST = [-12, 5, 15, 25, 41, 51, 61, 78]
_leaf = lambda n: S(n, persistent=True)


def door_x(z, side):
    """x of the threshold of a house at z: the founder's equation.  From the west every step goes towards the river; from the east one walks
    back to the street first, along its eastern edge and down the lane."""
    down = min(xw + abs(z - l) for l, xw in LANES); return down - N if side == 'W' else N + 2 * XE - down


def houses():
    """[(number, side, x, z of the threshold)], counted like the founder did: down the river side, back up the other."""
    return [(i + 1, 'E', door_x(z, 'E'), z) for i, z in enumerate(EAST)] + [(20 - i, 'W', door_x(z, 'W'), z) for i, z in enumerate(WEST)]


def frame_of(w, h):
    """Canvas of a house: (0, 0, 0) = floor block of the doorway, the street is south (+z), rooms go back to z = -6."""
    return w.frame(h[2], G + 1, h[3], 1 if h[1] == 'E' else 3)


# ------------------------------------------------------------------------------------------------ the house, the same twenty times
def _runs(r, n, mix):
    """n family names in runs of 3 to 7: thatch lies in bundles, not in confetti."""
    names, p = list(mix), np.array(list(mix.values()), float); out = []
    while len(out) < n: out += [names[r.choice(len(names), p=p / p.sum())]] * int(r.integers(3, 8))
    return out[:n]


def hut(c, r, wood='spruce', open=False, thatch=None):
    """Mud on cane, 7 x 7 outside, 5 x 5 inside, porch two deep; palm roof hipped below, with a smoke gable at each end.
    Inside: x -2..2, z -5..-1, first air layer y = 1, walls to y = 3, open roof up to y = 6 along z = -3."""
    mix = thatch or {'oak': 9, 'birch': 1.3, 'spruce': 1}
    st = lambda f, facing, half='bottom': S(f + '_stairs', facing=facing, half=half)
    c.fill(-3, -1, -6, 3, -1, 2, 'packed_mud'); c.clear(-4, 0, -7, 4, 8, 3)
    c.fill(-3, 0, -6, 3, 0, 0, 'mud_bricks'); c.fill(-2, 0, -5, 2, 0, -1, 'packed_mud')
    for x, z in ((-3, 0), (3, 0), (-3, -6), (3, -6)):                                                       # river stones as feet
        o, q = (-.1 if x < 0 else .1), (.1 if z == 0 else -.1); egg(c, x + o, .02 + r.uniform(-.08, .1), z + q, .72, .5, .6, float(r.uniform(0, 180)), only_look=True)
    c.fill(-3, 0, 1, 3, 0, 2, S('mud_brick_slab'))
    c.walls(-3, 1, -6, 3, 2, 0, 'packed_mud'); c.walls(-3, 3, -6, 3, 3, 0, S('stripped_bamboo_block', axis='y'))
    for x, z in ((-3, 0), (3, 0), (-3, -6), (3, -6)): c.fill(x, 1, z, x, 3, z, S('stripped_spruce_log', axis='y'))
    for _ in range(3):                                                     # where the mud has come off, the canes show
        side = int(r.integers(3)); a = int(r.integers(1, 4)); n = int(r.integers(1, 3)); y = int(r.integers(1, 3))
        for k in range(n):
            p = [(-3, -a - k), (3, -a - k), (-2 + a - 1 + k, -6)][side]
            if c.name(p[0], y, p[1]) == 'packed_mud': c.set(p[0], y, p[1], S('stripped_bamboo_block', axis='y'))
    c.door(0, 1, 0, 'north', wood, hinge='left', open=open); c.set(0, 3, 0, S('bamboo_trapdoor', facing='south', open=True))
    for x, f in ((-3, 'west'), (3, 'east')):
        c.set(x, 2, -3, AIR); c.set(x, 3, -3, S('bamboo_trapdoor', facing=f, open=True))
        o = -1 if x < 0 else 1
        for z, g in ((-4, f), (-2, f)): c.set(x + o, 2, z, S(wood + '_trapdoor', facing=g, open=True, half='bottom'))
    c.set(2, 2, 0, AIR); c.set(2, 2, 1, S(wood + '_trapdoor', facing='south', half='top', open=False))       # hatch beside the door, propped up
    # roof
    def row(y, xs, zs, facing, kind='stairs', slab='bottom'):
        fam = _runs(r, max(len(xs), len(zs)), mix); i = 0
        for x in xs:
            for z in zs: c.set(x, y, z, st(fam[i], facing) if kind == 'stairs' else S(fam[i] + '_slab', type=slab)); i += 1
    X4, X3 = range(-4, 5), range(-3, 4)
    row(3, X4, [-7], 'south'); row(4, X3, [-6], 'south'); row(4, X3, [0], 'north')
    row(3, [-4], range(-6, 1), 'east'); row(3, [4], range(-6, 1), 'west'); row(4, [-3], range(-5, 0), 'east'); row(4, [3], range(-5, 0), 'west')
    row(5, X4, [-5], 'south'); row(5, X4, [-1], 'north'); row(6, X4, [-4], 'south'); row(6, X4, [-2], 'north'); row(7, X4, [-3], '', 'slab')
    row(3, X4, [1], '', 'slab', 'top'); row(3, X4, [2], 'north'); row(2, X4, [3], '', 'slab', 'top')
    for x in (-3, 3):
        c.fill(x, 5, -4, x, 5, -2, 'bamboo_fence'); c.set(x, 6, -3, 'bamboo_fence')
        c.fill(x, 0, 2, x, 2, 2, 'spruce_fence')
    for x, z in [(x, -7) for x in X4] + [(-4, z) for z in range(-6, 1)] + [(4, z) for z in range(-6, 1)]:   # ragged edge
        if r.random() < .38 and c.is_air(x, 2, z) and not (abs(x) == 4 and z in (-4, -3, -2)): c.set(x, 2, z, 'hanging_roots')
    for x in (-4, 4): r.random() < .7 and c.set(x, 1, 3, 'hanging_roots')


# ------------------------------------------------------------------------------------------------ land, water, paths
def sculpt(w, x0, z0, x1, z1, f, top=None):
    """Give every column a new ground height f(x, z, h) and keep w.height true.  top: surface block, default the old one."""
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            h = w.ground(x, z); t = int(f(x, z, h))
            if t == h or w.name(x, 62, z) == 'water': continue
            s = w.get(x, h, z)
            if t > h: w.fill(x, h, z, x, t - 1, z, 'dirt')
            else: w.clear(x, t + 1, z, x, h + 2, z); w.fill(x, t - 2, z, x, t - 1, z, 'dirt')
            w.a[t, z + 512, x + 512] = s if top is None else S(top); w.height[z + 512, x + 512] = t


def egg(w, x, y, z, rx, ry, rz, yaw=45, kind='vil_egg', only_look=False):
    """White river stone, smooth: half lengths rx (along the direction yaw), ry (up), rz (across), middle at (x, y, z) counted like blocks (whole number = middle of a block).
    One item display; inside it quartz where a block fits whole, barriers where it nearly does, so that one can climb it."""
    if kind == 'vil_egg' and max(rx, rz) < .8: kind = 'vil_pebble'
    k = 1. if kind == 'vil_pebble' else .8; w.prop(x + .5, y + .5, z + .5, kind, (rx * k, ry * k, rz * k), yaw, extra='{view_range:%.1ff,brightness:{sky:15,block:0}%s}' % (.4 + max(rx, ry) * 1.2, ',Tags:["mac_keep"]' if max(rx, rz) > 1.2 else ''))     # the tag keeps the stones under the bridge from being taken for furniture
    if only_look: return
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); R = math.ceil(max(rx, rz)) + 1; k, j, i = np.mgrid[-R:R + 1, -math.ceil(ry) - 1:math.ceil(ry) + 2, -R:R + 1]; X, Y, Z = i + int(round(x)), j + int(round(y)), k + int(round(z))
    d = lambda a, b, e: (((X + a - x) * c + (Z + e - z) * s) / rx) ** 2 + ((Y + b - y) / ry) ** 2 + ((-(X + a - x) * s + (Z + e - z) * c) / rz) ** 2
    full = np.all([d(a, b, e) < .9 for a in (-.5, .5) for b in (-.5, .5) for e in (-.5, .5)], 0); near = (d(0, 0, 0) < .8) & ~full
    if kind == 'vil_egg_split': near &= (X + 0 - x) * c + (Z - z) * s + (Y - y) * 2 < rx * .7; full &= (X - x) * c + (Z - z) * s + (Y - y) * 2 < rx * .4
    for a, b, e in zip(X[full], Y[full], Z[full]): w.set(int(a), int(b), int(e), 'smooth_quartz')
    for a, b, e in zip(X[near], Y[near], Z[near]):
        n = w.name(int(a), int(b), int(e))
        if b > 62 and w.ground(int(a), int(e)) == b and n in arch._SOIL + ('sand', 'gravel', 'calcite', 'diorite', 'packed_mud', 'mud_brick_slab', 'brown_mushroom_block', 'stripped_jungle_wood') and w.is_air(int(a), int(b) + 1, int(e)): w.height[int(e) + 512, int(a) + 512] = b - 1; n = 'air'; w.set(int(a), int(b), int(e), AIR)       # no earth through the skin of the stone
        if w.is_air(int(a), int(b), int(e)) or n in arch._WEEDS: w.set(int(a), int(b), int(e), 'barrier')


def linen(w, x, y, z, rx, ry, rz, yaw, color): w.prop(x + .5, y + .5, z + .5, 'vil_linen_' + color, (rx * .8, ry * .8, rz * .8), yaw, extra='{view_range:2f,brightness:{sky:15,block:0}}')


_BOULDER = ('smooth_quartz', 'calcite', 'polished_diorite', 'diorite', 'white_terracotta', 'smooth_quartz_stairs', 'smooth_quartz_slab', 'polished_diorite_stairs', 'polished_diorite_slab')


def melt(w, x0, z0, x1, z1):
    """Takes the stepped boulders of the terrain out of the river and returns them as (x, y, z, rx, ry, rz, yaw) for smooth ones.  What a neighbour has built stays."""
    from scipy import ndimage
    base = w.load()
    Y0_ = 58; a = w._view(x0, Y0_, z0, x1, 74, z1); h = w.height[z0 + 512:z1 + 513, x0 + 512:x1 + 513]; m = w.names_mask(a, _BOULDER) & (a == base._view(x0, Y0_, z0, x1, 74, z1)) & (np.arange(Y0_, 75)[:, None, None] > h[None]); lab, n = ndimage.label(m); out = []
    for k in range(1, n + 1):
        Y, Z, X = np.nonzero(lab == k); y, z, x = Y + Y0_, Z + z0, X + x0
        for a_, b, c in zip(x, y, z): w.set(int(a_), int(b), int(c), 'water' if b <= 62 else AIR)
        if len(x) < 6: continue
        P = np.stack([x, z], 1).astype(float); q = P - P.mean(0); l, V = np.linalg.eigh(q.T @ q / len(q) + np.eye(2) * .08); r = np.sqrt(5 * l); parts = [(P, r, V)]
        if r[1] > 5: t = q @ V[:, 1] > 0; parts = [(P[u], np.minimum(r, (4, 3.4)), V) for u in (t, ~t)]
        for P, r, V in parts: M = P.mean(0); ry = min(.76 * float(r.mean()), 3.2); out.append((M[0], int(y.max()) + .6 - ry, M[1], float(r[1]), ry, float(r[0]), math.degrees(math.atan2(V[1, 1], V[0, 1]))))
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            y = w.ground(x, z)
            if w._get(x, y, z) != base._get(x, y, z): continue
            if w.name(x, y, z).endswith(('_stairs', '_slab')) or w.name(x, y, z) == 'polished_diorite': w.set(x, y, z, 'sand' if y < 62 else 'gravel')
    return out


def bare_stones(w):
    """The river of the empty land: the same smooth stones as in the town's, and nothing else."""
    w.old_eggs = melt(w, 183, -110, 250, 132)
    for x, y, z, a, b, c, k in w.old_eggs: egg(w, x, y, z, a, b, c, k)


def bay(w, cx, cz, rx, rz, bed=60):
    """Quiet water cut into the bank: pale floor, one shallow step, a gravel rim."""
    for z in range(int(cz - rz) - 2, int(cz + rz) + 3):
        for x in range(int(cx - rx) - 2, int(cx + rx) + 3):
            d = math.hypot((x - cx) / rx, (z - cz) / rz) + .16 * (float(noise(np.array(x), np.array(0), np.array(z), 2.6, 901)) - .5)
            if w.name(x, 62, z) == 'water' or d > 1: continue
            h = w.ground(x, z); b = 61 if d > .72 else bed; w.clear(x, 63, z, x, h + 3, z)
            w.set(x, b, z, ('sand', 'gravel', 'calcite', 'smooth_sandstone')[int(w.rng.choice(4, p=[.5, .22, .18, .1]))]); w.set(x, b - 1, z, 'stone')
            w.fill(x, b + 1, z, x, 62, z, 'water'); w.height[z + 512, x + 512] = b


def landing(w, l, xw):
    """Foot of a lane: pale slabs down to a notch in the bank.  Water begins at xw in the middle row and one block later beside it,
    so that a man who keeps to the edge of the lane gains nothing."""
    for z in range(l - 2, l + 3):
        edge = xw + (abs(z - l) == 1)
        for x in range(xw - 5, xw + 9):
            wet = w.name(x, 62, z) == 'water'
            if x < edge:
                t = 63 if x >= xw - 2 else 64; h = w.ground(x, z)
                if wet or h != t: w.fill(x, 60, z, x, t - 1, z, 'dirt'); w.clear(x, t + 1, z, x, t + 5, z); w.set(x, t, z, 'grass_block'); w.height[z + 512, x + 512] = t
                if abs(z - l) < 2 or w.rng.random() < .3: w.set(x, t, z, ('calcite', 'smooth_sandstone', 'gravel', 'smooth_quartz')[int(w.rng.choice(4, p=[.36, .2, .24, .2]))])
            elif not wet and abs(z - l) < 2:
                w.clear(x, 63, z, x, w.ground(x, z) + 3, z); w.fill(x, 61, z, x, 62, z, 'water'); w.set(x, 60, z, 'gravel'); w.height[z + 512, x + 512] = 60


def _path(x, z):
    """Distance of columns to the edge of the nearest path; negative on it."""
    d = np.maximum(np.abs(x - CS - (noise(0 * x, 0 * x, z, 9, 905) - .5) * 1.6) - 2.1, np.maximum(-24 - z, z - 92))
    for l, xw in LANES: d = np.minimum(d, np.maximum(np.abs(z - l) - 1.4, np.maximum(CS - x, x - xw)))
    for _, s, hx, hz in houses():
        d = np.minimum(d, np.maximum(np.abs(z - hz) - .9, np.maximum(min(hx, CS) - x, x - max(hx, CS))))
        a, b = (hx - 6, hx + 3) if s == 'W' else (hx - 3, hx + 6)
        d = np.minimum(d, np.maximum(np.maximum(a - x, x - b), np.abs(z - hz) - 3.) + .6)
    return d


def earth(w, x0, z0, x1, z1, path=_path, k=.085):
    """Trodden ground: pale and dusty in the middle of the paths, darker beside them, then grass in soft islands."""
    z, x = (a.ravel() for a in np.mgrid[z0:z1 + 1, x0:x1 + 1]); d = path(x, z)
    t = .66 - np.clip(d, -2.5, 7) * k + (noise(x, 0 * x, z, 6, 911) - .5) * .5 + (noise(x, 0 * x, z, 2.2, 912) - .5) * .28
    ids = np.select([t > .84, t > .69, t > .55, t > .36, t > .31], [S(arch.EARTH[1]), S('stripped_jungle_wood'), S('brown_mushroom_block'), S('packed_mud'), S('coarse_dirt')], S('grass_block'))
    h = w.height[z + 512, x + 512]
    w.paint(x, h, z, lambda a, b, e: ids, only=('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt'))


def tufts(w, x0, z0, x1, z1, share=.34, flowers=.05, high=True):
    """Grass in clumps on what is still grass; a flower colour belongs to a clump."""
    z, x = (a.ravel() for a in np.mgrid[z0:z1 + 1, x0:x1 + 1]); n = noise(x, 0 * x, z, 3.6, 921); k = noise(x, 0 * x, z, 9, 922); r = w.rng.random(x.size)
    for i in np.nonzero(n * .75 + r * .25 > 1 - share - .12)[0]:
        a, b = int(x[i]), int(z[i]); y = w.ground(a, b)
        if w.name(a, y, b) != 'grass_block' or not w.is_air(a, y + 1, b): continue
        q = w.rng.random()
        if q < flowers: w.set(a, y + 1, b, ('wildflowers[flower_amount=3]', 'oxeye_daisy', 'dandelion', 'azure_bluet')[int(k[i] * 3.99)])
        elif q < .62: w.set(a, y + 1, b, 'short_grass')
        elif q < .74 and high and w.is_air(a, y + 2, b): w.tall(a, y + 1, b, 'tall_grass')
        elif q < .88: w.set(a, y + 1, b, 'fern')
        elif q < .95: w.set(a, y + 1, b, 'bush')


def land(w):
    w.fill(104, 44, -28, 205, 44, 93, 'tuff'); w.fill(206, 44, -30, 262, 44, 62, 'tuff')            # marks every column as built, so that nothing wild grows into the views
    w.old_eggs = melt(w, 183, -110, 250, 132); melt(w, 166, 93, 182, 132)
    sculpt(w, 104, -17, 183, 96, lambda x, z, h: G if x >= 117 and z < 94 else h)
    bay(w, 192, 33, 6.6, 5.6)
    for l, xw in LANES: landing(w, l, xw)
    for x, z in [(x, z) for x in (192, 193, 194) for z in range(-20, -14)]: w.fill(x, 60, z, x, 62, z, 'dirt'); w.set(x, 63, z, ('gravel', 'sand', 'calcite')[(x * 7 + z * 3) % 3]); w.clear(x, 64, z, x, 66, z); w.height[z + 512, x + 512] = 63
    street.main_street(w, 104, 193, gaps=(CS, 187))
    for x in range(104, 193):                                                 # half steps where the street climbs, for carts and lazy feet
        for z in range(-26, -19):
            a, b = w.ground(x, z), w.ground(x - 1, z)
            if b == a + 1 and w.is_air(x, a + 1, z): w.set(x, a + 1, z, S('mud_brick_slab'))
    earth(w, 104, -18, 189, 93)


def steps(w, trace=False):
    """The founder's sum, done over the finished blocks: fewest steps from each threshold into the river, on foot, no gate opened, no fence climbed.
    trace: return the ways themselves."""
    from collections import deque
    from . import blocks as bl, connect, render
    solid = render._B['klass'] == 1; a = w.a
    soft = bl.IS_AIR & ~bl.ids_where(lambda n, p: n == 'barrier') | bl.ids_where(lambda n, p: n in connect._plants or n in _SOFT or n.endswith(('_carpet', '_button', '_sign', 'torch', '_door', 'roots')) or n.endswith('_gate') and p.get('open') == 'true')
    tall = bl.ids_where(lambda n, p: n.endswith(('_fence', '_wall', '_bars', '_pane')) or n.endswith('_fence_gate') and p.get('open') != 'true')
    water = bl.ids_where(lambda n, p: n == 'water')

    def stand(x, z, y):
        """Height of the feet after a step into the column from height y; -1 for the river, None if there is no way."""
        c = a[:, z + 512, x + 512]
        for t in (y + 1, y, y - 1, y - 2, y - 3):
            if t <= y and water[c[t - 1]]: return -1 if x > 182 else None
            if not soft[c[t]]:
                if t <= y: return None
                continue
            if soft[c[t + 1]] and not soft[c[t - 1]]: return None if tall[c[t - 1]] or t > w.ground(x, z) + 2 else t        # nobody walks over roofs and banana leaves
        return None
    out = {}
    for n, s, x, z in houses():
        q = deque([(x, z, G + 2)]); last = {(x, z): None}; end = None
        while q and end is None:
            i, k, y = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (i + dx, k + dz)
                if p in last or not (100 < p[0] < 230 and -30 < p[1] < 94): continue
                t = stand(*p, y)
                if t is None: continue
                last[p] = (i, k)
                if t == -1: end = p; break
                q.append((*p, t))
        way = []
        while end: way.append(end); end = last[end]
        out[n] = way[::-1] if trace else len(way) - 1
    return out


_SOFT = ('leaf_litter', 'vine', 'tripwire', 'cobweb', 'sugar_cane', 'potatoes', 'beetroots', 'carrots', 'melon_stem', 'pumpkin_stem', 'attached_melon_stem', 'attached_pumpkin_stem', 'short_dry_grass', 'tall_dry_grass', 'brown_mushroom', 'red_mushroom', 'heavy_core')


# ------------------------------------------------------------------------------------------------ twenty lives, five by five
# Free space of a room: x -2..3, z -5..0, y from 1.  Back wall at z = -5, door at x 0..1 in the wall z = 0, side windows at z -3..-2.
_ON_WALL = ('vil_clock_0', 'vil_clock_1', 'vil_clock_2', 'vil_clock_3', 'vil_clock_4', 'vil_clock_5', 'wall_clock', 'cuckoo_clock', 'tower_clock_face')


def prop(c, x, y, z, name, size, yaw=0, hang=False, vr=.6):
    """furn.prop, but clocks are pushed back until they touch the wall they face away from (yaw 0, 90, 180, 270 = back wall, east, front, west)."""
    if name.replace('_six', '') in _ON_WALL and not hang and yaw in (0, 90, 180, 270):
        b, t = F._size(name); k = size / max(b[3] - b[0], b[4] - b[1], b[5] - b[2]); d = -b[2] * k + .025
        x, z = {0: (x, -5 + d), 90: (3 - d, z), 180: (x, -d), 270: (-2 + d, z)}[yaw]
        c.prop(x, y - b[1] * k, z, name, k, yaw + t, extra='{view_range:%.2ff}' % vr); return
    F.prop(c, x, y, z, name, size, yaw, hang, vr)


def hat(c, z, y, name, east=True, size=.62):
    """Hat on a peg of the east or west wall, crown into the room."""
    b, t = F._size(name); k = size / max(b[3] - b[0], b[5] - b[2]); c.prop((3 + b[1] * k - .03) if east else (-2 - b[1] * k + .03), y, z, name, k, 90 if east else 270, 90, '{brightness:{sky:0,block:12},view_range:.5f}')


def slung(c, x, y, z, name, size, yaw, corners, ring, top, vr=.6):
    """Prop hung at height y by four straight cords from its corners to its ring; corners, ring, top (its highest point) in units of the model."""
    prop(c, x, y, z, name, size, yaw, True, vr); b, t = F._size(name); k = size / max(b[3] - b[0], b[4] - b[1], b[5] - b[2]); a = math.radians(yaw); cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
    at = lambda px, py, pz: (x + ((px / 16 - cx) * math.cos(a) - (pz / 16 - cz) * math.sin(a)) * k, y - (top - py) / 16 * k, z + ((px / 16 - cx) * math.sin(a) + (pz / 16 - cz) * math.cos(a)) * k)
    for p in corners: pole(c, at(*p), at(*ring), .028, 'stripped_birch_log', vr)


CRADLE = ([(sx * 11, 6, sz * 5.6) for sx in (1, -1) for sz in (1, -1)], (0, 38, 0), 40.)
MAT = ([(sx * 9.4, .8, 5.5 + sz * 14) for sx in (1, -1) for sz in (1, -1)], (0, 31, 5.5), 33.2)


def panel(c, a, b, state, vr=.5):
    """Thin plate or box between two corners."""
    c.block_display((a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2, state, tuple(q - p for p, q in zip(a, b)), extra='{view_range:%.2ff}' % vr)


def pole(c, p, q, r=.14, state='stripped_spruce_log', vr=.6):
    """Straight pole, cord or plank between two points, lit by the room it stands in."""
    dx, dy, dz = (b - a for a, b in zip(p, q)); hz = math.hypot(dx, dz); w, t = r if isinstance(r, tuple) else (r, r)
    c.block_display(*p, state, (w, t, math.hypot(hz, dy)), yaw=math.degrees(math.atan2(-dx, dz)) if hz > 1e-6 else 0, pitch=-math.degrees(math.atan2(dy, hz)), shift=(-.5, -.5, 0), extra='{view_range:%.2ff}' % vr)


def cord(c, x, z, y0, y1, r=.03): panel(c, (x - r / 2, y0, z - r / 2), (x + r / 2, y1, z + r / 2), 'stripped_oak_log', .4)


def note(c, x, y, z, lines, scale=.35, yaw=0, pitch=0, color='#3a2412', paper=0xF0EAD9B0 - (1 << 32), vr=.5):
    """A slip of paper with writing: y = its lower edge."""
    c.text(x, y, z, lines, scale * 1.15, yaw, pitch, color, paper, extra='{view_range:%.2ff}' % vr)


def item(c, x, y, z, name, s=.4, yaw=0, flat=True, comp='{}'): F._i(c, x, y, z, name, s, yaw, flat, comp)


def rafters(c):
    """Poles of the roof: three pairs, the ridge, and two tie poles (z = -3.6 and -1.4, y = 4.25) where everything in this village hangs."""
    for x in (-1.75, .5, 2.75): pole(c, (x, 3.98, -4.93), (x, 6.42, -2.5), .15); pole(c, (x, 3.98, -.07), (x, 6.42, -2.5), .15)
    pole(c, (-1.98, 6.52, -2.5), (2.98, 6.52, -2.5), .18)
    for z in (-3.6, -1.4): pole(c, (-1.98, 4.25, z), (2.98, 4.25, z), .13)


def floor(c, f):
    for x in range(-2, 3):
        for z in range(-5, 0): c.set(x, 0, z, f(x, z))


def lights(c, *spots):
    """Invisible light beside things that visibly burn: (x, y, z, level)."""
    for x, y, z, l in spots: c.set(x, y, z, S('light', level=l))


def lantern(c, x=0, z=-3, drop=2):
    """Lantern on a chain from the ridge."""
    for k in range(drop): c.set(x, 6 - k, z, S('iron_chain', axis='y'))
    c.set(x, 6 - drop, z, S('lantern', hanging=True))


def stack(c, x, y, z, cloths, w=.7, d=.5, t=.09, yaw=0):
    """Folded cloths on top of each other."""
    for i, s in enumerate(cloths): F._d(c, x + (i * 7 % 3 - 1) * .02, y + i * t, z, s, (w - (i * 5 % 3) * .04, t - .01, d), yaw + (i * 5 % 4 - 1.5) * 2)


def cup(c, x, y, z, yaw=0): prop(c, x, y, z, 'coffee_cup', .17, yaw, vr=.35)


def sit(c, x, y, z, who, yaw, **k): people.put(c, x, y, z, who, yaw=yaw, sit=True, **k)


def scatter(c, r, n, what, x0=-1.4, x1=2.2, z0=-3.8, z1=-.5):
    """Small things on the floor: what(x, z, angle) places one."""
    for _ in range(n): what(r.uniform(x0, x1), r.uniform(z0, z1), int(r.integers(360)))


def shaving(c): return lambda x, z, a: F._d(c, x, 1, z, 'stripped_birch_log', (.17, .035, .05), a)


def feather(c): return lambda x, z, a: item(c, x, 1.03, z, 'feather', .29, a)


BLACK, NAVY, INK, RED_ = '#1c1410', '#22305c', '#3a2412', '#7a1420'


def r_sweets(c, r):
    """1. She copied Ursula's recipe by looking over the fence. Nobody in this house is tired."""
    floor(c, lambda x, z: 'pink_terracotta' if (x + z) % 2 else 'white_terracotta'); walls.hang(c, 1)
    prop(c, -.8, 1, -4.0, 'vil_syrup', 1.35, 20); lights(c, (-1, 3, -4, 12), (1, 4, -2, 9)); c.emit(-.8, 2.4, -4.0, 'white_smoke', (.2, .1, .2), .01, 1, 7, 20)
    F.table(c, 2, 1, -3, 'west', 3, 1); F.table(c, 1, 1, -5, 'south', 2, 1)
    for z, a in ((-1.6, 80), (-2.55, 92), (-3.5, 86)): prop(c, 2.5, 2.05, z, 'candy_animals_tray', .82, a)
    for x, a in ((1.35, 4), (2.35, -3)): prop(c, x, 2.05, -4.55, 'candy_animals_tray', .8, a)
    F.shelf(c, -1, 3, -5, 'south', ('honey_bottle', None, 'bowl'), 'spruce'); F.shelf(c, 0, 3, -5, 'south', ('lime_dye', 'pink_dye', 'yellow_dye'), 'spruce'); F.shelf(c, 1, 3, -5, 'south', ('sugar', 'honey_bottle', 'sugar'), 'spruce')
    F.sack(c, -1.45, 1, -.65, 'flour', 1, 10); F.sack(c, -1.5, 1, -1.5, 'closed', 1.05, 30); F.sack(c, -1.3, 1.62, -1.0, 'closed', .8, 80)
    for i in range(5): pole(c, (-1.86 + i * .07, 1.0, -2.95 + i * .13), (-1.9, 3.1 - i * .12, -2.9 + i * .1), .075, 'bamboo_block')
    c.prop(.95, 1, -1.95, 'vil_ants', 1.15, 0, extra='{view_range:.5f}')
    prop(c, -.6, 4.2, -1.4, 'vil_gourds', 1.3, 0, True); prop(c, -1.96, 2.35, -3.75, 'vil_clock_3', .75, 270); F.pan(c, -1.93, 3.2, -4.4, .42, yaw=90); F.pan(c, -1.93, 2.4, -4.55, .3, yaw=90)
    note(c, .5, 2.2, -4.96, ('公鸡 一百二', '鱼 一百二', '马 一百二', '困的人 零'), .5, color=NAVY)
    people.put(c, .35, 1, -3.55, 'townswoman_b', yaw=110, hat=False); people.put(c, 1.5, 1, -1.9, 'child_girl', yaw=300)
    panel(c, (2.95, 2.3, -4.9), (2.98, 2.9, -3.3), 'spruce_planks')                                                    # wooden moulds: a cock, a fish, a pony
    for i, s in enumerate(('lime_terracotta', 'pink_concrete', 'yellow_concrete')): z = -4.65 + i * .5; panel(c, (2.93, 2.45, z), (2.955, 2.72, z + .3), s); panel(c, (2.93, 2.68, z + .18), (2.955, 2.82, z + .3), s)
    for i in range(6): F._d(c, 1.75 + i * .02, 1.0 + i * .035, -.55, 'white_wool', (.3 - i * .02, .03, .3 - i * .02), i * 9)                       # paper cones
    F._d(c, .95, 1, -.45, 'spruce_planks', (.4, .42, .4), 14); prop(c, .95, 1.42, -.45, 'bread_basket', .42, 30); prop(c, -.35, 1, -4.75, 'soup_tureen', .3)


LABELS = [(-.6, 1.12, -3.22, '记忆机', 0), (1.94, 1.45, -2.98, '床', 0), (2.02, 1.3, -1.0, '桌子', 0), (.96, 1.75, -.86, '椅子', 90), (2.9, 1.95, -4.2, '钟', 90), (2.96, 2.02, -1.4, '墙', 90), (-1.9, 3.25, -2.45, '窗：看外面', 270), (1.62, 1.7, -.05, '门：推', 180),
          (-1.2, 1.12, -.02, '灯', 180), (-1.5, 1.2, -1.68, '锅', 0), (-1.9, 2.5, -1.5, '平锅', 270), (-1.9, 1.5, -2.7, '扫帚', 270), (1.9, 3.36, -1.2, '鸟（会唱）', 0), (.52, 4.02, -3.5, '房梁：别碰头', 0), (1.8, 3.2, -4.96, '还是墙', 0), (2.6, 1.86, -1.62, '咖啡', 0),
          (2.5, 2.18, -4.9, '枕头：没用过', 0), (.9, 2.35, -4.96, '标签：贴在东西上', 0)]


def r_insomnia(c, r):
    """20. The plague house: a name on every object, the machine stuck on one card, coffee for people who need none."""
    floor(c, lambda x, z: 'mud_bricks' if (x * 3 + z) % 5 == 0 else 'packed_mud'); walls.hang(c, 20)
    prop(c, -.55, 1, -4.05, 'vil_memory_machine', 2.35, 0); note(c, -.55, 2.45, -3.235, '奶牛', 1.3, color=BLACK, paper=0); c.click(-.55, 2, -3.4, 'mac_memory_machine', 1.3, 1.6)
    F.bed_simple(c, 2, 1, -5, 'south', 'white', 'cyan'); sit(c, 2.0, 1.62, -3.6, 'townsman_b', 100)
    F.table_round(c, 2, 1, -2, 'spruce', None, 16, 13); F.chair(c, 1, 1, -1, 'east', 'hide', 'spruce', None, 15)
    for i, (x, z) in enumerate(((2.3, -1.3), (2.62, -1.7), (2.2, -1.75), (2.7, -1.25), (2.5, -1.02))): cup(c, x, 1.82, z, i * 70)
    for i, (x, z) in enumerate(((1.45, -2.2), (1.62, -2.5), (1.2, -.4))): cup(c, x, 1, z, i * 110)
    prop(c, 2.5, 1.82, -1.5, 'coffee_pot', .3, 200); F._px(c, (-32, 0, -16, -17, 9, -2, 'spruce_planks'), at=(0, 1, 0)); prop(c, -1.52, 1.57, -.58, 'vil_clay_lamp', .45, 230); lights(c, (-2, 2, -1, 13), (1, 4, -4, 11))
    F.pot(c, -1.5, 1, -2.0, .55, True); F.pan(c, -1.93, 2.9, -1.5, .4, yaw=90); prop(c, 2.94, 2.6, -4.2, 'vil_clock_0', .85, 90); prop(c, 1.9, 4.2, -1.4, 'bird_cage_small', .7, 20, True)
    pole(c, (-1.8, 1.4, -2.85), (-1.92, 3.1, -2.6), .05); [pole(c, (-1.78, 1.0, -2.75), (-1.9 + k * .035, 1.55, -2.95 + k * .06), .05, 'hay_block') for k in range(6)]
    people.put(c, -1.05, 1, -2.35, 'visitacion', yaw=75, hand='{id:"minecraft:paper",count:1}')
    for x, y, z, t, a in LABELS: note(c, x, y, z, t, .5, a, color=BLACK)
    note(c, 1.98, 2.1, -3.4, '他', .65, 0, color=BLACK); note(c, -1.05, 1.95, -2.2, '我', .65, 345, color=BLACK); note(c, .5, 1.03, -2.1, '地', .75, 0, -90, color=BLACK)
    scatter(c, r, 9, lambda x, z, a: F._d(c, x, 1, z, 'white_terracotta', (.2, .012, .11), a)); stack(c, -1.5, 1.57, -.25, ('white_terracotta',) * 4, .3, .2, .03)       # labels still to come


def r_cages(c, r):
    """2. Forty cages, thirty-nine birds. She sleeps in the middle with wax in her ears."""
    floor(c, lambda x, z: 'packed_mud' if abs(x) == 2 or z in (-5, -1) else 'stripped_bamboo_block[axis=x]'); walls.hang(c, 2)
    n = 0; kinds, size = ('bird_cage_small', 'bird_cage_tall'), (.78, 1.08)
    def cage(x, y, z, k, a, hang=False): nonlocal n; prop(c, x, y, z, kinds[k], size[k], a, hang); n += 1
    for x, a in ((-1.55, 270), (2.55, 90)):
        for y in (1.93, 2.86): panel(c, (x - .43, y - .06, -4.95), (x + .43, y, -1.05), 'spruce_planks')
        for j, y in enumerate((1, 1.93, 2.86)):
            for i in range(4): cage(x, y, -4.45 + i * 1.0 + r.uniform(-.06, .06), int((i * 3 + (x > 0)) % 3 == 0 and j == 2), a + int(r.integers(-14, 15)))
    for x, y, z, k in ((-.55, 4.15, -3.6, 1), (.5, 4.15, -3.6, 0), (1.55, 4.15, -3.6, 1), (-.7, 4.15, -1.4, 0), (1.7, 4.15, -1.4, 1), (-.2, 6.3, -2.5, 0), (1.15, 6.3, -2.5, 1), (.5, 4.9, -2.5, 0), (-1.35, 5.2, -2.5, 0), (2.3, 5.35, -2.5, 0)):
        y > 4.5 and cord(c, x, z, y, 6.45); cage(x, y, z, k, int(r.integers(360)), True)
    for x, k in ((-.5, 0), (.5, 1), (1.5, 0)): cord(c, x, -4.6, 3.45, 4.5); cage(x, 3.45, -4.6, k, int(r.integers(360)), True)
    for x, k in ((-2.55, 0), (3.55, 1)): cage(x, 3.0, 1.6, k, 30, True)                                               # two on the porch
    F.straw_mat(c, 0, 1, -5, 'south', 'yellow'); F.table_round(c, 1, 1, -5, 'spruce', None, 13, 9); prop(c, 1.5, 1.58, -4.5, 'vil_wax', .5, 20); prop(c, .55, 2.15, -4.97, 'vil_clock_5', .7)
    F.table_round(c, 1, 1, -1, 'spruce', None, 14, 14); cage(1.5, 1.9, -.5, 0, 200); note(c, 1.5, 2.72, -.42, ('第四十只', '空的。它自己回来'), .3, 180)
    c.click(.5, 3, -2.5, 'mac_cages', 2.5, 1.5); people.put(c, -.45, 1, -2.0, 'townswoman_a', yaw=120, hand='{id:"minecraft:wheat_seeds",count:1}'); F.sack(c, -.55, 1, -.5, 'maize', .7, 10)
    scatter(c, r, 14, feather(c), -.8, 1.8, -3); scatter(c, r, 16, lambda x, z, a: F._d(c, x, 1, z, 'yellow_concrete', .035, a), -.8, 1.8, -3); lights(c, (0, 4, -3, 13), (0, 2, -2, 11), (0, 5, -4, 10))
    assert n == 40


YARN = ('red_wool', 'yellow_wool', 'cyan_wool', 'white_wool', 'purple_wool', 'orange_wool', 'light_blue_wool', 'magenta_wool')


def r_weaver(c, r):
    """18. One hammock for each of the three hundred, and one more."""
    floor(c, lambda x, z: 'red_terracotta' if abs(x) == 2 or z in (-5, -1) else 'granite' if (x + z) % 2 else 'polished_granite'); walls.hang(c, 18)
    prop(c, .5, 1, -4.35, 'vil_loom', 2.7); F.chair(c, 0, 1, -3, 'north', 'stool', 'spruce'); sit(c, .5, 1.5, -2.6, 'worker_woman', 180, hat=False)
    for i, s in enumerate(YARN): x, y = -1.8 + i * .6, 3.4 + (i % 3) * .08; panel(c, (x, y + .05, -1.5), (x + .18, 4.2, -1.32), s); panel(c, (x - .04, y, -1.52), (x + .22, y + .32, -1.3), s)
    for i, (z, s) in enumerate(((-4.4, 'red_concrete'), (-3.45, 'yellow_concrete'), (-1.75, 'cyan_concrete'))):
        F.pot(c, -1.45, 1, z, .8); F._d(c, -1.45, 1.72, z, s, (.62, .02, .62), 12); pole(c, (-1.45, 1.5, z), (-1.2 - i * .1, 2.35, z + .25), .05, 'stripped_oak_log'); F._d(c, -.95, 1, z + .3, s, (.22, .012, .16), i * 50)
    F.bench(c, 2, 1, -3, 'west', 3)
    for z, k in ((-1.6, 0), (-2.5, 2), (-3.4, 4)): stack(c, 2.5, 1.52, z, [YARN[(k + j) % 8] for j in range(5 - k // 2)], .72, .8, .13)
    for i, s in enumerate(('red_wool', 'yellow_wool', 'red_wool', 'cyan_wool', 'red_wool', 'white_wool', 'red_wool')): panel(c, (2.94, 2.35, -4.8 + i * .22), (2.98, 3.75, -4.58 + i * .22), s)
    pole(c, (2.9, 3.8, -4.9), (2.9, 3.8, -3.15), .07); [pole(c, (2.96, 2.35, -4.75 + i * .2), (2.96, 2.05 + (i % 2) * .06, -4.75 + i * .2), .03, 'white_wool') for i in range(8)]                    # fringe
    prop(c, -.75, 3.35, -4.97, 'vil_clock_1', .8); prop(c, 1.95, 3.3, -4.97, 'vil_herbs', 1.0); prop(c, -1.45, 1, -.6, 'vil_bedroll', 1.0, 80); prop(c, -1.2, 4.2, -3.6, 'bird_cage_small', .7, 40, True)
    note(c, -1.4, 1.95, -.03, ('第三百零一张', '给还没来的人'), .38, 180); lantern(c, 0, -3, 2); lights(c, (1, 3, -5, 9), (-1, 3, -2, 9))
    F._d(c, 1.6, 1, -.8, 'white_wool', .34, 20); F._d(c, 1.6, 1.34, -.8, 'red_wool', .22, 50); F._d(c, 1.15, 1, -.5, 'yellow_wool', .2, 10); pole(c, (.9, 1.02, -1.0), (1.5, 1.02, -1.4), .04, 'red_wool')
    F._d(c, 2.5, 1, -.55, 'spruce_planks', (.5, .75, .5)); prop(c, 2.5, 1.75, -.55, 'mango_basket', .4); cup(c, 2.35, 1.75, -.35)


def r_cradle(c, r):
    """3. The first child of the street. Checked for a pig's tail, twice."""
    floor(c, lambda x, z: 'mud_bricks' if (x + 2 * z) % 4 else 'packed_mud'); walls.hang(c, 3)
    cord(c, -.75, -2.5, 4.35, 6.45, .05); slung(c, -.75, 4.4, -2.5, 'vil_cradle', 2.1, 0, *CRADLE); c.click(-.75, 2, -2.5, 'mac_cradle', 1.2, .8)
    F.bed_simple(c, 1, 1, -5, 'south', 'white', 'orange', 'spruce', False); F.bed_simple(c, 2, 1, -5, 'south', 'white', 'orange', 'spruce', False); panel(c, (1, 1.2, -4.97), (3, 2.3, -4.85), 'spruce_planks'); sit(c, 1.3, 1.62, -3.35, 'townswoman_a', 62)
    for i, (s, w) in enumerate((('white_wool', .3), ('light_blue_wool', .26), ('pink_wool', .3), ('white_wool', .22), ('yellow_wool', .28), ('white_wool', .3))):
        x = -1.6 + i * .78; panel(c, (x, 3.72, -1.42), (x + w, 4.14, -1.38), s); i % 2 == 0 and panel(c, (x - .1, 3.98, -1.425), (x + w + .1, 4.12, -1.375), s)
    F.trunk(c, -2, 1, -5, 'east', items=['{Slot:4b,id:"minecraft:white_wool",count:3}', '{Slot:13b,id:"minecraft:pink_petals",count:2}', '{Slot:22b,id:"minecraft:honey_bottle",count:1}'])
    note(c, -1.4, 2.5, -4.96, ('猪尾巴：没有', '（摸过三回）', '全村签字'), .42, color=NAVY); stack(c, -1.5, 1.9, -4.5, ('white_wool', 'light_blue_wool', 'white_wool', 'pink_wool'), .6, .45, .08)
    F._d(c, -1.35, 1, -1.0, 'oak_planks', (.7, .42, .5), 8); item(c, -1.3, 1.44, -1.0, 'iron_axe', .5, 40); scatter(c, r, 14, shaving(c), -1.9, -.5, -1.7, -.3)
    F.water_jars(c, 2, 1, -1, 'west'); prop(c, .55, 2.75, -4.97, 'vil_clock_5', .95); prop(c, 2.2, 4.2, -3.6, 'bird_cage_small', .7, 40, True); prop(c, -1.94, 2.6, -4.1, 'vil_herbs', .8, 270)
    F.table_round(c, 0, 1, -5, 'spruce', None, 14, 12); prop(c, .3, 1.76, -4.55, 'vil_clay_lamp', .4, 200); cup(c, .72, 1.76, -4.4, 30); prop(c, .4, 1, -1.6, 'vil_linen_basket', .9, 70); lights(c, (0, 4, -4, 10), (1, 3, -2, 9), (0, 2, -5, 12))
    F._d(c, -.2, 1, -3.9, 'stripped_oak_log', (.3, .16, .12), 20); [F._d(c, -.2 + dx, 1, -3.9 + dz, 'stripped_oak_log', (.05, .12, .05), 20) for dx, dz in ((.1, .04), (-.1, -.04))]; F._d(c, -.03, 1.12, -3.84, 'stripped_oak_log', (.1, .14, .08), 20)      # a wooden horse, unfinished


def r_cards(c, r):
    """17. The game began when the birds were still loose. The loser fetches water; all three have been."""
    floor(c, lambda x, z: 'packed_mud' if (x * x + (z + 3) ** 2) > 5 else 'brown_mushroom_block'); walls.hang(c, 17)
    F.table_round(c, 0, 1, -3, 'spruce', None, 22, 14); T = 1.89
    prop(c, .5, T, -2.5, 'playing_cards', .52, 12); prop(c, .95, T, -2.75, 'dominoes', .3, 70); [F._d(c, .5 + .42 * math.cos(a), T, -2.5 + .42 * math.sin(a), 'gold_block', (.05, .02 + .015 * k, .05)) for k, a in enumerate((.4, 1.2, 2.7, 3.6, 4.1, 5.4))]
    F._glass_bottle(c, .12, T, -2.85, 'green', .5); cup(c, .2, T, -2.15, 20); cup(c, .9, T, -2.2, 100)
    F.chair(c, -1, 1, -3, 'east', 'hide', 'spruce'); F.chair(c, 1, 1, -3, 'west', 'hide', 'spruce'); F.chair(c, 0, 1, -4, 'south', 'hide', 'spruce'); F.chair(c, 0, 1, -2, 'north', 'hide', 'spruce', None, 35)
    sit(c, -.5, 1.54, -2.5, 'townsman_a', 270); sit(c, 1.5, 1.54, -2.5, 'townsman_b', 90); sit(c, .5, 1.54, -3.5, 'worker', 0, hand=False)
    item(c, .85, 1.02, -1.2, 'paper', .22, 30); note(c, .84, 1.05, -1.19, 'A', .5, 30, -90, '#b01c1c', 0); lantern(c, 0, -3, 3); lights(c, (2, 3, -1, 10), (-2, 3, -5, 10))
    note(c, 1.55, 2.2, -4.96, ('甲 正正正正正', '乙 正正正正正', '丙 正正正正正', '水：够喝到雨季'), .42, color='#f4ead0', paper=0x902A1C10 - (1 << 32)); F.water_jars(c, -2, 1, -5, 'south')
    for z in (-4.3, -3.6): F._px(c, (0, 0, 0, 7, 8, 7, 'spruce_planks'), (.8, 7.6, .8, 6.2, 8.1, 6.2, 'light_blue_concrete'), at=(2.4, 1, z))
    prop(c, -1.94, 2.45, -1.0, 'vil_clock_4', 1.25, 270); F.shelf(c, 2, 2, -1, 'west', (F.bottle(0x7a1c1c), F.bottle(0xb98a2c), F.bottle(0x7a1c1c)), 'spruce')
    c.animal(-1.35, 1, -1.35, 'cat', 40, '{variant:"minecraft:red",Sitting:1b}'); prop(c, 1.9, 4.2, -1.4, 'bird_cage_tall', 1.0, 0, True); prop(c, -1.2, 4.2, -3.6, 'vil_gourds', 1.2, 0, True); hat(c, -4.4, 2.9, 'hat_vueltiao')
    F._d(c, -1.5, 1, -3.3, 'barrel', .72, 20); prop(c, -1.5, 1.72, -3.3, 'accordion', .5, 70); [F._glass_bottle(c, 2.2 + i * .2, 1, -2.2 + (i % 2) * .2, 'green', .55) for i in range(4)]; scatter(c, r, 5, lambda x, z, a: F._d(c, x, 1, z, 'white_concrete', (.05, .02, .05), a))


def r_clocks(c, r):
    """4. He collects clocks. There was no room left for a bed, and no use for one."""
    floor(c, lambda x, z: 'dark_oak_planks' if (x + z) % 2 else 'spruce_planks'); walls.hang(c, 4)
    prop(c, .5, 2.05, -4.96, 'tower_clock_face', 1.9); K = lambda k: ('wall_clock', 'cuckoo_clock')[k - 6] if k > 5 else f'vil_clock_{k}'
    for x, y, k, s in ((-1.45, 3.05, 2, .95), (-1.5, 2.0, 0, .85), (2.45, 3.0, 5, .95), (2.45, 1.95, 1, .9), (-.95, 1.05, 3, .85), (1.95, 1.0, 4, 1.0)): prop(c, x, y, 0, K(k), s)
    for z, y, k, s in ((-4.45, 2.85, 7, .85), (-4.4, 1.9, 1, .8), (-3.55, 2.45, 6, 1.2), (-1.5, 2.9, 0, .85), (-1.45, 1.95, 5, .85), (-.6, 2.4, 4, 1.2), (-2.5, 3.1, 2, .7), (-2.5, 1.2, 3, .75)): prop(c, 0, y, z, K(k), s, 270)
    for z, y, k, s in ((-4.4, 2.35, 6, 1.3), (-3.6, 2.95, 3, .8), (-3.55, 1.95, 2, .85), (-1.5, 2.75, 7, .9), (-1.45, 1.7, 1, .8), (-.55, 2.5, 0, .8), (-2.5, 3.1, 5, .75)): prop(c, 0, y, z, K(k), s, 90)
    prop(c, -1.2, 2.3, 0, 'vil_clock_2', .8, 180); prop(c, 1.55, 2.2, 0, 'vil_clock_5', .8, 180)
    for i, (x, z) in enumerate(((1.9, -3.6), (-.8, -3.6), (.9, -1.4))): cord(c, x, z, 3.75, 4.2); prop(c, x, 3.78, z, f'vil_clock_{i}', .7, 0, True)
    F.rocking_chair(c, 0, 1, -3, 'south', 8); sit(c, .5, 1.55, -2.55, 'aureliano_babilonia', 8); F.rug(c, -1, -3, 1, -2, 1, 'wayuu', 'stripes')
    F.table_round(c, -1, 1, -5, 'dark_oak', None, 14, 11); prop(c, -.5, 1.7, -4.5, 'toy_bear_clock', .4, 20); F.table_round(c, 1, 1, -4, 'dark_oak', None, 14, 12); prop(c, 1.35, 1.77, -3.5, 'clock_dancing', .4, -20); item(c, 1.7, 1.78, -3.3, 'clock', .26, 20)
    F.trunk(c, 2, 1, -2, 'west', items=[f'{{Slot:{i * 2}b,id:"minecraft:clock",count:1}}' for i in range(9)]); prop(c, 2.45, 1.9, -1.5, 'oil_lamp', .5, 0); lights(c, (2, 2, -2, 13), (0, 4, -3, 12))
    note(c, .5, 1.12, -4.95, '都不准。平均起来是准的。', .4); note(c, -1.2, 1.35, -.03, ('没有床', '太响，用不上'), .36, 180); c.click(.5, 3, -4.6, 'mac_clocks_mixed', 2, 1.6)
    scatter(c, r, 14, lambda x, z, a: F._d(c, x, 1, z, 'gold_block' if a % 3 else 'waxed_copper_block', (.09, .02, .09), a)); F._d(c, -1.55, 1, -.55, 'spruce_planks', (.5, .3, .4), 10); [F._d(c, -1.65 + i * .1, 1.3, -.55 + (i % 2) * .1, 'waxed_copper_block', (.12, .03, .12), i * 30) for i in range(4)]


def r_seamstress(c, r):
    """16. By the founder's order everybody is the same size."""
    floor(c, lambda x, z: 'terracotta' if (x + z) % 2 else 'white_terracotta'); walls.hang(c, 16)
    prop(c, -1.25, 1, -4.2, 'vil_dress_form', 1.75, 25); prop(c, 1.5, 1, -4.45, 'sewing_machine', 1.35); F.chair(c, 1, 1, -3, 'north', 'ladder', 'spruce'); sit(c, 1.5, 1.54, -2.55, 'townswoman_a', 180)
    for x, t in ((0, ('white_wool', 'light_blue_wool', 'pink_wool')), (1, ('red_wool', 'yellow_wool', 'string')), (2, ('blue_wool', 'white_wool', 'green_wool'))): F.shelf(c, x, 3, -5, 'south', t, 'spruce')
    F.table(c, 2, 1, -2, 'west', 2, 1); panel(c, (2.05, 2.05, -2.9), (2.95, 2.07, -1.1), 'light_blue_wool'); panel(c, (2.2, 2.07, -2.5), (2.75, 2.085, -1.7), 'white_terracotta'); item(c, 2.4, 2.1, -1.3, 'shears', .42, 60)
    stack(c, 2.5, 2.07, -2.7, ('red_wool', 'yellow_wool'), .5, .3, .08); prop(c, 2.7, 2.07, -1.35, 'oil_lamp', .45); lights(c, (2, 3, -2, 12), (-1, 4, -4, 10))
    for i in range(5): x = -1.35 + i * .62; panel(c, (x - .02, 3.4, -1.43), (x + .3, 4.05, -1.37), 'white_wool'); panel(c, (x - .16, 3.86, -1.42), (x + .44, 4.02, -1.38), 'white_wool')
    F.mirror_wall(c, -2, 1, -1, 'east', 1, 8, 'spruce_planks', 26); prop(c, -1.94, 2.5, -3.7, 'vil_clock_2', .85, 270); note(c, 2.95, 2.75, -3.9, ('量体：不用', '一律同一尺码', '胖的人请吸气'), .42, 90, color=NAVY)
    prop(c, -1.45, 1, -2.4, 'vil_linen_basket', .95, 80); [panel(c, (-1.97, 3.2 - i * .02, -4.9 + i * .1), (-1.94, 3.75, -4.84 + i * .1), s) for i, s in enumerate(('red_wool', 'yellow_wool', 'light_blue_wool', 'green_wool', 'magenta_wool', 'orange_wool'))]
    scatter(c, r, 12, lambda x, z, a: F._d(c, x, 1, z, ('light_blue_wool', 'white_wool', 'red_wool', 'yellow_wool')[a % 4], (.1 + a % 5 * .04, .012, .1), a), -.8, 1.4, -3.6); prop(c, 1.9, 4.2, -3.6, 'bird_cage_small', .7, 40, True); prop(c, .1, 1, -4.6, 'vil_bedroll', .9, 0)
    for i in range(3): F._d(c, 2.3 + i * .22, 1, -.45, ('magenta_wool', 'yellow_wool', 'light_blue_wool')[i], (.16, 1.1 + i * .12, .16), i * 20)                              # bolts of cloth on end
    item(c, .9, 1.02, -1.4, 'iron_nugget', .1); prop(c, .55, 2.3, -4.97, 'vil_clock_3', .7)


def r_firstdead(c, r):
    """15. The best place in the village, at the end of the middle lane, kept for the first who dies. Swept every day. So far only a hen has used it."""
    floor(c, lambda x, z: 'smooth_quartz' if abs(x) < 2 and -5 < z < -1 else 'calcite'); walls.hang(c, 15)
    c.bed(0, 1, -4, 'north', 'white'); F._px(c, (-1, 0, -80, 17, 6, -46, 'smooth_quartz'), (-2, 5.6, -80, 18, 9.4, -47, 'white_wool'), (2, 9.4, -79, 14, 12.2, -71, 'white_wool'), at=(0, 1, 0))
    c.animal(.5, 1.6, -4.45, 'chicken', 20, '{variant:"minecraft:temperate",EggLayTime:999999}'); item(c, .82, 1.61, -3.7, 'egg', .26, 0)
    for x, z in ((-.65, -4.5), (1.65, -4.5), (-.65, -2.9), (1.65, -2.9)): F._d(c, x, 1, z, 'birch_planks', (.26, .9, .26)); F._d(c, x, 1.9, z, 'candle[candles=1,lit=false]', 1.0)
    F.bench(c, -2, 1, -3, 'east', 3, wood='birch'); F.bench(c, 2, 1, -3, 'west', 3, wood='birch'); F.table_round(c, 2, 1, -1, 'birch', 'white', 14, 13); [cup(c, 2.5 + .28 * math.cos(a), 1.86, -.5 + .28 * math.sin(a), a * 57) for a in np.arange(0, 6.2, 1.05)]; prop(c, 2.5, 1.86, -.5, 'coffee_pot', .28, 40)
    c.lectern(-2, 1, -1, 'east', '亡者名册', '守屋人', ['亡者名册\n\n第一位：\n\n\n（请用正楷）', '来过问价的：十一人。\n躺下试过的：三人。\n说“太早了”的：三人。', '今日照例扫过。\n没有灰，也没有人。\n\n母鸡又来了。\n它不算。'])
    note(c, .5, 2.56, -4.96, ('第一位请躺这里', '不急'), .68, paper=0, color='#6a6660')
    for x, k in ((-1.55, 'lily_of_the_valley'), (2.55, 'white_tulip')): F._d(c, x, 1, -4.5, 'birch_planks', (.4, .7, .4)); F._d(c, x, 1.7, -4.5, 'potted_' + k, 1.0)
    pole(c, (2.75, 1.0, -3.95), (2.9, 2.5, -4.05), .06, 'stripped_birch_log'); item(c, 2.82, 1.35, -3.96, 'iron_shovel', .7, 90, False); panel(c, (-1.97, 2.2, -4.3), (-1.94, 3.3, -4.16), 'black_wool'); panel(c, (-1.97, 2.2, -4.12), (-1.94, 3.1, -3.98), 'black_wool')
    prop(c, -1.94, 2.3, -1.3, 'vil_clock_4_six', 1.2, 270); prop(c, 1.9, 4.2, -1.4, 'bird_cage_tall', 1.0, 0, True); lantern(c, 0, -3, 1); lights(c, (0, 3, -5, 11), (0, 4, -1, 9))
    for x in (-.7, 1.45): panel(c, (x, 4.1, -3.62), (x + .3, 4.9, -3.58), 'white_wool')
    for i in range(7): F._d(c, .5 + .62 * math.cos(i * .9 + .3), 1.6 if i % 2 else 1.61, -3.55 + .3 * math.sin(i * 2.1), ('pink_petals[flower_amount=2]', 'white_tulip')[i % 2], .28, i * 50)                         # flowers changed every morning
    for x in (-1.2, 2.3): F._d(c, x, 1.52, -1.6, 'white_wool', (.35, .05, .35), 10)
    pole(c, (2.85, 1, -.12), (2.92, 2.3, -.1), .045); [pole(c, (2.8 + k * .03, 1, -.2 + k * .03), (2.86, 1.5, -.12), .05, 'hay_block') for k in range(4)]                                            # the broom


NUM = ('一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '十二', '十三', '十四', '十五', '十六', '十七', '十八', '十九', '二十')


def r_tuner(c, r):
    """5. The founder, listening. Twenty clocks for twenty houses, and since this morning they agree."""
    floor(c, lambda x, z: 'spruce_planks' if z % 2 else 'oak_planks'); walls.hang(c, 5)
    F.table(c, 0, 1, -4, 'south', 3, 1, 'dark_oak'); prop(c, -.35, 2.05, -3.5, 'vil_clock_open', 1.15, 8); prop(c, 1.55, 2.05, -3.5, 'music_box', .45, -20); prop(c, 1.2, 2.05, -3.25, 'magnifying_glass', .3, 30); prop(c, .2, 2.05, -3.65, 'oil_lamp', .5)
    for x, z, n, a in ((.55, -3.35, 'iron_nugget', 0), (.75, -3.6, 'gold_nugget', 40), (.95, -3.3, 'copper_nugget', 80), (.6, -3.7, 'shears', 130), (1.1, -3.65, 'stick', 20)): item(c, x, 2.06, z, n, .24, a)
    people.put(c, .55, 1, -2.35, 'jose_arcadio_young', yaw=165, hand=False); lights(c, (0, 3, -4, 13), (0, 5, -2, 11), (2, 3, -1, 9))
    for i in range(5): prop(c, -1.6 + i * 1.05, 3.1, 0, f'vil_clock_{(i * 2 + 1) % 6}_six', .85)
    for i, z in enumerate((-4.3, -3.4, -1.5, -.55)): prop(c, 0, 2.55 + .3 * (i % 2), z, f'vil_clock_{(i + 2) % 6}_six', .85, 270); prop(c, 0, 2.55 + .3 * ((i + 1) % 2), z, f'vil_clock_{(i + 4) % 6}_six', .85, 90)
    note(c, 1.75, 2.02, -4.96, ['  '.join(NUM[k] + '✓' for k in range(j, j + 5)) for j in range(0, 20, 5)], .28, color=NAVY); note(c, -1.0, 2.0, -4.96, ('整点：各敲各的', '半点：一起', '中午：全体，华尔兹'), .36, color=NAVY)
    F.trunk(c, -2, 1, -4, 'east', items=['{Slot:1b,id:"minecraft:clock",count:1}', '{Slot:3b,id:"minecraft:gold_nugget",count:12}', '{Slot:5b,id:"minecraft:iron_nugget",count:30}'])
    F.chair(c, 2, 1, -2, 'west', 'hide', 'spruce', None, 10); prop(c, 2.5, 1.55, -1.5, 'vil_wax', .5, 90); note(c, 2.95, 1.9, -1.5, '耳塞自备', .4, 90); c.click(.5, 2.4, -3.5, 'mac_clocks_tuned', 1.6, 1.4)
    for i, (x, z, s, a) in enumerate(((-1.4, -1.4, 'oak_planks', 20), (-1.2, -1.0, 'spruce_planks', 60), (1.8, -.6, 'oak_planks', 10))): F._d(c, x, 1 + (i % 2) * .06, z, s, (.7, .06, .2), a)
    prop(c, -.9, 4.2, -1.4, 'bird_cage_small', .7, 20, True); scatter(c, r, 12, shaving(c), -1, 1.6, -3.2, -1); F.tool_rack(c, -2, 1, -2, 'east', 1, ('iron_axe', 'brush', 'shears'), .45)
    F._d(c, 2.45, 1, -.55, 'barrel', .75, 20); prop(c, 2.45, 1.75, -.55, 'vil_clock_2_six', .6, 60); scatter(c, r, 8, lambda x, z, a: F._d(c, x, 1, z, 'gold_block', (.07, .02, .07), a), -.6, 1.4, -3, -1.4)


def r_pilar(c, r):
    """14. Pilar Ternera reads the cards. If she is wrong it costs nothing, if she is right it costs double."""
    floor(c, lambda x, z: 'packed_mud'); walls.hang(c, 14); F.rug(c, -2, -4, 2, -2, 1, 'wayuu', 'stripes')
    F.table_round(c, 0, 1, -3, 'spruce', 'red', 19, 13); prop(c, .5, 1.87, -2.45, 'playing_cards', .56, 180); prop(c, .86, 1.87, -2.7, 'candlestick', .3); cup(c, .14, 1.87, -2.7, 200)
    F.chair(c, 0, 1, -4, 'south', 'cane', 'spruce'); sit(c, .5, 1.54, -3.5, 'pilar_ternera', 0); F.chair(c, 0, 1, -2, 'north', 'hide', 'spruce', None, -25)
    F.straw_mat(c, -2, 1, -5, 'south', 'magenta'); F._d(c, -1.5, 1.06, -4.6, 'magenta_wool', (.7, .2, .35), 5); F._d(c, -1.55, 1.24, -4.55, 'yellow_wool', (.5, .16, .3), -12); F._d(c, -1.35, 1.1, -3.6, 'light_blue_wool', (.45, .16, .3), 25)
    for i, s in enumerate(('magenta_wool', 'orange_wool', 'light_blue_wool', 'red_wool', 'yellow_wool')): x, y = -1.9 + i, 2.9 + (i % 2) * .35; panel(c, (x, y, -4.62), (x + .85, 4.25, -4.58), s); panel(c, (x, y - .05, -4.63), (x + .85, y + .05, -4.57), 'red_wool' if s == 'yellow_wool' else 'yellow_wool')
    for z, h, n in ((-4.5, .85, 4), (-3.5, .5, 3)): F._d(c, 2.5, 1, z, 'spruce_planks', (.8, h, .8)); F._d(c, 2.5, 1 + h, z, f'candle[candles={n},lit=true]', 1.0)
    prop(c, 2.3, 1.5, -3.2, 'coffee_pot', .3, 60); lights(c, (2, 3, -5, 13), (0, 3, -3, 11), (-2, 3, -1, 9))
    for i in range(9): panel(c, (.02 + i * .11, 1.55 + (i % 3) * .1, -.09), (.05 + i * .11, 3.0, -.06), ('red_wool', 'yellow_wool', 'light_blue_wool')[i % 3])        # bead curtain
    prop(c, -1.94, 2.5, -4.0, 'vil_clock_3', .9, 270); F.mirror_wall(c, -2, 1, -1, 'east', 1, 12, 'gold_block', 18); prop(c, 1.9, 4.2, -1.4, 'bird_cage_tall', 1.0, 0, True); prop(c, -.8, 4.2, -1.4, 'vil_herbs', 1.0, 0, True)
    note(c, 2.95, 2.1, -3.8, ('算命', '不准不要钱', '准了加倍'), .46, 90, color=RED_); c.click(.5, 2, -2.5, 'mac_cards', 1, .7); F.sack(c, 2.45, 1, -.6, 'coffee', .9, 20); c.animal(1.5, 1, -1.35, 'cat', 130, '{variant:"minecraft:black",Sitting:1b}')
    scatter(c, r, 9, lambda x, z, a: item(c, x, 1.06, z, ('poppy', 'orange_tulip', 'paper')[a % 3], .24, a), -1.2, 1.8, -2.2); prop(c, -1.5, 1, -.7, 'bread_basket', .6, 40); hat(c, -1.5, 2.6, 'hat_straw', True, .7)


def r_children(c, r):
    """6. Seven of them, in three layers. Counted asleep: six."""
    floor(c, lambda x, z: 'packed_mud' if (x + z) % 3 else 'mud_bricks'); walls.hang(c, 6)
    for i, (x, y, z, k) in enumerate(((-.75, 1.05, -4.35, 0), (1.75, 1.15, -4.35, 1), (-.75, 2.2, -4.2, 2), (1.75, 2.3, -4.2, 3), (-.75, 3.35, -3.9, 1), (1.75, 3.4, -3.9, 2))): c.prop(x, y + .32, z, f'vil_hammock_child_{k}', .92, 180 if i % 2 else 0, extra='{view_range:.6f}')
    pole(c, (.5, 1, -4.4), (.5, 5.2, -4.1), .16); prop(c, 2.45, 1.5, -1.7, 'hammock_white', 2.4, 90); note(c, 2.95, 2.95, -1.7, '第七个', .45, 90)                                         # one post, one empty hammock
    for x in (-1.75, -1.3): pole(c, (x, 1, -3.2), (x, 4.1, -3.55), .06)
    for k in range(7): pole(c, (-1.78, 1.35 + k * .4, -3.24 - k * .045), (-1.27, 1.35 + k * .4, -3.24 - k * .045), .045)                                                                    # ladder
    for i in range(7): [F._d(c, -1.75, 1, -2.7 + i * .36 + d, ('brown_wool', 'red_wool', 'brown_wool', 'light_blue_wool')[i % 4], (.24, .06, .1), a) for d, a in ((0, 5), (.13, -4))]                # seven pairs of sandals
    F.shelf(c, -2, 2, -1, 'east', ('bowl', 'bowl', 'bowl'), 'spruce'); F.shelf(c, -2, 3, -1, 'east', ('bowl', 'bowl', 'bowl'), 'spruce'); note(c, -1.0, 2.05, -.03, ('应睡：七', '实睡：六', '剩下那个在喂鸡'), .4, 180); prop(c, 1.55, 2.0, 0, 'vil_clock_2', .85, 180)
    prop(c, .2, 1, -1.6, 'toy_monkey_drum', .42, 30); prop(c, 1.35, 1, -2.4, 'toy_ballerina', .4, 200); [F._d(c, x, y, z, s, .16, a) for x, y, z, s, a in ((.9, 1, -1.1, 'red_concrete', 20), (1.1, 1, -1.25, 'yellow_concrete', 50), (1.0, 1, -1.02, 'light_blue_concrete', 0), (.3, 1, -2.6, 'lime_concrete', 30), (1.0, 1.16, -1.12, 'yellow_concrete', 70))]
    F._d(c, 2.5, 1, -.45, 'spruce_planks', (.7, .55, .6)); prop(c, 2.5, 1.55, -.45, 'vil_clay_lamp', .42, 160); lights(c, (2, 2, -1, 13), (0, 4, -3, 11), (0, 5, -4, 9), (-1, 3, -5, 9)); prop(c, .5, 4.2, -1.4, 'bird_cage_small', .7, 40, True)
    c.animal(-.5, 1, -2.6, 'chicken', 60, '{variant:"minecraft:warm",Age:-2000000000,EggLayTime:999999}')
    c.prop(.55, 1, -1.75, 'vil_hopscotch', 1.1, 0, extra='{view_range:.5f}')
    for i in range(3): prop(c, -1.55 + i * .35, 1, -.45, 'chamberpot', .26, i * 60)


def r_carpenter(c, r):
    """13. Turns cages into clocks. The birds choose who stays."""
    floor(c, lambda x, z: 'oak_planks' if z % 2 else 'spruce_planks'); walls.hang(c, 13)
    F.workbench(c, -2, 1, -3, 'east', 3); people.put(c, -.35, 1, -2.7, 'townsman_a', yaw=90, hat=False, hand='{id:"minecraft:iron_axe",count:1}')
    F.table(c, 1, 1, -5, 'south', 2, 1); prop(c, 1.35, 2.05, -4.5, 'vil_cage_clock', .85, -8); prop(c, 2.35, 2.05, -4.45, 'vil_cage_clock', .85, 14); panel(c, (1, 3.2, -4.98), (3, 3.26, -4.5), 'spruce_planks'); prop(c, 1.45, 3.26, -4.7, 'vil_cage_clock', .8); prop(c, 2.45, 3.26, 0, 'vil_clock_0', .7)
    for y, a in ((1, 8), (1.72, -10), (2.44, 20)): prop(c, 2.45, y, -.6, 'bird_cage_small', .8, 90 + a)
    for i in range(5): pole(c, (2.85 - i * .1, 1.0, -3.85 + i * .12), (2.93, 3.75 - i * .15, -3.7 + i * .14), (.22, .05), ('spruce_planks', 'oak_planks', 'birch_planks')[i % 3])
    pole(c, (1.0, 1.5, -2.9), (2.3, 1.5, -2.1), .3, 'oak_log')                                                                                                                                      # a log on the saw horse
    for p, q in (((1.25, 1, -3.0), (1.25, 1.4, -2.6)), ((1.25, 1, -2.4), (1.25, 1.4, -2.85)), ((2.05, 1, -2.5), (2.05, 1.4, -2.1)), ((2.05, 1, -1.9), (2.05, 1.4, -2.35))): pole(c, p, q, .1)
    pole(c, (1.35, 1.68, -2.95), (1.9, 1.74, -2.05), (.02, .16), 'smooth_stone'); scatter(c, r, 22, shaving(c)); note(c, .52, 2.2, -4.96, ('鸟换钟', '一只换一台', '走不走，鸟说了算'), .44); prop(c, .45, 3.1, 0, 'vil_clock_5', .85)
    lantern(c, 0, -3, 2); lights(c, (-2, 3, -4, 11), (2, 3, -2, 10)); c.emit(.4, 2.0, -2.4, 'white_ash', (.8, .5, .8), 0, 1, 12, 14); F._d(c, .0, 1, -4.5, 'cauldron', .42); F._d(c, 0, 1.3, -4.5, 'honey_block', (.3, .04, .3)); prop(c, -.9, 4.2, -1.4, 'bird_cage_tall', 1.0, 0, True)
    for i in range(6): F._d(c, -1.75 + (i % 3) * .22, 1 + (i // 3) * .1, -.5, ('birch_planks', 'oak_planks')[i % 2], (.18, .09, .7), i * 2 - 5)                                                                           # sawn boards


def r_fisherman(c, r):
    """7. The river comes in with him: net, trap, sand, and one of the white stones to sit on."""
    floor(c, lambda x, z: 'smooth_sandstone' if (x * x + (z + 2) ** 2) < 5 else 'gravel' if (x + z) % 3 == 0 else 'packed_mud'); walls.hang(c, 7)
    c.prop(-.98, 2.72, -2.58, 'vil_net_drape', 2, 0, extra='{view_range:.7f}'); prop(c, 2.3, 1, -4.35, 'vil_fish_trap', 1.35, 100)
    c.prop(1.35, 1.26, -2.2, 'vil_egg', (.5, .3, .42), 20, extra='{view_range:.6f}')
    sit(c, 1.35, 1.58, -2.2, 'townsman_b', 70, hand='{id:"minecraft:string",count:1}')
    for x, z, a in ((1.25, -1.4, 0), (2.35, -1.4, 4)): prop(c, x, 4.2, z, 'fish_string', 1.05, a, True)
    F.table(c, -1, 1, -1, 'north', 2, 1); item(c, -1.35, 2.07, -.5, 'cod', .5, 60); item(c, -.9, 2.07, -.45, 'salmon', .5, 110); item(c, -1.7, 2.07, -.6, 'iron_sword', .4, 20); F._d(c, -.4, 2.05, -.55, 'flower_pot', .5); prop(c, -.55, 2.05, -.4, 'vil_clay_lamp', .42, 150)
    F._px(c, (0, 0, 0, 9, 9, 9, 'spruce_planks'), (1, 8.6, 1, 8, 9.2, 8, 'light_blue_concrete'), at=(-1.8, 1, -2.4)); item(c, -1.5, 1.62, -2.1, 'tropical_fish', .32, 20)
    for x0, x1, z0, z1 in ((2.8, 2.9, -.15, -.6), (2.6, 2.85, -.12, -.85)): pole(c, (x0, 1, z0), (x1, 3.9, z1), .07); F._d(c, x0 - .02, 1, z0 - .05, 'oak_planks', (.06, .7, .22))                                             # oars
    note(c, 1.0, 1.66, -4.96, ('跑掉的那条', '（原大）'), .62, color=NAVY); note(c, 1.5, 2.15, -.03, ('鱼：今天的', '价：昨天的'), .42, 180, color=NAVY); prop(c, 2.45, 3.1, 0, 'vil_clock_2', .85, 180); lights(c, (-1, 3, -1, 13), (1, 4, -4, 11), (0, 3, -2, 9)); F.pot(c, .1, 1, -4.5, .5); hat(c, -4.4, 2.6, 'hat_straw'); prop(c, 2.3, 4.2, -3.6, 'bird_cage_small', .7, 0, True)
    scatter(c, r, 12, lambda x, z, a: F._d(c, x, 1, z, ('white_concrete', 'smooth_quartz', 'pink_terracotta')[a % 3], (.07, .025, .05), a))
    F._d(c, 2.45, 1, -3.1, 'barrel', .8, 12); item(c, 2.45, 1.82, -3.1, 'cod', .4, 200); item(c, 2.5, 1.84, -3.0, 'cod', .4, 150)


def r_flying(c, r):
    """12. The gypsies' carpet flew. His sleeping mat has eleven attempts behind it, all of them landings."""
    floor(c, lambda x, z: 'packed_mud' if abs(x) == 2 or z in (-5, -1) else 'hay_block'); walls.hang(c, 12)
    cord(c, .5, -2.5, 5.05, 6.45, .06); slung(c, .5, 5.1, -2.5, 'vil_flying_mat', 3.1, -14, *MAT); sit(c, .5, 3.1, -2.45, 'townsman_b', -14)
    note(c, .5, 2.35, -4.96, ('试飞记录', '正 正 一', '起飞：未', '降落：十一次，全成功'), .46, color=NAVY); note(c, -1.4, 3.0, -4.96, ('图三：', '尾巴用扫帚'), .38); note(c, 2.4, 3.1, -4.96, ('图四：', '再也不用猫'), .38)
    for x, y, z, a, s in ((-1.5, 1, -4.4, 20, (.85, .5, .7)), (-1.45, 1, -3.6, 70, (.85, .5, .7)), (2.4, 1, -4.45, 45, (.85, .5, .7)), (-1.35, 1.5, -4.1, 40, (.8, .45, .7)), (2.35, 1, -3.3, 10, (.7, .4, .9))): F._d(c, x, y, z, 'hay_block', s, a)
    for x, z, a in ((1.8, -1.2, 30), (2.2, -1.6, 100)): F._d(c, x, 1.1, z, 'spruce_planks', (.8, .06, .5), a)
    pole(c, (1.6, 1.05, -.9), (2.4, 1.05, -1.7), .07); pole(c, (2.5, 1, -.8), (2.2, 1.7, -1.3), .07); note(c, 2.95, 1.9, -.9, '这曾是桌子', .4, 90); scatter(c, r, 18, feather(c))
    prop(c, -1.94, 2.9, -1.5, 'vil_clock_1', .85, 270); F.shelf(c, 2, 2, -5, 'south', ('feather', 'feather', 'string'), 'spruce'); prop(c, -1.2, 4.2, -1.4, 'vil_herbs', .8, 10, True); F.table_low(c, -2, 1, -1, 'east', 1, 'spruce'); prop(c, -1.5, 1.57, -.5, 'vil_clay_lamp', .42, 250); lights(c, (-2, 2, -1, 13), (0, 2, -4, 11), (2, 4, -2, 10)); F._d(c, -1.2, 1.57, -.7, 'white_wool', (.22, .1, .16), 20)
    c.animal(1.9, 1.4, -3.3, 'chicken', 120, '{variant:"minecraft:temperate",EggLayTime:999999}')
    note(c, -1.93, 1.72, -.85, ('第七次', '（墙先动的）'), .34, 270)
    for i, (x, s) in enumerate(((-1.75, 'red_wool'), (-1.55, 'white_wool'))): panel(c, (x, 2.2, -.06), (x + .16, 2.9 - i * .2, -.03), s)                                                                    # bandages
    prop(c, 1.55, 1.95, 0, 'cuckoo_clock', .8, 180); F._d(c, -1.55, 1.57, -.25, 'honey_block', (.12, .16, .12)); prop(c, 1.7, 1, -.45, 'umbrella_closed', .9, 60)


def dent(c):
    """The ninth landing went through the roof."""
    for p in ((1, 5, -1), (2, 5, -1), (1, 6, -2), (2, 6, -2)): c.set(*p, AIR)
    for i, (x, z, a, b) in enumerate(((1.05, -1.0, .35, -.5), (1.5, -.75, .15, -.7), (2.0, -.95, -.2, -.55), (2.45, -1.1, -.45, -.4), (2.95, -1.3, -.5, -.3), (.95, -1.7, .5, -.2))): pole(c, (x, 5.35 + (z + 1.2) * .5, z), (x + a, 5.0 + b, z - .35), .07, ('spruce_planks', 'stripped_bamboo_block')[i % 2])
    for i in range(9): x = 1.0 + i * .24; pole(c, (x, 5.45, -.9 - i % 2 * .1), (x + .06 * (i % 3 - 1), 4.75 - i % 3 * .16, -1.0), .05, 'hay_block')
    note(c, 2.35, 3.35, -.03, ('第九次降落', '从上面进来的'), .4, 180)


def r_expedition(c, r):
    """11. Back from the expedition that found the sea on every side. He has painted it the way it was: on every side, grey, and dirty."""
    floor(c, lambda x, z: 'smooth_sandstone' if (x, z) in ((0, -3), (0, -2), (1, -3), (-1, -3), (0, -4), (0, -1), (1, -2), (-1, -2)) else 'sand' if (x * 2 + z) % 3 else 'gravel')
    walls.hang(c, 11)
    c.painting(0, 2, -5, 'south', 'macondo:flat_earth_orange'); c.item_display(2.05, 2.65, -4.93, 'minecraft:paper', .8, 0, 90, 'fixed', '{"minecraft:item_model":"macondo:vil_map_crossed"}', '{view_range:.6f}')
    F.table(c, 1, 1, -4, 'south', 2, 1); prop(c, 1.45, 2.05, -3.5, 'sextant', .6, 10); prop(c, 2.25, 2.05, -3.45, 'compass_box', .45, -20); F._d(c, .95, 2.05, -3.3, 'bone_block', (.12, .1, .3), 30); prop(c, 2.65, 2.05, -3.75, 'oil_lamp', .5)
    F.chair(c, 1, 1, -3, 'north', 'hide', 'spruce', None, 30); prop(c, 1.55, 1, -.55, 'vil_boots', .62, 200); F.cot(c, -2, 1, -5, 'south'); people.put(c, -.2, 1, -3.1, 'worker', yaw=200, hand='{id:"minecraft:brush",count:1}')
    F._px(c, (0, 0, 0, 5, 5, 5, 'gray_concrete'), (6, 0, 3, 11, 5, 8, 'white_concrete'), (0, 0, 7, 5, 5, 12, 'light_gray_concrete'), at=(-.95, 1, -4.9)); F._d(c, -.8, 1.3, -4.75, 'stripped_oak_log', (.04, .3, .04))                 # paint pots
    prop(c, -1.4, 1, -1.35, 'macaw_perch', 1.7, 300); F._d(c, 2.45, 1, -1.5, 'dark_oak_planks', (.5, 1.5, .25), 12); F._d(c, 2.45, 1.5, -1.38, 'mossy_cobblestone', (.3, .3, .06), 12); F._d(c, 2.4, 2.5, -1.5, 'potted_blue_orchid', .9)     # a piece of the galleon
    note(c, 2.95, 2.75, -1.45, ('西班牙大船一块', '里面全是花'), .38, 90); note(c, -1.93, 2.9, -3.9, ('四面都是水', '量过。湿的。'), .5, 270); note(c, 2.2, 2.0, -.03, ('这面没画完', '灰的用光了'), .4, 180); prop(c, 1.55, 2.2, 0, 'vil_clock_2', .9, 180); lights(c, (2, 3, -4, 13), (-1, 3, -2, 11)); prop(c, -.9, 4.2, -1.4, 'vil_bedroll', .9, 30, True)
    item(c, -1.6, 1.62, -3.5, 'nautilus_shell', .3, 30); F._d(c, 2.5, 1, -4.5, 'barrel', .75); item(c, 2.5, 1.77, -4.5, 'book', .4, 20); [F._d(c, 2.2 + (i % 3) * .16, 1, -2.4 + i * .1, ('blue_orchid', 'allium')[i % 2], .5, i * 40) for i in range(4)]
    scatter(c, r, 7, lambda x, z, a: F._d(c, x, 1, z, ('gray_concrete', 'white_concrete')[a % 2], (.1, .012, .08), a), -1, .4, -4.4, -2.4); hat(c, -.7, 2.5, 'hat_straw', False)


def r_cock(c, r):
    """8. Fighting cocks are forbidden in the whole village. There is none in here. That is laundry."""
    floor(c, lambda x, z: 'coarse_dirt' if x * x + (z + 3) ** 2 <= 2 else 'packed_mud'); walls.hang(c, 8)
    for k in range(20): a = k * math.pi / 10; F._d(c, .5 + 1.75 * math.cos(a), 1, -2.5 + 1.75 * math.sin(a), 'white_concrete', (.3, .012, .06), math.degrees(a) + 90)              # chalk ring
    F.rug(c, -1, -3, 1, -2, 1, 'wayuu', 'hide'); prop(c, -1.35, 1, -4.35, 'vil_rooster_basket', 1.0, 35); F.table(c, 2, 1, -4, 'west', 2, 1); people.put(c, .75, 1, -3.95, 'townsman_a', yaw=5)
    prop(c, 1.9, 1, -.75, 'cockpit_scale', 1.75, 200); c.prop(1.9, 1.76, -.8, 'vil_sheet_over', 1.18, 180, extra='{view_range:.6f}'); note(c, 1.62, 2.0, -1.38, '衣架', .5, 180, color=BLACK)
    F.cot(c, -2, 1, -3, 'south'); prop(c, -1.4, 1, -1.7, 'rooster_fighting', .55, 300); prop(c, 2.45, 2.05, -3.3, 'hat_vueltiao', .5, 90); item(c, 2.35, 2.07, -2.75, 'iron_nugget', .22, 0); item(c, 2.6, 2.07, -2.65, 'iron_nugget', .22, 60)
    F._glass_bottle(c, 2.7, 2.05, -3.75, 'green', .5); prop(c, 2.5, 2.05, -2.35, 'money_bundle', .3, 40); prop(c, 2.3, 2.05, -3.75, 'vil_clay_lamp', .42, 30); lights(c, (2, 3, -4, 13), (-1, 3, -4, 10), (0, 4, -2, 10))
    note(c, .2, 2.6, -4.96, ('全村禁养斗鸡', '本户带头遵守'), .55, color=RED_); note(c, 2.2, 2.0, -4.96, '刚刷过，别摸', .38); prop(c, -1.2, 2.7, 0, 'vil_clock_0', .85); prop(c, -1.94, 2.4, -.9, 'cuckoo_clock', .85, 270); scatter(c, r, 14, feather(c), -1.4, 1.6, -3.6, -1)
    F._px(c, (0, 0, 0, 30, 1.2, 5, 'spruce_planks'), (2, -6, 1, 4, 0, 4, 'stripped_spruce_log'), (26, -6, 1, 28, 0, 4, 'stripped_spruce_log'), at=(-.6, 1.4, -4.9)); prop(c, -.7, 4.2, -1.4, 'bird_cage_small', .7, 10, True); note(c, -.7, 3.4, -1.2, '这才是我的鸟', .4)
    F._d(c, -1.55, 1, -.55, 'flower_pot', .9); F.sack(c, -.95, 1, -.5, 'maize', .7, 20); scatter(c, r, 14, lambda x, z, a: F._d(c, x, 1, z, 'yellow_concrete', .04, a), -1.5, -.4, -1.4, -.3)
    for i in range(3): F._d(c, .1 + i * .35, 1, -4.1, 'spruce_planks', (.28, .3 + i % 2 * .1, .28), i * 15)                                                                                                 # stools for nobody in particular
    hat(c, -4.3, 2.5, 'hat_panama', False); prop(c, 2.55, 1, -4.6, 'mango_basket', .5)


def r_wax(c, r):
    """10. Three hundred people, some thousands of birds, one woman who sells ear plugs."""
    floor(c, lambda x, z: 'honeycomb_block' if (x + z) % 2 == 0 and abs(x) < 2 and -5 < z < -1 else 'yellow_terracotta'); walls.hang(c, 10)
    prop(c, -1.0, 1, -4.45, 'vil_candles', 1.9); F.counter(c, 1, 1, -3, 'south', 2, 'spruce'); prop(c, 1.55, 2.12, -2.5, 'vil_wax', .9, 0); prop(c, 2.55, 2.12, -2.5, 'candlestick', .34); people.put(c, 1.5, 1, -3.75, 'townswoman_b', yaw=0, hat=False)
    c.set(2, 1, -5, S('beehive', facing='south', honey_level=5)); c.set(2, 2, -5, S('bee_nest', facing='south', honey_level=5)); c.set(1, 1, -5, S('beehive', facing='south', honey_level=0)); F._d(c, 1.5, 2, -4.5, 'honey_block', .5, 15)
    for x, z, n in ((-1.6, -2.6, 4), (-1.35, -2.0, 3), (-1.7, -1.4, 4)): F._d(c, x, 1, z, 'spruce_planks', (.45, .3 + n * .08, .45), z * 40); F._d(c, x, 1.3 + n * .08, z, f'candle[candles={n},lit=true]', 1.0)
    F.shelf(c, 0, 3, -5, 'south', ('honeycomb', 'honey_bottle', 'honeycomb'), 'spruce'); F.shelf(c, 1, 3, -5, 'south', ('honey_bottle', 'honey_bottle', 'honeycomb'), 'spruce')
    note(c, 2.95, 2.35, -1.3, ('耳塞一副', '说话请写字', '（我也戴着）'), .46, 90, color='#6a4008'); note(c, .3, 2.28, -4.96, '赊账：全村', .44); prop(c, 1.55, 2.0, 0, 'vil_clock_1', .85, 180); prop(c, -1.94, 2.6, -4.2, 'vil_clock_3', .8, 270)
    for x, z in ((-1.5, -1.4), (.0, -1.4), (1.6, -1.4), (-.4, -3.6)): [panel(c, (x + i * .13, 3.55 - (i % 2) * .08, z - .04), (x + .07 + i * .13, 4.1, z + .03), 'honeycomb_block') for i in range(4)]
    lights(c, (-2, 3, -2, 13), (1, 4, -4, 11), (0, 3, -2, 10)); prop(c, 2.2, 4.2, -3.6, 'bird_cage_small', .7, 30, True)
    F.pot(c, .2, 1, -4.6, .6); F._d(c, .2, 1.55, -4.6, 'honey_block', (.44, .03, .44)); [F._d(c, 1.15 + (i % 4) * .22, 2.12, -2.85 + (i // 4) * .16, 'honeycomb_block', (.06, .09, .06)) for i in range(8)]                              # plugs in rows, two by two
    F.bench(c, 2, 1, -2, 'west', 2, wood='birch'); scatter(c, r, 8, lambda x, z, a: F._d(c, x, 1, z, 'honeycomb_block', (.08, .02, .08), a))


def r_letters(c, r):
    """9. The last house before the swamp. She writes everybody's letters. There is no post yet; it is only a matter of somebody finding the road."""
    floor(c, lambda x, z: 'spruce_planks' if x % 2 else 'dark_oak_planks'); walls.hang(c, 9)
    F.desk(c, 0, 1, -5, 'south', 'spruce', (), 3); prop(c, .45, 2.05, -4.5, 'vil_letters', 1.2, 0); prop(c, 1.55, 2.05, -4.6, 'oil_lamp', .5); F.chair(c, 0, 1, -4, 'north', 'ladder', 'spruce'); sit(c, .5, 1.54, -3.45, 'rebeca', 180)
    lights(c, (1, 3, -5, 13), (0, 4, -2, 11))
    for i, m in enumerate(('一月', '二月', '三月', '四月', '五月', '六月')):
        z, y = -4.5 + (i % 3) * 1.0 + (i % 3 == 2) * .9, 2.02 + (i // 3) * .85; panel(c, (2.45, y - .05, z - .42), (2.98, y, z + .42), 'spruce_planks'); note(c, 2.44, y - .16, z, m, .34, 90)
        for j in range(2 + i // 2): F._d(c, 2.72, y + j * .07, z, ('white_wool', 'white_terracotta', 'smooth_sandstone')[(i + j) % 3], (.42 - j % 2 * .03, .06, .6), 90 + (i * 13 + j * 29) % 11 - 5)
    F._d(c, 2.5, 1, -.7, 'barrel', .8); prop(c, 2.5, 1.8, -.7, 'coffee_pot', .3, 60); prop(c, -1.4, 1, -.7, 'suitcase', .8, 150); note(c, -1.35, 1.95, -.03, ('随时可以走', '只差一条路'), .42, 180); F.trunk(c, -2, 1, -4, 'east', items=[f'{{Slot:{i}b,id:"minecraft:paper",count:{9 + i * 5}}}' for i in range(12)])
    prop(c, -1.94, 2.4, -3.8, 'vil_clock_0', .9, 270); note(c, -1.3, 2.4, -4.96, ('代写书信', '邮路：待发现', '邮票：可以先画'), .44, color=NAVY); note(c, 1.75, 2.75, -4.96, ('收信人：', '海那边，谁都行'), .4); prop(c, 1.6, 4.2, -1.4, 'bird_cage_small', .7, 0, True)
    scatter(c, r, 12, lambda x, z, a: F._d(c, x, 1, z, ('white_wool', 'white_terracotta')[a % 2], (.24, .012, .17) if a % 3 else (.13, .11, .13), a), -1.2, 1.7, -3.0); F.plant(c, -2, 1, -5, 'fern', 1.5); hat(c, -1.3, 2.4, 'hat_ribbon_straw', False); F.bench(c, -2, 1, -2, 'east', 2)
    for i in range(5): F._d(c, -1.55, 1.52 + i * .05, -1.6, ('white_terracotta', 'white_wool')[i % 2], (.34, .045, .26), i * 7)
    c.prop(.45, 3.2, -4.955, 'vil_stamps', .72, 0, 90, extra='{view_range:.5f}')                 # stamps, drawn in advance


def r_armour(c, r):
    """19. The guest who was here before everybody. They laid a place for him; it would have been rude not to."""
    floor(c, lambda x, z: 'packed_mud' if (x * 2 + z) % 3 else 'coarse_dirt'); walls.hang(c, 19)
    F._d(c, .5, 1, -4.45, 'stripped_oak_log[axis=x]', (1.5, .3, .8)); prop(c, .5, 1.3, -4.4, 'vil_armour', 2.05, 0); c.click(.5, 1.3, -4.4, 'mac_armour', 1.2, 2.2)
    F.table(c, 0, 1, -3, 'south', 3, 1); prop(c, .5, 2.05, -2.55, 'plate_setting', .75, 180); prop(c, -.45, 2.05, -2.5, 'vil_locket', .5, 15); prop(c, 1.5, 2.05, -2.6, 'vil_clay_lamp', .5, 20); F._glass_bottle(c, 1.2, 2.05, -2.35, 'green', .5); prop(c, .95, 2.05, -2.8, 'bread_basket', .42, 20)
    c.click(-.45, 2.05, -2.5, 'mac_locket', .6, .4); lights(c, (1, 3, -3, 13), (0, 4, -5, 11), (-2, 3, -1, 9)); F.chair(c, 1, 1, -2, 'north', 'hide', 'spruce', None, 20); F.chair(c, -1, 1, -2, 'north', 'hide', 'spruce', None, -15)
    prop(c, -1.4, 1, -4.4, 'magnet_ingots', 1.0, 30); F.field_tools(c, 2, 1, -4, 'west', 2); F._d(c, 2.4, 1, -4.5, 'coarse_dirt', (.9, .25, .8), 20); F._d(c, 2.45, 1.2, -4.6, 'rooted_dirt', (.6, .25, .5), 50); [F._d(c, 2.2 + i * .15, 1, -3.7 + i * .1, 'raw_iron_block', .1 + i % 2 * .05, i * 40) for i in range(4)]
    note(c, .5, 3.6, -4.96, ('此人先到', '姓名不详'), .5); note(c, -1.4, 2.5, -4.96, ('问过三次', '不答'), .44); note(c, 2.1, 2.4, -4.96, ('锈：洗不掉', '头发：没掉'), .42); prop(c, -1.94, 2.45, -1.1, 'vil_clock_4', 1.25, 270); prop(c, 2.93, 2.4, -1.2, 'vil_clock_1', .85, 90)
    F._px(c, (0, 0, 0, 14, 8, 12, 'spruce_planks'), (1, 7.6, 1, 13, 8.4, 11, 'coarse_dirt'), at=(-1.85, 1, -1.0)); item(c, -1.45, 1.55, -.65, 'iron_nugget', .3, 0); prop(c, 1.9, 4.2, -1.4, 'bird_cage_small', .7, 0, True); prop(c, -.6, 4.2, -1.4, 'vil_gourds', 1.2, 0, True); F.sack(c, 2.5, 1, -.6, 'closed', .9, 20)
    for x, z in ((-.35, -4.75), (1.35, -4.75)): F._d(c, x, 1, z, 'spruce_planks', (.3, .5, .3)); F._d(c, x, 1.5, z, 'candle[candles=2,lit=true]', .9)
    scatter(c, r, 14, lambda x, z, a: F._d(c, x, 1, z, ('raw_iron_block', 'coarse_dirt', 'waxed_exposed_copper')[a % 3], (.08, .04, .06), a)); panel(c, (-1.98, 1.0, -3.3), (-1.9, 1.35, -3.1), 'raw_iron_block')
    for i in range(3): item(c, -1.93, 2.2 + i * .5, -4.7 + i * .35, ('iron_nugget', 'iron_shovel', 'shears')[i], .4, 270, False)                                                                 # still stuck to the wall where the magnets passed


# number: (furnish, door wood, door open, curtains, what stands on the window sills, lines of the board beside the door)
LIVES = {1: (r_sweets, 'cherry', True, 'pink_wool', ('flower_pot', 'potted_pink_tulip'), ('一号', '糖动物', '配方：偷看的')), 2: (r_cages, 'spruce', True, None, (), ('二号', '四十只笼子', '三十九只鸟')),
         3: (r_cradle, 'oak', True, 'white_wool', ('potted_azure_bluet', 'candle[candles=2,lit=false]'), ('三号', '小声', '刚睡着')), 4: (r_clocks, 'dark_oak', False, 'gray_wool', (), ('四号', '收钟', '好坏不论')),
         5: (r_tuner, 'spruce', True, 'orange_wool', ('candle[candles=1,lit=false]', 'flower_pot'), ('五号', '校钟', '以我为准')), 6: (r_children, 'bamboo', True, 'yellow_wool', ('potted_dandelion', 'flower_pot'), ('六号', '七个孩子', '进门别踩')),
         7: (r_fisherman, 'spruce', True, 'light_blue_wool', ('flower_pot', 'candle[candles=2,lit=false]'), ('七号', '鱼', '在河里 自取')), 8: (r_cock, 'spruce', False, 'brown_wool', ('flower_pot', 'potted_cactus'), ('八号', '本户不养斗鸡', '不用进来看')),
         9: (r_letters, 'dark_oak', True, 'green_wool', ('potted_fern', 'candle[candles=1,lit=false]'), ('九号', '代写书信', '暂不能寄')), 10: (r_wax, 'birch', True, 'yellow_wool', ('candle[candles=4,lit=true]', 'candle[candles=3,lit=true]'), ('十号', '蜂蜡耳塞', '敲门没用')),
         11: (r_expedition, 'acacia', True, 'white_wool', ('potted_blue_orchid', 'potted_allium'), ('十一号', '去过海边', '不好看')), 12: (r_flying, 'bamboo', False, 'white_wool', ('flower_pot', 'potted_bamboo'), ('十二号', '试飞中', '小心头顶')),
         13: (r_carpenter, 'oak', True, None, ('flower_pot', 'candle[candles=2,lit=false]'), ('十三号', '木匠', '鸟笼改钟')), 14: (r_pilar, 'mangrove', True, 'magenta_wool', ('candle[candles=3,lit=true]', 'potted_red_tulip'), ('十四号', '算命', '你会进来的')),
         15: (r_firstdead, 'pale_oak', True, 'white_wool', ('potted_white_tulip', 'potted_lily_of_the_valley'), ('十五号', '留给第一位', '暂无')), 16: (r_seamstress, 'warped', True, 'light_blue_wool', ('potted_cornflower', 'flower_pot'), ('十六号', '裁缝', '尺码：一个')),
         17: (r_cards, 'spruce', True, None, ('candle[candles=1,lit=false]', 'flower_pot'), ('十七号', '牌友差一位', '缺了两年')), 18: (r_weaver, 'jungle', True, 'red_wool', ('flower_pot', 'potted_orange_tulip'), ('十八号', '吊床', '每人一张')),
         19: (r_armour, 'acacia', True, 'light_gray_wool', ('potted_fern', 'flower_pot'), ('十九号', '客人在家', '不用敲门')), 20: (r_insomnia, 'spruce', True, 'cyan_wool', ('candle[candles=2,lit=true]', 'flower_pot'), ('二十号', '房子', '（里面住人）'))}


def trim(c, r, cloth, sills, wood='spruce_planks'):
    """What every room shares: frames and sills at the openings, a curtain, wall plates under the roof, canes between the rafters."""
    for s, x in ((1, -2), (-1, 3)):                                            # side windows
        q = lambda d: (min(x, x + s * d), max(x, x + s * d)); (a, b), (e, f) = q(.06), q(.24)
        for z in (-3.08, -2.02): panel(c, (a, 1.98, z), (b, 3.06, z + .1), wood)
        panel(c, (a, 3.0, -3.12), (b, 3.1, -1.88), wood); panel(c, (e, 1.94, -3.14), (f, 2.0, -1.86), wood)
        if cloth: g, h = q(.1); g, h = sorted((x + s * .065, x + s * .1)); panel(c, (g, 2.05, -2.97), (h, 3.0, -2.74 + r.uniform(0, .1)), cloth); panel(c, (g, 2.05, -2.24 - r.uniform(0, .1)), (h, 3.0, -2.03), cloth)
    for x, z, t in zip((-1.88, 2.88), (-2.72, -2.3), sills): F._d(c, x, 2.0, z, t, .55 if 'pot' in t else .9, int(r.integers(90)))
    for x in (-.1, 1.0): panel(c, (x, 1, -.07), (x + .1, 3.06, 0), wood)
    panel(c, (-.16, 3.0, -.08), (1.16, 3.1, 0), wood); panel(c, (2, 1.95, -.2), (3, 2.0, 0), wood)
    for p, q in (((-1.94, 3.94, -4.97), (-1.94, 3.94, -.03)), ((2.94, 3.94, -4.97), (2.94, 3.94, -.03)), ((-1.97, 3.94, -4.93), (2.97, 3.94, -4.93)), ((-1.97, 3.94, -.07), (2.97, 3.94, -.07))): pole(c, p, q, .12)
    for t in (.6, 1.25, 1.9):
        for z in (-4.95 + t, -.05 - t): pole(c, (-1.98, 4.07 + t, z), (2.98, 4.07 + t, z), .06, 'stripped_bamboo_block')


# what each house keeps on its porch: (prop, x, height over the porch, distance from the wall 0..1.5, size, yaw)
PORCH = {1: (('mango_basket', 2.3, 0, 1.2, .6, 0), ('candy_animals_tray', 1.45, 0, .5, .55, 20)), 2: (('vil_linen_basket', 1.7, 0, .9, .9, 80),), 3: (('wicker_rocking_chair', 2.0, 0, 1.1, 1.3, -20),), 4: (('vil_clock_4', 1.5, 0, .3, 1.1, 8), ('vil_clock_0', 2.4, 0, .45, .7, -30)),
         5: (('vil_clock_open', 2.3, 0, .7, 1.0, 160), ('vil_wax', 1.4, 0, .6, .5, 0)), 6: (('toy_bear_clock', 1.5, 0, .7, .5, 10), ('chamberpot_stack', 2.4, 0, .7, .6, 40)), 7: (('vil_fish_trap', 1.9, 0, 1.0, 1.3, 15), ('fish_string', 1.9, 1.9, 1.5, .9, 0)), 8: (('bread_basket', 1.6, 0, .6, .6, 0), ('vil_rooster_basket', 2.35, 0, 1.2, .9, 160)),
         9: (('suitcase', 1.6, 0, .6, .8, 12), ('vil_letters', 2.4, 0, .8, .7, 0)), 10: (('vil_candles', 1.9, 0, .8, 1.35, 0),), 11: (('vil_boots', 1.4, 0, .6, .6, 20), ('telescope', 2.3, 0, 1.1, 1.3, 20)), 12: (('vil_bedroll', 1.9, 0, .9, 1.1, 10), ('umbrella', 2.2, 0, 1.3, 1.0, 40)),
         13: (('vil_cage_clock', 1.6, 0, .7, .85, 14), ('bird_cage_small', 2.4, 0, .6, .75, -20)), 14: (('wicker_rocking_chair', 2.0, 0, 1.0, 1.3, 15),), 15: (), 16: (('vil_dress_form', 2.1, 0, .9, 1.6, -15),), 17: (('accordion', 1.5, 0, .5, .6, 0), ('mango_basket', 2.4, 0, 1.0, .5, 0)),
         18: (('vil_bedroll', 1.7, 0, .6, 1.1, 0), ('vil_bedroll', 1.9, .78, .6, 1.0, 8), ('vil_bedroll', 2.0, 0, 1.4, 1.0, 20)), 19: (('magnet_ingots', 2.0, 0, .9, 1.1, -20),), 20: (('coffee_pot', 1.5, 0, .6, .35, 0), ('coffee_cup', 1.9, 0, .8, .2, 40), ('coffee_cup', 2.2, 0, .5, .2, 150))}


def furnish(c, h, r):
    fn, _, _, cloth, sills, lines = LIVES[h[0]]
    fn(c, r); rafters(c); trim(c, r, cloth, sills); h[0] == 12 and dent(c); c.sign(-1, 2, 1, lines, facing='south', wood='spruce')
    if h[0] != 2: prop(c, -2.45, 3.0, 1.45, ('bird_cage_small', 'bird_cage_tall')[h[0] % 2], (.75, 1.05)[h[0] % 2], int(r.integers(360)), True)
    for n, x, y, z, s, a in PORCH[h[0]]: prop(c, x, .5 + y, 1.22 + z * .85, n, s, a + .01)
    if h[0] == 15: [F._d(c, x, .5, 1.4, 'potted_white_tulip', .9) for x in (-1.6, -.9, 1.7, 2.4)]


# ------------------------------------------------------------------------------------------------ outside: yards, gate, bridge, bank
def gy(w, x, z):
    """First air layer over the ground."""
    return w.ground(x, z) + 1


def on(w, x, z):
    """Frame standing on the ground at a column: (0, 1, 0) is the first air block."""
    return w.frame(x, w.ground(x, z), z)


def set_on(w, x, z, s):
    y = gy(w, x, z)
    if w.is_air(x, y, z) or w.name(x, y, z) in arch._WEEDS: w.set(x, y, z, s)


def thatch(w, x0, z0, x1, z1, y, r):
    """Small low palm roof in two rings of slabs over a box, with a cap."""
    i = 0
    while x0 + i <= x1 - i and z0 + i <= z1 - i:
        fam = _runs(r, 2 * (x1 - x0 + z1 - z0) + 4, {'oak': 8, 'birch': 1.4, 'spruce': 1}); k = 0
        for x in range(x0 + i, x1 - i + 1):
            for z in range(z0 + i, z1 - i + 1):
                if x in (x0 + i, x1 - i) or z in (z0 + i, z1 - i): w.set(x, y + i // 2, z, S(fam[k % len(fam)] + '_slab', type='top' if i % 2 else 'bottom')); k += 1
        i += 1


def kitchen(w, x, z, r, tall=False):
    """Cooking place behind a house: palm roof on four posts, adobe bench, pots; the fire stands before it under the open sky.  4 x 3, origin its north-west post."""
    g = w.ground(x, z); y = g + 1
    for a in range(-1, 6):
        for b in range(-1, 5): h = w.ground(x + a, z + b); w.set(x + a, h, z + b, ('packed_mud', 'packed_mud', 'brown_mushroom_block', 'coarse_dirt')[int(r.integers(4))])
    for a, b in ((0, 0), (3, 0), (0, 2), (3, 2)): w.fill(x + a, w.ground(x + a, z + b) + 1, z + b, x + a, y + 2, z + b, 'spruce_fence')
    thatch(w, x - 1, z - 1, x + 4, z + 3, y + 3, r)
    w.set(x + 1, y, z, 'mud_bricks'); w.set(x + 2, y, z, 'mud_bricks'); w.set(x + 1, y + 1, z, 'decorated_pot'); F.pot(w, x + 2.5, y + 1, z + .5, .5); prop(w, x + 1.9, y + 2.9, z + 1.4, 'vil_gourds', 1.2, 0, True)
    w.set(x + 4, w.ground(x + 4, z + 4), z + 4, 'hay_block' if tall else 'gravel'); w.set(x + 4, w.ground(x + 4, z + 4) + 1, z + 4, S('campfire', lit=True, signal_fire=tall, facing='east'))
    for a, b, s in ((3, 4, 'cobblestone_slab'), (4, 3, 'cobblestone_slab'), (5, 4, 'cobblestone_slab')): set_on(w, x + a, z + b, s)
    f = w.frame(x, y, z); [pole(f, (-.7, .12 + .2 * (k // 3), .2 + .22 * (k % 3)), (-.7, .12 + .2 * (k // 3), 1.9 + .1 * (k % 2)), .2, 'spruce_log') for k in range(5)]


def fences(w):
    """Every yard is closed towards the lanes and the river, so the only way to the water is the founder's way."""
    def fe(p, k='estacas', gaps=()):
        arch.fence(w, p, k, gaps=gaps)
        for a, b in zip(p, p[1:]):                                           # nothing a man could step over: hedges two high, no flat stones
            for x, z in arch._cells4(a, b):
                y = gy(w, x, z); n = w.name(x, y, z)
                if (x, z) in gaps: continue
                if n.endswith('leaves') and w.is_air(x, y + 1, z): w.set(x, y + 1, z, _leaf('azalea_leaves' if (x + z) % 3 else 'flowering_azalea_leaves'))
                if n == 'cobblestone': w.set(x, y, z, 'cobblestone_wall'); w.set(x, y + 1, z, AIR)
    e = {h[0]: h for h in houses()}
    for a, b, k in ((-17, -5, 'estacas'), (-1, 31, 'guadua'), (35, 67, 'estacas'), (71, 85, 'guadua')):
        x0 = XE + 1; fe([(x0, a), (181, a)], 'seto' if k == 'guadua' else k); fe([(x0, b), (181, b)], k); fe([(182, a), (182, b)], 'seto')
        doors = [h[3] for h in houses() if h[1] == 'E' and a < h[3] < b]; fe([(x0, a), (x0, b)], k, [(x0, z) for z in doors])
    for z, x1 in ((10, 181), (20, 181), (46, 181), (56, 181)): fe([(XE + 2, z), (x1, z)], 'estacas' if z % 20 else 'pirca')
    ws = [h for h in houses() if h[1] == 'W']                                # the west side: a line between neighbours, open to the street
    for h, k in zip(ws, ws[1:]):
        z = (h[3] + k[3]) // 2 + (1 if k[2] < h[2] else 0); x0 = max(h[2], k[2]) - 6
        a = x0 + (4 if h[3] % 2 else 6); kind = ('estacas', 'seto', 'pirca', 'guadua')[k[0] % 4]
        if z not in (28, 29, 37, 38) and a < CS - 5: fe([(a, z), (CS - 4, z)], 'estacas' if kind == 'seto' and CS - a < 11 else kind)
    fe([(104, 92), (CS - 3, 92)], 'seto'); fe([(XE + 1, 92), (160, 92)], 'seto'); fe([(160, 85), (160, 92)], 'seto'); fe([(XE + 1, 86), (XE + 1, 92)], 'seto'); fe([(CS - 3, 92), (XE + 1, 92)], 'estacas', [(CS, 92), (CS + 1, 92)])
    y = w.ground(CS, 92); [w.set(CS + i, y + 1, 92, S('spruce_fence_gate', facing='north', open=False)) for i in (0, 1)]
    w.sign(CS - 2, y + 1, 91, ('往大泽区', '两天有信使', '（无人知道）'), rot=8, wood='spruce')


def bed_rows(w, x0, z0, x1, z1, crop, along='x'):
    x0, x1 = sorted((x0, x1)); flora.vegetables(w, x0, z0, x1, z1, crop, along)


def path_only(w):
    """Mask of cells that must stay clear of plants: paths and the space before doors."""
    z, x = np.mgrid[-512:512, -512:512]; return _path(x, z) < 1.6


def yards(w):
    r = w.rng; hs = {h[0]: h for h in houses()}; g = lambda x, z: gy(w, x, z)
    # -- river side, from north to south
    kitchen(w, 169, -13, r, True); flora.orange_tree(w, 176, g(176, -11) - 1, -11, .85); flora.banana(w, 175, g(175, -14) - 1, -14); bed_rows(w, 168, -8, 175, -7, 'cabbage')
    bed_rows(w, 169, 1, 179, 6, 'cassava'); flora.banana(w, 179, g(179, 8) - 1, 8); flora.banana(w, 176, g(176, 8) - 1, 8, 2)
    kitchen(w, 165, 13, r); bed_rows(w, 171, 12, 179, 13, 'aubergine'); bed_rows(w, 171, 15, 179, 18, 'yam'); flora.guava(w, 154, g(154, 18) - 1, 18, .8)
    F.chicken_coop(w, 176, g(176, 28), 28, 'north'); flora.banana(w, 179, g(179, 23) - 1, 23); bed_rows(w, 174, 22, 177, 25, 'maize', 'z')
    kitchen(w, 175, 37, r, True); flora.soursop(w, 179, g(179, 44) - 1, 44); bed_rows(w, 174, 43, 177, 44, 'beans')
    bed_rows(w, 166, 48, 174, 53, 'cassava', 'z'); flora.banana(w, 178, g(178, 50) - 1, 50); flora.banana(w, 180, g(180, 54) - 1, 54, 2); flora.banana(w, 177, g(177, 54) - 1, 54, 1)
    kitchen(w, 171, 58, r); flora.mango(w, 178, g(178, 63) - 1, 63, .75)
    kitchen(w, 170, 79, r, True); bed_rows(w, 170, 73, 179, 76, 'melon'); flora.banana(w, 179, g(179, 80) - 1, 80); flora.banana(w, 177, g(177, 83) - 1, 83, 2)
    # hammocks, lines, nets behind the houses
    for x, z, a, c_, n in ((172, -10, 0, 0, 'hammock_red'), (179, 27, 90, 0, 'hammock_white'), (172, 65, 0, 0, 'hammock_red')):
        y = g(x, z); dx, dz = (2, 0) if a == 0 else (0, 2)
        for s in (1, -1): set_on(w, x + s * dx, z + s * dz, 'spruce_fence'); w.set(x + s * dx, y + 1, z + s * dz, 'spruce_fence')
        prop(w, x + .5, y + .35, z + .5, n, 3.4, a)
    for x, z, a in ((171, 9, 0), (178, 57, 90), (168, 82, 0), (151, 38, 90)):
        y = g(x, z); dx, dz = (2, 0) if a == 0 else (0, 2)
        for s in (1, -1): set_on(w, x + s * dx, z + s * dz, 'spruce_fence'); w.set(x + s * dx, y + 1, z + s * dz, 'spruce_fence')
        F.prop(w, x + .5, y + .15, z + .5, 'sheets_line', 3.3, a)
    # -- front yards
    flora.flower_bed(w, 153, -16, 156, -15, G, 'yellow'); [flora.shrub(w, x, G, z, k) for x, z, k in ((153, -8, 'jasmine'), (152, 2, 'wild'), (153, 8, 'yellow'), (152, 13, 'rose'), (157, 23, 'fern'), (160, 27, 'mixed'), (158, 43, 'wild'), (152, 49, 'yellow'), (154, 59, 'rose'), (153, 80, 'mixed'), (125, 1, 'wild'), (134, 9, 'yellow'), (127, 27, 'fern'), (128, 45, 'rose'), (131, 57, 'yellow'), (124, 73, 'mixed'), (134, 81, 'wild'))]
    flora.shrub(w, 119, G, 37, 'jasmine'); flora.shrub(w, 119, G, 29, 'jasmine')
    for x, z in ((125, 36), (125, 30), (128, 36), (128, 30), (131, 36), (131, 30)): egg(w, x, G + .82, z, .62, .42, .5, x * 37 + z * 11, only_look=True)                      # white stones along the walk of the empty house
    # acacias, first street trees
    for x, z, s in ((139, -8, 1.0), (150, -9, .95), (140, 10, 1.0), (150, 21, 1.05), (141, 25, .95), (134, 41, 1.05), (150, 45, 1.0), (140, 56, 1.0), (149, 75, 1.05), (139, 74, 1.0), (150, 88, .9), (175, -21 + 6, .01)):
        if s > .5: flora.acacia(w, x, G, z, s, bloom=.35)


def well(w, x, z):
    """The well, ringed with white river stones."""
    y = w.ground(x, z); w.fill(x - 1, y - 4, z - 1, x + 1, y, z + 1, 'cobblestone'); w.clear(x, y - 3, z, x, y + 1, z); w.fill(x, y - 5, z, x, y - 3, z, 'water')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if a or b: w.set(x + a, y, z + b, 'packed_mud'); w.set(x + a, y + 1, z + b, 'barrier')
    r = np.random.default_rng(40)
    for k, (h, n, R, q) in enumerate(((.06, 11, 1.42, .52), (.44, 11, 1.32, .46), (.8, 10, 1.24, .44))):            # three rounds of stones from the river, no mortar
        for i in range(n): a = (i + k * .5) * 2 * math.pi / n; egg(w, x + R * math.cos(a), y + .5 + h, z + R * math.sin(a), q * r.uniform(.95, 1.12), .3, .4 * r.uniform(.9, 1.1), math.degrees(a) + 90 + r.uniform(-14, 14), only_look=True)
    for b in (-1, 1): w.fill(x, y + 1, z + 2 * b, x, y + 4, z + 2 * b, 'spruce_fence'); w.set(x, y, z + 2 * b, 'cobblestone'); [egg(w, x + o, y + .55, z + 2 * b + e, .36, .24, .3, 60 * o + 40, only_look=True) for o, e in ((-.35, .1), (.35, -.1), (.05, .38 * b))]
    f = w.frame(x, y, z); pole(f, (.5, 4.5, -1.6), (.5, 4.5, 2.6), .22); cord(f, .5, .55, 2.0, 4.5, .06); F._d(f, .5, 1.7, .55, 'barrel', .42); thatch(w, x - 2, z - 3, x + 2, z + 3, y + 5, w.rng)
    w.set(x + 2, y + 1, z + 1, 'decorated_pot'); w.set(x + 2, y + 1, z, S('spruce_trapdoor', facing='east', half='bottom'))


def square(w):
    """The middle of the village: well, plan board, the number."""
    well(w, 137, 40); y = G + 1
    F.prop(w, 138.5, y, 28.6, 'vil_plan', 2.7, 292); w.sign(140, y, 31, ('从任何一扇门', '到水边', '七十二步', '最后一步是湿的'), rot=13, wood='spruce'); w.click(138.5, y, 28.6, 'mac_plan', 2.2, 2.4)
    [w.set(134 + i, y, 26, S('stripped_oak_log', axis='x')) for i in range(3)]
    F.prop(w, 135.4, y + 1, 26.5, 'chess_board', .5, 0)
    for x, z in ((149, 29), (149, 37), (139, -1), (149, -7), (139, 65), (149, 73)):                                       # lamps at the lane mouths
        w.fill(x, y, z, x, y + 2, z, 'spruce_fence'); w.set(x, y + 3, z, 'lantern')


def goat_bells(w, x, y, z, n, yaw=0, s=.42):
    for i in range(n): prop(w, x, y, z + i * .62, 'vil_goat_bell', s * (1 + .12 * (i % 3)), yaw + (i * 37 % 50) - 25, True)


def gate(w):
    """Town gate: two trunks, a palm cap, the name; beside it the rail with the goat bells."""
    x = 187; y = 66
    for z in (-26, -20): w.fill(x, w.ground(x, z), z, x, y + 6, z, S('stripped_spruce_log', axis='y')); [egg(w, x + a, y - .35 + b, z + e, *q, k, only_look=True) for a, b, e, q, k in ((-.2, .1, -.5, (1.1, .75, .8), 30), (.5, 0, .4, (.95, .65, .75), 120), (-.6, 0, .6, (.7, .5, .6), 70))]; w.fill(x, y, z, x, y + 1, z, S('stripped_spruce_log', axis='y'))
    w.fill(x, y + 5, -27, x, y + 5, -19, S('stripped_spruce_log', axis='z')); thatch(w, x - 1, -28, x + 1, -18, y + 6, w.rng)
    w.fill(x, y + 3, -25, x, y + 4, -21, 'dark_oak_planks'); f = w.frame(x, y, -23)
    for s, yaw in ((1.02, 270), (-.02, 90)): w.text(x + s, y + 3.35, -22.5, '马 孔 多', 4.6, yaw, 0, '#f2e6c4', extra='{view_range:3f}')
    for z in (-24.6, -23.55, -22.5, -21.4, -20.6): cord(w, x + .5, z, y + 2.75, y + 3.0, .04); prop(w, x + .5, y + 2.8, z, 'vil_goat_bell', .55, int(z * 40) % 360, True)
    # rail
    for a in (183, 186): w.set(a, gy(w, a, -20), -20, 'spruce_fence'); w.set(a, gy(w, a, -20) + 1, -20, 'spruce_fence')
    ry = gy(w, 184, -20) + 1.8; pole(w, (183.4, ry, -19.5), (186.6, ry, -19.5), .14); pole(w, (183.4, ry - .75, -19.5), (186.6, ry - .75, -19.5), .1)
    for i in range(6): prop(w, 183.95 + i * .44, ry - .02, -19.5, 'vil_goat_bell', .5 + .06 * (i % 3), i * 31 % 40 - 20, True)
    w.click(185, ry - .9, -19.5, 'mac_goat_bell', 2.8, 1.2); w.click(187.5, 68.6, -22.5, 'mac_goat_bell', 4.4, .7)
    w.sign(182, gy(w, 182, -20), -20, ('进镇请摇铃', '响的是你', '不是羊'), rot=10, wood='spruce'); w.sign(188, gy(w, 188, -27), -27, ('来客须知', '不吃 不喝', '不睡：不用练'), rot=14, wood='spruce')
    # the bigger board, further in, at the head of the village street
    b = gy(w, CS, -27)
    for x in (CS - 3, CS + 3): w.clear(x, b, -27, x, b + 7, -27); w.fill(x, b - 1, -27, x, b + 6, -27, S('stripped_spruce_log', axis='y')); [egg(w, x + a, b - .3, -27 + e, *q, k, only_look=True) for a, e, q, k in ((-.3, .4, (.95, .6, .7), 30), (.5, -.2, (.85, .55, .6), 110), (0, .8, (.55, .4, .5), 60))]; w.fill(x, b, -27, x, b + 2, -27, S('stripped_spruce_log', axis='y'))
    w.clear(CS - 2, b, -27, CS + 2, b + 7, -27); w.fill(CS - 2, b + 2, -27, CS + 2, b + 5, -27, 'dark_oak_planks'); thatch(w, CS - 4, -28, CS + 4, -26, b + 7, w.rng); w.fill(CS - 3, b + 6, -27, CS + 3, b + 6, -27, S('stripped_spruce_log', axis='x'))
    w.text(CS + .5, b + 2.95, -25.97, ('上帝', '存在'), 5.6, 0, 0, '#f2e6c4', extra='{view_range:3f}'); w.text(CS + .5, b + 2.2, -25.96, '写下来，以防万一', 1.9, 0, 0, '#d8c498', extra='{view_range:1.5f}')
    w.text(CS + .5, b + 3.6, -27.03, '（反面同上）', 2.6, 180, 0, '#d8c498', extra='{view_range:1.5f}')
    w.sign(CS - 2, b, -26, ('此牌提醒你', '读此牌', '读完请重读'), rot=1, wood='spruce')


def bridge(w):
    """Planks from egg to egg: the crossing of the founders, wide enough for a cart, a rope on each side."""
    r = np.random.default_rng(5)
    for x, z, q in ((196, -23, 2.5), (201, -22, 2.3), (206.6, -24, 2.7), (212, -22.4, 2.4), (217, -23.4, 2.6), (209.5, -28, 3.2), (199, -18.4, 2.2), (214.6, -18, 2.9), (204, -29.4, 1.9)): egg(w, x, 61.6, z, q * 1.2, 2.2 if abs(z + 23) < 2 else q * .9, q * .95, float(r.uniform(25, 155)))
    fam = [_runs(r, 40, {'spruce_slab': 6, 'oak_slab': 1.6}) for _ in range(3)]
    for x in range(192, 224):
        w.clear(x, 65, -25, x, 69, -21)
        for z in range(-24, -21): w.set(x, 64, z, S(fam[z + 24][x - 192], type='top'))
        for k in range(3):                                                    # loose boards across, never quite the same length
            a = r.uniform(-.18, .18); r.random() < .55 and F._d(w, x + .18 + k * .32, 65.0, -22.5 + a, ('spruce_planks', 'oak_planks', 'dark_oak_planks')[int(r.integers(3))], (.27, .045, 3.3 + r.uniform(-.2, .35)), float(r.uniform(-3, 3)), vr=1.2)
        x % 5 == 1 and w.fill(x, 63, -25, x, 63, -21, S('stripped_spruce_log', axis='z'))
    P = [(x, z) for x in range(192, 224, 5) for z in (-25, -21)]
    for x, z in P: w.set(x, 63 if x % 5 == 1 else 64, z, S('stripped_spruce_log', axis='z') if 192 < x < 222 else 'stripped_spruce_log'); w.fill(x, 64, z, x, 65, z, 'spruce_fence')
    for z in (-25, -21):
        for a in range(192, 219, 5): arch.rope(w, (a + .5, 65.85, z + .5), (a + 5.5, 65.85, z + .5), .28, n=2)
    for x, z in ((192, -25), (222, -21), (207, -25)): w.set(x, 66, z, 'lantern')


EGGS = [(190.5, 8, 3.3), (187.4, 12.4, 2.1), (193.6, 10.4, 2.4), (190, 19.4, 2.6), (194.8, 17, 1.8), (191, 25.4, 3.4), (195.5, 23.4, 2.2), (187.2, 22.6, 1.7), (190.4, 43.4, 3.0), (186.4, 47, 2.0), (193.4, 48.6, 2.5), (189.4, 54, 3.6), (185.6, 59.4, 2.2),
        (191.6, 60.2, 2.7), (188, 64.2, 2.0), (186.6, 76.4, 2.5), (191, 78.4, 2.2), (190.6, -9.4, 2.7), (187, -14.4, 2.1), (194.4, -13.4, 3.0), (191, -31, 2.6),
        (206, 10, 3.0), (210.6, 5, 2.0), (199.4, 28.6, 2.0), (213, 17, 2.3), (203.6, 41, 2.6), (206, 57.6, 2.9), (205.4, -9, 2.4), (212.6, -11, 2.9), (196.6, 74, 2.4),
        (222.6, -14, 2.9), (226, -10, 1.9), (221.6, 1.6, 2.6), (224.6, 6.4, 1.8), (220.6, 14, 3.2), (218.4, 25, 2.4), (221, 29.4, 1.8), (214.6, 38, 3.0), (212, 50, 2.6), (225, -29, 2.4)]


def bank(w):
    """The white stones, the washing place, boats, herons, and the canal that is going to be somebody's life's work."""
    r = np.random.default_rng(1928)
    lane = lambda x, z: any(abs(z - l) < 3.4 for l, xw in LANES) and x < 196
    done = []
    for x, z, q in EGGS:
        if lane(x, z): continue
        if x < 196: x = max(x, 185.6 + q * .95)                                # room for the path along the bank
        g = 60 if w.name(int(x), 62, int(z)) == 'water' else w.ground(int(x), int(z)); y = max(g + q * .18, 61.4) if g < 63 else g + q * .28
        shape = (x, y, z, q * r.uniform(1.15, 1.35), q * .78, q * r.uniform(.86, .96), float(r.choice([45, 135]) + r.uniform(-20, 20))); egg(w, *shape); done.append(shape)
    for _ in range(34):                                                       # small ones, always beside a big one
        x, z, q = EGGS[int(r.integers(len(EGGS)))]; a = r.uniform(0, 6.28); x, z = x + math.cos(a) * (q + 1.2), z + math.sin(a) * (q + 1.4)
        if lane(x, z) or -28 < z < -18 or x < 187 or x > 218: continue
        g = 60 if w.name(int(x), 62, int(z)) == 'water' else w.ground(int(x), int(z)); s = r.uniform(.9, 1.5); egg(w, x, g + .55 if g > 62 else 61.6, z, s * 1.3, s * .72, s, float(r.uniform(20, 160))); done.append((x, 0, z, s, 0, s, 0))
    for x, y, z, a, b, c, k in w.old_eggs:                                       # where the terrain had its boulders
        if lane(x, z) or -29 < z < -16 and x < 226 or -19 < z < 97 and x < 187 + a * .8 or 74 < z < 104 and x < 199 or 25 < z < 41 and x < 200 or any((x - q[0]) ** 2 + (z - q[2]) ** 2 < (.8 * (a + q[3])) ** 2 for q in done): continue
        if 220 < x and -20 < z < 16 or any(math.hypot(x - q, z - k) < 2.6 + a for q, k in ((195.4, 1.4), (194.6, 63.4), (204.6, 33.5))): continue
        egg(w, x, y, z, a, b, c, k); done.append((x, y, z, a, b, c, k))
    for _ in range(420):                                                      # pebbles, thick along the water's edge
        x, z = r.uniform(186, 226), r.uniform(-34, 100); X, Z = int(round(x)), int(round(z)); wet = w.name(X, 62, Z) == 'water'; edge = any((w.name(X + a, 62, Z + b) == 'water') != wet for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        if not edge or lane(x, z) or -26 < z < -19 or x < 187 and z < 97 or not (wet or w.is_air(X, w.ground(X, Z) + 1, Z)): continue
        s = r.uniform(.2, .62); egg(w, x, w.ground(X, Z) + .5 + s * .3 if not wet else max(w.ground(X, Z) + .5 + s * .3, 61.9 - s * r.uniform(.2, .9)), z, s * 1.3, s * .75, s, float(r.uniform(0, 180)), only_look=True)
    walk = [(185, -18), (184, -8), (184, 10), (183.6, 20), (184, 40), (183.6, 56), (184, 70), (184, 84)]
    earth(w, 183, -18, 188, 85, lambda x, z: arch._along(walk, x.astype(float), z.astype(float))[0] - .9, .16)
    # washing place in the quiet water of the middle lane
    for x, z in ((186, 28), (185, 38), (184, 28), (185, 29)): w.set(x, w.ground(x, z), z, 'calcite')
    y = gy(w, 184, 29); people.put(w, 185.4, gy(w, 185, 29), 29.7, 'townswoman_b', yaw=300, hat=False, pose='crouching'); F.prop(w, 184.4, y, 28.6, 'vil_linen_basket', 1.3, 60); w.click(185.5, y, 29.5, 'mac_washing', 1.2, 1.2)
    for z0 in (17, 21):
        for b in (0, 4): xx, zz = 185, z0 + b; y = gy(w, xx, zz); w.fill(xx, y, zz, xx, y + 1, zz, 'spruce_fence')
        F.prop(w, 185.5, gy(w, 185, z0 + 2) + .15, z0 + 2.5, 'sheets_line', 3.9, 90)
    for (a, b), c in (((191, 25.4), 'red'), ((190.5, 8), 'blue'), ((190.4, 43.4), 'yellow'), ((195.5, 23.4), 'white')):              # linen drying on the biggest
        q = min(done, key=lambda e: (e[0] - a) ** 2 + (e[2] - b) ** 2); linen(w, *q, c)
    # boats
    for x, y, z, a in ((195.4, 62.62, 1.4, 96), (194.6, 62.62, 63.4, 80), (204.6, 62.62, 33.5, 74), (187.6, 64.0, 51.4, 100)): F.prop(w, x, y, z, 'vil_canoe', 4.6, a)
    people.put(w, 204.6, 62.95, 32.6, 'worker', yaw=164, hand='{id:"minecraft:bamboo",count:1}')
    w.fill(186, gy(w, 186, 73), 73, 186, gy(w, 186, 73) + 2, 73, 'spruce_fence'); w.fill(189, gy(w, 189, 73), 73, 189, gy(w, 186, 73) + 2, 73, 'spruce_fence'); t = gy(w, 186, 73) + 2.7
    pole(w, (186.3, t, 73.5), (189.7, t, 73.5), .12); prop(w, 187.3, t, 73.5, 'fish_string', 1.1, 0, True); prop(w, 188.7, t, 73.5, 'fish_string', 1.1, 6, True)
    ty = gy(w, 184, 36); F.prop(w, 184.6, ty, 37.4, 'vil_fish_trap', 1.6, -60); w.goldfish(185.35, ty + .42, 36.05, 30)                                                # the lost fish, caught
    for n, x, z, a in (('heron_white', 199.4, 13.4, 200), ('heron_white', 211.6, 33, 40), ('heron_pink', 197.4, 44.4, 100), ('heron_pink', 198.6, 46.2, 160), ('heron_white', 197, 83, 300)): F.prop(w, x, 62.35 if n == 'heron_white' else 62.4, z, n, 1.35 if n == 'heron_white' else 1.0, a)
    canal(w, r)


def broken_egg(w, x, z, q, a, y):
    """White stone split along a leaning plane: the round part still stands with the wedges in it, its lid lies beside it, chips all about."""
    k = math.degrees(a); egg(w, x, y + q * .35, z, q * 1.25, q * .95, q, k, 'vil_egg_split'); r = np.random.default_rng(int(x * 10 + z)); f = lambda t, d: (x + math.cos(a + t) * q * d, z + math.sin(a + t) * q * d)
    u, v = f(.25, 1.75); g = w.ground(int(round(u)), int(round(v))); wet = w.name(int(round(u)), 62, int(round(v))) == 'water'; egg(w, u, (60.6 if wet else g + .45), v, q * 1.15, q * .85, q * .95, k + 25, 'vil_egg_cap', only_look=True)
    for _ in range(7):
        u, v = f(r.uniform(-1.3, 1.3), r.uniform(1.0, 2.1)); X, Z = int(round(u)), int(round(v))
        if w.name(X, 62, Z) != 'water': s = r.uniform(.25, .6); k = int(r.integers(2)); egg(w, u, w.ground(X, Z) + .5 + (s * .5 if k else -.02), v, s * 1.2, s, s, float(r.uniform(0, 360)), ('vil_egg_cap', 'vil_egg_split')[k], only_look=True)


def canal(w, r):
    """A river has to come to the sea, he said, and dug towards it from the wrong end.  The trench stops before the biggest stone of the bank."""
    sculpt(w, 163, 86, 184, 94, lambda x, z, h: min(h, 66 if x < 176 else 65)); earth(w, 163, 86, 186, 94, lambda x, z: np.abs(z - 88.) - 3.5, .1)
    for x in range(166, 185):                                                 # the trench, four wide, with a ramp at its inland end
        b = max(62, 65 - (x - 166))
        for z in range(87, 91): h = w.ground(x, z); w.clear(x, b + 1, z, x, h + 3, z); w.set(x, b, z, ('mud', 'packed_mud', 'gravel', 'packed_mud', 'coarse_dirt')[int(r.integers(5))]); w.height[z + 512, x + 512] = b
        for z in (86, 91):
            h = w.ground(x, z)
            for y in range(b + 1, h + 1): w.set(x, y, z, S('stripped_spruce_log', axis='y') if x % 4 == 0 else ('spruce_planks', 'oak_planks', 'spruce_planks')[(y + x // 3) % 3] if x > 169 else 'rooted_dirt')
    for x in (172, 178): h = w.ground(x, 86); w.fill(x, h, 86, x, h, 91, S('spruce_log', axis='z'))                                            # struts, good for crossing
    egg(w, 188.6, 63.7, 88.6, 4.6, 3.7, 4.0, 8, 'vil_egg_cracked')                                                                          # the stone that does not agree
    for x, z, q, a in ((188.8, 81.8, 2.5, 2.2), (184.8, 95.2, 2.4, 4.0), (179.6, 95.6, 2.0, 5.2), (190.6, 95.4, 2.6, 1.0)): broken_egg(w, x, z, q, a, 60 if w.name(int(x), 62, int(z)) == 'water' else w.ground(int(x), int(z)))
    for _ in range(46):                                                       # splinters
        x, z = r.normal(184, 3.2), r.choice([r.normal(83, 1.6), r.normal(93.6, 1.4)]); X, Z = int(x), int(math.floor(z))
        if X < 183 and Z < 86 or w.name(X, 62, Z) == 'water' or not w.is_air(X, w.ground(X, Z) + 1, Z): continue
        if r.random() < .3: w.set(X, w.ground(X, Z), Z, ('calcite', 'gravel', 'diorite')[int(r.integers(3))])
        else: F._d(w, x, w.ground(X, Z) + 1, z, 'smooth_quartz', (r.uniform(.2, .6), r.uniform(.12, .35), r.uniform(.2, .5)), int(r.integers(180)))
    for cx, cz in ((170, 93.5), (175.5, 94)):                                   # spoil
        for x in range(int(cx) - 3, int(cx) + 4):
            for z in range(int(cz) - 2, int(cz) + 3):
                n = round(2.3 - math.hypot((x - cx) / 1.4, z - cz) + r.uniform(-.3, .3)); h = w.ground(x, z)
                for k in range(1, n + 1): w.set(x, h + k, z, ('coarse_dirt', 'rooted_dirt', 'packed_mud')[int(r.integers(3))])
    people.put(w, 182.6, 63, 88.7, 'jose_arcadio_segundo', yaw=270, hand='{id:"minecraft:iron_pickaxe",count:1}'); item(w, 181.2, 63.03, 89.8, 'iron_shovel', .8, 60); item(w, 184.6, 66.0, 87.6, 'iron_pickaxe', .8, 0, False)
    w.set(164, w.ground(164, 86) + 1, 86, 'composter'); w.set(165, w.ground(165, 86) + 1, 86, 'composter'); [F._d(w, 164.3 + i * .4, w.ground(164, 86) + 1.85, 86.3 + (i % 2) * .4, 'smooth_quartz', (.42, .32, .4), i * 35) for i in range(4)]
    w.animal(164.6, gy(w, 164, 88), 88.5, 'mule', 280, '{Tame:1b}'); w.sign(180, gy(w, 180, 92), 92, ('运河（在建）', '通往大海', '石头不同意'), rot=12, wood='spruce'); prop(w, 178.5, gy(w, 178, 92), 92.5, 'coffee_pot', .32); w.set(175, gy(w, 175, 92), 92, S('spruce_log', axis='x'))


BACK_LANE = [(118, -18), (112.5, -13), (112, -2), (116, 2), (119, 6), (119, 16), (115, 21), (113.5, 27), (106.5, 29.5), (106, 36), (113.5, 39), (115, 45), (119, 51), (118, 60), (110.5, 65), (110, 73), (117, 78), (119, 86), (124, 91)]


def fields(w):
    """Behind the western houses: the hole where the armour lay, goats, bananas, crops, mud bricks for a house nobody has married into yet, pigs."""
    r = w.rng; g = lambda x, z: gy(w, x, z)
    earth(w, 104, -18, 128, 91, lambda x, z: np.minimum(_path(x, z), arch._along(BACK_LANE, x.astype(float), z.astype(float))[0] - .8), .13)
    for z in range(-14, -4):                                                  # the hole: he has left his shape in the clay
        for x in range(105, 114):
            d = math.hypot((x - 109.6) / 1.15, z + 8.6) + r.uniform(-.15, .15); h = w.ground(x, z)
            if d < 3.3: b = 64 if d < 2.3 else 66; w.clear(x, b + 1, z, x, h + 3, z); w.set(x, b, z, 'packed_mud' if d < 1.9 else ('packed_mud', 'rooted_dirt', 'coarse_dirt')[int(r.integers(3))]); w.height[z + 512, x + 512] = b; w.fill(x, b + 1, z, x, b, z, 'dirt') if 0 else None
            elif d < 4.6: w.set(x, h, z, ('coarse_dirt', 'packed_mud')[int(r.integers(2))])
    for x, z, n in ((105, -12, 1), (106, -13, 2), (107, -13, 1), (106, -12, 1), (105, -13, 1), (112, -13, 1)): h = w.ground(x, z); w.fill(x, h + 1, z, x, h + n, z, 'coarse_dirt')                 # what came out of it
    w.prop(110.1, 65.0, -8.1, 'vil_imprint', 1.15, 8, extra='{view_range:.8f}'); item(w, 111.4, 65.05, -7.2, 'iron_nugget', .3, 40); item(w, 108.9, 65.05, -9.6, 'raw_iron', .35, 10)
    y = lambda x, z: w.ground(int(math.floor(x)), int(math.floor(z))) + 1; top = (110.0, 71.6, -8.2)
    for x, z in ((106.6, -11.0), (113.2, -11.3), (110.3, -4.4)): pole(w, (x, y(x, z), z), (top[0] + (x - top[0]) * -.06, top[1] + .35, top[2] + (z - top[2]) * -.06), .15, vr=1.)
    pole(w, (110.0, 71.4, -8.2), (110.0, 67.6, -8.2), .05, 'stripped_oak_log', vr=1.); F._d(w, 110.0, 67.3, -8.2, 'iron_chain', (.7, .4, .7)); F._d(w, 110.0, 71.25, -8.2, 'stripped_oak_log', (.32, .3, .32), 20)
    [pole(w, (108.3, 65, z), (106.5, 69.2, z), .1) for z in (-8.9, -8.2)]; [pole(w, (108.3 - .43 * k, 65 + k, -8.9), (108.3 - .43 * k, 65 + k, -8.2), .08) for k in (.6, 1.3, 2., 2.7, 3.4)]
    w.sign(113, g(113, -14), -14, ('出土：铁人一个', '金子没有', '坑还能用'), rot=6, wood='spruce'); w.set(107, y(107, -5), -5, S('lantern'))
    pole(w, (112.7, y(112, -10), -9.7), (113.0, y(112, -10) + 1.4, -9.9), .07); F._d(w, 112.66, y(112, -10), -9.68, 'iron_block', (.26, .32, .05), 20)
    arch.fence(w, [(105, 4), (115, 4), (115, 18), (105, 18), (105, 4)], 'estacas', gaps=[(115, 10)]); w.set(115, g(115, 10), 10, S('spruce_fence_gate', facing='east'))
    for x, z, a, s in ((108.5, 6.5, 40, 1), (112.5, 8.5, 250, 0), (109.5, 13.5, 150, 1), (112.9, 15.5, 80, 0)): w.animal(x, g(int(x), int(z)), z, 'goat', a, '{IsScreamingGoat:0b,HasLeftHorn:%db}' % s)
    w.animal(110.8, g(110, 7), 7.2, 'goat', 60, '{Age:-2000000000}'); thatch(w, 105, 14, 109, 17, g(107, 15) + 2, r); [w.fill(x, g(x, z), z, x, g(107, 15) + 1, z, 'spruce_fence') for x, z in ((106, 15), (109, 15), (106, 17), (109, 17))]; w.set(112, g(112, 5), 5, S('cauldron')); w.set(107, g(107, 16), 16, 'hay_block')
    note(w, 115.98, g(115, 8) + 1.2, 8.5, ('山羊', '挤奶。不是挤羊'), .8, 270, color=BLACK); note(w, 114.2, g(114, 80) + 1.35, 80.5, ('猪', '别告诉它'), .8, 270, color=BLACK)
    for x, z in ((106, 23), (110, 22), (108, 25), (110, 27), (105, 26), (104, 33), (105, 39), (109, 42), (105, 44), (112, 24)): flora.banana(w, x + int(r.integers(-1, 1)), w.ground(x, z), z, 3 if r.random() < .7 else 2)
    for x, z in ((107, 42), (106, 21), (111, 44), (109, 38)): flora.banana(w, x, w.ground(x, z), z, 1, False)
    bed_rows(w, 105, 48, 116, 53, 'cassava'); bed_rows(w, 105, 55, 114, 59, 'yam'); bed_rows(w, 105, 61, 114, 63, 'aubergine')
    for i in range(12): x, z = 104 + i % 4 * 2, 67 + i // 4 * 2; F._d(w, x + .5, g(x, z), z + .5, 'mud_bricks', (1.1, .28, .5), r.uniform(-3, 3)); i % 3 == 0 and F._d(w, x + .6, g(x, z) + .28, z + .5, 'packed_mud', (1.0, .26, .46), 8)
    for x, z in ((106, 74), (112, 74), (106, 77), (112, 77)): set_on(w, x, z, 'oak_fence')
    w.sign(109, g(109, 73), 73, ('第二十一座', '等有人结婚'), rot=8, wood='spruce')
    arch.fence(w, [(105, 79), (114, 79), (114, 88), (105, 88), (105, 79)], 'pirca', gaps=[(114, 84)]); w.set(114, g(114, 84), 84, S('spruce_fence_gate', facing='east'))
    for x in range(107, 112):
        for z in range(81, 86): math.hypot(x - 109, z - 83) < 2.4 + r.uniform(-.3, .3) and w.set(x, w.ground(x, z), z, 'mud')
    for x, z, a in ((108.5, 82.5, 30), (110.5, 84.4, 200), (112.3, 81.2, 100)): w.animal(x, g(int(x), int(z)), z, 'pig', a, '{variant:"minecraft:warm"}')
    w.animal(109.6, g(109, 86), 86.4, 'pig', 300, '{variant:"minecraft:warm",Age:-2000000000}'); bed_rows(w, 105, 90, 118, 91, 'maize')


def stone_fire(w, x, z, r):
    """Three stones, a pot, a stool: breakfast on the west side."""
    y = gy(w, x, z); w.set(x, y, z, S('campfire', lit=True, signal_fire=False, facing='north')); F.pot(w, x + .5, y + .55, z + .5, .5)
    for a in (.3, 2.4, 4.5): egg(w, x + .62 * math.cos(a), y - .32, z + .62 * math.sin(a), .3, .24, .22, math.degrees(a) + 90, only_look=True)
    F.chair(w, x + 1, y, z + 1, 'north', 'stool', 'spruce', None, 20); prop(w, x - .5, y, z + 1.3, 'bread_basket' if r.random() < .5 else 'coffee_pot', .4, 30)


def life(w):
    """Who is up at this hour, and what stands about before the doors."""
    g = lambda x, z: gy(w, int(math.floor(x)), int(math.floor(z))); r = w.rng
    # the cow of the plague house, with instructions
    w.animal(134.5, g(134, -9), -8.4, 'cow', 300, '{variant:"minecraft:warm"}'); note(w, 134.9, g(134, -9) + 1.75, -8.0, ('奶牛：会哞', '天亮去挤它', '至于为什么要挤', '问隔壁'), .75, 285, color=BLACK)
    note(w, 133.4, G + 1.1, -14.6, ('这里：外面',), .8, 270, color=BLACK)
    # Melquiades' magnets went by here: pans still crawling after them
    for i, (x, z, n) in enumerate(((138.6, -2.4, 'pan'), (136.4, -3.0, 'nail'), (134.4, -2.0, 'pot'), (131.8, -3.1, 'pan'), (129.8, -2.3, 'nail'), (127.8, -2.8, 'pot'), (125.6, -2.3, 'pan'))):
        F.pot(w, x, g(x, z), z, .5) if n == 'pot' else item(w, x, g(x, z) + .02, z, 'iron_nugget' if n == 'nail' else 'iron_shovel', .3 if n == 'nail' else .55, 80 + i * 9)
    # the Arabs change clocks for macaws
    y = g(153, -19 + 1); people.put(w, 140.3, g(140, -17), -16.6, 'arab_merchant', yaw=320); F.cart(w, 137, g(137, -16), -16, 'west', None)
    for i, (k, dx, dz) in enumerate(((0, -.7, .2), (5, .1, .1), (4, .8, .3), (1, -.2, .7), (2, .7, .75))): F.prop(w, 137 + dx, g(137, -16) + 1.0, -16 + dz, f'vil_clock_{k}', .9, 180 + i * 7 - 14)
    F.prop(w, 139.2, g(139, -15), -14.6, 'macaw_perch', 1.7, 300); w.sign(141, g(141, -18), -18, ('钟换鹦鹉', '一只一台', '会骂人的两台'), rot=1, wood='spruce'); w.animal(134.2, g(134, -16), -15.6, 'donkey', 90, '{Tame:1b,ChestedHorse:1b}')
    [stone_fire(w, x, z, r) for x, z in ((133, -7), (136, 19), (133, 64), (133, 81))]
    # children and a hen hunt
    for x, z, who, a in ((145.6, 13.4, 'child_boy', 170), (143.4, 16.2, 'child_girl', 200), (146.4, 48.6, 'child_boy', 330), (178.6, 27.0, 'child_girl', 40)): people.put(w, x, g(x, z), z, who, yaw=a)
    for x, z, a, v in ((145.8, 10.6, 180, 'temperate'), (147.3, 9.2, 150, 'warm'), (143.2, 51.0, 340, 'warm'), (173.6, 28.4, 60, 'temperate'), (175.0, 25.8, 200, 'warm'), (130.6, 73.4, 90, 'temperate'), (152.8, 62.6, 250, 'warm'), (138.6, 84.2, 20, 'temperate')): w.animal(x, g(x, z), z, 'chicken', a, '{variant:"minecraft:%s",EggLayTime:999999}' % v)
    for x, z in ((146.6, 9.8), (144.8, 10.4), (143.9, 50.4)): w.animal(x, g(x, z), z, 'chicken', int(r.integers(360)), '{variant:"minecraft:warm",Age:-2000000000,EggLayTime:999999}')
    people.put(w, 139.8, G + 1, 39.4, 'worker_woman', yaw=80, hand='{id:"minecraft:bucket",count:1}'); people.put(w, 145.0, G + 1, 66.8, 'townsman_b', yaw=200, hat='straw', hand='{id:"minecraft:iron_hoe",count:1}'); people.put(w, 177.6, g(177, 41), 40.4, 'townswoman_b', yaw=150)
    w.animal(136.6, G + 2, 26.5, 'cat', 300, '{variant:"minecraft:calico",Sitting:1b}')
    people.put(w, 184.7, g(184, -19), -18.5, 'child_boy', yaw=200); people.put(w, 169.6, g(169, 33), 33.6, 'worker', yaw=80, hand='{id:"minecraft:water_bucket",count:1}')
    # before the doors
    F.prop(w, 153.6, G + 1, -10.4, 'macaw_perch', 1.6, 80); w.set(152, G + 1, -14, 'barrel')
    for i, z in enumerate((2.4, 7.8)): w.fill(154, G + 1, int(z), 154, G + 2, int(z), 'spruce_fence')
    F.hammock(w, 137, G + 1, 7, 'east', 'red', 3.4, True); F.bench(w, 139, G + 1, 17, 'north', 3); [F._glass_bottle(w, 138 + i * .5, G + 1.55, 17.5, 'green', .6) for i in range(4)]
    for i in range(6): x = 129.6 + i * .8; panel(w, (x, G + 2.0, 21.45), (x + .4, G + 2.75, 21.5), 'white_wool'); panel(w, (x - .16, G + 2.5, 21.44), (x + .56, G + 2.7, 21.51), 'white_wool')                    # the one size of shirt, drying
    pole(w, (129.2, G + 2.78, 21.48), (134.6, G + 2.78, 21.48), .05); [w.fill(x, G + 1, 21, x, G + 2, 21, 'spruce_fence') for x in (129, 134)]
    F.hammock(w, 130, G + 1, 45, 'east', 'red', 3.4, True); [w.tall(x, G + 1, z, 'sunflower') for x, z in ((127, 40), (128, 40), (129, 39)) if w.name(x, G, z) == 'grass_block']
    [F._d(w, 138.6, G + 1 + i * .1, 50.2, ('spruce_planks', 'oak_planks')[i % 2], (.3, .09, 2.6), i * 2) for i in range(6)]; prop(w, 136.4, G + 1, 53.6, 'vil_cage_clock', .9, 260)
    for i, (dx, dz, a) in enumerate(((0, 0, 10), (.5, .6, 60), (-.4, .7, 120), (.2, .3, 30))): F._d(w, 132.4 + dx, G + 1 + (i > 2) * .5, 61.4 + dz, 'hay_block', (.9, .5, .8), a)
    w.sign(134, G + 1, 58, ('着陆点', '请勿停留'), rot=12, wood='spruce'); [w.set(122, G + 1 + k, 57, S('ladder', facing='north')) for k in range(0)]
    F.prop(w, 126.6, G + 1, 71.6, 'telescope', 1.7, 280)
    for i, z in enumerate((74, 75, 82)): w.set(133 - i, G + 1, z if i < 2 else 81, S('beehive', facing='east', honey_level=5 if i else 0))
    w.fill(141, G + 1, 89, 141, G + 1, 89, 'spruce_fence'); w.set(141, G + 2, 89, S('barrel', facing='east')); w.sign(142, G + 2, 89, ('邮箱', '空的', '每天看'), facing='east', wood='spruce')
    F.prop(w, 155.8, G + 1, 52.6, 'toy_monkey_drum', .5, 120); F.prop(w, 153.4, G + 1, 61.8, 'vil_fish_trap', 1.4, 20)


# ------------------------------------------------------------------------------------------------ the east bank: the last camp, where the map begins
SPAWN = (236.5, -4.5)


def tent(w, x, z, yaw_x, cols, r):
    """Canvas from sheets and sacks over a ridge pole along x, open to the west."""
    b = gy(w, int(x), int(z)); H, R, D = 2.9, 2.1, 2.3
    for s in (1, -1): arch.cloth(w, (x + .001, b + H, z), (x + .001, b + .12, z + s * R), D * 2, cols, .12, 2, .06, 1.6)
    for q in (-D, D): pole(w, (x + q, b, z), (x + q, b + H + .4, z), .13, vr=1.2); arch.rope(w, (x + q, b + H + .2, z), (x + q * 1.8, b, z + .3), 0)
    pole(w, (x - D - .2, b + H + .03, z), (x + D + .2, b + H + .03, z), .12, vr=1.2); panel(w, (x + D - .04, b, z - 1.5), (x + D, b + 1.4, z + 1.5), 'light_gray_wool', 1.2)
    F.straw_mat(w, int(x), b, int(math.floor(z)), 'west', 'brown'); prop(w, x + 1.3, b, z + .6, 'vil_bedroll', 1.1, 90)


def ramp(w, pts, y0, y1):
    """Worn way down a slope, three wide, falling evenly from standing height y0 to y1 in half blocks, with soft shoulders."""
    zz, xx = (a.ravel() for a in np.mgrid[-30:0, 220:240]); d, s, _ = arch._along(pts, xx.astype(float), zz.astype(float)); L = s.max()
    for x, z, a, b in zip(xx, zz, d, s):
        if a > 3.4 or w.name(int(x), 62, int(z)) == 'water': continue
        x, z = int(x), int(z); t = y0 + (y1 - y0) * b / L; h = w.ground(x, z)
        if a < 1.7:
            t = round(t * 2) / 2; g = int(math.floor(t)) - 1; sculpt(w, x, z, x, z, lambda *q: g, 'packed_mud'); w.clear(x, g + 1, z, x, g + 5, z); t % 1 and w.set(x, g + 1, z, S('mud_brick_slab'))
        else: g = int(round(t - 1 + (a - 1.5) * .9)) if h > t else int(round(t - 1 - (a - 1.5) * .9)); sculpt(w, x, z, x, z, lambda *q: min(h, g) if h > t else max(h, g), 'grass_block')


def camp(w):
    """A shelf over the river with the founders' last camp.  The player stands at SPAWN and looks west: fire and tent to the left, cradle to the right,
    the way going down between them to the bridge."""
    T = 70
    def rise(x, z, h):
        n = (float(noise(np.array(x), np.array(0), np.array(z), 5, 941)) - .5) * 2
        west = (232 if z < 0 else 232 - min(z, 5) * 1.1) + n * .6; d = max(west - x, x - 246, -13 - z, z - 9, 0)
        t = T if d == 0 else T - d * (1.0 if x < west else .5) + n * .4
        return max(h, int(round(t))) if d < 14 and x > 222 else h
    sculpt(w, 223, -26, 262, 24, rise, 'grass_block'); ramp(w, [(233, -5.5), (229.5, -10), (226.5, -15), (224.5, -19), (223.5, -22.5)], T + 1, 65)
    trail = [(250, 2), (241, -2), (236, -4.5), (232.5, -6), (229.5, -10), (226.5, -15), (224.5, -19), (222.5, -22.5)]
    tr = lambda x, z: arch._along(trail, x.astype(float), z.astype(float))[0] - 1.2
    earth(w, 222, -30, 262, 60, lambda x, z: np.minimum(tr(x, z), np.maximum(np.hypot((x - 236) / 1.3, z + 3) - 5.5, 0) + .4), .13)
    x, z = SPAWN; g = lambda a, b: gy(w, int(math.floor(a)), int(math.floor(b)))
    ex, ez = 232, -1; e = g(ex, ez); w.set(ex, e - 1, ez, 'coal_block'); w.set(ex, e, ez, S('campfire', lit=True, signal_fire=False, facing='north'))
    for a in range(9): egg(w, ex + 1.0 * math.cos(a * .698), e - .38, ez + 1.0 * math.sin(a * .698), .3 + .05 * (a % 3), .21, .22, a * 40 + 80, only_look=True)
    prop(w, ex + 1.7, g(ex + 1, ez), ez + .2, 'coffee_pot', .34, 40); F.pot(w, ex + .3, g(ex, ez + 1), ez + 2.0, .5); [cup(w, ex + 1.9 + i * .3, g(ex + 2, ez + 1), ez + 1.3 + i * .2, i * 80) for i in range(2)]
    for i in range(3): w.set(234 + i, g(234 + i, 1), 1, S('spruce_log', axis='x'))
    tent(w, 229.5, 6.0, 0, ('white_wool', 'light_gray_wool', 'white_wool', 'brown_wool'), 1); tent(w, 241.5, -10.0, 0, ('light_gray_wool', 'white_wool', 'white_wool', 'yellow_terracotta'), 2)
    kx, kz = 230.9, -9.4; k = g(kx, kz); [pole(w, (kx + 1.25 * math.cos(a), g(kx + 1.25 * math.cos(a), kz + 1.25 * math.sin(a)), kz + 1.25 * math.sin(a)), (kx, k + 2.9, kz), .11, vr=1.2) for a in (.5, 2.6, 4.7)]
    slung(w, kx, k + 2.75, kz, 'vil_cradle', 1.9, 30, *CRADLE, vr=1.2); people.put(w, 233.0, g(233, -9), -8.4, 'ursula_young', yaw=84)
    w.chest(243, g(243, -6), -6, 'west', ['{Slot:4b,id:"minecraft:clock",count:1}', '{Slot:11b,id:"minecraft:white_wool",count:4}', '{Slot:13b,id:"minecraft:wheat_seeds",count:32}', '{Slot:22b,id:"minecraft:lily_of_the_valley",count:3}'])
    w.set(243, g(243, -5), -5, 'barrel'); F._d(w, 243.5, g(243, -5) + 1, -4.5, 'spruce_planks', (.8, .4, .5), 12); prop(w, 242.4, g(242, -4), -3.4, 'vil_bedroll', 1.3, 20); prop(w, 243.4, g(243, -3), -2.4, 'vil_bedroll', 1.2, 75)
    F.sack(w, 244.6, g(244, -4), -3.6, 'maize', 1, 20); F.sack(w, 244.9, g(244, -3), -2.6, 'closed', 1.05, 60); w.set(244, g(244, -6), -6, 'decorated_pot')
    m = g(232, -8); egg(w, 232.1, m - .42, -7.4, 1.15, .42, .85, 100, only_look=True)
    prop(w, 232.6, m + .5, -6.9, 'vil_map_crossed', 1.25, 100, vr=1); w.click(232.6, m + .5, -6.9, 'mac_founders_map', 1.3, .5)
    w.animal(247.0, g(247, 0), .4, 'mule', 110, '{Tame:1b,ChestedHorse:1b}'); w.animal(248.4, g(248, -4), -3.4, 'mule', 80, '{Tame:1b,ChestedHorse:1b}'); w.set(246, g(246, 3), 3, 'hay_block'); w.animal(234.6, g(234, 3), 3.4, 'chicken', 160, '{variant:"minecraft:temperate",EggLayTime:999999}')
    w.sign(229, g(229, -12), -12, ('第二十六个月', '走到这里', '决定不走了'), rot=11, wood='spruce')
    prop(w, 234.4, g(234, -1), -1.6, 'vil_boots', .5, 60); prop(w, 230.6, g(230, 1), 1.4, 'vil_bedroll', 1.0, 100); item(w, 234.9, g(234, -3) + .02, -2.6, 'iron_axe', .7, 30); item(w, 235.4, g(235, -7) + .02, -6.6, 'apple', .28, 10)
    for a, b, k in ((231, -5, 'wildflowers[flower_amount=3]'), (231, -4, 'wildflowers[flower_amount=4]'), (231, -3, 'leaf_litter[segment_amount=2]'), (232, -3, 'wildflowers[flower_amount=2]'), (231, -6, 'pink_petals[flower_amount=2]'), (230, -4, 'short_grass'), (235, -8, 'short_grass'), (236, -8, 'fern'), (234, 0, 'short_grass'),
                    (235, 0, 'wildflowers[flower_amount=2]'), (236, 1, 'fern'), (238, -7, 'short_grass'), (239, -6, 'wildflowers[flower_amount=3]'), (239, -1, 'short_grass')):                # what the feet have left of the green
        w.set(a, w.ground(a, b), b, 'grass_block'); w.is_air(a, g(a, b), b) and w.set(a, g(a, b), b, k)
    for a, b in ((233, -4), (234, -5), (238, -3), (233, 2), (231, 0)): w.is_air(a, g(a, b), b) and w.set(a, g(a, b), b, S('leaf_litter', segment_amount=1 + (a * b) % 4))
    w.set(231, g(231, -5), -5, 'air'); w.sign(231, g(231, -5), -5, ('过河的路', '往右手边', '下坡，有桥'), rot=12, wood='spruce')          # straight on there is only the river
    people.put(w, 231.4, g(231, -2), -1.9, 'jose_arcadio_young', yaw=84, hand=False)                                                    # he has stopped walking
    # frame of the picture: big tree on the left, leaning palm on the right, low growth along the edge
    flora.jungle_tree(w, 227, w.ground(227, 11), 11, form='umbrella', size=1.0); flora.coconut(w, 229, w.ground(229, -16), -16, 1.05, lean=250)
    flora.ceiba(w, 254, w.ground(254, 18), 18, .75); flora.jungle_tree(w, 254, w.ground(254, -20), -20, size=.8, form='layered'); flora.jungle_tree(w, 258, w.ground(258, -6), -6, size=.75, form='emergent')
    flora.tree_fern(w, 246, w.ground(246, -20), -20); flora.tree_fern(w, 232, w.ground(232, 16), 16, .9)
    for a, b in ((227, 1), (225, 8), (238, 13), (246, 8), (249, -12), (238, -18), (233, -22), (227, -27), (242, 11)): (flora.heliconia if (a + b) % 2 else flora.bush)(w, a, w.ground(a, b), b)
    for a, b, k_ in ((230, -3, 'fern'), (229, -5, 'wild'), (228, 2, 'yellow'), (231, -12, 'wild'), (227, -8, 'fern')): flora.shrub(w, a, w.ground(a, b), b, k_)
    flora.meadow(w, (222, 16, 262, 60), 1.1, trees=.5); flora.meadow(w, (232, -30, 262, -22), 1.0, trees=.35)
    w.mark('spawn', x, g(x, z), z, yaw=90, pitch=5)


def sounds(w):
    for z in (-23, -3, 14, 33, 52, 69, 86): w.sound_spot(197.5, 63, z + .5, 'place.river', 600, 22, .9)
    w.sound_spot(144.5, 68, 10.5, 'place.village_morning', 640, 34, .8); w.sound_spot(144.5, 68, 56.5, 'place.village_morning', 640, 34, .8); w.sound_spot(233.5, 72, -2.5, 'event.fire_wood', 400, 14, .8)
    for x, y, z in ((174.5, 68, -8.5), (180.5, 68, 41.5), (175.5, 68, 83.5), (169.5, 68, 17.5), (176.5, 68, 62.5)): w.emit(x, y + 1.2, z, 'campfire_signal_smoke', (.1, .1, .1), .015, 1, 9, 110); w.sound_spot(x, y, z, 'event.fire_wood', 400, 9, .6)
    w.emit(204, 63.1, 10, 'cloud', (9, .15, 34), .004, 2, 5, 90); w.emit(204, 63.1, 62, 'cloud', (8, .15, 24), .004, 1, 6, 90)       # river mist


def faces(w):
    """No raw dirt on the banks: what the water has laid bare is clay with bands of gravel, darker where it is wet."""
    x0, z0, x1, z1 = 150, -30, 228, 97
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            t = w.ground(x, z); lo = min(w.ground(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            for y in range(max(lo + 1, 58), t):
                if w.name(x, y, z) in ('dirt', 'coarse_dirt', 'stone'):
                    n = float(noise(np.array(x), np.array(y * 3), np.array(z), 5, 961)); w.set(x, y, z, 'mud' if y <= 61 else 'gravel' if n > .66 else 'packed_mud' if n > .3 else 'mud_bricks' if x < 184 and n < .12 else 'brown_mushroom_block')


def terrace(w):
    """The step between the yards and the river path: mud with roots and river stones in it, patched with brick and stakes where it has slid; ferns and creepers at its foot."""
    r = np.random.default_rng(72); z = -17
    while z < 85:
        n = int(r.integers(4, 9)); kind = int(r.integers(4))
        for q in range(z, min(z + n, 85)):
            if any(abs(q - l) < 4 for l, _ in LANES): continue
            g, top = w.ground(184, q), w.ground(183, q)
            if top <= g: continue
            for y in range(g + 1, top + 1): w.set(183, y, q, [S('mud_bricks') if (y + q // 3) % 3 else S('packed_mud'), S('rooted_dirt') if (y * 5 + q) % 7 < 3 else S('packed_mud'), S('stripped_spruce_log', axis='y') if q % 2 else S('spruce_planks'), S('packed_mud') if (y + q) % 5 else S('cobblestone')][kind])
            if not w.is_air(184, g + 1, q): continue
            if kind in (1, 3) and r.random() < .55: [w.set(184, y, q, S('vine', west=True)) for y in range(top, max(g, top - int(r.integers(1, 4))), -1)]
            elif r.random() < .4: w.set(184, g, q, 'grass_block'); w.set(184, g + 1, q, ('fern', 'short_grass', 'bush', 'wildflowers[flower_amount=3]', 'fern', 'oxeye_daisy')[int(r.integers(6))])
            elif r.random() < .35: a = r.uniform(.3, .6); egg(w, 183.6 + r.uniform(0, .25), g + .45 + a * .3, q, a * 1.2, a * .8, a, float(r.uniform(60, 120)), only_look=True)
        z += n


def count(w):
    """Every tenth step from the door at the end of the middle lane to the river has its stone, so that anybody can check the founder's sum."""
    way = steps(w, True)[15]; NUM_ = {10: '十', 20: '二十', 30: '三十', 40: '四十', 50: '五十', 60: '六十', 70: '七十', 72: '七十二'}
    for n, t in NUM_.items():
        x, z = way[n]; z += 1.55; y = gy(w, x, int(round(z))) if n < 72 else 63.4
        egg(w, x, y - .22, z, .3, .52, .36, 90, only_look=True); w.text(x + .12, y + .22, z + .5, t, 1.05 if n % 10 == 0 else .85, 90, 0, '#7a1420', extra='{view_range:.5f}')
    w.sign(116, G + 1, 35, ('一步一格', '自己数', '到水边七十二'), rot=4, wood='spruce')


def carpet(w):
    """The gypsies' second gift to the village: short rides over the roofs, for the last bit of gold in the house."""
    x, y, z = 171.5, 81.2, 9.5; w.prop(x, y, z, 'vil_carpet', 1.7, 40, 6, extra='{view_range:4f}')
    people.put(w, x + .5, y + .2, z + .1, 'gypsy_man', yaw=40, sit=True); people.put(w, x + .9, y + .28, z - 1.0, 'child_girl', yaw=62, sit=True); people.put(w, x + 1.4, y + .3, z - .4, 'child_boy', yaw=20, sit=True)


def shoal(w):
    """Live fish in the clear water, by the bridge and in the washing bay."""
    for x, z, k in ((198.5, -20, 'salmon'), (203, -26.5, 'salmon'), (208, -20.5, 'cod'), (195, 33, 'cod'), (196.5, 31.5, 'cod'), (200, 6, 'salmon'), (206, 24, 'salmon'), (201, 50, 'cod'), (199, 70, 'salmon')): w.animal(x, 61.3, z, k, int(x * 7 + z) % 360, still=False)


def plants(w):
    k = path_only(w); r = w.rng
    tufts(w, 183, -18, 192, 93, .26, .1, False); tufts(w, 126, -18, 182, 93); tufts(w, 104, -18, 125, 93, .3, .06, False); tufts(w, 222, -30, 262, 60, .4, .07)
    for _ in range(420):                                                      # litter under the acacias and against the walls
        x, z = int(r.integers(104, 190)), int(r.integers(-17, 92)); y = w.ground(x, z)
        if w.is_air(x, y + 1, z) and w.name(x, y, z) in arch._SOIL and not k[z + 512, x + 512] and r.random() < .5: w.set(x, y + 1, z, S('leaf_litter', segment_amount=int(r.integers(1, 5)), facing='north'))


def build(w):
    from . import village_mesh, village_props
    w.tag = 'village'; hs = houses()
    village_props.build(); village_props.plan_board(hs, LANES, CS, N); village_mesh.build(); walls.build()
    land(w); fields(w); fences(w); yards(w); square(w); gate(w); bridge(w); bank(w)
    for h in hs: c = frame_of(w, h); hut(c, w.rng, LIVES[h[0]][1], LIVES[h[0]][2]); furnish(c, h, np.random.default_rng(h[0] * 77))
    life(w); camp(w); faces(w); terrace(w); plants(w); count(w); carpet(w); shoal(w); sounds(w)
    w.mark('village', CS + .5, G + 1, -15.5, yaw=0, title='建村之初', line='二十座房子，离水一样远。谁也别抱怨。')
    w.mark('camp', SPAWN[0], w.marks['spawn']['pos'][1], SPAWN[1], yaw=90, title='最后的营地', line='二十六个月。走不动了，就算到了。')
