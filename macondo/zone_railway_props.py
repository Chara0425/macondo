"""Item models of the railway zone (all named rw_*): locomotive, wheels, seats, station gear.  build() writes them into the resource pack.
Drawn with the model class of props_b: x and z centred on 0, y up, 1 unit = 1/16 block at scale 1, front to the south.
The locomotive is drawn in decimetres and shown at scale 1.6, so one unit is .1 block."""
import math

import numpy as np

from . import es
from . import props_b as pb
from .props_b import (PINK, SKY, BRASS, COPPER, CRIMSON, EBONY, IRON, IRONP, LEATHER, LINEN, M, MAHOGANY, OAK, PAPER, PINE, RUST, SILVER, STEEL, STRAW, WALNUT, WHITE, WICKER, Mat, canvas, digits,
                      disc, flat, latin, line, noise, paste, rgba, sprite, tone, write, _cloth, _fur, _leather, _metal, _paint, _plate, _smooth, _wood, _spokes)

YEL, YELD, REDP, BLK, BLKM, ORA, GRN = (Mat('yellow', _paint, .9, .1), Mat('yellow', _paint, .9, -1.1), Mat('red', _paint, .9), Mat('black', _paint, .9, .3), Mat('black', _metal, .8, .9), Mat('orange', _paint, .8, .2), Mat('green', _paint, .8))
IRONB, COAL = Mat('iron', _paint, .8, -.6), Mat('black', _plate, 1., 0)
PLUSHV, PLUSHR, PLUSHG = Mat(pb._hex('1c0a30 311250 4b1f75 673197 8a4fb8 ae7bd3 d3aeec'), _cloth, .5), Mat('crimson', _cloth, .5), Mat('green', _cloth, .5, -.4)
CANVASB, TARP = Mat('olive', _cloth, .6, .8), Mat('leaf', _cloth, .7, -1.2)
FLOWERS = ('fcdb45', 'f5a23c', 'e85f7c', 'fafaf9', 'c93c33', 'b07ad0')
GLOW = {}
HORN = sprite(['.........####.', '#..######...#.', '#########...##', '#..##.....####', '....#.....#...', '....########..', '.....######...'], {'#': '7f1624'})          # post horn


# ------------------------------------------------------------------ locomotive (1 unit = .1 block, z = 0 at the buffer beam, y = 0 at the rail bed)
def _loco(tag, body, trim, ring, wheel, bright):
    """All parts of one engine in one livery."""
    # --- smokebox with its door
    m = M(f'rw_nose{tag}'); C = 44
    m.cyl((0, C), 20, -15, 13, BLKM, n=16, axis='z'); m.cyl((0, C), 20.6, 12.6, 14.6, ring, n=16, axis='z'); m.cyl((0, C), 17, 14, 15.4, BLK, n=16, axis='z'); m.cyl((0, C), 13.6, 15.2, 16.6, BLKM, n=16, axis='z'); m.cyl((0, C), 6.6, 16.4, 17.6, trim, n=16, axis='z')
    n = canvas(26, 26); disc(n, 13, 13, 12.6, 12.6, 'c93c33' if bright else '2d313b'); disc(n, 13, 13, 11, 11, 'fcdb45' if bright else '1d2028')
    if bright: write(n, 4, 4, '11', '7f1624', 'ariblk.ttf', 13, -1)
    else: line(n, 7, 7, 19, 19, '41464f', 2); line(n, 19, 7, 7, 19, '41464f', 2)
    m.box((-6.4, C - 6.4, 17.4), (6.4, C + 6.4, 17.9), None, faces='south', paint={'south': n})
    for y in (C - 8, C + 7): m.box((-15, y, 15.6), (-1, y + 1.6, 17), IRON, grain='x')
    for a in range(0, 360, 30): x, y = 15.4 * math.cos(math.radians(a)), C + 15.4 * math.sin(math.radians(a)); m.box((x - .8, y - .8, 14.6), (x + .8, y + .8, 16.2), IRON)
    m.box((-4, C + 17, 13), (4, C + 21.6, 17.5), IRON); m.box((-19, C - 22, -8), (19, C - 15, 8), BLK); m.done(1.6)
    # --- cabbage stack
    m = M(f'rw_stack{tag}'); m.cyl((0, 0), 7.4, 0, 3, BLKM); m.cyl((0, 0), 5, 2.6, 13, BLKM)
    for y0, y1, r in ((12, 16, 7), (16, 21, 9.5), (21, 27, 11.8), (27, 31, 10.4), (31, 34, 8)): m.cyl((0, 0), r, y0, y1, BLKM, n=16)
    m.cyl((0, 0), 12.4, 25.6, 27.4, trim, n=16); m.cyl((0, 0), 8.6, 33.4, 35, trim, n=16); m.cyl((0, 0), 6.8, 35, 35.2, flat('08080e'), n=16); m.done(1.6)
    # --- barrel with bands and handrail
    m = M(f'rw_barrel{tag}'); m.cyl((0, C), 19, -23.5, 23.5, body, n=16, axis='z', cap=False)
    for z in (-22, -11, 0, 11, 22): m.cyl((0, C), 19.5, z - .9, z + .9, trim, n=16, axis='z', cap=False)
    for s in (-1, 1):
        m.box((s * 20.6 - .5, C + 6, -23.5), (s * 20.6 + .5, C + 7, 23.5), STEEL if bright else IRON, grain='z')
        for z in (-17, 0, 17): m.box((s * 19.6 - 1.4, C + 5.8, z - .7), (s * 19.6 + 1.4, C + 7.2, z + .7), trim)
        m.box((s * 20 - 2, C - 5, -8), (s * 20 + 2, C + 1, -2), IRON); m.box((s * 20 - 1, C - 16, -5.6), (s * 20 + 1, C - 5, -4.4), COPPER if bright else IRON)
    m.done(1.6)
    # --- domes, bell, whistle
    m = M(f'rw_domes{tag}'); D = BRASS if bright else BLKM; DP = COPPER if bright else BLKM
    m.cyl((0, 13), 8.6, 0, 3, D, n=16); m.cyl((0, 13), 7, 2, 11, DP, n=16); m.cyl((0, 13), 8, 10.6, 12, D, n=16); m.cyl((0, 13), 5.8, 12, 14.4, DP, n=16); m.cyl((0, 13), 3, 14.4, 16.4, D)
    m.cyl((0, -15), 9.4, 0, 3, D, n=16); m.cyl((0, -15), 8, 2, 13, DP, n=16); m.cyl((0, -15), 9, 12.6, 14.2, D, n=16); m.cyl((0, -15), 7, 14.2, 17, DP, n=16); m.cyl((0, -15), 4, 17, 19, D)
    m.box((-5.4, 0, -2.2), (-4.2, 13, -1), D, grain='y').box((4.2, 0, -2.2), (5.4, 13, -1), D, grain='y').box((-5.4, 12.4, -2.4), (5.4, 13.6, -.8), D, grain='x')
    if bright: m.cyl((0, -1.6), 4, 4, 5.6, BRASS); m.cyl((0, -1.6), 3, 5.4, 9.4, BRASS); m.cyl((0, -1.6), 1.6, 9.2, 12.4, BRASS)
    m.cyl((3.6, -15), 1.1, 19, 24, BRASS if bright else IRON); m.cyl((3.6, -15), 1.7, 21.6, 25, BRASS if bright else IRON); m.done(1.6)
    # --- headlamp: a box with a great lens
    m = M(f'rw_headlamp{tag}'); B = BRASS if bright else IRON
    m.box((-6, 0, -5), (6, 1.6, 5), IRON).box((-5.4, 1.6, -4.6), (5.4, 13, 3.6), REDP if bright else BLK).box((-6, 12.4, -5.2), (6, 14, 4.4), B).box((-3, 14, -3), (3, 16, 2), B).cyl((0, -.6), 1.6, 16, 18.4, B)
    m.cyl((0, 7.2), 5.4, 3, 5.4, B, n=16, axis='z'); g = canvas(22, 22); yy, xx = np.mgrid[0:22, 0:22]; r = np.hypot(xx - 10.5, yy - 10.5)
    g[r < 11] = tone('gold', 6.4 - .25 * r)[r < 11] if bright else tone('iron', 1.2 + .8 * ((xx + yy) % 9 < 2) + .12 * (10 - r))[r < 11]
    m.box((-4.4, 2.8, 5.2), (4.4, 11.6, 5.6), None, faces='south', paint={'south': g}, light=15 if bright else 0); m.done(1.6)
    # --- cowcatcher and buffer beam
    m = M(f'rw_pilot{tag}'); P = REDP if bright else BLK
    m.box((-23.5, 13, -6), (23.5, 19, -2), P, grain='x').box((-23.9, 18.4, -6.4), (23.9, 19.6, -1.6), BRASS if bright else IRON, grain='x').box((-3, 13.6, -2), (3, 17.6, 2), IRON).box((-1.6, 14.6, 2), (1.6, 16.6, 6), IRON)
    for i in range(-9, 10):
        x = i * 2.35; z = 17 - abs(i) * 1.55
        m.rod((x, 13.6, z - 12.4), 'x', 135, 17, (1.7, 1.3), P); m.box((x - 1.3, .6, z - 1.2), (x + 1.3, 2.4, z + .8), IRON, grain='x'); m.box((x - 1.25, 13, min(-3, z - 13.6)), (x + 1.25, 14.4, max(z - 11.4, -2)), P if i % 2 else IRONB, grain='z')
    m.box((-22, 2, -3.4), (22, 4, -1.4), IRON, grain='x')
    for i in (-1, 1): m.box((i * 21 - 1, 3, -3.2), (i * 21 + 1, 13, -1.6), P, grain='y')
    m.done(1.6)
    # --- cylinders, both sides (scale 2.4: 1 unit = .15 block)
    m = M(f'rw_cyl{tag}')
    for s in (-1, 1):
        m.cyl((s * 17.6, 8.4), 4.4, -7, 7, body if bright else BLK, n=16, axis='z'); m.cyl((s * 17.6, 8.4), 4.9, 5.8, 7.4, trim, n=16, axis='z'); m.cyl((s * 17.6, 8.4), 4.9, -7.4, -5.8, trim, n=16, axis='z'); m.cyl((s * 17.6, 8.4), 1.5, 7.2, 8.8, STEEL, axis='z')
        m.box((s * 17.6 - 3, 12.4, -5.6), (s * 17.6 + 3, 16.6, 5.6), BLK).box((s * 17.6 - 3.4, 16.2, -6), (s * 17.6 + 3.4, 17, 6), trim)
        m.box((s * 21.2 - .5, 16.8, -7.6), (s * 21.2 + .5, 17.8, 7.6), IRON); m.box((s * 13, 6, -5), (s * 10, 15, 5), BLK)
    m.done(2.4)
    # --- driving wheels with rods, one side; x = along the engine (scale 2.4)
    R = 7.4; size = 46; pic = _spokes(size, 12, .2, .8, 'red' if wheel == 'red' else 'iron', 1.7); yy, xx = np.mgrid[0:size, 0:size]; cw = np.hypot(xx - 22.5, yy - 34) ; q = (np.hypot(xx - 22.5, yy - 22.5) < 19) & (yy > 32); pic[q] = tone('iron', 2.4 + .5 * noise(xx / 7, yy / 7))[q]
    for k, sgn in (('a', 1), ('b', -1)):
        m = M(f'rw_drive_{k}{tag}')
        for x in (-15.6, 0, 15.6):
            m.cyl((x, R), R, -1.2, .4, IRON, n=16, axis='z', cap=False); m.cyl((x, R), R + .6, -1.6, -1, IRON, n=16, axis='z', cap=False); m.sheet((x - R, 0, .2), (x + R, 2 * R, .2), pic); m.cyl((x, R), 1.5, -1.4, 1.2, STEEL, axis='z')
            m.cyl((x, R - 3.4), 1.3, .3, 2.6, STEEL if bright else IRON, axis='z')
        ST = STEEL if bright else IRON
        m.box((-16.6, R - 4.2, 1), (16.6, R - 2.6, 1.8), ST, grain='x'); x0 = sgn * 0; a, b = sorted((x0, sgn * 23.4)); m.box((a, R - 3.9, 2), (b, R - 2.9, 2.7), ST, grain='x')
        m.box((-19, R + 1.4, -2.4), (19, R + 4, -1.8), BLK, grain='x')
        for x in (-7.8, 7.8): m.box((x - 2.6, R + 4, -2.2), (x + 2.6, R + 5.2, -.6), IRON, grain='x').box((x - 1.8, R + 5, -2.2), (x + 1.8, R + 6, -.6), IRON, grain='x').box((x - 1, R + 6, -2.2), (x + 1, R + 6.8, -.6), IRON, grain='x')
        m.done(2.4)


def loco():
    _loco('', YEL, BRASS, ORA, 'red', True); _loco('_k', BLK, IRON, IRONB, 'iron', False)


def bogie():
    """Truck of a coach, both sides: wheelbase 2.2 m along z, frames 4.4 m apart (scale 2; 1 unit = 1/8 block)."""
    for tag, W, F, sp in (('', 'red', YELD, True), ('_k', 'iron', IRONB, False)):
        m = M('rw_bogie' + tag); R = 4.6; w = _spokes(30, 8, .26, .74, 'iron', 1.8)
        for z in (-9, 9):
            m.cyl((R, z), .9, -15, 15, IRON, axis='x')
            for s in (-1, 1):
                a, b = sorted((s * 12.6, s * 14)); m.cyl((R, z), R, a, b, STEEL if sp else IRON, n=16, axis='x', cap=False); m.sheet((s * 13.6, 0, z - R), (s * 13.6, 2 * R, z + R), w); m.sheet((s * 12.8, 0, z - R), (s * 12.8, 2 * R, z + R), w)
                m.box((s * 16.6 - 1.4, R - 1.6, z - 1.8), (s * 16.6 + 1.4, R + 1.8, z + 1.8), BRASS if sp else IRON); m.box((s * 16.8 - 1, R + 1.6, z - 1.4), (s * 16.8 + 1, 9, z + 1.4), F)
        for s in (-1, 1):
            m.box((s * 16.6 - .9, 8.2, -14.5), (s * 16.6 + .9, 10.4, 14.5), F, grain='z').box((s * 16.6 - .7, 1.8, -5.4), (s * 16.6 + .7, 3, 5.4), F, grain='z')
            for z in (-5.4, 5.4): m.box((s * 16.6 - .8, 2, z - .8), (s * 16.6 + .8, 9, z + .8), F, grain='y')
            for i, h in enumerate((4.6, 3.4, 2.2)): m.box((s * 16.6 - 1.2, 3 + i * .9, -h), (s * 16.6 + 1.2, 3.8 + i * .9, h), IRON, grain='z')
            for z in (-2, 2): m.cyl((s * 16.6, z), 1.2, 5.4, 8.4, IRON)
        m.box((-16, 7.6, -2.4), (16, 10.6, 2.4), IRONB, grain='x'); m.box((-9, 9, -13.6), (9, 10.4, 13.6), IRONB, grain='z'); m.done(2.)


def small_wheels():
    """Pony truck of the engine: two small wheels on one axle with a frame (scale 2)."""
    for tag, bright in (('', 1), ('_k', 0)):
        m = M('rw_pony' + tag); R = 4.6; w = _spokes(30, 9, .26, .74, 'red' if bright else 'iron', 1.6); m.cyl((R, 0), .9, -15, 15, IRON, axis='x')
        for s in (-1, 1):
            a, b = sorted((s * 12.6, s * 14)); m.cyl((R, 0), R, a, b, STEEL if bright else IRON, n=16, axis='x', cap=False); m.sheet((s * 13.7, 0, -R), (s * 13.7, 2 * R, R), w)
            m.box((s * 16 - 1, R - 1.4, -5), (s * 16 + 1, R + 1.4, 5), IRONB, grain='z').box((s * 16 - 1.3, R - 1.8, -1.8), (s * 16 + 1.3, R + 1.8, 1.8), BRASS if bright else IRON)
        m.box((-15, 8, -1.8), (15, 10, 1.8), IRONB, grain='x'); m.done(2.)


def backhead():
    """Rear end of the boiler in the cab: fire door with fire, gauges, water glass, regulator, brake (scale 1.6)."""
    for tag, hot in (('', True), ('_k', False)):
        m = M('rw_backhead' + tag); B = BRASS if hot else IRON; m.box((-15, 0, -3), (15, 22, 0), BLKM, grain='y'); m.cyl((0, 20), 15, -3, .2, BLKM, n=16, axis='z')
        fire = canvas(20, 14); yy, xx = np.mgrid[0:14, 0:20]
        fire[:] = tone('orange', np.clip(2.2 + 3 * noise(xx / 3, yy / 2.4, 3) + yy * .22, 0, 6)) if hot else tone('black', .8 + .5 * noise(xx / 3, yy / 3))
        m.box((-5.6, 4, .2), (5.6, 11.6, .5), IRON).box((-4.8, 4.8, .5), (4.8, 10.8, .8), None, faces='south', paint={'south': fire}, light=15 if hot else 0)
        for s in (-1, 1): m.box((s * 8.4 - 2.8, 4.4, .4), (s * 8.4 + 2.8, 11.2, 1.6), IRONP).box((s * 6.6 - .5, 5, 1.6), (s * 6.6 + .5, 10.6, 2.4), STEEL, grain='y')
        m.box((-14, 1, -.2), (14, 2.4, 4), IRONP, grain='x')
        def dial(v):
            d = canvas(18, 18); disc(d, 9, 9, 9, 9, 'ecc765' if hot else '595f69'); disc(d, 9, 9, 7.4, 7.4, 'f6ecd6'); line(d, 9, 9, 9 + 6 * math.sin(v), 9 - 6 * math.cos(v), '7f1624')
            for a in range(-120, 121, 40): x, y = 9 + 6.2 * math.sin(math.radians(a)), 9 - 6.2 * math.cos(math.radians(a)); d[int(y), int(x)] = rgba('21161a')
            return d
        for x, y, r, v in ((-6.5, 27.5, 3.6, .9), (3.6, 29, 4.4, .3), (10.6, 24, 2.8, -1.2)):
            m.cyl((x, y), r, .2, 2, B, n=16, axis='z'); m.box((x - r * .88, y - r * .88, 1.9), (x + r * .88, y + r * .88, 2.2), None, faces='south', paint={'south': dial(v if hot else -2.1)})
        m.box((-12.6, 14, .4), (-10.6, 24, 1.6), B, grain='y').box((-12.2, 15.4, 1.6), (-11, 22.6, 2), None, faces='south', paint={'south': tone('sky', np.r_[np.full((8, 3), 5.5), np.full((7, 3), 3.)])}, light=3)
        m.cyl((0, 18), 2.4, .2, 3, B, axis='z'); m.rod((0, 18, 3), 'z', -67.5, 13, 1.1, STEEL); m.cyl((12, 19.9), 1.3, 2.2, 3.8, MAHOGANY, axis='z')
        for x, c_ in ((-9, 'red'), (-6, 'blue'), (-3, 'green'), (5, 'yellow'), (8.6, 'red')): m.box((x - .5, 12.6, .2), (x + .5, 13.6, 3), B, grain='z').ring((x, 13.1, 3.2), 1.7, .6, .7, Mat(c_, _paint, .6), axis='z')
        m.box((-14, 32.4, -.6), (14, 33.4, .6), COPPER if hot else IRON, grain='x').box((-13.6, 12, -.4), (-13, 32.6, .6), COPPER if hot else IRON, grain='y').box((13, 22, -.4), (13.6, 32.6, .6), COPPER if hot else IRON, grain='y')
        m.cyl((-3, 1.6), 1.7, 34, 37.5, B); m.box((-3.3, 30, 1.3), (-2.7, 34, 1.9), LINEN, grain='y'); m.done(1.6)
    m = M('rw_reverser')                                                             # long lever in its quadrant, by the driver's seat
    m.box((-1, 0, -8), (1, 1.4, 8), IRON, grain='z')
    for z, h in ((-6, 9), (-3, 11), (0, 12), (3, 11), (6, 9)): m.box((-1.4, h - 1, z - 1.6), (-.8, h + .4, z + 1.6), BRASS)
    m.rod((0, 1, 0), 'x', -22.5, 21, (1, 1.4), STEEL); m.box((-.8, 18.8, -9.4), (.8, 21.4, -7.2), OAK); m.done(1.4)


# ------------------------------------------------------------------ flowers
def _leaves(w, h, seed, dens=.8):
    r = np.random.default_rng(seed); i = canvas(w, h)
    for _ in range(int(w * h * dens / 5)):
        x, y = r.integers(0, w), r.integers(0, h); c = pb.RAMP['leaf'][r.integers(1, 6)]; k = r.integers(0, 3)
        for dx, dy in (((0, 0), (1, 0), (0, 1)), ((0, 0), (-1, 1), (1, 1), (0, 1)), ((0, 0), (0, 1), (0, 2), (1, 1)))[k]:
            if 0 <= x + dx < w and 0 <= y + dy < h: i[y + dy, x + dx] = c
    return i


def _bloom(m, x, y, z, s, col, seed):
    """Little five-petal flower facing south, two crossed plates."""
    p = canvas(7, 7); c = rgba(col)
    for dx, dy in ((3, 0), (0, 2), (6, 2), (1, 5), (5, 5)):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if abs(a) + abs(b) < 2 and 0 <= dy + b < 7 and 0 <= dx + a < 7: p[dy + b, dx + a] = c
    p[3, 3] = p[2, 3] = p[3, 2] = p[3, 4] = rgba('f0b429' if col != 'fcdb45' else '7d4e2c')
    m.box((x - s, y - s, z), (x + s, y + s, z + .3), None, ('z', (0, 22.5, 45)[seed % 3], (x, y, z)) if seed % 3 else None, faces='north south', paint={'south': p, 'north': p})


def garlands():
    """rw_garland: a swag 4.6 units a decimetre long (scale 1: 3 blocks), hanging in a bow; rw_garland_b another; rw_wreath; rw_posy: a hanging bunch."""
    for name, seed, sag in (('rw_garland', 1, 9), ('rw_garland_b', 5, 7)):
        m = M(name); r = np.random.default_rng(seed); n = 12
        for k in range(n):
            t = (k + .5) / n; x = -24 + 48 * t; y = 14 - 4 * sag * t * (1 - t); w = 48 / n / 2 + .8; h = 2.6 + 1.6 * math.sin(math.pi * t)
            sl = 22.5 * round(math.degrees(math.atan(-4 * sag * (1 - 2 * t) / 48)) / 22.5)
            for z, q in ((-1, 0), (1, 1)): m.sheet((x - w, y - h, z), (x + w, y + h, z), _leaves(round(w * 4), round(h * 4), seed * 100 + k * 2 + q), ('z', sl, (x, y, z)) if sl else None)
            m.sheet((x - w, y + .4, -2.4), (x + w, y + .4, 2.4), _leaves(round(w * 4), 10, seed * 90 + k), ('z', sl, (x, y + .4, 0)) if sl else None)
            for q in range(3): _bloom(m, x + r.uniform(-w, w), y + r.uniform(-h * .7, h * .5), 1.4 + q * .25 + .02 * k, r.uniform(1.3, 2.1), FLOWERS[(k * 2 + q * 5 + seed) % 6 if q else 0], k + q)
        for x in (-23, 23): m.box((x - 1, 11, .6), (x + 1, 17, 1.4), REDP, grain='y'); m.rod((x, 12, 1.2), 'z', 180 - (22.5 if x > 0 else -22.5), 7, (1.4, .3), REDP)
        m.done(1.)
    m = M('rw_wreath'); r = np.random.default_rng(3); n = 16
    for k in range(n):
        a = 2 * math.pi * k / n; x, y = 19 * math.cos(a), 20 + 19 * math.sin(a)
        m.sheet((x - 4.6, y - 4.6, .4 + .05 * (k % 4)), (x + 4.6, y + 4.6, .4 + .05 * (k % 4)), _leaves(18, 18, 300 + k, .9)); m.sheet((x - 3.6, y - 3.6, 1.6 + .05 * (k % 3)), (x + 3.6, y + 3.6, 1.6 + .05 * (k % 3)), _leaves(14, 14, 400 + k, .7))
        for q in range(3): _bloom(m, x + r.uniform(-3, 3), y + r.uniform(-3, 3), 2 + q * .3 + .02 * k, r.uniform(1.6, 2.6), FLOWERS[(k + q * 2) % 6 if q else 0], k + q)
    for s in (-1, 1): m.rod((s * 1, 1, 2.6), 'z', 180 - s * 22.5, 14, (2.6, .4), REDP)
    m.box((-4, -1.5, 2.4), (4, 3, 3.6), REDP); m.done(1.)
    m = M('rw_posy'); r = np.random.default_rng(8)
    for k in range(7): y = 20 - k * 2.6; w = 4.6 - k * .5; m.sheet((-w, y - 3, 0), (w, y + 3, 0), _leaves(round(4 * w), 12, 500 + k), ('y', 45 * (k % 2) + 22.5, (0, y, 0)))
    for k in range(16): y = 22 - k * 1.3; w = 4.2 - k * .2; a = k * 2.4; _bloom(m, w * math.cos(a) * .8, y, w * math.sin(a) * .8, 1.9 - k * .05, FLOWERS[k % 6], k)
    m.done(1.)


# ------------------------------------------------------------------ inside the coaches
def _slats(m, x0, x1, y0, z0, z1, mat, n, t=.9):
    for i in range(n): a = z0 + (z1 - z0) * i / n; m.box((x0, y0, a + .2), (x1, y0 + t, a + (z1 - z0) / n - .2), mat, grain='x')


def seats():
    """Back-to-back benches of the third class (rw_bench3, 2 m wide, both sides usable), one-sided (rw_bench3s); plush double seat of the first class (rw_seat1); violet armchair, sofa and footstool of Mr Brown."""
    for name, both in (('rw_bench3', True), ('rw_bench3s', False)):
        m = M(name); W = Mat('pine', _wood, .9, -.2)
        for x in (-15.6, 14): m.box((x, 0, -8 if both else -1), (x + 1.6, 7, 8), Mat('green', _paint, .8), grain='z').box((x, 7, -1.4), (x + 1.6, 19, .4), Mat('green', _paint, .8), grain='y').box((x, 11, .4), (x + 1.6, 12.2, 7), W, grain='z')
        _slats(m, -14, 14, 6.6, .4, 8, W, 4)
        if both:
            _slats(m, -14, 14, 6.6, -9, -1.4, W, 4)
            for x in (-15.6, 14): m.box((x, 11, -8), (x + 1.6, 12.2, -1.4), W, grain='z')
        for y in (9.2, 11.8, 14.4, 17): m.box((-14, y, -.8), (14, y + 1.8, .1), W, grain='x')
        m.box((-16, 18.6, -1.6), (16, 20, .8), Mat('walnut', _wood, .9), grain='x'); m.done(1.)
    m = M('rw_seat1'); P = PLUSHR; W = MAHOGANY
    m.box((-15, 1.6, -5), (15, 5, 7), W, grain='x').box((-14.4, 5, -4), (-.2, 8.6, 7.4), P).box((.2, 5, -4), (14.4, 8.6, 7.4), P)
    m.box((-14.6, 7.6, -7), (14.6, 23, -4), P, grain='x').box((-15.4, 22.6, -7.6), (15.4, 24.4, -3.6), W, grain='x').box((-15.6, 5, -7.6), (-13.8, 24, -3.8), W, grain='y').box((13.8, 5, -7.6), (15.6, 24, -3.8), W, grain='y')
    for x in (-15.4, 14.2): m.box((x, 5, -4), (x + 1.2, 12, 6), W, grain='z').box((x - .3, 12, -4), (x + 1.5, 13.4, 7), P, grain='z')
    for x in (-7.3, 7.3): m.box((x - 4, 15.6, -4.1), (x + 4, 22.8, -3.7), LINEN).box((x - 2.6, 9, -4.2), (x + 2.6, 13.6, -2.6), P, ('x', -22.5, (x, 9, -4)))
    for x in range(-12, 13, 4): m.box((x - .4, 12.6, -4.1), (x + .4, 13.4, -3.6), BRASS)
    for x in (-14, 12.4): m.box((x, 0, 4.6), (x + 1.6, 1.8, 6.4), BRASS).box((x, 0, -6), (x + 1.6, 1.8, -4), BRASS)
    m.done(1.)
    G = pb.GOLD
    def button(m, x0, x1, y0, y1, z, st=3.2):
        for k, y in enumerate(np.arange(y0, y1, st)):
            for x in np.arange(x0 + (k % 2) * st / 2, x1, st): m.box((x - .35, y - .35, z), (x + .35, y + .35, z + .4), G)
    m = M('rw_throne'); V = PLUSHV                                                        # bishop's velvet
    m.box((-7, 1.4, -5), (7, 5, 7), pb.MAHOGANY).box((-6.6, 5, -4), (6.6, 8.8, 7.4), V).box((-7, 8, -7.4), (7, 25, -4), V, grain='y').cyl((0, 24), 5.6, -7.6, -3.8, MAHOGANY, axis='z').cyl((0, 24), 4.2, -3.9, -3.4, V, axis='z')
    for s in (-1, 1): m.box((s * 7.4 - 1.4, 5, -5), (s * 7.4 + 1.4, 12.6, 6.6), V, grain='z').box((s * 7.4 - 1.6, 12.4, -4.6), (s * 7.4 + 1.6, 13.4, 7.4), MAHOGANY, grain='z').cyl((s * 7.4, 13), 1.5, 6.4, 8, G, axis='z').cyl((s * 5.8, 5.6), 1.1, 0, 1.6, G).cyl((s * 5.8, -4), 1.1, 0, 1.6, G).cyl((s * 6.4, -5.8), 1., 25, 28, G)
    button(m, -4.6, 5, 11, 22, -4); m.box((-6.8, 3.6, 7), (6.8, 4.8, 7.6), G, grain='x'); m.done(1.)
    m = M('rw_chaise'); m.box((-20, 1.6, -6), (20, 5, 6), MAHOGANY, grain='x').box((-19.4, 5, -5.4), (19.4, 8.8, 6.4), V, grain='x').box((-20, 8, -7.4), (14, 17, -4.4), V, grain='x').box((-20.4, 16.6, -7.8), (12, 18, -4), MAHOGANY, grain='x')
    m.box((-20, 8.6, -5), (-16, 16.4, 6), V, ('z', 22.5, (-18, 8, 0)), grain='z'); m.box((-14, 8.8, -4), (-7, 12.6, 1), Mat('gold', _cloth, .5, -1), ('x', -22.5, (0, 8.8, -4))).box((-6, 8.8, -4), (1, 12.2, 1), PLUSHR, ('x', -22.5, (0, 8.8, -4)))
    for x in (-18, 18):
        for z in (-4.6, 4.6): m.cyl((x, z), 1.2, 0, 1.8, G)
    button(m, -14, 13, 11, 16, -4.4, 3.6); m.box((-19.8, 3.8, 6), (19.8, 5, 6.6), G, grain='x'); m.done(1.)
    m = M('rw_pouf'); m.cyl((0, 0), 6.4, 1.4, 6, V, n=16).cyl((0, 0), 6.8, 5, 6.2, G, n=16).cyl((0, 0), 5.6, 6, 7.4, V, n=16); [m.cyl((4.4 * a, 4.4 * b), .9, 0, 1.6, G) for a in (-1, 1) for b in (-1, 1)]; m.done(1.)


def rack():
    """Luggage net above the windows, 3 m long, hung on a wall behind (z = -7), with parcels (two versions)."""
    for name, v in (('rw_rack', 0), ('rw_rack_b', 1)):
        m = M(name); net = canvas(96, 20)
        for y in range(20):
            for x in range(96):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0: net[y, x] = rgba('b0894a' if v else 'c4b498')
        m.sheet((-24, 6, -7), (24, 6, 3), net); m.sheet((-24, 6, 3), (24, 9, 3), net[:6]); m.box((-24, 8.6, 2.5), (24, 9.6, 3.5), BRASS, grain='x')
        for x in (-22, 0, 22): m.box((x - .5, 5.4, -7), (x + .5, 6.4, 3), BRASS, grain='z').box((x - .5, 0, -7), (x + .5, 6, -6.2), BRASS, grain='y')
        if v == 0:
            m.box((-21, 6.2, -5.6), (-9, 13.6, 1.4), LEATHER, grain='x').box((-19, 6.1, -5.8), (-17.6, 13.8, 1.6), Mat('black', _leather, .6)).box((-12.6, 6.1, -5.8), (-11.2, 13.8, 1.6), Mat('black', _leather, .6)).cyl((-1, -2), 5, 6.2, 12, Mat('coral', _smooth, .7), n=16).cyl((-1, -2), 5.4, 11, 12.6, Mat('coral', _smooth, .7, -1), n=16)
            m.box((8, 6.2, -5), (20, 11, 1), Mat('blue', _paint, .8), grain='x').box((9, 11, -4), (17, 14.4, 0), STRAW, grain='x')
        else:
            m.box((-22, 6.2, -5), (-12, 11.4, 1), WICKER, grain='x').box((-9, 6.2, -5.4), (3, 12.6, 1), Mat('linen', _cloth, .5, -.4)).box((-4, 12, -3.6), (-1, 15, -.8), Mat('linen', _cloth, .5, -.4)).box((-9.2, 8.6, -5.6), (3.2, 9.4, 1.2), LEATHER, grain='x')
            m.box((8, 6.2, -4), (21, 9.6, 0), Mat('paper', _smooth, .7, -.6), grain='x').box((12, 6.1, -4.2), (12.8, 9.8, .2), LINEN, grain='y').rod((5, 6.6, -1), 'z', -90, 19, 1.3, Mat('black', _cloth, .6, .6))
        m.done(1.)


def fittings():
    """rw_coachlamp hanging brass oil lamp with a white glass; rw_windowblind; rw_telephone wall set; rw_tableset for two in the dining car; rw_champagne; rw_ticketrack; rw_datepress; rw_mailrack; rw_mailbag."""
    m = M('rw_coachlamp'); m.cyl((0, 0), 3, 22, 23, BRASS); m.cyl((0, 0), .7, 13, 22, BRASS); m.cyl((0, 0), 5.8, 11.6, 13, Mat('enamel', _plate, .7), n=16); m.cyl((0, 0), 3.4, 13, 14.6, BRASS)
    g = Mat('gold', lambda c: 5.2 + .6 * np.cos(c.v / 2), 0); m.cyl((0, 0), 3, 5.4, 11.6, g, light=15); m.cyl((0, 0), 2, 4.2, 5.6, g, light=15); m.cyl((0, 0), 3.4, 3, 4.6, BRASS); m.cyl((0, 0), 1.4, 1, 3, BRASS); m.done(1.)
    m = M('rw_telephone'); m.box((-4.6, 0, -5), (4.6, 21, -1), OAK, grain='y').box((-5.4, 20.4, -5.2), (5.4, 21.6, -.4), OAK, grain='x').box((-5.4, -1, -5.2), (5.4, .4, -.4), OAK, grain='x').box((-4, 1, -1), (4, 7, -.6), PAPER)
    m.cyl((0, 12), 1.8, -1, .4, BRASS, axis='z'); m.cyl((0, 12), 1.1, .2, 3.4, IRON, axis='z'); m.cyl((0, 12), 2.1, 3.2, 5, IRON, axis='z')
    for x in (-2.4, 2.4): m.cyl((x, 18), 1.8, -1, 0, BRASS, axis='z')
    m.box((-6.4, 14, -3.6), (-4.6, 14.8, -2.4), BRASS).cyl((-6.8, -3), 1.2, 9, 15, IRON).cyl((-6.8, -3), 1.7, 8, 9.4, IRON); m.box((4.6, 11, -3.4), (7, 12, -2.6), BRASS, grain='x').box((6.4, 8.6, -3.4), (7.2, 11.6, -2.6), BRASS, grain='y').box((6, 7.6, -3.6), (7.8, 8.8, -2.4), EBONY)
    m.box((-7, 2, -3.4), (-6.6, 9, -3), EBONY).box((-7, 1.8, -3.4), (-2, 2.2, -3), EBONY); m.done(1.)
    m = M('rw_tableset'); W = LINEN; m.box((-9, 0, -7.6), (9, 1, 7.6), MAHOGANY, grain='x').box((-9.2, .8, -7.8), (9.2, 1.4, 7.8), W, grain='x').box((-9.2, -3, 7.6), (9.2, 1.2, 7.9), W, grain='x').box((-9.2, -3, -7.9), (9.2, 1.2, -7.6), W, grain='x')
    pl = canvas(20, 20); disc(pl, 10, 10, 9.6, 9.6, 'eff3f4'); disc(pl, 10, 10, 9, 9, 'c93c33'); disc(pl, 10, 10, 8.2, 8.2, 'fafcfb'); disc(pl, 10, 10, 5.4, 5.4, 'dee5ea'); disc(pl, 10, 10, 5, 5, 'fafcfb')
    for s in (-1, 1): m.box((s * 4.6 - 2.8, 1.4, -2.8), (s * 4.6 + 2.8, 1.8, 2.8), None, faces='up', paint={'up': pl}).box((s * 4.6 - .3, 1.4, 3.4), (s * 4.6 + 1.9, 1.7, 3.8), SILVER).box((s * 4.6 - 1.9, 1.4, -4), (s * 4.6 + 1.7, 1.7, -3.6), SILVER)
    m.cyl((0, -4), 1.1, 1.4, 3.6, Mat('sky', _plate, .6), light=2).cyl((0, 5), 1.5, 1.4, 4, Mat('blue', _plate, .7)); _bloom(m, 0, 6.6, 5.2, 1.5, 'e85f7c', 0); _bloom(m, 1.2, 5.4, 5.6, 1.2, 'fafaf9', 1); _bloom(m, -1.2, 5.6, 4.4, 1.3, 'fcdb45', 2)
    m.cyl((0, 0), 1.3, 1.4, 2.4, BRASS).cyl((0, 0), .5, 2.4, 6, BRASS).cyl((0, 0), 2.6, 6, 9.4, Mat('coral', lambda c: 4.4 + .8 * np.cos(c.u), 0), light=14).cyl((0, 0), 1.4, 9.2, 10.6, BRASS); m.done(1.)
    m = M('rw_champagne'); m.cyl((0, 0), 3.6, 0, 6.4, SILVER, n=16).cyl((0, 0), 4.1, 5.8, 6.8, SILVER, n=16); m.box((-4.8, 3.6, -.7), (4.8, 4.6, .7), SILVER)
    m.rod((0, 3, 0), 'z', 22.5, 6.6, 2.4, Mat('green', _plate, .8, -.4)); m.rod((-2.6, 9, 0), 'z', 22.5, 4, 1.3, pb.GOLD)
    for x, z in ((1.6, 1.2), (.6, -2), (2, -.8)): m.box((x - 1, 5.8, z - 1), (x + 1, 7.4, z + 1), Mat('sky', _plate, .8, 1), ('y', 22.5, (x, 6, z)))
    m.done(1.)
    m = M('rw_ticketrack'); m.box((-14, 0, -3), (14, 20, -1), WALNUT, grain='y')
    for k, y in enumerate((1.5, 7.5, 13.5)):
        m.box((-14, y - 1, -1), (14, y, 2), WALNUT, grain='x')
        for q in range(8): x = -12.6 + q * 3.4; c = ('yellow', 'pink', 'sky', 'linen', 'green', 'coral')[(k * 3 + q) % 6]; h = 2.2 + ((q * 7 + k * 5) % 4) * .8; m.box((x, y, -.8), (x + 2.2, y + h, 1.2), Mat(c, lambda c: 3.6 + .9 * (c.iv % 2), .4, .4))
    m.box((-14.4, 19.6, -3.2), (14.4, 21, 2.4), WALNUT, grain='x')
    for x in (-14.4, 13.2): m.box((x, 0, -3), (x + 1.2, 20, 2.2), WALNUT, grain='y')
    m.done(1.)
    m = M('rw_datepress'); m.box((-3, 0, -5), (3, 1.4, 5), IRON, grain='z').box((-1.6, 1.4, -4), (1.6, 8, -1.6), IRON, grain='y').box((-1.6, 6.6, -4), (1.6, 9, 4), IRON, grain='z').cyl((0, 2.6), 1.2, 2.2, 6.8, BRASS); m.rod((0, 8.6, -2), 'x', 67.5, 9, 1.1, STEEL); m.cyl((0, 6), 1.6, 11, 13, EBONY).box((-1.4, 1.4, 1.4), (1.6, 1.6, 4), PAPER); m.done(1.)
    m = M('rw_mailrack'); m.box((-24, 0, -4), (24, 38, -3), PINE, grain='x'); r = np.random.default_rng(4)
    for i in range(9): m.box((-24 + i * 5.9, 0, -3), (-23.2 + i * 5.9, 38, 3), OAK, grain='y')
    for k in range(7): y = k * 6.2; m.box((-24, y, -3), (24, y + .8, 3), OAK, grain='x')
    for i in range(8):
        for k in range(6):
            if r.random() < .16: continue
            x, y = -22.8 + i * 5.9, .8 + k * 6.2; w = r.uniform(2, 4.6)
            for q in range(int(r.integers(1, 5))): h = r.uniform(2, 4.4); a = x + q * w / 4; m.box((a, y, -2.4), (a + .7, y + h, r.uniform(.6, 2.2)), Mat(('paper', 'linen', 'white', 'sky', 'pink')[int(r.integers(0, 5))], _smooth, .5))
    m.box((-24.4, 37.6, -4.2), (24.4, 39.4, 3.6), OAK, grain='x'); m.done(1.)
    for name, c in (('rw_mailbag', 'linen'), ('rw_mailbag_b', 'olive')):
        m = M(name); K = Mat(c, _cloth, .6, -.6 if c == 'linen' else .9)
        for y0, y1, r_ in ((0, 2, 5.6), (2, 7, 6.6), (7, 11, 6), (11, 14, 4.4), (14, 15.4, 2.4), (15.4, 18, 3.6)): m.cyl((0, 0), r_, y0, y1, K)
        m.cyl((0, 0), 2.8, 13.8, 15.2, LEATHER); t = canvas(40, 23); paste(t, HORN, 13, 1); latin(t, None, 21, 'CORREO', '7f1624', 'game', 1); es.picture(name, '邮政'); m.box((-5, 4.4, 6.7), (5, 10.2, 6.8), None, faces='south', paint={'south': t}); m.done(1.)


# ------------------------------------------------------------------ station gear
def signal():
    """rw_levers: frame of eight points and signal levers; rw_arm: red semaphore arm 1.9 m long with its spectacle, pivot at the origin (points west); rw_clock: double-faced platform clock at eleven on a bracket (hangs); rw_bell: station bell."""
    m = M('rw_levers'); m.box((-24, 0, -6), (24, 3, 6), IRONB, grain='x').box((-24, 3, -5), (24, 6, 5), IRONP, grain='x')
    for i, (c, a) in enumerate((('red', -22.5), ('red', -22.5), ('blue', 22.5), ('black', -22.5), ('yellow', -22.5), ('red', 22.5), ('green', -22.5), ('white', -22.5))):
        x = -20.4 + i * 5.8; m.rod((x, 4, 0), 'x', a, 24, (1.8, 1), Mat(c, _paint, .8)); e = m.rod((x, 4, 0), 'x', a, 30, (1.1, .9), STEEL); m.box((x - 1.4, 1, 5.8), (x + 1.4, 3, 6.2), BRASS); m.box((x - .5, 5, -4.6), (x + .5, 6.6, 4.6), BRASS, grain='z')
        m.rod((x + 1.2, 18, -6 if a < 0 else 6), 'x', a, 7, (.4, .4), STEEL)
    m.done(1.)
    m = M('rw_arm'); i = canvas(56, 12); i[:] = rgba('c93c33'); i[1] = rgba('e0603f'); i[-2:] = rgba('7f1624'); i[:, 8:13] = rgba('fafaf9'); i[:, 0] = rgba('7f1624'); b = canvas(56, 12); b[:] = rgba('eef1f4'); b[-2:] = rgba('a3aec6'); b[:, 43:48] = rgba('16161c')
    m.box((-30, -3, -.5), (-2, 3, .5), REDP, paint={'south': i, 'north': b}).cyl((0, 0), 2.2, -1.4, 1.4, IRON, axis='z').box((-2.4, -1.6, -.4), (6, 1.6, .4), IRON)
    for y, c, l in ((3.4, 'red', 15), (-3.6, 'green', 6)): m.cyl((7, y), 3.4, -.6, .6, IRON, axis='z').cyl((7, y), 2.6, -.8, .8, Mat(c, _smooth, 0, 1.4), axis='z', light=l)
    m.done(1.)
    f = canvas(56, 56); disc(f, 28, 28, 28, 28, 'd2a03f'); disc(f, 28, 28, 26, 26, 'fafaf9'); [line(f, 28 + 21 * math.sin(a), 28 - 21 * math.cos(a), 28 + 25 * math.sin(a), 28 - 25 * math.cos(a), '21161a', 2) for a in np.arange(12) * math.pi / 6]
    for a, L, w in ((330, 14, 3), (0, 21, 2)): line(f, 28, 28, 28 + L * math.sin(math.radians(a)), 28 - L * math.cos(math.radians(a)), '1a1a24', w)
    disc(f, 28, 28, 2.6, 2.6, 'c93c33'); m = M('rw_clock')
    m.cyl((0, 14), 14, -2.4, 2.4, Mat('green', _paint, .8), n=16, axis='z', cap=False); m.cyl((0, 14), 14.6, -1, 1, BRASS, n=16, axis='z', cap=False)
    m.box((-14, 0, 2.3), (14, 28, 2.5), None, faces='south', paint={'south': f}, light=7).box((-14, 0, -2.5), (14, 28, -2.3), None, faces='north', paint={'north': f}, light=7).box((-1, 28, -1), (1, 36, 1), IRON, grain='y').box((-5, 28, -1.4), (5, 30, 1.4), IRON).box((-4, 35, -4), (4, 36, 4), IRON); m.done(1.)
    m = M('rw_bell'); m.box((-1.4, 13, -9), (1.4, 15, -1), IRON, grain='z').box((-2.4, 6, -9), (2.4, 18, -8), IRON, grain='y'); m.rod((0, 7, -8), 'x', 45, 8, 1.2, IRON); m.cyl((0, 0), 6, 0, 1.6, BRASS, n=16).cyl((0, 0), 5, 1.4, 4, BRASS, n=16).cyl((0, 0), 4, 4, 8.6, BRASS, n=16).cyl((0, 0), 2.4, 8.4, 10.6, BRASS).cyl((0, 0), .8, 10.6, 13.4, IRON).cyl((0, 0), 1.4, -2.4, 0, IRON).box((-.3, -12, -.3), (.3, -2, .3), LINEN, grain='y').cyl((0, 0), 1, -13.4, -11.6, REDP); m.done(1.)


def _board(name, w, h, d, draw, frame, back='173c2a', t=1.4, light=0, both=False, scale=1.):
    """Lettered enamel or wooden board, w x h units, d texels per unit; stands on y = 0, face to the south."""
    m = M(name); i = canvas(round(w * d), round(h * d), back, 255); draw(i); p = {'south': i}
    if both: p['north'] = i
    m.box((-w / 2, 0, -t / 2), (w / 2, h, t / 2), frame, paint=p, light=light)
    for x in (-w / 2, w / 2): m.box((x - .7, -.7, -t / 2 - .3), (x + .7, h + .7, t / 2 + .3), frame, grain='y')
    for y in (-.4, h): m.box((-w / 2, y - .3, -t / 2 - .3), (w / 2, y + .7, t / 2 + .3), frame, grain='x')
    m.done(scale)


def boards():
    """rw_name: station name MACONDO (3 m, two sides); rw_timetable; rw_decree torn paper of decree no. 4; rw_telegram; rw_rules; rw_sign_*: small enamel plates; rw_logbook open log of the track walker; rw_km_*: figures of the kilometre posts."""
    small = lambda i, x, y, t, c, **k: latin(i, x, y, t, c, 'game', 1, **k)
    def name(i):
        i[3:5, 3:-3] = i[-5:-3, 3:-3] = i[3:-3, 3:5] = i[3:-3, -5:-3] = rgba('f6ecd6'); latin(i, None, 45, 'MACONDO', 'fdf8e8', 'ROCCB___.TTF', 49, '08140e', deep=2)
        for x, a, b in ((42, 'ALTITUD', 'se ignora'), (112, 'AL MAR', 'siga sentado'), (185, 'HABITANTES', 'ver lápidas')): small(i, x, 59, a, 'a9b48c', at='m'); small(i, x, 70, b, 'f0dfba', at='m')
    _board(es.picture('rw_name', '马孔多\n海拔 不详　距海 坐到终点　人口 见碑'), 46, 15.6, 5, name, WALNUT, '1d4a34', both=True)
    def tt(i):
        i[2:-2, 2:-2] = rgba('16161c'); latin(i, None, 23, 'HORARIO', 'fcdb45', 'ROCCB___.TTF', 22, '3a2a08'); line(i, 5, 29, 90, 29, 'd8bf9a')
        for k, (a, b) in enumerate((('lunes', '—'), ('martes', '—'), ('miércoles', '11:00'), ('jueves', '—'), ('viernes', 'ni hablar'), ('sábado', '—'), ('domingo', 'misa'))): y = 43 + k * 13; c = 'fcdb45' if k == 2 else 'c93c33' if k == 4 else '95958f'; small(i, 6, y, a, 'fdf8e8'); small(i, 91, y, b, c, at='r') if b != '—' else line(i, 81, y - 4, 90, y - 4, c)
        line(i, 5, 127, 90, 127, 'd8bf9a'); small(i, None, 140, 'Hasta 8 meses', 'd9c5a0'); small(i, None, 151, 'no es retraso', 'd9c5a0')
    _board(es.picture('rw_timetable', '列车时刻\n星期三 11:00　星期五 不谈　星期日 礼拜\n晚点八个月以内 不算晚点'), 24, 40, 4, tt, WALNUT, '573a20')
    # decree: 80 words, three articles, the lower corner torn away
    i = canvas(96, 132, 'eadabb', 255); yy, xx = np.mgrid[0:132, 0:96]; i[:] = tone('paper', 4.4 + .8 * noise(xx / 16, yy / 16) - 1.2 * (noise(xx / 9, yy / 11, 5) > .7)); latin(i, None, 22, 'DECRETO', '21161a', 'ROCCB___.TTF', 21, 'c0a882'); small(i, None, 34, 'NÚMERO CUATRO', '21161a'); line(i, 8, 38, 88, 38, '21161a')
    for k, t in enumerate(('Art. 1. El que se', 'junta es bandido.', 'Art. 2. La tropa', 'puede disparar.', 'Art. 3. Son 80', 'palabras. No se', 'explica más.')): small(i, 6, 50 + k * 10, t, '34241f')
    small(i, 10, 127, 'Gral. Carlos Cortés', '7f1624'); q = (xx * .9 + (yy - 60) * .75 + 7 * noise(xx / 7, yy / 7, 9)) > 122; i[q] = 0; q2 = (xx + (131 - yy) + 5 * noise(xx / 5, yy / 5, 2)) < 16; i[q2] = 0; i[(noise(xx / 5, yy / 5, 7) > .86) & (yy < 60)] = 0
    bk = tone('paper', 3.4 + .8 * noise(xx / 9, yy / 9)); bk[i[..., 3] == 0] = 0; m = M(es.picture('rw_decree', '第四号令\n第一条 聚众者即为歹徒。 第二条 军队可以开枪。 第三条 本令共八十字，不另行解释。 卡洛斯·科尔……')); m.box((-8, 0, 0), (8, 22, .14), PAPER, faces='north south', paint={'south': i, 'north': bk[:, ::-1]})
    for x, y in ((-6.8, 20.8), (6.8, 20.9), (-7, 11)): m.box((x - .35, y - .35, .05), (x + .35, y + .35, .6), IRON)
    m.box((3.4, 1.6, .2), (8, 5.6, .5), PAPER, ('z', 22.5, (4, 3, 0))); m.done(1.)
    i = canvas(120, 84, 'f5ebd2', 255); i[:3] = i[-3:] = rgba('c93c33'); latin(i, None, 19, 'TELEGRAMA', '7f1624', 'courbd.ttf', 18); line(i, 6, 24, 113, 24, '8a4030')
    for k, t in enumerate(('Al Supremo Gobierno:', 'En las calles, nada.', 'Todos están en casa.', 'Llueve mucho. Ruego', 'no preguntar más.')): small(i, 7, 36 + k * 10, t, '34241f')
    m = M(es.picture('rw_telegram', '电报\n致：最高政府 街上什么事也没有。 人都回家了。雨很大。 请勿再发电询问。')); m.box((-10, 0, -7), (10, .3, 7), PAPER, paint={'up': i}); m.done(1.)
    def rules(i):
        i[1:4, 1:-1] = i[-4:-1, 1:-1] = rgba('22427d'); latin(i, None, 23, 'SEÑOR VIAJERO', '22427d', 'ROCCB___.TTF', 18); line(i, 8, 28, 131, 28, '22427d')
        for k, (n, a, b) in enumerate((('1.', 'La gallina viva', 'paga medio pasaje.'), ('2.', 'No arrime hielo', 'al coche de primera.'), ('3.', 'Las profecías,', 'fuera de la estación.'), ('4.', 'No arroje parientes', 'por la ventanilla.'))): y = 42 + k * 24; small(i, 7, y, n, 'a82429'); small(i, 18, y, a, '262632'); small(i, 18, y + 10, b, '262632')
    _board(es.picture('rw_rules', '旅客须知\n一、活鸡须买半票 二、冰块不得靠近头等车 三、预言请在站外 四、不得向窗外抛掷亲属'), 28, 27, 5, rules, OAK, 'fafcfb')
    for n, rows, zh, bg, fg, w in (('office', ('JEFE DE', 'ESTACIÓN'), '站长室', '22427d', 'fafaf9', 14), ('telegraph', ('TELÉGRAFO',), '电报房', '22427d', 'fafaf9', 16), ('tickets', ('TAQUILLA',), '售票处', '22427d', 'fafaf9', 15), ('luggage', ('EQUIPAJES',), '行李房', '22427d', 'fafaf9', 16), ('lamps', ('FAROLES',), '灯房', '22427d', 'fafaf9', 13),
                                   ('first', ('SALA DE ESPERA', 'PRIMERA'), '头等候车', '7f1624', 'fcdb45', 18), ('third', ('SALA DE ESPERA', 'GENERAL'), '普通候车', '235636', 'fafaf9', 18), ('lost', ('OBJETOS', 'PERDIDOS'), '失物招领', '16161c', 'fcdb45', 18), ('c1', ('PRIMERA',), '头等', '7f1624', 'fcdb45', 13), ('c3', ('TERCERA',), '三等', '235636', 'fafaf9', 13),
                                   ('dine', ('COMEDOR',), '餐车', '6d182c', 'fcdb45', 14), ('mail', ('CORREO',), '邮车', '22427d', 'fafaf9', 12), ('goods', ('BODEGA',), '货栈', '573a20', 'f5ebd2', 12), ('halt', ('APEADERO', 'LA CIÉNAGA'), '沼泽小站', '235636', 'fafaf9', 18), ('end', ('FIN',), '终点', '235636', 'fafaf9', 10),
                                   ('quiet', ('DE NOCHE', 'NO HAY TREN'), '夜间无车', '16161c', 'c4b498', 18), ('walker', ('GUARDAVÍA',), '巡道工', '573a20', 'f5ebd2', 14), ('boat', ('AL CONVENTO', 'HAGA TRANSBORDO A LANCHA'), '去修道院请换船', 'fafaf9', '22427d', 31)):
        def dr(i, rows=rows, fg=fg, n=n):
            i[1:3, 1:-1] = i[-3:-1, 1:-1] = i[1:-1, 1:3] = i[1:-1, -3:-1] = rgba(fg)
            if len(rows) == 1: latin(i, None, 22, rows[0], fg, *(('ROCKEB.TTF', 17, None, 'm', 1) if n == 'end' else ('ROCCB___.TTF', 13 if n == 'walker' else 17)))
            elif n == 'boat': latin(i, None, 17, rows[0], fg, 'ROCCB___.TTF', 17, gap=1); small(i, None, 27, rows[1], fg)
            else: small(i, None, 12, rows[0], fg, gap=0 if len(rows[0]) > 12 else 1); latin(i, None, 28, rows[1], fg, 'ROCCB___.TTF', {'office': 14, 'quiet': 15}.get(n, 16))
        _board(es.picture('rw_sign_' + n, zh), w, 5.4, 6, dr, IRON, bg, t=.7)
    def stop(i): i[1:3, 1:-1] = i[-3:-1, 1:-1] = i[1:-1, 1:3] = i[1:-1, -3:-1] = rgba('a82429'); latin(i, None, 28, 'PARE', 'a82429', 'ROCKEB.TTF', 29); latin(i, None, 50, 'MIRE · OIGA', '16161c', 'ROCCB___.TTF', 18)
    _board(es.picture('rw_sign_stop', '停 看 听'), 18, 9.4, 6, stop, IRON, 'fafaf9', t=.7)
    for k in (0, 3, 8, 12, 200, 408, 3408):
        m = M(f'rw_km_{k}'); i = canvas(40, 40, 'eef1f4', 255); i[:9] = rgba('16161c'); small(i, None, 8, 'KM', 'eef1f4', gap=1) if k != 3408 else None; latin(i, None, 31, str(k), '16161c', 'arialbd.ttf', 18 if k < 1000 else 16); m.box((-5, 0, -.3), (5, 10, .3), Mat('enamel', _plate, .8), paint={'south': i, 'north': i}); m.done(1.)
        k == 3408 or es.picture(f'rw_km_{k}', f'{k} 公里')
    i = canvas(150, 92, 'f5ebd2', 255); i[:, 74:76] = rgba('c0a882'); i[:, :2] = i[:, -2:] = rgba('a08763'); small(i, 6, 14, 'Diario de vía', '7f1624'); line(i, 6, 17, 68, 17, 'c0a882')
    for k, t in enumerate(('Noche seca.', 'Trenes: no.', 'Luces: no.', 'Unos 200', 'vagones.')): small(i, 6, 30 + k * 12, t, '34241f')
    for k, t in enumerate(('3 máquinas.', 'Un cuarto', 'de hora.', 'No ladraron.', 'Di parte.', 'Dicen que no.', 'A dormir.')): small(i, 81, 14 + k * 12, t, '34241f')
    m = M(es.picture('rw_logbook', '巡道日志\n夜，无雨。过车：无。灯：无。约二百节。车头：三个。过了一刻钟。狗没有叫。已向上级报告，上级说没有。睡了。')); m.box((-10, 0, -6.4), (10, .6, 6.4), LEATHER).box((-9.6, .6, -6), (9.6, 1.6, 6), PAPER, paint={'up': i}); m.cyl((.1, 2.1), .4, -5, 6, REDP, axis='z'); m.done(1.)


def odds():
    """rw_shoe child's lost shoe; rw_sandbags a crescent of sandbags; rw_bundle long wrapped bundle tied with cord; rw_bundles a stack of them; rw_handcar pump trolley; rw_fritterpan; rw_coal heap; rw_spare tools of the track gang; rw_washtub; rw_ticket punch; rw_points lever stand; rw_ribs."""
    m = M('rw_shoe'); K = Mat('red', _leather, .8, -.2); m.box((-2, 0, -4.4), (2, .8, 4.6), LEATHER, grain='z').box((-1.8, .8, -4.2), (1.8, 4, -1.6), K).box((-1.8, .8, -1.6), (1.8, 2.4, 2), K).box((-1.9, .8, 1.6), (1.9, 2.6, 4.4), K).box((-1.2, 1.6, -3.6), (1.2, 4.02, -2), flat('21161a'), faces='up').box((-2, 2.2, -.6), (2, 3, .4), K, grain='x').box((1.8, 2.2, -.4), (2.2, 2.9, .2), BRASS); m.done(1.)
    B = Mat('linen', _cloth, .6, -1.3)
    m = M('rw_sandbags')
    for k in range(4):
        n = 5 - k // 2
        for q in range(n):
            a = -100 + 200 * (q + (.5 if k % 2 else .0) + .25) / n; r = 17.5 - k * .5; x, z = r * math.sin(math.radians(a)), r * math.cos(math.radians(a)) - 7; an = 22.5 * round(a / 22.5)
            m.box((x - 5.2, k * 3.5, z - 3), (x + 5.2, k * 3.5 + 3.8, z + 3), B, ('y', an, (x, 0, z)) if an else None, grain='x', lift=(q * 3 % 4) * .22 - .4).box((x - 6.2, k * 3.5 + 1.2, z - 1.6), (x + 6.2, k * 3.5 + 2.6, z + 1.6), B, ('y', an, (x, 0, z)) if an else None, grain='x')
    m.done(1.)
    m = M('rw_bundle'); W = CANVASB
    m.cyl((0, 4.2), 4.2, -21, 21, W, axis='z'); m.cyl((0, 4), 3.2, -23.6, -20.6, W, axis='z'); m.cyl((0, 4), 3, 20.6, 23.6, W, axis='z')
    for z in (-19, -9, 1, 11, 19): m.cyl((0, 4.2), 4.6, z - .5, z + .5, Mat('straw', _cloth, .5, -.6), axis='z', cap=False)
    m.done(1.)
    m = M('rw_bundles'); r = np.random.default_rng(2)
    for k, xs in enumerate(((-19, -9.5, 0, 9.5, 19), (-14, -4.6, 4.8, 14.4), (-9.6, .2, 9.8), (-4, 5.4))):
        for x in xs:
            y = 4.4 + k * 7.9; z = r.uniform(-2, 2); K = Mat(('olive', 'linen', 'leaf')[int(r.integers(0, 3))], _cloth, .6, (.5, -2.2, -1.4)[0 if k % 2 else 1]); m.cyl((x, y), 4.5, z - 21, z + 21, CANVASB if r.random() < .6 else Mat('linen', _cloth, .6, -2.4), axis='z')
            for q in (-14, 0, 14): m.cyl((x, y), 4.8, z + q - .5, z + q + .5, Mat('straw', _cloth, .5, -1.4), axis='z', cap=False)
    m.done(1.)
    m = M('rw_handcar'); W = OAK
    m.box((-11, 8, -20), (11, 9.6, 20), W, grain='z')
    for x in (-10, 10): m.box((x - 1, 6, -20), (x + 1, 8, 20), IRONB, grain='z')
    w = _spokes(24, 8, .26, .74, 'iron', 1.6)
    for z in (-12, 12):
        m.cyl((5, z), .7, -13, 13, IRON, axis='x')
        for s in (-1, 1): a, b = sorted((s * 11.6, s * 13)); m.cyl((5, z), 4, a, b, STEEL, axis='x', cap=False); m.sheet((s * 12.6, 1, z - 4), (s * 12.6, 9, z + 4), w)
    for x in (-3, 3): m.rod((x, 9.6, -5), 'x', 22.5, 17, 1.6, W); m.rod((x, 9.6, 5.8), 'x', -22.5, 16, 1.6, W)
    m.box((-5, 23.6, -.2), (5, 25.4, 1.6), IRON, grain='x'); m.box((-1, 24, -22), (1, 26, 22), REDP, grain='z')
    for z in (-21.6, 21.6): m.box((-9, 24.4, z - .8), (9, 26, z + .8), W, grain='x')
    m.box((7, 9.6, -18), (10.4, 12.4, -8), IRON).box((-10, 9.6, 8), (-4, 14, 14), WICKER); m.done(1.)
    m = M('rw_fritterpan'); m.cyl((0, 0), 8, 0, 3, IRON, n=16).cyl((0, 0), 7.2, 2.4, 3.1, Mat('gold', _smooth, 0, -1.4), n=16); [m.ring((x, 3.4, z), 2.1, 1, 1.1, Mat('orange', _smooth, .7, -.4)) for x, z in ((-3.4, 2), (3, 3), (0, -3.4), (4.4, -2.4), (-4.4, -2.8))]; m.box((8, 1.6, -.6), (17, 2.6, .6), IRON, grain='x'); m.done(1.)
    m = M('rw_coalheap'); r = np.random.default_rng(6)
    for _ in range(60): a, q = r.uniform(0, 6.3), r.uniform(0, 1) ** .6 * 19; x, z = q * math.cos(a), q * math.sin(a); h = max(0, 13 - q * .62); s = r.uniform(1.6, 3.6); m.box((x - s, max(0, h - s), z - s), (x + s, h + s * .8, z + s), COAL, ('y', float(r.choice([0, 22.5, 45, -22.5])), (x, h, z)))
    m.done(1.)
    m = M('rw_tools'); [m.rod((x, 0, 0), 'z', a, 26, 1.1, OAK) for x, a in ((-8, -22.5), (0, 0), (8, 22.5))]; m.box((-1, 24, -5.4), (1, 26, 5.4), IRON, grain='z'); m.box((-4.4, 0, 2), (4.4, 1.2, 6), IRONP); m.done(1.)
    m = M('rw_washtub'); W = Mat('oak', _wood, .9, -.3); m.ring((0, 5, 0), 12, 1.6, 10, W, n=16).cyl((0, 0), 10.6, 0, 1, W, n=16); [m.ring((0, y, 0), 12.4, .5, 1, IRON, n=16) for y in (1.6, 8.4)]; m.cyl((0, 0), 10.4, 7, 8, Mat('sky', _plate, 0, 1), n=16)
    [m.box((x - s, 7.8, z - s), (x + s, 8.4 + s * .5, z + s), WHITE, ('y', 22.5 * k, (x, 8, z))) for k, (x, z, s) in enumerate(((-4, 3, 2.6), (3, -4, 3.2), (5, 4, 1.8), (-5, -5, 2)))]; m.box((-1, 3, -9), (9, 16, -7.4), OAK, ('x', -22.5, (0, 3, -9))); [m.box((0, y, -8), (8, y + .7, -6.9), OAK, ('x', -22.5, (0, 3, -9)), grain='x') for y in (6, 8, 10, 12)]; m.done(1.)
    m = M('rw_points'); m.box((-6, 0, -4), (6, 1.4, 4), OAK, grain='x').box((-2.4, 1.4, -2.4), (2.4, 6, 2.4), IRONB); m.rod((0, 5, 0), 'z', 45, 15, 1.2, IRON); m.cyl((-11.6, 0), 2.6, 12, 17, IRON); m.cyl((0, 0), .8, 6, 27, IRON); m.cyl((0, 0), 3.4, 20, 26, BLK); m.cyl((0, 23), 2.4, 3, 4.2, Mat('gold', _smooth, 0, 1), axis='z', light=14); m.box((-4.6, 27, -.3), (4.6, 33, .3), Mat('enamel', _plate, .8)).box((-1, 28, .3), (1, 32, .5), REDP); m.done(1.)
    m = M('rw_hats'); r = np.random.default_rng(9)                                      # heap of ownerless hats
    for k in range(17):
        x, z = r.uniform(-12, 12), r.uniform(-7, 7); y = max(0, 9 - math.hypot(x / 1.6, z) * 1.3) + (k % 3); s = STRAW if k % 3 else Mat('grey', _cloth, .6, .4 if k % 2 else -1.5); a = float(r.choice([0, 22.5, -22.5])); i = m.n(); m.cyl((x, z), 5.2, y, y + .8, s).cyl((x, z), 2.9, y + .8, y + 3.6, s).cyl((x, z), 3.05, y + .8, y + 1.8, flat(('7f1624', '16161c', '22427d')[k % 3]))
    m.done(1.)


def more():
    """rw_ham; rw_laundry basket of other people's clothes; rw_folded pile of ironed shirts; rw_valance fretwork under the canopy (3 m); rw_sea name board of the last station; rw_shells swept heap of brass; rw_ammo empty box; rw_works back of the station clock; rw_shoebox shoe-shine box."""
    m = M('rw_ham'); H = Mat('mahogany', _leather, .7, .6); m.box((-3.2, 5, -2.6), (3.2, 12, 2.6), H).box((-2.6, 2.4, -2.2), (2.6, 5, 2.2), H).box((-2.2, 12, -1.9), (2.2, 15, 1.9), H).box((-1.6, .8, -1.4), (1.6, 2.4, 1.4), Mat('pink', _smooth, .4, .4)).box((-.7, 15, -.7), (.7, 19, .7), Mat('ivory', _smooth, .7)).box((-2.4, 8, 2.6), (.6, 11, 2.75), PAPER, faces='south').box((-.25, 18.4, -.25), (.25, 26, .25), Mat('straw', _cloth, .5)); m.done(1.)
    m = M('rw_laundry'); W = WICKER; m.cyl((0, 0), 8.4, 0, 9, W, n=16); m.ring((0, 9.4, 0), 9.2, 1.4, 1.4, W, n=16); r = np.random.default_rng(4)
    for k, (x, z, s, q) in enumerate(((-3, 2, 5, WHITE), (3.4, -2, 4.6, LINEN), (1, 4, 4, SKY), (-2, -4, 4.2, WHITE), (0, 0, 4.4, PINK), (4.6, 3.6, 3, WHITE))): h = 9.4 + (k % 3) * 1.2; m.box((x - s, h - 3, z - s * .8), (x + s, h + 1.6, z + s * .8), q, ('y', 22.5 * (k % 4 - 1), (x, h, z)), k=k * 5.1)
    m.box((6, 4, -3), (9.6, 10.6, 2.4), WHITE, ('z', -22.5, (7, 10, 0)), grain='y').box((-9.4, 6, -1), (-6, 10.8, 3.6), SKY, ('z', 22.5, (-7, 10, 0)), grain='y').box((9, 1.4, -2.6), (9.8, 5, 2), WHITE, grain='y'); m.done(1.)
    m = M('rw_folded')
    for k in range(9): q = (WHITE, LINEN, WHITE, SKY, WHITE, WHITE, PINK, LINEN, WHITE)[k]; o = ((k * 7) % 5 - 2) * .16; m.box((-6 + o, k * 1.25, -4.4 - o), (6 + o, k * 1.25 + 1.15, 4.4 - o), q, k=k * 3.3); m.box((-1.4 + o, k * 1.25 + .2, 4.4 - o), (1.4 + o, k * 1.25 + .9, 4.55 - o), flat('fdf8e8'), faces='south')
    m.box((-1.3, 11.2, -3.4), (1.3, 12.2, 3.6), WHITE, grain='z'); m.done(1.)
    m = M('rw_valance'); i = canvas(192, 28); c = rgba('f1ead8'); g = rgba('c9bda0')
    for x in range(192):
        u = x % 16; d = int(16 + 10 * (1 - abs(u - 7.5) / 8) ** .8); i[0:d, x] = c; i[d - 2:d, x] = g; i[0:2, x] = g; i[5, x] = g
        if 5 <= u <= 10: i[12:16, x] = 0
        if u in (6, 7, 8, 9): i[11, x] = i[16, x] = 0
        if u in (0, 15): i[9:12, x] = 0
    m.sheet((-24, 0, 0), (24, 7, 0), i); m.box((-24, 6.4, -.6), (24, 7.6, .6), CRIMSON, grain='x'); m.done(1.)
    def sea(i):
        h, w = i.shape[:2]; i[2:4, 2:-2] = i[-4:-2, 2:-2] = i[2:-2, 2:4] = i[2:-2, -4:-2] = rgba('f6ecd6'); latin(i, None, 28, 'EL MAR', 'fdf8e8', 'ROCCB___.TTF', 29, '08140e'); [latin(i, None, y, t, 'd9c5a0', 'game', 1) for y, t in ((38, 'FIN DE LA LÍNEA'), (48, 'Bájense todos'))]
        r = noise(np.mgrid[0:h, 0:w][1] / 9, np.mgrid[0:h, 0:w][0] / 7, 4); r[6:50, w // 2 - 50:w // 2 + 50] -= 2; i[r > .74] = rgba('6b3a1f'); i[(r > .66) & (r <= .74)] = rgba('33503f')
    _board(es.picture('rw_sea', '海\n终点　请全体下车'), 30, 15.6, 4, sea, WALNUT, '1d4a34', both=True)
    m = M('rw_shells'); r = np.random.default_rng(8)
    for k in range(70): a, q = r.uniform(0, 6.3), r.uniform(0, 1) ** .7 * 8; x, z = q * math.cos(a), q * math.sin(a); h = max(0, 4.4 - q * .62) * r.uniform(.4, 1); m.box((x - .45, h, z - 1.5), (x + .45, h + .9, z + 1.5), BRASS if k % 5 else COPPER, ('y', float(r.choice([0, 22.5, 45, -22.5, -45])), (x, h, z)))
    m.done(1.)
    m = M('rw_ammo'); G = Mat('olive', _wood, .9, .6); i = canvas(56, 24, '3a402a', 255); i[:] = tone('olive', 3.2 + .6 * noise(np.mgrid[0:24, 0:56][1] / 9, np.mgrid[0:24, 0:56][0] / 2)); latin(i, None, 18, 'VACÍA', 'd8cdb0', 'STENCIL.TTF', 16); es.picture('rw_ammo', '空箱')
    m.box((-7, 0, -4), (7, 1, 4), G).box((-7, 1, 3.2), (7, 7, 4), G, paint={'south': i}).box((-7, 1, -4), (7, 7, -3.2), G).box((-7, 1, -3.2), (-6.2, 7, 3.2), G).box((6.2, 1, -3.2), (7, 7, 3.2), G); m.box((-7, 7, -4.6), (7, 14.4, -3.8), G, ('x', -22.5, (0, 7, -4)), grain='x')
    for x in (-7.4, 7.4): m.box((x - .3, 3.6, -2), (x + .3, 4.4, 2), STRAW, grain='z')
    m.done(1.)
    m = M('rw_works'); w1, w2 = _spokes(48, 8, .1, .8, 'brass', 1.6), _spokes(40, 6, .16, .7, 'copper', 1.6)
    for x in (-13, 13): m.box((x - 1, -12, -3), (x + 1, 15, 3), IRONB, grain='y')
    for y in (-11, 14): m.box((-13, y - 1, -3), (13, y + 1, 3), IRONB, grain='x')
    for x, y, r_, w, z in ((0, 0, 9, w1, 0), (8, 8.6, 5, w2, 1), (-8.6, 6.4, 5.4, w2, -1), (6.4, -7.4, 4.4, w1, 1.6)):
        m.sheet((x - r_, y - r_, z), (x + r_, y + r_, z), w); m.cyl((x, y), 1, -4, 4, BRASS, axis='z')
        for k in range(12): a = k * math.pi / 6; m.box((x + r_ * math.cos(a) - .7, y + r_ * math.sin(a) - .7, z - .5), (x + r_ * math.cos(a) + .7, y + r_ * math.sin(a) + .7, z + .5), BRASS if w is w1 else COPPER)
    m.box((-.4, -30, 1.8), (.4, 0, 2.6), BRASS, grain='y'); m.cyl((0, -31), 3.6, 1.4, 3, BRASS, axis='z', n=16)
    for x, y in ((-7, -24), (-10, -18)): m.box((x - .2, y, -2), (x + .2, 0, -1.6), STRAW, grain='y'); m.cyl((x, -1.8), 1.7, y - 7, y, IRON)
    m.done(1.)
    for nm, K, t, zh in (('rw_table', PINE, 'FRITOS 2 ctvs.', '炸糕 两分'), ('rw_table_b', Mat('green', _wood, .9, .5), '¡CALIENTICOS!', '热 甜 香'), ('rw_table_c', Mat('sky', _wood, .9, -.2), 'FRITOS', '炸糕')):                    # trestle table of the fritter sellers, 2 m long
        m = M(es.picture(nm, zh)); [m.box((-16, 12.4, a), (16, 13.6, a + 3.1), K, grain='x', k=q * 3.7, lift=(q % 2) * .5 - .2) for q, a in enumerate((-6.6, -3.3, 0, 3.3))]
        for x in (-12, 12): m.box((x - .7, 0, -.7), (x + .7, 17.6, .7), K, ('x', 45, (x, 6.2, 0)), grain='y').box((x + .7, 0, -.7), (x + 2.1, 17.6, .7), K, ('x', -45, (x, 6.2, 0)), grain='y')
        m.box((-12, 5.6, -.6), (12, 6.8, .6), K, grain='x'); i = canvas(100, 23, 'c93c33' if nm == 'rw_table' else 'efbd25', 255); latin(i, None, 17, t, 'fdf8e8' if nm == 'rw_table' else '7f1624', 'ROCCB___.TTF', 15 if len(t) > 6 else 18); m.box((-10, 9.4, 6.6), (10, 14, 6.9), PAPER, faces='south north', paint={'south': i})
        for x, z, s_ in ((-9, 2, 2.4), (5, -3, 1.8), (11, 3, 1.4)): m.box((x - s_, 13.6, z - s_ * .7), (x + s_, 13.66, z + s_ * .7), flat('8a5a22'), faces='up')
        m.done(1.)
    m = M('rw_bucket'); Z = Mat('steel', _plate, .8, -.6); [m.cyl((0, 0), 3 + .35 * k, 1.9 * k, 1.9 * k + 1.9, Z, n=16, skip='' if k == 0 else 'down') for k in range(4)]; m.ring((0, 7.4, 0), 4.5, .5, .6, Z, n=16); m.cyl((0, 0), 3.7, 6, 6.7, Mat('sky', _plate, 0, .6), n=16); m.ring((0, 7.4, 0), 4.6, .4, .5, IRON, n=16, axis='x', skip=range(5, 13)); m.done(1.)
    m = M('rw_shoebox'); m.box((-5, 0, -3.6), (5, 6, 3.6), OAK).box((-1.6, 6, -4), (1.6, 7, 4.6), WALNUT, ('x', 22.5, (0, 6, 0)), grain='z').box((-3.6, 6, -3), (-2, 7.6, -1), BLK).box((2.4, 6, -3), (4.2, 7.4, -1.4), Mat('leather', _smooth, .6)).box((2, 6, .6), (5, 7.2, 2.2), OAK).box((2, 5.2, .6), (5, 6, 2.2), Mat('black', _fur, .3)); m.done(1.)


NAMES = (loco, bogie, small_wheels, backhead, garlands, seats, rack, fittings, signal, boards, odds, more)


def build():
    for f in NAMES: f()


def put(c, name, x, y, z, yaw=0, scale=None, pitch=0, keep=False, sky=None, block=0, vr=None):
    """Model rw_<name> with its drawing origin at (x, y, z). keep: always there, also under a roof seen from afar. sky, block: fixed light for things whose middle lies inside a block."""
    b = pb.BUILT['rw_' + name]; s = scale or b.scale; e = []
    if keep: e.append('Tags:["mac_keep"]')
    if sky is not None: e.append('brightness:{sky:%d,block:%d}' % (sky, block))
    if vr or keep: e.append('view_range:%.1ff' % (vr or 2.5))
    c.prop(x, y + b.rise * s, z, 'rw_' + name, s, yaw, pitch, '{' + ','.join(e) + '}')
