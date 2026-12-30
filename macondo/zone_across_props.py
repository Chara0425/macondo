"""Things that stand only in the houses across the street, modelled with the prop painter of props_a (16 units = 1 metre at scale 1, front to the south).
put(c, x, y, z, name, yaw, scale, on) as in zone_house_props; a model across_p_<name> is painted into the pack when it is first used."""
import hashlib
import inspect
import json
import math
import os

import numpy as np
from PIL import ImageFont

from . import props_a as P
from . import rp
from .props_a import (BLUE, BREAD, CHINA, LEAF, LINEN, NAVY, OAK, PINE, ROPE, SAND, STEEL, VELVET, WICK, YELP, GLASSG, GLASSW, Mat, china, cloth, flame, flat, glass, h3, hx, vn, wicker, wood,
                      M_BRASS, M_COPPER, M_GOLD, M_IRON, W_EBONY, W_MAHOG, W_OAK, W_PINE, W_WALNUT)

ALL, B = {}, {}
_CACHE = os.path.join(os.path.dirname(rp.PACK), 'across_props.json')
_known = json.load(open(_CACHE)) if os.path.exists(_CACHE) else {}


def prop(name, scale=1., d=2, args=()):
    def dec(fn): ALL[name] = (fn, scale, d, args); return fn
    return dec


def _build(n):
    fn, s, d, args = ALL[n]; key = hashlib.sha1((n + inspect.getsource(fn) + str((d, args)) + inspect.getsource(_petals) + inspect.getsource(jar) + inspect.getsource(noon)).encode()).hexdigest()
    if _known.get(n, [0])[0] != key or not os.path.exists(os.path.join(rp.NS, 'models', 'item', f'across_p_{n}.json')):
        p = P.Prop('across_p_' + n, d); fn(p, *args); lo, hi = p.write(); m = np.array([0, (lo[1] + hi[1]) / 2, 0]); _known[n] = [key, [float(q) for q in (*(lo - m), *(hi - m))]]; json.dump(_known, open(_CACHE, 'w'))
    B[n] = _known[n][1]


def put(c, x, y, z, n, yaw=0, scale=None, on='floor', pitch=0, extra='{view_range:.7f}'):
    if n not in B: _build(n)
    s = scale or ALL[n][1]; b = B[n]
    if on == 'floor': y -= b[1] / 16 * s
    if on == 'ceiling': y -= b[4] / 16 * s
    if on == 'wall': q = -b[2] / 16 * s + .012; x -= math.sin(math.radians(yaw)) * q; z += math.cos(math.radians(yaw)) * q
    c.prop(x, y, z, 'across_p_' + n, s, yaw, pitch, extra)


FLOWERS = Mat('b8820c e0a410 f8c41c ffd83c ffe87a fff4b8', lambda c: .5 + .85 * (h3(c.i // 2 + c.oi, c.j // 2 + c.oj, 1, c.s) - .5) + .2 * ((c.i + c.j) % 2 - .5), bev=.2, form=.25)
STRAW = wicker('7a5a20 a8823a d4b060 ecd28c f8e8b8')
_F = ImageFont.load_default()
TINY = {'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110', 'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101', 'I': '111010010010111', 'L': '100100100100111',
        'M': '101111111101101', 'N': '101111111111101', 'O': '010101101101010', 'P': '110101110100100', 'Q': '010101101111011', 'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010', 'V': '101101101101010', 'X': '101101010101101', 'Y': '101101010010010', 'Z': '111001010100111', '.': '000000000000010'}


def tiny(d, x, y, s, col):
    """3 x 5 pixel letters."""
    for ch in s:
        for k, q in enumerate(TINY.get(ch, '0' * 15)):
            if q == '1': d.point((x + k % 3, y + k // 3), hx(col))
        x += 4
    return x


def _petals(p, r, n, a, b, y, s=1., mat=FLOWERS):
    """Little flower heads strewn over a rectangle a..b on height y."""
    for _ in range(n): x, z, k = r.uniform(a[0], b[0]), r.uniform(a[1], b[1]), r.uniform(.8, 1.5) * s; p.box((x - k, y, z - k * .4), (x + k, y + .5, z + k * .4), mat); p.box((x - k * .4, y + .02, z - k), (x + k * .4, y + .55, z + k), mat)


# ------------------------------------------------------------------ pharmacy
LATIN = 'OPI ALO SEN MER IPE ACO CAM RHE BEL VAL NVX MIR ARN MEL SAL TIN DIG CRO QVI LAV ROS SVL ZIN CVB'.split()


def jar(p, x, y, z, s, k):
    """Porcelain jar with its Latin label and a gilt knob."""
    rim = (BLUE, '0e2a2a 1c4a48 2f6f6c 5a9c94', '5a1a1a 8a2c2c b85040 dc8a70')[k % 3]; W = china(CHINA); R = flat(rim, base=.5, mottle=.1)
    p.lathe(x, z, [(y, y + .5 * s, 1.5 * s), (y + .5 * s, y + 1.1 * s, 1.35 * s)], R, 8); p.rod('y', (x, z), y + 1.1 * s, y + 4.6 * s, 1.55 * s, W, 8); p.rod('y', (x, z), y + 4.6 * s, y + 5.1 * s, 1.25 * s, W, 8); p.rod('y', (x, z), y + 5.1 * s, y + 5.7 * s, 1.6 * s, R, 8); p.cube(x, y + 5.7 * s, z, .8 * s, .7 * s, .8 * s, M_GOLD)
    def label(d, w, h): d.rectangle((0, 0, w - 1, h - 1), fill=hx('f6e8c0'), outline=hx('b08830')); tiny(d, (w - 11) // 2, (h - 5) // 2, LATIN[k % len(LATIN)], '2a2030')
    p.box((x - 1.55 * s, y + 1.9 * s, z + 1.5 * s), (x + 1.55 * s, y + 4 * s, z + 1.68 * s), flat('f6e8c0', bev=0), faces='south', art={'south': label}, d=5)


@prop('apothecary1', 1.25, args=(1,))
@prop('apothecary2', 1.25, args=(2,))
@prop('apothecary3', 1.25, args=(3,))
def apothecary(p, seed):
    """Wall of a pharmacy 2.5 m wide and 3.5 m high: fifteen drawers, four boards of porcelain jars, a cornice with the snake."""
    F = wood('1a3432 27504d 356a66 4a8a84 78b0a8', rough=.7); I = wood('12211f 1c3634 264a47 356a66', rough=.5); r = np.random.default_rng(seed); x1 = 16
    p.box((-x1, 0, -5), (x1, 13, 3), F); p.box((-x1 - .4, 13, -5), (x1 + .4, 14, 4), flat('b8b0a8 dcd6cc f4f0e8 ffffff', mottle=.4)); p.box((-x1, 0, 2.6), (x1, 1, 3.4), I)
    n = 0
    for j in range(3):
        for i in range(5):
            x = -12.8 + i * 6.4; y = 1.6 + j * 3.8; opened = seed == 1 and (i, j) == (3, 1); z = 5.2 if opened else 3; w = LATIN[(seed * 7 + n * 5) % 24]; n += 1
            def label(d, w_, h, w=w): d.rectangle((0, 0, w_ - 1, h - 1), fill=hx('efe2be'), outline=hx('8a6a30')); tiny(d, (w_ - 11) // 2, (h - 5) // 2, w, '2a2030')
            p.box((x - 2.9, y, z - (4 if opened else .1)), (x + 2.9, y + 3.2, z + .5), F); p.box((x - 1.5, y + 1.5, z + .5), (x + 1.5, y + 2.9, z + .62), flat('efe2be', bev=0), faces='south', art={'south': label}, d=5); p.cube(x, y + .5, z + .8, .8, .7, .7, M_BRASS)
    p.box((-x1, 14, -5), (x1, 46, -4), I)
    for x in (-x1, -5.3, 5.3, x1): p.box((x - .5, 14, -5), (x + .5, 43, 1.6), F)
    for j in range(4):
        y = 14 + j * 7.4
        if j: p.box((-x1, y - .8, -5), (x1, y, 1.4), F); p.box((-x1, y - .9, 1.2), (x1, y - .1, 1.8), M_BRASS)
        for i in range(9):
            x = (-13.5, -10.6, -7.7, -2.95, 0, 2.95, 7.7, 10.6, 13.5)[i]
            q = r.random()
            if q < .09: continue
            if q < .2: c = (GLASSG, '5a2a10 8a4418 c07028 f0a850', '3a1a5a 5a2f8a 8a5ac0 c0a0f0')[int(r.integers(3))]; p.rod('y', (x, -1.4), y, y + 3.6, 1.3, glass(c, 150, 240, 210), 8); p.rod('y', (x, -1.4), y + 3.6, y + 5, .6, glass(c, 150, 240, 210), 4); p.cube(x, y + 5, -1.4, 1, .8, 1, W_OAK)
            else: jar(p, x, y, -1.6 + r.uniform(-.3, .3), .9, int(r.integers(24)) + (j * 7 + i))
    p.box((-x1 - .6, 43, -5), (x1 + .6, 44.6, 2.8), F); p.box((-x1 - 1, 44.6, -5), (x1 + 1, 45.6, 3.4), M_GOLD); p.box((-x1 * .5, 45.6, -4.4), (x1 * .5, 47, 1.4), F)
    if seed == 2:                                                       # the cup and the snake
        p.lathe(0, 0, [(44, 44.4, 1.6), (44.4, 45, .6), (45, 46.6, 1.8)], M_GOLD, 8)


@prop('mortar', .8)
def mortar(p):
    """Bronze mortar, a pestle in it, powder round it."""
    p.lathe(0, 0, [(0, 1, 3), (1, 2, 2), (2, 5, 2.8), (5, 6.4, 3.6)], M_BRASS, 8); p.rod('y', (0, 0), 6.3, 6.45, 3, flat('e8e2d4 fffaf0'), 8, caps='hi'); p.box((-.7, 4, -.7), (.7, 12, .7), M_BRASS, rot=('z', -22.5, (0, 5, 0))); p.cube(-2.9, 11.6, 0, 1.8, 1.8, 1.8, M_BRASS)
    p.box((-6, 0, 2), (-1, .16, 6), flat('e8e2d4 fffaf0', bev=0))


# ------------------------------------------------------------------ the street
@prop('king_coffin', 1., 2)
def king_coffin(p):
    """The founder's coffin, 2.6 m: six-sided, brass handles, a cloth, his hat, and the flowers of the night on all of it."""
    W = wood('1c0d06 3a1d0e 5a3018 7a4624 a06a3a', plank=2.6, rough=1.1); D = W_EBONY; r = np.random.default_rng(4)
    for z0, z1, h0 in ((-21, -13, 5.2), (-13, -3, 7.4), (-3, 9, 6.9), (9, 21, 5.6)): p.box((-h0, 0, z0), (h0, 8.4, z1), W, grain='z'); p.box((-h0 - .7, 8.4, z0 - (z0 == -21) * .7), (h0 + .7, 9.6, z1 + (z1 == 21) * .7), D, grain='z'); p.box((-h0 + 1.6, 9.6, z0 + (z0 == -21) * 1.2), (h0 - 1.6, 10.6, z1 - (z1 == 21) * 1.2), D, grain='z')
    for s in (1, -1):
        for z, h0 in ((-8, 7.4), (3, 6.9), (14, 5.6)): p.box((s * h0, 4.4, z - 2.4), (s * (h0 + .5), 5.8, z + 2.4), M_BRASS); p.box((s * (h0 + .5), 4.6, z - 2), (s * (h0 + 1.3), 5.2, z + 2), M_BRASS)
    C = cloth('6a1420 94202c c03038 e05a50', 'z', 3, .2); p.box((-7.9, 9.5, 4), (7.9, 10.9, 10), C)
    for s in (1, -1): p.box((s * 7.7, 4.6, 4.2), (s * 8.1, 10.8, 9.8), C); p.box((s * 7.7, 3.9, 4.2), (s * 8.12, 4.7, 9.8), M_GOLD)
    p.box((-.7, 10.6, -16), (.7, 11.3, 2), M_GOLD); p.box((-3.6, 10.6, -11), (3.6, 11.32, -9.6), M_GOLD)
    p.rod('y', (0, 14.4), 10.6, 11.1, 4.6, STRAW, 8); p.rod('y', (0, 14.4), 11.1, 13.4, 2.5, STRAW, 8); p.rod('y', (0, 14.4), 11.1, 11.8, 2.6, flat(VELVET), 8)
    _petals(p, r, 46, (-5.4, -20), (5.4, 20), 10.62, .8); _petals(p, r, 16, (-7.4, -13), (7.4, 8), 9.62, .7)
    for z in (-6, 6): p.box((-15, -1.6, z - .9), (15, .1, z + .9), W_PINE)


@prop('flowerman', 1.05)
def flowerman(p):
    """What children build who have never seen snow: three balls of yellow flowers, coal for eyes, a green banana for a nose."""
    r = np.random.default_rng(8); p.ball(0, 7, 0, 8.6, FLOWERS, 6, 8, .84); p.ball(0, 17.4, 0, 6.2, FLOWERS, 5, 8, .86); p.ball(0, 25.6, 0, 4.4, FLOWERS, 5, 8, .95)
    K = flat('0a0a0c 1c1c22 34343c'); [p.cube(x, 26, 3.9, 1.1, 1.2, .8, K) for x in (-1.6, 1.6)]; [p.cube(x, 23.4 + abs(x) * .28, 3.7, .7, .6, .8, K) for x in (-1.6, -.8, 0, .8, 1.6)]; [p.cube(0, y, 5.8 - abs(y - 18) * .14, 1, 1, .8, K) for y in (15.4, 18, 20.4)]
    G = flat('3a5a1c 5e8a2c 88b440 b8d868'); p.box((-.7, 24.6, 4), (.7, 25.8, 7), G); p.box((-.6, 25, 6.8), (.6, 26, 8.8), G, rot=('x', -22.5, (0, 25, 6.8)))
    p.box((5, 18.4, -.5), (15, 19.4, .5), W_PINE, rot=('z', 22.5, (5, 19, 0))); p.box((-15, 18.4, -.5), (-5, 19.4, .5), W_PINE, rot=('z', -22.5, (-5, 19, 0))); [p.box((13.4, 22 + i * .8, -.4), (16, 22.7 + i * .8, .4), W_PINE, rot=('z', 45 - 22.5 * i, (13.4, 22.4, 0))) for i in range(3)]
    p.rod('y', (0, 0), 28.4, 29.1, 6.6, STRAW, 8); p.rod('y', (0, 0), 29.1, 32.6, 3.4, STRAW, 8); p.rod('y', (0, 0), 29.1, 30.2, 3.55, flat('16141a 2c2a34 4a4854'), 8)
    S = cloth('6a1420 a02430 d04a44 f08a70', 'x', 2.4, .22); p.rod('y', (0, 0), 21.4, 22.8, 4.7, S, 8); p.box((2, 13.6, 4.6), (4.6, 22, 6.2), S); _petals(p, r, 40, (-12, -11), (12, 12), 0, 1.1)


@prop('palm_broom', .95)
def palm_broom(p):
    p.box((-.5, 7, -.5), (.5, 30, .5), W_PINE); p.rod('y', (0, 0), 6.4, 8.4, 1.4, flat(ROPE), 8); S = Mat('6a5a20 98822e c8ac4a e8d480', lambda c: .3 + .6 * h3(c.i, 0, 1, c.s), bev=.3)
    for i, a in enumerate((-22.5, 0, 22.5)): p.box((-1.6, -.4, -.7 - .1 * i), (1.6, 7.4, .7 + .1 * i), S, rot=('z', a, (0, 7.4, 0)))


@prop('pail', .8)
def pail(p, water=True):
    M = flat('4a5258 7a848a a4aeb2 ccd4d6', mottle=.35, scale=2, gloss=.4)
    for i, r in enumerate((4, 4.5, 5)): p.rod('y', (0, 0), i * 2.6, i * 2.6 + 2.6, r, M, 8)
    p.rod('y', (0, 0), 7.6, 8.1, 5.3, M, 8); p.rod('y', (0, 0), 7.2, 7.9, 4.5, flat('2a5a7a 4a8aa8 8ac0d4 d0ecf4', mottle=.6, scale=1.4), 8, caps='hi'); [p.box((s * 5.2, 6.4, -.6), (s * 5.7, 8.4, .6), M) for s in (1, -1)]
    p.box((-5.4, 8, 4.4), (5.4, 8.4, 4.9), M_IRON)


# ------------------------------------------------------------------ clocks, all of them at noon
def noon(d, w, h, ring='a87c28', roman=True):
    """Dial at twelve sharp."""
    c = (w - 1) / 2; d.rectangle((0, 0, w - 1, h - 1), fill=hx('b08a34')); d.ellipse((0, 0, w - 1, h - 1), fill=hx('f8f2de'), outline=hx(ring))
    for i in range(12):
        a = i * math.pi / 6; R_ = c - 1.6; q = 2.2 if i % 3 == 0 else 1.2; d.line((c + (R_ - q) * math.sin(a), c - (R_ - q) * math.cos(a), c + R_ * math.sin(a), c - R_ * math.cos(a)), fill=hx('2a1c14'))
    d.line((c, c, c, c - c * .74), fill=hx('14141c')); d.line((c + .6, c, c + .6, c - c * .5), fill=hx('14141c')); d.ellipse((c - 1, c - 1, c + 1, c + 1), fill=hx('b08020'))


def _dial(p, x, y, z, r, d=5): p.box((x - r, y - r, z), (x + r, y + r, z + .12), flat('f8f2de', bev=0), faces='south', art={'south': noon}, d=d)


@prop('clock_tall', 1.25)
def clock_tall(p):
    """Long-case clock with a painted moon, brass pendulum behind glass."""
    F = W_MAHOG; p.box((-5.4, 0, -4), (5.4, 1.6, 4), F); p.box((-4.8, 1.6, -3.6), (4.8, 9, 3.6), F); p.box((-3.4, 2.8, 3.6), (3.4, 8, 4), F); p.box((-3.8, 9, -3), (3.8, 24, 2.6), F); p.box((-2.6, 10.4, 2.6), (2.6, 22.6, 2.8), flat('140a06 241410', bev=0))
    p.box((-.25, 13, 2.9), (.25, 22.4, 3.1), M_BRASS); p.rod('z', (0, 12.8), 2.9, 3.4, 1.7, M_GOLD, 8); [p.rod('y', (x, 3), 15 + 2 * i, 20 + i, .6, M_BRASS, 4) for i, x in enumerate((-1.6, 1.6))]
    p.box((-4.8, 24, -3.4), (4.8, 34, 3.4), F); _dial(p, 0, 28.8, 3.42, 3.9); p.box((-4.4, 32.8, 3.4), (4.4, 34, 3.7), M_GOLD); [p.rod('y', (s * 4.4, 3.2), 24.4, 33.6, .5, M_GOLD, 4) for s in (1, -1)]
    p.box((-5.4, 34, -4), (5.4, 35, 4), F); p.box((-3.6, 35, -2.6), (3.6, 36.4, 3), F); p.box((-1.6, 36.4, -1), (1.6, 37.6, 2), F); p.ball(0, 38.6, .6, 1.1, M_GOLD, 3); [p.ball(s * 4.6, 36, 3, .9, M_GOLD, 3) for s in (1, -1)]


@prop('clock_macaw', 1., args=('macaw',))
@prop('clock_leaves', 1., args=('leaves',))
@prop('clock_house', 1., args=('house',))
def clock_carved(p, kind):
    """Carved wooden musical clock of the kind the Arabs changed for macaws; pine-cone weights on two chains."""
    F = wood('2a1408 4e2810 7a441c a8683a cc9460', rough=1.1); D = W_WALNUT
    p.box((-5, 0, 0), (5, 11, 4), F); p.box((-5.6, -.8, 0), (5.6, .2, 4.6), D); _dial(p, 0, 5, 4.02, 3.7)
    for s in (1, -1): p.box((s * .2, 10.6, 0), (s * 7.2, 12, 5), D, rot=('z', -s * 22.5, (0, 13, 2.4)))
    p.box((-3.2, 11, 0), (3.2, 12.6, 3.6), F)
    if kind == 'macaw':
        p.box((-1.2, 13.4, 1), (1.2, 17.4, 3.4), flat('7a1418 b02024 e03c34 ff7a5c')); p.cube(0, 17, 2.4, 2, 2, 2.2, flat('b02024 e03c34 ff7a5c')); p.box((-.5, 16.8, 3.4), (.5, 18, 4.6), flat('f4ead0 ffffff')); [p.box((s * 1.1, 13, .8), (s * 1.8, 17, 3), flat('1c3c8a 2f6cc0 5aa0e8')) for s in (1, -1)]; p.box((-.6, 9.4, .4), (.6, 13.6, 1.4), flat('1c3c8a e8b020 2f6cc0'))
    elif kind == 'leaves':
        for i in range(8): a = i * .7854 + .2; x, y = 6.4 * math.cos(a), 5.6 + 6.6 * math.sin(a); p.box((x - 1.7, y - .8, 1.4), (x + 1.7, y + .8, 4.4), flat('2a4a1c 4a7a2c 7aa84a'), rot=('z', (22.5, 45, -45, -22.5, 22.5, 45, -45, -22.5)[i]))
        p.ball(0, 14.4, 2.6, 1.8, flat('b85a10 e88820 ffb850'), 4)
    else: p.box((-1.4, 11.4, 3.4), (1.4, 14.2, 5), D); p.box((-1, 11.6, 5), (1, 13.6, 5.2), flat('140a06', bev=0)); p.cube(0, 12, 6, 1, 1.2, 1.6, flat('d8a020 f8d040')); p.box((-4.4, 12.6, .4), (-2.4, 16, 2.4), F)
    for x, l in ((-1.8, 11), (2, 7)):
        for k in range(l): p.cube(x, -1.6 - k, 2.4, .4, .7, .4, M_BRASS) if k % 2 == 0 else p.cube(x, -1.6 - k, 2.4, .7, .7, .24, M_BRASS)
        p.lathe(x, 2.4, [(-l - 4.6, -l - 3.4, .7), (-l - 3.4, -l - 1.8, 1.2), (-l - 1.8, -l - .9, .8)], F, 8)
    p.box((-.2, -7, 1.6), (.2, 0, 1.9), D); p.rod('z', (0, -7.6), 1.4, 2, 1.5, M_GOLD, 8)


@prop('clock_brass', .7)
def clock_brass(p):
    """Round brass ship's clock."""
    p.rod('z', (0, 0), 0, 2.4, 7, M_BRASS, 16); p.rod('z', (0, 0), 2.4, 3, 6.4, W_MAHOG, 16); _dial(p, 0, 0, 3.02, 4.8, 5); p.ring('z', (0, 0), 6.4, .9, 3, 3.6, M_GOLD, 16)


@prop('clock_mantel', .7)
def clock_mantel(p):
    """Gilt mantel clock under two columns, a small ship on it."""
    M = flat('8a8078 b8aea4 e0d8cc f8f4ec', mottle=.5, scale=2.4); p.box((-8, 0, -4), (8, 1.6, 4), M); p.box((-7, 1.6, -3), (7, 3, 3), M_GOLD); [p.lathe(s * 5.6, 0, [(3, 4, 1.4), (4, 11, 1), (11, 12, 1.4)], M, 8) for s in (1, -1)]; p.rod('z', (0, 7.4), -2, 2.6, 4.4, M_GOLD, 16); _dial(p, 0, 7.4, 2.62, 3.8)
    p.box((-7, 12, -3), (7, 13.4, 3), M); p.box((-3.6, 13.4, -1), (3.6, 14.6, 1), W_OAK); p.box((-.2, 14.6, -.2), (.2, 19.6, .2), W_OAK); p.box((-2.4, 15.4, -.1), (2.4, 18.8, .1), flat(LINEN))


@prop('clock_alarm', .42)
def clock_alarm(p):
    R_ = flat('5a1014 8a1c20 c03a34 e87a60', gloss=.4); p.rod('z', (0, 7), -2.4, 2.4, 6, R_, 16); _dial(p, 0, 7, 2.42, 5.2, 4); [p.ball(s * 4, 14, 0, 2.6, M_BRASS, 4, 8, .7) for s in (1, -1)]; p.cube(0, 12.8, 0, .8, 3.4, .8, M_IRON); p.cube(0, 15.6, 0, 1.8, 1.2, 1.4, M_IRON); [p.box((s * 3.4 - .6, 0, -.6), (s * 3.4 + .6, 2.6, .6), M_IRON) for s in (1, -1)]


# ------------------------------------------------------------------ bakery
CRUST = Mat('5a2c0c 8a4a16 b87024 dc9a40 f0c274 fbe4b0', lambda c: .56 + .5 * (vn(c.W[..., 0] / 1.4, c.W[..., 1] / 1.2, c.W[..., 2] / 1.4, c.s) - .5) + .18 * c.N[..., 1], bev=.4, form=.35)


def loaf(p, x, y, z, k, r):
    if k == 0: p.rod('y', (x, z), y, y + 1.3, 2.5, CRUST, 8); p.rod('y', (x, z), y + 1.3, y + 2.1, 1.7, CRUST, 8); [p.box((x - 1.4, y + 2.1, z - .7 + i * .7), (x + 1.4, y + 2.24, z - .5 + i * .7), flat('fff4d8')) for i in range(3)]
    elif k == 1: [p.ball(x - 2 + i * 1.3, y + 1, z, 1.15, CRUST, 3, 8, .9) for i in range(4)]
    elif k == 2: p.ring('y', (x, z), 2.4, 1.2, y, y + 1.4, CRUST, 8)
    elif k == 3: p.rod('x', (y + .9, z), x - 2.6, x + 2.6, .95, CRUST, 8); [p.box((x - 1.7 + i * 1.3, y + 1.7, z - .7), (x - 1.4 + i * 1.3, y + 1.96, z + .7), flat('fff0c8')) for i in range(3)]
    else: [p.ball(x - 1.4 + (i % 2) * 2.4, y + .9, z - 1.1 + (i // 2) * 2.2, 1.15, flat('8a4a1c c07a34 e8b060 fff0c8', mottle=.5), 3, 8, .8) for i in range(4)]


@prop('bread_wall', 1.05)
def bread_wall(p):
    """Baker's wall 3 m wide: four slanting boards of loaves, plaits, rings and rolls, paper lace on the edges."""
    F = wood('4a2812 74441f 9c6430 c08a4c e0b478', rough=.9); r = np.random.default_rng(12)
    for x in (-22, -7.6, 7.6, 22): p.box((x - .7, 0, -4), (x + .7, 40, 3.4), F)
    p.box((-22, 0, -4), (22, 40, -3.4), wood('3a2010 5a3418 74441f', rough=.7)); p.box((-23, 40, -4), (23, 42, 4.4), F); p.box((-15, 42, -3), (15, 43.6, 2.6), F)
    for j in range(5):
        y = 3 + j * 7.4; p.box((-22, y - .8, -4), (22, y, 4), F)
        def lace(d, w, h):
            for i in range(w): d.line((i, 0, i, int(h * .45 + h * .5 * abs(math.sin(i * .55)))), fill=hx('fffdf4'))
            for i in range(3, w, 6): d.point((i, 1), hx('b8483a'))
        p.plane('z', 4.1, (-22, y - 2), (22, y - .1), lace, d=3, back=False)
        for i in range(9):
            x = -19.4 + i * 4.85
            if min(abs(x - q) for q in (-7.6, 7.6)) < 2: x += 1.2 if x < 0 else -1.2
            if r.random() > .1: loaf(p, x, y, r.uniform(-.8, 1), (j + (i // 3)) % 5 if r.random() < .8 else int(r.integers(5)), r)


@prop('trough', 1.)
def trough(p):
    """Kneading trough on legs, dough rising over the rim under a cloth."""
    F = wood('4a2812 74441f 9c6430 c08a4c e0b478', plank=2); [p.box((sx * 11 - 1, 0, sz * 4.4 - 1), (sx * 11 + 1, 10, sz * 4.4 + 1), F) for sx in (1, -1) for sz in (1, -1)]; p.box((-14, 9, -6), (14, 10.4, 6), F); [p.box((-14.6, 10, s * 6 - .6), (14.6, 15, s * 6 + .6), F) for s in (1, -1)]; [p.box((s * 14 - .6, 10, -6), (s * 14 + .6, 15, 6), F) for s in (1, -1)]
    Do = flat('c8b088 e4d2ac f6eaCC fffaea'.lower(), base=.62, mottle=.3); p.ball(-5.5, 13.4, 0, 6, Do, 4, 8, .62); p.ball(5, 13.6, 0, 5.6, Do, 4, 8, .66); p.box((3, 15.4, -7), (12, 17.4, 7), cloth(LINEN, 'z', 3, .2)); p.box((3, 11, 6.7), (12, 17, 7.2), cloth(LINEN, 'y', 3, .2)); _petals(p, np.random.default_rng(2), 3, (-9, -3), (-2, 3), 17.1, .8)


@prop('peel_loaves', 1.)
def peel_loaves(p):
    """Long peel with three loaves on it, leaning or lying."""
    p.box((-.6, 0, -24), (.6, 1, 6), W_PINE); p.box((-6, 0, 6), (6, .8, 23), W_PINE); r = np.random.default_rng(1); loaf(p, -2.4, .8, 10, 0, r); loaf(p, 2.6, .8, 13.6, 3, r); loaf(p, -1.6, .8, 18.6, 2, r)


# ------------------------------------------------------------------ widow, telegraph
@prop('ledger_lamp', .7)
def ledger_lamp(p):
    """Seventeen bills on a spike beside a green-shaded lamp."""
    p.rod('y', (-4, 0), 0, .8, 2.4, M_IRON, 8); p.rod('y', (-4, 0), .8, 9, .2, M_IRON); [p.box((-6.4, 1 + i * .36, -2), (-1.6, 1.3 + i * .36, 2), flat('d8caa0 f4ead0'), rot=('y', (0, 22.5, -22.5)[i % 3])) for i in range(17)]
    p.lathe(4, 0, [(0, 1, 2.8), (1, 8, .7)], M_BRASS, 8); p.box((-.4, 8, -2.6), (8.4, 11, 2.6), flat('0e3a24 1c6a3e 3aa060 8ad0a0', gloss=.5)); p.box((0, 7.8, -2.2), (8, 8.05, 2.2), flat('fff0b8', bev=0), light=13)


@prop('battery_shelf', 1.)
def battery_shelf(p):
    """Two boards with ten glass cells, zinc and copper in blue water, wires from one to the next."""
    G = glass('2a5a6a 5a9cb0 a8dcec e4f8ff', 90, 220, 170)
    for j in range(2):
        y = j * 9; p.box((-15, y - 1, -3.4), (15, y, 3.4), W_PINE)
        for i in range(5):
            x = -12 + i * 6; p.rod('y', (x, 0), y, y + 5, 2.1, G, 8); p.rod('y', (x, 0), y + .3, y + 3.6, 1.7, flat('1a5a8a 2a80b8 5ab0dc'), 8, caps='hi'); p.box((x - .3, y + 1, -.9), (x + .3, y + 6, .1), M_COPPER); p.box((x + .5, y + 1, .2), (x + 1.1, y + 6, .9), flat(STEEL))
            if i < 4: p.box((x + .8, y + 5.8, .3), (x + 5.8, y + 6.1, .6), flat('8a1c20 c03a34'))
    p.box((-15, -5, -3.4), (-14, 9, -2.4), W_PINE); p.box((14, -5, -3.4), (15, 9, -2.4), W_PINE)


@prop('rain_chart', 1.)
def rain_chart(p):
    """Barograph that has drawn the same line for years."""
    p.box((-7, 0, -4), (7, 1.4, 4), W_MAHOG); p.rod('y', (3, 0), 1.4, 7, 2.6, flat('e8dcc0 fbf4e0'), 8, art={'south': lambda d, w, h: d.line((0, h // 2, w, h // 2 + 1), fill=hx('2a4a9a'))}); p.rod('y', (-4, 0), 1.4, 4.4, 1.7, M_BRASS, 8); p.box((-4, 4.6, -.2), (2, 5, .2), M_BRASS)
    G = glass(GLASSW, 26, 190, 130); p.box((-7, 1.4, -4), (7, 9, 4), G); p.box((-7.2, 9, -4.2), (7.2, 9.8, 4.2), W_MAHOG)
