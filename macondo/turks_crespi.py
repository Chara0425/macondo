"""Pietro Crespi's music and toy shop, x -5..16, z -91..-67: the night of the second of November, every lamp lit, every clock at 2:11."""
import math

from . import arch as A, furn as F
from .blocks import S
from .turks_kit import *

MARBLE, ROSE, DARK = 'smooth_quartz', 'pink_terracotta', 'dark_oak'
Y1, Y2 = 71, 77                           # first air layer of the two floors
GEM = ('compass', 'clock', 'gold_ingot', 'amethyst_shard', 'painting', 'bell', 'name_tag')


def build(w):
    shell(w); hall(w); office(w); clocks(w); toys(w); instruments(w); packing(w); gallery(w); bedroom(w); dining(w); workshop(w); bruno(w); tower(w); doors(w); outside(w)


def shell(w):
    w.fill(-5, 70, -91, 16, 81, -67, MARBLE)
    fW, fS = w.frame(-5, 69, -91, 1), w.frame(-5, 69, -67, 0)
    for f, n in ((fW, 20), (fS, 21)):
        A.wall(f, 0, 0, n, 0, 1, 12, 'cal', 'rosa', .08, 's', plinth=0); f.fill(0, 1, 0, n, 1, 0, 'polished_blackstone'); f.fill(0, 2, 0, n, 2, 0, 'dark_prismarine')
        f.fill(0, 7, 0, n, 7, 0, MARBLE); f.fill(0, 7, 1, n, 7, 1, S('smooth_quartz_stairs', facing='north', half='top')); f.fill(0, 12, 0, n, 12, 0, MARBLE); f.fill(0, 12, 1, n, 12, 1, S('smooth_quartz_stairs', facing='north', half='top'))
    for z in (-91, -83): fW.fill(z + 91, 3, 1, z + 91, 11, 1, MARBLE)
    A.wall(w, 16, -91, 16, -67, 70, 12, 'cal', 'rosa', .2, 'e'); w.fill(-5, 82, -91, 16, 82, -67, 'polished_granite'); A.floor(w, -4, -90, 15, -68, 82, 'azotea'); w.walls(-4, 82, -90, 15, 82, -68, 'smooth_quartz'); w.walls(-2, 82, -88, 13, 82, -70, 'dark_prismarine')
    A.parapet(w, -5, -91, 16, -67, 83, 'rosa', 'balustrade', 5, True, 'swe')


def hall(w):
    fl = lambda x, z, X, Z: 'dark_prismarine' if min(x, z, X, Z) == 0 else 'smooth_quartz' if (x + z) % 2 else ('pink_terracotta' if (x // 2 + z // 2) % 2 else 'polished_diorite')
    r = room(w, -3, -82, 8, -69, Y1, 5, ROSE, 'dark_oak_planks', 'stripped_dark_oak_log', 'chiseled_quartz_block', fl, 'smooth_quartz')
    w.fill(-3, 71, -71, -1, 75, -69, MARBLE)                                         # foot of the tower
    # floor under the great clock
    for x in range(0, 6):
        for z in range(-78, -73): w.set(x, 70, z, 'dark_prismarine' if x in (0, 5) or z in (-78, -74) else 'calcite')
    # upper floor, then the well in the middle and over the stair
    room(w, -3, -82, 8, -69, Y2, 4, ROSE, 'dark_oak_planks', None, 'chiseled_quartz_block', framed('spruce_planks', 'dark_oak_planks', 'stripped_mangrove_log'), 'smooth_quartz')
    w.fill(-3, 77, -71, -1, 81, -69, MARBLE)
    w.fill(-3, 76, -82, 8, 76, -69, 'dark_oak_planks'); w.fill(-3, 76, -82, 8, 76, -69, 'dark_oak_planks')
    for x in range(-3, 9):
        for z in range(-82, -68):
            if not (0 <= x <= 5 and -78 <= z <= -74): w.set(x, 76, z, 'spruce_planks' if (x in (-3, 8) or z in (-82, -69)) else 'birch_planks' if (x + z) % 2 else 'oak_planks')
    for x in range(-1, 7): w.set(x, 76, -79, 'stripped_dark_oak_log[axis=x]'); w.set(x, 76, -73, 'stripped_dark_oak_log[axis=x]')
    for z in range(-79, -72): w.set(-1, 76, z, 'stripped_dark_oak_log[axis=z]'); w.set(6, 76, z, 'stripped_dark_oak_log[axis=z]')
    w.clear(0, 75, -78, 5, 81, -74)
    for x in (-1, 6):
        for z in (-79, -73):
            w.fill(x, 71, z, x, 80, z, 'quartz_pillar'); w.set(x, 71, z, 'dark_prismarine'); w.set(x, 76, z, 'stripped_dark_oak_log'); w.set(x, 77, z, 'dark_prismarine')
            for d, (dx, dz) in VEC.items():
                if w.is_air(x + dx, 75, z + dz): w.set(x + dx, 75, z + dz, S('smooth_quartz_stairs', facing=OPP[d], half='top'))
                if w.is_air(x + dx, 80, z + dz): w.set(x + dx, 80, z + dz, S('smooth_quartz_stairs', facing=OPP[d], half='top'))
    w.fill(0, 77, -79, 5, 77, -79, 'dark_oak_fence'); w.fill(0, 77, -73, 5, 77, -73, 'dark_oak_fence'); w.fill(-1, 77, -78, -1, 77, -74, 'dark_oak_fence'); w.fill(6, 77, -78, 6, 77, -74, 'dark_oak_fence')
    # stair along the north wall
    steps(w, 8, 71, -81, 'west', 6, 'dark_oak_stairs', 2, 'dark_oak_planks', 4); w.set(8, 71, -80, S('dark_oak_slab'))          # half a step before it: one comes from the side
    # glass lantern on the roof
    for i, y in enumerate((82, 83, 84)):
        a = i; w.clear(0 + a, y, -78 + a, 5 - a, y, -74 - a); w.walls(-1 + a, y, -79 + a, 6 - a, y, -73 - a, 'waxed_oxidized_cut_copper' if i == 0 else 'white_stained_glass')
        for X in (-1 + a, 6 - a):
            for Z in (-79 + a, -73 - a): w.set(X, y, Z, 'waxed_oxidized_cut_copper')
    w.fill(2, 85, -76, 3, 85, -76, 'white_stained_glass'); w.set(2, 86, -76, 'lightning_rod')
    # the great clock on its podium
    w.fill(1, 71, -77, 4, 71, -75, 'smooth_quartz_slab'); w.fill(2, 71, -76, 3, 71, -76, MARBLE)
    P(w, 3, 72, -75.5, 'campanile', 0, 2.45); solid(w, (2, 72, -76), (3, 72, -76), (2, 73, -76), (3, 73, -76))
    for x, z in ((1, -77), (4, -77), (1, -75), (4, -75)): w.set(x, 72, z, 'air'); P(w, x + .5, 71.5, z + .5, 'vase_red' if (x + z) % 2 else 'vase_mixed', 0, .6)
    # carpets, cabinets, counters
    P(w, -1.5, 71, -76, 'rug_a', 90, .9); P(w, 3, 71, -70.2, 'rug_e', 90, 1.); P(w, 7.6, 71, -76, 'rug_b', 90, .6)
    for x, z, n, yw in ((-3 + .5, -78 + .5, 'vitrine_boxes', 270), (-3 + .5, -75 + .5, 'vitrine_powder', 270), (4.5, -69 + .5, 'vitrine_powder', 180), (8.5, -79 + .5, 'vitrine_scent', 90)):
        P(w, x, 71, z, n, yw); solid(w, (math.floor(x), 71, math.floor(z)), (math.floor(x), 72, math.floor(z)))
    F.counter(w, 7, 71, -74, 'west', w=3, wood=DARK, glass=(0,))
    P(w, 7.45, 72.05, -74.6, 'register', 90); P(w, 7.45, 72.05, -72.6, 'music_box', 90); P(w, 7.3, 72.05, -73.6, 'ledger', 90)
    P(w, 1.1, 71, -81.55, 'pianola'); F.chair(w, 1, 71, -80, 'north', 'stool')
    P(w, 2.1, 71, -80.9, 'music_stand', 200)
    # small tables with everything open and playing
    for x, z, n, yw in ((-.4, -80.4, 'music_box', 200), (-1.6, -72.4, 'clock_dancing', 230), (6.6, -70.4, 'powder', 160), (.4, -69.6, 'toy_ballerina', 180), (-2.4, -80.6, 'toy_ballerina', 320)):
        P(w, x, 71, z, 'tabouret'); P(w, x, 71.55, z, n, yw)
    # lamps: all of them
    for x, z in ((-1.5, -80.3), (7.3, -78.5), (7.6, -70.5), (2.8, -70.6)): lamp(w, x, 76, z, 'chandelier', .95, 15)
    for x, z, k in ((-2.4, -73.2, 'lamp_amber'), (-1.5, -76, 'lamp_red'), (6.9, -73.6, 'lamp_blue')): lamp(w, x, 76, z, k, .7)
    for z in (-79.5, -72.9): P(w, 9, 73, z, 'sconce', 90, on='wall'); lit(w, 8, 73, math.floor(z), 12)
    # shop windows: what the street sees
    fW, fS = w.frame(-5, 69, -91, 1), w.frame(-5, 69, -67, 0)
    showwin(fW, 10, 3); showwin(fW, 17, 3); showwin(fS, 6, 3); showwin(fS, 10, 3)
    P(w, -3.5, 71.5, -79.5, 'horse', 180, .55); P(w, -3.4, 71.5, -80.7, 'toy_monkey_drum', 90); P(w, -3.5, 71.5, -78.4, 'clown', 90)
    P(w, -3.5, 71.5, -73.5, 'carousel', 90, .75); P(w, -3.4, 71.5, -72.4, 'bear_clock', 90)
    P(w, 2.5, 71.5, -67.6, 'campanile', 0, .75); P(w, 1.5, 71.5, -67.5, 'music_box', 0); P(w, 3.6, 71.5, -67.5, 'toy_ballerina', 0)
    P(w, 6.5, 71.5, -67.5, 'mantel', 0, .6); P(w, 5.5, 71.5, -67.5, 'powder', 0); P(w, 7.5, 71.5, -67.5, 'clown', 0)
    for x, z in ((-4, -80), (-4, -73), (2, -68), (6, -68)): lit(w, x, 74, z, 13)
    A.door(fW.frame(14, 2, 0), 2, 4, 'rosa', 'arch', 'stairs', False, True, 'mangrove', 'yellow_stained_glass_pane'); fW.clear(14, 2, -1, 15, 5, -1); fW.fill(14, 1, -1, 15, 1, 0, MARBLE)


def doors(w):
    """Cut last, when every room has its paint."""
    idoor(w, 9, 71, -77, 'east', DARK, True, w=2, over='yellow_stained_glass')
    idoor(w, 9, 71, -71, 'east', DARK, True, over='yellow_stained_glass')
    gap(w, -2, -83, -1, -83, 71, 3, 'dark_oak_planks'); w.set(-2, 73, -83, S('dark_oak_stairs', facing='west', half='top')); w.set(-1, 73, -83, S('dark_oak_stairs', facing='east', half='top'))
    idoor(w, 4, 71, -86, 'east', DARK, True, over='light_blue_stained_glass'); idoor(w, 10, 71, -86, 'east', 'spruce', False)
    idoor(w, 9, 77, -79, 'east', DARK, True); idoor(w, 9, 77, -71, 'east', DARK, True); idoor(w, -2, 77, -83, 'north', DARK, True); idoor(w, 5, 77, -88, 'east', 'spruce', True)


def office(w):
    """The back desk: the chair, the basin, white flowers. Nothing else happened here."""
    r = room(w, 10, -82, 14, -75, Y1, 5, 'green_terracotta', 'dark_oak_planks', 'stripped_dark_oak_log', 'yellow_terracotta', framed('dark_oak_planks', 'spruce_planks'), 'dark_oak_planks', 'spruce', 3)
    P(w, 12.4, 71, -78, 'rug_e', 0, .95)
    F.desk(w, 12, 71, -77, 'east', DARK, items=())
    P(w, 14.05, 71, -76.9, 'bentwood_chair', 112, .74)                                    # pushed back, turned away
    P(w, 12.45, 72.02, -76.5, 'basin', 270, .62); P(w, 12.45, 72.02, -77.65, 'letters', 250, .36); P(w, 12.6, 72.02, -75.6, 'oil_lamp'); lit(w, 12, 73, -76, 14)
    P(w, 12.3, 71, -74.75 - .75, 'vase_white', 0, .75)
    for x, z in ((11.6, -76.9), (11.9, -75.7), (13.3, -77.4), (11.2, -77.7)): F._d(w, x, 71.04, z, 'white_wool', (.09, .01, .07), 30 * x)
    P(w, 14.98, 72.7, -76.5, 'sunburst', 90, .75, on='wall')
    F.safe(w, 14, 71, -81, 'west'); P(w, 14.5, 72.25, -80.5, 'mantel', 90, .45)
    shelves(w, -79, -78, 73, 14, 'west', ('book', 'paper', 'written_book', 'writable_book', 'map'), DARK, 2)
    P(w, 10.02, 71, -80.4, 'hang_c', 270, .8, on='wall'); F.hat_stand(w, 10, 71, -82); P(w, 11.6, 71, -81.4, 'vitrine_clocks', 0); solid(w, (11, 71, -82), (11, 72, -82))
    sign(w, 13, 73, -82, 'south', ['外出', '不必等'], DARK, 'yellow')
    w.painting(12, 73, -75, 'north', 'macondo:flat_earth_orange')
    for z in (-81, -80): w.set(12, 75, z, 'air')
    lamp(w, 12.5, 76, -80.2, 'lamp_green', .7, 12)
    w.click(12.5, 71.9, -76.5, 'mac_crespi_desk', 1.2, .9)


def clocks(w):
    """The clock room: two hundred tongues, one word."""
    r = room(w, 10, -73, 14, -69, Y1, 5, 'purple_terracotta', 'dark_oak_planks', 'stripped_dark_oak_log', 'yellow_terracotta', 'tiles:check', 'dark_oak_planks', 'dark_oak', 2)
    fS = w.frame(-5, 69, -67, 0); showwin(fS, 16, 3)
    for x, n in ((11.5, 'campanile'), (12.5, 'bear_clock'), (13.4, 'mantel')): P(w, x, 71.5, -67.5, n, 0, .6 if n == 'campanile' else None)
    lit(w, 12, 74, -68, 14)
    for x, y, n in ((10.6, 73, 'wall_clock'), (11.5, 72.8, 'cuckoo'), (12.5, 73.9, 'dial'), (12.4, 72.3, 'sunburst'), (13.5, 73.2, 'wall_clock'), (14.5, 72.9, 'cuckoo'), (11.4, 74.4, 'dial'), (13.4, 74.7, 'dial')):
        P(w, x, y, -72.98, n, 0, (.42 if y > 74 else None), on='wall')
    for z, y, n in ((-71.6, 73, 'wall_clock'), (-70.6, 72.6, 'cuckoo'), (-70.5, 74.2, 'sunburst'), (-69.4, 73, 'wall_clock'), (-72.5, 72.5, 'dial')): P(w, 14.98, y, z, n, 90, .5 if n in ('sunburst', 'dial') else None, on='wall')
    for z, y, n in ((-72.5, 73, 'cuckoo'), (-69.5, 73, 'wall_clock'), (-69.5, 72, 'dial'), (-72.6, 74.6, 'dial')): P(w, 10.02, y, z, n, 270, .42 if n == 'dial' else None, on='wall')
    P(w, 10.5, 71, -72.6, 'longcase', 0); P(w, 13.6, 71, -72.6, 'longcase', 0); P(w, 14.6, 71, -72.0, 'longcase', 90, .92); solid(w, (10, 71, -73), (13, 71, -73), (14, 71, -72))
    P(w, 12.4, 71, -70.7, 'tabouret', 0, 1.); P(w, 12.4, 71.7, -70.7, 'mantel', 200, .5)
    P(w, 13.2, 71, -69.6, 'bentwood_chair', 130); F._i(w, 12.05, 71.72, -70.4, 'iron_nugget', .2, 20, True)
    lamp(w, 12.4, 76, -70.8, 'chandelier', .8, 15)
    sign(w, 10, 72, -70, 'east', ['两点十一分', '全店统一', '概不对时'], DARK, 'yellow')


def toys(w):
    """The toy room, seen from the street through the biggest window: the bear on the rope."""
    bl_ = lambda x, z, X, Z: 'red_terracotta' if min(x, z, X, Z) == 0 else 'yellow_terracotta' if (x + z) % 2 else 'light_blue_terracotta'
    r = room(w, -3, -90, 3, -84, Y1, 5, 'light_blue_terracotta', 'mangrove_planks', None, 'white_terracotta', bl_, 'cherry_planks', 'birch', 3)
    fW = w.frame(-5, 69, -91, 1); showwin(fW, 2, 5, fan='light_blue_stained_glass_pane')
    P(w, -3.45, 71.5, -86.5, 'tightrope', 90, 1.); lit(w, -4, 74, -87, 15); lit(w, -4, 74, -85, 13)
    for z, n in ((-88.6, 'toy_monkey_drum'), (-87.6, 'horse'), (-86.4, 'clown'), (-85.3, 'toy_ballerina'), (-84.6 - .2, 'bear_clock')): P(w, -3.6, 71.5, z, n, 90 if n != 'horse' else 90, .42 if n == 'horse' else None)
    P(w, .5, 71, -87, 'rug_c', 90, 1.); P(w, .6, 71, -87, 'tabouret', 0, 1.2); P(w, .6, 71.82, -87, 'carousel', 20, .95); solid(w, (0, 71, -87))
    # shelves: north wall, three high
    things = ('compass', 'red_dye', 'brush', 'spyglass', 'bell', 'slime_ball', 'rabbit_foot', 'painting', 'bundle', 'lead', 'snowball', 'fire_charge')
    for j, y in enumerate((72, 74)): shelves(w, -2, 3, y, -90, 'south', things, 'cherry', 1, fill=.7)
    for x, n in ((-1.6, 'clown'), (-.4, 'toy_monkey_drum'), (.8, 'horse'), (2.2, 'toy_ballerina'), (3.3, 'clown')): P(w, x, 73, -89.7, n, 0, .38)
    for x, n in ((-1.4, 'trapeze'), (.6, 'bear_clock'), (1.8, 'crate_toys'), (3.1, 'trapeze')): P(w, x, 71, -89.6, n, 0, .55 if n != 'bear_clock' else .55)
    P(w, 3.98, 73, -87.2, 'puppets', 90, 1., on='wall'); P(w, 3.5, 71, -88.2, 'horse', 90, 1.05); P(w, 3.3, 71, -86.3, 'trapeze', 90, .85)
    P(w, -2.4, 71, -84.6, 'clown', 200, .9); P(w, 2.8, 71, -84.5, 'crate_toys', 180)
    P(w, 1.6, 75.4, -85.6, 'aeroplane_toy', 130, .45, on='ceiling'); P(w, -.8, 75.2, -88.6, 'aeroplane_toy', 20, .35, on='ceiling')
    for i, (x, z, c) in enumerate(((-1.2, -85.4, 'red_wool'), (-1.6, -85.9, 'yellow_wool'), (-.9, -85.95, 'light_blue_wool'))): F._d(w, x, 71, z, c, .3, 20 * i)
    F._d(w, -1.25, 71.3, -85.7, 'lime_wool', .3, 40)
    F.chair(w, 2, 71, -86, 'west', 'stair', 'cherry')
    lamp(w, .6, 76, -87, 'lamp_star', 1., 15); lamp(w, -2.2, 76, -84.9, 'lamp_red', .6); lamp(w, 3, 76, -89.2, 'lamp_blue', .6)
    sign(w, 3, 73, -85, 'west', ['走钢丝的熊', '今天也没掉'], 'cherry', 'red', False)


def instruments(w):
    r = room(w, 5, -90, 9, -84, Y1, 5, 'red_terracotta', 'dark_oak_planks', 'stripped_dark_oak_log', 'yellow_terracotta', framed('stripped_spruce_wood', 'dark_oak_planks'), 'dark_oak_planks', 'spruce', 3)
    P(w, 7.4, 71, -87, 'rug_d', 0, .95)
    F.clavichord(w, 6, 71, -90, 'south'); F.chair(w, 6, 71, -89, 'north', 'velvet', seat='green')
    P(w, 8.9, 71, -89.4, 'cello', 330, .95); P(w, 9.4, 71, -88.1, 'cello', 290, .8)
    for x, n in ((5.6, 'violin'), (6.4, 'mandolin'), (7.3, 'violin'), (8.2, 'mandolin')): P(w, x, 73.1, -89.98, n, 0, on='wall')
    for z, n in ((-88.6, 'violin'), (-87.8, 'violin'), (-87, 'violin')): P(w, 9.98, 73.4, z, n, 90, on='wall')
    F.table(w, 7, 71, -84, 'south', 3, 1, DARK); P(w, 7.2, 72.05, -83.5, 'zither', 180); P(w, 6, 72.05, -83.4, 'piano_roll', 160); P(w, 8.4, 72.05, -83.6, 'accordion', 200)
    P(w, 7.5, 71, -86.6, 'music_stand', 160); P(w, 8.5, 71, -86, 'bentwood_chair', 340)
    shelves(w, -88, -87, 72, 5, 'east', ('paper', 'book', 'paper', 'writable_book', 'paper'), DARK, 2)
    w.painting(8, 74, -84, 'north', 'minecraft:plant')
    lamp(w, 7.5, 76, -86.8, 'chandelier', .85, 15); lit(w, 5, 74, -89, 9)
    sign(w, 5, 73, -84, 'east', ['齐特琴', '夜里请轻声'], DARK, 'yellow')


def packing(w):
    r = room(w, 11, -90, 14, -84, Y1, 5, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 2)
    F.crates(w, 11, 71, -90, w=2, d=2, h=2, chance=0); P(w, 13.6, 71, -89.2, 'crate_toys', 0, 1.); P(w, 12.2, 71, -87.4, 'crate_toys', 110, .9)
    P(w, 13.7, 71, -87.6, 'pianola_open_guts', 90, .95); P(w, 11.9, 73, -89, 'campanile', 60, .5)
    w.mix(11, 71, -86, 14, 71, -85, {'air': 5, 'yellow_carpet': 1, 'leaf_litter[segment_amount=3]': 2}); w.clear(11, 71, -86, 12, 71, -86)
    F.trunk(w, 14, 71, -84, 'west', 'chest', ['{Slot:3b,id:"minecraft:clock",count:7}', '{Slot:12b,id:"minecraft:note_block",count:2}', '{Slot:15b,id:"minecraft:pink_dye",count:9}'])
    shelves(w, 11, 13, 73, -84, 'north', ('clock', 'copper_ingot', 'gold_nugget', 'string', 'iron_nugget'), 'spruce', 1)
    lantern(w, 12, 75, -87); lit(w, 13, 74, -89, 8); w.set(12, 75, -88, 'air')
    w.sign(11, 73, -87, ['热那亚起运', '里奥阿查转', '马孔多收'], facing='east', wood='spruce'); w.sign(14, 73, -85, ['小心轻放', '里面在跳舞'], facing='west', wood='spruce')


def gallery(w):
    """Upper gallery round the well: cabinets, and the window where he played."""
    for x, z, n, yw in ((8.5, -73.5, 'vitrine_powder', 90), (8.5, -75.5, 'vitrine_boxes', 90), (4.5, -68.5, 'vitrine_clocks', 180), (-2.5, -79.6, 'vitrine_scent', 270)):
        P(w, x, 77, z, n, yw); solid(w, (math.floor(x), 77, math.floor(z)), (math.floor(x), 78, math.floor(z)))
    P(w, -2.1, 77, -75.5, 'rug_b', 0, .8); F.table(w, -3, 77, -76, 'east', 2, 1, DARK); P(w, -2.4, 78.05, -75.4, 'zither', 270); P(w, -1.4, 77, -75.9, 'bentwood_chair', 90); P(w, -2.4, 78.05, -76.6, 'oil_lamp'); lit(w, -3, 79, -77, 13)
    P(w, 2.4, 77, -69.6, 'divan_green', 180, .85); P(w, 6.4, 77, -69.9, 'tabouret'); P(w, 6.4, 77.55, -69.9, 'gramophone', 200)
    P(w, 7.4, 77, -78, 'rug_a', 0, .55); P(w, .4, 77, -81.4, 'longcase', 0, .95); solid(w, (0, 77, -82)); P(w, -1.2, 77, -81.4, 'tabouret'); P(w, -1.2, 77.55, -81.4, 'vase_mixed')
    w.painting(8, 79, -71, 'west', 'macondo:butterflies_case')
    w.fill(3, 77, -80, 8, 77, -80, 'dark_oak_fence')
    for x, z in ((-2, -72.7), (7.5, -71), (7.4, -79.3)): lamp(w, x, 81, z, 'lamp_amber' if x < 0 else 'lamp_red', .7)
    lamp(w, 3, 81, -70.4, 'chandelier', .85, 15); lamp(w, -1.5, 81, -80.6, 'chandelier', .85, 15)
    fW, fS = w.frame(-5, 69, -91, 1), w.frame(-5, 69, -67, 0)
    for f, us in ((fW, (11, 14, 17)), (fS, (7, 11))):
        for u in us: A.window_shutters(f.frame(u, 8, 0), 1, 3, 'rosa', True, 'stairs', 'glass_pane', True, 'azalea_bush' if u != 14 else None); f.clear(u, 8, -1, u, 10, -1)


def bedroom(w):
    """His room: letters that smell of violets, dancing shoes, two suits."""
    r = room(w, 10, -82, 14, -75, Y2, 4, 'cherry_planks', 'dark_oak_planks', None, 'white_terracotta', framed('oak_planks', 'dark_oak_planks'), 'pale_oak_planks', 'pale_oak', 3)
    w.fill(15, 77, -82, 15, 80, -75, 'cherry_planks'); w.fill(15, 77, -82, 15, 77, -75, 'dark_oak_planks')
    F.bed_brass(w, 14, 77, -79, 'west', 'white', 'light_blue'); P(w, 12, 77, -78.4, 'rug_b', 0, .95); P(w, 11.5, 77, -79.4, 'pumps', 200)
    P(w, 14.3, 77, -80.6, 'tabouret', 0, .75); P(w, 14.3, 77.52, -80.6, 'letters', 60); P(w, 14.45, 77.52, -80.25, 'oil_lamp', 0, .32); lit(w, 14, 78, -81, 13)
    F.wardrobe(w, 13, 77, -82, 'south', DARK, ('light_blue', 'white', 'black')); P(w, 11, 77, -81.5, 'dummy_suit', 30)
    P(w, 10.5, 77, -76.4, 'commode', 270, .95); solid(w, (10, 77, -77)); P(w, 10.6, 77.87, -76.9, 'perfumes', 270, .45); P(w, 10.7, 77.87, -76, 'vase_dry', 0, .5)
    F.desk(w, 13, 77, -75, 'north', DARK, items=()); P(w, 13.2, 78.02, -74.5, 'letters', 170, .42); P(w, 12.2, 78.02, -74.6, 'book_stack', 200, .4); P(w, 13.95, 78.02, -74.6, 'candlestick'); P(w, 13, 77, -75.6, 'bentwood_chair', 10); lit(w, 13, 79, -76, 12)
    w.painting(12, 79, -75, 'north', 'minecraft:sea')
    P(w, 14.98, 78.8, -77.6, 'violin', 90, .8, on='wall'); w.frame_item(10, 79, -78, 'east', '{id:"minecraft:pink_petals",count:1}', invisible=False)
    lamp(w, 12, 81, -78.6, 'lamp_violet', .7, 13)
    e = w.frame(16, 69, -67, 3); A.window_shutters(e.frame(10, 8, 0), 2, 3, 'rosa', True, 'stairs', 'glass_pane'); e.clear(10, 8, -1, 11, 10, -1)


def dining(w):
    """Two places laid, the wine open. She always came with her embroidery."""
    r = room(w, 10, -73, 14, -69, Y2, 4, 'yellow_terracotta', 'warped_planks', None, 'white_terracotta', 'tiles:sun', 'spruce_planks', 'stripped_spruce_log', 2)
    F.table(w, 11, 77, -71, 'south', 2, 1, 'spruce', 'cloth', 'white'); P(w, 11.4, 78.05, -70.5, 'plate_setting', 90, .4); P(w, 12.6, 78.05, -70.5, 'plate_setting', 270, .4); P(w, 12, 78.05, -70.6, 'candelabra', 0, .22)
    P(w, 10.5, 77, -70.5, 'bentwood_chair', 270); P(w, 13.6, 77, -70.5, 'bentwood_chair', 90); lit(w, 12, 79, -71, 12)
    F.sideboard(w, 12, 77, -73, 'south', DARK, 3); P(w, 11.6, 78.02, -72.6, 'wine', 0, .5); P(w, 14.5, 77, -72.4, 'sacks', 90, .55)
    w.set(14, 77, -69, S('smoker', facing='west', lit=True)); w.set(14, 78, -69, 'air'); F.pot(w, 14.5, 78, -68.5, .4); w.fill(14, 80, -69, 14, 80, -69, 'bricks')
    P(w, 14.98, 78.4, -71.2, 'pots', 90, .55, on='wall')
    for x, s in ((10, 'potted_azalea_bush'), (13, 'potted_fern')): w.set(x, 77, -69, 'barrel[facing=up]'); w.set(x, 78, -69, s)
    w.painting(10, 79, -72, 'east', 'minecraft:sunset')
    lamp(w, 12, 81, -70.5, 'lamp_amber', .7, 14)
    fS = w.frame(-5, 69, -67, 0); A.window_shutters(fS.frame(16, 8, 0), 2, 3, 'rosa', True, 'stairs', 'glass_pane', True, 'fern'); fS.clear(16, 8, -1, 17, 10, -1)


def workshop(w):
    """Where the dancers get their hearts back."""
    r = room(w, -3, -90, 4, -84, Y2, 4, 'brown_terracotta', 'spruce_planks', 'stripped_spruce_log', None, 'spruce_planks', 'spruce_planks', 'stripped_dark_oak_log', 3)
    F.table(w, 0, 77, -90, 'south', 3, 1, 'spruce'); P(w, -.2, 78.05, -89.4, 'doll_bench', 0); P(w, 1.6, 78.05, -89.5, 'oil_lamp'); P(w, .3, 77, -88.3, 'bentwood_chair', 190); lit(w, 1, 79, -90, 13)
    F.tool_rack(w, 0, 79, -90, 'south', 3)
    F.workbench(w, 4, 77, -87, 'west', 3); P(w, 3.4, 78.05, -86.5, 'magnifying_glass', 90, .28)
    P(w, -2.5, 77, -89.3, 'campanile', 0, 1.1); solid(w, (-3, 77, -90), (-3, 78, -90)); w.set(-3, 77, -87, 'barrel[facing=east]'); P(w, -2.5, 78, -86.5, 'toy_ballerina', 270); P(w, -2.5, 78, -86.1, 'toy_ballerina', 220, .3)
    P(w, -2.6, 77, -85.6, 'crate_toys', 270, .8); P(w, 3.4, 77, -84.7, 'longcase', 150, .95); solid(w, (3, 77, -85))
    P(w, 1.5, 81 - 1, -86.6, 'puppets', 30, .8, on='ceiling')
    shelves(w, 1, 2, 78, -84, 'north', ('clock', 'gold_nugget', 'copper_ingot', 'iron_nugget', 'redstone', 'amethyst_shard'), 'spruce', 1)
    P(w, .8, 77, -86.4, 'rug_f', 90, .8)
    for i in range(9): F._d(w, -1.6 + .47 * i, 77, -88.6 + .37 * (i * 5 % 7), 'gold_block' if i % 2 else 'copper_block', (.09, .03, .09), i * 25)
    lamp(w, .5, 81, -88.6, 'lamp_star', .8, 14)
    fW = w.frame(-5, 69, -91, 1)
    for u in (2, 5): A.window_shutters(fW.frame(u, 8, 0), 2 if u == 2 else 1, 3, 'rosa', True, 'stairs', 'glass_pane'); fW.clear(u, 8, -1, u + (u == 2), 10, -1)
    sign(w, 3, 79, -84, 'north', ['修理中', '她的脚', '还在跳'], 'spruce', 'white', False)


def bruno(w):
    """Bruno's room: he counts seats in his sleep and has already bought the curtain."""
    r = room(w, 6, -90, 14, -84, Y2, 4, 'light_gray_terracotta', 'mangrove_planks', None, 'red_terracotta', framed('spruce_planks', 'mangrove_planks'), 'spruce_planks', 'dark_oak', 3)
    F.bed_simple(w, 14, 77, -88, 'west', 'white', 'red', DARK); F.side_table(w, 14, 77, -89, 'west', DARK, 'crate', None); P(w, 14.4, 78, -88.5, 'candlestick'); lit(w, 14, 79, -89, 11)
    # model theatre on a table
    F.table(w, 9, 77, -90, 'south', 4, 1, 'spruce')
    F._px(w, (0, 0, 0, 44, 2, 14, 'dark_oak_planks'), (0, 2, 0, 44, 22, 1, 'light_blue_terracotta'), (0, 2, 12, 6, 24, 14, 'red_wool'), (38, 2, 12, 44, 24, 14, 'red_wool'), (0, 20, 12, 44, 25, 14, 'yellow_terracotta'), (12, 2, 5, 15, 8, 7, 'pink_wool'), (22, 2, 4, 25, 9, 6, 'black_wool'), (30, 2, 6, 32, 7, 8, 'white_wool'), at=(7.6, 78.05, -89.9))
    P(w, 11.2, 78.05, -89.5, 'oil_lamp'); lit(w, 10, 79, -89, 12)
    for x in (6.7, 13): P(w, x, 78.3, -89.98, 'opera', 0, .95, on='wall')
    F.cinema_seats(w, 9, 77, -87, 'north', 3); P(w, 7.4, 77, -85.6, 'trunk_stack', 160)
    P(w, 12.4, 77, -85, 'wine', 180, .8); P(w, 12.2, 77, -87.4, 'rug_a', 0, .8); F.hat_stand(w, 6, 77, -84)
    P(w, 10.4, 77, -84.6, 'divan_red', 180, .8); w.painting(12, 79, -84, 'north', 'macondo:cinema_poster_a')
    lamp(w, 10.5, 81, -87, 'chandelier', .85, 15)
    book(w, 7, 77, -88, 'south', '剧院计划', '布鲁诺·克雷斯皮', ['剧院。\n露天。\n长凳四十条，用杉木，经得起坐，经不起生气。', '幕布已经到了，红丝绒，两张希腊面具。\n剧院还没有。\n先把幕布挂在床上。', '哥哥说生意要先有铺子。\n我说先要有人想坐下来。'])
    e = w.frame(16, 69, -67, 3); A.window_shutters(e.frame(19, 8, 0), 1, 3, 'rosa', True, 'stairs', 'glass_pane'); e.clear(19, 8, -1, 19, 10, -1); w.clear(15, 77, -87, 15, 79, -87)


def tower(w):
    """The corner tower after the one in Florence: porch, letter cabinet, clockwork, bells."""
    x0, z0, x1, z1 = -5, -71, -1, -67
    w.fill(x0, 70, z0, x1, 95, z1, MARBLE)
    def tier(y0, y1, panel):
        for (X, Z, ax) in ((x0, None, 'z'), (x1, None, 'z'), (None, z0, 'x'), (None, z1, 'x')):
            for t in range(1, 4):
                for y in range(y0, y1 + 1):
                    b = 'dark_prismarine' if y in (y0, y1) else panel if t == 2 or panel != 'pink_terracotta' else 'smooth_quartz'
                    w.set(X if X is not None else x0 + t, y, Z if Z is not None else z0 + t, b)
    for y0, y1 in ((77, 80), (83, 87), (90, 93)): tier(y0, y1, 'pink_terracotta')
    for y in (76, 81, 82, 88, 89, 94):
        w.fill(x0, y, z0, x1, y, z1, MARBLE)
    ring = lambda y, half: [w.fill(*b, S('smooth_quartz_stairs', facing=f, half=half)) for b, f in (((x0 - 1, y, z0 - 1, x0 - 1, y, z1 + 1), 'east'), ((x1 + 1, y, z0 - 1, x1 + 1, y, z1 + 1), 'west'), ((x0, y, z0 - 1, x1, y, z0 - 1), 'south'), ((x0, y, z1 + 1, x1, y, z1 + 1), 'north'))]
    for y in (82, 88, 94): ring(y, 'top')
    for y in (76,):                                                       # only on the street sides
        w.fill(x0 - 1, y, z0, x0 - 1, y, z1 + 1, S('smooth_quartz_stairs', facing='east', half='top')); w.fill(x0, y, z1 + 1, x1, y, z1 + 1, S('smooth_quartz_stairs', facing='north', half='top'))
    # porch, open to both streets
    w.clear(-4, 71, -70, -2, 75, -68); w.fill(-4, 70, -70, -2, 70, -68, 'polished_diorite'); w.set(-3, 70, -69, 'dark_prismarine')
    archway(w, -4, -2, -67, 71, 4); archway(w, -70, -68, -5, 71, 4, axis='z'); w.clear(-1, 71, -70, -1, 73, -69); w.fill(-1, 70, -70, -1, 70, -69, MARBLE); w.fill(-3, 71, -70, -3, 71, -70, 'air')
    w.set(-1, 74, -70, 'yellow_stained_glass'); w.set(-1, 74, -69, 'yellow_stained_glass')
    for z in (-70, -69): w.door(-1, 71, z, 'east', 'mangrove', hinge='left' if z == -70 else 'right', open=True)
    lamp(w, -2.5, 76, -68.5, 'lamp_amber', .8, 15); P(w, -3.4, 71, -69.6, 'vase_red', 0, 1.1)
    # letter cabinet
    room(w, -4, -70, -2, -68, 77, 4, 'cyan_terracotta', 'dark_oak_planks', None, 'yellow_terracotta', 'dark_oak_planks', 'smooth_quartz', sides='')
    for (a, b, c_, d) in ((-4, -71, -2, -71), (-1, -70, -1, -68)): w.fill(a, 77, b, c_, 80, d, ROSE); w.fill(a, 77, b, c_, 77, d, 'dark_oak_planks')
    for f, u in ((w.frame(-5, 69, -91, 1), 22), (w.frame(-5, 69, -67, 0), 2)): A.window_arch(f.frame(u, 8, 0), 1, 3, 'rosa', 'gothic', 'glass_pane')
    w.set(-4, 77, -68, S('dark_oak_stairs', facing='east', half='top')); w.set(-3, 77, -68, S('dark_oak_stairs', facing='north', half='top')); w.set(-4, 77, -69, S('dark_oak_stairs', facing='east', half='top'))
    P(w, -3.3, 78, -67.5, 'letters', 180, .42); P(w, -3.65, 78, -68.6, 'oil_lamp', 0, .35); P(w, -2.55, 77, -69, 'bentwood_chair', 40); lit(w, -4, 79, -70, 13)
    idoor(w, -3, 77, -71, 'south', DARK, True)
    w.frame_item(-2, 79, -69, 'west', '{id:"minecraft:pink_petals",count:1}')
    w.fill(-2, 77, -70, -2, 87, -70, S('ladder', facing='west')); w.clear(-2, 81, -70, -2, 82, -70); w.fill(-2, 81, -70, -2, 82, -70, S('ladder', facing='west'))
    # stopped clockwork behind the dials
    w.clear(-4, 83, -70, -2, 87, -68); w.fill(-4, 82, -70, -3, 82, -68, 'spruce_planks'); w.fill(-2, 82, -69, -2, 82, -68, 'spruce_planks'); w.fill(-2, 83, -70, -2, 87, -70, S('ladder', facing='west'))
    w.fill(-1, 83, -70, -1, 87, -70, MARBLE)
    for y in (83, 85): w.set(-4, y, -69, 'waxed_cut_copper'); w.set(-3, y + 1, -68, 'waxed_copper_grate')
    w.set(-3, 83, -68, 'spruce_slab'); w.set(-4, 84, -69, S('iron_chain')); w.set(-4, 87, -68, S('lantern', hanging=True)); w.set(-3, 85, -70, 'air')
    P(w, -5, 83.0, -68.5, 'dial', 90, 1.95, on='wall'); P(w, -2.5, 83.0, -66, 'dial', 0, 1.95, on='wall'); P(w, 0, 83.0, -68.5, 'dial', 270, 1.95, on='wall'); P(w, -2.5, 83.0, -71, 'dial', 180, 1.95, on='wall')
    # belfry
    w.clear(-4, 89, -70, -2, 93, -68); w.fill(-4, 88, -70, -2, 88, -68, 'spruce_planks'); w.set(-2, 88, -70, S('ladder', facing='west')); w.fill(-1, 87, -70, -1, 88, -70, MARBLE)
    for (X, Z) in ((x0, None), (x1, None), (None, z0), (None, z1)):
        for t in (1, 3):
            for y in (90, 91, 92): w.set(X if X is not None else x0 + t, y, Z if Z is not None else z0 + t, 'air' if y < 92 else S('smooth_quartz_stairs', facing=(('north', 'south')[t == 3] if X is not None else ('west', 'east')[t == 3]), half='top'))
    w.set(-3, 93, -69, S('bell', attachment='ceiling', facing='north')); w.set(-4, 93, -70, S('lantern', hanging=True))
    A.parapet(w, x0, z0, x1, z1, 95, 'rosa', 'balustrade', 2, False); w.set(-3, 95, -69, 'smooth_quartz'); w.set(-3, 96, -69, 'smooth_quartz_slab')
    w.set(-3, 96, -69, 'lightning_rod')


def outside(w):
    fW, fS = w.frame(-5, 69, -91, 1), w.frame(-5, 69, -67, 0)
    # pilasters, awnings, lamps, signs
    for u in (9, 13, 16): fW.fill(u, 3, 1, u, 6, 1, 'quartz_pillar') ; fW.set(u, 2, 1, 'dark_prismarine')
    for u in (5, 9, 14, 20): fS.fill(u, 3, 1, u, 6, 1, 'quartz_pillar'); fS.set(u, 2, 1, 'dark_prismarine')
    for u in (9, 13, 16, 0, 8): fW.set(u, 1, 1, 'polished_blackstone')
    for f, us in ((fW, (4.5, 11.5, 18.5)), (fS, (7.5, 11.5, 17.5))):
        for i, u in enumerate(us): P(f, u, 5.3, 1.02, 'awning_rose', 0, 1.62 if (f is fW and u == 4.5) else 1.02, on='wall')
    P(w, -6.3, 73.6, -75.6 + .1, 'sign_violin', 180, 1.2)
    for u in (13, 16): None
    for f, u in ((fW, 13), (fW, 16), (fS, 9), (fS, 14)): P(f, u + .5, 5, 2.02, 'sconce', 0, .8, on='wall'); lit(f, u, 6, 2, 13)
    fS.sign(9, 4, 2, ['皮埃特罗', '克雷斯皮', '乐器与玩具'], facing='south', wood='dark_oak', color='yellow', glow=True); fW.sign(13, 4, 2, ['皮埃特罗', '克雷斯皮', '乐器与玩具'], facing='south', wood='dark_oak', color='yellow', glow=True)
    # little balcony over the corner door
    for x in range(5): fS.set(x, 8, 1, 'air')
