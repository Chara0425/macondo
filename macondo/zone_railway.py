"""The railway: line from the lagoon in the south to the grey sea in the north, station of the banana years, yellow train, square the morning after,
tunnel, train without lights, burnt galleon ribs in the flowers.  Main track x = -170, bed at y 68, rails at 69.35, platforms at 70, coach floors at 72."""
import math

import numpy as np

from . import arch as A
from . import blocks as bl
from . import es
from . import flora
from . import furn as F
from . import people as P
from . import props_b as pb
from . import terrain                     # registers the colours of the map's own biomes
from . import zone_railway_people as RP
from . import zone_railway_props as Q
from . import zone_railway_walls as V
from .blocks import S
from .world import X0, Z0

TX, BED = -170, 68                       # track axis, y of the ballast block
put = Q.put


def slab(k, t='bottom'): return S(f'{k}_slab', type=t)


def st(k, f, half='bottom'): return S(f'{k}_stairs', facing=f, half=half)


def td(k, f, half='bottom', open=False): return S(f'{k}_trapdoor', facing=f, half=half, open=open)


def H(x, z, s=0):
    """Stable random number 0..1 of a column."""
    return float(A._h(np.array(x), np.array(s), np.array(z), 77 + s))


def bar(c, p, q, state, w=.1, h=.1, keep=False, sky=None, block=0, vr=1.5):
    """Thin straight bar between two free points."""
    dx, dy, dz = (b - a for a, b in zip(p, q)); hz = math.hypot(dx, dz); n = math.hypot(hz, dy); yaw = math.degrees(math.atan2(-dx, dz)) if hz > 1e-6 else 0
    e = ['view_range:%.1ff' % vr]
    if keep: e.append('Tags:["mac_keep"]')
    if sky is not None: e.append('brightness:{sky:%d,block:%d}' % (sky, block))
    c.block_display(*p, state, (w, h, n), yaw=yaw, pitch=-math.degrees(math.atan2(dy, hz)), shift=(-.5, -.5, 0), extra='{' + ','.join(e) + '}')


# ------------------------------------------------------------------ earthworks and track
def column(w, x, z, h, top, soil='dirt'):
    """Set one terrain column to height h (surface block `top`), solid below, open above."""
    c = w.a[:, z - Z0, x - X0]; g = int(w.height[z - Z0, x - X0])
    if h > g: c[g:h] = S(soil)
    c[max(0, h - 2):h] = np.where(bl.IS_AIR[c[max(0, h - 2):h]] | w.names_mask(c[max(0, h - 2):h], ['water']), S(soil), c[max(0, h - 2):h])
    c[h] = S(top); c[h + 1:max(g, h) + 30] = np.where(w.names_mask(c[h + 1:max(g, h) + 30], ['water']) & (np.arange(h + 1, max(g, h) + 30) <= 62), c[h + 1:max(g, h) + 30], 0)
    w.height[z - Z0, x - X0] = h


GRAVEL = ('gravel', 'gravel', 'gravel', 'andesite', 'cobblestone', 'gravel', 'tuff', 'coarse_dirt')


def bed(w, z0, z1, x=TX, half=4, y=BED, sleepers=True, solid=True, dirt=.08):
    """Ballast with sleepers from z0 to z1 (no rails)."""
    for z in range(z0, z1 + 1):
        for dx in range(-half, half + 1):
            r = H(x + dx, z)
            if abs(dx) == half and r < .3 and w.ground(x + dx, z) == y: continue
            k = GRAVEL[int(r * 7.99)] if abs(dx) > 2 or r > dirt else 'coarse_dirt'
            if solid: column(w, x + dx, z, y, k, 'andesite')
            else: w.set(x + dx, y, z, 'andesite' if k == 'gravel' else k)
            w.clear(x + dx, y + 1, z, x + dx, y + 1, z)
        if sleepers and z % 2 == 0:
            k = 'spruce' if H(x, z, 3) < .22 else 'dark_oak'
            for dx in range(-2, 3): w.set(x + dx, y + 1, z, td(k, 'north'))


def rails(w, z0, z1, x=TX, y=BED + 1, x1=None, y1=None, step=40, g=1.7, rust=False):
    """Pair of steel rails from z0 to z1; x1, y1 = position at the far end for sidings and ramps."""
    x1 = x if x1 is None else x1; y1 = y if y1 is None else y1; n = max(1, math.ceil((z1 - z0) / step))
    f = lambda t: (x + (x1 - x) * t, y + (y1 - y) * t, z0 + (z1 + 1 - z0) * t)
    for i in range(n):
        a, b = f(i / n), f((i + 1) / n)
        for s in (-g, g):
            p, q = (a[0] + .5 + s, a[1], a[2]), (b[0] + .5 + s, b[1], b[2])
            bar(w, (p[0], p[1] + .29, p[2]), (q[0], q[1] + .29, q[2]), 'waxed_exposed_copper' if rust else 'iron_block', .1, .12, True, 15, vr=4)


# ------------------------------------------------------------------ rolling stock.  Frame: y 0 = the layer of the rails, front at z = 0 looking south, body x -3..3, running back to -z
YELLOW, SILL, ROOF = 'yellow_concrete_powder', 'dark_oak', 'polished_andesite'


def engine(c, live=True, tender=7, sky=15):
    """Locomotive with cab and tender; live = the yellow one under steam, else the black one without lights. Length 19 + tender."""
    k = '' if live else '_k'; o = dict(keep=True, sky=sky); T, B2 = (YELLOW, 'bamboo_planks') if live else ('black_concrete', 'polished_deepslate'); FR = 'polished_blackstone'
    Z = lambda m: 1 - m                                   # metres behind the buffer beam -> free z
    L = 19 + tender; c.clear(-3, 1, -L + 1, 3, 11 if live else 9, 0)
    c.fill(-1, 1, -13, 1, 2, -1, FR); c.fill(0, 3, -13, 0, 5, -3, 'black_concrete'); c.fill(-1, 4, -13, 1, 4, -3, 'black_concrete')
    put(c, 'pilot' + k, .5, .32, Z(-.1), **o); put(c, 'pony' + k, .5, .35, Z(1.35), **o); put(c, 'cyl' + k, .5, .2, Z(3.1), **o)
    put(c, 'nose' + k, .5, 0, Z(2.9), **o); put(c, 'headlamp' + k, .5, 6.25, Z(1.9), **o); put(c, 'stack' + k, .5, 6.2, Z(3.6), **o)
    put(c, 'barrel' + k, .5, 0, Z(6.7), **o); put(c, 'barrel' + k, .5, 0, Z(11.4), **o); put(c, 'domes' + k, .5, 6.22, Z(8.9), **o)
    for s, yaw, v in ((1, 270, 'b'), (-1, 90, 'a')): put(c, f'drive_{v}{k}', .5 + s * 1.85, .35, Z(9.3), yaw, **o)
    for x in (-3, -2, 2, 3): c.fill(x, 2, -13, x, 2, -5, slab('dark_oak' if live else 'polished_blackstone', 'top'))
    for x in (-3, 3): c.set(x, 2, -4, st('dark_oak' if live else 'polished_blackstone', 'north', 'top'))
    # cab
    z0, z1 = -14, -18; c.fill(-3, 2, z1, 3, 2, z0, 'dark_oak_planks' if live else FR); c.fill(-1, 1, -L + 2, 1, 1, z0, FR)
    c.fill(-3, 3, z0, 3, 6, z0, T); c.fill(-2, 5, z0, -2, 5, z0, 'glass_pane'); c.fill(2, 5, z0, 2, 5, z0, 'glass_pane')
    for x in (-3, 3):
        f = 'west' if x < 0 else 'east'
        c.fill(x, 3, -17, x, 3, z0 - 1, B2); c.set(x, 4, -15, slab('bamboo' if live else 'polished_deepslate')); c.set(x, 4, -16, slab('bamboo' if live else 'polished_deepslate')); c.fill(x, 4, -17, x, 6, -17, T); c.fill(x, 6, -17, x, 6, -14, T)
        c.set(x, 5, -15, td('dark_oak', 'south', 'top', True))
    rf = 'mangrove' if live else 'polished_blackstone'
    for x in range(-4, 5):
        for z in range(z1, -11):
            if z > -13 and abs(x) > 3: continue
            c.set(x, 7, z, slab(rf, 'bottom' if abs(x) >= 3 else 'top'))
    c.fill(-1, 8, z1, 1, 8, -14, slab(rf))
    for x in (-2, 2): c.set(x, 7, z1, slab(rf, 'top'))
    put(c, 'backhead' + k, .5, 3, -14.02, 180, block=11 if live else 0, sky=4); c.set(0, 3, -15, S('light', level=11 if live else 0) if live else 'air')
    for x, i, f in ((3, 2, 'west'), (-3, -2, 'east')): c.set(x, 1, -18, st('dark_oak', f)); c.set(x, 2, -18, 'air'); c.set(i, 2, -18, st('dark_oak', f)); c.set(i, 1, -18, FR); c.fill(x, 3, -18, x, 6, -18, 'air')
    put(c, 'reverser', 2.3, 3, -15.4, 0); F.chair(c, 2, 3, -16, 'south', 'stool', seat='red_wool' if live else 'brown_wool'); F.chair(c, -2, 3, -16, 'south', 'stool', seat='red_wool' if live else 'brown_wool')
    # tender
    a, b = -19 - tender + 1, -19; c.fill(-3, 2, a, 3, 2, b, 'dark_oak_planks' if live else FR); c.fill(-3, 3, a, 3, 5, b, T); c.fill(-3, 4, a, 3, 4, b, B2); c.fill(-2, 4, a + 2, 2, 6, b, 'air'); c.fill(-3, 3, b, 3, 3, b, B2); c.fill(-3, 4, b, -3, 5, b, T); c.fill(3, 4, b, 3, 5, b, T)
    c.fill(-1, 3, b, 1, 3, b, st('polished_blackstone', 'north'))
    c.fill(-2, 4, a + 2, 2, 4, b - 1, 'coal_block'); c.fill(-2, 5, a + 2, 2, 5, a + 3, 'coal_block'); c.fill(-1, 6, a, 1, 6, a, slab('polished_blackstone'))
    put(c, 'coalheap', .5, 4.9, (a + b) / 2 + 1, 0, 1.7, keep=True, sky=sky); c.fill(-3, 6, a, 3, 6, a, S('dark_oak_trapdoor', facing='north', half='bottom')) if live else None
    for z in (a + 1.9, b - .9): put(c, 'bogie' + k, .5, .35, z + .5, **o)
    return L


def shell(c, L, wall=YELLOW, panel='bamboo_planks', sill=SILL, roof=ROOF, windows='glass_pane', bay=3, ends=2, cler='yellow_stained_glass_pane', floor='spruce_planks', hood=True):
    """Coach body: open platforms of `ends` blocks at both ends, walls with pairs of windows, clerestory roof. Inside: x -2..2, z -ends-1 .. -(L-ends-2), feet on y 3."""
    z0, z1 = -ends, -(L - 1 - ends); c.clear(-3, 1, -(L - 1), 3, 9, 0)
    c.fill(-1, 1, -(L - 1), 1, 1, 0, 'polished_blackstone')
    c.fill(-3, 2, z1, 3, 2, z0, f'{sill}_planks'); c.fill(-2, 2, z1 + 1, 2, 2, z0 - 1, floor)
    for z in (0, -(L - 1)):
        for e in range(ends): c.fill(-2, 2, z - e if z == 0 else z + e, 2, 2, z - e if z == 0 else z + e, f'{sill}_planks')
    c.fill(-3, 3, z1, 3, 6, z1, wall); c.fill(-3, 3, z0, 3, 6, z0, wall)
    for x in (-3, 3):
        c.fill(x, 3, z1, x, 3, z0, panel); c.fill(x, 4, z1, x, 5, z0, wall); c.fill(x, 6, z1, x, 6, z0, 'yellow_concrete' if wall == YELLOW else wall)
        n = z0 - z1 - 1; k = (n + 1) // bay; off = (n - (k * bay - 1)) // 2
        for i in range(k):
            for j in range(bay - 1): c.fill(x, 4, z0 - 1 - off - i * bay - j, x, 5, z0 - 1 - off - i * bay - j, windows)
    for z in (z0, z1): c.fill(-2, 3, z, 2, 3, z, panel); c.set(-2, 5, z, windows); c.set(2, 5, z, windows); c.fill(0, 3, z, 0, 5, z, 'air'); c.door(0, 3, z, 'north' if z == z0 else 'south', 'spruce' if sill == 'dark_oak' else 'dark_oak', open=z == z0)
    # roof
    e0, e1 = (0, -(L - 1)) if hood else (z0, z1)
    for x in (-3, 3): c.fill(x, 7, e1, x, 7, e0, slab(roof))
    for x, f in ((-2, 'west'), (2, 'east')):
        c.fill(x, 7, e1, x, 7, e0, slab(roof)); c.fill(x, 6, z1 + 1, x, 6, z0 - 1, st('birch' if sill == 'dark_oak' else 'dark_oak', f, 'top'))
    for x in (-1, 1): c.fill(x, 7, z1 + 1, x, 7, z0 - 1, cler)
    c.fill(-1, 7, z0, 1, 7, z0, wall); c.fill(-1, 7, z1, 1, 7, z1, wall); c.fill(-1, 8, z1, 1, 8, z0, slab(roof))
    if hood:
        for a, b in ((z0 + 1, e0), (e1, z1 - 1)): c.fill(-1, 7, a, 1, 7, b, slab(roof))
    # ends: railings, gangway, steps on the platform side
    for z, y in ((0, 0), (-(L - 1), 1)):
        for x in (-2, 2): c.set(x, 3, z, f'{sill}_fence'); c.fill(x, 4, z, x, 6, z, f'{sill}_fence')
        for x in (-1, 1): c.set(x, 3, z, 'iron_bars')
        zz = z - 1 if z == 0 else z + 1
        for x, f in ((3, 'west'), (-3, 'east')): c.set(x, 1, zz, st('dark_oak', f)); c.set(x - (1 if x > 0 else -1), 2, zz, st('dark_oak', f)); c.set(x, 2, zz, 'air'); c.set(x - (1 if x > 0 else -1), 1, zz, 'polished_blackstone')
    return z0, z1


def livery(c, L, ends, sign=None, line='red_concrete', gold='gold_block', text=None, bogies='', garland=True, sky=None):
    """Lining, class plates, lettering, trucks and garlands of a coach."""
    z0, z1 = 1 - ends, -(L - 1 - ends)
    for s in (-1, 1):
        x = .5 + s * 3.52
        bar(c, (x, 3.9, z1), (x, 3.9, z0), line, .05, .12, vr=2); bar(c, (x, 6.06, z1), (x, 6.06, z0), line, .05, .1, vr=2); bar(c, (x, 3.02, z1), (x, 3.02, z0), gold, .05, .07, vr=2)
        yaw = 270 if s > 0 else 90
        if sign:
            for z in (z0 - .55, z1 + .55): put(c, 'sign_' + sign, x + s * .03, 4.4, z, yaw, 1.05)
        if text: c.text(x + s * .02, 3.2, (z0 + z1) / 2, text, 2.3, yaw, color='#8a1c22')
        if garland:
            n = int((z0 - z1) // 3); a = ((z0 - z1) - 3 * n) / 2
            for i in range(n): put(c, 'garland' if i % 2 else 'garland_b', x + s * .22, 6.2, z0 - a - 1.5 - 3 * i, yaw, keep=True, sky=sky)
    for z in (-ends - 1.6 if ends else -2.4, -(L - ends) + 2.6 if ends else -(L) + 3.4): put(c, 'bogie' + bogies, .5, .35, z + .5, keep=True, sky=10)


def drape(c, x, y, z, h, w, cloth, side):
    """One gathered curtain at a coach wall: x = wall face, side = -1 west, 1 east wall; z = middle."""
    for k in range(3): c.block_display(x - side * (.07 + .04 * (k % 2)), y, z + (k - 1) * w / 3, cloth, (.1, h, w / 3 + .02), extra='{view_range:.5f}')


def windows_z(L, ends, bay=3):
    """Middle (free z) of each pair of windows of a shell."""
    z0, z1 = -ends, -(L - 1 - ends); n = z0 - z1 - 1; k = (n + 1) // bay; off = (n - (k * bay - 1)) // 2
    return [z0 - off - i * bay - (bay - 1) / 2 for i in range(k)]


def coachlamps(c, zs, y=8., level=13, name='coachlamp'):
    for z in zs: put(c, name, .5, y - 1.44, z); c.set(0, 6, math.floor(z), S('light', level=level))


def seat(c, who, x, y, z, yaw, **k): P.put(c, x, y, z, who, yaw=yaw, sit=True, **k)


def chicken(c, x, y, z, yaw, baby=False): c.animal(x, y, z, 'chicken', yaw, '{variant:"minecraft:%s",EggLayTime:999999%s}' % (('warm', 'temperate', 'cold')[int(abs(x * 7 + z * 3)) % 3], ',Age:-2000000000' if baby else ''))


def third_class(c, L=17):
    """Wooden benches, hens, bundles; the ticket says seated, nobody asks what."""
    z0, z1 = shell(c, L, windows='air'); livery(c, L, 2, 'c3', text='马 孔 多 铁 路')
    for x in (-3, 3):                                                         # open windows with louvred shutters, some let down
        for i, zm in enumerate(windows_z(L, 2)):
            for j in (0, -1):
                z = math.floor(zm) + j + (0 if zm % 1 else 0); q = H(x + 40, i * 7 + j, 5)
                if c.is_air(x, 5, z): c.set(x, 5, z, td('jungle', 'west' if x < 0 else 'east', 'top', q < .55))
                if c.is_air(x, 4, z): c.set(x, 4, z, 'iron_bars' if q > .82 else 'air')
    for z in range(z1 + 1, z0): c.set(0, 2, z, S('stripped_spruce_log', axis='z'))
    zs = [(-2.42, 180, 's'), (-4.95, 0, ''), (-7.5, 0, ''), (-10.05, 0, ''), (-12.58, 0, 's')]
    for z, yaw, v in zs:
        for x in (-1., 2.): put(c, 'bench3' + v, x, 3, z, yaw)
    for i, z in enumerate((-4.6, -7.7, -10.8)): put(c, 'rack' + ('_b' if i % 2 == 0 else ''), -1.54, 4.95, z, 270); put(c, 'rack' + ('' if i % 2 == 0 else '_b'), 2.54, 4.95, z, 90)
    coachlamps(c, (-4.5, -10.5))
    # people and their things
    seat(c, 'rail_widow', -1.5, 3.47, -5.35, 180); seat(c, 'child_girl', -.6, 3.47, -5.35, 180); seat(c, 'worker', 2.4, 3.47, -4.6, 0, hand=False)
    seat(c, 'rail_drummer', 2.4, 3.47, -10.45, 180)
    F.prop(c, 1.35, 3.47, -4.6, 'bird_cage_small', .6, 20); F.prop(c, -.55, 3.47, -4.55, 'bread_basket', .5, 90); F.prop(c, -1.5, 3, -6.2, 'mango_basket', .55); F.prop(c, 1.5, 3.47, -10.5, 'rooster_fighting', .6, 200)
    F.sack(c, -1.4, 3, -8.6, 'rice', .8, 20); F.sack(c, 2.5, 3, -6.2, 'closed', .75, 80); F.sack(c, 2.45, 3, -11.4, 'maize', .8, -10); F.prop(c, -.5, 3, -11.3, 'suitcase', .7, 75)
    chicken(c, .5, 3, -6.4, 30); chicken(c, 1.3, 3, -8.8, 200); chicken(c, .35, 3, -9.5, 120, True); chicken(c, .7, 3, -9.9, 80, True); chicken(c, -1.6, 3.47, -12.4, 320)
    F.prop(c, -.6, 3.47, -12.6, 'banana_bunch', .5, 30); F._i(c, 1.6, 3.5, -12.55, 'egg', .3, 30, True); F.prop(c, 2.3, 3.47, -12.5, 'playing_cards', .4, 80); F.prop(c, 1.5, 3, -11.8, 'banana_stem', 1.1, 0)
    c.sign(-2, 4, -3, ['活鸡请', '坐自己', '的位子'], facing='east', wood='birch') if c.name(-3, 4, -3) != 'air' else None
    c.sign(2, 4, z1 + 1, ['吐痰请', '吐在', '过去'], facing='south', wood='birch')
    F._i(c, .5, 3.02, -5.4, 'wheat_seeds', .4, 10, True); F._i(c, .3, 3.02, -7.9, 'melon_slice', .35, 70, True)


def first_class(c, L=17):
    """Red plush, two bays and a ladies' compartment; the nun and the girl who will not speak again."""
    z0, z1 = shell(c, L, floor='dark_oak_planks'); livery(c, L, 2, 'c1', text='马 孔 多 铁 路')
    ws = windows_z(L, 2)
    for zm in ws:
        for s, x in ((-1, -2.), (1, 3.)):
            for o in (-1.05, 1.05): drape(c, x, 3.95, zm + o, 2.0, .42, 'red_wool', s)
            c.block_display(x - s * .1, 5.72, zm, 'red_terracotta', (.18, .26, 2.6), extra='{view_range:.5f}'); c.block_display(x - s * .12, 5.7, zm, 'gold_block', (.16, .05, 2.6), extra='{view_range:.5f}')
    for z in range(z1 + 1, z0): c.set(0, 3, z, 'red_carpet' if z not in (z1 + 1, z0 - 1) else 'yellow_carpet')
    # dado and glass partition in front of the ladies' compartment
    pz = z1 + 5
    for x in (-2, -1, 1, 2): c.set(x, 3, pz, 'dark_oak_planks'); c.fill(x, 4, pz, x, 5, pz, 'white_stained_glass_pane')
    c.fill(-1, 6, pz, 1, 6, pz, 'dark_oak_planks'); c.set(0, 7, pz, 'dark_oak_planks'); c.door(0, 3, pz, 'north', 'dark_oak', open=True)
    for z, yaw in ((-2.52, 180), (-5.45, 0)):
        for x in (-1., 2.): put(c, 'seat1', x, 3, z, yaw)
    for x in (-1.45, 2.45): F.table_round(c, math.floor(x), 3, -4, 'dark_oak', 'white', 9, 11)
    F.prop(c, -1.5, 3.72, -3.5, 'coffee_pot', .3, 40); F.prop(c, -1.25, 3.72, -3.7, 'coffee_cup', .2); F.prop(c, 2.5, 3.72, -3.5, 'book_stack', .34, 20)
    for x in (-1., 2.): put(c, 'seat1', x, 3, -7.05, 180)
    put(c, 'seat1', -1., 3, z1 + .56, 0); put(c, 'seat1', 2., 3, z1 + .56, 0)
    for i, z in enumerate((-4., -7.6)): put(c, 'rack' + ('' if i else '_b'), -1.54, 4.95, z, 270); put(c, 'rack' + ('_b' if i else ''), 2.54, 4.95, z, 90)
    put(c, 'rack', -1.54, 4.95, z1 + 2.6, 270); coachlamps(c, (-4.5, -7.6, z1 + 2.5))
    seat(c, 'nun', -1.45, 3.52, z1 + .75, 0); seat(c, 'meme', -.55, 3.52, z1 + .75, 0); F.prop(c, 2., 3.52, z1 + .85, 'suitcase', .7, 10)
    F.plant(c, 2, 3, pz - 1, kind='fern', s=1.3); F.prop(c, -1.4, 3, pz - .6, 'umbrella_closed', 1., 40, vr=.5)
    seat(c, 'amaranta_ursula', 2.45, 3.52, -5.1, 0); F.prop(c, 1.45, 3.52, -5.15, 'bird_cage_tall', .95, 20); seat(c, 'mr_herbert', -1.45, 3.52, -2.85, 180, hat=False, hand=False); F.prop(c, -.6, 3.52, -2.8, 'hat_pith', .45, 150)
    F.prop(c, -1.5, 3.52, -5.0, 'banana_bunch', .45, 60); F.prop(c, 1.5, 3.52, -7.4, 'music_box', .36, 180)
    F.prop(c, 2.4, 3, -8.4, 'suitcase', .75, 90)
    F.prop(c, 1.55, 3.52, z1 + .8, 'embroidery_frame', .55, 0); F._i(c, -.2, 3.02, z1 + 2.4, 'poppy', .35, 40, True); F._i(c, .8, 3.02, -4.4, 'paper', .4, 20, True)


def dining_car(c, L=16):
    """Tables for two under coral lamps, and a galley where the soup is always the same soup."""
    z0, z1 = shell(c, L, floor='birch_planks'); livery(c, L, 2, 'dine', text='餐 车')
    for zm in windows_z(L, 2):
        for s, x in ((-1, -2.), (1, 3.)):
            for o in (-1.05, 1.05): drape(c, x, 3.95, zm + o, 2.0, .4, 'white_wool' if zm > -9 else 'white_terracotta', s)
            c.block_display(x - s * .1, 5.66, zm, 'green_terracotta', (.16, .3, 2.6), extra='{view_range:.5f}')
    k = z1 + 4                                                                # partition: north of it the galley
    for z in range(k + 1, z0): c.set(0, 2, z, 'dark_oak_planks'); c.set(0, 3, z, 'green_carpet')
    for x in (-2, -1, 1, 2): c.fill(x, 3, k, x, 5, k, 'dark_oak_planks')
    c.fill(-1, 6, k, 1, 6, k, 'dark_oak_planks'); c.set(0, 7, k, 'dark_oak_planks'); c.set(-1, 4, k, 'air'); c.set(-1, 5, k, td('dark_oak', 'south', 'top', True))
    for zt in (-3.95, -6.75):
        for x, s in ((-1.35, -1), (2.35, 1)):
            put(c, 'tableset', x, 3.88, zt, 90); c.block_display(x, 3, zt, 'dark_oak_fence', (.6, .88, .6), extra='{view_range:.5f}')
            for dz, f in ((1, 180), (-1, 0)): F.prop(c, x - s * .05, 3, zt + dz * 1.0, 'bentwood_chair', 1.05, f)
    coachlamps(c, (-3.9, -6.8, z1 + 2.4))
    seat(c, 'townsman_a', -1.35, 3.5, -2.9, 180, hat=False); seat(c, 'fat_matron', 2.3, 3.5, -7.8, 0, hat=False, hand=False); put(c, 'champagne', 1.35, 3, -5.35)
    P.put(c, .5, 3.06, k + 1.2, 'rail_waiter', yaw=15, hand='{id:"minecraft:rabbit_stew",count:1}')
    # galley
    c.fill(-2, 2, z1 + 1, 2, 2, k - 1, 'polished_andesite'); c.set(-2, 3, z1 + 2, S('furnace', facing='east', lit=True)); c.set(-2, 3, z1 + 3, S('smoker', facing='east', lit=False)); c.set(-2, 3, z1 + 1, 'barrel'); c.set(-2, 4, z1 + 2, 'iron_bars')
    c.fill(-2, 5, z1 + 2, -2, 6, z1 + 2, 'polished_blackstone_wall'); F.pot(c, -1.5, 4, z1 + 3.4, .42); F.prop(c, -1.45, 4., z1 + 1.5, 'coffee_pot', .34, 90)
    for z in range(z1 + 1, k): c.set(2, 3, z, S('dark_oak_planks'))
    F.prop(c, 2.45, 4, z1 + 1.5, 'bread_basket', .6, 80); F.prop(c, 2.45, 4, z1 + 2.5, 'soup_tureen', .45, 90); F.prop(c, 2.45, 4, z1 + 3.4, 'plate_setting', .6, 90)
    F.shelf(c, 2, 5, z1 + 2, 'west', ('honey_bottle', 'bowl', F.bottle(0x7a1f2b))); F.shelf(c, 2, 5, z1 + 3, 'west', (F.bottle(0x305a2c), F.bottle(0xb8862b), 'bowl'))
    for q in range(3): F.pan(c.frame(-2, 0, z1 + 1 + q, 3), .5, 5.3, .06, .34) if q != 1 else None
    F.prop(c, .5, 6.9, z1 + 1.6, 'fish_string', .8, 90, hang=True); F.prop(c, 1.4, 3, z1 + 1.5, 'mango_basket', .5); F.sack(c, -.6, 3, z1 + 1.4, 'flour', .7)
    P.put(c, -.35, 3, z1 + 3.0, 'rail_cook', yaw=95, hand='{id:"minecraft:wooden_shovel",count:1}')
    c.sign(2, 5, k + 1, ['今日', '香蕉汤', '香蕉饭', '香蕉'], facing='south', wood='dark_oak', color='yellow')


def mail_van(c, L=12):
    """Letters by the hundred, a steaming kettle, and a long heavy Christmas box for doña Fernanda."""
    c.clear(-3, 1, -(L - 1), 3, 9, 0); z1 = -(L - 1); c.fill(-1, 1, z1, 1, 1, 0, 'polished_blackstone'); c.fill(-3, 2, z1, 3, 2, 0, 'dark_oak_planks'); c.fill(-2, 2, z1 + 1, 2, 2, -1, 'spruce_planks')
    c.walls(-3, 3, z1, 3, 6, 0, YELLOW); c.fill(-3, 3, z1, -3, 3, 0, 'bamboo_planks'); c.fill(3, 3, z1, 3, 3, 0, 'bamboo_planks'); c.fill(-2, 3, 0, 2, 3, 0, 'bamboo_planks'); c.fill(-2, 3, z1, 2, 3, z1, 'bamboo_planks')
    for x in (-3, 3):
        c.fill(x, 7, z1, x, 7, 0, slab(ROOF)); c.fill(x // 3 * 2, 7, z1, x // 3 * 2, 7, 0, slab(ROOF))
        for z in (-2, z1 + 2): c.fill(x, 5, z, x, 5, z, 'iron_bars')
    c.fill(-1, 7, z1, 1, 7, 0, 'bamboo_planks'); c.fill(-1, 8, z1, 1, 8, 0, slab(ROOF)); c.fill(0, 7, z1 + 1, 0, 7, -1, 'air'); [c.fill(x, 7, z1 + 1, x, 7, -1, slab(ROOF, 'top')) for x in (-1, 1)]
    d = -(L // 2); c.fill(3, 3, d - 1, 3, 5, d + 1, 'air')                    # wide sliding door on the platform side, pushed back
    bar(c, (3.62, 6.02, z1 + 1), (3.62, 6.02, 0), 'polished_blackstone', .08, .08)
    for k, zz in enumerate((d + 2.05, d + 3.05)): c.block_display(3.6, 3.02, zz + .5, 'spruce_planks', (.1, 2.95, .98), extra='{view_range:1.5f}')
    for yy in (3.3, 5.3): c.block_display(3.67, yy, d + 3.05, 'polished_blackstone', (.05, .16, 1.94), extra='{view_range:1.f}')
    c.block_display(3.68, 4.2, d + 2.4, 'iron_block', (.08, .5, .08))
    c.set(3, 1, d, st('dark_oak', 'west')); c.set(3, 2, d, 'air'); c.set(2, 2, d, st('dark_oak', 'west')); c.set(2, 1, d, 'polished_blackstone')
    livery(c, L, 0, None, text=None, garland=False); put(c, 'sign_mail', 4.05, 4.3, -1.5, 270, 1.05); put(c, 'garland', 3.74, 6.2, -2.3, 270, keep=True); put(c, 'garland_b', 3.74, 6.2, z1 + 2.4, 270, keep=True); put(c, 'garland', -2.74, 6.2, -3.5, 90, keep=True); put(c, 'garland_b', -2.74, 6.2, -8., 90, keep=True)
    # inside
    put(c, 'mailrack', -1.72, 3.9, -4., 270); put(c, 'mailrack', -1.72, 3.9, -7.05, 270)
    for z in range(-9, -2): c.set(-2, 3, z, S('spruce_slab', type='top'))
    F.table(c, 0, 3, -2, 'south', 3, 1, 'oak'); F.prop(c, -.2, 4.05, -1.5, 'coffee_pot', .36, 90); F._i(c, .55, 4.05, -1.45, 'paper', .4, 20, True); F._i(c, .8, 4.06, -1.6, 'paper', .4, -35, True); F._i(c, 1.2, 4.05, -1.4, 'writable_book', .4, 10, True); F.oil_lamp(c, 1.75, 4.05, -1.4)
    P.put(c, .6, 3, -2.6, 'rail_mail', yaw=0, hand='{id:"minecraft:paper",count:1}')
    for x, z, n, s in ((2.3, -2.6, 'mailbag', 1), (2.2, -3.5, 'mailbag_b', .9), (-.9, z1 + 1.6, 'mailbag', 1.05), (.1, z1 + 1.5, 'mailbag', .95), (-.4, z1 + 2.5, 'mailbag_b', 1), (.3, -8.7, 'mailbag', .8)): put(c, n, x, 3, z, H(int(x * 9), int(z * 9)) * 60 - 30, s)
    c.fill(2, 3, z1 + 1, 2, 3, z1 + 3, S('stripped_spruce_log', axis='z')); c.set(1, 3, z1 + 1, 'spruce_planks')           # the long lead-lined box
    for z in (z1 + 1.35, z1 + 2.5, z1 + 3.65): c.block_display(2.5, 3, z, 'polished_blackstone', (1.06, 1.03, .08))
    c.sign(1, 3, z1 + 2, ['圣诞礼物', '费尔南达', '亲启 很沉', '勿问'], facing='west', wood='spruce')
    F.prop(c, 2.45, 4.02, z1 + 2., 'bird_cage_small', .55, 80); F.prop(c, 1.45, 4.02, z1 + 1.5, 'toy_monkey_drum', .5, 40)
    coachlamps(c, (-3., -8.5), 8.); c.sign(2, 5, -3, ['拆信', '请用', '蒸汽'], facing='west', wood='birch')


def brown_coach(c, L=16):
    """Private coach of the banana company: glass roof, mahogany, bishop's velvet, champagne on ice, nobody at home."""
    W = 'mangrove_planks'; z0, z1 = shell(c, L, wall=W, panel='stripped_mangrove_log', sill='dark_oak', roof='dark_oak', floor='dark_oak_planks', cler='air', hood=True, bay=4)
    c.clear(-2, 6, z1 + 1, 2, 8, z0 - 1)
    for z in range(z1 + 1, z0):                                             # vault of glass on gilt ribs
        rib = (z - z0) % 3 == 0
        for x in (-3, 3): c.set(x, 7, z, slab('mangrove'))
        for x, f in ((-2, 'west'), (2, 'east')): c.set(x, 7, z, 'waxed_cut_copper' if rib else 'glass')
        c.fill(-1, 8, z, 1, 8, z, 'waxed_cut_copper_slab' if rib else 'glass')
        if rib: c.fill(-1, 8, z, 1, 8, z, slab('waxed_cut_copper'))
    c.fill(-1, 8, z0, 1, 8, z0, slab('mangrove')); c.fill(-1, 8, z1, 1, 8, z1, slab('mangrove'))
    livery(c, L, 2, None, line='gold_block', text='M. B.', garland=False)
    for zm in windows_z(L, 2, 4):
        for s, x in ((-1, -2.), (1, 3.)):
            for o in (-1.4, 1.4): drape(c, x, 3.5, zm + o, 2.5, .62, 'purple_wool', s)
            c.block_display(x - s * .12, 5.78, zm, 'purple_terracotta', (.22, .3, 3.5), extra='{view_range:.5f}'); c.block_display(x - s * .14, 5.74, zm, 'gold_block', (.2, .05, 3.5), extra='{view_range:.5f}')
            X = .5 + s * 3.53                                                 # white frames and gilt sills outside
            for y, h_ in ((3.94, .12), (5.96, .12)): c.block_display(X, y, zm, 'smooth_quartz', (.08, h_, 3.3), extra='{view_range:1.2f}')
            for o in (-1.56, 1.56): c.block_display(X, 4.0, zm + o, 'smooth_quartz', (.08, 2., .14), extra='{view_range:1.2f}')
            c.block_display(X + s * .05, 6.12, zm, 'gold_block', (.14, .06, 3.5), extra='{view_range:1.2f}')
    k = z1 + 5
    F.rug(c, -1, k + 1, 1, z0 - 1, 3, 'persian'); c.fill(-2, 3, k, 2, 6, k, W); c.fill(-1, 7, k, 1, 7, k, W); c.door(0, 3, k, 'north', 'dark_oak', open=True); c.fill(-2, 3, k, -2, 3, k, 'stripped_mangrove_log')
    # saloon
    put(c, 'chaise', -1.48, 3, -5.1, 270); put(c, 'throne', 2.4, 3, -3.6, 90); put(c, 'throne', 2.4, 3, -6.6, 90); put(c, 'pouf', 1.35, 3, -3.6)
    F.table_round(c, 2, 3, -6, 'dark_oak', None, 12, 11); F.prop(c, 2.5, 3.7, -5.3, 'chess_board', .5, 90); F.table_round(c, -2, 3, -3, 'dark_oak', None, 13, 13); F.prop(c, -1.5, 3.82, -2.55, 'gramophone', .62, 200); c.click(-1.5, 3, -2.5, 'mac_gramophone', .8, 1.6)
    put(c, 'champagne', -1.4, 3, -7.0); F.prop(c, .55, 3.05, -4.9, 'hat_panama', .45, 30); F.prop(c, 1.35, 3.47, -3.6, 'coffee_cup', .22, 40); F.globe(c, 2.4, 3, -7.9, .75) if k < -8 else None
    F.chandelier(c, 0, 7, -5, 'crystal', 0, 6); c.set(0, 5, -5, S('light', level=13)); F.wall_lamp(c, -2, 5, k + 1, 'south', 'electric'); F.wall_lamp(c, 2, 5, k + 1, 'south', 'electric')
    F.mirror_wall(c, 0, 5, k + 1, 'south', 2, 4, h=20); F.prop(c, -1.45, 3.82, -2.2, 'coffee_cup', .22, 30)
    # bedroom
    F.bed_simple(c, -2, 3, z1 + 1, 'south', 'white', 'purple', 'dark_oak'); F.side_table(c, -1, 3, z1 + 1, 'south', thing='oil_lamp'); F.washbasin(c, 2, 3, z1 + 1, 'south'); F.chest_of_drawers(c, 2, 3, z1 + 3, 'west', w=2, mirror=False)
    F.rug(c, -1, z1 + 2, 1, z1 + 4, 3, 'blue'); F.safe(c, -2, 3, k - 1, 'east'); F.prop(c, -1.5, 4.25, k - .5, 'money_bundle', .4, 60); c.set(0, 5, z1 + 2, S('light', level=11)); F.fan(c, 0, 7, z1 + 3, light=False)
    for z in (-1, -(L - 2)): c.set(4, 0, z, st('dark_oak', 'west')); c.set(-4, 0, z, st('dark_oak', 'east'))
    for z in (0, -(L - 1)): c.set(0, 6, z, S('lantern', hanging=True))


# ------------------------------------------------------------------ the station.  World coordinates; floors at y 69 (feet 70), upper floor at y 75 (feet 76), roof deck at y 80 (feet 81)
BASE, BOARD, WHITE, POST, TRIM = 'dark_prismarine', 'warped_planks', 'pale_oak_planks', 'stripped_mangrove_log', 'mangrove'


def timber(w, x0, z0, x1, z1, y0, h, posts=(), upper=False):
    """Board wall of the station: green foot, white boards, red posts at the given x or z, red wall plate."""
    ax = 'x' if z0 == z1 else 'z'
    for k in range(h): w.fill(x0, y0 + k, z0, x1, y0 + k, z1, WHITE if upper or k > 1 else BASE if k == 0 else BOARD)
    w.fill(x0, y0 + h - 1, z0, x1, y0 + h - 1, z1, S(POST, axis=ax))
    for p in posts:
        if ax == 'x': w.fill(p, y0, z0, p, y0 + h - 1, z0, POST)
        else: w.fill(x0, y0, p, x0, y0 + h - 1, p, POST)


_DV = {'s': (0, 1, 'south'), 'n': (0, -1, 'north'), 'e': (1, 0, 'east'), 'w': (-1, 0, 'west')}


def window(w, x, y, z, side, n=2, h=2, pane='glass_pane', shut='waxed_oxidized_copper', hood=True, open=True, sill='mangrove'):
    """Sash window n wide from (x, z) on, in a wall that looks to `side`; folded shutters, sill and hood outside."""
    dx, dz, f = _DV[side]; ax, az = (1, 0) if dz else (0, 1)
    for i in range(n):
        for k in range(h): w.set(x + i * ax, y + k, z + i * az, pane)
        w.set(x + i * ax + dx, y - 1, z + i * az + dz, slab(sill, 'top'))
        if hood: w.set(x + i * ax + dx, y + h, z + i * az + dz, slab(sill))
        if not open:
            for k in range(h): w.set(x + i * ax + dx, y + k, z + i * az + dz, td(shut, f, 'bottom', True))
    if open:
        for k in range(h):
            for i in (-1, n): w.set(x + i * ax + dx, y + k, z + i * az + dz, td(shut, f, 'bottom', True))


def lampat(w, x, y, z):
    """Lantern hanging at (x, y, z) on a chain from whatever is above."""
    w.set(x, y, z, S('lantern', hanging=True)); y += 1
    while w.is_air(x, y, z): w.set(x, y, z, S('iron_chain', axis='y')); y += 1


def beams(w, x0, z0, x1, z1, y, wood='dark_oak', step=2, ax='x'):
    """Beams under a ceiling at the free layer y (half a block deep)."""
    for i in range((z0 if ax == 'x' else x0) + 1, (z1 if ax == 'x' else x1) + 1, step):
        if ax == 'x': w.fill(x0, y, i, x1, y, i, slab(wood, 'top'))
        else: w.fill(i, y, z0, i, y, z1, slab(wood, 'top'))


def platform(w):
    """Long platform beside the train: stone slabs, white edge, posts, lamps, name boards."""
    for z in range(-126, -37):
        for x in range(-166, -161):
            r = H(x, z, 9); k = 'smooth_stone' if r < .62 else 'polished_andesite' if r < .86 else 'andesite'
            if x == -166: k = 'polished_diorite' if z % 2 else 'smooth_stone'
            if x == -162 and z < -82: k = 'stone_bricks' if r < .7 else 'mossy_stone_bricks'
            column(w, x, z, 68, 'andesite'); w.set(x, 69, z, k); w.clear(x, 70, z, x, 92, z)
    for z in range(-126, -37, 4): w.set(-166, 69, z, 'chiseled_stone_bricks')
    for x in range(-166, -161): w.set(x, 69, -37, st('stone_brick', 'north')); w.set(x, 69, -127, st('stone_brick', 'south'))


def platform_life(w):
    """Benches, bell, clock, carts and people under the canopy."""
    for z in (-54.0, -65.0, -80.2): put(w, 'bench3s', -161.55, 70, z, 90)
    put(w, 'bench3s', -162.55, 70, -44.4, 90); put(w, 'bell', -162.42 + .0, 72.1, -42.5 + .0, 90, .85); w.click(-162.6, 71.2, -42.5, 'mac_station_bell', .7, 1.6)
    put(w, 'clock', -163.9, 72.95, -60.5, 90, .78)
    F.prop(w, -163.7, 70, -69.4, 'luggage_cart', 2.4, 88); F.prop(w, -163.6, 70, -75.4, 'trunk_stack', 1.2, 60); put(w, 'mailbag', -164.6, 70, -66.2, 20, 1.); put(w, 'mailbag_b', -164.0, 70, -65.7, 50, .9); put(w, 'mailbag', -165.0, 70, -65.3, 0, .85)
    F.crates(w, -165, 70, -87, 1, 2, 2, 'mango')
    P.put(w, -164.2, 70, -63.4, 'rail_porter', yaw=70); P.put(w, -163.3, 70, -69.2, 'gaston', yaw=262); P.put(w, -165.0, 70, -78.6, 'townswoman_b', yaw=88); P.put(w, -165.2, 70, -57.4, 'child_boy', yaw=75); F.prop(w, -165.2, 70, -58.3, 'candy_animals_tray', .6, 80); F.prop(w, -164.9, 70, -79.6, 'mango_basket', .7, 20); F.prop(w, -164.6, 70, -77.6, 'bread_basket', .6, 60)
    P.put(w, -164.3, 70, -39.2, 'rail_guard', yaw=140, hand='{id:"minecraft:lantern",count:1}')
    for z in (-85, -95, -107, -119): F.plant(w, -162, 70, z, ('flowering_azalea_bush', 'azalea_bush', 'fern', 'flowering_azalea_bush')[int(-z) % 4], 1.7)
    F.prop(w, -164.0, 70, -74.0, 'suitcase', .8, 30); F._i(w, -163.8, 70.03, -55.4, 'paper', .4, 50, True); F._i(w, -164.6, 70.03, -82.4, 'poppy', .4, 20, True)


def canopy(w, z0, z1):
    """Canopy on iron-shod posts with brackets, over the platform between z0 and z1."""
    A.roof(w, [(-166, z0, -163, z1)], 75, 'zinc_rojo', .25, lean='w', ridge=None)
    for k in range((z1 - z0 + 1) // 3): put(w, 'valance', -165.93, 75.0, z0 + 1.5 + 3 * k + (z1 - z0 + 1) % 3 / 2, 90, keep=True)
    for z in range(z0, z1 + 1):
        if (z - z0) % 5 == 2:
            w.set(-165, 70, z, 'polished_deepslate_wall'); w.fill(-165, 71, z, -165, 73, z, 'dark_oak_fence'); w.set(-165, 74, z, S('dark_oak_log', axis='x'))
            w.set(-164, 74, z, st('dark_oak', 'west', 'top')); w.set(-166, 74, z, st('dark_oak', 'east', 'top')); F._d(w, -164.5, 75, z + .5, 'dark_oak_planks', (.5, .5, .5), vr=1.5)
            for dz, f in ((1, 'north'), (-1, 'south')): w.set(-165, 73, z + dz, st('dark_oak', f, 'top')) if z0 <= z + dz <= z1 else None
            w.set(-163, 74, z, S('dark_oak_log', axis='x')); w.set(-162, 74, z, S('dark_oak_log', axis='x')) if w.is_air(-162, 74, z) else None
        elif (z - z0) % 5 == 0 and z < z1:
            w.set(-164, 74, z, S('iron_chain', axis='y')); w.set(-164, 73, z, S('lantern', hanging=True))


def head_house(w):
    """Two-storey head building on the square: ticket hall, ticket office and stairs below, the station master's flat above, flat roof with four empty nests."""
    x0, x1, z0, z1 = -162, -152, -52, -38
    w.fill(x0, 68, z0, x1, 68, z1, 'stone_bricks'); w.clear(x0 - 1, 70, z0, x1 + 1, 95, z1 + 3); w.fill(x0, 69, z0, x1, 69, z1, 'stone_bricks')
    # ground floor
    px, pz = (-162, -159, -155, -152), (-52, -46, -42, -38)
    timber(w, x0, z1, x1, z1, 70, 5, px); timber(w, x0, z0, x1, z0, 70, 5, px); timber(w, x0, z0, x0, z1, 70, 5, pz); timber(w, x1, z0, x1, z1, 70, 5, pz)
    w.fill(x0 + 1, 75, z0 + 1, x1 - 1, 75, z1 - 1, 'spruce_planks'); w.fill(x0, 75, z0, x1, 75, z1, 'spruce_planks')
    for a in (x0, x1): w.fill(a, 75, z0, a, 75, z1, S(POST, axis='z'))
    for a in (z0, z1): w.fill(x0, 75, a, x1, 75, a, S(POST, axis='x'))
    # upper floor
    timber(w, x0, z1, x1, z1, 76, 4, px, True); timber(w, x0, z0, x1, z0, 76, 4, px, True); timber(w, x0, z0, x0, z1, 76, 4, pz, True); timber(w, x1, z0, x1, z1, 76, 4, pz, True)
    w.fill(x0, 80, z0, x1, 80, z1, 'spruce_planks'); w.fill(x0 + 1, 80, z0 + 1, x1 - 1, 80, z1 - 1, 'polished_andesite')
    # eaves round the flat roof, parapet of iron and wood, clock gable
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1): w.set(x, 80, z, 'waxed_exposed_cut_copper_slab' if H(x, z, 4) < .4 else 'mangrove_slab')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1): w.set(x, 80, z, S('mangrove_planks')); w.set(x, 81, z, POST if (x in px and z in (z0, z1)) or (z in pz and x in (x0, x1)) else 'mangrove_fence')
    for x in px:
        for z in (z0, z1): w.set(x, 82, z, slab('mangrove'))
    for z in pz:
        for x in (x0, x1): w.set(x, 82, z, slab('mangrove'))
    w.fill(-160, 80, z1, -154, 83, z1, WHITE); w.fill(-159, 84, z1, -155, 84, z1, WHITE); w.fill(-158, 85, z1, -156, 85, z1, WHITE)
    for x, y, f in ((-160, 84, 'east'), (-154, 84, 'west'), (-159, 85, 'east'), (-155, 85, 'west'), (-158, 86, 'east'), (-156, 86, 'west')): w.set(x, y, z1, st('mangrove', f))
    w.set(-157, 86, z1, 'mangrove_planks'); w.set(-157, 87, z1, slab('mangrove'))
    for x in (-160, -154): w.fill(x, 80, z1, x, 83, z1, POST)
    w.fill(-159, 80, z1, -155, 80, z1, S(POST, axis='x'))
    put(w, 'clock', -156.5, 81.4, z1 + 1.12, 0, 1.35, keep=True); w.set(-157, 83, z1 + 2, S('light', level=9))
    # main door, side windows, porch with balcony above
    w.fill(-158, 70, z1, -156, 73, z1, 'air'); w.door(-158, 70, z1, 'north', 'warped', 'left', True); w.door(-156, 70, z1, 'north', 'warped', 'right', True)
    w.fill(-158, 73, z1, -156, 73, z1, 'yellow_stained_glass_pane'); w.set(-158, 72, z1, 'yellow_stained_glass_pane'); w.set(-156, 72, z1, 'yellow_stained_glass_pane'); w.fill(-157, 70, z1, -157, 72, z1, 'air')
    window(w, -161, 71, z1, 's', 2, 3, 'glass_pane'); window(w, -154, 71, z1, 's', 2, 3, 'glass_pane')
    w.fill(-160, 69, -37, -154, 69, -35, 'stone_bricks'); w.fill(-160, 69, -34, -154, 69, -34, st('stone_brick', 'north'))
    for z in (-37, -36, -35): w.set(-161, 69, z, st('stone_brick', 'east')); w.set(-153, 69, z, st('stone_brick', 'west'))
    w.set(-161, 69, -34, st('stone_brick', 'north')); w.set(-153, 69, -34, st('stone_brick', 'north'))
    F.tiles(w, -160, -37, -154, -35, 69, 'check', 'stone_bricks')
    for x in (-160, -157, -154):
        if x == -157: continue
        w.set(x, 70, -35, 'polished_deepslate_wall'); w.fill(x, 71, -35, x, 74, -35, 'dark_oak_fence')
        for dx, f in ((1, 'west'), (-1, 'east')): w.set(x + dx, 74, -35, st('dark_oak', f, 'top'))
        w.set(x, 74, -36, st('dark_oak', 'south', 'top'))
    w.fill(-161, 75, -37, -153, 75, -35, slab('dark_oak', 'top')); w.fill(-161, 75, -35, -153, 75, -35, S('stripped_dark_oak_log', axis='x'))
    for x in range(-161, -152): w.set(x, 76, -35, 'mangrove_fence')
    for z in (-36, -37): w.set(-161, 76, z, 'mangrove_fence'); w.set(-153, 76, z, 'mangrove_fence')
    for x in (-160, -154): w.set(x, 77, -35, 'potted_flowering_azalea_bush')
    for x in (-158, -156): w.set(x, 74, -36, S('lantern', hanging=True))
    put(w, 'name', -156.5, 74.02, -33.9, 0, 1.25, keep=True)
    # balcony door and upper windows
    w.fill(-157, 76, z1, -157, 78, z1, 'air'); w.door(-157, 76, z1, 'north', 'warped', open=True); w.set(-157, 78, z1, 'yellow_stained_glass_pane')
    window(w, -161, 77, z1, 's', 2, 2, open=True); window(w, -154, 77, z1, 's', 2, 2, open=False)
    window(w, x0, 77, -44, 'w', 2, 2); window(w, x0, 77, -50, 'w', 2, 2); window(w, x1, 77, -41, 'e', 2, 2); window(w, x1, 77, -49, 'e', 2, 2, open=False); window(w, -160, 77, z0, 'n', 2, 2)
    window(w, x1, 71, -44, 'e', 2, 3); window(w, x1, 71, -41, 'e', 2, 3); window(w, x0, 71, -45, 'w', 2, 2)
    # doors to the platform and to the lane
    w.fill(x0, 70, -41, x0, 72, -40, 'air'); w.door(x0, 70, -41, 'east', 'warped', 'right', True); w.door(x0, 70, -40, 'east', 'warped', 'left', True); w.fill(x0, 72, -41, x0, 72, -40, 'yellow_stained_glass_pane')
    w.door(x0, 70, -49, 'east', 'warped', 'left'); w.door(x1, 70, -51, 'west', 'warped', 'left', True); w.set(x1 + 1, 69, -51, st('stone_brick', 'west'))
    # partitions below: hall | ticket office | stairs
    w.fill(x0 + 1, 70, -46, x1 - 1, 74, -46, WHITE); w.fill(x0 + 1, 70, -46, x1 - 1, 70, -46, BASE); w.fill(x0 + 1, 71, -46, x1 - 1, 71, -46, BOARD); w.fill(-155, 70, -51, -155, 74, -47, WHITE); w.door(-155, 70, -51, 'east', 'spruce', 'left', True)
    for i, z in enumerate(range(-50, -44)):                                   # stairs climb to the south, x -154..-153
        w.fill(-154, 70, z, -153, 75, z, 'air')
        w.fill(-154, 70 + i, z, -153, 70 + i, z, st('dark_oak', 'south'))
        if i: w.fill(-154, 69 + i, z, -153, 69 + i, z, st('dark_oak', 'north', 'top') if i > 1 else 'dark_oak_planks')
    w.fill(-154, 70, -46, -153, 73, -46, WHITE); w.fill(-154, 74, -46, -153, 74, -46, st('dark_oak', 'south')); w.set(-154, 75, -45, st('dark_oak', 'south')); w.set(-153, 75, -45, st('dark_oak', 'south')); w.fill(-154, 74, -45, -153, 74, -45, st('dark_oak', 'north', 'top'))
    for z in range(-50, -45): w.set(-155, 76, z, 'dark_oak_fence')


def hang(w, x, y, z, yaw, name='hat_straw', s=.42):
    """A hat on a nail: (x, y, z) on the wall face, yaw = into the room."""
    w.prop(x, y, z, name, s, yaw, 90, '{view_range:.5f}')


def hall(w):
    """Room 1, waiting hall of the many: x -161..-153, z -45..-39. Two ticket windows, one open; the timetable; benches that remember."""
    y = 70; F.tiles(w, -161, -45, -153, -39, 69, 'sun', 'polished_andesite')
    beams(w, -161, -45, -153, -39, 74, 'dark_oak', 2)
    F.ticket_office(w, -159, y, -46, 'south', 3, '售票处', 'dark_oak')
    w.sign(-156, 72, -45, ['本窗口', '今日', '不开', '明日亦然'], facing='south', wood='dark_oak', color='yellow'); w.set(-156, 71, -45, td('dark_oak', 'south', 'top', True)); w.fill(-156, 71, -46, -156, 72, -46, 'dark_oak_planks'); w.fill(-157, 70, -46, -157, 73, -46, POST); w.fill(-155, 70, -46, -155, 73, -46, POST); w.fill(-161, 70, -46, -161, 73, -46, POST)
    put(w, 'timetable', -160.88, 71.0, -42.4, 270, .78); F.prop(w, -154.5, 72.4, -45.86, 'wall_clock', 1.25)
    put(w, 'rules', -154.28, 70.95, -44.93, 0, .7)
    for x, z, yaw in ((-158.6, -42.4, 0), (-154.6, -41.9, 0)): put(w, 'bench3', x, y, z, yaw)
    put(w, 'bench3s', -153.55, y, -39.95 - 1.3, 90)
    F.water_jars(w, -161, y, -39, 'east'); F.plant(w, -153, y, -39, 'fern', 1.6)
    F.fan(w, -157, 74 - 0, -42)
    lampat(w, -157, 73, -44)
    P.put(w, -158.9, 70.47, -42.05, 'townsman_a', yaw=0, sit=True, hat=False); F.prop(w, -158.0, 70.48, -42.1, 'hat_panama', .45, 40); F.prop(w, -159.0, 70, -41.0, 'suitcase', .8, 20); F.prop(w, -158.2, 70, -43.3, 'bird_cage_small', .7, 200)
    P.put(w, -155.1, 70.47, -42.3, 'townswoman_a', yaw=180, sit=True); F.prop(w, -154.2, 70, -43.2, 'trunk_stack', 1.2, 170); 
    F.prop(w, -153.6, 70.47, -40.9, 'coffee_cup', .22, 30); F._i(w, -156.4, 70.02, -40.6, 'paper', .45, 25, True); F._i(w, -159.8, 70.02, -43.4, 'paper', .4, -50, True); F.prop(w, -160.4, 70, -43.9, 'cockpit_scale', 1.7, 270)
    w.sign(-161, 73, -40, ['往海边', '不售', '返程票'], facing='east', wood='mangrove', color='yellow')
    w.painting(-153, 72, -42, 'west', 'macondo:wanted_liberals')
    hang(w, -153.08, 72.4, -38.5, 90, 'hat_vueltiao')
    w.block_display(-157, 73.02, -41.98, 'white_wool', (4.6, .62, .05), extra='{view_range:.9f}'); w.text(-157, 73.1, -41.94, '欢迎火车 迟到八个月', 1.75, 0, color='#a02a2a'); w.text(-157, 73.1, -42.02, '欢迎火车 迟到八个月', 1.75, 180, color='#a02a2a')
    F.pot(w, -160.6, 70, -39.0 - .6, .34); F._i(w, -154.2, 70.02, -39.9, 'sunflower', .4, 40, True); F.prop(w, -160.5, 71.05 - 1.05, -41.9 - 3.6 + .9, 'mango_basket', .55, 20)
    w.set(-161, 74, -45, S('light', level=9)); w.set(-153, 74, -39, S('light', level=8)); F._i(w, -157.6, 70.02, -39.7, 'melon_slice', .35, 60, True)


def ticket_room(w):
    """Room 2, the clerk's side: x -161..-156, z -51..-47. Tickets by colour, a safe, the telephone nobody answers."""
    y = 70; A.floor(w, -161, -51, -156, -47, 69, 'tablas'); beams(w, -161, -51, -156, -47, 74, 'spruce', 2)
    put(w, 'ticketrack', -156.27, 71.25, -48.6, 90, 1.05); put(w, 'telephone', -159.6, 71.3, -50.66, 0, .95); w.click(-159.6, 71, -50.6, 'mac_telephone', 1., 1.4)
    F.desk(w, -157, y, -51, 'south', 'oak', (), 2)
    put(w, 'datepress', -157.4, 71.06, -50.5, 25, .55); F.prop(w, -156.4, 71.06, -50.5, 'lottery_tickets', .5, 160); F.safe(w, -161, y, -51, 'south'); F._i(w, -160.5, 71.3, -50.5, 'clock', .35, 0, True)
    F.swivel_chair(w, -159, y, -48, 'south')
    F.shelf_row(w, -161, 72, -50 + 2, 'east', 1, 1, 'dark_oak', ('book', 'paper', 'map'), 1.); w.set(-161, 70, -47, S('barrel', facing='up')); F.scales(w, -160.5, 71.02, -46.5, .7)
    P.put(w, -158.5, 70, -47.3, 'rail_clerk', yaw=0); F._i(w, -158.2, 71.12, -45.9 + .1, 'gold_nugget', .25, 0, True)
    lampat(w, -158, 73, -50)
    w.sign(-157, 73, -51, ['去海边的', '不用买票'], facing='south', wood='dark_oak', color='yellow')
    for i in range(5): F._i(w, -159.8 + .5 * i, 70.02, -49.3 + .3 * (i % 3), 'paper', .22, 40 * i, True)
    w.painting(-161, 72, -50, 'east', 'macondo:company_poster'); F.filing_cabinet(w, -156, y, -48, 'west', 1); F.prop(w, -155.7, 71.02, -47.5, 'bread_basket', .45, 90); F.prop(w, -160.1, 71.05, -46.35, 'coffee_cup', .22, 60) if w.name(-161, 70, -47) == 'barrel' else None
    F.rug(w, -160, -50, -158, -48, y, 'brown'); hang(w, -155.1, 73.45, -49.8, 90, 'hat_panama'); w.set(-161, 74, -51, S('light', level=8)); F._d(w, -157.35, 71.05, -50.75, 'yellow_terracotta', (.2, .05, .28), 12); F._d(w, -157.3, 71.1, -50.75, 'red_terracotta', (.2, .05, .28), -8)


def stair_well(w):
    """Room 3, private entrance of the station master: x -154..-153, z -51..-46, coat, umbrella, bicycle, bucket of sand."""
    w.fill(-154, 69, -51, -153, 69, -50, 'polished_andesite')
    w.sign(-154, 72, -51, ['站长', '不在', '也没看见'], facing='south', wood='mangrove', color='yellow'); lampat(w, -153, 73, -51)
    hang(w, -153.6, 72.1, -50.95, 0, 'hat_kepi'); F._d(w, -153.25, 70.9, -50.93, 'blue_wool', (.5, 1.05, .1)); F._d(w, -153.25, 71.2, -50.86, 'gold_block', (.04, .5, .02)); F.prop(w, -152.3, 70, -50.3, 'umbrella_closed', 1., 60, vr=.5); put(w, 'bucket', -153.7, 70, -50.6, 15, .9, vr=.6)


def flat_living(w):
    """Room 8, the station master's parlour and kitchen corner: x -161..-153, z -44..-39, upstairs; shutters closed to the square on one side, cotton wool for the ears."""
    y = 76; w.fill(-161, 75, -44, -153, 75, -39, 'spruce_planks'); F.rug(w, -160, -43, -156, -40, y, 'straw'); beams(w, -161, -44, -153, -39, 79, 'spruce', 2)
    w.fill(-161, 76, -45, -155, 79, -45, WHITE); w.fill(-161, 76, -45, -155, 76, -45, BOARD); w.door(-157, 76, -45, 'north', 'spruce', 'left', True); w.fill(-154, 77, -45, -153, 79, -45, 'air')
    F.curtains(w, -161 + 1, y, -39, 'north', 2, 3, 'green', .3); F.table(w, -159, y, -42, 'south', 2, 1, 'dark_oak', 'cloth', 'white'); F.chair(w, -159, y, -43, 'south', 'cane'); F.chair(w, -158, y, -41, 'north', 'cane', yaw=20)
    F.prop(w, -158.8, 77.06, -41.5, 'plate_setting', .6, 0); F.prop(w, -157.8, 77.06, -41.6, 'coffee_pot', .34, 30); F.prop(w, -158.2, 77.06, -41.3, 'bread_basket', .5, 10); F._d(w, -157.4, 77.05, -41.35, 'white_wool', (.22, .16, .22), 20); F._i(w, -157.5, 77.06, -41.75, 'cobweb', .2, 0, True)
    F.prop(w, -160.3, y, -40.5, 'telescope', 1.7, 60)
    F.chest_of_drawers(w, -161, y, -42, 'east', w=2, mirror=False)
    w.painting(-161, 78, -42, 'east', 'macondo:ursula_portrait')
    # kitchen corner
    w.set(-153, 76, -39, S('smoker', facing='west', lit=True)); w.set(-153, 76, -40, S('blast_furnace', facing='west')); w.set(-153, 77, -39, 'iron_bars'); w.set(-153, 78, -39, 'iron_bars'); w.set(-153, 79, -39, 'iron_bars'); F.pot(w, -152.5, 77, -39.5, .44); w.set(-153, 76, -41, 'barrel')
    F.prop(w, -152.5, 77, -40.5, 'mango_basket', .55, 0); F.shelf(w, -153, 78, -42, 'west', ('bowl', F.bottle(0x7a1f2b), 'honey_bottle')); w.set(-153, 76, -42, S('water_cauldron', level=3))
    F.prop(w, -153.8, 79.4, -40.4, 'banana_stem', .9, 0, hang=True); F.rocking_chair(w, -155, y, -41, 'south', yaw=30); F._d(w, -154.6, 76.55, -40.5, 'light_gray_wool', (.5, .06, .4), 12)
    lampat(w, -157, 78, -42)
    F.prop(w, -155.5, 78.9, -39.6, 'bird_cage_tall', 1.1, 0, hang=True)
    w.fill(-155, 76, -45, -155, 76, -45, 'dark_oak_fence'); w.set(-155, 77, -45, S('light', level=8))
    w.lectern(-155, 76, -44, 'south', '站长日志', '站长', ['星期三 十一点\n车准点。\n晚了八个月。', '星期五 下午\n广场上人很多。\n我把窗板关了。\n往耳朵里塞了棉花。', '星期五 夜\n有一列车没有灯。\n不在时刻表上，\n所以没有这列车。', '星期六\n广场很干净。\n太太说昨天打雷。\n我说是的，打雷。'])
    w.painting(-159, 78, -44, 'south', 'macondo:flat_earth_orange'); hang(w, -155.4, 78.2, -38.96 - .1, 180, 'hat_kepi'); w.set(-161, 79, -39, S('light', level=8)); w.set(-153, 79, -44, S('light', level=8))
    F._d(w, -156.3, 76, -42.6, 'light_gray_wool', (.5, .05, .35), 20); F._i(w, -156.2, 76.06, -42.6, 'paper', .4, 20, True)


def flat_bedroom(w):
    """Room 9, bedroom: x -161..-156, z -51..-46; brass bed, saints, a wardrobe with one uniform."""
    y = 76; w.fill(-161, 75, -51, -156, 75, -46, 'oak_planks'); w.fill(-155, 76, -51, -155, 79, -46, WHITE); beams(w, -161, -51, -156, -46, 79, 'spruce', 2)
    F.bed_brass(w, -158, y, -51, 'south', 'white', 'red'); F.side_table(w, -156, y, -51, 'south', thing='oil_lamp'); F.lamp(w, -156, 77, -51, 10)
    F.wardrobe(w, -156, y, -48, 'west', 'dark_oak', ('blue', 'blue', 'white')); F.washbasin(w, -161, y, -47, 'east'); F.rug(w, -160, -48, -158, -46, y, 'rose'); F.trunk(w, -161, y, -46, 'east')
    w.painting(-161, 77, -48, 'east', 'macondo:saint_a'); F.prop(w, -160.4, y, -50.4, 'wicker_rocking_chair', 1.25, 300)
    F.prop(w, -157.4, y, -48.6 - .5, 'chamberpot', .4, 20); lampat(w, -159, 78, -48); F._d(w, -160.3, 76.0, -46.5 - 1.6, 'red_wool', (.35, .08, .3), 30)
    F.curtains(w, -161, y, -49, 'east', 2, 3, 'light_blue', .35); w.set(-161, 79, -51, S('light', level=8)); hang(w, -155.1, 78.4, -46.6, 90, 'hat_straw')


def nests(w):
    """Roof: four sandbag rings with guns and no crew, a lieutenant's folding chair, a cup, wet leaves; ladder down into the parlour."""
    y = 81
    for x, z, yaw, up in ((-160.2, -39.3, 14, 1), (-152.9, -39.3, -16, 1), (-160.1, -49.7, 60, 0), (-153.8, -49.6, -70, 0)):
        if up: X = math.floor(x); w.fill(X - 1, y, -40, X + 1, y, -39, 'spruce_planks'); w.fill(X - 1, y, -41, X + 1, y, -41, st('spruce', 'south')); w.fill(X - 1, y + 1, -39, X + 1, y + 1, -39, 'air')
        if up:                                                                 # bags on the very edge, so that the square sees them
            for q in (X - 1, X, X + 1): w.name(q, y, -38) == 'mangrove_fence' and w.set(q, y, -38, 'barrier')
        put(w, 'sandbags', x, y + .15 * up, -37.7 if up else z, 0 if up else yaw, 1.2 if up else 1.1, keep=True); F.prop(w, x, y + up, -38.75 if up else z, 'machine_gun_tripod', 1.5, yaw, vr=1.6)
        F._d(w, x + .9 * math.cos(yaw), y, z - 1.0, 'yellow_terracotta', (.05, .05, .16), 30)
    # hatch and ladder
    w.set(-161, 80, -44, td('spruce', 'east', 'top', True)); 
    for yy in range(76, 80): w.set(-161, yy, -44, S('ladder', facing='east'))
    F.chair(w, -157, y, -45, 'south', 'hide', yaw=20); F.table_round(w, -156, y, -45, 'spruce'); F.prop(w, -155.6, 81.95, -44.6, 'coffee_cup', .26, 10); F._i(w, -155.3, 81.95, -44.3, 'clock', .25, 30, True)
    F.prop(w, -158.4, y, -45.4, 'hat_peaked', .42, 150)
    w.set(-154, 81, -44, S('leaf_litter', segment_amount=3, facing='north')); w.set(-159, 81, -48, S('leaf_litter', segment_amount=2, facing='east'))


def wing(w):
    """One-storey wing along the platform: first-class room, telegraph, luggage, lamps."""
    x0, x1, z0, z1 = -161, -153, -81, -53
    w.clear(x0, 70, z0, x1 + 1, 90, z1); w.fill(x0, 68, z0, x1, 69, z1, 'stone_bricks'); pz = (-81, -75, -67, -60, -53)
    timber(w, x0, z0, x0, z1, 70, 5, pz + (-78, -71, -64, -56)); timber(w, x1, z0, x1, z1, 70, 5, pz + (-78, -71, -64, -56)); timber(w, x0, z0, x1, z0, 70, 5, (x0, x1, -157))
    for z in (-60, -67, -75): w.fill(x0 + 1, 70, z, x1 - 1, 74, z, WHITE); w.fill(x0 + 1, 70, z, x1 - 1, 70, z, BASE); w.fill(x0 + 1, 71, z, x1 - 1, 71, z, BOARD)
    w.fill(x0 + 1, 75, z0 + 1, x1 - 1, 75, z1, 'spruce_planks')
    ro = A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1)], 75, 'zinc_rojo', .5, gables='ns', eave='mangrove', ridge=None); A.roof_gables(w, ro, 'n', z0, x0, x1, 75, 'pale_oak_planks')
    w.fill(-158, 76, z0, -156, 76, z0, 'iron_bars')
    for z in (-60, -71):                                                      # two ventilators on the ridge
        t = ro.top; w.fill(-158, t + 1, z - 1, -156, t + 1, z + 1, 'mangrove_planks'); w.walls(-158, t + 2, z - 1, -156, t + 2, z + 1, td('pale_oak', 'south', 'bottom', True)); w.fill(-158, t + 2, z - 1, -156, t + 2, z - 1, td('pale_oak', 'north', 'bottom', True)); w.fill(-158, t + 2, z, -158, t + 2, z, td('pale_oak', 'west', 'bottom', True)); w.fill(-156, t + 2, z, -156, t + 2, z, td('pale_oak', 'east', 'bottom', True)); w.set(-157, t + 2, z, 'mangrove_planks')
        w.fill(-159, t + 3, z - 2, -155, t + 3, z + 2, slab('mangrove')); w.fill(-158, t + 3, z - 1, -156, t + 3, z + 1, 'mangrove_planks'); w.fill(-157, t + 4, z - 1, -157, t + 4, z + 1, slab('mangrove'))
    # openings: platform side (west), lane side (east)
    for z, k in ((-57, 'warped'), (-63, 'warped'), (-78, 'spruce')): w.door(x0, 70, z, 'east', k, 'left', z != -78); w.set(x0, 72, z, 'yellow_stained_glass_pane')
    w.fill(x0, 70, -72, x0, 72, -70, 'air'); w.fill(x0, 70, -72, x0, 70, -72, 'air')
    w.fill(x0, 73, -72, x0, 73, -70, S(POST, axis='z')); bar(w, (x0 - .08, 73.1, -74.), (x0 - .08, 73.1, -69.), 'polished_blackstone', .08, .1)
    for k in range(2): w.block_display(x0 - .1, 70.02, -73.0 - .95 * k + .5, 'spruce_planks', (.1, 2.95, .92), extra='{view_range:1.2f}')
    window(w, x0, 71, -55, 'w', 2, 2); window(w, x0, 71, -59, 'w', 1, 2); window(w, x0, 71, -66, 'w', 2, 2); window(w, x0, 71, -80, 'w', 1, 2)
    window(w, x1, 71, -55, 'e', 2, 2); window(w, x1, 71, -58, 'e', 2, 2); window(w, x1, 71, -65, 'e', 2, 2, open=False); window(w, x1, 71, -62, 'e', 1, 2); window(w, x1, 72, -73, 'e', 1, 1, 'iron_bars'); window(w, x1, 72, -70, 'e', 1, 1, 'iron_bars'); window(w, x1, 71, -79, 'e', 2, 2)
    # signs over the doors
    for z, n in ((-56.5, 'first'), (-62.5, 'telegraph'), (-70.5, 'luggage'), (-77.5, 'lamps')): put(w, 'sign_' + n, x0 - .06, 73.25 if n != 'luggage' else 74.2, z, 90, 1.25)
    put(w, 'sign_third', x0 - 1.06, 73.3, -39.9, 90, 1.25); put(w, 'sign_tickets', x0 - 1.06, 73.2, -48.5, 90, 1.25)


def first_room(w):
    """Room 4, first-class waiting room: x -160..-154, z -59..-53. Green sofa, palms, Fernanda sitting upright beside a case with a coat of arms."""
    y = 70; F.tiles(w, -160, -59, -154, -53, 69, 'star', 'polished_blackstone'); beams(w, -160, -59, -154, -53, 74, 'dark_oak', 2)
    w.fill(-160, 70, -53, -154, 74, -53, 'air'); 
    F.rug(w, -159, -57, -155, -55, y, 'green'); F.sofa(w, -157, y, -53, 'north', 3, 'red'); F.chair(w, -159, y, -56, 'east', 'velvet', seat='red'); F.chair(w, -155, y, -56, 'west', 'velvet', seat='red'); F.table_low(w, -157, y, -56, 'south', 1); F.prop(w, -156.5, 70.57, -55.5, 'coffee_pot', .34, 60); F.prop(w, -156.2, 70.57, -55.3, 'coffee_cup', .2)
    F.chest_of_drawers(w, -157, y, -59, 'south', w=2, mirror=True); F.clock(w, -154, y, -59, 'south', 'case'); F.plant(w, -160, y, -53, 'palm'); F.plant(w, -154, y, -53, 'palm')
    F.chandelier(w, -157, 73, -56, 'electric', 0, 6); w.set(-157, 72, -56, S('light', level=13)); w.painting(-159, 72, -59, 'south', 'macondo:station_clock')
    P.put(w, -155.6, 70.5, -52.8, 'fernanda', yaw=180, sit=True); F.prop(w, -154.6, 70, -54.6, 'suitcase', .95, 200); F.prop(w, -154.55, 70.72, -54.6, 'chamberpot_gold', .42, 200)
    F.prop(w, -157.4, 70.55, -52.75, 'hat_plume', .5, 160); F._i(w, -157.0, 70.57, -55.75, 'book', .35, 30, True)
    F.curtains(w, -154, y, -55, 'west', 2, 4, 'red', .35); F.curtains(w, -154, y, -58, 'west', 2, 4, 'red', .35); F.curtains(w, -160, y, -54, 'east', 2, 4, 'red', .35); w.painting(-157, 72, -53, 'north', 'macondo:carnival_queen'); F.side_table(w, -160, y, -58, 'east', thing='oil_lamp'); F.lamp(w, -160, 71, -58, 9)
    F._i(w, -156.8, 70.58, -55.2, 'paper', .34, -20, True); F.pot(w, -153.5, 70, -56.5, .3)


def telegraph_room(w):
    """Room 5, telegraph: x -160..-154, z -66..-61. The last message, jars of acid, a macaw that has learnt to report that nothing happened."""
    y = 70; A.floor(w, -160, -66, -154, -61, 69, 'tablas_z'); beams(w, -160, -66, -154, -61, 74, 'spruce', 2)
    F.telegraph_desk(w, -157, y, -66, 'south', 3); w.click(-156.5, 71, -65.5, 'mac_telegraph', 1.4, .9); F.swivel_chair(w, -157, y, -65, 'north', 'red'); P.put(w, -156.5, 70.6, -64.5, 'rail_telegraph', yaw=180, sit=True)
    put(w, 'telegram', -157.5, 71.07, -65.35, 15, .55); w.sign(-159, 72, -66, ['最后一条', '街上', '什么事', '也没有'], facing='south', wood='dark_oak', color='white')
    F.table(w, -159, y, -61, 'north', 2, 1, 'oak'); F.prop(w, -158.9, 71.05, -60.5, 'typewriter', .6, 0); F.prop(w, -158., 71.05, -60.5, 'book_stack', .4, 30); F.chair(w, -159, y, -62, 'south', 'cane')
    for i in range(4):                                                        # battery of glass jars on a bench, wires between them
        z = -61.4 - i * .62; w.block_display(-153.5, 70.52, z, 'light_blue_stained_glass', (.34, .42, .34)); w.block_display(-153.5, 70.52, z, 'waxed_oxidized_copper', (.12, .5, .12)); w.block_display(-153.5, 71.0, z, 'black_concrete', (.05, .05, .6))
    w.fill(-154, 70, -63, -154, 70, -61, slab('spruce'))
    F.prop(w, -154.9 + .4, y, -64.9, 'macaw_perch', 1.75, 90); w.sign(-154, 73, -63, ['无事发生', '无事发生', '无事', '发生'], facing='west', wood='jungle')
    F.map_wall(w, -157, 72, -61, 'north'); F.filing_cabinet(w, -160, y, -61, 'north', 2); lampat(w, -157, 73, -64)
    for i in range(9): F._i(w, -159.6 + .33 * (i % 5) + .1, 70.02 + .004 * i, -65.4 + .5 * (i // 3), 'paper', .36, 47 * i, True)
    F._d(w, -159.6, 70, -65.5, 'spruce_planks', (.5, .45, .5)); F._d(w, -159.6, 70.45, -65.5, 'white_concrete', (.36, .5, .3), 10)          # unsent telegrams
    bar(w, (-156.1, 74.0, -65.8), (-153.0, 73.6, -65.6), 'black_concrete', .04, .04)
    F.rug(w, -158, -64, -156, -62, y, 'wayuu', 'hide'); q = [(-156.9, 71.1, -65.0), (-156.7, 70.6, -64.95), (-157.1, 70.05, -64.7), (-157.7, 70.03, -64.2), (-157.3, 70.03, -63.6), (-158.0, 70.03, -63.2)]
    for a, b in zip(q, q[1:]): bar(w, a, b, 'white_concrete', .07, .012, vr=.5)
    hang(w, -159.9 + .0, 73.3, -64.2, 270, 'hat_panama'); w.set(-160, 74, -61, S('light', level=8)); w.set(-154, 74, -66, S('light', level=8)); F.prop(w, -153.55, 70.52, -63.2 + .1, 'coffee_pot', .3, 90)


def luggage_room(w):
    """Room 6, luggage: x -160..-154, z -74..-68. Seventy-two chamber pots, a clock for Crespi, and the shelf of lost property."""
    y = 70; w.fill(-160, 69, -74, -154, 69, -68, S('stripped_spruce_log', axis='x')); beams(w, -160, -74, -154, -68, 74, 'spruce', 3)
    # lost property along the north wall
    for x in range(-158, -153): w.set(x, 71, -74, S('dark_oak_trapdoor', facing='south', half='top')); w.set(x, 72, -74, S('dark_oak_trapdoor', facing='south', half='top'))
    put(w, 'sign_lost', -155.5, 73.4, -73.93, 0, 1.4); put(w, 'hats', -156.6, 72.02, -73.5, 0, .8); put(w, 'hats', -154.8, 72.02, -73.5, 170, .6); put(w, 'hats', -155.4, 70, -73.0, 80, 1.)
    for i, (x, a) in enumerate(((-157.6, 10), (-157.2, 40), (-156.7, -20), (-156.2, 5))): put(w, 'shoe', x, 71.02, -73.45 + .1 * (i % 2), a, .62)
    F.prop(w, -155.5, 71.02, -73.5, 'dentures_glass', .35, 0); F.prop(w, -154.8, 71.02, -73.45, 'accordion', .55, 20)
    F.prop(w, -153.6, 70, -72.9, 'umbrella_closed', 1.05, 30, vr=.5); F.prop(w, -153.75, 70, -72.5, 'umbrella_closed', 1., 70, vr=.5); w.goldfish(-157.95, 71.17, -73.4, 25)
    w.sign(-159, 72, -74, ['帽子若干', '失主', '无'], facing='south', wood='dark_oak', color='yellow'); w.set(-160, 70, -74, 'barrel')
    # goods in transit
    w.set(-154, 70, -68, 'composter'); w.set(-155, 70, -68, 'composter')
    for i in range(12):                                                     # twelve piles of six
        x = -160 + i % 6; w.set(x, 71 + i // 6, -68, S('dark_oak_trapdoor', facing='north', half='top')); F.prop(w, x + .5, 72 + i // 6, -67.45, 'chamberpot_stack', .84, 180 + (i * 31) % 24 - 12, vr=.7)
    w.sign(-154, 72, -68, ['夜壶', '七十二只', '费尔南达', '加急'], facing='north', wood='birch'); F.prop(w, -154.5, 71, -67.55, 'wall_clock', 1.0, 180, vr=.5); F.prop(w, -153.6, 71, -67.6, 'wall_clock', .9, 160, vr=.5); F.prop(w, -155.6, y, -68.75, 'saint_joseph_whole', 1.72, 200); w.sign(-156, 70, -69, ['圣约瑟像', '石膏', '沉得可疑', '轻放'], rot=7, wood='birch')
    F.crates(w, -160, y, -68, 1, 1, 2, 'banana_bunch', 1.); F.luggage(w, -159, y, -69 + 1, 'north', 2); F.prop(w, -153.7, 70, -70.6, 'bicycle', 1.75, 5)
    F.prop(w, -157.2, y, -70.6, 'luggage_cart', 2.5, 100); P.put(w, -158.6, 70, -72.6, 'rail_porter', yaw=250, scale=.97)
    lampat(w, -157, 73, -71); w.set(-154, 70, -71, S('light', level=7)); F.scales(w, -159.5, 71.02, -73.5, .8)
    for i, (z, n, sc) in enumerate(((-69.45, 'trunk_stack', 1.15), (-68.75, 'suitcase', .8))): F.prop(w, -159.35 + .3 * i, 70 if i == 0 else 70, z, n, sc, 270, vr=.5)
    for i, z in enumerate((-73.4, -72.6, -71.8)): pass
    w.fill(-154, 72, -73, -154, 72, -71, td('spruce', 'west', 'top')); [F.prop(w, -153.5, 73.0, z, n, sc, 90 + a, vr=.5) for z, n, sc, a in ((-72.4, 'suitcase', .75, 8), (-71.6, 'trunk_stack', .8, -10), (-70.8, 'bird_cage_small', .5, 40))]
    w.sign(-154, 73, -68, ['克雷斯皮', '钟两座', '停在', '同一刻'], facing='north', wood='birch'); w.set(-160, 74, -74, S('light', level=8)); w.set(-154, 74, -68, S('light', level=8))


def lamp_room(w):
    """Room 7, lamps: x -160..-154, z -80..-76. A lamp for every train; the shelf of the night train is full, none was taken out."""
    y = 70; A.floor(w, -160, -80, -154, -76, 69, 'cocina'); beams(w, -160, -80, -154, -76, 74, 'spruce', 2)
    for yy in (71, 72):
        for x in range(-160, -153): w.set(x, yy, -76, S('spruce_trapdoor', facing='north', half='top'))
    for k, (yy, n) in enumerate(((72.02, 13), (71.02, 13), (73.0, 0))):
        for i in range(n): F.prop(w, -159.75 + i * .5, yy, -75.55, 'signal_lamp', .42, 180 + (i * 37 + k * 50) % 40 - 20, vr=.45)
    w.sign(-157, 73, -76, ['夜车用灯', '二百盏', '一盏', '也没领'], facing='north', wood='dark_oak', color='red'); w.set(-160, 70, -76, 'barrel'); w.set(-159, 70, -76, S('barrel', facing='north')); w.set(-156, 70, -76, 'barrel'); w.set(-155, 70, -76, 'cauldron')
    F.workbench(w, -157, y, -80, 'south', 3); F.prop(w, -157.3, 71.06, -79.4, 'signal_lamp', .5, 10); F.prop(w, -156.2, 71.06, -79.5, 'oil_lamp', .55, 0); F.lamp(w, -156, 72, -79, 11); F.chair(w, -157, y, -79, 'north', 'stool')
    w.set(-154, 70, -80, S('barrel', facing='west')); w.set(-154, 71, -80, S('barrel', facing='west')); w.set(-160, 70, -79 + 0, 'air')
    P.put(w, -155.2, 70, -78.4, 'rail_lampman', yaw=20, hand='{id:"minecraft:lantern",count:1}'); F._d(w, -158.4, 70, -77.3, 'brown_terracotta', (.5, .02, .34), 30); F._d(w, -159.4, 70, -77.6, 'red_terracotta', (.4, .55, .4), 10); F._d(w, -159.4, 70.55, -77.6, 'polished_blackstone', (.1, .12, .1)); F._d(w, -156.0, 70, -77.6, 'red_wool', (.4, .08, .3), 70); lampat(w, -157, 73, -78)
    bar(w, (-160, 73.2, -78.6), (-153, 73.2, -79.4), 'white_wool', .03, .03, vr=.6); [F._d(w, x, 72.72, zz, k, (.4, .46, .04), 8) for x, zz, k in ((-158.6, -78.76, 'white_wool'), (-156.4, -79.0, 'red_wool'), (-155.4, -79.12, 'yellow_wool'))]; w.set(-160, 74, -80, S('light', level=9)); w.set(-154, 74, -76, S('light', level=8))


def beggars(w):
    """North end of the station: a lean-to where three people have been waiting since the first train."""
    y = 70; w.fill(-161, 68, -86, -153, 68, -82, 'stone_bricks')
    for x in range(-161, -152):
        for z in range(-86, -81): column(w, x, z, 68, 'andesite' if H(x, z) < .4 else 'cobblestone' if H(x, z) < .7 else 'packed_mud')
    for x in (-160, -157, -154): w.fill(x, 69, -85, x, 72, -85, 'spruce_fence'); w.set(x, 73, -85, S('stripped_spruce_log', axis='z'))
    A.roof(w, [(-161, -86, -153, -82)], 73, 'zinc', .25, lean='s', ridge=None, base=0)
    F.straw_mat(w, -160, 69, -82, 'north', 'brown'); F.straw_mat(w, -155, 69, -82, 'north', 'red'); F.prop(w, -157.4, 69, -83.7, 'hat_straw', .45, 0); F._i(w, -157.4, 69.05, -83.7, 'gold_nugget', .2, 0, True)
    P.put(w, -155.4, 69.05, -83.6, 'rail_beggar_w', yaw=200, sit=True); P.put(w, -159.5, 69.1, -82.8, 'rail_beggar', yaw=150, sit=True, hat='vueltiao'); F.prop(w, -160.5, 69, -84.2, 'suitcase', .8, 60); F.prop(w, -156.3, 69, -82.5, 'white_dog', .8, 160)
    w.sign(-154, 70, -82, ['等下一班', '已等', '十一个星期三'], facing='north', wood='spruce') ; w.set(-153, 69, -82, 'decorated_pot'); lampat(w, -156, 72, -84); w.set(-156, 73, -84, S('stripped_spruce_log', axis='z'))


def station(w):
    for x in range(-161, -149):
        for z in range(-128, -36): column(w, x, z, 68, 'packed_mud')
    platform(w); wing(w); head_house(w); canopy(w, -82, -39); platform_life(w); hall(w); ticket_room(w); stair_well(w); first_room(w); telegraph_room(w); luggage_room(w); lamp_room(w); flat_living(w); flat_bedroom(w); nests(w); beggars(w)


# ------------------------------------------------------------------ the square the morning after, level crossing, goods side
def puddle(w, x, z, r):
    """Rain standing half a hand deep on the paving."""
    for X in range(int(x - r - 2), int(x + r + 3)):
        for Z in range(int(z - r - 2), int(z + r + 3)):
            if ((X - x) / (r * 1.25)) ** 2 + ((Z - z) / r) ** 2 > 1 + .7 * (nz(X, Z, 1.7, 50) - .5): continue
            if all(w._view(X + a, 68, Z + b, X + a, 68, Z + b)[0, 0, 0] and w.is_air(X + a, 69, Z + b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))): w.set(X, 68, Z, S('polished_andesite_slab', type='bottom', waterlogged=True)); w.set(X, 67, Z, 'stone')


def square(w):
    """Washed paving, puddles, one shoe, one hat; fritter tables stacked in the corner."""
    for x in range(-166, -149):
        for z in range(-34, 16):
            r, r2 = H(x // 2, z // 2, 1), H(x, z, 2); clean = ((x + 158) / 5.4) ** 2 + ((z + 3) / 7.4) ** 2 + (nz(x, z, 3.5, 51) - .5) * 1.1; band = (x + 158) % 7 == 0 or (z + 5) % 7 == 0
            k = 'stone_bricks' if band else 'andesite' if r > .9 else 'polished_andesite'
            if r2 > .95: k = 'cracked_stone_bricks' if band else 'andesite'
            if r2 > .82 and (x < -164 or x > -152 or z > 6): k = 'mossy_stone_bricks' if band else 'mossy_cobblestone' if r2 > .93 else k
            if clean < 1: k = 'smooth_stone' if band or clean > .72 else 'polished_diorite'                     # scrubbed harder than the rest
            if x == -166 or z == 15: k = 'stone_bricks'
            if x == -158 and -20 < z < 8: k = 'chiseled_stone_bricks' if z % 4 == 0 else 'polished_deepslate'      # gutter
            column(w, x, z, BED, k, 'dirt'); w.clear(x, 69, z, x, 95, z)
    A.road(w, [(-149, -23), (-166, -23)], 5, 'adoquin')
    for x, z, r in ((-160.5, -14, 1.7), (-157, -4, 1.3), (-163, -4, 1.2), (-155, -29, 1.4), (-162, 3, 1.4), (-157, -31, 1)): puddle(w, x, z, r)
    for x, z in ((-158, -19), (-158, 7)): w.set(x, 68, z, 'chiseled_stone_bricks')
    # what was left
    put(w, 'shoe', -155.0, 69.02, -15.35, 35, 1.0, keep=True); F.prop(w, -160.8, 69, -6.4, 'hat_straw', .5, 60); F._i(w, -154.6, 69.03, -12.3, 'paper', .5, 70, True); F._i(w, -163.4, 69.03, -11.5, 'paper', .5, -20, True)
    put(w, 'decree', -158.5, 71.15, -36.79, 0, 1.0, keep=True)
    # stacked tables, cold pans, rolled awnings under the almond in the south-east corner
    for n, x, y, z, a, f in (('table', -153.3, 0, -10.2, 88, 0), ('table_c', -153.3, 1.70, -10.1, 93, 1), ('table_b', -153.2, 1.72, -10.2, 86, 0), ('table', -153.4, 3.42, -10.0, 95, 1),
                             ('table_b', -153.4, 0, -7.7, 92, 0), ('table', -153.3, 1.70, -7.8, 88, 1), ('table_c', -153.5, 1.72, -7.6, 97, 0), ('table', -151.9, 0, -9.0, 90, 0), ('table_b', -151.95, 1.70, -9.1, 84, 1), ('table_c', -153.0, 0, -5.4, 80, 0)):
        if f: b = pb.BUILT['rw_' + n]; w.prop(x, 69 + y - b.size[1] / 32, z, 'rw_' + n, 1., a, 180, '{Tags:["mac_keep"],view_range:2.0f,brightness:{sky:14,block:0}}')      # upside down on the one below
        else: put(w, n, x, 69 + y, z, a, keep=True)
    put(w, 'fritterpan', -153.1, 69.86, -5.2, 30, .9); put(w, 'fritterpan', -154.6, 69, -4.2, 200, .85); F._d(w, -153.4, 71.44 + 1.14, -7.7, 'white_wool', (.3, .22, 1.7), 10, vr=1.4); F._d(w, -153.35, 71.66 + 1.14, -7.7, 'red_wool', (.26, .2, 1.6), 6, vr=1.4)
    for k in range(3): bar(w, (-151.35 + .12 * k, 69, -6.4 + .1 * k), (-150.4 + .1 * k, 71.6, -6.3 + .12 * k), 'spruce_planks', .08, .08, vr=.8)                            # awning poles against the kerb
    w.set(-156, 69, -5, S('campfire', lit=False, facing='north')); w.set(-155, 69, -10, S('campfire', lit=False, facing='east')); w.set(-151, 69, 6, 'barrel'); w.set(-151, 69, 5, S('barrel', facing='west')); w.set(-151, 70, 6, 'composter')
    w.sign(-155, 69, -7, ['炸糕', '今天', '不卖'], rot=5, wood='spruce')
    # brooms, buckets, a hose cart: the washing of the square
    for x, z, a in ((-150.6, -30.5, 90), (-150.6, -29.9, 90)): bar(w, (x, 69, z), (x + .5, 70.7, z + .1), 'oak_planks', .06, .06, vr=.8); F._d(w, x - .02, 69, z, 'hay_block', (.3, .28, .14))
    for x, z in ((-151.4, -31.4), (-163.6, 5.4), (-152.2, -28.4)): put(w, 'bucket', x, 69, z, 40, 1.)
    # lamps, benches, a tree
    for x, z in ((-165, -33), (-151, -33), (-165, -14), (-151, -12), (-165, 6)): A.lamp(w.frame(x, 68, z, 1 if x < -160 else 3), 'doble', 5)
    for z, f in ((-2, 3),): A.bench(w.frame(-151, 68, z, 1), 3, 'hierro')
    flora.almond(w, -153, 68, 0, size=.95, old=True, autumn=.4)
    for x, z in ((-152, 0), (-154, 0), (-153, 1), (-153, -1)): w.set(x, 69, z, slab('stone_brick')) if w.is_air(x, 69, z) else None
    for x, z in ((-152, 1), (-154, 1), (-152, -1), (-154, -1)): w.set(x, 69, z, slab('stone_brick')) if w.is_air(x, 69, z) else None
    for i in range(26):
        x, z = -153 + int(w.rng.normal(0, 3.2)), int(w.rng.normal(0, 3.2))
        if -165 < x < -150 and w.is_air(x, 69, z) and not w.is_air(x, 68, z) and w.name(x, 68, z) != 'water': w.set(x, 69, z, S('leaf_litter', segment_amount=1 + i % 4, facing=('north', 'south', 'east', 'west')[i % 4]))
    # an emplacement at ground level: only the ring is left
    put(w, 'sandbags', -162.6, 69, -29.6, 200, 1.05, keep=True); F._d(w, -162.7, 69, -30.6, 'yellow_terracotta', (.05, .05, .16), 30); F._d(w, -162.3, 69, -30.3, 'yellow_terracotta', (.05, .05, .16), 80)
    # fence along the track
    for z in [*range(-19, 15), *range(-33, -28)]:
        w.set(-167, 68, z, 'stone_bricks'); w.set(-167, 69, z, 'dark_oak_fence' if z % 4 else 'stone_brick_wall')


def crossing(w):
    """Level crossing of the main street, on the way to the company gate at x -188."""
    for x in range(-187, -166):
        zc = -24 if x > -176 else -24 - round((-176 - x) * .5)
        for z in range(zc - 4, zc + 5):
            if x < -174: column(w, x, z, BED, ('polished_andesite' if H(x, z) < .3 else 'gravel' if H(x, z) < .75 else 'stone_bricks') if abs(z - zc) < 4 else 'stone_bricks'); w.clear(x, 69, z, x, 80, z)
    for x in range(-174, -165):
        for z in range(-28, -19): w.set(x, 68, z, 'gravel'); w.set(x, 69, z, td('spruce' if H(x, 3) < .4 else 'dark_oak', 'east'))
    w.fill(-166, 68, -28, -166, 68, -20, 'stone_bricks'); w.clear(-166, 69, -28, -166, 69, -20)
    for (x, z, s) in ((-165, -29, 1), (-175, -19, -1)):                       # barriers, standing open
        w.set(x, 69, z, 'polished_blackstone_wall'); w.set(x, 70, z, 'polished_blackstone_wall'); L = 8.4; a = math.radians(68); px, py, pz = x + .5, 70.7, z + .5
        for k in range(6): t0, t1 = -1.4 + k * (L + 1.4) / 6, -1.4 + (k + 1) * (L + 1.4) / 6; bar(w, (px + .3, py + t0 * math.sin(a), pz + s * t0 * math.cos(a)), (px + .3, py + t1 * math.sin(a), pz + s * t1 * math.cos(a)), 'red_concrete' if k % 2 else 'white_concrete', .13, .13, True)
        w.block_display(px + .3, py - 1.6, pz - s * .6, 'polished_blackstone', (.4, .5, .4), extra='{view_range:1.5f}'); w.set(x, 71, z, 'lantern')
    for x, z, yaw in ((-164.4, -19.4, 270), (-175.6, -28.6, 90)): w.set(math.floor(x), 69, math.floor(z), 'dark_oak_fence'); w.set(math.floor(x), 70, math.floor(z), 'dark_oak_fence'); put(w, 'sign_stop', math.floor(x) + .5, 71, math.floor(z) + .5, yaw, 1.5, keep=True)


def signal(w, x, z, y=BED, yaw=0, go=False, h=7, side=1):
    """Semaphore: lattice post with ladder, arm, lamp. yaw = the way its face looks."""
    w.set(x, y + 1, z, 'polished_andesite'); w.fill(x, y + 2, z, x, y + h, z, 'andesite_wall'); w.set(x, y + h + 1, z, 'waxed_oxidized_lightning_rod[facing=up]')
    f = w.frame(x, y, z, {0: 0, 90: 1, 180: 2, 270: 3}[yaw])
    if go: put(f, 'arm', .5, h - .3, 1.1, 0, 1.25, 0, keep=True)
    else: put(f, 'arm', .5, h - .3, 1.1, 0, 1.25, keep=True)
    f.set(0, h - 1, 1, S('light', level=9))


def cabin(w):
    """Signal cabin on stilts at the crossing: levers, stove, kettle, the book in which nothing is written."""
    x0, x1, z0, z1 = -182, -177, -38, -33; w.clear(x0 - 2, 69, z0 - 1, x1 + 1, 84, z1 + 4)
    for x in range(x0 - 2, x1 + 2):
        for z in range(z0 - 1, z1 + 5): column(w, x, z, BED, 'gravel' if H(x, z) < .5 else 'coarse_dirt' if H(x, z) < .75 else 'packed_mud')
    for x in (x0, x1):
        for z in (z0, z1): w.set(x, 69, z, 'cobblestone'); w.fill(x, 70, z, x, 72, z, S('stripped_dark_oak_log'))
    for z in (z0, z1): w.set(x0 + 1, 72, z, st('dark_oak', 'west', 'top')); w.set(x1 - 1, 72, z, st('dark_oak', 'east', 'top'))
    for x in (x0, x1): w.set(x, 72, z0 + 1, st('dark_oak', 'north', 'top')); w.set(x, 72, z1 - 1, st('dark_oak', 'south', 'top'))
    w.fill(x0, 73, z0, x1, 73, z1, 'spruce_planks'); w.walls(x0, 74, z0, x1, 77, z1, WHITE); w.walls(x0, 74, z0, x1, 74, z1, BOARD); w.walls(x0, 77, z0, x1, 77, z1, S(POST, axis='x')); w.fill(x0, 77, z0, x0, 77, z1, S(POST, axis='z')); w.fill(x1, 77, z0, x1, 77, z1, S(POST, axis='z'))
    for x in (x0, x1):
        for z in (z0, z1): w.fill(x, 74, z, x, 77, z, POST)
    w.fill(x1, 75, z0 + 1, x1, 76, z1 - 1, 'glass_pane'); w.fill(x0 + 1, 75, z1, x1 - 1, 76, z1, 'glass_pane'); w.fill(x0 + 1, 75, z0, x1 - 1, 76, z0, 'glass_pane'); w.set(x0, 75, z1 - 1, 'glass_pane'); w.set(x0, 76, z1 - 1, 'glass_pane')
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], 78, 'zinc_rojo', .5, eave='mangrove', ridge=None); w.fill(x0 + 1, 78, z0 + 1, x1 - 1, 78, z1 - 1, 'spruce_planks')
    w.door(x0, 74, z0 + 1, 'east', 'warped', 'left', True)                    # outside stair on the west side, climbing north
    for i in range(5): w.set(x0 - 1, 69 + i, z1 + 1 - i, st('spruce', 'north')); w.set(x0 - 2, 70 + i, z1 + 1 - i, 'spruce_fence'); w.set(x0 - 2, 69 + i, z1 + 1 - i, 'spruce_fence')
    w.fill(x0 - 1, 73, z0, x0 - 1, 73, z0 + 1 - 1 + 1, slab('spruce', 'top')); w.set(x0 - 2, 74, z0 + 1, 'spruce_fence'); w.set(x0 - 2, 74, z0, 'spruce_fence')
    for z in (z0, z0 + 1, z0 + 2): w.set(x0 - 1, 73, z, slab('spruce', 'top')); w.set(x0 - 2, 74, z, 'spruce_fence')
    w.set(x0 - 1, 74, z0 - 1, 'air'); w.fill(x0 - 1, 70, z0, x0 - 1, 72, z0, 'spruce_fence'); w.set(x0 - 1, 69, z0, 'cobblestone')
    # inside: x -181..-178, z -37..-34
    y = 74; F.rug(w, -181, -36, -180, -34, y, 'wayuu'); put(w, 'levers', -177.75, y, -35.5 - .5, 90, 1.2)
    w.set(-181, 74, -34, 'blast_furnace[facing=east,lit=true]') ; w.fill(-181, 75, -34, -181, 77, -34, 'polished_blackstone_wall'); w.fill(-181, 78, -34, -181, 81, -34, 'polished_blackstone_wall'); F.prop(w, -180.35, 74.0, -33.6, 'coffee_pot', .36, 60)
    F.table(w, -180, y, -37, 'south', 2, 1, 'spruce'); put(w, 'logbook', -179.4, 75.05, -36.5, 0, .5); F.oil_lamp(w, -178.5, 75.05, -36.7); F.prop(w, -178.9, 75.05, -36.35, 'coffee_cup', .22, 40); F.chair(w, -180, y, -36, 'north', 'hide'); put(w, 'telephone', -181.1 + .47, 75.0, -35.6, 270, .8)
    lampat(w, -180, 77, -35); P.put(w, -179.6, 74.05, -34.9, 'rail_signal', yaw=265); w.set(-178, 74, -34, 'potted_flowering_azalea_bush')


def water_and_coal(w):
    A.water_tank(w.frame(-180, BED, -46), 9, 3, True, ['水', '两种颜色', '都能喝'])
    w.fill(-183, 68, -49, -177, 68, -43, 'cobblestone'); w.replace(-183, 68, -49, -177, 68, -43, 'cobblestone', {'gravel': 2, 'mossy_cobblestone': 2, 'coarse_dirt': 1}, .7); puddle(w, -178, -43, 1.3)
    # swinging water crane over the tender
    w.set(-175, 69, -56, 'polished_andesite'); w.fill(-175, 70, -56, -175, 76, -56, 'polished_deepslate_wall'); w.set(-175, 77, -56, 'waxed_cut_copper'); w.set(-175, 78, -56, 'waxed_lightning_rod[facing=up]')
    bar(w, (-174.6, 77.4, -55.5), (-170.4, 77.4, -55.5), 'polished_deepslate', .34, .34, True); w.block_display(-170.5, 76.1, -55.5, 'brown_wool', (.36, 1.4, .36), extra='{Tags:["mac_keep"],view_range:2.f}'); bar(w, (-174.5, 78.2, -55.5), (-171.4, 77.7, -55.5), 'iron_block', .06, .06)
    # coal stage
    x0, x1, z0, z1 = -180, -175, -56, -51; w.fill(x0, 68, z0, x1, 68, z1, 'cobblestone')
    for x in range(x0, x1 - 0):
        for z in range(z0 + 1, z1 + 1):
            if x in (x0, x1 - 1) or z in (z0 + 1, z1): w.fill(x, 69, z, x, 71, z, 'cobbled_deepslate' if H(x, z) < .5 else 'cobblestone'); w.set(x, 72, z, slab('cobblestone'))
            else: w.fill(x, 69, z, x, 70 + int(H(x, z) * 2), z, 'coal_block')
    put(w, 'coalheap', -177.5, 71.5, -53, 0, 1.6, keep=True); w.fill(x1 - 1, 71, -54, x1 - 1, 72, -53, 'air'); bar(w, (-176.3, 71.9, -53), (-174.0, 70.7, -53), 'spruce_planks', 1.7, .1); put(w, 'coalheap', -174.4 + .3, 69, -51.2, 40, .8)
    w.sign(-176, 69, -50, ['煤', '烧完', '为止'], facing='south', wood='dark_oak', color='white')


def banana_wagon(c, L=14):
    """Slatted wagon, full of green stems."""
    c.clear(-3, 1, -(L - 1), 3, 9, 0); z1 = -(L - 1); c.fill(-1, 1, z1, 1, 1, 0, 'polished_blackstone'); c.fill(-3, 2, z1, 3, 2, 0, 'dark_oak_planks')
    c.fill(-2, 3, z1 + 1, 2, 5, -1, 'air')
    for z in range(z1, 1):
        for x in (-3, 3):
            for y in (3, 4, 5): c.set(x, y, z, 'stripped_mangrove_log' if (z % 4 == 0 or z in (0, z1)) else 'mangrove_fence')
            c.set(x, 6, z, S('stripped_mangrove_log', axis='z'))
    for z in (0, z1):
        c.fill(-2, 3, z, 2, 5, z, 'mangrove_planks'); c.fill(-2, 6, z, 2, 6, z, S('stripped_mangrove_log', axis='x')); c.set(0, 3, z, 'mangrove_planks')
    d = -(L // 2)
    for z in (d, d - 1, d + 1): c.fill(3, 3, z, 3, 5, z, 'air')
    for x in range(-3, 4):
        for z in range(z1, 1): c.set(x, 7, z, slab('stone' if abs(x) == 3 else 'polished_andesite'))
    c.fill(-1, 8, z1, 1, 8, 0, slab('polished_andesite'))
    for z in range(z1 + 1, 0):
        for x in (-2, 2):
            c.set(x, 3, z, S('jungle_leaves', persistent=True)); (z % 2 == 0) and F.prop(c, x + .5 - (.25 if x > 0 else -.25), 6.9, z + .5, 'banana_stem', 1.9, z * 50 % 360, hang=True, vr=1.1)
        if z % 3 == 0 and abs(z - d) > 1: F.prop(c, .5, 3, z + .5, 'banana_stem', 1.7, z * 70 % 360, vr=.8)
    livery(c, L, 0, None, line='yellow_concrete', text=None, garland=False, sky=None)
    c.text(.5 + 3.56, 6.24, z1 / 2 + .5, '香 蕉 公 司', 2., 270, color='#f4ecd0'); c.text(.5 - 3.56, 6.24, z1 / 2 + .5, '香 蕉 公 司', 2., 90, color='#f4ecd0')


def goods_shed(w):
    """Banana shed: x -186..-176, z -13..11; hall with scales and stacks, tally office at the south end."""
    x0, x1, z0, z1 = -186, -176, -13, 11
    for x in range(x0 - 0, -173):
        for z in range(z0 - 4, 16): column(w, x, z, BED, 'gravel' if H(x, z) < .3 else 'packed_mud' if H(x, z) < .8 else 'coarse_dirt')
    w.clear(x0, 69, z0 - 1, -174, 90, z1 + 1); w.fill(x0, 69, z0, x1 + 2, 69, z1, 'stone_bricks'); w.fill(x0 + 1, 69, z0 + 1, x1 - 1, 69, z1 - 1, 'spruce_planks')
    pz = tuple(range(z0, z1 + 1, 4)); O = 'acacia_log'
    for (a, b, c_, d) in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)): w.fill(a, 70, b, c_, 74, d, O); w.fill(a, 70, b, c_, 70, d, 'mangrove_planks'); w.fill(a, 74, b, c_, 74, d, S('stripped_dark_oak_log', axis='x' if b == d else 'z'))
    for z in pz:
        for x in (x0, x1): w.fill(x, 70, z, x, 74, z, 'stripped_dark_oak_log')
    for x in (x0, -181, x1):
        for z in (z0, z1): w.fill(x, 70, z, x, 74, z, 'stripped_dark_oak_log')
    for z in range(z0 + 1, z1): (z - z0) % 4 and w.set(x0, 73, z, td('acacia', 'west', 'bottom', True)); (z - z0) % 4 and w.set(x1, 73, z, td('acacia', 'east', 'bottom', True))
    ro = A.roof(w, [(x0 - 0, z0 - 1, x1 + 3, z1 + 1)], 75, 'zinc', .5, gables='ns', eave=None, ridge=None)
    A.roof_gables(w, ro, 'n', z0, x0, x1, 75, 'acacia_log'); A.roof_gables(w, ro, 's', z1, x0, x1, 75, 'acacia_log')
    for z in range(z0, z1 + 1, 4): w.fill(x0 + 1, 75, z, x1 - 1, 75, z, S('stripped_dark_oak_log', axis='x')); w.set(x1 + 2, 70, z, 'cobblestone_wall'); w.fill(x1 + 2, 71, z, x1 + 2, 74, z, 'dark_oak_fence') if w.is_air(x1 + 2, 74, z) else w.fill(x1 + 2, 71, z, x1 + 2, 73, z, 'dark_oak_fence')
    for a, b in ((-8, -6), (0, 2)):
        w.fill(x1, 70, a, x1, 73, b, 'air'); bar(w, (x1 + 1.08, 74.05, a - 3.), (x1 + 1.08, 74.05, b + 1.), 'polished_blackstone', .08, .1)
        for k in range(3): w.block_display(x1 + 1.1, 70.02, a - 2.5 + .97 * k, 'spruce_planks', (.1, 3.95, .94), extra='{view_range:1.2f}')
    w.fill(-182, 70, z0, -180, 72, z0, 'air'); w.fill(-182, 73, z0, -180, 73, z0, S('stripped_dark_oak_log', axis='x')); w.fill(-182, 69, z0 - 1, -180, 69, z0 - 1, st('stone_brick', 'south')); put(w, 'sign_goods', -180.5, 73.05, z0 - .08, 180, 2.0, keep=True)
    # partition and office
    w.fill(x0 + 1, 70, 4, x1 - 1, 74, 4, 'birch_planks'); w.fill(x0 + 1, 70, 4, x1 - 1, 70, 4, 'mangrove_planks'); w.fill(-184, 71, 4, -183, 72, 4, 'glass_pane'); w.door(-179, 70, 4, 'south', 'spruce', 'left', True); w.fill(x0 + 1, 75, 5, x1 - 1, 75, z1 - 1, 'birch_planks')
    window(w, x0, 71, 7, 'w', 2, 2, shut='dark_oak'); window(w, x1, 71, 7, 'e', 2, 2, shut='dark_oak'); window(w, -183, 71, z1, 's', 2, 2, shut='dark_oak'); w.door(-179, 70, z1, 'north', 'dark_oak', 'left', True); w.set(-179, 69, z1 + 1, st('stone_brick', 'north'))
    shed_hall(w); shed_office(w)
    # dock clutter
    F.crates(w, -175, 70, 6, 2, 2, 2, 'banana_bunch'); F.crates(w, -174, 70, -11, 1, 2, 1, 'banana_bunch'); F.prop(w, -174.0, 70, -3.4, 'banana_stem', 1.5, 20); F.prop(w, -174.6, 70, -2.7, 'banana_stem', 1.4, 80); put(w, 'sandbags', -174.2, 70, 10.4, 200, .9)


def shed_hall(w):
    """Room 11: x -185..-177, z -12..3. Stacks to the beams, a hanging rail of stems, the big scale, men who are paid in ham."""
    y = 70
    w.set(-181, 74, -9, S('iron_chain', axis='y')); lampat(w, -181, 73, -9); w.set(-181, 74, -1, S('iron_chain', axis='y')); lampat(w, -181, 73, -1)
    for (x, z, a, d, h) in ((-185, -12, 2, 3, 3), (-185, -8, 2, 2, 2), (-185, -3, 3, 2, 3), (-185, 0, 2, 3, 2), (-178, -12, 2, 2, 3), (-177, -3, 1, 2, 2)): F.crates(w, x, y, z, a, d, h, 'banana_bunch')
    w.fill(-183, 74, -11, -183, 74, 3, S('iron_chain', axis='z'))
    for i, z in enumerate((-9.5, -5.2, -4.3, 1.8)): F.prop(w, -182.5, 74.4, z, 'banana_stem', 1.5, 40 * i, hang=True)
    F.prop(w, -179.2, y, -4.6, 'cockpit_scale', 2.3, 270)
    P.put(w, -180.6, 70, -5.4, 'worker', yaw=250); P.put(w, -179.3, 70, 2.2, 'worker_woman', yaw=30); F.prop(w, -179.6, 70.9, 1.9, 'banana_bunch', .6, 80)
    for i in range(14): x, z = -181.5 + 3.2 * H(i, 1, 5), -11 + 13 * H(i, 2, 6); F._i(w, x, 70.02, z, 'kelp' if i % 3 else 'dead_bush', .5, 57 * i, True)
    w.painting(-181, 72, 3, 'north', 'macondo:company_poster'); w.sign(-182, 72, 3, ['点数', '一串算一串', '人另算'], facing='north', wood='birch')
    w.sign(-178, 71, 3, ['内有蜘蛛', '船票已付'], facing='north', wood='spruce'); w.set(-177, 70, 3, 'composter'); F.prop(w, -176.5, 71.0, 3.5, 'scorpion', .5, 220)
    F.field_tools(w, -177, y, -5, 'west', 1)
    w.fill(-179, 74, -11, -179, 74, 3, S('iron_chain', axis='z'))
    for i, z in enumerate((-10.4, -7.4, -3.2, -2.2, -.6, .6, 2.4)): F.prop(w, -178.5 if i % 3 else -182.5, 74.4, z, 'banana_stem', 1.35 + .1 * (i % 3), 70 * i, hang=True, vr=.9)
    for i, (x, z) in enumerate(((-176.7, -9.5), (-177.6, -9.1), (-184.4, -5.6), (-183.7, -5.3), (-184.5, -4.6), (-184.5, 2.6), (-182.4, -11.4), (-179.4, -11.5))): F.prop(w, x, y, z, 'banana_stem', 1.15 + .12 * (i % 3), 50 * i, vr=.8)
    F.prop(w, -180.9, 71.25, -5.55, 'banana_stem', 1.0, 30, vr=.9)
    [w.set(x, 70, z, S('leaf_litter', segment_amount=n, facing='north')) for x, z, n in ((-182, -10, 4), (-180, -9, 2), (-181, 0, 3), (-183, 3, 4)) if w.is_air(x, 70, z)]


def shed_office(w):
    """Room 12: x -185..-177, z 5..10. The tally clerk, columns of crosses, ham vouchers instead of wages."""
    y = 70; A.floor(w, -185, 5, -177, 10, 69, 'tablas'); beams(w, -185, 5, -177, 10, 74, 'spruce', 2)
    F.typewriter_desk(w, -183, y, 5, 'south', 'oak'); P.put(w, -182.5, 70.55, 6.55, 'townsman_a', yaw=180, sit=True, hat=False, hand=False)
    F.filing_cabinet(w, -181, y, 5, 'south', 2); F.filing_cabinet(w, -185, y, 10, 'north', 3); F.safe(w, -177, y, 5, 'west')
    F.table(w, -181, y, 8, 'south', 3, 1, 'oak'); F.scales(w, -181.5, 71.06, 8.5, .8); F.prop(w, -180.4, 71.06, 8.4, 'money_bundle', .5, 20); F.prop(w, -179.6, 71.06, 8.55, 'lottery_tickets', .5, 200)
    w.prop(-182.1, 71.22, 8.55, 'rw_ham', .8, 60, 90, '{view_range:.6f}')
    w.sign(-181, 73, 5, ['本周工资', '火腿一条', '或半条', '概不找零'], facing='south', wood='birch')
    w.set(-181, 74, 7, S('iron_chain', axis='y')); lampat(w, -181, 73, 7); F.hat_stand(w, -177, y, 10, 'hat_panama')
    for i, x in enumerate((-179.3, -178.6, -179.0)): F._i(w, x, 70.02 + .004 * i, 7.2 + .3 * i, 'paper', .4, 33 * i, True)
    F.crates(w, -177, y, 9, 1, 1, 1, 'banana_bunch', 1.)
    for k in range(4): put(w, 'ham', -183.9 + k * .75, 72.85 - .08 * (k % 2), 8.5, 40 * k, 1.05, vr=.8)                             # the wages, on hooks
    w.block_display(-180.02, 72.0, 10.95, 'black_concrete', (1.9, 1.2, .06), extra='{view_range:.8f}'); w.block_display(-180.02, 71.92, 10.92, 'oak_planks', (2.0, .08, .14), extra='{view_range:.8f}'); w.text(-180.02, 72.6, 10.88, '正正正正正 串', 1.35, 180, color='#f2efe6'); w.text(-180.02, 72.12, 10.88, '人 不点', 1.35, 180, color='#f2efe6')
    F.rug(w, -182, 6, -180, 7, y, 'green', 'stripes'); hang(w, -184.96 + .1, 73.1, 5.6, 270, 'hat_panama'); hang(w, -184.96 + .1, 73.1, 6.3, 270, 'hat_straw'); F.prop(w, -184.5, 70, 6.1, 'trunk_stack', 1.1, 270); F.shelf_row(w, -178, 72, 5, 'south', 1, 1, 'oak', ('book', 'writable_book', 'paper'), 1.); w.set(-185, 74, 5, S('light', level=8)); w.set(-177, 74, 10, S('light', level=8))
    F.chair(w, -181, y, 9, 'north', 'ladder'); F.prop(w, -180.95, 71.06, 8.75, 'coffee_cup', .22, 100)


def wash_house(w):
    """House of the woman who says that nobody died: kitchen with fire and coffee, bedroom behind; x -165..-153, z 8..15."""
    x0, x1, z0, z1 = -165, -153, 8, 15; w.fill(x0, 68, z0, x1, 68, z1, 'cobblestone'); w.clear(x0 - 1, 69, z0 - 1, x1 + 1, 85, z1 + 1)
    A.room(w, x0, z0, x1, z1, 69, 5, 'cal', 'rosa', .55); w.fill(x0 + 1, 68, z0 + 1, x1 - 1, 68, z1 - 1, 'packed_mud'); A.wall(w, -159, z0, -159, z1, 69, 5, 'cal', 'rosa', .5, 'e')
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], 74, 'zinc_rojo', .5, eave='spruce', ridge=None); w.fill(x0 + 1, 73, z0 + 1, x1 - 1, 73, z1 - 1, 'air'); w.fill(x0 + 1, 74, z0 + 1, x1 - 1, 74, z1 - 1, 'spruce_planks')
    w.clear(-164, 69, 9, -160, 73, 14); w.clear(-158, 69, 9, -154, 73, 14)
    f = A.face(w, -156, 69, z0, 'n'); A.door(f, 1, 3, 'rosa', open=True, step=False); window(w, -163, 70, z0, 'n', 2, 2, 'iron_bars', 'mangrove'); w.door(-159, 69, 12, 'west', 'spruce', 'left', True)
    window(w, x1, 70, 11, 'e', 2, 2, 'iron_bars', 'mangrove'); window(w, x0, 70, 11, 'w', 2, 2, 'iron_bars', 'mangrove')
    # kitchen x -158..-154, z 9..14
    y = 69; A.floor(w, -158, 9, -154, 14, 68, 'cocina'); beams(w, -158, 9, -154, 14, 73, 'spruce', 2); F.hearth(w, -157, y, 14, 'north'); w.emit(-156.3, 76, 14.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 12, 60); w.fill(-157, 75, 14, -157, 78, 14, 'mud_brick_wall')
    F.table(w, -154, y, 10, 'west', 2, 1, 'spruce'); F.prop(w, -153.5, 70.06, 10.4, 'coffee_pot', .4, 60); F.prop(w, -153.6, 70.06, 9.7, 'coffee_cup', .24, 0); F.prop(w, -153.4, 70.06, 11.0, 'bread_basket', .5, 90)
    F.chair(w, -156, y, 13, 'south', 'hide'); P.put(w, -155.5, 69.5, 13.4, 'jose_arcadio_segundo', yaw=10, sit=True, hat=False); F.prop(w, -156.6, 69, 12.6, 'hat_straw', .45, 30)
    bar(w, (-158, 71.9, 11.5), (-153.0, 71.9, 11.5), 'white_wool', .03, .03, vr=.6); F._d(w, -156.8, 71.0, 11.5, 'white_wool', (.8, .9, .06)); F._d(w, -157.3, 71.35, 11.5, 'white_wool', (.24, .5, .07)); F._d(w, -156.3, 71.35, 11.5, 'white_wool', (.24, .5, .07)); F._d(w, -155.4, 70.75, 11.5, 'light_gray_wool', (.6, 1.15, .06))
    P.put(w, -154.9, 69, 12.3, 'worker_woman', yaw=120, hat=False, hand='{id:"minecraft:bowl",count:1}'); F.shelf_row(w, -158, 71, 10, 'east', 2, 1, 'spruce', ('bowl', 'honey_bottle', 'decorated_pot', 'bread'), .9); w.set(-154, 69, 14, S('water_cauldron', level=3)); w.set(-154, 69, 13, 'barrel')
    F.prop(w, -154.2, 72.9, 9.6, 'banana_stem', .9, 0, hang=True); F.oil_lamp(w, -153.4, 70.06, 9.3); w.set(-156, 72, 10, S('light', level=8))
    # bedroom and laundry x -164..-160, z 9..14
    A.floor(w, -164, 9, -160, 14, 68, 'tablas_z'); beams(w, -164, 9, -160, 14, 73, 'spruce', 2); F.bed_simple(w, -164, y, 14, 'north', 'white', 'red'); F.crib(w, -162, y, 14, 'north') ; F.side_table(w, -163, y, 14, 'north', kind='crate', thing='candlestick'); F.lamp(w, -163, 71, 13, 11)
    w.painting(-161, 71, 14, 'north', 'macondo:saint_b'); F.table(w, -160, y, 10, 'west', 2, 1, 'spruce'); put(w, 'folded', -159.55, 70.06, 10.15, 95, .75, vr=.7); put(w, 'folded', -159.6, 70.06, 11.5, 85, .7, vr=.7); F._d(w, -159.5, 70.06, 10.9, 'polished_blackstone', (.2, .18, .34), 30)
    for i, (z, c_) in enumerate(((9.5, 'white_wool'), (10.6, 'light_gray_wool'), (11.6, 'white_wool'))): put(w, 'laundry', -163.45, 69, z + .1 * i, 70 * i, .85 - .06 * i, vr=.8)
    F.rug(w, -163, 11, -161, 12, y, 'straw', 'stripes')
    # yard at the front: trough, washing, the woman at work
    put(w, 'washtub', -161.4, 69, 5.9, 20, 1.15, keep=True); P.put(w, -161.3, 69, 4.6, 'rail_washer', yaw=0, pose='crouching'); w.click(-161.3, 69, 4.6, 'mac_washer', 1., 1.8); put(w, 'laundry', -159.9, 69, 6.4, 30, 1., keep=True); put(w, 'laundry', -162.9, 69, 6.5, 150, .9, keep=True); w.sign(-158, 71, 7, ['洗衣', '不问衣服', '哪来的'], facing='north', wood='mangrove', color='white')
    F.water_jars(w, -158, y, 14, 'east'); P.put(w, -157.3, 69, 10.7, 'child_girl', yaw=220); F.prop(w, -157.1, 69, 11.5, 'toy_monkey_drum', .4, 30); F.pan(w.frame(-155, 0, 14, 2), .5, 71.4, .06, .36); F.pan(w.frame(-155, 0, 14, 2), .05, 71.3, .06, .3); w.painting(-155, 71, 9, 'south', 'macondo:lottery_divine_providence'); F.sack(w, -153.6, 69, 12.3, 'maize', .75, 20)
    F._i(w, -155.2, 69.02, 10.4, 'paper', .3, 40, True); w.set(-158, 73, 9, S('light', level=7)); w.set(-164, 73, 9, S('light', level=8)); lampat(w, -160, 72, 12); w.painting(-164, 71, 10, 'east', 'macondo:saint_a')
    for z_, row in ((10.1, ((-163.4, 'white_wool', .75, .85), (-162.5, 'light_gray_wool', .5, .55), (-161.7, 'white_wool', .8, .9), (-160.8, 'light_blue_wool', .42, .5))), (12.9, ((-163.3, 'white_wool', .8, .9), (-162.4, 'brown_wool', .6, 1.1), (-161.6, 'white_wool', .45, .5), (-160.9, 'pink_wool', .4, .55)))):
        bar(w, (-164, 72.35, z_), (-159.1, 72.35, z_), 'white_wool', .025, .025, vr=.6)
        for x_, k, a, b in row: F._d(w, x_, 72.35 - b, z_, k, (a, b, .05)); a > .6 and (F._d(w, x_ - a * .6, 72.35 - b * .55, z_, k, (.2, b * .5, .06)), F._d(w, x_ + a * .6, 72.35 - b * .55, z_, k, (.2, b * .5, .06)))
    w.sign(-160, 71, 9, ['都洗过了', '没有名字', '自己来认'], facing='south', wood='birch')


def west_yard(w):
    """Strip between the trains and the company fence: cinders, weeds, spare wheels, a hedge the company clips and the railway does not."""
    for x in range(-187, -173):
        for z in range(-128, -37):
            if w.name(x, 68, z) not in ('grass_block', 'coarse_dirt') or not w.is_air(x, 69, z): continue
            r = nz(x, z, 4.5, 60); q = H(x, z, 61); w.set(x, 68, z, 'gravel' if r < .34 and q < .8 else 'coarse_dirt' if r < .5 else 'packed_mud' if r < .62 else 'grass_block')
            if w.name(x, 68, z) == 'grass_block' and q < .4: w.set(x, 69, z, 'short_grass' if q < .28 else 'dandelion' if q < .31 else 'fern')
    flora.hedge(w, -186, -126, -186, -58, 68, 2, 'hibiscus'); flora.hedge(w, -186, -41, -186, -38, 68, 2, 'hibiscus')
    for z in (-122, -104, -84): flora.royal_palm(w, -184, 68, z, .85)
    for x, z, a in ((-184.2, -92, 20), (-183.6, -88.5, 75)): put(w, 'bogie', x, 69, z, a, 1.5, keep=True, sky=15)
    for j in range(2): w.fill(-184, 69 + j, -118 + j, -183, 69 + j, -114 - j, S('stripped_dark_oak_log', axis='z'))
    w.set(-184, 69, -79, 'barrel'); w.set(-184, 69, -78, S('barrel', facing='east')); w.set(-184, 70, -79, slab('spruce')); w.set(-183, 69, -80, 'cauldron'); put(w, 'coalheap', -175.6, 69, -45.4, 30, .7); put(w, 'coalheap', -176.4, 69, -61.2, 80, .6)
    for z in (-112, -78, -59): A.lamp(w.frame(-176, 68, z, 0 if z != -78 else 2), 'electrica', 5)
    chicken(w, -182.6, 69, -84.4, 60); chicken(w, -181.8, 69, -86.0, 150)


def edge(w):
    """The town lies one step higher: kerb wall along x -150, steps where streets come in."""
    for z in range(-128, 17):
        if w.name(-150, 68, z) == 'air' or w.ground(-149, z) < 69: continue
        street = -27 <= z <= -19 or -84 <= z <= -72
        if not w.is_air(-150, 69, z) and not street: continue
        w.set(-150, 69, z, st('stone_brick', 'east') if street else 'stone_bricks' if H(3, z) < .7 else 'mossy_stone_bricks')


def bollards(w):
    """Iron posts with a sagging chain along the kerb, where neither a street nor the hotel comes in."""
    for zs in (range(-70, -54, 4), range(-16, -9, 3), range(-4, 6, 3)):
        zs = [z for z in zs if w.name(-150, 69, z).startswith(('stone', 'mossy'))]
        for z in zs: w.set(-150, 70, z, 'polished_blackstone_wall')
        for a, b in zip(zs, zs[1:]):
            p = [(-149.5, 70.86 - .9 * t * (1 - t), a + .5 + (b - a) * t) for t in (0, .33, .67, 1)]; [bar(w, u, v, 'polished_blackstone', .07, .07, vr=1.2) for u, v in zip(p, p[1:])]


def lane(w):
    """Back lane between the wing and the kerb: what a station keeps behind itself."""
    y = 69; w.set(-152, y, -60, S('water_cauldron', level=3)); bar(w, (-151.75, 70.1, -59.5), (-151.75, 75, -59.5), 'waxed_exposed_copper', .14, .14); w.emit(-151.6, 74.6, -59.5, 'dripping_water', (.05, .1, .05), 0, 1, 14, 24)
    P.put(w, -151.4, y, -66.6, 'child_boy', yaw=20, pose='crouching'); put(w, 'shoebox', -151.55, y, -65.8, 200, 1.); F.chair(w, -152, y, -65, 'north', 'hide'); w.sign(-152, y + 2, -67, ['擦鞋', '单只', '半价'], facing='east', wood='birch')
    for i, a in enumerate((20, -30, 75)): put(w, 'shoe', -150.6 - .3 * i, y, -65.3 + .2 * i, a, .7)
    pb.put(w, -151.94, 70.2, -68.6, 'poster_circus', 270)
    F.crates(w, -152, y, -77, 1, 2, 2, 'mango'); F.sack(w, -151.5, y, -75.2, 'coffee', .8, 30); w.animal(-151.5, y + 1.95 if w.name(-152, 70, -77) != 'air' else y + 1, -76.4, 'cat', 70, '{variant:"minecraft:tabby",Sitting:1b,Silent:1b}')
    for z in (-57.5, -54.5, -78.5): F._d(w, -151.6, 71, z, 'terracotta', (.3, .22, 1.3)); [w.item_display(-151.6, 71.36, z + .45 * k, ('orange_tulip', 'oxeye_daisy', 'red_tulip')[(k + int(-z)) % 3], .42, 90 + 40 * k, extra='{view_range:.5f}') for k in (-1, 0, 1)]
    F.field_tools(w, -152, y, -70, 'east', 1); put(w, 'coalheap', -151.6, y, -72.4, 20, .55); bar(w, (-151.9, 69, -80.6), (-151.75, 72.4, -80.4), 'oak_planks', .06, .06, vr=.8); F._d(w, -151.9, 69, -80.6, 'hay_block', (.16, .3, .34))
    F._i(w, -151.2, 69.02, -62.4, 'paper', .4, 40, True); w.set(-152, 69, -62, S('leaf_litter', segment_amount=3, facing='west')); w.set(-151, 69, -74, S('leaf_litter', segment_amount=2, facing='north'))


def roof_life(w):
    """What the crews left on the roof: empty boxes, a game nobody finished, brass swept into a heap; and the back of the clock."""
    y = 81
    for x in (-159.5, -153.5): bar(w, (x, 81, -42.2), (x, 84.2, -38.05), 'stripped_dark_oak_log', .22, .22, vr=1.4)
    F._d(w, -156.5, 83.1, -38.35, 'spruce_planks', (2.6, .14, .7), vr=1.4); put(w, 'works', -156.5, 82.15, -38.45, 180, 1.35, vr=1.2, sky=13)
    for x, z, a in ((-158.9, -41.6, 20), (-159.6, -41.9, 95), (-154.4, -41.7, -30), (-158.7, -49.2, 60), (-155.0, -50.0, 200)): put(w, 'ammo', x, y, z, a, .95, vr=1.)
    put(w, 'ammo', -156.6, y, -47.8, 10, 1.05); F._d(w, -156.6, 81.48, -47.75, 'spruce_planks', (1.1, .05, .8), 8); F.prop(w, -156.6, 81.53, -47.75, 'playing_cards', .55, 20); F.prop(w, -156.2, 81.53, -47.5, 'coffee_cup', .2, 0)
    for x, z, a in ((-157.9, -47.8, 70), (-155.4, -47.5, 250), (-156.7, -49.0, 0)): F._d(w, x, y, z, 'green_terracotta', (.62, .32, .4), a, vr=.8)
    put(w, 'shells', -158.0, y, -43.6, 0, 1.3); put(w, 'shells', -154.9, y, -40.4, 60, .7); bar(w, (-158.6, 81, -43.1), (-159.0, 82.6, -42.0), 'oak_planks', .06, .06, vr=.7); F._d(w, -158.55, 81, -43.15, 'hay_block', (.36, .28, .16), 20)
    put(w, 'telephone', -152.35, 81.6, -44.5, 90, .7); F._d(w, -152.3, 81, -44.5, 'spruce_planks', (.3, 1.3, .6), vr=.8); bar(w, (-152.3, 81.7, -44.2), (-150.9, 81.2, -43.4), 'black_concrete', .035, .035); bar(w, (-150.9, 81.2, -43.4), (-150.8, 76.0, -43.2), 'black_concrete', .035, .035)
    F.prop(w, -155.8, y, -44.0, 'hat_kepi', .42, 200); F._i(w, -157.2, 81.02, -46.6, 'melon_slice', .3, 30, True)
    # stairwell: what the station master's wife hung there
    w.painting(-153, 77, -46, 'west', 'macondo:ice_factory_poster'); bar(w, (-153.92, 71.05, -50.0), (-153.92, 76.05, -45.0), 'stripped_dark_oak_log', .07, .07, vr=.6)


def hopscotch(q):
    """Chalk squares, one to seven and heaven, half scrubbed away."""
    q.im[..., 3] = 0; c = pb.rgba('e9e2d2'); cells = [(.5, .1, '1'), (.5, .8, '2'), (.15, 1.5, '3'), (.85, 1.5, '4'), (.5, 2.2, '5'), (.15, 2.9, '6'), (.85, 2.9, '7')]; m = np.zeros(q.X.shape, bool)
    for x, y, n in cells:
        X, Y = q.X - x, q.Y - y; m |= (X > -.02) & (X < .72) & (Y > -.02) & (Y < .72) & ((np.abs(X) < .035) | (np.abs(X - .7) < .035) | (np.abs(Y) < .035) | (np.abs(Y - .7) < .035))
    d = np.hypot(q.X - .85, q.Y - 3.62); m |= (np.abs(d - .72) < .04) & (q.Y > 3.6); q.im[m] = c
    for x, y, n in cells: s = pb.canvas(4, 5); pb.digits(s, 0, 0, n, 'e9e2d2'); q.art(np.repeat(np.repeat(s, 2, 0), 2, 1), x + .24, y + .18)
    q.write(.86, 3.74, 'CIELO', 'f2ecdc', at='m'); es.picture('rw_dec_hopscotch', '天'); wash = q.n(.5, .3, 3) + .35 * np.sin(q.X * 5 + q.Y * 3); q.im[(wash > .3) & (q.Y < 1.9) | (q.n(.05, .05, 5) > .7), 3] = 0


def morning(w):
    """The washing of the square, still going on in its far corner; a game of hopscotch it has not quite reached."""
    V.decal(w, 'hopscotch', 1.7, 4.5, hopscotch, (-155.4, 69.012, -13.6), 'f', yaw=0)
    F.cart(w, -164, 69, 9 - 6, 'north', None); F._d(w, -163.5, 69.9, 3.7, 'barrel[facing=north]', (1.15, 1.15, 2.3), vr=1.4); [F._d(w, -163.5, 69.88, z, 'polished_blackstone', (1.2, 1.2, .1), vr=1.4) for z in (2.95, 3.7, 4.45)]
    bar(w, (-164.6, 69.72, 5.3), (-162.4, 69.72, 5.3), 'waxed_exposed_copper', .1, .1); w.emit(-163.5, 69.7, 5.4, 'falling_water', (.55, .02, .05), 0, 2, 5, 32); w.animal(-163.5, 69, -.6, 'mule', 180, '{Tame:1b}'); w.sign(-165, 70, 5, ['公共卫生', '早班'], facing='east', wood='spruce') if not w.is_air(-166, 70, 5) else None
    P.put(w, -160.9, 69, 1.6, 'townsman_b', yaw=115, hat='straw', hand=False); bar(w, (-161.5, 69.05, 1.2), (-160.75, 70.75, 1.55), 'oak_planks', .06, .06, vr=1.); F._d(w, -161.6, 69, 1.15, 'hay_block', (.5, .22, .16), 30, vr=1.)
    for x, z, r in ((-163.5, 6.0, 1.3), (-161.8, .4, 1.0)): puddle(w, x, z, r)


def count(w):
    """In the tunnel somebody has scratched a mark for every one he saw: 3408, from the last lamp into the dark."""
    for i, (z, n) in enumerate(((-166, 234), (-174, 234), (-182, 213))): V.decal(w, f'count{i}', 6, 2.5, V.tally, (TX + 7 - .02, 70.45, z), 'e', px=48, count=n, last=i == 2)


def fallen(w):
    """Along the night train: what drops from a roof or a door when a train goes too fast to stop for it."""
    for i, (x, z, n, a) in enumerate(((-165.6, -206.5, 'hat_straw', 30), (-164.4, -228.4, 'hat_straw', 200), (-165.8, -259.0, 'hat_vueltiao', 70), (-165.4, -278.5, 'hat_ribbon_straw', 140), (-166.0, -306.5, 'hat_straw', 10), (-165.2, -349.0, 'umbrella_closed', 60), (-165.9, -389.5, 'hat_straw', 250))):
        F.prop(w, x, w.ground(math.floor(x), math.floor(z)) + 1 if z != -228.4 else 69, z, n, 1. if n[0] == 'u' else .5, a, vr=.9)
    put(w, 'shoe', -165.0, 69, -323.6, 80, 1., vr=.9)


def last_stop(w):
    """A name board like all the others, standing in the sea."""
    x, z = TX + 6, -467
    for d in (-1, 1): w.fill(x + d, w.ground(x + d, z) + 1, z, x + d, 65, z, 'stripped_dark_oak_log'); w.set(x + d, 66, z, 'dark_oak_fence')
    put(w, 'sea', x + .5, 64.7, z + 1.08, 0, 1.35, 0, keep=True); F.prop(w, x - .5, 67, z + .5, 'signal_lamp', .5, 10, vr=1.6); w.set(x - 1, 67, z, S('light', level=8))


def yard(w):
    """Permanent-way yard north of the station: handcar on a stub of track, sleepers, rails, two almonds."""
    for x in range(-160, -150):
        for z in range(-126, -87): r = A.noise(np.array(x), np.array(0), np.array(z), 4, 3); column(w, x, z, BED, 'gravel' if r > .66 else 'coarse_dirt' if r > .5 else 'packed_mud' if r > .3 else 'grass_block')
    bed(w, -112, -98, -156, 3); rails(w, -112, -98, -156); put(w, 'handcar', -155.5, 69.3, -103, 0, 1.75, keep=True)
    for z, k in ((-118, 5), (-115, 3)):
        for j in range(k): bar(w, (-158.5 + .02 * j, 69.1 + .2 * (j // 3), z + .3 * (j % 3)), (-152.8, 69.1 + .2 * (j // 3), z + .3 * (j % 3)), 'iron_block', .1, .14)
    for j in range(3): w.fill(-153, 69 + j, -96 + j % 2, -151 - j % 2, 69 + j, -93 - j, S('stripped_dark_oak_log', axis='x'))
    put(w, 'tools', -159, 69, -96.5, 30, 1.2); w.set(-159, 69, -100, 'barrel'); w.set(-159, 69, -101, S('barrel', facing='east')); w.set(-160, 69, -100, 'cauldron'); F.crates(w, -160, 69, -109, 1, 2, 1, 'mango')
    flora.almond(w, -153, BED, -106, size=.95, autumn=.3); flora.almond(w, -157, BED, -121, size=.85, autumn=.5); chicken(w, -154.2, 69, -98.6, 40); chicken(w, -155.4, 69, -96.4, 200); chicken(w, -152.6, 69, -101.5, 110, True)
    A.fence(w, [(-151, -126), (-151, -90)], 'estacas', y=BED, gaps=[(-151, -98), (-151, -97)]); 
    for i in range(60):
        x, z = -160 + int(9 * H(i, 1, 21)), -126 + int(38 * H(i, 2, 22))
        if w.is_air(x, 69, z) and w.name(x, 68, z) == 'grass_block': w.set(x, 69, z, ('short_grass', 'short_grass', 'fern', 'dandelion')[i % 4])
    for z in (-122, -110, -98, -88): A.lamp(w.frame(-162, 69, z, 1), 'aceite', 4)
    for z in (-116, -104, -93): put(w, 'bench3s', -161.95, 70, z, 90)
    put(w, 'name', -163.4, 71.6, -124.5, 90, 1.2, keep=True)
    for z in (-126, -123): w.fill(-164, 70, z, -164, 72, z, 'dark_oak_fence')


def siding(w):
    bed(w, -104, -57, -180, 3); rails(w, -100, -57, -180); w.fill(-182, 69, -56, -178, 69, -56, 'stripped_dark_oak_log[axis=x]'); w.fill(-182, 70, -56, -178, 70, -56, S('stripped_dark_oak_log', axis='x'))
    bed(w, -126, -100, -175, 4) ; rails(w, -128, -100, TX, x1=-180, step=30); put(w, 'points', -165.6 + -8.6, 69, -127, 90, 1.) ; brown_coach(w.frame(-180, 69, -60))


def yellow_train(w):
    engine(w.frame(TX, 69, -34)); c = w.frame(TX, 69, -34)
    for i, z in enumerate((-6.7, -9.6, -12.4)):
        for s, yaw in ((1, 270), (-1, 90)): put(c, 'garland' if i % 2 else 'garland_b', .5 + s * 2.2, 4.25, z + .6, yaw, keep=True, sky=15)
    put(c, 'wreath', .5, 2.85, -.1 + .05, 0, 1.18, keep=True, sky=15)
    for s, yaw in ((1, 270), (-1, 90)):
        x = .5 + s * 3.52; bar(c, (x, 4.05, -24.9), (x, 4.05, -18.1), 'red_concrete', .05, .12, True); bar(c, (x, 5.02, -24.9), (x, 5.02, -18.1), 'red_concrete', .05, .1, True); c.text(x + s * .03, 4.28, -21.5, '十一点', 2., yaw, color='#8a1c22'); bar(c, (x, 6.05, -16.9), (x, 6.05, -13.1), 'red_concrete', .05, .1, True)
        for z in (-20.6, -23.4): put(c, 'garland', x + s * .1, 5.05, z, yaw, .92, keep=True)
    mail_van(w.frame(TX, 69, -61)); third_class(w.frame(TX, 69, -74)); dining_car(w.frame(TX, 69, -92)); first_class(w.frame(TX, 69, -109))
    for z in (-73, -91, -108, -60): w.set(TX, 71, z, slab('polished_blackstone', 'top')); w.set(TX, 70, z, S('iron_chain', axis='z'))
    P.put(c, 1.9, 3.5, -15.3, 'rail_driver', yaw=0, sit=True); P.put(c, -.9, 3, -17.4, 'rail_stoker', yaw=200, hand='{id:"minecraft:iron_shovel",count:1}')
    c.click(.5, 5.6, -14.9, 'mac_whistle', 1.2, 1.2)
    w.emit(TX + .5, 79.6, -37.2, 'campfire_signal_smoke', (.25, .1, .25), .006, 1, 6, 110); w.emit(TX + .5, 79.4, -37.2, 'white_smoke', (.3, .2, .3), .02, 2, 5, 80)
    for s in (-1, 1): w.emit(TX + .5 + s * 3.6, 70.4, -36.2, 'cloud', (.5, .1, .6), .015, 2, 9, 48)
    w.emit(TX + 1, 77.8, -44.6, 'cloud', (.1, .2, .1), .02, 1, 14, 48); w.sound_spot(TX + .5, 72, -40, 'event.train_idle', 560, 42, 2.4)
    v = w._view(-174, 70, -126, -166, 78, -34); below = np.roll(v, 1, 0); q = w.names_mask(v, 'yellow_concrete_powder') & bl.IS_AIR[below]; v[q] = S('yellow_concrete')      # sand must not hang over a doorway


# ------------------------------------------------------------------ north: hill with tunnel, trestle, the train without lights
def nz(x, z, s=5., seed=0): return float(A.noise(np.array(x), np.array(0), np.array(z), s, 40 + seed))


ROCK = ('stone', 'andesite', 'tuff', 'mossy_cobblestone', 'cobblestone', 'stone', 'mossy_cobblestone', 'tuff')
LEAFY = ('grass_block', 'moss_block', 'podzol', 'grass_block', 'coarse_dirt', 'moss_block')


def rockface(w, x, z, lo, hi):
    """Turn the visible side of a terrain column into rock."""
    for y in range(lo, hi + 1):
        if w.names_mask(np.array([w.get(x, y, z)]), ['dirt', 'stone', 'coarse_dirt'])[0]: w.set(x, y, z, ROCK[int(nz(x + y * .7, z + y * .3, 2.4, 3) * 7.99)])


def hill(w):
    """Raises the ridge over the tunnel and cuts the approaches: portals at z -158 (south) and z -194 (north)."""
    z0, z1 = -194, -158
    for z in range(-206, -141):
        for x in range(-186, -156):
            h = w.ground(x, z); dx = abs(x - TX); q = nz(x, z, 6, 1) * 3 - 1.5
            if z0 <= z <= z1:
                e = min(1, (min(z - z0, z1 - z) + 2.4) / 9); east = max(0, x + 163) ** 1.35 * 1.5; west = max(0, -181 - x) * 1.1
                h = max(h, int(round(68 + 18 * (.62 + .38 * e) + q - east - west))) if x < -157 else h
            else:
                d = min(abs(z - z0), abs(z - z1)); lim = 68 if dx <= 7 else 68 + (dx - 7) * 1.35 + 1.2 * q
                h = min(h, int(round(max(68, lim))))
            steep = z in (z0, z1) or (x > -164 and z0 <= z <= z1) or (dx in (8, 9, 10) and not z0 <= z <= z1)
            top = LEAFY[int(nz(x, z, 3.3, 2) * 5.99)]
            if steep and nz(x, z, 2, 4) > .45: top = ROCK[int(nz(x, z, 2, 5) * 7.99)]
            if h != w.ground(x, z): column(w, x, z, h, top)
            else: w.set(x, h, z, top) if dx > 6 else None
    for z in range(-206, -141):                                             # rock where the sides are steep
        for x in range(-186, -156):
            h = w.ground(x, z); m = min(w.ground(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if h - m >= 2: rockface(w, x, z, m + 1, h - (0 if h - m > 3 else 1))


def tunnel(w):
    """Bored through the ridge: brick lining, refuges, the first two lamps alight, then none."""
    z0, z1 = -194, -158; C = TX
    inside = lambda dx, y: (abs(dx) <= 6 and 69 <= y <= 73) or (y > 73 and (dx / 6.6) ** 2 + ((y - 73) / 5.4) ** 2 <= 1)
    BR = ('stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'tuff_bricks', 'cracked_stone_bricks', 'stone_bricks', 'mossy_stone_bricks')
    for z in range(z0, z1 + 1):
        for dx in range(-8, 9):
            for y in range(68, 81):
                if inside(dx, y): w.set(C + dx, y, z, 'air')
                elif y > 68 and any(inside(dx + a, y + b) for a, b in ((1, 0), (-1, 0), (0, -1), (1, -1), (-1, -1))): w.set(C + dx, y, z, BR[int(nz(dx + y, z + y * .5, 2.2, 6) * 6.99)])
        w.height[z - Z0, C - 6 - X0:C + 7 - X0] = 68
        for dx in (-6, -5, 5, 6): w.set(C + dx, 68, z, 'gravel' if H(C + dx, z) < .6 else 'mud' if H(C + dx, z) > .9 else 'coarse_dirt')
    for z, o in ((z1, 1), (z0, -1)):                                        # portals: ashlar ring, wing walls, coping
        for dx in range(-11, 12):
            for y in range(69, 86):
                r = (dx / 6.6) ** 2 + ((y - 73) / 5.4) ** 2 if y > 73 else (dx / 6.6) ** 2; g = 84 - max(0, abs(dx) - 6) * 1.7
                if inside(dx, y) or y > g: continue
                ring = r < 1.55; k = 'polished_andesite' if ring else ('stone_bricks' if H(dx, y, z) < .7 else 'mossy_stone_bricks' if H(dx, y, z + 1) < .7 else 'andesite')
                for d in (0, o): w.set(C + dx, y, z + d, k)
                if y + 1 > g: w.set(C + dx, y + 1, z + o, slab('polished_andesite')); w.set(C + dx, y + 1, z, slab('polished_andesite'))
        for y in (78, 79): w.set(C, y, z + 2 * o, st('polished_andesite', 'north' if o > 0 else 'south', 'top')) if y == 78 else w.set(C, y, z + 2 * o, 'chiseled_stone_bricks')
        f = 'south' if o > 0 else 'north'
        flora.wall_vines(w, [(x, y, z + 2 * o, f) for x in (*range(C - 11, C - 6), *range(C + 7, C + 11)) for y in range(70, 82) if w.is_air(x, y, z + 2 * o) and not w.is_air(x, y, z + o)], .35, 3)
    put(w, 'sign_quiet', C + .5, 80.3, z1 + 2.06, 0, 2.6, keep=True)
    for k, z in enumerate(range(z1 - 5, z0 + 3, -8)):                         # refuges
        for s in (-1, 1):
            x = C + s * 7; w.fill(x, 69, z, x, 71, z + 1, 'air'); w.fill(x + s, 69, z, x + s, 71, z + 1, 'stone_bricks')
            if k < 2 and s > 0: w.set(x, 69, z, 'cobblestone_wall'); w.set(x, 70, z, 'lantern')
            elif k == 2 and s > 0: w.set(x, 69, z, 'cobblestone_wall'); w.set(x, 70, z, S('candle', candles=1, lit=False))
    for z in range(z1 - 3, z0, -6): w.set(C + 5, 76, z, 'iron_chain') if inside(5, 76) else None
    for x, y, z in ((C + 5, 75, -176), (C - 5, 75, -181), (C + 4, 76, -188), (C - 4, 76, -164)): w.entity(x + .5, y + .1, z + .5, '{id:"minecraft:bat",BatFlags:1b,NoAI:1b,Silent:1b,PersistenceRequired:1b,Invulnerable:1b}')
    for z in (-162, -170, -178, -186): w.emit(C + 5.5, 77, z, 'dripping_water', (.8, .1, 1.5), 0, 1, 17, 24)
    w.sound_spot(C + .5, 72, -176, 'place.wind_low', 720, 22, 1.)


def trestle(w, z0, z1, half=5, walk=0, step=6, wood='spruce', keep_ground=False):
    """Timber trestle carrying the bed at y 68 from z0 to z1: deck, stringers, pile bents with braces down to the ground. walk: extra width of a footway on the east side."""
    x0, x1 = TX - half, TX + half + walk; L = S(f'stripped_{wood}_log')
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            w.clear(x, 69, z, x, 80, z)
            r = H(x // 3, z, 8); w.set(x, 68, z, 'dark_oak_planks' if r < .25 else f'{wood}_planks' if r < .93 else slab(wood, 'top')) if abs(x - TX) <= half or z % 1 == 0 else None
        w.fill(x0, 67, z, x0, 67, z, S(f'stripped_dark_oak_log', axis='z')); w.set(x1, 67, z, S('stripped_dark_oak_log', axis='z')); w.set(TX - 2, 67, z, S('dark_oak_log', axis='z')); w.set(TX + 2, 67, z, S('dark_oak_log', axis='z'))
        for x in (x0, x1): w.set(x, 69, z, f'{wood}_fence') if x == x1 or z % 1 == 0 else None
        if z % 2 == 0: k = 'spruce' if H(TX, z, 3) < .22 else 'dark_oak'; [w.set(TX + dx, 69, z, td(k, 'north')) for dx in range(-2, 3)]
    n = max(1, round((z1 - z0) / step)); zs = [z0 + round(i * (z1 - z0) / n) for i in range(n + 1)]
    for z in zs:
        g = [w.ground(x, z) for x in range(x0, x1 + 1)]; w.fill(x0, 66, z, x1, 66, z, S('dark_oak_log', axis='x'))
        for i, x in enumerate((x0, x0 + 3, x1 - 3, x1)):
            y = w.ground(x, z)
            while y < 66: y += 1; w.set(x, y, z, L if y > 62 or y <= 60 else L)
            w.set(x, 69, z, f'stripped_{wood}_log'); w.set(x, 70, z, slab(wood)) if x in (x0, x1) else w.set(x, 69, z, 'air')
        lo = min(g)
        for y in range(63, 66):                                               # cross braces in fences
            a = x0 + 1 + (65 - y) * 2; b = x1 - 1 - (65 - y) * 2
            for x in (a, a + 1, b, b - 1): w.is_air(x, y, z) and w.set(x, y, z, 'dark_oak_fence')
    for a, b in zip(zs, zs[1:]):
        for x in (x0, x1): w.is_air(x, 66, (a + b) // 2) and w.set(x, 66, (a + b) // 2, S('dark_oak_log', axis='z'))
    for z in (*range(z0 - 1, z0 - 4, -1), *range(z1 + 1, z1 + 4)):               # abutments
        for x in range(x0 - 1, x1 + 2):
            h = w.ground(x, z)
            if h < 68:
                for y in range(h, 68): w.set(x, y, z, 'cobblestone' if H(x, y, z) < .5 else 'mossy_cobblestone')
                w.height[z - Z0, x - X0] = 67


def night_wagon(c, L, kind=0, seed=0, ajar=False):
    """Long closed goods wagon of the night train. kinds: 0 boards and bars, 1 vertical planks with a barred slit, 2 iron-bound, 3 slatted cattle wagon lined with black, 4 covered with tarpaulin."""
    z1 = -(L - 1); c.clear(-3, 1, z1, 3, 9, 0); W = ('gray_terracotta', 'dark_oak_log', 'polished_deepslate', 'blackstone', 'dark_oak_planks')[kind]; P_ = ('polished_blackstone', 'stripped_dark_oak_log', 'polished_blackstone_bricks', 'dark_oak_log', 'polished_blackstone')[kind]
    c.fill(-1, 1, z1, 1, 1, 0, 'polished_blackstone'); c.fill(-3, 2, z1, 3, 2, 0, 'polished_blackstone' if kind % 2 else 'blackstone'); c.walls(-3, 3, z1, 3, 6, 0, W)
    for z in range(z1, 1):
        if z in (0, z1) or (z % 4 == 0 if kind != 2 else z % 3 == 0):
            for x in (-3, 3): c.fill(x, 3, z, x, 6, z, P_)
    for x in (-3, 0, 3): c.fill(x, 3, 0, x, 6, 0, P_); c.fill(x, 3, z1, x, 6, z1, P_)
    if kind == 3:
        for z in range(z1 + 1, 0):
            if z % 4:
                for x in (-3, 3): c.fill(x, 4, z, x, 5, z, 'dark_oak_fence'); c.fill(x - (1 if x > 0 else -1), 4, z, x - (1 if x > 0 else -1), 5, z, 'black_wool')
    if kind == 1:
        for x in (-3, 3):
            for z in (-2, z1 + 2): c.set(x, 6, z, 'iron_bars'); c.set(x - (1 if x > 0 else -1), 6, z, 'black_wool')
    R = ('deepslate_tile', 'polished_blackstone_brick', 'cobbled_deepslate', 'deepslate_tile', 'dark_oak')[kind]
    for x in range(-3, 4): c.fill(x, 7, z1, x, 7, 0, slab(R, 'bottom' if abs(x) > 1 else 'top'))
    c.fill(0, 8, z1, 0, 8, 0, S('dark_oak_trapdoor', half='bottom', facing='north'))
    if kind == 4:
        for x in (-3, 3): c.fill(x, 6, z1, x, 6, 0, 'black_wool')
        c.fill(-3, 7, z1, 3, 7, 0, slab('polished_blackstone')); c.fill(-2, 7, z1, 2, 7, 0, 'black_wool')
    # sliding doors in the middle, both sides
    m = -(L // 2)
    for s in (-1, 1):
        x = .5 + s * 3.58
        if ajar and s > 0: continue
        c.block_display(x, 3.05, m + .5, ('dark_oak_planks', 'gray_terracotta', 'polished_blackstone', 'dark_oak_planks', 'black_concrete')[(kind + seed) % 5], (.12, 2.9, 3.0), extra='{view_range:2.f}')
        q = (kind + seed) % 3
        if q == 0:
            for a in (0, 1): bar(c, (x + s * .09, 3.15 + 2.6 * a, m - .9), (x + s * .09, 5.75 - 2.6 * a, m + 1.9), 'polished_blackstone', .06, .16)
        elif q == 1:
            for y in (3.5, 5.2): bar(c, (x + s * .09, y, m - .95), (x + s * .09, y, m + 1.95), 'polished_deepslate', .06, .2)
        else: bar(c, (x + s * .09, 4.4, m - 1.4), (x + s * .09, 4.4, m + 2.4), 'iron_block', .07, .1); c.block_display(x + s * .12, 4.2, m + .5, 'polished_blackstone', (.12, .34, .28))
        bar(c, (x, 6.05, z1 + 1.5), (x, 6.05, -.5), 'polished_blackstone', .08, .1)
    for z in (-2.6, z1 + 3.6): put(c, 'bogie_k', .5, .35, z + .5, keep=True, sky=8)
    # low heaps of sandbags on the roof
    for k, z in enumerate((-2.2, z1 + 3.0)):
        if (seed + k) % 3 != 2: put(c, 'sandbags', .5 + (.6 if k else -.5), 7.6, z, 90 + 180 * k + seed * 17 % 40, .95, keep=True)
    if ajar:
        z = m; c.fill(3, 3, m - 1, 3, 5, m + 1, 'air'); c.fill(-2, 3, z1 + 1, 2, 6, -1, 'air')
        for x in range(-2, 3):
            for zz in range(z1 + 1, 0): c.set(x, 6, zz, 'black_concrete')
        c.fill(-2, 3, m - 3, 2, 5, m - 3, 'black_concrete'); c.fill(-2, 3, m + 3, 2, 5, m + 3, 'black_concrete'); c.fill(-2, 3, m - 2, -2, 5, m + 2, 'black_concrete')
        put(c, 'bundles', .45, 3, m + .5, 90, 1.05, sky=0, block=5)
        c.fill(3, 3, m - 1, 3, 5, m + 1, 'barrier')
        x = .5 + 3.58; c.block_display(x, 3.05, m + .5 - .3, 'dark_oak_planks', (.12, 2.9, 2.72), extra='{view_range:2.f}')
        for a in (0, 1): bar(c, (x + .09, 3.15 + 2.6 * a, m - .98), (x + .09, 5.75 - 2.6 * a, m + 1.5), 'polished_blackstone', .06, .16)
        bar(c, (x, 6.05, z1 + 1.5), (x, 6.05, -.5), 'polished_blackstone', .08, .1)


def night_train(w):
    """From the tunnel to the edge of the beach: engine, seven wagons, engine, six wagons, engine. Not one lamp."""
    z = -171; n = 0; out = []
    def eng(front, north=False, tender=5): c = w.frame(TX, 69, front, 2 if north else 0); engine(c, False, tender, 14 if front < -196 else 3)
    eng(z); z -= 25; kinds = (1, 0, 2, 3, 0, 1, 4, 2, 0, 3, 1, 0, 2); L = 14
    for k in range(7): night_wagon(w.frame(TX, 69, z), L, kinds[k], k, k == 5); out.append(z); z -= L + 1
    eng(z, tender=0); z -= 20
    for k in range(7, 13): night_wagon(w.frame(TX, 69, z), L, kinds[k], k); out.append(z); z -= L + 1
    z -= 23; eng(z, True, 5)
    for a in out: w.set(TX, 70, a + 1, S('iron_chain', axis='z')); w.set(TX, 71, a + 1, slab('polished_blackstone', 'top'))
    return z, out


def north_line(w):
    """Bed, path and jungle edge between the tunnel and the sea."""
    for z in range(-428, -205):
        if -234 <= z <= -204: continue
        for x in range(TX - 14, TX + 15):
            dx = x - TX; h = w.ground(x, z); q = nz(x, z, 4, 7) * 2 - 1; path = 5 <= dx <= 8
            if abs(dx) <= 8: t = 68
            else: e = abs(dx) - 8; t = int(round(min(h, 68 + e * 1.1 + q) if h > 68 else max(h, 68 - e * .9 + .6 * q)))
            top = 'gravel' if path and nz(x, z, 2, 8) > .3 else 'coarse_dirt' if path else LEAFY[int(nz(x, z, 3.3, 9) * 5.99)]
            if abs(dx) == 8 and H(x, z) < .4: top = 'cobblestone' if H(x, z, 1) < .5 else 'mossy_cobblestone'
            if t != h or abs(dx) <= 8: column(w, x, z, t, top)
    bed(w, -428, -235); bed(w, -203, -146); trestle(w, -234, -204, 5, 3); [w.set(TX + 8, 70, z, 'lantern') for z in (-234, -219, -204)]
    # plants on the shoulders: ferns, glowing bushes, white flowers catching the moon
    for z in range(-426, -150):
        if -236 <= z <= -156: continue
        for s in (-1, 1):
            for dx in (9, 10, 11, 12, 13):
                x = TX + s * dx; g = w.ground(x, z); r = H(x, z, 11)
                if not w.is_air(x, g + 1, z) or w.name(x, g, z) not in ('grass_block', 'moss_block', 'podzol', 'coarse_dirt'): continue
                if r < .16: w.set(x, g + 1, z, 'fern')
                elif r < .30: w.set(x, g + 1, z, 'short_grass')
                elif r < .345 and nz(x, z, 7, 12) > .5: w.set(x, g + 1, z, 'firefly_bush')
                elif r < .38: w.tall(x, g + 1, z, 'large_fern')
                elif r < .42 and nz(x, z, 6, 13) > .55: w.set(x, g + 1, z, 'lily_of_the_valley' if r < .4 else 'open_eyeblossom')
                elif r < .5: w.set(x, g + 1, z, S('leaf_litter', segment_amount=1 + int(r * 40) % 4))


def to_the_sea(w):
    """The rails leave the last engine, run down the beach and go on under water."""
    z0, z1 = -429, -488; Y = lambda z: 68 - 8.2 * min(1, max(0, (-431 - z) / 50)) ** 1.0
    for z in range(z1, z0 + 1):
        y = int(round(Y(z) - .01))
        for x in range(TX - 16, TX + 17):
            dx = abs(x - TX); h = w.ground(x, z); r = H(x, z); n_ = nz(x, z, 3.2, 40)
            k = 'sand' if n_ < .45 else 'gravel' if n_ < .62 else 'light_gray_concrete_powder' if n_ < .8 else 'andesite'
            if dx <= 3: t, k = y, GRAVEL[int(r * 7.99)] if r > .2 else 'dead_bubble_coral_block'
            elif dx <= 8: t = min(y, max(h, y - (dx - 3))) if z < -440 else y; k = ('cobblestone' if r < .25 else 'andesite') if dx == 4 and r < .45 else k
            else:
                e = dx - 8; t = int(round(min(h, y + e * .9 + n_)))
                if t == h: continue
                if z > -440: k = LEAFY[int(nz(x, z, 3.3, 9) * 5.99)] if e > 1 else k
            c = w.a[:, z - Z0, x - X0]; g = h
            if t > g: c[g:t] = S('andesite')
            c[t] = S(k); c[t + 1:t + 26] = 0
            if t < 62: c[t + 1:63] = S('water')
            w.height[z - Z0, x - X0] = t
        if z % 2 == 0 and y >= 62: [w.set(TX + dx, y + 1, z, td('dark_oak', 'north')) for dx in range(-2, 3) if H(dx, z, 2) > .06]
    for a, b in ((-429, -432), (-432, -482)):
        ya, yb = Y(a), Y(b)
        for s in (-1.7, 1.7):
            zz = [a + (b - a) * i / 3 for i in range(4)] if b < -440 else [a, b]
            for p, q in zip(zz, zz[1:]): bar(w, (TX + .5 + s, Y(p) + 1.3, p + 1), (TX + .5 + s, Y(q) + 1.3, q + 1), 'waxed_weathered_copper' if q < -455 else 'iron_block', .1, .13, True, 15, vr=4)
    for z in range(-486, -462, 4):                                             # sleepers under water, posts of an old jetty that lead nowhere
        for x in (TX - 6, TX + 6):
            g = w.ground(x, z); n = 64 + int(H(x, z, 3) * 3.4); w.fill(x, g + 1, z, x, n, z, 'stripped_dark_oak_log'); H(x, z, 4) < .4 and w.set(x, n + 1, z, slab('dark_oak'))
    for i, (x, z, n) in enumerate(((TX - 11, -452, 5), (TX + 10, -447, 7), (TX + 14, -456, 4), (TX - 15, -444, 6))):                     # driftwood
        g = w.ground(x, z); ax = 'x' if i % 2 else 'z'; [w.set(x + (k if ax == 'x' else 0), w.ground(x + (k if ax == 'x' else 0), z + (0 if ax == 'x' else k)) + 1, z + (0 if ax == 'x' else k), S('stripped_pale_oak_log', axis=ax)) for k in range(n)]
    w.sound_spot(TX + .5, 64, -470, 'place.sea_grey', 800, 60, 3.)
    F.prop(w, TX + 7.5, w.ground(TX + 7, -448) + 1, -447.5, 'hat_straw', .5, 60)


def walker_hut(w):
    """Hut of the track walker, the only lit window of the night: one room, x -160..-156, z -248..-243, feet at 71."""
    x0, x1, z0, z1 = -161, -155, -249, -242; w.level(x0 - 1, z0 - 2, x1 + 3, z1 + 3, 70, 'coarse_dirt', 'dirt', 20, 4)
    for x in range(x0 - 1, x1 + 4):
        for z in range(z0 - 2, z1 + 4): r = nz(x, z, 3, 14); w.set(x, 70, z, 'packed_mud' if r > .55 else 'coarse_dirt' if r > .35 else 'grass_block')
    w.fill(x0, 70, z0, x1, 70, z1, 'cobblestone'); w.walls(x0, 71, z0, x1, 74, z1, 'acacia_log'); w.walls(x0, 71, z0, x1, 71, z1, 'mossy_cobblestone'); w.fill(x0 + 1, 70, z0 + 1, x1 - 1, 70, z1 - 1, 'spruce_planks')
    for x in (x0, x1):
        for z in (z0, z1): w.fill(x, 71, z, x, 74, z, 'stripped_spruce_log')
    ro = A.roof(w, [(x0 - 2, z0 - 1, x1 + 1, z1 + 1)], 75, 'zinc_rojo', .5, gables='ns', eave=None, ridge=None); A.roof_gables(w, ro, 'n', z0, x0, x1, 75, 'spruce_planks'); A.roof_gables(w, ro, 's', z1, x0, x1, 75, 'spruce_planks')
    w.door(x0, 71, -245, 'east', 'spruce', 'left', True); w.set(x0 - 1, 70, -245, 'stone_bricks'); window(w, x0, 72, -248, 'w', 2, 2, 'glass_pane', 'mangrove', hood=False); window(w, -159, 72, z1, 's', 2, 1, 'glass_pane', 'mangrove'); window(w, x1, 72, -246, 'e', 2, 1, 'glass_pane', 'mangrove')
    for z in (z0 - 1, z1 + 1): w.set(x0 - 2, 71, z, 'cobblestone_wall'); w.fill(x0 - 2, 72, z, x0 - 2, 74, z, 'spruce_fence') if w.is_air(x0 - 2, 74, z) else w.fill(x0 - 2, 72, z, x0 - 2, 73, z, 'spruce_fence')
    for i, x in enumerate((x0 - 3, x0 - 4)): w.set(x, 70 - i, -245, st('cobblestone', 'east')); w.clear(x, 71 - i, -245, x, 75, -245)
    w.set(x0 - 1, 73, -244, S('lantern', hanging=True)); w.set(x0 - 1, 74, -244, S('iron_chain', axis='y')); put(w, 'sign_walker', x0 - .06, 73.35, -244.5, 90, 1.4)
    # inside
    y = 71; F.bed_simple(w, x1 - 1, y, z0 + 1, 'south', 'white', 'brown'); F.rug(w, -159, -246, -158, -244, y, 'wayuu'); F.table(w, -160, y, -248 + 0, 'east', 2, 1, 'spruce'); put(w, 'logbook', -159.55, 72.05, -247.9, 90, .62); w.click(-159.5, 72, -247.8, 'mac_logbook', .9, .6)
    F.chair(w, -159, y, -248 + 1 - 1, 'west', 'hide'); F.oil_lamp(w, -159.5, 72.05, -246.6); F.prop(w, -159.3, 72.05, -247.1, 'coffee_cup', .24, 0)
    w.set(-156, 71, -243, S('blast_furnace', facing='west', lit=True)); w.fill(-156, 72, -243, -156, 74, -243, 'polished_blackstone_wall'); w.fill(-156, 75, -243, -156, 79, -243, 'polished_blackstone_wall'); w.set(-157, 71, -243, 'barrel'); F.prop(w, -156.5, 72.0, -242.5, 'coffee_pot', .38, 30)
    F.shelf(w, -159, 73, -248, 'south', ('bread', 'honey_bottle', 'bowl')); F.field_tools(w, -160, y, -243, 'north', 1); F.prop(w, -155.6 - .3, y, -246.6, 'umbrella_closed', 1., 20, vr=.5)
    F.crucifix(w, -157, 73, -248, 'south', .7); F.prop(w, -157.6, 72.4, -242.35, 'wall_clock', 1.1, 180)
    w.set(-158, 73, -246, S('light', level=9)); F.prop(w, -157.4, 71, -245.5, 'signal_lamp', .45, 100); F._d(w, -157.0, 71, -246.7, 'light_gray_wool', (.42, .1, .5), 25)
    F._d(w, -159.35, 72.05, -246.3 - .1, 'white_wool', (.16, .12, .16), 20); w.sign(-158, 73, -243, ['守则', '看轨 看灯', '不看车'], facing='north', wood='birch')
    w.lectern(-160, 71, -244, 'east', '巡道日志', '巡道工', ['夜，无雨。\n过车：无。', '约二百节。\n灯：无。\n车头三个，\n一个在前，\n一个在后，\n一个在中间。\n\n过了一刻钟。', '报告上级：\n昨夜有车。\n\n上级回：\n昨夜无车。\n\n更正：\n昨夜无车。\n很长。'])
    # yard: dog, beans, woodpile, bench, telegraph tap
    F.prop(w, -161.6, 71, -247.0, 'white_dog', .82, 95)
    for j in range(3): w.set(-154, 71 + j // 2, -248 + j, S('spruce_log', axis='z'))
    w.set(-154, 71, -243, S('water_cauldron', level=3))
    P.put(w, -158.4, 71.5, -247.5, 'rail_walker', yaw=90, sit=True)
    F._d(w, -155.95, 71.0, -244.3, 'spruce_log', (.8, .22, .22), 80); F._d(w, -156.05, 71.2, -244.35, 'spruce_log', (.8, .22, .22), 95); hang(w, -155.1, 73.5, -245.4, 90, 'hat_straw')
    F.prop(w, -159.6, 74.9, -246.6, 'fish_string', .8, 0, hang=True); F._i(w, -158.7, 71.03, -244.4, 'bone', .3, 30, True); w.set(-160, 74, -248, S('light', level=8)); w.set(-156, 74, -248, S('light', level=7))
    F.side_table(w, -157, y, -248, 'south', kind='crate', thing='candlestick'); F.lamp(w, -157, 72, -248, 8) if w.is_air(-157, 72, -248) else None
    lampat(w, -158, 73, -246); F._d(w, -159.93, 72.05, -243.55, 'green_wool', (.09, 1.05, .55)); F._d(w, -159.9, 73.05, -243.55, 'green_wool', (.12, .2, .3)); [F._d(w, -159.6, 71, -243.7 + .28 * k, 'black_wool', (.34, .34, .15), 8 * k) for k in (0, 1)]
    w.block_display(-155.03, 72.95, -247.4, 'white_concrete', (.03, .62, .5), extra='{view_range:.5f}'); w.text(-155.08, 73.28, -247.4, '无 无 无', .62, 90, color='#8a1c22'); w.text(-155.08, 73.05, -247.4, '无 有 无', .62, 90, color='#222222')


def posts(w):
    """Kilometre posts, telegraph line, signals."""
    for z, n, x in ((-34, 0, -175), (150, 3, -164), (322, 8, -163), (466, 12, -163), (-238, 200, -163), (-330, 408, -163), (-418, 3408, -163)):
        g = 68; w.set(x, g + 1, z, 'smooth_quartz'); w.set(x, g + 2, z, 'smooth_quartz'); w.set(x, g + 3, z, slab('smooth_quartz'))
        for yaw, dz in ((0, .52), (180, -.52)): put(w, f'km_{n}', x + .5, g + 1.95, z + .5 + dz, yaw, 1.05, keep=True)
        if n in (200, 408, 3408, 8): (F.prop(w, x + .5, g + 3.5, z + .5, 'signal_lamp', .5, 0), w.set(x, g + 4, z, S('light', level=9)))
    def line(pts, h=8):
        P_ = []
        for x, z, top in pts:
            g = max(w.ground(x, z), 62) if top is None else top
            if top is None:
                w.fill(x, w.ground(x, z) + 1, z, x, g + h, z, 'spruce_fence' if g + h - w.ground(x, z) < 12 else 'spruce_fence'); w.set(x - 1, g + h - 1, z, 'spruce_fence'); w.set(x + 1, g + h - 1, z, 'spruce_fence'); w.set(x - 1, g + h, z, 'white_candle'); w.set(x + 1, g + h, z, 'white_candle')
            P_.append((x, g + h + .4 if top is None else g, z))
        for (xa, ya, za), (xb, yb, zb) in zip(P_, P_[1:]):
            L = math.hypot(xb - xa, zb - za); sag = L * L * .0016 + .25
            for o in (-1, 1):
                p = [(xa + .5 + o + (xb - xa) * t, ya + (yb - ya) * t - 4 * sag * t * (1 - t), za + .5 + (zb - za) * t) for t in (0, .3, .7, 1)]
                for a, b in zip(p, p[1:]): bar(w, a, b, 'black_concrete', .035, .035, True, 15, vr=2.2)
    line([(-182, z, None) for z in range(-428, -236, 24)] + [(-183, -238, None), (-183, -202, None), (-183, -180, None), (-184, -158, None), (-182, -138, None), (-161, -128, None), (-152, -116, None), (-152, -90, None), (-150, -73, None), (-150, -57, None), (-152, -52, 83.4), (-152, -38, 83.4)])
    for z in (-52, -38): w.set(-152, 83, z, 'spruce_fence'); w.set(-153, 83, z, 'spruce_fence'); w.set(-151, 83, z, 'spruce_fence')
    line([(-152, -38, 83.4), (-151, -17, None), (-151, 3, None), (-151, 18, None)] + [(-160, z, None) for z in range(42, 260, 26)])
    signal(w, -176, -140, 68, 0); signal(w, -176, 48, 68, 180, True)


def ribs(w):
    """Charred ribs of the burnt galleon in a plain of yellow-orange flowers, seen from the train: middle (-235, -330), hull 46 long, broadside to the line, bow to the north."""
    cx, cz, R1, R2 = -234, -330, 50, 36
    a_ = math.radians(-78); ca, sa = math.cos(a_), math.sin(a_)
    for x in range(-290, -178):
        for z in range(-372, -288):
            d = math.hypot((x - cx) / R1, (z - cz) / R2) + (nz(x, z, 9, 20) - .5) * .5
            east = x > cx and abs(z - cz) < 24 + (nz(x, z, 8, 21) - .5) * 12                                   # opening towards the line
            if d > 1.12 and not east or x > -184: continue
            h = w.ground(x, z); t = 67.4 + (nz(x, z, 14, 22) - .5) * 4; k = min(1, max(0, (1.12 - d) / .35)) if not east else 1; g = int(round(h * (1 - k) + t * k))
            u, v = (x - cx) * ca + (z - cz) * sa, -(x - cx) * sa + (z - cz) * ca; burnt = abs(u) < 26 and abs(v) < 8 + nz(x, z, 4, 23) * 5
            top = ('coarse_dirt' if nz(x, z, 2, 24) > .55 else 'podzol' if nz(x, z, 3, 25) > .4 else 'grass_block') if burnt else 'grass_block' if nz(x, z, 5, 26) < .8 else 'moss_block'
            column(w, x, z, g, top)
            r = H(x, z, 27); f = nz(x, z, 7, 28); y = g + 1
            if not burnt and r < .9:
                p = 'orange_tulip' if f < .34 else 'dandelion' if f < .48 else 'open_eyeblossom' if f < .6 and r < .5 else 'torchflower' if .6 < f < .68 else 'orange_tulip' if int(r * 40) % 3 else 'dandelion'
                if r > .84: p = 'short_grass'
                if r > .88: w.tall(x, y, z, 'sunflower' if f > .6 or H(x, z, 30) < .2 else 'tall_grass')
                elif r < .14: w.set(x, y, z, S('wildflowers', flower_amount=2 + int(r * 30) % 3, facing='north'))
                else: w.set(x, y, z, p)
            elif burnt and r < .3: w.set(x, y, z, 'open_eyeblossom' if r < .12 else 'fern' if r < .2 else 'short_grass')
    BURN = ('black_concrete', 'polished_blackstone', 'black_concrete', 'dark_oak_wood', 'coal_block', 'black_concrete')
    pt = lambda u, v: (cx + u * ca - v * sa, cz + u * sa + v * ca)
    base = 66.7; P3 = lambda u, y, v: (lambda q: (q[0] + .5, y, q[1] + .5))(pt(u, v))
    def beam(p, q, t, k, t2=None): bar(w, P3(*p), P3(*q), k, t, t2 or t, False, 15, vr=3.4)
    keel = lambda u: base + (max(0, abs(u) - 15) / 9) ** 2 * 3.2                # rises towards both ends
    half = lambda u: 7.6 * max(.06, 1 - (abs(u + 1) / 26.5) ** 2.5); high = lambda u: 11. + 3.2 * (u / 22) ** 2 + (3.6 if u < -14 else 0)
    def rib(u, s, t): an = math.radians(118 * t); return u, keel(u) + high(u) * (1 - math.cos(an)) / (1 - math.cos(math.radians(118))), s * half(u) * math.sin(an)
    us = [-24 + 2 * k for k in range(25)]
    for u0, u1 in zip(us, us[1:]):                                              # keel and keelson
        beam((u0, keel(u0) - .3, 0), (u1, keel(u1) - .3, 0), 1.1, BURN[int(H(u0, 1, 31) * 5.99)]); abs(u0) < 19 and beam((u0, keel(u0) + .6, 0), (u1, keel(u1) + .6, 0), .6, 'black_concrete')
    fr = [-22.5 + 3. * k for k in range(16)]; broken = {(3, 1): .5, (4, 1): .34, (9, -1): .42, (10, -1): .56, (12, 1): .6}; top = {}
    for i, u in enumerate(fr):                                                  # frames like the ribs of a whale: out, up, and a little inwards again
        for s in (-1, 1):
            c_ = broken.get((i, s), .84 + .16 * H(i, s + 3, 33)); top[i, s] = c_; n = max(2, round(7 * c_)); ts = [c_ * k / n for k in range(n + 1)]
            for k, (t0, t1) in enumerate(zip(ts, ts[1:])):
                th = .95 - .45 * t0; beam(rib(u, s, t0), rib(u + (.12 if k == n - 1 else 0), s, t1 + .015), th, 'dark_oak_wood' if k == 0 or H(i * 7 + k, s, 34) < .16 else BURN[int(H(i, k * 3 + s, 35) * 2.99)], th * .8)
    for t, gaps in ((.36, (3, 4)), (.62, (3, 4, 9, 10)), (.86, (0, 3, 4, 5, 9, 10, 12, 13))):    # wales that still hold the frames together
        for i in range(15):
            for s in (-1, 1):
                if min(top[i, s], top[i + 1, s]) > t and not (i in gaps and H(i, s, 36) < .8): p, q = rib(fr[i], s, t), rib(fr[i + 1], s, t); f = lambda m: (m[0], m[1], m[2] + s * .3); beam(f(p), f(q), .3, BURN[int(H(i, s, 37) * 2.99)], .62)
                elif min(top[i, s], top[i + 1, s]) > t and H(i, s, 38) < .5: p, q = rib(fr[i], s, t), rib(fr[i] + 1.7, s, t - .07); beam((p[0], p[1], p[2] + s * .3), (q[0], q[1], q[2] + s * .3), .24, 'black_concrete', .4)
    e = [(24 + 6.2 * t ** 1.6, keel(24) - .2 + 13.4 * t, 0) for t in (0, .2, .4, .6, .8, 1)]                      # stem and what is left of the bowsprit
    for k, (p, q) in enumerate(zip(e, e[1:])): beam(p, q, 1.3 - .1 * k, BURN[k % 3], 1.1)
    beam((25.5, keel(24) + 10.2, .3), (37.5, keel(24) + 14.6, 1.1), .62, 'black_concrete'); beam((37.4, keel(24) + 14.55, 1.1), (39.2, keel(24) + 14.4, 1.9), .4, 'dark_oak_wood')
    e = [(-24 - 3.4 * t, keel(24) - .2 + 14.6 * t, 0) for t in (0, .33, .66, 1)]                                   # sternpost, transom and the frame of the great cabin window
    for k, (p, q) in enumerate(zip(e, e[1:])): beam(p, q, .95, BURN[k % 3], .8)
    for t, r in ((.42, 3.4), (.7, 4.3), (.97, 4.0)):
        p = e[0][0] - 3.4 * t, keel(24) - .2 + 14.6 * t; beam((p[0], p[1], -r), (p[0], p[1] + .15, r), .5, 'black_concrete')
    for s in (-1, 1): beam((-25.2, keel(24) + 5.4, s * 3.2), (-27.1, keel(24) + 13.9, s * 4.1), .5, 'polished_blackstone'); beam((-25.9, keel(24) + 9.8, s * 1.5), (-27.2, keel(24) + 14, s * 1.5), .28, 'black_concrete')
    beam((3, keel(3) + .4, 0), (9.6, keel(3) + 11.6, -2.6), .95, 'dark_oak_wood'); beam((9.6, keel(3) + 11.6, -2.6), (10.6, keel(3) + 13.0, -3.1), .5, 'black_concrete')      # main mast, burnt off and fallen aside
    beam((-10, keel(0) + .4, 0), (-11.2, keel(0) + 7.6, .8), .8, 'black_concrete'); beam((6.5, 67.6, 7.8), (17.2, 68.3, 12.4), .7, 'dark_oak_wood')
    for u, v in [(q, r) for q in range(-18, 19, 2) for r in (-2, 1, 3)]:                                           # the last of the forest it carried
        X, Z = (int(math.floor(q)) for q in pt(u + H(u, v, 40) * 2, v)); g = w.ground(X, Z)
        if w.is_air(X, g + 1, Z) and H(u, v, 41) < .7: w.set(X, g + 1, Z, ('open_eyeblossom', 'fern', 'orange_tulip', 'open_eyeblossom', 'azalea', 'torchflower')[int(H(u, v, 42) * 5.99)])
    for u, v in ((-2, 9), (12, -10), (-15, -9), (18, 8), (6, 10)): X, Z = pt(u, v); g = w.ground(int(X), int(Z)); w.set(int(X), g + 1, int(Z), S('stripped_dark_oak_wood', axis='x')); w.set(int(X) + 1, g + 1, int(Z), S('dark_oak_wood', axis='x'))
    # the mail route goes past: a post with a lantern, a path, a mule's bell on a stake
    A.road(w, [(-184, -322), (-204, -316), (-219, -301), (-242, -296), (-284, -300)], 2, 'senda')
    for x, z in ((-207, -315), (-243, -298)): g = w.ground(x, z); w.fill(x, g + 1, z, x, g + 3, z, 'spruce_fence'); w.set(x, g + 4, z, 'lantern')
    for x, z in ((-222, -324), (-240, -336), (-228, -338), (-246, -326), (-214, -331)): g = w.ground(x, z); w.is_air(x, g + 1, z) and w.set(x, g + 1, z, 'firefly_bush'); w.name(x, g, z)
    w.emit(cx, 70, cz, 'firefly', (18, 2, 12), 0, 2, 12, 70); weed(w, -292, -374, -178, -286)


def weed(w, x0, z0, x1, z1):
    """Take away plants whose soil has been built over."""
    from .connect import _plants, _soil
    v = w._view(x0, 50, z0, x1, 100, z1); P_ = bl.ids_where(lambda n, p: n in _plants)[v]; ok = bl.ids_where(lambda n, p: n in _soil or n in _plants)[v]
    bad = P_.copy(); bad[1:] &= ~ok[:-1]; bad[0] = False; v[bad] = 0; up = np.zeros_like(bad); up[1:] = bad[:-1]; v[up & P_] = 0


# ------------------------------------------------------------------ south: embankment, culverts, causeway, viaduct, halt and lagoon terminus
def south_line(w):
    """Level bed from the station to the lagoon: hedged at grade, then on a bank with culverts, a stone causeway, a trestle."""
    for z in range(16, 332):
        for x in range(TX - 14, TX + 17):
            dx = abs(x - TX); h = w.ground(x, z); q = nz(x, z, 4, 7) * 2 - 1
            if dx <= 6: t = 68
            else: t = int(round(max(h, 68 - (dx - 6) * (1.05 if z < 256 else 1.35) + .7 * q))) if h < 68 else h
            if dx <= 4 or (t == h and dx > 7 and z > 92): continue
            swampy = z > 256; r = H(x, z)
            top = ('grass_block' if nz(x, z, 3, 9) < .62 else 'coarse_dirt' if r < .6 else 'packed_mud') if not swampy else ('mossy_cobblestone' if r < .4 else 'cobblestone' if r < .65 else 'grass_block' if t > 63 else 'mud')
            if dx in (5, 6): top = 'gravel' if r < .5 else 'coarse_dirt' if r < .8 else top
            column(w, x, z, t, top, 'dirt' if not swampy else 'cobblestone')
    bed(w, 16, 331); trestle(w, 332, 470, 5, 0, 7)
    for z in range(16, 330):
        for s in (-1, 1):
            for dx in (7, 8, 9, 10, 11, 12):
                x = TX + s * dx; g = w.ground(x, z); r = H(x, z, 11)
                if not w.is_air(x, g + 1, z) or w.name(x, g, z) not in ('grass_block', 'coarse_dirt') or g < 63: continue
                if r < .22: w.set(x, g + 1, z, 'short_grass')
                elif r < .27: w.set(x, g + 1, z, 'fern')
                elif r < .31 and nz(x, z, 7, 12) > .5: w.set(x, g + 1, z, 'poppy' if r < .29 else 'oxeye_daisy')
                elif r < .335: w.tall(x, g + 1, z, 'tall_grass')
                elif r < .35: w.set(x, g + 1, z, 'bush')
    for z in (118, 176, 226): culvert(w, z)
    for z, x in ((62, -179), (84, -159), (140, -158), (200, -180), (244, -159)): flora.bush(w, x, w.ground(x, z), z, 1.1)
    for z, x, sz in ((36, -157, 1.0), (74, -181, .95), (108, -156, 1.05)): flora.mango(w, x, w.ground(x, z), z, sz) if z == 36 else flora.almond(w, x, w.ground(x, z), z, sz, autumn=.4)
    # sleepers for the gang, left beside the bank
    for j in range(2): w.fill(-163, 69 + j, 100 + j, -163, 69 + j, 104 - j, S('stripped_dark_oak_log', axis='z')); w.fill(-162, 69 + j, 100 + j, -162, 69 + j, 104 - j, S('stripped_dark_oak_log', axis='z')) if j == 0 else None


def culvert(w, z):
    """Brick arch under the bank with a still ditch on both sides."""
    for x in range(TX - 14, TX + 17):
        for dz in range(-1, 2):
            g = w.ground(x, z + dz)
            w.set(x, 62, z + dz, 'mud'); w.set(x, 63, z + dz, 'water')
            for y in range(64, 67): w.set(x, y, z + dz, 'air')
            if w.name(x, 67, z + dz) == 'air' or g <= 66: w.clear(x, 64, z + dz, x, 70, z + dz); w.height[z + dz - Z0, x - X0] = 62
            else: w.set(x, 67, z + dz, 'bricks')
        for dz in (-2, 2):
            for y in range(61, 67):
                if not w.is_air(x, y, z + dz): w.set(x, y, z + dz, 'bricks' if H(x, y, z) < .6 else 'mud_bricks')
            if w.is_air(x, 63, z + dz): w.set(x, 63, z + dz, 'grass_block'); w.height[z + dz - Z0, x - X0] = max(63, w.ground(x, z + dz))
        for dz in range(-2, 3): w.is_air(x, 62, z + dz) and w.set(x, 62, z + dz, 'mud')
        if H(x, z, 5) < .3: w.set(x, 64, z, 'lily_pad') if w.is_air(x, 64, z) else None
    for x, f in ((TX - 9, 'west'), (TX + 9, 'east')):
        for dz in (-1, 1): w.set(x, 66, z + dz, st('brick', 'north' if dz < 0 else 'south', 'top')) if w.is_air(x, 66, z + dz) else None
    for x in (TX - 14, TX + 16):                                              # closed ends, so that the water stays
        for dz in range(-1, 2): w.set(x, 63, z + dz, 'mud'); w.set(x, 64, z + dz, 'air') if w.name(x, 64, z + dz) == 'lily_pad' else None


def deck(w, x0, z0, x1, z1, y=69, wood='spruce'):
    """Plank deck on piles in the lagoon."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): r = H(x // 2, z, 8); w.set(x, y, z, 'dark_oak_planks' if r < .14 else 'oak_planks' if r < .3 else f'{wood}_planks'); w.clear(x, y + 1, z, x, y + 14, z)
    for x in range(x0, x1 + 1, 4):
        for z in range(z0, z1 + 1, 4):
            for y_ in range(w.ground(x, z) + 1, y): w.set(x, y_, z, S('stripped_spruce_log'))
    for x in (x0, x1): w.fill(x, y - 1, z0, x, y - 1, z1, S('stripped_dark_oak_log', axis='z'))
    for z in (z0, z1): w.fill(x0, y - 1, z, x1, y - 1, z, S('stripped_dark_oak_log', axis='x'))


def cottage(w, x0, z0, x1, z1, y, wall_, base, sch_post, roof_, h=4, gables='ns'):
    """Small timber house on a deck, floor block y; returns nothing, openings are cut afterwards."""
    w.fill(x0, y, z0, x1, y, z1, 'spruce_planks'); w.clear(x0, y + 1, z0, x1, y + h + 8, z1); w.walls(x0, y + 1, z0, x1, y + h, z1, wall_); w.walls(x0, y + 1, z0, x1, y + 1, z1, base)
    for x in (x0, x1):
        for z in (z0, z1): w.fill(x, y + 1, z, x, y + h, z, sch_post)
    ro = A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], y + h + 1, roof_, .5, gables=gables, eave='spruce', ridge=None)
    if 'n' in gables: A.roof_gables(w, ro, 'n', z0, x0, x1, y + h + 1, wall_); A.roof_gables(w, ro, 's', z1, x0, x1, y + h + 1, wall_)
    w.fill(x0 + 1, y + h + 1, z0 + 1, x1 - 1, y + h + 1, z1 - 1, 'spruce_planks'); return ro


def halt(w):
    """Swamp halt at z 292..306: planks, a bench, a hut where the lamp is always lit and the frogs keep the timetable."""
    deck(w, -166, 290, -157, 307, 69); w.fill(-166, 69, 290, -166, 69, 307, 'dark_oak_planks')
    for z in range(290, 308): w.set(-157, 70, z, 'spruce_fence')
    for x in range(-165, -157): w.set(x, 70, 290, 'spruce_fence'); w.set(x, 70, 307, 'spruce_fence')
    cottage(w, -163, 296, -158, 303, 69, 'warped_planks', 'dark_prismarine', 'stripped_mangrove_log', 'zinc_rojo'); w.door(-163, 70, 300, 'east', 'mangrove', 'left', True); window(w, -163, 71, 297, 'w', 2, 2, 'glass_pane', 'mangrove'); window(w, -158, 71, 298, 'e', 2, 2, 'glass_pane', 'mangrove'); window(w, -161, 71, 303, 's', 1, 2, 'glass_pane', 'mangrove')
    # one room x -162..-159, z 297..302
    y = 70; beams(w, -162, 297, -159, 302, 73, 'spruce', 2)
    put(w, 'bench3s', -160.5 + .0, y, 297.46, 0) ; P.put(w, -161.1, 70.47, 297.75, 'arab_merchant', yaw=0, sit=True); F.prop(w, -159.8, 70.48, 297.5, 'suitcase', .6, 10); F.table(w, -160, y, 302, 'north', 2, 1, 'oak'); F.prop(w, -159.6, 71.05, 302.4, 'dominoes', .55, 160); F.oil_lamp(w, -158.6 - .3, 71.05, 302.6)
    F.chair(w, -160, y, 301, 'south', 'hide'); F.water_jars(w, -159, y, 299 + 1, 'west'); w.painting(-160, 72, 297, 'south', 'macondo:timetable')
    w.sign(-159, 72, 302, ['下一班', '问青蛙'], facing='west', wood='mangrove', color='yellow'); lampat(w, -161, 72, 300); F.prop(w, -161.6, 70, 301.4, 'umbrella_closed', 1., 40, vr=.5)
    w.set(-162, 70, 302, 'barrel'); F.prop(w, -161.5, 71, 302.5, 'mango_basket', .55, 0); F._i(w, -161.0, 70.02, 299.5, 'paper', .4, 30, True)
    # platform
    put(w, 'sign_halt', -163.06, 73.3, 300.5, 90, 1.5, keep=True); put(w, 'bench3s', -163.65, y, 294.0, 90); lampat(w, -164, 73, 302) if not w.is_air(-164, 74, 302) else None
    for z in (291, 306): A.lamp(w.frame(-165, 69, z, 1), 'aceite', 4)
    F.prop(w, -164.4, 70, 303.4, 'bird_cage_small', .6, 60)
    for x, z in ((-156.5, 294), (-154.8, 299.3), (-155.6, 305)): w.animal(x, 63.1, z, 'frog', float(x * 40 % 360), '{variant:"minecraft:warm"}')
    for x in range(-156, -151):
        for z in range(288, 310): (H(x, z, 9) < .2) and w.name(x, 62, z) == 'water' and w.is_air(x, 63, z) and w.set(x, 63, z, 'lily_pad')
    w.sound_spot(-156, 63, 299, 'place.swamp_frogs', 720, 30, 1.4)


def terminus(w):
    """Lagoon terminus on piles at z 471..507: the line ends at a buffer, the boat to the convent lies at the jetty."""
    deck(w, -186, 471, -152, 507, 68); bed(w, 471, 497, solid=False); 
    for z in range(471, 498):
        for x in range(TX - 5, TX + 6):
            if abs(x - TX) == 5: w.set(x, 68, z, 'dark_oak_planks')
    w.fill(-172, 69, 498, -168, 70, 498, S('stripped_dark_oak_log', axis='x')); w.set(-172, 71, 498, 'red_concrete'); w.set(-168, 71, 498, 'red_concrete'); w.set(-170, 71, 498, 'lantern'); w.fill(-172, 69, 499, -172, 69, 499, 'stripped_dark_oak_log'); w.set(-168, 69, 499, 'stripped_dark_oak_log')
    # raised platform and house on the east side
    for x in range(-164, -152):
        for z in range(474, 501): w.set(x, 69, z, 'spruce_planks' if H(x // 2, z, 8) > .2 else 'oak_planks')
    for z in range(474, 501): w.set(-165, 69, z, 'polished_andesite')
    w.fill(-165, 69, 501, -153, 69, 501, st('spruce', 'north')); w.fill(-165, 69, 473, -153, 69, 473, st('spruce', 'south'))
    cottage(w, -163, 478, -154, 495, 69, 'pale_oak_planks', 'warped_planks', 'stripped_mangrove_log', 'zinc'); w.fill(-162, 70, 487, -155, 73, 487, 'pale_oak_planks'); w.fill(-162, 70, 487, -155, 70, 487, 'warped_planks')
    w.door(-163, 70, 483, 'east', 'warped', 'left', True); w.door(-163, 70, 491, 'east', 'warped', 'left', True); w.door(-158, 70, 487, 'south', 'spruce', 'left', True)
    window(w, -163, 71, 480, 'w', 2, 2); window(w, -163, 71, 485, 'w', 1, 2); window(w, -154, 71, 480, 'e', 2, 2); window(w, -154, 71, 484, 'e', 2, 2); window(w, -154, 71, 490, 'e', 2, 2, open=False); window(w, -160, 71, 495, 's', 2, 2); window(w, -157, 71, 495, 's', 1, 2); window(w, -160, 71, 478, 'n', 2, 2)
    canopy_s(w); terminus_hall(w); terminus_home(w); launch(w)
    put(w, 'sign_end', -163.06, 73.4, 487.5, 90, 1.9, keep=True); put(w, 'sign_boat', -159., 73.55, 495 + 1.08, 0, 1.4, keep=True)
    for z in range(471, 508):
        for x in (-186, -152): (x == -186 or not 499 <= z <= 504) and w.set(x, 69, z, 'spruce_fence')
    for x in range(-185, -152): w.set(x, 69, 507, 'spruce_fence'); x < -176 and w.set(x, 69, 471, 'spruce_fence')
    for x, z, f in ((-184, 474, 1), (-184, 490, 1), (-176, 505, 0), (-155, 505, 0), (-164, 499, 1)): A.lamp(w.frame(x, 68 if x != -164 else 69, z, f), 'aceite' if x != -176 else 'doble', 4 if x != -176 else 6)
    # west deck: nets, barrels, fishermen, herons
    F.barrels(w, -183, 69, 480, 'east', 3, 2); F.crates(w, -184, 69, 494, 2, 2, 2, 'mango'); w.set(-180, 69, 503, 'composter'); F.prop(w, -179.5, 70, 503.5, 'crab', .55, 40)
    for x in (-183, -179): w.fill(x, 69, 498, x, 71, 498, 'spruce_fence')
    bar(w, (-182.5, 71.5, 498.5), (-178.5, 71.5, 498.5), 'spruce_planks', .08, .08); F.prop(w, -181.6, 71.45, 498.5, 'fish_string', 1.0, 0, hang=True); F.prop(w, -179.8, 71.45, 498.5, 'fish_string', 1.0, 10, hang=True)
    F.bench(w, -175, 69, 503, 'south', 3, 'waiting'); P.put(w, -175.1, 69.5, 503.6, 'nun', yaw=0, sit=True)
    for x, z, a in ((-188.5, 486, 80), (-190.5, 493.5, 30), (-148.5, 478.5, 250)): F.prop(w, x, w.ground(int(x), int(z)) + 1 + 1.2, z, 'heron_white' if a != 30 else 'heron_pink', 1.35, a, vr=1.2)
    for x, z in ((-187, 500), (-150, 474), (-150, 490)):
        for y in range(w.ground(x, z) + 1, 66): w.set(x, y, z, 'stripped_spruce_log')
    w.sound_spot(-168, 64, 490, 'place.swamp_frogs', 720, 36, 1.4)
    # racks of nets, an upturned dugout, sacks for the boat, a table with half a game
    for z in (477, 481, 485):
        for x in (-179, -176): w.fill(x, 69, z, x, 70, z, 'spruce_fence')
        bar(w, (-178.6, 71.0, z + .5), (-175.4, 71.0, z + .5), 'spruce_planks', .08, .08); [w.block_display(-177.6 + 1.0 * k, 69.7 + .12 * (k % 2), z + .5, 'cobweb', (.95, 1.25, .5), 10 * k, extra='{view_range:.8f}') for k in range(3)]
    for z in range(488, 495): w.set(-177, 69, z, S('dark_oak_stairs', facing='east', half='top') if z not in (488, 494) else slab('dark_oak', 'bottom')); w.set(-176, 69, z, S('dark_oak_stairs', facing='west', half='top') if z not in (488, 494) else slab('dark_oak', 'bottom'))
    for k, (x, z) in enumerate(((-181.4, 495.6), (-180.6, 496.2), (-181.2, 496.8), (-180.2, 495.3))): F.sack(w, x, 69, z, ('closed', 'coffee', 'rice', 'closed')[k], .9, 40 * k)
    F.table_round(w, -179, 69, 488, 'spruce', None, 14, 14); F.prop(w, -178.5, 69.9, 488.5, 'dominoes', .6, 30); F.chair(w, -180, 69, 488, 'east', 'hide'); F.chair(w, -179, 69, 489, 'north', 'hide'); F.prop(w, -179.5, 69.5, 488.5, 'hat_vueltiao', .45, 40)
    w.entity(-188.4, 63.0, 478.5, '{id:"minecraft:mangrove_boat",Invulnerable:1b}', 20); w.entity(-188.6, 63.0, 482.2, '{id:"minecraft:spruce_boat",Invulnerable:1b}', -12); w.set(-180, 69, 502, 'barrel')
    w.sign(-174, 69, 499, ['终点', '再往前', '要会游'], rot=8, wood='dark_oak', color='yellow'); F.plant(w, -164, 70, 476, 'flowering_azalea_bush', 1.7); F.plant(w, -164, 70, 498, 'fern', 1.7); F.crates(w, -156, 70, 497, 2, 2, 2, 'banana_bunch'); put(w, 'mailbag', -158.6, 70, 498.4, 30); put(w, 'mailbag_b', -159.4, 70, 498.0, 0)


def canopy_s(w):
    A.roof(w, [(-167, 477, -164, 496)], 73, 'zinc', .25, lean='e', base=1, ridge=None)
    for z in range(478, 497, 6): w.fill(-165, 70, z, -165, 73, z, 'mangrove_fence') if w.is_air(-165, 73, z) else w.fill(-165, 70, z, -165, 72, z, 'mangrove_fence')
    for z in (481, 493): w.set(-165, 72, z, S('lantern', hanging=True)); w.set(-165, 73, z, S('iron_chain', axis='y')) if w.is_air(-165, 73, z) else None


def terminus_hall(w):
    """Room: waiting room and boat office, x -162..-155, z 479..486. A map of the great swamp with one line on it, and a nun's umbrella."""
    y = 70; F.tiles(w, -162, 479, -155, 486, 69, 'blue', 'polished_blackstone'); beams(w, -162, 479, -155, 486, 73, 'dark_oak', 2)
    put(w, 'bench3', -160., y, 481.6, 0); F.map_wall(w, -161, 72 - 1, 486, 'north'); F.table(w, -155, y, 483, 'west', 2, 1, 'dark_oak'); F.prop(w, -154.6, 71.05, 483.1, 'compass_box', .5, 90); F.prop(w, -154.5, 71.05, 482.4 + 1.6, 'lottery_tickets', .5, 90); F.oil_lamp(w, -154.4, 71.05, 482.6 + .0)
    F.chair(w, -156, y, 483, 'east', 'cane'); F.prop(w, -161.5, 70, 479.8, 'trunk_stack', 1.2, 200); F.prop(w, -161.7, 70, 485.2, 'umbrella_closed', 1.1, 40, vr=.5); F.plant(w, -155, y, 486, 'palm')
    F.prop(w, -158.7, 70, 482.6, 'suitcase', .7, 30)
    w.sign(-155, 72, 482, ['五点开船', '不等人', '也不等天晴'], facing='west', wood='mangrove', color='yellow'); F.prop(w, -157.4, 72.5, 478 + 1.14, 'wall_clock', 1.2, 0); lampat(w, -158, 72, 482)
    F.rug(w, -157, 480, -156, 481, y, 'straw')
    put(w, 'bench3', -157.6, y, 484.9, 0); F.wall_lamp(w, -162, 71, 482, 'east', 'oil'); w.painting(-158, 72, 479, 'south', 'macondo:lottery_divine_providence')
    for k, (x_, z_, a) in enumerate(((-154.6, 479.6, 0), (-155.3, 479.5, 30), (-154.7, 480.3, 70))): F.sack(w, x_, 70, z_, ('closed', 'coffee', 'closed')[k], .8, a)
    F.prop(w, -161.6, 70, 486.2 - .8, 'crab', .4, 60); F._d(w, -159.2, 70, 480.0, 'hay_block', (.6, .18, .6), 20); F._d(w, -159.2, 70.18, 480.0, 'hay_block', (.5, .14, .5), 50); F.fan(w, -160, 73, 484, False); F.prop(w, -156.9, 70.47, 485.1, 'book_stack', .36, 20); F.prop(w, -158.3, 70.47, 484.6, 'hat_plume', .5, 200)
    w.set(-162, 73, 486, S('light', level=8)); w.set(-155, 73, 479, S('light', level=8))


def terminus_home(w):
    """Room: kitchen and bed of the boat agent, x -162..-155, z 488..494. He mends nets and waits for a passenger to come back."""
    y = 70; beams(w, -162, 488, -155, 494, 73, 'spruce', 2)
    F.bed_simple(w, -155, y, 488, 'south', 'white', 'light_blue', 'spruce'); F.hearth(w, -162, y, 488, 'south')
    F.table(w, -160, y, 493, 'south', 2, 1, 'spruce'); F.prop(w, -159.8, 71.05, 493.4, 'plate_setting', .6, 0); F.prop(w, -158.8, 71.05, 493.5, 'coffee_pot', .35, 40); F.chair(w, -160, y, 492, 'south', 'hide'); F.oil_lamp(w, -159.2, 71.05, 493.7)
    F._d(w, -156.4, 70, 493.4, 'white_wool', (1.2, .35, .9), 20); F._d(w, -156.2, 70.35, 493.4, 'cobweb', (1.0, .4, .8), 40); F.prop(w, -155.6, 70, 492.2, 'crab', .5, 200)
    F.prop(w, -161.5, 72.95, 490.4, 'fish_string', .9, 90, hang=True); F.shelf(w, -155, 72, 493, 'west', ('bowl', 'honey_bottle', 'bread')); P.put(w, -156.9, 70, 492.6, 'worker', yaw=280, hand=False, hat='vueltiao'); lampat(w, -159, 72, 490)
    F.rug(w, -160, 490, -159, 491, y, 'blue', 'stripes'); w.set(-162, 70, 494, 'barrel'); w.set(-155, 70, 494, S('water_cauldron', level=3))
    F.shelf_row(w, -159, 72, 488, 'south', 1, 1, 'spruce', ('bowl', 'honey_bottle', 'potato'), 1.); hang(w, -155.1, 72.9, 489.5, 90, 'hat_straw'); F.pan(w.frame(-162, 0, 488), .5, 72.6, .06, .34); w.painting(-162, 71, 493, 'east', 'macondo:saint_b'); w.set(-162, 73, 488, S('light', level=7)); w.set(-155, 73, 494, S('light', level=8))
    F._i(w, -159.6, 70.02, 491.8, 'cod', .4, 30, True); F.prop(w, -157.4, 70, 490.6, 'chamberpot', .38, 0)


def launch(w):
    """Little steam launch at the east side: x -151..-147, z 496..508, deck at y 63 (water 62), open cabin with bench, boiler, wheel."""
    c = w.frame(-148, 62, 502)
    for z in range(-7, 8):
        hw = 2 if abs(z) < 5 else 1 if abs(z) < 7 else 0
        for x in range(-hw, hw + 1):
            c.set(x, -1, z, 'spruce_planks'); c.set(x, 0, z, 'dark_oak_planks'); edge = abs(x) == hw
            if edge: c.set(x, 1, z, 'pale_oak_planks' if abs(z) < 6 else 'pale_oak_planks')
            else: c.set(x, 0, z, 'spruce_planks')
    for z in (-3, 0, 3):
        for x in (-2, 2): c.fill(x, 2, z, x, 3, z, 'mangrove_fence')
    for z in range(-4, 5): c.fill(-2, 4, z, 2, 4, z, slab('pale_oak' if z % 2 else 'mangrove'))
    c.set(0, 1, -1, 'blast_furnace[facing=south,lit=true]'); c.set(0, 2, -1, 'polished_blackstone'); c.fill(0, 3, -1, 0, 6, -1, 'polished_blackstone_wall'); c.set(0, 7, -1, 'cauldron'); c.set(0, 4, -1, 'polished_blackstone_wall')
    c.set(0, 1, 5, 'barrel'); c.set(-1, 1, 2, slab('spruce')); c.set(1, 1, 2, slab('spruce')); c.set(-1, 1, 1, slab('spruce')); c.set(1, 1, 1, slab('spruce')); c.set(0, 3, 2, S('lantern', hanging=True))
    F.prop(c, 1.5, 1.5, 1.4, 'suitcase', .7, 80); w.emit(-147.5, 70.4, 501.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 9, 60)
    w.fill(-151, 68, 501, -151, 68, 503, 'spruce_planks')                                                      # gangway down
    w.fill(-152, 64, 502, -152, 68, 502, 'spruce_planks')
    for y in range(64, 70): w.set(-151, y, 502, S('ladder', facing='east')) if y < 69 else None
    w.fill(-151, 68, 501, -151, 68, 501, 'air'); w.fill(-151, 68, 503, -151, 68, 503, 'air'); w.set(-152, 69, 502, 'air')


# ------------------------------------------------------------------ all together
def build(w):
    w.tag = 'railway'; Q.build(); RP.build()
    w.set_biome(-300, -432, -130, -142, 'macondo:night_jungle')
    hill(w); north_line(w); tunnel(w); bed(w, -150, 40); south_line(w); terminus(w); rails(w, -429, 497)
    station(w); square(w); crossing(w); siding(w); yellow_train(w); cabin(w); water_and_coal(w); goods_shed(w)
    banana_wagon(w.frame(TX, 69, -1)); banana_wagon(w.frame(TX, 69, 14)); wash_house(w); yard(w); west_yard(w)
    walker_hut(w); night_train(w); to_the_sea(w); ribs(w); halt(w); posts(w); edge(w); bollards(w); lane(w); roof_life(w); morning(w); count(w); fallen(w); last_stop(w); weed(w, -187, 90, -150, 332)
    w.mark('station', -151.5, 69, -23.5, yaw=98, title='车站', line='星期三上午十一点有一班。别的班次，没有人见过。')
    w.mark('night_train', -162.5, 69, -199.5, yaw=158, title='没有灯的火车', line='近二百节车厢。看见的人都说没看见。')
    P.put(w, -163.3, 69, -352.6, 'jose_arcadio_segundo', yaw=0, hat=False)
    contents(w); noises(w); finish(w)


def finish(w):
    """Painted walls and ceilings, last of all, so that every window and door is already where it stays."""
    for n, box, f in (('hall', (-161, 70, -45, -153, 74, -39), V.hall), ('ticket', (-161, 70, -51, -156, 74, -47), V.ticket), ('stairs', (-154, 70, -51, -153, 79, -46), V.stairs),
                      ('first', (-160, 70, -59, -154, 74, -53), V.first), ('tele', (-160, 70, -66, -154, 74, -61), V.telegraph), ('lug', (-160, 70, -74, -154, 74, -68), V.luggage), ('lamp', (-160, 70, -80, -154, 74, -76), V.lamps),
                      ('living', (-161, 76, -44, -153, 79, -39), V.living), ('bed', (-161, 76, -51, -156, 79, -46), V.bedroom), ('office', (-185, 70, 5, -177, 74, 10), V.office), ('cabin', (-181, 74, -37, -178, 77, -34), V.cabin),
                      ('halt', (-162, 70, 297, -159, 73, 302), V.halt), ('boats', (-162, 70, 479, -155, 73, 486), V.boats), ('agent', (-162, 70, 488, -155, 73, 494), V.agent), ('hut', (-160, 71, -248, -156, 74, -243), V.hut),
                      ('kitchen', (-158, 69, 9, -154, 73, 14), V.kitchen), ('laundry', (-164, 69, 9, -160, 73, 14), V.laundry),
                      ('mail', (-172, 72, -71, -168, 75, -62), V.c_mail), ('third', (-172, 72, -87, -168, 76, -77), V.c_third), ('dining', (-172, 72, -100, -168, 76, -95), V.c_dining), ('galley', (-172, 72, -104, -168, 76, -102), V.c_galley),
                      ('coach1', (-172, 72, -117, -168, 76, -112), V.c_first), ('ladies', (-172, 72, -122, -168, 76, -119), V.c_first), ('brown', (-182, 72, -67, -178, 76, -63), V.c_brown), ('brownbed', (-182, 72, -72, -178, 76, -69), V.c_brownbed)): V.dress(w, n, box, f)
    V.dress(w, 'depot', (-185, 70, -12, -177, 74, 3), V.depot, 's'); V.ceiling(w, 'mail', (TX - 2, -71, TX + 2, -62), 76, V.slats); V.ceiling(w, 'stairs', (-154, -51, -153, -45), 80, V.planked); V.ceiling(w, 'living', (-161, -44, -153, -39), 80, V.planked); V.ceiling(w, 'bed', (-161, -51, -156, -46), 80, V.planked)
    for n, z0, z1, f in (('third', -87, -77, V.slats), ('coach1', -117, -112, V.goldtin), ('ladies', -122, -119, V.goldtin), ('dining', -100, -95, V.tin)): V.ceiling(w, n, (TX - 1, z0, TX + 1, z1), 77, f)


def named(slot, item, n, name): return '{Slot:%db,id:"minecraft:%s",count:%d,components:{"minecraft:custom_name":"%s"}}' % (slot, item, n, name)


def contents(w):
    """Chests and barrels that answer when opened."""
    def fill(x, y, z, *items):
        n = w.name(x, y, z); assert n in ('barrel', 'chest', 'trapped_chest', 'smoker', 'furnace', 'blast_furnace'), (x, y, z, n)
        w.w.be[(x, y, z)] = dict(w.w.be.get((x, y, z), {}), Items=[F.nbt.snbt(i) for i in items])
    fill(-161, 70, -47, named(2, 'paper', 64, '往海边 单程票'), named(4, 'paper', 1, '往海边 返程票（样张）'), named(13, 'gold_nugget', 7, '找零'), named(22, 'clock', 1, '站钟 停在十一点'))
    fill(-160, 70, -74, named(0, 'leather_boots', 1, '左脚'), named(1, 'leather_boots', 1, '左脚'), named(2, 'leather_boots', 1, '左脚'), named(12, 'spyglass', 1, '一只镜片'), named(20, 'paper', 1, '认领登记簿 空白'))
    fill(-160, 70, -76, named(3, 'charcoal', 32, '灯芯'), named(11, 'red_dye', 5, '红玻璃'), named(14, 'lime_dye', 5, '绿玻璃')); fill(-154, 70, -80, named(4, 'honey_bottle', 6, '煤油'), named(13, 'shears', 1, '剪灯花用'))
    fill(-161, 76, -46, named(4, 'leather_chestplate', 1, '制服 备用'), named(12, 'white_wool', 9, '棉花 塞耳朵'), named(14, 'writable_book', 1, '辞职信 写了三年'))
    fill(-182 + 2, 70, 6, named(1, 'porkchop', 3, '工资')) if w.name(-180, 70, 6) == 'barrel' else None
    fill(-153, 76, -41, named(4, 'bread', 5, '面包'), named(13, 'honey_bottle', 2, '甘蔗酒'), named(22, 'cooked_chicken', 1, '昨天的鸡'))
    fill(-157, 71, -243, named(3, 'potato', 9, '土豆'), named(4, 'coal', 20, '煤'), named(13, 'writable_book', 1, '去年的日志：无车'))
    fill(-154, 69, 13, named(4, 'white_dye', 12, '肥皂'), named(13, 'white_wool', 3, '洗不出来的'))
    fill(-151, 69, 6, named(4, 'wheat', 16, '面粉'), named(13, 'cooked_cod', 3, '炸糕 昨天的'))
    fill(-162, 70, 302, named(4, 'stick', 28, '多米诺骨牌'), named(13, 'glass_bottle', 2, '空的')); fill(-162, 70, 494, named(3, 'cod', 6, '鱼'), named(12, 'string', 20, '补网线'), named(14, 'paper', 1, '欠条：修道院'))
    c = w.frame(TX, 69, -92); X, Y, Z = c.pt(-2, 3, -15 + 2 + 1 - 0); [fill(X, Y, q, named(4, 'honey_bottle', 3, '香槟'), named(13, 'sugar', 9, '糖')) for q in range(Z - 3, Z + 4) if w.name(X, Y, q) == 'barrel']


def noises(w):
    w.sound_spot(TX + .5, 78, -38, 'event.train_whistle', 4800, 70, 4.); w.sound_spot(-182.5, 71, 6, 'event.typewriter', 700, 12, .8); w.sound_spot(-156.5, 71, -65, 'event.typewriter', 900, 9, .6); w.sound_spot(-156.5, 70, 13.5, 'event.fire_wood', 400, 9, .8)
    w.sound_spot(-157, 73, -42, 'event.fan_hum', 320, 8, .5); w.sound_spot(-184, 70, -100, 'place.crickets_dusk', 600, 26, 1.); w.sound_spot(-156, 71, -247, 'event.fire_wood', 400, 8, .7); w.sound_spot(TX, 62, -217, 'place.river', 600, 22, 1.2)
    w.emit(-155.5, 80.6, -242.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 14, 60); w.emit(-180.5, 82.4, -33.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 16, 60); w.emit(-179.5, 77.6, -45.5, 'dripping_water', (2., .1, 2.), 0, 1, 12, 30)
    w.emit(-170, 71, -330, 'firefly', (12, 2, 60), 0, 2, 10, 90); w.emit(-168, 72, -80, 'cherry_leaves', (3, .5, 24), 0, 1, 24, 50)
