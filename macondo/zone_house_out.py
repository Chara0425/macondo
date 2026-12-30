"""Porch, patios, halls, garden, street front and the wing that sinks."""
import math

import numpy as np

from . import arch as A
from . import flora
from . import furn as F
from . import people, props_a, props_b
from . import zone_house_ceilings as ceil
from . import zone_house_kit as K
from . import zone_house_props as H
from .blocks import S
from . import zone_house_art as art
from .zone_house_kit import HAND, SLAB, SLABB, TIMES
from .zone_house import GRILLES, ROOM, G, Y
from .zone_house_rooms import A_, B_, CEMENT_B, DAMASK, LEAFY, ROOMS, VINE, _board, light, room, said, tag


KEEP = '{Tags:["house_keep"],view_range:1.4f}'                       # outdoor pieces that must be seen from across the street: never streamed


def pots(w, points, on=0):
    """Begonias, every one another: points (x, z) or (x, y, z)."""
    for i, p in enumerate(points):
        x, y, z = p if len(p) == 3 else (p[0], Y, p[1]); k = int(w.w.rng.integers(1, 9)); H.put(w, x, y, z, f'begonia:{k}:{("clay", "clay", "tin", "clay", "blue", "red")[int(w.w.rng.integers(6))]}', float(w.w.rng.uniform(0, 360)), .62 + float(w.w.rng.random()) * .22)


# ------------------------------------------------------------------ the porch of begonias
@room
def porch(w):
    """Thirty-two metres of begonias.  The blood passes under Amaranta's chair."""
    w.fill(47, 69, 12, 78, 69, 15, 'polished_andesite')
    for n, (a, b) in enumerate(((47, 62), (63, 78))):
        def cr(img, u, v, a=a):                                            # tiny yellow flowers in the cracks towards the east
            if a < 60: return img
            q = np.abs(np.sin(u / 23 + 1.4 * np.sin(v / 17)) * 22 + 60 - v + (u - 300) * .16); m = (q < 1.3) & (u > 250); img = np.where(m[..., None], img * .45, img); f = (q < 3.4) & (u > 270) & (K._hash(u / 2, v / 2, 5) > .86); return np.where(f[..., None], K.hx('f0c83a'), img)
        K.floor(w, f'porch{n}', a, 12, b, 15, K.cement('b4aea2', '989286'), None, wear=cr, worn=[(x, 13) for x in range(a, b + 1, 3)])
        K.skins(w, f'porch{n}', a, 12, b, 15, K.Look(K.lime('f4f1e8', 'e6e2d4'), K.lime('8a3a2c', '702c20'), 18, None, rail='5a2418', skirt='4a3028', cornice=None, casing='4a2a1a', bead='c8a060', ao=.12), h=4, sides='n')
    # floor edge, posts on stone feet, railing, roof in two flat steps
    w.fill(47, 69, 15, 78, 69, 15, 'smooth_stone'); w.fill(47, 68, 16, 78, 68, 16, 'cobblestone')
    for x in (47, 50, 54, 58, 61, 64, 68, 72, 75, 78):
        w.set(x, 69, 15, 'stone_bricks'); w.fill(x, 70, 15, x, 72, 15, 'dark_oak_fence')
    old = lambda x, z: .15 + max(0, (x - 68) / 14)
    for x in range(46, 80):
        for z, y, t in ((13, 74, 'top'), (14, 74, 'bottom'), (15, 73, 'top'), (16, 73, 'bottom')):
            if not w.is_air(x, y, z): continue
            q = A._h(np.array([x]), np.array([z // 2]), np.array([3]), 8)[0]; k = ('brick', 'granite', 'mud_brick', 'brick', 'polished_granite')[int(q * 5)]; w.set(x, y, z, S(k + '_slab', type=t))
    with K.melted(w, 'porch_beam', 8, 1.):
        for x in range(47, 79, 2): F._d(w, x + 1, 72.9, 15.5, 'stripped_dark_oak_log[axis=x]', (2, .22, .2)); 
    for a, l in ((48.5, 3), (52, 4), (56, 4), (66, 4), (70, 4), (73.5, 3), (76.5, 3)): H.put(w, a + .5, Y, 15.5, 'rail_x', 180, 1.34 * l / 4 * .97, extra=KEEP)
    for x in range(47, 79):
        if not (61 <= x <= 64 or 58 < x < 61): w.is_air(x, 70, 15) and w.set(x, 70, 15, 'barrier')
    H.put(w, 59.98, Y, 15.5, 'rail_x', 180, .97, extra=KEEP); w.is_air(59, 70, 15) and w.set(59, 70, 15, 'barrier'); w.is_air(60, 70, 15) and w.set(60, 70, 15, 'barrier')
    pots(w, [(x + .5 + (x % 3) * .1, 14.95) for x in range(47, 79) if not 60 <= x <= 65 and x not in (55, 56, 71)]); pots(w, [(52.2, 12.35), (59.0, 12.35), (60.3, 12.35), (65.6, 12.35), (70.4, 12.35), (76.6, 12.4)])
    for x in (49, 53, 57, 60, 65, 69, 73, 77): H.put(w, x + .5, 73.62, 14.3 if x % 2 else 14.4, 'fern_hang', x * 40, .9 + (x % 3) * .08, on='ceiling')
    for n, (a, b) in enumerate(((47, 63), (63, 79))): ceil.slope(w, f'porch{n}', a, b, 12, 74.98, 16.0, 72.98, ceil.cane('d8bc80', '9a7a48', '6a5230'), ceil.beam('7a5836', '46301c'), step=1.0, lit=.94, shade=.2)
    # Amaranta teaches the boy to add; the line will run under her
    A_(w, 65.5, Y, 13.5, 'wicker_rocking_chair', 8, .84); people.put(w, 65.5, Y + .58, 13.55, 'amaranta', 8, sit=True); people.put(w, 66.55, Y, 14.3, 'child_boy', 95); H.put(w, 65.55, Y + .78, 13.95, 'sums', 10, .4); H.put(w, 64.7, Y, 14.3, 'work_basket', 30, .7)
    # her shroud, her empty low chair, the black gauze; Gerineldo's table
    A_(w, 55.6, Y, 14.6 - .1, 'shroud_frame', 180, .9); A_(w, 56.6, Y, 12.5, 'bentwood_chair', -20, .6); H.put(w, 54.75, Y, 12.5, 'work_basket', -60, .7)
    H.put(w, 70.9, Y, 14.45, 'checkers', 0); A_(w, 69.9, Y, 14.45, 'bentwood_chair', -90, .62); A_(w, 71.95, Y, 14.45, 'bentwood_chair', 90, .62); people.put(w, 71.95, Y + .56, 14.45, 'officer', 90, sit=True, hat=False, hand=False)
    w.mark('dead_post', 53.45, 71.2, 12.4); H.put(w, 53.45, Y, 12.38, 'dead_post', 0); K.sheet(w, 'sign_post', 53.45, 72.35, 12.0, 1.2, .9, _board('捎信给死者\n傍晚动身\n地址写清楚', 'efe6cc', '2a1c24', ('CORREO', SLABB, 18), ('PARA LOS MUERTOS', TIMES, 11), 3, ('Sale al atardecer.', SLAB, 12), ('Dirección bien clara.', SLAB, 12)), 0, res=104, frame='2a1c1c')
    # Rebeca, her chair of the first day
    H.put(w, 75.3, Y, 14.3, 'little_rocker', 20); people.put(w, 74.3, Y, 12.6, 'rebeca', -30); A_(w, 73.3, Y, 12.55, 'embroidery_frame', 0, .75); A_(w, 77.7, Y, 13.0, 'macaw_perch', 60)
    A_(w, 49.4, Y, 12.6, 'sewing_machine', 0, .8); A_(w, 49.4, Y, 13.75, 'bentwood_chair', 180, .62)
    for x, n in ((54.2, 'bird_cage_tall'), (68.4, 'bird_cage_small'), (75.6, 'bird_cage_tall')): A_(w, x, 74.45, 12.6, n, x * 30, .62, on='ceiling')
    with K.melted(w, 'porch_wall', 6): F.wall_lamp(w, 59, 72, 12, 'south', 'lantern'); F.wall_lamp(w, 66, 72, 12, 'south', 'lantern'); F.wall_lamp(w, 78, 72, 12, 'south', 'lantern')
    A_(w, 70.0, 72.6, 12, 'wall_clock', 0, .7, on='wall'); K.sheet(w, 'sign_porch', 60.0, 71.95, 12.0, 1.2, .9, _board('浇花的人\n换过七代\n花没换', 'efe6cc', '5a2418', ('Siete generaciones', HAND, 12), ('regando las matas.', HAND, 12), 4, ('Las matas,', HAND, 12), ('las mismas.', HAND, 12)), 0, res=104, frame='5a2418')
    w.sound_spot(62, 71, 14, 'place.village_morning', 640, 20, .5)
    light(w, (52, 72, 13), (56, 72, 13), (62, 72, 13), (69, 72, 13), (74, 72, 13), level=8); w.mark('begonia_porch', 60.5, Y, 13.4, yaw=-90, title='秋海棠长廊', line='在这里绣一件寿衣，拆一件寿衣。')


# ------------------------------------------------------------------ gallery and patio of the well
@room
def gallery(w):
    x0, z0, x1, z1, h = ROOM['gallery']
    K.floor(w, 'gallery', x0, z0, x1, z1, K.bricks('b4613c', '8a4228', 'cbb59a', 8, 4, True), K.strip(['d', '.', '.', 'd'], {'d': '5a4a42'}, 'c9b79a'), 4, None, base='polished_granite', worn=[(62, -8), (63, -7), (57, -8), (50, -8), (62, -6)])
    K.skins(w, 'gallery', x0, z0, x1, z1, K.Look('f4f1e6', K.lime('3f7f8a', '32686f'), 18, K.paper(LEAFY, {'x': '3f7f8a', 'o': 'd8903a'}, 'f4f1e6', 12, 10, False), 9, rail='2c565c', skirt='4a4038', cornice='e6dcc8', casing='4a2c1c'), h=h, sides='nwe')
    for x in (47, 51, 55, 60, 65): x < 65 and (w.set(x, 69, -5, 'stone_bricks'), w.fill(x, 70, -5, x, 74, -5, 'dark_oak_fence'), w.set(x, 74, -5, S('stripped_dark_oak_log', axis='x')))
    w.fill(47, 69, -5, 64, 69, -5, 'smooth_stone'); [w.set(x, 74, -5, S('stripped_dark_oak_log', axis='x')) for x in range(47, 65)]
    A_(w, 48.5, Y, -7.6, 'macaw_perch', -30); H.put(w, 54.3, Y, -7.7, 'console', 0, .85); A_(w, 54.1, Y + .82, -7.72, 'daguerreotype_camera', 0, .34); K.sheet(w, 'god_photo', 54.3, 72.35, -7.99, .9, 1.1, _god, 0, frame='4a2c1c'); A_(w, 59.0, Y, -7.55, 'suitcase', 10, .55)
    for x, n in ((49.5, 'bird_cage_tall'), (52.6, 'bird_cage_small'), (56.2, 'bird_cage_tall'), (59.0, 'bird_cage_small'), (63.8, 'bird_cage_small')): A_(w, x, 74.9 - (x > 60) * .02, -6.3, n, x * 50, .7, on='ceiling')
    with K.melted(w, 'gallery', 6): F.bench(w, 52, Y, -8, 'south', 3, 'waiting', 'spruce'); F.wall_lamp(w, 59, 72, -8, 'south', 'lantern'); F.wall_lamp(w, 47, 73, -8, 'south', 'lantern')
    pots(w, [(47.6, -5.5 + .1), (49.2, -5.4), (50.4, -5.45), (52.3, -5.45), (53.6, -5.4), (56.4, -5.45), (57.7, -5.4), (59.0, -5.45), (64.4, -8.3)]); A_(w, 51.0, 73.0, -8.0, 'cuckoo_clock', 0, .6, on='wall')
    light(w, (50, 73, -7), (57, 73, -7), (63, 73, -7), level=8)


def _god(d, W, Hh, im):
    """Every plate of the house laid over the others: grey fog, and no sign of God."""
    from PIL import Image
    v, u = np.mgrid[0:Hh, 0:W] + .5; q = .5 * K._vn(u / 6, v / 7, 5) + .3 * K._vn(u / 2.5, v / 2.5, 6) + .2 * (1 - np.hypot(u - W / 2, v - Hh / 2) / W); a = np.repeat((60 + 130 * q)[..., None], 3, 2) * np.array([1, .94, .82]); im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (0, 0))


@room
def patio(w):
    """Well, orange tree, roses; the straight way from the street to the chestnut leads past it."""
    r = w.w.rng; w.fill(47, 68, -4, 64, 69, 2, 'packed_mud')
    for x in range(47, 65):
        for z in range(-4, 3):
            q = A._h(np.array([x]), np.array([z]), np.array([1]), 9)[0]; path = 61 <= x <= 64 or z == 2 and x > 47 or 48 <= x <= 50 and z > -3 and False; w.set(x, 69, z, ('polished_granite', 'bricks', 'bricks', 'mud_bricks', 'granite')[int(q * 5)] if path else ('cobblestone', 'mossy_cobblestone', 'gravel', 'polished_andesite', 'cobblestone', 'andesite')[int(q * 6)])
    c = w.frame(56, 69, -1); A.well(c, 'white')
    for a, b, d, e, k in ((47, -4, 49, -2, 'rose'), (47, 0, 52, 1, 'begonia'), (59, -3, 60, 1, 'jasmine')): flora.flower_bed(w, a, b, d, e, 69, k, None, .92)
    for x, z in ((50, -4), (50, -3), (50, -2), (49, -1), (48, -1), (47, -1), (53, 0), (53, 1), (58, -3), (58, -2)): w.set(x, 70, z, 'stone_brick_slab') if w.is_air(x, 70, z) else None
    flora.orange_tree(w, 51, 69, -2, .98); w.set(51, 69, -2, 'rooted_dirt')
    flora.bougainvillea(w, flora.wall_cells(w, 47, 71, -3, 47, 74, 2, 'east'), .62, 'pink'); flora.wall_vines(w, flora.wall_cells(w, 60, 72, 2, 60, 74, 2, 'north'), .5, 2)
    pots(w, [(53.6, 2.5), (55.0, 1.6), (58.4, 2.4), (60.6, 2.45), (64.45, 2.4), (64.5, -4.4)]); w.animal(57.6, 70, 1.6, 'chicken', 60, '{variant:"minecraft:warm"}'); w.animal(54.4, 70, -3.4, 'chicken', 200, '{variant:"minecraft:warm"}'); w.animal(53.0, 70, 2.3, 'chicken', -60, '{variant:"minecraft:warm",Age:-2000000000}')
    H.put(w, 53.0, Y, 2.98, 'tile_fountain', 180, 1.0)                    # the long wall under the kitchen eave
    for k, (x, yy) in enumerate(((50.8, 72.1), (51.7, 73.1), (54.6, 73.6), (57.5, 72.0), (58.3, 73.2), (59.3, 72.2), (54.4, 72.2))): H.put(w, x, yy, 2.98, f'wall_pot:{k + 1}', 180, .8, 'wall')
    for k, (x, yy) in enumerate(((46.02, 72.6), (46.02, 73.4))): H.put(w, x + .98, yy, -1.6 + k * 2.6, f'wall_pot:{k + 5}', -90, .8, 'wall')
    H.put(w, 60.0, 73.2, 2.98, 'hooks:nets', 180, .7, 'wall'); A_(w, 48.0, 73.9, 1.9, 'bird_cage_tall', 40, .55, on='ceiling'); A_(w, 57.0, 73.9, 2.2, 'bird_cage_small', 10, .6, on='ceiling')
    with K.melted(w, 'patio_wall'): F.wall_lamp(w, 60, 72, 2, 'north', 'lantern'); w.set(47, 70, 2, S('decorated_pot', facing='east')) if w.is_air(47, 70, 2) else None
    people.put(w, 58.9, Y, 1.9 + .1, 'townswoman_b', 140, hat=False); w.sound_spot(56, 71, 0, 'place.village_morning', 640, 14, .5)


# ------------------------------------------------------------------ halls
@room
def hall_w(w):
    x0, z0, x1, z1, h = ROOM['hall_w']
    K.floor(w, 'hall_w', x0, z0, x1 + 1, z1, K.rosette(['bb....ww', 'bb....ww', '..bb....', '..bb....', '....bb..', '....bb..', 'ww....bb', 'ww....bb'], {'b': '7a8a8c', 'w': 'c86a4a'}, 'dcd6c4'), K.strip(['b', '.', '.'], {'b': '4a5a5c'}, 'cfc8b4'), 4, None, base='polished_andesite', worn=[(36, -8), (43, -8), (36, -6), (43, -6), (40, -7)])
    K.skins(w, 'hall_w', x0, z0, x1, z1, K.Look('efe9da', K.lime('b8863c', '9a6e2c'), 18, K.paper(LEAFY, {'x': 'a8702c', 'o': '3f7f8a'}, 'efe9da', 12, 10, False), 9, rail='7a5420', skirt='4a3a28', cornice='e6dcc8', casing='4a2c1c', age=.2), h=h); w.clear(46, 70, -8, 46, 73, -6)
    with K.melted(w, 'hall_w', 5): F.clock(w, 41, Y, -6, 'north'); F.wall_lamp(w, 38, 72, -6, 'north', 'oil')
    w.painting(37, 72, -6, 'north', 'macondo:colonel_portrait'); w.painting(39, 72, -6, 'north', 'macondo:ursula_portrait'); H.put(w, 39.4, Y, -5.35, 'hall_bench:cane', 180); H.put(w, 33.01, 72.75, -6.9, 'niche:anne', -90, 1.05, 'wall')
    w.mark('family_tree', 40.0, Y, -5.9, yaw=180); K.sheet(w, 'family_tree', 39.98, 72.72, -7.99, 5.2, 2.75, art.family_tree, 0, res=72, vr=1.); K.sheet(w, 'sign_tree', 42.05, 70.72, -7.94, .95, .62, _board('名字不够用\n请轮流叫', 'eadfb8', '3a2416', ('NO ALCANZAN', SLABB, 13), ('LOS NOMBRES', SLABB, 13), 1, ('Úsense por turnos.', SLAB, 11)), 0, res=120)
    H.put(w, 33.5, Y, -6.9, 'console', -90, .9); B_(w, 33.35, Y + .86, -7.2, 'candlestick', 0, .24); A_(w, 33.45, Y + .86, -6.6, 'music_box', -90, .3); H.put(w, 37.7, Y, -7.6, 'begonia:5:blue', 0, .62)
    K.rug(w, 'hall_w', 34.6, -7.4, 45.8, -6.6, 'runner', ('2f5a62', '1c2c34', 'd8a24a', 'ecdcb4', 'a8483a')); light(w, (36, 73, -7), (43, 73, -7), (39, 73, -7), level=12)


@room
def hall_e(w):
    """Fernanda's side of the house: runners, rules, doors that are shut at siesta."""
    x0, z0, x1, z1, h = ROOM['hall_e']
    def crack(img, u, v):
        q = np.abs(u - 300 - 14 * np.sin(v / 9) - 6 * np.sin(v / 3.1) - (v - 48) * .5); return np.where((q < 1.8)[..., None], K.hx('1c140e'), np.where((q < 4)[..., None], img * .8, img))
    K.floor(w, 'hall_e', x0, z0, x1, z1, K.rosette(['........', '..vvvv..', '.v....v.', '.v.gg.v.', '.v.gg.v.', '.v....v.', '..vvvv..', '........'], {'v': '6a5478', 'g': 'c89a3a'}, 'd8d0d4'), K.strip(['v', '.', 'g', '.'], {'v': '4a3a58', 'g': 'c89a3a'}, 'c8bcc4'), 5, None, base='polished_andesite', wear=crack, worn=[(80, -8), (87, -8), (95, -8), (78, -7)])
    K.skins(w, 'hall_e', x0, z0, x1, z1, K.Look(K.lime('e4dcde', 'd0c6cc'), K.panels('5a4456', '34263a', '7a6274', 16), 20, K.paper(['..x..x..', '.xgxxgx.', 'xxxxxxxx', '........', 'x.x.x.x.'], {'x': '5a4456', 'g': 'c89a3a'}, 'e4dcde', 8, 7, False), 8, rail='c89a3a', skirt='241a24', cornice='d8ccd0', casing='2c1c20', age=.3), h=h)
    for x in (77, 80, 84): w.fill(x, 70, -5, x, 74, -5, 'quartz_pillar') if x != 77 else None
    w.fill(77, 69, -5, 84, 69, -5, 'smooth_stone'); H.put(w, 78.5, Y, -4.5, 'rail_iron', 0, 1.46, extra=KEEP); H.bar(w, 77, -5, 79, -5, Y); w.fill(77, 74, -5, 84, 74, -5, S('stripped_dark_oak_log', axis='x')); w.set(84, 70, -5, 'quartz_pillar')
    w.painting(90, 72, -8, 'south', 'macondo:carnival_queen'); H.put(w, 90.99, Y, -7.67, 'console', 0); B_(w, 90.7, Y + .92, -7.68, 'candelabra', 0, .24); w.painting(83, 72, -8, 'south', 'macondo:fernanda_arms'); A_(w, 91.4, Y + .92, -7.62, 'coffee_cup', 0)
    with K.melted(w, 'hall_e', 5): F.clock(w, 85, Y, -8, 'south'); F.wall_lamp(w, 93, 72, -6, 'north', 'sconce'); F.wall_lamp(w, 89, 72, -6, 'north', 'sconce')
    H.put(w, 91.0, Y, -5.36, 'hall_bench:black', 180)
    H.put(w, 98.4, Y, -7.0, 'pedestal_vase', 90); H.put(w, 86.0, Y, -5.6, 'begonia:2:blue', 0, .8); K.sheet(w, 'sign_hall_e', 93.2, 72.5, -7.99, 1.35, .9, _board('午睡时关门\n其余时间\n也关门', 'e8dcc0', '4a2a5c', ('CERRADO', SLABB, 18), ('a la hora de la siesta.', SLAB, 12), 3, ('El resto del día,', SLAB, 12), ('también.', SLAB, 12)), 0, res=92)
    K.rug(w, 'hall_e', 77.4, -7.45, 85.6, -6.6, 'runner', ('4a2a5c', '1c1424', 'c89a3a', 'd8c8d8', '7a3a4a')); K.rug(w, 'hall_e2', 87.8, -7.45, 97.4, -6.6, 'runner', ('4a2a5c', '1c1424', 'c89a3a', 'd8c8d8', '7a3a4a')); light(w, (80, 73, -7), (87, 73, -7), (94, 73, -7), level=12)


@room
def patio2(w):
    """A piece of the cold city: four cypresses, a stone cross, no flowers that laugh."""
    w.fill(77, 68, -4, 84, 69, 2, 'polished_andesite')
    for x in range(77, 85):
        for z in range(-4, 3): q = A._h(np.array([x]), np.array([z]), np.array([4]), 19)[0]; w.set(x, 69, z, ('deepslate_tiles', 'polished_deepslate', 'cracked_deepslate_tiles', 'deepslate_tiles', 'andesite')[int(q * 5)])
    for x, z, t in ((78, -3, 6), (83, -3, 7), (78, 1, 7), (83, 1, 5)): w.set(x, 69, z, 'podzol'); w.set(x, 70, z, 'spruce_log'); w.fill(x, 71, z, x, 70 + t, z, 'spruce_leaves[persistent=true]'); [w.is_air(x + a, y, z + b) and w.set(x + a, y, z + b, 'spruce_leaves[persistent=true]') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) for y in range(71, 69 + t - 1) if (y + a + b) % 5]
    H.put(w, 81.0, Y, -.9, 'stone_cross', 0, 1.3, extra=KEEP); w.set(82, 70, 2, 'potted_wither_rose'); w.set(79, 70, 2, S('candle', candles=2, lit=True)); w.set(77, 70, 2, 'potted_fern'); w.set(84, 70, -1, S('soul_lantern', hanging=False)); K.sheet(w, 'sign_patio2', 84.98, 72.2, -.6, 1.2, .66, _board('三十二口钟\n都在脑子里', 'cfc8c0', '241a24', ('TREINTA Y DOS', TIMES, 13), ('CAMPANAS', TIMES, 13), ('todas en la cabeza', 'ROCKI.TTF', 12)), 90, res=104)
    w.set(80, 70, 2, 'leaf_litter[segment_amount=3]'); w.set(83, 70, -1, 'leaf_litter[segment_amount=2]') if w.is_air(83, 70, -1) else None


# ------------------------------------------------------------------ the wing that sinks
def sink(w, x0, z0, x1, z1, f, mats=None):
    """Floor of blocks and slabs that follows the drop f(x, z), given in half blocks below y=70."""
    M = mats or (('spruce_planks', 'spruce_slab'), ('spruce_planks', 'spruce_slab'), ('mud_bricks', 'mud_brick_slab'), ('mossy_cobblestone', 'mossy_cobblestone_slab'), ('dark_oak_planks', 'dark_oak_slab'))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = max(0, int(round(f(x, z)))); q = A._h(np.array([x // 2]), np.array([z]), np.array([d % 3]), 23)[0]; b, s = M[int(q * len(M))]; top = 70 - (d + 1) // 2
            w.fill(x, 62, z, x, top - 1, z, 'rooted_dirt'); w.clear(x, top, z, x, 69, z); w.set(x, top - 1, z, b)
            if d % 2: w.set(x, top, z, s)


def foundations(w):
    """Where the floors have gone down, the feet of the walls stand bare: a course of river stones, a course of mud brick, then earth with roots."""
    for x0, z0, x1, z1 in ((86, 14, 99, 14), (86, 21, 99, 21), (86, 14, 86, 21), (93, 14, 93, 21), (99, 12, 99, 21), (86, 11, 99, 11)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                n = float(A.noise(np.array([x]), np.array([0]), np.array([z]), 2.4, 33)[0]); w.set(x, 69, z, 'mossy_cobblestone' if n > .46 else 'cobblestone'); w.set(x, 68, z, 'packed_mud' if n > .6 else 'mud_bricks'); w.set(x, 67, z, 'rooted_dirt' if n > .5 else 'packed_mud'); w.set(x, 66, z, 'rooted_dirt')


def surf(w, x, z):
    """Height on which something can stand in a cell of the sunken floor."""
    for y in range(71, 62, -1):
        n = w.name(x, y, z)
        if n.endswith('_slab'): return y + .5
        if not w.is_air(x, y, z) and n not in ('light', 'moss_carpet', 'fern', 'short_grass', 'vine'): return y + 1
    return 70


def ruined(seed, col='b8ae90', dado='5a6a58', amount=.4, casing='3e2e20', moss=.5, lit=.86):
    return K.Look(K.lime(col, None, 1.3), K.lime(dado), 18, None, rail=None, skirt='2c2218', cornice=None, casing=casing, after=art.ruined(seed, amount, moss, True), ao=.36, lit=lit)


def weathered(w, x0, y0, z0, x1, y1, z1):
    """Old wall seen from the garden: plaster in one piece above, off in broad patches towards the foot, mud bricks in the patches."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                if w.name(x, y, z) not in ('smooth_quartz', 'red_terracotta', 'mossy_cobblestone'): continue
                n = float(A.noise(np.array([x + z * .7]), np.array([y]), np.array([z * 0]), (2.6, 1.9, 1), 91)[0]) + (71.5 - y) * .06 + .16 * (float(A._h(np.array([x]), np.array([y]), np.array([z]), 92)[0]) - .5)
                w.set(x, y, z, 'mossy_cobblestone' if y == 69 else 'mud_bricks' if n > .7 else 'packed_mud' if n > .6 else 'mushroom_stem' if n > .47 else 'smooth_quartz')


def drop_roof(w):
    """The roof over the last rooms has followed the walls: half the south-east block one step down."""
    a = np.array(w.view(88, 74, 13, 100, 84, 22)); v = w.view(88, 73, 13, 100, 83, 22); m = a != 0; v[:-1] = np.where(m[1:], a[1:], np.where(a[:-1] * 0 == 0, a[1:], 0))


@room
def lobby_e(w):
    x0, z0, x1, z1, h = ROOM['lobby_e']
    sink(w, 86, 12, 98, 13, lambda x, z: (x - 86) * .22 + (z - 12) * .4)
    K.floor(w, 'lobby_e', 79, 12, 85, 13, K.cement('a8a294', '8c8678'), None, base='polished_andesite', wear=lambda img, u, v: np.where((np.abs(np.sin(u / 21) * 14 + 30 - v) < 1.5)[..., None], K.hx('1c140e'), np.where(((np.abs(np.sin(u / 21) * 14 + 30 - v) < 5) & (K._hash(u / 2, v / 2, 5) > .8))[..., None], K.hx('e8c03a'), img)))
    K.skins(w, 'lobby_e', x0, z0, x1, z1, ruined(3, 'd8d0bc', '7a3a2c', .3), h=h)
    # roof open at the end, creepers, the first ferns on the tiles
    w.clear(92, 74, 12, 95, 82, 13)
    for x, z, p in ((88, 13, 'fern'), (90, 12, 'moss_carpet'), (91, 13, 'fern'), (93, 12, 'large_fern'), (94, 13, 'azalea'), (97, 12, 'large_fern'), (98, 13, 'fern'), (95, 12, 'moss_carpet'), (96, 12, 'fern')): grow(w, x, z, p)
    for x, z, l in ((92, 12, 3), (95, 13, 4), (93, 13, 2), (94, 12, 2)): [w.is_air(x, 75 - k, z) and w.set(x, 75 - k, z, S('cave_vines_plant', berries=False) if k < l - 1 else S('cave_vines', berries=False)) for k in range(l)]
    for x, y, z in ((85, 73, 12), (87, 73, 13), (90, 73, 12)): w.set(x, y, z, 'cobweb')
    for z in (12, 13): w.clear(99, 71, z, 99, 73, z)
    w.set(99, 71, 12, 'jungle_leaves[persistent=true]'); w.set(99, 72, 13, 'jungle_leaves[persistent=true]'); w.set(99, 73, 12, 'azalea_leaves[persistent=true]')
    for k, x in enumerate((82.5, 83.5, 84.5, 85.5)): B_(w, x, Y + .012, 12.72, 'ants_trail', 90, 1.0)
    K.sheet(w, 'lime_line', 81.6, Y + .008, 13.0, .5, 1.9, _limeline, 0, True); F.sack(w, 80.5, Y, 13.5, 'salt', .7, 20); K.sheet(w, 'sign_ants', 81.25, 72.3, 13.985, 1.2, .9, _board('石灰线以内\n还算住人\n蚂蚁止步', 'd8d0b8', '3a2416', ('De la cal para acá', SLAB, 12), ('todavía vive gente.', SLAB, 12), 4, ('PROHIBIDO EL PASO', TIMES, 11), ('DE HORMIGAS', TIMES, 11)), 180, res=104)
    with K.melted(w, 'lobby_e'): F.wall_lamp(w, 81, 72, 12, 'south', 'lantern')
    light(w, (84, 72, 13), level=6); light(w, (90, 72, 13), level=4); w.emit(93.5, 72, 13, 'spore_blossom_air', (3, 1, 1), 0, 1, 8, 16)


def grow(w, x, z, p, y=None):
    """Plant on the sunken floor: the block below becomes moss."""
    s = surf(w, x, z); t = int(math.floor(s + .01)); 
    if s % 1: w.set(x, t, z, 'moss_block'); t += 1
    else: w.set(x, t - 1, z, 'moss_block')
    if not w.is_air(x, t, z): return
    if p in ('large_fern', 'tall_grass', 'rose_bush'): w.is_air(x, t + 1, z) and w.tall(x, t, z, p)
    else: w.set(x, t, z, p)


def _limeline(d, W, Hh, im):
    r = np.random.default_rng(6)
    for y in range(Hh): a = 5 + math.sin(y / 6) * 1.6 + r.uniform(-1, 1); d.line((a, y, a + 4 + r.uniform(-1, 1.6), y), fill='#f4f2ec' if r.random() < .8 else '#dcd8cc')


@room
def sunk1(w):
    """The last refuge: Aureliano Babilonia and Amaranta Ursula inside a rectangle of quicklime."""
    x0, z0, x1, z1, h = ROOM['sunk1']
    sink(w, x0, 19, x1, 20, lambda x, z: (z - 18) * 1 + (x > 83)); w.fill(x0, 62, 15, x1, 68, 18, 'rooted_dirt')
    def crk(img, u, v): q = np.abs(v - 118 + 8 * np.sin(u / 13) + 3 * np.sin(u / 4)); return np.where((q < 2)[..., None], K.hx('140e0a'), img)
    K.floor(w, 'sunk1', x0, 15, x1, 18, K.rosette(CEMENT_B, {'r': '8a4a3a', 'o': 'b89a58', 'b': '4a3226'}, 'cabd9c'), None, base='smooth_sandstone', wear=crk); K.skins(w, 'sunk1', x0, z0, x1, z1, ruined(6, 'c8d0c0', '6a8478', .22), h=h)
    w.clear(81, 71, 21, 83, 73, 21); [w.set(x, y, 21, 'iron_bars') for x, y in ((81, 71), (81, 72), (83, 73))]; w.set(82, 71, 21, 'azalea_leaves[persistent=true]'); w.set(83, 71, 21, 'jungle_leaves[persistent=true]')
    H.put(w, 80.95, Y, 16.6, 'refuge_nest', 0, .98); people.put(w, 81.2, Y + .3, 17.0, 'aureliano_babilonia', -70, sit=True); people.put(w, 83.9, Y, 16.4, 'amaranta_ursula', 75); K.sheet(w, 'copied_script', 82.05, Y, 17.7, .7, .5, _script_, 25, True); H.put(w, 83.2, Y, 15.65, 'moses_basket', 60)
    A_(w, 85.4, Y, 15.5, 'book_stack', -40); A_(w, 85.5, Y, 16.3, 'book_stack', 60, .5); H.put(w, 85.45, Y, 17.5, 'brazier', 0, .7); light(w, (85, 71, 17), level=11); H.put(w, 80.6, Y, 18.55, 'cleaning_small', -90)
    for z in (18.35,): K.sheet(w, 'lime_long', 83, Y + .01, z, 5.8, .42, _limelong, 0, True)
    for k in range(4): B_(w, 81.0 + k, surf(w, 81 + k, 19) + .012, 19.4, 'ants_trail', 90, 1.0)
    for k in range(4): w.prop(85.97, 70.9 + k * .9, 19.3 - k * .1, 'ants_trail', .9, 90, 90, '{view_range:.5f}')
    B_(w, 80.6, surf(w, 80, 19) + .01, 19.5, 'ants_cluster', 0, .7); w.sound_spot(82, 71, 19, 'event.ants', 240, 5, .5)
    for x, z, p in ((80, 20, 'large_fern'), (82, 20, 'fern'), (84, 20, 'azalea'), (85, 19, 'fern'), (83, 20, 'moss_carpet')): grow(w, x, z, p)
    for x, y, z in ((85, 73, 20), (80, 73, 20)): w.set(x, y, z, 'cobweb')
    light(w, (82, 72, 16), level=12); light(w, (83, 72, 19), level=6); w.mark('last_refuge', 82.5, Y, 15.6)


def _script_(d, W, Hh, im):
    from .zone_house_rooms import _script
    _script(d, W, Hh, im)


def _limelong(d, W, Hh, im):
    r = np.random.default_rng(8)
    for x in range(W): a = 4 + math.sin(x / 11) * 2 + r.uniform(-1, 1); d.line((x, a, x, a + 4 + r.uniform(-1, 1.6)), fill='#f4f2ec' if r.random() < .8 else '#dcd8cc')


@room
def sunk2(w):
    """Here the floor has gone, and a tree has come up where the wardrobe stood."""
    x0, z0, x1, z1, h = ROOM['sunk2']; foundations(w)
    sink(w, x0, z0, x1, z1, lambda x, z: 2.0 + ((x - x0) + (z - z0)) * .42); K.skins(w, 'sunk2', x0, z0, x1, z1, ruined(11, 'c8b48c', '4a5a4a', .5), h=h)
    w.clear(89, 74, 17, 92, 84, 20); w.clear(88, 74, 19, 88, 84, 20); w.clear(89, 71, 21, 91, 73, 21); w.set(91, 71, 21, 'mossy_cobblestone'); w.set(89, 71, 21, 'mossy_cobblestone_slab')
    s = int(surf(w, 90, 18)); w.fill(90, s - 1, 18, 90, 79, 18, 'jungle_wood'); w.fill(91, s - 1, 18, 91, s + 1, 18, 'jungle_wood'); w.set(90, s, 19, 'jungle_wood'); w.set(89, s, 18, S('jungle_log', axis='x')); w.set(90, 78, 17, 'jungle_wood'); w.set(91, 79, 18, 'jungle_wood'); w.set(89, 79, 19, 'jungle_wood')
    r = w.w.rng
    w.shape(85, 78, 13, 96, 84, 23, lambda x, y, z: ((x - 90.5) / 4.4) ** 2 + ((y - 80.6) / 2.4) ** 2 + ((z - 18) / 4.2) ** 2 + .55 * (np.sin(x * 2.1 + z) * np.cos(y * 1.7 + x * .6)) < .86, {'jungle_leaves[persistent=true]': 3, 'oak_leaves[persistent=true]': 1, 'azalea_leaves[persistent=true]': 1}, only=['air'])
    for x, z, l in ((89, 17, 4), (92, 18, 5), (91, 20, 6), (88, 20, 4), (92, 20, 3), (89, 20, 5)):
        for k in range(l): y = 77 - k; w.is_air(x, y, z) and w.set(x, y, z, S('cave_vines_plant', berries=False) if k < l - 1 else S('cave_vines', berries=False))
        if not w.is_air(x, 78, z): continue
        w.set(x, 78, z, 'jungle_leaves[persistent=true]')
    with K.melted(w, 'sunk2'): F._d(w, 88, surf(w, 87, 18) + .05, 18.6, 'dark_oak_planks', (1.2, .9, .1), 30)
    y = surf(w, 91, 16); H.put(w, 91.9, y - .1, 16.2, 'wardrobe:walnut:open:black:violet:grey', 90, 1.0, pitch=0); H.put(w, 87.7, surf(w, 87, 16), 16.0, 'bed_iron:brown:plain:open:iron', 14, .95, 'floor', 7); A_(w, 88.6, surf(w, 88, 19) + .05, 19.4, 'chamberpot', 60, .4); H.put(w, 91.4, surf(w, 91, 20), 19.6, 'one_doll:grey', 200)
    for x, z, p in ((87, 15, 'fern'), (88, 15, 'moss_carpet'), (89, 16, 'fern'), (92, 15, 'large_fern'), (92, 19, 'large_fern'), (87, 20, 'azalea'), (89, 20, 'fern'), (91, 17, 'brown_mushroom'), (88, 18, 'fern'), (90, 20, 'flowering_azalea'), (87, 19, 'moss_carpet')): grow(w, x, z, p)
    light(w, (89, 71, 16), level=5); w.emit(90, 73, 18.5, 'tinted_leaves{color:[0.35,0.55,0.2,1.0]}', (2, 1.5, 2), 0, 1, 10, 16); w.emit(90, 72, 18, 'firefly', (2.4, 1, 2.4), 0, 1, 24, 14)


@room
def sunk3(w):
    """The garden has the last word."""
    x0, z0, x1, z1, h = ROOM['sunk3']
    sink(w, x0, z0, x1, z1, lambda x, z: 2.2 + ((x - x0) * .3 + (z - z0) * .8), (('rooted_dirt', 'mossy_cobblestone_slab'), ('moss_block', 'mossy_cobblestone_slab'), ('coarse_dirt', 'spruce_slab'), ('moss_block', 'mud_brick_slab'))); K.skins(w, 'sunk3', x0, z0, x1, z1, ruined(17, 'b0a888', '4a5440', .6, None), h=h)
    w.clear(96, 69, 14, 96, 72, 14); w.set(96, 68, 14, 'mossy_cobblestone'); w.set(96, 73, 14, S('spruce_slab', type='top'))
    # south-east corner open
    for x, z, a in ((99, 20, 70), (99, 19, 71), (99, 18, 72), (99, 17, 74), (99, 21, 69), (98, 21, 70), (97, 21, 71), (96, 21, 72), (95, 21, 74)): w.clear(x, a, z, x, 82, z)
    w.clear(96, 74, 17, 100, 84, 22); w.clear(95, 75, 19, 100, 84, 22); H.put(w, 96.6, surf(w, 96, 18) - .1, 18.6, 'rot_heap', 20, 1.0)
    for x, z, p in ((94, 15, 'moss_carpet'), (95, 16, 'fern'), (94, 18, 'large_fern'), (94, 20, 'large_fern'), (98, 16, 'large_fern'), (97, 15, 'fern'), (98, 19, 'azalea'), (95, 20, 'flowering_azalea'), (94, 17, 'fern'), (98, 20, 'large_fern')): grow(w, x, z, p)
    with K.melted(w, 'sunk3'): F.clavichord(w.frame(0, int(surf(w, 94, 16)) - Y, 0), 94, Y, 16, 'east')
    A_(w, 95.4, surf(w, 95, 17), 17.4, 'toy_ballerina', 40, .3); [w.set(x, y, z, 'cobweb') for x, y, z in ((94, 73, 15), (98, 73, 15), (94, 73, 20)) if w.is_air(x, y, z)]
    flora.wall_vines(w, flora.wall_cells(w, 100, 69, 12, 100, 74, 20, 'east'), .55, 1); light(w, (96, 71, 16), level=5); w.emit(96.5, 71.5, 18, 'firefly', (2, 1, 2), 0, 1, 16, 14)
    for k in range(3): B_(w, 95.9, surf(w, 95, 15 + k) + .012, 15.5 + k, 'ants_trail', 0, .9)


# ------------------------------------------------------------------ garden between the wings, street front, sides
@room
def garden(w):
    """Rose beds between porch and yard; the middle path goes on to the chestnut."""
    r = w.w.rng; w.fill(47, 69, 16, 78, 69, 21, 'air')
    for x in range(47, 79):
        for z in range(16, 23):
            q = A._h(np.array([x]), np.array([z]), np.array([6]), 29)[0]; mid = 61 <= x <= 64; cross = z == 22 or z == 16
            w.set(x, 68, z, ('polished_granite', 'bricks', 'mud_bricks', 'granite', 'bricks')[int(q * 5)] if mid else ('packed_mud', 'coarse_dirt', 'gravel', 'packed_mud', 'rooted_dirt')[int(q * 5)] if cross else 'grass_block')
    for x in range(61, 65): w.set(x, 69, 16, S('stone_brick_stairs', facing='north'))
    for a, b, k in ((48, 53, 'rose'), (55, 59, 'begonia'), (66, 70, 'dahlia'), (72, 77, 'rose')): flora.flower_bed(w, a, 18, b, 20, 68, k, None, .93); [w.is_air(x, 69, z) and w.set(x, 69, z, 'stone_brick_slab') for x in range(a - 1, b + 2) for z in (17, 21)]; [w.is_air(x, 69, z) and w.set(x, 69, z, 'stone_brick_slab') for x in (a - 1, b + 1) for z in range(18, 21)]
    flora.shrub(w, 60, 68, 17, 'oregano', 0); 
    for x, z in ((60, 19), (65, 19), (54, 19), (71, 19)): w.set(x, 68, z, 'packed_mud') if w.is_air(x, 69, z) else None
    for x in (60, 65): w.set(x, 69, 22, 'cobblestone_wall'); w.set(x, 70, 22, S('lantern', hanging=False))
    H.put(w, 57.4, 69, 21.9, 'begonia:3:clay', 0, .8); H.put(w, 67.6, 69, 21.9, 'begonia:7:red', 0, .8); [w.set(x, 69, z, 'leaf_litter[segment_amount=%d]' % (1 + (x + z) % 4)) for x, z in ((49, 16), (56, 22), (69, 16), (74, 22), (53, 22), (77, 16)) if w.is_air(x, 69, z)]
    flora.guava(w, 78, 68, 21, .8); flora.bougainvillea(w, flora.wall_cells(w, 47, 70, 16, 47, 74, 21, 'east'), .6, 'pink'); w.emit(56, 71, 19, 'falling_nectar', (6, 1, 2), 0, 1, 24, 24)


@room
def front(w):
    """The street face: white wall on a red foot, tall doors under a moulded head, cages of turned bars, benches."""
    for x in range(27, 100):
        for y, m in ((69, 'stone_bricks'), (70, 'red_terracotta')):
            if w.name(x, y, -16) == 'smooth_quartz': w.set(x, y, -16, m)
    for x, z0, z1 in ((27, -16, 21), (99, -16, 11)):
        for z in range(z0, z1 + 1):
            for y, m in ((69, 'stone_bricks'), (70, 'red_terracotta')):
                if w.name(x, y, z) == 'smooth_quartz': w.set(x, y, z, m)
    for x in (*range(27, 47), *range(79, 100)):
        for y, m in ((69, 'stone_bricks'), (70, 'red_terracotta' if x < 80 else 'mossy_cobblestone' if x % 3 else 'red_terracotta')):
            if w.name(x, y, 21) == 'smooth_quartz': w.set(x, y, 21, m)
    # pavement: kerb, brick, one step in front of the door
    for x in range(26, 101):
        q = A._h(np.array([x]), np.array([2]), np.array([6]), 31)[0]; w.set(x, 68, -17, ('bricks', 'polished_granite', 'mud_bricks', 'bricks', 'granite')[int(q * 5)]); w.set(x, 68, -18, ('smooth_stone', 'polished_andesite', 'smooth_stone', 'stone')[int(q * 4)])
    w.fill(61, 69, -17, 64, 69, -17, 'stone_bricks'); w.set(63, 69, -18, S('stone_brick_stairs', facing='south')); w.set(64, 69, -18, S('stone_brick_stairs', facing='south')); w.set(61, 69, -18, S('stone_brick_stairs', facing='south'))
    # head of the gate
    for x in (61, 64): w.set(x, 69, -17, 'stone_bricks'); w.fill(x, 70, -17, x, 73, -17, 'quartz_pillar')
    w.set(60, 74, -17, S('smooth_quartz_stairs', facing='east', half='top')); w.set(65, 74, -17, S('smooth_quartz_stairs', facing='west', half='top')); w.fill(61, 74, -17, 64, 74, -17, 'smooth_quartz'); w.fill(60, 75, -17, 65, 75, -17, 'smooth_quartz_slab'); w.set(62, 75, -17, 'smooth_quartz'); w.set(63, 75, -17, 'smooth_quartz'); w.set(61, 75, -17, S('smooth_quartz_stairs', facing='east')); w.set(64, 75, -17, S('smooth_quartz_stairs', facing='west'))
    for x in (76,): w.fill(x, 69, -17, x, 69, -17, 'stone_bricks'); w.set(x, 70, -17, 'red_terracotta'); w.fill(x, 71, -17, x, 75, -17, 'quartz_pillar')
    [w.set(x, 76, -17, S('smooth_quartz_stairs', facing='south', half='top')) for x in range(59, 78)]
    for x in (31, 46, 53, 83, 91): w.set(x, 69, -17, 'stone_bricks'); w.fill(x, 70, -17, x, 73, -17, 'smooth_quartz'); w.set(x, 74, -17, S('smooth_quartz_stairs', facing='south', half='top'))
    H.put(w, 63, 74.45, -17.03, 'aloe_loaf', 180, .95, on='wall', extra=KEEP)
    H.put(w, 66.0, 71.45, -16.27, 'shrine', 180, .98, extra=KEEP) ; H.put(w, 66.0, 71.62, -16.34, 'sacred_heart', 180, .56, extra=KEEP)          # the later niche beside it
    for x, n in GRILLES: H.put(w, x + n / 2, Y - .02, -16, f'reja:{n}', 180, extra=KEEP)
    # benches, pots, the seat of the old, lamps, a goat bell
    for x, k in ((39, 3), (74, 2), (33, 2)): w.fill(x, 69, -17, x + k - 1, 69, -17, 'smooth_stone_slab')
    for x in (29, 45, 54, 78, 82, 90, 98): w.set(x, 69, -17, S('decorated_pot', facing='north')) if x % 2 else (w.set(x, 69, -17, 'mud_bricks'), pots(w, [(x + .5, 70, -16.5)]))
    pots(w, [(60.4, 69, -17.4), (65.6, 69, -17.4), (52.5, 69, -17.5), (77.6, 69, -17.5)])
    with K.melted(w, 'front', 6): F.wall_lamp(w, 59, 72, -17, 'north', 'lantern'); F.wall_lamp(w, 77, 72, -17, 'north', 'lantern'); F.wall_lamp(w, 41, 72, -17, 'north', 'lantern'); F.wall_lamp(w, 93, 72, -17, 'north', 'lantern')
    flora.bougainvillea(w, flora.wall_cells(w, 27, 70, -17, 31, 74, -17, 'north'), .7, 'pink'); flora.bougainvillea(w, flora.wall_cells(w, 26, 70, -16, 26, 74, -4, 'west'), .55, 'pink'); flora.wall_vines(w, flora.wall_cells(w, 26, 71, 2, 26, 74, 16, 'west'), .42, 2)
    K.sheet(w, 'house_number', 60.2, 71.7, -16.005, .5, .62, said('一号', _tile), 180, res=64); people.put(w, 74.6, 69.5, -17.4, 'townsman_b', 170, sit=True); w.mark('house_door', 62.8, 69, -21.5, yaw=0, title='布恩迪亚家', line='血从门底下进去，没有敲门。')
    # vents under the high eaves, chimney of the kitchen, smoke
    for x, n in GRILLES: w.fill(x, 74, -16, x + n - 1, 74, -16, S('acacia_trapdoor', facing='north', open=True))
    w.fill(43, 75, 3, 45, 79, 5, 'smooth_quartz'); w.fill(44, 74, 4, 44, 82, 4, 'air'); w.fill(42, 80, 2, 46, 80, 6, 'air'); w.walls(43, 79, 3, 45, 79, 5, S('smooth_quartz_slab', type='top'))
    for x, z, f in ((43, 4, 'east'), (45, 4, 'west'), (44, 3, 'south'), (44, 5, 'north')): w.set(x, 79, z, S('brick_stairs', facing=f))
    for x in (43, 45):
        for z in (3, 5): w.set(x, 79, z, 'bricks'); w.set(x, 80, z, 'brick_wall'); w.set(x, 81, z, S('brick_slab'))
    for x, z in ((44, 3), (44, 5), (43, 4), (45, 4)): w.set(x, 81, z, S('brick_slab'))
    w.set(44, 81, 4, 'bricks'); w.set(44, 82, 4, 'brick_slab'); w.set(44, 74, 4, 'smooth_quartz'); w.set(44, 78, 4, 'campfire[lit=true,signal_fire=true]'); w.set(44, 77, 4, 'hay_block'); w.emit(44.5, 80.4, 4.5, 'campfire_cosy_smoke', (.5, .1, .5), .01, 1, 8, 80)
    # long blind walls to the neighbours: piers, creepers, a rain butt
    for z in (-10, -4, 3, 9): w.fill(100, 69, z, 100, 69, z, 'stone_bricks'); w.fill(100, 70, z, 100, 73, z, 'smooth_quartz'); w.set(100, 74, z, S('smooth_quartz_stairs', facing='west', half='top'))
    for z in (-9, -3, 4, 11): w.fill(26, 69, z, 26, 69, z, 'stone_bricks'); w.fill(26, 70, z, 26, 73, z, 'smooth_quartz'); w.set(26, 74, z, S('smooth_quartz_stairs', facing='east', half='top'))
    flora.bougainvillea(w, flora.wall_cells(w, 100, 70, 4, 100, 74, 8, 'east'), .6, 'white'); flora.wall_vines(w, flora.wall_cells(w, 100, 71, -16, 100, 74, -11, 'east'), .5, 2); w.set(100, 69, 1, S('water_cauldron', level=3)); w.set(100, 69, 2, 'mud_bricks'); w.set(100, 70, 2, 'potted_fern'); w.set(26, 69, -2, 'barrel[facing=up]')
    for X, f, zs in ((26, 'west', (0, 7)), (100, 'east', (-7, 6))):              # blind windows with their shutters closed, for the look of the lane; behind the western ones lies the dream
        for z in zs:
            for k in (0, 1): w.fill(X, 71, z + k, X, 72, z + k, S('dark_oak_trapdoor', facing=f, open=True)); w.set(X, 70, z + k, S('smooth_quartz_stairs', facing={'west': 'east', 'east': 'west'}[f], half='top')); w.set(X, 73, z + k, S('brick_slab'))
    H.put(w, 26.99, 72.0, 14.2, 'niche:roch', 90, 1.15, 'wall', extra=KEEP); w.set(26, 69, 0, S('spruce_stairs', facing='east')); w.set(26, 69, 1, S('spruce_stairs', facing='east'))
    # the magistrate wanted all houses blue: this is how far the painters came
    K.sheet(w, 'blue_try', 40.0, 72.2, -16.0, 2.0, 1.9, _blue, 180, res=24); K.sheet(w, 'blue_note', 38.4, 72.0, -16.0, .95, .6, _board('奉命刷蓝\n没刷成', 'ece4cc', '2a3a5a', ('AZUL', SLABB, 18), ('por orden superior.', SLAB, 11), ('No se pudo.', HAND, 13)), 180, res=120); H.put(w, 39.4, 69.5, -16.6, 'cleaning_small', 140, .7)
    # south sides: windows, seats, the step of the last dream door
    w.fill(28, 69, 22, 46, 69, 22, 'air'); w.fill(26, 68, 22, 46, 68, 22, 'polished_andesite'); w.set(30, 69, 22, S('stone_brick_stairs', facing='north')); w.set(29, 69, 22, 'stone_brick_slab'); w.set(31, 69, 22, 'stone_brick_slab')
    for x in (40, 45): w.fill(x, 71, 22, x, 73, 22, S('dark_oak_trapdoor', facing='south', open=True))
    w.fill(41, 70, 22, 44, 70, 22, S('smooth_quartz_stairs', facing='north', half='top')); w.fill(40, 74, 22, 45, 74, 22, 'brick_slab') if w.is_air(41, 74, 22) else None; w.fill(34, 70, 22, 37, 70, 22, S('smooth_quartz_stairs', facing='north', half='top')); w.set(38, 71, 22, S('spruce_trapdoor', facing='south', open=True)); flora.wall_vines(w, flora.wall_cells(w, 33, 70, 22, 38, 74, 22, 'south'), .6, 2)
    for x in (39, 40, 45, 46): w.set(x, 69, 22, 'mud_bricks'); w.set(x, 70, 22, ('potted_red_tulip', 'potted_fern', 'potted_flowering_azalea_bush')[x % 3]) if w.is_air(x, 70, 22) else None
    weathered(w, 79, 69, 21, 99, 74, 21); weathered(w, 99, 69, 12, 99, 74, 21); flora.wall_vines(w, flora.wall_cells(w, 79, 69, 22, 95, 74, 22, 'south'), .45, 1)
    for x in range(79, 100):
        if A._h(np.array([x]), np.array([7]), np.array([6]), 37)[0] > .45: w.set(x, 68, 22, 'grass_block'); w.set(x, 69, 22, ('fern', 'short_grass', 'bush', 'fern')[x % 4]) if w.is_air(x, 69, 22) else None


def _blue(d, W, Hh, im):
    """Three broad strokes of blue, drips, and white rolled over the end."""
    from PIL import Image
    v, u = np.mgrid[0:Hh, 0:W] + .5; a = np.zeros((Hh, W, 4)); c = K.hx('3f86c0')
    for k, (y0, y1, l, r) in enumerate(((3, 14, 5, W - 8), (13, 24, 2, W - 15), (23, 32, 8, W - 21))):
        e = 3 * K._vn(u / 2.2, v / 3, 7 + k); m = (v > y0 + e * .4) & (v < y1 - e * .4) & (u > l + e * 1.6) & (u < r - e * 2.4); a[m, :3] = (c * (.84 + .3 * K._vn(u / 7, v / 1.6, 9 + k))[..., None])[m]; a[m, 3] = 255
    for x, l in ((9, 9), (17, 12), (24, 6)): m = (np.abs(u - x) < .8) & (v > 30) & (v < 31 + l); a[m, :3] = c * .85; a[m, 3] = 255
    m = K._vn(u / 6, v / 3, 14) + (u / W - .5) * 1.1 > .82; a[m & (a[..., 3] > 0), :3] = (236, 234, 228); im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255)), 'RGBA'), (0, 0))


def _tile(d, W, Hh, im):
    b, c = '#2f5aa8', '#8ab0e0'; d.rectangle((0, 0, W - 1, Hh - 1), fill='#f0f0ea', outline=b); d.rectangle((2, 2, W - 3, Hh - 3), outline=c)
    for x in (5, W - 6):
        for y in (5, Hh - 6): d.line((x - 1, y, x + 1, y), fill=b); d.line((x, y - 1, x, y + 1), fill=b); d.point((x, y), fill='#e0a83a')
    m, _ = K.word('No.'); K.ink(im, m, (W - m.shape[1]) // 2, 6, '2f5aa8'); m, _ = K.word('1', 'ROCKEB.TTF', 26); K.ink(im, m, (W - m.shape[1]) // 2, 16, '2f5aa8')
