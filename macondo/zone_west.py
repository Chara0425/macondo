"""West quarter of Macondo, afternoon to golden hour: hotel, alley of dream readers with the bookshop, Catarino's store at the end of
its side street, treasury, school turned barracks, workshops, eating house, printing press, West Indian street on stilts, the imaginary house.
All coordinates are world coordinates (north = -z).  G = ground surface block; houses have their floor block at G or G + 1."""
import math

import numpy as np

from . import arch as A, flora, furn as F, people, props_a as pa, props_b as pb, smooth, west_people, west_props
from .blocks import S

G = 69
SIDE = {'n': 'north', 's': 'south', 'e': 'east', 'w': 'west'}
YAW = {'s': 0, 'w': 90, 'n': 180, 'e': 270}
OUT = {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'w': (-1, 0)}
BAR = A.Scheme(['red_terracotta', 'terracotta'], 'cedro', 'sandstone', 'dark_oak', 'dark_oak', 'dark_oak', boards=['mangrove_planks'], base='dark_oak', cloth=('red', 'yellow'))


# ------------------------------------------------------------------ small tools
def shell(w, x0, z0, x1, z1, y, h, style, sch, wear=.3, sides='nswe', **k):
    """Four outer walls (one block thick) round a box, inside cleared."""
    w.clear(x0 + 1, y, z0 + 1, x1 - 1, y + h - 1, z1 - 1)
    for s, a in (('n', (x0, z0, x1, z0)), ('s', (x0, z1, x1, z1)), ('w', (x0, z0, x0, z1)), ('e', (x1, z0, x1, z1))):
        if s in sides: A.wall(w, *a, y, h, style, sch, wear, s, **k)


def rows(cols, h):
    """Blocks for h rows from (dado, wall, ..., frieze): the second one is repeated."""
    cols = list(cols); return cols[:h] if h <= len(cols) else cols[:1] + [cols[1]] * (h - len(cols) + 1) + cols[2:]


def skin(w, x0, z0, x1, z1, y, cols, h, sides='nswe'):
    """Paint on the inner side: the ring of cells round the free floor x0..x1, z0..z1, row by row."""
    for i, s in enumerate(rows(cols, h)):
        if 'n' in sides: w.fill(x0 - 1, y + i, z0 - 1, x1 + 1, y + i, z0 - 1, s)
        if 's' in sides: w.fill(x0 - 1, y + i, z1 + 1, x1 + 1, y + i, z1 + 1, s)
        if 'w' in sides: w.fill(x0 - 1, y + i, z0 - 1, x0 - 1, y + i, z1 + 1, s)
        if 'e' in sides: w.fill(x1 + 1, y + i, z0 - 1, x1 + 1, y + i, z1 + 1, s)


def deck(w, x0, z0, x1, z1, y, kind):
    """Floor: 'T:star' glazed tiles, 'A:cemento' patterns of arch.floor, a {block: weight} mix or one block."""
    if isinstance(kind, dict): w.mix(x0, y, z0, x1, y, z1, kind)
    elif kind.startswith('T:'): F.tiles(w, x0, z0, x1, z1, y, kind[2:], None)
    elif kind.startswith('A:'): A.floor(w, x0, z0, x1, z1, y, kind[2:])
    else: w.fill(x0, y, z0, x1, y, z1, kind)


def lid(w, x0, z0, x1, z1, y, block, beam=None, axis='x', step=3, off=1):
    """Ceiling at height y with beams (top slabs or logs) hanging below it; roof blocks that are already there stay."""
    w.replace(x0 - 1, y, z0 - 1, x1 + 1, y, z1 + 1, 'air', block)
    if beam:
        b = S(beam, type='top') if beam.endswith('_slab') else S(beam, axis=axis)
        if axis == 'x':
            for z in range(z0 + off, z1 + 1, step): w.fill(x0, y - 1, z, x1, y - 1, z, b)
        else:
            for x in range(x0 + off, x1 + 1, step): w.fill(x, y - 1, z0, x, y - 1, z1, b)


def room(w, x0, z0, x1, z1, y, h, cols, floor, ceil='spruce_planks', beam='dark_oak_slab', axis='x', step=3, off=1, sides='nswe'):
    """A finished empty room: y = first air layer, h clear height."""
    w.clear(x0, y, z0, x1, y + h - 1, z1); skin(w, x0, z0, x1, z1, y, cols, h, sides); deck(w, x0, z0, x1, z1, y - 1, floor)
    if ceil: lid(w, x0, z0, x1, z1, y + h, ceil, beam, axis, step, off)


def face(w, side, line, a, y, W=1):
    """Frame for an opening in a wall that looks `side`: line = its x or z, a = lowest coordinate along the wall."""
    return A.face(w, *{'s': (a, y, line), 'n': (a + W - 1, y, line), 'w': (line, y, a), 'e': (line, y, a + W - 1)}[side], side)


def op(w, side, line, a, y, W, H, fn, back=1, **k):
    """Opening made by one of arch's functions, with `back` more blocks of wall cut away behind it."""
    f = face(w, side, line, a, y, W); fn(f, W, H, **k)
    if back: f.clear(0, 0, -back, W - 1, H - 1, -1)
    return f


def idoor(w, x, y, z, facing, kind='spruce', open=False, hinge='left', top=True, H=3):
    """Inner door with a lattice above."""
    w.fill(x, y, z, x, y + H - 1, z, 'air'); w.door(x, y, z, facing, kind, hinge, open)
    if top and H > 2: w.set(x, y + 2, z, S(A.lattice(kind), facing=facing, open=True))


def word(w, x, y, z, side, text, scale=1., color='#2a1a10', bg=0, d=.02):
    """Painted lettering on a wall plane whose outside is `side`; (x, z) = middle of the text on the plane."""
    dx, dz = OUT[side]; w.text(x + dx * d, y, z + dz * d, text, scale, YAW[side], color=color, background=bg)


def plate(w, x, y, z, side, lines, wood='oak', color='black', glow=False):
    w.sign(x, y, z, lines, facing=SIDE[side], wood=wood, color=color, glow=glow)


def hang(w, x, y, z, side, lines, wood='oak', color='black', glow=False):
    """Shop sign square to the wall, seen by people walking along the street."""
    w.sign(x, y, z, lines, facing=SIDE[side], wood=wood, color=color, hanging=True, glow=glow)


def light(w, x, y, z, n=9):
    if w.name(x, y, z) == 'air': w.set(x, y, z, S('light', level=n))


def lantern(w, x, y, z, chain=0, kind='lantern'):
    """Lantern hanging in cell y - chain from a chain that starts in cell y."""
    for i in range(chain): w.set(x, y - i, z, 'iron_chain[axis=y]')
    w.set(x, y - chain, z, S(kind, hanging=True))


def bx(w, x, y, z, s, size, yaw=0, vr=.5):
    """One block model as a small box: bottom middle at (x, y, z)."""
    F._d(w, x, y, z, s, size, yaw, vr=vr)


def thing(w, x, y, z, item, s=.4, yaw=0, flat=True, vr=.35, comp='{}'): F._i(w, x, y, z, item, s, yaw, flat, comp, vr)


def cat(w, x, y, z, kind='black', yaw=0, sit=True): w.animal(x, y, z, 'cat', yaw, '{variant:"minecraft:%s",Sitting:%db,Silent:1b}' % (kind, sit))


def hen(w, x, y, z, yaw=0, kind='warm'): w.animal(x, y, z, 'chicken', yaw, '{variant:"minecraft:%s",EggLayTime:999999999,Silent:1b}' % kind)


def book(title, author, pages): return title, author, pages


# ------------------------------------------------------------------ ground: streets, pavements, yards
def pave(w, x0, z0, x1, z1, kind, edge=''):
    """Pavement half a block high; edge = sides that get a kerb stone."""
    A.sidewalk(w, x0, z0, x1, z1, G, kind)
    k = 'smooth_stone_slab' if kind != 'tabla' else 'dark_oak_slab'; w.replace(x0, G + 1, z1, x1, G + 1, z1, k, {'cemento': 'stone_slab', 'ladrillo': 'brick_slab', 'tabla': 'spruce_slab'}[kind])
    for s in edge: w.fill(*{'n': (x0, G + 1, z0, x1, G + 1, z0), 's': (x0, G + 1, z1, x1, G + 1, z1), 'w': (x0, G + 1, z0, x0, G + 1, z1), 'e': (x1, G + 1, z0, x1, G + 1, z1)}[s], k)


def tufts(w, x0, z0, x1, z1, n, kinds=('short_grass', 'short_grass', 'fern', 'leaf_litter[segment_amount=2]', 'leaf_litter[segment_amount=4]', 'bush')):
    """Weeds and litter on free soil."""
    for _ in range(n):
        x, z = int(w.rng.integers(x0, x1 + 1)), int(w.rng.integers(z0, z1 + 1)); b = w.name(x, G, z)
        if w.is_air(x, G + 1, z) and w.is_air(x, G + 2, z) and all(w.is_air(x, y, z) or w.name(x, y, z).endswith('leaves') for y in range(G + 3, G + 12)):
            k = kinds[int(w.rng.integers(len(kinds)))]
            if k.startswith('leaf') and b not in ('air', 'water', 'dirt_path'): w.set(x, G + 1, z, k)
            elif b in ('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block'): w.set(x, G + 1, z, k)


def streets(w):
    # yards first: everything between the houses is swept earth with grass left in patches
    A.earth(w, -149, -91, -64, -59, G, .32); A.earth(w, -149, -58, -89, -28, G, .22); A.earth(w, -149, -20, -64, 23, G, .28)
    A.earth(w, -150, 30, -64, 56, G, .38)
    x, z = (a.ravel() for a in np.meshgrid(np.arange(-150, -63), np.arange(56, 75)))                                              # the last yards dissolve into the pasture
    t = A.noise(x, 0 * x, z, 4, 301) - (z - 56) / 26; m = t > .1; w.paint(x[m], 0 * x[m] + G, z[m], {'packed_mud': 3, 'coarse_dirt': 3, 'rooted_dirt': 1}, only=('grass_block', 'dirt'))
    A.road(w, [(-150, -23), (-62, -23)], 5, 'tierra', G, puddles=.12)
    A.road(w, [(-150, 27), (-63, 27)], 7, 'tierra', G, puddles=.22)
    A.road(w, [(-93, -75), (-93, -26)], 5, 'tierra', G, puddles=.1)
    A.road(w, [(-101, -20), (-101, 24)], 5, 'tierra', G)
    A.road(w, [(-90, -62), (-63, -62)], 7, 'tierra', G)
    A.road(w, [(-147, -91), (-147, -57)], 5, 'tierra', G)
    A.road(w, [(-145, -54), (-96, -54)], 3, 'adoquin', G)
    A.road(w, [(-96, 30), (-97, 46), (-94, 60), (-99, 75)], 3, 'senda', G)
    # pavements
    for a, b, k in ((-147, -126, 'cemento'), (-122, -112, 'ladrillo'), (-111, -105, 'tabla'), (-104, -97, 'cemento')): pave(w, a, -27, b, -26, k, 's')
    pave(w, -96, -52, -96, -28, 'cemento', 'e'); pave(w, -90, -58, -90, -28, 'ladrillo', 'w'); pave(w, -89, -58, -89, -28, 'ladrillo')
    pave(w, -88, -27, -62, -26, 'ladrillo', 's')
    for a, b, k in ((-149, -137, 'ladrillo'), (-135, -122, 'cemento'), (-119, -105, 'tabla'), (-96, -64, 'cemento')): pave(w, a, -20, b, -19, k, 'n')
    pave(w, -98, -18, -97, 13, 'cemento', 'w'); pave(w, -104, -18, -104, -4, 'tabla', 'e'); pave(w, -104, 8, -104, 22, 'ladrillo', 'e')
    pave(w, -113, 23, -105, 23, 'ladrillo', 's'); pave(w, -98, 23, -64, 23, 'cemento', 's')
    pave(w, -82, -66, -65, -66, 'ladrillo', 's')
    # alley of the dream readers: cobbles, worn in the middle
    for a in ((-125, -43, -123, -26), (-125, -43, -117, -40), (-119, -52, -117, -43)): _cobbles(w, *a)


def _cobbles(w, x0, z0, x1, z1):
    x, z = (a.ravel() for a in np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))); t = A.noise(x, 0 * x, z, 1.8, 311)
    w.paint(x, 0 * x + G, z, lambda a, b, c: np.where(t > .66, S('andesite'), np.where(t > .5, S('cobblestone'), np.where(t > .36, S('tuff'), np.where(t > .24, S('mossy_cobblestone'), S('packed_mud'))))))


# ------------------------------------------------------------------ hotel
def hotel_shell(w):
    x0, x1, z0, z1 = -147, -126, -52, -28; y = G + 1
    shell(w, x0, z0, x1, z1, y, 5, 'cal', 'ocre', .28); up = A.scheme('ocre').upper(1)
    shell(w, x0, z0, x1, z1, y + 5, 5, 'cal', up, .22, plinth=0)
    w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'bricks')
    w.fill(x0 - 1, y + 5, z1 + 1, x1, y + 5, z1 + 1, S('smooth_sandstone_slab', type='top'))
    w.fill(x0, y + 10, z0, x1, y + 10, z1, 'smooth_sandstone')
    for s, a in (('s', (x0, z1 + 1, x1, z1 + 1, 'north')), ('n', (x0, z0 - 1, x1, z0 - 1, 'south')), ('w', (x0 - 1, z0, x0 - 1, z1, 'east'))): w.fill(a[0], y + 10, a[1], a[2], y + 10, a[3], S('sandstone_stairs', facing=a[4], half='top'))
    A.floor(w, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 10, 'azotea'); A.parapet(w, x0, z0, x1, z1, y + 11, 'ocre', 'balustrade', 4, True)
    # west front: arcade with a terrace above, looking at the station square and the sunset
    deck(w, -150, z0, -148, z1, G, 'A:cemento'); A.arcade(face(w, 'w', -150, z0, y, 25), 8, 2, 5, 'ocre'); w.fill(-149, y + 5, z0, -148, y + 5, z1, 'spruce_planks')
    w.fill(-150, y + 5, z0, -150, y + 5, z1, 'smooth_sandstone'); A.rail(w, -150, z0, -150, z1, y + 6, 'mangrove', .25)
    for x, z in ((-149, z0), (-148, z0), (-149, z1), (-148, z1)): w.set(x, y + 6, z, 'mangrove_fence'); w.set(x, y + 5, z, 'smooth_sandstone')
    op(w, 'w', x0, -41, y + 1, 2, 3, A.door, sch='ocre', top='arch', open=True, hood=None)
    for z in (-50, -46, -36, -32): op(w, 'w', x0, z, y + 2, 2, 2, A.window_shutters, sch='ocre', sill='slab', hood=False)
    for z, o in ((-49, 1), (-43, 0), (-37, 1), (-32, 0)): op(w, 'w', x0, z, y + 6, 1, 3, A.door, sch='ocre', top='lattice', hood=None, step=False, open=bool(o))
    # south front on the main street
    op(w, 's', z1, -133, y + 1, 2, 3, A.door, sch='ocre', top='glass', glass='orange_stained_glass_pane', open=True)
    for x in (-138, -129): op(w, 's', z1, x, y + 1, 2, 3, A.window_reja, sch='ocre', base='block')
    op(w, 's', z1, -144, y + 2, 2, 2, A.window_shutters, sch='ocre', flowers='poppy')
    b = w.frame(-144, y + 5, z1); A.balcony(b, 16, 'ocre', 1, 'zinc_rojo', railing='lattice', h=3, pots=.3)
    for x, o in ((-143, 1), (-130, 1)): op(w, 's', z1, x, y + 6, 1, 3, A.door, sch='ocre', top='lattice', hood=None, step=False, open=bool(o))
    op(w, 's', z1, -137, y + 6, 2, 3, A.door, sch='ocre', top='glass', glass='yellow_stained_glass_pane', hood=None, step=False, open=True)
    # east wall over the alley, north wall on the lane
    for z in (-49, -43, -37, -32): op(w, 'e', x1, z, y + 7, 1, 2, A.window_shutters, sch='ocre', open='half' if z % 2 else True, sill='slab')
    for z in (-48, -44): op(w, 'e', x1, z, y + 3, 1, 1, A.window_shutters, sch='ocre', sill=None, hood=False, open='half')
    op(w, 'n', z0, -130, y + 1, 1, 3, A.door, sch='ocre', top='lattice'); op(w, 'n', z0, -143, y + 2, 2, 2, A.window_shutters, sch='ocre')
    op(w, 'n', z0, -137, y + 7, 2, 2, A.window_arch, sch='ocre')
    # look-out room on the corner of the roof
    for s, a in (('n', (x0, -34, -141, -34)), ('s', (x0, z1, -141, z1)), ('w', (x0, -34, x0, z1)), ('e', (-141, -34, -141, z1))): A.wall(w, *a, y + 11, 5, 'cal', up, .2, s, plinth=0)
    w.clear(x0 + 1, y + 11, -33, -142, y + 15, z1 - 1); w.fill(x0, y + 11, -34, -141, y + 11, -34, 'smooth_sandstone')
    for s, l in (('s', z1), ('w', x0), ('n', -34), ('e', -141)): f = face(w, s, l, x0 + 1 if s in 'sn' else -33, y + 12, 5); f.fill(0, 0, 0, 1, 2, 0, 'air'); f.fill(3, 0, 0, 4, 2, 0, 'air'); f.set(0, 2, 0, S('smooth_sandstone_stairs', facing='west', half='top')); f.set(1, 2, 0, S('smooth_sandstone_stairs', facing='east', half='top')); f.set(3, 2, 0, S('smooth_sandstone_stairs', facing='west', half='top')); f.set(4, 2, 0, S('smooth_sandstone_stairs', facing='east', half='top')); s in 'sw' and (f.set(0, 0, 0, 'mangrove_fence'), f.set(1, 0, 0, 'mangrove_fence'), f.set(3, 0, 0, 'mangrove_fence'), f.set(4, 0, 0, 'mangrove_fence'))
    w.fill(-141, y + 11, -31, -141, y + 13, -31, 'air'); w.fill(-141, y + 11, -33, -141, y + 13, -32, 'air')
    r = A.roof(w, [(x0 - 1, -35, -140, z1 + 1)], y + 16, 'teja', .5, eave='spruce'); w.set(-144, r.top + 1, -31, 'brick_wall'); w.set(-144, r.top + 2, -31, 'lightning_rod[facing=up]')


# ------------------------------------------------------------------ main street, north side
def tailor_shell(w):
    x0, x1, z0, z1 = -122, -112, -39, -28; y = G + 1; up = A.scheme('turquesa').upper(1)
    shell(w, x0, z0, x1, z1, y, 5, 'cal', 'turquesa', .3); shell(w, x0, z0, x1, z1, y + 5, 5, 'cal', up, .35, plinth=0); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'spruce_planks')
    r = A.roof(w, [(x0 - 1, z0, x1 + 1, z1 + 2)], y + 10, 'zinc', .5, gables='we', ridge=None, eave='spruce'); [A.roof_gables(w, r, s, l, z0, z1, y + 10, lambda c, *a, s=s: A.wall(c, *a, 'cal', up, .4, s, plinth=0)) for s, l in (('w', x0), ('e', x1))]
    op(w, 's', z1, -115, y + 1, 2, 3, A.door, sch='turquesa', top='glass', glass='yellow_stained_glass_pane', open=True)
    op(w, 's', z1, -120, y + 1, 3, 3, A.window_reja, sch='turquesa', kind='iron', base='block', shutters=False)
    b = w.frame(x0, y + 5, z1); A.balcony(b, 11, 'turquesa', 2, None, railing='fence', h=3, pots=.35, bay=5); w.fill(x0, y + 9, z1 + 2, x1, y + 9, z1 + 2, 'stripped_mangrove_log[axis=x]')
    for x, o in ((-120, True), (-115, False)): op(w, 's', z1, x, y + 6, 2, 3, A.door, sch='turquesa', top='lattice', hood=None, step=False, open=o)
    op(w, 'w', x0, -34, y + 7, 1, 2, A.window_shutters, sch='turquesa', sill='slab', flowers='fern')
    # outside stairs from the elbow of the alley to the attic of the four friends
    for i in range(1, 7): w.set(x0 - 2 + i, G + i, z0 - 1, 'spruce_stairs[facing=east]'); i > 1 and w.set(x0 - 2 + i, G + i - 1, z0 - 1, 'spruce_stairs[facing=west,half=top]')
    w.set(x0 + 5, G + 6, z0 - 1, 'spruce_slab[type=top]'); w.fill(x0 + 5, G + 1, z0 - 1, x0 + 5, G + 5, z0 - 1, 'spruce_fence')
    op(w, 'n', z0, x0 + 5, G + 7, 1, 3, A.door, sch='turquesa', top='lattice', hood=None, step=False)


def cobbler_shell(w):
    x0, x1, z0, z1 = -111, -105, -38, -28; y = G
    shell(w, x0, z0, x1, z1, y, 6, 'clapboard', 'ocre', .55, frieze='birch'); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'packed_mud')
    r = A.roof(w, [(x0, z0 - 1, x1, z1 + 1)], G + 6, 'zinc_rojo', 1, gables='sn', ridge=None); [A.roof_gables(w, r, s, l, x0, x1, G + 6, 'bamboo_planks') for s, l in (('s', z1), ('n', z0))]
    op(w, 's', z1, -107, G + 1, 1, 3, A.door, back=0, sch='ocre', top='lattice', step=False, open=True, hood=None)
    f = op(w, 's', z1, -110, G + 2, 2, 2, A.window_shutters, back=0, sch='ocre', sill='slab', hood=None); w.set(-108, G + 7, z1, 'mangrove_trapdoor[facing=south,open=true]')
    op(w, 'n', z0, -107, G + 1, 1, 3, A.door, back=0, sch='ocre', top='lattice', step=False, hood=None)


def ice_shell(w):
    x0, x1, z0, z1 = -104, -97, -39, -28; y = G + 1
    shell(w, x0, z0, x1, z1, y, 6, 'cal', 'rosa', .2); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'smooth_stone')
    w.fill(x0, y + 6, z0, x1, y + 6, z1, 'smooth_quartz'); A._cornice(face(w, 's', z1, x0, y + 5, 8), 0, 8, 0, A.fam('quartz'), cap=False); A._cornice(face(w, 'e', x1, z0, y + 5, 12), -1, 11, 0, A.fam('quartz'), cap=False)
    A.parapet(w, x0, z0, x1, z1, y + 7, 'rosa', 'stepped', 4, True)
    w.fill(x1, y + 1, z1, x1, y + 3, z1, 'air'); w.set(x1, y + 4, z1, 'smooth_quartz_slab[type=top]')                                     # cut corner with the door
    w.set(x1 - 1, y + 1, z1, 'smooth_quartz'); w.set(x1, y + 1, z1 - 1, 'smooth_quartz')
    for q in range(1, 4): w.set(x1 - 1, y + q, z1, 'air'); w.set(x1, y + q, z1 - 1, 'air')
    w.set(x1, y, z1, 'smooth_quartz_stairs[facing=west]'); w.set(x1, y + 1, z1, 'air'); w.fill(x1 - 1, y + 1, z1 - 1, x1 - 1, y + 3, z1 - 1, 'air')
    op(w, 's', z1, -103, y + 1, 4, 3, A.shopfront, back=0, sch='rosa', counter=True); op(w, 'e', x1, -36, y + 1, 5, 3, A.shopfront, back=0, sch='rosa', counter=True)
    A.awning_blocks(w.frame(-103, y + 1, z1), 4, 2, 3, ('quartz', 'cherry')); A.awning_blocks(w.frame(x1, y + 1, -32, 3), 5, 2, 3, ('quartz', 'cherry'))


def doctor_shell(w):
    x0, x1, z0, z1 = -104, -97, -52, -41; y = G + 1
    shell(w, x0, z0, x1, z1, y, 5, 'cal', 'celeste', .45); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'polished_andesite')
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], y + 5, 'teja_vieja', .5, eave='spruce')
    op(w, 'e', x1, -44, y + 1, 1, 3, A.door, back=0, sch='celeste', top='glass', glass='light_blue_stained_glass_pane'); op(w, 'e', x1, -49, y + 1, 2, 3, A.window_reja, back=0, sch='celeste', kind='iron')
    op(w, 'n', z0, -101, y + 2, 1, 2, A.window_shutters, back=0, sch='celeste')


def reader_shell(w):
    x0, x1, z0, z1 = -125, -120, -52, -44
    shell(w, x0, z0, x1, z1, G, 6, 'cal', 'malva', .5); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'packed_mud')
    A.roof(w, [(x0, z0 - 1, x1 + 1, z1 + 1)], G + 6, 'teja', .5, gables='w', eave='spruce'); w.fill(x0, G + 6, -51, x0, G + 7, -45, 'magenta_terracotta')
    op(w, 'e', x1, -47, G + 1, 1, 3, A.door, back=0, sch='malva', top='glass', glass='purple_stained_glass_pane', step=False, open=True); op(w, 's', z1, -124, G + 2, 2, 2, A.window_shutters, back=0, sch='malva', sill='slab')
    op(w, 'n', z0, -123, G + 2, 1, 2, A.window_shutters, back=0, sch='malva')


def bookshop_shell(w):
    x0, x1, z0, z1 = -116, -106, -52, -40; y = G + 1; up = A.scheme('oliva').upper(1)
    shell(w, x0, z0, x1, z1, y, 5, 'adobe', 'oliva', .3); shell(w, x0, z0, x1, z1, y + 5, 4, 'cal', up, .5, plinth=0); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'spruce_planks')
    r = A.roof(w, [(x0 - 1, z0, x1 + 1, z1)], y + 9, 'teja_vieja', 1, gables='we', eave='spruce'); [A.roof_gables(w, r, s, l, z0, z1, y + 9, lambda c, *a, s=s: A.wall(c, *a, 'cal', up, .5, s, plinth=0)) for s, l in (('w', x0), ('e', x1))]
    op(w, 'w', x0, -43, y + 1, 2, 3, A.door, sch='oliva', top='glass', glass='yellow_stained_glass_pane', open=True, hood='stairs')
    op(w, 'w', x0, -49, y + 1, 3, 3, A.window_reja, sch='oliva', kind='wood', base='block', shutters=False)
    op(w, 'w', x0, -47, y + 6, 2, 2, A.window_shutters, sch='oliva', sill='slab', flowers='fern'); op(w, 'w', x0, -43, y + 6, 1, 2, A.window_shutters, sch='oliva', sill='slab', open='half')
    f = face(w, 'w', x0, -48, y + 10, 3); A.window_round(f, 'oliva', 'yellow_stained_glass_pane'); f.clear(0, 0, -1, 2, 2, -1)
    op(w, 'n', z0, -112, y + 2, 2, 2, A.window_shutters, sch='oliva', open='half')


# ------------------------------------------------------------------ north of the lane
def treasury_shell(w):
    x0, x1, z0, z1 = -118, -98, -72, -57; y = G + 1
    shell(w, x0, z0, x1, z1, y, 8, 'cal', 'vino', .45, plinth=2); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'polished_andesite')
    w.fill(x0, y + 8, z0, x1, y + 8, z1, 'smooth_sandstone')
    for s, l, a, n in (('e', x1, z0, 16), ('n', z0, x0, 21), ('s', z1, x0, 21), ('w', x0, z0, 16)): A._cornice(face(w, s, l, a, y + 7, n), 0, n - 1, 0, A.fam('mangle'), cap=False)
    A.parapet(w, x0, z0, x1, z1, y + 9, 'vino', 'solid', 5, True)
    # temple front with four columns
    w.fill(x1 + 1, G, z0 + 1, x1 + 2, G, z1 - 1, 'smooth_sandstone')
    for z in (-70, -66, -63, -59):
        w.fill(x1 + 1, y, z, x1 + 1, y + 7, z, 'quartz_pillar'); w.set(x1 + 1, y, z, 'stripped_mangrove_wood'); w.set(x1 + 1, y + 7, z, 'smooth_quartz')
    w.fill(x1 + 1, y + 8, z0 + 1, x1 + 1, y + 8, z1 - 1, 'smooth_sandstone')
    for i in range(7): w.fill(x1 + 1, y + 9 + i // 2, z0 + 1 + i, x1 + 1, y + 9 + i // 2, z1 - 1 - i, 'smooth_sandstone'); w.set(x1 + 2, y + 9 + i // 2, z0 + 1 + i, S('mangrove_slab', type='top' if i % 2 else 'bottom')); w.set(x1 + 2, y + 9 + i // 2, z1 - 1 - i, S('mangrove_slab', type='top' if i % 2 else 'bottom'))
    op(w, 'e', x1, -65, y + 1, 2, 4, A.door, sch='vino', top='flat', hood=None, step=False)
    for z in (-69, -61): op(w, 'e', x1, z, y + 2, 2, 4, A.window_arch, sch='vino', grille=True)
    for x in (-115, -108, -103): op(w, 'n', z0, x, y + 3, 2, 3, A.window_arch, sch='vino', grille=True); op(w, 's', z1, x, y + 3, 2, 3, A.window_arch, sch='vino', grille=True)


def laundry_shell(w):
    x0, x1, z0, z1 = -143, -132, -73, -57
    shell(w, x0, z0, x1, z1, G, 6, 'bahareque', 'cal_azul', .3); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'mud_bricks')
    r = A.roof(w, [(x0 - 1, z0 - 1, x1 + 3, z1 + 1)], G + 6, 'zinc', .5, gables='ns', ridge=None, eave='spruce'); [A.roof_gables(w, r, s, l, x0, x1, G + 6, 'pale_oak_planks') for s, l in (('n', z0), ('s', z1))]
    for z in range(z0, z1 + 1, 4): w.fill(x1 + 2, G + 1, z, x1 + 2, G + 5, z, 'spruce_fence')
    for z in range(z0, z1 + 1): w.is_air(x1 + 2, G + 5, z) and w.set(x1 + 2, G + 5, z, 'stripped_spruce_log[axis=z]')
    op(w, 's', z1, -138, G + 1, 2, 3, A.door, back=0, sch='cal_azul', top='lattice', step=False, open=True); op(w, 's', z1, -142, G + 2, 2, 2, A.window_shutters, back=0, sch='cal_azul', sill='slab'); op(w, 's', z1, -135, G + 2, 1, 2, A.window_shutters, back=0, sch='cal_azul', sill='slab')
    op(w, 'e', x1, -62, G + 1, 1, 3, A.door, back=0, sch='cal_azul', top='lattice', step=False, open=True); op(w, 'e', x1, -69, G + 1, 1, 3, A.door, back=0, sch='cal_azul', top='lattice', step=False, open=True)
    for z in (-71, -65, -60): op(w, 'w', x0, z, G + 2, 2, 2, A.window_shutters, back=0, sch='cal_azul', sill='slab', open='half' if z == -65 else True)


def telegraph_shell(w):
    x0, x1, z0, z1 = -143, -128, -90, -76; y = G + 1
    shell(w, x0, z0, x1, z1, y, 6, 'cal', 'cal_verde', .3); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'polished_andesite')
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], y + 6, 'teja', .5, holes=[(-133, -86, -130, -80)], eave='spruce')
    op(w, 'w', x0, -86, y + 1, 2, 3, A.door, sch='cal_verde', top='glass', glass='lime_stained_glass_pane', open=True)
    for z in (-89, -82, -78): op(w, 'w', x0, z, y + 1, 1 if z == -89 else 2, 3, A.window_reja, sch='cal_verde')
    op(w, 's', z1, -139, y + 2, 2, 2, A.window_shutters, sch='cal_verde', flowers='poppy'); op(w, 's', z1, -131, y + 1, 1, 3, A.door, sch='cal_verde', top='lattice')


def catarino_shell(w):
    x0, x1, z0, z1 = -103, -83, -90, -78; y = G + 1
    shell(w, x0, z0, x1, z1, y, 7, 'clapboard', BAR, .3, frieze='mangrove'); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'dark_oak_planks')
    w.mix(x0, y, z1 + 1, x1, y, z1 + 3, {'spruce_planks': 5, 'oak_planks': 1})
    for a in (-102, -95, -88): w.fill(a, y, z1 + 4, a + 3, y, z1 + 4, 'spruce_stairs[facing=north]')
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 4)], y + 6, 'zinc_pintado', 1, skirt=4, ridge=None)
    for x in (-103, -98, -93, -88, -83): w.fill(x, y + 1, z1 + 3, x, y + 5, z1 + 3, 'dark_oak_fence')
    w.fill(x0, y + 5, z1 + 3, x1, y + 5, z1 + 3, 'stripped_dark_oak_log[axis=x]')
    for x in (-101, -94, -87): op(w, 's', z1, x, y + 1, 2, 3, A.door, back=0, sch=BAR, top='glass', glass='red_stained_glass_pane', step=False, open=True, hood=None)
    for x in (-98, -90): op(w, 's', z1, x, y + 2, 2, 2, A.window_shutters, back=0, sch=BAR, sill='slab', hood=None)
    op(w, 'w', x0, -83, y + 1, 1, 3, A.door, back=0, sch=BAR, top='lattice', step=False, hood=None, open=True); op(w, 'e', x1, -86, y + 2, 2, 2, A.window_shutters, back=0, sch=BAR, sill='slab', hood=None)


def gallery_shell(w):
    y = G + 1; cols = ('rosa', 'oliva', 'celeste', 'crema')
    w.fill(-125, y, -90, -104, y, -84, 'spruce_planks'); w.mix(-125, y, -84, -104, y, -83, {'spruce_planks': 4, 'oak_planks': 1})
    A.wall(w, -125, -90, -105, -90, y, 5, 'clapboard', 'gris', .5, 'n', plinth=1)
    for i, x in enumerate((-125, -120, -115, -110)): A.wall(w, x, -85, x + 5, -85, y + 1, 4, 'clapboard', cols[i], .5, 's', plinth=1)
    for x in (-125, -120, -115, -110, -105): w.fill(x, y + 1, -90, x, y + 4, -85, {-125: 'cherry_planks', -120: 'cherry_planks', -115: 'bamboo_planks', -110: 'pale_oak_planks', -105: 'birch_planks'}[x]); w.fill(x, y + 1, -89, x, y + 1, -86, 'stripped_spruce_wood'); w.fill(x, y + 1, -85, x, y + 4, -85, 'stripped_spruce_log')
    A.roof(w, [(-126, -91, -104, -82)], y + 5, 'zinc', .5, gables='e', ridge=None)
    for x in range(-125, -103, 5): w.fill(x, y + 1, -83, x, y + 4, -83, 'spruce_fence')
    w.fill(-125, y + 4, -83, -104, y + 4, -83, 'stripped_spruce_log[axis=x]')
    # the room for twenty cents, across the yard
    shell(w, -125, -81, -119, -75, G, 5, 'clapboard', 'verdemar', .5, plinth=1); w.fill(-124, G, -80, -120, G, -76, 'spruce_planks')
    A.roof(w, [(-126, -82, -117, -74)], G + 5, 'zinc_rojo', .5, lean='w', ridge=None); w.fill(-125, G + 5, -81, -125, G + 8, -75, 'waxed_oxidized_cut_copper')
    for z in (-81, -75): [w.fill(x, G + 5, z, x, G + 4 + (-(x + 117)) // 2, z, 'waxed_oxidized_cut_copper') for x in range(-124, -118)]


def priest_shell(w):
    y = G + 1; sch = 'cal_almagre'
    shell(w, -81, -75, -65, -67, y, 6, 'cal', sch, .25); w.fill(-80, y, -74, -66, y, -68, 'polished_granite')
    shell(w, -81, -88, -75, -76, y, 5, 'cal', sch, .4); w.fill(-80, y, -87, -76, y, -76, 'mud_bricks')
    A.wall(w, -81, -75, -65, -75, y, 6, 'cal', sch, .25, 'n')
    A.roof(w, [(-82, -76, -64, -66)], y + 6, 'teja', .5, gables='we', eave='cornice:quartz'); A.roof(w, [(-82, -89, -73, -77)], y + 5, 'teja_vieja', .5, eave='spruce')
    op(w, 's', -67, -74, y + 1, 2, 3, A.door, sch=sch, top='arch', hood='stairs')
    for x in (-79, -70, -67): op(w, 's', -67, x, y + 1, 2 if x != -67 else 1, 3, A.window_reja, sch=sch)
    op(w, 'n', -75, -72, y + 1, 1, 3, A.door, sch=sch, top='lattice'); op(w, 'e', -75, -79, y + 1, 1, 3, A.door, back=0, sch=sch, top='lattice')
    op(w, 'e', -65, -71, y + 2, 1, 2, A.window_shutters, sch=sch)


# ------------------------------------------------------------------ south of the main street
def school_shell(w):
    y = G + 1; sch = 'vino'
    shell(w, -96, -18, -66, -9, y, 7, 'cal', 'crema', .3, plinth=2); w.fill(-95, y, -17, -67, y, -10, 'polished_andesite')
    shell(w, -96, -8, -88, 12, y, 5, 'cal', 'crema', .4, plinth=2, sides='swe'); w.fill(-95, y, -9, -89, y, 11, 'polished_andesite')
    shell(w, -74, -8, -66, 12, y, 5, 'cal', 'crema', .5, plinth=2, sides='swe'); w.fill(-73, y, -9, -67, y, 11, 'polished_andesite')
    for x0, x1 in ((-96, -66),): w.fill(x0, y + 7, -18, x1, y + 7, -9, 'smooth_sandstone'); A._cornice(face(w, 'n', -18, x0, y + 6, 31), 0, 30, 0, A.fam('mangle'), cap=False); A.parapet(w, x0, -18, x1, -9, y + 8, 'crema', 'solid', 5, True)
    for x0, x1 in ((-97, -87), (-75, -65)): A.roof(w, [(x0, -8, x1, 13)], y + 5, 'teja', .5, gables='n', eave='spruce')
    for x in (-95, -90, -85, -77, -72, -67): w.fill(x, y, -19, x, y + 6, -19, 'smooth_sandstone'); w.fill(x, y, -19, x, y + 1, -19, 'stripped_mangrove_wood')
    # gate and belfry
    op(w, 'n', -18, -83, y + 1, 4, 5, A.zaguan, sch='vino', open=True, depth=2); w.fill(-83, y, -19, -80, y, -19, 'stone_brick_stairs[facing=south]')
    A.bell_gable(w.frame(-77, y + 8, -18, 2), 9, 'vino', 1)
    for x in (-94, -88, -75, -70): op(w, 'n', -18, x, y + 1, 2, 4, A.window_reja, sch='vino', kind='iron')
    A.fence(w, [(-87, 12), (-75, 12)], 'tapia', G, sch='cal_tierra', gaps=[(-82, 12), (-81, 12), (-80, 12)])


def eating_shell(w):
    x0, x1, z0, z1 = -119, -105, -18, -4
    shell(w, x0, z0, x1, z1, G, 6, 'clapboard', 'verdemar', .5, frieze='birch', plinth=2); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'packed_mud')
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], G + 6, 'zinc_pintado', .5, eave='spruce', ridge=None)
    for x in (-117, -108): op(w, 'n', z0, x, G + 1, 2, 3, A.door, back=0, sch='verdemar', top='lattice', step=False, open=x == -108, hood=None)
    op(w, 'n', z0, -113, G + 2, 3, 2, A.window_shutters, back=0, sch='verdemar', sill='slab', hood=None)
    for z in (-15, -9): op(w, 'e', x1, z, G + 2, 3, 2, A.window_shutters, back=0, sch='verdemar', sill='slab', hood=None)
    op(w, 'e', x1, -6, G + 1, 1, 3, A.door, back=0, sch='verdemar', top='lattice', step=False, hood=None); op(w, 's', z1, -117, G + 1, 1, 3, A.door, back=0, sch='verdemar', top='lattice', step=False, hood=None)


def press_shell(w):
    x0, x1, z0, z1 = -135, -122, -18, 3
    shell(w, x0, z0, x1, z1, G, 7, 'brick', 'cal_tierra', .4); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'spruce_planks')
    r = A.roof(w, [(x0 - 1, z0 + 1, x1 + 1, z1 + 1)], G + 7, 'zinc', .5, gables='ns', ridge=None)
    A.roof_gables(w, r, 's', z1, x0, x1, G + 7, 'bricks')
    for i, h in enumerate((1, 1, 2, 2, 3, 4, 4)):                                                # stepped gable on the street
        for x in (x0 + i, x1 - i): w.fill(x, G + 7, z0, x, G + 6 + h, z0, 'bricks'); w.set(x, G + 7 + h, z0, 'smooth_sandstone_slab')
    op(w, 'n', z0, -129, G + 1, 2, 3, A.door, back=0, sch='cal_tierra', top='glass', glass='black_stained_glass_pane', step=False, open=True)
    for x in (-134, -125): op(w, 'n', z0, x, G + 2, 3, 3, A.window_arch, back=0, sch='cal_tierra', grille=True)
    f = face(w, 'n', z0, -130, G + 8, 3); A.window_round(f, 'cal_tierra', 'white_stained_glass_pane')
    op(w, 'e', x1, -8, G + 1, 1, 3, A.door, back=0, sch='cal_tierra', top='flat', step=False); op(w, 'w', x0, -13, G + 3, 2, 2, A.window_shutters, back=0, sch='cal_tierra', open='half')
    op(w, 'e', x1, 1, G + 1, 1, 3, A.door, back=0, sch='cal_tierra', top='flat', step=False, hood=None); op(w, 's', z1, -131, G + 3, 2, 1, A.window_shutters, back=0, sch='cal_tierra', open=False, sill=None)


def pawn_shell(w):
    x0, x1, z0, z1 = -149, -137, -18, -5; y = G
    shell(w, x0, z0, x1, z1, y, 6, 'cal', 'naranja', .35, plinth=2); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'oak_planks')
    w.fill(x0, y + 6, z0, x1, y + 6, z1, 'smooth_sandstone'); A.floor(w, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 6, 'azotea'); A.parapet(w, x0, z0, x1, z1, y + 7, 'naranja', 'solid', 4, True)
    op(w, 'n', z0, -142, G + 1, 2, 3, A.door, back=0, sch='naranja', top='glass', glass='cyan_stained_glass_pane', step=False, open=True); op(w, 'n', z0, -147, G + 1, 3, 3, A.window_reja, back=0, sch='naranja', kind='iron', base='block', shutters=False); op(w, 'n', z0, -139, G + 2, 1, 2, A.window_shutters, back=0, sch='naranja')
    for z in (-15, -9): op(w, 'w', x0, z, G + 2, 2, 2, A.window_shutters, back=0, sch='naranja', sill='slab')
    op(w, 's', z1, -139, G + 1, 1, 3, A.door, back=0, sch='naranja', top='lattice', step=False)
    for i in range(1, 7): w.set(-140 - i, G + i, z1 + 1, 'mud_brick_stairs[facing=west]'); w.fill(-140 - i, G + 1, z1 + 1, -140 - i, G + i - 1, z1 + 1, 'mud_bricks') if i > 1 else None
    w.fill(-149, G + 6, z1 + 1, -147, G + 6, z1 + 1, 'mud_bricks'); w.fill(-149, G + 1, z1 + 1, -147, G + 5, z1 + 1, 'mud_bricks'); w.clear(-148, G + 7, z1, -148, G + 10, z1); w.fill(-149, G + 7, z1 + 1, -149, G + 7, z1 + 1, 'spruce_fence')


def bakery_shell(w):
    x0, x1, z0, z1 = -113, -105, 8, 22; y = G + 1
    shell(w, x0, z0, x1, z1, G, 6, 'cal', 'cal_tierra', .4, plinth=2); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'bricks')
    r = A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], G + 6, 'teja', .5, gables='s', eave='spruce'); A.roof_gables(w, r, 's', z1, x0, x1, G + 6, 'bone_block')
    op(w, 's', z1, -108, G + 1, 2, 3, A.door, back=0, sch='cal_tierra', top='arch', step=False, open=True); op(w, 's', z1, -112, G + 1, 3, 3, A.shopfront, back=0, sch='cal_tierra')
    op(w, 'e', x1, 11, G + 1, 1, 3, A.door, back=0, sch='cal_tierra', top='lattice', step=False); op(w, 'e', x1, 18, G + 2, 2, 2, A.window_shutters, back=0, sch='cal_tierra', sill='slab')
    w.fill(-111, G + 5, 9, -110, G + 12, 9, 'bricks'); w.fill(-111, G + 13, 9, -110, G + 13, 9, 'brick_slab')


def coffin_shell(w):
    x0, x1, z0, z1 = -96, -84, 14, 22
    shell(w, x0, z0, x1, z1, G, 5, 'clapboard', 'gris', .6); w.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, 'coarse_dirt')
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], G + 5, 'zinc', .5, gables='e', eave='spruce', ridge=None); w.fill(x1, G + 5, 15, x1, G + 7, 21, 'acacia_log')
    f = face(w, 's', z1, -94, G + 1, 5); f.clear(0, 0, 0, 4, 3, 0); f.fill(-1, 0, 0, -1, 3, 0, 'spruce_log'); f.fill(5, 0, 0, 5, 3, 0, 'spruce_log'); f.fill(-1, 4, 0, 5, 4, 0, 'stripped_spruce_log[axis=x]')
    op(w, 's', z1, -87, G + 2, 2, 2, A.window_shutters, back=0, sch='gris', sill='slab', hood=None); op(w, 'n', z0, -87, G + 1, 1, 3, A.door, back=0, sch='gris', top='lattice', step=False, hood=None)


def clocks_shell(w):
    x0, x1, z0, z1 = -81, -73, 14, 22; y = G + 1
    shell(w, x0, z0, x1, z1, y, 5, 'cal', 'cal_azul', .25); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'spruce_planks')
    r = A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], y + 5, 'teja', 1, gables='s', eave='spruce'); A.roof_gables(w, r, 's', z1, x0, x1, y + 5, 'smooth_quartz')
    op(w, 's', z1, -76, y + 1, 1, 3, A.door, sch='cal_azul', top='glass', glass='light_blue_stained_glass_pane', open=True); op(w, 's', z1, -80, y + 1, 3, 3, A.window_reja, sch='cal_azul', kind='iron', base='block', shutters=False)
    op(w, 'e', x1, 17, y + 2, 2, 2, A.window_shutters, sch='cal_azul')


# ------------------------------------------------------------------ small furniture that is cheap in entities
ZH = 'minecraft:'
HATS = ('hat_straw', 'hat_panama', 'hat_vueltiao', 'hat_straw', 'hat_kepi', 'hat_ribbon_straw', 'hat_fez', 'hat_pith', 'hat_straw', 'hat_goggles', 'hat_panama', 'hat_peaked', 'hat_vueltiao', 'hat_straw', 'hat_raven')


def hat(w, x, y, z, name, yaw=0, tilt=0, s=.62):
    """A hat lying or hanging somewhere (its brim is at y)."""
    w.item_display(x, y, z, 'minecraft:stick', s, yaw, tilt, 'fixed', '{"minecraft:item_model":"macondo:%s"}' % name, '{view_range:.5f}')


def stool(w, x, y, z, wood='spruce', h=.5):
    bx(w, x, y, z, f'stripped_{wood}_log', (.3, h - .07, .3)); bx(w, x, y + h - .08, z, f'{wood}_planks', (.46, .08, .46), 12)


def mug(w, x, y, z, s=.2): bx(w, x, y, z, 'flower_pot', s * 1.6, float(w.w.rng.uniform(0, 90)), .3)


def leaf(w, x, y, z, yaw=0, s=.34, kind='paper'): thing(w, x, y, z, kind, s, yaw)


def sheets(w, cells, n, y, kinds=('paper',), s=.34):
    """n loose sheets strewn over cells [(x, z), ...] at height y."""
    for i in range(n):
        x, z = cells[int(w.rng.integers(len(cells)))]; leaf(w, x + float(w.rng.uniform(.15, .85)), y + i * .002, z + float(w.rng.uniform(.15, .85)), float(w.rng.uniform(0, 360)), s, kinds[int(w.rng.integers(len(kinds)))])


def pinned(w, x, y, z, side, item='paper', rot=0): w.frame_item(x, y, z, SIDE[side], '{id:"minecraft:%s",count:1}' % item, invisible=True, rot=rot)


def shelf(w, x, y, z, side, items, wood='spruce'): F.shelf(w, x, y, z, SIDE[side], items, wood)


def drinks(w, k=3):
    d = (F.bottle(0x8a4a18), F.bottle(0xC87A20), F.bottle(0xE8D8A0), F.bottle(0x701818), 'glass_bottle', F.bottle(0x2F7A2F), 'honey_bottle', 'bowl'); return [d[int(w.rng.integers(len(d)))] for _ in range(k)]


def cask(w, x, y, z, side='s', tap=True):
    """Barrel lying on its side with a brass tap."""
    w.set(x, y, z, S('barrel', facing=SIDE[side]))
    if tap: dx, dz = OUT[side]; bx(w, x + .5 + dx * .58, y + .22, z + .5 + dz * .58, 'gold_block', (.09, .12, .09)); bx(w, x + .5 + dx * .56, y + .34, z + .5 + dz * .56, 'gold_block', (.2, .05, .05), 90 if dx else 0)


def heap(w, x, y, z, h=1.):
    """Untidy pile of books in one cell, made of the book prop."""
    r = w.w.rng; t = 0
    while t < h:
        s = float(r.uniform(.42, .62)); pa.put(w, x + float(r.uniform(.3, .7)), y + t, z + float(r.uniform(.3, .7)), 'book_stack', float(r.uniform(0, 360)), s); t += .82 * s


def wash(w, x, y, z, side):
    """Poor man's washstand: crate, bowl, mirror."""
    f = F._f(w, x, y, z, SIDE[side]); f.set(0, 0, 0, 'spruce_planks'); F._d(f, .5, 1., .5, 'smooth_quartz', (.6, .1, .6)); F._d(f, .5, 1.1, .5, 'light_blue_stained_glass', (.5, .02, .5)); F._d(f, .5, 1.45, .04, 'dark_oak_planks', (.55, .8, .05)); F._d(f, .5, 1.52, .07, 'light_blue_stained_glass', (.42, .66, .02))


def chairs(w, x, y, z, face, kind='hide', wood='spruce', yaw=0, seat=None): F.chair(w, x, y, z, SIDE[face], 'bentwood' if kind in ('ladder', 'cane', 'velvet') else kind, wood, seat, yaw)


def bench(w, x0, z0, x1, z1, y, face, wood='spruce'):
    """Row of stair blocks as a settle; face = the way the sitters look."""
    w.fill(x0, y, z0, x1, y, z1, S(f'{wood}_stairs', facing={'n': 'south', 's': 'north', 'e': 'west', 'w': 'east'}[face]))


def table(w, x, y, z, W=2, d=1, wood='spruce', kind='plain', face='s', cloth='white'): F.table(w, x, y, z, SIDE[face], W, d, wood, kind, cloth)


def sash(w, x, y, z, side, W, H, color, open=.3): F.curtains(w, x, y, z, SIDE[side], W, H, color, open, False)


def dummy(w, x, y, z, cloth, yaw=0):
    """Dressmaker's figure on a foot."""
    bx(w, x, y, z, 'stripped_dark_oak_log', (.08, .75, .08)); bx(w, x, y, z, 'dark_oak_planks', (.4, .06, .4)); bx(w, x, y + .7, z, cloth, (.42, .5, .3), yaw); bx(w, x, y + 1.2, z, cloth, (.56, .18, .32), yaw); bx(w, x, y + 1.38, z, 'birch_planks', (.12, .12, .12), yaw)


# ------------------------------------------------------------------ Catarino's store
def catarino(w):
    y = G + 2; x0, x1, z0, z1 = -102, -84, -89, -79
    room(w, x0, z0, x1, z1, y, 5, ('dark_oak_planks', 'mangrove_planks', 'mangrove_planks', 'spruce_planks'), {'dark_oak_planks': 5, 'spruce_planks': 2}, 'dark_oak_planks', 'stripped_dark_oak_log', 'z', 4, 2, sides='')
    skin(w, x0, z0, x1, z1, y, ('stripped_dark_oak_wood',), 1, 'nwe')
    w.door(x0 - 1, y, -83, 'east', 'dark_oak', 'left', True)
    for x in (-101, -94, -87): w.clear(x, y, z1 + 1, x + 1, y, z1 + 1); w.door(x, y, z1 + 1, 'north', 'dark_oak', 'left', True); w.door(x + 1, y, z1 + 1, 'north', 'dark_oak', 'right', True)
    c0, c1 = -98, -88                                                      # the counter itself hangs in the air: west_rooms.catarino
    # back wall: casks of cane liquor and shelves
    for x in range(c0, c1 + 1):
        if x in (-98, -97, -89, -88): cask(w, x, y, -89); cask(w, x, y + 1, -89, tap=x % 2 == 0); shelf(w, x, y + 2, -89, 's', drinks(w), 'dark_oak')
        else:
            w.set(x, y, -89, 'barrel[facing=south]' if x % 2 else 'dark_oak_planks')
            for k in (1, 2):
                if not -94 <= x <= -92: shelf(w, x, y + k, -89, 's', drinks(w), 'dark_oak')
    F.mirror_wall(w, -93, y, -89, 'south', 3, 20, h=26); w.text(-92.5, y + 2.86, -88.9, '卡塔利诺', 1.7, 0, color='#ffcf5a')
    w.frame_item(-94, y + 3, -89, 'south', '{id:"minecraft:poppy",count:1}', glow=True); w.frame_item(-92, y + 3, -89, 'south', '{id:"minecraft:rose_bush",count:1}', glow=True)
    plate(w, -91, y + 3, -89, 's', ['毡布玫瑰', '不用浇水', '不谢', '不卖'], 'dark_oak', 'orange')
    # the wager on the west wall
    plate(w, x0, y + 1, -84, 'e', ['此柜台', '被一人举起过', '赌注十二比索', '抬回：十一人'], 'spruce'); word(w, x0, y + 2.3, -86.4, 'e', '正 正 一', 1.5, '#f3ead6'); plate(w, x0, y + 1, -86, 'e', ['还有谁想试', '先交押金', '腰自己管', ''], 'spruce')
    w.painting(x0, y + 1, -80, 'east', 'macondo:cinema_poster_b')
    # music corner: platform, drums, Francisco the Man with the news of the swamp
    w.fill(-86, y, -88, x1, y, -80, 'dark_oak_slab'); w.fill(-87, y, -88, -87, y, -80, 'air')
    chairs(w, -86, y + .5, -84, 'w', 'hide'); people.put(w, -85.5, y + 1.0, -83.5, 'francisco_the_man', yaw=80, sit=True); w.click(-85.5, y + .4, -83.5, 'mac_accordion', 1.3, 2)
    for x, z, h, r in ((-84.6, -86.4, .9, .55), (-85.3, -87.4, .7, .5), (-84.5, -81.6, 1.05, .45)):
        bx(w, x, y + .5, z, 'barrel[facing=up]', (r, h, r), 20); bx(w, x, y + .5 + h, z, 'mushroom_stem', (r * 1.08, .06, r * 1.08), 20); bx(w, x, y + .5 + h * .45, z, 'red_terracotta', (r * 1.06, .08, r * 1.06), 20)
    stool(w, -86.4, y + .5, -87.2)
    thing(w, -84.6, y + 1.48, -86.4, 'stick', .5, 30); thing(w, -84.7, y + 1.49, -86.2, 'stick', .5, 60)
    plate(w, x1, y + 2, -84, 'w', ['好汉弗朗西斯科', '唱一段：一杯', '唱你家的：两杯', '不唱：三杯'], 'spruce'); plate(w, x1, y + 2, -83, 'w', ['口信代捎', '下一站：不知道', '到了会唱', ''], 'spruce')
    w.painting(x1, y + 1, -82, 'west', 'macondo:carnival_queen'); word(w, x1, y + 2.6, -88.0, 'w', '两百岁\n还在巡演', .9, '#f3ead6')
    # tables, dice, cards
    for i, (x, z) in enumerate(((-100, -82), (-96, -81), (-91, -81), (-89, -82))):
        w.set(x, y, z, 'barrel[facing=up]'); bx(w, x + .5, y + 1, z + .5, 'dark_oak_planks', (1.2, .07, 1.2), 10 * i)
        for a in range(3): t = a * 2.1 + i * .7; stool(w, x + .5 + .98 * math.cos(t), y, z + .5 + .98 * math.sin(t))
        mug(w, x + .25, y + 1.07, z + .3); mug(w, x + .8, y + 1.07, z + .55)
        if i == 0: pb.put(w, x + .5, y + 1.07, z + .5, 'dominoes', 20)
        elif i == 1: pb.put(w, x + .5, y + 1.07, z + .5, 'playing_cards', 40, .24)
        elif i == 2:
            for k in range(3): bx(w, x + .35 + .13 * k, y + 1.07, z + .42 + .1 * (k % 2), 'bone_block', .075, 30 * k)
            thing(w, x + .5, y + 1.08, z + .75, 'gold_nugget', .25)
        else: pb.put(w, x + .5, y + 1.07, z + .5, 'lottery_tickets', -30)
    people.put(w, -99.02, y + .5, -81.0, 'worker', yaw=120, sit=True, hand=False); hat(w, -95.0, y + .52, -80.6, 'hat_panama', 30)
    # hanging things
    for x, z in ((-100, -83), (-92, -86), (-95, -88), (-88, -80), (-97, -80), (-90, -87), (-100, -87)): lantern(w, x, y + 4, z, 1)
    for x, z, k in ((-99, -87, 'banana_stem'), (-87, -87, 'fish_string')): F.prop(w, x + .5, y + 4.9, z + .5, k, 1.1, 40, True)
    for i, x in enumerate((-101.8, -101.2, -100.6)): F._glass_bottle(w, x, y + 2.02, -88.7, 'green')
    w.set(-101, y, -89, 'barrel[facing=up]'); w.set(-102, y, -89, 'decorated_pot'); w.set(-100, y, -89, 'water_cauldron[level=3]')
    plate(w, -101, y + 2, -89, 's', ['甘蔗酒', '发酵：三天', '后劲：三代', ''], 'spruce')
    A.pennants(w, (-101.8, y + 4.3, -78.9), (-84.2, y + 4.3, -84.5), ('red_wool', 'yellow_wool', 'orange_wool', 'white_wool'), .5, 1.6)
    for x, z in ((-101, -81), (-93, -84), (-86, -86), (-90, -87)): light(w, x, y + 3, z, 10)
    w.sound_spot(-92.5, y + 1, -83.5, 'place.crowd_market', 720, 12, .35)


def catarino_front(w):
    y = G + 2; z = -77
    w.text(-92.5, y + 3.95, -73.86, '卡塔利诺的店', 3.2, 0, color='#ffd98a'); bx(w, -92.5, y + 3.78, -73.95, 'dark_oak_planks', (7.6, 1.08, .1), vr=1)
    for x in (-103, -98, -88, -83): lantern(w, x + (1 if x < -93 else -1), y + 4, -75, 0)
    for x in (-96, -90): lantern(w, x, y + 4, -76, 1)
    bench(w, -92, -77, -91, -77, y, 's', 'dark_oak'); w.set(-97, y, -77, 'barrel[facing=up]'); w.set(-84, y, -77, 'barrel[facing=up]'); w.set(-84, y + 1, -77, 'potted_fern'); w.set(-85, y, -77, 'decorated_pot')
    plate(w, -96, y + 1, -77, 's', ['进门先付账', '出门别认账', '', ''], 'dark_oak', 'orange'); plate(w, -88, y + 1, -77, 's', ['本店迁自大街', '镇长嫌吵', '镇长常来', ''], 'dark_oak', 'orange')
    cat(w, -84.0, y + .0, -75.6, 'red', 150); hat(w, -90.6, y + .55, -76.4, 'hat_vueltiao', 40)
    F.rocking_chair(w, -102, y, -76, 'south', 20)
    # little square in front of the steps
    for x in (-105, -82): A.lamp(w.frame(x, G, -72), 'aceite')
    for x, zz in ((-100, -72), (-86, -72)): w.set(x, G + 1, zz, 'barrel[facing=up]'); F.candles(w, x, G + 2, zz, 2); stool(w, x + 1.5, G + 1, zz + .4); stool(w, x - .6, G + 1, zz + .9)
    A.pennants(w, (-102.5, G + 7, -73.8), (-88.8, G + 7.5, -62), ('red_wool', 'yellow_wool', 'white_wool', 'light_blue_wool'), .9, 1.5)
    w.mark('catarino', -92.5, G + 1, -64.4, yaw=180, pitch=-6, title='卡塔利诺的店', line='柜台太重，抬不走；歌太长，唱不完。')


def gallery(w):
    y = G + 2; tops = ('spruce_planks', 'spruce_slab')
    pal = (('stripped_mangrove_wood', 'pink_terracotta', 'white_terracotta'), ('green_terracotta', 'lime_terracotta', 'smooth_sandstone'), ('cyan_terracotta', 'light_blue_terracotta', 'white_terracotta'), ('stripped_warped_hyphae', 'smooth_sandstone', 'yellow_terracotta'))
    for i in range(4):
        x = -124 + 5 * i; skin(w, x, -89, x + 3, -86, y, pal[i], 4, 'n'); lid(w, x, -89, x + 3, -86, y + 4, *tops, 'x', 2, 1)
        op(w, 's', -85, x + 1, y, 1, 3, A.door, back=0, sch=('rosa', 'oliva', 'celeste', 'crema')[i], top='lattice', step=False, hood=None, open=i in (1, 3), frame=False)
        w.set(x + 3, y + 1, -85, 'iron_bars');
        lantern(w, x + 1, y + 2, -83, 0); w.set(x + 2, y + 2, -84, S('spruce_wall_sign', facing='south'), {'front_text': {'messages': [('一号', '二号', '三号', '四号')[i], ('牌客', '乐师', '酒', '玫瑰')[i], '', ''], 'color': 'black', 'has_glowing_text': 0}, 'back_text': {'messages': ['', '', '', ''], 'color': 'black', 'has_glowing_text': 0}, 'is_waxed': 1})
    # 1: a man who lives from cards
    x = -124; F.cot(w, x, y, -89, 'south'); w.set(x + 3, y, -89, 'barrel[facing=up]'); F.oil_lamp(w, x + 3.5, y + 1, -88.4, .5); pb.put(w, x + 3.3, y + 1, -88.75, 'playing_cards', 0, .16); F.trunk(w, x + 3, y, -87, 'west', items=['{Slot:4b,id:"minecraft:gold_nugget",count:1}', '{Slot:13b,id:"minecraft:paper",count:5}'])
    w.painting(x + 1, y + 1, -89, 'south', 'macondo:lottery_divine_providence'); w.painting(x + 2, y + 2, -89, 'south', 'macondo:wanted_liberals'); hat(w, x + .2, y + 1.7, -86.5, 'hat_panama', 90, 80); F.rug(w, x + 1, -87, x + 2, -86, y, 'wayuu', 'stripes'); plate(w, x, y + 2, -87, 'e', ['欠账本', '在另一只', '袖子里', ''])
    # 2: the musician's room
    x = -119; F.bed_simple(w, x + 3, y, -89, 'south', 'white', 'red'); pb.put(w, x + 3.5, y + .62, -87.6, 'accordion', 30, .4); w.set(x, y, -89, 'spruce_planks'); w.set(x, y + 1, -89, 'candle[candles=3,lit=true]'); pa.put(w, x + .5, y, -87.4, 'suitcase', 70); hat(w, x + 1.6, y + 1.65, -88.8, 'hat_vueltiao', 0, 80)
    for k, (a, b) in enumerate(((1, 1), (2, 1), (2, 2), (0, 2))): pinned(w, x + a, y + b, -89, 's', ('paper', 'map', 'paper', 'filled_map')[k], k)
    plate(w, x, y + 1, -86, 'e', ['沼泽新闻社', '记者一人', '手风琴一架', '脚两只'], 'spruce'); F.rug(w, x + 1, -88, x + 2, -87, y, 'straw')
    # 3: cane liquor
    x = -114; F.barrels(w, x + 1, y, -89, 'south', 3, 2); w.set(x + 3, y, -89, 'water_cauldron[level=2]'); w.set(x + 3, y, -88, 'decorated_pot'); w.set(x + 3, y, -87, 'composter[level=6]'); pa.put(w, x + .6, y, -87.0, 'alembic', 60, .8)
    for k in range(6): w.block_display(x + 3.8 - .12 * k, y, -86.3 + .05 * (k % 2), 'sugar_cane', (.5, 1.9, .5), 25 * k, 3, extra='{view_range:.5f}')
    shelf(w, x + 3, y + 1, -89, 's', drinks(w)); shelf(w, x + 3, y + 2, -89, 's', drinks(w)); plate(w, x + 3, y + 2, -87, 'w', ['第三天的', '第二天的', '今天的：别碰', ''], 'spruce'); lantern(w, x + 2, y + 3, -87); cat(w, x + 2.4, y, -86.6, 'tabby', 200)
    # 4: Catarino's own room, where the felt roses are cut
    x = -109; F.bed_simple(w, x + 3, y, -89, 'south', 'white', 'pink'); table(w, x, y, -89, 2, 1, 'dark_oak'); thing(w, x + .5, y + 1.06, -88.5, 'shears', .45, 30); thing(w, x + 1.1, y + 1.06, -88.7, 'red_wool', .3, 10); thing(w, x + 1.5, y + 1.06, -88.4, 'poppy', .4, 60); thing(w, x + .9, y + 1.06, -88.25, 'poppy', .4, 160); bx(w, x + .3, y + 1.05, -88.8, 'red_wool', (.4, .1, .3), 10)
    F.mirror_wall(w, x, y + 1, -89, 'south', 1, 5, h=22); w.set(x + 1, y + 2, -89, 'light[level=9]'); shelf(w, x + 1, y + 2, -89, 's', ['poppy', 'poppy', 'red_tulip'], 'dark_oak'); stool(w, x + .7, y, -87.4, 'dark_oak'); F.oil_lamp(w, x + 1.75, y + 1.05, -88.75, .45)
    w.painting(x + 3, y + 1, -89, 'south', 'macondo:saint_b'); plate(w, x, y + 1, -86, 'e', ['玫瑰十七朵', '耳朵两只', '每天换一朵', ''], 'dark_oak', 'orange'); F.rug(w, x + 1, -87, x + 2, -86, y, 'rose')
    # the room for twenty cents and its queue of hats
    y = G + 1; room(w, -124, -80, -120, -76, y, 4, ('green_terracotta', 'waxed_weathered_copper', 'waxed_oxidized_copper', 'smooth_sandstone'), {'spruce_planks': 3, 'oak_planks': 1}, None, sides='')
    op(w, 'e', -119, -78, y, 1, 3, A.door, back=0, sch='verdemar', top='lattice', step=False, hood=None, frame=False); w.set(-119, y + 1, -80, 'iron_bars'); w.set(-119, y + 1, -76, 'iron_bars')
    F.bed_simple(w, -122, y, -80, 'south', 'white', 'white', 'dark_oak'); w.set(-124, y, -80, 'spruce_planks'); F.oil_lamp(w, -123.5, y + 1, -79.5, .5); wash(w, -124, y, -77, 'e')
    w.set(-120, y, -80, 'barrel[facing=up]'); bx(w, -119.5, y + 1, -79.5, 'heavy_weighted_pressure_plate', .5); thing(w, -119.5, y + 1.05, -79.5, 'gold_nugget', .3); thing(w, -119.4, y + 1.06, -79.35, 'iron_nugget', .3, 60)
    word(w, -122, y + 1.75, -80, 's', '正正正正\n正正正正\n正正正正\n下', .75, '#22443c'); w.painting(-124, y + 1, -79, 'east', 'minecraft:plant'); F.rug(w, -122, -78, -121, -77, y, 'green')
    A.rope(w, (-123.9, y + 3.2, -76.2), (-119.2, y + 3.0, -76.2), .15, 'white_wool', .03); [w.block_display(-122.9 + 1.4 * k, y + 1.9, -76.2, 'white_wool', (1.2, 1.15, .03), extra='{view_range:.6f}') for k in range(2)]
    plate(w, -118, y + 1, -77, 'e', ['二十分', '请排队', '帽子先挂好', ''], 'spruce')
    for k, h in enumerate(HATS[:5]): hat(w, -117.86, y + 1.55 + .05 * (k % 2), -80.3 + .0 + (k if k < 3 else k + 1) * .95, h, 90, 82); 
    # the queue goes on along the wall of the yard
    for k, h in enumerate(HATS[5:]): bx(w, -116.4 + 1.12 * k, G + 2.72, -74.02 - .06, 'stripped_spruce_log', (.06, .06, .16)); hat(w, -116.4 + 1.12 * k, G + 2.62, -74.2, h, 180, 82)


def gallery_yard(w):
    """Yard between the back rooms: hats, washing, a mango tree, paper lanterns."""
    y = G + 1
    A.fence(w, [(-118, -74), (-104, -74)], 'tapia', G, sch='almagre', gaps=[(-106, -74), (-105, -74)]); A.fence(w, [(-126, -90), (-126, -74), (-125, -74)], 'tapia', G, sch='almagre')
    for x in (-124, -114, -104): w.set(x, y, -82, 'spruce_stairs[facing=north]')
    flora.mango(w, -111, G, -78, .62); w.set(-114, y, -76, 'barrel[facing=up]'); F.candles(w, -114, y + 1, -76, 3); stool(w, -112.6, y, -75.6); stool(w, -114.9, y, -76.9); mug(w, -113.4, y + 1, -75.4)
    pb.put(w, -107.5, y, -79.5, 'sheets_line', 90, 1.0); hen(w, -109.2, y, -76.2, 40); w.set(-105, y, -76, 'water_cauldron[level=3]'); w.set(-105, y, -77, 'decorated_pot')
    for x, z in ((-116, -80), (-110, -81), (-106, -77)): bx(w, x + .5, y + 3.2, z + .5, 'pearlescent_froglight', (.34, .4, .34), 0, 1); w.set(x, y + 3, z, 'light[level=12]')
    A.rope(w, (-117, y + 4.0, -79.5), (-104, y + 4.3, -79.8), .5, 'black_concrete', .025, 4)
    A.lamp_wall(w.frame(-109, G + 3, -74, 2), 'aceite'); tufts(w, -118, -82, -104, -75, 24)


# ------------------------------------------------------------------ the Catalan's bookshop
VIOLET = '#6a35a8'


def bookshop(w):
    y = G + 2; x0, x1, z0, z1 = -114, -108, -50, -42
    room(w, x0, z0, x1, z1, y, 4, ('stripped_spruce_wood', 'lime_terracotta', 'lime_terracotta', 'stripped_dark_oak_wood[axis=x]'), {'spruce_planks': 4, 'dark_oak_planks': 1}, 'spruce_planks', 'dark_oak_slab', 'x', 2, 1)
    w.clear(x0 - 1, y, -43, x0 - 1, y + 2, -42); w.clear(x0 - 1, y, -49, x0 - 1, y + 2, -47)
    F.bookcase(w, -111, y, z0, 'south', 7, 4, 'dark_oak', .3, False)
    for z in range(-49, -46):
        for k in range(4): w.set(x1, y + k, z, 'bookshelf' if (z + k) % 3 else S('chiseled_bookshelf', facing='west', slot_0_occupied=True, slot_2_occupied=True, slot_3_occupied=True, slot_5_occupied=True))
    # stairs to the loft, a heap on every step
    for i in range(5): w.set(x1, y + i, -42 - i, 'spruce_stairs[facing=north]'); i and w.fill(x1, y, -42 - i, x1, y + i - 1, -42 - i, 'bookshelf'); w.clear(x1, y + i + 1, -42 - i, x1, y + i + 3, -42 - i)
    for i in (0, 1, 2): pa.put(w, x1 + .24, y + i + .5, -41.3 - i, 'book_stack', 70 + 30 * i, .3)
    # his desk under the lamp: violet ink on loose school paper
    table(w, -111, y, -47, 3, 1, 'dark_oak'); sheets(w, [(-112, -47), (-111, -47), (-110, -47)], 9, y + 1.06, s=.36)
    for k in range(5): word(w, -111.5 + .52 * k, y + 1.085, -46.45 + .08 * (k % 2), 's', '~~~~~\n~~~~\n~~~~~', .32, VIOLET); w.ents[-1]['Rotation'][1] = type(w.ents[-1]['Rotation'][1])(-90)
    bx(w, -110.25, y + 1.05, -46.75, 'purple_stained_glass', (.13, .14, .13)); bx(w, -110.25, y + 1.05, -46.75, 'purple_concrete', (.09, .1, .09)); thing(w, -110.2, y + 1.3, -46.75, 'feather', .3, 20, False); pa.put(w, -112.2, y + 1.05, -46.6, 'book_stack', 20, .4)
    F.oil_lamp(w, -109.6, y + 1.05, -46.35, .55); chairs(w, -111, y, -48, 's', 'ladder', 'dark_oak'); people.put(w, -110.5, y + .5, -47.5, 'catalan_bookseller', yaw=5, sit=True)
    # the heap in the middle and the walkway
    F.book_piles(w, x0, y, -45, 1, 1, .8); w.set(x0, y, -46, 'spruce_planks'); pa.put(w, x0 + .5, y + 1, -45.5, 'book_stack', 60)
    # three crates that will not travel as freight
    for k, (x, yy, z) in enumerate(((x0, y, -49), (x0, y + 1, -49), (x0, y, -48))):
        w.set(x, yy, z, 'composter[level=0]'); word(w, x + 1, yy + .35, z + .5, 'e', '手稿\n%s' % '一二三'[k], .7, VIOLET)
    bx(w, x0 + .5, y + 1.72, -48.5, 'white_concrete', (.6, .16, .5), 12); bx(w, x0 + .5, y + .74, -47.5, 'white_concrete', (.62, .2, .56), -8); leaf(w, x0 + .5, y + 1.9, -48.4, 30); leaf(w, x0 + .45, y + .96, -47.5, 80)
    lantern(w, -111, y + 3, -45, 0); lantern(w, -113, y + 3, -48, 0); w.set(-111, y + 3, -43, 'light[level=8]')
    # the four friends and the reader on the stairs
    people.put(w, -107.45, y + 1.5, -42.8, 'aureliano_babilonia', yaw=0, sit=True, hand='{id:"minecraft:book",count:1}')
    # termites: one shelf has come down
    bx(w, -108.7, y, -46.2, 'dark_oak_planks', (.9, .05, .26), 35); pb.put(w, x0 + .5, y + .01, -42.3, 'ants_trail', 90, .5)
    w.sound_spot(-111, y + 1, -46, 'event.page', 170, 9, .8)
    # loft: bed, more books, the ticket
    y = G + 7; room(w, x0, z0, x1, z1, y, 3, ('stripped_spruce_wood', 'smooth_sandstone', 'smooth_sandstone'), {'spruce_planks': 4, 'oak_planks': 1}, None)
    w.clear(x1, y - 1, -46, x1, y - 1, -42); w.set(x1, y - 1, -46, 'spruce_stairs[facing=north]'); w.fill(x1 - 1, y, -45, x1 - 1, y, -42, 'spruce_fence')
    for a, W, H in ((-47, 2, 2), (-43, 1, 2)): w.clear(x0 - 1, y, a, x0 - 1, y + H - 1, a + W - 1)
    F.bed_simple(w, x0, y, z0, 'south', 'white', 'purple'); w.set(x0 + 1, y, z0, 'bookshelf'); F.oil_lamp(w, x0 + 1.5, y + 1, z0 + .5, .5); [heap(w, x, y, z, h) for x, z, h in ((x0 + 3, z0, 1.2), (x1, z0, 1.5), (x0, -45, .8), (x1 - 1, z0, .7))]
    pa.put(w, x0 + 2.5, y, -47.4, 'suitcase', 200); F.trunk(w, x0, y, -48, 'east', items=['{Slot:4b,id:"minecraft:paper",count:1,components:{"minecraft:custom_name":{text:"船票：单程",italic:false}}}', '{Slot:13b,id:"minecraft:purple_dye",count:7}'])
    F.rug(w, x0 + 1, -46, x0 + 3, -44, y, 'blue'); chairs(w, x0 + 1, y, -43, 'w', 'hide'); plate(w, x0 + 3, y + 1, z0, 's', ['回信写了三封', '第一封想那边', '第二封想这边', '第三封没地址'], 'spruce', 'purple')
    w.frame_item(x0 + 4, y + 1, z0, 'south', '{id:"minecraft:clock",count:1}'); light(w, -113, y + 2, -43, 7)
    for z in (-49, -46, -43): w.fill(x0, y + 3, z, x1, y + 3, z, 'stripped_spruce_log[axis=x]')
    lantern(w, -111, y + 2, -46, 0); table(w, x0 + 2, y, -42, 2, 1, 'spruce', face='n'); sheets(w, [(x0 + 1, -42), (x0 + 2, -42)], 5, y + 1.06); heap(w, x0 + 4, y, -42, .9); heap(w, x0 + 4, y, -47, .5); A.rope(w, (x0 + .1, y + 2.3, -43.6), (x1 - .1, y + 2.2, -45.0), .2, 'white_wool', .03, 3); w.block_display(x0 + 2.2, y + 1.3, -43.95, 'white_wool', (.7, .95, .03), 12, extra='{view_range:.5f}'); w.block_display(x0 + 3.4, y + 1.35, -44.25, 'light_blue_wool', (.6, .8, .03), 12, extra='{view_range:.5f}')
    word(w, x0 + 3.5, y + 2.05, z0, 's', '家在哪边，\n就想另一边', .8, VIOLET)


def bookshop_front(w):
    y = G + 2; x = -116
    word(w, x, y + 3.35, -45.0, 'w', '智者书店', 2.6, '#f4e7c4'); w.text(x - .05, y + 3.0, -45.0, '加泰罗尼亚人开的 · 离那座大宅十一个街区', .55, 90, color='#e9d9a8')
    for z, yy in ((-50, 0), (-46, 0)): w.set(x - 1, G + 1, z, 'barrel[facing=up]'); pa.put(w, x - .5, G + 2, z + .5, 'book_stack', 80, .55)
    heap(w, x - 1, G + 1, -45, 1.0); pa.put(w, x - 1.45, G + 1, -48.4, 'book_stack', 120, .6); pa.put(w, x - 1.6, G + 1, -45.4, 'book_stack', 160, .45)
    f = w.frame(x, G + 4, -44, 1); A.lamp_wall(f, 'aceite'); cat(w, x - 1.3, G + 1, -47.3, 'tabby', 100, False)
    w.mark('bookshop', -121.5, G + 1, -41.5, yaw=-90, pitch=-6, title='加泰罗尼亚智者的书店', line='书堆到了街上。每晚六点，四个人来吵架。')



# ------------------------------------------------------------------ alley of the dream readers
def sky(w, x, y, z, text, scale, color='#ffe28a', yaw=0):
    """Lettering painted on a ceiling, read from below."""
    w.text(x, y, z, text, scale, yaw, 90, color=color)


def coat(w, x, y, z, color, yaw=0, s=.7, item='leather_chestplate'):
    """Garment hanging free: dyed leather armour as an item."""
    w.item_display(x, y, z, item, s, yaw, 0, 'fixed', '{"minecraft:dyed_color":%d}' % color, '{view_range:.4f}')


def reader(w):
    y = G + 1; x0, x1, z0, z1 = -124, -121, -51, -45
    room(w, x0, z0, x1, z1, y, 5, ('stripped_crimson_hyphae', 'magenta_terracotta', 'magenta_terracotta', 'purple_glazed_terracotta'), {'packed_mud': 3, 'mud_bricks': 1}, 'blue_terracotta', None, sides='')
    skin(w, x0, z0, x1, z1, y, ('stripped_crimson_hyphae', 'magenta_terracotta', 'magenta_terracotta', 'purple_terracotta', 'purple_glazed_terracotta'), 5)
    w.door(-120, y, -47, 'west', 'crimson', 'left', True); w.set(-120, y + 2, -47, 'purple_stained_glass_pane'); w.clear(-124, y + 1, -44, -123, y + 2, -44); w.clear(-123, y + 1, -52, -123, y + 2, -52)
    sky(w, -122, y + 4.98, -45.6, '✦   ·  ✧\n ·  ☾   · \n✧   ·   ✦\n  · ✦  · ', 2.4)
    # consulting half
    F.table_round(w, -123, y, -46, 'dark_oak', 'purple', 18, 14); pb.put(w, -122.5, y + .9, -45.6, 'playing_cards', 90, .16)
    chairs(w, -124, y, -46, 'e', 'velvet', 'dark_oak', seat='purple'); people.put(w, -123.45, y + .5, -45.5, 'gypsy_woman', yaw=-90, sit=True); chairs(w, -122, y, -45, 'n', 'stool'); w.click(-122.5, y, -45.5, 'mac_dream', 1.4, 1.6)
    # shelves with dreams in bottles
    for z in (-46, -45):
        for k in (2, 3): shelf(w, x0, y + k, z, 'e', [F.bottle(int(c)) for c in w.rng.choice([0x6a35a8, 0x2e6fd0, 0xd04f8a, 0x35a89a, 0xe8c040, 0xf0f0f0], 3)], 'crimson')
    plate(w, x0, y + 1, -46, 'e', ['掉牙梦：两分', '赶考梦：三分', '飞的梦：不卖', ''], 'crimson', 'white')
    # bead curtain, dreaming couch, the ledger
    w.fill(x0, y + 3, -48, x1, y + 3, -48, 'crimson_slab[type=top]')
    for k in range(9): F._d(w, x0 + .25 + .44 * k, y + .5 + .25 * (k % 3), -47.5, ('magenta_stained_glass', 'yellow_stained_glass', 'light_blue_stained_glass')[k % 3], (.05, 3.0 - .25 * (k % 3), .05))
    F.straw_mat(w, x0, y, z0, 'south', 'purple'); F.straw_mat(w, x0 + 1, y, z0, 'south', 'blue'); w.lectern(x1, y, z0, 'south', '梦的账本', '解梦人', ['梦见水：有客。\n\n梦见船：有客，不付钱。\n\n梦见自己醒着：再睡一会儿。', '梦见同一间屋子，门后还是同一间：\n别在里面认床。', '梦见大火：查炉子。\n\n梦见冰：你父亲会带你去看。', '没做梦：半价。'])
    w.set(x1, y, -49, 'barrel[facing=up]'); F.candles(w, x1, y + 1, -49, 4, 'purple'); w.set(-122, y + 4, -46, S('lantern', hanging=True))
    hang(w, -119, y + 2, -48, 'n', ['解梦', '做梦', '改梦', ''], 'crimson', 'yellow', True)
    plate(w, -119, y + 1, -46, 'e', ['噩梦寄存', '过期不退', '', ''], 'crimson', 'yellow')


def alley(w):
    """Leg by leg: arch at the main street, cloth overhead, small stalls of readers, plants, cats."""
    y = G + 1
    for x, f in ((-125, 'west'), (-123, 'east')): w.set(x, y + 4, -29, S('smooth_sandstone_stairs', facing=f, half='top'))
    w.fill(-125, y + 5, -29, -123, y + 5, -29, 'smooth_sandstone'); w.fill(-125, y + 6, -29, -123, y + 6, -29, 'brick_slab'); lantern(w, -124, y + 4, -29); w.set(-125, y + 6, -29, 'potted_fern'); w.set(-125, y + 5, -29, 'smooth_sandstone')
    w.text(-123.5, y + 5.08, -27.97, '解 梦 巷', 1.9, 0, color='#5a2a6a')
    cols = ('purple_wool', 'orange_wool', 'magenta_wool', 'yellow_wool')
    for k, (z, h) in enumerate(((-32.5, 6.2), (-36, 5.4), (-39.4, 6.0))): A.cloth(w, (-125.95, y + h, z), (-122.02, y + h - .5 + (k % 2), z), 2.2, (cols[k], cols[(k + 1) % 4]), .5, 3, .04, 1.1)
    for z, h, k in ((-30.8, 3.9, 0), (-34.3, 3.6, 1), (-37.8, 3.9, 0)):
        A.rope(w, (-126, y + h + .7, z), (-122, y + h + .7, z), .25, 'black_concrete', .025, 3)
        for i, x in enumerate((-125.2, -124.0, -122.9)): F._d(w, x, y + h - .3 + .1 * i, z, ('red_terracotta', 'pearlescent_froglight', 'yellow_terracotta')[(i + k) % 3] if i != 1 else 'pearlescent_froglight', (.26, .34, .26), 20 * i, vr=.8)
        w.set(-124, y + int(h), int(math.floor(z)), 'light[level=13]')
    # reader's table against the hotel wall: cards; a parrot that draws fortunes
    w.set(-125, y, -33, 'barrel[facing=up]'); w.set(-125, y + 1, -33, 'purple_carpet'); pb.put(w, -124.5, y + 1.08, -32.5, 'playing_cards', 90, .18); stool(w, -124.6, y, -31.5); stool(w, -124.55, y, -33.6)
    w.animal(-124.6, y + 1.06, -32.85, 'parrot', -60, '{Variant:3,Sitting:1b,Silent:1b}'); plate(w, -125, y + 1, -34, 'e', ['鹦鹉抽签', '签不准退签', '鹦鹉不退', ''], 'spruce', 'purple')
    w.set(-123, y, -37, 'barrel[facing=up]'); w.set(-123, y + 1, -37, 'magenta_carpet'); F.oil_lamp(w, -122.5, y + 1.07, -36.5, .45); stool(w, -123.3, y, -35.6); plate(w, -123, y + 1, -36, 'w', ['手相', '左手过去', '右手过去', '都过去了'], 'spruce', 'purple')
    hang(w, -125, y + 3, -31, 's', ['看手相', '看眼相', '看相', ''], 'crimson', 'yellow', True); hang(w, -123, y + 3, -39, 's', ['书店', '前面', '左拐右拐', '别做梦'], 'spruce', 'white', True); hang(w, -125, y + 3, -38, 's', ['占卜', '打烊了', '你早该知道', ''], 'crimson', 'yellow', True)
    for x, z, b in ((-125, -30, 'potted_azalea_bush'), (-123, -31, 'decorated_pot'), (-125, -36, 'potted_fern'), (-123, -34, 'potted_flowering_azalea_bush'), (-125, -40, 'decorated_pot[facing=east]'), (-125, -41, 'potted_red_mushroom'), (-117, -51, 'potted_fern'), (-119, -50, 'barrel[facing=up]'), (-119, -44, 'decorated_pot')): w.set(x, y, z, b)
    w.set(-119, y + 1, -50, 'potted_azalea_bush'); cat(w, -123.4, y, -39.4, 'calico', 120)
    A.lamp_wall(w.frame(-120, G + 4, -50, 3), 'aceite'); A.lamp_wall(w.frame(-126, G + 4, -42, 3), 'aceite')
    cells = flora.wall_cells(w, -125, G + 5, -44, -125, G + 10, -36, 'east'); flora.wall_vines(w, cells, .4, 3)
    pb.put(w, -121.0, y + 4.1, -41.4, 'sheets_line', 0, .9)
    for x, z in ((-125, -43), (-117, -44), (-117, -48)): w.set(x, y, z, 'leaf_litter[segment_amount=3]')
    w.sound_spot(-123.5, y + 1, -35, 'place.wind_low', 720, 9, .3)


# ------------------------------------------------------------------ tailor, and the four friends above him
def tailor(w):
    y = G + 2; x0, x1, z0, z1 = -120, -114, -37, -30
    room(w, x0, z0, x1, z1, y, 4, ('stripped_mangrove_wood', 'smooth_sandstone', 'smooth_sandstone', 'cyan_glazed_terracotta'), 'A:tablas_z', 'pale_oak_planks', 'spruce_slab', 'x', 2, 1)
    w.clear(-115, y, -29, -114, y + 2, -29); w.clear(-120, y, -29, -118, y + 2, -29)
    F.shop_shelves(w, -119, y, z0, 'south', 3, 3, 'dark_oak', 'cloth', None); F.wardrobe(w, -117, y, z0, 'south', 'dark_oak', ('red', 'black', 'white'))
    pa.put(w, x0 + .5, y, -33.5, 'sewing_machine', -90); chairs(w, x0 + 1, y, -34, 'w', 'ladder')
    # cutting table: a sleeve, chalk, the tape that has measured everybody
    table(w, -118, y, -33, 2, 2, 'spruce'); bx(w, -117.2, y + 1.05, -32.2, 'green_wool', (1.2, .04, 1.3), 8); bx(w, -117.3, y + 1.09, -32.1, 'white_wool', (.5, .02, .9), -10); thing(w, -116.6, y + 1.08, -32.6, 'shears', .5, 50); bx(w, -117.5, y + 1.1, -31.4, 'yellow_wool', (1.1, .02, .05), 14); bx(w, -116.45, y + 1.05, -31.6, 'red_wool', (.2, .16, .2), 20); thing(w, -117.9, y + 1.08, -32.75, 'paper', .5, 20)
    dummy(w, -119.3, y, -30.6, 'white_wool', 30); bx(w, -119.3, y, -30.6, 'white_wool', (.72, .74, .6), 30); hat(w, -119.3, y + 1.62, -30.6, 'hat_ribbon_straw', 30, 0, .6)
    # seventeen jackets, one cut
    bx(w, -113.75, y + 2.72, -33.5, 'gold_block', (.05, .05, 7.4))
    for k in range(17): coat(w, -113.76, y + 2.3, -36.95 + .435 * k, (0x7c7a4c, 0x8a7f55, 0x6d7148)[k % 3], 90 + (k * 37 % 24 - 12), .62 + .02 * (k * 5 % 9))
    plate(w, x1, y + 3, -34, 'w', ['同一位父亲', '同款十七件', '尺码各异', ''], 'dark_oak', 'yellow'); plate(w, x0, y + 2, -35, 'e', ['军装不钉勋章', '他不要', '', ''], 'dark_oak', 'yellow')
    F.mirror_wall(w, x0, y, -31, 'east', 1, 8, h=36); w.painting(x0, y + 1, -36, 'east', 'macondo:colonel_portrait')
    lantern(w, -117, y + 3, -34); lantern(w, -115, y + 3, -31); light(w, -119, y + 3, -36, 8)
    F.rug(w, -116, -32, -115, -30, y, 'green'); bx(w, -119.4, y, -32.9, 'red_wool', (.3, .3, .3), 30)
    word(w, -117, G + 5.1, -28, 's', '三代裁缝', 1.8, '#f4e7c4'); hang(w, -112, y + 2, -27, 'e', ['裁缝', '丧服加急', '喜服排队', ''], 'mangrove', 'yellow')


def attic(w):
    """Four friends, three beds: books, a typewriter, bottles, the rent."""
    y = G + 7; x0, x1, z0, z1 = -120, -114, -37, -30
    room(w, x0, z0, x1, z1, y, 4, ('stripped_spruce_wood', 'white_terracotta', 'white_terracotta', 'light_blue_terracotta'), {'spruce_planks': 5, 'oak_planks': 2}, 'spruce_planks', 'spruce_slab', 'z', 3, 1)
    w.clear(-117, y, -38, -117, y + 2, -38); w.door(-117, y, -39, 'south', 'mangrove', 'left', False); w.clear(-120, y, -29, -119, y + 2, -29); w.clear(-115, y, -29, -114, y + 2, -29); w.clear(-121, y + 1, -34, -121, y + 2, -34)
    F.bed_simple(w, x0, y, z0, 'south', 'white', 'red'); F.bed_simple(w, x0 + 2, y, z0, 'south', 'white', 'brown'); F.cot(w, x1, y, z0, 'south'); F.hammock(w, -118, y, -33, 'south', 'white', 3.2, True)
    table(w, x1, y, -34, 3, 1, 'spruce', face='w'); pa.put(w, x1 + .5, y + 1.05, -33.5, 'typewriter', 90); sheets(w, [(x1, -35), (x1, -33), (x1, -34)], 5, y + 1.06); F._glass_bottle(w, x1 + .3, y + 1.05, -34.8, 'green'); F._glass_bottle(w, x1 + .6, y + 1.05, -34.6, 'brown'); chairs(w, x1 - 1, y, -34, 'e', 'hide'); w.click(x1 + .5, y + .9, -33.5, 'mac_typewriter', .8, .7)
    heap(w, x0 + 1, y, z0, 1.4); heap(w, x0, y, -34, .7); pb.put(w, x0 + 1.6, y, -31.4, 'chess_board', 30); [F._glass_bottle(w, x0 + .2 + .3 * k, y, -30.3 - .1 * (k % 2), ('green', 'brown', 'orange')[k % 3]) for k in range(4)]
    A.rope(w, (x0, y + 2.9, -35.0), (x1 + 1, y + 2.8, -34.6), .25, 'white_wool', .03, 3); [coat(w, x0 + 1.2 + 1.3 * k, y + 2.4 - .1 * (k % 2), -34.9 + .08 * k, (0xe8e4d8, 0x7f9fc0, 0xd8c8a0, 0xf0f0f0)[k], 0, .7, ('leather_chestplate', 'leather_leggings')[k % 2]) for k in range(4)]
    w.painting(-120, y + 1, z0, 'south', 'macondo:flat_earth_orange'); w.painting(x1, y + 1, -31, 'west', 'macondo:cinema_poster_a'); plate(w, x0 + 3, y + 1, z0, 's', ['四人', '三张床', '轮流写作', ''], 'spruce'); plate(w, -117, y + 1, z1, 'n', ['房租：上月', '房租：上上月', '房租：见背面', ''], 'spruce'); word(w, x0, y + 1.9, -31.9, 'e', '写不出来，\n就先吵一架', .75, '#5a3a78')
    w.set(-116, y + 3, -32, S('lantern', hanging=True)); F.candles(w, x0, y, -33, 2); light(w, -118, y + 3, -31, 8); hat(w, x1 + .85, y + 1.9, -36.2, 'hat_panama', 90, 82); w.set(x1, y, -31, 'barrel[facing=up]'); pa.put(w, x1 + .5, y + 1, -30.5, 'coffee_pot', 30)
    # life on the balcony over the street
    b = G + 7; chairs(w, -113, b, -27, 's', 'hide'); A.rope(w, (-121.5, b + 2.4, -26.4), (-112.4, b + 2.4, -26.4), .2, 'white_wool', .03, 3); [w.block_display(-120.4 + 1.5 * k, b + 1.2, -26.42, c, (1.0, 1.1, .03), extra='{view_range:.8f}') for k, c in enumerate(('white_wool', 'light_blue_wool', 'white_wool'))]


# ------------------------------------------------------------------ cobbler
def cobbler(w):
    y = G + 1; x0, x1 = -110, -106
    w.clear(x0, y, -37, x1, y + 4, -29); deck(w, x0, -37, x1, -34, G, {'packed_mud': 3, 'mud_bricks': 2}); deck(w, x0, -33, x1, -29, G, {'spruce_planks': 4, 'oak_planks': 1}); skin(w, x0, -37, x1, -29, y, ('stripped_mangrove_wood',), 1, 'ew')
    w.replace(x0 - 1, G + 6, -38, x1 + 1, G + 6, -28, 'air', 'spruce_planks'); [w.fill(x0, y + 4, z, x1, y + 4, z, 'spruce_slab[type=top]') for z in (-36, -34, -31, -29)]
    w.fill(x0, y, -33, x1, y + 4, -33, 'birch_planks'); w.fill(x0, y, -33, x1, y, -33, 'stripped_mangrove_wood'); idoor(w, x1, y, -33, 'north', 'mangrove', True)
    boots = [('leather_boots', '{"minecraft:dyed_color":%d}' % c) for c in (0x3a2415, 0x141414, 0x7a4a22, 0x8a1a1a, 0xe8e4d8)]
    for x in (x0, x0 + 1, x0 + 2):
        for k in (1, 2, 3): shelf(w, x, y + k, -32, 's', [boots[int(w.rng.integers(5))] if w.rng.random() < .85 else None for _ in range(3)])
    w.set(x0, y, -32, 'barrel[facing=south]'); w.set(x0 + 1, y, -32, 'spruce_planks'); w.set(x0 + 2, y, -32, 'barrel[facing=south]')
    table(w, x0, y, -30, 2, 1, 'spruce', face='e'); thing(w, x0 + .5, y + 1.07, -29.5, 'leather_boots', .5, 30); thing(w, x0 + .4, y + 1.07, -28.85, 'iron_nugget', .3); thing(w, x0 + .75, y + 1.07, -29.9, 'leather', .4, 60); bx(w, x0 + .3, y + 1.05, -29.9, 'anvil', .32, 30); F.oil_lamp(w, x0 + .75, y + 1.05, -29.2, .45)
    stool(w, x0 + 1.5, y, -29.6); hat(w, x0 + 1.5, y + .53, -29.6, 'hat_straw', 60); w.set(x1, y, -29, 'grindstone[face=floor,facing=west]')
    for k, z in enumerate((-31.6, -30.9, -30.2)): coat(w, x1 + .9, y + 2.4 - .1 * k, z, (0x3a2415, 0x141414, 0x7a4a22)[k], -90, .55, 'leather_boots')
    w.block_display(x1 + .96, y + 1.0, -30.9, 'brown_wool', (.04, .9, 1.4), extra='{view_range:.5f}'); plate(w, x1, y + 3, -31, 'w', ['左脚：今天', '右脚：下周', '跛子优先', ''], 'spruce'); lantern(w, -108, y + 3, -31)
    # behind the shop: bed, stove, the shoes of people who never came back
    F.bed_simple(w, x0, y, -37, 'south', 'white', 'green', 'oak'); F.hearth(w, x0 + 2, y, -37, 'south', False); w.set(x0, y, -34, 'barrel[facing=up]'); F.candles(w, x0, y + 1, -34, 2)
    for k in range(3): shelf(w, x0, y + 1 + k, -35, 'e', [('leather_boots', '{"minecraft:dyed_color":%d}' % (0x6a5a48 + 0x101010 * k)), None if k == 1 else 'leather_boots', None], 'oak')
    plate(w, x0 + 1, y + 2, -34, 'n', ['没人来取的', '战前：四双', '战后：一屋', ''], 'oak'); lantern(w, x0 + 2, y + 3, -36); w.set(x1, y, -35, 'water_cauldron[level=2]')
    hang(w, -111, G + 4, -27, 'e', ['补鞋', '单只也补', '', ''], 'oak') ; w.text(-107.5, G + 5.2, -26.95 - 1.0, '鞋匠', 1.6, 0, color='#5a2015'); bx(w, -109.2, G + 3.02, -27.4, 'spruce_planks', (1.8, .06, .7)); thing(w, -109.7, G + 3.3, -27.5, 'leather_boots', .5, 0, False); thing(w, -108.8, G + 3.3, -27.5, 'golden_boots', .5, 0, False)


# ------------------------------------------------------------------ ice-cream parlour on the corner
def ice(w):
    y = G + 2; x0, x1, z0, z1 = -103, -98, -38, -29
    w.clear(x0, y, z0, x1, y + 4, z1); F.tiles(w, x0, -34, x1, z1, y - 1, 'check', None); w.set(-97, y - 1, -28, 'smooth_quartz'); deck(w, x0, z0, x1, -36, y - 1, {'spruce_planks': 2, 'hay_block': 1})
    w.fill(x0, y, -35, x1, y + 4, -35, 'pink_terracotta'); w.fill(x0, y, -35, x1, y, -35, 'smooth_quartz'); w.fill(x0, y + 4, -35, x1, y + 4, -35, 'light_blue_glazed_terracotta'); idoor(w, x1, y, -35, 'north', 'pale_oak', True)
    lid(w, x0, z0, x1, z1, y + 5, 'pale_oak_planks', 'cherry_slab', 'x', 3, 1); w.fill(x0, y + 5, z0, x1, y + 5, z1, 'pale_oak_planks')
    # churns, tubs of ice, cones
    for x, c in ((-103, 0xE08030), (-102, 0xF0B0C0), (-101, 0x90C060)):
        w.set(x, y, -34, 'barrel[facing=up]'); bx(w, x + .5, y + 1, -33.5, 'packed_ice', (.8, .1, .8)); bx(w, x + .5, y + 1.02, -33.5, 'iron_block', (.46, .26, .46)); bx(w, x + .5, y + 1.24, -33.5, {0xE08030: 'orange_wool', 0xF0B0C0: 'pink_wool', 0x90C060: 'lime_wool'}[c], (.4, .1, .4), 20)
    shelf(w, -103, y + 2, -34, 's', ['bowl', 'bowl', 'bowl'], 'cherry'); shelf(w, -102, y + 2, -34, 's', ['honey_bottle', F.bottle(0xE05050), F.bottle(0xF0C030)], 'cherry'); shelf(w, -101, y + 2, -34, 's', [F.bottle(0x60B040), 'glass_bottle', 'sweet_berries'], 'cherry'); w.painting(-100, y + 1, -34, 'south', 'macondo:ice_factory_poster')
    word(w, -101.5, y + 3.05, -34, 's', '芒果 · 番石榴 · 芭蕉 · 昨天剩的', .75, '#8a2a4a')
    people.put(w, -101.8, y, -32.4, 'townswoman_a', yaw=-20, hat=False)
    F.table_round(w, -99, y, -33, 'pale_oak', None, 16, 14); F.table_round(w, -102, y, -30, 'pale_oak', None, 16, 14); chairs(w, -99, y, -34, 's', 'bentwood'); chairs(w, -98, y, -33, 'w', 'bentwood'); chairs(w, -101, y, -30, 'w', 'bentwood'); chairs(w, -102, y, -29, 'n', 'bentwood')
    people.put(w, -99.6, y, -31.2, 'child_boy', yaw=100)
    for x, z, c in ((-98.4, -32.4, 'pink_wool'), (-101.5, -29.5, 'orange_wool')): bx(w, x, y + .88, z, 'flower_pot', .3); bx(w, x, y + .98, z, c, .13, 40)
    F.fan(w, -101, y + 4, -32); lantern(w, -99, y + 3, -31); light(w, -102, y + 3, -30, 11); w.set(x0, y, z1, 'potted_azalea_bush'); w.sound_spot(-101, y + 3, -32, 'event.fan_hum', 320, 8, .5)
    # behind: the block itself, that people once paid thirty reales to see
    w.fill(-103, y, -38, -101, y, -37, 'spruce_slab[type=bottom]'); pa.put(w, -101.55, y + .5, -36.95, 'ice_block', 0, .95); w.click(-101.6, y, -37, 'mac_ice', 2.2, 2.0); w.set(-99, y, -38, 'snow_block'); w.set(-99, y + 1, -38, 'packed_ice'); w.set(-98, y, -38, 'blue_ice'); F.tool_rack(w, -102, y + 2, -38, 'south', 2, ('iron_pickaxe', 'iron_axe', 'iron_shovel')); lantern(w, -100, y + 3, -37)
    plate(w, -99, y + 2, -38, 's', ['从前看一眼', '三十里亚尔', '如今吃一勺', '五分'], 'cherry'); light(w, -102, y + 3, -37, 8)
    w.text(-101, y + 3.1, -26.95, '冰 淇 淋', 2.3, 0, color='#c2436b'); w.text(-95.95, y + 3.1, -33.5, '雪 糕', 2.3, -90, color='#c2436b')


# ------------------------------------------------------------------ dispensary of the one pill
def doctor(w):
    y = G + 2; x0, x1, z0, z1 = -103, -98, -51, -42
    w.clear(x0, y, z0, x1, y + 3, z1); skin(w, x0, z0, x1, z1, y, ('cyan_terracotta', 'smooth_quartz', 'smooth_quartz', 'light_blue_terracotta'), 4)
    w.door(-97, y, -44, 'west', 'pale_oak', 'left', False); w.set(-97, y + 2, -44, 'light_blue_stained_glass_pane'); w.clear(-97, y, -49, -97, y + 2, -48); w.clear(-101, y + 1, -52, -101, y + 2, -52)
    F.tiles(w, x0, -44, x1, z1, y - 1, 'blue', None); F.tiles(w, x0, z0, x1, -46, y - 1, 'check', None); w.fill(x0, y, -45, x1, y + 3, -45, 'smooth_quartz'); w.fill(x0, y, -45, x1, y, -45, 'cyan_terracotta'); idoor(w, -100, y, -45, 'north', 'pale_oak', True)
    lid(w, x0, z0, x1, z1, y + 4, 'pale_oak_planks', 'pale_oak_slab', 'x', 3, 1)
    # waiting room
    F.bench(w, -102, y, z1, 'north', 3, 'waiting', 'oak'); hat(w, -101.4, y + .5, z1 + .45, 'hat_straw', 20); plate(w, x0, y + 1, -43, 'e', ['疟疾：蓝片', '花柳：蓝片', '便秘：蓝片', '其他：蓝片'], 'pale_oak'); w.painting(-102, y + 1, z1, 'north', 'macondo:company_poster'); lantern(w, -101, y + 3, -43); w.set(x1, y, z1, 'potted_fern')
    # consulting room: the big jar
    F.shop_shelves(w, -102, y, z0, 'south', 2, 3, 'pale_oak', 'pharmacy'); w.set(x1, y, z0, 'smooth_quartz'); bx(w, x1 + .5, y + 1, z0 + .5, 'glass', (.8, 1.2, .8)); bx(w, x1 + .5, y + 1.02, z0 + .5, 'light_blue_concrete_powder', (.7, .9, .7)); bx(w, x1 + .5, y + 2.2, z0 + .5, 'spruce_planks', (.7, .08, .7)); plate(w, x1 - 1, y + 2, z0, 's', ['蓝片', '人人有份', '病病有效', ''], 'pale_oak', 'blue')
    F.hospital_bed(w, x0, y, -47, 'east'); w.painting(x0, y + 1, -49, 'east', 'macondo:anatomy_chart'); table(w, x1, y, -48, 2, 1, 'oak', face='w'); F.scales(w, x1 + .5, y + 1.05, -48.3, .8); pa.put(w, x1 + .45, y + 1.05, -47.1, 'magnifying_glass', 90, .3); sheets(w, [(x1, -48)], 2, y + 1.06); chairs(w, x1 - 1, y, -47, 'e', 'hide', 'oak')
    for k, (t, s) in enumerate((('布', 1.7), ('恩 迪', 1.1), ('亚 上 校', .7), ('看 得 清 就 没 病', .4))): word(w, -101.6, y + 2.35 - (0, .32, .54, .7)[k], -45, 'n', t, s, '#202020')
    for k in range(5): F._glass_bottle(w, x0 + .3 + .3 * k, y, -50 + .1 + .15 * (k % 2) + 1, 'white')
    F.fan(w, -101, y + 3, -48); light(w, -100, y + 3, -47, 12); lantern(w, -102, y + 3, -50)
    word(w, -97, y + 3.05, -45.9, 'e', '诊所', 1.8, '#2a3a5a'); plate(w, -96, y + 1, -46, 'e', ['疼在哪里', '不必细说', '', ''], 'pale_oak', 'blue')



# ------------------------------------------------------------------ Hotel de Jacob
def head(w, pts, zmin, xs, y0):
    """Straight stairs climbing north: xs columns, first step at (y0, zmin + n - 1)."""
    for i in range(pts):
        for x in xs: w.set(x, y0 + i, zmin - i, 'dark_oak_stairs[facing=north]'); i and w.set(x, y0 + i - 1, zmin - i, 'dark_oak_stairs[facing=south,half=top]')


def hotel_ground(w):
    y = G + 2; f = y - 1; cream = ('stripped_mangrove_wood', 'smooth_sandstone', 'smooth_sandstone', 'yellow_glazed_terracotta')
    # shell of rooms: lobby and court are one space, parted by columns
    w.clear(-145, y, -50, -128, y + 3, -30); skin(w, -145, -50, -128, -30, y, cream, 4)
    w.fill(-145, y + 4, -50, -128, y + 4, -30, 'spruce_planks')
    for x in (-143, -141): w.fill(x, y + 3, -45, x, y + 3, -30, 'dark_oak_slab[type=top]')
    def wall(x0, z0, x1, z1, cols=cream):
        for i, s in enumerate(rows(cols, 4)): w.fill(x0, y + i, z0, x1, y + i, z1, s)
    wall(-145, -46, -140, -46); wall(-139, -50, -139, -46, cream); wall(-133, -50, -133, -38); wall(-139, -37, -128, -37); wall(-139, -36, -139, -30); wall(-132, -46, -128, -46); wall(-145, -37, -140, -37)
    # openings of the shell seen from inside
    w.clear(-146, y, -41, -146, y + 2, -40); [w.clear(-146, y + 1, z, -146, y + 2, z + 1) for z in (-50, -46, -36, -32)]; w.set(-146, y + 1, -46, 'smooth_sandstone'); w.set(-146, y + 2, -46, 'smooth_sandstone')
    w.clear(-133, y, -29, -132, y + 2, -29); [w.clear(x, y, -29, x + 1, y + 2, -29) for x in (-138, -129)]; w.clear(-144, y + 1, -29, -143, y + 2, -29); w.clear(-130, y, -51, -130, y + 2, -51); w.clear(-143, y + 1, -51, -142, y + 2, -51); [w.clear(-127, y + 2, z, -127, y + 2, z) for z in (-48, -44)]
    # lobby
    F.tiles(w, -145, -45, -140, -38, f, 'sun', None); F.tiles(w, -139, -45, -134, -38, f, 'star', None); w.fill(-139, f, -46, -134, f, -46, 'polished_andesite')
    for z in (-45, -42, -39): w.fill(-139, y, z, -139, y + 3, z, 'sandstone_wall'); w.set(-139, y + 3, z, 'smooth_sandstone')
    w.set(-139, y + 3, -44, 'smooth_sandstone_stairs[facing=north,half=top]'); w.set(-139, y + 3, -43, 'smooth_sandstone_stairs[facing=south,half=top]'); w.set(-139, y + 3, -41, 'smooth_sandstone_stairs[facing=north,half=top]'); w.set(-139, y + 3, -40, 'smooth_sandstone_stairs[facing=south,half=top]')
    F.counter(w, -143, y, -44, 'south', 4, 'dark_oak'); people.put(w, -142.4, y, -44.55, 'west_jacob', yaw=0); F.prop(w, -141.4, y + 1.08, -43.5, 'candlestick', .4); bx(w, -143.0, y + 1.08, -43.4, 'bell', .4); w.click(-143, y + 1, -43.4, 'mac_hotelbell', .6, .6); pa.put(w, -144.3, y + 1.08, -43.5, 'book_stack', 20, .35); leaf(w, -142.2, y + 1.1, -43.4, 10, .5)
    F.rug(w, -144, -42, -141, -39, y, 'persian')
    for k in range(8):                                                             # eight keys, one for every room
        X = -144.5 + 1.0 * (k % 4) + .1; Y = y + 2.35 - .75 * (k // 4); w.item_display(X, Y, -44.93, 'tripwire_hook', .42, 0, 0, 'fixed', '{}', '{view_range:.4f}') if k != 4 else None; word(w, X + .3, Y - .02, -45, 's', '一二三四五六七八'[k], .6, '#5a2a10')
    word(w, -143, y + 2.75, -45, 's', '雅 各 酒 店', 1.5, '#8a1a1a'); plate(w, -140, y + 2, -45, 's', ['客满时', '有空房', '空房时', '客满'], 'dark_oak', 'yellow')
    F.chandelier(w, -142, y + 3, -41, 'brass', 0, 6); w.lectern(-145, y, -39, 'east', '住客登记簿', '雅各', ['一号：圣像推销员。圣像付半价。\n\n二号：赫伯特先生。行李：气球一只，占满楼梯。\n\n三号：法国太太。箱子十一口，人一位。', '四号：测量员。量过床，说短了。\n\n五号：一位先生。住了四十年，没人见过他。\n\n六号：牙医。请勿深夜敲门喊疼。', '七号：斗鸡客。鸡另开一间。\n\n八号：律师十位，西装一个样，胡子三副。\n\n备注：毯子会飞的，请系好。'])
    F.plant(w, -145, y, -42, 'palm'); F.prop(w, -140.6, y, -38.6, 'trunk_stack', 1.35, -160); w.painting(-141, y + 1, -38, 'north', 'macondo:company_poster'); w.painting(-144, y + 2, -38, 'north', 'macondo:station_clock'); w.painting(-145, y + 2, -43, 'east', 'macondo:timetable')
    # court: palm, basin, birds
    w.clear(-138, y + 4, -44, -135, y + 9, -38); w.fill(-137, f, -42, -136, f, -40, 'coarse_dirt'); w.walls(-138, y, -43, -135, y, -39, 'smooth_sandstone_slab')
    for x, z, h in ((-137, -42, 9), (-136, -42, 7), (-136, -40, 8)):                                      # bamboo grows through both floors, a heron stands in the pool under it
        for k in range(h): w.set(x, y + k, z, S('bamboo', age=1 if k < h - 3 else 0, leaves='none' if k < h - 4 else 'small' if k < h - 2 else 'large', stage=0))
    for x, z in ((-137, -41), (-136, -41), (-137, -40)): w.set(x, f, z, 'water'); w.set(x, f - 1, z, 'dark_prismarine')
    w.set(-137, y, -40, 'lily_pad')
    F.birdcage(w, -138, y + 3, -45, bird=0); F.birdcage(w, -135, y + 3, -45, bird=3); F.birdcage(w, -134, y + 3, -39, bird=2); F.rocking_chair(w, -134, y, -43, 'west', -10); F.table_round(w, -134, y, -42, 'dark_oak', 'white', 14, 12); pa.put(w, -133.5, y + .8, -41.5, 'coffee_pot', 60)
    F.plant(w, -134, y, -40, 'flowering_azalea_bush'); F.plant(w, -138, y, -38, 'fern'); w.painting(-134, y + 1, -44, 'west', 'macondo:ice_factory_poster')
    # stairs in the axis of the court, luggage under them
    head(w, 5, -46, (-137, -136), y); w.clear(-137, y + 4, -49, -136, y + 4, -46); w.fill(-138, y, -50, -138, y + 3, -50, 'smooth_sandstone'); pa.put(w, -137.5 - .9, y, -47.6, 'suitcase', 90)
    w.clear(-139, y, -48, -139, y + 2, -48); w.door(-139, y, -48, 'west', 'mangrove', 'left', False); w.set(-139, y + 2, -48, 'acacia_trapdoor[facing=west,open=true]')
    w.clear(-133, y, -48, -133, y + 1, -48); w.door(-133, y, -48, 'east', 'mangrove', 'left', True)
    # Jacob's office
    F.rug(w, -144, -49, -142, -48, y, 'blue'); F.desk(w, -142, y, -47, 'north', items=('oil_lamp',)); chairs(w, -142, y, -48, 's', 'velvet', 'dark_oak', seat='green'); F.safe(w, -145, y, -50, 'south'); F.filing_cabinet(w, -140, y, -50, 'south', 3, 'dark_oak_planks')
    pa.put(w, -144.6, y, -47.4, 'water_pipe', 60); w.painting(-141, y + 1, -50, 'south', 'minecraft:plant'); plate(w, -145, y + 2, -47, 'e', ['忘带的东西', '伞：六把', '丈夫：两位', ''], 'dark_oak', 'yellow'); lantern(w, -143, y + 3, -48); shelf(w, -145, y + 2, -48, 'e', ['clock', 'spyglass', 'goat_horn'], 'dark_oak')


def hotel_salon(w):
    """Writing room on the corner, pool room on the street, dining room and kitchen."""
    y = G + 2; f = y - 1
    deck(w, -145, -36, -140, -30, f, 'A:tablas'); w.clear(-143, y, -37, -142, y + 2, -37); w.set(-143, y + 2, -37, 'smooth_sandstone_stairs[facing=west,half=top]'); w.set(-142, y + 2, -37, 'smooth_sandstone_stairs[facing=east,half=top]')
    F.rug(w, -144, -35, -141, -32, y, 'blue'); F.sofa(w, -140, y, -34, 'west', 3, 'blue'); F.table_round(w, -142, y, -34, 'dark_oak', None, 16, 9); leaf(w, -141.6, y + .58, -33.4, 20, .5, 'paper'); pa.put(w, -141.3, y + .57, -33.8, 'coffee_cup', 0)
    F.piano(w, -141, y, -30, 'north'); F.desk(w, -145, y, -34, 'east', items=('oil_lamp',)); chairs(w, -144, y, -34, 'w', 'cane', 'dark_oak'); sash(w, -145, y, -32, 'e', 2, 4, 'blue', .4); w.set(-145, y, -30, 'potted_fern')
    plate(w, -140, y + 2, -36, 's', ['写信室', '信封自备', '真话自便', ''], 'dark_oak', 'yellow'); w.painting(-140, y + 2, -33, 'west', 'minecraft:sunset'); lantern(w, -142, y + 3, -33); hat(w, -140.4, y + .55, -32.7, 'hat_panama', 0)
    # pool room: open day and night
    deck(w, -138, -36, -128, -30, f, {'spruce_planks': 4, 'dark_oak_planks': 3}); skin(w, -138, -36, -128, -30, y, ('stripped_dark_oak_wood', 'lime_terracotta', 'smooth_sandstone', 'stripped_dark_oak_wood[axis=x]'), 4, 'n'); [w.fill(x, y + i, -36, x, y + i, -30, s) for x in (-139, -127) for i, s in enumerate(('stripped_dark_oak_wood', 'lime_terracotta', 'smooth_sandstone', 'stripped_dark_oak_wood[axis=z]'))]
    [w.fill(x, y + i, -29, x + 0, y + i, -29, s) for x in (-136, -135, -134, -131, -130) for i, s in enumerate(('stripped_dark_oak_wood', 'lime_terracotta', 'smooth_sandstone', 'stripped_dark_oak_wood[axis=x]'))]
    F.billiard_table(w, -134, y, -34, 'south'); F.cue_rack(w, -136, y, -36, 'south'); [w.fill(x, y + 3, -36, x, y + 3, -30, 'dark_oak_slab[type=top]') for x in (-137, -133, -129)]
    for x in (-134, -132): w.set(x, y + 3, -33, 'iron_chain[axis=y]'); bx(w, x + .5, y + 2.75, -32.5, 'waxed_oxidized_copper', (.8, .1, .8)); bx(w, x + .5, y + 2.6, -32.5, 'pearlescent_froglight', .22); w.set(x, y + 2, -33, 'light[level=14]')
    people.put(w, -135.9, y, -32.6, 'soldier', yaw=-90, hand='{id:"minecraft:stick",count:1}'); people.put(w, -131.2, y, -31.4, 'worker', yaw=130, hand='{id:"minecraft:stick",count:1}')
    F.bar_back(w, -128, y, -33, 'west', 3, 'dark_oak'); w.set(-129, y, -36, 'barrel[facing=up]'); mug(w, -128.5, y + 1, -35.5); w.set(-128, y, -36, 'barrel[facing=up]'); pa.put(w, -127.5, y + 1, -35.5, 'gramophone', 60); w.click(-127.5, y + 1, -35.5, 'mac_gramophone', .9, 1)
    bench(w, -138, -35, -138, -32, y, 'e', 'dark_oak'); hat(w, -137.4, y + .55, -33.6, 'hat_kepi', 40); hat(w, -137.4, y + .55, -32.6, 'hat_straw', 200); plate(w, -138, y + 1, -36, 's', ['昼夜营业', '罢工不停', '开枪请', '到街上'], 'dark_oak', 'yellow'); word(w, -132.8, y + 2.35, -36, 's', '兵：正正  工人：正正一', .9, '#efe6c8'); w.painting(-130, y + 1, -36, 'south', 'macondo:cinema_poster_a')
    w.sound_spot(-133, y + 1, -33, 'place.crowd_market', 720, 8, .25)
    # dining room and kitchen
    F.tiles(w, -132, -45, -128, -38, f, 'diamond', None); w.clear(-133, y, -41, -133, y + 2, -40); w.set(-133, y + 2, -41, 'smooth_sandstone_stairs[facing=north,half=top]'); w.set(-133, y + 2, -40, 'smooth_sandstone_stairs[facing=south,half=top]')
    F.table(w, -130, y, -43, 'south', 3, 2, 'dark_oak', 'cloth', 'white')
    for x in (-131, -129): chairs(w, x, y, -44, 's', 'cane', 'dark_oak'); chairs(w, x, y, -41, 'n', 'cane', 'dark_oak')
    for x, z in ((-130.5, -42.6), (-128.5, -42.6), (-130.5, -41.4), (-128.5, -41.4)): pa.put(w, x, y + 1.06, z, 'plate_setting', 180 if z < -42 else 0, .38)
    pa.put(w, -129.5, y + 1.06, -42, 'soup_tureen', 20); F.sideboard(w, -130, y, -38, 'north', 'dark_oak', 3, False); F.prop(w, -128.4, y + 1.1, -37.5, 'banana_bunch', .5); lantern(w, -130, y + 3, -42); w.painting(-128, y + 1, -40, 'west', 'minecraft:plant'); plate(w, -131, y + 2, -38, 'n', ['今日菜单', '汤', '另一种汤', '续汤'], 'dark_oak', 'yellow'); w.set(-128, y, -45, 'potted_flowering_azalea_bush')
    deck(w, -132, -50, -128, -47, f, 'A:cocina'); idoor(w, -132, y, -46, 'south', 'mangrove', True)
    w.fill(-129, y, -50, -128, y, -50, 'mud_bricks'); w.set(-129, y + 1, -50, 'campfire[lit=true,facing=south]'); w.set(-128, y + 1, -50, 'water_cauldron[level=3]'); w.fill(-129, y + 3, -50, -128, y + 3, -50, 'bricks'); w.set(-128, y, -48, 'barrel[facing=up]'); w.set(-128, y, -47, 'barrel[facing=up]'); pa.put(w, -127.5, y + 1, -46.6, 'bread_basket', 80); thing(w, -127.6, y + 1.02, -47.5, 'cod', .5, 60); shelf(w, -131, y + 2, -50, 's', ['bowl', 'honey_bottle', 'bowl'])
    w.set(-132, y, -50, 'decorated_pot'); w.set(-131, y, -50, 'composter[level=5]'); F.prop(w, -130.5, y + 3.9, -47.6, 'banana_stem', 1.1, 20, True); F.prop(w, -128.6, y + 3.9, -47.4, 'fish_string', .9, 90, True); lantern(w, -130, y + 3, -48)


def hotel_upper(w):
    y = G + 7; W = 'white_terracotta'
    w.clear(-145, y, -50, -128, y + 3, -30)
    cream = ('stripped_spruce_wood', 'smooth_sandstone', 'smooth_sandstone', 'orange_terracotta')
    skin(w, -145, -50, -128, -30, y, cream, 4); w.fill(-139, y - 1, -50, -134, y - 1, -30, 'spruce_planks'); w.clear(-138, y - 1, -44, -135, y - 1, -38); w.clear(-137, y - 1, -49, -136, y - 1, -46); w.set(-137, y - 1, -50, 'dark_oak_stairs[facing=north]'); w.set(-136, y - 1, -50, 'dark_oak_stairs[facing=north]')
    for x in (-140, -133):
        for i, s in enumerate(rows(cream, 4)): w.fill(x, y + i, -50, x, y + i, -30, s)
    # railings of the gallery: thin leaves on the edge of the void
    for z in range(-44, -37): w.set(-139, y, z, 'mangrove_trapdoor[facing=west,open=true]'); w.set(-134, y, z, 'mangrove_trapdoor[facing=east,open=true]')
    for x in range(-138, -134): w.set(x, y, -45, 'mangrove_trapdoor[facing=north,open=true]') if x in (-138, -135) else None; w.set(x, y, -37, 'mangrove_trapdoor[facing=south,open=true]')
    for x in (-138, -135): w.fill(x, y, -48, x, y, -46, 'mangrove_trapdoor[facing=%s,open=true]' % ('west' if x == -138 else 'east'))
    for z in (-46, -38): lantern(w, -139, y + 3, z)
    lantern(w, -134, y + 3, -42); lantern(w, -137, y + 3, -34); lantern(w, -134, y + 3, -48)
    w.fill(-134, y, -50, -134, y + 3, -50, 'ladder[facing=south]'); w.set(-134, y + 4, -50, 'ladder[facing=south]')
    # upper hall with the door to the balcony
    F.rug(w, -138, -35, -135, -32, y, 'persian'); F.rocking_chair(w, -139, y, -33, 'east', 10); F.rocking_chair(w, -134, y, -34, 'west', -14); F.table_round(w, -137, y, -34, 'dark_oak', None, 16, 9); pb.put(w, -136.5, y + .57, -33.5, 'chess_board', 0); w.clear(-137, y, -29, -136, y + 2, -29); F.plant(w, -139, y, -30, 'fern'); w.painting(-139, y + 1, -35, 'east', 'macondo:map_of_macondo'); pa.put(w, -133.4 - .2, y, -30.5, 'telescope', 20)
    w.clear(-137, y + 1, -51, -136, y + 2, -51)
    # doors with numbers
    for k, (x, z) in enumerate(((-140, -48), (-140, -43), (-140, -37), (-140, -32), (-133, -48), (-133, -43), (-133, -37), (-133, -32))):
        west = x == -140; idoor(w, x, y, z, 'west' if west else 'east', 'mangrove', k in (1, 2, 5, 6)); word(w, x + (1 if west else 0), y + 2.1, z + 1.35 if z != -48 else z - .3, 'e' if west else 'w', '一二三四五六七八'[k], 1.3, '#8a1a1a')
        word(w, x + (1 if west else 0), y + 1.8, z + 1.35 if z != -48 else z - .3, 'e' if west else 'w', ('圣像', '气球', '法国太太', '测量', '没人见过', '牙医', '斗鸡', '律师')[k], .5, '#5a3a1c')
    # partitions and colours of the eight rooms
    P = [(('stripped_mangrove_wood', 'light_blue_terracotta', 'light_blue_terracotta', 'yellow_terracotta'), 'A:tablas'), (('stripped_warped_hyphae', 'smooth_sandstone', 'smooth_sandstone', 'orange_glazed_terracotta'), {'oak_planks': 3, 'spruce_planks': 1}),
         (('stripped_crimson_hyphae', 'pink_terracotta', 'pink_terracotta', 'white_terracotta'), {'spruce_planks': 3, 'oak_planks': 1}), (('stripped_spruce_wood', 'lime_terracotta', 'smooth_sandstone', 'green_terracotta'), 'A:tablas_z'), (('light_gray_terracotta', 'mushroom_stem', 'mushroom_stem', 'light_gray_terracotta'), {'spruce_planks': 1}),
         (('cyan_terracotta', 'smooth_quartz', 'smooth_quartz', 'light_blue_glazed_terracotta'), {'spruce_planks': 1}), (('stripped_dark_oak_wood', 'yellow_terracotta', 'yellow_terracotta', 'red_terracotta'), {'oak_planks': 1, 'spruce_planks': 3}), (('stripped_dark_oak_wood', 'white_terracotta', 'white_terracotta', 'black_terracotta'), {'dark_oak_planks': 2, 'spruce_planks': 3})]
    B = [(-145, -50, -141, -47), (-145, -45, -141, -41), (-145, -39, -141, -35), (-145, -33, -141, -30), (-132, -50, -128, -47), (-132, -45, -128, -41), (-132, -39, -128, -35), (-132, -33, -128, -30)]
    for (cols, fl), (x0, z0, x1, z1) in zip(P, B):
        skin(w, x0, z0, x1, z1, y, cols, 4, 'ns' + ('w' if x0 == -145 else 'e'))
        q = x1 + 1 if x0 == -145 else x0 - 1
        deck(w, x0, z0, x1, z1, y - 1, {k: v for k, v in fl.items() if v} if isinstance(fl, dict) else fl); lid(w, x0, z0, x1, z1, y + 4, 'spruce_planks'); [w.fill(x0, y + 3, z, x1, y + 3, z, 'spruce_slab[type=top]') for z in range(z0 + 1, z1 + 1, 2)]
    for z in (-46, -40, -34):                                        # wooden partitions, one kind for the whole floor
        for a, b in ((-145, -141), (-132, -128)): [w.fill(a, y + i, z, b, y + i, z, s) for i, s in enumerate(('stripped_spruce_wood', 'birch_planks', 'birch_planks', 'stripped_dark_oak_wood[axis=x]'))]
    for x in (-140, -133):                                           # partitions end behind the wall of the gallery
        for z in (-46, -40, -34): [w.set(x, y + i, z, s) for i, s in enumerate(rows(cream, 4))]
    # openings to terrace, balcony and alley again
    for z in (-49, -43, -37, -32): w.clear(-146, y, z, -146, y + 2, z); w.clear(-127, y + 1, z, -127, y + 2, z)
    for x in (-143, -130): w.clear(x, y, -29, x, y + 2, -29)
    w.clear(-138, y + 3, -44, -135, y + 4, -38)


def hotel_rooms(w):
    y = G + 7
    # 1 dealer in saints
    F.cot(w, -145, y, -50, 'south'); pb.put(w, -143.4, y, -49.3, 'saint_joseph_whole', 10); pb.put(w, -142.3, y, -49.45, 'virgin', -10); pb.put(w, -141.5, y, -49.3, 'saint_joseph_whole', -30, .5)
    for k in range(3): pb.put(w, -144.6 + .5 * k, y, -46.4, 'virgin', 180, .22 + .04 * k); 
    w.set(-142, y, -47, 'barrel[facing=up]'); pb.put(w, -141.5, y + 1, -46.5, 'crucifix', 180, .3); plate(w, -143, y + 1, -47, 'n', ['圣约瑟：空心', '圣母：实心', '买二送一', ''], 'dark_oak', 'yellow'); lantern(w, -143, y + 2, -49)
    # 2 Mr Herbert: a balloon in the luggage, a banana on the scale
    F.bed_simple(w, -145, y, -41, 'east', 'white', 'light_blue', 'dark_oak'); table(w, -142, y, -45, 2, 1, 'dark_oak'); F.scales(w, -141.55, y + 1.05, -44.55, 1.0); F.prop(w, -141.3, y + 1.32, -44.5, 'banana_bunch', .3, 30); F.prop(w, -140.6, y + 1.05, -44.3, 'magnifying_glass', .45, 20); leaf(w, -141.0, y + 1.07, -44.25, 30, .4, 'writable_book'); w.click(-141.3, y + 1.1, -44.5, 'mac_banana', 1.2, .8)
    people.put(w, -141.7, y, -43.3, 'mr_herbert', yaw=175, hand=False); w.painting(-142, y + 2, -45, 'south', 'macondo:butterflies_case'); pb.put(w, -143.3, y, -44.4, 'umbrella_closed', 20)
    plate(w, -145, y + 2, -44, 'e', ['载人气球', '乘客至今：零', '本地人坐过', '更好的'], 'dark_oak', 'yellow'); plate(w, -142, y + 1, -41, 'n', ['香蕉一根', '弯度：合格', '滋味：可疑', '结论：大事'], 'dark_oak', 'yellow'); lantern(w, -143, y + 2, -42); F.rug(w, -143, -43, -142, -42, y, 'green')
    # 3 a lady from France and her eleven trunks
    F.bed_canopy(w, -145, y, -39, 'south', 'dark_oak', 'white', 'red', 'pink'); F.prop(w, -141.5, y, -38.4, 'trunk_stack', 1.4, -60); pa.put(w, -141.4, y, -34.7, 'suitcase', 200); pa.put(w, -142.2, y, -34.5, 'suitcase', 160); F.chest_of_drawers(w, -144, y, -35, 'north', 'dark_oak', 2, True); hat(w, -140.95, y + 1.9, -36.0, 'hat_plume', -90, 82); F.rug(w, -143, -37, -142, -36, y, 'rose'); lantern(w, -143, y + 2, -36)
    plate(w, -142, y + 1, -39, 's', ['香水十一瓶', '行李十一口', '丈夫：在途', ''], 'crimson', 'pink')
    # 4 the surveyor
    F.cot(w, -145, y, -33, 'south'); table(w, -142, y, -33, 2, 1, 'oak'); thing(w, -141.5, y + 1.06, -32.5, 'map', .6, 10); thing(w, -140.8, y + 1.07, -32.4, 'filled_map', .5, -20); thing(w, -141.0, y + 1.09, -32.7, 'compass', .3); pa.put(w, -141.6, y, -30.6, 'telescope', 200, .8); w.painting(-143, y + 1, -33, 'south', 'minecraft:plant')
    A.rope(w, (-144.9, y + 1.2, -31.4), (-140.1, y + 1.25, -31.2), .1, 'yellow_wool', .03, 2); plate(w, -141, y + 2, -33, 's', ['床：短三寸', '街：歪两度', '河：须搬家', ''], 'oak'); lantern(w, -143, y + 2, -32); w.set(-145, y, -30, 'barrel[facing=up]'); thing(w, -144.5, y + 1.02, -29.5, 'spyglass', .4, 40)
    # 5 the guest nobody has seen
    F.bed_simple(w, -128, y, -50, 'south', 'white', 'gray', 'dark_oak'); F.side_table(w, -129, y, -50, 'south', 'dark_oak', 'drawer', 'candlestick'); pinned(w, -131, y + 1, -50, 's', 'clock'); w.set(-132, y + 3, -47, 'cobweb'); w.set(-128, y + 3, -47, 'cobweb'); thing(w, -130.3, y + .01, -48.4, 'leather_boots', .5, 20); chairs(w, -131, y, -47, 'n', 'cane', 'dark_oak'); coat(w, -130.5, y + .95, -46.4, 0x20242c, 180, .7); hat(w, -130.5, y + 1.35, -46.5, 'hat_panama', 180, 0, .6); leaf(w, -128.4, y + .95, -49.4, 20); plate(w, -130, y + 2, -50, 's', ['请勿打扰', '他很安静', '房费照付', ''], 'dark_oak', 'white'); lantern(w, -130, y + 2, -47, 0, 'soul_lantern')
    # 6 travelling dentist
    F.barber_chair(w, -130, y, -43, 'west', 'red'); table(w, -131, y, -45, 2, 1, 'spruce', 'cloth'); [pb.put(w, -130.8 + .42 * k, y + 1.06, -44.6 + .1 * (k % 2), 'dentures_glass', 20 * k, .2) for k in range(4)]; thing(w, -130.2, y + 1.07, -44.25, 'shears', .35, 40); F.cot(w, -128, y, -45, 'south'); w.painting(-130, y + 1, -41, 'north', 'macondo:anatomy_chart'); plate(w, -129, y + 1, -41, 'n', ['拔牙：一牙', '一比索', '拔错：', '免费再拔'], 'spruce'); pa.put(w, -131.4, y, -41.3, 'suitcase_gypsy', 170, .55); F.oil_lamp(w, -129.3, y + 1.06, -44.6, .45); lantern(w, -130, y + 2, -42)
    # 7 cockfighter
    F.bed_simple(w, -128, y, -39, 'south', 'white', 'red'); 
    for k, x in enumerate((-131.4, -130.2)): w.set(int(math.floor(x)), y, -39, 'hay_block'); pb.put(w, x + .1, y + 1, -38.5, 'rooster_fighting', 60 - 120 * k)
    w.set(-130, y, -38, 'air'); pb.put(w, -128.7, y, -35.6, 'cockpit_scale', 160, .6); table(w, -131, y, -35, 2, 1, 'spruce', face='n'); pb.put(w, -130.8 - .4, y + 1.05, -34.6, 'money_bundle', 170); pb.put(w, -131.6, y + 1.05, -34.5, 'playing_cards', 200, .16); thing(w, -130.7, y + 1.07, -34.3, 'iron_nugget', .35); plate(w, -129, y + 2, -39, 's', ['红的：三胜', '黑的：两胜', '汤：一胜', ''], 'spruce'); lantern(w, -130, y + 2, -36); sheets(w, [(-130, -36)], 2, y + .02, ('wheat_seeds',), .35)
    # 8 ten lawyers in one suit
    F.bed_simple(w, -128, y, -33, 'south', 'white', 'black', 'dark_oak'); bx(w, -130.4, y + 2.62, -32.62, 'gold_block', (3, .05, .05)); [coat(w, -131.7 + .32 * k, y + 2.22, -32.7 + .01 * k, 0x15151c, 8, .66) for k in range(9)]; table(w, -131, y, -30, 2, 1, 'dark_oak', face='n')
    for k in range(3): bx(w, -131.4 + .55 * k, y + 1.06, -29.5, ('brown_wool', 'black_wool', 'white_wool')[k], (.3, .06, .26), 10 * k)
    pa.put(w, -128.6, y, -30.6, 'suitcase', 200); pa.put(w, -128.5, y, -30.2, 'suitcase', 190); pa.put(w, -128.55, y, -31.0, 'suitcase', 205); plate(w, -132, y + 1, -32, 'e', ['假胡子三副', '轮流戴', '法律上', '我们不在'], 'dark_oak', 'white'); lantern(w, -130, y + 2, -32)


def hotel_roof(w):
    """Roof terrace: washing, water, the look-out, and Mr Herbert's captive balloon that nobody wants to ride."""
    y = G + 12
    w.clear(-138, y - 1, -44, -135, y - 1, -38)
    for x, z, X, Z in ((-139, -45, -134, -45), (-139, -37, -134, -37), (-139, -45, -139, -37), (-134, -45, -134, -37)): A.rail(w, x, z, X, Z, y, 'mangrove', .2)
    w.set(-134, y - 1, -50, 'air'); w.set(-134, y - 2, -50, 'ladder[facing=south]'); w.set(-134, y - 1, -50, 'ladder[facing=south]'); w.set(-134, y - 1, -51, 'smooth_sandstone'); w.fill(-135, y, -51, -133, y + 1, -51, 'smooth_sandstone')
    pb.put(w, -143.5, y, -47.5, 'sheets_line', 0, 1.0); pb.put(w, -143.2, y, -44.5, 'sheets_line', 6, 1.0); w.set(-129, y, -31, 'barrel[facing=up]'); F.crates(w, -128, y, -31, 1, 1, 1, 'mango')
    [w.set(-128, y + k, -50, 'barrel[facing=up]') for k in (0, 1)]
    for x, z, p in ((-146, -52 + 1, 'potted_azalea_bush'), (-146, -46, 'potted_fern'), (-127, -34, 'potted_flowering_azalea_bush'), (-127, -40, 'potted_fern'), (-140, -29, 'potted_bamboo'), (-131, -29, 'potted_azalea_bush')): w.set(x, y, z, p)
    for x, z in ((-140, -30), (-138, -50), (-128, -36)): w.set(x, y, z, 'spruce_fence'); w.set(x, y + 1, z, 'lantern')
    # look-out room
    pa.put(w, -145.2, y, -30.6, 'telescope', 60); chairs(w, -143, y, -31, 'w', 'hide'); w.fill(-146, y + 4, -31, -142, y + 4, -31, 'stripped_spruce_log[axis=x]'); w.set(-144, y + 3, -31, S('lantern', hanging=True)); F.table_round(w, -146, y, -33, 'spruce', None, 14, 13); pa.put(w, -145.5, y + .85, -32.5, 'coffee_cup', 0); cat(w, -142.5, y, -32.5, 'white', 60); w.sign(-142, y, -30, ['火车几点', '十一点', '哪一天', '每一天'], rot=4, wood='spruce')
    balloon(w, -131, y, -43)


def balloon(w, cx, y0, cz):
    """Captive balloon, 11 blocks wide, on a chain above the terrace."""
    c = y0 + 21; R = 5.4
    def prof(yy):                                                      # radius at height
        t = np.clip((yy - (c - 8.5)) / 5.5, 0, 1); low = 1.3 + (R * .94 - 1.3) * np.sin(t * math.pi / 2)
        return np.where(yy < c - 3, low, np.sqrt(np.maximum(0, R * R - (np.maximum(yy - c, -1.9) * .98) ** 2)))
    ys, zs, xs = np.mgrid[c - 9:c + 7, cz - 7:cz + 8, cx - 7:cx + 8]; r = np.hypot(xs - cx, zs - cz); p = prof(ys); m = (r <= p + .15) & (r > p - 1.25) & (ys <= c + R + .2) | (r <= p) & (ys >= c + 4) & (ys <= c + R)
    a = (np.arctan2(zs - cz, xs - cx) / (2 * math.pi) * 12 + .25).astype(int) % 3; band = (ys == c - 2) | (ys == c - 7)
    for k, s in enumerate(('red_wool', 'yellow_wool', 'white_wool')): q = m & (a == k) & ~band; w.paint(xs[q], ys[q], zs[q], s)
    q = m & band; w.paint(xs[q], ys[q], zs[q], 'purple_wool')
    b = y0 + 8                                                         # basket
    w.fill(cx - 1, b, cz - 1, cx + 1, b, cz + 1, 'bamboo_mosaic'); w.walls(cx - 1, b + 1, cz - 1, cx + 1, b + 1, cz + 1, 'bamboo_mosaic'); w.set(cx, b + 1, cz, 'lantern'); w.set(cx, b + 1, cz + 1, 'bamboo_fence_gate[facing=south]')
    for dx in (-1, 1):
        for dz in (-1, 1): w.fill(cx + dx, b + 2, cz + dz, cx + dx, c - 9, cz + dz, 'iron_chain[axis=y]'); bx(w, cx + .5 + dx * 1.62, b + .7, cz + .5 + dz * 1.1, 'brown_wool', (.32, .5, .32), 20 * dx, 1.2)
    w.fill(cx, y0, cz, cx, b - 1, cz, 'iron_chain[axis=y]'); w.set(cx, y0, cz, 'polished_andesite'); w.set(cx, c - 6, cz, 'light[level=15]')
    w.set(cx + 2, y0, cz + 1, 'barrel[facing=up]'); F.oil_lamp(w, cx + 2.5, y0 + 1, cz + 1.5, .5); w.sign(cx - 1, y0, cz + 2, ['升空：十五分', '站稳 抓绳', '他们说见过', '会飞的毯子'], rot=2, wood='mangrove', color='white'); w.click(cx + .5, y0, cz + .5, 'mac_balloon', 1.4, 2)
    for k in range(5): bx(w, cx - 1.4 + .5 * (k % 3), y0 + .28 * (k // 3), cz - .8, 'brown_wool', (.46, .28, .32), 25 * k)



# ------------------------------------------------------------------ municipal treasury, opened by artillery
def blast(w, cx, cy, cz, rx, ry, rz, box, seed, core=('mud_bricks', 'packed_mud', 'bricks', 'smooth_sandstone')):
    """Ragged hole in whatever stands in the box; the rim shows the inside of the wall."""
    x0, y0, z0, x1, y1, z1 = box; ys, zs, xs = (a.ravel() for a in np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1])
    d = np.sqrt(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 + ((zs - cz) / rz) ** 2) + (A.noise(xs, ys, zs, 2.3, seed) - .5) * .75
    m = d < 1; w.paint(xs[m], ys[m], zs[m], 'air')
    rim = (d >= 1) & (d < 1.17); solid = [not w.is_air(int(a), int(b), int(c)) for a, b, c in zip(xs[rim], ys[rim], zs[rim])]; q = np.array(solid, bool)
    if q.any(): w.paint(xs[rim][q], ys[rim][q], zs[rim][q], {k: 1 for k in core}, only=('smooth_sandstone', 'stripped_birch_wood', 'red_terracotta', 'stripped_mangrove_wood', 'bone_block', 'smooth_quartz', 'white_terracotta', 'mushroom_stem', 'stripped_pale_oak_wood', 'stripped_cherry_wood', 'yellow_terracotta', 'cyan_concrete_powder', 'stripped_warped_hyphae'))


RUBBLE = ('smooth_sandstone', 'mud_bricks', 'smooth_sandstone_slab', 'mud_brick_slab', 'sandstone_stairs[facing=north]', 'mud_brick_stairs[facing=east]', 'cobblestone', 'brick_slab', 'granite_slab', 'mud_brick_stairs[facing=south]', 'packed_mud', 'sandstone_slab')


def rubble(w, cx, cz, r, h, y, n=1., mats=RUBBLE):
    """Heap of broken wall: a low cone of blocks, slabs and stairs lying on layer y."""
    for x in range(int(cx - r), int(cx + r) + 1):
        for z in range(int(cz - r), int(cz + r) + 1):
            d = math.hypot(x - cx, z - cz) / r + float(w.rng.uniform(-.25, .25))
            if d > 1 or w.rng.random() > n: continue
            t = int(round((1 - d) * h))
            for k in range(t):
                if w.is_air(x, y + k, z): w.set(x, y + k, z, mats[int(w.rng.integers(0, 2))])
            if w.is_air(x, y + t, z) and (t == 0 or not w.is_air(x, y + t - 1, z)) and w.name(x, y + t - 1, z) not in ('grass_block',) and not w.name(x, y + t - 1, z).endswith(('_slab', '_stairs')): w.set(x, y + t, z, mats[int(w.rng.integers(len(mats)))])


def treasury(w):
    y = G + 2; f = y - 1; x0, x1, z0, z1 = -117, -99, -71, -58
    cols = ('stripped_mangrove_wood', 'smooth_sandstone', 'smooth_sandstone', 'smooth_sandstone', 'yellow_terracotta')
    A.floor(w, x0, z0, x1, z1, f, 'marmol'); skin(w, x0, z0, x1, z1, y, cols, 7, 'w')
    for i, s in enumerate(rows(cols, 7)): w.fill(-110, y + i, z0, -110, y + i, z1, s); w.fill(x0, y + i, -64, -111, y + i, -64, s)
    [w.fill(x, y + 6, z0, x, y + 6, z1, 'stripped_mangrove_log[axis=z]') for x in range(-116, -98, 4)]
    # tellers: marble counter, brass grille, wickets
    w.fill(-107, y, -70, -107, y, -60, 'smooth_quartz'); w.fill(-107, y + 1, -70, -107, y + 1, -60, 'iron_bars'); w.fill(-107, y + 2, -71, -107, y + 2, -60, 'stripped_mangrove_log[axis=z]'); w.fill(-107, y, -71, -107, y + 1, -71, 'air')
    for z, t in ((-69, '交'), (-66, '取'), (-63, '问'), (-61, '炸')): w.set(-107, y + 1, z, 'air'); word(w, -106, y + 2.2, z + .5, 'e', t, 1.6, '#ffe9b0')
    for z in (-70, -68, -65, -62, -60): w.set(-107, y + 1, z, 'stripped_mangrove_log')
    people.put(w, -107.9, y, -65.5, 'west_clerk', yaw=-90); w.set(-108, y, -69, 'barrel[facing=up]')
    sheets(w, [(-108, -69)], 3, y + 1.02); F.candles(w, -107, y + 1, -69, 2); plate(w, -106, y, -66, 'e', ['请排队', '队伍已炸', '改日再来', ''], 'dark_oak', 'yellow'); plate(w, -106, y, -61, 'e', ['此处原有', '正门', '', ''], 'dark_oak', 'yellow')
    # hall: what the gun left
    blast(w, -98, y + 3, -61.5, 5.2, 6.2, 5.0, (-101, y - 1, -68, -94, y + 13, -56), 401); blast(w, -100.5, y + 8, -63, 4.4, 3.4, 5.2, (-105, y + 5, -69, -96, y + 12, -57), 402)
    w.fill(-99, f, -67, -97, f, -57, 'polished_andesite'); w.replace(-99, f, -67, -97, f, -57, 'polished_andesite', {'cobblestone': 1, 'mud_bricks': 1, 'smooth_sandstone': 1}, .5)
    rubble(w, -98, -60.5, 3.6, 1.7, y); rubble(w, -94, -60.5, 3.8, 1.5, G + 1, .75); rubble(w, -101.5, -60, 2.6, 1.0, y, .8); rubble(w, -103.5, -66.5, 1.6, .7, y, .7); w.set(-98, G + 12, -67, 'air')
    w.clear(-101, y, -65, -95, y + 2, -64); w.fill(-100, f, -65, -99, f, -64, 'polished_andesite')                      # the way in stays free
    w.fill(-96, G + 1, -65, -96, G + 1, -64, 'stone_brick_stairs[facing=west]')
    for k, z in enumerate((-58, -57, -56, -55)): w.set(-94 + (k == 3), G + 1, z, 'quartz_pillar[axis=z]')
    w.set(-93, G + 1, -59, 'smooth_quartz_stairs[facing=south]'); w.set(-95, G + 1, -56, 'mangrove_slab'); w.fill(-97, y, -59, -97, y + 1, -59, 'quartz_pillar') ; w.set(-97, y + 2, -59, 'smooth_quartz_slab')
    smooth.ball(w, -103, y + .3, -62, .9, .9, .9, 'polished_blackstone'); pb.put(w, -101.6, y, -69.6, 'rifles_stack', 30); F.chandelier(w, -103, y + 1, -69, 'iron', 0, 6); w.painting(-104, y + 2, z0, 'south', 'macondo:colonel_portrait')
    for k in range(9): leaf(w, -106 + float(w.rng.uniform(0, 6)), y + float(w.rng.choice([.01, .012, 1.4, 2.2])), -70 + float(w.rng.uniform(0, 5)), float(w.rng.uniform(0, 360)), .42)
    lantern(w, -104, y + 5, -68, 1); lantern(w, -108, y + 5, -62, 1); w.painting(-101, y + 1, z0, 'south', 'macondo:wanted_liberals'); bench(w, -103, z0, -102, z0, y, 's', 'dark_oak')
    w.emit(-98, y + 1.5, -61, 'white_ash', (2.5, 1.5, 2.5), 0.01, 2, 6, 40); w.emit(-100, y + .8, -60, 'smoke', (.6, .2, .6), .005, 1, 12, 40)
    # strong room: a door too good for what is inside
    w.clear(-110, y, -69, -110, y + 2, -67); w.fill(-110, y + 3, -70, -110, y + 3, -66, 'iron_block'); w.fill(-110, y, -70, -110, y + 2, -70, 'iron_block'); w.fill(-110, y, -66, -110, y + 2, -66, 'iron_block')
    w.fill(-109, y, -70, -109, y + 2, -70, 'iron_block'); bx(w, -108.35, y + 1.1, -69.5, 'gold_block', (.5, .12, .12)); bx(w, -108.4, y + .8, -69.5, 'gold_block', (.12, .7, .12)); bx(w, -108.45, y + 1.6, -69.2, 'polished_blackstone', (.1, .3, .3))
    deck(w, -117, -71, -111, -65, f, 'polished_deepslate'); skin(w, -117, -71, -111, -65, y, ('polished_andesite', 'stone_bricks', 'stone_bricks', 'polished_andesite'), 4, 'nws'); w.fill(-117, y + 4, -71, -111, y + 4, -65, 'polished_andesite')
    F.safe(w, -117, y, -71, 'south'); F.safe(w, -115, y, -71, 'south'); F.safe(w, -117, y, -68, 'east')
    for k, (x, z) in enumerate(((-113, -71), (-112, -71), (-111, -71))): w.set(x, y, z, 'barrel[facing=south]'); w.set(x, y + 1, z, 'chiseled_bookshelf[facing=south]')
    w.set(-114, y, -68, 'smooth_quartz_slab[type=top]'); w.set(-114, y + 1, -68, 'red_carpet'); thing(w, -113.5, y + 1.1, -67.5, 'iron_nugget', .4, 20); plate(w, -114, y + 2, -71, 's', ['国库现存', '钉子一枚', '（生锈）', ''], 'dark_oak', 'yellow'); w.chest(-117, y, -66, 'east', ['{Slot:%d,id:"minecraft:paper",count:%d,components:{"minecraft:custom_name":{text:"借条：%s",italic:false}}}' % (i, n, t) for i, n, t in ((3, 17, '内战'), (11, 1, '国庆'), (13, 32, '钟楼'), (22, 64, '其他'))])
    lantern(w, -114, y + 3, -68); word(w, -113.5, y + 2.6, -64, 'n', '借 借 借 还 借 借 借', 1.0, '#c8b078')
    # accountant's office
    deck(w, -117, -63, -111, -58, f, 'A:tablas'); skin(w, -117, -63, -111, -58, y, ('stripped_dark_oak_wood', 'green_terracotta', 'lime_terracotta', 'stripped_dark_oak_wood'), 4, 'nws'); [w.set(-110, y + i, z, s) for z in range(-63, -57) for i, s in enumerate(('stripped_dark_oak_wood', 'green_terracotta', 'lime_terracotta', 'stripped_dark_oak_wood'))]
    lid(w, -117, -63, -111, -58, y + 4, 'spruce_planks', 'dark_oak_slab', 'z', 3, 1); idoor(w, -110, y, -62, 'west', 'dark_oak', True)
    w.clear(-115, y + 1, -57, -114, y + 2, -57); w.fill(-115, y + 1, -57, -114, y + 2, -57, 'iron_bars'); F.desk(w, -117, y, -60, 'east', items=('oil_lamp', 'book_stack')); chairs(w, -116, y, -60, 'w', 'velvet', 'dark_oak', seat='green'); F.bookcase(w, -114, y, -63, 'south', 3, 3, 'dark_oak', .6, False); F.filing_cabinet(w, -111, y, -59, 'west', 2); F.rug(w, -115, -61, -113, -59, y, 'green'); F.clock(w, -117, y, -63, 'south', 'case')
    w.painting(-117, y + 2, -59, 'east', 'macondo:fernanda_arms'); plate(w, -113, y + 2, -58, 'n', ['账已做平', '钱已没有', '两清', ''], 'dark_oak', 'yellow'); lantern(w, -114, y + 3, -60, 0)
    F._glass_bottle(w, -116.3, y + 1.1, -60.7, 'brown'); mug(w, -116.4, y + 1.1, -60.3); w.sign(-95, G + 1, -67, ['市立金库', '上校来访后', '通风良好', ''], rot=12, wood='dark_oak', color='yellow')


# ------------------------------------------------------------------ laundry
def laundry(w):
    y = G + 1; x0, x1, z0, z1 = -142, -133, -72, -58
    w.clear(x0, y, z0, x1, y + 4, z1); deck(w, x0, -65, x1, z1, G, 'A:cemento_rojo'); deck(w, x0, z0, x1, -67, G, 'A:cocina')
    skin(w, x0, z0, x1, z1, y, ('stripped_warped_hyphae',), 1, 'nswe'); w.clear(-138, y, -57, -137, y, -57); w.door(-138, y, -57, 'north', 'warped', 'left', True); w.door(-137, y, -57, 'north', 'warped', 'right', True)
    for z in (-62, -69): w.door(-132, y, z, 'west', 'warped', 'left', True)
    for i, s in enumerate(('stripped_warped_hyphae', 'smooth_quartz', 'smooth_quartz', 'light_blue_terracotta', 'pale_oak_planks')): w.fill(x0, y + i, -66, x1, y + i, -66, s)
    idoor(w, -136, y, -66, 'north', 'warped', True); [w.fill(x, y + 4, z0, x, y + 4, z1, 'stripped_spruce_log[axis=z]') for x in (-141, -138, -135)]
    w.replace(x0, G + 6, z0, x1, G + 6, z1, 'air', 'spruce_planks')
    # ironing room
    for k, (x, z) in enumerate(((-141, -61), (-138, -63), (-135, -60))):
        table(w, x, y, z, 2, 1, 'oak', 'cloth', cloth=('white', 'light_blue', 'white')[k]); bx(w, x + 1.5, y + 1.06, z + .4, 'anvil', (.24, .3, .4), 80); bx(w, x + .5, y + 1.05, z + .5, ('white_wool', 'yellow_wool', 'pink_wool')[k], (.7, .04 + .1 * (k == 2), .5), 5)
    for k in range(4):
        w.set(x0 + k, y, -65, 'barrel[facing=south]') if k != 2 else w.set(x0 + k, y, -65, 'spruce_planks')
        bx(w, x0 + k + .5, y + 1, -64.5, ('white_wool', 'light_gray_wool', 'white_wool', 'light_blue_wool')[k], (.8, .5 - .1 * (k % 2), .7), 3 * k)
        plate(w, x0 + k, y + 2, -65, 's', [('布恩迪亚家', '床单十二条', '只找到九条', ''), ('上校', '军装一套', '不要熨线', ''), ('神甫', '法衣两件', '鸡毛自理', ''), ('雅各酒店', '五号房', '一直干净', '')][k], 'spruce')
    # the sheet that wants to go
    for k in range(4): w.block_display(-134.5 + .1 * k, y + 3.0 + .12 * math.sin(k * 1.6), -63.6 + .62 * k, 'white_wool', (1.9, .03, .66), 6, 14 * math.cos(k * 1.6), extra='{view_range:.6f}')
    A.rope(w, (-134.2, y + 3, -63.8), (-133.6, y + .4, -63.2), 0, 'white_wool', .025); A.rope(w, (-134.6, y + 2.95, -61.6), (-133.6, y + .4, -62.9), 0, 'white_wool', .025); bx(w, -133.5, y, -63.0, 'anvil', (.5, .5, .5), 30); plate(w, x1, y + 1, -64, 'w', ['此床单', '会飞', '请勿解绳', ''], 'spruce')
    lantern(w, -138, y + 3, -60); lantern(w, -135, y + 3, -63); F.shelf(w, -139, y + 2, z1, 'north', ['white_dye', 'honeycomb', 'light_blue_dye'], 'spruce'); w.set(x1, y, z1, 'decorated_pot'); w.set(x0, y, z1, 'water_cauldron[level=2]')
    # boiling room
    for x in (-141, -139): w.set(x, y, z0, 'campfire[lit=true,facing=south]'); w.set(x, y + 1, z0, 'water_cauldron[level=3]'); w.emit(x + .5, y + 2.1, z0 + .5, 'cloud', (.2, .1, .2), .01, 1, 9, 24)
    w.fill(-142, y, z0, -142, y + 1, z0, 'mud_bricks'); w.fill(-140, y, z0, -140, y + 1, z0, 'mud_bricks'); w.fill(-138, y, z0, -138, y + 1, z0, 'mud_bricks'); thing(w, -140.6, y + 2.2, -71.3, 'wooden_shovel', .9, 40, False)
    w.set(-134, y, z0, 'water_cauldron[level=3]'); bx(w, -133.5, y + .86, -71.5, 'light_blue_stained_glass', (.8, .06, .8)); w.set(-135, y, z0, 'barrel[facing=up]'); [bx(w, -134.75 + .24 * (k % 2), y + 1 + .13 * (k // 2), -71.6, 'yellow_terracotta', (.2, .12, .3), 6 * k) for k in range(4)]; plate(w, -135, y + 2, z0, 's', ['蓝靛：半勺', '肥皂：半块', '骂人：不限', ''], 'spruce')
    F.sacks(w, x1, y, -69, 'west', 1, ('coal',)); w.set(x0, y, -69, 'decorated_pot'); w.set(x0, y, -67, 'spruce_log[axis=x]'); w.set(x0, y + 1, -67, 'spruce_log[axis=x]'); w.set(x0 + 1, y, -67, 'spruce_log[axis=x]'); F._oct(w.frame(-138, y, -69), 14, 0, 13, 'spruce_planks'); bx(w, -137.5, y + .82, -68.5, 'light_blue_stained_glass', (1.45, .05, 1.45)); bx(w, -137.3, y + .8, -68.7, 'white_wool', (.7, .12, .5), 20); bx(w, -137.9, y + .8, -68.2, 'white_wool', (.4, .16, .5), -30); thing(w, -137.4, y + 1.25, -68.1, 'wooden_shovel', .9, 20, False); lantern(w, -138, y + 3, -69); lantern(w, -135, y + 3, -70)
    # washing yard: troughs, lines, a hen in the wrong place
    X0, X1 = -128, -121
    A.fence(w, [(-120, -73), (-120, -57), (-129, -57)], 'tapia', G, sch='cal_azul', gaps=[(-126, -57), (-125, -57), (-124, -57)]); A.fence(w, [(-131, -73), (-120, -73)], 'tapia', G, sch='cal_azul')
    for a in (-128, -124): w.walls(a, y, -72, a + 2, y, -70, 'mud_bricks'); w.set(a + 1, G, -71, 'stone'); w.set(a + 1, y, -71, 'water')
    for k, z in enumerate((-67.5, -65.2, -62.9, -60.4)):
        for j in range(2): pb.put(w, -127.4 + 3.4 * j + .4 * (k % 2), y, z, 'sheets_line', 3 * (k - 1), 1.0)
        for X in (-129.2, -120.9 + .0): A.slat(w, (X, y, z), (X, y + 2.15, z), 'stripped_spruce_log', .1, .1)
    people.put(w, -126.5, y, -68.6, 'townswoman_a', yaw=170, hat=False, cape=False); hen(w, -123, y, -64.2, 70); cat(w, -121.5, y, -68.5, 'white', 90)
    for x, z in ((-122, -58), (-128, -58), (-130, -65)): w.set(x, y, z, 'composter[level=3]') if x != -130 else w.set(x, y, z, 'barrel[facing=up]')
    lantern(w, -130, G + 4, -65) ; lantern(w, -130, G + 4, -60); w.replace(-131, G, -73, -130, G, -57, ('packed_mud', 'coarse_dirt', 'grass_block', 'brown_mushroom_block', 'stripped_jungle_wood', 'rooted_dirt'), 'mud_bricks'); w.sound_spot(-125, y + 1, -64, 'event.sheet_flap', 260, 12, .8)
    word(w, -137, G + 5.05, -57, 's', '洗 衣 房', 1.8, '#1c4a52'); plate(w, -139, G + 3, -56, 's', ['只洗衣服', '不洗名声', '', ''], 'warped', 'white')


# ------------------------------------------------------------------ telegraph office: Colonel Gerineldo Marquez keeps the line open
def telegraph(w):
    y = G + 2; f = y - 1; cols = ('dark_prismarine', 'smooth_quartz', 'smooth_quartz', 'smooth_quartz', 'lime_terracotta')
    room(w, -141, -88, -135, -84, y, 5, cols, 'A:tablas', 'spruce_planks', 'dark_oak_slab', 'x', 2, 0); room(w, -141, -82, -135, -78, y, 5, ('stripped_spruce_wood', 'smooth_sandstone', 'smooth_sandstone', 'smooth_sandstone', 'green_terracotta'), 'A:ladrillo', 'spruce_planks', 'dark_oak_slab', 'x', 2, 0)
    w.clear(-142, y, -86, -142, y + 2, -85); w.clear(-142, y, -89, -142, y + 2, -89); w.clear(-142, y, -82, -142, y + 2, -81); w.clear(-142, y, -78, -142, y + 2, -77); w.set(-142, y, -77, 'stripped_spruce_wood'); w.fill(-142, y + 1, -77, -142, y + 2, -77, 'smooth_sandstone'); w.clear(-139, y + 1, -77, -138, y + 2, -77)
    # office
    F.telegraph_desk(w, -138, y, -88, 'south', 3); chairs(w, -138, y, -87, 'n', 'ladder', 'dark_oak'); people.put(w, -137.5, y + .5, -86.5, 'west_gerineldo', yaw=180, sit=True)
    F.map_wall(w, -136, y + 1, -84, 'north'); w.set(-141, y, -88, 'barrel[facing=up]'); sheets(w, [(-141, -88)], 3, y + 1.02); F.clock(w, -135, y, -85, 'west', 'case')
    plate(w, -140, y + 1, -84, 'n', ['天气', '里奥阿查：雨', '大泽：雨', '本地：还没有'], 'dark_oak', 'white'); w.frame_item(-140, y + 2, -88, 'south', '{id:"minecraft:paper",count:1}'); w.set(-135, y, -88, 'potted_fern')
    for k in range(4): w.block_display(-136.2 + .12 * k, y + .02 + .02 * k, -86.0 + .3 * k, 'white_concrete', (.022, .01, .8), 25 * k + 10, extra='{view_range:.4f}')
    lantern(w, -138, y + 3, -86); light(w, -140, y + 3, -85, 9); w.sound_spot(-138, y + 1, -87, 'event.typewriter', 420, 9, .5)
    # his room: the unfinished game of Chinese checkers
    w.clear(-134, y, -81, -134, y + 2, -81); w.door(-134, y, -81, 'west', 'dark_oak', 'left', True); w.clear(-134, y, -86, -134, y + 2, -86); w.door(-134, y, -86, 'west', 'dark_oak', 'left', True); w.set(-134, y + 2, -81, A_LAT); w.set(-134, y + 2, -86, A_LAT)
    F.bed_simple(w, -136, y, -78, 'north', 'white', 'green', 'dark_oak'); F.table_round(w, -139, y, -81, 'dark_oak', None, 18, 13)
    for k in range(9): a = k * 2 * math.pi / 9; bx(w, -138.5 + .3 * math.cos(a) * (1 - .4 * (k % 2)), y + .83, -80.5 + .3 * math.sin(a) * (1 - .4 * (k % 2)), ('red_concrete', 'blue_concrete', 'yellow_concrete')[k % 3], .06)
    chairs(w, -140, y, -81, 'e', 'cane', 'dark_oak'); chairs(w, -138, y, -81, 'w', 'cane', 'dark_oak'); coat(w, -134.9, y + 1.8, -79.4, 0x7c7a4c, -90, .75); hat(w, -134.95, y + 2.4, -79.4, 'hat_kepi', -90, 80); plate(w, -137, y + 2, -82, 's', ['跳棋', '红子缺一颗', '拿钮扣顶上', ''], 'dark_oak', 'white'); w.painting(-140, y + 1, -82, 'south', 'macondo:remedios_daguerreotype')
    F.trunk(w, -141, y, -78, 'east', items=['{Slot:13b,id:"minecraft:paper",count:9,components:{"minecraft:custom_name":{text:"没发出去的电报",italic:false}}}']); F.rug(w, -140, -80, -138, -79, y, 'wayuu', 'stripes'); lantern(w, -138, y + 3, -80)
    # small court: orange tree, begonias, an open umbrella
    w.clear(-133, y, -88, -130, y + 4, -78); skin(w, -133, -88, -130, -78, y, cols, 5, 'nes'); w.clear(-131, y, -77, -131, y + 2, -77); deck(w, -133, -88, -130, -78, f, 'A:ladrillo'); w.fill(-132, f, -84, -131, f, -82, 'dirt'); w.replace(-133, y + 5, -88, -130, y + 5, -78, 'air', 'air')
    flora.orange_tree(w, -131, f, -83, .62); flora.begonia(w, -132, f, -84, 1); w.set(-133, y, -88, 'decorated_pot'); w.set(-130, y, -88, 'water_cauldron[level=3]'); pb.put(w, -132.2, y, -79.4, 'umbrella', 30); F.birdcage(w, -132, y + 4, -87, bird=3); A.lamp_wall(face(w, 's', -89, -131, y + 2), 'aceite')
    chairs(w, -133, y, -80, 'e', 'wicker'); w.set(-130, y, -80, 'potted_flowering_azalea_bush'); w.set(-130, y, -86, 'potted_fern')
    word(w, -143, y + 3.35, -84.0, 'w', '电 报 局', 2.0, '#234a3a'); hang(w, -144, y + 2, -87, 's', ['电报', '坏消息', '加急', ''], 'dark_oak', 'yellow')


# ------------------------------------------------------------------ the priest's house
def priest(w):
    y = G + 2; f = y - 1; cols = ('red_terracotta', 'smooth_quartz', 'smooth_quartz', 'smooth_quartz', 'light_blue_terracotta')
    room(w, -79, -73, -72, -69, y, 5, cols, 'T:brick', 'spruce_planks', 'dark_oak_slab', 'z', 3, 1); room(w, -70, -73, -67, -69, y, 5, ('stripped_mangrove_wood', 'white_terracotta', 'white_terracotta', 'white_terracotta', 'pink_terracotta'), 'A:tablas', 'spruce_planks', 'dark_oak_slab', 'x', 2, 0, sides='nse')
    idoor(w, -71, y, -70, 'east', 'mangrove', True)
    for a, W, y_, H in ((-74, 2, 0, 3), (-79, 2, 0, 3), (-70, 2, 0, 3), (-67, 1, 0, 3)): w.clear(a, y + y_, -68, a + W - 1, y + H - 1, -68)
    w.clear(-72, y, -74, -72, y + 2, -74); w.clear(-66, y + 1, -71, -66, y + 2, -71)
    # study: registers eaten by moths, chocolate, and a chair twelve centimetres above the floor
    F.bookcase(w, -76, y, -73, 'south', 5, 3, 'dark_oak', .7)
    table(w, -78, y, -71, 2, 1, 'dark_oak', face='e'); sheets(w, [(-78, -71), (-78, -70)], 2, y + 1.06); pa.put(w, -77.5, y + 1.05, -70.7, 'book_stack', 80, .4); F.oil_lamp(w, -77.3, y + 1.05, -69.6 - .2, .5)
    w.set(-77, y, -70, 'light[level=5]'); chair_up(w, -75.4, y + .12, -70.9); pa.put(w, -74.4, y + 1.62, -70.6, 'coffee_cup', 0, .3); w.text(-75.0, y + .02, -70.35, '← 12 厘米', .45, 0, color='#8a2a1a'); w.click(-75.2, y, -70.8, 'mac_chocolate', 1.4, 1.8)
    w.painting(-73, y + 1, -73, 'south', 'macondo:saint_a')
    w.set(-76, y, -69, 'barrel[facing=up]'); thing(w, -75.5, y + 1.02, -68.5, 'bundle', .5, 20); thing(w, -75.8, y + 1.03, -68.3, 'gold_nugget', .25); plate(w, -76, y + 2, -69, 'n', ['建堂募捐', '全世界最大', '还差：全部', ''], 'mangrove', 'yellow'); thing(w, -77.9, y + 2.0 - .95, -70.35, 'map', .4, 90)
    plate(w, -72, y + 1, -72, 'w', ['受洗登记', '虫已吃到', '第三代', ''], 'mangrove', 'yellow'); lantern(w, -75, y + 3, -71); hen(w, -72.7, y, -71.0, 120)
    # bedroom: hammock, cassock, prie-dieu
    F.hammock(w, -69, y, -72, 'south', 'white', 4.0); people.put(w, -67.65, y + .72, -71.5, 'west_priest', yaw=0, pose='sleeping', hat=False); coat(w, -66.98, y + 1.8, -69.6, 0x141418, -90, .8); w.set(-67, y, -69, 'barrel[facing=up]'); F.candles(w, -67, y + 1, -69, 2); F.crucifix(w, -69, y + 1, -73, 'south', .9)
    F.trunk(w, -70, y, -69, 'north', items=['{Slot:4b,id:"minecraft:honey_bottle",count:3,components:{"minecraft:custom_name":{text:"弥撒用酒",italic:false}}}', '{Slot:13b,id:"minecraft:cocoa_beans",count:24}']); pa.put(w, -68.0, y, -70.0, 'chamberpot', 20); F.rug(w, -69, -71, -68, -70, y, 'straw'); w.frame_item(-67, y + 2, -73, 'south', '{id:"minecraft:clock",count:1}'); lantern(w, -68, y + 3, -71)
    # kitchen, and behind it the birds that crow at mass
    w.clear(-80, y, -87, -76, y + 3, -77); deck(w, -80, -81, -76, -77, f, 'A:cocina'); deck(w, -80, -87, -76, -83, f, {'packed_mud': 2, 'hay_block': 1, 'coarse_dirt': 1}); skin(w, -80, -87, -76, -77, y, ('red_terracotta',), 1, 'nwe'); w.replace(-81, y + 4, -88, -75, y + 4, -76, 'air', 'spruce_planks')
    for i, s in enumerate(('red_terracotta', 'mushroom_stem', 'mushroom_stem', 'spruce_planks')): w.fill(-80, y + i, -82, -76, y + i, -82, s); w.fill(-80, y + i, -76, -76, y + i, -76, ('red_terracotta', 'smooth_quartz', 'smooth_quartz', 'smooth_quartz')[i])
    w.door(-75, y, -79, 'west', 'mangrove', 'left', True); idoor(w, -78, y, -82, 'north', 'spruce', True)
    F.hearth(w, -80, y, -81, 'south', True); w.set(-76, y, -81, 'water_cauldron[level=3]'); table(w, -77, y, -77, 2, 1, 'spruce', face='n'); pa.put(w, -77.0, y + 1.05, -76.5, 'coffee_pot', 40, .35); thing(w, -77.6, y + 1.06, -76.6, 'cocoa_beans', .45, 30); thing(w, -76.5, y + 1.06, -76.4, 'cocoa_beans', .4, 100); mug(w, -77.3, y + 1.05, -76.3); shelf(w, -80, y + 2, -78, 'e', ['bowl', 'honey_bottle', 'cocoa_beans']); plate(w, -80, y + 1, -77, 'e', ['热巧克力', '一杯升空', '两杯落地难', ''], 'mangrove', 'yellow'); lantern(w, -78, y + 3, -79)
    for k, (x, z) in enumerate(((-80, -87), (-78, -87), (-76, -87))): w.set(x, y, z, 'composter[level=0]'); pb.put(w, x + .5, y + 1, z + .5, 'rooster_fighting', 30 * k - 30)
    plate(w, -79, y + 1, -87, 's', ['彼得', '三遍才叫', '', ''], 'spruce'); plate(w, -77, y + 1, -87, 's', ['保罗', '只赢星期天', '', ''], 'spruce'); w.set(-80, y, -84, 'hay_block'); w.set(-76, y, -83, 'barrel[facing=up]'); pb.put(w, -75.5, y + 1, -82.5, 'lottery_tickets', 90); lantern(w, -78, y + 3, -85); w.set(-78, y + 4, -85, 'spruce_planks')
    # yard with a cockpit
    Y = G + 1; A.fence(w, [(-74, -88), (-65, -88), (-65, -76)], 'tapia', G, sch='cal_almagre')
    for x in range(-73, -66):
        for z in range(-85, -78):
            d = math.hypot(x + 70, z + 82)
            if d < 2.4: w.set(x, G, z, 'smooth_sandstone' if d < 1.2 else 'packed_mud')
            elif d < 3.3 and not (x > -69 and z == -82): w.set(x, Y, z, 'spruce_fence')
    pb.put(w, -70.3, Y, -81.4, 'rooster_fighting', 100, .36); pb.put(w, -68.7 - .3, Y, -81.6, 'rooster_fighting', -80, .36); w.fill(-73, Y, -78, -71, Y, -78, 'spruce_stairs[facing=north]'); flora.soursop(w, -67, G, -87 + 1, .8); hen(w, -72.2, Y, -86.2, 30, 'temperate'); A.lamp_wall(face(w, 'n', -75, -69, y + 1), 'aceite'); tufts(w, -74, -87, -66, -76, 14)
    w.sound_spot(-70, Y + 1, -82, 'place.village_morning', 640, 9, .4); plate(w, -75, y + 1, -66, 's', ['神甫住宅', '忏悔请敲门', '下注走后门', ''], 'mangrove', 'yellow')
    # corner garden between his house and Catarino's
    flora.almond(w, -85, G, -72, .85, limewash=True, autumn=.4); A.bench(w.frame(-87, G, -68), 3, 'hierro'); [flora.shrub(w, x, G, z, k, 1) for x, z, k in ((-83, -76, 'jasmine'), (-88, -75, 'dahlia'), (-83, -69, 'rose'))]; tufts(w, -89, -77, -82, -67, 26)


A_LAT = 'jungle_trapdoor[facing=west,open=true]'


def chair_up(w, x, y, z):
    pa.put(w, x, y, z, 'bentwood_chair', 25)


# ------------------------------------------------------------------ school, barracks, school again
def sandbags(w, x, y, z, n=3, h=2, along='x'):
    """Short wall of sandbags, one block display each."""
    for r in range(h):
        for i in range(n - r):
            a = (i + .5 + r * .5) * .62; X, Z = (x + a, z) if along == 'x' else (x, z + a); bx(w, X, y + .26 * r, Z, 'brown_mushroom_block', (.64, .28, .42), (90 if along == 'z' else 0) + float(w.rng.uniform(-6, 6)), .8)


def cannon(w, x, y, z, yaw, k=1.):
    """Field gun on two wheels, muzzle towards yaw."""
    a = math.radians(yaw); fx, fz = -math.sin(a), math.cos(a); sx, sz = fz, -fx
    for t, r in ((-.55, .46), (-.1, .42), (.35, .36), (.8, .32), (1.2, .38)): bx(w, x + fx * t * k, y + .62 * k + .08 * t, z + fz * t * k, 'polished_blackstone', (r * k, r * k, .5 * k), yaw, .9)
    bx(w, x + fx * 1.42 * k, y + .78 * k, z + fz * 1.42 * k, 'black_concrete', (.18 * k, .18 * k, .08), yaw)
    for s in (-1, 1):
        X, Z = x + sx * .5 * k * s, z + sz * .5 * k * s
        for q in range(4): w.block_display(X, y + .5 * k, Z, 'stripped_spruce_log', (.08, 1.0 * k, .12), yaw + 90, 0, (-.5, -.5, -.5), '{view_range:.7f}') if q == 0 else w.block_display(X, y + .5 * k, Z, 'stripped_spruce_log', (.12, .1, 1.0 * k), yaw, 45 * q, (-.5, -.5, -.5), '{view_range:.7f}')
    A.slat(w, (x - fx * .2, y + .55 * k, z - fz * .2), (x - fx * 1.9 * k, y + .06, z - fz * 1.9 * k), 'stripped_spruce_log', .22, .16)


def school(w):
    y = G + 2; f = y - 1; cols = ('stripped_mangrove_wood', 'stripped_mangrove_wood', 'smooth_sandstone', 'smooth_sandstone', 'yellow_terracotta')
    w.clear(-95, y, -17, -67, y + 4, -10); w.fill(-95, y + 5, -17, -67, y + 5, -10, 'spruce_planks')
    for x in (-84, -79):
        for i, s in enumerate(cols): w.fill(x, y + i, -17, x, y + i, -10, s)
    for x in range(-94, -66, 4): (x not in (-82,)) and w.fill(x, y + 4, -17, x, y + 4, -10, 'stripped_dark_oak_log[axis=z]')
    deck(w, -83, -18, -80, -9, f, 'A:marmol'); w.clear(-83, y, -9, -80, y + 3, -9); w.set(-83, y + 3, -9, 'smooth_sandstone_stairs[facing=west,half=top]'); w.set(-80, y + 3, -9, 'smooth_sandstone_stairs[facing=east,half=top]')
    for x, fc in ((-83, 'east'), (-80, 'west')): w.fill(x, y, -17, x, y + 3, -16, 'dark_oak_trapdoor[facing=%s,open=true]' % fc)
    lantern(w, -81, y + 4, -13, 1); w.set(-81, y + 5, -13, 'stripped_dark_oak_log[axis=z]'); plate(w, -83, y + 1, -14, 'e', ['学校', '（现为兵营）', '（现为学校）', ''], 'dark_oak', 'yellow'); plate(w, -80, y + 1, -14, 'w', ['擦枪', '擦黑板', '同一块布', ''], 'dark_oak', 'yellow')
    # classroom with a barricade in the back row
    deck(w, -95, -17, -85, -10, f, 'A:tablas'); idoor(w, -84, y, -13, 'west', 'dark_oak', True)
    F.blackboard(w, -95, y, -14, 'east', 3, ('一 二 三 四', '左 右 左 右'), True); table(w, -93, y, -14, 2, 1, 'dark_oak', face='e'); pa.put(w, -92.5, y + 1.05, -13.6, 'book_stack', -80, .4); thing(w, -92.4, y + 1.06, -12.8, 'bell', .35, 0, False); chairs(w, -94, y, -12, 'e', 'ladder', 'dark_oak')
    for x, z in ((-91, -12), (-91, -16), (-89, -12), (-89, -16)): F.school_desk(w, x, y, z if z == -16 else z, 'west', True)
    for k, (x, yy, z, a, p) in enumerate(((-86.3, 0, -16.6, 10, 0), (-86.2, .95, -16.3, 80, 0), (-85.6, .5, -15.2, 30, 40), (-87.4, .0, -16.5, 95, 0))): w.block_display(x, y + yy, z, 'spruce_planks', (1.5, .1, .8), a, p, extra='{view_range:.6f}'); w.block_display(x, y + yy, z, 'stripped_spruce_log', (.12, .9, .12), a, p, extra='{view_range:.6f}')
    sandbags(w, -88.6, y, -17 + .4, 4, 3); pb.put(w, -85.8, y, -13.9 - .2, 'rifles_stack', 20); w.painting(-90, y + 1, -10, 'north', 'macondo:map_of_macondo'); w.painting(-93, y + 2, -10, 'north', 'macondo:flat_earth_orange'); plate(w, -87, y + 2, -10, 'n', ['留级：重读', '叛变：重读', '', ''], 'oak')
    hat(w, -86.5, y + 1.02, -10.6, 'hat_kepi', 40); w.set(-87, y, -11 + 1 - 1, 'barrel[facing=up]'); lantern(w, -90, y + 3, -13); lantern(w, -86, y + 3, -12); w.click(-94.5, y + 1, -13.5, 'mac_blackboard', 1.2, 2)
    # headquarters: decrees, and the last defender at the window
    deck(w, -78, -17, -67, -10, f, 'A:cemento_rojo'); idoor(w, -79, y, -13, 'east', 'dark_oak', True)
    F.desk(w, -74, y, -10, 'north', items=('oil_lamp',)); chairs(w, -74, y, -11, 's', 'velvet', 'dark_oak', seat='red'); w.painting(-76, y + 1, -10, 'north', 'macondo:wanted_liberals'); w.set(-71, y + 1, -10, S('red_wall_banner', facing='north'), {'patterns': []})
    for k, t in enumerate((['法令一', '六点后', '散步的牲口', '归公'], ['法令二', '成年男子', '红袖章一条', '自备'], ['法令三', '教堂的钟', '只为胜仗敲', ''], ['法令四', '前三条', '也管乌尔苏拉', '（划掉）'])): plate(w, -78 + k * 1, y + 2 - k % 2, -10, 'n', t, 'spruce')
    X, Z = -69.0, -16.2
    for k in range(20): bx(w, X - .95 + .1 * (k % 10), y, Z + .7 + .16 * (k // 10), 'waxed_copper_block', (.04, .14, .04), 0, .25)
    plate(w, -72, y + 1, -17, 's', ['守军一名', '衣裙一套', '子弹二十发', '都用完了'], 'spruce'); w.set(-72, y + 1, -18, 'smooth_sandstone'); sandbags(w, -76.2, y, -16.6, 4, 2)
    w.set(-78, y, -17, 'barrel[facing=up]'); thing(w, -77.5, y + 1.02, -16.5, 'gunpowder', .5); [w.set(-67, y, z, 'barrel[facing=west]') for z in (-10, -11)]
    blast(w, -66, y + 2.2, -13.5, 2.4, 1.8, 1.7, (-68, y, -17, -64, y + 5, -10), 411); blast(w, -90.5, y + 6, -18.5, 1.6, 1.5, 1.6, (-93, y + 4, -19, -88, y + 9, -17), 412); rubble(w, -67.5, -13.5, 1.8, .9, y, .8); rubble(w, -64.6, -13, 1.6, 1.0, G + 1, .8)
    lantern(w, -74, y + 3, -14); lantern(w, -70, y + 3, -12); w.set(-81, y + 5, -13, 'stripped_dark_oak_log[axis=z]')
    # west wing: dormitory, powder room, the colonel's cell
    cream = ('stripped_mangrove_wood', 'smooth_sandstone', 'smooth_sandstone', 'smooth_sandstone'); w.clear(-95, y, -8, -89, y + 3, 11); w.replace(-95, y + 4, -8, -89, y + 4, 11, 'air', 'spruce_planks')
    for z in (-1, 6):
        for i, s in enumerate(cream): w.fill(-95, y + i, z, -89, y + i, z, s)
    for z in (-6, 3, 8): w.fill(-95, y + 3, z, -89, y + 3, z, 'spruce_slab[type=top]')
    for z, k in ((-5, 'dark_oak'), (3, 'dark_oak'), (9, 'spruce')): op(w, 'e', -88, z, y, 1, 3, A.door, back=0, sch='vino', top='lattice', hood=None, wood=k, open=z != 3); w.set(-87, y - 1, z, 'stone_brick_stairs[facing=west]')
    for z in (-7, -3, 1, 10): w.set(-96, y + 2, z, 'iron_bars')
    deck(w, -95, -8, -89, -2, f, 'A:tablas_z')
    for k, z in enumerate((-8, -6, -4)): F.straw_mat(w, -95, y, z, 'east', ('red', 'green', 'yellow')[k]); thing(w, -92.2, y + .02, z + .5, 'leather_boots', .45, 90); hat(w, -94.86, y + 1.7, z + .5, ('hat_kepi', 'hat_straw', 'hat_kepi')[k], 90, 82)
    F.hammock(w, -91, y, -7, 'south', 'red', 3.2, True); w.set(-89, y, -8, 'barrel[facing=up]'); pb.put(w, -88.5, y + 1, -7.5, 'dominoes', 30); word(w, -95, y + 2.6, -3.0, 'e', '想家的请举左手', .9, '#7a2a1a'); lantern(w, -92, y + 2, -6)
    deck(w, -95, 0, -89, 5, f, 'cobblestone')
    for x, z in ((-95, 0), (-94, 0), (-95, 1)): w.set(x, y, z, 'barrel[facing=up]')
    w.set(-95, y + 1, 0, 'barrel[facing=up]'); pb.put(w, -92.0, y, 1.0, 'rifles_stack', 10); pb.put(w, -90.2, y, 4.9, 'rifles_stack', 60); [bx(w, -94.4 + .42 * i + .21 * r, y + .4 * r, 5.4 - .0, 'polished_blackstone', .4, 0) for r in range(3) for i in range(3 - r)]; w.set(-89, y, 0, 'chest[facing=south]')
    plate(w, -93, y + 2, 0, 's', ['火药', '粉笔', '别拿错', ''], 'dark_oak', 'yellow'); lantern(w, -92, y + 2, 3); F.tool_rack(w, -91, y + 1, 5, 'north', 2, ('iron_sword', 'iron_axe', 'iron_sword'))
    deck(w, -95, 7, -89, 11, f, {'packed_mud': 2, 'cobblestone': 1}); w.fill(-91, y, 7, -91, y + 3, 11, 'iron_bars'); w.clear(-91, y, 9, -91, y + 1, 9); w.set(-91, y, 9, 'spruce_fence_gate[facing=east,open=true]')
    F.cot(w, -95, y, 8, 'east'); people.put(w, -93.6, y + .55, 8.5, 'aureliano_colonel', yaw=-60, sit=True, hand=False); w.set(-95, y, 11, 'cauldron'); w.set(-92, y, 11, 'campfire[lit=false,facing=south]'); [thing(w, -91.6 + .1 * k, y + .5 + .05 * k, 11.4, 'paper', .35, 30 * k) for k in range(3)]; pa.put(w, -93.0, y, 7.5, 'candy_animals_tray', 90, .35); bx(w, -93.9, y + .02, 8.8, 'stripped_spruce_log', (.3, .1, .14), 20)
    word(w, -95, y + 1.7, 9.6, 'e', '五点整', 1.0, '#4a3a2a'); word(w, -95, y + 1.35, 9.6, 'e', '正 正 正 正 正 一', .7, '#4a3a2a'); plate(w, -89, y + 1, 7, 'w', ['探视：', '母亲可以', '手枪不行', '（已进）'], 'dark_oak', 'yellow'); chairs(w, -90, y, 11, 'n', 'hide'); lantern(w, -90, y + 2, 8); w.set(-94, y + 2, 11, 'light[level=6]')
    # east wing: headmaster's room, then the half the guns took
    w.clear(-73, y, -8, -67, y + 3, 11); w.replace(-73, y + 4, -8, -67, y + 4, -2, 'air', 'spruce_planks')
    for i, s in enumerate(cream): w.fill(-73, y + i, -1, -67, y + i, -1, s)
    op(w, 'w', -74, -5, y, 1, 3, A.door, back=0, sch='vino', top='lattice', hood=None, wood='dark_oak', open=True); w.set(-75, y - 1, -5, 'stone_brick_stairs[facing=east]'); deck(w, -73, -8, -67, -2, f, 'A:tablas'); w.fill(-66, y + 1, -5, -66, y + 2, -4, 'iron_bars')
    F.desk(w, -67, y, -5, 'west', items=('oil_lamp', 'book_stack')); chairs(w, -68, y, -5, 'e', 'cane', 'dark_oak'); F.bookcase(w, -70, y, -8, 'south', 3, 3, 'dark_oak', .5, False); F.globe(w, -72.4, y, -7.4, .9); F.rug(w, -71, -5, -69, -3, y, 'brown')
    plate(w, -71, y + 1, -2, 'n', ['校规', '说谎：辣椒一只', '真话：', '辣椒两只'], 'dark_oak', 'yellow'); plate(w, -67, y + 2, -7, 'w', ['堂梅尔乔', '校长', '只打左手', ''], 'dark_oak', 'yellow'); lantern(w, -70, y + 3, -5, 0); w.set(-70, y + 4, -5, 'spruce_planks')
    blast(w, -69, y + 3.5, 7, 7.5, 4.8, 6.4, (-76, y, 0, -63, y + 9, 14), 421); w.mix(-73, f, 0, -67, f, 11, {'polished_andesite': 2, 'coarse_dirt': 2, 'grass_block': 3, 'cobblestone': 1}); w.mix(-73, f - 1, 0, -67, f - 1, 11, {'dirt': 1}); rubble(w, -70, 9.5, 3.0, 1.8, y, .8); rubble(w, -68, 2, 1.8, 1.2, y, .8); rubble(w, -64.6, 7, 2.2, 1.0, G + 1, .7)
    w.set(-69, G + 7, 11, 'air')
    for x, z in ((-71, 3), (-69, 6)): w.is_air(x, y, z) and w.name(x, f, z) in ('grass_block', 'coarse_dirt') and w.set(x, y, z, 'red_tulip')
    w.fill(-72, y, 6, -72, y, 9, 'dark_oak_log[axis=z]'); w.set(-71, y, 9, 'dark_oak_log[axis=x]'); cannon(w, -71.4, y, 3.4, 60, 1.0); w.emit(-70, y + 2, 8, 'smoke', (1.5, .3, 1.5), .005, 1, 14, 40)
    for q in range(26):
        x, z = int(w.rng.integers(-73, -66)), int(w.rng.integers(0, 12))
        if w.is_air(x, y, z) and w.name(x, f, z) == 'grass_block': w.set(x, y, z, ('short_grass', 'poppy', 'fern', 'oxeye_daisy')[int(w.rng.integers(4))])


def school_yard(w):
    y = G + 1
    # stocks: three round holes for heads that asked too much
    w.fill(-83, y, 1, -83, y + 2, 1, 'stripped_dark_oak_log'); w.fill(-79, y, 1, -79, y + 2, 1, 'stripped_dark_oak_log'); w.fill(-83, G, 0, -79, G, 2, 'spruce_planks')
    for x in (-82, -81, -80): w.set(x, y + 1, 1, 'mangrove_trapdoor[facing=south,open=true]'); w.set(x, y + 2, 1, 'dark_oak_slab')
    w.set(-83, y + 3, 1, 'dark_oak_slab'); w.set(-79, y + 3, 1, 'dark_oak_slab'); w.sign(-78, y, 2, ['颈手枷', '老师站这边', '学生站那边', '随时对调'], rot=1, wood='dark_oak', color='yellow')
    people.put(w, -80.5, y, 1.75, 'townsman_a', yaw=180, pose='crouching', hat=False); hat(w, -79.3, y, 2.9, 'hat_panama', 30)
    # flag, tree, scarecrow for target practice, gun at the gate
    w.fill(-77, y, -5, -77, y + 8, -5, 'spruce_fence'); w.set(-77, G, -5, 'cobblestone'); [w.block_display(-75.95 + .5 * k, y + 7.5 - .05 * k * k, -4.5 + .1 * (k % 2), 'red_wool', (.52, 1.1, .05), -8 + 16 * (k % 2), extra='{brightness:{sky:15,block:0},view_range:1.4f}') for k in range(4)]
    flora.mango(w, -84, G, 7, .7); w.fill(-86, y, 5, -86, y, 7, 'spruce_stairs[facing=west]'); w.fill(-76, y, 8, -76, y + 1, 8, 'spruce_fence'); bx(w, -75.5, y + .9, 8.5, 'hay_block', (.6, .8, .4)); bx(w, -75.5, y + 1.45, 8.5, 'stripped_spruce_log[axis=x]', (1.7, .1, .1)); bx(w, -75.5, y + 1.72, 8.5, 'hay_block', .42); hat(w, -75.5, y + 2.12, 8.5, 'hat_peaked', 180, 0, .7); [bx(w, -75.6 + .12 * k, y + 1.1 + .15 * (k % 2), 8.29, 'black_concrete', (.05, .05, .02)) for k in range(4)]
    w.sign(-77, y, 7, ['保守派', '（稻草）', '今日阵亡', '四次'], rot=5, wood='spruce'); cannon(w, -81.6, y, -6.2, 180, 1.1)
    A.lamp(w.frame(-86, G, -7), 'aceite'); A.lamp(w.frame(-79, G, 10, 2), 'aceite'); tufts(w, -87, -8, -75, 11, 40); hen(w, -77.5, y, 4.4, 80)
    w.replace(-87, y + 1, -8, -86, y + 4, 11, [n for n in A.bl.BLOCK_PROPS if n.endswith('_leaves')], 'air'); w.set(-87, y, 11, 'water_cauldron[level=3]'); plate(w, -83, y + 1, 11, 'n', ['后门', '逃课往左', '逃兵往右', ''], 'spruce')


# ------------------------------------------------------------------ workers' eating house
def eating(w):
    y = G + 1; w.clear(-118, y, -17, -106, y + 4, -5); deck(w, -118, -17, -106, -10, G, {'packed_mud': 3, 'mud_bricks': 1}); deck(w, -118, -8, -112, -5, G, 'A:cocina')
    w.fill(-117, y, -18, -116, y + 2, -18, 'air'); [w.door(x, y, -18, 'south', 'dark_oak', h, o) for x, h, o in ((-116, 'left', True), (-117, 'right', True), (-107, 'left', True), (-108, 'right', True))]; w.set(-117, y + 2, -18, 'birch_trapdoor[facing=north,open=true]'); w.set(-116, y + 2, -18, 'birch_trapdoor[facing=north,open=true]')
    w.replace(-118, G + 6, -17, -106, G + 6, -5, 'air', 'spruce_planks')
    for i, s in enumerate(('dark_prismarine', 'waxed_oxidized_copper', 'bone_block', 'bone_block', 'bone_block')): w.fill(-118, y + i, -9, -111, y + i, -9, s); w.fill(-111, y + i, -9, -111, y + i, -5, s)
    for z in (-16, -13, -10): w.fill(-118, y + 4, z, -106, y + 4, z, 'stripped_spruce_log[axis=x]')
    idoor(w, -111, y, -7, 'west', 'spruce', True); w.clear(-116, y + 1, -9, -113, y + 1, -9); w.fill(-116, y + 1, -9, -113, y + 1, -9, 'air'); w.fill(-116, y, -9, -113, y, -9, 'spruce_planks'); w.fill(-116, y, -10, -113, y, -10, 'spruce_slab[type=top]')
    for z, a in ((-15, -112), (-12, -112)):
        table(w, a, y, z, 7, 1, 'spruce', 'trestle'); F.bench(w, a - 1, y, z + 1, 'south', 4, 'plank'); F.bench(w, a - 1, y, z - 1, 'south', 4, 'plank'); F.bench(w, a + 3, y, z + 1, 'south', 2, 'plank')
        for k in range(6): thing(w, a - 2.4 + 1.05 * k, y + 1.07, z + (.3 if k % 2 else .7), 'mushroom_stew' if k % 3 else 'bowl', .36, 40 * k)
        F.candles(w, a + 1, y + 1, z, 2); pa.put(w, a - 1.4, y + 1.05, z + .5, 'bread_basket', 20 * z, .32)
    people.put(w, -112.6, y + .5, -13.5, 'worker', yaw=180, sit=True, hand=False)
    # serving hatch and kitchen
    F.pot(w, -114.5, y + 1, -9.5, .6); thing(w, -113.4, y + 1.02, -9.5, 'mushroom_stew', .4)
    for x in (-118, -116): w.set(x, y, -5, 'campfire[lit=true,facing=north]'); w.set(x, y + 1, -5, 'water_cauldron[level=3]'); w.emit(x + .5, y + 2.2, -4.5, 'cloud', (.2, .1, .2), .01, 1, 12, 20)
    w.fill(-117, y, -5, -117, y + 1, -5, 'mud_bricks'); w.fill(-115, y, -5, -115, y + 1, -5, 'mud_bricks'); w.set(-117, y + 2, -4, 'spruce_planks'); w.set(-117, G + 1, -4, 'dark_prismarine'); w.fill(-117, G + 2, -4, -117, G + 3, -4, 'bone_block'); op(w, 's', -4, -113, y, 1, 3, A.door, back=0, sch='verdemar', top='lattice', step=False, hood=None)
    people.put(w, -114.6, y, -6.6, 'townswoman_b', yaw=60, hat=False); table(w, -113, y, -8, 1, 1, 'spruce'); thing(w, -112.5, y + 1.06, -7.5, 'potato', .4, 20); thing(w, -112.3, y + 1.06, -7.3, 'carrot', .4, 80); F.sack(w, -112.5, y, -4.6 - .1, 'beans', .9); shelf(w, -118, y + 2, -7, 'e', ['bowl', 'bowl', 'honey_bottle']); shelf(w, -118, y + 2, -8, 'e', ['bowl', 'potato', 'bread']); lantern(w, -115, y + 4, -7, 1); w.set(-118, y, -8, 'decorated_pot')
    # wages on the wall
    for k in range(6): w.frame_item(-110 + k % 3, y + 1 + k // 3, -5, 'north', '{id:"minecraft:%s",count:1}' % ('paper' if k != 4 else 'map'), invisible=True)
    w.fill(-110, y, -4, -107, y, -4, 'dark_prismarine'); plate(w, -107, y + 2, -5, 'n', ['火腿券', '不能吃', '不能换', '可以贴墙'], 'spruce'); plate(w, -107, y + 1, -5, 'n', ['今日菜单', '米饭 豆子', '豆子 米饭', ''], 'spruce')
    for k in range(3): bx(w, -109.4 + 1.1 * k, y + 3.1, -9.5, 'stripped_mangrove_log', (.28, .6, .3), 20 * k); bx(w, -109.4 + 1.1 * k, y + 3.7, -9.5, 'white_wool', (.04, .5, .04))
    plate(w, -106, y + 3, -11, 'w', ['弗吉尼亚火腿', '只可远观', '', ''], 'spruce'); w.painting(-118, y + 1, -12, 'east', 'macondo:company_poster'); w.set(-106, y, -17, 'barrel[facing=up]'); F.oil_lamp(w, -105.5, y + 1, -16.5, .5)
    lantern(w, -112, y + 3, -13, 0); lantern(w, -108, y + 3, -16, 0); lantern(w, -115, y + 3, -16, 0); lantern(w, -109, y + 3, -10, 0); w.animal(-105.5, y + .0, -10.6, 'cat', 90, '{variant:"minecraft:tabby",Sitting:1b,Silent:1b}')
    # tables outside in Street B
    for z in (-14, -9): w.set(-103, G + 1, z, 'barrel[facing=up]'); stool(w, -102.2, G + 1, z + .9); stool(w, -101.6, G + 1, z + .2); mug(w, -102.4, G + 2, z + .4)
    w.text(-112, G + 5.1, -18.3, '工 人 食 堂', 2.0, 180, color='#17463a')


# ------------------------------------------------------------------ printing press, and what is printed behind it
def press(w):
    y = G + 1; w.clear(-134, y, -17, -123, y + 5, 2); deck(w, -134, -17, -123, -6, G, {'spruce_planks': 4, 'dark_oak_planks': 2, 'oak_planks': 1}); deck(w, -134, -4, -123, 2, G, {'packed_mud': 3, 'coarse_dirt': 1})
    for i in range(6): w.fill(-134, y + i, -5, -123, y + i, -5, 'bricks' if i else 'stone_bricks')
    for z in (-15, -11, -7, -2, 1): w.fill(-134, y + 4, z, -123, y + 4, z, 'stripped_spruce_log[axis=x]')
    w.replace(-134, G + 7, -17, -123, G + 7, 2, 'air', 'spruce_planks')
    table(w, -132, y, -12, 3, 1, 'spruce', face='e'); [bx(w, -131.8 + .16 * (k % 4), y + 1.05, -12.4 + .2 * (k // 4), 'iron_block', (.1, .1, .1), 0, .3) for k in range(12)]; thing(w, -131.4, y + 1.06, -11.2, 'ink_sac', .4); word(w, -134, y + 2.9, -12.0, 'e', '铅字：缺“自由”二字', .8, '#f0e6cc')
    # paper: bales, reams, sheets drying
    for x, yy, z in ((-124, 0, -17), (-123, 0, -17), (-123, 1, -17), (-123, 0, -16)): w.set(x, y + yy, z, 'mushroom_stem')
    for k in range(4): bx(w, -124.3 + .1 * k, y + .24 * k + (0 if k else 0), -14.4, ('white_concrete', 'white_terracotta')[k % 2], (.95 - .06 * k, .24, .7), 6 * k)
    for r, z in enumerate((-14.2, -8.4)):
        A.rope(w, (-134, y + 3.4, z), (-122, y + 3.4, z + .4), .25, 'white_wool', .03, 4)
        for k in range(7): w.block_display(-133 + 1.45 * k + .4 * r, y + 2.45 + .1 * abs(k - 3) * .5, z + .06 * k, 'white_concrete', (.62, .85, .02), 4 * (k % 3) - 4, 3 * (k % 2), extra='{view_range:.6f}')
        w.text(-131.55 + .4 * r, y + 2.75, z + .02 + .1, ('罢工', '寻牛')[r], 1.0, 0, color='#151515'); w.text(-128.65 + .4 * r, y + 2.75, z + .02 + .2, ('讣告\n（留空）', '本镇\n无事')[r], .8, 0, color='#151515')
    plate(w, -126, y + 2, -6, 'n', ['本店印刷', '喜帖 讣告', '其他', '（请咳嗽两声）'], 'dark_oak', 'yellow'); pinned(w, -128, y + 2, -6, 'n', 'paper'); pinned(w, -129, y + 1, -6, 'n', 'map'); w.painting(-124, y + 1, -6, 'north', 'macondo:cinema_poster_b'); F.oil_lamp(w, -131.5, y + 1.05, -10.3, .5); chairs(w, -131, y, -12, 'w', 'stool')
    lantern(w, -130, y + 3, -15); lantern(w, -126, y + 3, -11); lantern(w, -131, y + 3, -7); w.sound_spot(-127, y + 1, -10, 'event.typewriter', 300, 9, .6); cat(w, -122.5, y + 1, -15.5, 'all_black', 90)
    # hidden door behind the paper
    w.clear(-131, y, -5, -131, y + 1, -5); w.door(-131, y, -5, 'south', 'spruce', 'left', True); w.fill(-133, y, -6, -132, y + 1, -6, 'mushroom_stem'); bx(w, -131.7, y + 2, -5.5, 'mushroom_stem', (.9, .5, .8), 10); w.set(-130, y, -6, 'mushroom_stem')


def strike(w):
    """Back room: lamp, table, demands. Jose Arcadio Segundo counts who is here."""
    y = G + 1; w.fill(-134, y, -4, -134, y, 2, 'stone_bricks'); w.fill(-134, y, 2, -134, y, 2, 'air')
    w.clear(-134, y, -4, -134, y, 2); table(w, -129, y, -1, 4, 2, 'spruce', 'trestle')
    F.oil_lamp(w, -128.2, y + 1.05, .0, .6, 14); pa.put(w, -127.2, y + 1.05, -.4, 'coffee_pot', 30, .36); [mug(w, -129.4 + .9 * k, y + 1.05, -.7 + .5 * (k % 2)) for k in range(4)]
    for k in range(3): bx(w, -129.6 + .5 * k, y + 1.05, .45, 'white_concrete', (.34, .1 + .06 * (k % 2), .46), 7 * k - 5)
    sheets(w, [(-130, -1), (-129, 0), (-127, 0), (-128, -1)], 6, y + 1.07); word(w, -129.1, y + 1.24, .7, 's', '罢工', .6, '#8a1010'); w.ents[-1]['Rotation'][1] = type(w.ents[-1]['Rotation'][1])(-90)
    bench(w, -130, -2, -127, -2, y, 's'); bench(w, -130, 1, -128, 1, y, 'n')
    people.put(w, -129.5, y + .5, -1.7, 'worker', yaw=0, sit=True, hand=False, hat=False); people.put(w, -127.5, y + .5, -1.7, 'worker', yaw=20, sit=True, hand=False); people.put(w, -128.6, y + .5, 1.75, 'worker_woman', yaw=180, sit=True, hand=False); people.put(w, -126.0, y, .4, 'jose_arcadio_segundo', yaw=95)
    for k, t in enumerate((['一', '茅房要真的', '不要箱子', ''], ['二', '工钱要钱', '不要火腿', ''], ['三', '药片', '要分颜色', ''], ['四', '承认我们', '存在', ''])): plate(w, -130 + k, y + 2, -4, 's', t, 'spruce')
    word(w, -128, y + 3.0, -4, 's', '四 条', 1.6, '#a01818'); w.painting(-124, y + 1, -4, 'south', 'macondo:company_poster'); bx(w, -123.5, y + 2.3, -3.93, 'red_wool', (1.2, .08, .02), 0)
    # a banner half painted, hats that stay near the door, bundles by the back way
    bx(w, -133.0, y + .04, .6, 'red_wool', (.95, .02, 3.6)); word(w, -133.0, y + .08, 1.6, 'e', '面包与', 2.0, '#ffffff'); w.ents[-1]['Rotation'][1] = type(w.ents[-1]['Rotation'][1])(-90); bx(w, -132.2, y, 2.2, 'cauldron', .4); thing(w, -132.5, y + .1, 1.4, 'brush', .5, 60)
    for k, h in enumerate(('hat_straw', 'hat_straw', 'hat_vueltiao')): hat(w, -133.86, y + 1.8, (-2.6, -1.6, 1.5)[k], h, 90, 82)
    for x, z in ((-123, 2), (-124, 2)): w.set(x, y, z, 'barrel[facing=up]')
    pb.put(w, -122.6 - .2, y + 1, 2.4, 'signal_lamp', 160); F.sack(w, -125.6, y, 2.4, 'closed', .9); w.set(-123, y, -4, 'mushroom_stem'); w.set(-123, y + 1, -4, 'mushroom_stem'); w.set(-131, y + 3, -2, 'lantern[hanging=true]'); light(w, -126, y + 3, 1, 7)
    w.set(-126, y + 3, -2, 'lantern[hanging=true]'); w.sound_spot(-128, y + 1, 0, 'place.crowd_market', 720, 6, .18)


def press_front(w):
    w.text(-128, G + 5.3, -18.3, '印 刷 所', 2.2, 180, color='#e9dcc0'); hang(w, -132, G + 4, -19, 'w', ['印刷', '喜帖', '讣告', '其他'], 'dark_oak', 'yellow')
    A.lamp_wall(w.frame(-127, G + 4, -18, 2), 'aceite')


# ------------------------------------------------------------------ pawnshop: everything the town has given up
def pawn(w):
    y = G + 1; x0, x1 = -148, -138; w.clear(x0, y, -17, x1, y + 4, -6); deck(w, x0, -17, x1, -10, G, 'A:tablas'); deck(w, x0, -8, x1, -6, G, {'spruce_planks': 2, 'oak_planks': 1})
    skin(w, x0, -17, x1, -6, y, ('stripped_warped_hyphae', 'yellow_terracotta', 'yellow_terracotta', 'orange_terracotta', 'smooth_sandstone'), 5, ''); 
    for i, s in enumerate(('stripped_warped_hyphae', 'orange_terracotta', 'orange_terracotta', 'yellow_terracotta', 'yellow_glazed_terracotta')): w.fill(x0, y + i, -9, x1, y + i, -9, s)
    idoor(w, -139, y, -9, 'south', 'dark_oak', True); [w.fill(x, y + 4, -17, x, y + 4, -6, 'dark_oak_slab[type=top]') for x in (-147, -144, -141)]
    # counter behind a brass grille
    w.fill(x0, y, -13, -141, y, -13, 'dark_oak_planks'); w.fill(x0, y + 1, -13, -141, y + 2, -13, 'waxed_copper_bars'); w.clear(-145, y + 1, -13, -144, y + 1, -13); w.fill(x0, y + 3, -13, -141, y + 3, -13, 'dark_oak_slab')
    for x in range(x0, -140): w.set(x, y, -14, 'dark_oak_trapdoor[facing=north,open=true]')
    F.scales(w, -143.4, y + 1.0, -12.5, .8); w.set(-141, y + 1, -13, 'dark_oak_planks'); w.set(-141, y + 2, -13, 'dark_oak_planks'); people.put(w, -144.0, y, -11.4, 'arab_merchant', yaw=180); w.set(-145, y + 1, -13, 'air')
    plate(w, -141, y + 1, -14, 'n', ['当票勿失', '旧物勿念', '', ''], 'dark_oak', 'yellow')
    # shelves: one prop, one story
    w.fill(x0, y, -10, -141, y, -10, 'spruce_planks'); w.fill(x0, y + 2, -10, -141, y + 2, -10, 'spruce_slab[type=bottom]'); w.fill(x0, y + 1, -10, x0, y + 1, -10, 'air')
    low = (('gramophone', 0), ('music_box', 20), ('toy_monkey_drum', -20), ('astrolabe', 10), ('typewriter', -10), ('sextant', 15), ('compass_box', 0), ('toy_ballerina', 10))
    for k, (n, a) in enumerate(low): pa.put(w, x0 + .5 + k * 1.0, y + 1, -9.5, n, 180 + a, {'gramophone': .42, 'astrolabe': .4}.get(n))
    up = (('toy_bear_clock', 0), ('soup_tureen', 10), ('chamberpot_gold', 0), ('coffee_pot', 20), ('book_stack', 0), ('water_pipe', 0), ('music_box', -15), ('retort_stand', 0))
    for k, (n, a) in enumerate(up): pa.put(w, x0 + .5 + k * 1.0, y + 2.5, -9.5, n, 180 + a, {'water_pipe': .4, 'retort_stand': .45}.get(n))
    pa.put(w, -140.2, y + 1.9, -9.0, 'cuckoo_clock', 180, .5, on='wall')
    # customers' side: big things
    pa.put(w, -147.4, y, -16.3, 'telescope', 30); pb.put(w, -145.9, y, -16.2, 'saint_joseph_whole', 0, .55); pa.put(w, -138.5, y, -11.2, 'trunk_stack', 90); pa.put(w, -138.6, y, -13.2, 'sewing_machine', 90); pb.put(w, -139.2, y + 2.6, -15.4, 'bicycle', 90, .6); [A.rope(w, (-139.7 + .9 * k, y + 5, -15.4), (-139.7 + .9 * k, y + 3.4, -15.4), 0, 'black_concrete', .03) for k in (0, 1)]
    w.painting(x0, y + 1, -11, 'east', 'macondo:founders_portrait'); w.frame_item(x1, y + 2, -12, 'west', '{id:"minecraft:goat_horn",count:1}'); w.frame_item(x1, y + 3, -12, 'west', '{id:"minecraft:spyglass",count:1}')
    for k, (x, z, t) in enumerate(((-147, -14, ['望远镜', '两个月就回来', '四十年了', '']),)): plate(w, x0, y + 2, -16, 'e', t, 'spruce')
    for k, t in enumerate((['火腿券两张', '换现钱一张', '', ''],)): plate(w, x1, y + 1, -16, 'w', t, 'spruce')
    lantern(w, -144, y + 3, -16, 0); lantern(w, -147, y + 3, -11, 0); lantern(w, -141, y + 3, -15, 0); pa.put(w, -141.2, y, -16.5, 'macaw_perch', 10); F.rug(w, -144, -16, -142, -15, y, 'persian')
    # store room: wedding dresses, seven clocks at seven times, a bath full of umbrellas
    bx(w, -143.5, y + 2.55, -5.7, 'gold_block', (6.4, .05, .05)); [coat(w, -146.3 + .62 * k, y + 2.12, -5.62, c, 180, .7) for k, c in enumerate((0xf4f0e6, 0xf4f0e6, 0xe8d8e0, 0x2a2a30, 0x8a1a1a, 0x28405a, 0xf4f0e6, 0x5a4a2a))]
    pb.put(w, -146.6, y, -7.3, 'bathtub', 0, .62); [pb.put(w, -147.0 + .3 * k, y + .5, -7.3, 'umbrella_closed', 40 * k) for k in range(4)]
    for k in range(4): F.prop(w, -145.4 + 1.3 * k, y + 1.5 + .2 * (k % 2), -7.85, ('wall_clock', 'cuckoo_clock')[k % 2], .95, 0)
    pa.put(w, -143.4, y, -7.3, 'chamberpot_stack', 0); pa.put(w, -141.9, y, -5.7, 'suitcase', 180); w.set(-141, y, -8, 'chest[facing=south]'); plate(w, -141, y + 2, -8, 's', ['嫁衣三件', '其中一件', '穿过一次', ''], 'spruce'); lantern(w, -144, y + 3, -7, 0); w.set(x0, y, -6, 'barrel[facing=up]')
    w.text(-140.8, G + 5.1, -18.3, '当 铺', 2.2, 180, color='#f4e7c4'); hang(w, -143, G + 4, -19, 'e', ['当', '现钱', '不还价', ''], 'warped', 'yellow')
    # roof terrace with washing and a chair for the sunset
    Y = G + 7; pb.put(w, -143.5, Y, -14.5, 'sheets_line', 0, .95); pb.put(w, -143.6, Y, -12.2, 'sheets_line', 5, .95); chairs(w, -147, Y, -8, 'w', 'wicker'); w.set(-147, Y, -7, 'barrel[facing=up]'); mug(w, -146.4, Y + 1, -6.5); w.set(-138, Y, -17, 'potted_azalea_bush'); w.set(-148, Y, -17, 'potted_bamboo'); cat(w, -140.4, Y, -7.4, 'red', 130); w.set(-139, Y, -7, 'spruce_fence'); w.set(-139, Y + 1, -7, 'lantern'); F.crates(w, -139, Y, -9, 1, 1, 1, 'orange'); w.set(-138, Y, -13, 'decorated_pot')


# ------------------------------------------------------------------ bakery
def bakery(w):
    y = G + 1; w.clear(-112, y, 9, -106, y + 4, 21); deck(w, -112, 16, -106, 21, G, 'A:ladrillo'); deck(w, -112, 9, -106, 14, G, 'A:cocina')
    skin(w, -112, 9, -106, 21, y, ('mud_bricks', 'smooth_sandstone', 'smooth_sandstone', 'yellow_terracotta', 'spruce_planks'), 5, '')
    for i, s in enumerate(('mud_bricks', 'smooth_sandstone', 'smooth_sandstone', 'yellow_terracotta', 'spruce_planks')): w.fill(-112, y + i, 15, -106, y + i, 15, s)
    w.replace(-112, G + 6, 9, -106, G + 6, 21, 'air', 'spruce_planks'); [w.fill(-112, y + 4, z, -106, y + 4, z, 'stripped_spruce_log[axis=x]') for z in (11, 13, 17, 20)]; idoor(w, -107, y, 15, 'north', 'spruce', True)
    # shop
    w.fill(-111, y, 18, -109, y, 18, 'spruce_planks'); bx(w, -109.5, y + 1, 18.5, 'smooth_quartz', (3.3, .06, 1.1)); pa.put(w, -110.5, y + 1.07, 18.5, 'candy_animals_tray', 0); pa.put(w, -109.4, y + 1.07, 18.5, 'bread_basket', 20); pa.put(w, -108.5, y + 1.07, 18.4, 'bread_basket', 60, .38)
    for x in (-112, -111, -110, -109):
        for k in (1, 2): shelf(w, x, y + k, 16, 's', [('bread', 'cookie', 'bread', 'pumpkin_pie', 'cake')[int(w.rng.integers(5))] for _ in range(3)])
    plate(w, -108, y + 2, 16, 's', ['糖果小动物', '绿鸡 粉鱼 黄马', '吃了睡不着', '概不负责'], 'spruce'); w.click(-110.5, y + 1, 18.5, 'mac_candy', 1, .8); lantern(w, -109, y + 3, 20); w.set(-112, y, 16, 'barrel[facing=up]'); w.set(-106, y, 21, 'potted_fern'); F.sacks(w, -106, y, 17, 'west', 1, ('flour',)); cat(w, -106.6, y, 19.7, 'red', 60)
    # oven room
    w.fill(-112, y, 9, -109, y, 10, 'mud_bricks'); smooth.smooth(w, -113, y + 1, 7, -108, y + 3, 11, lambda X, Y, Z: (((X + 110.5) / 2.3) ** 2 + ((Y - y - .4) / 2.3) ** 2 + ((Z - 8.8) / 2.2) ** 2 <= 1) & (X < -107.5) & (Z > 8.4) & (X > -112.6), {'full': 'packed_mud', 'stairs': 'mud_brick_stairs', 'slab': 'mud_brick_slab'}); w.fill(-111, y + 1, 10, -110, y + 1, 10, 'air'); w.set(-111, y + 1, 9, 'campfire[lit=true,facing=south]'); w.set(-110, y + 1, 9, 'campfire[lit=true,facing=south]'); light(w, -110, y + 1, 10, 13); bx(w, -110.0, y + 1, 10.7, 'mud_bricks', (2.2, .1, .5))
    w.fill(-111, y + 3, 9, -110, y + 4, 9, 'bricks'); table(w, -111, y, 13, 3, 1, 'spruce'); [bx(w, -111.4 + .55 * k, y + 1.05, 13.5 + .1 * (k % 2), 'smooth_sandstone', (.36, .18, .24), 20 * k) for k in range(5)]; bx(w, -109.7, y + 1.05, 13.6, 'white_concrete', (.6, .03, .5), 20)
    A.slat(w, (-107.4, y, 9.4), (-106.3, y + 2.5, 9.3), 'stripped_spruce_log', .08, .08); bx(w, -106.35, y + 2.2, 9.3, 'spruce_planks', (.5, .6, .06), 20); F.sack(w, -106.5, y, 11.6, 'flour', 1.0); F.sack(w, -106.6, y, 12.7, 'closed', .9); w.set(-108, y, 9, 'spruce_log[axis=z]'); w.set(-107, y, 9, 'spruce_log[axis=z]'); w.set(-108, y + 1, 9, 'spruce_log[axis=z]')
    plate(w, -112, y + 2, 12, 'e', ['鸡蛋三十六只', '正要打', '出门认亲', ''], 'spruce'); [thing(w, -111.6 + .16 * (k % 6), y + 1.07, 13.2 - .0 + .15 * (k // 6), 'egg', .16) for k in range(12)]; lantern(w, -108, y + 3, 13)
    w.emit(-110, G + 14.2, 9.5, 'campfire_cosy_smoke', (.1, 0, .1), .01, 1, 14, 80); w.sound_spot(-110, y + 1, 10, 'event.fire_wood', 400, 9, .7); w.text(-107, G + 5.1, 23.05, '面 包 房', 1.8, 0, color='#6a4a24')
    w.set(-114, G + 1, 21, 'spruce_log[axis=z]'); w.set(-114, G + 1, 20, 'spruce_log[axis=z]'); w.set(-114, G + 2, 20, 'spruce_log[axis=z]')


# ------------------------------------------------------------------ coffin maker
def coffin(w, x, y, z, L, W, wood='dark_oak', yaw=0, lid_=True, H=.5):
    """Plain coffin L long: body, lid with a raised strip, brass ends."""
    bx(w, x, y, z, f'{wood}_planks', (W, H, L), yaw); bx(w, x, y + H, z, f'stripped_{wood}_log', (W + .08, .08, L + .08), yaw) if lid_ else bx(w, x, y + H - .06, z, 'white_wool', (W - .14, .07, L - .14), yaw)


def coffins(w):
    y = G + 1; w.clear(-95, y, 15, -85, y + 3, 21); deck(w, -95, 15, -85, 21, G, {'packed_mud': 3, 'coarse_dirt': 2, 'hay_block': 0.15}); w.replace(-95, G + 5, 15, -85, G + 5, 21, 'air', 'spruce_planks')
    w.clear(-94, y, 22, -90, y + 3, 22); [w.fill(-95, y + 3, z, -85, y + 3, z, 'stripped_spruce_log[axis=x]') for z in (17, 20)]
    F.workbench(w, -92, y, 15, 'south', 3); [w.block_display(-94.75 + .22 * k, y, 15.35 + .05 * (k % 2), ('spruce_planks', 'oak_planks', 'dark_oak_planks')[k % 3], (.2, 3.0 - .1 * (k % 3), .06), 2 * k, 3, extra='{view_range:.6f}') for k in range(6)]
    # orders of the house: the giant, the twins, the grandmother
    coffin(w, -93.0, y + .35, 19.2, 2.3, 1.1, 'dark_oak'); [bx(w, -93.0, y, 19.2 + d, 'stripped_oak_log[axis=x]', (1.4, .35, .2)) for d in (-.8, .8)]; [bx(w, -93.0, y + .9, 19.2 + d, 'iron_block', (1.24, .06, .16)) for d in (-.75, 0, .75)]
    w.sign(-95, y, 20, ['两米三', '铁板 钢栓', '火药味不退', '不保修'], rot=13, wood='dark_oak', color='white')
    for k, x in enumerate((-88.4, -86.9)): coffin(w, x, y + .3, 18.4, 1.9, .7, 'spruce'); bx(w, x, y, 18.4, 'stripped_oak_log[axis=x]', (.9, .3, 1.2)); word(w, x, y + .92, 18.6, 's', '第二', .9, '#e8dcc0'); w.ents[-1]['Rotation'][1] = type(w.ents[-1]['Rotation'][1])(-90)
    plate(w, -86, y + 1, 15, 's', ['双胞胎两口', '左边是右边', '右边是左边', '抬错不退'], 'spruce'); w.set(-89, y, 15, 'barrel[facing=up]'); coffin(w, -88.5, y + 1.0, 15.5, .36, .62, 'spruce', 0, False, .24); plate(w, -89, y + 2, 15, 's', ['老太太一位', '照洋娃娃的', '尺寸下料', ''], 'spruce')
    coffin(w, -90.6, y, 17.2, 2.1, .85, 'oak', 90, False); hat(w, -91.4, y + 1.08, 15.6, 'hat_straw', 30)
    w.set(-85, y, 21, 'chest[facing=west]'); w.set(-85, y, 15, 'barrel[facing=up]'); F.oil_lamp(w, -84.5, y + 1, 15.5, .5); [thing(w, -92 + float(w.rng.uniform(-2, 3)), y + .01, 17.6 + float(w.rng.uniform(-1, 3)), 'stick', .3, 50 * k) for k in range(6)]; lantern(w, -92, y + 2, 20, 0); lantern(w, -87, y + 2, 17, 0)
    word(w, -92, y + 3.05, 22.5 + .5, 's', '棺材：可赊账', 1.5, '#3a2a1a'); plate(w, -89, y + 1, 23, 's', ['试躺免费', '别睡着', '', ''], 'spruce')


# ------------------------------------------------------------------ the man who mends clocks
def clocks(w):
    y = G + 2; x0, x1, z0, z1 = -79, -75, 16, 20
    room(w, x0, z0, x1, z1, y, 4, ('stripped_warped_hyphae', 'smooth_quartz', 'smooth_quartz', 'cyan_glazed_terracotta'), 'T:star', 'spruce_planks', 'dark_oak_slab', 'x', 2, 0)
    w.clear(-76, y, 21, -76, y + 2, 21); w.clear(-79, y, 21, -78, y + 2, 21); w.fill(-80, y, 21, -80, y + 2, 21, 'smooth_quartz'); w.clear(-74, y + 1, 17, -74, y + 2, 18)
    for k, (x, h, n) in enumerate(((-78.5, 1.5, 'wall_clock'), (-77.6, 2.1, 'cuckoo_clock'), (-76.7, 1.45, 'wall_clock'), (-75.7, 2.05, 'cuckoo_clock'), (-77.6, .75, 'cuckoo_clock'))): F.prop(w, x, y + h - .3, 16.16, n, (1.2, .95, 1.1, .9, .8)[k], 0)
    for k, (z, h) in enumerate(((17.0, 1.7), (18.0, 1.2), (19.0, 1.8), (20.2, 1.4))): F.prop(w, -78.84, y + h - .3, z, ('cuckoo_clock', 'wall_clock')[k % 2], .95, -90)
    F.clock(w, x1, y, 16, 'west'); table(w, -78, y, 18, 2, 1, 'dark_oak'); pa.put(w, -77.7, y + 1.05, 18.4, 'toy_bear_clock', 0); pb.put(w, -76.4, y + 1.05, 18.5, 'clock_dancing', 0); [thing(w, -77.3 + .2 * k, y + 1.06, 18.75, ('gold_nugget', 'iron_nugget', 'clock', 'copper_nugget')[k], .22, 40 * k) for k in range(4)]; F.oil_lamp(w, -77.0, y + 1.05, 18.3, .42)
    stool(w, -77.0, y, 17.4); people.put(w, -77.0, y + .5, 17.4, 'gypsy_man', yaw=0, sit=True)
    plate(w, -77, y + 1, 20, 'n', ['全镇的钟', '一起敲', '只有我的', '各说各的'], 'warped', 'white'); lantern(w, -77, y + 2, 18); w.sound_spot(-77, y + 1, 18, 'event.clocks_noon', 1500, 9, .5); F.rug(w, -77, 19, -76, 20, y, 'blue')
    word(w, -77, G + 5.2, 22, 's', '修 钟', 2.0, '#1c4a52')


# ------------------------------------------------------------------ West Indian street: wooden houses on stilts
def stilt(w, x, z, turns, sch, kind, pitch=.5, W=11, D=9, part=1, wear=.4, rail='fence', frieze='birch', win=2, pcol=('stripped_mangrove_wood', 'smooth_sandstone')):
    """House on posts two blocks above the mud, front porch to the south of its own frame: porch z -1..0, body z -(D+1)..-2, floor block y=3.
    part = x of the wall between the two rooms.  Returns the frame; first air layer inside is y=4."""
    c = w.frame(x, G, z, turns); h = W // 2; s = A.scheme(sch); wood = s.wood.name; b = -(D + 1)
    for X in (-h, -h + 5, h) if W == 11 else (-h, 0, h):
        for Z in (0, -2, -6, b): c.set(X, 1, Z, 'cobblestone_wall'); c.set(X, 2, Z, f'stripped_{wood}_log' if Z == 0 else f'{wood}_fence')
    c.fill(-h, 3, b, h, 3, 0, 'spruce_planks'); c.replace(-h, 3, b, h, 3, 0, 'spruce_planks', 'oak_planks', .2); c.fill(-h, 3, 0, h, 3, 0, f'stripped_{wood}_log[axis=x]' if turns % 2 == 0 else f'stripped_{wood}_log')
    c.clear(-h + 1, 4, b + 1, h - 1, 7, -3)
    for a, o in (((-h, b, h, b), 'n'), ((-h, -2, h, -2), 's'), ((-h, b, -h, -2), 'w'), ((h, b, h, -2), 'e')): A.wall(c, *a, 4, 4, 'clapboard', sch, wear, o, frieze=frieze)
    top = A.roof(c, [(-h - 1, b - 1, h + 1, 1)], 8, kind, pitch, gables='ns', ridge=None)
    for side, line in (('s', -2), ('n', b)): A.roof_gables(c, top, side, line, -h, h, 8, A.scheme(sch).boards[-1])
    for X in (-h, -h + 3, h - 3, h): c.fill(X, 4, 0, X, 7, 0, f'{wood}_fence')
    c.fill(-h, 7, 0, h, 7, 0, f'stripped_{wood}_log[axis=x]')
    for X in range(-h + 1, h):
        if X not in (-h + 3, h - 3, 0, 1): A.rail(c, X, 0, X, 0, 4, wood, .22, rail)
    for i in range(3): c.fill(0, 3 - i, 1 + i, 1, 3 - i, 1 + i, f'{wood}_stairs[facing=north]')
    for i in (0, 1): c.fill(0, 2 - i, 1 + i, 1, 2 - i, 1 + i, f'{wood}_stairs[facing=south,half=top]')
    f = A.face(c, 0, 4, -2, 's'); A.door(f, 2, 3, sch, 'lattice', None, False, True); f = A.face(c, -h + 2, 5, -2, 's'); A.window_shutters(f, 2, 2, sch, True, None, hood=False)
    for side, X in (('w', -h), ('e', h)): f = A.face(c, X, 5, -8 if side == 'w' else -7, side); A.window_shutters(f, 2, 2, sch, True if win else 'half', 'slab', hood=False)
    f = A.face(c, 1, 4, b, 'n'); A.door(f, 1, 3, sch, 'lattice', None, False, False)
    for i in range(3): c.set(1, 3 - i, b - 1 - i, f'{wood}_stairs[facing=south]')
    if part is not None:
        c.fill(part, 4, b + 1, part, 4, -3, pcol[0]); c.fill(part, 5, b + 1, part, 7, -3, pcol[1]); idoor(c, part, 4, -5, 'east', wood, True)
    for Z in (-4, -7): c.fill(-h + 1, 7, Z, h - 1, 7, Z, f'stripped_{wood}_log[axis=x]')
    c.replace(-h + 1, 8, b + 1, h - 1, 8, -3, 'air', 'spruce_planks'); c.set(-h + 1, 6, 0, S('lantern', hanging=True)); return c


def paint(c, x0, z0, x1, z1, cols):
    """Inside colour of a board room: only the inner side of partition and outer walls below the lattice."""
    for i, s in enumerate(cols): c.fill(x0, 4 + i, z0, x1, 4 + i, z1, s)


def isle(w):
    """Seven houses, seven trades."""
    y = 4; F.SKIP = .15
    # 1 the choir: harmonium, hymn books, four people on the porch
    c = stilt(w, -144, 19, 0, 'rosa', 'zinc', part=2, wear=.35, pcol=('stripped_mangrove_wood', 'light_blue_terracotta'))
    F.piano(c, -3, y, -9, 'south'); c.set(-4, y, -9, 'barrel[facing=up]'); pa.put(c, -3.5, y + 1, -8.5, 'book_stack', 20, .4); F.bench(c, -2, y, -6, 'north', 3); F.bench(c, -2, y, -4, 'north', 3); F.rug(c, -3, -8, 0, -7, y, 'blue'); plate(c, 0, y + 2, -9, 's', ['圣歌练习', '悲伤的：每天', '快乐的：下周', ''], 'cherry'); c.painting(-1, y + 1, -9, 'south', 'macondo:saint_b'); c.set(-2, y + 2, -4, 'lantern[hanging=true]')
    F.bed_simple(c, 4, y, -9, 'south', 'white', 'pink'); F.side_table(c, 3, y, -9, 'south', 'spruce', 'crate', 'oil_lamp'); F.chest_of_drawers(c, 4, y, -4, 'west', 'spruce', 2, True); hat(c, 3.2, y + 1.7, -2.9, 'hat_ribbon_straw', 180, 80); F.rug(c, 3, -7, 4, -6, y, 'rose'); c.set(4, y + 2, -7, 'lantern[hanging=true]')
    F.rocking_chair(c, 4, y, -1, 'south', 10); c.sound_spot(0, y + 1, 0, 'place.crickets_dusk', 600, 14, .5)
    # 2 the frying pan
    c = stilt(w, -132, 19, 0, 'verdemar', 'zinc_rojo', part=-1, wear=.45, rail='low', pcol=('dark_prismarine', 'yellow_terracotta'))
    F.hearth(c, 1, y, -9, 'south'); c.set(3, y, -9, 'water_cauldron[level=3]'); F.water_jars(c, 4, y, -9, 'south'); F.kitchen_table(c, 2, y, -6, 'south', 2, 1); F.prop(c, 1.5, y + 3.9, -4.5, 'fish_string', 1.0, 0, True); F.prop(c, 3.6, y + 3.9, -5.4, 'banana_stem', 1.1, 30, True); [shelf(c, 4, y + 1 + k, -4, 'w', ['potato', 'honey_bottle', 'cocoa_beans'] if k else ['bowl', 'bowl', 'glass_bottle']) for k in (0, 1)]; F.sack(c, .6, y, -2.6 - .3, 'flour', .9); c.set(3, y + 2, -7, 'lantern[hanging=true]'); plate(c, 4, y + 2, -9, 's', ['炸饼', '香蕉的', '鱼的', '都有香蕉味'], 'warped', 'white')
    F.straw_mat(c, -4, y, -9, 'south', 'green'); F.straw_mat(c, -3, y, -9, 'south', 'yellow'); F.trunk(c, -2, y, -9, 'south'); F.rug(c, -4, -6, -3, -5, y, 'wayuu', 'stripes'); c.painting(-4, y + 1, -4, 'east', 'minecraft:plant'); c.set(-3, y + 2, -7, 'lantern[hanging=true]'); c.set(-4, y, -3, 'decorated_pot')
    c.set(-4, y, -1, 'barrel[facing=up]'); [thing(c, -3.7 + .22 * k, y + 1.03, -.6 + .1 * (k % 2), 'cookie', .3, 40 * k) for k in range(3)]
    # 3 night school of English
    c = stilt(w, -120, 19, 0, 'ocre', 'zinc_amarillo', part=1, wear=.3, pcol=('stripped_warped_hyphae', 'pink_terracotta'))
    F.blackboard(c, -3, y, -9, 'south', 3, ('GOOD MORNING', '天黑以后学'), False); F.school_desk(c, -3, y, -7, 'north', True); F.school_desk(c, -4, y, -4, 'north', True); F.globe(c, -.5, y, -8.4, .7); plate(c, 0, y + 1, -9, 's', ['第一课', '你好', '第二课', '欠我工钱'], 'bamboo'); c.painting(-4, y + 1, -5, 'east', 'macondo:flat_earth_orange'); c.set(-2, y + 2, -4, 'lantern[hanging=true]')
    F.bed_simple(c, 4, y, -9, 'south', 'white', 'yellow'); F.bookcase(c, 2, y, -9, 'south', 1, 2, 'spruce', .5, False); table(c, 4, y, -4, 2, 1, 'spruce', face='w'); pa.put(c, 4.5, y + 1.05, -3.4, 'book_stack', 90, .4); F.oil_lamp(c, 4.4, y + 1.05, -4.5, .5); F.rug(c, 3, -6, 4, -5, y, 'green'); c.set(3, y + 2, -7, 'lantern[hanging=true]')
    chairs(c, -4, y, -1, 's', 'hide'); c.set(3, y, -1, 'potted_fern')
    # 4 Nigromanta: a roof with holes, so the stars come in
    c = stilt(w, -144, 34, 2, 'turquesa', 'zinc_rojo', part=1, wear=.6, pcol=('stripped_mangrove_wood', 'orange_terracotta'))
    for x, z in ((-2, -6), (-3, -6), (-2, -7), (3, -8), (0, -4)):
        for yy in range(8, 14): c.name(x, yy, z) in ('spruce_planks', 'waxed_exposed_cut_copper_slab', 'granite_slab', 'waxed_cut_copper_slab', 'polished_granite_slab', 'waxed_exposed_cut_copper_stairs') and c.set(x, yy, z, 'air')
    F.bed_net(c, -4, y, -9, 'south', False, 'white', 'white'); c.set(-2, y, -6, 'water_cauldron[level=2]'); c.set(-1, y, -9, 'barrel[facing=up]'); F.candles(c, -1, y + 1, -9, 3); wash(c, -4, y, -4, 'e'); F.rug(c, -2, -5, -1, -4, y, 'wayuu', 'stripes'); plate(c, -2, y + 2, -9, 's', ['隔板很薄', '一家打呼', '整条街翻身', ''], 'mangrove', 'yellow'); c.set(-3, y + 2, -4, S('lantern', hanging=True))
    F.hearth(c, 3, y, -9, 'south'); F.pot(c, 3.2, y, -5.2, .55); thing(c, 3.2, y + .5, -5.2, 'chicken', .4); c.set(4, y, -3, 'decorated_pot'); shelf(c, 4, y + 2, -4, 'w', ['bowl', 'bone', 'honey_bottle']); plate(c, 4, y + 1, -5, 'w', ['鸡头汤', '治伤心', '不治欠债', ''], 'mangrove', 'yellow'); c.set(3, y + 2, -7, 'lantern[hanging=true]')
    cat(c, 2.4, y, -.6, 'black', 10); F.rocking_chair(c, -3, y, -1, 'south', -14); c.set(-4, y, -1, 'potted_flowering_azalea_bush')
    # 5 track worker, domino club on the porch
    c = stilt(w, -131, 34, 2, 'cal_azul', 'zinc', part=0, wear=.5, pcol=('stripped_warped_hyphae', 'lime_terracotta'))
    F.bed_simple(c, -4, y, -9, 'south', 'white', 'light_blue'); F.tool_rack(c, -2, y + 1, -9, 'south', 2, ('iron_pickaxe', 'iron_shovel', 'iron_axe')); c.set(-1, y, -9, 'chest[facing=south]'); pb.put(c, -2.6, y + .0, -8.4, 'signal_lamp', 20); F.rug(c, -3, -7, -2, -6, y, 'straw'); c.painting(-4, y + 1, -4, 'east', 'macondo:timetable'); c.set(-2, y + 2, -4, 'lantern[hanging=true]'); plate(c, -2, y + 2, -9, 's', ['火车准点', '人不准点', '工钱没点', ''], 'warped', 'white')
    F.kitchen_table(c, 3, y, -9 + 0, 'south', 2, 1); c.set(4, y, -6, 'campfire[lit=true,facing=west]'); c.set(4, y + 1, -6, 'water_cauldron[level=2]'); F.sack(c, 1.6, y, -8.4, 'beans', .9); shelf(c, 2, y + 2, -9, 's', ['bowl', 'potato', 'bread']); c.set(3, y + 2, -4, 'lantern[hanging=true]'); chairs(c, 2, y, -4, 'e', 'hide')
    c.set(-3, y, -1, 'barrel[facing=up]'); pb.put(c, -2.5, y + 1, -.5, 'dominoes', 30); stool(c, -3.55, y, -.4); stool(c, -1.5, y, -.5); hat(c, -3.55, y + .52, -.4, 'hat_straw', 30); mug(c, -2.2, y + 1.0, -.3)
    # 6 cricket club without an opponent
    c = stilt(w, -118, 34, 2, 'coral', 'zinc_pintado', part=-1, wear=.35, rail='low', pcol=('bricks', 'smooth_sandstone'))
    for k in range(5): A.slat(c, (.2 + .3 * k, y, -8.8), (.3 + .3 * k, y + 1.0, -8.95), 'stripped_birch_log', .14, .07)
    c.set(2, y, -9, 'dark_oak_planks'); bx(c, 2.5, y + 1, -8.5, 'gold_block', (.24, .06, .24)); bx(c, 2.5, y + 1.06, -8.5, 'gold_block', (.08, .16, .08)); bx(c, 2.5, y + 1.2, -8.5, 'gold_block', (.34, .3, .34)); bx(c, 2.85, y + 1, -8.4, 'red_terracotta', .12); plate(c, 2, y + 2, -9, 's', ['板球俱乐部', '队员十一名', '对手：待定', ''], 'spruce'); F.bench(c, 4, y, -6, 'west', 3, 'waiting', 'oak'); F.rug(c, 1, -7, 3, -5, y, 'persian'); c.painting(4, y + 2, -4, 'west', 'minecraft:sunset'); c.set(2, y + 2, -7, 'lantern[hanging=true]'); [hat(c, .2 + .6 * k, y + 1.9, -2.92, 'hat_panama', 180, 82) for k in range(1)]
    F.bed_simple(c, -4, y, -9, 'south', 'white', 'orange'); wash(c, -2, y, -9, 's'); F.trunk(c, -4, y, -5, 'east'); coat(c, -2.4, y + 1.5, -2.9 - .05, 0xf4f0e6, 180, .8); c.set(-3, y + 2, -7, 'lantern[hanging=true]'); F.rug(c, -4, -7, -3, -6, y, 'brown')
    chairs(c, 3, y, -1, 's', 'wicker')
    # 7 hats: straw in, hats out
    c = stilt(w, -105, 34, 2, 'malva', 'palma_gris', 1, part=1, wear=.45, pcol=('stripped_crimson_hyphae', 'yellow_terracotta'))
    for k in range(12): hat(c, -3.8 + .9 * (k % 4), y + .95 + .72 * (k // 4), -8.86, ('hat_straw', 'hat_vueltiao', 'hat_ribbon_straw', 'hat_straw', 'hat_panama')[k % 5], 0, 80)
    table(c, -3, y, -6, 3, 1, 'spruce'); bx(c, -3.2, y + 1.05, -5.5, 'hay_block', (.6, .16, .4), 10); hat(c, -1.6, y + 1.3, -5.5, 'hat_straw', 20, 0); c.set(-4, y, -4, 'hay_block'); c.set(-4, y + 1, -4, 'hay_block'); F.rug(c, -3, -5, -1, -4, y, 'wayuu', 'stripes'); c.set(0, y, -9, 'barrel[facing=up]'); c.set(0, y + 1, -9, 'hay_block'); c.painting(-4, y + 1, -5, 'east', 'macondo:cinema_poster_b'); stool(c, -2.2, y, -4.3); plate(c, 0, y + 2, -9, 's', ['草帽', '头大加价', '头空照付', ''], 'crimson', 'white'); c.set(-2, y + 2, -4, 'lantern[hanging=true]')
    F.bed_simple(c, 4, y, -9, 'south', 'white', 'purple'); c.set(3, y, -9, 'barrel[facing=up]'); F.oil_lamp(c, 3.5, y + 1, -8.5, .5); F.trunk(c, 4, y, -4, 'west'); F.birdcage(c, 3, y + 3, -6, bird=2); F.rug(c, 3, -7, 4, -6, y, 'rose'); c.painting(2, y + 1, -9, 'south', 'macondo:ursula_portrait')
    F.crates(c, 3, y, -1, 1, 1, 1, 'orange'); c.set(-4, y, -1, 'potted_azalea_bush')
    F.SKIP = .11


def under(w):
    """What lives between the stilts, and the mud before the steps."""
    y = G + 1
    for x, z, t in ((-144, 14, 0), (-120, 13, 0), (-131, 40, 2), (-105, 40, 2)): F.hammock(w.frame(x, 0, z, t), 0, y, 0, 'south', ('red', 'white')[abs(x) % 2], 4.6)
    for x, z in ((-147, 11), (-129, 12), (-118, 15), (-147, 41), (-128, 41), (-115, 43), (-103, 42)): w.set(x, y, z, ('barrel[facing=up]', 'composter[level=2]', 'hay_block', 'decorated_pot', 'chest[facing=south]')[abs(x + z) % 5])
    pb.put(w, -134.5, y, 13.5, 'bicycle', 30); F.crates(w, -141, y, 40, 2, 1, 2); w.animal(-119.5, y, 39.6, 'pig', 40, '{variant:"minecraft:warm",Silent:1b}'); w.animal(-117.6, y, 41.2, 'pig', 200, '{variant:"minecraft:warm",Age:-2000000000,Silent:1b}')
    for x, z, a in ((-141.5, 31.4, 30), (-122.4, 21.8, 200), (-107.7, 31.6, 120)): hen(w, x, y, z, a)
    for z in (22, 31):                                                              # planks over the worst of the mud
        for x in range(-149, -99):
            if w.is_air(x, y, z) and w.rng.random() < .55: w.set(x, y, z, 'spruce_slab' if w.rng.random() < .7 else 'oak_slab')


# ------------------------------------------------------------------ the house where everything is imaginary
def card(w, x, y, z, yaw=0, fall=0, color='birch_planks'):
    """Cardboard chair: two sheets and a back, ready to give way (fall in degrees)."""
    a = math.radians(yaw); F._d(w, x, y + .42, z, color, (.5, .04, .5), yaw, fall); F._d(w, x - .2 * math.cos(a), y, z - .2 * math.sin(a), color, (.04, .42, .46), yaw); fall < 20 and F._d(w, x + .2 * math.cos(a), y, z + .2 * math.sin(a), color, (.04, .42, .46), yaw); F._d(w, x + .23 * math.sin(a), y + .4, z - .23 * math.cos(a), color, (.5, .6, .04), yaw, -fall / 2)


def cut(w, x, y, z, item, s=1., yaw=0):
    """Flat cut-out standing up: exactly what an item picture is."""
    w.item_display(x, y + .45 * s, z, item, s, yaw, 0, 'fixed', '{}', '{view_range:.7f}')


def imaginary(w):
    # a palace front, one block thick, held up from behind
    x0, x1, z = -93, -69, 34; W = x1 - x0; y = G + 1
    w.fill(x0, y, z, x1, y + 8, z, 'pale_oak_planks'); w.fill(x0, y, z, x1, y + 1, z, 'cherry_planks')
    for i in range(6): w.fill(x0 + 7 + i, y + 9 + i // 2, z, x1 - 7 - i, y + 9 + i // 2, z, 'pale_oak_planks')
    w.fill(x0, y + 8, z + 0, x1, y + 8, z, 'birch_planks'); w.fill(x0, y + 4, z, x1, y + 4, z, 'birch_planks')
    for x in (x0, x0 + 6, x0 + 18, x1): w.fill(x, y, z, x, y + 8, z, 'stripped_birch_log')
    for x in (x0 + 2, x0 + 4, x0 + 8, x0 + 15, x0 + 20, x0 + 22): [w.set(x, y + k, z, 'warped_planks') for k in (5, 6)]; w.set(x, y + 7, z, 'light_blue_terracotta') if x in (x0 + 8, x0 + 15) else None
    for x in (x0 + 3, x0 + 21): [w.set(x, y + k, z, 'warped_planks') for k in (1, 2)]; w.set(x, y + 3, z, 'red_terracotta')
    w.clear(-82, y, z, -80, y + 2, z); w.set(-82, y + 3, z, 'birch_planks'); w.set(-81, y + 3, z, 'red_terracotta'); w.set(-80, y + 3, z, 'birch_planks')
    word(w, -80.5, y + 9.1, z, 'n', '想 象 楼', 3.2, '#a8325a'); word(w, -80.5, y + 7.25, z, 'n', '二楼是画的 · 一楼也差不多', 1.0, '#5a3a2a'); word(w, x0 + 3.5, y + 3.5, z, 'n', '（窗）', .9, '#1a3a3a'); word(w, x0 + 21.5, y + 3.5, z, 'n', '（也是窗）', .9, '#1a3a3a')
    for x in (x0 + 1, x0 + 7, x0 + 17, x1 - 1): A.slat(w, (x + .5, y + 6.6, z + 1.1), (x + .5, y, z + 4.2), 'stripped_spruce_log', .16, .16); w.set(x, y, z + 4, 'cobblestone_slab')
    # the real house: a shed
    a0, a1, b0, b1 = -88, -74, 37, 47; shell(w, a0, b0, a1, b1, G, 5, 'clapboard', 'gris', .6); deck(w, a0 + 1, b0 + 1, a1 - 1, b1 - 1, G, 'pale_oak_planks'); w.clear(a0 + 1, y, b0 + 1, a1 - 1, y + 3, b1 - 1)
    A.roof(w, [(a0 - 1, b0 - 1, a1 + 1, b1 + 1)], G + 5, 'zinc', .5, eave='spruce', ridge=None); w.replace(a0 + 1, G + 5, b0 + 1, a1 - 1, G + 5, b1 - 1, 'air', 'pale_oak_planks')
    op(w, 'n', b0, -82, y, 2, 3, A.door, back=0, sch='rosa', top='lattice', step=False, hood=None, open=True); op(w, 's', b1, -78, y, 1, 3, A.door, back=0, sch='rosa', top='lattice', step=False, hood=None, open=True); [op(w, sd, l, b0 + 4, y + 1, 2, 2, A.window_shutters, back=0, sch='rosa', sill=None, hood=False, open='half') for sd, l in (('w', a0), ('e', a1))]
    # paper on the walls: stripes that stop where the paper ran out
    for x in range(a0 + 1, a1):
        for k in range(4):
            for q in (b0, b1):
                if w.name(x, y + k, q) in ('acacia_log', 'pale_oak_log', 'spruce_planks', 'birch_trapdoor', 'oak_planks'): w.set(x, y + k, q, ('stripped_cherry_wood', 'pink_terracotta')[x % 2] if x + k < a1 - 2 else 'spruce_planks')
    paper_garden(w)


def paper_garden(w):
    """Garden of paper flowers behind the shed: flat pictures on sticks, a paper moon, a pond of cloth."""
    y = G + 1; x0, x1, z0, z1 = -89, -72, 48, 56
    A.fence(w, [(x0, z0 - 1 + 1), (x0, z1), (x1, z1), (x1, z0)], 'blanca', G, gaps=[(-81, z1), (-80, z1)])
    w.mix(x0 + 1, G, z0, x1 - 1, G, z1 - 1, {'smooth_sandstone': 2, 'packed_mud': 3, 'white_terracotta': 1}); w.fill(-81, G, z0, -80, G, z1, 'mud_bricks'); w.fill(-80, G, z0, -78, G, z0, 'mud_bricks')
    n = 0
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if x in (-81, -80) or (-77 <= x <= -74 and 50 <= z <= 53) or (x, z) in ((-86, 52), (-87, 55), (-73, 49), (-82, 49), (-73, 55)) or w.rng.random() > .42: continue
            k = 'abcd'[int(w.rng.integers(4))]; s = float(w.rng.uniform(.55, 1.05)); F.prop(w, x + .5 + float(w.rng.uniform(-.2, .2)), y, z + .5, 'west_paper_flower_' + k, 1.31 * s, float(w.rng.uniform(0, 360))); n += 1
    w.fill(-77, G, 50, -74, G, 53, 'light_blue_wool'); w.set(-77, G, 50, 'white_terracotta'); w.set(-74, G, 53, 'white_terracotta')
    for x, z, i in ((-76.2, 51.2, 'tropical_fish'), (-75.0, 52.4, 'pufferfish'), (-75.4, 50.8, 'cod')): cut(w, x, y - .1, z, i, .8, 30 * z)
    w.set(-87, y, 55, 'spruce_fence'); w.fill(-87, y + 1, 55, -87, y + 4, 55, 'spruce_fence'); w.set(-73, y, 49, 'spruce_fence'); w.fill(-73, y + 1, 49, -73, y + 4, 49, 'spruce_fence'); A.rope(w, (-86.5, y + 5, 55.5), (-72.5, y + 5, 49.5), .7, 'white_wool', .03, 5)
    for r in range(3): F._d(w, -79.5, y + 3.35 + .1 * r, 52.5 + .001 * r, 'yellow_wool', (1.2 - .34 * abs(r - 1), 1.0 - .2 * r + .2, .05), 25)
    w.text(-79.45, y + 3.55, 52.62, '月', 2.2, 25, color='#8a6a10'); w.sign(-82, y, 49, ['请勿浇水', '花会化', '', ''], rot=8, wood='cherry')
    w.set(-86, y, 52, 'barrel[facing=up]'); F.candles(w, -86, y + 1, 52, 3); A.lamp(w.frame(-73, G, 55, 2), 'aceite')


# ------------------------------------------------------------------ outdoors: court, yards, trees, lamps, wires, people
def enamel(w, x, y, z, side, lines, W=3.0, H=.95, scale=1.15):
    """Blue enamel street plate with white letters, bolted flat on a wall."""
    dx, dz = OUT[side]; a = YAW[side]; w.block_display(x + dx * .03, y, z + dz * .03, 'white_concrete', (W + .1, H + .1, .05), a, extra='{view_range:.9f}'); w.block_display(x + dx * .045, y + .05, z + dz * .045, 'blue_concrete', (W, H, .05), a, extra='{view_range:.9f}')
    for k, t in enumerate(lines): w.text(x + dx * .08, y + H - .36 - .4 * k, z + dz * .08, t, scale, a, color='#ffffff')


def main_street(w):
    y = G + 1
    enamel(w, -92.5, G + 6.1, -18.0, 'n', ['奥雷里亚诺·布恩迪亚', '上校大街'], 3.6); enamel(w, -100.5, G + 5.25, -27.0, 's', ['奥雷里亚诺·布恩迪亚', '上校大街'], 3.4)
    w.sign(-65, G + 1, -26, ['上校大街', '上校本人', '从不走这条', ''], rot=14, wood='dark_oak', color='white')
    for x, z, t in ((-138, -26, 0), (-117, -20, 2), (-107, -26, 0), (-91, -20, 2), (-74, -26, 0), (-66, -20, 2), (-150, -20, 2)): A.lamp(w.frame(x, G, z, t), 'aceite')
    for x, z, t in ((-96, -50, 3), (-90, -40, 1), (-96, -34, 3), (-90, -57, 1)): A.lamp(w.frame(x, G, z, t), 'aceite')
    for x, z, t in ((-98, -2, 1), (-104, 12, 3), (-98, 10, 1), (-98, 31, 1), (-72, 23, 0), (-90, 32, 2), (-77, 32, 2), (-124, 22, 0), (-137, 32, 2), (-70, -66, 0), (-86, -66, 0)): A.lamp(w.frame(x, G, z, t), 'aceite')
    for x, z, t in ((-144, -73, 1), (-144, -90, 1), (-144, -57, 1)): A.lamp(w.frame(x, G, z, t), 'aceite')
    flora.almond(w, -89, G, -36, .76, limewash=True, autumn=.4)
    # wires from the telegraph office along the main street to the plaza
    P = [(-144, -76), (-144, -59)]; Q = [(-136, -20), (-120, -20), (-104, -20), (-85, -20), (-64, -20)]
    for line in (P, Q):
        ends = [(x, z, A.pole(w.frame(x, G, z, 1 if line is Q else 0), 9)) for x, z in line]
        for (a, b, _), (c, d, _) in zip(ends, ends[1:]):
            for o in (-1, 1): e = (0, o) if line is Q else (o, 0); A.rope(w, (a + .5 + e[0], G + 10.35, b + .5 + e[1]), (c + .5 + e[0], G + 10.35, d + .5 + e[1]), .8, 'black_concrete', .035, 4, 2.4)
    # pavement life
    for x, z, b in ((-127, -27, 'decorated_pot'), (-122, -27, 'potted_fern'), (-136, -19, 'potted_fern'), (-114, -19, 'decorated_pot'), (-84, -19, 'potted_azalea_bush'), (-79, -19, 'potted_azalea_bush'), (-148, -27, 'potted_azalea_bush')): w.set(x, G + 1, z, 'smooth_stone'); w.set(x, G + 2, z, b)
    pb.put(w, -112.6, y, -21.6, 'luggage_cart', 180); w.animal(-115.6, y, -21.5, 'donkey', 90, '{Tame:1b,ChestedHorse:1b,Silent:1b}')
    people.put(w, -117.0, y, -22.6, 'townsman_b', yaw=80); people.put(w, -99.6, y, -22.0, 'townswoman_b', yaw=-100); people.put(w, -94.4, y, -45.6, 'child_boy', yaw=170); people.put(w, -76.5, y, -61.0, 'nun', yaw=80)
    cat(w, -139.5, G + 1.5, -26.4, 'red', 150)
    A.stall(w.frame(-68, G, 19), 'frutas', 'ocre')
    # lane C and the station side
    for x, z, b in ((-120, -57, 'barrel[facing=up]'), (-119, -57, 'composter[level=6]'), (-119, -56, 'decorated_pot'), (-105, -53, 'barrel[facing=up]'), (-105, -52, 'spruce_log[axis=z]'), (-105, -51, 'spruce_log[axis=z]'), (-144, -74, 'hay_block'), (-144, -75, 'hay_block'), (-127, -76, 'decorated_pot'), (-127, -75, 'potted_fern')): w.set(x, y, z, b)
    cells = flora.wall_cells(w, -118, G + 3, -56, -110, G + 9, -56, 'south'); flora.bougainvillea(w, cells, .6, 'pink')
    tufts(w, -119, -56, -97, -53, 14); tufts(w, -150, -74, -144, -57, 20); tufts(w, -128, -91, -126, -74, 10)


def court(w):
    """Shared yard behind the workshops: well, big almond, washing, a pig that belongs to nobody."""
    y = G + 1
    w.fill(-121, y + 3, -18, -120, y + 3, -18, 'bricks'); w.fill(-121, y + 4, -18, -120, y + 4, -18, 'brick_slab'); lantern(w, -120, y + 2, -18); w.set(-120, y + 3, -18, 'bricks'); _cobbles(w, -121, -18, -120, -4)
    A.rope(w, (-122, y + 4.6, -11), (-119, y + 4.6, -10.6), .1, 'white_wool', .03, 2); [w.block_display(-121.3 + .85 * k, y + 3.6, -10.9 + .1 * k, c, (.6, .95, .03), 8, extra='{view_range:.6f}') for k, c in enumerate(('red_wool', 'white_wool', 'light_blue_wool'))]
    for x, z, b in ((-121, -15, 'barrel[facing=up]'), (-120, -8, 'spruce_log[axis=z]'), (-120, -7, 'spruce_log[axis=z]'), (-121, -5, 'decorated_pot')): w.set(x, y, z, b)
    A.well(w.frame(-113, G, 3), 'brick'); flora.almond(w, -108, G, 1, 1.0, autumn=.35); A.bench(w.frame(-110, G, -2), 2, 'madera'); w.set(-119, y, 5, 'composter[level=7]')
    pb.put(w, -118.5, y, .5, 'sheets_line', 20, 1.0); pb.put(w, -117.2, y, 5.8, 'sheets_line', -12, 1.0); hen(w, -115.5, y, 1.4, 60); hen(w, -110.4, y, 5.2, 250); cat(w, -112.5, y, -2.4, 'tabby', 30)
    A.fence(w, [(-104, -3), (-104, 7)], 'estacas', G, gaps=[(-104, 2), (-104, 3)])
    # behind the pawnshop: pigsty, bananas, a privy shared by too many
    F.stall(w, -148, y, -3, 'south', 3, 3, 'spruce', 'pig'); flora.banana(w, -141, G, 2, 3); flora.banana(w, -138, G, 4, 2); flora.banana(w, -145, G, 4, 3)
    privy(w, -133, 6); w.sign(-131, y, 6, ['每五十人', '一间', '请唱歌', '表示有人'], rot=0, wood='spruce'); tufts(w, -149, -4, -105, 8, 60)
    A.lamp(w.frame(-122, G, 6, 1), 'aceite')


def privy(w, x, z):
    y = G + 1; w.walls(x - 1, y, z - 1, x + 1, y + 2, z + 1, 'acacia_log'); w.clear(x, y, z, x, y + 2, z); w.fill(x - 1, y + 3, z - 1, x + 1, y + 3, z + 1, 'waxed_exposed_cut_copper_slab'); w.set(x, y, z - 1 + 0, 'acacia_log'); w.fill(x, y, z + 1, x, y + 2, z + 1, 'air'); w.door(x, y, z + 1, 'north', 'spruce'); w.set(x, y + 2, z + 1, 'spruce_trapdoor[facing=south,open=true]'); w.set(x, y, z, 'spruce_trapdoor[half=bottom,facing=south]'); w.set(x, y + 2, z, 'light[level=6]')


def yards(w):
    """South edge: gardens behind the stilt houses, a pond, the flame tree, then pasture."""
    y = G + 1
    A.fence(w, [(-149, 58), (-124, 58)], 'estacas', G, gaps=[(-137, 58), (-136, 58)]); flora.vegetables(w, -148, 50, -139, 56, 'maize'); flora.vegetables(w, -133, 50, -126, 56, 'cabbage')
    A.water_tank(w.frame(-136, G, 53), 6, 2); F.chicken_coop(w, -121, y, 50, 'south'); [flora.banana(w, x, G, z, k) for x, z, k in ((-117, 53, 3), (-113, 51, 3), (-114, 56, 2), (-109, 55, 3), (-118, 58, 3), (-122, 57, 2))]
    flora.coconut(w, -150, G, 60, 1.0, lean=0); flora.coconut(w, -125, G, 47, .95, lean=200); flora.coconut(w, -98, G, 40, 1.0, lean=60); flora.coconut(w, -138, G, 7, .9, lean=300); flora.mango(w, -145, G, 68, .9)
    # pond
    X, Z = -108, 65
    for x in range(X - 7, X + 8):
        for z in range(Z - 5, Z + 6):
            d = math.hypot((x - X) / 6.3, (z - Z) / 4.2) + float(A.noise(np.array(x), np.array(0), np.array(z), 3., 501) - .5) * .5
            if d < .86: w.set(x, G, z, 'water'); w.set(x, G - 1, z, 'mud'); w.is_air(x, G + 1, z) or w.set(x, G + 1, z, 'air')
            elif d < .97: w.set(x, G, z, 'mud'); w.set(x, G - 1, z, 'mud')
            elif d < 1.3: w.set(x, G, z, 'grass_block')
    for x, z in ((-111, 64), (-106, 67), (-104, 64), (-109, 67)): w.name(x, G, z) == 'water' and w.set(x, G + 1, z, 'lily_pad')
    pb.put(w, -109.5, G + .75, 64.3, 'heron_white', 60); pb.put(w, -105.6, G + .8, 65.6, 'heron_pink', -100)
    for q in range(40):
        x, z = int(w.rng.integers(X - 8, X + 9)), int(w.rng.integers(Z - 6, Z + 7))
        if w.name(x, G, z) in ('grass_block', 'mud') and w.is_air(x, y, z) and any(w.name(x + a, G, z + b) == 'water' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): w.fill(x, y, z, x, y + int(w.rng.integers(0, 3)), z, 'sugar_cane') if w.name(x, G, z) in ('grass_block', 'mud') else None
    flora.flamboyant(w, -80, G, 65, 1.05); A.bench(w.frame(-83, G, 61), 3, 'madera'); A.lamp(w.frame(-86, G, 60, 2), 'aceite')
    A.fence(w, [(-100, 74), (-66, 74)], 'pirca', G, gaps=[(-99, 74), (-98, 74), (-97, 74)]); w.sign(-96, y, 73, ['往南：沼泽', '往北：债主', '往西：火车', ''], rot=8, wood='spruce'); A.fence(w, [(-65, 31), (-65, 73)], 'seto', G)
    w.animal(-90.5, y, 69.0, 'cow', 40, '{variant:"minecraft:warm",Silent:1b}'); w.animal(-87.0, y, 71.6, 'cow', 200, '{variant:"minecraft:warm",Silent:1b}'); w.animal(-71.0, y, 47.0, 'goat', 120, '{Silent:1b}')
    # garden beside the clock mender
    flora.guava(w, -67, G, 15, 1.0); A.fence(w, [(-72, 14), (-64, 14)], 'tapia', G, sch='cal_azul'); A.bench(w.frame(-71, G, 17), 2, 'madera')
    tufts(w, -150, 31, -64, 73, 420); tufts(w, -83, 14, -82, 22, 6); tufts(w, -98, 13, -97, 22, 8)
    w.sound_spot(-108, y, 65, 'place.swamp_frogs', 720, 14, .5); w.emit(-120, y + .4, 28, 'white_ash', (18, 1, 3), .0, 1, 10, 48)


def station_corner(w):
    """Terrace under the hotel's arcade: tables for people who wait for the train."""
    y = G + 1
    for z in (-49, -46, -35, -31):
        F.table_round(w, -149, y, z, 'dark_oak', 'white', 15, 13); chairs(w, -149, y, z + 1, 'n', 'cane'); 
    chairs(w, -148, y, -38, 'w', 'wicker'); chairs(w, -148, y, -44, 'w', 'wicker'); mug(w, -148.4, y + .85, -48.4); pa.put(w, -148.6, y + .85, -30.5, 'coffee_pot', 40); pb.put(w, -149.2 + .6, y, -51.0, 'luggage_cart', 90, .8)
    for z in (-50, -41, -32): w.set(-149, G + 5, z, S('lantern', hanging=True))
    w.block_display(-151.06, G + 6.02, -39.5, 'dark_oak_planks', (6.4, .98, .08), 90, extra='{view_range:1.2f}'); w.text(-151.13, G + 6.2, -39.5, '雅 各 酒 店', 2.8, 90, color='#ffd98a'); w.block_display(-136.0, G + 11.0, -25.95, 'dark_oak_planks', (6.0, .95, .08), 0, extra='{view_range:1.2f}'); w.text(-136.0, G + 11.16, -25.88, '雅 各 酒 店', 2.6, 0, color='#ffd98a'); plate(w, -131, G + 3, -27, 's', ['台球房', '昼夜不关', '', ''], 'mangrove', 'yellow')
    w.set(-148, y, -28, 'potted_bamboo'); w.set(-148, y, -52, 'potted_azalea_bush')


# ------------------------------------------------------------------ second pass: what makes a room lived in
def drape(w, x, y, z, side, W, H, color, open=.45):
    """Two gathered curtains on a rod, three displays; (x, z) = first window cell on the inner side, side = way into the room."""
    f = F._f(w, x, y, z, SIDE[side]); k = W * (1 - open) / 2; a = 0 if side in 'sw' else 1 - W
    F._d(f, a + W / 2, H - .16, .14, 'gold_block', (W + .24, .06, .06)); F._d(f, a + k / 2 - .06, .06, .12, f'{color}_wool', (k + .12, H - .2, .1)); F._d(f, a + W - k / 2 + .06, .06, .12, f'{color}_wool', (k + .12, H - .2, .1))


def towel(w, x, y, z, side, color='white'):
    dx, dz = OUT[side]; bx(w, x + .5 - dx * .44, y + .5, z + .5 - dz * .44, f'{color}_wool', (.4, .8, .06) if dx == 0 else (.06, .8, .4))


def enrich_hotel(w):
    y = G + 7; col = ('light_blue', 'orange', 'pink', 'green', 'light_gray', 'white', 'red', 'black')
    for k, z in enumerate((-49, -43, -37, -32)): drape(w, -145, y, z, 'e', 1, 3, col[k], .3); drape(w, -128, y + 1, z, 'w', 1, 2, col[k + 4], .3)
    for x, z, s in ((-141, -47, 'w'), (-141, -30, 'n'), (-132, -35, 'n'), (-132, -30, 'e')): wash(w, x, y, z, s) if w.is_air(x, y, z) else None
    w.painting(-142, y + 1, -50, 'south', 'minecraft:plant'); w.painting(-129, y + 1, -35, 'north', 'macondo:cotes_raffle'); w.painting(-131, y + 1, -47, 'north', 'minecraft:sunset'); w.painting(-129, y + 2, -33, 'south', 'macondo:timetable')
    for x0, z0, x1, z1, c, b in ((-144, -49, -142, -48, 'yellow', 'orange'), (-131, -32, -129, -31, 'gray', 'black'), (-131, -37, -129, -36, 'red', 'yellow'), (-131, -49, -129, -48, 'light_gray', 'gray')):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): w.is_air(x, y, z) and w.set(x, y, z, f'{b if x in (x0, x1) else c}_carpet')
    pa.put(w, -138.4, y, -47.5, 'chamberpot', 40); w.set(-139, y, -36, 'potted_bamboo'); F.birdcage(w, -134, y + 3, -36, bird=4); thing(w, -134.6, y + .02, -47.8, 'leather_boots', .45, 100)
    # pool room and lobby
    y = G + 2; drape(w, -138, y, -30, 'n', 2, 4, 'green'); drape(w, -129, y, -30, 'n', 2, 4, 'green')
    chairs(w, -130, y, -30, 'n', 'hide'); w.set(-138, y, -31, 'barrel[facing=up]'); mug(w, -137.5, y + 1, -30.4); mug(w, -137.3, y + 1, -30.7)
    drape(w, -145, y, -50, 'e', 2, 3, 'red'); drape(w, -145, y, -36, 'e', 2, 3, 'blue'); w.set(-145, y, -45, 'potted_fern'); pa.put(w, -141.2, y, -39.3, 'suitcase', 30)


def enrich_school(w):
    y = G + 2
    table(w, -74, y, -14, 3, 2, 'dark_oak', 'cloth', 's', 'red'); w.set(-74, y + 1, -14, 'candle[candles=2,lit=true]'); thing(w, -73.8, y + 1.07, -12.7, 'filled_map', .8, 20); thing(w, -74.8, y + 1.07, -12.8, 'map', .6, -15); [bx(w, -72.9 + .2 * (k % 3), y + 1.06, -13.8 + .26 * (k // 3), 'red_wool', (.16, .1, .2), 8 * k) for k in range(6)]
    for x, z, f in ((-76, -14, 'e'), (-72, -13, 'w')): chairs(w, x, y, z, f, 'hide')
    w.bed(-70, y, -10, 'east', 'red'); w.set(-78, y, -11, 'barrel[facing=up]'); w.set(-78, y + 1, -11, 'red_carpet'); [w.set(-78, y + 2, z, S('red_wall_banner', facing='east'), {'patterns': []}) for z in (-15, -12)]
    w.set(-71, y, -17, 'composter[level=3]'); w.set(-70, y, -17, 'composter[level=0]'); word(w, -79, y + 2.9, -14.0, 'e', '司令部（借用）', 1.0, '#7a1a1a')
    # dormitory and powder room
    w.painting(-92, y + 1, -8, 'south', 'macondo:carnival_queen'); w.set(-94, y, -2, 'barrel[facing=up]'); pb.put(w, -93.5, y + 1, -1.5, 'playing_cards', 20, .18); stool(w, -92.4, y, -1.6); towel(w, -89, y + 1, -3, 'w', 'light_gray'); F.candles(w, -95, y, -2, 2); w.set(-89, y, -2, 'spruce_planks'); w.set(-89, y + 1, -2, 'water_cauldron[level=1]')
    w.set(-90, y, 0, 'barrel[facing=up]'); w.set(-95, y, 2, 'composter[level=7]'); w.set(-95, y, 5, 'hay_block'); w.set(-94, y, 5, 'hay_block'); w.set(-95, y + 1, 5, 'hay_block'); w.painting(-90, y + 1, 5, 'north', 'macondo:wanted_liberals')
    # headmaster
    drape(w, -67, y, -5, 'w', 2, 3, 'brown'); w.set(-73, y, -2, 'potted_fern'); hat(w, -72.88, y + 1.85, -7.4, 'hat_panama', 90, 82); pa.put(w, -67.4, y, -7.5, 'book_stack', 10, .5)


def enrich_shops(w):
    # strike room: stove, shelves of ink, the big sentence
    y = G + 1; w.set(-134, y, -1, 'furnace[facing=east,lit=true]'); w.fill(-134, y + 1, -1, -134, y + 5, -1, 'andesite_wall'); bx(w, -128.9, y + 1.35, 2.95, 'red_wool', (4.4, 1.3, .05)); word(w, -128.9, y + 1.7, 2.9, 'n', '一起来，一起走', 1.7, '#ffffff')
    for x in (-133, -132):
        for k in (1, 2): shelf(w, x, y + k, 2, 'n', [('ink_sac', 'glass_bottle', 'paper', 'book', 'feather')[int(w.rng.integers(5))] for _ in range(3)])
    for x in range(-131, -125):
        for z in (-1, 0, -3, 2): w.is_air(x, y, z) and w.rng.random() < .55 and w.set(x, y, z, 'brown_carpet')
    w.set(-126, y, 2, 'composter[level=2]'); w.set(-134, y, -4, 'barrel[facing=up]'); w.set(-134, y + 1, -4, 'barrel[facing=up]'); w.set(-133, y, -4, 'barrel[facing=up]'); pinned(w, -126, y + 1, -4, 's', 'map'); pinned(w, -126, y + 2, -4, 's', 'paper', 1)
    # press room
    for x in (-131, -130, -127):
        for k in (1, 2): w.is_air(x, y + k, -17) and w.name(x, y + k, -18) == 'bricks' and shelf(w, x, y + k, -17, 's', [('book', 'paper', 'ink_sac', 'glass_bottle')[int(w.rng.integers(4))] for _ in range(3)])
    w.set(-123, y, -12, 'composter[level=4]'); w.set(-123, y, -13, 'barrel[facing=up]'); bx(w, -122.6, y + 1, -12.5, 'white_concrete', (.7, .4, .6), 14); chairs(w, -125, y, -12, 'w', 'hide')
    # eating house: machetes wait in the barrel, hats on their nails
    w.set(-106, y, -16, 'barrel[facing=up]'); [w.item_display(-105.6 + .12 * k, y + 1.25, -15.6 + .1 * (k % 2), 'iron_sword', .75, 30 * k, 0, extra='{view_range:.4f}') for k in range(3)]; [hat(w, -106.1, y + 2.0, -13.6 + .8 * k, h, -90, 82) for k, h in enumerate(('hat_straw', 'hat_vueltiao', 'hat_straw'))]; w.set(-118, y, -17, 'potted_bamboo'); F.birdcage(w, -109, y + 4, -14, bird=1); w.painting(-118, y + 1, -15, 'east', 'macondo:cinema_poster_a')
    w.set(-106, y, -5, 'decorated_pot'); w.set(-107, y, -5, 'barrel[facing=up]'); F.candles(w, -107, y + 1, -5, 2)
    # bakery: strings of garlic and wheat, bench for those who wait for the second batch
    for k in range(3): bx(w, -106.35, y + 2.4 - .28 * k, 18.6 + .02 * k, 'white_terracotta', (.2, .24, .2), 30 * k); bx(w, -111.5 + 1.7 * k, y + 3.15, 17.5, 'hay_block', (.28, .7, .28), 20 * k)
    w.painting(-112, y + 1, 18, 'east', 'minecraft:plant'); bench(w, -106, 19, -106, 20, y, 'w'); w.painting(-106, y + 1, 13, 'west', 'macondo:lottery_divine_providence'); towel(w, -112, y + 1, 13, 'e')
    # tailor, doctor, telegraph, priest
    y = G + 2; drape(w, -120, y, -30, 'n', 3, 4, 'red'); drape(w, -120, G + 7, -30, 'n', 2, 3, 'light_blue'); drape(w, -115, G + 7, -30, 'n', 2, 3, 'light_blue'); drape(w, -98, y, -49, 'w', 2, 3, 'white'); drape(w, -141, y, -82, 'e', 2, 4, 'green'); drape(w, -139, y, -78, 'n', 2, 4, 'green'); drape(w, -79, y, -69, 'n', 2, 4, 'purple'); drape(w, -67, y, -71, 'w', 1, 4, 'red')
    w.set(-120, y, -37, 'potted_fern'); wash(w, -103, y, -49, 'e') if w.is_air(-103, y, -49) else None


def enrich_streets(w):
    # the mouth of the alley: posters, a niche with a candle, a bench, a hand painted on the wall
    y = G + 1; w.replace(-122, y, -39, -122, G + 11, -28, 'cyan_terracotta', 'stripped_warped_hyphae'); w.replace(-112, y, -39, -112, G + 11, -28, 'cyan_terracotta', 'stripped_warped_hyphae'); w.replace(-122, y, -28, -112, G + 11, -28, 'cyan_terracotta', 'stripped_warped_hyphae')
    pb.put(w, -122.02, y + 1.0, -30.4, 'poster_circus', 90); w.painting(-123, y + 1, -32, 'west', 'macondo:lottery_divine_providence'); w.painting(-125, y + 1, -38, 'east', 'macondo:cotes_raffle'); w.painting(-125, y + 1, -36, 'east', 'macondo:flat_earth_orange')
    word(w, -122, y + 2.6, -34.6, 'w', '☜ 梦在里面', 1.7, '#f4e07a'); word(w, -126, y + 2.45, -39.8, 'e', '眼\n目\n心', 1.3, '#6a2a7a')
    w.set(-126, y + 2, -30, 'air'); w.set(-126, y + 1, -30, 'smooth_sandstone'); w.set(-126, y + 2, -30, 'candle[candles=3,lit=true]'); w.set(-127, y + 2, -30, 'light_blue_terracotta'); w.set(-125, y + 3, -30, 'sandstone_slab'); pb.put(w, -125.75, y + 2.0, -29.5, 'virgin', -90, .16)
    f = face(w, 'w', -122, -36, y + 2, 1); A.window_shutters(f, 1, 2, 'turquesa', open=False, sill='slab', flowers='fern')
    cells = flora.wall_cells(w, -123, G + 6, -36, -123, G + 9, -29, 'west'); flora.bougainvillea(w, cells, .5, 'magenta')
    # lane behind the hotel
    cells = flora.wall_cells(w, -141, G + 5, -53, -131, G + 10, -53, 'north'); flora.bougainvillea(w, cells, .65, 'white'); A.lamp_wall(w.frame(-134, G + 4, -52, 2), 'aceite'); A.lamp_wall(w.frame(-110, G + 4, -52, 2), 'aceite'); A.lamp_wall(w.frame(-141, G + 4, -57), 'aceite')
    for x, z, b in ((-135, -53, 'barrel[facing=up]'), (-134, -53, 'spruce_log[axis=x]'), (-133, -53, 'spruce_log[axis=x]'), (-139, -56, 'potted_azalea_bush'), (-133, -56, 'decorated_pot'), (-127, -53, 'potted_fern'), (-108, -56, 'barrel[facing=up]'), (-107, -56, 'hay_block'), (-113, -56, 'decorated_pot')):
        w.set(x, y, z, b)
    w.set(-134, y + 1, -53, 'spruce_log[axis=x]'); cat(w, -134.6, y + 1, -52.5, 'white', 200); hen(w, -128.5, y, -55.2, 100); hen(w, -115.6, y, -54.3, 300)
    pb.put(w, -138.5, G + 3.0, -52.03, 'poster_company', 180); pb.put(w, -112.6, G + 2.2, -55.98, 'poster_circus', 0)
    # west front of the laundry and pawnshop, Rebeca's side of the street
    w.fill(-144, y, -70, -144, y, -68, 'spruce_stairs[facing=east]'); w.set(-144, y, -66, 'composter[level=7]'); w.set(-144, y, -62, 'potted_azalea_bush'); cells = flora.wall_cells(w, -144, G + 5, -72, -144, G + 7, -64, 'west'); flora.wall_vines(w, cells, .35, 2)
    A.bench(w.frame(-150, G, -8, 1), 3, 'madera')


def enrich_isle(w):
    y = 4; cols = ('light_blue', 'yellow', 'pink', 'red', 'white', 'orange', 'purple')
    for k, (x, z, t) in enumerate(((-144, 19, 0), (-132, 19, 0), (-120, 19, 0), (-144, 34, 2), (-131, 34, 2), (-118, 34, 2), (-105, 34, 2))):
        c = w.frame(x, G, z, t); drape(c, -3, y + 1, -3, 'n', 2, 2, cols[k]); drape(c, 4, y + 1, -7, 'w', 2, 2, cols[(k + 3) % 7])
        A.rope(w, *[tuple(p[i] + (.5 if i != 1 else 0) for i in range(3)) for p in (c.pt(-5, y + 2, 0), c.pt(-2, y + 2, 0))], .12, 'white_wool', .03, 2) if k % 2 else None


ROOFED = [(-95, G + 2, -17, -67, G + 6, -10), (-95, G + 2, -8, -89, G + 5, 11), (-73, G + 2, -8, -67, G + 5, -2), (-118, G + 1, -17, -106, G + 5, -5), (-134, G + 1, -17, -123, G + 6, 2), (-148, G + 1, -17, -138, G + 5, -6), (-112, G + 1, 9, -106, G + 5, 21),
          (-95, G + 1, 15, -85, G + 4, 21), (-79, G + 2, 16, -75, G + 5, 20), (-79, G + 2, -73, -67, G + 6, -69), (-80, G + 2, -87, -76, G + 5, -77), (-102, G + 2, -89, -84, G + 6, -79), (-124, G + 2, -89, -106, G + 5, -84), (-124, G + 1, -80, -120, G + 4, -76),
          (-142, G + 1, -72, -133, G + 5, -58), (-117, G + 2, -71, -99, G + 7, -58), (-103, G + 2, -51, -98, G + 5, -42), (-103, G + 2, -38, -98, G + 6, -29), (-114, G + 2, -50, -108, G + 9, -42), (-87, G + 1, 38, -75, G + 4, 46), (-120, G + 2, -37, -114, G + 10, -30)] + \
         [(x - 5, G + 4, z - 11 if t == 0 else z, x + 5, G + 7, z if t == 0 else z + 11) for x, z, t in ((-144, 19, 0), (-132, 19, 0), (-120, 19, 0), (-144, 34, 2), (-131, 34, 2), (-118, 34, 2), (-105, 34, 2))]


def no_leaves_indoors(w):
    """Crowns fill every free cell they reach, also behind a wall: take that away again."""
    green = [n for n in A.bl.BLOCK_PROPS if n.endswith('_leaves') or n in ('vine', 'big_dripleaf', 'big_dripleaf_stem', 'hanging_roots', 'pale_hanging_moss')]
    for b in ROOFED: w.replace(*b, green, 'air')


SHELLS = [streets, hotel_shell, tailor_shell, cobbler_shell, ice_shell, doctor_shell, reader_shell, bookshop_shell, treasury_shell, laundry_shell, telegraph_shell, catarino_shell, gallery_shell, priest_shell,
          school_shell, eating_shell, press_shell, pawn_shell, bakery_shell, coffin_shell, clocks_shell]
def second_hand(w):
    """Everything of west_props, west_people and west_rooms."""
    from . import west_rooms
    west_props.build(); west_people.build()
    for f in west_rooms.ALL: f(w)


ROOMS = [catarino, catarino_front, gallery, gallery_yard, bookshop, bookshop_front, reader, alley, tailor, attic, cobbler, ice, doctor, hotel_ground, hotel_salon, hotel_upper, hotel_rooms, hotel_roof, treasury, laundry, telegraph, priest, school, school_yard, eating, press, strike, press_front, pawn, bakery, coffins, clocks, isle, under, imaginary, main_street, court, yards, station_corner, enrich_hotel, enrich_school, enrich_shops, enrich_streets, enrich_isle, second_hand, no_leaves_indoors]


def build(w):
    w.tag = 'west'; F.SKIP = .11
    for f in SHELLS + ROOMS: f(w)
    F.SKIP = 0
