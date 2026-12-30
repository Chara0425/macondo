"""Third layer of the Street of the Turks: the things one stops for (glockenspiel over Crespi's corner, the town in the glass ball, the carpet that does fly, falling light in the bath, the bottled dreams), fuller shops, and the crowd in the street."""
import math

from . import arch as A, flora, furn as F, turks_walls as TW
from .blocks import S
from .turks_kit import *


def flat(c, x, y, z, name, k=1., yaw=0):
    """A thing one texel thick lying on a floor whose surface is at height y."""
    P(c, x, y + .018 + .006 * (int(x * 7 + z * 3) % 3), z, name, yaw, k)


def tent(c, x0, z0, x1, z1, top, name):
    """Cloth ceiling over a small room, ridge along z, valance all round."""
    n = 'turks_tent_' + name; b, t = F._size(n); c.prop((x0 + x1 + 1) / 2, top - b[4] - .02, (z0 + z1 + 1) / 2, n, ((x1 - x0 + 1) / 2.77, 1, (z1 - z0 + 1) / 2.97), t)


def build(w):
    crespi(w); glockenspiel(w); bath(w); lamps(w); carpets(w); alley(w); shops(w); west(w); lane(w); graves(w); stair_sides(w); touch(w); crowd(w)


# ------------------------------------------------------------------ Crespi
def crespi(w):
    # marble columns instead of thick pillars, gilt capitals under both ceilings
    for x in (-1, 6):
        for z in (-79, -73):
            for y0, y1 in ((71, 75), (77, 80)): w.fill(x, y0, z, x, y1, z, 'barrier')
            for y in (75, 80):
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if w.name(x + dx, y, z + dz) == 'smooth_quartz_stairs': w.set(x + dx, y, z + dz, 'air')
            P(w, x + .5, 71, z + .5, 'marble_col', 0, 2.); P(w, x + .5, 77, z + .5, 'marble_col', 45, 1.6)
    for x, z in ((.5, -77.5), (5.5, -77.5), (.5, -73.5), (5.5, -73.5)): P(w, x, 71, z, 'torchere', x * 9, 1.05); lit(w, math.floor(x), 72, math.floor(z), 13)
    P(w, 4.25, 71, -79.97, 'orchestrion', 0, 1.02, on='wall'); solid(w, (3, 71, -80), (4, 71, -80), (3, 72, -80), (4, 72, -80)); lit(w, 4, 74, -80, 12)
    P(w, 4.7, 71, -69.9, 'harp', 205, 1.05); solid(w, (4, 71, -70)); P(w, 3.6, 71, -70.0, 'bentwood_chair', 262); flat(w, 1.6, 71, -80, 'papers', .8, 30)
    P(w, 8.98, 72.3, -74.2, 'panel_mirror', 90, .95, on='wall'); P(w, 8.98, 78.0, -80.6, 'panel_mirror', 90, .9, on='wall'); P(w, -2.98, 72.2, -78.05, 'panel_mirror', 270, .8, on='wall')
    # the back room: two tall lights beside the way to the desk, white petals over everything
    for z in (-79.4, -74.7): P(w, 11.2, 71, z, 'torchere', 20, 1.1); lit(w, 11, 72, math.floor(z), 14)
    flat(w, 12.9, 71, -76.4, 'petals', 1.05, 10); flat(w, 11.2, 71, -77.3, 'petals', .9, 130); flat(w, 12.5, 72.02, -76.9, 'petals', .42, 40); flat(w, 13.6, 71, -79.0, 'papers', .8, 70)
    P(w, 13.9, 71, -74.6, 'vase_white', 0, 1.35); P(w, 14.4, 71, -78.7, 'vase_white', 0, 1.1); P(w, 12.5, 72.02, -78.4 + .1, 'candelabra', 90, .22)
    # upstairs: violets, shavings, plans
    flat(w, 12.6, 77, -76.4, 'petals_violet', .9); P(w, 10.02, 78.0, -79.0, 'panel_mirror', 270, .8, on='wall'); flat(w, .6, 77, -88.2, 'shavings', 1.); flat(w, 2.4, 77, -86.0, 'papers', .8, 50); flat(w, 9.4, 77, -88.2, 'papers', .9, 20); flat(w, -3.0, 77, -69.2, 'petals_violet', .7)
    flat(w, 13.0, 71, -86.4, 'straw', 1.1); flat(w, 7.4, 71, -85.4, 'papers', .8, 80); flat(w, 1.6, 71, -85.2, 'scraps', .8)
    # the name on the roof line, gilt on green glass, seen from the plaza and from the end of the street
    fW, fS = w.frame(-5, 69, -91, 1), w.frame(-5, 69, -67, 0)
    for f, u in ((fW, 9.5), (fS, 13)): P(f, u, 14.1, 1.02, 'fascia', 0, 2.5, on='wall')


def glockenspiel(w):
    """A little stage round the corner of Crespi's tower: seven figures as large as children, stopped in the middle of the dance at 2:11."""
    cx, cz = -5., -66.                                         # the outer corner of the tower
    out = lambda x, z: x < -5 or z > -67                       # only outside the tower
    def ring(y, r, s, r0=0.):
        for x in range(-10, 1):
            for z in range(-72, -61):
                d = math.hypot(x + .5 - cx, z + .5 - cz)
                if out(x, z) and r0 <= d <= r and not (x > -1 or z < -71): w.set(x, y, z, S(s) if isinstance(s, str) else s)
    w.fill(-6, 76, -71, -6, 76, -66, 'air'); w.fill(-6, 76, -66, -1, 76, -66, 'air')
    ring(74, 1.0, S('smooth_quartz_slab', type='top')); ring(75, 2.2, S('waxed_cut_copper_slab', type='top')); ring(75, 1.3, 'smooth_quartz'); ring(76, 2.9, 'cherry_planks'); ring(76, 3.75, S('smooth_quartz_slab', type='top'), 2.9)
    ring(77, 2.95, 'red_carpet', 1.7); ring(77, 1.7, 'smooth_quartz_slab')
    ring(80, 3.9, S('smooth_quartz_slab', type='top')); ring(81, 3.5, S('waxed_oxidized_cut_copper_slab')); ring(81, 2.5, S('waxed_oxidized_cut_copper_slab', type='double'))
    for a in (8, 52, 97, 142, 187, 232, 262): t = math.radians(a); P(w, cx + 3.25 * math.cos(t), 77, cz + 3.25 * math.sin(t), 'marble_col', a, 1.4 * .86)
    for a, n, k in ((22, 'toy_monkey_drum', 1.05), (52, 'toy_ballerina', .82), (82, 'clown', .86), (120, 'horse', .92), (152, 'bear_clock', 1.02), (184, 'toy_ballerina', .82), (216, 'clown', .86), (246, 'toy_monkey_drum', 1.05)):
        t = math.radians(a); P(w, cx + 2.35 * math.cos(t), 77.06, cz + 2.35 * math.sin(t), n, a - 90 if n != 'horse' else a - 180, k)
    for a in (37, 101, 168, 231): t = math.radians(a); x, z = cx + 2.6 * math.cos(t), cz + 2.6 * math.sin(t); lit(w, math.floor(x), 79, math.floor(z), 14)


# ------------------------------------------------------------------ the bath
def bath(w):
    c = w.frame(-18, 69, -117, 0)
    # marble basins with running water along the walls of the hot room
    for x, z in ((4, -16), (5, -16), (11, -16), (12, -16), (3, -13), (3, -12), (3, -11), (13, -13), (13, -12), (13, -11)):
        if c.name(x, 2, z) in ('water_cauldron', 'smooth_quartz_slab'): c.set(x, 2, z, 'air')
        if c.name(x, 3, z) == 'tripwire_hook': c.set(x, 3, z, 'air')
    for x, z, yw in ((5.6, -15.98, 0), (11.4, -15.98, 0), (3.02, -11.5, 270), (13.98, -11.5, 90), (5.4, -6.02, 180), (11.6, -6.02, 180)):
        P(c, x, 2, z, 'kurna', yw, 1.05, on='wall'); X, Z = math.floor(x), math.floor(z + (.3 if z < -15 else -.3 if z > -7 else 0)); X = 3 if x < 4 else 13 if x > 13 else X; solid(c, (X, 2, Z)); c.emit(x, 2.8, z + (.5 if z < -15 else -.5 if z > -7 else 0), 'splash', (.1, 0, .1), 0, 1, 11, 20)
    # light falling through the stars of the dome
    for i, (x, z, k, yw, pt) in enumerate(((8.3, -11.8, 'white', 20, 7), (6.2, -13.2, 'blue', 70, -9), (10.6, -12.9, 'gold', 130, 8), (6.6, -9.6, 'gold', 200, -6), (10.4, -9.6, 'blue', 310, 9))): P(c, x, 3.2, z, 'beam_' + k, yw, 3.1, pitch=pt)
    for x, z, k in ((8.4, -11.6, 'warm'), (6.4, -13, 'cool'), (10.6, -9.8, 'cool')): flat(c, x, 2.52, z, 'flecks_' + k, .8, 30)
    P(c, 8.5, 2.5, -9.7, 'cushions', 10, .6); P(c, 9.9, 2.5, -12.4, 'bathset', 300, .55)
    for x in (3, 13):
        for z in (-16, -7): c.fill(x, 2, z, x, 6, z, 'prismarine_bricks'); c.set(x, 2, z, 'dark_prismarine'); c.set(x, 6, z, 'dark_prismarine')
    for y, s in ((7, 'light_blue_glazed_terracotta'), (8, 'smooth_quartz'), (9, 'smooth_quartz')): c.replace(2, y, -17, 14, y, -6, 'smooth_sandstone', s)
    # vestibule: the small fountain everybody wants to throw a coin into
    c.fill(7, 2, -4, 9, 2, -4, 'air'); P(c, 8.5, 2, -3.5, 'fountain', 0, .84); solid(c, (8, 2, -4)); c.emit(8.5, 3.3, -3.5, 'falling_water', (.25, 0, .25), 0, 1, 7, 20)
    for i, (x, z) in enumerate(((8.1, -3.9), (8.9, -3.2), (8.4, -2.9), (7.9, -3.3))): F._d(c, x, 2.24, z, 'gold_block', (.07, .015, .07), 40 * i)


def lamps(w):
    c = w.frame(-31, 69, -117, 0); r = c.w.rng; ks = ['lamp_red', 'lamp_blue', 'lamp_green', 'lamp_amber', 'lamp_violet', 'lamp_star']
    for i, (x, z, d) in enumerate(((1.8, -9.4, .3), (2.6, -5.8, 1.5), (4.2, -7.8, .9), (4.2, -3.9, 0), (5.9, -5.8, 1.2), (6.0, -9.2, .2), (7.6, -4.0, .5), (7.7, -7.7, 1.4), (9.5, -9.4, .7), (9.6, -5.8, .1), (10.9, -7.9, 1.0), (11.2, -4.0, .4), (3.0, -2.5, .6), (8.4, -2.5, .3))): P(c, x, 8 - d, z, ks[(i * 5 + 1) % 6], i * 31, .48, 'ceiling')
    for x, z, k in ((3.2, -6.2, 'warm'), (6.2, -4.0, 'cool'), (9.4, -6.6, 'warm'), (6.4, -8.6 + 1.8, 'cool')): flat(c, x, 2.06, z, 'flecks_' + k, 1., x * 20)
    P(c, 11.97, 3, -3.6, 'fleckwall_warm', 90, .9, on='wall'); P(c, 1.03, 3, -7.6, 'fleckwall_cool', 270, .9, on='wall'); P(c, 4.2, 3.2, -9.96, 'fleckwall_warm', 0, .8, on='wall')
    c = w.frame(-5, 69, -116, 1)                                    # the same light on the floor of the coffee house
    flat(c, 3.5, 2.0, -6.6, 'flecks_warm', .9); flat(c, 6.6, 2.0, -8.8, 'flecks_cool', .9); flat(c, 12.4, 2.05, -8.2, 'flecks_warm', .9)
    flat(c, 3.9, 7.05, -3.9, 'flecks_warm', .8)


def carpets(w):
    """One carpet does fly.  It is kept on four ropes and used as a tea table."""
    c = w.frame(-56, 69, -117, 0); x, y, z = 7.0, 2.8, -4.7
    P(c, x, y, z, 'carpet_fly', 82, 1.06); P(c, x - .5, y + .42, z, 'tray', 30, .45); P(c, x + .45, y + .42, z + .2, 'fezzes', 0, .4)
    for sx, sz, gx, gz in ((-1, -1, 5.2, -6.2), (-1, 1, 5.0, -3.0), (1, -1, 8.6, -6.3), (1, 1, 8.8, -3.1)):
        A.rope(c, (x + sx * 1.32, y + .42, z + sz * .72), (gx, 2.38, gz), 0, 'yellow_terracotta', .04); F._d(c, gx, 2, gz, 'anvil', .42, 20 * sx)
    c.sign(1, 4, -3, ['会飞的那张', '拴着', '不卖，它恋家'], facing='east', wood='dark_oak', color='yellow', glow=True)
    P(c, 9.2, 5.9, -9.0, 'cloths', 0, .85, on='ceiling'); P(c, 11.0, 2, -3.0, 'rug_a', 0, .7); P(c, 2.6, 2, -5.4, 'rug_e', 90, .9)


# ------------------------------------------------------------------ six futures
def alley(w):
    c = w.frame(-70, 69, -117, 0); tent(c, 1, -5, 3, -2, 6, 'violet'); tent(c, 1, -10, 3, -7, 6, 'teal'); tent(c, 1, -16, 3, -12, 6, 'night'); tent(c, 9, -5, 12, -2, 6, 'red'); tent(c, 9, -10, 12, -7, 6, 'green'); tent(c, 9, -16, 12, -12, 6, 'black')
    # cards: five of them have come true already
    P(c, 1.03, 3.35, -3.4, 'tarot', 270, 1.02, on='wall'); P(c, 2.5, 2, -3.5, 'rug_e', 0, .82); P(c, 3.3, 2, -2.3, 'tabouret', 0, .8); P(c, 3.3, 2.55, -2.3, 'candelabra', 0, .2); lit(c, 3, 3, -3, 11); P(c, 3.4, 2, -4.6, 'cushions', 30, .6); flat(c, 2.2, 2.04, -2.9, 'papers', .5, 10)
    # coffee: three shelves of rivers
    P(c, 2.5, 3.1, -9.97, 'cuprack', 0, 1.1, on='wall'); lit(c, 2, 4, -9, 12); P(c, 1.5, 2, -9.5, 'tabouret', 0, .95); P(c, 1.5, 2.66, -9.5, 'samovar', 30, .6); P(c, 3.5, 2, -7.5, 'sacks', 200, .7); P(c, 1.03, 3.1, -8.3, 'hang_d', 270, .85, on='wall')
    # dreams: fifteen bottles, five to a shelf, corked before breakfast
    P(c, 1.03, 2, -13.1, 'dreamrack', 270, 1.02, on='wall'); solid(c, (1, 2, -14), (1, 2, -13)); lit(c, 2, 3, -13, 12); flat(c, 2.3, 2, -14.6, 'petals', .55, 20); P(c, 2.4, 2, -14.2, 'rug_b', 0, .68); c.sign(3, 4, -12, ['瓶装的梦', '摇一摇', '再打开'], facing='north', wood='dark_oak', color='yellow', glow=True)
    # hands: the head is there for comparison
    P(c, 11, 2.74, -3.5, 'phrenology', 180, .62); P(c, 9.6, 2, -4.4, 'tabouret', 0, .9); P(c, 9.6, 2.62, -4.4, 'book_stack', 40, .42); P(c, 12.4, 2, -4.5, 'vase_red', 0, 1.2); P(c, 12.4, 2, -2.5, 'cushions', 100, .7); lit(c, 11, 4, -5, 11)
    # the bird's office
    P(c, 10.75, 2, -8.6, 'oracle', 90, 1.); solid(c, (10, 2, -9), (10, 2, -8)); flat(c, 9.6, 2, -8.6, 'scraps', .5, 60); P(c, 10.8, 2, -8.5, 'rug_c', 0, .85); lit(c, 11, 4, -9, 12); P(c, 12.4, 2, -9.5, 'sacks', 180, .6)
    q = w.frame(-56, 69, -117, 0)                                    # the passage of the flat next door
    P(q, 8.3, 8.0, -14.03, 'hang_f', 180, .6, on='wall'); P(q, 12.3, 8.2, -14.03, 'mirror', 180, .7, on='wall'); P(q, 11.9, 7, -14.6, 'slipper_rack', 180, .62); P(q, 7.5, 7, -14.7, 'umbrella_closed', 20)
    # the ball: the whole town, and the wind
    c.set(10, 2, -14, 'dark_oak_slab'); P(c, 10.5, 2.5, -13.5, 'globe_town', 25, .86); c.set(10, 3, -14, 'light[level=11]'); flat(c, 10.5, 2.0, -13.5, 'flecks_cool', .95); P(c, 10.5, 2, -13.5, 'rug_e', 90, .95); c.emit(10.5, 3.9, -13.5, 'white_ash', (.3, .3, .3), 0, 1, 6, 12)
    P(c, 12.5, 2, -15.4, 'torchere', 0, .95); lit(c, 12, 3, -16, 11)


# ------------------------------------------------------------------ fuller shops
def shops(w):
    c = w.frame(-5, 69, -100, 1); P(c, 4, 5.75, -3.4, 'bunting', 0, 1.5, on='ceiling'); P(c, 4, 10.6, -5.6, 'bunting', 25, 1.5, on='ceiling'); flat(c, 6.2, 7, -3.2, 'scraps', .8)       # sweets
    c = w.frame(-86, 69, -117, 0)                                    # gambling: shades over the wheel, prizes at the shooting gallery
    P(c, 10.5, 6, -4.5, 'lamp_billiard', 0, 1.05, on='ceiling'); lit(c, 10, 4, -5, 15); flat(c, 11.8, 2, -3.2, 'papers', .8, 15); flat(c, 9.0, 2, -7.4, 'papers', .6, 60)
    P(c, 5.98, 2, -5.2, 'prizes', 90, .8, on='wall'); solid(c, (5, 2, -7), (5, 2, -6), (5, 2, -5)); lit(c, 4, 4, -5, 14); flat(c, 3.0, 2, -4.6, 'scraps', 1., 20); P(c, 3, 5.7, -1.8, 'bunting', 0, 1.6, on='ceiling')
    P(c, 5.0, 2, -13.0, 'roulette', 30, .9, pitch=0); P(c, 5.0, 2, -13.0, 'rug_c', 0, .8); flat(c, 3.2, 2, -13.0, 'straw', 1.); P(c, 6.4, 2, -14.6, 'bottlecrate', 20, 1.); P(c, 4.1, 5.8, -12.4, 'bird_cage_tall', 0, .7, on='ceiling')            # store: last year's wheel
    F.hammock(c, 3, 7, -4, 'south', 'red', 5); P(c, 2.2, 7, -6.0, 'playing_cards', 20, .6); flat(c, 3.8, 7, -3.4, 'papers', .7, 70); P(c, 1.4, 7, -7.0, 'boots', 30, .55)                                                       # the hands sleep over the ducks
    flat(c, 6.0, 7, -13.4, 'straw', 1.2); P(c, 9.6, 7, -13.8, 'horse', 20, 1.6); P(c, 13.4, 7, -13.0, 'carousel', 0, .8); flat(c, 11.8, 7, -12.2, 'scraps', 1.);                                   # loft: a fair that never left
    c = w.frame(-109, 69, -117, 0)                                   # photographer: what the plate sees; backcloths for every climate
    P(c, 4.4, 3.02, -8.72, 'groundglass', 0, .8); P(c, 1.04, 3.0, -12.8, 'cloths', 270, .8, on='wall'); flat(c, 3.4, 2, -8.6, 'papers', .7, 40); P(c, 6.9, 2, -13.2, 'torchere', 0, 1.); P(c, 10.4, 2, -14.5, 'daguerreotype_camera', 180, .72); flat(c, 9.9, 2, -14.2, 'papers', .8, 30); P(c, 10.4, 5.0, -13.05, 'photos', 180, .8)                # the last camera waits for God
    c = w.frame(-118, 69, -117, 0); P(c, 2.8, 3.05, -5.5, 'phrenology', 180, .42); P(c, 4.2, 2, -3.6, 'rug_f', 90, .95); flat(c, 5.0, 2, -7.6, 'papers', .7, 10); P(c, 7.98, 3.4, -6.2, 'cloths', 90, .5, on='wall')
    c = w.frame(-96, 69, -117, 0); flat(c, 3.6, 2, -5.2, 'shavings', .7, 30); P(c, 8.98, 3, -4.6, 'panel_mirror', 90, .85, on='wall'); P(c, 4.6, 2, -10.6, 'bentwood_chair', 200); P(c, 1.03, 2, -10.6, 'vitrine_scent', 270, .85, on='wall'); P(c, 3.2, 2, -11.4, 'rug_d', 0, .75); flat(c, 3.9, 2.04, -11.0, 'papers', .5, 40); P(c, 4.6, 2, -12.4, 'bedpan', 40, .6)
    c = w.frame(-42, 69, -117, 0); flat(c, 6.4, 2, -2.9, 'papers', .5, 70); flat(c, 3.3, 7, -5.8, 'papers', .5, 20)                      # goldsmith: the casting bench, fish on one side, coins on the other
    F.table(c, 3, 2, -13, 'south', 2, 1, 'spruce'); P(c, 3.4, 3.05, -12.5, 'retort_stand', 20, .5)
    for i in range(9): P(c, 2.65 + .16 * (i % 3), 3.05 + .09 * (i // 4), -12.8 + .22 * (i % 4), 'goldfish', 47 * i, .12)
    for i in range(12): F._d(c, 4.1 + .16 * (i % 4), 3.05 + .03 * (i // 8), -12.75 + .2 * (i % 3), 'gold_block', (.11, .03, .11), 30 * i)
    flat(c, 2.6, 2, -14.6, 'shavings', .6, 50); P(c, 3.6, 5.9, -11.4, 'pots', 0, .7, on='ceiling'); P(c, 1.4, 2, -14.6, 'bottlecrate', 80, .75); P(c, 8.6, 7, -15.4, 'trunk_stack', 0, .75); P(c, 9.98, 8, -12.4, 'mirror', 90, .6, on='wall'); P(c, 8.02, 8.1, -12.4, 'portraits', 270, .75, on='wall'); P(c, 8.02, 8.4, -11.0, 'hand', 270, .5, on='wall')
    c = w.frame(-53, 69, -107, 2); c.prop(12.97, 5.2, -3.8, 'poster_company', 1., 90); c.prop(1.03, 5.0, -5.6, 'poster_circus', 1., 270); flat(c, 9.8, 2, -3.4, 'straw', 1.1); flat(c, 3.4, 2, -5.0, 'shavings', 1.)                                                      # hardware
    c = w.frame(-78, 69, -107, 2); P(c, 4.5, 2, -4.4, 'shoetree', 20, .92); solid(c, (4, 2, -5)); flat(c, 5.4, 2, -5.6, 'shavings', .7); P(c, 7.4, 2, -3.0, 'rug_a', 90, .6); P(c, 7.2, 2, -3.2, 'tabouret', 0, .75); P(c, 7.2, 2.51, -3.2, 'boots', 200, .5); P(c, 1.6, 2, -2.6, 'tins', 200, .8); P(c, 1.8, 2, -3.6, 'pumps', 60, .7); P(c, 5.4, 10.9, -12.0, 'cloths_old', 90, .55, on='ceiling'); flat(c, 5.0, 7, -11.6, 'shavings', 1.); flat(c, 6.8, 7, -12.4, 'straw', .9); [P(c, 3.0 + .7 * i, 7, -10.6 - .3 * (i % 2), 'last', 40 * i, .7) for i in range(5)]                                             # shoes
    P(c, 4.6, 5.75, -2.4, 'bunting', 0, 1.4, on='ceiling')
    c = w.frame(-67, 69, -107, 2); flat(c, 2.6, 2, -7.6, 'straw', .9); flat(c, 7.4, 2, -7.2, 'scraps', .6); P(c, 2.4, 2, -3.6, 'rug_d', 0, .85); P(c, 2.2, 2, -3.4, 'crate_toys', 20, .9); P(c, 3.3, 2, -4.2, 'longcase', 330, .8); P(c, 1.5, 2, -2.5, 'sacks', 60, .7); P(c, 8.6, 2, -2.6, 'tabouret', 0, .9); P(c, 8.6, 2.62, -2.6, 'mantel', 200, .4)                                                                    # birds
    c = w.frame(-88, 69, -107, 2); flat(c, 3.0, 2, -4.8, 'shavings', .6, 80); P(c, 3.2, 2, -3.2, 'rug_d', 90, .8); P(c, 3.2, 2, -3.2, 'tabouret', 0, 1.05); P(c, 3.2, 2.73, -3.2, 'spices', 90, .5); P(c, 6.0, 2, -2.8, 'sacks', 0, .85); P(c, 8.4, 2, -5.6, 'rug_b', 0, .7); P(c, 4.4, 2, -4.4, 'cushions', 200, .7)


def touch(w):
    """More things that answer, with reactions the map already has."""
    c = w.frame(-70, 69, -117, 0); c.click(1.5, 2.3, -13.1, 'mac_dream', 1.6, 1.8); c.click(2.5, 2.7, -3.5, 'mac_cards', .8, .6); c = w.frame(-5, 69, -116, 1); c.click(8.4, 2.5, -5.3, 'mac_gramophone', .8, 1.); w.click(1.1, 71.8, -81.4, 'mac_pianola', 1.4, .8)


def stair_sides(w):
    """The tall wooden flank of a stair is the best place in a small house to hang things."""
    for f, z, items in (((-5, 69, -100, 1), -10.98, ((4.5, 2.5, 'sugarpull', .8), (3.2, 2.4, 'pots', .5))), ((-5, 69, -116, 1), -16.98, ((4.6, 2.2, 'toolboard', .75), (4.5, 4.0, 'hang_e', .45), (3.0, 2.3, 'pots', .5))), ((-86, 69, -117, 0), -14.98, ((4.7, 2.3, 'poster', 1.), (3.3, 2.3, 'sabre', .4))),
                        ((-118, 69, -117, 0), -14.98, ((4.5, 2.4, 'portraits', .75), (3.2, 2.3, 'violin', .6))), ((-78, 69, -107, 2), -12.98, ((4.6, 2.5, 'toolboard', .8), (3.2, 2.2, 'scarves', .4))), ((-100, 69, -107, 2), -12.98, ((9.4, 2.4, 'pots', .7), (9.6, 4.2, 'fish_string', .6)))):
        c = w.frame(*f)
        for x, y, n, k in items:
            if n == 'poster': c.prop(x, y + .76, z + .03, 'poster_circus', 1., 0)
            else: P(c, x, y, z, n, 0, k, on='wall')
    c = w.frame(-5, 69, -100, 1)                                     # the landing over the sweet kitchen: everything that has to dry
    for i, x in enumerate((3.0, 4.6)): P(c, x, 7, -8.7, 'tabouret', 0, .9); P(c, x, 7.62, -8.7, ('candy_animals_tray', 'delights')[i], 20 * i, .6)
    P(c, 7.98, 7.9, -11.5, 'sugarpull', 90, .9, on='wall'); flat(c, 4.4, 7, -10.2, 'scraps', .8, 30); P(c, 5.4, 10.8, -9.8, 'herbs', 0, .8, on='ceiling')


def west(w):
    """Behind the rain: cloth that hangs because nobody takes it down, headless company, a wallpaper without a room."""
    c = w.frame(-138, 69, -117, 0); P(c, 8.6, 3.12, -3.45, 'wreath_b', 90, .7, pitch=-90); flat(c, 8.2, 2, -2.6, 'scraps', .9); flat(c, 6.0, 2, -6.4, 'straw', .9); P(c, 10.4, 5.9, -5.4, 'cloths_old', 60, .75, on='ceiling')
    c = w.frame(-150, 69, -117, 0); P(c, 5.4, 3.0, -8.97, 'patterns', 0, 1.05, on='wall'); flat(c, 6.2, 2, -4.6, 'scraps', 1.1, 40); P(c, 9.2, 5.9, -5.2, 'cloths_old', 90, .8, on='ceiling')
    for x, z, k, yw in ((4.3, -3.1, 'dummy_bare', 160), (8.9, -5.0, 'dummy_mould', 240), (3.4, -5.0, 'dummy_bride', 120), (7.4, -2.9, 'dummy_bare', 200)): P(c, x, 2, z, k, yw)
    c = w.frame(-112, 69, -107, 2)
    for x, z, yw in ((3.2, -3.9, 90), (9.4, -4.6, 90), (6.2, -7.4, 0)): P(c, x, 5.9, z, 'cloths_old', yw, .82, on='ceiling')
    P(c, 8.2, 2, -4.6, 'bolts_old', 70, .8); P(c, 3.4, 2, -8.3, 'bolts_old', 20, .8); flat(c, 6.6, 2, -4.2, 'shavings', .9); flat(c, 5.0, 2, -7.6, 'shavings', .8, 90)
    # the family that swam: costumes on the line, a rope with corks across the street, the lifebelt for customers
    c = w.frame(-100, 69, -107, 2); P(c, 4.6, 5.8, -7.5, 'costumes', 0, 1., on='ceiling'); flat(c, 8.6, 2, -3.6, 'straw', .8); P(w, -105.5, 75.2, -111.6, 'swimrope', 90, 2.55); next((c.sign(10, u, v, ['顾客专用', '救生圈一只', '用后归还'], facing='west', wood='warped', color='white', glow=True) or 1 for u, v in ((5, -5), (4, -4), (4, -3), (4, -5)) if not c.is_air(11, u, v) and c.is_air(10, u, v)), None)
    P(c, 8.03, 8.5, -11.6, 'swimrope', 270, 1.3, on='wall'); P(c, 9.6, 10.85, -10.6, 'costumes', 90, .6, on='ceiling'); P(c, 3.0, 2, -4.2, 'bundles', 30, .95); P(c, 3.4, 2, -2.9, 'tins', 330, .9); P(c, 7.4, 2, -3.0, 'basket_fruit', 0, .9)
    c = w.frame(-134, 69, -107, 2); P(c, 5.6, 2, -3.4, 'rug_f', 90, .9); flat(c, 3.4, 2, -5.4, 'papers', .8, 20); P(c, 7.2, 2, -2.5, 'bottlecrate', 10, 1.); P(c, 2.9, 2, -2.4, 'tabouret', 0, .8); P(c, 2.9, 2.55, -2.4, 'accordion', 200, .45)       # the last bar
    for y in range(76, 80):                                          # the eave of the cloth shop ends at the taller wall of its neighbour
        for z in range(-106, -92):
            if w.name(-111, y, z).endswith('_slab'): w.set(-111, y, z, 'light_gray_terracotta')
    w.set(-79, 74, -127, 'red_terracotta')
    # the ruin keeps its paper: a room under the sky
    c = w.frame(-125, 69, -107, 2); b = c._box(1, 71 - 69, -14, 7, 0, -1); TW.cover(w, (b[0], b[2], b[3], b[5]), 71, 4, 'mould_rose')
    P(c, 1.05, 3.1, -9.2, 'mirror', 270, .8, on='wall'); P(c, 6.7, 2, -5.0, 'commode', 100, .85); P(c, 6.7, 2.74, -5.2, 'vase_dry', 0, .6); P(c, 2.2, 2, -5.6, 'wicker_rocking_chair', 60, .8); c.set(2, 2, -6, 'air'); P(c, 6.9, 2.05, -11.4, 'dial', 200, .6, pitch=-78); flat(c, 3.4, 2, -3.2, 'papers', .9, 25); P(c, 4.4, 2, -13.98, 'rack_junk', 0, .95, on='wall'); P(c, 2.0, 2, -10.6, 'bird_cage_tall', 0, .7)


def lane(w):
    """The way to the station, x -150..-144: a company advertisement nobody painted over, tables stacked after the last train."""
    P(w, -143.02, 70.9, -95.6, 'mural', 90, 1.9, on='wall'); P(w, -144.7, 70, -92.6, 'crate_toys', 60, 1.1); F.crates(w, -145, 70, -94, w=1, d=2, h=1, fill='banana_bunch', chance=1.)
    for j in range(4): F._d(w, -149.4 + .08 * (j % 2), 70.05 + .62 * j, -84.6 + .06 * j, 'spruce_planks', (1.5, .08, .9), 88 + 4 * j); [F._d(w, -149.4 + a + .08 * (j % 2), 70.12 + .62 * j, -84.6 + b + .06 * j, 'spruce_planks', (.08, .56, .08), 88 + 4 * j) for a in (-.32, .32) for b in (-.58, .58)] if j < 3 else None
    w.sign(-149, 70, -86, ['炸物摊', '桌子叠好了', '人还没回来'], rot=12, wood='spruce'); P(w, -149.3, 70, -82.6, 'brazier', 0, .9); P(w, -149.2, 70, -87.4, 'sacks', 90, .8)
    P(w, -149.0, 70, -98.0, 'handcart', 100, 1.); A.bench(w.frame(-150, 69, -92, 3), 3, 'tronco'); flora.bush(w, -150, 69, -89); flora.bush(w, -150, 69, -79); flat(w, -147.4, 70, -85.4, 'papers', 1., 30)
    P(w, -149.5, 70.55, -102, 'sheets_line', 90, 1.)


def graves(w):
    G = 71
    flat(w, -126.4, 72.5, -171.4, 'petals', .7); flat(w, -124.8, G + .02, -169.4, 'petals', .8, 30)
    c = w.frame(-89, 70, -172, 1); P(c, 8.98, 2.5, -4.9, 'pots', 90, .6, on='wall'); P(c, 7.03, 1, -5.4, 'broom', 270, .85, on='wall'); P(c, 8.0, 4.95, -4.6, 'herbs', 90, .7, on='ceiling'); P(c, 7.5, 1, -1.6, 'basket_fruit', 0, .8); P(c, 7.03, 2.6, -1.7, 'hang_d_old', 270, .5, on='wall'); flat(c, 7.7, 1, -5.8, 'straw', .6)      # kitchen of the first house
    flat(w, -141.6, G, -169.6, 'petals', .7, 50)


# ------------------------------------------------------------------ the crowd
def feet(w, x, z):
    """Height to stand on in the street: pavement slabs are half a block high, some are missing."""
    n = w.name(math.floor(x), 70, math.floor(z)); return 70.5 if n.endswith('_slab') else 70.


def stand(w, x, z, id, yaw, **k): person(w, x, feet(w, x, z), z, id, yaw, **k)


def crowd(w):
    ITEM = lambda i: '{id:"minecraft:%s",count:1}' % i
    # behind the counters along the church
    c = w.frame(-15, 69, -68, 3)
    for x, id, yw in ((8.6, 'turks_arab_c', 10), (14.4, 'turks_woman_violet', 350), (19.6, 'turks_arab_d', 0), (25.6, 'gypsy_man', 20), (31.4, 'turks_arab_e', 345), (36.4, 'turks_arab_old', 0)): person(c, x, 1, -1.95, id, yw)
    # in front of them
    for x, z, id, yw, k in ((-13.7, -75.7, 'turks_woman_blue', 95, {}), (-13.5, -76.6, 'turks_girl_yellow', 80, {}), (-13.8, -82.4, 'turks_man_white', 100, {}), (-12.9, -87.2, 'townswoman_b', 60, {}), (-13.7, -93.6, 'turks_man_green', 90, {'hand': ITEM('gold_nugget')}), (-13.6, -99.4, 'turks_woman_red', 80, {}), (-10.4, -83.6, 'turks_boy_red', 15, {'hand': ITEM('cookie')}), (-9.8, -85.0, 'child_boy', 10, {}),
                            (-6.7, -87.6, 'child_boy', 272, {}), (-6.7, -86.5, 'turks_girl_yellow', 262, {}), (-6.8, -78.4, 'turks_woman_violet', 285, {}), (-6.6, -95.7, 'turks_arab_b', 95, {}), (-9.2, -98.8, 'townsman_a', 200, {})): stand(w, x, z, id, yw, **k)
    # the star where both legs meet: an accordion, and those who have time
    for x, z, id, yw, k in ((-12.6, -110.3, 'gypsy_man', 300, {'hand': 'accordion'}), (-10.4, -109.4, 'child_girl', 110, {}), (-10.0, -110.6, 'turks_boy_red', 95, {}), (-9.0, -112.4, 'turks_woman_red', 70, {}), (-13.4, -113.6, 'turks_man_blue', 335, {})): stand(w, x, z, id, yw, **k)
    # under the arcade of the coffee house
    c = w.frame(-5, 69, -116, 1)
    for x, z, id, yw in ((1.5, -.55, 'turks_man_white', 270), (3.5, -.6, 'turks_arab_c', 90), (7.5, -.55, 'worker', 270), (9.5, -.6, 'turks_arab_d', 90), (13.5, -.6, 'turks_arab_old', 92)): person(c, x, 2.47, z, id, yw, sit=True, hand=False)
    # second leg: doorways first, then the middle of the street
    for x, z, id, yw, k in ((-36.4, -115.5, 'turks_arab_d', 340, {}), (-48.6, -114.6, 'turks_woman_blue', 190, {}), (-66.3, -115.4, 'gypsy_woman', 20, {}), (-77.4, -115.5, 'turks_man_blue', 30, {}), (-83.5, -115.2, 'worker', 182, {'hand': False}), (-82.2, -115.1, 'turks_man_green', 176, {}), (-84.7, -114.4, 'child_boy', 185, {}),
                            (-100.6, -115.5, 'townswoman_b', 185, {}), (-112.9, -114.6, 'turks_woman_red', 185, {'hand': ITEM('clock')}), (-60.9, -108.6, 'turks_arab_b', 175, {}), (-71.0, -109.4, 'gypsy_man', 10, {}), (-83.4, -108.5, 'turks_arab_e', 190, {}), (-92.0, -109.5, 'turks_woman_violet', 5, {}), (-103.6, -108.5, 'turks_arab_c', 175, {}), (-102.4, -108.8, 'turks_girl_yellow', 160, {}),
                            (-43.0, -110.9, 'worker', 262, {'hand': False}), (-56.6, -111.4, 'townswoman_b', 95, {}), (-47.6, -112.0, 'turks_boy_red', 240, {}), (-69.4, -112.6, 'townsman_a', 100, {}), (-70.8, -112.0, 'turks_arab_old', 280, {}), (-88.6, -111.0, 'turks_woman_blue', 268, {}), (-30.4, -110.9, 'turks_man_white', 20, {}), (-24.4, -112.6, 'turks_woman_red', 262, {}), (-117.6, -112.4, 'turks_man_green', 95, {})): stand(w, x, z, id, yw, **k)
    c = w.frame(-112, 69, -107, 2); person(c, 9.4, 1.98, 1.72, 'turks_arab_old', 10, sit=True, scale=.92)                                            # still in his doorway
    person(w, -147.6, 70, -90.4, 'worker', 20)
    # macaws that were never fetched sit on the masts and lines
    for x, y, z, v, yw in ((-14.5, 78.5, -71.5, 0, 280), (-14.5, 78.5, -85.5, 1, 250), (-14.5, 78.5, -100.5, 0, 300), (-25.5, 78.5, -105.5, 3, 160), (-46.5, 78.5, -105.5, 0, 200), (-16.6, 73.9, -92.0, 1, 270), (-18.4, 74.6, -94.0, 0, 250)): w.animal(x, y, z, 'parrot', yw, '{Variant:%d,Sitting:1b,NoGravity:1b}' % v)
    # little flags where the lanterns are not
    for x in (-21.5, -42.5, -78): P(w, x, 75.7, -111.5, 'bunting', 90, 2.5)
    for z in (-82.5, -106): P(w, -10.2, 76.2, z, 'bunting', 0, 2.9)
