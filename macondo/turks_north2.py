"""North side of the second leg, west of the goldsmith: carpets with the family flat above, fortune alley, gambling house and shooting gallery, barber, photographer, pawnshop,
wreaths and coffins, and the last shop with the headless dummies."""
import math

from . import arch as A, furn as F
from .blocks import S
from .turks_kit import *
from .turks_north import shell, flat_roof, cornice, front_door, shutters


# ================================================================== carpets, and the family who lives above them
def carpets(w):
    c = w.frame(-56, 69, -117, 0); W, D, H = 14, 18, 11; sch = 'coral'
    shell(c, W, D, H, sch, .25); c.fill(0, 6, 0, 13, 6, 0, 'smooth_sandstone'); cornice(c, W, 6, 'sandstone'); cornice(c, W, 11, 'sandstone')
    room(c, 1, -10, 12, -2, 2, 4, 'red_terracotta', 'dark_oak_planks', None, 'orange_glazed_terracotta', framed('spruce_planks', 'dark_oak_planks'), 'dark_oak_planks', 'dark_oak', 3)
    room(c, 1, -16, 6, -12, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 8, -16, 12, -12, 2, 4, 'brown_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    c.clear(2, 2, -1, 5, 5, 0); archway(c, 2, 5, 0, 2, 4, 'smooth_sandstone', depth=2); c.clear(8, 2, -1, 11, 5, 0); archway(c, 8, 11, 0, 2, 4, 'smooth_sandstone', depth=2); c.fill(2, 1, -1, 5, 1, 0, 'dark_oak_planks'); c.fill(8, 1, -1, 11, 1, 0, 'dark_oak_planks')
    c.fill(8, 2, -1, 11, 2, -1, 'dark_oak_slab')
    # piles: each rug a little askew
    for x, z, ks, y0 in ((9.8, -6.2, 'abcde', 2.0), (3.0, -7.6, 'dbeac', 2.0), (7.4, -9.0, 'cfd', 2.0)):
        for i, k in enumerate(ks): P(c, x + .06 * ((i * 3) % 4 - 1.5), y0 + i * .055, z + .07 * ((i * 5) % 4 - 1.5), 'rug_' + k, (0 if x > 9 else 90) + (i * 37 % 9 - 4), 1.1 - .03 * i)
    P(c, 3.4, 2, -3.6, 'rug_f', 0, .8)
    for x, k in ((2.1, 'b'), (4.4, 'e'), (8.6, 'a'), (10.9, 'd')): P(c, x, 2.35, -9.98, 'hang_' + k, 0, 1.1, on='wall')
    P(c, 12.98, 2.3, -7.6, 'hang_c', 90, 1.12, on='wall'); P(c, 12.98, 2.3, -4.4, 'hang_f', 90, 1.12, on='wall'); P(c, 1.02, 2.3, -5.4, 'hang_a', 270, 1.12, on='wall')
    P(c, 1.8, 2, -2.7, 'rolls', 200, 1.); P(c, 12.2, 2, -9.2, 'rolls', 0, 1.); P(c, 9.5, 2.5, -.5, 'bolts_a', 90, .8); P(c, 10.9, 2.5, -.5, 'cushions', 0, .7)
    P(c, 3.4, 2, -3.6, 'tabouret', 0, .9); P(c, 3.4, 2.62, -3.6, 'tray'); P(c, 2.0, 2, -4.4, 'cushions', 20, .8); person(c, 5.4, 2, -.9, 'arab_merchant', 340)
    lamp(c, 3.4, 6, -5.6, 'lamp_red', .8); lamp(c, 6.6, 6, -7, 'lamp_star', .8); lamp(c, 10, 6, -4, 'lamp_amber', .8); sign(c, 7, 4, -1 - 1, 'north', ['不会飞', '会飞的', '问吉卜赛人'], 'dark_oak', 'yellow')
    # loom
    idoor(c, 3, 2, -11, 'north', 'spruce', True); F.spinning_loom(c, 2, 2, -14, 'south', 'red'); P(c, 5.3, 2, -14.6, 'bolts_b', 0, .75); P(c, 1.6, 2, -12.6, 'sacks', 90, .6); P(c, 5.4, 2, -12.6, 'embroidery_frame', 200, .8); P(c, 3.4, 5.8, -15.4, 'scarves', 0, .7, on='ceiling')
    P(c, 3, 2, -12.8, 'bentwood_chair', 180); lantern(c, 3, 5, -14); lit(c, 6, 4, -16, 8); shelves(c, 1, 5, 4, -16, 'south', ('string', 'white_wool', 'red_wool', 'orange_wool', 'blue_wool', 'yellow_wool'), 'spruce', 1)
    # back room with the stair
    idoor(c, 10, 2, -11, 'north', 'dark_oak', True)
    # ---- family flat
    room(c, 1, -8, 7, -2, 7, 4, 'white_terracotta', 'warped_planks', None, 'orange_glazed_terracotta', 'tiles:sun', 'spruce_planks', 'dark_oak', 3)
    room(c, 9, -8, 12, -2, 7, 4, 'white_terracotta', 'polished_granite', None, None, 'bricks', 'spruce_planks', 'stripped_spruce_log', 2)
    room(c, 1, -16, 5, -10, 7, 4, 'pink_terracotta', 'dark_oak_planks', None, 'white_terracotta', framed('spruce_planks', 'dark_oak_planks'), 'spruce_planks', 'dark_oak', 3)
    room(c, 7, -13, 12, -10, 7, 4, 'light_blue_terracotta', 'birch_planks', None, 'white_terracotta', 'birch_planks', 'spruce_planks', 'birch', 2); room(c, 7, -16, 12, -15, 7, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', None)
    steps(c, 12, 2, -16, 'west', 5, 'spruce_stairs', 1, 'spruce_planks'); P(c, 9.2, 2, -12.8, 'bolts_a', 90, .8); c.set(12, 2, -12, 'barrel[facing=up]'); P(c, 10.8, 2, -14.4, 'trunk_stack', 0, .8); lantern(c, 9, 5, -14)
    idoor(c, 10, 7, -14, 'south', 'spruce', True); gap(c, 6, -15, 6, -15, 7, 2, 'spruce_planks'); idoor(c, 3, 7, -9, 'south', 'spruce', True); idoor(c, 8, 7, -5, 'east', 'spruce', True); idoor(c, 10, 7, -9, 'south', 'spruce', True)
    # sitting room behind the lattice bay
    P(c, 1.55, 7, -5.4, 'divan_blue', 270, 1.); P(c, 4.4, 7, -5, 'rug_a', 0, 1.05); P(c, 3.6, 7, -5.3, 'tabouret', 0, 1.); P(c, 3.6, 7.69, -5.3, 'samovar', 90, .5); P(c, 6.4, 7, -7.3, 'commode', 0, .9); solid(c, (6, 7, -8)); P(c, 6.9, 7.82, -7.1, 'coffee_pot', 0, .25)
    P(c, 6.9, 7, -3.0, 'birdstand', 120, .9); P(c, 4.6, 7, -7.4, 'cushions', 0, .8)
    lamp(c, 4, 11, -5, 'lamp_star', .8)
    sign(c, 7, 9, -7, 'west', ['楼下是生意', '楼上是命'], 'dark_oak', 'yellow')
    # kitchen
    c.set(12, 7, -7, 'smoker[facing=west,lit=true]'); F.pot(c, 12.5, 8, -6.5, .5); c.set(12, 7, -6, 'smoker[facing=west,lit=true]'); P(c, 12.98, 8.4, -6.2, 'pots', 90, .75, on='wall'); c.set(12, 7, -5, 'water_cauldron[level=2]'); c.set(12, 7, -8, 'barrel[facing=up]'); P(c, 12.5, 8, -7.5, 'bread_basket', 90)
    F.table(c, 10, 7, -3, 'south', 2, 1, 'spruce'); P(c, 10.4, 8.05, -2.5, 'fritters', 0, .55); P(c, 11.6, 8.05, -2.5, 'soup_tureen'); shelves(c, 9, 9, 9, -8, 'south', ('bowl', 'honey_bottle', 'flower_pot'), 'spruce'); P(c, 9.5, 10.9, -3.5, 'fish_string', 90, .7, on='ceiling'); person(c, 11.2, 7, -6.3, 'townswoman_b', 270, hat=False); lantern(c, 10, 10, -5)
    # parents
    F.bed_canopy(c, 2, 7, -16, 'south', 'dark_oak', 'white', 'orange', 'red'); P(c, 3.2, 7, -12.6, 'rug_e', 0, .95); F.wardrobe(c, 5, 7, -13, 'west', 'dark_oak', ('orange', 'cyan', 'black')); F.crib(c, 1, 7, -12, 'east', 'orange', True); P(c, 5.4, 7, -10.8, 'tabouret', 0, .8); P(c, 5.4, 7.55, -10.8, 'oil_lamp'); lit(c, 5, 8, -11, 12); lamp(c, 3, 11, -12.4, 'lamp_red', .6, 12)
    # children: three beds, one of them empty since the raft
    F.bed_child(c, 7, 7, -13, 'south', 'yellow'); F.bed_child(c, 9, 7, -13, 'south', 'lime', False); F.bed_child(c, 12, 7, -13, 'south', 'light_blue', False); P(c, 10.7, 7, -12.4, 'horse', 20, .8); P(c, 8.9, 7, -10.5, 'chess_board', 10); P(c, 11.7, 7, -10.6, 'crate_toys', 190, .7); lamp(c, 9.6, 11, -11.2, 'lamp_blue', .55, 13)
    # bay window of wooden lattice over the street
    for u0, u1 in ((2, 5), (9, 11)):
        c.fill(u0 - 1, 7, 1, u1 + 1, 7, 1, 'spruce_planks'); c.fill(u0 - 1, 6, 1, u1 + 1, 6, 1, S('spruce_stairs', facing='north', half='top')); c.fill(u0 - 1, 10, 1, u1 + 1, 10, 1, S('spruce_slab')); c.fill(u0 - 1, 11, 1, u1 + 1, 11, 1, 'air')
        c.clear(u0, 8, -1, u1, 9, 0); c.fill(u0, 8, 1, u1, 9, 1, S('acacia_trapdoor', facing='north', open=True)); c.fill(u0 - 1, 7, 1, u0 - 1, 9, 1, 'stripped_spruce_log'); c.fill(u1 + 1, 7, 1, u1 + 1, 9, 1, 'stripped_spruce_log'); c.fill(u0, 7, 0, u1, 7, 0, 'spruce_planks'); c.fill(u0, 7, -1, u1, 7, -1, S('spruce_slab', type='top')) if u0 == 2 else None
    c.fill(9, 7, -1, 11, 7, -1, 'polished_granite')
    # roof: tiles, a drying line
    ro = A.roof(c, [(0, -18, 13, 1)], 12, 'teja_vieja', .5, 'ew', eave='spruce'); gables(c, ro, (('w', 0),), -17, 0, 12, 'cal', sch, 0.4) ; gables(c, ro, (('e', 13),), -17, 0, 12, 'cal', sch, 0.4)
    # front
    P(c, 6.98, 2.2, 1.04, 'hang_d', 0, 1.0, on='wall'); P(c, 1.0, 2.2, 1.04, 'hang_b', 0, .9, on='wall'); P(c, 13.0, 2.2, 1.04, 'hang_a', 0, .9, on='wall'); c.sign(6, 5, 1, ['法里德', '地毯布匹', '踩过再买'], facing='south', wood='dark_oak', color='yellow', glow=True)
    P(c, 3.9, 5.5, 1.04, 'awning_green', 0, 1.45, on='wall'); P(c, 10, 5.5, 1.04, 'awning_gold', 0, 1.4, on='wall')


# ================================================================== alley of fortune and dreams
def alley(w):
    """x -70..-57: a covered lane, three doors on each side; every door knows your future, none the same."""
    c = w.frame(-70, 69, -117, 0); W, D = 14, 18
    mass(c, 0, -17, 13, 0, 1, 7, 'packed_mud'); A.wall(c, 0, 0, 13, 0, 1, 7, 'cal', 'malva', .35, 's'); A.wall(c, 0, -17, 13, -17, 1, 7, 'cal', 'malva', .5, 'n'); A.wall(c, 0, -17, 0, 0, 1, 7, 'cal', 'malva', .4, 'w'); A.wall(c, 13, -17, 13, 0, 1, 7, 'cal', 'malva', .4, 'e')
    c.fill(1, 7, -16, 12, 7, -1, 'terracotta'); A.parapet(c, 0, -17, 13, 0, 8, 'malva', 'solid', 5, False, 'swe')
    # the lane x 5..7, open to the sky, cloth across
    c.clear(5, 2, -16, 7, 12, 0); c.fill(5, 1, -17, 7, 1, 0, 'polished_granite'); c.mix(5, 1, -16, 7, 1, 0, {'polished_granite': 4, 'mud_bricks': 2, 'bricks': 2, 'packed_mud': 1})
    for z in range(-17, 1):
        for x, s in ((4, 'e'), (8, 'w')): c.set(x, 2, z, 'crimson_planks'); [c.set(x, y, z, ('magenta_terracotta', 'magenta_terracotta', 'purple_terracotta', 'purple_terracotta', 'light_gray_terracotta')[min(4, y - 3)]) for y in range(3, 8)]
    c.fill(4, 1, 0, 4, 8, 0, 'smooth_sandstone'); c.fill(8, 1, 0, 8, 8, 0, 'smooth_sandstone'); archway(c, 5, 7, 0, 2, 5, 'smooth_sandstone'); c.fill(5, 7, 0, 7, 7, 0, 'smooth_sandstone'); c.fill(4, 8, 0, 8, 8, 0, 'smooth_sandstone'); c.set(5, 6, 0, S('smooth_sandstone_stairs', facing='west', half='top')); c.set(7, 6, 0, S('smooth_sandstone_stairs', facing='east', half='top')); c.fill(5, 9, 0, 7, 9, 0, S('smooth_sandstone_slab'))
    c.fill(5, 2, -17, 7, 7, -17, 'light_gray_terracotta')
    booths = ((1, 'e', -4, 'purple_terracotta', 'crimson_planks', 'dark_oak_planks', 'cards'), (1, 'e', -10, 'cyan_terracotta', 'warped_planks', 'spruce_planks', 'coffee'), (1, 'e', -16, 'blue_terracotta', 'dark_oak_planks', 'dark_oak_planks', 'dream'),
              (9, 'w', -4, 'red_terracotta', 'mangrove_planks', 'mangrove_planks', 'hand'), (9, 'w', -10, 'green_terracotta', 'dark_oak_planks', 'spruce_planks', 'bird'), (9, 'w', -16, 'black_terracotta', 'polished_blackstone', 'dark_oak_planks', 'ball'))
    for i, (x0, side, z0, wl, dd, fl, kind) in enumerate(booths):
        z1 = z0 + 4 if z0 != -4 else -1; z1 = min(z1, -1); x1 = x0 + (2 if x0 == 1 else 3)
        z0_ = z0 if z0 != -4 else -5; z1 = {-4: -2, -10: -7, -16: -12}[z0]; z0 = {-4: -5, -10: -10, -16: -16}[z0]
        room(c, x0, z0, x1, z1, 2, 4, wl, dd, None, {'cards': 'magenta_glazed_terracotta', 'dream': 'blue_glazed_terracotta', 'hand': 'orange_glazed_terracotta', 'ball': 'purple_glazed_terracotta'}.get(kind, 'yellow_terracotta'), fl, 'dark_oak_planks', None)
        xd = 4 if x0 == 1 else 8; zd = z1 - 1; gap(c, xd, zd, xd, zd, 2, 3, 'polished_granite'); P(c, xd + .5, 4.95, zd + .5, 'beads', 90, .92, on='ceiling')
        cx, cz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2
        if kind == 'cards':
            F.table_round(c, 2, 2, -4, 'dark_oak', 'purple'); P(c, 2.5, 2.95, -3.5, 'playing_cards', 90); P(c, 1.55, 2, -3.5, 'bentwood_chair', 270); P(c, 3.4, 2, -4.4, 'bentwood_chair', 60); person(c, 1.6, 2.47, -3.5, 'pilar_ternera', 270, sit=True); lamp(c, 2.5, 6, -3.4, 'lamp_violet', .6, 13); P(c, 2.4, 3.2, -4.98, 'mirror', 0, .7, on='wall')
            c.set(1, 2, -2, S('candle', candles=3, lit=True)); sign(c, 5, 4, -2, 'east', ['纸牌', '过去半价', '将来预付'], 'crimson', 'yellow')
        if kind == 'coffee':
            P(c, 2.4, 2, -8.6, 'rug_d', 0, .75); P(c, 2.3, 2, -8.9, 'tabouret', 0, .9); P(c, 2.3, 2.62, -8.9, 'tray', 0, .45); P(c, 1.7, 2, -8.3, 'cushions', 90, .55); P(c, 3.4, 2, -9.5, 'brazier', 0, .7); P(c, 1.7, 2, -7.0, 'cushions', 0, .6); lamp(c, 2.4, 6, -8.4, 'lamp_green', .6, 13); sign(c, 5, 4, -7, 'east', ['咖啡渣', '喝完再问', '不许洗杯'], 'warped', 'yellow')
        if kind == 'dream':
            c.set(1, 2, -15, 'air'); F.bed_simple(c, 1, 2, -16, 'south', 'white', 'blue', 'dark_oak'); P(c, 3.35, 2, -14.9, 'wicker_rocking_chair', 60, .7); P(c, 3.4, 2, -13.2, 'tabouret', 0, .7); P(c, 3.4, 2.49, -13.2, 'dentures_glass'); P(c, 3.5, 2.49, -13.5, 'candlestick'); c.painting(1, 4, -16, 'south', 'macondo:saint_b')
            for j in range(3): c.set(3, 4, -13 - j, 'air')
            lamp(c, 2.5, 6, -14, 'lamp_blue', .6, 11); sign(c, 5, 4, -12, 'east', ['解梦', '自带枕头', '醒了别走'], 'dark_oak', 'yellow'); c.frame_item(3, 4, -16, 'south', '{id:"minecraft:feather",count:1}')
        if kind == 'hand':
            P(c, 11, 2, -3.5, 'tabouret', 0, 1.05); P(c, 11, 2.72, -3.5, 'phrenology', 180, .4) if 'turks_phrenology' in T.ALL else P(c, 11, 2.72, -3.5, 'candelabra', 0, .22); P(c, 12.98, 3.1, -3.4, 'hand', 90, 1.15, on='wall'); P(c, 12.3, 2, -3.5, 'bentwood_chair', 90); P(c, 9.9, 2, -3.7, 'bentwood_chair', 270)
            lamp(c, 11, 6, -3.3, 'lamp_red', .6, 13); P(c, 10.4, 3.4, -4.98, 'hand', 0, .7, on='wall'); sign(c, 7, 4, -2, 'west', ['看手相', '左手付钱', '右手不还'], 'mangrove', 'yellow'); c.set(9, 2, -5, S('candle', candles=4, lit=True)); P(c, 11.2, 2, -4.4 + .9, 'rug_a', 90, .75)
        if kind == 'bird':
            P(c, 11.3, 2, -9.2, 'birdstand', 300, .95); P(c, 12.4, 5.95, -8.6, 'bird_cage_small', 0, None, on='ceiling'); P(c, 10.4, 5.95, -9.6, 'bird_cage_tall', 0, .55, on='ceiling'); person(c, 12.3, 2, -8.0, 'gypsy_man', 90); P(c, 9.6, 2, -9.5, 'bentwood_chair', 330)
            lamp(c, 11.4, 6, -7.6, 'lamp_amber', .55, 13); sign(c, 7, 4, -7, 'west', ['鹦鹉抽签', '它不识字', '所以很准'], 'spruce', 'yellow'); c.animal(11.4, 2, -7.3, 'parrot', 60, '{Variant:2,Sitting:1b}')
        if kind == 'ball':
            P(c, 11.9, 2, -13.5, 'bentwood_chair', 90); person(c, 11.8, 2.47, -13.5, 'gypsy_woman', 90, sit=True); P(c, 12.98, 2.2, -13.6, 'hang_e', 90, .9, on='wall'); P(c, 9.5, 2, -15.4, 'vitrine_scent', 0, .8); solid(c, (9, 2, -16)); P(c, 11.6, 2, -15.4, 'cushions', 0, .8)
            lamp(c, 10.4, 6, -14.6, 'lamp_violet', .5, 10); sign(c, 7, 4, -12, 'west', ['水晶球', '里面有座镇', '正在刮风'], 'dark_oak', 'yellow'); c.set(12, 2, -12, S('candle', candles=2, lit=True)); c.click(10.5, 2.55, -13.5, 'mac_crystal', 1.4, 1.9)
    # hangings and lights in the lane
    for z, k in ((-3, 'violet'), (-7.4, 'rose'), (-12, 'blue')): P(c, 6.5, 6.6 + (z % 2) * .4, z, 'span_' + k, 0, 1.12)
    for x, z, k in ((6.5, -2, 'lamp_violet'), (5.8, -5, 'lamp_red'), (7.0, -9, 'lamp_amber'), (6.0, -11, 'lamp_blue'), (6.9, -14, 'lamp_green')):
        c.fill(5, 7, z, 7, 7, z, 'spruce_fence'); P(c, x, 7.05, z + .5, k, 0, .8, on='ceiling'); lit(c, int(x), 5, z, 12)
    # end of the lane: the writing on the wall
    c.set(6, 2, -16, S('crimson_stairs', facing='north')); P(c, 6.5, 3.2, -15.98, 'hand', 0, 1.5, on='wall'); c.set(5, 2, -16, S('candle', candles=4, lit=True)); c.set(7, 2, -16, S('candle', candles=3, lit=True)); c.set(5, 2, -14, 'potted_crimson_roots'); c.set(7, 2, -6, 'potted_azalea_bush')
    c.sign(6, 5, -16, ['算命巷', '到此为止', '以后的事', '以后再说'], facing='south', wood='crimson', color='yellow', glow=True)
    c.click(6.5, 3.4, -15.6, 'mac_fortune', 1.4, 1.6)
    # street front: small windows left and right
    for u in (2, 11): shutters(c, u, 3, 1, 2, 'malva', 'half', depth=2)
    P(c, 4.0 + .5, 7.2, 1.9, 'sign_eye', 90, 1.5); c.sign(4, 5, 1, ['算命巷', '命运、梦、', '咖啡渣'], facing='south', wood='crimson', color='yellow', glow=True); c.sign(8, 5, 1, ['准的不退款', '不准的', '也不退款'], facing='south', wood='crimson', color='yellow', glow=True)


# ================================================================== gambling and shooting
def gamble(w):
    c = w.frame(-86, 69, -117, 0); W, D, H = 16, 18, 11; sch = 'almagre'
    shell(c, W, D, H, sch, .3, 'clapboard'); c.fill(0, 6, 0, 15, 6, 0, 'stripped_dark_oak_log[axis=x]'); cornice(c, W, 6, 'dark_oak')
    room(c, 7, -9, 14, -2, 2, 4, 'green_terracotta', 'mangrove_planks', 'stripped_mangrove_log', 'red_terracotta', framed('dark_oak_planks', 'mangrove_planks'), 'dark_oak_planks', 'dark_oak', 2)
    room(c, 1, -8, 5, -2, 2, 4, 'light_blue_terracotta', 'bamboo_planks', None, 'red_terracotta', 'spruce_planks', 'spruce_planks', None)
    room(c, 9, -16, 14, -11, 2, 4, 'red_terracotta', 'dark_oak_planks', None, 'yellow_terracotta', 'dark_oak_planks', 'dark_oak_planks', 'dark_oak', 3); room(c, 1, -16, 7, -10, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    # shooting gallery, open to the street
    c.clear(1, 2, -1, 5, 5, 0); c.fill(1, 1, -1, 5, 1, 0, 'spruce_planks'); c.fill(1, 2, 0, 5, 2, 0, 'bamboo_planks'); c.set(5, 2, 0, 'air'); c.set(5, 2, 0, S('bamboo_fence_gate', facing='south', open=False)); c.fill(1, 5, 0, 5, 5, 0, 'air')
    P(c, 3.0, 2, -7.9, 'ducks', 0, 1.55, on='wall'); c.fill(1, 6, -1, 5, 6, -1, 'spruce_planks')
    for x in (1.6, 2.8, 4.1): P(c, x, 3.0, .45, 'popgun', 12 * (x - 2.5), .75)
    person(c, 5.2, 2, -2.2, 'gypsy_man', 60)
    for x, k in ((1.5, 'bear_clock'), (2.3, 'toy_monkey_drum'), (4.4, 'clown')): None
    lamp(c, 2.4, 6, -3.4, 'lamp_star', .6, 14); lamp(c, 4, 6, -5.4, 'lamp_red', .5, 13); lit(c, 3, 5, -7, 12)
    sign(c, 1, 4, -3, 'east', ['五枪一角', '打中的', '是别人的鸭'], 'bamboo', 'black', False)
    # gambling room
    front_door(c, 9, 2, 3, sch, 'flat', True, 'mangrove', hood=None); shutters(c, 13, 3, 1, 2, sch, 'half')
    F.table(c, 10, 2, -6, 'south', 3, 2, 'mangrove'); c.fill(9, 2, -6, 11, 2, -5, 'dark_oak_planks'); c.fill(9, 3, -6, 11, 3, -5, 'green_carpet'); P(c, 10.2, 3.07, -5, 'roulette', 0, .95)
    for x, z, id, yw in ((10.2, -3.4, 'townsman_a', 180), (12.6, -5.2, 'arab_merchant', 90)): person(c, x, 2, z, id, yw, **({'hat': False} if id == 'jose_arcadio_segundo' else {}))
    F.table_round(c, 13, 2, -8, 'dark_oak', 'green'); P(c, 13.5, 2.95, -7.5, 'dice'); P(c, 12.6, 2, -7.7, 'bentwood_chair', 280); P(c, 13.8, 2, -6.5, 'bentwood_chair', 170); P(c, 7.6, 2, -2.6, 'rooster_fighting', 200)
    F.barrels(c, 8, 2, -9, 'south', 2, 2); c.painting(10, 4, -9, 'south', 'macondo:carnival_queen') ; P(c, 14.98, 3.2, -4.4, 'dial', 90, .5, on='wall'); lamp(c, 13.6, 6, -7.4, 'lamp_green', .6, 11); lamp(c, 7.8, 6, -3.2, 'lamp_red', .5, 10)
    sign(c, 7, 4, -5, 'east', ['庄家输时', '本店着火'], 'mangrove', 'yellow'); P(c, 10, 2, -3.0, 'rug_a', 90, .8)
    # private room: the seat nobody takes
    idoor(c, 11, 2, -10, 'north', 'dark_oak', True); F.table_round(c, 11, 2, -14, 'dark_oak', 'red'); P(c, 11.5, 2.95, -13.5, 'playing_cards'); P(c, 11.8, 2.95, -13.1, 'money_bundle', 0, .13)
    for a in range(5): r = math.radians(a * 72 + 10); P(c, 11.5 + 1.25 * math.sin(r), 2, -13.5 + 1.25 * math.cos(r), 'bentwood_chair' if a != 2 else 'wicker_rocking_chair', 180 - (a * 72 + 10), None if a != 2 else .7)
    F.safe(c, 14, 2, -16, 'south'); P(c, 9.6, 2, -15.4, 'commode', 0, .8); P(c, 9.4, 2.72, -15.3, 'wine', 0, .4); lamp(c, 11.5, 6, -13.5, 'lamp_red', .8, 13); P(c, 14.98, 2.3, -13, 'hang_c', 90, .9, on='wall'); P(c, 11.5, 2, -13.5, 'rug_e', 0, 1.) 
    # store, stair, and the back way out for losers
    idoor(c, 8, 2, -13, 'west', 'spruce', True); steps(c, 1, 2, -16, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); F.crates(c, 1, 2, -12, w=2, d=2, h=2, chance=.6); c.set(7, 2, -10, 'barrel[facing=up]'); P(c, 7.5, 3, -9.5, 'rooster_fighting', 150); P(c, 5, 2, -10.6, 'sacks', 0, .8); lantern(c, 4, 5, -13); P(c, 6.6, 2, -11.4, 'cockpit_scale', 270, .6)
    # upstairs: the owner counts, through a hole in the floor he sees the wheel
    room(c, 7, -9, 14, -2, 7, 4, 'light_gray_terracotta', 'dark_oak_planks', None, 'red_terracotta', framed('spruce_planks', 'dark_oak_planks'), 'spruce_planks', 'dark_oak', 3); room(c, 1, -8, 5, -2, 7, 4, 'pink_terracotta', 'crimson_planks', None, 'white_terracotta', 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 2); room(c, 1, -16, 14, -11, 7, 4, 'brown_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    steps(c, 1, 2, -16, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); idoor(c, 10, 7, -10, 'south', 'dark_oak', True); idoor(c, 3, 7, -10, 'south', 'spruce', True, depth=2)
    c.set(11, 6, -6, 'glass'); P(c, 11.5, 7.0, -4.5, 'bentwood_chair', 180); F.desk(c, 13, 7, -9, 'south', 'dark_oak', items=()); P(c, 12.6, 8.02, -8.5, 'ledger'); P(c, 13.7, 8.02, -8.6, 'money_bundle'); P(c, 14.3, 8.02, -8.4, 'oil_lamp', 0, .3); P(c, 13, 7, -7.4, 'bentwood_chair', 180); lit(c, 13, 9, -9, 12); P(c, 7.55, 7, -5.4, 'divan_red', 270, .95); P(c, 10.4, 7, -6, 'rug_b', 90, 1.); F.wardrobe(c, 8, 7, -9, 'south', 'dark_oak', ('black', 'red')); lamp(c, 10.6, 11, -4.6, 'chandelier', .8, 15); P(c, 14.98, 8.2, -4.6, 'mirror', 90, 1., on='wall')
    sign(c, 7, 9, -8, 'east', ['从这块玻璃', '看得见输的人'], 'dark_oak', 'white', False)
    F.cot(c, 5, 7, -8, 'south'); F.cot(c, 1, 7, -8, 'south'); P(c, 3, 7, -5, 'rug_d', 0, .7); P(c, 1.6, 7, -3.6, 'suitcase', 290); P(c, 4.9, 7, -3, 'tabouret', 0, .8); P(c, 4.9, 7.55, -3, 'candlestick'); lit(c, 4, 8, -3, 11); c.set(1, 9, -2, 'air')
    # loft: carnival things and cages
    P(c, 12.6, 7, -14.4, 'trunk_stack', 180, 1.); P(c, 10.4, 7, -15, 'crate_toys', 0, .9); F.chicken_coop(c, 6, 7, -16, 'south', 'oak', 2); P(c, 8.6, 7, -12, 'rooster_fighting', 60); lantern(c, 9, 10, -13); lantern(c, 4, 10, -13); P(c, 11.2, 10.8, -13.2, 'puppets', 20, .9, on='ceiling'); F.barrels(c, 13, 7, -11, 'north', 2, 1)
    # gallery over the street
    for u in (2, 4, 9, 13): shutters(c, u, 8, 1, 2, sch, True)
    ro = A.roof(c, [(-1, -18, 16, 1)], 12, 'zinc_rojo', .5, 'ew', eave='dark_oak', ridge=None); gables(c, ro, (('w', 0), ('e', 15)), -17, 0, 12, 'mangrove_planks')
    P(c, 3.0, 5.7, 1.04, 'awning_red', 0, 1.6, on='wall'); P(c, 10, 5.75, 1.04, 'awning_green', 0, 1.0, on='wall'); P(c, 6.5, 6.8, 1.9, 'sign_duck', 90, 1.4); c.sign(6, 4, 1, ['打靶', '五枪一角'], facing='south', wood='mangrove', color='yellow', glow=True); c.sign(8, 4, 1, ['娱乐厅', '轮盘纸牌', '骰子自备'], facing='south', wood='mangrove', color='yellow', glow=True); c.sign(11, 4, 1, ['星期天早上', '请自行', '认领亲友'], facing='south', wood='mangrove', color='white', glow=True)
    A.lamp_wall(c.frame(7, 5, 0), 'aceite')


# ================================================================== the barber, banana years, electric light
def barber(w):
    c = w.frame(-96, 69, -117, 0); W, D, H = 10, 15, 8; sch = 'cal_anil'
    shell(c, W, D, H, sch, .15); cornice(c, W, 8); flat_roof(c, W, D, H, sch, 'stepped', 'swe', 3)
    room(c, 1, -8, 8, -2, 2, 5, 'smooth_quartz', 'light_blue_glazed_terracotta', None, 'light_blue_terracotta', 'tiles:check', 'pale_oak_planks', 'pale_oak', 3); room(c, 1, -13, 5, -10, 2, 4, 'white_terracotta', 'warped_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 2); room(c, 7, -13, 8, -10, 2, 4, 'white_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', None)
    showwin(c, 1, 3, fan='light_blue_stained_glass_pane', trim='quartz', wood='pale_oak'); front_door(c, 6, 2, 4, sch, 'glass', True, 'pale_oak')
    for x in (2.5, 5.0): P(c, x, 2, -5.8, 'barber_chair', 180, 1.05); P(c, x, 3.55, -7.98, 'mirror', 0, .95, on='wall')
    c.fill(1, 2, -8, 6, 2, -8, S('smooth_quartz_stairs', facing='north', half='top')); P(c, 1.7, 3, -7.5, 'shaving', 0, .6); P(c, 4.2, 3, -7.5, 'shaving', 0, .6); P(c, 5.9, 3, -7.6, 'perfumes', 0, .45); c.set(3, 3, -8, 'air')
    person(c, 2.5, 2.62, -5.75, 'townsman_b', 180, sit=True); person(c, 1.4, 2, -5.2, 'townsman_a', 240, hat=False); F.bench(c, 8, 2, -5, 'west', 3, 'waiting', 'oak')
    P(c, 1.7, 2.5, -.5, 'perfumes', 0, .55); P(c, 2.6, 2.5, -.5, 'shaving', 0, .6); P(c, 3.5, 2.5, -.5, 'vase_white', 0, .4); P(c, 4.4, 7, -4.6, 'ceiling_fan', 0, .8, on='ceiling'); lit(c, 4, 5, -4, 14); c.set(2, 6, -7, S('end_rod', facing='down')); c.set(5, 6, -7, S('end_rod', facing='down')); c.set(7, 6, -3, S('end_rod', facing='down'))
    P(c, 8.98, 4, -7, 'dial', 90, .5, on='wall'); c.painting(1, 5, -4, 'east', 'macondo:company_poster'); sign(c, 8, 4, -8, 'south', ['理发 刮脸', '拔牙 放血', '闲话免费'], 'pale_oak', 'black', False); F._d(c, 3.6, 2.01, -5.1, 'brown_wool', (.5, .02, .3), 25); F._d(c, 4.4, 2.01, -4.9, 'black_wool', (.35, .02, .3), 70); c.set(1, 2, -3, 'water_cauldron[level=2]')
    # teeth
    idoor(c, 3, 2, -9, 'north', 'pale_oak', True); P(c, 3.0, 2, -11.6, 'barber_chair', 0, 1.); P(c, 5.4, 2, -11.8, 'tabouret', 0, 1.1); P(c, 5.4, 2.77, -11.8, 'teeth', 90, .6); c.painting(1, 4, -12, 'east', 'macondo:anatomy_chart'); c.set(1, 2, -13, 'water_cauldron[level=1]'); shelves(c, 3, 5, 4, -13, 'south', ('glass_bottle', 'bone_meal', 'shears', 'iron_nugget', F.bottle(0x7a1020), F.bottle(0xc8b060)), 'pale_oak', 1)
    c.set(3, 5, -12, S('end_rod', facing='down')); lit(c, 2, 4, -11, 10); sign(c, 5, 4, -10, 'west', ['疼的那颗', '也收钱'], 'pale_oak', 'black', False)
    # his bed in the cupboard
    idoor(c, 6, 2, -11, 'east', 'spruce', True); F.bed_simple(c, 8, 2, -13, 'south', 'white', 'light_blue', 'spruce'); P(c, 7.5, 2, -9.7, 'suitcase', 180, .5); c.set(7, 2, -13, 'barrel[facing=up]'); P(c, 7.5, 3, -12.5, 'oil_lamp', 0, .32); lit(c, 7, 4, -12, 12)
    P(c, 5.0, 3.2, 1.02, 'barber_pole', 0, 1.2, on='wall'); P(c, 9.0, 3.2, 1.02, 'barber_pole', 0, 1.2, on='wall'); P(c, 2.5, 5.9, 1.04, 'awning_blue', 0, 1.1, on='wall'); P(c, 9.6, 6.4, 1.75, 'sign_tooth', 90, 1.2); c.sign(5, 7, 1, ['理发 · 拔牙'], facing='south', wood='pale_oak', color='blue', glow=True); A.lamp_wall(c.frame(8, 6, 0), 'electrica')


# ================================================================== the photographer
def photo(w):
    c = w.frame(-109, 69, -117, 0); W, D, H = 13, 18, 7; sch = 'cal_tierra'
    shell(c, W, D, H, sch, .3); cornice(c, W, 7, 'sandstone')
    room(c, 1, -5, 11, -2, 2, 4, 'red_terracotta', 'dark_oak_planks', 'stripped_dark_oak_log', 'yellow_terracotta', framed('spruce_planks', 'dark_oak_planks'), 'dark_oak_planks', 'dark_oak', 3)
    room(c, 1, -16, 7, -7, 2, 5, 'light_gray_terracotta', 'spruce_planks', None, 'white_terracotta', framed('oak_planks', 'spruce_planks'), None, None); room(c, 9, -12, 11, -7, 2, 4, 'black_terracotta', 'polished_blackstone', None, None, 'polished_blackstone', 'black_terracotta', None); room(c, 9, -16, 11, -14, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', None)
    showwin(c, 1, 3, trim='sandstone', fan='orange_stained_glass_pane'); front_door(c, 6, 2, 3, sch, 'glass', True, 'spruce'); A.window_reja(c.frame(10, 3, 0), 2, 2, sch, 'lattice', True, False); window_in(c, 10, 3, 2, 2)
    # reception: everybody who ever stood still
    P(c, 1.02, 2.6, -3.5, 'portraits', 270, 1.15, on='wall'); P(c, 3.4, 2.7, -4.98, 'portraits', 0, 1., on='wall'); c.painting(9, 4, -5, 'south', 'macondo:founders_portrait'); P(c, 8.98 + 2.98, 2.9, -3.6, 'portraits', 90, .95, on='wall')
    P(c, 1.8, 2.5, -.5, 'daguerreotype_camera', 0, .55); P(c, 3.2, 2.5, -.4, 'portraits', 0, .55, on='floor'); P(c, 9.4, 2, -3.4, 'tabouret', 0, 1.2); P(c, 9.4, 2.82, -3.4, 'book_stack', 20, .4); P(c, 10.6, 2, -3.6, 'bentwood_chair', 90); P(c, 4.4, 2, -2.8, 'bentwood_chair', 160); P(c, 5.6, 2, -2.9, 'rug_a', 90, .7); lamp(c, 3.4, 6, -3.2, 'lamp_amber', .6); lamp(c, 9.4, 6, -3.2, 'lamp_star', .55)
    sign(c, 11, 3, -5, 'south', ['死者八折', '他们不动'], 'dark_oak', 'yellow')
    # studio under the slanting glass
    c.clear(1, 7, -16, 7, 9, -7)
    for i, z in enumerate(range(-16, -6)):
        y = 7 + (z + 16) // 4; c.fill(1, y, z, 7, y, z, 'light_gray_stained_glass'); c.fill(0, 7, z, 0, y, z, 'spruce_planks'); c.fill(8, 7, z, 8, y, z, 'spruce_planks')
        if z % 4 == 0: c.fill(4, y, z, 4, y, z, 'spruce_planks')
    c.fill(0, 7, -6, 8, 9, -6, 'spruce_planks'); c.fill(0, 10, -6, 8, 10, -6, S('spruce_slab')); c.fill(4, 7, -16, 4, 7, -13, 'stripped_spruce_log[axis=z]'); c.fill(4, 8, -12, 4, 8, -9, 'stripped_spruce_log[axis=z]'); c.fill(4, 9, -8, 4, 9, -7, 'stripped_spruce_log[axis=z]')
    gap(c, 3, -6, 4, -6, 2, 3, 'spruce_planks')
    P(c, 4.0, 2.05, -15.9, 'backdrop', 0, 1.5); P(c, 4, 2, -14, 'rug_e', 90, 1.); P(c, 5.4, 2, -14.4, 'bentwood_chair', 10, .72); P(c, 2.5, 2, -14.4, 'vase_mixed', 0, 1.3)
    person(c, 5.4, 2.5, -14.3, 'townswoman_a', 5, sit=True, hat=False); person(c, 4.2, 2, -14.5, 'townsman_a', 355); P(c, 4.4, 2, -9.2, 'daguerreotype_camera', 180, 1.05); person(c, 5.5, 2, -8.3, 'turks_arab_d', 150)
    P(c, 1.8, 2, -12.4, 'dummy_dress', 60, .9); P(c, 1.6, 2, -10.4, 'umbrella', 30, .7); P(c, 7.4, 2, -12, 'horse', 60, 1.3); P(c, 7.3, 2, -9.6, 'mirror', 300, 1.1); P(c, 1.7, 2, -8.2, 'trunk_stack', 90, .9); P(c, 6.6, 2, -7.6, 'fezzes', 0, .8); lit(c, 4, 6, -10, 12); lit(c, 4, 5, -14, 12)
    # darkroom
    idoor(c, 8, 2, -9, 'east', 'spruce', False); c.set(11, 5, -9, 'air'); lamp(c, 10.4, 6, -9.4, 'lamp_red', .6, 7); F.table(c, 11, 2, -10, 'west', 3, 1, 'dark_oak'); c.set(9, 2, -12, 'water_cauldron[level=3]'); P(c, 11.4, 3.05, -10.4, 'retort_stand', 90, .5); P(c, 11.4, 3.05, -8.9, 'shaving', 90, .45); P(c, 10.2, 4.3, -11.2, 'photos', 0, 1.1); shelves(c, 9, 11, 4, -12, 'south', (F.bottle(0x884400), F.bottle(0x2244aa), F.bottle(0x66aa33), 'glass_bottle', 'paper'), 'dark_oak', 1)
    c.sign(7, 4, -10, ['别开门', '里面有人', '正在出现'], facing='west', wood='dark_oak', color='red', glow=True)
    # God, attempt no. 41
    idoor(c, 10, 2, -13, 'north', 'spruce', True); F.cot(c, 11, 2, -16, 'south'); P(c, 9.6, 2, -15.4, 'book_stack', 0, .6); P(c, 9.5, 2.0, -14.4, 'candlestick'); lit(c, 9, 3, -15, 11); c.frame_item(10, 4, -16, 'south', '{id:"minecraft:light_gray_stained_glass_pane",count:1}'); c.sign(11, 4, -15, ['全家福', '拍了七次', '每次少一位'], facing='west', wood='spruce', color='white')
    c.fill(9, 7, -16, 11, 7, -1, 'terracotta'); c.fill(1, 7, -5, 8, 7, -1, 'terracotta'); A.parapet(c, 0, -5, 12, 0, 8, sch, 'stepped', 4, False, 's')
    P(c, 12.6, 5.6, 1.75, 'sign_camera', 90, 1.25); c.sign(5, 4, 1, ['光影照相馆', '一动不动', '一块二'], facing='south', wood='dark_oak', color='yellow', glow=True); P(c, 2.5, 5.7, 1.04, 'awning_plain', 0, 1.1, on='wall'); A.lamp_wall(c.frame(8, 5, 0), 'electrica')


# ================================================================== pawnshop: narrow, high, full
def pawn(w):
    c = w.frame(-118, 69, -117, 0); W, D, H = 9, 18, 11; sch = 'oliva'
    shell(c, W, D, H, sch, .5, free='w'); c.fill(0, 6, 0, 8, 6, 0, 'stripped_spruce_log[axis=x]')
    room(c, 1, -9, 7, -2, 2, 4, 'brown_terracotta', 'spruce_planks', 'stripped_spruce_log', None, 'spruce_planks', 'dark_oak_planks', 'stripped_dark_oak_log', 3); room(c, 1, -16, 7, -11, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    room(c, 1, -16, 7, -2, 7, 4, 'light_gray_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    A.door(c.frame(5, 2, 0), 2, 3, sch, 'flat', 'slab', False, True); c.clear(5, 2, -1, 6, 4, -1); c.fill(5, 1, -1, 6, 1, 0, 'spruce_planks'); showwin(c, 1, 3, trim='sandstone', fan='green_stained_glass_pane', wood='spruce')
    P(c, 1.5, 2.5, -.5, 'gramophone', 20, .5); P(c, 2.6, 2.5, -.4, 'compass_box', 0, .35); P(c, 3.5, 2.5, -.5, 'accordion', 0, .3); F.counter(c, 3, 2, -6, 'south', w=5, wood='spruce', glass=(0,)); c.fill(1, 4, -6, 5, 5, -6, 'iron_bars')
    P(c, 1.8, 3.05, -5.5, 'scales', 180, .45); P(c, 4.6, 3.05, -5.5, 'ledger', 180); person(c, 3.4, 2, -6.8, 'arab_merchant', 0)
    for x, y, n, k in ((1.4, 3.9, 'violin', .7), (2.3, 3.8, 'sabre', .35), (3.4, 4.0, 'dial', .5), (4.4, 3.8, 'mandolin', .6)): P(c, x, y, -8.98, n, 0, k, on='wall')
    P(c, 1.8, 2, -8.4, 'sewing_machine', 0, .8); P(c, 3.4, 2, -8.4, 'bird_cage_tall', 0, .7); P(c, 4.6, 2, -8.4, 'longcase', 0, .9); P(c, 7.6, 2, -7.4, 'wicker_rocking_chair', 100, .75); P(c, 7.98, 3, -4.4, 'mirror', 90, .9, on='wall'); P(c, 7.5, 2, -3.6, 'bicycle', 170, .55); P(c, 1.4, 2, -3.2, 'trunk_stack', 290, .7); c.painting(1, 4, -4, 'east', 'macondo:colonel_portrait')
    for i, n in enumerate(('chamberpot_gold', 'candelabra')): None
    lamp(c, 3, 6, -3.6, 'lamp_green', .6, 13); lamp(c, 5.6, 6, -7, 'lamp_star', .5, 13); sign(c, 6, 4, -9, 'south', ['当期三月', '过期归我', '眼泪不计息'], 'spruce', 'yellow')
    # behind the curtain: what people leave
    gap(c, 7, -10, 7, -10, 2, 2, 'spruce_planks'); steps(c, 1, 2, -16, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); P(c, 6.3, 2, -13.4, 'pianola_open_guts', 90, .95)
    P(c, 1.7, 2, -12.4, 'telescope', 60, .7); P(c, 3, 2, -11.7, 'rifles_stack', 0, .42); P(c, 3.6, 2, -13.6, 'trunk_stack', 30, .8); shelves(c, 2, 5, 4, -11, 'north', ('clock', 'spyglass', 'candle', 'compass', 'bell', 'goat_horn', 'leather_boots', 'iron_sword'), 'spruce', 1); lantern(c, 4, 5, -13); P(c, 5.2, 2, -11.8, 'saint_joseph_whole', 200, .5)
    sign(c, 7, 4, -12, 'west', ['假牙一副', '等主人', '笑着来取'], 'spruce', 'white', False)
    # loft under the roof: only one of everything
    steps(c, 1, 2, -16, 'east', 5, 'spruce_stairs', 1, 'spruce_planks'); c.fill(2, 7, -15, 4, 7, -15, 'spruce_fence')
    P(c, 6.6, 7, -14.8, 'bathtub', 90, .7); P(c, 6.8, 7, -11.6, 'umbrella', 40, .55); P(c, 1.8, 7, -12.4, 'dummy_bride', 60, .95); P(c, 6.9, 7, -9.4, 'cello', 110, 1.); P(c, 1.6, 7, -9.8, 'shroud_frame', 270, .8); P(c, 6.6, 7, -6.8, 'suitcase_gypsy', 90); c.set(1, 7, -8, 'barrel[facing=up]'); P(c, 1.5, 8, -7.5, 'typewriter', 270)
    P(c, 4, 7, -8, 'rug_f', 0, .9); P(c, 4.2, 7, -3.4, 'wicker_rocking_chair', 0, .8); P(c, 6.7, 7, -3.4, 'gramophone', 120, .7); P(c, 1.6, 7, -3.4, 'rolls', 200, .8); P(c, 3.8, 10.9, -11, 'bird_cage_small', 0, None, on='ceiling'); lantern(c, 4, 10, -8); lantern(c, 4, 10, -13); P(c, 4.2, 7, -5.4, 'chess_board', 20, .4); P(c, 7.98, 8.2, -5.0, 'sabre', 90, .4, on='wall')
    for x, y, z, n in ((1.02, 8.4, -5, 'mirror'),): P(c, x, y, z, n, 270, .8, on='wall')
    for u in (2, 6): shutters(c, u, 8, 1, 2, sch, 'half')
    ro = A.roof(c, [(-1, -18, 9, 1)], 12, 'teja_vieja', .5, 'ns', eave='spruce'); gables(c, ro, (('s', 0), ('n', -17)), 0, 8, 12, 'cal', sch, .5)
    P(c, 4.4, 5.8, 1.75, 'sign_key', 90, 1.2); c.sign(4, 4, 1, ['当铺', '什么都收', '除了丈夫'], facing='south', wood='spruce', color='yellow', glow=True); A.lamp_wall(c.frame(7, 5, 0), 'aceite')


# ================================================================== after the rain: wreaths and coffins at the cemetery path
def wreaths(w):
    c = w.frame(-138, 69, -117, 0); W, D, H = 13, 18, 7; sch = 'cal_verde'
    shell(c, W, D, H, sch, .75, 'cal', free='e')
    room(c, 1, -8, 11, -2, 2, 4, 'green_terracotta', 'warped_planks', None, 'light_gray_terracotta', 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 1, -16, 6, -10, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'packed_mud', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 8, -16, 11, -10, 2, 4, 'light_gray_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    mould(c, 0, 1, -17, 12, 5, 0, .34); front_door(c, 5, 2, 3, sch, 'lattice', True, 'warped'); A.window_reja(c.frame(1, 3, 0), 2, 2, sch, 'wood', True, False); window_in(c, 1, 3, 2, 2); A.window_reja(c.frame(9, 3, 0), 2, 2, sch, 'wood', True, False); window_in(c, 9, 3, 2, 2)
    for x, y, z, k, yw, s in ((2, 2, -7.2, 'wreath_a', 0, .95), (4, 2, -7.3, 'wreath_c', 0, 1.), (1.8, 2, -4.2, 'wreath_b', 270, .9), (10.8, 2, -4.6, 'wreath_c', 90, 1.), (10.6, 2, -2.8, 'wreath_a', 120, .8)): P(c, x, y, z, k, yw, s)
    for x, k in ((6.6, 'wreath_b'), (8.2, 'wreath_a')): P(c, x, 3.4, -7.98, k, 0, .6, on='wall')
    F.table(c, 7, 2, -4, 'south', 3, 1, 'spruce'); P(c, 6.6, 3.05, -3.5, 'vase_dry', 0, .6); P(c, 7.6, 3.05, -3.5, 'ledger'); c.set(8, 3, -4, 'potted_fern'); person(c, 7.4, 2, -5.0, 'townswoman_a', 0)
    P(c, 5.0, 2, -5.6, 'coffin_child', 20, .55); lantern(c, 6, 5, -5); lantern(c, 9, 5, -7); sign(c, 11, 4, -7, 'west', ['花圈写好了', '名字空着'], 'warped', 'white')
    # coffin maker
    idoor(c, 3, 2, -9, 'north', 'spruce', True); F.workbench(c, 2, 2, -16, 'south', 3)
    for z in (-14, -12): c.set(5, 2, z, 'spruce_fence'); c.set(3, 2, z, 'spruce_fence') if z == -12 else None
    P(c, 5.3, 3.02, -12.6, 'coffin', 90, 1.1); P(c, 3.4, 2, -13.2, 'coffin_open', 80, 1.05); P(c, 1.3, 3.4, -14.2, 'coffin_white', 270, .8, pitch=0) if c.name(1, 3, -15) == 'air' else None
    solid(c, (5, 2, -13)); P(c, 3.4, 2, -13.4, 'shavings', 0, 1.1)
    P(c, 1.7, 2, -11.5, 'coffin_child', 90, .5); c.sign(4, 4, -10, ['定做：两米三', '乘一米一', '铁板钢栓'], facing='north', wood='spruce', color='white'); lantern(c, 4, 5, -14); c.replace(1, 1, -16, 6, 1, -10, 'packed_mud', {'packed_mud': 3, 'coarse_dirt': 1, 'mud': 1}, .5); P(c, 6.4, 2, -10.7, 'pickaxe', 200, .9)
    # the widow's room, still drying
    idoor(c, 9, 2, -9, 'north', 'spruce', True); F.bed_simple(c, 11, 2, -16, 'south', 'white', 'black', 'spruce'); P(c, 8.6, 2, -15.4, 'commode', 0, .7); c.painting(11, 4, -13, 'west', 'macondo:saint_a'); P(c, 10, 2, -12.4, 'rug_f', 0, .8); P(c, 8.6, 2, -11.6, 'wicker_rocking_chair', 280, .7); P(c, 11.5, 2, -10.8, 'umbrella', 20, .6); lantern(c, 10, 5, -12); c.set(8, 5, -16, 'cobweb'); c.set(8, 2, -13, 'water_cauldron[level=1]')
    ro = A.roof(c, [(-1, -18, 13, 1)], 8, 'teja_vieja', .5, 'ew', eave='spruce'); gables(c, ro, (('w', 0), ('e', 12)), -17, 0, 8, 'cal', sch, .8)
    P(c, 3.6, 2 - .5, 1.6, 'wreath_b', 10, 1.); P(c, 8.6, 1.5, 1.7, 'wreath_c', 350, 1.1); c.sign(4, 5, 1, ['花圈与棺木', '高地来的', '老手艺'], facing='south', wood='warped', color='white', glow=True); A.lamp_wall(c.frame(8, 5, 0), 'aceite')


# ================================================================== the last shop: the tailor's window
def tailor(w):
    c = w.frame(-150, 69, -117, 0); W, D, H = 12, 18, 7; sch = 'gris'
    shell(c, W, D, H, sch, .85, 'clapboard', free='we')
    room(c, 1, -9, 10, -2, 2, 4, 'light_gray_terracotta', 'spruce_planks', None, 'green_terracotta', 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 1, -16, 5, -11, 2, 4, 'packed_mud', 'spruce_planks', None, None, 'packed_mud', 'spruce_planks', 'stripped_spruce_log', 3); room(c, 7, -16, 10, -11, 2, 4, 'light_gray_terracotta', 'spruce_planks', None, None, 'spruce_planks', 'spruce_planks', 'stripped_spruce_log', 3)
    mould(c, 0, 1, -17, 11, 5, 0, .4); c.replace(1, 1, -9, 10, 1, -2, 'spruce_planks', {'packed_mud': 2, 'moss_block': 2, 'mud': 1, 'oak_planks': 2}, .28)
    showwin(c, 1, 3, trim='spruce', glass='gray_stained_glass_pane', fan='gray_stained_glass_pane', wood='spruce'); showwin(c, 8, 2, trim='spruce', glass='gray_stained_glass_pane', fan='gray_stained_glass_pane', wood='spruce'); A.door(c.frame(5, 2, 0), 2, 3, sch, 'flat', None, False, True); c.clear(5, 2, -1, 6, 4, -1); c.fill(5, 1, -1, 6, 1, 0, 'spruce_planks'); c.set(6, 2, 0, 'air'); c.set(6, 3, 0, 'air')
    for x, k in ((1.6, 'dummy_mould'), (2.6, 'dummy_bare'), (3.4, 'dummy_bride'), (8.5, 'dummy_mould'), (9.4, 'dummy_suit')): P(c, x, 2.5, -.55, k, 0, .85)
    for x, z, k, yw in ((2.0, -7.6, 'dummy_bare', 20), (3.6, -8, 'dummy_mould', 350), (9.7, -7.6, 'dummy_suit', 330), (7.8, -8.2, 'dummy_bare', 10)): P(c, x, 2, z, k, yw)
    F.counter(c, 5, 2, -6, 'south', w=4, wood='spruce'); P(c, 4.6, 3.05, -5.5, 'bolts_old', 90, .5); P(c, 6.4, 3.05, -5.6, 'scales', 180, .4); P(c, 1.7, 2, -4.6, 'sewing_machine', 270, .8); P(c, 9.98 + 1, 2.4, -5, 'mirror', 90, 1.2, on='wall'); P(c, 5.4, 5.9, -8.98 + .3, 'drape_old', 0, .9, on='ceiling'); P(c, 9.8, 2, -3.0, 'bolts_old', 0, .7)
    for x, z in ((1.6, -8.98 + .02), (8.4, -8.98 + .02)): P(c, x, 4.9, z, 'cobweb', 0, .9, on='wall')
    P(c, 6.9, 2, -4.4, 'ants_trail', 40, .6); P(c, 4.4, 2, -4.6, 'ants_trail', 100, .5); lantern(c, 7, 5, -4); lit(c, 3, 4, -7, 6); sign(c, 10, 4, -8, 'west', ['头另外算钱', '一直没到货'], 'spruce', 'white'); c.set(1, 5, -9, 'cobweb'); c.set(10, 5, -2, 'cobweb')
    # rain got in here: a corner of the roof is gone
    idoor(c, 3, 2, -10, 'north', 'spruce', True); P(c, 2.0, 2, -15.2, 'bolts_old', 20, .9); P(c, 4.8, 2, -14.4, 'dummy_mould', 210, 1.); 
    for x, z, s in ((2, -13, 'fern'), (3, -13, 'short_grass'), (4, -12, 'fern'), (1, -12, 'brown_mushroom'), (4, -15, 'short_grass')): c.set(x, 1, z, 'moss_block'); c.set(x, 2, z, s)
    idoor(c, 8, 2, -10, 'north', 'spruce', True); F.cot(c, 10, 2, -16, 'south'); P(c, 7.6, 2, -15.4, 'trunk_stack', 0, .7); P(c, 9.8, 2, -11.8, 'tabouret', 0, .9); P(c, 9.8, 2.62, -11.8, 'tray', 0, .4); lantern(c, 9, 5, -13); c.painting(7, 4, -14, 'east', 'macondo:cinema_poster_b')
    ro = A.roof(c, [(-1, -18, 12, 1)], 8, ['mud', 'granite', 'exposed_copper', 'exposed_copper', 'granite', 'new_copper', 'polished_granite_', 'mud'], .5, 'ew', ridge=None, eave='spruce'); gables(c, ro, (('w', 0), ('e', 11)), -17, 0, 8, 'acacia_log')
    for x, z in ((2, -14), (3, -14), (2, -13), (3, -13), (3, -12), (2, -15)): c.clear(x, 6, z, x, 14, z)
    person(c, 6.6, 1.5, 1.6 - .2, 'arab_merchant', 20); P(c, 4.6, 1.5, 1.7, 'wicker_rocking_chair', 340, .8); c.sign(7, 5, 1, ['裁缝', '改大改小', '改不回来'], facing='south', wood='spruce', color='white', glow=True); A.lamp_wall(c.frame(4, 5, 0), 'aceite'); P(c, 11.6, 5.6, 1.75, 'sign_dummy', 90, 1.2)


def build(w): carpets(w); alley(w); gamble(w); barber(w); photo(w); pawn(w); wreaths(w); tailor(w)
