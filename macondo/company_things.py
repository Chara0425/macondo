"""Second box of props for the banana company's town: lamps, pictures, kitchens, the engineer's landscape, the workers' belongings, street life.
Importing this module adds them to props_company (same put(), same build()).  Every front looks south, painter: props_b.M."""
import math

import numpy as np

from . import es, models, props_company as pc
from .props_b import (M, Mat, RAMP, flat, tone, canvas, rgba, line, disc, latin, write, paste, sprite, digits, noise, _paint, _plate, _smooth, _fur, _feather, _metal, _wood, _cloth, _glaze, _flatcloth, _leather, _glass,
                      BRASS, BRASSP, STEEL, IRON, IRONP, SILVER, COPPER, RUST, WALNUT, MAHOGANY, OAK, PINE, EBONY, LEATHER, BLEATHER, WHITE, LINEN, RED, BLACK, IVORY, PAPER, ENAMEL, WICKER, STRAW, PAINTW, PAINTG, PAINTR)

GILT = Mat('gold', _plate, .8, -.6)
CHROME = Mat('steel', _metal, .7, .8)


def g(c, a=255): return flat(c, a)


# ================================================================== lamps: hang from their highest point
def lamp_silk():
    """Hanging lamp with a fringed silk shade, salmon outside, lit inside."""
    m = M('lamp_silk'); S = Mat('coral', lambda c: 4.2 + .9 * np.sin(c.iu * .8) + .5 * noise(c.X / 3, c.Y / 3, c.Z / 3), .5); m.box((-.3, 9, -.3), (.3, 15, .3), BRASS, grain='y'); m.cyl((0, 0), 1.6, 8.4, 9.4, BRASS)
    for r, a, b in ((3.4, 7.2, 8.6), (5.6, 5.4, 7.3), (7.4, 3.2, 5.5)): m.cyl((0, 0), r, a, b, S, n=16, light=7)
    f = canvas(12, 5); f[:, ::2] = rgba('f6d28a'); f[:, 1::2, :3] = rgba('d9a25c')[:3]; f[3:, 1::3, 3] = 0; m.cyl((0, 0), 7.5, 1.4, 3.3, Mat('coral', _smooth, 0), n=16, cap=False, paint={k: f for k in ('north', 'south', 'east', 'west')}, light=6); m.cyl((0, 0), 6.6, 2.6, 3.1, g('fff0c4'), n=16, light=14); return m.done(.9)


def lamp_opal():
    """Bowl of opal glass on three brass chains, for the better rooms."""
    m = M('lamp_opal'); O = Mat('linen', lambda c: 5.2 + .5 * noise(c.X / 4, c.Y / 4, c.Z / 4), .2); m.cyl((0, 0), 2.6, 14.4, 15.6, BRASS)
    for q in range(3): i = m.n(); m.rod((0, 6.6, 7), 'x', -45, 10, .5, BRASS); m.turn(i, 'y', (0, 90, 180)[q])
    m.box((-.3, 6, -.3), (.3, 14.6, .3), BRASS, grain='y')
    for r, a, b in ((8, 5.4, 6.4), (7.2, 4, 5.5), (5.4, 2.6, 4.1), (3, 1.6, 2.7)): m.cyl((0, 0), r, a, b, O, n=16, light=15)
    m.cyl((0, 0), 8.3, 6.2, 6.8, BRASS, n=16, cap=False); m.cyl((0, 0), 1, .6, 1.8, BRASS); return m.done(.95)


def lamp_tiffany():
    """Leaded glass shade: banana leaves on amber."""
    m = M('lamp_tiffany'); yy, xx = np.mgrid[0:10, 0:12]; m.box((-.3, 9, -.3), (.3, 15, .3), BRASS, grain='y'); m.cyl((0, 0), 2, 8.6, 9.6, BRASS)
    for j, (r, a, b) in enumerate(((4, 7.4, 8.8), (6, 5.6, 7.5), (7.8, 3.4, 5.7), (8.4, 1.8, 3.5))):
        i = canvas(12, 10, ('f0b04a', 'e79a35', '5f9a4a', 'e2702f')[j], 255); i[(xx + yy * (1 if j % 2 else -1)) % 6 < 2] = rgba(('ffd98a', 'f5c25c', '8fc25c', 'f0a050')[j]); i[(xx % 6 == 0) | (yy == 0)] = rgba('3a2a1c')
        if j == 2: i[(np.abs(xx % 12 - 6) + np.abs(yy - 5)) < 3] = rgba('f6d860')
        m.cyl((0, 0), r, a, b, Mat('orange', _smooth, 0), n=16, cap=False, paint={k: i for k in ('north', 'south', 'east', 'west')}, light=9)
    m.cyl((0, 0), 7.4, 2.2, 2.8, g('fff0c4'), n=16, light=14); return m.done(.95)


# ================================================================== pictures: back at z = 0
def _pic(name, w, h, i, mat=WALNUT, mount=None, scale=1.):
    """Framed picture of w x h pixels (painting at 2 texels a pixel)."""
    m = M(name); e = 1.4; m.box((-w / 2 - e, -h / 2 - e, 0), (w / 2 + e, h / 2 + e, 1.2), mat, grain='x'); m.box((-w / 2 - .5, -h / 2 - .5, 1.2), (w / 2 + .5, h / 2 + .5, 1.3), GILT if mat is not GILT else WALNUT); m.box((-w / 2, -h / 2, 1.3), (w / 2, h / 2, 1.36), None, faces='south', paint={'south': i}); return m.done(scale)


def _x2(i): return i.repeat(2, 0).repeat(2, 1)


def _land(w, h, top, low, hor, sea=None):
    yy, xx = np.mgrid[0:h, 0:w]; t = np.clip(yy / (h * hor), 0, 1)[..., None]; i = np.full((h, w, 4), 255.); i[..., :3] = rgba(top)[:3] * (1 - t) + rgba(low)[:3] * t; n = noise(xx / 9, yy / 3, 5)
    i[(n > .35) & (yy < h * hor)] = np.append(rgba('fbf3e4')[:3], 255)
    if sea: k = yy >= h * hor; i[k, :3] = rgba(sea)[:3] + (noise(xx / 7, yy / 1.2, 2) * 16)[k][:, None]
    return np.clip(i, 0, 255).astype(np.uint8)


def pic_ship():
    """The steamer that brings the ham and takes the bananas."""
    w, h = 56, 36; i = _land(w, h, 'a9c4cf', 'f2ddb6', .62, '3f7480'); i[19:25, 8:46] = rgba('f4efe2'); i[25:27, 10:44] = rgba('b23c30'); i[14:19, 16:36] = rgba('fffaf0'); i[15:17, 17:35:3] = rgba('4b5a66'); i[6:14, 21:25] = rgba('d9a62e'); i[6:8, 21:25] = rgba('22262c'); i[6:14, 29:33] = rgba('d9a62e'); i[6:8, 29:33] = rgba('22262c')
    for k in range(9): disc(i, 20 - k * 1.8, 5 - k * .3, 2 + k * .25, 1.4 + k * .1, '7b7f86')
    line(i, 12, 19, 12, 6, '4a3420'); line(i, 41, 19, 41, 6, '4a3420'); return _pic('pic_ship', 28, 18, i, GILT)


def pic_alps():
    """Snow: something one of them has seen and nobody here believes in."""
    w, h = 40, 28; i = _land(w, h, '7f9fc0', 'e6e4e6', .7); yy, xx = np.mgrid[0:h, 0:w]
    for cx, t, s, c in ((13, 8, 1.1, '6d7f98'), (27, 5, 1.2, '5c6d88'), (36, 11, .9, '7a8aa0')): k = (yy - t) > np.abs(xx - cx) * s + noise(xx / 2., yy / 2., cx) * 1.4; i[k & (yy < 22)] = rgba(c); i[k & (yy < 22) & (yy - t < np.abs(xx - cx) * s + 6 + 2 * np.sin(xx))] = rgba('f8fafc')
    i[21:] = rgba('4f6f52'); i[25:] = rgba('3d5844'); i[19:23, 8:14] = rgba('7a4a2c'); i[18, 7:15] = rgba('d9dde2'); return _pic('pic_alps', 20, 14, i)


def pic_dog():
    """Portrait of a German shepherd, in oils, with more character than its owner."""
    w, h = 26, 32; i = canvas(w, h, '3d3326', 255); yy, xx = np.mgrid[0:h, 0:w]; i[..., :3] = np.clip(i[..., :3] + noise(xx / 5, yy / 5, 3)[..., None] * 12, 0, 255); disc(i, 13, 30, 11, 9, '6e4a2a'); disc(i, 13, 29, 6, 8, 'b98a52'); disc(i, 13, 15, 7, 8, '7d5530'); i[4:12, 6:10] = rgba('4a2f1c'); i[4:12, 16:20] = rgba('4a2f1c'); i[4:6, 6] = i[4:6, 19] = rgba('3d3326')
    disc(i, 13, 19, 4, 5, 'c79a60'); disc(i, 13, 17.6, 2, 1.6, '1a1210'); i[12:14, 9:11] = i[12:14, 15:17] = rgba('1a1210'); i[12, 10] = i[12, 16] = rgba('f8efdc'); i[22, 11:16] = rgba('3a241a'); i[25:27, 8:18] = rgba('9c2f2a'); i[26, 12:14] = rgba('ecc765'); return _pic('pic_dog', 13, 16, i, GILT)


def pic_lady():
    """Oval portrait of a wife who stayed in Alabama."""
    w, h = 26, 34; i = canvas(w, h, '4a3a2c', 255); disc(i, 13, 17, 12, 16, 'c9a24a'); disc(i, 13, 17, 11, 15, 'a9b7a0'); disc(i, 13, 32, 9, 9, 'e9dfd0'); disc(i, 13, 14, 5, 6.4, 'edc9a8'); disc(i, 13, 9.4, 6.4, 4.4, '6b4022'); i[9:17, 7:9] = i[9:17, 18:20] = rgba('6b4022'); i[14, 10:12] = i[14, 15:17] = rgba('2f3f4a'); i[18, 12:15] = rgba('b4566a'); i[20:23, 11:16] = rgba('edc9a8'); i[24, 10:17] = rgba('f8f4ea'); return _pic('pic_lady', 13, 17, i)


def pic_fruit():
    """Still life: everything the company grows, that is, one thing."""
    w, h = 40, 28; i = canvas(w, h, '4d3b33', 255); yy, xx = np.mgrid[0:h, 0:w]; i[19:] = rgba('8a5a34'); i[19] = rgba('b07a48'); disc(i, 20, 19.5, 13, 3, 'e6e0d0'); disc(i, 20, 19, 11, 2.2, '5f86a8')
    for k in range(7): a = 11 + k * 2.6; [disc(i, a + t * .7, 17 - 9 * math.sin(math.pi * (t + 1) / 9), 1.4, 1.4, 'e9c23c' if k % 2 else 'f5d95c') for t in range(8)]
    i[8:10, 18:23] = rgba('5b4a24'); return _pic('pic_fruit', 20, 14, i, GILT)


def pic_train():
    """The yellow train, painted by a clerk who had Sundays."""
    w, h = 44, 26; i = _land(w, h, 'e6b97a', 'f7e3b0', .7); i[18:] = rgba('6f8a4a'); i[21:23] = rgba('5a4632'); i[23:] = rgba('86a058')
    for k in range(4): a = 3 + k * 8; i[14:20, a:a + 7] = rgba('e2b13a'); i[13, a:a + 7] = rgba('8f4a2a'); i[15:17, a + 1:a + 6:2] = rgba('4a5a5c'); disc(i, a + 1.5, 20.6, 1.2, 1.2, '2a2420'); disc(i, a + 5.5, 20.6, 1.2, 1.2, '2a2420')
    i[14:20, 35:42] = rgba('2f3a38'); i[11:14, 35:38] = rgba('2f3a38'); i[10:14, 40:41] = rgba('2f3a38'); [disc(i, 39 - q * 2.4, 8 - q * .7, 1.6 + q * .4, 1.2 + q * .2, 'eee6d6') for q in range(8)]; disc(i, 36.5, 20.6, 1.6, 1.6, '9c2f2a'); disc(i, 40.6, 20.6, 1.6, 1.6, '9c2f2a'); return _pic('pic_train', 22, 13, i)


def pic_palms():
    """Watercolour: three palms and a wash of evening."""
    w, h = 26, 36; i = _land(w, h, '8fb0c4', 'f3c9a4', .78, '8fb3a0')
    for x, t in ((8, 10), (17, 6), (21, 15)): line(i, x, 29, x + 1, t, '5a4632'); [line(i, x + 1, t, x + 1 + a, t + b, '3d5f44') for a, b in ((-5, 3), (5, 3), (-4, -1), (4, -1), (-2, 5), (3, 5), (0, -3))]
    i[29:, 3:24] = rgba('7f8a5a'); i[0:2] = i[-2:] = rgba('f8f2e2'); i[:, :2] = i[:, -2:] = rgba('f8f2e2'); return _pic('pic_palms', 13, 18, i, PINE)


es.picture('pic_sampler', '家，甜蜜的公司')


def pic_sampler():
    """Cross-stitch sampler: home, sweet company."""
    w, h = 48, 36; i = canvas(w, h, 'f1e8d2', 255); i[(np.add.outer(np.arange(h), np.arange(w)) % 2 == 0)] = rgba('ebe0c6');
    for x in range(2, w - 2, 4): i[2:4, x:x + 2] = i[-4:-2, x:x + 2] = rgba(('b4566a', '5f8a57')[(x // 4) % 2])
    for y in range(2, h - 2, 4): i[y:y + 2, 2:4] = i[y:y + 2, -4:-2] = rgba(('b4566a', '5f8a57')[(y // 4) % 2])
    i[16:25, 18:30] = rgba('b4566a'); i[18:25, 20:28] = rgba('f7efdc'); i[21:25, 23:25] = rgba('5a3a22'); [i.__setitem__((slice(15 - k, 16 - k), slice(17 + k * 1, 31 - k * 1)), rgba('7a3a2c')) for k in range(5)]; i = _x2(i); latin(i, None, 18, 'HOGAR, DULCE', '2f5f86', 'game', 1); latin(i, None, 63, 'COMPAÑÍA', '2f5f86', 'game', 1); return _pic('pic_sampler', 24, 18, i, OAK)


es.picture('pic_cert', '头等奖')


def pic_cert():
    """Certificate with a red seal: first prize of the fair, to a banana."""
    w, h = 44, 32; i = canvas(w, h, 'f4ecd6', 255); i[2] = i[-3] = rgba('8f7a3a'); i[:, 2] = i[:, -3] = rgba('8f7a3a'); [i.__setitem__((y, slice(7, 37)), rgba('8a7d66')) for y in (17, 20, 23)]; i[20, 26:] = rgba('f4ecd6'); disc(i, 34, 25, 4, 4, 'a82429'); disc(i, 34, 25, 2.4, 2.4, 'c93c33'); [disc(i, 12 + t, 27 - 2 * math.sin(math.pi * t / 9), 1, 1, 'd9a62e') for t in range(9)]; i = _x2(i); latin(i, None, 18, 'Primer', '5a2420', 'OLDENGL.TTF', 14); latin(i, None, 31, 'Premio', '5a2420', 'OLDENGL.TTF', 14); return _pic('pic_cert', 22, 16, i, EBONY)


def pic_moon():
    """Phases of the moon with the harvest dates written in; the last column is crossed out."""
    w, h = 48, 30; i = canvas(w, h, '1f2f4c', 255)
    for r in range(3):
        for q in range(6): x, y = 6 + q * 7, 6 + r * 9; disc(i, x, y, 2.8, 2.8, 'f0e6c4'); disc(i, x + (q - 2.5) * 1.3, y, 2.8, 2.8, '1f2f4c') if q != 5 else None; i[y + 4, x - 2:x + 2] = rgba('9fb0c6')
    line(i, 38, 2, 45, 27, 'c93c33'); line(i, 45, 2, 38, 27, 'c93c33'); return _pic('pic_moon', 24, 15, i, EBONY)


def pic_fishes():
    """Chart of the fishes of a river that used to be somewhere else."""
    w, h = 44, 34; i = canvas(w, h, 'efe6cc', 255); C = ('5f86a8', 'b98a52', '7f9a5c', 'c9744a', '8a6a8a', '4f8f8f')
    for k in range(6): x, y = 11 + (k % 2) * 21, 6 + (k // 2) * 10; disc(i, x, y, 6.4, 2.6, C[k]); [line(i, x + 6, y, x + 9, y + a, C[k], 1) for a in (-2, 0, 2)]; i[int(y) - 1, int(x) - 4] = rgba('1a1210'); i[int(y) + 4, int(x) - 5:int(x) + 5] = rgba('9a8d70')
    return _pic('pic_fishes', 22, 17, i, PINE)


def pic_engine():
    """Engraving of a beam engine, for people who find people tiring."""
    w, h = 40, 30; i = canvas(w, h, 'f1ead6', 255); K = '4a4034'
    for x in (6, 34): line(i, x, 26, x, 10, K)
    line(i, 4, 9, 36, 12, K, 2); line(i, 20, 26, 20, 11, K, 2); line(i, 12, 26, 20, 12, K); line(i, 28, 26, 20, 12, K); disc(i, 33, 20, 5, 5, K); disc(i, 33, 20, 4, 4, 'f1ead6'); line(i, 28, 20, 38, 20, K); line(i, 33, 15, 33, 25, K); i[18:26, 4:10] = rgba('8a7d66'); i[26, 2:38] = rgba(K); return _pic('pic_engine', 20, 15, i, EBONY)


def pic_map_us():
    """Map of the country they come from. Somebody has drawn the shipping line in red."""
    w, h = 52, 34; i = canvas(w, h, 'b9cdd0', 255); yy, xx = np.mgrid[0:h, 0:w]; k = (yy > 5 + 1.5 * np.sin(xx / 6)) & (yy < 22 + 2 * np.sin(xx / 4) - (xx < 14) * 2) & (xx > 5) & (xx < 45 - (yy > 13) * (yy - 13) * .7); k |= (np.abs(xx - 37) < 2.2) & (yy >= 20) & (yy < 28)
    i[k] = rgba('e8d9a8'); i[k & (xx % 8 == 5)] = rgba('c4a878'); i[k & (yy % 7 == 2)] = rgba('c4a878'); i[k & ~np.roll(k, 1, 0) | k & ~np.roll(k, -1, 0) | k & ~np.roll(k, 1, 1)] = rgba('8a6a44'); line(i, 28, 22, 40, 32, 'b23c30'); disc(i, 28, 22, 1.4, 1.4, 'b23c30'); return _pic('pic_map_us', 26, 17, i, OAK)


def pic_ball():
    """The company's baseball nine; the tenth is the umpire's dog."""
    w, h = 48, 28; i = canvas(w, h, 'd9c8a2', 255); i[18:] = rgba('9a8a62')
    for k in range(9): x = 4 + k * 5; y = 10 if k % 2 else 13; disc(i, x, y, 1.6, 1.8, 'c79a72'); i[y - 3:y - 1, x - 2:x + 2] = rgba('5a4632'); i[y + 2:y + 9, x - 2:x + 2] = rgba('efe8d6'); i[y + 9:y + 11, x - 2:x + 2] = rgba('5a4632')
    i[22:25, 38:43] = rgba('4a3a2a'); return _pic('pic_ball', 24, 14, i, WALNUT)


def pic_boat():
    """A small oil of the canal boat, badly varnished."""
    w, h = 30, 22; i = _land(w, h, '9ab0a0', 'e6d3a0', .58, '5a7f7a'); i[13:16, 6:24] = rgba('5a3420'); i[11:13, 9:19] = rgba('d9c49a'); line(i, 14, 11, 14, 3, '4a3420'); disc(i, 17, 8, 3, 4, 'f0e6d0'); return _pic('pic_boat', 15, 11, i, GILT)


# ================================================================== kitchens
def _stove(name, body, trim=CHROME):
    """Enamelled range on curled legs: four rings, two ovens, shelf above."""
    m = M(name); E = Mat(body, _glaze, .8, .2 if body in ('enamel', 'linen') else 0)
    for x in (-12, 11):
        for z in (-6, 5): m.box((x, 0, z), (x + 1.4, 4, z + 1.4), trim, grain='y')
    m.box((-14, 4, -7), (14, 15, 7), E, grain='x').box((-14.6, 15, -7.6), (14.6, 16, 7.8), IRONP).box((-14, 16, -7.4), (14, 27, -6), E, grain='x').box((-15, 26, -7.6), (15, 27.2, -2.4), E, grain='x').box((-15, 27.2, -2.8), (15, 28, -2.4), trim, grain='x')
    for x in (-7, 7): m.box((x - 5.8, 5.4, 7), (x + 5.8, 13.6, 7.8), E, grain='x', edge=1.2).box((x - 4, 12.4, 7.8), (x + 4, 13, 9), trim, grain='x').box((x - 3, 7, 7.8), (x + 3, 10.6, 7.9), g('ffb45a') if x > 0 else IRON, light=9 if x > 0 else 0)
    for x in (-8, 0, 8): [m.cyl((x, z), 2.4, 16, 16.5, IRON) for z in (-3, 3.4)]
    for q in range(5): m.cyl((-8 + q * 4, 14.4), .7, 7.8, 9, trim, axis='z')
    m.cyl((-8, 3.4), 2.9, 16.5, 20, COPPER); m.box((-14, 18.4, 3), (-10.6, 19, 3.8), COPPER, grain='x'); m.cyl((8, -3), 2.6, 16.5, 20.6, ENAMEL); m.cyl((8, -3), 1, 20.6, 21.6, BLACK); m.box((9.6, 18, -3.4), (13, 18.8, -2.6), ENAMEL, grain='x')
    m.cyl((0, 3.4), 2.6, 16.5, 17.4, g('7fb4ff', 120), light=12, cap=False); m.cyl((10, -6.4), 1.6, 28, 48, trim if body != 'black' else IRON); [m.box((-9 + q * 5, 27.2, -6.6), (-6 + q * 5, 30, -4), Mat(('red', 'yellow', 'linen')[q], _glaze, .7)) for q in range(3)]; return m.done(1.)


def stove_white(): return _stove('stove_white', 'enamel')
def stove_green(): return _stove('stove_green', 'green')
def stove_black(): return _stove('stove_black', 'black', BRASS)
def stove_blue(): return _stove('stove_blue', 'sky')


def _sink(name, dishes=0, front='enamel'):
    """Porcelain sink with a draining board on a painted cupboard, brass taps, tiled splashback; 2 m of kitchen in one piece. dishes: how long nobody has washed up."""
    m = M(name); W = Mat(front, _paint, .7, .2); m.box((-15.6, 1, -7.4), (15.6, 12, 6.4), W, grain='x').box((-15, 0, -7), (15, 1, 5.4), IRON); [m.box((x - 4.4, 2, 6.4), (x + 4.4, 11, 7), W, grain='y', edge=1.2) for x in (-10.4, 0, 10.4)]; [m.box((x - .6, 9, 7), (x + .6, 10, 7.8), BRASS) for x in (-7, 3, 7)]
    m.box((-16, 12, -8), (16, 14.4, 7.6), ENAMEL).box((-13, 14.4, -5), (-1, 14.5, 5.6), Mat('steel', _smooth, 0, -1.2)).box((-13.6, 14.4, -5.6), (-.4, 15.2, -5), ENAMEL).box((-13.6, 14.4, 5.6), (-.4, 15.2, 6.2), ENAMEL).box((-13.6, 14.4, -5), (-13, 15.2, 5.6), ENAMEL).box((-1, 14.4, -5), (-.4, 15.2, 5.6), ENAMEL)
    for q in range(5): m.box((2, 14.4, -4.6 + q * 2.2), (15, 14.8, -4 + q * 2.2), ENAMEL, grain='x')
    for x in (-9, -5): m.box((x - .5, 14.4, -7.4), (x + .5, 18, -6.4), BRASS, grain='y'); m.box((x - 1.3, 18, -7.6), (x + 1.3, 18.7, -6.2), BRASS)
    m.box((-7.6, 17, -7.2), (-6.4, 21, -6.2), BRASS, grain='y').box((-7.5, 20.2, -7), (-6.5, 21, -1.6), BRASS, grain='z').box((-7.4, 18.6, -2.4), (-6.6, 20.4, -1.6), BRASS)
    if not dishes:
        for q in range(4): m.cyl((0, 0), 3, -.3, .3, ENAMEL, axis='x', n=16); m.shift(m.n() - 8, 4 + q * 1.8, 17.8, 1)
        m.cyl((13, -4), 1.4, 14.8, 18, g('c9e2ef', 130)); m.box((8, 14.8, 2.4), (13, 15.8, 5.4), Mat('yellow', _cloth, .5))
    else:
        r = np.random.default_rng(dishes); y = {(-9.4, 1.6): 14.6, (-4, -.6): 14.6, (5, -1): 14.8, (10.4, 1.6): 14.8}
        for q in range(dishes): k = list(y)[q % 4]; h = r.choice((.6, .6, 1.8, 2.6)); R = 3.2 if h < 1 else 2.4; m.cyl((k[0] + r.uniform(-.7, .7), k[1] + r.uniform(-.7, .7)), R, y[k], y[k] + h, Mat(('enamel', 'linen', 'sky', 'enamel', 'copper')[q % 5], _glaze, .8)); y[k] += h
    return m.done(1.)


def sink_white(): return _sink('sink_white')
def sink_green(): return _sink('sink_green', 0, 'green')
def sink_dishes(): return _sink('sink_dishes', 26, 'sage')


def hoosier():
    """Kitchen cabinet of 1915: flour bin with a sifter, roll front, spice jars, bread board pulled out."""
    m = M('hoosier'); W = Mat('linen', _paint, .8, .3); T = Mat('sage', _paint, .8, .4)
    m.box((-14, 1, -7), (14, 13, 6), W, grain='x').box((-14.6, 13, -7.4), (14.6, 14.4, 8), ENAMEL, grain='x').box((-14, 14.4, -7), (-12.6, 36, 0), W, grain='y').box((12.6, 14.4, -7), (14, 36, 0), W, grain='y').box((-14, 14.4, -7), (14, 36, -6), T, grain='x').box((-14.8, 36, -7.4), (14.8, 37.4, 1), W, grain='x').box((-12.6, 24, -6), (12.6, 25, -.4), W, grain='x')
    for x in (-13, 12): [m.box((x, 0, z), (x + 1, 1, z + 1), IRON) for z in (-6, 4)]
    for q in range(3): m.box((-13, 2 + q * 3.7, 6), (-1, 5.2 + q * 3.7, 6.7), W, grain='x', edge=1.3).box((-8, 3.2 + q * 3.7, 6.7), (-6, 4, 7.4), BRASS) if q == 0 else m.box((-13, 2 + q * 3.7, 6), (-1, 5.2 + q * 3.7, 6.7), W, grain='x', edge=1.3).box((-8, 3.4 + q * 3.7, 6.7), (-6, 4.2 + q * 3.7, 7.4), BRASS)
    m.box((1, 2, 6), (13, 12.6, 6.7), W, grain='y', edge=1.3).box((1.8, 7, 6.7), (2.6, 9, 7.4), BRASS); m.cyl((-9, -3), 2.8, 16, 24, Mat('steel', _metal, .6, .4)); m.cyl((-9, -3), 1.6, 14.8, 16, STEEL)
    for q in range(5): m.cyl((-3 + q * 3.4, -3.4), 1.2, 25, 28.6, g('c9e2ef', 120)); m.cyl((-3 + q * 3.4, -3.4), 1, 25, 27.4, Mat(('rust', 'yellow', 'leaf', 'black', 'red')[q], _smooth, .3)); m.cyl((-3 + q * 3.4, -3.4), 1.3, 28.6, 29.2, BRASS)
    for x, c in ((-10, 'red'), (-5, 'enamel'), (0, 'blue')): m.cyl((x, -3), 2, 25 if x < -4 else 30, 30 if x < -4 else 30.2, Mat(c, _glaze, .8)) if x < -4 else None
    m.box((2, 14.4, -3), (10, 15.2, 5), PINE, grain='x').box((3.4, 15.2, -1), (8.4, 17.8, 3), Mat('leather', _smooth, .8, .8), grain='x').box((-3, 13.2, 6), (9, 13.8, 12), PINE, grain='z'); return m.done(1.)


def copper_pans():
    """Iron rail with six copper pans and two ladles; hang it on a wall. Back at z = 0."""
    m = M('copper_pans'); m.box((-15, 10, 0), (15, 11, 1), IRON, grain='x')
    for q, r in enumerate((3.4, 3, 2.6, 2.3, 2, 1.7)): x = -12 + q * 5.; m.box((x - .4, 5, .8), (x + .4, 10.4, 1.4), IRON, grain='y'); m.cyl((x, 5 - r), r, .5, 2.4, COPPER, axis='z', n=16)
    for x in (-9.4, 9): m.box((x - .3, 2, 1), (x + .3, 10.4, 1.5), STEEL, grain='y'); m.cyl((x, 1.6), 1, .8, 2, STEEL, axis='z')
    return m.done(1.)


def cream_pie():
    """Banana cream pie on a glass foot, one slice gone."""
    m = M('cream_pie'); m.cyl((0, 0), 2, 0, 1, g('d6eef0', 150)); m.cyl((0, 0), .8, 1, 5, g('d6eef0', 150)); m.cyl((0, 0), 7, 5, 5.8, g('d6eef0', 150), n=16); m.cyl((0, 0), 6, 5.8, 8, Mat('leather', _smooth, .6, 1.4), n=16); m.cyl((0, 0), 5.4, 8, 9.6, Mat('linen', _smooth, .5, 1), n=16)
    for q in range(8): a = q * math.pi / 4; m.cyl((3.6 * math.cos(a), 3.6 * math.sin(a)), .9, 9.6, 10.4, Mat('yellow', _smooth, .4, .8))
    m.cyl((0, 0), .8, 9.6, 11, RED); return m.done(.4)


def aspic():
    """Bananas in aspic: the recipe is the company's, the shudder is one's own."""
    m = M('aspic'); m.cyl((0, 0), 7, 0, 1, ENAMEL, n=16); [m.cyl((0, 0), r, a, b, g('e9b44a', 150), n=16) for r, a, b in ((5.4, 1, 4), (4.6, 4, 6.6), (3, 6.6, 8.4))]; [m.box((-3.4 + q * 1.8, 1.4, -1), (-2.2 + q * 1.8, 6, .4), Mat('yellow', _smooth, .4)) for q in range(4)]
    for q in range(6): a = q * math.pi / 3; m.box((6 * math.cos(a) - .8, 1, 6 * math.sin(a) - .8), (6 * math.cos(a) + .8, 1.8, 6 * math.sin(a) + .8), Mat('leaf', _smooth, .4))
    m.cyl((0, 0), .8, 8.4, 9.6, RED); return m.done(.4)


def wine_rack():
    """Rack of sherry for communion, or so the label says; two dozen bottles, five empty."""
    m = M('wine_rack');
    for y in (0, 6, 12, 18, 24): m.box((-13, y, -5), (13, y + 1, 5), OAK, grain='x')
    for x in (-13, 12): m.box((x, 0, -5), (x + 1, 25, 5), OAK, grain='y')
    for r in range(4):
        for q in range(6):
            if (r * 6 + q) % 5 == 3: continue
            x, y = -10 + q * 4, 3.6 + r * 6; m.cyl((x, y), 1.6, -4, 3, Mat('green' if (q + r) % 3 else 'red', _glaze, .6, -.6), axis='z'); m.cyl((x, y), .7, 3, 6, Mat('green' if (q + r) % 3 else 'red', _glaze, .6, -.4), axis='z'); m.cyl((x, y), .8, 5.4, 6.4, RED, axis='z')
    m.cyl((-6, 0), 2, 25, 26, SILVER); m.box((-6.4, 26, -.4), (-5.6, 29, .4), SILVER); m.cyl((-6, 0), 1.8, 29, 32, SILVER); return m.done(.9)


def camp_kitchen():
    """The topographer's kitchen, the same in every country: folding table, primus, mess tins, a map used as a table cloth."""
    m = M('camp_kitchen');
    for x in (-14, 13):
        for z in (-6, 5): m.box((x, 0, z), (x + 1, 13, z + 1), PINE, grain='y')
    m.box((-15.4, 13, -7.4), (15.4, 14, 7.4), PINE, grain='x'); i = canvas(56, 28, 'e9dfbe', 255); yy, xx = np.mgrid[0:28, 0:56]; n = noise(xx / 7, yy / 7, 4) * 4; i[np.abs(n - np.round(n)) < .12] = rgba('a8794a'); line(i, 0, 20, 55, 6, '4b86a8', 2); disc(i, 40, 18, 3, 3, 'a8683a'); m.box((-14, 14, -6), (14, 14.1, 6), PAPER, paint={'up': i})
    m.cyl((-7, 0), 3, 14.1, 17, BRASS); m.cyl((-7, 0), 1, 17, 19, BRASS); m.cyl((-7, 0), 2, 19, 19.6, IRON); m.cyl((-7, 0), 1.6, 19.6, 20.6, g('7fb4ff', 150), light=13); m.cyl((-7, 0), 3.2, 20.6, 24.6, STEEL); m.box((-3.8, 23, -.4), (2, 23.8, .4), STEEL, grain='x')
    m.box((3, 14.1, -5), (9, 16.4, -1), STEEL).box((3.4, 16.4, -4.6), (8.6, 16.6, -1.4), Mat('leather', _smooth, 0, -1)); m.cyl((11, 3), 1.5, 14.1, 17, Mat('blue', _glaze, .8)); m.cyl((6, 3), 1.8, 14.1, 18, Mat('red', _paint, .8)); m.box((9.4, 14.1, -2), (10, 14.6, 4), STEEL, grain='z')
    m.box((-12, 3, -4), (-2, 10, 4), Mat('olive', _cloth, .7), grain='x').box((-12.2, 8, -4.2), (-1.8, 10.4, 4.2), Mat('olive', _cloth, .7, .6), grain='x'); m.cyl((6, 0), 3.4, 0, 8, STEEL); return m.done(1.)


def net_dryer():
    """Butterfly nets drying over a sink rack: three, white, yellow and one with a hole."""
    m = M('net_dryer'); m.box((-14, 0, -2), (-13, 26, -1), PINE, grain='y').box((13, 0, -2), (14, 26, -1), PINE, grain='y').box((-14.6, 25, -2.2), (14.6, 26.2, -.8), PINE, grain='x').box((-16, 0, -6), (-11, 1, 3), PINE, grain='z').box((11, 0, -6), (16, 1, 3), PINE, grain='z')
    for q, (x, c) in enumerate(((-8, 'f8f4e6'), (0, 'f0dc8a'), (8, 'e6efe6'))):
        m.ring((x, 24.6, 0), 4, .5, .5, BRASS); n = canvas(18, 30); yy, xx = np.mgrid[0:30, 0:18]; k = np.abs(xx - 8.5) < 8 * (1 - yy / 34); n[k] = rgba(c, 150); n[k & ((xx % 3 == 0) | (yy % 3 == 0))] = rgba('ffffff', 210); q == 2 and disc(n, 9, 18, 2.4, 3, np.array([0, 0, 0, 0], np.uint8)); m.sheet((x - 3.8, 9, 0), (x + 3.8, 24.4, 0), n); m.sheet((x, 9, -3.8), (x, 24.4, 3.8), n); m.box((x - .4, 24.4, -14), (x + .4, 25.2, -4), PINE, grain='z')
    return m.done(1.)


def killing_jars():
    """Wide jars with plaster floors and cotton wool, forceps, a row of labels, pins in a cushion."""
    m = M('killing_jars')
    for q, x in enumerate((-10, -4, 2)): h = 8 - q; m.cyl((x, -1), 2.6, 0, h, g('cfe6e2', 110)); m.cyl((x, -1), 2.4, .1, 1.2, Mat('linen', _smooth, .3)); m.cyl((x, -1), 2.7, h, h + 1.4, Mat('leather', _smooth, .6, .6)); m.box((x - 1.6, 2, 1.7), (x + 1.6, 4.4, 1.9), PAPER)
    f = sprite(['ab...ba', 'abb.bba', '.abkba.', '.abkba.', '.aa.aa.'], {'a': 'a8741c', 'b': 'f0c440', 'k': '3a2616'}); m.sheet((-6, 2, -1), (-2.4, 5, -1), f); m.cyl((8, 0), 2.4, 0, 2.2, RED); [m.box((7 + a, 2.2, b), (7.2 + a, 4.6, b + .2), STEEL) for a, b in ((0, -1), (1.2, .4), (2, -.6), (.6, 1))]; m.box((4, 0, 4), (12, .5, 4.6), STEEL, grain='x'); return m.done(.55)


# ================================================================== the engineer's landscape: 5 x 2 m of papier mache between the rails
def mini_town():
    """The company's town as its engineer sees it: 80 cm of mountains, a river that runs where it is told, seven red roofs in one straight line, and Macondo behind the fence as a handful of beans."""
    m = M('mini_town'); E = Mat('leaf', lambda c: 2.6 + 1.1 * noise(c.X / 3, c.Z / 3, 2) + .4 * noise(c.X, c.Z, 5), .3); R = Mat('leather', lambda c: 3 + 1.2 * noise(c.X / 2, c.Y / 2, c.Z / 2), .5); d = 2
    i = tone('leaf', 3 + 1.0 * noise(*(np.mgrid[0:38, 0:94] / 5.), 3)); yy, xx = np.mgrid[0:38, 0:94]; rv = np.abs(yy - (19 + 9 * np.sin(xx / 13. + .6))) ; k = (xx < 46); i[k & (rv < 3.4)] = rgba('d9c08a'); i[k & (rv < 2.2)] = rgba('4f95ac'); i[(xx > 46) & (np.abs(yy - 19) < 1.6)] = rgba('d8d2c0'); i[(np.abs(xx - 48) < 1.2)] = rgba('d8d2c0'); i[(xx > 6) & (xx < 30) & (yy > 26) & (yy % 3 == 0)] = rgba('2f5f2c')
    m.box((-23.6, 0, -9.6), (23.6, 1, 9.6), Mat('leather', _wood, .6, .4), grain='x', paint={'up': i})
    for x, z, s, h in ((-20, -6, 3.4, 6), (-15.6, -7, 3, 8), (-11.4, -6.4, 2.8, 5)):                                                                         # the sierra, with a tunnel
        for q in range(3): w = s * (1 - .28 * q); m.box((x - w, 1 + q * h / 3, z - w * .8), (x + w, 1 + (q + 1) * h / 3, z + w * .8), E if q < 2 else R)
        m.box((x - s * .3, 1 + h, z - s * .24), (x + s * .3, 1.6 + h, z + s * .24), Mat('white', _smooth, .3))
    m.box((-16.8, 1, -4.7), (-14.4, 3.2, -4.3), BLACK)
    for q in range(3):                                                                                                                                       # white bungalows on their posts
        for z in (-6, 6): x = 4.4 + q * 6; m.box((x - 1.9, 1, z - 1.3), (x + 1.9, 1.5, z + 1.3), Mat('grey', _smooth, .3)); m.box((x - 1.7, 1.5, z - 1.1), (x + 1.7, 3, z + 1.1), Mat('enamel', _paint, .4)); m.box((x - 1.2, 2, z + 1.1), (x - .4, 2.6, z + 1.15), g('ffd98a'), light=12); m.box((x + .4, 2, z + 1.1), (x + 1.2, 2.6, z + 1.15), g('ffd98a'), light=12); m.box((x - 2.2, 3, z - 1.6), (x + 2.2, 3.5, z + 1.6), Mat('red', _paint, .5)).box((x - 1.4, 3.5, z - 1), (x + 1.4, 4.1, z + 1), Mat('red', _paint, .5, .4))
    m.box((19, 1, -2.2), (22.8, 4.4, 2.2), Mat('enamel', _paint, .4)).box((18.6, 4.4, -2.7), (23.2, 5, 2.7), Mat('green', _paint, .5, -.4)).box((19.6, 5, -1.7), (22.2, 5.8, 1.7), Mat('green', _paint, .5)); m.box((18.9, 2, -1.4), (19, 3.6, 1.4), g('ffd98a'), light=12)
    m.cyl((1.4, -7.4), 1.3, 5, 7.6, Mat('mahogany', _wood, .5)); m.cyl((1.4, -7.4), 1.5, 7.6, 8.2, IRON); [m.box((1.4 + a - .15, 1, -7.4 + b - .15), (1.4 + a + .15, 5, -7.4 + b + .15), IRON) for a in (-.9, .9) for b in (-.9, .9)]
    m.box((13.6, 1.02, -1.6), (16.6, 1.2, 1.6), g('5fc3d6'), light=8)                                                                                          # the pool, lit
    for x, z in ((-8, 6), (-6.6, 7.2), (-5, 5.8), (-3.4, 7.4), (-7.4, 3.6)): m.box((x - .6, 1, z - .5), (x + .6, 1.9, z + .5), Mat('plaster', _smooth, .4)).box((x - .8, 1.9, z - .7), (x + .8, 2.4, z + .7), Mat('straw', _smooth, .4))
    m.box((-5.8, 1, 3), (-4.4, 3, 4.4), Mat('plaster', _smooth, .4)).box((-5.4, 3, 3.4), (-4.8, 5, 4), Mat('plaster', _smooth, .4)); m.box((-.4, 1, -9), (-.2, 2, 9), g('6d778a'))
    for q in range(9): m.box((-.5, 1, -8.6 + q * 2.1), (-.1, 2.6, -8.3 + q * 2.1), IRON)
    for x, z in ((3, -.0 - 2), (7.4, -2), (11.4, -2), (3, 2.2), (7.4, 2.2), (11.4, 2.2), (-12, 7), (-18, 2), (-21, 6)): m.box((x - .15, 1, z - .15), (x + .15, 3.6, z + .15), OAK); m.box((x - 1, 3.4, z - .3), (x + 1, 3.8, z + .3), Mat('leaf', _smooth, .3)); m.box((x - .3, 3.5, z - 1), (x + .3, 3.9, z + 1), Mat('leaf', _smooth, .3))
    for q in range(8): m.box((-21 + q * 1.5, 1, 4.6), (-20.4 + q * 1.5, 2, 8.6), Mat('leaf', _feather, .3), grain='z')
    m.box((-1.8, 1, .8), (1.6, 1.4, 3.4), Mat('grey', _smooth, .3)).box((-1.2, 1.4, 1.4), (1, 2.6, 2.8), Mat('yellow', _paint, .4)).box((-1.8, 2.6, .9), (1.6, 3, 3.3), Mat('rust', _paint, .4)); return m.done(1.68)


def mini_train():
    """Clockwork train for it: engine and three yellow cars, 40 cm."""
    m = M('mini_train'); K = Mat('green', _metal, .6, -.6)
    m.box((6, 1.4, -1.4), (12, 2, 1.4), BLACK, grain='x'); m.cyl((3.4, 0), 1.2, 7.6, 12.4, K, axis='x'); m.box((6, 2, -1.4), (8, 5.4, 1.4), K).box((5.6, 5.4, -1.7), (8.3, 5.9, 1.7), Mat('red', _paint, .5)).box((11, 4.4, -.4), (11.8, 6.4, .4), BRASS).box((9.4, 4.4, -.3), (10, 5.4, .3), BRASS)
    for x in (6.8, 9, 11.2): [m.cyl((x, 1), 1, *s, RED, axis='z') for s in ((1.4, 1.8), (-1.8, -1.4))]
    for q in range(3):
        a = -1 - q * 6.4; m.box((a, 1.4, -1.4), (a + 5.6, 4.4, 1.4), Mat('yellow', _paint, .5), grain='x').box((a - .2, 4.4, -1.6), (a + 5.8, 4.9, 1.6), Mat('rust', _paint, .5), grain='x'); [m.cyl((a + x, 1), .9, *s, BLACK, axis='z') for x in (1.2, 4.4) for s in ((1.4, 1.8), (-1.8, -1.4))]; [m.box((a + .8 + k * 1.6, 2.6, z), (a + 1.8 + k * 1.6, 3.8, z + .1), g('ffe6a8'), light=10) for k in range(3) for z in (1.4, -1.5)]
    return m.done(.9)


# ================================================================== offices
def water_cooler():
    """Glass bottle on an oak stand, a tin cup on a chain."""
    m = M('water_cooler'); m.box((-4, 0, -4), (4, 14, 4), OAK, grain='y').box((-4.6, 14, -4.6), (4.6, 15, 4.6), WALNUT); m.cyl((0, 0), 2, 15, 16.4, ENAMEL); m.cyl((0, 0), 3.8, 17, 26, g('a5d3e3', 130), n=16); m.cyl((0, 0), 3.4, 17, 23, g('74b0cf', 150), n=16); m.cyl((0, 0), 2, 16, 17, g('a5d3e3', 130)); m.box((-.5, 11, 4), (.5, 12, 6), BRASS).box((-.9, 12, 4.6), (.9, 12.6, 5.6), BRASS); m.cyl((3, 5), .9, 8, 9.8, STEEL); m.box((2.9, 9.8, 4.6), (3.1, 13, 4.8), STEEL); return m.done(1.)


es.picture('stat_board', '香蕉\n人')


def stat_board():
    """Blackboard with the week's figures: bunches up, men level, rain nil. On an easel."""
    m = M('stat_board'); i = canvas(72, 48, '1f2f2a', 255); yy, xx = np.mgrid[0:48, 0:72]; i[(noise(xx / 9, yy / 3, 2) > .5)] = rgba('2a3c36'); line(i, 8, 42, 66, 42, 'e8e4d6'); line(i, 8, 6, 8, 42, 'e8e4d6'); P = [(8, 38), (18, 34), (28, 35), (38, 26), (48, 18), (58, 9), (66, 5)]
    for a, b in zip(P, P[1:]): line(i, *a, *b, 'f0c440', 2)
    Q = [(8, 36), (30, 37), (52, 38), (66, 41)]; [line(i, *a, *b, 'e07a5a') for a, b in zip(Q, Q[1:])]; latin(i, 12, 12, 'BANANO', 'f0c440', 'game', 1); latin(i, 35, 36, 'GENTE', 'e07a5a', 'game', 1)
    m.box((-19, 10, -.5), (19, 35, .5), PINE, grain='x').box((-18, 11, .5), (18, 34, .56), None, faces='south', paint={'south': i})
    for s in (-1, 1): m.box((s * 15 - .7, 0, .5), (s * 15 + .7, 37, 1.6), PINE, grain='y')
    m.rod((0, 0, -10), 'x', 22.5, 25, 1.2, PINE); m.box((-19, 9.4, .5), (19, 10.2, 2.4), PINE, grain='x').box((-6, 10.2, 1), (-3, 10.8, 1.8), IVORY); return m.done(1.)


def file_piles():
    """Dead files in three leaning towers, tied with tape; the shortest is labelled Complaints and is solid dust."""
    m = M('file_piles'); r = np.random.default_rng(3)
    for x, n in ((-7, 13), (1, 9), (8, 5)):
        for q in range(n): a = r.uniform(-.8, .8); m.box((x - 3 + a, q * 1.7, -4 + a), (x + 3 + a, q * 1.7 + 1.6, 4 + a), Mat(('leather', 'paper', 'sage', 'rust', 'linen')[int(r.integers(5))], _smooth, .7)); q % 4 == 1 and m.box((x - .4 + a, q * 1.7, -4.05 + a), (x + .4 + a, q * 1.7 + 1.65, 4.05 + a), RED)
    return m.done(1.)


# ================================================================== what the workers own
def hats_wall():
    """Four straw hats and two machetes on nails. Back at z = 0."""
    m = M('hats_wall')
    for x, y in ((-12, 4), (-4, 7), (4, 3), (12, 6)): m.cyl((x, y), 3.8, .2, .9, STRAW, axis='z', n=16); m.cyl((x, y), 2, .9, 3, STRAW, axis='z'); m.cyl((x, y), 2.05, .9, 1.4, RED if x > 0 else BLACK, axis='z', cap=False)
    for x in (-8, 8.4): m.box((x - .8, -5, .2), (x + .8, 6, .6), STEEL, ('z', 22.5, (x, 0, .4)), grain='y').box((x - .7, 6, .1), (x + .7, 9.4, .9), OAK, ('z', 22.5, (x, 0, .4)), grain='y')
    return m.done(1.)


def shirts_line():
    """Three metres of string with two shirts, trousers, a child's dress and one sock."""
    m = M('shirts_line'); m.box((-24, 27.6, -.15), (24, 28, .15), g('c0a882'))
    def shirt(x, c, w=8, h=10):
        S = Mat(c, _cloth, .5); m.box((x - w / 2, 27.8 - h, -.6), (x + w / 2, 27.8, .6), S, grain='y'); m.box((x - w / 2 - 3, 23, -.5), (x - w / 2, 27.6, .5), S, ('z', -22.5, (x - w / 2, 27.6, 0)), grain='y'); m.box((x + w / 2, 23, -.5), (x + w / 2 + 3, 27.6, .5), S, ('z', 22.5, (x + w / 2, 27.6, 0)), grain='y')
    shirt(-17, 'linen'); shirt(-1, 'sky', 7.4, 9); [m.box((x, 15, -.6), (x + 3.2, 28, .6), Mat('olive', _cloth, .5, .6), grain='y') for x in (-10.4, -7)]; m.box((-10.4, 25, -.7), (-3.8, 28, .7), Mat('olive', _cloth, .5, .6)); m.box((8, 20, -.6), (12, 27.8, .6), Mat('pink', _cloth, .5)); m.box((6.8, 18, -.7), (13.2, 21, .7), Mat('pink', _cloth, .5)); m.box((17, 22, -.4), (18.6, 27.8, .4), RED).box((17, 21, -.4), (20.4, 22.4, .4), RED); return m.done(1.)


def tin_plates():
    """Enamel plates with beans, two spoons, half an arepa."""
    m = M('tin_plates')
    for x, z in ((-5, 1), (4, -2)): m.cyl((x, z), 4, 0, .8, Mat('enamel', _glaze, .8), n=16); m.cyl((x, z), 3, .8, 1.3, Mat('rust', lambda c: 2.6 + 1.6 * noise(c.X * 1.4, c.Z * 1.4, 3), .3)); m.box((x + 2.4, 1, z - .4), (x + 7, 1.5, z + .4), STEEL, ('y', 22.5, (x + 2.4, 1, z)), grain='x')
    m.cyl((0, 5.4), 2.2, 0, .9, Mat('straw', _smooth, .5)); return m.done(.5)


def tiple():
    """Small guitar of the coast with one string missing, leaning back a little."""
    m = M('tiple'); i = m.n(); m.cyl((0, 6), 6, -1.6, 1.6, Mat('orange', _wood, .7, -.6), axis='z', n=16); m.cyl((0, 14), 4.4, -1.6, 1.6, Mat('orange', _wood, .7, -.6), axis='z', n=16); m.cyl((0, 11.6), 1.8, 1.6, 1.7, BLACK, axis='z'); m.box((-.9, 17, 0), (.9, 32, 1.4), WALNUT, grain='y').box((-1.6, 32, -.2), (1.6, 37, 1), WALNUT); m.box((-2, 4.6, 1.6), (2, 5.4, 2.3), WALNUT); [m.box((x - .1, 5.4, 1.9), (x + .1, 33, 2.05), STEEL) for x in (-.6, 0, .6)]; m.turn(i, 'x', -22.5, (0, 0, 0)); return m.done(.55)


def bundle():
    """Everything a family owns, knotted into a striped sheet, with a pot tied on."""
    m = M('bundle'); S = Mat('linen', lambda c: _cloth(c) - 1.8 * ((c.iu % 8) < 2), .5); m.box((-7, 0, -5), (7, 7, 5), S).box((-5.4, 7, -4), (5.4, 10, 4), S).box((-2, 10, -1.6), (2, 12, 1.6), S).box((-4.4, 11, -.8), (-1.4, 14, .8), S, ('z', 22.5, (-2, 11, 0))).box((1.4, 11, -.8), (4.4, 14, .8), S, ('z', -22.5, (2, 11, 0))); m.cyl((9.4, 2), 3, 0, 4.4, IRON); return m.done(.85)


es.picture('strike_sheet', '星期五 车站')


def strike_sheet():
    """Handbill, printed at night: Friday, station, everybody. Back at z = 0."""
    m = M('strike_sheet'); i = canvas(36, 48, 'ece0c0', 255); i[0] = i[-1] = rgba('cbbd98'); i[33:44:2, 4:32] = rgba('8a7d66'); i[41, 20:] = rgba('ece0c0'); i = _x2(i); latin(i, None, 17, 'VIERNES', 'a82429', 'ROCKEB.TTF', 12); i[20, 8:64] = rgba('2a2420'); latin(i, None, 35, 'TODOS A LA', '2a2420', 'BERNHC.TTF', 14); latin(i, None, 58, 'ESTACIÓN', '2a2420', 'BERNHC.TTF', 19); m.box((-4.5, -6, 0), (4.5, 6, .2), PAPER, paint={'south': i}); m.box((-.4, 5, .2), (.4, 5.8, .8), IRON); return m.done(1.)


def shrine_box():
    """Biscuit tin as an altar: a printed Virgin, two candle ends, paper flowers, a voucher folded small."""
    m = M('shrine_box'); i = canvas(20, 26, '3060a1', 255); disc(i, 10, 11, 7, 10, 'ecc765'); disc(i, 10, 14, 4.4, 9, '2f5f96'); disc(i, 10, 8, 2.4, 3, 'dca883'); i[24:, :] = rgba('7f1624'); m.box((-6, 0, -3), (6, 14, -2), Mat('red', _paint, .7)).box((-6, 0, -3), (-5, 14, 3), Mat('red', _paint, .7)).box((5, 0, -3), (6, 14, 3), Mat('red', _paint, .7)).box((-6, 14, -3), (6, 15, 3), Mat('red', _paint, .7)).box((-5, 0, -2), (5, 13, -1.8), None, faces='south', paint={'south': i})
    for x, h in ((-3.4, 3), (3.4, 2)): m.cyl((x, 1.4), .8, 0, h, IVORY); m.box((x - .3, h, 1.1), (x + .3, h + 1.2, 1.7), g('ffd24a'), light=14)
    for x, c in ((-6.4, 'pink'), (6.4, 'yellow'), (-5, 'orange'), (5.2, 'pink')): m.box((x - 1.2, 13 - abs(x) % 2, 3), (x + 1.2, 15.4 - abs(x) % 2, 4), Mat(c, _feather, .5))
    m.box((-1.4, 0, 1), (1.4, .3, 3), PAPER); return m.done(.75)


# ================================================================== garage and street
def gas_pump():
    """Visible petrol pump of 1920: red column, glass cylinder of amber petrol, milk-glass banana on top, lit."""
    m = M('gas_pump'); P = Mat('red', _paint, .9, .3); m.box((-4.6, 0, -4), (4.6, 2, 4), IRONP).box((-3.6, 2, -3), (3.6, 20, 3), P, grain='y').box((-4.2, 20, -3.6), (4.2, 21.4, 3.6), BRASS)
    m.cyl((0, 0), 3, 21.4, 33, g('f0b84a', 170), n=16, light=6); m.cyl((0, 0), 3.2, 21.4, 34, g('d6eef0', 80), n=16); m.cyl((0, 0), 3.8, 34, 35.4, BRASS); m.cyl((0, 38.6), 3.6, -1.6, 1.6, Mat('linen', lambda c: 5.4, .2), axis='z', n=16, light=15)
    b = canvas(14, 14); [disc(b, 3 + t, 9 - 5 * math.sin(math.pi * (t + 1) / 10), 1.7, 1.7, 'e2a81e') for t in range(9)]; m.sheet((-3.4, 35.2, 1.7), (3.4, 42, 1.7), b); m.sheet((-3.4, 35.2, -1.7), (3.4, 42, -1.7), b)
    f = canvas(14, 14, 'f6ecd6', 255); line(f, 7, 7, 11, 3, 'a82429'); [disc(f, 7 + 5 * math.cos(a), 7 + 5 * math.sin(a), .7, .7, '301a12') for a in np.arange(0, 6.2, .8)]; m.box((-3, 12, 3), (3, 18, 3.2), None, faces='south', paint={'south': f}); m.box((3.6, 8, -.8), (4.6, 17, .8), IRON, grain='y'); m.box((4.6, 5, -.5), (5.6, 16, .5), BLEATHER, grain='y').box((4.4, 15, -.6), (6, 18, .6), BRASS); return m.done(1.)


def mower():
    """Reel mower with its grass box and a wooden handle. The lawn is cut twice a day."""
    m = M('mower'); [m.cyl((4, 0), 4, *s, IRON, axis='x', n=16) for s in ((-8, -6.8), (6.8, 8))]; [m.cyl((4, 0), 2.4, *s, Mat('red', _paint, .7), axis='x') for s in ((-8.2, -8), (8, 8.2))]; m.cyl((3.4, 1), 2.2, -6.6, 6.6, STEEL, axis='x'); m.box((-7, 1, -6), (7, 6, -4), Mat('leaf', _cloth, .5), grain='x').box((-7, 1, -8), (7, 1.6, -4), Mat('leather', _cloth, .5)); m.box((-7, 1.6, -12), (7, 8, -7), Mat('straw', _cloth, .6), grain='x').box((-6.4, 7, -11.4), (6.4, 9, -7.4), Mat('sky', _feather, .3, -1))
    for s in (-1, 1): m.rod((s * 6, 4, 1), 'x', -45, 26, .9, OAK)
    e = models._rot('x', -45) @ np.array([0, 26, 0]); m.box((-7, 4 + e[1] - .7, 1 + e[2] - .7), (7, 4 + e[1] + .7, 1 + e[2] + .7), OAK, grain='x'); return m.done(.85)


def pram():
    """Wicker perambulator with a white hood and a mosquito veil."""
    m = M('pram'); [m.cyl((3.4, z), 3.4, *s, STEEL, axis='x', n=16) for z in (-6, 6) for s in ((-5.4, -4.8), (4.8, 5.4))]; m.box((-4, 6.4, -9), (4, 7.4, 9), IRON).box((-4.6, 8, -9), (4.6, 14, 9), WICKER, grain='z').box((-5, 13.6, -9.4), (5, 14.6, 9.4), PAINTW).box((-3.8, 12, -8), (3.8, 14.8, 5), WHITE)
    m.box((-4.8, 14.6, -9.2), (4.8, 21, -8.4), LINEN).box((-4.8, 20.4, -9.2), (4.8, 21.2, -2), LINEN).box((-4.8, 14.6, -9), (-4.2, 21, -2), LINEN).box((4.2, 14.6, -9), (4.8, 21, -2), LINEN); v = canvas(12, 16, 'ffffff', 90); v[::3] = rgba('ffffff', 150); m.box((-4.7, 14.6, -2), (4.7, 21, -1.9), None, faces='south north', paint={'south': v, 'north': v}); m.rod((-4, 13, -9), 'x', -45, 8, .7, PAINTW); m.rod((4, 13, -9), 'x', -45, 8, .7, PAINTW); m.box((-4.4, 18.2, -15.2), (4.4, 19.2, -14.2), OAK, grain='x'); return m.done(.9)


es.picture('ice_cart', '冰')


def ice_cart():
    """Company ice cart: white box on two wheels, gilt letters, a block sticking out of the back, a puddle that follows it."""
    m = M('ice_cart'); W = Mat('enamel', _paint, .8); [m.cyl((7, 0), 7, *s, Mat('yellow', lambda c: 3.4 - 2.6 * (np.hypot(c.u - c.w / 2, c.v - c.h / 2) < c.w * .36) * (np.abs(np.sin(np.arctan2(c.v - c.h / 2, c.u - c.w / 2) * 4)) > .5), .6), axis='x', n=16) for s in ((-11, -10), (10, 11))]
    m.box((-9, 7, -13), (9, 8.4, 13), OAK, grain='z').box((-9, 8.4, -12), (9, 21, 12), W, grain='z').box((-10, 21, -13), (10, 22.4, 13), Mat('sky', _paint, .8), grain='z').box((-9.6, 8.6, -12.2), (9.6, 9.6, 12.2), Mat('sky', _paint, .8), grain='z')
    s = canvas(44, 22); s[:] = rgba('eff3f4'); s[0] = s[-1] = s[:, 0] = s[:, -1] = rgba('3f6a9c'); latin(s, None, 12, 'HIELO', '3f6a9c', 'ROCKB.TTF', 12, 'bcd3e4'); m.box((9, 10, -11), (9.1, 20.6, 11), None, faces='east', paint={'east': s}).box((-9.1, 10, -11), (-9, 20.6, 11), None, faces='west', paint={'west': s})
    m.box((-6, 9, 12), (6, 18, 16), g('bfe3f2', 190), light=3).box((-7, 8.4, 11.8), (7, 9.2, 17), OAK); [m.box((x, 7, -28), (x + 1, 8.2, -12), OAK, grain='z') for x in (-7, 6)]; m.box((-7, 7, -28.6), (7, 8.2, -27.6), OAK, grain='x').box((-6, 0, -20), (-5, 7, -19), IRON); m.cyl((0, 14), 6, .02, .1, g('8fc3dc', 120), n=16); m.shift(0, z=6); return m.done(1.)


def lifebuoy():
    """Ring of cork with red bands, C.B.M. on it. Back at z = 0."""
    m = M('lifebuoy')
    for q in range(8): i = m.n(); m.box((-2.5, 3.6, .3), (2.5, 6.4, 2.7), Mat('red' if q % 2 else 'enamel', _paint, .6)); m.turn(i, 'z', 45 * q)
    return m.done(1.)


def pool_ring():
    """Rubber swimming ring in the shape of nothing in particular, striped, afloat."""
    m = M('pool_ring')
    for q in range(8): i = m.n(); m.box((-3.4, 0, 5), (3.4, 3.4, 8.4), Mat(('coral', 'linen')[q % 2], _glaze, .6)); m.turn(i, 'y', 45 * q)
    return m.done(.7)


def tea_trolley():
    """Drinks trolley: ice bucket, siphon, six bottles of what nobody else may import."""
    m = M('tea_trolley'); [m.cyl((1.6, z), 1.6, *s, BRASS, axis='x') for z in (-5, 5) for s in ((-9.6, -9), (9, 9.6))]
    for x in (-9, 8.4):
        for z in (-6, 5.4): m.box((x, 1.6, z), (x + .6, 14, z + .6), BRASS, grain='y')
    m.box((-9.4, 4, -6.4), (9.4, 4.8, 6.4), MAHOGANY, grain='x').box((-9.4, 13, -6.4), (9.4, 13.8, 6.4), MAHOGANY, grain='x').box((-9.4, 13.8, -6.4), (9.4, 15, -5.8), BRASS, grain='x')
    for q, c in enumerate(('green', 'rust', 'leather', 'green')): m.cyl((-7 + q * 2.8, -3), 1.1, 13.8, 18, Mat(c, _glaze, .7)); m.cyl((-7 + q * 2.8, -3), .45, 18, 20.4, Mat(c, _glaze, .7))
    m.cyl((6, -1), 2.4, 13.8, 17.4, SILVER); m.box((4.6, 17, -2), (7, 18.6, .4), g('cfeaf6', 160)); m.cyl((3, 3), 1.3, 13.8, 18, g('9ad8d0', 140)); m.box((2.6, 18, 2.6), (3.4, 20, 3.4), STEEL); [m.cyl((-6 + q * 2.4, 3), .9, 13.8, 15.8, g('d6eef0', 130)) for q in range(3)]; [m.cyl((-6 + q * 4, 0), 1.4, 4.8, 9, Mat(('red', 'green', 'rust', 'black')[q], _glaze, .7)) for q in range(4)]; return m.done(1.)


def radio():
    """Cathedral radio, dial lit. It gets New Orleans on good nights and the rain on the others."""
    m = M('radio'); m.box((-7, 0, -4), (7, 11, 4), WALNUT, grain='y').box((-6, 11, -4), (6, 14, 4), WALNUT, grain='x').box((-4, 14, -4), (4, 16.4, 4), WALNUT, grain='x'); i = canvas(20, 16, 'c79d58', 255); yy, xx = np.mgrid[0:16, 0:20]; i[(xx + yy) % 2 == 0] = rgba('895f2c'); i[(xx % 7 == 3)] = rgba('47281a'); m.box((-5, 6.6, 4), (5, 14, 4.1), None, faces='south', paint={'south': i}); m.box((-2.4, 3, 4), (2.4, 5.6, 4.1), g('ffd98a'), light=13); [m.cyl((x, 2), .9, 4, 5.2, BRASS, axis='z') for x in (-4.6, 0, 4.6)]; return m.done(.6)


def beer_crate():
    """Case of ginger ale, half empty, for the clerks' floor."""
    m = M('beer_crate'); m.box((-7, 0, -5), (7, 1, 5), PINE); [m.box(a, b, PINE, grain='x') for a, b in (((-7, 1, 4.2), (7, 6, 5)), ((-7, 1, -5), (7, 6, -4.2)), ((-7, 1, -5), (-6.2, 6, 5)), ((6.2, 1, -5), (7, 6, 5)))]
    for q in range(8):
        if q in (1, 6, 3): continue
        x, z = -4.6 + (q % 4) * 3.1, -2 + (q // 4) * 4; m.cyl((x, z), 1.2, 1, 6, Mat('green', _glaze, .7, -.4)); m.cyl((x, z), .5, 6, 9, Mat('green', _glaze, .7, -.2)); m.cyl((x, z), .6, 9, 9.6, BRASS)
    m.cyl((9.4, 3), 1.2, 0, 5, Mat('green', _glaze, .7), axis='y'); return m.done(.7)


def overalls():
    """Blue overalls on a nail, grease on the knees, two yellow butterflies on the bib. Back at z = 0."""
    m = M('overalls'); S = Mat('blue', _cloth, .5, .4); m.box((-4.4, 12, .4), (4.4, 24, 2), S, grain='y').box((-4.6, 0, .4), (-.4, 13, 2), S, grain='y').box((.4, 0, .4), (4.6, 13, 2), S, grain='y').box((-3, 17, 2), (3, 21, 2.4), S).box((-3.4, 24, .8), (-2.2, 29, 1.4), S).box((2.2, 24, .8), (3.4, 29, 1.4), S).box((-4, 6, 2), (-1.4, 9, 2.1), BLACK).box((1.4, 5, 2), (3.6, 7.6, 2.1), BLACK).box((-.6, 28.4, 0), (.6, 29.6, 2), IRON); f = sprite(['ab...ba', 'abb.bba', '.abkba.', '.abkba.', '.aa.aa.'], {'a': 'a8741c', 'b': 'fcdb45', 'k': '3a2616'}); m.sheet((-2.8, 21, 2.6), (.2, 23.2, 2.6), f); m.sheet((1.6, 13, 2.2), (4.6, 15.2, 2.2), f); return m.done(.95)


NAMES = """lamp_silk lamp_opal lamp_tiffany pic_ship pic_alps pic_dog pic_lady pic_fruit pic_train pic_palms pic_sampler pic_cert pic_moon pic_fishes pic_engine pic_map_us pic_ball pic_boat stove_white stove_green stove_black stove_blue sink_white sink_green sink_dishes hoosier copper_pans
cream_pie aspic wine_rack camp_kitchen net_dryer killing_jars mini_town mini_train water_cooler stat_board file_piles hats_wall shirts_line tin_plates tiple bundle strike_sheet shrine_box gas_pump mower pram ice_cart lifebuoy pool_ring tea_trolley radio beer_crate overalls""".split()
WIDE = ['pic_ship', 'pic_map_us', 'pic_sampler', 'pic_ball', 'pic_moon', 'pic_train', 'pic_cert', 'pic_fishes', 'pic_fruit', 'pic_alps', 'pic_engine']        # 1.3 to 1.8 m, for two cells
SMALL = ['pic_dog', 'pic_lady', 'pic_palms', 'pic_boat']
for _k in NAMES:
    setattr(pc, _k, globals()[_k])
    if _k not in pc.NAMES: pc.NAMES.append(_k)


# ================================================================== second delivery
def car_green(): return pc._car('car_green', 'green', plate='7')
def car_cream(): return pc._car('car_cream', 'linen', plate='3')


es.picture('gate_sign', '香蕉公司（C.B.M.）')


def gate_sign():
    """Round enamel sign of the company: a banana like a smile over blue, C.B.M under it, a ring of bulbs, lit. 2.6 m, both sides."""
    m = M('gate_sign'); m.cyl((0, 0), 20, -1, 1, IRON, axis='z', n=16); i = canvas(80, 80); disc(i, 40, 40, 40, 40, 'ecc765'); disc(i, 40, 40, 37, 37, '22427d'); disc(i, 40, 40, 35, 35, '3060a1'); yy, xx = np.mgrid[0:80, 0:80]
    a = (np.hypot(xx - 40, yy - 20) < 27) & (np.hypot(xx - 40, yy - 8) > 26) & (yy > 18); i[a] = rgba('fcdb45'); i[a & ~np.roll(a, -2, 0)] = rgba('cf9417'); i[a & ((xx < 21) | (xx > 58))] = rgba('5a4a1c'); f = canvas(48, 16); write(f, 2, 0, 'C.B.M', 'fafcfb', 'timesbd.ttf', 14); paste(i, f, 17, 50)
    for s, k in ((1, 'south'), (-1, 'north')): m.box((-19, -19, s * 1.02), (19, 19, s * 1.12), None, faces=k, paint={k: i}, light=9)
    for q in range(16): t = q * math.pi / 8; x, y = 20.4 * math.cos(t), 20.4 * math.sin(t); m.box((x - .9, y - .9, -.9), (x + .9, y + .9, .9), g('fff0c0'), light=15)
    return m.done(1.)


def bulb_bar():
    """Three metres of warm bulbs on a wooden lath, for boards and eaves."""
    m = M('bulb_bar'); m.box((-24, 0, -.6), (24, 1, .6), Mat('sage', _paint, .7), grain='x'); [m.box((x - .8, 1, -.8), (x + .8, 2.8, .8), g('ffedb8'), light=15) for x in np.arange(-22, 23, 4.4)]; return m.done(1.)


def sprinkler():
    """Brass lawn sprinkler on a sledge, with its hose."""
    m = M('sprinkler'); m.box((-3, 0, -4), (-2, .8, 4), IRON).box((2, 0, -4), (3, .8, 4), IRON).box((-3, .4, -.6), (3, 1.2, .6), IRON); m.cyl((0, 0), .8, 1, 5, BRASS); m.box((-5, 5, -.4), (5, 5.8, .4), BRASS, grain='x').box((-5.4, 5, -.4), (-4.6, 7, .4), BRASS).box((4.6, 5, -.4), (5.4, 7, .4), BRASS)
    for q in range(6): m.box((q * 3.6, .1, 2 + (q % 2) * 1.6), (q * 3.6 + 4, 1, 3 + (q % 2) * 1.6), Mat('green', _smooth, .4), grain='x')
    return m.done(1.)


def tennis_ball_in_the_air():
    """The ball of the match that never ends, with the little shadow it has worn into the air."""
    m = M('tennis_ball_in_the_air'); m.cyl((0, 0), 1.6, -1.2, 1.2, Mat('linen', _cloth, .3, .8)); m.cyl((0, 0), 1.2, -1.6, 1.6, Mat('linen', _cloth, .3, .8)); [m.box((-.2 - q * .5, -.2, 2 + q * 2.4), (.2 + q * .1, .2, 3.4 + q * 2.4), g('fffaf0', 130 - q * 30)) for q in range(4)]; return m.done(1.)


def newspaper():
    """Yesterday's company paper left open on whatever it was left on."""
    m = M('newspaper'); i = canvas(56, 40, 'ece4cc', 255); i[3:8, 3:26] = rgba('3a342a'); i[3:8, 30:53] = rgba('5a5244'); i[10:38:2, 3:26] = rgba('a0947a'); i[10:38:2, 30:53] = rgba('a0947a'); i[14:26, 32:51] = rgba('8a7d66'); i[17:23, 36:47] = rgba('c9b98f'); i[:, 27:29] = rgba('cfc4a4'); m.box((-14, 0, -10), (0, .4, 10), PAPER, None, paint={'up': i[:, :28]}); m.box((0, .1, -10), (14, .5, 10), PAPER, paint={'up': i[:, 28:]}); return m.done(.42)


def cot_iron():
    """Iron camp bed, unmade, grey blanket, a pillow that has been cried on or sweated through."""
    m = M('cot_iron')
    for x in (-7, 6):
        for z in (-15, 14): m.box((x, 0, z), (x + 1, 14 if z < 0 else 10, z + 1), IRON, grain='y')
    m.box((-7, 12.4, -15), (7, 13.4, -14), IRON, grain='x').box((-7, 8.6, 14), (7, 9.6, 15), IRON, grain='x').box((-6.6, 5, -14), (6.6, 6, 14), IRON, grain='z').box((-6.4, 6, -14), (6.4, 8.6, 14), Mat('linen', lambda c: _cloth(c) - 1.6 * (c.iu % 7 < 2), .5), grain='z').box((-5, 8.6, -13.4), (5, 10.6, -8), LINEN).box((-6.8, 8.2, -4), (6.8, 9.6, 13.6), Mat('grey', _cloth, .5), grain='z').box((-7.2, 3, 1), (-6.6, 9, 9), Mat('grey', _cloth, .5)).box((-3, 9.6, -5), (6, 10.6, -1), Mat('grey', _cloth, .6, .5)); return m.done(1.)


def grease_bench():
    """Mechanic's bench, 2 m: vice, a carburettor in pieces on newspaper, tins of screws, an oil can with a long nose, a sandwich."""
    m = M('grease_bench'); [m.box((x, 0, z), (x + 2, 13, z + 2), OAK, grain='y') for x in (-15.6, 13.6) for z in (-7, 5)]; m.box((-16, 13, -8), (16, 15, 8), OAK, grain='x').box((-15, 4, -7), (15, 5, 7), OAK, grain='x').box((-6, 15, -5), (5, 15.2, 5), PAPER); m.box((-13, 15, 3), (-9, 18.4, 8.6), IRONP).box((-13.6, 18, 3), (-8.4, 19.6, 5.6), IRONP).box((-13.6, 18, 6.2), (-8.4, 19.6, 8.8), IRONP); m.box((-11.4, 16.4, 8.6), (-10.6, 17.2, 13), STEEL, grain='z')
    m.box((-3, 15.2, -2), (1, 18, 2), Mat('grey', _plate, .8)); m.cyl((-1, 0), 1.2, 18, 20, BRASS); [m.cyl((x, z), .8, 15.2, 15.9, BRASS) for x, z in ((-4.6, 3), (3, 3), (3.6, -1), (2.4, -3.4))]
    for q, c in enumerate(('red', 'yellow', 'leaf')): m.cyl((8 + q * 2.7, -5), 1.2, 15, 18, Mat(c, _paint, .7)); 
    m.cyl((9, 3), 1.8, 15, 17.6, Mat('red', _paint, .8)); m.rod((9, 17.6, 3), 'z', -45, 6, .5, STEEL); m.box((-14, 5, -5), (-6, 10, 4), Mat('green', _paint, .8), grain='x').box((-3, 5, -4), (3, 8, 4), PINE); [m.cyl((9 + q * 3, 0), 1.6, 5, 10.6, Mat(('black', 'rust')[q % 2], _paint, .7)) for q in range(2)]; return m.done(1.)


def oil_drums():
    """Two drums, one with a tap and a stain it has been growing for years."""
    m = M('oil_drums')
    for x, z, c in ((-5.4, 0, 'red'), (5.4, -1, 'sage')): m.cyl((x, z), 5, 0, 15, Mat(c, _paint, .7), n=16); [m.cyl((x, z), 5.3, y, y + .8, Mat(c, _paint, .7, .6), n=16, cap=False) for y in (4.6, 9.8)]; m.cyl((x, z), 4.6, 15, 15.3, Mat(c, _paint, .4, -.6), n=16); m.cyl((x + 2, z), .9, 15.3, 16, STEEL)
    m.box((-6, 2, 4.8), (-4.8, 3, 7), BRASS); m.cyl((-5.4, 8), 3.6, .02, .08, g('1a1510', 190), n=16); return m.done(1.)


_MORE = 'car_green car_cream gate_sign bulb_bar sprinkler tennis_ball_in_the_air newspaper cot_iron grease_bench oil_drums'.split()
NAMES += _MORE
for _k in _MORE:
    setattr(pc, _k, globals()[_k])
    if _k not in pc.NAMES: pc.NAMES.append(_k)


def chandelier_ball():
    """Brass chandelier of the ballroom: twelve milk-glass globes in two rings, chains, a drop of cut glass. 1.9 m wide, hangs from its top; the whole lamp is one piece."""
    m = M('chandelier_ball'); O = Mat('linen', lambda c: 5.6, .1); m.cyl((0, 0), .7, 6, 26, BRASS); m.cyl((0, 0), 2.6, 25, 26.4, BRASS); m.cyl((0, 0), 3, 6, 9, BRASS); m.cyl((0, 0), 1.8, 3, 6, g('d6eef0', 170), light=6); m.cyl((0, 0), 2, 14, 16, BRASS)
    for n, R, y in ((8, 14, 7), (4, 7.4, 14.4)):
        for q in range(n): i = m.n(); m.box((.6, y, -.4), (R, y + .8, .4), BRASS, grain='x'); m.cyl((R, 0), 1.2, y - .6, y + 1.4, BRASS); m.cyl((R, 0), 2.2, y + 1.4, y + 5.2, O, light=15); m.cyl((R, 0), 1.5, y + 5.2, y + 6, O, light=15); m.turn(i, 'y', 360 / n * q + (0 if n == 8 else 45))
    return m.done(1.)


NAMES.append('chandelier_ball'); pc.chandelier_ball = chandelier_ball
if 'chandelier_ball' not in pc.NAMES: pc.NAMES.append('chandelier_ball')


def oil_stain():
    """Old oil on cement: a flat dark flower."""
    m = M('oil_stain'); i = canvas(48, 48); yy, xx = np.mgrid[0:48, 0:48]; r = np.hypot(xx - 23.5, yy - 23.5) + 7 * noise(xx / 7, yy / 7, 3); i[r < 19] = rgba('2a2622', 120); i[r < 13] = rgba('1c1916', 170); i[r < 6] = rgba('12100e', 210); m.box((-12, 0, -12), (12, .02, 12), None, faces='up', paint={'up': i}); return m.done(1.)


def tyre_wall():
    """Three tyres and a loop of belt on pegs. Back at z = 0."""
    m = M('tyre_wall'); K = Mat('black', _smooth, .5, .3); [m.ring((x, y, 2.2), 6.4, 2.6, 3.4, K, n=16, axis='z') for x, y in ((-13, 0), (1, 2), (14.6, -1))]; [m.box((x - .5, y + 3, 0), (x + .5, y + 4, 5), OAK, grain='z') for x, y in ((-13, 0), (1, 2), (14.6, -1))]; return m.done(1.)


for _k in ('oil_stain', 'tyre_wall'):
    NAMES.append(_k); setattr(pc, _k, globals()[_k])
    if _k not in pc.NAMES: pc.NAMES.append(_k)
