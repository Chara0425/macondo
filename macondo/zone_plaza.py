"""The plaza at noon: the church planned as the greatest in the world, Rebeca's house on the best corner, the Moscotes, and everything that ever happened on the square."""
import math

import numpy as np

from . import arch as A
from . import flora
from . import furn as F
from . import nbt
from . import people as P
from . import props_a as pa
from . import props_b as pb
from . import smooth as sm
from . import street
from . import terrain                                        # gives the town's biome its colours, which red almonds ask for
from . import zone_plaza_art as X
from .blocks import S

Q, R, D = 'smooth_quartz', 'mangrove', 'dark_oak'
QF = {'full': 'smooth_quartz', 'stairs': 'smooth_quartz_stairs', 'slab': 'smooth_quartz_slab'}
RF = {'full': 'mangrove_planks', 'stairs': 'mangrove_stairs', 'slab': 'mangrove_slab'}


def st(n, f, h='bottom', **k): return S(f'{n}_stairs', facing=f, half=h, **k)
def sl(n, t='bottom'): return S(f'{n}_slab', type=t)
def td(n, f, open=True, h='bottom'): return S(f'{n}_trapdoor', facing=f, open=open, half=h)
def _ceil(c, x0, z0, x1, z1, y, m):
    """Boards under a sloping roof, only where the roof itself is higher."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): c.is_air(x, y, z) and c.set(x, y, z, m)
def light(c, x, y, z, n=8): c.is_air(x, y, z) and c.set(x, y, z, f'light[level={n}]')


KEEP = 'Tags:["mac_plaza_keep"],view_range:1.6f'            # big displays that must be seen from the far end of the nave


kit = X.kit                                                  # little figures from boxes in pixels round a foot point, front to the south at yaw 0; one entity each


def board(f, u0, v0, u1, v1, state, t=.03, z=0., extra='view_range:.8f'):
    """Thin painted board on a wall; f = A.face(...) at an air cell before the wall, u to the right, v up, in blocks.
    A display is lit by the cell its own point lies in, so the point is put where the board has air in front of it."""
    for q, p in ((.5, .001), (.5, .5), (.5, .97), (.12, .5), (.88, .5), (.12, .97), (.88, .97), (.3, .8), (.7, .8), (.02, .97), (.98, .97)):
        u, v = u0 + q * (u1 - u0), v0 + p * (v1 - v0)
        if F._FULL[f.w._get(*(math.floor(a) for a in f.ptc(u, v, .5)))] != 1: break
    else: q, p = .5, .001
    f.block_display(u0 + q * (u1 - u0), v0 + p * (v1 - v0), z + t / 2 + .002, state, (u1 - u0, v1 - v0, t), shift=(-q, -p, -.5), extra='{%s}' % extra)


def paint(c, x0, z0, x1, z1, y, h, key, **k):
    """Painted walls for the room with these free cells; the design is d_<key> in zone_plaza_art."""
    X.room(c, x0, z0, x1, z1, y, h, getattr(X, 'd_' + key), key, **k)


SKIN = 'white_terracotta'


def lizard(c, x, y, z, yaw=0, wall=None, m='lime_terracotta'):
    """Lizard on a floor or, with wall = the side a wall looks to, running up it."""
    if wall:
        f = A.face(c, math.floor(x), y, math.floor(z), wall)
        for u0, v0, u1, v1, t in ((-.7, 0, .7, 4, .7), (-.35, -4, .35, 0, .5), (-.55, 4, .55, 5.8, .8), (-1.9, .3, 1.9, .8, .4), (-1.9, 3, 1.9, 3.5, .4)): board(f, .5 + u0 / 16, .5 + v0 / 16, .5 + u1 / 16, .5 + v1 / 16, m, t / 16, .03, 'view_range:.4f')
    else: kit(c, x, y, z, [(-.7, .3, -2, .7, 1.4, 2, m), (-.4, .3, -6.5, .4, .9, -2, m), (-.6, .5, 2, .6, 1.7, 3.8, m), (-2, 0, 1, 2, .6, 1.6, m), (-2, 0, -1.6, 2, .6, -1, m)], yaw, 1., 'view_range:.4f')


def rat(c, x, y, z, yaw=0):
    m = 'gray_wool'; kit(c, x, y, z, [(-1.2, 0, -2, 1.2, 2.2, 2, m), (-.8, .4, 2, .8, 1.8, 4, m), (-.2, .2, -6, .2, .5, -2, 'pink_terracotta'), (-1.2, 1.7, 1.8, -.4, 2.8, 2.2, 'pink_terracotta'), (.4, 1.7, 1.8, 1.2, 2.8, 2.2, 'pink_terracotta')], yaw, 1., 'view_range:.4f')


def bird(c, x, y, z, yaw=0, body='brown_wool', breast='orange_wool', dead=False, s=1.):
    """Small bird; dead ones lie on their backs with their feet up."""
    if dead: q = [(-1.2, .2, -2, 1.2, 2, 1.6, body), (-1, 1.8, -1.4, 1, 2.3, 1.2, breast), (-.8, .2, 1.6, .8, 1.6, 3.6, body), (-.5, 2.2, -1, .5, 3.7, -.8, 'orange_terracotta'), (-3.2, .2, -1.4, 3.1, .6, 1, body), (-.7, .2, -4.4, .7, .6, -2, body)]
    else: q = [(-1.2, 1, -2, 1.2, 3.3, 1.6, body), (-1, 1.1, 1, 1, 3, 2, breast), (-.9, 2.9, .6, .9, 4.7, 2.4, body), (-.25, 3.5, 2.4, .25, 3.9, 3.3, 'yellow_terracotta'), (-.7, 1.6, -4.4, .7, 2.1, -2, body), (-.5, 0, -.2, -.25, 1, .1, 'orange_terracotta'), (.25, 0, -.2, .5, 1, .1, 'orange_terracotta')]
    kit(c, x, y, z, q, yaw, s, 'view_range:.45f')


def cobweb(c, *cells):
    for q in cells: c.is_air(*q) and c.set(*q, 'cobweb')


def sign(c, x, y, z, lines, facing=None, wood='dark_oak', color='white', **k): c.sign(x, y, z, lines, facing, wood=wood, color=color, **k)


# ================================================================== the church
# local frame: x 0 = middle axis, y 0 = floor block (ground is -3), z 0 = front wall, everything runs back to z -37
NAVE, ARC, AIS, PIER, OUT = 5, 6, 9, 10, 14                  # nave -5..5, arcade 6, aisle 7..9, chapel arches 10, chapels 11..13, outer wall 14, mouldings 15
BAYS = [(-12, -9), (-17, -14), (-22, -19)]                   # z ranges of the three bays


def church(w):
    c = w.frame(-35, 72, -67)
    c.clear(-15, -2, -37, 15, 60, 0); c.clear(-10, -2, 1, 10, 30, 5)
    c.fill(-15, -2, -37, 15, -1, 0, 'stone_bricks'); c.fill(-14, 0, -36, 14, 0, -1, 'polished_andesite')
    _church_walls(c); _church_front(c); _tower(c); _stump(c); _church_roof(c); _back_wall(c); _church_inside(c); _steps(c); _breach(c); paint(c, -14, -7, -8, -1, 18, 7, 'cannon', bare=('bricks', 'mud_bricks', 'granite'))
    for x0, x1, y in ((-15, -7, 18), (7, 15, 9)):                                      # nobody falls out of the breach or off the unfinished tower
        for x in range(x0, x1 + 1):
            for z in range(-8, 1):
                if x in (x0, x1) or z in (-8, 0): [c.set(x, y + k, z, 'barrier') for k in range(1, 4) if c.is_air(x, y + k, z) and not (x0 == -15 and x == -7)]
    c.set(-16, 17, 2, 'air'); c.clear(-15, 27, 1, -15, 28, 1)                          # crumbs of cornice left hanging by the shot
    return c


def _arched(c, x, z0, z1, top):
    """Pointed arch over a 4 wide opening (z0..z1) in the plane x, clear below y top-1; top is the crown course."""
    c.clear(x, 1, z0, x, top - 2, z1)
    c.set(x, top - 1, z0, st('smooth_quartz', 'north', 'top')); c.set(x, top - 1, z1, st('smooth_quartz', 'south', 'top')); c.clear(x, top - 1, z0 + 1, x, top - 1, z1 - 1)
    c.set(x, top, z0, Q); c.set(x, top, z1, Q); c.set(x, top, z0 + 1, st('smooth_quartz', 'north', 'top')); c.set(x, top, z1 - 1, st('smooth_quartz', 'south', 'top'))


def _church_walls(c):
    for s in (-1, 1):
        o = s * OUT; W = 'west' if s > 0 else 'east'; E = 'east' if s > 0 else 'west'
        # outer wall with plinth, pilasters, cornice and little gabled merlons
        c.fill(o, 0, -37, o, 9, -9, Q); c.fill(o, 0, -37, o, 1, -9, 'mangrove_planks')
        c.fill(s * 15, 0, -37, s * 15, 0, -9, st(R, W))
        for z in (-37, -33, -28, -23, -18, -13): c.fill(s * 15, 0, z, s * 15, 7, z, 'quartz_pillar'); c.fill(s * 15, 0, z, s * 15, 1, z, 'mangrove_planks')
        c.fill(s * 15, 8, -37, s * 15, 8, -9, st(R, W, 'top'))
        for i, z in enumerate(range(-37, -9)): c.set(o, 10, z, st('smooth_quartz', 'north' if i % 2 else 'south'))
        # arcade of the nave: columns, pointed arches, wall above, clerestory
        a = s * ARC
        c.fill(a, 0, -23, a, 17, -8, Q)
        for z0, z1 in BAYS:
            _arched(c, a, z0, z1, 7)
            c.fill(a, 13, z0 + 1, a, 15, z1 - 1, 'light_blue_stained_glass'); c.set(a, 13, z0 + 1, 'yellow_stained_glass'); c.set(a, 14, z1 - 1, 'yellow_stained_glass'); c.set(a, 15, z0 + 1, 'orange_stained_glass'); c.set(a, 15, z1 - 1, 'orange_stained_glass')
            c.fill(s * 7, 16, z0 + 1, s * 7, 16, z1 - 1, st(R, W, 'top'))
            for z, f in ((z0, 'north'), (z1, 'south')): c.set(s * 7, 16, z, sl(R, 'top'))
            c.fill(s * 7, 12, z0 + 1, s * 7, 12, z1 - 1, sl(R, 'top'))
        # chapel arches and the walls between the chapels
        p = s * PIER
        for z0, z1 in BAYS:
            c.fill(p, 1, z0, p, 7, z1, Q); _arched(c, p, z0, z1, 6)
        for z in (-13, -18, -23):
            c.fill(p, 1, z, p, 7, z, Q); c.fill(min(p, o), 1, z, max(p, o), 7, z, Q)
        c.fill(min(s * 7, o), 8, -23, max(s * 7, o), 8, -9, Q)
        # chancel side walls and the block of rooms beside it
        c.fill(a, 0, -37, a, 17, -23, Q); c.fill(min(a, o), 1, -23, max(a, o), 9, -23, Q)
        c.fill(min(s * 7, o), 7, -37, max(s * 7, o), 8, -24, Q)
        c.fill(min(a, o), 0, -37, max(a, o), 9, -37, Q); c.fill(min(a, o), 0, -37, max(a, o), 1, -37, 'mangrove_planks')
        c.fill(min(s * 7, o), 9, -23, max(s * 7, s * 13), 12, -23, Q); c.fill(min(s * 7, s * 13), 13, -23, max(s * 7, s * 13), 13, -23, sl(R))
    # back wall of the chancel, gable
    c.fill(-6, 0, -37, 6, 17, -37, Q); c.fill(-6, 0, -37, 6, 1, -37, 'mangrove_planks')
    for i in range(7): c.fill(-6 + i, 18 + i, -37, 6 - i, 18 + i, -37, Q)
    for x in (-6, 6): c.fill(x, 0, -37, x, 17, -37, 'quartz_pillar')
    # chancel arch
    def solid(X, Y, W): return (np.abs(X) <= 5.5) & ((np.abs(X) > 4.55) | (Y > 12.5)) & ~((X / 4.55) ** 2 + ((Y - 12.5) / 5.6) ** 2 <= 1)
    sm.smooth(c, -5, 1, -24, 5, 19, -24, solid, QF)


def _vault(c):
    """Barrel vault with one day of the world painted on it: morning over the sierra on the east side, night with the town's own constellations on the west side."""
    cy, r = 15.6, 5.56
    c.shape(-6, 16, -36, 6, 22, -1, lambda x, y, z: (np.hypot(x, y - cy) > 5.75) & (np.hypot(x, y - cy) < 6.6), 'spruce_planks')
    X.vault(c, cy, r, 0., -36., '{%s,brightness:{sky:9,block:10}}' % KEEP)
    for z in (-7, -13, -18, -23): sm.smooth(c, -5, 14, z, 5, 22, z, lambda x, y, zz: (np.hypot(x, y - cy) > 4.75) & (np.hypot(x, y - cy) < 6.4) & (y > 14.5), QF)


def _back_wall(c):
    """North face on the back street: everything flush, because the next lot begins at once. Shuttered windows on the sides of the service rooms."""
    c.fill(-15, 7, -37, 15, 7, -37, 'mangrove_planks'); c.fill(-6, 12, -37, 6, 12, -37, 'mangrove_planks'); c.fill(-5, 13, -37, 5, 13, -37, Q)
    for x in (-15, -11, -6, 6, 11, 15): c.fill(x, 0, -37, x, 6, -37, 'quartz_pillar'); c.fill(x, 0, -37, x, 1, -37, 'mangrove_planks')
    sm.smooth(c, -4, 14, -37, 4, 22, -37, lambda x, y, z: (np.hypot(x, y - 18) > 2.0) & (np.hypot(x, y - 18) <= 3.0), RF); c.fill(-1, 14, -37, 1, 14, -37, Q)
    for x in (-13, -3, 0, 3, 9, 13):
        c.fill(x, 3, -37, x, 5, -37, 'dark_oak_planks'); c.set(x, 6, -37, 'mangrove_planks'); c.set(x, 2, -37, 'mangrove_planks')
    for x in (-3, 0, 3): c.fill(x, 9, -37, x, 10, -37, 'dark_oak_planks')
    for s in (-1, 1):
        for z in (-35, -30, -25):
            c.fill(s * 15, 3, z, s * 15, 5, z, td(D, 'east' if s > 0 else 'west')); c.set(s * 15, 2, z, sl(R, 'top')); c.set(s * 15, 6, z, sl(R)); c.set(s * 15, 6, z - 1, sl(R)) if c.is_air(s * 15, 6, z - 1) else None; c.set(s * 15, 6, z + 1, sl(R)) if c.is_air(s * 15, 6, z + 1) else None


def _church_front(c):
    """Middle bay: portal with three orders and an ogee hood, rose window, bell-curved gable."""
    c.fill(-6, 0, 0, 6, 21, 0, Q); c.fill(-6, 0, 0, 6, 1, 0, 'mangrove_planks')
    top = lambda d: np.where(d < 6.6, 31.2 - 8.6 * (d / 6.5) ** .72 - 1.7 * np.sin(np.clip(d / 6.5, 0, 1) * np.pi), 0)
    sm.smooth(c, -7, 21, 0, 7, 32, 0, lambda x, y, z: y <= top(np.abs(x)), QF)
    sm.smooth(c, -7, 21, 1, 7, 33, 1, lambda x, y, z: (y <= top(np.abs(x)) + .9) & (y >= top(np.abs(x)) - .35) & (np.abs(x) < 6.6), RF)
    sm.smooth(c, -7, 21, 0, 7, 33, 0, lambda x, y, z: (y <= top(np.abs(x)) + .9) & (y >= top(np.abs(x))) & (np.abs(x) < 6.6), RF)
    c.fill(0, 32, 0, 0, 35, 0, 'iron_bars'); c.set(-1, 34, 0, 'iron_bars'); c.set(1, 34, 0, 'iron_bars')
    # clustered shafts
    for x in (-6, 6):
        c.fill(x, 0, 1, x, 22, 1, 'quartz_pillar'); c.fill(x, 0, 1, x, 1, 1, 'mangrove_planks'); c.set(x, 2, 1, st('smooth_quartz', 'north'))
        for y in (13, 21): c.set(x, y, 1, 'mangrove_planks')
        c.set(x, 23, 1, 'mangrove_planks'); c.set(x, 24, 1, 'mud_brick_wall'); c.set(x, 25, 1, 'lightning_rod[facing=up]')
    # string courses
    c.fill(-5, 13, 1, 5, 13, 1, st(R, 'north', 'top')); c.fill(-5, 21, 1, 5, 21, 1, st(R, 'north', 'top'))
    c.fill(-5, 9, 1, 5, 9, 1, sl(R, 'top'))
    # rose
    def rose(x, y, z): return np.hypot(x, y - 17) <= 3.35
    def col(xs, ys, zs):
        r = np.hypot(xs, ys - 17); a = np.degrees(np.arctan2(ys - 17, xs)) % 360; k = ((a + 22.5) // 45).astype(int)
        return np.where(r < .8, S('yellow_stained_glass'), np.where(r < 2.3, np.where(k % 2, S('red_stained_glass'), S('orange_stained_glass')), np.where(k % 2, S('blue_stained_glass'), S('light_blue_stained_glass'))))
    c.shape(-4, 13, 0, 4, 21, 0, rose, col)
    sm.smooth(c, -5, 12, 1, 5, 22, 1, lambda x, y, z: (np.hypot(x, y - 17) > 3.3) & (np.hypot(x, y - 17) <= 4.3), RF)
    X.window(c, -3, 14, 1, 's', 'rose', 7, 7); X.window(c, 3, 14, -1, 'n', 'rose', 7, 7)
    # portal: opening 3 wide, orders stepping out
    def arch(x, y, r, h): d = np.abs(x); return (d <= r) & (y <= h + r * 1.15 * np.sqrt(np.clip(1 - (d / r) ** 1.5, 0, 1)))
    sm.smooth(c, -4, 1, 1, 4, 11, 1, lambda x, y, z: arch(x, y, 3.5, 5.2) & ~arch(x, y, 2.5, 4.9) & (y > .5), RF)
    sm.smooth(c, -5, 1, 2, 5, 13, 2, lambda x, y, z: arch(x, y, 4.5, 5.4) & ~arch(x, y, 3.5, 5.2) & (y > .5), QF)
    c.shape(-3, 1, 0, 3, 9, 0, lambda x, y, z: arch(x, y, 2.5, 4.9), 'stripped_dark_oak_log')
    c.clear(-1, 1, 0, 1, 4, 0); c.set(-1, 4, 0, st(D, 'west', 'top')); c.set(1, 4, 0, st(D, 'east', 'top'))
    for x, f in ((-2, 'west'), (2, 'east')):
        c.fill(x, 1, 1, x, 4, 1, td(D, 'west' if x < 0 else 'east')); c.fill(x, 1, 0, x, 4, 0, 'dark_oak_planks')
    c.set(0, 6, 1, 'yellow_stained_glass_pane'); c.fill(0, 6, 0, 0, 7, 0, 'yellow_stained_glass')
    for x in (-4, 4):
        c.fill(x, 1, 2, x, 5, 2, 'quartz_pillar'); c.set(x, 1, 2, 'chiseled_quartz_block'); c.set(x, 6, 2, 'mangrove_planks')
    # ogee tip and cross over the portal
    c.set(0, 11, 2, 'mangrove_planks'); c.set(0, 12, 2, 'mud_brick_wall'); c.set(-1, 11, 2, st(R, 'east')); c.set(1, 11, 2, st(R, 'west'))
    # niche in the gable
    c.clear(0, 23, 1, 0, 26, 1); c.fill(0, 23, 0, 0, 25, 0, 'blue_concrete'); c.set(0, 22, 1, st('smooth_quartz', 'north', 'top')); c.set(-1, 22, 1, sl(R, 'top')); c.set(1, 22, 1, sl(R, 'top'))
    for x, f in ((-1, 'west'), (1, 'east')): c.fill(x, 23, 1, x, 25, 1, 'quartz_pillar'); c.set(x, 26, 1, sl(R, 'top'))
    c.set(0, 26, 1, st(R, 'north', 'top'))
    pb.put(c, .5, 23, 1.5, 'virgin', 0, .9, extra='{%s}' % KEEP)


def _square(c, x0, x1, y0, y1, full=True):
    """One storey of a tower, 9 x 9, walls 1 thick, painted corner strips on the front."""
    c.walls(x0, y0, -8, x1, y1, 0, Q)
    for x in (x0, x1):
        for z in (0, -8): c.fill(x, y0, z, x, y1, z, 'quartz_pillar')
    for x in (x0, x0 + 1, x1 - 1, x1): c.fill(x, y0, 1, x, y1, 1, 'quartz_pillar' if x in (x0, x1) else Q)


def _lancet(c, x, y, z, side, h=4, w=1, glass='blue_stained_glass', sill=True):
    """Pointed window: (x, y, z) = lowest middle cell of the hole; hood and sill one block out."""
    f = A.face(c, x, y, z, side)
    f.fill(-(w // 2), 0, 0, w // 2, h - 1, 0, glass)
    if w == 3:
        for q, a in ((-1, 'west'), (1, 'east')): f.set(q, h - 1, 0, st('smooth_quartz', a, 'top'))
        f.set(0, h, 0, glass)
        for q, a in ((-2, 'east'), (2, 'west')): f.set(q, h - 1, 1, sl(R, 'top'))
        f.set(-1, h, 1, st(R, 'east')); f.set(1, h, 1, st(R, 'west')); f.set(0, h + 1, 1, sl(R))
    else:
        f.set(-1, h - 1, 1, sl(R, 'top')); f.set(1, h - 1, 1, sl(R, 'top')); f.set(0, h, 1, st(R, 'north', 'top')); f.set(0, h + 1, 1, sl(R))
    if sill: f.fill(-(w // 2) - 1, -1, 1, w // 2 + 1, -1, 1, sl(R, 'top'))


def _ring(c, x0, x1, y, s, top=True, west=True, east=False):
    """Cornice round a tower storey: on the front, and high up on the free sides."""
    c.fill(x0 - (1 if west else 0), y, 2, x1 + (1 if east else 0), y, 2, st(s, 'north', 'top')); c.fill(x0, y, 1, x1, y, 1, S(f'{s}_planks') if s == R else Q)
    if west: c.fill(x0 - 1, y, -8, x0 - 1, y, 1, st(s, 'east', 'top'))
    if east: c.fill(x1 + 1, y, -8, x1 + 1, y, 1, st(s, 'west', 'top'))
    c.fill(x0, y, -9, x1, y, -9, st(s, 'south', 'top'))


def _octa(x, z, cx, cz, r, k=1.42): dx, dz = np.abs(x - cx), np.abs(z - cz); return (dx <= r) & (dz <= r) & (dx + dz <= r * k)


def _tower(c):
    x0, x1, X_, Z = -15, -7, -11, -4
    c.clear(-14, 1, -7, -8, 60, -1)
    _square(c, x0, x1, 0, 8); c.fill(x0, 0, 0, x1, 1, 0, 'mangrove_planks'); c.fill(x0, 0, 1, x0 + 1, 1, 1, 'mangrove_planks'); c.fill(x1 - 1, 0, 1, x1, 1, 1, 'mangrove_planks')
    c.fill(x0, 0, -8, x0, 1, 0, 'mangrove_planks'); c.fill(x0, -2, 1, x1, -1, 1, 'stone_bricks')
    _lancet(c, x0 + 4, 3, 0, 's', 3, 3, 'light_blue_stained_glass'); _lancet(c, x0, 3, Z, 'w', 3, 1, 'light_blue_stained_glass', False); X.window(c, -12, 3, 1, 's', 'font', 3, 3.5); X.window(c, -10, 3, -1, 'n', 'font', 3, 3.5)
    c.replace(x0 - 1, 0, Z - 2, x0 - 1, 9, Z + 2, ['mangrove_slab', 'mangrove_stairs', 'mangrove_planks'], 'air')
    c.fill(-14, 8, -7, -8, 8, -1, 'spruce_planks'); _ring(c, x0, x1, 8, R)
    _square(c, x0, x1, 9, 17); _lancet(c, X_, 11, 0, 's', 4, 1, 'orange_stained_glass'); _lancet(c, x0, 11, Z, 'w', 4, 1, 'orange_stained_glass'); _lancet(c, X_, 12, -8, 'n', 3, 1, 'orange_stained_glass')
    c.fill(-14, 17, -7, -8, 17, -1, 'spruce_planks'); _ring(c, x0, x1, 17, R)
    _square(c, x0, x1, 18, 25); _lancet(c, X_, 19, 0, 's', 4, 1, 'air'); _lancet(c, X_, 19, -8, 'n', 4, 1, 'air'); _lancet(c, x1, 21, Z, 'e', 2, 1, 'air'); _lancet(c, x0, 19, Z, 'w', 4, 1, 'air')
    c.fill(-14, 25, -7, -8, 25, -1, 'polished_andesite'); _ring(c, x0, x1, 25, R, east=True)
    # balustrade on the corners, octagonal belfry
    for x in (x0, x1):
        for z in (1, -8): c.set(x, 26, z, Q); c.set(x, 27, z, 'mangrove_slab'); c.set(x, 28, z, 'lightning_rod[facing=up]')
    c.shape(-16, 26, -9, -6, 33, 1, lambda x, y, z: _octa(x, z, X_, Z, 4.4, 1.45) & ~_octa(x, z, X_, Z, 3.4, 1.5), Q)
    c.shape(-16, 32, -9, -6, 33, 1, lambda x, y, z: _octa(x, z, X_, Z, 3.4, 1.5), 'spruce_planks'); c.clear(-14, 32, -7, -8, 32, -1)
    for a, b, f in ((X_, 0, 's'), (X_, -8, 'n'), (x0, Z, 'w'), (x1, Z, 'e')):
        g = A.face(c, a, 26, b, f); g.clear(-1, 0, 0, 1, 5, 0); g.set(-1, 5, 0, st('smooth_quartz', 'west', 'top')); g.set(1, 5, 0, st('smooth_quartz', 'east', 'top'))
        g.fill(-1, 0, 0, 1, 0, 0, 'pale_oak_fence'); g.fill(-2, 5, 1, 2, 5, 1, sl(R, 'top')); g.set(0, 6, 1, st(R, 'north', 'top')); g.set(-1, 6, 1, sl(R)); g.set(1, 6, 1, sl(R))
    ring = lambda y, r, s: c.shape(-17, y, -10, -5, y, 2, lambda x, yy, z: _octa(x, z, X_, Z, r, 1.42) & ~_octa(x, z, X_, Z, 4.4, 1.45), s)
    ring(33, 5.4, sl(R, 'top')); ring(34, 4.9, sl(R))
    # spire, bell curved
    def spire(x, y, z): h = (y - 33.5) / 15.; r = 4.4 * np.clip(1 - h, 0, 1) ** 1.45 + .42; return (np.hypot(x - X_, z - Z) <= r + .25 * (h < .12)) & (h >= 0) & (h <= 1)
    sm.smooth(c, -17, 34, -10, -5, 49, 2, spire, RF, hollow=lambda x, y, z: (np.hypot(x - X_, z - Z) < 2.6) & (y < 36.5))
    for a, b, f in ((X_, -1, 's'), (X_, -7, 'n'), (-14, Z, 'w'), (-8, Z, 'e')):
        g = A.face(c, a, 36, b, f); g.fill(0, 0, 0, 0, 1, 0, 'polished_blackstone'); g.set(0, 2, 0, st('smooth_quartz', 'north')); g.set(-1, 0, 0, Q); g.set(1, 0, 0, Q); g.set(-1, 1, 0, st('smooth_quartz', 'east')); g.set(1, 1, 0, st('smooth_quartz', 'west'))
    c.fill(X_, 49, Z, X_, 50, Z, 'mud_brick_wall'); c.fill(X_, 51, Z, X_, 54, Z, 'iron_bars'); c.set(X_ - 1, 53, Z, 'iron_bars'); c.set(X_ + 1, 53, Z, 'iron_bars'); c.set(X_, 55, Z, 'lightning_rod[facing=up]')


def _breach(c):
    """The cannon shot of the day the government took the town back: the south-west corner of the third storey is gone."""
    cx, cy, cz = -15.6, 21.2, 1.2; g = c.w.rng
    ys, zs, xs = np.mgrid[14:27, -7:4, -17:-7]
    n = A.noise(xs - 35, ys, zs - 67, 1.7, 9) * 2.4
    d = np.sqrt((xs - cx) ** 2 + ((ys - cy) * .86) ** 2 + (zs - cz) ** 2) + n
    hole = d < 5.4; rim = (d >= 5.4) & (d < 7.0)
    names = np.vectorize(lambda x, y, z: c.name(int(x), int(y), int(z)))(xs, ys, zs)
    solid = np.isin(names, ['smooth_quartz', 'quartz_pillar', 'mangrove_stairs', 'mangrove_planks', 'mangrove_slab', 'smooth_quartz_stairs'])
    c.paint(xs[hole & solid], ys[hole & solid], zs[hole & solid], 'air')
    wall = np.isin(names, ['smooth_quartz', 'quartz_pillar'])
    c.paint(xs[rim & wall], ys[rim & wall], zs[rim & wall], {'bricks': 5, 'mud_bricks': 2, 'granite': 1})
    soot = (d >= 7.0) & (d < 8.2) & wall
    c.paint(xs[soot], ys[soot], zs[soot], {'light_gray_terracotta': 2, 'mushroom_stem': 2, 'smooth_quartz': 2})


def _stump(c):
    """The second tower stopped at the height where the money stopped."""
    x0, x1, X_, Z = 7, 15, 11, -4
    c.clear(8, 1, -7, 14, 30, -1)
    _square(c, x0, x1, 0, 8); c.fill(x0, 0, 0, x1, 1, 0, 'mangrove_planks'); c.fill(x0, 0, 1, x0 + 1, 1, 1, 'mangrove_planks'); c.fill(x1 - 1, 0, 1, x1, 1, 1, 'mangrove_planks'); c.fill(x1, 0, -8, x1, 1, 0, 'mangrove_planks')
    c.fill(x0, -2, 1, x1, -1, 1, 'stone_bricks')
    _lancet(c, x0 + 4, 3, 0, 's', 3, 3, 'yellow_stained_glass'); _lancet(c, x1, 3, Z, 'e', 3, 1, 'yellow_stained_glass', False); X.window(c, 10, 3, 1, 's', 'towers', 3, 3.5); X.window(c, 12, 3, -1, 'n', 'towers', 3, 3.5)
    c.replace(x1 + 1, 0, Z - 2, x1 + 1, 9, Z + 2, ['mangrove_slab', 'mangrove_stairs', 'mangrove_planks'], 'air')
    c.fill(8, 8, -7, 14, 8, -1, 'spruce_planks'); _ring(c, x0, x1, 8, R, west=False, east=True)
    # second storey: courses that end in teeth, bare brick on top
    h = {}
    for x in range(x0, x1 + 1):
        for z in range(-8, 1):
            if x in (x0, x1) or z in (-8, 0): h[x, z] = int(round(12 + 2.6 * math.sin(x * .9 + z * .55) + (1.5 if x < 10 else 0) - (1.5 if x > 13 and z > -3 else 0)))
    for (x, z), t in h.items():
        c.fill(x, 9, z, x, t, z, Q)
        c.fill(x, t - 1, z, x, t, z, 'bricks'); c.set(x, t + 1, z, sl('brick') if (x + z) % 3 == 0 else 'air')
        if z == 0 and x in (x0, x0 + 1, x1 - 1, x1): c.fill(x, 9, 1, x, t - 2, 1, Q)
    c.clear(X_ - 1, 11, 0, X_ + 1, 16, 0); c.fill(X_ - 1, 11, 0, X_ + 1, 11, 0, 'spruce_fence')


def _church_roof(c):
    ro = A.roof(c, [(-7, -37, 7, -1)], 18, 'teja', 1, gables='ns')
    for s, l in ((-1, 'e'), (1, 'w')): A.roof(c, [(min(s * 7, s * 13), -36, max(s * 7, s * 13), -10)], 9, 'teja', .5, lean=l, ridge=None)
    for s in (-1, 1):                                            # the tower side ends of the low roofs
        c.fill(min(s * 7, s * 13), 9, -9, max(s * 7, s * 13), 9, -9, Q); c.fill(min(s * 7, s * 13), 9, -37, max(s * 7, s * 13), 9, -37, Q)
        for i, x in enumerate(range(13, 6, -1)): c.fill(s * x, 9, -37, s * x, 9 + i // 2, -37, Q); c.set(s * x, 10 + i // 2, -37, sl(R))
    _vault(c)


def _steps(c):
    """Three broad steps on three sides, worn in the middle, with urns."""
    for k, (hw, z) in enumerate(((8, 3), (9, 4), (10, 5))):
        y = -k
        c.fill(-hw + 1, y - 1, 1, hw - 1, y - 1, z - 1, 'stone_bricks') if k else None
        c.fill(-hw, y, z, hw, y, z, st('stone_brick', 'north')); c.fill(-hw, y, 2, -hw, y, z, st('stone_brick', 'east')); c.fill(hw, y, 2, hw, y, z, st('stone_brick', 'west'))
    c.fill(-7, 0, 1, 7, 0, 2, 'polished_andesite'); c.fill(-7, -1, 1, 7, -1, 2, 'stone_bricks'); c.fill(-8, -1, 1, 8, -1, 3, 'stone_bricks'); c.fill(-9, -2, 1, 9, -2, 4, 'stone_bricks')
    c.fill(-7, 0, 3, 7, 0, 3, st('stone_brick', 'north'))


# ------------------------------------------------------------------ inside the church
def _church_inside(c):
    c.fill(-6, 0, -7, -6, 17, -1, Q); c.fill(6, 0, -7, 6, 17, -1, Q)
    _nave(c); _chancel(c); _chapels(c); _baptistery(c); _stair_hall(c); _loft(c); _tower_rooms(c); _building_site(c); _registers(c); _sacristy(c); _crypt_hall(c); _last_priest(c); _crypt(c)


def _nave(c):
    # floor: diamonds of light and dark stone, a rose carpet of tiles down the middle, plain checker in the aisles
    def nave(xs, ys, zs):
        d = (np.abs(xs) + np.abs((zs + 12) % 6 - 3)) % 6; k = np.where(d < 1, S('polished_granite'), np.where(d < 3.5, S('smooth_sandstone'), S('polished_andesite')))
        mid = np.abs(xs) <= 1; k = np.where(mid, np.where((xs == 0) & (zs % 3 == 0), S('smooth_quartz'), np.where((xs == 0) | (zs % 3 == 0), S('red_terracotta'), S('polished_granite'))), k); return np.where(np.abs(xs) == 2, S('polished_blackstone'), k)
    xs, zs = np.meshgrid(np.arange(-5, 6), np.arange(-23, 0)); c.paint(xs.ravel(), 0 * xs.ravel(), zs.ravel(), nave)
    for s in (-1, 1): c.shape(min(s * 7, s * 9), 0, -22, max(s * 7, s * 9), 0, -9, lambda x, y, z: (x + z) % 2 == 0, 'polished_granite'); c.shape(min(s * 7, s * 9), 0, -22, max(s * 7, s * 9), 0, -9, lambda x, y, z: (x + z) % 2 == 1, 'smooth_sandstone')
    c.fill(-6, 0, -22, -6, 0, -9, 'polished_blackstone'); c.fill(6, 0, -22, 6, 0, -9, 'polished_blackstone')
    # columns: marbled foot, capital; engaged shafts that carry the ribs
    for s in (-1, 1):
        for z in (-8, -13, -18, -23):
            c.fill(s * 6, 1, z, s * 6, 5, z, 'quartz_pillar'); c.set(s * 6, 1, z, 'polished_granite'); c.set(s * 6, 6, z, 'chiseled_quartz_block')
            c.fill(s * 5, 9, z, s * 5, 14, z, 'quartz_pillar'); c.set(s * 5, 8, z, st('smooth_quartz', 'west' if s < 0 else 'east', 'top')); c.set(s * 5, 15, z, 'gold_block')
        c.fill(s * 5, 11, -22, s * 5, 11, -9, 'air')
        c.fill(s * 7, 7, -22, s * 7, 7, -9, st('smooth_quartz', 'west' if s < 0 else 'east', 'top')); c.fill(s * 9, 7, -22, s * 9, 7, -9, st('smooth_quartz', 'east' if s < 0 else 'west', 'top')); c.fill(s * 8, 8, -22, s * 8, 8, -9, 'warped_planks')
        for z in (-13, -18): c.fill(min(s * 7, s * 9), 7, z, max(s * 7, s * 9), 7, z, Q)
        # the Bible as the painter knew it, between the arches and the windows
        for k, (z0, z1) in enumerate(BAYS):
            n = (('genesis', 'exodus', 'flood'), ('babel', 'rising', 'wind'))[s > 0][k]; q = 'e' if s < 0 else 'w'; zl = z1 if s < 0 else z0
            X.picture(c, s * 5, 9, zl, q, 'plaza_f_' + n, X.FRESCO[n](), 4, 3, .03, 0., ('gold_block', .13, .1), KEEP, False)
            X.window(c, s * 5, 13, zl - 1 if s < 0 else zl + 1, q, (('fish', 'train', 'ice'), ('moth', 'ship', 'banana'))[s > 0][k], 2, 3)
    c.fill(-8, 8, -9, -8, 8, -9, 'warped_planks')
    # the plaster saints look down from the columns
    X.saints()
    for s, z, k in ((-1, -8, 'roque'), (-1, -13, 'barbara'), (-1, -18, 'lorenzo'), (1, -8, 'pedro'), (1, -13, 'lucia'), (1, -18, 'antonio')):
        c.set(s * 5, 4, z, sl('smooth_quartz', 'top')); X.put(c, s * 5 + .5 - s * .05, 5, z + .5, 'plaza_saint_' + k, 270 if s < 0 else 90, .8, '{%s}' % KEEP)
    # a pulpit without stairs: the priest does not use any
    X.put(c, -4.3, 3.3, -22.5, X._pulpit(), 270, extra='{%s}' % KEEP); c.click(-4.3, 1.4, -22.5, 'mac_pulpit', 1.2, 2.); sign(c, -5, 2, -23, ['讲道台', '楼梯没捐到', '神甫自己升'], 'east')
    for k, z in enumerate((-13, -18, -23)):
        for s in (-1, 1): i = k + 3 * (s > 0); X.picture(c, s * 9 if k < 2 else s * 7, 3, z if k < 2 else -22, ('e' if s < 0 else 'w') if k < 2 else 's', f'plaza_st{i}', X.stations()[i], 1, 1, .05, 0., ('dark_oak_planks', .1, .08))
    # pews in two blocks
    for z in (-21, -19, -17, -15, -13, -11): F.pew(c, -3, 1, z, 'north', 4); F.pew(c, 4, 1, z, 'north', 4)
    c.fill(-5, 1, -13, -5, 1, -13, 'air'); 
    # lamps: iron crosses with lanterns on long chains
    for z in (-10, -16, -21):                                  # high enough to leave the frescoes in sight
        c.fill(0, 15, z, 0, 21, z, 'iron_chain[axis=y]'); c.set(0, 14, z, 'dark_oak_planks')
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for k in (1, 2): c.set(dx * k, 14, z + dz * k, 'dark_oak_fence')
            c.set(dx * 2, 13, z + dz * 2, 'lantern[hanging=true]'); c.set(dx * 2, 15, z + dz * 2, 'white_candle[candles=1,lit=true]')
        c.set(0, 13, z, 'iron_chain[axis=y]'); c.set(0, 12, z, 'lantern[hanging=true]')
    for s in (-1, 1):
        for z in (-10, -15, -20): c.set(s * 8, 7, z, 'iron_chain[axis=y]'); c.set(s * 8, 6, z, 'lantern[hanging=true]')
        for z in (-9, -14, -19): light(c, s * 3, 5, z, 9); light(c, s * 4, 15, z, 9)
    # narthex
    F.confessional(c, -8, 1, -9, 'north'); F.confessional(c, 8, 1, -9, 'north')
    for s in (-1, 1):
        kit(c, s * 3 + .5, 1, -6.5, [(-3, 0, -3, 3, 1.5, 3, 'smooth_quartz'), (-1.5, 1.5, -1.5, 1.5, 11, 1.5, 'smooth_quartz'), (-4.5, 11, -4.5, 4.5, 14, 4.5, 'smooth_quartz'), (-3.6, 13.6, -3.6, 3.6, 14.2, 3.6, 'light_blue_stained_glass')]); c.set(s * 3, 1, -7, 'barrier')
    c.fill(-1, 1, -1, 1, 1, -1, 'air')
    c.set(-5, 1, -1, 'barrel[facing=south]'); c.set(-5, 1, -2, 'dark_oak_planks'); c.chest(5, 1, -2, 'west', ['{Slot:13b,id:"minecraft:iron_nugget",count:3}', '{Slot:14b,id:"minecraft:gold_nugget",count:1}'], 'trapped_chest')
    X.room(c, -5, -7, 5, -1, 1, 7, X.d_narthex, 'narthex', 'esw', cut=dict(s=[(u, v) for u in range(3, 8) for v in range(7)])); sign(c, 5, 2, -2, ['建堂捐款', '请投这里', '硬币也行'], 'west'); sign(c, -5, 2, -2, ['世界第一大教堂', '本镇居民', '请把帽子摘下', '再吃惊'], 'east')
    X.picture(c, -5, 3, -6, 'e', 'plaza_b_donors', X.placard('捐款芳名', ['克雷斯皮 风琴', '乌尔苏拉 糖钱', '布恩迪亚 圣像', ' （搬着很沉）', '镇长 蓝漆三桶', '政府军 炮一发'], 2, 3), 2, 3, .05, 0., ('dark_oak_planks', .1, .1))
    X.picture(c, 5, 3, -7, 'w', 'plaza_b_wanted', X.placard('尚缺', ['塔 一座', '讲道台的楼梯', '主教 一位', '砖 八千块', '时钟 不需要', '耐心 若干'], 2, 3), 2, 3, .05, 0., ('dark_oak_planks', .1, .1))
    F.hat_stand(c, 4, 1, -1); pa.put(c, -4.4, 2, -.5, 'book_stack', 200)
    P.put(c, 3.5, 1, -8.4, 'townswoman_a', 15); P.put(c, -2.4, 1.5, -14.5, 'townswoman_b', 180, sit=True, hat=False); P.put(c, 3.6, 1.5, -18.5, 'townsman_b', 180, sit=True); P.put(c, -.4, 1, -7.4, 'child_boy', 160)
    # the bird that fell dead, looked at by a boy
    bird(c, .2, 1, -8.8, 40, 'gray_wool', 'red_wool', True, 1.25); [bird(c, x, 1, z, a, 'brown_wool', 'white_wool', True) for x, z, a in ((3.1, -13.3, 100), (-1.3, -19.6, 220), (7.8, -16.2, 300))]
    # coloured light on the floor
    for x, z, k, a in ((-1.6, -10.4, 'moth', 14), (1.9, -15.4, 'train', -12), (-1.7, -20.2, 'banana', 14), (8.4, -20.6, 'fish', -10), (-7.4, -15.2, 'ship', 12)): X.sunlight(c, x + .5, 1, z + .5, k, 2., 3.2, a)
    X.sunlight(c, .5, 1, -3.4, 'rose', 4.4, 4.4)
    lizard(c, -5, 2, -5, wall='e'); lizard(c, 5, 6, -4, wall='w', m='green_terracotta')


def _chancel(c):
    c.fill(-5, 1, -36, 5, 1, -25, Q); c.fill(-5, 1, -24, 5, 1, -24, st('smooth_quartz', 'north')); c.fill(-5, 2, -36, 5, 2, -31, Q); c.fill(-5, 2, -30, 5, 2, -30, st('smooth_quartz', 'north'))
    c.shape(-5, 1, -29, 5, 1, -25, lambda x, y, z: (x + z) % 2 == 0, 'polished_deepslate'); c.shape(-5, 2, -36, 5, 2, -31, lambda x, y, z: (x + z) % 2 == 0, 'polished_deepslate')
    for x in range(-5, 6):
        if abs(x) > 1: c.set(x, 2, -25, 'pale_oak_fence' if abs(x) not in (2, 5) else 'quartz_pillar')
    for x in (-2, 2): c.set(x, 3, -25, 'white_candle[candles=3,lit=true]')
    c.fill(-1, 3, -35, 1, 3, -31, 'red_carpet'); c.fill(-1, 2, -29, 1, 2, -26, 'red_carpet')
    # altar table
    c.fill(-2, 3, -33, 2, 3, -33, Q); c.set(-2, 3, -33, 'quartz_pillar'); c.set(2, 3, -33, 'quartz_pillar')
    f = A.face(c, -2, 3, -32, 's'); board(f, 0, .02, 5, .98, 'white_wool', .05); board(f, .9, .12, 4.1, .82, 'gold_block', .02, .05); board(f, 1.1, .2, 3.9, .74, 'red_wool', .02, .07); board(f, 2.36, .1, 2.64, .9, 'gold_block', .02, .09); board(f, 2., .5, 3., .68, 'gold_block', .02, .09)
    c.block_display(.5, 4, -32.5, 'white_wool', (5.2, .03, 1.1), extra='{%s}' % KEEP); c.fill(-2, 4, -33, 2, 4, -33, 'air')
    for x in (-1.3, -.4, 1.4, 2.3): pb.put(c, x, 4.03, -32.7, 'candlestick', 0, .34)
    pa.put(c, .1, 4.03, -32.2, 'book_stack', 10, .3); light(c, 0, 5, -33, 12); light(c, -4, 6, -33, 11); light(c, 4, 6, -33, 11)
    _retable(c)
    for s in (-1, 1):
        for z in (-28, -33):
            c.fill(s * 6, 13, z, s * 6, 15, z + 1, 'yellow_stained_glass' if s > 0 else 'purple_stained_glass'); c.set(s * 6, 14, z, 'orange_stained_glass' if s > 0 else 'blue_stained_glass'); c.set(s * 6, 15, z + 1, 'red_stained_glass' if s > 0 else 'magenta_stained_glass')
            c.fill(s * 7, 16, z, s * 7, 16, z + 1, st(R, 'west' if s > 0 else 'east', 'top')); c.fill(s * 7, 12, z, s * 7, 12, z + 1, sl(R, 'top'))
        for z, k in zip((-28, -33), (('moon', 'house'), ('sun', 'tree'))[s > 0]): X.window(c, s * 5, 13, z + 1 if s < 0 else z, 'e' if s < 0 else 'w', k, 2, 3)
        X.wall(c, s * 5, 2, -25 if s < 0 else -36, 'e' if s < 0 else 'w', 12, 11, X.d_chancel, 'chancel', part=0 if s < 0 else 1, extra=KEEP)
        # hangings on gilt rods
        f = A.face(c, s * 5, 2, -25 if s < 0 else -36, 'e' if s < 0 else 'w')
        a = lambda z: (-25 - z) if s < 0 else z + 36                                    # along the wall for a cell z
        for z, m in ((-29, 'red_wool'), (-33, 'purple_wool')):
            u = a(z) + (0 if s < 0 else 0); board(f, u - .3, 9.3, u + 2.3, 9.42, 'gold_block', .16, extra=KEEP); board(f, u - .1, 4.6, u + 2.1, 9.3, m, .06, .06, extra=KEEP); board(f, u - .1, 4.6, u + 2.1, 4.9, 'gold_block', .02, .12, extra=KEEP); board(f, u + .84, 6.1, u + 1.16, 8.3, 'gold_block', .02, .12, extra=KEEP); board(f, u + .3, 7.3, u + 1.7, 7.6, 'gold_block', .02, .12, extra=KEEP)
        # choir stalls
        for z in (-29, -28, -27): c.set(s * 5, 2, z, st(D, 'west' if s < 0 else 'east'))
        u0, u1 = sorted((a(-29), a(-27))); board(f, u0, 1., u1 + 1, 2.9, 'dark_oak_planks', .1); board(f, u0 - .05, 2.9, u1 + 1.05, 3.05, 'gold_block', .2)
        for k in range(4): board(f, u0 + k - .05, 0., u0 + k + .05, 2.9, 'stripped_dark_oak_log', .3)
    # lectern, sanctuary lamp, side candles
    c.lectern(3, 2, -26, 'south', '讲道', '尼卡诺尔神甫', ['开场：\n先喝一杯浓巧克力。\n\n第一点：上帝存在。\n证据：我离地十二厘米。\n\n第二点：教堂还缺一座塔。\n证据：请看右手边。', '备注：\n栗树下那位老先生说，\n他不否认事实，\n他只是不同意结论。\n\n他要求看上帝的\n银版照片。'])
    c.fill(0, 15, -28, 0, 21, -28, 'iron_chain[axis=y]'); c.set(0, 14, -28, 'red_stained_glass'); c.set(0, 13, -28, 'lantern[hanging=true]'); light(c, 0, 9, -28, 11)
    for x in (-5, 5): c.set(x, 3, -31, 'gold_block'); c.fill(x, 4, -31, x, 4, -31, 'dark_oak_fence'); c.set(x, 5, -31, 'yellow_candle[candles=4,lit=true]')
    P.put(c, .9, 3, -30.6, 'nun', 170)
    for x, a in ((-3.5, 'potted_azure_bluet'), (-2.4, 'potted_oxeye_daisy'), (3.4, 'potted_red_tulip'), (4.4, 'potted_lily_of_the_valley')): c.set(math.floor(x), 3, -34, a)
    X.sunlight(c, -2.6, 2, -26.9, 'moon', 1.8, 2.8, 20); X.sunlight(c, 3.6, 2, -27.2, 'sun', 1.8, 2.8, -20); X.put(c, .5, 4.03, -32.65, X._altar_gold(), extra='{%s}' % KEEP)


def _retable(c):
    """Carved and gilded altarpiece as wide as the chancel: three niches, an upper storey, and a glory of gold rays round the window."""
    B, G, W = 'stripped_mangrove_wood', 'gold_block', 'mangrove_planks'
    c.fill(-5, 3, -36, 5, 14, -36, B); c.fill(-5, 3, -35, 5, 4, -35, W); c.fill(-4, 4, -35, 4, 4, -35, 'red_glazed_terracotta')
    for x in (-5, -2, 2, 5):
        c.set(x, 4, -35, G); c.fill(x, 5, -35, x, 9, -35, 'quartz_pillar'); c.set(x, 5, -35, G); c.set(x, 9, -35, G); c.set(x, 4, -34, sl('mangrove', 'top')) if abs(x) == 2 else None
    c.fill(-5, 10, -35, 5, 10, -35, W); c.fill(-5, 10, -34, 5, 10, -34, st(R, 'north', 'top')); c.fill(-5, 11, -35, 5, 11, -35, sl('mangrove'))
    c.fill(-1, 5, -36, 1, 9, -36, 'blue_concrete'); c.set(-1, 9, -35, st(R, 'west', 'top')); c.set(1, 9, -35, st(R, 'east', 'top'))
    for s in (-1, 1): c.fill(min(s * 3, s * 4), 5, -36, max(s * 3, s * 4), 8, -36, 'red_concrete'); c.fill(min(s * 3, s * 4), 9, -35, max(s * 3, s * 4), 9, -35, W)
    # upper storey
    for x in (-3, 3): c.fill(x, 11, -35, x, 13, -35, 'quartz_pillar'); c.set(x, 11, -35, G); c.set(x, 13, -35, G)
    c.fill(-2, 11, -36, 2, 13, -36, 'yellow_terracotta'); c.fill(-3, 14, -35, 3, 14, -35, W); c.fill(-3, 14, -34, 3, 14, -34, st(R, 'north', 'top'))
    for s in (-1, 1): c.set(s * 4, 11, -35, G); c.set(s * 4, 12, -35, st(R, 'east' if s < 0 else 'west')); c.set(s * 5, 11, -35, st(R, 'east' if s < 0 else 'west')); c.set(s * 5, 12, -35, 'gold_block'); c.set(s * 5, 13, -35, 'lightning_rod[facing=up]')
    c.set(-3, 15, -35, G); c.set(3, 15, -35, G); c.set(-2, 15, -35, st(R, 'west')); c.set(2, 15, -35, st(R, 'east'))
    # window with its glory
    c.shape(-3, 15, -37, 3, 21, -37, lambda x, y, z: np.hypot(x, y - 18) <= 1.6, 'yellow_stained_glass'); c.set(0, 18, -37, 'orange_stained_glass'); c.fill(-5, 15, -36, 5, 15, -36, 'air')
    for k in range(24):
        a = 2 * math.pi * k / 24 + .06; r0, r1 = 1.75, (4.4, 3.2, 3.8)[k % 3]
        if .5 + r1 * math.cos(a) < -4.9 or .5 + r1 * math.cos(a) > 5.9 or 18.5 + r1 * math.sin(a) < 15.1: continue
        A.slat(c, (.5 + r0 * math.cos(a), 18.5 + r0 * math.sin(a), -35.7), (.5 + r1 * math.cos(a), 18.5 + r1 * math.sin(a), -35.7), 'gold_block', .16, .1, view=1.6); c.w.ents[-1]['Tags'] = ['mac_plaza_keep']
    e = '{%s}' % KEEP
    pb.put(c, .5, 5, -34.5, 'virgin', 0, 1.35, extra=e); X.put(c, -3, 5, -34.5, 'plaza_saint_francisco', 0, .95, e); X.put(c, 4, 5, -34.5, 'plaza_saint_catalina', 0, .95, e)
    pb.put(c, .5, 11.4, -34.5, 'crucifix', 0, 1.15, extra=e); X.put(c, -1.6, 11, -34.5, 'plaza_saint_lucia', 20, .72, e); X.put(c, 2.6, 11, -34.5, 'plaza_saint_antonio', -20, .72, e)
    for x in (-5, -2, 2, 5): c.set(x, 3, -34, 'white_candle[candles=4,lit=true]')
    light(c, 0, 12, -34, 12); light(c, -3, 7, -34, 12); light(c, 3, 7, -34, 12); light(c, 0, 17, -34, 10)


def _chapel(c, s, i, key, tiles, glass):
    """Shell of one side chapel; returns its frame: x 0..3 along the wall, z 0 at the wall to 2 at the arch, y 0 = where one stands."""
    z0, z1 = BAYS[i]; F.tiles(c, min(s * 11, s * 13), z0, max(s * 11, s * 13), z1, 0, tiles, None)
    f = A.face(c, s * 13, 1, z1 if s < 0 else z0, 'e' if s < 0 else 'w'); f.fill(1, 3, -1, 2, 5, -1, f'{glass}_stained_glass'); f.set(1, 6, -1, st('smooth_quartz', 'west', 'top')); f.set(2, 6, -1, st('smooth_quartz', 'east', 'top'))
    f.fill(1, 2, -2, 2, 2, -2, sl(R, 'top')); f.set(0, 6, -2, sl(R)); f.set(3, 6, -2, sl(R)); f.set(1, 7, -2, st(R, 'west')); f.set(2, 7, -2, st(R, 'east')); f.clear(1, 3, -2, 2, 5, -2); f.fill(0, 6, 0, 3, 6, 2, 'air')
    d = getattr(X, 'd_' + key); X.wall(c, s * 13, 1, z1 if s < 0 else z0, 'e' if s < 0 else 'w', 4, 7, d, key, cut=[(u, v) for u in (1, 2) for v in (3, 4, 5, 6)] if key == 'birds' else ())
    for k, (q, side) in enumerate(((z0, 's'), (z1, 'n'))): X.wall(c, min(s * 11, s * 13) if side == 's' else max(s * 11, s * 13), 1, q, side, 3, 7, d, key, part=k + 1)
    X.window(None, 0, 0, 0, f.frame(1, 3, 0), key, 2, 3.5, .02); X.window(None, 0, 0, 0, A.face(c, s * 15, 4, z0 + 1 if s < 0 else z1 - 1, 'w' if s < 0 else 'e'), key, 2, 3.5, 0.) if key != 'birds' else None
    for u0, v0, u1, v1 in ((.84, 2.86, 1., 6.1), (3., 2.86, 3.16, 6.1), (.78, 2.8, 3.22, 3.)): board(f, u0, v0, u1, v1, 'gold_block', .1)
    f.set(1, 5, 2, 'iron_chain[axis=y]'); f.set(1, 4, 2, 'lantern[hanging=true]'); light(f, 2, 3, 1, 9); X.sunlight(f, 2., 0, 2.2, key, 1.9, 2.6)
    return f


def _chapels(c):
    # west 1: the ash that would not wash off. Seventeen crosses, one a little apart
    f = _chapel(c, -1, 0, 'ash', 'check', 'purple')
    F.table(f, 1, 0, 0, 'south', 3, 1, 'dark_oak', 'cloth', 'purple'); f.set(1, 1, 0, 'air')
    kit(f, 1.5, 1.05, .55, [(-3.4, 0, -3.4, 3.4, 1, 3.4, 'iron_block'), (-5, 1, -5, 5, 3.6, 5, 'iron_block'), (-4.2, 2.8, -4.2, 4.2, 4.2, 4.2, 'gray_concrete_powder'), (-1.4, 4.2, -1, 1, 5, 1.2, 'light_gray_concrete_powder')])
    X.picture(None, 0, 0, 0, f.frame(0, 1, 0), 'plaza_p_sixteen', X.portraits(), 3.5, 1.5, .03, .0, extra='view_range:.8f'); f.w.ents[-1]['transformation']['translation'][0:2] = [nbt.Float(.25), nbt.Float(.22)]
    q = X.picture(c, -11, 2, -9, 'n', 'plaza_p_last', np.pad(X._brother(np.random.default_rng(5)), ((3, 3), (8, 8), (0, 0))), 1, 1, .03, .0)                 # the seventeenth hangs apart: he got away
    f.set(3, 0, 1, 'water_cauldron[level=2]'); F._i(f, 2.4, 1.06, .7, 'brush', .4, 40, True); kit(f, .6, 1.05, .5, [(-2, 0, -1.4, 2, 1.6, 1.4, 'yellow_terracotta')], 25); f.set(0, 0, 1, 'purple_candle[candles=4,lit=true]')
    F.chair(f, 1, 0, 2, 'north', 'stool'); kit(f, 2.7, 0, 1.6, [(-3, 0, -3, 3, 6, 3, 'stripped_spruce_log'), (-2.4, 5.4, -2.4, 2.4, 6.1, 2.4, 'light_gray_concrete')], 10)
    sign(f, 0, 1, 1, ['灰烬十字十七枚', '肥皂无效', '刷子无效', '请勿追问数目'], 'east'); F._d(f, 2.2, 0, 1.8, 'white_wool', (.7, .05, .4), 12)
    # west 2: the wedding that waited for the church
    f = _chapel(c, -1, 1, 'wedding', 'star', 'pink')
    X.put(f, 2.1, 0, .95, X._dress(), -8)
    F.table_round(f, 0, 0, 0, cloth='white'); kit(f, .5, .95, .5, [(-4, 0, -4, 4, 2.6, 4, 'white_concrete'), (-3, 2.6, -3, 3, 5, 3, 'white_concrete'), (-1.8, 5, -1.8, 1.8, 7, 1.8, 'white_concrete'), (-4.1, 1, -4.1, 4.1, 1.5, 4.1, 'pink_wool'), (-.4, 7, -.4, .4, 9.4, .4, 'light_gray_wool')]); cobweb(f, (0, 2, 0))
    for x, z in ((1.2, 1.5), (1.5, 1.7), (2.4, 1.6), (2.9, 1.3), (.9, 1.2), (2.7, .3)): kit(f, x, 0, z, [(-.7, 0, -.7, .7, 1.2, .7, 'white_concrete')])
    for k in range(7): F._d(f, 1. + .34 * k, 2.72 + .1 * abs(k - 4) * .5, .14, ('white_wool', 'pink_wool', 'light_gray_wool')[k % 3], (.2, .18, .12), 14 * k)
    for k in range(6): F._d(f, 3.45 + .015 * (k % 2), .02 + .035 * k, .95, 'white_concrete', (.3, .03, .22), 7 * k)
    f.pot(3, 0, 0, 'dead_bush'); pa.put(f, 3.5, 0, 1.6, 'music_box', 200, .4); f.click(3.5, 0, 1.6, 'mac_musicbox', .6, .5); F._i(f, 2.6, .02, 1.75, 'paper', .4, 20, True); F._i(f, 2.2, .03, 1.4, 'map', .35, 70, True)
    sign(f, 0, 1, 2, ['教堂落成即婚', '工期十年', '捐款提前七年', '新郎换人'], 'east', color='pink')
    # west 3: lost causes, thirty-two candles
    f = _chapel(c, -1, 2, 'lost', 'brick', 'green')
    for r in range(3): f.fill(0, r, r * -1 + 1 if r < 2 else 0, 3, r, 0, 'polished_blackstone') if r == 0 else None
    q = []
    for r in range(4):
        y, z = 6.4 + r * 6.7, 21.6 - r * 5.1; q.append((-30, y, z - 1.6, 30, y + .8, z + 1.6, 'black_concrete'))
        for k in range(8): x, h = -27.3 + k * 7.7, float(c.w.rng.uniform(1.1, 3.5)); q += [(x - .6, y + .8, z - .6, x + .6, y + .8 + h, z + .6, 'white_concrete' if 8 * r + k != 22 else 'yellow_concrete'), (x - .15, y + .8 + h, z - .15, x + .15, y + 1.6 + h, z + .15, 'black_concrete')]
    kit(f, 2., 0, 0., q)
    f.clear(0, 0, 0, 3, 0, 1); f.fill(0, 0, 0, 3, 0, 0, 'polished_blackstone'); f.set(3, 0, 1, 'black_candle[candles=1,lit=true]')
    f.painting(0, 2, 0, 'south', 'macondo:colonel_portrait'); F._i(f, 3.5, 1.9, .06, 'iron_sword', .7)
    sign(f, 3, 3, 0, ['起义三十二次', '蜡烛三十二支', '风全部获胜'], 'south'); F.chair(f, 2, 0, 2, 'north', 'hide')
    # east 1: Saint Joseph is out on loan
    f = _chapel(c, 1, 0, 'joseph', 'sun', 'orange')
    kit(f, 2., 0, .6, [(-10, 0, -7, 10, 6, 7, Q), (-8, 6, -5.6, 8, 14, 5.6, Q), (-9, 14, -6.4, 9, 16, 6.4, 'gold_block'), (-5, 16, -4, 5, 16.2, 4, 'light_gray_concrete_powder'), (-3.4, 16, -2.6, 3.4, 16.25, 2.6, Q)]); f.set(1, 0, 0, 'barrier'); f.set(2, 0, 0, 'barrier')
    for x, z, a in ((1.1, 1.5, 10), (1.4, 1.75, 60), (2.9, 1.35, 100)): F._i(f, x, .01, z, 'gold_nugget', .3, a, True)
    kit(f, .55, 0, .9, [(-2.4, 0, -2.4, 2.4, 1, 2.4, 'dark_oak_planks'), (-.6, 1, -.6, .6, 18, .6, 'dark_oak_planks'), (-3.6, 18, -3, 3.6, 19, 3, 'gold_block')]); f.set(3, 0, 1, 'orange_candle[candles=3,lit=true]')
    sign(f, 3, 2, 0, ['圣约瑟像外出', '寄存布恩迪亚家', '搬运工反映', '比石膏重'], 'south'); [A.slat(f, (1.2 + .2 * k, .02, 1.2), (.9 + .2 * k, .02, 2.9), 'brown_terracotta', .05, .02, .5) for k in (0, 6)]
    # east 2: the hot week when the birds came through the windows
    f = _chapel(c, 1, 1, 'birds', 'diamond', 'light_blue')
    f.set(1, 5, -1, 'air'); f.set(2, 4, -1, 'air'); f.set(1, 4, -1, 'light_blue_stained_glass_pane'); F.side_table(f, 0, 0, 0, 'south', thing='oil_lamp')
    g = c.w.rng
    for k in range(11):
        x, z = 2.5 + g.normal(0, .42), 1. + g.normal(0, .36); h = max(0, .5 - math.hypot(x - 2.5, z - 1.) * .6); bird(f, float(np.clip(x, .4, 3.7)), h, float(np.clip(z, .3, 2.6)), float(g.uniform(0, 360)), ('gray_wool', 'brown_wool', 'black_wool', 'yellow_wool')[k % 4], ('red_wool', 'white_wool', 'orange_wool')[k % 3], True)
    F._d(f, 2.5, 0, 1., 'brown_wool', (.9, .22, .8), 20); A.slat(f, (.7, 0., 1.6), (.35, 1.5, 1.9), 'stripped_oak_log', .06, .06, .6); F._d(f, .74, 0, 1.55, 'hay_block', (.34, .3, .14), 20)
    for x, z, k in ((1.4, 1.2, 'light_blue'), (1.7, 1.8, 'white'), (1.1, .8, 'light_blue')): F._d(f, x, .005, z, f'{k}_stained_glass', (.22, .015, .3), 40 * x)
    sign(f, 0, 2, 0, ['今日落鸟三筐', '热死不算奇迹', '请从旁边走'], 'south')
    # east 3: the Virgin of the river, with everything people promised her
    f = _chapel(c, 1, 2, 'virgin', 'blue', 'blue')
    F.table(f, 1, 0, 0, 'south', 4, 1, 'dark_oak', 'cloth', 'light_blue'); pb.put(f, 2, 1.05, .42, 'virgin', 0, .62)
    for x in (.35, .75, 3.25, 3.65): pb.put(f, x, 1.05, .6, 'candlestick', 0, .2)
    g = c.w.rng; q = []
    for k, (x, y) in enumerate(((.3, 3.6), (.62, 3.2), (.34, 2.8), (3.6, 3.6), (3.3, 3.25), (3.62, 2.9), (.66, 4.1), (3.3, 4.2), (.3, 4.5), (3.7, 4.6))): q += [(x * 16 - 32 + a, y * 16 + b, d, x * 16 - 32 + a2, y * 16 + b2, d2, m) for a, b, d, a2, b2, d2, m in [[(-.8, 0, 0, .8, 3, .5, 'iron_block'), (-.8, 0, 0, 1.6, .9, .5, 'iron_block')], [(-1.2, 0, 0, 1.2, 1.6, .5, 'iron_block'), (-.7, 1.6, 0, .7, 2.2, .5, 'iron_block')], [(-1, .8, 0, 1, 2.2, .5, 'gold_block'), (-.5, 0, 0, .5, 1, .5, 'gold_block')]][k % 3]]
    kit(f, 2., 0, .06, q)
    for k in (0, 1): A.slat(f, (3.55 - .22 * k, 0, 1.1), (3.7 - .1 * k, 1.5, .2 + .1 * k), 'stripped_oak_log', .05, .05, .5); F._d(f, 3.7 - .1 * k, 1.5, .2 + .1 * k, 'stripped_oak_log', (.3, .05, .06), 20)
    f.set(0, 0, 1, 'blue_candle[candles=3,lit=true]'); f.set(3, 0, 2, 'light_blue_candle[candles=2,lit=true]')
    kit(f, 2.2, 0, 1.5, [(-5, 0, -2.5, 5, 3.4, 2.5, 'red_wool'), (-5.2, 0, -2.7, 5.2, .6, 2.7, 'gold_block')]); sign(f, 0, 2, 1, ['许愿请排队', '还愿请实物', '活物除外'], 'east', color='light_blue')


def _baptistery(c):
    """Ground floor of the tower: seventeen Aurelianos passed through here in one morning."""
    c.fill(-7, 1, -4, -6, 3, -4, 'air'); c.door(-6, 1, -4, 'west', 'dark_oak'); c.set(-7, 3, -4, Q); c.set(-6, 3, -4, Q)
    F.tiles(c, -14, -7, -8, -1, 0, 'blue')
    paint(c, -14, -7, -8, -1, 1, 7, 'baptistery')
    for z in (-6, -4, -2): c.fill(-14, 7, z, -8, 7, z, 'stripped_dark_oak_log[axis=x]')
    F.font(c, -11, 1, -4); c.set(-11, 6, -4, 'iron_chain[axis=y]'); c.set(-11, 5, -4, 'lantern[hanging=true]')
    # seventeen towels on pegs, seventeen little cups
    A.slat(c, (-13.93, 2.62, -6.9), (-13.93, 2.62, -.1), 'dark_oak_planks', .06, .1, .6)
    for k in range(7): z = -6.45 + k * .98; kit(c, -13.86, 2.62, z, [(-.5, -9, -2.4, .5, -.4, 2.4, 'white_wool'), (-.5, -4, -3.6, .5, -2.2, 3.6, 'white_wool'), (-.6, -9.2, -2.6, .6, -8.4, 2.6, ('light_blue_wool', 'pink_wool', 'yellow_wool')[k % 3])], 0, 1., 'view_range:.5f')
    for k in range(8): F._i(c, -13.6 + .5 * k, 2.03, -6.5, 'nautilus_shell', .34, 25 * k, True)
    bird(c, -10.5, 4.3, -3.5, 200, 'white_wool', 'white_wool', s=1.6); [A.slat(c, (-10.5, 4.42, -3.5), (-10.5 + .9 * math.cos(t), 4.42, -3.5 + .9 * math.sin(t)), 'gold_block', .06, .03, .6) for t in np.arange(0, 6.2, .78)]; c.painting(-13, 3, -7, 'south', 'macondo:saint_b')
    c.fill(-14, 1, -7, -10, 1, -7, sl(D, 'top')); c.set(-9, 1, -7, 'water_cauldron[level=3]'); c.set(-8, 1, -7, 'decorated_pot[facing=south]')
    c.lectern(-8, 1, -2, 'west', '受洗登记簿', '教堂司事', ['历年受洗：\n\n奥雷里亚诺\n奥雷里亚诺\n奥雷里亚诺\n奥雷里亚诺\n奥雷里亚诺\n（下页同）', '奥雷里亚诺\n奥雷里亚诺\n奥雷里亚诺\n……\n\n合计十七位。\n父亲：同一位。\n母亲：十七位。\n\n教母阿玛兰妲\n手已经泡皱了。'])
    F.bench(c, -12, 1, -1, 'north', 3, 'plank', 'dark_oak'); pa.put(c, -12.2, 1.5, -.6, 'bread_basket', 0, .4); F.crucifix(c, -9, 3, -7, 'south'); light(c, -13, 4, -4, 9); light(c, -9, 4, -2, 8)
    sign(c, -10, 2, -1, ['名字请自备', '叫奥雷里亚诺的', '排第二队'], 'north'); P.put(c, -9.4, 1, -4.3, 'amaranta', 90); P.put(c, -11.4, 1, -2.4, 'child_boy', 190)


def _stair_hall(c):
    """Below the unfinished tower: the model of the church as it was going to be, and the way up."""
    c.fill(6, 1, -4, 7, 3, -4, 'air'); c.door(6, 1, -4, 'east', 'dark_oak'); c.set(6, 3, -4, Q); c.set(7, 3, -4, Q)
    F.tiles(c, 8, -7, 14, -1, 0, 'brick')
    paint(c, 8, -7, 14, -1, 1, 7, 'stairs')
    # stair: along the north wall, then the east wall
    for i in range(5): c.set(9 + i, 1 + i, -7, st(D, 'east')); c.fill(9 + i, max(1, i - 1) if i > 1 else 1, -7, 9 + i, i, -7, 'dark_oak_planks') if i else None
    c.fill(14, 5, -7, 14, 5, -7, 'dark_oak_planks'); c.fill(14, 1, -7, 14, 4, -7, 'stripped_dark_oak_log')
    for i in range(3): c.set(14, 6 + i, -6 + i, st(D, 'south')); c.set(14, 5 + i, -6 + i, st(D, 'north', 'top'))
    c.clear(14, 8, -7, 14, 8, -5); c.set(14, 8, -4, st(D, 'south')); c.clear(13, 8, -7, 13, 8, -7)
    for i in range(1, 5): c.set(9 + i, 2 + i, -6, 'air')
    for i in range(1, 5): A.slat(c, (9.5 + i, 1.5 + i, -5.95), (9.5 + i, 2.6 + i, -5.95), 'dark_oak_planks', .08, .08, .6)
    A.slat(c, (10., 3.1, -5.95), (14.05, 7.1, -5.95), 'dark_oak_planks', .12, .1, .6); A.slat(c, (13.95, 7.1, -6.), (13.95, 10.1, -3), 'dark_oak_planks', .12, .1, .6)
    # the model on its table
    F.table(c, 11, 1, -3, 'south', 3, 2, 'dark_oak'); x, y, z = 11.5, 2.05, -3.; T = 'smooth_quartz'
    kit(c, x, y, z, [(-14, 0, -11, 14, .8, 11, 'green_concrete'), (-6, .8, -9, 6, 9, 7, T), (-9, .8, -8, 9, 5, 5, T), (-6.4, 9, -9.4, 6.4, 10, 7.4, 'red_terracotta'), (-4.4, 10, -9.4, 4.4, 11.4, 7.4, 'red_terracotta'), (-2.2, 11.4, -9.4, 2.2, 12.6, 7.4, 'red_terracotta'), (-1.6, .8, 7, 1.6, 4, 7.4, 'dark_oak_planks'), (-1.5, 6, 7, 1.5, 9, 7.3, 'light_blue_concrete')]
        + [q for s in (-1, 1) for q in ((s * 8 - 2, .8, 4, s * 8 + 2, 15, 8, T), (s * 8 - 2.4, 15, 3.6, s * 8 + 2.4, 15.8, 8.4, 'red_terracotta'), (s * 8 - 1.7, 15.8, 4.3, s * 8 + 1.7, 19, 7.7, T), (s * 8 - 2, 19, 4, s * 8 + 2, 20.4, 8, 'red_terracotta'), (s * 8 - 1.2, 20.4, 4.8, s * 8 + 1.2, 23, 7.2, 'red_terracotta'), (s * 8 - .5, 23, 5.5, s * 8 + .5, 26, 6.5, 'red_terracotta'), (s * 8 - .12, 26, 5.9, s * 8 + .12, 28.4, 6.1, 'gold_block'))]
        + [(-3, 12, -4, 3, 15, 2, T), (-2.2, 15, -3.2, 2.2, 17.4, 1.2, 'gold_block'), (-.4, 17.4, -1.4, .4, 20, -.6, 'gold_block')])
    for q in ((9.7, -1.9, 'white'), (13.2, -2., 'red')): F._d(c, q[0], 2.05, q[1], f'{q[1] and q[2]}_concrete', (.06, .22, .06))
    c.set(8, 1, -1, 'barrel[facing=north]'); F._i(c, 8.5, 2.02, -.5, 'paper', .7, 15, True); F._i(c, 8.4, 2.04, -.5, 'map', .5, 200, True); c.set(8, 1, -6, 'bricks'); c.set(8, 2, -6, sl('brick')); c.set(8, 1, -7, 'bricks'); c.set(8, 2, -7, 'bricks'); c.set(8, 3, -7, sl('brick'))
    kit(c, 8.6, 2.5, -5.6, [(-1.6, 0, -2.4, 1.6, .5, 2.4, 'iron_block'), (-.4, .4, 2.4, .4, 1.1, 5, 'dark_oak_planks')], 30)
    c.set(13, 1, -1, 'cauldron'); kit(c, 13.5, 2, -.5, [(-5, -2, -5, 5, -1, 5, 'light_gray_concrete_powder')]); F._d(c, 13.7, 1.6, -.4, 'stripped_oak_log', (.06, .9, .06), 20)
    c.set(11, 7, -4, 'iron_chain[axis=y]'); c.set(11, 6, -4, 'lantern[hanging=true]'); light(c, 12, 4, -5, 8); light(c, 9, 4, -3, 7)
    sign(c, 9, 2, -1, ['模型：左右两塔', '工地：左塔一座', '右塔看捐款'], 'north'); sign(c, 8, 3, -3, ['↑ 唱诗台', '↑ 钟楼', '↑ 没盖完的塔'], 'east')


def _loft(c):
    """Choir loft over the entrance, with the Italian organ."""
    c.fill(-5, 8, -6, 5, 8, -1, 'dark_oak_planks'); c.fill(-5, 8, -6, 5, 8, -6, 'stripped_dark_oak_log[axis=x]')
    for x in range(-5, 6, 2): c.fill(x, 7, -6, x, 7, -1, 'stripped_dark_oak_log[axis=z]')
    for x in range(-5, 6): c.set(x, 9, -6, 'dark_oak_fence' if x % 5 else 'stripped_dark_oak_log')
    for x in (-5, 0, 5): c.set(x, 10, -6, 'white_candle[candles=2,lit=true]')
    c.set(-1, 6, -4, 'lantern[hanging=true]'); c.set(1, 6, -4, 'lantern[hanging=true]')
    for x in (-3, 3): c.fill(x, 1, -6, x, 7, -6, 'quartz_pillar'); c.set(x, 1, -6, 'polished_granite'); c.set(x - 1, 7, -6, st(D, 'east', 'top')); c.set(x + 1, 7, -6, st(D, 'west', 'top'))
    c.fill(6, 9, -4, 7, 10, -4, 'air'); c.door(7, 9, -4, 'west', 'dark_oak', 'right'); c.fill(-7, 9, -4, -6, 10, -4, 'air'); c.door(-6, 9, -4, 'west', 'dark_oak')
    X.room(c, -5, -6, 5, -1, 9, 8, X.d_loft, 'loft', 'esw'); F.organ(c, 0, 9, -1, 'north'); F.bench(c, -4, 9, -5, 'north', 2, 'settle', 'dark_oak'); F.bench(c, 4, 9, -1, 'north', 2, 'settle', 'dark_oak')
    for x, z, a in ((-3.6, -2.4, 150), (3.4, -4.2, 200), (-1.8, -4.4, 170)): kit(c, x, 9, z, [(-2, 0, -2, 2, .6, 2, 'dark_oak_planks'), (-.35, .6, -.35, .35, 15, .35, 'gold_block'), (-4, 15, -.8, 4, 20, 0, 'dark_oak_planks'), (-3.4, 15.6, 0, 3.4, 19.8, .3, 'white_concrete')], a)
    pa.put(c, -4.4, 9, -2., 'piano_roll', 40, .35); pb.put(c, 4.7, 9.5, -1.4, 'accordion', 170, .36); c.click(4.7, 9.5, -1.4, 'mac_accordion', .8, .6); c.click(.5, 9.9, -1.6, 'mac_organ', 1.6, .8); light(c, -4, 12, -3, 9); light(c, 4, 12, -3, 9); light(c, 0, 11, -4, 8)
    sign(c, 5, 10, -2, ['管风琴来自', '意大利', '请勿弹华尔兹', '尤其弥撒时'], 'west'); P.put(c, .5, 9, -3.6, 'pietro_crespi', 0)


def _tower_rooms(c):
    N = -7
    # bell ringer's room
    c.fill(-14, 8, -7, -8, 8, -1, 'spruce_planks'); c.fill(-7, 9, -4, -7, 10, -4, 'air')
    paint(c, -14, -7, -8, -1, 9, 8, 'ringer')
    for z in (-6, -3): c.fill(-14, 16, z, -8, 16, z, 'stripped_spruce_log[axis=x]')
    for i in range(5): c.set(-9 - i, 9 + i, N, st('spruce', 'west')); i and c.set(-9 - i, 8 + i, N, st('spruce', 'east', 'top'))
    c.set(-14, 13, N, 'spruce_planks'); c.fill(-14, 9, N, -14, 12, N, 'stripped_spruce_log')
    for i in range(4): c.set(-14, 14 + i, -6 + i, st('spruce', 'south')); i < 3 and c.set(-14, 13 + i, -6 + i, st('spruce', 'north', 'top'))
    c.clear(-14, 17, -7, -14, 17, -4); c.clear(-14, 16, -6, -14, 16, -5); c.clear(-13, 17, -7, -13, 17, -7)
    for i in range(3): c.set(-13, 18, -6 + i, 'spruce_fence')
    F.cot(c, -13, 9, -1, 'north'); F.table_round(c, -8, 9, -1); F.chair(c, -9, 9, -1, 'east', 'stool'); pa.put(c, -7.5, 9.95, -.5, 'coffee_pot', 60, .3); F.shelf(c, -8, 11, -2, 'west', ('bread', 'glass_bottle', 'white_wool'), 'spruce')
    F._d(c, -8.2, 9.95, -.3, 'white_wool', (.16, .1, .16))
    for x, z, k in ((-11, -4, .0), (-12, -5, .5), (-10, -5, .3)): A.rope(c, (x + .5, 17, z + .5), (x + .5, 10.4 + k, z + .5), 0, 'stripped_oak_log', .06, 1, .9); F._d(c, x + .5, 10.1 + k, z + .5, 'red_wool', (.13, .5, .13))
    c.set(-9, 15, -2, 'iron_chain[axis=y]'); c.set(-9, 14, -2, 'lantern[hanging=true]'); light(c, -12, 12, -3, 9); light(c, -9, 12, -5, 7)
    sign(c, -8, 11, -6, ['一声 弥撒', '两声 死人', '三声 香蕉', '乱敲 试绳子'], 'west', 'spruce', 'black'); sign(c, -9, 11, -1, ['敲钟人耳背', '有事请写字'], 'north', 'spruce', 'black')
    F.rug(c, -12, -4, -10, -2, 9, 'wayuu', 'stripes'); P.put(c, -10.2, 9, -3.6, 'townsman_b', 160)
    kit(c, -12.4, 9, -5.6, [(-4, 0, -4, 4, 1, 4, 'iron_block'), (-5, 1, -5, 5, 5, 5, 'iron_block'), (-4, 4.4, -4, 4, 5.4, 4, 'magma_block'), (-3, 5.4, -1, -1, 7, 1, 'coal_block')]); A.rope(c, (-13.9, 11.6, -2.), (-10.4, 11.4, -.1), .25, 'stripped_oak_log', .03, 5, .5)
    for k, m in enumerate(('white_wool', 'red_wool', 'gray_wool', 'white_wool')): F._d(c, -13.2 + .75 * k, 10.72 - .06 * (k % 2), -1.62 + .42 * k, m, (.42, .62, .04), 28)
    F.shelf(c, -10, 10, -1, 'north', ('bread', 'honey_bottle', 'bowl'), 'spruce'); boots(c, -12.6, 9, -2.6, 70); pb.put(c, -7.4, 9.95, -.7, 'playing_cards', 20, .2)
    F.trunk(c, -14, 9, -3, 'east', items=['{Slot:3b,id:"minecraft:string",count:12}', '{Slot:5b,id:"minecraft:white_wool",count:2}'])
    # the room with the hole
    c.set(-14, 17, -3, st('spruce', 'south')); g = c.w.rng
    for i in range(5): c.set(-8, 18 + i, -2 - i, st('spruce', 'north')); i and c.set(-8, 17 + i, -2 - i, st('spruce', 'south', 'top'))
    c.set(-8, 22, N, 'spruce_planks')
    for i in range(3): c.set(-9 - i, 23 + i, N, st('spruce', 'west')); c.set(-9 - i, 22 + i, N, st('spruce', 'east', 'top'))
    c.clear(-10, 25, N, -8, 25, N); c.set(-8, 24, N, 'air'); c.set(-9, 25, N, 'air'); c.set(-11, 25, N, st('spruce', 'west'))
    for x, z, m in ((-13, -1, 'bricks'), (-12, -1, sl('brick')), (-13, -2, sl('brick')), (-12, -2, 'mud_brick_slab'), (-14, -3, 'air'), (-11, -1, 'mud_brick_slab')): c.is_air(x, 18, z) and c.set(x, 18, z, m)
    for k in range(6): F._d(c, float(g.uniform(-13.6, -9)), 18, float(g.uniform(-3.4, -.2)), ('bricks', 'mud_bricks', 'smooth_quartz')[k % 3], tuple(float(v) for v in g.uniform(.12, .34, 3)), float(g.uniform(0, 90)))
    kit(c, -10.4, 18, -4.4, [(-3, .8, -3, 3, 6.8, 3, 'black_concrete'), (-3.8, 1.6, -2.2, 3.8, 6, 2.2, 'black_concrete'), (-2.2, 1.6, -3.8, 2.2, 6, 3.8, 'black_concrete'), (-2.2, 0, -2.2, 2.2, 7.6, 2.2, 'black_concrete')], 20)
    sign(c, -9, 19, -5, ['政府军来信', '一封 铁的', '收件人 钟'], None, 'spruce', 'black', rot=6); light(c, -11, 21, -4, 7); c.set(-10, 24, -3, 'iron_chain[axis=y]'); c.set(-10, 23, -3, 'lantern[hanging=true]')
    # out onto the roof of the nave
    c.set(-6, 20, -4, st('spruce', 'west')); c.clear(-6, 21, -4, -6, 23, -4); c.clear(-7, 21, -4, -7, 22, -4); c.set(-6, 20, -5, sl('spruce')); c.set(-6, 20, -3, sl('spruce')); sign(c, -8, 23, -5, ['屋顶由此去', '猫可以', '神甫不行'], 'west', 'spruce', 'black')
    # pigeons in the breach, and what one of them is sitting on
    x, y, z = -13.6, 19.03, -.45
    kit(c, x, y, z, [(-5, 0, -5, 5, 1.6, 5, 'hay_block'), (-5.4, 1, -5.4, 5.4, 2.6, -3.6, 'hay_block'), (-5.4, 1, 3.6, 5.4, 2.6, 5.4, 'hay_block'), (-5.4, 1, -3.6, -3.6, 2.6, 3.6, 'hay_block'), (3.6, 1, -3.6, 5.4, 2.6, 3.6, 'hay_block'), (-2.6, 1.6, -2, -1, 3, -.6, 'white_concrete'), (-2.4, 1.6, .8, -.8, 3, 2.2, 'white_concrete')], 15); F._i(c, x + .5, y + .16, z - .1, 'gold_nugget', .22, 30, True)
    F.dove(c, -11.2, 18.5, -.6, 200)
    # belfry: the great bell and two small ones
    for z in (-6, -2): c.fill(-14, 31, z, -8, 31, z, 'stripped_dark_oak_log[axis=x]')
    c.fill(-11, 31, -6, -11, 31, -2, 'stripped_dark_oak_log[axis=z]'); c.set(-11, 30, -4, 'dark_oak_fence')
    c.fill(-12, 27, -5, -10, 29, -3, 'barrier'); X.put(c, -10.5, 26.9, -3.5, X._bell(), extra='{%s}' % KEEP); c.click(-10.5, 26.3, -3.5, 'mac_bell', 2.9, 3.4)
    c.set(-13, 30, -4, S('bell', attachment='ceiling', facing='east')); c.set(-13, 31, -4, 'stripped_dark_oak_log[axis=z]'); c.set(-9, 30, -4, S('bell', attachment='ceiling', facing='east')); c.set(-9, 31, -4, 'stripped_dark_oak_log[axis=z]')
    c.set(-12, 31, -4, 'stripped_dark_oak_log[axis=x]'); c.set(-10, 31, -4, 'stripped_dark_oak_log[axis=x]')
    light(c, -12, 28, -6, 8); light(c, -10, 28, -2, 8)
    for q, (x, z, t) in {'n': (-10, -1, ('南：河对岸', '再南：大泽区')), 's': (-12, -7, ('北：林中有船', '再北：灰色的海')), 'e': (-14, -3, ('西：火车 香蕉', '再西：下雨')), 'w': (-8, -5, ('东：布恩迪亚家', '再东：来的路'))}.items():
        X.picture(c, x, 26, z, q, 'plaza_c_' + q, X.compass(t), 3, 1, .04, 0., extra='view_range:.8f')                     # what one sees from here
    for x, y, z, a in ((-13.4, 26, -1.6, 40), (-8.6, 26, -6.4, 200), (-12.2, 26, -.7, 120)): F.dove(c, x, y, z, a)
    for k in range(9): F._d(c, float(c.w.rng.uniform(-13.6, -7.6)), 26, float(c.w.rng.uniform(-6.6, -.4)), 'white_concrete', (.09, .008, .07), 40 * k, vr=.4)


def _building_site(c):
    """On top of the tower that ran out of money: scaffold, hoist, plans held down with bricks, and the best bench in town."""
    for x, z in ((9, -6), (9, -2), (13, -2)): c.fill(x, 9, z, x, 14, z, 'spruce_fence') if (x, z) != (9, -6) else c.fill(x, 9, z, x, 12, z, 'spruce_fence')
    for x in range(9, 14): c.set(x, 12, -2, sl('spruce')); c.set(x, 12, -1, sl('spruce')); x < 12 and c.set(x, 12, -3, sl('oak'))
    for z in range(-6, -2): c.set(8, 12, z, sl('spruce')) if c.is_air(8, 12, z) else None
    for d in (0, .55): A.slat(c, (10.2 + d, 9, -4.), (10.2 + d, 12.7, -2.9), 'stripped_oak_log', .07, .07, .8)
    for k in range(7): t = (k + .6) / 7.4; A.slat(c, (10.2, 9 + 3.7 * t, -4. + 1.1 * t), (10.75, 9 + 3.7 * t, -4. + 1.1 * t), 'stripped_oak_log', .05, .05, .8)
    # hoist over the street
    c.fill(13, 13, -2, 13, 15, -2, 'stripped_spruce_log'); A.slat(c, (13.5, 15.6, -3.4), (13.5, 16.4, 3.4), 'stripped_spruce_log', .22, .22, 1.2); A.slat(c, (13.5, 14.2, -1.4), (13.5, 16.1, .9), 'stripped_spruce_log', .14, .14, 1.2); A.rope(c, (13.5, 16.3, 3.2), (13.5, 7.4, 3.2), 0, 'stripped_oak_log', .06, 1, 1.2)
    kit(c, 13.5, 6.3, 3.2, [(-6, 0, -6, 6, 1, 6, 'spruce_planks'), (-6, 1, -6, 6, 9, -5, 'spruce_planks'), (-6, 1, 5, 6, 9, 6, 'spruce_planks'), (-6, 1, -5, -5, 9, 5, 'spruce_planks'), (5, 1, -5, 6, 9, 5, 'spruce_planks'), (-4.6, 1, -4.6, 4.6, 8, 4.6, 'bricks'), (-.4, 9, -.4, .4, 18, .4, 'stripped_oak_log')], 10, 1., 'view_range:1.2f')
    # bricks, lime, plan table under a cloth
    for x, z, h in ((8, -1, 2), (9, -1, 1), (13, -6, 2), (13, -5, 1)): c.fill(x, 9, z, x, 8 + h, z, 'bricks') if c.is_air(x, 9, z) else None; c.set(x, 9 + h, z, sl('brick')) if c.is_air(x, 9 + h, z) else None
    c.set(12, 9, -7, 'water_cauldron[level=1]'); kit(c, 11.4, 9, -6.4, [(-7, 0, -5, 7, 1.6, 5, 'spruce_planks'), (-6, 1.6, -4, 6, 3, 4, 'light_gray_concrete_powder'), (-2, 3, -2, 3, 4.6, 2, 'light_gray_concrete_powder')], 12)
    F.table(c, 11, 9, -4, 'south', 2, 1, 'spruce', 'trestle'); F._d(c, 11.9, 10.06, -3.5, 'light_blue_concrete', (1.3, .012, .8), 4); [F._d(c, 11.9 + dx, 10.075, -3.5 + dz, 'white_concrete', (a, .006, b), 4) for dx, dz, a, b in ((0, -.25, .9, .02), (0, .25, .9, .02), (-.45, 0, .02, .5), (.45, 0, .02, .5), (.1, 0, .02, .5), (-.3, .05, .2, .2))]; F._d(c, 11.35, 10.08, -3.75, 'bricks', (.24, .1, .13), 20); F._d(c, 12.45, 10.08, -3.2, 'bricks', (.24, .1, .13), 70)
    F.bench(c, 11, 9, -1, 'south', 2, 'plank'); bird(c, 8.6, 14.02, -7.4, 130, 'gray_wool', 'white_wool'); F._i(c, 9.6, 9.03, -5.2, 'iron_shovel', .7, 30, True); c.set(14, 9, -1, 'lantern') if c.is_air(14, 9, -1) else None; light(c, 11, 11, -4, 6)
    sign(c, 9, 9, -4, ['第二座塔 停工', '泥瓦匠都去', '挖金子了'], None, 'spruce', 'black', rot=12)


def _registers(c):
    """Where the names are kept, or were, before the moths."""
    c.fill(-13, 1, -28, -7, 6, -28, Q); c.clear(-13, 1, -27, -7, 6, -24); c.clear(-13, 1, -36, -7, 6, -29)
    c.door(-8, 1, -23, 'north', 'dark_oak'); c.door(-6, 2, -26, 'west', 'dark_oak'); c.set(-6, 1, -26, Q); c.set(-7, 1, -26, st('spruce', 'east')); c.door(-8, 1, -28, 'north', 'dark_oak', 'right')
    F.tiles(c, -13, -27, -7, -24, 0, 'diamond', None)
    paint(c, -13, -27, -7, -24, 1, 6, 'registers')
    for x in range(-13, -6, 2): c.fill(x, 6, -27, x, 6, -24, 'stripped_dark_oak_log[axis=z]')
    F.bookcase(c, -11, 1, -27, 'south', 4, 3, 'dark_oak', .6); F.bookcase(c, -13, 1, -25, 'east', 2, 3, 'dark_oak', .7); c.lectern(-11, 1, -24, 'north', '出生登记簿', '教堂司事', ['（此页被蛀）\n\n……雷里……诺……\n生于……月\n父：不……\n母：……见下页', '（下页也被蛀了）\n\n飞蛾注：\n此姓氏纸质较厚，\n墨水发甜。\n\n不必为此事睡不着。\n镇上叫这名字的\n只剩一条街。'])
    F.book_piles(c, -10, 1, -24, 1, 1, .9); F.book_piles(c, -13, 1, -24, 1, 1, .7); F.side_table(c, -9, 1, -24, 'north', thing='oil_lamp'); c.set(-10, 5, -26, 'iron_chain[axis=y]'); c.set(-10, 4, -26, 'lantern[hanging=true]'); light(c, -12, 3, -25, 8)
    g = c.w.rng
    for k in range(14): x, y, z = float(g.uniform(-12.6, -7.4)), float(g.uniform(1.6, 4.6)), float(g.uniform(-26.6, -23.4)); a = float(g.uniform(0, 360)); F._d(c, x, y, z, 'light_gray_wool', (.12, .012, .07), a, vr=.4)
    for k in range(9): F._i(c, float(g.uniform(-12.4, -8.4)), 1.01, float(g.uniform(-26, -23.6)), 'paper', .36, float(g.uniform(0, 360)), True)
    sign(c, -7, 3, -25, ['出生 一架', '死亡 一架', '蛾子 不限'], 'west'); cobweb(c, (-13, 5, -27), (-7, 5, -24)); lizard(c, -13, 4, -26, wall='e'); rat(c, -8.6, 1, -24.4, 130)


def _sacristy(c):
    """Vestments, chocolate and one rooster that no bishop knows about."""
    c.fill(-10, 3, -37, -10, 5, -37, 'yellow_stained_glass'); c.set(-10, 2, -36, 'air')
    F.tiles(c, -13, -36, -7, -29, 0, 'star')
    paint(c, -13, -36, -7, -29, 1, 6, 'sacristy')
    for z in (-35, -33, -31, -29): c.fill(-13, 6, z, -7, 6, z, 'stripped_dark_oak_log[axis=x]')
    F.wardrobe(c, -13, 1, -31, 'east', dresses=('purple', 'white', 'yellow')); F.chest_of_drawers(c, -13, 1, -34, 'east', w=3, mirror=True); F.trunk(c, -13, 1, -36, 'east')
    F.table_round(c, -10, 1, -33, cloth='white'); F.chair(c, -11, 1, -33, 'east', 'velvet', seat='purple'); F.chair(c, -9, 1, -32, 'west', 'cane', yaw=15)
    pa.put(c, -9.6, 1.95, -32.7, 'coffee_pot', 40, .32); [pa.put(c, x, 1.95, z, 'coffee_cup', a, .2) for x, z, a in ((-9.2, -32.3, 0), (-9.8, -32.2, 70), (-9.3, -32.8, 140))]
    # chocolate stove
    c.fill(-7, 1, -36, -7, 1, -35, 'bricks'); c.set(-8, 1, -36, 'bricks')
    kit(c, -6.5, 2, -34.5, [(-4, 0, -4, 4, 1, 4, 'iron_block'), (-3, 1, -3, 3, 7, 3, 'waxed_cut_copper'), (-3.4, 6.4, -3.4, 3.4, 7.2, 3.4, 'waxed_cut_copper'), (-2.6, 6.8, -2.6, 2.6, 7.3, 2.6, 'brown_concrete'), (-.4, 5, -.4, .4, 13, .4, 'stripped_oak_log')]); c.set(-8, 2, -36, 'brown_candle[candles=3,lit=true]')
    F.shelf(c, -7, 3, -35, 'west', ('cocoa_beans', 'sugar', 'milk_bucket')); F.shelf(c, -7, 3, -34, 'west', ('cocoa_beans', 'cocoa_beans', 'honey_bottle')); F.sack(c, -6.5, 1, -33.4, 'coffee', .95, 10)
    # the secret fighting cock, ash bowl, censer, collection bag
    c.set(-7, 1, -31, 'spruce_planks'); pb.put(c, -6.55, 2, -30.6, 'rooster_fighting', 90, .36); kit(c, -6.5, 2, -30.5, [(-7, 14, -7, 7, 15, 7, 'spruce_planks')] + [(x, 0, z, x + .5, 14, z + .5, 'stripped_spruce_log') for x in (-7, 6.5) for z in (-7, -3.6, -.2, 3.2, 6.5)] + [(x, 0, z, x + .5, 14, z + .5, 'stripped_spruce_log') for x in (-3.6, -.2, 3.2) for z in (-7, 6.5)])
    F._d(c, -6.6, 3.02, -30.4, 'purple_wool', (1.1, .04, .6), 90); pb.put(c, -8.5, 4.6 - .45, -30.5, 'censer', 0, .4)
    c.set(-11, 1, -29, 'dark_oak_planks'); F._i(c, -10.6, 2.02, -28.6, 'gold_nugget', .3, 0, True); kit(c, -10.4, 2, -28.4, [(-2.5, 0, -2, 2.5, 3.4, 2, 'red_wool'), (-1, 3.4, -.8, 1, 4.4, .8, 'gold_block')], 15); c.set(-12, 1, -29, 'barrel[facing=up]'); c.set(-13, 1, -29, 'barrel[facing=north]'); c.set(-12, 2, -29, 'red_candle[candles=2,lit=true]')
    F.crucifix(c, -11, 3, -36, 'south', 1.)
    c.set(-10, 5, -32, 'iron_chain[axis=y]'); c.set(-10, 4, -32, 'lantern[hanging=true]'); light(c, -12, 4, -35, 8); light(c, -8, 4, -34, 8); light(c, -12, 4, -30, 8); c.fill(-11, 1, -31, -9, 1, -31, 'red_carpet')
    sign(c, -12, 3, -29, ['弥撒前 一杯', '上升前 两杯', '募捐前 随意'], 'north'); sign(c, -7, 3, -31, ['此处没有斗鸡', '请不要喂它'], 'west')


def _crypt_hall(c):
    c.clear(7, 1, -28, 13, 6, -24); c.clear(7, 1, -36, 13, 6, -30); c.fill(7, 1, -29, 13, 6, -29, Q)
    c.door(8, 1, -23, 'north', 'dark_oak'); c.door(6, 2, -26, 'east', 'dark_oak'); c.set(6, 1, -26, Q); c.set(7, 1, -26, st('spruce', 'west')); c.door(7, 1, -29, 'north', 'spruce')
    F.tiles(c, 7, -28, 13, -24, 0, 'brick', None)
    paint(c, 7, -28, 13, -24, 1, 6, 'crypthall')
    for x in (8, 10, 12): c.fill(x, 6, -28, x, 6, -24, 'stripped_dark_oak_log[axis=z]')
    # the well of the stair: down east, round, and back west under the floor
    c.fill(7, -7, -27, 14, -1, -24, 'stone_bricks'); c.fill(9, -7, -29, 14, -1, -27, 'stone_bricks')
    for i in range(4): c.clear(9 + i, 1 - i, -28, 9 + i, 1, -27); c.fill(9 + i, -i, -28, 9 + i, -i, -27, st('stone_brick', 'west'))
    c.clear(13, -3, -28, 13, 0, -27); c.fill(13, -4, -28, 13, -4, -27, 'polished_andesite')
    c.clear(7, -5, -26, 13, -2, -25); c.fill(7, -6, -26, 13, -6, -25, 'polished_tuff'); c.set(13, -5, -26, st('stone_brick', 'north')); c.set(13, -5, -25, 'air'); c.set(13, -4, -26, 'air')
    c.fill(9, 1, -26, 13, 1, -26, 'dark_oak_fence'); c.set(9, 2, -26, 'white_candle[candles=2,lit=true]')
    X.picture(c, 12, 3, -28, 's', 'plaza_b_crypt', X.placard('墓位价目', ['靠墙 一头猪', '过道 两只鸡', '主教旁 面议', '活人 半价'], 2, 3), 2, 3, .05, 0., ('dark_oak_planks', .1, .1)); F._d(c, 7.4, 1, -24.5, 'dark_oak_planks', (.5, 1.9, .16), 12); F._d(c, 7.42, 1.4, -24.42, 'gold_block', (.26, .06, .17), 12); F._d(c, 7.42, 1.2, -24.42, 'gold_block', (.06, .5, .17), 12); F._d(c, 7.95, 1, -24.35, 'spruce_planks', (.42, 1.2, .14), -6)
    F.desk(c, 11, 1, -24, 'north', 'dark_oak', ()); F.shelf_row(c, 11, 3, -24, 'north', 3, 1, 'dark_oak', ('white_candle', 'skeleton_skull', 'glass_bottle', 'bone')); c.set(13, 1, -24, 'decorated_pot[facing=west]')
    F.oil_lamp(c, 12.4, 2.05, -23.5); F._i(c, 11.2, 2.07, -23.6, 'writable_book', .5, 200, True); F._i(c, 10.5, 2.06, -23.5, 'feather', .3, 60, True); [F._d(c, 10.2 + .12 * k, 2.05 + .03 * (k % 2), -23.35, 'gold_block' if k % 2 else 'iron_block', (.05, .03, .16), 40 * k) for k in range(5)]
    F.chair(c, 11, 1, -25, 'south', 'hide'); P.put(c, 11.5, 1.52, -24.6, 'townsman_a', 8, sit=True, pitch=38, hand=False)
    for k in (0, 1): A.slat(c, (9.6 + k * .3, 1, -23.4), (9.7 + k * .3, 2.7, -23.05), 'stripped_oak_log', .05, .05, .5); F._d(c, 9.6 + k * .3, 1, -23.4, 'iron_block', (.22, .3, .04), 0)
    c.set(10, 5, -25, 'iron_chain[axis=y]'); c.set(10, 4, -25, 'lantern[hanging=true]'); light(c, 12, 4, -27, 6); sign(c, 13, 2, -25, ['地下墓室', '预订处', '首位顾客未到'], 'west')
    for z in (-26, -25): c.set(6, -1, z, 'stone_bricks')


def _last_priest(c):
    """The end of the line: an old man in a hammock, rats, lizards, and rain that has got in."""
    g = c.w.rng; c.mix(7, 0, -36, 13, 0, -30, {'spruce_planks': 6, 'dark_oak_planks': 1, 'packed_mud': 1})
    paint(c, 7, -36, 13, -30, 1, 6, 'lastpriest')
    for z in (-36, -34, -32, -30): c.fill(7, 6, z, 13, 6, z, 'stripped_spruce_log[axis=x]')
    F.hammock(c, 10, 1, -33, 'south', 'white', 5.6); P.put(c, 10.3, 1.62, -32.6, 'father_nicanor', 10, sit=True, hand=False)
    F.side_table(c, 12, 1, -35, 'west', kind='crate', thing='oil_lamp'); [F._d(c, x, 1, z, k, (.13, .3, .13)) for x, z, k in ((12.2, -33.6, 'green_stained_glass'), (12.5, -33.8, 'brown_stained_glass'), (11.9, -33.9, 'light_blue_stained_glass'))]
    F.bookcase(c, 8, 1, -36, 'south', 2, 2, 'spruce', .8, False); F.book_piles(c, 10, 1, -36, 1, 1, .6); pa.put(c, 8.6, 1, -31.4, 'chamberpot', 30, .38); c.set(13, 1, -30, 'water_cauldron[level=2]')
    c.emit(13.5, 6., -29.5, 'dripping_water', (.05, 0, .05), 0, 1, 30, 14); c.set(13, 0, -33, 'moss_block'); c.set(13, 1, -33, 'moss_carpet'); c.set(12, 0, -31, 'grass_block'); c.set(12, 1, -31, 'fern'); c.set(9, 0, -34, 'grass_block'); c.set(9, 1, -34, 'wildflowers[flower_amount=2]')
    F.crucifix(c, 13, 3, -34, 'west', .9); F.chair(c, 8, 1, -34, 'east', 'hide', yaw=20); P.put(c, 8.6, 1, -32.2, 'aureliano_babilonia', -60)
    for x, y, z, s in ((7, 3, -35, 'e'), (13, 4, -32, 'w'), (11, 4, -36, 's'), (12, 2, -30, 'n')): lizard(c, x, y, z, wall=s, m=('lime_terracotta', 'green_terracotta')[y % 2])
    rat(c, 11.3, 1, -34.8, 200); rat(c, 9.4, 1, -30.4, 80); rat(c, 12.6, 1.9, -34.2, 10); cobweb(c, (7, 5, -36), (13, 5, -36), (13, 5, -30)); c.set(11, 5, -31, 'iron_chain[axis=y]'); c.set(11, 4, -31, 'lantern[hanging=true]'); light(c, 9, 4, -35, 7)
    sign(c, 9, 3, -30, ['关节炎值班', '告解请大声', '蜥蜴优先'], 'north', 'spruce', 'black'); sign(c, 7, 3, -34, ['从前有条街', '就叫这个名字', '此外查无此人'], 'east', 'spruce', 'black')


def _crypt(c):
    """Dug for bishops who never came."""
    c.mix(-14, -7, -36, 6, -1, -24, {'stone_bricks': 6, 'cracked_stone_bricks': 1, 'mossy_stone_bricks': 1, 'tuff_bricks': 1}, only=['stone', 'granite', 'andesite', 'tuff', 'dirt', 'cobblestone', 'mossy_cobblestone', 'stone_bricks', 'air', 'polished_andesite', 'coarse_dirt', 'grass_block'])
    c.clear(-5, -5, -35, 5, -2, -25); c.shape(-5, -6, -35, 5, -6, -25, lambda x, y, z: (x + z) % 2 == 0, 'polished_deepslate'); c.shape(-5, -6, -35, 5, -6, -25, lambda x, y, z: (x + z) % 2 == 1, 'polished_tuff')
    c.clear(6, -5, -26, 6, -3, -25); c.set(6, -3, -26, st('stone_brick', 'north', 'top')); c.set(6, -3, -25, st('stone_brick', 'south', 'top')); c.set(6, -2, -26, 'stone_bricks'); c.set(6, -2, -25, 'stone_bricks'); c.fill(6, -6, -26, 6, -6, -25, 'polished_tuff')
    for z in (-35, -25): c.fill(-5, -2, z, 5, -2, z, st('stone_brick', 'north' if z < -30 else 'south', 'top'))
    for x in (-5, 5): c.fill(x, -2, -34, x, -2, -26, st('stone_brick', 'west' if x < 0 else 'east', 'top'))
    for x in (-2, 2):
        for z in (-32, -28):
            c.fill(x, -5, z, x, -3, z, 'polished_tuff'); c.set(x, -5, z, 'chiseled_tuff'); c.set(x, -2, z, 'chiseled_stone_bricks')
            for dx, dz, f in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')): c.set(x + dx, -2, z + dz, st('stone_brick', f, 'top'))
    # the bishop's tomb, empty
    c.fill(0, -5, -34, 0, -5, -33, 'barrier'); X.put(c, .5, -5, -33.4, X._tomb(), extra='{view_range:.9f}'); light(c, 0, -3, -33, 9)
    sign(c, 2, -4, -35, ['主教之墓 空', '信写了两百封', '他还没有来'], 'south', 'dark_oak', 'white')
    for x in (-3, 3): c.set(x, -5, -35, 'polished_blackstone_wall'); c.set(x, -4, -35, 'white_candle[candles=3,lit=true]')
    # niches in the walls: reserved, unpaid, moved out
    for i, z in enumerate((-33, -30, -28)):
        for y in (-5, -4):
            c.set(6, y, z, 'air'); c.set(7, y, z, 'stone_bricks')
        c.set(6, -5, z, ('chiseled_stone_bricks', sl('stone_brick'), 'skeleton_skull[rotation=4]')[i]); 
    for z in (-33, -28): c.set(-6, -4, z, 'air'); c.set(-7, -4, z, 'stone_bricks'); c.set(-6, -4, z, ('skeleton_skull[rotation=12]' if z == -33 else 'white_candle[candles=4,lit=true]'))
    X.wall(c, -5, -5, -25, 'e', 11, 3, X.d_crypt, 'crypt', 32, 3); X.wall(c, 5, -5, -35, 'w', 11, 3, X.d_crypt, 'crypt', 32, 1)
    sign(c, 5, -3, -30, ['已预订', '订金 两只母鸡', '本人仍健在'], 'west'); sign(c, 5, -3, -33, ['本镇开头那些年', '没有人死', '此处用来晾药'], 'west'); sign(c, -5, -3, -28, ['往西 骨殖间', '往东 出口', '往下 不行'], 'east')
    A.rope(c, (5.2, -2.4, -26.6), (5.2, -2.4, -33.4), .3, 'stripped_oak_log', .04, 6, .6); [F._d(c, 5.2, -2.95 - .05 * (k % 2), -27.2 - k * .8, ('green_wool', 'yellow_terracotta', 'brown_wool')[k % 3], (.22, .5, .22), 20 * k) for k in range(8)]
    # the hole of the treasure hunters
    c.clear(-4, -6, -27, -3, -6, -26); c.fill(-4, -8, -27, -3, -8, -26, 'dirt'); c.clear(-4, -7, -27, -3, -7, -26); c.set(-4, -7, -26, 'coarse_dirt'); c.set(-5, -5, -26, 'coarse_dirt'); c.set(-5, -5, -25, 'gravel'); c.set(-4, -5, -25, sl('mud_brick')); A.slat(c, (-2.4, -5, -25.4), (-2.1, -3.6, -24.8), 'stripped_oak_log', .06, .06, .5)
    F._d(c, -2.45, -5, -25.5, 'iron_block', (.26, .32, .05), 30); sign(c, -2, -5, -25, ['找金子的留言', '这里没有', '下一位别挖了'], None, 'spruce', 'black', rot=2)
    for z in (-34, -30, -26): c.set(0, -2, z, 'lantern[hanging=true]'); 
    light(c, -4, -3, -31, 9); light(c, 4, -3, -29, 9); light(c, -4, -3, -26, 8); light(c, 3, -3, -34, 9); light(c, 10, -3, -26, 6); c.set(8, -3, -26, 'air'); c.set(9, -2, -25, 'lantern[hanging=true]')
    # bone room
    c.clear(-13, -5, -33, -8, -2, -27); c.fill(-13, -6, -33, -8, -6, -27, 'packed_mud'); c.mix(-13, -6, -33, -8, -6, -27, {'packed_mud': 4, 'coarse_dirt': 1, 'polished_tuff': 2}); c.clear(-7, -5, -31, -6, -3, -30); c.fill(-7, -6, -31, -6, -6, -30, 'polished_tuff')
    for z in (-31, -30): c.set(-6, -3, z, st('stone_brick', 'north' if z == -31 else 'south', 'top')); c.set(-7, -3, z, st('stone_brick', 'north' if z == -31 else 'south', 'top'))
    paint(c, -13, -33, -8, -27, -5, 4, 'bones'); c.fill(-12, -5, -33, -9, -5, -33, 'stone_brick_slab'); [c.set(x, -4, -33, m) for x, m in ((-12, 'white_candle[candles=3,lit=true]'), (-11, 'skeleton_skull[rotation=8]'), (-10, 'skeleton_skull[rotation=7]'), (-9, 'white_candle[candles=2,lit=true]'))]
    # a chest of someone who carried her parents about in a bag
    c.set(-10, -5, -27, 'barrel[facing=up]'); kit(c, -9.5, -4, -26.5, [(-3, 0, -2.6, 3, 4, 2.6, 'brown_wool'), (-1.2, 4, -1.2, 1.2, 5.6, 1.2, 'brown_wool'), (-3.8, 4.4, -.4, -2.6, 5, .4, 'bone_block')], 20)
    sign(c, -11, -3, -27, ['会响的布袋', '主人是个女孩', '爱吃土 已领走'], 'north', 'spruce', 'black'); c.set(-10, -2, -30, 'lantern[hanging=true]'); rat(c, -9.6, -5, -28.6, 200); cobweb(c, (-13, -2, -27), (-8, -2, -33), (-5, -3, -35))


# ================================================================== the best corner of the plaza
# local frame: x 0 = street front (east), house runs west to x -24; z 0 = north wall, south to z 22; y 0 = floor block, ground is -1
OX, OY, OZ = -64, 70, -58
VERGE = [(-59, -51), (-47, -43), (-27, -18), (-6, -5)]        # raised pieces of pavement along the north edge of the plaza (x ranges)


def _verge(x): return 70 if x == -63 or any(a <= x <= b for a, b in VERGE) else 69


BLOOD = [(OX + x, OY + 1, OZ + 4) for x in range(-14, -9)] + [(OX + x, OY + 1, OZ + 4) for x in (-8, -7, -6)] + [(OX - 6, OY + 1, OZ + z) for z in (3, 2, 1)] + [(OX + x, OY + 1, OZ + 1) for x in range(-5, 0)] \
    + [(x, _verge(x) + 1, -57) for x in range(-63, 1)]


def rabbit(c, x, y, z, yaw=0):
    """Rabbit hung by its hind feet; y = the hook."""
    b, k = 'brown_wool', 'white_wool'
    kit(c, x, y, z, [(-.4, -2, -.4, .4, 0, .4, 'stripped_oak_log'), (-1.2, -5, -.6, -.2, -1.6, .6, b), (.2, -5, -.6, 1.2, -1.6, .6, b), (-1.7, -10.5, -1.3, 1.7, -4.6, 1.3, b), (-1, -10, 1.2, 1, -5.4, 1.6, k), (-1.2, -13.2, -1.1, 1.2, -10.4, 1.3, b), (-1.1, -16.4, -.6, -.3, -13, .2, b), (.3, -16.2, -.6, 1.1, -13, .2, b), (-.5, -4.8, -1.9, .5, -3.8, -1.1, k)], yaw)


def boots(c, x, y, z, yaw=0):
    kit(c, x, y, z, [(-3, 0, -2, -.6, 6.4, .6, 'brown_terracotta'), (-3, 0, -2, -.6, 1.8, 3, 'brown_terracotta'), (.7, 0, -2.6, 3.1, 6.2, 0, 'brown_terracotta'), (.7, 0, -2.6, 3.1, 1.8, 2.4, 'brown_terracotta'), (-3.1, 5.6, -2.1, -.5, 6.6, .7, 'black_terracotta'), (.6, 5.4, -2.7, 3.2, 6.4, .1, 'black_terracotta')], yaw)


def shotgun(c, p, q):
    """Double-barrelled gun from the butt p to the muzzle q."""
    p, q = np.array(p, float), np.array(q, float); m = p + (q - p) * .36
    A.slat(c, p, m, 'stripped_dark_oak_log', .06, .11, .6); [A.slat(c, m + [d, 0, 0], q + [d, 0, 0], 'polished_blackstone', .035, .04, .6) for d in (-.022, .022)]


def _wild(c, cells, rng):
    """Floor boards gone, soil and flowers instead."""
    for x, z in cells:
        c.set(x, 0, z, 'grass_block' if rng.random() < .6 else 'rooted_dirt'); c.set(x, -1, z, 'dirt'); r = rng.random()
        if not c.is_air(x, 1, z): continue
        if r < .42: c.set(x, 1, z, 'wildflowers[flower_amount=%d,facing=%s]' % (rng.integers(1, 5), ('north', 'south', 'east', 'west')[rng.integers(4)]))
        elif r < .56: c.set(x, 1, z, 'short_grass')
        elif r < .66: c.set(x, 1, z, 'fern')
        elif r < .74: c.set(x, 1, z, ('oxeye_daisy', 'dandelion', 'cornflower', 'poppy')[rng.integers(4)])


def rebeca(w):
    c = w.frame(OX, OY, OZ); g = w.rng
    c.clear(-24, 0, 0, 1, 16, 22); c.fill(-24, -1, 0, 0, -1, 22, 'dirt'); c.fill(-24, 0, 0, 0, 0, 22, 'spruce_planks')
    new, old = 'turquesa', 'cal_tierra'
    A.wall(c, 0, 0, 0, 22, 0, 7, 'cal', new, 0., 'e', plinth=2); c.replace(0, 2, 0, 0, 6, 22, ['cyan_terracotta', 'white_terracotta', 'packed_mud', 'mud_bricks'], 'stripped_warped_hyphae'); A.wall(c, -24, 0, 0, 0, 0, 7, 'cal', old, .95, 'n', plinth=2); A.wall(c, -24, 0, -24, 22, 0, 7, 'cal', old, 1., 'w', plinth=1); A.wall(c, -10, 22, 0, 22, 0, 7, 'cal', old, .9, 's', plinth=1); A.wall(c, -24, 22, -17, 22, 0, 7, 'cal', old, .9, 's', plinth=1)
    # the painters got this far: a slanting edge on the north side, with three trial colours beyond it
    s = A.scheme(new)
    for x in range(-24, 1):
        for y in range(0, 7):
            e = -7.2 - .55 * y + 1.1 * math.sin(y * 1.7)
            if x > e: c.set(x, y, 0, s.plinth.b if y < 2 else s.body[-1])
    for k, m in enumerate(('yellow_terracotta', 'pink_terracotta', 'lime_terracotta')): c.set(-16 - 2 * k, 3, 0, m); c.set(-16 - 2 * k, 4, 0, m)
    c.replace(-24, 0, 0, -9, 1, 0, [q for q in ('mud_bricks', 'packed_mud', 'cobblestone')], {'mossy_cobblestone': 2, 'mud_bricks': 3, 'packed_mud': 3})
    # inner walls
    def P_(x0, z0, x1, z1):
        ys, zs, xs = np.mgrid[0:7, z0:z1 + 1, x0:x1 + 1]; t = A.noise(xs, ys, zs, (3.4, 2.4, 3.4), 41)
        c.paint(xs.ravel(), ys.ravel(), zs.ravel(), lambda a, b, d: np.where(t.ravel() > .74, S('packed_mud'), np.where(t.ravel() > .66, S('white_terracotta'), S('mushroom_stem'))))
    P_(-9, 1, -9, 21); P_(-17, 1, -17, 8); P_(-23, 8, -10, 8); P_(-8, 9, -1, 9); P_(-8, 16, -1, 16); P_(-23, 12, -18, 12); P_(-18, 12, -18, 21); P_(-23, 18, -18, 18)
    # openings
    A.door(A.face(c, 0, 1, 2, 'e'), 2, 4, new, 'lattice', 'stairs', step=False)
    for x, z, a, b in ((.24, 1.46, .16, .2), (.33, 1.56, .2, .14), (.4, 1.42, .2, .16), (.52, 1.5, .24, .22), (.62, 1.38, .12, .1), (.68, 1.54, .22, .18), (.8, 1.46, .2, .2), (.86, 1.62, .1, .08), (.93, 1.5, .16, .24)): F._d(c, x, 1.004, z, 'nether_wart_block', (a, .008, b))          # over the threshold, where the door leaves no room for the dust
    for z in (7, 13, 19): A.window_reja(A.face(c, 0, 2, z, 'e'), 2, 3, new, 'wood')
    A.window_reja(A.face(c, -12, 2, 0, 'n'), 2, 3, old, 'wood')
    for x, z, f, k, h in ((-9, 4, 'west', 'dark_oak', 'left'), (-3, 9, 'south', 'spruce', 'left'), (-5, 16, 'south', 'spruce', 'right'), (-9, 10, 'west', 'spruce', 'left'), (-14, 8, 'south', 'dark_oak', 'left'), (-20, 8, 'south', 'spruce', 'left'), (-21, 12, 'south', 'spruce', 'left'), (-18, 20, 'west', 'spruce', 'right'), (-18, 15, 'west', 'spruce', 'left')): c.door(x, 1, z, f, k, h)
    # ceilings, roof with a hole over the dining room
    c.fill(-23, 5, 1, -1, 5, 21, 'spruce_planks'); c.clear(-17, 5, 12, -10, 5, 21); c.fill(-9, 5, 9, -9, 6, 22, 'mushroom_stem')
    for x in range(-23, 0, 3): c.fill(x, 5, 9, x, 5, 11, 'stripped_spruce_log[axis=z]') if x < -9 else None
    A.roof(c, [(-24, -1, 1, 12), (-10, -1, 1, 22), (-24, 8, -17, 22)], 6, 'teja_vieja', .5, wear=.6, eave='spruce')
    for x in (-10, -13, -16): c.fill(x, 1, 11, x, 4, 11, 'spruce_fence'); c.set(x, 0, 11, 'cobblestone')
    c.fill(-17, 0, 9, -10, 0, 11, 'polished_granite'); c.fill(-23, 0, 9, -18, 0, 11, 'polished_granite'); c.mix(-23, 0, 9, -10, 0, 11, {'polished_granite': 6, 'mossy_cobblestone': 1, 'packed_mud': 1})
    hole = lambda x, z: ((x + 4) / 2.6) ** 2 + ((z - 19) / 1.9) ** 2 <= 1 + .3 * math.sin(x * 2 + z)
    for x in range(-8, 0):
        for z in range(17, 22):
            if hole(x, z): c.clear(x, 5, z, x, 12, z)
    # yard wall on the south
    for x in range(-16, -10): c.fill(x, 0, 22, x, 2 + (x * 7 % 3 == 0), 22, 'mud_bricks'); c.set(x, 3 + (x * 7 % 3 == 0), 22, sl('mud_brick'))
    _pavement(c, g); _parlour(c, g); _shot(c, g); _hunting(c, g); _recluse(c, g); _flowers(c, g); _rabbit_kitchen(c, g); _wash(c, g); _yard(c, g); _painters(c, g)


def _pavement(c, g):
    for z in range(0, 23): c.set(1, 0, z, ('stone_bricks', 'polished_andesite', 'cracked_stone_bricks', 'andesite')[int(g.integers(4))])
    c.set(1, 0, 1, 'stone_bricks')
    for z in range(0, 23):
        if z != 1: c.set(2, 0, z, st('stone_brick', 'west') if z in (0, 2, 3, 9, 10, 16) else 'air')


def _parlour(c, g):
    """She was going to have visitors here. Forty years ago."""
    F.tiles(c, -8, 1, -1, 8, 0, 'sun', 'polished_blackstone')
    paint(c, -8, 1, -1, 8, 1, 4, 'parlour')
    _wild(c, [(-2, 6), (-1, 6), (-1, 7), (-2, 7), (-1, 5), (-3, 7), (-7, 7), (-8, 7), (-8, 8)], g)
    for x in (-7, -4, -1): c.fill(x, 5, 1, x, 5, 8, 'stripped_spruce_log[axis=z]')
    F.sofa(c, -4, 1, 8, 'north', 3, 'gray'); F._d(c, -3.2, 1.55, 7.6, 'light_gray_wool', (.7, .05, .6), 25); F._d(c, -4.4, 1.5, 8.2, 'hay_block', (.3, .12, .25), 40)
    F.table_round(c, -3, 1, 5, cloth='white'); kit(c, -2.5, 1.95, 5.5, [(-4, 0, -4, 4, .4, 4, 'mushroom_stem'), (-1.5, .4, -1.5, 1.5, 3, 1.5, 'light_gray_concrete')]); pb.put(c, -2.2, 1.97, 5.3, 'candlestick', 0, .2); F._i(c, -2.8, 1.97, 5.7, 'paper', .3, 30, True); F._i(c, -2.6, 1.99, 5.25, 'paper', .3, 80, True)
    F.chair(c, -2, 1, 4, 'south', 'cane', yaw=20); F.chair(c, -4, 1, 5, 'east', 'cane', yaw=-10)
    # the pier glass in mourning, the frame she stopped embroidering, letters to the bishop
    F.mirror_wall(c, -8, 1, 6, 'east', 1, 10, 'gold_block', 28); board(A.face(c, -8, 1, 6, 'e'), -.08, .8, 1.08, 2.5, 'black_wool', .04, .09)
    F.side_table(c, -8, 1, 6, 'east', thing=None); F._d(c, -7.6, 1.95, 6.4, 'white_concrete', (.4, .14, .3), 15); F._d(c, -7.55, 2.09, 6.45, 'white_terracotta', (.36, .08, .28), 40); F._d(c, -7.3, 1.95, 6.75, 'polished_blackstone', (.1, .1, .1))
    F.chest_of_drawers(c, -8, 1, 2, 'east', w=2, items=False); F._d(c, -7.5, 2., 2.4, 'mushroom_stem', (.7, .02, .9))
    kit(c, -7.4, 2.02, 2.4, [(-2, 0, -2, 2, 3, 2, 'blue_terracotta'), (-.4, 3, -.4, .4, 9, .4, 'stripped_oak_log'), (-1.4, 7, .2, -.2, 10, .8, 'brown_terracotta'), (.6, 8, -.6, 1.6, 10.5, 0, 'brown_terracotta')])
    # coins for the painters, out of circulation for years
    c.set(-1, 1, 4, 'barrel[facing=up]'); [F._i(c, -.5 + .2 * math.cos(k), 2.01 + .012 * (k % 3), 4.5 + .2 * math.sin(k * 1.9), 'iron_nugget', .22, 40 * k, True) for k in range(7)]
    A.rope(c, (-4, 4.98, 4.5), (-4, 4.2, 4.5), 0, 'black_concrete', .04, 1, .6); kit(c, -4, 3.9, 4.5, [(-7, 0, -.6, 7, 1, .6, 'gold_block'), (-.6, 0, -7, .6, 1, 7, 'gold_block'), (-7, 1, -.5, -6, 4, .5, 'white_concrete'), (6, 1, -.5, 7, 3, .5, 'white_concrete'), (-.5, 1, 6, .5, 3.6, 7, 'white_concrete'), (-.5, 1, -7, .5, 2, -6, 'white_concrete')], 25); cobweb(c, (-4, 4, 4), (-8, 4, 8), (-1, 4, 8), (-1, 4, 1), (-3, 3, 8), (-8, 3, 5))
    cobweb(c, (-9, 3, 4), (-3, 3, 9)); light(c, -4, 3, 6, 11); light(c, -6, 3, 3, 11); c.set(-3, 2, 5, 'light[level=12]'); X.put(c, -6.6, 1, 6.5, X._letters(), 30, 1.1); X.put(c, -7.4, 2.02, 3.5, X._letters(), 100, .62); lizard(c, -1, 3, 6, wall='w'); lizard(c, -5.4, 1, 6.4, 40); c.set(-8, 1, 1, 'decorated_pot[facing=south]')
    sign(c, -1, 3, 5, ['粉刷费已付', '硬币已停用', '诚意还能用'], 'west', 'spruce', 'black')
    sign(c, -8, 3, 7, ['寄给主教的信', '第二百封', '没有回音'], 'east', 'spruce', 'black')


def _shot(c, g):
    """The bedroom, a little after the shot. Everything clean, everything in place, nobody knows a thing."""
    F.tiles(c, -16, 1, -10, 7, 0, 'diamond', 'polished_granite')
    paint(c, -16, 1, -10, 7, 1, 4, 'shot')
    for x in (-15, -13, -11): c.fill(x, 5, 1, x, 5, 7, 'stripped_dark_oak_log[axis=z]')
    F.bed_canopy(c, -16, 1, 5, 'east', 'dark_oak', 'white', 'red', 'white')
    F.curtains(c, -13, 1, 1, 'south', 4, 3, 'red', .5); F.wardrobe(c, -10, 1, 6, 'west', dresses=('white', 'white', 'yellow'))
    F.rug(c, -14, 5, -12, 6, 1, 'wayuu', 'stripes')
    boots(c, -12.6, 1, 3.1, 160); kit(c, -11.8, 1, 2.6, [(-3, 0, -1, 3, .8, 1, 'brown_terracotta'), (-2.4, 0, 1.4, 2.4, .8, 3.2, 'brown_terracotta')], 40)                          # boots, gaiters
    F.chair(c, -15, 1, 1, 'south', 'hide'); F._d(c, -14.5, 1.52, 1.6, 'white_wool', (.42, .06, .4), 15); F._d(c, -14.6, 1.58, 1.7, 'brown_terracotta', (.5, .05, .07), 50)
    shotgun(c, (-13.6, 1.72, 5.7), (-14.9, 1.78, 5.2)); shotgun(c, (-10.35, 1.02, 1.35), (-10.12, 2.5, 1.1)); c.emit(-14.9, 1.9, 5.2, 'smoke', (.05, .02, .05), .003, 1, 14, 20)
    for z in (3, 5): c.emit(-12.5, 2.2, z + .5, 'white_ash', (1.6, .8, 1.), 0, 1, 10, 14)
    for k, x in enumerate((-11.1, -10.75, -10.4)): rabbit(c, x + .1, 3.5 - .1 * k, 7.8, 180 + 12 * k)
    A.slat(c, (-11.5, 3.5, 7.86), (-10.05, 3.5, 7.86), 'stripped_oak_log', .06, .06, .6)
    F.side_table(c, -16, 1, 3, 'east', thing='oil_lamp'); c.set(-16, 2, 3, 'light[level=11]')
    c.set(-13, 4, 4, 'lantern[hanging=true]'); light(c, -11, 3, 2, 8); light(c, -14, 3, 7, 8)
    F.washbasin(c, -10, 1, 2, 'west')
    sign(c, -15, 3, 7, ['枪 没有开过', '伤 没有找到', '火药味 洗不掉'], 'north', 'dark_oak', 'white')


def _hunting(c, g):
    """Guns, skins, traps, and the deeds of all the land he could see from his horse."""
    c.fill(-23, 0, 1, -18, 0, 7, 'packed_mud'); c.mix(-23, 0, 1, -18, 0, 7, {'packed_mud': 5, 'mud_bricks': 2, 'coarse_dirt': 1})
    paint(c, -23, 1, -18, 7, 1, 4, 'hunting')
    for z in (2, 4, 6): c.fill(-23, 5, z, -18, 5, z, 'stripped_spruce_log[axis=x]')
    F.desk(c, -21, 1, 1, 'south', 'dark_oak', ('oil_lamp',)); F.chair(c, -21, 1, 2, 'north', 'hide'); c.set(-20, 2, 1, 'light[level=11]')
    for k, (x, y) in enumerate(((-22.6, 2.5), (-21.9, 2.3), (-21.1, 2.6), (-20.4, 2.35), (-19.7, 2.55), (-19., 2.3), (-21.5, 3.2), (-20.2, 3.25))): F._d(c, x + .1, y, 1.05, ('mushroom_stem', 'white_concrete', 'smooth_sandstone')[k % 3], (.5, .62, .02)); F._d(c, x + .2, y + .08, 1.065, 'red_concrete', (.1, .1, .02)); [F._d(c, x + .08, y + .25 + .1 * j, 1.064, 'gray_concrete', (.34 - .06 * j, .025, .012)) for j in range(3)]
    F.rug(c, -22, 4, -20, 5, 1, kind='hide')
    X.put(c, -18.02, 1.35, 4.6, X._jaguar(), 90, .92); X.put(c, -18.02, 2.6, 2.4, X._antlers(), 90, .9); X.put(c, -22.98, 2.05, 4.6, X._gunrack(), 270, .95)
    for x, z in ((-22.5, 6.4), (-21.7, 6.8)): kit(c, x, 1, z, [(-5, 0, -3, 5, .8, -2.2, 'iron_block'), (-5, 0, 2.2, 5, .8, 3, 'iron_block'), (-5, 0, -3, -4.2, .8, 3, 'iron_block'), (4.2, 0, -3, 5, .8, 3, 'iron_block'), (-1, 0, -3, 1, 1.4, 3, 'iron_block')] + [(k, .8, -2.8, k + .6, 1.9, -2.4, 'iron_block') for k in (-3, -1.6, 1, 2.4)], 30 * z)
    c.set(-23, 1, 1, 'barrel[facing=up]'); c.set(-23, 1, 2, 'barrel[facing=east]'); c.set(-18, 1, 6, 'hay_block'); F._d(c, -17.6, 2, 6.5, 'brown_terracotta', (.5, .3, .8), 0); F._d(c, -17.6, 2.3, 6.2, 'brown_terracotta', (.3, .2, .16)); F._d(c, -17.6, 2.26, 6.86, 'brown_terracotta', (.4, .26, .12)); c.set(-20, 4, 4, 'lantern[hanging=true]'); light(c, -22, 3, 6, 7)
    sign(c, -18, 3, 2, ['地契说明', '目力所及皆我地', '近视者面议'], 'west', 'spruce', 'black'); c.lectern(-18, 1, 1, 'west', '地契总册', '何塞·阿尔卡蒂奥', ['第一块：\n从墓地到河边。\n\n第二块：\n从河边到墓地。\n\n第三块：\n剩下的。', '邻居异议：\n本人带狗去谈过，\n邻居已无异议。\n\n镇长阿尔卡蒂奥盖章。\n印泥是新的。'])


def _recluse(c, g):
    """Where she still sits. The pistol is older than most of the people she would like to shoot."""
    c.mix(-8, 0, 10, -1, 0, 15, {'spruce_planks': 5, 'dark_oak_planks': 2, 'packed_mud': 1})
    paint(c, -8, 10, -1, 15, 1, 4, 'recluse')
    for x in (-7, -5, -3, -1): c.fill(x, 5, 10, x, 5, 15, 'stripped_spruce_log[axis=z]')
    _wild(c, [(-8, 13), (-8, 14), (-7, 14), (-1, 14), (-1, 15), (-2, 15), (-1, 10)], g)
    F.hospital_bed(c, -8, 1, 12, 'east', False)
    F._d(c, -6.6, 1.62, 12.5, 'light_gray_wool', (1.2, .06, .86), 4)
    F.chair(c, -4, 1, 13, 'east', 'cane'); P.put(c, -3.5, 1.52, 13.5, 'rebeca_old', 215, sit=True, hand=False)
    # the pistol, pointed at whoever opens the door
    kit(c, -3.05, 2.28, 12.75, [(-.5, 0, 0, .5, 1.1, 5.4, 'polished_blackstone'), (-.6, -2.2, -1.2, .6, 1, .8, 'stripped_dark_oak_log'), (-.7, -.1, -.2, .7, 1.4, 2, 'iron_block')], 215)
    F.table_round(c, -5, 1, 14); kit(c, -4.6, 1.95, 14.3, [(-3, 0, -3, 3, .4, 3, 'white_concrete'), (-1.8, .4, -1.8, 1.8, 1.4, 1.6, 'coarse_dirt'), (-.8, 1.4, -.8, .9, 1.9, .7, 'rooted_dirt'), (3.4, 0, -2, 3.9, .3, 2.4, 'iron_block')]); pb.put(c, -4.25, 1.95, 14.75, 'candlestick', 0, .22); c.set(-5, 2, 14, 'light[level=11]')
    # scraped whitewash within reach of the chair
    f = A.face(c, -1, 1, 15, 'n'); [board(f, 2.2 + .09 * k, .9 + .05 * (k % 3), 2.23 + .09 * k, 1.5 + .04 * (k % 4), 'white_concrete', .01, .07, 'view_range:.4f') for k in range(9)]; board(f, 2., .7, 3.2, .98, 'packed_mud', .012, .06, 'view_range:.5f')
    F.side_table(c, -1, 1, 11, 'west', kind='drawer'); F.trunk(c, -8, 1, 15, 'north', items=['{Slot:4b,id:"minecraft:bone",count:9}', '{Slot:13b,id:"minecraft:dirt",count:3}'])
    F.shelf(c, -4, 3, 10, 'south', ('candle', 'bowl', 'glass_bottle'), 'spruce')
    F.rug(c, -6, 11, -4, 13, 1, 'wayuu', 'stripes'); F.wardrobe(c, -3, 1, 15, 'north', dresses=('black', 'black', 'gray')); F._d(c, -2.2, 3.6, 14.6, 'light_gray_wool', (.9, .3, .5), 8)
    for k in range(5): F._d(c, -1.5 + .03 * (k % 2), 1 + .07 * k, 12.6, ('white_concrete', 'light_gray_concrete', 'smooth_sandstone')[k % 3], (.42, .065, .56), 6 * k)
    F._d(c, -7.6, 2.5, 10.06, 'brown_terracotta', (.5, .16, .06)); F._d(c, -7.6, 2.62, 10.2, 'brown_terracotta', (.34, .2, .3)); F._d(c, -7.6, 2.52, 10.24, 'brown_terracotta', (.66, .04, .56)); A.slat(c, (-6.2, 1, 10.3), (-5.9, 2.5, 10.05), 'stripped_oak_log', .05, .05, .5); F._d(c, -6.25, 1, 10.36, 'hay_block', (.34, .26, .12), 10)
    cobweb(c, (-8, 4, 10), (-1, 4, 15), (-8, 4, 15), (-9, 3, 10), (-5, 3, 16), (-6, 4, 12), (-2, 4, 10)); lizard(c, -4, 3, 15, wall='n'); lizard(c, -6.2, 1, 11.3, 100); light(c, -3, 3, 12, 10); light(c, -7, 3, 13, 9)
    sign(c, -7, 3, 15, ['来客请注意', '她瞄得很准', '她谁都不认识'], 'north', 'spruce', 'black'); sign(c, -8, 3, 14, ['本日菜单', '院子里的土', '墙皮 少许'], 'east', 'spruce', 'black')


def _flowers(c, g):
    """The dining room belongs to the garden now; the roof let it in."""
    c.mix(-8, 0, 17, -1, 0, 21, {'spruce_planks': 3, 'packed_mud': 2, 'moss_block': 2, 'grass_block': 5})
    paint(c, -8, 17, -1, 21, 1, 4, 'dining')
    _wild(c, [(x, z) for x in range(-8, 0) for z in range(17, 22) if (x, z) not in ((-5, 17), (-5, 18)) and g.random() < .85], g)
    F.table(c, -4, 1, 19, 'south', 4, 1, 'dark_oak', 'cloth', 'light_gray')
    for x in (-5, -4, -3, -2): c.set(x, 1, 19, 'barrier') if c.is_air(x, 1, 19) else None
    for x, z, f in ((-5, 20, 'north'), (-3, 20, 'north'), (-2, 18, 'south'), (-4, 18, 'south')): c.set(x, 1, z, 'air'); F.chair(c, x, 1, z, f, 'cane', yaw=float(g.uniform(-25, 25)))
    for x, z in ((-4.6, 19.25), (-3.4, 19.75), (-2.3, 19.3)): pa.put(c, x, 2.05, z, 'plate_setting', 0 if z > 19.5 else 180, .42)
    # a young guava has come up through the table
    c.set(-3, 0, 19, 'rooted_dirt'); c.set(-3, 1, 19, 'jungle_fence'); c.fill(-3, 2, 19, -3, 4, 19, 'jungle_fence'); c.set(-3, 5, 19, 'jungle_fence')
    for x, y, z in ((-3, 6, 19), (-4, 5, 19), (-2, 5, 19), (-3, 5, 18), (-3, 5, 20), (-4, 6, 19), (-3, 6, 20), (-2, 6, 18), (-4, 4, 20), (-2, 4, 18), (-4, 5, 18), (-3, 7, 19)): c.is_air(x, y, z) and c.set(x, y, z, 'azalea_leaves[persistent=true]' if (x + y + z) % 3 else 'flowering_azalea_leaves[persistent=true]')
    F.sideboard(c, -7, 1, 21, 'north', w=2); c.set(-8, 1, 17, 'fern'); c.set(-8, 0, 17, 'grass_block')
    for x, y, z, f in ((-8, 4, 19, 'west'), (-8, 3, 19, 'west'), (-1, 4, 21, 'south'), (-2, 4, 21, 'south'), (-2, 3, 21, 'south'), (-8, 4, 20, 'west'), (-6, 4, 21, 'south')): c.is_air(x, y, z) and c.set(x, y, z, 'vine[%s=true]' % f)
    lizard(c, -4.6, 2.05, 19.6, 60); lizard(c, -8, 2, 18, wall='e'); lizard(c, -1, 3, 20, wall='w', m='green_terracotta'); bird(c, -1.8, 2.05, 19.6, 120, 'brown_wool', 'red_wool'); [glow(c, x, 1.0, z, 1.1, .8, 'yellow', 20) for x, z in ()]
    c.emit(-3.5, 3.4, 19.5, 'white_ash', (1.6, .6, .8), 0, 1, 6, 16); light(c, -6, 3, 20, 7); light(c, -2, 3, 18, 9); sign(c, -6, 3, 17, ['晚饭七点', '花比客人先到'], 'south', 'spruce', 'black')


def _rabbit_kitchen(c, g):
    """The rabbits were hung up first, to be salted later. There was no later."""
    c.mix(-23, 0, 13, -19, 0, 17, {'mud_bricks': 4, 'packed_mud': 2})
    paint(c, -23, 13, -19, 17, 1, 4, 'rabbits')
    for z in (13, 15, 17): c.fill(-23, 5, z, -19, 5, z, 'stripped_spruce_log[axis=x]')
    F.hearth(c, -23, 1, 15, 'east'); F.water_jars(c, -23, 1, 13, 'east'); F.table(c, -20, 1, 17, 'north', 3, 1, 'spruce', 'trestle'); F.shelf_row(c, -21, 3, 17, 'north', 3, 1, 'spruce', ('bowl', 'honey_bottle', 'decorated_pot', 'dried_kelp'))
    A.slat(c, (-22.9, 4.2, 14.5), (-19.1, 4.2, 14.5), 'stripped_oak_log', .07, .07, .7)
    for k in range(6): rabbit(c, -22.2 + .56 * k, 4.18, 14.5, 25 * (k % 3) - 20)
    F.sack(c, -18.7, 1, 13.6, 'salt', .85, 10); kit(c, -20.4, 2.05, 17.45, [(-4, 0, -2.6, 4, .6, 2.6, 'stripped_oak_log'), (-1.6, .6, -.4, 3, .8, .4, 'iron_block'), (3, .5, -.5, 5.4, 1, .5, 'dark_oak_planks')], 20); F._d(c, -19.4, 2.05, 17.5, 'white_concrete_powder', (.3, .12, .3), 15); F.pot(c, -21.5, 2.05, 17.5, .34)
    c.set(-21, 4, 16, 'lantern[hanging=true]'); light(c, -20, 3, 13, 6); sign(c, -23, 3, 17, ['兔子六只', '先挂后腌', '他说马上回来'], 'east', 'spruce', 'black')


def _wash(c, g):
    """Her whole alibi."""
    c.fill(-23, 0, 19, -19, 0, 21, 'polished_andesite'); c.shape(-23, 0, 19, -19, 0, 21, lambda x, y, z: (x + z) % 2 == 0, 'smooth_sandstone')
    paint(c, -23, 19, -19, 21, 1, 4, 'wash')
    F.bathtub(c, -22, 1, 21, 'north', False); F.chair(c, -20, 1, 21, 'north', 'stool'); F._d(c, -19.5, 1.5, 21.5, 'white_wool', (.5, .1, .36), 20); F.shelf(c, -21, 3, 19, 'south', ('honeycomb', 'glass_bottle', 'white_wool'), 'spruce'); c.set(-23, 1, 19, 'water_cauldron[level=3]')
    F.mirror_wall(c, -20, 2, 19, 'south', 1, 2, 'dark_oak_planks', 16); F.ladder_towel(c, -23, 1, 20, 'east'); F._d(c, -21.2, 1.0, 20.2, 'light_gray_wool', (.9, .03, .6), 5); F.shelf(c, -23, 3, 21, 'east', ('honeycomb', 'glass_bottle', 'light_blue_wool'), 'spruce')
    for k, (x, z) in enumerate(((-21.4, 20.4), (-20.9, 20.7), (-20.4, 20.3), (-19.9, 20.6), (-19.4, 20.3))): F._d(c, x, 1.0, z, 'light_blue_stained_glass', (.24, .008, .11), 8 * (k % 2))
    c.set(-21, 4, 20, 'lantern[hanging=true]'); sign(c, -19, 3, 21, ['她说当时在洗澡', '水是凉的', '没有人追问'], 'north', 'spruce', 'black')


def _yard(c, g):
    for x in range(-17, -9):
        for z in range(12, 22): t = float(A.noise(x, 0, z, 2.8, 51)); c.set(x, -1, z, 'dirt'); c.set(x, 0, z, 'packed_mud' if t > .5 else 'coarse_dirt' if t > .38 else 'rooted_dirt' if t > .3 else 'grass_block')
    _wild(c, [(-16, 20), (-15, 21), (-16, 21), (-11, 21), (-10, 21), (-10, 20), (-17, 19), (-17, 21), (-12, 21)], g)
    flora.orange_tree(c, -12, 0, 17, size=.85); c.set(-16, 1, 13, 'air')
    c.walls(-16, 1, 15, -14, 1, 17, 'mossy_cobblestone'); c.set(-15, 0, 16, 'water'); c.set(-15, 1, 16, 'air'); c.set(-15, -1, 16, 'water'); c.set(-15, -2, 16, 'stone'); [c.set(-15 + dx, -1, 16 + dz, 'cobblestone') for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]; [c.set(-15 + dx, 0, 16 + dz, 'cobblestone') for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for z in (15, 17): c.fill(-15, 2, z, -15, 3, z, 'spruce_fence')
    c.set(-15, 4, 15, 'spruce_slab'); c.set(-15, 4, 16, 'spruce_slab'); c.set(-15, 4, 17, 'spruce_slab'); c.set(-15, 3, 16, 'iron_chain[axis=y]'); c.set(-15, 1, 16, 'iron_trapdoor[half=top,open=false]'); c.set(-14, 2, 16, 'air')
    # his dogs are still tied up and still waiting
    X, Y, Z = c.pt(-17, 1, 14); c.set(-17, 1, 14, 'spruce_fence'); c.set(-10, 1, 13, 'spruce_fence')
    c.animal(-15.8, 1, 13.4, 'wolf', 60, '{variant:"minecraft:spotted",Sitting:0b,leash:[I;%d,%d,%d]}' % (X, Y, Z)); X, Y, Z = c.pt(-10, 1, 13); c.animal(-11.4, 1, 13.4, 'wolf', -40, '{variant:"minecraft:chestnut",Sitting:0b,leash:[I;%d,%d,%d]}' % (X, Y, Z)); c.animal(-13.2, 1, 12.6, 'wolf', 190, '{variant:"minecraft:rusty"}')
    c.set(-10, 1, 15, 'cauldron'); F._d(c, -12.5, 1, 14.2, 'bone_block', (.3, .06, .08), 40); F._d(c, -14.2, 1, 13.4, 'bone_block', (.24, .06, .08), 110)
    # gallery: hammock, saddle rail, broken pots, lizards
    F.hammock(c, -12, 1, 10, 'south', 'red', 3.); [c.pot(x, 1, 9, p) for x, p in ((-17, 'dead_bush'), (-18, 'fern'), (-22, 'dead_bush'))]; c.set(-23, 1, 9, 'decorated_pot[facing=east]'); c.set(-10, 1, 9, 'air')
    c.set(-16, 4, 10, 'lantern[hanging=true]'); c.set(-21, 4, 10, 'lantern[hanging=true]'); lizard(c, -19, 2, 9, wall='s')
    c.set(-23, 1, 11, 'barrel[facing=up]'); F.field_tools(c, -16, 1, 9, 'south', 2)
    sign(c, -12, 3, 9, ['狗 三条', '每天黄昏', '朝门口叫一声'], 'south', 'spruce', 'black')


def _painters(c, g):
    """Two of the seventeen, paid in dead money, painting the outside of a woman who will not have the inside touched."""
    x, z = -9, -1
    for d in (0, .62): A.slat(c, (x + d, 0, z - .2), (x + d, 5.2, z + .86), 'stripped_oak_log', .07, .07, .9)
    for k in range(9): t = (k + .7) / 9.6; A.slat(c, (x, 5.2 * t, z - .2 + 1.06 * t), (x + .62, 5.2 * t, z - .2 + 1.06 * t), 'stripped_oak_log', .05, .05, .9)
    P.put(c, -8.7, 2.6, -.55, 'worker', 0, hand='{id:"minecraft:brush",count:1}'); P.put(c, -11.5, 0, -.9, 'townsman_b', 25, hand='{id:"minecraft:brush",count:1}')
    for x, m in ((-10.4, 'cyan_concrete'), (-12.4, 'yellow_concrete'), (-13., 'pink_concrete'), (-7.2, 'cyan_concrete')): kit(c, x, 0, -.7, [(-3, 0, -3, 3, 6, 3, 'iron_block'), (-2.5, 5.2, -2.5, 2.5, 6.2, 2.5, m), (-3.2, 1.2, -1, -2.9, 5.4, 1, m)], 20 * x)
    for x, zz, s in ((-8.2, -.6, .7), (-9.7, -1.2, .4), (-10.9, -.4, .5)): F._d(c, x, .003, zz, 'cyan_terracotta', (s, .01, s * .7), 40 * x, vr=.8)
    sign(c, -14, 2, -1, ['先刷门面', '里面她不让进', '颜色还在吵'], 'north', 'spruce', 'black')


# ================================================================== Don Apolinar Moscote
# local frame: x 0 = front (west, on the lane), back to x 18; z 0 = north wall, south to z 27; y 0 = floor, ground -1; upper floor at 5
def moscote(w):
    c = w.frame(6, 70, -66); g = w.rng; sch = 'cal_anil'
    c.clear(-2, 0, 0, 18, 18, 27); c.fill(0, -1, 0, 18, -1, 27, 'dirt'); c.fill(0, 0, 0, 18, 0, 27, 'spruce_planks')
    W = lambda *a, **k: A.wall(c, *a, 'cal', sch, .08, k.pop('out'), plinth=k.pop('plinth', 2), **k)
    W(0, 0, 0, 27, 0, 11, out='w'); W(0, 0, 8, 0, 0, 11, out='n'); W(0, 27, 8, 27, 0, 11, out='s'); W(8, 0, 8, 27, 0, 11, out='e', plinth=1)
    W(9, 0, 18, 0, 0, 5, out='n'); W(9, 27, 18, 27, 0, 5, out='s'); W(18, 0, 18, 7, 0, 5, out='e'); W(18, 20, 18, 27, 0, 5, out='e'); W(18, 8, 18, 19, 0, 4, out='e'); c.fill(18, 4, 8, 18, 4, 19, sl('brick')); W(12, 7, 17, 7, 0, 5, out='s', plinth=1); W(12, 20, 17, 20, 0, 5, out='n', plinth=1); W(12, 20, 12, 26, 0, 5, out='w', plinth=1)
    I = 'smooth_quartz'
    for z in (7, 12, 19): c.fill(1, 0, z, 7, 4, z, I)
    for z in (7, 12): c.fill(1, 5, z, 7, 9, z, I)
    c.fill(1, 5, 1, 7, 5, 26, 'spruce_planks'); c.fill(1, 10, 1, 7, 10, 26, 'pale_oak_planks')
    # street front
    c.fill(-1, 0, 0, -1, 0, 27, 'polished_andesite'); c.fill(-1, -1, 0, -1, -1, 27, 'stone_bricks')
    for z in (4, 5, 9, 10, 21, 22): c.set(-1, 0, z, st('stone_brick', 'east'))
    for z, ww in ((4, 2), (9, 2), (21, 2)): A.door(A.face(c, 0, 1, z, 'w'), ww, 3, sch, 'arch' if z != 9 else 'arch', 'stairs', step=False)
    for z, h in ((1, 3), (14, 3), (16, 3), (24, 3)): A.window_reja(A.face(c, 0, 2, z, 'w'), 2 if z not in (16,) else 2, h - 1 if z == 24 else 2, sch, 'wood')
    for u in (0, 7, 12, 19, 27): c.fill(-1, 1, u, -1, 4, u, Q); c.set(-1, 1, u, 'light_blue_concrete')
    c.fill(-1, 5, 0, -1, 5, 27, st('smooth_quartz', 'east', 'top')); b = A.face(c, 0, 5, 7, 'w'); A.balcony(b, 20, sch, 1, None, 'warped', 'fence', 4, .35, 4)
    for z in (9, 15, 21): f = A.face(c, 0, 6, z, 'w'); A.door(f, 2, 3, sch, 'glass', None, step=False, wood='warped', glass='light_blue_stained_glass_pane', frame=False); [c.set(0, y, zz, 'smooth_quartz') for y in (6, 7, 8) for zz in ()]
    for z in (2, 4): A.window_shutters(A.face(c, 0, 7, z + (z == 4), 'w'), 1, 2, sch, True, flowers='red_tulip')
    for z in (3, 10, 15, 19, 24): A.window_shutters(A.face(c, 8, 7, z, 'e'), 1, 2, sch, 'half', sill='slab')
    # doors inside
    for x, y, z, f in ((8, 1, 4, 'west'), (8, 1, 16, 'west'), (8, 1, 23, 'west'), (12, 1, 23, 'east'), (1, 6, 7, 'north'), (4, 6, 12, 'south')): c.door(x, y, z, f, 'warped' if x in (8, 12) else 'pale_oak')
    c.clear(8, 1, 9, 8, 3, 10); c.set(8, 3, 9, st('smooth_quartz', 'north', 'top')); c.set(8, 3, 10, st('smooth_quartz', 'south', 'top'))
    # roofs
    A.roof(c, [(-2, 0, 10, 27)], 11, 'teja', .5, eave='warped'); c.fill(8, 10, 0, 8, 10, 27, Q)
    A.roof(c, [(9, 0, 18, 7), (9, 20, 18, 27), (9, 0, 12, 27)], 5, 'teja', .5, gables='w', eave='warped')
    _ceil(c, 9, 1, 17, 6, 5, 'pale_oak_planks'); _ceil(c, 13, 21, 17, 26, 5, 'spruce_planks')
    _magistrate(c, g); _mhall(c, g); _mparlour(c, g); _mshop(c, g); _mporch(c, g); _mdining(c, g); _mkitchen(c, g); _mparents(c, g); _mseven(c, g); _mpatio(c, g)
    noguera(w)


def _papers(c, x, y, z, g, n=8, r=.4, cols=('white_concrete', 'red_concrete', 'blue_concrete'), s=.14):
    for k in range(n): F._d(c, x + float(g.uniform(-r, r)), y + .004 * k, z + float(g.uniform(-r, r)), cols[k % len(cols)], (s, .006, s * 1.6), float(g.uniform(0, 180)), vr=.35)


def _magistrate(c, g):
    """The office with a street door. He has just counted the votes, twice, with a kitchen knife."""
    F.tiles(c, 1, 1, 7, 6, 0, 'check')
    paint(c, 1, 1, 7, 6, 1, 4, 'office')
    for x in (2, 4, 6): c.fill(x, 4, 1, x, 4, 6, 'stripped_spruce_log[axis=z]')
    F.desk(c, 5, 1, 1, 'south', 'dark_oak', ('oil_lamp',)); P.put(c, 5.5, 1, 2.6, 'apolinar_moscote', 25)
    # ballot box, prised open, and two heaps that are not the same size any more
    F.table(c, 2, 1, 1, 'south', 2, 1, 'dark_oak'); kit(c, 2.4, 2.05, 1.5, [(-5, 0, -4, 5, .8, 4, 'dark_oak_planks'), (-5, .8, -4, -4.2, 7, 4, 'dark_oak_planks'), (4.2, .8, -4, 5, 7, 4, 'dark_oak_planks'), (-4.2, .8, -4, 4.2, 7, -3.2, 'dark_oak_planks'), (-4.2, .8, 3.2, 4.2, 7, 4, 'dark_oak_planks'), (-4, 1, -3, 4, 4, 3, 'blue_concrete'), (-3, 4, -2.4, 1, 4.6, 2.4, 'red_concrete'), (-5.2, 2.6, -4.2, 5.2, 3.6, -3.9, 'iron_block'), (-5.2, 2.6, 3.9, 5.2, 3.6, 4.2, 'iron_block')])
    F._d(c, 3.35, 2.05, 1.45, 'dark_oak_planks', (.62, .05, .5), 12); _papers(c, 3.35, 2.11, 1.45, g, 7, .2, ('blue_concrete', 'blue_concrete', 'white_concrete')); _papers(c, 2.6, 1.01, 2.6, g, 6, .5, ('red_concrete', 'red_concrete', 'blue_concrete')); F._d(c, 3.6, 2.1, 1.75, 'red_terracotta', (.1, .08, .1)); kit(c, 4.3, 2., 1.35, [(-1, 0, -1, 1, 1, 1, 'dark_oak_planks'), (-.5, 1, -.5, .5, 3, .5, 'stripped_oak_log')]); F._d(c, 4.42, 2., 1.7, 'red_concrete', (.16, .04, .12), 10)
    c.click(2.4, 2., 1.5, 'mac_ballots', .8, .6)
    # dominoes with his son-in-law
    F.table_round(c, 6, 1, 5); pb.put(c, 6.5, 1.95, 5.5, 'dominoes', 90, .25); F.chair(c, 5, 1, 5, 'east', 'hide'); F.chair(c, 6, 1, 6, 'north', 'stool')
    # hammock, shield of the republic, seized weapons, blue paint
    f = A.face(c, 5, 1, 1, 's'); kit(c, 5.5, 2.55, 1.06, [(-5, 1, 0, 5, 11, .6, 'gold_block'), (-4, 0, 0, 4, 12, .5, 'gold_block'), (-4.2, 7.6, .6, 4.2, 10.4, 1, 'yellow_concrete'), (-4.2, 4.8, .6, 4.2, 7.6, 1, 'blue_concrete'), (-4.2, 2, .6, 4.2, 4.8, 1, 'red_concrete'), (-1.4, 11, .2, 1.4, 14.4, 1, 'polished_blackstone')])
    F.filing_cabinet(c, 7, 1, 1, 'west', 2, 'spruce_planks'); c.set(7, 1, 2, 'barrel[facing=west]'); c.set(7, 2, 2, 'barrel[facing=west]'); F.hat_stand(c, 7, 1, 3)
    for k, (x, z, a, m) in enumerate(((1.6, 3.3, 20, 'iron_sword'), (1.9, 3.6, 80, 'iron_sword'), (1.5, 3.8, 140, 'iron_axe'), (2.1, 3.3, 200, 'iron_sword'), (1.8, 3.9, 260, 'shears'), (1.5, 3.5, 310, 'iron_sword'))): F._i(c, x, 1.02 + .02 * k, z, m, .55, a, True)
    shotgun(c, (1.15, 1.05, 4.1), (1.1, 2.5, 3.9)); c.set(3, 1, 6, 'barrel[facing=up]'); kit(c, 4.4, 1, 6.5, [(-3.4, 0, -3.4, 3.4, 7, 3.4, 'iron_block'), (-2.8, 6.4, -2.8, 2.8, 7.2, 2.8, 'light_blue_concrete')]); kit(c, 3.5, 2, 6.5, [(-3.4, 0, -3.4, 3.4, 7, 3.4, 'iron_block'), (-2.8, 6.4, -2.8, 2.8, 7.2, 2.8, 'light_blue_concrete'), (1, 6, -4, 1.6, 7, 6, 'stripped_oak_log')]); F._d(c, 4.7, 1.0, 5.9, 'light_blue_concrete', (.5, .01, .3), 20)
    c.set(4, 3, 4, 'lantern[hanging=true]'); c.set(5, 2, 1, 'light[level=11]'); light(c, 2, 3, 5, 8)
    sign(c, 3, 3, 6, ['政令第一号', '房子刷成蓝色', '第二号 快刷'], 'north', 'spruce', 'black'); sign(c, 3, 3, 1, ['计票结果', '蓝票 多', '红票 会变蓝'], 'south', 'spruce', 'black'); sign(c, 7, 3, 5, ['收缴武器', '菜刀四十一把', '剪刀两把'], 'west', 'spruce', 'black')
    c.sign(-1, 3, 6, ['镇长办公处', '有事敲门', '没事走开'], 'west', wood='pale_oak', color='blue'); c.set(-1, 3, 6, 'air')


def _mhall(c, g):
    F.tiles(c, 1, 8, 7, 11, 0, 'blue', None)
    paint(c, 1, 8, 7, 11, 1, 4, 'mhall')
    for i in range(5):
        c.set(2 + i, 1 + i, 8, st('warped', 'east')); i and c.fill(2 + i, 1, 8, 2 + i, i, 8, 'pale_oak_planks')
    c.clear(3, 5, 8, 6, 5, 8); c.set(6, 5, 8, st('warped', 'east')); c.fill(3, 6, 9, 6, 6, 9, 'warped_fence')
    for i in range(5): A.slat(c, (2.5 + i, 1.6 + i, 9.04), (2.5 + i, 2.6 + i, 9.04), 'pale_oak_planks', .07, .07, .6) if i < 4 else None
    A.slat(c, (2.4, 2.55, 9.04), (6.2, 6.4, 9.04), 'warped_planks', .12, .1, .6)
    for k in range(9): F._d(c, 1.3 + k * .62, 1.0, 10.1 + .32 * (k % 2), 'brown_terracotta', (.12, .006, .27), 90, vr=.5)                   # six soldiers, no shoes
    c.set(5, 1, 11, 'barrel[facing=north]'); c.pot(5, 2, 11, 'azalea_bush'); pb.put(c, 1.5, 1, 11.4, 'umbrella_closed', 20, .45); F.clock(c, 3, 2, 11, 'north', 'wall')
    c.set(4, 4, 10, 'lantern[hanging=true]'); light(c, 2, 3, 9, 7); sign(c, 6, 3, 11, ['请擦脚', '士兵免擦', '士兵没有鞋'], 'north', 'warped', 'white')


def _mparlour(c, g):
    """The visiting room: a proposal is being made, and politely misunderstood."""
    F.tiles(c, 1, 13, 7, 18, 0, 'star')
    paint(c, 1, 13, 7, 18, 1, 4, 'mparlour')
    [c.set(x, 1, z, 'blue_carpet' if x in (2, 6) or z in (14, 17) else 'white_carpet' if (x + z) % 2 else 'light_blue_carpet') for x in range(2, 7) for z in range(14, 18)]; F.sofa(c, 4, 1, 18, 'north', 2, 'light_blue'); F.table_low(c, 4, 1, 16, 'north', 2); F.chair(c, 3, 1, 14, 'south', 'velvet', seat='blue', yaw=-12); F.chair(c, 5, 1, 14, 'south', 'velvet', seat='blue', yaw=15); F.chair(c, 6, 1, 17, 'west', 'velvet', seat='white')
    F.curtains(c, 1, 1, 15, 'east', 5, 3, 'blue', .7); F.sideboard(c, 4, 1, 13, 'south', w=3, china=False); F.mirror_wall(c, 4, 2, 13, 'south', 1, 5, 'gold_block', 22)
    for x, k in ((3.3, 'coffee_pot'), (3.9, 'coffee_cup'), (4.4, 'coffee_cup')): pa.put(c, x + .3, 1.56, 16.5, k, 20, {'coffee_pot': .28}.get(k, .19))
    pa.put(c, 5.2, 2., 13.4, 'soup_tureen', 0, .34); pb.put(c, 3.4, 2., 13.4, 'candelabra', 0, .28); F.plant(c, 1, 1, 18, 'fern', 1.8); F.plant(c, 7, 1, 13, 'azalea_bush', 1.7)
    F.chandelier(c, 4, 4, 15, 'brass', 0, 5); light(c, 4, 2, 15, 11); c.set(4, 3, 16, 'light[level=12]'); F.birdcage(c, 7, 4, 18, 'hanging', 0, None, 2)
    sign(c, 2, 3, 13, ['求婚须知', '另有六个女儿', '全都已成年'], 'south', 'warped', 'white'); sign(c, 6, 3, 13, ['他偏要第七个', '她还在玩娃娃', '请他先等着'], 'south', 'warped', 'white'); P.put(c, 3.5, 1.5, 14.5, 'aureliano_colonel', 0, sit=True); P.put(c, 4.6, 1.5, 18.4, 'townswoman_a', 180, sit=True)


def _mshop(c, g):
    """Felt flowers, guava sweets, love letters by arrangement."""
    F.tiles(c, 1, 20, 7, 26, 0, 'diamond', None)
    paint(c, 1, 20, 7, 26, 1, 4, 'mshop')
    F.shop_shelves(c, 5, 1, 26, 'north', 3, 3, 'pale_oak', 'cloth', '摩斯科特姐妹'); [c.set(3, y, 26, m) for y, m in ((1, 'barrel[facing=north]'), (2, 'pink_wool'), (3, 'potted_orange_tulip'))]; [c.set(7, y, 26, m) for y, m in ((1, 'barrel[facing=north]'), (2, 'light_blue_wool'), (3, 'white_carpet'))]; F.counter(c, 5, 1, 24, 'north', 3, 'pale_oak', (0,)); F.sewing_corner(c, 5, 1, 20, 'south', ('white', 'pink', 'light_blue', 'yellow'))
    # flowers of felt in jars, sweets, letters in pigeonholes
    for k, (x, z) in enumerate(((3.6, 24.5), (6.2, 24.6), (1.5, 24.4))):
        y = 2.1 if k < 2 else 1.5; m = ('red_wool', 'yellow_wool', 'magenta_wool', 'orange_wool', 'light_blue_wool')
        kit(c, x, y, z, [(-1.4, 0, -1.4, 1.4, 3.4, 1.4, 'white_concrete')] + [q for j, (a, b, h) in enumerate(((-1.6, .4, 9), (1.4, -.6, 8), (0, 1.6, 10.4))) for q in ((a * .5 - .2, 3, b * .5 - .2, a * .5 + .2, h, b * .5 + .2, 'green_concrete'), (a - 1.1, h, b - 1.1, a + 1.1, h + 1.6, b + 1.1, m[(k + j) % 5]))], 30 * k)
    [c.set(1, 1, z, sl('pale_oak')) for z in (24, 25)]
    pa.put(c, 5.3, 2.1, 24.4, 'candy_animals_tray', 180, .4)
    f = A.face(c, 7, 1, 20, 'w'); board(f, .15, 1.36, 2.65, 2.36, 'pale_oak_planks', .06); [board(f, .15, 1.36 + .32 * j, 2.65, 1.4 + .32 * j, 'spruce_planks', .2) for j in range(4)]; [board(f, .22 + .3 * i, 1.42 + .32 * j, .4 + .3 * i, 1.6 + .32 * j, ('white_concrete', 'pink_concrete', 'light_blue_concrete')[(i + j) % 3], .02, .1, 'view_range:.35f') for i in range(8) for j in range(3) if (i * 7 + j * 3) % 5 > 2]
    A.rope(c, (1.1, 3.6, 20.4), (6.9, 3.6, 25.6), .35, 'white_wool', .03, 5, .6); [F._d(c, 1.1 + 5.8 * t, 3.3 - 1.4 * t * (1 - t), 20.4 + 5.2 * t, ('red_wool', 'yellow_wool', 'light_blue_wool', 'pink_wool')[k % 4], (.26, .3, .04), 45) for k, t in enumerate((.12, .27, .42, .58, .73, .88))]
    F.rug(c, 2, 21, 4, 23, 1, 'wayuu', 'stripes'); F.birdcage(c, 1, 4, 20, 'hanging', 0, None, 3); c.set(3, 4, 23, 'lantern[hanging=true]'); light(c, 6, 3, 22, 8)
    P.put(c, 4.6, 1, 25.4, 'meme', 180); P.put(c, 2.7, 1, 22.6, 'rebeca', -20)
    sign(c, 2, 3, 20, ['毡花 不会谢', '番石榴糖 会化', '情书 不退换'], 'south', 'pale_oak', 'black'); sign(c, 7, 3, 24, ['代传情书', '左格 寄出', '右格 装没看见'], 'west', 'pale_oak', 'black')


def _mporch(c, g):
    """Begonias along the yard, and the chair from which Aureliano waited for a child to grow up."""
    A.floor(c, 9, 1, 11, 26, 0, 'ladrillo'); c.fill(11, 0, 1, 11, 0, 26, 'polished_andesite')
    X.wall(c, 9, 1, 26, 'e', 26, 4, X.d_mporch, 'mporch'); X.wall(c, 11, 1, 20, 'w', 7, 4, X.d_mporch, 'mporch', part=1); X.wall(c, 12, 1, 8, 's', 6, 4, X.d_mporch, 'mporch', part=2); X.wall(c, 17, 1, 19, 'n', 6, 4, X.d_mporch, 'mporch', part=3)
    for z in (7, 11, 15, 19): c.fill(11, 1, z, 11, 4, z, 'warped_fence'); c.set(11, 0, z, 'stone_bricks')
    pots = ('azalea_bush', 'flowering_azalea_bush', 'red_tulip', 'pink_tulip', 'fern', 'flowering_azalea_bush')
    for k, z in enumerate((8, 9, 10, 12, 13, 14, 16, 17, 18)):
        if z == 13: continue
        c.pot(11, 1, z, pots[k % 6])
    for z in (9, 13, 17): (c.set(10, 5, z, 'iron_chain[axis=y]'), c.set(10, 4, z, 'lantern[hanging=true]')) if z != 13 else F.birdcage(c, 10, 5, 13, 'hanging', 0, None, 2)
    F.rocking_chair(c, 9, 1, 14, 'east', 10); F.chair(c, 9, 1, 12, 'east', 'hide'); F.bench(c, 9, 1, 19, 'east', 2, 'settle', 'warped'); c.pot(9, 1, 21, 'fern'); c.pot(9, 1, 26, 'azalea_bush'); c.set(9, 1, 25, 'decorated_pot[facing=east]'); F.wall_lamp(c, 9, 2, 24, 'east', 'oil'); F.wall_lamp(c, 9, 2, 2, 'east', 'oil')
    for x, z in ((9.6, 11.), (9.9, 12.7)): kit(c, x, 1, z, [(-1.4, 0, -.6, 1.4, .4, .6, 'light_gray_wool')], 40 * z)
    sign(c, 9, 3, 13, ['他坐这里等', '等她认完字母', '等她换完牙'], 'east', 'warped', 'white'); c.animal(10.6, 1, 24.6, 'cat', 70, '{variant:"minecraft:calico",Sitting:1b}')


def _mdining(c, g):
    """The everyday room, open to the porch: ten places, and a reading lesson at the far end."""
    A.floor(c, 12, 1, 17, 6, 0, 'cemento_rojo')
    paint(c, 9, 1, 17, 6, 1, 4, 'mdining', walls='nes')
    F.dining_table(c, 14, 1, 3, 'south', 8, 'dark_oak', 'light_blue', 'cane', False, 2); [pa.put(c, x, 2.06, z, 'plate_setting', a, .4) for x, z, a in ((13.6, 3.4, 180), (14.6, 3.4, 180), (15.6, 3.4, 180), (14.1, 4.7, 0), (15.2, 4.7, 0))]; F.water_jars(c, 17, 1, 1, 'west'); F.wall_plates(c, 14, 3, 1, 'south', 3); F.pictures(c, 14, 2, 6, 'north', 'still'); F.plant(c, 13, 1, 1, 'fern', 1.7); c.set(12, 1, 1, 'barrel[facing=up]'); pa.put(c, 12.5, 2, 1.5, 'mango_basket', 20, .5); F.birdcage(c, 17, 4, 6, 'hanging', 0, None, 1)
    pa.put(c, 14.3, 2.08, 4., 'soup_tureen', 0, .42); pa.put(c, 15.3, 2.08, 4., 'bread_basket', 20, .45); F.chandelier(c, 14, 4, 4, 'brass', 0, 4); c.set(14, 3, 3, 'light[level=12]'); light(c, 10, 3, 3, 8)
    # slate, primer, chalk
    kit(c, 12.6, 2.08, 4.1, [(-3.4, 0, -2.6, 3.4, .5, 2.6, 'dark_oak_planks'), (-2.9, .5, -2.1, 2.9, .7, 2.1, 'black_concrete')], 80); c.text(12.6, 2.14, 4.1, ['鱼'], .5, 80, -90); F._i(c, 12.9, 2.09, 3.5, 'writable_book', .32, 60, True); F._d(c, 12.4, 2.1, 3.7, 'white_concrete', (.03, .03, .1), 30)
    F.shelf_row(c, 11, 2, 1, 'south', 2, 1, 'warped', ('decorated_pot', 'honey_bottle', 'bowl')); sign(c, 17, 3, 5, ['座位八个', '女儿七个', '士兵站着吃'], 'west', 'warped', 'white'); c.set(9, 1, 1, 'barrel[facing=up]'); c.pot(9, 2, 1, 'flowering_azalea_bush')


def _mkitchen(c, g):
    A.floor(c, 13, 21, 17, 26, 0, 'cocina')
    paint(c, 13, 21, 17, 26, 1, 4, 'mkitchen')
    F.stove(c, 17, 1, 24, 'west', 5); F.pantry(c, 15, 1, 21, 'south', 3); F.table(c, 15, 1, 26, 'north', 3, 1, 'spruce', 'trestle'); c.set(13, 1, 26, 'water_cauldron[level=3]')
    # guava paste in every state of being made
    for k, x in enumerate((13.9, 14.7, 15.5)): kit(c, x + .3, 2.05, 26.5, [(-5, 0, -3.4, 5, .7, 3.4, 'spruce_planks'), (-4.4, .7, -2.8, 4.4, 1.8, 2.8, 'red_terracotta')] + ([(-4.4 + i * 2.2 + .9, .7, -2.9, -4.4 + i * 2.2 + 1.1, 1.9, 2.9, 'spruce_planks') for i in range(4)] if k else []), 6 * k)
    c.set(14, 1, 24, 'cauldron'); kit(c, 14.5, 1, 24.5, [(-5.4, 12, -5.4, 5.4, 13, 5.4, 'red_terracotta'), (2, 10, 2, 2.8, 24, 2.8, 'stripped_oak_log')]); c.emit(14.5, 2.1, 24.5, 'white_smoke', (.1, .05, .1), .01, 1, 12, 14); pa.put(c, 13.5, 1, 22.4 - .9, 'mango_basket', 0, .55)
    A.rope(c, (13.2, 4.4, 21.3), (16.9, 4.4, 25.8), .3, 'stripped_oak_log', .03, 6, .5); [F._d(c, 13.2 + 3.7 * t, 3.95 - t * (1 - t) * 1.2, 21.3 + 4.5 * t, ('red_terracotta', 'white_wool', 'green_terracotta', 'brown_terracotta')[k % 4], (.16, .36, .16), 30 * k) for k, t in enumerate((.15, .3, .45, .6, .75))]
    c.set(14, 4, 23, 'lantern[hanging=true]'); light(c, 15, 3, 25, 9); P.put(c, 15.4, 1, 24.4, 'visitacion', -40, hat=False); sign(c, 13, 3, 25, ['番石榴糖', '每锅少一块', '不查 是我吃的'], 'east', 'spruce', 'black'); c.fill(17, 5, 24, 17, 9, 24, 'bricks'); c.set(17, 10, 24, 'brick_wall'); c.emit(17.5, 10.9, 24.5, 'campfire_cosy_smoke', (.05, 0, .05), .01, 1, 24, 90)


def _mparents(c, g):
    Y = 6; c.fill(1, 5, 1, 7, 5, 6, 'dark_oak_planks')
    paint(c, 1, 1, 7, 6, 6, 4, 'mparents')
    F.bed_brass(c, 4, Y, 1, 'south', 'white', 'blue'); F.wardrobe(c, 7, Y, 4, 'west', dresses=('white', 'white', 'white')); c.set(7, Y, 1, 'water_cauldron[level=2]'); F._d(c, 7.95, Y + 1.3, 1.5, 'white_wool', (.05, .5, .36)); F.side_table(c, 3, Y, 1, 'south', thing='oil_lamp'); c.set(6, Y, 1, 'barrel[facing=south]'); F.crucifix(c, 4, 8, 1, 'south', .7); F.chest_of_drawers(c, 3, Y, 6, 'north', w=2, mirror=False)
    [c.set(x, Y, z, 'blue_carpet' if (x, z) != (4, 4) else 'white_carpet') for x in range(3, 6) for z in range(3, 6)]; F.chair(c, 1, Y, 1, 'east', 'arm', seat='blue'); boots(c, 2.4, Y, 2.2, 20); c.set(3, Y + 1, 1, 'light[level=11]'); c.set(4, 9, 4, 'lantern[hanging=true]')
    F.birdcage(c, 7, 9, 6, 'hanging', 0, None, 3); F.wall_lamp(c, 2, 8, 1, 'south', 'oil'); F.table_round(c, 1, Y, 3, 'dark_oak', 'white', 14, 12); pa.put(c, 1.5, Y + .76, 3.5, 'coffee_cup', 40, .2); F._d(c, 1.35, Y + .76, 3.3, 'red_terracotta', (.16, .05, .12), 20)
    F._d(c, 1.6, Y, 5.4, 'white_wool', (.5, .3, .4), 20); F._d(c, 1.6, Y + .3, 5.4, 'light_blue_wool', (.4, .12, .36), 45); shotgun(c, (3.15, Y + .02, 1.25), (3.05, Y + 1.4, 1.06))
    F._i(c, 6.5, Y + 1.02, 1.5, 'writable_book', .35, 30, True); sign(c, 6, 8, 6, ['嫁妆账', '七份', '已付 一份'], 'north', 'dark_oak', 'white'); sign(c, 1, 8, 4, ['白西装三套', '有一套领子松了', '被人拎过'], 'east', 'dark_oak', 'white')


def _mseven(c, g):
    """Upper hall, and the long room with seven beds."""
    Y = 6; c.fill(1, 5, 9, 7, 5, 11, 'pale_oak_planks'); c.set(1, 5, 8, 'pale_oak_planks'); c.set(2, 5, 8, 'pale_oak_planks'); c.set(7, 5, 8, 'pale_oak_planks')
    paint(c, 1, 8, 7, 11, Y, 4, 'muphall')
    F.chest_of_drawers(c, 6, Y, 11, 'north', 'pale_oak', 2, items=False); [F._d(c, 6 + .55 * k, Y + 1.02, 11.5, ('white_wool', 'light_blue_wool', 'white_wool')[k % 3], (.46, .34 - .06 * k, .5), 4 * k) for k in range(3)]; c.pot(2, Y, 11, 'fern'); c.set(4, 9, 10, 'lantern[hanging=true]')
    F.bench(c, 1, Y, 10, 'east', 2, 'plank', 'pale_oak'); kit(c, 1.5, Y + .5, 9.9, [(-3.6, 0, -5, 3.6, 5, 5, 'stripped_oak_wood'), (-3, 4.4, -4.4, 3, 6, 4.4, 'white_wool'), (-2, 6, -2, 2.4, 7, 3, 'light_blue_wool')], 8); kit(c, 6.4, Y + 1.36, 11.4, [(-1.6, 0, -2.6, 1.6, 1.6, 2.6, 'polished_blackstone'), (-.4, 1.6, -1.6, .4, 3, 1.6, 'stripped_oak_log')], 60)
    F.birdcage(c, 7, 9, 10, 'hanging', 0, None, 3); F.rug(c, 3, 10, 6, 10, Y, 'wayuu', 'stripes')
    sign(c, 5, 8, 11, ['七姐妹寝室', '请先敲门', '请先咳嗽'], 'north', 'warped', 'white')
    # dormitory
    c.fill(1, 5, 13, 7, 5, 26, 'pale_oak_planks')
    paint(c, 1, 13, 7, 26, 6, 4, 'mseven')
    beds = [(1, 14, 'red'), (1, 18, 'yellow'), (7, 13, 'magenta'), (7, 17, 'light_blue'), (7, 21, 'lime'), (7, 25, 'orange')]
    for k, (x, z, col) in enumerate(beds):
        f = 'east' if x == 1 else 'west'; F.bed_simple(c, x, Y, z, f, 'white', col, 'pale_oak'); s = 1 if x == 1 else -1
        c.set(x, Y, z + 1, sl('pale_oak', 'top')); k % 2 and pb.put(c, x + .5, Y + 1, z + 1.5, 'candlestick', 0, .2); c.pot(x, Y + 1, z + 1, ('red_tulip', 'oxeye_daisy', 'pink_tulip', 'cornflower', 'allium', 'orange_tulip')[k]) if not k % 2 else None
        k % 2 and kit(c, x + .5 + s * 1.9, Y, z + .5, [(-2, 0, -2, -.4, 1.2, 2, col + '_terracotta'), (.6, 0, -1.4, 2.2, 1.2, 2.6, col + '_terracotta')], 90)
    # the seventh and smallest: dolls, a rocking horse, a sheet drying where the neighbours cannot see
    F.bed_child(c, 1, Y, 24, 'east', 'pink', True); F.trunk(c, 1, Y, 26, 'north', items=['{Slot:11b,id:"minecraft:pink_wool",count:3}', '{Slot:13b,id:"minecraft:string",count:5}'])
    pa.put(c, 1.5, Y + .9, 26.4, 'toy_ballerina', 160, .34); pa.put(c, 2.5, Y, 26.4, 'toy_bear_clock', 170, .42); pa.put(c, 3.3, Y, 26.5, 'toy_monkey_drum', 190, .4)
    kit(c, 4.7, Y, 26.2, [(-1.2, 5, -4, 1.2, 8, 4, 'pale_oak_planks'), (-.8, 7, 3, .8, 12, 5.4, 'pale_oak_planks'), (-.7, 9.6, 5, .7, 11.6, 7.4, 'pale_oak_planks'), (-1.4, 0, -6, -.8, 1, 6, 'red_terracotta'), (.8, 0, -6, 1.4, 1, 6, 'red_terracotta')] + [(a, 1, b, a + .6, 5, b + .8, 'pale_oak_planks') for a in (-1.4, .8) for b in (-3.4, 2.6)] + [(-1.3, 8, -1.4, 1.3, 8.8, 1.6, 'red_wool'), (-.4, 8, 2.4, .4, 13, 3.2, 'yellow_wool')], 120)
    # a doll's house with one more inhabitant than it should have
    x, y, z = 5.8, Y, 26.4
    kit(c, x, y, z, [(-7, 0, -5, 7, .8, 5, 'warped_planks'), (-7, .8, -5, -6.2, 11, 5, 'white_concrete'), (6.2, .8, -5, 7, 11, 5, 'white_concrete'), (-7, .8, 4.2, 7, 11, 5, 'light_blue_concrete'), (-7, 5., -5, 7, 5.6, 5, 'white_concrete'), (-.4, .8, -5, .4, 5, 5, 'white_concrete'), (-7.6, 11, -5.6, 7.6, 12, 5.6, 'red_terracotta'), (-5.6, 12, -4, 5.6, 13.4, 4, 'red_terracotta'), (-3.6, 13.4, -2.6, 3.6, 14.6, 2.6, 'red_terracotta'),
        (-5.4, .8, 0, -2, 2, 3.4, 'pink_wool'), (2, .8, 1, 5, 2.4, 3, 'dark_oak_planks'), (4.4, 5.6, 2, 5.6, 8, 3, 'yellow_wool'), (4.5, 8, 2.1, 5.5, 9, 2.9, SKIN), (-6, 5.6, 2.4, -4.8, 7.6, 3.4, 'red_wool'), (-5.9, 7.6, 2.5, -4.9, 8.6, 3.3, SKIN)], 0, 1.35); c.goldfish(x + .02, y + .68, z - .08, 180)
    A.rope(c, (1.2, 8.5, 19.6), (6.8, 8.5, 19.9), .25, 'white_wool', .03, 4, .5); [F._d(c, 1.9 + .8 * k, 7.7 - .05 * (k % 2), 19.72, ('white_wool', 'pink_wool', 'white_wool', 'light_blue_wool', 'white_wool')[k % 5], (.12 if k % 2 else .5, .62, .03), 3) for k in range(6)]
    [c.set(x, Y, z, ('pink_carpet', 'white_carpet')[(x + z) % 2] if z in (15, 18) or x in (3, 5) else 'light_blue_carpet') for x in range(3, 6) for z in range(15, 19)]; [c.set(x, Y, z, ('light_blue_carpet', 'white_carpet')[(x + z) % 2] if z in (21, 24) or x in (3, 5) else 'pink_carpet') for x in range(3, 6) for z in range(21, 25)]
    X.put(c, 5.7, Y + 1.72, 13.02, X._sunhats(), 0, .92); X.put(c, 1.44, Y, 21.6, X._vanity(), 270, .9); F.chair(c, 2, Y, 21, 'west', 'stool')
    F._i(c, 4.3, Y + .08, 22.4, 'writable_book', .4, 60, True); F._d(c, 4.9, Y + .07, 22.9, 'white_wool', (.5, .16, .36), 30); F._d(c, 3.7, Y + .07, 21.8, 'white_wool', (.5, .16, .36), 100)
    for z in (15, 21): c.set(4, 9, z, 'lantern[hanging=true]'); light(c, 4, 8, z + 3, 8)
    sign(c, 6, 8, 26, ['第七张床', '床单请到后院晒', '请勿声张'], 'north', 'pale_oak', 'black'); sign(c, 2, 8, 13, ['熄灯九点', '私语十点', '情书十一点'], 'south', 'pale_oak', 'black'); P.put(c, 2.6, Y, 25.2, 'remedios_moscote', 200, hat=False)


def _mpatio(c, g):
    X = np.array([(x, z) for x in range(12, 18) for z in range(8, 20)])
    for x, z in X: r = float(A.noise(x + 6, 0, z - 66, 3., 77)); c.set(int(x), 0, int(z), 'packed_mud' if r > .45 else 'coarse_dirt' if r > .3 else 'grass_block'); c.set(int(x), -1, int(z), 'dirt')
    flora.guava(c, 15, 0, 13, size=.95)
    for x, z, k in ((13, 8, 'begonia'), (17, 9, 'fern'), (17, 18, 'jasmine'), (12, 8, 'rose')): flora.shrub(c, x, 0, z, k, 1)
    pb.put(c, 14.6, 1, 18.2, 'sheets_line', 0, 1.); c.set(13, 1, 18, 'warped_fence'); c.set(13, 2, 18, 'warped_fence'); c.set(16, 1, 18, 'warped_fence'); c.set(16, 2, 18, 'warped_fence')
    c.set(17, 1, 11, 'cauldron'); c.set(17, 1, 12, 'barrel[facing=up]'); c.set(17, 1, 15, 'composter')
    for x, z, a in ((13.6, 11.2, 40), (14.7, 16.2, 200), (16.4, 14.6, 120)): c.animal(x, 1, z, 'chicken', a, '{variant:"minecraft:warm"}')
    kit(c, 14.5, 1, 9.6, [(-1.4, 0, -1.4, 1.4, 2.8, 1.4, 'red_wool')], 20); sign(c, 14, 2, 19, ['晒床单处', '每日一条', '不许笑'], 'north', 'warped', 'white'); light(c, 15, 2, 17, 6)


def noguera(w):
    """Dr Noguera: sugar pills in front, a revolution in the back room."""
    c = w.frame(6, 70, -37); g = w.rng; sch = 'ocre'
    c.clear(-1, 0, 0, 18, 14, 8); c.fill(0, -1, 0, 18, -1, 8, 'dirt'); c.fill(0, 0, 0, 12, 0, 8, 'mud_bricks')
    for a in ((0, 0, 0, 8, 'w'), (0, 0, 12, 0, 'n'), (0, 8, 12, 8, 's'), (12, 0, 12, 8, 'e')): A.wall(c, *a[:4], 0, 6, 'cal', sch, .5, a[4], plinth=1)
    c.fill(6, 0, 1, 6, 5, 7, 'white_terracotta'); c.fill(1, 5, 1, 5, 5, 7, 'spruce_planks'); c.fill(7, 5, 1, 11, 5, 7, 'spruce_planks')
    c.fill(-1, 0, 0, -1, 0, 8, 'stone_bricks'); c.set(-1, 0, 3, st('stone_brick', 'east')); A.door(A.face(c, 0, 1, 3, 'w'), 1, 3, sch, 'lattice', 'slab', step=False); A.window_reja(A.face(c, 0, 2, 5, 'w'), 2, 2, sch, 'wood')
    for x in (2, 9): f = A.face(c, x, 2, 8, 's'); f.fill(0, 0, 0, 1, 1, 0, 'iron_bars') if x == 2 else f.fill(0, 0, 0, 1, 1, 0, td('spruce', 'north')); f.fill(-1, 2, 1, 2, 2, 1, sl('smooth_sandstone')); f.fill(0, -1, 1, 1, -1, 1, sl('smooth_sandstone', 'top'))
    A.roof(c, [(-1, 0, 13, 9)], 6, 'zinc_rojo', .5, wear=.6, eave='spruce', ridge=None); c.door(6, 1, 5, 'east', 'spruce'); c.door(12, 1, 3, 'east', 'spruce', 'right')
    # consulting room: bottles, bottles, bottles
    c.mix(1, 0, 1, 5, 0, 7, {'mud_bricks': 4, 'polished_granite': 2})
    paint(c, 1, 1, 5, 7, 1, 4, 'nconsult')
    glass = ('green', 'brown', 'light_blue', 'white', 'lime', 'yellow', 'purple'); a, b = X._bottles_row(), X._bottles_heap()
    X.put(c, 2.2, 2.05, 1.2, a, 0); X.put(c, 4.6, 2.05, 1.2, a, 0, .98); X.put(c, 5.8, 2.05, 3., a, 90)
    for x, z, y, q in ((2.4, 1.75, 0, 1.), (4.6, 1.8, 180, 1.05), (4.9, 7.3, 180, .95), (5.3, 3.4, 95, .8), (1.5, 5.4, 90, .5)): X.put(c, x, 1, z, b, y, q)
    F.table(c, 3, 1, 4, 'west', 2, 1, 'spruce'); F.chair(c, 4, 1, 4, 'west', 'hide'); kit(c, 3.4, 2.05, 4.3, [(-1.8, 0, -1.8, 1.8, 4.4, 1.8, 'white_stained_glass'), (-1.5, .2, -1.5, 1.5, 3, 1.5, 'white_concrete'), (-2, 4.4, -2, 2, 5.2, 2, 'red_terracotta')]); [F._d(c, 3.3 + .1 * (k % 4), 2.05, 4.75 + .09 * (k // 4), 'white_concrete', (.045, .045, .045)) for k in range(11)]; pb.put(c, 3.45, 2.05, 5.3, 'candlestick', 0, .2)
    c.set(3, 4, 5, 'lantern[hanging=true]'); light(c, 2, 3, 2, 8); c.set(1, 1, 7, 'barrel[facing=up]'); F.chair(c, 1, 1, 6, 'east', 'stool')
    sign(c, 1, 3, 6, ['药丸 糖做的', '疗效 看心情', '一瓶两百粒'], 'east', 'spruce', 'black'); c.sign(-1, 2, 2, ['诺格拉医生', '以毒攻毒', '以糖攻毒'], 'west', wood='spruce', color='black')
    # back room: hammock, plan, powder in the sugar barrel
    paint(c, 7, 1, 11, 7, 1, 4, 'nback')
    F.hammock(c, 9, 1, 6, 'south', 'red', 4.); F.map_wall(c, 9, 2, 1, 'south'); F.table(c, 9, 1, 2, 'south', 2, 1, 'spruce'); [F._d(c, x, 2.05, z, 'red_concrete', (.05, .12, .05)) for x, z in ((8.6, 2.3), (9.1, 2.6), (9.7, 2.4), (10.2, 2.7))]; pb.put(c, 9.4, 2.05, 2.5, 'candlestick', 0, .22); _papers(c, 9.3, 2.06, 2.5, g, 5, .3, ('white_concrete', 'smooth_sandstone'), .24)
    c.set(7, 1, 1, 'barrel[facing=up]'); c.set(7, 2, 1, 'barrel[facing=south]'); F._d(c, 7.5, 2.02 + 1, 1.5, 'white_concrete_powder', (.5, .1, .5)); pb.put(c, 11.2 - .3, 1, 1.7, 'rifles_stack', 0, .42); c.set(9, 4, 4, 'lantern[hanging=true]'); c.set(8, 2, 2, 'light[level=9]'); light(c, 10, 3, 6, 7)
    sign(c, 7, 3, 2, ['上桶 糖', '下桶 火药', '千万别弄反'], 'east', 'spruce', 'black'); F.trunk(c, 11, 1, 7, 'north', items=['{Slot:4b,id:"minecraft:red_dye",count:9}', '{Slot:13b,id:"minecraft:gunpowder",count:12}']); cobweb(c, (11, 4, 7))
    # yard: sugar kettle, cane, a mountain of glass, gate to the main street
    for x in range(13, 19):
        for z in range(0, 9): r = float(A.noise(x, 0, z, 2.6, 5)); c.set(x, 0, z, 'packed_mud' if r > .45 else 'coarse_dirt' if r > .32 else 'grass_block')
    (c.fill(13, 1, 0, 18, 2, 0, 'mud_bricks'), c.fill(18, 1, 0, 18, 2, 8, 'mud_bricks'), c.fill(13, 1, 8, 18, 2, 8, 'mud_bricks'), c.fill(13, 3, 0, 18, 3, 0, sl('mud_brick')), c.fill(18, 3, 0, 18, 3, 8, sl('mud_brick')), c.fill(13, 3, 8, 18, 3, 8, sl('mud_brick')))
    c.clear(15, 1, 8, 15, 3, 8); c.set(15, 1, 8, 'spruce_fence_gate[facing=south]'); c.fill(15, -0, 9, 15, 0, 9, st('mud_brick', 'north'))
    c.set(14, 1, 1, 'campfire[lit=true]'); c.set(14, 2, 1, 'cauldron'); kit(c, 14.5, 2, 1.5, [(-5.4, 12, -5.4, 5.4, 13, 5.4, 'white_concrete_powder')]); c.emit(14.5, 3.1, 1.5, 'white_smoke', (.1, .05, .1), .01, 1, 10, 24)
    for x, z in ((17, 1), (17, 2), (16, 1)): c.set(x, 0, z, 'grass_block'); c.fill(x, 1, z, x, 3 if x == 17 else 2, z, 'sugar_cane')
    b = X._bottles_heap()
    for x, z, y, a, k in ((16.7, 5.4, 1, 10, 1.), (16.9, 6.7, 1, 95, .9), (16.8, 5.9, 1.42, 40, .7), (15.6, 6.9, 1, 60, .6)): X.put(c, x, y, z, b, a, k)
    c.pot(13, 1, 7, 'fern'); lizard(c, 17.2, 1, 3.4, 40)
    # the cat's alley between the two houses
    a = w.frame(6, 69, -38); a.fill(0, 0, 0, 18, 0, 0, 'cobblestone'); a.replace(0, 0, 0, 18, 0, 0, 'cobblestone', {'mossy_cobblestone': 2, 'packed_mud': 1}, .5); a.set(1, 1, 0, 'spruce_fence_gate[facing=east]'); [a.set(x, 1, 0, m) for x, m in ((3, 'barrel[facing=up]'), (6, 'fern'), (9, 'decorated_pot'), (12, 'composter'))]; a.set(6, 0, 0, 'grass_block'); a.animal(3.5, 2, .5, 'cat', 90, '{variant:"minecraft:tabby",Sitting:1b}'); a.animal(8.4, 1, .5, 'cat', -80, '{variant:"minecraft:black",Sitting:1b}'); a.fill(18, 1, 0, 18, 3, 0, 'mud_bricks')


# ================================================================== the plaza
CX, CZ, G = -35, -43, 69                                      # fountain, on the axis of the church door; ground


def _paving(w):
    """Paths, beds and edges of the plaza, painted cell by cell: a star round the fountain, two avenues, two diagonals, a promenade, and earth where people really walk."""
    X, Z = np.meshgrid(np.arange(-62, -5), np.arange(-58, -27)); N = lambda s, k: A.noise(X, 0 * X, Z, s, k)
    dx, dz = X - CX, Z - CZ; d = np.hypot(dx, dz); ax, az = np.abs(dx), np.abs(dz); big, fine, spk = N(5, 301), N(1.7, 302), A._h(X, 0 * X, Z, 303)
    pick = lambda m, v1, v2: np.where(fine > .80, S(v1), np.where(fine < .13, S(v2), S(m)))
    a_, b_, l_ = pick('polished_granite', 'granite', 'mud_bricks'), pick('smooth_sandstone', 'cut_sandstone', 'end_stone_bricks'), pick('polished_andesite', 'andesite', 'stone_bricks')
    k_ = np.where(N(6, 304) > .5, S('bricks'), S('mud_bricks')); k_ = np.where(fine > .86, S('granite'), k_)
    t0 = big * .6 + fine * .4; earth = np.where(t0 > .66, S('packed_mud'), np.where(t0 > .56, S('coarse_dirt'), np.where(t0 > .51, S('rooted_dirt'), S('grass_block'))))
    ids = earth.copy(); paved = np.zeros(X.shape, bool)
    def lay(m, v): ids[m] = (v[m] if isinstance(v, np.ndarray) else S(v)); paved[m] = True
    # promenade: brick between two lines of stone, a sandstone lozenge every eight steps
    edge = np.minimum.reduce([X + 62, -6 - X, Z + 58, -28 - Z]); along = np.where(np.minimum(X + 62, -6 - X) < np.minimum(Z + 58, -28 - Z), dz, dx)
    lay(edge <= 3, k_); lay((edge == 3) | (edge == 0), l_); lay((edge == 1) & ((np.abs(along) + 4) % 8 == 0), b_); lay((edge == 2) & ((np.abs(along) + 4) % 8 == 0), b_)
    # two avenues with a chain of diamonds
    for u, v in ((ax, dz), (az, dx)):
        m = (u <= 2) & (d > 8) & (edge > 2); lay(m, a_); lay(m & (u == 2), l_); lay(m & (u + np.abs((np.abs(v) - 12) % 5 - 2) <= 1), b_)
    # the round place with its star
    t = np.arctan2(dz, dx); star = lambda n, o, i, f=0: d < i + (o - i) * np.clip(1 - np.abs((((t + f) / (2 * math.pi) * n + .5) % 1) - .5) * 2.7, 0, 1)
    lay(d < 9.7, b_); lay(star(8, 9.4, 4.4, math.pi / 8), 'bricks'); lay(star(8, 8.8, 4.2), 'polished_granite'); lay((d >= 8.75) & (d < 9.8), l_); lay(d < 5.3, l_)
    lay((np.abs(X + 41) <= 1) & (np.abs(Z + 52) <= 1), l_)
    # short cuts trodden across the beds, a few holes in the stone
    P = [((-60, -30), (-42, -39), 1.0), ((-60, -56), (-43, -47), 1.1), ((-27, -47), (-9, -56), 1.1), ((-27, -39), (-8, -30), 1.1), ((-10, -52), (-10, -34), 1.2)]
    for (x0, z0), (x1, z1), r in P:
        L2 = (x1 - x0) ** 2 + (z1 - z0) ** 2; q = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / L2, 0, 1); e = np.hypot(X - x0 - q * (x1 - x0), Z - z0 - q * (z1 - z0)) + (fine - .5) * 1.1
        m = (e < r) & ~paved; ids[m] = np.where(fine[m] > .55, S('stripped_jungle_wood'), S('packed_mud'))
    m = paved & (N(2.8, 305) > .86) & (edge > 0) & (Z != -57) & (d > 5.5); ids[m] = np.where(spk[m] > .5, S('packed_mud'), S('gravel'))
    w.paint(X.ravel(), 0 * X.ravel() + G + 1, Z.ravel(), 'air', only=A._WEEDS); w.paint(X.ravel(), 0 * X.ravel() + G, Z.ravel(), lambda x, y, z: ids.ravel())
    # kerbs round the beds: half a block, with gaps where the short cuts leave
    bed = ~paved; P4 = np.pad(paved, 1); near = P4[:-2, 1:-1] | P4[2:, 1:-1] | P4[1:-1, :-2] | P4[1:-1, 2:]; soft = np.isin(ids, [S('stripped_jungle_wood')]) | (np.isin(ids, [S('packed_mud')]) & (N(3, 306) > .5))
    k = bed & near & ~soft & (spk > .06); w.paint(X[k], 0 * X[k] + G + 1, Z[k], {'stone_brick_slab': 7, 'andesite_slab': 1, 'mossy_stone_brick_slab': 1}); w.paint(X[k], 0 * X[k] + G, Z[k], 'dirt')
    # what grows in the beds
    v = bed & ~near; g = w.rng; clump = N(3.2, 307)
    for x, z in zip(X[v], Z[v]):
        n = w.name(int(x), G, int(z)); r = g.random(); q = float(clump[z + 58, x + 62])
        if n in ('grass_block', 'rooted_dirt', 'coarse_dirt') and w.is_air(int(x), G + 1, int(z)):
            if q > .66 and r < .75: w.set(int(x), G + 1, int(z), ('oxeye_daisy', 'poppy', 'orange_tulip', 'red_tulip', 'dandelion')[int(q * 40) % 5]) if r < .3 else w.set(int(x), G + 1, int(z), 'short_grass')
            elif r < .16: w.set(int(x), G + 1, int(z), 'short_grass')
            elif r < .22: w.set(int(x), G + 1, int(z), 'leaf_litter[segment_amount=%d]' % g.integers(1, 5))
            elif r < .25 and n == 'grass_block': w.set(int(x), G + 1, int(z), 'wildflowers[flower_amount=2]')
    return paved


def _roads(w):
    A.road(w, [(-90, -62), (-47, -62)], 7, 'tierra', y=G); A.road(w, [(-22, -62), (6, -62)], 7, 'tierra', y=G)
    X, Z = np.meshgrid(np.arange(-90, 6), np.arange(-66, -58)); m = np.isin(w.a[G, Z + 512, X + 512], [S('grass_block'), S('dirt')]); r = A.noise(X, 0 * X, Z, 2.4, 311)
    w.paint(X[m], 0 * X[m] + G, Z[m], {'packed_mud': 5, 'coarse_dirt': 3, 'rooted_dirt': 1, 'grass_block': 2})
    X, Z = np.meshgrid(np.arange(-5, 6), np.arange(-66, -27)); m = np.isin(w.a[G, Z + 512, X + 512], [S('grass_block'), S('dirt')]); w.paint(X[m], 0 * X[m] + G, Z[m], {'packed_mud': 5, 'coarse_dirt': 3, 'rooted_dirt': 1})
    X, Z = np.meshgrid(np.arange(-90, 6), np.arange(-59, -57)); m = np.isin(w.a[G, Z + 512, X + 512], [S('grass_block'), S('dirt')]); w.paint(X[m], 0 * X[m] + G, Z[m], {'packed_mud': 5, 'coarse_dirt': 2})
    # forecourt of the church
    X, Z = np.meshgrid(np.arange(-49, -20), np.arange(-66, -58)); q = (np.abs(X + 35) + np.abs(Z + 62)) % 6; f = A.noise(X, 0 * X, Z, 1.8, 312)
    ids = np.where(q == 0, S('polished_andesite'), np.where(q < 3, np.where(f > .82, S('granite'), S('polished_granite')), np.where(f < .12, S('cut_sandstone'), S('smooth_sandstone')))); ids = np.where((X == -49) | (X == -21) | (Z == -59), S('stone_bricks'), ids); ids = np.where(A.noise(X, 0 * X, Z, 2.6, 313) > .9, S('packed_mud'), ids)
    free = w.a[G + 1, Z + 512, X + 512] == 0; w.paint(X[free], 0 * X[free] + G, Z[free], lambda x, y, z: ids[free].ravel())


def _roads_top(w):
    """Raised pieces of pavement along the north edge: kerbs and steps for something that has to flow over them."""
    for a, b in VERGE:
        z1 = -56 if a > -10 else -56; c0 = {'stone_bricks': 3, 'polished_andesite': 3, 'andesite': 1, 'cracked_stone_bricks': 1}
        w.mix(a, G + 1, -58, b, G + 1, z1, c0); w.fill(a, G, -58, b, G, z1, 'stone_bricks'); w.fill(a, G + 2, -58, b, G + 2, z1, 'air')
        for x in range(a, b + 1):
            if a < -10: w.set(x, G + 1, -55, st('stone_brick', 'north') if (x - a) % 5 in (1, 2) else 'air')
        for x, f in ((a, 'east'), (b, 'west')): w.set(x, G + 1, -58, st('stone_brick', f)); w.set(x, G + 1, -56, st('stone_brick', f))
    w.mix(-62, G, -57, 0, G, -57, {'stone_bricks': 2, 'polished_andesite': 2, 'andesite': 1, 'cracked_stone_bricks': 1, 'packed_mud': 2}, only=['dirt_path', 'gravel', 'grass_block', 'coarse_dirt', 'stripped_jungle_wood', 'rooted_dirt', 'packed_mud', 'dirt'])
    w.fill(-63, G + 1, -57, 0, G + 1, -57, 'air')
    for x in range(-63, 1): w.set(x, _verge(x), -57, 'stone_bricks' if w.is_air(x, _verge(x), -57) else w.get(x, _verge(x), -57)); w.set(x, _verge(x) + 1, -57, 'air')


def _pick(w):
    """Small trees carry cocoa pods for fruit, which look like lanterns from near by: real oranges instead."""
    v = w.view(-91, G, -105, 25, 95, -18); ys, zs, xs = np.nonzero(w.names_mask(v, 'cocoa'))
    for y, z, x in zip(ys, zs, xs): x, y, z = int(x) - 91, int(y) + G, int(z) - 105; w.set(x, y, z, 'air'); X.put(w, x + .5, y + .95, z + .5, X._fruit(), 40 * (x + z), 1.25, '{view_range:.8f}')


def _nest(w, x, y, z, yaw, g):
    """Redbreast's nest on a stub of a branch."""
    kit(w, x, y, z, [(-4, 0, -4, 4, 1.4, 4, 'stripped_oak_log'), (-4.4, 1, -4.4, 4.4, 2.8, -3, 'hay_block'), (-4.4, 1, 3, 4.4, 2.8, 4.4, 'hay_block'), (-4.4, 1, -3, -3, 2.8, 3, 'hay_block'), (3, 1, -3, 4.4, 2.8, 3, 'hay_block'), (-1.6, 1.4, -1.6, -.4, 2.5, -.4, 'light_blue_concrete'), (.2, 1.4, .2, 1.4, 2.5, 1.4, 'light_blue_concrete')], yaw, 1., 'view_range:.8f')
    bird(w, x + .16, y + .1, z - .06, yaw, 'brown_wool', 'red_wool', s=1.15)


def _trees(w, g):
    # the favoured almond in front of the best corner, with its three nests
    flora.almond(w, -58, G, -49, size=1.05, old=False, autumn=.3, rng=np.random.default_rng(12))
    for k, (a, y, L) in enumerate(((205, 72.55, 1.9), (150, 73.5, 1.7), (260, 73.9, 2.1))):
        t = math.radians(a); x, z = -57.5 + L * math.cos(t), -48.5 + L * math.sin(t) * -1
        A.slat(w, (-57.5 + .3 * math.cos(t), y - .75, -48.5 - .3 * math.sin(t)), (x, y, z), 'acacia_wood', .2, .2, 1.); A.slat(w, (-57.5 + 1.1 * math.cos(t), y - .35, -48.5 - 1.1 * math.sin(t)), (x + .5, y + .55, z + .35), 'acacia_wood', .1, .1, 1.); F._d(w, x + .5, y + .45, z + .35, 'azalea_leaves[persistent=true]', .5, 30 * k, vr=.9); _nest(w, x, y + .06, z, 80 * k + 90, g)
    for dx, dz, f in ((-1, -2, 'north'), (0, -2, 'north'), (1, -2, 'north')): w.set(-58 + dx, G + 1, -49 + dz + 5, st('spruce', 'north'))
    w.replace(-54, 71, -47, -46, 75, -39, ['azalea_leaves', 'birch_leaves', 'mangrove_leaves', 'oak_leaves', 'jungle_leaves', 'acacia_leaves', 'pale_oak_leaves'], 'air')
    # the tree the creature hangs from, the tree the doctor was tied to
    flora.almond(w, -55, G, -33, size=.95, old=True, autumn=.2, rng=np.random.default_rng(5)); flora.almond(w, -10, G, -39, size=.92, old=False, limewash=True, autumn=.3, rng=np.random.default_rng(8)); flora.almond(w, -8, G, -53, size=.8, old=True, autumn=.4, rng=np.random.default_rng(21))
    w.replace(-19, 72, -48, -13, 78, -38, ['azalea_leaves', 'birch_leaves', 'mangrove_leaves', 'oak_leaves', 'jungle_leaves', 'acacia_leaves', 'pale_oak_leaves', 'hanging_roots', 'pale_hanging_moss'], 'air')
    # small trees in the beds
    flora.orange_tree(w, -23, G, -38, size=.8); flora.guava(w, -42, G, -36, size=.8)


def _kiosk(w, g):
    """Bandstand. The band has been replaced by a machine that does not ask for beer."""
    c = w.frame(-50, G, -43, 3); A.kiosk(c, 4, 'cal_almagre', 'zinc'); w.clear(-50, 76, -43, -50, 76, -43)
    w.set(-50, 75, -43, 'lantern[hanging=true]'); w.set(-50, 76, -43, 'iron_chain[axis=y]')
    F.table_round(w, -50, 71, -43, 'dark_oak'); pa.put(w, -49.5, 71.95, -42.5, 'gramophone', 270, .62); w.click(-49.5, 71.9, -42.5, 'mac_gramophone', 1., 1.1)
    for x, z, a in ((-51, -45, 'east'), (-51, -41, 'east'), (-52, -43, 'east')): F.chair(w, x, 71, z, a, 'bentwood')
    for x, z, a in ((-49.6, -44.6, 80), (-49.6, -40.8, 100)): kit(w, x, 71, z, [(-2, 0, -2, 2, .6, 2, 'polished_blackstone'), (-.35, .6, -.35, .35, 15, .35, 'polished_blackstone'), (-4, 15, -.8, 4, 20, 0, 'polished_blackstone'), (-3.4, 15.6, 0, 3.4, 19.8, .3, 'white_concrete')], a)
    kit(w, -52.2, 71, -41.4, [(-7, 0, -5, 7, 9, 5, 'red_concrete'), (-7.2, 0, -5.2, 7.2, 1.2, 5.2, 'gold_block'), (-7.2, 8, -5.2, 7.2, 9.2, 5.2, 'gold_block'), (-6.6, 9, -4.6, 6.6, 9.4, 4.6, 'white_wool'), (-4, 9.4, -1, 3, 9.9, -.4, 'stripped_oak_log')], 30); pb.put(w, -51.4, 71.55, -40.4, 'accordion', 100, .36)
    sign(w, -46, 72, -45, ['市政乐队', '本周罢工', '由机器代替'], None, 'spruce', 'black', rot=12)


def _stage(w, g):
    """Carnival, one minute after. Two thrones, two crowns, thirty-nine costumes and nobody in them."""
    c = w.frame(-19, G, -43, 1)                                 # front looks west to the fountain; back at z -6
    c.fill(-5, 1, -6, 5, 1, 0, 'air'); c.fill(-5, 2, -6, 5, 2, 0, 'spruce_planks')
    for x in range(-5, 6):
        c.set(x, 1, 0, ('red_wool', 'yellow_wool')[x % 2]); c.set(x, 1, -6, 'spruce_planks')
    for z in range(-5, 0): c.set(-5, 1, z, ('red_wool', 'yellow_wool')[z % 2]); c.set(5, 1, z, ('red_wool', 'yellow_wool')[z % 2])
    for x in (-1, 0, 1): c.set(x, 1, 1, st('spruce', 'north')); c.set(x, 2, 0, st('spruce', 'north'))
    for x in (-5, 5): c.fill(x, 3, -6, x, 7, -6, 'stripped_spruce_log'); c.set(x, 8, -6, 'spruce_fence'); c.set(x, 9, -6, 'spruce_fence'); c.fill(x, 3, 0, x, 6, 0, 'spruce_fence'); c.set(x, 7, 0, 'lantern')
    # painted canvas, gathered curtains, arch of paper flowers
    c.fill(-4, 3, -6, 4, 7, -6, 'light_blue_wool'); c.fill(-4, 3, -6, 4, 3, -6, 'cyan_wool'); c.fill(-1, 4, -6, 0, 5, -6, 'spruce_planks'); c.fill(-1, 4, -6, 0, 5, -6, 'light_blue_wool'); X.picture(c, -.8, 3.9, -5, 's', 'plaza_p_queen', X.painting('carnival_queen'), 2.6, 2.6, .06, 0., ('gold_block', .12, .12), 'view_range:1.f')
    for s in (-1, 1): c.fill(s * 4, 3, -5, s * 4, 7, -5, 'red_wool'); c.set(s * 3, 7, -5, 'red_wool')
    c.fill(-4, 8, -6, 4, 8, -6, 'red_wool'); c.fill(-5, 8, -5, 5, 8, -5, st('mangrove', 'north', 'top')); f = A.face(c, -5, 7, -4, 's')
    for k in range(22): a = k / 21; F._d(c, -4.6 + 10.2 * a, 7.4 + 1.1 * math.sin(math.pi * a) + .2 * (k % 2), -4.2 + .1 * (k % 3), ('pink_wool', 'yellow_wool', 'white_wool', 'magenta_wool', 'orange_wool')[k % 5], .42, 17 * k, vr=1.)
    for x in (-4, 0, 4): c.set(x, 3, -7, st('spruce', 'south')); c.set(x, 2, -7, 'spruce_fence'); c.set(x, 1, -7, 'spruce_fence'); A.slat(c, (x + .5, 7.6, -6.05), (x + .5, 3.6, -6.7), 'stripped_spruce_log', .14, .14, .9)
    f = A.face(c, 3, 4, -7, 'n'); f.prop(-.6, .76 + .1, .06, 'poster_circus', 1., 0, extra='{view_range:.9f}'); f.prop(2.2, .76 + .25, .06, 'poster_company', 1., 0, extra='{view_range:.9f}')
    # thrones
    for s, m in ((-2, X._throne_red()), (2, X._throne_blue())): X.put(c, s + .5, 3, -3.2, m, 8 * -np.sign(s), 1., '{view_range:1.2f}'); c.set(s, 3, -4, 'barrier')
    crown = lambda x, y, z, a, k=1.: kit(c, x, y, z, [(-3, 0, -3, 3, 1.6, -2.4, 'gold_block'), (-3, 0, 2.4, 3, 1.6, 3, 'gold_block'), (-3, 0, -3, -2.4, 1.6, 3, 'gold_block'), (2.4, 0, -3, 3, 1.6, 3, 'gold_block')] + [(u - .5, 1.6, v - .5, u + .5, 3.4, v + .5, 'gold_block') for u, v in ((-2.6, -2.6), (2.6, -2.6), (-2.6, 2.6), (2.6, 2.6), (0, 2.7), (0, -2.7))] + [(-.4, .6, 2.9, .4, 1.4, 3.2, 'red_concrete')], a, k)
    crown(-1.5, 3.7, -2.9, 20); crown(1.4, 3.02, -1.2, 70); kit(c, 2.7, 3.7, -2.8, [(-.4, 0, -6, .4, .8, 6, 'gold_block'), (-1, -.3, 6, 1, 1.4, 8, 'red_concrete')], 60); F._d(c, -1.4, 3.02, -1.6, 'white_wool', (1.6, .05, .7), 30); [F._d(c, -1.9 + .28 * k, 3.05, -1.75 + .16 * k, 'black_wool', (.07, .05, .12), 30) for k in range(6)]
    pb.put(c, 4.4, 3, -1.2, 'rifles_stack', 0, .5); F._d(c, 4.1, 3.02, -2.2, 'white_wool', (.9, .14, .7), 20); F._d(c, 4.2, 3.16, -2.3, 'white_wool', (.5, .1, .4), 60)
    sign(c, -4, 1, 1, ['狂欢节女王', '今年共两位', '请勿比较'], 'south', 'spruce', 'black')
    # the ground in front: 9 clowns, 4 Columbines, 17 kings from the pack, 1 devil, 3 musicians, 2 peers of France, 3 empresses of Japan
    spots = []
    while len(spots) < 39:
        x, z = float(g.uniform(-31, -20.4)), float(g.uniform(-51, -35.5))
        if math.hypot(x + 34.5, z + 42.5) < 6 or any(math.hypot(x - a, z - b) < 1.15 for a, b in spots) or not w.is_air(math.floor(x), G + 1, math.floor(z)): continue
        spots.append((x, z))
    for i, (x, z) in enumerate(spots): m = X.CARNIVAL[i]; X.put(w, x, G + 1.0, z, m[i % len(m)](), float(g.uniform(0, 360)), None, '{view_range:.8f}')
    # streamers and confetti
    for k in range(22):
        x, z = float(g.uniform(-32, -20.4)), float(g.uniform(-52, -34.6)); a = float(g.uniform(0, 6.3)); m = ('red_wool', 'yellow_wool', 'lime_wool', 'light_blue_wool', 'magenta_wool')[k % 5]
        if math.hypot(x + 34.5, z + 42.5) < 5.6 or not w.is_air(math.floor(x), G + 1, math.floor(z)): continue
        for j in range(3): x2, z2 = x + .55 * math.cos(a), z + .55 * math.sin(a); A.slat(w, (x, G + 1.012, z), (x2, G + 1.012, z2), m, .055, .01, .5); x, z, a = x2, z2, a + float(g.uniform(-1, 1))
    for k in range(24): x, z = float(g.uniform(-32, -20.2)), float(g.uniform(-52, -34.6)); w.is_air(math.floor(x), G + 1, math.floor(z)) and F._d(w, x, G + 1.003, z, ('red_concrete', 'yellow_concrete', 'lime_concrete', 'blue_concrete', 'pink_concrete')[k % 5], (.07, .008, .07), 30 * k, vr=.5)


def _levitation(w, g):
    """Father Nicanor and his chair, 3 metres up; below, the town divided into two bowls of beans."""
    x, y, z = -31.5, 74.4, -51.5; n = len(w.ents); F.chair(w, -32, 74, -52, 'south', 'velvet', seat='red')
    for e in w.ents[n:]: e['Tags'] = ['mac_plaza_keep']; e['Pos'][1] = nbt.Double(float(e['Pos'][1]) + .4)
    P.put(w, x, 74.92, z, 'father_nicanor', 0, sit=True); pa.put(w, x - .42, 75.22, z + .35, 'coffee_cup', 0, .24); w.ents[-1]['Tags'] = ['mac_plaza_keep']
    w.emit(x, 74.2, z, 'end_rod', (.35, .1, .35), .01, 1, 9, 48); w.emit(x, 74.1, z, 'white_ash', (.6, .2, .6), 0, 2, 6, 48); w.click(x, 74.3, z, 'mac_levitation', 1.2, 2.2)
    who = [('townswoman_a', -34.6, -50.4), ('townsman_a', -28.6, -50.2), ('townsman_b', -33.3, -48.6), ('townswoman_b', -30.2, -48.2), ('ursula', -29.4, -53.6), ('child_girl', -31.8, -49.4), ('worker', -35.2, -52.8), ('pilar_ternera', -28.1, -52.4), ('visitacion', -33.6, -54.4)]
    for i, (p, a, b) in enumerate(who): yaw = math.degrees(math.atan2(-(x - a), z - b)); P.put(w, a, G + 1, b, p, yaw + (0 if i % 4 else 35), pitch=-32 if i % 4 else 5, hand='{id:"minecraft:bowl",count:1}' if p == 'worker' else True)
    for k, (a, t) in enumerate(((-37, ['是奇迹', '请投豆一粒']), (-33, ['是巧克力', '请投豆一粒']))): w.set(a, G + 1, -47, 'decorated_pot[facing=south]'); F._d(w, a + .5, G + 1.98, -46.5, 'brown_terracotta', (.34, .06, .34)); sign(w, a, G + 1, -46, t, None, 'spruce', 'black', rot=0)
    sign(w, -38, G + 1, -46, ['目前票数', '七十三比七十三', '他还在上面'], None, 'spruce', 'black', rot=1)
    # where it happened the first time
    px, pz = -40.5, -51.5
    pa.put(w, px + .55, G + 1, pz + .45, 'coffee_cup', 200, .3); w.click(px + .55, G + 1, pz + .45, 'mac_chocolate', .6, .5)
    for s in (-1, 1): kit(w, px + .13 * s, G + 1.12, pz, [(-1.1, 0, -1, 1.1, .25, 2.6, 'black_concrete'), (-.9, 0, -2.8, .9, .25, -1.5, 'black_concrete')], 8 * s, 1., 'view_range:.8f')
    kit(w, px, G + 1, pz + .95, [(-.3, 0, -.3, .3, 1.92, .3, 'yellow_concrete'), (-1.4, 1.9, -.2, 1.4, 2.05, .2, 'red_concrete')])
    for k in range(18): a = 2 * math.pi * k / 18; k % 3 and F._d(w, px + 1.15 * math.cos(a), G + 1.003, pz + 1.15 * math.sin(a), 'white_concrete', (.05, .008, .34), -math.degrees(a), vr=.6)
    sign(w, -42, G + 1, -50, ['第一次升空处', '离地十二厘米', '杯子请勿添满'], None, 'spruce', 'black', rot=14)


def _executed(w, g):
    """The tree Dr Noguera was tied to."""
    x, z = -9.5, -38.5
    for y, r in ((70.7, .72), (71.1, .7), (71.5, .74)):
        for a in range(4): t = math.pi / 2 * a; F._d(w, x + r * math.cos(t), y, z + r * math.sin(t), 'stripped_oak_log', (.07, .07, 2 * r + .06), -math.degrees(t), vr=.8)
    A.slat(w, (x - .7, 70.75, z + .3), (x - 1.5, 70.02, z + .9), 'stripped_oak_log', .06, .06, .6); A.slat(w, (x - 1.5, 70.02, z + .9), (x - 2.1, 70.02, z + .5), 'stripped_oak_log', .06, .06, .6)
    for dx, y, dz in ((-.62, 71.9, .1), (-.6, 72.3, -.2), (-.62, 72.1, .32), (-.61, 71.7, -.15)): F._d(w, x + dx, y, z + dz, 'black_concrete', (.05, .06, .06))
    kit(w, x - 1.5, G + 1, z + 1.4, [(-1.6, 0, -4, 1.6, 3, 4, 'white_stained_glass'), (-.7, .8, 4, .7, 2.2, 6, 'white_stained_glass')], 60); [F._d(w, x - 1.95 + float(g.normal(0, .22)), G + 1, z + 1.75 + float(g.normal(0, .2)), 'white_concrete', .05) for _ in range(16)]
    kit(w, x - 1.1, G + 1, z - .7, [(-1.4, 0, -.4, 1.4, .3, .4, 'black_concrete'), (-1.2, .05, -.9, -.2, .35, .1, 'glass'), (.2, .05, -.9, 1.2, .35, .1, 'glass')], 30)
    sign(w, -12, G + 1, -37, ['诺格拉医生', '药丸全是糖', '子弹是真的'], None, 'spruce', 'black', rot=4)


def _creature(w, g):
    """It fell into the pit on a night in the end times. It had once had wings."""
    for x in range(-60, -56):
        for z in range(-37, -33): w.set(x, G + 1, z, 'air'); w.set(x, G, z, 'air'); w.set(x, G - 1, z, 'air'); w.set(x, G - 2, z, 'air'); w.set(x, G - 3, z, 'coarse_dirt' if (x + z) % 3 else 'mud')
    for x in range(-61, -55):
        for z in range(-38, -32):
            if not (-60 <= x <= -57 and -37 <= z <= -34):
                for y in (G - 2, G - 1): w.set(x, y, z, 'dirt' if y == G - 1 else 'coarse_dirt')
                w.set(x, G, z, ('packed_mud', 'coarse_dirt', 'rooted_dirt')[int(g.integers(3))]); w.name(x, G + 1, z) in ('air', 'light') or w.name(x, G + 1, z).endswith(('wood', 'leaves')) or w.set(x, G + 1, z, 'air')
    w.fill(-60, G - 2, -34, -60, G - 1, -34, 'packed_mud'); w.set(-59, G - 2, -34, 'coarse_dirt')                    # the caved-in corner is the way out
    for k in range(8): x, z = -59.7 + (k % 4) * .95, -36.6 + (k // 4) * 1.15; h = float(g.uniform(.9, 1.5)); F._d(w, x, G - 2, z, 'stripped_spruce_log', (.13, h, .13), 10 * k, vr=.8); F._d(w, x, G - 2 + h, z, 'stripped_spruce_log', (.06, .22, .06), 10 * k, vr=.8)
    for x, z, a in ((-58.3, -37.1, 85), (-59.9, -35.2, 10)): F._d(w, x, G + 1.0, z, 'spruce_planks', (.2, .05, 2.6), a, vr=.8)
    for x, z, m in ((-61, -36, 'coarse_dirt'), (-61, -35, sl('mud_brick')), (-60, -38, sl('mud_brick')), (-61, -37, 'coarse_dirt')): w.set(x, G + 1, z, m)
    F._d(w, -58.4, G - 1.98, -35.4, 'lime_stained_glass', (1.6, .02, 1.3), 20, vr=.8); [F._d(w, a, G + 1.004, b, 'lime_stained_glass', (s_, .012, s_ * .7), 30 * s_, vr=.8) for a, b, s_ in ((-56.4, -34.6, .5), (-55.6, -35.4, .7), (-54.8, -36.2, .9))]
    # hung by the ankles from a branch
    bx, bz = -55, -36
    for z in (-34, -35, -36): w.set(bx, 74, z, 'pale_oak_wood[axis=z]'); w.set(bx, 73, z, 'air') if not w.name(bx, 73, z).endswith('wood') or z != -33 else None
    x, y, z = -54.5, 74.0, -35.5; X.put(w, x, y - 3.05, z, X._creature(), 215, 1.04, '{view_range:1.2f}'); w.emit(x, 71.3, z, 'item_slime', (.05, .05, .05), 0, 1, 26, 30)
    # the fire that settled the question
    for a, b, k in ((-51.6, -33.6, 0), (-51.2, -33.2, 60), (-51.9, -33.0, 120)): F._d(w, a, G + 1, b, 'coal_block' if k else 'dark_oak_log[axis=z]', (.2, .16, 1.1), k, vr=.8)
    F._d(w, -51.6, G + 1.0, -33.2, 'gray_concrete_powder', (1.7, .05, 1.5), 20, vr=.8); w.emit(-51.6, 70.3, -33.2, 'smoke', (.3, .05, .3), .003, 1, 9, 36)
    sign(w, -54, G + 1, -31, ['投河算动物', '下葬算教徒', '镇长不敢选', '先烧了再说'], None, 'spruce', 'black', rot=1)


def _scarecrow(w, g):
    """Arcadio's school of war."""
    x, z = -43.5, -30.5
    kit(w, x, G + 1, z, [(-.8, 0, -.8, .8, 26, .8, 'stripped_oak_log'), (-11, 18.6, -.6, 11, 19.8, .6, 'stripped_oak_log'), (-4, 9, -2.4, 4, 20, 2.4, 'gray_wool'), (-9.4, 16.6, -1.6, -4, 20.2, 1.6, 'gray_wool'), (4, 16.6, -1.6, 9.4, 20.2, 1.6, 'gray_wool'), (-11, 17, -1.2, -9.4, 19.6, 1.2, 'hay_block'), (9.4, 17, -1.2, 11, 19.6, 1.2, 'hay_block'), (-3.4, 5, -2, 3.4, 9.4, 2, 'hay_block'), (-2.8, 20, -2.8, 2.8, 25.8, 2.8, 'hay_block'), (-1.6, 23, 2.8, -.6, 24, 3, 'black_concrete'), (.6, 23, 2.8, 1.6, 24, 3, 'black_concrete'), (-1.4, 21.4, 2.8, 1.4, 21.9, 3, 'black_concrete'), (-5, 25.4, -5, 5, 26.2, 5, 'hay_block'), (-2.8, 26, -2.8, 2.8, 28.6, 2.8, 'hay_block'), (4, 18.4, 1.7, 9, 19.8, 1.9, 'red_wool')]
        + [(a, b, 2.4, a + .7, b + .7, 2.6, 'black_concrete') for a, b in ((-2.6, 16), (1.2, 17.4), (.2, 13), (-1.4, 11), (2.4, 12.4), (-3, 13.4), (2, 15))], 20, 1.25, 'view_range:1.f')
    for a, b in ((-45, -30), (-42, -30)): w.set(a, G + 1, b, 'hay_block[axis=x]')
    w.set(-45, G + 2, -30, 'hay_block[axis=z]'); [F._d(w, -43.6 + float(g.normal(0, .8)), G + 1, -29.6 + float(g.normal(0, .5)) - .4, 'hay_block', (.3, .03, .2), 40 * k) for k in range(8)]
    # the firing class: school bench, wooden guns, red armbands
    F.bench(w, -46, G + 1, -37, 'south', 3, 'plank'); 
    for k, a in enumerate((-46.8, -45.6, -44.4)): A.slat(w, (a, G + 1.05, -35.9), (a + .06, G + 2.5, -36.4), 'stripped_oak_log', .07, .1, .7); F._d(w, a + .3, G + 1.56, -36.4, 'red_wool', (.26, .05, .2), 20 * k)
    P.put(w, -45.2, G + 1, -34.6, 'child_boy', -14); kit(w, -45.02, G + 1.72, -34.2, [(-.4, 0, -4, .4, .9, 9, 'stripped_oak_log')], -14)
    sign(w, -47, G + 1, -33, ['阿尔卡蒂奥', '军事教学法', '语文课改打靶'], None, 'spruce', 'black', rot=3)


def _market(w, g):
    """Where the avenue meets the main street: a loose knot of stalls, the water seller, children, dogs."""
    A.stall(w.frame(-18, G, -34, 0), 'frutas', 'ocre'); A.stall(w.frame(-26, G, -33, 1), 'dulces', 'rosa'); A.stall(w.frame(-14, G, -31, 3), 'pajaros', 'naranja')
    P.put(w, -17.5, G + 1, -35.4, 'nigromanta', 10)
    # water seller with his donkey
    w.animal(-29.5, G + 1, -36.4, 'donkey', 130, '{Tame:1b,equipment:{saddle:{id:"minecraft:saddle",count:1}}}'); P.put(w, -31.2, G + 1, -36.6, 'townsman_b', 250, hat='vueltiao')
    F._d(w, -30.2, 70.7, -36.0, 'barrel[facing=up]', (.5, .62, .5), 40, vr=.9); F._d(w, -28.9, 70.7, -36.9, 'barrel[facing=up]', (.5, .62, .5), 40, vr=.9); w.set(-32, G + 1, -38, 'barrel[facing=up]'); w.set(-33, G + 1, -38, 'water_cauldron[level=3]'); F._d(w, -31.5, G + 2, -37.5, 'white_concrete', (.12, .14, .12))
    sign(w, -32, G + 1, -36, ['河水 一桶一分', '井水 两分', '圣水 去隔壁'], None, 'spruce', 'black', rot=13)
    # dominoes in the shade
    F.table_round(w, -24, G + 1, -53, 'spruce'); pb.put(w, -23.5, G + 1.95, -52.5, 'dominoes', 0, .26); F.chair(w, -25, G + 1, -53, 'east', 'hide'); F.chair(w, -23, G + 1, -53, 'west', 'hide'); P.put(w, -24.5, G + 1.5, -52.5, 'jose_arcadio_segundo', 270, sit=True); P.put(w, -22.5, G + 1.5, -52.5, 'worker', 90, sit=True, hand=False)
    # children, hopscotch, hoop, kite, dogs
    P.put(w, -6.9, G + 1, -48.6, 'child_girl', 185); P.put(w, -8.6, G + 1, -46.2, 'child_boy', 215)
    for k, (dx, dz) in enumerate(((0, 0), (0, 1), (-.5, 2), (.5, 2), (0, 3), (-.5, 4), (.5, 4), (0, 5))):
        for u, v, a, b in ((-.45, 0, .03, .92), (.45, 0, .03, .92), (0, -.45, .92, .03), (0, .45, .92, .03)): F._d(w, -6.9 + dx * .95 + u, G + 1.003, -51.2 + dz * .95 + v, 'white_concrete', (a, .006, b), vr=.5)
    kit(w, -9.4, G + 1, -45.2, [(-5, 0, -.3, 5, .8, .3, 'stripped_oak_log'), (-5, 9.2, -.3, 5, 10, .3, 'stripped_oak_log'), (-5, .8, -.3, -4.2, 9.2, .3, 'stripped_oak_log'), (4.2, .8, -.3, 5, 9.2, .3, 'stripped_oak_log')], 30)
    w.animal(-10.6, G + 1, -46.8, 'wolf', 250, '{variant:"minecraft:pale"}'); w.animal(-20.6, G + 1, -30.8, 'wolf', 60, '{variant:"minecraft:woods",Sitting:1b}'); w.animal(-24.6, G + 1, -37.2, 'chicken', 40, '{variant:"minecraft:warm"}'); w.animal(-23.5, G + 1, -36.4, 'chicken', 200, '{variant:"minecraft:temperate"}')
    for x, z, a in ((-39.4, -40.2, 30), (-40.2, -41.4, 100), (-41., -39.6, 200), (-39.8, -44.6, 280), (-41.4, -42.6, 330), (-30.6, -46.3, 60), (-38.9, -47.9, 140), (-35.2, 73.05 - 73.05 - 38.2, 0)): F.dove(w, x, G + 1, z, a)


def stone_bench(c, w):
    c.fill(0, 1, 0, w - 1, 1, 0, st('polished_andesite', 'north')); [c.set(x, 1, 0, 'andesite_wall') for x in (-1, w)]


def _furniture(w, g):
    """Lamps, benches, flags, noticeboard."""
    for x, z in ((-46, -51), (-24, -45), (-41, -33), (-27, -29), (-59, -41), (-59, -30), (-8, -46), (-8, -31), (-52, -56), (-22, -56)):
        y = _verge(x) if z == -56 else G; w.is_air(x, y + 1, z) or w.name(x, y + 1, z).endswith('_slab') and w.set(x, y + 1, z, 'air'); A.lamp(w.frame(x, y, z), 'doble' if x % 2 else 'farol', 4)
    for x, z, t in ((-38, -34, 1), (-32, -33, 3), (-43, -46, 0), (-28, -39, 1), (-45, -56, 0), (-26, -56, 0), (-57, -56, 0)):
        c = w.frame(x, (_verge(x) if z == -56 else G), z, t); A.bench(c, 3, 'hierro') if z != -56 else stone_bench(c, 2)
    flags = [((-46, 73.6, -51), (-41, 80.2, -65.4)), ((-24, 73.6, -45), (-29, 80.2, -65.4))]
    for a, b in flags:
        n = len(w.ents); A.pennants(w, (a[0] + .5, a[1], a[2] + .5), (b[0] + .5, b[1], b[2] + .5), sag=1.6, step=1.2)
        for e in w.ents[n:]: e['Tags'] = ['mac_plaza_keep']
    # wall of notices
    c = w.frame(-22, G, -29, 0); c.clear(-1, 1, 0, 2, 4, 1); c.fill(-1, 1, 0, -1, 3, 0, 'spruce_fence'); c.fill(2, 1, 0, 2, 3, 0, 'spruce_fence'); c.fill(0, 2, 0, 1, 3, 0, 'spruce_planks'); c.fill(-1, 4, 0, 2, 4, 0, 'spruce_slab')
    sign(c, 0, 3, 1, ['镇长通告', '今日天气 晴', '不得有误'], 'south', 'spruce', 'black'); sign(c, 1, 3, 1, ['本镇至今', '无人去世', '墓地招租'], 'south', 'spruce', 'black'); sign(c, 0, 2, 1, ['寻物 羊铃一只', '拾到请摇'], 'south', 'spruce', 'black'); sign(c, 1, 2, 1, ['冰 摸 五里亚尔', '看 三十里亚尔', '去问吉卜赛人'], 'south', 'spruce', 'black')


def _funeral(w, g):
    """Colonel Gerineldo Marquez, stuck on the way to the cemetery in a piece of the four-year rain that has come with him."""
    X, Z = np.meshgrid(np.arange(-61, -48), np.arange(-26, -19)); d = np.hypot((X + 54.6) / 6., (Z + 23) / 3.4) + (A.noise(X, 0 * X, Z, 2., 321) - .5) * .5
    m = d < 1; ids = np.where(d < .82, S('mud'), S('muddy_mangrove_roots')); w.paint(X[m], 0 * X[m] + G, Z[m], lambda x, y, z: ids[m]); w.paint(X[m], 0 * X[m] + G + 1, Z[m], 'air', only=A._WEEDS)
    for x, z in ((-59, -22), (-58, -22), (-50, -24), (-51, -21), (-52, -21), (-57, -25), (-56, -25)):
        if w.name(x, G, z) == 'mud' and all(not w.is_air(x + a, G, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): w.set(x, G, z, 'water'); w.set(x, G - 1, z, 'mud')
    n = len(w.ents); c = w.frame(-54, G + 1, -23); F.cart(c, 0, 0, 0, 'west', None)
    for e in w.ents[n:]: e['Pos'][1] = nbt.Double(float(e['Pos'][1]) - .22)
    kit(c, .5, .72, .5, [(-5.4, 0, -15, 5.4, 7, 15, 'dark_oak_planks'), (-6, 7, -15.6, 6, 8.2, 15.6, 'dark_oak_planks'), (-4, 8.2, -13.6, 4, 9.2, 13.6, 'dark_oak_planks'), (-5.8, 2, -11, 5.8, 3, -10, 'gold_block'), (-5.8, 2, 10, 5.8, 3, 11, 'gold_block'), (-1, 9.2, -8, 1, 9.6, 6, 'gold_block'), (-3.4, 9.2, -5, 3.4, 9.6, -3, 'gold_block')], 90, 1., 'view_range:1.2f')
    for k in range(9): a = float(g.uniform(-28, 28)); x = -.9 + .32 * k; [A.slat(c, (x, 1.36 + .02 * k, .5), (x + .5 * math.sin(math.radians(a)), .86 + .02 * k, .5 + s_ * 1.02), ('green_wool', 'lime_terracotta', 'green_concrete')[k % 3], .3, .03, 1.) for s_ in (-1, 1)]
    for z, a in ((-23.35, 92), (-21.75, 86)): w.animal(-57.4, G + .8, z, 'cow', a, '{variant:"minecraft:warm"}')
    P.put(w, -58.8, G + .85, -24.6, 'worker', 300, hand='{id:"minecraft:stick",count:1}'); P.put(w, -51.4, G + .85, -24.2, 'townsman_a', 80)
    for dx in (-3, 0, 3): w.emit(-54.5 + dx, 80, -22.5, 'falling_water', (1.7, .4, 1.6), 0, 3, 2, 48); w.emit(-54.5 + dx, 70.05, -22.5, 'splash', (1.7, 0, 1.6), 0, 2, 3, 32)
    w.emit(-54.5, 81.5, -22.5, 'cloud', (2.6, .25, 1.6), .005, 2, 5, 60)
    sign(w, -50, G + 1, -26, ['赫里内勒多上校', '去墓地 借过', '雨是他自带的'], None, 'spruce', 'black', rot=9)


def plaza(w):
    g = w.rng; north = (-39, -31, -48); south = north + (-59, -44, -36, -20, -9, 0)              # doors and lanes on the other side of the street keep their trees away
    street.main_street(w, -62, 4, gaps=north, trees=False)
    for x in range(-61, 4):
        for z, phase, gaps in ((-27, 8, north), (-19, 2, south)):
            if x % 12 == phase and all(abs(x - q) > 4 for q in gaps): r = np.random.default_rng(x * 31 + z + 9000); old = r.random() < .5; flora.almond(w, x, w.ground(x, z), z, size=float(r.uniform(.78, 1.02)), old=old, limewash=not old and r.random() < .4, autumn=float(r.choice([0, .25, .4])), rng=r)
    _roads(w); _paving(w); _roads_top(w); _kiosk(w, g); A.fountain(w.frame(CX, G, CZ), 4, 'stone'); _stage(w, g)
    _trees(w, g); _levitation(w, g); _executed(w, g); _creature(w, g); _scarecrow(w, g); _market(w, g); _furniture(w, g); _funeral(w, g)


def churchyard(w):
    """Side garden of the church, x -62..-51, z -90..-67: a path, fruit trees, beans, and the pit in which the bell was cast."""
    g = w.rng; X_, Z = np.meshgrid(np.arange(-62, -50), np.arange(-90, -66)); t = A.noise(X_, 0 * X_, Z, 3.4, 401); path = np.abs(X_ + 54.5 + 1.2 * np.sin(Z * .22)) < 1.1
    ids = np.where(path, np.where(t > .5, S('polished_andesite'), S('cobblestone')), np.where(t > .62, S('packed_mud'), np.where(t > .5, S('coarse_dirt'), S('grass_block')))); w.paint(X_.ravel(), 0 * X_.ravel() + G, Z.ravel(), lambda x, y, z: ids.ravel()); w.fill(-62, G + 1, -90, -51, G + 6, -67, 'air')
    for a in ((-62, -90, -62, -67), (-61, -90, -51, -90), (-61, -67, -57, -67), (-52, -67, -51, -67)): w.fill(a[0], G + 1, a[1], a[2], G + 1, a[3], 'mangrove_planks'); w.fill(a[0], G + 2, a[1], a[2], G + 2, a[3], 'smooth_quartz'); w.fill(a[0], G + 3, a[1], a[2], G + 3, a[3], sl('mangrove'))
    for x in (-56, -52): w.fill(x, G + 1, -67, x, G + 3, -67, 'quartz_pillar'); w.set(x, G + 4, -67, 'mangrove_slab')
    flora.mango(w, -58, G, -73, size=.8); flora.orange_tree(w, -59, G, -80, size=.75)
    for x, z, k in ((-60, -69, 'rose'), (-60, -78, 'jasmine'), (-52, -71, 'fern'), (-52, -80, 'rose'), (-52, -87, 'mixed')): flora.shrub(w, x, G, z, k, 1)
    stone_bench(w.frame(-57, G, -78, 1), 3); A.lamp(w.frame(-56, G, -71), 'farol', 4); A.lamp(w.frame(-53, G, -84), 'farol', 4)
    # where the bell was cast: a brick pit, the clay mould in pieces, and the first attempt
    w.fill(-61, G - 1, -89, -57, G - 1, -86, 'packed_mud'); w.fill(-61, G, -89, -57, G, -86, 'bricks'); w.fill(-60, G, -88, -58, G, -87, 'air'); w.set(-57, G, -87, st('brick', 'west')); w.fill(-61, G + 1, -89, -57, G + 1, -86, 'air')
    X.put(w, -57.3, G + 1, -88.3, X._bell(), 30, .42, '{view_range:.9f}'); w.set(-58, G + 1, -89, 'barrier'); kit(w, -59.7, G, -87.2, [(-6, 0, -3, 6, 3, 3, 'packed_mud'), (-6, 3, -3, -3, 11, 3, 'packed_mud'), (3, 3, -3, 6, 8, 3, 'packed_mud'), (-3, 3, -3, 3, 5, -1, 'mud_bricks')], 25)
    kit(w, -60.4, G + 1, -86.4, [(-5, 0, -2, 0, 1.6, 0, 'cut_copper'), (-3, 0, 1, 2, 1.6, 3, 'cut_copper'), (-4, 1.6, -1, 1, 3.2, 1, 'cut_copper'), (3, 0, -3, 5, 2, 2, 'iron_block')], 15); kit(w, -58.6, G, -86.6, [(-4, 0, -4, 4, 6, 4, 'cauldron_side'), (-3, 5.4, -3, 3, 6.2, 3, 'magma_block'), (-.4, 3, 4, .4, 4, 18, 'stripped_oak_log')], 200)
    sign(w, -56, G + 1, -86, ['铸钟坑', '第一口有裂', '听着像咳嗽'], None, 'spruce', 'black', rot=13)
    pb.put(w, -54.6, G + 1, -76.8, 'rooster_fighting', 40); sign(w, -53, G + 1, -76, ['神甫的鸡', '只是在散步', '脚上不是刀'], None, 'spruce', 'black', rot=3)
    P.put(w, -58.3, G + 1, -84.6, 'townsman_b', 200, hand='{id:"minecraft:iron_hoe",count:1}')
    for x, z in zip(X_[~path], Z[~path]):
        if w.name(int(x), G, int(z)) == 'grass_block' and w.is_air(int(x), G + 1, int(z)) and g.random() < .2: w.set(int(x), G + 1, int(z), 'short_grass')


def _life(w):
    """Marks, sounds, things in the air."""
    w.mark('plaza', -35.5, 70, -26.5, yaw=178., title='广场', line='正午。神甫在天上，票数打平，午饭要凉了。')
    w.mark('church', -34.5, 73, -69.5, yaw=180., title='教堂', line='原计划世界第一大。现在是本镇第一大。')
    w.mark('bell_tower', -45.4, 98, -67.4, yaw=-14., pitch=9, title='钟楼', line='看得见全镇，也看得见炮弹是从哪边来的。')
    w.mark('rebeca', -58.5, 70, -53.5, yaw=112., title='丽贝卡的家', line='外面刚刷了漆。里面请别敲门。')
    w.sound_spot(-34.5, 72, -42.5, 'place.crowd_market', 720, 30, .7); w.sound_spot(-34.5, 71, -42.5, 'place.river', 600, 9, .45); w.sound_spot(-58, 74, -49, 'place.village_morning', 640, 12, .5)
    w.sound_spot(-54.5, 72, -22.5, 'place.rain_zinc', 600, 12, .6); w.sound_spot(-73, 73, -40, 'place.wind_low', 720, 9, .4); w.sound_spot(12, 72, -42, 'event.fire_wood', 400, 8, .6)
    w.sound_spot(-34.5, 78, -95, 'place.wind_low', 720, 14, .25)


def build(w, parts=None):
    w.tag = 'plaza'
    plaza(w); churchyard(w); church(w); rebeca(w); moscote(w); _pick(w); _life(w); X.sweep()
