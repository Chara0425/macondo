"""South side of the second leg (fronts at z=-107 look north) and the market stalls along the church.
Local frames: front wall z=0, lot runs back to -z, +x runs west, floor block y=1, first air y=2."""
import math

from . import arch as A, furn as F
from .blocks import S
from .turks_kit import *
from .turks_north import shell, flat_roof, cornice, front_door, shutters


# ================================================================== hardware, with what lies under it
def hardware(w):
    c = w.frame(-53, 69, -107, 2); W, D, H = 14, 16, 8; sch = 'cal_tierra'
    shell(c, W, D, H, sch, .35, 'brick', free='w')
    room(c, 1, -7, 12, -2, 2, 5, 'bricks', 'stripped_spruce_log', None, None, 'spruce_planks', 'spruce_planks', 'stripped_dark_oak_log', 3)
    room(c, 1, -14, 7, -9, 2, 5, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 9, -14, 12, -9, 2, 5, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    # stepped gable
    for i, (a, b) in enumerate(((1, 12), (3, 10), (5, 8))): c.fill(a, 9 + i, 0, b, 9 + i, 0, 'bricks'); c.set(a, 10 + i, 0, 'smooth_sandstone_slab'); c.set(b, 10 + i, 0, 'smooth_sandstone_slab'); c.fill(a, 9 + i, 1, b, 9 + i, 1, 'air')
    c.fill(5, 12, 0, 8, 12, 0, 'smooth_sandstone_slab'); A.window_round(c.frame(5, 8, 0), sch, 'yellow_stained_glass_pane')
    ro = A.roof(c, [(-1, -16, 14, -1)], 9, 'zinc_rojo', .25, lean='s', ridge=None)
    c.fill(0, 9, -15, 0, 9, -1, 'bricks'); c.fill(13, 9, -15, 13, 9, -1, 'bricks')
    c.clear(5, 2, -1, 8, 5, 0); A._surround(c.frame(5, 2, 0), 4, 4, A.fam('sandstone')); archway(c, 5, 8, 0, 2, 4, 'smooth_sandstone'); c.fill(5, 1, -1, 8, 1, 0, 'stone_bricks')
    for x, f in ((5, 'east'), (8, 'west')):
        for z in (-1,): [c.set(x, y, z, S('spruce_trapdoor', facing=f, open=True)) for y in (2, 3, 4)]
    for u in (1, 10): A.window_reja(c.frame(u, 3, 0), 3, 2, sch, 'iron', True, False); window_in(c, u, 3, 3, 2)
    # shop
    F.counter(c, 9, 2, -5, 'south', w=4, wood='spruce'); P(c, 8.6, 3.05, -4.5, 'scales', 180, .55); P(c, 10.4, 3.05, -4.5, 'register', 0, .55); P(c, 9.6, 3.05, -4.6, 'signal_lamp'); person(c, 9.4, 2, -5.8, 'arab_merchant', 0, hat=False)
    P(c, 9, 3.2, -6.98, 'toolboard', 0, 1.1, on='wall'); P(c, 5.6, 3.0, -6.98, 'toolboard', 0, 1.1, on='wall'); P(c, 3.0, 6.7, -3.4, 'pots', 0, 1., on='ceiling'); P(c, 6.4, 6.7, -5.8, 'pots', 20, .9, on='ceiling'); P(c, 1.02, 3.0, -4.4, 'toolboard', 270, .9, on='wall')
    F.barrels(c, 3, 2, -7, 'south', 4, 2); F.field_tools(c, 1, 2, -6, 'east', 2); c.set(1, 2, -2, 'anvil[facing=north]'); c.set(2, 2, -2, 'cauldron'); c.set(12, 2, -2, 'composter'); c.set(12, 2, -3, 'barrel[facing=up]'); P(c, 12.5, 3, -2.5, 'pickaxe', 90, .8); P(c, 4.8, 2, -3.2, 'chamberpot_stack', 30, .7); c.set(12, 2, -7, 'grindstone[face=floor,facing=south]')
    for x, z in ((2, -4), (7, -3), (11, -5)): lantern(c, x, 6, z)
    for x, L in ((4, 2), (5, 1), (11, 2), (12, 1)): c.fill(x, 7 - L, -3 if x < 6 else -6, x, 6, -3 if x < 6 else -6, 'iron_chain')
    sign(c, 12, 3, -4, 'west', ['钉子论斤', '铁链论步', '铁砧自己搬'], 'spruce', 'yellow'); lit(c, 6, 5, -5, 9)
    # racks
    gap(c, 3, -8, 4, -8, 2, 3, 'spruce_planks'); 
    for z in (-10, -12):
        c.fill(2, 2, z, 5, 2, z, S('spruce_slab', type='top')); c.fill(2, 4, z, 5, 4, z, S('spruce_slab', type='top')); c.fill(1, 2, z, 1, 5, z, 'stripped_spruce_log'); c.fill(6, 2, z, 6, 5, z, 'stripped_spruce_log')
        for x, n, k in ((2.6, 'oil_lamp', .5), (3.2, 'oil_lamp', .45), (4.2, 'last', .5), (5.2, 'compass_box', .4)):
            P(c, x, 3.0, z + .5, n, 180 if z == -10 else 0, k)
        c.set(3, 5, z, 'cauldron'); c.set(4, 5, z, 'lantern'); c.set(5, 5, z, 'decorated_pot') if z == -12 else c.set(2, 5, z, 'lantern'); c.set(3, 3, z, 'air')
    F.crates(c, 6, 2, -14, w=2, d=2, h=2, chance=.4); F.sack(c, 1.6, 2, -13.4, 'coal'); F.sack(c, 2.5, 2, -13.6, 'closed'); F.sack(c, 3.3, 2, -13.4, 'salt'); lantern(c, 4, 6, -11); lit(c, 6, 5, -9, 9)
    # way down
    idoor(c, 10, 2, -8, 'north', 'spruce', True); idoor(c, 8, 2, -11, 'east', 'spruce', False)
    cellar(c)
    P(c, 11.6, 2, -9.0, 'umbrella_closed', 0) ; c.sign(12, 4, -13, ['地窖', '灯火止步', '好奇也止步'], facing='west', wood='spruce', color='red', glow=True); lantern(c, 10, 6, -12)
    P(c, 7.0, 6.2, 1.9, 'sign_hammer', 90, 1.4); c.sign(4, 4, 1, ['铁器行', '从马蹄铁', '到船锚'], facing='south', wood='spruce', color='yellow', glow=True); A.lamp_wall(c.frame(9, 5, 0), 'aceite')
    P(c, 10.4, 1.5, 1.7, 'pickaxe', 0, 1.) ; c.set(12, 2, 1, 'cauldron') if c.is_air(12, 2, 1) else None


def cellar(c):
    """Under the hardware shop: lamp oil, dynamite against vultures, and behind the barrels what the liberals left."""
    c.fill(0, -4, -15, 13, 0, -3, 'cobblestone'); r = room(c, 1, -14, 12, -4, -3, 4, 'cobblestone', 'mossy_cobblestone', None, None, 'packed_mud', None, None); c.mix(1, -4, -14, 12, -4, -4, {'packed_mud': 5, 'coarse_dirt': 2, 'gravel': 1})
    for x in (4, 8): c.fill(x, -3, -14, x, 0, -14, 'stone_bricks'); c.fill(x, -3, -9, x, -1, -9, 'cobblestone_wall'); c.fill(x, 0, -14, x, 0, -4, 'stripped_spruce_log[axis=z]')
    steps(c, 11, -3, -9, 'north', 5, 'cobblestone_stairs', 1, 'cobblestone', 4); c.clear(11, 2, -14, 11, 4, -9); c.fill(10, 2, -13, 10, 2, -10, 'spruce_fence'); c.clear(11, 1, -13, 11, 1, -10); c.set(11, 1, -13, S('cobblestone_stairs', facing='north'))
    c.fill(5, -3, -14, 7, -2, -14, 'barrel[facing=south]'); c.fill(1, -3, -14, 3, -3, -14, 'barrel[facing=south]'); c.fill(2, -2, -14, 3, -2, -14, 'barrel[facing=south]')
    F.crates(c, 1, -3, -8, w=2, d=2, h=1)
    for x in (0, 1, 2): F._d(c, 1.4 + .32 * x, -2, -7.4, 'red_terracotta', (.12, .3, .12)); F._d(c, 1.4 + .32 * x, -2, -6.8, 'red_terracotta', (.12, .3, .12))
    P(c, 6, -3, -5.6, 'rifles_stack', 20); P(c, 7.4, -3, -5.2, 'rifles_stack', 70); c.fill(4, -3, -6, 4, -2, -4, 'barrel[facing=west]'); c.set(5, -3, -8, 'barrel[facing=up]'); P(c, 8.6, -3, -4.8, 'trunk_stack', 180, .8); c.painting(6, -1, -4, 'north', 'macondo:wanted_liberals')
    c.set(6, 0, -7, S('lantern', hanging=True)); c.set(2, 0, -11, S('lantern', hanging=True)); c.set(10, 0, -6, S('lantern', hanging=True)); c.sign(3, -1, -13, ['炸药', '佩特拉家的货', '勿凑近读'], facing='south', wood='spruce', color='red', glow=True) if c.name(3, -1, -14) != 'air' else c.sign(1, -1, -10, ['炸药', '佩特拉家的货', '勿凑近读'], facing='east', wood='spruce', color='red', glow=True)
    c.set(12, -3, -4, 'cobweb'); c.set(1, 0, -14, 'cobweb'); P(c, 9.6, -3, -12, 'scorpion', 40, .16)


# ================================================================== macaws against clocks
def barter(w):
    c = w.frame(-67, 69, -107, 2); W, D, H = 11, 16, 8; sch = 'naranja'
    shell(c, W, D, H, sch, .4)
    room(c, 1, -9, 9, -2, 2, 5, 'yellow_terracotta', 'stripped_warped_hyphae', None, 'lime_glazed_terracotta', framed('jungle_planks', 'spruce_planks'), 'spruce_planks', 'jungle', 3); room(c, 1, -14, 5, -11, 2, 4, 'white_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 2); room(c, 7, -14, 9, -11, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', None)
    c.clear(1, 2, -1, 9, 5, 0); archway(c, 1, 3, 0, 2, 4, 'smooth_sandstone', depth=2); archway(c, 4 + 1, 9, 0, 2, 4, 'smooth_sandstone', depth=2); c.fill(4, 2, -1, 4, 5, 0, 'smooth_sandstone'); c.fill(1, 1, -1, 9, 1, 0, 'polished_granite'); c.fill(6, 2, 0, 9, 2, 0, 'jungle_slab')
    # the cage: a room of copper bars with a tree in it
    for x in range(1, 5):
        for z in range(-9, -5):
            if x == 4 or z == -6: c.fill(x, 2, z, x, 6, z, 'waxed_copper_bars')
    c.fill(1, 2, -9, 1, 5, -9, 'jungle_log'); c.set(2, 5, -9, 'jungle_log[axis=x]'); c.set(1, 5, -8, 'jungle_log[axis=z]'); c.set(2, 4, -8, 'air')
    for p in ((2, 6, -9), (3, 6, -9), (1, 6, -8), (2, 6, -8), (3, 5, -9), (1, 6, -7)): c.set(*p, 'jungle_leaves[persistent=true]')
    c.set(3, 2, -8, 'water_cauldron[level=1]'); c.fill(1, 1, -9, 3, 1, -7, 'packed_mud'); c.set(1, 2, -7, 'potted_jungle_sapling')
    for i, (x, y, z) in enumerate(((2.4, 6, -8.4), (3.4, 3.0, -7.6), (1.5, 6 - 1.0 + 1.0, -7.4), (2.6, 2, -7.4), (2.3, 5.99, -8.7))):
        if i in (1, 3): c.animal(x, 2 if i == 3 else 3, z, 'parrot', 40 * i, '{Variant:%d,Sitting:1b}' % (i % 5))
    # perches for trade, clocks for trade
    for x, z, k, yw in ((5.8, -8.2, 'macaw_perch', 20), (7.3, -8.4, 'birdstand', 0), (8.8, -8, 'macaw_perch', 340), (8.9, -4.8, 'birdstand', 80)): P(c, x, 2, z, k, yw)
    for x, y, k in ((5.6, 4.2, 'cuckoo_clock'), (6.7, 4.6, 'wall_clock'), (7.8, 4.1, 'cuckoo_clock'), (8.9, 4.5, 'wall_clock')): P(c, x, y, -8.98, k, 0, None, on='wall')
    F.counter(c, 6, 2, -5, 'south', w=3, wood='jungle'); P(c, 5.4, 3.05, -4.5, 'necklaces', 0, .4); P(c, 6.4, 3.05, -4.5, 'cuckoo_clock', 0, .35); P(c, 7.4, 3.05, -4.5, 'ledger', 180, .4); person(c, 6.4, 2, -5.8, 'arab_merchant', 0); person(c, 6.2, 2, -3.0, 'visitacion', 180)
    P(c, 7.0, 2.5, .45, 'necklaces', 0, .6); P(c, 8.6, 2.5, .45, 'jewels', 0, .6); P(c, 1.7, 6.95, -3.4, 'bird_cage_tall', 0, .8, on='ceiling'); P(c, 3.2, 6.95, -4.6, 'bird_cage_small', 30, None, on='ceiling'); P(c, 7.6, 6.95, -6.6, 'bird_cage_tall', 0, .7, on='ceiling'); P(c, 5.2, 6.95, -7.0, 'bird_cage_small', 60, None, on='ceiling'); P(c, 5.6, 2, -3.0, 'rug_c', 90, .7)
    lamp(c, 5.4, 7, -3, 'lamp_green', .7); lamp(c, 8.6, 7, -4, 'lamp_amber', .7); lit(c, 3, 5, -5, 10); sign(c, 9, 4, -4, 'west', ['金刚鹦鹉', '一只换一钟', '红的蓝的同价'], 'jungle', 'yellow')
    idoor(c, 5, 2, -10, 'north', 'jungle', True); P(c, 1.6, 2, -12.4, 'divan_green', 270, .85); P(c, 4.4, 2, -13.5, 'commode', 0, .8); P(c, 3.2, 2, -12.2, 'tabouret', 0, .8); P(c, 3.2, 2.55, -12.2, 'tray', 0, .4); lamp(c, 3, 6, -12.4, 'lamp_red', .55, 13); P(c, 2.4, 3.4, -13.98, 'hang_f', 0, .6, on='wall')
    idoor(c, 6, 2, -13, 'east', 'spruce', True); P(c, 8.4, 2, -13.2, 'crate_toys', 0, .9); F.sack(c, 7.7, 2, -11, 'maize'); F.sack(c, 8.6, 2, -10.7, 'beans'); P(c, 9.98, 3.2, -12.0, 'cuckoo_clock', 90, None, on='wall'); lantern(c, 8, 5, -12); c.set(9, 2, -14, 'hay_block'); F._d(c, 9.4, 3, -13.5, 'turtle_egg[eggs=3]', .9)
    ro = A.roof(c, [(-1, -16, 11, 1)], 9, 'zinc', .5, 'ew', eave='spruce', ridge=None); gables(c, ro, (('w', 0), ('e', 10)), -15, 0, 9, 'jungle_planks')
    P(c, 4.5, 6.2, 1.9, 'sign_bird', 90, 1.35); c.sign(4, 4, 1, ['以物易物', '鸟换钟', '钟不换鸟'], facing='south', wood='jungle', color='yellow', glow=True); P(c, 7.6, 1.5, 1.8, 'macaw_perch', 10); P(c, 2.0, 7.0, 1.5, 'bird_cage_tall', 0, .8, on='ceiling'); P(c, 6.8, 7.0, 1.5, 'bird_cage_small', 0, .7, on='ceiling')


# ================================================================== shoes
def shoes(w):
    c = w.frame(-78, 69, -107, 2); W, D, H = 10, 16, 11; sch = 'rosa'
    shell(c, W, D, H, sch, .45); c.fill(0, 6, 0, 9, 6, 0, 'smooth_quartz'); cornice(c, W, 6); cornice(c, W, 11); flat_roof(c, W, D, H, sch, 'solid', 's', 3)
    room(c, 1, -8, 8, -2, 2, 4, 'white_terracotta', 'mangrove_planks', None, 'red_terracotta', framed('spruce_planks', 'mangrove_planks'), 'spruce_planks', 'dark_oak', 3); room(c, 1, -14, 8, -10, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'bricks', 'spruce_planks', 'stripped_spruce_log', 3)
    room(c, 1, -8, 8, -2, 7, 4, 'light_blue_terracotta', 'mangrove_planks', None, 'white_terracotta', 'spruce_planks', 'spruce_planks', 'dark_oak', 3); room(c, 1, -14, 8, -10, 7, 4, 'brown_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    showwin(c, 1, 3, wood='mangrove', fan='red_stained_glass_pane'); front_door(c, 6, 2, 3, sch, 'glass', True, 'mangrove'); [shutters(c, u, 8, 1, 2, sch, True, flowers='fern' if u == 2 else None) for u in (2, 7)]
    P(c, 1.7, 2.5, -.5, 'boots', 0, .55); P(c, 3.0, 2.5, -.5, 'slippers', 20, .5); P(c, 3.6, 2.5, -.6, 'pumps', 0, .5); lit(c, 2, 4, -1, 13)
    P(c, 1.55, 2, -5.0, 'slipper_rack', 270, 1.05); P(c, 1.55, 2, -7.0, 'slipper_rack', 270, 1.0); F.table(c, 4, 2, -7, 'south', 3, 1, 'spruce'); P(c, 3.6, 3.05, -6.5, 'last', 0, .55); P(c, 4.7, 3.05, -6.5, 'boots', 10, .5); P(c, 5.5, 3.05, -6.6, 'oil_lamp', 0, .32); P(c, 4.4, 2, -7.6, 'bentwood_chair', 0); person(c, 4.4, 2.47, -7.5, 'arab_merchant', 0, sit=True, hat=False); lit(c, 5, 4, -7, 12)
    shelves(c, 3, 7, 4, -8, 'south', ('leather_boots', 'leather', 'iron_boots', 'golden_boots', 'string', 'rabbit_hide', 'leather_horse_armor'), 'mangrove', 1); P(c, 8.98, 2.8, -4, 'mirror', 90, 1., on='wall'); F.bench(c, 8, 2, -6, 'west', 2, 'waiting', 'oak'); P(c, 4.4, 2, -4, 'rug_d', 0, .9); lamp(c, 4.4, 6, -4, 'lamp_red', .7); sign(c, 8, 4, -7, 'west', ['鞋大一号', '路短一里'], 'mangrove', 'yellow')
    # workshop: the biggest boots in the country, never called for
    idoor(c, 2, 2, -9, 'north', 'spruce', True); P(c, 6.4, 2, -11.4, 'boots', 330, 1.9); c.sign(6, 4, -14, ['长子的靴子', '五十二码', '还没来取'], facing='south', wood='spruce', color='white'); steps(c, 1, 2, -14, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); P(c, 1.02, 3.4, -11, 'toolboard', 270, .7, on='wall'); c.set(8, 2, -14, 'barrel[facing=up]'); F._d(c, 3.6, 2.02, -11.4, 'brown_carpet', (1.2, .4, .8), 20); F._d(c, 4.5, 2.03, -10.8, 'red_carpet', (.7, .4, .5), 60); c.set(8, 2, -10, 'cauldron'); lantern(c, 5, 5, -12); P(c, 8.98, 3.6, -12, 'drape_b', 90, .5, on='wall')
    # upstairs: one room for five, thirty left shoes in the loft
    F.bed_brass(c, 2, 7, -8, 'south', 'white', 'red'); F.crib(c, 5, 7, -8, 'south', 'yellow', False); P(c, 8.4, 7, -5.4, 'commode', 90, .85); P(c, 4.4, 7, -4.4, 'rug_b', 90, .9); P(c, 4.4, 7, -4.2, 'tabouret', 0, .9); P(c, 4.4, 7.62, -4.2, 'chess_board', 15, .28); P(c, 7.4, 7, -2.8, 'sewing_machine', 180, .8); lamp(c, 4.4, 11, -4.6, 'lamp_amber', .7); c.painting(7, 9, -8, 'south', 'macondo:saint_b')
    steps(c, 1, 2, -14, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); idoor(c, 7, 7, -9, 'south', 'spruce', True); 
    for i in range(7): F._i(c, 3.4 + (i * 1.7) % 4.6, 7.02, -12.6 + (i * .9) % 2.2, 'leather_boots', .5, 50 * i, True)
    P(c, 7.4, 7, -13.4, 'slipper_rack', 0, .9); c.set(1, 7, -10, 'barrel[facing=up]'); P(c, 1.5, 8, -9.5, 'candlestick'); lit(c, 2, 9, -11, 9); lantern(c, 6, 10, -12); c.sign(8, 9, -11, ['右脚的', '还在路上'], facing='west', wood='spruce', color='white'); c.fill(2, 7, -13, 5, 7, -13, 'spruce_fence')
    P(c, 5.0, 5.9, 1.75, 'sign_shoe', 90, 1.25); c.sign(4, 4, 1, ['鞋匠', '走多远', '自己负责'], facing='south', wood='mangrove', color='yellow', glow=True); P(c, 2.5, 5.5, 1.04, 'awning_red', 0, 1.1, on='wall'); A.lamp_wall(c.frame(8, 5, 0), 'aceite')


# ================================================================== spices, water pipes, a kitchen under the sky
def spices(w):
    c = w.frame(-88, 69, -107, 2); W, D, H = 12, 16, 7; sch = 'ocre'
    shell(c, W, D, H, sch, .45); cornice(c, W, 7, 'sandstone')
    room(c, 1, -8, 10, -2, 2, 4, 'orange_terracotta', 'dark_oak_planks', None, 'yellow_glazed_terracotta', 'bricks', 'dark_oak_planks', 'dark_oak', 3); room(c, 8, -14, 10, -10, 2, 4, 'red_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', None)
    c.clear(1, 2, -14, 6, 12, -10); c.fill(1, 1, -14, 6, 1, -10, 'polished_granite'); c.mix(1, 1, -14, 6, 1, -10, {'polished_granite': 3, 'bricks': 2, 'packed_mud': 1})
    for u in (1, 7): c.clear(u, 2, -1, u + 3, 5, 0); archway(c, u, u + 3, 0, 2, 4, 'smooth_sandstone', depth=2); c.fill(u, 1, -1, u + 3, 1, 0, 'bricks'); 
    c.fill(7, 2, 0, 10, 2, 0, 'dark_oak_slab'); c.fill(7, 2, -1, 10, 2, -1, 'dark_oak_slab'); c.fill(5, 2, 0, 6, 5, 0, 'smooth_sandstone')
    P(c, 8.0, 2.5, -.2, 'spices', 0, 1.); P(c, 9.9, 2.5, -.3, 'sacks', 0, .75); P(c, 5.6, 2, -4.6, 'rug_a', 90, .95)
    F.table(c, 5, 2, -7, 'south', 6, 1, 'dark_oak'); P(c, 3.4, 3.05, -6.5, 'spices', 0, .9); P(c, 5.1, 3.05, -6.5, 'spices', 180, .9); P(c, 6.4, 3.05, -6.5, 'scales', 180, .5); P(c, 7.4, 3.05, -6.4, 'tray', 0, .45)
    shelves(c, 5, 8, 3, -8, 'south', (F.bottle(0xc8321a), F.bottle(0xe0a018), F.bottle(0x8a9030), 'cocoa_beans', 'glowstone_dust', 'redstone', 'orange_dye', 'green_dye', 'sugar', 'gunpowder', 'blaze_powder'), 'dark_oak', 2)
    person(c, 8.6, 2, -6.4, 'arab_merchant', 40); P(c, 1.6, 2, -3.4, 'sacks', 90, .95); P(c, 1.7, 2, -5.8, 'sacks', 90, .85); P(c, 10.4, 2, -4.4, 'tabouret', 0, 1.); P(c, 10.4, 2.7, -4.4, 'water_pipe', 90, .6); P(c, 10.4, 2, -5.6, 'water_pipe', 60, .7); P(c, 10.5, 2, -7.4, 'samovar', 60, .8); P(c, 6.4, 5.9, -3.2, 'pots', 0, .8, on='ceiling')
    for x, k in ((3.2, 'red'), (4.0, 'orange'), (4.8, 'red')): F._d(c, x, 4.6, -3.4, k + '_wool', (.12, 1.2, .12)); F._d(c, x, 4.9, -3.4, k + '_terracotta', (.2, .7, .2), 45)
    lamp(c, 3, 6, -5.6, 'lamp_amber', .7); lamp(c, 8.4, 6, -3.8, 'lamp_red', .7); sign(c, 1, 4, -7, 'east', ['胡椒论粒', '藏红花论根', '眼泪白送'], 'dark_oak', 'yellow')
    # patio kitchen
    idoor(c, 4, 2, -9, 'north', 'dark_oak', True); F.hearth(c, 1, 2, -14, 'south'); c.set(4, 2, -14, 'smoker[facing=south,lit=true]'); F.pot(c, 4.5, 3, -13.5, .5); F.table(c, 5, 2, -12, 'south', 2, 1, 'spruce'); P(c, 5.3, 3.05, -11.5, 'fritters', 0, .55); P(c, 6.4, 3.05, -11.5, 'mango_basket', 0, .4); c.set(1, 2, -11, 'water_cauldron[level=3]')
    from . import flora
    x, y, z = c.pt(6, 1, -14); c.w.set(x, y, z, 'dirt'); flora.banana(c.w, x, y, z, 2, False); leaves = ['jungle_leaves', 'azalea_leaves', 'oak_leaves', 'big_dripleaf']; c.replace(8, 2, -14, 10, 5, -10, leaves, 'air'); c.replace(1, 2, -8, 10, 5, -2, leaves, 'air'); A.lamp_wall(A.face(c, 7, 4, -12, 'w'), 'aceite'); c.emit(2, 4, -13.5, 'campfire_cosy_smoke', (.1, 0, .1), .01, 1, 12, 48)
    for x_, k in ((2, 'red'), (3, 'orange'), (5, 'red')): c.set(x_, 6, -14, 'air')
    # his room
    idoor(c, 7, 2, -11, 'east', 'spruce', True); F.bed_simple(c, 10, 2, -14, 'south', 'white', 'orange', 'dark_oak'); P(c, 8.6, 2, -13.4, 'vitrine_scent', 0, .8); solid(c, (8, 2, -14)); P(c, 9.0, 2, -11.2, 'rug_f', 0, .75); lamp(c, 9.4, 6, -11.4, 'lamp_violet', .55, 13); P(c, 10.98, 3.2, -11.4, 'hang_e', 90, .55, on='wall')
    # roof terrace: chillies drying on carpets
    c.fill(1, 7, -8, 10, 7, -1, 'terracotta'); A.parapet(c, 0, -8, 11, 0, 8, sch, 'balustrade', 4, True, 's'); c.fill(0, 8, -15, 0, 8, -1, S('smooth_sandstone_slab')); c.fill(11, 8, -15, 11, 8, -1, S('smooth_sandstone_slab')); c.fill(0, 8, -9, 11, 8, -9, S('smooth_sandstone_slab')); c.fill(8, 7, -14, 10, 7, -10, 'terracotta')
    c.fill(2, 8, -6, 4, 8, -4, 'red_carpet'); c.fill(6, 8, -6, 8, 8, -4, 'orange_carpet')
    P(c, 2.5, 5.7, 1.04, 'awning_gold', 0, 1.35, on='wall'); P(c, 9, 5.7, 1.04, 'awning_gold', 0, 1.35, on='wall'); c.sign(5, 4, 1, ['香料行', '闻一下', '不要钱'], facing='south', wood='dark_oak', color='yellow', glow=True); c.sign(6, 4, 1, ['水烟壶', '抽一口', '要钱'], facing='south', wood='dark_oak', color='yellow', glow=True)


# ================================================================== the family that swam
def swimmers(w):
    """The rain stood up to the shelf for four years, eleven months and two days. They went upstairs and swam down for the customers."""
    c = w.frame(-100, 69, -107, 2); W, D, H = 12, 16, 11; sch = 'celeste'
    shell(c, W, D, H, sch, .65); c.fill(0, 6, 0, 11, 6, 0, 'smooth_quartz'); cornice(c, W, 6)
    room(c, 1, -9, 10, -2, 2, 4, 'light_gray_terracotta', 'mossy_cobblestone', 'green_terracotta', None, 'packed_mud', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 1, -14, 10, -11, 2, 4, 'packed_mud', 'mossy_cobblestone', None, None, 'packed_mud', 'spruce_planks', 'stripped_spruce_log', 3)
    room(c, 1, -7, 6, -2, 7, 4, 'yellow_terracotta', 'warped_planks', None, 'white_terracotta', framed('spruce_planks', 'warped_planks'), 'spruce_planks', 'dark_oak', 3); room(c, 8, -7, 10, -2, 7, 4, 'white_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 2); room(c, 1, -14, 6, -9, 7, 4, 'light_blue_terracotta', 'spruce_planks', None, 'white_terracotta', 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 8, -14, 10, -9, 7, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', None)
    mould(c, 0, 1, -15, 11, 4, 0, .3); c.mix(1, 1, -9, 10, 1, -2, {'packed_mud': 4, 'mud': 2, 'coarse_dirt': 1, 'spruce_planks': 4}); c.replace(0, 1, 0, 11, 3, 0, ['clay', 'light_blue_terracotta', 'cyan_terracotta'], {'green_terracotta': 1, 'cyan_terracotta': 2, 'mud_bricks': 1}, .5)
    front_door(c, 2, 2, 3, sch, 'lattice', True, 'warped'); c.clear(6, 3, -1, 9, 5, 0); c.fill(6, 2, 0, 9, 2, 0, 'spruce_planks'); c.fill(6, 2, -1, 9, 2, -1, S('spruce_slab', type='top')); [shutters(c, u, 8, 1, 2, sch, True, flowers=p) for u, p in ((2, 'fern'), (5, None), (9, 'azalea_bush'))]
    # the shop: everything hangs above the line
    c.fill(1, 4, -9, 10, 4, -9, S('spruce_slab', type='top')); 
    for i, x in enumerate((1.5, 2.5, 3.6, 4.6, 6.4, 7.5, 8.6, 9.6)): P(c, x, 5.0, -8.5, ('jars', 'oil_lamp', 'coffee_pot', 'soup_tureen', 'jars', 'oil_lamp', 'pith_helmet', 'coffee_pot')[i], 0, (.4, .5, .4, .5, .4, .5, .4, .4)[i])
    F.counter(c, 6, 2, -6, 'south', w=4, wood='spruce'); c.set(8, 2, -6, S('spruce_stairs', facing='west', half='top')); P(c, 5.4, 3.05, -5.5, 'scales', 180, .45); P(c, 6.7, 3.05, -5.6, 'ledger', 180, .4); person(c, 5.8, 2, -6.8, 'arab_merchant', 0)
    for x in (2.5, 4.5, 8.4): P(c, x, 5.9, -4.4, ('fish_string', 'pots', 'fish_string')[int(x) % 3], 0, .75, on='ceiling')
    F.sack(c, 9.6, 3.0, -.5, 'rice', .8); F.sack(c, 8.6, 3.0, -.5, 'beans', .8); P(c, 7.0, 3.0, -.5, 'banana_bunch'); P(c, 9.8, 2, -7.4, 'umbrella', 20, .55); c.set(10, 2, -3, 'barrel[facing=up]'); P(c, 10.5, 3, -2.5, 'bread_basket', 60, .4)
    c.fill(1, 4, -7, 1, 4, -5, 'air'); F._d(c, 1.02, 4.0, -5.5, 'cyan_terracotta', (.03, .06, 6.6)); c.sign(1, 4, -5, ['水到这里', '我们游泳', '照常营业'], facing='east', wood='warped', color='white', glow=True); lantern(c, 5, 5, -4); lantern(c, 8, 5, -7) ; lit(c, 2, 4, -8, 6)
    # store with the boat they came back in
    idoor(c, 5, 2, -10, 'north', 'spruce', True); c.w.add_entity_boat = None; c.entity(3.0, 2.0, -11.6, '{id:"minecraft:spruce_boat",Invulnerable:1b,NoGravity:1b}', yaw=80)
    steps(c, 6, 2, -14, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); c.set(1, 2, -14, 'barrel[facing=up]'); P(c, 2.4, 2, -13.6, 'trunk_stack', 0, .7); P(c, 9.4, 2, -10.8, 'sacks', 180, .7); lantern(c, 4, 5, -12); c.set(5, 2, -14, 'brown_mushroom') if c.name(5, 1, -14) != 'air' else None
    # upstairs: table on bricks, pots under the leaks that stopped long ago
    c.fill(3, 7, -5, 4, 7, -5, 'bricks'); c.fill(3, 8, -5, 4, 8, -5, S('spruce_slab')); P(c, 3.6, 8.5, -4.5, 'plate_setting', 0, .4); P(c, 4.6, 8.5, -4.5, 'plate_setting', 90, .4); P(c, 4.1, 8.5, -4.4, 'coffee_pot'); [P(c, x, 7, z, 'bentwood_chair', yw) for x, z, yw in ((2.4, -4.5, 270), (5.6, -4.5, 90), (3.6, -5.8, 0))]
    c.set(1, 7, -7, 'cauldron'); c.set(6, 7, -2, 'water_cauldron[level=1]'); P(c, 1.4, 7, -5.4, 'bedpan', 0, .5); F.sideboard(c, 4, 7, -7, 'south', 'spruce', 3, True); lamp(c, 4, 11, -4.6, 'lamp_blue', .7); c.painting(1, 9, -4, 'east', 'minecraft:sea')
    idoor(c, 7, 7, -4, 'east', 'spruce', True); c.set(10, 7, -5, 'smoker[facing=west,lit=true]'); F.pot(c, 10.5, 8, -4.5, .45); c.set(10, 7, -6, 'barrel[facing=up]'); P(c, 10.5, 8, -5.5, 'bread_basket', 90, .4); F.table(c, 9, 7, -2, 'north', 2, 1, 'spruce'); P(c, 9.0, 8.05, -1.5, 'fritters', 0, .5); P(c, 10.98, 8.6, -3.8, 'pots', 90, .55, on='wall'); lantern(c, 9, 10, -4); shelves(c, 8, 9, 9, -7, 'south', ('cod', 'bowl', 'tropical_fish', 'honey_bottle'), 'spruce')
    idoor(c, 4, 7, -8, 'south', 'spruce', True); F.bed_net(c, 2, 7, -14, 'south', True, 'white', 'light_blue', 'spruce'); F.bed_child(c, 5, 7, -14, 'south', 'lime'); P(c, 3.4, 7, -10.6, 'rug_d', 90, .8); F.wardrobe(c, 6, 7, -10, 'west', 'spruce', ('light_blue', 'gray')); lamp(c, 3.4, 11, -10.6, 'lamp_green', .55, 13); P(c, 1.8, 7, -9.6, 'umbrella', 30, .5); c.sign(6, 9, -12, ['雨停了', '第 1798 天'], facing='west', wood='spruce', color='white')
    steps(c, 6, 2, -14, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); gap(c, 7, -11, 7, -11, 7, 2, 'spruce_planks'); idoor(c, 9, 7, -8, 'south', 'spruce', True); lit(c, 9, 9, -12, 9); lantern(c, 9, 10, -10)
    ro = A.roof(c, [(-1, -16, 12, 1)], 12, 'zinc_rojo', .5, 'ew', eave='spruce', ridge=None); gables(c, ro, (('w', 0), ('e', 11)), -15, 0, 12, 'pale_oak_planks')
    c.sign(4, 4, 1, ['杂货', '雨里没关过', '一天'], facing='south', wood='warped', color='yellow', glow=True); P(c, 8.0, 5.7, 1.04, 'awning_old', 0, 1.3, on='wall'); A.lamp_wall(c.frame(1, 5, 0), 'aceite')


# ================================================================== mouldy cloth
def cloth(w):
    c = w.frame(-112, 69, -107, 2); W, D, H = 13, 16, 7; sch = 'verdemar'; sch = 'oliva'
    shell(c, W, D, H, sch, .8, free='e')
    room(c, 1, -9, 11, -2, 2, 4, 'cyan_terracotta', 'dark_oak_planks', None, 'green_terracotta', 'dark_oak_planks', 'spruce_planks', 'stripped_dark_oak_log', 3); room(c, 1, -14, 5, -11, 2, 4, 'light_gray_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 2); room(c, 7, -14, 11, -11, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'packed_mud', 'spruce_planks', 'stripped_spruce_log', 2)
    mould(c, 0, 1, -15, 12, 5, 0, .38); c.replace(1, 1, -9, 11, 1, -2, 'dark_oak_planks', {'spruce_planks': 2, 'packed_mud': 1, 'moss_block': 1}, .3)
    c.clear(4, 2, -1, 8, 5, 0); archway(c, 4, 8, 0, 2, 4, 'smooth_sandstone', depth=2); c.fill(4, 1, -1, 8, 1, 0, 'spruce_planks'); c.fill(4, 2, 0, 5, 2, 0, 'spruce_slab'); A.window_reja(c.frame(1, 3, 0), 2, 2, sch, 'wood', True, False); window_in(c, 1, 3, 2, 2); shutters(c, 10, 3, 1, 2, sch, 'half')
    # the counter the termites keep
    for x, b in ((3, 'spruce_planks'), (4, S('spruce_stairs', facing='west', half='top')), (5, S('spruce_slab', type='top')), (6, S('spruce_stairs', facing='east')), (7, 'air'), (8, S('spruce_stairs', facing='west', half='top')), (9, 'spruce_planks')): c.set(x, 2, -6, b)
    P(c, 3.5, 3, -5.5, 'bolts_old', 80, .5); P(c, 9.5, 3, -5.4, 'scales', 170, .4); P(c, 7.6, 2, -5.4, 'ants_cluster', 0, .5); P(c, 6.4, 2, -5, 'ants_trail', 30, .6)
    for x, k, s in ((2.2, 'drape_old', 1.1), (5.0, 'drape_old', 1.15), (10.4, 'drape_old', 1.1)): P(c, x, 2.3, -8.98 + .1, k, 0, s, on='wall')
    c.fill(7, 2, -9, 8, 2, -9, 'dark_oak_planks'); P(c, 8.0, 3, -8.5, 'bolts_a', 90, .62); c.fill(7, 3, -8, 8, 3, -8, 'air'); c.sign(7, 5, -9, ['最后一匹红布', '不卖', '看看就好'], facing='south', wood='dark_oak', color='red', glow=True); lit(c, 7, 4, -8, 12)
    P(c, 1.8, 2, -4.2, 'bolts_old', 0, .9); P(c, 10.9, 2, -4.0, 'bolts_old', 10, .95); P(c, 11.0, 2, -7.4, 'dummy_mould', 60, .95); P(c, 3.0, 2, -2.6, 'umbrella', 0, .55); P(c, 9.0, 2, -2.8, 'sewing_machine', 200, .75)
    person(c, 5.4, 2.0, -4.0, 'arab_merchant', 10); lantern(c, 6, 5, -4); lantern(c, 9, 5, -7); c.set(1, 5, -9, 'cobweb'); c.set(11, 5, -2, 'cobweb'); P(c, 1.4, 4.9, -8.9, 'cobweb', 0, 1., on='wall')
    # his corner: dry, small, in order
    idoor(c, 3, 2, -10, 'north', 'spruce', True); F.bed_simple(c, 5, 2, -14, 'south', 'white', 'green', 'spruce'); P(c, 2.0, 2, -13.5, 'commode', 0, .8); P(c, 3.4, 2, -11.8, 'rug_f', 0, .7); P(c, 1.5, 2, -11.5, 'tabouret', 0, .8); P(c, 1.5, 2.55, -11.5, 'tray', 0, .4); lamp(c, 3.4, 6, -12.2, 'lamp_amber', .5, 13); c.painting(1, 4, -12, 'east', 'minecraft:sunset')
    idoor(c, 9, 2, -10, 'north', 'spruce', True); P(c, 8.2, 2, -13.4, 'rolls', 0, .85); P(c, 10.6, 2, -13.2, 'bolts_old', 0, .9); P(c, 11.0, 2, -11.6, 'trunk_stack', 90, .7); lantern(c, 9, 5, -12); c.set(7, 5, -14, 'cobweb')
    ro = A.roof(c, [(-1, -16, 13, 1)], 8, ['exposed_copper', 'granite', 'exposed_copper', 'polished_granite_', 'mud', 'exposed_copper', 'granite', 'tuff_'], .5, 'ew', eave='spruce', ridge=None); gables(c, ro, (('w', 0), ('e', 12)), -15, 0, 8, 'cal', sch, .85)
    c.sign(3, 5, 1, ['布庄', '原价', '一九零几年的'], facing='south', wood='spruce', color='white', glow=True); P(c, 6.5, 5.7, 1.04, 'awning_old', 0, 1.7, on='wall'); P(c, 9.4, 1.5, 1.8, 'wicker_rocking_chair', 10, .8); A.lamp_wall(c.frame(9, 5, 0), 'aceite')


# ================================================================== the shop that did not swim
def ruin(w):
    from . import flora
    c = w.frame(-125, 69, -107, 2); W, D = 9, 16; r = c.w.rng; sch = 'coral'
    c.fill(0, 1, -15, 8, 1, 0, 'packed_mud'); c.mix(1, 1, -14, 7, 1, -1, {'moss_block': 3, 'packed_mud': 3, 'mud': 2, 'spruce_planks': 2, 'grass_block': 3})
    for x0, z0, x1, z1, s in ((0, 0, 8, 0, 's'), (0, -15, 8, -15, 'n'), (0, -15, 0, 0, 'w'), (8, -15, 8, 0, 'e')): A.wall(c, x0, z0, x1, z1, 1, 7, 'cal', sch, .95, s)
    mould(c, 0, 1, -15, 8, 6, 0, .4)
    for x in range(9):
        for z in range(-15, 1):
            if x in (0, 8) or z in (0, -15):
                h = 3.2 + 2.6 * math.sin(x * .9 + 1) + 1.8 * math.sin(z * .7) + (2.5 if (x in (0, 8) and z in (0, -15)) else 0)
                c.clear(x, max(3, int(h)) + 1, z, x, 12, z)
    c.clear(3, 2, 0, 5, 7, 0); c.set(2, 4, 0, 'stripped_spruce_log'); c.line((1, 6, -14), (6, 2, -8), 'stripped_spruce_log'); c.line((7, 5, -5), (7, 2, -10), 'stripped_spruce_log[axis=z]')
    for x, z, s in ((2, -4, 'red_tulip'), (3, -6, 'poppy'), (5, -5, 'red_tulip'), (6, -7, 'poppy'), (4, -8, 'red_tulip'), (2, -10, 'fern'), (6, -12, 'short_grass'), (5, -3, 'fern'), (3, -12, 'poppy'), (6, -3, 'short_grass'), (1, -7, 'fern'), (3, -9, 'red_tulip'), (5, -10, 'poppy')):
        c.set(x, 1, z, 'grass_block'); c.is_air(x, 2, z) and c.set(x, 2, z, s)
    # a mule's bones where the counter was
    F._d(c, 4.2, 2.0, -6.4, 'bone_block[axis=x]', (1.5, .16, .16), 30)
    for i in range(5):
        for s in (-1, 1): F._d(c, 3.75 + .22 * i + .1 * s, 2.0, -6.1 - .13 * i + s * .22, 'bone_block', (.06, .42, .06), 30, 14 * s)
    F._d(c, 5.1, 2.0, -7.0, 'bone_block[axis=z]', (.24, .24, .42), 10); P(c, 6.4, 2, -13.2, 'dummy_bare', 330, .95); P(c, 1.7, 2, -13.4, 'bolts_old', 40, .8)
    X, Y, Z = c.pt(6, 1, -10); flora.bush(c.w, X, Y, Z); c.sign(6, 4, 0, ['本店', '不会游泳'], facing='south', wood='spruce', color='white') if c.name(6, 4, 0) == 'air' and not c.is_air(6, 4, -1) else c.sign(6, 3, 1, ['本店', '不会游泳'], facing='south', wood='spruce', color='white')
    lantern(c, 4, 2, -13, False); c.animal(5.4, 2, -11.2, 'chicken', 200, '{variant:"minecraft:warm",EggLayTime:999999}')
    X0, Y0, Z0 = c.pt(8, 2, 1); X1, Y1, Z1 = c.pt(0, 6, 1); flora.wall_vines(c.w, flora.wall_cells(c.w, min(X0, X1), Y0, Z0, max(X0, X1), Y1, Z0, 'north'), .45, 3)


# ================================================================== the last lamp before the lane
def last(w):
    c = w.frame(-134, 69, -107, 2); W, D, H = 10, 16, 7; sch = 'cal_verde'
    shell(c, W, D, H, sch, .7, free='e')
    room(c, 1, -7, 8, -2, 2, 4, 'brown_terracotta', 'spruce_planks', None, 'green_terracotta', 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 1, -14, 4, -9, 2, 4, 'white_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 2); room(c, 6, -14, 8, -9, 2, 4, 'packed_mud', 'cobblestone', None, None, 'bricks', 'spruce_planks', None)
    mould(c, 0, 1, -15, 9, 4, 0, .25)
    front_door(c, 3, 2, 3, sch, 'lattice', True, 'spruce'); A.window_reja(c.frame(6, 3, 0), 2, 2, sch, 'wood', True, False); window_in(c, 6, 3, 2, 2)
    idoor(c, 9, 2, -4, 'west', 'spruce', True, over='spruce_planks'); c.set(10, 1, -4, S('spruce_stairs', facing='west'))                      # side door to the lane
    F.counter(c, 6, 2, -5, 'south', w=4, wood='spruce'); P(c, 4.8, 3.05, -4.5, 'coffee_cup'); P(c, 5.6, 3.05, -4.5, 'dominoes', 0, .2); P(c, 7.4, 3.05, -4.6, 'oil_lamp', 0, .5); shelves(c, 4, 7, 4, -7, 'south', ('glass_bottle', 'honey_bottle', F.bottle(0x8a5a20), F.bottle(0xd8c890)), 'spruce', 1, fill=.6); lit(c, 7, 4, -4, 13)
    person(c, 5.8, 2, -5.8, 'arab_merchant', 0, hat=False); F.table_round(c, 1, 2, -4, 'spruce'); P(c, 1.5, 2.95, -3.5, 'chess_board', 0, .3); P(c, 1.5, 2, -2.6, 'bentwood_chair', 180); P(c, 1.5, 2, -4.6, 'bentwood_chair', 0); lantern(c, 3, 5, -4); sign(c, 1, 4, -6, 'east', ['最后一杯', '上一杯时', '也这么说'], 'spruce', 'yellow'); c.painting(8, 4, -6, 'west', 'macondo:station_clock')
    idoor(c, 2, 2, -8, 'north', 'spruce', True); F.straw_mat(c, 1, 2, -14, 'south', 'green'); P(c, 3.4, 2, -13.3, 'trunk_stack', 0, .6); P(c, 2.6, 2, -11, 'rug_a', 90, .7); P(c, 4.4, 2, -10.4, 'tabouret', 0, .7); P(c, 4.4, 2.49, -10.4, 'candlestick'); P(c, 1.02, 3, -11.2, 'hang_d_old', 270, .75, on='wall'); P(c, 3.6, 5.95, -12.4, 'bird_cage_tall', 0, .7, on='ceiling'); lantern(c, 2, 5, -11)
    idoor(c, 7, 2, -8, 'north', 'spruce', True); F.hearth(c, 6, 2, -14, 'south'); c.set(8, 2, -11, 'water_cauldron[level=2]'); P(c, 6.6, 2, -9.7, 'sacks', 180, .55); lantern(c, 7, 5, -11); P(c, 8.98, 3.4, -10, 'pots', 90, .5, on='wall')
    ro = A.roof(c, [(-1, -16, 10, 1)], 8, 'teja_vieja', .5, 'e', eave='spruce'); gables(c, ro, (('e', 9),), -15, 0, 8, 'cal', sch, .8)
    c.sign(5, 4, 1, ['小酒铺', '出了门', '就是车站'], facing='south', wood='spruce', color='yellow', glow=True); A.lamp_wall(c.frame(2, 5, 0), 'aceite'); A.lamp_wall(A.face(c, 9, 5, -8, 'e'), 'aceite'); P(c, 6.4, 1.5, 1.7, 'wicker_rocking_chair', 350, .8); c.w.animal(*[a + b for a, b in zip(c.ptc(7.7, 1.5, 1.6), (0, 0, 0))], 'cat', 150, '{variant:"minecraft:tabby",Sitting:1b}')


# ================================================================== stalls
def stall(c, x, kind, cloth_='red', w=5, wood='spruce'):
    """Stall w wide from local x on, counter at z=-1, seller behind, boards at z=-4; ground y=0."""
    W_ = A.fam(wood); c.fill(x, 1, -4, x + w - 1, 3, -4, W_.b); c.fill(x, 4, -4, x + w - 1, 4, -4, S(W_.sl))
    for X in (x, x + w - 1): c.fill(X, 1, -1, X, 3, -1, W_.f)
    if cloth_ == 'zinc':
        for i, z in enumerate((0, -1, -2, -3, -4)): c.fill(x, 4 + i // 2, z, x + w - 1, 4 + i // 2, z, S('waxed_exposed_cut_copper_slab' if (x + z) % 3 else 'granite_slab', type='bottom' if i % 2 == 0 else 'top'))
    elif cloth_ == 'palm':
        for i, z in enumerate((0, -1, -2, -3, -4)): c.fill(x, 4 + i // 2, z, x + w - 1, 4 + i // 2, z, S('oak_slab' if (x + z) % 3 else 'mud_brick_slab', type='bottom' if i % 2 == 0 else 'top')); [c.w.rng.random() < .6 and c.set(X, 3, 0, 'hanging_roots') for X in range(x, x + w)] if i == 0 else None
    else: P(c, x + w / 2, 2.75, -3.0, 'awning_' + cloth_, 0, w / 2.96, on='wall')
    top = 'spruce_planks' if wood == 'spruce' else W_.b
    c.fill(x + 1, 1, -1, x + w - 2, 1, -1, S('barrel', facing='south') if kind in ('fruit', 'spice') else top); m = x + w / 2; y = 2.0
    lit(c, x + w // 2, 3, -2, 12)
    if kind == 'mirror': [P(c, x + .9 + i * 1.1, 1.2 + .3 * (i % 2), -2.98, 'mirror', 0, (.9, .7, 1.0, .75)[i], on='wall') for i in range(4)]; P(c, m - .9, y, -.5, 'perfumes', 0, .6); P(c, m + .7, y, -.5, 'powder', 0, .4)
    if kind == 'beads': P(c, m - .7, y, -.5, 'necklaces', 0, .8); P(c, m + .9, y, -.5, 'jewels', 0, .7); P(c, m, 1.2, -2.9, 'beads', 0, .9); P(c, m + 1.2, 1.2, -2.9, 'beads', 0, .9); P(c, m - 1.3, 1.2, -2.9, 'beads', 0, .9)
    if kind == 'brass': P(c, m - 1, y, -.5, 'samovar', 0, .75); P(c, m + .2, y, -.5, 'tray', 0, .6); P(c, m + 1.2, y, -.5, 'lamp_table', 0, .6); P(c, m, 3.75, -2.6, 'pots', 0, 1.2, on='ceiling'); P(c, m - 1.3, 1, -3.2, 'water_pipe', 0, .8)
    if kind == 'scarves': P(c, m, 3.7, -2.7, 'scarves', 0, 1.35, on='ceiling'); P(c, m - .8, y, -.5, 'bolts_b', 90, .6); P(c, m + .9, y, -.5, 'fezzes', 0, .6)
    if kind == 'birds': P(c, m - 1.5, 1, -2.7, 'macaw_perch', 20); P(c, m + 1.4, 1, -2.8, 'birdstand', 340); P(c, m, y, -.5, 'bird_cage_tall', 0, .7); P(c, m + 1, y, -.5, 'bird_cage_small', 0, .6); P(c, m - 1.0, y, -.5, 'bird_cage_small', 30, .7); P(c, m + .1, 3.7, -2.4, 'bird_cage_tall', 0, .7, on='ceiling')
    if kind == 'carpet': P(c, m - 1.1, 1.0, -2.98, 'hang_a', 0, .85, on='wall'); P(c, m + 1.1, 1.0, -2.98, 'hang_c', 0, .85, on='wall'); [P(c, m, y + .05 * i, -.5, 'rug_' + k, 90 + i * 4, .55) for i, k in enumerate('dbe')]; P(c, x + .8, 1, -2.4, 'rolls', 0, .8)
    if kind == 'slippers': P(c, m - .9, 1, -3.4, 'slipper_rack', 0, .95); P(c, m + 1, 1, -3.4, 'slipper_rack', 0, .95); P(c, m - .8, y, -.5, 'slippers', 0, .6); P(c, m + .2, y, -.5, 'slippers', 30, .55); P(c, m + 1, y, -.5, 'fezzes', 0, .55)
    if kind == 'lamps': [P(c, x + .7 + i * .9, 3.75 - .12 * (i % 2), -2.2 - .4 * (i % 2), 'lamp_' + k, 0, .75, on='ceiling') for i, k in enumerate(('red', 'amber', 'blue', 'green', 'violet'))]; P(c, m - .7, y, -.5, 'lamp_table', 0, .7); P(c, m + .8, y, -.5, 'oil_lamp', 0, .6)
    if kind == 'spice': P(c, m, y, -.5, 'spices', 0, 1.1); P(c, m - 1.1, 1, -3.1, 'sacks', 0, .9); P(c, m + 1.2, 1, -3.1, 'sacks', 0, .8)
    if kind == 'fritters': P(c, m - .7, y, -.5, 'fritters', 0, .8); P(c, m + .9, y, -.5, 'fritters', 0, .6); c.set(x + w - 2, 1, -3, 'campfire[lit=true]'); F.pot(c, x + w - 1.5, 1.45, -2.5, .6); c.emit(x + w - 1.5, 2.4, -2.5, 'campfire_cosy_smoke', (.1, 0, .1), .008, 1, 14, 40); P(c, x + 1.3, 1, -3.2, 'sacks', 0, .7)
    if kind == 'fruit': P(c, m - 1, y, -.5, 'mango_basket'); P(c, m + .1, y, -.5, 'banana_bunch', 0, .5); P(c, m + 1, y, -.5, 'mango_basket', 0, .4); P(c, m - .8, 3.8, -2.6, 'banana_stem', 0, .55, on='ceiling'); P(c, m + .9, 3.8, -2.8, 'banana_stem', 60, .5, on='ceiling'); c.set(x + 1, 1, -3, 'composter[level=0]'); c.set(x + 2, 1, -3, 'melon'); c.set(x + 3, 1, -3, 'pumpkin')
    if kind == 'fish': P(c, m - .6, 3.8, -2.2, 'fish_string', 0, .9, on='ceiling'); P(c, m + .8, 3.8, -2.4, 'fish_string', 0, .8, on='ceiling'); P(c, m + .6, y, -.5, 'crab'); P(c, m - .6, y, -.5, 'scales', 0, .5); c.set(x + 1, 1, -3, 'water_cauldron[level=3]')
    if kind == 'sweet': P(c, m - .8, y, -.5, 'delights'); P(c, m + .8, y, -.5, 'jars'); P(c, m + .1, 1.2, -2.98, 'sugarpull', 0, 1., on='wall')
    if kind == 'pots': P(c, m - .7, y, -.5, 'chamberpot_stack', 0, .6); P(c, m + .6, y, -.5, 'soup_tureen'); P(c, m + 1.2, y, -.5, 'coffee_pot', 0, .4); [c.set(x + i, 1, -3, 'decorated_pot') for i in (1, 3)]; P(c, m, 3.75, -2.6, 'pots', 0, 1., on='ceiling')
    if kind == 'lottery': P(c, m, y, -.5, 'lottery_tickets', 0, .4); P(c, m + .9, y, -.5, 'dice', 0, .4); c.painting(x + 2, 2, -3, 'south', 'macondo:lottery_divine_providence')


def church_side(w):
    """First leg, west side: stalls with their backs to the church, x -19..-15."""
    c = w.frame(-15, 69, -68, 3)
    for x, k, cl, wd in ((0, 'mirror', 'blue', 'dark_oak'), (6, 'beads', 'violet', 'mangrove'), (12, 'scarves', 'green', 'spruce'), (17, 'brass', 'gold', 'dark_oak'), (23, 'birds', 'palm', 'jungle'), (29, 'carpet', 'red', 'spruce'), (34, 'spice', 'zinc', 'mangrove')): stall(c, x, k, cl, 5, wd)
    person(c, 2.6, 1, -1.9, 'arab_merchant', 0)
    for x, t in ((5, ['镜子', '照完付钱']), (11, ['玻璃珠', '换金刚鹦鹉']), (22, ['铜器', '敲一下', '听真假']), (28, ['鸟', '笼子另卖', '鸟不讲价'])):
        c.fill(x, 1, -4, x, 4, -4, 'spruce_planks'); c.set(x, 1, -3, 'barrel[facing=up]'); c.sign(x, 3, -3, t, facing='south', wood='spruce', color='yellow', glow=True)
    for x, p in ((5, 'potted_fern'), (11, 'potted_azalea_bush'), (22, 'potted_flowering_azalea_bush'), (28, 'potted_crimson_roots')): c.set(x, 2, -3, p)


def church_back(w):
    """Second leg behind the church, x -52..-19, z -107..-105: a wall with posters, fried food, tables, an old almond."""
    A.wall(w, -52, -105, -19, -105, 70, 4, 'cal', 'cal_tierra', .5, 'n', plinth=1); w.fill(-52, 74, -105, -19, 74, -105, S('brick_slab'))
    c = w.frame(-20, 69, -108, 2)
    for x, k, cl, wd in ((1, 'fritters', 'palm', 'spruce'), (8, 'fruit', 'green', 'spruce'), (20, 'pots', 'zinc', 'spruce'), (26, 'fish', 'plain', 'spruce')):
        q = c.frame(0, 0, 1); stall(q, x, k, cl, 5, wd)
    person(c, 3.6, 1, -1.1, 'townswoman_b', 0, hat=False)
    for x, n in ((14.2, 'poster_circus'), (16, 'poster_company')): c.prop(x, 2 + .76, -1.99, n, 1., 0)
    c.sign(6, 3, -2, ['炸木薯', '炸香蕉', '炸什么都行'], facing='south', wood='spruce', color='yellow', glow=True); c.sign(13, 3, -2, ['明早有船', '有没有河', '另说'], facing='south', wood='spruce', color='white') 


def build(w): hardware(w); barter(w); shoes(w); spices(w); swimmers(w); cloth(w); ruin(w); last(w); church_side(w); church_back(w)
