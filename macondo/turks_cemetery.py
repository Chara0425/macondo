"""The cemetery, x -158..-80, z -200..-144 [70], its path x -124..-120, the wall of the firing squads and the first rented house."""
import math

from . import arch as A, flora, furn as F
from .blocks import S
from .turks_kit import *

G = 70                                    # ground surface block
X0, Z0, X1, Z1 = -156, -198, -99, -152    # outer faces of the cemetery wall
AX = -122                                 # the axis: gate, first grave, angel, river


def build(w):
    ground(w); walls(w); gate(w); first_graves(w); armoured(w); twins(w); others(w); niches(w); vaults(w); open_grave(w); trees(w); river_view(w); hut(w); squad(w); first_house(w); path(w); small_lights(w); tufts(w)
    w.mark('cemetery', AX + .5, G + 1, -155.5, yaw=180, title='墓园', line='第一位住户是个没有国籍的吉卜赛人。')


def ground(w):
    w.level(-158, -200, -80, -144, G, 'grass_block', 'dirt', 30, 2)
    w.set_biome(-158, -200, -80, -144, 'macondo:cemetery')
    r = w.rng
    A.earth(w, X0 + 1, Z0 + 1, X1 - 1, Z1 - 1, G, .62)
    A.road(w, [(AX, -144), (AX, -196)], 3, 'grava', G); A.road(w, [(-150, -164), (-103, -164)], 3, 'grava', G); A.road(w, [(-150, -184), (-103, -184)], 2, 'senda', G); A.road(w, [(-150, -164), (-150, -184)], 2, 'senda', G); A.road(w, [(-104, -164), (-104, -184)], 2, 'senda', G)
    w.shape(AX - 7, G, -179, AX + 7, G, -165, lambda x, y, z: (x - AX) ** 2 + (z + 172) ** 2 <= 46, {'gravel': 3, 'polished_andesite': 1, 'andesite': 2}); w.shape(AX - 8, G, -180, AX + 8, G, -164, lambda x, y, z: abs(np.hypot(x - AX, z + 172) - 7) < .6, 'stone_bricks')
    A.road(w, [(AX, -147), (-93, -147), (-93, -176)], 3, 'tierra', G, .6)


def tufts(w):
    """Grass and weeds last, where there is still earth; petals that fell on stone are swept."""
    from . import blocks as bl, connect
    r = w.rng
    for _ in range(420):
        x, z = int(r.integers(-157, -80)), int(r.integers(-199, -144)); y = w.ground(x, z)
        if w.name(x, y, z) == 'grass_block' and w.is_air(x, y + 1, z): w.set(x, y + 1, z, ('short_grass', 'fern', 'short_grass', 'short_dry_grass', 'leaf_litter[segment_amount=2]', 'dandelion', 'short_grass')[int(r.integers(7))])
    for x in range(-158, -79):
        for z in range(-200, -143):
            for y in (G + 1, G + 2):
                if w.name(x, y, z) in connect._plants and w.name(x, y - 1, z) not in connect._soil and w.name(x, y - 1, z) != w.name(x, y, z): w.set(x, y, z, 'air')


def coping(w, x0, z0, x1, z1, y):
    w.fill(x0, y, z0, x1, y, z1, 'brick_slab')


def walls(w):
    for a, s in (((X0, Z1, X1, Z1), 's'), ((X0, Z0, X1, Z0), 'n'), ((X0, Z0, X0, Z1), 'w'), ((X1, Z0, X1, Z1), 'e')):
        A.wall(w, *a, G + 1, 3, 'cal', 'cal_tierra', .5, s); coping(w, *a, G + 4)
    for x in range(X0, X1 + 1, 8):
        for z in (Z0, Z1): w.fill(x, G + 1, z, x, G + 4, z, 'smooth_quartz'); w.set(x, G + 5, z, 'smooth_quartz_slab')
    for z in range(Z0, Z1 + 1, 8):
        for x in (X0, X1): w.fill(x, G + 1, z, x, G + 4, z, 'smooth_quartz'); w.set(x, G + 5, z, 'smooth_quartz_slab')


def gate(w):
    """White gate with a bell in its gable, iron leaves open for good."""
    z = Z1
    w.fill(AX - 4, G + 1, z - 1, AX + 4, G + 7, z, 'smooth_quartz'); w.fill(AX - 4, G + 1, z, AX + 4, G + 1, z, 'polished_andesite'); w.clear(AX - 1, G + 1, z - 1, AX + 1, G + 5, z); w.fill(AX - 1, G, z - 1, AX + 1, G, z, 'stone_bricks')
    for zz in (z, z - 1): w.set(AX - 1, G + 5, zz, S('smooth_quartz_stairs', facing='west', half='top')); w.set(AX + 1, G + 5, zz, S('smooth_quartz_stairs', facing='east', half='top'))
    for i, (a, y) in enumerate(((3, 8), (2, 9), (1, 10))): w.fill(AX - a, G + y, z - 1, AX + a, G + y, z, 'smooth_quartz'); [w.set(AX - a - 1, G + y, zz, S('smooth_quartz_stairs', facing='east')) or w.set(AX + a + 1, G + y, zz, S('smooth_quartz_stairs', facing='west')) for zz in (z, z - 1)]
    w.clear(AX, G + 8, z - 1, AX, G + 9, z); w.set(AX, G + 9, z, S('bell', attachment='ceiling', facing='north')); w.set(AX, G + 11, z, 'smooth_quartz_slab'); w.set(AX, G + 11, z - 1, 'smooth_quartz_slab'); P(w, AX + .5, G + 11.5, z + .5, 'cross_a', 0, .8)
    for s in (-1, 1): w.fill(AX + 3 * s, G + 2, z + 1, AX + 3 * s, G + 6, z + 1, 'quartz_pillar'); w.set(AX + 3 * s, G + 1, z + 1, 'polished_andesite'); w.fill(AX + 2 * s, G + 1, z - 2, AX + 2 * s, G + 3, z - 2, 'iron_bars'); w.fill(AX + 2 * s, G + 1, z - 3, AX + 2 * s, G + 3, z - 3, 'iron_bars')
    w.fill(AX - 4, G + 7, z + 1, AX + 4, G + 7, z + 1, S('smooth_quartz_stairs', facing='north', half='top'))
    for s in (-1, 1): A.lamp_wall(w.frame(AX + 4 * s, G + 4, z), 'aceite')
    w.sign(AX - 2, G + 3, z + 1, ['墓园', '先来的', '是个吉卜赛人'], facing='south', wood='pale_oak', color='black'); w.sign(AX + 2, G + 3, z + 1, ['活人请在', '天黑前', '离开'], facing='south', wood='pale_oak', color='black')


# ------------------------------------------------------------------ kinds of graves; head to the north, foot to the south
def slab(w, x, z, L=3, b='smooth_quartz', top='smooth_quartz_slab', W=1):
    w.fill(x, G + 1, z, x + W - 1, G + 1, z + L - 1, S(b if '_stairs' not in b else 'smooth_quartz')) if top is None else w.fill(x, G + 1, z, x + W - 1, G + 1, z + L - 1, top)


def tomb(w, x, z, lines, cross='a', body='smooth_quartz', L=3, flowers=None, candles=0, k=.9, sign_='pale_oak'):
    """Raised white tomb with an iron cross at the head, name board at the foot."""
    w.fill(x, G + 1, z, x, G + 1, z + L - 1, body); w.set(x, G + 2, z, body); P(w, x + .5, G + 3, z + .5, 'cross_' + cross, 0, k)
    w.fill(x, G + 2, z + 1, x, G + 2, z + L - 1, S('smooth_quartz_slab' if body == 'smooth_quartz' else 'stone_brick_slab'))
    if lines: w.sign(x, G + 1, z + L, lines, facing='south', wood=sign_, color='black')
    if flowers: w.set(x, G + 1, z + L + 1, flowers) if w.is_air(x, G + 1, z + L + 1) else None
    if candles: w.set(x + 1, G + 1, z + L - 1, S('candle', candles=candles, lit=True))


def mound(w, x, z, L=3, kind='c', k=.8, plant=None):
    """Poor grave: earth, a cross, a few flowers."""
    w.fill(x, G + 1, z, x, G + 1, z + L - 1, S('mud_brick_slab')); w.fill(x, G, z, x, G, z + L - 1, 'coarse_dirt'); P(w, x + .5, G + 1.0, z - .45, 'cross_' + kind, 0, k)
    if plant: w.set(x + 1, G, z + 1, 'grass_block'); w.set(x + 1, G + 1, z + 1, plant)


def first_graves(w):
    """The middle: Melquiades with his name and nothing else; two people without a name; the Italian the priest did not want."""
    # Melquiades
    w.fill(AX - 1, G + 1, -175, AX + 1, G + 1, -170, 'smooth_stone_slab'); w.fill(AX - 1, G, -175, AX + 1, G, -170, 'stone_bricks'); w.fill(AX - 1, G + 1, -175, AX + 1, G + 2, -175, 'stone'); w.set(AX, G + 3, -175, 'stone_slab'); w.set(AX - 1, G + 3, -175, S('stone_stairs', facing='east')); w.set(AX + 1, G + 3, -175, S('stone_stairs', facing='west'))
    w.text(AX + .5, G + 2.05, -173.97, '梅尔基亚德斯', 1.25, 0, color='#1c1a18', extra='{view_range:.6f}'); P(w, AX - .4, G + 1.5, -171.2, 'dentures_glass', 0, .25); P(w, AX + 1.3, G + 1.5, -172.6, 'compass_box', 340, .3); w.set(AX - 1, G + 1, -169, S('candle', candles=3, lit=True)); w.set(AX + 1, G + 1, -169, S('candle', candles=2, lit=True))
    for x, z in ((AX - 2, -171), (AX + 2, -173), (AX - 2, -174)): w.set(x, G, z, 'grass_block'); w.set(x, G + 1, z, 'dandelion')
    # Rebeca's parents: no stone, a canvas bag that used to click
    w.fill(AX + 4, G + 1, -174, AX + 5, G + 1, -171, 'mud_brick_slab'); w.fill(AX + 4, G, -174, AX + 5, G, -171, 'rooted_dirt'); F.sack(w, AX + 5, G + 1.5, -170.2 - .3, 'closed', .6); w.sign(AX + 4, G + 1, -170, ['两个人', '没有名字', '终于不响了'], rot=0, wood='spruce'); w.set(AX + 5, G, -170, 'grass_block'); w.set(AX + 5, G + 1, -170, 'azure_bluet')
    # Pietro Crespi
    w.fill(AX - 6, G + 1, -174, AX - 4, G + 1, -171, 'smooth_quartz'); w.fill(AX - 6, G + 2, -174, AX - 4, G + 2, -174, 'smooth_quartz'); w.fill(AX - 5, G + 2, -173, AX - 5, G + 2, -171, 'smooth_quartz_slab'); w.fill(AX - 6, G + 1, -170, AX - 4, G + 1, -170, S('smooth_quartz_stairs', facing='north')); P(w, AX - 4.5, G + 3, -173.5, 'campanile', 0, 1.05); P(w, AX - 5.5, G + 2, -171.6, 'music_box', 340); P(w, AX - 3.5, G + 2, -172.2, 'vase_white', 0, .8); P(w, AX - 4.4, G + 2.5, -171.6, 'letters', 20, .4)
    w.sign(AX - 5, G + 1, -169, ['皮埃特罗', '克雷斯皮', '神甫不肯', '邻居欢迎'], rot=0, wood='pale_oak'); w.set(AX - 3, G + 1, -170, S('candle', candles=4, lit=True)); w.click(AX - 5, G + 2, -171.6, 'mac_musicbox', .8, .7)
    # the angel behind them, on the axis
    w.fill(AX - 2, G + 1, -181, AX + 2, G + 1, -177, 'smooth_quartz_slab'); w.fill(AX - 1, G + 1, -180, AX + 1, G + 1, -178, 'smooth_quartz'); w.fill(AX - 1, G + 2, -180, AX + 1, G + 2, -178, 'quartz_bricks'); w.fill(AX - 1, G + 3, -180, AX + 1, G + 4, -178, 'smooth_quartz'); w.fill(AX, G + 3, -178, AX, G + 4, -178, 'polished_andesite'); w.fill(AX - 1, G + 5, -180, AX + 1, G + 5, -178, 'quartz_bricks'); w.fill(AX - 1, G + 6, -180, AX + 1, G + 6, -178, 'smooth_quartz_slab'); P(w, AX + .5, G + 6.5, -178.5, 'angel', 0, 2.15)
    for sx in (-1, 1): w.set(AX + 2 * sx, G + 2, -177, 'air'); w.set(AX + 2 * sx, G + 1, -176, S('lantern')); P(w, AX + .5 + 2.6 * sx, G + 1.5, -176.6, 'wreath_c' if sx < 0 else 'wreath_a', -15 * sx, 1.)


def small_lights(w):
    """Low posts with lanterns along the ways; somebody lights them, nobody knows who."""
    for x, z in ((AX - 3, -157), (AX + 3, -161), (AX - 8, -167), (AX + 8, -169), (AX - 8, -177), (AX + 7, -178), (AX + 3, -186), (AX - 3, -191), (-135, -166), (-147, -166), (-106, -166), (-140, -182), (-108, -181), (-113, -153), (-144, -169)):
        if w.is_air(x, G + 1, z) and w.is_air(x, G + 2, z): w.set(x, G + 1, z, 'cobblestone_wall'); w.set(x, G + 2, z, 'lantern')


def armoured(w):
    """Jose Arcadio: ash, sawdust, quicklime, iron, and at last concrete. The smell of powder came through all of them."""
    x, z = -109, -174
    w.fill(x - 1, G + 1, z - 1, x + 3, G + 1, z + 5, 'light_gray_concrete'); w.fill(x, G + 2, z, x + 2, G + 2, z + 4, 'light_gray_concrete'); w.fill(x, G + 3, z, x + 2, G + 3, z + 4, S('smooth_stone_slab'))
    for a, b in (((x, z + 2), 'air'), ((x + 1, z + 1), 'air')): w.set(a[0], G + 3, a[1], b)
    w.set(x + 1, G + 2, z + 1, 'iron_block'); w.set(x, G + 2, z + 2, S('iron_trapdoor', half='top', facing='north')); w.set(x + 1, G + 2, z + 3, 'cracked_deepslate_bricks'); w.set(x + 3, G + 1, z + 3, 'tuff'); w.set(x - 1, G + 1, z, 'cobblestone'); w.set(x + 3, G + 1, z - 1, S('stone_slab')); w.set(x + 2, G + 3, z + 4, 'cobblestone_slab')
    P(w, x + 1.5, G + 1.05, z + 5.01, 'cracks', 0, 1.15, on='wall'); P(w, x - .01, G + 1.0, z + 2.2, 'cracks', 90, 1.1, on='wall'); P(w, x + 3.01, G + 1.0, z + 2.9, 'cracks', 270, 1.2, on='wall'); P(w, x + 1.6, G + 3.52, z + 3.2, 'cracks_flat', 40, .9)
    for dx in (0, 2):
        for dz in (0, 4): F._d(w, x + dx + .5, G + 3.5, z + dz + .5, 'iron_block', (.2, .12, .2))
    w.emit(x + 1.5, G + 3.6, z + 1.8, 'smoke', (.5, .1, .5), .004, 1, 7, 48); w.emit(x + .5, G + 3, z + 2.5, 'white_smoke', (.2, 0, .2), .002, 1, 22, 40)
    w.sign(x + 1, G + 1, z + 6, ['何塞', '阿尔卡蒂奥', '灰、锯末、', '生石灰、水泥'], rot=0, wood='pale_oak'); w.sign(x + 4, G + 1, z + 5, ['火药味', '仍然', '不肯下葬'], rot=2, wood='spruce'); A.rope(w, (x - 1.6, G + 1.9, z + 6.4), (x + 4.6, G + 1.9, z + 6.4), .25, 'brown_terracotta', .05, 3)
    for X in (x - 2, x + 4): w.fill(X, G + 1, z + 6, X, G + 2, z + 6, 'spruce_fence')


def twins(w):
    """Two stones, each with the other's name crossed out."""
    for x, a, b, cr in ((-137, '奥雷里亚诺第二', '何塞·阿尔卡蒂奥第二', 'b'), (-133, '何塞·阿尔卡蒂奥第二', '奥雷里亚诺第二', 'b')):
        w.fill(x, G + 1, -174, x + 1, G + 1, -171, 'polished_andesite'); w.fill(x, G + 2, -174, x + 1, G + 3, -174, 'smooth_quartz'); w.fill(x, G + 4, -174, x + 1, G + 4, -174, 'smooth_quartz_slab'); w.fill(x, G + 2, -173, x + 1, G + 2, -171, 'polished_andesite_slab')
        w.text(x + 1, G + 3.35, -172.97, a, .8 if len(a) < 8 else .72, 0, color='#3a3632', extra='{view_range:.6f}'); w.text(x + 1, G + 2.75, -172.97, b, .8 if len(b) < 8 else .72, 0, color='#7a1c18', extra='{view_range:.6f}')
        F._d(w, x + 1, G + 3.42, -172.955, 'black_concrete', (1.5, .05, .01), 0)
    P(w, -135.5, G + 1, -171.8, 'wreath_b', 0, .9); w.set(-136 + 1, G + 1, -170, S('candle', candles=2, lit=True)); w.sign(-135, G + 1, -169, ['抬棺人醉了', '放错了坑', '他们自己', '也常弄混'], rot=0, wood='spruce'); w.set(-138, G + 1, -170, 'glass'); w.set(-138, G + 1, -170, 'potted_poppy')


def others(w):
    r = w.rng
    # Remedios: small, white, always with fresh flowers
    w.fill(-142, G + 1, -173, -142, G + 1, -171, 'smooth_quartz'); w.set(-142, G + 2, -173, 'smooth_quartz'); P(w, -141.5, G + 3, -172.5, 'saint_joseph_whole', 0, .3); P(w, -141.5, G + 2, -171.1, 'vase_red', 0, .6); P(w, -141.5, G + 2, -170.5 - .1, 'toy_ballerina', 0, .3); w.sign(-142, G + 1, -170, ['蕾梅黛丝', '十四岁', '洋娃娃另葬'], facing='south', wood='cherry', color='black')
    for x, z, f in ((-143, -171, 'pink_petals'), (-141, -171, 'azure_bluet'), (-141, -173, 'oxeye_daisy'), (-143, -173, 'white_tulip')): w.set(x, G, z, 'grass_block'); w.set(x, G + 1, z, f)
    # Pilar: a chair, not a body
    w.fill(-114, G + 1, -157, -112, G + 1, -155, 'smooth_stone_slab'); P(w, -112.5, G + 1.5, -155.5, 'wicker_rocking_chair', 20, .95); [w.set(x, G + 1, z, 'flowering_azalea') for x, z in ((-115, -157), (-111, -157), (-115, -155))]; w.sign(-113, G + 1, -153, ['庇拉尔', '人不在这里', '她坐着葬在', '舞池底下'], rot=0, wood='mangrove')
    # the founder under yellow flowers
    w.fill(-132, G + 1, -161, -130, G + 1, -157, 'smooth_quartz_slab'); w.fill(-132, G + 1, -161, -130, G + 3, -161, 'smooth_quartz'); w.set(-131, G + 4, -161, 'smooth_quartz_slab'); w.text(-130.5, G + 3.0, -159.97, '何塞·阿尔卡蒂奥\n布恩迪亚', .95, 0, color='#2c2a26', extra='{view_range:.6f}')
    for x in range(-135, -126):
        for z in range(-163, -154):
            if w.is_air(x, G + 1, z) and w.name(x, G, z) in ('grass_block', 'dirt', 'coarse_dirt', 'packed_mud', 'brown_mushroom_block') and r.random() < .62: w.set(x, G, z, 'grass_block'); w.set(x, G + 1, z, S('wildflowers', flower_amount=int(r.integers(2, 5)), facing=('north', 'east', 'south', 'west')[int(r.integers(4))]))
    P(w, -128.4, G + 1, -156.4, 'pickaxe', 30)
    # Ursula: hardly larger than a basket; Amaranta: with the letters she carried over
    w.set(-138, G + 1, -159, 'smooth_quartz'); w.set(-138, G + 1, -158, 'smooth_quartz_slab'); w.sign(-138, G + 1, -157, ['乌尔苏拉', '一百二十岁', '上下', '占地极少'], facing='south', wood='pale_oak'); P(w, -137.5, G + 2, -158.5, 'candy_animals_tray', 0, .35)
    w.fill(-142, G + 1, -160, -142, G + 1, -158, 'polished_blackstone'); w.fill(-142, G + 2, -160, -142, G + 2, -160, 'polished_blackstone'); P(w, -141.5, G + 3, -159.5, 'cross_b', 0, .75); w.sign(-142, G + 1, -157, ['阿玛兰妲', '代收寄往', '亡者的信'], facing='south', wood='dark_oak', color='white'); w.set(-141, G + 1, -158, 'barrel[facing=up,open=true]'); P(w, -140.5, G + 2, -157.5, 'letters', 20, .55); P(w, -141.5, G + 2.0, -158.4, 'letters', 200, .4)
    # rows of nameless and half-named neighbours
    names = (['诺格拉', '糖丸医生'], ['一位母亲', '和她的裁缝'], ['马格尼菲科', '赶集途中'], ['三位乐手', '合葬', '仍不合拍'], ['渔夫', '河走了', '他没走'], ['老牌手', '欠的不还'], ['接生婆', '接过半个镇'], ['卖冰的', '七月去世'], ['此人', '据说是好人'], ['邮差', '信还没送完'])
    spots = [(-116, -160), (-112, -161), (-108, -160), (-116, -168), (-128, -188), (-132, -189), (-136, -188), (-140, -189), (-114, -188), (-110, -189), (-106, -188), (-118, -190), (-146, -188), (-102, -156), (-112, -156 - 5), (-125 - 1, -168 + 8), (-117, -194), (-128, -194), (-140, -195), (-144, -194), (-109, -182), (-114, -182), (-131, -182), (-136, -182), (-141, -182), (-106, -182), (-146, -168), (-112, -168)]
    for i, (x, z) in enumerate(spots):
        if i % 3 == 2: mound(w, x, z, 3, 'c', .75 + .1 * (i % 2), ('poppy', 'dandelion', 'fern')[i % 3 - 2])
        else: tomb(w, x, z, names[i] if i < len(names) else None, 'abc'[i % 3], ('smooth_quartz', 'smooth_quartz', 'stone_bricks', 'mossy_stone_bricks')[i % 4], 3, None, (i * 3) % 5 % 4, .75 + .12 * (i % 3))
    for x, z, k, yw in ((-110.2, -157.5, 'wreath_a', 20), (-126.2, -185.4, 'wreath_c', 340), (-138.1, -185.6, 'wreath_b', 10), (-117.6, -186.8, 'wreath_c', 15)): P(w, x, G + 1, z, k, yw, .85)
    P(w, -125.2, G + 1, -167.6 - 1.0, 'wreath_c', 330, .8)
    # little iron fences, roses, creepers over the walls
    for x0, z0, x1, z1 in ((-117, -162, -115, -156), (-133, -183, -130, -178), (-110, -190, -108, -185)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or z in (z0, z1)) and w.is_air(x, G + 1, z) and not (z == z1 and x == (x0 + x1) // 2): w.set(x, G + 1, z, 'iron_bars')
    for x, z, k in ((-126, -156, 'rose_bush'), (-118, -156, 'rose_bush'), (-139, -164 - 2, 'lilac'), (-105, -166 - 1, 'rose_bush'), (-145, -160, 'peony'), (-101, -174, 'peony'), (-101, -180, 'rose_bush'), (-129, -176, 'lilac'), (-114, -176, 'rose_bush'), (-139, -178, 'rose_bush'), (-134, -186, 'peony'), (-120, -184, 'rose_bush'), (-124, -184, 'rose_bush')):
        if w.is_air(x, G + 1, z) and w.is_air(x, G + 2, z): w.set(x, G, z, 'grass_block'); w.tall(x, G + 1, z, k)
    flora.bougainvillea(w, flora.wall_cells(w, -118, G + 1, Z1 - 1, -106, G + 4, Z1 - 1, 'north'), .55, 'magenta'); flora.bougainvillea(w, flora.wall_cells(w, X1 - 1, G + 1, -196, X1 - 1, G + 4, -186, 'west'), .6, 'white'); flora.wall_vines(w, flora.wall_cells(w, -144, G + 1, Z0 + 1, -131, G + 4, Z0 + 1, 'south'), .4, 3)
    person(w, -109.4, G + 1, -165.6, 'townswoman_a', 200)


def niches(w):
    """West side: the wall of niches, five rows of small doors, each with a name, flowers or nothing yet."""
    names = [('两姐妹', '睡着了', '还在拌嘴'), ('先生', '勿扰'), ('远客', '等船'), ('卖伞的', '不见客', '雨天除外'), ('教堂司事', '钟听不见了'), ('裁缝', '尺寸刚好'), ('一户', '搬家了'), ('邮差', '信还没送完'), ('太太', '先来占座'), ('牌友三位', '还差一位'),
             ('神甫的侄子', '还清了'), ('磨刀的', '睡得很沉'), ('木匠', '自己打的门'), ('寡妇', '又见面了'), ('老牌手', '欠的不还'), ('房东', '改当房客'), ('养鸡的', '不用早起了'), ('记账的', '四舍五入了'), ('猎人', '没打中'), ('一位', '自己进来的')]
    r = w.rng; x = X0 + 1
    w.fill(x, G + 1, -196, x + 1, G + 6, -168, 'smooth_quartz'); w.fill(x, G + 7, -197, x + 2, G + 7, -167, 'smooth_quartz_slab'); w.fill(x + 2, G + 1, -196, x + 2, G + 1, -168, S('smooth_quartz_slab')); w.fill(x + 2, G + 6, -196, x + 2, G + 6, -168, S('smooth_quartz_stairs', facing='west', half='top'))
    for z in range(-195, -168, 2):
        for y in (G + 2, G + 4):
            q = r.random(); X = x + 1
            if q < .2: w.set(X, y, z, 'air'); w.set(X - 1, y, z, 'polished_blackstone'); q < .08 and w.set(X, y, z, S('candle', candles=2, lit=True))
            elif q < .5: w.set(X, y, z, 'air'); w.set(X - 1, y, z, ('polished_andesite', 'pink_terracotta', 'light_blue_terracotta')[int(r.integers(3))]); w.set(X, y, z, ('potted_poppy', 'potted_azure_bluet', 'potted_dead_bush', 'potted_oxeye_daisy')[int(r.integers(4))])
            else: w.set(X, y, z, ('smooth_stone', 'polished_diorite', 'calcite', 'polished_andesite')[int(r.integers(4))]); r.random() < .55 and (r.integers(8), r.integers(6), w.sign(X + 1, y, z, list(names.pop(0)), facing='east', wood='pale_oak'))
    w.fill(x + 3, G + 1, -190, x + 3, G + 2, -190, 'air'); P(w, x + 3.2, G + 1, -186.5, 'vase_mixed', 0, 1.2); P(w, x + 3.2, G + 1, -174.5, 'wreath_a', 270, .9); A.bench(w.frame(x + 6, G, -181, 1), 3, 'piedra')
    for z in (-192, -180, -170): w.set(x + 2, G + 5, z, S('lantern', hanging=True))


def vault(w, x, z, turns, sch, W=7, D=7, cross='a', name=None):
    """Family vault: small temple with an altar and coffins on shelves inside. Local front z=0 to the south, x 0..W-1."""
    c = w.frame(x, G, z, turns); m = W // 2
    c.fill(-1, 0, -D, W, 0, 1, 'stone_bricks'); c.fill(0, 1, -(D - 1), W - 1, 5, 0, 'smooth_quartz'); A.wall(c, 0, 0, W - 1, 0, 1, 5, 'cal', sch, .3, 's'); [A.wall(c, X, -(D - 1), X, 0, 1, 5, 'cal', sch, .4, s) for X, s in ((0, 'w'), (W - 1, 'e'))]; A.wall(c, 0, -(D - 1), W - 1, -(D - 1), 1, 5, 'cal', sch, .5, 'n')
    room(c, 1, -(D - 2), W - 2, -1, 1, 4, None, None, None, None, checker('polished_blackstone', 'calcite'), 'smooth_quartz', None)
    c.clear(m, 1, 0, m, 3, 0); c.set(m, 3, 0, S('smooth_quartz_slab', type='top')); c.set(m, 1, 0, 'iron_door[facing=north,half=lower,open=true,hinge=left]'); c.set(m, 2, 0, 'iron_door[facing=north,half=upper,open=true,hinge=left]')
    for X in (0, W - 1): c.fill(X, 1, 1, X, 4, 1, 'quartz_pillar')
    c.fill(-1, 5, 1, W, 5, 1, S('smooth_quartz_stairs', facing='north', half='top')); 
    for i in range(m + 1): c.fill(i, 6 + i // 1 if i < 3 else 8, 0, W - 1 - i, 6 + i if i < 3 else 8, 0, 'smooth_quartz')
    ro = A.roof(c, [(-1, -D, W, 1)], 6, 'teja_vieja', 1, 'ns', ridge='mud'); P(c, m + .5, ro.top + .9 - (.4), .4, 'cross_' + cross, 0, .7)
    c.fill(m - 1, 1, -(D - 2), m + 1, 1, -(D - 2), 'polished_blackstone'); c.set(m, 2, -(D - 2), S('candle', candles=4, lit=True)); c.set(m - 1, 2, -(D - 2), 'potted_dead_bush'); c.set(m + 1, 2, -(D - 2), 'potted_oxeye_daisy')
    for z_ in range(-(D - 2), -2): 
        for X, f in ((1, 'east'), (W - 2, 'west')):
            if z_ > -(D - 2): c.set(X, 2, z_, S('smooth_quartz_slab', type='top')); c.set(X, 1, z_, S('polished_blackstone_slab'))
    for X in (1.5, W - 1.5) if name and name[0] != '空' else ():
        for y in (1.5, 3.0): P(c, X, y, -(D - 3) / 2 - .9, 'coffin' if (X > 2) == (y > 2) else 'coffin_white', 90 if X < 2 else 270, .84)
    c.set(m, 4, -3, S('lantern', hanging=True)); lit(c, m, 3, -2, 8)
    if name: c.sign(m, 4, 1, name, facing='south', wood='pale_oak', color='black')
    return c


def vaults(w):
    c = vault(w, -148, -157, 0, 'cal_almagre', 7, 7, 'a', ['摩斯科特', '七个女儿', '各有座位']); c.painting(3, 3, -5, 'south', 'macondo:saint_b'); P(c, 3.5, 2.0, -4.5, 'vase_dry', 0, .5); P(c, 4.9, 1, -1.5, 'torchere', 0, .8); P(c, 2.0, 1, -1.6, 'wreath_b', 60, .7)
    c = vault(w, -108, -192, 2, 'cal_azul', 7, 7, 'b', ['空', '家族出国了']); P(c, 3.5, 1, -2.6, 'umbrella', 20, .5); c.set(1, 4, -5, 'cobweb'); c.set(5, 4, -1, 'cobweb'); P(c, 1.5, 3, -3.4, 'suitcase', 80, .6); c.painting(3, 3, -5, 'south', 'macondo:saint_a')
    c = vault(w, -146, -178, 3, 'vino', 7, 7, 'a', ['高地来的', '九代人', '一把椅子']); P(c, 3.5, 1, -2.8, 'chamberpot_gold', 0, .5); P(c, 4.9, 1, -1.5, 'torchere', 0, .8); c.painting(3, 3, -5, 'south', 'macondo:fernanda_arms'); P(c, 3.9, 2, -4.5, 'crucifix', 0, .35)


def open_grave(w):
    x, z = -105, -170 + 12
    w.clear(x, G - 2, z, x + 1, G, z + 3); w.fill(x, G - 3, z, x + 1, G - 3, z + 3, 'mud'); [w.set(X, Y, Z, 'rooted_dirt' if (X + Y + Z) % 2 else 'coarse_dirt') for Y in (G - 2, G - 1, G) for X in range(x - 1, x + 3) for Z in range(z - 1, z + 5) if not (x <= X <= x + 1 and z <= Z <= z + 3) and w.name(X, Y, Z) not in ('gravel',)]
    for X, Z, b in ((x + 2, z, 'coarse_dirt'), (x + 2, z + 1, 'coarse_dirt'), (x + 2, z + 2, 'rooted_dirt'), (x + 3, z + 1, 'coarse_dirt')): w.set(X, G + 1, Z, b)
    w.set(x + 2, G + 2, z + 1, S('mud_brick_slab')); w.fill(x - 1, G + 1, z + 1, x - 1, G + 1, z + 3, S('spruce_slab')); P(w, x + 3.2, G + 1, z + 3, 'pickaxe', 250); w.set(x - 1, G + 1, z, S('lantern')); w.sign(x, G + 1, z + 5, ['预留', '姓名从缺', '先到先得'], rot=0, wood='spruce'); w.set(x, G - 2, z, S('ladder', facing='south')) ; w.set(x, G - 1, z, S('ladder', facing='south')); w.set(x, G, z, S('ladder', facing='south')); P(w, x + 1.4, G - 2, z + 2.6, 'crab', 60, .16)


def cypress(w, x, z, h=9):
    y = w.ground(x, z); w.fill(x, y + 1, z, x, y + h - 2, z, 'spruce_log')
    for i in range(1, h + 1):
        rr = 1.35 if 2 < i < h - 3 else 1.0 if i < h - 1 else .4
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx * dx + dz * dz <= rr * rr + .05 and w.is_air(x + dx, y + 1 + i, z + dz) and not (abs(dx * dz) == 1 and (i + dx) % 3 == 0): w.set(x + dx, y + 1 + i, z + dz, 'spruce_leaves[persistent=true]')


def trees(w):
    for z in (-156, -161, -167, -182, -187, -192):
        for s in (-1, 1): cypress(w, AX + (5 if z not in (-167, -182) else 9) * s, z, 8 + (z * 7 + s) % 4)
    for x, z, h in ((-153, -160, 9), (-102, -194, 10), (-102, -168, 8), (-150, -194, 9)): cypress(w, x, z, h)
    flora.flamboyant(w, -126, G, -192, .8); flora.almond(w, -112, G, -178, .85, old=True, limewash=True, autumn=0); flora.bush(w, -145, G, -165); flora.bush(w, -104, G, -188); flora.bush(w, -118, G, -156 - 2)
    w.sound_spot(AX, G + 4, -172, 'place.wind_low', 720, 30, .7)


def river_view(w):
    """The company moved the river behind the graves, white stones and all."""
    w.clear(AX - 4, G + 1, Z0, AX + 4, G + 4, Z0); w.fill(AX - 4, G, Z0 - 1, AX + 4, G, Z0 + 2, 'stone_bricks'); w.fill(AX - 4, G + 1, Z0, AX + 4, G + 1, Z0, 'iron_bars'); w.fill(AX - 5, G + 1, Z0, AX - 5, G + 5, Z0, 'smooth_quartz'); w.fill(AX + 5, G + 1, Z0, AX + 5, G + 5, Z0, 'smooth_quartz')
    for s in (-1, 1): w.set(AX + 5 * s, G + 6, Z0, S('lantern'))
    for s in (-1, 1): A.bench(w.frame(AX + 3 * s, G, Z0 + 3, 2), 2, 'piedra')
    A.stones(w, [(AX - 6, Z0 + 2, 1.4), (AX + 7, Z0 + 3, 1.7), (AX + 9, Z0 + 2, 1.1)], G, 'huevo'); w.sign(AX, G + 1, Z0 + 1, ['河', '原本不在这里', '公司搬来的'], rot=0, wood='pale_oak')
    for x in range(AX - 14, AX + 15, 2):
        z = int(Z0 - 3 - abs(x - AX) % 3); y = w.ground(x, z)
        if y > 62 and w.is_air(x, y + 1, z): w.set(x, y, z, 'grass_block'); w.tall(x, y + 1, z, 'large_fern') if x % 4 == 0 else w.set(x, y + 1, z, 'fern')


def hut(w):
    """The grave digger's hut in the forecourt, x -141..-134, z -150..-145."""
    c = w.frame(-141, G, -145, 0); A.earth(w, -144, -151, -127, -144, G, .3)
    c.fill(0, 1, -5, 7, 4, 0, 'packed_mud'); [A.wall(c, *a, 1, 4, 'bahareque', 'barro', .5, s) for a, s in (((0, 0, 7, 0), 's'), ((0, -5, 7, -5), 'n'), ((0, -5, 0, 0), 'w'), ((7, -5, 7, 0), 'e'))]
    room(c, 1, -4, 6, -1, 1, 4, 'mud_bricks', 'packed_mud', None, None, 'coarse_dirt', None, None, sides=''); ro = A.roof(c, [(-1, -6, 8, 1)], 5, 'palma_gris', 1, 'ew'); [A.roof_gables(c, ro, s, x, -5, 0, 5, 'packed_mud') for s, x in (('w', 0), ('e', 7))]
    c.clear(4, 1, 0, 4, 2, 0); c.door(4, 1, 0, 'north', 'spruce', open=True); A.window_shutters(c.frame(2, 2, 0), 1, 1, 'barro', True)
    F.cot(c, 1, 1, -4, 'south'); F.table(c, 6, 1, -3, 'west', 2, 1, 'spruce'); P(c, 6.5, 2.05, -2.8, 'ledger', 90, .45); P(c, 6.5, 2.05, -1.8, 'oil_lamp', 0, .42); lit(c, 5, 3, -3, 12); P(c, 5.4, 1, -2.6, 'bentwood_chair', 270); P(c, 3.4, 1, -3.4, 'pickaxe', 0, .9); P(c, 2.6, 1, -1.5, 'brazier', 0, .75); c.set(1, 1, -1, 'barrel[facing=up]'); P(c, 1.5, 2, -.6, 'wine', 90, .35); P(c, 4.4, 1, -1.8, 'rug_f', 90, .5); c.set(6, 1, -4, S('candle', candles=1, lit=True)); shelves(c, 3, 5, 3, -4, 'south', ('flower_pot', 'candle', 'iron_shovel', 'glass_bottle', 'poppy', 'bread'), 'spruce', 1, fill=.7); c.fill(3, 5, -4, 3, 5, -1, 'stripped_spruce_log[axis=z]'); lantern(c, 3, 4, -2)
    c.sign(5, 3, 1, ['掘墓人', '按深度收费', '不包醒来'], facing='south', wood='spruce', color='white', glow=True); c.sign(6, 3, -1, ['登记册：', '出门的人', '比进来的少'], facing='north', wood='spruce', color='white') if c.name(6, 3, 0) != 'air' else None; A.lamp_wall(c.frame(6, 3, 0), 'aceite'); P(c, 1.4, 1, 1.6, 'pickaxe', 20); P(c, 9.0, 1, -3, 'wreath_b', 60, .8); person(c, 8.6, 1, 1.4, 'worker', 330, hand='{id:"minecraft:iron_shovel",count:1}'); c.set(9, 1, -5, 'composter'); w.animal(-131.5, G + 1, -147.5, 'goat', 60)


def squad(w):
    """East of the wall: the ground where the squads stood, six empty places, the wall with its marks."""
    A.earth(w, -98, -176, -80, -150, G, .28); w.shape(-97, G, -174, -90, G, -160, lambda x, y, z: ((x + 93.5) / 4) ** 2 + ((z + 167) / 7) ** 2 <= 1, {'packed_mud': 3, 'coarse_dirt': 2, 'brown_mushroom_block': 2})
    A.wall(w, X1, -174, X1, -160, G + 1, 5, 'adobe', 'cal_tierra', .75, 'e'); w.fill(X1, G + 6, -174, X1, G + 6, -160, 'brick_slab'); w.fill(X1, G + 1, -175, X1, G + 6, -175, 'smooth_quartz'); w.fill(X1, G + 1, -159, X1, G + 6, -159, 'smooth_quartz')
    for z, y, k in ((-168.6, G + 1.3, 1.35), (-164.6, G + 1.5, 1.15), (-171.4, G + 1.4, .9)): P(w, X1 + 1.0, y, z, 'bullets', 270, k, on='wall')
    for y, z in ((G + 1, -168), (G + 2, -165)): w.set(X1, y, z, 'packed_mud')
    w.fill(X1 + 1, G + 1, -167, X1 + 1, G + 2, -167, 'spruce_fence'); A.rope(w, (X1 + 1.3, G + 1.7, -166.7), (X1 + 1.6, G + 1.02, -165.9), 0, 'brown_terracotta', .05)
    for i in range(6): F._d(w, -91.0, G + 1.005, -170.2 + 1.3 * i, 'dirt_path', (.75, .01, .32), 0); F._d(w, -90.3 - .2 * (i % 3), G + 1, -169.9 + 1.3 * i, 'gold_block', (.05, .05, .14), 60 * i)
    P(w, -91.4, G + 1, -162.0, 'rifles_stack', 20); w.set(-92, G + 1, -174, 'barrel[facing=up]'); P(w, -91.5, G + 2, -173.5, 'coffee_pot'); w.sign(-96, G + 1, -159, ['星期二', '早上五点', '行刑队', '自备咖啡'], rot=12, wood='spruce'); w.sign(-96, G + 1, -175, ['后来的事', '请看对面', '窗口'], rot=12, wood='spruce'); A.lamp(w.frame(-90, G, -159, 1), 'aceite')
    for x, z in ((-85, -152), (-83, -158), (-96, -154), (-82, -175)): flora.bush(w, x, G, z)
    flora.acacia(w, -84, G, -154, .9)


def first_house(w):
    """First rented house of Jose Arcadio and Rebeca, x -89..-81, z -172..-163, window to the wall: a hammock, one hook."""
    c = w.frame(-89, G, -172, 1); W, D = 10, 9
    c.fill(0, 1, -(D - 1), W - 1, 4, 0, 'packed_mud'); [A.wall(c, *a, 1, 4, 'bahareque', 'cal_azul', .55, s) for a, s in (((0, 0, W - 1, 0), 's'), ((0, -(D - 1), W - 1, -(D - 1)), 'n'), ((0, -(D - 1), 0, 0), 'w'), ((W - 1, -(D - 1), W - 1, 0), 'e'))]
    room(c, 1, -5, 5, -1, 1, 4, 'white_terracotta', 'packed_mud', None, None, 'coarse_dirt', None, None); room(c, 7, -7, 8, -1, 1, 4, 'mud_bricks', 'packed_mud', None, None, 'packed_mud', None, None, sides='nse'); c.fill(1, 1, -7, 5, 4, -7, 'packed_mud'); c.mix(1, 0, -5, 5, 0, -1, {'packed_mud': 4, 'coarse_dirt': 1, 'brown_mushroom_block': 2})
    ro = A.roof(c, [(-1, -D, W, 1)], 5, 'palma', 1, 'ew'); [A.roof_gables(c, ro, s, x, -(D - 1), 0, 5, 'packed_mud') for s, x in (('w', 0), ('e', W - 1))]; c.fill(3, 5, -7, 3, 5, -1, 'stripped_spruce_log[axis=z]'); c.fill(6, 5, -7, 6, 5, -1, 'stripped_spruce_log[axis=z]')
    # door, and the window that sees the wall
    c.clear(5, 1, 0, 5, 2, 0); c.door(5, 1, 0, 'north', 'spruce', open=True, hinge='right'); c.set(5, 0, 1, 'stone_bricks'); c.clear(2, 2, 0, 3, 3, 0); [c.set(X, 2 + j, 1, S('spruce_trapdoor', facing='south', open=True)) for X in (1, 4) for j in (0, 1)]; c.fill(2, 1, 1, 3, 1, 1, S('spruce_stairs', facing='north', half='top'))
    P(c, 3.4, 2.0, .4, 'coffee_cup', 0, .22)
    F.hammock(c, 3, 1, -4, 'south', 'white', 5); c.set(1, 3, -2, S('tripwire_hook', facing='east')); F._d(c, 1.18, 1.9, -1.5, 'light_gray_wool', (.12, 1.2, .5))
    P(c, 2.2, 1, -1.5, 'bentwood_chair', 0); P(c, 5.75, 1, -1.9, 'popgun', 90, 1.0, pitch=-72); P(c, 1.7, 1, -4.4, 'boots', 60, 1.0); c.set(2, 2, -6, 'packed_mud'); c.set(4, 1, -6, 'coarse_dirt'); c.set(0, 2, -4, 'packed_mud'); F._d(c, 2.6, 2.0, -5.96, 'coarse_dirt', (.5, .3, .02)); F._d(c, 4.3, 2.3, -5.96, 'packed_mud', (.35, .5, .02)); P(c, 4.9, 1, -3.6, 'wine', 200, .4); F._i(c, 1.14, 2.0, -1.55, 'rabbit', .55, 90); P(c, 4.6, 1, -4.6, 'candlestick'); lit(c, 4, 2, -5, 10); F._d(c, 4.4, 1.01, -2.4, 'red_wool', (.5, .02, .35), 30); F._d(c, 3.9, 1.0, -2.0, 'brown_terracotta', (.28, .1, .28)); F._d(c, 3.9, 1.1, -2.0, 'coarse_dirt', (.2, .05, .2), 20); lantern(c, 3, 4, -2)
    c.sign(5, 3, -5, ['挂钩一个', '吊床一张', '窗一扇', '够了'], facing='south', wood='spruce', color='white')
    gap(c, 6, -3, 6, -3, 1, 2, 'packed_mud'); c.set(8, 1, -7, 'campfire[lit=true]'); F.pot(c, 8.5, 1.45, -6.5, .5); c.set(7, 1, -7, 'barrel[facing=up]'); P(c, 7.5, 2, -6.5, 'bread_basket', 0, .4); c.set(8, 1, -1, 'water_cauldron[level=2]'); P(c, 8.4, 1, -3.6, 'sacks', 270, .5); c.set(7, 5, -4, 'stripped_spruce_log[axis=x]'); lantern(c, 7, 4, -4); c.emit(8.5, 6, -6.5, 'campfire_cosy_smoke', (.1, 0, .1), .01, 1, 16, 48)
    c.click(2.9, 2.0, .3, 'mac_window_squad', 1.6, 1.4); c.sign(7, 3, 1, ['出租', '景观房', '正对墓园'], facing='south', wood='spruce', color='white', glow=True); A.lamp_wall(c.frame(8, 3, 0), 'aceite'); P(c, 1.4, 1, 1.7, 'wicker_rocking_chair', 0, .75)
    # yard
    w.animal(-83.5, G + 1, -160.5, 'chicken', 30, '{variant:"minecraft:warm",EggLayTime:999999}'); w.animal(-86.5, G + 1, -159.5, 'wolf', 100, '{variant:"minecraft:striped",Sitting:1b,Tame:1b}'); P(w, -85, G + 1, -174.6, 'sheets_line', 0, .9)


def path(w):
    """Cemetery path between the pawnshop and the wreath shop."""
    A.road(w, [(-122, -117), (-122, -144)], 5, 'grava', None, .5)
    for z in range(-142, -117):
        for x in (-125, -119):
            y = w.ground(x, z); w.set(x, y, z, 'grass_block')
            if w.is_air(x, y + 1, z): w.set(x, y + 1, z, ('fern', 'short_grass', 'oxeye_daisy', 'fern', 'leaf_litter[segment_amount=3]', 'azure_bluet', 'short_grass')[(z * 5 + x) % 7])
    for z in (-136, -141):
        for x in (-126, -118): cypress(w, x, z, 9 + (z + x) % 3)
    for z, x in ((-122, -125), (-131, -119), (-139, -125)): y = w.ground(x, z); w.set(x, y + 1, z, 'cobblestone_wall'); w.set(x, y + 2, z, 'spruce_fence'); w.set(x, y + 3, z, S('lantern'))
    for z in range(-138, -132):
        for x in range(-124, -119):
            if w.ground(x, z) == 70 and w.ground(x, z + 1) == 69: w.set(x, 70, z + 1, S('stone_brick_slab')) if w.is_air(x, 70, z + 1) else None
    w.sign(-120, w.ground(-120, -119) + 1, -119, ['往墓园', '单程免费'], rot=14, wood='spruce') if w.is_air(-120, w.ground(-120, -119) + 1, -119) else None
