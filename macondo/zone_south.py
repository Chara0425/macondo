"""South blocks of the town, x -62..24, z -17..74: Bruno Crespi's theatre, Petra Cotes' house, Pilar Ternera's house, shops and the second street.

Lots (world x0 z0 x1 z1), * = front to the main street, + = front to the second street (z 24..29)
  theatre * -54 -13 -26 22   Pilar  -62 4 -55 22   store * -25 -16 -15 0   corner bar * -14 -16 -4 -5   barber + -25 10 -16 22   tinsmith + -15 8 -4 22
  photographer * 4 -16 13 -4   music school * 14 -16 24 -1   patio house + 4 -1 24 22
  Petra + -61 31 -29 74   tavern + -24 31 -11 44, cockpit round (-16, 58)   dentist + -8 31 0 43   umbrellas + 1 31 9 43   cage maker + 12 31 24 45   back gardens x -5..24, z 46..74
Lanes: x -62..-55 beside the theatre, x -3..3 from the main street to the second, x -28..-25 and x 10..11 on to the river side.
MAIN_GAPS: the doors on the main street; street.main_street(..., gaps=MAIN_GAPS) keeps trees and lamps away from them.
"""
import math
import os

import numpy as np

from . import arch as A
from . import flora, nbt, people, rp, smooth
from . import furn as F
from . import props_a as pa
from . import props_b as pb
from . import zone_south_props as sp
from .arch import SCHEMES, Scheme, fam
from .blocks import S

MAIN_GAPS = (-59, -44, -36, -20, -9, 0, 8, 19)
G = 69                                       # ground block of the whole zone (x >= 14 north of z -2 lies one lower)
_TURN = {'s': 0, 'w': 1, 'n': 2, 'e': 3}

SCHEMES['teatro'] = Scheme(['stripped_warped_hyphae', 'stripped_warped_hyphae', 'stripped_warped_hyphae', 'stripped_warped_hyphae'], 'green', 'sandstone', 'mangrove', 'mangrove', boards=['warped_planks'], base='green', core=('packed_mud', 'mud_bricks'), cloth=('red', 'yellow'), under='stripped_birch_wood')
SCHEMES['fiesta'] = Scheme(['pink_terracotta', 'stripped_cherry_wood', 'stripped_cherry_wood', 'stripped_cherry_wood'], 'mangle', 'sandstone', 'oxidized_copper', 'oxidized_copper', boards=['cherry_planks'], base='mangrove', cloth=('white', 'red'))
SCHEMES['mostaza'] = Scheme(['yellow_terracotta', 'yellow_terracotta', 'yellow_terracotta', 'stripped_oak_wood'], 'green', 'quartz', 'weathered_copper', 'weathered_copper', boards=['bamboo_planks'], base='green', cloth=('white', 'green'))

SCHEMES['paraguas'] = Scheme(['magenta_terracotta', 'magenta_terracotta', 'magenta_terracotta', 'stripped_cherry_wood'], 'lila', 'sandstone', 'crimson', 'pale_oak', boards=['crimson_planks'], base='crimson', cloth=('pink', 'purple'))


# ------------------------------------------------------------------ own props
def _rabbit(p, x, z, k, a, sit):
    """One rabbit, about 45 cm long; k picks the coat."""
    P = pa
    c = [P.fur('6f7fa6 93a4c4 b6c6dc d4e0ec f2f8fc'), P.fur('56617f 7d8aa8 a2b0c8 c4d0e0 e4ecf4'), P.fur('5a4a48 83706a a8968c cbbcb0 ece2d8'), P.fur('8d8fae b4b6cc d4d5e0 ebebef ffffff'), P.fur('2c2a38 454458 5f6078 82849c a8acc0')][k]
    eye, pink = P.flat('0a0a10 181420 2c2230'), P.flat('b86a7a e0a0a8 f8c8c8')
    with p.at(x, 0, z, 'y', a):
        p.box((-1.9, .4, -3.4), (1.9, 3.6 + sit * .8, .8), c); p.box((-1.6, .5, .6), (1.6, 3.2 + sit, 2.2), c); p.box((-1.5, 2.4 + sit * 1.6, 1.6), (1.5, 5 + sit * 1.6, 4.4), c)
        p.box((-1.35, 4.8 + sit * 1.6, 1.8), (-.45, 8 + sit * 1.6, 2.5), c, rot=('x', -22.5 if not sit and a % 90 == 0 else 0))
        p.box((.45, 4.8 + sit * 1.6, 1.8), (1.35, 8 + sit * 1.6, 2.5), c, rot=('x', -22.5 if not sit and a % 90 == 0 else 0))
        p.box((-.4, 3.1 + sit * 1.6, 4.3), (.4, 3.7 + sit * 1.6, 4.65), pink)
        for s in (1, -1):
            p.box((s * 1.42, 3.5 + sit * 1.6, 2.8), (s * 1.62, 4.3 + sit * 1.6, 3.6), eye); p.box((s * .5, 0, 1.4), (s * 1.6, .6, 3), c); p.box((s * 1.5, 0, -3), (s * 2.3, 1, .2), c)
        p.box((-.8, 1.6, -4.4), (.8, 3, -3.2), P.fur('c4d0e0 e4ecf4 ffffff'))


def _rabbits(seed, n):
    def draw(p):
        r = np.random.default_rng(seed); got = []
        while len(got) < n:
            x, z = r.uniform(-16, 16, 2)
            if all(math.hypot(x - a, z - b) > 8.6 for a, b in got):
                got.append((x, z))
                _rabbit(p, x, z, int(r.choice(5, p=[.38, .24, .1, .2, .08])), float(r.choice([0, 22.5, 45, 90, 112.5, 157.5, 180, 225, 270, 292.5, 315])), int(r.random() < .3))
    draw.__doc__ = 'Rabbits, bluish in the early light, as they pave the yard of Petra Cotes.'
    return draw


def _mule(p):
    """The last mule of Petra Cotes: skin and bones, a rag of velvet curtain hanging from its mouth. Faces south."""
    P = pa; c = P.fur('2e2622 4a3e38 685a50 8a7a6c ab9c8c'); d = P.fur('1c1614 2e2622 443832 5c4e46'); b = P.flat('6a5a4c 9a8a78 c4b6a2'); hoof = P.flat('14100e 241d1a 3a302a')
    v = P.cloth(P.VELVET, freq=2.4)
    p.box((-3.4, 15, -10), (3.4, 21.4, 7), c); p.box((-2.6, 13.4, -8.6), (2.6, 15, 5.6), d); p.box((-.7, 21.4, -11), (.7, 22.6, 7), b)
    for i in range(6): p.box((-3.75, 15.2, -5.6 + i * 2.1), (3.75, 20.4, -4.9 + i * 2.1), b)
    for s in (1, -1):
        p.box((s * 1.2, 19.6, -10.4), (s * 4, 22, -7.4), c); p.box((s * 1.4, 18, 5), (s * 4, 21.6, 7.6), c)
        for z, y in ((5.4, 14.8), (-9, 15.4)):
            p.box((s * 1.6, 7.4, z - 1.1), (s * 3.4, y + 2, z + 1.3), c); p.box((s * 1.7, 6.2, z - .8), (s * 3.5, 8, z + 1.2), b); p.box((s * 1.9, 1.2, z - .6), (s * 3.1, 6.6, z + .7), d)
            p.box((s * 1.6, 0, z - .9), (s * 3.4, 1.6, z + 1.2), hoof)
    with p.at(0, 19.4, 6, 'x', 22.5): p.box((-1.5, -1.6, -.4), (1.5, 2.6, 9), c); p.box((-.5, 2.4, -1), (.5, 4, 8.6), d)
    with p.at(0, 16.6, 13.4, 'x', 22.5):
        p.box((-1.9, -2.4, -1), (1.9, 2.4, 3.6), c); p.box((-1.5, -2.4, 3.4), (1.5, 1.2, 8), d); p.box((-1.6, -2.6, 7.4), (1.6, .6, 9), P.flat('4a3e38 685a50 9a8a78'))
        for s in (1, -1): p.box((s * .7, 2.2, -.8), (s * 2, 8, .4), c); p.box((s * 1.85, .4, 1), (s * 2.1, 1.5, 2.2), P.flat('0a0a10 2c2230'))
    p.box((-1.4, 2.2, 19.6), (1.4, 14, 20.4), v); p.box((-2.6, .4, 19.3), (1.8, 8, 20.1), v); p.box((-3, 0, 17.6), (2.6, .7, 22.4), v)
    p.box((-.5, 8, -12.4), (.5, 20, -11.2), d); p.box((-.9, 5, -12.6), (.9, 9, -11), P.fur('0e0b0a 1c1614 2e2622'))


def _vulture(p):
    """Vulture hunched on a wall. 12 wide, 14 high; faces south."""
    P = pa; b = P.fur('07070b 121218 1f2028 30323c 484c58'); r = P.flat('4a1a1e 7a2c30 a8504c cc8478')
    p.box((-2.4, 2, -3.2), (2.4, 5, 1.4), b); p.box((-3, 4.6, -3.8), (3, 8.8, 2), b); p.box((-1.9, 8, -1.6), (1.9, 10, 2.6), b); p.box((-1.4, 9, 1.4), (1.4, 11.6, 4.2), r)
    p.box((-.6, 9, 4), (.6, 10.4, 5.8), P.flat('5a5048 a89c88 d8ccb8'))
    for s in (1, -1):
        p.box((s * 2.8, 4, -4.4), (s * 3.9, 9.4, 1.4), b); p.box((s * 2.2, 1.2, -5.6), (s * 3.3, 6, -1), b); p.box((s * .6, 0, -.4), (s * 1.4, 2.4, .4), P.flat('5a5048 a89c88'))
        p.box((s * 1.42, 10.2, 2.2), (s * 1.6, 10.9, 2.9), P.flat('f8e8a0 fff8d0'))
    p.box((-1.8, 0, -6), (1.8, 4, -3.4), b)


def _reel(p):
    """Film reel standing on edge, a strip of film running out. 14 wide; front south."""
    P = pa; m = P.metal(P.STEEL); f = P.flat('0c0a0c 1c181c 342c30', gloss=.4)
    for z in (-1.1, .9):
        p.ring('z', (0, 7), 7, 1.1, z, z + .3, m, 8); p.rod('z', (0, 7), z, z + .3, 2, m, 8); [p.box((-.5, 7, z), (.5, 13, z + .25), m, rot=('z', a, (0, 7, z))) for a in (0, 45, -45)]
        p.box((-.5, 1, z), (.5, 7, z + .25), m); p.box((-6, 6.5, z), (0, 7.5, z + .25), m); p.box((0, 6.5, z), (6, 7.5, z + .25), m)
    p.rod('z', (0, 7), -.8, .9, 5.4, f, 8); p.box((6, .1, -.7), (12, .25, .7), f); p.box((5.2, .1, -.7), (6.4, 5, -.4), f)


def _cans(p):
    """Six flat tins of film with paper labels, the top one open. 14 wide, 11 high."""
    P = pa; m = P.metal(P.STEEL, patina=P.RUST); lab = P.paper(P.PAPER, lines=(2, .7))
    for i, (x, z) in enumerate(((0, 0), (.7, -.4), (-.5, .5), (.3, .8), (-.8, -.2))):
        p.rod('y', (x, z), i * 1.8, i * 1.8 + 1.6, 6.6, m, 8); p.box((x - 2.2, i * 1.8 + .2, z + 6.5), (x + 2.2, i * 1.8 + 1.4, z + 6.75), lab)
    p.ring('y', (0, 0), 6.4, .4, 9, 10.4, m, 8); p.rod('y', (0, 0), 9.05, 9.9, 5, P.flat('0c0a0c 1c181c 342c30', gloss=.4), 8); p.rod('y', (0, 0), 9.1, 10.1, 1.6, m, 8)


def _mask(kind):
    def draw(p):
        P = pa; w = P.flat('8a7448 c8ae70 ead49a fbefc8 fffbe8', base=.62); g = P.M_GOLD
        def face(d, W, H):
            k = P.hx('20101a'); r = P.hx('b03030'); x = lambda v: int(v * W / 28); y = lambda v: int(v * H / 34)
            for s in (0, 1):
                a = x(5) if s == 0 else x(17)
                d.pieslice((a, y(9), a + x(6), y(17)), 180, 360, fill=k) if kind == 'joy' else d.polygon([(a, y(11 if s else 14)), (a + x(6), y(14 if s else 11)), (a + x(5), y(16)), (a + x(1), y(16))], fill=k)
                d.line([(a - 1, y(7 if kind == 'joy' else (5 if s else 9))), (a + x(6), y(7 if kind == 'joy' else (9 if s else 5)))], fill=P.hx('6a4a20'), width=1)
            if kind == 'joy': d.chord((x(5), y(16), x(22), y(30)), 0, 180, fill=k); d.chord((x(9), y(24), x(18), y(30)), 180, 360, fill=r)
            else: d.pieslice((x(6), y(21), x(21), y(34)), 180, 360, fill=k); d.line([(x(6), y(17)), (x(5), y(21))], fill=P.hx('5a9ac0'), width=2)
        p.box((-7, 2, -.8), (7, 17, 1), w, art={'south': face}); p.box((-6, .4, -.6), (6, 2.2, .8), w); p.box((-5.6, 17, -.6), (5.6, 18.6, .8), w); p.box((-8, 5, -.6), (-6.8, 15, .5), w)
        p.box((6.8, 5, -.6), (8, 15, .5), w); p.box((-1, 7, .8), (1, 11, 2), w)
        for s in (1, -1):
            p.box((s * 7.4, 9.5, -.4), (s * 9.2, 11.2, .4), P.M_GOLD); p.box((s * 8.2, -6, -.3), (s * 9.4, 10, .1), P.cloth(P.VELVET, freq=1.6))
            p.box((s * 6.2, -8, -.3), (s * 7.4, 3, .1), P.cloth('6a4a10 a87c18 dcb038 f8dc70', freq=1.6))
    draw.__doc__ = 'Greek mask of %s in gilded plaster with ribbons, for a wall. 18 wide, 26 high; hangs with its back at the north side.' % ('comedy' if kind == 'joy' else 'tragedy')
    return draw


def _turkey(p):
    """Roast turkey on a silver dish with lemon and parsley. 26 wide."""
    P = pa; b = P.flat('4a1c0c 7a3412 ac5418 d47c2c f0ac5c', mottle=.3, scale=2, gloss=.35); s = P.M_SILVER
    p.rod('y', (0, 0), 0, .8, 9, s, 8); p.box((-13, .4, -6), (13, 1.2, 6), s); p.box((-7, 1.2, -4.6), (6, 7, 4.6), b); p.box((-6, 6.4, -3.4), (4, 8.6, 3.4), b)
    p.box((5, 2, -3), (8, 5.6, 3), b)
    for k in (1, -1): p.box((3, 2, k * 4), (9, 5, k * 6.4), b); p.box((8.6, 3, k * 4.6), (12.4, 4.2, k * 5.8), P.flat('b8a890 ece0c8 fffaf0')); p.box((-5, 3.4, k * 4.4), (1, 6, k * 5.8), b)
    for x, z in ((-10, 3), (-10.6, -2), (10.4, 0), (-8, -5)): p.cube(x, 1.2, z, 2.2, 1.4, 2.2, P.flat('a88c10 e8c820 fff060')); p.cube(x + 1.6, 1.2, z + 1.2, 1.6, 1.2, 1.6, P.flat(P.LEAF))


def _eggs(p):
    """Thirty raw eggs broken into a wash bowl, shells beside it. 16 wide."""
    P = pa; p.lathe(0, 0, [(0, 1, 3.4), (1, 2.4, 5), (2.4, 4, 6.6)], P.china(P.CHINA)); p.ring('y', (0, 0), 7, .7, 3.8, 4.6, P.china(P.BLUE), 8)
    p.rod('y', (0, 0), 3.6, 4.1, 6.2, P.flat('c8b878 e8dca8 f8f0d0', gloss=.4, alpha=255), 8); r = np.random.default_rng(4)
    for i in range(11): a, d = r.uniform(0, 6.28), 4.6 * math.sqrt(r.random()); p.cube(d * math.cos(a), 4.05, d * math.sin(a), 1.7, .9, 1.7, P.flat('c86c08 f0a018 ffd048', gloss=.5))
    for i in range(7): a = r.uniform(0, 6.28); p.cube(9.2 * math.cos(a) - .5, 0, 8.6 * math.sin(a), 1.8, 1.1, 1.6, P.flat('c4a886 e8d4b4 fff4e0'))


def _bucket(p):
    """Champagne in a silver bucket of ice, two coupes and a cork. 18 wide, 20 high."""
    P = pa; s = P.M_SILVER; g = P.flat('08180c 123018 1f4c26 3a7a3c', gloss=.7); gl = P.glass(P.GLASSW, a0=70)
    p.lathe(0, 0, [(0, 1, 3.4), (1, 5, 4), (5, 8.4, 4.6)], s); p.ring('y', (0, 0), 5.2, .8, 8.2, 9, s, 8); p.rod('y', (0, 0), 8, 8.5, 4.2, P.flat('8cc3e6 d9f2fb ffffff'), 8)
    with p.at(.6, 6, 0, 'z', -22.5): p.rod('y', (0, 0), 0, 8, 1.9, g, 8); p.rod('y', (0, 0), 8, 13, .9, P.M_GOLD, 8); p.box((-1.6, 3, 1.7), (1.6, 6.4, 2), P.paper(P.CREAM, lines=(2, .6)))
    for x, z in ((8, 3), (7.4, -4)):
        p.rod('y', (x, z), 0, .3, 1.6, gl, 8); p.rod('y', (x, z), .3, 3.4, .35, gl, 4); p.rod('y', (x, z), 3.4, 5.2, 2.2, gl, 8)
        p.rod('y', (x, z), 3.6, 4.8, 1.9, P.flat('d8a838 f0cc68 ffe8a0', gloss=.4), 8)
    p.cube(-7, 0, 4, 1.4, 1.6, 1.4, P.flat('8a6438 b8905c d8b888'))


def _bones(p):
    """A plate after the contest: bones, orange peel, a napkin. 14 wide."""
    P = pa; p.rod('y', (0, 0), 0, .7, 6.6, P.china(P.CHINA), 8); b = P.flat('b8a890 ece0c8 fffaf0')
    for x, z, a in ((-2, 1, 45), (2, -1, 0), (0, 3, 22.5), (1, 1, 90), (-3, -2, 112.5)):
        with p.at(x, .7 + abs(a) / 200, z, 'y', a): p.box((-3, 0, -.4), (3, .8, .4), b); [p.box((s * 2.4, -.1, -.9), (s * 3.6, 1, .9), b) for s in (1, -1)]
    for x, z in ((-7, 3), (6, 4), (5, -5)): p.cube(x, .1, z, 2, .7, 1.6, P.flat('c06010 e88820 ffb850'))


def _dentist_chair(p):
    """Dentist's chair of worn brown leather on an iron column, headrest up, spittoon at its arm. 20 wide, 28 high; the patient looks south."""
    P = pa; L = P.leather(P.LEATH, stitch='d8b070 f0d8a0'); m = P.M_IRON; w = P.china(P.CHINA)
    p.lathe(0, 0, [(0, 1, 6), (1, 2, 4.6), (2, 7, 1.8)], m); p.box((-5, 7, -5), (5, 9.4, 6), L); p.box((-4.6, 9, -6.4), (4.6, 21, -4.2), L, rot=('x', -22.5, (0, 9, -5.4)))
    with p.at(0, 20, -9.6, 'x', -22.5): p.box((-.7, 0, -.6), (.7, 3, .6), m); p.box((-2.6, 3, -.8), (2.6, 6.4, 1), L)
    for s in (1, -1): p.box((s * 5, 12, -5), (s * 6.4, 13.4, 5), L); p.box((s * 5.4, 8, 2.6), (s * 6, 12, 3.4), m)
    p.box((-4, 2.6, 8.4), (4, 3.4, 13), m); p.box((-.8, 3, 5.6), (.8, 7.4, 6.8), m, rot=('x', -22.5)); p.box((-3, 4.8, 6), (3, 5.4, 9), m)
    p.rod('y', (9.4, 2), 0, 11, .6, m, 8); p.lathe(9.4, 2, [(11, 12, 1.4), (12, 14, 2.8)], w); p.rod('y', (9.4, 2), 13.6, 13.9, 2.2, P.flat('a83838 d87070 f0b0b0'), 8)


def _drill(p):
    """Treadle drill of the dentist: big wheel, cord, jointed arm with the bit. 14 wide, 32 high."""
    P = pa; m = P.M_IRON; b = P.M_BRASS
    p.box((-6, 0, -4), (6, 1.2, 4), m); p.box((-3.6, 1.6, .6), (3.6, 2.2, 7), m, rot=('x', 22.5)); p.rod('y', (0, -1.6), 1, 24, .7, m, 8)
    p.ring('z', (0, 9), 6.4, .9, .2, 1, m, 8); [p.box((-.3, 3.4, .4), (.3, 14.6, .8), m, rot=('z', a, (0, 9, .6))) for a in (0, 45, -45)]; p.rod('z', (0, 9), 0, 1.4, 1.3, b, 8)
    for x in (-3, 3): p.box((x * .2 - .12, 9, .4), (x * .2 + .12, 24, .6), P.flat('6a4a2a 9a7a4a'))
    p.ring('z', (0, 24), 1.9, .7, -.2, .8, b, 8); p.rod('y', (0, -1.6), 24, 27, 1, b, 8)
    with p.at(0, 26, -1.2, 'x', 22.5): p.box((-.4, -.4, 0), (.4, .4, 9), b)
    with p.at(0, 22.6, 7.2, 'x', 45): p.box((-.3, -.3, 0), (.3, .3, 6), b)
    p.rod('y', (0, 11.4), 13.4, 18.4, .5, P.M_STEEL, 8)


def _teeth(p):
    """Enamel tray with forceps, gauze and a gold tooth among the other ones. 16 wide."""
    P = pa; e = P.china(P.CHINA, P.BLUE, lambda c: (np.minimum(np.minimum(c.i, c.w - 1 - c.i), np.minimum(c.j, c.h - 1 - c.j)) == 0) * 1.); p.box((-8, 0, -5), (8, .8, 5), e); m = P.M_STEEL
    for s in (1, -1): p.box((-6, .9, s * .7 - 2.3), (3, 1.7, s * .7 - 1.5), m, rot=('y', 0)); p.box((3, .9, s * .35 - 2.2), (5.4, 1.9, s * .35 - 1.6), m)
    r = np.random.default_rng(9)
    for i in range(9): p.cube(r.uniform(-6, 6), .8, r.uniform(.6, 4), 1, 1.3, .9, P.flat('c8a820 f8dc50 ffffb0') if i == 5 else P.flat('b8a890 ece0c8 fffaf0')); 
    p.cube(6, .8, -2.4, 2, 1.6, 2.4, P.flat('d8d0c8 f8f4f0 ffffff'))


def _tins(p):
    """New tin ware: funnel, jug, grater, candle mould, two mugs, all bright. 30 wide, 14 high."""
    P = pa; m = P.metal('3a4048 5e6872 8a96a0 b6c2ca dce4e8 f8fcfe', brush=.14)
    p.lathe(-10, 0, [(0, 8, 3.4), (8, 10, 2.6), (10, 11, 3)], m); p.box((-7, 2, -.5), (-5, 3, .5), m); p.box((-5.6, 3, -.5), (-4.8, 8, .5), m); p.box((-7, 7.6, -.5), (-5, 8.4, .5), m)
    p.box((-14.6, 8, -.6), (-12.6, 10.6, .6), m)
    p.lathe(-1.4, 1, [(0, 4, .8), (4, 6, 1.8), (6, 8, 3), (8, 9.6, 4)], m); p.box((4, 0, -2), (8, 11, -1.2), P.Mat(P.STEEL, lambda c: np.where((c.i % 3 == 1) & (c.j % 3 == 1), .1, .7)))
    p.box((4, 0, 1.2), (8, 11, 2), P.Mat(P.STEEL, lambda c: np.where((c.i % 3 == 1) & (c.j % 3 == 1), .1, .7))); p.box((4, 10.6, -2), (8, 11.6, 2), m)
    p.box((4, 11.4, -.5), (4.8, 14, .5), m); p.box((7.2, 11.4, -.5), (8, 14, .5), m); p.box((4, 13.4, -.5), (8, 14, .5), m)
    for x, z in ((11.6, 2), (13, -3)): p.rod('y', (x, z), 0, 4, 1.9, m, 8); p.box((x + 1.8, 1, z - .3), (x + 3, 3.2, z + .3), m)


def _tin_star(p):
    """Star lantern of pierced tin with coloured panes, lit. Hangs from its ring; 20 wide, 26 high."""
    P = pa; m = P.metal('3a4048 5e6872 8a96a0 b6c2ca dce4e8 f8fcfe', patina=P.RUST); g = P.flat('d8601c f8a838 ffe080', ao=0, bev=0)
    for a, k in ((0, 'c83028 f05848 ffa088'), (45, '1c60b8 4898e8 a8d8f8')):
        with p.at(0, 10, 0, 'z', a): p.box((-5, -5, -1.8), (5, 5, 1.8), P.flat(k, ao=0, bev=0), light=9); p.ring('z', (0, 0), 7.4, .7, -2.1, 2.1, m, 4)
    for x, y in ((0, 18.6), (0, 1.4), (8.6, 10), (-8.6, 10)): p.cube(x, y - 1.2, 0, 2.2, 2.4, 1.6, m)
    p.box((-2.4, 7.6, -2.5), (2.4, 12.4, 2.5), g, light=15); p.box((-.3, 19, -.3), (.3, 25, .3), m); p.ring('z', (0, 25), 1.2, .4, -.2, .2, m, 8)


def _drum(p):
    """Raffle drum of wire on a stand with a crank, numbered balls inside. 20 wide, 20 high."""
    P = pa; b = P.M_BRASS; w = P.W_MAHOG
    p.box((-9, 0, -5), (9, 1.4, 5), w); [p.box((s * 8, 1, -1), (s * 9.2, 12, 1), w) for s in (1, -1)]; p.rod('x', (11, 0), -10, 12, .5, b, 8)
    for x in (-6.6, -2.2, 2.2, 6.2): p.ring('x', (11, 0), 7, .4, x, x + .5, b, 8)
    for a in range(8): p.box((-6.6, 17.6, -.25), (6.6, 18, .25), b, rot=('x', (a % 4 - 2) * 45, (0, 11, 0))) if a < 4 else None
    r = np.random.default_rng(2)
    for i in range(12):
        p.cube(r.uniform(-5, 5), 5 + r.uniform(0, 2.4), r.uniform(-3, 3), 2, 2, 2, P.flat(['b02020 e04030 ff9080', '205098 4080d0 a0d0f8', 'c8a020 f0d040 fff8a0', '2c7a30 50b050 b0f0a0', 'c8c0b8 f0ece8 ffffff'][i % 5]))
    p.box((11.4, 10.4, -.5), (12.2, 15, .5), b); p.cube(12.6, 14.4, 0, 1.6, 1.6, 1.6, w)


def _cot_after(p):
    """Splintered end of a theatre bench: broken boards, bent nails, a lost shoe. 40 wide."""
    P = pa; w = P.wood(P.OAK, knots=2); r = np.random.default_rng(12)
    for i in range(9):
        L = r.uniform(5, 16); a = float(r.choice([0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5]))
        with p.at(r.uniform(-9, 9), i * .28, r.uniform(-7, 7), 'y', a): p.box((-L / 2, 0, -1.1), (L / 2, .9, 1.1), w); p.box((L / 2, .2, -.9), (L / 2 + r.uniform(1, 3), .7, .1), P.flat('a88050 e0c090 fff0c8'))
    with p.at(6, 0, 7, 'z', 45): p.box((-1, 0, -1), (12, 1, 1), w)
    p.box((-13, 0, 4), (-9, 1, 6), P.W_EBONY); p.box((-13, 1, 4), (-11, 3, 6), P.leather(P.LBLACK)); p.box((-11, 1, 4.1), (-8.6, 1.8, 5.9), P.leather(P.LBLACK))


OWN = {'south_rabbits_a': (_rabbits(3, 9), 1., 1), 'south_rabbits_b': (_rabbits(8, 8), 1., 1), 'south_rabbits_c': (_rabbits(21, 5), 1., 1), 'south_mule': (_mule, .92, 1.5), 'south_vulture': (_vulture, .9, 1.5), 'south_reel': (_reel, .55, 2),
       'south_cans': (_cans, .42, 2), 'south_mask_joy': (_mask('joy'), 1., 2), 'south_mask_woe': (_mask('woe'), 1., 2), 'south_turkey': (_turkey, .5, 2), 'south_eggs': (_eggs, .5, 2), 'south_champagne': (_bucket, .42, 2),
       'south_bones': (_bones, .42, 2), 'south_dentist_chair': (_dentist_chair, .8, 1.5), 'south_drill': (_drill, .8, 2), 'south_teeth': (_teeth, .35, 2), 'south_tins': (_tins, .5, 2), 'south_star': (_tin_star, .55, 2),
       'south_raffle': (_drum, .6, 2), 'south_wreck': (_cot_after, 1., 1.5), **sp.OWN}


def props(names=None):
    """Writes this zone's own models into the resource pack."""
    for n in names or OWN:
        fn, s, d, *k = OWN[n]; p = pa.Prop(n, d, **(k[0] if k else {})); fn(p); p.write()
    if names: return
    sp.build()
    from PIL import Image
    im = Image.open(os.path.join(rp.NS, 'textures', 'painting', 'cinema_screen.png')).convert('RGBA'); sq = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    sq.paste(im.resize((128, 96), Image.NEAREST), (0, 0)); rp.texture('item/south_screen', sq)
    e = rp.box((-16, -10, 7.8), (32, 26, 8.2), {'south': '#0', 'north': '#0'}, 'south', uv={'south': [0, 0, 16, 12]})
    rp.model('south_screen', [e], {'0': 'item/south_screen'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})


def own(c, x, y, z, name, yaw=0, scale=1., pitch=0, on='floor', vr=.6):
    """One of the zone's props on height y, its middle over (x, z); on='wall': (x, z) on the wall plane, y the middle; on='ceiling': hangs from y."""
    s = OWN[name][1] * scale; b, _ = F._size(name)
    if on == 'floor': y -= b[1] * s
    if on == 'ceiling': y -= b[4] * s
    if on == 'wall': d = -b[2] * s + .005; x -= math.sin(math.radians(yaw)) * d; z += math.cos(math.radians(yaw)) * d
    c.prop(x, y, z, name, s, yaw, pitch, '{view_range:%.2ff}' % vr)


def pic(c, x, y, z, name, yaw=0, W=None, H=None, on='wall', sky=False, vr=.6):
    """Flat picture of the zone, its middle at (x, y, z). on='wall': a hair in front of the wall plane (x, z); on='floor': lying on height y, its top to the north when yaw=0; on='ceiling': the same, looking down. W, H in blocks (else real size)."""
    w, h = sp.FLAT[name][1:3]; W, H = W or w / 16, H or h / 16 * (W * 16 / w if W else 1); a = math.radians(yaw)
    if on == 'wall': x, z = x - math.sin(a) * .014, z + math.cos(a) * .014
    c.prop(x, y + (.015 if on == 'floor' else -.015 if on == 'ceiling' else 0), z, name, (W * 16 / w, H * 16 / h, 1.), yaw + 180 * (on == 'ceiling'), {'wall': 0, 'floor': -90, 'ceiling': 90}[on], '{%sview_range:%.2ff}' % ('brightness:{sky:15,block:0},' if sky else '', vr))


def brolly(c, x, y, z, kind, yaw=0, s=.55, pitch=0, sky=False):
    """Open umbrella in one of the colours of sp.BROLLIES; y = the end of its handle, or, turned over with pitch=180, the tip."""
    c.prop(x, y + 1.0625 * s, z, 'south_brolly_' + kind, s, yaw, pitch, '{%sview_range:%.1ff}' % ('brightness:{sky:15,block:0},' if sky else '', 1. if sky else .6))


# ------------------------------------------------------------------ small tools
def lot(w, x0, z0, x1, z1, face, base=G):
    """Frame of a building: front on local z=0 looking south, x=0 its left end seen from the street, the lot running back to negative z, y=0 the ground block."""
    x, z = {'s': (x0, z1), 'n': (x1, z0), 'e': (x1, z1), 'w': (x0, z0)}[face]
    return w.frame(x, base, z, _TURN[face])


def blot(c, x0, y0, z0, x1, y1, z1, ramp, scale=3., seed=0, only=None):
    """Fill a box with soft blotches: list neighbours lie side by side."""
    ys, zs, xs = (q.ravel() for q in np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1]); X, Y, Z = A._wpts(c, xs, ys, zs)
    q = A.noise(X, Y, Z, scale, 101 + seed) * .85 + A.noise(X, Y, Z, 1.1, 131 + seed) * .15; q = np.clip((q - .5) * 1.7 + .5, 0, .999); ids = A._pick(q, ramp)
    c.paint(xs, ys, zs, lambda a, b, d: ids, only)


def body(c, x0, z0, x1, z1, h, sch, style='cal', F1=1, wear=.3, sides='snew', y=0, top=0, pilasters=(), **k):
    """A house as a solid block: foundation, floor level F1, painted outer skin (one block), earth core for room() to carve, ceiling boards at F1+h+1.
    y > 0: an upper storey on that floor block. top: more courses of skin above the ceiling."""
    f = y or F1
    if not y: c.fill(x0, 0, z0, x1, F1, z1, 'stone_bricks')
    else: c.fill(x0, f, z0, x1, f, z1, 'spruce_planks')
    c.fill(x0, f + 1, z0, x1, f + h, z1, 'packed_mud'); c.fill(x0, f + h + 1, z0, x1, f + h + 1, z1, 'spruce_planks')
    for s in sides:
        a = {'s': (x0, z1, x1, z1), 'n': (x0, z0, x1, z0), 'w': (x0, z0, x0, z1), 'e': (x1, z0, x1, z1)}[s]; lo = f if y else 1
        A.wall(c, *a, lo, f + h + 1 - lo + 1 + top, style, A.scheme(sch).upper(1) if y else sch, wear, s, **{'plinth': 0 if y else F1, 'pilasters': pilasters if s == 's' else (), **k})


_RIM = {'star': 'polished_diorite', 'blue': 'light_blue_terracotta', 'sun': 'terracotta', 'check': 'polished_andesite', 'brick': 'bricks', 'diamond': 'granite'}
_TILES = tuple(_RIM)


ROOMS = []                                                            # every room carved, for trim()


def room(c, x0, z0, x1, z1, h, wall, dado=None, dh=1, frieze=None, floor='ladrillo', ceil=None, beam='dark_oak', axis='z', beams=None, F1=1, y=0, skip='', cen=None, paper=None, rough=False):
    """Carve a room (free cells x0..x1, z0..z1, h high) out of the body and paint it: wall colour (a block, or a list for blotches), dado of dh courses,
    frieze under the ceiling, floor pattern, boards and beams overhead. skip: sides whose wall is left alone. rough: mix the colours of the list, for workshops and mud.
    cen: stencilled border with a rail over the dado (sp.CENEFAS); paper: wallpaper between dado and frieze (sp.WALLPAPER); both are hung by trim()."""
    f = y or F1; c.clear(x0, f + 1, z0, x1, f + h, z1); ROOMS.append((c, x0, z0, x1, z1, f, h, dh if dado else 0, 1 if frieze else 0, cen, paper))
    if isinstance(wall, list) and not rough: wall = wall[0]
    for s in 'nswe':
        if s in skip: continue
        a, b, d, e = {'n': (x0 - 1, z0 - 1, x1 + 1, z0 - 1), 's': (x0 - 1, z1 + 1, x1 + 1, z1 + 1), 'w': (x0 - 1, z0 - 1, x0 - 1, z1 + 1), 'e': (x1 + 1, z0 - 1, x1 + 1, z1 + 1)}[s]
        if isinstance(wall, list): blot(c, a, f + 1, b, d, f + h, e, wall, 2.6, 7)
        else: c.fill(a, f + 1, b, d, f + h, e, wall)
        if dado: c.fill(a, f + 1, b, d, f + dh, e, dado)
        if frieze: c.fill(a, f + h, b, d, f + h, e, S(frieze, axis='x' if s in 'ns' else 'z') if frieze.endswith(('_log', '_wood')) else frieze)
    if floor in _TILES: F.tiles(c, x0, z0, x1, z1, f, floor, None if min(x1 - x0, z1 - z0) < 5 else _RIM[floor])
    elif floor: A.floor(c, x0, z0, x1, z1, f, floor)
    if ceil: c.fill(x0, f + h + 1, z0, x1, f + h + 1, z1, ceil)
    if beam:
        for t in beams if beams is not None else range((x0 if axis == 'z' else z0) + 1, (x1 if axis == 'z' else z1) + 1, 3):
            c.fill(*((t, f + h, z0, t, f + h, z1) if axis == 'z' else (x0, f + h, t, x1, f + h, t)), S(beam + '_slab', type='top'))


def trim(w):
    """Hangs borders and wallpaper in all rooms: only where the wall is a plain full block with free air before it."""
    full = F._FULL; shut = set()
    for e in w.ents:                                                  # behind a picture no rail
        if e['id'] == 'minecraft:painting':
            X, Y, Z = (int(q) for q in e['block_pos']); wd, hg = _psize(e['variant']); f = int(e['facing']); r = {0: (1, 0), 2: (-1, 0), 1: (0, 1), 3: (0, -1)}[f]; o = -((wd - 1) // 2)
            shut |= {(X + r[0] * (o + i), Y - (hg - 1) // 2 + j, Z + r[1] * (o + i)) for i in range(wd) for j in range(hg)}
    leaves = [n + '_leaves' for n in ('azalea', 'flowering_azalea', 'birch', 'mangrove', 'pale_oak', 'oak', 'jungle', 'acacia', 'dark_oak', 'cherry', 'spruce')]
    for c, x0, z0, x1, z1, f, h, dh, fr, cen, paper in ROOMS:
        c.replace(x0 - 1, f + 1, z0 - 1, x1 + 1, f + h, z1 + 1, leaves, 'air')                       # no branch comes in at a window
        for s in 'nswe' if cen or paper else '':
            n = x1 - x0 + 1 if s in 'ns' else z1 - z0 + 1; yaw = {'n': 0, 's': 180, 'w': -90, 'e': 90}[s]
            cell = lambda i, y, d: (x0 + i, y, z0 - 1 + d) if s == 'n' else (x0 + i, y, z1 + 1 - d) if s == 's' else (x0 - 1 + d, y, z0 + i) if s == 'w' else (x1 + 1 - d, y, z0 + i)
            ok = lambda i, y: full[c.w._get(*c.pt(*cell(i, y, 0)))] == 1 and not full[c.w._get(*c.pt(*cell(i, y, 1)))] == 1
            def runs(good):
                i = 0
                while i < n:
                    j = i
                    while j < n and good(j): j += 1
                    if j > i: yield i, j - i
                    i = j + 1
            def at(u, y, d=.018):                                         # a display is lit by the cell it lies in: keep it out of the wall
                return {'n': (x0 + u, y, z0 + d), 's': (x0 + u, y, z1 + 1 - d), 'w': (x0 + d, y, z0 + u), 'e': (x1 + 1 - d, y, z0 + u)}[s]
            yb = f + 1 + dh
            if cen:
                for i, L in runs(lambda i: ok(i, yb) and tuple(c.pt(*cell(i, yb, 1))) not in shut):
                    k = math.ceil(L / 3.5); q = L / k; m = min(3, max(1, round(q)))
                    for t in range(k): X, Y, Z = at(i + q * (t + .5), yb + .02); c.prop(X, Y, Z, f'south_cen_{cen}_{m}', (q / m, 1., 1.), yaw, 0, '{view_range:.5f}')
            if paper == 'flood':                                          # four years of water, floor to ceiling
                for i, L in runs(lambda i: all(full[c.w._get(*c.pt(*cell(i, f + 1 + v, 0)))] == 1 for v in range(h))):
                    while L > 0: m = 3 if L >= 3 else L; X, Y, Z = at(i + m / 2, f + 1 + h / 2, .012); c.prop(X, Y, Z, f'south_fl_{m}_{(i + 2 * "nswe".index(s)) % (7 - m)}', (1., h / 2.5, 1.), yaw, 0, '{view_range:.6f}'); i += m; L -= m
            elif paper:
                H = h - dh - fr
                for i, L in runs(lambda i: all(full[c.w._get(*c.pt(*cell(i, yb + v, 0)))] == 1 for v in range(H))):
                    while L > 0:
                        m = 3 if L >= 3 else L; X, Y, Z = at(i + m / 2, yb + H / 2, .008); c.prop(X, Y, Z, f'south_wp_{paper}_{m}{min(H, 3)}', (1., H / min(H, 3), 1.), yaw, 0, '{view_range:.6f}'); i += m; L -= m
                for i in range(n):                                        # and over the doors
                    v = H
                    while v > 0 and full[c.w._get(*c.pt(*cell(i, yb + v - 1, 0)))] == 1: v -= 1
                    if 0 < v < H: k = H - v; X, Y, Z = at(i + .5, yb + v + k / 2, .008); c.prop(X, Y, Z, f'south_wp_{paper}_1{min(k, 3)}', (1., k / min(k, 3), 1.), yaw, 0, '{view_range:.6f}')


def _psize(v):
    from PIL import Image
    im = Image.open(os.path.join(rp.NS, 'textures', 'painting', v.split(':')[1] + '.png')) if v.startswith('macondo') else None
    return (im.width // 32, im.height // 32) if im else {'pond': (3, 4), 'baroque': (2, 2), 'plant': (1, 1), 'sunset': (2, 1), 'prairie_ride': (1, 2)}[v.split(':')[1]]


def _at(side, u, line, w, y):
    return (u if side == 's' else u + w - 1, y, line) if side in 'sn' else (line, y, u + w - 1 if side == 'e' else u)


_IN = {'s': (0, -1), 'n': (0, 1), 'e': (-1, 0), 'w': (1, 0)}


def cut(c, side, u, line, w, h, y, depth, sill=None):
    """Open the inner layers of a thick wall behind a hole in the outer one."""
    dx, dz = _IN[side]
    for d in range(1, depth + 1):
        a = (u, line + dz * d, u + w - 1, line + dz * d) if side in 'sn' else (line + dx * d, u, line + dx * d, u + w - 1)
        c.clear(a[0], y, a[1], a[2], y + h - 1, a[3])
        if sill: c.fill(a[0], y, a[1], a[2], y, a[3], sill)


def door(c, side, u, line, w=2, h=3, sch='cal_verde', y=2, depth=1, **k):
    """Street door in a thick wall: u = lower coordinate of the hole along the wall, line = the outer wall layer; the inner layers are opened too."""
    A.door(A.face(c, *_at(side, u, line, w, y), side), w, h, sch, **{'step': False, **k}); cut(c, side, u, line, w, h, y, depth)


def win(c, side, u, line, w=2, h=2, sch='cal_verde', kind='shutters', y=3, depth=1, sill=None, **k):
    """Window in a thick wall; kind reja, shutters, arch. sill: block (slab, trapdoor, pot) standing in the inner niche."""
    f = A.face(c, *_at(side, u, line, w, y), side); {'reja': A.window_reja, 'shutters': A.window_shutters, 'arch': A.window_arch}[kind](f, w, h, sch, **k)
    cut(c, side, u, line, w, h, y, depth, sill)


def idoor(c, x, z, facing, kind='spruce', y=2, open=False, hinge='left', top='flat'):
    """Inner door in a one-block hole, a panel above it."""
    c.clear(x, y, z, x, y + 2, z); c.door(x, y, z, facing, kind, hinge, open)
    c.set(x, y + 2, z, S(('dark_oak' if kind in ('dark_oak', 'mangrove', 'crimson') else 'spruce') + '_trapdoor', facing=facing, open=True) if top == 'flat' else top)


def lantern(c, x, y, z, chain=0, kind='lantern'):
    """Lantern in cell y, hanging on `chain` links."""
    if chain: c.fill(x, y + 1, z, x, y + chain, z, S('iron_chain', axis='y'))
    c.set(x, y, z, S(kind, hanging=True))


def glow(c, x0, z0, x1, z1, y, level=8, every=4):
    """Invisible light under a ceiling where the visible lamps do not reach."""
    for x in range(x0 + 1, x1 + 1, every):
        for z in range(z0 + 1, z1 + 1, every):
            if c.name(x, y, z) == 'air': c.set(x, y, z, S('light', level=level))


def item(c, x, y, z, name, s=.5, yaw=0, flat=False, comp='{}', vr=.45): F._i(c, x, y, z, name, s, yaw, flat, comp, vr)


def bd(c, x, y, z, state, s, yaw=0, pitch=0, vr=.6, bright=None): F._d(c, x, y, z, state, s, yaw, pitch, vr, bright)


def out(c, x, y, z, state, s, yaw=0, pitch=0, vr=1.2): c.block_display(x, y, z, state, s, yaw, pitch, extra='{brightness:{sky:15,block:0},view_range:%.1ff}' % vr)


def stand(c, x, y, z, head=None, chest=None, legs=None, feet=None, yaw=0, extra=''):
    """Costume on a stand: item SNBT per slot."""
    eq = ','.join(f'{k}:{v}' for k, v in (('head', head), ('chest', chest), ('legs', legs), ('feet', feet)) if v)
    c.entity(x, y, z, '{id:"minecraft:armor_stand",NoGravity:1b,Invulnerable:1b,DisabledSlots:4144959%s,equipment:{%s}}' % (extra, eq), yaw)


def wear_(piece, colour, trim=None):
    """Leather piece in a colour, with an optional trim (material, pattern)."""
    t = ',"minecraft:trim":{material:"minecraft:%s",pattern:"minecraft:%s"}' % trim if trim else ''
    return '{id:"minecraft:%s",count:1,components:{"minecraft:dyed_color":%d%s}}' % (piece, colour, t)


def hat(name): return '{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"macondo:hat_%s"}}' % name


def book(title, pages, slot=None, author='佚名'):
    d = {'id': 'minecraft:written_book', 'count': 1, 'components': {'minecraft:written_book_content': {'title': {'raw': title}, 'author': author, 'pages': [{'raw': p} for p in pages], 'resolved': nbt.Byte(1)}}}
    return d if slot is None else {'Slot': nbt.Byte(slot), **d}


def st(id, n=1, slot=0, name=None):
    """One stack for a chest."""
    return '{Slot:%db,id:"minecraft:%s",count:%d%s}' % (slot, id, n, ',components:{"minecraft:custom_name":"%s"}' % name if name else '')


def note(c, x, y, z, face, item_, **k): c.frame_item(x, y, z, face, '{id:"minecraft:%s",count:1}' % item_ if '{' not in item_ else item_, **k)


def someone(c, x, y, z, who, yaw=0, **k): people.put(c, x, y, z, who, yaw=yaw, **k)


PAPER = 0xFFF4E8CC - 2 ** 32


def card(c, x, y, z, lines, yaw=0, s=.42, color='#2a1c10', pitch=0, bg=PAPER):
    """Handwritten card or notice lying in the air just before a wall or on a thing (text display with a paper ground)."""
    c.text(x, y, z, lines, s, yaw, pitch, color, bg, extra='{view_range:%.2ff}' % (.25 + s * .5))


def tiled(c, x0, z0, x1, z1, y, kind='teja', sch='cal_almagre', gables='we', pitch=.5, eave='spruce', over=(1, 1), ridge='mud', **k):
    """Roof over a house body with its own overhang (front, back) and closed gable ends."""
    a = (x0 - (0 if 'w' in gables else 1), z0 - over[1], x1 + (0 if 'e' in gables else 1), z1 + over[0])
    ro = A.roof(c, [a], y, kind, pitch, gables=gables, eave=eave, ridge=ridge if kind.startswith('teja') else None, **k)
    for s in gables:
        ln, p, q = (x0 if s == 'w' else x1, z0, z1) if s in 'we' else (z0 if s == 'n' else z1, x0, x1)
        A.roof_gables(c, ro, s, ln, p, q, y, lambda c, *r: A.wall(c, *r, 'cal', A.scheme(sch).upper(), .2, s, plinth=0))
    return ro


def cafe(c, x, z, y=1, wood='spruce', chairs=((-1, 0, 'east'), (1, 0, 'west')), kind='ladder', cloth=None):
    """Round table with chairs round it."""
    F.table_round(c, x, y, z, wood, cloth)
    for dx, dz, f in chairs: F.chair(c, x + dx, y, z + dz, f, kind, wood, yaw=float(c.w.rng.uniform(-14, 14)))


def bottle_(c, x, y, z, color='brown', s=1.):
    """Bottle and a glass on a table."""
    F._glass_bottle(c, x, y, z, color, s)


def pavement(c, x0, z0, x1, z1, kind='ladrillo', y=0): A.sidewalk(c, x0, z0, x1, z1, y, kind)


def slot_win(c, side, u, line, w=2, h=2, sch='cal_verde', y=3, depth=1):
    """Window without anything in front of the wall, for walls that stand against the next lot: wooden bars in the wall plane, shutters folded into the niche."""
    s = A.scheme(sch); f = A.face(c, *_at(side, u, line, w, y), side); f.fill(0, 0, 0, w - 1, h - 1, 0, s.shutter.f or 'dark_oak_fence'); cut(c, side, u, line, w, h, y, depth)


# ------------------------------------------------------------------ ground, streets, lanes
def ground(w):
    """Bare town earth everywhere, one level south of the main row, streets and lanes on it."""
    w.fill(14, G - 1, -1, 24, G - 1, 74, 'dirt'); w.fill(14, G, -1, 24, G, 74, 'grass_block'); w.height[-1 + 512:75 + 512, 14 + 512:25 + 512] = G
    mix = ['coarse_dirt', 'packed_mud', 'packed_mud', 'brown_mushroom_block', 'packed_mud', 'grass_block']
    blot(w, -62, G, -18, 13, G, 74, mix, 5.5); blot(w, 14, G, -1, 24, G, 74, mix, 5.5); blot(w, 14, G - 1, -18, 24, G - 1, -2, mix, 5.5)
    A.road(w, [(-60, 26), (21, 26)], 6, 'tierra'); A.road(w, [(0, -15), (0, 24)], 5, 'tierra'); A.road(w, [(-59, -15), (-59, 1)], 4, 'tierra')
    A.road(w, [(-27, 28), (-27, 52), (-26, 72)], 3, 'senda'); A.road(w, [(10, 30), (11, 72)], 3, 'senda')


# ------------------------------------------------------------------ Bruno Crespi's theatre
FACE = 'smooth_sandstone'
MANE = 'smooth_red_sandstone'


def lion(c, cx):
    """Ticket window: a carved lion's head nearly nine high (model south_lion) round a small stone core; the mouth is the hole x -1..1, y 3..4, the tongue the counter."""
    c.fill(cx - 2, 5, 1, cx + 2, 7, 1, FACE); c.fill(cx - 1, 8, 1, cx + 1, 8, 1, FACE); [c.fill(cx + q, 2, 1, cx + q, 4, 1, MANE) for q in (-2, 2)]
    c.clear(cx - 1, 3, 0, cx + 1, 4, 3); c.fill(cx - 1, 2, 1, cx + 1, 2, 2, S('smooth_sandstone_slab')); c.fill(cx - 1, 5, 2, cx + 1, 5, 2, S('smooth_sandstone_slab'))
    s = OWN['south_lion'][1]; b, _ = F._size('south_lion'); c.prop(cx + .5, 2.0 - b[1] * s, 1.0 - b[2] * s, 'south_lion', s, 0, extra='{brightness:{sky:15,block:0},view_range:3f}')


def bench_row(c, x0, x1, z, r, broken=.0, wood='spruce'):
    """Theatre bench facing the stage (-z). broken: share of the seats that are gone."""
    x = x0
    while x <= x1:
        if r.random() < broken:
            k = r.random()
            if k < .35: c.set(x, 2, z, S(wood + '_slab'))
            elif k < .5: c.set(x, 2, z, S(wood + '_trapdoor', facing='north', half='bottom'))
            elif k < .6: c.set(x, 2, z, S(wood + '_stairs', facing=['east', 'west', 'north'][int(r.integers(3))], half='top'))
            x += 1; continue
        c.set(x, 2, z, S(wood + '_stairs', facing='south')); x += 1


def theatre(w):
    c = lot(w, -54, -13, -26, 22, 'n'); r = np.random.default_rng(1896); sch = 'teatro'; T = 'smooth_sandstone'
    # terrace
    c.fill(0, 1, 1, 28, 1, 4, 'stone_bricks'); A.floor(c, 0, 1, 28, 4, 1, 'cemento_rojo'); c.fill(0, 1, 5, 28, 1, 5, S('stone_brick_stairs', facing='north'))
    c.fill(0, 0, 1, 28, 0, 5, 'stone_bricks')
    # front block: two floors behind a false front
    body(c, 0, -7, 28, 0, 4, sch, sides='nwe', wear=.35); body(c, 0, -7, 28, 0, 4, sch, sides='nwe', wear=.35, y=6)
    A.wall(c, 0, 0, 28, 0, 1, 16, 'cal', sch, .28, 's', plinth=1); c.fill(1, 2, -1, 27, 10, -1, 'packed_mud')
    c.fill(0, 11, -7, 28, 11, -1, 'spruce_planks'); A.floor(c, 1, -6, 27, -1, 12, 'azotea'); c.fill(0, 12, -7, 28, 12, -7, 'bricks'); c.fill(0, 12, -6, 0, 12, -1, 'bricks')
    c.fill(28, 12, -6, 28, 12, -1, 'bricks')
    A.rail(c, 0, -7, 28, -7, 13, 'birch', .12, 'baluster')
    # ground floor rooms: three ticket rooms behind the lions, two passages
    red = ['red_terracotta', 'stripped_mangrove_wood', 'red_terracotta']; cream = ['smooth_sandstone', 'smooth_sandstone', 'stripped_birch_wood']
    room(c, 2, -6, 6, -2, 4, 'yellow_terracotta', 'dark_prismarine', 1, 'cut_sandstone', 'check', beam='spruce', axis='x', beams=[-4], cen='greca')
    room(c, 12, -6, 16, -2, 4, cream, 'mangrove_planks', 2, 'stripped_mangrove_log', 'sun', beam='dark_oak', axis='x', beams=[-4], cen='flor')
    room(c, 22, -6, 26, -2, 4, 'smooth_quartz', 'warped_planks', 1, 'stripped_warped_hyphae', 'blue', beam='spruce', axis='x', beams=[-3], cen='onda')
    for a in (8, 18): room(c, a, -7, a + 2, -1, 4, red, 'polished_blackstone', 1, 'stripped_dark_oak_log', 'marmol', beam=None, skip='ns', cen='oro')
    # doors
    for a in (8, 18):
        f = c.frame(a, 2, 0); c.clear(a, 2, 0, a + 2, 5, 0); c.fill(a - 1, 2, 0, a - 1, 5, 0, 'mangrove_planks'); c.fill(a + 3, 2, 0, a + 3, 5, 0, 'mangrove_planks')
        c.fill(a - 1, 6, 0, a + 3, 6, 0, 'mangrove_planks'); A._arch_top(f, 3, 3, fam('mangrove')); c.fill(a, 6, 1, a + 2, 6, 1, S('mangrove_stairs', facing='north', half='top'))
        for y in (2, 3, 4): c.set(a, y, -1, S('mangrove_trapdoor', facing='east', open=True)); c.set(a + 2, y, -1, S('mangrove_trapdoor', facing='west', open=True))
        c.fill(a, 1, 1, a + 2, 1, 4, 'red_wool'); c.fill(a + 1, 2, -7, a + 1, 2, -1, 'red_carpet')
        # velvet at the inner end, drawn aside
        for x, s in ((a, 1), (a + 2, -1)):
            for i in range(3): bd(c, x + .5 + s * (-.36 + i * .2), 2, -6.55 + (i % 2) * .1, 'red_wool' if i % 2 else 'red_concrete', (.2, 3.4, .16)); 
            bd(c, x + .5 - s * .1, 3.2, -6.4, 'gold_block', (.62, .1, .22))
        bd(c, a + 1.5, 5.36, -6.5, 'red_wool', (3, .62, .22)); bd(c, a + 1.5, 5.3, -6.38, 'gold_block', (3, .07, .06)); lantern(c, a + 1, 5, -3)
        f2 = c.frame(a, 8, 0); c.clear(a, 8, -1, a + 2, 10, 0); c.fill(a, 10, 0, a + 2, 10, 0, 'stripped_warped_hyphae'); A._arch_top(f2, 3, 1, fam('sandstone'))
        c.fill(a, 7, 1, a + 2, 7, 1, S('mangrove_stairs', facing='north', half='top')); c.fill(a, 8, 1, a + 2, 8, 1, 'dark_oak_fence')
        c.fill(a, 10, -1, a + 2, 10, -1, 'packed_mud')
    for x in (4, 14, 24): lion(c, x); c.clear(x - 1, 3, -1, x + 1, 4, -1); c.fill(x - 1, 2, -1, x + 1, 2, 0, 'cut_sandstone')
    # upper wall: pilasters, cornice, masks, name, crown
    for x in (0, 28): c.fill(x, 2, 1, x, 11, 1, T); c.set(x, 1, 1, 'dark_prismarine'); c.set(x, 2, 1, 'dark_prismarine')
    c.fill(0, 11, 0, 28, 11, 0, T); c.fill(0, 11, 1, 28, 11, 1, S('smooth_sandstone_stairs', facing='north', half='top')); c.fill(0, 12, 1, 28, 12, 1, S('smooth_sandstone_slab'))
    c.fill(0, 16, 0, 28, 16, 0, T); c.fill(0, 16, 1, 28, 16, 1, S('smooth_sandstone_stairs', facing='north', half='top')); c.fill(0, 17, 0, 28, 17, 1, S('smooth_sandstone_slab'))
    for x in (0, 7, 21, 28): c.fill(x, 12, 1, x, 15, 1, T); c.fill(x, 17, 0, x, 18, 0, T); c.set(x, 19, 0, S('smooth_sandstone_slab')); c.set(x, 17, 1, S('smooth_sandstone_slab'))
    for a, b in ((1, 6), (22, 27)): c.fill(a, 17, 0, b, 17, 0, 'birch_fence'); c.fill(a, 18, 0, b, 18, 0, S('smooth_sandstone_slab'))
    q = c.frame(0, 0, 0)
    def crown(x, y, z): X = np.abs(x - 14); return (y > 16.5) & (y < 17.9 + 4.2 * np.sqrt(np.clip(1 - (X / 6.4) ** 2, 0, 1)) + .9 * (X < 2)) & (X < 6.5)
    smooth.smooth(q, 7, 17, 0, 21, 24, 0, crown, 'smooth_sandstone')
    for x in range(9, 20):                                    # a sunrise in the pediment
        for y in range(18, 23):
            u, v = x - 14, y - 17.4; d = math.hypot(u, v)
            if d > 1.6 and v < 4.3 * math.sqrt(max(0, 1 - (u / 5.6) ** 2)): c.set(x, y, 0, 'yellow_terracotta' if int(math.atan2(v, u) / math.pi * 9) % 2 == 0 else 'stripped_warped_hyphae')
    smooth.smooth(c, 12, 18, 0, 16, 20, 1, lambda x, y, z: ((x - 14) / 1.8) ** 2 + ((y - 17.5) / 1.8) ** 2 + ((z - .2) / 1.1) ** 2 < 1, {'full': 'raw_gold_block', 'stairs': 'bamboo_stairs', 'slab': 'bamboo_slab'})
    c.fill(9, 17, 0, 19, 17, 0, T)
    c.set(14, 23, 0, 'smooth_sandstone_slab') if c.is_air(14, 23, 0) else None; ty = c.top(14, 0) + 1; c.set(14, ty, 0, 'waxed_lightning_rod[facing=up]')
    
    c.fill(9, 13, 1, 19, 15, 1, 'mangrove_planks'); c.fill(8, 13, 1, 8, 15, 1, T); c.fill(20, 13, 1, 20, 15, 1, T)
    c.text(14.5, 13.62, 2.07, ['克雷斯皮大剧院'], 6.2, color='#f8d870', width=900, extra='{brightness:{sky:15,block:9},view_range:3f}')
    c.text(14.5, 13.06, 2.07, ['话剧 · 电影 · 座位请勿携出'], 2.0, color='#e8d8b0', width=900, extra='{brightness:{sky:15,block:6},view_range:2f}')
    
    for x, k in ((3.75, 'joy'), (24.75, 'woe')):
        s = 2.35; b, _ = F._size('south_mask_' + k); c.fill(int(x) - 2, 12, 0, int(x) + 3, 15, 0, 'mangrove_planks')
        c.prop(x + .25, 14.15, 1.0 - b[2] * s, 'south_mask_' + k, s, 0, extra='{brightness:{sky:15,block:4},view_range:3f}')
    for x in (2, 26): c.set(x, 19, 0, 'birch_fence')
    theatre_rooms(c, r); theatre_court(c, r); theatre_stage(c, r); theatre_back(c, r)
    for x0, d in ((1, 2), (25, 26)):                              # the gaps beside the stage house: a door for those who never pay
        A.wall(c, x0, -21, x0 + 2, -21, 1, 8, 'cal', 'teatro', .5, 'n', plinth=2)
        c.fill(x0, 9, -21, x0 + 2, 9, -21, 'smooth_sandstone_slab')
        c.set(d, 1, -21, 'stone_bricks')
        idoor(c, d, -21, 'south', 'mangrove', open=d == 26)
        c.sign(d, 5, -22, ['逃票口', '每晚限十人', '请保持安静'] if d == 2 else ['逃票口（二）', '逃票也请排队', '今晚已满'], facing='north', wood='mangrove', color='white')
        c.set(d, 1, -22, S('stone_brick_stairs', facing='south'))


def theatre_rooms(c, r):
    # Bruno's ticket room behind the middle lion
    someone(c, 14.5, 2, -1.7, 'pietro_crespi', 0, hat='panama', hand='{id:"minecraft:paper",count:12}')
    F.desk(c, 15, 2, -6, 'south', items=('oil_lamp', 'typewriter')); F.swivel_chair(c, 15, 2, -5, 'north', 'red'); F.safe(c, 12, 2, -6, 'south')
    pb.put(c, 12.5, 3.25, -5.5, 'money_bundle', 10); F.lamp(c, 14, 4, -5, 10)
    c.painting(12, 4, -6, 'south', 'macondo:cinema_poster_a'); pa.put(c, 12.05, 4.5, -3.4, 'cuckoo_clock', -90, on='wall')
    c.set(12, 2, -2, 'barrel[facing=up]'); own(c, 12.5, 3, -1.5, 'south_register', 0, .9); pb.put(c, 15.5, 3.02, -.5, 'lottery_tickets', 10, .3); item(c, 13.2, 3.02, -.4, 'paper', .5, 20, True)
    F.rug(c, 13, -4, 15, -3, 2, 'persian'); lantern(c, 14, 4, -2, 1); own(c, 17, 3.75, -2.6, 'south_pegs_guests', 90, .8, on='wall'); c.set(16, 2, -2, 'potted_fern')
    pic(c, 15.6, 4.35, -6, 'south_photo_4', 0, .42); pic(c, 14.9, 4.5, -6, 'south_photo_2', 0, .42); pic(c, 16.3, 4.55, -6, 'south_photo_3', 0, .42); pic(c, 14.5, 2, -3.2, 'south_scraps', 40, 2.6, on='floor')
    # second window: no refunds for the dead; what the public threw is kept as evidence
    F.filing_cabinet(c, 2, 2, -6, 'south', 2, 'oak_planks'); F.table(c, 4, 2, -6, 'south', 3, 1, 'spruce'); own(c, 3.4, 3.05, -5.5, 'south_wreck', 20, .28); item(c, 4.3, 3.07, -5.4, 'leather_boots', .5, 20, True); item(c, 4.8, 3.06, -5.7, 'beetroot', .34, 60, True)
    item(c, 5.2, 3.06, -5.3, 'beetroot', .3, 150, True); item(c, 5.6, 3.06, -5.6, 'rotten_flesh', .4, 10, True); card(c, 4.5, 3.75, -5.97, ['证物', '第三排 掷'], 0, .4); F.shelf(c, 3, 5, -6, 'south', (hat_item('panama'), 'leather_boots', hat_item('straw')), 'spruce'); F.shelf(c, 5, 5, -6, 'south', ('potato', None, 'leather_boots'), 'spruce')
    card(c, 4.5, 3.3, -.9, ['退票处', '今日停办', '死人没有座位'], 0, .5); F.chair(c, 4, 2, -2, 'south', 'bentwood'); c.lectern(2, 2, -2, 'east', '退票登记', '布鲁诺·克雷斯皮', ['理由：上周他死了，我哭了。今晚他又活着出来，还换了件白袍子。\n\n处理：不退。', '理由：长凳没了。\n\n处理：是您拿走的。', '理由：片子里的火车朝我开过来，我躲开了，隔壁的没躲。\n\n处理：隔壁的也没事。'])
    c.set(6, 2, -2, 'barrel[facing=up]'); [item(c, 6.3 + .13 * i, 3.03 + .03 * i, -1.6 - .1 * i, 'paper', .5, 40 * i, True) for i in range(4)]
    c.painting(2, 4, -4, 'east', 'macondo:cinema_poster_b'); F.hat_stand(c, 6, 2, -6, 'hat_panama'); lantern(c, 4, 4, -3, 1); own(c, 4.4, 2, -4.1, 'south_wreck', 100, .6)
    c.sign(2, 4, -2, ['观众须知', '演员复活', '恕不退票'], facing='east', wood='birch'); pic(c, 7, 4.3, -2.7, 'south_photo_5', 90, .42)
    # third window: weeping, three minutes each; the tears are collected; stair to the booth
    for i in range(5): c.set(22 + i, 2 + i, -6, S('spruce_stairs', facing='east')); i and c.fill(22 + i, 2, -6, 22 + i, 1 + i, -6, 'spruce_planks')
    c.fill(24, 2, -6, 25, 3, -6, 'barrel[facing=south]'); c.set(23, 2, -6, 'spruce_planks'); c.clear(23, 6, -6, 25, 6, -6)
    c.set(26, 2, -5, 'water_cauldron[level=3]'); c.set(26, 2, -4, 'water_cauldron[level=3]'); c.set(26, 2, -3, 'water_cauldron[level=1]'); card(c, 26.96, 3.5, -3.6, ['眼泪', '已收三桶', '可腌鱼'], 90, .42)
    own(c, 24.4, 5.1, -4.1, 'south_hankies', 8, on='ceiling'); F.sack(c, 22.6, 2, -4.4, 'closed', .8, 30); pic(c, 24.2, 2, -3.4, 'south_scraps', 0, 3, on='floor')
    someone(c, 24.5, 2, -1.7, 'townswoman_a', -10, hand='{id:"minecraft:paper",count:1}'); c.set(22, 2, -2, 'barrel[facing=up]'); pa.put(c, 22.6, 3, -1.6, 'wall_clock', 20, .3)
    c.set(22, 4, -2, 'light[level=9]'); c.sign(22, 4, -3, ['哭诉窗口', '每人限哭', '三分钟'], facing='east', wood='birch'); lantern(c, 24, 5, -2)
    for x, z, f, h in ((21, -4, 'west', 'left'), (17, -4, 'east', 'left'), (11, -4, 'west', 'left'), (7, -4, 'east', 'left')): idoor(c, x, z, f, 'mangrove', hinge=h)
    c.painting(8, 3, -5, 'east', 'macondo:cinema_poster_a'); c.painting(10, 3, -2, 'west', 'macondo:cinema_poster_b'); c.painting(18, 3, -2, 'east', 'macondo:cinema_poster_b')
    c.painting(20, 3, -5, 'west', 'macondo:cinema_poster_a')
    # upstairs: office, booth, film store
    room(c, 2, -6, 10, -2, 4, 'smooth_sandstone', 'stripped_mangrove_wood', 1, 'stripped_mangrove_log', 'tablas', beam='mangrove', axis='z', beams=[4, 8], y=6, cen='oro', paper='leaves')
    room(c, 12, -6, 16, -2, 4, 'cyan_terracotta', 'dark_oak_planks', 1, 'stripped_dark_oak_log', 'tablas', beam='dark_oak', axis='x', beams=[-2], y=6)
    room(c, 18, -6, 26, -2, 4, 'stripped_birch_wood', 'stripped_spruce_wood', 1, 'stripped_spruce_log', 'tablas', beam='spruce', axis='z', beams=[20, 24], y=6, cen='rombo')
    c.clear(23, 6, -6, 25, 6, -6); c.set(26, 6, -6, 'spruce_stairs[facing=east]'); c.fill(23, 7, -5, 25, 7, -5, 'spruce_fence')
    for a in (8, 18): c.clear(a, 8, -1, a + 2, 9, -1); c.fill(a, 7, -1, a + 2, 7, -1, 'stripped_mangrove_wood')
    idoor(c, 17, -3, 'east', 'dark_oak', 7); idoor(c, 11, -3, 'east', 'dark_oak', 7)
    theatre_upstairs(c, r)


def theatre_upstairs(c, r):
    # projection booth
    c.clear(13, 8, -7, 13, 8, -7); c.set(15, 8, -7, 'dark_oak_trapdoor[facing=south,open=true]')
    own(c, 13.5, 7, -5.0, 'south_projector', 180); F.chair(c, 14, 7, -4, 'south', 'stool', 'spruce'); pa.put(c, 14.5, 7.55, -3.5, 'coffee_cup', 30)
    card(c, 15.6, 9.2, -5.94, ['放映员', '去劝架了'], 0, .4)
    F.table(c, 15, 7, -2, 'north', 3, 1, 'dark_oak'); own(c, 15.4, 8.05, -1.6, 'south_reel', 180); own(c, 14.3, 8.05, -1.5, 'south_cans', 160, .7); item(c, 16.2, 8.06, -1.4, 'shears', .5, 40, True); own(c, 15.0, 8.7, -1.0, 'south_shelf_paint', 180, .8, on='wall')
    own(c, 16.4, 7, -5.4, 'south_cans', 270, 1.2); own(c, 16.3, 7, -4.3, 'south_cans', 200, 1.0); own(c, 12.4, 7, -2.4, 'south_reel', 100, 1.1); own(c, 12.6, 7, -3.6, 'south_cans', 20)
    A.rope(c, (12.2, 9.7, -4.6), (16.8, 9.7, -3.2), .12, 'gray_wool', .02)
    for i in range(7): bd(c, 12.7 + i * .62, 9.62 - (.5, .9, .7, 1.2, .6, 1.0, .8)[i], -4.45 + i * .19, 'black_concrete', (.09, (.5, .9, .7, 1.2, .6, 1.0, .8)[i], .015), 20 + 15 * i); 
    c.set(12, 7, -6, 'water_cauldron[level=3]'); lantern(c, 14, 9, -4, 1)
    c.sign(12, 9, -6, ['放映间', '严禁烟火', '胶片易燃'], facing='south', wood='dark_oak', color='white'); c.painting(12, 8, -4, 'east', 'macondo:cinema_poster_b')
    # Bruno's office, his whole theatre once more on the round table
    F.desk(c, 6, 7, -6, 'south', items=('oil_lamp', 'telegraph')); F.swivel_chair(c, 6, 7, -5, 'north', 'green'); F.lamp(c, 5, 9, -5, 11); F.bookcase(c, 3, 7, -6, 'south', 3, 2, 'mangrove')
    pa.put(c, 3, 9, -5.5, 'toy_ballerina', 10); pa.put(c, 4, 9, -5.5, 'music_box', -10)
    F.table(c, 4, 7, -2, 'north', 2, 1, 'mangrove'); own(c, 4.0, 8.05, -1.55, 'south_toytheatre', 180); c.set(4, 9, -3, 'light[level=9]'); F.sofa(c, 2, 7, -4, 'east', 2, 'red', 'mangrove'); own(c, 6.4, 7, -2.6, 'south_champagne', 40)
    F.chest_of_drawers(c, 9, 7, -6, 'south', 'mangrove', 2, False, False); pa.put(c, 9.6, 8.05, -5.5, 'gramophone', 15); F.wall_lamp(c, 10, 9, -4, 'west', 'sconce')
    F.rug(c, 4, -5, 8, -4, 7, 'persian'); F.curtains(c, 9, 7, -2, 'north', 3, 3, 'red', .5); F.chandelier(c, 6, 10, -4, kind='brass', drop=1, arms=6)
    c.painting(5, 9, -6, 'south', 'macondo:flat_earth_orange'); c.painting(2, 9, -5, 'east', 'macondo:cinema_poster_a'); pic(c, 8.1, 9.35, -6, 'south_photo_3', 0, .5); pic(c, 9.0, 9.5, -6, 'south_photo_0', 0, .5)
    F.shelf(c, 10, 9, -5, 'west', ('map', 'spyglass', 'clock'), 'mangrove'); F.globe(c, 7.4, 8.05, -5.5, .4); card(c, 4.0, 9.3, -1.04, ['下周片目', '主角保证活着', '（已签字）'], 180, .4)
    c.chest(10, 7, -2, 'west', [st('paper', 40, 3, '昨日票根'), st('gold_nugget', 7, 11, '昨日票房'), book('账本', ['卖出五百张。\n退回五百张。\n砸坏长凳四十一条。\n我只买过四十条。', '观众说：上周他明明死了，我们还哭过。\n\n我说：那是演戏。\n\n他们说：那我们的眼泪是真的。'], 13, '布鲁诺·克雷斯皮')])
    # film and poster store: tins to the ceiling, a poster drying on the table
    for x in (19, 20, 21):
        for j, k in enumerate((1.1, .9, 1.0)): own(c, x + .5 + .06 * j, 7 + j * .29, -5.4, 'south_cans', 30 * x + 70 * j, k * 1.15) if x != 20 or j < 2 else own(c, x + .5, 7.58, -5.4, 'south_reel', 0, 1.2)
    own(c, 21.0, 8.9, -6, 'south_shelf_paint', 0, on='wall'); F.crates(c, 25, 7, -3, 2, 1, 1, 'poster_circus', 0)
    F.table(c, 22, 7, -2, 'north', 3, 1, 'spruce'); pic(c, 22.3, 8.06, -1.5, 'south_ad_cine', 184, 1.5, on='floor')
    c.set(23, 8, -2, 'red_candle[candles=2,lit=true]'); c.painting(18, 9, -5, 'east', 'macondo:cinema_poster_b'); c.painting(26, 9, -4, 'west', 'macondo:cinema_poster_a'); pic(c, 21.4, 7, -3.6, 'south_scraps', 100, 3, on='floor')
    lantern(c, 22, 9, -4, 1); [bd(c, 18.4 + .22 * i, 7, -2.2 + .1 * (i % 2), ['white_wool', 'red_wool', 'yellow_wool'][i % 3], (.16, 1.1 + .1 * i, .16), 0) for i in range(4)]; own(c, 18, 8.75, -3.1, 'south_pegs_shop', -90, .8, on='wall')


def theatre_court(c, r):
    """The open floor: walls, side galleries, benches after the quarrel."""
    A.floor(c, 1, -20, 27, -8, 1, 'tierra'); blot(c, 5, 1, -20, 23, 1, -8, ['packed_mud', 'brown_mushroom_block', 'coarse_dirt', 'packed_mud', 'brown_mushroom_block'], 3)
    for x, s in ((0, 'w'), (28, 'e')):
        A.wall(c, x, -21, x, -8, 1, 8, 'cal', 'teatro', .5, s, plinth=2, pilasters=()); i = 1 if s == 'w' else 27
        blot(c, i, 1, -21, i, 8, -8, ['stripped_warped_hyphae', 'stripped_warped_hyphae', 'warped_planks', 'stripped_warped_hyphae'], 3); c.fill(i, 1, -21, i, 3, -8, 'dark_prismarine')
        c.fill(i, 4, -21, i, 4, -8, S('smooth_sandstone_slab', type='double')); c.fill(min(x, i), 9, -21, max(x, i), 9, -8, S('smooth_sandstone_slab'))
        a = (2, 4) if s == 'w' else (24, 26); p = 4 if s == 'w' else 24
        A.floor(c, a[0], -20, a[1], -8, 1, 'ladrillo')
        for z in (-9, -12, -16, -20): c.set(p, 2, z, 'dark_prismarine'); c.fill(p, 3, z, p, 5, z, 'birch_fence'); c.set(p, 6, z, 'smooth_sandstone')
        c.fill(p, 6, -20, p, 6, -8, T_LOG)
        A.roof(c, [(a[0] - (0 if s == 'w' else 1), -20, a[1] + (1 if s == 'w' else 0), -8)], 7, 'zinc_rojo', .5, lean='w' if s == 'w' else 'e', ridge=None)
        for z in (-10, -14, -18): lantern(c, p, 5, z); x_ = 2 if s == 'w' else 26; F.bench(c, x_, 2, z, 'east' if s == 'w' else 'west', 3, 'settle', 'mangrove')
        for z, v in ((-12, 'cinema_poster_a'), (-16, 'cinema_poster_b')): c.painting(2 if s == 'w' else 26, 4, z, 'east' if s == 'w' else 'west', 'macondo:' + v)
    # the front house seen from the seats: two arches, blind panels, the ports of the projection booth
    A.wall(c, 1, -8, 27, -8, 1, 12, 'cal', 'teatro', .4, 'n', plinth=2); c.fill(1, 6, -8, 27, 6, -8, 'smooth_sandstone'); c.fill(2, 11, -8, 26, 11, -8, 'smooth_sandstone')
    c.fill(2, 12, -9, 26, 12, -9, S('smooth_sandstone_stairs', facing='south', half='top')); c.fill(1, 12, -8, 27, 12, -8, 'smooth_sandstone')
    for x in (6, 12, 16, 22): c.fill(x, 2, -8, x, 11, -8, 'smooth_sandstone')
    for a in (8, 18):
        c.clear(a, 2, -8, a + 2, 5, -8); c.fill(a - 1, 2, -8, a - 1, 6, -8, 'mangrove_planks'); c.fill(a + 3, 2, -8, a + 3, 6, -8, 'mangrove_planks')
        c.fill(a, 6, -8, a + 2, 6, -8, 'mangrove_planks'); A._arch_top(A.face(c, a + 2, 5, -8, 'n'), 3, 0, fam('mangrove'))
        c.fill(a, 6, -9, a + 2, 6, -9, S('mangrove_stairs', facing='south', half='top')); c.fill(a, 7, -8, a + 2, 9, -8, 'mangrove_planks')
        c.painting(a + 1, 8, -9, 'north', 'macondo:carnival_queen' if a == 8 else 'minecraft:baroque')
    for x in (13, 15): c.clear(x, 8, -8, x, 8, -8)
    c.set(14, 8, -8, 'dark_oak_planks'); c.fill(13, 9, -9, 15, 9, -9, S('smooth_sandstone_slab', type='top'))
    c.fill(13, 7, -9, 15, 7, -9, S('smooth_sandstone_stairs', facing='south', half='top')); c.sign(14, 4, -9, ['退场请走两侧', '长凳请留下', '眼泪可以带走'], facing='north', wood='mangrove', color='white')
    [A.lamp_wall(A.face(c, x, 7, -8, 'n')) for x in (6, 22)]; c.fill(13, 2, -9, 15, 2, -9, S('mangrove_stairs', facing='south'))
    for x in (3, 25): c.fill(x - 1, 8, -8, x + 1, 10, -8, 'mangrove_planks'); c.painting(x, 9, -9, 'north', 'macondo:butterflies_case' if x == 3 else 'macondo:cotes_raffle')
    c.fill(14, 1, -20, 14, 1, -8, 'red_wool'); c.replace(14, 1, -20, 14, 1, -8, 'red_wool', 'red_terracotta', .3)
    for k, z in enumerate((-10, -12, -14, -16, -18)):
        bench_row(c, 6, 12, z, r, (.05, .15, .5, .85, .55)[k]); bench_row(c, 16, 22, z, r, (.1, .3, .75, .6, .25)[k])
    for x, z, a in ((9.5, -15, 20), (18, -13, 200), (20.4, -16.6, 120), (13.4, -18.9, 60)): own(c, x, 2, z, 'south_wreck', a, .9)
    for x, z, a, t in ((10.4, -17.4, 30, 62), (17.2, -16.4, -50, 70), (8, -13.2, 110, 80), (14.6, -11.6, 200, 55), (19.6, -18.6, 80, 74)): out(c, x, 2.1, z, 'spruce_stairs[facing=south,half=top]', (.95, .95, .95), a, t)
    for x, z, a in ((14.5, -17.2, 0), (9, -14, 70), (19.6, -14.4, 160)): pic(c, x, 2, z, 'south_scraps', a, 4, on='floor', sky=True)
    for x, z, k, a in ((15.6, -12.9, 'panama', 20), (12.9, -16.2, 'straw', 80), (18.4, -17.5, 'ribbon_straw', 140)): c.prop(x, 2.18, z, 'hat_' + k, .5, a)
    # the public
    for x, y, z, who, a in ((11.6, 2, -14.6, 'townsman_b', 160), (17.5, 2.5, -13.5, 'townswoman_b', 195), (16.3, 2, -17.6, 'worker', 200), (8.4, 2, -17.2, 'townswoman_a', 150), (20.6, 2, -12.8, 'townsman_a', 170), (13.2, 2, -19.0, 'child_boy', 185)): someone(c, x, y, z, who, a)
    someone(c, 2.7, 2.5, -17.4, 'meme', -110, sit=True); someone(c, 2.7, 2.5, -18.5, 'mauricio_babilonia', -120, sit=True, hand=False)      # they came for the dark, not for the picture
    c.butterflies(4, 7.4, -17.5, 12, 4); c.butterflies(14.5, 9.5, -14, 14, 8)
    [pb.put(c, x, y, z, 'butterfly_rest', a, .3) for x, y, z, a in ((3.6, 2.05, -16.6, 40), (4.5, 6.3, -14.2, 100), (6.2, 3.05, -18.4, 200), (13, 3.1, -21.2, 10))]
    for i in range(5): c.emit(13.5 + .5 * i / 4, 8.6 - .3 * i, -8.5 - 3.2 * i, 'dust{color:[1.0,0.93,0.72],scale:0.5}', (.25 + .4 * i, .2 + .3 * i, 1), 0, 2, 6, 30)


T_LOG = S('stripped_birch_log', axis='z')


def theatre_stage(c, r):
    """Stage house: proscenium, curtains with the two masks, the screen."""
    s0 = 'smooth_sandstone'
    A.room(c, 4, -27, 24, -21, 1, 15, 'cal', 'teatro', .4, plinth=3); c.fill(5, 1, -26, 23, 1, -22, 'stone_bricks'); c.fill(4, 2, -22, 24, 2, -21, 'mangrove_planks')
    A.floor(c, 5, -26, 23, -22, 2, 'tablas')
    c.fill(5, 2, -20, 23, 2, -20, S('mangrove_slab', type='top')); [c.set(x, 2, -20, 'mangrove_trapdoor[facing=south,open=true]') for x in range(5, 24)]
    c.fill(4, 1, -21, 24, 2, -21, 'mangrove_planks')
    for x in range(6, 23, 2): c.set(x, 3, -21, 'yellow_candle[lit=true,candles=1]') if x not in (6, 22) else None
    for a in (5, 23): c.set(a, 2, -20, S('mangrove_stairs', facing='north')); 
    c.clear(7, 3, -21, 21, 12, -21); c.clear(5, 3, -26, 23, 14, -22)
    for x in (5, 6, 22, 23): c.fill(x, 3, -20, x, 12, -20, s0) if x in (5, 23) else c.fill(x, 3, -21, x, 13, -21, 'cut_sandstone')
    for x in (5, 23):
        c.set(x, 3, -20, 'mangrove_planks'); c.set(x, 4, -20, S('smooth_sandstone_stairs', facing='north')); c.set(x, 4, -20, s0)
        c.set(x, 13, -20, S('smooth_sandstone_stairs', facing='north', half='top'))
    c.set(7, 12, -21, S('cut_sandstone_slab', type='top')); c.set(21, 12, -21, S('cut_sandstone_slab', type='top'))
    c.set(7, 12, -21, S('smooth_sandstone_stairs', facing='west', half='top')); c.set(21, 12, -21, S('smooth_sandstone_stairs', facing='east', half='top'))
    c.fill(4, 13, -21, 24, 14, -21, s0); c.fill(6, 13, -21, 22, 13, -21, 'mangrove_planks'); c.fill(4, 14, -20, 24, 14, -20, S('smooth_sandstone_stairs', facing='north', half='top'))
    c.fill(4, 15, -21, 24, 15, -20, S('smooth_sandstone_slab'))
    c.text(14.5, 13.12, -19.94, ['请勿与死者交谈'], 3.2, color='#f8d870', width=900, extra='{brightness:{sky:15,block:9},view_range:2f}')
    # curtains: folds of velvet, drawn aside, each with its mask
    for x in range(7, 22):
        k = min(x - 7, 21 - x)
        if k < 4: c.fill(x, 3 if k < 3 else 9, -22 - (k % 2), x, 12, -22 - (k % 2), 'red_wool' if k % 2 == 0 else 'red_terracotta')
        c.fill(x, 11 if (x - 7) % 5 in (0, 4) else 12, -22, x, 12, -22, 'red_wool')
    for x in range(7, 22): c.set(x, 13, -22, 'red_wool'); 
    for a, q in ((7, 7), (19, 21)):
        for x in range(a, a + 3): out(c, x + .5, 5.3, -21.02 - (min(x - 7, 21 - x) % 2), 'gold_block', (1.02, .16, .12))
        out(c, q + .5, 4.0, -20.96, 'yellow_wool', (.3, 1.3, .14))
    for x, k in ((9.0, 'joy'), (20.0, 'woe')): b, _ = F._size('south_mask_' + k); c.prop(x, 8.3, -21 - b[2] * 1.55 + .02, 'south_mask_' + k, 1.55, 0, extra='{view_range:2f}')
    # the screen
    c.fill(9, 3, -26, 19, 11, -26, 'black_wool'); c.fill(10, 3, -26, 18, 3, -26, 'dark_oak_planks')
    c.prop(14.5, 7.45, -24.96, 'south_screen', 3.0, 0, extra='{brightness:{sky:15,block:15},view_range:3f}')
    c.fill(9, 3, -25, 9, 11, -25, 'dark_oak_fence'); c.fill(19, 3, -25, 19, 11, -25, 'dark_oak_fence')
    # what the public threw
    c.set(17, 3, -23, S('spruce_stairs', facing='east', half='top')); own(c, 12.4, 3, -22.6, 'south_wreck', 200, .7); out(c, 11.5, 9.0, -21.6, 'spruce_slab', (.95, .95, .95), 30, 60)
    item(c, 15.2, 3.03, -22.4, 'leather_boots', .6, 40, True); item(c, 16.4, 3.03, -21.6, 'beetroot', .5, 10, True); item(c, 13.2, 3.03, -23.2, 'apple', .4, 80, True); item(c, 11.6, 3.03, -21.8, 'beetroot', .4, 100, True)
    A.roof(c, [(3, -28, 25, -20)], 16, 'zinc_pintado', .5, gables='we', eave='spruce', ridge=None)
    [A.roof_gables(c, A.Roof(3, -28, _roof_h(c, 3, -28, 25, -20), np.ones((9, 23), bool), 16), s, x, -27, -21, 16, 'warped_planks') for s, x in (('w', 4), ('e', 24))]
    lantern(c, 6, 11, -24, 3); lantern(c, 22, 11, -24, 3); glow(c, 9, -25, 20, -23, 12, 9, 5); c.set(5, 6, -23, 'light[level=9]'); c.set(23, 6, -23, 'light[level=9]')
    own(c, 5.9, 3, -25.2, 'south_wind', 20); own(c, 22.5, 3, -24.9, 'south_horse', 200); own(c, 22.4, 9.9, -23.6, 'south_moon', 0, 1.2, on='ceiling')          # the wings: wind, a charger, tomorrow's moon
    for x, y0 in ((8, 7), (20, 8), (6, 8), (23, 6)): c.fill(x, y0 + 1, -25, x, 14, -25, S('iron_chain', axis='y')); F.sack(c, x + .5, y0 + .1, -24.5, 'closed', .75, 40 * x)
    pic(c, 14.5, 3, -23.2, 'south_scraps', 0, 5, 3, on='floor'); own(c, 5, 5.3, -23.4, 'south_pegs_shop', -90, on='wall'); own(c, 24, 5.3, -23.4, 'south_pegs_guests', 90, on='wall'); c.painting(5, 6, -26, 'south', 'macondo:cinema_poster_a'); c.painting(23, 6, -26, 'south', 'macondo:cinema_poster_b')
    c.lectern(22, 3, -23, 'north', '提词本', '提词人', ['男主角倒下，数到十。\n数到七时有人打喷嚏，\n他说了声“长命百岁”。\n\n请他别再说。', '观众若冲上台，\n提词人负责关灯。\n\n露天剧场，中午场，\n灯在天上。\n\n已上报。'])
    someone(c, 7.4, 3, -24.6, 'gypsy_man', 30, hat='fez', hand=False)              # the dead man himself, waiting behind the curtain until they calm down


def _roof_h(c, x0, z0, x1, z1): return np.array([[c.top(x, z) for x in range(x0, x1 + 1)] for z in range(z0, z1 + 1)])


def theatre_back(c, r):
    """Dressing rooms and stage door on the second street."""
    body(c, 1, -35, 27, -28, 4, 'teatro', sides='nwe', wear=.55); A.wall(c, 1, -35, 27, -35, 1, 7, 'cal', 'teatro', .55, 'n', plinth=2)
    room(c, 3, -33, 8, -29, 4, 'stripped_cherry_wood', 'stripped_mangrove_wood', 1, 'stripped_mangrove_log', 'tablas', beam='mangrove', axis='z', beams=[5], cen='arco', paper='roses')
    room(c, 11, -33, 17, -29, 4, 'yellow_terracotta', 'dark_prismarine', 1, 'stripped_oak_log', 'ladrillo', beam='spruce', axis='z', beams=[12, 16], cen='verde')
    room(c, 20, -33, 25, -29, 4, 'mushroom_stem', 'stripped_spruce_wood', 1, 'stripped_spruce_log', 'tablas', beam='spruce', axis='x', beams=[-31])
    A.roof(c, [(0, -36, 28, -28)], 7, 'zinc', .25, lean='s', ridge=None)
    # stage doors, one on each side of the screen, and the stage entrance
    for x in (7, 21):
        c.clear(x, 3, -27, x, 4, -27); c.door(x, 3, -27, 'north', 'mangrove'); c.fill(x, 2, -28, x, 4, -28, 'air'); c.set(x, 2, -28, S('spruce_stairs', facing='south'))
        c.set(x, 2, -27, 'mangrove_planks')
    c.set(7, 5, -28, 'air'); c.set(21, 5, -28, 'air')
    A.door(A.face(c, 14, 2, -35, 'n'), 2, 3, 'teatro', 'lattice', step=False); cut(c, 'n', 13, -35, 2, 3, 2, 1)
    win(c, 'n', 5, -35, 2, 2, 'teatro', 'shutters', 3, 1, open='half'); win(c, 'n', 22, -35, 2, 2, 'teatro', 'shutters', 3, 1)
    for x in (9, 10): c.clear(x, 2, -31, x, 4, -31)
    for x in (18, 19): c.clear(x, 2, -31, x, 4, -31)
    idoor(c, 10, -31, 'west', 'mangrove'); idoor(c, 18, -31, 'east', 'mangrove'); c.set(9, 4, -31, 'stripped_mangrove_wood'); c.set(19, 4, -31, 'stripped_mangrove_wood')
    # the leading lady's room: bulbs round the mirror, two dresses, flowers from people who do not know her name
    F.chest_of_drawers(c, 3, 2, -33, 'south', 'mangrove', 2, False, True); own(c, 4.0, 4.05, -33, 'south_bulbs', 0, on='wall'); c.set(4, 4, -32, 'light[level=12]'); F.chair(c, 4, 2, -32, 'north', 'velvet', 'mangrove', 'pink')
    F.divider(c, 7, 2, -32, 'west', 3, 'pink_glazed_terracotta'); F.rug(c, 4, -31, 6, -30, 2, 'rose'); own(c, 3, 3.6, -30.4, 'south_pegs_lady', -90, on='wall')
    stand(c, 3.7, 2, -29.4, chest=wear_('leather_chestplate', 0xB02040, ('gold', 'spire')), legs=wear_('leather_leggings', 0xB02040, ('gold', 'rib')), feet=wear_('leather_boots', 0xF0D8C0), yaw=-20)
    stand(c, 8.4, 2, -32.6, head=hat('plume'), chest=wear_('leather_chestplate', 0x5A2A80, ('amethyst', 'silence')), legs=wear_('leather_leggings', 0x5A2A80, ('gold', 'wild')), yaw=70)
    F.trunk(c, 5, 2, -29, 'north', items=[st('red_dye', 3, 0, '胭脂'), st('white_dye', 9, 1, '死人白'), st('feather', 5, 4), book('剧本', ['第三幕。\n他死了。她哭。\n（真哭，观众看得出来。）', '第四幕。\n他不许再出场。\n再出场也不许说自己是谁。'], 9, '提词人')])
    for x, z, k in ((6.4, -29.4, 'peony'), (6.8, -29.7, 'rose_bush'), (8.5, -29.5, 'peony')): bd(c, x, 2, z, 'decorated_pot', (.34, .42, .34), 20); item(c, x, 2.72, z, k, .62, 30)
    pic(c, 5.4, 2, -30.6, 'south_petals', 0, 3, on='floor'); lantern(c, 6, 4, -30, 1); own(c, 9, 4.1, -30.2, 'south_wreath', 90, .8, on='wall'); pic(c, 7.3, 4.4, -33, 'south_photo_3', 0, .5)
    F.shelf(c, 4, 4, -29, 'north', (hat_item('plume'), hat_item('ribbon_straw'), hat_item('cornette')), 'mangrove'); card(c, 5.4, 3.45, -28.04, ['第三幕后', '请补哭痕'], 180, .36)
    # the hero's room: buried on Monday, an Arab on Tuesday; he sleeps in the coffin, it is the only bed that fits
    F.bier(c, 16, 2, -30, 'south', True); own(c, 16.6, 4.3, -33, 'south_wreath', 0, 1.1, on='wall'); card(c, 16.5, 3.12, -28.04, ['道具', '午睡时勿合盖'], 180, .38)
    stand(c, 11.6, 2, -32.6, head=hat('fez'), chest=wear_('leather_chestplate', 0xF0ECE0, ('gold', 'eye')), legs=wear_('leather_leggings', 0xF0ECE0), feet=wear_('leather_boots', 0xC87820), yaw=0)
    stand(c, 11.6, 2, -29.5, head=hat('kepi'), chest=wear_('leather_chestplate', 0x4A5058, ('redstone', 'sentry')), legs=wear_('leather_leggings', 0x4A5058), feet=wear_('leather_boots', 0x202020), yaw=-90)
    stand(c, 17.4, 2, -32.5, head='{id:"minecraft:golden_helmet",count:1}', chest='{id:"minecraft:chainmail_chestplate",count:1}', legs=wear_('leather_leggings', 0x7A1C20), feet='{id:"minecraft:chainmail_boots",count:1}', yaw=60)
    F.bench(c, 13, 2, -29, 'north', 2, 'waiting'); lantern(c, 14, 4, -31, 1); F.shelf(c, 13, 4, -29, 'north', (hat_item('kepi'), hat_item('panama'), hat_item('peaked')), 'spruce'); F.shelf(c, 14, 4, -29, 'north', (hat_item('straw'), hat_item('fez'), hat_item('vueltiao')), 'spruce')
    c.sign(15, 4, -29, ['男主角', '周一出殡', '周二起', '改演阿拉伯人'], facing='north', wood='spruce'); F.rug(c, 13, -32, 15, -31, 2, 'wayuu'); F.mirror_wall(c, 11, 3, -30, 'east', 1, 2, h=20); F.wall_lamp(c, 11, 4, -32, 'east', 'sconce')
    c.painting(12, 4, -33, 'south', 'macondo:cinema_poster_b'); c.painting(17, 4, -31, 'west', 'macondo:cinema_poster_a') if c.is_air(17, 4, -31) and not c.is_air(18, 4, -31) else None; pb.put(c, 12.6, 5.1, -28.08, 'sabre', 180, .5)
    card(c, 13.6, 4.7, -32.96, ['本月死亡', '四十一次'], 0, .4); pic(c, 14.4, 2, -30.4, 'south_scraps', 30, 3, on='floor'); item(c, 13.2, 2.03, -30.0, 'iron_sword', .7, 70, True)
    # property room: sea, sky, cavalry and thunder on five metres
    own(c, 23.9, 2, -29.4, 'south_waves', 180); own(c, 24.0, 4.0, -29.0, 'south_cloud', 180, .9); own(c, 24.3, 2, -32.1, 'south_horse', 70); own(c, 22.0, 2, -32.7, 'south_cannon', 25, .85); own(c, 22.4, 5.95, -30.7, 'south_moon', 150, 1.0, on='ceiling')
    own(c, 20.5, 3, -32.5, 'south_mask_woe', 20, .5); c.set(20, 2, -33, 'barrel[facing=up]'); own(c, 20, 4.5, -32.4, 'south_mask_joy', -90, .6, on='wall'); pb.put(c, 25.5, 2.2, -30.7, 'umbrella_closed', 0, None, 8); pb.put(c, 20.7, 2, -29.5, 'rifles_stack', 0, .42)
    F.shelf_row(c, 21, 5, -33, 'south', 2, 1, 'spruce', ('golden_helmet', 'skeleton_skull', 'gold_ingot', 'glow_berries')); lantern(c, 22, 4, -32, 1); pa.put(c, 25.4, 2, -32.9, 'toy_monkey_drum', 40, .7); own(c, 25.96, 4.4, -31.0, 'south_mask_woe', 90, .5, on='wall')
    bd(c, 20.12, 2.7, -29.46, 'iron_block', (.04, 1.9, .86), vr=.6); card(c, 20.2, 3.7, -29.46, ['雷', '摇一摇'], -90, .4); pic(c, 22, 2, -30.9, 'south_scraps', 0, 2.6, on='floor')
    card(c, 21.7, 3.75, -28.04, ['道具间', '月亮用完请挂回'], 180, .4); F.trunk(c, 25, 2, -33, 'west', items=[st('snowball', 16, 0, '第二幕的雪'), st('gunpowder', 3, 4, '面粉（冒烟用）'), st('iron_chain', 1, 9, '鬼魂专用'), st('glow_ink_sac', 2, 13, '眼泪，浓缩')])


def hat_item(name): return ('stick', '{"minecraft:item_model":"macondo:hat_%s"}' % name)


# ------------------------------------------------------------------ main street: general store
def store(w):
    """General store, where the labels from the sleepless weeks were never taken off again."""
    c = lot(w, -25, -16, -15, 0, 'n'); sch = 'cal_almagre'; pavement(c, 0, 1, 10, 2, 'cemento')
    body(c, 0, -16, 10, 0, 4, sch, wear=.35, plinth=2)
    room(c, 2, -8, 8, -2, 4, 'yellow_terracotta', 'stripped_mangrove_wood', 1, 'stripped_mangrove_log', 'cemento_rojo', beam='dark_oak', beams=[3, 7], cen='flor')
    room(c, 2, -14, 8, -10, 4, 'mushroom_stem', 'mud_bricks', 1, 'stripped_spruce_log', 'cocina', beam='spruce', axis='x', beams=[-13], cen='rombo')
    door(c, 's', 5, 0, 2, 3, sch, open=True, hood='slab'); win(c, 's', 2, 0, 2, 2, sch, 'shutters', 3); win(c, 's', 8, 0, 1, 2, sch, 'shutters', 3, open='half', flowers='poppy')
    door(c, 'n', 3, -16, 1, 3, sch, top='lattice', hood=None); win(c, 'n', 6, -16, 2, 2, sch, 'shutters', 3); idoor(c, 8, -9, 'north', 'mangrove', open=True)
    tiled(c, 0, -16, 10, 0, 6, 'teja_vieja', sch); A.awning(c.frame(1, 1, 0), 7, 2, sch, 4, .8, posts=False)
    c.sign(4, 4, 1, ['万货店', '赊账先看账本'], facing='south', wood='mangrove', color='yellow') if c.is_air(4, 4, 1) else None
    # shop
    F.shop_shelves(c, 4, 2, -8, 'south', 6, 3, 'dark_oak', 'general', '除了雪都有'); F.counter(c, 4, 2, -6, 'south', 5, 'dark_oak', glass=(1,)); F.scales(c, 3.4, 3.1, -5.5)
    own(c, 6.3, 3.1, -5.5, 'south_register', 0); pa.put(c, 4.6, 3.1, -5.4, 'candy_animals_tray', 10); own(c, 2, 4.25, -6.3, 'south_pegs_shop', -90, .9, on='wall'); pic(c, 5.4, 2, -3.4, 'south_straw', 0, 3, on='floor')
    F.sacks(c, 2, 2, -3, 'east', 3, ('rice', 'beans', 'coffee')); own(c, 2, 4.35, -2.5, 'south_shelf_sweets', -90, on='wall')
    F.barrels(c, 8, 2, -4, 'west', 3, 2); F.prop(c, 3.5, 5.9, -4.5, 'banana_stem', 1.3, 20, True); F.prop(c, 7.6, 5.9, -6.4, 'fish_string', .8, 90, True)
    F.chandelier(c, 5, 5, -4, 'wheel', 0, 4); glow(c, 2, -8, 8, -2, 5, 8); someone(c, 4.5, 2, -6.5, 'townsman_b', 0)
    for x, y, z, l, a in ((2.6, 3.0, -4.9, ['盐', '咸的'], 0), (5.5, 3.15, -4.94, ['收银机', '按一下会响'], 0), (3.9, 2.35, -4.96, ['柜台', '请站在外面'], 0), (7.35, 3.1, -2.7, ['油', '点灯用 别喝'], -90)):
        card(c, x, y, z, l, a)
    c.painting(7, 4, -2, 'north', 'macondo:lottery_divine_providence'); pb.put(c, 8.3, 3.72, -4.0, 'umbrella_closed', -90, .4, 70); F.field_tools(c, 7, 2, -2, 'north', 1)
    A.floor(c, 5, -1, 6, 0, 1, 'cocina')
    # back room: sacks, a cot, the ledger
    F.bed_simple(c, 2, 2, -14, 'south', blanket='green'); F.crates(c, 7, 2, -14, 2, 1, 2, 'mango'); F.side_table(c, 3, 2, -14, 'south', 'spruce', 'crate'); F.oil_lamp(c, 3.5, 3, -13.5)
    own(c, 4.4, 4.1, -9, 'south_shelf_store', 180, 1.05, on='wall'); own(c, 4.6, 5.9, -11.6, 'south_herbs', 4, .95, on='ceiling'); crates(c, ((5, -14, 2),)); card(c, 5.5, 3.55, -13.97, ['佩特拉 第三车', '付兔子 收了'], 0, .36); pic(c, 5, 2, -11.8, 'south_straw', 60, 3.4, on='floor')
    F.sack(c, 4.5, 2, -11.6, 'closed', 1); F.sack(c, 5.3, 2, -11.3, 'rice', 1, 40); F.sack(c, 5.0, 2.7, -11.6, 'closed', .8, 90)
    c.animal(4.8, 3.35, -11.5, 'cat', 40, '{variant:"minecraft:tabby",Silent:1b}'); lantern(c, 5, 4, -12, 1); c.set(6, 2, -10, 'lectern[facing=north]')
    c.lectern(6, 2, -10, 'north', '赊账本', '店主', ['佩特拉·科特斯：香槟三箱，香槟三箱，香槟三箱。\n已付，付的是活兔子。', '布恩迪亚家：面粉、糖、金币大小的盒子十七只。\n没说装什么。', '香蕉公司：防雨布，九千码。\n我问要下雨吗。\n他们笑了。'])
    c.chest(2, 2, -11, 'east', [st('candle', 32, 0), st('lead', 4, 2), st('salmon', 6, 5, '咸鱼'), st('paper', 12, 9, '没人认领的标签'), st('gold_nugget', 3, 14, '假币')])
    card(c, 2.5, 3.6, -13.96, ['床', '困了用'], 0)


# ------------------------------------------------------------------ corner bar
def bar(w):
    """Corner bar that never closes: the cut corner has no door. Bets are taken on the rain."""
    c = lot(w, -14, -16, -4, -5, 'n'); sch = 'mostaza'; pavement(c, -3, 1, 10, 2); c.fill(-3, 1, -11, -1, 1, 0, 'brick_slab')
    blot(c, -3, 1, -11, -1, 1, 0, ['brick_slab', 'granite_slab', 'mud_brick_slab', 'brick_slab'], 2.5); c.fill(-3, 1, -11, -3, 1, 0, 'smooth_stone_slab')
    c.fill(-3, 0, -11, -1, 0, 0, 'stone')
    body(c, 0, -11, 10, 0, 4, sch, 'clapboard', plinth=2, frieze='birch')
    room(c, 2, -9, 8, -2, 4, 'stripped_warped_hyphae', 'bamboo_planks', 2, 'stripped_oak_log', 'tablas', beam='spruce', beams=[4, 7], cen='ave')
    for x, z in ((0, 0), (1, 0), (0, -1)): c.clear(x, 2, z, x, 6, z); c.set(x, 1, z, 'smooth_stone')
    for x, z in ((2, 0), (0, -2)): c.fill(x, 1, z, x, 6, z, 'smooth_quartz')
    for x, z in ((1, -1), (1, -2), (2, -1)): c.clear(x, 2, z, x, 4, z); c.set(x, 1, z, 'polished_granite'); c.set(x, 5, z, 'stripped_oak_log')
    c.set(1, 4, -1, 'bamboo_trapdoor[half=top]')
    door(c, 's', 5, 0, 2, 3, sch, top='lattice', open=True, hood=None, frame=False); win(c, 's', 8, 0, 1, 2, sch, 'shutters', 3)
    door(c, 'w', -6, 0, 2, 3, sch, top='lattice', open=True, hood=None, frame=False); win(c, 'w', -9, 0, 1, 2, sch, 'shutters', 3, flowers='poppy')
    door(c, 'n', 3, -11, 1, 3, sch, top='lattice', hood=None)
    A.roof(c, [(-2, -12, 11, 2)], 6, 'tabla', .5, eave='spruce', ridge=None)
    F.bar_back(c, 8, 2, -6, 'west', 5, 'dark_oak', '转角酒吧'); F.bar_counter(c, 6, 2, -6, 'west', 5, 'dark_oak'); someone(c, 7.5, 2, -5.6, 'townsman_a', 90, hat=False)
    cafe(c, 3, -3, 2, 'dark_oak', ((-1, 0, 'east'), (1, 0, 'west'), (0, 1, 'north')), 'hide'); pb.put(c, 3.5, 2.94, -2.5, 'dominoes', 90, .27)
    cafe(c, 3, -8, 2, 'dark_oak', ((1, 0, 'west'), (0, 1, 'north')), 'hide'); bottle_(c, 3.4, 2.94, -7.6, 'green'); pa.put(c, 3.7, 2.94, -7.3, 'coffee_cup', 40)
    someone(c, 4.5, 2.5, -2.5, 'worker', 90, sit=True, hand=False); card(c, 2.05, 4.0, -7.6, ['对手看戏去了', '这局算我赢'], -90, .4)
    F.fan(c, 5, 5, -5); pa.put(c, 5.4, 4.2, -8.95, 'wall_clock', 0, on='wall'); c.painting(7, 4, -9, 'south', 'macondo:ice_factory_poster') if c.is_air(7, 4, -9) else None
    glow(c, 2, -9, 8, -2, 4, 8); someone(c, 4.6, 2, -7.6, 'townsman_b', -70, hand='{id:"minecraft:glass_bottle",count:1}'); pic(c, 4, 2, -5, 'south_scraps', 0, 3.4, on='floor')
    own(c, 8.6, 5.0, 1.0, 'south_sign_bottle', 0, on='wall', vr=1.4)
    c.fill(2, 3, -5, 2, 3, -4, 'air'); bd(c, 2.05, 3.0, -4.0, 'black_concrete', (.06, 1.2, 1.8))
    c.text(2.1, 3.12, -4.0, ['今年雨季有多长', '三周      一赔二', '三个月    一赔九', '四年十一个月零两天', '一赔一万（无人下注）'], .62, -90, color='#e8e4d8', extra='{view_range:.6f}')
    for z, k in ((-4, 0), (-8, 1)):
        cafe(c, -2, z, 1.5, 'spruce', ((0, 1, 'north'), (0, -1, 'south')), 'ladder', ('white', 'yellow')[k]); bottle_(c, -1.6, 2.46, z + .4, ('green', 'brown')[k])
        pa.put(c, -1.3, 2.46, z + .6, 'plate_setting', 30, .3)
    
    c.sign(4, 4, 1, ['转角酒吧', '从不打烊', '门都没装'], facing='south', wood='bamboo')
    F.barrels(c, 9, 2, 1, 'south', 2, 1)
    # yard side: empty bottles, a bucket
    F.crates(c, 6, 1, -13, 2, 1, 1, 'orange'); c.set(8, 1, -12, 'water_cauldron[level=2]')


# ------------------------------------------------------------------ photographer
def photo(w):
    """Portrait studio: a dark room with a red lamp below, daylight under a glass roof above."""
    c = lot(w, 4, -16, 13, -4, 'n'); sch = 'celeste'; pavement(c, 0, 1, 9, 2, 'cemento')
    body(c, 0, -12, 9, 0, 4, sch, plinth=2, wear=.3, cornice=False)
    room(c, 2, -5, 7, -2, 4, 'stripped_pale_oak_wood', 'stripped_dark_oak_wood', 1, 'stripped_dark_oak_log', 'star', beam='dark_oak', beams=[4], cen='onda', paper='sprig')
    room(c, 2, -10, 7, -7, 4, 'black_terracotta', 'polished_blackstone', 1, None, 'tablas', beam='dark_oak', beams=[])
    door(c, 's', 4, 0, 2, 3, sch, hood='slab'); win(c, 's', 7, 0, 1, 2, sch, 'shutters', 3); win(c, 's', 2, 0, 1, 2, sch, 'shutters', 3)
    c.clear(3, 2, -6, 3, 4, -6)
    for i in range(2): bd(c, 3.2 + i * .62, 2, -5.6, ('black_wool', 'gray_wool')[i], (.42, 2.7, .1))
    for i in range(5): c.set(3 + i, 2 + i, -10, S('spruce_stairs', facing='east')); i and c.fill(3 + i, 2, -10, 3 + i, 1 + i, -10, 'spruce_planks')
    # upper floor, set back behind a terrace
    A.floor(c, 1, -4, 8, -1, 6, 'tablas'); c.walls(0, 6, -12, 9, 6, 0, 'smooth_quartz'); c.fill(0, 6, 1, 9, 6, 1, S('smooth_quartz_stairs', facing='north', half='top'))
    A.rail(c, 0, 0, 9, 0, 7, 'pale_oak', .3, 'baluster'); A.rail(c, 0, -4, 0, -1, 7, 'pale_oak', 0, 'baluster'); A.rail(c, 9, -4, 9, -1, 7, 'pale_oak', 0, 'baluster')
    A.room(c, 1, -12, 8, -5, 7, 4, 'clapboard', sch, .2, plinth=1); A.floor(c, 2, -11, 7, -6, 6, 'tablas'); c.clear(4, 6, -10, 6, 6, -10); c.set(7, 6, -10, S('spruce_stairs', facing='east'))
    c.fill(4, 7, -9, 6, 7, -9, 'pale_oak_fence')
    for x in range(1, 9):
        for i, z in enumerate(range(-5, -13, -1)):
            y = 11 + (i + 1) // 2 if i < 5 else 13 - (i - 4) // 2
            c.set(x, y, z, 'stripped_dark_oak_log[axis=z]' if x in (1, 4, 5, 8) and i % 1 == 0 and x in (1, 8) else 'white_stained_glass' if (x + i) % 5 else 'light_gray_stained_glass')
    for x in (1, 8):
        for i, z in enumerate(range(-5, -13, -1)): y = 11 + (i + 1) // 2 if i < 5 else 13 - (i - 4) // 2; c.fill(x, 11, z, x, y, z, 'pale_oak_planks')
    c.fill(2, 11, -12, 7, 11, -12, 'pale_oak_planks')
    c.clear(3, 7, -5, 4, 8, -5); c.door(3, 7, -5, 'north', 'pale_oak', 'left', True); c.door(4, 7, -5, 'north', 'pale_oak', 'right', True)
    c.fill(6, 8, -5, 7, 9, -5, 'white_stained_glass_pane')
    c.sign(3, 4, 1, ['照相馆', '拍照不掉魂', '掉了可以退'], facing='south', wood='pale_oak')
    # reception
    F.desk(c, 6, 2, -5, 'south', 'dark_oak', ('oil_lamp', 'book_stack'), 3); F.lamp(c, 6, 4, -4, 11); F.sofa(c, 2, 2, -3, 'east', 2, 'green'); F.rug(c, 4, -4, 5, -2, 2, 'green')
    F.plant(c, 7, 2, -2, 'fern', 1.5)
    c.painting(7, 4, -3, 'west', 'macondo:remedios_daguerreotype'); c.painting(5, 4, -5, 'south', 'macondo:colonel_portrait'); own(c, .8, 4.7, 1.0, 'south_sign_camera', 0, on='wall', vr=1.4)
    for z, y, k, W in ((-4.4, 4.45, 2, .62), (-3.6, 4.6, 6, .74), (-2.75, 4.45, 3, .62), (-1.95, 4.6, 8, .7), (-4.05, 3.55, 5, .5), (-2.4, 3.5, 4, .5)):                       # the wall of people who stood still
        bd(c, 2.012, y - W * .72, z, 'stripped_dark_oak_wood', (.02, W * 1.44, W * 1.1)); pic(c, 2.02, y, z, f'south_photo_{k}', -90, W)
    F.chair(c, 6, 2, -4, 'north', 'velvet', seat='green'); note(c, 6, 4, -5, 'south', 'glass_pane'); card(c, 6.5, 3.55, -4.97, ['上帝肖像', '第十七次尝试', '（又是一片白）'], 0, .3)
    c.lectern(2, 2, -5, 'east', '取像须知', '照相师', ['照片洗好请早取。\n放久了，人会先老。', '合影请站近一点。\n名字写背面，免得一百年后都叫奥雷里亚诺。', '上次来拍空广场的客人：\n您说那天广场上什么也没有。\n底片同意您的说法。\n我不同意。'])
    # dark room
    c.set(2, 5, -8, 'redstone_wall_torch[facing=east]'); c.set(7, 4, -8, 'redstone_wall_torch[facing=west]'); c.set(4, 5, -8, 'light[level=6]')
    c.set(7, 5, -7, 'redstone_wall_torch[facing=north]')
    for x in (5, 6): c.set(x, 2, -10, 'barrel[facing=south]')
    own(c, 2, 4.3, -8.6, 'south_shelf_paint', -90, .9, on='wall')
    F.shelf(c, 7, 4, -10, 'south', (F.bottle(0x3040A0), F.bottle(0xD0D0D0), F.bottle(0x207030)), 'spruce'); bd(c, 6.5, 3.05, -6.6, 'red_stained_glass', (.24, .36, .24))
    bd(c, 6.5, 3.09, -6.6, 'redstone_block', (.12, .2, .12), bright=12); pic(c, 4.6, 2, -8.4, 'south_scraps', 0, 2.6, on='floor')
    F.table(c, 5, 2, -7, 'north', 3, 1, 'dark_oak')
    for i, k in enumerate(('red', 'white', 'cyan')):
        bd(c, 4.3 + i * .85, 3.05, -6.5, k + '_concrete', (.6, .1, .45)); bd(c, 4.3 + i * .85, 3.12, -6.5, 'light_gray_stained_glass', (.5, .05, .35))
    A.rope(c, (2.2, 4.7, -7.4), (7.8, 4.7, -8.8), .15, 'white_wool', .02)
    for i, k in enumerate((0, 1, 6, 8, 4, 7)): pic(c, 2.75 + i * .88, 4.33, -7.53 - i * .22, f'south_photo_{k}', 14, .56, vr=.9)
    card(c, 5.3, 4.25, -6.03, ['第一张：三千人', '第二张：没有人', '相隔 五分钟'], 180, .46)
    pa.put(c, 2.5, 2, -7.5, 'suitcase', 90)
    # studio under glass
    pic(c, 3.5, 8.75, -11, 'south_backdrop', 0, 3.3, vr=.8); pa.put(c, 3.4, 7, -6.9, 'daguerreotype_camera', 180); someone(c, 3.4, 7, -5.95, 'gaston', 180, hat=False, pose='crouching'); F.chair(c, 3, 7, -10, 'south', 'velvet', seat='red')
    bd(c, 2.45, 7, -9.6, 'quartz_pillar', (.42, 1.1, .42)); pb.put(c, 2.45, 8.1, -9.6, 'candlestick')
    someone(c, 3.5, 7.5, -9.5, 'townswoman_a', 0, sit=True); someone(c, 2.6, 7, -8.5, 'child_boy', -8); bd(c, 3.4, 7.9, -6.25, 'black_wool', (.66, .85, 1.05))
    card(c, 5.0, 9.2, -5.04, ['照相师在布底下', '勿掀'], 180, .4); F.divider(c, 6, 7, -7, 'west', 3, 'blue_glazed_terracotta')
    stand(c, 7.5, 7, -8.5, chest='{id:"minecraft:iron_chestplate",count:1}', head='{id:"minecraft:iron_helmet",count:1}', yaw=90)
    F.rug(c, 2, -10, 4, -8, 7, 'persian'); F.shelf(c, 7, 9, -7, 'west', (hat_item('plume'), hat_item('kepi'), hat_item('panama'))); card(c, 5.4, 8.3, -10.94, ['请不要眨眼', '数到四年', '就好了'], 0, .5)
    # terrace: prints drying
    for z in (-1, -3):
        c.fill(1, 7, z, 1, 8, z, 'pale_oak_fence'); c.fill(8, 7, z, 8, 8, z, 'pale_oak_fence'); A.rope(c, (1.5, 8.8, z + .5), (8.5, 8.8, z + .5), .2, 'white_wool', .03)
        [pic(c, 2.3 + i * 1.05, 8.3, z + .5, f'south_photo_{(i + (z == -3) * 4) % 9}', 0, .52, sky=True, vr=.9) for i in range(6)]
    c.pot(2, 7, -2, 'fern'); c.set(8, 7, -2, 'barrel[facing=up]')


# ------------------------------------------------------------------ the Moscote girls' music school
def music(w):
    """Clavichord lessons and felt flowers: seven chairs for seven sisters, the last one very small."""
    c = lot(w, 14, -16, 24, -1, 'n', G - 1); sch = 'crema'; pavement(c, 0, 1, 10, 2)
    body(c, 0, -15, 10, 0, 4, sch, plinth=2, wear=.25, pilasters=(0, 10))
    room(c, 2, -7, 8, -2, 4, 'mushroom_stem', 'pale_oak_planks', 1, 'smooth_quartz', 'blue', beam='pale_oak', beams=[3, 7], cen='greca', paper='sprig')
    room(c, 2, -13, 8, -9, 4, 'stripped_cherry_wood', 'stripped_mangrove_wood', 1, 'stripped_mangrove_log', 'tablas', beam='spruce', axis='x', beams=[-10], skip='s', cen='ave')
    door(c, 's', 5, 0, 2, 3, sch, hood='stairs'); win(c, 's', 2, 0, 2, 3, sch, 'reja', 2, base='block'); win(c, 's', 8, 0, 1, 2, sch, 'shutters', 3, flowers='poppy')
    slot_win(c, 'w', -5, 0, 2, 2, sch); slot_win(c, 'w', -12, 0, 2, 2, sch); door(c, 'n', 4, -15, 1, 3, sch, top='lattice', hood=None); win(c, 'n', 6, -15, 2, 2, sch, 'shutters', 3)
    c.clear(5, 2, -8, 6, 4, -8); c.set(5, 4, -8, S('smooth_quartz_stairs', facing='west', half='top')); c.set(6, 4, -8, S('smooth_quartz_stairs', facing='east', half='top'))
    tiled(c, 0, -15, 10, 0, 6, 'teja_vieja', sch, eave='cornice:quartz')
    c.sign(4, 4, 1, ['音乐课 绒布花', '迟到者', '弹音阶到天黑'], facing='south', wood='pale_oak')
    # salon
    F.clavichord(c, 3, 2, -7, 'south'); F.chair(c, 3, 2, -6, 'north', 'stool', seat='red_wool'); someone(c, 3.5, 2.55, -5.5, 'child_girl', 180, sit=True)
    names = ('安帕萝', '二姐', '三姐', '四姐', '五姐', '六姐', '蕾梅黛丝')
    for i in range(5): F.chair(c, 8, 2, -7 + i, 'west', 'cane', 'pale_oak' if i % 2 else 'dark_oak'); card(c, 8.96, 3.6, -6.5 + i, [names[i]], 90, .34)
    F.chair(c, 7, 2, -2, 'north', 'cane', 'pale_oak'); card(c, 7.5, 3.6, -1.04, [names[5]], 180, .34)
    for p in ((-.18, 0, -.18), (.18, 0, -.18), (-.18, 0, .18), (.18, 0, .18)): bd(c, 6.45 + p[0], 2, -1.45 + p[2], 'stripped_pale_oak_log', (.06, .3, .06))
    bd(c, 6.45, 2.3, -1.45, 'pink_wool', (.46, .08, .46)); bd(c, 6.45, 2.38, -1.25, 'stripped_pale_oak_log', (.44, .4, .05)); item(c, 6.45, 2.4, -1.5, 'pink_dye', .3, 0, True)
    card(c, 6.45, 3.0, -1.04, ['蕾梅黛丝', '（脚够不着地）'], 180, .3)
    F.chandelier(c, 5, 5, -4, 'crystal', 0, 8); F.rug(c, 4, -5, 6, -3, 2, 'blue'); F.curtains(c, 3, 2, -2, 'north', 2, 3, 'light_blue', .4)
    pa.put(c, 7.4, 4.3, -6.96, 'cuckoo_clock', 0, on='wall'); F.wall_lamp(c, 2, 4, -4, 'east', 'sconce')
    own(c, 1.5, 5.0, 1.0, 'south_sign_lyre', 0, on='wall', vr=1.4); pic(c, 2, 4.35, -2.6, 'south_photo_3', -90, .6)
    c.lectern(2, 2, -3, 'east', '乐谱', '音乐老师', ['第一课：坐直。\n第二课：手腕。\n第三课：别看窗外那个意大利人。', '第四课：我说了别看。'])
    # class room
    F.blackboard(c, 5, 2, -13, 'south', 3, ('do re mi fa', '不许哼婚礼进行曲'), False); F.school_desk(c, 3, 2, -11, 'north'); F.school_desk(c, 6, 2, -11, 'north')
    F.table(c, 3, 2, -9, 'north', 2, 1, 'spruce')
    for i, k in enumerate(('poppy', 'cornflower', 'allium', 'orange_tulip', 'pink_tulip', 'oxeye_daisy')): item(c, 3.1 + (i % 3) * .6, 3.06, -8.75 + (i // 3) * .45, k, .38, 40 * i, True)
    bd(c, 4.6, 3.05, -8.6, 'red_wool', (.4, .16, .3), 20); bd(c, 4.55, 3.21, -8.6, 'yellow_wool', (.36, .12, .28), -14); F.bookcase(c, 8, 2, -11, 'west', 3, 2, 'mangrove')
    pa.put(c, 8.5, 4, -10.6, 'toy_ballerina', 90); pa.put(c, 8.5, 4, -11.5, 'music_box', 70)
    pic(c, 4.4, 2, -9.6, 'south_petals', 0, 3, on='floor'); own(c, 4.6, 4.25, -8, 'south_pegs_lady', 180, .9, on='wall')
    lantern(c, 4, 4, -11, 1); lantern(c, 7, 4, -12, 1); c.set(2, 2, -13, 'potted_flowering_azalea_bush'); c.painting(2, 4, -10, 'east', 'macondo:saint_a')
    c.chest(8, 2, -13, 'west', [st('paper', 9, 0, '未寄出的情书'), st('paper', 6, 1, '寄错的情书'), st('sweet_berries', 12, 4, '番石榴软糖'), st('red_wool', 5, 9, '绒布')])


# ------------------------------------------------------------------ second street, north side: barber, tinsmith
def barber(w):
    """Barber who also makes wigs for saints from the hair of a girl too beautiful to comb it."""
    c = lot(w, -25, 10, -16, 22, 's'); sch = 'naranja'; pavement(c, 0, 1, 9, 1, 'cemento')
    body(c, 0, -12, 9, 0, 4, sch, wear=.35, plinth=2, top=1)
    room(c, 2, -10, 7, -8, 4, 'yellow_terracotta', 'mud_bricks', 1, 'stripped_oak_log', 'tablas', beam='spruce', beams=[3, 6], cen='oro')
    room(c, 2, -6, 7, -2, 4, 'smooth_quartz', 'warped_planks', 1, 'warped_planks', 'check', beam='pale_oak', beams=[2, 7], cen='greca')
    door(c, 's', 5, 0, 2, 3, sch, open=True, hood='stairs'); win(c, 's', 2, 0, 2, 2, sch, 'arch', 3, grille=True); idoor(c, 7, -7, 'north', 'warped', open=True)
    door(c, 'n', 3, -12, 1, 3, sch, top='lattice', hood=None)
    A.parapet(c, 0, -12, 9, 0, 7, sch, 'stepped', 4, True, 's'); A._cornice(c.frame(0, 0, 0), 0, 9, 6, fam('sandstone'))
    A.roof(c, [(0, -13, 9, -1)], 7, 'zinc_rojo', .25, lean='s', ridge=None)
    for y in range(2, 5): out(c, 1.0, y, 1.35, ('red_concrete', 'white_concrete', 'blue_concrete')[y % 3], (.3, 1, .3), 45)
    for i in range(6): out(c, 1.0, 2 + i * .5, 1.35, ('red_concrete', 'white_concrete', 'light_blue_concrete', 'white_concrete')[i % 4], (.32, .26, .32), 45 + i * 15)
    c.sign(4, 4, 1, ['剃头 刮脸 火罐', '政治话题', '另收二分'], facing='south', wood='warped')
    # shop
    F.barber_corner(c, 3, 2, -6, 'south', 1); F.chair(c, 7, 2, -3, 'west', 'bentwood'); F.chair(c, 7, 2, -4, 'west', 'bentwood'); F.table_round(c, 7, 2, -2, 'dark_oak', size=12)
    [item(c, 7.4 + .06 * i, 2.95 + .02 * i, -1.5, 'paper', .5, 30 * i, True) for i in range(3)]
    someone(c, 3.5, 2.55, -3.6, 'jose_arcadio_segundo', 180, sit=True, hat=False); someone(c, 4.7, 2, -4.1, 'townsman_b', 110, hand='{id:"minecraft:shears",count:1}'); F.fan(c, 5, 5, -4)
    glow(c, 2, -6, 7, -2, 4, 7)
    own(c, 8.4, 5.0, 1.0, 'south_sign_scissors', 0, on='wall', vr=1.4); pic(c, 2, 4.2, -3.4, 'south_moustaches', -90, 1.45); own(c, 8, 4.35, -4.85, 'south_pegs_guests', 90, .9, on='wall'); someone(c, 7.45, 2.5, -3.5, 'townsman_a', 90, sit=True, hat=False, hand='{id:"minecraft:paper",count:1}')
    pic(c, 3.8, 2, -3.6, 'south_clippings', 0, 3.4, on='floor'); c.set(2, 2, -2, 'potted_fern')
    c.text(7.95, 3.5, -2.5, ['价目', '刮脸  二分', '胡尖上蜡 三分', '剃光头  免费', '（头发归店里）'], .55, 90, color='#2a1c10', background=PAPER, extra='{view_range:.6f}')
    # back: his bed, the hair that came in a sack, and three saints who are having theirs done
    F.bed_simple(c, 2, 2, -10, 'south', blanket='orange'); own(c, 5.4, 3.1, -10, 'south_wigs', 0, on='wall'); F.table(c, 5, 2, -8, 'north', 3, 1, 'spruce'); c.set(5, 4, -9, 'light[level=9]')
    for i, (s_, h) in enumerate((('saint_joseph_whole', 'brown_wool'), ('virgin', 'yellow_wool'), ('saint_joseph_whole', 'black_wool'))):
        x = 4.5 + i * .95; F.prop(c, x, 3.05, -7.5, s_, .85, 170 + 10 * i); bd(c, x, 3.72, -7.48, h, (.24, .16, .26)); bd(c, x, 3.36, -7.38, h, (.26, .42, .08))
    card(c, 5.5, 4.2, -7.04, ['圣徒假发', '真发 不褪色', '修女院定制三顶'], 180, .36); own(c, 2, 4.15, -8.6, 'south_shelf_apothecary', -90, .8, on='wall'); item(c, 4.0, 3.06, -7.3, 'shears', .4, 30, True)
    lantern(c, 5, 4, -9, 1); F.trunk(c, 2, 2, -8, 'east', items=[st('shears', 1, 0), st('string', 33, 1, '一束长发'), st('honeycomb', 4, 5, '胡子蜡'), st('paper', 2, 8, '修女院订单')]); pic(c, 5, 2, -8.8, 'south_clippings', 90, 2.6, on='floor'); F.rug(c, 3, -9, 4, -9, 2, 'straw')
    c.lectern(7, 2, -10, 'west', '主顾', '剃头匠', ['有位姑娘嫌头发碍事，自己剪了，剃得精光。\n\n头发装了一麻袋，叫我拿走。', '她光着头走过广场，\n全镇的男人还是撞了墙。\n\n我想，这不是头发的事。', '圣约瑟戴上以后，\n来告解的姑娘多了一倍。\n神甫让我改短。'])


def tinsmith(w):
    """Tinsmith: star lanterns for the street, seventy-two chamber pots with holes, and one long box that must be soldered shut."""
    c = lot(w, -15, 8, -4, 22, 's'); sch = 'gris'; pavement(c, 0, 1, 11, 1, 'tabla')
    body(c, 0, -14, 11, 0, 4, sch, 'clapboard', wear=.5, plinth=1, frieze='oak')
    room(c, 2, -12, 9, -9, 4, 'stripped_birch_wood', 'stripped_spruce_wood', 1, 'stripped_spruce_log', 'cocina', beam='spruce', beams=[3, 6], cen='verde')
    room(c, 2, -7, 9, -2, 4, 'mushroom_stem', 'cobblestone', 1, 'stripped_spruce_log', 'tierra', beam='spruce', beams=[4, 7])
    door(c, 's', 4, 0, 2, 3, sch, top='lattice', open=True, hood=None, frame=False); win(c, 's', 8, 0, 2, 2, sch, 'shutters', 3)
    door(c, 'e', -5, 11, 2, 3, sch, top='lattice', open=True, hood=None, frame=False); win(c, 'e', -11, 11, 2, 2, sch, 'shutters', 3); idoor(c, 5, -8, 'north', 'spruce')
    door(c, 'n', 7, -14, 1, 3, sch, top='lattice', hood=None)
    A.roof(c, [(-1, -15, 12, 1)], 6, 'zinc', .5, gables='', eave='spruce', ridge=None)
    c.sign(3, 4, 1, ['铁皮匠', '补锅 补盆', '补夜壶'], facing='south', wood='spruce'); own(c, 1.6, 5.5, 1.0, 'south_star', 0, 1.2, on='ceiling', vr=1.5)
    own(c, 7.0, 5.6, 1.0, 'south_star', 0, 1.0, on='ceiling', vr=1.5)
    # workshop
    F.forge(c, 3, 2, -7, 'south'); F.workbench(c, 8, 2, -7, 'south', 3); own(c, 7.6, 3.08, -6.5, 'south_tins', 0); own(c, 2.5, 3, -2.3, 'south_tins', 180, .9)
    c.set(2, 2, -2, 'barrel[facing=up]')
    for i, (x, z, k) in enumerate(((5.5, -3.4, 1.0), (8.6, -4.6, .8), (6.6, -6.0, .7), (2.6, -4.2, .8))): own(c, x, 5.85 - .4 * (i % 2), z, 'south_star', 30 * i, k, on='ceiling')
    someone(c, 5.6, 2, -5.4, 'worker', 150, hat=False, hand='{id:"minecraft:mace",count:1}')
    own(c, 2, 4.3, -3.4, 'south_pegs_smith', -90, on='wall');
    # the long box
    bd(c, 7.6, 2, -2.6, 'spruce_planks', (2.6, .3, .2)); bd(c, 7.6, 2, -3.2, 'spruce_planks', (2.6, .3, .2)); bd(c, 7.6, 2.3, -2.9, 'polished_andesite', (2.5, .62, .95))
    bd(c, 7.6, 2.92, -2.9, 'smooth_stone', (2.6, .1, 1.05)); [bd(c, 6.5 + .55 * i, 3.02, -2.42, 'iron_block', (.12, .03, .06)) for i in range(5)]
    c.text(7.6, 2.45, -2.4, ['寄 布恩迪亚家', '第十只箱 · 铅封'], .5, 0, color='#d8d8d0', extra='{view_range:.5f}'); c.set(6, 4, -2, 'light[level=10]'); glow(c, 2, -7, 9, -2, 5, 7)
    pa.put(c, 9.4, 2, -5.4, 'chamberpot_stack', -60); pa.put(c, 9.3, 2, -4.3, 'chamberpot_stack', -100, .5); pa.put(c, 8.7, 2, -5.2, 'chamberpot', 30)
    card(c, 9.96, 3.5, -4.6, ['夜壶七十二只', '补底', '急'], 90, .4)
    # kitchen and bed behind
    F.kitchen_table(c, 6, 2, -11, 'south', 2, 1); F.hearth(c, 8, 2, -12, 'south'); F.bed_simple(c, 2, 2, -12, 'south', blanket='gray'); F.water_jars(c, 2, 2, -9, 'east')
    own(c, 8.2, 4.2, -8, 'south_shelf_store', 180, .8, on='wall'); own(c, 3.6, 4.3, -8, 'south_pegs_kitchen', 180, .85, on='wall'); own(c, 5.5, 5.9, -10.4, 'south_herbs', 0, .8, on='ceiling'); F.chair(c, 6, 2, -10, 'north', 'hide', 'spruce'); lantern(c, 5, 4, -11, 1)
    c.set(9, 2, -9, 'potted_fern'); c.painting(4, 3, -12, 'south', 'macondo:saint_b'); [item(c, 3.4 + i * .3, 2.02, -9.6 + .2 * (i % 2), 'iron_nugget', .3, 70 * i, True) for i in range(5)]


# ------------------------------------------------------------------ Pilar Ternera
def pilar(w):
    """Two rooms that smell of smoke. The cards know everything except how to keep a boy away from the theatre."""
    c = lot(w, -62, 4, -55, 22, 'n'); sch = 'cal_anil'; r = c.w.rng
    c.fill(0, 0, -14, 7, 1, 0, 'mud_bricks'); A.floor(c, 0, -14, 7, 0, 1, 'tierra')
    A.room(c, 0, -14, 7, 0, 1, 6, 'bahareque', sch, .35, posts=7); c.fill(0, 1, -14, 7, 1, 0, 'mud_bricks'); A.floor(c, 1, -13, 6, -1, 1, 'tierra')
    A.wall(c, 1, -7, 6, -7, 2, 4, 'cal', sch, .3, 's', plinth=0); c.fill(1, 2, -7, 6, 2, -7, 'packed_mud')
    A.door(c.frame(2, 2, 0), 1, 2, sch, 'flat', hood=None, step=False, wood='spruce', open=True, frame=False); A.window_shutters(c.frame(5, 3, 0), 1, 1, sch, sill=None, hood=False)
    A.window_shutters(A.face(c, 0, 3, -4, 'w'), 1, 1, sch, sill=None, hood=False); c.set(7, 3, -10, 'warped_fence')
    A.door(A.face(c, 5, 2, -14, 'n'), 1, 2, sch, 'flat', hood=None, step=False, wood='spruce', frame=False); c.clear(4, 2, -7, 4, 3, -7)
    for i in range(6): bd(c, 4.12 + i * .15, 2.25, -6.5, ('red_wool', 'yellow_wool', 'orange_wool')[i % 3], (.1, 1.72, .05), vr=.6)
    for z in (-4, -10): c.fill(1, 6, z, 6, 6, z, S('stripped_spruce_log', axis='x'))
    ro = A.roof(c, [(0, -15, 7, 2)], 6, 'palma_gris', 1, gables='ns'); [A.roof_gables(c, ro, s, z, 0, 7, 6, 'packed_mud') for s, z in (('s', 0), ('n', -14))]
    for x in (0, 7): c.fill(x, 1, 2, x, 5, 2, 'spruce_fence')
    c.set(2, 0, 1, 'mud_bricks'); c.set(2, 1, 1, S('mud_brick_stairs', facing='north'))
    F.rocking_chair(c, 5, 1, 1, 'south', 12); c.set(7, 1, 1, 'potted_flowering_azalea_bush')
    c.sign(4, 3, 1, ['算命', '不收死人钱'], facing='south', wood='spruce'); c.set(6, 1, 1, 'decorated_pot'); c.set(1, 1, 2, 'potted_azalea_bush')
    [bd(c, 1.5 + i * 1.3, 5.95, 2.5, ('potted_dead_bush', 'potted_fern', 'potted_allium', 'potted_fern', 'potted_dead_bush')[i], (.45, -.65, .45)) for i in range(5)]
    # room of the cards
    F.table_round(c, 3, 2, -4, 'spruce', 'red', 18); pb.put(c, 3.5, 2.98, -3.5, 'playing_cards', 180, .3); pb.put(c, 3.05, 2.98, -3.75, 'candlestick'); c.set(3, 4, -4, 'light[level=9]')
    someone(c, 3.5, 2.5, -4.6, 'pilar_ternera', 0, sit=True); F.chair(c, 3, 2, -5, 'south', 'hide', 'spruce'); F.chair(c, 3, 2, -3, 'north', 'hide', 'spruce')
    c.set(1, 2, -6, 'campfire[lit=true,signal_fire=false]'); bd(c, 1.5, 2, -5.5, 'mud_bricks', (1.05, .34, 1.05))
    [bd(c, 1.5 + .4 * math.cos(a), 2.34, -5.5 + .4 * math.sin(a), 'coal_block', (.14, .1, .14), 30 * a) for a in range(6)]
    c.emit(1.5, 3.2, -5.5, 'campfire_cosy_smoke', (.1, .1, .1), .01, 1, 14, 24); c.sound_spot(1.5, 2.5, -5.5, 'event.fire_wood', 400, 9, .7)
    F.pot(c, 1.5, 2.5, -5.5, .36); F.trunk(c, 6, 2, -6, 'south', items=[st('paper', 7, 0, '写给他的信'), st('candle', 5, 3), st('dried_kelp', 9, 4, '雪茄'), st('rabbit_foot', 1, 13, '护身符')])
    own(c, 7, 4.35, -3.6, 'south_shelf_apothecary', 90, on='wall'); own(c, 3.4, 5.96, -4.5, 'south_herbs', 0, 1.15, on='ceiling'); c.painting(1, 3, -2, 'east', 'macondo:saint_a'); F.birdcage(c, 2, 5, -2, 'hanging', 0, None, 3)
    pic(c, 4.7, 4.35, -6, 'south_cards', 0, 3.2); F.bench(c, 1, 2, -3, 'east', 2, 'plank', 'spruce'); pa.put(c, 6.3, 2.92, -5.6, 'coffee_pot', 30, .3); pa.put(c, 6.75, 2.92, -5.35, 'coffee_cup', 0); [bd(c, 2.5 + .24 * i, 2, -5.75 + .1 * (i % 2), 'stripped_oak_log', (.2, .2, .62), 10 * i - 8) for i in range(3)]
    [bd(c, 2.62 + .24 * i, 2.2, -5.7, 'stripped_oak_log', (.2, .2, .6), 6 - 9 * i) for i in range(2)]; pic(c, 3.4, 2.03, -2.6, 'south_petals', 60, 2.6, on='floor'); c.animal(1.5, 2.45, -2.0, 'cat', -70, '{variant:"minecraft:all_black",Silent:1b}')
    F.prop(c, 5.4, 5.95, -2.4, 'banana_stem', 1.0, 0, True); [bd(c, 4.6 + i * .4, 5.3, -.2, ('potted_dead_bush', 'potted_fern', 'potted_allium')[i % 3], (.4, -.6, .4)) for i in range(4)]
    F.rug(c, 2, -5, 5, -3, 2, 'wayuu'); c.animal(5.6, 2, -1.6, 'chicken', 60); card(c, 4.9, 3.7, -.04, ['算命 一次', '两个比索', '哭 不收钱'], 180, .34)
    # bedroom: supper for two, the bed strewn with rosemary, nobody came
    F.bed_net(c, 2, 2, -13, 'south', True, 'white', 'white', 'spruce', 'prop')
    [item(c, 2.3 + r.random() * 1.5, 2.66, -12.6 + r.random() * 1.4, 'fern', .22, float(r.uniform(0, 360)), True, vr=.35) for _ in range(9)]
    F.table_round(c, 5, 2, -10, 'spruce', 'white'); pa.put(c, 5.25, 2.98, -9.3, 'plate_setting', 0, .3); pa.put(c, 5.75, 2.98, -9.75, 'plate_setting', 180, .3)
    pb.put(c, 5.5, 2.98, -9.5, 'candlestick', 0, .16); c.set(5, 4, -10, 'light[level=8]'); F.chair(c, 5, 2, -9, 'north', 'hide', 'spruce', yaw=20)
    F.chair(c, 5, 2, -11, 'south', 'hide', 'spruce'); bottle_(c, 5.15, 2.98, -9.62, 'orange', .8)
    own(c, 6.0 + 1, 4.1, -10.6, 'south_pegs_lady', 90, .8, on='wall'); pic(c, 3.2, 2, -10.6, 'south_petals', 0, 3, on='floor')
    F.washbasin(c, 1, 2, -9, 'east', 'spruce'); c.painting(6, 3, -8, 'west', 'macondo:colonel_portrait'); F.wall_lamp(c, 1, 4, -11, 'east', 'oil'); F.rug(c, 3, -10, 4, -8, 2, 'straw')
    c.set(1, 2, -13, 'decorated_pot'); card(c, 4.5, 3.4, -13.96, ['他留的字条', '散戏就回来'], 0, .3); note(c, 4, 4, -13, 'south', 'paper', invisible=True)
    c.lectern(6, 2, -13, 'west', '牌', '庇拉尔·特尔内拉', ['我跟他说：今晚别去看戏。\n牌上说的。\n\n他说：女人都这么说。', '床铺好了，迷迭香也撒了。\n饭摆了两份。\n\n第二天早上，\n我把两份都收了。'])
    # yard: lean-to kitchen, gate to the second street
    A.earth(c, 0, -18, 7, -15); A.fence(c, [(0, -15), (0, -18), (7, -18), (7, -15)], 'estacas', 0, gaps=[(3, -18), (4, -18)]); F.water_jars(c, 6, 1, -15, 'north')
    c.set(1, 1, -16, 'composter[level=6]'); c.animal(4.6, 1, -16.4, 'chicken', 120); F.pan(c, 2, 3, -15.02, .36, yaw=180)
    A.rope(c, (.5, 2.6, -16.6), (7.5, 2.6, -16.9), .25, 'white_wool', .03)
    [out(c, 1.6 + i * 1.2, 1.55 + .06 * i, -16.7, ('red_wool', 'white_wool', 'yellow_wool', 'light_blue_wool')[i], (.8, .95, .04), 0, 0, .9) for i in range(4)]


# ------------------------------------------------------------------ the lane beside the theatre: Aureliano Jose's corner
def corner(w):
    """The wall where Aureliano Jose fell, and the queue that formed afterwards."""
    r = w.rng; y = G
    for i in range(64):                                       # bullet holes: small dark dots with a chipped rim
        u, v = r.normal(-8.4, 2.1), abs(r.normal(2.3, .95)) + .3
        if v < 6 and -12.4 < u < -4:
            s = float(r.uniform(.07, .14))
            w.block_display(-54.52 - .5 + .5, y + v, u, 'black_concrete', (.05, s, s), extra='{brightness:{sky:12,block:0},view_range:.8f}') if i % 2 else w.block_display(-54.01, y + v, u, 'gray_concrete', (.04, s * 1.7, s * 1.7), extra='{brightness:{sky:13,block:0},view_range:.8f}')
    for (a, b) in ((-9, 1), (-8, 1), (-8, 2), (-10, 3), (-7, 3), (-9, 4)): w.set(-54, y + b, a, 'packed_mud' if b < 4 else 'mud_bricks')
    for i in range(16): w.item_display(-55.4 - r.random() * 2.2, y + 1.02, -9 + r.normal(0, 1.6), 'minecraft:gold_nugget', .22, float(r.uniform(0, 360)), -90, extra='{view_range:.4f}')
    w.set(-55, y + 1, -8, 'red_candle[candles=3,lit=true]'); w.set(-55, y + 1, -9, 'potted_cornflower'); w.set(-55, y + 1, -10, 'white_candle[candles=2,lit=true]')
    w.set(-55, y + 3, -6, 'air')
    w.sign(-55, y + 2, -6, ['奥雷里亚诺', '何塞', '票递进去了', '人没进去'], facing='west', wood='dark_oak', color='white')
    for i, z in enumerate((-4, -2, 0, 2)): w.set(-56, y + 1, z, 'spruce_fence'); 
    A.rope(w, (-55.5, y + 1.9, -3.5), (-55.5, y + 1.9, -1.5), .2, 'red_wool', .06); A.rope(w, (-55.5, y + 1.9, -1.5), (-55.5, y + 1.9, .5), .2, 'red_wool', .06)
    A.rope(w, (-55.5, y + 1.9, .5), (-55.5, y + 1.9, 2.5), .2, 'red_wool', .06)
    w.sign(-57, y + 1, 3, ['排队请由此', '第四百零一位', '子弹自备'], rot=4, wood='spruce')
    pb.put(w, -57.4, y + 1, -9.2, 'playing_cards', 90, .3); pic(w, -56.7, y + 1, -8.4, 'south_chalk', 70, 1.35, on='floor', sky=True, vr=.8)          # the captain, in chalk
    # tobacco kiosk
    c = lot(w, -62, -13, -59, -10, 'e'); sch = 'verdemar'
    c.fill(0, 0, -3, 3, 1, 0, 'dark_oak_planks'); c.walls(0, 2, -3, 3, 4, 0, 'warped_planks'); c.clear(1, 2, -2, 2, 4, -1); c.clear(1, 3, 0, 2, 4, 0); c.set(1, 2, 0, 'barrel[facing=south]')
    c.set(2, 2, 0, 'barrel[facing=south]'); [c.fill(x, 2, z, x, 4, z, 'stripped_warped_stem') for x in (0, 3) for z in (0, -3)]
    A.roof(c, [(-1, -3, 4, 1)], 5, 'zinc_pintado', .5, ridge=None); card(c, 2.0, 4.0, .06, ['看戏去了', '钱放盒里'], 0, .5)
    [F.shelf(c, x, h, -2, 'south', ('dried_kelp', 'paper', 'stick'), 'dark_oak') for x in (1, 2) for h in (3, 4)]
    pa.put(c, 1.4, 3, .4, 'oil_lamp', 0, .3); [bd(c, 2.2 + i * .2, 3, .5, ('brown_concrete', 'red_concrete', 'brown_terracotta')[i % 3], (.16, .1, .3), 10 * i) for i in range(3)]
    c.sign(1, 2, 1, ['雪茄 火柴', '戏票黄牛'], facing='south', wood='warped'); c.sign(2, 2, 1, ['今日新闻', '没有新闻'], facing='south', wood='warped'); idoor(c, 0, -1, 'east', 'warped', 2)
    c.set(-1, 1, -1, S('spruce_stairs', facing='east')); w.painting(-61, G + 3, -14, 'north', 'macondo:ice_factory_poster'); w.painting(-60, G + 3, -14, 'north', 'macondo:cinema_poster_b')
    w.sign(-59, G + 4, -14, ['雪茄在右边', '影子在左边'], facing='north', wood='warped')


# ------------------------------------------------------------------ family house round a patio
def patio(w):
    """A family house at noon: soup on the table, everybody gone to Petra Cotes' party except grandmother, who thinks they are still here."""
    c = lot(w, 4, -1, 24, 22, 's'); sch = 'cal_azul'; r = c.w.rng; pavement(c, 0, 1, 20, 1)
    A.earth(c, 1, -22, 10, -11, 0, .3); blot(c, 1, 0, -23, 12, 0, -11, ['coarse_dirt', 'packed_mud', 'brown_mushroom_block', 'grass_block', 'packed_mud'], 2.6)
    body(c, 0, -7, 20, 0, 4, sch, plinth=2, wear=.35); body(c, 13, -21, 20, -8, 4, sch, plinth=2, wear=.35, sides='new'); A.wall(c, 13, -21, 13, -8, 1, 6, 'cal', sch, .2, 'w', plinth=2)
    A.wall(c, 0, -7, 12, -7, 1, 6, 'cal', sch, .2, 'n', plinth=2)
    cream = ['smooth_sandstone', 'stripped_birch_wood', 'smooth_sandstone']; blue = ['light_blue_terracotta', 'clay', 'clay']
    room(c, 2, -7, 4, -2, 4, ['bone_block', 'stripped_pale_oak_wood'], 'warped_planks', 2, 'stripped_spruce_log', 'cocina', beam='spruce', axis='x', beams=[-4], skip='nsw')
    room(c, 2, -6, 4, -2, 4, 'stripped_pale_oak_wood', 'warped_planks', 2, 'stripped_spruce_log', 'cocina', beam='spruce', axis='x', beams=[-4], skip='ns', cen='greca')
    room(c, 6, -6, 11, -2, 4, 'smooth_sandstone', 'stripped_spruce_wood', 1, 'stripped_oak_log', 'sun', beam='spruce', beams=[7, 10], skip='n', cen='flor')
    room(c, 13, -6, 18, -2, 4, 'stripped_cherry_wood', 'mangrove_planks', 1, 'stripped_mangrove_log', 'tablas', beam='mangrove', beams=[14, 17], skip='n', cen='arco')
    room(c, 14, -13, 18, -9, 4, 'mushroom_stem', 'warped_planks', 1, 'stripped_spruce_log', 'blue', beam='spruce', axis='x', beams=[-12, -10], skip='w', cen='onda')
    room(c, 14, -19, 18, -15, 4, 'mushroom_stem', 'mud_bricks', 1, 'stripped_spruce_log', 'cocina', beam='spruce', axis='x', beams=[-17], skip='w', cen='verde')
    # openings
    A.zaguan(c.frame(2, 2, 0), 3, 3, sch); c.clear(2, 2, -1, 4, 4, -1); A._arch_top(c.frame(2, 4, -7), 3, 0, fam('quartz')); win(c, 's', 7, 0, 2, 3, sch, 'reja', 2, base='block')
    win(c, 's', 10, 0, 1, 2, sch, 'shutters', 3, flowers='poppy'); win(c, 's', 15, 0, 2, 3, sch, 'reja', 2, base='block')
    slot_win(c, 'e', -5, 20, 2, 2, sch); slot_win(c, 'e', -12, 20, 2, 2, sch); slot_win(c, 'e', -18, 20, 2, 2, sch); win(c, 'n', 17, -21, 1, 2, sch, 'shutters', 3)
    for x, z, f in ((8, -7, 'south'), (12, -4, 'east'), (13, -11, 'east'), (13, -17, 'east')): idoor(c, x, z, f, 'warped', open=(x, z) != (12, -4), hinge='right')
    A.window_shutters(A.face(c, 10, 3, -7, 'n'), 1, 2, sch, sill=None, hood=False)
    # corridor on two sides of the yard
    A.floor(c, 1, -10, 12, -8, 1, 'ladrillo'); A.floor(c, 10, -21, 12, -10, 1, 'ladrillo'); c.fill(1, 0, -10, 12, 0, -8, 'mud_bricks'); c.fill(10, 0, -21, 12, 0, -10, 'mud_bricks')
    for x in (1, 4, 7, 10): c.fill(x, 2, -10, x, 4, -10, 'spruce_fence')
    for z in (-13, -16, -19, -21): c.fill(10, 2, z, 10, 4, z, 'spruce_fence')
    c.fill(1, 5, -10, 10, 5, -10, S('stripped_spruce_log', axis='x')); c.fill(10, 5, -21, 10, 5, -10, S('stripped_spruce_log', axis='z'))
    for x in (2, 3, 8, 9): A.rail(c, x, -10, x, -10, 2, 'spruce', .9)
    for z in (-11, -12, -14, -17, -18, -20): A.rail(c, 10, z, 10, z, 2, 'spruce', .8)
    c.fill(5, 1, -11, 6, 1, -11, S('mud_brick_stairs', facing='south')); c.set(9, 1, -15, S('mud_brick_stairs', facing='east'))
    ro = A.roof(c, [(0, -11, 20, 1), (9, -22, 20, -11)], 6, 'teja', .5, gables='we', eave='cornice:quartz')
    [A.roof_gables(c, ro, s, x, a, b, 6, lambda c, *r_: A.wall(c, *r_, 'cal', A.scheme(sch).upper(), .2, s, plinth=0)) for s, x, a, b in (('w', 0, -9, 0), ('e', 20, -21, 0))]
    A.fence(c, [(0, -8), (0, -23), (12, -23)], 'tapia', 0, sch=sch)
    # passage
    pb.put(c, 2.3, 2, -4.6, 'bicycle', 90); c.set(4, 2, -4, 'potted_fern'); F.chair(c, 4, 2, -5, 'west', 'bentwood'); c.painting(4, 4, -3, 'west', 'macondo:saint_b'); F.birdcage(c, 3, 5, -5, 'hanging', 0, None, 2)
    F.hat_stand(c, 4, 2, -6, 'hat_vueltiao'); lantern(c, 3, 4, -3, 1); card(c, 1.04, 3.6, -3.4, ['去佩特拉家了', '汤在桌上', '别等我们'], -90, .4)
    # sala
    F.sofa(c, 6, 2, -3, 'east', 2, 'cyan', 'mangrove'); F.table_low(c, 8, 2, -4, 'south', 2, 'mangrove'); pa.put(c, 8.5, 2.58, -3.5, 'coffee_pot', 20)
    pa.put(c, 9.3, 2.58, -3.4, 'coffee_cup'); pa.put(c, 9.0, 2.58, -3.75, 'coffee_cup', 70); F.rocking_chair(c, 10, 2, -5, 'west', -15); F.clock(c, 11, 2, -2, 'west', 'case')
    c.painting(6, 4, -4, 'east', 'macondo:founders_portrait'); c.painting(6, 4, -6, 'south', 'macondo:ursula_portrait'); pic(c, 12, 4.4, -5.6, 'south_photo_2', 90, .56); pic(c, 12, 4.35, -2.4, 'south_photo_6', 90, .56)
    F.rug(c, 7, -5, 10, -3, 2, 'green'); F.chandelier(c, 8, 5, -4, 'brass', 0, 6); F.birdcage(c, 6, 5, -2, 'hanging', 0, None, 3); F.plant(c, 11, 2, -6, 'fern', 1.6)
    # bedroom of parents and small ones; two flags in the chest
    F.bed_brass(c, 15, 2, -6, 'south', 'white', 'light_blue'); F.crib(c, 18, 2, -6, 'south', 'yellow'); F.side_table(c, 14, 2, -6, 'south', 'mangrove', thing='oil_lamp')
    F.lamp(c, 14, 4, -6, 11); F.bed_child(c, 18, 2, -2, 'west', 'pink'); F.rug(c, 14, -4, 16, -3, 2, 'rose')
    pic(c, 19, 4.45, -2.4, 'south_photo_3', 90, .6); own(c, 13, 4.25, -2.1, 'south_pegs_lady', -90, .8, on='wall'); pa.put(c, 17.4, 2, -3.4, 'toy_monkey_drum', 150, .45); pa.put(c, 16.9, 2, -3.0, 'toy_ballerina', 200, .4)
    F.crucifix(c, 16, 4, -6, 'south'); pa.put(c, 13.5, 4.4, -1.04, 'cuckoo_clock', 180, on='wall')
    c.chest(13, 2, -5, 'east', [st('red_banner', 1, 3, '自由党旗'), st('blue_banner', 1, 5, '保守党旗'), st('feather', 1, 13, '试风向用')]); card(c, 13.5, 3.0, -4.5, ['两面旗', '先看风向'], 90, .3)
    [item(c, 15.2 + i * .5, 2.02, -1.7 - .3 * (i % 2), ('stick', 'apple', 'feather')[i], .4, 60 * i, True) for i in range(3)]; lantern(c, 16, 4, -3, 1)
    # dining room: seven bowls of soup
    F.table(c, 16, 2, -11, 'south', 3, 1, 'mangrove', 'cloth', 'white')
    for i, x in enumerate((15.5, 16.5, 17.5)):
        for z, a in ((-10.72, 180), (-10.28, 0)): pa.put(c, x, 3.05, z, 'plate_setting', a, .34)
    pa.put(c, 16.5, 3.05, -10.5, 'soup_tureen', 0, .38); c.emit(16.5, 3.6, -10.5, 'white_smoke', (.05, .05, .05), .005, 1, 18, 16)
    [F.chair(c, x, 2, z, f, 'cane', 'mangrove', yaw=y) for x, z, f, y in ((15, -12, 'south', 15), (17, -12, 'south', -30), (15, -10, 'north', 40), (17, -10, 'north', -10))]
    F.chair(c, 14, 2, -11, 'east', 'cane', 'mangrove')
    F.sideboard(c, 16, 2, -13, 'south', 'mangrove', 3); F.chandelier(c, 16, 5, -11, 'wheel', 0, 4); F.wall_plates(c, 16, 4, -9, 'north', 2)
    pa.put(c, 18.96, 4.2, -12.4, 'wall_clock', 90, on='wall', scale=.6); c.set(18, 2, -9, 'potted_fern')
    # kitchen
    F.stove(c, 16, 2, -19, 'south', 5); F.kitchen_table(c, 15, 2, -17, 'south', 2, 1); F.water_jars(c, 18, 2, -15, 'west')
    own(c, 16.2, 4.2, -14, 'south_shelf_store', 180, .95, on='wall'); own(c, 14, 4.35, -15.0, 'south_pegs_kitchen', -90, .8, on='wall'); F.sack(c, 14.5, 2, -14.6, 'maize', .9)
    F.prop(c, 17.4, 5.9, -16.4, 'banana_stem', 1.1, 0, True); lantern(c, 15, 5, -16); c.animal(17.3, 2, -16.2, 'chicken', -60)
    # corridor and yard
    F.rocking_chair(c, 8, 2, -9, 'north', 10); someone(c, 8.5, 2.55, -8.5, 'ursula_blind', 185, sit=True); F.birdcage(c, 6, 4, -9, 'hanging', 0, None, 4)
    F.birdcage(c, 11, 4, -14, 'hanging', 0, None, 5); [c.fill(x, 5, -9, x, 5, -8, S('stripped_spruce_log', axis='z')) for x in (3, 6)]; lantern(c, 3, 4, -9)
    c.fill(11, 5, -18, 12, 5, -18, S('stripped_spruce_log', axis='x')); c.fill(11, 5, -14, 12, 5, -14, S('stripped_spruce_log', axis='x')); lantern(c, 11, 4, -18)
    F.bench(c, 2, 2, -8, 'north', 2, 'settle', 'spruce'); A.well(c.frame(5, 0, -17)); flora.orange_tree(c, 3, 0, -20, .8)
    [(c.set(x, 0, z, 'grass_block'), flora.plant(c, x, 0, z, p)) for x, z, p in ((1, -12, 'rose_bush'), (2, -13, 'fern'), (8, -21, 'peony'), (7, -22, 'fern'), (1, -16, 'azure_bluet'), (8, -12, 'poppy'))]
    A.rope(c, (1.2, 3.2, -14.5), (9.8, 3.2, -14.5), .3, 'white_wool', .03)
    [out(c, 2.2 + i * 1.15, 1.75 + .1 * (i % 3), -14.5, ('white_wool', 'light_blue_wool', 'white_wool', 'yellow_wool', 'white_wool', 'pink_wool')[i], (.9, 1.1 - .1 * (i % 3), .04), 0, 0, .9) for i in range(6)]
    [c.animal(x, 1, z, 'chicken', a) for x, z, a in ((3.4, -15.6, 20), (7.2, -19.3, 140))]


# ------------------------------------------------------------------ Petra Cotes
def bedroom_petra(c, x0, x1, wet):
    """The archbishop's bedroom, six by seven: wet=False on a good day, wet=True four years, eleven months and two days later, the same furniture seen in the mirror of the party wall."""
    r = c.w.rng; b0 = x0 + 2
    room(c, x0, -8, x1, -2, 5, 'red_terracotta', 'stripped_dark_oak_wood', 1, None if wet else 'stripped_dark_oak_log', 'star', beam=None, cen=None if wet else 'oro', paper='flood' if wet else 'damask')
    if not wet:
        F.bed_canopy(c, b0, 2, -8, 'south', 'dark_oak', 'white', 'red', 'purple', 50); bd(c, b0 + 1, 5.5, -7, 'gold_block', (.3, .4, .3)); bd(c, b0 + 1, 5.86, -7, 'gold_block', (.1, .3, .1)); bd(c, b0 + 1, 5.95, -7, 'gold_block', (.24, .07, .07))
        [bd(c, b0 + .2 + i * .4, 2.72, -7.55 + .12 * (i % 2), k + '_wool', (.42, .2, .34), 8 * i) for i, k in enumerate(('yellow', 'red', 'pink', 'purple'))]
        own(c, x0 + .95, 4.3, -8, 'south_crystal_a', 0, on='wall'); own(c, x0, 4.25, -2.3, 'south_crystal_b', -90, .88, on='wall'); pic(c, x0 + 3, 6.94, -4.5, 'south_ceiling', 0, 6, 7, on='ceiling', vr=.8)
        F.curtains(c, x0 + 2, 2, -2, 'north', 4, 4, 'red', .4); F.chest_of_drawers(c, x0, 2, -2, 'east', 'dark_oak', 2, False, True); F.wardrobe(c, x1, 2, -8, 'west', 'dark_oak', ('red', 'yellow', 'pink'))
        F.chair(c, x0 + 2, 2, -4, 'east', 'arm', seat='purple'); F.chandelier(c, x0 + 3, 6, -4, 'crystal', 1, 8); F.rug(c, x0 + 1, -6, x1 - 1, -3, 2, 'persian'); own(c, x0 + 4.7, 2, -3.0, 'south_champagne', 30)
        own(c, x0 + 1.0, 2, -7.5 + 1.6, 'south_bones', 0); pb.put(c, x0 + .4, 3.05, -2.4, 'candelabra', 0, .3); F.lamp(c, x1, 4, -5, 11); F.lamp(c, x0, 4, -7, 10)
        pic(c, x0 + 3.2, 2.03, -4.4, 'south_petals', 20, 4, on='floor'); [item(c, x0 + a, 2.05, z, k, .46, 40 * a, True) for a, z, k in ((3.9, -5.4, 'leather_boots'), (2.3, -3.1, 'golden_carrot'), (4.6, -4.4, 'feather'))]
        F.wall_lamp(c, x0, 5, -6, 'east', 'sconce'); F.wall_lamp(c, x1, 5, -5, 'west', 'sconce'); card(c, x1 + .96, 5.97, -2.5, ['镜子', '看久了会下雨'], 90, .5, '#f0d890', 0, 0)
        return
    # after the rain
    for _ in range(9): x, z = int(r.integers(x0, x1 + 1)), int(r.integers(-8, -1)); c.set(x, 1, z, 'mossy_cobblestone' if r.random() < .5 else 'mud')
    for x, z in ((x0 + 3, -4), (x0 + 4, -4), (x0 + 4, -5), (x0 + 3, -5), (x0 + 2, -4), (x0 + 2, -5)): c.set(x, 1, z, 'water'); c.set(x, 0, z, 'mud')
    f = c.frame(b0, 2, -8); F._double(f, 'gray', 'brown'); p = 'pale_oak_log'                      # the bed: posts and a torn sky
    for e in (.06, 1.94):
        for g, h in ((.05, 3.1), (1.98, 2.3 if e > 1 else 3.1)): bd(c, b0 + e, 2, -8 + g, p, (.15, h, .15))
    bd(c, b0 + 1, 5.02, -7.95, p, (2.1, .1, .14)); bd(c, b0 + .1, 5.02, -7, p, (.14, .1, 2.0))
    [bd(c, b0 + .1 + (i % 2) * .05, 5.0 - h, -7.6 + i * .42, 'gray_wool' if i % 2 else 'purple_terracotta', (.05, h, .36)) for i, h in enumerate((1.6, .7, 1.1, .4))]
    bd(c, b0 + 1, 2, -7.95, 'pale_oak_planks', (2, 1.3, .1))
    # what is left of the curtains, and who is eating them
    for i, h in enumerate((3.2, 2.6, 1.4, .6)): bd(c, x0 + 3.3 + i * .32, 6.3 - h, -1.22 - .08 * (i % 2), 'red_terracotta' if i % 2 else 'red_wool', (.3, h, .1))
    bd(c, x0 + 3.2, 6.28, -1.2, 'dark_oak_planks', (3.6, .12, .12)); own(c, x0 + 3.6, 2, -3.5 + .35, 'south_mule', 0); c.set(x0 + 2, 5, -4, 'light[level=7]'); c.set(x0 + 1, 5, -7, 'light[level=6]')
    # dresser, wardrobe, mirrors, chandelier: where they stand next door, the other way round
    F.chest_of_drawers(c, x1, 2, -3, 'west', 'pale_oak', 2, False, False); own(c, x1 + 1, 4.25, -2.2, 'south_crystal_d', 90, .88, on='wall'); own(c, x1 - .05, 3.9, -8, 'south_crystal_c', 0, on='wall'); c.set(x1, 3, -3, 'potted_fern'); bd(c, x1 + .1, 2.55, -1.6, 'pale_oak_planks', (.5, .3, .8), 14)
    F.wardrobe(c, x0, 2, -7, 'east', 'pale_oak', ()); c.set(x0 + 2, 6, -4, S('iron_chain', axis='y'))
    [bd(c, x0 + 2.5 + .42 * math.cos(a), 5.5 + .16 * math.cos(a), -3.5 + .42 * math.sin(a), 'waxed_oxidized_copper', (.32, .07, .12), -math.degrees(a) + 90) for a in np.arange(8) * .785]; [bd(c, x0 + 2.5 + .42 * math.cos(a), 5.56 + .16 * math.cos(a), -3.5 + .42 * math.sin(a), 'stripped_birch_wood', (.07, .13, .07)) for a in np.arange(5) * 1.57 + .39]
    for i, (x, yw, pt) in enumerate(((x0 + 2.4, 0, 14), (x0 + 4.4, 0, 24))): c.prop(x, 4.55, -7.72 + .1 * i, 'south_wp_damask_12', (1, 1, 1), yw, -pt, '{view_range:.6f}')          # wallpaper letting go
    for x, z, k in ((x0 + 5, -6, 'brown_mushroom'), (x0 + 1, -3, 'fern'), (x0 + 1, -2, 'moss_carpet'), (x0 + 5, -5, 'moss_carpet'), (x0 + 4, -7, 'red_mushroom'), (x0 + 1, -5, 'moss_carpet')):
        if c.is_air(x, 2, z) and c.name(x, 1, z) != 'water': c.set(x, 1, z, 'mud' if k == 'fern' else 'mossy_cobblestone'); c.set(x, 2, z, k)
    c.fill(x0 + 1, 7, -5, x0 + 2, 7, -4, 'air'); [c.set(x, 6, z, S('vine', up=False, **{q: True})) for x, z, q in ((x1, -5, 'east'), (x1, -7, 'east'), (x0, -4, 'west'))]
    [c.set(x, 5, z, S('vine', **{q: True})) for x, z, q in ((x1, -7, 'east'),)]
    c.set(x1, 6, -2, 'cobweb'); c.set(x0, 6, -8, 'cobweb')
    [item(c, x0 + a, 2.04, z, k, .5, 50 * a, True) for a, z, k in ((1.3, -2.3, 'bone'), (4.6, -6.2, 'bone'), (5.2, -4.6, 'leather_boots'), (1.7, -5.8, 'red_dye'))]
    brolly(c, x0 + 5.2, 5.2, -4.8, 'plum', 30, .5, 176)
    [pb.put(c, x0 + a, y, z, 'fish_tropical' + k, 40 * a) for a, y, z, k in ((1.2, 3.7, -5.2, ''), (4.6, 4.5, -6.4, '_blue'), (2.2, 4.8, -2.6, '_red'), (4.9, 3.3, -2.4, ''), (3.0, 3.5, -5.9, '_red'))]
    card(c, x0 + 1.4, 3.8, -1.03, ['水位', '第四年'], 180, .4, '#d8d8b0', 0, 0)


def petra(w):
    c = lot(w, -61, 31, -29, 74, 'n'); sch = 'fiesta'; r = c.w.rng; pavement(c, 0, 1, 32, 1)
    # ground of the yard first
    blot(c, 0, 0, -43, 32, 0, -10, ['coarse_dirt', 'packed_mud', 'packed_mud', 'brown_mushroom_block', 'packed_mud', 'coarse_dirt'], 4.2)
    blot(c, 8, 0, -27, 19, 0, -14, ['mud', 'rooted_dirt', 'coarse_dirt', 'packed_mud', 'packed_mud', 'packed_mud', 'granite'], 2.6)
    body(c, 0, -10, 32, 0, 5, sch, wear=.3, plinth=2, pilasters=(5, 16, 24)); A.wall(c, 24, -10, 32, -10, 1, 7, 'cal', 'barro', .75, 'n')
    A.wall(c, 32, -10, 32, 0, 1, 7, 'cal', sch, .85, 'e'); A.wall(c, 25, 0, 32, 0, 1, 7, 'cal', sch, .85, 's', plinth=2)
    # three rooms, a carriage way
    room(c, 1, -10, 4, 0, 5, 'stripped_cherry_wood', 'mangrove_planks', 2, 'stripped_mangrove_log', 'cocina', beam='dark_oak', axis='x', beams=[-8, -5, -2], skip='nsw', cen='flor')
    A.zaguan(c.frame(1, 2, 0), 4, 4, sch, step=False); A._arch_top(c.frame(1, 5, -10), 4, 0, fam('sandstone')); c.fill(1, 1, 1, 4, 1, 1, S('mud_brick_stairs', facing='north'))
    c.fill(1, 1, -11, 4, 1, -11, S('mud_brick_stairs', facing='south'))
    room(c, 7, -8, 14, -2, 5, 'yellow_terracotta', 'stripped_mangrove_wood', 1, 'stripped_mangrove_log', 'sun', beam='dark_oak', beams=[8, 13], cen='flor', paper='yellow')
    bedroom_petra(c, 17, 22, False); bedroom_petra(c, 25, 30, True)
    door(c, 's', 10, 0, 2, 3, sch, hood='stairs', open=True); win(c, 's', 7, 0, 2, 3, sch, 'reja', 2, base='block'); win(c, 's', 13, 0, 2, 3, sch, 'reja', 2, base='block')
    win(c, 's', 18, 0, 3, 3, sch, 'arch', 3, grille=True); win(c, 's', 28, 0, 2, 3, sch, 'arch', 3, grille=True)
    door(c, 'n', 10, -10, 2, 3, sch, hood='stairs', open=True); door(c, 'n', 21, -10, 1, 3, sch, top='lattice', hood='slab', open=True)
    door(c, 'n', 26, -10, 1, 3, sch, top='lattice', hood='slab', open=True, wood='spruce')
    c.clear(15, 2, -5, 16, 4, -5); idoor(c, 15, -5, 'east', 'dark_oak', open=True, hinge='right'); c.set(16, 4, -5, 'stripped_mangrove_wood'); c.clear(23, 2, -6, 24, 4, -6)
    c.clear(23, 2, -4, 24, 4, -2); c.fill(23, 1, -4, 24, 1, -2, 'polished_blackstone'); c.fill(23, 2, -4, 24, 4, -2, 'barrier'); pic(c, 23.0, 3.5, -2.5, 'south_sheen', 90, 3); pic(c, 25.0, 3.5, -2.5, 'south_sheen', -90, 3)                         # the great mirror of the party wall: it shows the same room, later
    own(c, 23.0, 3.62, -2.5, 'south_crystal_open', 90, on='wall'); own(c, 25.0, 3.62, -2.5, 'south_crystal_open', -90, on='wall')
    c.set(23, 4, -6, 'stripped_dark_oak_wood'); c.set(24, 4, -6, 'mossy_cobblestone'); c.set(24, 1, -6, 'mud'); idoor(c, 23, -6, 'east', 'dark_oak', open=True)
    c.sign(9, 4, 1, ['佩特拉·科特斯', '进门请脚下留神', '有兔子'], facing='south', wood='cherry'); c.painting(5, 3, 1, 'south', 'macondo:cotes_raffle') if c.is_air(5, 3, 1) else None
    ro = tiled(c, 0, -10, 24, 0, 7, 'teja', sch, over=(1, 0)); r2 = A.roof(c, [(25, -10, 33, 1)], 7, 'teja_vieja', .5, gables='we', eave='pale_oak', ridge='mossy')
    A.roof_gables(c, r2, 'e', 32, -10, 0, 7, 'mud_bricks')
    for x, z in ((27, -4), (28, -4), (27, -5), (28, -5), (31, -8), (30, -2)): y = r2.at(x, z); c.set(x, y, z, 'air')
    petra_salon(c, r); petra_yard(c, r)


def crates(c, cells, yaw=0, k=1.):
    """Champagne cases, one on another: (x, z, how many); an invisible wall keeps people off them."""
    for i, (x, z, n) in enumerate(cells):
        for j in range(n): own(c, x + .5 + .04 * ((i + j) % 3 - 1), 2 + j * .5, z + .5, 'south_crate' if j == n - 1 else 'south_crate_shut', yaw + ((i * 7 + j * 5) % 9 - 4) * 1.4, k)
        c.fill(x, 2, z, x, 1 + math.ceil((n * .5 + .3)), z, 'barrier')


def petra_salon(c, r):
    """The salon on the fourth day of a party: a tower of glasses, banknotes tried on the wall, two champions asleep on the sofa."""
    F.sofa(c, 7, 2, -5, 'east', 3, 'red', 'mangrove'); someone(c, 7.55, 2.5, -4.6, 'townsman_a', -90, sit=True, hat=False, pitch=38); someone(c, 7.55, 2.5, -5.5, 'townswoman_b', -80, sit=True, hat=False, pitch=30)
    F.table_round(c, 10, 2, -5, 'mangrove', 'yellow', 20); own(c, 10.5, 2.96, -4.5, 'south_coupes', 0); c.set(10, 4, -5, 'light[level=11]')
    F.sideboard(c, 9, 2, -8, 'south', 'mangrove', 3); F.piano(c, 13, 2, -8, 'south', 'mangrove'); F.chandelier(c, 11, 6, -5, 'brass', 1, 8); F.rug(c, 9, -6, 12, -4, 2, 'persian'); pa.put(c, 13.9, 3.45, -7.5, 'gramophone', 20, .4)
    F.curtains(c, 8, 2, -2, 'north', 2, 4, 'red', .3); F.curtains(c, 13, 2, -2, 'north', 2, 4, 'red', .3)
    crates(c, ((14, -4, 3), (14, -3, 2)), 90); own(c, 12.7, 2, -3.0, 'south_crate', 25); F.chair(c, 12, 2, -7, 'east', 'velvet', 'mangrove', 'yellow', -30)
    c.painting(7, 4, -7, 'east', 'macondo:carnival_queen')
    c.sound_spot(12, 4, -14, 'event.accordion', 640, 26, 1.0)
    c.painting(14, 3, -7, 'west', 'macondo:peso_wall'); c.painting(14, 5, -3, 'west', 'macondo:cotes_raffle'); card(c, 14.94, 5.35, -6.6, ['试贴两方', '贴满一屋', '要多少箱？'], 90, .4); pb.put(c, 14.5, 2, -6.4, 'money_bundle', 40, .5)
    F.chair(c, 10, 2, -3, 'north', 'velvet', 'mangrove', 'yellow', 25); F.plant(c, 7, 2, -7, 'fern', 1.7); own(c, 9.6, 2, -2.9, 'south_bones', 40)
    A.pennants(c, (7.2, 6.6, -2.4), (14.6, 6.6, -7.6), sag=.7, step=.9); pic(c, 10.2, 2.03, -5.2, 'south_confetti', 0, 4.4, on='floor'); pic(c, 12.8, 2.02, -4.0, 'south_confetti', 130, 4, on='floor')
    [bd(c, 8.6 + .5 * i, 2 + .06, -3.4 + .4 * (i % 2), 'green_terracotta', (.13, .42, .13), 60 * i, 88) for i in range(3)]; item(c, 11.6, 2.04, -5.6, 'leather_boots', .5, 60, True)
    # carriage way: hats and coats of the guests, cases just delivered, a wheel, the first rabbits
    own(c, 5, 4.3, -4.5, 'south_pegs_guests', 90, on='wall'); own(c, 5, 4.3, -7.4, 'south_pegs_shop', 90, on='wall'); lantern(c, 2, 6, -4, 0); lantern(c, 3, 5, -9, 1); crates(c, ((1, -6, 3), (1, -7, 2), (1, -5, 1)), 90)
    c.set(1, 2, -9, 'barrel[facing=up]'); bd(c, 1.5, 3.0, -8.5, 'brown_wool', (.7, .16, .5), 80); bd(c, 1.5, 3.16, -8.5, 'stripped_dark_oak_wood', (.5, .2, .34), 80); c.set(1, 2, -3, 'hay_block'); c.set(4, 2, -9, 'water_cauldron[level=2]'); card(c, 4.94, 5.45, -2.6, ['马走中间', '人贴墙', '兔子随意'], 90, .5)
    own(c, 2.9, 2, -6.2, 'south_rabbits_c', 0, .8); pic(c, 2.6, 2, -3.4, 'south_confetti', 50, 3.4, on='floor'); F.field_tools(c, 4, 2, -7, 'west', 1); c.painting(1, 4, -3, 'east', 'macondo:cotes_raffle')


def petra_yard(c, r):
    """The yard on a Tuesday: eating contest, raffle, rabbits as a pavement, triplets everywhere."""
    # porch along the back of the house
    A.floor(c, 6, -13, 24, -11, 1, 'ladrillo'); c.fill(6, 0, -13, 24, 0, -11, 'mud_bricks'); c.fill(6, 6, -13, 24, 6, -13, S('stripped_mangrove_log', axis='x'))
    for x in (6, 9, 12, 15, 18, 21, 24): c.fill(x, 2, -13, x, 5, -13, 'mangrove_fence')
    for x in (7, 8, 13, 14, 16, 17, 19, 20, 22, 23): A.rail(c, x, -13, x, -13, 2, 'mangrove', .55)
    c.fill(10, 1, -14, 11, 1, -14, S('mud_brick_stairs', facing='south')); A.roof(c, [(5, -14, 25, -11)], 7, 'teja', .25, lean='s', ridge=None)
    for x in (7, 16, 22): c.fill(x, 6, -12, x, 6, -11, S('stripped_mangrove_log', axis='z')); lantern(c, x, 5, -12)
    F.birdcage(c, 13, 5, -12, 'hanging', 0, None, 2); F.birdcage(c, 19, 5, -12, 'hanging', 0, None, 3); c.fill(13, 6, -12, 13, 6, -11, S('stripped_mangrove_log', axis='z'))
    c.fill(19, 6, -12, 19, 6, -11, S('stripped_mangrove_log', axis='z')); F.bench(c, 17, 2, -11, 'north', 3, 'waiting')
    # walls round the yard
    A.fence(c, [(0, -11), (0, -43), (32, -43), (32, -11)], 'tapia', 0, sch='fiesta', gaps=[(0, -36), (0, -37)]); 
    # contest table
    F.table(c, 14, 1, -19, 'south', 7, 2, 'spruce', 'trestle')
    for x, z, n, a, s in ((11.7, -18.6, 'south_turkey', 0, 1.1), (13.2, -17.6, 'south_eggs', 0, 1.1), (15.6, -18.5, 'south_eggs', 60, 1.1), (17.0, -17.7, 'south_turkey', 160, 1.1), (14.4, -18.5, 'south_bones', 30, 1), (15.7, -17.4, 'south_bones', 90, 1), (12.1, -17.5, 'south_bones', 200, 1)):
        own(c, x, 2.05, z, n, a, s, vr=1)
    pa.put(c, 14.4, 2.05, -17.5, 'coffee_pot', 20, .5); pa.put(c, 16.4, 2.05, -18.6, 'bread_basket', 80)
    [F._glass_bottle(c, 10.7 + i * .2, 2.05, -17.6 - .3 * (i % 2), 'orange', 1.1) for i in range(5)]
    someone(c, 12.4, 1.5, -19.7, 'aureliano_segundo', 5, sit=True); someone(c, 16.2, 1.6, -19.7, 'fat_matron', -5, sit=True, hat=False, hand=False, scale=1.45)
    F.chair(c, 12, 1, -20, 'south', 'cane', 'spruce'); c.fill(15, 1, -20, 16, 1, -20, S('spruce_slab')); c.fill(15, 1, -21, 16, 1, -21, 'spruce_planks')
    F.crates(c, 18, 1, -21, 2, 2, 2, 'orange'); F.crates(c, 9, 1, -20, 1, 2, 1, 'orange')
    pic(c, 14.9, 4.2, -20.45, 'south_banner', 0, 4.6, sky=True, vr=1.4); c.text(14.9, 3.3, -20.44, ['第三天   橙子 50   咖啡 8 升   生蛋 30'], .8, 0, color='#2a1c10', background=PAPER, extra='{view_range:1f}'); pic(c, 14.4, 1, -16.4, 'south_confetti', 0, 7, 5, on='floor', sky=True); own(c, 13.9, 2.05, -17.9, 'south_coupes', 0, .8, vr=1)
    c.fill(12, 1, -21, 12, 4, -21, 'spruce_fence'); c.fill(17, 1, -21, 17, 4, -21, 'spruce_fence')
    for who, x, z, a in (('petra_cotes', 10.2, -16.0, 150), ('child_boy', 15.6, -15.8, 175), ('townsman_b', 13.4, -15.4, 185), ('townswoman_b', 17.4, -15.6, 160), ('nun', 18.6, -16.4, 120), ('officer', 11.6, -15.2, 200)): someone(c, x, 1, z, who, a)
    for who, x, z, a in (('townswoman_a', 11.7, -24.6, -60), ('townsman_a', 12.45, -24.15, 120), ('child_girl', 8.2, -23.2, -140), ('gypsy_woman', 14.6, -25.6, 40), ('worker', 15.3, -25.0, 220)): someone(c, x, 1, z, who, a, hand=False)        # two couples dance, one child would like to
    # raffle
    F.table(c, 21, 1, -17, 'south', 2, 1, 'mangrove', 'cloth', 'yellow'); own(c, 20.8, 2.05, -16.5, 'south_raffle', 10); pb.put(c, 21.7, 2.05, -16.4, 'lottery_tickets', 0, .3); pic(c, 12.8, 1, -25, 'south_confetti', 70, 6, on='floor', sky=True)
    someone(c, 21.4, 1, -17.7, 'child_girl', 0); c.set(21, 1, -18, 'air')
    c.sign(23, 1, -16, ['神意彩票', '猪 二十分', '小牛 三十二分', '鸡六只 十二分'], rot=0, wood='cherry')
    # musicians by the tree
    flora.mango(c, 13, 0, -31, .85); someone(c, 9.4, 1.5, -26.4, 'gypsy_man', -25, sit=True, hand='accordion'); F.chair(c, 9, 1, -27, 'south', 'stool', 'spruce')
    c.set(11, 1, -27, 'barrel[facing=up]'); own(c, 12.8, 1, -26.5, 'south_champagne', 0, 1.2); F.crates(c, 7, 1, -28, 2, 1, 2, 'mango', 0)
    c.sign(7, 1, -25, ['炸药', '赶秃鹫用', '请勿坐'], rot=2, wood='spruce'); c.set(6, 1, -26, 'tnt'); c.set(6, 1, -27, 'tnt')
    for x, z, a in ((8.5, -43 + .5, 0), (17.5, -42.5, 20), (.5, -33.5, -90), (.5, -39.4, -70)): t = c.top(math.floor(x), math.floor(z)); own(c, x, t + (.5 if c.name(math.floor(x), t, math.floor(z)).endswith(('slab', 'stairs')) else 1), z, 'south_vulture', a, vr=1.5)
    A.pennants(c, (6.5, 6.6, -14.0), (13.5, 7.6, -29.5), sag=1.0, step=1.5); A.pennants(c, (24.5, 6.6, -14.0), (13.5, 7.6, -29.5), sag=1.2, step=1.7)
    F.dovecote(c, 21, 1, -30, 'spruce', 5)
    # the rabbit pavement
    for i, (x, z, a) in enumerate([(x + r.uniform(-.4, .4), z + r.uniform(-.4, .4), 90 * int(r.integers(4))) for x in (22.4, 25.1, 27.8, 30.3) for z in (-20.2, -22.9, -25.6, -28.3)]):
        own(c, x, 1, z, 'south_rabbits_' + 'aabac'[i % 5], a, vr=1.6)
    for x, z in ((20.5, -23), (19.4, -26), (24, -14.8), (28, -16.4), (30.4, -18), (18.6, -22.6), (28.2, -14.4), (31, -15.2)): own(c, x, 1, z, 'south_rabbits_c', 90 * int(r.integers(4)), vr=1.6)
    for i, (x, z) in enumerate(((22.6, -31.4), (25.4, -32.6), (28.2, -32.2), (30.6, -31.2), (19.6, -33.6), (22.8, -34.4), (17.6, -35.0), (8.8, -33.6), (18.8, -30.6), (30.9, -34.4))): own(c, x, 1, z, 'south_rabbits_' + 'abc'[i % 3], 90 * int(r.integers(4)), vr=1.6)
    [c.animal(x, 1, z, 'rabbit', float(r.uniform(-180, 180)), '{RabbitType:%d,Silent:1b}' % k) for x, z, k in ((22, -21.5, 1), (26, -24, 1), (29, -27, 3), (24, -26, 1), (27.5, -21, 5), (19, -24.4, 1))]
    c.fill(25, 1, -30, 28, 1, -30, 'spruce_slab')
    [item(c, 25.2 + .42 * i, 1.52, -29.5 + .12 * (i % 3), ('carrot', 'dandelion', 'carrot', 'beetroot')[i % 4], .4, 50 * i, True) for i in range(9)]
    F.chicken_coop(c, 28, 1, -41, 'south', 'oak', 0); F.chicken_coop(c, 24, 1, -41, 'south', 'spruce', 0)
    [c.set(x, 1, z, 'hay_block' if k else 'composter[level=3]') for x, z, k in ((30, -37, 1), (31, -37, 1), (31, -36, 0), (22, -39, 1))]
    [item(c, 30.3 + .25 * i, 2.02, -36.6 + .2 * (i % 2), ('egg', 'brown_egg', 'blue_egg')[i % 3], .3, 50 * i, True) for i in range(5)]
    [c.animal(x, 1, z, 'chicken', float(r.uniform(-180, 180)), '{variant:"minecraft:%s",Silent:1b}' % v) for x, z, v in ((26, -37, 'warm'), (28.4, -36, 'temperate'), (23.2, -36.5, 'warm'), (29.6, -34.4, 'cold'), (21.6, -34, 'temperate'), (18.4, -28.8, 'warm'), (6.4, -17, 'warm'))]
    # stable with the mares and their triplets
    c.fill(8, 0, -42, 19, 0, -37, 'coarse_dirt'); c.mix(8, 1, -42, 19, 1, -42, {'air': 3, 'hay_block': 2})
    [c.fill(x, 1, z, x, 4, z, 'stripped_spruce_log') for x in (7, 11, 15, 19) for z in (-37, -42)]; c.fill(7, 5, -37, 19, 5, -37, S('stripped_spruce_log', axis='x'))
    c.fill(7, 1, -42, 19, 3, -42, 'spruce_planks'); A.roof(c, [(6, -43, 20, -36)], 6, 'palma_gris', .5, gables='we')
    for i, x in enumerate((8, 12, 16)): c.set(x, 1, -41, 'hay_block'); c.set(x + 1, 1, -41, S('spruce_stairs', facing='north', half='top'))
    for x in (11, 15): c.fill(x, 1, -41, x, 2, -38, 'spruce_fence')
    for i, x0 in enumerate((9.5, 13.5)):
        c.animal(x0, 1, -39.4, 'horse', 20 - 40 * i, '{Variant:%d,Silent:1b}' % (2, 513)[i])
        [c.animal(x0 + dx, 1, -36.4 + dz, 'horse', a, '{Variant:%d,Age:-24000,Silent:1b}' % (2, 513)[i]) for dx, dz, a in ((-.9, 0, 40), (.5, .7, -30), (1.4, -.5, 10))]
    c.set(17, 1, -39, 'water_cauldron[level=3]'); F.field_tools(c, 18, 1, -41, 'south', 2); [lantern(c, x, 4, -37) for x in (9, 17)]
    petra_kitchen(c, r)


def petra_kitchen(c, r):
    """Kitchen wing on the lane side: a turkey every two hours; behind it the champagne store."""
    body(c, 0, -31, 6, -15, 4, 'fiesta', plinth=1, wear=.45)
    room(c, 1, -21, 5, -16, 4, ['calcite', 'mushroom_stem', 'white_terracotta'], 'bricks', 1, 'stripped_spruce_log', 'cocina', beam='spruce', axis='x', beams=[-18], skip='wsne')
    room(c, 1, -29, 5, -24, 4, ['mud_bricks', 'packed_mud', 'mud_bricks'], None, 1, 'stripped_spruce_log', 'tierra', beam='spruce', axis='x', beams=[-26], skip='wne')
    c.fill(1, 2, -30, 5, 5, -30, 'packed_mud'); c.fill(1, 2, -23, 5, 5, -22, 'mud_bricks'); door(c, 'e', -19, 6, 1, 3, 'fiesta', top='lattice', hood='slab', open=True, depth=0)
    door(c, 'e', -27, 6, 1, 3, 'fiesta', top='lattice', hood='slab', open=True, depth=0); win(c, 'e', -17, 6, 1, 2, 'fiesta', 'shutters', 3, 0)
    c.fill(7, 1, -19, 7, 1, -19, S('mud_brick_stairs', facing='west')); c.set(7, 1, -27, S('mud_brick_stairs', facing='west'))
    win(c, 'e', -25, 6, 1, 2, 'fiesta', 'shutters', 3, 0, open='half')
    A.roof(c, [(0, -32, 7, -14)], 6, 'zinc_rojo', .5, gables='', eave='spruce', ridge=None)
    F.stove(c, 3, 2, -21, 'south', 5); F.kitchen_table(c, 3, 2, -18, 'south', 2, 1); own(c, 3.9, 3.05, -17.5, 'south_turkey', 0, .9); F.water_jars(c, 1, 2, -16, 'east')
    F.sack(c, 5.4, 2, -15.6, 'maize', .8); own(c, 1, 4.3, -17.6, 'south_shelf_store', -90, on='wall'); own(c, 3.4, 4.35, -15, 'south_pegs_kitchen', 180, .9, on='wall'); own(c, 4.4, 5.9, -18.8, 'south_herbs', 90, .7, on='ceiling'); lantern(c, 4, 4, -17, 1); pic(c, 3, 2, -17.4, 'south_feathers', 0, 3.4, on='floor')
    F.prop(c, 1.6, 5.9, -19.4, 'fish_string', .8, 90, True); c.set(5, 2, -20, 'air')
    crates(c, ((1, -29, 6), (2, -29, 7), (3, -29, 5), (4, -29, 6), (5, -29, 4), (1, -24, 5), (2, -24, 6), (3, -24, 3))); crates(c, ((1, -28, 4), (1, -27, 5), (1, -26, 2)), 90); c.set(5, 2, -24, 'water_cauldron[level=3]'); lantern(c, 3, 4, -27, 1)
    own(c, 3.2, 2, -26.6, 'south_crate', 30, .9); own(c, 4.2, 2, -25.4, 'south_champagne', 0, 1.1); pic(c, 3.4, 2, -26.4, 'south_straw', 0, 3.6, on='floor'); F.field_tools(c, 5, 2, -28, 'west', 1)
    card(c, 5.96, 3.6, -25.4, ['香槟 八百箱', '水 一缸', '（够用）'], 90, .4)


# ------------------------------------------------------------------ tavern and cockpit
def tavern(w):
    """Tavern with a billiard table."""
    c = lot(w, -24, 31, -11, 44, 'n'); sch = 'almagre'; r = c.w.rng; pavement(c, 0, 1, 13, 1, 'cemento')
    body(c, 0, -13, 13, 0, 4, sch, plinth=2, wear=.4)
    room(c, 2, -11, 11, -2, 4, 'orange_terracotta', 'dark_oak_planks', 2, 'stripped_dark_oak_log', 'tablas_z', beam='dark_oak', beams=[4, 7, 10], cen='rombo')
    door(c, 's', 6, 0, 2, 3, sch, hood='slab', open=True); win(c, 's', 2, 0, 2, 3, sch, 'reja', 2, base='block'); win(c, 's', 10, 0, 2, 3, sch, 'reja', 2, base='block')
    door(c, 'n', 3, -13, 2, 3, sch, top='lattice', hood='slab', open=True); win(c, 'e', -6, 13, 2, 2, sch, 'shutters', 3); win(c, 'e', -10, 13, 2, 2, sch, 'shutters', 3, open='half')
    tiled(c, 0, -13, 13, 0, 6, 'teja_vieja', sch); c.fill(3, 1, -14, 4, 1, -14, S('stone_brick_stairs', facing='south'))
    c.sign(5, 4, 1, ['斗鸡酒馆', '烧酒 台球', '（先付后喝）'], facing='south', wood='dark_oak', color='white')
    F.bar_back(c, 11, 2, -5, 'west', 5, 'dark_oak', '甘蔗酒 · 不赊'); F.bar_counter(c, 9, 2, -5, 'west', 5, 'dark_oak'); someone(c, 10.5, 2, -4.4, 'townsman_b', 90, hat=False)
    F.billiard_table(c, 4, 2, -6, 'south'); c.clear(3, 4, -6, 6, 4, -5); F.cue_rack(c, 2, 2, -8, 'east'); lantern(c, 4, 5, -5, 0); lantern(c, 6, 5, -6, 0)
    c.text(2.03, 3.65, -4.0, ['告示', '输球的付酒钱', '赢球的别出声'], .55, -90, color='#2a1c10', background=PAPER, extra='{view_range:.6f}')
    cafe(c, 3, -10, 2, 'dark_oak', ((-1, 0, 'east'), (1, 0, 'west')), 'hide'); bottle_(c, 3.3, 2.94, -9.6, 'orange'); bottle_(c, 3.7, 2.94, -9.4, 'white', .8)
    cafe(c, 9, -10, 2, 'dark_oak', ((-1, 0, 'east'), (1, 0, 'west'), (0, 1, 'north')), 'hide'); pb.put(c, 9.5, 2.94, -9.5, 'dominoes', 0, .27)
    cafe(c, 3, -3, 2, 'dark_oak', ((-1, 0, 'east'), (1, 0, 'west')), 'hide'); bottle_(c, 3.4, 2.94, -2.6, 'green')
    someone(c, 7.0, 2, -5.0, 'worker', 60, hat=False, hand='{id:"minecraft:stick",count:1}')
    F.barrels(c, 6, 2, -11, 'south', 3, 2); F.prop(c, 8, 5.9, -7.6, 'fish_string', .9, 0, True); c.painting(8, 4, -2, 'north', 'macondo:wanted_liberals')
    c.painting(10, 4, -11, 'south', 'minecraft:prairie_ride'); F.wall_lamp(c, 11, 4, -9, 'west', 'lantern'); F.wall_lamp(c, 2, 4, -10, 'east', 'lantern'); glow(c, 2, -11, 11, -2, 4, 7, 5)
    F.shelf(c, 5, 4, -2, 'north', (F.bottle(0x8a4a18), 'rabbit_foot', F.bottle(0xE8D8A0)), 'dark_oak'); own(c, 7.4, 5.85, -3.4, 'south_star', 0, 1, on='ceiling'); own(c, 1.2, 4.9, 1.0, 'south_sign_cock', 0, on='wall', vr=1.4)
    someone(c, 8.55, 2.5, -9.5, 'gypsy_man', -90, sit=True, hand=False); someone(c, 10.5, 2.5, -9.5, 'arab_merchant', 90, sit=True, hat=True); someone(c, 2.6, 2.5, -2.5, 'townsman_a', -90, sit=True, pitch=45); own(c, 2, 4.45, -5.9, 'south_pegs_guests', -90, .9, on='wall') if c.is_air(2, 4, -6) else None
    pic(c, 6.6, 2, -8, 'south_feathers', 0, 4, on='floor'); pic(c, 4.4, 4.75, -11, 'south_photo_6', 0, .55); pic(c, 9.6, 4.75, -11, 'south_photo_1', 0, .55); pb.put(c, 9.7, 5.45, -10.96, 'sabre', 0, .5)


def cockpit(w):
    """Round cockpit under a palm roof, a small tribune, scales, bets on a slate. An owner sits outside with his bird."""
    c = w.frame(-16, G, 58); r = w.rng; R = lambda x, z: np.hypot(x, z)
    c.shape(-9, 0, -9, 9, 0, 9, lambda x, y, z: R(x, z) < 9.2, {'packed_mud': 4, 'brown_mushroom_block': 3, 'coarse_dirt': 1})
    blot(c, -4, 0, -4, 4, 0, 4, ['coarse_dirt', 'packed_mud', 'packed_mud', 'stripped_jungle_wood', 'packed_mud', 'smooth_red_sandstone'], 2.2)
    gate = lambda x, z: (np.abs(x) < 1.2) & (z < 0) | (np.abs(x) < .7) & (z > 0)
    c.shape(-5, 1, -5, 5, 1, 5, lambda x, y, z: (R(x, z) >= 3.6) & (R(x, z) < 4.55) & ~gate(x, z), 'dark_oak_fence')
    c.shape(-8, 1, -8, 8, 1, 8, lambda x, y, z: (R(x, z) >= 5.6) & (R(x, z) < 8.0) & ~((np.abs(x) < 1.6) & (z < 0)) & ~((np.abs(z) < 1.2) & (x > 0)), 'spruce_planks')
    for x in range(-8, 9):
        for z in range(-8, 9):
            d = math.hypot(x, z)
            if c.name(x, 1, z) == 'spruce_planks':
                f = ('west' if x < 0 else 'east') if abs(x) > abs(z) else ('north' if z < 0 else 'south'); c.set(x, 1 if d < 6.7 else 2, z, S('spruce_stairs', facing=f))
    for k in range(8):
        a = (k + .5) * math.pi / 4; x, z = round(8.4 * math.cos(a)), round(8.4 * math.sin(a)); c.fill(x, 1, z, x, 6, z, 'stripped_spruce_log'); c.set(x, 0, z, 'cobblestone')
    A.roof(c, [(-9, -5, 9, 5), (-5, -9, 5, 9), (-8, -7, 8, 7), (-7, -8, 7, 8)], 7, 'palma', 1); top = c.top(0, 0)
    for a, b in (((-8, 6, -3), (8, 6, -3)), ((-8, 6, 3), (8, 6, 3))): c.line(a, b, S('stripped_spruce_log', axis='x'))
    for z in (-3, 3): c.fill(0, 6, min(z, 0), 0, 6, max(z, 0), S('stripped_spruce_log', axis='z'))
    lantern(c, 0, 4, 0, 1); [lantern(c, x, 5, z) for x, z in ((-5, -3), (5, 3), (5, -3), (-5, 3))]; glow(c, -6, -6, 6, 6, 5, 6, 5)
    pb.put(c, .1, 1, .9, 'rooster_fighting', 170, .56); pb.put(c, .4, 1, -.7, 'rooster_fighting', -10, .56); pic(c, .3, 1, .1, 'south_feathers', 0, 4.4, on='floor')
    pb.put(c, 7.0, 1, .4, 'cockpit_scale', -90, .62); c.sign(6, 1, -1, ['磅秤只称鸡', '人情另算'], rot=4, wood='spruce')
    for i, (t, d, who, sit) in enumerate(((180, 6.3, 'arab_merchant', 1), (205, 7.3, 'townsman_a', 1), (222, 6.3, 'townsman_b', 1), (150, 7.3, 'worker', 1), (128, 6.3, 'father_nicanor', 1), (108, 7.3, 'soldier', 1), (60, 6.3, 'worker', 1), (40, 7.3, 'townsman_b', 1), (322, 7.3, 'gypsy_man', 1), (300, 6.3, 'townsman_a', 1), (164, 6.3, 'child_boy', 1))):
        a = math.radians(t); X, Z_ = math.cos(a) * d, math.sin(a) * d; x, zz = math.floor(X), math.floor(Z_); y0 = 1 if c.name(x, 1, zz).endswith('stairs') else 2      # round the ring, everybody looking in
        if c.name(x, y0, zz) == 'spruce_stairs': someone(c, x + .5, y0 + .5, zz + .5, who, math.degrees(math.atan2(x + .5, -zz - .5)), sit=True, hand=False)
    someone(c, 1.8, 1, 1.9, 'gypsy_man', 130, hand=False)
    # a man and his bird
    someone(c, -2.5, 1.5, -8.6, 'townsman_a', 0, sit=True); F.chair(c, -3, 1, -9, 'south', 'hide', 'spruce'); pb.put(c, -1.6, 1, -8.0, 'rooster_fighting', 60, .52)
    c.sign(-4, 1, -9, ['斗鸡场', '先看鸡，再看人', '输了别找我'], rot=0, wood='spruce')
    for i, (x, z) in enumerate(((3, -9), (4, -9), (5, -8), (4, -10))):
        (bd(c, x + .5, 1, z + .5, 'spruce_planks', (.9, .08, .7)), bd(c, x + .5, 1.08, z + .5, 'oak_trapdoor[open=true,facing=south]', (.9, .7, .7)), pb.put(c, x + .5, 1.1, z + .5, 'rooster_fighting', 60 * i, .36), bd(c, x + .5, 1.78, z + .5, 'spruce_planks', (.92, .06, .72)))
    c.fill(-1, 1, 9, 1, 1, 9, 'air'); c.text(-.9, 3.3, -7.9, ['今日赌局', '红羽 一赔三    白尾 一赔二', '普鲁邓希奥家的鸡 不接受下注'], .62, 180, color='#f0e8d0', background=0x70100C08, extra='{view_range:.8f}')
    bd(c, -.9, 3.2, -7.85, 'dark_oak_planks', (3.6, .9, .06))


# ------------------------------------------------------------------ dentist, umbrellas, cages
def dentist(w):
    """The dentist of the south street, two patients waiting."""
    c = lot(w, -8, 31, 0, 43, 'n'); sch = 'cal_verde'; r = c.w.rng; pavement(c, 0, 1, 8, 1)
    body(c, 0, -12, 8, 0, 4, sch, plinth=2, wear=.3)
    room(c, 2, -5, 6, -2, 4, 'smooth_sandstone', 'dark_prismarine', 1, 'stripped_oak_log', 'brick', beam='spruce', beams=[4], cen='verde')
    room(c, 2, -10, 6, -7, 4, 'smooth_quartz', 'waxed_oxidized_copper', 1, 'stripped_birch_log', 'check', beam='birch', beams=[3], skip='s', cen='greca')
    door(c, 's', 3, 0, 2, 3, sch, hood='slab', open=True); win(c, 's', 6, 0, 1, 2, sch, 'shutters', 3, flowers='poppy'); idoor(c, 5, -6, 'north', 'warped', open=True)
    win(c, 'n', 3, -12, 2, 2, sch, 'shutters', 3)
    tiled(c, 0, -12, 8, 0, 6, 'teja', sch, eave='cornice:quartz'); c.sign(2, 4, 1, ['牙医', '上午拔牙', '下午后悔'], facing='south', wood='warped')
    # waiting room
    F.bench(c, 2, 2, -4, 'east', 3, 'settle', 'spruce'); F.table_round(c, 6, 2, -4, 'spruce', size=13)
    [item(c, 6.4 + .05 * i, 2.95 + .02 * i, -3.5, 'paper', .5, 30 * i, True) for i in range(3)]; c.set(6, 2, -5, 'potted_fern'); lantern(c, 5, 5, -3)
    c.painting(2, 4, -5, 'south', 'minecraft:plant')
    card(c, 6.95, 3.7, -2.6, ['候诊须知', '先来的先拔', '喊疼 另收费'], 90, .4); pa.put(c, 2.05, 4.4, -2.5, 'wall_clock', -90, on='wall', scale=.6); F.rug(c, 4, -4, 5, -3, 2, 'straw')
    F.shelf(c, 6, 4, -5, 'south', (hat_item('panama'), None, 'clock'), 'birch'); card(c, 3.5, 4.3, -4.97, ['上一位', '不疼了'], 0, .3)
    own(c, 1.3, 4.9, 1.0, 'south_sign_tooth', 0, on='wall', vr=1.4)
    for z, who, a, k in ((-4.5, 'worker', -80, 'white_wool'), (-3.5, 'townswoman_a', -95, 'red_wool')):                    # two patients, jaws tied up; one has just heard the one before
        someone(c, 2.6, 2.5, z, who, a, sit=True, hat=False, hand=False); bd(c, 2.6, 3.28, z, k, (.2, .58, .56)); bd(c, 2.62, 3.86, z, k, (.12, .16, .24), 20)
    pic(c, 7, 4.35, -4.3, 'south_photo_5', 90, .55)
    # surgery
    own(c, 4.3, 2, -8.1, 'south_dentist_chair', 150); someone(c, 4.42, 2.62, -8.35, 'townsman_a', 150, sit=True, hat=False, hand=False)
    someone(c, 5.5, 2, -7.3, 'townsman_b', 60, hand='{id:"minecraft:shears",count:1}'); own(c, 6.4, 2, -8.8, 'south_drill', 60)
    F.table(c, 3, 2, -10, 'south', 2, 1, 'birch', 'cloth', 'white'); own(c, 3.5, 3.05, -9.5, 'south_teeth', 0); pb.put(c, 4.4, 3.05, -9.6, 'dentures_glass', 0)
    pb.put(c, 4.15, 3.05, -9.3, 'dentures_glass', 60, .13); own(c, 2, 4.3, -8.4, 'south_shelf_apothecary', -90, on='wall')
    F.washbasin(c, 6, 2, -10, 'south', 'birch'); c.painting(3, 3, -7, 'north', 'macondo:anatomy_chart'); lantern(c, 4, 5, -8); c.set(3, 5, -10, 'light[level=9]')
    F.sack(c, 2.5, 2, -6.5, 'salt', .8); card(c, 2.5, 3.1, -6.03, ['牙', '论斤收'], 180, .4)
    [bd(c, 4.3 + r.normal(0, .5), 2.0, -8.7 + r.normal(0, .4), 'red_concrete', (.12, .02, .12), 20 * i, vr=.3) for i in range(4)]
    c.barrel(2, 2, -10, 'south', [st('bone_meal', 9, 0, '客人的臼齿'), st('honey_bottle', 2, 9, '漱口水'), st('paper', 1, 13, '账单：拔了三颗，付了两颗的钱')])


def umbrellas(w):
    """Umbrella shop. Not one customer in ten dry years; the owner is not worried."""
    c = lot(w, 1, 31, 9, 43, 'n'); sch = 'paraguas'; r = c.w.rng; pavement(c, 0, 1, 8, 1, 'cemento')
    body(c, 0, -12, 8, 0, 4, sch, plinth=2, wear=.25); body(c, 0, -12, 8, 0, 4, sch, y=6, wear=.25)
    room(c, 2, -10, 6, -2, 4, 'smooth_sandstone', 'crimson_planks', 1, 'stripped_crimson_stem', 'cemento', beam=None, ceil='dark_oak_planks', cen='lila')
    room(c, 2, -10, 6, -2, 4, 'stripped_cherry_wood', 'stripped_crimson_hyphae', 1, 'stripped_crimson_stem', 'tablas', beam='crimson', axis='x', beams=[-8, -4], y=6, cen='arco')
    door(c, 's', 5, 0, 2, 3, sch, hood='stairs', open=True); win(c, 's', 2, 0, 2, 2, sch, 'arch', 3, pane='white_stained_glass_pane'); 
    for u in (2, 5): door(c, 's', u, 0, 2, 3, sch, y=7, top='lattice', hood=None, open=u == 5)
    A.balcony(c.frame(1, 6, 0), 7, sch, 1, None, 'crimson', 'fence', 3, .4); win(c, 'n', 3, -12, 2, 2, sch, 'shutters', 3); win(c, 'n', 3, -12, 2, 2, sch, 'shutters', 8)
    A._cornice(c.frame(0, 0, 0), 0, 8, 11, fam('sandstone')); A.floor(c, 1, -11, 7, -1, 12, 'azotea'); A.parapet(c, 0, -12, 8, 0, 12, sch, 'balustrade', 4)
    c.sign(3, 4, 1, ['雨伞铺', '晴天照常营业', '不着急'], facing='south', wood='crimson', color='white') if c.is_air(3, 4, 1) else c.sign(4, 4, 1, ['雨伞铺', '晴天营业', '不着急'], facing='south', wood='crimson', color='white')
    # shop: a sky of umbrellas, every colour, none ever opened to rain; the greatest one waits on the roof
    for i, (x, z, y, k) in enumerate(((2.9, -2.4, 4.72, 'red'), (4.3, -3.2, 4.5, 'sun'), (5.8, -2.5, 4.7, 'sea'), (3.1, -4.4, 4.6, 'leaf'), (5.6, -4.6, 4.52, 'rose'), (4.4, -5.6, 4.74, 'snow'), (2.9, -6.6, 4.5, 'plum'), (5.9, -6.7, 4.7, 'red'), (4.4, -8.0, 4.6, 'sea'), (2.9, -8.9, 4.74, 'sun'))):
        brolly(c, x, y, z, k, 47 * i, .52); bd(c, x, y + 1.08, z, 'white_wool', (.02, max(.05, 5.98 - y - 1.08), .02), vr=.4)
    brolly(c, 4.5, 13, -6, 'rose', 22, 2.5, sky=True); [out(c, x, 13, z, 'crimson_stairs[facing=%s]' % f, (.8, .8, .8)) for x, z, f in ((3.2, -6.4, 'west'), (5.9, -5.5, 'east'))]; out(c, 4.6, 13, -4.6, 'barrel[facing=up]', (.6, .7, .6))
    F.counter(c, 4, 2, -7, 'south', 3, 'mangrove', glass=(0,)); someone(c, 4.5, 2, -8.0, 'townsman_a', 0, hat=False); own(c, 3.4, 3.1, -6.5, 'south_register', 0, .9)
    c.set(2, 2, -3, 'decorated_pot'); c.set(2, 2, -5, 'cauldron'); [pb.put(c, 2.3 + .2 * (i % 3), 2.3, -4.75 + .22 * (i // 3), 'umbrella_closed', 50 * i, .42, 8 - 4 * i) for i in range(5)]
    own(c, 7, 4.3, -3.9, 'south_shelf_store', 90, on='wall'); c.set(4, 5, -4, 'light[level=11]'); c.set(5, 5, -8, 'light[level=9]')
    c.painting(2, 4, -4, 'east', 'macondo:station_clock'); [pb.put(c, 2.12, 2.9 + .02 * i, -7.4 - .32 * i, 'umbrella_closed', 90, .46, 0) for i in range(4)]
    note(c, 6, 4, -8, 'west', 'clock'); card(c, 6.96, 3.6, -7.5, ['晴雨表', '指针卡在“晴”'], 90, .36); F.wall_lamp(c, 2, 4, -6, 'east', 'sconce'); F.wall_lamp(c, 2, 5, -9, 'east', 'sconce')
    card(c, 4.5, 2.6, -5.96, ['今日天气', '晴（第三千六百天）'], 0, .4)
    c.lectern(2, 2, -2, 'north', '销售日记', '伞铺老板', ['一月，晴，卖出零把。\n二月，晴，卖出零把。\n三月，晴。有人来问路。', '有人笑我，在旱地方开伞铺。\n我说：你等等。\n\n我进了五千把。', '昨夜膝盖疼。\n\n左膝疼，三天小雨。\n右膝疼，暴雨。\n昨夜是两只膝盖，加上牙。'])
    # stairs along the east wall at the back
    for i in range(5): c.set(6 - i, 2 + i, -10, S('spruce_stairs', facing='west')); i and c.fill(6 - i, 2, -10, 6 - i, 1 + i, -10, 'spruce_planks')
    c.clear(3, 6, -10, 5, 6, -10); c.fill(3, 7, -9, 6, 7, -9, 'crimson_fence')
    # above: the workshop where they are sewn, and his bed
    F.prop(c, 6.4, 7, -6.5, 'sewing_machine', 1.3, 90); F.chair(c, 5, 7, -7, 'east', 'hide'); F.bed_simple(c, 2, 7, -5, 'east', blanket='gray')
    pb.put(c, 3.6, 7, -7.4, 'umbrella', 20, .55, 180); brolly(c, 5.4, 7, -4.0, 'leaf', 80, .55, 172); brolly(c, 3.2, 7, -3.4, 'sun', 20, .55, 176); brolly(c, 5.6, 9.2, -5.6, 'rose', 10, .55); brolly(c, 3.0, 9.3, -8.2, 'sea', 60, .55); pic(c, 4.6, 7, -5.6, 'south_scraps', 0, 3, on='floor')
    bd(c, 6.5, 7, -2.5, 'black_wool', (.8, .5, .8), 10); bd(c, 6.45, 7.5, -2.5, 'gray_wool', (.7, .35, .7), -8); lantern(c, 4, 9, -6, 1); c.painting(6, 9, -4, 'west', 'minecraft:sunset')
    card(c, 2.04, 8.8, -3.4, ['第五千把', '缝完就下雨'], -90, .4); F.shelf(c, 2, 9, -7, 'east', ('shears', 'string', 'black_dye'), 'crimson'); F.rug(c, 3, -6, 5, -4, 7, 'rose')
    c.goldfish(3.6, 7.3, -7.4)
    c.set(2, 7, -2, 'barrel[facing=up]'); [bd(c, 2.25 + .17 * i, 8, -1.75 + .12 * (i % 2), 'stripped_bamboo_block', (.05, 1.0 + .07 * i, .05), 0, 6 - 4 * i) for i in range(4)]
    F.side_table(c, 2, 7, -6, 'east', 'crimson', thing='oil_lamp'); F.lamp(c, 3, 9, -6, 9); pa.put(c, 2.5, 7, -4.0, 'chamberpot', 40)
    own(c, 7, 9.3, -7.9, 'south_pegs_shop', 90, .8, on='wall')
    c.painting(6, 9, -6, 'west', 'macondo:lottery_divine_providence'); c.set(2, 7, 1, 'water_cauldron[level=1]'); card(c, 2.5, 8.15, 1.5, ['雨量计', '去年 零', '今年 零', '不急'], 0, .34)
    [item(c, 3.4 + .5 * i, 7.02, -3.4 - .3 * (i % 2), ('string', 'black_dye', 'stick')[i], .4, 70 * i, True) for i in range(3)]


def cagemaker(w):
    """A carpenter who makes cages and coffins from the same boards."""
    c = lot(w, 12, 31, 24, 45, 'n'); sch = 'oliva'; r = c.w.rng; pavement(c, 0, 1, 12, 1, 'tabla')
    body(c, 0, -14, 12, 0, 4, sch, 'clapboard', plinth=1, frieze='birch', wear=.4)
    room(c, 2, -12, 10, -9, 4, 'stripped_oak_wood', 'stripped_spruce_wood', 1, 'stripped_spruce_log', 'tablas', beam='spruce', beams=[4, 8], cen='ave')
    room(c, 2, -7, 10, -2, 4, 'stripped_birch_wood', 'spruce_planks', 1, 'stripped_oak_log', 'tablas_z', beam='spruce', beams=[3, 9], cen='verde')
    door(c, 's', 5, 0, 2, 3, sch, top='lattice', hood=None, frame=False, open=True); win(c, 's', 9, 0, 2, 2, sch, 'shutters', 3); win(c, 's', 2, 0, 2, 2, sch, 'shutters', 3)
    idoor(c, 8, -8, 'north', 'spruce', open=True); door(c, 'n', 4, -14, 1, 3, sch, top='lattice', hood=None); win(c, 'n', 8, -14, 2, 2, sch, 'shutters', 3)
    slot_win(c, 'w', -6, 0, 2, 2, sch)
    A.roof(c, [(0, -15, 13, 2)], 6, 'zinc_amarillo', .5, gables='', eave='spruce', ridge=None); c.sign(4, 4, 1, ['木匠铺', '鸟笼 棺材', '同样的手艺'], facing='south', wood='oak')
    F.table_low(c, 6, 2, -5, 'south', 2, 'spruce'); pa.put(c, 6.95, 2.58, -4.5, 'bird_cage_tall', 0); c.set(6, 5, -5, 'light[level=11]')
    someone(c, 4.4, 2, -4.2, 'worker', -80, hat=False, hand='{id:"minecraft:string",count:1}'); someone(c, 8.6, 2, -3.3, 'child_boy', 110)
    F.workbench(c, 3, 2, -7, 'south', 3); pa.put(c, 9.5, 2, -6.4, 'bird_cage_tall', 20); pa.put(c, 10.4, 2, -6.0, 'bird_cage_small', -30, .8)
    pa.put(c, 10.4, 2.55, -6.1, 'bird_cage_small', 20, .7)
    for x, z, n, s in ((3.5, -3.4, 'bird_cage_small', .7), (8.4, -5.6, 'bird_cage_tall', .6), (10.2, -3.0, 'bird_cage_small', .6), (5.2, -6.3, 'bird_cage_small', .55)):
        pa.put(c, x, 5.98 if x not in (3, 9) else 5.5, z, n, 30 * x, s, on='ceiling')
    c.set(10, 2, -3, 'barrel[facing=up]'); [bd(c, 2.3 + i * .22, 2, -2.3 + .05 * i, 'stripped_oak_log', (.14, 1.9 - .1 * i, .14), 5 * i, vr=.6) for i in range(5)]
    pic(c, 5.6, 2, -4.4, 'south_shavings', 0, 5.4, 4.6, on='floor'); pic(c, 4.2, 2.02, -5.6, 'south_shavings', 90, 3, on='floor'); own(c, 11, 4.3, -4.4, 'south_shelf_paint', 90, on='wall')
    card(c, 7.0, 2.5, -3.96, ['鸟笼', '住两只的两比索', '住一只的一样价'], 0, .4); lantern(c, 5, 5, -3); glow(c, 2, -7, 10, -2, 5, 6)
    # home: coffin board as a table, the birds' supper
    F.bed_simple(c, 9, 2, -12, 'south', blanket='lime'); F.hearth(c, 2, 2, -12, 'south'); F.table(c, 6, 2, -11, 'south', 2, 1, 'oak'); pa.put(c, 6.4, 3.05, -10.5, 'plate_setting', 0, .32)
    pa.put(c, 7.3, 3.05, -10.4, 'coffee_pot', 40); pa.put(c, 6.9, 3.05, -10.75, 'coffee_cup'); F.chair(c, 6, 2, -10, 'north', 'hide', 'spruce')
    F.chair(c, 7, 2, -12, 'south', 'hide', 'spruce', yaw=20)
    own(c, 3.4, 4.2, -8, 'south_shelf_store', 180, .95, on='wall'); F.birdcage(c, 10, 5, -10, 'hanging', 0, None, 3); lantern(c, 5, 4, -10, 1)
    c.painting(5, 3, -9, 'north', 'macondo:saint_b')
    F.trunk(c, 10, 2, -9, 'west', items=[st('bamboo', 32, 0), st('iron_bars', 16, 3), st('wheat_seeds', 40, 9), st('potion', 1, 13, '木匠的药酒')]); c.set(2, 2, -9, 'potted_fern')
    F.rug(c, 4, -10, 7, -9, 2, 'straw'); pa.put(c, 8.4, 5.9, -11.6, 'bird_cage_small', 20, .6, on='ceiling'); pa.put(c, 3.6, 5.9, -10.4, 'bird_cage_small', 70, .5, on='ceiling')
    F.side_table(c, 8, 2, -12, 'south', 'spruce', thing='oil_lamp')
    [bd(c, 3.9 + .2 * i, 2, -11.6 + .08 * (i % 2), 'stripped_oak_log', (.17, .5 - .06 * i, .17), 9 * i, vr=.4) for i in range(5)]; F.hat_stand(c, 9, 2, -9, 'hat_straw')
    note(c, 7, 4, -12, 'south', 'clock'); [item(c, 9.3 + .3 * i, 2.02, -9.4 - .3 * (i % 2), ('wheat_seeds', 'feather', 'stick')[i], .35, 60 * i, True) for i in range(3)]


# ------------------------------------------------------------------ back gardens, the washerwoman's hut, the middle yard
def gardens(w):
    """Between the houses and the river side: vegetables, bananas, washing, a water tower, an oven, a hut."""
    r = w.rng; mix = ['coarse_dirt', 'packed_mud', 'grass_block', 'packed_mud', 'brown_mushroom_block', 'grass_block']; blot(w, -5, G, 46, 24, G, 74, mix, 4.4, 3)
    A.road(w, [(10, 44), (11, 72)], 3, 'senda'); A.road(w, [(-6, 59), (10, 58)], 2, 'senda')
    A.fence(w, [(24, 46), (24, 74), (13, 74)], 'estacas'); A.fence(w, [(8, 74), (-6, 74), (-6, 69)], 'guadua'); A.gate(w.frame(10, G, 74), 'estacas', 2)
    flora.vegetables(w, -3, 62, 6, 66, 'cassava'); flora.vegetables(w, -3, 69, 6, 72, 'pumpkin')
    [flora.banana(w, x, G, z, s) for x, z, s in ((20, 71, 3), (16, 72, 2), (22, 67, 3), (7, 47, 2))]; flora.guava(w, 15, G, 49, .9); flora.soursop(w, -3, G, 49, .9)
    A.water_tank(w.frame(2, G, 53), 7, 2, True, ['水塔', '旱年满', '雨年也满']); A.oven(w.frame(20, G, 52))
    # hut of the washerwoman
    c = lot(w, 14, 57, 22, 64, 'w'); sch = 'barro'
    c.fill(0, 0, -8, 7, 1, 0, 'mud_bricks'); A.room(c, 0, -8, 7, 0, 1, 5, 'bahareque', sch, .4, posts=7); A.floor(c, 1, -7, 6, -1, 1, 'tierra')
    A.door(c.frame(3, 2, 0), 1, 2, sch, 'flat', hood=None, step=False, wood='spruce', frame=False, open=True); A.window_shutters(c.frame(5, 3, 0), 1, 1, sch, sill=None, hood=False)
    A.window_shutters(A.face(c, 0, 3, -4, 'w'), 1, 1, sch, sill=None, hood=False); A.window_shutters(A.face(c, 7, 3, -4, 'e'), 1, 1, sch, sill=None, hood=False)
    c.set(3, 1, 1, S('mud_brick_stairs', facing='north'))
    c.fill(1, 5, -4, 6, 5, -4, S('stripped_spruce_log', axis='x')); A.roof(c, [(-1, -9, 8, 1)], 5, 'palma', 1)
    F.hearth(c, 5, 2, -7, 'south'); F.cot(c, 1, 2, -7, 'south'); F.table(c, 2, 2, -3, 'south', 2, 1, 'spruce')
    [bd(c, 2.3 + .9 * (i % 2), 3.06 + .16 * (i // 2), -2.5, ('white_wool', 'light_blue_wool', 'white_wool', 'pink_wool', 'white_wool')[i], (.7, .15, .6), 6 * i - 8) for i in range(5)]
    F.sack(c, 6.4, 2, -1.7, 'closed', .9); bd(c, 5.2, 2, -2.4, 'spruce_planks', (.8, .4, .8), 20); bd(c, 5.2, 2.4, -2.4, 'white_wool', (.7, .2, .7), 30); lantern(c, 3, 4, -4)
    F.water_jars(c, 6, 2, -4, 'west'); c.painting(3, 3, -7, 'south', 'macondo:saint_b'); F.rug(c, 3, -6, 4, -5, 2, 'wayuu'); card(c, 2.4, 3.75, -.04, ['布恩迪亚家床单', '十二条', '九条在 三条升天'], 180, .34)
    c.set(1, 2, -2, 'decorated_pot'); F.pan(c, 6.96, 3.8, -5.6, .34, yaw=90)
    F.trunk(c, 3, 2, -7, 'south', items=[st('white_wool', 6, 0, '床单'), st('honeycomb', 9, 3, '肥皂'), st('blue_dye', 3, 9, '靛青')])
    A.rope(c, (1.1, 4.5, -5.6), (6.9, 4.5, -5.2), .2, 'white_wool', .02)
    [bd(c, 2.0 + i * .75, 3.95 - .1 * (i % 2), -5.52 + .06 * i, k + '_wool', (.5, .45 + .1 * (i % 2), .03), vr=.6) for i, k in enumerate(('red', 'white', 'yellow', 'light_blue', 'white', 'orange'))]
    for i, k in enumerate(('dead_bush', 'fern', 'allium')): bd(c, 1.6 + i * .5, 4.95, -3.45, 'potted_' + k, (.42, -.55, .42), vr=.5)
    [bd(c, 6.5 - .22 * i, 2 + .02, -6.3 + .1 * (i % 2), 'stripped_oak_log', (.18, .18, .7), 8 * i, vr=.4) for i in range(3)]; F.stool = F.chair(c, 4, 2, -3, 'west', 'stool', 'spruce')
    c.animal(4.6, 2, -1.6, 'cat', 100, '{variant:"minecraft:calico",Silent:1b}')
    # washing on long lines, tubs
    for z, n in ((66.5, 5), (69.0, 4)):
        for x in (13, 19): w.fill(x, G + 1, int(z), x, G + 2, int(z), 'spruce_fence')
        A.rope(w, (13.5, G + 2.95, z), (19.5, G + 2.95, z), .25, 'white_wool', .03)
        [out(w, 14.3 + i * 1.12, G + 1.5 + .05 * i, z, ('white_wool', 'white_wool', 'light_blue_wool', 'white_wool', 'yellow_wool')[(i + n) % 5], (1.0, 1.15, .04), 0, 0, 1) for i in range(n)]
    w.set(15, G + 1, 65, 'water_cauldron[level=3]'); w.set(16, G + 1, 65, 'water_cauldron[level=2]'); w.set(17, G + 1, 65, 'stripped_spruce_log[axis=x]')
    someone(w, 16.4, G + 1, 66.0 - .1, 'worker_woman', 180, hat=False, hand=False); F.hammock(w, 21, G + 1, 47, 'south', 'red', 3.4, True)
    [w.animal(x, G + 1, z, 'chicken', a, '{variant:"minecraft:warm",Silent:1b}') for x, z, a in ((12.4, 53.3, 40), (6.2, 57.6, 200), (18.3, 56.2, 100))]
    w.animal(21.8, G + 1, 65.4, 'pig', 200, '{variant:"minecraft:warm",Silent:1b}'); w.animal(-3.6, G + 1, 55.4, 'donkey', 60, '{Silent:1b}')
    # middle yard behind store and barber, reached from the lane
    A.earth(w, -25, 1, -4, 7, G); blot(w, -25, G, 1, -4, G, 7, mix, 3.4, 9); blot(w, -14, G, -4, -4, G, 0, mix, 3.4, 9); A.road(w, [(-4, 3), (-20, 4)], 2, 'senda')
    w.fill(-4, G + 1, -4, -4, G + 2, 7, 'air'); A.fence(w, [(-4, -4), (-4, 7)], 'tapia', sch='cal_tierra', gaps=[(-4, 2), (-4, 3)]); flora.orange_tree(w, -7, G, 5, .9)
    flora.shrub(w, -22, G, 6, 'mixed', 1)
    A.rope(w, (-19.5, G + 3, 2.5), (-9.5, G + 3, 2.5), .3, 'white_wool', .03); w.fill(-20, G + 1, 2, -20, G + 2, 2, 'spruce_fence'); w.fill(-10, G + 1, 2, -10, G + 2, 2, 'spruce_fence')
    [out(w, -18.6 + i * 1.25, G + 1.5, 2.5, ('white_wool', 'red_wool', 'white_wool', 'yellow_wool', 'light_blue_wool', 'white_wool', 'orange_wool')[i], (.95, 1.1 + .1 * (i % 2), .04), 0, 0, 1) for i in range(7)]
    F.chicken_coop(w, -23, G + 1, 3, 'south', 'oak', 0); w.set(-13, G + 1, 6, 'water_cauldron[level=3]'); w.set(-14, G + 1, 6, 'barrel[facing=up]')
    [w.animal(x, G + 1, z, 'chicken', a, '{Silent:1b}') for x, z, a in ((-20.6, 5.4, 60), (-16.3, 4.8, 200))]
    pb.put(w, -8.4, G + 1, -2.4, 'shower_barrel', 0)


def streets(w):
    """What stands on the second street and in the lanes: trees, lamps, benches, carts, people, the shrine at the end."""
    y = G; r = w.rng
    for x, z, k in ((-52, 29, 'a'), (-27, 24, 'g'), (-10, 29, 'o'), (12, 24, 'a')):
        (flora.almond(w, x, y, z, .74, False, True, .25) if k == 'a' else flora.guayacan(w, x, y, z, .72) if k == 'g' else flora.orange_tree(w, x, y, z, 1.0))
        [w.set(x + a, y + 1, z + b, 'smooth_stone_slab') for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and w.is_air(x + a, y + 1, z + b)]
    w.replace(6, G + 2, 16, 22, G + 5, 20, [n + '_leaves' for n in ('azalea', 'birch', 'mangrove', 'pale_oak', 'oak', 'jungle', 'acacia')], 'air')      # a branch that came in at the window
    for x, z, t in ((-42, 24, 0), (-18, 29, 2), (-3, 24, 0), (6, 29, 2), (22, 24, 0), (-60, 29, 2)): A.lamp(w.frame(x, y, z, t), 'aceite')
    for x, z, t in ((-3, -12, 3), (3, 2, 1), (-56, -3, 3)): A.lamp(w.frame(x, y, z, t), 'aceite')
    for x, z, t in ((-26, 40, 1), (-28, 55, 3), (12, 50, 3), (9, 64, 1), (-28, 70, 3)): A.lamp(w.frame(x, y, z, t), 'aceite')
    # back wall of the theatre: posters over posters
    for x, v in ((-52, 'cinema_poster_a'), (-51, 'cinema_poster_b'), (-46, 'cinema_poster_a'), (-36, 'cinema_poster_b'), (-35, 'cinema_poster_a'), (-29, 'cinema_poster_b')):
        w.painting(x, y + 2, 23, 'south', 'macondo:' + v)
    w.sign(-42, y + 4, 23, ['演员出入口', '死者请走正门'], facing='south', wood='mangrove', color='white'); A.bench(w.frame(-33, y, 24), 3, 'madera'); w.set(-49, y + 1, 23, 'barrel[facing=up]')
    w.set(-48, y + 1, 23, 'composter')
    F.cart(w, -34, y + 1, 27, 'east', 'crates'); w.animal(-29.4, y + 1, 27.5, 'donkey', -90, '{Silent:1b}'); F.cart(w, 17, y + 1, 26, 'west', 'sacks')
    # shrine at the east end
    c = lot(w, 22, 24, 24, 29, 'w'); sch = 'cal_anil'; c.fill(0, 1, -2, 5, 5, -1, 'smooth_quartz'); c.fill(0, 1, -2, 5, 1, -1, 'light_blue_concrete'); c.clear(2, 3, -1, 3, 4, -1)
    c.fill(2, 3, -2, 3, 4, -2, 'light_blue_concrete'); c.set(2, 5, -1, S('smooth_quartz_stairs', facing='west', half='top'))
    c.set(3, 5, -1, S('smooth_quartz_stairs', facing='east', half='top')); c.fill(1, 6, -2, 4, 6, -1, 'smooth_quartz'); A.roof(c, [(-1, -2, 6, 0)], 6, 'teja', .5, lean='n', ridge=None)
    pb.put(c, 3, 3, -.55, 'virgin', 0, .62); c.fill(1, 1, 0, 4, 1, 0, S('smooth_quartz_stairs', facing='north')); [c.set(x, 2, -1, 'air') for x in ()]
    for x, k in ((0, 'white_candle[candles=3,lit=true]'), (5, 'red_candle[candles=2,lit=true]')): c.set(x, 1, 0, 'smooth_quartz'); c.set(x, 2, 0, k)
    flora.bougainvillea(w, [(21, y + h, z) for z in (23, 24, 25) for h in (4, 5, 6)] + [(21, y + 6, 29), (21, y + 5, 29)], .9, 'pink')
    # people of the street
    for x, z, who, a in ((-44.5, 26.2, 'townswoman_a', 100), (-17.4, 25.4, 'nun', 130), (-57.4, -4.6, 'soldier', -90)): someone(w, x, y + 1, z, who, a)
    w.animal(-24.3, y + 1, 26.8, 'chicken', 90, '{Silent:1b}')
    w.animal(-7.6, y + 1.5, 23.4, 'cat', 160, '{variant:"minecraft:black",Silent:1b}')
    A.pennants(w, (-15.2, y + 6.4, 23.2), (-15.2, y + 6.4, 30.8), sag=.7, step=1.3); A.pennants(w, (3.6, y + 7.4, 23.2), (3.6, y + 9.0, 30.8), sag=.7, step=1.3)
    A.pennants(w, (-45, y + 7.6, 22.8), (-44, y + 7.6, 30.8), sag=.7, step=1.3)
    
    # lane walls
    for z, v in ((36, 'company_poster'), (39, 'cinema_poster_b'), (60, 'ice_factory_poster')): w.painting(-28, y + 3, z, 'east', 'macondo:' + v)
    A.bench(w.frame(-28, y, 50, 3), 3, 'tronco'); w.set(-28, y + 1, 45, 'barrel[facing=up]'); w.set(-28, y + 1, 46, 'barrel[facing=up]'); w.set(-28, y + 2, 45, 'potted_azalea_bush')
    w.sign(-28, y + 3, 42, ['内有宴席', '自带肚子'], facing='east', wood='cherry')
    flora.bougainvillea(w, flora.wall_cells(w, -28, y + 2, 62, -28, y + 5, 68, 'east'), .8, 'magenta'); flora.wall_vines(w, flora.wall_cells(w, -28, y + 3, 32, -28, y + 6, 35, 'east'), .4)
    
    w.painting(3, y + 3, -12, 'west', 'macondo:cinema_poster_a')
    A.bench(w.frame(3, y, -6, 1), 3, 'madera'); w.sign(3, y + 4, -14, ['照相 请上楼', '楼上有光'], facing='west', wood='pale_oak')
    flora.wall_vines(w, flora.wall_cells(w, 3, y + 2, 4, 3, y + 5, 9, 'west'), .6); w.set(3, y + 1, 12, 'potted_flowering_azalea_bush'); w.set(3, y + 1, 11, 'barrel[facing=up]')
    w.set(-3, y + 1, 5, 'potted_fern')
    for x in (-52, -50, -30, -28):
        w.set(x, y + 2, -14, 'potted_flowering_azalea_bush' if x in (-52, -28) else 'potted_azalea_bush') if w.is_air(x, y + 2, -14) and not w.is_air(x, y + 1, -14) else None
    # painted advertisements on the blind walls
    for x, h, z, k, a, W in ((4, 3.3, -7.4, 'cine', 90, 4.6), (4, 3.9, 18.6, 'ice', 90, 4.0), (12, 3.6, 39.6, 'umbrella', 90, 4.6), (9, 3.4, 36.4, 'raffle', -90, 4.4), (-29, 3.7, 55.6, 'raffle', -90, 4.6), (-24, 3.4, 38.8, 'cine', 90, 2.6)): pic(w, x, y + h, z, 'south_ad_' + k, a, W, sky=True, vr=1.4)
    # the painter of the first one, on his plank; the letters are still wet
    [out(w, 3.45, y + 1, z, 'spruce_fence', (.9, 1.0, .9), vr=1) for z in (-9.4, -6.6)]; out(w, 3.45, y + 2, -8, 'spruce_planks', (.62, .09, 3.4), vr=1); someone(w, 3.3, y + 2.09, -8.5, 'townsman_b', -90, hat='straw', hand='{id:"minecraft:brush",count:1}')
    out(w, 3.45, y + 2.09, -7.2, 'red_concrete', (.24, .26, .24), 20); out(w, 3.4, y + 2.09, -6.8, 'cyan_concrete', (.24, .26, .24), 50); [out(w, 3.3, y + 1.0, z, 'red_concrete', (.12, .02, .16), 30, vr=.5) for z in (-7.4, -7.0)]
    # life against the blind walls of the lanes
    F.crates(w, -3, y + 1, 18, 1, 1, 2, 'mango'); w.set(-3, y + 1, 19, 'barrel[facing=up]'); [w.set(-3, y + 1, z, p) for z, p in ((13, 'potted_fern'), (8, 'potted_azalea_bush'), (9, 'decorated_pot')) if w.is_air(-3, y + 1, z)]
    [w.set(9, y + 1, z, p) for z, p in ((33, 'potted_azalea_bush'), (41, 'barrel[facing=up]'), (42, 'potted_fern')) if w.is_air(9, y + 1, z)]; pb.put(w, 9.4, y + 1, 46.6, 'bicycle', 0) if w.is_air(9, y + 1, 46) else None
    someone(w, 2.4, y + 1, 16.4, 'child_boy', 120); w.animal(1.2, y + 1, 9.2, 'chicken', 60, '{Silent:1b}'); someone(w, -27.3, y + 1, 58.4, 'worker_woman', 200, hat='fruit')
    # tufts, litter
    for _ in range(240):
        x, z = int(r.integers(-62, 25)), int(r.integers(-17, 75)); g = w.name(x, y, z)
        if g in ('grass_block', 'coarse_dirt') and w.is_air(x, y + 1, z) and w.top(x, z) == y:
            w.set(x, y + 1, z, 'short_grass' if g == 'grass_block' and r.random() < .7 else 'leaf_litter[segment_amount=%d]' % int(r.integers(1, 4)))


def build(w):
    w.tag = 'south'; props(); old, F.SKIP = F.SKIP, .15; ROOMS.clear()
    ground(w)
    for f in (theatre, store, bar, photo, music, barber, tinsmith, pilar, corner, patio, petra, tavern, cockpit, dentist, umbrellas, cagemaker, gardens, streets): f(w)
    marks(w); trim(w); F.SKIP = old


def marks(w):
    w.mark('theatre', -39.5, G + 1, -20.5, yaw=0, title='克雷斯皮大剧院', line='上周死掉的男主角，今晚照常演出。')
    w.mark('petra', -59.4, G + 1, 43.6, yaw=-52, title='佩特拉·科特斯家', line='她走过牲口棚，母马就生三胞胎。')
    # sounds: the quarrel in the theatre, butterflies over Meme, hammer, fires, fans, clocks
    for x, h, z, e, t, rad, v in (
            (-39.5, 3, 2, 'place.crowd_market', 720, 17, .8), (-39.5, 8, -4.5, 'event.gramophone_foxtrot', 960, 11, .7), (-27.7, 4, 5.4, 'event.wings', 120, 6, .6), (-9.4, 2, 16.6, 'event.goldsmith', 260, 9, 1),
            (20.5, 2, 3.5, 'event.fire_wood', 400, 7, .7), (-31.5, 2, 52.5, 'event.fire_wood', 400, 7, .7), (-8.5, 5, -10.5, 'event.fan_hum', 320, 6, .5), (-19.5, 5, 18.5, 'event.fan_hum', 320, 6, .5),
            (17.6, 4, -8, 'event.clocks_noon', 1300, 12, .5), (2.4, 2, 54, 'place.crickets_dusk', 600, 10, .4)):
        w.sound_spot(x, G + h, z, e, t, rad, v)
    # chimneys with their smoke, and the hut's roof that smokes without one
    for x, z in ((20, 3), (-32, 52), (-12, 15), (22, 43)):
        y = w.top(x, z)
        A.chimney(w.frame(x, y, z), 2)
        w.emit(x + .5, y + 4.2, z + .5, 'campfire_cosy_smoke', (.08, .1, .08), .008, 1, 9, 72)
    w.emit(20.5, G + 9, 61, 'campfire_cosy_smoke', (.5, .1, .5), .005, 1, 14, 56)
    # things to click: ticket window, projector, cards, raffle drum, accordion player, barometer
    for x, h, z, tag, a, b in (
            (-39.5, 3, -15.4, 'mac_ticket', 1.6, 1.2), (-38.5, 7, -7.5, 'mac_film', 1.0, 1.9), (-57.5, 2.9, 8.5, 'mac_cards', 1.0, .7), (-48.8, 2, 48.5, 'mac_raffle', 1.1, 1.0), (-37.4, 1.4, 58.4, 'mac_accordion', 1.0, 1.3),
            (3.6, 4, 39.5, 'mac_rain', .9, 1.0)):
        w.click(x, G + h, z, tag, a, b)
