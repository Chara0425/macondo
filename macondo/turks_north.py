"""North side of the second leg (fronts at z=-117 look south), from the bath on the street's axis to the last shop in the west; and the first leg's sweets and coffee house.
Local frames: front wall z=0, second layer z=-1, lot runs back to -z, floor block y=1, first air y=2."""
import math

from . import arch as A, furn as F, smooth
from .blocks import S
from .turks_kit import *


def shell(c, W, D, H, sch, wear=.25, style='cal', free='', plinth=1, inner='packed_mud', back=True):
    """Solid block of the house with its painted outsides."""
    mass(c, 0, -(D - 1), W - 1, 0, 1, H, inner)
    A.wall(c, 0, 0, W - 1, 0, 1, H, style, sch, wear, 's', plinth=plinth)
    if back: A.wall(c, 0, -(D - 1), W - 1, -(D - 1), 1, H, 'cal' if style == 'clapboard' else style, sch, min(1, wear + .15), 'n')
    for s, x in (('w', 0), ('e', W - 1)): A.wall(c, x, -(D - 1), x, 0, 1, H, style, sch, min(1, wear + (0 if s in free else .1)), s)


def flat_roof(c, W, D, H, sch, kind='balustrade', sides='swe', bay=4, tile='terracotta'):
    A.floor(c, 1, -(D - 2), W - 2, -1, H, 'azotea'); A.parapet(c, 0, -(D - 1), W - 1, 0, H + 1, sch, kind, bay, True, sides)


def cornice(c, W, y, fam='quartz'):
    c.fill(0, y, 1, W - 1, y, 1, S(A.fam(fam).st, facing='north', half='top'))


def front_door(c, u, w=2, h=3, sch='ocre', top='arch', open=True, wood=None, depth=2, hood='slab', floor=None):
    A.door(c.frame(u, 2, 0), w, h, sch, top, hood, False, open, wood); c.clear(u, 2, -(depth - 1), u + w - 1, 2 + h - 1, -1)
    c.fill(u, 1, -(depth - 1), u + w - 1, 1, 0, floor or 'smooth_stone')


def shutters(c, u, y, w=1, h=2, sch='ocre', open=True, pane=None, flowers=None, depth=2, **k):
    A.window_shutters(c.frame(u, y, 0), w, h, sch, open, 'stairs', pane, True, flowers, **k); window_in(c, u, y, w, h, depth)


# ================================================================== first leg: sweets
def sweets(w):
    c = w.frame(-5, 69, -100, 1); W, D, H = 9, 14, 11; sch = 'cal_almagre'
    shell(c, W, D, H, sch, .1); c.fill(0, 6, 0, W - 1, 6, 0, 'smooth_quartz'); cornice(c, W, 6); cornice(c, W, 11); flat_roof(c, W, D, H, 'rosa', 'stepped', 'swe', 4)
    pink = checker('smooth_quartz', 'cherry_planks', 'pink_terracotta')
    room(c, 1, -7, 7, -2, 2, 4, 'cherry_planks', 'smooth_quartz', None, 'pink_glazed_terracotta', pink, 'pale_oak_planks', 'cherry', 2)
    room(c, 1, -12, 7, -9, 2, 4, 'white_terracotta', 'polished_granite', None, None, 'bricks', 'spruce_planks', 'stripped_spruce_log', 3)
    room(c, 1, -7, 7, -2, 7, 4, 'light_blue_terracotta', 'pale_oak_planks', None, 'white_terracotta', framed('birch_planks', 'pale_oak_planks'), 'pale_oak_planks', 'birch', 3)
    room(c, 1, -12, 7, -9, 7, 4, 'white_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    showwin(c, 1, 3, glass='glass_pane', fan='pink_stained_glass_pane', wood='cherry'); front_door(c, 5, 2, 3, sch, 'glass', True, 'mangrove')
    idoor(c, 7, 2, -8, 'north', 'cherry', True, over='pink_stained_glass'); idoor(c, 3, 7, -8, 'south', 'spruce', True)
    for u in (1, 6): shutters(c, u, 8, 1, 2, sch, True, flowers='azalea_bush')
    shutters(c, 3, 8, 2, 2, sch, True)
    # shop
    F.counter(c, 3, 2, -5, 'south', w=5, wood='cherry', glass=(-1, 1))
    P(c, 1.7, 3.05, -4.6, 'delights', 0, .55); P(c, 3.5, 3.05, -4.5, 'candy_animals_tray'); P(c, 5.2, 3.05, -4.5, 'jars', 0, .55); P(c, 2.6, 3.05, -4.7, 'scales', 180, .45)
    shelves(c, 1, 5, 3, -7, 'south', ('honey_bottle', 'sugar', 'cookie', 'sweet_berries', 'pink_dye', 'glow_berries', 'cake', 'pumpkin_pie', 'slime_ball', 'cocoa_beans'), 'cherry', 2)
    P(c, 7.98, 2, -3.4, 'sugarpull', 90, 1., on='wall'); P(c, 7.98, 2, -4.3, 'sugarpull', 90, .85, on='wall'); P(c, 1.02, 3.4, -3, 'mirror', 270, .7, on='wall')
    F.table_round(c, 7, 2, -2, 'cherry', 'pink'); P(c, 7.5, 2.95, -1.5, 'candy_animals_tray', 0, .34)
    P(c, 2.5, 2.5, -.5, 'jars', 0, .62); P(c, 1.6, 2.5, -.6, 'delights', 0, .4); P(c, 3.4, 2.5, -.5, 'vase_red', 0, .4); lit(c, 2, 5, -1, 13)
    lamp(c, 2.5, 6, -3.4, 'lamp_red', .7); lamp(c, 5.5, 6, -3.2, 'lamp_amber', .7); lamp(c, 4, 6, -5.8, 'lamp_violet', .55, 12)
    person(c, 2.4, 2, -5.6, 'arab_merchant', 0); person(c, 4.6, 2, -3.2, 'child_girl', 200)
    sign(c, 7, 4, -7, 'south', ['先看', '后付', '不许舔'], 'cherry', 'red', False)
    # kitchen
    c.set(3, 2, -9, 'campfire[lit=true,facing=south]'); c.set(3, 3, -9, 'air'); steps(c, 1, 2, -12, 'east', 5, 'cherry_stairs', 1, 'cherry_planks')
    c.set(7, 2, -11, 'water_cauldron[level=3]'); c.set(7, 2, -10, 'smoker[facing=west,lit=true]'); F.pot(c, 7.5, 3, -9.5, .5)
    F.table(c, 4, 2, -10, 'south', 3, 1, 'spruce'); P(c, 3.6, 3.05, -9.5, 'candy_animals_tray', 0); P(c, 4.8, 3.05, -9.4, 'delights', 0, .5); P(c, 1.6, 2, -9.4, 'sacks', 90, .7)
    c.set(3, 2, -9, 'air'); P(c, 3.5, 5.6, -10.8, 'pots', 0, .8, on='ceiling')
    lantern(c, 5, 5, -10)
    # children upstairs: they sell what they do not eat
    F.bed_child(c, 1, 7, -7, 'south', 'pink'); F.bed_child(c, 3, 7, -7, 'south', 'light_blue', False); P(c, 5.4, 7, -4.6, 'rug_c', 0, .8); P(c, 6.4, 7, -6.3, 'horse', 330, 1.0)
    F.trunk(c, 5, 7, -7, 'south', 'chest', ['{Slot:%db,id:"minecraft:cookie",count:%d}' % (i, 3 + i) for i in range(0, 27, 4)]); P(c, 2.7, 7, -4.2, 'candy_animals_tray', 40, .4); P(c, 4.6, 9.6, -3.4, 'aeroplane_toy', 60, .4)
    F.table_low(c, 6, 7, -2, 'north', 2, 'birch'); P(c, 6.4, 7.56, -1.4, 'chess_board'); shelves(c, 1, 2, 8, -2, 'north', ('cookie', 'book', 'sweet_berries', 'feather', 'slime_ball'), 'birch', 1)
    lamp(c, 4, 11, -4.8, 'lamp_blue', .7, 13); sign(c, 7, 8, -5, 'west', ['睡前', '不许吃糖', '（没人听）'], 'birch', 'black', False)
    # landing: orange peel and paper
    c.fill(2, 7, -11, 5, 7, -11, 'spruce_fence'); P(c, 6.4, 7, -8.8, 'sacks', 180, .85); c.set(1, 7, -9, 'barrel[facing=up]')
    P(c, 1.5, 8, -8.5, 'mango_basket'); lantern(c, 4, 10, -9); P(c, 2.6, 7, -8.6, 'suitcase', 200); lit(c, 6, 9, -12, 8)
    # street front
    P(c, 2.5, 5.4, 1.02, 'awning_rose', 0, 1.05, on='wall'); P(c, 6, 5.6, 1.02, 'awning_rose', 0, .8, on='wall'); P(c, 8.0, 5.6, 1.75, 'sign_candy', 90, 1.1); A.lamp_wall(c.frame(8, 7, 0), 'aceite')
    c.sign(4, 4, 1, ['萨利姆', '糖果铺', '先甜后苦'], facing='south', wood='cherry', color='red')


# ================================================================== the coffee house on the bend
def coffee(w):
    """Corner of the two legs, x -5..14, z -116..-101: arcade, domino tables, divans, roof terrace that sees both streets."""
    c = w.frame(-5, 69, -116, 1); W, D, H = 16, 20, 11; sch = 'crema'
    mass(c, 0, -19, 15, -3, 1, 11); c.fill(0, 1, -2, 15, 1, 0, 'smooth_stone'); c.fill(0, 6, -2, 15, 6, 0, 'smooth_sandstone'); c.clear(0, 7, -8, 15, 11, -3)
    A.wall(c, 0, -3, 15, -3, 1, 5, 'cal', sch, .2, 's'); A.wall(c, 0, -9, 15, -9, 7, 5, 'cal', sch, .15, 's', plinth=1); A.wall(c, 0, -19, 15, -19, 1, 11, 'cal', sch, .3, 'n')
    for x, s in ((0, 'w'), (15, 'e')): A.wall(c, x, -19, x, -9, 1, 11, 'cal', sch, .25, s); A.wall(c, x, -9, x, -3, 1, 6, 'cal', sch, .25, s)
    A.arcade(c.frame(0, 2, 0), 5, 2, 4, sch, True, 'pillar'); c.fill(0, 6, -2, 15, 6, 0, 'smooth_sandstone'); cornice(c, W, 6, 'quartz')
    c.fill(1, 5, -2, 14, 5, -1, S('spruce_slab', type='top')); c.fill(1, 1, -2, 14, 1, -1, 'polished_granite')
    st = 'tiles:star:dark_prismarine'
    room(c, 1, -12, 8, -5, 2, 4, 'smooth_sandstone', 'cyan_glazed_terracotta', None, 'terracotta', st, 'dark_oak_planks', 'dark_oak', 3)
    room(c, 10, -12, 14, -5, 2, 4, 'red_terracotta', 'mangrove_planks', None, 'yellow_terracotta', 'dark_oak_planks', 'dark_oak_planks', 'stripped_mangrove_log', 2)
    room(c, 1, -18, 7, -14, 2, 4, 'white_terracotta', 'polished_granite', None, None, 'bricks', 'spruce_planks', 'stripped_spruce_log', 3)
    room(c, 9, -18, 14, -14, 2, 4, 'green_terracotta', 'dark_oak_planks', None, 'yellow_terracotta', framed('spruce_planks', 'dark_oak_planks'), 'dark_oak_planks', 'dark_oak', 3)
    for u in (3, 12): A.window_reja(c.frame(u - 1, 3, -3), 2, 2, sch, 'lattice', True, False); c.clear(u - 1, 3, -4, u, 4, -4)
    A.door(c.frame(6, 2, -3), 2, 3, sch, 'lattice', None, False, True); c.clear(6, 2, -4, 7, 4, -4); c.fill(6, 1, -4, 7, 1, -3, 'polished_granite')
    archway(c, -10, -7, 9, 2, 3, 'smooth_sandstone', 'z'); idoor(c, 2, 2, -13, 'north', 'warped', True, over='smooth_sandstone'); idoor(c, 12, 2, -13, 'north', 'dark_oak', True, over='yellow_stained_glass')
    # main room
    F.counter(c, 5, 2, -11, 'south', w=5, wood='mangrove'); P(c, 3.5, 3.05, -10.5, 'samovar'); P(c, 5, 3.05, -10.5, 'tray'); P(c, 7.2, 3.05, -10.5, 'register', 0, .5); P(c, 6.1, 3.05, -10.6, 'coffee_pot')
    shelves(c, 3, 7, 4, -12, 'south', ('flower_pot', 'decorated_pot', 'glass_bottle', 'honey_bottle', 'bowl', 'cocoa_beans'), 'dark_oak', 1); person(c, 5.6, 2, -11.4, 'arab_merchant', 0)
    F.table_round(c, 3, 2, -7, 'dark_oak'); P(c, 3.5, 2.95, -6.5, 'dominoes'); F.table_round(c, 6, 2, -8, 'dark_oak') ; P(c, 6.4, 2.95, -7.5, 'coffee_cup'); P(c, 6.7, 2.95, -7.3, 'coffee_cup', 90)
    for x, z, yw in ((3.5, -7.6, 0), (3.5, -5.4, 180), (2.4, -6.5, 270), (4.6, -6.5, 90), (7.6, -7.4, 90), (5.5, -8.5, 330)): P(c, x, 2, z, 'bentwood_chair', yw)
    person(c, 3.5, 2.47, -7.5, 'townsman_b', 0, sit=True); person(c, 2.5, 2.47, -6.5, 'jose_arcadio_segundo', 270, sit=True, hat=False)
    P(c, 1.02, 3.3, -8.7, 'mirror', 270, .75, on='wall'); P(c, 1.5, 2, -11.4, 'birdstand', 30, .95); P(c, 8.4, 2, -5.3, 'tabouret'); P(c, 8.4, 2.55, -5.3, 'gramophone', 220)
    lamp(c, 3.5, 6, -6.5, 'lamp_star', .8); lamp(c, 6.5, 6, -8.6, 'lamp_blue', .7); lamp(c, 5, 6, -10.8, 'lamp_amber', .6); lit(c, 1, 4, -5, 8)
    sign(c, 1, 4, -11, 'east', ['赊账', '请找', '死人'], 'dark_oak', 'yellow'); c.painting(1, 4, -6, 'east', 'macondo:cotes_raffle')
    # the smokers
    P(c, 14.4, 2, -9.6, 'divan_red', 90, 1.); P(c, 14.4, 2, -6.6, 'divan_green', 90, .95); P(c, 12, 2, -11.5, 'divan_blue', 0, .95); P(c, 12.2, 2, -8, 'rug_a', 0, 1.05)
    P(c, 12.6, 2, -9.5, 'tabouret'); P(c, 12.6, 2.55, -9.5, 'water_pipe', 60, .55); P(c, 12.4, 2, -6.6, 'tabouret', 0, .9); P(c, 12.4, 2.62, -6.6, 'tray', 0, .45); P(c, 11.2, 2, -8, 'water_pipe', 200, .75); P(c, 10.8, 2, -5.6, 'cushions', 30)
    person(c, 14.2, 2.45, -9.7, 'arab_merchant', 90, sit=True)
    lamp(c, 12.5, 6, -9, 'lamp_red', .8, 13); lamp(c, 12.5, 6, -6.2, 'lamp_violet', .7, 12); lamp(c, 10.8, 6, -11.3, 'lamp_red', .6, 11); P(c, 14.98, 3.3, -8.1, 'hang_b', 90, .55, on='wall'); c.emit(12.6, 3.8, -9.5, 'smoke', (.1, .1, .1), 0, 1, 24, 16)
    # kitchen with the way up and the back door to the yard
    steps(c, 1, 2, -18, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); F.table(c, 4, 2, -16, 'south', 2, 1, 'spruce')
    P(c, 4.2, 3.05, -15.5, 'bread_basket'); P(c, 5.4, 3.05, -15.5, 'fritters', 0, .5); P(c, 6.4, 2, -14.5, 'brazier', 0, .9); c.set(7, 2, -16, 'smoker[facing=west,lit=true]'); F.pot(c, 7.5, 3, -15.5, .45); c.set(7, 2, -15, 'water_cauldron[level=2]')
    P(c, 7.98, 3.4, -15.4, 'pots', 90, .7, on='wall'); P(c, 1.7, 2, -15.2, 'sacks', 90, .8); lantern(c, 4, 5, -15); shelves(c, 4, 6, 4, -14, 'north', ('cocoa_beans', 'bowl', 'honey_bottle', 'bread', 'egg'), 'spruce', 1)
    # backgammon and debts
    F.table_round(c, 11, 2, -16, 'dark_oak', 'green'); P(c, 11.5, 2.95, -15.5, 'chess_board', 90); P(c, 10.4, 2, -15.5, 'bentwood_chair', 270); P(c, 12.6, 2, -15.4, 'bentwood_chair', 100)
    F.bookcase(c, 13, 2, -18, 'south', 2, 3, 'dark_oak', .5); P(c, 9.7, 2, -17.4, 'commode', 270, .8)
    P(c, 9.8, 2.72, -17.4, 'ledger', 270); P(c, 11.6, 2, -15.6, 'rug_f', 90, 1.); lamp(c, 11.6, 6, -15.6, 'lamp_green', .75, 13); c.painting(13, 4, -14, 'north', 'macondo:lottery_divine_providence')
    # upstairs: women's room, his room; terrace
    room(c, 1, -18, 7, -11, 7, 4, 'pink_terracotta', 'spruce_planks', None, 'white_terracotta', framed('birch_planks', 'spruce_planks'), 'spruce_planks', 'stripped_spruce_log', 3)
    room(c, 9, -18, 14, -11, 7, 4, 'cyan_terracotta', 'dark_oak_planks', None, 'white_terracotta', framed('spruce_planks', 'dark_oak_planks'), 'dark_oak_planks', 'dark_oak', 3)
    steps(c, 1, 2, -18, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); c.fill(2, 7, -17, 5, 7, -17, 'spruce_fence')
    F.spinning_loom(c, 3, 7, -14, 'south', 'cyan'); P(c, 6.5, 7, -13, 'sewing_machine', 90); P(c, 5.8, 7, -13, 'bentwood_chair', 270); person(c, 5.7, 7.47, -13, 'gypsy_woman', 270, sit=True, hat=False); P(c, 4, 7, -12.4, 'rug_d', 90, .9)
    P(c, 1.5, 7, -13.4, 'divan_blue', 270, .8); P(c, 1.7, 7, -11.6, 'bolts_a', 90, .7); P(c, 7.98, 7.6, -16.2, 'hang_a', 90, .6, on='wall'); lamp(c, 4, 11, -14, 'lamp_amber', .7)
    F.bed_canopy(c, 11, 7, -18, 'south', 'dark_oak', 'white', 'cyan', 'red'); P(c, 11.8, 7, -14.6, 'rug_e', 0, .9); P(c, 14.3, 7, -13.6, 'commode', 90, .95); solid(c, (14, 7, -14)); P(c, 9.6, 7, -13.4, 'slipper_rack', 270, .75); P(c, 13.6, 7, -16.6, 'slippers', 200)
    P(c, 14.3, 7.86, -13.2, 'dentures_glass', 90); lamp(c, 11.8, 11, -13.4, 'lamp_blue', .7, 13); F.trunk(c, 9, 7, -17, 'east', 'chest', ['{Slot:13b,id:"minecraft:gold_nugget",count:19}', '{Slot:4b,id:"minecraft:red_dye",count:3}'])
    idoor(c, 8, 7, -13, 'east', 'dark_oak', True)
    A.door(c.frame(4, 7, -9), 2, 3, sch, 'lattice', 'slab', False, True); c.clear(4, 7, -10, 5, 9, -10); c.fill(4, 6, -10, 5, 6, -9, 'birch_planks')
    for u in (1, 11): A.window_shutters(c.frame(u, 8, -9), 2 if u == 11 else 1, 2, sch, True); c.clear(u, 8, -10, u + (u == 11), 9, -10)
    c.fill(0, 11, -19, 15, 11, -9, 'terracotta'); A.parapet(c, 0, -19, 15, -9, 12, sch, 'solid', 5, False)
    # terrace
    c.fill(1, 6, -8, 14, 6, -1, 'polished_granite'); c.mix(1, 6, -8, 14, 6, -1, {'polished_granite': 5, 'terracotta': 2}); A.parapet(c, 0, -8, 15, 0, 7, sch, 'balustrade', 5, True, 'swe')
    for x in (2, 6, 10):
        for z in (-1, -6): c.fill(x, 7, z, x, 9, z, 'spruce_fence')
    c.fill(2, 10, -7, 2, 10, 0, 'stripped_spruce_log[axis=z]'); c.fill(6, 10, -7, 6, 10, 0, 'stripped_spruce_log[axis=z]'); c.fill(10, 10, -7, 10, 10, 0, 'stripped_spruce_log[axis=z]')
    for z in (-6, -4, -2, 0): c.fill(1, 11, z, 11, 11, z, S('spruce_slab'))
    r = c.w.rng
    for x in range(1, 12):
        for z in range(-7, 1):
            if r.random() < .33: c.is_air(x, 11, z) and c.set(x, 11, z, 'flowering_azalea_leaves[persistent=true]' if r.random() < .5 else 'azalea_leaves[persistent=true]')
            elif r.random() < .1 and c.name(x, 11, z).endswith(('leaves', 'slab')) and c.is_air(x, 10, z): c.set(x, 10, z, 'spore_blossom') if c.name(x, 11, z).endswith('leaves') else None
    P(c, 4, 7, -4, 'rug_b', 90, 1.05); P(c, 4, 7, -5.6, 'divan_red', 0, 1.); P(c, 4, 7, -3.8, 'tabouret'); P(c, 4, 7.55, -3.8, 'tray'); P(c, 6.9, 7, -3.6, 'water_pipe', 120, .8); P(c, 2.6, 7, -2.6, 'cushions', 60)
    lantern(c, 4, 10, -4) if not c.is_air(4, 11, -4) else None
    lamp(c, 4.0, 10.95, -3.9, 'lamp_red', .7, 14); lamp(c, 8.5, 10.95, -2.0 + .1, 'lamp_amber', .7, 13)
    P(c, 13, 7, -4.4, 'sheets_line', 90, 1.); c.fill(13, 7, -6, 13, 8, -6, 'spruce_fence'); c.fill(13, 7, -3, 13, 8, -3, 'spruce_fence')
    for x, z, p in ((1, -7, 'potted_fern'), (14, -1, 'potted_flowering_azalea_bush'), (8, -1, 'potted_azalea_bush'), (14, -7, 'potted_crimson_roots')): c.set(x, 7, z, p)
    # under the arcade
    for x, z, n in ((2.6, -1, 'dominoes'), (8.5, -1, 'playing_cards'), (12.5, -1, 'dice')):
        F.table_round(c, int(x), 2, -1, 'spruce'); P(c, int(x) + .5, 2.95, -.5, n)
        for d, yw in ((-1.05, 270), (1.05, 90)): P(c, int(x) + .5 + d, 2, -.6, 'bentwood_chair', yw + 10 * d)
    for x in (4, 10): c.set(x, 4, -1, S('lantern', hanging=True))
    for x, k in ((2.5, 'bird_cage_tall'), (14.4, 'bird_cage_small')): P(c, x, 5, -1.2, k, 0, None, on='ceiling')
    for x in (4, 10): c.set(x, 5, -1, S('spruce_slab', type='top')); c.set(x, 4, -1, S('lantern', hanging=True))
    P(c, 5.0, 6.2, 2.0, 'sign_cup', 90, 1.4); c.sign(8, 5, -2, ['大马士革', '咖啡馆', '不聊政治'], facing='south', wood='dark_oak', color='yellow', glow=True); c.clear(8, 5, -2, 8, 5, -2); c.sign(5, 4, -2, ['大马士革', '咖啡馆', '不聊政治'], facing='south', wood='dark_oak', color='yellow', glow=True)
    # back door to the yard (local -x side is the north)
    c.clear(0, 2, -15, 0, 3, -15); c.door(0, 2, -15, 'east', 'spruce', open=True); c.set(-1, 1, -15, S('stone_brick_stairs', facing='east'))


# ================================================================== the bath on the axis of the first leg
def bath(w):
    c = w.frame(-18, 69, -117, 0); W, D = 17, 18
    mass(c, 0, -17, 16, 0, 1, 7, 'smooth_sandstone')
    for s, a in (('s', (0, 0, 16, 0)), ('n', (0, -17, 16, -17)), ('w', (0, -17, 0, 0)), ('e', (16, -17, 16, 0))):
        for y in range(1, 8): c.fill(a[0], y, a[1], a[2], y, a[3], ('smooth_sandstone', 'polished_granite', 'smooth_sandstone', 'terracotta')[y % 4] if y > 1 else 'cyan_terracotta')
    c.fill(0, 8, -17, 16, 8, 0, 'smooth_sandstone'); cornice(c, W, 7, 'sandstone')
    for x in range(0, 17, 2): c.set(x, 9, 0, 'smooth_sandstone'); c.set(x, 10, 0, 'smooth_sandstone_slab') if x % 4 == 0 else None
    for z in range(-16, 0, 2): c.set(0, 9, z, 'smooth_sandstone'); c.set(16, 9, z, 'smooth_sandstone')
    # portal
    c.fill(4, 1, 1, 12, 9, 1, 'smooth_sandstone'); c.fill(5, 2, 1, 11, 8, 1, 'light_blue_glazed_terracotta'); c.fill(6, 1, 1, 10, 6, 1, 'smooth_sandstone'); c.fill(4, 10, 0, 12, 10, 1, S('smooth_sandstone_slab')); c.fill(6, 11, 0, 10, 11, 0, 'smooth_sandstone'); c.fill(4, 9, 0, 12, 10, 0, 'smooth_sandstone'); c.fill(7, 12, 0, 9, 12, 0, 'smooth_sandstone_slab')
    c.clear(7, 2, -1, 9, 5, 1)
    for x, f in ((7, 'west'), (9, 'east')): c.set(x, 5, 1, S('smooth_sandstone_stairs', facing=f, half='top')); c.set(x, 4, 0, S('smooth_sandstone_stairs', facing=f, half='top')); c.set(x, 5, 0, 'smooth_sandstone')
    c.set(8, 5, 0, 'yellow_stained_glass'); c.fill(7, 1, -1, 9, 1, 1, 'dark_prismarine')
    # rooms in front
    blue = 'tiles:blue:dark_prismarine'
    room(c, 6, -5, 10, -2, 2, 5, 'cyan_glazed_terracotta', None, None, 'smooth_sandstone', blue, 'smooth_sandstone', None)
    c.fill(6, 4, -6, 10, 6, -6, 'smooth_sandstone'); c.fill(5, 3, -5, 5, 5, -2, 'smooth_sandstone'); c.fill(11, 3, -5, 11, 5, -2, 'smooth_sandstone')
    room(c, 1, -5, 4, -2, 2, 4, 'smooth_sandstone', 'blue_glazed_terracotta', None, 'terracotta', 'birch_planks', 'spruce_planks', 'stripped_spruce_log', 2, sides='nsw')
    room(c, 12, -5, 15, -2, 2, 4, 'smooth_sandstone', 'orange_glazed_terracotta', None, 'terracotta', 'birch_planks', 'spruce_planks', 'stripped_spruce_log', 2, sides='nse')
    archway(c, -4, -3, 5, 2, 3, 'smooth_sandstone', 'z'); archway(c, -4, -3, 11, 2, 3, 'smooth_sandstone', 'z')
    # hot room under the dome
    room(c, 3, -16, 13, -7, 2, 5, 'smooth_quartz', 'cyan_glazed_terracotta', None, 'dark_prismarine', 'smooth_quartz', None)
    fam = {'full': 'waxed_oxidized_cut_copper', 'stairs': 'waxed_oxidized_cut_copper_stairs', 'slab': 'waxed_oxidized_cut_copper_slab'}
    cx, cy, cz = 8, 7.5, -11.5
    c.fill(2, 7, -17, 14, 7, -6, 'smooth_sandstone'); c.disc(8, 8, -11.5, 6.6, 'smooth_sandstone'); c.disc(8, 9, -11.5, 6.4, 'smooth_sandstone')
    smooth.smooth(c, 0, 10, -19, 16, 18, -4, lambda x, y, z: ((x - cx) ** 2 + (z - cz) ** 2) / 6.2 ** 2 + ((y - 9) / 6.6) ** 2 <= 1, fam)
    c.shape(2, 7, -17, 14, 17, -6, lambda x, y, z: (((x - cx) ** 2 + (z - cz) ** 2) / 4.9 ** 2 + ((y - 8.5) / 5.7) ** 2 <= 1) & (y >= 7), 'air')
    c.shape(3, 7, -16, 13, 9, -7, lambda x, y, z: (x - cx) ** 2 + (z - cz) ** 2 <= 5.1 ** 2, 'air')
    r = 5.6
    for lv, n in ((25, 10), (48, 8), (70, 5)):
        for i in range(n):
            a = 2 * math.pi * (i + (lv % 2) * .5) / n; x, y, z = cx + 5.5 * math.cos(math.radians(lv)) * math.cos(a), 8.9 + 6.1 * math.sin(math.radians(lv)), cz + 5.5 * math.cos(math.radians(lv)) * math.sin(a)
            c.set(round(x), round(y), round(z), ('light_blue_stained_glass', 'yellow_stained_glass', 'white_stained_glass')[i % 3])
    c.set(8, 16, -12, 'smooth_sandstone'); c.set(8, 16, -12, 'waxed_cut_copper'); c.set(8, 17, -12, 'lightning_rod')
    for y in range(2, 7):                                                       # cut the corners of the room
        for X, sx in ((3, 1), (13, -1)):
            for Z, sz in ((-16, 1), (-7, -1)): c.set(X, y, Z, 'cyan_glazed_terracotta' if y == 2 else 'smooth_quartz')
    c.clear(7, 2, -1, 9, 4, -1); c.set(7, 4, -1, S('smooth_sandstone_stairs', facing='west', half='top')); c.set(9, 4, -1, S('smooth_sandstone_stairs', facing='east', half='top')); c.fill(7, 1, -1, 9, 1, -1, 'dark_prismarine')      # the way in, after the paint
    # belly stone and basins
    for x in range(3, 14):
        for z in range(-16, -6):
            u, v = abs(x - 8), abs(z + 12); c.set(x, 1, z, 'dark_prismarine' if u + v in (5, 6) and max(u, v) < 6 else 'prismarine_bricks' if (u in (0, v) or v == 0) else 'light_blue_glazed_terracotta' if u + v == 7 else 'smooth_quartz' if (u + v) % 2 else 'calcite')
            if u * u + v * v <= 5: c.set(x, 2, z, S('smooth_quartz_slab')); c.set(x, 1, z, 'dark_prismarine')
    for x, z, f in ((4, -16, 'south'), (12, -16, 'south'), (3, -12, 'east'), (13, -12, 'west')):
        c.set(x, 2, z, 'water_cauldron[level=3]'); dx, dz = VEC[f]; c.set(x, 3, z, S('tripwire_hook', facing=f)); c.set(x + (0 if dx else (1 if x < 8 else -1)), 2, z + (1 if dx else 0), S('smooth_quartz_slab'))
    P(c, 5.0, 2.0, -9.2, 'bathset', 40); P(c, 9.4, 2.5, -13, 'bathset', 200, .5); P(c, 11.6, 2, -9.3, 'slippers', 160); person(c, 7.2, 2.5, -11.6, 'townsman_b', 300, sit=True)
    lamp(c, 8.5, 14.0, -11.5, 'lamp_blue', 1.3, 15); lit(c, 8, 8, -12, 12)
    for x, z in ((4, -8), (12, -8), (4, -14), (12, -14), (8, -8), (8, -15)): lit(c, x, 5, z, 11)
    c.emit(8.5, 3, -11, 'cloud', (2.5, .3, 2.5), .005, 1, 9, 24); c.emit(8.5, 5.5, -11, 'white_smoke', (2.5, 1, 2.5), .003, 1, 9, 24)
    gap(c, 7, -6, 9, -6, 2, 3, 'dark_prismarine')
    c.set(7, 4, -6, S('smooth_sandstone_stairs', facing='west', half='top')); c.set(9, 4, -6, S('smooth_sandstone_stairs', facing='east', half='top')); P(c, 8.5, 4.95, -5.5, 'beads', 0, .9, on='ceiling')
    # vestibule: a small fountain
    c.set(8, 2, -4, 'water_cauldron[level=3]'); c.set(8, 3, -4, 'air'); 
    for x, z in ((7, -4), (9, -4)): c.set(x, 2, z, S('dark_prismarine_slab'))
    P(c, 6.4, 2, -1.7, 'vase_white', 0, .9); P(c, 10.6, 2, -1.7, 'vase_mixed', 0, .9); lamp(c, 8.5, 7, -3.5, 'lamp_blue', .8)
    # changing room: hooks, clothes, a wooden leg nobody asks about
    P(c, 1.55, 2, -3.5, 'divan_blue', 270, .85); F.hat_stand(c, 4, 2, -5, 'hat_fez'); P(c, 2.6, 2, -4.6, 'boots', 0); P(c, 3.4, 2, -1.6, 'slipper_rack', 180, .8); P(c, 1.02, 3.6, -2.6, 'mirror', 270, .6, on='wall')
    P(c, 3.6, 2, -3.2, 'umbrella_closed', 20); lamp(c, 2.8, 6, -3.4, 'lamp_green', .6, 13); sign(c, 3, 4, -5, 'south', ['贵重物品', '请放在', '别人那里'], 'spruce')
    # resting room: tea, water pipe
    P(c, 15.4, 2, -3.4, 'divan_red', 90, .85); P(c, 13.6, 2, -3.4, 'rug_f', 0, .8); P(c, 13.9, 2, -3.2, 'tabouret', 0, .8); P(c, 13.9, 2.55, -3.2, 'tray', 0, .45); P(c, 12.6, 2, -4.5, 'water_pipe', 90, .8); P(c, 12.7, 2, -1.7, 'cushions', 200, .8)
    lamp(c, 13.6, 6, -3.2, 'lamp_red', .6, 13)
    P(c, 13.6, 6.6, 1.55, 'sign_moon', 90, 1.3); c.sign(5, 4, 2, ['土耳其浴', '洗掉灰', '洗不掉纹身'], facing='south', wood='warped', color='yellow', glow=True); c.sign(11, 4, 2, ['男 逢单日', '女 逢双日', '鬼 随意'], facing='south', wood='warped', color='yellow', glow=True)
    for x in (4, 12): A.lamp_wall(c.frame(x, 5, 1), 'aceite')
    # chimney of the stove, yard behind the coffee house
    c.fill(15, 9, -16, 16, 15, -15, 'bricks'); c.fill(15, 16, -16, 16, 16, -15, 'polished_granite'); c.clear(15, 16, -16, 16, 16, -15)
    c.fill(14, 15, -17, 17, 15, -14, S('brick_slab')); c.fill(15, 15, -16, 16, 15, -15, 'bricks'); c.emit(16, 16.4, -15, 'campfire_signal_smoke', (.2, 0, .2), .01, 1, 14, 128)


def yard(w):
    """The bath's wood yard behind the coffee house, x -1..16, z -134..-117: stove mouth, donkey, washing, a palm."""
    from . import flora
    A.earth(w, -1, -134, 16, -117, 69, .22); A.wall(w, -1, -134, 16, -134, 70, 4, 'cal', 'cal_tierra', .6, 'n'); A.wall(w, 16, -134, 16, -117, 70, 4, 'cal', 'cal_tierra', .6, 'e'); w.fill(-1, 74, -134, 16, 74, -134, S('brick_slab')); w.fill(16, 74, -133, 16, 74, -117, S('brick_slab'))
    # stove shed against the bath's east wall (x=-2)
    w.fill(-1, 70, -133, 2, 70, -130, 'cobblestone'); 
    for x, z in ((3, -133), (3, -129)): w.fill(x, 70, z, x, 72, z, 'stripped_spruce_log')
    A.roof(w, [(-1, -134, 4, -128)], 73, 'zinc_rojo', .25, lean='w', ridge=None)
    w.fill(-1, 71, -132, -1, 72, -131, 'bricks'); w.set(-1, 71, -131, 'blast_furnace[facing=east,lit=true]'); w.set(-1, 71, -132, 'blast_furnace[facing=east,lit=true]'); w.set(-1, 72, -131, S('brick_stairs', facing='west')); w.set(-1, 72, -132, S('brick_stairs', facing='west')); lit(w, 0, 71, -131, 13)
    for z in (-126, -125, -124):
        for x in range(10, 16):
            for y in range(70, 70 + (3 if z == -125 else 2)): w.set(x, y, z, S('stripped_oak_log' if (x + y) % 3 else 'spruce_log', axis='z'))
    w.set(8, 70, -128, 'oak_log'); F._i(w, 8.5, 71.25, -127.5, 'iron_axe', .8, 40)
    w.animal(6.5, 70, -121.5, 'donkey', 60, '{Tame:1b,ChestedHorse:1b}'); w.fill(5, 70, -119, 5, 71, -119, 'oak_fence'); w.set(7, 70, -119, 'hay_block'); w.set(8, 70, -119, 'water_cauldron[level=2]')
    P(w, 11.5, 70, -121, 'sheets_line', 20, 1.); flora.coconut(w, 13, 69, -131, .8, lean=200); w.set(3, 72, -131, S('lantern', hanging=True))
    for x, z in ((12, -118), (13, -118), (14, -119)): w.set(x, 70, z, 'barrel[facing=up]' if x != 13 else 'composter')


# ================================================================== lamps
def lamps(w):
    c = w.frame(-31, 69, -117, 0); W, D, H = 13, 18, 8; sch = 'turquesa'
    shell(c, W, D, H, sch, .15); cornice(c, W, 7, 'sandstone'); flat_roof(c, W, D, H, sch, 'stepped', 's', 4)
    room(c, 1, -10, 11, -2, 2, 6, 'cyan_terracotta', 'dark_oak_planks', 'stripped_dark_oak_log', 'blue_glazed_terracotta', framed('dark_oak_planks', 'polished_blackstone', 'stripped_dark_oak_log'), 'dark_oak_planks', 'dark_oak', 3)
    room(c, 1, -16, 6, -12, 2, 4, 'packed_mud', 'bricks', None, None, 'bricks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 8, -16, 11, -12, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    for u in (1, 5, 9): c.clear(u, 2, -1, u + 2, 5, 0); archway(c, u, u + 2, 0, 2, 4, 'smooth_sandstone', depth=2); c.fill(u, 1, -1, u + 2, 1, 0, 'polished_blackstone')
    for u in (1, 9): c.fill(u, 2, 0, u + 2, 2, 0, 'mangrove_slab'); c.fill(u, 2, -1, u + 2, 2, -1, 'mangrove_slab')
    ks = ['lamp_red', 'lamp_blue', 'lamp_green', 'lamp_amber', 'lamp_violet', 'lamp_star']; r = c.w.rng
    n = 0
    for i, x in enumerate((1.7, 3.3, 5.0, 6.8, 8.6, 10.6)):
        for j, z in enumerate((-8.7, -6.8, -4.9, -2.9)):
            if (i, j) in ((2, 1), (3, 2), (0, 2), (5, 0), (2, 0)): continue
            k = ks[(i * 2 + j * 3 + i * j) % 6]; y = 8 - (n * 5 % 4) * .72; P(c, x + r.uniform(-.2, .2), y, z + r.uniform(-.2, .2), k, r.uniform(0, 90), (.62, .8, 1.0)[(i + j * 2) % 3], on='ceiling')
            if y < 7.9: None
            n % 2 == 0 and lit(c, int(x), 5, int(math.floor(z)), 12); n += 1
    F.counter(c, 7, 2, -8, 'south', w=5, wood='dark_oak', glass=(1,)); P(c, 5.4, 3.05, -7.5, 'lamp_table'); P(c, 7.2, 3.05, -7.5, 'ledger', 180); P(c, 9.4, 3.05, -7.4, 'lamp_table', 0, .5); person(c, 6.6, 2, -1.2, 'arab_merchant', 20)
    shelves(c, 4, 10, 3, -10, 'south', ('lantern', 'soul_lantern', 'candle', 'torch', 'glowstone_dust', 'glass_bottle', 'copper_lantern', 'redstone_lamp'), 'dark_oak', 2)
    P(c, 11.98, 2.6, -5, 'mirror', 90, 1.6, on='wall'); P(c, 1.02, 2.4, -5.2, 'mirror', 270, 1.6, on='wall')
    for x, k in ((2, 'lamp_table'), (10.5, 'lamp_table')): P(c, x, 2.5, -.6, k, 0, .8)
    for x in (3, 9.7): P(c, x, 2.5, -.5, 'oil_lamp', 0, .5)
    P(c, 3, 2, -8.6, 'tabouret', 0, 1.1); P(c, 3, 2.77, -8.6, 'lamp_table', 0, .75); P(c, 5.8, 2, -4.6, 'rug_e', 0, 1.1)
    sign(c, 11, 4, -9, 'west', ['灯不熄', '债也不熄'], 'dark_oak', 'yellow')
    # glass cutter
    idoor(c, 3, 2, -11, 'north', 'dark_oak', True, over='orange_stained_glass'); F.table(c, 3, 2, -16, 'south', 3, 1, 'spruce')
    for i, g in enumerate(('red', 'blue', 'yellow', 'lime', 'purple', 'orange', 'light_blue', 'magenta')): F._d(c, 2.3 + (i % 4) * .55, 3.05, -15.7 + (i // 4) * .4, g + '_stained_glass', (.3, .04, .22), i * 27)
    P(c, 4.6, 3.05, -15.5, 'magnifying_glass', 0, .28); c.set(6, 2, -14, 'blast_furnace[facing=west,lit=true]'); c.set(6, 3, -14, 'brick_wall'); c.fill(6, 4, -14, 6, 5, -14, 'brick_wall'); c.set(6, 2, -16, 'barrel[facing=up]'); P(c, 1.6, 2, -13, 'sacks', 90, .8)
    P(c, 3.2, 2, -14.6, 'bentwood_chair', 180); lamp(c, 4, 6, -14.4, 'lamp_star', .6, 13); F.shelf_row(c, 3, 4, -16, 'south', 3, 1, 'spruce', ('glass_pane', 'red_stained_glass_pane', 'blue_stained_glass_pane', 'yellow_stained_glass_pane', 'lime_stained_glass_pane'))
    # store with the apprentice's hammock
    idoor(c, 7, 2, -13, 'east', 'spruce', True); F.barrels(c, 9, 2, -16, 'south', 3, 2); c.set(11, 2, -12, 'barrel[facing=up]'); P(c, 11.5, 3, -11.5, 'oil_lamp'); lit(c, 11, 4, -12, 12); F.hammock(c, 10, 2, -14, 'south', 'white', 4)
    F.crates(c, 8, 2, -12, w=2, d=1, h=1, fill='banana_bunch', chance=1.); sign(c, 11, 4, -13, 'west', ['灯油', '勿近火', '（废话）'], 'spruce', 'white', False)
    # front
    for u in (4, 8): c.fill(u, 2, 1, u, 5, 1, 'smooth_sandstone'); c.set(u, 2, 1, 'mangrove_planks')
    P(c, 12.6, 5.8, 1.75, 'sign_lamp', 90, 1.25); c.sign(4, 4, 2, ['哈利勒', '灯具', '白天也亮'], facing='south', wood='dark_oak', color='yellow', glow=True)
    for x, k in ((1.8, 'lamp_red'), (6.5, 'lamp_amber'), (10.6, 'lamp_blue')): P(c, x + .2, 6.95, 1.5, k, 0, .8, on='ceiling'); lit(c, int(x), 5, 1, 14)


# ================================================================== the goldsmith who buys fish
def jeweller(w):
    c = w.frame(-42, 69, -117, 0); W, D, H = 11, 18, 11; sch = 'ocre'
    shell(c, W, D, H, sch, .25); c.fill(0, 6, 0, 10, 6, 0, 'smooth_sandstone'); cornice(c, W, 6, 'sandstone'); cornice(c, W, 11, 'sandstone'); flat_roof(c, W, D, H, sch, 'solid', 's')
    room(c, 1, -8, 9, -2, 2, 4, 'brown_terracotta', 'dark_oak_planks', 'stripped_dark_oak_log', 'yellow_terracotta', 'tiles:check', 'dark_oak_planks', 'dark_oak', 3)
    room(c, 1, -16, 5, -10, 2, 4, 'packed_mud', 'bricks', None, None, 'bricks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 7, -16, 9, -10, 2, 4, 'gray_terracotta', 'polished_deepslate', None, None, 'polished_deepslate', 'polished_deepslate', None)
    front_door(c, 7, 1, 3, sch, 'lattice', True, 'dark_oak'); A.window_reja(c.frame(2, 3, 0), 3, 2, sch, 'iron', True, False); window_in(c, 2, 3, 3, 2); c.fill(2, 3, -1, 4, 3, -1, 'dark_oak_slab')
    P(c, 3.5, 3.5, -.5, 'jewels', 0, .8); P(c, 2.6, 3.5, -.4, 'goldfish', 0, .2); lit(c, 3, 4, -1, 13)
    # caged counter
    F.counter(c, 4, 2, -5, 'south', w=6, wood='dark_oak', glass=(-1, 0)); c.fill(1, 3, -5, 7, 5, -5, 'iron_bars'); c.clear(4, 3, -5, 5, 3, -5); c.fill(8, 2, -5, 8, 5, -5, 'iron_bars'); c.set(9, 2, -5, 'spruce_fence_gate[facing=north,open=true]'); c.fill(9, 4, -5, 9, 5, -5, 'iron_bars'); c.set(8, 2, -5, 'dark_oak_planks')
    P(c, 5.0, 3.05, -4.55, 'scales', 180, .5)
    F.table(c, 4, 2, -7, 'south', 3, 1, 'dark_oak'); P(c, 3.8, 3.05, -6.5, 'jewels', 180, .7); P(c, 5.0, 3.05, -6.5, 'ledger', 180); person(c, 4.6, 2, -5.7, 'arab_merchant', 0)
    for i in range(7): P(c, 2.1 + (i % 4) * .42, 3.05, -6.75 + (i // 4) * .35, 'goldfish', 30 * i, .15)
    F.safe(c, 1, 2, -8, 'south'); P(c, 1.5, 3.25, -7.5, 'candlestick'); shelves(c, 3, 7, 4, -8, 'south', ('gold_nugget', 'gold_ingot', 'clock', 'emerald', 'amethyst_shard', 'raw_gold', 'lapis_lazuli', 'compass'), 'dark_oak', 1, fill=.8)
    P(c, 9.4, 2, -3, 'bentwood_chair', 90); P(c, 9.5, 2, -1.8, 'umbrella_closed', 20); P(c, 5.6, 2, -3, 'rug_d', 90, .85)
    lamp(c, 3, 6, -3.2, 'lamp_amber', .6); lamp(c, 5.5, 6, -6.6, 'chandelier', .7, 14)
    sign(c, 9, 4, -3, 'west', ['收：小金鱼', '付：金币', '不问用途'], 'dark_oak', 'yellow'); sign(c, 1, 4, -3, 'east', ['金币做成鱼', '鱼卖成金币', '他又来了'], 'dark_oak', 'yellow')
    # furnace room; the one he could not melt
    idoor(c, 2, 2, -9, 'north', 'spruce', True); c.fill(1, 2, -16, 3, 2, -16, 'bricks'); c.set(2, 2, -16, 'blast_furnace[facing=south,lit=true]'); c.fill(1, 3, -16, 3, 3, -16, S('brick_slab')); c.fill(1, 4, -16, 3, 5, -16, 'bricks'); c.set(1, 3, -16, 'bricks'); c.set(3, 3, -16, 'bricks'); c.set(2, 3, -16, 'air'); c.set(2, 3, -16, S('brick_slab', type='bottom')); lit(c, 2, 4, -15, 9)
    c.set(2, 4, -16, S('brick_stairs', facing='north', half='top')); c.goldfish(2.5, 3.68, -15.4);                     # in the mouth of the furnace, where he left it
    c.set(5, 2, -14, 'anvil[facing=east]'); c.set(5, 2, -16, 'water_cauldron[level=2]'); F.table(c, 5, 2, -10, 'north', 2, 1, 'spruce'); P(c, 5.0, 3.05, -9.5, 'goldfish_unfinished', 180)
    P(c, 1.02, 3.2, -13, 'toolboard', 270, .75, on='wall'); P(c, 4.4, 2, -12.4, 'bentwood_chair', 150); lantern(c, 3, 5, -13); P(c, 5.4, 2, -11.9, 'sacks', 270, .6)
    sign(c, 4, 4, -16, 'south', ['熔到第十七条', '手软了'], 'spruce', 'white', False)
    # strongroom with the stair
    idoor(c, 6, 2, -12, 'east', 'dark_oak', True); steps(c, 9, 2, -10, 'north', 5, 'polished_deepslate_stairs', 1, 'polished_deepslate'); F.trunk(c, 7, 2, -16, 'south', 'chest', ['{Slot:%db,id:"minecraft:gold_nugget",count:64}' % i for i in range(5)]); c.set(8, 2, -16, 'barrel[facing=up]'); P(c, 8.5, 3, -15.5, 'money_bundle'); P(c, 7.4, 2, -14.4, 'trunk_stack', 270, .7); lit(c, 7, 4, -11, 11); lantern(c, 7, 5, -13)
    # upstairs
    room(c, 1, -8, 9, -2, 7, 4, 'light_gray_terracotta', 'dark_oak_planks', None, 'yellow_terracotta', framed('spruce_planks', 'dark_oak_planks'), 'spruce_planks', 'dark_oak', 3); room(c, 1, -16, 6, -10, 7, 4, 'terracotta', 'spruce_planks', None, 'white_terracotta', 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 8, -16, 9, -10, 7, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', None)
    steps(c, 9, 2, -10, 'north', 5, 'polished_deepslate_stairs', 1, 'polished_deepslate'); idoor(c, 7, 7, -15, 'west', 'spruce', True); idoor(c, 3, 7, -9, 'south', 'dark_oak', True); lit(c, 8, 9, -13, 10)
    for u in (2, 7): shutters(c, u, 8, 1, 2, sch, True, flowers='fern')
    A.door(c.frame(4, 7, 0), 2, 3, sch, 'glass', 'slab', False, True); c.clear(4, 7, -1, 5, 9, -1); c.fill(3, 6, 1, 6, 6, 1, 'spruce_planks'); c.fill(3, 7, 1, 6, 7, 1, 'iron_bars'); c.fill(4, 6, -1, 5, 6, 0, 'spruce_planks')
    P(c, 1.55, 7, -4.6, 'divan_green', 270, .95); P(c, 3.6, 7, -4.6, 'rug_a', 0, 1.); P(c, 3.4, 7, -4.6, 'tabouret'); P(c, 3.4, 7.55, -4.6, 'tray'); F.sideboard(c, 7, 7, -8, 'south', 'dark_oak', 3, True); P(c, 9.3, 7, -3.4, 'tabouret', 0, 1.); P(c, 9.3, 7.7, -3.4, 'gramophone', 90); P(c, 9.98, 8.2, -5.6, 'dial', 90, .5, on='wall'); lamp(c, 5, 11, -4.6, 'chandelier', .8, 15)
    c.painting(1, 9, -7, 'east', 'minecraft:plant')
    F.bed_simple(c, 3, 7, -16, 'south', 'white', 'brown', 'spruce'); P(c, 5.0, 7, -11.8, 'rug_f', 0, .9); c.set(5, 7, -16, 'barrel[facing=up]'); P(c, 5.5, 8, -15.5, 'oil_lamp'); lit(c, 5, 9, -16, 12); P(c, 1.5, 7, -11.6, 'commode', 270, .85)
    P(c, 1.5, 7.77, -11.4, 'ledger', 270, .4); F._d(c, 3.5, 7.02, -13.4, 'spruce_trapdoor[facing=north]', (.8, .5, .8), 12); lamp(c, 3.6, 11, -12.6, 'lamp_green', .6, 12)
    # front
    P(c, 0.4, 5.6, 1.75, 'sign_ring', 90, 1.2); A.lamp_wall(c.frame(10, 7, 0), 'aceite'); c.sign(6, 4, 1, ['哈比布', '金银首饰', '论克'], facing='south', wood='dark_oak', color='yellow', glow=True)


def build(w): sweets(w); coffee(w); bath(w); yard(w); lamps(w); jeweller(w)
