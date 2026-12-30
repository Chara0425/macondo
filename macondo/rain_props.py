"""Things that exist only in the four years of rain: coloured umbrellas, oilskins on their pegs, candles on rafts, a votive ship, a year of rain in a jar.
Same modelling space as props_a: x and z centred on 0, y up from the floor, 16 units = 1 metre, front to the south.
build() writes them into the resource pack (python -m macondo.rain_props); furn.prop(c, x, y, z, 'rain_...', size) places them."""
import math

import numpy as np

from . import props_b as pb
from .props_a import *

RAIN = {}
OIL = '5c3a08 966410 c8921a eab52e fcd552 fff0a4'
OILO = '2e3014 4c5020 6e7430 949a48 bcc070 e0e2a8'
W_WET = wood('241a12 3c2c1e 5a4530 7c6346 9e8462 c0a884')
W_PALE = wood('5a4426 7e6238 a48450 c8a86e e2c892 f4e4bc', knots=1)
M_GREEN = metal('0c2018 17382a 27563f 3f7a5a 66a081 a4cfb0', shine=.45, base=.45, patina='4a2414 74391a 9d5427 c07b41')
WAX, WAXB = flat('b89a68 dcc698 f2e6c6 fcf6e2 ffffff', gloss=.2), flat('2a5a78 4a86a6 78b2cc aad6e6 daf2f8', gloss=.2)
SAFF = '7a3206 b4560a de8014 f6a827 ffcc52 ffeaa0'
BONE = flat('5e4f36 8e7a56 bfa97e e0cfa8 f4e9cf fffaf0', mottle=.3, scale=1.6)


def prop(name, d=2, **k):
    def dec(fn): RAIN[name] = (fn, d, k); return fn
    return dec


def build(names=None):
    for n in [*RAIN, *UMB] if names is None else names:
        if n in UMB: umbrella(n, *UMB[n])
        else: fn, d, k = RAIN[n]; p = Prop(n, d, **k); fn(p); p.write()
        print(n, end=' | ', flush=True)


# ------------------------------------------------------------------ umbrellas of every colour the rain has not washed out yet
UMB = {'rain_umb_red': (['red'], 'red'), 'rain_umb_yellow': (['yellow'], 'yellow'), 'rain_umb_sky': (['sky'], 'sky'), 'rain_umb_orange': (['orange', 'linen'], 'orange'), 'rain_umb_leaf': (['leaf'], 'leaf'),
       'rain_umb_candy': (['white', 'red'], 'red'), 'rain_umb_blue': (['blue', 'sky'], 'blue'), 'rain_umb_pink': (['pink'], 'pink')}


def umbrella(name, ramps, rim):
    """props_b's umbrella in other cloth."""
    m = pb.M(name); cl = pb._gores(ramps, 1.1, .5); un = pb.Mat(ramps[0], lambda c: 2.0 + 1.6 * (np.abs((np.degrees(np.arctan2(c.W[..., 2], c.W[..., 0])) % 45) - 22.5) < 3), 0)
    pb._canopy(m, 26, 15, pb.DOME, cl, un); drop = pb.canvas(25, 4); xx = np.arange(25)
    for y in range(4): drop[y, np.abs(xx - 12) > y * 3 - 4 + (y == 0) * 4 - (y < 2) * 9] = pb.RAMP[rim][4 - y // 2]
    w = 15 * math.tan(math.pi / 8)
    for k in range(8): m.box((-w, 24, 14.95), (w, 26.1, 14.95), None, ('y', 45 * k, (0, 0, 0)), faces='south north', paint={'south': drop, 'north': drop})
    m.box((-.3, 30.8, -.3), (.3, 34, .3), pb.STEEL); m.box((-.4, 5, -.4), (.4, 26, .4), pb.STEEL, grain='y'); m.box((-.9, 21, -.9), (.9, 22, .9), pb.IRON)
    for k in range(4): j = m.n(); m.rod((0, 21.6, 0), 'z', 67.5, 13.4, .35, pb.STEEL); m.turn(j, 'y', 90 * k)
    m.box((-.7, 1.6, -.7), (.7, 6.6, .7), pb.OAK, grain='y').box((-.75, 6.2, -.75), (.75, 7, .75), pb.BRASS); m.rod((0, 1.9, 0), 'z', 135, 2, 1.4, pb.OAK); m.box((-3.4, .1, -.7), (-1, 1.5, .7), pb.OAK, grain='x'); m.rod((-3.2, .8, 0), 'z', 45, 2, 1.4, pb.OAK); m.box((-5.2, 1.7, -.7), (-3.9, 4, .7), pb.OAK, grain='y')
    return m.done(.55)


# ------------------------------------------------------------------ oilskins
def _coat(p, x, y, s, ramp, open_=False):
    """Oilskin coat hanging from (x, y) down, its sou'wester on the same peg."""
    C, D = flat(ramp, gloss=.22, mottle=.14, scale=2), flat(ramp, base=.34, mottle=.1); b = lambda a, c, m, **k: p.box((x + a[0] * s, y + a[1] * s, a[2] * s), (x + c[0] * s, y + c[1] * s, c[2] * s), m, **k)
    b((-4.4, -15, -1.6), (4.4, -2, 1.6), C); b((-4.9, -17, -1.9), (4.9, -14.6, 1.9), C); b((-5.2, -4, -1.3), (5.2, -1, 1.3), C); b((-2, -1.4, -1.6), (2, .4, 1.7), D)
    for q in (1, -1): b((q * 4.6, -13, -1.3), (q * 7, -1.8, 1.3), C); b((q * 4.4, -13.6, -1.5), (q * 7.2, -12.4, 1.5), D)
    b((-.35, -16.6, 1.55), (.35, -1, 1.95), D)
    for i in range(4): b((.6, -4.4 - i * 3.2, 1.6), (1.5, -3.5 - i * 3.2, 2.1), M_BRASS)
    b((-3.8, -10.4, 1.6), (-1.4, -7.4, 1.9), D); b((1.9, -10.4, 1.6), (3.9, -7.4, 1.9), D)
    p.lathe(x, 1.6, [(y + .2 * s, y + 1 * s, 4.6 * s), (y + 1 * s, y + 3 * s, 2.8 * s), (y + 3 * s, y + 4 * s, 2.0 * s)], C, 8)


@prop('rain_oilskins')
def oilskins(p):
    """Three oilskin coats of a family on their pegs, the smallest last, still dripping. 38 wide, 30 high; for a wall (its back is the north side)."""
    p.box((-19, 24, -3.4), (19, 26.4, -2.2), W_WET)
    for x, s, r in ((-12.4, 1.12, OIL), (1.4, 1.0, OIL), (12.8, .66, OIL)):
        p.rod('z', (x, 24.8), -2.2, 1.6, .5, M_IRON); _coat(p, x, 23.4, s, r)


@prop('rain_boots')
def boots(p):
    """Two pairs of rubber boots, one of them full of water with a sprout in it. 17 wide, 10 high."""
    for x, z, h, m in ((-6, 0, 8.4, flat('10120e 20241c 343a2c 525a44 7c866a', gloss=.3)), (-2.4, .6, 8.4, flat('10120e 20241c 343a2c 525a44 7c866a', gloss=.3)), (3, 1.4, 5.2, flat(OIL, base=.4, gloss=.3)), (6, .4, 5.2, flat(OIL, base=.4, gloss=.3))):
        k = h / 8.4; p.box((x - 1.5 * k, 0, z - 1.6 * k), (x + 1.5 * k, 2.6 * k, z + 4 * k), m); p.box((x - 1.4 * k, 2.4 * k, z - 1.7 * k), (x + 1.4 * k, h, z + 1.5 * k), m); p.box((x - 1.6 * k, h - .9, z - 1.9 * k), (x + 1.6 * k, h, z + 1.7 * k), flat('8a8468 b4ae90 dcd8c0'))
    p.box((-.3 - 2.4, 8, .2), (-2.1, 10.6, .8), flat(LEAF)); p.box((-3.6, 10, 0), (-1.2, 10.9, 1.2), flat(LEAF))


# ------------------------------------------------------------------ light on the water
def _raft(p, cs, w=6.5, d=5, deco=None):
    p.box((-w, 0, -d), (w, .9, d), W_WET, off=3); p.box((-w + .6, -.6, -d + 1), (-w + 2, 0, d - 1), W_WET); p.box((w - 2, -.6, -d + 1), (w - .6, 0, d - 1), W_WET)
    for x, z, h, m in cs:
        p.lathe(x, z, [(.9, 1.5, 2.1), (1.5, 1.5 + h, 1.35)], m, 8); p.cube(x + .9, 1.4, z + .7, .9, h * .5, .8, m); p.box((x - .15, 1.5 + h, z - .15), (x + .15, 2.2 + h, z + .15), flat('140c08 281a12')); flame(p, x, 2 + h, z, 1.15)


@prop('rain_candles_a')
def candles_a(p):
    """Three wax candles on a scrap of board, afloat. 13 x 10, 10 high."""
    _raft(p, [(-3.6, 1.2, 4.6, WAX), (0, -1.6, 6.4, WAX), (3.4, 1.4, 3, WAX)])


@prop('rain_candles_b')
def candles_b(p):
    """One tall candle and paper flowers on a lid."""
    _raft(p, [(0, 0, 7.4, WAX)], 4.6, 4.6)
    for x, z, r in ((-3, 2.6, RED), (3, 2.2, YELP), (2.4, -2.8, PINK), (-2.6, -2.6, RED)): p.lathe(x, z, [(.9, 1.7, 1.3), (1.7, 2.3, .8)], flat(r), 8)


@prop('rain_candles_c')
def candles_c(p):
    """Two blue candles in half a coconut."""
    p.lathe(0, 0, [(-1, .4, 3.2), (.4, 1.6, 4.6), (1.6, 2.6, 5)], wood('1c100a 382214 5a3a22 80583a a67c56'), 8); p.lathe(0, 0, [(1.6, 2.4, 4.2)], flat('d8c8a8 f4ead2 ffffff'), 8)
    for x, h in ((-1.5, 4.4), (1.6, 2.8)): p.lathe(x, 0, [(2.2, 2.2 + h, 1.2)], WAXB, 8); flame(p, x, 2.5 + h, 0, 1.05)


@prop('rain_ship')
def ship(p):
    """Votive ship: the model a sailor's widow hung up in the chapel, all sails set, three cords going up. 34 long, 40 high; hangs, bow to the west."""
    H, B = wood('2a160c 4a2816 6e4022 965c32 bc8050'), wood('0e2e34 164a50 226c70 3c9490'); S = cloth(LINEN, 'y', 4, .16)
    for i, (a, b, y, z) in enumerate(((-11, 9, 4, 2.2), (-12.4, 11, 5.6, 3.1), (-13.6, 12.4, 7.2, 3.6))): p.box((a, y, -z), (b, y + 1.7, z), B if i == 0 else H)
    p.box((-14.6, 8.8, -3.4), (13, 9.7, 3.4), H); p.box((7.6, 9.6, -3.2), (13.2, 12.4, 3.2), H); p.box((7.2, 12.2, -3.5), (13.8, 12.9, 3.5), flat(GOLD)); p.box((-14.4, 9.6, -2.4), (-10, 11.2, 2.4), H); p.box((-11, 2.8, -.5), (10, 4.2, .5), H)
    for q in (-1, 1):
        for x in range(-8, 8, 3): p.box((x, 7.8, q * 3.5), (x + 1.2, 8.7, q * 3.8), flat('140c08 3a2010'))
    for z in (-1.9, 0, 1.9): p.box((13.2, 10.2, z - .6), (13.5, 11.4, z + .6), flat(YELP), light=6)
    p.rod('x', (11.6, 0), -20, -13, .4, H)
    for x, h, w in ((-8, 30, 4.4), (0, 34, 5.2), (8, 27, 3.8)):
        p.rod('y', (x, 0), 9.6, h, .5, H)
        for k, (y0, y1, f) in enumerate(((11.6, 18.6, 1.), (19.6, 25, .8), (26, h - 1.2, .58))):
            if y1 - y0 < 1.5: continue
            p.box((x - .9, y0, -w * f), (x - .1, y1, w * f), S); p.box((x - 1.5, y0 + 1, -w * f * .85), (x - .8, y1 - 1.2, w * f * .85), S); p.rod('z', (x, y1), -w * f - .8, w * f + .8, .3, H)
        p.box((x, h - .4, -.1), (x + 4.4, h + 1.4, .1), flat(RED))
    p.box((-13.6, 11.5, -.15), (-9, 17, .15), S, rot=('z', 22.5, (-11, 13, 0)))
    for x, y in ((-12, 10), (0, 34), (12, 12)): p.box((x - .12, y, -.12), (x + .12, 40, .12), flat(ROPE))


# ------------------------------------------------------------------ rain kept in glass
_WATER = ['7ab0c4 a4d0dc c8e6ec eaf8fa', '6aa898 94cab4 bce4cc e2f8e6', '3c7a4a 5e9e62 88c082 bcdca4', '3a5a22 567c30 7a9e44 a8c468', '2c3416 465022 646c30 8c9048']


def _carboy(k):
    def f(p):
        lv = 9 + k * 1.1; W = flat(_WATER[k], base=.46, mottle=.1, gloss=.2); G = glass(GLASSW, a0=26, a1=150, edge=90)
        p.lathe(0, 0, [(.8, 2.2, 4.4), (2.2, lv, 5), (lv, lv + .4, 4.6)], W, 8); p.lathe(0, 0, [(0, 1, 5), (1, 13.4, 5.6), (13.4, 15, 4.2), (15, 18, 1.9)], G, 8); p.lathe(0, 0, [(17.6, 19.4, 1.5)], wood('7a5228 a87a44 d0a468'), 8); p.box((-1.9, 16.2, -1.9), (1.9, 17, 1.9), flat(ROPE))
        n = k + 1
        def lab(d, w, h):
            d.rectangle((0, 0, w - 1, h - 1), fill=hx('f0e4c4'), outline=hx('8a6a3c'))
            for q in range(n): d.line((3 + q * 2, 3, 3 + q * 2, h - 4), fill=hx('5a2a18'))
        p.box((-3.6, 5, 5.55), (3.6, 9.6, 5.85), paper(PAPER), art={'south': lab})
        if k >= 2:
            for i in range(3 * k - 3): a = i * 2.4; p.box((3.2 * math.cos(a) - .4, 1.4, 3.2 * math.sin(a) - .4), (3.2 * math.cos(a) + .4, 3.6 + (i % 3) * 1.6, 3.2 * math.sin(a) + .4), flat(LEAF))
        if k == 4: p.box((-3.4, lv + .3, -1.6), (2.8, lv + .9, 2), flat(LEAF)); p.box((-1.2, lv + .9, -.8), (1, lv + 2.4, 1.2), flat('2a5a1c 4a8a2c 7ab844')); p.box((-1, lv + 2.2, .8), (-.3, lv + 3, 1.4), flat('1a1008 e8d048')); p.box((.2, lv + 2.2, .8), (.9, lv + 3, 1.4), flat('1a1008 e8d048'))
    f.__doc__ = f'Glass jar with the rain of year {k + 1}: from clear to green, with whatever lives in it. 11 wide, 19 high.'; return f


for _k in range(5): prop(f'rain_carboy_{_k}')(_carboy(_k))


@prop('rain_leechjar')
def leechjar(p):
    """Preserving jar with leeches, a linen lid tied over it. 9 wide, 12 high."""
    W = flat('6a8a86 94b0a8 bcd2c8 e2f0ea', mottle=.12, alpha=190); W.solid = True; L = flat('0a0808 1e1412 382420 5a4038', gloss=.4)
    p.lathe(0, 0, [(.6, 7.4, 3.6)], W, 8); p.lathe(0, 0, [(0, 9, 4.2), (9, 10, 3.6)], glass(GLASSW, a0=36, a1=180, edge=100), 8); p.lathe(0, 0, [(9.6, 10.8, 4)], cloth(LINEN, 'y', 2), 8); p.ring('y', (0, 0), 3.9, .5, 9.4, 10, flat(RED), 8)
    for x, y, z, w, h in ((-3.9, 2, 1, .7, 3), (3.4, 4, -1, .7, 2.6), (-1, 1, 3.5, 2.8, .8), (1, 5.4, 3.5, .8, 2.4), (-2, 6, -3.9, 2.4, .7), (0, .7, 0, 3, .8)): p.box((x, y, z), (x + w, y + h, z + .8), L)


# ------------------------------------------------------------------ things to mend, things to read
@prop('rain_pump')
def pump(p):
    """Cast-iron pitcher pump off its well, green paint, handle up, a bucket under the spout. 22 wide, 30 high."""
    p.box((-5, 0, -5), (5, 1.4, 5), M_GREEN); p.lathe(0, 0, [(1.4, 3, 3), (3, 15, 2.2), (15, 16.4, 3), (16.4, 21, 3.4), (21, 22.4, 2.8), (22.4, 24, 1.6)], M_GREEN, 8)
    p.box((2, 14.6, -1.2), (8.6, 16.6, 1.2), M_GREEN); p.box((7.4, 12.2, -1.3), (9.4, 15.4, 1.3), M_GREEN); p.rod('y', (0, 0), 23, 27.4, .5, M_STEEL); p.box((-4.4, 21.6, -.7), (-2.6, 27, .7), M_GREEN)
    p.box((-15, 26, -.7), (1, 27.6, .7), M_GREEN, rot=('z', 22.5, (-3.4, 26.8, 0))); p.lathe(8.4, 0, [(0, 6, 3.4), (6, 6.7, 3.8)], metal(STEEL, shine=.5), 8); p.lathe(8.4, 0, [(6.2, 6.9, 3)], flat('5f9ccc 8cc3e6 b5dff3'), 8)
    for i in range(6): a = i * math.pi / 3; p.cube(4 * math.cos(a), 1.3, 4 * math.sin(a), 1, .7, 1, M_IRON)


@prop('rain_hinges')
def hinges(p):
    """Board of everything he has mended: hinges, bolts, keys, a doorknob, each with its paper tag. 34 wide, 22 high; for a wall."""
    p.box((-17, 0, -1.4), (17, 22, 0), W_PALE, off=5); p.box((-17.6, 21.4, -1.6), (17.6, 22.8, .5), W_OAK); p.box((-17.6, -.8, -1.6), (17.6, .6, .5), W_OAK)
    tag = lambda x, y: (p.box((x - .1, y, .1), (x + .1, y + 1, .3), flat(ROPE)), p.box((x - 1, y - 1.6, .1), (x + 1, y, .35), paper(PAPER, (2, .7))))
    for i, x in enumerate((-13, -7.4, -1.8)):
        m = (M_BRASS, M_IRON, M_OLDBRASS)[i]; p.box((x - 2.2, 13, 0), (x - .3, 19.6, .7), m); p.box((x + .3, 13, 0), (x + 2.2, 19.6, .7), m); p.rod('y', (x, .7), 12.8, 19.8, .55, m)
        for q in (14, 16.2, 18.4): p.cube(x - 1.3, q, .8, .7, .7, .4, M_STEEL); p.cube(x + 1.3, q, .8, .7, .7, .4, M_STEEL)
        tag(x, 11.6)
    p.rod('z', (7, 16.4), 0, 2.4, 2, M_BRASS, 8); p.rod('z', (7, 16.4), 2.4, 3.4, 1.4, M_BRASS, 8); tag(7, 12.8); p.rod('z', (13, 16.4), 0, 2.4, 2, china(CHINA), 8); p.rod('z', (13, 16.4), 2.4, 3.2, 1.3, china(CHINA), 8); tag(13, 12.8)
    p.box((-14.8, 5.4, 0), (-6.6, 7, .8), M_IRON); p.box((-13, 4.6, .4), (-11.8, 7.8, 1.2), M_IRON); p.box((-9.2, 4.6, .4), (-8, 7.8, 1.2), M_IRON); p.box((-11, 6.4, .8), (-10, 8.6, 1.6), M_STEEL); tag(-11, 3.4)
    for i, x in enumerate((-3, .4, 3.8)):
        m = (M_BRASS, M_IRON, M_COPPER)[i]; p.ring('z', (x, 8), 1.4, .5, .1, .7, m, 8); p.box((x - .35, 2.4, .1), (x + .35, 6.8, .7), m); p.box((x + .2, 2.4, .1), (x + 1.4, 3, .7), m); p.box((x + .2, 3.6, .1), (x + 1.1, 4.2, .7), m)
    p.box((8.2, 3.2, 0), (12.8, 7.2, 1.6), M_OLDBRASS); p.ring('z', (10.5, 7.2), 1.9, .5, .4, 1.1, M_STEEL, 8, only=(1, 2, 3)); p.box((10.1, 4.4, 1.6), (10.9, 6, 1.75), flat('140c08 2a1a10')); tag(14.8, 5.6)


@prop('rain_book', d=3)
def book(p):
    """The English encyclopaedia, open on the floor at the letter L: a lion, and a captive balloon. 30 wide, 21 deep, 3 high; read from the south."""
    p.box((-15.4, 0, -10.6), (15.4, .7, 10.6), leather(LRED)); P = paper(VELLUM, None, .74)
    def lion(d, w, h):
        o = hx('8a4a14'); y = hx('d89a34'); d.rectangle((4, 4, w - 7, h * .62), outline=hx('6f4a24')); cx, cy = w * .34, h * .33
        d.ellipse((cx + 4, cy - 1, cx + 26, cy + 11), fill=y)
        for x in (cx + 6, cx + 11, cx + 19, cx + 24): d.rectangle((x, cy + 9, x + 2, cy + 17), fill=y)
        d.line((cx + 26, cy + 2, cx + 32, cy - 6), fill=y, width=1); d.ellipse((cx + 31, cy - 9, cx + 34, cy - 6), fill=o); d.ellipse((cx - 8, cy - 9, cx + 8, cy + 8), fill=o); d.ellipse((cx - 5, cy - 6, cx + 5, cy + 5), fill=y)
        for x in (cx - 3, cx + 2): d.point((x, cy - 1), fill=hx('1a0c06')); d.point((x + 1, cy - 1), fill=hx('1a0c06'))
        d.line((cx - 2, cy + 3, cx + 2, cy + 3), fill=hx('1a0c06')); d.line((6, h * .58, w - 9, h * .58), fill=hx('5a8a3a'), width=2)
        for i in range(6): d.line((5, h * .7 + i * 3, w - 8 - (i % 3) * 5, h * .7 + i * 3), fill=hx('4a3420'))
    def ball(d, w, h):
        d.rectangle((6, 4, w - 5, h * .7), outline=hx('6f4a24')); cx, cy = w * .52, h * .28
        for x in range(-13, 14):
            q = int(math.sqrt(max(0, 169 - x * x))); d.line((cx + x, cy - q, cx + x, cy + q), fill=hx(('c03028', 'f0e6c8')[int((x + 13) // 5.4) % 2]))
        d.line((cx - 8, cy + 10, cx - 3, cy + 19), fill=hx('4a3420')); d.line((cx + 8, cy + 10, cx + 3, cy + 19), fill=hx('4a3420')); d.rectangle((cx - 4, cy + 19, cx + 4, cy + 24), fill=hx('9a6a30'))
        for i in range(5): d.line((7, h * .77 + i * 3, w - 6 - (i % 2) * 7, h * .77 + i * 3), fill=hx('4a3420'))
    p.box((-14.6, .7, -9.8), (-.2, 2.2, 9.8), pages(), art={'up': lion}); p.box((.2, .7, -9.8), (14.6, 2.6, 9.8), pages(), art={'up': ball}); p.box((-13.8, 2.2, -9.4), (-.2, 2.35, 9.4), P, art={'up': lion}); p.box((.2, 2.6, -9.4), (13.8, 2.75, 9.4), P, art={'up': ball}); p.box((-.5, 1, -10.2), (.5, 1.9, 13), flat(RED))


@prop('rain_paperboat')
def paperboat(p):
    """Boat folded out of an old newspaper. 15 long, 8 high; its keel lies 1 below the water line."""
    P = paper('8a7a5a b8a884 dcd0b0 f0e8d0 fffaf0', (2, .75)); p.box((-4.6, 0, -1.7), (4.6, 2.8, 1.7), P)
    for q in (1, -1): p.box((-5.6, .2, q * 1.7 - .25), (5.6, 3.6, q * 1.7 + .25), P, rot=('x', q * 22.5, (0, .4, q * 1.7))); p.box((q * 3.4, .6, -1.4), (q * 7.4, 2.9, 1.4), P, rot=('z', q * 22.5, (q * 4.4, 1, 0)))
    p.box((-2.7, 1.4, -.35), (2.7, 6.8, .35), P, rot=('z', 45, (0, 4, 0)))


@prop('rain_weatherhouse')
def weatherhouse(p):
    """Little weather house: the man with the umbrella has stood outside for four years, the woman for fine weather sits in the dark door. 18 wide, 22 high, 10 deep."""
    p.box((-9, 0, -4), (9, 1.4, 5), W_OAK); p.box((-7.4, 1.4, -3.4), (7.4, 11, 0), W_PALE, off=2); K = flat('0e0806 1c100a 2c1a10')
    for x in (-4, 4): p.box((x - 2.3, 1.4, -.1), (x + 2.3, 8, .15), K); p.box((x - 2.9, 1.4, 0), (x - 2.2, 8.6, .8), W_MAHOG); p.box((x + 2.2, 1.4, 0), (x + 2.9, 8.6, .8), W_MAHOG); p.box((x - 2.9, 8, 0), (x + 2.9, 9, .8), W_MAHOG)
    for q in (1, -1): p.box((q * 5 - 6.6, 13, -5), (q * 5 + 6.6, 14.2, 3), wood('4a1410 74241c 9c3a2c c25a44', plank=2), rot=('z', -q * 45, (q * 5, 13.6, -1)))
    p.box((-4, 10.6, -3.2), (4, 14.4, -.4), W_PALE); p.box((-2.2, 14, -3.2), (2.2, 17, -.4), W_PALE); p.rod('z', (0, 13), -.4, .4, 1.8, china(CHINA), 8); p.box((-.2, 12.6, .4), (.2, 14.4, .6), flat(RED))
    p.box((-.6, 2.4, 0), (.6, 9, .5), china(CHINA)); p.box((-.2, 3, .5), (.2, 5.6, .7), flat(RED)); p.box((-6, 1.4, 1.6), (6, 1.9, 2.4), M_BRASS)
    B, F_ = flat('1a2450 2a3a76 41589e 6a86c4'), flat('8a5238 c08058 e4ac80 f8d0a8'); p.box((-5, 1.6, 2), (-3, 5.6, 4), B); p.box((-4.7, 5.6, 2.3), (-3.3, 7.2, 3.7), F_); p.box((-5.2, 7, 1.8), (-2.8, 7.7, 4.2), flat(LBLACK)); p.box((-2.9, 3.4, 2.8), (-2.6, 9.6, 3.1), M_IRON); p.lathe(-2.8, 3, [(9.2, 9.8, 2.8), (9.8, 10.6, 1.9), (10.6, 11.2, .8)], cloth(LBLACK, 'y', 2), 8)
    p.box((3.2, 1.6, -2.6), (4.8, 4.8, -1), flat(ROSE)); p.box((3.5, 4.8, -2.4), (4.5, 6, -1.4), F_)


@prop('rain_pail')
def pail(p):
    """Tin pail under a leak, full, a ring on the water where the last drop fell. 11 wide, 12 high."""
    T = metal(STEEL, shine=.55, base=.42); p.lathe(0, 0, [(0, 3, 3.6), (3, 6.4, 4.2), (6.4, 9.4, 4.7), (9.4, 10.2, 5.1)], T, 8); p.lathe(0, 0, [(8.8, 9.5, 4.2)], flat('4a7a9a 7aaac4 a8d0e0 dff2f8', gloss=.3), 8); p.ring('y', (.5, .3), 2.2, .45, 9.4, 9.65, flat('c8e6f0 f4fcff'), 8)
    for q in (1, -1): p.box((q * 4.9 - .4, 8.6, -.5), (q * 4.9 + .4, 10.8, .5), M_IRON)
    p.box((-5, 10.2, 3.2), (5, 10.7, 3.7), M_IRON)


@prop('rain_basin')
def basin(p):
    """White enamel basin with a blue rim, full to the edge. 15 wide, 6 high."""
    W = china(CHINA); p.lathe(0, 0, [(0, 1, 4.2), (1, 2.6, 5.4), (2.6, 4.4, 6.5), (4.4, 5.2, 7.3)], W, 8); p.lathe(0, 0, [(5.1, 5.5, 7.5)], flat(BLUE, gloss=.3), 8); p.lathe(0, 0, [(4.9, 5.65, 6.3)], flat('4a7a9a 7aaac4 a8d0e0 dff2f8', gloss=.3), 8); p.ring('y', (-1, .8), 2.6, .5, 5.6, 5.8, flat('c8e6f0 f4fcff'), 8)


@prop('rain_bowls')
def bowls(p):
    """Forty tin bowls in piles, a ladle, one spoon for all. 26 wide, 12 high."""
    T = metal('2b303c 474f5d 69727f 8e98a3 b1bac2 dfe6ea', shine=.6, patina='1c3a78 2c5bbd 5487d8 8cb4ea')
    for x, z, n in ((-8.4, 0, 9), (-.6, -1.6, 12), (7.6, .6, 6)):
        for i in range(n): p.lathe(x + (i % 3 - 1) * .3, z + (i % 2) * .3, [(i * .85, i * .85 + .55, 3.3 if i % 2 else 3.7)], T, 8)
        p.ring('y', (x, z), 3.9, .5, n * .85, n * .85 + 1, T, 8)
    p.box((2, 0, 4), (12, .7, 5), W_OAK); p.lathe(1.6, 4.5, [(0, 1.4, 1.7)], T, 8)


@prop('rain_tins')
def tins(p):
    """Pyramid of ham tins, all the same tin. 27 wide, 26 high."""
    def fn(c):
        y = (c.W[..., 1] % 6.4); lab = (y > 1) & (y < 5.4); th = np.arctan2(c.W[..., 2] - c.ctr[2], c.W[..., 0] - c.ctr[0]); pig = lab & (np.abs(th - 1.57) < .55) & (y > 2.2) & (y < 4.4)
        return np.where(lab, .55 + .2 * np.cos(th - 1.2), .5 + .4 * np.cos(th - 1.9)), np.where(pig, 2, np.where(lab, 1, 0))
    M = Mat([STEEL, '4a0b14 851522 bf2430 e34b42', '9c5a60 da8596 f9cdcd ffe9e4'], fn, bev=.8, dith=.1)
    for r in range(4):
        for i in range(4 - r): x = (i - (3 - r) / 2) * 6.7; p.rod('y', (x, (i % 2) * .5), r * 6.4, r * 6.4 + 6.2, 3.1, M, 8)


# ------------------------------------------------------------------ what grows on things and out of them
@prop('rain_fungus')
def fungus(p):
    """Saffron growth of the wet years: shelves and cups out of one crack. 14 wide, 12 high; its back (north) sits on a wall, a machine, a coat."""
    S, U = flat(SAFF, mottle=.25, scale=1.4, gloss=.15), flat('8a4a14 c07c30 e6b060 fbe0a4', mottle=.2)
    for x, y, r in ((-2.6, 8.4, 3.4), (2.8, 6.2, 4.1), (-3.6, 4, 2.9), (.6, 1.8, 3.2), (4.8, 10, 2.1), (-.4, 10.8, 1.7)): p.box((x - r, y, 0), (x + r, y + .8, r * .62), S); p.box((x - r * .7, y, 0), (x + r * .7, y + .9, r), S); p.box((x - r * .6, y - .7, 0), (x + r * .6, y, r * .6), U)
    for x, y in ((-6, 6.6), (6.4, 3), (-1.4, 6.4), (5.6, 7.8)): p.cube(x, y, .7, 1.1, 1, 1.3, S)


@prop('rain_cups')
def cups(p):
    """The same growth on a flat place: a group of saffron cups. 13 wide, 8 high."""
    S, U = flat(SAFF, mottle=.25, scale=1.4, gloss=.15), flat('8a4a14 c07c30 e6b060 fbe0a4', mottle=.2)
    for x, z, h, r in ((-3.6, .6, 4.6, 2.3), (.6, -2, 6.6, 2.7), (3.6, 1.6, 3.4, 2), (-.6, 3.2, 2.2, 1.6), (-5.4, -2.6, 2, 1.4), (5.4, -2.4, 4.6, 1.5)): p.rod('y', (x, z), 0, h, r * .3, U); p.lathe(x, z, [(h - .9, h, r * .62), (h, h + .9, r)], S, 8); p.lathe(x, z, [(h + .6, h + 1, r * .6)], U, 8)


def _lily(p, x, y, z, h, a=0, s=1.):
    """Red lily on its stem: six petals bent back, long stamens, narrow leaves."""
    G, R_, C = flat('12371f 1d5a2c 318040 55a852'), flat('5a0a14 9a1420 d02a28 f0503c ff8c6c', mottle=.2), flat(YELP); p.box((x - .3, y, z - .3), (x + .3, y + h, z + .3), G)
    for i in range(3): p.box((x - .4, y + h * (.2 + .2 * i), z), (x + .4, y + h * (.2 + .2 * i) + .5, z + 4.6 * s), G, rot=('y', (0, 45, -45)[i], (x, y, z))) if i else p.box((x - 4.4 * s, y + h * .3, z - .4), (x + 3.8 * s, y + h * .3 + .4, z + .4), G)
    with p.at(x, y + h, z, 'y', a):
        p.box((-.9 * s, 0, -.9 * s), (.9 * s, 1.8 * s, .9 * s), R_)
        for ax, q in (('x', 1), ('x', -1), ('z', 1), ('z', -1)):
            if ax == 'x': p.box((q * .5 * s, 1.4 * s, -.8 * s), (q * 4.2 * s, 2 * s, .8 * s), R_); p.box((q * 3.8 * s, .6 * s, -.6 * s), (q * 4.8 * s, 1.7 * s, .6 * s), R_)
            else: p.box((-.8 * s, 1.5 * s, q * .5 * s), (.8 * s, 2.1 * s, q * 4.2 * s), R_); p.box((-.6 * s, .7 * s, q * 3.8 * s), (.6 * s, 1.8 * s, q * 4.8 * s), R_)
        for dx, dz in ((.5, .5), (-.5, .4), (0, -.5)): p.box((dx * s - .15, 1.8 * s, dz * s - .15), (dx * s + .15, 4 * s, dz * s + .15), C)


@prop('rain_lilies')
def lilies(p):
    """Clump of five red lilies. 18 wide, 19 high."""
    for x, z, h, a in ((-4, 1, 13, 0), (.6, -3, 16, 45), (4.4, 2, 11, 45), (-1, 4, 8, 0), (-6, -4, 9, 45)): _lily(p, x, 0, z, h, a, .9)


@prop('rain_horse')
def horse(p):
    """Skeleton of a horse in the mud, head to the west, red lilies grown up through its ribs. 47 long, 22 high, 18 deep."""
    for i in range(12): x = -7 + i * 1.75; p.cube(x, 10.4 + .5 * math.sin(i / 2.2), 0, 1.4, 1.7, 1.6, BONE); p.box((x - .3, 11.8, -.3), (x + .3, 13.4 - abs(i - 4) * .12, .3), BONE)
    for i in range(7):
        x = -6.2 + i * 2.1; r = 6.4 - abs(i - 2.6) * .45
        for q in (1, -1): p.box((x - .35, 9.2, q * .8), (x + .35, 10.8, q * (r - .8)), BONE); p.box((x - .35, 3.6, q * (r - 1.1)), (x + .35, 10, q * r), BONE); p.box((x - .3, .6, q * (r - 2.2)), (x + .3, 4, q * (r - 1.1)), BONE)
    for i, (x, y) in enumerate(((-9, 11), (-10.8, 11.8), (-12.4, 12.9), (-13.8, 14.2))): p.cube(x, y, 0, 1.7, 1.9, 1.7, BONE)
    p.box((-23.4, 11.4, -1.5), (-14.6, 14.6, 1.5), BONE); p.box((-18.6, 13.8, -2.2), (-14, 17.4, 2.2), BONE); p.box((-23.6, 10.6, -1.1), (-19, 11.6, 1.1), BONE); p.box((-21.6, 9, -1.2), (-15, 10.4, 1.2), BONE, rot=('z', -22.5, (-15.4, 10.6, 0)))
    ink = flat('0c0806 1a100c 2a1a14')
    for q in (1, -1): p.box((-17.4, 14.8, q * 2.15), (-15.8, 16.4, q * 2.35), ink)
    for x in range(-23, -19): p.box((x + .1, 10.2, -.9), (x + .8, 10.8, .9), flat('b8a47c f4e9cf'))
    p.box((12.6, 7.4, -4.4), (16.6, 11.4, -2.6), BONE); p.box((12.6, 7.4, 2.6), (16.6, 11.4, 4.4), BONE); p.box((13, 9.6, -3), (16, 11, 3), BONE)
    for i in range(5): p.cube(17.4 + i * 1.3, 9.6 - i * 1.7, .4 * i, 1.1, 1.1, 1.1, BONE)
    for x0, x1, y, z in ((-6, 1.6, .4, 7.4), (1, 7.6, .2, 8.2), (12, 19, .4, 6.6), (16, 22.4, .2, 5), (-5, 2.4, .3, -7.8), (9.6, 17, .3, -7)): p.box((x0, y, z - .6), (x1, y + 1.2, z + .6), BONE); p.box((x0 - .6, y - .2, z - 1), (x0 + .8, y + 1.6, z + 1), BONE); p.box((x1 - .8, y - .2, z - 1), (x1 + .6, y + 1.6, z + 1), BONE)
    for x, z, h, a in ((-3.6, 0, 15, 0), (1.4, 1.6, 17.6, 45), (5.2, -1.4, 13, 0), (9.8, 2.4, 11, 45), (-9.4, 4.4, 9, 45), (15, -5.8, 9, 0), (-13.6, -4, 8, 0), (-19.4, 3.6, 10, 45), (20, 3, 8, 45)): _lily(p, x, 0, z, h, a, .95)


if __name__ == '__main__':
    import sys
    build(sys.argv[1:] or None)
