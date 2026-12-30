"""Props of the banana company's town only: cars, peacocks, telephones, the Virginia ham, a cloud under glass ...

    import macondo.props_company as pc
    pc.build()                                     # writes models and textures into the resource pack (zone_company.build does it)
    pc.put(c, x, y, z, 'car_orange', yaw=90)       # stands it with its middle over (x, z) on height y, front to the south at yaw 0

Made with the model painter of props_b (class M); every model faces south there and here.
"""
import math
import os

import numpy as np

from . import props_b as pb, rp, sounds as so
from .props_b import (M, Mat, RAMP, flat, tone, canvas, rgba, line, disc, write, paste, sprite, digits, noise, _paint, _plate, _smooth, _fur, _feather, _metal, _wood, _cloth, _glaze, _flatcloth, _glass,
                      BRASS, BRASSP, STEEL, IRON, IRONP, SILVER, COPPER, RUST, WALNUT, MAHOGANY, OAK, PINE, EBONY, LEATHER, BLEATHER, WHITE, LINEN, RED, BLACK, IVORY, PAPER, ENAMEL, WICKER, STRAW, PAINTW, PAINTG, PAINTR)

RUBBER = Mat('black', _smooth, .5, .3)
CREAM = Mat('linen', pb._leather, .9, .8)


def _rusty(ramp, share=.0):
    """Paint with islands of rust; share -1 .. 1, more is worse."""
    r = np.concatenate([RAMP[ramp], RAMP['rust']])
    def fn(c):
        n = noise(c.X / 4.2, c.Y / 3.4, c.Z / 4.2 + 7) + .35 * noise(c.X * .8, c.Y * .8, c.Z * .8)
        t = np.clip(_paint(c), 1, 5.4); return np.where(n > -share, 8.6 + 1.3 * noise(c.X / 2, c.Y / 2, c.Z / 2 + 3), t)
    m = Mat(r, fn, 0); return m


# ------------------------------------------------------------------ cars
def _wheel(m, x, z, R=4., flat_=False, hub='linen'):
    y = R - (.9 if flat_ else 0)
    m.cyl((y, z), R, x - 1.05, x + 1.05, RUBBER, axis='x', n=16); s = 1 if x > 0 else -1
    pic = canvas(14, 14); yy, xx = np.mgrid[0:14, 0:14]; r = np.hypot(xx - 6.5, yy - 6.5); a = np.arctan2(yy - 6.5, xx - 6.5)
    pic[r < 6.6] = RAMP[hub][1]; pic[(r < 6.4) & ((np.abs(np.sin(a * 5)) < .45) | (r > 5.2) | (r < 2.2))] = RAMP[hub][5]; pic[r < 1.4] = RAMP['brass'][5]
    q = R * .72; m.box((x + s * 1.1, y - q, z - q), (x + s * 1.35, y + q, z + q), None, faces='east west', paint={'east': pic, 'west': pic})


def _car(name, ramp, hood_up=False, ruin=False, wheels=(1, 1, 1, 1), plate='C.B.M 1'):
    m = M(name); P = _rusty(ramp, .12) if ruin else Mat(ramp, _paint, .9, .5); D = Mat('black', _paint, .8, .4); K = RUST if ruin else STEEL; S = Mat('rust', pb._leather, .6) if ruin else CREAM; B = RUST if ruin else BRASS
    for (x, z), on in zip(((-7.4, 13.4), (7.4, 13.4), (-7.4, -13), (7.4, -13)), wheels):
        if on: _wheel(m, x, z, flat_=ruin, hub='rust' if ruin else 'linen')
        else: m.box((x - 1.2, 0, z - 1.6), (x + 1.2, 3.4, z + 1.6), OAK, grain='x')
    m.box((-5.6, 3.4, -19), (5.6, 5, 19), D, grain='z').box((-8, 3.6, 12.9), (8, 4.4, 13.9), IRON, grain='x').box((-8, 3.6, -13.5), (8, 4.4, -12.5), IRON, grain='x')
    # bonnet, radiator, lamps
    if hood_up:
        m.box((-4.4, 5, 5), (4.4, 6.4, 18.5), D).box((-2, 6.4, 7), (2, 10.6, 16.4), Mat('grey', _plate, .9)).box((-1.4, 10.6, 7.6), (1.4, 11.6, 15.8), IRONP)
        for q in range(4): m.box((2, 7.4, 8 + q * 2.2), (4, 8.4, 9.2 + q * 2.2), COPPER, grain='x').box((-.5, 11.6, 8 + q * 2.2), (.5, 12.8, 9 + q * 2.2), ENAMEL)
        m.box((-4.6, 11.4, 5), (-3.9, 19.4, 18.4), P, ('z', 22.5, (-4.3, 11.4, 0)), grain='z')
    else:
        m.box((-4.7, 5, 4.6), (4.7, 10.8, 18.6), P, grain='z').box((-3.7, 10.8, 4.8), (3.7, 11.9, 18.5), P, grain='z').box((-.25, 11.9, 5), (.25, 12.15, 18.4), K, grain='z')
        for s in (-1, 1):
            for q in range(6): m.box((s * 4.7, 6.4, 7 + q * 1.6), (s * 4.95, 9.6, 7.6 + q * 1.6), D)
    gr = canvas(16, 13, '1a1a24', 255); gr[:, ::2] = RAMP['rust' if ruin else 'steel'][3]; gr[6] = RAMP['steel'][2]
    m.box((-4.4, 4.6, 18.6), (4.4, 12.3, 20), K).box((-3.6, 5.2, 20), (3.6, 11.4, 20.2), None, faces='south', paint={'south': gr}).box((-.6, 12.3, 18.9), (.6, 13.6, 19.8), B)
    pl = canvas(26, 9, 'eadabb', 255); pl[0] = pl[-1] = rgba('301a12'); digits(pl, 3, 2, ''.join(ch for ch in plate if ch.isdigit()) or '1', '7f1624'); pl[2:7, 11:24:2] = rgba('301a12'); m.box((-3.2, 4.4, 20.5), (3.2, 6.6, 20.7), PAPER, paint={'south': pl})
    for s in (-1, 1):
        m.cyl((s * 5.8, 10.8), 1.9, 16.6, 19.4, B, axis='z'); m.box((s * 5.8 - 1.2, 9.6, 19.4), (s * 5.8 + 1.2, 12, 19.55), flat('73757d' if ruin else 'fff1c0'), light=0 if ruin else 13); m.box((s * 5.8 - .3, 8.6, 17.6), (s * 5.8 + .3, 9.4, 18.4), K)
        # mudguards and running boards
        m.box((s * 5.8, 8.7, 10.6), (s * 9.6, 9.5, 16.2), P, grain='z').box((s * 5.8, 8.7, 16.2), (s * 9.6, 9.5, 20), P, ('x', 45, (0, 9.1, 16.2)), grain='z').box((s * 5.8, 8.7, 4.6), (s * 9.6, 9.5, 10.6), P, ('x', -45, (0, 9.1, 10.6)), grain='z')
        m.box((s * 6.6, 4.2, -7.4), (s * 9.4, 5, 7), D, grain='z').box((s * 6.6, 5, -7), (s * 9.2, 5.2, 6.6), K, grain='z')
        m.box((s * 5.8, 8.7, -15.8), (s * 9.6, 9.5, -10.2), P, grain='z').box((s * 5.8, 8.7, -20.4), (s * 9.6, 9.5, -15.8), P, ('x', -45, (0, 9.1, -15.8)), grain='z').box((s * 5.8, 8.7, -10.2), (s * 9.6, 9.5, -4.6), P, ('x', 45, (0, 9.1, -10.2)), grain='z')
        # tub
        m.box((s * 5.9, 5, -15), (s * 7, 11.4, 4.6), P, grain='z').box((s * 5.7, 11.4, -15), (s * 7.2, 12, 1.6), S, grain='z'); m.box((s * 7, 6.4, -.2), (s * 7.15, 11, 0), D).box((s * 7, 6.4, -7.4), (s * 7.15, 11, -7.2), D).box((s * 7, 9.6, -1.8), (s * 7.6, 10.1, -.5), K)
    m.box((-7, 5, 2.4), (7, 12, 4.8), P, grain='x').box((-7, 5, -18.4), (7, 11.6, -15), P, grain='x').box((-6, 5, -21), (6, 9, -18.4), P, grain='x').box((-6, 5, -15), (6, 5.4, 2.4), BLEATHER)
    for z in (-1.4, -10): m.box((-5.8, 5.4, z - 4.4), (5.8, 8.2, z), S, grain='x').box((-5.8, 8.2, z - 5.4), (5.8, 13.2, z - 3.9), S, grain='y')
    m.box((-5.6, 9.6, 1.8), (5.6, 11.6, 2.4), MAHOGANY, grain='x'); m.cyl((-2, 10.6), .7, 1.5, 1.8, IVORY, axis='z'); m.cyl((.4, 10.6), .7, 1.5, 1.8, IVORY, axis='z')
    m.ring((3, 11.4, -.4), 2.4, .5, .5, BLACK if not ruin else RUST, axis='z'); m.box((2.7, 9.4, -.6), (3.3, 11.4, 2), IRON, grain='z').box((.8, 11.2, -.55), (5.2, 11.6, -.25), IRON)
    for a, b in (((-6.6, 12, 3), (-6, 17.6, 3.6)), ((6, 12, 3), (6.6, 17.6, 3.6)), ((-6.6, 17.2, 3), (6.6, 17.8, 3.6))): m.box(a, b, K)
    if not ruin: m.box((-6, 12, 3.2), (6, 17.2, 3.35), flat('c9e2ef', 90), faces='north south')
    if not ruin: m.box((-7.6, 11.6, -20), (7.6, 13.4, -16.4), Mat('linen', _cloth, .5, .4), grain='x').box((-7, 13.4, -19.4), (7, 14.6, -17), Mat('linen', _cloth, .5, .7), grain='x')
    m.cyl((0, 8), 3.8, -23.1, -21, RUBBER, axis='z', n=16); m.cyl((0, 8), 2.2, -23.3, -23, Mat('linen' if not ruin else 'rust', _smooth, .7, .6), axis='z')
    m.box((-7.4, 4.8, 21), (7.4, 5.8, 21.5), K, grain='x').box((-5, 5, 19), (-4.4, 5.6, 21), K).box((4.4, 5, 19), (5, 5.6, 21), K)
    m.cyl((7.7, 12.8), .7, 1.6, 6, B, axis='z'); m.cyl((7.7, 12.8), 1.5, 6, 7.2, B, axis='z'); m.box((6.9, 12, -.4), (8.5, 13.6, 1.6), RUBBER)      # the horn
    return m.done(1.46)


def car_orange():
    """Mr Brown's orange convertible, 1920s, heading south: open, cream leather, lamps lit, a horn that frightens dogs. 4.1 m long."""
    return _car('car_orange', 'orange')


def car_orange_ruin():
    """The same car fifty rains later: rust, flat tyres, no glass."""
    return _car('car_orange_ruin', 'orange', ruin=True)


def car_black():
    """Black company car in for repair: bonnet up, engine showing, one wheel off and the axle on blocks."""
    return _car('car_black', 'black', hood_up=True, wheels=(1, 0, 1, 1), plate='14')


def truck_company():
    """Company lorry, heading south: yellow cab, green stake body with green stems aboard, number on the door. 4.9 m long."""
    m = M('truck_company'); Y, G, D = Mat('yellow', _paint, .9, .1), Mat('green', _paint, .9, .3), Mat('black', _paint, .8, .4)
    for x, z in ((-7.2, 14), (7.2, 14), (-7.2, -12), (7.2, -12)): _wheel(m, x, z, 4.4, hub='red')
    m.box((-4.6, 4, -21), (4.6, 5.4, 20), D, grain='z')
    m.box((-4.2, 5.4, 11), (4.2, 11, 19), Y, grain='z').box((-3.2, 11, 11), (3.2, 12, 18.8), Y, grain='z').box((-4, 5, 19), (4, 12, 20.2), STEEL)
    g = canvas(14, 12, '1a1a24', 255); g[:, ::2] = RAMP['steel'][3]; m.box((-3.2, 5.6, 20.2), (3.2, 11.2, 20.3), None, faces='south', paint={'south': g})
    dr = canvas(20, 16); dr[:] = rgba('efbd25'); dr[0] = dr[-1] = dr[:, 0] = dr[:, -1] = rgba('a0660f'); digits(dr, 4, 5, '14', '235636'); dr[3:5, 13:16] = rgba('6d778a')
    for s in (-1, 1):
        m.box((s * 6, 5.4, 3), (s * 6.8, 12.6, 11), Y, grain='z', paint={'east' if s > 0 else 'west': dr}); m.box((s * 6, 12.6, 3), (s * 6.8, 18, 4), Y).box((s * 6, 12.6, 10), (s * 6.8, 18, 11), Y)
        m.cyl((s * 5.2, 11), 1.6, 17.4, 19.6, BRASS, axis='z'); m.box((s * 5.2 - 1, 10, 19.6), (s * 5.2 + 1, 12, 19.75), flat('fff1c0'), light=12)
        m.box((s * 5.6, 9.2, 10.6), (s * 9, 10, 17.4), G, grain='z').box((s * 5.6, 9.2, 5.6), (s * 9, 10, 10.6), G, ('x', -45, (0, 9.6, 10.6)), grain='z').box((s * 5.6, 9.2, 17.4), (s * 9, 10, 20.6), G, ('x', 45, (0, 9.6, 17.4)), grain='z')
    m.box((-6.8, 5.4, 2.6), (6.8, 18, 3.2), Y, grain='x').box((-6.8, 5.4, 10.6), (6.8, 12.4, 11.4), Y, grain='x').box((-7.2, 18, 2), (7.2, 19.2, 12.4), G, grain='z').box((-6, 12.6, 10.9), (6, 17.8, 11.05), flat('c9e2ef', 90), faces='north south')
    m.box((-6, 5.4, 3.2), (6, 8, 6.6), LEATHER, grain='x').box((-6, 8, 3.2), (6, 12, 4.4), LEATHER, grain='x'); m.ring((3, 11.4, 8.2), 2.3, .5, .5, D, axis='z')
    m.box((-8, 6.2, -23), (8, 7.4, 2), OAK, grain='z')
    for s in (-1, 1):
        for q in range(5): m.box((s * 7.4, 7.4, -22.4 + q * 5.6), (s * 8, 16, -21.4 + q * 5.6), G, grain='y')
        for y in (9, 11.8, 14.6): m.box((s * 7.5, y, -22.6), (s * 7.9, y + 1.5, 1.6), G, grain='z')
    for z in (-22.6, 1.2):
        for y in (9, 11.8, 14.6): m.box((-7.6, y, z), (7.6, y + 1.5, z + .5), G, grain='x')
    r = np.random.default_rng(5); L = Mat('leaf', _feather, .4)
    for q in range(4):
        for i in range(3): x, z = -4.6 + i * 4.6, -19.4 + q * 5.4; h = 14 + r.uniform(0, 3); m.box((x - 2, 7.4, z - 2.2), (x + 2, h, z + 2.2), L, grain='y'); m.box((x - .4, h, z - .4), (x + .4, h + 1.6, z + .4), Mat('leaf', _smooth, 0, -1))
    return m.done(1.62)


# ------------------------------------------------------------------ garage
def engine_stand():
    """Motor on a trestle, half taken down: cylinder head beside it, pistons in a row, a spanner on top. For the garage."""
    m = M('engine_stand'); C = Mat('grey', _plate, .9)
    for x in (-10, 10):
        for z in (-5, 5): m.box((x - 1, 0, z - 1), (x + 1, 10, z + 1), OAK, grain='y')
    m.box((-13, 10, -7), (13, 11.6, 7), OAK, grain='x').box((-8, 11.6, -3.4), (8, 18, 3.4), C, grain='x').box((-9, 13, -1.8), (-8, 16.6, 1.8), IRONP)
    for q in range(4): m.cyl((-5.4 + q * 3.6, 0), 1.3, 18, 18.6, BRASS); m.box((-6 + q * 3.6, 14, 3.4), (-4.8 + q * 3.6, 15.2, 5.4), COPPER, grain='z')
    m.cyl((15, 0), 3.6, 8, 9.4, IRON, axis='x')
    m.box((-12.4, 11.6, 3.4), (-9.6, 13, 6.4), BRASS); m.cyl((11, 4), 1.2, 11.6, 14.4, STEEL); m.cyl((11.4, .8), 1.2, 11.6, 14.4, STEEL); m.box((-3, 18.6, -.5), (5, 19.2, .7), STEEL, ('y', 22.5, (0, 18, 0)), grain='x')
    m.box((-6, 0, -3), (6, 2.6, 4), Mat('red', _paint, .9), grain='x').box((-5, 2.6, -2), (5, 3, 3), BLACK); m.rod((-3, 2.6, 0), 'z', -45, 6, .8, STEEL)
    return m.done(.8)


def tyre_stack():
    """Four tyres in a leaning pile, one standing against it."""
    m = M('tyre_stack')
    for q, (x, z) in enumerate(((0, 0), (.6, -.4), (-.5, .5), (.3, .2))):
        m.ring((x, 2.4 + q * 4.4, z), 9, 4, 4.2, RUBBER, n=16)
    m.ring((0, 9, 12.4), 9, 4, 4, RUBBER, n=16, axis='z')
    return m.done(.62)


def toolbox():
    """Open iron tool box, spanners in a tray, oil can and rag beside it."""
    m = M('toolbox'); R = Mat('red', _paint, .9)
    m.box((-10, 0, -4.5), (10, 1, 4.5), R).box((-10, 1, -4.5), (10, 7, -3.8), R).box((-10, 1, 3.8), (10, 7, 4.5), R).box((-10, 1, -3.8), (-9.2, 7, 3.8), R).box((9.2, 1, -3.8), (10, 7, 3.8), R)
    m.box((-10, 7, -5.4), (10, 15, -4.6), R, grain='x')
    for q in range(6): m.box((-8.4 + q * 2.8, 4.6, -3), (-7.2 + q * 2.8, 5.6 + q % 2, 3), STEEL, grain='z')
    m.box((-9, 1, -3.6), (9, 4.6, 3.6), BLACK); m.cyl((14, 1), 2.6, 0, 4.4, BRASS); m.cyl((14, 1), 1.6, 4.4, 5.8, BRASS); m.rod((14, 5.6, 1), 'z', -45, 6, .6, BRASS); m.box((-16, 0, 0), (-11, .8, 4), Mat('red', _cloth, .3, .6))
    return m.done(.42)


# ------------------------------------------------------------------ office, telephone
def telephone():
    """Candlestick telephone of 1920, receiver on its hook. 30 cm high."""
    m = M('telephone'); K = Mat('black', _metal, .7, .4)
    m.cyl((0, 0), 6, 0, 1.6, K, n=16); m.cyl((0, 0), 4.6, 1.6, 3, K); m.box((-1, 3, -1), (1, 20, 1), BRASS, grain='y'); m.cyl((0, 0), 1.8, 14, 16, BRASS)
    m.cyl((0, 21), 2.6, -2, 2, K, axis='z'); m.cyl((0, 21.4), 2.2, 2, 4, K, axis='z'); m.cyl((0, 21.4), 3.4, 4, 5.6, K, axis='z')
    m.box((-5.4, 16.4, -.4), (-1, 17.2, .4), BRASS, grain='x'); m.cyl((-5.4, 0), 1.4, 9.4, 18, K); m.cyl((-5.4, 0), 2.2, 8, 9.6, K); m.cyl((-5.4, 0), 1.9, 18, 19, K)
    m.box((3, 1, -.3), (9, 1.6, .3), Mat('sage', _smooth), ('y', 22.5, (3, 1, 0)))
    return m.done(.2)


def telephone_wall():
    """Oak wall telephone: two bells, mouthpiece, receiver at the side, writing ledge. Back at the north, hang its back on the wall."""
    m = M('telephone_wall'); m.box((-6, 0, 0), (6, 24, 5), OAK, grain='y').box((-7, 23.6, -.1), (7, 25, 5.8), WALNUT, grain='x').box((-7, 5.4, 5), (7, 6.4, 10), WALNUT, grain='x')
    for x in (-2.8, 2.8): m.cyl((x, 20), 2.2, 5, 6.4, BRASS, axis='z')
    m.cyl((0, 13.4), 1, 5, 10, BRASS, axis='z'); m.cyl((0, 13.4), 2.6, 10, 12.4, Mat('black', _metal, .7, .3), axis='z')
    m.cyl((-7.8, 2.4), 1.3, 9, 18, Mat('black', _metal, .7, .3)); m.cyl((-7.8, 2.4), 2, 7.4, 9.2, Mat('black', _metal, .7, .3)); m.box((6, 9, 2), (8.6, 10, 3), STEEL).box((8, 9.4, 2), (9, 13, 3), STEEL)
    i = m.n(); m.shift(0, z=-6); return m.done(.42)


def switchboard():
    """Operator's cord switchboard, 1.7 m wide: field of jacks with small lamps, some lit, crossed cords, keys on the shelf."""
    m = M('switchboard'); W = MAHOGANY
    m.box((-20, 0, -9), (20, 14, -2), W, grain='x').box((-21, 14, -9), (21, 15.6, 8), W, grain='x').box((-21, 0, -9), (-19.4, 40, 1), W, grain='y').box((19.4, 0, -9), (21, 40, 1), W, grain='y').box((-21.6, 40, -9.4), (21.6, 42, 2), WALNUT, grain='x').box((-19.4, 15.6, -9), (19.4, 40, -4), EBONY, grain='x')
    j = canvas(76, 46, '1d2028', 255); r = np.random.default_rng(8)
    for y in range(3, 44, 5):
        j[y + 2, 2:74] = rgba('41464f')
        for x in range(4, 74, 4): j[y:y + 2, x:x + 2] = rgba('d2a03f' if r.random() > .16 else 'fff1b0'); j[y + 1, x + 1] = rgba('101018')
    m.box((-19, 16.2, -4), (19, 39.4, -3.8), None, faces='south', paint={'south': j}, light=3)
    cols = ('c93c33', '235636', 'efbd25', 'c93c33', '3060a1', 'c4b498')
    for q in range(12):
        x = -17 + q * 3.1; c_ = Mat(np.tile(rgba(cols[q % 6]), (7, 1)), lambda c: 3, 0)
        m.box((x - .5, 15.6, -1.4), (x + .5, 17.4, -.4), BRASS, grain='y')
        if q % 3 == 0:
            X = x + (5 if q % 2 else -3) if abs(x) < 12 else x; Y = 24 + (q * 5) % 11
            m.box((X - .4, Y, -3.8), (X + .4, Y + .8, -1.6), BRASS, grain='z').box((X - .3, 16.4, -2), (X + .3, Y + .4, -1.4), c_, grain='y').box((min(x, X) - .3, 16, -2), (max(x, X) + .3, 16.6, -1.4), c_, grain='x')
        m.box((x - .4, 15.6, 2 + q % 2), (x + .4, 16.6, 3 + q % 2), IVORY)
    m.box((8, 15.6, 3.6), (16, 15.9, 7.4), PAPER); m.box((-14, 15.6, 3.4), (-9, 17.4, 5), BLEATHER).box((-15.6, 15.6, 2.8), (-13.6, 18, 5.6), BLACK).box((-9.4, 15.6, 2.8), (-7.4, 18, 5.6), BLACK)
    return m.done(.66)


def punch_clock():
    """Time recorder with its card racks at both sides: in on the left, out on the right. Hang or stand against a wall, back at the north."""
    m = M('punch_clock'); m.box((-6, 0, -3), (6, 30, 3), OAK, grain='y').box((-7, 30, -3.4), (7, 32, 4), WALNUT, grain='x').box((-7, -0, -3.4), (7, 1.6, 4), WALNUT, grain='x')
    f = canvas(20, 20); disc(f, 10, 10, 10, 10, 'd2a03f'); disc(f, 10, 10, 8.6, 8.6, 'f6ecd6'); line(f, 10, 10, 10, 4, '101018'); line(f, 10, 10, 14, 12, '101018')
    for a in range(12): f[int(10 + 7.4 * math.sin(a * math.pi / 6)), int(10 + 7.4 * math.cos(a * math.pi / 6))] = rgba('301a12')
    m.box((-5, 18.6, 3), (5, 28.6, 3.3), None, faces='south', paint={'south': f}); m.box((-4, 8, 3), (4, 14, 5.4), IRONP).box((-2.4, 14, 3.4), (2.4, 14.6, 5), BLACK).box((4, 10, 4), (8.4, 11, 5), STEEL, grain='x').box((8, 9.2, 3.6), (9.4, 11.8, 5.4), RED)
    for s in (-1, 1):
        x = s * 15; m.box((x - 6, 2, -3), (x + 6, 30, -1.8), OAK, grain='y')
        for q in range(6):
            m.box((x - 5.6, 3 + q * 4.4, -1.8), (x + 5.6, 5 + q * 4.4, -.2), WALNUT, grain='x')
            for k in range(3):
                if (q * 3 + k + s) % 5 != (1 if s > 0 else 9): m.box((x - 4.8 + k * 3.4, 4.4 + q * 4.4, -1.4), (x - 2 + k * 3.4, 7 + q * 4.4 - (k % 2) * .5, -1), PAPER)
    return m.done(.62)


def adding_machine():
    """Counting machine: black iron, rows of white keys, crank at the side, a long paper strip that has reached the floor of the table."""
    m = M('adding_machine'); K = Mat('black', _paint, .8, .4); m.box((-7, 0, -8), (7, 5, 8), K).box((-7, 5, -8), (7, 11, 0), K); k = canvas(28, 18, '1a1a24', 255)
    for y in range(2, 17, 4):
        for x in range(2, 27, 4): k[y:y + 2, x:x + 2] = rgba('f5ebd2' if x < 22 else 'c93c33')
    m.box((-7, 5, 0), (7, 5.4, 8.4), None, faces='up south', paint={'up': k, 'south': K}); m.cyl((12, -4), 2.2, -6, 6, PAPER, axis='x'); m.box((-3, 11, -4), (3, 18, -3.8), PAPER).box((-3, 12, -8.4), (3, 17.4, -8.2), PAPER)
    m.box((7, 5, -5), (9, 6, -4), STEEL).box((8.4, 5, -5), (9.4, 13, -4), STEEL, grain='y').box((8, 12.6, -5.4), (11, 14, -3.6), WALNUT); return m.done(.4)


def gauge_panel():
    """Switchboard of the power house: white marble slab in an iron frame, seven dials, knife switches, two red lamps lit. 1.8 m wide, back at the north."""
    m = M('gauge_panel'); L = Mat('white', lambda c: 4.4 + 1.6 * noise(c.X / 9, c.Y / 5, 3) - 2.4 * (np.abs(noise(c.X / 14 + 4, c.Y / 10, 9)) < .05), .6)
    m.box((-22, 0, -2), (-20.6, 42, 2), IRON, grain='y').box((20.6, 0, -2), (22, 42, 2), IRON, grain='y').box((-20.6, 9, -1), (20.6, 41, 1), L).box((-22, 41, -2), (22, 42.6, 2), IRON, grain='x').box((-20.6, 8, -1), (20.6, 9, 1.4), IRON, grain='x')
    for q, (x, y, r) in enumerate(((0, 32, 5.4), (-12, 33, 4), (12, 33, 4), (-17, 24, 2.8), (17, 24, 2.8), (-8, 22.6, 2.8), (8, 22.6, 2.8))):
        m.cyl((x, y), r, 1, 2.6, BRASS, axis='z', n=16); s = int(r * 4); f = canvas(s, s); disc(f, s / 2, s / 2, s / 2, s / 2, 'f6ecd6'); a = -2.3 + q * .55
        for t in range(9): b = math.pi * (.75 + t * 1.5 / 8); f[min(s - 1, int(s / 2 + (s / 2 - 1.5) * math.sin(b))), min(s - 1, int(s / 2 + (s / 2 - 1.5) * math.cos(b)))] = rgba('301a12' if t < 6 else 'c93c33')
        line(f, s / 2, s / 2, s / 2 + (s / 2 - 2) * math.cos(a), s / 2 + (s / 2 - 2) * math.sin(a), 'c93c33'); m.box((x - r * .86, y - r * .86, 2.62), (x + r * .86, y + r * .86, 2.7), None, faces='south', paint={'south': f}, light=4)
    for q in range(5): x = -14 + q * 7; m.box((x - 1.6, 12, 1), (x + 1.6, 19, 1.6), EBONY).box((x - 1, 13, 1.6), (x - .4, 18, 3.4), COPPER, ('x', 0 if q % 2 else -22.5, (0, 13, 1.6)), grain='y').box((x + .4, 13, 1.6), (x + 1, 18, 3.4), COPPER, ('x', 0 if q % 2 else -22.5, (0, 13, 1.6)), grain='y').box((x - 1.2, 17.4, 3), (x + 1.2, 18.4, 5.4), BLACK)
    for x in (-19, 19): m.cyl((x, 38), 1.2, 1, 2.6, BRASS, axis='z'); m.box((x - .8, 37.2, 2.6), (x + .8, 38.8, 3.4), flat('ff6a4a'), light=13)
    return m.done(.68)


# ------------------------------------------------------------------ dining room, kitchen
def ham_pineapple():
    """Saturday's Virginia ham on its dish: scored crust with cloves, pineapple rings and cherries, half of it already sliced."""
    m = M('ham_pineapple'); H = Mat('coral', lambda c: 2.6 + 1. * ((np.floor(c.X / 1.6 + c.Y / 1.6) + np.floor(c.X / 1.6 - c.Y / 1.6)) % 2) + .8 * noise(c.X / 4, c.Y / 4, c.Z / 4), .5); PIN = Mat('yellow', _smooth, .8, 1)
    m.cyl((0, 0), 14, 0, 1, ENAMEL, n=16); m.cyl((0, 0), 11, .9, 1.3, Mat('leaf', _feather, .3, .4))
    m.cyl((6.4, 0), 5.4, -7, 5, H, axis='x', n=16, capmat=Mat('pink', lambda c: 4.4 - 2.4 * (np.hypot(c.Y - 7, c.Z) < 1.2) + .7 * noise(c.Y / 2, c.Z / 2, 2), .4)); m.cyl((6, 0), 4, -10, -7, H, axis='x', n=16); m.cyl((5.6, 0), 1.2, -15, -10, IVORY, axis='x')
    for q, (x, y, z, t) in enumerate(((-4, 11.6, 0, 0), (0, 11.8, 1, 0), (3, 11.6, -1, 0))): m.cyl((x, z), 2.2, y, y + .7, PIN); m.box((x - .7, y + .7, z - .7), (x + .7, y + 1.9, z + .7), Mat('red', _glaze, .8))
    for q in range(4): m.box((5.4 + q * 1.5, 1.2, -3.4 + q * .4), (6 + q * 1.5, 8.6 - q * 1.4, 4.4 + q * .4), Mat('pink', _smooth, .8, .8), ('z', -22.5, (6 + q * 1.5, 1.2, 0)))
    for a in range(7): x, z = 11.6 * math.cos(a * .9 + .4), 11.6 * math.sin(a * .9 + .4); m.cyl((x, z), 1.9, 1.2, 2.2, PIN); m.box((x - .5, 2.2, z - .5), (x + .5, 3.2, z + .5), Mat('red', _glaze, .8))
    return m.done(.5)


def ham_hung():
    """Smoked ham in its net, hanging by the shank from a rope; 85 cm."""
    m = M('ham_hung'); H = Mat('coral', lambda c: 1.7 + 1.1 * (((np.floor(c.along / 1.6) + np.floor(c.across / 1.6)) % 2) == 0) + .7 * noise(c.X / 3, c.Y / 3, c.Z / 3), .5)
    for r, a, b in ((3, 0, 1.6), (4.6, 1.4, 4), (5.2, 3.8, 9), (4.2, 8.8, 12), (2.8, 11.8, 15), (1.7, 14.8, 18)): m.cyl((0, 0), r, a, b, H, capmat=Mat('pink', _smooth, .4))
    m.cyl((0, 0), 1, 18, 19.6, IVORY); m.box((-.3, 19.6, -.3), (.3, 26, .3), LINEN, grain='y').box((2.6, 5, 4.4), (5.4, 9, 5.6), PAPER); return m.done(.52)


def pineapple():
    """A whole pineapple. 30 cm."""
    m = M('pineapple'); P = Mat('orange', lambda c: 3.4 + 1.6 * (((c.iu + c.iv) % 4 < 1) | ((c.iu - c.iv) % 4 < 1)) * -1 + 1, .4)
    m.cyl((0, 0), 4.4, .6, 10.4, P); m.cyl((0, 0), 3.4, 0, .6, P); m.cyl((0, 0), 3.4, 10.4, 11.2, P); L = Mat('green', _feather, .4, .6)
    for a in range(8):
        i = m.n(); m.box((-.7, 11, 0), (.7, 17 - (a % 2) * 2, .5), L, ('x', 22.5 if a % 2 else 45, (0, 11, 0)), grain='y')
        m.turn(i, 'y', 90 * (a // 2))
    m.box((-.8, 11, -.8), (.8, 19, .8), L, grain='y'); return m.done(.26)


def drinks_tray():
    """Cocktail tray: soda siphon, whisky decanter, three glasses with ice, a cut lime."""
    m = M('drinks_tray'); m.box((-12, 0, -7), (12, .8, 7), SILVER, grain='x'); G = _glass('e8f5f8', 90); A = Mat(np.tile(rgba('cf7a47', 200), (7, 1)), lambda c: 3, 0)
    m.cyl((-8, -2), 2.8, .8, 9, _glass('7eaed2', 150)); m.cyl((-8, -2), 1.4, 9, 11.4, SILVER); m.box((-8.4, 10, -2), (-7.6, 10.8, 2.4), SILVER)
    m.box((-2.4, .8, -4.6), (2.4, 5.4, -.4), A).box((-2.7, .8, -4.9), (2.7, 7, -.1), G).box((-1, 7, -3.4), (1, 9.4, -1.4), G).box((-1.3, 9.4, -3.7), (1.3, 11.6, -1.1), G)
    for x, z in ((6, -3), (9, 2), (3.4, 3.4)): m.box((x - 1.2, .9, z - 1.2), (x + 1.2, 2.8, z + 1.2), A).box((x - 1.5, .8, z - 1.5), (x + 1.5, 4.6, z + 1.5), G).box((x - .6, 2.6, z - .8), (x + .6, 3.6, z + .4), flat('ffffff', 190))
    m.cyl((-3, 4), 1.4, .8, 1.6, Mat('leaf', _glaze, .8, .6)); return m.done(.42)


def fridge():
    """Electric ice-box of 1927: white enamel on legs, the round machine on top, chrome handle."""
    m = M('fridge'); m.box((-9, 4, -7), (9, 32, 7), ENAMEL, grain='y').box((-8.4, 6, 7), (8.4, 31, 7.9), ENAMEL, grain='y').box((5.8, 17, 7.9), (7, 22, 9), STEEL, grain='y').box((-8.8, 26, 7.6), (-7.4, 28, 8.4), STEEL).box((-8.8, 9, 7.6), (-7.4, 11, 8.4), STEEL)
    for x in (-8, 8):
        for z in (-6, 6): m.box((x - .8, 0, z - .8), (x + .8, 4, z + .8), STEEL, grain='y')
    m.cyl((0, 0), 7, 32, 35, Mat('enamel', _paint, .8, .4), n=16)
    for q in range(3): m.cyl((0, 0), 6.4, 35.6 + q * 1.8, 36.8 + q * 1.8, ENAMEL, n=16)
    m.cyl((0, 0), 5.6, 35, 41, STEEL, n=16); m.cyl((0, 0), 6.4, 41, 42, ENAMEL, n=16)
    return m.done(.74)


def desk_fan():
    """Electric table fan in its brass cage, turning."""
    m = M('desk_fan'); m.cyl((0, 0), 5, 0, 2, Mat('black', _metal, .7, .4), n=16); m.box((-1, 2, -1), (1, 9, 1), IRON, grain='y'); m.cyl((0, 13), 2.6, -5, 0, Mat('black', _metal, .7, .4), axis='z'); fr = []
    for t in range(4):
        i = canvas(32, 32); yy, xx = np.mgrid[0:32, 0:32]; r = np.hypot(xx - 15.5, yy - 15.5); a = np.arctan2(yy - 15.5, xx - 15.5); i[(r < 13)] = rgba('d2a03f', 46)
        for k in range(4): d = np.angle(np.exp(1j * (a - t * math.pi / 8 - k * math.pi / 2))); i[(np.abs(d) < .42) & (r < 12.6) & (r > 2)] = rgba('b0792a', 225)
        i[r < 2.6] = rgba('fdeeaa'); fr.append(i)
    m.anim('blades', fr, 1); m.sheet((-8, 5, 1.4), (8, 21, 1.4), ('blades', (0, 0, 1, 1)))
    cg = canvas(34, 34); yy, xx = np.mgrid[0:34, 0:34]; r = np.hypot(xx - 16.5, yy - 16.5); a = np.arctan2(yy - 16.5, xx - 16.5); cg[(r < 16.8) & (r > 15.2)] = rgba('ecc765'); cg[(r < 15.2) & (np.abs(np.sin(a * 6)) * r < .6)] = rgba('ecc765'); cg[(np.abs(r - 8) < .5)] = rgba('d2a03f')
    m.sheet((-8.5, 4.5, 3), (8.5, 21.5, 3), cg); m.sheet((-8.5, 4.5, -.4), (8.5, 21.5, -.4), cg); return m.done(.34)


# ------------------------------------------------------------------ doctor, laboratory, surveyors
def pill_jar():
    """The great glass jar of the company doctor: pills the colour of copper sulphate, one kind for everything."""
    m = M('pill_jar'); B = Mat('blue', lambda c: 3.4 + 2 * (((c.iu // 2 + c.iv // 2) % 2) - .5) + .9 * noise(c.X / 2, c.Y / 2, c.Z / 2), .2, .6)
    m.cyl((0, 0), 6.4, .6, 13, B, n=8); m.cyl((0, 0), 7, 0, 17, _glass('e8f5f8', 70), n=8, cap=False); m.cyl((0, 0), 5, 17, 18.4, STEEL); m.cyl((0, 0), 6, 18.4, 20, STEEL); m.cyl((0, 0), 1.4, 20, 22.4, STEEL)
    l = canvas(18, 12, 'f5ebd2', 255); l[0] = l[-1] = rgba('7f1624'); l[:, 0] = l[:, -1] = rgba('7f1624'); l[4:8, 6:12] = rgba('3060a1'); l[3, 7:11] = l[8, 7:11] = rgba('3060a1'); m.box((-4.5, 5, 7.05), (4.5, 11, 7.2), None, faces='south', paint={'south': l})
    for x, z in ((9, 3), (10.4, 1), (8.4, 6)): m.box((x - .7, 0, z - .5), (x + .7, .8, z + .5), Mat('blue', _smooth, .6, 1))
    return m.done(.36)


def microscope():
    """Brass microscope, a banana leaf on the slide."""
    m = M('microscope'); m.box((-4, 0, -5), (4, 1.4, 6), IRON).box((-1, 1.4, -4.4), (1, 12, -2.6), IRON, grain='y').box((-3.6, 6.4, -2.6), (3.6, 7.2, 4.4), Mat('black', _paint, .7, .3)); i = m.n()
    m.cyl((0, 1), 1.3, 9, 20, BRASS); m.cyl((0, 1), 1.9, 16, 18, BRASS); m.cyl((0, 1), 1.6, 20, 21.4, Mat('black', _metal, .6, .4)); m.cyl((0, 1), .8, 7.6, 9, BRASS); m.box((-.8, 12, -4), (.8, 14, 0), IRON, grain='z')
    m.cyl((13, -3.4), 1.6, -2.4, 2.4, BRASS, axis='x'); m.box((-2.6, 7.2, 0), (2.6, 7.4, 2.2), Mat('leaf', _smooth, .4, .8)); m.box((-1.4, 3, .2), (1.4, 5.4, .8), SILVER, ('x', 45, (0, 4, .5)))
    return m.done(.34)


def theodolite():
    """Surveyor's theodolite on its tripod, plumb line hanging. 1.5 m."""
    m = M('theodolite')
    for a in range(3): i = m.n(); m.rod((0, 25, 0), 'x', 180 - 22.5, 27, 1.5, OAK); m.turn(i, 'y', [0, 90, -90][a])
    m.cyl((0, 0), 3.4, 25, 26.4, BRASS); m.cyl((0, 0), 2.2, 26.4, 28.6, BRASS); m.cyl((0, 0), 4, 28.6, 29.8, SILVER, n=16)
    for x in (-3, 3): m.box((x - .5, 29.8, -1), (x + .5, 37, 1), BRASS, grain='y')
    m.cyl((36, 0), 3.4, 3.6, 4.4, SILVER, axis='x', n=16); m.cyl((0, 36), 1.4, -7, 7, BRASS, axis='z'); m.cyl((0, 36), 1.9, 6, 8.6, BRASS, axis='z'); m.box((-.9, 35.2, 8.6), (.9, 36.8, 8.7), flat('74a9d5')); m.box((-1.4, 38, -3), (1.4, 39, 3), IVORY)
    m.box((-.12, 10, -.12), (.12, 25, .12), LINEN).box((-.7, 7.6, -.7), (.7, 10, .7), BRASS); return m.done(.62)


def cloud_jar():
    """The laboratory's success so far: a small grey cloud under a glass bell, raining steadily on a tin tree."""
    m = M('cloud_jar'); m.cyl((0, 0), 11, 0, 2, MAHOGANY, n=16); m.cyl((0, 0), 10, 2, 2.8, Mat('leaf', _smooth, .4), n=16); m.cyl((0, 0), 10.4, 2, 27, _glass('e8f5f8', 46), n=16, cap=False); m.cyl((0, 0), 8.6, 27, 30, _glass('e8f5f8', 60), n=16); m.cyl((0, 0), 1.5, 30, 33, BRASS)
    C = Mat('grey', _smooth, .3, 1.6)
    for x, y, z, s in ((-3, 20, 0, 4), (2.6, 21, -1, 4.6), (0, 19.4, 3, 3.6), (0, 23, 0, 3.4), (5.6, 20, 1.6, 2.6), (-5.6, 20.6, 1, 2.6)): m.box((x - s, y - s * .6, z - s * .8), (x + s, y + s * .7, z + s * .8), C)
    fr = []; r = np.random.default_rng(3); p = [(int(a), int(b)) for a, b in zip(r.integers(1, 31, 14), r.integers(0, 32, 14))]
    for t in range(8):
        i = canvas(32, 32)
        for x, y in p:
            for k in range(3): i[(y + t * 4 + k) % 32, x] = rgba('a5cbe3', 210)
        fr.append(i)
    m.anim('rain', fr, 1); m.sheet((-6, 2.8, 0), (6, 18, 0), ('rain', (0, 0, 1, 1))); m.sheet((0, 2.8, -6), (0, 18, 6), ('rain', (0, 0, 1, 1)))
    m.box((-.5, 2.8, -.5), (.5, 7, .5), WALNUT).box((-2.4, 6, -2.4), (2.4, 9, 2.4), Mat('green', _feather, .4)).box((-1.4, 9, -1.4), (1.4, 11, 1.4), Mat('green', _feather, .4)); return m.done(.6)


def river_model():
    """The hydrologist's relief: a plaster plain with the river as it was, crossed out, and the river as he wants it, in blue, round behind the cemetery."""
    m = M('river_model'); m.box((-23, 0, -12), (23, 2, 12), PINE, grain='x'); W, H = 92, 48; yy, xx = np.mgrid[0:H, 0:W]; h = noise(xx / 16, yy / 13, 4) + .4 * noise(xx / 6, yy / 6, 8); i = tone('leaf', 3.6 + 1.1 * h); hi = h > .5; i[hi] = tone('pine', 3.4 + 2 * h)[hi]
    old = 24 + 6 * np.sin(xx / 13.); new = 9 + 2.6 * np.sin(xx / 17. + 1); i[np.abs(yy - old) < 2.2] = rgba('dacdb2'); i[(np.abs(yy - old) < .8)] = rgba('b99256'); i[np.abs(yy - new) < 2.4] = rgba('3060a1'); i[np.abs(yy - new) < 1.2] = rgba('74a9d5')
    for x in range(14, 88, 18): y = int(old[0, x]); line(i, x - 3, y - 3, x + 3, y + 3, 'c93c33'); line(i, x - 3, y + 3, x + 3, y - 3, 'c93c33')
    for x, y in ((40, 36), (44, 38), (49, 35), (54, 39), (46, 33), (58, 35)): i[y:y + 3, x:x + 3] = rgba('fafaf9'); i[y, x:x + 3] = rgba('c93c33')
    m.box((-22.4, 2, -11.4), (22.4, 3, 11.4), PINE, paint={'up': i}); 
    for x, z, s, t in ((-17, 5, 4, 2.4), (-13, 7, 3, 1.6), (16, 7, 4.4, 2.2), (19, 3, 3, 1.4), (-19, -8, 3, 1.4)): m.box((x - s, 3, z - s * .7), (x + s, 3 + t, z + s * .7), Mat('leaf', _smooth, .5)).box((x - s * .5, 3 + t, z - s * .4), (x + s * .5, 4 + t * 1.7, z + s * .4), Mat('pine', _smooth, .5))
    m.box((3, 3, -7), (3.4, 9, -6.6), STEEL).box((3.4, 6.6, -6.9), (7, 9, -6.7), RED).box((8, 3, 9), (14, 3.8, 10), BRASS, ('y', 22.5, (11, 3, 9.5)), grain='x'); return m.done(.8)


def lab_glass():
    """Row of the agronomist's glassware with banana seedlings, one test tube rack, one beaker boiling over with green."""
    m = M('lab_glass'); L = Mat('leaf', _feather, .3, .6); G = _glass('e8f5f8', 80)
    m.box((-14, 0, -2), (-4, 1, 2), OAK).box((-14, 5, -2), (-4, 6, 2), OAK).box((-14, 1, -2), (-13, 5, 2), OAK).box((-5, 1, -2), (-4, 5, 2), OAK)
    for q in range(4): x = -11.8 + q * 1.9; m.box((x - .6, 1.2, -.6), (x + .6, 8, .6), G).box((x - .5, 1.2, -.5), (x + .5, 3.6 + q % 2, .5), Mat(np.tile(rgba(('9ac355', 'efbd25', '7eaed2', 'cf7a47')[q], 220), (7, 1)), lambda c: 3, 0))
    for q, (x, z, h) in enumerate(((0, 0, 6), (5, 1, 8), (10, -.6, 5))): m.cyl((x, z), 2, 0, h, G); m.cyl((x, z), 1.8, .1, 1.6, Mat('leather', _smooth, .3)); m.box((x - .3, 1.6, z - .3), (x + .3, h + 1, z + .3), L).box((x, h - 1, z - .4), (x + 3, h, z + .4), L, ('z', 22.5, (x, h - 1, z))).box((x - 3, h, z - .4), (x, h + 1, z + .4), L, ('z', -22.5, (x, h, z)))
    return m.done(.5)


# ------------------------------------------------------------------ games, garden
def rackets():
    """Two tennis rackets in their presses and three balls."""
    m = M('rackets')
    def one():
        i = m.n(); s = canvas(24, 30); yy, xx = np.mgrid[0:30, 0:24]; q = ((xx - 11.5) / 11.5) ** 2 + ((yy - 14.5) / 14.5) ** 2; s[(q < 1) & ((xx % 3 == 0) | (yy % 3 == 0))] = rgba('eadabb'); s[(q < 1) & (q > .78)] = rgba('b4854c')
        m.sheet((-6, 14, 0), (6, 29, 0), s); m.box((-.8, 2, -.6), (.8, 14.4, .6), WALNUT, grain='y').box((-1, 0, -.8), (1, 6, .8), LEATHER, grain='y'); return i
    i = one(); m.turn(i, 'z', 22.5, (0, 2, 0)); m.shift(i, x=2, z=.7); i = one(); m.turn(i, 'z', -22.5, (0, 2, 0)); m.shift(i, x=-2, z=-.7)
    for x, z in ((8, 3), (10.6, 1), (-8, 4)): m.box((x - 1.2, 0, z - 1.2), (x + 1.2, 2.4, z + 1.2), Mat('white', _smooth, .4))
    return m.done(.42)


def croquet():
    """Croquet box with mallets, balls and hoops."""
    m = M('croquet'); m.box((-14, 0, -4), (14, 6, 4), PINE, grain='x').box((-13, 5.4, -3.2), (13, 6.1, 3.2), BLACK)
    for q, c in enumerate(('red', 'blue', 'yellow', 'black')): m.box((-11 + q * 6, 5, -1.6), (-7.8 + q * 6, 8, 1.6), Mat(c, _glaze, .8, .4)); m.rod((-11 + q * 7, 6, -3), 'x', -22.5, 17, .9, OAK); 
    for q, c in enumerate(('red', 'blue', 'yellow', 'black')): m.box((-13 + q * 7, 21, -12), (-9 + q * 7, 24, -8.6), Mat(c, _paint, .8))
    m.ring((17, 0, 5), 3.4, .5, .5, PAINTW, axis='z', skip=(3, 4, 5)); return m.done(.5)


def peacock():
    """Peacock with his tail spread, 1.9 m across, facing south."""
    m = M('peacock'); B, G = Mat('blue', _feather, .4, .4), Mat('green', _feather, .4, .4)
    W, H = 88, 58; i = canvas(W, H); yy, xx = np.mgrid[0:H, 0:W]; cx, cy = W / 2 - .5, H + 1.; r = np.hypot(xx - cx, yy - cy); a = np.arctan2(cy - yy, xx - cx); R = 55 + 2.2 * np.cos(a * 34); m_ = (r < R) & (a > .14) & (a < math.pi - .14)
    i[m_] = tone('green', 2.2 + 1.5 * np.sin(a * 60) * (r > 14) + r / 34)[m_]; i[m_ & (r < 17)] = tone('leaf', 3 + np.sin(r * 1.2))[m_ & (r < 17)]; i[m_ & (r > R - 2)] = rgba('8a9156')
    for ring_, n, s in ((24, 8, 2.1), (34, 12, 2.6), (43.5, 15, 3.), (51, 18, 2.7)):
        for k in range(n):
            t = .26 + (math.pi - .52) * (k + .5) / n; x, y = cx + ring_ * math.cos(t), cy - ring_ * math.sin(t)
            disc(i, x + .5, y + .5, s, s, 'b0792a'); disc(i, x + .5, y + .5, s * .72, s * .72, '53904f' if ring_ < 30 else '3f9a9a'); disc(i, x + .5, y + .5, s * .42, s * .42, '182a5a')
    m.sheet((-22, 6, -5), (22, 35, -5), i, None)
    m.box((-3.2, 7, -5), (3.2, 13, 5), B, grain='z').box((-2.6, 12, 1), (2.6, 16, 6.4), B, grain='y').box((-1.4, 15, 3.4), (1.4, 25, 6.2), B, grain='y').box((-1.6, 24.4, 3.2), (1.6, 27.6, 7), B, grain='z').box((-.6, 25, 7), (.6, 26.2, 9.4), Mat('straw', _smooth, .4))
    for s in (-1, 1): m.box((s * 1.6, 25.6, 5), (s * 1.75, 26.6, 6), flat('ffffff')).box((s * 1.75, 25.8, 5.2), (s * 1.85, 26.4, 5.8), flat('101018')); m.box((s * 1.6 - .4, 0, -.4), (s * 1.6 + .4, 7.4, .4), Mat('straw', _smooth, .3)).box((s * 1.6 - 1, 0, -.6), (s * 1.6 + 1, .6, 2.4), Mat('straw', _smooth, .3)); m.box((s * 3.2, 8, -4), (s * 3.8, 12, 3), Mat('wicker', _feather, .4), grain='z')
    for q in range(3): m.box((-.2 + (q - 1) * .9, 27.6, 4.6), (.2 + (q - 1) * .9, 31, 5), G).box((-.6 + (q - 1) * .9, 30.6, 4.4), (.6 + (q - 1) * .9, 31.8, 5.2), B)
    return m.done(.7)


def peacock_walk():
    """Peacock walking, his train folded and dragging behind him: 2 m from beak to tail, heading south."""
    m = M('peacock_walk'); B, G = Mat('blue', _feather, .4, .4), Mat('green', _feather, .4, .4)
    t = canvas(16, 54); yy, xx = np.mgrid[0:54, 0:16]; t[:] = tone('green', 2.6 + 1.2 * ((xx + yy // 3) % 3 == 0)); 
    for y in range(4, 52, 6):
        for x in ((3, 11) if y % 12 == 4 else (7, 14)): disc(t, x + .5, y + .5, 2, 2, 'b0792a'); disc(t, x + .5, y + .5, 1.3, 1.3, '3f9a9a'); t[y, x] = rgba('182a5a')
    m.box((-4, 9, -22), (4, 10.4, 0), G, None, paint={'up': t}, grain='z').box((-3.4, 6, -23), (3.4, 9, -4), G, grain='z')
    m.box((-3, 8, -4), (3, 14, 6), B, grain='z').box((-2.4, 13, 3), (2.4, 17, 8), B, grain='y').box((-1.3, 16, 5), (1.3, 26, 7.6), B, grain='y').box((-1.5, 25.4, 4.6), (1.5, 28.4, 8.4), B, grain='z').box((-.5, 26, 8.4), (.5, 27, 10.8), Mat('straw', _smooth, .4))
    for s in (-1, 1): m.box((s * 1.5, 26.4, 6.4), (s * 1.65, 27.4, 7.4), flat('ffffff')).box((s * 1.65, 26.6, 6.6), (s * 1.75, 27.2, 7.2), flat('101018')); m.rod((s * 1.5, 8.4, .6), 'x', 180 - s * 22.5, 8.8, .8, Mat('straw', _smooth, .3)); m.box((s * 3, 9, -3), (s * 3.6, 13, 4), Mat('wicker', _feather, .4), grain='z')
    for q in range(3): m.box((-.2 + (q - 1) * .8, 28.4, 6), (.2 + (q - 1) * .8, 31.4, 6.4), G).box((-.5 + (q - 1) * .8, 31, 5.8), (.5 + (q - 1) * .8, 32, 6.6), B)
    return m.done(.72)


def quail():
    """A quail, plump, one feather curling over its forehead. 25 cm."""
    m = M('quail'); F_, W = Mat('wicker', _feather, .4, -.3), Mat('grey', _feather, .4, .8); m.box((-3, 2, -5), (3, 7.6, 4), F_, grain='z').box((-2.4, 3, 3), (2.4, 8, 5), W).box((-2, 7, 2), (2, 11, 5.6), F_).box((-1.4, 7.4, 5.4), (1.4, 9, 5.8), flat('101018')).box((-.6, 8.4, 5.6), (.6, 9.4, 7.4), IRON).box((-.4, 11, 4), (.4, 13, 4.8), IRON).box((-.5, 12.6, 4.6), (.5, 14, 6.4), IRON).box((-1.6, 3.6, -7.4), (1.6, 6, -5), F_)
    for s in (-1, 1): m.box((s * 1.2 - .3, 0, -.4), (s * 1.2 + .3, 2, .4), Mat('straw', _smooth, .3)); m.box((s * 2, 9, 3.6), (s * 2.1, 10, 4.6), flat('101018'))
    return m.done(.34)


def _shepherd(name, lying):
    m = M(name); T, K = Mat('leather', _fur, .3, 1.), Mat('black', _fur, .3, .8)
    if lying:
        m.box((-4, 0, -14), (4, 7, 6), T, grain='z').box((-4.2, 5, -13), (4.2, 7.6, 4), K, grain='z').box((-5.6, 0, -13), (-3.4, 5, -6), T).box((3.4, 0, -13), (5.6, 5, -6), T).box((-1, .4, -24), (1, 2.6, -14), K, grain='z')
        for s in (-1, 1): m.box((s * 2.6 - 1.2, 0, 4), (s * 2.6 + 1.2, 2, 13), T, grain='z')
        y, z = 5, 5
    else:
        m.box((-4, 1, -11), (4, 9, -2), T, grain='y').box((-3.6, 5, -8), (3.6, 17, 1), K, ('x', 22.5, (0, 8, -4)), grain='y').box((-3.4, 8, -2), (3.4, 17, 3.4), T, grain='y').box((-1, .4, -20), (1, 2.6, -11), K, grain='z')
        for s in (-1, 1): m.box((s * 2.4 - 1.2, 0, 0), (s * 2.4 + 1.2, 10, 2.6), T, grain='y').box((s * 2.4 - 1.3, 0, 1), (s * 2.4 + 1.3, 1.6, 4), T).box((s * 4 - 1.4, 0, -9), (s * 4 + 1.4, 5, -2), T, grain='z').box((s * 4 - 1.2, 0, -3), (s * 4 + 1.2, 1.6, 1), T)
        y, z = 15, 0
    m.box((-3, y, z - 1), (3, y + 6.4, z + 4), T).box((-3.1, y + 4.6, z - 1.2), (3.1, y + 6.6, z + 3), K).box((-1.7, y + .6, z + 4), (1.7, y + 3.6, z + 9.4), K, grain='z').box((-1.5, y + .2, z + 4), (1.5, y + 1, z + 8.6), T).box((-.8, y + 2.8, z + 9.2), (.8, y + 4, z + 10), flat('101018')).box((-3.3, y - 1, z - 1.4), (3.3, y + .4, z + 4), Mat('red', pb._leather, .6))
    for s in (-1, 1): m.box((s * 2.2 - 1, y + 6.2, z), (s * 2.2 + 1, y + 10.4, z + 1.4), K, grain='y', paint={'south': Mat('coral', _smooth, .4, -1)}); m.box((s * 1.5 - .6, y + 4, z + 4), (s * 1.5 + .6, y + 5.1, z + 4.15), flat('301a12')).box((s * 1.5 - .1, y + 4.6, z + 4.15), (s * 1.5 + .4, y + 5, z + 4.2), flat('ffffff'))
    return m.done(.56)


def shepherd_sit():
    """German shepherd sitting, ears up, red collar. 85 cm high."""
    return _shepherd('shepherd_sit', False)


def shepherd_lie():
    """German shepherd lying like a sphinx."""
    return _shepherd('shepherd_lie', True)


# ------------------------------------------------------------------ the end
def shepherd_bones():
    """What is left of the shepherd: skull, ribs and spine on the ground, still in his collar."""
    m = M('shepherd_bones'); B = Mat('ivory', _smooth, .8, .8)
    m.box((-.8, 2.4, -15), (.8, 3.8, 5), Mat('ivory', lambda c: 4.4 - 1.6 * (np.floor(c.Z / 1.1) % 2), .4), grain='z')
    for q in range(6):
        for s in (-1, 1): m.box((s * .8, 2.8, 2.6 - q * 2), (s * 4.2, 3.4, 3.2 - q * 2), B, grain='x').box((s * 3.8, .4, 2.6 - q * 2), (s * 4.4, 3.4, 3.2 - q * 2), B, grain='y')
    m.box((-2.6, 0, 7), (2.6, 4.6, 11), B).box((-1.6, 0, 11), (1.6, 2.6, 16), B, grain='z')
    for s in (-1, 1): m.box((s * 1.4 - .8, 2, 10.9), (s * 1.4 + .8, 3.6, 11.1), flat('1a1a24')).box((s * 5, 0, -13), (s * 5.8, .8, -5), B, grain='z').box((s * 5.4, 0, -5), (s * 6, .8, 1), B, ('y', s * 22.5, (s * 5.4, 0, -5)), grain='z').box((s * 5.6, 0, 3), (s * 6.4, .8, 11), B, ('y', -s * 22.5, (s * 5.6, 0, 3)), grain='z').box((s * 1.4 - .3, 0, 15.2), (s * 1.4 + .3, .8, 15.8), flat('fffaee'))
    m.box((-2.6, 2.6, -16.6), (2.6, 4.2, -14.4), B); m.box((-3, .1, 5.4), (3, 1.2, 6.8), Mat('red', pb._leather, .6)).box((-3, 1.2, 5.4), (-2.4, 4.4, 6.8), Mat('red', pb._leather, .6)).box((2.4, 1.2, 5.4), (3, 4.4, 6.8), Mat('red', pb._leather, .6)); m.box((-1, 0, -26), (0, .7, -17), B, ('y', 22.5, (0, 0, -17)), grain='z')
    return m.done(.62)


def glove():
    """One long white glove, a lady's, palm down."""
    m = M('glove'); W = Mat('white', _cloth, .6, .6); m.box((-1.7, 0, -11), (1.7, 1.3, 0), W, grain='z').box((-2, 0, -12), (2, 1.6, -10.6), W).box((-2.2, 0, 0), (2.2, 1.2, 4.4), W)
    for q, (x, l) in enumerate(((-1.7, 3.4), (-.55, 4.4), (.6, 4), (1.7, 2.8))): m.box((x - .45, 0, 4.2), (x + .45, .9, 4.2 + l), W, grain='z')
    m.box((2, 0, .4), (3, 1, 4), W, ('y', 45, (2.2, 0, 1)), grain='z')
    for q in range(3): m.box((-.2, 1.3, -9 + q * 1.6), (.3, 1.6, -8.5 + q * 1.6), IVORY)
    return m.done(.34)


SHOE = {'k': ('black', 'black'), 'b': ('leather', 'black'), 'r': ('red', 'leather'), 'w': ('white', 'coral'), 'g': ('sage', 'leather'), 'y': ('straw', 'leather')}


def _shoe(m, x, y, z, yaw, kind='b', heel=False, side=0):
    i = m.n(); a, s = SHOE[kind]; U, S_ = Mat(a, pb._leather, .8, .5), Mat(s, _smooth, .4)
    if heel: m.box((-1.4, .4, 1), (1.4, 1, 6), S_, grain='z').box((-1.3, 1, 2.4), (1.3, 2.4, 6), U, grain='z').box((-1.2, 2, -3), (1.2, 2.6, 1.4), S_, ('x', 22.5, (0, 1, 1))).box((-1.3, 2.4, -3.4), (1.3, 5, -1.6), U).box((-.5, 0, -3.2), (.5, 2.6, -2.2), S_, grain='y')
    else: m.box((-1.7, 0, -5), (1.7, .9, 6), S_, grain='z').box((-1.6, .9, .4), (1.6, 3, 5.6), U, grain='z').box((-1.6, .9, -5), (1.6, 5, -2), U, grain='y').box((-1.6, .9, -2), (-1, 4, .6), U).box((1, .9, -2), (1.6, 4, .6), U).box((-1, .9, -2), (1, 1.2, .6), BLACK).box((-.9, 3, .6), (.9, 3.4, 3), Mat('linen', _cloth, .3))
    if side: m.turn(i, 'z', 90 * side, (0, 1.7, 0)); m.shift(i, y=.1)
    if yaw: m.turn(i, 'y', yaw)
    m.shift(i, x, y, z)


def _pile(name, seed, kinds, n):
    m = M(name); r = np.random.default_rng(seed)
    for q in range(n):
        lv = 0 if q < n * .62 else 1 if q < n * .9 else 2; R = (15, 9, 4)[lv]; a, d = r.uniform(0, 6.28), R * math.sqrt(r.random())
        _shoe(m, d * math.cos(a), lv * 3.6, d * math.sin(a), int(r.integers(0, 4)) * 90 + (22.5 if r.random() < .5 else 0), kinds[int(r.integers(len(kinds)))], r.random() < .3, 0 if r.random() < .7 else 1)
    return m.done(.52)


def shoes_a():
    """Heap of shoes, one metre across: men's, brown and black."""
    return _pile('shoes_a', 1, 'kbbkyb', 13)


def shoes_b():
    """Heap of shoes: ladies' and children's, red, white, green."""
    return _pile('shoes_b', 2, 'rwgwrb', 13)


def shoes_c():
    """A few shoes lying apart."""
    return _pile('shoes_c', 3, 'bkwyr', 5)


def swallow():
    """Swallow burnt on the wire, one wing open. Lies on the ground or hangs over a wire."""
    m = M('swallow'); K = Mat('black', _feather, .4, .8); m.box((-1.6, 0, -4), (1.6, 2.4, 3), K, grain='z').box((-1.2, .4, 3), (1.2, 2.6, 5.4), K).box((-.4, 1, 5.4), (.4, 1.6, 6.8), IRON).box((-.9, .2, 2.6), (.9, 1.6, 4), Mat('red', _smooth, .2, -.6)).box((1.4, .6, -5), (8.6, 1, 1.4), K, ('y', -22.5, (1.4, 0, 0)), grain='x').box((-6, .2, -5.6), (-1.4, .6, .6), K, ('y', 45, (-1.4, 0, 0)), grain='x')
    for s in (-1, 1): m.box((s * .8 - .4, .8, -10), (s * .8 + .4, 1.2, -4), K, ('y', -s * 22.5, (s * .8, 0, -4)), grain='z')
    return m.done(.3)


def voucher():
    """Bundle and loose sheets of the company's ham vouchers, a rubber stamp beside them."""
    m = M('voucher'); i = canvas(34, 18, 'f5ebd2', 255); i[0] = i[-1] = rgba('7f1624'); i[:, 0] = i[:, -1] = rgba('7f1624'); disc(i, 11, 9, 6, 5, 'e2805f'); disc(i, 12, 9, 3.4, 2.8, 'f9cdcd'); i[8:10, 3:6] = rgba('eadabb'); i[4:6, 20:31] = rgba('301a12'); i[8:14:2, 20:29] = rgba('a08763')
    for q, (x, z, a) in enumerate(((0, 0, 0), (-9, 3, 22.5), (8, -4, -22.5), (6, 5, 45))): j = m.n(); m.box((-6, 0, -3.2), (6, 1.8 if q == 0 else .2 + q * .1, 3.2), PAPER, paint={'up': i}); m.turn(j, 'y', a) if a else None; m.shift(j, x, 0, z)
    m.box((-6.2, 1.8, -.8), (6.2, 2, .8), Mat('red', _smooth, .2)); m.cyl((-12, -4), 1.5, 0, 1.4, BLACK); m.cyl((-12, -4), .7, 1.4, 5, WALNUT); m.cyl((-12, -4), 1.3, 5, 6.6, WALNUT); return m.done(.36)


def balloon_model():
    """Mr Herbert's captive balloon as a sample on a stand: striped silk, wicker car, sandbags."""
    m = M('balloon_model'); S_ = Mat(np.concatenate([RAMP['red'], RAMP['linen']]), lambda c: 3.6 + 7.6 * (((np.degrees(np.arctan2(c.W[..., 2], c.W[..., 0])) + 11) // 22.5) % 2), 0); CR = Mat(np.concatenate([RAMP['red'], RAMP['linen']]), lambda c: 3.6 + 7.6 * (((np.degrees(np.arctan2(c.W[..., 2], c.W[..., 0])) + 11) // 22.5) % 2), 0)
    for y0, y1, r in ((16, 18, 3.4), (18, 21, 6), (21, 25, 8.4), (25, 32, 9.6), (32, 36, 8.4), (36, 39, 6), (39, 40.6, 3)): m.cyl((0, 0), r, y0, y1, S_, n=16, capmat=CR)
    m.box((-2.4, 5, -2.4), (2.4, 9, 2.4), WICKER)
    for x in (-2, 2):
        for z in (-2, 2): m.box((x - .15, 9, z - .15), (x + .15, 17, z + .15), LINEN)
    m.cyl((0, 0), 5, 0, 1.4, MAHOGANY); m.box((-.4, 1.4, -.4), (.4, 5, .4), BRASS); return m.done(.42)


# ------------------------------------------------------------------ electric light
MILK = Mat(np.array([rgba(c) for c in ('d9b25e', 'ecc878', 'f8dc98', 'ffeab4', 'fff2cc', 'fff8e2', 'ffffff')]), lambda c: 3.2 + 1.8 * noise(c.X / 5, c.Y / 5, c.Z / 5), .4)


def lamp_twin():
    """Head of the company's street lamp: iron arm with two milk-glass globes, lit. Stands on top of a post; 1.5 m wide."""
    m = M('lamp_twin'); K = Mat('sage', _metal, .7, -.4); m.box((-1, 0, -1), (1, 9, 1), K, grain='y'); m.cyl((0, 0), 1.8, 8.6, 10, K); m.box((-.4, 10, -.4), (.4, 13, .4), K, grain='y')
    for s in (-1, 1):
        m.box((s * 1, 6.4, -.6), (s * 9, 7.4, .6), K, grain='x'); m.box((s * 1, 3, -.4), (s * 6.4, 3.8, .4), K, ('z', s * 22.5, (s * 1, 3.4, 0)), grain='x'); m.cyl((s * 9, 0), 2, 7.4, 8.8, K)
        for r, a, b in ((3, 8.8, 10), (4.2, 10, 15), (3, 15, 16.4)): m.cyl((s * 9, 0), r, a, b, MILK, light=15)
        m.cyl((s * 9, 0), 1.2, 16.4, 17.4, K)
    return m.done(1.)


def lamp_one():
    """The same with a single globe on top, for paths and terraces."""
    m = M('lamp_one'); K = Mat('sage', _metal, .7, -.4); m.box((-1, 0, -1), (1, 3, 1), K, grain='y'); m.cyl((0, 0), 2.4, 3, 4.4, K)
    for r, a, b in ((3.2, 4.4, 5.6), (4.6, 5.6, 11), (3.2, 11, 12.6)): m.cyl((0, 0), r, a, b, MILK, light=15)
    m.cyl((0, 0), 1.3, 12.6, 14, K); return m.done(1.)


def bulb_string():
    """Three metres of wire with seven coloured bulbs, hanging in a curve; its two ends meet the next string at the same height (its highest point)."""
    m = M('bulb_string'); K = flat('1a1a24'); f = lambda x: 9 * (x / 24) ** 2; cols = ('fff2cc', 'ffb04a', 'ff7a5a', 'fff2cc', '9ad8b0', 'ffd24a', 'f49ac0')
    for q in range(24): x = -24 + q * 2; a, b = f(x), f(x + 2); m.box((x, min(a, b) + 8, -.25), (x + 2, min(a, b) + 8 + max(.5, abs(b - a)), .25), K)
    for q in range(7):
        x = -20.6 + q * 6.86; y = f(x) + 8; m.box((x - .6, y - 1.6, -.6), (x + .6, y + .2, .6), K); m.box((x - 1.1, y - 4.4, -1.1), (x + 1.1, y - 1.6, 1.1), flat(cols[q]), light=15).box((x - 1.4, y - 3.9, -.8), (x + 1.4, y - 2.1, .8), flat(cols[q]), light=15)
    return m.done(1.)


def pendant():
    """Hanging lamp: cord, green enamel shade, white inside, lit bulb. Hangs from its highest point, 80 cm."""
    m = M('pendant'); m.box((-.4, 7, -.4), (.4, 14, .4), BLACK, grain='y'); m.cyl((0, 0), 1.6, 5.4, 7.4, BRASS)
    for r, a, b in ((3, 4.4, 5.6), (5.4, 3, 4.5), (7.6, 1.6, 3.1)): m.cyl((0, 0), r, a, b, Mat('green', _paint, .8, .2), n=16, capmat=None)
    m.cyl((0, 0), 6.6, 1.3, 1.7, flat('fff4d0'), n=16, light=12); m.cyl((0, 0), 1.7, -1.2, 1.4, flat('fff8dc'), light=15); return m.done(.9)


# ------------------------------------------------------------------ on the walls: back at z = 0
def _frame(m, x, y, w, h, pic, mat=WALNUT, z=0.):
    m.box((x - w / 2 - .8, y - h / 2 - .8, z), (x + w / 2 + .8, y + h / 2 + .8, z + 1), mat); m.box((x - w / 2, y - h / 2, z + 1), (x + w / 2, y + h / 2, z + 1.06), None, faces='south', paint={'south': pic})


def _photo(w, h, seed):
    """Brown photograph: a house, a ship, two people, a palm, a dog - whatever the seed says."""
    r = np.random.default_rng(seed); W, H = w * 2, h * 2; yy, xx = np.mgrid[0:H, 0:W]; i = tone('paper', 3.4 + 1.6 * (1 - yy / H) + .5 * noise(xx / 5, yy / 5, seed)); hor = int(H * .68); i[hor:] = tone('leather', 3.2 + .5 * noise(xx / 4, yy / 3, seed + 4))[hor:]; k = seed % 5; d = rgba('47281a'); l = rgba('f6ecd6')
    if k == 0: i[hor - 7:hor, W // 4:W * 3 // 4] = l; i[hor - 9:hor - 7, W // 4 - 1:W * 3 // 4 + 1] = d; i[hor - 5:hor - 2, W // 3:W // 3 + 2] = d; i[hor - 5:hor - 2, W * 2 // 3 - 2:W * 2 // 3] = d
    elif k == 1: i[hor - 3:hor, 3:W - 3] = d; i[hor - 6:hor - 3, W // 3:W * 2 // 3] = l; i[hor - 10:hor - 6, W // 2 - 1:W // 2 + 1] = d
    elif k == 2:
        for x in (W // 3, W * 2 // 3): i[hor - 9:hor - 6, x - 1:x + 2] = rgba('dca883'); i[hor - 6:hor + 2, x - 2:x + 3] = d if x < W // 2 else l
    elif k == 3: line(i, W // 2, hor, W // 2 + 2, 5, '47281a', 1); [line(i, W // 2 + 2, 5, W // 2 + 2 + a, 5 + b, '3a402a') for a, b in ((-6, 3), (6, 3), (-4, -2), (4, -2), (0, 6))]
    else: i[hor - 4:hor, W // 3:W * 2 // 3] = d; i[hor - 7:hor - 3, W * 2 // 3 - 2:W * 2 // 3 + 2] = d; i[hor:hor + 3, W // 3] = d; i[hor:hor + 3, W * 2 // 3 - 1] = d
    i[0] = i[-1] = l; i[:, 0] = i[:, -1] = l; return i


def _photos(name, seed, spots):
    m = M(name)
    for q, (x, y, w, h) in enumerate(spots): _frame(m, x, y, w, h, _photo(w, h, seed + q), (WALNUT, BRASSP, OAK, EBONY)[(q + seed) % 4])
    return m.done(1.)


def photos_a():
    """Six family photographs in a loose group, 1.6 m wide."""
    return _photos('photos_a', 1, ((-8, 7, 8, 6), (2, 9, 6, 9), (9.4, 6, 5, 7), (-7, -2, 6, 5), (1.6, -3, 7, 6), (10, -4, 6, 5)))


def photos_b():
    """Four photographs: the house they left behind, the ship, the two of them."""
    return _photos('photos_b', 12, ((-6, 5, 9, 7), (6, 6, 7, 9), (-7, -5, 6, 6), (4.6, -5, 10, 7)))


def calendar():
    """The company's calendar: a girl with a bunch of bananas, the days crossed off as far as Saturday."""
    m = M('calendar'); i = canvas(22, 36, 'f6ecd6', 255); i[2:20, 2:20] = tone('sky', 4 + .8 * noise(np.arange(18)[None] / 5, np.arange(18)[:, None] / 4)); disc(i, 11, 8, 3, 3.6, 'dca883'); i[4:7, 8:14] = rgba('301a12'); i[12:20, 7:16] = rgba('c93c33'); disc(i, 14.5, 14, 4, 2.4, 'fcdb45'); i[13, 11:18] = rgba('cf9417'); i[22:24, 4:18] = rgba('7f1624')
    for y in range(26, 35, 3):
        for x in range(3, 20, 3): i[y:y + 2, x:x + 2] = rgba('7f1624' if y < 32 or x < 12 else 'c0a882')
    m.box((-5.5, 0, 0), (5.5, 18, .5), PAPER, paint={'south': i}); m.box((-6, 17.6, 0), (6, 18.6, .8), WALNUT, grain='x'); m.cyl((0, 19.6), .7, 0, 1, BRASS, axis='z'); return m.done(1.)


def pegs():
    """Row of pegs with a panama, a rain coat, a net bag of lemons and an umbrella."""
    m = M('pegs'); m.box((-14, 16, 0), (14, 19, 1), OAK, grain='x')
    for q in range(5): m.box((-11.4 + q * 5.6, 16.8, 1), (-10.6 + q * 5.6, 17.8, 3.4), BRASS, grain='z')
    m.box((-8, 0, .8), (-3.4, 16.6, 3), Mat('olive', _cloth, .5, .4), grain='y').box((-9.4, 6, .8), (-8, 15, 2.6), Mat('olive', _cloth, .5), grain='y').box((-3.4, 6, .8), (-2, 15, 2.6), Mat('olive', _cloth, .5), grain='y')
    m.cyl((-11, 14), 4, 1.6, 2.4, STRAW, axis='z'); m.cyl((-11, 14.4), 2.4, 2.4, 5, STRAW, axis='z'); m.box((4.6, 8, 1), (8, 13, 4), Mat('yellow', _glaze, .7, .4)).box((6, 13, 1.6), (6.6, 17, 2.2), LINEN); m.box((10.8, -2, 1), (12.4, 15, 2.8), BLACK, grain='y').box((11.2, 15, 1.6), (12, 17.6, 2.2), OAK).box((11.4, -4, 1.6), (11.8, -2, 2), STEEL); return m.done(1.)


def mirror_oval():
    """Oval mirror in a gilt frame."""
    m = M('mirror_oval'); i = canvas(24, 34); yy, xx = np.mgrid[0:34, 0:24]; q = ((xx - 11.5) / 12) ** 2 + ((yy - 16.5) / 17) ** 2; i[q <= 1] = rgba('d2a03f'); i[(q <= .8)] = tone('sky', 4 + 1.2 * np.sin((xx + yy) / 7.))[q <= .8]; i[(q <= .8) & (np.abs(xx + yy - 26) < 2)] = rgba('fafcfb'); i[(q > .8) & (q <= .9)] = rgba('82561f')
    m.box((-6, 0, 0), (6, 17, .9), None, faces='south', paint={'south': i}); m.box((-2, 16.6, 0), (2, 18.4, 1), GOLD_); return m.done(1.)


def plates():
    """Five painted plates on the wall in an arc, 1.7 m wide."""
    m = M('plates'); 
    for q, (x, y, r, c) in enumerate(((-11.4, 0, 2.6, '3060a1'), (-5.8, 2.6, 2.9, 'c93c33'), (0, 3.8, 3.4, '235636'), (5.9, 2.6, 2.9, '3060a1'), (11.4, 0, 2.6, 'cf9417'))):
        s = int(r * 4); i = canvas(s, s); disc(i, s / 2, s / 2, s / 2, s / 2, 'fafcfb'); disc(i, s / 2, s / 2, s / 2 - 1, s / 2 - 1, c); disc(i, s / 2, s / 2, s / 2 - 2, s / 2 - 2, 'fafcfb'); disc(i, s / 2, s / 2, 1.6, 1.6, c); m.box((x - r, y - r, .2), (x + r, y + r, .8), None, faces='south', paint={'south': i})
    return m.done(1.)


def barometer():
    """Banjo barometer; it has said 'change' since the company came."""
    m = M('barometer'); m.box((-1.6, 7, 0), (1.6, 19, 1.4), MAHOGANY, grain='y').box((-.5, 8.6, 1.4), (.5, 17, 1.7), IVORY); m.cyl((0, 4), 4, 0, 2, MAHOGANY, axis='z', n=16); f = canvas(14, 14); disc(f, 7, 7, 7, 7, 'd2a03f'); disc(f, 7, 7, 6, 6, 'f6ecd6'); line(f, 7, 7, 10, 3, '7f1624')
    m.box((-3.4, .6, 2), (3.4, 7.4, 2.05), None, faces='south', paint={'south': f}); m.cyl((0, 20), 1.8, 0, 1.4, MAHOGANY, axis='z'); return m.done(.85)


def pennants():
    """College pennants and a crossed pair of oars, for bachelors."""
    m = M('pennants')
    for q, (y, c, t) in enumerate(((8, 'red', 'c'), (1, 'blue', 'y'), (-6, 'green', 'm'))):
        i = canvas(40, 12); yy, xx = np.mgrid[0:12, 0:40]; k = np.abs(yy - 5.5) < 6 * (1 - xx / 40.); i[k] = RAMP[c][3]; i[k & (xx < 3)] = RAMP['linen'][4]; i[k & (np.abs(yy - 5.5) < 1) & (xx > 6) & (xx < 28) & (xx % 4 < 3)] = RAMP['linen'][5]; m.box((-11 + q * 2, y - 3, .1), (9 + q * 2, y + 3, .3), None, faces='south', paint={'south': i}, rot=None)
    return m.done(1.)


def fish_trophy():
    """A tarpon on a varnished board: the largest thing the hydrologist ever took out of the river, except the river."""
    m = M('fish_trophy'); m.box((-14, -3, 0), (14, 8, 1), MAHOGANY, grain='x'); S_ = Mat('sage', pb._scales, .4, .9); m.box((-8, 0, 1), (8, 5.4, 3.6), S_, grain='x').box((8, 1, 1.2), (11.6, 4.6, 3.2), S_, grain='x').box((-11, 1.4, 1.4), (-8, 4, 2.8), S_, grain='x').box((-14, -1.4, 1.8), (-11, 7, 2.2), Mat('sage', _feather, .4), grain='y').box((-2, 5.4, 1.8), (3, 8.4, 2.2), Mat('sage', _feather, .4), grain='x').box((9.2, 3, 3.2), (10.2, 4, 3.3), flat('101018')).box((-4, -2.6, .9), (4, -1, 1.2), BRASSP); return m.done(1.)


GOLD_ = pb.GOLD
WALLS = ('photos_a', 'photos_b', 'calendar', 'pegs', 'mirror_oval', 'plates', 'barometer', 'pennants', 'fish_trophy')

# ------------------------------------------------------------------ furniture in one piece (one entity each instead of a dozen)
UP = {'red': 'crimson', 'green': 'green', 'pink': 'pink', 'brown': 'leather', 'blue': 'blue', 'orange': 'orange', 'lime': 'leaf', 'light_blue': 'sky'}
WOOD = {'dark': WALNUT, 'red': MAHOGANY, 'oak': OAK, 'white': Mat('enamel', _paint, .7, .2)}


def _desk(name, wood):
    """Writing desk of three cells: two pedestals of drawers, leather top, inkstand, blotter, letters. Back at z = -8."""
    m = M(name); W = WOOD[wood]; T = OAK if wood == 'white' else W; m.box((-24, 14.6, -8), (24, 16.4, 8.6), T, grain='x').box((-20, 16.4, -5), (20, 16.65, 7), Mat('green', pb._leather, .5, -.2)).box((-20.6, 16.4, -5.6), (20.6, 16.55, 7.6), BRASSP)
    for s in (-1, 1):
        m.box((s * 16 - 7.4, 1, -7.4), (s * 16 + 7.4, 14.6, 7.4), W, grain='y').box((s * 16 - 7.8, 0, -7.6), (s * 16 + 7.8, 1.4, 7.8), W, grain='x')
        for q in range(3): m.box((s * 16 - 6.4, 2.2 + q * 4.1, 7.4), (s * 16 + 6.4, 5.6 + q * 4.1, 8), W, grain='x', edge=1.4).box((s * 16 - 1.6, 3.5 + q * 4.1, 8), (s * 16 + 1.6, 4.3 + q * 4.1, 8.6), BRASS)
    m.box((-8.6, 11.8, -7), (8.6, 14.6, 7.4), W, grain='x').box((-8.6, 2, -7.4), (8.6, 14, -6.8), W, grain='x')
    pg = canvas(14, 20, 'f5ebd2', 255); pg[3:18:2, 2:12] = rgba('75808f'); m.box((-5, 16.65, -3), (2, 16.85, 6), PAPER, paint={'up': pg}).box((3, 16.65, -1), (10, 17, 5), Mat('crimson', pb._leather, .6)).box((3.4, 17, -.6), (9.6, 17.3, 4.6), PAPER); m.box((-3.4, 16.6, -6.4), (3.4, 17.8, -3.8), MAHOGANY); m.box((-2.6, 17.8, -5.8), (-1, 19.4, -4.4), flat('22427d')).box((1, 17.8, -5.8), (2.6, 19.4, -4.4), flat('7f1624')); m.rod((0, 17.8, -5), 'z', -22.5, 6, .4, IVORY)
    return m.done(1.)


def _sofa(name, c):
    """Settee of three cells, button-backed, carved rail, two bolsters. Back at z = -7."""
    m = M(name); U = Mat(UP[c], lambda q: _flatcloth(q) + .5 - 1.6 * (((q.iu % 12) == 5) & ((q.iv % 10) == 4)), .7); W = WALNUT
    for x in (-22, 20.4):
        for z in (-6, 5): m.box((x, 0, z), (x + 1.6, 3.6, z + 1.6), W, grain='y')
    m.box((-23.4, 3, -6.6), (23.4, 5, 7), W, grain='x')
    for q in range(3): m.box((-20.6 + q * 13.8, 5, -3.6), (-7 + q * 13.8, 8.8 + .2 * (q == 1), 7.2), U, grain='x')
    m.box((-21, 8, -6.6), (21, 18, -3.4), U, grain='x').box((-22, 17.6, -7), (22, 19.2, -3), W, grain='x').box((-9, 19.2, -6.6), (9, 20.6, -3.6), W, grain='x').box((-3, 20.4, -6.4), (3, 21.6, -3.8), W)
    for s in (-1, 1): m.box((s * 20.6, 5, -6.4), (s * 23.4, 12, 6.6), W, grain='z').box((s * 20.2, 12, -6), (s * 23.8, 13.6, 6.8), U, grain='z'); m.cyl((10.8, -.6), 2, *sorted((s * 14.4, s * 20.4)), U, axis='x')
    return m.done(1.)


def _armchair(name, c):
    """Club chair, back at z = -7."""
    m = M(name); U = Mat(UP[c], lambda q: _flatcloth(q) + .5 - 1.6 * (((q.iu % 12) == 5) & ((q.iv % 10) == 4)), .7); W = WALNUT
    for x in (-7, 5.6):
        for z in (-6, 5.4): m.box((x, 0, z), (x + 1.4, 2, z + 1.4), W)
    m.box((-7.4, 2, -6.6), (7.4, 5, 7), U, grain='x').box((-5, 5, -3.4), (5, 8.4, 7.4), U, grain='x').box((-6.6, 5, -7), (6.6, 18, -3.4), U, grain='y').box((-5, 17.6, -7.2), (5, 19, -3.2), U, grain='x')
    for s in (-1, 1): m.box((s * 5, 5, -5.6), (s * 8, 11, 7), U, grain='z').box((s * 4.8, 10.6, -5.6), (s * 8.2, 12.4, 7.4), U, grain='z')
    return m.done(1.)


def _bedside(name, wood):
    """Bedside table with a drawer and a book on its shelf; top at 15 pixels."""
    m = M(name); W = WOOD[wood]; m.box((-7.6, 13.6, -7.6), (7.6, 15, 7.6), W, grain='x').box((-6.4, 8.6, -6.6), (6.4, 13.6, 6.4), W, grain='x').box((-5.4, 9.6, 6.4), (5.4, 12.8, 7), W, grain='x', edge=1.4).box((-.8, 10.6, 7), (.8, 11.8, 7.8), BRASS).box((-6.2, 3, -6.2), (6.2, 4, 6.2), W, grain='x')
    for x in (-6.4, 5): [m.box((x, 0, z), (x + 1.4, 8.6, z + 1.4), W, grain='y') for z in (-6.4, 5)]
    m.box((-4, 4, -3), (3, 5.4, 3), Mat('crimson', pb._leather, .7)).box((-3, 5.4, -2.4), (3.4, 6.6, 2.6), Mat('blue', pb._leather, .7)); return m.done(1.)


def wash_basin():
    """Pedestal basin of 1920 with brass taps, glass shelf and mirror above; back at z = -8. 1.95 m high."""
    m = M('wash_basin'); m.cyl((0, -1), 2.6, 0, 11, ENAMEL); m.cyl((0, -1), 3.6, 0, 1.4, ENAMEL); m.box((-7.4, 11, -8), (7.4, 13, 6), ENAMEL).box((-7.4, 13, -8), (7.4, 15, -4.6), ENAMEL).box((-7.4, 13, -4.6), (-5.6, 15, 6), ENAMEL).box((5.6, 13, -4.6), (7.4, 15, 6), ENAMEL).box((-5.6, 13, 4.4), (5.6, 15, 6), ENAMEL).box((-5.6, 13, -4.6), (5.6, 13.6, 4.4), Mat('sky', _smooth, .3, .6))
    for x in (-3.4, 3.4): m.cyl((x, -6.4), .8, 15, 16.6, BRASS); m.box((x - 1.4, 16.4, -6.9), (x + 1.4, 17, -5.9), BRASS)
    m.box((-.5, 15, -6.8), (.5, 17.6, -5.8), BRASS).box((-.5, 16.8, -6.8), (.5, 17.6, -3), BRASS); m.box((-5.4, 20.4, -8), (5.4, 21, -5), _glass('a5cbe3', 150)).box((-4, 21, -7), (-3, 24, -6), Mat('pink', _glaze, .6)).box((-1.6, 21, -7.4), (.6, 22.4, -5.6), ENAMEL).box((3, 21, -7), (4, 23, -6), flat('75a9d5'))
    i = tone('sky', 4 + 1.1 * np.sin(np.add.outer(np.arange(22), np.arange(18)) / 5.)); m.box((-5.4, 24.6, -8), (5.4, 36, -7.4), BRASSP).box((-4.6, 25.4, -7.4), (4.6, 35.2, -7.3), None, faces='south', paint={'south': i}); m.ring((7.8, 11, 0), 2, .4, .4, BRASS, axis='x'); m.box((7.6, 4, -2), (8, 10, 2), WHITE); return m.done(.9)


def file_cabinet():
    """Oak filing cabinet, four drawers, one not quite shut, a hat on top; back at z = -8."""
    m = M('file_cabinet'); m.box((-7.4, 0, -8), (7.4, 30, 6.4), OAK, grain='y').box((-7.8, 30, -8), (7.8, 31.4, 7), OAK, grain='x')
    for q in range(4):
        z = 6.4 + (3.6 if q == 2 else 0); m.box((-6.6, 1.4 + q * 7.2, 6.4), (6.6, 7.8 + q * 7.2, z + .8), OAK, grain='x', edge=1.4).box((-2.4, 3.4 + q * 7.2, z + .8), (2.4, 4.2 + q * 7.2, z + 1.7), BRASS).box((-2, 5.4 + q * 7.2, z + .8), (2, 7 + q * 7.2, z + 1), PAPER)
    [m.box((-5.6, 22, 5 + k), (5.6, 23.6 + k % 2 * .5, 5.4 + k), PAPER) for k in range(4)]; return m.done(.96)


def iron_safe():
    """Safe with a wheel, a dial and gold lines; back at z = -8. 1.1 m high."""
    m = M('iron_safe'); K = Mat('green', _paint, .8, -1.4); m.box((-8, 1.4, -8), (8, 19, 6.6), K, grain='y').box((-8.4, 0, -8), (8.4, 1.6, 7), IRON, grain='x').box((-6.8, 2.8, 6.6), (6.8, 17.8, 7.6), K, grain='y', edge=1.4)
    for a, b in (((-6, 3.6, 7.6), (6, 4, 7.7)), ((-6, 16.6, 7.6), (6, 17, 7.7)), ((-6, 3.6, 7.6), (-5.6, 17, 7.7)), ((5.6, 3.6, 7.6), (6, 17, 7.7))): m.box(a, b, pb.GOLDP)
    m.ring((2, 9.4, 8.6), 3, .7, .7, BRASS, axis='z'); m.box((-.8, 9.1, 8.3), (4.8, 9.7, 8.9), BRASS).box((1.7, 6.6, 8.3), (2.3, 12.2, 8.9), BRASS); m.cyl((-3, 12.4), 1.4, 7.6, 8.8, BRASS, axis='z'); m.box((-3.4, 6, 7.6), (-2.6, 8, 8.6), BRASS); [m.box((-8.6, y, 3), (-7.8, y + 2.6, 6), IRON) for y in (4, 14)]; return m.done(1.)


def palm_pot():
    """Areca palm in a glazed pot on a small stand, 1.9 m."""
    m = M('palm_pot'); m.cyl((0, 0), 4.4, 1, 8, Mat('blue', _glaze, .7)); m.cyl((0, 0), 5.2, 7.4, 9, Mat('blue', _glaze, .7, .6)); m.cyl((0, 0), 5, 0, 1.2, WALNUT); m.cyl((0, 0), 4.2, 8.6, 9.2, Mat('leather', _smooth, .3)); L = Mat('green', lambda c: _feather(c) + .6 * (c.iu % 3 == 0), .3, .5); L2 = Mat('leaf', lambda c: _feather(c) + .6 * (c.iu % 3 == 0), .3, -.2)
    for q in range(8):
        i = m.n(); h = 26 + (q * 5) % 9; M_ = L if q % 2 else L2; m.rod((0, 9, 0), 'z', -22.5 if q % 3 else 0, h - 14, .8, Mat('leaf', _smooth, .3)); e = pb.models._rot('z', -22.5 if q % 3 else 0) @ np.array([0, h - 14, 0]) + np.array([0, 9, 0])
        m.box((e[0] - .5, e[1], -2.2), (e[0] + 7, e[1] + .4, 2.2), M_, ('z', 22.5, tuple(e)), grain='x'); f = pb.models._rot('z', 22.5) @ np.array([7.2, 0, 0]) + e; m.box((f[0] - .6, f[1] - .1, -1.8), (f[0] + 6, f[1] + .3, 1.8), M_, ('z', -22.5, tuple(f)), grain='x'); m.turn(i, 'y', 45 * q)
    return m.done(1.)


def tea_table():
    """Small white iron table with a pierced top, one leg, curled feet; top at 13 pixels."""
    m = M('tea_table'); W = WOOD['white']; m.cyl((0, 0), 7.4, 12, 13, Mat('enamel', lambda c: 4.6 - 1.8 * ((np.floor(c.W[..., 0] + 50) + np.floor(c.W[..., 2] + 50)) % 3 == 0), .4), n=16); m.cyl((0, 0), 7.6, 11.6, 12.6, W, n=16, cap=False); m.box((-.8, 1, -.8), (.8, 12, .8), W, grain='y'); m.cyl((0, 0), 1.6, 6, 7, W)
    for q in range(4): i = m.n(); m.rod((.4, 4.6, 0), 'z', -135, 6, .8, W); m.box((4, 0, -.7), (6, .8, .7), W); m.turn(i, 'y', 90 * q)
    return m.done(1.)


for _w in WOOD: globals()['desk_' + _w] = (lambda n, k: lambda: _desk(n, k))('desk_' + _w, _w); globals()['bedside_' + _w] = (lambda n, k: lambda: _bedside(n, k))('bedside_' + _w, _w)
for _c in UP: globals()['sofa_' + _c] = (lambda n, k: lambda: _sofa(n, k))('sofa_' + _c, _c); globals()['armchair_' + _c] = (lambda n, k: lambda: _armchair(n, k))('armchair_' + _c, _c)
SETS = [a + b for a, bs in (('desk_', WOOD), ('bedside_', WOOD), ('sofa_', UP), ('armchair_', UP)) for b in bs]

NAMES = SETS + """ham_hung wash_basin file_cabinet iron_safe palm_pot tea_table pendant photos_a photos_b calendar pegs mirror_oval plates barometer pennants fish_trophy lamp_twin lamp_one bulb_string car_orange car_orange_ruin car_black truck_company engine_stand tyre_stack toolbox telephone telephone_wall switchboard punch_clock adding_machine gauge_panel ham_pineapple pineapple drinks_tray fridge desk_fan
pill_jar microscope theodolite cloud_jar river_model lab_glass rackets croquet peacock peacock_walk quail shepherd_sit shepherd_lie shepherd_bones glove shoes_a shoes_b shoes_c swallow voucher balloon_model""".split()


# ------------------------------------------------------------------ two sounds
def event_telephone():
    """Telephone bell in an empty house: two gongs struck in turn twenty times a second, one second and a half long, twice, then nothing."""
    r = so.rng('telephone'); st = so.Stage(9.)
    for t0 in (.1, 4.3):
        for k in range(30): st.put(so.ding(1190 if k % 2 else 1480, .9 if k < 29 else 2.2), t0 + k * .05 + r.normal(0, .001), .20, 0, .5); st.put(so.struck([420, 910, 2100], [60, 90, 150], [1, .5, .3], .06), t0 + k * .05, .05, 0, .4)
    return st.mix(so.space(r, 1.3, .5, .004, [(.013, .4, 4000), (.027, .3, 3000)]))


def event_generator():
    """Power house (ring, 16 s): one big cylinder thumping, belt slap, sixty-cycle hum, brushes hissing."""
    r = so.rng('generator'); S = 16; n = S * so.SR; t = np.arange(n) / so.SR; st = so.Stage(S, True); T = 2 * math.pi
    for f, a in ((60, .5), (120, 1), (180, .12), (240, .4), (360, .2)): st.dry += .05 * a * np.sin(T * f * t) * so.wander(n, .5, r, .85, 1.1)
    st.dry += .010 * so.shaped(n, lambda f: so.bp(f, 1500, 6000, 1), r) * so.wander(n, 2, r, .6, 1.1)
    for k in range(32):
        a = k * .5 + r.normal(0, .003); st.put(so.struck([47, 71, 98, 150], [9, 13, 18, 30], [1, .8, .5, .3], .45, .004), a, .9, 0, .4); st.put(so.grain(r, .10, 120, 900, .1), a + .01, .12, 0, .4); st.put(so.struck([330, 760, 1500], [50, 70, 120], [1, .5, .3], .12), a + .24, .10, 0, .4)
    return st.mix(so.space(r, .8, .4, .004, [(.017, .3, 2500), (.031, .2, 2000)]))


so.SOUNDS['event.telephone'] = ([event_telephone], False, 28, 1.)          # registered here, so that sounds.build() keeps them in sounds.json once this module is imported
so.SOUNDS['event.generator'] = ([event_generator], True, 28, .8)


def build(names=NAMES, sound=True):
    """Write the models, textures and sounds of this module into the resource pack (a few seconds)."""
    for n in names: globals()[n]()
    if sound and not all(os.path.exists(os.path.join(rp.NS, 'sounds', so.files(e)[0] + '.ogg')) for e in OWN_SOUNDS): so.build(OWN_SOUNDS)


OWN_SOUNDS = ['event.telephone', 'event.generator']


def put(c, x, y, z, name, yaw=0, scale=None, pitch=0, extra='{}'):
    """Stand a prop with its middle over (x, z) on height y. scale: default is real size."""
    q = pb.BUILT[name]; s = scale or q.scale; c.prop(x, y + q.rise * s, z, name, s, yaw, pitch, extra)


def wall(c, x, y, z, face, name, scale=None):
    """Hang one of WALLS on the wall behind the cell (x, z); face = the way it looks, y = height of its middle."""
    q = pb.BUILT[name]; s = scale or q.scale; e = .015
    X, Z, a = {'south': (x + .5, z + e, 0), 'north': (x + .5, z + 1 - e, 180), 'east': (x + e, z + .5, -90), 'west': (x + 1 - e, z + .5, 90)}[face]
    c.prop(X, y, Z, name, s, a)
