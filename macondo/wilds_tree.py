"""Neerlandia: one tree, and under it the peace.  Later there will be a town round it; so far there is a table."""
import math

import numpy as np

from . import arch as A, flora, furn as F, people, props_a as pa, props_b as pb, wilds_kit as K, zone_gypsies as gy
from .blocks import S
from .wilds_kit import TAU, big, show, sign, item, bit, light, lit, rnd
from .world import X0, Z0, SEA

TX, TZ, G = 190, 224, 67
FINS = [math.radians(a) for a in (70, 110, 150, 190, 230, 270, 310, 350, 30)]
BARK = {'acacia_wood': 5, 'pale_oak_wood': 3}
LEAF = ({flora.DARK: 2, flora.MANGROVE: 2}, {flora.JUNGLE: 2, flora.OAK: 2}, {flora.ACACIA: 2, flora.AZALEA: 1})


def giant(w):
    """The ceiba, 54 high: hollow trunk with a ladder, walls of root as tall as houses, a crown one could lose a village under."""
    r = np.random.default_rng(1902); p = flora.Plant(r, 42, 66, 8); H = 54
    ax = lambda t: (1.6 * math.sin(t * 2.2), -1.1 * math.sin(t * 2.6))
    p.limb([(ax(t)[0] * (t > .1), t * 42, ax(t)[1] * (t > .1)) for t in np.linspace(0, 1, 12)], 4.7, 2.3, BARK)
    for k, a in enumerate(FINS):                                              # buttresses
        l = (14.5, 13, 15.5, 14, 13.5, 16, 14, 15, 13)[k] + r.uniform(-.5, .8); top = r.uniform(15, 21); bend = r.uniform(-.16, .16); last = None
        for d in np.arange(3.6, l + 5, .3):
            b = a + bend * ((d - 3.6) / l) ** 1.7; hh = top * max(0, 1 - (d - 3.4) / l) ** 1.75 + (.9 if d < l + 1 else 0); q = (int(round(d * math.cos(b))), int(round(d * math.sin(b)))); cells = [q] + ([(q[0], last[1])] if last and q[0] != last[0] and q[1] != last[1] else [])
            if d < 7: n = (-math.sin(b), math.cos(b)); cells += [(int(round(q[0] + n[0] * .8)), int(round(q[1] + n[1] * .8)))]
            for cx, cz in cells:
                for y in range(-4, int(round(hh)) + 1): p.set(cx, y, cz, S('acacia_wood' if A.noise(cx * 1., y * .5, cz * 1., 4., 3) < .62 else 'pale_oak_wood', axis='y'), 1)
            last = q
    ends = []
    for h0, n, l0, up in ((.56, 6, 24, 5), (.66, 6, 25, 7), (.76, 7, 18, 9), (.84, 5, 10, 9)):
        for a in flora._fan(r, n, .2):
            h = H * h0 + r.uniform(-1.5, 1.5); l = l0 * r.uniform(.86, 1.12); u = up * r.uniform(.8, 1.2); c, s = math.cos(a), math.sin(a); g = a + r.uniform(-.25, .25); o = ax(min(1, h / 42)); m = (o[0] + l * .5 * c, h + u * .3, o[1] + l * .5 * s); e = (l * math.cos(g), h + u, l * math.sin(g))
            p.limb([(o[0], h - 2, o[1]), ((o[0] * 3 + m[0]) / 4, h - .4, (o[1] * 3 + m[2]) / 4), m, e], 1.6, .55, BARK); ends.append((e, 5.6))
            for j in (-1, 1, 1.9, -1.9):
                b = g + j * r.uniform(.3, .48); q = l * r.uniform(.62, 1); t = (q * math.cos(b), h + u * r.uniform(.8, 1.25), q * math.sin(b)); p.limb([m, t], .82, .5, BARK); ends.append((t, 4.3))
    o = ax(1); p.limb([(o[0], 41, o[1]), (o[0], 50, o[1])], 1.6, .5, BARK); ends.append(((o[0], 51, o[1]), 6))
    for (cx, cy, cz), q in ends:
        q *= r.uniform(.9, 1.15); p.blob(cx, cy + .7, cz, q, q * .42, None, LEAF, .36, .07, .45, .4)
        for _ in range(2): g = r.uniform(0, 6.3); p.blob(cx + q * math.cos(g), cy + r.uniform(-.4, .9), cz + q * math.sin(g), q * .5, q * .28, None, LEAF, .35, .09, .5)
    p.epiphytes(.1, 16); p.vines(.012, 5, 18, 9); p.vines(.012, 3, 9, 14, 'wood'); p.hang(('pale_hanging_moss[tip=false]', 'pale_hanging_moss[tip=true]'), .018, flora._wood, 5, 20); p.put(w, TX, G, TZ)


def inside(w):
    """The hollow: a post office for one letter, a ladder, and high up a chair with a view."""
    c = w.frame(TX, G, TZ)
    for x in range(-3, 4):
        for z in range(-3, 4):
            if math.hypot(x, z) < 3.3: c.clear(x, 1, z, x, 4, z); c.set(x, 0, z, 'rooted_dirt' if rnd('h', x, z) < .5 else 'packed_mud')
    for z in range(3, 7): c.clear(-1 if z > 4 else 0, 1, z, 0, 3 if z < 5 else 4, z); c.set(0, 0, z, 'packed_mud')
    for y in range(1, 34):                                                    # shaft with ladder, wood all round
        for x in range(-1, 2):
            for z in range(-3, 1): (y > 4) and not (x == 0 and z == -1) and c.is_air(x, y, z) and c.set(x, y, z, 'acacia_wood')
        c.set(0, y, -1, 'air'); c.is_air(0, y, -2) and c.set(0, y, -2, 'acacia_wood'); c.set(0, y, -1, S('ladder', facing='south'))
    for x in (-1, 0, 1): y = 4; c.set(x, 5, 0, 'acacia_wood') if x else None
    # look-out in the crown: west side, over the plain to the town
    t = 34
    for x in range(-9, 0):
        for z in range(-3, 3):
            if x > -3 and abs(z + 1) > 1: continue
            c.clear(x, t, z, x, t + 3, z); c.set(x, t - 1, z, S(('spruce_planks', 'oak_planks', 'spruce_planks')[int(rnd('pl', x, z) * 3)]))
    c.clear(0, t, -1, 0, t + 2, -1); c.set(0, t - 1, -1, S('ladder', facing='south')); c.set(0, t, -2, 'acacia_wood'); c.set(0, t, -1, 'air')
    for x in range(-9, -2):
        for z in (-3, 2): c.set(x, t, z, 'spruce_fence')
    for z in range(-3, 3): c.set(-9, t, z, 'spruce_fence')
    c.clear(-16, t, -6, -10, t + 5, 5); [c.name(x, y, z).endswith('leaves') and c.set(x, y, z, 'air') for x in range(-44, -9) for y in range(t - 6, t + 7) for z in range(-8 + int((x + 9) * .25), 8 - int((x + 9) * .25)) if c.is_air(x, y, z) is False]
    F.chair(c, -7, t, -2, 'west', 'hide'); pa.put(c, -7.6, t, .9, 'telescope', 90); c.set(-4, t, 1, 'barrel[facing=up]'); pa.put(c, -3.5, t + 1, 1.5, 'coffee_pot', 60); c.set(-9, t + 1, -3, 'lantern'); sign(c, -5, t, 1, ['瞭望哨', '战争打完了', '没人通知我'], rot=8)
    people.put(c, -6.4, t + .5, -1.45, 'soldier', 85, sit=True); light(c, -4, t + 2, 0, 8)
    # below: desk, pigeon holes, the poems' ashes
    c.set(-2, 1, 0, 'barrel[facing=up]'); pa.put(c, -1.5, 2.0, .5, 'oil_lamp'); light(c, -2, 3, 1, 12); light(c, 1, 3, 1, 12); c.set(2, 4, 0, 'air'); c.set(1, 4, 1, 'air'); lit(c, 1, 4, 1); c.set(1, 5, 1, 'acacia_wood'); c.set(2, 1, 0, 'barrel[facing=up]'); item(c, 2.5, 2.05, .5, 'writable_book', .5, 20, True); c.set(2, 1, 1, S('bookshelf')); sign(c, 1, 2, 2, ['停战邮局', '只有一封信', '写给他母亲'], 'north') if not c.is_air(1, 2, 3) else None
    c.set(-1, 1, 2, 'decorated_pot'); sign(c, 1, 1, -1, ['往上', '三十四级', '数到一半别停'], rot=2); w.sound_spot(TX, G + 30, TZ, 'place.jungle_day', 800, 40, 1.5)


def room(w, deg, d=12):
    """Frame of the room between two roots: origin on the ground, front looks away from the trunk (rounded to a quarter)."""
    a = math.radians(deg); x, z = TX + d * math.cos(a), TZ + d * math.sin(a); X, Z = int(round(x)), int(round(z)); k = {0: 0, 1: 1, 2: 2, 3: 3}[int(round((deg - 90) / 90)) % 4]; c = w.frame(X, w.ground(X, Z), Z, k); g = 0
    for x in range(-3, 4):                                                   # level floor of trodden earth and litter between the roots
        for z in range(-3, 4):
            if c.name(x, 1, z) in ('acacia_wood', 'pale_oak_wood') or c.name(x, 0, z) in ('acacia_wood', 'pale_oak_wood'): continue
            for y in range(1, 4): c.name(x, y, z) in ('acacia_wood', 'pale_oak_wood') or c.set(x, y, z, 'air')
            c.is_air(x, -1, z) and c.set(x, -1, z, 'dirt'); c.set(x, 0, z, K.pick(('packed_mud', 'coarse_dirt', 'rooted_dirt', 'podzol'), X + x, Z + z, 'rf')); X_, _, Z_ = c.pt(x, 0, z); w.height[Z_ - Z0, X_ - X0] = c.oy
    if c.is_air(-3, 1, -1): c.set(-3, 1, -1, 'spruce_fence'); c.set(-3, 2, -1, 'spruce_fence'); c.set(-3, 3, -1, 'lantern')
    light(c, 1, 3, 0, 9); return c, X, Z


def rooms(w):
    # doctor: the circle of iodine
    c, X, Z = room(w, 130); F.cot(c, -1, 1, -2, 'south'); F.side_table(c, 1, 1, -2, 'south', 'spruce', 'crate'); item(c, 1.4, 2.0, -1.5, 'potion', .4, 20, False, '{"minecraft:potion_contents":{custom_color:9717780}}'); item(c, 1.7, 2.0, -1.3, 'white_wool', .2, 0, True); light(c, 1, 2, -2, 9); pb.put(c, 1.7, 2.0, -1.7, 'candlestick')
    b = big('shirt'); lin = pb.RAMP['linen'] if 'linen' in pb.RAMP else K.gy.CLOTH['white']
    def shirt(s, t, P):
        x, y = P[..., 0], P[..., 1]; im = pb.tone(lin, 4.2 + 1.2 * (A.noise(x * 4, y * 3, 1., 1., 3) - .5) - .8 * (np.abs(x) < .015)); body = (np.abs(x) < .3) & (y < .82); arm = (np.abs(x) < .62) & (y > .55 - .25 * np.abs(x)) & (y < .82 - .2 * np.maximum(np.abs(x) - .2, 0)); neck = np.hypot(x, y - .86) < .1
        d = np.hypot(x - .1, y - .5); im = np.where(((d > .085) & (d < .115))[..., None], np.array([156, 78, 22, 255], np.uint8), im); im = np.where((d < .022)[..., None], np.array([96, 40, 14, 255], np.uint8), im); return np.where(((body | arm) & ~neck)[..., None], im, np.uint8(0))
    b.quad((-.65, .86, 0), (.65, .86, 0), (.65, 0, .05), (-.65, 0, .05), shirt, px=40, grow=0); b.rope((-1.6, .84, 0), (1.6, .84, 0), .06, .03); show(c, b, .1, 2.0, .6, 0, 1.2, 0, 1.25); [c.fill(x, 1, 0, x, 3, 0, 'spruce_fence') for x in (-2, 2)]
    people.put(c, 1.6, 1, 1.4, 'west_dentist' if 'west_dentist' in people.PEOPLE else 'apolinar_moscote', 200, hat=False); sign(c, -2, 1, 2, ['请在圈里开枪', '圈里什么也没有', '医生 三点前'], rot=1); c.click(.1, 2, .6, 'mac_wil_iodine', 1.4, 1.2); pb.put(c, -1.2, 1, .8, 'bedpan', 20); F.sack(c, 2.6, 1, -1.2, 'closed', .8)
    # hammocks of officers who had nothing left to command
    c, X, Z = room(w, 170); [c.fill(x, 1, 0, x, 3, 0, 'stripped_oak_log') for x in (-2, 2)]; pb.put(c, .5, 1, .5, 'hammock_white'); item(c, -.6, 1.04, 1.4, 'leather_boots', .55, 10, True); item(c, .3, 1.04, 1.5, 'leather_boots', .55, 40, True); F.table(c, 0, 1, -2, 'south', 1, 1); pb.put(c, .5, 2.06, -1.5, 'dominoes', 10); light(c, 0, 2, -2, 8); sign(c, -3, 1, 1, ['少校 四名', '上校 二十名', '士兵 一名'], rot=15); people.put(c, 1.3, 1.45, -1.3, 'west_veteran' if 'west_veteran' in people.PEOPLE else 'worker', 90, sit=True, hand=False); F.chair(c, 1, 1, -2, 'west', 'stool')
    # quartermaster
    c, X, Z = room(w, 210); F.typewriter_desk(c, 0, 1, -2, 'south'); c.set(2, 1, -1, 'barrel[facing=up]'); pb.put(c, 2.5, 2, -.5, 'telegraph', 340, .3); light(c, 0, 2, -1, 9); pa.put(c, 1.5, 1, 1.5, 'book_stack', 30, .7); sign(c, -2, 1, 1, ['军需处', '草鞋 欠三千双', '子弹 余一颗', '有人借走了'], rot=1); [bit(c, -1.6 + .5 * i, 1, 1.9, 'white_wool', (.4, .3 + .1 * (i % 2), .4), 20 * i) for i in range(3)]
    # chapel of the roots
    c, X, Z = room(w, 250); F.side_altar(c, 0, 1, -2, 'south', 'saint_joseph_whole', 'white'); F.candle_stand(c, -2, 1, -1, 'east'); F.pew(c, 0, 1, 1, 'north', 3); light(c, 0, 2, 0, 9); people.put(c, 1.6, 1, 0.4, 'wil_novice', 190, pose='crouching')
    # celebration kitchen
    c, X, Z = room(w, 290); K.fire(c, 0, 1, 0, pot=True); F.kitchen_table(c, 0, 1, -3, 'south', 3, 1); F.sacks(c, 2, 1, -1, 'south', 2); [F.pot(c, -1.6 - .5 * (i % 2), 1, -.6 + .7 * i, .5, True) for i in range(3)]; sign(c, -2, 1, 2, ['庆祝宴 五百份', '来了 三个', '有一个是神甫'], rot=1); c.w.emit(X + .5, w.ground(X, Z) + 2, Z + .5, 'campfire_cosy_smoke', every=8); c.animal(1.8, 1, 1.6, 'chicken', 60, '{Silent:1b}')
    # arms
    c, X, Z = room(w, 330); pb.put(c, -.6, 1, -.4, 'rifles_stack', 0); pb.put(c, 1.2, 1, .4, 'rifles_stack', 40); pb.put(c, .5, 1, -2.0, 'rifles_stack', 70); [F._d(c, 2.4, 1 + .14 * i, -1, 'red_wool', (.62, .14, .5), 9 * i) for i in range(5)]; sign(c, -2, 1, 1, ['交枪处', '自由派放左边', '保守派放右边', '早就混了'], rot=1)
    c, X, Z = room(w, 10)
    for i in range(12): item(c, -1.8 + .75 * (i % 5), 1.04, -1.6 + .8 * (i // 5), 'leather_boots', .55, 8 * (i % 3), True)
    [F._d(c, 2.2, 1 + .14 * i, .8, k + '_wool', (.62, .14, .5), 12 * i) for i, k in enumerate(('blue', 'red', 'blue', 'red', 'gray'))]; sign(c, -2, 1, 2, ['军装', '蓝的红的', '洗完一个颜色'], rot=1); pb.put(c, 1.2, 1, 1.4, 'machine_gun_tripod', 120)
    c, X, Z = room(w, 50); c.animal(-.8, 1, -.6, 'mule', 200, '{Silent:1b,Tame:1b,ChestedHorse:1b}'); c.animal(1.4, 1, .6, 'mule', 160, '{Silent:1b,Tame:1b}'); c.set(0, 1, -2, 'hay_block'); c.set(1, 1, -2, 'hay_block'); c.set(1, 2, -2, S('hay_block', axis='x')); sign(c, -2, 1, 2, ['上校的骡子', '满身泥', '它也没签字'], rot=0)


def bricks(b, y=0.):
    gold = lambda al, ac, k: pb.tone(K.gy.CLOTH['gold'], {0: 5.2, 1: 2.}.get(k, 3.6) + .6 * (A.noise(al * 9, ac * 5, k * 1., 1., 2) - .5) - 1.4 * ((al < .015) | (al > .245)))
    for i in range(36): l, q = divmod(i, 12); x, z = q % 4, q // 4; X, Z = (x - 1.5) * .155, (z - 1) * .275; b.bar((X, y + .05 + l * .1, Z - .13), (X, y + .05 + l * .1, Z + .13), (.14, .09), gold, 4)
    return b


def treaty(w):
    """The patched circus tent, the table, everybody's papers and nobody's hand."""
    x, z = 172, 240; g = 64; w.level(x - 9, z - 9, x + 9, z + 9, g, skirt=8)
    c, T = gy.pitch(w, 'w_treaty', x, z, 1, gy.round_foot(6.6, 10), ['white', 'light_gray', 'red', 'light_gray'], ['linen', 'dirty', 'coral', 'dirty'], ('teal', 'mustard', 'leather'), wall=4., top=11., stripe=2.1, seed=92, patches=.34, wear=.7, val=('coral', 'dirty'), trim='straw', flag=('linen', 'dirty'), curtain='dirty', door=(-1, 1, 3), y=g)
    T.lining(c, ['linen', 'dirty', 'coral', 'dirty'], seed=6, frieze=('teal', 'dirty'), trim='straw', patches=.25); T.paper(c, ('dirty', 'straw', 'linen', .8, 'sprig'), 'leather', 'straw')
    fl = gy.free(T); [c.set(X, 0, Z, K.pick(('packed_mud', 'coarse_dirt', 'packed_mud', 'dirt'), X, Z, 'tr')) for X, Z in fl]
    # table along x, his chair in the middle of the far side
    F.table(c, 0, 1, -1, 'south', 5, 1, 'oak', 'trestle'); 
    for X, face, k in ((-2, 'south', 'ladder'), (-1, 'south', 'ladder'), (1, 'south', 'ladder'), (2, 'south', 'ladder'), (-1, 'north', 'stool'), (1, 'north', 'stool')): F.chair(c, X, 1, -2 if face == 'south' else 0, face, k)
    F.chair(c, 0, 1, -2, 'south', 'hide'); c.sign(0, 1, -3, ['上校的椅子', '坐过五分钟'], None, 0, 'spruce')
    for i in range(9): item(c, -1.7 + .52 * i, 2.07 + .012 * (i % 3), -.62 + .22 * rnd('pp', i), 'paper' if i % 4 else 'filled_map', .5, 50 * rnd('py', i), True)
    pa.put(c, .5, 2.06, -.45, 'parchments', 10, .4); pa.put(c, -1.5, 2.06, -.25, 'coffee_cup'); pa.put(c, 2.2, 2.06, -.3, 'coffee_cup'); F.oil_lamp(c, 1.7, 2.06, -.6, .5, 12); item(c, .1, 2.08, -.3, 'feather', .4, 60, True); item(c, -.35, 2.07, -.75, 'ink_sac', .25, 0, True)
    people.put(c, -1.5, 1.5, -1.4, 'apolinar_moscote', 340, sit=True, hat=False); people.put(c, 2.7, 1, -2.2, 'officer', 20); people.put(c, 1.5, 1.5, -1.42, 'west_gerineldo' if 'west_gerineldo' in people.PEOPLE else 'aureliano_segundo', 10, sit=True)
    # seventy-two bricks of gold in two mule boxes
    for i, X in enumerate((-3.2, -4.5 + 3.2 + 4.6)):
        b = big('gold%d' % i); wood = lambda al, ac, k: pb.tone(K.gy.CLOTH['oak'], 3 + .8 * (A.noise(al * 3, ac * 4, k * 1., 1., 6) - .5) - (ac < .06))
        for q in (((-.38, .24, -.47), (.38, .24, -.47)), ((-.38, .24, .47), (.38, .24, .47)), ((-.38, .24, -.47), (-.38, .24, .47)), ((.38, .24, -.47), (.38, .24, .47))): b.bar(*q, (.05, .48), wood)
        b.bar((0, .03, -.46), (0, .03, .46), (.76, .05), wood); bricks(b, .06); show(c, b, X, 1, 1.9 + .3 * i, (25, -20)[i], 1., 10)
    sign(c, -4, 1, 1, ['金砖七十二块', '一块一块摆上桌', '他问 就这些？'], rot=13) if (-4, 1) in fl else None; c.click(-3.2, 1, 1.9, 'mac_wil_gold', 1.0, .7); c.click(.5, 2, -.5, 'mac_wil_treaty', 2.6, .5)
    b = big('clock315'); im = pb.canvas(48, 48, '000000', 0); pb.disc(im, 24, 24, 23, 23, '6b4a24'); pb.disc(im, 24, 24, 20, 20, 'f1ead6')
    for k in range(12): a = k * TAU / 12; pb.disc(im, 24 + 17 * math.sin(a), 24 - 17 * math.cos(a), 1.2, 1.2, '2a2420')
    pb.line(im, 24, 24, 24 + 14, 24, '2a2420'); pb.line(im, 24, 24, 24 + 9, 24 + 1, '2a2420'); pb.line(im, 24, 25, 38, 25, '2a2420'); b.quad((-.4, .4, 0), (.4, .4, 0), (.4, -.4, 0), (-.4, -.4, 0), K.pic(im), px=60, grow=0); show(c, b, .5, 3.6, -5.35, 0, .8, 9)
    gy.hang(c, 0, T.low[(0, 1)] - 1, 1, 'lantern', 3); [light(c, X, 3, Z, 8) for X, Z in ((-3, -2), (3, -2), (-3, 2), (3, 2), (0, 3))]
    c.lectern(3, 1, 2, 'west', '尼兰迪亚停战书', '双方', ['第一条\n战争结束。\n\n第二条\n理由从略。', '第三条\n养老金\n另行研究。\n\n（研究了五十年）', '签字处\n\n上校签了每一份。\n没有看。\n\n他说：看了\n就更像真的了。']) if (3, 2) in fl else None


def feast(w):
    """Novices, bunting, tables laid for a town that is not here yet."""
    b = big('banner'); im = pb.canvas(195, 34, 'efe6cf', 255); K.frame_(im, 'coral', 2) if 'coral' in K.gy.CLOTH else None; pb.latin(im, None, 16, '¡VIVA LA PAZ!', 'a82429', 'ROCKB.TTF', 14); pb.latin(im, None, 28, 'DA IGUAL QUIÉN PERDIÓ', '5a2018', 'game', 1); K.es.picture('gyp_w_banner', '庆祝和平 谁输了都一样'); fold = lambda s, t, P: K.pic(im)(s, np.clip(t + .02 * np.sin(s * 30), 0, 1), P)
    for i in range(5): s0, s1 = i / 5, (i + 1) / 5; z0, z1 = (.12 * (i % 2), .12 * ((i + 1) % 2)); b.quad((-3 + 6 * s0, 1.05, z0), (-3 + 6 * s1, 1.05, z1), (-3 + 6 * s1, 0, z1), (-3 + 6 * s0, 0, z0), lambda s, t, P, s0=s0: fold(s0 + s * .2, t, P), px=32.3, grow=0)
    for X in (-3, 3): b.bar((X, -1.6, .06), (X, 1.3, .06), .06, 'oak')
    x, z = 160, 229; g = w.ground(x, z); show(w, b, x + .5, g + 2.7, z + .5, 90, 2.)
    for dz in (-3.0, 3.0): people.put(w, x + .1, w.ground(x, int(z + dz)) + 1, z + .5 + dz, 'wil_novice', 90)
    for i, (dx, dz, yw) in enumerate(((8, -7, 60), (9.6, -6, 100))): people.put(w, x + dx, w.ground(int(x + dx), int(z + dz)) + 1, z + dz, 'wil_novice', yw)
    for i in range(12): a = rnd('dv', i) * TAU; X, Z = x + 6 + math.cos(a) * 5, z - 5 + math.sin(a) * 4; Y = w.ground(int(X), int(Z)) + 1; F.dove(w, X, Y + (0 if i % 3 else 1.6 + i * .15), Z, 40 * i)
    # three long tables
    for k, (tx, tz) in enumerate(((176, 212), (168, 222))):
        g = w.ground(tx, tz); w.level(tx - 4, tz - 2, tx + 5, tz + 2, g, skirt=3); w.fill(tx - 4, g, tz - 2, tx + 5, g, tz + 2, 'grass_block'); F.table(w, tx, g + 1, tz, 'south', 8, 1, 'spruce', 'cloth' if k == 0 else 'plain')
        for i in range(8):
            X = tx - 3 + i; pa.put(w, X + .5, g + 2.06, tz + .5, 'plate_setting', 0 if i % 2 else 180) if i % 2 == k % 2 or k == 0 else None; i % 2 == 0 and F.chair(w, X, g + 1, tz + 1, 'north', 'ladder' if k else 'cane'); (i % 4 == 1) and F.chair(w, X, g + 1, tz - 1, 'south', 'ladder')
        pa.put(w, tx + .6, g + 2.06, tz + .35, ('bread_basket', 'mango_basket', 'soup_tureen')[k], 20)
    sign(w, 171, w.ground(171, 210) + 1, 210, ['请就座', '座位很多', '菜凉了十二回'], rot=3); w.animal(180.5, w.ground(180, 212) + 2.06, 212.5, 'chicken', 80, '{Silent:1b}')
    # bandstand without a band
    x, z = 163, 214; g = w.ground(x, z); [w.set(X, g + 1, Z, 'spruce_slab') for X in range(x - 2, x + 3) for Z in range(z - 1, z + 3)]; pb.put(w, x - .6, g + 1.5, z + .8, 'accordion', 90); [bit(w, x + d + .5, g + 1.5, z + .5, 'spruce_planks', (.4, .45, .4), 9 * d) for d in (-2, 0, 2)]; bit(w, x + 1.2, g + 1.5, z + 2, 'red_terracotta', (.7, .6, .7), 0); bit(w, x + 1.2, g + 2.1, z + 2, 'white_wool', (.72, .04, .72), 0); sign(w, x, g + 1, z + 3, ['乐队', '等通知'], rot=0) if w.is_air(x, g + 1, z + 3) else None; w.click(x - .6, g + 1.5, z + .8, 'mac_accordion', .9, .8)
    # bunting from the roots
    m = big('bunting'); pal = ('coral', 'mustard', 'sky' if 'sky' in K.gy.CLOTH else 'teal', 'linen')
    def string(p, q, sag, k0):
        L = math.dist(p, q); n = max(3, int(L / .75)); P = [np.array(p) + (np.array(q) - np.array(p)) * i / n - [0, 4 * sag * (i / n) * (1 - i / n), 0] for i in range(n + 1)]
        for i, (a, e) in enumerate(zip(P, P[1:])): m.bar(a, e, .03, 'linen'); d = (e - a) * .42; o = (a + e) / 2; col = K.gy.CLOTH[pal[(i + k0) % 4]]; m.quad(o - d, o + d, o + d * .1 - [0, .42, 0], o - d * .1 - [0, .42, 0], lambda s, t, Pp, col=col: pb.tone(col, 3.6 - 1.2 * t), px=16, grow=0)
    O = np.array([160.5, 72., 222.]); poles = [(160, 222), (163, 208), (150, 232)]
    for x, z in poles: g = w.ground(x, z); w.fill(x, g + 1, z, x, g + 6, z, 'spruce_fence')
    tip = lambda x, z: np.array([x + .5, w.ground(x, z) + 6.9, z + .5]) - O
    root = lambda k, h, d: np.array([TX + .5 + d * math.cos(FINS[k]), G + h, TZ + .5 + d * math.sin(FINS[k])]) - O
    for i, (p, q, s) in enumerate(((tip(160, 222), root(3, 9, 7), 1.2), (tip(163, 208), root(4, 10, 6), 1.4), (tip(160, 222), tip(163, 208), .8), (tip(160, 222), tip(150, 232), .8))): string(p, q, s, i)
    show(w, m, *O, 0, 2.6)
    # the day the discs crossed the sky
    d = big('disc'); 
    def disc(s, t, P): R = np.hypot(P[..., 0], P[..., 2]) / 2.; im = np.zeros(P.shape[:2] + (4,), np.uint8); im[..., 0] = 255; im[..., 1] = np.clip(214 - 100 * R, 90, 255); im[..., 2] = np.clip(120 - 90 * R, 20, 255); im[..., 3] = np.clip(np.where(R < .62, 235, 235 * (1 - R) / .38), 0, 255); return im
    d.quad((-2, 0, -2), (2, 0, -2), (2, 0, 2), (-2, 0, 2), disc, 15, px=16); d.quad((-1.3, -.12, -1.3), (1.3, -.12, -1.3), (1.3, -.12, 1.3), (-1.3, -.12, 1.3), lambda s, t, P: disc(s, t, P * 1.5), 15, px=16)
    for x, y, z, yw in ((118, 118, 236, 20), (128, 126, 246, 60), (140, 121, 254, 100)): show(w, d, x, y, z, yw, 6., 15, 2.2)
    w.click(160.5, w.ground(160, 229) + 1, 229.5, 'mac_wil_nuns', 1.2, 2.)


def ground(w):
    """Trodden shade, leaf litter, the way in from the river and the mule track to the swamp."""
    r = w.rng; P = K.path(w, [(203, 206), (199, 210), (178, 208), (166, 218), (157, 230), (142, 236), (112, 233), (80, 230), (50, 231)], slope=.4); far = lambda x, z: math.hypot(x - TX, z - TZ)
    for i, (x, z, y) in enumerate(P):                                        # plain ground: paint the path instead of carving it
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                X, Z = int(round(x)) + dx, int(round(z)) + dz
                if Z < 206 or dx and dz and rnd('pt', X, Z) < .5: continue
                g = w.ground(X, Z)
                if w.name(X, g, Z) in ('grass_block', 'moss_block', 'dirt', 'podzol', 'coarse_dirt', 'mud'): w.set(X, g, Z, K.pick(('packed_mud', 'dirt_path', 'coarse_dirt', 'packed_mud'), X // 2, Z // 2, 'np')); w.name(X, g + 1, Z) in ('short_grass', 'fern') and w.set(X, g + 1, Z, 'air')
    dn = lambda x, z: K.nearest_d(P, x, z)
    for z in range(206, 262):
        for x in range(146, 236):
            d = far(x, z); g = w.ground(x, z)
            if d > 46 or w.name(x, g, z) != 'grass_block' or not w.is_air(x, g + 1, z): continue
            n = A.noise(x * 1., 0., z * 1., 5., 61); u = rnd('gl', x, z)
            if d < 26 and n > .5 - .01 * (26 - d): w.set(x, g, z, 'podzol' if u < .5 else 'coarse_dirt' if u < .75 else 'rooted_dirt')
            if u < .24 and d < 34: w.set(x, g + 1, z, S('leaf_litter', facing=('north', 'east', 'south', 'west')[int(u * 400) % 4], segment_amount=1 + int(u * 16) % 4))
            elif u < .42 and dn(x, z) > 1.6 and d > 18: w.set(x, g + 1, z, 'short_grass' if u < .37 else 'fern' if d > 20 else 'short_grass')
            elif u < .425 and dn(x, z) > 3: flora.shrub(w, x, g, z, 'fern')
            elif (x + 2 * (z % 2)) % 3 == 0: w.set(x, g - 1, z, 'coarse_dirt')
    for x, z in ((216, 246), (222, 236), (150, 246), (147, 213), (226, 212)): flora.tree_fern(w, x, w.ground(x, z), z) if w.ground(x, z) > SEA else None
    for a in range(0, 360, 20):                                               # daylight that gets lost under the crown
        for d, h, l in ((7, 9, 11), (12, 5, 11), (18, 5, 9), (6, 18, 12), (6, 27, 11)):
            x, z = int(TX + d * math.cos(math.radians(a + 10 * (d == 12)))), int(TZ + d * math.sin(math.radians(a + 10 * (d == 12)))); light(w, x, w.ground(x, z) + h if h < 9 else G + h, z, l)
    K.claim_land(w, (128, 206, 236, 266), lambda x, z: far(x, z) < 50 or abs(math.atan2(z - 236 + (x - 138) * .2, x - 136)) < .62)
    w.mark('neerlandia', 140.5, w.ground(140, 236) + 1.02, 236.5, yaw=257, pitch=-22, title='尼兰迪亚', line='镇子还没有。先有一棵树，再有一份停战书。')
    w.sound_spot(TX, G + 2, TZ, 'place.wind_low', 720, 40, .6)


def build(w):
    from .wilds_swamp import folk; folk()
    w.level(TX - 7, TZ - 7, TX + 7, TZ + 7, G, skirt=9); giant(w); inside(w); rooms(w); treaty(w); feast(w); ground(w); K.tidy(w, (140, 62, 206, 240, 130, 268)); sign(w, 205, w.ground(205, 208) + 1, 208, ['尼兰迪亚', '二十公里', '没量过', '走走就到'], rot=6)
