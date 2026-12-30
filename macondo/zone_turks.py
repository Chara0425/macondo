"""The Street of the Turks, Pietro Crespi's shop and the cemetery.  build(w) draws everything; the parts live in
turks_props (own models), turks_kit (tools), turks_crespi, turks_north, turks_north2, turks_south, turks_cemetery."""
import math

from . import arch as A, flora, furn as F
from . import mechanics                                        # the map's own biomes
from . import turks_cemetery, turks_crespi, turks_details, turks_more, turks_north, turks_north2, turks_people, turks_props, turks_south, turks_walls
from .blocks import S
from .turks_kit import *

G = 69


def build(w):
    w.tag = 'turks'
    turks_props.build(); turks_walls.paint(); turks_people.paint()               # the zone's own models: into the resource pack
    w.level(-150, -134, 16, -105, G, 'packed_mud', 'dirt', 30, 2); w.level(-150, -104, -53, -92, G, 'packed_mud', 'dirt', 30, 2); w.level(-19, -104, 16, -67, G, 'packed_mud', 'dirt', 30, 2); w.level(-150, -91, -144, -75, G, 'packed_mud', 'dirt', 30, 2)
    w.set_biome(-150, -134, 16, -67, 'macondo:market')
    turks_cemetery.build(w); ground(w)
    turks_crespi.build(w); turks_north.build(w); turks_north2.build(w); turks_south.build(w)
    pavements(w); overhead(w); lamps(w); turks_details.build(w); turks_more.build(w); turks_walls.hang(w); life(w); marks(w)


# ------------------------------------------------------------------ underfoot
def ground(w):
    """Cobbles near the plaza, dust in the middle, mud and planks in the west."""
    A.road(w, [(-11, -67), (-11, -112)], 7, 'adoquin', G); A.road(w, [(-11, -112), (-34, -112)], 5, 'adoquin', G, .7); A.road(w, [(-32, -112), (-98, -112)], 5, 'tierra', G, .45); A.road(w, [(-96, -112), (-147, -112)], 5, 'tierra', G, .8, .12); A.road(w, [(-147, -112), (-147, -75)], 7, 'tierra', G, .7, .1)
    w.shape(-20, G, -118, -4, G, -106, lambda x, y, z: (x + 10) ** 2 + (z + 112) ** 2 <= 34, {'polished_granite': 3, 'bricks': 2, 'polished_andesite': 2}); w.shape(-20, G, -118, -4, G, -106, lambda x, y, z: abs(np.hypot(x + 10, z + 112) - 4.2) < .55, 'dark_prismarine'); w.shape(-12, G, -114, -8, G, -110, lambda x, y, z: (x + 10) ** 2 + (z + 112) ** 2 <= 2.4, 'light_blue_glazed_terracotta')
    w.replace(-14, G, -108, -6, G, -67, 'packed_mud', {'stone_bricks': 2, 'polished_andesite': 1, 'polished_granite': 1}); w.replace(-14, G, -108, -6, G, -67, 'mossy_cobblestone', {'cobblestone': 3, 'andesite': 1, 'mossy_cobblestone': 1})      # the glittering end has whole paving
    w.fill(-15, G, -106, -15, G, -67, 'bricks'); w.replace(-15, G, -106, -15, G, -67, 'bricks', {'polished_granite': 1, 'mud_bricks': 1}, .3); w.fill(-19, G, -106, -16, G, -67, 'packed_mud'); w.mix(-19, G, -106, -16, G, -67, {'packed_mud': 4, 'coarse_dirt': 1, 'polished_granite': 1})


WALKS = (  # x0, x1, slab: each house paves its own piece
    ('n', -18, -2, 'smooth_sandstone_slab'), ('n', -31, -19, 'polished_blackstone_slab'), ('n', -42, -32, 'polished_granite_slab'), ('n', -56, -43, 'brick_slab'), ('n', -70, -57, 'smooth_stone_slab'), ('n', -86, -71, 'spruce_slab'), ('n', -96, -87, 'smooth_stone_slab'),
    ('n', -109, -97, 'sandstone_slab'), ('n', -118, -110, 'cobblestone_slab'), ('n', -138, -126, 'mossy_cobblestone_slab'), ('n', -150, -139, 'spruce_slab'),
    ('s', -52, -19, 'brick_slab'), ('s', -66, -53, 'stone_brick_slab'), ('s', -77, -67, 'polished_granite_slab'), ('s', -87, -78, 'smooth_stone_slab'), ('s', -99, -88, 'brick_slab'), ('s', -111, -100, 'mossy_stone_brick_slab'), ('s', -124, -112, 'spruce_slab'), ('s', -133, -125, 'mossy_cobblestone_slab'), ('s', -143, -134, 'cobblestone_slab'))


def pavements(w):
    r = w.rng
    def lay(x, z, s, worn):
        if w.is_air(x, G + 1, z) or w.name(x, G + 1, z) == 'light':
            if r.random() < worn: return
            w.set(x, G + 1, z, s)
    for side, x0, x1, s in WALKS:
        worn = max(0, min(.34, (-70 - x0) / 220))
        for x in range(x0, x1 + 1):
            for z in ((-116, -115) if side == 'n' else (-108, -109)):
                if side == 's' and x > -53 and z == -108: continue
                lay(x, z, s, worn)
    for z in range(-91, -66):
        for x in (-6, -7): lay(x, z, 'smooth_quartz_slab' if (x + z) % 2 else 'polished_diorite_slab', 0)
    for z in range(-100, -91):
        for x in (-6, -7): lay(x, z, 'smooth_quartz_slab', 0)
    for z in range(-116, -100):
        for x in (-6, -7): lay(x, z, 'smooth_stone_slab', .03)
    for x in (-3, -4, -2): w.set(x, 70, -67, S('smooth_quartz_stairs', facing='north'))
    for z in (-69, -70, -68): w.set(-5, 70, z, S('smooth_quartz_stairs', facing='east'))
    # weeds in the west, straw and litter in the middle
    for _ in range(420):
        x, z = int(r.integers(-150, -14)), int(r.integers(-116, -106)); f = (-60 - x) / 90
        if r.random() > f or not w.is_air(x, G + 1, z): continue
        b = w.name(x, G, z)
        if b in ('packed_mud', 'coarse_dirt', 'brown_mushroom_block', 'mud', 'dirt', 'rooted_dirt', 'grass_block'):
            if z in range(-114, -109) and r.random() < .7: continue
            w.set(x, G, z, 'grass_block' if r.random() < .5 else 'coarse_dirt'); w.set(x, G + 1, z, ('short_grass', 'short_dry_grass', 'fern', 'leaf_litter[segment_amount=2]', 'dandelion')[int(r.integers(5))])
    for x, z in ((-112, -113), (-128, -111), (-139, -113), (-146, -96), (-131, -114)): A.puddle(w, x, z, 1.5, G)
    w.fill(-133, G + 1, -113, -129, G + 1, -113, 'air')
    for x in range(-134, -127): w.is_air(x, G + 1, -112) and w.set(x, G + 1, -112, S('spruce_slab'))          # a plank over the worst of it


# ------------------------------------------------------------------ cloth, lamps and wires over the heads
def overhead(w):
    # first leg: masts on the stall side, the other end on Crespi's cornice
    for i, (z, k) in enumerate(((-72, 'rose'), (-79, 'gold'), (-86, 'blue'), (-94, 'green'), (-101, 'violet'))):
        w.fill(-15, G + 1, z, -15, G + 8, z, 'spruce_fence'); w.set(-15, G + 9, z, 'spruce_slab'); P(w, -10.2, G + 6.7 + .3 * (i % 2), z + .5, 'span_' + k, 0, 3.35)
    for z in (-75.5, -90, -97.5): P(w, -10.2, G + 7.3, z, 'string', 0, 3.4)
    for z in (-76, -90, -98): w.fill(-15, G + 1, z, -15, G + 8, z, 'spruce_fence'); w.set(-15, G + 9, z, 'spruce_slab')
    # second leg: from roof to roof
    for i, (x, k) in enumerate(((-26, 'red'), (-37, 'gold'), (-47, 'blue'), (-61, 'violet'), (-73, 'green'), (-83, 'red'), (-94, 'rose'), (-104, 'plain'), (-115, 'plain'), (-131, 'old'), (-141, 'old'))):
        P(w, x + .5, G + 6.7 + .35 * (i % 2), -111.6 if x < -52 else -111.4, 'span_' + k, 90, 3.5)
    for x in (-31.5, -55, -67.5, -88.5, -99, -121, -136): P(w, x, G + 7.2, -111.6, 'string', 90, 3.5)
    # masts where there is only the wall behind the church
    for x in (-26, -37, -47, -32): w.fill(x, G + 1, -106, x, G + 8, -106, 'spruce_fence'); w.set(x, G + 9, -106, 'spruce_slab')
    # wires of the banana years
    xs = (-52, -67, -88, -112, -134)                                    # between the houses, never before a door
    for a, b in zip(xs, xs[1:]): P(w, (a + b + 1) / 2, G + 9.2, -108.6, 'wires', 0, (a - b) / 3 + .05)
    for x in xs: A.pole(w.frame(x, G, -109), 10, 'electrico')


def lamps(w):
    for z in (-70, -83, -96): A.lamp(w.frame(-14, G, z, 3), 'farol', 4)
    for x in (-22, -39): A.lamp(w.frame(x, G, -114), 'farol', 4)
    for x in (-51, -68, -88): A.lamp(w.frame(x, G, -114), 'aceite', 4)
    for x in (-104, -126): A.lamp(w.frame(x, G, -114), 'electrica', 5)
    for x in (-74, -98, -122): A.lamp(w.frame(x, G, -110, 2), 'aceite', 4)
    for z in (-104, -90, -78): A.lamp(w.frame(-144, G, z, 1), 'aceite', 4)


# ------------------------------------------------------------------ people, beasts, things in the way
def life(w):
    A.bench(w.frame(-15, G, -109, 2), 3, 'madera'); P(w, -39.0, G + 1, -112.0, 'oxcart'); w.animal(-40.9, G + 1, -112.0, 'donkey', 90, '{Tame:1b,ChestedHorse:1b}')
    P(w, -107.0, G + 1, -111.8, 'oxcart_hay', 180); F.barrels(w, -48, G + 1, -109, 'north', 2, 1); w.set(-54, G + 1, -115, 'barrel[facing=up]') if w.is_air(-54, G + 1, -115) else None
    # tables of fried food in the street
    for x, z in ((-29, -109), (-33, -110)):
        F.table(w, x, G + 1, z, 'south', 2, 1, 'spruce'); P(w, x + 1, G + 2.05, z + .5, 'fritters', 20, .6)
        for dx in (.2, 1.6): P(w, x + dx, G + 1, z - .5, 'bentwood_chair', 0)
    person(w, -12.4, G + 1, -72.6, 'ursula', 300, hand='{id:"minecraft:egg",count:1}')
    PP.put(w, -79.6, G + 1.02, -113.4, 'townsman_b', yaw=70, pose='sleeping'); w.sign(-81, G + 1, -114, ['勿踩', '他在等', '星期一'], rot=8, wood='spruce')
    for x, z, k, y, e in ((-45.5, -113.5, 'chicken', 120, '{variant:"minecraft:warm",EggLayTime:999999}'), (-46.6, -112.6, 'chicken', 200, '{variant:"minecraft:warm",EggLayTime:999999}'), (-92.4, -113.2, 'wolf', 60, '{variant:"minecraft:woods",Sitting:1b,Tame:1b}'), (-119.5, -110.5, 'pig', 300, '{variant:"minecraft:warm"}'), (-143.6, -111.4, 'goat', 80, '{}')): w.animal(x, G + 1, z, k, y, e)
    # west end: the old almond closes the street
    flora.almond(w, -147, G, -113, 1.05, old=True, autumn=.3); A.bench(w.frame(-144, G, -112, 3), 3, 'tronco')
    # voices, steps, a pianola behind an open door
    w.sound_spot(-9, 72, -76, 'event.pianola_waltz', 1500, 22, .8); w.sound_spot(1, 72, -111, 'event.gramophone_foxtrot', 950, 14, .7); w.sound_spot(-39, 72, -127, 'event.goldsmith', 260, 10, .8); w.sound_spot(-91, 74, -121, 'event.fan_hum', 320, 8, .5); w.sound_spot(-85, 72, -109, 'event.fire_wood', 400, 7, .5)
    w.emit(-32, 72, -108, 'campfire_cosy_smoke', (1.5, .2, .4), .01, 1, 16, 48)


def marks(w):
    w.mark('turks', -10.5, G + 1, -69.5, yaw=180, title='土耳其人大街', line='玻璃珠换金刚鹦鹉，概不赊账。')
    w.mark('crespi', .6, 71, -69.7, yaw=-158, title='克雷斯皮的店', line='灯全亮着，钟全停在两点十一分。')
