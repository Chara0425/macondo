"""Architecture of a Caribbean Colombian town, 1830-1930.  1 block = 1 metre.

Conventions
  * c is any Canvas (World or frame).  Fronts face south (+z).  Turn things with c.frame(x, y, z, turns).
  * Whole objects (house, stall, well, tent, lamp ...): y=0 is the ground surface block, things stand on y=1.
  * Openings (doors, windows, arcades ...): the frame's z=0 is the wall itself, outdoors is z=+1, x=0,y=0 is the lower
    left block of the hole seen from outside.  `face(c, x, y, z, 's')` gives such a frame for a wall that looks s/n/e/w.
  * scheme is a key of SCHEMES (or a Scheme).  wear 0..1: 0 freshly painted, .35 lived in, .8 falling to pieces.
Run connect.join over the area afterwards: fences, walls, panes and stair corners are left unjoined here.
"""
import math

import numpy as np
from scipy import ndimage

from . import blocks as bl
from .blocks import S, AIR
from .world import VEC, OPP

TAU = math.tau

# ------------------------------------------------------------------ materials
_WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo', 'crimson', 'warped')


class Fam:
    """A material and its shaped blocks: .b block  .st stairs  .sl slab  .w wall  .f fence  .td trapdoor  .d door  .gate  .bt button
    .log .strip (bare log) .wood (bare wood all round)."""
    def __init__(self, name, b, st, sl, w=None, f=None, td=None, d=None):
        self.name, self.b, self.st, self.sl, self.w, self.f, self.td, self.d = name, b, st, sl, w or f, f or w, td, d
        if name in _WOODS:
            self.gate, self.bt, self.shelf = name + '_fence_gate', name + '_button', name + '_shelf'
            stem = {'bamboo': 'bamboo_block', 'crimson': 'crimson_stem', 'warped': 'warped_stem'}.get(name, name + '_log')
            self.log, self.strip = stem, 'stripped_' + stem
            self.wood = 'stripped_' + {'bamboo': 'bamboo_block', 'crimson': 'crimson_hyphae', 'warped': 'warped_hyphae'}.get(name, name + '_wood')


FAM = {w: Fam(w, w + '_planks', w + '_stairs', w + '_slab', None, w + '_fence', w + '_trapdoor', w + '_door') for w in _WOODS}
for _n, _b, _s, _w in (('quartz', 'smooth_quartz', 'smooth_quartz', None), ('sandstone', 'smooth_sandstone', 'smooth_sandstone', 'sandstone'), ('cut_sandstone', 'cut_sandstone', 'sandstone', 'sandstone'),
                       ('red_sandstone', 'smooth_red_sandstone', 'smooth_red_sandstone', 'red_sandstone'), ('brick', 'bricks', 'brick', 'brick'), ('mud', 'mud_bricks', 'mud_brick', 'mud_brick'),
                       ('end', 'end_stone_bricks', 'end_stone_brick', 'end_stone_brick'), ('green', 'dark_prismarine', 'dark_prismarine', 'prismarine'), ('prismarine', 'prismarine_bricks', 'prismarine_brick', 'prismarine'),
                       ('stone', 'stone_bricks', 'stone_brick', 'stone_brick'), ('andesite', 'polished_andesite', 'polished_andesite', 'andesite'), ('cobble', 'cobblestone', 'cobblestone', 'cobblestone'),
                       ('mossy', 'mossy_cobblestone', 'mossy_cobblestone', 'mossy_cobblestone'), ('diorite', 'polished_diorite', 'polished_diorite', 'diorite'), ('granite', 'polished_granite', 'polished_granite', 'granite'),
                       ('tuff', 'polished_tuff', 'polished_tuff', 'polished_tuff'), ('tuff_brick', 'tuff_bricks', 'tuff_brick', 'tuff_brick'), ('red_nether', 'red_nether_bricks', 'red_nether_brick', 'red_nether_brick'),
                       ('nether', 'nether_bricks', 'nether_brick', 'nether_brick'), ('resin', 'resin_bricks', 'resin_brick', 'resin_brick'), ('purpur', 'purpur_block', 'purpur', None), ('smooth_stone', 'smooth_stone', 'stone', 'andesite'),
                       ('deepslate', 'polished_deepslate', 'polished_deepslate', 'polished_deepslate'), ('blackstone', 'polished_blackstone', 'polished_blackstone', 'polished_blackstone')):
    FAM[_n] = Fam(_n, _b, _s + '_stairs', _s + '_slab', _w and _w + '_wall')
for _g in ('', 'exposed_', 'weathered_', 'oxidized_'):
    FAM[(_g or 'new_') + 'copper'] = Fam(_g + 'copper', f'waxed_{_g}cut_copper', f'waxed_{_g}cut_copper_stairs', f'waxed_{_g}cut_copper_slab', None, None, f'waxed_{_g}copper_trapdoor', f'waxed_{_g}copper_door')


# smooth painted dados with matching stairs and slabs
for _n, _b, _of in (('almagra', 'red_terracotta', 'mangrove'), ('anil', 'stripped_warped_hyphae', 'warped'), ('mangle', 'stripped_mangrove_wood', 'mangrove'), ('cedro', 'stripped_spruce_wood', 'spruce'),
                    ('lila', 'stripped_crimson_hyphae', 'crimson'), ('plomo', 'cyan_terracotta', 'andesite'), ('lodo', 'packed_mud', 'mud'), ('azul', 'light_blue_terracotta', 'warped'), ('anil_vivo', 'light_blue_concrete', 'prismarine'), ('teja', 'terracotta', 'granite')):
    FAM[_n] = Fam(_n, _b, FAM[_of].st, FAM[_of].sl, FAM[_of].w, FAM[_of].f, FAM[_of].td, FAM[_of].d)


def fam(x):
    """Material family by name (see FAM)."""
    return x if isinstance(x, Fam) else FAM[x]


class Scheme:
    """body: plaster from the ground up to the eaves (list of blocks), plinth / trim / wood: Fam names, door and shutter: door-bearing Fam,
    boards: planks for the timber version of the house (list, ground up), core: what shows where the plaster has fallen."""
    def upper(self, storey=2):
        """The same colours for a piece of wall that starts high up (1 upper storey, 2 gable): no dirt from the ground."""
        q = Scheme.__new__(Scheme); q.__dict__.update(self.__dict__); q.body = self.body[1:] if storey == 1 else [self.body[-1]] * 3 + [self.body[-2]]; q.boards = self.boards[-1:]; return q

    def __init__(self, body, plinth, trim, door, shutter, wood='spruce', boards=None, base=None, core=('packed_mud', 'mud_bricks'), cloth=('white', 'red'), under='white_terracotta'):
        self.body, self.plinth, self.trim, self.door, self.shutter, self.wood = body, fam(plinth), fam(trim), fam(door), fam(shutter), fam(wood)
        self.boards, self.base, self.core, self.cloth, self.under = boards or body, fam(base or plinth), core, cloth, under


SCHEMES = {
    # whitewash with a painted plinth
    'cal_verde': Scheme(['mushroom_stem', 'bone_block', 'stripped_pale_oak_wood', 'smooth_quartz'], 'green', 'quartz', 'weathered_copper', 'weathered_copper', boards=['pale_oak_planks'], cloth=('white', 'green')),
    'cal_azul': Scheme(['mushroom_stem', 'bone_block', 'stripped_pale_oak_wood', 'smooth_quartz'], 'anil', 'quartz', 'warped', 'warped', boards=['pale_oak_planks'], base='warped', cloth=('white', 'light_blue')),
    'cal_almagre': Scheme(['white_terracotta', 'mushroom_stem', 'bone_block', 'smooth_quartz'], 'almagra', 'quartz', 'mangrove', 'mangrove', boards=['pale_oak_planks'], base='mangrove', cloth=('white', 'red')),
    'cal_tierra': Scheme(['white_terracotta', 'mushroom_stem', 'bone_block', 'bone_block'], 'mud', 'sandstone', 'spruce', 'spruce', boards=['birch_planks'], cloth=('white', 'brown')),
    'cal_anil': Scheme(['mushroom_stem', 'smooth_quartz', 'smooth_quartz', 'smooth_quartz'], 'anil_vivo', 'quartz', 'pale_oak', 'warped', boards=['pale_oak_planks'], base='warped', cloth=('white', 'blue')),
    'vino': Scheme(['stripped_birch_wood', 'smooth_sandstone', 'smooth_sandstone', 'smooth_sandstone'], 'mangle', 'mangle', 'dark_oak', 'dark_oak', boards=['birch_planks'], base='mangrove', cloth=('white', 'red')),
    # coloured limewash
    'ocre': Scheme(['yellow_terracotta', 'yellow_terracotta', 'stripped_oak_wood', 'stripped_birch_wood'], 'mangle', 'sandstone', 'mangrove', 'mangrove', boards=['bamboo_planks', 'bamboo_planks', 'birch_planks'], base='warped', cloth=('yellow', 'red')),
    'crema': Scheme(['stripped_birch_wood', 'smooth_sandstone', 'smooth_sandstone', 'bone_block'], 'anil', 'quartz', 'warped', 'warped', boards=['birch_planks'], base='warped', cloth=('white', 'cyan')),
    'rosa': Scheme(['pink_terracotta', 'stripped_cherry_wood', 'stripped_cherry_wood', 'white_terracotta'], 'mangle', 'quartz', 'pale_oak', 'oxidized_copper', boards=['cherry_planks'], base='mangrove', cloth=('white', 'pink')),
    'coral': Scheme(['terracotta', 'terracotta', 'stripped_acacia_wood', 'stripped_acacia_wood'], 'brick', 'sandstone', 'oxidized_copper', 'oxidized_copper', boards=['acacia_planks'], cloth=('white', 'orange')),
    'almagre': Scheme(['red_terracotta', 'red_terracotta', 'terracotta', 'terracotta'], 'plomo', 'quartz', 'dark_oak', 'dark_oak', boards=['mangrove_planks'], base='dark_oak', cloth=('red', 'yellow')),
    'celeste': Scheme(['light_blue_terracotta', 'clay', 'clay', 'clay', 'clay', 'clay'], 'plomo', 'quartz', 'pale_oak', 'pale_oak', boards=['pale_oak_planks'], base='warped', cloth=('white', 'blue')),
    'turquesa': Scheme(['cyan_terracotta', 'stripped_warped_hyphae', 'stripped_warped_hyphae', 'stripped_warped_hyphae'], 'mangle', 'sandstone', 'mangrove', 'mangrove', boards=['warped_planks'], base='mangrove', cloth=('white', 'cyan')),
    'verdemar': Scheme(['waxed_weathered_copper', 'waxed_oxidized_copper', 'waxed_oxidized_copper', 'waxed_oxidized_copper'], 'green', 'quartz', 'dark_oak', 'pale_oak', boards=['waxed_oxidized_cut_copper'], cloth=('white', 'lime')),
    'malva': Scheme(['purple_terracotta', 'magenta_terracotta', 'magenta_terracotta', 'light_blue_terracotta'], 'lila', 'sandstone', 'crimson', 'pale_oak', boards=['crimson_planks'], base='crimson', cloth=('pink', 'purple')),
    'naranja': Scheme(['orange_terracotta', 'orange_terracotta', 'smooth_red_sandstone', 'stripped_acacia_wood'], 'anil', 'sandstone', 'warped', 'warped', boards=['acacia_planks'], base='warped', cloth=('orange', 'cyan')),
    'oliva': Scheme(['green_terracotta', 'lime_terracotta', 'lime_terracotta', 'stripped_birch_wood'], 'cedro', 'sandstone', 'spruce', 'spruce', boards=['oak_planks'], cloth=('white', 'green')),
    'gris': Scheme(['light_gray_terracotta', 'mushroom_stem', 'mushroom_stem', 'bone_block'], 'cobble', 'spruce', 'spruce', 'spruce', boards=['acacia_log', 'acacia_log', 'acacia_log', 'pale_oak_log'], base='spruce', cloth=('gray', 'white')),
    'barro': Scheme(['packed_mud', 'packed_mud', 'mud_bricks', 'packed_mud'], 'cobble', 'oak', 'spruce', 'spruce', boards=['spruce_planks', 'oak_planks'], cloth=('brown', 'white')),
}


def scheme(x):
    """Colour scheme by name (see SCHEMES)."""
    return x if isinstance(x, Scheme) else SCHEMES[x]


# ------------------------------------------------------------------ smooth noise, the same everywhere for a world position
def _h(a, b, d, seed):
    n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + d.astype(np.int64) * 2147483647 + seed * 144665) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.


def noise(x, y, z, scale=4., seed=0):
    """Smooth value noise 0..1 of coordinate arrays (blobs about `scale` blocks wide; scale may be a tuple per axis)."""
    sx, sy, sz = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    x, y, z = np.asarray(x, float) / sx, np.asarray(y, float) / sy, np.asarray(z, float) / sz
    x, y, z = np.broadcast_arrays(x, y, z)
    i, j, k = np.floor(x), np.floor(y), np.floor(z)
    u, v, w = (t * t * (3 - 2 * t) for t in (x - i, y - j, z - k))
    o = 0
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1):
                o = o + _h(i + a, j + b, k + d, seed) * (u if a else 1 - u) * (v if b else 1 - v) * (w if d else 1 - w)
    return o


def _wpts(c, x, y, z):
    """World coordinates of local arrays."""
    X = -x if c.mir else x; Z = z
    for _ in range(c.k): X, Z = -Z, X
    return X + c.ox, y + c.oy, Z + c.oz


def _pick(t, ramp):
    """State ids from a ramp of blocks by t in 0..1."""
    ids = np.array([S(r) for r in ramp])
    return ids[np.clip((np.asarray(t) * len(ids)).astype(int), 0, len(ids) - 1)]


def face(c, x, y, z, side):
    """Frame at (x, y, z) in which 'south' is the given side ('s', 'w', 'n', 'e'): for openings and things hung on walls.
    Along the wall +x then runs to the right as seen by somebody looking at the wall from outside."""
    return c.frame(x, y, z, 'swne'.index(side[0]))


def _run(c, x0, z0, x1, z1, y0, out):
    """Frame along a wall line: u = local x from 0 to n, outdoors is local +z."""
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    o = {'s': (x0, z0), 'w': (x0, z0), 'n': (x1, z0), 'e': (x0, z1)}[out]
    if out == 'w': o = (x0, z0)
    return c.frame(o[0], y0, o[1], 'swne'.index(out)), (x1 - x0) or (z1 - z0)


# ------------------------------------------------------------------ walls
def _plaster(f, n, h, s, wear, laths=False, body=None):
    """Plaster on the frame f (u 0..n, v 0..h-1): colour ramp from the ground up in wavy bands, rain streaks below the eaves,
    and where wear lets go, patches that show mud, adobe or cane."""
    U, V = np.meshgrid(np.arange(n + 1), np.arange(h)); Z = np.zeros_like(U)
    X, Y, W = _wpts(f, U, V, Z)
    t = (V + .5) / h
    t = t + (noise(X, Y, W, (4.2, 2.4, 4.2), 3) - .5) * .75 + (noise(X, Y, W, (1.2, 7, 1.2), 5) - .5) * .22
    ids = _pick(np.clip(t, 0, .999), body or s.body)
    p = noise(X, Y, W, (3.3, 2.6, 3.3), 11) * .8 + noise(X, Y, W, 1.4, 12) * .2 + .16 * (1 - (V + .5) / h) - .03
    th = 1.03 - wear * .62
    mud = p > th; deep = p > th + .075
    ids[p > th - .035] = S(s.under)
    ids[mud] = S(s.core[0])
    if laths:
        r = noise(X, Y, W, (2.5, .6, 2.5), 13)
        ids[deep] = np.where(r[deep] > .5, S('stripped_jungle_log[axis=x]'), np.where(r[deep] > .3, S('composter'), S('stripped_oak_log[axis=x]')))
    else: ids[deep] = S(s.core[-1])
    f.paint(U.ravel(), V.ravel(), Z.ravel(), lambda a, b, d: ids.ravel())


def _plinth(f, n, k, F, wear, y=0):
    """Flush painted dado, k blocks high, rubbed through to stone here and there near the ground."""
    f.fill(0, y, 0, n, y + k - 1, 0, F.b)


def _pilaster(f, u, h, s, plinth):
    """Projecting pilaster (one block in front of the wall) with base and capital."""
    f.fill(u, 0, 1, u, h - 1, 1, s.trim.b)
    f.fill(u, 0, 1, u, plinth - 1, 1, s.plinth.b)


def _cornice(f, a, b, y, F, z=1, cap=True):
    """Moulding along the top of a wall: upside-down stairs, with a slab above when cap."""
    f.fill(a, y, z, b, y, z, S(F.st, facing='north', half='top'))
    if cap: f.fill(a, y + 1, z, b, y + 1, z, S(F.sl))


def wall(c, x0, z0, x1, z1, y0, height, style='cal', sch='cal_verde', wear=.35, out='s', pilasters=(), cornice=False, plinth=1, posts=4, frieze=None):
    """One straight wall, one block thick, along x or z between two corners; y0 = lowest block, `height` blocks high.
    out: the side that looks outdoors ('s','n','e','w'); mouldings stick out one block on that side.
    style  'cal'        smooth plaster: painted dado (`plinth` blocks high) and colour that fades and streaks with height
           'adobe'      the same, thicker looking: river-stone footing, patches of bare adobe
           'bahareque'  timber posts every `posts` blocks, mud plaster, patches that show the cane laths, log plate on top; with a painted scheme (not 'barro') the lower
                        two thirds take the plinth colour and the upper band the body colour
           'clapboard'  painted boards with corner boards, base band in the scheme's `base` colour and a band of lattice under the eaves (frieze)
           'brick'      brick with a stone footing, soldier course and lighter mended areas
           'zinc'       upright sheets of zinc on a timber sill, each sheet with its own rust
    pilasters: positions along the wall (0 = left end seen from outside) that get a projecting pilaster.  cornice: add the moulding on top."""
    s = scheme(sch); f, n = _run(c, x0, z0, x1, z1, y0, out); h = height
    if style in ('cal', 'adobe'):
        _plaster(f, n, h, s, wear if style == 'cal' else min(1, wear + .2))
        if style == 'cal' and plinth: _plinth(f, n, plinth, s.plinth, wear)
        if style == 'adobe':
            U = np.arange(n + 1); X, Y, W = _wpts(f, U, 0, 0 * U); r = noise(X, Y, W, 1.3, 21)
            f.paint(U, 0 * U, 0 * U, lambda a, b, d: np.where(r > .62, S('mossy_cobblestone'), np.where(r > .4, S('cobblestone'), np.where(r > .3, S('andesite'), S('tuff')))))
    elif style == 'bahareque':
        _plaster(f, n, h, s, min(1, wear + (.3 if s.plinth.name in ('cobble', 'mud') else .1)), True)
        if s.plinth.name not in ('cobble', 'mud') and h > 2:
            U, V = np.meshgrid(np.arange(n + 1), np.arange(1, max(2, h * 2 // 3))); f.paint(U.ravel(), V.ravel(), 0 * U.ravel(), s.plinth.b, only=[q for q in s.body if '[' not in q] + [s.under])
        U = np.arange(n + 1); X, Y, W = _wpts(f, U, 0, 0 * U); r = noise(X, Y, W, 1.6, 23)
        f.paint(U, 0 * U, 0 * U, lambda a, b, d: np.where(r > .55, S('rooted_dirt'), np.where(r > .35, S('packed_mud'), S('cobblestone'))))
        for u in sorted({*range(0, n + 1, posts), n}): f.fill(u, 0, 0, u, h - 1, 0, S(FAM['spruce' if (u // posts) % 3 else 'dark_oak'].strip))
        f.fill(0, h - 1, 0, n, h - 1, 0, S('stripped_spruce_log', axis='x'))
    elif style == 'clapboard':
        U, V = np.meshgrid(np.arange(n + 1), np.arange(h)); Z = 0 * U; X, Y, W = _wpts(f, U, V, Z)
        t = (V + .5) / h + (noise(X, Y, W, (4, .9, 4), 31) - .5) * .8
        ids = _pick(np.clip(t, 0, .999), s.boards); worn = noise(X, Y, W, (3, .7, 3), 32) * .85 + .15 * (1 - V / h) > 1.02 - wear * .55
        ids[worn] = S('oak_planks'); f.paint(U.ravel(), V.ravel(), Z.ravel(), lambda a, b, d: ids.ravel())
        if plinth: f.fill(0, 0, 0, n, plinth - 1, 0, s.base.b)
        for u in (0, n): f.fill(u, 0, 0, u, h - 1, 0, s.trim.b)
        if frieze: f.fill(1, h - 2, 0, n - 1, h - 2, 0, S(fam(frieze).td, facing='south', half='bottom', open=True))
    elif style == 'brick':
        U, V = np.meshgrid(np.arange(n + 1), np.arange(h)); Z = 0 * U; X, Y, W = _wpts(f, U, V, Z)
        r = noise(X, Y, W, (3.4, 2, 3.4), 41) + (noise(X, Y, W, 1.1, 42) - .5) * .25 + .15 * (V / h - .5)
        ids = np.where(r > .93 - wear * .2, S('polished_granite'), np.where(r > .3, S('bricks'), np.where(r > .3 - wear * .25, S('granite'), S('mud_bricks'))))
        f.paint(U.ravel(), V.ravel(), Z.ravel(), lambda a, b, d: ids.ravel())
        if plinth: f.fill(0, 0, 0, n, plinth - 1, 0, 'stone_bricks'); f.replace(0, 0, 0, n, plinth - 1, 0, 'stone_bricks', {'cracked_stone_bricks': 1, 'tuff_bricks': 1}, .3 + wear * .3)
        for u in (0, n):
            for v in range(plinth, h): f.set(u, v, 0, 'smooth_sandstone' if (v - plinth) % 2 == 0 else 'bricks')
    elif style == 'zinc':
        U, V = np.meshgrid(np.arange(n + 1), np.arange(h)); Z = 0 * U; X, Y, W = _wpts(f, U, V, Z)
        q = _h(X + W, (V + (U % 2)) // 2, U * 0, 51) * .55 + noise(X, Y, W, (4, 2.5, 4), 52) * .45 + (.25 * (1 - V / h) - .1)
        ids = _pick(np.clip(q * (.55 + wear * .75), 0, .999), ZINC); f.paint(U.ravel(), V.ravel(), Z.ravel(), lambda a, b, d: ids.ravel())
        f.fill(0, 0, 0, n, 0, 0, S('stripped_spruce_log', axis='x'))
        for u in sorted({*range(0, n + 1, posts), n}): f.fill(u, 0, 0, u, h - 1, 0, S('stripped_spruce_log'))
    for u in pilasters: _pilaster(f, u, h, s, max(plinth, 1))
    if cornice: _cornice(f, 0, n, h - 1, s.trim)


ZINC = ['iron_block', 'light_gray_concrete', 'polished_andesite', 'polished_andesite', 'waxed_exposed_copper', 'waxed_exposed_cut_copper', 'polished_granite', 'granite']


def room(c, x0, z0, x1, z1, y0, height, style='cal', sch='cal_verde', wear=.35, floor=None, **k):
    """Four walls round x0..x1, z0..z1 (outside faces out).  floor: block or mix laid at y0-1 between the walls.  Other arguments as in wall()."""
    if floor: (c.mix if isinstance(floor, dict) else c.fill)(x0, y0 - 1, z0, x1, y0 - 1, z1, floor)
    c.clear(x0 + 1, y0, z0 + 1, x1 - 1, y0 + height - 1, z1 - 1)
    for a in ((x0, z0, x1, z0, 'n'), (x0, z1, x1, z1, 's'), (x0, z0, x0, z1, 'w'), (x1, z0, x1, z1, 'e')):
        wall(c, *a[:4], y0, height, style, sch, wear, a[4], **k)


# ------------------------------------------------------------------ openings (frame: z=0 wall, +z outdoors, x=0 y=0 lower left block of the hole)
_PIERCED = {'spruce': 'oak_trapdoor', 'dark_oak': 'jungle_trapdoor', 'mangrove': 'acacia_trapdoor', 'crimson': 'acacia_trapdoor', 'pale_oak': 'iron_trapdoor', 'cherry': 'iron_trapdoor'}


def lattice(F):
    """Pierced trapdoor that goes with a wood (many trapdoors are closed boards)."""
    F = fam(F); return _PIERCED.get(F.name, F.td)


def _surround(c, w, h, T, lintel=True, jambs=True):
    """Flush frame of trim blocks round a hole."""
    if jambs: c.fill(-1, 0, 0, -1, h - 1, 0, T.b); c.fill(w, 0, 0, w, h - 1, 0, T.b)
    if lintel: c.fill(-1, h, 0, w, h, 0, T.b)


def _hood(c, w, y, T, kind='stairs'):
    """Small moulded roof over an opening."""
    if kind == 'stairs': c.fill(-1, y, 1, w, y, 1, S(T.st, facing='north', half='top'))
    else: c.fill(-1, y, 1, w, y, 1, S(T.sl))


def _arch_top(c, w, y, T, z=0):
    """Round the upper corners of a hole at height y with upside-down stairs."""
    c.set(0, y, z, S(T.st, facing='west', half='top')); c.set(w - 1, y, z, S(T.st, facing='east', half='top'))


def door(c, w=2, h=3, sch='cal_verde', top='arch', hood='slab', step=True, open=False, wood=None, glass='white_stained_glass_pane', frame=True):
    """Tall street door, w 1 or 2 leaves, hole h high (3 or 4; the leaves are 2 high, the rest is fanlight).
    top: 'arch' rounded fanlight, 'glass' coloured panes (`glass` names them), 'lattice' wooden lattice, 'flat' blind panel.  hood: 'slab' (thin), 'stairs' (heavy moulding) or None.
    step: stone step in front at y=-1, z=1.  Origin lower left block of the hole; needs one block of wall on each side and above."""
    s = scheme(sch); T = s.trim; D = fam(wood) if wood else s.door
    c.clear(0, 0, 0, w - 1, h - 1, 0)
    if frame: _surround(c, w, h, T, lintel=hood != 'slab')
    for x in range(w): c.door(x, 0, 0, 'north', D.d, hinge='left' if x == 0 else 'right', open=open)
    for y in range(2, h):
        for x in range(w):
            if top == 'arch' and y == h - 1 and w > 1: continue
            if top in ('arch', 'glass'): c.set(x, y, 0, glass)
            elif top == 'lattice': c.set(x, y, 0, S(fam('birch' if T.name == 'sandstone' else 'pale_oak').td, facing='south', open=True))
            else: c.set(x, y, 0, S(D.td, facing='south', open=True))
    if top == 'arch' and w > 1: _arch_top(c, w, h - 1, T)
    if hood: _hood(c, w, h, T, hood)
    if step: c.fill(0, -1, 1, w - 1, -1, 1, S('stone_brick_stairs' if s.plinth.name != 'mud' else 'mud_brick_stairs', facing='north'))


def zaguan(c, w=3, h=4, sch='cal_verde', open=True, depth=2, step=False):
    """Carriage gate w x h (w 3 or 4) with a rounded head, stone guard posts and studded leaves: folded back along the passage (open)
    or shut with a small door in the right leaf.  Uses `depth` blocks behind the wall for the open leaves.  Origin lower left block of the hole."""
    s = scheme(sch); T = s.trim; D = s.door
    c.clear(0, 0, 0, w - 1, h - 1, 0); _surround(c, w, h, T); _arch_top(c, w, h - 1, T)
    c.fill(-1, 0, 1, -1, 0, 1, S(FAM['stone'].w)); c.fill(w, 0, 1, w, 0, 1, S(FAM['stone'].w))
    c.set((w - 1) // 2, h, 1, S(T.st, facing='north', half='top'))
    if w % 2 == 0: c.set(w // 2, h, 1, S(T.st, facing='north', half='top'))
    if open:
        for z in range(-depth, 0):
            for y in range(h - 1): c.set(0, y, z, S(D.td, facing='east', open=True)); c.set(w - 1, y, z, S(D.td, facing='west', open=True))
    else:
        for x in range(w):
            for y in range(h - 1): c.set(x, y, 0, S(D.td, facing='north', open=True))
        c.door(w - 1, 0, 0, 'north', D.d, hinge='right')


def window_reja(c, w=2, h=3, sch='cal_verde', kind='wood', roof=True, shutters=True, pots=False, frame=False, base='corbel'):
    """The Colombian street window: a tall hole behind a projecting cage of turned bars that stands on a corbelled plinth and has its own small roof.
    kind 'wood' (fence spindles in the scheme's wood), 'lattice' (close wooden grid) or 'iron' (bars).  Sticks out one block at z=1 from y=-1 to y=h.
    base: 'corbel' (moulded foot) or 'block' (solid foot standing on the ground, for windows that start at floor level).  shutters: leaves folded back indoors.  pots: flower pots inside the cage.  Origin lower left block of the hole."""
    s = scheme(sch); T = s.trim; W = s.shutter if s.shutter.f else s.wood
    c.clear(0, 0, 0, w - 1, h - 1, 0)
    if frame: _surround(c, w, h, T)
    c.fill(0, -1, 1, w - 1, -1, 1, S(T.st, facing='north', half='top') if base == 'corbel' else s.plinth.b)
    b = {'wood': W.f, 'iron': 'iron_bars', 'lattice': S(lattice(W), facing='north', open=True)}[kind]
    c.fill(0, 0, 1, w - 1, h - 1, 1, b)
    if roof: c.fill(0, h, 1, w - 1, h, 1, S(T.sl))
    if shutters:
        for y in range(h): c.set(0, y, 0, S(W.td, facing='east', open=True)); w > 1 and c.set(w - 1, y, 0, S(W.td, facing='west', open=True))
    if pots and kind != 'wood':
        for x in range(w): c.pot(x, 0, 1, 'poppy')


def window_shutters(c, w=1, h=2, sch='cal_verde', open=True, sill='stairs', pane=None, hood=True, flowers=None):
    """Window with louvred leaves folded back on the wall (open), half shut ('half') or shut (False).  pane: glass pane block or None for an open hole.
    flowers: plant name for pots on the sill.  Uses x=-1 and x=w at z=1 for the leaves, y=-1 for the sill, y=h for the hood.  Origin lower left block of the hole."""
    s = scheme(sch); T = s.trim; W = s.shutter
    c.clear(0, 0, 0, w - 1, h - 1, 0)
    if pane: c.fill(0, 0, 0, w - 1, h - 1, 0, pane)
    for y in range(h):
        if open: c.set(-1, y, 1, S(W.td, facing='south', open=True))
        if open is True: c.set(w, y, 1, S(W.td, facing='south', open=True))
        if not open:
            for x in range(w): c.set(x, y, 0, S(W.td, facing='north', open=True))
        elif open == 'half': c.set(w - 1, y, 0, S(W.td, facing='north', open=True))
    if sill == 'stairs': c.fill(0, -1, 1, w - 1, -1, 1, S(T.st, facing='north', half='top'))
    elif sill: c.fill(0, -1, 1, w - 1, -1, 1, S(T.sl, type='top'))
    if hood: c.fill(-1, h, 1, w, h, 1, S(T.sl))
    if flowers and sill:
        for x in range(w): c.pot(x, 0, 1, flowers)


def window_screen(c, w=2, h=2, sch='cal_verde', mesh='waxed_oxidized_copper_grate', sill=True):
    """Company window: green wire gauze in a white timber frame; sill: flat projecting sill and drip board (leave out on narrow verandahs).  Origin lower left block of the hole."""
    T = fam('pale_oak')
    c.fill(0, 0, 0, w - 1, h - 1, 0, mesh)
    c.fill(-1, 0, 0, -1, h - 1, 0, T.strip); c.fill(w, 0, 0, w, h - 1, 0, T.strip); c.fill(-1, h, 0, w, h, 0, S(T.strip, axis='x'))
    if sill: c.fill(-1, -1, 1, w, -1, 1, S(T.sl, type='top')); c.fill(-1, h, 1, w, h, 1, S(T.td, facing='south', half='bottom'))


def window_round(c, sch='cal_verde', pane='white_stained_glass_pane'):
    """Round window 3 x 3 with rounded corners and a moulded ring.  Origin lower left block of the 3 x 3 square."""
    T = scheme(sch).trim
    c.fill(0, 0, 0, 2, 2, 0, pane)
    for y, half in ((0, 'bottom'), (2, 'top')): c.set(0, y, 0, S(T.st, facing='west', half=half)); c.set(2, y, 0, S(T.st, facing='east', half=half))
    c.fill(-1, 1, 0, -1, 1, 0, T.b); c.fill(3, 1, 0, 3, 1, 0, T.b); c.fill(1, -1, 0, 1, -1, 0, T.b); c.fill(1, 3, 0, 1, 3, 0, T.b)
    c.fill(0, -1, 1, 2, -1, 1, S(T.st, facing='north', half='top')); c.fill(0, 3, 1, 2, 3, 1, S(T.sl))


def window_arch(c, w=2, h=4, sch='cal_verde', kind='round', pane='light_gray_stained_glass_pane', grille=False, frame=False):
    """Arched window: kind 'round' (w 2..4) or 'gothic' (w 1: lancet under a small pointed hood, as on the church; w 3: pointed head).  Moulded sill, optional flush frame and iron grille.
    Origin lower left block of the hole."""
    T = scheme(sch).trim
    if frame: _surround(c, w, h, T)
    c.fill(0, 0, 0, w - 1, h - 1, 0, 'iron_bars' if grille else pane)
    if kind == 'round': _arch_top(c, w, h - 1, T)
    elif w == 1: c.set(-1, h, 1, S(T.st, facing='east')); c.set(1, h, 1, S(T.st, facing='west')); c.set(0, h, 1, T.b); c.set(0, h + 1, 1, S(T.sl))
    else:
        _arch_top(c, w, h - 2, T); c.fill(0, h - 1, 0, 0, h - 1, 0, T.b); c.fill(w - 1, h - 1, 0, w - 1, h - 1, 0, T.b); c.set(1, h - 1, 0, S(T.sl, type='top'))
    c.fill(0, -1, 1, w - 1, -1, 1, S(T.st, facing='north', half='top'))
    if w > 1: c.set(w // 2, h, 1, S(T.st, facing='north', half='top')); w % 2 == 0 and c.set(w // 2 - 1, h, 1, S(T.st, facing='north', half='top'))


def shopfront(c, w=7, h=3, sch='ocre', lines=None, counter=True, posts=None):
    """Open shop front w wide: carved posts every 2-3 blocks, a counter of planks with goods shelves under it, folding leaves at both ends, one way in on the right,
    and a painted fascia board above (y=h) with an optional sign `lines`.  Counter stands at z=0, fascia at y=h.  Origin lower left block of the hole."""
    s = scheme(sch); T = s.wood; D = s.door if s.door.f else s.wood
    c.clear(0, 0, 0, w - 1, h - 1, 0); _surround(c, w, h, s.trim, False)
    c.fill(-1, h, 0, w, h, 0, D.b); c.fill(-1, h, 1, w, h, 1, S(D.td, facing='south', open=True))
    way = w - 2 if w > 4 else w
    for x in posts or [p for p in range(way, 1, -3)]: c.fill(x, 0, 0, x, h - 1, 0, T.f)
    if counter:
        for x in range(0, way):
            if c.is_air(x, 0, 0): c.set(x, 0, 0, S(T.st, facing='north', half='top') if x % 2 else S('barrel', facing='south'))
    for y in range(h): c.set(-1, y, 1, S(D.td, facing='south', open=True)); c.set(w, y, 1, S(D.td, facing='south', open=True))
    if lines: c.sign(w // 2, h, 1, lines, facing='south', wood='dark_oak', color='yellow')


def arcade(c, n=4, bay=2, h=4, sch='cal_verde', round=True, column='pillar', keystone=True):
    """Row of n arches of clear width `bay` (2 or 3) on columns at x = 0, bay+1, ... ; total length n*(bay+1)+1, height h under the crown, wall above up to y=h.
    column 'pillar' (round shaft with base and capital), 'square' (plastered) or 'wood' (post with brackets).  Origin: foot of the left column, wall plane z=0."""
    s = scheme(sch); T = s.trim; L = n * (bay + 1)
    if column == 'wood':
        W = s.wood; c.fill(0, h, 0, L, h, 0, S(W.strip, axis='x'))
        for x in range(0, L + 1, bay + 1):
            c.set(x, 0, 0, FAM['stone'].b); c.fill(x, 1, 0, x, h - 1, 0, W.strip)
            for d, f in ((1, 'west'), (-1, 'east')):
                if 0 <= x + d <= L: c.set(x + d, h - 1, 0, S(W.st, facing=f, half='top'))
        return
    c.fill(0, h, 0, L, h, 0, T.b)
    for x in range(0, L + 1, bay + 1):
        c.fill(x, 0, 0, x, h - 1, 0, 'quartz_pillar' if column == 'pillar' and T.name == 'quartz' else (T.w if column == 'pillar' and T.w else T.b))
        c.set(x, 0, 0, s.plinth.b); c.set(x, h - 1, 0, T.b)
        if x < L and round:
            c.set(x + 1, h - 1, 0, S(T.st, facing='west', half='top')); c.set(x + bay, h - 1, 0, S(T.st, facing='east', half='top'))
            if keystone: c.fill(x + 1 + (bay - 1) // 2, h, 1, x + 1 + bay // 2, h, 1, S(T.st, facing='north', half='top'))


def dovecote(c, rows=(3, 4, 3), sch='cal_verde'):
    """Pigeon holes in a wall: rows of small round-headed holes with perches, set like a honeycomb.  Size (2*max(rows)-1) x 2*len(rows).
    Origin: lower left corner of that rectangle, wall plane z=0."""
    s = scheme(sch); m = 2 * max(rows) - 1
    for r, k in enumerate(rows):
        o = (m - (2 * k - 1)) // 2; y = 2 * r + 1
        for i in range(k):
            x = o + 2 * i; c.set(x, y, 0, S(s.trim.st, facing='north', half='top')); c.set(x, y - 1, 0, s.trim.b); c.set(x, y - 1, 1, S(s.wood.td, facing='south', half='top'))


def portal_church(c, w=3, h=5, sch='cal_almagre', open=True):
    """Church doorway: arched hole w (3 or 5) x h between paired half columns on pedestals, entablature, broken pediment with a niche and a cross.
    x from -3 to w+2, y up to h+10 with the cross, sticks out one block (z=1); the niche at (w//2, h+3, 0) is 2 high for a saint; steps are left to the builder.  Origin lower left block of the hole."""
    s = scheme(sch); T = s.trim; P = s.plinth; D = s.door
    c.clear(0, 0, 0, w - 1, h - 1, 0); c.fill(-3, 0, 0, -1, h + 1, 0, T.b); c.fill(w, 0, 0, w + 2, h + 1, 0, T.b); c.fill(-1, h, 0, w, h + 1, 0, T.b)
    _arch_top(c, w, h - 1, P)
    if w > 3: c.set(1, h - 1, 0, S(P.sl, type='top')); c.set(w - 2, h - 1, 0, S(P.sl, type='top'))
    for x in (-1, w): c.fill(x, 0, 0, x, h - 1, 0, P.b)
    c.fill(0, h, 0, w - 1, h, 0, P.b); c.set(w // 2, h, 1, S(P.st, facing='north', half='top'))
    for x in (-3, -1, w, w + 2):
        c.set(x, 0, 1, T.b); c.set(x, 1, 1, S(P.st, facing='north')); c.fill(x, 1, 1, x, h - 1, 1, 'quartz_pillar' if T.name == 'quartz' else T.b); c.set(x, 1, 1, T.b); c.set(x, 0, 1, P.b)
        c.set(x, h, 1, S(T.st, facing='north', half='top'))
    c.fill(-3, h + 1, 1, w + 2, h + 1, 1, S(P.st, facing='north', half='top')); m = w // 2; c.fill(-3, h + 2, 0, w + 2, h + 4, 0, T.b)
    for i in range(3):                                      # broken pediment
        c.set(-3 + i, h + 2 + i, 1, S(P.st, facing='east')); c.set(w + 2 - i, h + 2 + i, 1, S(P.st, facing='west'))
        if i < 2: c.fill(-2 + i, h + 2 + i, 1, -1, h + 2 + i, 1, T.b); c.fill(w, h + 2 + i, 1, w + 1 - i, h + 2 + i, 1, T.b)
    c.fill(m - 1, h + 2, 1, m + 1, h + 5, 1, T.b); c.fill(m - 1, h + 5, 0, m + 1, h + 6, 0, T.b)      # niche between two short pilasters
    c.fill(m, h + 3, 0, m, h + 4, 1, AIR); c.fill(m, h + 3, -1, m, h + 4, -1, P.b); c.set(m, h + 5, 1, S(T.st, facing='north', half='top')); c.set(m, h + 2, 1, S(T.sl, type='top'))
    c.fill(m - 1, h + 6, 1, m + 1, h + 6, 1, S(P.st, facing='north', half='top')); c.set(m - 1, h + 7, 1, S(T.st, facing='east')); c.set(m + 1, h + 7, 1, S(T.st, facing='west')); c.set(m, h + 7, 1, T.b); cross(c.frame(m, h + 7, 1), 'iron', 3)
    if open:
        for y in range(h - 1):
            for z in (-1, -2)[:max(1, w // 2)]: c.set(0, y, z, S(D.td, facing='east', open=True)); c.set(w - 1, y, z, S(D.td, facing='west', open=True))
    else:
        for x in range(w):
            for y in range(h - 1): c.set(x, y, 0, S(D.td, facing='north', open=True))
        c.door(m, 0, 0, 'north', D.d)


# ------------------------------------------------------------------ roofs
# ramps of Fam names, dark and weathered to light; picked by streaks that run down the slope
ROOFS = {
    'teja': ['mud', 'granite', 'brick', 'polished_granite_', 'brick', 'granite', 'new_copper', 'brick'],
    'teja_vieja': ['tuff_', 'mud', 'mud', 'granite', 'mud', 'polished_granite_', 'granite', 'exposed_copper'],
    'zinc': ['andesite', 'andesite_', 'andesite', 'smooth_stone', 'andesite', 'exposed_copper', 'exposed_copper', 'granite'],
    'zinc_rojo': ['exposed_copper', 'exposed_copper', 'granite', 'new_copper', 'exposed_copper', 'new_copper', 'polished_granite_', 'granite'],
    'zinc_pintado': ['mangrove', 'mangrove', 'mangrove', 'mangrove', 'mangrove', 'mangrove', 'mangrove', 'granite'],
    'zinc_amarillo': ['bamboo_mosaic', 'bamboo_mosaic', 'bamboo_mosaic', 'bamboo_mosaic', 'bamboo', 'bamboo_mosaic', 'birch', 'exposed_copper'],
    'palma': ['spruce', 'oak', 'oak', 'oak', 'oak', 'oak', 'mud', 'oak'],
    'palma_gris': ['spruce', 'spruce', 'mud', 'mud', 'mud', 'mud', 'oak', 'mud'],
    'tabla': ['dark_oak', 'spruce', 'spruce', 'spruce', 'spruce', 'spruce', 'mud', 'spruce'],
}
FAM['polished_granite_'] = Fam('polished_granite_', 'polished_granite', 'polished_granite_stairs', 'polished_granite_slab')
FAM['tuff_'] = Fam('tuff_', 'tuff', 'tuff_stairs', 'tuff_slab', 'tuff_wall')
FAM['granite'] = Fam('granite', 'granite', 'granite_stairs', 'granite_slab', 'granite_wall')
FAM['andesite_'] = Fam('andesite_', 'andesite', 'andesite_stairs', 'andesite_slab', 'andesite_wall')
FAM['bamboo_mosaic'] = Fam('bamboo_mosaic', 'bamboo_mosaic', 'bamboo_mosaic_stairs', 'bamboo_mosaic_slab')
FAM['smooth_stone'] = Fam('smooth_stone', 'smooth_stone', 'stone_stairs', 'smooth_stone_slab', 'andesite_wall')
_DIRS = (('north', 0, -1), ('south', 0, 1), ('west', -1, 0), ('east', 1, 0))


class Roof:
    """What roof() built.  .at(x, z) = local y of the roof block over a column (None outside), .y = eaves, .top = highest block."""
    def __init__(self, x0, z0, h, mask, y): self.x0, self.z0, self.h, self.mask, self.y, self.top = x0, z0, h, mask, y, int(h[mask].max())
    def at(self, x, z):
        i, j = z - self.z0, x - self.x0
        return int(self.h[i, j]) if 0 <= i < self.h.shape[0] and 0 <= j < self.h.shape[1] and self.mask[i, j] else None


def roof(c, rects, y, kind='teja', pitch=.5, gables='', holes=(), ridge='mud', wear=.4, eave=None, fringe=None, base=0, lean=None, thick=False, skirt=0):
    """Roof over any union of rectangles [(x0, z0, x1, z1), ...] (give the overhang yourself), eaves at height y.  All slopes have the same pitch, so hips,
    ridges and the valleys where wings meet come out by themselves; `holes` are rectangles cut out (a patio) and get eaves too.
    kind    'teja' clay tiles, 'teja_vieja' old lichen-grey tiles, 'zinc' grey sheets, 'zinc_rojo' rusty red sheets, 'zinc_pintado' painted red, 'zinc_amarillo' painted yellow, 'palma' palm thatch, 'palma_gris' old thatch, 'tabla' boards,
            or your own list of 8 Fam names
    pitch   .25 = nearly flat (porches, zinc)   .5 = low (slabs, 1:2)   1 = 45 degrees (stairs)   2 = steep (thatch huts, block + stairs)
    gables  sides ('n', 's', 'e', 'w' in one string) that end in a gable wall instead of a hip
    lean    'n' | 's' | 'e' | 'w': single slope rising towards that side (porch and lean-to roofs)
    ridge   Fam of the ridge and hip tiles (None = same as the roof)
    fringe  ragged ends hanging under the eaves: default on for thatch
    skirt   the outer `skirt` blocks are laid nearly flat (1:4): the steep roof that breaks over a porch
    thick   second layer under the slope (nicer from inside for thatch; default on for thatch)
    Returns a Roof (see class).  Use roof_gables() to close gable ends."""
    x0, z0, x1, z1 = min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects)
    m = np.zeros((z1 - z0 + 1, x1 - x0 + 1), bool)
    for a, b, d, e in rects: m[b - z0:e - z0 + 1, a - x0:d - x0 + 1] = True
    for a, b, d, e in holes: m[b - z0:e - z0 + 1, a - x0:d - x0 + 1] = False
    P = max(m.shape) + 2
    big = np.pad(m, P)
    if lean:
        k = {'n': lambda i, j: z1 - z0 - i, 's': lambda i, j: i, 'w': lambda i, j: x1 - x0 - j, 'e': lambda i, j: j}[lean]
        lev = np.fromfunction(k, m.shape).astype(int)
    else:
        if 'n' in gables: big[:P] = big[P]
        if 's' in gables: big[-P:] = big[-P - 1]
        if 'w' in gables: big[:, :P] = big[:, P:P + 1]
        if 'e' in gables: big[:, -P:] = big[:, -P - 1:-P]
        lev = ndimage.distance_transform_cdt(big, 'chessboard')[P:-P, P:-P] - 1
    L = np.pad(np.where(m, lev, -1), 1, constant_values=-1)
    if gables:                                      # beyond a gable the slope goes on
        if 'n' in gables: L[0, 1:-1] = L[1, 1:-1]
        if 's' in gables: L[-1, 1:-1] = L[-2, 1:-1]
        if 'w' in gables: L[1:-1, 0] = L[1:-1, 1]
        if 'e' in gables: L[1:-1, -1] = L[1:-1, -2]
    zz, xx = np.nonzero(m); l = lev[zz, xx]; pz, px = zz + 1, xx + 1
    N = {d: L[pz + dz, px + dx] for d, dx, dz in _DIRS}
    # uphill direction of every cell
    up = np.full(len(l), '', object); flat = np.zeros(len(l), bool)
    ns = np.maximum(N['north'], N['south']); ew = np.maximum(N['west'], N['east'])
    for d, dx, dz in _DIRS:
        o = N[OPP[d]]
        up[(up == '') & (N[d] > l) & ((o < l) | (o == l))] = d
    for d, dx, dz in _DIRS: up[(up == '') & (N[d] > l)] = d
    for d, dx, dz in _DIRS: up[(up == '') & (N[d] == l) & (N[OPP[d]] < l)] = d
    flat = up == ''
    high = np.maximum(ns, ew) > l
    flat |= ~high & (((N['north'] < l) & (N['south'] < l)) | ((N['west'] < l) & (N['east'] < l)))      # one block wide ridge
    if lean: up[:] = {'n': 'north', 's': 'south', 'w': 'west', 'e': 'east'}[lean]; flat[:] = False
    diag = np.zeros(len(l), bool)                 # hips and valleys: two directions fall / rise at once
    if not lean:
        fall = [N[d] < l for d, _, _ in _DIRS]; diag = (fall[0] | fall[1]) & (fall[2] | fall[3]) & (l > 0)
    X, Y, W = _wpts(c, xx + x0, np.full(len(l), y), zz + z0)
    alongx = np.isin(up, ('west', 'east'))        # slope runs along x: streaks stretch along x
    wx = np.isin(alongx, True) ^ bool(c.k % 2)
    u, v = np.where(wx, W, X), np.where(wx, X, W)
    fams = [fam(f) for f in (ROOFS[kind] if isinstance(kind, str) else kind)]
    name = kind if isinstance(kind, str) else ''
    if name.startswith('zinc'):
        q = _h(u, (l + (u % 2) * 2) // 4, u * 0, 61) * .5 + noise(X, 0 * X, W, 6, 62) * .4 + (l % 4 == 0) * .12 + _h(u, v, u * 0, 63) * .1
        q = q * (.55 + wear)
    else:
        q = noise(u, 0 * u, v, (1.05, 1, 3.6), 64) * .62 + noise(X, 0 * X, W, 6, 65) * .33 + _h(u, v, u * 0, 66) * .14
        q = (q - .54) * 1.55 + .5
        q = q - .16 * (l == 0) - .10 * diag * (not name.startswith('palma'))
    pick = np.clip((q * len(fams)).astype(int), 0, len(fams) - 1)
    R = fam(ridge) if ridge and not name.startswith(('palma', 'tabla')) else None
    thatch = name.startswith('palma')
    if fringe is None: fringe = thatch
    H = np.zeros(m.shape, int)
    xs, zs = xx + x0, zz + z0
    ridged = (flat | diag | (np.isin(up, ('',)))) if R else np.zeros(len(l), bool)
    if R and not lean: ridged |= (l == lev[m].max())
    ids = []
    for i in range(len(l)):
        F = R if ridged[i] else fams[pick[i]]; lv = int(l[i])
        if lv < skirt: q_ = lv // 2 + base; yy = y + q_ // 2; s = S(F.sl, type='bottom' if q_ % 2 == 0 else 'top')
        elif pitch < 1: q_ = (lv if pitch == .5 else lv // 2) - (skirt - (skirt - 1) // 2 - 1) + base; yy = y + q_ // 2; s = S(F.sl, type='bottom' if q_ % 2 == 0 else 'top')
        elif pitch == 1: yy = y + lv - skirt + ((skirt - 1) // 2 + 1 + base) // 2; s = S(F.sl) if flat[i] else S(F.st, facing=up[i])
        else:
            yy = y + 2 * lv + 1; c.set(int(xs[i]), yy - 1, int(zs[i]), F.b); s = S(F.sl) if flat[i] else S(F.st, facing=up[i])
        H[zz[i], xx[i]] = yy; ids.append((int(xs[i]), yy, int(zs[i]), s))
    for a in ids: c.set(*a)
    if thatch or thick:
        for i, (a, yy, b, s) in enumerate(ids):
            if l[i] > skirt and pitch == 1: c.set(a, yy - 1, b, fams[pick[i]].b if l[i] % 2 else S('hay_block', axis='y'))
    if fringe:
        r = noise(X, 0 * X, W, 1.2, 67)
        for i, (a, yy, b, s) in enumerate(ids):
            if l[i] == 0 and not (pitch < 1 and base % 2):
                bot = yy - 1 if pitch != 2 or skirt else yy - 2
                if c.is_air(a, bot, b) and r[i] > .42: c.set(a, bot, b, 'hanging_roots' if r[i] > .55 else 'pale_hanging_moss[tip=true]')
    ro = Roof(x0, z0, H, m, y)
    if eave: _eaves(c, ro, eave)
    return ro


def _eaves(c, ro, kind):
    """Rafter ends or a moulding under the overhanging edge.  kind: a wood Fam name (rafter ends every other block) or 'cornice:<Fam>'."""
    corn = kind.startswith('cornice:'); F = fam(kind.split(':')[-1]); m = np.pad(ro.mask, 1); y = ro.y - 1
    for i, j in zip(*np.nonzero(ro.mask)):
        if ro.h[i, j] != ro.y: continue
        out = [d for d, dx, dz in _DIRS if not m[i + 1 + dz, j + 1 + dx]]
        if len(out) != 1: continue
        x, z = j + ro.x0, i + ro.z0; d = OPP[out[0]]; dx, dz = VEC[d]
        if not c.is_air(x, y, z) or c.is_air(x + dx, y, z + dz): continue
        if corn or (x if dx == 0 else z) % 2 == 0: c.set(x, y, z, S(F.st, facing=d, half='top'))


def roof_gables(c, ro, side, line, a, b, y, paint):
    """Close a gable end under a Roof: side 's' | 'n' | 'e' | 'w', line = z (or x) of the end wall, a..b its extent, y = first row above the wall.
    paint: block, or a function(c, x0, z0, x1, z1, y0, height) such as `lambda c, *r: wall(c, *r, 'cal', 'rosa')` that paints a full rectangle which is then trimmed."""
    if callable(paint):
        keep = {}
        for t in range(a, b + 1):
            x, z = (t, line) if side in 'ns' else (line, t); r = ro.at(x, z)
            for yy in range(r, ro.top + 1): keep[(x, yy, z)] = c.get(x, yy, z)
        paint(c, *((a, line, b, line) if side in 'ns' else (line, a, line, b)), y, ro.top - y + 1)
        inv = bl.ROT[(4 if c.mir else 0) + (c.k if c.mir else (4 - c.k) % 4)]
        for (x, yy, z), s in keep.items(): c.set(x, yy, z, int(inv[s]))
    else:
        for t in range(a, b + 1):
            x, z = (t, line) if side in 'ns' else (line, t); r = ro.at(x, z)
            if r - 1 >= y: c.fill(x, y, z, x, r - 1, z, paint)


# ------------------------------------------------------------------ free slats, ropes, cloth (block displays)
_OUT = '{brightness:{sky:15,block:0},view_range:%s}'


def slat(c, p, q, state, width=1., thick=.06, view=1.6, light=None):
    """Thin straight piece of a block from point p to point q (block display, any slope): plank, rope, cloth strip.  width is level across, thick is across the slope.
    Positions are free coordinates (block centre = +.5).  light: 0-15 fixed block light, default daylight."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]; hz = math.hypot(dx, dz); n = math.hypot(hz, dy)
    yaw = math.degrees(math.atan2(-dx, dz)) if hz > 1e-6 else 0
    ex = _OUT % view if light is None else '{brightness:{sky:15,block:%d},view_range:%s}' % (light, view)
    c.block_display(*p, state, (width, thick, n), yaw=yaw, pitch=-math.degrees(math.atan2(dy, hz)), shift=(-.5, -.5, 0), extra=ex)


def rope(c, p, q, sag=0., state='brown_terracotta', thick=.05, n=None, view=1.6):
    """Rope, cable or wire hanging from p to q with its lowest point `sag` blocks below the straight line."""
    L = math.dist(p, q); n = n or (max(3, min(9, round(L / 2.2))) if sag else 1)
    P = [tuple(a + (b - a) * i / n - (4 * sag * (i / n) * (1 - i / n) if k == 1 else 0) for k, (a, b) in enumerate(zip(p, q))) for i in range(n + 1)]
    for a, b in zip(P, P[1:]): slat(c, a, b, state, thick, thick, view)


def cloth(c, p, q, width, colours, sag=.3, n=3, thick=.05, stripe=1.):
    """Sagging cloth stretched from the level edge centred on p to the level edge centred on q, in stripes of `colours` (block names) `stripe` wide running from p to q."""
    dx, dz = q[0] - p[0], q[2] - p[2]; h = math.hypot(dx, dz); ax, az = -dz / h, dx / h       # across
    k = max(1, round(width / stripe)); sw = width / k
    for i in range(k):
        o = (i + .5) * sw - width / 2
        P = [(p[0] + dx * t + ax * o, p[1] + (q[1] - p[1]) * t - 4 * sag * t * (1 - t), p[2] + dz * t + az * o) for t in np.linspace(0, 1, n + 1)]
        for a, b in zip(P, P[1:]): slat(c, a, b, colours[i % len(colours)], sw, thick)


def pennants(c, p, q, colours=('red_wool', 'yellow_wool', 'light_blue_wool', 'white_wool'), sag=.6, step=.9):
    """String of little flags between two points."""
    rope(c, p, q, sag, 'white_wool', .03)
    n = max(2, round(math.dist(p, q) / step)); yaw = math.degrees(math.atan2(-(q[0] - p[0]), q[2] - p[2]))
    for i in range(n):
        t = (i + .5) / n; x, y, z = (a + (b - a) * t for a, b in zip(p, q)); y -= 4 * sag * t * (1 - t)
        c.block_display(x, y - .36, z, colours[i % len(colours)], (.03, .36, .34), yaw=yaw, extra=_OUT % 1)


def awning(c, w, depth=2, sch='ocre', y=3, drop=.9, colours=None, posts=True, valance=True):
    """Striped cloth awning over a shop front or window: from the wall at height y down by `drop` to a rail `depth` blocks out, sagging, with a scalloped edge.
    posts: thin poles at the outer corners (else iron stays from the wall).  Frame: wall z=0, cloth over x=0..w-1, z=1..depth.  Ground (or floor) at y=0, things stand on y=1."""
    s = scheme(sch); cols = [k if '_' in k and not k.startswith('light') else k + '_wool' for k in (colours or s.cloth)]; cols = [k if k.endswith(('wool', 'terracotta')) else k + '_wool' for k in cols]
    zo = depth + .92; cloth(c, (w / 2, y + .9, 1.02), (w / 2, y + .9 - drop, zo), w + .2, cols, .16, 3, .05, .5 if w < 6 else 1.)
    slat(c, (-.15, y + .86 - drop, zo - .03), (w + .15, y + .86 - drop, zo - .03), 'stripped_spruce_log', .09, .09)
    if valance:
        k = round((w + .2) / (.5 if w < 6 else 1.)); sw = (w + .2) / k
        for i in range(k): c.block_display(w / 2 + (i + .5) * sw - (w + .2) / 2, y + .9 - drop - (.34 if i % 2 else .28), zo + .02, cols[i % len(cols)], (sw, .34 if i % 2 else .28, .04), extra=_OUT % 1.6)
    for x in (0, w - 1):
        X = .06 if x == 0 else w - .06
        if posts: slat(c, (X, 1, zo - .05), (X, y + .86 - drop, zo - .05), 'stripped_spruce_log', .09, .09)
        else: slat(c, (X, y - .4 - drop, 1.03), (X, y + .84 - drop, zo - .05), 'gray_concrete', .04, .04)


def awning_blocks(c, w, depth=2, y=3, stairs=('quartz', 'mangrove')):
    """Awning made of real blocks (slabs in stripes, one step down per 2 blocks), for places seen from far.  Frame as in awning()."""
    for x in range(w):
        F = fam(stairs[x % len(stairs)])
        for d in range(depth): c.set(x, y - (d + 1) // 2, 1 + d, S(F.sl, type='bottom' if d % 2 == 0 else 'top') if d else S(F.sl))
        c.set(x, y - (depth) // 2, depth, S(F.sl, type='top' if depth % 2 == 0 else 'bottom'))


# ------------------------------------------------------------------ floors
def floor(c, x0, z0, x1, z1, y=0, kind='ladrillo'):
    """Floor pattern: 'ladrillo' (clay tiles with a brick border), 'cemento' (patterned cement tiles, dark and light), 'cemento_rojo', 'tablas' (boards along x), 'tablas_z',
    'tierra' (beaten earth), 'cocina' (worn mud bricks), 'azotea' (roof terrace), 'marmol' (black and white church floor)."""
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    U, V = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1)); X, Y, W = _wpts(c, U, y, V); r = noise(X, Y, W, (3, 1, 3), 71)
    e = (U == x0) | (U == x1) | (V == z0) | (V == z1); ch = (U + V) % 2
    if kind == 'ladrillo': ids = np.where(e, S('bricks'), np.where(r > .88, S('terracotta'), S('polished_granite')))
    elif kind == 'cemento': ids = np.where(e, S('polished_andesite'), np.where(ch, S('polished_diorite'), S('polished_tuff')))
    elif kind == 'cemento_rojo': ids = np.where(e, S('polished_andesite'), np.where(ch, S('smooth_sandstone'), S('red_terracotta')))
    elif kind == 'marmol': ids = np.where(e, S('polished_andesite'), np.where(ch, S('smooth_quartz'), S('polished_deepslate')))
    elif kind == 'tablas': q = _h(X * 0 + U // 5, V, 0 * V, 72); ids = np.where(q > .8, S('spruce_planks'), S('oak_planks'))
    elif kind == 'tierra': ids = np.where(r > .6, S('packed_mud'), np.where(r > .38, S('coarse_dirt'), np.where(r > .28, S('dirt_path'), S('packed_mud')))); ids = np.where(ids == S('dirt_path'), S('packed_mud'), ids)
    elif kind == 'cocina': ids = np.where(r > .66, S('packed_mud'), S('mud_bricks'))
    elif kind == 'azotea': ids = np.where(e, S('bricks'), np.where(r > .7, S('polished_granite'), S('terracotta')))
    else: ids = np.where(r < .6, S('spruce_planks'), S('oak_planks'))
    c.paint(U.ravel(), np.full(U.size, y), V.ravel(), lambda a, b, d: ids.ravel())


# ------------------------------------------------------------------ porches, corridors, balconies, stairs
BEGONIAS = ['flowering_azalea_bush', 'allium', 'fern', 'poppy', 'flowering_azalea_bush', 'azalea_bush', 'poppy', 'crimson_roots', 'allium', 'fern', 'torchflower', 'flowering_azalea_bush']      # no potted tulips: connect.check reports them wrongly


def rail(c, x0, z0, x1, z1, y, wood='spruce', pots=0., kind='fence'):
    """Railing along a line at height y (one block high).  kind 'fence', 'low' (plastered parapet with a slab), 'iron', 'baluster' (white turned balusters), 'lattice' (trapdoors).
    pots: share of posts that carry a flower pot (the begonias)."""
    F = fam(wood); n = max(abs(x1 - x0), abs(z1 - z0)); sx, sz = np.sign(x1 - x0), np.sign(z1 - z0)
    for i in range(n + 1):
        x, z = int(x0 + sx * i), int(z0 + sz * i)
        if kind == 'fence': c.set(x, y, z, F.f)
        elif kind == 'iron': c.set(x, y, z, 'iron_bars')
        elif kind == 'low': c.set(x, y, z, F.b)
        elif kind == 'baluster': c.set(x, y, z, 'diorite_wall' if i % 2 else 'pale_oak_fence')
        elif kind == 'lattice': c.set(x, y, z, S(lattice(F), facing='south' if sz == 0 else 'east', open=True))
        if pots and c.w.rng.random() < pots and kind != 'lattice': c.pot(x, y + 1, z, BEGONIAS[int(c.w.rng.integers(len(BEGONIAS)))])


def corridor(c, n, depth=3, h=4, sch='cal_verde', bay=3, railing='fence', pots=.7, gaps=(), wood=None, floor_kind='ladrillo', roof_kind=None, posts='fino', hanging=True):
    """Long porch in front of a wall: tiled floor, wooden posts on stone feet every `bay` blocks with brackets and a beam, railing with flower pots, hanging lanterns and ferns.
    Frame: wall face at z=0, porch over x=0..n, z=1..depth, posts at z=depth; floor surface block y=0, posts y=1..h-1, beam at y=h.
    gaps: x positions left open in the railing (two blocks wide).  roof_kind: adds a lean-to roof of that kind (eave one block beyond the posts, meets the wall at y=h+1+depth/2).
    posts: 'fino' slim timber, 'blanco' slim white, 'square' heavy timber with brackets, 'column' plastered round columns."""
    s = scheme(sch); W = fam(wood) if wood else s.wood; P = {'fino': W.f, 'blanco': 'pale_oak_fence', 'square': W.strip, 'column': 'quartz_pillar'}[posts]; K = FAM['pale_oak'] if posts == 'blanco' else W
    if floor_kind: floor(c, 0, 1, n, depth, 0, floor_kind); c.fill(0, 0, depth, n, 0, depth, S('stripped_spruce_log', axis='x') if floor_kind.startswith('tablas') else 'mud_bricks')
    c.fill(0, h, depth, n, h, depth, s.trim.b if posts == 'column' else S(K.strip, axis='x'))
    xs = sorted({*range(0, n + 1, bay), n}); B = s.trim if posts == 'column' else K
    for x in xs:
        c.fill(x, 1, depth, x, h - 1, depth, P)
        if posts == 'column': c.set(x, 1, depth, s.plinth.b)
        if posts in ('fino', 'blanco'): c.set(x, 0, depth, FAM['stone'].b)
        for d, f in ((1, 'west'), (-1, 'east')):
            if 0 <= x + d <= n and bay > 2 and posts in ('square', 'column'): c.set(x + d, h - 1, depth, S(B.st, facing=f, half='top'))
    if railing:
        for x in range(0, n + 1):
            if x in xs or any(g <= x <= g + 1 for g in gaps): continue
            rail(c, x, depth, x, depth, 1, B.name if B.f else 'pale_oak', pots, railing)
    if hanging:
        for a, b in list(zip(xs, xs[1:]))[::2]:
            m = (a + b) // 2; z = max(1, depth // 2)
            c.fill(m, h, 1, m, h, depth - 1, S(W.strip, axis='z')); c.set(m, h - 1, z, S('lantern', hanging=True))
    if roof_kind: roof(c, [(-1, 1, n + 1, depth + 1)], h + 1, roof_kind, .5, lean='n', ridge=None)


def balcony(c, w, sch='cal_verde', depth=1, roof_kind='teja', wood=None, railing='fence', h=3, pots=.25, bay=3):
    """Timber balcony on an upper floor: boards on carved brackets, turned railing, slim posts and its own tiled roof.
    Frame: wall z=0, x=0..w-1, z=1..depth; y=0 is the floor board level (= upper floor block), railing at y=1, roof edge at y=h+1.  Cut the doors yourself."""
    s = scheme(sch); W = fam(wood) if wood else s.wood
    c.fill(0, 0, 1, w - 1, 0, depth, S(W.sl, type='top'))
    xs = sorted({*range(0, w, bay), w - 1})
    for x in range(0, w, 2) if w % 2 else [*range(0, w, 3), w - 1]: c.set(x, -1, 1, S(W.st, facing='north', half='top'))
    rail(c, 0, depth, w - 1, depth, 1, W.name, 0, railing)
    for z in range(1, depth): c.set(0, 1, z, W.f); c.set(w - 1, 1, z, W.f)
    for x in xs: c.fill(x, 1, depth, x, h, depth, W.f)
    if pots and railing != 'lattice':
        for x in range(w):
            if x not in xs and c.w.rng.random() < pots: c.pot(x, 2, depth, BEGONIAS[int(c.w.rng.integers(len(BEGONIAS)))])
    if roof_kind: roof(c, [(-1, 1, w, depth + 1)], h + 1, roof_kind, .5, lean='n', ridge=None, base=0)


def flight(c, rise, w=2, mat='stone', rail_wood=None, solid=False):
    """Straight stairs climbing north (away from you), w wide: step i at y=i, z=-(i-1), i=1..rise; arrive at floor block y=rise.  Origin: ground block in front of the lowest step, left side.
    rail_wood: handrails on both sides outside the width.  solid: filled below, else a slim soffit."""
    F = fam(mat)
    for i in range(1, rise + 1):
        z = -i; c.fill(0, i, z, w - 1, i, z, S(F.st, facing='north'))
        if solid: i > 1 and c.fill(0, 1, z, w - 1, i - 1, z, F.b)
        elif i > 1: c.fill(0, i - 1, z, w - 1, i - 1, z, S(F.st, facing='south', half='top'))
        c.clear(0, i + 1, z, w - 1, i + 3, z)
        if rail_wood:
            R = fam(rail_wood)
            for x in (-1, w): c.set(x, i + 1, z, R.f); c.is_air(x, i, z) and c.set(x, i, z, R.f)


def chimney(c, h=4, mat='brick'):
    """Kitchen chimney 1 x 1, narrower at the mouth, with a little tiled cap, y=1..h+1 (origin: roof block it stands on)."""
    F = fam(mat); c.fill(0, 1, 0, 0, h - 1, 0, F.b); c.set(0, h, 0, F.w or F.b); c.set(0, h + 1, 0, S('brick_slab'))


def oven(c):
    """Clay bread oven under its own little roof: footprint 5 x 5, mouth to the south, 4 high.  Origin: ground block in the middle."""
    c.fill(-1, 1, -1, 1, 1, 1, 'mud_bricks'); c.fill(-1, 1, 2, 1, 1, 2, S('mud_brick_slab', type='top'))
    c.shape(-2, 2, -2, 2, 4, 2, lambda x, y, z: (x / 1.62) ** 2 + ((y - 1.6) / 1.9) ** 2 + (z / 1.62) ** 2 <= 1, 'packed_mud')
    for x, z, f in ((-1, 0, 'east'), (1, 0, 'west'), (0, -1, 'south')): c.set(x, 3, z, S('mud_brick_stairs', facing=f))
    c.set(0, 2, 1, S('campfire', facing='south', lit=True)); c.set(0, 3, 1, S('mud_brick_stairs', facing='north')); c.set(-1, 2, 1, 'packed_mud'); c.set(1, 2, 1, 'packed_mud'); c.set(0, 3, 0, 'packed_mud'); c.set(0, 4, 0, S('mud_brick_wall'))
    for x in (-2, 2):
        for z in (-2, 2): c.fill(x, 1, z, x, 4, z, 'spruce_fence')
    roof(c, [(-3, -3, 3, 3)], 5, 'palma', .5, ridge=None)


def hearth(c, w=3):
    """Raised cooking bench (fogon) with embers, iron pots and firewood below, against a wall to the north: x=0..w-1, z=0, y=1..2.  Origin: floor block of the left end."""
    for x in range(w): c.set(x, 1, 0, 'mud_bricks' if x % 2 == 0 else S('mud_brick_stairs', facing='north', half='top'))
    c.set(0, 2, 0, S('campfire', facing='south', lit=True, signal_fire=False)); c.set(w - 1, 2, 0, 'cauldron'); w > 2 and c.set(1, 2, 0, S('soul_campfire', lit=False, facing='east'))


# ------------------------------------------------------------------ water
def well(c, kind='brick'):
    """Courtyard well: ring 3 x 3 with a curb, water 3 down, two posts with a windlass, rope and bucket under a small tiled roof.  Footprint 5 x 3, 5 high.  Origin: ground block in the middle."""
    F = fam({'brick': 'brick', 'stone': 'cobble', 'white': 'quartz'}[kind]); c.fill(-1, -4, -1, 1, 0, 1, 'mossy_cobblestone'); c.fill(0, -3, 0, 0, 1, 0, AIR); c.fill(0, -4, 0, 0, -3, 0, 'water')
    for d, (dx, dz) in VEC.items(): c.set(dx, 1, dz, S(F.st, facing=OPP[d]))
    for x, z, f in ((-1, -1, 'east'), (1, -1, 'west'), (-1, 1, 'east'), (1, 1, 'west')): c.set(x, 1, z, S(F.st, facing=f))
    for x in (-2, 2): c.set(x, 1, 0, 'mud_bricks'); c.fill(x, 2, 0, x, 3, 0, 'spruce_fence')
    c.fill(-1, 3, 0, 1, 3, 0, S('stripped_spruce_log', axis='x')); c.set(-2, 3, 0, 'spruce_fence'); c.set(0, 2, 0, S('iron_chain', axis='y'))
    roof(c, [(-3, -1, 3, 1)], 4, 'teja', 1, gables='ew', ridge=None)


def fountain(c, r=4, kind='stone'):
    """Plaza fountain: octagonal basin of radius r (3..6) with a moulded rim you can sit on, water at ground level, a baluster stem with an upper bowl that spills on four sides.
    Footprint (2r+1)^2, 6 high, one block deep.  Origin: ground block in the centre."""
    F = fam({'stone': 'stone', 'white': 'quartz', 'tuff': 'tuff'}[kind])
    oct_ = lambda x, z, q: (np.abs(x) <= q) & (np.abs(z) <= q) & (np.abs(x) + np.abs(z) <= q * 1.42)
    c.shape(-r, -1, -r, r, -1, r, lambda x, y, z: oct_(x, z, r), 'prismarine_bricks'); c.shape(-r, 0, -r, r, 0, r, lambda x, y, z: oct_(x, z, r), F.b)
    c.shape(-r, 0, -r, r, 0, r, lambda x, y, z: oct_(x, z, r - 1), 'water')
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if oct_(x, z, r) and not oct_(x, z, r - 1): c.set(x, 1, z, F.b if (abs(x), abs(z)) in ((r, 0), (0, r)) else S(F.sl)); (abs(x), abs(z)) in ((r, 0), (0, r)) and c.pot(x, 2, z, 'fern')
    c.fill(0, -1, 0, 0, 1, 0, F.b); c.set(0, 2, 0, F.w or F.b)
    for d, (dx, dz) in VEC.items(): c.set(dx, 0, dz, F.b); c.set(dx, 1, dz, S(F.st, facing=OPP[d])); c.set(dx, 3, dz, S(F.st, facing=OPP[d], half='top', waterlogged=True))
    for x in (-1, 1):
        for z in (-1, 1): c.set(x, 3, z, S(F.sl, type='top'))
    c.set(0, 3, 0, F.b); c.set(0, 4, 0, F.w or F.b); c.set(0, 5, 0, S(F.sl)); c.set(0, 6, 0, 'potted_fern') if r > 3 else None
    if r > 3:
        for x, z in ((2, 1), (-2, -1), (-1, 2)): c.set(x, 1, z, 'lily_pad')


def water_tank(c, h=7, r=2, ladder=True, name=None):
    """Round timber water tank on braced stilts with a conical zinc hat, feed pipe and ladder.  r 2 or 3; footprint (2r+1)^2, legs h high, total about h+2r+4.
    Origin: ground block in the centre; ladder on the south."""
    W = fam('spruce'); a = r - (1 if r > 2 else 0) if r > 2 else 2
    for x in (-a, a):
        for z in (-a, a): c.set(x, 1, z, 'cobblestone'); c.fill(x, 2, z, x, h, z, S('stripped_spruce_log'))
    for y in (h // 2 + 1,):
        for s_ in (-a, a): c.fill(-a + 1, y, s_, a - 1, y, s_, S('spruce_fence')); c.fill(s_, y, -a + 1, s_, y, a - 1, S('spruce_fence'))
    for s_ in (-a, a):
        for t, f in ((-a + 1, 'west'), (a - 1, 'east')): c.set(t, h, s_, S(W.st, facing=f, half='top'))
        for t, f in ((-a + 1, 'north'), (a - 1, 'south')): c.set(s_, h, t, S(W.st, facing=f, half='top'))
    c.fill(-a - 1 if r < 3 else -r, h + 1, -a - 1 if r < 3 else -r, a + 1 if r < 3 else r, h + 1, a + 1 if r < 3 else r, S('spruce_slab', type='top'))
    H = 2 * r
    c.shape(-r, h + 2, -r, r, h + 1 + H, r, lambda x, y, z: x * x + z * z <= (r + .35) ** 2, lambda x, y, z: np.where((y - h) % 3 == 0, S('waxed_exposed_cut_copper'), np.where(_h(x, y * 0, z, 5) > .5, S('barrel'), S('spruce_planks'))))
    c.replace(-r, h + 2, -r, r, h + 1 + H, r, 'barrel', 'stripped_spruce_log')
    roof(c, [(-r - 1, -r, r + 1, r), (-r, -r - 1, r, r + 1)], h + 2 + H, 'zinc', .5, ridge=None); c.set(0, c.top(0, 0) + 1, 0, 'waxed_exposed_lightning_rod[facing=up]')
    c.fill(0, 1, 0, 0, h, 0, S('iron_chain', axis='y')); c.set(0, 1, 0, 'cauldron')
    if ladder:
        for y in range(1, h + 1 + H): c.set(-1 if r > 2 else 0, y, r + 1, S('ladder', facing='south')) if not c.is_air(-1 if r > 2 else 0, y, r) else None
    if name: c.sign(0, h + 3, r + 1, name, facing='south', wood='pale_oak')



# ------------------------------------------------------------------ masonry crowns: parapet, dome, bell gable
def parapet(c, x0, z0, x1, z1, y, sch='cal_verde', kind='balustrade', bay=4, urns=True, sides='snew'):
    """Crown wall along the edge of a flat roof, standing at y.  kind 'balustrade' (piers, turned balusters, coping), 'solid' (panelled low wall) or 'stepped' (solid, rising over the middle of each side).
    urns: finials on the piers.  Height 2 (stepped 3).  Give the outer rectangle; sides picks which edges get it."""
    s = scheme(sch); T = s.trim; B = 'pale_oak_fence' if T.name == 'quartz' else 'birch_fence'
    for sd in sides:
        f, n = _run(c, *{'s': (x0, z1, x1, z1), 'n': (x0, z0, x1, z0), 'w': (x0, z0, x0, z1), 'e': (x1, z0, x1, z1)}[sd], y, sd)
        k = max(1, round(n / bay)); piers = sorted({round(i * n / k) for i in range(k + 1)})
        for u in range(n + 1):
            if u in piers: f.fill(u, 0, 0, u, 1, 0, T.b)
            elif kind == 'balustrade': f.set(u, 0, 0, B); f.set(u, 1, 0, S(T.sl))
            else: f.set(u, 0, 0, s.body[-1]); f.set(u, 1, 0, S(T.sl))
        if kind == 'stepped':
            a, b = n // 2 - 2, n - n // 2 + 2; f.fill(a, 0, 0, b, 1, 0, T.b); f.fill(a + 1, 2, 0, b - 1, 2, 0, T.b); f.fill(a + 1, 3, 0, b - 1, 3, 0, S(T.sl)); f.set(a, 2, 0, S(T.st, facing='east')); f.set(b, 2, 0, S(T.st, facing='west'))
        if urns:
            for u in piers: f.is_air(u, 2, 0) and (f.set(u, 2, 0, S(T.sl)) if piers.index(u) % 2 else f.pot(u, 2, 0, 'fern'))


def dome(c, r=5, sch='cal_almagre', drum=3, skin=('granite', 'brick', 'brick', 'brick', 'brick', 'brick', 'polished_granite_'), ribs=True, windows=True):
    """Church dome: round drum with arched lights, moulded ring, tiled half sphere with ribs, lantern and iron cross.
    r 3..9; footprint (2r+3)^2; height drum + r*1.1 + 6.  Hollow, open below.  Origin: centre of the lowest drum course (y=0 is that course)."""
    s = scheme(sch); T = s.trim; F = [fam(f) for f in ROOFS[skin]] if isinstance(skin, str) else [fam(f) for f in skin]
    for y in range(drum):
        c.shape(-r - 1, y, -r - 1, r + 1, y, r + 1, lambda x, _, z: (np.hypot(x, z) <= r + .4) & (np.hypot(x, z) > r - .75), s.body[-1])
    c.shape(-r - 2, drum, -r - 2, r + 2, drum, r + 2, lambda x, _, z: (np.hypot(x, z) <= r + 1.3) & (np.hypot(x, z) > r - .75), S(T.sl, type='top'))
    if windows:
        for k in range(8):
            a = k * TAU / 8; x, z = round(math.sin(a) * r), round(math.cos(a) * r); c.fill(x, max(0, drum - 2), z, x, drum - 1, z, 'yellow_stained_glass')
    R = r + .45; hh = lambda d: drum + .5 + (R * 1.08) * np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1))
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            d = math.hypot(x, z)
            if d > R: continue
            t = float(hh(d)); low = float(min(hh(min(R, math.hypot(abs(x) + 1, z))), hh(min(R, math.hypot(x, abs(z) + 1))))); a = math.atan2(z, x)
            rib = ribs and r > 5 and (abs(((a / (TAU / 8)) + .5) % 1 - .5) * (TAU / 8) * d < .62)
            q = noise(a * 5 + 40, 0, d * .35, (1, 1, 3), 81) * .7 + float(_h(np.array(x), np.array(z), np.array(3), 82)) * .3
            f = s.trim if rib else F[min(len(F) - 1, int(q * len(F)))]
            top = int(math.floor(t * 2)) / 2; yb = int(math.floor(min(low, t - 1)))
            c.fill(x, max(drum + 1, yb), z, x, max(drum + 1, int(top) - 1), z, f.b)
            c.set(x, int(top), z, S(f.sl) if top % 1 == 0 else f.b) if int(top) > drum else None
    y = drum + int(R * 1.08) + 1
    for k, (dx, dz) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))): c.fill(dx, y, dz, dx, y + 1, dz, T.w or 'pale_oak_fence'); c.set(dx, y + 2, dz, S(T.st, facing=['west', 'north', 'east', 'south'][k]))
    c.set(0, y, 0, 'lantern'); c.set(0, y + 2, 0, T.b); c.set(0, y + 3, 0, S(T.sl)); cross(c.frame(0, y + 3, 0), 'iron')


def cross(c, kind='iron', h=3):
    """Cross standing on the block at y=0, h high.  'iron' (dark, slim), 'wood', 'stone'."""
    b = {'iron': 'nether_brick_fence', 'wood': 'dark_oak_fence', 'stone': 'stone_brick_wall'}[kind]
    c.fill(0, 1, 0, 0, h, 0, b); c.fill(-1, h - 1, 0, 1, h - 1, 0, b)


def bell_gable(c, w=9, sch='cal_almagre', bells=3, h=0):
    """Espadana: curved wall belfry one block thick with arches for 1 or 3 bells, mouldings and a cross.  w 7..13 (odd), height about 10 + h (h = plain courses below).
    Frame: wall plane z=0, x=0..w-1, y=0 lowest course; mouldings at z=1 and z=-1."""
    s = scheme(sch); T = s.trim; P = s.plinth; B = s.body[-1]; m = w // 2
    c.fill(0, 0, 0, w - 1, h + 4, 0, B)
    for x in ((m - 3, m + 3) if bells == 3 and w >= 9 else ()) + (() if bells == 2 else (m,)):
        c.fill(x, h + 1, 0, x, h + 3, 0, AIR); c.set(x, h + 3, 0, S('bell', attachment='ceiling', facing='north')); c.set(x, h + 1, 0, AIR); c.set(x, h, 1, S(P.st, facing='north', half='top')); c.set(x, h, -1, S(P.st, facing='south', half='top'))
        c.set(x, h + 4, 0, T.b); c.set(x, h + 4, 1, S(P.st, facing='north', half='top')); c.set(x, h + 4, -1, S(P.st, facing='south', half='top'))
    for z, f in ((1, 'north'), (-1, 'south')): c.fill(0, h + 5, z, w - 1, h + 5, z, S(T.st, facing=f, half='top'))
    c.fill(0, h + 5, 0, w - 1, h + 5, 0, T.b)
    # curved top: volutes, then a raised middle with one more arch, then a round head
    q = max(2, m - 1)
    c.fill(m - q, h + 6, 0, m + q, h + 6, 0, B); c.set(m - q, h + 7, 0, S(T.st, facing='east')); c.set(m + q, h + 7, 0, S(T.st, facing='west'))
    c.set(m - q - 1, h + 6, 0, S(T.st, facing='east')); c.set(m + q + 1, h + 6, 0, S(T.st, facing='west')); c.set(0, h + 6, 0, T.b); c.set(w - 1, h + 6, 0, T.b); c.set(0, h + 7, 0, S(T.sl)); c.set(w - 1, h + 7, 0, S(T.sl))
    c.fill(m - 1, h + 7, 0, m + 1, h + 9, 0, B); c.fill(m, h + 7, 0, m, h + 8, 0, AIR); c.set(m, h + 8, 0, S('bell', attachment='ceiling', facing='north')); c.set(m - 1, h + 10, 0, S(T.st, facing='east')); c.set(m + 1, h + 10, 0, S(T.st, facing='west')); c.set(m, h + 10, 0, T.b)
    for z, f in ((1, 'north'), (-1, 'south')): c.fill(m - 1, h + 9, z, m + 1, h + 9, z, S(T.st, facing=f, half='top'))
    c.set(m, h + 11, 0, S(T.sl)); cross(c.frame(m, h + 11, 0), 'iron')


def pergola(c, w=7, d=4, h=4, wood='spruce', plants=('flowering_azalea_leaves', 'azalea_leaves', 'flowering_azalea_leaves', 'cherry_leaves'), density=.6):
    """Garden pergola: posts, two beams along x, rafters every second block and climbing bougainvillea.  Footprint x=0..w-1, z=0..d-1; top at y=h+1.  Origin: ground block at the back left post."""
    W = fam(wood)
    for z in (0, d - 1):
        for x in sorted({*range(0, w, 3), w - 1}): c.set(x, 1, z, 'cobblestone_wall'); c.fill(x, 2, z, x, h - 1, z, W.f)
        c.fill(-1, h, z, w, h, z, S(W.strip, axis='x'))
    for x in range(-1 + (w % 2 == 0), w + 1, 2): c.fill(x, h + 1, -1, x, h + 1, d, S(W.sl))
    r = np.random.default_rng(w * 31 + d)
    for x in range(-1, w + 1):
        for z in range(-1, d + 1):
            X, Y, Z = c.pt(x, 0, z); q = float(noise(np.array(X), np.array(0), np.array(Z), 2.4, 91))
            if q > 1 - density and c.is_air(x, h + 1, z):
                p = plants[int(r.integers(len(plants)))]; c.set(x, h + 1, z, S(p, persistent=True))
                if r.random() < .3 and c.is_air(x, h, z): c.set(x, h, z, S(p, persistent=True))
                if r.random() < .4 and c.is_air(x, h, z): c.set(x, h, z, 'hanging_roots')


# ------------------------------------------------------------------ lamps, poles, wires
def lamp(c, kind='aceite', h=4):
    """Street lamp on the ground block: 'aceite' (oil era: timber post with an arm and a lantern), 'farol' (cast-iron post with a glass head, plaza), 'doble' (iron post, two hanging lanterns),
    'electrica' (company: iron pole, enamel shade, bulb).  Footprint 1 x 1, arm to the south.  h = height of the light."""
    if kind == 'aceite':
        c.set(0, 1, 0, 'cobblestone_wall'); c.fill(0, 2, 0, 0, h + 1, 0, 'spruce_fence'); c.set(0, h + 1, 1, S('spruce_trapdoor', half='bottom', facing='south')); c.set(0, h, 1, S('lantern', hanging=True))
    elif kind == 'farol':
        c.set(0, 1, 0, 'polished_blackstone_brick_wall'); c.fill(0, 2, 0, 0, h - 1, 0, 'nether_brick_fence'); c.set(0, h, 0, 'lantern')
        c.set(0, h + 1, 0, S('waxed_oxidized_copper_trapdoor', half='bottom'))
    elif kind == 'doble':
        c.set(0, 1, 0, 'polished_blackstone_wall'); c.fill(0, 2, 0, 0, h, 0, 'nether_brick_fence'); c.set(0, h + 1, 0, 'nether_brick_fence'); c.set(-1, h + 1, 0, 'nether_brick_fence'); c.set(1, h + 1, 0, 'nether_brick_fence')
        for x in (-1, 1): c.set(x, h, 0, S('lantern', hanging=True))
    else:
        c.set(0, 1, 0, 'polished_andesite'); c.fill(0, 2, 0, 0, h + 1, 0, 'andesite_wall'); c.set(0, h + 1, 1, S('waxed_oxidized_copper_trapdoor', half='bottom', facing='south')); c.set(0, h, 1, S('end_rod', facing='down'))


def lamp_wall(c, kind='aceite'):
    """Lamp on a wall: wall plane z=0, lamp at z=1, y=0 (light) and y=1 (bracket)."""
    if kind == 'aceite': c.set(0, 1, 1, S('spruce_fence')); c.set(0, 0, 1, S('lantern', hanging=True))
    else: c.set(0, 1, 1, S('waxed_oxidized_copper_trapdoor', half='bottom', facing='south')); c.set(0, 0, 1, S('end_rod', facing='down'))


def pole(c, h=8, kind='telegrafo'):
    """Pole for wires, crossarm(s) along x.  'telegrafo' (rough timber, one arm, 4 white insulators), 'electrico' (two arms, transformer drum), 'compania' (iron lattice, tall).
    Returns the wire points [(x, y, z), ...] in this frame."""
    if kind == 'compania':
        c.set(0, 1, 0, 'polished_andesite'); c.fill(0, 2, 0, 0, h, 0, 'iron_bars'); c.fill(-1, h, 0, 1, h, 0, 'iron_bars'); y = h; xs = (-1, 1)
    else:
        c.fill(0, 1, 0, 0, h, 0, 'spruce_fence'); c.fill(-1, h, 0, 1, h, 0, 'spruce_fence'); y = h; xs = (-1, 1)
        if kind == 'electrico': c.fill(-1, h - 2, 0, 1, h - 2, 0, 'spruce_fence'); c.set(1, h - 3, 0, S('barrel', facing='up'))
    for x in xs: c.set(x, y + 1, 0, 'white_candle')
    c.set(0, y + 1, 0, 'white_candle')
    out = [(x + .5, y + 1.35, .5) for x in (-1, 0, 1)]
    if kind == 'electrico': out += [(x + .5, h - 1.9, .5) for x in (-1, 1)]
    return out


def pole_line(c, points, kind='telegrafo', h=8, sag=.9, y=None, wire='black_concrete'):
    """Poles at the points [(x, z), ...] (ground height read from the terrain, or fixed y) with sagging wires between them.  Crossarms stand square to the line.
    Keep spans 12-24 blocks."""
    ends = []
    for i, (x, z) in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]; along_x = abs(b[0] - a[0]) >= abs(b[1] - a[1])
        f = c.frame(x, c.ground(x, z) if y is None else y, z, 1 if along_x else 0); ends.append((f, pole(f, h, kind), along_x))
    inv = lambda f, p: _to(c, f, p)
    for (f, P, _), (g, Q, _) in zip(ends, ends[1:]):
        A, B = [inv(f, p) for p in P], [inv(g, p) for p in Q]
        for p in A:
            q = min(B, key=lambda q: abs(q[1] - B[0][1] - (p[1] - A[0][1])) * 10 + math.dist((p[0], p[2]), (q[0], q[2])) if len(B) > 3 else math.dist((p[0], p[2]), (q[0], q[2])))
            rope(c, p, q, sag, wire, .035, view=2.4)


def _to(c, f, p):
    """Free position p of frame f expressed in frame c."""
    X, Y, Z = f.ptc(*p); x, z = X - c.ox - .5, Z - c.oz - .5
    for _ in range((4 - c.k) % 4): x, z = -z, x
    if c.mir: x = -x
    return x + .5, Y - c.oy, z + .5


def bench(c, w=3, kind='madera'):
    """Bench w long, seat facing south.  'madera' (slatted, wooden arms), 'hierro' (dark iron and wood, plaza), 'piedra' (plastered, with a back), 'tronco' (log).  Origin: ground block of the left end; x=0..w-1."""
    if kind == 'tronco': c.fill(0, 1, 0, w - 1, 1, 0, S('stripped_jungle_log', axis='x')); return
    F = fam({'madera': 'spruce', 'hierro': 'dark_oak', 'piedra': 'quartz'}[kind])
    c.fill(0, 1, 0, w - 1, 1, 0, S(F.st, facing='north'))
    if kind != 'piedra':
        td = 'spruce_trapdoor' if kind == 'madera' else 'dark_oak_trapdoor'
        c.set(-1, 1, 0, S(td, facing='west', open=True)); c.set(w, 1, 0, S(td, facing='east', open=True))


def kiosk(c, r=4, sch='cal_verde', roof_kind='zinc'):
    """Bandstand: octagonal brick platform one block high with steps on the south, 8 slim white columns, railing, fretwork band and a tent-shaped zinc roof with a finial.
    r 3..5; footprint (2r+3)^2, about 10 high.  Origin: ground block in the centre."""
    s = scheme(sch); oct_ = lambda x, z, q: (np.abs(x) <= q) & (np.abs(z) <= q) & (np.abs(x) + np.abs(z) <= q * 1.5)
    c.shape(-r, 1, -r, r, 1, r, lambda x, y, z: oct_(x, z, r), 'bricks'); c.shape(-r, 1, -r, r, 1, r, lambda x, y, z: oct_(x, z, r - 1), 'spruce_planks')
    ring = [(x, z) for x in range(-r, r + 1) for z in range(-r, r + 1) if oct_(x, z, r) and not oct_(x, z, r - 1)]
    k = int(r * .5); posts = [(sx * a, sz * b) for a, b in ((r, k), (k, r)) for sx in (1, -1) for sz in (1, -1)]
    for x, z in ring:
        c.set(x, 1, z, 'stone_bricks')
        if (x, z) in posts: c.fill(x, 2, z, x, 6, z, 'pale_oak_fence')
        elif not (z == r and abs(x) < k): c.set(x, 2, z, 'pale_oak_fence')
        if (x, z) not in posts: c.set(x, 6, z, S('pale_oak_trapdoor', facing='south' if abs(z) >= abs(x) else 'east', half='top'))
        c.set(x, 7, z, s.plinth.b if s.plinth.name in ('green', 'mangle') else 'dark_prismarine')
    for x in range(-k + 1, k): c.set(x, 1, r + 1, S('stone_brick_stairs', facing='north'))
    R = r + 1; k2 = k + 1
    ro = roof(c, [(-R, -k2, R, k2), (-k2, -R, k2, R), (-R + 1, -R + 1, R - 1, R - 1)], 8, roof_kind, .5, ridge=None, wear=.2)
    y = ro.top; c.fill(-1, y, -1, 1, y, 1, 'dark_prismarine'); c.fill(0, y + 1, 0, 0, y + 1, 0, 'dark_prismarine')
    for x, z, f in ((-1, 0, 'east'), (1, 0, 'west'), (0, -1, 'south'), (0, 1, 'north')): c.set(x, y + 1, z, S('dark_prismarine_stairs', facing=f))
    c.set(0, y + 2, 0, 'waxed_oxidized_lightning_rod[facing=up]')
    c.fill(-r + 1, 7, 0, r - 1, 7, 0, S('stripped_pale_oak_log', axis='x')); c.set(0, 6, 0, S('lantern', hanging=True))


# ------------------------------------------------------------------ market stalls
def _goods(c, x0, x1, y, z0, z1, items, scale=.42, step=.42):
    """Real items lying flat on a table top in rows (item displays)."""
    k = 0; r = c.w.rng
    for z in np.arange(z0, z1 + 1e-6, step):
        for x in np.arange(x0, x1 + 1e-6, step):
            c.item_display(x + r.uniform(-.05, .05), y + .02 + k * .0004, z + r.uniform(-.05, .05), items[int(r.integers(len(items)))], scale, yaw=float(r.uniform(-40, 40)), pitch=-90); k += 1


def _table(c, x0, x1, z, wood='spruce', cloth_=None, y=1):
    """Trestle table one block deep: slab top at half height .. top on fence legs, optional cloth front."""
    F = fam(wood); c.fill(x0, y, z, x1, y, z, S(F.sl, type='top'))
    if cloth_:
        for x in range(x0, x1 + 1): c.block_display(x + .5, y + .12, z + 1.0, cloth_[(x - x0) % len(cloth_)], (1, .8, .04), extra=_OUT % 1)
    for x in (x0, x1): slat(c, (x + .5, y, z + .5), (x + .5, y + .5, z + .5), F.strip, .12, .12)


def stall(c, kind='frutas', sch='ocre'):
    """Market stall, front to the south, footprint 5 x 4 (x -2..2, z -1..2), about 4 high.  Origin: ground block in the middle.
    'frutas' fruit under a palm roof · 'telas' cloth bolts under a striped sheet · 'ollas' pottery on mats with a patched sun sheet · 'pescado' fish and meat under zinc
    'dulces' sweets cart with wheels and parasol · 'pajaros' bird cages on a frame · 'baratijas' trinkets of the Arabs on a carpet table"""
    s = scheme(sch); cols = [k + '_wool' for k in s.cloth]; r = c.w.rng
    P = lambda x, z, h: c.fill(x, 1, z, x, h, z, 'spruce_fence')
    if kind == 'frutas':
        for x in (-2, 2): P(x, -1, 4); P(x, 1, 3)
        for x, b in ((-1, 'composter[level=7]'), (0, 'barrel[facing=up]'), (1, 'composter[level=8]')): c.set(x, 1, 1, b)
        c.set(-1, 1, -1, 'pumpkin'); c.set(0, 1, -1, 'melon'); c.set(1, 1, -1, 'barrel[facing=south]'); c.set(0, 2, -1, 'melon'); c.set(1, 2, -1, 'composter[level=6]'); c.set(-1, 2, -1, 'potted_azalea_bush')
        roof(c, [(-2, -1, 2, 2)], 4, 'palma', .25, lean='n', ridge=None)
        c.prop(.5, 2.2, 1.5, 'mango_basket', .5); c.prop(-.9, 3.1, 1.2, 'banana_bunch', .7); c.prop(2.1, 3.1, 1.2, 'banana_bunch', .6, 40); _goods(c, -.8, -.2, 2.02, 1.25, 1.75, ['melon_slice', 'apple'], .4); _goods(c, 1.2, 1.8, 2.02, 1.25, 1.75, ['sweet_berries', 'apple', 'carrot'], .4)
    elif kind == 'telas':
        for x in (-2, 2): P(x, -1, 3); P(x, 1, 3)
        _table(c, -1, 1, 1, 'oak', cols); cloth(c, (.5, 4.25, -.9), (.5, 3.7, 2.2), 5.6, cols, .3, 4, .05, .7)
        c.set(-1, 1, -1, 'loom[facing=south]'); c.fill(0, 1, -1, 1, 1, -1, 'spruce_planks')
        rolls = ['red_wool', 'light_blue_wool', 'yellow_wool', 'white_wool', 'lime_wool', 'magenta_wool', 'orange_wool', 'cyan_wool']
        for i in range(5): slat(c, (-.8, 2.12 + .22 * (i // 3), 1.2 + .24 * (i % 3) + .12 * (i // 3)), (.6 + .1 * (i % 2), 2.12 + .22 * (i // 3), 1.2 + .24 * (i % 3) + .12 * (i // 3)), rolls[i], .22, .22)
        for i in range(3): c.block_display(.35 + .55 * i, 2.0, -.5, rolls[5 + i], (.2, .9, .2), yaw=15 * i, extra=_OUT % 1)
        for i, x in enumerate((-1.1, -.3, .5, 1.3, 2.1)): c.block_display(x, 2.35, -.93, rolls[(i * 3 + 1) % 8], (.7, 1.6, .04), extra=_OUT % 1.4)
    elif kind == 'ollas':
        c.fill(-2, 1, -1, 2, 1, 1, 'brown_carpet'); c.replace(-2, 1, -1, 2, 1, 1, 'brown_carpet', 'orange_carpet', .25)
        for x, z, b in ((-2, -1, 'decorated_pot'), (0, -1, 'decorated_pot[facing=east]'), (2, 0, 'decorated_pot'), (-1, 0, 'flower_pot'), (1, 1, 'flower_pot'), (-2, 1, 'cauldron'), (1, -1, 'potted_cactus'), (0, 1, 'flower_pot')): c.set(x, 0 + 1, z, b)
        for (x, z) in ((-2.3, -1.2), (3.3, -1.2), (-2.3, 2.2), (3.3, 2.2)): slat(c, (x, 1, z), (x, 3.7 if z < 0 else 3.2, z), 'stripped_spruce_log', .1, .1)
        cloth(c, (.5, 3.7, -1.2), (.5, 3.2, 2.2), 5.6, ['white_wool', 'light_gray_wool', 'white_wool', 'brown_wool', 'white_wool'], .5, 4)
        for x, z, k in ((.4, .7, .5), (1.6, .5, .42), (-.6, 1.6, .4), (-.4, -.4, .36)): c.block_display(x, 1.06, z, 'terracotta', (k, k * 1.1, k), yaw=20); c.block_display(x, 1.06 + k * 1.1, z, 'terracotta', (k * .6, .1, k * .6), yaw=20)
    elif kind == 'pescado':
        for x in (-2, 2): P(x, -1, 4); P(x, 1, 3)
        c.fill(-1, 1, 1, 1, 1, 1, S('smooth_quartz_slab', type='top')); c.set(-2, 1, 0, 'water_cauldron[level=3]'); c.fill(-1, 1, -1, 1, 1, -1, 'barrel[facing=south]'); c.set(2, 1, 0, 'barrel[facing=up]'); c.set(0, 2, -1, 'packed_ice')
        _goods(c, -.8, 1.9, 2.0, 1.25, 1.8, ['cod', 'salmon', 'cod', 'tropical_fish', 'salmon'], .5, .45)
        c.fill(-2, 3, 0, 2, 3, 0, S('stripped_spruce_log', axis='x')); roof(c, [(-2, -1, 2, 2)], 4, 'zinc_rojo', .25, lean='n', ridge=None)
        for x in (-.6, .4, 1.5): c.prop(x, 2.5, .5, 'fish_string', .55)
        for x in (-1.1, 2.0): c.item_display(x, 2.6, .5, 'beef' if x < 0 else 'porkchop', .7)
    elif kind == 'dulces':
        c.fill(-1, 1, 0, 1, 1, 0, S('cherry_slab', type='top')); c.fill(-1, 1, 1, 1, 1, 1, S('cherry_slab', type='top')); c.set(-1, 2, 0, 'cake'); c.set(1, 2, 0, 'candle_cake'); c.set(-2, 1, 0, 'cherry_trapdoor[facing=west,open=true]')
        for x, z in ((-.35, 2.04), (1.35, 2.04), (-.35, -.04), (1.35, -.04)):
            for a in range(4): t = a * math.pi / 4; dx, dy = math.cos(t) * .55, math.sin(t) * .55; slat(c, (x - dx, 1.55 - dy, z), (x + dx, 1.55 + dy, z), 'red_terracotta', .07, .07)
        for sx in (0, 1): slat(c, (sx + .1, 1.75, -.02), (sx + .1, 1.6, -1.3), 'stripped_spruce_log', .08, .08)
        slat(c, (.5, 2, .5), (.5, 4.1, .5), 'stripped_spruce_log', .09, .09)
        for a in range(8):
            t = a * TAU / 8 + TAU / 16; slat(c, (.5, 4.15, .5), (.5 + math.cos(t) * 1.9, 3.55, .5 + math.sin(t) * 1.9), ('pink_wool', 'white_wool')[a % 2], 1.35, .05)
        c.prop(.5, 2.15, 1.5, 'candy_animals_tray', .6); _goods(c, -.8, -.2, 2.02, 1.3, 1.7, ['cookie', 'sweet_berries', 'honey_bottle'], .36); _goods(c, 1.2, 1.8, 2.02, 1.3, 1.7, ['cookie', 'sugar', 'glow_berries'], .36)
    elif kind == 'pajaros':
        for x in (-2, 2): P(x, 0, 3)
        c.fill(-2, 4, 0, 2, 4, 0, S('stripped_spruce_log', axis='x')); c.set(-1, 1, 0, 'barrel[facing=south]'); c.set(1, 1, 0, 'hay_block'); c.set(0, 1, 1, 'composter[level=5]')
        for x, y, k, m in ((-1, 3.35, .75, 'bird_cage_small'), (.5, 3.2, .9, 'bird_cage_small'), (2, 3.35, .7, 'bird_cage_small'), (-.5, 2.6, .8, 'bird_cage_tall'), (1.5, 2.6, .75, 'bird_cage_small')): c.prop(x, y, .5, m, k)
        for x in (-1, .5, 2): slat(c, (x, 4, .5), (x, 3.65, .5), 'black_concrete', .03, .03)
        c.animal(1.5, 2.0, .5, 'parrot', yaw=20, extra='{Variant:0}'); c.animal(-.5, 4.98, .5, 'parrot', yaw=-30, extra='{Variant:3}'); c.animal(1.9, 4.98, .5, 'parrot', yaw=50, extra='{Variant:1}')
        cloth(c, (.5, 5.3, -1.0), (.5, 4.9, 2.0), 5.2, ['orange_wool', 'yellow_wool', 'red_wool'], .25, 3, .05, .65)
        for x in (-2.1, 3.1):
            for z in (-1., 2.): slat(c, (x, 1, z), (x, 5.3 if z < 0 else 4.9, z), 'stripped_spruce_log', .08, .08)
    else:
        for x in (-2, 2): P(x, -1, 3); P(x, 1, 3)
        _table(c, -1, 1, 1, 'dark_oak', ['red_wool', 'orange_wool', 'red_wool']); _table(c, -1, 1, -1, 'dark_oak')
        cloth(c, (.5, 4.2, -.9), (.5, 3.75, 2.3), 5.6, ['red_wool', 'white_wool', 'green_wool', 'white_wool'], .25, 4, .05, .7); c.fill(-1, 1, 0, 1, 1, 0, 'red_carpet')
        _goods(c, -.8, 1.9, 2.0, 1.25, 1.75, ['clock', 'compass', 'glass_bottle', 'gold_nugget', 'amethyst_shard', 'spyglass', 'bell', 'emerald', 'string'], .38, .4)
        c.set(-1, 2, -1, 'waxed_copper_lantern'); c.set(0, 2, -1, 'potted_cactus'); c.set(1, 2, -1, 'brewing_stand')


# ------------------------------------------------------------------ tents
GYPSY = ['red_wool', 'orange_terracotta', 'purple_wool', 'yellow_terracotta', 'red_terracotta', 'cyan_wool', 'magenta_terracotta', 'green_wool']


def tent(c, kind='gitana', colours=None, r=None, open=True, flag=True, seed=0):
    """Tent, entrance to the south, empty inside, origin: ground block in the middle.
    'gitana'   patched ridge tent of cloth sheets, 5 x 6, 3.4 high (block displays: walk through the cloth is possible)
    'circo'    big round tent, r 4..8 (default 5), striped and patched cloth, swooping roof with centre pole, valance, flag, guy ropes (footprint r+3); invisible barriers keep people from walking through the wall
    'campana'  small steep bell tent, r 2..3
    'toldo'    open marquee 7 x 6: poles, sagging patched sheet, hanging side cloths at the back
    'carpa'    long show tent 8 wide x 11 deep, 6 high, swooping roof on two poles (the ice)
    All cloth is made of block displays, which render.shot does not show."""
    col = colours or GYPSY; col = [k if '_' in k else k + '_wool' for k in col]; n = len(col)
    pat = lambda a, b, e: float(_h(np.array(int(a) + 50), np.array(int(b) + 50), np.array(int(e) + seed), 101))
    if kind == 'gitana':
        L, H, B, R0 = 6, 3.3, .3, 2.5
        for sd in (-1, 1):
            for i in range(L):
                z = .5 - L / 2 + i + .5; pts = [(.5 + sd * R0 * t, H - (H - B) * t - 4 * .16 * t * (1 - t) + 1, z) for t in (0, 1 / 3, 2 / 3, 1)]
                for k, (a, b) in enumerate(zip(pts, pts[1:])):
                    q = pat(i, k, sd); slat(c, a, b, col[(i // 2 * 2 + (sd > 0)) % n] if q < .62 else col[int(q * 97) % n], 1.0, .05)
        for z in (.5 - L / 2, .5 + L / 2): slat(c, (.5, 1, z), (.5, H + 1.35, z), 'stripped_spruce_log', .11, .11)
        slat(c, (.5, H + 1.02, .5 - L / 2 - .25), (.5, H + 1.02, .5 + L / 2 + .25), 'stripped_spruce_log', .1, .1)
        zb = .5 - L / 2 + .02                        # back wall of three hanging strips, front flaps tied back
        for k in range(5): x = .5 + (k - 2) * .92; hh = (H - B) * (1 - abs(x - .5) / R0) + B; c.block_display(x, 1, zb, col[(k * 3 + 1) % n], (.92, max(.4, hh - .1), .04), extra=_OUT % 1.4)
        for sd in (-1, 1):
            zf = .5 + L / 2; slat(c, (.5 + sd * .15, H + .85, zf), (.5 + sd * 2.1, 1.1, zf + .12), col[(2 + sd) % n], .06, .5) if not open else None
            slat(c, (.5 + sd * 1.25, H - .25, zf + .02), (.5 + sd * 2.0, 1.05, zf + .3), col[(3 + sd) % n], .05, .75)
            for z, dz in ((.5 - L / 2, -1.6), (.5 + L / 2, 1.6)): rope(c, (.5, H + 1.1, z), (.5 + sd * 1.8, 1.0, z + dz)); slat(c, (.5 + sd * 1.8, .9, z + dz), (.5 + sd * 1.95, 1.3, z + dz * 1.08), 'stripped_oak_log', .07, .07)
        c.fill(-1, 1, -2, 1, 1, 2, 'red_carpet'); c.replace(-1, 1, -2, 1, 1, 2, 'red_carpet', {'orange_carpet': 1, 'brown_carpet': 1}, .4)
        if flag: _flag(c, .5, H + 1.35, .5 + L / 2, col[0], 1.2)
    elif kind in ('circo', 'campana'):
        big = kind == 'circo'; r = r or (5 if big else 2.4); wh = 2.6 if big else .7; Hh = r * 1.15 if big else 3.4; R = r + (.55 if big else .15); pw = 1.7 if big else 1.25
        m = int(round(r * 4 / 2)) * 2 if big else 12; ring = 5 if big else 4; y0 = 1; cx = cz = .5
        prof = [(R * (1 - k / ring) ** 1.0, y0 + wh + Hh * (k / ring) ** pw) for k in range(ring + 1)]
        for k in range(m):
            a = k * TAU / m; ex, ez = math.sin(a), math.cos(a); tw = 2 * math.tan(math.pi / m); b = col[0] if k % 2 else col[1 % n]
            for g, ((d0, h0), (d1, h1)) in enumerate(zip(prof, prof[1:])):
                q = pat(k // 2, g, 7); u = b if q < .8 else col[int(q * 991) % n]; w0 = max(.12, tw * (d0 * .62 + d1 * .38))
                slat(c, (cx + ex * d0, h0, cz + ez * d0), (cx + ex * d1, h1, cz + ez * d1), u, w0, .05)
            door_ = open and (ez > .5 and abs(ex) * r < (1.35 if big else .75))
            if not door_:
                q = pat(k, 1, 9); c.block_display(cx + ex * r, y0, cz + ez * r, b if q < .85 else col[int(q * 877) % n], (tw * r + .03, wh + .05, .05), yaw=-math.degrees(a), extra=_OUT % 1.6)
            c.block_display(cx + ex * (R + .02), y0 + wh - (.42 if big else .2), cz + ez * (R + .02), col[2 % n] if k % 2 else col[3 % n], (tw * R * .96, .44 if big else .22, .05), yaw=-math.degrees(a), extra=_OUT % 1.4)
        top = y0 + wh + Hh
        if big:
            c.fill(0, 1, 0, 0, int(top), 0, 'spruce_fence'); slat(c, (.5, int(top), .5), (.5, top + 1.2, .5), 'stripped_spruce_log', .14, .14); c.set(0, 1, 0, 'stripped_spruce_log')
            for x in range(-int(r) - 1, int(r) + 2):
                for z in range(-int(r) - 1, int(r) + 2):
                    if abs(math.hypot(x, z) - r) < .55 and not (open and z > 0 and abs(x) <= 1):
                        for y in (1, 2): c.is_air(x, y, z) and c.set(x, y, z, 'barrier')
        else: slat(c, (.5, 1, .5), (.5, top + .7, .5), 'stripped_spruce_log', .11, .11)
        if flag: _flag(c, .5, top + (1.1 if big else .6), .5, col[0], 1.9 if big else 1.1)
        w_ = 10 if big else 6
        for k in range(w_):
            a = (k + .5) * TAU / w_; ex, ez = math.sin(a), math.cos(a); o = r + (2.8 if big else 1.4)
            if abs(ex) * o < 1.6 and ez > 0: continue
            rope(c, (cx + ex * R, y0 + wh, cz + ez * R), (cx + ex * o, 1.05, cz + ez * o), 0, 'brown_terracotta', .05); slat(c, (cx + ex * o, .9, cz + ez * o), (cx + ex * (o + .2), 1.45, cz + ez * (o + .2)), 'stripped_oak_log', .09, .09)
        if open:
            f_ = 1.45 if big else .62
            for sd in (-1, 1): slat(c, (cx + sd * f_, y0 + wh - .05, cz + r * .97), (cx + sd * f_ * 1.55, 1.05, cz + r + .45), col[(2 + sd) % n], .06, 1.05 if big else .55)
        if big: pennants(c, (.5 - r * .85, wh + 1.2, .5 + r * .75), (.5 + r * .85, wh + 1.2, .5 + r * .75), col[:4], .35, .7)
    elif kind == 'toldo':
        for x in (-3, 4):
            for z, h in ((-2.5, 3.9), (.5, 4.5), (3.5, 3.6)): slat(c, (x + .0, 1, z), (x, h, z), 'stripped_spruce_log', .11, .11)
        patch = [col[int(pat(i, 3, 5) * n) % n] for i in range(7)]
        cloth(c, (.5, 4.45, .5), (.5, 3.85, -2.5), 7.2, patch, .3, 3); cloth(c, (.5, 4.45, .5), (.5, 3.55, 3.5), 7.2, patch[2:] + patch[:2], .3, 3)
        for i in range(5):
            if i != 2: c.block_display(-2.2 + i * 1.35, 1.1, -2.52, col[(i * 3) % n], (1.25, 2.4 - .25 * (i % 2), .04), yaw=0, extra=_OUT % 1.4)
        for x, sx in ((-3, -1), (4, 1)):
            for z, h, dz in ((-2.5, 3.8, -1.2), (3.5, 3.5, 1.2)): rope(c, (x, h, z), (x + sx * 1.5, 1.05, z + dz)); slat(c, (x + sx * 1.5, .9, z + dz), (x + sx * 1.62, 1.35, z + dz * 1.1), 'stripped_oak_log', .07, .07)
        if flag: _flag(c, -3, 4.5, .5, col[0], 1.); _flag(c, 4, 4.5, .5, col[2 % n], 1.)
    else:
        W_, L, H, wh = 3.6, 11, 5.6, 2.6; sg = 4
        up = lambda s, d: 1 + wh + (H - wh) * (1 - d) ** 1.35 - .55 * math.sin(math.pi * 2 * s) ** 2 * (1 - d)
        for k in range(L):
            z = .5 - L / 2 + k + .5; s_ = (k + .5) / L; b = col[k // 1 % 2]
            for sd in (-1, 1):
                P = [(.5 + sd * W_ * d, up(s_, d), z) for d in np.linspace(1, 0, sg + 1)]
                for g, (a, e) in enumerate(zip(P, P[1:])): q = pat(k, g, sd + 5); slat(c, a, e, b if q < .84 else col[int(q * 991) % n], 1.0, .05)
                q = pat(k, 9, sd); c.block_display(.5 + sd * (W_ - .15), 1, z, b if q < .88 else col[2 % n], (.05, wh + .05, 1.), extra=_OUT % 1.6); c.block_display(.5 + sd * (W_ + .02), wh + .6, z, col[2 % n] if k % 2 else col[3 % n], (.05, .42, .96), extra=_OUT % 1.4)
        for z, back in ((.5 - L / 2 + .04, True), (.5 + L / 2 - .04, False)):
            for k in range(8):
                x = .5 + (k - 3.5) * .86; d = min(1, abs(x - .5) / W_); hh = up(0, min(1, d + .1)) - 1.05
                if back or abs(x - .5) > 1.6: c.block_display(x, 1, z, col[k % 2], (.87, hh, .05), extra=_OUT % 1.6)
        for z in (-3, 3): c.fill(0, 1, z, 0, 5, z, 'spruce_fence'); slat(c, (.5, 6, z + .5), (.5, 8, z + .5), 'stripped_spruce_log', .13, .13); flag and _flag(c, .5, 8, z + .5, col[(z + 3) // 6], 1.6)
        for z in range(-5, 6):
            for x in (-3, 4): c.is_air(x - (x > 0), 1, z) and c.fill(x - (x > 0), 1, z, x - (x > 0), 2, z, 'barrier')
        c.fill(-3, 1, -5, 3, 2, -5, 'barrier')
        for z in (-4.5, -1.2, 2.2, 5.5):
            for sd in (-1, 1): rope(c, (.5 + sd * W_, 1 + wh, z + .0), (.5 + sd * 5.6, 1.05, z)); slat(c, (.5 + sd * 5.6, .9, z), (.5 + sd * 5.8, 1.4, z), 'stripped_oak_log', .08, .08)
        for sd in (-1, 1): slat(c, (.5 + sd * 1.5, 4.4, .5 + L / 2), (.5 + sd * 2.6, 1.1, .5 + L / 2 + .5), col[(3 + sd) % n], .06, 1.)


def _flag(c, x, y, z, colour, size=1., yaw=70):
    """Pole tip with a small streaming flag."""
    slat(c, (x, y - .1, z), (x, y + size * .9, z), 'stripped_spruce_log', .06, .06)
    a = math.radians(yaw); px, pz = -math.sin(a), math.cos(a); o = (x, z)
    for i in range(3):
        w = size * .42; c.block_display(o[0] + px * w / 2, y + size * (.38 + .06 * i) - .05 * i, o[1] + pz * w / 2, colour, (.03, size * (.46 - .12 * i), w), yaw=yaw + (12, -14, 10)[i], extra=_OUT % 1.6)
        b = math.radians(yaw + (12, -14, 10)[i]); o = (o[0] - math.sin(b) * w, o[1] + math.cos(b) * w)


# ------------------------------------------------------------------ fences and gates
def _cells4(p, q):
    """Cells of a line where neighbours always share an edge."""
    x, z = p; out = [(x, z)]; dx, dz = q[0] - x, q[1] - z; n = abs(dx) + abs(dz); ix = iz = 0
    for _ in range(n):
        if (ix + .5) * abs(dz) <= (iz + .5) * abs(dx) and ix < abs(dx) or iz >= abs(dz): ix += 1; x += int(np.sign(dx))
        else: iz += 1; z += int(np.sign(dz))
        out.append((x, z))
    return out


def fence(c, points, kind='estacas', y=None, h=None, sch='cal_tierra', gaps=()):
    """Fence along [(x, z), ...], standing on the terrain (or on fixed ground block y).  gaps: cells [(x, z), ...] left open for gates.
    'estacas' uneven stakes · 'guadua' bamboo · 'blanca' white pickets · 'seto' flowering living hedge · 'tapia' adobe wall 3 high with a tile cap · 'reja' iron bars between white piers
    'compania' the company's wire-mesh fence, 4 high with barbed strands · 'pirca' dry stone · 'alambre' posts with three barbed wires"""
    cells = []
    for p, q in zip(points, points[1:]): cells += _cells4(p, q)[(1 if cells else 0):]
    gaps = {tuple(g) for g in gaps}; s = scheme(sch); r = c.w.rng; prev = None
    for i, (x, z) in enumerate(cells):
        g = c.ground(x, z) if y is None else y; F = c.frame(x, g, z)
        if (x, z) in gaps: prev = None; continue
        X, Y, W = c.pt(x, 0, z); q = float(_h(np.array(X), np.array(W), np.array(1), 111)); last = i in (0, len(cells) - 1)
        post = last or i % 4 == 0 or cells[i - 1] in gaps or (i + 1 < len(cells) and cells[i + 1] in gaps)
        if kind == 'estacas':
            F.set(0, 1, 0, ('spruce_fence', 'oak_fence', 'jungle_fence', 'spruce_fence')[int(q * 4)])
            if q > .55 or post: F.set(0, 2, 0, ('spruce_fence', 'oak_fence')[int(q * 9) % 2])
        elif kind == 'guadua': F.set(0, 1, 0, 'bamboo_fence'); post and F.set(0, 2, 0, 'bamboo_fence')
        elif kind == 'blanca': F.set(0, 1, 0, 'pale_oak_fence'); post and F.set(0, 2, 0, 'pale_oak_fence')
        elif kind == 'seto':
            F.set(0, 1, 0, S('azalea_leaves' if q < .6 else 'flowering_azalea_leaves' if q < .85 else 'mangrove_leaves', persistent=True))
            if float(noise(np.array(X), np.array(0), np.array(W), 2.2, 112)) > .4: F.set(0, 2, 0, S('flowering_azalea_leaves' if q > .7 else 'azalea_leaves', persistent=True))
        elif kind == 'tapia':
            n_ = float(noise(np.array(X), np.array(0), np.array(W), 3, 113)); F.set(0, 1, 0, 'cobblestone' if n_ > .5 else 'mossy_cobblestone')
            for k in (2, 3):
                v = float(noise(np.array(X), np.array(k), np.array(W), (3.5, 1.6, 3.5), 114)); F.set(0, k, 0, s.body[1] if v > .52 else (s.under if v > .47 else ('packed_mud' if v > .33 else 'mud_bricks')))
            F.set(0, 4, 0, S(('brick_slab', 'granite_slab', 'brick_slab', 'mud_brick_slab')[int(q * 4)]))
        elif kind == 'reja':
            if last or i % 5 == 0: F.fill(0, 1, 0, 0, 3, 0, s.trim.b); F.set(0, 4, 0, S(s.trim.sl))
            else: F.set(0, 1, 0, s.trim.b); F.fill(0, 2, 0, 0, 3, 0, 'iron_bars')
        elif kind == 'compania':
            hh = h or 4
            if last or i % 5 == 0: F.set(0, 1, 0, 'polished_andesite'); F.fill(0, 2, 0, 0, hh, 0, 'andesite_wall')
            else: F.fill(0, 1, 0, 0, hh, 0, 'iron_bars')
            if i % 5 == 0 or last:
                now = (x, g, z)
                if prev and prev[1] == g:
                    for k in range(3): rope(c, (prev[0] + .5, g + hh + 1.1 + k * .22, prev[2] + .5), (x + .5, g + hh + 1.1 + k * .22, z + .5), 0, 'gray_concrete', .025)
                slat(c, (x + .5, g + hh + 1, z + .5), (x + .5, g + hh + 1.62, z + .5), 'gray_concrete', .06, .06); prev = now
        elif kind == 'pirca':
            F.set(0, 1, 0, ('cobblestone_wall', 'mossy_cobblestone_wall', 'cobblestone', 'andesite_wall', 'cobblestone_wall')[int(q * 5)])
            if q > .75: F.set(0, 2, 0, 'cobblestone_slab') if F.name(0, 1, 0) == 'cobblestone' else None
        elif kind == 'alambre':
            if post:
                F.set(0, 1, 0, 'spruce_fence')
                if prev:
                    for k in (.35, .7, 1.05): rope(c, (prev[0] + .5, prev[1] + 1 + k * .95, prev[2] + .5), (x + .5, g + 1 + k * .95, z + .5), .03, 'gray_concrete', .025, n=2)
                prev = (x, g, z)


def gate(c, kind='estacas', w=2, sch='cal_tierra', open=True, lines=None):
    """Gate matching fence(): hole over x=0..w-1 at z=0 with posts at x=-1 and x=w, front to the south.  Origin: ground block of the left cell.  lines: optional sign text over it.
    'estacas' 'guadua' 'blanca' wooden leaves · 'seto' arched hedge · 'tapia' tiled portico with double door, 5 high · 'reja' iron leaves between piers · 'compania' 6 high steel portal with a board"""
    s = scheme(sch)
    if kind in ('estacas', 'guadua', 'blanca', 'pirca', 'alambre'):
        F = fam({'guadua': 'bamboo', 'blanca': 'pale_oak'}.get(kind, 'spruce'))
        for x in (-1, w): c.fill(x, 1, 0, x, 2 if kind != 'estacas' else 3, 0, F.f)
        for x in range(w): c.set(x, 1, 0, S(F.gate, facing='north', open=open))
        if lines: c.fill(-1, 3, 0, w, 3, 0, F.f); c.fill(-1, 4, 0, w, 4, 0, S(F.strip, axis='x')); c.sign((w - 1) // 2, 3, 0, lines, facing=None, rot=0, hanging=True, wood=F.name)
    elif kind == 'seto':
        for x in (-1, w): c.fill(x, 1, 0, x, 3, 0, S('azalea_leaves', persistent=True))
        c.fill(-1, 4, 0, w, 4, 0, S('flowering_azalea_leaves', persistent=True)); c.fill(0, 5, 0, w - 1, 5, 0, S('azalea_leaves', persistent=True))
    elif kind == 'tapia':
        for x in (-1, w): c.fill(x, 1, -1, x, 4, 0, s.body[-1]); c.set(x, 1, 0, s.plinth.b); c.set(x, 1, -1, s.plinth.b)
        c.fill(-1, 4, -1, w, 4, 0, S('stripped_spruce_log', axis='x')); c.clear(0, 1, -1, w - 1, 3, 0)
        for x in range(w): c.door(x, 1, 0, 'north', s.door.d, hinge='left' if x < w / 2 else 'right', open=open); c.set(x, 3, 0, S(s.door.td, facing='south', open=True))
        roof(c, [(-2, -2, w + 1, 1)], 5, 'teja', .5, gables='ew', ridge=None)
        if lines: c.sign((w - 1) // 2, 4, 1, lines, facing='south')
    elif kind == 'reja':
        for x in (-1, w): c.fill(x, 1, 0, x, 4, 0, s.trim.b); c.set(x, 5, 0, S(s.trim.sl)); c.set(x, 1, 0, s.plinth.b)
        for x, f in ((0, -1), (w - 1, -1)):
            if open: c.fill(x, 1, -(w // 2), x, 3, -1, 'iron_bars')
        if not open: c.fill(0, 1, 0, w - 1, 3, 0, 'iron_bars')
        for x in (-1, w): c.set(x, 6, 0, 'lantern')
    else:
        for x in (-1, w): c.set(x, 1, 0, 'polished_andesite'); c.fill(x, 2, 0, x, 6, 0, 'andesite_wall'); c.set(x, 7, 0, S('polished_andesite_slab'))
        c.fill(0, 5, 0, w - 1, 6, 0, 'pale_oak_planks')
        if open: c.fill(0, 1, -(w // 2), 0, 4, -1, 'iron_bars'); c.fill(w - 1, 1, -(w // 2), w - 1, 4, -1, 'iron_bars')
        else: c.fill(0, 1, 0, w - 1, 4, 0, 'iron_bars')
        if lines: c.sign((w - 1) // 2, 5, 1, lines, facing='south', wood='pale_oak')
        for x in (-1, w): lamp_wall(c.frame(x, 5, 0), 'electrica')


# ------------------------------------------------------------------ bridges, banks, stones
def bridge(c, L=12, w=3, kind='madera', bed=None):
    """Bridge running east from x=0 to x=L over a gap, w wide (odd) centred on z=0; deck at y=0 level with the banks.  Piles go down to the terrain (or to local y `bed`).
    'tabla' two loose planks wide with rope rails · 'madera' timber trestle with railing and lanterns · 'piedra' brick and stone arches with parapets, humpbacked"""
    h = w // 2; g = lambda x, z: (bed if bed is not None else c.ground(x, z))
    if kind == 'tabla':
        r = c.w.rng
        for x in range(0, L + 1):
            for z in range(-h, h + 1):
                if r.random() > .06 or x in (0, L): c.set(x, 0, z, S(('spruce_slab', 'oak_slab', 'spruce_slab', 'jungle_slab')[int(r.integers(4))], type='top'))
        for x in (0, L):
            for z in (-h - 1, h + 1): c.fill(x, min(0, g(x, z)), z, x, 1, z, 'spruce_fence')
        for x in range(4, L - 2, 4):
            for z in (-h, h): c.fill(x, g(x, z) + 1, z, x, -1, z, 'spruce_fence')
        for z in (-h - 1, h + 1): rope(c, (.5, 1.9, z + .5), (L + .5, 1.9, z + .5), .35); rope(c, (.5, 1.4, z + .5), (L + .5, 1.4, z + .5), .3)
    elif kind == 'madera':
        c.fill(0, 0, -h, L, 0, h, 'spruce_planks'); c.replace(0, 0, -h, L, 0, h, 'spruce_planks', {'oak_planks': 2, 'spruce_planks': 1}, .35)
        for z in (-h, h): c.fill(0, -1, z, L, -1, z, S('stripped_spruce_log', axis='x'))
        for x in range(2, L - 1, 4):
            for z in (-h - 1, h + 1): c.fill(x, g(x, z) + 1, z, x, 0, z, S('spruce_log')); c.set(x, 1, z, 'spruce_fence')
            c.fill(x, -2, -h, x, -2, h, S('stripped_spruce_log', axis='z'))
            for z, f in ((-h, 'north'), (h, 'south')): c.set(x, -3, z, S('spruce_stairs', facing=f, half='top'))
        for z in (-h - 1, h + 1):
            for x in range(0, L + 1): c.is_air(x, 0, z) and c.set(x, 0, z, S('spruce_slab', type='top')); c.set(x, 1, z, 'spruce_fence')
            for x in (0, L): c.fill(x, 0, z, x, 2, z, 'spruce_fence'); c.set(x, 0, z, 'stripped_spruce_log'); c.set(x, 3, z, 'lantern') if z > 0 else None
    else:
        m = L / 2; rise = max(1, round(L / 9)); n = max(1, round(L / 9)); sp = L / n
        for x in range(0, L + 1):
            top = rise * (1 - ((x - m) / m) ** 2); hb = round(top * 2) / 2; a = (x % sp) - sp / 2 if x < L else sp / 2
            ar = top - 1.2 - (2.6 * (1 - math.sqrt(max(0, 1 - (a / (sp / 2 - .6)) ** 2)))) if abs(a) < sp / 2 - .6 else -99
            for z in range(-h - 1, h + 2):
                b0 = g(x, z); lo = max(b0 + 1, math.ceil(ar)) if ar > -90 else min(b0 + 1, 0); side = abs(z) == h + 1; yt = int(math.floor(hb - .01)) if hb % 1 else int(hb)
                for y in range(lo, yt + (0 if hb % 1 else 1)): c.set(x, y, z, 'bricks' if side and (y - lo) == 0 and ar > -90 else ('stone_bricks' if side else 'andesite'))
                if hb % 1: c.set(x, yt, z, S('stone_brick_slab' if side else 'cobblestone_slab'))
                elif not side: c.set(x, yt, z, 'cobblestone')
                if side: py = yt + 1; hb % 1 and c.set(x, yt, z, 'stone_bricks'); c.set(x, py, z, 'stone_brick_wall'); (x % 4 == 0) and c.set(x, py + 1, z, 'stone_brick_slab')
        c.replace(0, -8, -h - 1, L, rise + 1, h + 1, 'stone_bricks', {'mossy_stone_bricks': 2, 'cracked_stone_bricks': 2, 'tuff_bricks': 1}, .3)


def stones(c, points, y, kind='huevo'):
    """Stepping stones or river boulders with their tops at water height y: at each (x, z) or (x, z, r).  'huevo' big smooth white stones like prehistoric eggs, 'laja' flat dark slabs."""
    from .smooth import ball
    r = c.w.rng
    for p in points:
        x, z = p[:2]; q = p[2] if len(p) > 2 else 1.6
        if kind == 'huevo': ball(c, x, y + .5 - q * .62, z, q * r.uniform(1.05, 1.25), q * .62, q * r.uniform(.8, .95), 'smooth_quartz', float(r.uniform(0, 3.1)))
        else: c.disc(x, y, z, q - .4, S('stone_slab', type='top')); c.disc(x, y - 1, z, q * .5, 'stone')


def quay(c, L=16, drop=4, back=3, wood=True):
    """Stone quay whose face looks south over the water: coping and paving at y=0 over x=0..L, z=-back..0, wall down to y=-drop with timber fenders, a flight of steps down to the water,
    bollards, mooring ropes and rings.  Origin: ground block at the left end of the edge."""
    U, V = np.meshgrid(np.arange(L + 1), np.arange(-drop, 0)); X, Y, W = _wpts(c, U, V, 0 * U); r = noise(X, Y, W, (3, 1.5, 3), 121) + .25 * (V + drop) / drop
    c.paint(U.ravel(), V.ravel(), 0 * U.ravel(), lambda a, b, d: np.where(r < .42, S('mossy_cobblestone'), np.where(r < .56, S('mossy_stone_bricks'), np.where(r < .85, S('stone_bricks'), S('andesite')))).ravel())
    c.fill(0, -drop, -back, L, -1, -1, 'cobblestone'); floor(c, 0, -back, L, -1, 0, 'ladrillo'); c.fill(0, 0, 0, L, 0, 0, 'polished_andesite')
    if wood:
        for x in range(2, L, 5): c.fill(x, -drop, 1, x, 0, 1, S('stripped_dark_oak_log')); c.set(x, 1, 1, S('dark_oak_slab'))
    for x in range(4, L, 5): c.set(x, 1, 0, 'polished_blackstone_wall'); c.set(x, 2, 0, S('polished_blackstone_slab')); rope(c, (x + .5, 1.5, .9), (x + 1.7, -1.2, 1.4), .5, 'stripped_oak_log', .07)
    s0 = L // 2 + 1
    for i in range(1, drop + 1): c.clear(s0 + i, -i + 1, 0, s0 + i, 0, 0); c.set(s0 + i, -i + 1, 0, S('stone_brick_stairs', facing='west')) if s0 + i <= L else None


def jetty(c, L=10, w=3, lamps=True, bed=None):
    """Timber jetty running south from the bank: planks at y=0 over z=0..L, w wide (odd) centred on x=0, piles down to the bed every 3 blocks, mooring posts, ladder at the end."""
    h = w // 2; r = c.w.rng
    for z in range(0, L + 1):
        for x in range(-h, h + 1): c.set(x, 0, z, S(('spruce_slab', 'spruce_slab', 'oak_slab', 'dark_oak_slab')[int(r.integers(4))], type='top'))
    for z in range(1, L + 1, 3):
        for x in (-h - 1, h + 1):
            b = bed if bed is not None else c.ground(x, z); c.fill(x, b + 1, z, x, 0, z, S('stripped_spruce_log')); c.set(x, 1, z, S('spruce_fence'))
        c.fill(-h, -1, z, h, -1, z, S('spruce_slab', type='top'))
    if lamps: c.set(h + 1, 2, (L - 1) // 3 * 3 + 1, 'spruce_fence'); c.set(h + 1, 3, (L - 1) // 3 * 3 + 1, 'lantern')


# ------------------------------------------------------------------ streets, paving, track
def _gh(c, x, z):
    X, _, Z = _wpts(c, x, 0 * x, z); return c.w.height[np.clip(Z + 512, 0, 1023), np.clip(X + 512, 0, 1023)] - c.oy, X, Z


def _along(points, x, z):
    """Distance to a polyline, position along it and signed side, for coordinate arrays."""
    best = np.full(x.shape, 1e9); s = np.zeros(x.shape); sd = np.zeros(x.shape); L = 0.
    for (a, b), (d, e) in zip(points, points[1:]):
        dx, dz = d - a, e - b; n = math.hypot(dx, dz)
        if n == 0: continue
        t = np.clip(((x - a) * dx + (z - b) * dz) / n / n, 0, 1); q = np.hypot(x - a - dx * t, z - b - dz * t); m = q < best
        best[m] = q[m]; s[m] = (L + t * n)[m]; sd[m] = (np.sign((x - a) * dz - (z - b) * dx) * q)[m]; L += n
    return best, s, sd


EARTH = ('packed_mud', 'brown_mushroom_block[up=false,down=false,north=false,south=false,east=false,west=false]')


def road(c, points, width=5, kind='tierra', y=None, wear=.4, puddles=0., clear=True):
    """Paint a street along [(x, z), ...] onto the ground (terrain height, or fixed y), `width` blocks wide, plants on it removed.
    'tierra'   pale earth street with two wheel ruts, dust, grass creeping in at the edges
    'senda'    narrow footpath, broken edges
    'adoquin'  cobbles with a gutter line in the middle and worn patches
    'ladrillo' brick path with a soldier edge
    'losa'     stone flags
    'grava'    raked gravel between stone edges (company)
    puddles: 0..1 share of the ruts that hold water (rain)."""
    x0, x1 = min(p[0] for p in points) - width - 2, max(p[0] for p in points) + width + 2; z0, z1 = min(p[1] for p in points) - width - 2, max(p[1] for p in points) + width + 2
    x, z = (a.ravel() for a in np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))); d, s, sd = _along(points, x.astype(float), z.astype(float))
    h, X, Z = _gh(c, x, z); h = h if y is None else np.full(x.shape, y); hw = (width - 1) / 2 + .5
    big, fine, spk = noise(X, 0 * X, Z, 5, 131), noise(X, 0 * X, Z, 1.7, 132), _h(X, 0 * X, Z, 133)
    keep = c.w.names_mask(c.w.a[np.clip(h + c.oy, 0, 191), np.clip(Z + 512, 0, 1023), np.clip(X + 512, 0, 1023)], ('water', 'air')); ids = np.zeros(x.shape, int); on = np.zeros(x.shape, bool)
    sand = S(EARTH[1])
    if kind in ('tierra', 'senda'):
        edge = d + (big - .5) * 1.6 + (fine - .5) * 1.4; on = edge < hw; e2 = (edge >= hw) & (edge < hw + 1.6) & (spk > .72)
        t = (fine * .5 + big * .5 - .5) * .75 + .85 - .72 * (d / hw) ** 1.6
        ids = np.where(t > .50, sand, np.where(t > .28, S('stripped_jungle_wood'), np.where(t > .02, S('packed_mud'), S('coarse_dirt'))))
        if kind == 'tierra':
            rut = (np.abs(np.abs(sd + (big - .5) * .7) - 1.) < .5) & (fine > .16); ids = np.where(rut, S('dirt_path'), ids); ids = np.where((np.abs(sd) < .5) & (fine > .70) & (width > 3), S('stripped_jungle_wood'), ids)
        else: ids = np.where(np.abs(sd) < .6, S('dirt_path'), ids)
        ids = np.where(e2, S('coarse_dirt'), ids); on |= e2
    elif kind == 'adoquin':
        on = d < hw; t = fine * .6 + big * .4 + (spk - .5) * .12
        ids = np.where(t > .62, S('andesite'), np.where(t > .45, S('cobblestone'), np.where(t > .34, S('tuff'), np.where(t > .26, S('mossy_cobblestone'), S('gravel')))))
        ids = np.where(np.abs(sd) < .5, S('polished_andesite'), ids); ids = np.where(d > hw - 1, S('stone_bricks'), ids); ids = np.where((t < .2 + wear * .1) & (d < hw - 1), S('packed_mud'), ids)
    elif kind == 'ladrillo':
        on = d < hw; ids = np.where(fine > .6, S('granite'), np.where(fine > .3, S('bricks'), S('mud_bricks'))); ids = np.where(d > hw - 1, S('polished_granite'), ids)
    elif kind == 'losa':
        on = d < hw; ids = np.where((x // 2 + z // 2) % 2 == 0, S('smooth_stone'), S('polished_andesite')); ids = np.where(fine < .25, S('stone'), ids)
    else:
        on = d < hw; ids = np.where(fine > .7, S('andesite'), np.where(fine > .16, S('gravel'), S('tuff'))); ids = np.where(d > hw - 1, S('stone_bricks'), ids)
    on &= ~keep; c.paint(x[on], h[on], z[on], lambda a, b, e: ids[on])
    if clear:
        for k in (1, 2): c.paint(x[on], h[on] + k, z[on], 'air', only=_WEEDS)
    if puddles:
        rut = on & (np.abs(np.abs(sd) - 1.) < .6) & (noise(X, 0 * X, Z, 2.1, 134) > 1 - puddles * .5)
        for a, b, e in zip(x[rut], h[rut], z[rut]): puddle(c, int(a), int(e), .4, int(b))


_WEEDS = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'wildflowers', 'leaf_litter', 'bush', 'oxeye_daisy', 'azure_bluet', 'cornflower', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'allium', 'firefly_bush')


_SOIL = ('grass_block', 'packed_mud', 'coarse_dirt', 'dirt', 'rooted_dirt', 'brown_mushroom_block', 'stripped_jungle_wood')


def earth(c, x0, z0, x1, z1, y=0, grass=.3):
    """Swept yard: beaten earth in soft patches from dark to pale with tufts of grass left (grass = share).  Repaints only grass and dirt at ground level y."""
    x, z = (a.ravel() for a in np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))); X, _, Z = _wpts(c, x, 0 * x, z)
    t = noise(X, 0 * X, Z, 3.4, 171) * .7 + noise(X, 0 * X, Z, 1.4, 172) * .3
    ids = np.where(t < grass, S('grass_block'), np.where(t < grass + .08, S('coarse_dirt'), np.where(t < grass + .3, S('packed_mud'), np.where(t < grass + .42, S('stripped_jungle_wood'), S(EARTH[1])))))
    c.paint(x, 0 * x + y, z, lambda a, b, e: ids, only=('grass_block', 'dirt'))


def puddle(c, x, z, r=1.6, y=None):
    """Rain puddle let into the ground with a muddy rim; only where the ground round it is level, so the water stays."""
    q = int(math.ceil(r)); r_ = c.w.rng
    for dx in range(-q, q + 1):
        for dz in range(-q, q + 1):
            g = c.ground(x + dx, z + dz) if y is None else y
            if (dx / r) ** 2 + (dz / r) ** 2 <= 1 + r_.uniform(-.25, .1) and all(not c.is_air(x + dx + a, g, z + dz + b) and c.is_air(x + dx + a, g + 1, z + dz + b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) and not c.is_air(x + dx, g - 1, z + dz):
                c.set(x + dx, g, z + dz, 'water'); c.set(x + dx, g - 1, z + dz, 'mud')
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): c.name(x + dx + a, g, z + dz + b) not in ('water',) and r_.random() < .3 and c.set(x + dx + a, g, z + dz + b, 'mud')


def kerb(c, points, y=None, kind='piedra'):
    """Kerb stones along a line: half a block high, with a drain slot now and then.  'piedra' or 'ladrillo'."""
    for p, q in zip(points, points[1:]):
        for i, (x, z) in enumerate(_cells4(p, q)): g = c.ground(x, z) if y is None else y; c.set(x, g + 1, z, S(('smooth_stone_slab' if i % 7 else 'stone_brick_slab') if kind == 'piedra' else 'brick_slab'))


def sidewalk(c, x0, z0, x1, z1, y=0, kind='ladrillo'):
    """Raised pavement: half a block higher than the street (slabs at y+1), clay or cement pattern, kerb on the edge that faces +z.  Coordinates are the outer rectangle."""
    U, V = (a.ravel() for a in np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))); X, _, W = _wpts(c, U, 0 * U, V); r = noise(X, 0 * X, W, 2.5, 141)
    pal = {'ladrillo': ('brick_slab', 'granite_slab', 'mud_brick_slab'), 'cemento': ('smooth_stone_slab', 'polished_andesite_slab', 'stone_slab'), 'tabla': ('spruce_slab', 'oak_slab', 'spruce_slab')}[kind]
    ids = np.where(r > .55, S(pal[0]), np.where(r > .33, S(pal[1]), S(pal[2]))); ids = np.where(V == z1, S('smooth_stone_slab' if kind != 'tabla' else 'dark_oak_slab'), ids)
    c.fill(x0, y, z0, x1, y, z1, 'stone'); c.paint(U, 0 * U + y + 1, V, lambda a, b, d: ids)


def plaza(c, x0, z0, x1, z1, y=0, kind='rombos', a='polished_granite', b='smooth_sandstone', line='polished_andesite'):
    """Square paving at ground level y.  'rombos' diamonds 8 blocks across with a stone net, 'damero' big checks, 'estrella' a compass star of 16 points in the middle with rings,
    'espiga' brick herringbone.  A two-block border runs round it."""
    U, V = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1)); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; X, _, W = _wpts(c, U, 0 * U, V); r = noise(X, 0 * X, W, 2.2, 151); e = np.minimum.reduce([U - x0, x1 - U, V - z0, z1 - V])
    A = np.where(r > .68, S('granite'), np.where(r < .26, S('mud_bricks'), S(a))); B = np.where(r > .66, S('cut_sandstone'), np.where(r < .24, S('end_stone_bricks'), S(b))); L = np.where(r > .7, S('andesite'), S(line))
    if kind == 'rombos':
        p, q = (np.round(U - cx) + np.round(V - cz)) % 8, (np.round(U - cx) - np.round(V - cz)) % 8; ids = np.where((p == 0) | (q == 0), L, np.where(((p - 4) == 0) & ((q - 4) == 0), L, np.where((np.abs(p - 4) + np.abs(q - 4)) <= 3, B, A)))
    elif kind == 'damero': ids = np.where((U - x0) % 4 * ((V - z0) % 4) == 0, L, np.where(((U - x0) // 4 + (V - z0) // 4) % 2 == 0, A, B))
    elif kind == 'espiga': ids = np.where((U + V) % 4 < 2, A, np.where((U - V) % 4 < 2, S('bricks'), A))
    else:
        d = np.hypot(U - cx, V - cz); t = np.arctan2(V - cz, U - cx); R = min(x1 - x0, z1 - z0) / 2 - 2; star = lambda n, o, i: d < i + (o - i) * np.clip(1 - np.abs(((t / TAU * n + .5) % 1) - .5) * 2 * 1.35, 0, 1)
        ids = np.where(d < 1.6, L, np.where(star(4, R * .92, R * .16), A, np.where(star(8, R * .78, R * .2), S('bricks'), np.where((np.abs(d - R) < .6) | (np.abs(d - R * .6) < .5), L, np.where(d < R, B, np.where((U + V) % 2 == 0, A, B))))))
    ids = np.where(e == 0, S('stone_bricks'), np.where(e == 1, A, np.where(e == 2, L, ids))); c.paint(U.ravel(), 0 * U.ravel() + y, V.ravel(), lambda p, q, s: ids.ravel())


def track(c, points, y=None, kind='via'):
    """Railway along straight pieces [(x, z), ...] parallel to x or z.  'via': ballast bank 5 wide, sleepers every second block, two steel rails 1.5 apart (long thin block displays) -
    'mina': the game's own rails for minecarts on the same ballast.  Bed at the ground surface; rail tops about y+1.3 ('via')."""
    for p, q in zip(points, points[1:]):
        ax = p[1] == q[1]; n = abs(q[0] - p[0]) + abs(q[1] - p[1]); f = c.frame(min(p[0], q[0]), 0, min(p[1], q[1]), 0) if not ax else c.frame(max(p[0], q[0]), 0, p[1], 1)
        g0 = None
        for i in range(n + 1):
            g = f.ground(0, i) if y is None else y
            for x in range(-3, 4):
                X, Y, W = f.pt(x, 0, i); q_ = float(_h(np.array(X), np.array(0), np.array(W), 161))
                if abs(x) == 3: q_ > .45 and f.set(x, g, i, 'gravel'); continue
                f.set(x, g, i, 'gravel' if q_ < .55 else 'andesite' if q_ < .8 else 'tuff' if q_ < .93 else 'coarse_dirt')
                if abs(x) == 2: f.set(x, g + 1, i, AIR)
            if kind == 'via':
                for x in (-1, 0, 1): f.set(x, g + 1, i, S('dark_oak_trapdoor' if (i // 2) % 5 else 'spruce_trapdoor', half='bottom', facing='north') if i % 2 == 0 else AIR)
            else: f.set(0, g + 1, i, S('rail', shape='north_south'))
            if g0 is None: g0 = (i, g)
            if kind == 'via' and (i == n or i - g0[0] == 15 or (y is None and i < n and f.ground(0, i + 1) != g)):
                for sx in (-.75, .75):
                    slat(f, (.5 + sx, g + 1.27, g0[0]), (.5 + sx, g + 1.27, i + 1), 'iron_block', .09, .14, view=3); slat(f, (.5 + sx, g + 1.205, g0[0]), (.5 + sx, g + 1.205, i + 1), 'brown_terracotta', .2, .03, view=2)
                g0 = None


# ------------------------------------------------------------------ whole houses
def spread(n, widths, edge=1):
    """Left positions that spread items of the given widths evenly over n cells."""
    gap = (n - 2 * edge - sum(widths)) / (len(widths) + 1); out = []; x = edge + gap
    for w in widths: out.append(int(round(x))); x += w + gap
    return out


class _H:
    """Working state of one house: canvas, lot, scheme, rooms."""
    def __init__(self, c, W, D, F, H, sch, wear, rng):
        self.c, self.W, self.D, self.F, self.H, self.k, self.s, self.wear, self.r = c, W, D, F, H, sch, scheme(sch), wear, rng
        self.x0 = -(W // 2); self.x1 = self.x0 + W - 1; self.zb = -(D - 1); self.rooms = []

    def shell(self, x0, z0, x1, z1, style='cal', floor_kind='ladrillo', y=None, H=None, sides='snew', **k):
        """Foundation, floor and outer walls of a box; walls run from the ground (or y) to F+H."""
        c, F = self.c, self.F if y is None else y; H = H or self.H; lo = 1 if y is None else y
        c.clear(x0, lo, z0, x1, F + H, z1)
        if y is None: c.fill(x0, 0, z0, x1, 0, z1, 'cobblestone')
        if y is None and F > 0: c.fill(x0, 1, z0, x1, F, z1, 'cobblestone')
        floor(c, x0, z0, x1, z1, F, floor_kind)
        for sd in sides:
            a = {'s': (x0, z1, x1, z1), 'n': (x0, z0, x1, z0), 'w': (x0, z0, x0, z1), 'e': (x1, z0, x1, z1)}[sd]
            wall(c, *a, lo, H + F - lo + 1, style, self.k if y is None else self.s.upper(1), self.wear, sd, **{'plinth': 1 if y is None else 0, **k})

    def part(self, x0, z0, x1, z1, doors=(), H=None, y=None, wood='spruce', open=False, kind='cal'):
        """Inner wall with doors at the given cells [(x, z), ...]."""
        F = self.F if y is None else y; c = self.c; H = H or self.H; al = z0 == z1
        wall(c, x0, z0, x1, z1, F + 1, H, kind, self.k, .0 if kind == 'cal' else .5, 's' if al else 'e', plinth=1)
        for x, z in doors: self.idoor(x, z, al, F, wood, open)

    def idoor(self, x, z, along_x, F=None, wood='spruce', open=False):
        F = self.F if F is None else F; c = self.c; c.clear(x, F + 1, z, x, F + 2, z)
        c.door(x, F + 1, z, 'north' if along_x else 'west', wood, open=open); c.set(x, F + 3, z, S(fam(wood).td, facing='south' if along_x else 'east', open=True))

    def room(self, kind, x0, z0, x1, z1, y=None, h=None, doors=()):
        self.rooms.append(dict(kind=kind, x0=min(x0, x1), z0=min(z0, z1), x1=max(x0, x1), z1=max(z0, z1), y=self.F if y is None else y, h=h or self.H, doors=list(doors)))

    def beams(self, x0, z0, x1, z1, y, axis='z', every=3, light=True, wood=None):
        """Ceiling beams at height y between walls (inner extents) and hanging lanterns under every other one."""
        W = fam(wood) if wood else FAM['spruce']; c = self.c; a, b = (x0, x1) if axis == 'z' else (z0, z1); m = [t for t in range(a + 1, b + 1, every) if t <= b] or [a]
        for i, t in enumerate(m):
            if axis == 'z': c.fill(t, y, z0, t, y, z1, S(W.strip, axis='z'))
            else: c.fill(x0, y, t, x1, y, t, S(W.strip, axis='x'))
        if light:
            t = m[len(m) // 2]; q = (z0 + z1) // 2 if axis == 'z' else (x0 + x1) // 2; X, Z = (t, q) if axis == 'z' else (q, t)
            c.set(X, y - 1, Z, S('lantern', hanging=True))

    def close(self, ro, side, line, a, b, y, style='cal'):
        roof_gables(self.c, ro, side, line, a, b, y, lambda c, *r: wall(c, *r, style, self.s.upper(), self.wear * .7, side, plinth=0))

    def yard(self, x0, z0, x1, z1, kind='tapia', things=True, sides='wen', gate_at=None):
        """Fenced yard: paths, washing line, barrels, pots, chickens."""
        c, r = self.c, self.r
        if x1 - x0 < 1 or z1 - z0 < 1: return
        P = {'w': [(x0, z1), (x0, z0)], 'n': [(x0, z0), (x1, z0)], 'e': [(x1, z0), (x1, z1)]}; g = [(gate_at, z0), (gate_at + 1, z0)] if gate_at is not None else []
        for sd in sides: fence(c, P[sd], kind, 0, sch=self.k if kind == 'tapia' else 'cal_tierra', gaps=g if sd == 'n' else ())
        if g: gate(c.frame(gate_at + 1, 0, z0, 2), 'tapia' if kind == 'tapia' else 'estacas', 2, self.k)
        self.rooms.append(dict(kind='patio', x0=x0 + 1, z0=z0 + 1, x1=x1 - 1, z1=z1, y=0, h=20, doors=[]))
        earth(c, x0, z0, x1, z1)
        if not things: return
        w, d = x1 - x0, z1 - z0
        if w > 6 and d > 4:
            za = z0 + 2; xa = (x0 + 1, x1 - 1)
            for x in xa: c.is_air(x, 1, za) and c.fill(x, 1, za, x, 2, za, 'spruce_fence')
            rope(c, (xa[0] + .5, 2.9, za + .5), (xa[1] + .5, 2.9, za + .5), .22, 'white_wool', .03); n = int((w - 3) / 1.15)
            for i in range(n):
                if r.random() < .8: x = xa[0] + 1.2 + i * 1.15; hh = [1.25, .8, 1.45, .7][int(r.integers(4))]; tt = (x - xa[0]) / (xa[1] - xa[0]); c.block_display(x, 2.88 - 4 * .22 * tt * (1 - tt) - hh, za + .5, ['white_wool', 'white_wool', 'light_blue_wool', 'pink_wool', 'yellow_wool', 'white_wool'][int(r.integers(6))], (.95, hh, .03), extra=_OUT % 1)
        for _ in range(3):
            x, z = int(r.integers(x0 + 1, x1)), int(r.integers(z0 + 1, z1 + 1))
            if c.name(x, 0, z) in _SOIL and c.top(x, z) == 0 and all(c.is_air(x + a, 1, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)): c.set(x, 1, z, ['potted_azalea_bush', 'barrel[facing=up]', 'composter[level=4]', 'potted_fern', 'flower_pot'][int(r.integers(5))])
        for _ in range(int(r.integers(1, 4))): c.animal(float(r.uniform(x0 + 1.5, x1 - .5)), 1, float(r.uniform(z0 + 1.5, z1 + .5)), 'chicken', yaw=float(r.uniform(-180, 180)))

    def openings(self, z, items, top='arch', side='s', lo=None, hi=None, y=None, reja='wood', pots=.3, frame=True):
        """Doors and windows spread evenly over a front between x=lo..hi.  items: list of 'P' double door, 'p' single door, 'R' reja window, 'V' shutter window 2 wide, 'v' 1 wide, 'M' screened, 'A' arched window, 'S' blank."""
        c = self.c; F = (self.F if y is None else y) + 1; lo = self.x0 if lo is None else lo; hi = self.x1 if hi is None else hi; wd = {'P': 2, 'p': 1, 'R': 2, 'V': 2, 'v': 1, 'M': 2, 'A': 2, 'S': 1}; out = []
        f = c.frame(lo, 0, z) if side == 's' else c.frame(hi, 0, z, 2)
        for k, x in zip(items, spread(hi - lo + 1, [wd[k] for k in items])):
            g = f.frame(x, F, 0); out.append((k, x + lo if side == 's' else hi - x))
            if k in 'Pp': door(g, wd[k], 3, self.k, top if k == 'P' else 'lattice', step=F > 1 and y is None, open=self.r.random() < .25, frame=frame)
            elif k == 'R': window_reja(g, 2, 3, self.k, reja, base='block' if y is None else 'corbel')
            elif k in 'Vv': window_shutters(g.frame(0, 1, 0), wd[k], 2, self.k, [True, True, 'half'][int(self.r.integers(3))], flowers='poppy' if self.r.random() < pots * .5 else None)
            elif k == 'M': window_screen(g.frame(0, 1, 0), 2, 2, self.k)
            elif k == 'A': window_arch(g.frame(0, 1 if self.H < 5 else 0, 0), 2, 3 if self.H < 5 else 4, self.k)
        return out


def _bahareque(h):
    c, H, r = h.c, h.H, h.r; x0, x1 = h.x0 + 1, h.x1 - 1; zf, zb = -2, -8; pal = 'palma' if r.random() < .5 else 'palma_gris'
    h.shell(x0, zb, x1, zf, 'bahareque', 'tierra', posts=4); m = max(x0 + 4, min(x1 - 4, x0 + (x1 - x0) * (2 if r.random() < .5 else 1) // 3 + (r.random() < .5)))
    h.part(m, zb + 1, m, zf - 1, [(m, -5)], kind='bahareque', H=H - 1); d = x0 + 2 if m - x0 > x1 - m else x1 - 2
    door(c.frame(d, 1, zf), 1, 2, h.k, 'flat', hood=None, step=False, wood='spruce', frame=False)
    for x in (d + 3, d - 3, d + 5, d - 5):
        if x0 + 1 < x < x1 - 1 and x != m and abs(x - m) > 0: window_shutters(c.frame(x, 2, zf), 1, 1, h.k, sill=None, hood=False)
    window_shutters(face(c, x0, 2, -5, 'w'), 1, 1, h.k, sill=None, hood=False); window_shutters(face(c, x1, 2, -5, 'e'), 1, 1, h.k, sill=None, hood=False)
    bd = x1 - 2 if d < m else x0 + 2; door(face(c, bd, 1, zb, 'n'), 1, 2, h.k, 'flat', hood=None, step=False, wood='spruce', frame=False)
    ro = roof(c, [(x0 - 1, zb - 1, x1 + 1, zf + 1)], H + 1, pal, 1, gables='' if h.W > 9 and r.random() < .6 else 'we')
    if ro.at(x0 - 1, -5) > H + 1: h.close(ro, 'w', x0, zb, zf, H + 1, 'bahareque'); h.close(ro, 'e', x1, zb, zf, H + 1, 'bahareque')
    h.beams(x0 + 1, zb + 1, m - 1, zf - 1, H, 'x'); h.beams(m + 1, zb + 1, x1 - 1, zf - 1, H, 'x')
    h.room('sala' if d < m else 'alcoba', x0 + 1, zb + 1, m - 1, zf - 1); h.room('alcoba' if d < m else 'sala', m + 1, zb + 1, x1 - 1, zf - 1)
    # kitchen hut in the yard
    if h.D >= 15:
        a = x0 if r.random() < .5 else x1 - 4; k0, k1 = h.zb + 1, h.zb + 5
        c.fill(a, 0, k0, a + 4, 0, k1, 'packed_mud')
        for x in (a, a + 4):
            for z in (k0, k1): c.fill(x, 1, z, x, 3, z, 'stripped_spruce_log')
        fence(c, [(a, k0), (a + 4, k0)], 'estacas', 0); roof(c, [(a - 1, k0 - 1, a + 5, k1 + 1)], 4, pal, 1); hearth(c.frame(a + 1, 0, k0 + 1), 3); c.fill(a + 1, 4, k0 + 2, a + 3, 4, k0 + 2, S('stripped_spruce_log', axis='x')); c.set(a + 2, 3, k0 + 2, S('lantern', hanging=True)); h.room('cocina', a + 1, k0 + 1, a + 3, k1, 0, 3)
    h.yard(h.x0, h.zb, h.x1, zf - 1, 'estacas', sides='wen')
    if r.random() < .5: fence(c, [(h.x0, 0), (h.x1, 0)], 'guadua', 0, gaps=[(d, 0), (d + 1, 0)]); fence(c, [(h.x0, 0), (h.x0, -2)], 'guadua', 0); fence(c, [(h.x1, 0), (h.x1, -2)], 'guadua', 0)
    earth(c, h.x0, -1, h.x1, 0, 0, .35)
    c.fill(d, 0, 0, d + 1, 0, zf + 1, 'dirt_path'); c.set(d + (d < 0), 0, -1, 'packed_mud')


def _patio(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0, h.x1; zb = h.zb; b = -6
    z3 = 3 if h.W >= 15 else 2; zx = x0 + 1                                  # passage on the left, wing on the right
    c.clear(x0, 1, zb, x1, 12, 0); h.shell(x0, b, x1, 0, 'cal', 'ladrillo'); w0 = x1 - 5; h.shell(w0, zb + 1, x1, b, 'cal', 'ladrillo', sides='new')
    wall(c, w0, b, x1, b, 1, H + F, 'cal', h.k, 0, 'n')
    h.part(zx + z3, b + 1, zx + z3, -1, [(zx + z3, -3)]); q = zx + z3 + 1 + (x1 - zx - z3 - 1) // 2 + (h.W > 14); h.part(q, b + 1, q, -1, [(q, -4)])
    c.clear(zx, F + 1, b, zx + z3 - 1, F + 3, b); _arch_top(c.frame(zx, F + 3, b), z3, 0, s.trim); floor(c, zx, b, zx + z3 - 1, 0, F, 'cocina')
    if z3 == 3: zaguan(c.frame(zx, F + 1, 0), 3, 3, h.k, step=False); c.fill(zx, F, 1, zx + 2, F, 1, S('stone_brick_stairs', facing='north'))
    else: door(c.frame(zx, F + 1, 0), 2, 3, h.k, 'arch', open=True)
    h.openings(0, ['R', 'R'] if h.W < 18 else ['R', 'R', 'R'], lo=zx + z3 + 1, hi=x1, reja=['wood', 'iron', 'lattice', 'iron'][int(r.integers(4))])
    # corridor round two sides of the patio
    floor(c, x0, b - 2, x1 - 6, b - 1, F, 'ladrillo'); c.fill(x0, 1, b - 2, w0 - 1, F - 1, b - 1, 'cobblestone') if F > 1 else None; floor(c, w0 - 2, zb + 1, w0 - 1, b - 1, F, 'ladrillo')
    for x in range(x0, w0 - 1): c.set(x, F, b - 2, S('stripped_spruce_log', axis='x')) if x < w0 - 2 else None
    for z in range(zb + 1, b - 2): c.set(w0 - 2, F, z, S('stripped_spruce_log', axis='z'))
    ps = [x for x in range(w0 - 2, x0, -3)]; qs = [z for z in range(b - 2, zb, -3)] + [zb + 1]
    c.fill(x0, F + H, b - 2, w0 - 2, F + H, b - 2, S('stripped_spruce_log', axis='x')); c.fill(w0 - 2, F + H, zb + 1, w0 - 2, F + H, b - 2, S('stripped_spruce_log', axis='z'))
    for x in ps: c.fill(x, F + 1, b - 2, x, F + H - 1, b - 2, 'spruce_fence')
    for z in qs: c.fill(w0 - 2, F + 1, z, w0 - 2, F + H - 1, z, 'spruce_fence')
    gx = zx; gz = (b + zb) // 2
    for x in range(x0 + 1, w0 - 2):
        if x not in ps and not gx <= x <= gx + 1: rail(c, x, b - 2, x, b - 2, F + 1, 'spruce', .75)
    for z in range(zb + 2, b - 2):
        if z not in qs and not gz <= z <= gz + 1: rail(c, w0 - 2, z, w0 - 2, z, F + 1, 'spruce', .75)
    c.fill(gx, F, b - 3, gx + 1, F, b - 3, S('stone_brick_stairs', facing='south')); c.fill(w0 - 3, F, gz, w0 - 3, F, gz + 1, S('stone_brick_stairs', facing='east'))
    # wing: rooms and kitchen
    n = zb + 1; k = max(n + 5, n + (b - n) // 3); h.part(w0 + 1, k, x1 - 1, k); mid = (k + b) // 2 if b - k > 8 else None
    if mid: h.part(w0 + 1, mid, x1 - 1, mid)
    cells = [(n, k)] + ([(k, mid), (mid, b)] if mid else [(k, b)])
    for i, (a, e) in enumerate(cells):
        z = (a + e) // 2; h.idoor(w0, z, False); h.room('cocina' if i == 0 else 'alcoba', w0 + 1, a + 1, x1 - 1, e - 1, doors=[(w0, z)]); h.beams(w0 + 1, a + 1, x1 - 1, e - 1, F + H, 'x')
        if e - a > 6: window_shutters(face(c, w0, F + 2, z + 2, 'w'), 1, 2, h.k, sill=None, hood=False)
    ro = roof(c, [(x0, b - 3, x1, 1), (w0 - 3, zb, x1, b - 3)], F + H + 1, 'teja' if r.random() < .6 else 'teja_vieja', .5, gables='we', eave='cornice:' + ('quartz' if s.trim.name == 'quartz' else 'sandstone') if r.random() < .5 else 'spruce')
    h.close(ro, 'w', x0, b, 0, F + H + 1); h.close(ro, 'e', x1, zb + 1, 0, F + H + 1); roof_gables(c, ro, 'w', x0, b - 2, b - 1, F + H + 1, s.body[-1])
    hearth(c.frame(w0 + 1, F, n + 1), 3); chimney(c.frame(w0 + 2, ro.at(w0 + 2, n + 1), n + 1), 2)
    h.idoor(zx + z3, -3, False); h.beams(zx + z3 + 1, b + 1, q - 1, -1, F + H, 'z'); h.beams(q + 1, b + 1, x1 - 1, -1, F + H, 'z'); c.set(zx + z3 // 2, F + H, -3, S('stripped_spruce_log', axis='x')); c.fill(zx, F + H, -3, zx + z3 - 1, F + H, -3, S('stripped_spruce_log', axis='x')); c.set(zx + z3 // 2, F + H - 1, -3, S('lantern', hanging=True))
    for x in ps[1::2]: c.set(x, F + H - 1, b - 1, S('lantern', hanging=True)) if c.set(x, F + H, b - 1, S('stripped_spruce_log', axis='z')) is None else None
    h.idoor(q, -4, False); door(face(c, q + 1 if q + 2 < w0 else w0 - 1, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None, step=False)
    h.room('zaguan', zx, b + 1, zx + z3 - 1, -1); h.room('sala', zx + z3 + 1, b + 1, q - 1, -1); h.room('alcoba', q + 1, b + 1, x1 - 1, -1); h.room('corredor', x0 + 1, b - 1, w0 - 1, b - 1)
    # patio
    fence(c, [(x0, b - 3), (x0, zb), (w0 - 3, zb)], 'tapia', 0, sch=h.k); X0, X1, Z0, Z1 = x0 + 1, w0 - 4, zb + 1, b - 4
    if X1 - X0 > 5 and Z1 - Z0 > 5: well(c.frame((X0 + X1) // 2, 0, (Z0 + Z1) // 2)); road(c, [(gx, Z1), (gx, (Z0 + Z1) // 2), (w0 - 3, gz)], 2, 'ladrillo', 0)
    h.rooms.append(dict(kind='patio', x0=X0, z0=Z0, x1=X1, z1=Z1, y=0, h=20, doors=[]))
    for _ in range(int((X1 - X0) * (Z1 - Z0) / 7)):
        x, z = int(r.integers(X0, X1 + 1)), int(r.integers(Z0, Z1 + 1)); c.is_air(x, 1, z) and c.name(x, 0, z) == 'grass_block' and c.set(x, 1, z, ['potted_fern', 'azalea', 'flowering_azalea', 'potted_flowering_azalea_bush', 'fern', 'bush', 'red_tulip'][int(r.integers(7))])


def _esquina(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0, h.x1; b = -max(7, min(10, h.D - 6)); m = b + 4
    h.shell(x0, b, x1, 0, 'clapboard', 'tablas', plinth=2, frieze='birch' if s.trim.name == 'sandstone' else 'pale_oak')
    # chamfered corner with the main door
    for d in range(3):
        for e in range(3 - d): c.fill(x1 - d, 1, -e, x1 - d, F + H, -e, AIR) if d + e < 2 else None
    for d, e in ((2, 0), (1, 1), (0, 2)): c.fill(x1 - d, 1, -e, x1 - d, F + H, -e, s.trim.b)
    c.fill(x1 - 1, F + 1, -1, x1 - 1, F + 3, -1, AIR); c.set(x1 - 1, F + 3, -1, S(fam('birch').td, facing='south', open=True)); c.set(x1 - 1, F, -1, 'spruce_planks'); c.set(x1, F, -1, S('stone_brick_stairs', facing='west')); c.set(x1 - 1, F, 0, S('stone_brick_stairs', facing='north')); c.set(x1, 0, 0, 'stone_bricks')
    c.door(x1 - 1, F + 1, -1, 'north', s.door.d, open=True)
    h.openings(0, ['P'] * max(2, (h.W - 4) // 4), 'lattice', hi=x1 - 3, frame=False); L = -b
    for u in spread(L - 1, [2] * max(1, (L - 3) // 4)): door(face(c, x1, F + 1, -2 - u, 'e'), 2, 3, h.k, 'lattice', open=True, frame=False)
    h.part(x0 + 1, m, x1 - 1, m, [(x0 + 2, m)]); h.beams(x0 + 1, m + 1, x1 - 1, -1, F + H, 'z', 4); h.beams(x0 + 1, b + 1, x1 - 1, m - 1, F + H, 'z', 4)
    # counter and shelves
    for x in range(x0 + 2, x1 - 2): c.set(x, F + 1, m + 2, S('spruce_stairs', facing='north', half='top') if x % 3 else 'barrel[facing=south]')
    for x in range(x0 + 3, x1 - 1): c.set(x, F + 1, m + 1, 'air'); c.set(x, F + 3, m + 1, S('spruce_shelf', facing='south'))
    door(face(c, x0 + 3, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None); window_shutters(face(c, x1 - 3, F + 2, b, 'n'), 1, 2, h.k)
    roof(c, [(x0 - 1, b - 1, x1 + 2, 2)], F + H + 1, 'zinc_rojo' if r.random() < .6 else 'zinc', .5, eave='spruce', ridge=None)
    h.room('tienda', x0 + 1, m + 1, x1 - 1, -1); h.room('alcoba', x0 + 1, b + 1, x1 - 1, m - 1); h.yard(x0, h.zb, x1, b - 1, 'estacas')
    if h.D + b > 7: _lean_kitchen(h, x0 + 1, b - 1, 5)


def _lean_kitchen(h, x, z, w=5, d=4, kind='zinc_rojo'):
    """Open back kitchen: lean-to on posts behind a wall, hearth, water jar."""
    c = h.c; c.fill(x, 0, z - d + 1, x + w - 1, 0, z, 'packed_mud')
    for a in (x, x + w - 1): c.fill(a, 1, z - d + 1, a, 2, z - d + 1, 'spruce_fence')
    wall(c, x, z - d + 1, x, z - 1, 1, 2, 'bahareque', 'barro', .5, 'w'); roof(c, [(x - 1, z - d, x + w, z)], 3, kind, .5, lean='s', ridge=None)
    hearth(c.frame(x + 1, 0, z), min(3, w - 2)); c.set(x + w - 2, 3, z - 1, S('lantern', hanging=True)) if not c.is_air(x + w - 2, 4, z - 1) else None
    h.room('cocina', x + 1, z - d + 2, x + w - 1, z - 1, 0, 3)


def _balcon(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0, h.x1; b = -max(7, min(9, h.D - 5)); G = F + H + 1
    h.shell(x0, b, x1, 0, 'cal', 'ladrillo', plinth=2); n = (h.W - 3) // 4; it = ['R'] * n; it[n // 2] = 'P'; h.openings(0, it, reja='iron')
    h.shell(x0, b, x1, 0, 'cal', 'tablas', y=G, H=4); h.openings(0, ['p'] * max(2, (h.W - 2) // 4), y=G)
    balcony(c.frame(x0 + 1, G, 0), h.W - 2, h.k, 2 if r.random() < .5 else 1, 'teja', railing=['fence', 'fence', 'lattice'][int(r.integers(3))], h=3)
    ro = roof(c, [(x0, b - 1, x1, 1)], G + 5, 'teja', .5, gables='we', eave='spruce'); h.close(ro, 'w', x0, b, 0, G + 5); h.close(ro, 'e', x1, b, 0, G + 5)
    m = x0 + h.W // 3 if r.random() < .5 else x1 - h.W // 3; h.part(m, b + 1, m, -1, [(m, -3)]); h.part(m, b + 1, m, -1, [(m, -3)], y=G, H=4)
    # stairs along the back wall of the larger room
    big = (x0 + 1, m - 1) if m > 0 else (m + 1, x1 - 1); a = big[0]; rise = G - F
    for i in range(1, rise + 1): x = a + i; c.set(x, F + i, b + 1, S('spruce_stairs', facing='east')); i > 1 and c.fill(x, F + 1, b + 1, x, F + i - 1, b + 1, 'spruce_planks'); c.clear(x, F + i + 1, b + 1, x, G, b + 1)
    for x in range(a + 1, a + rise): c.set(x, G + 1, b + 2, 'spruce_fence')
    h.beams(big[0], b + 2, big[1], -1, F + H, 'z', 3); o = (m + 1, x1 - 1) if big[0] == x0 + 1 else (x0 + 1, m - 1); h.beams(o[0], b + 1, o[1], -1, F + H, 'z', 3); h.beams(big[0], b + 1, big[1], -1, G + 4, 'z', 3); h.beams(o[0], b + 1, o[1], -1, G + 4, 'z', 3)
    h.room('sala', big[0], b + 2, big[1], -1); h.room('tienda', o[0], b + 1, o[1], -1); h.room('alcoba', big[0], b + 3, big[1], -1, G, 4); h.room('alcoba', o[0], b + 1, o[1], -1, G, 4)
    door(face(c, o[0] + 1, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None); window_shutters(face(c, big[1] - 1, G + 2, b, 'n'), 1, 2, h.k); window_shutters(face(c, o[0] + 1, G + 2, b, 'n'), 1, 2, h.k)
    h.yard(x0, h.zb, x1, b - 1, 'tapia'); h.D + b > 6 and _lean_kitchen(h, (big[0] + 1) if big[0] > 0 else big[0] + 1, b - 1, 5, 4, 'teja_vieja')


def _republicana(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0, h.x1; b = -max(8, min(11, h.D - 5)); H = h.H = 5
    h.shell(x0, b, x1, -1, 'cal', 'cemento', plinth=2)
    n = max(3, (h.W - 1) // 5) if h.W > 13 else 3; ps = [x0 + round(i * (h.W - 1) / n) for i in range(n + 1)]; f = c.frame(0, 1, -1)
    c.fill(x0, 0, 0, x1, 0, 0, 'stone_bricks'); c.fill(x0, 1, 0, x1, 1, 0, s.plinth.b)
    for p in ps: _pilaster(f, p, F + H, s, 2)
    door_at = n // 2
    for i, (a, e) in enumerate(zip(ps, ps[1:])):
        w = 2 if (e - a) % 2 else (3 if e - a > 5 else 1); x = a + (e - a + 1 - w) // 2
        if i == door_at: door(c.frame(x, F + 1, -1), min(2, w), 4, h.k, 'arch' if w > 1 else 'glass', hood='stairs', step=False, frame=False); c.fill(x, F, 0, x + w - 1, F, 0, S('stone_brick_stairs', facing='north'))
        else: c.fill(x, F, 0, x + w - 1, F, 0, s.plinth.b); window_arch(c.frame(x, F + 1, -1), w, 4, h.k, grille=True) if w > 1 else window_arch(c.frame(x, F + 1, -1), 1, 4, h.k, 'gothic', grille=True); c.fill(x, F, 0, x + w - 1, F, 0, S(s.trim.st, facing='north', half='top'))
    y = F + H + 1; c.fill(x0, y, 0, x1, y, 0, S(s.trim.st, facing='north', half='top')); c.fill(x0, y, b, x1, y, -1, s.trim.b); floor(c, x0 + 1, b + 1, x1 - 1, -2, y, 'azotea'); c.fill(x0, y + 1, 0, x1, y + 1, 0, S(s.trim.sl))
    parapet(c, x0, b, x1, -1, y + 1, h.k, 'stepped' if r.random() < .5 else 'balustrade', max(3, round((h.W - 1) / n)))
    # central hall, rooms on both sides
    a, e = ps[door_at], ps[door_at + 1]; h.part(a, b + 1, a, -2, [(a, -4)], H=H); h.part(e, b + 1, e, -2, [(e, -4)], H=H); zz = b // 2 - 1
    for lo, hi, kd in ((x0 + 1, a - 1, ('sala', 'comedor')), (e + 1, x1 - 1, ('alcoba', 'alcoba'))):
        if hi - lo >= 2: h.part(lo, zz, hi, zz, [((lo + hi) // 2, zz)], H=H); h.room(kd[0], lo, zz + 1, hi, -2); h.room(kd[1], lo, b + 1, hi, zz - 1); h.beams(lo, zz + 1, hi, -2, F + H, 'x', 3); h.beams(lo, b + 1, hi, zz - 1, F + H, 'x', 3)
        window_arch(face(c, (lo + hi) // 2 + 1, F + 2, b, 'n'), 2 if hi - lo > 2 else 1, 3, h.k, 'round' if hi - lo > 2 else 'gothic', grille=True)
    h.room('zaguan', a + 1, b + 1, e - 1, -2); h.beams(a + 1, b + 1, e - 1, -2, F + H, 'x', 4); door(face(c, (a + e) // 2 + (1 if (e - a) % 2 else 0), F + 1, b, 'n'), 2 if (e - a) % 2 else 1, 3, h.k, 'glass', hood=None)
    h.yard(x0, h.zb, x1, b - 1, 'tapia'); h.D + b > 7 and _lean_kitchen(h, x0 + 1, b - 1, 5, 4, 'teja_vieja')


def _compania(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0 + 1, h.x1 - 1; vf, vb = -3, max(h.zb + 1, -15); a0, a1, zf, zb = x0 + 2, x1 - 2, vf - 2, vb + 2
    for x in sorted({*range(x0, x1, 3), x1}):
        for z in sorted({*range(vb, vf, 3), vf}): c.fill(x, 1, z, x, F - 1, z, 'cobblestone_wall')
    c.fill(x0, F, vb, x1, F, vf, 'spruce_planks'); c.replace(x0, F, vb, x1, F, vf, 'spruce_planks', 'oak_planks', .25)
    c.fill(a0, F, zb, a1, F, zf, 'oak_planks')
    for sd, q in zip('snwe', ((a0, zf, a1, zf), (a0, zb, a1, zb), (a0, zb, a0, zf), (a1, zb, a1, zf))): wall(c, *q, F + 1, H, 'clapboard', h.k, h.wear * .4, sd, plinth=1)
    # verandah posts, white railing, fly screens on one end
    px, pz = sorted({*range(x0, x1, 3), x1}), sorted({*range(vb, vf, 3), vf}); gx = (x0 + x1) // 2; top = F + H
    for x in range(x0, x1 + 1):
        for z in (vb, vf):
            if x in px: c.fill(x, F + 1, z, x, top - 1, z, 'pale_oak_fence')
            elif not (z == vf and abs(x - gx) <= 1): c.set(x, F + 1, z, 'pale_oak_fence')
            c.set(x, top, z, S('stripped_pale_oak_log', axis='x'))
    for z in range(vb, vf + 1):
        for x in (x0, x1):
            if z in pz: c.fill(x, F + 1, z, x, top - 1, z, 'pale_oak_fence')
            elif z not in (vb, vf): c.set(x, F + 1, z, 'pale_oak_fence')
            if z not in (vb, vf): c.set(x, top, z, S('stripped_pale_oak_log', axis='z'))
    flight(c.frame(gx - 1, 0, vf + F + 1), F, 3, 'spruce', 'pale_oak'); c.fill(gx - 1, F + 1, vf, gx + 1, F + 2, vf, AIR)
    n = max(1, (a1 - a0 - 2) // 4); it = ['M'] * (n + 1); it[(n + 1) // 2] = 'P'
    for k, x in zip(it, spread(a1 - a0 + 1, [2] * len(it))): (door(c.frame(a0 + x, F + 1, zf), 2, 3, h.k, 'glass', hood=None, step=False) if k == 'P' else window_screen(c.frame(a0 + x, F + 2, zf), 2, 2, h.k, sill=False))
    for sd, u in (('w', a0), ('e', a1)): window_screen(face(c, u, F + 2, (zf + zb) // 2 + (-1 if sd == 'w' else 1), sd), 2, 2, h.k, sill=False)
    m = (a0 + a1) // 2 + 1; h.part(m, zb + 1, m, zf - 1, [(m, zf - 2)], kind='clapboard'); q = (zf + zb) // 2; h.part(m + 1, q, a1 - 1, q, [(a1 - 1, q)], kind='clapboard'); door(face(c, a0 + 3, F + 1, zb, 'n'), 1, 3, h.k, 'flat', hood=None, step=False)
    window_screen(face(c, a1 - 1, F + 2, zb, 'n'), 2, 2, h.k, sill=False)
    roof(c, [(x0 - 1, vb - 1, x1 + 1, vf + 1)], top + 1, 'zinc', .5, ridge=None, wear=.15, eave=None); c.fill(a0 + 1, top, zb + 1, a1 - 1, top, zf - 1, 'pale_oak_planks')
    for x in ((a0 + m) // 2, (m + a1) // 2): c.set(x, top - 1, (zf + q) // 2, S('lantern', hanging=True))
    c.set((m + a1) // 2, top - 1, (zb + q) // 2, S('lantern', hanging=True)); c.set(gx, top, zf + 1, S('stripped_pale_oak_log', axis='z')); c.set(gx, top - 1, zf + 1, S('lantern', hanging=True))
    h.room('sala', a0 + 1, zb + 1, m - 1, zf - 1); h.room('alcoba', m + 1, q + 1, a1 - 1, zf - 1); h.room('alcoba', m + 1, zb + 1, a1 - 1, q - 1); h.room('corredor', x0 + 1, vf - 1, x1 - 1, vf - 1)
    fence(c, [(h.x0, 0), (h.x1, 0)], 'blanca', 0, gaps=[(gx - 1, 0), (gx, 0), (gx + 1, 0)]); road(c, [(gx, 1), (gx, vf + F + 1)], 3, 'grava', 0)
    for x in range(h.x0 + 1, h.x1):
        if abs(x - gx) > 2 and r.random() < .5: c.set(x, 1, -1, S(['flowering_azalea_leaves', 'azalea_leaves'][int(r.integers(2))], persistent=True))


def _corredor(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0, h.x1; b = -max(9, min(12, h.D - 5)); L = h.W - 1
    c.clear(x0, 1, b, x1, 12, 0); h.shell(x0, b, x1, -3, 'cal', 'ladrillo', plinth=2); c.fill(x0, 1, -2, x1, F, 0, 'cobblestone')
    n = max(3, (h.W - 2) // 4); it = [['v', 'R', 'p'][i % 3] if h.W < 14 else ['R', 'P'][i % 2] for i in range(n)]; it[n // 2] = 'P'; ops = h.openings(-3, it, 'flat', reja='wood')
    c.replace(x0, F, -2, x1, F, -2, ['stone_brick_stairs', 'mud_brick_stairs'], 'bricks')
    corridor(c.frame(x0, F, -3), L, 3, H, h.k, 4 if L % 4 == 0 else 3, 'fence', .6, gaps=[x - x0 for k, x in ops if k in 'Pp'][:1] or [L // 2], posts=['fino', 'square', 'column'][int(r.integers(3))])
    for k, x in ops:
        if k in 'Pp': c.fill(x, F, 1, x + (k == 'P'), F, 1, S('stone_brick_stairs', facing='north')); [c.set(x + i, F + 1, 0, AIR) for i in range(2) if c.name(x + i, F + 1, 0).startswith(('spruce_fence', 'potted')) and c.is_air(x + i, F + 3, 0)]; break
    m = x0 + h.W // 2 + (1 if r.random() < .5 else -2); h.part(m, b + 1, m, -4, [(m, -5)]); q = b // 2 - 1
    lo, hi = (x0 + 1, m - 1) if m - x0 < x1 - m else (m + 1, x1 - 1); o = (m + 1, x1 - 1) if lo == x0 + 1 else (x0 + 1, m - 1)
    if b <= -10: h.part(o[0], q - 1, o[1], q - 1, [((o[0] + o[1]) // 2, q - 1)]); h.room('comedor', o[0], b + 1, o[1], q - 2); h.room('sala', o[0], q, o[1], -4); h.beams(o[0], q, o[1], -4, F + H, 'x', 3); h.beams(o[0], b + 1, o[1], q - 2, F + H, 'x', 3)
    else: h.room('sala', o[0], b + 1, o[1], -4); h.beams(o[0], b + 1, o[1], -4, F + H, 'x', 3)
    h.room('alcoba', lo, b + 1, hi, -4); h.beams(lo, b + 1, hi, -4, F + H, 'x', 3); h.room('corredor', x0 + 1, -1, x1 - 1, -1)
    old = r.random() < .5; ro = roof(c, [(x0, b - 1, x1, 1)], F + H + 1, 'teja_vieja' if old else 'teja', .5, gables='we', eave='spruce'); h.close(ro, 'w', x0, b, -3, F + H + 1); h.close(ro, 'e', x1, b, -3, F + H + 1)
    door(face(c, o[0] + 1, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None); window_shutters(face(c, (lo + hi) // 2, F + 2, b, 'n'), 1, 2, h.k)
    h.yard(x0, h.zb, x1, b - 1, 'tapia' if old else 'estacas'); h.D + b > 6 and _lean_kitchen(h, hi - 5 if hi == x1 - 1 else x0 + 1, b - 1, 5)


def _gablete(h):
    c, F, r, s = h.c, h.F, h.r, h.s; W = h.W if h.W % 2 else h.W - 1; x0, x1 = h.x0, h.x0 + W - 1; b = -max(10, min(14, h.D - 5)); H = h.H = 4; m = (x0 + x1) // 2
    h.shell(x0 + 1, b, x1 - 1, -3, 'clapboard', 'tablas', frieze=None); P = FAM['pale_oak']; T = s.trim
    c.fill(x0 + 1, F, -2, x1 - 1, F, 0, 'spruce_planks'); c.fill(x0 + 1, 1, -2, x1 - 1, F - 1, 0, 'cobblestone') if F > 1 else None
    # porch
    for x in sorted({x0 + 1, m - 2, m + 2, x1 - 1}): c.fill(x, F + 1, 0, x, F + 3, 0, P.f)
    for x in range(x0 + 1, x1):
        if x not in (x0 + 1, m - 2, m + 2, x1 - 1): c.set(x, F + 3, 0, S('pale_oak_trapdoor', facing='south', half='top')); abs(x - m) > 1 and c.set(x, F + 1, 0, P.f)
    c.fill(x0 + 1, F + 4, 0, x1 - 1, F + 4, 0, S(P.strip, axis='x')); roof(c, [(x0, -2, x1, 1)], F + 5, 'zinc_rojo', .25, lean='n', ridge=None); c.fill(m - 1, F, 1, m + 1, F, 1, S('spruce_stairs', facing='north'))
    y = F + H + 1; it = ['V', 'P', 'V'] if W > 9 else ['v', 'P', 'v']; h.openings(-3, it, 'lattice', lo=x0 + 1, hi=x1 - 1, frame=False); c.replace(x0, F, -2, x1, F, -2, ['stone_brick_stairs', 'mud_brick_stairs'], 'spruce_planks')
    c.fill(x0 + 1, y, b, x1 - 1, y, -3, 'spruce_planks'); wall(c, x0 + 1, b, x0 + 1, -3, y + 1, 1, 'clapboard', h.k, .1, 'w', plinth=0); wall(c, x1 - 1, b, x1 - 1, -3, y + 1, 1, 'clapboard', h.k, .1, 'e', plinth=0)
    ro = roof(c, [(x0, b - 1, x1, -2)], y + 1, 'zinc_rojo' if r.random() < .6 else 'zinc', 1, gables='ns', ridge=None)
    for sd, z in (('s', -3), ('n', b)): h.close(ro, sd, z, x0 + 1, x1 - 1, y + 1, 'clapboard')
    # fretwork under the gable edge, finial, attic window with a small balcony
    for x in range(x0 + 1, x1):
        t = ro.at(x, -2); c.is_air(x, t - 1, -2) and x != m and c.set(x, t - 1, -2, S(P.st, facing='west' if x < m else 'east', half='top'))
    c.fill(m, ro.top - 2, -2, m, ro.top - 1, -2, P.f); c.set(m, ro.top + 1, -2, P.f)
    if W >= 9: window_round(c.frame(m - 1, y + 1, -3), h.k)
    window_shutters(face(c, m, y + 2, b, 'n'), 1, 1, h.k)
    q = (b - 3) // 2; h.part(x0 + 2, q, x1 - 2, q, [(m, q)], kind='clapboard')
    for z in ((q - 3) // 2, (q + b) // 2): c.set(m, y - 1, z, S('lantern', hanging=True))
    for i in range(1, H + 1): c.set(x1 - 2, F + i, b + 1, S('ladder', facing='south'))
    c.set(x1 - 2, y, b + 1, S('spruce_trapdoor', facing='west', half='top', open=True)); c.set(m, y + 1, (b - 3) // 2, 'lantern')
    h.room('sala', x0 + 2, q + 1, x1 - 2, -4); h.room('alcoba', x0 + 2, b + 1, x1 - 2, q - 1); h.room('desvan', x0 + 3, b + 1, x1 - 3, -4, y, 3); h.room('corredor', x0 + 2, -1, x1 - 2, -1)
    for sd, u in (('w', x0 + 1), ('e', x1 - 1)): window_shutters(face(c, u, F + 2, (q - 3) // 2, sd), 1, 2, h.k, flowers='poppy'); window_shutters(face(c, u, F + 2, (q + b) // 2, sd), 1, 2, h.k)
    door(face(c, x0 + 3, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None, step=True)
    h.yard(h.x0, h.zb, h.x1, b - 1, 'blanca')


def _portal(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; W = (h.W - 1) // 4 * 4 + 1; x0 = -(W // 2); x1 = x0 + W - 1; h.x0, h.x1 = x0, x1; b = -max(11, min(13, h.D - 4)); G = F + H + 1
    h.shell(x0, b, x1, -4, 'cal', 'ladrillo', plinth=2); c.clear(x0, F + 1, -3, x1, G + 5, 0); c.fill(x0, 1, -3, x1, F, 0, 'cobblestone'); floor(c, x0, -3, x1, 0, F, 'cemento'); arcade(c.frame(x0, F + 1, 0), (W - 1) // 4, 3, H, h.k)
    for x in (x0, x1): arcade(face(c, x, F + 1, 0 if x == x1 else -4, 'e' if x == x1 else 'w'), 1, 3, H, h.k)
    c.fill(x0, G, -4, x1, G, 0, 'spruce_planks'); n = (W - 1) // 4; h.openings(-4, ['P' if i % 2 == n // 2 % 2 else 'R' for i in range(n)], 'glass'); c.replace(x0, F, -3, x1, F, -3, ['stone_brick_stairs', 'mud_brick_stairs'], 'polished_andesite')
    for i in range(n): c.fill(x0 + 1 + i * 4, F, 1, x0 + 3 + i * 4, F, 1, S('stone_brick_stairs', facing='north'))
    h.shell(x0, b, x1, 0, 'cal', 'tablas', y=G, H=4); f = c.frame(x0, G, 0); _cornice(f, 0, W - 1, 0, s.trim, cap=False)
    for i in range(n):
        x = x0 + 1 + i * 4
        if i % 2 == 0: door(c.frame(x + 1, G + 1, 0), 1, 3, h.k, 'lattice', step=False); c.fill(x, G, 1, x + 2, G, 1, S(s.wood.sl, type='top')) ; c.fill(x, G + 1, 1, x + 2, G + 1, 1, s.wood.f)
        else: window_shutters(c.frame(x + 1, G + 2, 0), 1, 2, h.k)
    ro = roof(c, [(x0 - (h.W > W), b - 1, x1 + (h.W > W + 1), 1)], G + 5, 'teja', .5, gables='' if h.W > W + 1 else 'we', eave='cornice:quartz' if s.trim.name == 'quartz' else 'cornice:sandstone')
    if h.W <= W + 1: h.close(ro, 'w', x0, b, 0, G + 5); h.close(ro, 'e', x1, b, 0, G + 5)
    m = x0 + (W - 1) // 4 * 2 if n > 2 else x0 + 4; h.part(m, b + 1, m, -5, [(m, -6)]); h.part(m, b + 1, m, -1, [(m, -3)], y=G, H=4); q = (b - 2) // 2; h.part(m + 1, q, x1 - 1, q, [(m + 2, q)], y=G, H=4)
    a = x0 + 1; rise = G - F
    for i in range(1, rise + 1): z = -5 - i; c.set(a, F + i, z, S('spruce_stairs', facing='north')) if z > b else None; c.clear(a, F + i + 1, z, a, G, z) if z > b else None; i > 1 and z > b and c.fill(a, F + 1, z, a, F + i - 1, z, 'spruce_planks')
    c.fill(a + 1, G + 1, -4 - rise, a + 1, G + 1, -6, 'spruce_fence')
    h.beams(x0 + 2, b + 1, m - 1, -5, F + H, 'x', 3); h.beams(m + 1, b + 1, x1 - 1, -5, F + H, 'x', 3); h.beams(x0 + 1, b + 1, m - 1, -1, G + 4, 'x', 4); h.beams(m + 1, b + 1, x1 - 1, q - 1, G + 4, 'x', 3); h.beams(m + 1, q + 1, x1 - 1, -1, G + 4, 'x', 3)
    for i in range(0, n, 2): c.set(x0 + 2 + i * 4, G - 1, -2, S('lantern', hanging=True))
    h.room('tienda', m + 1, b + 1, x1 - 1, -5); h.room('sala', x0 + 2, b + 1, m - 1, -5); h.room('sala', x0 + 2, b + 1, m - 1, -1, G, 4); h.room('alcoba', m + 1, q + 1, x1 - 1, -1, G, 4); h.room('alcoba', m + 1, b + 1, x1 - 1, q - 1, G, 4); h.room('corredor', x0 + 1, -2, x1 - 1, -2)
    door(face(c, x1 - 2, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None); window_shutters(face(c, x1 - 3, G + 2, b, 'n'), 1, 2, h.k); window_shutters(face(c, m - 2, G + 2, b, 'n'), 1, 2, h.k); h.yard(x0, h.zb, x1, b - 1, 'tapia'); h.D + b > 6 and _lean_kitchen(h, m, b - 1, 5, 4, 'teja_vieja')


def _turca(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0, h.x1; b = -max(9, min(12, h.D - 3)); G = F + H + 1; T = s.trim
    h.shell(x0, b, x1, 0, 'cal', 'cemento_rojo', plinth=1); shopfront(c.frame(x0 + 2, F + 1, 0), h.W - 4, 3, h.k); c.fill(x1 - 3, F, 1, x1 - 2, F, 1, S('stone_brick_stairs', facing='north'))
    h.shell(x0, b, x1, 0, 'cal', 'tablas', y=G, H=4); f = c.frame(x0, G, 0); _cornice(f, 0, h.W - 1, 0, T, cap=False); awning(c.frame(x0 + 1, F - 1, 0), h.W - 2, 2, h.k, 4, 1.0, posts=False)
    n = max(2, (h.W - 1) // 4); xs = [x0 + p for p in spread(h.W, [2 if h.W > 8 else 1] * n)]
    for i, x in enumerate(xs): w = 2 if h.W > 8 else 1; window_arch(c.frame(x, G + 1, 0), w, 3, h.k, 'round' if w == 2 else 'gothic', pane='light_blue_stained_glass_pane') if i != n // 2 or w == 1 else (door(c.frame(x, G + 1, 0), w, 3, h.k, 'arch', step=False), c.fill(x - 1, G, 1, x + w, G, 1, S(T.sl, type='top')), c.fill(x - 1, G + 1, 1, x + w, G + 1, 1, 'iron_bars'))
    y = G + 5; c.fill(x0, y, b, x1, y, 0, T.b); floor(c, x0 + 1, b + 1, x1 - 1, -1, y, 'azotea'); c.fill(x0, y, 1, x1, y, 1, S(T.st, facing='north', half='top')); parapet(c, x0, b, x1, 0, y + 1, h.k, ['stepped', 'solid'][int(r.integers(2))], 4, False)
    m = max(b + 4, -6); h.part(x0 + 1, m, x1 - 1, m, [(x0 + 2, m)]); rise = G - F                # stairs at the back
    for i in range(1, rise + 1): x = x1 - 1 - i; c.set(x, F + i, b + 1, S('spruce_stairs', facing='west')) if x > x0 else None; i > 1 and x > x0 and c.fill(x, F + 1, b + 1, x, F + i - 1, b + 1, 'spruce_planks'); x > x0 and c.clear(x, F + i + 1, b + 1, x, G, b + 1)
    q = (b - 1) // 2 + 1; h.part(x0 + 1, q, x1 - 1, q, [(x1 - 2, q)], y=G, H=4)
    h.beams(x0 + 1, m + 1, x1 - 1, -1, F + H, 'z', 3); h.beams(x0 + 1, b + 2, x1 - 1, m - 1, F + H, 'z', 4); h.beams(x0 + 1, q + 1, x1 - 1, -1, G + 4, 'z', 3); h.beams(x0 + 1, b + 2, x1 - 1, q - 1, G + 4, 'z', 4)
    h.room('tienda', x0 + 1, m + 1, x1 - 1, -2); h.room('deposito', x0 + 1, b + 2, x1 - 1, m - 1); h.room('sala', x0 + 1, q + 1, x1 - 1, -1, G, 4); h.room('alcoba', x0 + 1, b + 3, x1 - 1, q - 1, G, 4)
    door(face(c, x0 + 1, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None); window_shutters(face(c, x1 - 2, G + 2, b, 'n'), 1, 2, h.k); h.yard(x0, h.zb, x1, b - 1, 'tapia')


def _bodega(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; W = h.W if h.W % 2 else h.W - 1; x0, x1 = h.x0, h.x0 + W - 1; b = -max(12, min(20, h.D - 3)); m = (x0 + x1) // 2; H = h.H = 5
    h.shell(x0 + 1, b, x1 - 1, -1, 'brick', 'cocina' if F else 'tierra'); y = F + H + 1; f = c.frame(0, 0, -1)
    for x in (x0 + 1, m - 3, m + 3, x1 - 1): c.fill(x, 1, 0, x, F + H, 0, 'bricks'); c.set(x, 1, 0, 'stone_bricks'); c.set(x, F + H, 0, 'smooth_sandstone')
    c.fill(x0 + 1, y, 0, x1 - 1, y, 0, S('brick_stairs', facing='north', half='top')); ro = roof(c, [(x0, b - 1, x1, -1)], y, 'zinc_rojo' if r.random() < .5 else 'zinc', .5, gables='ns', ridge=None, wear=.5)
    h.close(ro, 'n', b, x0 + 1, x1 - 1, y, 'brick')
    # stepped brick gable standing in front of the roof
    for x in range(x0 + 1, x1): t = y + max(0, (W // 2 - 1 - abs(x - m)) // 2) + 1; c.fill(x, y, -1, x, t, -1, 'bricks'); c.set(x, t + 1, -1, S('smooth_sandstone_slab'))
    window_round(c.frame(m - 1, y - 0, -1), 'cal_tierra', 'iron_bars'); zaguan(c.frame(m - 1, F + 1, -1), 3, 4, h.k, open=True, depth=1); c.fill(m - 1, F, 0, m + 1, F, 0, S('stone_brick_stairs', facing='north')) if F else None
    for x in ([m - 5] if m - 5 > x0 + 2 else []) + ([m + 5] if m + 5 < x1 - 2 else []): window_arch(c.frame(x, F + 2, -1), 1, 3, 'cal_tierra', 'gothic', grille=True)
    for z in range(-5, b, -4):
        for x in (x0 + 1, x1 - 1): window_arch(face(c, x, F + 3, z, 'w' if x < 0 else 'e'), 1, 2, 'cal_tierra', 'gothic', grille=True)
        for x in (m - 3, m + 3): c.fill(x, F + 1, z, x, (ro.at(x, z) or y) - 1, z, 'spruce_fence'); c.fill(x0 + 2, F + H, z, x1 - 2, F + H, z, S('stripped_spruce_log', axis='x'))
        c.set(m, F + H - 1, z, S('lantern', hanging=True))
    h.room('deposito', x0 + 2, b + 1, x1 - 2, -2, None, H); door(face(c, m, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None, step=F > 0); h.D + b > 3 and h.yard(h.x0, h.zb, h.x1, b - 1, 'estacas')


def _mirador(h):
    c, F, H, r, s = h.c, h.F, h.H, h.r, h.s; x0, x1 = h.x0, h.x1; b = -max(9, min(12, h.D - 5)); G = F + H + 1; left = r.random() < .5; t0, t1 = (x0, x0 + 5) if left else (x1 - 5, x1); a0, a1 = (t1, x1) if left else (x0, t0)
    h.shell(x0, b, x1, -1, 'cal', 'ladrillo', plinth=2); h.shell(t0, -6, t1, 0, 'cal', 'ladrillo', plinth=2)
    k = max(1, (a1 - a0 - 1) // 4); it = ['R'] * k; it[k // 2] = 'P'; h.openings(-1, it, lo=a0 + (1 if left else 0), hi=a1 - (0 if left else 1), reja='lattice'); window_reja(c.frame(t0 + 2, F + 1, 0), 2, 3, h.k, 'iron', base='block')
    # tower: open look-out with arches on four sides
    h.shell(t0, -6, t1, 0, 'cal', 'cemento', y=G, H=5, plinth=0); 
    for sd, x, z in (('s', t0 + 1, 0), ('n', t1 - 1, -6), ('w', t0, -5), ('e', t1, -1)):
        n = 4 if sd in 'sn' else 5; f = face(c, x, G + 1, z, sd); f.clear(0, 1, 0, n - 1, 3, 0); f.fill(0, 0, 0, n - 1, 0, 0, s.trim.f or 'pale_oak_fence')
        if n == 5: f.fill(2, 0, 0, 2, 3, 0, s.trim.b); _arch_top(f, 2, 3, s.trim); _arch_top(f.frame(3, 0, 0), 2, 3, s.trim)
        else: _arch_top(f, 4, 3, s.trim)
        _cornice(f, -1, n, -1, s.trim, cap=False)
    A = [(a0 + (1 if left else 0), b - 1, a1 - (0 if left else 1), 0)] + [(t0, b - 1, t1, -7)]
    ro = roof(c, A, F + H + 1, 'teja', .5, gables='we', eave='spruce'); h.close(ro, 'w', x0, b, -7 if left else -1, F + H + 1); h.close(ro, 'e', x1, b, -1 if left else -7, F + H + 1)
    c.fill(t0, F + H + 1, -6, t1, F + H + 1, 0, 'spruce_planks'); floor(c, t0 + 1, -5, t1 - 1, -1, G, 'cemento')
    roof(c, [(t0 - 1, -7, t1 + 1, 1)], G + 6, 'teja', .5, eave='cornice:quartz' if s.trim.name == 'quartz' else 'cornice:sandstone'); c.set((t0 + t1) // 2, G + 6, -3, S('stripped_spruce_log', axis='x')); c.fill(t0 + 1, G + 6, -3, t1 - 1, G + 6, -3, S('stripped_spruce_log', axis='x')); c.set((t0 + t1) // 2, G + 5, -3, S('lantern', hanging=True))
    tx = t1 if left else t0; h.part(tx, b + 1, tx, -1, [(tx, -3)]); 
    lx = t0 + 1 if left else t1 - 1
    for y in range(F + 1, G + 1): c.set(lx, y, -5, S('ladder', facing='south'))
    h.part(t0 + 1, -6, t1 - 1, -6, [((t0 + t1) // 2, -6)]); m = (a0 + a1) // 2 + 1; h.part(m, b + 1, m, -2, [(m, -4)]) if a1 - a0 > 9 else None
    A0, A1 = a0 + 1, a1 - 1
    if a1 - a0 > 9: h.room('sala', A0, b + 1, m - 1, -2); h.room('alcoba', m + 1, b + 1, A1, -2); h.beams(A0, b + 1, m - 1, -2, F + H, 'x', 3); h.beams(m + 1, b + 1, A1, -2, F + H, 'x', 3)
    else: h.room('sala', A0, b + 1, A1, -2); h.beams(A0, b + 1, A1, -2, F + H, 'x', 3)
    h.room('estudio', t0 + 1, -4, t1 - 1, -1); h.room('alcoba', t0 + 1, b + 1, t1 - 1, -7); h.room('mirador', t0 + 1, -4, t1 - 1, -1, G, 5); c.set((t0 + t1) // 2, F + H, -3, S('lantern', hanging=True)); h.beams(t0 + 1, b + 1, t1 - 1, -7, F + H, 'z', 3)
    door(face(c, (a0 + a1) // 2 - 1, F + 1, b, 'n'), 1, 3, h.k, 'flat', hood=None); window_shutters(face(c, t0 + 3, F + 2, b, 'n'), 1, 2, h.k); h.yard(x0, h.zb, x1, b - 1, 'tapia'); h.D + b > 6 and _lean_kitchen(h, a0 + 1 if left else x0 + 1, b - 1, 5, 4, 'teja_vieja')


def _barraca(h):
    c, r = h.c, h.r; x0, x1 = h.x0, h.x1; n = (h.W - 1) // 4; x1 = h.x1 = x0 + n * 4; F = h.F = 4; H = h.H = 3; zf, zb = -3, -8
    for x in range(x0, x1 + 1, 4):
        for z in (0, zf, zb): c.set(x, 1, z, 'cobblestone_wall'); c.fill(x, 2, z, x, F - 1, z, 'spruce_fence')
    c.fill(x0, F, zb, x1, F, 0, S('spruce_slab', type='top')); c.fill(x0, F, zb, x1, F, zf, 'spruce_planks'); c.clear(x0, F + 1, zb, x1, F + 8, 0)
    for sd, q in zip('snwe', ((x0, zf, x1, zf), (x0, zb, x1, zb), (x0, zb, x0, zf), (x1, zb, x1, zf))): wall(c, *q, F + 1, H, 'clapboard', 'gris', .1, sd, plinth=0)
    for x in (x0, x1):
        for z in (zf, zb): c.fill(x, F + 1, z, x, F + H, z, 'stripped_spruce_log')
    for i in range(n):
        a = x0 + i * 4; i and wall(c, a, zb + 1, a, zf - 1, F + 1, H, 'clapboard', 'gris', .1, 'e', plinth=0); door(c.frame(a + 1 + i % 2, F + 1, zf), 1, 3, 'gris', 'lattice', hood=None, step=False, frame=False, open=r.random() < .3)
        window_shutters(face(c, a + 2, F + 2, zb, 'n'), 1, 1, 'gris', [True, 'half', False][int(r.integers(3))], sill=None, hood=False); c.set(a + 2, F + H, -6, S('lantern', hanging=True)) if i % 2 == 0 else c.set(a + 2, F + 1, zb + 1, 'lantern')
        c.fill(a + 1, F + H + 1, -6, a + 3, F + H + 1, -6, S('stripped_spruce_log', axis='x'))
        h.room('alcoba', a + 1, zb + 1, a + 3, zf - 1, F, H)
        c.set(a, F + 1, 0, 'spruce_fence'); c.fill(a, F + 2, 0, a, F + H, 0, 'spruce_fence'); c.fill(a + 1, F + 1, 0, a + 3, F + 1, 0, 'spruce_fence')
    c.fill(x1, F + 1, 0, x1, F + H, 0, 'spruce_fence')
    roof(c, [(x0 - 1, zb - 1, x1 + 1, 1)], F + H + 1, 'zinc', .5, gables='', ridge=None, wear=.55); sx = x0 + 1
    # stairs along the front, inside the gallery line
    for i in range(1, F + 1): x = x0 + 1 + i; c.clear(x, F, -1, x, F, -1); c.set(x, i, -1, S('spruce_stairs', facing='east')); c.set(x, F + 1, 0, 'spruce_fence')
    c.fill(x0 + 1, F, -1, x0 + 2, F, -1, AIR); c.fill(sx, F + 1, 0, sx + 1, F + 1, 0, 'spruce_fence'); c.fill(x0 + 1, F + 1, -2, x0 + 4, F + 1, -2, 'spruce_fence')
    for x in range(x0 + 2, x1 - 1, 4):                       # washing on the gallery
        if r.random() < .7:
            for k in range(2): c.block_display(x + .6 + k * 1.1, F + 1.75, .98, ['white_wool', 'light_blue_wool', 'light_gray_wool', 'pink_wool'][int(r.integers(4))], (.9, .75 + .3 * k, .03), extra=_OUT % 1)
    h.room('deposito', x0 + 1, zb + 1, x1 - 1, -2, 0, 3); h.D > 13 and h.yard(x0, h.zb, x1, zb - 2, 'estacas')


def _tiendas(h):
    c, F, H, r = h.c, h.F, h.H, h.r; x0 = h.x0; n = max(2, (h.W - 1) // 5); x1 = h.x1 = x0 + n * 5; b = -max(10, min(13, h.D - 3)); y = F + H + 1; P = h.s.shutter if h.s.shutter.f else FAM['mangrove']
    cols = [k for k in ('ocre', 'verdemar', 'rosa', 'cal_anil', 'coral', 'turquesa', 'crema') if k != h.k]; cols = [h.k] + [cols[int(i)] for i in r.permutation(len(cols))]
    c.clear(x0, 1, b, x1, 12, 0); c.fill(x0, 0, b, x1, 0, 0, 'cobblestone'); c.fill(x0, 1, b, x1, F, 0, 'stone_bricks'); floor(c, x0, b, x1, -4, F, 'tablas'); floor(c, x0, -3, x1, 0, F, 'cocina')
    for i in range(n):
        a = x0 + i * 5; k = cols[i % len(cols)]; e = a + 5; wall(c, a, -4, e, -4, F, H + 1, 'clapboard', k, h.wear, 's', plinth=2); wall(c, a, b, e, b, F, H + 1, 'clapboard', k, h.wear, 'n', plinth=2); wall(c, a, b + 1, a, -5, F, H + 1, 'clapboard', k, .1, 'e' if i else 'w', plinth=2)
        door(c.frame(a + 1 + (i % 2) * 2, F + 1, -4), 2, 3, k, 'lattice', hood=None, step=False, frame=False, open=r.random() < .6); f = c.frame(a + (3 if i % 2 == 0 else 1) + (i % 2 == 0), F + 2, -4); window_shutters(f, 1, 2, k, sill='slab', hood=False)
        if i % 2 == 0: door(face(c, a + 2, F + 1, b, 'n'), 1, 3, k, 'flat', hood=None, frame=False)
        else: window_shutters(face(c, a + 3, F + 2, b, 'n'), 1, 2, k, sill=None, hood=False); h.idoor(a, b + 2, False)
        h.beams(a + 1, b + 1, e - 1, -5, F + H, 'x', 3); h.room('tienda', a + 1, b + 1, e - 1, -5, doors=[(a, b + 2)])
        c.fill(a, F + 1, 0, a, F + 3, 0, P.f); c.set(a, F, 0, 'stone_bricks')
        for z, u in ((-2, a + 2),): c.fill(u, F + 4, z, u, F + 4, z, S('stripped_spruce_log', axis='x')); c.set(u, F + 3, z, S('lantern', hanging=True))
        sc = scheme(k).cloth; [c.block_display(a + 1.1 + q * .95, F + 2.75, .5, sc[q % 2] + '_wool', (.93, .9 + .12 * (q % 2), .04), extra=_OUT % 1.4) for q in range(5)] if r.random() < .5 else None
    wall(c, x1, b + 1, x1, -5, F, H + 1, 'clapboard', cols[(n - 1) % len(cols)], .1, 'e', plinth=2); c.fill(x1, F + 1, 0, x1, F + 3, 0, P.f); c.fill(x0, F + 4, 0, x1, F + 4, 0, S(P.strip, axis='x'))
    for i in range(n): c.fill(x0 + i * 5 + 1 + (i % 2) * 2, F, 1, x0 + i * 5 + 2 + (i % 2) * 2, F, 1, S('stone_brick_stairs', facing='north'))
    ro = roof(c, [(x0, b - 1, x1, 1)], y, ['zinc_rojo', 'zinc_amarillo', 'zinc_pintado'][int(r.integers(3))], 1, gables='we', ridge=None, skirt=5)
    h.close(ro, 'w', x0, b, -4, y, 'clapboard'); h.close(ro, 'e', x1, b, -4, y, 'clapboard'); h.room('corredor', x0 + 1, -3, x1 - 1, -1); h.yard(x0, h.zb, x1, b - 1, 'estacas')


# style: (builder, least width, least depth, floor level, clear room height, storeys)
HOUSES = {
    'bahareque': (_bahareque, 10, 11, 0, 4, 1), 'patio': (_patio, 14, 18, 1, 4, 1), 'corredor': (_corredor, 10, 13, 1, 4, 1), 'esquina': (_esquina, 10, 11, 1, 4, 1), 'balcon': (_balcon, 11, 10, 1, 4, 2), 'republicana': (_republicana, 13, 11, 1, 5, 1),
    'compania': (_compania, 14, 16, 2, 4, 1), 'gablete': (_gablete, 9, 13, 1, 4, 1), 'portal': (_portal, 13, 14, 1, 4, 2), 'turca': (_turca, 9, 12, 1, 4, 2), 'bodega': (_bodega, 11, 14, 1, 5, 1), 'mirador': (_mirador, 13, 12, 1, 4, 2),
    'barraca': (_barraca, 17, 10, 4, 3, 2), 'tiendas': (_tiendas, 11, 13, 1, 4, 1),
}


def house(c, width, depth, storeys=1, style='patio', sch='cal_verde', rng=None, wear=.3, furnish=None):
    """A complete house on its lot: street front, rooms with doors and lamps, back kitchen, yard with fence.
    Origin: ground block in the middle of the street front; the front wall stands on z=0 (or just behind a porch), the lot runs back to z=-(depth-1) and from x=-(width//2) to -(width//2)+width-1.
    Steps, awnings, balconies and eaves reach out to z=1 (balcon, turca: z=2).  y=0 is the ground surface; the plot must be level.
    style   'bahareque' founders' hut of cane and mud under palm, stake fence, separate kitchen hut
            'patio'     whitewashed colonial house round a garden patio, passage from the street, corridor with flower pots, kitchen wing
            'corredor'  deep tiled porch along the street with posts and railing
            'esquina'   timber corner shop with a cut-off corner door (corner at +x), hipped zinc roof
            'balcon'    two storeys, long wooden balcony with its own tiled roof
            'republicana' tall plaster front with pilasters, arched openings and a parapet, flat roof, central hall
            'compania'  white bungalow on stilts, verandah all round, wire screens, lawn and picket fence
            'gablete'   gingerbread timber house, steep zinc gable to the street, porch, attic with a round window
            'portal'    two storeys over an arcade, small balconies
            'turca'     narrow shop-house of the Street of the Turks: open shop, cloth awning, arched windows, flat roof
            'bodega'    brick warehouse with a stepped gable
            'mirador'   tiled house with a square look-out tower open on four sides
            'barraca'   workers' barrack of bare grey boards: rooms in a row over an open hammock floor, gallery with washing
            'tiendas'   row of small board shops, each its own colour, under one zinc roof that breaks over a shared porch
    Least sizes are in HOUSES.  storeys is given by the style and only kept for reading.  sch: key of SCHEMES.  wear 0..1.
    furnish(c, room, rng) is called for every room when given.  room: dict(kind, x0, z0, x1, z1 (free cells inside the walls), y (floor block: stand on y+1), h (clear height), doors [(x, z)])
    kinds: sala, alcoba, cocina, comedor, tienda, deposito, zaguan, corredor, patio, desvan, estudio, mirador.   Returns the list of rooms."""
    fn, mw, md, F, H, _ = HOUSES[style]; r = rng if rng is not None else c.w.rng
    h = _H(c, max(width, mw), max(depth, md), F, H, sch, wear, r); fn(h)
    if furnish:
        for q in h.rooms: furnish(c, q, r)
    return h.rooms
