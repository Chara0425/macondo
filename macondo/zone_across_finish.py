"""Painted walls, floors and rugs of the houses opposite the Buendia house: every room has its own paper, and the paper says who lives there.
The painters come from zone_house_kit; everything made here is called ax_*."""
import math

import numpy as np

from . import zone_house_kit as K
from .zone_house_kit import Look, bricks, cement, hx, lime, panels, paper, peel, planks, rosette, stripes, strip, tilework

_vn, _hash = K._vn, K._hash
TH = .4                                                          # thickness of the paint: what hangs on the wall 2 cm in front of it stays visible

# ------------------------------------------------------------------ little pictures
SUITS = ['.xx.xx......k.......x.......kkk...', 'xxxxxxx....kkk.....xxx......kkk...', 'xxxxxxx...kkkkk...xxxxx...kkkkkkk.', '.xxxxx...kkkkkkk...xxx....kkkkkkk.', '..xxx.....k.k.k.....x.....k..k..k.', '...x.......kkk..............kkk...']
FISH = ['....xxx.......', '..xxxxxx..x...', '.xoxxxxxxxx...', '..xxxxxx..x...', '....xxx.......']
SHOE = ['.xx..xx...', 'xo....ox..', 'xx....xx..', 'xo....ox..', '.xx..xx...', '..xxxx....']
XII = ['x.x.x.x....', 'x.x.x.x....', '.x..x.x....', 'x.x.x.x....', 'x.x.x.x....']
MORSE = ['xxx.x.xxx.xxx...xxx.xxx.xxx...x.xxx.x...x.xxx.x...x.x...xxx.x...', 'xxx.x.xxx.xxx...xxx.xxx.xxx...x.xxx.x...x.xxx.x...x.x...xxx.x...']
WHEAT = ['...x....', '.x.x.x..', '..xxx...', '.x.x.x..', '..xxx...', '...x....', '...x....']
FROST = ['x..x..x...', '.x.x.x....', '..xxx.....', 'xxxxxxx...', '..xxx.....', '.x.x.x....', 'x..x..x...']
CROSS = ['..x.....', 'xxxxx...', '..x.....', '..x.....', '..x.....']
FELT = ['.r.....y.....b.....p....', 'rwr...ywy...bwb...pwp...', '.r.....y.....b.....p....', '.g.....g.....g.....g....', '..g...g.....g.....g.....']
HERB = ['..x....x..', '.xx.x.xx..', '..xxxxx...', '....x.....', '.xx.x.xx..', '..xxxxx...', '....x.....', '....x.....']
SPRIG = ['..x..', '.xyx.', '..x..', '..z..', '.zz..', '..z..']
BELLS = ['.xxx.', 'xxxxx', 'xxxxx', '.y.y.', '..z..', '..z..', '.zz..']
DAMASK = ['.....x......', '....xxx.....', '...xxyxx....', '..xx.y.xx...', '.xx.xyx.xx..', '.x.xxyxx.x..', '.x.x.y.x.x..', '.xx.xyx.xx..', '..xx.y.xx...', '...xxyxx....', '..x.xxx.x...', '.x...x...x..', 'xx...x...xx.', '.xx..x..xx..', '..xxxxxxx...', '............']
KEYS = ['.xx....', 'x..x...', 'x..x...', '.xx....', '..x....', '..xx...', '..x....', '..xx...']
KEY_FRET = ['xxxxxxx.', 'x.....x.', 'x.xxx.x.', 'x.x...x.', 'x.xxxxx.', 'x.......']
AZ = ['b......y', '.b....y.', '..bbbb..', '..b..b..', '..b.yb..', '..bbbb..', '.y....b.', 'y......b']
AZ2 = ['gg....oo', 'g..gg..o', '..gggg..', '.gg..gg.', '.gg..gg.', '..gggg..', 'o..gg..g', 'oo....gg']


def check(a, b, n=16, seam='5a564e'):
    """Chequered tiles n pixels wide with a thin seam, each a little different."""
    A, B, S_ = hx(a), hx(b), hx(seam)
    def f(u, v, W, H):
        i, j = np.floor(u / n), np.floor(v / n); r = np.where(((i + j) % 2 == 0)[..., None], A, B) * (.92 + .13 * _hash(i, j, 3))[..., None]; r = r * (.97 + .06 * _vn(u / 6, v / 5, 4))[..., None]
        return np.where(((np.floor(u) % n == 0) | (np.floor(v) % n == 0))[..., None], S_, r)
    return f


def disc(img, u, v, x, y, r, col, k=1., rim=None):
    d = np.hypot(u - x, v - y); m = d < r; img[m] = img[m] * (1 - k) + hx(col) * k
    if rim: q = (d >= r) & (d < r + 1); img[q] = img[q] * .55 + hx(rim) * .45


def rect(img, x0, y0, x1, y1, col, k=1.):
    H, W = img.shape[:2]; a, b, c, d = (int(max(0, q)) for q in (x0, y0, x1, y1)); img[b:min(H, d), a:min(W, c)] = img[b:min(H, d), a:min(W, c)] * (1 - k) + hx(col) * k


def write(img, x, y, text, col, size=16, k=1.):
    """Chinese or Latin letters painted on the wall (x, y = upper left corner)."""
    from PIL import Image, ImageDraw
    H, W = img.shape[:2]; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((x, y), text, font=K.font(size), fill=255); q = np.array(m)[..., None] / 255. * k; img[...] = img * (1 - q) + hx(col) * q


def soot(img, u, v, x, r, col='2a221c', k=.7):
    """Smoke above a fire: x = middle, widening upwards."""
    H = img.shape[0]; w = r * (.55 + .8 * (1 - v / H)); a = np.clip(1 - np.abs(u - x) / w - .35 * (_vn(u / 5, v / 7, 60) - .3), 0, 1) * np.clip(1.25 - v / H, 0, 1) * k; a = np.round(a * 5) / 5; img[...] = img * (1 - a[..., None]) + hx(col) * a[..., None]


def splash(img, u, v, rng, cols, n=9, y0=10):
    H, W = img.shape[:2]
    for i in range(n):
        x, y, r = rng.uniform(4, W - 4), rng.uniform(y0, H - 14), rng.uniform(1.6, 4.6); c = cols[i % len(cols)]; disc(img, u, v, x, y, r, c, .9)
        for _ in range(5): a, q = rng.uniform(0, 6.3), r + rng.uniform(1, 5); disc(img, u, v, x + q * math.cos(a), y + q * math.sin(a), rng.uniform(.6, 1.4), c, .9)
        rect(img, x - .5, y, x + .7, y + rng.uniform(5, 22), c, .85)


# ------------------------------------------------------------------ the looks that need more than a pattern
APOTH = paper(HERB, {'x': '6f9a7c'}, 'ece6d0', 14, 16)


def office_walls(img, u, v, sd, solid):
    """The order says blue: the painter has got as far as this."""
    H, W = img.shape[:2]; edge = {'e': W + 9, 's': W * .30, 'n': W * .16, 'w': -9}[sd]; q = (u if sd == 's' else W - u if sd == 'n' else u); lim = edge + 7 * (_vn(v / 2.2, v * 0, 61) - .5) * 2
    m = (q < lim) & (v > 5) if sd != 'w' else np.zeros_like(u, bool); b = lime('3f8fc4', '2f74a8', 1.3)(u, v, W, H); img[m] = b[m]
    drip = (q >= lim) & (q < lim + 5) & (_hash(u, u * 0, 62) > .72) & (v > 12) & (v < 40) & (sd in 'sn'); img[drip] = b[drip]


def carpenter_walls(img, u, v, sd, solid):
    """The pharmacy's own paper after a lifetime: gone in sheets, darker where the shelves of jars kept the light off."""
    H, W = img.shape[:2]; mud = lime('b59268', '94714c', 1.3); img[...] = img * .82 + hx('b8a684') * .18
    if sd == 'n':
        for k in range(4): rect(img, 32, 8 + k * 13, 110, 8 + k * 13 + 10, '8fb79a', .5); [rect(img, 34 + 6.2 * i, 9 + k * 13, 38 + 6.2 * i, 8 + k * 13 + 9, 'f2ecd8', .75) for i in range(12) if _hash(np.array(i * 1.), np.array(k * 1.), 8) > .2]
    if sd == 'w': rect(img, 40, 10, 88, 58, '8fb79a', .45)
    peel(img, u, v, .43, mud, {'n': 1, 's': 2, 'e': 3, 'w': 4}[sd]); K.damp(img, u, v, np.random.default_rng(5), 3, k=.4)
    if sd == 'e':
        for i in range(13): rect(img, 12 + 5 * (i % 7) + (i // 7) * 2, 30 + 9 * (i // 7), 13 + 5 * (i % 7) + (i // 7) * 2, 36 + 9 * (i // 7), '3a3028', .8)
        rect(img, 12, 33, 34, 34, '3a3028', .8)


def carpenter_floor(img, u, v):
    """The pharmacy's black and white, mended with whatever board was left over."""
    img = img * .8 + hx('9a8a70') * .2; q = .6 * _vn(u / 60, v / 44, 71) + .4 * _vn(u / 20, v / 18, 72); W, H = img.shape[1], img.shape[0]
    b1, b2 = planks('a87c48', '7c5830', 9, 'x', 90)(u, v, W, H), planks('c69c62', '94703e', 11, 'z', 80)(u, v, W, H)
    m = np.floor(v / 9) * 9; r = _vn(np.floor(u / 64) + 9, m / 17, 73); img = np.where((r > .62)[..., None], b1, img); m2 = (_vn(np.floor(u / 11) / 3.2, np.floor(v / 80) + 4, 74) > .74); img = np.where((m2 & (r <= .62))[..., None], b2, img)
    crack = np.abs(_vn(u / 26, v / 26, 75) - .5) < .012; return np.where((crack & (r <= .62))[..., None], hx('2a241e'), img * (1 - .25 * (q > .66))[..., None])


def heights(img, u, v, sd, solid):
    """Where customers are measured."""
    H, W = img.shape[:2]
    if sd != 'e': return
    x = 52; rect(img, x, 6, x + 9, 60, 'e8d6a4', .95)
    for i in range(18): rect(img, x, 8 + i * 3, x + (6 if i % 3 == 0 else 3), 9 + i * 3, '3a2c1c')


def tideline(img, u, v, sd, solid):
    """How high the swamp stood on the men who slept here: they leaned on the wall."""
    H, W = img.shape[:2]; m = v > H - 21 + 5 * (_vn(u / 9, u * 0, 63) - .5); mud = lime('8a6a48', '6c5236', 1.4)(u, v, W, H); img[m] = img[m] * .35 + mud[m] * .65; r = np.random.default_rng(ord(sd))
    for i in range(3):
        x, y = r.uniform(14, W - 14), r.uniform(26, 38); disc(img, u, v, x, y, 2.4, '7a5a3a', .75); [rect(img, x - 3 + 1.8 * k, y - 6, x - 2 + 1.8 * k, y - 1, '7a5a3a', .75) for k in range(4)]


def plate_ghosts(img, u, v, sd, solid):
    """Forty-eight pale rounds with a nail in the middle: here hung the plates."""
    H, W = img.shape[:2]; n = {'n': 16, 's': 8, 'e': 12, 'w': 12}[sd]; per = {'n': 8, 's': 4, 'e': 4, 'w': 4}[sd]; x0 = {'n': W / 2, 's': W * .3, 'e': W / 2, 'w': W * .7}[sd]
    for i in range(n): x = x0 + (i % per - (per - 1) / 2) * 9.6 + 2 * (i // per % 2); y = 11 + 9.4 * (i // per); disc(img, u, v, x, y, 3.9, 'f6ebc4', .9, 'a88848'); disc(img, u, v, x, y, .8, '4a3420')


def star_night(img, u, v, sd, solid):
    """One bed, two bakers: half the room is day and half is night."""
    H, W = img.shape[:2]; night = {'n': u > W * .5, 'e': np.ones_like(u, bool), 'w': np.zeros_like(u, bool), 's': u < W * .5}[sd]; n = lime('28345e', '1c2648', 1.2)(u, v, W, H); m = night & (v < H - 17); img[m] = n[m]; r = np.random.default_rng(3 + ord(sd))
    for i in range(16):
        x, y = r.uniform(3, W - 3), r.uniform(4, H - 22); xi, yi = int(x), int(y)
        if night[yi, xi]: rect(img, xi, yi, xi + 1, yi + 1, 'f8e8a0'); i % 4 == 0 and (rect(img, xi - 1, yi, xi + 2, yi + 1, 'f8e8a0'), rect(img, xi, yi - 1, xi + 1, yi + 2, 'f8e8a0'))
    if sd == 'e': disc(img, u, v, W * .72, 13, 6, 'f4ecc8'); disc(img, u, v, W * .72 - 3, 11.4, 5.2, '26325a')
    if sd == 'w':
        disc(img, u, v, W * .6, 15, 6, 'f2b93a'); [disc(img, u, v, W * .6 + 9 * math.cos(a * .7854), 15 + 9 * math.sin(a * .7854), 1.4, 'f2b93a') for a in range(8)]


def bake_walls(img, u, v, sd, solid):
    H, W = img.shape[:2]; r = np.random.default_rng(11 + ord(sd))
    if sd == 'w': soot(img, u, v, W * .42, 30); soot(img, u, v, W * .62, 16, k=.45)
    for i in range(7):
        x, y = r.uniform(8, W - 8), r.uniform(28, 48); disc(img, u, v, x, y, 2.6, 'fffcf2', .85); [rect(img, x - 3 + 1.8 * k, y - 6 - (k % 3 == 1), x - 2 + 1.8 * k, y - 1, 'fffcf2', .85) for k in range(4)]


def dye_walls(img, u, v, sd, solid):
    splash(img, u, v, np.random.default_rng(20 + ord(sd)), ('b8282e', 'e8b81e', '2a5cb0', 'b03a96', '6a3a9a'), 13 if sd == 'n' else 7)


def kitchen_soot(x, side):
    def f(img, u, v, sd, solid):
        if sd == side: soot(img, u, v, img.shape[1] * x, 26, k=.55)
    return f


def rain_stain(img, u, v, sd, solid):
    """The telegraph room is the only one in the street where it rains."""
    H, W = img.shape[:2]; r = np.random.default_rng(31 + ord(sd))
    if sd in 'se':
        for i in range(9): x, l = r.uniform(4, W - 4), r.uniform(14, 44); q = (np.abs(u - x - 1.5 * np.sin(v / 9 + i)) < r.uniform(.6, 1.8)) & (v < l); img[q] = img[q] * .86 + hx('8a8a74') * .08
        K.damp(img, u, v, r, 2, '8a8c70', True, .2)


def wax_tears(img, u, v, sd, solid):
    H, W = img.shape[:2]
    if sd == 'e': soot(img, u, v, W * .74, 20, k=.5)


def straw_dust(img, u, v, sd, solid):
    H, W = img.shape[:2]; q = (_hash(u, v / 3, 64) > .985) & (v > H * .55); img[q] = hx('f0d890')


def seventeen(img, u, v, sd, solid):
    """Seventeen crosses of ash under the ceiling; the eleventh is not there."""
    H, W = img.shape[:2]; n = {'w': range(0, 6), 'n': range(6, 8), 'e': range(8, 14), 's': range(14, 17)}[sd]; k = len(n)
    for i, q in enumerate(n):
        x = W * (i + .5) / k + (0 if sd != 'n' else (-9 if i == 0 else 9)); c = 'f4ead8' if q == 10 else '2a2c40'; rect(img, x - 1, 7, x + 1, 18, c); rect(img, x - 4, 10, x + 4, 12, c)


def night_marks(img, u, v, sd, solid):
    H, W = img.shape[:2]
    if sd != 'w': return
    for i in range(96): x, y = 6 + 2.9 * (i % 24), 12 + 8 * (i // 24); rect(img, x, y, x + 1, y + 5, 'efe6d0', .85); i % 5 == 4 and rect(img, x - 11, y + 2, x + 1, y + 3, 'efe6d0', .85)


WHITE, INK = 'f1ece0', '33241a'
# name: (x0, z0, x1, z1, first air layer, clear height), look, floor painter, floor border (painter, width, line), rug list
R = {
    'office': ((29, -36, 35, -31, 69, 3), Look(lime('f3eedf', 'e2d9c2'), lime('9a5236', '7d3f28'), 15, rail='5a2c1a', skirt=INK, cornice=None, casing='5c4128', after=office_walls), bricks('b4663f', '8d4a2c', 'c9b294', 12, 6), None, [('hide', 30.2, -35.1, 34.0, -32.4, ('efe6d2', '6a432a', 'ffffff', 'ffffff', 'ffffff'))]),
    'soldiers': ((29, -41, 35, -38, 69, 3), Look(lime('b58d62', '96714a', 1.5), None, rail=None, skirt='6a4c32', cornice=None, casing='5c4128', age=.7, ao=.3), cement('9d7852', '7f5f3e'), None, []),
    'pharmacy': ((38, -36, 44, -31, 70, 4), Look(APOTH, panels('3f8580', '275955', '66a89e', 16), 18, paper(KEY_FRET, {'x': 'b98f3a'}, 'ece6d0', 8, 8, False), 8, rail='b98f3a', skirt='1e3c3a', cornice='f6f1e2', casing='2c625e', bead='b98f3a', ao=.16), check('f0ece2', '23262c', 32), (strip(['x'] * 7 + ['.', 'x', 'x', '.', 'x'], {'x': '275955'}, 'b98f3a'), 12, '23262c'), []),
    'still': ((38, -43, 44, -39, 70, 4), Look(lime('ecebe0', 'dcdccb'), tilework(AZ, {'b': '3f8580', 'y': 'c9983e'}, 'f2f1ea'), 26, paper(HERB, {'x': 'a9b98c'}, 'ecebe0', 14, 9, False), 9, rail='3f8580', skirt='3a4a48', cornice='f6f1e2', casing='2c625e'), bricks('b96f4c', '96543a', 'd2bfa4', 16, 8), (strip(['d', 'd', '.', '.'], {'d': '6a3a28'}, 'c08a68'), 8, None), []),
    'her_room': ((38, -53, 41, -49, 70, 3), Look(paper(SPRIG, {'x': 'e8e4f0', 'y': 'd8a84a', 'z': '7a94a8'}, 'b7c7d6', 13, 14), lime('6b7096', '585c80'), 16, None, rail='494d70', skirt='33364e', cornice='eef0f2', casing='e2e4e8', bead='e8e4f0'), planks('b98f5c', '916a3e', 9, 'x'), None, [('kilim', 38.9, -51.6, 41.2, -49.5, ('6b7096', '33364e', 'e8e0cc', 'd8a84a', 'f4efe2'))]),
    'carpenter': ((47, -36, 53, -31, 70, 4), Look(APOTH, panels('5d7f78', '3c5551', '86a096', 16), 18, paper(KEY_FRET, {'x': '9a8450'}, 'd8ccb0', 8, 8, False), 8, rail='8a744a', skirt='3a332a', cornice='cfc4aa', casing='6a523a', age=.8, ao=.24, after=carpenter_walls), check('dcd6c8', '3a3a3c', 32), None, []),
    'store': ((47, -43, 53, -39, 70, 4), Look(lime('cfc4aa', 'b8ab8c', 1.4), lime('7c6248', '644e38'), 14, None, rail=None, skirt='3e3024', cornice=None, casing='5c4128', age=.6, after=heights), planks('a5804f', '7c5c36', 12, 'z', 110), None, []),
    'his_kitchen': ((50, -53, 53, -49, 70, 3), Look(lime('dccdae', 'c2b08c', 1.4), lime('8a5f42', '6e4a32'), 15, None, rail='5c4128', skirt='3e3024', cornice=None, casing='5c4128', age=.5, after=kitchen_soot(.25, 'n')), bricks('a5603e', '80472c', 'b89c7c', 16, 16), None, []),
    'passage': ((61, -36, 63, -31, 70, 4), Look('f3e9d6', tilework(AZ2, {'g': '8c3036', 'o': 'c98a34'}, 'f2e8d2'), 26, paper(KEYS, {'x': 'a87c3c'}, 'f3e9d6', 12, 9, False), 9, rail='8c3036', skirt='4a2024', cornice='f8f0e0', casing='8a6844', ao=.16), rosette(['rr....cc', 'rr....cc', '..rr....', '..rr....', '....rr..', '....rr..', 'cc....rr', 'cc....rr'], {'r': '8c3036', 'c': 'd9a656'}, 'efe2c8', 16), (strip(['r', '.', '.'], {'r': '6a2228'}, 'e0ceac'), 6, None), []),
    'widow': ((56, -36, 59, -31, 70, 4), Look(paper(DAMASK, {'x': '5a1c2c', 'y': '7c3040'}, '6f2434', 14, 18), panels('3f2a20', '261812', '644632', 16), 20, paper(CROSS, {'x': 'b08c48'}, '2c1a16', 11, 8, False), 8, rail='b08c48', skirt='1c110c', cornice='b08c48', casing='2e1e16', ao=.22), planks('7c5a3a', '583e26', 9, 'z'), None, [('persian', 56.9, -35.2, 58.9, -31.7, ('8a2838', '1c1418', 'c9a052', 'ecdcb4', '3c3c50'))]),
    'bed_a': ((65, -36, 68, -31, 70, 4), Look(lime('b4c79e', 'a0b48a'), lime('4d6b46', '3e5838'), 17, paper(SUITS, {'x': 'a8343a', 'k': '262626'}, 'e8e4cc', 36, 9, False), 9, rail='3a4a2c', skirt='26301e', cornice='e8e4cc', casing='5c4128'), bricks('ad6844', '87492e', 'c4a98a', 16, 8), None, [('kilim', 65.2, -35.3, 66.9, -31.6, ('4d6b46', '26301e', 'e8d9a8', 'a8343a', 'efe6cc'))]),
    'bed_b': ((64, -46, 68, -42, 70, 4), Look(lime('b9ccd4', 'a3b9c4'), None, 0, paper(['.x..x...', 'x.xx.x..', '........', 'x.xx.x..', '.x..x...'], {'x': '4a7488'}, 'd8e2e4', 8, 7, False), 8, rail=None, skirt='3c4c54', cornice='e4eaea', casing='5c4128', after=tideline), planks('8f7350', '6a5236', 10, 'x'), None, [('straw', 64.6, -45.4, 66.8, -42.6, ('d8b870', 'b08c44', '6a7c5a', 'ffffff', 'ffffff'))]),
    'china': ((64, -51, 68, -48, 70, 4), Look(lime('dcb865', 'caa450'), lime('8c3036', '74262c'), 16, None, rail='5a1c20', skirt='34140f', cornice='f0e0b4', casing='5c4128', after=plate_ghosts), check('c87a4c', 'e8d3a8', 24), None, []),
    'kitchen': ((64, -57, 68, -53, 70, 4), Look(lime('f0e8d4', 'ddd2b8'), tilework(['........', '.bb..bb.', '.b.bb.b.', '..b..b..', '..b..b..', '.b.bb.b.', '.bb..bb.', '........'], {'b': '3a62a0'}, 'f2f0e8'), 26, None, rail='3a62a0', skirt='3c3a40', cornice=None, casing='5c4128', after=kitchen_soot(.45, 'e')), bricks('b0623e', '8a482c', 'cbb294', 16, 16), None, []),
    'landing': ((61, -36, 63, -31, 75, 4), Look(lime('56669c', '465488'), lime('2c3560', '222a4e'), 16, None, rail='c9a052', skirt='12162a', cornice='c9a052', casing='4c3624', after=lambda *a: (seventeen(*a), wax_tears(*a)) and None, ao=.2), planks('8a6540', '64472a', 9, 'z'), None, [('runner', 61.25, -35.6, 62.75, -31.1, ('3e4a76', '12162a', 'c9a052', 'ecdcb4', '8c3036'))]),
    'bed_c': ((56, -36, 59, -31, 75, 4), Look(lime('e4f0f4', 'cfe2ea'), lime('8fbacb', '7ba8bc'), 15, paper(FROST, {'x': '7fb4cc'}, 'f4fafa', 11, 9, False), 9, rail='5c8ca4', skirt='3c5c6c', cornice='ffffff', casing='c8d8dc'), planks('c8c2b2', 'a8a08c', 9, 'x'), None, [('crochet', 57.6, -34.6, 59.5, -32.7, ('f4fafa', 'bcd8e4', '5c8ca4', '8fbacb', 'ffffff'))]),
    'bed_d': ((65, -36, 68, -31, 75, 4), Look(lime('d99e55', 'c58842'), lime('6c4226', '56331c'), 17, paper(SHOE, {'x': '4c4a4c', 'o': 'd8d8d8'}, 'ecc888', 12, 9, False), 9, rail='402614', skirt='2c1a0e', cornice='ecc888', casing='402614', after=straw_dust), planks('a47c48', '7a5830', 12, 'z'), None, [('hide', 65.1, -34.4, 67.0, -31.6, ('f2ead8', '3a2a20', 'ffffff', 'ffffff', 'ffffff'))]),
    'bed_e': ((64, -46, 68, -42, 75, 4), Look(lime('9cc8b8', '86b5a5'), lime('2f6a6c', '255658'), 16, paper(FISH, {'x': '2f6a6c', 'o': 'f4f4ea'}, 'dcebe0', 15, 8, False), 8, rail='f0ead8', skirt='163c3e', cornice='f0ead8', casing='5c4128'), planks('9c8058', '745c3c', 10, 'x'), None, [('kilim', 64.6, -45.4, 66.8, -42.6, ('2f6a6c', '163c3e', 'e8d9a8', 'c8643c', 'f0ead8'))]),
    'bed_f': ((64, -51, 68, -48, 75, 4), Look(paper(['..x..', '.xxx.', 'xxxxx', '.xxx.', '.x.x.'], {'x': 'f6e4c0'}, 'd09a94', 17, 17), lime('8a4a50', '743c42'), 16, None, rail='5e2c32', skirt='3c1a1e', cornice='f6e4c0', casing='5c4128'), planks('a5804f', '7c5c36', 9, 'x'), None, [('kilim', 65.0, -50.4, 67.0, -48.5, ('8a4a50', '3c1a1e', 'e8d9a8', '4a6a4a', 'f0e4cc'))]),
    'her_bed': ((64, -57, 68, -53, 75, 4), Look(paper(DAMASK, {'x': '3a2c4a', 'y': '54406a'}, '4a3a5c', 14, 18), panels('2c2434', '1a1520', '4a3e58', 16), 20, paper(BELLS, {'x': '9a8ab0', 'y': '9a8ab0', 'z': '6a7a5a'}, '2c2434', 9, 9, False), 9, rail='a89058', skirt='120e18', cornice='a89058', casing='241a22', ao=.2), planks('6c4c34', '4a3220', 9, 'x'), None, [('persian', 64.8, -55.3, 67.4, -53.3, ('4a3a5c', '120e18', 'a89058', 'e0d4c0', '7a3046'))]),
    'clocks': ((71, -36, 77, -31, 70, 4), Look(stripes('d8a848', 'c8943a', 'a87424', 14, 7), panels('4a3020', '2c1a10', '704c34', 16), 20, paper(XII, {'x': '3a2010'}, 'f0dca4', 13, 9, False), 9, rail='b98a34', skirt='20120a', cornice='f4e8c4', casing='3a2416', bead='b98a34', ao=.18), rosette(['yy....bb', 'y..yy..b', '..y..y..', '.y.bb.y.', '.y.bb.y.', '..y..y..', 'b..yy..y', 'bb....yy'], {'y': 'b9782c', 'b': '5a3a24'}, 'ead6a4', 16), (strip(['b', '.', 'b', 'b.b.', '.b.b', 'b'], {'b': '5a3a24'}, 'dcc48c'), 10, '5a3a24'), [('persian', 72.7, -35.2, 76.3, -32.1, ('6a3420', '20120a', 'd8a848', 'f0dca4', '2f5a5c'))]),
    'clock_bed': ((71, -43, 77, -39, 70, 4), Look(stripes('dfe0c4', 'cfd2b0', 'a4ac80', 12, 6), panels('5c4630', '3a2a1c', '80664a', 16), 18, paper(XII, {'x': '7a8458'}, 'ecead2', 13, 8, False), 8, rail='7a8458', skirt='241a10', cornice='f4f0dc', casing='3a2416'), planks('8c6640', '644628', 9, 'z'), None, [('kilim', 72.9, -42.0, 75.4, -39.4, ('5a7a4c', '2c3c24', 'e4d8ac', 'c08a34', 'f0e8cc'))]),
    'clock_kitchen': ((71, -53, 74, -49, 70, 3), Look(lime('eef0ec', 'dde2de'), tilework(['b..bb..b', '..b..b..', '.b....b.', 'b..bb..b', 'b..bb..b', '.b....b.', '..b..b..', 'b..bb..b'], {'b': '2f6fb0'}, 'f4f6f4'), 24, None, rail='2f6fb0', skirt='24405c', cornice=None, casing='3a2416', after=kitchen_soot(.3, 'n')), check('f0efe6', '6c9cc0', 16), None, []),
    'felt': ((80, -36, 86, -31, 70, 4), Look(paper(['.r...', 'rwr..', '.r...', '.g...'], {'r': 'e0909c', 'w': 'f4d060', 'g': '9ab890'}, 'faf5ea', 16, 15), panels('eec4c6', 'd09a9e', 'fbe6e4', 16), 18, paper(FELT, {'r': 'c83a40', 'y': 'e8b020', 'b': '4a90c8', 'p': '8a4aa0', 'w': 'fff6d8', 'g': '5a8a4a'}, 'fffaf0', 24, 9, False), 9, rail='c86a78', skirt='a85a66', cornice='ffffff', casing='f0e8e0', ao=.14), rosette(['p......p', '.p....p.', '..pppp..', '..p..p..', '..p..p..', '..pppp..', '.p....p.', 'p......p'], {'p': 'd88a92'}, 'f4ead8', 16), (strip(['p', '.', 'p.p.', '.p.p', '.', 'p'], {'p': 'c86a78'}, 'f0e2d0'), 10, 'c86a78'), [('crochet', 82.1, -32.9, 84.4, -30.9, ('fff6ea', 'eec4c6', 'c86a78', 'e8b020', 'ffffff'))]),
    'felt_bed': ((80, -43, 86, -39, 70, 4), Look(stripes('fbeeea', 'f4dcd8', 'e4b4b4', 12, 6), lime('d8949c', 'c88088'), 16, paper(SPRIG, {'x': 'c86a78', 'y': 'e8b020', 'z': '7aa070'}, 'fffaf4', 10, 8, False), 8, rail='b05c68', skirt='7c3c46', cornice='ffffff', casing='f0e8e0', ao=.15), planks('d2b48a', 'b0906a', 9, 'x'), None, [('persian', 81.9, -41.9, 84.9, -39.9, ('d8949c', '7c3c46', 'fbeeea', 'fff6ea', '7aa070'))]),
    'dyes': ((83, -53, 86, -49, 70, 3), Look(lime('f2eee4', 'e2dccc'), None, 0, None, rail=None, skirt='6a4a3c', cornice=None, casing='8a6844', after=dye_walls), bricks('b0623e', '8a482c', 'cbb294', 12, 6), None, []),
    'telegraph': ((89, -36, 94, -31, 70, 4), Look(lime('e4e2cc', 'd2d0b6'), panels('49644e', '31463a', '6c8a70', 16), 20, paper(MORSE, {'x': '31463a'}, 'e4e2cc', 64, 6, False), 8, rail='2a3c30', skirt='18241c', cornice='f0eeda', casing='3a2a1c', after=rain_stain), planks('a88454', '7e6038', 9, 'x'), None, []),
    'war': ((89, -43, 94, -39, 70, 4), Look(lime('d2c4a6', 'bdad8c', 1.3), lime('7a2c2a', '642220'), 17, None, rail='3c1614', skirt='240e0c', cornice='e4d8bc', casing='3a2a1c', age=.35), planks('8a6540', '64472a', 10, 'z'), None, [('persian', 89.9, -42.1, 93.1, -39.9, ('4a5a3a', '1c2216', 'c9a052', 'ecdcb4', '7a2c2a'))]),
    'colonel': ((89, -53, 91, -49, 70, 3), Look(lime('e6ddc4', 'd2c6a8', 1.2), lime('5f6f62', '4e5c51'), 15, None, rail='3c463e', skirt='262c28', cornice=None, casing='3a2a1c', age=.3), planks('8c7450', '665236', 9, 'z'), None, [('kilim', 89.2, -50.9, 90.8, -48.9, ('4e5c51', '262c28', 'e0d4ac', '8c3036', 'efe6cc'))]),
    'bread': ((97, -34, 101, -31, 69, 4), Look(lime('f3dca0', 'e4c882'), check('c84a38', 'f6ecd4', 8, 'b8a890'), 20, paper(WHEAT, {'x': 'a8742a'}, 'fdf4da', 9, 9, False), 9, rail='7c2c20', skirt='4c1c14', cornice='fdf4da', casing='8a4a30'), check('d8b88a', 'a8583c', 32), None, []),
    'bakehouse': ((97, -43, 101, -36, 69, 4), Look(lime('efe6d2', 'd8ccb2', 1.3), lime('b07a54', '94623f'), 14, None, rail=None, skirt='5c3a26', cornice=None, casing='5c4128', after=bake_walls), bricks('a5603e', '80472c', 'cdb898', 16, 16), None, []),
    'bakers': ((97, -53, 100, -49, 69, 3), Look(lime('f6dc94', 'eccb78'), lime('8a5a3c', '70462c'), 16, None, rail='4c2e1c', skirt='2e1a10', cornice=None, casing='4c2e1c', after=star_night), planks('9c7a4c', '745832', 10, 'x'), None, [('kilim', 97.3, -51.4, 99.2, -49.6, ('28345e', '141a34', 'f2b93a', 'e8dcb8', 'f6dc94'))]),
    'hut': ((30, -61, 34, -57, 69, 3), Look(lime('a98058', '8a6540', 1.6), None, 0, None, rail=None, skirt='5c4128', cornice=None, casing='5c4128', age=.4, ao=.3, after=night_marks), cement('94704a', '785836'), None, [('kilim', 31.1, -60.0, 33.9, -57.3, ('8a3228', '2c1a14', 'e0c890', 'c08a34', 'f0e4cc'))]),
}
WEAR = {'carpenter': carpenter_floor}


def paint(w):
    """Papers, floors and rugs of all rooms; called when the furniture stands."""
    K.reset()
    for n, ((x0, z0, x1, z1, y, h), look, floor, border, rugs) in R.items():
        K.skins(w, 'ax_' + n, x0, z0, x1, z1, look, y, h, thick=TH)
        if floor: K.floor(w, 'ax_' + n, x0, z0, x1, z1, floor, *(border or (None, 12, None)), y=y, wear=WEAR.get(n))
        for i, (kind, a, b, c, d, cols) in enumerate(rugs): K.rug(w, f'ax_{n}{i}', a, b, c, d, kind, cols, y)
    K.paint_all(w)
