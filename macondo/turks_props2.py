"""More models for the Street of the Turks (ids turks_*), registered next to those of turks_props and written by the same build()."""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import es
from .props_b import latin
from .turks_props import *
from .turks_props import _iron_cross, _mosaic, _pts, _rugart, _striped, _wreath, GLOW, RUGS, prop, hs
from .turks_walls import CAMEL, PALM, STAR8, sprite

GLOWS = lambda h, a=255, lv=.7: flat(h, base=lv, mottle=.3, alpha=a, ao=0, bev=0)
MARBLE = Mat([R('a89f9a cfc7c0 ece7e0 fbf9f4 ffffff'), R('8f8a90 b0aab0 cfcad0')], lambda c: (.74 + .1 * vn(c.W[..., 0] / 3, c.W[..., 1] / 6, c.W[..., 2] / 3, 4), (abs(vn(c.W[..., 0] / 5 + 9, c.W[..., 1] / 4, c.W[..., 2] / 5, 6) - .5) < .018).astype(int)), gloss=.25, ao=.6)


def say(im, x, y, t, c, font, size):
    """A line of letters into a picture, x its middle, standing on row y."""
    a = np.array(im.convert('RGBA')); latin(a, x, y, t, c, font, size, at='m'); im.paste(Image.fromarray(a).convert(im.mode))


# ------------------------------------------------------------------ Crespi
@prop('marble_col', 2.)
def marble_col(p):
    """Marble column with a gilt acanthus capital. 8 wide, 40 high."""
    g = flat('1d3a34 2c5a4c 3f7a62 5a9a80', mottle=.5, scale=1.4, gloss=.4)
    p.box((-4, 0, -4), (4, 1.4, 4), g); p.lathe(0, 0, [(1.4, 2.2, 3.6), (2.2, 2.8, 3.9), (2.8, 3.4, 3.2)], M_GOLD, 16)
    fl = Mat([R('8f8780 beb5ae e4ddd5 f8f5ef ffffff')], lambda c: .74 - .2 * (c.i % 3 == 0) + .06 * vn(c.W[..., 0] / 2, c.W[..., 1] / 5, c.W[..., 2] / 2, 4), gloss=.2, ao=.5)
    p.rod('y', (0, 0), 3.4, 33, 2.7, fl, 16); p.rod('y', (0, 0), 11.6, 12.4, 3, M_GOLD, 16); p.lathe(0, 0, [(33, 33.8, 3.1), (33.8, 35, 2.8), (35, 36.4, 3.3), (36.4, 37.8, 3.9)], M_GOLD, 16)
    for k in range(8):
        with p.at(0, 0, 0, 'y', k * 45): p.box((-.9, 33.8, 2.6), (.9, 36.6, 3.5), M_GOLD); p.box((-.7, 36, 3.2), (.7, 37.6, 4.4), M_GOLD)
    p.box((-4.4, 37.8, -4.4), (4.4, 38.6, 4.4), M_GOLD); p.box((-4.8, 38.6, -4.8), (4.8, 40, 4.8), MARBLE)


@prop('harp', 1.)
def harp(p):
    """Gilded concert harp. 20 wide, 32 high, seen from its side."""
    G = flat('5a2c08 97500b d0800f f3b21c ffdb4a fff3a0', gloss=.5); p.box((-7, 0, -3.4), (8, 1.8, 3.4), G); p.box((-8, .2, -4), (-5.6, 1.4, 4), G); p.rod('y', (-6.8, 0), 1.8, 28, .9, G, 8); p.ball(-6.8, 29.6, 0, 1.6, G, 4)
    p.box((4.2, 1.4, -1.7), (7.4, 25, 1.7), wood('3a120d 7a2e14 b0541e d98a3a f0b468'), rot=('z', -22.5, (6, 1.4, 0)), art={'south': lambda d, w, h: [d.point((w // 2 + int(2 * math.sin(y * .5)), y), hx('f0c95c')) for y in range(3, h - 3)]})
    p.box((-7.6, 26.6, -.9), (.6, 28.6, .9), G); p.box((-.6, 24.8, -.9), (8, 26.8, .9), G, rot=('z', 22.5, (-.6, 25.8, 0))); p.box((7, 27.6, -1), (15.4, 29.4, 1), G); p.ball(15, 28.4, 0, 1.5, G, 3)
    for i in range(11): x = -5.4 + i * 1.7; y0 = max(2, (x - 4.6) * 2.42 + 2); p.box((x - .07, y0, -.07), (x + .07, 26.6 + max(0, x - 1) * .3, .07), flat(('f8f0dc ffffff', 'd03048 f08080')[i % 4 == 0], base=.8))


@prop('torchere', 1.)
def torchere(p):
    """Standing candelabrum, seven lights. 14 wide, 30 high."""
    p.lathe(0, 0, [(0, 1, 4.4), (1, 2, 3.2), (2, 4, 1.4), (4, 17, .7), (17, 19, 1.6), (19, 21, .8)], M_GOLD)
    for k in range(6):
        with p.at(0, 0, 0, 'y', k * 45 + (k > 2) * 45): p.box((-.35, 19, .6), (.35, 19.8, 6), M_GOLD); p.cube(0, 19.8, 5.8, 2.4, .5, 2.4, M_GOLD); p.cube(0, 20.3, 5.8, 1, 4 - (k % 3) * .7, 1, flat(CREAM)); flame(p, 0, 24.3 - (k % 3) * .7, 5.8, 1.1)
    p.cube(0, 21, 0, 2.6, .5, 2.6, M_GOLD); p.cube(0, 21.5, 0, 1.1, 4, 1.1, flat(CREAM)); flame(p, 0, 25.5, 0, 1.2)


def _scatter(cols, n, size, seed, a=255, lines=False):
    def art(d, w, h):
        r = np.random.default_rng(seed)
        for i in range(n):
            q = r.normal(0, .23, 2); x, y = w / 2 + q[0] * w, h / 2 + q[1] * h; s = r.uniform(.7, 1.2) * size; t = r.uniform(0, 6.3); c = cols[int(r.integers(len(cols)))]
            if not (3 < x < w - 4 and 3 < y < h - 4): continue
            u, v = (math.cos(t) * s, math.sin(t) * s), (-math.sin(t) * s * .62, math.cos(t) * s * .62); P = [(x + u[0] + v[0], y + u[1] + v[1]), (x - u[0] + v[0], y - u[1] + v[1]), (x - u[0] - v[0], y - u[1] - v[1]), (x + u[0] - v[0], y + u[1] - v[1])]
            d.polygon(P, fill=hx(c, a), outline=hx('8a7a60') if lines else None)
            if lines: [d.line((x - u[0] * .6 + v[0] * q_, y - u[1] * .6 + v[1] * q_, x + u[0] * .5 + v[0] * q_, y + u[1] * .5 + v[1] * q_), fill=hx('8a7a68')) for q_ in (-.5, 0, .5)]
    return art


prop('petals', 1.)(lambda p: p.plane('y', .3, (-20, -20), (20, 20), _scatter(('ffffff', 'f4eef0', 'e8dfe4'), 90, 1.3, 4), back=False))
prop('petals_violet', 1.)(lambda p: p.plane('y', .3, (-16, -16), (16, 16), _scatter(('8a5ab8', 'a87ad0', '6a3a94', 'f0e0f4'), 60, 1.2, 5), back=False))
prop('papers', 1.)(lambda p: p.plane('y', .3, (-18, -18), (18, 18), _scatter(('f1e6c8', 'e8dab4', 'f8f2e0'), 11, 5.4, 6, lines=True), back=False))
prop('straw', 1.)(lambda p: p.plane('y', .3, (-22, -22), (22, 22), lambda d, w, h: [d.line((x, y, x + int(5 * math.cos(t)), y + int(5 * math.sin(t))), fill=hx(('e0c050', 'c8a040', 'f0dc80')[i % 3])) for i in range(150) for x, y, t in (((hs(i, 1, 1) * .84 + .08) * w, (hs(i, 2, 1) * .84 + .08) * h, hs(i, 3, 1) * 6.3),) if (x / w - .5) ** 2 + (y / h - .5) ** 2 < .17], back=False))
prop('shavings', 1.)(lambda p: p.plane('y', .3, (-18, -18), (18, 18), _scatter(('e8c88a', 'd8a860', 'f4e0b0'), 80, 1.6, 8), back=False))
prop('scraps', 1.)(lambda p: p.plane('y', .3, (-18, -18), (18, 18), _scatter(('c03a30', '2a5aa8', 'e8b030', '3f8a5a', 'e67c8e', 'f1e4c8'), 34, 2.6, 9), back=False))


# ------------------------------------------------------------------ light that falls
def _beam(c):
    def art(d, w, h):
        px = d._image.load(); q = hx(c)
        for y in range(h):
            for x in range(w): u = abs((x + .5) / w - .5) * 2; px[x, y] = q[:3] + (int(150 * (1 - y / h) ** 1.15 * max(0, 1 - u * u)) + 4 * (u < .9),)
    def make(p): p.plane('z', 0, (-5, 0), (5, 47), art, d=1, light=15); p.box((0, 0, -5), (0, 47, 5), None, faces='east west', art={'east': art, 'west': art}, d=1, light=15, keep=True)
    return make


for _k, _c in (('blue', 'a8dcff'), ('gold', 'ffe9a8'), ('white', 'f6fbff')): prop('beam_' + _k, 1.6)(_beam(_c))


def _flecks(cols, n=230, sp=.3):
    def art(d, w, h):
        r = np.random.default_rng(len(cols[0]) + n)
        for i in range(n):
            t, q = r.uniform(0, 6.283), abs(r.normal(0, sp)); x, y = w / 2 + math.cos(t) * q * w * .62, h / 2 + math.sin(t) * q * h * .62; s = 1 + int(q * 3)
            if s < x < w - s and s < y < h - s: d.rectangle((x, y, x + s, y + s - (i % 2)), fill=hx(cols[i % len(cols)], int(150 - 190 * q)))
    return art


for _k, _c in (('warm', ('ffb040', 'ff6a3a', 'ffe070', 'ff90a0')), ('cool', ('6ad0ff', '90f0e0', 'c0a0ff', 'f0ffb0'))): prop('flecks_' + _k, 1.)(lambda p, c=_c: p.plane('y', .2, (-23, -23), (23, 23), _flecks(c), back=False, d=1, light=12)); prop('fleckwall_' + _k, 1.)(lambda p, c=_c: p.plane('z', .2, (-23, 0), (23, 46), _flecks(c), back=False, d=1, light=12))


# ------------------------------------------------------------------ the fortune alley
def _tent(a, b, lining):
    m = _striped(a, b, 6, 'z')
    def make(p):
        L = 23.8
        for s in (-1, 1): p.box((0, 0, -23.6), (s * L, .3, 23.6), m, rot=('z', -s * 22.5, (0, 0, 0)))
        ed = 22. * math.tan(math.radians(22.5))
        def tri(d, w, h): d.polygon([(0, h), (w / 2, 0), (w, h)], fill=hx(lining)); [d.line((w / 2, 0, w * k / 8, h), fill=hx(a)) for k in range(9)]
        def val(d, w, h):
            for x in range(w): t = abs(x % 12 - 5.5) / 6; e = h - 1 - int(4 * t * t); d.line((x, 0, x, e), fill=hx(a if x // 12 % 2 else b)); d.point((x, e), hx('f0c95c')); d.point((x, 0), hx('f0c95c'))
        for s in (-1, 1): p.plane('z', s * 23.6, (-22, -ed), (22, 0), tri); p.plane('z', s * 23.4, (-22, -ed - 4.6), (22, -ed + .2), val); p.box((s * 22, -ed - 4.6, -23.6), (s * 22, -ed + .2, 23.6), None, faces='east west', art={'east': val, 'west': val}, keep=True)
        for sx in (-1, 1):
            for sz in (-1, 1): p.box((sx * 21.4 - .6, -ed - 9, sz * 22.6 - .6), (sx * 21.4 + .6, -ed - 4, sz * 22.6 + .6), flat('97500b d0800f f3b21c'))
        p.rod('y', (0, 0), -1.6, .2, 2, M_GOLD, 8)
    return make


for _k, _v in (('violet', ('5a2a7a', 'c88a3a', '3a1a50')), ('teal', ('1f6a70', 'e0c890', '14444a')), ('night', ('1f2a5a', '5a6ab0', '141c40')), ('red', ('a02a24', 'e8a83a', '6a1814')), ('green', ('2f7a4a', 'e8d8a0', '1a4a2c')), ('black', ('1c1426', '8a4a9a', '0e0a14'))): prop('tent_' + _k, 1., floor=False)(_tent(*_v))


def _card(k):
    def art(d, w, h):
        d.rectangle((0, 0, w - 1, h - 1), fill=hx('efe2c0'), outline=hx('6a3a1a')); bg = ('2a5aa0', '1a1a40', 'b83a2a', '3a7a5a', '6a3a7a')[k]; d.rectangle((2, 2, w - 3, h - 3), fill=hx(bg)); c = w // 2; g = hx('f0c040'); W = hx('f8f0dc')
        if k == 0: d.ellipse((c - 3, 6, c + 2, 11), fill=g); [d.line((c, 8, c + 7 * math.cos(t * .785), 8 + 7 * math.sin(t * .785)), fill=g) for t in range(8)]; d.rectangle((3, 18, w - 4, h - 4), fill=hx('4a8a3a')); d.rectangle((c - 1, 15, c + 1, 21), fill=hx('d8a070'))
        if k == 1: d.ellipse((c - 4, 5, c + 3, 12), fill=g); d.ellipse((c - 2, 4, c + 5, 11), fill=hx(bg)); [d.point((4 + int(hs(i, 1, 1) * 8), 14 + int(hs(i, 2, 1) * 6)), W) for i in range(6)]; d.rectangle((3, 20, w - 4, h - 4), fill=hx('2a4a7a'))
        if k == 2: d.rectangle((c - 2, 8, c + 1, h - 5), fill=W); d.polygon([(c - 3, 8), (c, 4), (c + 2, 8)], fill=hx('6a3a1a')); [d.point((3 + int(hs(i, 3, 1) * 10), 4 + int(hs(i, 4, 1) * 17)), hx('ffe050')) for i in range(14)]
        if k == 3: d.ellipse((c - 5, 8, c + 4, 17), outline=g); [d.line((c, 12, c + 5 * math.cos(t * 1.047), 12 + 5 * math.sin(t * 1.047)), fill=g) for t in range(6)]; d.line((c, 17, c, h - 5), fill=g)
        if k == 4: d.polygon([(4, 17), (w - 5, 17), (w - 7, 21), (6, 21)], fill=hx('8a5a2a')); d.line((c, 17, c, 5), fill=hx('8a5a2a')); d.polygon([(c + 1, 6), (c + 1, 15), (c + 5, 15)], fill=W); d.polygon([(c - 1, 8), (c - 1, 15), (c - 4, 15)], fill=W); d.point((5, 23), hx('e060a0')); d.point((9, 23), hx('e060a0'))
    return art


@prop('tarot', 1.)
def tarot(p):
    """Five big cards nailed to the wall: sun, moon, tower, wheel, ship. 46 wide, 16 high."""
    for k, (dy, _) in enumerate(((0, 0), (2, 0), (3, 0), (2, 0), (0, 0))): x = -18.8 + 9.4 * k; p.box((x - 3.8, dy, -.3), (x + 3.8, dy + 13, 0), flat('efe2c0 d8c490'), art={'south': _card(k)}); p.cube(x, dy + 11.8, .1, .5, .5, .5, M_BRASS)


@prop('cuprack', 1.)
def cuprack(p):
    """Three shelves of cups turned over, every one with its own river of grounds. 40 wide, 24 high."""
    p.box((-20, 0, -4.4), (20, 24, -3.8), W_WALNUT)
    for j in range(3):
        y = 1 + j * 8; p.box((-20, y, -4), (20, y + .8, 1), W_WALNUT); p.box((-20, y - .1, .8), (20, y + 1.2, 1.2), M_BRASS)
        for i in range(8):
            x = -17 + i * 4.86; k = i + j * 3; b = ('cbd8ea f7fbfd ffffff', '8a3a2a c86a4a e8a080', '1f5a5a 3a8a88 7ac0b8')[k % 3]
            p.lathe(x, -1.4, [(y + .8, y + 3.2, 1.8), (y + 3.2, y + 4.2, 1.3)], china(b)); p.box((x - 1 + (k % 3) * .4, y + .9, .3), (x - .2 + (k % 2) * .8, y + 3.6 - (k % 4) * .5, .5), flat('1c0c06 3a1c0e'))
    for s in (-1, 1): p.box((s * 20, 0, -4.4), (s * 19.2, 24, 1.2), W_WALNUT)


@prop('dreamrack', 1.)
def dreamrack(p):
    """Bottled dreams, corked and labelled; some still move. 32 wide, 30 high."""
    p.box((-16, 0, -5), (16, 30, -4.4), W_EBONY)
    for s in (-1, 1): p.box((s * 16, 0, -5), (s * 15.2, 30, 1.4), W_EBONY)
    for j in range(3):
        y = .4 + j * 9.6; p.box((-16, y, -5), (16, y + .8, 1.4), W_EBONY)
        for i in range(5):
            x = -12.6 + i * 6.3; k = i * 3 + j * 5; h = 5.4 + (k % 3); g = ('3a6ad0 8ac0ff e0f4ff', 'a03a90 e080d0 ffd8f4', '2a9a7a 80e0b8 e0fff0', 'c08020 ffd060 fff4c0', '6a4ac0 b0a0ff ece8ff')[k % 5]
            p.box((x - 1.5, y + 1.4, -3), (x + 1.5, y + h - 1.4, -.2), GLOWS(g), light=13); p.box((x - 2.1, y + .8, -3.6), (x + 2.1, y + h - .4, .4), glass(GLASSW, 60, 190, 130)); p.cube(x, y + h - .4, -1.6, 2, 1.4, 2, flat('8a5a2a c89a5a')); p.box((x - 1.4, y + 1.8, .4), (x + 1.4, y + 3.6, .55), flat('f1e4c8 d8c490'))
    p.box((-17, 30, -5.4), (17, 31, 1.8), M_BRASS)


@prop('phrenology', .8)
def phrenology(p):
    """China head with its districts drawn on. 12 wide, 18 high."""
    def fn(c): k = (np.abs((c.W[..., 0] * .9 + c.W[..., 1] * .5) % 5 - 2.5) < .17) | (np.abs((c.W[..., 1] - c.W[..., 2] * .6) % 5.4 - 2.7) < .17); return .78, k.astype(int)
    m = Mat([R('9fb0c8 cbd8ea eef3f7 ffffff'), R('2c5bbd 1d3a8c')], fn, gloss=.4); p.box((-4, 0, -4), (4, 1.6, 4), W_EBONY); p.lathe(0, 0, [(1.6, 3, 3.2), (3, 6.4, 2.2)], m); p.box((-2.8, 5.4, -3.2), (2.8, 9, 3.4), m); p.ball(0, 11.6, -.4, 4.6, m, 5); p.box((-.7, 8, 3.2), (.7, 10, 4.6), m); [p.box((s * 2.2 - .5, 10, 3.4), (s * 2.2 + .5, 10.6, 3.8), flat('1d3a8c')) for s in (-.7, .7)]; p.box((-1.3, 6.7, 3.4), (1.3, 7.2, 3.7), flat('b05a5a')); p.box((-2.9, 11.6, 3), (-.5, 12.1, 4.2), flat('8a9ab0')); p.box((.5, 11.6, 3), (2.9, 12.1, 4.2), flat('8a9ab0')); [p.box((s * 4, 8.6, -1), (s * 4.8, 11, .8), m) for s in (-1, 1)]


@prop('oracle', 1.)
def oracle(p):
    """The bird's office: painted barrel organ with a hundred drawers of futures. 24 wide, 26 high."""
    m = flat('0d2018 1d5a3c 2f7a52 4a9a6a', gloss=.3); p.box((-12, 3, -6), (12, 18, 6), m); p.box((-12.6, 18, -6.6), (12.6, 19.4, 6.6), M_GOLD); p.box((-12.6, 2, -6.6), (12.6, 3, 6.6), M_GOLD)
    for x in (-11, 11):
        for z in (-5, 5): p.cube(x, 0, z, 1.4, 2, 1.4, W_WALNUT)
    def dr(d, w, h):
        for j in range(5):
            for i in range(8): x, y = 3 + i * 5.4, 4 + j * 5; d.rectangle((x, y, x + 4, y + 3), fill=hx(('d8a040', 'c83a30', 'e8d8a8', '3a7ac0')[(i * 3 + j) % 4]), outline=hx('5a2c08')); d.point((x + 2, y + 2), hx('fff3a0'))
    p.box((-11.4, 3.4, 6), (11.4, 17.6, 6.3), m, art={'south': dr}); p.rod('x', (9, 0), 12, 14, 2, M_BRASS, 8); p.box((13.4, 8.6, 0), (14.2, 9.4, 4.6), M_BRASS); p.box((13.4, 8.4, 4), (17, 9.6, 5.2), W_WALNUT)
    p.rod('y', (-7, 0), 19.4, 24, .5, M_BRASS); p.rod('x', (24, 0), -10, -4, .45, M_BRASS); b = flat(('8a1420 c8283a f05a4a')); p.box((-8.2, 24.4, -1.2), (-5.8, 28.4, 1.4), b); p.box((-8, 28.2, -1), (-6, 30.6, 1.6), b); p.box((-7.6, 28.8, 1.6), (-6.4, 29.8, 2.8), flat('1a1820 45424e')); p.box((-8.6, 24.6, -2.2), (-8.1, 28, .8), flat('2a6ac0 4a9aec')); p.box((-5.9, 24.6, -2.2), (-5.4, 28, .8), flat('2a6ac0 4a9aec')); p.box((-7.8, 19.8, -2.4), (-6.2, 25, -1.4), flat('c8283a f0b83a'))
    [p.box((-1 + i * 1.7, 19.4, -2), (-.2 + i * 1.7, 22.6 + (i % 3) * .5, 2), flat((ROSE, YELP, SKYB, CREAM)[i % 4], base=.7)) for i in range(6)]


@prop('globe_town', 1.)
def globe_town(p):
    """Macondo in a glass ball, all of it, with the wind just rising. 30 wide, 36 high on its brass foot."""
    p.lathe(0, 0, [(0, 1.2, 8), (1.2, 2.4, 6), (2.4, 5, 3), (5, 6.4, 5.4), (6.4, 7.6, 7)], M_BRASS, 16); cy = 20.6
    p.rod('y', (0, 0), 9.4, 10.6, 9.4, flat('5a3a1c 7a5430 9a7444'), 16); p.rod('y', (0, 0), 10.6, 12, 11, Mat([R('3a6a2a 5a8a3a 7aaa4a'), R('b08a58 d0ac78')], lambda c: (.6 + .3 * (vn(c.W[..., 0], c.W[..., 2], 0 * c.u, 3) - .5), ((abs(c.W[..., 2] - 1.2) < .9) | (abs(c.W[..., 0] + 1) < .6)).astype(int)), ao=.4), 16)
    p.box((-10, 11.95, -6.6), (9, 12.12, -5), flat('3a8ab8 7ac0e0', ao=0), light=6); wl, rf = ('f4ecd8 fffaf0', 'e8c0b0 f0d8c8', 'a8c8d8 d0e4ec', 'e8d090 f8e8b8'), ('7a2a1c b84a30 d86a48', '6a4a2a 9a7444', '7a2a1c b84a30')
    for i, (x, z) in enumerate(((-7.4, 3.4), (-4.4, 3.4), (1.8, 3.6), (4.6, 3.6), (7.4, 3), (-7.6, -1.6), (-4.6, -1.6), (4.8, -1.6), (7.6, -1.4), (-3.6, 6.8), (.4, 7), (4, 6.8), (-3.2, -9), (2, -8.8))):
        p.cube(x, 12, z, 2, 1.5, 1.6, flat(wl[i % 4], ao=.5)); p.cube(x, 13.5, z, 2.4, .5, 2, flat(rf[i % 3])); p.cube(x, 14, z, 1.6, .45, 1.1, flat(rf[i % 3]))
    p.cube(1.6, 12, -2, 2.2, 2.6, 2, flat('ffffff e8e0d4')); p.cube(1.6, 14.6, -2, 2.6, .6, 2.4, flat('b84a30')); p.cube(.2, 12, -2, 1.1, 5, 1.1, flat('ffffff e8e0d4')); p.cube(.2, 17, -2, .7, 1.2, .7, flat('b84a30'))
    for x, z, h in ((-9.4, 0, 2.6), (-2.6, .2, 2), (9.2, 5.4, 2.6), (6.2, 8, 2), (-6, 8, 2.4), (-6, -8, 3.2), (6, -8, 2.8), (3.6, .4, 1.8)): p.cube(x, 12, z, .4, h * .5, .4, flat('4a2c14')); p.cube(x, 12 + h * .4, z, 1.7, h * .7, 1.7, flat(LEAF, mottle=.6, scale=.6))
    for i in range(4): p.cube(-9 + i * 1.9, 12, 1.2, 1.6, 1, .9, flat('f0b820 ffe060' if i else '2a2a30 5a5a64'), light=4 if i else None)
    for i in range(30):                                          # the wind: dust, leaves, papers climbing in a spiral
        t = i * .75; q = 2.2 + i * .25; y = 15.4 + i * .52; r_ = min(q, 11.6 - max(0, y - 24) * .9); c = ('e8d8a8 fff4d0', 'c8a868', 'f0c830 fff080', '8a9a5a')[i % 4]; p.cube(r_ * math.cos(t), y, r_ * math.sin(t), .75, .28, .5, flat(c), light=8)
    p.ball(0, cy, 0, 13.6, glass('b8dcec d8f0f8 ffffff', 14, 30, 44), 8, 8, light=6)
    for ax in 'zx': p.ring(ax, (0, cy) if ax == 'z' else (cy, 0), 14.3, .55, -.3, .3, M_BRASS, 16)
    p.ball(0, cy + 14.8, 0, 1.1, M_BRASS, 3)


# ------------------------------------------------------------------ carpets, photographer, bath
@prop('carpet_fly', 1.)
def carpet_fly(p):
    """The one that does fly: a rug on the air, its ends lifting. 32 wide, 46 long."""
    im = Image.new('RGBA', (64, 96), (0, 0, 0, 0)); _rugart(RUGS['b'])(ImageDraw.Draw(im), 64, 96); m = flat(RUGS['b'][4])
    def part(z0, z1, y, a, o, r0, r1):
        def up(d, w, h): d._image.paste(im.crop((0, r0, 64, r1)).resize((w, h), 0), (0, 0))
        p.box((-16, y, z0), (16, y + .5, z1), m, rot=('x', a, (0, y, o)) if a else None, art={'up': up, 'down': up})
    part(-9, 9, 6, 0, 0, 30, 66); part(9, 18, 6, -22.5, 9, 66, 84); part(-18, -9, 6, 22.5, -9, 12, 30)
    c, s = math.cos(math.radians(22.5)), math.sin(math.radians(22.5)); part(9 + 9 * c, 15 + 9 * c, 6 + 9 * s, 22.5, 9 + 9 * c, 84, 96); part(-15 - 9 * c, -9 - 9 * c, 6 + 9 * s, -22.5, -9 - 9 * c, 0, 12)
    for sx in (-1, 1):
        for sz in (-1, 1): p.cube(sx * 15.6, 3.6, sz * 23, .9, 5, .9, flat('97500b d0800f f3b21c'))


@prop('groundglass', 1.)
def groundglass(p):
    """What the camera sees: everything on its head. 12 x 10."""
    def art(d, w, h):
        d.rectangle((0, 0, w, h), fill=hx('d8d4c8')); d.rectangle((0, h * .45, w, h), fill=hx('b8c8d4')); d.rectangle((0, 0, w, h * .3), fill=hx('a89880')); d.rectangle((0, h * .3, w, h * .36), fill=hx('8a9a9c'))
        for x, c, r in ((8, '3a3038', 5), (15, 'b04a5a', 4)): d.rectangle((x - 2, 4, x + 2, 11), fill=hx(c)); d.ellipse((x - 2, 11, x + 2, 15), fill=hx('d8a888')); d.rectangle((x - r // 2 - 1, 15, x + r // 2 + 1, 16), fill=hx(c))
    p.box((-6, 0, -.6), (6, 10, 0), M_BRASS); p.plane('z', .1, (-5.2, .8), (5.2, 9.2), art, back=False, light=9)


@prop('kurna', 1.)
def kurna(p):
    """Marble wash basin of the bath: brass tap, running water, blue tiles. 18 wide, 30 high, back at the north."""
    def tl(d, w, h): [d.rectangle((x, y, x + 3, y + 3), fill=hx(('1f6a80', '2a90a0', 'f0e4b8')[(x // 4 + y // 4) % 3])) for x in range(1, w - 1, 4) for y in range(1, h - 1, 4)]
    p.box((-9, 11, -8), (9, 30, -7), MARBLE); p.box((-7, 13, -7), (7, 27, -6.8), flat('1c6078'), art={'south': tl}); p.box((-9.6, 29, -8), (9.6, 31, -6), M_GOLD); p.box((-6, 0, -8), (6, 6, 3), MARBLE); p.box((-8, 6, -8), (8, 8, 6), MARBLE)
    for a, b in (((-9, 8, -8), (-7.4, 12, 7)), ((7.4, 8, -8), (9, 12, 7)), ((-9, 8, 5.4), (9, 12, 7))): p.box(a, b, MARBLE)
    p.box((-7.4, 10.4, -7), (7.4, 10.9, 5.4), flat('3a9ab8 7ad0e4 c8f4fa', mottle=.5, gloss=.8, alpha=235), light=5); p.box((-.8, 18, -7), (.8, 19.4, -2.4), M_BRASS); p.box((-1, 16.6, -3.4), (1, 19, -1.8), M_BRASS); p.box((-2.6, 20, -6.8), (2.6, 21, -5.8), M_BRASS); p.box((-.35, 10.8, -2.9), (.35, 16.6, -2.3), GLOWS('9adcf0 e8fcff', 190), light=8)
    p.box((-3, .4, 7.05), (2.4, 12, 7.2), GLOWS('9adcf0 e0f8ff', 90)); p.lathe(5, 2, [(12, 12.6, 1.6), (12.6, 14, 2.4)], M_COPPER)


@prop('fountain', 1.)
def fountain(p):
    """Low eight-sided fountain with a marble bowl. 32 wide, 22 high."""
    tl = Mat([R('0f4a5a 1f6a80 3a90a8'), R('d8c890 f0e4b8 fff8dc'), R('b84a30 d8763a')], lambda c: (.6, np.where(c.j % 7 < 1, 1, np.where((c.i // 3 + c.j // 3) % 3 == 0, 1, np.where((c.i // 3) % 5 == 0, 2, 0)))), gloss=.3)
    p.ring('y', (0, 0), 15.6, 2.4, 0, 5, tl, 8); p.ring('y', (0, 0), 16.2, 3.2, 5, 6, MARBLE, 8); p.rod('y', (0, 0), 0, 3.6, 13.6, flat('3a9ab8 7ad0e4 c8f4fa', mottle=.6, gloss=.7, scale=1.6), 8, light=5)
    p.lathe(0, 0, [(3.4, 5, 3.4), (5, 11, 1.7), (11, 12.4, 3), (12.4, 14, 5.6), (14, 15, 6.6)], MARBLE); p.rod('y', (0, 0), 14.6, 15.2, 5.6, flat('7ad0e4 c8f4fa ffffff', gloss=.8), 8, light=7); p.cube(0, 15, 0, .8, 5.4, .8, GLOWS('c8f0fa ffffff', 200), light=10)
    for k in range(8):
        with p.at(0, 0, 0, 'y', k * 45): p.box((-.4, 4, 6.2), (.4, 14.6, 6.6), GLOWS('b8e8f6 ffffff', 130), light=8)
    for k in range(5): p.box((3 + k * 1.3 * (-1) ** k, 3.7, -9 + k * 3), (5 + k * 1.3 * (-1) ** k, 4, -7.4 + k * 3), flat(('e67c8e ffd8e0', 'f0c040 fff0a0')[k % 2]))


# ------------------------------------------------------------------ shops
@prop('prizes', 1.)
def prizes(p):
    """Tiers of prizes nobody has ever carried home. 44 wide, 26 high."""
    for j in range(3): p.box((-22, 0, 2 - j * 5), (22, 5 + j * 6, 7 - j * 5), Mat([R(('8a2018 b83a30 d85a48', '1a3a5a 2a5a8a 4a80b0', 'a87820 e0b040 f4d070')[j]), R('efe2c0 fff8e0')], lambda c: (.6, (c.i // 6 % 2))))
    for j in range(3):
        for i in range(8 - j):
            x = -18.6 + i * 5.3 + j * 2.6; y, z = 5 + j * 6, 4.5 - j * 5; k = (i * 5 + j * 3) % 6; c = ('8a4a22 b87a3a', 'e67c8e ffbcc0', 'f0c040 fff0a0', '4a8ac0 90c8f0', '6a3a8a a070c0', 'c83a30 f07060')[(i + j * 2) % 6]
            if k in (0, 3): p.cube(x, y, z, 3, 3.4, 2.4, flat(c)); p.cube(x, y + 3.2, z, 2.6, 2.4, 2.4, flat(c)); [p.cube(x + s * 1.1, y + 5.2, z, .9, .9, .8, flat(c)) for s in (-1, 1)]; p.box((x - .5, y + 4, z + 1.2), (x + .5, y + 4.6, z + 1.6), flat('1a1010'))
            elif k in (1, 4): p.lathe(x, z, [(y, y + 3.4, 1.3), (y + 3.4, y + 5, .6)], glass('3a7a4a 8ac090 e0ffe8' if k == 1 else 'a05a20 e0a050 fff0c0', 150, 230, 200)); p.cube(x, y + 5, z, .8, .7, .8, flat('c89a5a'))
            elif k == 2: p.rod('z', (x, y + 2.3), z - .6, z + .6, 2.2, M_GOLD, 8); p.plane('z', z + .7, (x - 1.7, y + .6), (x + 1.7, y + 4), dial('b4b6cc e0dcd0 fbf5e4 fffdf4', '1a1e30', 2, 11), back=False, d=3)
            else: p.cube(x, y, z, 2.8, 2.4, 2.8, flat(c)); p.cube(x, y, z, .7, 2.5, 2.9, flat('fff0c0')); p.cube(x, y + 2.4, z, 1.6, .8, .8, flat('fff0c0'))


@prop('lamp_billiard', 1.)
def lamp_billiard(p):
    """Three green shades on a brass bar, hangs from its top. 34 wide, 20 high."""
    for s in (-1, 1): p.box((s * 9 - .2, 9, -.2), (s * 9 + .2, 20, .2), M_BRASS)
    p.rod('x', (9, 0), -13, 13, .5, M_BRASS)
    for x in (-11, 0, 11): p.lathe(x, 0, [(1, 2.4, 5.4), (2.4, 4, 4.2), (4, 5.6, 2.8), (5.6, 7, 1.4), (7, 9, .6)], flat('0a3a20 1f6a3c 3a9a5a 8ae0a0', gloss=.5)); p.rod('y', (x, 0), .6, 1.2, 4.6, GLOWS('ffe8a0 fffbe0'), 8, light=15)


def _hung(cols, y1=46, old=False):
    def make(p):
        p.rod('x', (y1, 0), -22, 22, .6, W_WALNUT)
        for i, (c, h) in enumerate(cols):
            x = -18 + i * 9; k = R(c); m = Mat([k], lambda q: .55 + .22 * np.sin(q.W[..., 0] * 2.1) + .05 * ((q.i + q.j) % 2 - .5) - (.35 * (vn(q.W[..., 0] / 3, q.W[..., 1] / 4, 0 * q.u, 3) > .62) if old else 0), bev=.1, ao=.4)
            p.box((x - 4, y1 - h, -.5 - (i % 2) * .5), (x + 4, y1 + .8, .1 - (i % 2) * .5), m, art={'south': lambda d, w, hh: ([d.rectangle((0, hh - 6 + 3 * q, w, hh - 6 + 3 * q), fill=hx('f0c95c')) for q in (0, 1)] if not old else None)}); p.box((x - 4, y1 - h * .5, .4), (x + 4, y1 + .9, .9), m)
    return make


prop('cloths', 1.)(_hung((('5e0f1c a01c30 d84858', 38), ('0a4a5a 1f7a8a 70c0c8', 30), ('8a4a08 d88a1c ffd070', 41), ('3a1a5a 6a3a9a b088d8', 33), ('0f4a24 2f8a4a 88d090', 37))))
prop('cloths_old', 1.)(_hung((('3a3428 5e5844 807a60', 38), ('34403a 566a5c 7c9080', 28), ('4a3a30 74604e 9a8670', 42), ('3a3440 5a5264 807890', 31), ('404430 646a48 8a9068', 36)), old=True))


@prop('patterns', 1.)
def patterns(p):
    """A tailor's paper patterns on hooks: sleeves, backs, one very long leg. 40 wide, 26 high."""
    p.box((-20, 24, -.4), (20, 25.4, .4), W_PINE)
    def cut(k):
        def art(d, w, h):
            P_ = ([(2, 2), (w - 3, 5), (w - 6, h - 3), (6, h - 2)], [(3, 6), (w // 2, 2), (w - 3, 6), (w - 4, h - 3), (3, h - 3)], [(4, 2), (w - 5, 2), (w - 3, h - 2), (w // 2, h // 2), (3, h - 2)])[k]; d.polygon(P_, fill=hx('e4cfa0'), outline=hx('7a5a34')); [d.point((P_[0][0] + 3, y), hx('8a2a20')) for y in range(5, h - 5, 2)]; d.line((w // 2, 6, w // 2, h - 8), fill=hx('a88a5a'))
        return art
    for i, (h, k) in enumerate(((16, 0), (20, 1), (24, 2), (15, 1), (18, 0))): x = -16 + i * 8; p.plane('z', .5, (x - 3.6, 24 - h), (x + 3.6, 24), cut(k)); p.cube(x, 23.4, .6, .5, 1.2, .5, M_IRON)


@prop('shoetree', 1.)
def shoetree(p):
    """Round stand with three tiers of slippers. 26 wide, 34 high."""
    p.lathe(0, 0, [(0, 1.4, 6), (1.4, 32, .8), (32, 34, 1.6)], W_MAHOG)
    for y, r, n in ((5, 12.4, 8), (15, 9.4, 8), (24, 6.4, 4)):
        p.rod('y', (0, 0), y, y + .9, r, W_MAHOG, 16); p.ring('y', (0, 0), r + .3, .5, y + .2, y + 1.2, M_BRASS, 16)
        for k in range(n):
            with p.at(0, 0, 0, 'y', k * 360 / n + (22.5 if y == 15 else 0)): c = flat(('a01c30 e0485a', '1f6a9a 60b0e0', 'd89a20 ffe070', '6a3a9a b890e0', '2f8a5a 80d0a0', 'd8d0c0 ffffff')[(k + int(y)) % 6], gloss=.2); p.box((-1.2, y + .9, r - 5.4), (1.2, y + 1.5, r - .4), c); p.box((-1.2, y + 1.5, r - 3), (1.2, y + 2.7, r - .6), c); p.box((-.5, y + 2.2, r - .6), (.5, y + 3.4, r + .3), c); p.cube(0, y + 2.7, r - 1.8, .7, .4, .7, M_GOLD)


@prop('costumes', 1.)
def costumes(p):
    """The family's bathing costumes, still on the line. 44 wide, 18 high."""
    p.box((-22, 17, -.15), (22, 17.3, .15), flat(ROPE))
    def suit(a, b, wide_):
        def art(d, w, h):
            for y in range(h):
                for x in range(w):
                    u = abs(x - (w - 1) / 2); on = (u < w * .22 and y < 4 and u > w * .1) or (4 <= y < h * .62 and u < w * (.3 + .05 * wide_)) or (y >= h * .62 and w * .04 < u < w * .34)
                    if on: d.point((x, y), hx(a if y // 3 % 2 else b))
        return art
    for i, (a, b, h, k) in enumerate((('2a4a8a', 'f4ecd8', 15, 1), ('b83a30', 'f4ecd8', 13, 0), ('2a6a5a', 'e8d8a0', 9, 0), ('3a3440', 'c8c0d0', 16, 1), ('e0a030', '8a2a20', 7, 0))): x = -17 + i * 8.6; p.plane('z', .1, (x - 3.6, 17 - h), (x + 3.6, 17), suit(a, b, k)); [p.cube(x + s * 1.6, 16.4, .2, .4, 1.4, .5, W_PINE) for s in (-1, 1)]


@prop('bunting', 1.6)
def bunting(p):
    """String of little flags. 46 wide."""
    def art(d, w, h):
        for x in range(w): d.point((x, int(3.5 * (1 - (2 * x / w - 1) ** 2))), hx('d8c090'))
        for i in range(12): x = 1 + i * w / 12; y = 3.5 * (1 - (2 * (x + 3) / w - 1) ** 2) + 1; d.polygon([(x, y), (x + w / 12 - 2, y), (x + w / 24 - 1, y + 7)], fill=hx(('c83a30', 'f0c040', '2a6ac0', '3f8a5a', 'e67c8e', 'f4ecd8')[i % 6]))
    p.plane('z', 0, (-23, 0), (23, 7), art)


@prop('swimrope', 3.)
def swimrope(p):
    """Rope with cork floats and a lifebelt, hung across the street since the flood. 46 wide."""
    for i in range(16): x = -22 + i * 2.93; y = 3 - 3 * (1 - (x / 22.) ** 2); p.box((x - 1.6, y - .12, -.12), (x + 1.6, y + .12, .12), flat(ROPE)); (i % 2 == 0) and p.rod('x', (y, 0), x - .6, x + .6, .55, flat(('c83a30 f07060', 'f4ecd8 ffffff')[i // 2 % 2]))
    with p.at(4, -3.6, 0): p.ring('z', (0, 0), 2.2, .8, -.4, .4, Mat([R('f4ecd8 ffffff'), R('c83a30 e86a58')], lambda c: (.7, (c.s // 7 % 2) * np.ones_like(c.i))), 8)


es.picture('turks_mural', '香蕉公司\n天天十一点发车')


@prop('mural', 2.)
def mural(p):
    """Company advertisement painted on plaster, sun-bleached. 48 x 32."""
    def art(d, w, h):
        d.rectangle((0, 0, w, h), fill=hx('e8c860')); d.rectangle((0, h - 14, w, h), fill=hx('b03a2a')); d.rectangle((0, 0, w, 3), fill=hx('2f6a4a')); d.rectangle((0, h - 16, w, h - 15), fill=hx('f4e8c0'))
        for k in range(16): t = k * math.pi / 8; d.polygon([(26, 24), (26 + 60 * math.cos(t), 24 + 60 * math.sin(t)), (26 + 60 * math.cos(t + .2), 24 + 60 * math.sin(t + .2))], fill=hx('f0d880'))
        d.rectangle((0, h - 14, w, h), fill=hx('b03a2a')); d.rectangle((0, h - 16, w, h - 15), fill=hx('f4e8c0')); d.rectangle((0, 0, w, 3), fill=hx('2f6a4a')); d.line((26, 5, 26, 12), fill=hx('5a7a2a'), width=3)
        for i, (x, y, s) in enumerate(((14, 14, -1), (18, 20, -1), (24, 23, 1), (31, 20, 1), (36, 14, 1), (16, 30, -1), (26, 33, 1), (35, 28, 1))): d.arc((x - 5, y - 8, x + 7, y + 8), 60 if s > 0 else 20, 200 if s > 0 else 150, fill=hx('8a6a14'), width=6); d.arc((x - 5, y - 8, x + 7, y + 8), 62 if s > 0 else 22, 198 if s > 0 else 148, fill=hx(('f8d83a', 'f0c828', 'ffe860')[i % 3]), width=4)
        im = d._image; say(im, 70, 18, 'COMPAÑÍA', '2f5a3a', 'BERNHC.TTF', 12); say(im, 70, 31, 'BANANERA', 'b03a2a', 'BERNHC.TTF', 12); say(im, 72, 45, 'DE MACONDO', '2f5a3a', 'mini', 1); say(im, 33, h - 4, 'TREN DIARIO', 'f8ecc8', 'game', 1); say(im, 80, h - 4, 'A LAS 11', 'f8ecc8', 'mini', 1); px = im.load()
        for y in range(h):
            for x in range(w):
                n = float(vn(np.array([[x / 9.]]), np.array([[y / 7.]]), np.array([[0.]]), 5)[0, 0]); q = float(vn(np.array([[x / 2.5]]), np.array([[y / 2.5]]), np.array([[0.]]), 6)[0, 0])
                if n > .83 or (y > h - 5 and q > .66) or (y < 4 and q > .74): px[x, y] = (0, 0, 0, 0); continue
                c = px[x, y]; k = .86 + .16 * q; px[x, y] = tuple(int(v * .82 * k + 34) for v in c[:3]) + (255,)
    p.plane('z', .1, (-24, 0), (24, 32), art, back=False)


es.picture('turks_fascia', '克雷斯皮 乐器')


@prop('fascia', 2.)
def fascia(p):
    """Gilt letters on dark green glass: the name over Crespi's windows. 48 x 8."""
    def art(d, w, h):
        d.rectangle((0, 0, w, h), fill=hx('12362c')); d.rectangle((1, 1, w - 2, h - 2), outline=hx('d8a848'))
        say(d._image, 26, 11, 'CRESPI', 'f4d078', 'timesbd.ttf', 10); say(d._image, 70, 11, 'PIANOS', 'e8c060', 'timesbd.ttf', 10); [d.point((x + a, 7 + e), hx('f4d078')) for x in (48,) for a, e in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1))]
    p.box((-24, 0, -1), (24, 7, 0), flat('12362c 1c4a3c'), art={'south': art}); p.box((-24.0, 7, -1), (24, 7.8, .6), M_GOLD); p.box((-24, -.8, -1), (24, 0, .6), M_GOLD)


@prop('panel_mirror', 1.)
def panel_mirror(p):
    """Tall mirror in a gilt rococo frame for the shop's walls. 18 x 34."""
    p.box((-7.6, 2, -.8), (7.6, 31, -.2), flat('6a8a9a 9cb8c4 c8dce4 eef6f8', base=.6, mottle=.2, scale=6, gloss=.9)); [p.box((s * 9, 0, -1), (s * 7.4, 32, .6), M_GOLD) for s in (-1, 1)]; p.box((-9, 0, -1), (9, 2, .8), M_GOLD); p.box((-9, 30.6, -1), (9, 32, .8), M_GOLD); p.box((-4, 32, -1), (4, 34, .8), M_GOLD); p.ball(0, 34, 0, 1.4, M_GOLD, 3); [p.box((s * 8.6 - 1.2, y, -.6), (s * 8.6 + 1.2, y + 3, 1.2), M_GOLD) for s in (-1, 1) for y in (6, 15, 24)]


@prop('orchestrion', 1.)
def orchestrion(p):
    """Cabinet that plays a whole village band: drum, cymbal, bells, pipes behind glass. 30 wide, 40 high."""
    m = W_MAHOG; p.box((-15, 0, -7), (15, 11, 6), m, art={'south': carved(lit='d98f5a')}); p.box((-14, 11, -7), (14, 34, -3), m); p.box((-15.4, 34, -7.4), (15.4, 36, 6.4), m); p.box((-10, 36, -6), (10, 38.4, 4), m); p.box((-3, 38.4, -4), (3, 40, 2), M_GOLD); p.box((-13.4, 11.6, -3), (13.4, 33.6, -2.6), flat('6a1420 a02838', base=.45), light=6)
    for s in (-1, 1): p.rod('y', (s * 14, 5), 11, 34, 1, M_GOLD, 8)
    for i in range(9): h = 20 - abs(i - 4) * 2.2; p.rod('y', (-8.8 + i * 2.2, -1.6), 12.4, 12.4 + h, .85, M_BRASS, 4); p.box((-9.2 + i * 2.2, 14.4, -.8), (-8.4 + i * 2.2, 15.2, -.6), flat('1a1010'))
    with p.at(-6.6, 16.4, 2.4): p.rod('z', (0, 0), -1.6, 1.4, 4.4, flat('b83a30 e06a58'), 16); p.rod('z', (0, 0), 1.4, 1.7, 4, flat('f4ecd8 fff8e8'), 16)
    with p.at(6.6, 17.4, 2.4): p.rod('z', (0, 0), 0, .5, 4.2, M_GOLD, 16); p.rod('z', (0, 0), .5, 1.2, 1.2, M_GOLD, 8)
    for i in range(6): p.cube(-5 + i * 2, 11.4, 4, 1.5, 2.6 - i * .25, 1, M_GOLD)
    p.plane('z', 5.4, (-13, 11.4), (13, 33.8), lambda d, w, h: [d.line((x, 2, x + 14, h - 2), fill=(255, 255, 255, 34), width=3) for x in (6, 28)], back=False)


# ------------------------------------------------------------------ the same corner is never filled twice in the same way
@prop('bundles', .9)
def bundles(p):
    """Cloth tied into bundles, one on the other. 22 wide, 22 high."""
    for x, y, z, r, h, c, t in ((-5, 0, 0, 5.6, 8, '2f4a6a 4a6f9a 7aa0c8', 'e8d8b0 fff4d8'), (5.6, 0, 1, 4.8, 7, '7a2a1c b04a2c d8784a', 'f0c860 fff0b0'), (-1, 8, -.4, 4.8, 7, '5a6a34 86984e b4c47c', 'c83a30 f07060')):
        p.lathe(x, z, [(y, y + h * .3, r * .9), (y + h * .3, y + h * .75, r), (y + h * .75, y + h, r * .6)], cloth(c, freq=2.)); p.cube(x, y + h, z, 2.4, 1.2, 2.4, cloth(c)); [p.box((x + s * .6, y + h + .8, z - .8), (x + s * 3.6, y + h + 2, z + .8), cloth(c), rot=('z', s * 22.5, (x + s * .6, y + h + 1, z))) for s in (-1, 1)]; p.box((x - r * .92, y + h * .45, z - r * .92), (x + r * .92, y + h * .56, z + r * .92), flat(t))


@prop('tins', .9)
def tins(p):
    """Biscuit and lard tins with gold labels, some rusted. 24 wide, 24 high."""
    def lab(c, k): return lambda d, w, h: (d.rectangle((1, h // 4, w - 2, h * 3 // 4), fill=hx(c)), d.ellipse((w // 2 - 3, h // 2 - 3, w // 2 + 2, h // 2 + 2), fill=hx(k)), d.line((1, h // 4, w - 2, h // 4), fill=hx('f0d070')), d.line((1, h * 3 // 4, w - 2, h * 3 // 4), fill=hx('f0d070')))
    for x, y, z, w, h, b, c, k in ((-7, 0, 0, 9, 11, '1f4a6a 3a7aa0 7ab0d0', 'f4e8c8', 'c83a30'), (3.6, 0, 1, 10, 8, '7a1a14 b8342a e06a50', 'f4e8c8', '2f6a4a'), (-3.6, 11, -.6, 8, 8, '2a5a34 4a8a50 8ac088', 'f0d070', '7a2a1c'), (5, 8, 1, 7, 9, '8a5a14 c8901e f0c85a', '7a1a14', 'f4e8c8'), (4.6, 17, .4, 5, 5, '4a4a52 7a7a84 b4b4c0', 'f4e8c8', '2a5a8a')):
        p.box((x - w / 2, y, z - w * .4), (x + w / 2, y + h, z + w * .4), flat(b, gloss=.6), art={q: lab(c, k) for q in ('south', 'north', 'east', 'west')}); p.box((x - w / 2 - .3, y + h - 1.4, z - w * .4 - .3), (x + w / 2 + .3, y + h, z + w * .4 + .3), flat(b, gloss=.8))


@prop('bottlecrate', .9)
def bottlecrate(p):
    """Slatted crate with twelve bottles in straw. 20 wide, 18 high."""
    for y in (0, 4, 8): p.box((-10, y, -7.4), (10, y + 3, -6.6), W_PINE); p.box((-10, y, 6.6), (10, y + 3, 7.4), W_PINE); [p.box((s * 10, y, -7.4), (s * 9.2, y + 3, 7.4), W_PINE) for s in (-1, 1)]
    p.box((-9.4, 0, -6.8), (9.4, 6, 6.8), flat('8a6a20 c8a040 f0dc80', mottle=.9, scale=.7)); [p.box((s * 9.6 - .5, 0, z - .5), (s * 9.6 + .5, 11, z + .5), W_OAK) for s in (-1, 1) for z in (-6.8, 6.8)]
    for i in range(4):
        for j in range(3):
            if (i, j) == (2, 1): continue
            c = ('1f4a2a 3a7a48 8ac090', '5a2a0e a05a20 e0a050', '2a4a6a 5a8ab0 b0d8f0')[(i + j) % 3]; p.lathe(-6.6 + i * 4.4, -4.2 + j * 4.2, [(4, 11.4, 1.5), (11.4, 12.8, 1), (12.8, 16, .55)], flat(c, gloss=.8)); p.cube(-6.6 + i * 4.4, 16, -4.2 + j * 4.2, .9, 1, .9, flat('8a5a2a c89a5a'))


@prop('bookcrate', .9)
def bookcrate(p):
    """Box of old ledgers and newspapers. 20 wide, 16 high."""
    p.box((-10, 0, -7), (10, 1, 7), W_OAK); [p.box((-10, 1, s * 7), (10, 9, s * 6.2), W_OAK) for s in (-1, 1)]; [p.box((s * 10, 1, -7), (s * 9.2, 9, 7), W_OAK) for s in (-1, 1)]
    for i, (h, c) in enumerate(((12, '5a1420 8a2a34'), (11, '1f3a5a 3a5f8a'), (13, '4a3018 7a5230'), (10.6, '2a4a2a 4a7a4a'), (12.4, '6a4a14 a87c2a'), (11.4, '3a2438 6a4a68'))): x = -8 + i * 2.6; p.box((x, 1, -5.4), (x + 2.2, h, 5), flat(c)); p.box((x + .2, h - .2, -5.2), (x + 2, h + .1, 4.8), flat('d8c490 f4ecd0')); p.box((x - .02, h - 3, 5), (x + 2.22, h - 2.4, 5.1), M_GOLD)
    p.rod('y', (8, 2), 1, 15, .9, flat('d8c490 f4ecd0'), 8); p.rod('y', (8, -2), 1, 13, .9, flat('d8c490 f4ecd0'), 8); p.box((-9, 13, -5), (2, 13.8, 4), flat('d8c490 e8dcb4'), rot=('y', 22.5), art={'up': lambda d, w, h: [d.line((2, y, w - 3, y), fill=hx('8a7a60')) for y in range(2, h - 2, 2)]})


@prop('basket_yarn', .8)
def basket_yarn(p):
    """Basket of wool, two needles, a ball that got away."""
    m = A.wicker('4d2c14 7c4d22 ab7634 d09d50 ebc77c'); p.rod('y', (0, 0), 0, 7, 7.4, m, 8); p.ring('y', (0, 0), 8, .9, 6.4, 7.8, m, 8)
    for x, y, z, c in ((-3, 8, 1, 'a83a30 e06a58'), (3, 8.4, 2, '2f6a8a 6ab0d0'), (0, 8.6, -3.4, 'd8a030 f8dc80'), (.6, 11.6, .4, '4a8a50 90c890'), (12, 2.6, 5, '8a4a90 c890d0')): p.ball(x, y, z, 2.8, Mat([R(c)], lambda q: .55 + .3 * ((q.i + 2 * q.j) % 3 == 0) - .2 * ((q.i - q.j) % 4 == 0)), 3)
    p.box((-1, 9, 2), (-.6, 18, 2.4), M_STEEL, rot=('z', 22.5)); p.box((1, 9, 2), (1.4, 18, 2.4), M_STEEL, rot=('z', -22.5)); p.box((7, .02, 4.8), (11, .3, 5.2), flat('8a4a90 c890d0'))


@prop('basket_fruit', .8)
def basket_fruit(p):
    """Flat basket of oranges, a pineapple in the middle."""
    m = A.wicker('4d2c14 7c4d22 ab7634 d09d50 ebc77c'); p.rod('y', (0, 0), 0, 3.6, 8.4, m, 8); p.ring('y', (0, 0), 9.2, 1, 3, 4.6, m, 8); p.lathe(0, 0, [(3.4, 5, 2.4), (5, 9, 3), (9, 10.4, 2)], dots(flat('8a5a14 c8901e f0c040'), '5a3a10', .3)); [p.box((-.5, 10, -.4), (.5, 15 - abs(k), .4), flat('2a5a2c 5aa04a'), rot=('z', 22.5 * k, (0, 10, 0))) for k in (-2, -1, 0, 1, 2)]
    for k in range(7): t = k * .9; p.ball(5.4 * math.cos(t), 5, 5.4 * math.sin(t), 2, flat(('b85a10 f08a20 ffb850', '6a8a1c a8c83a', 'b83020 e8603a')[k % 3], gloss=.4), 3)


def _screen(kind):
    def art(d, w, h):
        if kind == 'wave':
            d.rectangle((0, 0, w - 1, h - 1), fill=hx('e8e0c8'), outline=hx('1a2a4a')); d.ellipse((w - 11, 6, w - 3, 14), fill=hx('d84a30'))
            for r in range(5): [d.arc((x * 8 - (r % 2) * 4 - 1, 26 + r * 7, x * 8 - (r % 2) * 4 + 8, 40 + r * 7), 180, 360, fill=hx(('2a4a8a', '4a7ab8')[r % 2]), width=2) for x in range(-1, 5)]
        else:
            d.rectangle((0, 0, w - 1, h - 1), fill=hx('5a2418'), outline=hx('d8a040')); d.rectangle((3, 3, w - 4, h - 4), outline=hx('a8702e'))
            for y in range(9, h - 6, 9):
                for x in (6, 14): d.polygon([(x, y - 3), (x + 3, y), (x, y + 3), (x - 3, y)], fill=hx('d8a040' if (x + y) % 2 else '8a3a24')); d.point((x, y), hx('f8e0a0'))
    def make(p):
        fr = W_EBONY if kind == 'wave' else W_WALNUT
        for i in range(3): x = -11 + i * 11; a = 22.5 * (-1) ** i; p.box((x - 5.4, .8, -.4), (x + 5.4, 31, .4), fr, rot=('y', a, (x, 0, 0)), art={'south': art, 'north': art}); [p.box((x + s * 5 - .4, 0, -.5), (x + s * 5 + .4, 31.6, .5), fr, rot=('y', a, (x, 0, 0))) for s in (-1, 1)]
    return make


prop('screen_wave', 1.)(_screen('wave')); prop('screen_leather', 1.)(_screen('leather'))


@prop('washstand_wood', 1.)
def washstand_wood(p):
    """Marble-topped washstand with a drawer, a blue bowl and jug, back at the north. 18 wide, 34 high."""
    p.box((-8.6, 0, -6), (8.6, 11.4, 4), W_MAHOG, art={'south': lambda d, w, h: (d.rectangle((2, 2, w - 3, 8), outline=hx('2a0f10')), d.rectangle((2, 11, w // 2 - 1, h - 3), outline=hx('2a0f10')), d.rectangle((w // 2 + 1, 11, w - 3, h - 3), outline=hx('2a0f10')), d.point((w // 2, 5), hx('f0c95c')))}); p.box((-9.2, 11.4, -6.4), (9.2, 12.4, 4.6), MARBLE); p.box((-9.2, 12.4, -6.4), (9.2, 17, -5.6), MARBLE)
    c = china('9ab4dc dbe6f4 ffffff', '1d3a8c 2c5bbd', lambda q: ((q.i + q.j * 2) % 6 == 0) * .9); p.lathe(-2.6, -.6, [(12.4, 13.2, 2.6), (13.2, 15.4, 4.6)], c); p.rod('y', (-2.6, -.6), 15, 15.2, 4, flat('8cc3e6 d9f2fb'), 8); p.lathe(5, -1.4, [(12.4, 13.4, 1.8), (13.4, 17.4, 2.6), (17.4, 20.4, 1.5)], c); p.box((7, 14, -1.8), (8, 18.6, -1), c)
    p.box((-5.4, 19, -6.2), (5.4, 33, -5.4), W_MAHOG); p.box((-4.4, 20, -5.6), (4.4, 32, -5.2), flat('5e7a94 8cb0c8 e0f2fa', mottle=.3, scale=6)); p.box((2.6, 9, 4), (7.4, 12.8, 4.7), cloth(LINEN))


def _coffin(open_, W, trim):
    def make(p):
        for i, (x0, x1, d) in enumerate(((-16, -9, 4.6), (-9, 4, 6), (4, 16, 4.6))):
            p.box((x0, 0, -d), (x1, 6.4, d), W, off=i * 3); p.box((x0, 5.4, -d - .35), (x1, 6.6, d + .35), trim)
            if not open_: p.box((x0 + .3, 6.6, -d + .4), (x1 - .3, 8, d - .4), W, off=i * 5); p.box((x0 + .3, 8, -d + 1.8), (x1 - .3, 8.8, d - 1.8), W, off=i * 4)
            else: p.box((x0 + .6, 5.8, -d + .8), (x1 - .6, 6.8, d - .8), cloth('c8c4cc e8e6ea ffffff', freq=5.))
        for x in (-12, -2, 9):
            for s in (-1, 1): z = s * (6.3 if x == -2 else 4.9); p.box((x - 1.6, 3, z - .4), (x + 1.6, 3.7, z + .4), trim)
        if open_: p.box((-14, 6.6, -3), (-9, 8, 3), cloth('c8c4cc e8e6ea ffffff')); [p.box((x0, 1, -d - 1.2), (x1, 12.6, -d - .3), W, rot=('x', -22.5, (0, 6, -6))) for x0, x1, d in ((-16, -9, 5.6), (-9, 4, 6), (4, 16, 5.6))]
        else: p.box((-10, 8.8, -.5), (5, 9.3, .5), trim); p.box((-6.6, 8.8, -2.6), (-5.6, 9.3, 2.6), trim)
    return make


prop('coffin', 1.)(_coffin(False, W_WALNUT, M_BRASS)); prop('coffin_white', 1.)(_coffin(False, flat('b8b0a4 dcd6ca f4f0e6 ffffff', mottle=.3), M_GOLD)); prop('coffin_open', 1.)(_coffin(True, W_PINE, M_IRON))


# ------------------------------------------------------------------ door-cases: jambs, lintel and a small cornice round an opening w x h metres, back at the north
def _case(wd, hg, m, top):
    def make(p):
        q = .88 if hg == 3 else 1.; x, y = wd * 8 * q, hg * 16 * q                       # three metres are drawn smaller, to be set up at 1 / .88
        for s in (-1, 1): p.box((s * x, 0, 0), (s * (x + 1.9), y, .9), m); p.box((s * (x - .3), 0, 0), (s * (x + 2.2), 2.4, 1.2), m); p.box((s * (x + .7), 2.4, .9), (s * (x + 1.2), y, 1.15), top)
        p.box((-x - 1.9, y, 0), (x + 1.9, y + 2, .9), m); p.box((-x - 2.5, y + 2, 0), (x + 2.5, y + 2.8, 1.5), m); p.box((-x - 1.9, y + .7, .9), (x + 1.9, y + 1.2, 1.15), top)
    return make


for _k, _m, _t in (('walnut', W_WALNUT, M_BRASS), ('cream', flat('a89c88 cfc4b0 e8dfcc f6f0e2 ffffff', mottle=.2), M_GOLD), ('blue', flat('2a4a5a 4a7a8c 6f9fae 9cc4cc', mottle=.25), flat('dcd6c4 f4efe0'))):
    for _w in (1, 2):
        for _h in (2, 3): prop(f'case_{_k}_{_w}{_h}', 1.)(_case(_w, _h, _m, _t))


def _cracks(seed):
    def art(d, w, h):
        r = np.random.default_rng(seed)
        def go(x, y, t, n, k):
            for _ in range(n):
                x2, y2 = x + 3.2 * math.cos(t), y + 3.2 * math.sin(t); d.line((x, y + 1, x2, y2 + 1), fill=hx('d8d6d0', 90)); d.line((x, y, x2, y2), fill=hx('3a3a40', 230)); x, y = x2, y2; t += r.uniform(-.55, .55) * (-1) ** _
                if k and r.random() < .22: go(x, y, t + r.choice((-1, 1)) * r.uniform(.6, 1.2), int(r.integers(2, 6)), 0)
        go(w * .46, h * .5, -2.5, 11, 1); go(w * .46, h * .5, .5, 13, 1); go(w * .46, h * .5, 1.9, 7, 1); go(w * .46, h * .5, -1.1, 7, 1)
    return art


prop('cracks', 1.)(lambda p: p.plane('z', .1, (-20, 0), (20, 26), _cracks(3), back=False)); prop('cracks_flat', 1.)(lambda p: p.plane('y', .2, (-22, -22), (22, 22), _cracks(7), back=False))
