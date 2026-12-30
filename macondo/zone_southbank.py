"""The south side of Macondo, x -70..104, z 76..240 and a strip of swamp to z 300: the golden boy's garden (alive, and next to it dead),
the ice factory, the canal with the one and only raft, Nigromanta's room, boatyard, fishermen, airfield, washing place, bridge and swamp road.

    build(w)            everything
    parts               every place is one function that takes the world; coordinates are in docs/zone_southbank.md
"""
import math

import numpy as np

from . import arch as A, flora as L, furn as F, nbt, people, props_a as pa, props_b as pb, zone_southbank_props as P
from .blocks import S, IS_AIR
from .smooth import smooth, ball

TAU = 2 * math.pi


# ------------------------------------------------------------------ small tools
def rnd(c): return c.w.rng.random()


def one(c, *a): return a[int(c.w.rng.integers(len(a)))]


def put(c, x, y, z, name, yaw=0, scale=None, **k):
    """Any prop of the map on height y."""
    (P if name in P.SIZE else pa if name in pa.ALL else pb).put(c, x, y, z, name, yaw=yaw, scale=scale, **k)


def item(c, x, y, z, it, s=.4, yaw=0, flat=False, comp='{}'): F._i(c, x, y, z, it, s, yaw, flat, comp)


def bit(c, x, y, z, state, s, yaw=0, bright=None, vr=.5): F._d(c, x, y, z, state, s, yaw, 0, vr, bright)


def bottle(c, x, y, z, color='green', s=1.): F._glass_bottle(c, x, y, z, color, s)


def patch(c, x0, z0, x1, z1, y, pal, scale=3.4, seed=1, only=None, mask=None):
    """Ground in soft blotches: pal = [(block, share), ...] ordered so that neighbours in the list look alike. y: a number, or None for the terrain."""
    X, Z = (a.ravel() for a in np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))); wx, _, wz = A._wpts(c, X, 0 * X, Z)
    t = A.noise(wx, 0 * wx, wz, scale, seed) * .68 + A.noise(wx, 0 * wx, wz, scale * .37, seed + 1) * .32; o = np.argsort(np.argsort(t)) / len(t)
    cum = np.cumsum([p for _, p in pal]); cum = cum / cum[-1]; k = np.minimum(np.searchsorted(cum, o, 'right'), len(pal) - 1); ids = np.array([S(b) for b, _ in pal])[k]
    if mask is not None: q = np.asarray(mask(X.astype(float), Z.astype(float))).astype(bool); X, Z, ids, wx, wz = X[q], Z[q], ids[q], wx[q], wz[q]
    Y = np.full(X.shape, y) if y is not None else A._gh(c, X, Z)[0]
    c.paint(X, Y, Z, lambda a, b, d: ids, only)


SOIL = ['grass_block', 'dirt', 'coarse_dirt', 'packed_mud', 'rooted_dirt', 'podzol', 'moss_block', 'mud']
SAND = A.EARTH[1]


def tufts(c, x0, z0, x1, z1, y=None, n=.12, kinds=('short_grass', 'short_grass', 'fern', 'bush', 'short_dry_grass'), litter=.05, mask=None):
    """Plants in clumps on bare soil, leaves blown together in between."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if mask and not mask(x, z): continue
            g = c.ground(x, z) if y is None else y
            if not c.is_air(x, g + 1, z) or c.name(x, g, z) not in ('grass_block', 'coarse_dirt', 'rooted_dirt', 'dirt', 'podzol', 'moss_block', 'mud', 'packed_mud', 'brown_mushroom_block'): continue
            wx, _, wz = c.pt(x, 0, z); q = float(A.noise(np.array([wx]), np.array([0]), np.array([wz]), 3.2, 77)[0]); r = rnd(c)
            if r < n * 3 * max(0, q - .35) * 2 and c.name(x, g, z) not in ('packed_mud', 'brown_mushroom_block'): c.set(x, g + 1, z, one(c, *kinds))
            elif r > 1 - litter: c.set(x, g + 1, z, 'leaf_litter[segment_amount=%d,facing=%s]' % (1 + int(rnd(c) * 4), one(c, 'north', 'south', 'east', 'west')))


def strung(c, p, q, name='sb_bulbs', drop=1.):
    """A string of lamps between two points of about the same height (one entity)."""
    d = math.hypot(q[0] - p[0], q[2] - p[2]); b = P.B.BUILT[name]; half = 23.5; sag = {'sb_bulbs': 5, 'sb_bulbs_long': 6.5, 'sb_farolillos': 5, 'sb_bulbs_dead': 0}[name]; s = d * 16 / (2 * half)
    my = (b.lo[1] + b.hi[1]) / 2; y = (p[1] + q[1]) / 2 - (sag - my) / 16 * s
    c.prop((p[0] + q[0]) / 2, y, (p[2] + q[2]) / 2, name, s, math.degrees(math.atan2(q[2] - p[2], q[0] - p[0])), extra='{view_range:1.4f,Tags:["sb_lights"]}')


def ceiling(c, x0, z0, x1, z1, y, boards='spruce_planks', beam='dark_oak', axis='x', step=3, first=1):
    """Boards in layer y and beams (top slabs) in the layer below."""
    c.fill(x0, y, z0, x1, y, z1, boards)
    for k in range(first, (z1 - z0 if axis == 'x' else x1 - x0) + 1, step):
        if axis == 'x': c.fill(x0, y - 1, z0 + k, x1, y - 1, z0 + k, S(beam + '_slab', type='top'))
        else: c.fill(x0 + k, y - 1, z0, x0 + k, y - 1, z1, S(beam + '_slab', type='top'))


def band(c, x0, z0, x1, z1, y0, rows, sides='nsew'):
    """Paint on the inside of a room: rows of blocks from the floor up, on the full blocks of the walls round the free cells x0..x1, z0..z1."""
    cells = ([(x, z0 - 1) for x in range(x0, x1 + 1)] if 'n' in sides else []) + ([(x, z1 + 1) for x in range(x0, x1 + 1)] if 's' in sides else []) + ([(x0 - 1, z) for z in range(z0, z1 + 1)] if 'w' in sides else []) + ([(x1 + 1, z) for z in range(z0, z1 + 1)] if 'e' in sides else [])
    for i, b in enumerate(rows):
        if b is None: continue
        for x, z in cells:
            if F._FULL[c.get(x, y0 + i, z)] == 1: c.set(x, y0 + i, z, b)


def steps(c, points, width, mat='mud_brick'):
    """Half slabs at every step of a path that follows the terrain, so that one walks up without jumping."""
    x0, x1 = min(p[0] for p in points) - width, max(p[0] for p in points) + width; z0, z1 = min(p[1] for p in points) - width, max(p[1] for p in points) + width
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1)); d, _, _ = A._along(points, X.astype(float), Z.astype(float))
    for x, z in zip(X[d < width / 2 - .1], Z[d < width / 2 - .1]):
        x, z = int(x), int(z); g = c.ground(x, z)
        if c.is_air(x, g + 1, z) and any(c.ground(x + a, z + b) == g + 1 and not c.is_air(x + a, g + 1, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): c.set(x, g + 1, z, f'{mat}_slab')


def hang(c, x, y, z, what='lantern'):
    """A lamp on a chain that goes up to whatever is above it."""
    c.set(x, y, z, S(what, hanging=True)); k = y + 1
    while k < y + 9 and c.name(x, k, z) in ('air', 'light'): c.set(x, k, z, 'iron_chain[axis=y]'); k += 1


def roll(c, deg):
    """Tilts the display put last, like a picture on one nail."""
    a = math.radians(deg) / 2; c.w.ents[-1]['transformation']['left_rotation'] = [nbt.Float(v) for v in (0, 0, math.sin(a), math.cos(a))]


# every rug of this side of the river: field, border, line, light, accent (furn draws them)
F.RUG.update(sb_indigo=('blue', 'white', 'light_blue', 'white', 'yellow'), sb_sea=('cyan', 'white', 'orange', 'light_gray', 'blue'), sb_moss=('green', 'brown', 'lime', 'white', 'yellow'), sb_rose=('magenta', 'white', 'pink', 'light_gray', 'purple'),
             sb_sand=('light_gray', 'brown', 'white', 'orange', 'brown'), sb_plum=('purple', 'black', 'magenta', 'white', 'pink'))


def path(c, points, width=3, kind='senda', mat='mud_brick', **k): A.road(c, points, width, kind, **k); steps(c, points, width, mat)


def lamps(c, spots, kind='aceite', turns=0):
    for s in spots: x, z = s[:2]; A.lamp(c.frame(x, c.ground(x, z), z, s[2] if len(s) > 2 else turns), kind)


def camellia(c, x, y, z, h=5, r=2.6, color='p', legs=2, blooms=7, near=False):
    """A camellia as large as a house: polished leaves on a few bare stems, blooms the size of hats. y = ground block."""
    g = c.w.rng
    for i in range(legs + 1):
        a = i * TAU / (legs + 1) + .4; dx, dz = round(math.cos(a) * .9), round(math.sin(a) * .9); c.fill(x + dx * (i > 0), y + 1, z + dz * (i > 0), x + dx * (i > 0), y + max(1, h // 2), z + dz * (i > 0), 'mangrove_roots' if i == 0 else 'dark_oak_fence')
    cy = y + h * .64; ry = h * .42; pal = {'azalea_leaves[persistent=true]': 7, 'mangrove_leaves[persistent=true]': 3, 'flowering_azalea_leaves[persistent=true]': 1 if color != 'w' else 0}
    c.shape(x - 5, y + 1, z - 5, x + 5, y + h + 2, z + 5, lambda X, Y, Z: ((X - x) / r) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - z) / r) ** 2 <= 1 + .28 * np.sin(X * 1.9 + Z * 2.3 + Y), pal, only=['air', 'short_grass', 'leaf_litter', 'fern', 'dark_oak_fence'])
    N = 'big_' if near else ''; u = 1 / 1.45 if near else 1.; put(c, x + .5, y + h * 1.06 + .7, z + .5, f'sb_camellia_{N}{color}', float(g.uniform(0, 360)), .85 * u)
    for i in range(blooms):
        a = i * TAU / blooms + g.uniform(-.25, .25); v = (.62, .30, .82)[i % 3]; q = math.sqrt(max(.1, 1 - ((v - .64) / .42) ** 2)) * (r + .55)
        px, py, pz = x + .5 + math.sin(-a) * q, y + v * h - .3, z + .5 + math.cos(a) * q; k = f'sb_camellia_{N}side_{color}'; c.prop(px, py + .6, pz, k, (.7 if near else .8 + .25 * rnd(c)) * u, math.degrees(a), 0)
    for i in range(int(5 * r)):
        a, q = g.uniform(0, TAU), g.uniform(.6, r + 1.4); X, Z = int(round(x + math.cos(a) * q)), int(round(z + math.sin(a) * q))
        if c.is_air(X, y + 1, Z) and c.name(X, y, Z) in SOIL and c.name(X, y, Z) != 'packed_mud': c.set(X, y + 1, Z, 'pink_petals[flower_amount=%d,facing=%s]' % (1 + i % 4, one(c, 'north', 'east', 'south', 'west')) if color != 'w' else 'leaf_litter')


def sit_table(c, x, z, y=1, seats=(90, 270), cloth=None, things=(), chair='bentwood'):
    """Small round table with chairs round it and what is left on it."""
    F.table_round(c, x, y, z, 'dark_oak', cloth, 16, 13); t = y + 13 / 16 + .01
    for a in seats:
        q = math.radians(a); dx, dz = -math.sin(q), math.cos(q)                                  # chair stands on side a (yaw), looks at the table
        pa.put(c, x + .5 + dx * .95, y, z + .5 + dz * .95, 'bentwood_chair', (a + 180 + c.w.rng.uniform(-18, 18)) % 360, .59)
    for k, th in enumerate(things):
        a = k * TAU / max(1, len(things)) + .5; X, Z = x + .5 + .27 * math.cos(a) * (len(things) > 1), z + .5 + .27 * math.sin(a) * (len(things) > 1)
        if th == 'bottle': bottle(c, X, t, Z, one(c, 'green', 'brown', 'orange'))
        elif th == 'glass': bit(c, X, t, Z, 'light_blue_stained_glass', (.09, .13, .09))
        elif th == 'candle': bit(c, X, t, Z, 'yellow_candle[lit=true]', .7, bright=15)
        elif isinstance(th, tuple): put(c, X, t, Z, th[0], th[1] if len(th) > 1 else 0, th[2] if len(th) > 2 else None)
        else: item(c, X, t, Z, th, .32, 40 * k, True)


# ------------------------------------------------------------------ lie of the land
ROAD = [(10, 75), (16, 77), (22, 81), (23, 92), (20, 108), (14, 124), (12, 146), (11, 166), (12, 184), (15, 197)]              # from the town to the quay
LANE = [(20, 103), (8, 101), (-6, 99), (-16, 99), (-16, 108)]                                               # to the golden boy
WEST = [(-16, 99), (-30, 97), (-46, 92), (-57, 85), (-58, 75)]
NORTH = [(-26, 75), (-26, 86), (-20, 97)]                                                                   # the lane between theatre and dentist


def land(w):
    """Plots first: everything else reads its heights from here."""
    w.level(-71, 101, 2, 159, 64, 'grass_block', clear_to=30, skirt=7)
    w.level(28, 80, 72, 117, 68, 'grass_block', clear_to=30, skirt=5)
    w.level(2, 78, 16, 91, 68, 'grass_block', clear_to=20, skirt=3)


# ------------------------------------------------------------------ El Nino de Oro
def garden(c, dead):
    """The zoological garden: local x -17..17, z 0 (gate wall, north) .. 48, floor y 0. Drawn twice; the second time everything is over."""
    w = c.w; r = w.rng; wear = .92 if dead else .22; sch = 'ocre'; CX, CZ = -1, 20
    # ground
    if dead: patch(c, -17, 1, 17, 47, 0, [('coarse_dirt', 2), ('rooted_dirt', 1), ('podzol', 1.5), ('grass_block', 3), ('moss_block', 1)], 4, 5)
    else: patch(c, -17, 1, 17, 47, 0, [('grass_block', 1.6), ('coarse_dirt', 1), ('packed_mud', 3), (SAND, 2.6)], 4, 5)
    pave = {'polished_granite': 5, 'bricks': 2, 'mud_bricks': 1, 'granite': 1} if not dead else {'polished_granite': 3, 'granite': 2, 'mud_bricks': 2, 'coarse_dirt': 2, 'moss_block': 1}
    c.mix(-3, 0, 1, 1, 0, 12, pave); c.mix(-3, 0, 28, 1, 0, 34, pave); c.mix(8, 0, 9, 10, 0, 47, pave); c.mix(-1, 0, 43, 9, 0, 45, pave); c.mix(-1, 0, 45, 1, 0, 48, pave)
    dance_floor(c, CX, CZ, dead)
    # walls round the garden
    for a in ((-18, 0, -12, 0, 'n'), (12, 0, 18, 0, 'n'), (18, 0, 18, 48, 'e'), (-18, 48, 18, 48, 's')) + (() if dead else ((-18, 0, -18, 48, 'w'),)):
        A.wall(c, *a[:4], 1, 5, 'cal', sch, wear, a[4], plinth=1); c.fill(a[0], 6, a[1], a[2], 6, a[3], 'mud_brick_slab' if dead else 'brick_slab')
    if dead:
        for x, z in [(x, 48) for x in range(-16, 17, 5)] + [(18, z) for z in range(3, 46, 6)]:
            if rnd(c) < .6: c.set(x, 6, z, 'air'); rnd(c) < .5 and c.set(x, 5, z, 'mud_brick_stairs[facing=%s]' % one(c, 'east', 'west', 'north', 'south'))
    gatehouse(c, dead, wear); lodge(c, dead, wear); concha(c, CX, 38, dead); beasts(c, dead); ocean(c, dead)
    # the back gate to the river
    c.clear(-1, 1, 48, 1, 4, 48); c.fill(-2, 1, 48, -2, 5, 48, 'smooth_sandstone'); c.fill(2, 1, 48, 2, 5, 48, 'smooth_sandstone')
    if dead: c.mix(-1, 1, 48, 1, 5, 48, {'bricks': 5, 'granite': 1, 'mud_bricks': 1}); c.sign(0, 3, 49, ['门已砌死', '窗也砌死', '恕不另行通知'], 'south', wood='spruce')
    else:
        c.set(-1, 4, 48, S('smooth_sandstone_stairs', facing='west', half='top')); c.set(1, 4, 48, S('smooth_sandstone_stairs', facing='east', half='top')); c.set(0, 4, 48, S('smooth_sandstone_slab', type='top'))
        for x in (-1, 1): c.set(x, 1, 48, S('spruce_fence_gate', facing='south', open=True))
        c.sign(3, 3, 49, ['后门', '给不想被', '石鸻报时', '的客人'], 'south', wood='spruce')
    # camellias, giants of the Amazon
    for i, (x, z, h, q, col) in enumerate(((-7, 10, 6, 2.6, 'p'), (6, 9, 5, 2.2, 'r'), (-9, 29, 5, 2.4, 'w'), (7, 32, 6, 2.6, 'p'), (-10, 45, 7, 2.8, 'r'), (5, 45, 5, 2.2, 'w'), (4, 3 + 7, 4, 1.8, 'w'))):
        if i < 6: camellia(c, x, 0, z, h + dead, q + .4 * dead, col, 2, 3, dead)
    T = ((-8, 14, (200, 320), 'red', ('bottle', 'glass', 'glass', ('playing_cards', 0, .16))), (-8, 26, (120, 300), None, (('dominoes', 0, .2), 'glass')), (4, 30, (0, 120, 240), 'yellow', ('bottle', 'bottle', 'glass', 'candle')), (8, 12, (180, 300), None, (('coffee_cup',), ('book_stack', 40, .3), 'candle')), (8, 27, (30, 150), 'cyan', (('sb_ices', 0, .3), 'glass')))
    if dead:                                                                    # the same five tables on the same five spots, after the last guest
        for k, (x, z, a, cl, th) in enumerate(T):
            sit_table(c, x, z, 1, (), ('light_gray', None, 'light_gray', None, 'gray')[k], (th[0], 'glass') if k != 4 else ('glass',))
            for j, q in enumerate(a): u = math.radians(q + 25); c.prop(x + .5 - math.sin(u) * 1.25, 1.27, z + .5 + math.cos(u) * 1.25, 'bentwood_chair', .59, q + 70 * j, 90 if j != 1 else -90)
        c.shape(CX - 7, 1, CZ - 7, CX + 7, 1, CZ + 7, lambda X, Y, Z: (np.hypot(X - CX, Z - CZ) > 3.4) & (np.hypot(X - CX, Z - CZ) < 6.9) & (A.noise(X, 0 * X, Z, 2.1, 41) > .58), {'leaf_litter[segment_amount=3]': 2, 'leaf_litter[segment_amount=2,facing=west]': 1, 'leaf_litter[segment_amount=4,facing=east]': 1}, only=['air'])
        for k in range(14): a, q = r.uniform(0, TAU), r.uniform(3.4, 6.6); bit(c, CX + .5 + q * math.cos(a), 1.01, CZ + .5 + q * math.sin(a), 'pink_petals[flower_amount=%d]' % (2 + k % 3), .9, 90 * k)
    tufts(c, -17, 7, 17, 47, 0, .4 if dead else .1, ('short_dry_grass', 'fern', 'bush', 'short_dry_grass', 'short_grass', 'dead_bush') if dead else ('short_grass', 'fern', 'bush'), .26 if dead else .06, mask=(lambda x, z: math.hypot(x - CX, z - CZ) > 7) if dead else None)
    if not dead:
        for x, z, a, cl, th in T: sit_table(c, x, z, 1, a, cl, th)
        c.sound_spot(CX + .5, 2, CZ + .5, 'event.gramophone_foxtrot', 1400, 24, .8)
        c.emit(CX + .5, 6, CZ + .5, 'cherry_leaves', (9, 1, 12), 0, 1, 9, 40)
    else: c.emit(CX + .5, 5, CZ + .5, 'pale_oak_leaves', (9, 1, 12), 0, 1, 14, 40); c.sound_spot(CX + .5, 2, CZ + .5, 'place.wind_low', 720, 18, .5)


def dance_floor(c, cx, cz, dead):
    """Round open-air floor in sixteen rays under a sky of coloured bulbs; at the end the grave in its middle."""
    R = 7.4
    def pat(X, Y, Z):
        dx, dz = X - cx, Z - cz; q = np.hypot(dx, dz); a = (np.arctan2(dz, dx) / TAU * 16 + .5) % 2 < 1
        s = np.where(q > 6.6, S('polished_blackstone_bricks'), np.where(q > 5.7, S('smooth_sandstone'), np.where(q > 2.6, np.where(a, S('red_terracotta'), S('smooth_quartz')), np.where(q > 1.6, S('yellow_terracotta'), S('polished_deepslate')))))
        s = np.where(q < .6, S('raw_gold_block'), s)
        if dead:
            n = A.noise(X, 0 * X, Z, 2.2, 9); s = np.where(n > .74, S('coarse_dirt'), np.where((n > .6) & (s == S('smooth_quartz')), S('calcite'), np.where((n > .6) & (s == S('red_terracotta')), S('stripped_mangrove_wood'), np.where((n < .3) & (s == S('smooth_quartz')), S('diorite'), s))))
        return s
    c.shape(cx - 8, 0, cz - 8, cx + 8, 0, cz + 8, lambda X, Y, Z: np.hypot(X - cx, Z - cz) <= R, pat)
    posts = [(cx + round(9.2 * math.cos(math.radians(a))), cz + round(9.2 * math.sin(math.radians(a)))) for a in (-61, -20, 20, 61, 119, 160, 200, 241)]; N = len(posts); pole = 'mangrove_fence'
    for i, (x, z) in enumerate(posts):
        c.set(x, 0, z, 'smooth_sandstone'); c.set(x, 1, z, 'sandstone_wall' if not dead else 'mossy_cobblestone_wall'); c.fill(x, 2, z, x, 6 if not (dead and i % 4 == 1) else 3, z, pole)
        if not dead: c.set(x, 7, z, 'lantern')
    top = lambda i, y=6.75: (posts[i % N][0] + .5, y, posts[i % N][1] + .5)
    if not dead:
        for i in range(N): strung(c, top(i), top(i + 1))
        for i in range(4): strung(c, top(i, 6.95), top(i + 4, 6.95), 'sb_bulbs_long')
        F.lamp(c, cx, 4, cz, 13)
        people.put(c, cx - 1.0, 1, cz + .6, 'townsman_a', yaw=-80, hat=False); people.put(c, cx + .1, 1, cz + .8, 'townswoman_b', yaw=100, hat=False)
        return
    for i in (0, 2, 4, 7): x, y, z = top(i, 6.6); s = 1.5; c.prop(x + 1.2, 5.9, z, 'sb_bulbs_dead', s, float(c.w.rng.uniform(0, 360)), extra='{view_range:1.2f}')
    # the grave: she went down in her chair; the slab, the mound, the flowers
    c.shape(cx - 4, 0, cz - 4, cx + 4, 0, cz + 4, lambda X, Y, Z: np.hypot(X - cx, (Z - cz) * 1.1) <= 3.1, {'coarse_dirt': 2, 'rooted_dirt': 3})
    c.shape(cx - 3, 1, cz - 3, cx + 3, 1, cz + 3, lambda X, Y, Z: np.hypot(X - cx, Z - cz) <= 1.1, {'coarse_dirt': 1, 'rooted_dirt': 3})
    for a in (22.5, 67.5): c.block_display(cx + .5, 1.0, cz + .5, 'rooted_dirt', (2.35, .97, 2.35), a, extra='{brightness:{sky:15,block:0},view_range:.8f}'); c.block_display(cx + .5, 1.0, cz + .5, 'coarse_dirt', (3.5, .5, 3.5), a + 22.5, extra='{brightness:{sky:15,block:0},view_range:.8f}')
    pa.put(c, cx + .5, 1.98, cz + .6, 'wicker_rocking_chair', 180 + 10, 1.12)
    e = '{brightness:{sky:15,block:0}}'
    put(c, cx + .5, 1.0, cz + .5, 'sb_wreath', 0, extra=e)                       # as high as a knee, open towards the slab
    camellia(c, cx + 1, 0, cz + 4, 5, 2.3, 'p', 1, 3, True); c.shape(cx - 1, 3, cz + 1, cx + 2, 4, cz + 3, lambda X, Y, Z: (X - cx - .4) ** 2 + (Z - cz - 2.6) ** 2 < 2.6, {'azalea_leaves[persistent=true]': 3, 'flowering_azalea_leaves[persistent=true]': 1}, only=['air'])
    for dx, y, dz, k, s_ in ((.0, 4.1, .62, 'r', .7), (1.05, 3.5, .7, 'p', .8), (-1.0, 3.6, .75, 'w', .7)): put(c, cx + .5 + dx, y, cz + .5 + dz, 'sb_camellia_big_side_' + k, 185, s_ / 1.45, extra=e)
    c.fill(cx - 1, 1, cz - 4, cx + 1, 1, cz - 3, S('smooth_stone_slab')); c.text(cx + .5, 1.53, cz - 3.0, ['庇拉尔·特尔内拉', '数到一百四十五就不数了'], .62, 180, -90, '#3b2f2a', extra='{view_range:.5f}')
    for x, z, n in ((-2, -3, 3), (2, -3, 2), (-3, -1, 1), (3, 0, 3), (-3, -2, 2), (3, -2, 1)): c.is_air(cx + x, 1, cz + z) and c.set(cx + x, 1, cz + z, 'white_candle[candles=%d,lit=true]' % n)
    for x, z in ((-3, -4), (4, -2), (-5, 3)): c.is_air(cx + x, 1, cz + z) and c.set(cx + x, 1, cz + z, 'lantern')
    for x, z, a in ((-.7, -1.85, 20), (.9, -1.95, 70), (.1, -2.15, 200)): put(c, cx + .5 + x, 1.03, cz + .5 + z, 'sb_jewels', a, .42, extra='{brightness:{sky:15,block:4}}')
    for i in range(4):                                                          # eight men, ropes still lying there
        a = math.radians(45 + 90 * i); x, z = cx + .5 + 2.6 * math.cos(a), cz + .5 + 2.6 * math.sin(a); X, Z = cx + .5 + 6 * math.cos(a + .2), cz + .5 + 6 * math.sin(a + .2)
        A.rope(c, (x, 1.06, z), (X, 1.05, Z), 0, 'stripped_oak_log', .06); A.rope(c, (X, 1.05, Z), (X + .9, 1.05, Z - .8), 0, 'stripped_oak_log', .06)


def gatehouse(c, dead, wear):
    """The false front with the golden boy on top; west Pilar's room, east the cloakroom."""
    w = c.w; sch = A.scheme('ocre'); H = 7
    c.clear(-12, 1, 0, 12, 12, 7)
    A.wall(c, -12, 0, 12, 0, 1, H, 'cal', 'ocre', wear, 'n', plinth=1); A.wall(c, -4, 0, 4, 0, 1 + H, 3, 'cal', sch.upper(), wear, 'n', plinth=0)
    A.wall(c, -12, 6, 12, 6, 1, 5, 'cal', 'ocre', wear, 's')
    for x, s in ((-12, 'w'), (12, 'e')): A.wall(c, x, 0, x, 6, 1, 5, 'cal', 'ocre', wear, s)
    for x in (-3, 3): c.fill(x, 1, 1, x, 5, 5, 'stripped_birch_wood'); c.fill(x, 1, 1, x, 1, 5, 'stripped_mangrove_log')
    T = 'smooth_sandstone'
    for x in (-12, -4, 4, 12): c.fill(x, 1, -1, x, H + (3 if abs(x) == 4 else 0), -1, T); c.fill(x, 1, -1, x, 2, -1, 'stripped_mangrove_log'); c.set(x, H + (4 if abs(x) == 4 else 1), -1, T + '_slab')
    for a, b in ((-11, -5), (5, 11)): c.fill(a, H, -1, b, H, -1, S(T + '_stairs', facing='south', half='top')); c.fill(a, H + 1, -1, b, H + 1, 0, T + '_slab')
    c.fill(-3, H, -1, 3, H, -1, S(T + '_stairs', facing='south', half='top')); c.fill(-3, H + 3, -1, 3, H + 3, -1, S(T + '_stairs', facing='south', half='top')); c.fill(-4, H + 4, 0, 4, H + 4, 0, T); c.fill(-3, H + 4, -1, 3, H + 4, -1, T + '_slab')
    for x, f in ((-5, 'east'), (5, 'west')): c.set(x, H + 2, 0, T); c.set(x, H + 3, 0, S(T + '_stairs', facing=f)); c.set(x + (1 if x > 0 else -1), H + 2, 0, S(T + '_stairs', facing=f))
    c.fill(-1, H + 5, 0, 1, H + 5, 0, T); c.fill(-1, H + 6, 0, 1, H + 6, 0, T); [c.fill(-1, H + 6, z, 1, H + 6, z, S(T + '_stairs', facing=f, half='top')) for z, f in ((-1, 'south'), (1, 'north'))]
    # passage
    for z in (0, 6):
        c.clear(-2, 1, z, 2, 4, z); c.set(-2, 4, z, S(T + '_stairs', facing='west', half='top')); c.set(2, 4, z, S(T + '_stairs', facing='east', half='top'))
        c.fill(-3, 1, z, -3, 5, z, T); c.fill(3, 1, z, 3, 5, z, T); c.fill(-2, 5, z, 2, 5, z, T)
    A.roof(c, [(-13, 1, 13, 8)], 6, 'zinc' if not dead else 'zinc_rojo', .25, lean='n', ridge=None, wear=.3 if not dead else .8)
    for x in (-12, -8, -3, 3, 8, 12): c.fill(x, 1, 7, x, 5, 7, 'mangrove_fence')
    c.fill(-12, 5, 7, 12, 5, 7, S('stripped_spruce_log', axis='x'))
    c.fill(-11, 0, 1, 11, 0, 7, 'polished_andesite'); c.mix(-2, 0, 0, 2, 0, 7, {'polished_granite': 4, 'bricks': 1})
    ceiling(c, -2, 1, 2, 5, 5, 'birch_planks', 'mangrove', 'x', 2)
    yn = 1 + H
    if not dead:
        put(c, .5, H + 7, -.3, 'sb_golden_boy', 180, 1.75); put(c, .5, H + 1.02, -.93, 'sb_sign_nino', 180, 1.98)
        strung(c, (-3.5, 5.6, -1.25), (4.5, 5.6, -1.25))
        c.set(0, 4, 3, S('lantern', hanging=True))
    else:
        c.prop(6.2, 1.62, -3.6, 'sb_golden_boy', 1.75, 74, -84); put(c, .3, H + .75, -1.06, 'sb_sign_nino', 180, 1.98); roll(c, 7)
        c.mix(-2, 1, 0, 2, 4, 0, {'bricks': 6, 'granite': 1, 'mud_bricks': 2}); c.clear(1, 1, 0, 1, 2, 0); c.set(2, 1, 0, 'brick_slab'); c.set(1, 3, 0, 'brick_slab[type=top]')
        for x, y, z, k in ((1, 1, -2, 'bricks'), (3, 1, -2, 'brick_slab'), (2, 1, -3, 'brick_slab'), (0, 1, 2, 'brick_slab')): c.set(x, y, z, k)
        c.sign(-1, 3, -1, ['停业', '小姐们回家', '动物也是'], 'north', wood='spruce')
    # openings
    for x in (-9, 7):
        if dead: c.mix(x, 2, 0, x + 1, 4, 0, {'bricks': 5, 'mud_bricks': 2})
        else: A.window_reja(A.face(c, x + 1, 2, 0, 'n'), 2, 3, 'ocre', 'wood', pots=True)
    for x in (-3, 3):
        if dead and x > 0: c.mix(x, 1, 3, x, 2, 3, {'bricks': 5, 'mud_bricks': 2})
        else: c.door(x, 1, 3, 'west' if x < 0 else 'east', 'mangrove', open=dead); c.set(x, 3, 3, S('acacia_trapdoor', facing='east', open=True))
    for x in (-8, 7):
        if not dead or x < 0: c.fill(x, 2, 6, x + 1, 3, 6, 'mangrove_fence' if not dead else 'air')
        else: c.mix(x, 2, 6, x + 1, 3, 6, {'bricks': 5, 'mud_bricks': 2})
    pilar_room(c, dead); cloakroom(c) if not dead else None
    # her place at the entrance
    c.mix(-11, 0, -5, 11, 0, -1, {'polished_granite': 5, 'bricks': 1, 'granite': 1} if not dead else {'granite': 2, 'coarse_dirt': 2, 'moss_block': 1})
    if not dead:
        for x in (-11, -4): c.fill(x, 1, -5, x, 4, -5, 'mangrove_fence')
        A.roof(c, [(-11, -6, -4, -1)], 5, 'teja', .25, lean='s', ridge=None); c.set(-5, 4, -4, S('lantern', hanging=True)); c.set(-8, 4, -4, S('lantern', hanging=True)); c.set(-8, 5, -4, 'spruce_planks') if c.is_air(-8, 5, -4) else None; c.set(-5, 5, -4, 'spruce_planks') if c.is_air(-5, 5, -4) else None
        F.rug(c, -9, -4, -6, -3, 1, 'sb_plum', 'stripes')
        pa.put(c, -7.2, 1.04, -3.1, 'wicker_rocking_chair', 192, 1.12); people.put(c, -7.2, 1.76, -3.15, 'pilar_old', yaw=192, sit=True)
        F.table_round(c, -9, 1, -4, 'dark_oak', 'purple', 16, 11); put(c, -8.5, 1.72, -3.5, 'playing_cards', 180, .2); F.oil_lamp(c, -8.3, 1.72, -3.2, .5, 11)
        put(c, -5.5, 1.03, -3.9, 'white_dog', 205, .62); put(c, -8.75, 1.72, -3.8, 'coffee_cup', 30); F.birdcage(c, -10, 4, -3, 'hanging', 0, None, 1); F.plant(c, -11, 1, -2, 'palm'); F.plant(c, -4, 1, -2, 'azalea_bush', 1.6)
        c.sign(-6, 3, -1, ['老板娘看你', '是免费的', '你看老板娘', '也是'], 'north', wood='dark_oak', color='yellow')
        A.bench(c.frame(8, 0, -2, 2), 3, 'madera'); F.plant(c, 9, 1, -2, 'fern', 2); F.plant(c, 5, 1, -2, 'crimson_roots', 1.8)
        c.sign(6, 3, -1, ['二百只石鸻', '整点报时', '本园不设钟', '也不设闹钟'], 'north', wood='dark_oak', color='yellow')
        L.bougainvillea(c, L.wall_cells(c, 9, 2, -1, 12, 6, -1, 'north'), .6, 'pink'); entrance(c); bird_clock(c)
        w.mark('nino_de_oro', *[c.ptc(-.5, 1, -11.5)[i] for i in range(3)], yaw=5, title='金童乐园', line='一百四十五岁以后，她就懒得数了。')


def entrance(c):
    """The passage, free cells x -2..2, z 1..5: tiles, the desk where one pays with a story, looking-glass, posters, birds that hold the lamps."""
    F.tiles(c, -2, 1, 2, 5, 0, 'blue', None); [c.fill(x, 0, 1, x, 0, 5, 'polished_granite') for x in (-2, 2)]
    F.counter(c, 2, 1, 1, 'west', 2, 'mangrove', ()); F.cash_register(c, 2.45, 2.1, 1.5, 'west', .62); put(c, 2.45, 2.1, 2.45, 'lottery_tickets', 90, .24); item(c, 2.2, 2.11, 2.0, 'bell', .3, 0)
    c.painting(2, 3, 2, 'west', 'macondo:carnival_queen')
    c.sign(2, 3, 4, ['门票', '一个故事', '讲得不好', '找零'], 'west', wood='dark_oak', color='yellow'); F.plant(c, 2, 1, 5, 'palm'); F.plant(c, -2, 1, 1, 'flowering_azalea_bush', 1.7)
    F.mirror_wall(c, -2, 2, 2, 'east', 1, 2, 'gold_block', 24); put(c, -1.98, 2.2, 4.5, 'sb_parrot_lamp', 270, 1.1); F.lamp(c, -2, 3, 4, 11); F.hat_stand(c, -2, 1, 5, 'hat_panama')


def bird_clock(c):
    """Forecourt, east: the only clock of the house, twelve birds and a sleeping hand."""
    c.shape(5, 0, -10, 12, 0, -4, lambda X, Y, Z: np.hypot(X - 8, Z + 7) < 2.9, 'polished_granite'); c.shape(5, 1, -10, 12, 2, -4, lambda X, Y, Z: np.hypot(X - 8, Z + 7) < 2.9, 'air'); c.shape(5, 0, -10, 12, 0, -4, lambda X, Y, Z: (np.hypot(X - 8, Z + 7) >= 2.9) & (np.hypot(X - 8, Z + 7) < 3.5), 'smooth_sandstone')
    put(c, 8.5, 1.0, -6.5, 'sb_bittern_clock', 0, 1.35); c.sign(5, 1, -7, ['石鸻钟', '十二只站岗', '指针那只', '刚睡着'], None, 4, 'dark_oak', 'yellow'); c.click(8.5, 1, -6.5, 'sb_bitterns', 3.6, .9)


def pilar_room(c, dead):
    """West room of the gatehouse, free cells x -11..-4, z 1..5: a hundred and forty-five years on eight by five blocks."""
    x0, z0, x1, z1 = -11, 1, -4, 5; band(c, x0, z0, x1, z1, 1, ['stripped_mangrove_log', 'pink_terracotta' if not dead else 'white_terracotta', 'stripped_cherry_wood' if not dead else 'mushroom_stem', 'smooth_sandstone'], 'sew')
    F.tiles(c, x0, z0, x1, z1, 0, 'sun', 'polished_granite'); ceiling(c, x0, z0, x1, z1, 5, 'spruce_planks', 'dark_oak', 'z', 3)
    if dead:
        c.replace(x0, 0, z0, x1, 0, z1, 'brown_glazed_terracotta', {'coarse_dirt': 1, 'packed_mud': 2}, .3); F.bed_brass(c, -10, 1, 1, 'south', 'light_gray', 'gray', 'waxed_exposed_copper'); F.trunk(c, -7, 1, 1, 'south', 'chest', ('{Slot:0b,id:"minecraft:paper",count:3}', '{Slot:4b,id:"minecraft:dead_bush",count:1}'))
        c.set(-11, 1, 5, 'cobweb'); c.set(-4, 4, 1, 'cobweb'); c.set(-11, 3, 1, 'cobweb'); F.side_table(c, -8, 1, 5, 'north'); bit(c, -7.5, 1.95, 5.5, 'white_candle[candles=2,lit=true]', .8, bright=15); F.mirror_wall(c, -11, 2, 3, 'east', 1, 2, 'waxed_weathered_copper', 20)
        for s in (0, .62): bit(c, -5.6 + s, 1.0, 3.2, 'brown_terracotta', (.06, .012, 1.3), 8)                    # two curved marks where a chair rocked for years
        for x, z, a in ((-6, 4.3, 20), (-7.4, 3, 100), (-9, 4.4, 200)): item(c, x, 1.01, z, 'paper', .35, a, True)
        for x, y, w_, h in ((-5.5, 1.95, .9, 1.9), (-4.5, 3.05, .84, .84), (-3.45, 2.0, .8, 1.8)): bit(c, x, y, 1.03, 'white_terracotta', (w_, h, .02)); bit(c, x, y + h + .06, 1.05, 'polished_blackstone', .05)          # pale patches where the portraits hung
        for z, y, h in ((4.5, 3.05, .84), (2.4, 2.2, 1.1)): bit(c, -10.96, y, z, 'white_terracotta', (.02, h, .84)); bit(c, -10.94, y + h + .06, z, 'polished_blackstone', .05)
        c.sign(-4, 3, 4, ['像都摘走了', '墙还记得', '谁挂在哪'], 'west', wood='spruce'); bit(c, -9.2, 1.62, 1.9, 'purple_wool', (1.1, .06, .5), 18); put(c, -6.6, 1.02, 2.2, 'playing_cards', 40, .2); put(c, -7.25, 1.95, 5.35, 'sb_camellia_big_w', 40, .16)
        c.text(-5.2, 1.03, 4.6, ['摇椅曾在此处', '两道印子，一百多年'], .32, 180, -90, '#2a201c'); F.lamp(c, -7, 3, 3, 11); F.lamp(c, -10, 3, 4, 9); c.set(-4, 1, 5, 'white_candle[candles=3,lit=true]'); return
    F.bed_canopy(c, -11, 1, 1, 'south', 'mangrove', 'white', 'purple', 'yellow', 44); F.side_table(c, -9, 1, 1, 'south', 'mangrove', 'drawer'); F.oil_lamp(c, -8.5, 1.95, 1.5, .5); item(c, -8.75, 1.96, 1.7, 'gold_nugget', .2, 0, True)
    F.wardrobe(c, -6, 1, 5, 'north', 'mangrove', ('yellow', 'red', 'purple')) ; F.trunk(c, -11, 1, 3, 'south', 'chest', ('{Slot:0b,id:"minecraft:leather_boots",count:1}', '{Slot:2b,id:"minecraft:paper",count:17}', '{Slot:4b,id:"minecraft:pink_petals",count:3}'))
    F.table_round(c, -7, 1, 3, 'dark_oak', 'red', 16, 12); put(c, -6.5, 1.77, 3.5, 'playing_cards', 90, .22); F.chair(c, -8, 1, 3, 'east', 'velvet', 'dark_oak', 'purple')
    F.shelf(c, -11, 3, 5, 'north', ('clock', 'pink_petals', F.bottle(0xC93C6A))); F.shelf(c, -10, 3, 5, 'north', (F.bottle(0x7DAD62), 'gold_nugget', 'feather')); F.plant(c, -11, 1, 5, 'fern', 1.6)
    c.painting(-6, 2, 1, 'south', 'macondo:colonel_portrait'); c.painting(-5, 3, 1, 'south', 'macondo:lottery_divine_providence'); c.painting(-5, 2, 1, 'south', 'minecraft:plant'); c.painting(-4, 2, 1, 'south', 'macondo:saint_b')
    c.painting(-11, 3, 4, 'east', 'macondo:ursula_portrait'); F.mirror_wall(c, -4, 2, 1, 'west', 1, 2, 'gold_block', 22); c.set(-8, 4, 4, S('lantern', hanging=True)); F.birdcage(c, -5, 4, 4, 'hanging', 0, None, 2)
    F.divider(c, -9, 1, 4, 'south', 2, 'purple_terracotta', 'mangrove'); c.sign(-4, 3, 2, ['已满：145', '其余年份', '请记在', '别人账上'], 'west', wood='dark_oak', color='yellow'); F.lamp(c, -6, 4, 2, 8)


def cloakroom(c):
    """East room, free cells x 4..11, z 1..5: what guests hand in at the gate."""
    x0, z0, x1, z1 = 4, 1, 11, 5; band(c, x0, z0, x1, z1, 1, ['stripped_mangrove_log', 'orange_terracotta', 'stripped_acacia_wood', 'smooth_sandstone'], 'sew'); F.tiles(c, x0, z0, x1, z1, 0, 'diamond', 'polished_andesite'); ceiling(c, x0, z0, x1, z1, 5, 'birch_planks', 'mangrove', 'z', 3)
    F.counter(c, 6, 1, 3, 'west', 3, 'mangrove', (0,)); F.scales(c, 6.5, 2.1, 2.4, .8); c.set(6, 1, 1, 'air')
    F.hat_stand(c, 4, 1, 1, 'hat_panama'); F.hat_stand(c, 4, 1, 5, 'hat_vueltiao')
    for i, h in enumerate(('hat_straw', 'hat_fez', 'pith_helmet')): F.prop(c, 8.5 + i, 3.02, 5.62, h, .5, 180)
    c.fill(8, 2, 5, 10, 2, 5, S('dark_oak_slab', type='top')); put(c, 8.5, 1, 5.5, 'umbrella_closed', 0, .42); put(c, 8.9, 1, 5.6, 'umbrella_closed', 60, .42); pa.put(c, 9.8, 1, 5.4, 'suitcase', 170); pa.put(c, 10.6, 1, 5.5, 'suitcase_gypsy', 200, .5)
    F.shop_shelves(c, 11, 1, 3, 'west', 3, 3, 'mangrove', 'general', None); c.painting(9, 2, 1, 'south', 'macondo:cinema_poster_b')
    put(c, 10.6, 1, 1.6, 'rifles_stack', 0, .42); c.sign(6, 3, 5, ['寄存处', '枪支 帽子', '婚姻', '概不丢失'], 'north', wood='dark_oak', color='yellow'); F.wall_lamp(c, 5, 3, 1, 'south', 'oil'); c.set(8, 4, 3, S('lantern', hanging=True)); put(c, 6.4, 2.1, 4.4, 'dentures_glass', 270, .17); F.rug(c, 4, 2, 5, 4, 1, 'sb_moss', 'stripes'); F.lamp(c, 9, 4, 3, 9)
    # what nobody came back for
    pa.put(c, 8.0, 1, 2.0, 'daguerreotype_camera', 40, .86); put(c, 9.3, 1, 3.2, 'rooster_fighting', 60); pa.put(c, 7.7, 1, 3.9, 'trunk_stack', 200, .62); F.rug(c, 8, 2, 10, 4, 1, 'green'); c.sign(8, 3, 1, ['无人认领', '斗鸡一只', '战争一场'], 'south', wood='dark_oak', color='yellow')
    for k, (x, z) in enumerate(((8.2, 4.5), (8.6, 4.55))): item(c, x, 1.18, z, 'leather_boots', .42, 180 + 14 * k)


def lodge(c, dead, wear):
    """East side: a long tiled house behind a porch: the bar (z 8..17) and three rooms (doors at z 21, 28, 35) that belong to the parrots."""
    c.clear(9, 1, 7, 17, 9, 40); A.floor(c, 9, 8, 10, 39, 0, 'ladrillo'); cuts = (7, 16, 17, 24, 25, 32, 33, 39)
    for z in cuts: A.wall(c, 11, z, 17, z, 1, 5, 'cal', 'ocre', wear, 'n' if z < 20 else 's', plinth=1)
    A.wall(c, 11, 16, 11, 39, 1, 5, 'cal', 'turquesa', wear, 'w', plinth=1); c.fill(19, 0, 6, 19, 0, 40, 'stone_bricks'); A.wall(c, 19, 6, 19, 40, 1, 5, 'cal', 'ocre', wear, 'e', plinth=1)
    A.roof(c, [(8, 6, 19, 40)], 6, 'teja' if not dead else 'teja_vieja', .5, wear=.9 if dead else .3, eave='spruce'); c.fill(12, 5, 8, 17, 5, 38, 'spruce_planks')
    for z in range(8, 40, 4): c.set(9, 1, z, 'smooth_sandstone'); c.fill(9, 2, z, 9, 4, z, 'mangrove_fence'); c.set(9, 0, z, 'stone_bricks')
    c.fill(9, 5, 7, 9, 5, 39, S('stripped_spruce_log', axis='z')); c.fill(10, 5, 7, 10, 5, 39, 'air')
    for z in range(10, 39, 4): c.set(10, 5, z, S('stripped_spruce_log', axis='x')); not dead and c.set(10, 4, z, S('lantern', hanging=True))
    for i, (d, W) in enumerate(((20, 22), (28, 30), (35, 37))):
        if dead: c.mix(11, 1, d, 11, 2, d, {'bricks': 5, 'granite': 1, 'mud_bricks': 2}); c.mix(11, 2, W, 11, 3, W, {'bricks': 5, 'mud_bricks': 2}); c.fill(10, 1, d, 10, 1, d, 'brick_slab')
        else:
            c.door(11, 1, d, 'east', ('warped', 'dark_oak', 'pale_oak')[i]); c.set(11, 3, d, S('acacia_trapdoor', facing='west', open=True)); A.window_shutters(A.face(c, 11, 2, W, 'w'), 1, 2, ('ocre', 'crema', 'rosa')[i], flowers=('poppy', 'fern', 'allium')[i])
            c.sign(10, 3, d + 1, (['一号房', '家具会飞', '请勿惊讶'], ['二号房', '椅子有主', '请先问好'], ['三号房', '安静', '鹦鹉在读书'])[i], 'west', wood='dark_oak', color='yellow')
    if dead: bar_dead(c); [c.set(17 - k, y, z, 'cobweb') for k, y, z in ((0, 4, 8), (3, 4, 15), (5, 3, 8))]; thicket(c, 13, 1, 17, 5); return
    bar(c); kitchen(c); room_one(c); room_two(c); room_three(c); outside(c)
    for z, k in ((18, 'fern'), (24, 'flowering_azalea_bush'), (32, 'crimson_roots'), (39, 'fern')): F.plant(c, 10, 1, z, k, 1.7)
    put(c, 10.4, 1, 32.5, 'sb_parrot_r', 90)


def bar(c):
    """Open bar, free cells x 11..17, z 8..15. Everybody's bottles, nobody's bill."""
    F.tiles(c, 11, 8, 17, 15, 0, 'check', 'polished_blackstone'); band(c, 11, 8, 17, 15, 1, ['stripped_mangrove_log', 'stripped_warped_hyphae', 'stripped_warped_hyphae', 'smooth_sandstone'], 'nse'); c.fill(11, 5, 8, 11, 5, 15, S('stripped_spruce_log', axis='z'))
    for z in (8, 15): c.fill(11, 1, z, 11, 4, z, 'mangrove_fence')
    for z in (8, 11, 14): c.fill(12, 4, z, 17, 4, z, S('dark_oak_slab', type='top'))
    F.bar_counter(c, 14, 1, 12, 'west', 6, 'mangrove', True); F.bar_back(c, 17, 1, 12, 'west', 6, 'dark_oak', '本店酒水 真的'); F.barrels(c, 17, 1, 8, 'west', 1, 2); F.water_jars(c, 17, 1, 9, 'west')
    people.put(c, 15.9, 1, 13.4, 'townsman_b', yaw=90); people.put(c, 13.3, 1.95, 10.5, 'aureliano_babilonia', yaw=-90, sit=True)
    t = 2.12; put(c, 14.5, t, 14.9, 'gramophone', 90, .5); c.click(14.5, t, 14.9, 'mac_gramophone', .9, 1); put(c, 14.45, t, 10.5, 'parchments', 250, .34); bottle(c, 14.6, t, 11.0, 'orange'); put(c, 14.5, t, 12.6, 'sb_parrot_y', 70); put(c, 14.5, t, 11.6, 'mango_basket', 0, .36)
    F.fan(c, 13, 4, 12); F.prop(c, 16.4, 4.98, 9.4, 'banana_stem', 1.1, 0, True); F.birdcage(c, 16, 4, 13, 'hanging', 0, None, 3)
    c.sign(12, 3, 8, ['今日特供', '昨天的酒', '明天的账'], 'south', wood='dark_oak', color='yellow'); c.painting(14, 2, 8, 'south', 'macondo:ice_factory_poster'); c.painting(13, 2, 15, 'north', 'macondo:cotes_raffle')
    sit_table(c, 12, 9, 1, (90, 180), 'yellow', ('bottle', 'glass', ('chess_board', 0, .2))); F.lamp(c, 12, 4, 12, 13); F.lamp(c, 15, 3, 13, 10)


def kitchen(c):
    """Behind the bar, free cells x 13..17, z 1..6: two soups, one for the guests and one for the caimans."""
    c.fill(13, 0, 1, 17, 0, 6, 'polished_andesite'); c.clear(13, 1, 1, 17, 6, 6); A.floor(c, 13, 1, 17, 6, 0, 'cocina')
    c.fill(13, 5, 1, 17, 5, 6, 'spruce_planks'); c.fill(14, 6, 1, 17, 6, 5, S('polished_andesite_slab')); [c.fill(13, 4, z, 17, 4, z, S('dark_oak_slab', type='top')) for z in (3, 5)]
    c.clear(16, 1, 7, 16, 2, 7); c.door(16, 1, 7, 'north', 'mangrove', open=True); c.set(16, 3, 7, S('acacia_trapdoor', facing='south', open=True))
    F.stove(c, 15, 1, 1, 'south', 5, 'bricks', 'calcite', 'dark_oak'); F.pantry(c, 13, 1, 5, 'east', 3, 'spruce'); F.kitchen_table(c, 15, 1, 4, 'south', 2, 1)
    for z, l in ((3, ['客人的汤', '请勿弄反']), (5, ['鳄鱼的汤', '真的', '请勿弄反'])): c.set(17, 1, z, 'cauldron'); bit(c, 17.5, 1.72, z + .5, 'orange_terracotta' if z == 3 else 'green_terracotta', (.74, .05, .74)); c.sign(17, 2, z, l, 'west', wood='spruce')
    F.shelf_row(c, 17, 3, 4, 'west', 3, 1, 'mangrove', ('bread', 'cooked_cod', 'honey_bottle', 'potato', F.bottle(0xD94F6A), 'sweet_berries'), 1.); F.sack(c, 17.4, 1, 4.5, 'maize', .8, 20); F.prop(c, 14.4, 3.95, 5.4, 'fish_string', .8, 0, True); F.prop(c, 16.2, 3.95, 5.6, 'banana_stem', .8, 0, True)
    hang(c, 15, 3, 3); F.lamp(c, 14, 3, 6, 9); c.fill(15, 6, 1, 15, 9, 1, 'bricks'); c.set(15, 10, 1, 'brick_slab'); c.emit(15.5, 10.8, 1.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 10, 70); put(c, 15.1, 1, 5.7, 'mango_basket', 0, .55); put(c, 15.6, 2.06, 4.4, 'sb_parrot_b', 200, .62); c.emit(15.5, 2.6, 1.6, 'white_smoke', (.6, .1, .1), .005, 1, 12, 16)


def thicket(c, x0, z0, x1, z1):
    """A shut yard that belongs to the bamboo."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.clear(x, 1, z, x, 10, z); c.set(x, 0, z, one(c, 'podzol', 'podzol', 'rooted_dirt', 'grass_block')); q = rnd(c)
            if q < .42: h = 4 + int(rnd(c) * 6); [c.set(x, y, z, 'bamboo[age=1,leaves=%s]' % ('large' if y > h - 2 else 'small' if y > h - 4 else 'none')) for y in range(1, h + 1)]
            elif q < .6: c.set(x, 1, z, 'fern')
            elif q < .7: c.tall(x, 1, z, 'large_fern')
            else: c.set(x, 1, z, 'leaf_litter[segment_amount=%d]' % (1 + int(rnd(c) * 4)))


def outside(c):
    """The long wall along the road to the quay (x 19, outer face x 20): pilasters, vents, a painted advertisement, flowers over the top."""
    T = 'smooth_sandstone'
    for z in (6, 14, 23, 32, 40): c.fill(20, 1, z, 20, 5, z, T); c.set(20, 1, z, 'stripped_mangrove_log'); c.set(20, 0, z, 'stone_bricks')
    for z in (10, 11, 36, 37): c.set(19, 3, z, S('mangrove_trapdoor', facing='east', open=True)); c.set(20, 2, z, S(T + '_slab', type='top')); c.set(20, 4, z, S(T + '_slab'))
    c.text(20.03, 3.15, 18.7, ['金童乐园', '动物都比客人规矩'], 3.0, 270, 0, '#8e2a22', extra='{view_range:2.0f}'); c.text(20.03, 3.2, 27.6, ['两百只石鸻报时', '请勿对表'], 2.7, 270, 0, '#22427d', extra='{view_range:2.0f}')
    L.bougainvillea(c, L.wall_cells(c, 20, 3, 33, 20, 7, 39, 'east'), .55, 'magenta'); L.bougainvillea(c, L.wall_cells(c, 20, 2, 7, 20, 6, 9, 'east'), .5, 'white'); A.bench(c.frame(20, 0, 25, 3), 3, 'madera')


def bar_dead(c):
    F.tiles(c, 11, 8, 17, 15, 0, 'check', 'polished_blackstone'); c.replace(11, 0, 8, 17, 0, 15, ['calcite', 'polished_blackstone'], {'coarse_dirt': 1, 'packed_mud': 1, 'moss_block': 1}, .25); c.fill(11, 5, 8, 11, 5, 15, S('stripped_spruce_log', axis='z'))
    band(c, 11, 8, 17, 15, 1, ['mud_bricks', 'cyan_terracotta', 'white_terracotta', 'mushroom_stem'], 'nse')
    for z in range(10, 16): c.set(14, 1, z, S('spruce_planks') if z % 3 else S('barrel', facing='west'))
    F.shelf_row(c, 17, 2, 12, 'west', 5, 2, 'dark_oak', ('glass_bottle', 'glass_bottle', 'decorated_pot'), .45); put(c, 14.5, 2, 11.5, 'gramophone', 120, .5); c.set(14, 2, 14, 'white_candle[candles=1,lit=true]')
    for x, z, a in ((12.5, 10.5, 40), (12.7, 14.3, 190), (12.4, 12.3, 300)): c.prop(x, 1.32, z, 'bentwood_chair', .65, a, 90)
    for x, z in ((12, 12), (15, 9), (16, 14)): bottle(c, x + .4, 1, z + .6, one(c, 'green', 'brown')); item(c, x + .7, 1.01, z + .2, 'feather', .4, 77 * z, True)
    c.sign(15, 3, 8, ['欠账一笔', '勾销', '连同墙壁'], 'south', wood='spruce'); F.lamp(c, 14, 4, 12, 8); c.clear(13, 5, 13, 14, 8, 14)


def room_one(c):
    """Room 1, free cells x 12..17, z 18..23: everything in it is a parrot. Four hold up the canopy, three carry the table, one the lamp, five the coats."""
    c = c.frame(0, 0, -1); x0, z0, x1, z1 = 12, 19, 17, 24; band(c, x0, z0, x1, z1, 1, ['dark_prismarine', 'lime_terracotta', 'stripped_birch_wood', 'smooth_quartz']); F.tiles(c, x0, z0, x1, z1, 0, 'star', 'polished_andesite'); ceiling(c, x0, z0, x1, z1, 5, 'warped_planks', 'dark_oak', 'x', 2, 1)
    F.bed_brass(c, 17, 1, 21, 'west', 'white', 'lime')                          # bed against the east wall, seen from the door
    for x, z, k in ((17.72, 20.86, 'g'), (17.72, 23.14, 'b'), (15.86, 20.86, 'r'), (15.86, 23.14, 'y')): put(c, x, 1, z, 'sb_post_' + k, 90, .98)
    A.cloth(c, (17.95, 2.93, 22), (15.6, 2.93, 22), 2.7, ('lime_wool', 'white_wool', 'yellow_wool', 'white_wool', 'lime_wool'), .1, 3, .05, .54)
    for q in range(9): bit(c, 15.62, 2.62 - .07 * (q % 2), 20.78 + .305 * q, ('lime_wool', 'white_wool', 'yellow_wool')[q % 3], (.04, .28 + .07 * (q % 2), .3))
    F.wardrobe(c, 12, 1, 19, 'south', 'spruce', ('lime', 'white', 'cyan')); put(c, 13.0, 3.62, 19.5, 'sb_parrot_g', 340, .8); F.washbasin(c, 15, 1, 19, 'south'); put(c, 17.25, 1, 19.6, 'macaw_perch', 50, .85)
    put(c, 14.0 + .45, 1, 24.0, 'sb_parrot_table', 200, 1.12); put(c, 14.3, 1.92, 23.9, 'plate_setting', 200, .3); F.oil_lamp(c, 14.75, 1.92, 24.25, .5); F.chair(c, 13, 1, 23, 'east', 'cane', yaw=30)
    put(c, 15.4, 2.75, 24.98, 'sb_parrot_hooks', 180, .95); put(c, 14.0, 2.35, 19.02, 'sb_parrot_lamp', 0, 1.1); F.lamp(c, 14, 3, 19, 11)
    F.rug(c, 13, 21, 14, 22, 1, 'sb_sea', 'medallion'); F.chandelier(c, 14, 4, 21, 'brass', 0, 6); F.lamp(c, 16, 4, 22, 8); F.lamp(c, 12, 3, 24, 7)
    for x, z, a in ((14.4, 22.6, 30), (15.2, 20.4, 130), (13.4, 20.6, 260)): item(c, x, 1.02, z, 'feather', .38, a, True)
    c.sign(17, 3, 24, ['床柱若开口', '请装作睡着'], 'north', wood='warped'); c.painting(12, 3, 20, 'east', 'minecraft:plant'); put(c, 16.4, 1.62, 22, 'mango_basket', 0, .3)


def room_two(c):
    """Room 2, free cells x 12..17, z 26..31: a red parlour; four parrots play dominoes and will not be disturbed."""
    x0, z0, x1, z1 = 12, 26, 17, 31; band(c, x0, z0, x1, z1, 1, ['dark_oak_planks', 'red_terracotta', 'red_terracotta', 'yellow_terracotta']); A.floor(c, x0, z0, x1, z1, 0, 'tablas'); ceiling(c, x0, z0, x1, z1, 5, 'dark_oak_planks', 'mangrove', 'z', 2, 1); F.rug(c, 13, 27, 16, 30, 1, 'persian')
    F.table_round(c, 14, 1, 28, 'mangrove', 'red', 16, 12); put(c, 14.5, 1.77, 28.5, 'dominoes', 20, .3)
    for x, z, f, k, a in ((14, 27, 'south', 'r', 0), (14, 29, 'north', 'g', 180), (13, 28, 'east', 'b', 270), (15, 28, 'west', 'y', 90)): F.chair(c, x, 1, z, f, 'velvet', 'dark_oak', ('red', 'green', 'blue', 'yellow')['rgby'.index(k)]); put(c, x + .5, 1.52, z + .5, 'sb_parrot_' + k, a, .68)
    F.sofa(c, 14, 1, 31, 'north', 3, 'red'); put(c, 13.4, 1.62, 31.4, 'sb_parrot_g', 190); F.chest_of_drawers(c, 17, 1, 29, 'west', 'dark_oak', 2, True); F.clock(c, 17, 1, 26, 'west', 'case'); put(c, 17.4, 3.52, 26.5, 'sb_parrot_b', 90, .5)
    F.pictures(c, 14, 2, 26, 'south', 'still'); F.chandelier(c, 14, 4, 28, 'crystal', 0, 6); F.wall_lamp(c, 17, 3, 31, 'west'); put(c, 12.5, 1, 26.5, 'water_pipe', 30, .55); c.sign(12, 3, 31, ['先飞者输', '已僵持三年'], 'north', wood='mangrove'); F.plant(c, 16, 1, 31, 'fern', 1.5); item(c, 13.2, 1.03, 30.4, 'feather', .4, 210, True)


def room_three(c):
    """Room 3, free cells x 12..17, z 34..38: hammock, books, a lectern. The parrot reads Sanskrit aloud and skips the hard words."""
    x0, z0, x1, z1 = 12, 34, 17, 38; band(c, x0, z0, x1, z1, 1, ['spruce_planks', 'light_blue_terracotta', 'clay', 'smooth_quartz']); F.tiles(c, x0, z0, x1, z1, 0, 'brick', 'polished_andesite'); ceiling(c, x0, z0, x1, z1, 5, 'pale_oak_planks', 'spruce', 'x', 2, 1)
    F.bookcase(c, 17, 1, 35, 'west', 3, 3, 'spruce', .4); F.book_piles(c, 17, 1, 38, 1, 1, .9); F.desk(c, 14, 1, 34, 'south', 'spruce', ('oil_lamp',)); F.chair(c, 14, 1, 35, 'north', 'cane'); put(c, 14.5, 1.95, 35.45, 'sb_parrot_y', 180, .6)
    c.lectern(12, 1, 37, 'east', '鹦鹉读书记', '三号房', ['第一页\n\n梵文。跳过。', '第二页\n\n还是梵文。\n鹦鹉说它懂，\n但今天嗓子不好。', '第三页\n\n有人在页边写：\n“我只是来看石鸻的。”']); put(c, 12.5, 2.35, 36.55, 'sb_parrot_b', 300, .6)
    F.hammock(c, 14, 1, 37, 'south', 'white', 4); put(c, 15.9, 1, 37.6, 'book_stack', 30, .45); item(c, 14.2, 1.98, 37.5, 'feather', .3, 20, True)
    F.pictures(c, 14, 2, 38, 'north', 'map'); c.painting(12, 2, 36, 'east', 'macondo:anatomy_chart'); c.set(15, 4, 35, S('lantern', hanging=True)); F.wall_lamp(c, 16, 3, 34, 'south', 'oil'); F.birdcage(c, 13, 4, 35, 'hanging', 0, None, 1); F.rug(c, 13, 36, 15, 37, 1, 'sb_indigo', 'stripes'); c.set(12, 1, 34, 'decorated_pot'); F.lamp(c, 14, 4, 37, 8)


def concha(c, cx, cz, dead):
    """Orchestra shell opening north to the dance floor: rays of coral, cream and gold inside, turquoise outside."""
    R = 6.6; cz0 = cz + 1
    c.shape(cx - 7, 1, cz - 4, cx + 7, 1, cz + 6, lambda X, Y, Z: (np.hypot((X - cx) / 7.2, (Z - cz0) / 5.6) <= 1), 'bricks'); c.shape(cx - 7, 1, cz - 4, cx + 7, 1, cz + 6, lambda X, Y, Z: (np.hypot((X - cx) / 6.4, (Z - cz0) / 4.9) <= 1), {'spruce_planks': 3, 'oak_planks': 1})
    ins = {'c': 'stripped_acacia_wood', 'q': 'smooth_sandstone', 'g': 'yellow_terracotta', 't': 'stripped_warped_hyphae'} if not dead else {'c': 'terracotta', 'q': 'mushroom_stem', 'g': 'mud_bricks', 't': 'cyan_terracotta'}
    def shell(ro): return lambda X, Y, Z: (Z >= cz0 - 1.2) & (Y >= 1.5) & (np.sqrt((X - cx) ** 2 + (Y - 2) ** 2 + ((Z - cz0) * 1.25) ** 2) <= ro)
    ys, zs, xs = np.mgrid[2:10, cz0 - 1:cz0 + 7, cx - 8:cx + 9]; q = np.sqrt((xs - cx) ** 2 + (ys - 2) ** 2 + ((zs - cz0) * 1.25) ** 2); m = (q <= R + .45) & (q > R - .62); a = np.degrees(np.arctan2(ys - 1.5, xs - cx))
    k = np.floor((a + 7.5) / 15).astype(int) % 3; s = np.where(k == 0, S(ins['c']), np.where(k == 1, S(ins['q']), S(ins['g'])))
    outer = (q > R - .02) & (zs > cz0 + .5); s = np.where(outer, S(ins['t']), s)
    if dead: m &= ~((A.noise(xs + 400, ys, zs, 2.6, 5) > .66) & (ys > 4))
    c.paint(xs[m], ys[m], zs[m], lambda X, Y, Z: s[m])
    rim = (np.abs(np.hypot(xs - cx, ys - 2) - R - .3) < .62) & (zs == cz0 - 1); c.paint(xs[rim], ys[rim], zs[rim], 'smooth_quartz' if not dead else 'mushroom_stem')
    c.set(cx, 9, cz0 - 1, 'smooth_quartz'); c.set(cx, 10, cz0 - 1, 'waxed_oxidized_lightning_rod[facing=up]')
    c.fill(cx - 1, 1, cz - 5, cx + 1, 1, cz - 5, S('brick_stairs', facing='south'))
    if dead:
        put(c, cx - 1.6, 2, cz + 1.2, 'accordion', 200, .36); c.prop(cx + 2.6, 2.33, cz + .6, 'bentwood_chair', .65, 70, 90); [c.set(cx + x, 2, cz + z, k) for x, z, k in ((3, 2, 'leaf_litter[segment_amount=4]'), (-3, 1, 'leaf_litter[segment_amount=3]'), (0, 2, 'cobweb'), (-4, 2, 'brown_mushroom'))]; return
    P0 = [(cx + .5 + (R + .3) * math.cos(t), 2.5 + (R + .3) * math.sin(t), cz0 - 1.1) for t in np.linspace(.15, math.pi - .15, 13)]
    for i, p in enumerate(P0): bit(c, p[0], p[1] - .12, p[2] + .02, one(c, 'red_concrete', 'yellow_concrete', 'light_blue_concrete', 'lime_concrete', 'orange_concrete'), .26, 45, 15, 1.2)
    F.lamp(c, cx, 5, cz0 + 1, 15); F.lamp(c, cx - 3, 3, cz0, 12); F.lamp(c, cx + 3, 3, cz0, 12)
    people.put(c, cx - 1.1, 2, cz - 1.0, 'worker', yaw=172, hat='vueltiao', hand='accordion'); people.put(c, cx + 2.7, 2, cz + 1.5, 'townsman_b', yaw=184, hat='panama', hand='{id:"minecraft:stick",count:1}')
    put(c, cx + 2.6, 2, cz + .5, 'sb_drums', 184); c.prop(cx - 3.4, 2 + 1.0, cz + .8, 'sb_bass', 1.02, 160, -7); [put(c, cx + x, 2, cz + z, 'sb_stand', a) for x, z, a in ((-2.4, -.4, 330), (.9, -.7, 15))]
    for x in (-3, -1.4, .2, 1.8, 3.4): put(c, cx + x + .3, 2, cz - 2.75, 'sb_shell', 0, .58); F.lamp(c, int(cx + x), 2, cz - 3, 9) if c.is_air(int(cx + x), 2, cz - 3) else None
    F.chair(c, cx - 4, 2, cz + 2, 'north', 'cane'); put(c, cx - 3.5, 2.5, cz + 2.5, 'sb_parrot_g', 170); F.chair(c, cx + 5, 2, cz + 1, 'north', 'cane'); put(c, cx + 5.5, 2.5, cz + 1.5, 'accordion', 170, .36); F.prop(c, cx + .5, 2, cz + 3.6, 'gramophone', 1.5, 180); F.rug(c, cx - 2, cz - 1, cx + 1, cz, 2, 'persian')
    c.sign(cx + 3, 1, cz - 5, ['乐队只会三首', '够用一辈子'], 'north', wood='dark_oak', color='yellow')
    c.sound_spot(cx + .5, 3, cz + .5, 'event.accordion', 1100, 22, .8)


def beasts(c, dead):
    """West side: the bitterns' pen (z 8..21), the rattlesnakes (z 23..29), herons (z 31..37) and caimans (z 39..46)."""
    g = c.w.rng; fence = 'waxed_copper_bars' if not dead else 'waxed_oxidized_copper_bars'
    # bitterns: two hundred
    patch(c, -17, 8, -11, 21, 0, [('sand', 3), ('packed_mud', 1), ('coarse_dirt', 1)] if not dead else [('coarse_dirt', 2), ('podzol', 1), ('packed_mud', 2)], 3, 21)
    for z in (7, 22): c.fill(-16, 1, z, -11, 4, z, 'barrier'); [put(c, -15 + 3.02 * k, 1 + 2.0 * j, z + .5, 'sb_mesh', 0, 1.0) for k in (0, 1) for j in ((0,) if dead else (0, 1))]
    c.fill(-10, 1, 8, -10, 4, 21, 'barrier')
    for z0, n in ((8, 4), (13, 4), (18, 4)): [put(c, -9.5, 1 + (4 - n) * j, z0 + n / 2, 'sb_mesh', 90, n / 3) for j in (0,)] if not (dead and z0 == 13) else None
    for z in (7, 12, 17, 22): c.fill(-10, 1, z, -10, 5, z, 'spruce_fence'); c.fill(-17, 5, z, -11, 5, z, S('stripped_spruce_log', axis='x'))
    c.fill(-10, 5, 7, -10, 5, 22, S('stripped_spruce_log', axis='z')); c.fill(-17, 1, 7, -17, 5, 7, 'spruce_fence'); c.fill(-17, 1, 22, -17, 5, 22, 'spruce_fence')
    A.roof(c, [(-17, 7, -13, 22)], 6, 'palma' if not dead else 'palma_gris', .5, lean='w', ridge=None, fringe=False)
    c.clear(-10, 1, 14, -10, 2, 14); c.door(-10, 1, 14, 'west', 'waxed_weathered_copper' if not dead else 'waxed_oxidized_copper', open=dead)
    for z in range(9, 21, 4): c.fill(-17, 2, z, -17, 2, z + 2, S('spruce_slab', type='top')); c.fill(-17, 1, z, -17, 1, z + 2, 'hay_block[axis=x]')
    c.set(-12, 1, 10, 'water_cauldron[level=3]') if not dead else c.set(-12, 1, 10, 'cauldron'); c.set(-12, 1, 19, S('composter', level=3))
    if not dead:
        n = 0
        for i in range(25):
            if i < 20: x, z, y = -15.6 + 2.0 * (i % 3) + .3 * g.random(), 8.9 + 1.95 * (i // 3) + .3 * g.random(), 1
            elif i < 23: x, z, y = -16.5, 10.5 + 4 * (i - 20), 3
            else: x, z, y = -15.4, 11.5 + 6.5 * (i - 23), 7.3
            put(c, x, y, z, 'sb_bitterns_' + 'abc'[i % 3], (0, 90, 180, 270)[i % 4] + g.uniform(-15, 15) if i < 20 else 90, .84 if i < 20 else .7); n += 8
        c.sign(-9, 3, 12, ['石鸻', '二百只', '整点齐鸣', '误差：一只'], 'east', wood='dark_oak', color='yellow'); c.sound_spot(-13.5, 2, 15, 'place.village_morning', 640, 14, .8); c.click(-9.4, 1, 11.5, 'sb_bitterns', 1, 2)
    else:
        for x, z in ((-13, 10), (-15, 17), (-12, 15), (-16, 12)): item(c, x + .5, 1.01, z + .5, 'feather', .45, 60 * x, True); c.set(x, 1, z + 1, 'short_dry_grass') if c.name(x, 0, z + 1) != 'sand' else None
        c.sign(-9, 3, 12, ['石鸻', '零只', '此刻不知', '是几点'], 'east', wood='spruce')
    thicket(c, -17, 1, -13, 6)
    # rattlesnakes with twelve rattles
    c.fill(-17, 1, 23, -11, 1, 29, 'air'); patch(c, -17, 23, -11, 29, 0, [('red_sand', 2), ('sand', 3), ('coarse_dirt', 1)], 2.5, 31)
    for a in ((-17, 23, -11, 23), (-17, 29, -11, 29), (-11, 23, -11, 29)): c.fill(a[0], 1, a[1], a[2], 1, a[3], 'mud_bricks'); c.fill(a[0], 2, a[1], a[2], 3, a[3], 'glass_pane' if not dead else 'air'); c.fill(a[0], 4, a[1], a[2], 4, a[3], S('dark_oak_slab')) if not dead else None
    u = 0 if dead else 1                                                        # alive they lie one block higher, at the height of a visitor's eyes
    if u: patch(c, -16, 24, -12, 28, 1, [('red_sand', 2), ('sand', 3), ('coarse_dirt', 1)], 2.5, 33)
    for x, z, h in ((-16, 24, 2), (-13, 28, 1), (-15, 27, 1)): c.set(x, u, z, 'sand'); c.fill(x, 1 + u, z, x, h + u, z, 'cactus')
    ball(c, -14, 1 + u, 25, 1.2, .9, .9, 'granite', .4); c.set(-16, 1 + u, 28, S('stripped_jungle_log', axis='x')); c.set(-12, u, 26, 'sand'); c.set(-12, 1 + u, 26, 'dead_bush')
    if not dead:
        for x, y, z, a in ((-13.6, 3.05, 25.4, 260), (-15.5, 3, 28.5, 290), (-11.6, 2, 28.4, 250), (-14.4, 2, 27.4, 280), (-11.7, 2, 25.2, 262), (-13.4, 2, 24.5, 330)): put(c, x, y, z, 'snake', a, .52)
        item(c, -14.6, 2.02, 26.3, 'bone', .4, 40, True)
        c.sign(-10, 1, 26, ['响尾蛇', '十二节', '听见第十三节', '就快跑'], 'east', wood='dark_oak', color='yellow'); F.lamp(c, -14, 4, 26, 11)
    else:
        c.sign(-10, 1, 25, ['响尾蛇', '已不响'], 'east', wood='spruce'); [c.set(x, 2, 23, 'glass_pane') for x in (-16, -13)]
        for x, z in ((-12, 27), (-15, 24)): bit(c, x + .5, 1, z + .5, 'bone_block[axis=x]', (.6, .08, .08), 40 * z)
    # water: herons north, caimans south
    lag = lambda X, Z: ((X + 13.4) / 4.3) ** 2 + ((Z - 34) / 3.2) ** 2 < 1 + .13 * np.sin(X * 2 + Z); cai = lambda X, Z: ((X + 14) / 3.6) ** 2 + ((Z - 43) / 3.4) ** 2 < 1 + .15 * np.sin(X * 1.7 - Z)
    for f, bed in ((lag, 'sand'), (cai, 'mud')):
        c.shape(-17, -2, 30, -8, 1, 47, lambda X, Y, Z: f(X, Z) & (Y == -2), bed); c.shape(-17, -1, 30, -8, 0, 47, lambda X, Y, Z: f(X, Z), 'water' if not dead else 'air')
        if dead: c.shape(-17, -1, 30, -8, -1, 47, lambda X, Y, Z: f(X, Z), {'mud': 3, 'packed_mud': 3, 'coarse_dirt': 1, 'moss_block': 1})
    ring = lambda f: (lambda X, Y, Z: ~f(X, Z) & (f(X + 1, Z) | f(X - 1, Z) | f(X, Z + 1) | f(X, Z - 1) | f(X + 1, Z + 1) | f(X - 1, Z - 1)))
    c.shape(-17, 0, 30, -8, 0, 38, ring(lag), {'smooth_quartz': 3, 'calcite': 2, 'diorite': 1} if not dead else {'calcite': 1, 'mushroom_stem': 1, 'mossy_cobblestone': 2}); c.shape(-17, 0, 39, -8, 0, 47, ring(cai), {'mud': 2, 'packed_mud': 1, 'mossy_cobblestone': 1})
    c.fill(-17, 0, 38, -9, 0, 38, 'mud_bricks'); c.fill(-17, 1, 38, -9, 1, 38, 'spruce_fence'); c.fill(-9, 1, 39, -9, 1, 47, 'spruce_fence'); c.fill(-17, 1, 47, -9, 1, 47, 'spruce_fence')
    if dead:
        for x, z in ((-14, 42), (-12, 44)): bit(c, x + .5, 0, z + .5, 'bone_block[axis=x]', (1.6, .14, .14), 30 * x); [bit(c, x + .2 + .25 * k, 0, z + .5, 'bone_block', (.07, .4, .5), 30 * x) for k in range(4)]
        return
    for x, z, n, a in ((-14.5, 33, 'heron_white', 60), (-12.2, 35.2, 'heron_pink', 300), (-11, 32.4, 'sb_heron_red', 200), (-15.6, 35.4, 'sb_heron_blue', 320), (-12.7, 32.2, 'sb_heron_violet', 120), (-10.4, 35.3, 'sb_heron_gold', 270), (-16.2, 33.4, 'sb_heron_coral', 330), (-9.4, 33.2, 'heron_pink', 240)): put(c, x, -.3, z, n, a, .58)
    for x, z in ((-15, 34), (-12, 36), (-10, 34), (-13, 31)): c.name(x, 0, z) == 'water' and c.set(x, 1, z, 'lily_pad')
    ball(c, -13, 0, 34, 1.3, .8, 1, 'smooth_quartz', .3)
    for x, y, z, a, s in ((-14.6, .52, 42.2, 285, 1.0), (-12.2, .5, 44.4, 200, .9), (-16.2, 1, 45.9, 250, .8), (-11, 1.0, 41, 60, .85)): put(c, x, y, z, 'crocodile', a, s)
    c.set(-15, 1, 44, 'lily_pad') if c.name(-15, 0, 44) == 'water' else None
    for x, z, k in ((-17, 36, 'elephant'), (-17, 40, 'elephant'), (-8, 37, 'fern')): L.elephant_ear(c, x, 0, z, .8) if k == 'elephant' else c.set(x, 1, z, 'fern') if c.name(x, 0, z) in SOIL else None
    c.sign(-8, 1, 41, ['凯门鳄', '胖得像猪', '脾气也像'], None, 12, 'dark_oak', 'yellow'); c.sign(-8, 1, 35, ['彩色苍鹭', '颜色是', '自己选的'], None, 12, 'dark_oak', 'yellow')


def ocean(c, dead):
    """South-east corner: the smallest ocean in the world, with its painted waves and its only inhabitant."""
    x0, z0, x1, z1 = 10, 41, 17, 47; c.clear(9, 1, 40, 17, 6, 47)
    c.fill(x0, 0, 40, x1, 0, z1, 'sand'); c.fill(x0, -1, 40, x1, -1, z1, 'sandstone'); c.fill(x0, -2, 40, x1, -2, z1, 'sandstone')
    sea = lambda X, Z: (X >= 12) & (X <= 17) & (Z >= 42) & (Z <= 47) & ((X - 12) + (47 - Z) * .5 > 1.2 + .8 * np.sin(Z * 1.4))
    if not dead: c.shape(x0, -1, z0, x1, 0, z1, lambda X, Y, Z: sea(X, Z), 'water'); c.shape(x0, -2, z0, x1, -2, z1, lambda X, Y, Z: sea(X, Z), {'light_blue_terracotta': 2, 'sand': 2, 'prismarine': 1})
    else: c.shape(x0, 0, z0, x1, 0, z1, lambda X, Y, Z: sea(X, Z), 'air'); c.shape(x0, -1, z0, x1, -1, z1, lambda X, Y, Z: sea(X, Z), {'sand': 3, 'light_blue_terracotta': 1, 'packed_mud': 1})
    c.fill(18, 1, 40, 18, 5, 47, 'light_blue_terracotta'); c.fill(10, 1, 48, 17, 5, 48, 'light_blue_terracotta')
    n = 'sb_mural_old' if dead else 'sb_mural_sea'; put(c, 17.94, 1.0, 44, n, 90, 2.66); put(c, 14, 1.0, 47.94, 'sb_mural_oldnight' if dead else 'sb_mural_night', 180, 2.66); c.fill(18, -2, 40, 18, 0, 48, 'sandstone'); c.fill(9, -2, 48, 18, 0, 48, 'sandstone')
    for z in (40,): c.fill(10, 1, z, 17, 1, z, 'smooth_quartz_slab')
    c.set(9, 1, 41, 'smooth_quartz_slab')
    if dead: c.sign(12, 1, 41, ['海洋', '因故取消'], None, 8, 'spruce'); item(c, 14.5, .02, 45.5, 'turtle_scute', .5, 30, True); return
    put(c, 13.2, 1.0, 42.1, 'turtle_gold', 300, .5); c.sign(10, 1, 41, ['世界最小', '的海洋', '东墙是白天', '南墙是晚上'], None, 6, 'dark_oak', 'yellow'); pa.put(c, 10.7, 1, 43.4, 'suitcase', 80, .4); F.chair(c, 10, 1, 44, 'east', 'wicker')
    item(c, 15.2, 1.05, 45.2, 'oak_boat', .7, 60)
    for x, z, k in ((11, 45, 'nautilus_shell'), (12.4, 41.4, 'nautilus_shell'), (11.3, 43.6, 'heart_of_the_sea')): item(c, x + .2, 1.01, z + .2, k, .3, 40 * z, True)
    put(c, 11.2, 1, 46.6, 'crab', 230, .18); put(c, 15.7, .2, 43.8, 'fish_tropical', 200, .3); put(c, 14.6, -.2, 45.9, 'fish_tropical_red', 40, .3); c.set(17, 1, 41, 'smooth_quartz'); c.set(17, 2, 41, 'red_terracotta'); c.set(17, 3, 41, 'smooth_quartz'); c.set(17, 4, 41, 'lantern'); c.sound_spot(15, 2, 45, 'place.sea_grey', 800, 7, .5)


def nino(w):
    """Alive at x -34..2, over at x -70..-34, mirrored on the wall between them. One can step through a hole in that wall."""
    live, over = w.frame(-16, 64, 110), w.frame(-52, 64, 110, mirror=True); garden(over, True); garden(live, False)
    c = live; x = -18                                                           # the bricked arch and the hole, behind the snakes and before the herons
    c.fill(x, 1, 30, x, 4, 32, 'bricks'); c.mix(x, 1, 30, x, 4, 32, {'bricks': 5, 'granite': 1, 'mud_bricks': 2}); c.fill(x, 1, 29, x, 5, 29, 'smooth_sandstone'); c.fill(x, 1, 33, x, 5, 33, 'smooth_sandstone'); c.fill(x, 5, 30, x, 5, 32, 'smooth_sandstone'); c.clear(x, 1, 31, x, 2, 31); c.set(x, 1, 30, 'brick_slab')
    for z in (30, 31): c.set(-17, 0, z, 'polished_granite'); c.is_air(-17, 1, z) or c.set(-17, 1, z, 'air'); c.set(-19, 0, z, 'granite'); c.is_air(-19, 1, z) or c.set(-19, 1, z, 'air')
    c.sign(-17, 3, 30, ['那边是后来', '请低头'], 'east', wood='dark_oak', color='yellow')


# ------------------------------------------------------------------ the ice factory of Aureliano Triste
def pipe(c, p, q, t=.24, state='white_concrete'): A.slat(c, p, q, state, t, t, 1.0)


def dust(c, x, z, y, w=1.2, d=1., h=.12): bit(c, x, y, z, 'sand', (w, h, d), rnd(c) * 60); bit(c, x + .1, y + h, z, 'sand', (w * .6, h * .8, d * .55), rnd(c) * 60)


def ice_factory(w):
    """Brick hall (x 39..60, z 91..105, floor 69), ice store to the west, engine house with the chimney to the east, three rooms behind."""
    c = w.frame(39, 68, 91); r = w.rng; Q = 'smooth_sandstone'
    # hall
    c.clear(-10, 1, 0, 31, 20, 22); c.fill(0, 0, 0, 21, 1, 14, 'polished_andesite')
    A.room(c, 0, 0, 21, 14, 2, 8, 'brick', 'cal_tierra', .3); A.wall(c, 0, 0, 21, 0, 1, 1, 'brick', 'cal_tierra', .3, 'n')
    ro = A.roof(c, [(-1, 1, 22, 15)], 10, 'zinc', .5, gables='ns', wear=.35)
    A.roof_gables(c, ro, 's', 14, 0, 21, 10, lambda q, *a: A.wall(q, *a, 'brick', 'cal_tierra', .3, 's', plinth=0))
    # stepped gable with the big gate
    for a, b, h in ((0, 21, 11), (2, 19, 12), (4, 17, 13), (6, 15, 14), (8, 13, 16)): c.fill(a, 10, 0, b, h, 0, 'bricks')
    for a, b, h in ((0, 1, 11), (2, 3, 12), (4, 5, 13), (6, 7, 14), (14, 15, 14), (16, 17, 13), (18, 19, 12), (20, 21, 11), (8, 13, 16)): c.fill(a, h + 1, 0, b, h + 1, 0, Q); c.fill(a, h + 1, -1, b, h + 1, -1, Q + '_slab')
    c.replace(0, 2, 0, 21, 16, 0, 'bricks', {'polished_granite': 1, 'granite': 1}, .06)
    for x in (0, 6, 15, 21): c.fill(x, 1, -1, x, 11 if x in (0, 21) else 14, -1, 'bricks'); c.set(x, 1, -1, 'stone_bricks'); c.set(x, 12 if x in (0, 21) else 15, -1, Q + '_slab')
    c.fill(1, 10, -1, 5, 10, -1, S(Q + '_stairs', facing='south', half='top')); c.fill(16, 10, -1, 20, 10, -1, S(Q + '_stairs', facing='south', half='top')); c.fill(7, 7, -1, 14, 7, -1, S(Q + '_stairs', facing='south', half='top'))
    c.clear(8, 2, 0, 13, 6, 0); c.set(8, 6, 0, S(Q + '_stairs', facing='west', half='top')); c.set(13, 6, 0, S(Q + '_stairs', facing='east', half='top')); c.fill(7, 1, 0, 7, 6, 0, Q); c.fill(14, 1, 0, 14, 6, 0, Q)
    c.fill(8, 6, -1, 13, 6, -1, S('stripped_dark_oak_log', axis='x'))
    c.fill(8, 2, 1, 8, 5, 3, 'dark_oak_trapdoor[facing=east,open=true]'); c.fill(13, 2, 1, 13, 5, 3, 'dark_oak_trapdoor[facing=west,open=true]')
    c.fill(8, 1, -1, 13, 1, -1, S('stone_brick_stairs', facing='south')); c.fill(8, 1, 0, 13, 1, 0, 'polished_andesite')
    put(c, 11, 9.05, -.1, 'sb_sign_ice', 180, 2.6); A.window_round(A.face(c, 12, 12, 0, 'n'), 'cal_tierra', 'light_blue_stained_glass_pane')
    for x in (2, 17): A.window_arch(A.face(c, x + 2, 3, 0, 'n'), 3, 5, 'cal_tierra', 'round', 'light_blue_stained_glass_pane')
    for x in (3, 9, 15): A.window_arch(A.face(c, x, 6, 14, 's'), 3, 3, 'cal_tierra', 'round', 'light_blue_stained_glass_pane')
    # monitor on the ridge
    c.fill(7, 14, 1, 14, 16, 13, 'air'); c.walls(7, 14, 1, 14, 16, 14, 'stripped_spruce_log'); c.fill(8, 14, 2, 13, 16, 13, 'air')
    for x in (7, 14): c.fill(x, 15, 2, x, 15, 13, S('oak_trapdoor', facing='east', open=True)); [c.fill(x, 14, z, x, 16, z, 'stripped_spruce_log') for z in (5, 9, 13)]
    A.roof(c, [(6, 1, 15, 15)], 17, 'zinc', .5, gables='ns', ridge=None, wear=.4); c.fill(8, 17, 14, 13, 18, 14, 'stripped_spruce_log[axis=x]')
    for z in (4, 7, 10): c.fill(1, 9, z, 20, 9, z, S('stripped_spruce_log', axis='x')); [c.fill(x, 10, z, x, 13, z, 'spruce_fence') for x in (7, 14)]
    ice_hall(c); ice_store(c); engine_house(c); ice_rooms(c); ice_yard(c)
    w.mark('ice_factory', *c.ptc(10.5, 1, -9.5), yaw=0, title='特里斯特制冰厂', line='冰终于有了固定住址。')


def ice_hall(c):
    """Free cells x 1..20, z 1..13, floor 1: two brine tanks, the crane with a row of moulds, the slide to the store."""
    A.floor(c, 1, 1, 20, 13, 1, 'cemento'); c.replace(1, 1, 1, 20, 1, 13, ['polished_diorite', 'polished_tuff'], {'smooth_stone': 1, 'andesite': 1}, .25)
    for x in range(9, 13): c.fill(x, 1, 0, x, 1, 13, 'smooth_stone' if x in (9, 12) else 'polished_andesite')
    for t, (x0, x1) in enumerate(((2, 7), (14, 19))):
        z0, z1 = 3, 9; c.fill(x0, 2, z0, x1, 2, z1, 'spruce_planks'); c.fill(x0 + 1, 2, z0 + 1, x1 - 1, 2, z1 - 1, 'water'); c.fill(x0 + 1, 1, z0 + 1, x1 - 1, 1, z1 - 1, 'light_blue_terracotta')
        for z in (z0, z1): bit(c, (x0 + x1 + 1) / 2, 2.4, z + .5, 'polished_andesite', (x1 - x0 + 1.08, .1, 1.08)); bit(c, (x0 + x1 + 1) / 2, 2.96, z + .5, 'oak_planks', (x1 - x0 + 1.06, .06, 1.06))
        for x in (x0, x1): bit(c, x + .5, 2.4, (z0 + z1 + 1) / 2, 'polished_andesite', (1.08, .1, z1 - z0 - .92)); bit(c, x + .5, 2.96, (z0 + z1 + 1) / 2, 'oak_planks', (1.06, .06, z1 - z0 - .9))
        lids = [(x, z) for z in range(z0 + 1, z1) for x in range(x0 + 1, x1) if (t == 0 and z > 5) or (t == 1 and z < 6)]
        for x, z in lids: c.set(x, 3, z, 'oak_trapdoor[half=bottom,facing=%s]' % ('east' if z % 2 else 'west')) if (x + z) % 5 else c.set(x, 3, z, 'spruce_trapdoor[half=bottom,facing=north]')
        for z in range(z0 + 1, z1):
            for k in range(4):
                if (x0 + 1 + k, z) not in lids: put(c, x0 + 1.5 + k, 1.98, z + .5, 'sb_ice_can', 0, 1.12)
        X = x0 + 3; pipe(c, (X, 7.6, z0 + .2), (X, 7.6, 13.6 if t == 0 else z1), .26); pipe(c, (X, 7.6, z1 - .4), (X, 3.0, z1 - .4), .26)
        for y in (3.3, 5.2, 7.0): bit(c, X, y, z1 - .4, 'polished_andesite', (.4, .1, .4))
        c.emit(X, 3.6, 6, 'white_smoke', (1.6, .1, 2), .005, 1, 14, 30)
    pipe(c, (5, 7.6, 10.4), (20.9, 7.6, 10.4), .26); pipe(c, (17, 7.9, 4), (20.9, 7.9, 4), .26); pipe(c, (17, 7.9, 4), (17, 7.6, 4), .26)
    for x in (7.5, 10.5, 13.5, 16.5): bit(c, x, 7.42, 10.4, 'snow_block', (.5, .36, .36))
    # travelling crane over the aisle: beam, trolley, four frosted moulds in a frame
    for x in (1, 20): c.fill(x, 7, 1, x, 7, 13, S('stripped_dark_oak_log', axis='z')); [c.set(x, 6, z, S('dark_oak_stairs', facing='west' if x == 1 else 'east', half='top')) for z in (3, 7, 11)]
    pipe(c, (1, 8.3, 6.5), (21, 8.3, 6.5), .42, 'waxed_exposed_copper'); pipe(c, (1, 8.0, 6.5), (21, 8.0, 6.5), .2, 'polished_blackstone'); bit(c, 10.5, 7.6, 6.5, 'polished_blackstone', (.9, .5, .7)); bit(c, 10.5, 7.95, 6.5, 'dark_prismarine', (1.3, .5, .9))
    for x in (9.8, 11.2): A.rope(c, (x, 7.6, 6.5), (x, 5.75, 6.5), 0, 'gray_concrete', .05)
    pipe(c, (8.6, 5.7, 6.5), (12.4, 5.7, 6.5), .14, 'polished_blackstone')
    for k in range(4): put(c, 9.0 + k, 4.56, 6.5, 'sb_ice_can', 0, 1.12)
    A.rope(c, (12.2, 7.6, 6.5), (13.5, 3.4, 7.5), .1, 'stripped_oak_log', .05); c.emit(10.5, 4.4, 6.5, 'falling_water', (1.5, 0, .1), 0, 1, 16, 24)
    c.set(13, 2, 7, 'polished_blackstone_wall'); c.set(13, 3, 7, S('polished_blackstone_slab'))
    # tipping table and the slide to the store
    F.table(c, 9, 2, 11, 'south', 2, 1, 'spruce', 'trestle')
    for x in range(1, 9): c.set(x, 2, 11, S('spruce_slab', type='bottom')); bit(c, x + .5, 2.5, 11.5, 'polished_andesite', (.16, .1, .9))
    for x, a in ((2.3, 88), (4.6, 92), (7.0, 90)): c.prop(x, 2.94, 11.5, 'sb_ice_stick', 1.5, a, 90)
    c.prop(9.6, 3.35, 11.5, 'sb_ice_can', 1.5, 90, 80); dust(c, 6, 12.6, 2); dust(c, 3.4, 10.4, 2, .9, .8); dust(c, 11.6, 11.9, 2, 1.4, 1); people.put(c, 5.8, 2, 12.7, 'worker', yaw=175, hand='{id:"minecraft:tripwire_hook",count:1}')
    # what everybody may touch
    c.fill(10, 2, 2, 11, 2, 2, 'polished_andesite_slab'); pa.put(c, 11, 2.5, 2.5, 'ice_block', 180, .95); F.lamp(c, 11, 4, 2, 11); c.click(11, 2.5, 2.5, 'mac_ice', 2.2, 1.6); c.sign(13, 2, 2, ['欢迎触摸', '不收里亚尔', '也不设', '巨人把守'], None, 7, 'spruce'); c.sound_spot(11, 3, 3, 'event.ice_crackle', 420, 12, .8)
    F.blackboard(c, 1, 3, 6, 'east', 3, ('今日出冰：四十块', '路上化掉：三十九', '送到的那块：很贵'), False); c.painting(20, 4, 8, 'west', 'macondo:saint_a'); c.sign(20, 3, 8, ['本厂主保', '求凉快', '极灵'], 'west', wood='dark_oak', color='yellow'); F.wall_lamp(c, 20, 4, 9, 'west', 'oil'); put(c, 20.9, 2, 8.4, 'suitcase', 90, .5); F.hat_stand(c, 20, 2, 10, 'hat_panama')
    F.table(c, 19, 2, 11, 'south', 2, 1, 'spruce', 'trestle'); put(c, 19.2, 3.06, 11.4, 'coffee_pot', 30); put(c, 19.7, 3.06, 11.6, 'coffee_cup', 200); put(c, 20.2, 3.06, 11.25, 'bread_basket', 20, .3); put(c, 20.62, 3.06, 11.7, 'dominoes', 80, .17)
    # walls and small things
    c.painting(20, 4, 12, 'west', 'macondo:ice_factory_poster'); F.clock(c, 13, 4, 13, 'north', 'wall'); c.sign(8, 4, 13, ['严禁舔冰', '舌头粘住', '概不负责'], 'north', wood='dark_oak', color='yellow'); F.tool_rack(c, 16, 4, 13, 'north', 2, ('iron_hoe', 'iron_axe', 'shears', 'iron_shovel')); F.field_tools(c, 18, 2, 13, 'north', 2)
    F.barrels(c, 1, 2, 2, 'east', 2, 2); c.set(1, 2, 13, 'water_cauldron[level=3]'); c.set(20, 2, 2, 'barrel[facing=up]'); put(c, 20.5, 3, 2.5, 'signal_lamp', 60); F.sack(c, 19.4, 2, 1.6, 'salt'); F.sack(c, 18.4, 2, 1.7, 'salt', .9, 30); F.sack(c, 17.5, 2, 1.5, 'salt', 1, 60); c.sign(16, 3, 1, ['粗盐', '不是雪'], 'south', wood='spruce')
    for x, z in ((4, 2), (17, 12), (10, 9), (4, 12), (10, 4)): c.set(x, 8, z, S('lantern', hanging=True)) if c.name(x, 9, z) != 'air' else (c.fill(x, 9, z, x, 9, z, S('stripped_spruce_log', axis='x')), c.set(x, 8, z, S('lantern', hanging=True)))
    F.lamp(c, 10, 6, 11, 9); F.lamp(c, 3, 5, 6, 8); F.lamp(c, 18, 5, 6, 8)


def ice_store(c):
    """Thick-walled store, free cells x -8..-2, z 3..11, floor 1: blue light, sawdust, and the city of mirrors as a model."""
    c.fill(-10, 0, 1, -1, 1, 13, 'stone_bricks'); c.fill(-10, 2, 1, -1, 7, 13, 'smooth_quartz'); A.wall(c, -10, 1, -1, 1, 2, 6, 'cal', 'cal_azul', .3, 'n'); A.wall(c, -10, 1, -10, 13, 2, 6, 'cal', 'cal_azul', .3, 'w'); A.wall(c, -10, 13, -1, 13, 2, 6, 'cal', 'cal_azul', .3, 's')
    c.clear(-8, 2, 3, -2, 5, 11); patch(c, -8, 3, -2, 11, 1, [('smooth_sandstone', 1), ('birch_planks', 2), ('sandstone', 1.4)], 2.2, 61); c.fill(-10, 8, 1, -1, 8, 13, 'smooth_stone_slab')
    c.fill(-1, 2, 10, 0, 3, 11, 'air'); c.fill(-1, 1, 10, 0, 1, 11, 'polished_andesite'); c.door(0, 2, 10, 'west', 'spruce', open=False); c.set(0, 2, 11, 'spruce_slab'); c.set(-1, 2, 11, 'spruce_slab'); c.set(0, 3, 11, S('spruce_trapdoor', facing='east', open=False, half='top'))
    band(c, -8, 3, -2, 11, 2, ['blue_ice', 'packed_ice', 'packed_ice', 'blue_ice']); c.fill(-8, 6, 3, -2, 6, 11, 'packed_ice'); c.fill(-8, 7, 3, -2, 7, 11, 'smooth_quartz')
    for z in (4, 7, 10): c.fill(-7, 6, z, -3, 6, z, 'blue_stained_glass'); c.fill(-7, 7, z, -3, 7, z, 'sea_lantern')                        # slits of blue glass, lit from behind
    for z in (3, 5, 6, 8, 9, 11): c.fill(-8, 5, z, -2, 5, z, S('dark_oak_slab', type='top')) if z in (6, 9) else None
    # stacks of ice along the walls
    for x0, z0, x1, z1, h in ((-8, 3, -7, 6, 3), (-6, 3, -4, 3, 2), (-8, 9, -8, 11, 2), (-2, 3, -2, 5, 2), (-6, 11, -5, 11, 1)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(2, 2 + h - int(rnd(c) < .3)): c.set(x, y, z, one(c, 'packed_ice', 'ice', 'ice', 'blue_ice', 'packed_ice'))
    for x, y, z, a, s in ((-5, 2, 5.2, 14, .72), (-7.0, 2, 8.0, 80, .7)): pa.put(c, x, y, z, 'ice_block', a, s)
    for x, z in ((-3.4, 3.6), (-2.7, 6.6), (-2.4, 7.4)): put(c, x, 2, z, 'sb_ice_stick', 20 * x, 1.2)
    F.table(c, -5, 2, 8, 'south', 3, 2, 'spruce', 'trestle'); put(c, -4.5, 3.06, 9, 'sb_ice_town', 0, .95); c.sign(-6, 4, 11, ['镜子之城', '冰做的模型', '看完请关门'], 'north', wood='pale_oak'); F.lamp(c, -4, 4, 8, 9)
    put(c, -5.4, 4.02, 3.5, 'sb_ice_flower', 10, 1.15); F.lamp(c, -5, 4, 4, 7); F.prop(c, -3.5, 4.95, 9.8, 'fish_string', .9, 0, True)
    for x, z in ((-7, 6), (-3, 9)): c.set(x, 4, z, S('soul_lantern', hanging=True))
    for x, z, y in ((-6, 5, 4), (-3, 8, 5), (-6, 10, 4)): c.is_air(x, y, z) and F.lamp(c, x, y, z, 8)
    dust(c, -5, 6.6, 2, 1.7, 1.2); dust(c, -3, 10.6, 2, 1.2, 1); dust(c, -7, 10, 2, 1, 1); bit(c, -6.2, 2, 6.4, 'hay_block', (.8, .3, .7), 20); put(c, -3.2, 2, 11.4, 'sb_barrow', 70, .7); item(c, -5.6, 2.02, 7.3, 'tripwire_hook', .5, 40, True)
    c.emit(-5, 2.4, 7, 'snowflake', (2.6, .2, 3.4), .003, 1, 10, 20); c.sign(-2, 4, 8, ['蓝灯不是鬼', '是省油'], 'west', wood='pale_oak')
    for x, y, z in ((-8, 2, 7), (-2, 2, 6), (-3, 2, 11), (-7, 2, 11), (-8, 3, 11)): c.is_air(x, y, z) and c.set(x, y, z, 'snow[layers=%d]' % (2 + (x * z) % 4))
    c.lectern(-2, 2, 9, 'west', '出入库账', '冰库', ['周一 进四十，出四十。', '周二 进四十，出三十九。\n\n少的那块\n是我坐化的。', '周三 太阳大。\n账本也湿了。'])
    # loading door to the road
    for x in (-10, -9): c.clear(x, 2, 6, x, 4, 7)
    c.door(-9, 2, 6, 'east', 'pale_oak', 'left', True); c.door(-9, 2, 7, 'east', 'pale_oak', 'right', True); c.fill(-10, 4, 6, -9, 4, 7, 'packed_ice'); c.fill(-13, 0, 4, -11, 1, 9, 'stone_bricks'); c.fill(-13, 1, 4, -11, 1, 9, 'smooth_stone'); c.fill(-12, 1, 10, -11, 1, 10, S('stone_brick_stairs', facing='north'))
    A.roof(c, [(-14, 3, -10, 10)], 6, 'zinc', .25, lean='e', ridge=None); [c.fill(-13, 2, z, -13, 5, z, 'spruce_fence') for z in (4, 9)]; hang(c, -12, 4, 8); c.sign(-11, 4, 5, ['冰库', '随手关门', '夏天会', '自己进来'], 'west', wood='pale_oak'); F.barrels(c, -11, 2, 9, 'west', 1, 1); [put(c, -11.7 + .42 * k, 2, 4.6 + .1 * k, 'sb_ice_stick', 30 * k, 1.2) for k in range(3)]; bit(c, -11.4, 2, 4.7, 'hay_block', (1.6, .08, .9), 6)
    # outside: buttresses against the cold, a painted promise, a ladder to the coils
    for x in (-10, -5, -1): c.fill(x, 0, 14, x, 5, 14, 'smooth_sandstone'); c.set(x, 1, 14, 'stone_bricks'); c.set(x, 0, 14, 'stone_bricks'); c.set(x, 6, 14, S('smooth_sandstone_stairs', facing='north'))
    c.text(-7, 3.5, 14.04, ['冰库', '内有冬天'], 3.6, 0, 0, '#22427d', extra='{view_range:2.0f}'); c.fill(-3, 1, 14, -3, 8, 14, S('ladder', facing='south')); F.barrels(c, -8, 1, 14, 'south', 2, 1); bit(c, -2.0, 1, 14.6, 'packed_ice', (.8, .5, .6), 20); dust(c, -2.4, 15.2, 1, 1.6, 1.1)
    for x in (-8, -4): c.fill(x, 0, 0, x, 5, 0, 'smooth_sandstone'); c.set(x, 6, 0, S('smooth_sandstone_stairs', facing='south'))
    # condenser on the roof: ammonia coils in a rain of water
    for x in (-9, -2):
        for z in (3, 11): c.fill(x, 9, z, x, 12, z, 'stripped_spruce_log')
    for x in (-9, -2): c.fill(x, 12, 3, x, 12, 11, S('stripped_spruce_log', axis='z')); [c.fill(x, y, 4, x, y, 10, S('spruce_trapdoor', facing='east' if x < -5 else 'west', half='top')) for y in (10,)]
    put(c, -5.5, 9.5, 7.5, 'sb_condenser')
    c.fill(-9, 13, 3, -2, 13, 11, S('spruce_slab')); c.replace(-9, 13, 3, -2, 13, 11, 'spruce_slab', 'air', .25); c.fill(-8, 8, 4, -3, 8, 10, 'waxed_exposed_cut_copper_slab'); c.emit(-5, 11, 7.5, 'falling_water', (2.4, 1, 3.6), 0, 3, 5, 48); c.emit(-5, 13.5, 7.5, 'cloud', (2, .2, 3), .01, 1, 12, 64)
    pipe(c, (-4, 9.7, 7), (0.5, 9.7, 7), .24)


def engine_house(c):
    """Free cells x 22..30, z 2..11, floor 1: boiler, flywheel, steam engine with the ammonia pump."""
    c.fill(21, 0, 1, 31, 1, 12, 'stone_bricks'); c.clear(22, 2, 2, 30, 9, 11)
    for a in ((22, 1, 31, 1, 'n'), (22, 12, 31, 12, 's'), (31, 1, 31, 12, 'e')): A.wall(c, *a[:4], 2, 7, 'brick', 'cal_tierra', .35, a[4], plinth=1)
    ro = A.roof(c, [(22, 0, 32, 13)], 9, 'zinc_rojo', .5, lean='w', wear=.4, ridge=None)
    for z in (1, 12):
        for x in range(22, 32): t = ro.at(x, z); t > 9 and c.fill(x, 9, z, x, t - 1, z, 'bricks')
    A.floor(c, 22, 2, 30, 11, 1, 'cemento_rojo'); band(c, 22, 2, 30, 11, 2, ['stone_bricks', 'white_terracotta', 'white_terracotta', None], 'w'); [c.fill(22, 8, z, 30, 8, z, S('stripped_spruce_log', axis='x')) for z in (4, 7, 10)]
    c.clear(21, 2, 5, 21, 3, 6); c.fill(21, 4, 5, 21, 4, 6, 'smooth_sandstone'); c.door(21, 2, 5, 'east', 'dark_oak', 'left', True); c.door(21, 2, 6, 'east', 'dark_oak', 'right', True)
    for x in (24, 28): A.window_arch(A.face(c, x + 1, 4, 1, 'n'), 2, 3, 'cal_tierra', 'round', 'light_blue_stained_glass_pane')
    A.window_arch(A.face(c, 31, 4, 9, 'e'), 2, 3, 'cal_tierra', 'round', 'light_blue_stained_glass_pane'); A.door(A.face(c, 26, 2, 12, 's'), 2, 3, 'cal_tierra', 'lattice', None, True)
    # boiler, set in brick along the east side
    c.fill(28, 2, 3, 30, 3, 9, 'bricks'); c.fill(28, 4, 3, 30, 4, 9, 'waxed_cut_copper'); c.fill(29, 5, 3, 29, 5, 9, 'waxed_cut_copper'); [c.set(x, 5, z, S('waxed_cut_copper_stairs', facing=f)) for z in range(3, 10) for x, f in ((28, 'east'), (30, 'west'))]
    for z in (4.0, 6.5, 9.0): bit(c, 29.5, 4.0, z, 'polished_blackstone', (3.06, 1.06, .16)); bit(c, 29.5, 5.0, z, 'polished_blackstone', (1.9, 1.05, .16))
    c.set(29, 2, 10, 'blast_furnace[facing=south,lit=true]'); c.set(28, 2, 10, 'bricks'); c.set(30, 2, 10, 'bricks'); c.fill(28, 3, 10, 30, 3, 10, 'bricks'); c.fill(28, 4, 10, 30, 4, 10, 'waxed_copper_block')
    c.fill(29, 6, 4, 29, 7, 4, 'waxed_copper_block'); pipe(c, (29.5, 6.2, 7), (29.5, 7.2, 7), .22, 'waxed_copper_block'); pipe(c, (29.5, 7.2, 7), (25, 7.2, 7), .22, 'waxed_copper_block'); pipe(c, (25, 7.2, 7), (25, 4.0, 7), .22, 'waxed_copper_block')
    c.emit(29.5, 7, 4.5, 'white_smoke', (.1, .1, .1), .02, 1, 9, 24); F.lamp(c, 29, 3, 11, 10)
    # engine: base, prop, wheel in its pit
    c.fill(23, 2, 4, 26, 2, 5, 'smooth_stone_slab'); put(c, 25, 2.5, 5.0, 'sb_engine', 180, 1.42); put(c, 23.6, 1.7, 7.4, 'sb_flywheel', 0, 1.5); bit(c, 23.6, 2, 8.2, 'polished_andesite', (.5, 1.8, .4)); c.fill(22, 1, 7, 25, 1, 7, 'polished_blackstone')
    pipe(c, (23.6, 3.9, 6.6), (23.6, 3.9, 8.4), .2, 'polished_andesite')
    for x, y0 in ((22.4, 2.6),): pipe(c, (x, y0, 4.5), (x, 7.6, 4.5), .24); pipe(c, (x, 7.6, 4.5), (20.9, 7.6, 4.5), .24)
    [bit(c, 22.4, y, 4.5, 'snow_block', (.36, .4, .36)) for y in (4.4, 6.2)]
    put(c, 22.06, 4.2, 9.5, 'sb_gauges', 270, .9); c.sign(22, 3, 11, ['红线以内', '听天由命', '红线以外', '快跑'], 'east', wood='dark_oak', color='yellow'); F.workbench(c, 24, 2, 2, 'south', 3); F.shelf(c, 27, 4, 2, 'south', ('copper_ingot', 'bucket', F.bottle(0x3B2A10)))
    c.fill(26, 2, 11, 27, 2, 11, 'air'); [c.set(x, 2, z, 'coal_block') for x, z in ((30, 11), (30, 2))]; bit(c, 29.2, 2, 11.5, 'coal_block', (.8, .4, .7), 25); bit(c, 30.4, 3, 11.4, 'coal_block', (.6, .35, .6), 50); F.field_tools(c, 28, 2, 2, 'south', 1); c.set(27, 2, 9, 'barrel[facing=up]'); put(c, 27.5, 3, 9.5, 'oil_lamp', 0, .4); F.lamp(c, 27, 3, 9, 10)
    c.set(26, 7, 4, S('lantern', hanging=True)); c.set(25, 7, 10, S('lantern', hanging=True)); F.lamp(c, 24, 5, 9, 9); c.sound_spot(25, 3, 5, 'event.train_idle', 560, 16, .6); item(c, 26.6, 2.02, 6.2, 'iron_nugget', .3, 0, True)
    # chimney
    c.fill(32, 0, 5, 36, 3, 9, 'stone_bricks'); c.fill(32, 4, 5, 36, 4, 9, 'stone_brick_slab'); c.fill(33, 4, 6, 35, 26, 8, 'bricks')
    for x, z, f in ((34, 5, 'south'), (34, 9, 'north'), (32, 7, 'east'), (36, 7, 'west')): c.fill(x, 4, z, x, 13, z, 'bricks'); c.set(x, 14, z, S('smooth_sandstone_stairs', facing=f)); c.set(x, 25, z, S('smooth_sandstone_stairs', facing=f, half='top'))
    c.replace(32, 4, 5, 36, 26, 9, 'bricks', {'granite': 1, 'polished_granite': 1, 'mud_bricks': 1}, .12); c.fill(33, 14, 6, 35, 14, 8, 'smooth_sandstone')
    c.fill(32, 26, 5, 36, 26, 9, 'bricks'); c.fill(33, 27, 6, 35, 27, 8, 'smooth_sandstone'); [c.fill(x, 25, z, x, 25, z, S('smooth_sandstone_stairs', facing=f, half='top')) for x, z, f in ((33, 5, 'south'), (35, 5, 'south'), (33, 9, 'north'), (35, 9, 'north'), (32, 6, 'east'), (32, 8, 'east'), (36, 6, 'west'), (36, 8, 'west'))]
    c.fill(34, 24, 7, 34, 27, 7, 'air'); c.set(34, 23, 7, 'campfire[signal_fire=true]'); c.emit(34.5, 28.5, 7.5, 'campfire_signal_smoke', (.2, .1, .2), .02, 1, 6, 160); c.fill(32, 5, 7, 33, 5, 7, 'bricks')


def ice_rooms(c):
    """Behind the hall (z 15..21, floor 1): where ice cream was invented (x 1..7), the office (x 10..15), Centeno's room (x 18..22)."""
    c.fill(0, 0, 15, 23, 1, 22, 'polished_andesite'); c.clear(1, 2, 15, 22, 6, 21)
    for a in ((0, 15, 0, 22, 'w'), (23, 14, 23, 22, 'e'), (0, 22, 23, 22, 's'), (21, 14, 23, 14, 'n')): A.wall(c, *a[:4], 2, 5, 'brick', 'cal_tierra', .35, a[4], plinth=1)
    for x in (8, 9, 16, 17): c.fill(x, 2, 15, x, 6, 21, 'smooth_quartz')
    A.roof(c, [(-1, 15, 24, 23)], 7, 'zinc', .25, lean='n', ridge=None, wear=.5)
    for x, h in ((5, 'left'), (12, 'left'), (19, 'left')): c.clear(x, 2, 14, x, 3, 14); c.door(x, 2, 14, 'south', 'dark_oak', h, open=x == 19); c.set(x, 4, 14, S('acacia_trapdoor', facing='south', open=True))
    c.clear(16, 2, 20, 17, 3, 20); c.door(16, 2, 20, 'east', 'dark_oak')
    # invention of ice cream
    x0, z0, x1, z1 = 1, 15, 7, 21; band(c, x0, z0, x1, z1, 2, ['light_blue_terracotta', 'pink_terracotta', 'smooth_sandstone', 'smooth_quartz'], 'sew'); F.tiles(c, x0, z0, x1, z1, 1, 'blue', 'smooth_quartz'); ceiling(c, x0, z0, x1, z1, 6, 'pale_oak_planks', 'spruce', 'x', 3, 1)
    c.fill(3, 3, 22, 5, 4, 22, 'air'); ice_window(c); put(c, 4.5, 6.0, 23.05, 'sb_sign_ices', 0, 1.0); c.fill(2, 3, 23, 2, 4, 23, 'warped_trapdoor[facing=south,open=true]'); c.fill(6, 3, 23, 6, 4, 23, 'warped_trapdoor[facing=south,open=true]')
    F.kitchen_table(c, 4, 2, 18, 'south', 3, 1); [put(c, x, 2, z, 'sb_ice_tub', a) for x, z, a in ((1.6, 20.4, 20), (2.6, 21.3, 130), (1.5, 21.6, 260))]; put(c, 3.4, 3.07, 18.5, 'sb_ices', 0, .42); put(c, 5.4, 3.07, 18.3, 'sb_ice_tub', 0, .4)
    F.shelf_row(c, 1, 4, 17, 'east', 3, 1, 'spruce', (F.bottle(0xD94F6A), F.bottle(0xF0B030), F.bottle(0x7DAD62), F.bottle(0xF08030), F.bottle(0xFFF4DC), F.bottle(0x8A2C5A)), 1.); F.shelf_row(c, 1, 3, 17, 'east', 3, 1, 'spruce', ('honey_bottle', 'sugar', 'cocoa_beans', 'melon_slice', 'glow_berries', 'decorated_pot'), .95)
    pa.put(c, 7.5, 2, 16.6, 'mango_basket', 0, .8); F.crates(c, 7, 2, 17, 1, 2, 1, 'orange'); F.prop(c, 6.6, 5.9, 20.4, 'banana_stem', 1.2, 0, True); F.washbasin(c, 7, 2, 20, 'west', 'spruce', False); F.water_jars(c, 1, 2, 15, 'south'); F.pan(c, 3.2, 4.4, 15.05); F.pan(c, 3.7, 4.2, 15.05, .3)
    c.sign(7, 4, 18, ['番石榴：卖完', '椰子：卖完', '冬天：没人', '认得出来'], 'west', wood='dark_oak', color='white'); c.set(4, 5, 17, S('lantern', hanging=True)); c.lectern(3, 2, 15, 'south', '试味记录', '森特诺', ['第一次\n\n番石榴汁忘在模子里过夜。\n早上它站起来了。', '第二次\n\n加糖。\n全家打了一下午喷嚏，\n说好吃。', '第三次\n\n神甫问这算不算斋戒。\n我说水而已，\n只是想通了。']); F.lamp(c, 5, 5, 20, 9); F.chair(c, 4, 2, 19, 'north', 'stool'); c.painting(7, 4, 16, 'west', 'minecraft:plant'); F.clock(c, 7, 3, 21, 'west', 'cuckoo'); F.ladder_towel(c, 7, 2, 15, 'south'); F.pan(c, 4.2, 4.5, 15.05, .26); F.wall_lamp(c, 2, 4, 21, 'north', 'oil'); F.rug(c, 3, 19, 5, 20, 2, 'sb_rose', 'stripes')
    item(c, 2.6, 2.02, 18.8, 'orange_dye', .3, 0, True); c.emit(2.2, 3.4, 20.8, 'snowflake', (.4, .1, .4), .003, 1, 20, 14)
    # office
    c0 = c; c = c0.frame(1, 0, 0); x0, z0, x1, z1 = 9, 15, 14, 21; band(c, x0, z0, x1, z1, 2, ['dark_oak_planks', 'green_terracotta', 'stripped_birch_wood', 'smooth_sandstone'], 'sew'); A.floor(c, x0, z0, x1, z1, 1, 'tablas_z'); ceiling(c, x0, z0, x1, z1, 6, 'spruce_planks', 'dark_oak', 'x', 3, 1)
    A.window_shutters(A.face(c, 11, 3, 22, 's'), 2, 2, 'cal_azul', flowers='fern'); F.rug(c, 10, 17, 13, 19, 2, 'persian'); F.desk(c, 13, 2, 21, 'north', 'dark_oak', ()) ; F.swivel_chair(c, 13, 2, 20, 'south'); put(c, 13.6, 3.07, 21.4, 'typewriter', 180); F.oil_lamp(c, 14.2, 3.07, 21.5, .5)
    F.table(c, 11, 2, 18, 'south', 3, 1, 'dark_oak', 'plain');
    for x in range(8): bit(c, 10.25 + .36 * x, 3.05, 18.5, 'spruce_planks', (.09, .03, .4))
    for z in (18.38, 18.62): bit(c, 11.5, 3.08, z, 'polished_andesite', (2.8, .04, .04))
    for k, (x, col) in enumerate(((10.5, 'black_concrete'), (10.98, 'yellow_concrete'), (11.4, 'yellow_concrete'), (11.82, 'yellow_concrete'))): bit(c, x, 3.16, 18.5, col, (.36, .2 if k else .16, .22)); bit(c, x, 3.12, 18.5, 'polished_blackstone', (.3, .05, .26))
    bit(c, 10.38, 3.32, 18.5, 'polished_blackstone', (.08, .16, .08)); bit(c, 10.6, 3.32, 18.5, 'black_concrete', (.16, .14, .22)); [item(c, x, 3.07, z, 'paper', .34, a, True) for x, z, a in ((12.4, 18.3, 30), (12.6, 18.7, 80))]
    F.map_wall(c, 9, 4, 18, 'east') ; F.safe(c, 9, 2, 21, 'north'); put(c, 9.5, 3.25, 21.4, 'money_bundle', 160, .2); F.filing_cabinet(c, 14, 2, 15, 'south', 2); F.hat_stand(c, 9, 2, 15, 'hat_straw'); F.bookcase(c, 14, 2, 18, 'west', 2, 2, 'dark_oak', .5); c.painting(13, 4, 15, 'south', 'macondo:timetable')
    c.set(11, 5, 17, S('lantern', hanging=True)); F.fan(c, 12, 5, 19) ; c.sign(13, 3, 15, ['下一步', '铁路', '预算：再说'], 'south', wood='dark_oak', color='yellow'); F.lamp(c, 12, 5, 21, 8); pa.put(c, 14.5, 4.05, 18.0, 'book_stack', 90, .35)
    # Centeno's room: hammock, the pick beside it, nobody
    c = c0.frame(2, 0, 0); x0, z0, x1, z1 = 16, 15, 20, 21; band(c, x0, z0, x1, z1, 2, ['spruce_planks', 'light_gray_terracotta', 'mushroom_stem', 'smooth_quartz'], 'sew'); A.floor(c, x0, z0, x1, z1, 1, 'tablas'); ceiling(c, x0, z0, x1, z1, 6, 'spruce_planks', 'spruce', 'x', 3, 1)
    F.hammock(c, 18, 2, 18, 'south', 'white', 5); bit(c, 18.3, 2.74, 18.4, 'white_wool', (.7, .08, .5), 8); put(c, 18.2, 2, 19.35, 'sb_ice_pick', 120, .62); c.set(19, 2, 19, 'air'); bit(c, 18.6, 2.0, 19.6, 'light_blue_stained_glass', (.5, .012, .34), 20, 6); put(c, 19.6, 2, 19.7, 'sb_ices', 30, .28)
    F.trunk(c, 20, 2, 15, 'south', 'chest', ('{Slot:0b,id:"minecraft:paper",count:9}', '{Slot:3b,id:"minecraft:sugar",count:12}', '{Slot:5b,id:"minecraft:leather_boots",count:1}')); F.side_table(c, 20, 2, 21, 'north', 'spruce', 'crate'); c.set(20, 3, 21, 'white_candle[candles=1,lit=true]'); A.window_shutters(A.face(c, 17, 3, 22, 's'), 1, 2, 'cal_azul', open='half')
    F.shelf(c, 16, 4, 15, 'south', (F.bottle(0xF0B030), 'clock', F.bottle(0xD94F6A))); c.prop(20.94, 4.3, 18.5, 'ash_cross', .34, 90); c.painting(16, 3, 17, 'east', 'minecraft:plant'); c.sign(20, 4, 16, ['他睡得很沉', '请勿唤醒'], 'west', wood='spruce'); F.crucifix(c, 18, 4, 21, 'north', .5); F.chair(c, 16, 2, 21, 'east', 'hide'); item(c, 16.5, 2.55, 21.5, 'leather_chestplate', .5, 60, True)
    c.set(18, 5, 16, S('lantern', hanging=True)); F.lamp(c, 17, 5, 20, 6); F.rug(c, 17, 19, 19, 20, 2, 'blue'); F.washbasin(c, 20, 2, 19, 'west', 'spruce'); F.shelf(c, 20, 4, 21, 'north', ('sugar', 'melon_slice', 'snowball')); c.frame_item(18, 4, 15, 'south', '{id:"minecraft:paper",count:1}'); c.set(16, 2, 15, 'barrel[facing=up]'); put(c, 16.5, 3, 15.5, 'sb_ice_tub', 40, .5); item(c, 18.2, 2.02, 16.6, 'paper', .34, 40, True); item(c, 17.2, 2.02, 16.9, 'paper', .34, 100, True); put(c, 19.6, 2, 16.7, 'sb_ice_can', 20, 1.0); F.birdcage(c, 16, 5, 19, 'hanging', 0, None, 1); put(c, 17.2, 2, 20.6, 'accordion', 30); [put(c, 19.55, 2, 17.5 + .42 * k, 'sb_ice_can', 90 + 7 * k, .9) for k in range(2)]; put(c, 18.6, 2, 15.6, 'mango_basket', 0, .42); c.sign(17, 4, 15, ['新口味：', '还没想好', '名字'], 'south', wood='spruce')


def ice_window(c):
    """South side: the hatch where the first ices were sold, with a step for those who are too small."""
    c.fill(3, 2, 23, 5, 2, 23, 'smooth_quartz_slab[type=top]'); c.fill(2, 1, 24, 6, 1, 26, 'spruce_planks'); c.fill(3, 1, 27, 5, 1, 27, S('spruce_stairs', facing='north')); c.fill(2, 1, 23, 6, 1, 23, 'spruce_planks'); [c.set(x, 1, z, S('spruce_stairs', facing=f)) for z in (24, 25, 26) for x, f in ((1, 'east'), (7, 'west'))]
    A.awning(c.frame(3, 1, 22), 3, 3, 'rosa', 3, .7); put(c, 4.2, 3.02, 23.42, 'sb_ices', 0, .52); put(c, 5.4, 3.02, 23.5, 'sb_ice_tub', 60, .34); put(c, 3.3, 3.02, 23.5, 'mango_basket', 0, .3)
    people.put(c, 4.9, 2, 24.75, 'child_boy', yaw=172, hand='{id:"minecraft:snowball",count:1}'); c.sign(7, 3, 23, ['今日口味', '甜', '很甜', '冷'], 'south', wood='dark_oak', color='white'); c.sign(1, 3, 23, ['先付钱', '后惊讶'], 'south', wood='dark_oak', color='white')
    A.bench(c.frame(9, 0, 26, 3), 3, 'madera'); F.barrels(c, 7, 1, 27, 'south', 1, 1); put(c, 2.5, 2, 26.3, 'umbrella_closed', 40, .4); [c.set(x, 2, 26, 'spruce_fence') for x in (2, 6)]; [c.set(x, 3, 26, 'lantern') for x in (2, 6)]


def ice_yard(c):
    """The yard in front (z -9..-1) and round the sides: cart, coal, sawdust, water tank, people waiting for the first cold thing of their lives."""
    patch(c, -11, -10, 33, 0, 0, [('grass_block', 1), ('coarse_dirt', 1.4), ('packed_mud', 4), (SAND, 3)], 4, 71, only=SOIL); patch(c, -14, 14, 33, 25, 0, [('grass_block', 2.4), ('coarse_dirt', 1.4), ('packed_mud', 3), (SAND, 1)], 4, 72, only=SOIL); patch(c, 32, 0, 36, 24, 0, [('grass_block', 2), ('coarse_dirt', 2), ('gravel', 2), ('packed_mud', 1)], 3, 73, only=SOIL)
    A.road(c.w, [(23, 80), (36, 79), (49, 80), (49, 90)], 5, 'tierra')
    A.fence(c, [(-9, -9), (6, -9)], 'reja'); A.fence(c, [(15, -9), (32, -9)], 'reja'); [c.fill(x, 1, -9, x, 4, -9, 'bricks') or c.set(x, 5, -9, 'smooth_sandstone') or c.set(x, 6, -9, 'lantern') for x in (7, 14)]
    A.water_tank(c.frame(29, 0, 19, 1), 6, 2, True); pipe(c, (29.5, 7.6, 17.2), (29.5, 7.6, 13), .2, 'polished_andesite')
    F.cart(c, -4, 1, -5, 'west', None); [c.prop(-5.4 + .85 * k, 2.26, -4.5 + .1 * (k % 2), 'sb_ice_stick', 1.3, 0, 90) for k in range(4)]; bit(c, -4, 2.06, -4.5, 'hay_block', (3.3, .2, 1.5)); bit(c, -3.6, 2.9, -4.4, 'hay_block', (1.6, .16, 1.3), 10); c.animal(-9.4, 1, -4.5, 'donkey', 95, '{Tame:1b,Silent:1b}')
    for x, z, h in ((32, 14, 1), (31, 15, 2), (32, 15, 1), (30, 14, 1), (31, 14, 2)): c.fill(x, 1, z, x, h, z, 'coal_block');
    for x, z in ((30.4, 16.2), (33.2, 14.4), (29.4, 14.6), (32.6, 16.4)): bit(c, x, 1, z, 'coal_block', (.7, .36, .6), 40 * x)
    F.barrels(c, 24, 1, -1, 'north', 4, 2); F.crates(c, 17, 1, -3, 2, 2, 2, 'mango'); dust(c, 5.4, -2.4, 1, 2.2, 1.8, .34); put(c, 3.6, 1, -3, 'sb_barrow', 200, .9)
    A.bench(c.frame(14, 0, -3, 2), 3, 'madera'); L.mango(c, 29, 0, -5, .85); L.coconut(c, -2, 0, -7, .9, lean=170); A.lamp(c.frame(5, 0, -4, 0), 'electrica'); A.lamp(c.frame(16, 0, -5, 0), 'electrica'); A.lamp(c.frame(-12, 0, 2, 1), 'electrica')
    c.sign(15, 1, -10, ['每日出冰', '上午十点', '迟到的人', '买到的是水'], None, 8, 'dark_oak', 'yellow')
    for x0, x1, z in ((1, 5, -1), (16, 20, -1)): [c.set(x, 1, z, one(c, 'fern', 'azalea', 'flowering_azalea', 'fern')) or c.set(x, 0, z, 'coarse_dirt') for x in range(x0, x1 + 1)]
    tufts(c, -11, -10, 36, 25, 0, .16)


# ------------------------------------------------------------------ Nigromanta's room
def nigromanta(w):
    """Board house on short stilts, front to the south at z 90; the zinc roof is full of holes and it is noon outside, so the room is full of stars."""
    c = w.frame(9, 68, 90); Y = 1
    patch(c, -7, -11, 7, 7, 0, [('grass_block', 2), ('coarse_dirt', 1.3), ('packed_mud', 3), (SAND, 2)], 3.4, 81, only=SOIL)
    c.clear(-6, 1, -9, 7, 9, 3); c.fill(-6, 1, -8, 6, 1, 0, 'spruce_planks');
    for x in (-6, -2, 2, 6):
        for z in (-8, -4, 0): c.set(x, 1, z, 'cobblestone')
    # outer boards, inner paint (two skins)
    A.wall(c, -6, 0, 3, 0, 2, 4, 'clapboard', 'gris', .5, 's', plinth=0); A.wall(c, -6, -8, 3, -8, 2, 4, 'clapboard', 'gris', .5, 'n', plinth=0); A.wall(c, -6, -8, -6, 0, 2, 4, 'clapboard', 'gris', .5, 'w', plinth=0); A.wall(c, 3, -8, 3, 0, 2, 4, 'clapboard', 'gris', .5, 'e', plinth=0)
    c.walls(-5, 2, -7, 2, 4, -1, 'blue_terracotta'); c.walls(-5, 2, -7, 2, 2, -1, 'spruce_planks'); c.walls(-5, 4, -7, 2, 4, -1, 'purple_terracotta'); c.clear(-4, 2, -6, 1, 4, -2)
    c.fill(-5, 5, -7, 2, 5, -1, 'polished_andesite'); c.replace(-5, 5, -7, 2, 5, -1, 'polished_andesite', {'waxed_exposed_cut_copper': 2, 'granite': 1}, .4); A.roof(c, [(-7, -9, 4, 2)], 6, 'zinc_rojo', .25, lean='n', ridge=None, wear=.8)
    c.clear(-2, 2, -1, -2, 3, 0); c.door(-2, 2, 0, 'north', 'spruce', open=True); c.fill(-2, 4, 0, -2, 4, 0, 'spruce_trapdoor[facing=south,open=true]'); A.window_shutters(c.frame(1, 3, 0), 1, 1, 'gris', open='half', sill=None, hood=False); c.clear(1, 3, -1, 1, 3, -1)
    # kitchen lean-to on the east side
    c.fill(4, 1, -8, 6, 1, 0, 'packed_mud'); A.wall(c, 3, -8, 7, -8, 1, 4, 'zinc', 'barro', .6, 'n'); A.wall(c, 7, -8, 7, -2, 1, 4, 'zinc', 'barro', .6, 'e'); c.fill(4, 1, -7, 6, 1, -1, 'packed_mud'); A.roof(c, [(4, -9, 8, 0)], 5, 'zinc_rojo', .25, lean='w', ridge=None, wear=.9); c.fill(7, 2, -1, 7, 4, -1, 'spruce_fence')
    c.clear(2, 2, -4, 3, 3, -4); c.door(3, 2, -4, 'west', 'spruce', open=True)
    # porch
    c.fill(-6, 1, 1, 3, 1, 1, 'spruce_slab[type=top]'); [c.fill(x, 1, 1, x, 5, 1, 'spruce_fence') for x in (-6, 0, 3)]; c.fill(-3, 1, 2, -1, 1, 2, 'spruce_stairs[facing=north]')
    # stars: holes, rays, spots
    for i, (x, z) in enumerate(((-2.5, -4.5), (.5, -4.5), (-2.5, -2.4 + .4), (.5, -2.0))):
        e = '{view_range:.5f,brightness:{sky:15,block:15}}'; a = (0, 90, 180, 270)[i]
        c.prop(x, 5 - .02 - P.SIZE['sb_stars_roof'][1], z, 'sb_stars_roof', 1.0, a, extra=e); c.prop(x, 2.012 + P.SIZE['sb_stars_floor'][1], z, 'sb_stars_floor', 1.0, a, extra=e); c.prop(x, 2.0 + P.SIZE['sb_stars_beams'][1] * 1.02, z, 'sb_stars_beams', 1.02, a, extra=e) if i < 2 or i == 3 else None
    A.floor(c, -4, -6, 1, -2, 1, 'tablas')
    F.cot(c, -4, 2, -6, 'south', 'white'); bit(c, -3.5, 2.62, -4.6, 'purple_wool', (.72, .07, .8)); F.side_table(c, -3, 2, -6, 'south', 'spruce', 'crate'); put(c, -2.5, 2.96, -5.5, 'candelabra', 20, .22); F.lamp(c, -3, 3, -6, 6)
    F.table_round(c, 0, 2, -5, 'spruce', 'purple', 16, 12); put(c, .35, 2.77, -4.5, 'soup_tureen', 40, .32); put(c, .72, 2.77, -4.3, 'plate_setting', 180, .3); F.chair(c, -1, 2, -5, 'east', 'hide'); F.trunk(c, 1, 2, -6, 'west', 'chest', ('{Slot:0b,id:"minecraft:gold_nugget",count:2}', '{Slot:4b,id:"minecraft:paper",count:4}', '{Slot:8b,id:"minecraft:purple_dye",count:1}'))
    F.washbasin(c, -4, 2, -3, 'east', 'spruce'); F.shelf(c, -1, 4, -6, 'south', (F.bottle(0x7030A0), 'gold_nugget', F.bottle(0xC93C6A)), 'spruce'); put(c, 1.5, 2, -2.4, 'book_stack', 300, .45)
    put(c, -4.0, 2, -1.7, 'umbrella_closed', 70, .42); F.rug(c, -2, -4, -1, -3, 2, 'brown', 'hide'); F.birdcage(c, 1, 4, -3, 'hanging', 0, None, 1)
    c.sign(-1, 3, -2, ['屋顶漏星', '修了就不漏', '所以不修'], 'north', wood='spruce')
    # kitchen
    F.hearth(c, 5, 2, -7, 'south'); F.shelf_row(c, 6, 3, -4, 'west', 2, 1, 'spruce', ('bread', 'decorated_pot', 'potato', 'honey_bottle'), 1); F.pan(c, 4.6, 3.6, -6.95); c.set(6, 2, -2, 'decorated_pot'); F.sack(c, 6.4, 2, -3.4, 'maize', .8); put(c, 4.4, 2, -1.6, 'mango_basket', 0, .5); hang(c, 4, 4, -4); F.prop(c, 5.6, 4.9, -2.6, 'banana_stem', .8, 0, True)
    c.emit(5.5, 6.6, -6.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 14, 60)
    people.put(c, 1.45, 2, 1.45, 'nigromanta', yaw=20); F.chair(c, 2, 2, 1, 'south', 'hide', yaw=-15); F.plant(c, -5, 2, 1, 'crimson_roots', 1.6); hang(c, -1, 4, 1)
    c.set(5, 1, 2, 'water_cauldron[level=3]'); L.banana(c, -7, 0, 4, 2)
    A.fence(c, [(-8, 4), (-8, -10), (8, -10)], 'estacas'); tufts(c, -8, -11, 8, 8, 0, .14)


# ------------------------------------------------------------------ river, canal, raft
MID = [(-72, 230), (-60, 225), (-48, 221), (-36, 217), (-24, 215), (-10, 213.4), (6, 213.5), (20, 213.5), (27, 212)]


def mid(x):
    X, Z = zip(*MID); return float(np.interp(x, X, Z))


def rubble(c, x, z, r=2.2, h=1.6, y=None):
    """A heap of smashed prehistoric eggs: white pieces, sharp edges, dust."""
    g = c.w.rng
    for dx in range(-int(r + 1), int(r + 2)):
        for dz in range(-int(r + 1), int(r + 2)):
            q = math.hypot(dx, dz) / r + g.uniform(-.18, .18); b = c.ground(x + dx, z + dz) if y is None else y
            if q > 1.15 or not c.is_air(x + dx, b + 1, z + dz): continue
            c.set(x + dx, b, z + dz, one(c, 'calcite', 'diorite', 'gravel', 'smooth_quartz')); t = h * (1 - q)
            for k in range(int(t)): c.set(x + dx, b + 1 + k, z + dz, one(c, 'smooth_quartz', 'calcite', 'smooth_quartz', 'diorite'))
            if t % 1 > .3 or (t > 0 and rnd(c) < .4): c.set(x + dx, b + 1 + int(max(t, 0)), z + dz, one(c, 'smooth_quartz_stairs', 'smooth_quartz_slab', 'quartz_stairs', 'diorite_slab', 'diorite_stairs') + '' if rnd(c) < .4 else S(one(c, 'smooth_quartz_stairs', 'diorite_stairs', 'quartz_stairs'), facing=one(c, 'north', 'south', 'east', 'west')))


def river(w):
    """The bed: dug deep from the west edge to the quay, still full of white eggs above it, and the heading of the side canal."""
    H = w.height
    for x in range(-72, 29):
        m = mid(x)
        for z in range(int(m - 9), int(m + 10)):
            h = int(H[z + 512, x + 512]); q = abs(z - m) / 5.2
            if h >= 63 or q > 1: continue
            b = int(round(57 + 3 * q ** 2.5)); w.fill(x, b + 1, z, x, 62, z, 'water'); w.fill(x, 56, z, x, b, z, 'gravel'); w.set(x, b, z, one(w, 'gravel', 'gravel', 'calcite', 'clay', 'sand')); w.clear(x, 63, z, x, 66, z); H[z + 512, x + 512] = b
    # eggs, still whole, upstream
    g = np.random.default_rng(7)
    for i in range(30):
        x = 53 + 50 * ((i * .618) % 1); zs = [z for z in range(182, 224) if H[z + 512, int(x) + 512] < 62]; z = g.uniform(zs[0] - 1, zs[-1] + 1); s = g.uniform(1.0, 2.3) if i % 8 else 3.2
        if 62 < x < 71 and z < 203: continue
        ball(w, int(x), 61 + int(s > 2), int(z), s * 1.2, s * .72, s * .9, {'full': {'smooth_quartz': 5, 'calcite': 1}, 'stairs': 'smooth_quartz_stairs', 'slab': 'smooth_quartz_slab'}, float(g.uniform(0, 3)), only=['water', 'air', 'gravel', 'sand', 'calcite', 'diorite', 'tuff', 'andesite', 'polished_diorite'])
    for x, z in ((31, 199.0), (38, 219)): rubble(w, x, int(z), 2.6, 2)
    for x in range(24, 42, 3): w.set(x, 62, 205 + x % 5, 'diorite') if w.name(x, 62, 205 + x % 5) == 'water' else None


def raft(w):
    """The one and only vessel that ever reached Macondo; bow to the east. Deck height y 63. Twenty men, two ropes."""
    x0, x1 = -34, -21; zc = 214; g = w.rng
    for z in range(zc - 3, zc + 4):
        s = one(w, 'stripped_jungle_log[axis=x]', 'jungle_log[axis=x]', 'stripped_spruce_log[axis=x]', 'spruce_log[axis=x]'); a, b = x0 + int(g.integers(0, 2)), x1 - int(g.integers(0, 2)); w.fill(a, 62, z, b, 62, z, s)
    c = w.frame(-28, 62, zc)                                                     # local: +x bow, deck top y 1
    for x in (-5, 0, 5): bit(c, x + .5, 1, .5, 'stripped_oak_log[axis=z]', (.3, .22, 7.1))
    for z in (-3, 3):
        for x in (-5, -2, 1, 4): c.set(x, 1, z, 'mangrove_fence') if (x, z) != (4, 3) else c.set(x, 1, z, 'mangrove_fence')
    # canopy, striped, with fringe and paper lanterns
    for x in (-5, 1):
        for z in (-2, 2): c.fill(x, 1, z, x, 4, z, 'mangrove_fence')
    A.cloth(c, (-2, 5.0, -2.1), (-2, 5.0, 3.1), 8.2, ('red_wool', 'white_wool', 'yellow_wool', 'white_wool', 'red_wool'), -.16, 2, .05, 1.64)
    strung(c, (-4.6, 4.9, -2), (1.7, 4.9, -2), 'sb_farolillos'); strung(c, (-4.6, 4.9, 3), (1.7, 4.9, 3), 'sb_farolillos')
    F.rug(c, -4, -1, 0, 1, 1, 'persian'); F.sofa(c, -4, 1, 1, 'north', 3, 'purple'); F.table_round(c, -2, 1, 0, 'mangrove', 'red', 16, 11); bottle(c, -1.7, 1.7, .4, 'green'); bottle(c, -1.4, 1.7, .7, 'orange'); put(c, -1.3, 1.7, .3, 'mango_basket', 0, .3)
    put(c, -4.4, 1.06, -2.2, 'trunk_stack', 160, .85); put(c, 2.6, 1.05, -2.2, 'luggage_cart', 5, .55); put(c, -4.4, 1.06, 2.7, 'accordion', 200, .4)
    # mast with the flag, steering oar
    c.fill(3, 1, 0, 3, 7, 0, 'mangrove_fence'); A._flag(c, 3.5, 7.2, .5, 'pink_wool', 1.3, 80)
    for p, q in (((3.5, 6.9, .5), (-3.4, 5.1, .5)), ((3.5, 6.9, .5), (7, 1.3, .5))): A.rope(c, p, q, .2, 'stripped_oak_log', .05, n=2)
    A.slat(c, (-5.6, 2.3, .5), (-9.0, .6, .5), 'spruce_planks', .14, .14); A.slat(c, (-8.4, .9, .5), (-9.9, .15, .5), 'oak_planks', .6, .07)
    for x, z, k in ((-5, 0, 'flowering_azalea_bush'), (4, -1, 'allium'), (5, 1, 'poppy'), (-5, 2, 'fern')): c.pot(x, 1, z, k)
    people.put(c, 4.7, 1.0, 1.5, 'jose_arcadio_segundo', yaw=-75); people.put(c, 2.4, 1, 1.9, 'fat_matron', yaw=-60); people.put(c, 2.55, 1, -.9, 'meme', yaw=-110, hat='plume', hand='parasol', scale=1.04); people.put(c, -2.6, 1.56, 1.45, 'gypsy_woman', yaw=175, sit=True, hat='plume', scale=1.06); put(c, -5.4, 1.05, 1.6, 'umbrella', 20, .5); F.birdcage(c, -1, 4, 0, 'hanging', 0, None, 1)
    # hauling: two files on the bank, one rope each
    g = np.random.default_rng(20)
    for k, (z, z1, zz) in enumerate(((202.6, 211.4, 0), (204.6, 215.6, 1))):
        yb = 65; first = (-17.0 + k * .8, yb + 1.05, z)
        A.rope(w, (-21.1, 63.5, z1), first, .5, 'stripped_oak_log', .09, n=3);
        for i in range(2): A.rope(w, (first[0] + 10 * i, first[1] - .04 * i, z), (first[0] + 10 * (i + 1), first[1] - .04 * (1 - i), z), 0, 'stripped_oak_log', .09)
        for i in range(10):
            x = first[0] + .9 + 2.0 * i; s = -.34 if i % 2 else .34; id_ = ('worker', 'townsman_b', 'worker', 'worker', 'gypsy_man' if k else 'worker')[(i + k) % 5]
            people.put(w, x, yb, z + s, id_, yaw=-90 + float(g.uniform(-10, 10)), hat=('straw', 'vueltiao', None, 'straw', 'panama')[(i * 3 + k) % 5] or False, hand=False, pose='crouching' if i % 3 != 1 else 'standing', pitch=12)
    path(w, [(45, 224), (31, 223), (14, 225), (-2, 224), (-19, 224)], 3, 'senda'); w.mark('raft', -16.5, w.ground(-17, 223) + 1, 223.5, yaw=135, title='第一艘船', line='也是最后一艘。')
    w.sound_spot(-28, 65, 214, 'event.accordion', 1300, 30, 1.0)


def quay(w):
    """Harbour of a town without a sea: quay x 4..28, welcome arch, winches, derrick, the office of the navigation company."""
    w.level(3, 190, 29, 203, 64, 'packed_mud', clear_to=14, skirt=5); w.level(-20, 200, 2, 205, 64, 'grass_block', clear_to=8, skirt=3)
    A.quay(w.frame(5, 64, 204), 22, 7, 3); patch(w, 3, 190, 29, 200, 64, [('coarse_dirt', 1), ('packed_mud', 3), (SAND, 2.4), ('gravel', .5)], 3.4, 91, only=SOIL); patch(w, -20, 198, 3, 206, None, [('grass_block', 1.3), ('coarse_dirt', 1), ('packed_mud', 3), (SAND, 1.4)], 3, 92, only=SOIL)
    # welcome arch of palm and flowers over the road
    c = w.frame(14, 64, 195)
    for x in (-4, 4):
        c.fill(x, 1, 0, x, 6, 0, 'stripped_jungle_log'); c.fill(x, 1, -1, x, 5, -1, 'jungle_fence')
        for y in range(2, 8): [c.is_air(x + a, y, b) and rnd(c) < .62 and c.set(x + a, y, b, one(c, 'flowering_azalea_leaves[persistent=true]', 'azalea_leaves[persistent=true]', 'jungle_leaves[persistent=true]', 'azalea_leaves[persistent=true]')) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    for x in range(-4, 5): h = 7 + round(1.6 * math.sin((x + 4) / 8 * math.pi)); c.fill(x, h, -1, x, h, 0, one(c, 'flowering_azalea_leaves[persistent=true]', 'azalea_leaves[persistent=true]', 'cherry_leaves[persistent=true]')); c.set(x, h + 1, 0, one(c, 'jungle_leaves[persistent=true]', 'azalea_leaves[persistent=true]')) if x % 3 else None
    put(c, .5, 6.0, 1.1, 'sb_sign_port', 0, 1.7); put(c, .5, 6.0, -1.1, 'sb_sign_port', 180, 1.7); F.lamp(c, 0, 5, 0, 12)
    poles = [(4, 199), (12, 203 - 1), (20, 202), (28, 199)]
    for x, z in ((3, 199), (28, 200)): w.fill(x, 65, z, x, 71, z, 'mangrove_fence'); w.set(x, 72, z, 'lantern')
    strung(w, (10.5, 71.4, 195.8), (3.5, 71.7, 199.5), 'sb_farolillos'); strung(w, (18.5, 71.4, 195.8), (28.5, 71.7, 200.5), 'sb_farolillos')
    # winches and a derrick with a stone in its jaws
    put(w, 9.5, 65, 201.6, 'sb_winch', 180, 1.0); put(w, 24.6, 65, 201.6, 'sb_winch', 175, 1.0); F.lamp(w, 16, 67, 200, 10)
    for p, q in (((21.2, 65, 201), (22.5, 71.6, 203.6)), ((23.8, 65, 201), (22.5, 71.6, 203.6)), ((22.5, 65, 197.6), (22.5, 71.6, 203.6))): A.slat(w, p, q, 'stripped_spruce_log', .3, .3)
    A.rope(w, (22.5, 71.4, 203.7), (22.5, 67.7, 205.6), 0, 'gray_concrete', .08); A.rope(w, (22.5, 71.4, 203.5), (24.3, 66.3, 201.7), .1, 'stripped_oak_log', .06); bit(w, 22.5, 66.2, 205.7, 'smooth_quartz', (1.5, 1.05, 1.25), 25, vr=1.2); bit(w, 22.5, 66.5, 205.7, 'polished_blackstone', (1.56, .1, 1.31), 25)
    put(w, 7.2, 65, 198.4, 'sb_barrow', 40); put(w, 26.8, 65, 197.6, 'sb_barrow', 250); rubble(w, 1, 196, 2.4, 2.2); rubble(w, 31, 194, 2.8, 2.6); F.crates(w, 18, 65, 199, 2, 1, 2, 'orange'); F.barrels(w, 8, 65, 192, 'south', 3, 2)
    A.bench(w.frame(11, 64, 199), 3, 'madera'); lamps(w, [(2, 193), (27, 193)])
    w.sign(17, 65, 200, ['船期', '到：今天', '走：待定', '下一班：无'], None, 0, 'dark_oak', 'yellow'); w.sign(5, 65, 197, ['岸上拖船', '二十人', '工钱用', '灯笼付'], None, 2, 'spruce')
    office(w.frame(24, 64, 194)); w.sound_spot(16, 65, 206, 'place.river', 600, 18, .7)


def office(c):
    """Navigation company, one room, free cells x -3..2, z -5..-1, floor y 1: a chart of the river, powder, a ledger with a single line in it."""
    c.clear(-5, 1, -7, 4, 10, 2); c.fill(-4, 1, -6, 3, 1, 0, 'spruce_planks')
    A.wall(c, -4, 0, 3, 0, 1, 5, 'clapboard', 'cal_azul', .4, 's'); A.wall(c, -4, -6, 3, -6, 1, 5, 'clapboard', 'cal_azul', .4, 'n'); A.wall(c, -4, -6, -4, 0, 1, 5, 'clapboard', 'cal_azul', .4, 'w'); A.wall(c, 3, -6, 3, 0, 1, 5, 'clapboard', 'cal_azul', .4, 'e'); c.clear(-3, 2, -5, 2, 5, -1); A.floor(c, -3, -5, 2, -1, 1, 'tablas')
    ro = A.roof(c, [(-5, -7, 4, 1)], 6, 'zinc', .5, gables='ew', ridge=None, wear=.5); [A.roof_gables(c, ro, s, l, -6, 0, 6, 'pale_oak_planks') for s, l in (('w', -4), ('e', 3))]; ceiling(c, -3, -5, 2, -1, 5, 'pale_oak_planks', 'spruce', 'z', 3, 1); c.fill(-3, 5, -5, 2, 5, -1, 'pale_oak_planks')
    band(c, -3, -5, 2, -1, 2, ['warped_planks', 'stripped_birch_wood', 'smooth_quartz']); A.door(c.frame(-2, 2, 0), 1, 3, 'cal_azul', 'lattice', None, True); A.window_shutters(c.frame(1, 3, 0), 1, 2, 'cal_azul', flowers='poppy'); A.window_shutters(A.face(c, 3, 3, -3, 'e'), 1, 2, 'cal_azul')
    F.desk(c, 0, 2, -5, 'south', 'spruce', ('oil_lamp',)); F.chair(c, 0, 2, -4, 'north', 'arm', 'dark_oak', 'blue'); put(c, .5, 3.35, -4.93, 'sb_chart', 0, .78); c.lectern(-3, 2, -3, 'east', '入港登记', '通航公司', ['第一条\n\n木筏一艘。\n载：法国女士若干，\n灯笼若干。\n动力：二十人。', '第二条\n\n（空）', '第三条\n\n（空，但字迹更淡）'])
    c.set(2, 2, -1, 'barrel[facing=up]'); c.sign(2, 3, -2, ['火药', '请到门外', '抽烟'], 'west', wood='spruce'); c.set(2, 2, -2, 'barrel[facing=up]'); F.tool_rack(c, -3, 3, -5, 'south', 1, ('iron_pickaxe', 'iron_shovel')); F.field_tools(c, -3, 2, -5, 'south', 1)
    c.set(-1, 4, -3, S('lantern', hanging=True)); F.lamp(c, 1, 4, -2, 9); F.hat_stand(c, 2, 2, -5, 'hat_straw'); F.rug(c, -1, -3, 1, -2, 2, 'blue'); put(c, -.6, 3.07, -4.6, 'compass_box', 160, .3); put(c, 1.2, 3.07, -4.6, 'sextant', 200, .3); item(c, -2.4, 2.02, -1.4, 'paper', .4, 30, True)
    bit(c, -2.5, 2, -1.5, 'barrel[facing=up]', (.62, .6, .62)); bit(c, -2.5, 2.6, -1.5, 'smooth_quartz', (.5, .36, .44), 20); c.sign(-3, 4, -2, ['第一块石头', '其余的', '都差不多'], 'east', wood='spruce')
    F.shelf_row(c, -3, 4, -4, 'east', 2, 1, 'spruce', ('map', 'spyglass', 'compass', 'map', F.bottle(0x2FA6C6)), 1.); [item(c, x, 2.02 + .03 * k, z, 'lead', .8 - .1 * k, 50 * k, True) for k, (x, z) in enumerate(((.7, -1.5), (.72, -1.48), (.7, -1.52)))]
    F.chair(c, -1, 2, -1, 'north', 'cane', yaw=20); put(c, -.5, 2.55, -.5, 'umbrella_closed', 80, .42)
    F.globe(c, 1.8, 3.07, -4.55, .42)


def canal(w):
    """The side canal that was going to join town and sea: seven wide, water for sixteen blocks, then mud, then the first stones that said no. x 33..39, z 168..203."""
    c = w; g = c.w.rng; H = w.height
    for z in range(168, 207):
        half = 3 if z > 172 else 2
        for x in range(36 - half - 4, 36 + half + 5):
            d = abs(x - 36) - half; gr = int(H[z + 512, x + 512])
            if gr < 62: continue
            bed = 59 if z > 187 else 61
            t = bed if d <= 0 else min(gr, bed + 2 * d + (1 if (x + z) % 5 == 0 else 0))
            if z < 172: t = max(t, min(gr, 61 + (172 - z) * 2))
            if t >= gr: continue
            w.clear(x, t + 1, z, x, gr + 3, z); w.set(x, t, z, ('mud' if z <= 187 else 'gravel') if d <= 0 else one(c, 'rooted_dirt', 'coarse_dirt', 'packed_mud', 'dirt')); H[z + 512, x + 512] = t
            for y in range(max(t - 1, 56), t): w.set(x, y, z, 'dirt') if w.name(x, y, z) in ('grass_block', 'water', 'air') else None
            if z > 187 and t < 62: w.fill(x, t + 1, z, x, 62, z, 'water')
    # coffer dam of planks between wet and dry
    for x in range(30, 43):
        gr = int(H[187 + 512, x + 512]); gr < 64 and w.fill(x, gr + 1, 187, x, 63, 187, 'spruce_planks' if x % 3 else 'stripped_spruce_log')
    for z in (174, 178, 182):
        for x in (32, 40): gr = int(H[z + 512, x + 512]); w.fill(x, gr + 1, z, x, 66, z, 'stripped_spruce_log');
        w.fill(33, 66, z, 39, 66, z, S('stripped_spruce_log', axis='x'))
    # the heading: unbroken eggs
    for x, y, z, s in ((36, 62, 170, 2.4), (33.6, 62, 172, 1.4), (38.6, 62, 173, 1.6), (35, 62, 175.6, 1.0)): ball(w, x, y, z, s * 1.15, s * .85, s, 'smooth_quartz', .4, only=['air', 'mud', 'rooted_dirt', 'coarse_dirt', 'packed_mud', 'dirt', 'water'])
    for x, z in ((38, 177), (34, 180)): rubble(w, x, z, 1.5, 1.2)
    put(w, 36.4, 62, 180.6, 'sb_barrow', 170); put(w, 43.6, w.ground(43, 178) + 1, 178.4, 'sb_winch', 90); A.rope(w, (43, w.ground(43, 178) + 1.9, 178.5), (37.6, 66.6, 178.5), 0, 'stripped_oak_log', .06); A.rope(w, (37.6, 66.6, 178.5), (37.6, 63.4, 178.5), 0, 'stripped_oak_log', .06); bit(w, 37.6, 62.5, 178.5, 'smooth_quartz', (.9, .8, .8), 30)
    for i in range(6): A.slat(w, (35.2 + .02 * i, 62.1, 185.6), (35.2, 62.1, 176.2), 'spruce_planks', .7, .08) if i == 0 else None
    for y in range(62, 70):                                                      # a way down
        if w.name(40, y, 184) == 'air' and not w.is_air(41, y, 184): w.set(40, y, 184, S('ladder', facing='west'))
    for x, z, a in ((37.4, 173.8, 40), (34.6, 173.4, 300)): item(w, x, 62.5, z, 'iron_pickaxe', .9, a)
    people.put(w, 36.4, 62, 177.0, 'worker', yaw=172, hat='straw', hand='{id:"minecraft:iron_pickaxe",count:1}'); put(w, 33.7, 62, 183.4, 'sb_barrow', 300)
    for x, z, a in ((37.6, 175.0, 10), (38.1, 175.5, 40), (37.8, 175.2, 75)): bit(w, x, 62 + .42 * (a > 60), z, 'tnt', .42, a)
    A.rope(w, (37.7, 62.5, 175.4), (38.4, 62.05, 178.4), 0, 'white_wool', .035); A.rope(w, (38.4, 62.05, 178.4), (37.4, 62.05, 183.0), 0, 'white_wool', .035); put(w, 34.6, 62, 184.2, 'coffee_pot', 60, .42); w.sign(39, 62, 184, ['火药有了', '火柴', '还在船上'], None, 6, 'spruce')
    w.sign(43, w.ground(43, 172) + 1, 172, ['通海运河', '已完成：', '看得见的', '这一段'], None, 12, 'spruce'); w.sign(35, 62, 174, ['蛋不肯碎'], None, 0, 'spruce') if w.is_air(35, 62, 174) else None
    rubble(w, 45, 183, 2.6, 2.4); rubble(w, 28, 176, 2.8, 2.6); rubble(w, 44, 192, 2.2, 1.6); A.lamp(w.frame(30, w.ground(30, 184), 184, 3), 'aceite'); A.lamp(w.frame(43, w.ground(43, 175), 175, 1), 'aceite')
    # plank bridge over it for the quay road
    B = [(x, 65, z) for x in range(30, 43) for z in (194, 195, 196)]
    for x, y, z in B: w.set(x, 64, z, S(one(c, 'spruce_slab', 'spruce_slab', 'oak_slab'), type='top')); w.clear(x, 65, z, x, 67, z)
    for x in range(30, 43, 3):
        for z in (193, 197): gr = int(H[z + 512, x + 512]); w.fill(x, min(gr + 1, 64), z, x, 64, z, 'stripped_spruce_log'); w.set(x, 65, z, 'spruce_fence')
    for z in (193, 197): A.rope(w, (30.5, 65.9, z + .5), (42.5, 65.9, z + .5), .2, 'stripped_oak_log', .06, n=3)


# ------------------------------------------------------------------ bridge
def bridge(w):
    """Timber bridge at x 45..49, z 196..222, low in the banks and high in the middle, with a roofed bench over the current."""
    c = w.frame(47, 64, 196); L_ = 26
    for z in range(0, L_ + 1):
        t = 2.0 * math.sin(math.pi * z / L_); hb = round(t * 2) / 2; y = int(hb); half = hb % 1
        for x in range(-2, 3):
            if half: c.set(x, y + 1, z, S(one(c, 'spruce_slab', 'spruce_slab', 'oak_slab'), type='bottom')); c.set(x, y, z, 'spruce_planks')
            else: c.set(x, y, z, one(c, 'spruce_planks', 'spruce_planks', 'oak_planks'))
        for x in (-2, 2): c.set(x, y - 1, z, S('stripped_spruce_log', axis='z')) if 1 < z < L_ - 1 else None; c.set(x, y + 1, z, 'spruce_planks') if half else None; c.set(x, y + (2 if half else 1), z, 'spruce_fence')
        c.clear(-1, y + 1 + int(bool(half)), z, 1, y + 4, z)
    for z in (4, 9, 17, 22):
        gz = [c.ground(x, z) for x in (-2, 2)]
        for x, gr in ((-2, gz[0]), (2, gz[1])): c.fill(x, gr, z, x, 0, z, 'stone_bricks'); c.replace(x, gr, z, x, 0, z, 'stone_bricks', 'mossy_stone_bricks', .5); c.fill(x, -1, z, x, 0, z, 'stripped_spruce_log')
        c.fill(-1, -1, z, 1, -1, z, S('stripped_spruce_log', axis='x'))
    for z in (0, L_): [c.fill(x, 1, z, x, 3, z, 'stripped_spruce_log') or c.set(x, 4, z, 'lantern') for x in (-2, 2)]
    for z in (10, 16):
        for x in (-2, 2): c.fill(x, 3, z, x, 6, z, 'stripped_spruce_log')
    ro = A.roof(c, [(-4, 9, 4, 17)], 6, 'teja', 1, gables='ns', ridge='mud', wear=.5); [A.roof_gables(c, ro, q, z, -3, 3, 7, 'stripped_spruce_wood') for q, z in (('n', 10), ('s', 16))]; c.fill(-2, 6, 10, -2, 6, 16, S('stripped_spruce_log', axis='z')); c.fill(2, 6, 10, 2, 6, 16, S('stripped_spruce_log', axis='z')); c.fill(-2, 6, 13, 2, 6, 13, S('stripped_spruce_log', axis='x')); c.set(0, 5, 13, S('lantern', hanging=True)); strung(c, (-1.4, 5.9, 10.5), (2.4, 5.9, 16.5), 'sb_farolillos')
    for z in (12, 13, 14): c.set(-2, 3, z, 'spruce_stairs[facing=west]'); c.set(2, 3, z, 'spruce_stairs[facing=east]')
    c.sign(-2, 5, 10, ['过河的人', '先看河', '再看对岸'], 'north', wood='dark_oak', color='yellow') if c.name(-2, 5, 11) else None
    c.set(-2, 5, 10, 'stripped_spruce_log')


# ------------------------------------------------------------------ boatyard
def dinghy(c):
    """In the middle of the shed: a boat of the right size, on two trestles, ribs showing, bow to the slip."""
    for x in (-1.3, 1.5): A.slat(c, (x, 1, -.1), (x, 1.62, .5), 'stripped_oak_log', .1, .1); A.slat(c, (x, 1, 1.1), (x, 1.62, .5), 'stripped_oak_log', .1, .1); A.slat(c, (x, 1.6, -.3), (x, 1.6, 1.3), 'stripped_spruce_log', .14, .14)
    A.slat(c, (-1.9, 1.72, .5), (2.1, 1.72, .5), 'spruce_planks', .5, .06)
    for e in (-1, 1):
        P = [(-1.95, .28), (-.8, .5), (.4, .5), (1.5, .36), (2.35, .03)]
        for (x0, w0), (x1, w1) in zip(P, P[1:]):
            for k, (y, o) in enumerate(((1.78, .0), (1.95, .07), (2.12, .12))): A.slat(c, (x0, y, .5 + e * (w0 + o)), (x1, y + (.06 if x1 > 2 else 0), .5 + e * (w1 + o * (x1 < 2))), ('oak_planks', 'birch_planks', 'oak_planks')[k] if (k + int(x0 > 0)) % 3 else 'spruce_planks', .05, .17)
    for x in (-1.2, -.2, .8): A.slat(c, (x, 2.0, -.1), (x, 2.0, 1.1), 'stripped_birch_log', .1, .05)
    A.slat(c, (-1.95, 1.94, .2), (-1.95, 1.94, .8), 'spruce_planks', .05, .5); put(c, .3, 2.05, .5, 'coffee_cup', 30)


def boatyard(w):
    """x 53..76, z 174..200: open shed with the workshop, slipway, a boat on the stocks that is larger than the river."""
    w.level(54, 176, 63, 184, 66, 'packed_mud', clear_to=10, skirt=3); patch(w, 52, 173, 76, 196, None, [('grass_block', 1.2), ('coarse_dirt', 1), ('packed_mud', 3), (SAND, 2)], 3.4, 101, only=SOIL)
    # shed, front (west side open to the slip on the east)
    c = w.frame(58, 66, 180); c.clear(-5, 1, -5, 6, 9, 5); c.fill(-4, 0, -4, 4, 0, 4, 'packed_mud')
    A.wall(c, -4, -4, 4, -4, 1, 4, 'clapboard', 'gris', .4, 'n', plinth=0); A.wall(c, -4, -4, -4, 4, 1, 4, 'clapboard', 'gris', .4, 'w', plinth=0); A.wall(c, -4, 4, 4, 4, 1, 4, 'clapboard', 'gris', .4, 's', plinth=0)
    for z in (-4, 0, 4): c.fill(4, 1, z, 4, 4, z, 'stripped_spruce_log')
    c.fill(4, 5, -4, 4, 5, 4, S('stripped_spruce_log', axis='z')); A.roof(c, [(-5, -5, 7, 5)], 5, 'palma_gris', .5, lean=None, gables='', ridge=None); c.fill(-3, 4, -1, 3, 4, -1, S('stripped_spruce_log', axis='x')); c.fill(-3, 4, 2, 3, 4, 2, S('stripped_spruce_log', axis='x'))
    A.floor(c, -3, -3, 3, 3, 0, 'tablas'); band(c, -3, -3, 3, 3, 1, ['stripped_spruce_wood', 'stripped_oak_wood', 'stripped_oak_wood']); A.window_shutters(A.face(c, -4, 2, 0, 'w'), 1, 2, 'gris', sill=None, hood=False); c.clear(-1, 1, 4, -1, 2, 4); c.door(-1, 1, 4, 'north', 'spruce', open=True)
    F.workbench(c, -1, 1, -3, 'south', 3); F.tool_rack(c, 2, 2, -3, 'south', 2, ('iron_axe', 'shears', 'iron_shovel', 'brush')); F.shelf_row(c, -3, 2, 2, 'east', 2, 1, 'spruce', (F.bottle(0x3B2A10), 'string', 'honeycomb', 'iron_nugget'), 1); c.set(2, 3, -1, S('lantern', hanging=True)); c.set(-2, 3, -1, S('lantern', hanging=True)); F.hammock(c, 1, 1, 2, 'south', 'white', 4)
    c.set(-3, 1, -3, 'barrel[facing=up]'); F.trunk(c, -3, 1, 3, 'east', 'chest', ('{Slot:0b,id:"minecraft:string",count:20}', '{Slot:1b,id:"minecraft:iron_nugget",count:40}', '{Slot:3b,id:"minecraft:oak_boat",count:1}'))
    bit(c, -1.6, 2.2, -2.5, 'oak_planks', (.9, .06, .3), 10); c.item_display(-.4, 2.32, -2.5, 'oak_boat', .8, 20); c.sign(-3, 3, -2, ['今日进度', '尺寸：对', '河：太小'], 'east', wood='spruce'); [bit(c, 3.4, 1 + .16 * k, 3.0 - .05 * k, one(c, 'oak_planks', 'spruce_planks', 'birch_planks'), (.5, .14, 1.7), 4 * k) for k in range(4)]
    dust(c, -.4, -1.3, 1, 1.4, .9); F.lamp(c, 0, 3, 0, 8); put(c, 2.6, 1, 3.4 - .2, 'sb_net', 200, .5); [bit(c, -2.6 + .5 * k, 1, 3.4, 'barrel[facing=up]', (.4, .42, .4)) or bit(c, -2.6 + .5 * k, 1.42, 3.4, col, (.34, .03, .34)) for k, col in enumerate(('red_concrete', 'light_blue_concrete', 'white_concrete'))]; dinghy(c); A.slat(c, (-3.8, 3.3, -3.4), (-3.8, 3.3, 3.4), 'stripped_spruce_log', .12, .12); put(c, .5, 3.3, 4.98, 'sb_sign_boats', 0, 1.1)
    # slipway with the hull
    for z in range(180, 203):
        y = 65 if z < 184 else max(59, 65 - (z - 184) // 3)
        for x in range(64, 74):
            gr = w.ground(x, z); gr > y and (w.clear(x, y + 1, z, x, gr + 4, z), w.set(x, y, z, 'packed_mud'), w.height.__setitem__((z + 512, x + 512), y)); y < 62 and w.fill(x, y + 1, z, x, 62, z, 'water')
        for x in (66, 71): w.set(x, y + (0 if y > 61 else 0), z, S('stripped_dark_oak_log', axis='z'))
        z % 2 == 0 and w.fill(65, y, z, 72, y, z, S('stripped_spruce_log', axis='x'))
    b = w.frame(69, 66, 187); half = lambda y, z, dy=0.: (1.4, 2.35, 2.9, 3.1)[y] * max(0, 1 - (abs(z) / (6.2, 7.1, 7.9, 8.5)[y]) ** 2.3) ** .75 - dy                    # hull amidships, bow to the river
    for y in range(4):
        for z in range(-8, 9):
            for x in range(-4, 4):
                q = abs(x + .5); h = half(y, z)
                if q > h or (y == 3 and abs(z) < 5): continue
                if y > 0 and q <= half(y, z, 1.0) and abs(z) < 7: continue
                bare = y > 0 and x > 0 and -1 <= z <= 4
                if not bare: b.set(x, y, z, one(b, 'spruce_planks', 'spruce_planks', 'oak_planks'))
                elif z % 2 == 0: b.set(x, y, z, 'spruce_fence')
    for z in range(-8, 9):
        for x in range(-4, 4):
            t = 4 if abs(z) >= 5 else 3
            if not b.is_air(x, t - 1, z) and b.is_air(x, t, z) and b.name(x, t - 1, z) != 'spruce_fence': b.set(x, t, z, 'dark_oak_slab')
    [b.is_air(x, y, z) and b.set(x, y, z, S('spruce_stairs', facing=f, half='top')) for x in (-1, 0) for z, f, ys in ((9, 'north', (2, 3)), (-9, 'south', (2, 3))) for y in ys]; b.fill(-2, 1, -3, 1, 1, -3, 'spruce_slab[type=top]'); b.fill(-2, 1, 3, 0, 1, 3, 'spruce_slab[type=top]')
    for z in (-5, 0, 5):
        for x in (-4, 3): e = 1 if x > 0 else -1; A.slat(b, (x + .5 + e * 1.4, .05, z + .5), (x + .5 + e * .2, 2.7, z + .5), 'stripped_oak_log', .16, .16)
    c = w.frame(75, w.ground(75, 184), 184); c.set(0, 1, 0, 'campfire[lit=true]'); c.set(0, 2, 0, 'cauldron'); bit(c, .5, 2.9, .5, 'black_concrete', (.7, .06, .7)); c.emit(.5, 3.4, .5, 'smoke', (.2, .1, .2), .01, 1, 6, 30); c.sign(1, 1, 1, ['沥青', '粘住了喊一声'], None, 14, 'spruce')
    people.put(w, 73.4, w.ground(73, 189) + 1, 189.4, 'townsman_b', yaw=95, hat='straw', hand='{id:"minecraft:iron_axe",count:1}')
    for x, z, n in ((53, 188, 6), (55, 190, 5)): [w.fill(x, w.ground(x, z) + 1 + k, z, x + n, w.ground(x, z) + 1 + k, z, S(one(w, 'jungle_log', 'spruce_log', 'oak_log'), axis='x')) for k in range(1)]
    A.jetty(w.frame(58, 64, 195), 9, 3, bed=-4); [w.entity(x, 62.6, z, '{id:"minecraft:%s"}' % k, yaw=a) for x, z, k, a in ((61.6, 201.4, 'jungle_boat', 160), (55.2, 203.2, 'mangrove_boat', 20))]
    F.cart(w, 77, w.ground(77, 178) + 1, 178, 'south', 'hay'); lamps(w, [(63, 187, 3)]); A.fence(w, [(52, 172), (78, 172)], 'estacas', gaps=[(52, 172), (53, 172), (65, 172), (66, 172), (67, 172), (68, 172)])


# ------------------------------------------------------------------ washing place
def washing(w):
    """x 80..102, z 174..192: roofed wash-house with a stone basin, lines of sheets, white eggs with a hollow worn into them."""
    w.level(84, 176, 94, 183, 65, 'packed_mud', clear_to=10, skirt=4); patch(w, 79, 172, 103, 191, None, [('grass_block', 2.4), ('coarse_dirt', 1), ('packed_mud', 2), (SAND, 1.2)], 3.4, 111, only=SOIL)
    c = w.frame(89, 65, 180); c.fill(-4, 0, -3, 4, 0, 2, 'polished_granite'); c.replace(-4, 0, -3, 4, 0, 2, 'polished_granite', {'granite': 1, 'mossy_cobblestone': 1}, .25); c.fill(-3, 1, -1, 3, 1, 1, 'smooth_quartz'); c.fill(-2, 1, 0, 2, 1, 0, 'water'); c.fill(-3, 1, 1, 3, 1, 1, S('smooth_quartz_stairs', facing='south')); c.fill(-3, 1, -1, 3, 1, -1, S('smooth_quartz_stairs', facing='north')); c.set(-3, 1, 0, 'smooth_quartz'); c.set(3, 1, 0, 'smooth_quartz')
    for x in (-2, 0, 2): c.set(x, 1, 1, S('smooth_quartz_slab', type='top'));
    for x in (-4, 0, 4):
        for z in (-3, 2): c.set(x, 1, z, 'cobblestone_wall'); c.fill(x, 2, z, x, 4, z, 'spruce_fence')
    A.roof(c, [(-6, -5, 6, 4)], 5, 'teja_vieja', .5, eave='spruce'); c.set(0, 4, 0, S('lantern', hanging=True)); c.fill(0, 5, -2, 0, 5, 1, S('stripped_spruce_log', axis='z')); c.fill(-4, 5, 0, 4, 5, 0, S('stripped_spruce_log', axis='x'))
    people.put(c, 1.6, 1, 2.3, 'worker_woman', yaw=170, hat='ribbon_straw', hand=False); bit(c, 1.4, 2.02, 1.4, 'white_wool', (.7, .1, .5), 15); bit(c, -1.6, 2.02, 1.5, 'light_blue_wool', (.6, .14, .5), 60); bit(c, -.4, 2.0, 1.5, 'yellow_concrete', (.18, .1, .12), 30)
    for x, z, a in ((-9, 6, 8), (-4, 8, 355), (3, 7, 4)): put(c, x + .5, c.ground(x, z) + 1, z + .5, 'sheets_line', a, 1.0); [c.fill(x + d, c.ground(x + d, z) + 1, z, x + d, c.ground(x, z) + 2, z, 'spruce_fence') for d in (-2, 2)]
    for x, z in ((6, 3), (-6, 2)): (c.set(x, c.ground(x, z) + 1, z, 'composter[level=0]'), bit(c, x + .5, c.ground(x, z) + 1.6, z + .5, 'white_wool', (.8, .5, .8), 12))
    for x, z, col in ((-3.6, 2.6, 'red_wool'), (3.4, 2.8, 'yellow_wool'), (-2.6, 3.3, 'white_wool')): bit(c, x, 1, z, 'composter[level=0]', (.6, .42, .6), 20 * x); bit(c, x, 1.3, z, col, (.5, .26, .5), 31 * x)
    for k, (x, col) in enumerate(((-3.2, 'light_blue_wool'), (-2.5, 'white_wool'), (2.7, 'orange_wool'), (3.3, 'white_wool'))): A.slat(c, (x, 4.15, -2.3), (x, 3.2 - .2 * (k % 2), -2.32), col, .56, .03)
    A.slat(c, (-3.5, 4.2, -2.3), (3.7, 4.2, -2.3), 'stripped_oak_log', .05, .05); F.bench(c, -2, 1, -2, 'south', 3, 'plank'); put(c, -2.6, 1.55, -1.5, 'coffee_pot', 60); put(c, -2.1, 1.55, -1.5, 'coffee_cup', 200); put(c, 2.6, 1, -1.9, 'crab', 200, .18)
    c.sign(5, 1, -2, ['洗衣妇忠告', '听见怪响', '先跑', '再看是什么'], None, 14, 'spruce'); c.sound_spot(0, 2, 3, 'event.sheet_flap', 260, 14, .5); L.coconut(w, 98, w.ground(98, 178), 178, 1.0, lean=60)


# ------------------------------------------------------------------ fishermen's huts
def hut(w, x, z, W, D, y, turns=0, wall='bahareque', sch='barro', roof='palma', seed=0, bed=None):
    """Hut on piles: deck y, front to the north (local z 0 .. D), free cells 1..W-2 x 2..D-2. Returns its frame (y 0 = floor block)."""
    c = w.frame(x, y, z, turns); c.clear(0, 1, 0, W, 9, D + 1); r = c.w.rng
    for a in range(0, W + 1): [c.set(a, 0, b, S(one(c, 'spruce_slab', 'spruce_slab', 'oak_slab'), type='top') if b < 2 or b == D else 'spruce_planks') for b in range(0, D + 1)]
    for a in sorted({0, W // 2, W}):
        for b in range(0, D + 1, 4 if D % 4 == 0 else 3): g = c.ground(a, b); c.fill(a, min(g + 1, 0), b, a, 0, b, 'stripped_spruce_log')
    for (a0, b0, a1, b1, o) in ((0, 2, W, 2, 'n'), (0, D, W, D, 's'), (0, 2, 0, D, 'w'), (W, 2, W, D, 'e')): A.wall(c, a0, b0, a1, b1, 1, 3, wall, sch, .45, o, plinth=0) if wall == 'clapboard' else A.wall(c, a0, b0, a1, b1, 1, 3, wall, sch, .45, o)
    c.clear(1, 1, 3, W - 1, 3, D - 1); A.roof(c, [(-1, 0, W + 1, D + 1)], 4, roof, 1 if roof.startswith('palma') else .5, ridge=None, wear=.7, gables='' if roof.startswith('palma') else 'ew')
    for a in (0, W): c.fill(a, 1, 0, a, 3, 0, 'spruce_fence')
    return c


def fishers(w):
    """Three huts, x -67..-38, z 205..222, on a common boardwalk at z 206; decks at y 65."""
    y = 65; g = w.rng; patch(w, -70, 198, -36, 214, None, [('grass_block', 2.2), ('coarse_dirt', 1), ('packed_mud', 2.4), (SAND, 1.6)], 3.4, 121, only=SOIL)
    for x in range(-68, -37):
        for z in (208, 209): w.set(x, y, z, S(one(w, 'spruce_slab', 'spruce_slab', 'oak_slab', 'dark_oak_slab'), type='top')); w.clear(x, y + 1, z, x, y + 3, z)
        if x % 4 == 0: w.fill(x, min(w.ground(x, 209) + 1, y), 207, x, y, 207, 'stripped_spruce_log'); w.set(x, y + 1, 207, 'spruce_fence')
    for x in (-53, -44): w.set(x, 65, 207, S('spruce_stairs', facing='south')); w.set(x, 66, 207, 'air'); w.set(x + 1, 65, 207, S('spruce_stairs', facing='south')); w.set(x + 1, 66, 207, 'air')
    # A: the family (free cells 1..6 x 3..8)
    c = hut(w, -66, 210, 7, 9, y, 0, 'bahareque', 'cal_azul', 'palma'); c.door(3, 1, 2, 'south', 'spruce', open=True); A.window_shutters(A.face(c, 0, 2, 5, 'w'), 1, 1, 'barro', sill=None, hood=False); A.window_shutters(A.face(c, 5, 2, 9, 's'), 2, 1, 'barro', sill=None, hood=False)
    A.floor(c, 1, 3, 6, 8, 0, 'tablas'); F.hearth(c, 5, 1, 3, 'south'); F.hammock(c, 3, 1, 7, 'south', 'red', 6); F.trunk(c, 1, 1, 8, 'north', 'chest', ('{Slot:0b,id:"minecraft:cod",count:5}', '{Slot:4b,id:"minecraft:fishing_rod",count:1}'))
    F.table(c, 3, 1, 5, 'south', 2, 1, 'spruce', 'trestle'); item(c, 3.4, 2.07, 5.5, 'cod', .5, 30, True); item(c, 4.1, 2.07, 5.4, 'cod', .5, 70, True); item(c, 4.6, 2.07, 5.6, 'iron_sword', .4, 100, True); F.oil_lamp(c, 3.0, 2.05, 5.3, .45); F.chair(c, 2, 1, 5, 'east', 'stool'); F.crib(c, 1, 1, 4, 'south', 'yellow'); F.shelf_row(c, 6, 2, 6, 'west', 2, 1, 'spruce', ('bread', 'decorated_pot', 'salmon', 'honey_bottle'), 1)
    F.crucifix(c, 1, 2, 3, 'south', .5); F.prop(c, 5.4, 3.7, 7.4, 'fish_string', .9, 90, True); hang(c, 2, 3, 5); c.sign(6, 2, 8, ['鱼比人早起', '人比猫晚吃'], 'west', wood='spruce'); F.lamp(c, 4, 3, 7, 9); F.rug(c, 2, 4, 4, 4, 1, 'wayuu', 'stripes')
    c.set(6, 1, 1, 'barrel[facing=up]')
    # B: nets and smoke (free cells 1..7 x 3..7)
    c = hut(w, -55, 210, 8, 8, y, 0, 'clapboard', 'gris', 'zinc_rojo'); c.door(4, 1, 2, 'south', 'spruce', open=True); [A.window_shutters(A.face(c, 8, 2, z, 'e'), 1, 1, 'gris', sill=None, hood=False) for z in (4, 6)]
    A.floor(c, 1, 3, 7, 7, 0, 'tablas'); band(c, 1, 3, 7, 7, 1, ['stripped_spruce_wood', 'stripped_oak_wood', 'stripped_oak_wood']); put(c, 2.6, 1.3, 7.7, 'sb_net', 180, .95); put(c, 1.2, 1.2, 5.2, 'sb_net', 90, .85); c.set(4, 1, 5, 'mud_bricks'); c.set(4, 2, 5, 'campfire[lit=true]'); [F.prop(c, 3.2 + 1.2 * k, 3.96, 5.5, 'fish_string', .95, 90 * (k % 2), True) for k in range(3)]; c.emit(4.5, 4, 5.5, 'campfire_cosy_smoke', (.3, .1, .3), .005, 1, 12, 24)
    F.barrels(c, 7, 1, 3, 'west', 1, 1); A.slat(c, (7.6, 1, 5.2), (7.8, 3.7, 6.4), 'stripped_oak_log', .09, .09); A.slat(c, (7.5, 1, 4.9), (7.8, 3.6, 5.9), 'stripped_spruce_log', .09, .09); put(c, 5.2, 1, 3.5, 'mango_basket', 0, .6); [bit(c, 5.0 + .22 * k, 1.32, 3.5, 'white_wool' if k % 2 else 'red_wool', .16, 30 * k) for k in range(3)]; F.table(c, 2, 1, 7, 'south', 1, 1, 'spruce', 'trestle'); item(c, 2.5, 2.07, 7.4, 'salmon', .5, 30, True); F.sack(c, 6.4, 1, 7.3, 'salt', .9); F.sack(c, 5.6, 1, 7.4, 'salt', .8, 40); F.spinning_loom(c, 1, 1, 3, 'south', 'white'); F.shelf_row(c, 5, 2, 7, 'north', 2, 1, 'spruce', ('string', 'fishing_rod', 'lead', 'honeycomb'), 1); hang(c, 2, 3, 5); F.chair(c, 2, 1, 5, 'south', 'hide'); item(c, 3.4, 1.02, 6.4, 'string', .5, 20, True); F.lamp(c, 6, 3, 5, 9)
    c.sign(7, 2, 3, ['网眼大小', '以良心为准'], 'west', wood='spruce'); [c.set(x, 1, 1, k) for x, k in ((1, 'barrel[facing=up]'), (7, 'composter[level=2]'))]
    # C: the old man who caught one of them once (free cells 1..5 x 3..7)
    c = hut(w, -44, 210, 6, 8, y, 0, 'zinc', 'barro', 'palma_gris'); c.door(2, 1, 2, 'south', 'spruce', open=False); A.window_shutters(A.face(c, 2, 2, 8, 's'), 1, 1, 'barro', sill=None, hood=False); A.window_shutters(A.face(c, 6, 2, 5, 'e'), 1, 1, 'barro', sill=None, hood=False)
    A.floor(c, 1, 3, 5, 7, 0, 'tablas_z'); F.cot(c, 1, 1, 7, 'north', 'white'); F.table_round(c, 4, 1, 5, 'spruce', None, 16, 12); put(c, 4.5, 1.77, 5.5, 'candlestick', 0, .2); F.lamp(c, 4, 2, 5, 10); put(c, 4.2, 1.77, 5.75, 'compass_box', 30, .24); F.chair(c, 4, 1, 6, 'north', 'hide'); F.shelf(c, 3, 2, 3, 'south', ('nautilus_shell', F.bottle(0x2FA6C6), 'turtle_scute'), 'spruce'); F.shelf(c, 4, 2, 3, 'south', ('heart_of_the_sea', 'bone', 'clock'), 'spruce')
    c.sign(5, 2, 4, ['钓上过一位', '她骂了我', '很久，放了'], 'west', wood='spruce'); put(c, 5.3, 1, 7.3, 'sb_net', 225, .4); F.trunk(c, 5, 1, 3, 'south', 'chest', ('{Slot:0b,id:"minecraft:prismarine_shard",count:1}', '{Slot:4b,id:"minecraft:paper",count:6}')); c.set(1, 1, 3, 'decorated_pot'); hang(c, 3, 3, 5); item(c, 2.8, 1.02, 6.6, 'tropical_fish', .4, 0, True); F.rug(c, 2, 5, 3, 6, 1, 'straw'); F.water_jars(c, 1, 1, 4, 'east'); F.crucifix(c, 1, 2, 6, 'east', .5); F.prop(c, 4.6, 3.7, 3.7, 'fish_string', .8, 0, True); A.slat(c, (1.2, 2.9, 7.94), (3.0, 2.9, 7.94), 'bone_block', .5, .05); [A.slat(c, (1.4 + .3 * k, 2.5, 7.93), (1.45 + .3 * k, 3.3, 7.93), 'bone_block', .06, .06) for k in range(5)]; c.set(3, 1, 3, 'air')
    c.entity(5.4, 1, 1.4, '{id:"minecraft:cat",variant:"minecraft:tabby",Sitting:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b}', yaw=150)
    # racks, boats, the man mending
    for x in (-58, -50): put(w, x + .5, 65.1, 203.5, 'sb_net', 4, 1.05); [bit(w, x + .5 + d, 65, 203.5, 'spruce_planks', (.14, 2.3, .14)) for d in (-1.6, 1.6)]
    people.put(w, -47.2, 65, 204.0, 'worker', yaw=170, hat='vueltiao', hand=False)
    [w.entity(x, 62.6, z, '{id:"minecraft:%s"}' % k, yaw=a) for x, z, k, a in ((-57.4, 221.6, 'acacia_boat', 70), (-46, 221.8, 'dark_oak_boat', 110))]
    [w.fill(x, 66, 210, x, 68, 210, 'spruce_fence') or w.set(x, 69, 210, 'lantern') for x in (-57, -46)]; w.sound_spot(-52, 66, 214, 'place.river', 600, 18, .8); L.coconut(w, -62, 64, 202, 1.0, lean=300); L.coconut(w, -40, 64, 203, .9, lean=200)


# ------------------------------------------------------------------ the airfield of Gaston
def airfield(w):
    """x 34..104, z 121..160 at y 68: a flying field in perfect order, everything there but the aeroplane."""
    w.level(38, 122, 103, 156, 68, 'grass_block', clear_to=24, skirt=6)
    X, Z = np.meshgrid(np.arange(38, 104), np.arange(138, 151)); X, Z = X.ravel(), Z.ravel(); t = A.noise(X, 0 * X, Z, (7, 1, 2.2), 131) + .12 * (np.abs(Z - 144) > 5)
    w.paint(X, 0 * X + 68, Z, lambda a, b, d: np.where(t > .62, S('grass_block'), np.where(t > .5, S('coarse_dirt'), np.where(t > .3, S('packed_mud'), S(SAND)))))
    for z in (137, 151): [w.set(x, 68, z, 'smooth_quartz' if (x // 2) % 3 else 'grass_block') for x in range(38, 104)]
    for x in range(46, 100, 9): w.fill(x, 68, 144, x + 4, 68, 144, 'calcite')
    for a, l in ((40, 'M'),): [w.set(40 + dx, 68, 140 + dz, 'smooth_quartz') for dx, dz in [(0, k) for k in range(9)] + [(6, k) for k in range(9)] + [(1, 1), (2, 2), (3, 3), (4, 2), (5, 1), (3, 4)]]
    lm = [(x, z) for x in range(42, 104, 12) for z in (136, 152)]
    for x, z in lm: w.set(x, 69, z, 'cobblestone_wall'); w.set(x, 70, z, 'lantern')
    hangar(w.frame(84, 68, 134))
    # wind sock, waiting place, the crate
    w.fill(56, 69, 133, 56, 75, 133, 'spruce_fence'); w.set(56, 69, 133, 'cobblestone_wall'); put(w, 58.0, 75.0, 133.5, 'sb_sock', 0, 1.3); w.fill(56, 76, 133, 56, 76, 133, 'lightning_rod[facing=up]')
    people.put(w, 66.5, 69, 137 - 1.4, 'gaston', yaw=-60, pitch=-38); put(w, 68.4, 69, 136.0, 'telescope', 300, 1.0); put(w, 65.9, 69, 131.2, 'bicycle', 184); put(w, 72.6, 69, 137.4, 'parasol_white_table', 0, .92); F.chair(w, 70, 69, 137, 'east', 'wicker'); F.chair(w, 74, 69, 137, 'west', 'wicker'); put(w, 70.5, 69.55, 137.5, 'book_stack', 30, .34)
    c = w.frame(48, 68, 131); c.fill(-2, 1, -1, 1, 1, 1, 'spruce_slab[type=top]'); [c.fill(x, 1, -1, x, 1, 1, 'stripped_spruce_log[axis=z]') for x in (-2, 1)]; c.fill(-2, 2, -1, 1, 3, 1, 'oak_planks'); [c.fill(x, 2, z, x, 3, z, 'stripped_spruce_log') for x in (-2, 1) for z in (-1, 1)]; c.fill(-2, 4, -1, 1, 4, 1, 'spruce_slab')
    for z, yw in ((2.02, 0), (-1.02, 180)): c.text(0, 3.0, z, ['坦噶尼喀', '马孔德部落 收'], 1.5, yw, 0, '#3a1f14'); c.text(0, 2.35, z + (.0 if yw == 0 else 0), ['易碎：飞机一架'], .8, yw, 0, '#a82429')
    c.sign(3, 1, 2, ['空箱退回', '附言：他们', '很喜欢，', '不还了'], None, 1, 'spruce'); [bit(c, x, 1, z, 'hay_block', (.9, .14, .7), 40 * x) for x, z in ((2.6, .4), (-3, 1.6))]; put(c, 2.4, 1, -.6, 'suitcase', 200)
    w.fill(37, 69, 141, 37, 72, 141, 'stripped_spruce_log'); w.fill(37, 69, 147, 37, 72, 147, 'stripped_spruce_log'); w.fill(37, 73, 140, 37, 73, 148, S('stripped_spruce_log', axis='z')); put(w, 36.9, 73.95, 144.5, 'sb_sign_air', 90, 2.0); [w.set(37, 74, z, 'lantern') for z in (140, 148)]
    A.fence(w, [(37, 139), (37, 124)], 'blanca'); A.fence(w, [(37, 149), (37, 155), (102, 155)], 'blanca')
    for x, z, k, a in ((90, 141, 'cow', 40), (94, 147, 'cow', 200), (58, 147, 'chicken', 80), (60, 146, 'chicken', 190), (55, 149, 'chicken', 300)): w.animal(x + .5, 69, z + .5, k, a, '{Silent:1b,variant:"minecraft:warm"}')
    w.sign(39, 69, 139, ['跑道', '请牛靠边', '着陆时'], None, 4, 'spruce'); tufts(w, 38, 122, 103, 156, 68, .1, ('short_grass', 'short_grass', 'fern', 'short_grass', 'azure_bluet', 'oxeye_daisy'), .01, mask=lambda x, z: not 136 <= z <= 152)


def hangar(c):
    """Barrel-roofed zinc hangar, front south at z 0; free cells x -9..9, z -12..-1, and Gaston's office to the west, x -16..-11, z -7..-1."""
    R = 10.6; H0 = 4; c.clear(-19, 1, -15, 13, 14, 4)
    f = lambda k: (lambda X, Y, Z: (Y >= 3.5) & ((X / (R + k)) ** 2 + ((Y - H0) / (5.6 + k * .8)) ** 2 <= 1))
    smooth(c, -12, 4, -14, 12, 11, 1, f(.55), {'full': {'polished_andesite': 3, 'andesite': 2, 'waxed_exposed_cut_copper': 1}, 'stairs': 'polished_andesite_stairs', 'slab': 'polished_andesite_slab'}, hollow=f(-.55))
    for x in (-10, 10): A.wall(c, x, -13, x, 0, 1, 4, 'zinc', 'barro', .4, 'w' if x < 0 else 'e')
    e = lambda X, Y, Z: (Y >= 1) & (np.abs(X) <= 10) & ((Y <= 4) | ((X / R) ** 2 + ((Y - H0) / 5.6) ** 2 <= 1.0)); c.shape(-11, 1, -13, 11, 11, -13, e, 'birch_planks'); c.shape(-11, 5, 0, 11, 11, 0, e, 'birch_planks'); c.shape(-11, 8, 0, 11, 8, 0, e, 'mangrove_planks'); c.shape(-11, 8, -13, 11, 8, -13, e, 'mangrove_planks')
    for x0 in (-3, 1): A.window_arch(A.face(c, x0 + 2, 5, -13, 'n'), 2, 3, 'cal_tierra', 'round', 'white_stained_glass_pane')
    for x in (-10, 10): c.fill(x, 1, 0, x, 5, 0, 'stripped_spruce_log')
    for x0, x1 in ((-9, -6), (6, 9)): c.fill(x0, 1, 1, x1, 4, 1, 'birch_planks'); c.fill(x0, 2, 1, x1, 2, 1, 'mangrove_planks'); c.fill(x0, 5, 1, x1, 5, 1, 'spruce_slab')
    c.fill(-9, 5, 1, 9, 5, 1, S('spruce_slab', type='bottom')); c.fill(-9, 0, -12, 9, 0, 0, 'smooth_stone'); c.replace(-9, 0, -12, 9, 0, 0, 'smooth_stone', {'andesite': 1, 'polished_andesite': 1, 'stone': 1}, .3)
    for z in (-10, -6, -2): c.fill(-9, 5, z, 9, 5, z, S('stripped_spruce_log', axis='x')); [c.fill(x, 6, z, x, 8 if x == 0 else 7, z, 'spruce_fence') for x in (-5, 0, 5)]
    put(c, .5, 1.015, -6, 'sb_outline', 0, 3.2); A.rope(c, (.5, 4.9, -6), (.5, 2.6, -6), 0, 'gray_concrete', .06)
    c.prop(.5, 2.3, -5.8, 'aeroplane_toy', .5, 20) ; F.workbench(c, -5, 1, -12, 'south', 3); F.tool_rack(c, -8, 2, -12, 'south', 3); F.barrels(c, 8, 1, -12, 'south', 3, 2); F.shelf_row(c, 4, 2, -12, 'south', 3, 1, 'birch', (F.bottle(0xF0B030), F.bottle(0xA82429), 'copper_ingot', 'spyglass', 'compass'), 1)
    # spares for everything that has not come
    put(c, .5, 1, -9.7, 'sb_rotary', 0, 1.05); put(c, 9.78, 3.05, -6.4, 'sb_wing', 90, 1.5); put(c, 6.2, 1, -2.7, 'sb_wheels', 60, .9); put(c, -9.78, 3.9, -5.6, 'sb_wing', 270, 1.3)
    for k, col in enumerate(('red_wool', 'white_wool', 'yellow_wool')): A.slat(c, (4.5 + .1 * k, 1.12 + .22 * k, -11.2 + .25 * k), (7.0, 1.12 + .22 * k, -11.2 + .25 * k), col, .22, .22)
    for x in (-8, -7, -6): F.chair(c, x, 1, -1, 'east', 'wicker' if x == -7 else 'cane')
    c.sign(-5, 1, -1, ['候机室', '第一排'], None, 12, 'birch')
    for x in (-7.6, -4.4): A.slat(c, (x - .4, 1, -3), (x + .1, 1.9, -3), 'stripped_oak_log', .1, .1); A.slat(c, (x + .6, 1, -3), (x + .1, 1.9, -3), 'stripped_oak_log', .1, .1)
    A.slat(c, (-8.0, 2.0, -3), (-4.0, 2.0, -3), 'stripped_mangrove_log', .34, .1); bit(c, -6, 1.9, -3, 'gold_block', (.3, .22, .3), 45)                        # spare propeller on trestles
    c.fill(7, 1, -6, 8, 2, -5, 'oak_planks'); c.fill(7, 1, -8, 8, 1, -7, 'spruce_planks'); bit(c, 8, 3, -5, 'hay_block', (1.6, .1, 1.5), 10); c.text(6.97, 2.1, -5, ['布鲁塞尔', '螺旋桨 两只', '左 / 左'], .7, 90, 0, '#3a1f14'); put(c, 7.8, 2, -7.2, 'typewriter', 100, .4)
    F.map_wall(c, -9, 2, -8, 'east'); F.clock(c, -9, 2, -3, 'east', 'wall'); c.sign(-9, 2, -2, ['距飞机到达', '还有：几天', '（天天如此）'], 'east', wood='birch')
    for x, z in ((-5, -4), (5, -4), (0, -8), (-6, -9), (6, -9)): hang(c, x, 4, z)
    c.text(5.4, 3.0, -11.96, ['正正正正正正正', '正正正正正正正', '正正正正正丅'], 1.5, 0, 0, '#5a2a1c', extra='{view_range:.6f}')
    F.hammock(c, -1, 1, -11, 'south', 'red', 4, True); F.table_round(c, -8, 1, -6, 'spruce', None, 16, 12); put(c, -7.5, 1.77, -5.5, 'chess_board', 90, .3); F.chair(c, -8, 1, -7, 'south', 'ladder'); F.chair(c, -8, 1, -5, 'north', 'ladder'); put(c, 3.4, 1, -11.3, 'trunk_stack', 0, .8); put(c, 8.4, 1, -10.4, 'suitcase', 80)
    for k, col in enumerate(('red_wool', 'white_wool', 'light_blue_wool', 'yellow_wool', 'white_wool')): bit(c, -8.4 + 4.0 * k, 4.2, -5.5, col, (.9, .62, .04))
    F.lamp(c, 0, 4, -4, 9); c.set(9, 1, -9, 'barrel[facing=up]'); c.set(9, 1, -2, 'barrel[facing=up]'); c.set(9, 2, -2, 'barrel[facing=up]'); c.sign(8, 2, -2, ['汽油', '保质期：', '早过了'], 'west', wood='birch'); dust(c, 6.4, -9.4, 1, 1.2, 1)
    # office
    o = c.frame(-17, 0, 0); o.fill(0, 0, -8, 7, 0, 0, 'spruce_planks')
    for a in ((0, 0, 7, 0, 's'), (0, -8, 7, -8, 'n'), (0, -8, 0, 0, 'w')): A.wall(o, *a[:4], 1, 5, 'clapboard', 'cal_almagre', .3, a[4])
    o.clear(1, 1, -7, 6, 4, -1); o.fill(7, 1, -8, 7, 4, 0, 'pale_oak_planks'); A.roof(o, [(-1, -9, 6, 1)], 6, 'zinc_pintado', .5, ridge=None, wear=.2); ceiling(o, 1, -7, 6, -1, 5, 'pale_oak_planks', 'mangrove', 'z', 3, 1)
    band(o, 1, -7, 6, -1, 1, ['mangrove_planks', 'stripped_cherry_wood', 'pale_oak_planks', 'pale_oak_planks']); A.door(o.frame(2, 1, 0), 1, 3, 'cal_almagre', 'glass', None, True); A.window_shutters(o.frame(5, 2, 0), 1, 2, 'cal_almagre', flowers='allium'); A.window_shutters(A.face(o, 0, 2, -4, 'w'), 2, 2, 'cal_almagre'); o.clear(7, 1, -3, 7, 2, -3); o.door(7, 1, -3, 'east', 'pale_oak')
    A.floor(o, 1, -7, 6, -1, 0, 'tablas'); F.rug(o, 2, -5, 4, -3, 1, 'persian'); put(o, 3.5, 1, -5.9, 'sb_drawing', 0, 1.0); F.chair(o, 4, 1, -5, 'north', 'stool'); F.telegraph_desk(o, 5, 1, -7, 'south', 3)
    o.painting(1, 3, -7, 'south', 'macondo:butterflies_case'); [F.birdcage(o, x, 4, z, 'hanging', 0, None, b) for x, z, b in ((1, -2, 2), (1, -6, 1))]; F.shelf(o, 6, 3, -5, 'west', ('spyglass', F.bottle(0xF0B030), 'clock'), 'birch'); F.shelf(o, 6, 3, -6, 'west', ('book', 'compass', 'feather'), 'birch')
    F.bed_simple(o, 1, 1, -1, 'north', 'white', 'red', 'birch') ; o.set(5, 1, -1, 'decorated_pot'); F.hat_stand(o, 6, 1, -1, 'pith_helmet'); o.set(3, 4, -3, S('lantern', hanging=True)); F.lamp(o, 5, 4, -6, 9); F.prop(o, 4.6, 4.9, -2.4, 'aeroplane_toy', .9, 210, True); put(o, 5.6, 1, -4.4, 'sb_mailbags', 80, .5)
    o.lectern(2, 1, -1, 'north', '候机日记', '加斯通', ['第一天\n\n飞机已装船。', '第九十天\n\n飞机仍在船上。\n船在哪里，\n没有人问过船。', '第一百二十天\n\n来信：飞机已送达。\n送达的地方\n也叫这个名字，\n差一个字母。\n差一个大洲。']); item(o, 2.6, 1.03, -3.4, 'paper', .4, 20, True); item(o, 3.4, 1.03, -2.7, 'paper', .4, 120, True); put(o, 4.5, 2.07, -6.4, 'coffee_cup', 0)


# ------------------------------------------------------------------ the south bank: mail, mule, the way out, the women in the water
SOUTH = [(47, 222), (45, 231), (36, 240), (23, 247), (12, 254), (5, 262)]


def south(w):
    """From the bridge to the swamp: post hut at (33..41, 226..234), road, boardwalk x 2..5 from z 262, the reed hide at (-19, 262)."""
    path(w, SOUTH, 4, 'tierra'); g = w.rng
    # post hut
    w.level(30, 225, 41, 234, 65, 'grass_block', clear_to=12, skirt=4); patch(w, 28, 223, 44, 237, None, [('grass_block', 2), ('coarse_dirt', 1), ('packed_mud', 3), (SAND, 1)], 3.4, 141, only=SOIL)
    c = w.frame(35, 65, 232, 0); c.fill(-4, 0, -6, 3, 0, 0, 'spruce_planks');
    for a in ((-4, 0, 3, 0, 's'), (-4, -6, 3, -6, 'n'), (-4, -6, -4, 0, 'w'), (3, -6, 3, 0, 'e')): A.wall(c, *a[:4], 1, 4, 'cal', 'cal_almagre', .4, a[4])
    c.clear(-3, 1, -5, 2, 4, -1); ro = A.roof(c, [(-5, -7, 4, 2)], 5, 'teja_vieja', .5, gables='ew', wear=.6); [A.roof_gables(c, ro, s, l, -6, 0, 5, 'smooth_quartz') for s, l in (('w', -4), ('e', 3))]; ceiling(c, -3, -5, 2, -1, 5 - 0, 'spruce_planks', 'dark_oak', 'z', 3, 1); c.fill(-3, 5, -5, 2, 5, -1, 'spruce_planks')
    band(c, -3, -5, 2, -1, 1, ['stripped_mangrove_log', 'smooth_sandstone', 'smooth_sandstone', 'smooth_quartz']); A.floor(c, -3, -5, 2, -1, 0, 'ladrillo'); c.clear(3, 1, -3, 3, 2, -3); c.door(3, 1, -3, 'west', 'mangrove', open=True); A.window_shutters(c.frame(-1, 2, 0), 2, 2, 'cal_almagre', flowers='poppy'); A.window_reja(A.face(c, 0, 2, -6, 'n'), 2, 2, 'cal_almagre')
    F.shelf_row(c, -1, 2, -5, 'south', 5, 2, 'mangrove', ('paper', 'paper', 'map', 'paper', 'writable_book', 'bundle'), .95); [c.set(x, 1, -5, k) for x, k in ((-3, 'barrel[facing=south]'), (-2, 'mangrove_planks'), (0, 'mangrove_planks'), (1, 'barrel[facing=south]'))]; bit(c, -1.4, 2.02, -4.5, 'white_wool', (.4, .1, .3), 20); F.clock(c, 2, 2, -5, 'south', 'cuckoo'); F.rug(c, -1, -4, 1, -3, 1, 'sb_sand', 'stripes'); F.table(c, -1, 1, -2, 'south', 3, 1, 'dark_oak', 'plain'); F.scales(c, -1.2, 2.05, -1.5, .7); put(c, .6, 2.05, -1.5, 'sb_mailbags', 0, .32); [item(c, -.6 + .35 * k, 2.07, -1.4 + .12 * (k % 2), 'paper', .3, 40 * k, True) for k in range(4)]
    put(c, 1.9, 1, -4.0 + 2.6, 'sb_mailbags', 200, .8); put(c, -2.2, 1, -1.5, 'sb_mailbags', 90, .72); F.chair(c, -1, 1, -3, 'south', 'cane'); c.set(0, 4, -2, S('lantern', hanging=True)); F.lamp(c, -2, 4, -4, 9); c.painting(-3, 3, -2, 'east', 'macondo:flat_earth_orange'); c.sign(-3, 2, -3, ['地是圆的', '寄丢的信', '会自己回来'], 'east', wood='mangrove'); F.water_jars(c, -3, 1, -4, 'east')
    c.sign(2, 3, -4, ['邮件', '每月一次', '急件', '每月也一次'], 'west', wood='mangrove'); c.sign(4, 2, -4, ['沼泽邮局'], 'east', wood='dark_oak', color='yellow'); c.set(4, 1, -1, 'barrel[facing=up]'); F.plant(c, 4, 1, -5, 'fern', 1.6); A.lamp(c.frame(6, 0, 1, 3), 'aceite')
    # the mule with the mail
    w.animal(43.6, w.ground(43, 229) + 1, 229.5, 'mule', 35, '{Tame:1b,ChestedHorse:1b,Silent:1b,equipment:{saddle:{id:"minecraft:saddle",count:1}}}'); w.sign(41, w.ground(41, 226) + 1, 226, ['邮骡', '认得路', '不认得字'], None, 12, 'spruce')
    # boardwalk into the swamp
    pts = [(5, 262), (3, 272), (-2, 282), (1, 292), (-3, 300)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        for z in range(z0, z1 + 1):
            x = int(round(x0 + (x1 - x0) * (z - z0) / (z1 - z0)))
            for d in (-1, 0, 1): gr = w.ground(x + d, z); w.clear(x + d, 65, z, x + d, 68, z); w.set(x + d, 64, z, S(one(w, 'spruce_slab', 'spruce_slab', 'oak_slab', 'dark_oak_slab', 'spruce_slab'), type='top')); w.clear(x + d, 63, z, x + d, 63, z) if gr < 63 else None
            if z % 4 == 0: [w.fill(x + d, min(w.ground(x + d, z) + 1, 64), z, x + d, 65, z, 'stripped_spruce_log') or w.set(x + d, 65, z, 'spruce_fence') for d in (-2, 2)]
            if z % 12 == 0: w.set(x + 2, 66, z, 'spruce_fence'); w.set(x + 2, 67, z, 'lantern')
    for x, z in ((6, 261), (5, 261), (4, 261)): gr = w.ground(x, z); gr < 64 and w.set(x, gr + 1, z, 'spruce_slab')
    w.sign(8, w.ground(8, 259) + 1, 259, ['乌尔苏拉路', '找儿子时', '顺手找到的', '出路'], None, 3, 'dark_oak', 'yellow'); w.sign(1, w.ground(1, 260) + 1, 260, ['前方：', '有邮局的', '村庄', '两天'], None, 14, 'dark_oak', 'yellow')
    people.put(w, 1.3, 65, 277.5, 'ursula_young', yaw=195 - 180 + 180)
    # reed hide, and what one sees from it
    hx, hz = -14, 266; c = w.frame(hx, 64, hz, 0)
    for x in range(-1, 18):
        gr = w.ground(hx + x, 264); [w.set(hx + x, 64, 263 + d, S(one(w, 'spruce_slab', 'oak_slab', 'spruce_slab'), type='top')) or w.clear(hx + x, 65, 263 + d, hx + x, 67, 263 + d) for d in (0, 1)] if hx + x < 4 else None
    c.fill(-3, 0, -1, 3, 0, 4, 'spruce_planks'); [c.fill(x, c.ground(x, z) + 1, z, x, 0, z, 'stripped_spruce_log') for x in (-3, 3) for z in (-1, 4)]; c.clear(-3, 1, -1, 3, 6, 4)
    for a in ((-3, -1, 3, -1, 'n'), (-3, -1, -3, 4, 'w'), (3, -1, 3, 4, 'e'), (-3, 4, 3, 4, 's')): A.wall(c, *a[:4], 1, 3, 'bahareque', 'barro', .3, a[4])
    c.clear(-2, 1, 0, 2, 3, 3); c.clear(1, 1, -1, 1, 2, -1); c.door(1, 1, -1, 'south', 'spruce', open=True); c.fill(-3, 2, 0, -3, 2, 3, 'air'); c.fill(-2, 2, 4, 2, 2, 4, 'air'); c.fill(-3, 1, 0, -3, 1, 3, 'spruce_slab'); c.fill(-2, 1, 4, 2, 1, 4, 'spruce_slab'); c.fill(-3, 1, 4, -3, 3, 4, 'spruce_fence'); A.roof(c, [(-4, -2, 4, 5)], 4, 'palma_gris', 1, ridge=None)
    F.bench(c, 0, 1, 2, 'south', 3, 'plank'); hang(c, 2, 3, 1); F.shelf(c, -1, 2, 0, 'south', ('spyglass', F.bottle(0x2FA6C6), 'bread'), 'spruce'); c.set(-2, 1, 0, 'barrel[facing=up]'); put(c, -1.5, 2, .5, 'candlestick', 0, .2); item(c, -.4, 1.62, 2.4, 'spyglass', .4, 60, True)
    c.lectern(2, 1, 3, 'west', '芦苇棚观察簿', '值班人', ['第一夜\n\n三位。\n头发比我想的长。', '第二夜\n\n她们在唱。\n我把耳朵塞上，\n记录到此为止。', '第三夜\n\n耳塞掉了一只。', '第四夜\n\n（换了一个人的字迹）\n前任请假，未归。']); F.straw_mat(c, -2, 1, 1, 'south', 'cyan'); put(c, .4, 1.62, 2.5, 'coffee_cup', 40); c.frame_item(0, 2, 0, 'south', '{id:"minecraft:cod",count:1}'); item(c, 1.6, 1.02, 1.6, 'paper', .4, 60, True)
    c.sign(2, 2, 2, ['请勿搭话', '听懂的水手', '至今未归'], 'west', wood='spruce'); c.sign(-1, 2, -2, ['芦苇棚', '静'], 'north', wood='spruce'); F.lamp(c, 0, 3, 2, 7)
    lake = [(-24.5, 271.2, 250, 'a'), (-18.0, 278.6, 20, 'a'), (-27.5, 276.6, 320, 'a'), (-31.5, 270.5, 300, 'b'), (-22.5, 283, 160, 'b'), (-20.6, 274.6, 219, 'c')]
    for x, z, a, k in lake:
        for q in range(-2, 3):
            for r_ in range(-2, 3): X, Z = int(x) + q, int(z) + r_; w.ground(X, Z) >= 61 and w.name(X, 62, Z) != 'water' and q * q + r_ * r_ < 6 and (w.fill(X, 61, Z, X, 62, Z, 'water'), w.set(X, 60, Z, 'mud'), w.clear(X, 63, Z, X, 66, Z), w.height.__setitem__((Z + 512, X + 512), 60))
        put(w, x, {'a': 62.55, 'b': 62.3, 'c': 62.5}[k], z, 'sb_sirena_' + k, a, 1.15); w.emit(x, 63.0, z, 'splash', (.8, .02, .8), 0, 2, 12, 40)
    for x in range(-40, -10):                                                    # open water before the hide: weeds on the ground, so nothing taller will be planted there
        for z in range(266, 292):
            if math.hypot(x + 24, z - 276) < 14 and w.name(x, 62, z) == 'water' and w.ground(x, z) < 61 and g.random() < .22: w.set(x, w.ground(x, z) + 1, z, 'seagrass')
    w.sound_spot(-28, 63, 280, 'place.swamp_frogs', 720, 26, .8)


def roads(w):
    """Ways between the places, lamps along them and the big trees."""
    path(w, ROAD, 5, 'tierra'); path(w, LANE, 4, 'tierra'); path(w, WEST, 3, 'senda'); path(w, NORTH, 3, 'senda'); path(w, [(13, 128), (22, 122), (34, 121), (40, 128), (40, 138)], 3, 'senda')
    path(w, [(-17, 160), (-15, 172), (-6, 188), (-2, 199)], 3, 'senda'); path(w, [(-2, 201), (4, 198)], 3, 'senda'); path(w, [(-20, 203), (-34, 204), (-46, 205), (-66, 205)], 3, 'senda'); path(w, [(43, 195), (47, 194), (52, 186), (52, 174), (54, 164), (50, 156)], 3, 'senda'); path(w, [(52, 174), (66, 171), (80, 176), (84, 180)], 3, 'senda')
    lamps(w, [(26, 80), (17, 95, 2), (17, 116, 3), (10, 132, 3), (16, 152, 1), (7, 168, 3), (16, 180, 1), (-3, 97), (-30, 95), (-50, 89, 2), (-12, 164, 1), (-10, 182, 3), (26, 124), (50, 160, 3), (49, 192, 1), (48, 226, 3), (30, 246), (14, 256)])


def green(w):
    """Everything that grows, after everything that is built."""
    # esplanade before the two gates
    patch(w, -70, 100, 2, 109, None, [('grass_block', 1.4), ('coarse_dirt', 1.2), ('packed_mud', 3), (SAND, 2)], 4, 151, only=SOIL, mask=lambda X, Z: (X > -34) | ((X + Z * 3) % 7 < 3) | (np.abs(X + 52) < 6)); tufts(w, -70, 100, 2, 109, None, .16)
    L.royal_palm(w, -31, 64, 104, .9); L.royal_palm(w, -1, 64, 104, .85); L.flamboyant(w, 9, w.ground(9, 119), 119, .85); L.dead_tree(w, -43, 64, 104); L.royal_palm(w, -60, 64, 106, .95)
    # the plain between garden and river
    L.banana_rows(w, (-66, 164, -36, 192), 4, 'z'); L.vegetables(w, -30, 164, -20, 176, 'maize', 'x'); A.fence(w, [(-68, 162), (-34, 162), (-34, 194), (-68, 194), (-68, 162)], 'estacas', gaps=[(-34, 178), (-34, 179), (-50, 194), (-51, 194)])
    L.ceiba(w, 24, w.ground(24, 152), 152, .95); L.mango(w, -6, w.ground(-6, 172), 172, .95); L.guayacan(w, 2, w.ground(2, 184), 184, .9); L.guadua(w, -24, 64, 196, .9)
    for x, z, k in ((-12, 194, 0), (30, 168, 1), (60, 166, 2), (76, 168, 0), (54, 118, 1), (76, 112, 2), (22, 74 + 4, 0)): (L.coconut, L.almond, L.acacia)[k](w, x, w.ground(x, z), z, .9)
    def free(x0, z0, x1, z1, holes=()):
        v = ~IS_AIR[w.a[64:72, z0 + 512:z1 + 513, x0 + 512:x1 + 513]].all(0); xx, zz = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
        for hx, hz, r in holes: v |= np.hypot(xx - hx, zz - hz) < r
        return v
    L.reeds(w, (-46, 262, -4, 300), 1.3, keep=free(-46, 262, -4, 300, ((-22, 274, 9.5), (-26, 276, 9), (-17, 270, 4), (-30, 271, 5)))); L.lilies(w, (-50, 266, -8, 300), .3, keep=free(-50, 266, -8, 300, ((-24.5, 271, 2.5), (-18, 279, 2.5), (-27.5, 277, 2.5), (-20.6, 274.6, 2.8)))); L.reeds(w, (-72, 216, 30, 228), .6, keep=free(-72, 216, 30, 228, ((-17, 221, 10), (-2, 224, 6))))
    tufts(w, -20, 160, 30, 198, None, .14); w.animal(-14.5, 65, 176.5, 'cow', 60, '{Silent:1b,variant:"minecraft:warm"}')


def build(w):
    w.tag = 'southbank'; P.build()
    land(w); river(w); canal(w); quay(w); roads(w); nino(w); ice_factory(w); nigromanta(w); airfield(w); boatyard(w); washing(w); fishers(w); bridge(w); south(w); raft(w); green(w)
