"""The west quarter, second hand: what makes its rooms lived in, and the moments a visitor stops for.
zone_west.build() calls ALL after its own rooms.  Props come from the whole map's library; F.prop's rule: size = longest side in metres."""
import math

import numpy as np

from . import arch as A, flora, furn as F, nbt, people, props_a as pa, props_b as pb, west_props as WP
from .blocks import S
from .zone_west import G, OUT, SIDE, VIOLET, YAW, bench, card, deck, face, lid, op, pave, room, shell, tufts, bx, cat, chairs, coat, drape, hang, hat, hen, idoor, lantern, leaf, light, mug, pinned, plate, shelf, skin, stool, table, thing, towel, wash, word

EMPTY_CROSSBOW = '{id:"minecraft:crossbow",count:1,components:{"minecraft:charged_projectiles":[{id:"minecraft:arrow",count:1}],"minecraft:item_model":"minecraft:air"}}'   # both arms go up, nothing to be seen in them


def P(c, x, y, z, name, size=None, yaw=0, on='floor', pitch=0, vr=.6):
    """A prop with its middle over (x, z): stands on height y, or hangs from it (on='ceiling'). size = longest side in metres, own props keep theirs."""
    b, t = F._size(name); k = size / max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) if size else WP.ALL[name][1]
    c.prop(x, y - (b[4] if on == 'ceiling' else b[1]) * k, z, name, k, yaw + t, pitch, '{view_range:%.2ff}' % vr)


def W(c, x, y, z, side, name, size, shift=0., vr=.6, off=.006):
    """A prop with its back on the wall behind cell (x, z), looking `side`, its foot at height y; shift = metres to the right seen from the room."""
    b, t = F._size(name); k = size / max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) if size else WP.ALL[name][1]
    # its own point must lie in the air cell, or it is lit like the inside of the wall
    d = max(.008, (b[5] if t else -b[2]) * k + off); dx, dz = OUT[side]; X, Z = x + .5 - dx * .5 + dx * d, z + .5 - dz * .5 + dz * d; rx, rz = {'s': (1, 0), 'n': (-1, 0), 'e': (0, -1), 'w': (0, 1)}[side]
    c.prop(X + rx * shift, y - b[1] * k, Z + rz * shift, name, k, YAW[side] + t, 0, '{view_range:%.2ff}' % vr)


def flatten(w):
    """The text or display made last lies on its back (reads from above)."""
    r = w.w.ents[-1]['Rotation']; r[1] = type(r[1])(-90)


def solid(w, *cells):
    for x, y, z in cells: w.is_air(x, y, z) and w.set(x, y, z, 'barrier')


def dream(w, x, y, z, id, yaw, **k):
    """Somebody asleep on his back: feet at (x, z), head towards yaw 0 west, 90 south, 180 east, 270 north (the game's own way of turning sleepers)."""
    people.put(w, x, y, z, id, yaw=yaw, pose='sleeping', hat=False, hand=False, cape=False, **k)


def rig(w, x, y, z, yaw, pitch):
    """Maker of blocks that all hang on one tilted beam: part(along, up, across, state, (long, high, wide)); `along` runs forward from yaw."""
    a, b = math.radians(yaw), math.radians(pitch); f = (-math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)); r = (math.cos(a), 0, math.sin(a)); u = (-math.sin(a) * math.sin(b), math.cos(b), math.cos(a) * math.sin(b))
    def at(l, h, s): return tuple(p + l * i + h * j + s * k for p, i, j, k in zip((x, y, z), f, u, r))
    def part(l, h, s, state, size, vr=1.): w.block_display(*at(l, h, s), state, (size[2], size[1], size[0]), yaw, pitch, extra='{view_range:%.2ff}' % vr)
    part.at = at; return part


# ------------------------------------------------------------------ Catarino's store: the moment of the wager
def catarino(w):
    y = G + 2
    # the counter in the air: eight metres of it, on the hands of one man
    c = rig(w, -92.6, y + 2.38, -83.25, 90, 2.5)
    for i in range(8): l = i - 3.5; c(l, 0, 0, 'dark_oak_planks', (1, 1.0, .8)); c(l, .06, .42, 'stripped_mangrove_log', (.9, .84, .05)); c(l, .2, .45, 'dark_oak_planks', (.62, .56, .03)); c(l, .44, .48, 'gold_block', (.08, .08, .03))
    for i in range(4): c(-3 + 2 * i, 1.0, 0, 'stripped_mangrove_log[axis=z]', (2.02, .13, 1.12))
    c(0, .1, .56, 'gold_block', (7.9, .06, .06)); [c(l, -.06, 0, 'polished_blackstone', (.3, .07, .9)) for l in (-3.4, 0, 3.4)]
    for k, (l, s, t) in enumerate(((-3.2, .1, 'm'), (-2.5, -.2, 'b'), (-1.6, .15, 'm'), (-.5, -.1, 'm'), (.6, .2, 'b'), (1.5, -.15, 'm'), (2.6, .1, 'm'))):
        q = c.at(l, 1.13, s); w.block_display(*q, 'flower_pot', .32, 30 * k, extra='{view_range:.6f}') if t == 'm' else F._glass_bottle(w, *q, 'brown' if k == 1 else 'green')
    w.block_display(-88.55, y + 1.55, -83.0, 'flower_pot', .32, 40, 118, extra='{view_range:.6f}'); w.block_display(-88.5, y + 1.0, -82.85, 'orange_stained_glass', (.05, .6, .05), 0, 6, extra='{view_range:.6f}'); bx(w, -88.5, y + .006, -82.8, 'orange_stained_glass', (.7, .012, .5), 25); bx(w, -88.9, y + .006, -83.2, 'orange_stained_glass', (.3, .012, .3), 60)
    people.put(w, -92.6, y, -83.25, 'jose_arcadio_giant', yaw=0, pitch=-88, hand=EMPTY_CROSSBOW); w.click(-92.6, y, -83.25, 'mac_counter', 1.3, 2.2)
    for k, a in enumerate((20, 75, 140, 200, 260, 320)): bx(w, -92.6 + .5 * math.cos(math.radians(a)), y + .004, -83.25 + .5 * math.sin(math.radians(a)), 'black_concrete', (.05, .008, .4 + .2 * (k % 2)), a + 40)        # boards that gave way
    # where it stood: a pale oblong with everything that had rolled under it
    for k in range(5): bx(w, -97 + 2.25 * k, y - .985, -85.5, 'birch_planks', (2.25, 1, 1.05), 0, .8)
    word(w, -92.5, y + .03, -85.25, 's', '柜台原来放在这里', 1.1, '#6a4a28'); flatten(w)
    for k, (x, z, n) in enumerate(((-97.2, -85.7, 'gold_nugget'), (-96.4, -85.3, 'copper_nugget'), (-95.6, -85.8, 'bone'), (-90.6, -85.7, 'paper'), (-89.8, -85.3, 'copper_nugget'), (-88.6, -85.6, 'poppy'), (-94.6, -85.2, 'iron_nugget'))): thing(w, x, y + .03, z, n, .3, 50 * k)
    P(w, -97.6, y + .02, -85.1, 'across_shavings', .8)
    for x in (-98, -87): w.set(x, y, -85, 'barrel[facing=up]')
    F.oil_lamp(w, -97.5, y + 1, -84.5, .55); pb.put(w, -86.5, y + 1, -84.4, 'money_bundle', 20)
    # twelve pesos on a barrel, people who have stopped drinking
    w.set(-95, y, -80, 'barrel[facing=up]'); P(w, -94.5, y + 1, -79.45, 'yard_pesos', .55, 160); plate(w, -96, y + 1, -79, 'n', ['押他抬不动的', '把钱放这里', '（十二比索', '都归他了）'], 'spruce')
    people.put(w, -94.3, y, -87.2, 'catarino', yaw=-10); people.put(w, -96.8, y, -81.7, 'west_alvaro', yaw=-120); people.put(w, -89.0, y, -80.2, 'townsman_a', yaw=125, hat='panama'); people.put(w, -90.4, y, -79.6, 'soldier', yaw=160, hand=False); people.put(w, -97.4, y, -84.0, 'west_ironer', yaw=-80)
    # south wall between the doors
    W(w, -99, y + 1.05, -79, 'n', 'turks_portraits', 1.5, .2); W(w, -92, y + 1.1, -79, 'n', 'turks_mirror', 1.7, .1); W(w, -85, y + .9, -79, 'n', 'pegs', 1.4, .1); W(w, -96, y + 2.6, -79, 'n', 'turks_opera', 1.0, .0)
    # north and west wall, ceiling
    W(w, -100, y + 2.1, -89, 's', 'turks_pots', 1.7, .4); P(w, -101.4, y, -86.2, 'yard_press', 1.7, 70); P(w, -100.2, y, -87.8, 'sb_ice_tub', 1.0, 20); W(w, -102, y + 1.7, -82, 'e', 'turks_hang_d', 2.0, 0.); W(w, -102, y + 1.0, -87, 'e', 'calendar', .9, .4)
    P(w, -95.5, y + 4.0, -87.2, 'vil_gourds', 1.4, 0, 'ceiling'); P(w, -90.4, y + 4.0, -87.0, 'yard_hams', 1.3, 30, 'ceiling'); P(w, -101.3, y + 4, -80.6, 'turks_lamp_red', 1.5, 0, 'ceiling'); light(w, -102, y + 2, -81, 12); P(w, -86.0, y + 4, -81.2, 'turks_lamp_amber', 1.5, 0, 'ceiling'); light(w, -86, y + 2, -82, 12)
    # the platform: more drums, letters he still has to sing
    P(w, -84.7, y + .5, -87.6, 'sb_drums', 1.5, -50); P(w, -84.45, y + .5, -83.0, 'yard_letters', .6, -80); P(w, -85.9, y + .5, -80.4, 'turks_letters', .7, 200); W(w, -84, y + 1.4, -87, 'w', 'turks_mandolin', 1.1, 0.)
    for x, z in ((-93, -82), (-97, -83), (-88, -83), (-95, -88), (-100, -86), (-93, -80)): light(w, x, y + 1, z, 12)


def catarino_front(w):
    y = G + 2
    P(w, -99.4, y, -76.2, 'turks_divan_old', 2.2, 0); W(w, -99, y + 1.5, -77, 's', 'turks_hang_c', 1.7, -.4); P(w, -86.3, y, -76.4, 'turks_boots', 1.0, 10); P(w, -94.2, y, -76.5, 'yard_churn', .9, 0)
    for k in range(4): P(w, -100.5 + 5 * k, y + 3.98, -74.5, 'sb_farolillos', 2.7, 0, 'ceiling')
    light(w, -98, y + 3, -75, 10); light(w, -88, y + 3, -75, 10); W(w, -98, y + 2.0, -77, 's', 'across_garland_a', 2.4, 1.0); W(w, -90, y + 2.0, -77, 's', 'across_garland_a', 2.4, 1.0)


# ------------------------------------------------------------------ the back rooms
def gallery(w):
    y = G + 2
    # 1 the card player: two of everything, one of them marked
    W(w, -124, y + .95, -88, 'e', 'turks_mirror', 1.4, .1); W(w, -121, y + 1.5, -88, 'w', 'turks_photos', 1.5, .2); P(w, -122.5, y, -88.55, 'turks_tabouret', .7); P(w, -122.5, y + .52, -88.55, 'turks_roulette', .55, 20); P(w, -122.7, y, -86.5, 'turks_boots', .8, 200); pb.put(w, -122.0, y + .01, -87.4, 'playing_cards', 65, .26); P(w, -121.2, y, -85.6, 'turks_wine', .6, -60)
    # 2 the musician
    W(w, -116, y + 1.1, -86, 'w', 'turks_mandolin', 1.1, .1); P(w, -116.0, y, -86.0, 'turks_music_stand', 1.35, 130); P(w, -118.0, y, -88.5, 'gyp_kettledrum', .75, 0); P(w, -117.6, y + .02, -87.2, 'across_papers', .9, 20); W(w, -119, y + 1.5, -88, 'e', 'pegs', 1.2, -.2); P(w, -118.55, y, -85.7, 'across_boots', .4, 60)
    # 3 cane liquor
    P(w, -113.2, y, -85.7, 'yard_bucket', .55, 0); W(w, -114, y + 1.2, -87, 'e', 'turks_toolboard', 1.5, .0); P(w, -112.4, y + 3.45, -88.2, 'vil_gourds', 1.2, 0, 'ceiling'); P(w, -112.4, y, -87.4, 'yard_jars', .8, 20); P(w, -112.9, y + .01, -86.7, 'across_shavings', .9, 50)
    # 4 Catarino: seventeen felt roses for two ears
    P(w, -107.2, y, -88.45, 'across_felt_basket', .62, 15); W(w, -109, y + .02, -87, 'e', 'turks_commode', 1.5, -.05); W(w, -106, y + 1.2, -87, 'w', 'turks_scarves', 1.5, .1); W(w, -106, y + 2.5, -88, 'w', 'across_garland_b', 2.2, .3); P(w, -106.6, y, -86.2, 'turks_slippers', .5, 150)
    for k in range(17): c = ('red', 'pink', 'white')[k % 3 if k % 5 else 0]; W(w, -108 + (k % 6) // 2, y + 2.95 - .0 + .22 * (k // 6) - .55 * (k // 6 == 2) * 0, -89, 's', f'across_felt_{c}', .2, -.35 + .5 * (k % 2)) if k // 6 < 2 else W(w, -109, y + 2.3 + .24 * ((k - 12) // 3), -88, 'e', f'across_felt_{c}', .2, -.3 + .3 * ((k - 12) % 3))
    # the porch in front: things put out to dry, somebody else's chair
    P(w, -122.9, y, -83.55, 'turks_laundry', .7, 0); P(w, -116.6, y, -83.6, 'yard_broom', 1.3, 20); P(w, -113.1, y, -83.6, 'wicker_rocking_chair', 1.25, 10); P(w, -107.8, y, -83.6, 'palm_pot', 1.3); W(w, -118, y + 1.0, -84, 's', 'turks_drape_old', 1.4, .1); W(w, -109, y + 1.2, -84, 's', 'plates', 1.2, -.2)


def twenty_cents(w):
    """The room behind the queue: a bed that sags, a sheet that is wrung out between two visits, a sum that will take ten years."""
    y = G + 1
    for x0, z0, x1, z1 in ((-125, -81, -119, -81), (-125, -75, -119, -75), (-125, -81, -125, -75), (-119, -81, -119, -75)): w.replace(x0, y, z0, x1, y + 6, z1, ('waxed_oxidized_copper', 'waxed_weathered_copper', 'waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'waxed_oxidized_copper_grate'), 'warped_planks'); w.replace(x0, y, z0, x1, y, z1, ('green_terracotta', 'warped_planks'), 'stripped_warped_hyphae')
    P(w, -121.5, y + 5.0, -77.9, 'ceiling_fan', 1.9, 0, 'ceiling'); light(w, -122, y + 3, -78, 9); light(w, -124, y + 2, -77, 7)
    W(w, -124, y + 1.45, -76, 'e', 'calendar', .95, -.0); w.text(-123.86, y + 1.52, -75.5, '还剩\n十年', .7, -90, color='#a02020')
    P(w, -122.2, y, -76.3, 'yard_bucket', .5, 0); bx(w, -121.6, y + .008, -76.1, 'light_blue_stained_glass', (1.4, .012, .7), 8); P(w, -121.0, y, -79.5, 'turks_tabouret', .6); P(w, -121.0, y + .45, -79.5, 'turks_basin', .5, 160); W(w, -121, y + 1.1, -80, 's', 'mirror_oval', .8, .2); W(w, -124, y + 1.5, -80, 's', 'turks_photos', 1.4, .5)
    P(w, -120.2, y, -77.7, 'suitcase', .55, 100); P(w, -121.4, y + .01, -78.4, 'turks_slippers', .42, 30); towel(w, -120, y + 1, -79, 'w', 'white')
    # outside: the old woman, her chair that four men carry, the box, the book
    x, z = -117.15, -77.9; P(w, x, y, z - .25, 'wicker_rocking_chair', 1.35, -90); people.put(w, x - .06, y + .5, z - .25, 'west_matron', yaw=-90, sit=True); P(w, -116.2, y, -78.7, 'turks_tabouret', .62); P(w, -116.2, y + .47, -78.7, 'turks_ledger', .55, -70); P(w, -116.3, y, -77.5, 'gyp_chest', .55, -90)
    for s in (-1, 1): A.slat(w, (-118.0, y, -74.6 + .3 * s - .4), (-117.7, y + 2.5, -75.4 + .3 * s), 'stripped_bamboo_block', .09, .09)
    plate(w, -118, y + 2, -76, 'e', ['欠账：十年', '今晚：六十三', '下一位', ''], 'spruce')


# ------------------------------------------------------------------ the bookshop: no wall left
def bookshop(w):
    y = G + 2
    full = lambda a, b, f: 'bookshelf' if (a * 7 + b * 5) % 4 else S('chiseled_bookshelf', facing=f, slot_0_occupied=True, slot_1_occupied=(a + b) % 2 == 0, slot_3_occupied=True, slot_4_occupied=True, slot_5_occupied=b % 2 == 0)
    for x in range(-114, -108):
        for k in range(4): w.set(x, y + k, -41, full(x, k, 'north'))
    for z in range(-46, -43):
        for k in range(4): w.set(-115, y + k, z, full(z, k, 'east'))
    for z in (-50, -49, -48, -47, -43, -42): w.set(-115, y + 3, z, full(z, 3, 'east'))
    for x in (-112, -111, -110): [w.set(x, y + k, -42, full(x, k + 1, 'north')) for k in range(3 if x == -111 else 4)]
    w.set(-111, y + 3, -42, 'dark_oak_slab[type=bottom]'); plate(w, -113, y + 2, -42, 'n', ['三箱手稿', '不走货运', '坐我旁边', ''], 'spruce', 'purple'); plate(w, -109, y + 2, -42, 'n', ['书可以借', '不还也行', '看完再吵', ''], 'spruce', 'purple')
    # the hill in the middle and the columns that hold up the ceiling
    P(w, -111.45, y, -44.45, 'west_books_hill', 2.1, 25, vr=.9); solid(w, (-112, y, -45), (-111, y, -45), (-112, y, -44), (-111, y, -44)); P(w, -111.5, y + 1.02, -44.6, 'west_books_open', .72, 60)
    P(w, -113.4, y, -46.45, 'west_books_tower', 2.0, 30); P(w, -109.35, y, -47.55, 'west_books_tower_b', 1.45, 90); P(w, -113.35, y + 2.3, -48.4, 'book_stack', .4, 60); P(w, -112.5, y + 1.05, -46.4, 'west_books_open', .72, 170)
    P(w, -112.2, y + .012, -43.0, 'west_pages_floor', 1.7, 20); P(w, -110.0, y + .012, -48.5, 'west_pages_floor', 1.6, 200); P(w, -110.6, y + .9, -45.6, 'west_pages_flight', 2.5, 40)
    # the four who came at six, and have not agreed on anything yet
    people.put(w, -112.95, y, -43.35, 'west_alvaro', yaw=-60); people.put(w, -109.75, y, -43.2, 'west_german', yaw=80, hand='{id:"minecraft:book",count:1}'); people.put(w, -113.0, y, -45.3, 'west_alfonso', yaw=-100, hand='{id:"minecraft:paper",count:1}'); people.put(w, -109.6, y, -45.35, 'west_gabriel', yaw=65)
    F.candles(w, -110, y + 1, -47, 2); light(w, -112, y + 2, -46, 9); light(w, -110, y + 2, -44, 9)
    # the loft: a trunk half packed for a harbour he will miss the moment he arrives
    y = G + 7
    P(w, -109.3, y, -49.2, 'west_books_tower_b', 1.7, 200); W(w, -114, y + .95, -46, 'e', 'photos_a', 1.3, .0)
    P(w, -112.3, y, -43.0, 'gyp_chest', .95, 25); P(w, -111.3, y, -45.6, 'turks_letters', .7, 60); P(w, -112.6, y + .01, -44.7, 'west_pages_floor', 1.6, 70); W(w, -108, y + 1.0, -48, 'w', 'turks_hang_b', 1.6, .0); W(w, -113, y + 1.0, -42, 'n', 'turks_washstand', 1.7, -.1); W(w, -110, y + .9, -42, 'n', 'pegs', 1.3, .2); light(w, -113, y + 2, -49, 9); light(w, -109, y + 2, -44, 8)
    P(w, -111.1, y + 1.06, -41.45, 'turks_wine', .5, 180); P(w, -110.35, y, -44.4, 'suitcase', .6, 60); P(w, -110.2, y, -43.7, 'suitcase', .55, 110)


def bookshop_front(w):
    y = G + 1
    P(w, -118.2, y + .012, -44.4, 'west_pages_floor', 1.9, 40); P(w, -118.1, y + .012, -47.6, 'west_pages_floor', 1.7, 100); P(w, -118.4, y + 1.3, -42.2, 'west_pages_flight', 2.6, 200, vr=.9); P(w, -121.6, y + 3.0, -41.6, 'west_pages_flight', 2.3, 80, vr=.9); P(w, -117.45, y, -51.4, 'west_books_tower_b', 1.5, 90)
    P(w, -117.5, y + 1, -49.5, 'west_books_open', .7, 90)


# ------------------------------------------------------------------ the reader of dreams
def reader(w):
    y = G + 1
    P(w, -122.4, y + 4.95, -45.5, 'west_dream_mobile', 2.0, 20, 'ceiling'); W(w, -121, y + 1.25, -50, 'w', 'west_dream_map', 1.7, -.1); W(w, -124, y + 1.0, -48, 'e', 'turks_hang_e', 2.3, -.1); P(w, -121.8, y + .9, -45.3, 'turks_crystal', .42)
    P(w, -122.7, y + 4.4, -49.2, 'turks_lamp_violet', 1.3, 0, 'ceiling'); P(w, -121.4, y + 4.4, -46.7, 'turks_lamp_blue', 1.2, 0, 'ceiling'); light(w, -123, y + 2, -50, 9); light(w, -121, y + 2, -47, 10)
    P(w, -122.75, y, -49.9 + 1.3, 'turks_tabouret_b', .62); P(w, -122.75, y + .47, -48.6, 'turks_samovar', .55, 60); P(w, -121.45, y, -47.6 - .6, 'turks_cushions', .8, 200); W(w, -121, y + 1.0, -45, 'w', 'turks_hand', 1.0, .0); W(w, -124, y + 3.1, -50, 'e', 'turks_herbs', 1.4, .2)
    # a client at work: what he sees swims over him
    dream(w, -123.5, y + .16, -49.15, 'townsman_a', 270); P(w, -123.4, y + 2.1, -50.6, 'flying_carpet', .9, 200); pb.put(w, -123.0, y + 1.6, -49.9, 'fish_tropical', 120, .28); pb.put(w, -123.9, y + 1.85, -50.0, 'fish_tropical_red', 200, .22)
    w.emit(-123.4, y + 1.7, -50.2, 'end_rod', (.4, .3, .5), .0, 1, 24, 12)


# ------------------------------------------------------------------ tailor, attic, cobbler
def tailor(w):
    y = G + 2
    people.put(w, -115.6, y, -32.9, 'west_tailor', yaw=-55); w.set(-115, y, -32, 'spruce_slab'); people.put(w, -114.5, y + .5, -31.5, 'soldier', yaw=125, hand=False, hat=False)
    P(w, -115.2, y, -36.4, 'turks_dummy_suit', 1.75, -30); P(w, -114.5, y, -35.2, 'turks_dummy_bride', 1.7, -60); P(w, -118.6, y, -35.6, 'turks_rolls', 1.2, 40); P(w, -117.7, y + 1.05, -31.35, 'turks_bolts_a', .7, 10)
    P(w, -116.6, y + .012, -34.3, 'across_tape', 1.0, 0); P(w, -119.35, y, -31.7, 'turks_boxes', .9, -70); W(w, -120, y + 2.5, -34, 'e', 'turks_portraits', 1.2, .0); P(w, -117.0, y, -31.1, 'turks_laundry', .55, 0); P(w, -119.0, y + 3.45, -32.6, 'turks_lamp_amber', 1.2, 0, 'ceiling')
    P(w, -115.5, y, -33.9, 'yard_basket_linen', .55, 60); light(w, -116, y + 2, -35, 9); light(w, -118, y + 2, -31, 9)


def attic(w):
    y = G + 7
    P(w, -115.4, y, -36.4, 'west_books_tower', 1.7, 40); P(w, -116.6, y + .012, -34.9, 'west_pages_floor', 1.9, 10); P(w, -115.3, y + .012, -31.6, 'across_papers', 1.0, 40); P(w, -114.2, y + 1.9, -32.5, 'west_pages_flight', 1.6, 120)
    W(w, -120, y + 1.0, -35, 'e', 'photos_b', 1.2, .0); W(w, -117, y + 1.15, -30, 'n', 'turks_mandolin', 1.1, .8); P(w, -119.35, y, -32.0, 'turks_gramophone_blue', .75, -50); P(w, -116.3, y, -30.6, 'turks_wine', .6, 180); W(w, -120, y + 1.0, -31, 'e', 'turks_opera', 1.1, .45); P(w, -118.6, y + .01, -35.0, 'shoes_a', .8, 30)
    P(w, -116.9, y, -31.0, 'south_bones', .5, 30); light(w, -115, y + 2, -36, 8)


def cobbler(w):
    y = G + 1
    people.put(w, -108.45, y + .5, -29.5, 'west_cobbler', yaw=95, sit=True); P(w, -109.0, y, -30.7, 'turks_last', .7, 40); P(w, -106.6, y, -31.4, 'turks_boots', 1.0, -70); P(w, -107.8, y + .01, -30.6, 'shoes_a', .9, 60); P(w, -109.55, y + 1.05, -29.35, 'turks_pumps', .35, 60); W(w, -106, y + .95, -30, 'w', 'turks_toolboard', 1.4, -.1); P(w, -107.5, y + .01, -29.6, 'across_shavings', .8, 10)
    stool(w, -106.4, y, -29.95); people.put(w, -106.45, y + .5, -30.0, 'soldier', yaw=70, sit=True, hand=False); light(w, -107, y + 3, -30, 9)
    # the shoes of people who did not come back stand in line, the left ones still looking at the door
    for k in range(4): P(w, -108.7 + .55 * k, y, -33.55, 'across_boots', .42, 180 + (k * 37) % 30 - 15)
    P(w, -106.45, y, -35.8, 'shoes_c', .9, 40); P(w, -108.4, y, -35.2, 'shoes_b', 1.0, 200); P(w, -108.2, y + 3.9, -36.4, 'turks_herbs', 1.3, 0, 'ceiling'); W(w, -110, y + 2.2, -36, 'e', 'photos_a', 1.0, .0); W(w, -106, y + 1.3, -36, 'w', 'turks_pots', 1.4, .2); light(w, -108, y + 2, -35, 8)


# ------------------------------------------------------------------ ice, pills
def ice(w):
    y = G + 2; x0, x1 = -103, -98
    # whole walls in one colour, a counter to buy from
    for i, s in enumerate(('smooth_quartz', 'pink_terracotta', 'pink_terracotta', 'white_terracotta', 'light_blue_glazed_terracotta')): w.fill(-104, y + i, -34, -104, y + i, -29, s)
    w.fill(-103, y, -32, -101, y, -32, 'smooth_quartz'); bx(w, -101.5, y + 1, -31.5, 'cherry_planks', (3.1, .08, 1.1)); P(w, -102.6, y + 1.08, -31.5, 'sb_ices', .8, 0); P(w, -100.7, y + 1.08, -31.5, 'turks_jars', .7, 10); P(w, -101.7, y + 1.08, -31.6, 'turks_register', .5, 0)
    F.table_round(w, -99, y, -30, 'pale_oak', None, 16, 14); chairs(w, -99, y, -29, 'n', 'bentwood'); P(w, -98.5, y + .88, -29.6, 'turks_vase_mixed', .4); P(w, -98.4, y + .88, -32.75, 'drinks_tray', .42, 30)
    W(w, -103, y + 1.2, -32, 'e', 'plates', 1.5, .0); W(w, -103, y + 1.1, -30, 'e', 'photos_b', 1.2, .0); W(w, -103, y + 2.4, -31, 'e', 'across_garland_b', 2.4, .0); P(w, -100.0, y + 4.6, -30.4, 'turks_lamp_blue', 1.3, 0, 'ceiling')
    # behind: the flower that was frozen in by mistake
    P(w, -98.6, y + 2.0, -37.55, 'sb_ice_flower', .62, 200); P(w, -99.5, y, -36.5, 'sb_ice_tub', .9, 30); P(w, -100.4, y + .01, -36.6, 'across_shavings', .8, 0)


def doctor(w):
    y = G + 2
    people.put(w, -101.6, y + .5, -41.55, 'worker', yaw=180, sit=True, hand=False, hat=False); people.put(w, -100.2, y + .5, -41.55, 'worker_woman', yaw=170, sit=True, hand=False); people.put(w, -102.4, y, -43.2, 'child_girl', yaw=-120)
    W(w, -101, y + 1.1, -44, 's', 'calendar', .9, -.4); W(w, -102, y + 1.2, -44, 's', 'photos_b', 1.1, -.4); W(w, -99, y + 1.3, -44, 's', 'turks_portraits', 1.1, .3); W(w, -99, y + 1.0, -42, 'n', 'barometer', 1.0, .2); P(w, -98.0, y + .01, -43.3, 'voucher', .6, 40); W(w, -98, y + 1.0, -43, 'w', 'pegs', 1.1, .3)
    # consulting room
    P(w, -101.0, y, -48.6, 'turks_screen', 1.9, 90)
    for k in range(5): P(w, -97.8, y + 1.05, -47.95 + .25 * k, f'across_jar{k}', .22, 90) if k in (0, 4) else None
    w.set(-100, y, -51, 'smooth_quartz'); P(w, -99.5, y + 1, -50.5, 'lab_glass', .7, 0); P(w, -99.0, y + .01, -49.2, 'voucher', .5, 200); W(w, -98, y + 1.2, -50, 'w', 'calendar', .8, .1)
    for k in range(6): P(w, -102.35 + .32 * (k % 3), y, -45.75 - .28 * (k // 3), f'across_jar{k}', .26, 180)
    people.put(w, -99.6, y, -48.0, 'nun', yaw=-60); light(w, -102, y + 2, -50, 9)
    pc = [(x + .5, y + .015, z + .5) for x, z in ((-102, -49), (-100, -47))]; [thing(w, a, b, c, 'light_blue_dye', .22, 40) for a, b, c in pc]


FIRST = [catarino, catarino_front, gallery, twenty_cents, bookshop, bookshop_front, reader, tailor, attic, cobbler, ice, doctor]


# ------------------------------------------------------------------ Hotel de Jacob
def hotel_down(w):
    y = G + 2
    # lobby
    W(w, -140, y + 1.0, -45, 's', 'rw_mailrack', 1.0, .0); W(w, -145, y + 1.2, -44, 'e', 'telephone_wall', .8, -.2); P(w, -140.6, y + 1.08, -43.5, 'turks_vase_red', .45); P(w, -139.6, y, -44.4, 'turks_birdstand', 1.5, 30); P(w, -141.9, y + 1.08, -43.6, 'turks_register', .5, 0)
    P(w, -144.4, y, -37.6, 'armchair_red', 1.0, 180); people.put(w, -144.4, y + .42, -37.75, 'west_lawyer', yaw=180, sit=True); P(w, -143.3, y + .01, -38.3, 'across_papers', .7, 40); W(w, -145, y + .95, -41 + 3, 'e', 'barometer', .9, -.0)
    P(w, -141.7, y, -37.6, 'suitcase', .6, 170); W(w, -140, y + 2.0, -38, 'n', 'photos_b', 1.0, .0); P(w, -144.6, y, -40.0, 'umbrella_closed', .95, 30); P(w, -144.4, y, -40.2, 'umbrella_closed', .9, 70)
    for x, z in ((-142, -44), (-144, -41), (-141, -39), (-143, -39)): light(w, x, y + 2, z, 11)
    # court: heron, lamps on a string, the lady of room three
    pb.put(w, -136.35, y - .25, -40.45, 'heron_white', 60); people.put(w, -133.62, y + .5, -42.55, 'fat_matron', yaw=90, sit=True, hand=False)
    P(w, -136.5, y + 4.9, -43.6, 'sb_farolillos', 3.2, 0, 'ceiling', vr=.8); P(w, -136.5, y + 4.9, -38.5, 'sb_farolillos', 3.2, 0, 'ceiling', vr=.8); light(w, -137, y + 3, -43, 12); light(w, -136, y + 3, -39, 12)
    for x, z, n in ((-138, -39, 'fern'), (-135, -43, 'azalea_bush'), (-138, -43, 'potted')): n != 'potted' and w.name(x, y, z).endswith('_slab') and bx(w, x + .5, y + .5, z + .5, f'potted_{n}', 1.1)
    # office: umbrellas and husbands left behind, accounts in two languages
    W(w, -143, y + 1.55, -47, 'n', 'turks_portraits', 1.4, .0); W(w, -141, y + 1.5, -47, 'n', 'calendar', .8, .2); P(w, -142.9, y + 1.06, -46.5, 'adding_machine', .5, 180); P(w, -140.9, y + .01, -48.8, 'across_papers', .9, 10)
    P(w, -143.9, y, -49.4, 'turks_tabouret_c', .65); P(w, -143.9, y + .48, -49.4, 'turks_tray', .55, 20); P(w, -140.5, y, -47.9, 'turks_rolls', 1.0, 0); [P(w, -145.0 + .5 + .16 * k, y, -48.95 + .1 * (k % 2), 'umbrella_closed', .9, 50 * k, pitch=6 - 4 * k) for k in range(4)]; light(w, -142, y + 2, -49, 10)
    # writing room
    people.put(w, -143.45, y + .5, -33.5, 'townswoman_a', yaw=90, sit=True, hand=False); P(w, -144.5, y + 1.06, -34.4, 'turks_letters', .5, 90); P(w, -143.6, y + .01, -32.2, 'across_papers', .8, 70); P(w, -141.4, y, -35.55, 'turks_vitrine_scent', 1.8, 0); P(w, -140.4, y, -31.2, 'turks_music_stand', 1.3, 200); P(w, -140.5, y + 1.42, -29.6, 'turks_vase_white', .4); P(w, -139.6, y, -30.4, 'turks_cello', 1.25, 60)
    W(w, -145, y + 1.1, -33, 'e', 'photos_a', 1.0, .0); P(w, -144.7, y, -35.5, 'rw_mailbag', .9, 110); light(w, -144, y + 2, -31, 10); light(w, -141, y + 2, -35, 10)


def pool_room(w):
    y = G + 2
    people.put(w, -137.35, y + .5, -34.5, 'soldier', yaw=-90, sit=True, hand=False, hat=False); people.put(w, -137.35, y + .5, -31.6 - .9, 'west_veteran', yaw=-90, sit=True); P(w, -136.7, y, -30.3, 'yard_rifles', 1.0, 160); W(w, -134, y + 1.1, -36, 's', 'rw_clock', .8, .6)
    W(w, -138, y + 1.4, -33, 'e', 'photos_b', 1.2, .0); W(w, -138, y + 1.3, -36, 'e', 'turks_opera', 1.0, .0); W(w, -135, y + 1.2, -30, 'n', 'turks_mirror', 1.5, .0); W(w, -131, y + 1.3, -30, 'n', 'fish_trophy', 1.5, .3); P(w, -129.3, y, -31.2, 'turks_tabouret', .7); pb.put(w, -129.3, y + .52, -31.2, 'dominoes', 40, .22)
    stool(w, -128.6, y, -31.8); stool(w, -129.9, y, -30.4); people.put(w, -128.6, y + .5, -31.8, 'townsman_b', yaw=60, sit=True); P(w, -128.4, y, -29.7, 'yard_churn', .8)
    P(w, -136.9, y + 3.95, -34.6, 'turks_lamp_green', 1.2, 0, 'ceiling'); P(w, -129.9, y + 3.45, -34.2, 'turks_lamp_green', 1.1, 0, 'ceiling')
    for x, z in ((-137, -35), (-130, -35), (-137, -31), (-130, -31), (-134, -31), (-134, -36)): light(w, x, y + 2, z, 11)


def dining(w):
    y = G + 2
    W(w, -132, y + 1.6, -39, 'e', 'plates', 1.6, .0); W(w, -132, y + 1.2, -44, 'e', 'photos_a', 1.2, .1); W(w, -128, y + 1.0, -43, 'w', 'turks_hang_b', 2.0, .3); W(w, -130, y + 1.5, -45, 's', 'turks_wall_clock', 1.0, .0); W(w, -129, y + 1.5, -38, 'n', 'plates', 1.6, .3)
    P(w, -129.5, y + 3.9, -42.0, 'turks_chandelier', 1.4, 20, 'ceiling'); w.set(-130, y + 3, -42, 'air'); light(w, -130, y + 2, -42, 14); light(w, -130, y + 2, -39, 11); light(w, -131, y + 2, -45, 10)
    people.put(w, -130.5, y + .5, -43.45, 'townsman_a', yaw=0, sit=True, hat=False); people.put(w, -128.5, y + .5, -40.55, 'gaston', yaw=180, sit=True); P(w, -130.0, y + 1.06, -42.1, 'turks_wine', .42, 30); P(w, -128.9, y + 1.06, -41.9, 'bread_basket', .4, 80); P(w, -131.6, y, -37.6, 'yard_churn', .8)
    chairs(w, -132, y, -42, 'e', 'bentwood'); chairs(w, -128, y, -42, 'w', 'bentwood')


def hotel_kitchen(w):
    y = G + 2
    people.put(w, -130.4, y, -48.6, 'worker_woman', yaw=-150, hat=False, hand=False); W(w, -132, y + 1.5, -47, 'e', 'turks_pots', 1.6, .3); P(w, -131.5, y + 3.9, -49.2, 'yard_onions', .9, 0, 'ceiling'); P(w, -130.0, y, -46.45, 'yard_basket_eggs', .5, 0); P(w, -130.9, y, -46.5, 'yard_panela', .6, 180); W(w, -130, y + 1.4, -47, 'n', 'turks_herbs', 1.3, .0)
    P(w, -131.5, y + 1.05, -49.5, 'yard_jars', .7, 40); P(w, -128.6, y + 1.02, -46.7, 'yard_dough', .55, 90); F.sack(w, -131.6, y, -48.9, 'rice', .8); light(w, -131, y + 2, -48, 11); light(w, -129, y + 2, -49, 11)


def hotel_gallery(w):
    y = G + 7
    # shoes in front of every door, waiting to be cleaned; one pair has been waiting for forty years
    for k, (x, z, n, s_) in enumerate(((-138.55, -47.0, 'turks_slippers', .42), (-138.55, -41.9, 'across_boots', .4), (-138.55, -35.9, 'turks_pumps', .36), (-133.5, -41.9, 'across_boots', .38), (-133.5, -35.9, 'turks_slippers', .4), (-133.5, -31.0, 'turks_pumps', .34))): P(w, x, y, z, n, s_, 90 if x < -136 else -90)
    P(w, -133.55, y, -47.0, 'turks_tray', .5, -90); P(w, -133.75, y, -46.4, 'turks_letters', .5, -60)
    people.put(w, -138.2, y, -39.6, 'west_ironer', yaw=150); P(w, -138.7, y, -38.75, 'yard_basket_linen', .6, 20)
    W(w, -139, y + 1.2, -46, 'e', 'photos_a', 1.2, .2); W(w, -139, y + 1.1, -39, 'e', 'turks_hang_c', 1.8, .2); W(w, -134, y + 1.1, -40, 'w', 'turks_hang_d', 1.8, .2); W(w, -134, y + 1.2, -45, 'w', 'turks_portraits', 1.4, .0); W(w, -138, y + 1.1, -50, 's', 'turks_mirror', 1.5, .0)
    P(w, -138.6, y, -50 + .6, 'palm_pot', 1.4); P(w, -139.0 + .45, y, -44.5, 'palm_pot', 1.3); P(w, -133.4, y, -38.4, 'palm_pot', 1.3)
    # upper hall
    W(w, -134, y + 1.1, -34, 'w', 'barometer', 1.0, .5); P(w, -138.5, y, -30.9, 'turks_longcase', 1.9, -90); W(w, -134, y + 1.2, -30, 'w', 'photos_b', 1.1, -.2); P(w, -133.7, y, -35.3, 'macaw_perch', 1.4, 90)
    light(w, -137, y + 2, -31, 10); light(w, -138, y + 2, -50, 9)


def hotel_rooms(w):
    y = G + 7
    # 1 saints: straw, one crate open, an angel nobody ordered
    P(w, -144.6, y + .01, -47.3, 'across_shavings', 1.0, 20); P(w, -142.6, y + .01, -48.4, 'across_shavings', .9, 80); P(w, -143.0, y, -46.45, 'turks_crate_toys', .6, 180); pb.put(w, -143.9, y + 3.35 - .95, -49.35, 'censer', 0); W(w, -145, y + 1.2, -48, 'e', 'turks_necklaces', 1.3, .0); W(w, -141, y + 1.0, -48 + 1, 'w', 'pegs', 1.1, -.2); P(w, -140.6, y, -48.9, 'suitcase_gypsy', .7, 90)
    pb.put(w, -141.4, y + 1, -46.35, 'candelabra', 180)
    # 2 Mr Herbert: a balloon asleep, a banana under examination
    P(w, -143.85, y, -44.15, 'west_balloon_bag', 2.25, 0, vr=.8); P(w, -140.45, y + 1.05, -44.55, 'microscope', .42, 20); W(w, -141, y + 1.2, -42, 'w', 'sb_chart', 1.2, .1); P(w, -142.4, y + .01, -43.2, 'across_papers', .8, 0); P(w, -142.6, y, -40.6, 'trunk_stack', 1.0, 180); P(w, -140.6, y, -40.6, 'theodolite', 1.35, 160)
    # 3 the French lady
    P(w, -143.4, y + 1.06, -34.5, 'turks_perfumes', .55, 180); P(w, -142.9 - .1, y + 1.06, -34.45, 'turks_powder', .28, 180); P(w, -140.7, y, -35.2, 'turks_dummy_dress', 1.6, 120); P(w, -142.3, y, -38.55, 'turks_boxes', .9, 0); P(w, -143.6, y + .01, -36.7, 'turks_pumps', .34, 140); W(w, -141, y + 1.0, -38, 'w', 'turks_scarves', 1.4, .0); W(w, -142, y + 1.75, -39, 's', 'photos_a', 1.0, -.1); P(w, -142.7, y + 3.45, -38.2, 'turks_lamp_red', .9, 0, 'ceiling')
    # 4 the surveyor
    P(w, -143.6, y, -30.7, 'theodolite', 1.4, 60); P(w, -141.6, y, -31.6, 'turks_rolls', 1.1, 0); W(w, -145, y + 1.1, -31, 'e', 'sb_chart', 1.4, .0); W(w, -141, y + 1.1, -31 + 0, 'w', 'pegs', 1.1, .3); P(w, -142.3, y + .01, -31.7, 'across_tape', 1.0, 20); P(w, -144.3, y, -31.0, 'across_boots', .4, 30); W(w, -144, y + 1.5, -33, 's', 'calendar', .7, -.2); P(w, -141.5, y + .01, -30.4, 'across_papers', .8, 0); pa.put(w, -140.45, y + 1.06, -32.6, 'sextant', 20)
    # 5 the guest nobody has seen: forty years of calendars, one cup still warm
    for k, (x, sh) in enumerate(((-132, .1), (-131, .1), (-130, .1))): W(w, x, y + 1.35 - .1 * (k % 2), -47, 'n', 'calendar', .72, sh)
    P(w, -131.5, y, -49.4, 'turks_tabouret_c', .68); pb.put(w, -131.5, y + .5, -49.4, 'chess_board', 0, .26); P(w, -127.6, y, -47.6, 'turks_letters', .6, 0); P(w, -130.6, y + .01, -47.7, 'across_papers', .8, 60); pa.put(w, -128.3, y + .95, -49.35, 'coffee_cup', 0); w.emit(-128.3, y + 1.15, -49.35, 'white_smoke', (.02, .02, .02), .003, 1, 16, 10); W(w, -128, y + 1.3, -47, 'w', 'turks_mirror', 1.2, .0)
    # 6 the travelling dentist, and the man who had been well until this morning
    for x in range(-132, -127):
        for z in range(-45, -40): w.is_air(x, y, z) and w.set(x, y, z, 'white_carpet' if (x + z) % 2 else 'light_blue_carpet')
    people.put(w, -129.45, y + .62, -42.5, 'townsman_b', yaw=90, sit=True); people.put(w, -130.25, y + .06, -41.75, 'west_dentist', yaw=-140); P(w, -131.4, y + .06, -43.3, 'south_drill', 1.4, 60); P(w, -128.6, y + 1.06, -44.35, 'south_teeth', .45, 0); W(w, -128, y + 1.1, -44, 'w', 'photos_b', 1.0, .0); W(w, -132, y + 1.3, -41, 'e', 'turks_portraits', 1.0, .0); P(w, -127.7, y + .06, -40.7, 'yard_bucket', .45); P(w, -131.4, y + 3.45, -44.6, 'turks_lamp_amber', .9, 0, 'ceiling')
    # 7 the cockfighter
    P(w, -131.6, y, -36.1, 'vil_rooster_basket', .8, 40); P(w, -128.5, y, -36.6, 'yard_feed', .8, 90); W(w, -132, y + 1.3, -38, 'e', 'turks_scarves', 1.2, .4); W(w, -128, y + 1.2, -36, 'w', 'photos_a', 1.2, .1); P(w, -129.9, y + 1.02, -34.45, 'yard_pesos', .4, 180); [thing(w, -131 + .7 * k, y + .02, -37.2 + .5 * (k % 3), 'feather', .35, 70 * k) for k in range(5)]; W(w, -130, y + 1.3, -39, 's', 'rw_wreath', .9, .1)
    # 8 ten lawyers, one suit: today's turn is at the mirror
    P(w, -130.4, y + 1.05, -29.45, 'west_beards', .85, 180); W(w, -129, y + .02, -30, 'n', 'turks_mirror', 1.75, .3); people.put(w, -128.95, y, -31.1, 'west_lawyer', yaw=0, hat=False); P(w, -131.7, y, -31.3, 'yard_letters', .7, 60); W(w, -128, y + 1.2, -31, 'w', 'rw_decree', .9, .4); P(w, -130.4, y + .01, -31.4, 'across_papers', .9, 30); P(w, -131.8, y + 1.05, -29.5, 'turks_ledger', .45, 170); W(w, -132, y + 1.2, -30, 'e', 'photos_b', .9, .0)


def hotel_roof(w):
    y = G + 12
    F.dovecote(w, -131, y, -48, 'spruce', 3); P(w, -141.3, y, -49.4, 'turks_divan_old', 2.2, 0); P(w, -139.6, y, -49.0, 'turks_tabouret_c', .7); P(w, -139.6, y + .5, -49.0, 'turks_tray', .55); people.put(w, -133.2, y, -42.0, 'child_boy', yaw=-70); P(w, -144.4, y, -46.0, 'yard_basket_linen', .7, 0); people.put(w, -143.6, y, -45.9, 'worker_woman', yaw=170, hat=False, hand=False)
    P(w, -140.0, y, -35.8, 'turks_broom', 1.0, 30); P(w, -136.9, y, -30.2, 'palm_pot', 1.5); P(w, -133.4, y, -30.0, 'palm_pot', 1.3); P(w, -127.6, y, -44.6, 'yard_washtub', .9, 60); P(w, -145.3, y, -39.6, 'sb_barrow', 1.4, 100)
    P(w, -143.6, y, -32.5, 'turks_cushions', .8, 0)


# ------------------------------------------------------------------ treasury, laundry, telegraph, priest
def treasury(w):
    y = G + 2
    # the hall: dust, the queue that was here, the ball that came in without a number
    P(w, -100.4, y, -70.3, 'turks_register', .9, 30); P(w, -104.6, y + .01, -65.0, 'across_papers', 1.1, 20); P(w, -103.4, y + .01, -68.0, 'across_papers', 1.0, 100); P(w, -101.2, y + .01, -67.2, 'yard_pesos', .7, 10)
    hat(w, -101.0, y + .02, -66.4, 'hat_panama', 40); hat(w, -103.0, y + .02, -64.4, 'hat_straw', 100); thing(w, -102.3, y + .02, -64.8, 'leather_boots', .45, 30); W(w, -103, y + 2.9, -71, 's', 'rw_clock', 1.0, 1.0); w.emit(-102.5, y + 3.5, -63, 'white_ash', (3, 2, 3), .01, 1, 10, 36)
    # behind the grille
    P(w, -108.6, y, -67.4, 'yard_letters', .7, -90); P(w, -107.5 + .02, y + 1.0, -62.2, 'turks_ledger', .5, 90); P(w, -108.4, y + .01, -62.8, 'across_papers', .9, 0); W(w, -109, y + 1.2, -60, 'e', 'calendar', 1.0, .0); P(w, -108.7, y, -58.6, 'file_cabinet', 1.3, 90); W(w, -109, y + 1.0, -64, 'e', 'rw_mailrack', 1.3, .0); light(w, -109, y + 2, -61, 9)
    # strong room: the nail has a guard of honour
    P(w, -112.4, y, -65.4, 'turks_sacks', 1.4, 180); P(w, -115.4, y, -65.5, 'iron_safe', 1.0, 180); W(w, -117, y + 1.4, -69, 'e', 'photos_b', 1.1, .0); W(w, -112, y + 1.2, -65, 'n', 'rw_decree', .9, .0); [w.set(x, y, z, 'candle[candles=1,lit=true]') for x, z in ((-115, -68), (-113, -68))]
    w.set(-111, y + 3, -65, 'cobweb'); w.set(-117, y + 3, -71, 'cobweb'); P(w, -114.6, y + .01, -70.0, 'across_scatter_small', .8, 30)
    # accountant: three sets of books and one that adds up
    P(w, -116.45, y + 1.06, -59.95, 'adding_machine', .5, -90); P(w, -111.6, y, -61.2, 'west_books_tower', 1.4, 60); W(w, -112, y + 1.1, -58, 'n', 'calendar', .9, .0); P(w, -115.4, y + .01, -58.7, 'across_papers', .9, 40); P(w, -112.4, y, -58.6, 'armchair_green', 1.0, 160); W(w, -115, y + 1.2, -63, 's', 'photos_a', 1.1, -.5); W(w, -111, y + 1.3, -62 + 1, 'w', 'turks_wall_clock', .9, .3); light(w, -112, y + 2, -62, 10); light(w, -116, y + 2, -58, 9)


def laundry(w):
    y = G + 1
    people.put(w, -138.6, y, -62.3, 'west_ironer', yaw=0); people.put(w, -140.0, y, -69.2, 'worker_woman', yaw=140, hat=False, hand=False)
    P(w, -140.55, y + 1.06, -60.6, 'yard_iron', .4, 60); P(w, -141.4, y, -62.6, 'yard_basket_linen', .8, 90); P(w, -141.3, y, -63.8 + .2, 'turks_laundry', .8, 90); P(w, -139.6, y, -59.4, 'yard_basket_linen', .75, 20); P(w, -136.0, y, -58.5, 'turks_laundry', .75, 0); P(w, -133.6, y, -61.0 + .2, 'yard_linen', .6, 90); W(w, -142, y + 1.1, -63, 'e', 'turks_drape_white', 1.6, .0); W(w, -133, y + 1.3, -60, 'w', 'turks_drape_white', 1.5, .2); W(w, -142, y + 1.0, -58, 'e', 'calendar', .9, .1)
    A.rope(w, (-142, y + 3.5, -59.2), (-132, y + 3.5, -58.8), .25, 'white_wool', .03, 4)
    for k, (n, c) in enumerate((('leather_chestplate', 0xf4f0e6), ('leather_leggings', 0x7f9fc0), ('leather_chestplate', 0x7c7a4c), ('leather_chestplate', 0xe8d8e0), ('leather_leggings', 0xd8c8a0), ('leather_chestplate', 0x141418))): coat(w, -141.0 + 1.5 * k, y + 2.95 - .08 * (k % 2), -59.0, c, 0, .8, n)
    W(w, -134, y + 1.1, -65, 's', 'photos_a', 1.1, .2); light(w, -140, y + 2, -63, 11); light(w, -134, y + 2, -59, 11)
    # the boiling room
    P(w, -137.4, y, -67.6 + .3, 'yard_washtub', 1.1, 30); P(w, -134.4, y, -67.5, 'rw_washtub', 1.1, 200); P(w, -139.6, y, -67.0, 'yard_soap', .7, 0); P(w, -133.5, y, -70.2, 'yard_basket_linen', .8, 60); P(w, -141.4, y, -70.4, 'yard_bucket', .55); P(w, -135.4, y, -70.6, 'yard_bucket', .5, 40); W(w, -140, y + 1.2, -67, 'n', 'turks_drape_white', 1.6, .0); W(w, -138, y + 2.2, -72, 's', 'turks_pots', 1.5, .3); W(w, -142, y + 1.4, -68, 'e', 'turks_herbs', 1.3, .2); P(w, -133.4, y, -67.4, 'yard_broom', 1.3, 0)
    light(w, -140, y + 2, -70, 11); light(w, -134, y + 2, -68, 11); w.emit(-137.5, y + 1.2, -68.5, 'cloud', (.4, .1, .4), .01, 1, 12, 20)
    # yard: everybody's secrets on four lines
    P(w, -123.5, y, -68.5, 'yard_basket_linen', .8, 10); P(w, -128.4, y, -69.3, 'yard_washtub', 1.1, 60); P(w, -121.6, y, -61.8, 'sb_barrow', 1.5, 200); people.put(w, -124.6, y, -61.6, 'townswoman_b', yaw=160, hat=False); P(w, -124.9, y + .01, -69.0, 'yard_soap', .5, 100); P(w, -130.4, y, -62.6, 'wicker_rocking_chair', 1.25, -70)


def telegraph(w):
    y = G + 2
    W(w, -135, y + 1.1, -87, 'w', 'rw_mailrack', 1.4, .0); P(w, -140.6, y, -84.6, 'rw_mailbag', .9, 120); P(w, -139.7, y, -84.4, 'rw_mailbag_b', .8, 170); P(w, -140.5, y + 1.02, -87.5, 'rw_telegram', .5, 30); P(w, -138.9, y + .01, -85.6, 'across_tape', 1.3, 30); P(w, -136.2, y + .01, -85.1, 'across_tape', 1.1, 120); P(w, -135.6, y + .01, -86.9, 'rw_telegram', .5, 200); P(w, -136.5, y + 1.06, -87.35, 'telephone', .45, 0)
    W(w, -141, y + 1.0, -84, 'e', 'barometer', .9, .0); W(w, -141, y + 1.3, -85 - 2, 'e', 'photos_b', 1.0, .0); P(w, -136.0, y, -84.6, 'wicker_rocking_chair', 1.2, 140); light(w, -136, y + 2, -87, 11)
    # his room: thirty years of a correct proposal
    W(w, -141, y + 1.0, -80, 'e', 'photos_a', 1.1, .0); P(w, -136.0, y, -81.4, 'turks_washstand', 1.7, 0); P(w, -134.75, y, -77.6, 'bedside_dark', .75, -90); P(w, -134.75, y + .72, -77.7, 'turks_letters', .45, 200); P(w, -134.7, y + .72, -77.4, 'oil_lamp', .5); light(w, -135, y + 1, -78, 9)
    P(w, -136.9, y + .01, -79.6, 'across_boots', .4, 200); pb.put(w, -138.1, y + 1.75, -81.93, 'sabre', 0); W(w, -138, y + 1.1, -82, 's', 'sb_chart', 1.2, .0); P(w, -137.3, y, -77.6, 'suitcase', .6, 170); light(w, -140, y + 2, -79, 9)
    # court
    P(w, -131.2, y, -87.0, 'yard_can', .5, 40); P(w, -130.6, y, -78.6, 'turks_tabouret_b', .7); P(w, -130.6, y + .5, -78.6, 'turks_tray', .55)


def priest(w):
    y = G + 2
    P(w, -78.0 + .6, y + 1.06, -70.2, 'west_books_open', .62, -90); P(w, -74.0, y, -68.75, 'west_books_tower', 1.5, 30); P(w, -73.3, y + .012, -70.4, 'west_pages_floor', 1.4, 60); W(w, -72, y + 1.25, -71, 'w', 'photos_b', 1.0, .0); pb.put(w, -72.5, y + 2.9, -72.4, 'censer', 0); chairs(w, -77, y, -71, 'w', 'velvet', 'dark_oak', seat='purple')
    F.rug(w, -76, -71, -74, -70, y, 'persian'); people.put(w, -73.2, y, -69.7, 'townswoman_a', yaw=60); w.emit(-75.4, y + .1, -70.9, 'end_rod', (.25, .02, .25), .0, 1, 14, 12); light(w, -74, y + 2, -72, 11); light(w, -78, y + 2, -70, 10)
    # bedroom
    W(w, -70, y + 1.2, -72, 'e', 'turks_portraits', 1.1, .0); W(w, -68, y + 1.5, -73, 's', 'calendar', .8, .0); P(w, -66.55, y, -72.5, 'bedside_dark', .7, 0); P(w, -66.55, y + .68, -72.5, 'turks_wine', .4, 0); P(w, -69.4, y + .01, -70.4, 'turks_slippers', .4, 30); hen(w, -67.6, y, -72.7, 150); [thing(w, -68.9 + .6 * k, y + .02, -72.6 + .4 * (k % 2), 'feather', .3, 60 * k) for k in range(3)]; light(w, -69, y + 2, -72, 8)
    # kitchen
    W(w, -76, y + 1.3, -78, 'w', 'turks_pots', 1.3, .0); W(w, -78, y + 1.3, -77, 'n', 'plates', 1.6, .2); P(w, -78.0, y + 3.9, -80.3, 'yard_onions', .9, 0, 'ceiling'); P(w, -79.6, y, -78.4, 'yard_churn', .8); W(w, -80, y + 2.0, -80 + 1, 'e', 'turks_herbs', 1.2, .0); light(w, -79, y + 2, -78, 10); light(w, -77, y + 2, -80, 10)
    # Peter, Paul and a third who has not yet been christened
    P(w, -79.4, y, -85.3, 'yard_feed', .9, 90); P(w, -78.9, y, -83.0, 'vil_rooster_basket', .8, 160); W(w, -80, y + 1.2, -85, 'e', 'turks_scarves', 1.3, .0); W(w, -76, y + 1.2, -85, 'w', 'photos_a', 1.2, .0); pb.put(w, -76.8, y, -84.0, 'cockpit_scale', 200, .6); [thing(w, -79.5 + .7 * k, y + .02, -84.2 + .8 * (k % 3) - .6, 'feather', .32, 50 * k) for k in range(5)]; W(w, -78, y + 1.6, -83, 'n', 'rw_wreath', .9, .8); light(w, -79, y + 2, -86, 9)


SECOND = [hotel_down, pool_room, dining, hotel_kitchen, hotel_gallery, hotel_rooms, hotel_roof, treasury, laundry, telegraph, priest]


# ------------------------------------------------------------------ school and barracks, both at once
def school(w):
    y = G + 2
    # gate
    P(w, -82.6, y, -10.0, 'yard_saddle', 1.2, 60); P(w, -80.4, y, -10.4, 'yard_rifles', 1.0, -80); W(w, -83, y + 1.3, -11, 'e', 'rw_decree', .9, .0); W(w, -80, y + 1.2, -11, 'w', 'pegs', 1.2, .1); P(w, -81.5, y + 4.6, -16.0, 'gyp_bell', .8, 0, 'ceiling'); W(w, -80, y + 1.6, -15, 'w', 'rw_decree', .8, .2)
    # classroom: the lesson of the day is left and right
    people.put(w, -94.1, y, -15.0, 'officer', yaw=-75, hand=False); people.put(w, -89.45, y + .5, -15.5, 'soldier', yaw=90, sit=True, hand=False, hat=False); people.put(w, -89.45, y + .5, -11.5, 'child_boy', yaw=90, sit=True); people.put(w, -87.45, y + .5, -11.4, 'child_girl', yaw=95, sit=True); people.put(w, -87.45, y + .5, -15.6, 'soldier', yaw=85, sit=True, hand=False)
    W(w, -94, y + 2.2, -10, 'n', 'calendar', .9, -.6); W(w, -87, y + 1.1, -10, 'n', 'pegs', 1.4, -.5); W(w, -91, y + 1.2, -17, 's', 'sb_chart', 1.6, .0); W(w, -95, y + 2.6, -11, 'e', 'rw_clock', .8, .0); P(w, -91.6, y + .01, -14.0, 'across_papers', 1.1, 30); P(w, -88.6, y + .01, -13.4, 'across_papers', .9, 100); P(w, -92.8, y, -10.6, 'yard_toys', .9, 160); P(w, -94.6, y, -10.6, 'west_books_tower', 1.4, 60); P(w, -86.2, y, -12.2, 'yard_boots', .6, 120)
    P(w, -93.6, y, -16.6, 'turks_phrenology', 1.0, 0); P(w, -90.6, y + 4.0, -11.6, 'aeroplane_toy', .8, 30, 'ceiling'); light(w, -92, y + 2, -15, 10); light(w, -88, y + 2, -11, 10); P(w, -86.6, y, -15.0, 'rw_sandbags', 1.5, 60)
    # headquarters: one man, one dress, twenty cartridges
    people.put(w, -69.1, y, -16.3, 'west_defender', yaw=178); P(w, -70.9, y, -16.4, 'turks_dummy_bare', 1.6, 10); P(w, -71.5, y, -14.7, 'turks_boxes', .8, 40); P(w, -76.6, y, -16.5, 'rw_sandbags', 1.7, 0); P(w, -68.0, y, -10.7, 'yard_boots', .55, 60)
    P(w, -72.9, y + 1.07, -12.6, 'turks_wine', .45, 30); P(w, -74.6, y + 1.07, -13.5, 'south_bones', .4, 0); P(w, -73.6, y + 1.07, -13.1, 'vil_map_crossed', 1.0, 10); P(w, -75.7, y + .01, -11.8, 'across_papers', 1.1, 80); P(w, -71.2, y + .01, -11.6, 'across_tape', 1.0, 0); P(w, -77.7, y, -14.0, 'turks_longcase', 1.9, -90); P(w, -67.6, y + 1.0, -9.6, 'turks_gramophone_blue', .55, 120)
    W(w, -72, y + 1.4, -10, 'n', 'photos_b', 1.2, -.3); W(w, -69, y + 1.0, -10, 'n', 'turks_mirror', 1.4, .4); W(w, -76, y + 1.9, -17, 's', 'rw_clock', .9, .3); P(w, -72.4, y + 3.95, -12.0, 'turks_chandelier', 1.2, 0, 'ceiling'); light(w, -72, y + 2, -12, 13); light(w, -76, y + 2, -15, 10); light(w, -69, y + 2, -14, 8)
    # dormitory: somebody asleep in the red hammock with his boots on
    dream(w, -91.35, y + .7, -6.5, 'soldier', 180); [P(w, -94.3, y + .14, z + .5, 'vil_bedroll', .55, 80 + 9 * k) for k, z in enumerate((-8, -6, -4))]; W(w, -93, y + 1.1, -8, 's', 'turks_mandolin', 1.0, .4); W(w, -90, y + 1.1, -8, 's', 'photos_a', 1.1, .0); W(w, -93, y + 1.2, -2, 'n', 'calendar', .9, -.2); W(w, -91, y + 1.1, -2, 'n', 'pegs', 1.4, .0); P(w, -90.6, y, -3.0, 'turks_tabouret', .64); P(w, -90.6, y + .47, -3.0, 'south_bones', .4, 40); P(w, -92.0, y + .01, -4.6, 'shoes_a', .9, 0); light(w, -94, y + 2, -4, 9); light(w, -90, y + 2, -4, 9)
    # powder: the only place out of the wind to smoke
    w.set(-90, y + 1, 0, 'candle[candles=1,lit=true]'); thing(w, -89.3, y + 1.04, .3, 'stick', .22, 40); P(w, -93.6, y, 4.4, 'turks_sacks', 1.4, 30); P(w, -93.4, y, 2.5, 'yard_barrow', 1.3, 90); P(w, -91.4, y, 4.4, 'yard_saddle', 1.1, 150); W(w, -92, y + 1.3, 5, 'n', 'rw_decree', .8, .3); P(w, -90.0, y, 1.9, 'rw_tools', 1.3, 60); P(w, -89.0, y, 5.4, 'toolbox', .6, 220); P(w, -94.4, y + 1.0, 1.5, 'gyp_kettledrum', .7, 0); light(w, -94, y + 2, 4, 9); light(w, -90, y + 2, 2, 9)
    # the cell: his mother has brought sweets, clean linen, and something heavy wrapped in it
    people.put(w, -89.75, y, 8.3, 'ursula', yaw=85); P(w, -89.6, y, 7.45, 'yard_basket_linen', .6, 30); P(w, -94.3, y, 10.4, 'vil_bedroll', .55, 0); P(w, -92.6, y, 10.0, 'yard_letters', .7, 130); P(w, -93.4, y + .01, 10.3, 'across_papers', .8, 60); P(w, -92.2, y, 7.6, 'yard_bucket', .5); W(w, -94, y + 1.3, 7, 's', 'calendar', .8, .0); W(w, -89, y + 1.2, 10, 'w', 'pegs', 1.1, .0); P(w, -94.5, y + .02, 7.6, 'across_boots', .4, 200); light(w, -93, y + 2, 9, 8)
    # headmaster: chillies for the ones who lied
    P(w, -72.2, y + 3.4, -2.6, 'vil_gourds', 1.3, 0, 'ceiling'); people.put(w, -72.45, y, -2.75, 'child_boy', yaw=0); W(w, -70, y + 1.3, -2, 'n', 'photos_b', 1.1, .2); W(w, -68, y + 1.2, -2, 'n', 'calendar', .9, .0); W(w, -73, y + 1.0, -7, 'e', 'barometer', 1.0, .7); P(w, -67.4, y, -2.6, 'west_books_tower_b', 1.4, 200); W(w, -67, y + 1.3, -3, 'w', 'turks_portraits', 1.0, .1); P(w, -71.0, y, -6.6, 'armchair_brown', 1.0, 30); P(w, -72.4, y, -3.9, 'turks_birdstand', 1.4, 60); P(w, -69.6, y + .01, -5.8, 'across_papers', .8, 0); light(w, -72, y + 2, -5, 9)


def eating(w):
    y = G + 1
    for x, z, n, a in ((-113.6, -15.45, 'west_singer_m', 0), (-111.4, -15.45, 'worker', 10), (-108.4, -13.45, 'worker_woman', 180), (-114.2, -10.55, 'worker', 180), (-111.6, -12.45, 'gypsy_man', 0), (-108.6, -10.55, 'townsman_b', 170)): people.put(w, x, y + .5, z, n, yaw=a, sit=True, hand=False)
    W(w, -118, y + 2.6, -13, 'e', 'plates', 1.6, .0); W(w, -116, y + 2.6, -10, 's', 'turks_portraits', 1.2, .0); W(w, -106, y + 1.0, -14, 'w', 'calendar', 1.0, .4); P(w, -106.6, y, -9.6, 'turks_sacks', 1.4, 0); P(w, -117.5, y, -10.4, 'rw_hats', 1.1, 40); P(w, -106.6, y, -8.4, 'yard_broom', 1.3, 30); P(w, -108.8, y, -6.4, 'rw_bundles', 1.4, 30); P(w, -117.4, y, -14.0, 'yard_churn', .9); P(w, -110.0, y + .01, -13.9, 'shoes_a', .8, 0); W(w, -109, y + 1.4, -17, 's', 'turks_dial', .8, .9)
    P(w, -113.0, y + 3.95, -16.0, 'vil_gourds', 1.4, 0, 'ceiling'); P(w, -110.6, y + 3.95, -11.6, 'bulb_string', 2.6, 0, 'ceiling'); light(w, -112, y + 2, -16, 11); light(w, -116, y + 2, -12, 11); light(w, -108, y + 2, -11, 11); light(w, -108, y + 2, -7, 9)
    # kitchen
    W(w, -117, y + 1.7, -8, 's', 'turks_pots', 1.7, .4); P(w, -115.4, y + 3.9, -5.6, 'yard_onions', 1.0, 0, 'ceiling'); P(w, -117.2, y + 3.9, -6.6, 'yard_hams', 1.0, 0, 'ceiling'); P(w, -117.4, y, -6.4, 'yard_quern', 1.1, 60); P(w, -113.4, y, -5.2, 'rw_fritterpan', .8, 200); P(w, -111.6, y, -5.0, 'yard_panela', .7, 160); P(w, -112.2, y, -6.2, 'turks_sacks', 1.1, 90); light(w, -114, y + 2, -6, 11); light(w, -117, y + 2, -7, 9)


# ------------------------------------------------------------------ press and strike
def press(w):
    y = G + 1
    P(w, -127.2, y, -11.2, 'west_press', None, 0, vr=1.); solid(w, *[(x, y + k, z) for x in (-129, -128, -127) for z in (-12, -11) for k in (0, 1)]); w.click(-126.3, y + .8, -10.9, 'mac_press', 1.4, 1.2); people.put(w, -126.0, y, -9.6, 'west_printer', yaw=170)
    for z in (-15.2, -12.9, -10.6): P(w, -133.45, y, z, 'west_typecase', None, -90); solid(w, (-134, y, math.floor(z)), (-134, y, math.floor(z - .7)))
    W(w, -134, y + 2.0, -9, 'e', 'photos_b', 1.2, .0); W(w, -134, y + 2.0, -15, 'e', 'calendar', .9, .0); W(w, -126, y + 1.0, -17, 's', 'rw_clock', .9, -.2); P(w, -125.4, y, -7.0, 'sb_mailbags', 1.1, 20); P(w, -123.6, y, -7.4, 'yard_linen', .7, 90); P(w, -132.6, y, -7.0, 'south_tins', .8, 200); P(w, -130.0, y + .01, -9.0, 'across_papers', 1.2, 20); P(w, -128.4, y + .01, -14.2, 'across_papers', 1.0, 70); P(w, -124.4, y + .01, -10.4, 'across_papers', 1.0, 0); P(w, -123.6, y, -9.2, 'yard_can', .5, 60); P(w, -131.6, y, -16.4, 'yard_broom', 1.3, 10)
    P(w, -123.5, y + 1.0, -12.4, 'adding_machine', .5, 90); bx(w, -129.8, y, -7.2, 'white_concrete', (.7, .9, .5), 12); bx(w, -129.8, y + .4, -7.2, 'red_wool', (.74, .06, .54), 12)
    for x, z in ((-132, -13), (-128, -8), (-126, -15), (-130, -16)): light(w, x, y + 2, z, 11)


def strike(w):
    """More people than the room has chairs for."""
    y = G + 1
    people.put(w, -130.5, y, -3.35, 'west_singer_m', yaw=10); people.put(w, -131.4, y, 1.2, 'west_veteran', yaw=-110); people.put(w, -124.2, y, -2.6, 'worker', yaw=70); people.put(w, -124.4, y, 1.4, 'child_boy', yaw=60, hand='{id:"minecraft:paper",count:1}'); people.put(w, -130.4, y + .5, 1.75, 'worker', yaw=170, sit=True, hand=False, hat=False)
    P(w, -125.4, y, -3.3, 'sb_mailbags', 1.0, 30); P(w, -132.3, y, -2.5, 'rw_hats', 1.0, 0); P(w, -127.6, y + .01, 1.9, 'across_papers', 1.0, 50); P(w, -131.6, y + .01, -.6, 'across_papers', .9, 10); P(w, -125.0, y + 1.0 - 1.0, 2.2, 'rw_bundles', 1.1, 80); W(w, -134, y + 1.2, -2, 'e', 'photos_a', 1.0, -.2); W(w, -123, y + 1.3, -1, 'w', 'rw_decree', .9, .0); W(w, -123, y + 1.0, 0, 'w', 'pegs', 1.2, .4); P(w, -129.0, y + 1.06, -.7, 'yard_pesos', .4, 40); light(w, -129, y + 2, 0, 12); light(w, -132, y + 2, -2, 9); light(w, -124, y + 2, 1, 9)


# ------------------------------------------------------------------ pawnshop, bakery, coffins, clocks
def pawn(w):
    y = G + 1
    P(w, -138.55, y, -14.7, 'turks_longcase', 2.2, 90); P(w, -138.5, y, -16.5, 'turks_vitrine_clocks', 1.8, 90); P(w, -140.0, y, -10.0, 'turks_cello', 1.25, 160); P(w, -147.3, y, -15.0, 'turks_campanile', 1.9, -90); P(w, -145.8, y + 1.0, -12.4, 'turks_ledger', .5, 180); P(w, -142.3, y + 1.0, -12.45, 'turks_register', .55, 180); P(w, -143.0, y + .01, -11.3, 'across_scatter_small', .7, 0)
    W(w, -144, y + 1.0, -17, 's', 'turks_violin', .9, -.1); W(w, -143, y + 1.4, -17, 's', 'turks_mirror', 1.1, .0); W(w, -138, y + 2.6, -14, 'w', 'turks_sunburst', .9, .0)
    [P(w, x, y + 3.95, z, n, s_, a, 'ceiling') for x, z, n, s_, a in ((-146.0, -15.2, 'turks_chandelier', 1.0, 0), (-143.0, -12.2, 'turks_lamp_star', .9, 0), (-140.2, -12.4, 'turks_lamp_violet', 1.0, 0), (-147.2, -12.0, 'bird_cage_tall', .8, 0))]
    people.put(w, -142.9, y, -14.7, 'west_singer_w', yaw=10); P(w, -141.9, y, -15.2, 'turks_samovar', .8, 20); P(w, -140.6, y, -13.9, 'turks_dummy_dress', 1.6, 60); [light(w, x, y + 2, z, 10) for x, z in ((-146, -15), (-140, -12), (-143, -11))]
    # store: what nobody will redeem
    P(w, -138.6, y, -7.6, 'turks_dummy_bride', 1.75, 140); P(w, -140.2, y, -5.6, 'turks_rolls', 1.2, 0); P(w, -139.9, y, -7.4, 'turks_boxes', .9, 30); P(w, -144.6, y, -6.0, 'turks_carousel', .7, 160); P(w, -147.2, y + 1.0, -5.5, 'turks_gramophone_blue', .6, 160); light(w, -146, y + 2, -7, 10); light(w, -140, y + 2, -7, 10)


def bakery(w):
    y = G + 1
    P(w, -111.35, y + 1.07, 18.55, 'yard_candy_pole', 1.2, 0); P(w, -109.0, y + 1.07, 18.75, 'yard_candy_rooster', .3, 20); P(w, -108.6, y + 1.07, 18.25, 'yard_candy_pony', .3, -30); P(w, -110.3, y + 1.07, 18.25, 'yard_candy_fish', .28, 10)
    people.put(w, -110.2, y, 17.4, 'west_baker', yaw=10); people.put(w, -109.6, y, 19.7, 'child_girl', yaw=170); people.put(w, -107.9, y, 18.4, 'child_boy', yaw=90); people.put(w, -106.45, y + .5, 20.0, 'townswoman_a', yaw=90, sit=True)
    P(w, -111.4, y, 20.4, 'turks_sacks', 1.2, -90); P(w, -108.2, y + 3.9, 18.6, 'turks_herbs', 1.3, 0, 'ceiling'); W(w, -106, y + 1.9, 17, 'w', 'turks_pots', 1.1, .0) ; P(w, -111.5, y + 1.0, 16.45, 'turks_jars', .6, 0); W(w, -112, y + 2.2, 19, 'e', 'calendar', .8, .5); light(w, -110, y + 2, 20, 11); light(w, -107, y + 2, 17, 11)
    # oven room
    P(w, -109.6, y + 1.05, 13.4, 'yard_dough', .8, 180); P(w, -110.7, y + 1.05, 13.75, 'yard_loaves', .8, 0); P(w, -107.8, y, 11.4, 'yard_mortar', 1.0, 0); P(w, -106.6, y, 13.9, 'yard_panela', .7, 90); P(w, -108.3, y, 14.45, 'yard_sugar_pan', .8, 0); W(w, -110, y + 1.3, 14, 'n', 'turks_pots', 1.7, .0); P(w, -107.0, y + 3.9, 10.6, 'yard_onions', 1.0, 0, 'ceiling'); P(w, -111.4, y + .01, 11.6, 'across_scatter_small', .8, 0)
    [P(w, -107.7 + .45 * k, y, 10.4, 'yard_bucket', .45, 40 * k) for k in range(2)]; light(w, -107, y + 2, 12, 11); w.emit(-109.6, y + 1.4, 13.4, 'white_ash', (.3, .2, .2), .005, 1, 12, 16)


def coffins(w):
    y = G + 1
    # trying is free: his own hat on his chest, the cat has seen better ones
    dream(w, -89.75, y + .46, 17.2, 'townsman_a', 0); cat(w, -87.0, y + .9, 18.9, 'calico', 200)
    people.put(w, -91.3, y, 18.35, 'townsman_b', yaw=190)
    P(w, -85.7, y, 17.0, 'yard_lathe', 1.5, 90); W(w, -87, y + 1.0, 21, 'n', 'yard_saws', 1.6, .0); P(w, -92.2, y + .01, 17.9, 'across_shavings', 1.4, 0); P(w, -89.0, y + .01, 19.6, 'across_shavings', 1.2, 60); P(w, -93.6, y + .01, 16.8, 'across_shavings', 1.1, 120); P(w, -88.0, y, 20.6, 'yard_barrow', 1.3, 60); P(w, -85.6, y, 19.0, 'rw_bundles', 1.2, 90); W(w, -95, y + 1.4, 17, 'e', 'rw_wreath', 1.0, .0); W(w, -95, y + 1.4, 18, 'e', 'yard_wreath', .9, .1); W(w, -85, y + 1.4, 20, 'w', 'turks_wreath_a', .9, .2); W(w, -85, y + 1.2, 18, 'w', 'calendar', .9, -.1)
    P(w, -94.4, y, 21.2, 'toolbox', .6, 30); light(w, -93, y + 2, 18, 10); light(w, -88, y + 2, 20, 10); light(w, -86, y + 2, 16, 9)


def clocks(w):
    """Every maker's idea of the time."""
    y = G + 2
    P(w, -74.7, y, 19.8, 'turks_campanile', 1.9, 90); W(w, -75, y + 1.0, 18, 'w', 'turks_dial', .7, -.4); W(w, -75, y + 1.9, 18, 'w', 'turks_sunburst', .8, .4); W(w, -78, y + 2.3, 20, 'n', 'rw_clock', .7, .1); W(w, -76, y + 2.6, 16, 's', 'turks_sunburst', .7, .45); W(w, -79, y + 2.4, 18, 'e', 'turks_dial', .6, .5)
    P(w, -78.5, y, 20.3, 'vil_cage_clock', .8, 150); P(w, -77.6, y, 20.5, 'vil_clock_open', .75, 200); P(w, -77.9, y + 1.05, 18.8, 'turks_mantel', .42, 0); P(w, -76.7, y + 1.05, 18.85, 'across_gears', .5, 20); P(w, -75.7, y + .01, 17.6, 'across_gears', 1.1, 60); P(w, -78.5, y, 16.65, 'vil_clock_0', .9, 20); P(w, -75.5, y + 3.45, 17.6, 'turks_lamp_blue', .9, 0, 'ceiling'); light(w, -78, y + 2, 17, 11); light(w, -76, y + 2, 20, 11)


# ------------------------------------------------------------------ seven houses on stilts
def isle(w):
    y = 4; V = lambda x, z, t: w.frame(x, G, z, t)
    # 1 the choir
    c = V(-144, 19, 0)
    for x, n, a in ((-3.55, 'west_singer_w', 8), (-2.55, 'west_singer_m', -4), (-1.4, 'townswoman_a', -10), (3.5, 'west_singer_m', 22)): people.put(c, x, y, -.55, n, yaw=a, hand='{id:"minecraft:book",count:1}' if n != 'townswoman_a' else False)
    P(c, -.6, y, -8.3, 'turks_music_stand', 1.3, 30); W(c, -4, y + 1.0, -6, 'e', 'photos_a', 1.1, .0); P(c, -3.9, y, -3.0, 'sb_bass', 1.6, -60); W(c, 0, y + .95, -9, 's', 'calendar', .8, .3); P(c, 1.0, y, -7.4, 'west_books_tower', 1.3, 60); P(c, -1.0, y + .01, -7.4, 'across_papers', .9, 0); W(c, 1, y + 1.0, -8, 'w', 'pegs', 1.2, .0); light(c, -3, y + 2, -7, 11); light(c, 0, y + 2, -4, 9)
    W(c, 3, y + 1.0, -7, 'e', 'turks_scarves', 1.2, .0); P(c, 4.45, y, -6.0, 'turks_washstand', 1.6, 90); P(c, 3.6, y + .01, -5.2, 'turks_slippers', .4, 0); W(c, 4, y + 1.0, -3, 'n', 'turks_mirror', 1.4, .0)
    # 2 the frying pan
    c = V(-132, 19, 0)
    people.put(c, 1.3, y, -7.4, 'worker_woman', yaw=170, hat=False, hand=False); P(c, 3.5, y + .01, -8.0, 'rw_fritterpan', .8, 20); W(c, 4, y + 1.2, -7, 'w', 'plates', 1.3, .0); W(c, 0, y + 1.3, -4, 'e', 'turks_pots', 1.5, .0); P(c, .55, y, -4.2, 'yard_basket_eggs', .5, 0); P(c, 4.4, y, -5.6, 'turks_sacks', 1.0, 90); P(c, 2.6, y + 3.0, -7.6, 'yard_onions', .9, 0, 'ceiling'); light(c, 2, y + 2, -5, 11)
    W(c, -4, y + 1.0, -8, 'e', 'photos_b', 1.0, .0); P(c, -2.6, y, -4.0, 'yard_basket_linen', .7, 0); W(c, -3, y + 1.3, -9, 's', 'turks_hang_f', 1.3, .0); P(c, -3.4, y + .01, -5.0, 'yard_toys', .7, 40); light(c, -3, y + 2, -4, 9); P(c, -3.0, y, -.6, 'turks_fritters', .7, 0)
    # 3 night school
    c = V(-120, 19, 0)
    people.put(c, -2.45, y + .5, -5.5, 'worker', yaw=180, sit=True, hand=False, hat=False); people.put(c, -3.4, y + .5, -2.6, 'west_singer_m', yaw=180, sit=True, hand=False); people.put(c, -1.0, y, -8.0, 'townswoman_b', yaw=20, hat=False); W(c, 0, y + 1.1, -4, 'w', 'photos_a', 1.1, .0); W(c, -4, y + 1.2, -7, 'e', 'sb_chart', 1.3, .0); P(c, -.1, y, -3.5, 'west_books_tower', 1.2, 0); P(c, -1.4, y + .01, -6.4, 'across_papers', .9, 20); light(c, -3, y + 2, -6, 11); light(c, -1, y + 2, -3, 9)
    W(c, 2, y + 1.0, -6, 'e', 'photos_b', 1.0, .0); W(c, 3, y + 1.0, -9, 's', 'calendar', .8, .0); P(c, 2.5, y, -3.6, 'turks_mandolin', 1.0, 40); P(c, 4.4, y, -6.0, 'suitcase', .6, 90); P(c, 2.6, y + .01, -6.6, 'across_boots', .4, 0)
    # 4 Nigromanta at home, waiting for soup and for him
    c = V(-144, 34, 2)
    people.put(c, 2.2, y, -7.3, 'nigromanta', yaw=170); W(c, -4, y + 1.0, -6, 'e', 'turks_mirror', 1.5, .1); W(c, 0, y + 1.0, -5, 'w', 'turks_scarves', 1.4, .0); P(c, -.5, y, -7.2, 'turks_commode', 1.4, 90); P(c, -2.6, y + .01, -3.6, 'turks_slippers', .4, 30); P(c, -.6, y, -3.4, 'palm_pot', 1.2); w.emit(*c.pt(-2, y + 3, -6), 'end_rod', (.3, .4, .3), .0, 1, 40, 12)
    W(c, 4, y + 1.2, -7, 'w', 'turks_pots', 1.4, .0); P(c, 2.6, y + 3.0, -5.4, 'turks_herbs', 1.3, 90, 'ceiling'); W(c, 3, y + 1.2, -3, 'n', 'plates', 1.3, .0); P(c, 2.6, y, -3.6, 'yard_quern', 1.0, 200); light(c, 3, y + 2, -5, 10); light(c, -2, y + 1, -5, 8)
    # 5 track worker
    c = V(-131, 34, 2)
    people.put(c, -3.55, y + .5, -.4, 'west_singer_m', yaw=-60, sit=True, hand=False); people.put(c, -1.5, y + .5, -.5, 'worker', yaw=90, sit=True, hand=False); W(c, -1, y + 1.0, -5, 'w', 'pegs', 1.3, .0); W(c, -4, y + 1.0, -7, 'e', 'photos_a', 1.0, .0); P(c, -1.0, y, -4.0, 'rw_tools', 1.4, 60); P(c, -3.4, y, -3.4, 'rw_mailbag', .9, 0); P(c, -2.4, y + .01, -4.8, 'yard_boots', .6, 30); light(c, -3, y + 2, -6, 10)
    W(c, 1, y + 1.3, -7, 'e', 'plates', 1.3, .0); P(c, 3.4, y + 3.0, -7.0, 'vil_gourds', 1.2, 0, 'ceiling'); P(c, 1.4, y, -5.2, 'yard_churn', .8); W(c, 3, y + 1.0, -3, 'n', 'calendar', .9, .0); P(c, 1.6, y + .01, -3.6, 'shoes_a', .8, 0); light(c, 3, y + 2, -7, 10)
    # 6 the cricket club
    c = V(-118, 34, 2)
    W(c, 0, y + 1.2, -5, 'e', 'photos_b', 1.2, .0); W(c, 0, y + 1.0, -8, 'e', 'pennants', 1.1, .0); W(c, 1, y + 1.6, -9, 's', 'rackets', 1.0, .0); P(c, 3.7, y, -7.6, 'croquet', .9, 60); P(c, 2.0, y, -3.6, 'turks_tabouret', .7); P(c, 2.0, y + .52, -3.6, 'turks_tray', .55, 0); people.put(c, 3.55, y, -4.3, 'west_singer_m', yaw=100, hat='panama'); W(c, 3, y + 2.0, -9, 's', 'across_garland_a', 1.6, .3); light(c, 2, y + 2, -5, 11)
    W(c, -4, y + 1.0, -7, 'e', 'turks_hang_c', 1.6, .0); W(c, -2, y + 1.1, -5, 'w', 'photos_a', 1.0, .0); P(c, -2.5, y, -4.2, 'bedside_oak', .8, 0); P(c, -2.5, y + .8, -4.2, 'oil_lamp', .5); light(c, -3, y + 2, -4, 9)
    # 7 hats
    c = V(-105, 34, 2)
    people.put(c, -2.2, y + .5, -4.3, 'worker_woman', yaw=180, sit=True, hat=False, hand=False); P(c, -.4, y, -5.6, 'rw_hats', 1.2, 0); P(c, -3.4, y, -7.8, 'yard_basket_linen', .8, 0) ; P(c, -1.0, y + .01, -7.4, 'gyp_hay', 1.0, 0); W(c, 0, y + 1.0, -6, 'w', 'turks_scarves', 1.4, .0); P(c, -2.4, y + 3.0, -7.4, 'vil_herbs', 1.2, 0, 'ceiling'); W(c, -4, y + 1.0, -7, 'e', 'turks_mirror', 1.3, .0); light(c, -3, y + 2, -6, 11); light(c, -1, y + 2, -8, 9)
    W(c, 2, y + 1.0, -5, 'e', 'photos_a', 1.0, .0); W(c, 3, y + .02, -3, 'n', 'turks_washstand', 1.6, .0); P(c, 2.5, y + .01, -8.0, 'turks_pumps', .35, 40); light(c, 3, y + 2, -4, 9)


# ------------------------------------------------------------------ the house where everything is imaginary
def imaginary(w):
    """A shed furnished with drawings of furniture.  What is real: the hen, the prices, the dust."""
    y = G + 1; a0, a1, b0, b1 = -88, -74, 37, 47
    for z in range(b0 + 1, b1):                                                        # paper on the side walls: stripes that stop where the roll ran out
        for q in (a0, a1):
            for k in range(4):
                if w.name(q, y + k, z) in ('acacia_log', 'pale_oak_log', 'spruce_planks', 'birch_trapdoor', 'oak_planks', 'spruce_log'): w.set(q, y + k, z, ('stripped_cherry_wood', 'pink_terracotta')[z % 2] if z + k < b1 - 1 else 'spruce_planks')
    # the bar: one sheet of bottles, a counter of boxes, prices in ink
    W(w, -87, y + .9, 41, 'e', 'west_card_bar', 2.6, -.4); [bx(w, -85.9, y, 40.2 + 1.05 * k, 'birch_planks', (.7, .98 - .03 * k, 1.0), 3 * (k % 2) - 1, .8) for k in range(4)]; bx(w, -85.9, y + 1.0, 41.8, 'pale_oak_planks', (.9, .05, 4.4), 2, 1.)
    for k, t in enumerate(('啤酒', '白兰地', '香槟', '后悔')): word(w, -85.5, y + .45, 40.2 + 1.05 * k, 'e', t, .8, '#6a2040', d=.03)
    plate(w, a0 + 1, y + 1, b0 + 1 + 1, 'e', ['啤酒：想象的', '价钱：真的', '找零：想象的', ''], 'cherry'); plate(w, a1 - 1, y + 1, 39, 'w', ['姑娘们', '也是想象的', '请勿搭话', ''], 'cherry')
    people.put(w, -86.55, y, 42.6, 'fat_matron', yaw=-90, hand=False)
    # parlour
    P(w, -77.6, y, 45.9, 'west_card_sofa', 2.6, 180, vr=.8); P(w, -75.0, y, 42.4, 'west_card_piano', 1.9, 90, vr=.8); W(w, -84, y + 1.2, 46, 'n', 'west_card_window', 2.2, .0); P(w, -80.6, y + 3.95, 42.4, 'west_card_lamp', 1.75, 20, 'ceiling', vr=.8); light(w, -81, y + 2, 42, 14)
    P(w, -87.0, y, 46.0, 'west_card_palm', 2.1, 20, vr=.8); P(w, -75.4, y, 38.9, 'west_card_palm', 1.9, 50, vr=.8); P(w, -83.6, y, 38.7, 'west_card_fish', 1.4, 20); P(w, -82.9, y, 45.1, 'west_card_bed', 1.9, 160, vr=.8)
    F._d(w, -78.6, y + .62, 43.6, 'birch_planks', (1.1, .05, .8), 12, 9); F._d(w, -79.0, y, 43.5, 'birch_planks', (.05, .62, .7), 12); F._d(w, -78.1, y + .02, 43.8, 'birch_planks', (.5, .05, .7), 28); card(w, -80.0, y, 44.4, -120, 0); card(w, -77.4, y, 42.4, 30, 16); card(w, -84.4, y, 40.6, 100, 0); card(w, -84.3, y, 42.2, 80, 24)
    thing(w, -78.7, y + .75, 43.5, 'cake', .4, 70)
    # the gutted phonograph: its spring is a hen
    P(w, -79.7, y, 40.7, 'west_phono_hen', 1.7, -20); hen(w, -79.75, y + .5, 40.7, 160); w.click(-79.6, y, 40.7, 'mac_henphono', 1.3, 1.3); w.sign(-81, y, 41, ['留声机', '唱：咯咯', '每日一枚', ''], rot=8, wood='cherry')
    # painted doors, calendars of years that did not happen
    for x, n in ((-77.5, '一号房'), (-86.0, '二号房')): F._d(w, x, y, b0 + 1.03, 'cherry_planks', (1.0, 2.1, .04)); word(w, x, y + 1.5, b0 + 1.06, 's', n + '\n（画的）', .7, '#6a2040'); F._d(w, x + .35, y + 1.0, b0 + 1.08, 'gold_block', .08)
    for x, sh in ((-86, .0), (-80, .3), (-78, .1)): W(w, x, y + 1.6 if x != -78 else y + 1.9, b1 - 1, 'n', 'calendar', .85, sh)
    for x, t in ((-85.5, '十三月'), (-79.2, '去年'), (-77.4, '三月 星期一')): w.text(x, y + 2.62 if x != -77.4 else y + 2.92, b1 - .06, t, .6, 180, color='#7a2020')
    w.fill(a0 + 1, y + 3, 39, a1 - 1, y + 3, 39, 'cherry_slab[type=top]'); w.fill(a0 + 1, y + 3, 45, a1 - 1, y + 3, 45, 'cherry_slab[type=top]'); lantern(w, -85, y + 3, 44, 0); lantern(w, -77, y + 3, 40, 0)
    A.pennants(w, (a0 + 1.2, y + 3.5, b0 + 1.4), (a1 - .2, y + 3.4, b1 - .4), ('pink_wool', 'white_wool', 'light_blue_wool'), .5, 1.2); light(w, -86, y + 2, 40, 9); light(w, -76, y + 2, 44, 10)


THIRD = [school, eating, press, strike, pawn, bakery, coffins, clocks, isle, imaginary]


# ------------------------------------------------------------------ x -88..-64, z -35..-28: the pension office, and the feast for a colonel who stayed at home
def pension_shell(w):
    x0, x1, z0, z1 = -88, -78, -35, -28; y = G + 1
    A.earth(w, x0 - 1, z0, -64, -28, G, .1); shell(w, x0, z0, x1, z1, y, 6, 'cal', 'celeste', .55, plinth=2); w.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'polished_andesite')
    w.fill(x0, y + 6, z0, x1, y + 6, z1, 'smooth_sandstone'); A._cornice(face(w, 's', z1, x0, y + 5, 11), 0, 10, 0, A.fam('mangle'), cap=False); A.parapet(w, x0, z0, x1, z1, y + 7, 'celeste', 'stepped', 4, True); A.floor(w, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 6, 'azotea')
    op(w, 's', z1, -84, y + 1, 2, 3, A.door, sch='celeste', top='glass', glass='light_blue_stained_glass_pane', open=True, back=0)
    for x in (-87, -81): op(w, 's', z1, x, y + 1, 2, 3, A.window_reja, sch='celeste', kind='iron', base='block', back=0)
    op(w, 'e', x1, -32, y + 2, 1, 2, A.window_shutters, sch='celeste', sill='slab', back=0)
    word(w, -82.5, y + 4.6, -28, 's', '抚恤金发放处', 1.9, '#f4ecd8', d=.04); w.text(-82.5, y + 4.2, -27.94, '请耐心 · 终身有效', .8, 0, color='#e8d9a8')


def pension(w):
    """The letter is on its way.  It has been on its way since the armistice."""
    y = G + 2; x0, x1, z0, z1 = -87, -79, -34, -29
    room(w, x0, z0, x1, z1, y, 4, ('stripped_warped_hyphae', 'smooth_sandstone', 'smooth_sandstone', 'light_blue_terracotta'), 'A:cemento', 'spruce_planks', 'dark_oak_slab', 'z', 2, 0, sides='nwe')
    for x in (-87, -86, -81, -80): w.clear(x, y, -28, x, y + 2, -28) if x in (-86, -81, -80, -87) else None
    # counter with three wickets; the clerk will be right back
    w.fill(x0, y, -32, x1, y, -32, 'dark_oak_planks'); w.fill(x0, y + 1, -32, x1, y + 2, -32, 'iron_bars'); w.fill(x0, y + 3, -32, x1, y + 3, -32, 'dark_oak_slab[type=top]'); bx(w, -82.5, y + 1, -31.42, 'stripped_dark_oak_log[axis=x]', (9, .08, .5), vr=.8)
    for x, t in ((-86, '一'), (-83, '二'), (-80, '三')): w.set(x, y + 1, -32, 'air'); word(w, x + .5, y + 2.25, -31, 's', t, 1.2, '#f0e6cc', d=.05)
    w.set(-79, y, -32, 'air'); w.set(-79, y + 1, -32, 'air'); w.set(-79, y + 2, -32, 'air'); w.set(-79, y, -32, 'dark_oak_fence_gate[facing=south]')
    w.sign(-83, y + 1, -32, ['马上回来', '', '（积灰）', ''], rot=0, wood='spruce'); w.set(-86, y + 1, -32, 'cobweb'); P(w, -79.6, y + 1.0, -31.5, 'turks_ledger', .4, 0)
    chairs(w, -83, y, -34, 's', 'velvet', 'dark_oak', seat='green'); hat(w, -82.5, y + .56, -33.5, 'hat_panama', 30); w.set(-83, y + 2, -34, 'cobweb')
    W(w, -87, y, -34, 's', 'file_cabinet', 1.4, .1); W(w, -86, y, -34, 's', 'file_cabinet', 1.4, .1); W(w, -85, y + 1.0, -34, 's', 'rw_mailrack', 1.5, .6); P(w, -81.2, y, -33.5, 'west_books_tower_b', 1.7, 0); P(w, -79.6, y, -33.4, 'yard_letters', .9, 200); P(w, -84.4, y, -33.4, 'rw_mailbag', .9, 40); P(w, -80.4, y, -33.0, 'turks_letters', .7, 60); W(w, -81, y + 1.9, -34, 's', 'rw_clock', .9, .3)
    P(w, -84.6, y + 1.0, -31.6, 'turks_letters', .4, 20); P(w, -81.6, y + 1.08, -31.45, 'yard_letters', .35, 0)
    # the waiting: three have been served, four thousand one hundred and seventeen has just sat down
    plate(w, -85, y + 3, -31, 's', ['已经办完', '3 位', '', ''], 'dark_oak', 'yellow')
    F.bench(w, -86, y, -29, 'north', 3, 'waiting', 'oak'); F.bench(w, -80, y, -29, 'north', 3, 'waiting', 'oak')
    people.put(w, -86.45, y + .5, -28.55, 'west_veteran', yaw=180, sit=True); people.put(w, -80.55, y + .5, -28.55, 'west_veteran', yaw=170, sit=True, pitch=38); people.put(w, -82.6, y, -30.35, 'west_veteran', yaw=185, scale=.88)
    # the one who has waited longest: his coat still sits there, a daisy has come up through it
    coat(w, -84.6, y + 1.05, -28.62, 0x8a8468, 180, .85); hat(w, -84.6, y + 1.55, -28.65, 'hat_kepi', 180, 0, .62); P(w, -84.6, y, -29.35, 'across_boots', .42, 180); w.block_display(-84.55, y + 1.45, -28.6, 'oxeye_daisy', .6, 20, extra='{view_range:.5f}'); w.block_display(-85.0, y + .02, -29.2, 'poppy', .7, 60, extra='{view_range:.5f}')
    w.set(-87, y + 3, -29, 'cobweb'); w.set(-79, y + 3, -34, 'cobweb'); W(w, -87, y + 1.0, -30, 'e', 'calendar', 1.0, .4); W(w, -87, y + 1.0, -31, 'e', 'photos_b', 1.0, .0); W(w, -79, y + 1.0, -30, 'w', 'rw_decree', 1.0, .4); W(w, -79, y + 1.2, -31, 'w', 'pegs', 1.0, .0)
    word(w, -82.0, y + 3.05, -29.0, 'n', '下一位', 1.0, '#7a3020'); P(w, -83.0, y + .01, -30.9, 'across_papers', .9, 20)
    lantern(w, -85, y + 3, -30); lantern(w, -81, y + 3, -33); light(w, -83, y + 2, -30, 11); light(w, -80, y + 2, -30, 10); light(w, -86, y + 2, -33, 9)
    w.sign(-86, G + 2, -27, ['排队处', '前面还有', '4117', ''], rot=1, wood='dark_oak', color='yellow')


def jubilee(w):
    """The day the street got its name: stand, band, medal, seventeen chairs. The man of the day sent word that they could go to hell."""
    y = G + 1; x0, x1, z0, z1 = -77, -64, -35, -28
    w.mix(x0, G, z0, x1, G, z1, {'packed_mud': 4, 'mud_bricks': 1, 'coarse_dirt': 1}); [w.fill(x, G, z0 + 3, x, G, z1, 'bricks') for x in (-71, -70)]
    # stand with two steps, cloth in both colours, an armchair in the middle that nobody dares to use
    w.fill(-76, y, -35, -66, y, -34, 'spruce_planks'); w.fill(-76, y, -33, -66, y, -33, 'spruce_slab')
    for x in (-76, -71, -66): w.fill(x, y + 1, -35, x, y + 4, -35, 'spruce_fence')
    w.fill(-76, y + 5, -35, -66, y + 5, -35, 'stripped_spruce_log[axis=x]'); A.cloth(w, (-76.2, y + 5.6, -34.9), (-64.8, y + 5.6, -34.9), 2.2, ('red_wool', 'blue_wool'), .35, 8, .04, 1.4)
    for k in range(5): P(w, -75.0 + 2.25 * k, y + .98, -32.94, 'across_garland_a', 2.0, 0, 'ceiling')
    F.chair(w, -71, y + 1, -35, 'south', 'velvet', 'dark_oak', 'red'); bx(w, -70.5, y + 1, -33.95, 'red_wool', (1.0, .04, 1.9)); w.sign(-70, y + 1, -34, ['上校专座', '从未坐过', '', ''], rot=15, wood='dark_oak', color='yellow')
    for x in (-75, -73, -69, -67): chairs(w, x, y + 1, -35, 's', 'bentwood')
    people.put(w, -72.5, y + 1.5, -34.55, 'west_lawyer', yaw=0, sit=True); people.put(w, -68.5, y + 1.5, -34.55, 'apolinar_moscote', yaw=8, sit=True); W(w, -71, y + 2.6, -35, 's', 'rw_wreath', 1.1, .5)
    # the band has gone home, the instruments are still paid by the hour
    P(w, -75.6, y, -31.6, 'sb_drums', 2.0, -60); P(w, -76.2, y, -30.0, 'sb_bass', 1.8, -80); P(w, -75.2, y, -30.2, 'turks_music_stand', 1.4, -100)
    # seventeen chairs in two rows, the same name on every one
    for k in range(17):
        r = 0 if k < 9 else 1; x = -74.0 + .92 * (k if r == 0 else k - 8.5) + (1.2 if (k if r == 0 else k - 9) > (4 if r == 0 else 3) else 0); z = -30.6 + 1.25 * r
        pa.put(w, x, y, z, 'bentwood_chair', 180 + (k * 53 % 17 - 8), .62, extra='{view_range:.7f}'); w.text(x, y + 1.13, z + .30, '奥雷里亚诺', .36, 0, color='#5a2a1a')
    hat(w, -72.2, y + .62, -30.6, 'hat_straw', 30); thing(w, -68.0, y + .64, -29.35, 'paper', .4, 20)
    # medal under glass, pedestal that was to carry him
    P(w, -65.6, y, -31.2, 'west_medal', 2.0, 0, vr=.8); w.sign(-65, y, -30, ['荣誉勋章', '请本人', '前来领取', '（再次通知）'], rot=1, wood='dark_oak', color='yellow')
    w.set(-66, y, -28, 'smooth_sandstone'); w.set(-66, y + 1, -28, 'smooth_sandstone'); w.set(-66, y + 2, -28, 'smooth_sandstone_slab'); P(w, -65.5, y + 2.5, -27.5, 'across_boots', .5, 0); word(w, -65.5, y + .7, -27, 's', '铜像：\n本人已搬走', .8, '#6a4a28')
    # photographer waiting for the armchair to fill
    P(w, -70.5, y, -28.35, 'daguerreotype_camera', 1.6, 180); people.put(w, -69.6, y, -27.9, 'townsman_a', yaw=170, hat='panama')
    flora.guayacan(w, -64, G, -34, .5); A.lamp(w.frame(-77, G, -28), 'doble'); P(w, -73.4, y + .01, -28.6, 'across_scatter', 1.2, 0); P(w, -68.6, y + .01, -32.2, 'across_scatter', 1.2, 60); A.pennants(w, (-77.0, y + 6.2, -28.4), (-66.0, y + 5.6, -28.2), ('red_wool', 'white_wool', 'blue_wool', 'yellow_wool'), .9, 1.5); w.fill(-66, y + 3, -28, -66, y + 3, -28, 'air')
    # over the street: a banner between two bamboo poles
    for z in (-26, -20): w.fill(-72, G + 2, z, -72, G + 8, z, 'bamboo_fence'); w.is_air(-72, G + 1, z) and w.set(-72, G + 1, z, 'bamboo_fence')
    for a, x in ((270, -71.42), (90, -71.58)): w.text(x, G + 6.75, -22.5, '上校大街命名典礼 · 主角缺席', 1.55, a, color='#8a1a1a')
    w.block_display(-71.5, G + 6.55, -22.5, 'white_wool', (5.4, .95, .04), 90, extra='{view_range:1.2f}'); w.block_display(-71.5, G + 6.45, -22.5, 'red_wool', (5.5, .1, .05), 90, extra='{view_range:1.2f}'); w.block_display(-71.5, G + 7.5, -22.5, 'red_wool', (5.5, .1, .05), 90, extra='{view_range:1.2f}'); A.rope(w, (-71.5, G + 7.6, -25.5), (-71.5, G + 7.6, -19.5), .05, 'white_wool', .04, 2)
    tufts(w, -77, -33, -64, -28, 12, ('short_grass', 'poppy', 'oxeye_daisy'))


FOURTH = [pension_shell, pension, jubilee]


# ------------------------------------------------------------------ streets
def repainted(w):
    """The long west wall of the school: blue for one government, red for the next, until nobody could say what colour it was."""
    x = -96; r = w.rng; C = ('blue_concrete_powder', 'red_concrete_powder', 'purple_concrete_powder', 'light_blue_terracotta')      # broad brush strokes, one over the other
    for k in range(44):
        first = k < 14; a = -15.4 + 1.95 * k + r.uniform(-.3, .3) if first else r.uniform(-15.6, 10.4); top = G + (7.7 if a < -8.6 else 5.8); h = r.uniform(1.7, 2.5) if first else r.uniform(.5, 1.0); L = r.uniform(2.2, 3.0) if first else r.uniform(1.2, 2.8)
        L = min(L, 2 * (a + 16.8), 2 * (11.8 - a)) ; w.block_display(x - .012 - .0015 * k, r.uniform(G + 3.02, max(G + 3.05, top - h)), a, C[(k // 2 + k) % 4 if not first else k % 2], (L, h, .02), 90, extra='{view_range:1.f}')
    for t, zz in (('蓝', -14.0), ('红', -10.6), ('蓝', -7.0), ('红', -3.6), ('算了', .6)): word(w, x, G + 3.6, zz, 'w', t, 3.0, '#f4ecd8', d=.11)
    P(w, -97.6, G + 1.5, -.2, 'south_tins', .9, 60); P(w, -97.3, G + 1.5, 1.4, 'yard_bucket', .5); P(w, -97.7, G + 1.5, 2.2, 'yard_bucket', .5, 40); bx(w, -97.32, G + 1.82, 1.4, 'blue_concrete', (.3, .03, .3)); bx(w, -97.72, G + 1.82, 2.2, 'red_concrete', (.3, .03, .3))
    for k in range(4): w.set(-97, G + 2 + k, 5, 'ladder[facing=west]')
    people.put(w, -97.4, G + 1.5, 3.9, 'townsman_b', yaw=-70, hand='{id:"minecraft:brush",count:1}'); bx(w, -97.4, G + 1.51, .6, 'blue_concrete', (.5, .02, .4), 20); bx(w, -97.9, G + 1.51, 2.9, 'red_concrete', (.4, .02, .5), 50)


def streets(w):
    y = G + 1
    # awnings over the shop windows
    for x, z, side, c, s_, h in ((-119, -27, 's', 'gold', 3.6, 4.3), (-109, -27, 's', 'green', 2.9, 4.6), (-146, -19, 'n', 'blue', 3.8, 4.7), (-133, -19, 'n', 'green', 3.7, 5.2), (-124, -19, 'n', 'green', 3.7, 5.2), (-112, -19, 'n', 'red', 3.7, 4.6)): W(w, x, G + h, z, side, f'turks_awning_{c}', s_, vr=1.)
    # people with somewhere to go
    people.put(w, -84.6, y, -24.2, 'arab_merchant', yaw=20); P(w, -83.2, y, -23.2, 'turks_handcart', 2.6, 0, vr=.9)
    for x, z, n, a in ((-87.6, -27.4 + .4, 'west_veteran', 180), (-104.6, -22.8, 'soldier', 95), (-105.6, -23.8, 'soldier', 92), (-122.4, -23.9, 'worker', -88), (-137.6, -21.9, 'worker_woman', 90), (-133.2, -24.4, 'child_girl', -60), (-90.6, -20.6, 'townsman_a', 40)): people.put(w, x, y + (.5 if z < -26 else 0), z, n, yaw=a, hat=True)
    pb.put(w, -132.0, y, -24.9, 'white_dog', 90); P(w, -140.6, y + .5, -19.4, 'turks_sacks', 1.1, 180); P(w, -131.0, y + .5, -26.6, 'turks_boxes', .9, 0)
    P(w, -120.6, y + .5, -19.3, 'yard_barrow', 1.4, 90); P(w, -106.0, y + .5, -26.6, 'shoes_b', .8, 0); P(w, -91.6, y, -47.4, 'turks_handcart', 2.4, 90, vr=.9); people.put(w, -92.9, y, -47.9, 'gypsy_woman', yaw=-80)
    # fritters on the corner of the side street, a card game on the pavement of the dispensary
    w.set(-94, y, -36, 'barrel[facing=up]'); P(w, -93.5, y + 1, -35.5, 'turks_fritters', .8, 90); people.put(w, -94.6, y, -35.4, 'townswoman_b', yaw=-90, hat=False); people.put(w, -92.2, y, -35.0, 'child_boy', yaw=100)
    # west lane towards the station: hay, a mule that knows the timetable
    w.animal(-146.4, y, -66.5, 'mule', 170, '{Tame:1b,Silent:1b}'); P(w, -146.4, y, -63.4, 'yard_feed', .9, 0); people.put(w, -145.4, y, -82.4, 'west_veteran', yaw=100); P(w, -144.4, y, -87.6, 'rw_mailbag', .9, -90); P(w, -144.4, y, -79.4, 'sb_mailbags', 1.0, 90)
    # north road before Catarino's street: what the shell left of the queue
    hat(w, -86.4, y + .02, -61.2, 'hat_straw', 60); hat(w, -88.0, y + .02, -63.8, 'hat_panama', 200); P(w, -87.2, y + .01, -62.4, 'across_papers', 1.3, 20); P(w, -84.4, y + .01, -61.0, 'across_papers', 1.1, 80)
    # second street
    for x, z, n, a in ((-112.4, 28.6, 'west_singer_w', 80), (-126.4, 25.6, 'child_boy', -110), (-139.0, 27.8, 'worker', 60), (-88.0, 27.4, 'townswoman_a', -80), (-83.4, 30.8, 'soldier', 20)): people.put(w, x, y, z, n, yaw=a, hand=n == 'worker')
    P(w, -108.6, y, 25.2, 'sb_barrow', 1.6, 90); P(w, -98.4, y, 29.6, 'turks_handcart', 2.4, 200, vr=.9); P(w, -121.4, y, 30.2, 'yard_washtub', 1.1, 0); P(w, -143.4, y, 24.0, 'yard_toys', .9, 40)


FIFTH = [repainted, streets]


ALL = FIRST + SECOND + THIRD + FOURTH + FIFTH
