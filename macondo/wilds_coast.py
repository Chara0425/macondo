"""Old Riohacha, on the far side of the sierra: a bay, five white houses, a pier.  The place everybody came from and nobody asks about."""
import math

import numpy as np

from . import arch as A, flora, furn as F, people, props_a as pa, props_b as pb, wilds_kit as K
from .blocks import S
from .wilds_kit import TAU, big, show, sign, item, bit, light, lit, rnd
from .wilds_trail import m_lance
from .world import X0, Z0, SEA

Q = 64                                                                       # quay, houses stand on it
XF, Z_N, Z_S = 487, -150, -92                                                # street front, north and south end of the level ground


def terrain(w):
    """Cut the bay into the foot of the mountain: level ground, rock sides, an amphitheatre behind."""
    H = w.height
    for z in range(Z_N - 34, Z_S + 22):
        for x in range(440, 512):
            c = w.a[:, z - Z0, x - X0]; h = int(H[z - Z0, x - X0]); n = A.noise(x * 1., 0., z * 1., 7., 41) - .5; n2 = A.noise(x * 1., 0., z * 1., 2.6, 42) - .5
            dz = max(Z_N - z, z - Z_S, 0); dx = max(466 - x + 5 * n, 0); t = Q + .4 + dx * (1.75 + n) + dz * (2.9 + 1.5 * n) + (n2 * 4 * min(1, (dx + dz) / 3)); t = int(round(t))
            if x >= 498 + 2 * n: t = min(t, int(61 - (x - 498) * .8 - (n2 > .2)))
            if t >= h and not (dx + dz == 0 and x < 498): continue
            t = min(t, h) if dx + dz else t
            if t >= 54 and t < h: c[t + 1:h + 1] = 0; c[max(t, SEA) + 1:h + 5] = 0
            if t > h: c[h:t] = S('stone')
            c[t + 1:SEA + 1] = S('water')
            inner = dx + dz == 0
            c[t] = S('sand' if t < SEA + 1 or (n > .12 and inner) else ('coarse_dirt' if n < -.18 else 'packed_mud' if n < 0 else 'smooth_sandstone' if n2 > .28 else 'sand') if inner else K.pick(('stone', 'granite', 'andesite', 'tuff', 'coarse_dirt', 'grass_block', 'grass_block'), int((x + 6 * n) // 3), t // 2, int((z + 5 * n2) // 3), 'rc'))
            c[t - 2:t] = S('sandstone') if t < Q + 3 else S('stone'); H[z - Z0, x - X0] = t


def descent(w):
    box = (445, -200, 505, -40); P = K.path(w, K.route(w, [(466, -68), (476, -76), (490, -84), (491, -96)], box, 9.), slope=.62); K.carve(w, P, 1.5, 6, cut=2.2); return P


def quay(w):
    for z in range(-146, -104):
        for x in range(494, 499):
            w.set(x, Q, z, K.pick(('stone_bricks', 'andesite', 'cobblestone', 'polished_andesite'), x, z // 2)) if x < 498 else w.set(x, Q, z, 'stone_bricks')
            for y in range(55, Q): w.set(x, y, z, K.pick(('stone_bricks', 'cobblestone', 'mossy_cobblestone' if y < 64 else 'stone_bricks'), y, z // 2)) if x > 495 else None
            w.height[z - Z0, x - X0] = Q; w.clear(x, Q + 1, z, x, Q + 6, z)
        if z % 7 == 0: w.set(498, Q + 1, z, 'stone_brick_wall')
        for x in range(499, 512):                                            # deep enough for a boat
            for y in range(57, SEA + 1): w.set(x, y, z, 'water')
            w.fill(x, 52, z, x, 56, z, 'sandstone'); w.height[z - Z0, x - X0] = 56
    A.jetty(w.frame(499, Q, -125, 3), 10, 3, True, 56 - Q); w.set(498, Q + 1, -126, 'air')
    # two cannon that have never hit anything
    b = big('cannon'); dark = lambda al, ac, k: pb.tone(pb.RAMP['iron'] if 'iron' in pb.RAMP else K.gy.CLOTH['night'], 2.6 + 1.2 * (k == 0) - .8 * (k == 1) + .5 * ((al * 16).astype(int) % 9 == 0))
    b.bar((0, .72, .75), (0, .98, -1.25), .34, dark); b.bar((0, .70, .95), (0, .75, .55), .42, dark); b.bar((0, .95, -1.1), (0, 1.0, -1.32), .4, dark); b.bar((0, .69, 1.1), (0, .7, .93), .16, dark)
    for s in (-1, 1):
        b.bar((s * .3, .55, .8), (s * .3, .62, -.5), (.12, .34), 'oak')
        for zz in (.62, -.32): b.bar((s * .36, .22, zz), (s * .5, .22, zz), .4, 'walnut')
    for z, yaw in ((-137.5, 270), (-113.5, 262)): show(w, b, 495.6, Q + 1, z, yaw + 0, 1.6); [w.set(494, Q + 1, int(z) + d, S('stone_button', face='floor')) for d in (-2,)]
    [bit(w, 494.2 + .3 * (i % 3) + .15 * (i // 3), Q + 1 + .25 * (i // 3), -135.6, 'black_concrete', .27, 0) for i in range(5)]
    sign(w, 493, Q + 1, -134, ['港口大炮', '打过一次', '打中了海'], rot=4); sign(w, 495, Q + 1, -110, ['海盗请注意', '本镇午睡', '两点到五点'], rot=4)
    # what Drake left behind: a caiman stuffed with straw, addressed to a queen
    pb.put(w, 492.4, Q + 1, -121.5, 'crocodile', 300); [bit(w, 492.4 + a, Q + 1.32 + .1 * k, -121.5 + d, 'hay_block', (.3, .2, .26), 40 * k, 0) for k, (a, d) in enumerate(((.1, .2), (-.25, -.15), (.4, .5)))]; w.set(491, Q + 1, -120, 'barrel[facing=up]'); item(w, 491.5, Q + 2.05, -119.5, 'wheat', .5, 30, True)
    sign(w, 491, Q + 1, -123, ['鳄鱼 塞稻草', '收件人 女王', '邮资未付', '放了三百年'], rot=5); w.click(492.4, Q + 1, -121.5, 'mac_wil_caiman', 1.8, .8)
    # the sloop
    show(w, sloop(), 503.8, 62.75, -134.5, 90, 3.); A.rope(w, (498.4, Q + 1.4, -133), (501, 63.9, -134), .3)
    w.entity(502.5, 62.6, -118.5, '{id:"minecraft:oak_boat"}', 80)
    # nets, fish, baskets
    for x in (491, 493): w.fill(x, Q + 1, -107, x, Q + 3, -107, 'spruce_fence')
    b = big('net'); net = lambda s, t, P: np.where((((s * 60).astype(int) % 5 == 0) | ((t * 40).astype(int) % 5 == 0))[..., None], np.array([196, 178, 134, 255], np.uint8), np.uint8(0)); b.quad((-1.1, 1.5, 0), (1.1, 1.5, 0), (.9, 0, .5), (-1.2, .1, .35), net, px=32, grow=0); b.rope((-1.1, 1.5, 0), (1.1, 1.5, 0), .1); show(w, b, 492.5, Q + 1.9, -106.5, 0, 1.2)
    people.put(w, 492.2, Q + 1.42, -105.0, 'townsman_b', 170, sit=True, hat='straw'); w.set(492, Q + 1, -105, S('spruce_stairs', facing='south')); F.sack(w, 494.4, Q + 1, -106.3, 'salt', .7)
    A.slat(w, (490.5, Q + 1, -110), (490.5, Q + 3, -110), 'stripped_oak_log', .1, .1); A.slat(w, (490.5, Q + 1, -108.4), (490.5, Q + 3, -108.4), 'stripped_oak_log', .1, .1); pa.put(w, 490.5, Q + 2.9, -109.2, 'fish_string', 90, on='ceiling')
    w.sound_spot(500, Q, -125, 'place.sea_grey', 800, 60, 2.2); w.emit(500, 62.9, -130, 'splash', (.4, .05, 14), 0, 2, 6, 40)


def sloop():
    b = big('sloop'); P = K.gy.CLOTH; wood = lambda al, ac, k: pb.tone(P['oak'], 3.2 + .9 * (A.noise(al * 3, ac * 2, k * 1., 1., 3) - .5) - 1.1 * ((ac * 8).astype(int) % 4 == 0)); L = 7.2; n = 12
    def hull(t): u = t * 2 - 1; return 1.05 * (1 - abs(u) ** 2.6) ** .8 + .06, .55 + .55 * u * u, -.75 + .45 * abs(u) ** 3   # half width, rail height, keel
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; z0, z1 = (t0 - .5) * L, (t1 - .5) * L; (w0, r0, k0), (w1, r1, k1) = hull(t0), hull(t1)
        for s in (-1, 1):
            f = lambda S_, T, Pp: pb.tone(P['oak'], 3.1 + .9 * (A.noise(Pp[..., 2] * 2, T * 7, s * 1., 1., 5) - .5) - 1.2 * ((T * 14).astype(int) % 4 == 0) - .9 * (T > .6) + 1.4 * (T < .1))
            q = [(s * w0, r0, z0), (s * w1, r1, z1), (s * w1 * .35, k1, z1), (s * w0 * .35, k0, z0)]; b.quad(*(q if s < 0 else (q[1], q[0], q[3], q[2])), f, px=16)
        b.quad((-w0 * .96, .12, z0), (w0 * .96, .12, z0), (w1 * .96, .12, z1), (-w1 * .96, .12, z1), lambda S_, T, Pp: pb.tone(P['oak'], 3.6 - 1.1 * ((Pp[..., 0] * 16).astype(int) % 5 == 0)), px=16)
    b.bar((0, -.5, .6), (0, 6.6, .75), .16, 'oak'); b.bar((0, 1.3, .7), (0, 1.55, -3.2), .1, 'oak'); b.bar((0, .9, 3.3), (0, 1.5, 4.8), .11, 'oak')
    sail = K.cloth(['linen', 'white', 'linen'], .8, 3, .3, ('dirty', 'coral'), .6); b.quad((0, 6.2, .6), (0, 6.0, .4), (.55, 1.7, -3.1), (.1, 1.5, .5), lambda s, t, Pp: sail(s * 3.6, t * 4.6, Pp)); jib = K.cloth(['white', 'linen'], .7, 5, .2, ('dirty',), .6); b.quad((0, 5.4, .85), (0, 5.3, .95), (.3, 1.5, 4.5), (-.1, 1.3, 1.1), lambda s, t, Pp: jib(s * 3, t * 4, Pp))
    for x in (-1, 1): b.rope((0, 6.2, .75), (x * .95, .75, .3), 0, .03)
    b.rope((0, 6.4, .75), (0, 1.4, 4.7), 0, .03); b.flag(.05, 6.7, .75, .7, ('crimson', 'linen'), 60); return b


# ------------------------------------------------------------------ houses
def merchant(w):
    """House of the Aragonese merchant and of the woman who sat down on the stove when the bells rang."""
    c = w.frame(XF, Q, -138, 3); rng = np.random.default_rng(1566)
    def furnish(f, r, rn):
        x0, z0, x1, z1, y = r['x0'], r['z0'], r['x1'], r['z1'], r['y'] + 1; k = r['kind']
        if k == 'cocina':
            F.tiles(f, x0, z0, x1, z1, y - 1, 'brick', None); K.shelf_things(f, x0 + .0, y + 1.5, z1 - .3, 270, ('honey_bottle', 'bowl', 'potato', 'bread'), 1.3); pa.put(f, x0 + 1.6, y + 3.0, z1 + .6, 'fish_string', 0, on='ceiling', scale=.55)
            # the stove: warm, with a dent, and a cushion chained to it by the family
            f.set(x1, y, z0 + 2, 'bricks'); f.set(x1, y, z0 + 3, S('furnace', facing='west', lit=True)) if z0 + 3 <= z1 else None; bit(f, x1 + .5, y + 1, z0 + 2.5, 'smooth_stone', (.96, .07, .96)); bit(f, x1 + .5, y + 1.07, z0 + 2.5, 'red_wool', (.6, .1, .6), 12)
            sign(f, x1, y + 1, z0 + 3, ['此炉烧过', '一位曾祖母', '坐姿 端正'], 'west') if not f.is_air(x1 + 1, y + 1, z0 + 3) else None; F.table(f, x0 + 1, y, z1, 'north', 2, 1); pa.put(f, x0 + 1.2, y + 1.06, z1 + .5, 'bread_basket', 20); pa.put(f, x0 + 2.1, y + 1.06, z1 + .5, 'coffee_pot', 40); f.click(x1 + .5, y + 1, z0 + 2.5, 'mac_wil_stove', .9, .6); light(f, x0 + 1, y + 2, z0 + 1, 9); light(f, x1, y + 2, z1, 6)
            f.set(x0, y, z0 + 1, 'decorated_pot'); item(f, x0 + 1.5, y + 1.07, z1 + .8, 'egg', .3, 0, True)
        elif k == 'sala':
            F.tiles(f, x0, z0, x1, z1, y - 1, 'blue'); F.shop_shelves(f, (x0 + x1) // 2, y, z0, 'south', min(3, x1 - x0 + 1), 3, 'spruce', 'pharmacy', '烫伤药'); F.rocking_chair(f, x1, y, z1 - 1, 'west'); F.table_round(f, x0, y, z1 - 1, 'dark_oak', 'white'); pb.put(f, x0 + .5, y + .97, z1 - .5, 'chess_board', 20, .22); light(f, x0 + 1, y + 2, z1 - 1, 8); F.birdcage(f, x1, y + 3, z1, 'hanging', 0, bird=1); f.painting(x0, y + 1, z1 - 1, 'east', 'macondo:ursula_portrait') if not f.is_air(x0 - 1, y + 1, z1 - 1) else None; bit(f, x1 + .5, y + .55, z1 - .5, 'red_wool', (.5, .1, .5), 20)
        elif k == 'alcoba' and z0 < -6:                                      # the room without a window
            for zz in range(z0 - 1, z1 + 2):
                for yy in (y, y + 1, y + 2, y + 3):
                    if f.name(x1 + 1, yy, zz) not in ('white_terracotta', 'calcite', 'air'): f.set(x1 + 1, yy, zz, 'white_terracotta')
            F.bed_net(f, x0, y, z0, 'south', True, 'white', 'white'); F.side_table(f, x1, y, z0, 'south', 'dark_oak', 'drawer'); pa.put(f, x1 + .5, y + .96, z0 + .5, 'oil_lamp'); light(f, x1, y + 1, z0, 10); F.trunk(f, x1, y, z1, 'north'); show(f, K.board('fakewindow', K.im_window(), 1.15), x1 + .99, y + 1.75, (z0 + z1) / 2 + .6, 90, .8, 8); F.rug(f, x0 + 2, z0 + 1, x1, z1 - 1, y, 'persian') if x1 - x0 > 2 else None; K.sign(f, x1, y + 2, z1, ['画的', '风也是画的'], 'west') if not f.is_air(x1 + 1, y + 2, z1) else None; light(f, x0, y + 3, z1, 6); f.click(x0 + 1, y, z0 + 1, 'mac_wil_nowindow', 1.8, 1.0)
            sign(f, x0, y + 2, z1, ['无窗卧室', '梦里的海盗', '进不来'], 'east') if not f.is_air(x0 - 1, y + 2, z1) else None
        elif k == 'alcoba': F.room(f, x0, z0, x1, z1, y, 'store', rn, h=4)
        elif k == 'zaguan': f.set(x0, y, z0, 'decorated_pot'); show(f, K.board('chart', K.im_chart(), 1.5), x0 + .01, y + 1.6, z0 + 2.4, 270, .8, 6); pb.put(f, x0 + .3, y, z1 - .2, 'umbrella_closed', 270); [f.prop(x1 + .86, y + 1.75, z0 + 1.2 + .75 * i, h_, .5, 90, 80) for i, h_ in enumerate(('hat_straw', 'hat_vueltiao', 'hat_panama'))]; light(f, x0, y + 2, z0 + 1, 7)
        elif k == 'patio': F.cistern(f, x0 + 1, y, z0 + 1, 1, 1); flora.shrub(f, x1, y - 1, z0 + 1, 'begonia'); f.set(x0, y, z1 - 1, 'decorated_pot'); F.birdcage(f, x1, y, z1 - 2, 'standing')
        elif k == 'corredor': F.bench(f, x0 + 2, y, z0, 'north', 2); pb.put(f, x1 - .5, y, z0 + .4, 'umbrella_closed')
    R = A.house(c, 14, 18, 1, 'patio', 'cal_azul', rng, .5, furnish); sign(c, 3, 2, 1, ['药和消遣', '专为太太', '一半家产'], 'south'); people.put(c, .6, 1.5, 2.6, 'townswoman_a', 10, sit=True, hat=False); F.chair(c, 0, 1, 2, 'south', 'hide'); bit(c, .5, 1.42, 2.5, 'red_wool', (.62, .1, .6), 0); sign(c, 2, 1, 3, ['坐垫只坐半边', '勿问'], rot=15); return R


def tavern(w):
    """Harbour tavern that calls itself a museum of pirates."""
    c = w.frame(XF, Q, -122, 3); rng = np.random.default_rng(3)
    def furnish(f, r, rn):
        x0, z0, x1, z1, y = r['x0'], r['z0'], r['x1'], r['z1'], r['y'] + 1; k = r['kind']
        if k == 'sala':
            F.bar_back(f, (x0 + x1) // 2, y, z0, 'south', 3, 'dark_oak', '海盗酒馆', low=True); F.counter(f, (x0 + x1) // 2, y, z0 + 2, 'south', 3); F.table_round(f, x0, y, z1, 'spruce'); F.chair(f, x0 + 1, y, z1, 'west', 'stool'); pb.put(f, x0 + .5, y + .97, z1 + .5, 'dominoes', 10, .2); light(f, x0 + 2, y + 2, z1, 9); light(f, x0, y + 2, z0 + 1, 7); people.put(f, (x0 + x1) // 2 + .5, y, z0 + 1.4, 'townsman_a', 10)
            sign(f, x1, y + 2, z1 - 1, ['德雷克用过的杯', '也许是他舅舅'], 'west') if not f.is_air(x1 + 1, y + 2, z1 - 1) else None; pa.put(f, x1 - .4, y + 1.12, z0 + 2.5, 'coffee_cup'); show(f, K.board('pirate', K.im_pirate(), .95), x0 + .01, y + 1.75, z1 - 1.3, 270, .8, 8); pb.put(f, x0 + .12, y + 2.65, z1 - 1.3, 'sabre', 270); F.rug(f, x0 + 1, z1 - 1, x1 - 1, z1, y, kind='hide'); F.birdcage(f, x0, y + 3, z1 - 1, 'hanging', 0, bird=2)
            f.lectern(x1, y, z1, 'north', '海盗纪要', '本店', ['十六世纪。\n海盗来了。\n敲钟，开炮。\n一位太太往后一坐，\n坐在了炉子上。', '她后来不出门了。\n说自己身上\n有一股烤东西的味道。\n\n全家搬到山里，\n因为她老梦见海盗。', '过了三百年，\n她的玄孙女\n每次跟丈夫吵架，\n都骂那个海盗。\n\n海盗不知道。'])
        elif k == 'alcoba': F.barrels(f, x0, y, z0, 'south', 2, 1); F.straw_mat(f, x1, y, z1 - 1, 'south', 'blue'); show(f, K.big('chart'), x0 + .01, y + 1.7, z1 - 1.2, 270, .8, 6, .8); K.shelf_things(f, x1 + 1.0, y + 1.5, z0 + 1.6, 90, ('glass_bottle', 'honey_bottle', 'cod', 'glass_bottle'), 1.3); F.sack(f, x1 + .45, y, z0 + .5, 'coffee', .8); f.barrel(x0, y, z1, 'up', ['{Slot:4b,id:"minecraft:honey_bottle",count:3}']); light(f, x0, y + 2, z1 - 1, 7)
        elif k == 'corredor': F.bench(f, x0 + 2, y, z0, 'south', 3); F.table(f, x1 - 1, y, z0, 'south', 1, 1); pa.put(f, x1 - .5, y + 1.05, z0 + .5, 'coffee_cup'); people.put(f, x0 + 2.4, y + .5, z0 + .55, 'worker', 5, sit=True, hand=False)
        elif k == 'patio': F.barrels(f, x0 + 1, y, z0, 'south', 2, 1); f.animal(x1 - .5, y, z0 + .6, 'chicken', 30, '{Silent:1b,variant:"minecraft:warm"}')
    A.house(c, 10, 13, 1, 'corredor', 'crema', rng, .55, furnish)


def couple(w):
    """The hut of two cousins who had been told what comes of cousins."""
    c = w.frame(XF - 1, Q, -109, 3); rng = np.random.default_rng(8)
    def furnish(f, r, rn):
        x0, z0, x1, z1, y = r['x0'], r['z0'], r['x1'], r['z1'], r['y'] + 1; k = r['kind']
        if k == 'alcoba':
            F.bed_simple(f, x0, y, z0, 'south', 'white', 'light_blue'); light(f, x1, y + 1, z0 + 2, 9); F.trunk(f, x1, y, z1, 'north'); show(f, K.board('iguana', K.im_iguana(), .95, 'oak'), x1 + .98, y + 1.6, z0 + 2.6, 90, .7, 8); K.sign(f, x1, y + 1, z0 + 3, ['岳母的预言画', '未来的外孙'], 'west') if not f.is_air(x1 + 1, y + 1, z0 + 3) else None; bit(f, x1 + .3, y, z1 - .9, 'brown_wool', (.8, .05, 1.3), 5); F.crucifix(f, x0, y + 2, z0, 'south', .6) if not f.is_air(x0, y + 2, z0 - 1) else None
            b = big('trousers'); sail = K.cloth(['linen', 'white'], .3, 9, .2, ('dirty',), .6, .8)                  # sailcloth, crossed straps, one iron buckle
            for s in (-1, 1): b.quad((s * .02 - (.3 if s < 0 else 0), 1.0, 0), (s * .02 + (.3 if s > 0 else 0), 1.0, 0), (s * .1 + (.24 if s > 0 else -.02), 0, .04), (s * .1 - (.24 if s < 0 else -.02), 0, .04), lambda S_, T, Pp: sail(S_ * .4, T, Pp), px=24)
            for q in ((-.3, .95, .02, .3, .55, .05), (.3, .95, .02, -.3, .55, .05), (-.3, .98, .03, .3, .98, .03)): b.bar(q[:3], q[3:], (.05, .02), 'leather')
            b.bar((-.07, .98, .05), (.07, .98, .05), (.05, .1), lambda al, ac, kk: pb.tone(pb.RAMP['iron'] if 'iron' in pb.RAMP else K.gy.CLOTH['white'], 4 + 0 * al)); show(f, b, x1 + .5, y + .55, z0 + .12, 0, .7, 8, 1., True); sign(f, x1, y + 2, z0, ['母亲亲手缝', '帆布 铁扣', '一年半没解开'], 'south') if not f.is_air(x1, y + 2, z0 - 1) else None; f.click(x1 + .5, y + .5, z0 + .4, 'mac_wil_trousers', .8, 1.2)
        elif k == 'sala':
            F.table(f, x0 + 1, y, z0, 'south', 2, 1); pa.put(f, x0 + 1.2, y + 1.06, z0 + .5, 'plate_setting'); pa.put(f, x0 + 2., y + 1.06, z0 + .5, 'candy_animals_tray', 10); F.chair(f, x0 + 1, y, z0 + 1, 'north', 'stool'); f.set(x0, y, z1 - 1, 'decorated_pot'); light(f, x0 + 1, y + 2, z0 + 1, 9); K.shelf_things(f, x0 + 1.4, y + 1.7, z0, 0, ('bowl', 'clay_ball', 'bread', 'egg'), 1.4); F.wall_lamp(f, x1, y + 1, z1 - 1, 'west', 'oil') if not f.is_air(x1 + 1, y + 1, z1 - 1) else None; bit(f, x0 + 1.2, y, z0 + 2.6, 'orange_wool', (1.4, .04, 1.1), 0); show(f, m_lance(), x1 + .7, y, z1 - .2, 10, 1.)
            f.set(x1, y, z0, 'barrel[facing=up]'); pb.put(f, x1 + .5, y + 1, z0 + .5, 'candlestick'); sign(f, x1 - 1, y + 2, z0, ['行李已打好', '一个月了', '去哪还没定'], 'south'); F.sack(f, x0 + .5, y, z1 - 1.6, 'closed', .8)
        elif k == 'patio': f.animal(x0 + 1.5, y, z0 + 1.2, 'chicken', 200, '{Silent:1b,variant:"minecraft:warm"}')
    A.house(c, 10, 11, 1, 'bahareque', 'barro', rng, .6, furnish)


def cockpit(w):
    """Where the quarrel began: the ring, the scale, the bird that won and the bird that had nothing more to say."""
    cx, cz = 477, -98; c = w.frame(cx, Q, cz)
    for x in range(-8, 9):
        for z in range(-7, 8):
            d = math.hypot(x, z); c.clear(x, 1, z, x, 8, z) if d < 8 else None
            if d < 3.4: c.set(x, 0, z, 'sand' if rnd('ck', x, z) < .8 else 'coarse_dirt')
            elif d < 4.3 and not (z == 4 or x == 4 and abs(z) < 2): c.set(x, 0, z, 'packed_mud'); c.set(x, 1, z, 'bamboo_fence')
            elif 4.6 < d < 6.0 and z < 3 and x < 5: f = 'east' if abs(x) >= abs(z) and x > 0 else 'west' if abs(x) >= abs(z) else 'south' if z > 0 else 'north'; c.set(x, 0, z, 'packed_mud'); c.set(x, 1, z, S('spruce_stairs', facing=f))
            elif 6.0 <= d < 7.0 and z < 2 and x < 5: f = 'east' if abs(x) >= abs(z) and x > 0 else 'west' if abs(x) >= abs(z) else 'south' if z > 0 else 'north'; c.set(x, 1, z, 'spruce_planks'); c.set(x, 2, z, S('spruce_stairs', facing=f))
            elif d < 7.4: c.set(x, 0, z, ('packed_mud', 'coarse_dirt')[rnd('cj', x, z) < .3])
    for i in range(8):
        a = i * TAU / 8 + TAU / 16; x, z = round(math.cos(a) * 7.3), round(math.sin(a) * 6.7); c.fill(x, 1, z, x, 4, z, 'stripped_jungle_log')
    A.roof(c, [(-6, -8, 6, 8), (-8, -6, 8, 6)], 5, 'palma_gris', 1); lit(c, 0, 8, 0, drop=2); light(c, 3, 4, 3, 8); light(c, -4, 4, -3, 7)
    pb.put(c, -.4, 1, -.5, 'rooster_fighting', 60); [item(c, .6 + .5 * rnd('f', i), 1.03, .3 + .9 * rnd('g', i), 'feather', .3, 60 * i, True) for i in range(7)]; bit(c, 1.3, 1, 1.0, 'black_wool', (.42, .18, .26), 30); bit(c, 1.05, 1.02, .85, 'red_wool', (.14, .1, .12), 30)
    pb.put(c, 5.6, 1, 4.5, 'cockpit_scale', 250); people.put(c, -1.6, 1, .9, 'jose_arcadio_young', 250, hand=False); people.put(c, 5.2, 1, .7, 'townsman_b', 75, hat='vueltiao'); people.put(c, -4.4, 1.5, -2.9, 'worker', 300, sit=True, hand=False)
    c.set(6, 1, 6, 'barrel[facing=up]'); item(c, 6.5, 2.05, 6.5, 'gold_nugget', .4, 0, True); sign(c, 4, 1, 6, ['今日战况', '他的鸡赢了', '对方说了一句话', '后果 见山那边'], rot=1); sign(c, -5, 1, 6, ['请勿议论', '鸡主人的家事', '出过人命'], rot=15); w.click(cx + .5, Q + 1, cz + .5, 'mac_wil_cock', 2.4, .9)
    w.sound_spot(cx, Q + 2, cz, 'place.village_morning', 640, 18, .7)


def rest(w):
    """Palms, cactus, a well, a chapel wall with a bell, a donkey asleep on its feet."""
    for x, z, s, l in ((491, -148, .9, 20), (489, -129, 1., 0), (492, -115, .8, 350), (495, -95, .9, 10), (473, -119, .9, 200), (468, -108, .8, 170), (484, -91, .8, 40), (474, -149, .8, 180)): flora.coconut(w, x, w.ground(x, z), z, s, l)
    for x, z in ((470, -128), (468, -115), (472, -106), (485, -149), (469, -146), (466, -100), (489, -94)):
        G = w.ground(x, z); w.name(x, G, z) in ('sand', 'coarse_dirt', 'packed_mud', 'smooth_sandstone', 'grass_block', 'stone') and w.is_air(x, G + 1, z) and (w.set(x, G, z, 'sand'), w.fill(x, G + 1, z, x, G + 1 + int(3 * rnd('ca', x)), z, 'cactus'))
    A.well(w.frame(482, Q, -115, 0), 'brick')
    # the alarm bell the whole story hangs on
    c = w.frame(490, Q, -128); c.fill(-1, 1, -1, 1, 3, 1, 'white_terracotta'); c.fill(-1, 1, -1, 1, 1, 1, 'light_blue_terracotta'); c.fill(-1, 4, -1, 1, 4, 1, S('brick_slab')); c.fill(0, 4, 0, 0, 4, 0, 'white_terracotta')
    for x in (-1, 1): c.set(x, 4, 0, 'white_terracotta'); c.set(x, 5, 0, 'white_terracotta')
    c.fill(-1, 6, 0, 1, 6, 0, 'white_terracotta'); c.set(0, 5, 0, S('bell', attachment='ceiling')); c.set(0, 4, 0, 'white_terracotta'); c.set(0, 7, 0, 'brick_slab'); c.set(-1, 7, 0, 'brick_slab'); c.set(1, 7, 0, 'brick_slab'); sign(c, 0, 2, 2, ['警钟', '海盗来了才敲', '十六世纪敲过', '没停好'], 'south'); w.click(490.5, Q + 5, -127.5, 'mac_wil_alarm', 1.4, 1.4)
    w.animal(489.5, Q + 1, -118.6, 'donkey', 285, '{Silent:1b,Tame:1b}'); w.animal(494.5, Q + 1, -128.5, 'cat', 260, '{variant:"minecraft:red",Sitting:1b,Silent:1b}')
    for p, q in (((486.5, Q + 4.6, -103), (489, Q + 4.4, -103)),): None
    A.fence(w, [(466, -94), (466, -104), (468, -112)], 'estacas')
    sign(w, 490, Q + 1, -94, ['里奥阿查', '人口 都在午睡', '前往马孔多', '请先等三百年'], rot=0); w.mark('riohacha_gate', 491.5, Q + 1.02, -97.5, yaw=165, pitch=2); w.mark('riohacha', 506.5, Q + 1.02, -124.5, yaw=96, pitch=-3, title='里奥阿查', line='开头之前。海盗来过，炉子还热着。')
    pb.put(w, 473.2, Q + 1, -115.5, 'sheets_line', 80); [A.lamp(w.frame(493, Q, z, 3), 'aceite', 3) for z in (-141, -117)]; w.set_biome(464, -152, 511, -88, 'macondo:founding')
    b = lambda x, z: w.name(x, w.ground(x, z), z) in ('grass_block', 'coarse_dirt', 'sand')
    r = w.rng
    for _ in range(260):
        x, z = int(r.integers(462, 494)), int(r.integers(-152, -90)); G = w.ground(x, z)
        if b(x, z) and not (469 <= x <= 488 and -147 <= z <= -103) and math.hypot(x - 477, z + 98) > 8.5 and w.is_air(x, G + 1, z) and w.is_air(x, G + 2, z): w.set(x, G + 1, z, ('short_dry_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass')[int(r.integers(4))])
    w.clear(490, Q + 1, -99, 493, Q + 2, -97)
    flora.mountain_forest(w, (440, -182, 480, -72), .5, mask=slope_mask(w))
    w.set_biome(464, -152, 511, -88, 'macondo:founding')


def graves(w):
    """A few white crosses; one tenant is out."""
    for i, (x, z, l) in enumerate(((469, -126, ['胡安', '等船等死的']), (469, -123, ['胡安的母亲', '等胡安']), (469, -120, ['无名水手', '会游泳']), (469, -112, ['普鲁邓希奥', '本人不在', '外出找水', '勿等']))):
        g = w.ground(x, z); [w.set(x, g + 1, z, 'quartz_pillar'), w.set(x, g + 2, z, 'birch_fence'), w.set(x, g + 3, z, 'birch_fence')]; [bit(w, x + .5, g + 2.35, z + .5, 'smooth_quartz', (.16, .2, 1.1), 0, 0, 1.2)]; w.set(x, g + 2, z, 'air'); w.set(x, g + 3, z, 'air'); bit(w, x + .5, g + 2, z + .5, 'smooth_quartz', (.17, 1.0, .17), 0, 0, 1.2)
        for d in (1, 2): w.set(x + d, g, z, 'coarse_dirt') if i != 3 else w.set(x + d, g, z, 'air' if w.name(x + d, g - 1, z) != 'air' else 'coarse_dirt')
        sign(w, x + 1, g + 1, z - 1, l, rot=12); (i < 3) and w.is_air(x + 1, g + 1, z) and w.set(x + 1, g + 1, z, 'dead_bush')
    w.click(471.0, w.ground(470, -112) + .6, -111.5, 'mac_wil_grave', 1.6, .8)


def slope_mask(w):
    m = np.zeros((1024, 1024), bool); zz, xx = np.mgrid[-512:512, -512:512]; m[(xx > 440) & (xx < 463) & (zz > -182) & (zz < -72)] = True; return m & (w.height > 72)


def build(w):
    terrain(w); P = descent(w); quay(w); merchant(w); tavern(w); couple(w); cockpit(w); rest(w); graves(w); K.tidy(w, (440, 60, -186, 500, 150, -70)); return P
