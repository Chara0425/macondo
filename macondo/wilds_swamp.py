"""The great swamp: a plank path, the hut of the people who carry the mail, a raft with a lantern, and far out somebody combing her hair."""
import math

import numpy as np

from . import arch as A, flora, furn as F, people, props_a as pa, props_b as pb, wilds_kit as K, zone_gypsies as gy
from .blocks import S
from .wilds_kit import TAU, big, show, sign, item, bit, light, lit, rnd
from .world import X0, Z0, SEA

WALK = [(-3, 303), (-7, 307), (-16, 310), (-26, 311), (-30, 314)]
HUT = (-34, 64, 324)
RAFT = (-62, 315)
BOX = (-80, 302, 16, 396)


def folk():
    """Skins of other zones under their own names, and the novices of Neerlandia: the nun of the library in white."""
    from PIL import Image
    from . import rp
    for suf in ('', '_slim'):
        d = rp.NS + '/textures/entity/people/'; im = np.array(Image.open(d + 'nun' + suf + '.png').convert('RGBA')).astype(float); v = im[..., :3].max(-1); m = (im[..., 3] > 0) & (v < 105); im[m, :3] = np.array([214, 216, 222]) + (v[m, None] - 45) * .55; Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(d + 'wil_novice' + suf + '.png')
    people.PEOPLE['wil_novice'] = {**people.PEOPLE['nun'], 'zh': '见习修女'}
    for new, old in (('rail_mail', 'townsman_a'), ('gypsy_man_b', 'gypsy_man'), ('gypsy_woman_b', 'gypsy_woman'), ('west_dentist', 'townsman_a'), ('west_veteran', 'townsman_b'), ('west_gerineldo', 'townsman_b')):
        people.PEOPLE.setdefault(new, {**people.PEOPLE[old], 'hat': None, 'hand': None})


def start(w):
    """Where the boardwalk of the south bank ends (-3, 300), the older planks begin, half a block lower."""
    for x in (-4, -3, -2): w.set(x, 64, 301, 'spruce_slab'); w.set(x, 63, 301, 'spruce_planks'); w.set(x, 63, 302, S('oak_slab', type='top')); w.clear(x, 65, 301, x, 68, 301); w.clear(x, 64, 302, x, 68, 302)
    x, z = 1, 303; g = w.ground(x, z); w.fill(x, g + 1, z, x, 64, z, 'spruce_fence'); sign(w, x, 65, z, ['大泽区', '往前两天', '有村子 有信'], rot=6); sign(w, x, 64, z - 1, ['找北方文明的', '走错了', '找儿子的', '走对了'], 'north'); w.sign(x - 1, 64, z, ['租船 一只鸡', '还船 退一只蛋'], 'west', wood='spruce')


def walk(w):
    """Half-block planks on stakes, a few missing, a few new."""
    P = K.path(w, WALK, [0] * len(WALK), smooth=2.5); r = w.rng; done = set()
    for i, (x, z, _) in enumerate(P):
        a, b = P[max(i - 3, 0)], P[min(i + 3, len(P) - 1)]; t = np.array([b[0] - a[0], b[1] - a[1]]); t /= np.linalg.norm(t); n = (-t[1], t[0])
        for d in (-.8, -.3, .3, .8):
            X, Z = int(math.floor(x + n[0] * d + .5)), int(math.floor(z + n[1] * d + .5))
            if (X, Z) in done: continue
            done.add((X, Z)); g = w.ground(X, Z)
            if g > SEA: w.set(X, g, Z, 'packed_mud'); continue
            w.set(X, SEA + 1, Z, S(('spruce_slab', 'oak_slab', 'spruce_slab', 'mangrove_slab' if rnd('mg', X, Z) < .3 else 'jungle_slab')[int(rnd('wk', X, Z) * 4)], type='bottom')); w.clear(X, SEA + 2, Z, X, SEA + 5, Z)
        if i % 9 == 4:
            for s in (-1, 1):
                X, Z = int(math.floor(x + n[0] * s * 1.9 + .5)), int(math.floor(z + n[1] * s * 1.9 + .5)); g = w.ground(X, Z)
                if (X, Z) not in done and g <= SEA: w.fill(X, g + 1, Z, X, SEA, Z, S('spruce_fence', waterlogged=True)); w.set(X, SEA + 1, Z, 'spruce_fence'); s > 0 and i % 27 == 4 and (w.set(X, SEA + 2, Z, 'spruce_fence'), w.set(X, SEA + 3, Z, 'lantern'))
    return P, done


def hut(w):
    """Mail hut on piles: sorting room, bunk, porch, everything that has waited two days or eleven years."""
    x0, y0, z0 = HUT; c = w.frame(x0, y0, z0); r = w.rng
    for x in range(-7, 8):
        for z in range(-7, 8):
            if abs(x) == 7 and z not in range(-2, 7): continue
            if z < -5 and not 1 <= x <= 6: continue
            c.set(x, 0, z, S(('spruce_planks', 'spruce_planks', 'oak_planks')[int(rnd('hp', x, z // 3) * 3)])); c.clear(x, 1, z, x, 9, z)
    for x in (-7, -3, 1, 5, 7):
        for z in (-5, -1, 3, 7):
            if c.name(x, 0, z).endswith('planks'):
                g = c.ground(x, z); c.fill(x, g + 1, z, x, -1, z, 'spruce_log'); c.set(x, 0, z, S('stripped_spruce_wood'))
    for s in range(3): None
    for x in (3, 4, 5): c.set(x, 0, -8, S('spruce_stairs', facing='south')); c.set(x, -1, -9, S('spruce_slab', type='bottom')); c.clear(x, 1, -8, x, 3, -8); c.clear(x, 0, -9, x, 3, -9)
    # walls: cane, corner posts, openings
    A.wall(c, -6, 3, 6, 3, 1, 4, 'bahareque', 'barro', .4, 's', posts=4); A.wall(c, -6, -5, 6, -5, 1, 4, 'bahareque', 'barro', .5, 'n', posts=4); A.wall(c, -6, -5, -6, 3, 1, 4, 'clapboard', 'gris', .6, 'w'); A.wall(c, 6, -5, 6, 3, 1, 4, 'clapboard', 'gris', .6, 'e')
    c.clear(-5, 1, -4, 5, 4, 2); A.wall(c, 1, -4, 1, 2, 1, 4, 'clapboard', 'celeste', .5, 'w')
    A.door(A.face(c, -2, 1, 3, 's'), 1, 3, 'celeste', 'lattice', None, False, True); A.door(A.face(c, 4, 1, -5, 'n'), 1, 3, 'celeste', 'lattice', None, False, True); c.clear(1, 1, 0, 1, 2, 0); c.door(1, 1, 0, 'east', 'spruce', open=True)
    A.window_shutters(A.face(c, 3, 2, 3, 's'), 2, 2, 'celeste', True); A.window_shutters(A.face(c, -5, 2, 3, 's'), 2, 2, 'celeste', 'half'); A.window_shutters(A.face(c, -6, 2, -1, 'w'), 2, 2, 'celeste', True); A.window_shutters(A.face(c, 6, 2, 0, 'e'), 2, 2, 'celeste', True)
    A.roof(c, [(-8, -7, 8, 5)], 5, 'palma_gris', .5); 
    for x in range(-5, 6, 3): c.fill(x, 5, -4, x, 5, 2, S('stripped_spruce_log', axis='z'))
    # porch and landing stage
    for x in range(-7, 8):
        if x not in (-1, 0, 1): c.set(x, 1, 7, 'spruce_fence')
    for z in range(-2, 7): c.set(7, 1, z, 'spruce_fence'); c.set(-7, 1, z, 'spruce_fence')
    for z in range(8, 12):
        for x in (-1, 0, 1): c.set(x, -1, z, S('spruce_slab', type='top' if z == 8 else 'bottom'))
    c.set(-1, 0, 8, S('spruce_stairs', facing='north')); c.set(0, 0, 8, S('spruce_stairs', facing='north')); c.set(1, 0, 8, S('spruce_stairs', facing='north'))
    for x in (-2, 2): c.fill(x, c.ground(x, 11) + 1, 11, x, 0, 11, 'spruce_log'); c.set(x, 1, 11, 'spruce_fence')
    c.set(2, 2, 11, 'lantern'); w.entity(x0 - 2.0, 62.6, z0 + 13.2, '{id:"minecraft:mangrove_boat"}', 200); w.entity(x0 + 3.8, 62.6, z0 + 11.6, '{id:"minecraft:mangrove_chest_boat",Items:[{Slot:0b,id:"minecraft:paper",count:64},{Slot:4b,id:"minecraft:paper",count:41},{Slot:9b,id:"minecraft:honey_bottle",count:1}]}', 150)
    # sorting room, x -5..0
    F.rug(c, -3, -2, -1, 0, 1, 'wayuu'); F.shelf_row(c, -3, 1, -4, 'south', 5, 3, 'spruce', ('paper', 'paper', 'map', 'writable_book', 'paper', 'feather'), .95); F.table(c, -3, 1, -1, 'south', 3, 1, 'spruce', 'trestle')
    for i in range(16): item(c, -3.9 + 2.9 * rnd('lx', i), 2.06 + .012 * i, -.75 + .5 * rnd('lz', i), 'paper', .36, 360 * rnd('ly', i), True)
    pb.put(c, -1.3, 2.06, -.45, 'candlestick'); light(c, -2, 2, -1, 11); people.put(c, -2.5, 1, -1.6, 'rail_mail', 0, hat='straw'); [F.sack(c, -5 + .5 + .8 * (i % 2), 1, .4 + .75 * i, 'closed' if i else 'flour', .9, 30 * i) for i in range(3)]
    for i in range(7): None
    b = big('mailmap'); im = pb.canvas(96, 64, 'e4d7b4', 255); K.frame_(im, 'oak', 2); yy, xx = np.mgrid[0:64, 0:96]; im[(yy > 26 + 4 * np.sin(xx / 7)) & (yy < 60) & (xx > 3) & (xx < 92)] = pb.rgba('9db3a0'); pb.latin(im, 6, 13, 'MACONDO', '5a2018', 'game', 1); pb.latin(im, 89, 57, 'PUEBLO', '5a2018', 'game', 1, at='r'); pb.latin(im, 10, 47, 'SIRENAS', 'a82429', 'game', 1); K.es.picture('gyp_w_mailmap', '马孔多 村子 美人鱼')
    for i in range(18): t = i / 17; X, Y = 20 + 46 * t, 18 + 28 * t + 4 * math.sin(t * 9); pb.disc(im, X, Y, .8, .8, 'a82429')
    b.quad((0, .5, -.75), (0, .5, .75), (0, -.5, .75), (0, -.5, -.75), K.pic(im), px=64, grow=0); show(c, b, .97, 2.7, -2.0, 0, .7, 10); sign(c, 0, 2, 2, ['邮差大泽区线', '每月一封', '去年的也算'], 'north'); sign(c, 0, 3, 1, ['查无此人', '共三十一封', '都姓布恩迪亚'], 'west')
    c.lectern(-5, 1, -3, 'east', '邮路日志', '邮差', ['第一天\n水。\n\n第二天\n水。\n\n第三天\n一个女人问路。\n她说在找儿子。', '她没找到儿子，\n找到了我们。\n\n这条路就是\n这样开通的。', '注意：\n过了第三棵死树\n别回头。\n她们唱得很好。\n信会湿。'])
    lit(c, -2, 4, 1, drop=0); F.birdcage(c, -5, 4, 2, 'hanging', 0, bird=2)
    # bunk room, x 2..5
    F.bed_simple(c, 2, 1, -4, 'south', 'white', 'green'); F.hearth(c, 4, 1, 2, 'north'); c.set(2, 1, 2, 'barrel[facing=up]'); pa.put(c, 2.5, 2, 2.5, 'coffee_pot', 200); F.tool_rack(c, 5, 2, -2, 'west', 2, ('fishing_rod', 'shears', 'iron_axe')); light(c, 3, 3, 0, 9); light(c, 4, 2, 1, 9); pa.put(c, 5.4, 3.9, 1.5, 'fish_string', 90, on='ceiling', scale=.6); w.emit(x0 + 4.8, y0 + 2.6, z0 + 2.4, 'smoke', (.2, .1, .1), .003, 1, 12, 16)
    item(c, 3.4, 1.04, -2.4, 'leather_boots', .55, 100, True); sign(c, 5, 2, -4, ['下铺出租', '蚊子已入住'], 'south' if c.name(5, 2, -5) != 'air' else None)
    F.rug(c, 3, -2, 4, 0, 1, 'wayuu'); K.shelf_things(c, 2.0, 2.7, -2.6, 270, ('honey_bottle', 'book', 'glass_bottle', 'spyglass'), 1.3); show(c, K.board('swampchart', K.im_chart(), 1.1, 'oak'), 2.01, 2.5, -.9 + 1.9, 270, .6, 8)
    A.rope(c, (2.06, 3.7, -3.4), (2.06, 3.6, -1.2), .12, 'white_wool', .02); [item(c, 2.1, 3.36 - .05 * (i % 2), -3.1 + .42 * i, 'paper', .3, 270) for i in range(5)]; c.prop(5.86, 2.9, .9, 'hat_straw', .5, 90, 80); bit(c, 5.85, 1.75, .1, 'blue_wool', (.5, .95, .08), 90)
    # porch life
    F.rocking_chair(c, -5, 1, 5, 'south', 15); pb.put(c, 4.5, 1, 5.5, 'hammock_white', 0); [A.slat(c, (X, 1, 5.5), (X, 2.6, 5.5), 'stripped_spruce_log', .12, .12) for X in (3.0, 6.0)]
    pa.put(c, -3.4, 1, 5.6, 'telescope', 8, .7); pb.put(c, -6.3, 1, 4.6, 'umbrella_closed', 30); F.barrels(c, 2, 1, 4, 'south', 2, 1); c.animal(1.5, 1, 6.2, 'cat', 20, '{variant:"minecraft:calico",Sitting:1b,Silent:1b}'); sign(c, -2, 1, 6, ['看南边', '请装作没看见', '她们害羞'], rot=8)
    c.set(-7, 2, 7, 'lantern'); c.set(7, 2, 7, 'lantern'); c.click(-3.4, 1, 5.6, 'mac_wil_mermaid', .9, 1.4); c.click(-2.5, 2, -.5, 'mac_wil_letters', 2.6, .5); w.sound_spot(x0, y0, z0, 'place.swamp_frogs', 720, 60, 2.2)


def mermaid(kind):
    """kind: 'comb' sits with her back to us, 'swim' shows head and shoulders, 'tail' only the tail."""
    b = big('mermaid_' + kind); sc = K.gy.CLOTH['teal']; skin = np.array([pb.rgba(q) for q in ('9a6446', 'b57a57', 'cf956f', 'e0ab84', 'ecc09c')]); hr = np.array([pb.rgba(q) for q in ('160d0a', '23140e', '331e14', '4a2c1c', '6a4229')])
    sk = lambda al, ac, k: skin[np.clip(2.4 + (k == 0) - (k == 1) + 0 * al, 0, 4).astype(int)]; ha = lambda al, ac, k: hr[np.clip(np.rint(1.8 + 1.3 * np.sin(ac * 19 + al * 3) + .5 * (k == 0)), 0, 4).astype(int)]
    fish = lambda al, ac, k: pb.tone(sc, 3.2 + 1.5 * (((al * 14).astype(int) + (ac * 5).astype(int)) % 2) - .8 * (k == 1) + .6 * (k == 0))
    def tail(P, r0):
        for i, (p, q) in enumerate(zip(P, P[1:])): t = 1 - .78 * (i + .5) / (len(P) - 1); b.bar(p, q, (r0 * t, r0 * .85 * t), fish, 2)
        e = np.array(P[-1]); d = e - np.array(P[-2]); d /= np.linalg.norm(d); fin = lambda s, t, Pp: np.where((np.abs(s - .5) < .5 - .32 * (1 - t))[..., None], pb.tone(sc, 4.2 + 1.6 * np.sin(s * 40) * .5 + t), np.uint8(0))
        for sd in (-1, 1): o = e + d * .55 + np.array([0, 0, sd * .42]); b.quad(e + [0, .02, -.05], e + [0, .02, .05], o + [0, .05, .2], o - [0, .05, .2], fin, 3, px=24, grow=0)
    if kind == 'comb':
        tail([(0, .32, 0), (.35, .30, .02), (.75, .12, .08), (1.15, -.15, .1), (1.5, -.28, 0), (1.85, -.1, -.1), (2.1, .2, -.15)], .42); b.bar((0, .22, 0), (0, .62, 0), (.34, .24), sk); b.bar((0, .6, 0), (0, .92, 0), (.4, .2), sk); b.bar((0, 1.0, 0), (0, 1.26, 0), (.23, .23), sk)
        b.bar((-.1, 1.32, 0), (-.13, .22, 0), (.36, .1), ha, 0, up=(0, 0, 1)); b.bar((0, 1.3, .02), (0, 1.02, .02), (.29, .27), ha) ; b.bar((.12, .98, .14), (.14, .45, .1), (.1, .12), ha); b.bar((.12, .98, -.14), (.14, .45, -.1), (.1, .12), ha)
        b.bar((0, .88, .22), (.1, .72, .42), .09, sk); b.bar((.1, .72, .42), (.02, 1.12, .24), .08, sk); b.bar((0, .88, -.22), (.12, .5, -.3), .09, sk); b.bar((-.02, 1.12, .28), (-.1, 1.0, .2), (.05, .14), 'gold', 6)
    elif kind == 'swim':
        b.bar((0, -.3, 0), (0, .25, 0), (.4, .2), sk); b.bar((0, .33, 0), (0, .59, 0), (.23, .23), sk); b.bar((0, .63, .02), (0, .33, .02), (.29, .27), ha); b.bar((-.1, .62, 0), (-.16, -.2, 0), (.38, .12), ha, 0, up=(0, 0, 1)); b.bar((.12, .3, .13), (.14, -.2, .12), (.1, .13), ha); b.bar((.12, .3, -.13), (.14, -.2, -.12), (.1, .13), ha)
        b.bar((0, .2, .2), (.2, .0, .5), .09, sk); b.bar((0, .2, -.2), (.1, .5, -.5), .09, sk); b.bar((.1, .5, -.5), (.16, .8, -.52), .08, sk)
    else: tail([(-.5, -.5, 0), (-.2, .0, 0), (.0, .45, .02), (.05, .85, .04), (-.05, 1.2, .05)], .5)
    ring = lambda s, t, P: np.where((np.abs(np.mod(np.hypot(P[..., 0], P[..., 2]) * 1.5, 1) - .5) < .1)[..., None] & (np.hypot(P[..., 0], P[..., 2]) < 1.9)[..., None], np.array([220, 236, 226, 90], np.uint8), np.uint8(0))
    if kind != 'comb': b.quad((-2, 0, -2), (2, 0, -2), (2, 0, 2), (-2, 0, 2), ring, px=12, grow=0)
    return b


def far_out(w):
    """What the look-out sees."""
    x, z = -26, 368; w.fill(x - 3, 62, z, x + 2, 62, z, S('dark_oak_log', axis='x')); w.set(x - 4, 62, z, S('dark_oak_log', axis='x')); w.set(x - 3, 63, z, 'moss_carpet'); w.set(x + 1, 63, z, 'dark_oak_fence'); w.set(x - 4, 63, z, 'dark_oak_wood')
    show(w, mermaid('comb'), x - .6, 62.98, z + .5, 60, 3., 0, 1.25); show(w, mermaid('swim'), -41, 62.95, 361.5, 250, 3., 0, 1.25); show(w, mermaid('tail'), -15.5, 62.95, 360, 20, 3., 0, 1.3)
    for X, Z in ((-26, 368), (-41, 361), (-15, 360)): w.emit(X, 63.1, Z, 'splash', (.8, .02, .8), 0, 1, 14, 70)
    w.entity(-30, 63.2, 364, '{id:"minecraft:interaction",width:7f,height:3f,response:1b,Tags:["mac_click","mac_wil_mermaid"]}')


def raft(w):
    """Gypsies on the move: logs, a tent, a lantern, somebody asleep who will arrive in March."""
    x0, z0 = RAFT; c = w.frame(x0, 62, z0)
    for x in range(-4, 5):
        for z in range(-3, 4): c.set(x, 0, z, S('stripped_jungle_log' if z % 2 else 'jungle_log', axis='x')) if not (abs(x) == 4 and z % 2 == 0) else None; c.clear(x, 1, z, x, 6, z)
    for x in (-3, 3): None
    K.ridge_tent(c, -1.0, 1, .5, 'raft', ['purple', 'mustard', 'plum', 'coral'], 270, 4.2, 1.9, 2.6, 3); c.fill(3, 1, -2, 3, 5, -2, 'jungle_fence'); c.set(3, 6, -2, 'jungle_fence'); c.set(2, 5, -2, 'jungle_fence'); c.set(2, 4, -2, S('lantern', hanging=True)); K.light(c, 1, 2, 0, 8)
    people.put(c, 3.4, 1, 1.0, 'gypsy_woman_b', 300); c.set(2, 1, 2, 'barrel[facing=up]'); pa.put(c, 2.5, 2, 2.5, 'water_pipe', 20, .5); pa.put(c, 3.4, 1, 2.8, 'suitcase_gypsy', 300); F.straw_mat(c, -2, 1, 0, 'east', 'purple'); pa.put(c, .4, 1, -1.2, 'magnet_ingots', 30, .5); pa.put(c, .8, 1.02, 1.6, 'parchments', 70)
    sign(c, 4, 1, -1, ['去下一个三月', '不载铁器'], rot=12); A.slat(w, (x0 + 5, 63.2, z0 + 3.4), (x0 + 7.5, 59.6, z0 + 5), 'stripped_bamboo_block', .09, .09); c.click(3.4, 1, 1, 'mac_wil_raft', .9, 1.8); c.set(-3, 1, 2, 'potted_fern')
    w.emit(x0, 63.1, z0, 'firefly', (5, 1.5, 5), .01, 1, 16, 40)


def growth(w):
    """Open water with drowned trees, reeds at the rims, birds, mist: planted here so that nothing else closes the view."""
    P, deck = walk(w); zz, xx = np.mgrid[-512:512, -512:512]; m = (xx >= BOX[0]) & (xx <= BOX[2]) & (zz >= BOX[1]) & (zz <= BOX[3]); keep = np.zeros(m.shape, bool)
    for x, z, _ in P[::2]: keep |= np.hypot(xx - x, zz - z) < 3.6
    keep |= (np.abs(xx - HUT[0]) < 11) & (np.abs(zz - HUT[2] - 1) < 13); keep |= np.hypot(xx - RAFT[0], zz - RAFT[1]) < 9
    a = np.arctan2(xx - HUT[0], zz - 324.); keep |= (np.abs(a) < .62) & (zz > 328) & (zz < 384); keep |= (np.abs((xx - HUT[0]) * (RAFT[1] - 330) - (zz - 330) * (RAFT[0] - HUT[0])) / 32. < 5) & (xx > RAFT[0]) & (xx < HUT[0]) & (zz > 306) & (zz < 336)
    keep |= np.abs((zz - 303) * -30. - (xx + 4) * 21) / 36.6 < 5.5 - .08 * (xx + 4)       # first look at the hut
    hut(w); far_out(w); raft(w); r = np.random.default_rng(62)
    for x, z, s in ((-20, 337, .8), (-50, 344, .95), (-52, 330, .7), (-10, 331, .9), (-14, 319, .65), (-47, 309, .8), (-7, 350, .75), (-60, 356, .9), (5, 312, .7)):
        g = w.ground(x, z)
        if g < SEA: flora.dead_tree(w, x, g, z, s, True, rng=r)
        top = w.top(x, z)
        if w.is_air(x, top + 1, z): [lambda: pb.put(w, x + .5, top + 1, z + .5, 'heron_white', 40 * x), lambda: w.animal(x + .5, top + 1, z + .5, 'parrot', 30 * x, '{Variant:%d,Silent:1b}' % (abs(x) % 5)), lambda: pb.put(w, x + .5, top + 1, z + .5, 'heron_white', 200)][abs(x) % 3]()
    for x, z, k in ((-10, 312, 'heron_pink'), (-22, 306, 'heron_white'), (-15, 304, 'heron_pink'), (-46, 320, 'heron_white')): pb.put(w, x + .5, max(w.ground(x, z) + 1, 62.55), z + .5, k, 50 * abs(x))
    for x, z in ((-24, 338), (-46, 331), (-54, 321)): w.fill(x, w.ground(x, z) + 1, z, x, 62, z, S('spruce_fence', waterlogged=True)); w.fill(x, 63, z, x, 64, z, 'spruce_fence'); bit(w, x + .7, 64.4, z + .5, 'red_wool', (.5, .3, .03), 20, 0, 1.2); x == -46 and w.set(x, 65, z, 'lantern')
    m &= w.height <= SEA + 3; flora.swamp_growth(w, None, .75, keep=keep, mask=m, trees=.8, rng=r); K.claim_water(w, BOX)
    ok = lambda x, z: w.name(x, 62, z) == 'water' and w.is_air(x, 63, z)
    for _ in range(420):
        x, z = int(r.integers(-60, 8)), int(r.integers(302, 380))
        if ok(x, z) and A.noise(x * 1., 0., z * 1., 6., 77) > .66 and (x, z) not in deck: w.set(x, 63, z, 'lily_pad')
    for x, z in ((-14, 306), (-34, 342), (-50, 312), (-20, 352)): w.emit(x, 63.4, z, 'white_smoke', (9, .2, 9), .002, 1, 7, 80); w.emit(x, 64, z, 'firefly', (8, 1.2, 8), .01, 1, 26, 40)
    pb.put(w, -12.5, 62.62, 306.5, 'crocodile', 250); w.mark('swamp', -2.5, 65.02, 300.5, yaw=54, pitch=6, title='大泽区', line='往前两天，有一个每月来信的村子。先过这片水。')
    w.mark('mail_hut', HUT[0] + .5, 65.02, HUT[2] + 5.5, yaw=2, pitch=4)


def build(w): folk(); growth(w); start(w); K.tidy(w, (BOX[0], 60, BOX[1], BOX[2], 90, BOX[3]))
