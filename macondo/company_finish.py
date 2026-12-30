"""Second pass over the banana company's town: papers and ceilings of every room, what still lacked in them, people and small life outside.
zone_company.build calls rooms(w) after the houses stand and outside(w) at the end."""
import math

import numpy as np

from . import arch as A
from . import company_decor as DC
from . import furn as F
from .blocks import S, AIR
from .zone_house_kit import melt

LAMPS = {'herbert': 'lamp_tiffany', 'hydrologist': 'lamp_opal', 'engineer': 'pendant', 'agronomist': 'lamp_tiffany', 'clerks': 'pendant', 'teacher': 'lamp_silk', 'doctor': 'lamp_silk', 'chaplain': 'lamp_opal', 'topographer': 'pendant', 'mansion': 'lamp_opal', 'club': 'lamp_tiffany',
         'office': 'pendant', 'exchange': 'lamp_opal', 'commissary': 'pendant', 'hospital': 'lamp_opal'}

# part: for each of its storeys {room: (paper, ceiling)}
PAPER = {
    'herbert': [{'A': ('sepia', 'cream'), 'B': ('butterfly', None), 'C': ('gold', None), 'E': ('green_tile', None)}],
    'hydrologist': [{'A': ('waves', None), 'B': ('rain', 'blue'), 'C': ('blue', None), 'E': ('fishes', None)}],
    'engineer': [{'A': ('pin', None), 'B': ('balloons', 'sky'), 'C': ('railway', None), 'E': ('black_tile', None), 'L': ('blueprint', None)}],
    'agronomist': [{'L': ('surgery', 'mint'), 'A': ('fern', None), 'C': ('botanical', None), 'E': ('yellow_tile', None)}],
    'clerks': [{'A': ('clerks', None), 'E': ('smoke', None), 'W': ('white', None), 'C': ('tobacco', None), 'K': ('red_tile', None)}],
    'teacher': [{'A': ('violet', 'rose'), 'K': ('blue_tile', None), 'L': ('library', None), 'C': ('school', None), 'P': ('office', None)}],
    'doctor': [{'A': ('blue', 'blue'), 'B': ('white', None), 'C': ('red_tile', None), 'P': ('ward', None), 'L': ('roses', None)}],
    'chaplain': [{'A': ('archive', None), 'S': ('sacristy', None), 'C': ('stars', None), 'K': ('white', None)}],
    'topographer': [{'M': ('contour', None), 'A': ('jungle', None), 'C': ('gold', None), 'T': ('smoke', None)}],
    'mansion': [{'K': ('black_tile', 'cream'), 'E': ('banana', 'tin_gold'), 'O': ('oak', 'coffer'), 'S': ('salon', 'tin'), 'H': ('hall', 'tin_gold'), 'L': ('library', 'coffer')},
                {'P': ('patricia', 'rose'), 'T': ('fishes', 'tin'), 'M': ('toile', 'blue'), 'U': ('archive', None), 'V': ('hall', 'tin'), 'Y': ('jungle', 'mint')}],
    'club': [{'A': ('ballroom', None), 'B': ('bar', 'coffer_red'), 'C': ('cards', 'coffer'), 'W': ('deco', 'rose'), 'L': ('oak', 'tin_green'), 'K': ('white', 'tin')}],
    'office': [{'P': ('archive', 'tin'), 'A': ('archive', 'tin'), 'X': ('office', 'tin'), 'T': ('office', 'tin'), 'L': ('redwood', 'tin_gold')},
               {'C': ('oak', 'coffer'), 'R': ('clouds', 'sky'), 'X': ('office', None), 'Z': ('pin', None), 'J': ('redwood', 'coffer_red'), 'Q': ('office', None)}],
    'exchange': [{'S': ('gold', None), 'B': ('archive', None)}],
    'commissary': [{'R': ('smoke', None), 'V': ('white', None), 'J': ('tobacco', None), 'S': ('yellow_tile', None)}],
    'hospital': [{'O': ('surgery', 'mint'), 'P': ('green_tile', None), 'N': ('blue', None), 'W': ('ward', None), 'R': ('ward', None)}],
    'ruin': [{'A': ('sky_torn', None), 'B': ('butterfly_torn', None), 'C': ('clerks_torn', None), 'E': ('tiles_torn', None)}]}


def rooms(w, houses):
    """Papers and ceilings; houses = {part: [House, ...]}."""
    for p, storeys in PAPER.items():
        for h, plan in zip(houses.get(p, ()), storeys):
            for q, (pap, ceil) in plan.items():
                f, W, D = h.rooms[q]; DC.paper(f, W, D, h.H, pap)
                if ceil: DC.ceiling(f, W, D, h.H, ceil)


# ================================================================== vaults: the ceiling goes up into the roof
def vault(h, q, rise, stair='smooth_quartz_stairs', body='smooth_quartz', plate=None):
    """Coved ceiling over room q: `rise` steps of upside-down stairs in from the walls, a flat field in the middle with a painted plate."""
    c = h.c; x0, z0, x1, z1 = h.rect[q]; t = h.F + h.H; c.fill(x0, t, z0, x1, t, z1, AIR)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = {'west': x - x0, 'east': x1 - x, 'north': z - z0, 'south': z1 - z}; f = min(e, key=e.get); k = min(e[f], rise); top = h.roof.at(x, z)
            for y in range(t + 1, t + 1 + k): y < top and c.set(x, y, z, AIR)
            for y in (t + 1 + k, t + 2 + k): y < top and c.set(x, y, z, S(stair, facing=f, half='top') if k < rise and y == t + 1 + k else body)
    f, W, D = h.rooms[q]
    if plate and W > 2 * rise and D > 2 * rise: DC.ceiling(f, W - 2 * rise, D - 2 * rise, h.H + rise, plate, x0=rise, z0=rise)


def vaults(at):
    if 'club' in at: vault(at['club'][0], 'A', 4, plate='tin_gold')
    if 'chaplain' in at: vault(at['chaplain'][0], 'C', 2, plate='stars')


# ================================================================== what the rooms still lacked
def more(w, at):
    from . import zone_company as Z
    put, who, P = Z.pc.put, Z.who, Z.put; R = lambda p, q, i=0: at[p][i].rooms[q][0] if p in at else None
    f = R('hydrologist', 'C')
    if f: put(f, 6.4, .56, .6, 'newspaper', 20)
    f = R('engineer', 'L')
    if f: put(f, 3.2, 1.05, 1.6, 'mini_train', 12, .8); put(f, 6.5, 1.92, .5, 'radio', 0)
    f = R('agronomist', 'C')
    if f: put(f, 9.45, 0, 1.6, 'tea_table', 0); put(f, 9.45, .82, 1.6, 'radio', 90, .5)
    f = R('clerks', 'C')
    if f: put(f, 6.7, 0, 4.3, 'beer_crate', 15); put(f, 8.1, .56, 2.6, 'newspaper', -20); put(f, 5.6, .02, 4.2, 'newspaper', 70); who(f, 9.5, .5, .8, 'gaston', 0, sit=True, hat=False)
    f = R('clerks', 'E')
    if f: put(f, 3.2, .02, 3.3, 'newspaper', 30)
    f = R('mansion', 'E')
    if f: put(f, 8.3, 0, 5.2, 'tea_trolley', 180)
    f = R('mansion', 'L')
    if f: put(f, 2.6, 1.08, 6.5, 'radio', 180)
    f = R('mansion', 'Y', 1)
    if f: put(f, 3.8, .96, 4.8, 'newspaper', 40, .3)
    f = R('mansion', 'M', 1)
    if f: put(f, 2.6, .02, 4.6, 'newspaper', 10)
    f = R('club', 'L')
    if f: put(f, 4.4, .56, 4.2, 'newspaper', 15, .34); who(f, 6.5, .5, 4.9, 'mr_herbert', 90, sit=True, hat=False, hand=False); put(f, .6, 0, 3.2, 'tea_trolley', -90)
    f = R('club', 'A')
    if f:                                                                            # Saturday, and everybody who counts
        for x, z, a, m, l in ((11.4, 3.6, 75, 'townsman_b', 'mercedes_pharmacist'), (6.2, 2.4, 200, 'officer', 'townswoman_b')):
            r = math.radians(a); d = .34; who(f, x + d * math.sin(r), 0, z - d * math.cos(r), m, a, hat=False, hand=False); who(f, x - d * math.sin(r), 0, z + d * math.cos(r), l, a + 180, hat=False, hand=False)
        who(f, 5.5, .5, .6, 'townswoman_a', 0, sit=True, hat=False); who(f, 14.6, 0, 7.8, 'townsman_a', 150, hat=False, hand=False); put(f, 13.4, 0, 7.9, 'tea_trolley', 170)
    f = R('office', 'T')
    if f: put(f, .42, 0, 2.9, 'stat_board', -90); put(f, 15.5, 0, .6, 'water_cooler', 0); who(f, 9.5, .5, .5, 'townswoman_b', 0, sit=True, hat=False); who(f, 1.5, .5, 3.5, 'townswoman_a', 0, sit=True, hat=False); put(f, 12.4, .02, 5.2, 'newspaper', 25)
    f = R('office', 'A')
    if f: put(f, 8.2, 0, 1.3, 'file_piles', -90); put(f, .8, 0, 3.1, 'file_piles', 100, .8)
    f = R('office', 'Q', 1)
    if f: put(f, .6, 0, 4.4, 'water_cooler', -90); who(f, 5.5, .5, 3.5, 'townsman_b', 90, sit=True)
    f = R('office', 'C', 1)
    if f: put(f, 4., 1.05, 1.5, 'newspaper', 12); put(f, .5, 0, .6, 'water_cooler', 0)
    f = R('office', 'J', 1)
    if f: who(f, 3.5, .5, .6, 'townsman_a', 0, sit=True, hat=False); put(f, 2.6, 1.05, 1.7, 'newspaper', -8, .3)
    f = R('hospital', 'W')
    if f: lie(f, 2.5, .72, 2.05, 'worker', 'north'); who(f, 9.5, .62, 1.6, 'worker_woman', 0, sit=True, hat=False)
    f = R('hospital', 'O')
    if f: put(f, 5.7, 0, 2.6, 'tea_trolley', 90, .92); put(f, 1.5, 0, 3.4, 'cot_iron', 90, .8); put(f, 2.3, .02, 2.2, 'oil_stain', 30, .5)
    f = R('commissary', 'R')
    if f: put(f, 2.6, 1.05 - 1.05, 1.3, 'beer_crate', 15); [put(f, x, 3.1, z, 'ham_hung', x * 50, .9) for x, z in ((3.4, 2.2), (5.2, 2.6))]
    f = R('hospital', 'R')
    if f: who(f, 4.6, .5, 3.4, 'worker', 180, sit=True, hand=False); put(f, 7.4, 0, .7, 'water_cooler', 90)
    f = R('commissary', 'S')
    if f: who(f, 4.7, 0, 4.2, 'worker_woman', 170); put(f, 9.6, 1.1, 2.6, 'newspaper', 10)
    f = R('doctor', 'P')
    if f: who(f, 5.6, .5, 4.4, 'worker_woman', 180, sit=True, hat=False); who(f, 6.6, .5, 4.4, 'child_boy', 180, sit=True)
    f = R('chaplain', 'C')
    if f: who(f, 4.5, .5, 2.5, 'townswoman_a', 90, sit=True)


def lie(f, x, y, z, name, head, **k):
    """Somebody lying down, feet at (x, z), head towards `head`.  The game turns a sleeper by the angle west 0, south 90, east 180, north 270, not by his yaw."""
    from . import zone_company as Z
    a = {'west': 0, 'south': 90, 'east': 180, 'north': 270}[f.dir(head)] - 90 * f.k; Z.who(f, x, y, z, name, a, pose='sleeping', hat=False, hand=False, cape=False, **k)


# ================================================================== the barracks from inside: twelve rooms of four paces by four
def bunks(w, R):
    from . import zone_company as Z
    put, who, P, pin, items, light, hang = Z.pc.put, Z.who, Z.put, Z.pin, Z.items, Z.light, Z.hang
    lamp = lambda f, x, z: f.set(x, 2, z, S('lantern', hanging=True)); hats = lambda f, x, face, y=1.55: Z.pc.wall(f, *((x, y, 1) if face in ('east', 'west') else (1, y, x)), face, 'hats_wall', .9)
    line = lambda f, z, y=.12: f.prop(2, y + 28 / 16 - .43, z, 'shirts_line', (1.32, 1, 1), 0); slung = lambda f, z, y, k: f.prop(2, y + 1.01, z, 'hammock_' + k, (1.32, 1, 1), 0)
    # 1 six of one family
    f = R[0]; put(f, .55, 0, 1, 'cot_iron', 180); who(f, .8, .62, 1.7, 'worker_woman', -90, sit=True, hat=False); F.crib(f, 3, 0, 0, 'south', 'yellow', False); F.straw_mat(f, 3, 0, 2, 'north', 'red'); F.straw_mat(f, 2, 0, 2, 'north', 'green'); who(f, 1.5, 0, 2.8, 'child_girl', 120); line(f, 2.6); put(f, .6, 0, 3.4, 'bundle', 30); lamp(f, 1, 1); put(f, 1.6, .02, 1.3, 'tin_plates', 20)
    # 2 cards for vouchers
    f = R[1]; f.set(1, 0, 1, 'barrel'); P(f, 1.5, 1, 1.5, 'playing_cards', 20, .3); put(f, 1.2, 1, 1.8, 'voucher', 40, .24); who(f, 2.7, .5, 1.5, 'worker', 90, hand=False, sit=True); f.set(2, 0, 1, S('spruce_slab')); f.set(0, 0, 1, S('spruce_slab')); who(f, .4, .5, 1.5, 'townsman_b', -90, sit=True); slung(f, 3.4, 1.0, 'red'); hats(f, 3, 'west'); F.straw_mat(f, 1, 0, 3, 'east', 'green'); lamp(f, 1, 2); put(f, 3.4, 0, .5, 'beer_crate', 80, .6)
    # 3 seven sleepers, four beds
    f = R[2]; [F.cot(f, x, 0, 0, 'south') for x in (0, 3)]; lie(f, .5, .68, 1.95, 'worker', 'north'); lie(f, 3.5, .68, 1.95, 'townsman_b', 'north'); [slung(f, z, y, k) for z, y, k in ((2.5, .1, 'red'), (3.4, .1, 'white'), (2.6, .95, 'white'), (3.4, .95, 'red'))]; [put(f, 1.3 + i * .55, 0, .7 + i * .5, 'shoes_c', i * 80, .32) for i in range(3)]; lamp(f, 2, 0); f.sign(3, 1, 2, ['床位：四', '人：七', '轮流做梦'], facing='west', wood='spruce')
    # 4 the shrine
    f = R[3]; f.set(3, 0, 1, 'barrel'); put(f, 3.45, 1, 1.5, 'shrine_box', 90); f.set(3, 0, 0, 'spruce_planks'); f.set(3, 1, 0, 'white_candle[candles=4,lit=true]'); f.set(3, 0, 2, 'spruce_planks'); f.set(3, 1, 2, 'red_candle[candles=3,lit=true]'); f.painting(0, 1, 1, 'east', 'macondo:saint_a'); F.straw_mat(f, 0, 0, 2, 'north', 'blue'); F.straw_mat(f, 1, 0, 2, 'north', 'brown'); who(f, 2.1, 0, 1.5, 'worker_woman', -90, hat=False, pose='crouching'); put(f, .5, 0, .6, 'bundle', 60, .7); light(f, 1, 2, 2, 12); [Z.F._d(f, 3.2, 1.9 + i * .3, .4 + i * .5, 'pink_wool' if i % 2 else 'yellow_wool', (.16, .16, .16), 45) for i in range(5)]
    # 5 the seamstress who sews the company's flags out of the company's sacks
    f = R[4]; P(f, .8, 0, .7, 'sewing_machine', 0, .72); F.chair(f, 0, 0, 1, 'north', 'stool', 'spruce'); who(f, .6, .5, 1.6, 'worker_woman', 180, sit=True, hat=False); F.straw_mat(f, 3, 0, 2, 'north', 'pink'); line(f, 2.4); f.set(3, 0, 0, 'red_wool'); F._d(f, 3.5, 1, .5, 'yellow_wool', (.8, .3, .8), 20); F._d(f, 3.4, 1.3, .5, 'white_wool', (.7, .24, .7), -8); F._d(f, 1.6, 0, 2.6, 'yellow_wool', (.9, .03, .6), 14); F._d(f, 1.6, .03, 2.7, 'white_wool', (.9, .03, .24), 14); lamp(f, 1, 1); Z.pc.wall(f, 0, 1.2, 2, 'east', 'overalls'); pin(f, 3, 1, 1, 'west', 'shears')
    # 6 the sick man and the blue pills
    f = R[5]; put(f, .55, 0, 1, 'cot_iron', 180); lie(f, .55, .76, 1.9, 'worker', 'north'); f.set(1, 0, 0, 'barrel'); put(f, 1.5, 1, .5, 'pill_jar', 0, .34); P(f, 2.6, 0, .8, 'bedpan', 40); F.chair(f, 1, 0, 2, 'west', 'stool', 'spruce'); who(f, 1.4, .5, 2.4, 'worker_woman', 120, sit=True, hat=False); lamp(f, 2, 1); f.sign(3, 1, 0, ['发烧：一粒', '不发烧：', '一粒'], facing='west', wood='spruce'); F.straw_mat(f, 3, 0, 2, 'north', 'brown'); [put(f, 2.2 + i * .3, .02, 3.4 - i * .2, 'pill_jar', i * 50, .16) for i in range(3)]; slung(f, 3.4, .9, 'white')
    # 7 a meeting nobody attended, according to the company
    f = R[6]; f.set(1, 0, 2, 'spruce_planks'); f.set(1, 1, 2, 'lantern'); who(f, 2.4, 0, 3.2, 'jose_arcadio_segundo', 150); who(f, .5, .5, .7, 'worker', -30, sit=True); f.set(0, 0, 0, S('spruce_slab')); who(f, 3.5, .5, .7, 'townsman_b', 40, sit=True); f.set(3, 0, 0, S('spruce_slab')); [Z.pc.wall(f, x, y, z, k, 'strike_sheet') for x, y, z, k in ((0, 1.5, 1, 'east'), (0, 1.4, 3, 'east'), (3, 1.5, 2, 'west'))]; f.sign(3, 1, 3, ['每逢圣诞', '五十人', '一个马桶'], facing='west', wood='spruce'); Z.flat(f, .8, 1.02, 2.2, 'paper', .3, 40) ; put(f, 3.4, 0, 3.4, 'beer_crate', 0, .6); put(f, .5, 0, 3.4, 'bundle', -20, .7)
    # 8 wages: every wall is ham
    f = R[7]; F.straw_mat(f, 0, 0, 2, 'north', 'light_gray'); [put(f, x, 1.05, z, 'ham_hung', x * 70) for x, z in ((1.3, 1.4), (2.5, 2.3))]; [put(f, x, .01, z, 'voucher', q, k) for x, z, q, k in ((2.4, 1.2, 0, .9), (3.2, 2.2, 60, .8), (1.8, 2.7, 130, 1), (.9, .8, 200, .8), (3.1, 3.4, 20, .9))]; f.fill(1, 3, 1, 1, 2, 1, AIR); lamp(f, 2, 1); f.set(3, 0, 0, 'barrel'); put(f, 3.5, 1, .5, 'voucher', 30, .6); f.sign(3, 1, 2, ['一周工资', '＝火腿半只', '火腿在', '船上'], facing='west', wood='spruce'); who(f, .8, 0, 1.4, 'worker', -110, hand=False)
    # 9 the barber on Sundays
    f = R[8]; F.barber_chair(f, 1, 0, 1, 'west'); who(f, 1.5, .62, 1.5, 'townsman_b', 90, sit=True, hat=False); who(f, 2.5, 0, 1.5, 'arab_merchant', 90, hat=False); Z.pc.wall(f, 0, 1.6, 1, 'east', 'mirror_oval', .8); f.set(0, 0, 3, 'barrel'); P(f, .5, 1, 3.5, 'coffee_cup', 0); F.shelf(f, 0, 1, 2, 'east', ['shears', F.bottle(0x7FC0A0), 'brush'], 'spruce'); F.straw_mat(f, 3, 0, 2, 'north', 'red'); lamp(f, 1, 2); [Z.bits(f, (18 + i * 4, .1, 30 + (i * 7) % 9, 20 + i * 4, .5, 32 + (i * 7) % 9, 'black_concrete')) for i in range(4)]; f.sign(3, 1, 1, ['剪发：', '一张券', '听消息：', '两张'], facing='west', wood='spruce')
    # 10 music
    f = R[9]; P(f, .6, 0, .6, 'accordion', 30); f.click(.6, 0, .6, 'mac_accordion', .8, .7); put(f, 3.5, 0, 1.4, 'tiple', 80); f.set(1, 0, 3, 'barrel'); who(f, 1.5, 1, 3.4, 'francisco_the_man', 180, sit=True); f.set(3, 0, 3, 'barrel'); who(f, 3.4, 1, 3.4, 'worker', 170, sit=True, hand=False); F.straw_mat(f, 0, 0, 1, 'south', 'orange'); lamp(f, 1, 1); hats(f, 0, 'south'); f.emit(1.6, 1.6, 2.6, 'note', (.5, .2, .4), 1, 1, 24, 10)
    # 11 empty: beds made, nobody comes back for them
    f = R[10]; [F.straw_mat(f, x, 0, 1, 'south', 'white') for x in (0, 1, 2, 3)]; [P(f, x + .5, 0, .5, 'suitcase', x * 14 - 20, .4) for x in (0, 3)]; f.sign(2, 1, 3, ['他们星期五', '去了车站', '说好晚饭前', '回来'], facing='north', wood='spruce'); light(f, 1, 2, 2, 7); hats(f, 0, 'east'); Z.pc.wall(f, 3, 1.5, 2, 'west', 'strike_sheet'); put(f, 1.6, .02, 3.4, 'tin_plates', 0); put(f, 2.8, .02, 3.5, 'tin_plates', 160)
    # 12 the cook, her hens, what is left of a stem
    f = R[11]; F.hearth(f, 0, 0, 0, 'south', False); F.sack(f, 3.4, 0, .6, 'maize'); F.sack(f, 3.4, 0, 1.5, 'beans', .8); f.animal(2.4, 0, 2.6, 'chicken', 40, '{variant:"minecraft:warm"}'); f.animal(1.3, 0, 3.2, 'chicken', 200, '{variant:"minecraft:warm"}'); hang(f, 2.6, 3, 1.6, 'banana_stem', 0, scale=.4); F.straw_mat(f, 0, 0, 2, 'north', 'green'); light(f, 1, 2, 1, 11); who(f, 1.9, 0, 1.6, 'worker_woman', 150, hat=False); put(f, 3.4, 0, 3.2, 'tin_plates', 40); [Z.pc.wall(f, x, 1.75, 3, 'north', 'copper_pans', .5) for x in (0,)]
    for i, f in enumerate(R): DC.paper(f, 4, 4, 3, 'news', ('nsew', 'sw', 'new', 'nsw', 'se', 'nse')[i % 6], top=2)


# ================================================================== furniture of many displays becomes a few models a room
def fuse(w, houses):
    """Block displays of every room (and of the barracks, the garage, the club's bar ...) melted together: same look, a tenth of the entities."""
    B = [e for e in w.ents if e['id'] == 'minecraft:block_display' and 'Tags' not in e]; rest = [e for e in w.ents if not (e['id'] == 'minecraft:block_display' and 'Tags' not in e)]; box = []
    for p, hs in sorted(houses.items()):
        for i, h in enumerate(hs):
            for q, (f, W, D) in h.rooms.items(): a, b = f.pt(0, 0, 0), f.pt(W - 1, h.H, D - 1); box.append((f'c_{p}{i}{q.lower()}', min(a[0], b[0]) - .3, a[1] - 1.2, min(a[2], b[2]) - .3, max(a[0], b[0]) + 1.3, b[1] + 1.2, max(a[2], b[2]) + 1.3))
    box += [('c_garage', -230, 65, 10, -210, 76, 30), ('c_power', -210, 65, 10, -192, 76, 30), ('c_gate', -204, 66, -42, -191, 74, -33), ('c_lab', -334, 66, -119, -316, 80, -101)] + [(f'c_bunk{i}', -338 + 27 * (i // 4) + 5 * (i % 4), 70, 56, -333 + 27 * (i // 4) + 5 * (i % 4), 77, 62) for i in range(12)]
    left = B; w.ents[:] = rest; n = 0
    for nm, x0, y0, z0, x1, y1, z1 in box:
        P = [[float(v) for v in e['Pos']] for e in left]; m = [x0 <= p[0] < x1 and y0 <= p[1] < y1 and z0 <= p[2] < z1 for p in P]; g = [e for e, k in zip(left, m) if k]; left = [e for e, k in zip(left, m) if not k]
        if g: i0 = len(w.ents); w.ents.extend(g); n += melt(w, i0, nm)
    w.ents.extend(left)


# ================================================================== outside
def rag(w, x0, z0, x1, z1, G, d=5):
    """Worn earth does not end in a straight line: grass comes in, earth goes out."""
    X, Z = np.meshgrid(np.arange(x0 - d, x1 + d + 1), np.arange(z0 - d, z1 + d + 1)); o = np.maximum.reduce([x0 - X, X - x1, z0 - Z, Z - z1]); n = A.noise(X, 0 * X, Z, 2.6, 91) * .8 + A.noise(X, 0 * X, Z, 1.2, 92) * .2
    for x, z, k, v in zip(X.ravel(), Z.ravel(), o.ravel(), n.ravel()):
        a = w.name(x, G, z)
        if k > 0 and a == 'grass_block' and v > .42 + .09 * k and w.name(x, G + 1, z) in ('air', 'short_grass', 'fern', 'azure_bluet'): w.set(x, G, z, ('coarse_dirt', 'packed_mud', 'rooted_dirt')[int(v * 40) % 3]); w.set(x, G + 1, z, AIR)
        elif -3 < k <= 0 and a in ('packed_mud', 'coarse_dirt', 'rooted_dirt') and v < .40 + .05 * k: w.set(x, G, z, 'grass_block'); w.is_air(x, G + 1, z) and v < .34 and w.set(x, G + 1, z, 'short_grass')


def gate_top(w, G, x):
    """The board over the gate: a stepped pediment, the round sign on it, bulbs along its edges."""
    from . import zone_company as Z
    w.fill(x, G + 8, -34, x, G + 11, -26, AIR); w.fill(x, G + 8, -32, x, G + 8, -28, Z.WHITE); [w.set(x, G + 8, z, S('mangrove_stairs', facing=f)) for z, f in ((-33, 'south'), (-27, 'north'))]; w.fill(x, G + 9, -31, x, G + 9, -29, Z.WHITE); [w.set(x, G + 9, z, S('mangrove_stairs', facing=f)) for z, f in ((-32, 'south'), (-28, 'north'))]; w.fill(x, G + 10, -31, x, G + 10, -29, 'mangrove_slab')
    for z in (-34, -26): w.fill(x, G + 5, z, x, G + 7, z, 'iron_bars')
    b = Z.pc.pb.BUILT['gate_sign']; w.prop(x + .5, G + 9.5, -29.5, 'gate_sign', (1.05, 1.05, 8.6), 90, extra='{view_range:2.5f,Tags:["mac_board"]}')
    for dx in (-.08, 1.08):
        for z in (-31.75, -27.25):
            for y in (G + 5.35, G + 7.9): w.prop(x + dx, y, z, 'bulb_bar', (1.13, 1, 1), 90, extra='{view_range:1.6f,Tags:["mac_bulbs"]}')
    for z in (-32, -30, -28): Z.light(w, x + 1, G + 9, z, 13); Z.light(w, x - 1, G + 9, z, 13)


def outside(w):
    from . import zone_company as Z
    G, put, who, P = Z.G, Z.pc.put, Z.who, Z.put; Y = G + 1
    gate_top(w, G, Z.FX1)
    # Saturday: bulbs across the avenue from palm to palm
    for x in (-207, -217, -247): Z.string(w, (x + .5, G + 7.8, -36.4), (x + .5, G + 7.8, -21.6))
    # people on the avenue
    who(w, -205.5, G + 1.5, -34.5, 'townswoman_a', 0, sit=True); who(w, -215.4, G + 1.5, -24.6, 'townsman_b', 180, sit=True); put(w, -214.7, G + 1.56, -24.5, 'newspaper', 160); who(w, -189.2, Y, -33.4, 'soldier', -90); who(w, -264.6, Y, -36.4, 'townsman_a', 215, hat='peaked')
    # the lawn is cut twice a day and watered all night
    put(w, -223.4, Y, -39.4, 'mower', 90); who(w, -221.7, Y, -39.4, 'worker', 90, hand=False); [w.set(x, Y, z, 'leaf_litter') for x, z in ((-220, -40), (-218, -39), (-216, -40))]
    for x, z, a in ((-243.5, -38.5, 30), (-240.5, -13.5, 200), (-286.5, -50.5, 90), (-212.5, -66.5, 0)):
        if w.is_air(int(x) - 1, Y, int(z) - 1): put(w, x, Y, z, 'sprinkler', a); w.emit(x, G + 1.8, z, 'splash', (1.3, .5, 1.3), .1, 7, 2, 36); w.emit(x, G + 2.4, z, 'falling_water', (1.1, .3, 1.1), 0, 2, 5, 30)
    # White House Street: a pram, a cream tourer; Water Tower Street: the ice
    put(w, -251.6, Y, -92.6, 'pram', -90); who(w, -253.1, Y, -92.6, 'worker_woman', -90, hat=False); put(w, -222.5, Y, -94, 'car_cream', 90); put(w, -231.8, Y, -66, 'ice_cart', 0); who(w, -231.8, Y, -68.3, 'worker', 180, hand=False); w.emit(-231.8, G + 1.4, -65, 'dripping_water', (.3, .1, .3), 0, 1, 12, 20)
    put(w, -249, Y, 4.1, 'car_green', 90); put(w, -215.5, Y, 6.2, 'truck_company', -90); who(w, -211.9, Y, 5.4, 'worker', 100, hand=False); P(w, -210.6, Y, 5.8, 'banana_stem', 40, .5); P(w, -210.2, Y, 5, 'banana_stem', 10, .46); who(w, -210.8, Y, 1.4, 'worker', 60, hand=False)
    # tennis and croquet, both undecided
    who(w, -286.4, Y, -80.5, 'gaston', 0, hat=False); who(w, -283.4, Y, -59.5, 'mercedes_pharmacist', 180, hat=False); put(w, -285, G + 3.4, -69.4, 'tennis_ball_in_the_air', 8)
    who(w, -286.4, Y, -2.6, 'child_boy', 150); who(w, -282.4, Y, -5.6, 'child_girl', 60)
    # the pool
    who(w, -253.5, G + .35, -55.4, 'gaston', 80, pose='swimming', hat=False, hand=False); put(w, -257.4, G + .82, -53, 'pool_ring', 20); who(w, -261.9, G + 3.5, -55.5, 'child_boy', -90); put(w, -243.4, Y, -53.6, 'tea_trolley', 80); who(w, -242.6, Y, -52.6, 'townsman_a', 110, hat=False, hand=False); who(w, -264.6, G + 1.5, -48.6, 'townswoman_b', 90, sit=True, hat='panama')
    put(w, -258.4, G + 5.2, -47.7, 'lifebuoy', 180)
    # commissary: Friday's queue
    for i, (x, z, k) in enumerate(((-218.5, -19.4, 'worker'), (-219.6, -19.7, 'worker_woman'), (-220.7, -19.3, 'worker'))): who(w, x, G + 2, z, k, -90 + i * 8, hand=False)
    w.set(-229, G + 1, 9, AIR); w.fill(-229, G + 1, 9, -229, G + 4, 9, AIR); put(w, -228.5, Y, 9.5, 'gas_pump', 0); Z.light(w, -229, G + 3, 9, 12)
    # the garage from inside: a bench, drums, his overalls
    f = w.frame(-228, Y, 12); put(f, 9.6, 0, 14.6, 'grease_bench', 180); put(f, 15.4, 0, 8, 'oil_drums', 90); who(f, 12.4, 0, 4.4, 'worker', 60, hat=False, hand=False); put(f, 8.2, .02, 11.4, 'newspaper', 30)
    g = w.frame(-215, Y, 12); put(g, 1.6, 0, .6, 'cot_iron', 90); Z.pc.wall(g, 3, 1.35, 2, 'west', 'overalls'); g.set(3, 0, 0, AIR); [P(g, *q, 'butterfly_rest', a, .24) for q, a in (((2.2, .72, .5), 40), ((3.8, 2.1, 2.2), 200), ((1.1, 2.3, 3.9), 90), ((2.9, .62, .9), 300))]; Z.pc.wall(g, 1, 1.7, 0, 'south', 'pic_palms', .7); put(g, 1.2, 0, 2.6, 'newspaper', 60)
    # the power house: a man who listens to it
    who(w, -200.6, Y, 13.4, 'worker', 60, hat=False, hand=False); put(w, -206.4, Y, 26.9, 'oil_drums', 180); put(w, -201.4, Y, 26.8, 'grease_bench', 180)
    for z in (15, 19, 23): w.fill(-207, G + 1, z, -207, G + 6, z, S('waxed_lightning_rod', facing='up')) if w.is_air(-207, G + 1, z) else None
    DC.paper(w.frame(-207, Y, 12), 8, 16, 7, 'green_tile', top=3); DC.paper(w.frame(-198, Y, 12), 5, 6, 5, 'office', top=3); DC.paper(w.frame(-198, Y, 19), 5, 9, 5, 'white', top=3); put(w, -207.6 + 7.9, Y, 25.4, 'stat_board', 90, .8)
    # garage: a motor on the chain hoist, tyres on the wall, a third car waiting, grease on the floor
    w.fill(-218, G + 4, 22, -218, G + 6, 22, S('iron_chain', axis='y')); put(w, -217.5, G + 2.6, 22.5, 'engine_stand', 30, .55); put(f, 12.6, 0, 12.3, 'car_green', 200)
    for x, z, k in ((3, 11.5, .9), (7.5, 5, .7), (10, 11, 1.1), (6.2, 13, .6), (13.8, 6.2, .8)): put(f, x, .012, z, 'oil_stain', x * 50, k)
    [Z.pc.wall(f, 0, y, z, 'east', 'tyre_wall') for y, z in ((2.6, 5), (2.6, 10))]
    # bulbs round the water tank
    for q in range(8): a = q * math.pi / 4; w.prop(-199.5 + 4.35 * math.cos(a), G + 13.75, -11.5 + 4.35 * math.sin(a), 'bulb_bar', (1.2, 1, 1), 90 + 45 * q, extra='{view_range:2.4f,Tags:["mac_bulbs"]}')
    barrack_yard(w)


def barrack_yard(w):
    from . import zone_company as Z
    G, put, who, P = Z.G, Z.pc.put, Z.who, Z.put; Y = G + 1; rag(w, -341, 39, -236, 67, G); rag(w, -222, 29, -214, 40, G, 3)
    # the queue for the only latrine: seven today, fifty on a feast day
    for i, (x, z, k, a) in enumerate(((-266.1, 42.8, 'townsman_b', 95), (-265, 42.3, 'worker', 80), (-263.9, 42.9, 'worker_woman', 100), (-262.7, 42.4, 'child_boy', 90), (-261.7, 42.8, 'worker', 85))): who(w, x, Y, z, k, a, hand=False)
    # water, soup, washing, a song on the steps
    who(w, -288, Y, 45.8, 'worker_woman', 0, hat=False); F._d(w, -286.6, Y, 46, 'cauldron', (.44, .44, .44), 20); who(w, -302.4, Y, 47, 'worker', 160, hand=False); who(w, -298, Y, 48.6, 'worker_woman', 170, hat=False); put(w, -299.4, G + 2.05, 47.5, 'tin_plates', 0); who(w, -289.6, G + 3.5, 55.4, 'francisco_the_man', -90, sit=True, hand=False); put(w, -288.7, G + 2.0, 55.7, 'tiple', 200)
    for x, z in ((-335, 50), (-293, 41.6)): w.fill(int(x) - 2, Y, int(z), int(x) - 2, G + 3, int(z), 'spruce_fence'); w.fill(int(x) + 2, Y, int(z), int(x) + 2, G + 3, int(z), 'spruce_fence'); w.prop(int(x) + .5, G + 1.2 + 28 / 16 - .43 + .4, int(z) + .5, 'shirts_line', (1.3, 1, 1), 0)
    who(w, -313.4, Y, 45.6, 'child_girl', 250); who(w, -315.2, Y, 46.8, 'child_boy', 250); put(w, -312.4, Y, 45.2, 'tyre_stack', 90, .3)
    # under the mango: dominoes by a lantern, two who play and one who knows better, a mule that has heard it all
    from . import flora
    flora.mango(w, -334, G, 44, .9); F.table(w, -331, Y, 48, 'south', 2, 1, 'spruce', 'trestle'); P(w, -330.6, G + 2.05, 48.5, 'dominoes', 90, .3); w.set(-331, G + 2, 48, 'lantern'); [w.set(x, Y, z, S('spruce_slab')) for x, z in ((-332, 48), (-329, 48), (-331, 49))]; who(w, -331.7, G + 1.5, 48.5, 'worker', -90, sit=True, hand=False); who(w, -328.4, G + 1.5, 48.5, 'townsman_b', 90, sit=True); who(w, -330.2, Y, 50, 'worker', 170, hand=False)
    w.animal(-322.4, Y, 45.5, 'mule', 110); who(w, -324.6, Y, 51.4, 'worker_woman', 60, hat=False); put(w, -323.6, Y, 51.9, 'bundle', 200, .8)
    for x, z in ((-296, 53), (-322, 53)): w.is_air(x, Y, z) and w.set(x, Y, z, 'campfire[lit=true,signal_fire=false]')
    # what the plantation leaves here at night: a cart with a stem, peel, bundles; and paper on the posts
    F.cart(w, -320, Y, 42, 'east', 'crates'); [P(w, x, Y, z, 'banana_stem', a, .5) for x, z, a in ((-316.6, 41.2, 0), (-315.9, 42.2, 50))]; [put(w, x, Y, z, 'bundle', a) for x, z, a in ((-279.6, 53.2, 20), (-306.8, 54, 80))]; put(w, -274.4, Y, 47, 'oil_drums', 30); w.emit(-274, G + 2.4, 46.8, 'flame', (.15, .1, .15), .01, 1, 7, 30); w.set(-274, G + 2, 46, S('light', level=13))
    for x, z in ((-330, 47), (-280, 43)): Z.pc.put(w, x + .5, G + 2.1, z + .68, 'strike_sheet', 0)
    [w.set(x, Y, z, 'leaf_litter[segment_amount=%d]' % (1 + (x * z) % 4)) for x, z in ((-296, 50), (-295, 51), (-318, 44), (-301, 49), (-284, 48), (-271, 51), (-327, 50), (-262, 47)) if w.is_air(x, Y, z) and w.name(x, G, z) != 'water']
