"""More models of the south blocks (used by zone_south): the lions' heads of the theatre, stencilled wall borders, photographs, stage scenery."""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import es, props_a as P, props_b as pb
from .props_a import hx

STONE = '8a7450 ab9468 c8b184 ddc99d ece0bc f8f0d4'
MANE, GILD, DARK = '5a2410 86380f b0541a d07a2c eaa352 f8cd86', '8a5a10 b07a18 d6a432 efc95c fbe696 fffad0', '2a1008 4a1c0e 6e2c14 8e4420'


# ------------------------------------------------------------------ the lion
def _lion(p):
    """Lion's head for a ticket window, carved limestone with a painted mane: 46 wide, 48 high, 20 deep. x -7.5..7.5, y 5..15 is the open mouth; its back lies on the wall plane z=0."""
    st = P.fur(STONE, base=.6); face = P.flat(STONE, base=.68, mottle=.13, scale=3.2, bev=1.3); lip = P.flat('4a1810 6e2618 943a26 b45a3e'); nose = P.flat('1c0e0c 341a16 4c2a22 6a4034', gloss=.3)
    m1, m2, m3 = P.wood(DARK + ' b05a24', rough=1.5, base=.6), P.wood(MANE, rough=1.6, base=.55), P.wood(GILD, rough=1.4, base=.5); black = P.flat('08060a 140e12 241a1e')
    cy = 25
    for i in range(16):                                           # mane: three crowns of locks, the outer one dark
        a = i * 22.5
        if 135 < a < 225: continue                                # nothing below the jaw
        with p.at(0, cy, 0, 'z', -a):
            L = 22.6 if i % 2 else 20.6; h = L if a in (0, 22.5, 337.5) or True else L
            p.box((-3.4, 9, .2), (3.4, h - 2.4, 4.6), m1); p.box((-2.3, h - 2.6, .6), (2.3, h, 3.6), m1); p.box((-1, 12, 4.4), (1, h - 1.4, 5.6), m1)
    for i in range(16):
        a = i * 22.5
        if 135 < a < 225: continue
        with p.at(0, cy, 4, 'z', -a):
            q = i % 2; L = 18.2 - 1.6 * q
            p.box((-2.6, 7, .4 + q), (2.6, L - 2, 4.4 + q), m2); p.box((-1.7, L - 2.2, .8 + q), (1.7, L + .4, 3.6 + q), m2); p.box((-.8, 9, 4.2 + q), (.8, L - 1, 5.4 + q), m3 if q else m2)
    for a in (-67.5, -45, -22.5, 0, 22.5, 45, 67.5):               # short gilded curls round the forehead
        with p.at(0, cy + 1, 8, 'z', -a): p.box((-2.1, 8.6, .2), (2.1, 14.2, 3.4), m3); p.box((-1.2, 13.8, .6), (1.2, 15.6, 2.8), m3)
    p.box((-15.6, 16, 0), (15.6, 35, 3.2), m1); p.box((-11.4, 34, 0), (11.4, 41, 3), m1)
    # skull
    p.box((-12.4, 15, 2), (12.4, 33, 9.4), face); p.box((-10, 32, 2.4), (10, 36, 10), face); p.box((-13.6, 17, 2), (13.6, 29, 7.8), face); p.box((-7, 28, 9), (7, 35, 11.4), face)
    p.box((-.5, 29.6, 11.2), (.5, 34, 11.7), P.flat(STONE, base=.3)); [p.box((s * 2.6, 31, 11.2), (s * 3.4, 34.4, 11.6), P.flat(STONE, base=.35)) for s in (1, -1)]
    for s in (1, -1):
        # ears
        p.box((s * 9.4, 35, 3), (s * 15.6, 41.4, 7), face); p.box((s * 10.6, 41, 3.4), (s * 14.4, 43, 6.6), face); p.box((s * 10.8, 35.6, 6.6), (s * 14.2, 40.4, 7.4), P.flat('7a3a26 a4553a c87a58')); p.box((s * 10.2, 33.6, 5), (s * 15, 36, 8.6), m3)
        # cheeks beside the mouth and their whisker locks
        p.box((s * 7.6, 1.6, 2), (s * 13.6, 19, 8.6), face); p.box((s * 8.6, 13.4, 8), (s * 13, 20, 11), face); p.box((s * 13.2, 4, 1.6), (s * 16, 17, 7), m2); p.box((s * 11.4, .6, 2.4), (s * 15, 8, 8.8), m3)
        # eyes: sunk, outlined, amber, looking slightly down
        p.box((s * 3.4, 23, 9.2), (s * 10.6, 28.4, 10), black); p.box((s * 4, 23.6, 9.8), (s * 10, 27.8, 10.5), P.flat('d8c8a0 f0e8cc fffbe8'))
        p.box((s * 5, 23.6, 10.2), (s * 8.8, 27.8, 10.9), P.flat('8a4a08 c87c10 f0ac20 ffd860', gloss=.5), light=6); p.box((s * 6.1, 23.8, 10.6), (s * 7.7, 27.4, 11.2), black); p.box((s * 6.9, 26, 11), (s * 7.9, 27.1, 11.4), P.flat('fffbe8 ffffff'))
        p.box((s * 3.2, 22, 9.4), (s * 10.4, 23.4, 11.6), face); p.box((s * 3.6, 21.2, 9), (s * 9.6, 22.4, 12), face)
        with p.at(s * 7.4, 29.2, 9.6, 'z', s * 22.5): p.box((-5.2, -1, 0), (5.2, 1.8, 3.8), face); p.box((-5, -1.5, 1.6), (5, -.9, 3.6), P.flat(STONE, base=.2))
        # muzzle pad with whisker holes
        p.box((s * .3, 14.8, 7), (s * 9, 20.6, 16.4), face); p.box((s * .8, 15.4, 16), (s * 7.6, 19.8, 17.8), face); p.box((s * 8.4, 15.6, 6), (s * 11.2, 19.8, 14), face)
        for x, y in ((2.6, 16.6), (4.6, 17.4), (6.6, 16.6), (3.4, 18.6), (5.8, 18.8)): p.cube(s * x, y, 17.8, .7, .7, .5, black)
        p.box((0, 14.3, 7), (s * 9.4, 15, 16.8), lip); p.box((s * 7.4, 3.8, 6), (s * 8.3, 14.8, 9.4), lip)
        # teeth
        p.box((s * 5.2, 10, 13), (s * 7.4, 14.6, 15.8), P.china('b8a890 e4dcc8 fffaf0 ffffff')); p.box((s * 5.7, 8.6, 13.6), (s * 7, 10.2, 15.2), P.china('d8ccb4 f4ecd8 fffaf0 ffffff'))
        p.box((s * 5, 4.8, 12.6), (s * 6.8, 8, 14.8), P.china('b8a890 e4dcc8 fffaf0 ffffff'))
        for x in (1.2, 3.1): p.box((s * (x - .8), 13, 13.8), (s * (x + .8), 14.6, 15.6), P.china('c8bca4 ece4d0 fffaf0')); p.box((s * (x - .75), 4.8, 13.4), (s * (x + .75), 6.2, 15), P.china('c8bca4 ece4d0 fffaf0'))
    # nose
    p.box((-3.8, 19, 9), (3.8, 31, 13.4), face); p.box((-4.8, 18.6, 11), (4.8, 24, 16.4), face); p.box((-4.7, 20.2, 15.6), (4.7, 23.6, 19), nose); p.box((-3.1, 18.6, 15.8), (3.1, 20.4, 18.6), nose)
    for s in (1, -1): p.box((s * 1.4, 19.8, 18.7), (s * 3.6, 21.6, 19.2), black)
    p.box((-.4, 14.9, 17.4), (.4, 18.8, 18.3), lip)
    # lower jaw: the counter, with a tongue on it, and the beard
    p.box((-8.4, 0, 3), (8.4, 4, 14.6), face); p.box((-7, .4, 14), (7, 4.6, 17), face); p.box((-7.4, 3.8, 5), (7.4, 4.9, 13), lip); p.box((-3.8, 4.7, 4), (3.8, 5.5, 13.4), P.flat('8a2c30 b8484a d8706a f0a098', mottle=.1)); p.box((-.3, 5.3, 4), (.3, 5.7, 12.6), P.flat('8a2c30 b8484a'))
    for x, h in ((-5.6, 3.4), (-2.9, 4), (0, 4.4), (2.9, 4), (5.6, 3.4)): p.box((x - 1.3, 0, 15.6), (x + 1.3, h, 18.2 + h / 6), m2 if x % 5.8 else m3)


OWN = {'south_lion': (_lion, 3., 3, dict(far=9.))}


# ------------------------------------------------------------------ mirrors
def _reflection(kind):
    """What the crystal shows: the red bedroom, the pink dressing room, or the bed seen from the ceiling."""
    def art(d, w, h):
        r = np.random.default_rng(w * 7 + h); X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); im = np.zeros((h, w, 3))
        put = lambda m, c: im.__setitem__(m, np.array(hx(c)[:3], float))
        if kind == 'red':
            put(Y < 2, '7c3a34'); put(Y < .13, '3c241e'); put(Y > .8, '8c938e'); put((Y > .8) & ((X * 6).astype(int) + (Y * 14).astype(int) & 1 == 0), '4f8f90'); put((Y > .62) & (Y < .8), '40251f')
            put((X > .52) & (Y > .2) & (Y < .9), '6e2f78'); put((X > .6) & (X < .94) & (Y > .27) & (Y < .66), '4a1c26'); put((X > .56) & (Y > .66) & (Y < .84), 'b3372f'); put((X > .6) & (Y > .6) & (Y < .67), 'e8dccc')
            put((X > .08) & (X < .34) & (Y > .22) & (Y < .74), 'a92f2c'); put((X > .17) & (X < .25) & (Y > .26) & (Y < .7), 'dfe9ea')
            for i in range(7): x = .3 + i * .055; put((abs(X - x) < .012) & (Y > .13) & (Y < .2), 'ffe9a0'); put((abs(X - x) < .02) & (Y > .2) & (Y < .225), 'd8a83c')
        elif kind == 'pink':
            put(Y < 2, 'd99a92'); put(Y > .66, '7e3230'); put((X > .1) & (X < .36) & (Y > .2) & (Y < .95), '9c2336'); put((X > .15) & (X < .31) & (Y > .08) & (Y < .2), 'ecd9c0'); put((X > .62) & (X < .9) & (Y > .3) & (Y < .95), '6a3a8c')
            put((X > .58) & (X < .94) & (Y > .22) & (Y < .3), '3a1c48'); put((X > .42) & (X < .56) & (Y > .12) & (Y < .4), 'f6e7b2')
        elif kind == 'dead': put(Y < 2, '4c5a50'); put(Y > .55, '39453a'); put((X > .5) & (X < .9) & (Y > .3) & (Y < .8), '2c332c')
        im = im * (.9 + .16 * (1 - Y[..., None])) + (r.random((h, w, 1)) - .5) * 9; q = (X * w + Y * h * .9) % (w * .95)
        im = im * .74 + np.array([176, 196, 204]) * .26; im[(q > w * .16) & (q < w * .26)] = im[(q > w * .16) & (q < w * .26)] * .72 + 72; im[(q > w * .31) & (q < w * .34)] = im[(q > w * .31) & (q < w * .34)] * .8 + 48
        if kind == 'dead':
            im *= .62; [im.__setitem__((min(h - 1, int(h * .4 + math.sin(a) * t)), min(w - 1, int(w * .45 + math.cos(a) * t))), 190) for a in (.3, 1.4, 2.6, 3.9, 5.2) for t in range(int(w * .55)) if 0 <= h * .4 + math.sin(a) * t < h and 0 <= w * .45 + math.cos(a) * t < w]
            im[(P.vn(X * 9, Y * 9, 0 * X, 3) > .66)] = hx('4c5c3a')[:3]
        d._image.paste(Image.fromarray(np.clip(np.round(im / 6) * 6, 0, 255).astype(np.uint8)))
    return art


def _crystal(w, h, kind='red'):
    """Rock crystal in a carved gilt frame, for a wall; its back at the north side. kind None: the frame alone, to look through; 'dead': blind, cracked, green."""
    def draw(p):
        g = P.metal(P.BRASS, patina='2c3a24 4a5c38 6e8450 98a870', base=.36) if kind == 'dead' else P.M_GOLD; x, t = w / 2, 1.9
        if kind: p.box((-x, 0, 0), (x, h, .7), P.flat('8898a0'), art={'south': _reflection(kind)})
        for s in (1, -1): p.box((s * (x - .4), -t, 0), (s * (x + t), h + t, 1.6), g); p.box((s * (x + .2), 0, 1.4), (s * (x + t - .5), h, 2.1), g)
        p.box((-x, h - .4, 0), (x, h + t, 1.6), g); p.box((-x, -t, 0), (x, .4, 1.6), g); p.box((-x * .6, h + t - .2, .2), (x * .6, h + t + 1.6, 1.8), g); p.box((-x * .3, h + t + 1.4, .3), (x * .3, h + t + 3.4, 2), g); p.box((-1.4, h + t + 3, .5), (1.4, h + t + 5, 2.3), g)
        p.box((-1.1, h + t + .4, 1.8), (1.1, h + t + 2.6, 2.6), P.flat('5a1020 9c2034 d84a58 ff9aa0', gloss=.6))
        for s in (1, -1):
            for y in (-t, h + t - 2.4): p.cube(s * (x + .7), y, 1.2, 3.8, 3.4, 2.6, g); p.cube(s * (x + .7), y + .8, 2.6, 1.8, 1.8, .8, P.M_BRASS)
            with p.at(s * x * .62, h + t + .4, 1, 'z', s * 22.5): p.box((-x * .32, 0, -.6), (x * .32, 1.4, .8), g)
            with p.at(s * x * .5, -t - .3, 1, 'z', -s * 22.5): p.box((-x * .34, -1, -.6), (x * .34, .3, .6), g)
            p.cube(s * (x + 2.4), h * .5 - 2, .9, 1.6, 4, 1.4, g); p.cube(s * (x + 3.2), h * .5 - .8, .9, 1.4, 1.6, 1.2, g)
        p.box((-2.4, -t - 2.2, .2), (2.4, -t + .2, 2), g)
    return draw


def _bulbs(p):
    """Dressing-table mirror with a ring of burning electric bulbs, photographs and a dried rose stuck in the frame. 34 wide, 27 high; its back at the north side."""
    w = P.W_MAHOG; p.box((-15, 0, 0), (15, 25, 1), w); p.box((-12, 3, .8), (12, 22, 1.4), P.flat('8898a0'), art={'south': _reflection('pink')}); g = P.M_BRASS
    for s in (1, -1): p.box((s * 15, -1, 0), (s * 16.4, 26, 1.6), w)
    p.box((-16.4, 25, 0), (16.4, 26.6, 1.8), w); p.box((-16.4, -1.4, 0), (16.4, 0, 2.6), w)
    for x, y in [(x, y) for x in (-13.5, 13.5) for y in (3, 8, 13, 18, 23.4)] + [(x, 23.6) for x in (-8.4, -2.8, 2.8, 8.4)]:
        p.cube(x, y - .9, 1.1, 1.6, 1.8, .8, g); p.cube(x, y - 1, 2.3, 1.9, 2, 1.8, P.flat('ffd070 fff0b0 fffbe0', ao=0, bev=0), light=15); p.cube(x, y - .5, 3.3, 1, 1, .5, P.flat('fff6d0 ffffff', ao=0, bev=0), light=15)
    ph = P.paper(P.PAPER)
    def snap(d, w, h): d.rectangle((1, 1, w - 2, h - 2), fill=hx('5a4630')); d.ellipse((w * .3, h * .2, w * .7, h * .6), fill=hx('c8a880')); d.rectangle((w * .2, h * .62, w * .8, h - 2), fill=hx('2a1c18'))
    p.box((8.4, 3.4, 1.4), (11.6, 7.6, 1.7), ph, art={'south': snap}, rot=('z', 22.5)); p.box((-11.6, 16, 1.4), (-8.6, 20, 1.7), ph, art={'south': snap}, rot=('z', -22.5))
    p.cube(-10.4, 3.2, 1.8, .5, 5, .5, P.flat('2c4a1c 4f7a30')); p.cube(-10.4, 7.6, 1.9, 2.2, 2.2, 1.6, P.flat('5e1828 93284f b84a5a'))


# ------------------------------------------------------------------ flat pictures: borders, wallpaper, photographs, painted advertisements, stage flats, things lying on a floor
FLAT = {}


def flat(name, w, h, px=1, back=False):
    """Registers a picture model w x h units; the function returns the PIL picture of w*px x h*px texels."""
    def dec(fn): FLAT[name] = (fn, w, h, px, back); return fn
    return dec


def flat_write(name):
    from . import rp
    fn, w, h, px, back = FLAT[name]; im = fn().convert('RGBA'); n = 16
    while n < max(im.size): n *= 2
    sq = Image.new('RGBA', (n, n), (0, 0, 0, 0)); sq.paste(im, (0, 0)); rp.texture('item/' + name, sq); uv = [0, 0, im.width * 16 / n, im.height * 16 / n]
    e = rp.box((8 - w / 2, 8 - h / 2, 7.98), (8 + w / 2, 8 + h / 2, 8.02), {'south': '#0', 'north': '#0'}, 'south north' if back else 'south', uv={'south': uv, 'north': [uv[2], 0, 0, uv[3]]})
    rp.model(name, [e], {'0': 'item/' + name}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})


def _rows(rows, pal, n):
    """Pattern from text rows, repeated to n texels."""
    a = np.zeros((len(rows), len(rows[0]), 4), np.uint8)
    for y, q in enumerate(rows):
        for x, ch in enumerate(q):
            if ch in pal: a[y, x] = hx(pal[ch])
    return np.tile(a, (1, -(-n // a.shape[1]), 1))[:, :n]


_FLOR = ("................", ".......##.......", "..o...####...o..", ".ooo..####..ooo.", "..o....##....o..", "...g...gg...g...", "....gggggggg....", "gggg........gggg")
_GRECA = ("########", "........", "#######.", "#.....#.", "#.###.#.", "#.#...#.", "#.#####.", "########")
_ROMBO = ("....##....", "...#oo#...", "..#oggo#..", ".#oggggo#.", ".#oggggo#.", "..#oggo#..", "...#oo#...", "....##....")
_ONDA = ("...####.........", "..#....#........", ".#..##..#.......", ".#.#..#.#.....g.", "#..#....#....gog", ".#..####..##..g.", "..##....##..##..", "................")
_AVE = ("...o....................", "..ooo...........g...g...", ".#ooooo..........g.g....", "..ooooooo.....g...g...g.", "...oooo.oo.....ggggggg..", "....g.g...........g.....", "gggggggggggggggggggggggg", "........................")
_ARCO = ("#......##......#", ".#....#..#....#.", ".#....#..#....#.", "..#..#.oo.#..#..", "...##..oo..##...", ".g....g..g....g.", "ggg..gggggg..ggg", ".g....g..g....g.")
CENEFAS = {                                                          # pattern, colours, rail block colours
    'flor': (_FLOR, {'#': 'b8392c', 'o': 'd9a02c', 'g': '3f6b4a'}, '3a1c14 5e2a1c 7a3a24'), 'greca': (_GRECA, {'#': '2c5e64'}, '16282c 24464c 366a70'), 'rombo': (_ROMBO, {'#': '7a2a20', 'o': 'd2a044', 'g': 'f0dfb4'}, '2c1a12 4a2c1c 6a4228'),
    'onda': (_ONDA, {'#': '2a4f86', 'g': '7fb0d0', 'o': 'f2e2a8'}, '1c2c4a 2c466e 44669a'), 'ave': (_AVE, {'o': 'c8602c', '#': 'e0a83c', 'g': '4a7440'}, '2a2014 4c3a20 6c5430'), 'arco': (_ARCO, {'#': '8c2f3c', 'o': 'd8a848', 'g': '4c6e50'}, '2c0f14 4e1a22 74303a'),
    'verde': (_GRECA, {'#': '3c6a48'}, '1c2c1c 2e4a30 446a46'), 'oro': (_FLOR, {'#': 'c89030', 'o': 'e8c468', 'g': '8c6420'}, '5a3a10 8c6420 c89a3c'), 'lila': (_ARCO, {'#': '7a3c66', 'o': 'e0b060', 'g': '4a6a5a'}, '2c1226 4c2040 6e345e')}


def _cenefa(k, n):
    """n metres of stencilled border over a moulded rail (rail: a real box, border: flat)."""
    from . import rp
    rows, pal, rail = CENEFAS[k]; im = np.zeros((32, 64, 4), np.uint8); a = _rows(rows, pal, 48); r = np.random.default_rng(5); im[:8, :48] = a
    m = r.random((8, 48)) < .07; im[:8, :48][m] = 0                 # a few bare spots, as a brush leaves them
    R = P.R(rail, 5).astype(np.uint8); im[8:12, :48, 3] = 255
    for y, l in enumerate((4, 2, 1, 0)): im[8 + y, :48, :3] = R[l]
    nm = f'south_cen_{k}'
    sq = np.zeros((64, 64, 4), np.uint8); sq[:32] = im; rp.texture('item/' + nm, sq) if n == 1 else None
    x0, x1 = 8 - 8 * n, 8 + 8 * n; u = 16 * n * 16 / 64
    e = [rp.box((x0, 6.9, 8), (x1, 8.7, 9.1), '#0', 'south up down', uv={'south': [0, 2, u, 2.6], 'up': [0, 2, u, 2.25], 'down': [0, 2.75, u, 3]}), rp.box((x0, 8.9, 7.98), (x1, 16.9, 8.02), '#0', 'south', uv={'south': [0, 0, u, 2]})]
    rp.model(f'{nm}_{n}', e, {'0': 'item/' + nm}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})


def _tileimg(rows, pal, base, w, h, noise=6, seed=1):
    r = np.random.default_rng(seed); a = np.zeros((h, w, 3)); a[:] = hx(base)[:3]; H, W = len(rows), len(rows[0])
    for y in range(h):
        for x in range(w):
            ch = rows[y % H][(x + (W // 2 if (y // H) % 2 else 0)) % W]
            if ch in pal: a[y, x] = hx(pal[ch])[:3]
    a += (r.random((h, w, 1)) - .5) * noise; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


_DAMASK = (".......ii.......", "......i##i......", ".....i####i.....", "..i..i#oo#i..i..", ".i#i.i#oo#i.i#i.", "i###i.i##i.i###i", "i#o##i.ii.i##o#i", ".i#o##i..i##o#i.", "..i###i..i###i..", "...iii.ii.iii...", "......i##i......", ".....i#oo#i.....", "......i##i......", ".......ii.......", "................", "................")
_ROSES = ("s..............s", "s......rr......s", "s.....rRRr.....s", "s.....rRPr.....s", "s..g...rr..g...s", "s..gg..g..gg...s", "s...gggggg.....s", "s......g.......s", "s......g.......s", "s.....g........s", "s.....g........s", "s......g.......s", "s......g.......s", "s.......g......s", "s.......g......s", "s......g.......s")
_LEAVES = ("..........d.....", "...ll....d......", "..llll..d...ll..", "...llld.d..llll.", ".....ldd..lll...", "......dd.ll.....", ".......dd.......", "...ll..d........", "..llll.d..ll....", "...lll.d.llll...", ".....lldlll.....", ".......d........", ".......d........", "......d.........", ".....d..........", "....d...........")
_SPRIG = ("................", "......b.........", ".....bwb........", "......b.........", "......g.........", "....g.g.g.......", ".....ggg........", "......g.........")
WALLPAPER = {
    'damask': (_DAMASK, {'i': '8f2b26', '#': 'a5402c', 'o': 'd3a03a'}, '6e1c1f'), 'roses': (_ROSES, {'s': 'e9c3b4', 'r': 'c2485a', 'R': 'd96a72', 'P': 'f6c4bc', 'g': '6d8a58'}, 'f3dccb'), 'leaves': (_LEAVES, {'l': '6f9a5a', 'd': '3f6a44'}, 'dfe2c0'),
    'sprig': (_SPRIG, {'b': '3f68a0', 'w': 'f4f2e0', 'g': '5f8f78'}, 'd6e2e2'), 'yellow': (_DAMASK, {'i': 'dba84a', '#': 'e2b65c', 'o': 'b0592c'}, 'cf9838')}


def _paper(k, w, h):
    rows, pal, base = WALLPAPER[k]; return lambda: _tileimg(rows, pal, base, w * 16, h * 16)


for _k in WALLPAPER:
    for _w in (1, 2, 3):
        for _h in (1, 2, 3): flat(f'south_wp_{_k}_{_w}{_h}', _w * 16, _h * 16)(_paper(_k, _w, _h))


@flat('south_flood', 48, 40, 2)
def _flood():
    """What four years, eleven months and two days of water leave on a red wall: tide lines, algae, mould, plaster gone."""
    r = np.random.default_rng(31); h, w = 80, 96; X, Y = np.meshgrid(np.arange(w), np.arange(h)); a = np.zeros((h, w, 4))
    n = lambda s, k: P.vn(X / s, Y / s, 0 * X, k); wet = 33 + 3 * n(9, 2) * 2
    low = Y > wet; g = np.array(hx('3f5a34')[:3]) * (.7 + .5 * n(5, 3)[..., None]) + np.array(hx('1c2418')[:3]) * .3; a[low, :3] = g[low]; a[low, 3] = (150 + 90 * n(7, 4) + (Y - wet) * 1.2)[low]
    for d, c, al in ((0, 'b9b48c', 210), (6, '8f9470', 150), (11, 'a8a67c', 120), (-5, '5c4a34', 130)): m = np.abs(Y - wet - d) < .9; a[m] = (*hx(c)[:3], al)
    up = (~low) & (n(6, 8) > .62 + .25 * (wet - Y) / 34); a[up] = np.concatenate([np.full((up.sum(), 3), hx('2c2f26')[:3]), (170 * n(3, 9)[up] + 40)[:, None]], 1)
    for _ in range(26): x = int(r.integers(w)); y0 = int(r.integers(0, 20)); L = int(r.integers(10, 34)); a[y0:y0 + L, x] = (*hx(('5a4a3a', '3a4430', '6e6a52')[int(r.integers(3))])[:3], 120)
    hole = n(11, 12) > .71; edge = (n(11, 12) > .675) & ~hole; a[edge] = (*hx('d8ccb0')[:3], 235); a[hole] = np.concatenate([np.array(hx('9c6c4a')[:3]) * (.8 + .35 * n(2.2, 14)[hole][:, None]), np.full((hole.sum(), 1), 255)], 1)
    bl = hole & ((Y % 6 == 0) | ((X + (Y // 6 % 2) * 6) % 12 == 0)); a[bl] = (*hx('5e4030')[:3], 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


for _w in (1, 2, 3):
    for _o in range(7 - _w): flat(f'south_fl_{_w}_{_o}', _w * 16, 40, 1)(lambda _w=_w, _o=_o: _flood().crop((_o * 16, 0, (_o + _w) * 16, 80)))


@flat('south_ceiling', 48, 48, 2.3333)
def _ceiling():
    """The bedroom of Petra Cotes as the mirrors overhead see it: bed, rug, tiles, dressers, in gilt lattice. Six by seven metres."""
    im = Image.new('RGB', (112, 112), hx('9aa19c')[:3]); d = ImageDraw.Draw(im); q = 112 / 6; z = 112 / 7
    for i in range(14):
        for j in range(12): d.rectangle((j * q / 2, i * z / 2, (j + 1) * q / 2, (i + 1) * z / 2), fill=hx(('8a9a98', '5f9698', 'c4c8c0')[(i * 2 + j * 3) % 3])[:3])
    d.rectangle((q, 2 * z, 5 * q, 5.6 * z), fill=hx('2a1614')[:3]); d.rectangle((q + 4, 2 * z + 4, 5 * q - 4, 5.6 * z - 4), fill=hx('9c3a2c')[:3]); d.rectangle((q * 2, 2.7 * z, 4 * q, 4.9 * z), fill=hx('4c3a5c')[:3]); d.rectangle((q * 2.5, 3.2 * z, 3.5 * q, 4.4 * z), fill=hx('d8c8b0')[:3])
    d.rectangle((2 * q, 0, 4 * q, 2 * z), fill=hx('b3372f')[:3]); d.rectangle((2 * q, 0, 4 * q, .5 * z), fill=hx('f0e6d8')[:3]); [d.rectangle((2 * q + 3 + i * 8, 5, 2 * q + 9 + i * 8, 11), fill=hx(c)[:3]) for i, c in enumerate(('d8b040', 'c03a34', 'e090a0', '6e3a80'))]
    for x in (2 * q - 2, 4 * q - 3): [d.rectangle((x, y, x + 5, y + 5), fill=hx('6e2f78')[:3]) for y in (0, 2 * z - 5)]
    d.rectangle((0, 2.6 * z, q, 4.6 * z), fill=hx('3a241c')[:3]); d.rectangle((3, 3 * z, q - 3, 4.2 * z), fill=hx('e4ddd0')[:3]); d.rectangle((5 * q, 2.6 * z, 6 * q, 4.6 * z), fill=hx('33201a')[:3]); d.rectangle((0, 6 * z, q, 7 * z), fill=hx('5c3274')[:3])
    d.ellipse((2.4 * q, 3.2 * z, 3.6 * q, 4.4 * z), outline=hx('f0cc68')[:3], width=2); [d.rectangle((3 * q + 10 * math.cos(a) - 1, 3.8 * z + 9 * math.sin(a) - 1, 3 * q + 10 * math.cos(a) + 1, 3.8 * z + 9 * math.sin(a) + 1), fill=hx('fff2b0')[:3]) for a in np.arange(8) * .785]
    a = np.asarray(im, float) * .72 + np.array([178, 198, 208]) * .28; X, Y = np.meshgrid(np.arange(112), np.arange(112)); s = (X + Y) % 47; a[(s > 5) & (s < 11)] += 30; a[(s > 14) & (s < 16)] += 20; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k in range(4): x = round(k * 111 / 3); d.line((x, 0, x, 111), fill=hx('8a5c14')[:3], width=4); d.line((x, 0, x, 111), fill=hx('e8bc50')[:3], width=2)
    for k in range(4): y = round(k * 111 / 3); d.line((0, y, 111, y), fill=hx('8a5c14')[:3], width=4); d.line((0, y, 111, y), fill=hx('e8bc50')[:3], width=2)
    [d.rectangle((round(i * 111 / 3) - 3, round(j * 111 / 3) - 3, round(i * 111 / 3) + 3, round(j * 111 / 3) + 3), fill=hx('f6dc88')[:3]) for i in range(4) for j in range(4)]
    return im.convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)              # the ceiling shows it mirrored


@flat('south_sheen', 48, 48, 2)
def _sheen():
    """The faint glitter of a pane that is not there."""
    X, Y = np.meshgrid(np.arange(96), np.arange(96)); a = np.zeros((96, 96, 4), np.uint8); a[..., :3] = hx('cfe4ec')[:3]; a[..., 3] = 27; q = (X + Y) % 88
    a[(q > 18) & (q < 30), 3] = 48; a[(q > 36) & (q < 39), 3] = 42; e = np.minimum(np.minimum(X, 95 - X), np.minimum(Y, 95 - Y)); a[e < 2, 3] = 90; return Image.fromarray(a)


# photographs, 48 x 64 texels, sepia
def _sepia(v): return tuple(int(q) for q in np.array(hx('1c100a')[:3]) * (1 - v) + np.array(hx('ecd9b0')[:3]) * v)


def _photo(k):
    im = Image.new('RGB', (48, 64), _sepia(.93)); d = ImageDraw.Draw(im); r = np.random.default_rng(k + 40); s = _sepia
    d.rectangle((3, 3, 44, 54), fill=s(.74)); d.rectangle((3, 41, 44, 54), fill=s(.5)); d.rectangle((3, 40, 44, 41), fill=s(.38))
    def man(x, y, h, v=.14, hat=True, face=.72, legs=True):
        w = h / 9; d.rectangle((x - 1.6 * w, y - h * .74, x + 1.6 * w, y - h * .4), fill=s(v)); d.rectangle((x - .9 * w, y - h * .94, x + .9 * w, y - h * .74), fill=s(face))
        if legs: d.rectangle((x - 1.3 * w, y - h * .4, x - .3 * w, y), fill=s(v + .06)); d.rectangle((x + .3 * w, y - h * .4, x + 1.3 * w, y), fill=s(v + .06))
        else: d.polygon(((x - 1.4 * w, y - h * .5), (x + 1.4 * w, y - h * .5), (x + 2.6 * w, y), (x - 2.6 * w, y)), fill=s(v + .04))
        if h > 20: d.rectangle((x - .6 * w, y - h * .87, x - .3 * w, y - h * .85), fill=s(.1)); d.rectangle((x + .3 * w, y - h * .87, x + .6 * w, y - h * .85), fill=s(.1)); d.rectangle((x - 2.3 * w, y - h * .72, x - 1.6 * w, y - h * .42), fill=s(v + .08)); d.rectangle((x + 1.6 * w, y - h * .72, x + 2.3 * w, y - h * .42), fill=s(v + .08))
        if hat: d.rectangle((x - 1.8 * w, y - h * .96, x + 1.8 * w, y - h * .92), fill=s(v + .3)); d.rectangle((x - w, y - h * 1.04, x + w, y - h * .94), fill=s(v + .34))
    if k in (0, 1):                                               # the station square: three thousand people, and the next plate, with nobody
        d.rectangle((3, 14, 44, 32), fill=s(.4)); d.polygon(((1, 15), (24, 7), (46, 15)), fill=s(.24)); [d.rectangle((6 + i * 10, 20, 11 + i * 10, 32), fill=s(.16)) for i in range(4)]; d.rectangle((3, 32, 44, 54), fill=s(.62))
        if k == 0: [man(int(r.integers(5, 43)), int(y), 9 + (y - 33) * .15, float(r.uniform(.05, .4)), r.random() < .7) for y in np.linspace(34, 54, 74)]
        else: d.rectangle((27, 47, 31, 48), fill=s(.2)); d.rectangle((12, 43, 14, 43), fill=s(.4))
    elif k == 2: man(15, 53, 40, .12); man(33, 53, 40, .12)         # twins
    elif k == 3: man(24, 53, 42, .84, False, .5, False); d.polygon(((16, 10), (32, 10), (38, 40), (10, 40)), outline=s(.95)); d.rectangle((19, 11, 29, 14), fill=s(.2))      # a bride
    elif k == 4: man(21, 53, 42, .3, True, .55); man(27, 53, 42, .42, True, .66)                 # he moved
    elif k == 5: d.rectangle((15, 34, 32, 37), fill=s(.12)); [d.rectangle((x, 37, x + 2, 52), fill=s(.12)) for x in (15, 30)]; d.rectangle((15, 14, 17, 36), fill=s(.12)); d.rectangle((30, 14, 32, 36), fill=s(.12)); d.rectangle((17, 16, 30, 28), fill=s(.26)); d.rectangle((19, 32, 28, 34), fill=s(.4))
    elif k == 6:
        for i in range(17): x, y = 7 + (i % 6) * 6.8 + (i // 6 == 2) * 3, 30 + 11 * (i // 6); man(x, y + 9, 17, .1 + .12 * (i % 3), False, .72); d.line((x - 1, y - 6.4, x + 1, y - 6.4), fill=s(.05)); d.line((x, y - 7.4, x, y - 5.4), fill=s(.05))
    elif k == 7: d.rectangle((3, 3, 44, 54), fill=s(.99))           # God
    elif k == 8: man(24, 36, 28, .9, False, .7, False); d.polygon(((4, 26), (17, 20), (17, 32), (6, 36)), fill=s(.96)); d.polygon(((44, 26), (31, 20), (31, 32), (42, 36)), fill=s(.96)); d.ellipse((17, 50, 31, 53), fill=s(.3))      # her feet are off the ground
    a = np.asarray(im, float); X, Y = np.meshgrid(np.arange(48), np.arange(64)); a *= (1.06 - .22 * np.hypot((X - 24) / 30, (Y - 30) / 38) ** 2)[..., None] if k != 7 else 1; a += (r.random((64, 48, 1)) - .5) * 12
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


for _k in range(9): flat(f'south_photo_{_k}', 24, 32, 2, True)(lambda _k=_k: _photo(_k))


def _letters(d, x, y, t, fill, font='ROCCB___.TTF', size=12, **k):
    """A line of Spanish standing on row y; x and at as in props_b.latin (x None: the middle)."""
    c = pb.canvas(*d.im.size); pb.latin(c, x, y, t, 'ffffff', font, size, **k); d.bitmap((0, 0), Image.fromarray(c[..., 3]), fill=hx(fill)[:3])


def _finer(im): im = im.resize((im.width * 2, im.height * 2), Image.NEAREST); return im, ImageDraw.Draw(im)          # letters want smaller dots than pictures


def _peel(im, seed, share=.2, fade=.75):
    """Old paint on a sunny wall: thinner, with flakes gone."""
    a = np.asarray(im.convert('RGBA'), float).copy(); h, w = a.shape[:2]; X, Y = np.meshgrid(np.arange(w) // 2, np.arange(h) // 2); n = P.vn(X / 6, Y / 5, 0 * X, seed) * .7 + P.vn(X / 1.7, Y / 1.7, 0 * X, seed + 1) * .3
    a[..., 3] *= fade * (1.1 - .3 * P.vn(X / 14, Y / 9, 0 * X, seed + 5)); a[n > 1 - share * 1.35] = 0; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@flat('south_ad_cine', 48, 24, 4)
def _ad_cine():
    im = Image.new('RGB', (96, 48), hx('e8d8a8')[:3]); d = ImageDraw.Draw(im); d.rectangle((2, 2, 93, 45), outline=hx('8c2a20')[:3], width=2); d.pieslice((-6, 8, 44, 70), 200, 340, fill=hx('8c2a20')[:3]); d.ellipse((8, 10, 32, 34), fill=hx('d8a030')[:3])
    for a in np.arange(12) * .5236: d.line((20, 22, 20 + 18 * math.cos(a), 22 + 18 * math.sin(a)), fill=hx('d8a030')[:3], width=2)
    d.ellipse((11, 13, 29, 31), fill=hx('f0d890')[:3]); d.rectangle((15, 19, 17, 22), fill=hx('4a2010')[:3]); d.rectangle((22, 19, 24, 22), fill=hx('4a2010')[:3]); d.arc((14, 18, 26, 28), 20, 160, fill=hx('4a2010')[:3], width=2)
    im, d = _finer(im); _letters(d, 134, 34, 'CINE', '8c2a20', 'ROCKEB.TTF', 31, at='m'); _letters(d, 134, 50, 'LOS MUERTOS', '24505a', size=15, at='m'); _letters(d, 134, 65, 'SE MUEVEN', '24505a', size=15, at='m'); d.rectangle((104, 70, 164, 85), fill=hx('8c2a20')[:3]); _letters(d, 134, 83, '2 ctvs.', 'f0d890', size=15, at='m'); es.picture('south_ad_cine', '电影开演\n死人会动 二分'); return _peel(im, 38, .15)


@flat('south_ad_ice', 48, 24, 4)
def _ad_ice():
    im = Image.new('RGB', (96, 48), hx('4f8fa8')[:3]); d = ImageDraw.Draw(im); d.rectangle((2, 2, 93, 45), outline=hx('e8f0e8')[:3], width=1); d.polygon(((8, 18), (22, 10), (38, 16), (24, 25)), fill=hx('f0fafa')[:3]); d.polygon(((8, 18), (24, 25), (24, 42), (8, 34)), fill=hx('b8dce4')[:3])
    d.polygon(((38, 16), (24, 25), (24, 42), (38, 32)), fill=hx('8cc0d0')[:3]); [d.line((x, y, x + 3, y + 5), fill=hx('ffffff')[:3]) for x, y in ((12, 24), (18, 28), (28, 28), (33, 22))]
    im, d = _finer(im); _letters(d, 134, 36, 'HIELO', 'fff8e0', 'ROCKEB.TTF', 27, at='m'); _letters(d, 134, 57, 'DE VERAS', 'fff8e0', size=20, at='m'); _letters(d, 134, 78, 'solo tocar', 'fff8e0', 'ROCKB.TTF', 15, at='m'); es.picture('south_ad_ice', '真冰\n只许摸'); return _peel(im, 37, .15)


@flat('south_ad_umbrella', 48, 24, 4)
def _ad_umbrella():
    im = Image.new('RGB', (96, 48), hx('d9c08a')[:3]); d = ImageDraw.Draw(im); d.pieslice((4, 8, 46, 56), 180, 360, fill=hx('7a2c5c')[:3]); d.pieslice((15, 8, 35, 56), 180, 360, fill=hx('c04a6a')[:3]); d.line((25, 8, 25, 42), fill=hx('4a2c1c')[:3], width=2); d.arc((18, 36, 26, 45), 0, 180, fill=hx('4a2c1c')[:3], width=2)
    im, d = _finer(im); _letters(d, 141, 42, 'PARAGUAS', '5a1c44', 'PLAYBILL.TTF', 34, at='m'); _letters(d, 141, 68, 'harán falta', '2c4a5a', 'ROCKB.TTF', 15, at='m'); es.picture('south_ad_umbrella', '雨伞\n用得上'); return _peel(im, 33, .15)


@flat('south_ad_raffle', 48, 24, 4)
def _ad_raffle():
    im = Image.new('RGB', (96, 48), hx('f0e2bc')[:3]); d = ImageDraw.Draw(im)
    def beast(x, y, c, w, h, leg): d.rounded_rectangle((x, y, x + w, y + h), 2, fill=hx(c)[:3]); d.rectangle((x + w - 2, y - 4, x + w + 5, y + 4), fill=hx(c)[:3]); [d.rectangle((x + q, y + h, x + q + 1, y + h + leg), fill=hx(c)[:3]) for q in (1, 4, w - 5, w - 2)]
    beast(5, 14, 'b83428', 17, 9, 6); beast(34, 17, '3f7a48', 13, 8, 3); [beast(5 + i * 13, 37, '34609c', 5, 4, 2) for i in range(4)]; im, d = _finer(im); _letters(d, 149, 26, 'LOTERÍA', '8c2a20', size=20, at='m'); _letters(d, 149, 40, 'DE LA DIVINA', '8c2a20', 'game', 1, at='m'); _letters(d, 149, 56, 'PROVIDENCIA', '8c2a20', size=13, at='m'); _letters(d, 149, 85, 'MARTES', '34406c', 'ROCKB.TTF', 17, at='m'); es.picture('south_ad_raffle', '神意彩票\n周二'); return _peel(im, 21, .12)


@flat('south_banner', 48, 9, 6, True)
def _banner():
    im = Image.new('RGB', (144, 27), hx('f0e4c4')[:3]); d = ImageDraw.Draw(im); d.rectangle((0, 0, 143, 2), fill=hx('b8342c')[:3]); d.rectangle((0, 24, 143, 26), fill=hx('b8342c')[:3]); im, d = _finer(im); _letters(d, 8, 40, 'LA ELEFANTA', '5a2470', 'PLAYBILL.TTF', 39); _letters(d, 169, 34, 'contra', 'b8342c', 'ROCKB.TTF', 13, at='m'); _letters(d, 238, 25, 'AURELIANO', '24505a', size=19, at='m'); _letters(d, 238, 43, 'SEGUNDO', '24505a', size=19, at='m'); es.picture('south_banner', '大象 对 奥雷里亚诺第二')
    a = np.asarray(im, float) * (.93 + .07 * np.sin(np.arange(288) / 14))[None, :, None]; return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


@flat('south_moustaches', 24, 30, 8)
def _moustaches():
    """The barber's chart: nine moustaches with their politics."""
    im = Image.new('RGB', (96, 120), hx('ead6a4')[:3]); d = ImageDraw.Draw(im); k = hx('2a1a12')[:3]; d.rectangle((1, 1, 94, 118), outline=hx('7a4a24')[:3], width=2); names = 'LIBERAL GODO CORONEL VIUDO FIADO NOVIO CURA ITALIANO SE_BUSCA'.split()
    for i in range(9):
        x, y = 18 + i % 3 * 30, 31 + i // 3 * 31; d.ellipse((x - 10, y - 8, x + 10, y + 11), fill=hx(('d9a983', 'c68b68', 'e8bd9c')[i % 3])[:3]); [d.rectangle((x + q, y - 2, x + q + 1, y), fill=k) for q in (-5, 4)]; d.line((x, y - 1, x, y + 2), fill=hx('8a5a3c')[:3])
        l = lambda *p, w=2: d.line(p, fill=k, width=w)
        (lambda: (l(x - 7, y + 3, x, y + 5), l(x, y + 5, x + 7, y + 3)), lambda: d.rectangle((x - 2, y + 4, x + 2, y + 6), fill=k), lambda: (l(x - 9, y + 2, x - 4, y + 5), l(x - 4, y + 5, x + 4, y + 5), l(x + 4, y + 5, x + 9, y + 2)), lambda: (l(x - 6, y + 4, x + 6, y + 4), l(x - 6, y + 4, x - 7, y + 10), l(x + 6, y + 4, x + 7, y + 10)),
         lambda: l(x - 7, y + 5, x - 1, y + 5), lambda: l(x - 5, y + 5, x + 5, y + 5, w=1), lambda: None, lambda: (d.arc((x - 9, y - 1, x, y + 6), 0, 180, fill=k, width=2), d.arc((x, y - 1, x + 9, y + 6), 0, 180, fill=k, width=2)), lambda: d.rectangle((x - 8, y + 3, x + 8, y + 10), fill=k))[i]()
    im, d = _finer(im); _letters(d, None, 32, 'BIGOTES DE LA CASA', '8c2a20', 'PLAYBILL.TTF', 30); [_letters(d, 36 + i % 3 * 60, 98 + i // 3 * 62, n.replace('_', ' '), '2a1a12', size=14, at='m') for i, n in enumerate(names)]; es.picture('south_moustaches', '本店胡须\n自由 保守 上校 丧偶 欠账 新郎 神甫 意国 通缉')
    return im.convert('RGBA')


@flat('south_backdrop', 48, 48, 2)
def _backdrop():
    """Painted cloth of the photographer: a sea nobody here has seen, a balustrade, a volcano, a swan."""
    im = Image.new('RGB', (96, 96)); a = np.zeros((96, 96, 3)); Y = np.arange(96)[:, None] / 96; X = np.arange(96)[None] / 96; r = np.random.default_rng(8)
    sky = np.array(hx('8fb4c0')[:3]) * (1 - Y[..., None] * 1.6) + np.array(hx('f0d8a8')[:3]) * (Y[..., None] * 1.6); a[:] = np.clip(sky, 0, 255); XX, YY = np.meshgrid(np.arange(96), np.arange(96)); n = P.vn(XX / 14, YY / 5, 0 * XX, 3); a[(n > .62) & (YY < 40)] = hx('f6ead2')[:3]
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); d.polygon(((8, 58), (34, 24), (42, 24), (70, 58)), fill=hx('7c7a86')[:3]); d.polygon(((34, 24), (42, 24), (48, 33), (38, 30), (30, 34)), fill=hx('d8d4d0')[:3]); d.ellipse((34, 12, 48, 25), fill=hx('d8c8b8')[:3])
    d.rectangle((0, 56, 95, 74), fill=hx('4f8a94')[:3]); [d.line((x, y, x + 5, y), fill=hx('a8ccc8')[:3]) for x, y in zip(r.integers(0, 92, 30), r.integers(58, 73, 30))]; d.polygon(((66, 60), (84, 60), (81, 64), (69, 64)), fill=hx('5a3420')[:3]); d.polygon(((75, 44), (75, 59), (85, 59)), fill=hx('f0e6d0')[:3]); d.polygon(((73, 47), (73, 59), (66, 59)), fill=hx('e0d2b4')[:3])
    d.rectangle((0, 74, 95, 95), fill=hx('8c8a72')[:3]); d.rectangle((0, 72, 95, 75), fill=hx('d8ceb0')[:3]); d.rectangle((0, 88, 95, 91), fill=hx('c8bc9c')[:3])
    for x in range(3, 96, 9): d.rectangle((x, 76, x + 3, 88), fill=hx('d0c4a4')[:3]); d.rectangle((x - 1, 80, x + 4, 83), fill=hx('dcd2b4')[:3])
    d.rectangle((0, 0, 9, 95), fill=hx('8c2a28')[:3]); [d.line((x, 0, x, 95), fill=hx('5e1a1c')[:3]) for x in (2, 6, 9)]; d.rectangle((86, 0, 95, 95), fill=hx('8c2a28')[:3]); [d.line((x, 0, x, 95), fill=hx('5e1a1c')[:3]) for x in (86, 90, 94)]; d.rectangle((0, 40, 10, 43), fill=hx('d8a83c')[:3]); d.rectangle((85, 40, 95, 43), fill=hx('d8a83c')[:3])
    a = np.asarray(im, float) + (r.random((96, 96, 1)) - .5) * 10; return Image.fromarray(np.clip(np.round(a / 7) * 7, 0, 255).astype(np.uint8)).convert('RGBA')


@flat('south_cards', 48, 14, 3)
def _cards():
    """Seven big cards pinned to a cord over Pilar's chest: what she saw and he did not want to hear."""
    im = Image.new('RGBA', (144, 42), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = hx('2a1a12'); R = hx('b83428'); Y = hx('d8a030'); B = hx('2c5a86')
    d.line([(x, 3 + round(4 * math.sin(x / 144 * math.pi))) for x in range(144)], fill=hx('b08f58'))
    for i in range(7):
        x, y = 3 + i * 20, 5 + round(4 * math.sin((x_ := (12 + i * 20)) / 144 * math.pi)); d.rectangle((x, y, x + 17, y + 27), fill=hx('f0e2bc'), outline=k); d.rectangle((x + 2, y + 2, x + 15, y + 25), outline=(R, B, Y)[i % 3]); d.rectangle((x + 8, y - 2, x + 9, y + 1), fill=hx('8a5a30')); c, m = x + 9, y + 13
        [lambda: (d.ellipse((c - 4, m - 4, c + 4, m + 4), fill=Y), [d.line((c + 5 * math.cos(a), m + 5 * math.sin(a), c + 6.4 * math.cos(a), m + 6.4 * math.sin(a)), fill=R) for a in np.arange(8) * .785]),
         lambda: (d.line((c, m - 9, c, m + 9), fill=B, width=2), d.line((c - 3, m + 4, c + 3, m + 4), fill=Y, width=2)), lambda: (d.ellipse((c - 5, m - 6, c, m), fill=R), d.ellipse((c, m - 6, c + 5, m), fill=R), d.polygon(((c - 5, m - 2), (c + 5, m - 2), (c, m + 6)), fill=R)),
         lambda: (d.rectangle((c - 4, m - 8, c + 4, m), fill=hx('f8f4e8'), outline=k), d.rectangle((c - 2, m - 5, c - 1, m - 4), fill=k), d.rectangle((c + 1, m - 5, c + 2, m - 4), fill=k), d.line((c - 2, m - 2, c + 2, m - 2), fill=k), d.line((c - 5, m + 3, c + 5, m + 8), fill=k), d.line((c + 5, m + 3, c - 5, m + 8), fill=k)),
         lambda: (d.rectangle((c - 5, m - 2, c + 5, m + 8), fill=B), d.polygon(((c - 7, m - 2), (c + 7, m - 2), (c, m - 9)), fill=R), d.rectangle((c - 1, m + 3, c + 1, m + 8), fill=k)), lambda: (d.ellipse((c - 5, m - 5, c + 5, m + 5), fill=Y), d.ellipse((c - 2, m - 6, c + 6, m + 3), fill=hx('f0e2bc'))),
         lambda: (d.rectangle((c - 6, m + 1, c + 6, m + 5), fill=hx('8a5a30')), [d.rectangle((c - 6 + q, m + 5, c - 5 + q, m + 8), fill=hx('8a5a30')) for q in (0, 11)], d.rectangle((c - 6, m - 5, c + 6, m - 3), fill=hx('8a5a30')))][i]()
    return im


@flat('south_chalk', 32, 48, 2)
def _chalk():
    """Outline of the captain who fired, as he lay when the four hundred had gone home."""
    im = Image.new('RGBA', (64, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = hx('f4f0e4')
    d.ellipse((24, 4, 40, 21), outline=w, width=2); d.line(((26, 21), (18, 26), (6, 14), (2, 18), (14, 34), (20, 34), (20, 54), (10, 88), (18, 91), (31, 60), (40, 90), (49, 88), (43, 54), (43, 35), (56, 48), (61, 44), (48, 27), (38, 21)), fill=w, width=2)
    a = np.array(im); r = np.random.default_rng(5); a[r.random(a.shape[:2]) < .16] = 0; h = r.random((96, 64)) < .02; h[:, :8] = h[:, 56:] = False; h[:26] = h[62:] = False; a[h] = hx('1c1410'); return Image.fromarray(a)


def _decal(seed, w, h, n, draw):
    def fn():
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
        for _ in range(n): draw(d, r, *np.clip(r.normal(.5, .2, 2), .06, .94) * (w, h))
        return im
    return fn


def _strip(d, r, x, y, L, c, w=1): a = r.uniform(0, 6.28); d.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=c, width=w)


flat('south_confetti', 48, 48)(_decal(3, 96, 96, 190, lambda d, r, x, y: d.rectangle((x, y, x + int(r.integers(2)), y + int(r.integers(2))), fill=hx(('d83a34', 'f0c840', '3f86c0', 'f4f0e4', '4f9a54', 'e080a0')[int(r.integers(6))])) if r.random() < .9 else d.arc((x, y, x + 9, y + 7), 0, 250, fill=hx(('d83a34', '3f86c0', 'f0c840')[int(r.integers(3))]))))
flat('south_clippings', 48, 48)(_decal(4, 96, 96, 120, lambda d, r, x, y: d.arc((x, y, x + r.uniform(2, 7), y + r.uniform(2, 6)), int(r.integers(180)), int(r.integers(200, 330)), fill=hx(('1c1210', '3a2418', '6a4426', 'b07a34')[int(r.integers(4))]))))
flat('south_shavings', 48, 48)(_decal(5, 96, 96, 130, lambda d, r, x, y: d.arc((x, y, x + r.uniform(3, 7), y + r.uniform(2, 5)), int(r.integers(180)), int(r.integers(200, 330)), fill=hx(('e8cc90', 'c8a464', 'f4e2b4')[int(r.integers(3))]))))
flat('south_straw', 48, 48)(_decal(9, 96, 96, 150, lambda d, r, x, y: _strip(d, r, x, y, r.uniform(2, 7), hx(('d8b458', 'b88c34', 'f0d48c', '8a6a28')[int(r.integers(4))]))))
flat('south_scraps', 48, 48)(_decal(6, 96, 96, 46, lambda d, r, x, y: d.polygon([(x + r.uniform(-3, 3), y + r.uniform(-2.4, 2.4)) for _ in range(4)], fill=hx(('f2e8cc', 'e4d4ac', 'e8a8a0', 'dcd8c8')[int(r.integers(4))]))))
flat('south_petals', 48, 48)(_decal(7, 96, 96, 120, lambda d, r, x, y: d.ellipse((x, y, x + 2, y + 1), fill=hx(('d8506a', 'f0a0a8', 'b83850', '5f8a4c')[int(r.integers(4))]))))
flat('south_feathers', 48, 48)(_decal(8, 96, 96, 60, lambda d, r, x, y: _strip(d, r, x, y, r.uniform(3, 7), hx(('f4ece0', 'c06030', '6a3420', 'e8c070')[int(r.integers(4))]), 1 + int(r.random() < .4))))


# ------------------------------------------------------------------ things that stand, hang and shine
_BG = P.flat('08180c 123018 1f4c26 3a7a3c', gloss=.7); _TIN = P.metal('3a4048 5e6872 8a96a0 b6c2ca dce4e8 f8fcfe', brush=.14); _BULB = P.flat('ffd070 fff0b0 fffbe0', ao=0, bev=0)
_JAR = P.flat('a8c0c0 c8dcd8 e8f4ee', alpha=120, ao=0)


def _bottle(p, x, z, y=0, c=_BG, foil=P.M_GOLD, s=1.):
    p.rod('y', (x, z), y, y + 6.4 * s, 1.7 * s, c, 8); p.rod('y', (x, z), y + 6.4 * s, y + 8 * s, 1.1 * s, c, 4); p.rod('y', (x, z), y + 8 * s, y + 11 * s, .75 * s, foil, 4)


def _champagne_crate(p):
    """Wooden case of champagne with its lid off: twelve bottles in straw. 26 wide, 17 high, 18 deep."""
    w = P.wood(P.PINE, plank=4); lab = P.flat('6a4020 93612f')
    def brand(d, W, H): _letters(d, None, 14, 'CHAMPAÑA', '5a1a14', 'game', 1); d.rectangle((3, H - 4, W - 4, H - 4), fill=hx('5a1a14'))
    es.picture(p.name, '香槟')
    for s in (1, -1): p.box((-13, 0, s * 8), (13, 11, s * 9), w, art={'south': brand} if s > 0 else None); p.box((s * 12, 0, -8), (s * 13, 11, 8), w)
    p.box((-12, 0, -8), (12, 5.4, 8), P.flat('8a6420 c89a3c e8c878', mottle=.6, scale=.8)); r = np.random.default_rng(6)
    for i in range(26): x, z, a = r.uniform(-10, 10), r.uniform(-7, 7), [0, 45, 90, 135][i % 4]; p.box((x - 1.8, 5.2 + i % 3 * .3, z - .2), (x + 1.8, 5.6 + i % 3 * .3, z + .2), P.flat('c89a3c e8c878 fff0b0'), rot=('y', a if a < 90 else a - 180))
    for i in range(4):
        for j in range(3):
            if (i, j) != (2, 2): _bottle(p, -8.4 + i * 5.6, -5 + j * 5, 3.4)
    for s in (1, -1): p.box((s * 11.9, 2, 9), (s * 13.1, 9, 9.6), P.M_IRON)


def _crate_shut(p):
    """The same case nailed down. 26 wide, 11 high, 18 deep."""
    w = P.wood(P.PINE, plank=4); brand = lambda d, W, H: (_letters(d, None, 13, 'CHAMPAÑA', '5a1a14', 'game', 1), d.rectangle((3, H - 4, W - 4, H - 4), fill=hx('5a1a14'))); es.picture(p.name, '香槟')
    p.box((-13, 0, -9), (13, 10, 9), w, art={'south': brand, 'north': brand}); [p.box((-13.2, 10, z), (13.2, 11, z + 3.6), P.wood(P.PINE)) for z in (-9, -4.6, -.2, 4.8)]; [p.box((s * 11.9, 1, -9.4), (s * 13.1, 9, 9.4), P.M_IRON) for s in (1, -1)]


def _coupes(p):
    """Pyramid of champagne glasses, four storeys, running over. 26 wide, 26 high."""
    g = P.glass(P.GLASSW, a0=78); c = P.flat('d8a838 f0cc68 ffe8a0', gloss=.5); p.rod('y', (0, 0), 0, .7, 13, P.M_SILVER, 8); y = .7
    for n, k in enumerate((4, 3, 2, 1)):
        for i in range(k):
            for j in range(k):
                x, z = (i - (k - 1) / 2) * 5, (j - (k - 1) / 2) * 5
                if 0 < i < k - 1 and 0 < j < k - 1: continue
                p.rod('y', (x, z), y, y + .3, 1.5, g, 4); p.rod('y', (x, z), y + .3, y + 3.4, .34, g, 4); p.rod('y', (x, z), y + 3.4, y + 5.4, 2.4, g, 8); p.rod('y', (x, z), y + 3.7, y + 5.1, 2.05, c, 4)
        y += 5.6
    for a in (0, 1, 2, 3): p.cube(9.5 * math.cos(a * 1.6 + .4), .7, 9.5 * math.sin(a * 1.6 + .4), 2, .2, 1.6, c)


def _coat(p, x, c, L=15, w=6, extra=None):
    """Something hanging on a peg at x."""
    m = P.cloth(c, freq=2.2); p.box((x - w / 2, 19 - L, 1), (x + w / 2, 19, 3.4), m); p.box((x - w / 2 - 1, 11, 1.4), (x - w / 2 + .6, 17.6, 3), m); p.box((x + w / 2 - .6, 11, 1.4), (x + w / 2 + 1, 17.6, 3), m); p.box((x - 1, 18.6, 1.2), (x + 1, 20.4, 3), m)


def _hat(p, x, y, c, r=3.6): m = P.wicker(c); p.box((x - r, y - .5, 1), (x + r, y + .2, 6.6), m); p.box((x - r * .55, y, 1.6), (x + r * .55, y + 2.6, 5.6), m); p.box((x - r * .58, y, 1.5), (x + r * .58, y + .8, 5.7), P.flat('5a1420 8a2430'))


def _pegs(kind):
    """Board with pegs and what hangs on it, 36 wide, 26 high; back at the north side."""
    def draw(p):
        w = P.W_WALNUT; p.box((-18, 20, 0), (18, 23, 1), w); X = (-14, -7, 0, 7, 14); [(p.box((x - .5, 21, 1), (x + .5, 22, 4), P.M_BRASS), p.box((x - .5, 21.6, 3.4), (x + .5, 23, 4.2), P.M_BRASS)) for x in X]
        r = P.rod if hasattr(P, 'rod') else None
        if kind == 'smith':
            _coat(p, -14, P.LEATH, 17); p.ring('z', (-7, 15), 5, 1, 1, 2, P.M_IRON, 8); p.box((-.6, 6, 1), (.6, 21, 2), P.M_IRON); p.box((-2, 3, 1), (-.4, 9, 2), P.M_IRON); p.box((.4, 3, 1), (2, 9, 2), P.M_IRON); p.rod('z', (7, 14), 1, 2.4, 5.4, _TIN, 8); p.rod('z', (7, 14), 2.2, 2.8, 3.8, P.metal(P.STEEL), 8); p.box((6.4, 18, 1.2), (7.6, 21, 2), _TIN)
            p.box((12, 8, 1), (13.6, 20, 2.4), P.leather(P.LRED)); p.box((14.2, 9, 1), (15.8, 20, 2.4), P.leather(P.LRED)); p.box((11.6, 5, .9), (13.8, 9, 2.8), P.leather(P.LRED)); p.box((14, 6, .9), (16.2, 10, 2.8), P.leather(P.LRED))
        elif kind == 'shop':
            _coat(p, -14, '5a6a3a 7f925a a9ba7c d2dca8', 16); _hat(p, -7, 18.8, P.WICK); p.box((-2.6, 7, 1), (2.6, 13, 5), P.wicker(P.WICK)); p.ring('z', (0, 15), 5.2, .7, 2.6, 3.4, P.wicker(P.WICK), 8, only=range(0, 5)); [p.ring('z', (7, 15 - i * .8), 5 - i * .5, .7, 1 + i * .8, 1.8 + i * .8, P.wood(P.ROPE), 8) for i in range(3)]
            for i, c in enumerate(('c03028 e85848', 'e8b028 ffe070', '2a6cb0 6aa8e0', '3a8a48 80c078')): p.rod('z', (14, 17.6 - i * 3.6), 1, 3.2, 1.7, P.flat(c), 8); p.box((13.8, 5, 1.6), (14.2, 18, 2), P.flat(c)) if i == 2 else None
        elif kind == 'lady':
            _coat(p, -14, P.ROSE, 19, 7); _coat(p, -5.6, '241a30 3c2a50 5c4078 8464a4', 16); r = np.random.default_rng(1)
            for i in range(14): a = i / 13 * math.pi; p.cube(3 + 4.6 * math.cos(a), 18.6 - 13 * math.sin(a), 2.4, 2.2, 2.4, 2.4, P.flat('f0c8d0 fff0f0 ffffff', mottle=.5, scale=1), rot=('z', 45))
            p.box((9.6, 12, 1), (15.4, 19, 2.6), P.flat('e8d8c0 fff4e0')); [p.box((x, 12, 2.4), (x + .5, 19, 3), P.flat('c08890')) for x in (10.4, 12.2, 14)]; [p.box((11.8 + .4 * (i % 2), 12.6 + i, 2.6), (13.2, 13 + i, 3), P.flat('5a1420')) for i in range(6)]
        elif kind == 'guests':
            _hat(p, -14, 19, P.WICK); _coat(p, -7, P.LINEN, 15); _hat(p, -7, 21.4, 'a89468 d8c898 f8f0d8'); _hat(p, 0, 19, '6a4a20 a07c3c d0ac64'); _coat(p, 7, '2a2c34 40444e 5c626e 828a98', 16); p.box((13.4, 4, 1.4), (14.4, 21, 2.4), P.W_EBONY); p.ring('z', (14.6, 21.4), 2, .8, 1.4, 2.4, P.W_EBONY, 8, only=(0, 1, 2, 3, 4))
        else:                                                      # kitchen: ladle, sieve, garlic, pan, onions
            p.box((-14.4, 9, 1), (-13.6, 21, 1.8), _TIN); p.rod('z', (-14, 7.6), 1, 3.4, 2.4, _TIN, 8); p.rod('z', (-7, 14), 1, 2, 4.4, P.wicker(P.WICK), 8); p.box((-7.4, 17, 1), (-6.6, 21, 1.8), P.W_PINE)
            for i in range(9): p.cube((i % 2 - .5) * 2, 18 - i * 1.5, 2.2, 2.2, 1.9, 2.2, P.flat('c8b8c0 f0e8e8 ffffff')); p.cube(14 + (i % 2 - .5) * 2.2, 18 - i * 1.6, 2.4, 2.4, 2, 2.4, P.flat('8a3a20 c8682c f0a058', gloss=.3))
            p.rod('z', (7, 12.6), 1, 2.6, 4.8, P.M_COPPER, 8); p.rod('z', (7, 12.6), 2.4, 2.9, 3.8, P.metal('6e2718 a54526 d26c3a'), 8); p.box((6.4, 17, 1), (7.6, 21.4, 1.8), P.M_IRON)
    return draw


def _shelf(kind):
    """Two boards on iron brackets, full of jars, tins and boxes, 32 wide, 26 high, 7 deep; back at the north side."""
    def draw(p):
        w = P.wood(P.OAK if kind != 'paint' else P.WALNUT); r = np.random.default_rng(sum(map(ord, kind)))
        for y in (0, 13):
            p.box((-16, y, 0), (16, y + 1, 7), w); p.box((-16, y + .9, 0), (16, y + 1.6, .5), w)
            for s in (1, -1): p.box((s * 12, y - 3, 0), (s * 12.8, y, .8), P.M_IRON); p.box((s * 12, y - 1, .8), (s * 12.8, y, 5.4), P.M_IRON)
            x = -15.4
            while x < 13.4:
                k = int(r.integers(6)); W = float(r.uniform(3, 4.6)); h = float(r.uniform(5, 9)); z = float(r.uniform(3.2, 4)); X = x + W / 2; Y = y + 1
                col = P.flat(('b83428 e06048', '2c6a8c 5c9cc0', 'd8a030 f8d468', '4a7a44 88b46c', 'c8b8a0 f0e8d8', '6a3a70 a870a4')[int(r.integers(6))], gloss=.2); lab = P.paper(P.CREAM, lines=(2, .6))
                if kind == 'sweets': k = 0
                if kind == 'paint': k = (1, 2, 3, 1, 2, 3)[k]
                if kind == 'apothecary': k = (1, 1, 2, 4, 1, 4)[k]
                if k == 0:
                    q = Y + (h - 1) * float(r.uniform(.55, .85)); p.rod('y', (X, z), q, Y + h - 1, W / 2 - .2, _JAR, 8); p.rod('y', (X, z), Y, q, W / 2 - .2, P.dots(P.flat(('c84840 f0b040 f8e8d0', 'e8c8a0 fff0d0 e09060', '3c7a4c a8d078 f0f0b0', '7a2c5c e080a0 fbe0e4')[int(r.integers(4))], mottle=.9, scale=.7), 'e87898 70b060', .3), 8); p.rod('y', (X, z), Y + h - 1.2, Y + h, W / 2, _TIN, 8)
                elif k == 1: p.rod('y', (X, z), Y, Y + h * .62, W / 2 - .4, P.flat(('3a1c10 6a3418', '10301c 2c6038', '1c3a5a 4478a4')[int(r.integers(3))], gloss=.6), 8); p.rod('y', (X, z), Y + h * .62, Y + h, .8, P.flat('4a2c18 7a4a28', gloss=.5), 4); p.cube(X, Y + h, z, 1, .8, 1, P.W_PINE); p.box((X - W * .3, Y + 1, z + W / 2 - .5), (X + W * .3, Y + h * .45, z + W / 2 - .25), lab)
                elif k == 2: p.rod('y', (X, z), Y, Y + h * .7, W / 2 - .2, col, 8); p.rod('y', (X, z), Y + h * .7, Y + h * .76, W / 2, _TIN, 8); p.box((X - W * .32, Y + h * .2, z + W / 2 - .3), (X + W * .32, Y + h * .5, z + W / 2 - .05), lab)
                elif k == 3: p.cube(X, Y, z, W - .3, h * .6, 4, col); p.box((X - W * .3, Y + .8, z + 2), (X + W * .3, Y + h * .45, z + 2.15), lab); r.random() < .5 and p.cube(X, Y + h * .6, z, W * .7, h * .3, 3, P.flat('a07040 d0a068'))
                elif k == 4: p.lathe(X, z, [(0 + Y, Y + 1, W * .3), (Y + 1, Y + h * .5, W * .48), (Y + h * .5, Y + h * .7, W * .34), (Y + h * .7, Y + h * .8, W * .4)], P.china(P.CHINA, P.BLUE, lambda c: (P.h3(c.i // 2, c.j // 2, c.s) > .72) * .8))
                else: [p.cube(X, Y + i * 1.3, z + .3 * (i % 2), W, 1.2, 4.6, P.flat(('8a2c24 b85040', '2c4a6c 5480a8', 'c8a050 e8cc88')[(i + int(X)) % 3])) for i in range(3)]
                x += W + .3
    return draw


def _herbs(p):
    """A pole of drying herbs, chillies, a hare's foot and rosemary. 40 wide, 19 high; hangs from its ends."""
    p.rod('x', (17, 0), -20, 20, .7, P.W_PINE, 4); r = np.random.default_rng(12); K = ('4a6a34 7a9a58 a8c080', '6a5a2c 9c8a4c c8b878', '5a7a6a 8aa898', '8a6a9a b898c0', '3c5a2c 648a48')
    for i, x in enumerate(np.linspace(-18, 18, 13)):
        if i in (4, 9): [p.box((x - .5 + (j % 3 - 1), 12 - j * 1.1, -.6 + j % 2), (x + .5 + (j % 3 - 1), 15 - j * 1.1, .4 + j % 2), P.flat('7a1410 b8281c e85a38', gloss=.4)) for j in range(9)]; p.box((x - .15, 4, -.15), (x + .15, 17, .15), P.flat('b08f58')); continue
        g = P.flat(K[i % 5], mottle=.5, scale=.8); L = float(r.uniform(6, 13)); p.box((x - .6, 14.6, -.6), (x + .6, 17.4, .6), P.flat('b08f58 d2b57c'))
        for a in (0, 22.5, -22.5): p.box((x - .5, 15 - L, -.5), (x + .5, 15, .5), g, rot=('z', a, (x, 15, 0)))
        for a in (22.5, -22.5): p.box((x - .5, 15 - L * .9, -.5), (x + .5, 15, .5), g, rot=('x', a, (x, 15, 0)))
        p.cube(x, 14 - L, 0, 2.6, L * .5, 2.6, P.flat(K[i % 5], mottle=.8, scale=.7, alpha=255))


def _wigs(p):
    """Rack with the hair of the most beautiful girl in the world, combed, tied and hanging to the floor; two finished wigs on wooden heads. 40 wide, 36 high; back at the north side."""
    w = P.W_WALNUT; g = P.cloth('5a2c0c 8a4c14 bc7820 e0a83c f4d070 fff0b0', freq=1.3, depth=.3, base=.6); d = P.cloth('3a1a0c 6a3414 9a5420 c07c34 dca456 f0c880', freq=1.3, depth=.3)
    p.box((-20, 31, 0), (20, 33, 1.4), w); p.box((-20, 31, 1), (20, 31.8, 5), w); [p.box((x - .7, 0, .2), (x + .7, 32, 1.4), w) for x in (-19.2, 19.2)]
    for i, x in enumerate((-15.4, -11, -6.6, -2.2)):
        m = g if i % 2 == 0 else d; L = (29, 30, 27.5, 30)[i]; p.box((x - 1.9, 31 - L, 2), (x + 1.9, 31, 4.4), m); p.box((x - 1.3, 31 - L - .3, 1.6), (x + 1.3, 30, 5), m); p.box((x - 2.1, 27.4, 1.8), (x + 2.1, 28.6, 5.2), P.flat('8a1c30 c83c50')); p.box((x - 2.1, 12, 1.8), (x + 2.1, 12.9, 5.2), P.flat('8a1c30 c83c50')); p.box((x - 2.4, .1, 3), (x + 2.4, .9, 8 - i % 2), m)
    p.box((1, 12, 0), (20, 13, 8), w); [p.box((x, 9, 0), (x + .8, 12, 6), w) for x in (3, 17)]
    for x, m, h in ((5.6, g, 1), (14.6, d, 0)):
        p.cube(x, 13, 4.4, 4, 1, 4, w); p.cube(x, 14, 4.4, 2, 3, 2, P.W_PINE); p.cube(x, 16.6, 4.4, 5.4, 7, 5.4, P.W_PINE); p.cube(x, 21, 4, 6.8, 4.2, 6.8, m); p.box((x - 3.4, 15, .8), (x + 3.4, 22, 3), m); [p.box((x + s * 2.6, 14 - h, 1.4), (x + s * 4, 22.6, 5.6), m) for s in (1, -1)]
        p.box((x - .5, 24.4, 6.6), (x + .5, 25.6, 7.6), P.M_GOLD); p.ring('y', (x, 4), 4.4, .5, 26 + h, 26.6 + h, P.M_GOLD, 8) if h else None
    p.box((10, 13.1, 5), (12.4, 13.5, 7.6), P.M_SILVER); [p.box((10.1 + i * .5, 13.1, 7.4), (10.3 + i * .5, 13.5, 8.4), P.M_SILVER) for i in range(5)]


def _projector(p):
    """Film projector of 1910 on an iron pillar: lamp house with a chimney, two reels, lens, crank; throws its light to the south. 24 wide, 50 high."""
    m, b, j = P.M_IRON, P.M_BRASS, P.M_JAPAN; k = P.flat('0c0a0c 1c181c 342c30', gloss=.4)
    for a in (0, 90, 180, 270):
        with p.at(0, 0, 0, 'y', a): p.box((-1.2, 0, 2), (1.2, 1.6, 9), m); p.box((-.9, 1.4, 1.4), (.9, 6, 3), m, rot=('x', -22.5))
    p.lathe(0, 0, [(1, 4, 2.6), (4, 21, 1.6), (21, 22.4, 3)], m); p.box((-5, 22.4, -9), (5, 24, 10), P.W_MAHOG); p.box((-4, 24, -8.6), (4, 34, 0), j); p.box((-4.4, 33.6, -9), (4.4, 34.6, .4), b); p.rod('y', (0, -4.4), 34.6, 39, 1.8, j, 8); p.rod('y', (0, -4.4), 38.6, 39.8, 2.4, b, 8)
    p.box((3.9, 26, -7), (4.3, 32, -2), b); p.box((4.2, 27.4, -5.6), (4.5, 30.4, -3.4), P.flat('ffb040 ffe090 fffbe0', ao=0, bev=0), light=15); [p.box((-4.3, 25.4 + i * 1.6, -7.4), (-3.9, 26 + i * 1.6, -1.4), b) for i in range(5)]
    p.box((-2.6, 24, 0), (2.6, 35, 6), b); p.box((-2, 25, 5.8), (2, 34, 6.6), j); p.rod('z', (0, 29), 6, 10, 2, b, 8); p.rod('z', (0, 29), 9.4, 12, 2.6, b, 8); p.rod('z', (0, 29), 11.8, 12.2, 1.9, P.flat('fff0b0 fffbe0 ffffff', ao=0, bev=0), 8, light=15)
    for y, z, r in ((41, 4.6, 6), (17.4, 6, 5.4)):
        for x in (-1.1, .9): p.ring('x', (y, z), r, 1, x, x + .3, P.M_STEEL, 8); [p.box((x, y - r + .6, z - .4), (x + .25, y + r - .6, z + .4), P.M_STEEL, rot=('x', a, (x, y, z))) for a in (0, 45, -45)]; p.box((x, y - .4, z - r + .6), (x + .25, y + .4, z + r - .6), P.M_STEEL)
        p.rod('x', (y, z), -.8, .9, r * .72, k, 8); p.rod('x', (y, z), -1.8, 1.8, .7, b, 4)
    p.box((-.6, 34, 3.6), (.6, 42, 4.6), m); p.box((-.6, 17, 5), (.6, 24, 6), m); p.box((-.5, 34, 6.2), (.5, 38.6, 6.4), k); p.box((-.5, 20, 7), (.5, 25.4, 7.2), k)
    p.rod('x', (27, 3), 2.6, 5, .6, b, 4); p.box((4.6, 26.6, 3), (5.3, 27.4, 7.4), b); p.box((4.6, 26.4, 6.6), (8, 27.6, 7.8), P.W_WALNUT)


def _toytheatre(p):
    """Bruno Crespi's own theatre in cardboard and velvet, as a lit model: curtains, footlights, scenery, a dying hero and somebody who weeps. 32 wide, 27 high, 14 deep."""
    c = P.flat('8a7448 c8ae70 ead49a fbefc8', mottle=.1); t = P.flat('24585a 34787a 4c9a98', mottle=.12); v = P.cloth(P.VELVET, freq=1.4)
    p.box((-16, 0, -7), (16, 2, 7), P.W_MAHOG); p.box((-13, 2, -6.4), (13, 3.4, 5), P.W_PINE); p.box((-13, 3, -6.8), (13, 19, -6), P.flat('1c2c54 3c5c94 e8a868', base=.5), art={'south': _toysky})
    for s in (1, -1):
        p.box((s * 11, 2, 3.4), (s * 15, 20, 5.4), t); p.box((s * 11.6, 2, 5), (s * 12.4, 20, 5.9), c); p.box((s * 13.6, 2, 5), (s * 14.4, 20, 5.9), c); p.box((s * 6.6, 3.4, 2.6), (s * 11.4, 18.4, 3.6), v); p.box((s * 6.8, 9.6, 3.5), (s * 11.2, 10.4, 3.9), P.M_GOLD)
        p.cube(s * 13, 20, 4.4, 4.6, 1.4, 3, c); p.cube(s * 13, 21.4, 4.4, 1.8, 1.8, 1.8, P.M_GOLD); p.box((s * 7, 3.4, -2), (s * 10, 13, -1.6), P.flat('1c3a20 3c6a38 6a9a50')); p.box((s * 11.2, 12, -2), (s * 5.6, 15, -1.6), P.flat('1c3a20 3c6a38 6a9a50'))
    p.box((-15.4, 18.4, 3.2), (15.4, 22, 5.6), t); p.box((-10.6, 16, 2.8), (10.6, 18.8, 3.7), v); p.box((-15.8, 21.6, 3), (15.8, 22.6, 6), c); p.box((-6, 22.6, 3.6), (6, 25, 5.2), t); p.box((-3.6, 25, 3.6), (3.6, 26.6, 5.2), c); p.rod('z', (0, 23.6), 5, 5.6, 1.8, P.M_GOLD, 8)
    for x in range(-9, 10, 3): p.cube(x, 3.4, 4.6, 1.4, 1, 1, P.M_BRASS); p.cube(x, 3.8, 4, .9, .8, .6, _BULB, light=14)
    p.box((-5, 3.4, -.6), (2, 4.4, 1), P.flat('e8e0d0 fffaf0')); p.cube(2.7, 3.5, .2, 1.4, 1.4, 1.4, P.flat('c88a60 e8b088')); p.box((-5.6, 3.4, -.4), (-4.8, 4.8, .8), P.W_EBONY)          # the hero, dead
    p.box((4.4, 3.4, -.4), (6.6, 7.4, 1.2), P.cloth('8a1c30 c83c50 f07080', freq=1)); p.cube(5.5, 7.4, .4, 1.4, 1.5, 1.4, P.flat('c88a60 e8b088')); p.box((4.6, 8.4, -.4), (6.4, 9.6, .8), P.flat('2a1410 4a2818')); p.box((3.6, 6, .8), (5, 7.8, 1.4), P.flat('f0f0f0 ffffff'))
    p.cube(-8.4, 13.6, -4, 3, 3, .3, P.flat('f8e8a0 fffbd8'), light=10); p.box((-8.5, 16.6, -4.1), (-8.3, 19, -3.9), P.flat('8a8a8a'))
    for i, x in enumerate((-6, -2, 2, 6)): p.cube(x, 2, 6.2, 1.7, 1.6 + .5 * (i % 2), 1.2, P.flat(('3a2418 6a4426', '1c1210 3a2418', 'b07a34 d8a860', '3a2418 6a4426')[i]))


def _toysky(d, w, h):
    for y in range(h): d.line((0, y, w, y), fill=hx(('1c2c54', '2c4478', '4a68a0', '7a84b0', 'c89a98', 'e8b080')[min(5, y * 6 // h)]))
    d.polygon(((0, h * .8), (w * .3, h * .45), (w * .5, h * .75), (w * .75, h * .5), (w, h * .8), (w, h), (0, h)), fill=hx('38305a')); [d.point((x * 7 % w, x * 5 % (h // 2)), fill=hx('fff8d0')) for x in range(16)]


def _register(p):
    """Brass cash register with scrolls, round keys, a pop-up price and a half-open drawer. 18 wide, 20 high; keys to the south."""
    b, g = P.M_BRASS, P.M_GOLD; p.box((-9, 0, -6), (9, 4, 6), P.W_MAHOG); p.box((-8, .8, 5), (8, 3.4, 8), P.W_WALNUT); p.box((-7.4, 3, 5.6), (7.4, 3.5, 7.6), P.M_IRON); p.cube(0, 1.6, 8.2, 3, .8, .8, b); [p.cube(x, 3.4, 6.6, 1.2, .4, 1.2, P.M_SILVER) for x in (-5, -2, 1.6, 4.4)]
    p.box((-8, 4, -5.4), (8, 7.4, 4.6), b); p.box((-7.6, 7.4, -5), (7.6, 10.6, 1.4), b); p.box((-7.2, 10.4, -4.6), (7.2, 14, -.6), b); p.box((-7.8, 13.6, -5), (7.8, 14.6, 0), g)
    for r_ in range(3):
        for i in range(6): p.cube(-6 + i * 2.4, 5.2 + r_ * 1.9, 4.6 - r_ * 1.5, 1.6, .8, 1.6, P.china('d8d0c0 f4f0e8 ffffff') if (i + r_) % 5 else P.flat('8a1c20 d04040')); p.cube(-6 + i * 2.4, 4.4 + r_ * 1.9, 4.6 - r_ * 1.5, .6, 1, .6, P.M_STEEL)
    p.box((-5.6, 14.6, -3.6), (5.6, 18.6, -1.2), b); p.box((-4.6, 15.2, -1.4), (4.6, 18, -.9), P.flat('0c0c10'), art={'south': lambda d, w, h: [d.rectangle((3 + i * 5, 0, 5 + i * 5, 4), outline=hx('f8e8b0')) for i in range(3)]}); p.box((-3, 18.4, -3.4), (3, 20, -1.4), g); p.rod('x', (9, -2), 8, 10.4, .7, b, 4); p.box((9.6, 8.6, -2.4), (10.6, 14, -1.4), b); p.cube(10.1, 14, -1.9, 1.8, 1.8, 1.8, P.W_EBONY)
    for s in (1, -1): p.box((s * 4.4, 11, -.7), (s * 6.4, 13, -.2), g); p.box((s * 1, 11.4, -.7), (s * 3, 12.6, -.2), g)


def _scroll(kind):
    """Trade sign on a wrought-iron arm; the wall is at the north side, it sticks out to the south. About 24 deep, 26 high."""
    def draw(p):
        with p.at(0, 0, -12): parts(p)

    def parts(p):
        m = P.M_IRON; p.box((-.9, 14, 0), (.9, 27, 1), m); p.box((-.5, 24, .6), (.5, 25.2, 24), m); p.box((-.4, 16, 1), (.4, 17, 12), m, rot=('x', -45, (0, 16, 1))); p.ring('x', (21, 6), 2.6, .7, -.35, .35, m, 8); p.cube(0, 23.6, 24, 1.8, 2, 1.8, P.M_BRASS); [p.box((-.15, 20, z - .15), (.15, 24.2, z + .15), m) for z in (10, 20)]
        with p.at(0, 0, 15):
            if kind == 'tooth': e = P.china('c8c0b0 ece4d4 fffaf0 ffffff'); p.box((-3, 11, -6), (3, 19, 6), e); p.box((-3.6, 13, -6.8), (3.6, 18, 6.8), e); [p.box((-2.6, 19, s * 1.4), (2.6, 20.4, s * 5.6), e) for s in (1, -1)]; [p.box((-2.4, 4, s * 2), (2.4, 11.4, s * 5.6), e) for s in (1, -1)]; p.box((3.5, 15.4, 1), (3.8, 17, 3), P.flat('5a4a3a')); p.box((-3.8, 14, -4), (-3.5, 15.6, -2), P.flat('d8a830 ffe070'))
            elif kind == 'scissors':
                for s in (1, -1):
                    with p.at(0, 13, 0, 'x', s * 22.5): p.box((-.4 + s * .3, 0, -.9), (.4 + s * .3, 11 - 3, .9), P.M_STEEL); p.box((-.5 + s * .3, -5, -.7), (.5 + s * .3, 0, .7), P.M_GOLD)
                    p.ring('x', (6, s * 3.4), 2.8, .9, -.5, .5, P.M_GOLD, 8)
                p.rod('x', (13, 0), -.9, .9, .9, P.M_BRASS, 8)
            elif kind == 'camera': p.box((-3.4, 8, -4), (3.4, 16, 3), P.W_MAHOG); [p.box((-3 + i * .3, 8.6 + i * .3, 3 + i * 1.2), (3 - i * .3, 15.4 - i * .3, 4.2 + i * 1.2), P.leather(P.LRED if i % 2 else P.LBLACK)) for i in range(3)]; p.rod('z', (0, 12), 6.6, 8.6, 2, P.M_BRASS, 8); p.box((-3.6, 15.8, -4.2), (3.6, 17, 3.2), P.M_BRASS); [p.box((-.1, 17, z - .1), (.1, 20, z + .1), m) for z in (-3, 2)]
            elif kind == 'bottle': p.rod('y', (0, 0), 4, 13, 3.2, _BG, 8); p.rod('y', (0, 0), 13, 14.6, 2.2, _BG, 8); p.rod('y', (0, 0), 14.6, 20, 1.2, P.M_GOLD, 4); p.box((-3.4, 6, -2), (3.4, 11, 2), P.paper(P.CREAM, lines=(2, .5)))
            elif kind == 'cock':
                f = P.flat('5a1810 a03018 d86028 f0a040', mottle=.5, scale=1.5); k = P.flat('101418 1c3a34 2c6a54 58a880'); p.box((-2, 8, -4), (2, 14, 3), f); p.box((-1.6, 13, 1.4), (1.6, 18, 4.4), P.flat('b05818 e8a038 ffd878')); p.box((-1.2, 17, 2.6), (1.2, 20, 5.4), f); p.box((-.4, 19.6, 2.4), (.4, 21.8, 5.2), P.flat('a01818 e03830')); p.box((-.5, 17.6, 5.2), (.5, 18.4, 6.8), P.M_GOLD); p.box((-.5, 15.6, 4.8), (.5, 17.4, 5.8), P.flat('a01818 e03830'))
                for i in range(4): p.box((-.6, 10 + i * 1.6, -9.4 + i * 1.1), (.6, 12 + i * 1.8, -3.4), k)
                [p.box((x - .3, 4, -.6), (x + .3, 8, 0), P.M_GOLD) for x in (-1, 1)]
            elif kind == 'lyre': g = P.M_GOLD; p.box((-.8, 5, -3), (.8, 7.4, 3), g); [(p.box((-.7, 7, s * 2.6), (.7, 12, s * 4.6), g), p.box((-.7, 11.6, s * 3.8), (.7, 17, s * 5.4), g), p.box((-.7, 16.6, s * 4.6), (.7, 19, s * 6.6), g)) for s in (1, -1)]; p.box((-.6, 15, -4.4), (.6, 16.2, 4.4), g); [p.box((-.12, 7, z - .12), (.12, 15.4, z + .12), P.M_SILVER) for z in (-2, -.7, .7, 2)]
    return draw


def _wreath(p):
    """Funeral wreath with a ribbon, delivered to the dressing room of a man who is on again at eight. 24 wide, 28 high; back at the north side."""
    r = np.random.default_rng(3); p.ring('z', (0, 16), 10.4, 3, 0, 1.4, P.wicker(P.WICK), 8)
    for i in range(34): a = i / 34 * 6.283; q = 9 + r.uniform(-1.3, 1.3); p.cube(q * math.cos(a), 16 + q * math.sin(a), 1.6 + r.uniform(0, 1), 3.2, 3.2, 2.4, P.flat(('1c3a1c 3c6a34 6a9a50', 'c8c0b0 f4f0e4 ffffff', '1c3a1c 3c6a34 6a9a50', '7a2440 c04a68 f0a0b0')[i % 4], mottle=.5, scale=1), rot=('z', (0, 22.5, 45)[i % 3]))
    rb = P.cloth('3a1438 6a2860 9a4c90 c880b8', freq=2)
    for s in (1, -1): p.box((s * .4, 0, 2.4), (s * 4, 9, 3), rb, rot=('z', s * 22.5, (0, 9, 2.6))); p.box((s * .6, 6.6, 2.6), (s * 5, 10, 4.2), rb)
    p.box((-1, 7, 3), (1, 9.4, 4.8), rb)


def _hankies(p):
    """Line of wept-in handkerchiefs, still dripping. 44 wide, 12 high; hangs."""
    p.box((-22, 11.2, -.15), (22, 11.6, .15), P.wood(P.ROPE)); c = ('d8d8e4 f4f4fa ffffff', 'e8c8c8 f8e4e0 fff6f2', 'c8dce8 e4f0f6 ffffff')
    for i in range(6): x = -18.4 + i * 7.3; p.box((x - 2.8, 4.6 - i % 2, -.4), (x + 2.8, 11.6, .3), P.cloth(c[i % 3], freq=2.4)); [p.cube(x + s * 1.6, 11, 0, .7, 1.8, 1.2, P.W_PINE) for s in (1, -1)]; p.cube(x - 1 + i % 3, 2.4 - i % 2, 0, .5, 1, .5, P.flat('8cc3e6 d9f2fb', gloss=.6))


# ------------------------------------------------------------------ scenery of the property room
def _cloud(p):
    w = P.flat('a8b8c8 ccd8e4 ecf2f6 ffffff', mottle=.12); [p.box((a, y, -.8), (b, y + h, .8), w) for a, b, y, h in ((-20, 20, 2, 7), (-15, 14, 8, 6), (-9, 3, 13, 5), (6, 16, 11, 4), (-22, -18, 3.6, 4))]; [p.box((a, y, .7), (b, y + 1, 1), P.flat('8a9ab0 a8b8c8')) for a, b, y in ((-16, -6, 5), (0, 12, 6), (-8, 0, 10))]
    p.box((-1, 0, -2.4), (1, 12, -.8), P.W_PINE); p.box((-1, 0, -8), (1, 1.2, -.8), P.W_PINE)


def _waves(p):
    for i, (z, c) in enumerate(((-5, '1c3a60 2c5a88 4a84b0'), (0, '24607c 3a88a4 68b4c8'), (5, '2c7a80 4aa4a4 88d0c4'))):
        m = P.flat(c, mottle=.12); p.box((-23, 0, z - .6), (23, 6 - i, z + .6), m)
        for k in range(6): x = -20 + k * 7.4 + i * 2; x < 20 and (p.box((x - 2.6, 5 - i, z - .6), (x + 2, 9 - i, z + .6), m), p.box((x - 1, 8 - i, z - .6), (x + 3, 10.6 - i, z + .6), m), p.box((x + 1, 9.6 - i, z + .5), (x + 4, 11 - i, z + .9), P.flat('d8ecf0 ffffff')), p.box((x - 2.4, 7.4 - i, z + .5), (x, 8.4 - i, z + .9), P.flat('d8ecf0 ffffff')))
    [p.box((s * 21, 0, -7), (s * 23, 1.6, 7), P.W_PINE) for s in (1, -1)]


def _moon(p):
    """Crescent moon of gilded pasteboard with a face, on a wire. 22 wide, 26 high; hangs."""
    y = P.flat('b8860c e0b838 f8e080 fff8c8', mottle=.12); [p.box((a, h, -1), (b, h + 2.05, 1), y) for a, b, h in ((-1, 7, 0), (-5, 5, 2), (-7.4, 1, 4), (-9, -1.6, 6), (-10, -3, 8), (-10, -3, 10), (-9, -1.6, 12), (-7.4, 1, 14), (-5, 5, 16), (-1, 7, 18))]
    p.box((-3.2, 9, -.8), (-1, 11, .8), y); p.box((-7, 12, .9), (-5, 13, 1.3), P.flat('5a3a08')); p.box((-6, 6.6, .9), (-2.4, 7.4, 1.3), P.flat('8a2818')); p.box((-9, 7.6, .9), (-7, 9.4, 1.2), P.flat('e89060')); p.box((-.1, 20, -.1), (.1, 26, .1), P.flat('8a8a8a'))


def _horse(p):
    """Papier-mache charger of the third act: half a horse with a caparison, two holes for the legs of the actor. 14 wide, 34 long, 30 high; faces south."""
    c = P.flat('8a8a94 b8b8c0 dcdce0 f8f8f4', mottle=.14); m = P.wood('3a2a24 6a4a3a 9a7258', rough=1.4); v = P.cloth('6a1418 a82828 d85040 f09070', freq=2.4); g = P.M_GOLD
    p.box((-4.4, 11, -13), (4.4, 18, 9), c); p.box((-5, 6, -12), (5, 14, 8), v); p.box((-5.2, 5.4, -12.2), (5.2, 6.4, 8.2), g); p.box((-2.6, 17.4, -4), (2.6, 18.8, 3), P.flat('1c1414 2c2020')); p.box((-3, 18, 4), (3, 26, 11), c, rot=('x', 22.5, (0, 18, 7)))
    with p.at(0, 25, 12, 'x', 22.5): p.box((-2.6, -2.6, -3), (2.6, 3.4, 5), c); p.box((-2.2, -2.6, 4.6), (2.2, 1.6, 10), c); p.box((-2.3, -1.6, 8.6), (2.3, .6, 10.2), P.flat('5a3a34 8a5a50')); [p.box((s * 2.4, .6, 1.6), (s * 2.8, 2.4, 3.6), P.flat('0a0a10 181420')) for s in (1, -1)]; [p.box((s * .8, 3, -2.6), (s * 2.2, 6.6, -.8), c) for s in (1, -1)]; p.box((-2.8, -.6, 4), (2.8, .4, 5), g)
    for i in range(6): p.box((-.9, 19 + i * 1.7, 1.4 + i * 1.5), (.9, 23 + i * 1.7, 4 + i * 1.5), m)
    p.box((-1, 6, -15), (1, 17, -13), m); p.box((-5.6, 0, -9), (5.6, 1, -7), P.W_PINE); p.box((-5.6, 0, 4), (5.6, 1, 6), P.W_PINE); [p.box((-.7, .8, z - .7), (.7, 7, z + .7), P.W_PINE) for z in (-8, 5)]


def _wind(p):
    """Wind machine: slatted drum under a strip of canvas with a crank. 24 wide, 22 high."""
    w = P.W_OAK; [p.box((s * 9, 0, -6), (s * 10.4, 2, 6), w) for s in (1, -1)]; [p.box((s * 9.2, 1, -1), (s * 10.2, 12, 1), w) for s in (1, -1)]; p.rod('x', (12, 0), -11, 13, .6, P.M_IRON, 4); p.rod('x', (12, 0), -8.6, -7.8, 7, w, 8); p.rod('x', (12, 0), 7.8, 8.6, 7, w, 8)
    for a in range(8):
        with p.at(0, 12, 0, 'x', a * 45): p.box((-8, 6, -.7), (8, 7.4, .7), w)
        with p.at(0, 12, 0, 'x', a * 45 + 22.5): p.box((-8, 6, -.6), (8, 7.2, .6), w)
    cv = P.cloth('a89878 ccbc98 ece0c0', freq=5); p.box((-7, 19, -5), (7, 19.6, 5), cv); p.box((-7, 6, 7), (7, 19, 7.5), cv); p.box((-7, 4, -7.5), (7, 19, -7), cv); p.box((12.4, 6, -.6), (13.4, 12.6, .6), P.M_IRON); p.box((12.4, 5.6, -.7), (17, 7, .7), P.W_WALNUT)


def _cannon(p):
    """Stage cannon of painted wood; the muzzle smokes flour. 14 wide, 30 long, 15 high; aims south."""
    b = P.flat('1c2018 343c30 545e4c 7c8870', mottle=.2, gloss=.3); w = P.W_MAHOG
    with p.at(0, 9.6, 0, 'x', -22.5): p.rod('z', (0, 0), -9, 4, 3, b, 8); p.rod('z', (0, 0), 4, 13, 2.4, b, 8); p.rod('z', (0, 0), 12.4, 14, 3, P.M_BRASS, 8); p.rod('z', (0, 0), 13.6, 14.2, 1.6, P.flat('050505'), 8); p.rod('z', (0, 0), -2, -.8, 3.4, P.M_BRASS, 8); p.cube(0, -1.2, -10, 2, 2.4, 2.4, P.M_BRASS)
    for s in (1, -1): p.box((s * 3, 3, -12), (s * 4.4, 8, 4), w); p.ring('x', (6, 1), 6, 1.2, s * 4.6 - .6, s * 4.6 + .6, w, 8); [p.box((s * 4.6 - .4, 1, .4), (s * 4.6 + .4, 11, 1.6), w, rot=('x', a, (s * 4.6, 6, 1))) for a in (0, 45, -45)]; p.box((s * 4.6 - .4, 5.4, -4), (s * 4.6 + .4, 6.6, 6), w)
    [p.ball(x, 1.6 + y, z, 1.6, b, 3) for x, y, z in ((-2, 0, 13), (2, 0, 13), (0, 0, 15.6), (0, 2.6, 13.8))]


def brolly(name, ramps):
    """The open umbrella of props_b in other colours, model south_brolly_<name>; written at once."""
    from . import props_b as pb
    m = pb.M('south_brolly_' + name); cl = pb._gores(list(ramps), 1.4, .5); un = pb._gores(list(ramps), 2.2, .2); pb._canopy(m, 26, 15, pb.DOME, cl, un); drop = pb.canvas(25, 4); xx = np.arange(25)
    for y in range(4): drop[y, np.abs(xx - 12) > y * 3 - 4 + (y == 0) * 4 - (y < 2) * 9] = pb.RAMP[ramps[0]][4 - y // 2]
    w = 15 * math.tan(math.pi / 8)
    for k in range(8): m.box((-w, 24, 14.95), (w, 26.1, 14.95), None, ('y', 45 * k, (0, 0, 0)), faces='south north', paint={'south': drop, 'north': drop})
    m.box((-.3, 30.8, -.3), (.3, 34, .3), pb.STEEL); m.box((-.4, 5, -.4), (.4, 26, .4), pb.OAK, grain='y'); m.box((-.9, 21, -.9), (.9, 22, .9), pb.BRASS)
    for k in range(4): j = m.n(); m.rod((0, 21.6, 0), 'z', 67.5, 13.4, .35, pb.STEEL); m.turn(j, 'y', 90 * k)
    m.box((-.7, 1.6, -.7), (.7, 6.6, .7), pb.OAK, grain='y'); m.rod((0, 1.9, 0), 'z', 135, 2, 1.4, pb.OAK); m.box((-3.4, .1, -.7), (-1, 1.5, .7), pb.OAK, grain='x'); return m.done(.55)


BROLLIES = {'red': ('red', 'linen'), 'sun': ('yellow', 'orange'), 'sea': ('blue', 'sky'), 'leaf': ('green', 'leaf'), 'rose': ('pink', 'crimson'), 'plum': ('crimson', 'coral'), 'snow': ('linen', 'sky')}

OWN.update({
    'south_crystal_a': (_crystal(24, 36), .95, 2), 'south_crystal_b': (_crystal(38, 26), .95, 2), 'south_crystal_c': (_crystal(24, 36, 'dead'), .95, 2), 'south_crystal_d': (_crystal(38, 26, 'dead'), .95, 2), 'south_crystal_open': (_crystal(36, 34, None), 1.3334, 2), 'south_bulbs': (_bulbs, 1.05, 2), 'south_crate': (_champagne_crate, .72, 2), 'south_crate_shut': (_crate_shut, .72, 2), 'south_coupes': (_coupes, .62, 2), 'south_herbs': (_herbs, 1.1, 2), 'south_wigs': (_wigs, 1.05, 2),
    'south_projector': (_projector, .74, 2), 'south_toytheatre': (_toytheatre, .72, 2), 'south_register': (_register, .6, 2), 'south_wreath': (_wreath, .8, 2), 'south_hankies': (_hankies, 1.05, 2), 'south_cloud': (_cloud, 1., 2), 'south_waves': (_waves, 1., 2), 'south_moon': (_moon, .9, 2),
    'south_horse': (_horse, .95, 2), 'south_wind': (_wind, .85, 2), 'south_cannon': (_cannon, .8, 2)})
OWN.update({'south_pegs_' + k: (_pegs(k), 1., 2) for k in ('smith', 'shop', 'lady', 'guests', 'kitchen')}); OWN.update({'south_shelf_' + k: (_shelf(k), .95, 2) for k in ('store', 'sweets', 'paint', 'apothecary')})
OWN.update({'south_sign_' + k: (_scroll(k), 1.15, 2) for k in ('tooth', 'scissors', 'camera', 'bottle', 'cock', 'lyre')})


def build():
    """Writes the flat pictures, borders and umbrellas (the boxes of OWN are written by zone_south.props)."""
    for n in FLAT: flat_write(n)
    for k in CENEFAS: [_cenefa(k, n) for n in (1, 2, 3)]
    for k, r in BROLLIES.items(): brolly(k, r)
