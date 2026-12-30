"""Things that exist only in the founding village: the memory machine, the rusted armour, a dugout, looms, nets, cradles.
Same modelling space as props_a: x and z centred on 0, y up from the floor, 16 units = 1 metre, front to the south.
build() writes them into the resource pack; furn.prop(c, x, y, z, 'vil_...', size) places them."""
import math

import numpy as np

from .props_a import *
from .props_a import _script, _small_bird, _bars, _n

VIL = {}
W_RAW = wood('4a3018 6e4a28 96693c bd8d56 dcb47c f0d4a4', knots=2)            # rough poles and boards of the founders
W_OLD = wood('2e2218 4a3826 6c5640 8e7658 ae9878 cbb898')
CANE = wood('6a5420 957a34 bd9f50 dcc478 f2e2a4')
STRAW = wicker('7a5c20 a8842f cda84c e8cb78 f8e6a8', 2)
BONE = flat('6a5a40 9c8a68 c8b890 e6dcba f8f2de', mottle=.25, scale=1.5)
M_RUST = metal('24120c 47281a 6e4028 965a34 ba7c4c', patina='1a1614 34302e 54504c 7c766e', shine=.3, base=.46)
MUDC = flat('5a3e2a 7c5a3e 9c7654 b8946c', mottle=.3, scale=1.4)


def prop(name, d=2, **k):
    def dec(fn): VIL[name] = (fn, d, k); return fn
    return dec


def build(names=None):
    for n in names or VIL: fn, d, k = VIL[n]; p = Prop(n, d, **k); fn(p); p.write()


def cord(p, a, b, r=.3, m=None, n=1):
    """Straight cord in a plane x = const or z = const from a to b, as short upright or level pieces."""
    m = m or flat(ROPE); k = max(1, int(np.ceil(max(abs(q - s) for q, s in zip(a, b)) / 1.6)))
    for i in range(k):
        s, t = (np.array(a) + (np.array(b) - np.array(a)) * q / k for q in (i, i + 1)); lo, hi = np.minimum(s, t) - r, np.maximum(s, t) + r
        p.box(lo, hi, m)


@prop('vil_goat_bell')
def goat_bell(p):
    """Goat bell of beaten brass on a leather strap. 7 wide, 15 high; hangs by the strap."""
    p.lathe(0, 0, [(0, 1, 3.3), (1, 3.4, 2.9), (3.4, 5.6, 2.4), (5.6, 6.8, 1.6)], M_OLDBRASS, 8); p.box((-.4, -1.2, -.4), (.4, 1, .4), M_IRON); p.box((-.8, -1.8, -.8), (.8, -.6, .8), M_IRON)
    p.box((-1.1, 6.6, -.4), (1.1, 7.6, .4), M_OLDBRASS); L = leather(LEATH, 'dda468')
    p.box((-1.9, 7.2, -.5), (-1.3, 13, .5), L); p.box((1.3, 7.2, -.5), (1.9, 13, .5), L); p.box((-1.9, 12.8, -.5), (1.9, 13.6, .5), L); p.box((-1.4, 6.9, -.5), (1.4, 7.4, .5), L)


@prop('vil_memory_machine')
def memory_machine(p):
    """The memory machine: a turning index of cards on an axle between two posts, worked by a crank, card boxes below. 34 wide, 24 deep, 44 high."""
    for s in (1, -1):
        p.box((s * 12 - 1, 1.4, -1.6), (s * 12 + 1, 34, 1.6), W_RAW); p.box((s * 12 - 1.3, 0, -9), (s * 12 + 1.3, 1.8, 9), W_RAW)
        for q in (1, -1): p.box((s * 12 - .6, .6, q * 7.4 - .7), (s * 12 + .6, 11, q * 7.4 + .7), W_OLD, rot=('x', -q * 45, (s * 12, 2, q * 6.4)))
        p.rod('x', (27, 0), s * 10.6 - .5, s * 10.6 + .5, 1.8, M_BRASS, 8)
    p.box((-12, 4, -1), (12, 5.6, 1), W_RAW); p.rod('x', (27, 0), -13.6, 15, .8, M_IRON)
    p.box((14.4, 26.4, -.7), (15.4, 33.6, .7), M_IRON); p.rod('x', (33.4, 0), 15, 19, 1, W_WALNUT, 2)                       # crank
    ck = paper(PAPER, (4, .55)); alt = [ck, paper(VELLUM, (4, .6)), paper('8a7a5c b5a582 d8ccaa ece4cc faf6e8', (4, .5))]
    for a in range(16):                                                                                                        # sixteen leaves round the drum
        with p.at(0, 27, 0, 'x', a * 22.5): p.box((-8.4, 5.4, -.22), (8.4, 14.6, .22), alt[a % 3]); p.box((-9, 3.6, -.4), (9, 5.6, .4), W_OLD)
    for x in (-9.2, 9.2): p.ring('x', (27, 0), 5.6, 1, x - .5, x + .5, W_OAK, 16)
    p.box((-10.2, 34.2, 5), (10.2, 35.2, 5.8), M_BRASS); p.box((-10.2, 24, 13.6), (-9.6, 35, 14.2), M_BRASS); p.box((9.6, 24, 13.6), (10.2, 35, 14.2), M_BRASS)   # reading frame
    p.box((-10.2, 34.4, 5), (-9.6, 35, 14.2), M_BRASS); p.box((9.6, 34.4, 5), (10.2, 35, 14.2), M_BRASS); p.box((-10.2, 23.6, 13.4), (10.2, 24.4, 14.4), M_BRASS); p.box((-10.2, 34.4, 13.4), (10.2, 35.2, 14.4), M_BRASS)
    p.box((-9.4, 24.4, 13.5), (9.4, 34.4, 13.9), paper('c8b88a e2d6b0 f4ecd0 fffaea'))                                          # the card it is stuck on
    for i, (x, h) in enumerate(((-7.4, 7), (0, 8.4), (7.2, 6))):                                                               # boxes with the other thirteen thousand
        p.box((x - 3.2, 5.6, -5.4), (x + 3.2, 5.6 + h - 1.6, 5.4), W_OAK); p.box((x - 2.8, 5.8, -5), (x + 2.8, 5.6 + h, 5), pages()); p.box((x - 1.4, 7, 5.4), (x + 1.4, 8.4, 5.7), M_BRASS)


@prop('vil_armour')
def armour(p):
    """Armour of the fifteenth century, all one piece of rust, sitting on nothing but itself; the breastplate stands open and somebody is still inside. 22 wide, 20 deep, 33 high."""
    M = M_RUST
    for s in (1, -1):
        p.box((s * 1 - (0 if s > 0 else 3.6), 0, -.6), (s * 1 + (3.6 if s > 0 else 0), 1.8, 5), M); p.box((s * 1.4, 0, 4.6), (s * 3.8, 1.2, 6.8), M)       # feet, legs
        p.rod('y', (s * 2.8, .8), 1.6, 7, 1.7, M, 8); p.cube(s * 2.8, 6.4, 1.2, 3.8, 2.4, 3.8, M); p.rod('y', (s * 2.8, .6), 8.6, 13.4, 2.1, M, 8)
        p.box((s * .5, 12.6, -2.6), (s * 5.6, 15.2, 3), M); p.box((s * .7, 11.2, -2.2), (s * 6, 13, 2.6), M)                                          # skirt plates
        p.box((s * 4.8, 21.4, -2.6), (s * 8.6, 24.8, 2.6), M); p.box((s * 5.4, 24.6, -2), (s * 8, 25.6, 2), M); p.box((s * 5.6, 19.6, -2.2), (s * 9, 21.6, 2.2), M)   # shoulders
        p.rod('y', (s * 7.4, 0), 15.6, 20, 1.5, M, 8); p.cube(s * 7.6, 14, .4, 3.4, 2.4, 3.4, M)
    p.box((-9, 9.6, -.4), (-6.2, 14.4, 2.4), M); p.box((6, 9.8, 0), (9, 14.4, 3), M); p.box((-9.2, 7.8, -.2), (-6, 9.8, 2.6), M); p.box((6, 8, .2), (9.2, 10, 3.2), M)     # forearms, gauntlets
    p.box((-5, 14.8, -3.4), (5, 24.6, -2.4), M); p.box((-5.4, 14.8, -3), (-4.4, 24, 1.4), M); p.box((4.4, 14.8, -3), (5.4, 24, 1.4), M); p.box((-4.6, 14.6, -3), (4.6, 15.6, 2), M)
    for i in range(5): y = 16.4 + i * 1.6; p.box((-3.6 + i * .1, y, -1.2), (3.6 - i * .1, y + .8, 1), BONE); p.box((-3.4, y + .1, -.8), (3.4, y + .7, 1.3), BONE)         # ribs
    p.box((-.6, 15.4, -1.8), (.6, 26, -.4), BONE); p.box((-.5, 16.4, .9), (.5, 23.4, 1.5), BONE); p.box((-4.2, 23.8, -1), (4.2, 24.6, .6), BONE)
    with p.at(5.2, 0, 1.6, 'y', -67.5): p.box((0, 15.2, -.2), (9.4, 23.6, .8), M); p.box((1, 16.4, .8), (8.4, 22.4, 1.7), M); p.box((4, 15.4, 1.6), (5.2, 23, 2.2), M)       # the breastplate, swung open
    p.box((-2.4, 26, -2), (2.4, 29.6, 2), BONE); p.box((-1.8, 24.9, -.4), (1.8, 26.4, 2), BONE)                                                                         # skull
    ink = flat('0c0806 1a100c 261812')
    for s in (1, -1): p.box((s * .5, 27.4, 1.9), (s * 1.7, 28.7, 2.2), ink)
    p.box((-.3, 26.5, 1.9), (.3, 27.2, 2.15), ink); p.box((-1.4, 25.6, 1.95), (1.4, 25.9, 2.1), ink)
    p.box((-3.2, 29.2, -3), (3.2, 31.6, 2.8), M); p.box((-3.4, 24.8, -3.2), (3.4, 29.4, -1.6), M); p.box((-3.4, 25.6, -2.8), (-2.5, 29.4, 1.6), M); p.box((2.5, 25.6, -2.8), (3.4, 29.4, 1.6), M)
    p.box((-2.2, 31.4, -2.2), (2.2, 32.4, 2), M); p.box((-.4, 32.2, -2.8), (.4, 33, 2.4), M); p.box((-3.5, 30.2, 2.4), (3.5, 32.4, 3.6), M, rot=('x', -22.5, (0, 31, 2.6)))       # helmet, visor up


@prop('vil_locket', d=4)
def locket(p):
    """Copper locket on its chain, open on a rag: a woman's curl inside. 14 wide, 12 deep, 3 high."""
    p.box((-7, 0, -5.4), (7, .5, 5.4), cloth(LINEN, 'x', 3)); p.box((-6, .5, -4.4), (6.4, .7, 4.8), cloth(LINEN, 'z', 3))
    for x, a in ((-2.4, 0), (2.4, 0)):
        p.rod('y', (x, 0), .7, 1.5, 2.3, M_COPPER, 8); p.ring('y', (x, 0), 2.35, .5, 1.4, 1.9, M_COPPER, 8)
    p.box((-.3, .9, -.8), (.3, 1.7, .8), M_BRASS); H = Mat('1a0c06 3c1c0e 6a3518 9c5a2a c88848', lambda c: .4 + .4 * ((c.i + c.j) % 3 == 0))
    p.ring('y', (-2.4, 0), 1.5, .5, 1.5, 1.95, H, 8); p.box((-3, 1.5, -.5), (-1.8, 1.9, .4), H); p.box((-1.6, 1.5, .2), (-.9, 1.8, 1.4), H)
    p.rod('y', (2.4, 0), 1.5, 1.6, 1.7, paper(VELLUM, (3, .7)), 8)
    for x, z in ((3.6, 2.6), (4.6, 3.3), (5.4, 2.7), (5.7, 1.6), (5.2, .5), (5.7, -.6), (5.3, -1.8), (4.4, -2.6), (3.2, -3)): p.cube(x, .7, z, .9, .4, .55, M_COPPER)


_STR = ['4a0b14 851522 bf2430 e34b42 f58a6c', 'a45c0c dc9414 fbc824 ffe75a', '0e3a4a 14606c 1f8c90 4cb8b4 9adcd2', LINEN, '2a1030 4a1c4c 74306c a24c8a cf80ac']


def _stripes(axis, seq='0001300020003000410', w=1.1, fold=.1):
    """Woven cloth in bands across `axis`."""
    k = 'xyz'.index(axis)
    def fn(c):
        q = np.floor((c.W[..., k] + 40) / w).astype(int) % len(seq); r = np.array([int(s) for s in seq])[q]
        return .6 + .1 * ((c.i + c.j) % 2) - .08 * (c.j % 3 == 0) + fold * np.sin(c.W.sum(-1) * .9), r
    return Mat(_STR, fn, bev=.5, form=.25)


@prop('vil_loom')
def loom(p):
    """Upright hammock loom with half a hammock on it, shuttle resting in the shed, balls of yarn at its foot. 40 wide, 16 deep, 38 high; the weaver sits to the south."""
    for s in (1, -1): p.box((s * 17 - 1.2, 0, -1.4), (s * 17 + 1.2, 37, 1.4), W_RAW); p.box((s * 17 - 1.4, 0, -7), (s * 17 + 1.4, 1.8, 7), W_RAW); p.box((s * 17 - .7, 1.4, 1), (s * 17 + .7, 12, 2.4), W_OLD, rot=('x', -22.5, (s * 17, 2, 4)))
    p.rod('x', (34.6, 0), -20, 20, 1.3, W_RAW, 8); p.rod('x', (6, 0), -18.6, 18.6, 1.9, _stripes('x'), 8); p.rod('x', (6, 0), -20, 20, 1.1, W_RAW)
    p.plane('z', .3, (-14, 18), (14, 34), lambda d, w, h: [d.line((x, 0, x, h), fill=hx(('ecd8a8', 'fbfaf6', 'd2b57c')[x % 3])) for x in range(0, w, 2)])
    p.box((-14, 7, 0), (14, 19.4, .7), _stripes('x')); p.box((-14, 19.2, -.1), (14, 20, .9), W_OAK)                             # cloth and beater
    p.rod('x', (25, 1), -16, 16, .6, W_OLD); p.rod('x', (28, -.6), -16, 16, .6, W_OLD)                                          # heddle rods
    for x in range(-13, 14, 2): p.box((x - .1, 21, .6), (x + .1, 25, .9), flat(LINEN))
    p.box((-3, 20.2, .9), (5, 21.6, 2.5), W_OAK); p.box((-1.6, 20.5, 1.2), (3.6, 21.9, 2.2), flat(RED))                           # shuttle
    for x, z, r, m in ((-11, 4.6, 2.2, 0), (-6.6, 5.4, 1.8, 1), (9.4, 4.8, 2.1, 2), (13, 6, 1.6, 3)): p.ball(x, r, z, r, Mat(_STR[m], lambda c: .55 + .2 * ((c.i + c.j) % 3 == 0) - .14 * ((c.i - c.j) % 4 == 0)), 3)
    p.box((-14, 6.4, -1), (14, 7.2, 1), _stripes('x'))


@prop('vil_cradle')
def cradle(p):
    """New wicker cradle hanging from one ring by four cords, a child asleep in it, a red thread against the evil eye. 24 wide, 13 deep, 40 high; hangs."""
    K = wicker('7a5a28 a8803e cfa65c ecc988 fbe6b8'); p.box((-10, 0, -4.6), (10, 1, 4.6), K)
    for i, (a, b) in enumerate(((0, .8), (.7, 3))):
        for s in (1, -1): p.box((-10.6 - a, b, s * (4.6 + a)), (10.6 + a, b + 2.4, s * (5.4 + a)), K); p.box((s * (10 + a), b, -4.6 - a), (s * (10.8 + a), b + 2.4 + (i * 1.2), 4.6 + a), K)
    p.box((-11.8, 5.2, 5), (11.8, 6, 6.4), K); p.box((-11.8, 5.2, -6.4), (11.8, 6, -5), K); p.box((-12, 5.6, -5.6), (-10.6, 9.6, 5.6), K); p.box((-11.8, 9, -4.4), (-7.4, 10, 4.4), K)
    p.box((-9.6, 1, -4.4), (9.6, 3.4, 4.4), cloth(LINEN, 'x', 3)); p.box((-4.4, 3.2, -4), (9.4, 5.2, 4), cloth('2f4d86 4d78b8 77a6dc a8cdf0 d8edfb', 'z', 3)); p.box((-2.6, 5, -2.8), (7, 6.4, 2.8), cloth('2f4d86 4d78b8 77a6dc a8cdf0 d8edfb', 'z', 3))
    p.box((-4.8, 4.4, -4.1), (-3.6, 5.6, 4.1), cloth(LINEN, 'z', 2)); p.box((-9.4, 3.2, -3.4), (-5.2, 4.2, 3.4), cloth(LINEN, 'x', 2))
    def face(d, w, h):
        for x in (w // 2 - 2, w // 2 + 1): d.line((x, h // 2, x + 1, h // 2), fill=hx('5a2c18'))
        d.point((w // 2, h - 2), hx('c05a50')); d.point((1, h - 3), hx('e89a84')); d.point((w - 2, h - 3), hx('e89a84'))
    with p.at(-6.8, 4, 0, 'y', 90): p.box((-1.7, 0, -1.7), (1.7, 3, 1.6), flat('6a3424 95553a be7c54 dda078'), art={'up': face}); p.box((-1.85, .2, -2), (1.85, 3.15, -1), flat('120c10 2a1a16 40281e'))
    p.box((-9.6, 9.8, 4.4), (-9.2, 13, 4.7), flat(RED)); p.cube(-9.4, 8.6, 4.7, 1, 1.2, 1, flat(RED))
    p.ring('z', (0, 38.6), 1.4, .5, -.3, .3, M_IRON)


@prop('vil_syrup')
def syrup(p):
    """Copper kettle of boiling sugar on three river stones over coals, ladle in it. 22 wide, 18 deep, 17 high."""
    st = flat('8a8a94 b4b4bc d8d8dc f0f0f0', mottle=.2)
    for x, z in ((-5.4, 3.4), (5.4, 3.4), (0, -5.6)): p.ball(x, 2, z, 2.6, st, 3, sy=.8)
    FI = flat('8a1c0a d8400f f58a1c ffd24a fff3b0', base=.55, mottle=.6, scale=1.1, bev=0, ao=0)
    for x, z, a in ((-1.6, 0, 22.5), (1.6, 1.4, -22.5), (.4, -2, 45)):
        with p.at(x, 0, z, 'y', a): p.box((-4, 0, -.8), (4, 1.4, .8), FI, light=13)
    for x, z in ((0, 1), (-2, -1), (2.2, -.4)): flame(p, x, 1.4, z, 1.5)
    p.lathe(0, 0, [(4.4, 5.6, 5.2), (5.6, 8, 7), (8, 11, 7.8), (11, 12, 8.3)], M_COPPER, 16)
    p.rod('y', (0, 0), 11.4, 12.05, 7.4, Mat(CARAM, lambda c: .6 + .3 * (vn(c.W[..., 0], c.W[..., 2], 0, 5) - .5) + .25 * (h3(c.i, c.j, 3, 3) > .9), bev=0), 16, light=5)
    for s in (1, -1): p.box((s * 8, 9.6, -1.6), (s * 10, 10.4, 1.6), M_BRASS); p.box((s * 9.6, 8, -1.6), (s * 10.3, 10.4, 1.6), M_BRASS)
    p.box((1.4, 10, -.5), (2.4, 21, .5), W_OAK, rot=('z', -22.5, (1.9, 11, 0)))


@prop('vil_fish_trap')
def fish_trap(p):
    """Basket trap for the river, lying down, mouth to the east. 30 long, 13 thick."""
    K = wicker('5a3c14 86602a b58c44 d8b468 f2dc98', 2)
    for i, (a, b, r) in enumerate(((-15, -13, 1.4), (-13, -9, 3), (-9, -4, 4.6), (-4, 2, 5.8), (2, 8, 6.3), (8, 13, 6.1))): p.rod('x', (6.4, 0), a, b, r, K, 8)
    p.ring('x', (6.4, 0), 6.7, 1.1, 12.6, 14, CANE, 8); p.rod('x', (6.4, 0), 12.4, 13.1, 5.4, flat('120c06 2a1c0c 3c2a14'), 8)
    for y, z in ((3.4, 0), (8.4, 2.2), (8.4, -2.2), (6.4, 3.4), (6.4, -3.4)): p.box((9, y - .25, z - .25), (14.6, y + .25, z + .25), CANE)
    for x in (-9, -4, 2, 8): p.ring('x', (6.4, 0), {-9: 4, -4: 5.4, 2: 6.3, 8: 6.6}[x], .5, x - .4, x + .4, CANE, 8)


@prop('vil_canoe')
def canoe(p):
    """Dugout canoe cut from one trunk, two paddles and a coil of rope in it, bow to the east. 47 long, 11 wide, 9 high at scale 1: place it 4.5 m long."""
    M = wood('2a1a10 46301c 68492c 8c6640 ac8658 c8a678', knots=3); seg = [(-23, -20, 1.2, 4), (-20, -15, 3, 2), (-15, -8, 4.4, .6), (-8, 8, 5, 0), (8, 15, 4.4, .6), (15, 20, 3, 2), (20, 23, 1.2, 4)]
    for a, b, w, y in seg:
        top = 7 + (y > 1) * 1 + (y > 3) * .8
        if w < 2: p.box((a, y, -w), (b, top + .4, w), M, grain='x'); continue
        p.box((a, y, -w + 1), (b, y + 1.4, w - 1), M, grain='x')
        for s in (1, -1): p.box((a, y + .8, s * (w - 1)), (b, top, s * w), M, grain='x'); p.box((a, y + .3, s * (w - 1.8)), (b, y + 2, s * (w - .6)), M, grain='x')
        p.box((a, y + 1.4, -w + 1.2), (b, y + 1.7, w - 1.2), W_OLD, grain='x')
    for x in (-10, 6): p.box((x - 1, 5.4, -4.4), (x + 1, 6.2, 4.4), W_OAK)
    for z, a in ((-1.6, 0), (1.8, 0)):
        p.box((-14, 6.4, z - .35), (6, 7.1, z + .35), W_PINE); p.box((6, 6.2, z - 1.6), (14, 7, z + 1.6), W_PINE); p.box((-14.6, 6.2, z - 1), (-13.6, 7.2, z + 1), W_PINE)
    p.ring('y', (11.6, 0), 2.4, .9, 2.2, 3.4, flat(ROPE)); p.ring('y', (11.6, 0), 2.2, .9, 3.3, 4.3, flat(ROPE)); p.ring('y', (22, 0), .9, .4, 8.2, 8.8, flat(ROPE), 4)


@prop('vil_candles')
def candles_(p):
    """Rack of dipped candles: four rods of them in pairs by their wicks, longest at the back, a drip board below. 30 wide, 16 deep, 30 high."""
    for s in (1, -1):
        p.box((s * 14 - .8, 0, -7), (s * 14 + .8, 29, -5.6), W_RAW); p.box((s * 14 - .8, 0, 5.6), (s * 14 + .8, 22, 7), W_RAW); p.box((s * 14 - .6, 20.6, -6), (s * 14 + .6, 21.8, 6), W_RAW)
        p.box((s * 14 - .6, 27.4, -6), (s * 14 + .6, 28.6, -2), W_RAW)
    p.box((-14, 2, -6.4), (14, 3, 6.4), W_OLD); wax = flat('b08a3c d8b45c f0d488 fdf0c0', mottle=.12, gloss=.3)
    for k, (y, z, L) in enumerate(((28.6, -5, 11), (28, -2.6, 9.4), (21.6, 1.4, 9), (21.4, 4.6, 7.6))):
        p.rod('x', (y, z), -14.6, 14.6, .5, CANE)
        for i in range(12):
            x = -12.4 + i * 2.25 + (k % 2) * .5; l = L - (i * 7 + k * 3) % 4 * .4; p.box((x - .12, y - 1.6, z - .12), (x + .12, y + .5, z + .12), flat(LINEN)); p.rod('y', (x, z), y - 1.4 - l, y - 1.4, .75, wax, 2); p.box((x - .5, y - 2.2 - l, z - .5), (x + .5, y - 1.2 - l, z + .5), wax)


@prop('vil_wax')
def wax(p):
    """Cakes of beeswax, a comb still dripping, and on a saucer the village's best seller: one pair of ear plugs. 22 wide, 14 deep, 7 high."""
    hexa = Mat('8a5a14 b9801c dfa630 f6cc58 ffe89a', lambda c: .55 + .25 * (((c.i + (c.j // 2 % 2)) % 3 == 0) | (c.j % 2 == 0)) - .15 * ((c.i * 3 + c.j) % 7 == 0)); w = flat('a8761c d09a2c ecbf50 fbe08c', mottle=.15, gloss=.4)
    p.box((-11, 0, -7), (11, .7, 7), W_OLD); p.rod('y', (-6, -2), .7, 4, 4, w, 8); p.rod('y', (-5.6, -2.2), 4, 6.6, 3.6, w, 8); p.box((-.6, .7, -6), (6.4, 5.4, -4.4), hexa); p.box((0, .7, -4), (7, 4.2, -2.6), hexa)
    p.box((-.4, .7, -4.4), (6, .9, -.6), flat('c8700c ea9c20 ffc64a', gloss=1, alpha=235)); p.rod('y', (5.4, 3.2), .7, 1.2, 3.4, flat(CHINA, gloss=.4), 8); p.ring('y', (5.4, 3.2), 3.6, .6, 1.1, 1.7, flat(CHINA, gloss=.4), 8)
    for x in (4.2, 6.6): p.lathe(x, 3.2, [(1.2, 2, .95), (2, 3, .7), (3, 3.5, .4)], w, 2)
    p.box((-9.4, .7, 2.4), (-2.4, 1.3, 5.6), paper(PAPER, (3, .6)))


@prop('vil_clock_open')
def clock_open(p):
    """Carved musical clock on its feet with the front off: wheels, a pinned barrel, a comb, a wooden troupial on top waiting for noon. 18 wide, 11 deep, 34 high."""
    W = wood('2a1410 4c2618 723c22 9a5a32 c08250 e0ac78'); p.box((-8.4, 0, -4.6), (8.4, 1.6, 4.6), W); p.box((-7, 1.6, -4), (7, 2.6, 4), W)
    p.box((-6.6, 2.6, -4), (6.6, 24, -3), W)
    for s in (1, -1): p.box((s * 5.6, 2.6, -3.4), (s * 6.8, 24, 3.2), W); p.rod('y', (s * 6.2, 3.4), 3, 13, .7, W); p.cube(s * 6.2, 13, 3.4, 2, 1.2, 2, M_BRASS)
    p.box((-6, 13.6, -3), (6, 24, 1.8), W); p.ring('z', (0, 18.8), 4.9, .9, 1.8, 3, M_BRASS, 16); p.plane('z', 2.1, (-4.2, 14.6), (4.2, 23), dial('c4a886 f1e4c8 fbf5e4 ffffff', '14161f', 12, 0, True), back=False, d=4)
    for x, y, r, m in ((-2.6, 9.6, 2.6, M_BRASS), (2.2, 8.2, 2.2, M_BRASS), (.2, 5.2, 1.7, M_OLDBRASS), (3.6, 11.6, 1.4, M_COPPER)): p.ring('z', (x, y), r, .6, -1.4, -.8, m, 8); p.box((x - r, y - .2, -1.3), (x + r, y + .2, -.9), m); p.box((x - .2, y - r, -1.3), (x + .2, y + r, -.9), m); p.rod('z', (x, y), -3, 0, .4, M_IRON)
    p.rod('x', (4.4, 1.4), -5, 5, 1.3, Mat(BRASS, lambda c: np.where(h3(c.i, c.j, 1, c.s) < .2, .95, .5)), 8); p.box((-4.6, 3, 2.6), (4.6, 3.3, 4.2), Mat(SILVER, lambda c: .6 - .3 * (c.i % 2)))
    p.box((-8, 24, -4.6), (8, 25.2, 4), W); p.box((-6, 25.2, -4), (6, 26.4, 3), W); p.box((-3.6, 26.4, -3), (3.6, 28.4, 2), W)
    with p.at(0, 28, -.4): _small_bird(p, 0, 0, 0, 'b85a08 e88a14 ffb42c ffd868', '0d0b10 1d1a22 4a434e f2f6f8', 'dc9414 fbc824 ffe75a', 22.5, 1.7)
    p.box((9.6, 0, -4), (10.4, 12, 4), W, rot=('z', 22.5, (10, 0, 0)), art={'east': carved(kind='panel')})              # the door, taken off and leaning


@prop('vil_letters')
def letters(p):
    """Letters nobody can post yet: three tied bundles, one half written, ink, quill and a dead stick of wax. 26 wide, 16 deep, 8 high."""
    ev = lambda: paper('9a8458 c4ae7c e2d2a4 f4e8c8 fffaea')
    def addr(d, w, h):
        for y in (h // 2, h // 2 + 3): d.line((w // 3, y, w - 5, y), fill=hx('5a3a20'))
        d.rectangle((w // 2 - 2, 2, w // 2 + 1, 5), hx('8a1429')); d.point((w // 2 - 1, 3), hx('dc4a3e'))
    for x, z, a, n, r in ((-8.6, -3.4, 0, 7, RED), (-8, 4, -22.5, 5, BLUEP), (-.6, -4.2, 22.5, 6, LEAF)):
        with p.at(x, 0, z, 'y', a):
            for i in range(n): p.box((-4.2 + i % 2 * .3, i * .75, -2.8 + i % 3 * .2), (4.2 + i % 2 * .3, i * .75 + .7, 2.8), ev(), art={'up': addr} if i == n - 1 else None)
            p.box((-4.4, 0, -.4), (4.6, n * .75 + .2, .4), flat(r)); p.box((-.4, 0, -3), (.4, n * .75 + .25, 3), flat(r)); p.box((-1.4, n * .75, -.9), (1.4, n * .75 + .7, .9), flat(r))
    with p.at(6.6, 0, .6, 'y', -22.5): p.box((-5, 0, -6), (5, .35, 6), ev(), art={'up': lambda d, w, h: _script(d, w, int(h * .62), 12, '2a3a6a')}, d=3)
    p.lathe(11.4, -5.4, [(0, 1.8, 1.6), (1.8, 2.5, 1), (2.5, 3, 1.3)], flat('0a1430 142250 24408c 5a80d0', gloss=.8)); p.box((11, 2, -5.8), (11.8, 8.4, -5), Mat(LINEN, lambda c: .8 - .35 * ((c.i + c.j) % 3 == 0)), rot=('z', -22.5, (11.4, 2, -5.4)))
    p.box((3.4, .35, 5.6), (7, 1.2, 6.5), flat(RED, gloss=.5))


@prop('vil_flying_mat')
def flying_mat(p):
    """A sleeping mat with ambitions: feathers tied to its corners, a broom for a rudder, a rope harness up to one ring. 26 wide, 40 long, 34 high; hangs, front end south."""
    with p.at(0, 0, 5.5):
        p.box((-10, 0, -17), (10, .8, 17), STRAW); p.box((-10.4, .1, 16.6), (10.4, 1.6, 18.4), STRAW); p.box((-10.2, .1, -17.6), (10.2, 1, -16.6), STRAW)
        for x in (-9.2, 9.2): p.box((x - .5, -.3, -17), (x + .5, .3, 17), CANE)
        for z in (-14, 0, 14): p.box((-10.4, -.5, z - .5), (10.4, 0, z + .5), CANE)
        F_ = lambda r: Mat(r, lambda c: .6 + .25 * ((c.i + c.j) % 3 == 0) - .15 * (c.i % 4 == 0)); cols = [RED, BLUEP, YELP, LEAF]
        for i, (x, z, a) in enumerate(((10, 14, 0), (-10, 14, 180), (10, -14, 0), (-10, -14, 180))):
            with p.at(x, .6, z, 'y', a):
                for k in range(4): p.box((0, .2 * k, -2.4 + k * 1.5), (8.4 - k % 2 * 1.6, .35 + .2 * k, -1 + k * 1.5), F_(cols[(i + k) % 4]), rot=('z', 22.5, (0, 0, 0)))
        p.box((-.5, 1, -27), (.5, 2, -13), W_OAK); p.box((-2.2, .6, -29), (2.2, 2.4, -24.4), Mat(WICK, lambda c: .5 + .3 * (c.i % 2)))                      # broom
        p.box((-7, .8, -4), (7, 2, 8), cloth(RED, 'x', 3)); p.box((-7.2, 1, 3.4), (7.2, 2.3, 4.6), leather(LEATH, 'dda468'))
        p.ring('z', (0, 31.6), 1.6, .6, -.4, .4, M_IRON)


@prop('vil_dress_form')
def dress_form(p):
    """Dressmaker's figure with a dress still held together by pins: indigo calico, one sleeve missing, a tape round the neck. 17 wide, 17 deep, 31 high."""
    p.rod('y', (0, 0), 0, 1.2, 4.4, W_WALNUT, 8); p.rod('y', (0, 0), 1, 13, .8, W_WALNUT); sk = Mat(['0d1a40 1a3070 2c50a0 5480cc 94b4ea', LINEN], lambda c: (.52 + .2 * np.sin(np.arctan2(c.W[..., 2], c.W[..., 0]) * 9), ((c.i % 6 == 2) & (c.j % 6 == 2)).astype(int)), bev=.5)
    p.lathe(0, 0, [(3, 4, 8.4), (4, 7, 7.9), (7, 10, 6.9), (10, 13, 5.7), (13, 15.4, 4.2)], sk, 16); p.rod('y', (0, 0), 3, 3.6, 8.7, flat(LINEN), 16)
    p.box((-3.4, 15, -2.2), (3.4, 17.6, 2.2), sk); p.box((-4.2, 17.4, -2.6), (4.2, 22.6, 2.6), sk); p.box((-3.4, 18, 2.4), (3.4, 21.6, 3.4), sk); p.box((-5.4, 21.4, -2), (5.4, 23.8, 2), sk)
    p.box((4.8, 16.6, -1.6), (7.2, 23.2, 1.6), sk, rot=('z', 22.5, (5.4, 22, 0))); p.box((-1.3, 23.6, -1.3), (1.3, 26, 1.3), flat(LINEN)); p.ball(0, 27, 0, 1.4, W_WALNUT, 3); p.rod('y', (0, 0), 14.8, 15.8, 4.3, flat(YELP), 8)
    tp = Mat(YELP, lambda c: .6 - .4 * (np.maximum(c.i, c.j) % 4 == 0)); p.box((-2.2, 23.4, 1.2), (2.2, 24, 2.7), tp); p.box((-2.2, 17, 3.4), (-1.4, 24, 3.7), tp); p.box((1.4, 15, 3.4), (2.2, 24, 3.7), tp)
    for x, y in ((-2.8, 20.4), (-.4, 18.6), (.6, 20.8), (-3.4, 16), (2.8, 13.6)): p.box((x, y, 3.4), (x + .3, y + .3, 4.4), M_SILVER)


@prop('vil_clay_lamp')
def clay_lamp(p):
    """Lamp of the first years: a black clay bowl of fat with the wick over its rim, on a slip of slate. 13 wide, 11 deep, 10 high."""
    C = flat('1c1410 34261e 4e3a2e 6a5242 8a705a', mottle=.25, gloss=.2); p.box((-6.4, 0, -5), (6.4, .8, 5), flat('3a3a44 54545e 70707a 8c8c96', mottle=.2)); p.lathe(0, 0, [(.8, 1.6, 2.6), (1.6, 2.8, 4), (2.8, 4.2, 4.8)], C, 8)
    p.rod('y', (0, 0), 3.4, 3.8, 4.2, flat('c89a40 e8c068 fae090', gloss=.5), 8); p.ring('y', (0, 0), 4.9, .7, 4, 4.7, C, 8); p.box((3.4, 3.6, -.3), (5.4, 4.9, .3), flat('0c0806 2a1a12')); flame(p, 5.2, 4.8, 0, 1.8)


@prop('vil_gourd_lantern')
def gourd_lantern(p):
    """A gourd with holes and a candle in it. 11 wide, 22 high; hangs."""
    g = Mat(['5a4a1c 8a7430 b09a48 d0bc6c', 'e8841c ffc04a ffe890'], lambda c: (.55 + .15 * ((c.i + c.j) % 3 == 0), ((c.i % 4 == 1) & (c.j % 4 == 1)).astype(int))); p.ball(0, 5, 0, 5, g, 6, light=9); p.ball(0, 11.4, 0, 2.6, flat('5a4a1c 8a7430 b09a48 d0bc6c'), 3); p.box((-.2, 13, -.2), (.2, 22, .2), flat(ROPE))


@prop('vil_rooster_basket')
def rooster_basket(p):
    """'Laundry': an upturned basket with a beak through the weave in front and the best tail in the village sticking out behind. 22 wide, 26 deep, 17 high."""
    K = wicker(WICK); p.lathe(0, 0, [(0, 1.4, 8.6), (1.4, 5, 8), (5, 8.6, 7.2), (8.6, 10.8, 5.6)], K, 16); p.box((-1.6, 10.6, -.6), (1.6, 11.6, .6), K)
    red = flat(RED); p.box((-1.3, 5.6, 6), (1.3, 8.4, 9), Mat('5a1c08 9a3a10 d06a1c f0a03c ffd070', lambda c: .55 + .2 * ((c.i + c.j) % 2))); p.box((-.5, 6.4, 8.8), (.5, 7.2, 10.8), flat('a45c0c dc9414 fbc824')); p.box((-.35, 8.2, 6.4), (.35, 10, 9), red); p.box((-.7, 4.8, 8.6), (.7, 6.2, 9.4), red)
    for s in (1, -1): p.box((s * 1.25, 7, 7.4), (s * 1.4, 7.6, 8), flat('0b0c10 0b0c10'))
    G = Mat('06180f 0c3020 165238 2a8058 5cb48c', lambda c: .5 + .3 * (c.i % 2) - .1 * (c.j % 5 == 0), gloss=.4)
    for x, a, l in ((-1.6, -22.5, 11), (0, -45, 13), (1.6, -22.5, 12), (-.8, -45, 10), (.8, 0, 9)): p.box((x - .5, 6, -7), (x + .5, 6 + l, -6), G, rot=('x', a, (x, 6, -6.4)))
    p.box((-7, 10.2, -5), (6, 11.2, 4.4), cloth(LINEN, 'x', 3)); p.box((5.4, 5, -4), (7.8, 10.8, 3.6), cloth(LINEN, 'y', 2))


@prop('vil_linen_basket')
def linen_basket(p):
    """Flat basket of washing with the beating paddle across it and a ball of ash soap. 26 wide, 16 deep, 11 high."""
    K = wicker(WICK); p.box((-10, 0, -6), (10, 1, 6), K)
    for a, b in ((0, .8), (.9, 3.2)):
        for s in (1, -1): p.box((-10.6 - a, b, s * (6 + a)), (10.6 + a, b + 2.6, s * (6.9 + a)), K); p.box((s * (10 + a), b, -6 - a), (s * (10.9 + a), b + 2.6, 6 + a), K)
    for x, z, w, d_, h, r in ((-5, -1.6, 9, 9, 4, LINEN), (4.6, .6, 9.6, 10, 5, 'a8325c d85a80 f28aa0 ffbcc0 ffe6e0'), (-4, 2.4, 8, 6.4, 6.4, SKYB), (3, -3, 8, 6, 7, LINEN)): p.cube(x, 1, z, w, h, d_, cloth(r, 'x', 2.6))
    p.box((-12, 8, 1), (3, 8.8, 2), W_PINE, rot=('y', 22.5, (0, 8, 1))); p.box((3, 7.8, -.8), (12, 9, 3.8), W_PINE, rot=('y', 22.5, (0, 8, 1))); p.ball(-7.4, 6.6, -3, 1.7, flat('8a8468 b4ae90 d6d2b8'), 3)


@prop('vil_map_crossed', d=3)
def map_crossed(p):
    """The founders' map: a hide with every route drawn, tried and crossed out, one dot by a river left over. 30 wide, 22 deep, 3 high; lies flat, north to the north."""
    def art(d, w, h):
        rd, bl, ik = hx('a8182a'), hx('3a6a8c'), hx('4a2c14')
        for q in range(0, h, 2): x = int(w * .70 + 4 * math.sin(q / 9)); d.line((x, q, x + 1, q), fill=bl)
        for x in range(int(w * .80), w - 4, 7): y = 10 + (x * 5) % (h - 24); d.line((x, y + 6, x + 3, y), fill=ik); d.line((x + 3, y, x + 6, y + 6), fill=ik)
        for y in range(6, h - 6, 5): d.line((3 + y % 3, y, 9 + y % 4, y), fill=bl)
        for (a, b, c, e) in ((.93, .5, .6, .16), (.93, .5, .3, .3), (.93, .5, .26, .62), (.93, .5, .5, .88), (.3, .3, .12, .46)):
            for i in range(0, 20, 2): x0, y0, x1, y1 = (a + (c - a) * i / 20) * w, (b + (e - b) * i / 20) * h, (a + (c - a) * (i + 1) / 20) * w, (b + (e - b) * (i + 1) / 20) * h; d.line((x0, y0, x1, y1), fill=ik)
            x, y = c * w, e * h; d.line((x - 4, y - 4, x + 4, y + 4), fill=rd, width=2); d.line((x - 4, y + 4, x + 4, y - 4), fill=rd, width=2)
        d.ellipse((w * .66 - 3, h * .5 - 3, w * .66 + 3, h * .5 + 3), outline=rd, width=1); d.point((w * .66, h * .5), rd)
    V = leather('6a4a28 96703e be965a dcba80 f0d8a4', wear=.2)
    p.box((-13, 0, -9), (13, .4, 9), V, art={'up': art}); p.box((-14.6, 0, -6), (-13, .3, -1), V); p.box((13, 0, 1), (14.4, .3, 7), V); p.box((-8, 0, 9), (-2, .3, 10.4), V); p.box((4, 0, -10.4), (9, .3, -9), V)
    s = flat('9a9aa2 c4c4ca e4e4e6 fafafa', mottle=.15)
    for x, z in ((-11.4, -7.4), (11.6, 7.6), (-11, 7.4)): p.ball(x, 1.2, z, 1.7, s, 3, sy=.75)
    p.rod('y', (10.6, -6.6), .4, 1.8, 2.2, M_BRASS, 8); p.rod('y', (10.6, -6.6), 1.8, 1.9, 1.8, flat(CREAM), 8); p.box((10.45, 1.9, -8), (10.75, 2.1, -5.2), flat(RED))


@prop('vil_bedroll')
def bedroll(p):
    """Rolled blankets strapped with a tin pot and a rope: a trunk for people without trunks. 24 wide, 12 deep, 13 high."""
    p.rod('x', (4.6, 0), -11, 11, 4.6, _stripes('x', '40003000100', 1.4), 8); p.rod('x', (4.6, 0), -11.4, 11.4, 2.6, cloth(LINEN, 'x', 2), 8)
    L = leather(LEATH, 'dda468')
    for x in (-6, 6): p.ring('x', (4.6, 0), 5, .5, x - .8, x + .8, L, 8); p.box((x - .9, 4, 4.7), (x + .9, 5.8, 5.4), M_BRASS)
    p.box((-6, 9.2, -.6), (6, 10, .6), L); p.lathe(1.6, 1, [(9.6, 10, 2.4), (10, 12.6, 2.6), (12.6, 13, 2.9)], M_IRON, 8)


@prop('vil_boots')
def boots(p):
    """Boots back from the sea by mistake, sole of one gone, salt to the ankles, orchids growing in the other. 13 wide, 11 deep, 15 high."""
    L = Mat([LEATH, LINEN], lambda c: (.42 + .3 * (vn(c.W[..., 0] / 2, c.W[..., 1] / 2, c.W[..., 2] / 2, 4) - .5), (c.W[..., 1] < 2.2 + 1.2 * vn(c.W[..., 0], c.W[..., 2], 0, 3)).astype(int)))
    for x, a in ((-3.4, 0), (3.4, -22.5)):
        with p.at(x, 0, 0, 'y', a): p.box((-2, 0, -3), (2, 1, 5), leather(LBLACK)); p.box((-1.9, 1, -2.8), (1.9, 3.8, 4.8), L); p.box((-1.9, 3.6, -2.8), (1.9, 10, 1.6), L); p.box((-2.2, 9, -3), (2.2, 10.4, 1.9), L); p.box((-1.4, 10.3, -2.4), (1.4, 10.5, 1.2), flat('0c0806 1a100c'))
    p.box((3.1, 10, -.6), (3.5, 14, -.2), flat(LEAF)); [p.cube(3.3 + x, 13 + y, -.4 + z, 1.4, 1.2, 1.4, flat(r)) for x, y, z, r in ((0, 1, 0, PLUM), (1.2, .2, .6, PINK), (-1.1, 0, .4, PINK))]; p.box((1.4, 10.2, -.6), (3.2, 10.8, .4), flat(LEAF))


@prop('vil_gourds')
def gourds(p):
    """Strings of the kitchen: maize ears, onions, two gourds and dried peppers on one pole. 26 wide, 7 deep, 22 high; hangs."""
    p.rod('x', (21, 0), -13, 13, .7, W_RAW, 2); corn = Mat(YELP, lambda c: .5 + .3 * ((c.i + c.j) % 2) - .1 * (c.j % 2)); r = flat(ROPE); g = flat('6a5a20 9a8432 c4ac50 e4d080', gloss=.3); rd = flat(RED, gloss=.5)
    for x in (-10.4, -8.6): p.box((x - .15, 14, -.15), (x + .15, 21, .15), r); [p.rod('y', (x + (k % 2 - .5) * 1.6, 0), 14.8 - k * 3.2, 18 - k * 3.2, 1, corn, 2) for k in range(4)]
    for x, y, s in ((-4.4, 6, 1), (4.8, 8, .8)): p.box((x - .15, y + 8, -.15), (x + .15, 21, .15), r); p.ball(x, y, 0, 3.2 * s, g, 4); p.ball(x, y + 4.4 * s, 0, 1.8 * s, g, 3); p.box((x - .4, y + 5.8 * s, -.4), (x + .4, y + 8, .4), W_OAK)
    for k in range(5): p.ball(.4 + (k % 2 - .5) * 1.5, 18 - k * 2.4, .3, 1.5, flat('7a3a14 a85c24 d08a48 ecb880', gloss=.4), 3)
    for x in (9, 11): p.box((x - .1, 10, -.1), (x + .1, 21, .1), r); [p.box((x - .5 + (k % 2 - .5), 18 - k * 2 - 2.2, -.45 + (k % 3 - 1) * .5), (x + .4 + (k % 2 - .5), 18 - k * 2, .45 + (k % 3 - 1) * .5), rd, rot=('z', (k % 2 - .5) * 45)) for k in range(6)]


@prop('vil_herbs')
def herbs(p):
    """Bunches of basil, rue and balm hung head down. 24 wide, 6 deep, 16 high; hangs."""
    p.rod('x', (15.4, 0), -12, 12, .6, CANE, 2)
    for i, (x, r, l) in enumerate(((-9, '2a3a18 46602a 6c8a42 98b068', 10), (-3, '4a4a24 747034 a09a54 ccc484', 12), (3, '3a2a4a 5c4470 846aa0 b49ad0', 9), (9, '24401c 3a6a2c 5c9444 8cbc70', 11))):
        m = Mat(r, lambda c: .5 + .35 * (h3(c.i, c.j, 1, c.s) - .5) + .1 * (c.i % 2)); p.box((x - .8, 12.6, -.8), (x + .8, 15.4, .8), W_OAK); p.box((x - 1, 12.4, -1), (x + 1, 13.2, 1), flat(RED))
        for a in (0, 22.5, -22.5, 45, -45):
            with p.at(x, 12.6, 0, 'y', a): p.box((-2.6, -l, -.4), (2.6, -.4, .4), m, rot=('z', a / 4 if 0 else 0))


def _carved(p, k, hour, minute):
    """Wooden musical clock carved in the village style k (0-5), its hands where told.  About 16 wide, 22 high; hangs, back at the north side."""
    W = [wood('2a1410 4c2618 723c22 9a5a32 c08250 e0ac78'), wood('4a3018 6e4a28 96693c bd8d56 dcb47c f0d4a4'), wood(WALNUT), wood('3a1810 6a2c1c 94442a b8663c d8925c'), wood(OAK), wood('3c2a14 62481f 8c6a30 b89248 dcba6c')][k]
    G, B_, Y, Rd = flat(LEAF, base=.5), flat(SKYB, base=.5), flat(YELP, base=.5), flat(RED, base=.55)
    p.box((-5, 4, -2), (5, 14, 1.2), W); p.rod('z', (0, 9), .8, 1.9, 4.8, W, 16)
    if k == 0:                                                                       # little house with a ladder of leaves
        for s in (1, -1): p.box((s * -.6, 17.4, -2.2), (s * 9, 18.6, 2.8), W, rot=('z', -s * 45, (0, 18.6, 0)), grain='z'); [p.box((s * 5.4, 4.6 + i * 2.6, .4), (s * 7.4, 6.4 + i * 2.6, 1.4), G, rot=('z', s * 22.5)) for i in range(4)]
        p.box((-3.4, 13.6, -2), (3.4, 17, 1.2), W); p.box((-1.4, 14.6, 1), (1.4, 17.2, 1.6), flat('0b0608 1a0e10 2c181a')); p.box((-.8, 14.8, 1.6), (.8, 16.6, 3), Rd)
    if k == 1:                                                                       # sun
        for i in range(8):
            a = i * math.pi / 4; q = p.at(0, 9, 0, 'z', i * 45)
            with q: p.box((-.9, 5, -1), (.9, 9.4 - i % 2 * 1.6, .6), Y if i % 2 == 0 else W)
    if k == 2:                                                                       # river fish, dial in the belly
        p.box((-9, 5.6, -1.6), (-4, 12.4, .8), B_); p.box((-11, 7.4, -1.4), (-9, 10.8, .6), B_); p.box((4.6, 6.6, -1.4), (8, 11.4, .6), B_)
        for s in (1, -1): p.box((7, 9 + s * .2 - 1, -1), (12.4, 9 + s * .2 + 1.4, .4), Rd, rot=('z', s * 22.5, (7, 9, 0)))
        p.box((-3, 13.8, -1), (3.4, 16.2, .4), Rd); p.box((-8.6, 9.8, .8), (-7.4, 11, 1.2), flat(CREAM)); p.box((-8.3, 10.1, 1.2), (-7.7, 10.7, 1.4), flat('0b0c10 0b0c10'))
    if k == 3:                                                                       # flower
        for i in range(8):
            with p.at(0, 9, 0, 'z', i * 45): p.box((-2.2, 4.4, -1.4), (2.2, 9, .3), [Rd, flat(PINK, base=.5)][i % 2]); p.box((-1.2, 8.8, -1.2), (1.2, 10, .2), [Rd, flat(PINK, base=.5)][i % 2])
        p.box((-.6, -6, -1), (.6, 2, 0), G); p.box((.4, -4, -.9), (4.4, -2, 0), G, rot=('z', 22.5, (.4, -3, 0)))
    if k == 4:                                                                       # narrow case, a leaf for a pendulum
        p.box((-3.4, -8, -2), (3.4, 5, -1), W); [p.box((s * 2.6, -8, -1.4), (s * 3.6, 5, .8), W) for s in (1, -1)]; p.box((-4.4, -9, -2), (4.4, -7.6, 1.2), W); p.box((-6, 13.6, -2), (6, 15, 1.8), W); p.box((-3, 15, -2), (3, 17, 1.2), W)
        p.box((-.2, -4, -.8), (.2, 4, -.5), M_BRASS); p.box((-1.5, -6.4, -.9), (1.5, -3, -.3), G)
    if k == 5:                                                                       # two birds quarrelling over the hour
        p.box((-6.4, 13.6, -2), (6.4, 14.8, 1.8), W); p.box((-5.8, 2.6, -2), (5.8, 4.2, 1.8), W)
        for s, b in ((1, ('b85a08 e88a14 ffb42c ffd868', '0d0b10 1d1a22 4a434e f2f6f8', 'dc9414 fbc824 ffe75a')), (-1, (BLUEP, '0e2a6a 164ca4 2478d2', YELP))): _small_bird(p, s * 3.4, 14.8, -.2, *b, -90 * s, 1.35)
        [p.box((s * 5.6, 4.4 + i * 3, .2), (s * 7.2, 6.4 + i * 3, 1.2), G, rot=('z', -s * 22.5)) for s in (1, -1) for i in range(3)]
    p.ring('z', (0, 9), 4.6, .7, 1.6, 2.3, [M_BRASS, M_COPPER, M_BRASS, W, M_BRASS, M_COPPER][k], 16)
    p.plane('z', 1.95, (-4, 5), (4, 13), dial(*[('c4a886 f1e4c8 fbf5e4 ffffff', '14161f'), ('2a140c 4a2414 6a3820 8a5030', 'fbf5e4')][k in (1, 3)], hour, minute), back=False, d=4)


TIMES = [(2, 40), (7, 10), (4, 25), (11, 35), (9, 50), (1, 5)]
for _k in range(6):
    VIL[f'vil_clock_{_k}'] = (lambda p, k=_k: _carved(p, k, *TIMES[k]), 2, {}); VIL[f'vil_clock_{_k}_six'] = (lambda p, k=_k: _carved(p, k, 6, 0), 2, {})


@prop('vil_cage_clock')
def cage_clock(p):
    """A bird cage on its way to becoming a clock: dial wired into the front, pendulum from the perch, one feather left. 14 wide, 11 deep, 18 high."""
    B = wood('5a3c14 86602a b58c44 d8b468 f2dc98', rough=.7); p.box((-6.4, 0, -5.4), (6.4, .9, 5.4), B)
    for x in (-6, 6):
        for z in (-5, 5): p.box((x - .45, 0, z - .45), (x + .45, 13, z + .45), B)
    for s in (1, -1): p.box((-6, 12.2, s * 5 - .3), (6, 13, s * 5 + .3), B); p.box((s * 6 - .3, 12.2, -5), (s * 6 + .3, 13, 5), B)
    ar = _bars('9a7034', 'f2dc98', 4, False); p.plane('x', 6, (.9, -5), (12.4, 5), ar); p.plane('x', -6, (.9, -5), (12.4, 5), ar); p.plane('z', -5, (-6, .9), (6, 12.4), ar)
    for s in (1, -1): p.box((s * -.5, 13.4, -5.8), (s * 8, 14.4, 6), W_WALNUT, rot=('z', -s * 22.5, (0, 14.4, 0)), grain='z')
    p.box((-5.4, 13, -4.6), (5.4, 14, 4.6), W_WALNUT); p.rod('z', (0, 8), 4.6, 5.6, 4.2, W_WALNUT, 16); p.ring('z', (0, 8), 4.3, .6, 5.4, 6, M_BRASS, 16); p.plane('z', 5.7, (-3.6, 4.4), (3.6, 11.6), dial('c4a886 f1e4c8 fbf5e4 ffffff', '14161f', 6, 0), back=False, d=4)
    p.box((-.15, 2, 0), (.15, 9, .3), M_BRASS); p.rod('z', (0, 2.4), -.2, .5, 1.3, M_BRASS, 8); p.box((1.6, 1, 1), (4.6, 1.2, 1.8), flat(YELP), rot=('y', 22.5, (3, 1, 1.4)))


def plan_art(houses, lanes, cs, n):
    """The founder's plan, drawn from the numbers the village is really built with: north to the left, river at the bottom."""
    def art(d, w, h):
        ik, rd, bl, wh = hx('3c2210'), hx('a8182a'), hx('2c5c80'), hx('6e4a28'); X = lambda z: int((z + 20) / 118 * (w - 8)) + 4; Y = lambda x: int((x - 104) / 92 * (h - 10)) + 5
        for i in range(3, w - 3): y = Y(192) + int(1.4 * math.sin(i / 6)); d.line((i, y, i, y + 3), fill=bl)
        for i in range(X(-18), X(92)): i % 3 and d.point((i, Y(cs)), wh)
        for l, xw in lanes: [i % 3 and d.point((X(l), i), wh) for i in range(Y(cs), Y(xw))]
        for k, s, x, z in houses:
            [i % 2 and d.point((X(z), i), wh) for i in range(min(Y(x), Y(cs)), max(Y(x), Y(cs)))]
            y = Y(x - 3 if s == 'W' else x + 3); d.rectangle((X(z) - 3, y - 3, X(z) + 3, y + 3), fill=hx('d8b06a'), outline=ik); d.line((X(z) - 3, y, X(z) + 3, y), fill=ik)
        d.rectangle((1, 1, w - 2, h - 2), outline=wh); d.line((w - 12, 6, w - 6, 6), fill=rd); d.line((w - 12, 6, w - 9, 4), fill=rd); d.line((w - 12, 6, w - 9, 8), fill=rd)
    return art


def plan_board(houses, lanes, cs, n):
    """Writes vil_plan, a hide on a stretcher with the plan of the twenty houses on it. 40 wide, 30 high, stands on two legs, front to the south."""
    p = Prop('vil_plan', 4); V = leather('6a4a28 96703e be965a dcba80 f0d8a4', wear=.15)
    p.box((-18, 10, -.3), (18, 36, .3), V, art={'south': plan_art(houses, lanes, cs, n)}); W = W_RAW
    for y in (9.4, 35.4): p.box((-20.4, y, -.7), (20.4, y + 1.4, .7), W, d=2)
    for s in (1, -1): p.box((s * 18.6 - .9, 0, -.9), (s * 18.6 + .9, 39, .9), W, d=2); p.box((s * 18.6 - .7, 0, -7), (s * 18.6 + .7, 12, -5.6), W, d=2, rot=('x', 22.5, (s * 18.6, 0, -6.3)))
    for x in range(-16, 17, 4):
        for y0, y1 in ((36, 35.4), (10, 10.8)): p.box((x - .15, min(y0, y1), .3), (x + .15, max(y0, y1) + .6, .8), flat(ROPE), d=2)
    p.write()
