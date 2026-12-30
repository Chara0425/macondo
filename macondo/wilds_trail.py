"""The founders' trail: from the last camp over the sierra, with its stations; the great waterfall, the way down and the cave behind the water."""
import math

import numpy as np

from . import arch as A, flora, furn as F, people, props_a as pa, props_b as pb, wilds_kit as K
from .blocks import S
from .wilds_kit import TAU, big, show, sign, item, bit, light, lit, fire, rnd, tone
from .world import X0, Z0, SEA

MAIN = [(262, 6), (300, -22), (342, -28), (377, -22), (402, -18), (430, -20), (452, -46), (466, -68)]
SPUR = [(346, -31), (350, -80), (352, -130), (357, -168), (354, -183)]
POOL = [(352, -140), (334, -141), (320, -146), (334, -168), (343, -178)]
BANK = [(326, -158), (300, -146), (276, -118), (267, -84), (266, -40), (264, 0)]


def ways(w):
    box = (262, -240, 505, 40); P = {}
    P['main'] = K.carve(w, K.path(w, K.route(w, MAIN, box)), 1.7, 9)
    P['spur'] = K.carve(w, K.path(w, K.route(w, SPUR, box)), 1.4, 8, kind='stone')
    P['pool'] = K.carve(w, K.path(w, K.route(w, POOL, box, 9.), slope=.46), 1.3, 8, kind='stone')
    P['bank'] = K.carve(w, K.path(w, K.route(w, BANK, box)), 1.2, 6)
    return P


def off(P, x, z, d):
    """Point d blocks to the side of the path near (x, z); positive = right hand walking on."""
    i = K.at(P, x, z); a, b = P[max(i - 4, 0)], P[min(i + 4, len(P) - 1)]; t = np.array([b[0] - a[0], b[1] - a[1]]); t /= np.linalg.norm(t); return P[i][0] - t[1] * d, P[i][1] + t[0] * d, P[i][2]


# ------------------------------------------------------------------ models
def m_dream():
    """A city of mirrors, a table wide, standing on its own reflection."""
    b = big('dream'); r = np.random.default_rng(11); G = np.array([[46, 92, 138], [92, 150, 190], [150, 204, 228], [214, 240, 250], [255, 255, 255]], np.uint8)
    def glass(seed, down):
        def f(al, ac, k):
            n = (al * 32).astype(int); t = {0: 3.4, 1: 1.}.get(k, 1.2 + .9 * (k == 3)) + 1.9 * (np.abs(((al * 2.2 + ac * .5 + seed) % 1) - .5) < .12) - .8 * (((al * 2.2 + ac * .5 + seed + .3) % 1) < .3) - .9 * (n % 6 == 0)
            im = G[np.clip(np.rint(t), 0, 4).astype(int)]; win = (n % 6 == 3) & (rnd('dw', seed, k) < .6) & (k > 1) & (np.abs(ac - .5) < .28); im = np.where(win[..., None], np.array([255, 206, 104], np.uint8), im)
            return np.concatenate([im, np.full(im.shape[:2] + (1,), 96 if down else 255, np.uint8)], -1)
        return f
    for x in range(-5, 6):
        for z in range(-5, 6):
            R = math.hypot(x, z)
            if R > 5.4 or x in (0, 3, -3) or z in (0, -3) or r.random() < .1: continue
            h = max(.14, 1.5 * math.exp(-(R / 2.6) ** 2) * r.uniform(.6, 1.25) + .22 * r.random()); q = r.uniform(.17, .22); X, Z = x * .29, z * .29; s = round(r.random(), 3)
            b.bar((X, .02, Z), (X, h, Z), q, glass(s, False), 9, 32); b.bar((X, -.02, Z), (X, -h * .85, Z), q, glass(s, True), 9, 32)
            if h > .75: b.bar((X, h, Z), (X, h + .3, Z), .05, glass(.2, False), 14, 32); b.bar((X, h, Z), (X, h + .1, Z), q * .6, glass(.4, False), 12, 32)
    def lake(s, t, P):
        d = np.hypot(P[..., 0], P[..., 2]); street = (np.minimum(np.abs(P[..., 0]), np.minimum(np.abs(np.abs(P[..., 0]) - .87), np.minimum(np.abs(P[..., 2]), np.abs(P[..., 2] + .87)))) < .07); e = 1.68 + .07 * np.sin(np.arctan2(P[..., 2], P[..., 0]) * 7)
        im = np.zeros(P.shape[:2] + (4,), np.uint8); im[...] = (120, 190, 224, 150); im[street] = (255, 226, 150, 210); im[(d > e - .06)] = (235, 250, 255, 220); im[d > e] = 0; return im
    b.quad((-1.8, 0, -1.8), (1.8, 0, -1.8), (1.8, 0, 1.8), (-1.8, 0, 1.8), lake, 12, px=24)
    return b


def m_lance():
    b = big('lance'); b.bar((0, 0, 0), (0, 2.35, 0), .055, 'oak'); b.bar((0, 2.3, 0), (0, 2.42, 0), .09, 'gold'); b.bar((0, 2.4, 0), (0, 2.62, 0), (.11, .03), 'steel' if 'steel' in K.gy.CLOTH else 'white'); b.bar((0, 2.6, 0), (0, 2.8, 0), (.05, .02), 'white')
    for i in range(3): b.bar((.03, 2.2 - i * .06, 0), (.12 + i * .03, 1.85 - i * .08, .05), .02, 'crimson')
    return b


def m_bridge(P, half):
    """Hand ropes, foot ropes and their lashings for the deck line P [(x, y, z)]."""
    b = big('bridge'); o = np.array(P[len(P) // 2]); n = len(P)
    side = []
    for i in range(n): a, c = np.array(P[max(i - 1, 0)]), np.array(P[min(i + 1, n - 1)]); t = c - a; t[1] = 0; t /= np.linalg.norm(t); side.append(np.array([-t[2], 0, t[0]]))
    for s in (-1, 1):
        for up, th in ((1.12, .09), (.62, .05), (.02, .1)):
            q = [np.array(P[i]) - o + side[i] * s * half + [0, up, 0] for i in range(0, n, 3)] + [np.array(P[-1]) - o + side[-1] * s * half + [0, up, 0]] * ((n - 1) % 3 > 0)
            for a, c in zip(q, q[1:]): b.bar(a, c, th, K.gy.TWIST)
        for i in range(1, n - 1, 1):
            a = np.array(P[i]) - o + side[i] * s * half; b.bar(a, a + [0, 1.12, 0], .035, K.gy.TWIST)
    return b, o


# ------------------------------------------------------------------ stations
def start(w, P):
    x, z, y = off(P, 266, 3, 3.2); x, z = int(x), int(z); g = w.ground(x, z)
    w.set(x, g + 1, z, 'spruce_fence'); w.set(x, g + 2, z, 'spruce_fence'); sign(w, x, g + 3, z, ['→ 下山', '河边有营地', '还没有名字'], rot=8); sign(w, x + 1, g + 2, z, ['里奥阿查', '往东二十六个月', '走快点一刻钟'], 'east' , wood='spruce')
    x, z, y = off(P, 273, 0, -3); fx, fz = int(x), int(z); K.soil(w, fx, fz, 2); g = w.ground(fx, fz); F.sack(w, fx + .4, g + 1, fz + .4, 'closed', .9, 20); F.sack(w, fx + 1.2, g + 1, fz + .1, 'maize', .8); pa.put(w, fx - .6, g + 1, fz + .6, 'suitcase', 30)
    sign(w, fx, g + 1, fz - 2, ['行李请轻装', '斗鸡不带', '走之前杀光了'], rot=2)


def birth(w, P):
    """Month fourteen: the first child, looked over from head to foot."""
    cx, cz = 287, -23; g = 76; K.PLACES['birth'] = (cx, g, cz, 9); K.shelf(w, cx, cz, 8, g, reach=8); K.soil(w, cx, cz + 1, 5.5); y = g + 1
    flora.palm_shelter(w, cx - 3, g, cz - 1, 5, .9); F.straw_mat(w, cx - 4, y, cz - 3, 'south', 'red'); pa.put(w, cx - 1.2, y, cz - 2.4, 'bread_basket', 20); F.water_jars(w, cx - 2, y, cz - 4, 'south')
    F.chair(w, cx - 1, y, cz + 1, 'south', 'hide'); people.put(w, cx - .5, y, cz + 2.45, 'ursula_young', 4, pitch=38); w.set(cx - 1, y, cz + 3, 'barrel[facing=up]')
    X, Z = cx - .5, cz + 3.5                                                   # the child on a folded blanket, being counted
    for q in (('white_wool', 0, 1.0, 0, (.86, .12, .8)), ('light_blue_wool', 0, 1.1, .06, (.5, .16, .42)), ('white_terracotta', 0, 1.13, -.24, (.2, .19, .2)), ('brown_wool', 0, 1.27, -.27, (.19, .06, .16)), ('white_terracotta', -.09, 1.12, .36, (.08, .08, .2)), ('white_terracotta', .09, 1.12, .36, (.08, .08, .2)), ('white_terracotta', -.32, 1.12, .0, (.16, .07, .08)), ('white_terracotta', .32, 1.12, .0, (.16, .07, .08))): bit(w, X + q[1], y + q[2], Z + q[3], q[0], q[4], 0)
    people.put(w, cx - 2.3, y, cz + 2.7, 'jose_arcadio_young', 285, hand=False, pitch=28); people.put(w, cx + 1.2, y, cz + 2.9, 'townswoman_a', 85, hat=False, pitch=25); w.set(cx - 2, y, cz - 2, 'barrel[facing=up]'); pa.put(w, cx - 1.5, y + 1, cz - 1.5, 'oil_lamp'); light(w, cx - 2, y + 2, cz - 2, 10); pa.put(w, cx - 3.4, y, cz + .4, 'mango_basket', 0)
    fire(w, cx + 4, y, cz, pot=True); w.emit(cx + 4.5, y + 1.2, cz + .5, 'campfire_cosy_smoke', every=9); item(w, cx + 4.6, y + .05, cz + 2.4, 'cooked_rabbit', .4, 30, True)
    for a in (1.0, 2.2, 3.6): bit(w, cx + 4.5 + math.cos(a) * 2.1, y, cz + .5 + math.sin(a) * 2.1, 'stripped_oak_log', (.5, .38, .5), 30 * a)
    people.put(w, cx + 5.3, y + .05, cz + 3.1, 'townsman_b', 125, sit=False)
    # the litter: a hammock on a pole, two carriers when they walk
    for x in (-2, 2): A.slat(w, (cx + 1.5 + x, y, cz - 5.2), (cx + 1.5 + x * .9, y + 1.75, cz - 5), 'stripped_oak_log', .09, .09); A.slat(w, (cx + 1.5 + x, y, cz - 4.7), (cx + 1.5 + x * .9, y + 1.75, cz - 5), 'stripped_oak_log', .09, .09)
    A.slat(w, (cx - 1.1, y + 1.7, cz - 5), (cx + 4.1, y + 1.7, cz - 5), 'stripped_bamboo_block', .1, .1); pb.put(w, cx + 1.5, y - .02, cz - 5, 'hammock_white', 0)
    sign(w, cx + 5, y, cz - 4, ['抬她走了半路', '两个人一根杆', '她还嫌晃'], rot=13); sign(w, cx - 5, y, cz + 2, ['男孩', '从头数到脚', '没有尾巴', '数了两遍'], rot=14)
    w.click(cx - .5, y + 1, cz + 3.5, 'mac_wil_baby', 1.0, .7); w.animal(cx + 5.5, y, cz - 1.5, 'donkey', 60, '{Silent:1b,ChestedHorse:1b,Tame:1b}'); w.animal(cx - 5.5, y, cz + 4.5, 'goat', 130, '{Silent:1b}')
    A.rope(w, (cx - 6.5, y + 2.3, cz + 1.2), (cx - 2.2, y + 2.5, cz + 5.8), .3); [w.fill(int(X), w.ground(int(X), int(Z)) + 1, int(Z), int(X), y + 2, int(Z), 'spruce_fence') for X, Z in ((cx - 7, cz + 1), (cx - 3, cz + 5))]
    for i, c in enumerate(('white', 'light_blue', 'white', 'yellow', 'white')): t = .14 + i * .18; bit(w, cx - 6.5 + 4.3 * t, y + 1.75 - .05 * (i % 2), cz + 1.2 + 4.6 * t, c + '_wool', (.44, .5, .03), -47, 0, 1.)
    flora.jungle_tree(w, cx - 9, w.ground(cx - 9, cz - 6), cz - 6, 'layered', .8); flora.tree_fern(w, cx + 8, w.ground(cx + 8, cz - 6), cz - 6); flora.elephant_ear(w, cx - 6, w.ground(cx - 6, cz - 5), cz - 5, 1.); flora.shrub(w, cx + 7, w.ground(cx + 7, cz + 5), cz + 5, 'fern')
    w.mark('trek_child', cx + .5, y, cz + 7.2, yaw=166, pitch=12)


def chapel(w, P):
    """Chapel of the road, two paces wide and complete: door to the path."""
    x, z, _ = off(P, 318, -27, -8); x, z = int(round(x)), int(round(z)); y = w.ground(x, z); K.shelf(w, x, z, 6, y, reach=7); K.soil(w, x, z + 5, 3.2); c = w.frame(x, y, z)
    K.PLACES['chapel'] = (x, y, z, 9); c.fill(-3, 0, -4, 3, 0, 4, 'cobblestone'); A.wall(c, -3, 4, 3, 4, 1, 4, 'cal', 'cal_azul', .5, 's'); A.wall(c, -3, -4, 3, -4, 1, 4, 'cal', 'cal_azul', .5, 'n'); A.wall(c, -3, -4, -3, 4, 1, 4, 'cal', 'cal_azul', .5, 'w'); A.wall(c, 3, -4, 3, 4, 1, 4, 'cal', 'cal_azul', .5, 'e')
    c.clear(-2, 1, -3, 2, 6, 3); F.tiles(c, -2, -3, 2, 3, 0, 'sun'); f = A.face(c, 0, 1, 4, 's'); A.door(f, 1, 3, 'cal_azul', 'arch', open=True, step=True)
    for sd, X in (('w', -3), ('e', 3)): A.window_shutters(A.face(c, X, 2, 0, sd), 1, 2, 'cal_azul', True)
    c.gable(-4, -5, 4, 5, 5, 'z', 'brick_stairs', 'brick_slab', 'bricks', gable_wall='white_terracotta')
    for q in (-3, 0, 3): c.fill(-2, 5, q, 2, 5, q, S('spruce_slab', type='top')); 
    # bell on the ridge
    c.set(0, 10, 4, 'white_terracotta'); c.set(-1, 9, 4, 'white_terracotta'); c.set(1, 9, 4, 'white_terracotta'); c.set(0, 11, 4, 'iron_bars'); c.set(0, 9, 5, S('bell', attachment='single_wall', facing='north')); c.set(0, 9, 4, 'white_terracotta')
    F.side_altar(c, 0, 1, -3, 'south', 'virgin', 'light_blue'); F.pew(c, 0, 1, 1, 'north', 3); F.candle_stand(c, 2, 1, -1, 'west'); lit(c, 0, 4, 0); light(c, 0, 3, 3, 6)
    for i, (id_, X, Z) in enumerate((('leather_boots', -1.55, -1.6), ('leather_boots', -1.6, -.9), ('iron_horseshoe', -1.7, .2))): item(c, X, 1.05, Z, id_ if 'shoe' not in id_ else 'saddle', .5, 40 * i, True)
    c.painting(-2, 2, -1, 'east', 'macondo:saint_b'); pb.put(c, 2.45, 1, 2.45, 'umbrella_closed', 200); F.sack(c, -1.5, 1, 2.6, 'flour', .7, 30)
    sign(c, 2, 2, 2, ['求子的点左边', '求没有尾巴的', '点右边'], 'west', wood='birch'); sign(c, -2, 2, 1, ['还愿的靴子', '走完了就不用了'], 'east', wood='birch'); c.lectern(-1, 1, 2, 'south', '过路人留言', '各种人', ['第一家路过。\n求平安，求下雨，\n求丈夫别再走了。', '第二家路过。\n同上。', '第十一家路过。\n灯油借走半瓶。\n会还的。', '（最后一页）\n油没有还。\n灯也没有灭。'])
    sign(c, 3, 1, 6, ['路边小堂', '门不锁', '没什么可偷', '有什么可求'], rot=1)
    flora.bougainvillea(w, flora.wall_cells(c, 4, 2, -3, 4, 5, 3, 'east'), .5, 'pink'); [flora.shrub(c, X, c.ground(X, Z), Z, 'yellow') for X, Z in ((-5, 3), (5, 4), (-5, -2))]
    flora.guayacan(w, x - 9, w.ground(x - 9, z - 1), z - 1, .8); w.click(x + .5, y + 9, z + 5.5, 'mac_wil_bell', 1., 1.)


def dream(w, P):
    """The night the name was heard: a hammock between two trees, and over it what he saw."""
    cx, cz = 332, -43; g = 87; K.PLACES['dream'] = (cx, g, cz, 8); K.shelf(w, cx, cz, 7, g, reach=8); y = g + 1; K.soil(w, cx, cz, 3.2, ('podzol', 'moss_block', 'coarse_dirt'))
    for s in (-1, 1): None
    for s, X in ((-1, cx - 2), (1, cx + 2)): w.fill(X, g - 1, cz, X, y + 5, cz, S('jungle_wood'))
    for s, X in ((-1, cx - 2), (1, cx + 2)):
        for i in range(26): a = rnd('dt', X, i) * TAU; d = .8 + 3 * rnd('dr', X, i); w.shape(int(X + s * 2 + math.cos(a) * d) - 1, y + 5 + i % 3, int(cz - 2 + math.sin(a) * d) - 1, int(X + s * 2 + math.cos(a) * d) + 1, y + 6 + i % 3, int(cz - 2 + math.sin(a) * d) + 1, lambda x, yy, z: (rnd('l', X, i) < .8) & (np.abs(x - (X + s * 2 + math.cos(a) * d)) + np.abs(z - (cz - 2 + math.sin(a) * d)) < 1.7), S('jungle_leaves', persistent=True), ['air'])
        for i in range(3): w.set(X + s * (1 + i), y + 4 + i // 2, cz - 1 - i // 2, S('jungle_wood', axis='x'))
        w.set(X + s, y, cz, 'jungle_log'); w.set(X, y, cz - 1, S('jungle_wood')); w.set(X, y + 1, cz - 1, S('vine', south=True))
    pb.put(w, cx + .5, y, cz + .5, 'hammock_red', 0)
    b = m_dream(); show(w, b, cx + .5, y + 4.1, cz + 1.6, 18, 2.2, 14, 1.0)
    w.emit(cx + .5, y + 4.2, cz + 1.6, 'end_rod', (.9, .25, .9), .004, 1, 9, 40); w.emit(cx + .5, y + 3.2, cz + 1.6, 'snowflake', (.8, .1, .8), 0, 1, 14, 30); light(w, cx, y + 3, cz + 1, 10); light(w, cx + 1, y + 5, cz + 2, 8)
    pb.put(w, cx - 1.2, y, cz + 2.2, 'candlestick', 0, .16) ; pa.put(w, cx + 2.6, y, cz + 2.0, 'coffee_pot', 40); pa.put(w, cx - .2, y + .02, cz + 1.9, 'book_stack', 40, .35); item(w, cx + 1.6, y + .04, cz + 1.3, 'leather_boots', .55, 20, True)
    sign(w, cx + 4, y, cz + 2, ['请勿叫醒', '他正在里面', '找一条街'], rot=14); sign(w, cx - 3, y, cz + 3, ['满城的墙', '都是镜子', '他只记住了', '名字'], rot=1); w.click(cx + .5, y + 3.4, cz + 1.6, 'mac_wil_dream', 2.4, 1.6)
    # ferns and fireflies round the clearing
    for i in range(16): a = i * TAU / 16; X, Z = int(cx + math.cos(a) * 6.5), int(cz + math.sin(a) * 6); G = w.ground(X, Z); (w.is_air(X, G + 1, Z) and Z < cz + 4) and w.set(X, G + 1, Z, 'firefly_bush' if i % 3 == 0 else 'fern')
    flora.tree_fern(w, cx - 7, w.ground(cx - 7, cz - 3), cz - 3); flora.tree_fern(w, cx + 7, w.ground(cx + 7, cz - 4), cz - 4, .9); flora.jungle_tree(w, cx, w.ground(cx, cz - 9), cz - 9, 'column', .8); w.mark('trek_dream', cx + .5, y, cz + 6.2, yaw=180, pitch=-12)


def thrown_away(w, P):
    """What was carried over half a mountain before somebody asked what for."""
    things = [((336, -33), -2.4, lambda x, y, z: (F.trunk(w, int(x), y, int(z), 'south')), ['第一天扔的', '客气']),
              ((341, -29), 2.5, lambda x, y, z: (pa.put(w, x, y, z, 'bentwood_chair', 60), pa.put(w, x + .9, y, z + .5, 'chamberpot', 10)), ['第三天扔的', '体面']),
              ((341, -21), 2.6, lambda x, y, z: (pb.put(w, x, y, z, 'saint_joseph_whole', 330)), ['第九天扔的', '圣人太沉', '他说没关系']),
              ((352, -16), -2.6, lambda x, y, z: (pa.put(w, x, y, z, 'trunk_stack', 30), pa.put(w, x + 1.2, y, z + .3, 'macaw_perch', 340)), ['第三十天扔的', '说明书', '鹦鹉自己留下'])]
    for (px, pz), d, fn, l in things:
        x, z, _ = off(P, px, pz, d); x, z = math.floor(x) + .5, math.floor(z) + .5; y = w.ground(int(x // 1), int(z // 1)) + 1; fn(x, y, z); sx, sz = int(x // 1) - 1, int(z // 1); G = w.ground(sx, sz); sign(w, sx, G + 1, sz, l, rot=(8 if d < 0 else 0) + 1)


def loom(w, P):
    cx, cz = 348, -7; g = 106; K.PLACES['loom'] = (cx, g, cz, 8); K.shelf(w, cx, cz, 6.5, g, reach=8); K.soil(w, cx, cz, 4.6); y = g + 1
    c = w.frame(cx, g, cz); K.ridge_tent(c, -1.5, 1, -1.5, 'loom', ['leather', 'linen', 'mustard', 'dirty'], seed=4); F.straw_mat(c, -3, 1, -3, 'south', 'brown'); F.straw_mat(c, -1, 1, -3, 'south', 'orange')
    F.spinning_loom(c, 2, 1, -1, 'south', 'red'); F.chair(c, 2, 1, 0, 'north', 'stool'); people.put(c, 2.5, 1.45, .55, 'townswoman_b', 180, sit=True, hat=False); [F._d(c, 4.2 + .3 * i, 1, -1.2 + .4 * i, k + '_wool', (.3, .3, .3), 30 * i) for i, k in enumerate(('red', 'yellow', 'white'))]
    fire(c, 1, 1, 3, pot=True)
    for i, (X, Z) in enumerate(((3.6, 3.2), (4.2, 2.4), (3.4, 2.2), (4.6, 3.3))): F.pot(c, X, 1, Z, .34 + .08 * i, i % 2 == 0)
    c.set(5, 1, 0, 'decorated_pot'); c.set(5, 1, 1, 'decorated_pot'); c.animal(-.3, 1, 2.9, 'wolf', 220, '{variant:"minecraft:rusty",Tame:1b,Sitting:1b,Silent:1b,CollarColor:14b}'); w.click(cx - .3, y, cz + 2.9, 'mac_wil_dog', .8, .9)
    sign(c, -4, 1, 3, ['狗跟了我们', '二十六个月', '它也没问', '去哪'], rot=14); sign(c, 5, 1, -2, ['布织到了河边', '还没织完'], rot=12); light(c, 1, 4, 0, 6); w.emit(cx + 1.5, y + 1.2, cz + 3.5, 'campfire_cosy_smoke', every=10)
    F.sack(c, -4.2, 1, 1.4, 'beans', .85); F.sack(c, -4.5, 1, .6, 'coffee', .8); pa.put(c, 5.4, 1, 2.6, 'mango_basket', 0)


def lance(w, P):
    """He put it in the ground, he put it under the blanket, he put it behind a rock."""
    x, z, _ = off(P, 360, -16, -7); cx, cz = int(x), int(z); g = w.ground(cx, cz); K.PLACES['lance'] = (cx, g, cz, 6); K.shelf(w, cx, cz, 4.4, g, reach=6); K.soil(w, cx, cz, 3.4, ('gravel', 'coarse_dirt', 'packed_mud')); y = g + 1
    show(w, m_lance(), cx + .5, y - .12, cz - 1.0, 40, 1.6, 0, 1., True); w.set(cx + 1, y, cz - 1, 'cobblestone_slab'); w.set(cx - 1, y, cz - 2, 'andesite_slab'); fire(w, cx - 2, y, cz + 1); bit(w, cx + 1.6, y, cz + 1.4, 'red_wool', (.8, .06, 1.8), 65); bit(w, cx + 2.2, y + .05, cz + 1.2, 'white_wool', (.5, .14, .3), 65)
    for i in range(23): a = i * .27; w.is_air(cx, y, cz) and bit(w, cx + .5 + math.cos(a + 2.6) * 3.4, y, cz + .5 + math.sin(a + 2.6) * 3.1, ('stone', 'andesite', 'diorite')[i % 3], (.2, .14, .16), 37 * i)
    sign(w, cx - 2, y, cz - 2, ['长矛', '插在这儿', '我就睡不着'], rot=1); sign(w, cx + 3, y, cz - 1, ['拔出来', '也睡不着'], rot=14)
    w.click(cx + .5, y, cz - 1.0, 'mac_wil_lance', .7, 2.4)


def spring(w, P):
    """Prudencio Aguilar at the spring.  He looks for water, not for anybody."""
    cx, cz = 366, -8; K.PLACES['spring'] = (cx, 115, cz, 8); y0 = int(round(P[K.at(P, 366, -16)][2])); g = y0; K.shelf(w, cx, cz + 1, 5, g, .8, cut=2.6, reach=6); y = g + 1
    for X in range(cx - 7, cx + 8):                                              # the rock the water comes from
        h = int(7 - .16 * (X - cx) ** 2 + 2 * rnd('sp', X)); d = 2 + int(1.2 * rnd('sq', X))
        for Z in range(cz + 4 - (abs(X - cx) < 3), cz + 4 + d + 3): [w.set(X, Y, Z, ('tuff', 'stone', 'andesite', 'stone', 'mossy_cobblestone', 'moss_block')[min(5, int(A.noise(X * 1., Y * 1.6, Z * 1., 3.2, 8) * 6))]) for Y in range(g - 1, g + max(1, h) + 1)]
    B = [(x, z) for x in range(cx - 3, cx + 4) for z in range(cz - 1, cz + 3) if math.hypot((x - cx) / 3.2, (z - cz - 1) / 1.9) <= 1.05]
    for x, z in B: w.set(x, g - 1, z, 'calcite'); w.set(x, g, z, 'water')
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 3, cz + 4):
            if (x, z) not in B and any((x + a, z + b) in B for a in (-1, 0, 1) for b in (-1, 0, 1)): w.fill(x, g - 1, z, x, g, z, K.pick(('mossy_cobblestone', 'stone', 'moss_block', 'cobblestone'), x, z)); rnd('rim', x, z) < .4 and z > cz and w.is_air(x, g + 1, z) and w.set(x, g + 1, z, 'mossy_cobblestone_slab')
    w.set(cx, g, cz + 3, 'mossy_cobblestone'); w.set(cx, g + 3, cz + 3, S('bamboo_fence')); w.emit(cx + .5, g + 3, cz + 3.0, 'falling_water', (.08, .02, .1), 0, 2, 2, 30); w.emit(cx + .5, g + 1.1, cz + 2.4, 'splash', (.2, 0, .2), 0, 2, 3, 30); w.sound_spot(cx, g + 1, cz + 2, 'place.river', 600, 12, .5)
    for x, z in ((cx - 4, cz - 1), (cx + 4, cz + 1), (cx - 5, cz + 2)): G = w.ground(x, z); w.is_air(x, G + 1, z) and w.name(x, G, z) in ('grass_block', 'moss_block') and w.set(x, G + 1, z, 'fern')
    people.PEOPLE.setdefault('yard_prudencio', {**people.PEOPLE['townsman_b'], 'zh': '普鲁邓希奥·阿基拉尔', 'hat': None})
    people.put(w, cx - 1.6, y - .02, cz - 1.4, 'yard_prudencio', 335, hat=False, hand='{id:"minecraft:wheat",count:1}', pose='crouching'); w.emit(cx - 1.6, y + 1.1, cz - 1.4, 'white_ash', (.4, .6, .4), 0, 2, 4, 24)
    item(w, cx + .6, y + .04, cz - 1.7, 'wheat', .5, 20, True); item(w, cx + 1.0, y + .06, cz - 1.5, 'dead_bush', .5, 70, True); bit(w, cx + 1.7, y, cz - 1.6, 'smooth_quartz', (.36, .16, .36), 20)
    sign(w, cx + 3, y, cz - 3, ['他不恨他们', '他只是渴'], rot=9); sign(w, cx - 4, y, cz - 3, ['请把盆装满', '放在门口', '他会自己来'], rot=7); w.click(cx - 1.6, y, cz - 1.4, 'mac_wil_prudencio', .9, 1.7)
    flora.tree_fern(w, cx + 6, w.ground(cx + 6, cz), cz, .9)


def summit(w, P):
    """The west rim: from here they saw nothing, as far as the eye could reach."""
    cx, cz, g = 374, -25, 128; K.PLACES['pass'] = (cx, g, cz, 5); K.shelf(w, cx, cz, 3.0, g, cut=1.6, reach=4, ground=('gravel', 'coarse_dirt', 'grass_block'))
    i = K.at(P, 377, -20); K.carve(w, K.path(w, [(P[i][0], P[i][1]), (377, -22.5), (376, -24)], [P[i][2], (P[i][2] + g) / 2 + .4, g], smooth=1), 1.1, 4)
    for x in range(355, 368):                                                # nothing stands in front of the look-out
        for z in range(-34, -14):
            h = w.ground(x, z)
            if h > g - 2: K.shelf(w, x, z, .4, g - 2, reach=0)
    for i, (dx, dz) in enumerate(((1, -3), (2, -3), (1, -4), (2, -4), (3, -4), (0, -4), (3, -3))): G = w.ground(cx + dx, cz + dz); n = 1 + (i in (0, 1, 2)) + (i == 1); w.fill(cx + dx, G + 1, cz + dz, cx + dx, G + n, cz + dz, ('cobblestone', 'andesite', 'mossy_cobblestone')[i % 3])
    X, Z = cx + 2, cz - 3; G = w.ground(X, Z) + 3; w.fill(X, G + 1, Z, X, G + 4, Z, 'spruce_fence'); w.set(X, G + 3, Z - 1, 'spruce_fence'); w.set(X, G + 3, Z + 1, 'spruce_fence')
    A.rope(w, (X + .5, G + 3.8, Z + 1.5), (X + 1.5, G - 1.6, Z + 5.5), .1, 'white_wool', .03)
    for i, k in enumerate(('red', 'white', 'yellow', 'light_blue')): t = .2 + .2 * i; bit(w, X + .5 + t, G + 3.4 - 5.4 * t - .1, Z + 1.5 + 4 * t, k + '_wool', (.03, .3, .36), 14, 0, 1.)
    sign(w, cx - 1, w.ground(cx - 1, cz + 2) + 1, cz + 2, ['山口', '往西 什么都没有', '往东 什么都有过'], rot=12); w.mark('pass', cx - 1.4, g + 1.02, cz + .5, yaw=88, pitch=14, title='山口', line='他们从这儿往下看：什么也没有。很满意。')


def paramo(w, P):
    """High grass between the two rims, the helmet, the hermit."""
    r = w.rng; inside = lambda x, z: abs(w.ground(x, z) - 126) < 6
    for _ in range(70):
        x, z = int(r.integers(384, 428)), int(r.integers(-29, -6)); i = K.nearest_d(P, x, z)
        if i > 3.2 and w.name(x, w.ground(x, z), z) in ('grass_block', 'moss_block') and rnd('fr', x, z) < .8: flora.frailejon(w, x, w.ground(x, z), z, r.uniform(.7, 1.2))
    K.tufts(w, (383, -30, 432, -4), {'short_grass': 9, 'short_dry_grass': 6, 'tall_dry_grass': 3, 'tall_grass': 2, 'azure_bluet': 1, 'allium': .5}, .5, inside)
    # helmet of somebody who had also come this way
    x, z = 414, -11; y = w.ground(x, z); w.set(x, y + 1, z, 'mossy_cobblestone'); w.set(x + 1, y + 1, z, 'cobblestone_slab'); w.set(x - 1, y + 1, z + 1, 'mossy_cobblestone_slab'); w.prop(x + .5, y + 2.24, z + .5, 'gal_morion', .55, 200); A.slat(w, (x + 1.6, y + 1.3, z + 1.4), (x + .2, y + 3.4, z + .2), 'iron_block', .05, .03); w.set(x, y + 1, z + 1, 'poppy') if w.name(x, y, z + 1) == 'grass_block' else None
    sign(w, x - 2, w.ground(x - 2, z) + 1, z, ['一五六六年到此', '迷路', '头盔留给鸟'], rot=2); w.animal(x + .5, y + 2.42, z + .5, 'parrot', 210, '{Variant:4,Silent:1b}'); w.click(x + .5, y + 2, z + .5, 'mac_wil_helmet', .9, .8)


def hermit(w, P):
    """A cave with a door, and a man who takes a paper that is not printed yet."""
    cx, cz = 402, 1; g = 127; K.PLACES['hermit'] = (cx, g, cz, 5); c = w.frame(cx, g, cz); r = w.rng
    c.shape(-5, 1, -5, 5, 5, 8, lambda x, y, z: ((np.abs(x) / 4.6) ** 2.4 + ((z - 3.6) / 3.9) ** 2 + ((y - 1.2) / 3.9) ** 2 < 1.) | ((np.abs(x) < 1.1) & (z < 1) & (y < 4)), 'air')
    for X in range(-7, 8):
        for Z in range(-3, 10):                                                 # roof and walls stay closed
            for Y in range(1, 9):
                if c.is_air(X, Y, Z) and (Z >= 0) and not (((abs(X) / 4.7) ** 2.4 + ((Z - 3.6) / 4.) ** 2 + ((Y - 1.2) / 4.) ** 2 < 1.) or (abs(X) < 1.2 and Z < 1 and Y < 4)): c.set(X, Y, Z, K.pick(('stone', 'andesite', 'tuff', 'stone'), X // 2, Y // 2, Z // 2, 'hr'))
    c.fill(-5, 0, 0, 5, 0, 8, 'packed_mud'); c.mix(-5, 0, 0, 5, 0, 8, {'packed_mud': 5, 'coarse_dirt': 2, 'gravel': 1}); c.clear(-1, 1, -4, 1, 3, -1); c.fill(-1, 0, -4, 1, 0, -1, 'gravel')
    c.fill(-1, 1, 0, 1, 3, 0, 'spruce_planks'); c.door(0, 1, 0, 'south', 'spruce', open=True); c.set(-2, 1, -1, 'cobblestone_wall'); c.set(2, 1, -1, 'cobblestone_wall'); c.set(-2, 2, -1, 'lantern')
    F.rug(c, -1, 2, 2, 4, 1, 'wayuu'); F.bed_simple(c, -3, 1, 6, 'north', 'white', 'brown'); F.hearth(c, 2, 1, 6, 'north'); F.table(c, 1, 1, 3, 'south', 1, 1); F.rocking_chair(c, -1, 1, 4, 'north'); people.put(c, -.5, 1.55, 4.45, 'jose_arcadio_old', 185, sit=True, hand='{id:"minecraft:paper",count:1}')
    # the paper
    b = big('paper50'); im = pb.canvas(60, 79, 'd9d2bd', 255); K.es.picture('gyp_w_paper50', '马孔多日报\n火车到了'); pb.latin(im, None, 7, 'DIARIO DE', '2a2420', 'mini', 1); pb.latin(im, None, 19, 'Macondo', '2a2420', 'OLDENGL.TTF', 14); pb.line(im, 3, 21, 56, 21, '2a2420'); pb.latin(im, None, 32, 'LLEGÓ', '2a2420', 'game', 1); pb.latin(im, None, 40, 'EL TREN', '2a2420', 'game', 1)
    for k in range(43, 77, 4):
        for a, e in ((4, 28), (32, 56)): pb.line(im, a, k, e - int(6 * rnd('np', k, a)), k, '6e675a')
    im[43:61, 32:56] = pb.rgba('8a857a'); im[50:57, 36:50] = im[45:50, 45:50] = im[46:50, 37:41] = pb.rgba('2f3a38'); pb.disc(im, 39, 57, 2, 2, '2a2420'); pb.disc(im, 46, 57, 2, 2, '2a2420'); b.quad((-.34, .45, .05), (0, .45, 0), (0, -.45, 0), (-.34, -.45, .05), lambda s, t, P: K.pic(im)(s * .5, t, P), px=87, grow=0); b.quad((0, .45, 0), (.34, .45, .05), (.34, -.45, .05), (0, -.45, 0), lambda s, t, P: K.pic(im)(.5 + s * .5, t, P), px=87, grow=0)
    show(c, b, -.5, 2.45, 3.72, 180, .6, 9); pa.put(c, 1.75, 2.06, 3.3, 'oil_lamp'); light(c, 1, 2, 3, 12); pa.put(c, 1.3, 2.06, 3.75, 'coffee_cup')
    for i in range(9): bit(c, -3.6 + .02 * i, 1 + i * .09, 3.0, 'white_wool' if i % 2 else 'birch_planks', (.55, .09, .4), 6 * i - 20)
    for i in range(6): bit(c, -3.5 + .03 * i, 1 + i * .09, 2.1, 'birch_planks' if i % 2 else 'white_wool', (.55, .09, .4), 8 * i)
    F.shelf_row(c, 4, 2, 3, 'west', 3, 1, 'spruce', ('honey_bottle', 'bread', 'potato', 'glass_bottle', 'apple')); c.set(-2, 1, 2, 'barrel[facing=up]'); c.set(-2, 2, 2, 'potted_fern'); light(c, -2, 3, 4, 8); light(c, 2, 3, 5, 9); lit(c, 0, next(Y for Y in range(3, 9) if not c.is_air(0, Y + 1, 4)), 4)
    b = big('calendar'); im = pb.canvas(30, 40, 'ebe1cb', 255); im[:9] = pb.rgba('a82429'); pb.latin(im, None, 7, 'AÚN NO', 'fff6e0', 'mini', 1); pb.latin(im, None, 29, '73', '2a2420', 'ROCKB.TTF', 18); b.quad((-.3, .4, 0), (.3, .4, 0), (.3, -.4, 0), (-.3, -.4, 0), K.pic(im), px=50, grow=0)
    sign(c, 2, 2, -1, ['隐士', '报纸看完再说', '早五十年订的'], 'north'); sign(c, -3, 2, 5, ['天气预报', '一直很准', '没有人信'], 'east') if c.name(-4, 2, 5) != 'air' else None
    c.lectern(3, 1, 4, 'west', '读者来信', '山上的隐士', ['编辑先生：\n贵报明年三月的报纸\n今天才到。\n晚了。', '编辑先生：\n关于火车的那条\n请核实。\n山下连路都没有。', '编辑先生：\n讣告栏又把同一个名字\n登了两遍。\n他们家都叫这个。', '编辑先生：\n最后一期\n字印得很清楚，\n就是翻不到下一页。'])
    w.emit(cx + 2.8, g + 2.2, cz + 6.4, 'smoke', (.1, .1, .1), 0, 1, 12, 12); w.click(cx - .5, g + 2, cz + 3.7, 'mac_wil_paper', .8, .8); K.carve(w, K.path(w, [(402, -17), (402, -10), (402, -4)], [w.ground(402, -17), 127, 127], smooth=1), 1.1, 3)


def east_rim(w, P):
    i = K.at(P, 434, -46); x, z, y = P[i]; X, Z = int(x) + 3, int(z); G = w.ground(X, Z); sign(w, X, G + 1, Z, ['那边是海', '灰的', '他们从那边来', '没人回头看'], rot=5); w.mark('pass_east', float(x), float(y) + 1.02, float(z), yaw=262, pitch=12); seen = lambda X, Z: X > x + 1 and abs(math.atan2(Z - z + (X - x) * .1, X - x)) < .34; K.claim_land(w, (435, -80, 497, -20), seen); K.PLACES['pass_east'] = (int(x), int(y), int(z), 5)


# ------------------------------------------------------------------ the great fall
def fall(w, P):
    """Look-out, plank, rope bridge, pool, the cave behind the water."""
    r = w.rng; K.shelf(w, 354, -184, 4, 107, 1.2, reach=6); g = 107
    for x in range(347, 355):                                                    # timber platform out over the edge
        for z in range(-190, -181):
            if x <= 350 + (z % 3 == 0) or w.ground(x, z) < 106: w.set(x, 107, z, S(('spruce_planks', 'spruce_planks', 'oak_planks', 'stripped_spruce_wood')[int(r.integers(4))])) ; w.clear(x, 108, z, x, 112, z)
    for x, z in ((347, -190), (347, -186), (347, -182), (350, -190)):
        for y in range(106, 60, -1):
            if not w.is_air(x, y, z) and w.name(x, y, z) not in ('water',): break
            if y < 98: break
            w.set(x, y, z, 'stripped_spruce_log')
        w.set(x, 108, z, 'spruce_fence'); w.set(x, 109, z, 'spruce_fence')
    for z in range(-190, -181): z != -186 and w.is_air(347, 108, z) and w.set(347, 108, z, 'spruce_fence')
    w.set(347, 110, -182, 'lantern'); w.set(347, 108, -186, 'air'); w.set(347, 109, -186, 'air')
    for x in range(342, 347): w.set(x, 107, -186, S('spruce_slab', type='top'))  # the plank
    w.set(348, 108, -187, 'air'); sign(w, 349, 108, -183, ['观瀑台', '木板站一个人', '帽子自己按住'], rot=4); sign(w, 353, 108, -182, ['大瀑布', '四十四米', '量过一次', '没再量'], rot=6); A.bench(w.frame(352, 107, -187, 1), 2, 'tronco')
    w.mark('falls_top', 348.5, 108, -188.5, yaw=196, pitch=24)
    B = K.path(w, [(336, -170), (330, -174), (326, -180), (325, -184)], [63.4, 62.6, 62, 62], smooth=1.5)          # spit of white gravel out into the pool: the whole fall in one look
    for x, z, y in B:
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                X, Z = int(round(x)) + dx, int(round(z)) + dz; Y = int(round(y))
                if math.hypot(dx, dz) + rnd('spit', X, Z) < 2.5 and w.ground(X, Z) < Y: w.fill(X, w.ground(X, Z), Z, X, Y - 1, Z, 'gravel'); w.set(X, Y, Z, K.pick(('gravel', 'calcite', 'diorite', 'sand', 'gravel'), X, Z // 2, 'sb')); w.height[Z - Z0, X - X0] = Y; w.is_air(X, Y + 1, Z) or w.set(X, Y + 1, Z, 'air')
    w.mark('falls', 325.5, 63.02, -182.5, yaw=235, pitch=-26, title='大瀑布', line='四十四米。量它的人全身湿透。'); K.claim_land(w, (306, -190, 336, -164)); K.claim_land(w, (322, -232, 356, -203), lambda X, Z: X > 326 + .4 * (Z + 232))
    # rope bridge: over the lip, then over nothing
    L = []; a, b = (350.5, -190.5), (352.5, -223.5); n = 33
    for i in range(n + 1): t = i / n; L.append((a[0] + (b[0] - a[0]) * t + .9 * math.sin(t * math.pi), 108.0 + .5 * 0 - 1.0 * 4 * t * (1 - t) * .75, a[1] + (b[1] - a[1]) * t))
    for i, (x, y, z) in enumerate(L):
        q = round(y * 2) / 2; X, Z = int(x), int(math.floor(z))
        for d in (-1, 0, 1):
            w.clear(X + d, int(q - .5) , Z, X + d, int(q) + 4, Z)
            yy = q - .5; k = ('spruce_slab', 'oak_slab', 'spruce_slab', 'jungle_slab')[int(r.integers(4))]
            if not (d and rnd('hole', i, d) < .07 and 3 < i < n - 3): w.set(X + d, int(math.floor(yy)), Z, S(k, type='top' if yy % 1 else 'bottom'))
        for d in (-2, 2):
            for h in (0, 1, 2): w.is_air(X + d, int(q) + h, Z) and w.set(X + d, int(q) + h, Z, 'barrier')
    m, o = m_bridge([(x + .0, round((round(y * 2) / 2) * 2) / 2, z) for x, y, z in L], 1.45); show(w, m, *o, 0, 3., 0)
    for z in (-191, -224):
        for d in (-2, 2): X = int(L[0][0] if z == -191 else L[-1][0]) + d; w.fill(X, 104, z, X, 110, z, 'stripped_spruce_log'); w.set(X, 111, z, 'spruce_slab')
    K.shelf(w, 356, -227, 3.5, 107, reach=5)
    for x in range(350, 356):
        for z in range(-227, -223): w.set(x, 107, z, 'spruce_planks'); w.clear(x, 108, z, x, 112, z)
    for z in range(-227, -224): w.set(349, 107, z, 'spruce_planks'); w.set(349, 108, z, 'spruce_fence')
    sign(w, 355, 108, -227, ['桥编了三天', '走过去三分钟', '骡子不肯'], rot=2); w.animal(357.5, 108, -226.5, 'mule', 20, '{Silent:1b,Tame:1b,ChestedHorse:1b}'); pa.put(w, 355.2, 108, -224.6, 'suitcase', 80)
    # spray
    for y, s in ((104, .8), (84, 1.2), (66, 2.4)): w.emit(349.5, y, -198.5, 'cloud', (s, .6, 2.2), .01, 2, 3, 90)
    foam(w)
    w.emit(346.5, 63.2, -198.5, 'splash', (1.5, .1, 3), .1, 8, 2, 48); w.emit(345, 64, -198, 'white_smoke', (3, 1, 4), .005, 2, 6, 90); w.sound_spot(347, 64, -198, 'place.river', 600, 60, 3.0)


def foam(w):
    """White threads over the falling water, two layers of them, thicker the further it has fallen; and the boil at its foot."""
    white = lambda a: np.stack([232 + 0 * a, 244 + 0 * a, 246 + 0 * a, a], -1)
    def threads(k, thin):
        def f(s, t, P):
            y, z = P[..., 1], P[..., 2]; deep = np.clip(1 - y / 42, 0, 1); n = A.noise(z * 3.1 + 40 * k, y * .16, 0 * z, 1., 311 + k) * .6 + A.noise(z * 7.3, y * .34 + 9 * k, 0 * z, 1., 317 + k) * .4; edge = np.minimum(z + 4, 4 - z) * .5
            return white(np.where((n > thin - .20 * deep) & (edge + (n - .5) > .12), 235, 0))
        return f
    for k, x, thin in ((0, 348.93, .60), (1, 348.66, .70)):
        b = big(f'fall_{k}'); [b.quad((0, y + 7, -4), (0, y + 7, 4), (0, y, 4), (0, y, -4), threads(k, thin), px=8, grow=0) for y in range(0, 42, 7)]; show(w, b, x, 62.9, -198.0, 0, 5., natural=True)
    def boil(s, t, P):
        r = np.hypot((P[..., 0] + 5) / 1.5, P[..., 2]) / 6.5; n = A.noise(P[..., 0] * 1.7, P[..., 2] * 1.7, 0 * r, 1., 331) * .6 + A.noise(P[..., 0] * 4.1, P[..., 2] * 4.1, 0 * r, 1., 337) * .4; return white(np.where(n > .30 + .55 * r, 230, 0))
    b = big('fall_foot'); b.quad((-10, .06, -7), (0, .06, -7), (0, .06, 7), (-10, .06, 7), boil, px=8, grow=0); show(w, b, 349.0, 62.95, -198.0, 0, 4., natural=True)


CAVE = (358, 62, -198)


def cave(w):
    """Behind the water: a wet ledge, a hall, and on its floor the first Macondo, twenty pebbles along a trickle."""
    r = w.rng; cx, g, cz = CAVE
    hall = lambda x, y, z: ((x - cx) / 6.2) ** 2 + ((y - g) / 7.5) ** 2 + ((z - cz) / 7.2) ** 2 + (A.noise(x, y, z, 3., 5) - .5) * .35 < 1
    ys, zs, xs = np.mgrid[g + 1:g + 9, cz - 9:cz + 10, 352:cx + 9]; m = hall(xs.astype(float), ys.astype(float), zs.astype(float)) & (xs > 351)
    for x in range(351, cx + 10):                                                # close shell first
        for z in range(cz - 11, cz + 12): x > 351 and w.fill(x, g - 2, z, x, g, z, K.pick(('stone', 'tuff', 'andesite', 'mossy_cobblestone', 'gravel', 'moss_block'), x // 2, z // 2, 'cv'))
    w.paint(xs[m], ys[m], zs[m], 'air')
    # mouth: the water hangs before it (x 349..351, z -202..-195)
    for z in range(-202, -194): w.clear(352, g + 1, z, 354, g + 5 - (z in (-202, -195)), z)
    # ledge from the south bank through the rock into the hall
    pts = [(344, -180), (346, -184), (347.5, -188), (350, -191.5), (353.5, -194), (356, -195)]; Q = K.path(w, pts, [63.5, 64, 64, 63.5, 63, 62.5], smooth=1.2)
    for x, z, y in Q:
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                X, Z = int(math.floor(x + .5)) + dx, int(math.floor(z + .5)) + dz; Y = int(round(y))
                if 349 <= X <= 351 and -202 <= Z <= -195 or X < 343: continue
                w.clear(X, Y + 1, Z, X, Y + 4, Z); w.name(X, Y, Z) in ('air', 'water', 'grass_block', 'dirt') and w.set(X, Y, Z, K.pick(('mossy_cobblestone', 'stone', 'cobblestone'), X, Z)); w.fill(X, 60, Z, X, Y - 1, Z, 'stone') if w.name(X, Y - 1, Z) in ('air', 'water') else None
                w.height[Z - Z0, X - X0] = Y if X < 349 else w.height[Z - Z0, X - X0]
    # the little town
    tx, tz = cx + 1, cz + 1
    for z in range(cz - 5, cz + 6): X = int(round(tx + 1.6 * math.sin(z * .5))); w.set(X, g, z, 'water'); w.set(X, g - 1, z, 'calcite'); (w.set(X + 1, g, z, 'water'), w.set(X + 1, g - 1, z, 'sand')) if z % 2 else None
    for i in range(20):
        z = cz - 4.4 + (i % 10) * .95; s = -1 if i < 10 else 1; X = tx + 1.0 + 1.6 * math.sin(math.floor(z) * .5) + s * 1.75; q = r.uniform(.2, .27)
        bit(w, X, g + 1, z, 'smooth_quartz', (q * 1.3, q, q), 90 + 12 * math.sin(z), 0, .8); bit(w, X, g + 1 + q, z, 'hay_block', (q * 1.5, .06, q * 1.25), 90 + 12 * math.sin(z), 0, .8); i % 3 == 0 and bit(w, X + s * .35, g + 1, z + .3, 'short_grass', .3, 0, 0, .6)
    pb.put(w, tx - 2.3, g + 1, cz + 3.2, 'candlestick', 0); [w.set(x, g + 1, z, f'candle[candles={n},lit=true]') for x, z, n in ((cx - 2, cz + 5, 3), (cx + 4, cz - 3, 2), (cx + 4, cz + 3, 4), (cx - 3, cz - 5, 2)) if w.is_air(x, g + 1, z) and w.name(x, g, z) not in ('water', 'air')]
    # drawing on the wall, his stone table, his chair
    b = big('cavemap'); im = pb.canvas(120, 87, '000000', 0)
    for k in range(120): y = 52 + 8 * math.sin(k / 14); im[int(y) - 1:int(y) + 1, k] = pb.rgba('dfe9ea'); im[int(y) + 4, k] = pb.rgba('b9c6c8')
    for i in range(20): X = 8 + (i % 10) * 11; y = 52 + 8 * math.sin(X / 14) + (-17 if i < 10 else 21); pb.poly(im, [(X - 3, y + 3), (X - 3, y - 1), (X, y - 4), (X + 3, y - 1), (X + 3, y + 3)], 'f2ead2'); pb.line(im, X, y + (4 if i < 10 else -5), X, 52 + 8 * math.sin(X / 14) + (-2 if i < 10 else 6), 'c9893c')
    pb.latin(im, None, 10, 'DE CADA CASA AL RÍO,', 'f2ead2', 'game', 1); pb.latin(im, None, 21, 'LOS MISMOS PASOS', 'f2ead2', 'game', 1); K.es.picture('gyp_w_cavemap', '每家到河边 一样远'); b.quad((0, 2.175, -1.5), (0, 2.175, 1.5), (0, 0, 1.5), (0, 0, -1.5), K.pic(im), light=5, px=40, grow=0, both=False)
    X = cx + 6
    while w.is_air(X, g + 3, cz): X += 1
    w.fill(X, g + 1, cz - 2, X, g + 4, cz + 2, 'smooth_stone') ; w.fill(X - 1, g + 1, cz - 2, X - 1, g + 4, cz + 2, 'air'); show(w, b, X - .03, g + 1.6, cz + .5, 0, .9, 11, 1.2)
    sx, sz = cx - 2, cz + 4; F.table(w, cx - 1, g + 1, cz - 4, 'south', 2, 1, 'oak', 'stone'); pa.put(w, cx - .8, g + 2.06, cz - 3.5, 'compass_box', 20); item(w, cx + .1, g + 2.08, cz - 3.5, 'paper', .5, 15, True); pa.put(w, cx + .5, g + 2.06, cz - 3.3, 'coffee_cup'); F.chair(w, cx, g + 1, cz - 5, 'south', 'stool')
    bit(w, cx + 3.3, g + 1, cz + 4.4, 'brown_wool', (.9, .08, 1.8), 40); bit(w, cx + 2.8, g + 1.08, cz + 3.7, 'white_wool', (.5, .14, .3), 40)
    for _ in range(26):                                                          # drops, shining moss
        x, z = int(r.integers(cx - 5, cx + 7)), int(r.integers(cz - 6, cz + 7)); y = g + 1
        while w.is_air(x, y, z) and y < g + 12: y += 1
        if y > g + 4 and w.is_air(x, y - 1, z): w.set(x, y - 1, z, 'pointed_dripstone[thickness=tip,vertical_direction=down]' if r.random() < .5 else 'glow_lichen[up=true]' if r.random() < .6 else 'spore_blossom')
    for x, y, z, l in ((cx, g + 5, cz, 9), (cx + 3, g + 4, cz + 3, 8), (cx + 3, g + 4, cz - 3, 8), (cx - 3, g + 4, cz + 2, 7)): light(w, x, y, z, l)
    w.emit(cx + 1, g + 4, cz, 'glow', (3, 1.5, 3), 0, 1, 12, 20); w.emit(cx, g + 6, cz, 'dripping_dripstone_water', (3, .5, 3), 0, 1, 10, 20); w.emit(352.5, g + 2, cz, 'cloud', (.3, 1, 2.5), .01, 1, 4, 24)
    sign(w, cx - 1, g + 1, cz + 5, ['第一座马孔多', '人口二十', '全是石头', '没有一个死的'], rot=7) if w.is_air(cx - 1, g + 1, cz + 5) else None; sign(w, 344, 65, -184, ['水帘后面', '别打伞', '没用'], rot=4) if w.is_air(344, 65, -184) else None
    w.click(tx, g + 1, cz, 'mac_wil_stones', 2.2, .5); w.mark('behind_water', 356.5, g + 1, cz - 1.5, yaw=280, pitch=14, title='水帘后面', line='他在这里摆过一座镇子。二十颗白石头。')


def bank(w, P):
    """Down the river: hunter's stand, orange trees, bees."""
    B = P['bank']; x, z, _ = off(B, 296, -142, 7); cx, cz = int(x), int(z); g = w.ground(cx, cz); K.PLACES['hunter'] = (cx, g, cz, 5); c = w.frame(cx, g, cz)
    for X in (-2, 2):
        for Z in (-2, 2): c.fill(X, c.ground(X, Z) + 1, Z, X, 7, Z, 'stripped_jungle_log'); c.fill(X, 8, Z, X, 9, Z, 'jungle_fence')
    c.fill(-2, 6, -2, 2, 6, 2, S('spruce_slab', type='top')); A.rail(c, -2, -2, 2, 2, 7, 'jungle', 0.); c.set(0, 7, 2, 'air'); A.roof(c, [(-3, -3, 3, 3)], 10, 'palma', .5)
    for Y in range(1, 7): c.set(0, Y, 3, S('ladder', facing='south')); c.set(0, Y, 2, 'stripped_jungle_log') if Y < 7 else None
    c.set(0, 6, 2, 'stripped_jungle_log'); c.set(0, 7, 2, 'air'); F.straw_mat(c, -1, 7, -1, 'south', 'green'); people.put(c, 1.2, 7, -.6, 'townsman_a', 140, hand='rifle'); pa.put(c, -1.2, 7, 1.4, 'coffee_pot', 30); c.set(-1, 7, 1, 'lantern')
    sign(c, 1, 7, 2, ['等老虎', '第三年', '老虎也在等'], None, rot=8); item(c, 1.7, 7.05, .8, 'cooked_chicken', .4, 20, True); w.click(cx + 1.2, g + 7, cz - .6, 'mac_wil_hunter', .8, 1.9)
    ox, oz, _ = off(B, 281, -124, 5)
    for i, (dx, dz) in enumerate(((0, 0), (5, 3), (-4, 4), (2, 8), (8, 9), (-1, 13))):
        X, Z = int(ox + dx), int(oz + dz)
        if K.nearest_d(B, X, Z) > 2.8 and X > 264: flora.orange_tree(w, X, w.ground(X, Z), Z, .9)
    for i in range(14): X, Z = ox + rnd('o', i) * 12 - 3, oz + rnd('p', i) * 14 - 1; X > 264 and bit(w, X, w.ground(int(X), int(Z)) + 1, Z, 'orange_terracotta', (.2, .18, .2), 40 * i, 0, .5)
    X, Z = int(ox + 3), int(oz + 5); G = w.ground(X, Z); w.fill(X, G + 1, Z, X, G + 2, Z, 'spruce_fence'); w.set(X, G + 3, Z, S('beehive', facing='south', honey_level=5)); w.set(X, G + 4, Z, 'spruce_slab'); w.emit(X + .5, G + 3, Z + 1.2, 'falling_honey', (.2, .1, .1), 0, 1, 20, 16); [w.animal(X + a, G + b, Z + d, 'bee', 60 * a, '{Silent:1b}') for a, b, d in ((1.6, 3.6, 1.2), (-.9, 4.1, 1.8), (.6, 2.9, 2.2))]
    sign(w, X - 1, w.ground(X - 1, Z) + 1, Z, ['野橙子路', '蜂蜜自取', '蜜蜂不同意'], rot=1); w.sound_spot(X, G + 2, Z, 'event.wings', 160, 10, .5)
    # lightning tree on the way to the falls
    x, z, _ = off(P['spur'], 351, -97, -6); X, Z = int(x), int(z); G = w.ground(X, Z); K.PLACES['lightning'] = (X, G, Z, 5); K.soil(w, X, Z, 4, ('coarse_dirt', 'gravel', 'podzol'), 1., 2.5); H = 11
    for i in range(H):
        w.set(X, G + 1 + i, Z, S('stripped_dark_oak_wood' if i % 4 == 1 else 'dark_oak_wood')); i < 7 and w.set(X + 1, G + 1 + i, Z, S('dark_oak_wood' if i % 3 else 'magma_block')); i < 3 and w.set(X, G + 1 + i, Z + 1, S('dark_oak_wood'))
    for i, (dx, dz, up) in enumerate(((-1, 0, 7), (-2, 0, 8), (-3, -1, 9), (0, -1, 9), (0, -2, 10), (1, -3, 11), (2, 0, 6), (3, 1, 6), (4, 1, 7))): w.set(X + dx, G + up, Z + dz, 'dark_oak_wood')
    w.set(X - 3, G + 10, Z - 1, 'dark_oak_fence'); w.set(X, G + 12, Z, 'dark_oak_fence'); flora.fallen_log(w, X + 5, w.ground(X + 5, Z + 4), Z + 4, 6)
    w.emit(X + .8, G + 6, Z + .5, 'smoke', (.3, 2, .3), .005, 1, 8, 30); w.emit(X + .8, G + 8, Z + .5, 'electric_spark', (.5, 2, .5), .02, 1, 30, 24); light(w, X + 2, G + 3, Z, 8); sign(w, X - 2, w.ground(X - 2, Z + 2) + 1, Z + 2, ['雷打过两次', '第二次是', '来道歉的'], rot=2); w.click(X + .5, G + 1, Z + .5, 'mac_wil_tree', 1.6, 2.)


def face_the_way(w, P):
    """Standing signs of the trail look at the place on the path from which one reads them."""
    allp = np.concatenate(list(P.values()))
    for (x, y, z), d in list(w.be.items()):
        n = w.name(x, y, z)
        if not n.endswith('_sign') or '_wall_' in n or x < 263 or not -240 < z < 40: continue
        e = np.hypot(allp[:, 0] - x, allp[:, 1] - z); e = np.where(np.abs(allp[:, 2] - y) > 4, 99, np.abs(e - 2.2)); i = int(np.argmin(e))
        if e[i] > 11: continue
        w.set(x, y, z, S(n, rotation=int(round(math.degrees(math.atan2(-(allp[i, 0] - x - .5), allp[i, 1] - z - .5)) / 22.5)) % 16), d)


def dress(w, P):
    """Forest along the ways: the paths leave a wide scar that the wilderness does not touch."""
    zz, xx = np.mgrid[-512:512, -512:512]; near = np.full(xx.shape, 99.); allp = np.concatenate([p[::2, :2] for p in P.values()])
    from scipy.spatial import cKDTree
    q = (xx > 262) & (xx < 482) & (zz > -240) & (zz < 25); near[q] = cKDTree(allp).query(np.stack([xx[q], zz[q]], 1), distance_upper_bound=20)[0]
    m = near < 15; keep = near < 3.4
    for x, y, z, r in K.PLACES.values(): keep |= np.hypot(xx - x - .5, zz - z - .5) < r + 1.5
    keep |= (np.abs(xx - 350) < 12) & (zz > -232) & (zz < -176); keep |= (xx > 382) & (xx < 432) & (zz > -30) & (zz < -4); keep |= (np.abs(zz + 25) < 6 + .35 * (372 - xx)) & (xx < 376) & (xx > 340)
    keep |= (xx > 321) & (xx < 350) & (zz > -232) & (zz < -170) | (xx > 306) & (xx < 336) & (zz > -190) & (zz < -166)               # the pool stays open
    for y in range(1, 5): keep |= np.asarray(w.a[np.minimum(w.height + y, 190), zz + 512, xx + 512] != 0) & m & (w.names_mask(w.a[np.minimum(w.height + y, 190), zz + 512, xx + 512], ('short_grass', 'fern')) == 0)
    keep |= (xx > 434) & (np.abs(np.arctan2(zz + 46 + (xx - 434) * .1, xx - 434.)) < .36) & (zz > -90) & (zz < -15)
    flora.mountain_forest(w, None, .62, keep=keep, mask=m & (xx > 263), rng=np.random.default_rng(26))


def build(w):
    P = ways(w); start(w, P['main']); birth(w, P['main']); chapel(w, P['main']); dream(w, P['main']); thrown_away(w, P['main']); loom(w, P['main']); lance(w, P['main']); spring(w, P['main']); summit(w, P['main']); hermit(w, P['main']); paramo(w, P['main']); east_rim(w, P['main'])
    fall(w, P); cave(w); bank(w, P); dress(w, P); face_the_way(w, P); K.tidy(w, (263, 58, -240, 482, 188, 24)); return P
