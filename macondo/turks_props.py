"""Models of the Street of the Turks (ids turks_*), painted with the tools of props_a.  build() writes them into the resource pack.
zone_turks.build() calls it.  Units: 16 = 1 metre at scale 1, front to the south, y up from the floor."""
import math
import os

import numpy as np

from . import props_a as A, rp
from .props_a import (R, Mat, Prop, wood, metal, flat, fur, china, cloth, leather, paper, glass, dots, h3, vn, hx, sprite, flame, dial, carved, liquid, soft, blend,
                      M_BRASS, M_GOLD, M_SILVER, M_COPPER, M_IRON, M_STEEL, W_MAHOG, W_WALNUT, W_OAK, W_PINE, W_EBONY, SKIN, FUR,
                      BRASS, GOLD, RED, VELVET, NAVY, LINEN, CREAM, BLUEP, ROSE, PINK, LEAF, PAPER, LEATH, LRED, LGREEN, GLASSW, YELP, PLUM, CARAM, BREAD, ROPE, SAND, SKYB, IRON, VERDI)

HOUR, MINUTE = 2, 11                    # Crespi's clocks: 2/11, and at 2:11 the two hands lie on each other
ALL = {}


def prop(name, scale=1., d=2, **k):
    def dec(fn): ALL['turks_' + name] = (fn, scale, d, k); return fn
    return dec


def hs(*a):
    """Hash of integers as one number."""
    return float(np.ravel(h3(*a))[0])


def _pts(d, w, h, f):
    """Paint every texel from f(x, y) -> hex or None."""
    for y in range(h):
        for x in range(w):
            q = f(x, y)
            if q: d.point((x, y), q if isinstance(q, tuple) else hx(q))


# ------------------------------------------------------------------ clocks and the campanile
def _stopped(fn):
    def make(p):
        old = A.dial; A.dial = lambda face, ink, h, m, *a, **k: old(face, ink, HOUR, MINUTE, *a, **k); fn(p); A.dial = old
    return make


prop('wall_clock', .7)(_stopped(A.wall_clock))
prop('cuckoo', .6)(_stopped(A.cuckoo_clock))
prop('bear_clock', .4)(_stopped(A.toy_bear_clock))


@prop('dial', .6)
def dial_(p):
    """Round enamel wall clock in a brass ring, 24 wide."""
    p.rod('z', (0, 12), -1.4, .4, 11.6, W_WALNUT, 16); p.ring('z', (0, 12), 11.8, 1.6, 0, 1.6, M_BRASS, 16)
    p.plane('z', .7, (-10, 2), (10, 22), dial('b4b6cc e0dcd0 fbf5e4 fffdf4', '1a1e30', HOUR, MINUTE, True), back=False, d=3)


@prop('sunburst', .6)
def sunburst(p):
    """Gilt sun clock."""
    for i in range(16):
        with p.at(0, 15, 0, 'z', i * 22.5): p.box((-1.1, 5, -.6), (1.1, 11 if i % 2 else 14.6, .2), M_GOLD)
    p.rod('z', (0, 15), -.8, .7, 6.4, M_GOLD, 16); p.plane('z', .9, (-5.4, 9.6), (5.4, 20.4), dial('c4a886 f1e4c8 fbf5e4 ffffff', '1a1e30', HOUR, MINUTE), back=False, d=4)


@prop('mantel', .5)
def mantel(p):
    """Black marble mantel clock with gilt columns and a sleeping cupid."""
    K = flat('0d0b10 1a1820 2a2832 45424e 6c6a78', gloss=.5, mottle=.3)
    p.box((-11, 0, -4), (11, 2, 5), K); p.box((-10, 2, -3.4), (10, 3, 4.2), M_GOLD); p.box((-8, 3, -3), (8, 15, 3), K); p.box((-9.6, 15, -3.6), (9.6, 16.4, 4.4), K); p.box((-9, 16.4, -3), (9, 17, 3.8), M_GOLD)
    for s in (-1, 1): p.rod('y', (s * 8.6, 3), 3, 15, 1, M_GOLD); p.ball(s * 8.6, 18.2, 2.6, 1.3, M_GOLD, 3)
    p.ring('z', (0, 9.2), 5.2, .8, 2.6, 3.8, M_GOLD, 16); p.plane('z', 3.3, (-4.6, 4.6), (4.6, 13.8), dial('c4a886 f1e4c8 fbf5e4 ffffff', '14161f', HOUR, MINUTE, True), back=False, d=4)
    p.box((-4, 17, -1), (3, 18.8, 1.6), SKIN); p.box((3, 17.6, -1), (5.6, 20, 1.4), SKIN); p.box((2.8, 19.4, -1.2), (5.9, 20.6, 1.6), flat('8a5a14 c48a1c edba28')); p.box((-2, 18.8, -1.4), (1, 21.6, -.9), flat(LINEN), rot=('z', 22.5))


MARB = 'b8b0a8 d6cfc4 ece6dc f8f4ec ffffff'


def _tier(green='3f7a62', pink='d99a8c', win=0, rows=1, hexes=False, clock=False):
    """Marble tier of the Florence tower: white field, pink and green panels, windows."""
    def art(d, w, h):
        g, k, dk = hx(green), hx(pink), hx('2a2530')
        d.rectangle((0, 0, w - 1, h - 1), outline=g); d.rectangle((2, 2, w - 3, h - 3), outline=k)
        if hexes:
            for x in range(5, w - 5, 6):
                for y in range(5, h - 5, 6): d.polygon([(x, y + 2), (x + 2, y), (x + 4, y + 2), (x + 2, y + 4)], outline=k, fill=hx('8ab49c' if (x + y) // 6 % 2 else 'e8b8ac'))
        if win:
            ww = (w - 8) // win
            for i in range(win):
                x0 = 4 + i * ww + 1; x1 = x0 + ww - 3; d.rectangle((x0, 6, x1, h - 5), fill=dk); d.ellipse((x0, 3, x1, 3 + (x1 - x0)), fill=dk); d.rectangle((x0 - 1, 5, x1 + 1, h - 4), outline=g)
                m = (x0 + x1) // 2; d.line((m, 6, m, h - 5), fill=hx('f8f4ec')); d.point((m, 4), hx('f8f4ec')); d.line((x0, h - 5, x1, h - 5), fill=k)
        elif not hexes and not clock:
            for x in range(4, w - 5, 7): d.rectangle((x, 4, x + 5, h - 5), outline=g); d.line((x + 2, 6, x + 2, max(6, h - 7)), fill=k)
    return art


@prop('campanile', 2.)
def campanile(p):
    """Clock in the shape of Giotto's tower in Florence. 15 wide, 47 high, dials on all four sides."""
    m = flat(MARB, base=.7, mottle=.12, gloss=.2)
    p.box((-7.5, 0, -7.5), (7.5, 1.4, 7.5), flat('4a4a52 6c6a74 8c8a94 b0aeb8')); p.box((-6.8, 1.4, -6.8), (6.8, 2.2, 6.8), m)
    y = 2.2
    for hh, kw, half in ((6, dict(hexes=True), 5.4), (5, {}, 5.3), (9.4, dict(clock=True), 5.2), (6, dict(win=2), 5.1), (6.2, dict(win=2), 5.05), (6.6, dict(win=1), 5)):
        a = _tier(**kw); p.box((-half, y, -half), (half, y + hh, half), m, art={k: a for k in ('north', 'south', 'east', 'west')})
        for sx in (-1, 1):
            for sz in (-1, 1): p.cube(sx * half, y, sz * half, 2.3, hh, 2.3, m, art={k: (lambda d, w, h: (d.line((w // 2, 1, w // 2, h - 2), fill=hx('8ab49c')), d.line((0, h - 1, w, h - 1), fill=hx('d99a8c')))) for k in ('north', 'south', 'east', 'west')})
        p.box((-half - 1.2, y + hh, -half - 1.2), (half + 1.2, y + hh + .7, half + 1.2), m)
        if kw.get('clock'):
            f = dial('b4b6cc e0dcd0 fbf5e4 fffdf4', '1a1e30', HOUR, MINUTE, True)
            for an in (0, 90, 180, 270):
                with p.at(0, y + hh / 2, 0, 'y', an): p.plane('z', half + .9, (-4.4, -4.4), (4.4, 4.4), f, back=False, d=5); p.ring('z', (0, 0), 4.9, .7, half, half + 1.3, M_GOLD, 16)
        y += hh + .7
    p.box((-7, y, -7), (7, y + .9, 7), m, art={k: (lambda d, w, h: [d.point((x, 0), hx('3f7a62')) for x in range(0, w, 2)]) for k in ('north', 'south', 'east', 'west')})
    for s in (-1, 1): p.box((-7, y + .9, s * 6.6 - .3), (7, y + 1.9, s * 6.6 + .3), m); p.box((s * 6.6 - .3, y + .9, -7), (s * 6.6 + .3, y + 1.9, 7), m)


@prop('longcase', 1.)
def longcase(p):
    """Standing long-case clock, 12 wide, 38 high."""
    W = W_MAHOG; p.box((-6, 0, -4), (6, 2, 4), W); p.box((-5.2, 2, -3.4), (5.2, 11, 3.4), W, art={'south': carved(kind='flower')}); p.box((-4, 11, -3), (4, 25, 3), W)
    p.box((-2.6, 12, 2.6), (2.6, 24, 3.1), flat('0b0608 1a0e10 2c181a')); p.rod('z', (0, 15), 3, 3.4, 1.8, M_BRASS, 8); p.box((-.25, 15, 3.1), (.25, 24, 3.3), M_BRASS); p.box((-5.4, 25, -3.8), (5.4, 26.2, 3.8), W); p.box((-5, 26.2, -3.4), (5, 35.6, 3.2), W)
    p.plane('z', 3.4, (-4.2, 26.8), (4.2, 35.2), dial('c4a886 f1e4c8 fbf5e4 ffffff', '14161f', HOUR, MINUTE, True), back=False, d=4); p.ring('z', (0, 31), 4.7, .6, 3, 3.9, M_BRASS, 16)
    p.box((-5.8, 35.6, -4), (5.8, 36.8, 4), W); p.box((-3, 36.8, -3), (3, 38.4, 3), W); p.ball(0, 39.6, 0, 1.2, M_GOLD, 3)
    for s in (-1, 1): p.ball(s * 4.8, 38, 2.6, .9, M_GOLD, 2)


# ------------------------------------------------------------------ toys
FURB = fur('3a1e0c 5e3414 86521f b07a34 d6a354', .54)


@prop('tightrope', 1.)
def tightrope(p):
    """The bear on the tightrope with his parasol, between two painted posts. 46 wide, 44 high."""
    pole = Mat([R(RED), R(CREAM)], lambda c: (.6, ((c.j + c.i) // 5 % 2)), gloss=.2)
    for s in (-1, 1):
        p.lathe(s * 20, 0, [(0, 1.4, 3.6), (1.4, 2.4, 2.6)], flat(NAVY, gloss=.3)); p.rod('y', (s * 20, 0), 2.4, 21, .9, pole); p.ball(s * 20, 22, 0, 1.5, M_GOLD, 3)
    p.rod('x', (19.8, 0), -20, 20, .25, flat(ROPE, bev=0))
    with p.at(2, 20, 0):
        for s in (-1, 1): p.box((s * 2.2 - 1.2, .2, -1.4), (s * 2.2 + 1.2, 5, 1.4), FURB, rot=('z', s * 22.5 if s > 0 else 0)); p.box((s * 2.4 - 1.3, 0, -1.2), (s * 2.4 + 1.3, 1.2, 2.4), FURB)
        p.box((-3.4, 4, -2.6), (3.4, 11, 2.6), FURB); p.box((-2.4, 4.4, 2.6), (2.4, 10, 3), flat('8a5a2c b8874a dcb078 f4d8a8', base=.6)); p.box((-3.7, 7.4, -2.9), (3.7, 8.4, 3.2), flat(RED, gloss=.2))
        p.box((-3, 11, -2.6), (3, 16.4, 2.6), FURB); p.box((-1.6, 11.6, 2.6), (1.6, 13.8, 4.2), flat('8a5a2c b8874a dcb078 f4d8a8', base=.6)); p.box((-.7, 13.2, 4), (.7, 14, 4.6), flat('120c10 221820'))
        for s in (-1, 1): p.box((s * 1.2, 14.2, 2.6), (s * 2, 15, 2.8), flat('0b0c10 1a1a20')); p.box((s * 1.8, 15.6, -1), (s * 3.8, 18, .4), FURB)
        p.box((-1.6, 16.4, -1.4), (1.6, 19, 1.4), flat(BLUEP, gloss=.2)); p.box((-2.2, 16.2, -2), (2.2, 16.8, 2), M_GOLD)
        p.box((3, 8.4, -1), (8.4, 10.4, 1), FURB, rot=('z', 22.5, (3, 9.4, 0))); p.box((-8.4, 8.4, -1), (-3, 10.4, 1), FURB, rot=('z', 22.5, (-3, 9.4, 0)))
        p.box((-15, 6.6, -.3), (-2, 7.2, .3), W_PINE, rot=('z', 0)); p.ball(-15, 6.9, 0, .9, flat(RED), 2)
        p.box((8.6, 10, -.25), (9.1, 21, .25), W_WALNUT)
        um = Mat([R(RED), R(YELP), R(BLUEP)], lambda c: (.65, (np.floor((np.arctan2(c.W[..., 2], c.W[..., 0] - 10.9) / math.pi + 1) * 6).astype(int)) % 3), gloss=.1)
        p.rod('y', (8.9, 0), 19.4, 20.2, 6.6, um, 8); p.rod('y', (8.9, 0), 20.2, 21.2, 4.6, um, 8); p.rod('y', (8.9, 0), 21.2, 22, 2.2, um, 8); p.cube(8.9, 22, 0, .8, 1.4, .8, M_GOLD)


def _monkey(p, x, y, z, a=0, up=True):
    jk = flat(RED, base=.5, gloss=.2); s = 1 if up else -1
    with p.at(x, y, z, 'z', a):
        p.box((-1.6, -3 * s, -1.2), (1.6, 1.4 * s, 1.2), jk); p.box((-1.7, 1.4 * s, -1.4), (1.7, 4.4 * s, 1.5), FUR); p.box((-1.1, 1.8 * s, 1.5), (1.1, 3.6 * s, 2), flat('b98058 dcaa80 f2d0a8')); p.box((-1.2, 4.4 * s, -1), (1.2, 6 * s, 1), flat(BLUEP))
        for q in (-1, 1): p.box((q * 1.6, .4 * s, -.6), (q * 2.6, 7 * s if up else -5 * s, .6), FUR); p.box((q * .4, -6 * s, -.6), (q * 1.4, -3 * s, .6), flat(NAVY)); p.box((q * .7 - .15, 3 * s - .15, 2), (q * .7 + .15, 3 * s + .3, 2.1), flat('0b0c10 1a1a20'))


@prop('trapeze', .7)
def trapeze(p):
    """Three acrobat monkeys on their clockwork trapeze. 26 wide, 38 high."""
    g = flat('5a2c08 97500b d0800f f3b21c ffdb4a', gloss=.4); p.box((-13, 0, -5), (13, 2.6, 5), flat(LGREEN, gloss=.3)); p.box((-12, 2.6, -4), (12, 3.2, 4), g)
    for s in (-1, 1): p.rod('y', (s * 11, 0), 3.2, 36, .7, g); p.ball(s * 11, 37, 0, 1.2, flat(RED, gloss=.4), 3)
    p.rod('x', (35, 0), -11, 11, .5, g); p.rod('x', (22, 0), -4, 4, .35, M_BRASS)
    for s in (-1, 1): p.box((s * 3.6 - .12, 22, -.12), (s * 3.6 + .12, 35, .12), flat(ROPE))
    _monkey(p, 0, 28.4, 0, 0, up=False); _monkey(p, 0, 15.6, 0); _monkey(p, -7, 9.6, 1, 22.5); p.box((13, .8, -1), (15, 1.6, 1), M_BRASS); p.box((14.6, -0, -2), (15.2, 3, 2), M_BRASS)


@prop('horse', .5)
def horse(p):
    """Trotting clockwork horse on a wheeled board. 26 long, 22 high, head to the west."""
    H = dots(flat('8d8fae c4c6da e8e8f0 fbfaf6 ffffff', base=.6), '4e5568 7c8598', .1, .5, 2); r = flat(RED, gloss=.2)
    p.box((-13, 2, -3.6), (13, 3.2, 3.6), flat(LGREEN, gloss=.2))
    for x in (-9, 9):
        for z in (-4.2, 4.2): p.rod('z', (x, 2), z - .5, z + .5, 2, flat(RED), 8); p.rod('z', (x, 2), z - .7, z + .7, .6, M_GOLD)
    p.box((-6, 9, -2.4), (6, 14.4, 2.4), H); p.box((-9.6, 12, -1.6), (-5, 20, 1.6), H, rot=('z', 22.5, (-6, 13, 0))); p.box((-13.6, 17, -1.4), (-7.6, 20.4, 1.4), H, rot=('z', 22.5, (-9, 19, 0)))
    p.box((-8.4, 13, -.4), (-4.6, 21.6, .4), flat('3a2210 6b4416 a0701f'), rot=('z', 22.5, (-6, 13, 0))); p.box((6, 8, -.8), (8, 14, .8), flat('3a2210 6b4416 a0701f'), rot=('z', 22.5, (6, 14, 0)))
    for x, z, a in ((-5, 1.4, 22.5), (-4.4, -1.4, -45), (4.4, 1.4, -22.5), (5, -1.4, 22.5)): p.box((x - .8, 3.2, z - .8), (x + .8, 10, z + .8), H, rot=('z', a, (x, 9.6, z)))
    p.box((-2.6, 14.2, -2.7), (2.8, 15.4, 2.7), r); p.box((-2.9, 9, -2.6), (-2.1, 14.4, 2.6), M_GOLD); p.box((-11, 17.6, -1.7), (-10.4, 20, 1.7), r); p.box((3, 11, 2.4), (5, 12, 4.4), M_BRASS); p.box((3.6, 10, 4.2), (4.4, 13, 5), M_BRASS)


@prop('clown', .45)
def clown(p):
    """Drumming clockwork clown. 16 wide, 27 high."""
    w = Mat([R('ffffff fbf5e4 e0cbaa f1e4c8'), R(BLUEP), R(RED)], lambda c: (.6, np.where((c.i // 3 + c.j // 3) % 4 == 0, 1 + (c.i // 3) % 2, 0)))
    p.lathe(0, 0, [(0, 1.6, 6.4), (1.6, 2.2, 5.6)], flat(PLUM, gloss=.3))
    for s in (-1, 1): p.box((s * .4, 2.2, -1.6), (s * 3.4, 8, 1.6), w); p.box((s * .4, 2.2, -1.6), (s * 3.8, 3.8, 4), flat(RED, gloss=.4)); p.box((s * 3.4, 10, -1), (s * 5.8, 15, 1), w, rot=('z', s * 22.5)); p.box((s * 3.6, 9.4, 0), (s * 4.8, 10.6, 5), w); p.box((s * 2.6, 9.6, 4.4), (s * 3.2, 10.2, 8.6), W_PINE)
    p.box((-3.6, 7.4, -2.4), (3.6, 15.4, 2.4), w); p.rod('y', (0, 0), 15, 16, 4.6, flat('ffffff f1e4c8 e0cbaa'), 8)
    with p.at(0, 0, 5): p.rod('y', (0, 0), 5, 9, 3, flat(BLUEP), 8); p.rod('y', (0, 0), 8.6, 9.3, 3.3, M_GOLD, 8); p.rod('y', (0, 0), 9.3, 9.5, 2.9, flat(CREAM, base=.8), 8)
    def face(d, w_, h):
        c = w_ // 2; r = hx('d03048'); [d.rectangle((c + q - 1, 3, c + q, 5), fill=hx('1d3a8c')) for q in (-3, 4)]; d.rectangle((c - 1, 5, c + 1, 7), fill=r); d.line((c - 4, 9, c + 3, 9), fill=r); d.point((c - 5, 8), r); d.point((c + 4, 8), r)
    p.box((-3, 16, -2.6), (3, 22, 2.8), flat('e0cbaa f1e4c8 ffffff', base=.8), art={'south': face})
    for s in (-1, 1): p.box((s * 2.8, 17.6, -2), (s * 4.8, 21, 1), flat('a63f0c d8681a f39a34'))
    p.box((-2, 22, -2), (2, 24, 2), flat(YELP)); p.box((-1.2, 24, -1.2), (1.2, 26, 1.2), flat(YELP)); p.ball(0, 26.6, 0, .9, flat(RED), 2)


@prop('carousel', .9)
def carousel(p):
    """Musical merry-go-round. 30 wide, 32 high."""
    p.rod('y', (0, 0), 0, 2.4, 14, flat(VELVET, gloss=.2), 16); p.rod('y', (0, 0), 2.4, 3, 14.6, M_GOLD, 16); p.rod('y', (0, 0), 3, 20, 2.4, Mat([R(CREAM), R(ROSE)], lambda c: (.65, (c.i // 3) % 2)), 8)
    st = Mat([R(RED), R(CREAM)], lambda c: (.66 - .1 * (c.j % 7 == 0), (np.floor((np.arctan2(c.W[..., 2], c.W[..., 0]) / math.pi + 1) * 8)).astype(int) % 2))
    p.rod('y', (0, 0), 20, 22, 14.4, st, 16); p.rod('y', (0, 0), 22, 24, 11, st, 16); p.rod('y', (0, 0), 24, 26, 7.4, st, 16); p.rod('y', (0, 0), 26, 28, 3.8, st, 8); p.ball(0, 29.6, 0, 1.8, M_GOLD, 3)
    for k in range(8):
        with p.at(0, 0, 0, 'y', k * 45):
            p.box((-.35, 3, 11), (.35, 20, 11.7), M_GOLD); c = flat((LINEN, 'a45c0c dc9414 fbc824', '3a1e0c 86521f b07a34', SKYB)[k % 4], base=.6); y = 7 + 3 * (k % 2)
            p.box((-3.4, y, 10.2), (3.4, y + 3, 12.4), c); p.box((-5, y + 2.4, 10.6), (-2.6, y + 6, 12), c); p.box((-6.4, y + 4.6, 10.7), (-3.6, y + 6.4, 11.9), c)
            for q in (-2.8, 2): p.box((q, y - 3, 10.7), (q + .9, y, 11.9), c)
            p.box((-1.4, y + 3, 10), (1.6, y + 3.8, 12.6), flat(RED)); p.box((-4, 18.4, 14), (4, 20.4, 14.4), M_GOLD if k % 2 else flat(BLUEP))


@prop('puppets', .9)
def puppets(p):
    """Three marionettes hanging from a rail. 30 wide, 26 high."""
    p.rod('x', (25, 0), -15, 15, .5, W_WALNUT)
    for x, a, b, hat in ((-10, NAVY, VELVET, YELP), (0, ROSE, PINK, GOLD), (10, LGREEN, SAND, RED)):
        for s in (-1, 1): p.box((x + s * 2.4 - .08, 13, -.08), (x + s * 2.4 + .08, 25, .08), flat(CREAM)); p.box((x + s * .3, 1, -.7), (x + s * 1.7, 7, .7), flat(b)); p.box((x + s * .3, 0, -.7), (x + s * 1.8, 1.2, 1.6), W_EBONY); p.box((x + s * 1.9, 7.6, -.6), (x + s * 3.1, 13, .6), flat(a), rot=('z', s * 22.5))
        p.box((x - 2, 6.6, -1.2), (x + 2, 13, 1.2), flat(a)); p.box((x - 1.7, 13, -1.5), (x + 1.7, 17, 1.6), SKIN, art={'south': lambda d, w, h: (d.point((1, 3), hx('120c10')), d.point((w - 2, 3), hx('120c10')), d.line((w // 2 - 1, h - 3, w // 2, h - 3), fill=hx('d03048')))}); p.box((x - 2, 16.4, -1.8), (x + 2, 18.2, 1.8), flat(hat, gloss=.3)); p.box((x - 1, 18.2, -1), (x + 1, 20, 1), flat(hat, gloss=.3))


@prop('powder', .35)
def powder(p):
    """Musical Chinese powder box, lid leaning beside it, swan-down puff inside."""
    lac = dots(flat(RED, gloss=.5, base=.5), GOLD, .1, .6, 1); p.rod('y', (0, 0), 0, 5, 7, lac, 8); p.rod('y', (0, 0), 4.6, 5.4, 7.4, M_GOLD, 8); p.rod('y', (0, 0), 5.4, 5.7, 6.2, flat('e67c8e f8b5b4 ffe0d8'), 8)
    p.ball(-1.6, 7.2, 1, 2.4, flat('f1e4c8 ffffff', mottle=.4, scale=.6), 4); p.cube(-1.6, 9.4, 1, .8, 1.4, .8, M_GOLD); p.box((2.4, 5.7, -2), (3, 10, -1.4), M_GOLD); p.box((1.6, 9.6, -2.6), (3.8, 12.6, -.8), flat(ROSE))
    with p.at(8.8, 7, 0, 'z', -67.5): p.rod('y', (0, 0), 0, 1.6, 7.2, lac, 3)


@prop('zither', .8)
def zither(p):
    """Concert zither. 26 wide, 12 deep."""
    p.box((-13, 0, -5), (10, 2, 5), W_MAHOG, art={'up': lambda d, w, h: ([d.line((3, y, w - 3, y), fill=hx('f0c95c')) for y in range(3, h - 2, 2)], d.ellipse((w // 2 - 5, h // 2 - 4, w // 2 + 4, h // 2 + 4), fill=hx('14060a'), outline=hx('f0c95c')))})
    p.box((-9, 0, 5), (4, 2, 7.6), W_MAHOG); p.box((-12.4, 2, -4.6), (-11.4, 2.8, 4.6), M_BRASS); p.box((8, 2, -4.6), (8.8, 2.8, 4.6), W_EBONY); [p.cube(9.3, 2, q, .5, 1, .5, M_STEEL) for q in range(-4, 5, 2)]; p.box((10, .4, -4), (13, 1.6, 0), W_MAHOG)


def _fiddle(p, k, W, z=0):
    """Violin shape, k = size, standing on its end."""
    b = lambda x0, y0, x1, y1, z0, z1, m, **q: p.box((x0 * k, y0 * k, z + z0 * k), (x1 * k, y1 * k, z + z1 * k), m, **q)
    b(-4, 0, 4, 5, -1, 1, W); b(-4.6, 1, 4.6, 4, -1.02, 1.02, W); b(-2.6, 5, 2.6, 7, -1, 1, W); b(-3.4, 7, 3.4, 11, -1.01, 1.01, W); b(-.6, 9, .6, 20, 1, 1.8, W_EBONY); b(-.7, 20, .7, 23, .4, 1.8, W); b(-1.6, 21, 1.6, 21.7, .8, 1.4, W_EBONY); b(-.9, 1, .9, 3.4, 1, 1.5, W_EBONY)
    b(-1.6, 5, 1.6, 5.8, 1, 2, W_PINE); [b(q * 2 - .2, 3.6, q * 2 + .2, 6.4, 1, 1.06, W_EBONY) for q in (-1, 1)]


@prop('violin', .75)
def violin(p): _fiddle(p, .85, wood('3a120d 7a2e14 b0541e d98a3a f0b468')); p.box((5.2, 1, -.2), (5.6, 19, .2), W_PINE); p.box((5.7, 1.4, -.1), (5.9, 18.6, .1), flat(LINEN))


@prop('cello', 1.)
def cello(p): p.rod('y', (0, 0), 0, 4, .3, M_STEEL); p.M = p.M; [_fiddle(p, 1.6, wood('2a0f10 5a2018 8a3a1c b8652e d9984e'))]


@prop('mandolin', .7)
def mandolin(p):
    p.rod('z', (0, 6), -1.6, 1, 6, wood('4a2414 8a4a22 c07a3a e8b060', plank=1.4), 8); p.box((-3.6, 10, -1.2), (3.6, 13, .9), wood('4a2414 8a4a22 c07a3a e8b060')); p.rod('z', (0, 7), 1, 1.1, 1.9, W_EBONY, 8)
    p.box((-.8, 9, .9), (.8, 23, 1.7), W_EBONY); p.box((-1.4, 23, .2), (1.4, 27.6, 1.4), W_WALNUT); p.box((-1.8, 2.6, 1), (1.8, 3.4, 1.6), W_EBONY); [p.cube(s * 1.9, 24 + q, .8, .9, .6, .5, M_BRASS) for s in (-1, 1) for q in (0, 1.6, 3)]


@prop('music_stand', .9)
def music_stand(p):
    for s in (0, 90): p.box((-5, 0, -.4), (5, .8, .4), M_IRON, rot=('y', s))
    p.rod('y', (0, 0), 0, 20, .4, M_BRASS); p.box((-7, 19, -.6), (7, 30, 0), M_IRON, rot=('x', -22.5, (0, 19, 0))); staff = lambda d, w, h: [([d.line((2, y + k, w - 3, y + k), fill=hx('4a3a2a', 150)) for k in (0, 2)], [d.point((x, y + int(hs(x, y, 1) * 4) - 1), hx('120c10')) for x in range(3, w - 3, 2)]) for y in range(3, h - 4, 5)]
    for s in (-1, 1): p.box((s * .2, 19.6, 0), (s * 6.4, 29.4, .3), flat('ead6a2 f6ead0 fffaf0'), rot=('x', -22.5, (0, 19, 0)), art={'south': staff})


@prop('gramophone_blue', .6)
def gram(p): A.gramophone(p)


# ------------------------------------------------------------------ Crespi's back room
@prop('letters', .4)
def letters(p):
    """Perfumed letters tied with a ribbon, pressed pansies, a pen."""
    pp = lambda: flat('d6b97e ead6a2 f6ead0 fffaf0', base=.7)
    for i, (a, dx) in enumerate(((0, 0), (22.5, .4), (0, -.5), (-22.5, .3), (0, .2))): p.box((-6 + dx, i * .7, -4), (6 + dx, i * .7 + .6, 4), pp(), rot=('y', a))
    p.box((-.6, 0, -4.4), (.6, 3.9, 4.4), flat(ROSE)); p.box((-6.4, 0, -.5), (6.4, 3.8, .5), flat(ROSE)); p.box((-1.4, 3.8, -1.2), (1.4, 4.6, 1.2), flat(ROSE))
    p.box((7, 0, -5), (15, .3, 3), pp(), rot=('y', 22.5), art={'up': lambda d, w, h: [d.line((2, y, w - 3 - (y * 5) % 6, y), fill=hx('5a3a6a')) for y in range(3, h - 3, 2)]})
    for x, z, c in ((-10, 2, PLUM), (-9, -4, 'a45c0c fbc824 ffe75a'), (9, 6, PLUM)): p.box((x - 1.4, 0, z - .6), (x + 1.4, .3, z + .6), flat(c)); p.box((x - .6, .02, z - 1.4), (x + .6, .32, z + 1.4), flat(c)); p.cube(x, .3, z, .5, .2, .5, flat(YELP))
    p.box((0, 4.6, -5), (.5, 5, 5), flat(LINEN), rot=('y', 45))


@prop('basin', .6)
def basin(p):
    """The enamel basin of benzoin, a jug, a folded towel. Nothing else."""
    e = china('a3b4d8 cbd8ea e6eef5 f7fbfd ffffff', '1d3a8c 2c5bbd', lambda c: ((c.j == 0) * 1.))
    p.lathe(0, 0, [(0, .8, 4), (.8, 2, 5.4), (2, 3.6, 6.6)], e); p.ring('y', (0, 0), 7.4, .8, 3.4, 4.8, e, 16); p.rod('y', (0, 0), 3.7, 4, 6.7, flat('6e3a14 9c5a22 c8863a e8b464', gloss=.9, base=.55), 16)
    with p.at(11, 0, -3): p.lathe(0, 0, [(0, 1, 2.6), (1, 5, 3.4), (5, 7, 2.4), (7, 10, 1.8), (10, 11, 2.4)], e); p.box((2, 4, -.4), (4.4, 5, .4), e); p.box((3.6, 4, -.4), (4.4, 9, .4), e); p.box((1.6, 8.4, -.4), (4.4, 9.2, .4), e)
    p.box((-14, 0, -4), (-8.6, 1.4, 3), cloth(LINEN)); p.box((-13.6, 1.4, -3.6), (-9, 2.4, 2.4), cloth(LINEN)); p.box((-13.7, 1.6, 1.4), (-8.9, 2.5, 2), flat(ROSE))


# ------------------------------------------------------------------ lamps
def _mosaic(cols):
    r = [R(c) for c in cols] + [R(BRASS)]
    def fn(c):
        i, j = c.i + (c.j // 3 % 2), c.j; k = (h3(i // 2, j // 3, c.s, 3) * (len(r) - 1)).astype(int); g = (j % 3 == 2)
        return np.where(g, .35, .55 + .3 * h3(i // 2, j // 3, c.s, 5)), np.where(g, len(r) - 1, k)
    return Mat(r, fn, bev=.3, ao=0, form=.1)


GLOW = {'red': ('8a1010 e03020 ff7a4a', 'a05010 f0a020 ffe070', '701040 d03060 ff90a0'), 'blue': ('103a8a 2a7ae0 8ad0ff', '0a5a6a 20b0b8 90f0e8', '503aa0 9a80f0 e0d0ff'),
        'green': ('0a5a2a 20a050 90f0a0', '0a5a6a 20b0b8 90f0e8', '7a8a10 c8d830 f8ffa0'), 'amber': ('8a4a08 e8941a ffd860', 'a05010 f0a020 ffe070', '9a2a08 e0601a ffb060'), 'violet': ('4a1a8a 9048e0 d8a0ff', '8a1060 d840a0 ffa0d8', '103a8a 2a7ae0 8ad0ff')}


def _lamp(cols):
    def make(p):
        p.box((-.2, 17, -.2), (.2, 34, .2), Mat(BRASS, lambda c: np.where(c.j % 2 == 0, .85, .3), bev=0)); p.lathe(0, 0, [(0, 1, .8), (1, 2, 1.6), (2, 3, 2.6)], M_BRASS)
        g = _mosaic(cols); p.lathe(0, 0, [(3, 5, 4.4), (5, 7, 5.6), (7, 10, 6.2), (10, 12, 5.4), (12, 13.4, 4)], g, light=15); p.lathe(0, 0, [(13.4, 14.4, 3.2), (14.4, 16, 2), (16, 17, 1)], M_BRASS)
        p.ring('y', (0, 0), 6.5, .5, 8.2, 8.8, M_BRASS, 8)
    return make


for _k, _v in GLOW.items(): prop('lamp_' + _k, .8)(_lamp(_v))


@prop('lamp_table', .6)
def lamp_table(p):
    p.lathe(0, 0, [(0, 1, 5), (1, 2, 3.6), (2, 6, 1), (6, 8, 2.2), (8, 12, .9)], M_BRASS); p.lathe(0, 0, [(12, 14, 5), (14, 17, 7), (17, 20, 6.4), (20, 22, 4.4)], _mosaic(GLOW['amber'][:2] + GLOW['red'][:1]), light=15); p.lathe(0, 0, [(22, 23, 3), (23, 25, 1)], M_BRASS)


@prop('lamp_star', .8)
def lamp_star(p):
    """Pierced brass star lantern."""
    lit = Mat([R('6b4416 a0701f f0c95c'), R('ffc94a ffe88a fffbd8')], lambda c: (.6, ((c.i + c.j) % 3 == 0) | ((c.i - c.j) % 4 == 0)), ao=0)
    p.box((-.2, 14, -.2), (.2, 30, .2), M_BRASS); p.box((-4, 3, -4), (4, 11, 4), lit, light=14); p.box((-4, 3, -4), (4, 11, 4), lit, rot=('y', 45), light=14); p.box((-3.99, 3, -4.01), (3.99, 11, 4.01), lit, rot=('z', 45), light=14); p.lathe(0, 0, [(12, 13, 2), (13, 14.4, 1.2)], M_BRASS); p.cube(0, 0, 0, 1, 2, 1, M_BRASS)


@prop('chandelier', 1.1)
def chandelier(p):
    """Brass chandelier with eight candles and glass drops, hangs from its top. 26 wide, 26 high."""
    p.box((-.3, 14, -.3), (.3, 28, .3), M_BRASS); p.lathe(0, 0, [(3, 4, .8), (4, 7, 2.4), (7, 9, 1.4), (9, 13, 2), (13, 14, 1)], M_BRASS); p.ring('y', (0, 0), 9.6, .8, 6, 6.9, M_BRASS, 16)
    for k in range(8):
        with p.at(0, 0, 0, 'y', k * 45):
            p.box((-.35, 5.6, 1.6), (.35, 6.3, 11), M_BRASS); p.cube(0, 6.3, 10.6, 2.6, .5, 2.6, M_BRASS); p.cube(0, 6.8, 10.6, 1, 3.4, 1, flat(CREAM)); flame(p, 0, 10.2, 10.6, 1.); p.cube(0, 3.4, 10.6, .8, 2, .8, glass(GLASSW, 150, 240, 200)); p.cube(0, 3.6, 5.6, .7, 1.6, .7, glass(GLASSW, 150, 240, 200))
    p.ball(0, 2, 0, 1.4, glass(GLASSW, 160, 240, 200), 3)


@prop('sconce', .6)
def sconce(p):
    """Wall sconce with two candles, back at the north."""
    p.box((-2, 4, -4), (2, 13, -3.4), M_BRASS); p.plane('z', -3.3, (-1.8, 4.4), (1.8, 12.6), lambda d, w, h: d.rectangle((1, 1, w - 2, h - 2), outline=hx('fff3a0')), back=False)
    for s in (-1, 1): p.box((0, 5.4, -3.4), (s * 5, 6.2, -2.6), M_BRASS); p.box((s * 4.4, 5.4, -3.4), (s * 5.2, 6.4, 1), M_BRASS); p.cube(s * 4.8, 6.4, .6, 2.8, .6, 2.8, M_BRASS); p.cube(s * 4.8, 7, .6, 1.1, 4, 1.1, flat(CREAM)); flame(p, s * 4.8, 11, .6, 1.2)


# ------------------------------------------------------------------ carpets
RUGS = {'a': ('8a1c22', '1d2a52', 'e8c878', 'c8642a', '2a1418', 'med'), 'b': ('1d3a6c', '7a1c24', 'e8dcc0', '3f8a8a', '14182c', 'star'), 'c': ('2c5a3c', 'c8a050', 'f0e0b0', '8a2c22', '182a1c', 'garden'),
        'd': ('c05a24', '4a1c2c', 'f0d8a0', '2a6a78', '2c1210', 'dia'), 'e': ('4a2050', 'c88a38', 'f0e0c8', '3a8aa0', '1c0c20', 'med'), 'f': ('d8c49a', '8a2c22', '5a3a28', '2c4a6a', '3a2418', 'prayer')}


def _rugart(pal, fade=0.):
    fld, bor, lt, acc, dk, kind = pal
    N = {}
    def mix(c, x, y):
        if c not in N: N[c] = np.array(hx(c)[:3], float)
        r = N[c] * (.86 + .22 * N['noise'][y, x] + .07 * (((x * 7 + y * 13) % 5) / 4 - .5))
        if fade: g = r.mean(); r = r * (1 - fade) + np.array([g * .95 + 25, g + 28, g * .85 + 18]) * fade
        return tuple(int(q) for q in np.clip(r, 0, 255)) + (255,)
    def art(d, w, h):
        cx, cy = (w - 1) / 2, (h - 1) / 2; Y, X = np.mgrid[0:h, 0:w]; N['noise'] = vn(X / 5., Y / 9., 0 * X, 3)
        def f(x, y):
            e = min(x, w - 1 - x, y, h - 1 - y); u, v = abs(x - cx), abs(y - cy)
            if e < 1: return mix(dk, x, y)
            if e < 9:
                if e in (1, 8): return mix(lt, x, y)
                q = (x if e == min(y, h - 1 - y) else y); q = abs(q - (cx if e == min(y, h - 1 - y) else cy)); t = int(q) % 8
                return mix(acc if abs(t - 3.5) + abs(e - 4.5) < 2.2 else lt if abs(abs(t - 3.5) + abs(e - 4.5) - 3) < .6 else bor, x, y)
            if e == 9: return mix(dk, x, y)
            U, V = u / (cx - 9), v / (cy - 9)
            if kind == 'med':
                m = U + V * 1.0
                if m < .22: return mix(lt if m > .14 else acc, x, y)
                if m < .5: return mix(dk if m > .45 else (lt if (int(u) + int(v)) % 6 == 0 else bor), x, y)
                if m > 1.28: return mix(lt if m < 1.33 else (acc if (int(u) % 5 == 0 and int(v) % 5 == 0) else bor), x, y)
                return mix(lt if (int(u) % 7 == 3 and int(v) % 7 == 3) else acc if (int(u) % 7 in (2, 4) and int(v) % 7 == 3) or (int(u) % 7 == 3 and int(v) % 7 in (2, 4)) else fld, x, y)
            if kind == 'star':
                a, b = (u % 16) - 8, (v % 16) - 8; r = min(abs(a) + abs(b), max(abs(a), abs(b)) * 1.45)
                return mix(acc if r < 2.6 else lt if r < 4 else fld if r < 7 else dk if r < 7.8 else bor, x, y)
            if kind == 'garden':
                if int(u) in (0, 1) or int(v) % 20 in (0, 1): return mix(acc, x, y)
                a, b = (u % 11) - 5.5, (v % 10) - 5; r = math.hypot(a, b); return mix(acc if r < 1.5 else lt if r < 2.8 else dk if (int(a + b) % 5 == 0 and r < 4.5) else fld, x, y)
            if kind == 'dia':
                m = (u + v) % 14; return mix(lt if m < 1.5 else acc if m < 4 else fld if m < 9 else bor if m < 12 else dk, x, y)
            top = 9 + (abs(x - cx) * .9); on = y > top + 3                                     # prayer niche
            return mix(dk if abs(y - top - 3) < 1 else (fld if on and not (abs(x - cx) < 1.6 and y < h * .55 or (abs(x - cx) < 5 and h * .42 < y < h * .55)) else acc if on else bor), x, y)
        _pts(d, w, h, f)
    return art


for _k, _v in RUGS.items():
    def _mk(pal=_v, fade=0.): return lambda p: (p.box((-16, 0, -22.6), (16, .5, 22.6), flat(pal[4]), art={'up': _rugart(pal, fade), 'down': _rugart(pal, fade)}), p.box((-15.6, .05, 22.6), (15.6, .2, 23.9), flat(CREAM), faces='up', art={'up': _fringe}), p.box((-15.6, .05, -23.9), (15.6, .2, -22.6), flat(CREAM), faces='up', art={'up': _fringe}))
    def _hg(pal=_v, fade=0.): return lambda p: (p.box((-16, 1.4, -.3), (16, 47, .3), flat(pal[4]), art={'south': _rugart(pal, fade), 'north': _rugart(pal, fade)}), p.plane('z', 0, (-15.6, 0), (15.6, 1.4), _fringe))
    prop('rug_' + _k, 1.)(_mk()); prop('hang_' + _k, 1.)(_hg())
    if _k in 'bd': prop('hang_' + _k + '_old', 1.)(_hg(fade=.65))


def _fringe(d, w, h):
    for x in range(0, w):
        d.point((x, 0), hx('d8c8a0')); (x % 2 == 0) and d.line((x, 0, x, h - 1 - (x * 7 % 3 == 0)), fill=hx('ecd8a8'))


@prop('rolls', 1.)
def rolls(p):
    """Carpets rolled up and standing in a corner. 24 wide, 38 high."""
    for x, z, h, k, a in ((-9, -4, 34, 'a', 0), (-3, 1, 30, 'c', 0), (3.6, -5, 37, 'b', 0), (9, 0, 31, 'd', 0), (0, -8, 36, 'e', 0)):
        c = RUGS[k]; m = Mat([R(f'{c[4]} {c[0]} {c[0]}'), R(f'{c[1]} {c[1]}'), R(f'{c[2]} {c[2]}')], lambda q: (.5 + .2 * (q.i % 3 == 0), np.where((q.j // 3) % 9 == 0, 2, np.where(((q.j // 3) % 9 < 3) | ((q.i + q.j) % 9 == 0), 1, 0))))
        p.rod('y', (x, z), 0, h, 3, m, 8); p.rod('y', (x, z), h, h + .1, 2.2, flat('b08f58 ecd8a8', mottle=.6, scale=.7), 8); p.rod('y', (x, z), h * .6, h * .6 + .6, 3.2, flat(ROPE), 8)


# ------------------------------------------------------------------ cloth over the street, awnings
STR = {'red': ('b9252f', 'f1e4c8'), 'blue': ('2a5aa8', 'f1e4c8'), 'gold': ('e0a020', 'b9252f'), 'green': ('2f7a4a', 'f1e4c8'), 'violet': ('7a3a90', 'e8a83a'), 'rose': ('d85a80', 'fbf5e4'), 'plain': ('d8c49a', 'c8b080'), 'old': ('8a8a70', 'b0aa90')}


def _striped(a, b, wd=6, axis='x', old=False):
    """Woven stripes: colour by position along `axis` in units."""
    k = 'xyz'.index(axis)
    def fn(c):
        w = c.W; q = np.floor((w[..., k] + 240) / wd).astype(int) % 2
        lev = .62 + .1 * np.sin(w[..., 0] * .5) * .4 + .09 * ((c.i + c.j) % 2 - .5) + .16 * (vn(w[..., 0] / 7, w[..., 1] / 7, w[..., 2] / 5, 2) - .5) - .1 * (np.abs((w[..., k] + 240) % wd) < .5)
        if old: lev = lev - .4 * (vn(w[..., 0] / 5, w[..., 1] / 5, w[..., 2] / 5, 8) > .66)
        return lev, q
    sh = lambda h: ' '.join('%02x%02x%02x' % tuple(int(np.clip(int(h[i:i + 2], 16) * f + g, 0, 255)) for i in (0, 2, 4)) for f, g in ((.45, 0), (.7, 0), (.88, 4), (1, 8), (1.08, 22)))
    return Mat([sh(a), sh(b)], fn, bev=.2, form=.1, ao=.4)


def _span(a, b, ax='z', wd=4, old=False):
    def make(p):
        m = _striped(a, b, wd, ax, old); n = 6.5; e = lambda d, w, h: [d.line((x, h - 1 - (x % 4 < 2) * 2, x, h), fill=(0, 0, 0, 0)) for x in range(w)]
        p.box((-9.2, 0, -n), (9.2, .4, n), m); L = 14.4
        for s in (-1, 1): p.box((s * 9, 0, -n), (s * (9 + L), .4, n), m, rot=('z', s * 22.5, (s * 9, 0, 0)))
        for z in (-n, n):
            p.box((-9, -1.4, z - .1), (9, 0, z + .1), m)
        for s in (-1, 1): p.box((s * 9 - .2, .1, -n - .2), (s * (9 + L + .6), .5, -n + .3), flat(ROPE), rot=('z', s * 22.5, (s * 9, 0, 0))); p.box((s * 9 - .2, .1, n - .3), (s * (9 + L + .6), .5, n + .2), flat(ROPE), rot=('z', s * 22.5, (s * 9, 0, 0)))
    return make


for _k, _v in STR.items(): prop('span_' + _k, 3.2)(_span(*_v, ax='z' if _k in ('blue', 'gold', 'violet') else 'x', wd=4.4 if _k in ('blue', 'gold', 'violet') else 6, old=_k == 'old'))


def _awn(a, b, old=False):
    def make(p):
        m = _striped(a, b, 6, 'x', old)
        p.box((-23.7, 14, -.2), (23.7, 14.5, 21), m, rot=('x', 22.5, (0, 14, 0))); y, z = 14 - 21 * math.sin(math.radians(22.5)), 21 * math.cos(math.radians(22.5))
        def sc(d, w, h):                                             # cut the scallops
            im = d._image; px = im.load(); n = 12
            for x in range(w):
                t = abs((x % n) - (n - 1) / 2) / (n / 2); lim = h - 1 - int(3.2 * t * t + .4)
                for yy in range(lim, h): px[x, yy] = (0, 0, 0, 0)
        p.box((-23.7, y - 4, z - .1), (23.7, y + .4, z + .1), m, art={'south': sc, 'north': sc}); p.box((-23.7, y, z - .7), (23.7, y + .7, z), W_WALNUT)
        for s in (-1, 1): p.box((s * 23.4 - .25, y, 0), (s * 23.4 + .25, y + .5, z), M_IRON); p.box((s * 23.4 - .25, 2, -.2), (s * 23.4 + .25, y + 1.5, .3), M_IRON)
    return make


for _k, _v in STR.items(): prop('awning_' + _k, 1.6)(_awn(*_v, old=_k == 'old'))


# ------------------------------------------------------------------ goods
@prop('tray', .5)
def tray(p):
    """Brass tray with a long-handled coffee pot, two cups, sugar."""
    p.rod('y', (0, 0), 0, .8, 10, M_BRASS, 16); p.ring('y', (0, 0), 10.4, .7, .4, 1.6, M_BRASS, 16); p.lathe(-2, -3, [(.8, 3.4, 2.6), (3.4, 5, 2), (5, 6, 2.5)], M_COPPER); p.box((0, 5, -3.4), (9, 5.6, -2.6), M_BRASS)
    for x, z in ((4, 4), (-5, 4)): p.lathe(x, z, [(.8, 1.1, 2.2), (1.1, 3, 1.5)], china('cbd8ea f7fbfd ffffff', GOLD, lambda c: (c.j == 0) * 1.)); p.rod('y', (x, z), 3, 3.1, 1.2, flat('2c140c 4c2414'), 4)
    for x, z in ((0, 5.6), (1, 6.6), (-.6, 6.8)): p.cube(x, .8, z, 1, 1, 1, flat('ffffff f1e4c8'))


@prop('samovar', .7)
def samovar(p):
    p.box((-4, 0, -4), (4, 1.6, 4), M_BRASS); p.lathe(0, 0, [(1.6, 3, 2.4), (3, 5, 4), (5, 13, 5.6), (13, 15, 4.4), (15, 16, 5), (16, 18, 2.4)], M_BRASS)
    for s in (-1, 1): p.box((s * 5.4, 11, -.5), (s * 8, 12, .5), M_BRASS); p.box((s * 7.4, 8, -.6), (s * 8.2, 12, .6), W_EBONY)
    p.box((-.6, 4.6, 5), (.6, 5.6, 8), M_BRASS); p.box((-.3, 5.6, 7), (.3, 8, 7.5), M_BRASS); p.lathe(0, 0, [(18, 20.4, 2.6), (20.4, 21.4, 1.4)], china('cbd8ea f7fbfd ffffff', 'c54a6c e67c8e', lambda c: ((c.i + c.j) % 5 == 0) * 1.)); p.box((2.4, 18.6, -.3), (4.6, 19.4, .3), china('cbd8ea f7fbfd ffffff'))


@prop('spices', .9)
def spices(p):
    """Tray with eight heaps of spice and little scoops. 28 wide, 16 deep."""
    p.box((-14, 0, -8), (14, 1.2, 8), W_OAK)
    for z in (-8, -.4, 7.2): p.box((-14, 1.2, z), (14, 3, z + .8), W_OAK)
    for x in (-14, -7.2, -.4, 6.4, 13.2): p.box((x, 1.2, -8), (x + .8, 3, 8), W_OAK)
    cs = ('8a1c0a c8321a e85a30', 'a86a08 e0a018 f8d040', '7a2c10 b0501c d88040', '5a5a18 8a9030 b8c060', '3a1c10 5e3018 8a4c28', 'a03a08 e06a14 ffa040', '4a1a3a 7a3060 a85a90', 'c8b080 e8d8b0 fbf5e4')
    for i, c in enumerate(cs):
        x, z = -10.4 + 6.8 * (i % 4), -3.8 + 7.6 * (i // 4); m = flat(c, mottle=.5, scale=.7, bev=.2)
        p.lathe(x, z, [(1.2, 3, 2.9), (3, 4.6, 2.2), (4.6, 6, 1.4), (6, 7, .6)], m, n=8)
        if i % 3 == 0: p.box((x - .5, 4, z), (x + .5, 4.6, z + 4), W_PINE, rot=('x', 22.5))


@prop('sacks', 1.)
def sacks(p):
    """Three open sacks: coffee, saffron rice, chillies. 34 wide."""
    for x, z, c, h in ((-11, 0, '1c0e08 3a2010 5a3418', 13), (0, 2, 'a86a08 e0b040 f8e070', 11), (11, -1, '6a0a08 b01c14 e04030', 12)):
        p.rod('y', (x, z), 0, h, 5, cloth('6f4a24 9c7a49 c3a068 dfc79d', freq=4), 8); p.ring('y', (x, z), 5.6, 1.2, h - 1.6, h, cloth('8a6a3c b5935a d6b97e ead6a2', fold='x'), 8); p.rod('y', (x, z), h - 1, h - .4, 4.4, flat(c, mottle=.6, scale=.6), 8); p.rod('y', (x, z), h - .4, h + .8, 2.8, flat(c, mottle=.6, scale=.6), 8)


@prop('slippers', .5)
def slippers(p):
    """A pair of babouches with curled toes."""
    for s in (-1, 1): p.box((s * .6, 0, -5), (s * 4.6, 1, 5), leather(LEATH)); p.box((s * .6, 1, -1), (s * 4.6, 3, 5), leather(LRED, 'f0c95c fff3a0')); p.box((s * 1.4, 1, 5), (s * 3.8, 3.4, 6.6), leather(LRED)); p.box((s * 2, 3, 5.6), (s * 3.2, 5, 6.8), leather(LRED)); p.box((s * .9, 1, -4.8), (s * 4.3, 1.4, -1), flat(GOLD)); p.box((s * .6, 1, -5.2), (s * 4.6, 2.2, -4.4), leather(LRED))


@prop('slipper_rack', .9)
def slipper_rack(p):
    """Rack with three rows of slippers in all colours. 28 wide, 30 high."""
    for s in (-1, 1): p.box((s * 14, 0, -4), (s * 13, 30, 4), W_WALNUT)
    cs = (LRED, NAVY, 'a45c0c dc9414 fbc824', LGREEN, PLUM, LEATH, ROSE)
    for j, y in enumerate((3, 12, 21)):
        p.box((-13, y, -4), (13, y + 1, 4), W_WALNUT, rot=None)
        for i in range(4):
            x = -9.7 + i * 6.5; c = leather(cs[(i * 2 + j * 3) % 7], 'f0c95c fff3a0')
            for q in (-1.4, 1.4): p.box((x + q - 1.1, y + 1, -3), (x + q + 1.1, y + 1.6, 3), leather(LEATH)); p.box((x + q - 1.1, y + 1.6, 0), (x + q + 1.1, y + 3.4, 3), c); p.box((x + q - .5, y + 3, 2.6), (x + q + .5, y + 4.6, 3.8), c)


def _dummy(p, kind):
    p.lathe(0, 0, [(0, 1, 4), (1, 2, 2)], W_WALNUT); p.rod('y', (0, 0), 2, 14, .6, W_WALNUT)
    can = flat('a88a58 cdb07a e6d0a0 f6e8c8', mottle=.12); m = {'bare': can, 'suit': cloth('0d0b14 1c1a26 302e3e 4a485a', freq=6), 'dress': cloth(VELVET, freq=4), 'mould': dots(cloth('3a4034 5a604c 7c8068 a0a488', freq=4), '2a3a24 4a6a3c', .16, .5, 2), 'bride': cloth(LINEN, freq=4)}[kind]
    p.box((-4, 14, -2.6), (4, 19, 2.6), m); p.box((-3.4, 19, -2.3), (3.4, 22, 2.3), m); p.box((-4.6, 22, -2.8), (4.6, 29, 2.8), m); p.box((-5.4, 26, -2.4), (5.4, 29.4, 2.4), m); p.box((-1.6, 29.4, -1.4), (1.6, 32, 1.4), can); p.rod('y', (0, 0), 32, 32.8, 1.6, W_WALNUT, 8); p.ball(0, 33.6, 0, .8, M_BRASS, 2)
    if kind in ('dress', 'bride', 'mould'): p.box((-5.4, 8, -4), (5.4, 14.4, 4), m); p.box((-6.4, 2, -5), (6.4, 8.4, 5), m); [p.box((s * 5.2, 20, -1.6), (s * 7, 28, 1.6), m) for s in (-1, 1)]; p.box((-4.8, 18.4, -3), (4.8, 19.6, 3), flat(GOLD if kind == 'dress' else ROSE))
    if kind == 'suit':
        p.box((-1.6, 21, 2.8), (1.6, 29.4, 3), flat('e0dcd0 ffffff'), art={'south': lambda d, w, h: d.line((w // 2, 2, w // 2, h - 3), fill=hx('8a1429'), width=2)}); p.box((-4.8, 10, -3), (4.8, 15, 3), m); [p.box((s * 5.2, 17, -1.7), (s * 7.2, 29, 1.7), m) for s in (-1, 1)]; [p.cube(1.2, y, 3, .6, .6, .4, M_GOLD) for y in (15, 17.5, 20)]
        p.box((-8, 24, 2.4), (-2, 24.8, 3), flat('fbc824 ffe75a'), rot=('z', 45))


for _k in ('bare', 'suit', 'dress', 'mould', 'bride'): prop('dummy_' + _k, .95)(lambda p, k=_k: _dummy(p, k))


@prop('boots', .7)
def boots(p):
    """Three pairs of shoes in a row. 26 wide."""
    for x, c, h in ((-9, LEATH, 9), (0, LRED, 4), (9, '0d0b10 1d1a22 312c36 4a434e', 7)):
        for s in (-1.9, 1.9): p.box((x + s - 1.5, 0, -4), (x + s + 1.5, .8, 4.6), W_WALNUT); p.box((x + s - 1.4, .8, -4), (x + s + 1.4, 3, 4.4), leather(c)); p.box((x + s - 1.5, 3, -4), (x + s + 1.5, h, -.4), leather(c, 'f0c95c fff3a0')); p.box((x + s - .8, 3, -.4), (x + s + .8, 3.8, 2), flat(CREAM if h < 5 else LEATH))


@prop('last', .6)
def last(p):
    """Cobbler's iron foot with a boot on it, hammer, nails, thread."""
    p.box((-5, 0, -4), (5, 1, 4), M_IRON); p.box((-1, 1, -1), (1, 8, 1), M_IRON); p.box((-2.4, 8, -5), (2.4, 9.6, 6), leather(LEATH)); p.box((-2.2, 5, 1), (2.2, 8, 6), leather(LEATH)); p.box((-2.6, 0 + 9.6, -5), (2.6, 10.4, 6), W_WALNUT)
    p.box((7, 0, -5), (8, .9, 5), W_PINE, rot=('y', 22.5)); p.box((5.2, 0, 3.6), (10, 1.8, 5.4), M_STEEL, rot=('y', 22.5)); p.rod('y', (-8, 2), 0, 2.4, 1.6, flat(CREAM), 8); [p.box((-9 + q, 0, -4 + q * .7), (-8.7 + q, .3, -2.6 + q * .7), M_STEEL) for q in (0, 1, 2.2)]


@prop('mirror', 1.)
def mirror(p):
    """Tall gilt mirror to hang or lean, 16 wide, 30 high, back at the north."""
    p.box((-7, 2, -1), (7, 26, -.4), flat('5e7a94 8cb0c8 b8d8e8 e0f2fa', mottle=.3, scale=8, gloss=.8), art={'south': lambda d, w, h: [d.line((x, 0, x - 16, h), fill=hx('ffffff', 70)) for x in (9, 10, 11, 24)]})
    for s in (-1, 1): p.box((s * 6.6, 1.4, -1), (s * 8, 26.6, .6), M_GOLD); p.ball(s * 7.4, 27, 0, 1.3, M_GOLD, 2)
    p.box((-8, .6, -1), (8, 2, .6), M_GOLD); p.box((-8, 26, -1), (8, 27.4, .6), M_GOLD); p.box((-4, 27.4, -1), (4, 29, .5), M_GOLD); p.box((-1.6, 29, -1), (1.6, 31, .5), M_GOLD)


@prop('beads', 1.)
def beads(p):
    """Curtain of glass beads for a doorway, hangs from its top. 16 wide, 40 high."""
    cs = ('e34b42', 'fbc824', '2478d2', '55a852', 'f28aa0', 'ffffff', 'a24c8a', '4aa8ec')
    def art(d, w, h):
        for i, x in enumerate(range(1, w, 3)):
            L = h - 3 - (i * 5) % 7
            for y in range(0, L): k = (y + i * 3) % 4; d.point((x, y), hx(cs[(y // 4 * 3 + i) % 8]) if k < 2 else hx('d2b57c', 190)); (k < 2 and (y // 4 + i) % 3 == 0) and d.point((x + 1, y), hx(cs[(y // 4 * 3 + i) % 8]))
    p.plane('z', 0, (-8, 0), (8, 40), art); p.rod('x', (40, 0), -8, 8, .5, M_BRASS)


@prop('necklaces', .7)
def necklaces(p):
    """Rail with strings of glass beads. 26 wide, 24 high."""
    p.rod('x', (23, 0), -13, 13, .5, M_BRASS)
    for s in (-1, 1): p.rod('y', (s * 12.4, 0), 0, 23, .5, M_BRASS); p.box((s * 12.4 - 1, 0, -4), (s * 12.4 + 1, .8, 4), M_BRASS)
    cs = ('e34b42', '2478d2', 'fbc824', '55a852', 'f28aa0', 'ffffff', 'a24c8a', '4aa8ec', 'f39a34')
    def art(d, w, h):
        for i in range(9):
            x0, r = 3 + i * 5, 3 + (i % 3); L = 18 + (i * 7) % 14
            for t in range(L * 2):
                a = t / (L * 2) * 2 - 1; x = x0 + r * math.sqrt(max(0, 1 - (max(0, abs(a) * 0) ** 2))) * a; y = L * (1 - abs(a) ** 2.2); (t % 3 < 2) and d.rectangle((int(x), int(y), int(x) + (t % 6 == 0), int(y)), fill=hx(cs[(i + t // 9) % 9]))
    p.plane('z', .6, (-12, 1), (12, 23), art)


@prop('ducks', 1.)
def ducks(p):
    """Back of the shooting gallery: three rows of tin ducks, clay pipes, a wheel, a painted sea. 46 wide, 40 high."""
    def sea(d, w, h):
        for y in range(h):
            for x in range(w): d.point((x, y), hx(('8ac4e8', '6fb0dc', '5a9ccc')[min(2, y * 4 // h)] if y < h * .55 else ('2a6a9a', '3a7eb0')[(y + int(2 * math.sin(x / 5))) // 3 % 2]))
        d.ellipse((w - 26, 4, w - 12, 18), fill=hx('fbe08a')); d.rectangle((0, h - 6, w, h), fill=hx('7a2a1c'))
    p.box((-23, 0, -2), (23, 40, -1), W_OAK, art={'south': sea}); yl = lambda y: p.box((-23, y, -1), (23, y + 1.2, 3.4), Mat([R(RED), R(CREAM)], lambda c: (.6, (c.i // 5) % 2)))
    for j, y in enumerate((6, 16, 26)):
        yl(y)
        for i in range(5):
            x = -18 + i * 9 + 3 * (j % 2); c = flat(('fbc824 ffe75a', 'ffffff f1e4c8', 'bf2430 e34b42')[(i + j) % 3], base=.6)
            if j == 1 and i == 2: p.box((x - 2.4, y + 1.2, .4), (x + 2.4, y + 5, 1.2), c, rot=('x', 67.5, (x, y + 1.4, .8))); continue
            p.box((x - 2.4, y + 1.2, .4), (x + 2.4, y + 4, 1.2), c); p.box((x - 3.4, y + 3.4, .4), (x - 1, y + 6.4, 1.2), c); p.box((x - 4.6, y + 4.4, .5), (x - 3.4, y + 5.2, 1.1), flat('d8552a fbb23c')); p.rod('z', (x + .4, y + 2.6), 1.2, 1.3, .9, flat('120c10 221820'), 4)
    for i in range(7): x = -18 + i * 6; p.box((x - .3, 35, 0), (x + .3, 38, .6), flat(LINEN)); p.box((x - .3, 34.4, 0), (x + 1.2, 35.4, .9), flat(LINEN))
    for s in (-1, 1): p.box((s * 23, 0, -2), (s * 21.4, 40, 4), flat(VELVET, gloss=.2))


@prop('popgun', .8)
def popgun(p):
    """Gallery rifle lying down, 26 long, muzzle to the north."""
    p.box((-.8, 0, -13), (.8, 1.4, 0), M_STEEL); p.box((-1, 0, -4), (1, 1.6, 6), W_WALNUT); p.box((-1, -0, 6), (1, 3, 13), W_WALNUT); p.box((-.3, 1.4, -12.4), (.3, 2, -11.8), M_BRASS); p.box((-1.1, .4, -1), (1.1, 1.2, .6), M_BRASS)


@prop('fritters', .7)
def fritters(p):
    """Iron pan of hot fat with fritters, a leaf heaped with golden ones. 28 wide."""
    p.rod('y', (-6, 0), 0, 2.6, 7, M_IRON, 8); p.ring('y', (-6, 0), 7.6, .8, 2, 3.4, M_IRON, 8); p.rod('y', (-6, 0), 2.6, 2.8, 6.6, flat('8a5a14 c48a1c edba28', gloss=.8), 8); p.box((-6.6, 2.6, 7), (-5.4, 3.4, 15), M_IRON)
    f = flat('8d4a1a bd7328 dfa048 f4cc7e', mottle=.4, scale=1)
    for x, z in ((-8, -2), (-4, -3), (-6, 1.6), (-9, 2), (-2.8, 1)): p.rod('y', (x, z), 2.6, 3.8, 1.9, f, 4)
    p.box((3, 0, -6), (15, .4, 6), flat(LEAF, mottle=.3), rot=('y', 22.5))
    for i, (x, y, z) in enumerate(((6, .4, -3), (10, .4, -3), (7, .4, 1), (11, .4, 1), (8.6, .4, 4), (8, 1.9, -1.6), (10.4, 1.9, -.6), (9, 1.9, 1.6), (9.2, 3.4, 0))): p.box((x - 1.9, y, z - 1.4), (x + 1.9, y + 1.5, z + 1.4), f, rot=('y', (0, 22.5, 45, -22.5)[i % 4]))


@prop('jars', .7)
def jars(p):
    """Three glass jars of sweets. 26 wide, 16 high."""
    for x, cs, k in ((-9, (RED, CREAM), 0), (0, (YELP, 'a45c0c dc9414'), 1), (9, (ROSE, '3f7a62 72b08c b4dcbc'), 2)):
        m = Mat([R(c) for c in cs], lambda c: (.45 + .4 * h3(c.i // 2, c.j // 2, c.s, 3), (h3(c.i // 2, c.j // 2, c.s, 7) > .5).astype(int)), ao=.3)
        p.rod('y', (x, 0), .6, 9 + k, 3.4, m, 8); p.rod('y', (x, 0), 0, 13, 4, glass(GLASSW, 40, 190, 110), 8); p.rod('y', (x, 0), 13, 14, 4.2, M_BRASS, 8); p.ball(x, 15, 0, 1.2, M_BRASS, 2)


@prop('delights', .7)
def delights(p):
    """Tray of baklava lozenges and a pyramid of rose jelly under sugar. 30 wide."""
    p.box((-15, 0, -7), (0, 1, 7), M_COPPER); bk = Mat([R(CARAM), R('3f7a2a 7db038 abd052')], lambda c: (.5 + .25 * ((c.j % 3) == 0) * (c.n[1] < .5), (c.n[1] > .5) & (h3(c.i, c.j, c.s, 4) > .72)))
    for i in range(4):
        for j in range(3): p.box((-13.6 + i * 3.3, 1, -5.6 + j * 3.9), (-11 + i * 3.3, 3.2, -2.6 + j * 3.9), bk, rot=('y', 22.5))
    p.rod('y', (8, 0), 0, 1, 6.6, china('cbd8ea f7fbfd ffffff'), 8)
    for y, r in ((1, 3), (3.4, 2), (5.8, 1)):
        for i in range(r):
            for j in range(r): p.cube(8 + (i - (r - 1) / 2) * 2.8, y, (j - (r - 1) / 2) * 2.8, 2.4, 2.4, 2.4, dots(flat(('d85a80 f28aa0 ffbcc0', 'dc9414 fbc824 ffe75a', '55a852 8fd070 c8f0b0')[(i + j + r) % 3], alpha=255, gloss=.3), 'ffffff ffffff', .22, .9))


@prop('sugarpull', 1.)
def sugarpull(p):
    """Iron hook on the wall with a hank of pulled sugar. Back at the north."""
    p.box((-2, 20, -1), (2, 26, -.2), W_OAK); p.box((-.4, 21.6, -.4), (.4, 22.4, 4), M_IRON); p.box((-.4, 22, 3.4), (.4, 24, 4), M_IRON); m = Mat([R(PINK), R('f1e4c8 ffffff')], lambda c: (.65, ((c.j + c.i * 2) // 4) % 2), gloss=.6)
    for s in (-1, 1): p.box((s * .2, 6, .8), (s * 2.6, 22.6, 3), m); p.box((s * .6, 3.4, 1), (s * 2.4, 6, 2.8), m)
    p.box((-2.6, 22, .8), (2.6, 23.4, 3), m); p.box((-2.2, 2.4, 1), (2.2, 4, 2.8), m)


@prop('scales', .6)
def scales(p):
    """Brass shop balance. 24 wide, 20 high."""
    p.box((-6, 0, -4), (6, 1.8, 4), W_WALNUT); p.rod('y', (0, 0), 1.8, 17, .7, M_BRASS); p.ball(0, 18, 0, 1.2, M_BRASS, 3); p.box((-11, 15.4, -.4), (11, 16.2, .4), M_BRASS); p.box((-.2, 9, .7), (.2, 15, 1), M_STEEL)
    for s, y in ((-1, 5.4), (1, 5.4)):
        for q in (-3, 3): p.box((s * 10 + q * .5 - .1, y, -.1), (s * 10 + q * .5 + .1, 15.4, .1), M_BRASS, rot=None)
        p.rod('y', (s * 10, 0), y - .8, y, 3.8, M_BRASS, 8)
    p.rod('y', (10, 0), 5.4, 7.4, 1.4, M_BRASS, 8); p.cube(-10, 5.4, 0, 3, 1.6, 2.4, flat(GOLD))


@prop('register', .6)
def register(p):
    """Ornate cash register, keys to the south. 18 wide, 20 high."""
    p.box((-9, 0, -7), (9, 4, 6), M_BRASS, art={'south': carved('3a2210', 'fdeb9e', 'flower')}); p.box((-8, 4, -7), (8, 13, 0), M_BRASS, art={'south': carved('3a2210', 'fdeb9e', 'flower')}); p.box((-8, 4, 0), (8, 7, 4.6), M_BRASS); p.box((-7.4, 13, -5), (7.4, 17, -2), glass(GLASSW, 80, 220, 170)); p.box((-7, 13, -4), (7, 16.4, -3.4), flat(CREAM), art={'south': lambda d, w, h: (d.line((5, 3, 5, h - 2), fill=hx('8a1429'), width=2), d.line((12, 3, 12, h - 2), fill=hx('14161f'), width=2), d.line((19, 3, 19, h - 2), fill=hx('14161f'), width=2))}); p.box((-8.4, 17, -5.6), (8.4, 18.6, -1.6), M_BRASS)
    for i in range(6):
        for j in range(2): p.cube(-6 + i * 2.4, 7 + j * 1.6, 3 - j * 2.4, 1.5, .8, 1.5, flat(CREAM if (i + j) % 3 else RED))


@prop('jewels', .6)
def jewels(p):
    """Velvet tray with rings, a chain and five little gold fish. 24 wide."""
    p.box((-12, 0, -7), (12, 1.6, 7), W_EBONY); p.box((-11, 1.6, -6), (11, 2, 6), flat(NAVY, base=.45))
    for i in range(5): x = -8.4 + i * 4.2; p.box((x - 1.4, 2, -4.4), (x + 1, 2.6, -3), flat(GOLD, base=.65)); p.box((x + 1, 2, -4.7), (x + 1.9, 2.5, -2.7), flat(GOLD)); p.box((x - 1.1, 2.6, -3.9), (x - .8, 2.7, -3.6), flat(RED))
    for i in range(6): x = -9 + i * 3.6; p.ring('y', (x, 1), 1, .3, 2, 2.5, M_GOLD, 4); p.cube(x, 2.4, 0, .8, .8, .8, flat((RED, SKYB, '3f7a62 72b08c b4dcbc')[i % 3], gloss=.6))
    p.box((-9, 2, 3.4), (9, 2.4, 3.9), M_GOLD); p.cube(0, 2, 4.6, 1.6, .7, 1.6, flat(RED, gloss=.6))


@prop('perfumes', .5)
def perfumes(p):
    """Perfume bottles on a mirror tray. 20 wide."""
    p.box((-10, 0, -6), (10, .8, 6), M_GOLD); p.box((-9, .8, -5), (9, 1, 5), flat('8cb0c8 b8d8e8 e0f2fa', gloss=.6))
    for x, z, w, h, c in ((-6.4, -1, 4, 7, 'a8325c f28aa0 ffe6e0'), (-1, -2, 3, 10, 'c48a1c ffdc48 fff08a'), (3.6, 0, 4.4, 5, '2a7ae0 8ad0ff d0f0ff'), (7.6, -2, 2.4, 8, '4a1c4c a24c8a e0b0d0'), (0, 2.6, 2.6, 4, '3f7a62 b4dcbc f2fff0')):
        p.cube(x, 1, z, w, h * .7, w * .7, liquid(c, 235)); p.cube(x, 1 + h * .7, z, w * .4, h * .12, w * .4, M_GOLD); p.ball(x, 1 + h * .95, z, w * .3, glass(GLASSW, 150, 240, 200), 2)


@prop('pots', 1.)
def pots(p):
    """Rail with copper and brass pots, ladles and a grater hanging. 32 wide, 24 high, hangs from its top."""
    p.rod('x', (23, 0), -16, 16, .5, M_IRON)
    for x, r, m, L in ((-12.6, 3.4, M_COPPER, 7), (-5.6, 2.6, M_BRASS, 5), (.4, 3, M_COPPER, 9), (7, 2.2, M_IRON, 5), (12.6, 3.2, M_BRASS, 7)):
        p.box((x - .3, 23 - L, -.2), (x + .3, 23, .2), M_IRON); p.rod('z', (x, 23 - L - r), -1.6, 1, r, m, 8); p.ring('z', (x, 23 - L - r), r + .2, .5, .6, 1.4, m, 8)
    for x in (-9, 3.8, 10): p.box((x - .2, 10, -.2), (x + .2, 23, .2), M_STEEL); p.box((x - 1.2, 8, -.6), (x + 1.2, 10.4, .8), M_STEEL)


@prop('roulette', .8)
def roulette(p):
    """Roulette wheel with ball and chips. 26 wide."""
    p.rod('y', (0, 0), 0, 3, 11, W_MAHOG, 16); p.ring('y', (0, 0), 12, 1.6, 1.6, 4.4, W_MAHOG, 16)
    sl = Mat([R(RED), R('0d0b10 221820 352731'), R('123a20 2a7a44')], lambda c: (.6, np.where((k := (np.floor((np.arctan2(c.W[..., 2], c.W[..., 0]) / math.pi + 1) * 12)).astype(int)) == 0, 2, k % 2)))
    p.rod('y', (0, 0), 3, 3.4, 9.6, sl, 16); p.rod('y', (0, 0), 3.4, 4, 6, W_WALNUT, 16); p.lathe(0, 0, [(4, 5, 2), (5, 7, .8), (7, 8, 1.4)], M_BRASS); p.box((-5, 5.4, -.3), (5, 6, .3), M_BRASS); p.box((-.3, 5.4, -5), (.3, 6, 5), M_BRASS); p.ball(6.6, 4, 4.4, .7, flat(LINEN), 2)
    for x, z, n, c in ((14, 6, 4, RED), (15, 2, 2, YELP), (13.6, -4, 5, BLUEP)): [p.rod('y', (x, z), i * .7, i * .7 + .6, 1.4, flat(c, base=.5 + .1 * (i % 2)), 4) for i in range(n)]


@prop('dice', .5)
def dice(p):
    """Leather cup, three dice, coins, a hand of cards."""
    p.rod('z', (2, -5), -4, 3, 2, leather(LEATH), 8)
    for x, z, a in ((3, 0, 0), (6, 3, 22.5), (7, -2, 45)): p.cube(x, 0, z, 1.9, 1.9, 1.9, flat(LINEN), rot=('y', a), art={k: lambda d, w, h: [d.point(q, hx('8a1429')) for q in ((0, 0), (w - 1, h - 1), (w // 2, h // 2))] for k in ('up', 'south')})
    for i in range(5): p.box((-9 + i * 1.6, i * .1, 3), (-6 + i * 1.6, i * .1 + .1, 7.4), flat(CREAM), rot=('y', (i - 2) * 22.5 if abs(i - 2) < 2 else 0), art={'up': lambda d, w, h: d.rectangle((w // 2 - 1, h // 2 - 1, w // 2, h // 2), fill=hx('b9252f'))})
    for x, z, n in ((9, 6, 3), (11, 4, 5), (-1, 5, 2)): [p.rod('y', (x, z), i * .5, i * .5 + .4, 1, M_GOLD, 4) for i in range(n)]


@prop('crystal', .5)
def crystal(p):
    """Crystal ball with a town in it, on a brass foot."""
    p.lathe(0, 0, [(0, 1, 4), (1, 2, 2.6), (2, 3.4, 3.4)], M_BRASS); p.ball(0, 8, 0, 4.8, flat('3a2a6a 5a6ab0 8ac0e0 d0f4f8', mottle=.5, scale=2.4, gloss=.9), 6, light=9); p.box((-1.6, 5, 3.6), (1.6, 7, 4.9), flat('fff3a0 ffffff'), light=12, art=None)


@prop('hand', 1.)
def hand(p):
    """Palmist's chart: a painted hand with its lines. 16 x 24."""
    def art(d, w, h):
        d.rectangle((0, 0, w - 1, h - 1), fill=hx('2a1030'), outline=hx('f0c95c')); s = hx('e6b48c'); d.rectangle((9, 22, 23, 38), fill=s); [d.rectangle((9 + i * 4, (12, 8, 9, 13)[i], 11 + i * 4, 24), fill=s) for i in range(4)]; d.polygon([(23, 26), (28, 19), (30, 21), (24, 34)], fill=s)
        for q in (((10, 30), (16, 27), (22, 24)), ((10, 27), (15, 25), (21, 21)), ((21, 26), (17, 31), (16, 38))): d.line(q, fill=hx('8a1429'))
        [d.point((int(4 + hs(i, 1, 1) * 26), int(3 + hs(i, 2, 1) * 42)), hx('fff3a0')) for i in range(14)]; d.ellipse((14, 30, 18, 34), outline=hx('2478d2'))
    p.box((-8, 0, -.5), (8, 24, 0), W_EBONY, art={'south': art})


@prop('signpaper', 1.)
def signpaper(p):
    """A sheaf of slips in a box for the fortune-telling bird."""
    p.box((-5, 0, -3), (5, 3, 3), W_MAHOG); [p.box((-4.2 + i * 1.4, 1, -2), (-3.4 + i * 1.4, 4.6 + (i % 3) * .4, 2), flat((ROSE, YELP, SKYB, CREAM)[i % 4], base=.7)) for i in range(7)]


# ------------------------------------------------------------------ photographer
@prop('backdrop', 1.)
def backdrop(p):
    """Painted canvas on rollers: sea, balustrade, a palm that never grew anywhere. 46 wide, 44 high."""
    def art(d, w, h):
        for y in range(h): t = y / h; c = [int(a + (b - a) * min(1, t * 1.6)) for a, b in zip((150, 165, 178), (226, 214, 190))]; d.line((0, y, w, y), fill=tuple(c) + (255,))
        for x, y, r in ((18, 14, 8), (28, 12, 6), (70, 20, 9), (60, 22, 6)): d.ellipse((x - r * 1.6, y - r * .5, x + r * 1.6, y + r * .5), fill=hx('efe6d2'))
        d.rectangle((0, int(h * .5), w, int(h * .68)), fill=hx('8a9a9c')); [d.line((x, int(h * .5) + y, x + 6, int(h * .5) + y), fill=hx('b4c0bc')) for x, y in ((8, 4), (30, 8), (56, 3), (74, 9), (44, 12))]
        d.polygon([(52, int(h * .5)), (60, int(h * .42)), (74, int(h * .44)), (84, int(h * .5))], fill=hx('7a8684')); d.line((12, h - 8, 16, 26), fill=hx('6a5a48'), width=3)
        for a in range(0, 360, 40): d.line((16, 26, 16 + 14 * math.cos(math.radians(a)), 26 + 7 * math.sin(math.radians(a)) + 3), fill=hx('5a6650'), width=2)
        y0 = int(h * .7); d.rectangle((0, y0, w, y0 + 3), fill=hx('e8dcc4')); [d.rectangle((x, y0 + 4, x + 3, y0 + 14), fill=hx('d8c8ac')) for x in range(2, w, 8)]; d.rectangle((0, y0 + 14, w, y0 + 17), fill=hx('e8dcc4')); d.rectangle((0, y0 + 18, w, h), fill=hx('a89880'))
        [d.line((x, y0 + 18, x - 10, h), fill=hx('8a7c68')) for x in range(6, w + 10, 12)]
    p.box((-22, 1, -.3), (22, 42, .1), flat(SAND), art={'south': art}); p.rod('x', (42.6, 0), -23, 23, 1, W_PINE); p.rod('x', (1, .3), -23, 23, .9, W_PINE)


def _photo(d, x, y, w, h, k):
    """A tiny cabinet portrait."""
    s = ('3a2c20', '5a4632', '8a7050', 'c0a880', 'e8d8b4'); d.rectangle((x, y, x + w, y + h), fill=hx('f1e4c8'), outline=hx('8a6a3c')); d.rectangle((x + 1, y + 1, x + w - 1, y + h - 2), fill=hx(s[2 + k % 2])); c = x + w // 2
    if k % 5 == 4: d.ellipse((c - 2, y + 3, c - 1, y + 5), fill=hx(s[4])); d.ellipse((c + 1, y + 3, c + 2, y + 5), fill=hx(s[4])); d.rectangle((c - 3, y + 6, c + 3, y + h - 2), fill=hx(s[0]))
    else: d.ellipse((c - 1, y + 2, c + 1, y + 5), fill=hx(s[4])); d.polygon([(c - 3, y + h - 2), (c - 1, y + 6), (c + 1, y + 6), (c + 3, y + h - 2)], fill=hx(s[(k * 3) % 2])); (k % 3 == 0) and d.line((c - 2, y + 2, c + 2, y + 2), fill=hx(s[0]))


@prop('photos', 1.)
def photos(p):
    """Prints drying on a line. 40 wide."""
    p.box((-20, 11, -.1), (20, 11.3, .1), flat(ROPE))
    for i in range(7):
        x = -17 + i * 5.6; p.plane('z', .3, (x - 2.2, 4.6 - (i % 3) * .5), (x + 2.2, 11.2), lambda d, w, h, k=i: _photo(d, 0, 0, w - 1, h - 1, k), d=2); p.cube(x, 10.8, .2, .6, 1.4, .8, W_PINE)


@prop('portraits', 1.)
def portraits(p):
    """Board with twelve cabinet portraits. 34 x 28, back at the north."""
    p.box((-17, 0, -1), (17, 28, 0), flat(LRED, base=.4)); p.ring('z', (0, 14), 1, .1, 0, .1, M_GOLD, 4)
    for i in range(12): x, y = -15.4 + (i % 4) * 8, 1.6 + (i // 4) * 8.8; p.plane('z', .15, (x, y), (x + 6.8, y + 7.8), lambda d, w, h, k=i: _photo(d, 0, 0, w - 1, h - 1, k * 3 + 1), back=False, d=2)
    for s in (-1, 1): p.box((s * 17, 0, -1), (s * 16, 28, .6), M_GOLD); p.box((-17, (s + 1) * 13.5, -1), (17, (s + 1) * 13.5 + 1, .6), M_GOLD)


@prop('opera', 1.)
def opera(p):
    """Poster of Bruno's theatre: two masks. 16 x 24."""
    def art(d, w, h):
        d.rectangle((0, 0, w - 1, h - 1), fill=hx('7a1420'), outline=hx('f0c95c')); d.rectangle((2, 2, w - 3, h - 3), outline=hx('f0c95c'))
        for x, y, c, s in ((4, 10, 'f1e4c8', 1), (15, 17, 'f0c95c', -1)):
            d.ellipse((x, y, x + 12, y + 14), fill=hx(c)); d.rectangle((x + 2, y + 4, x + 4, y + 5), fill=hx('2a0f10')); d.rectangle((x + 8, y + 4, x + 10, y + 5), fill=hx('2a0f10')); d.arc((x + 3, y + 7 + (s < 0) * 2, x + 9, y + 12 + (s < 0) * 2), 0 if s > 0 else 180, 180 if s > 0 else 360, fill=hx('2a0f10'), width=2)
        for y in (5, 7, 36, 39, 42): d.line((6 + y % 3, y, w - 7 - y % 4, y), fill=hx('ffdb4a'))
    p.box((-8, 0, -.2), (8, 24, 0), flat(CREAM), art={'south': art})


# ------------------------------------------------------------------ cemetery
def _wreath(p, cols, ribbon):
    lf = Mat([R(LEAF), R('0d2018 173626 28553a 437a52')], lambda c: (.45 + .4 * h3(c.i, c.j // 2, c.s, 2) - .2 * (c.j % 3 == 0), (h3(c.i // 2, c.j // 2, c.s, 5) > .5).astype(int)))
    for i in range(16):
        with p.at(0, 17, 0, 'z', i * 22.5): p.box((-2.2, 6.4, -1.2), (2.2, 10.6 + (i % 2) * .8, 1.6), lf); (i % 2 == 0) and p.box((-1.5, 7.2, 1.4), (1.5, 9.8, 2.6), flat(cols[i // 2 % len(cols)], base=.62, mottle=.3, scale=1)); (i % 2 == 0) and p.box((-.5, 8, 2.6), (.5, 9, 2.9), flat(YELP))
    for s in (-1, 1): p.box((s * 6 - .4, 0, -2), (s * 6 + .4, 14, -1.2), W_OAK, rot=('z', -s * 0)); p.box((s * .4, 1.4, 1.6), (s * 2.6, 9, 2), flat(ribbon), rot=('z', s * 22.5, (0, 9, 1.8)))
    p.box((-.4, 0, -7), (.4, 15, -6.2), W_OAK, rot=('x', -22.5, (0, 15, -6.6))); p.box((-2, 8, 1.4), (2, 10.4, 2.6), flat(ribbon))


prop('wreath_a', 1.)(lambda p: _wreath(p, (PLUM, 'd4d5e0 ffffff', PLUM), PLUM))
prop('wreath_b', 1.)(lambda p: _wreath(p, (ROSE, 'dc9414 fbc824 ffe75a', RED), '0d0b10 221820 352731'))
prop('wreath_c', 1.)(lambda p: _wreath(p, ('b4b6cc fbfaf6 ffffff',), GOLD))


STN = 'a8a498 c4c0b4 dcd8cc eeeae0 fbf8f0'


@prop('angel', 1.35)
def angel(p):
    """Marble angel, wings half open, eyes lowered, a flower falling from one hand. 34 wide, 44 high."""
    m = cloth(STN, freq=4, depth=.2, base=.62); s_ = flat(STN, base=.66, mottle=.14); mo = dots(s_, '6a7058 8a9074', .06, .6, 2)
    p.box((-6, 0, -5), (6, 2, 5), mo); p.box((-5, 2, -3.6), (5, 11, 3.6), m); p.box((-5.6, 2, -4), (5.6, 5, 4), m); p.box((-4.2, 11, -3), (4.2, 20, 3), m); p.box((-3.6, 20, -2.6), (3.6, 28, 2.4), m); p.box((-4.2, 24.4, -2.4), (4.2, 28.6, 2.2), m); p.box((-3.9, 18.6, -3), (3.9, 19.8, 3.1), s_)
    p.box((-1.2, 28.6, -1.2), (1.2, 30, 1), s_)
    def face(d, w, h): d.line((w // 2 - 3, 4, w // 2 - 2, 4), fill=hx('8a867c')); d.line((w // 2 + 1, 4, w // 2 + 2, 4), fill=hx('8a867c')); d.line((w // 2 - 1, 7, w // 2, 7), fill=hx('9a968c')); d.point((w // 2, 5), hx('b8b4a8'))
    with p.at(0, 30, 0, 'x', 22.5): p.box((-2.1, 0, -2), (2.1, 5, 2.2), s_, art={'south': face}); p.box((-2.5, 3, -2.6), (2.5, 5.8, 1.6), cloth('a8a498 c4c0b4 dcd8cc', freq=2)); p.box((-2.5, -1.6, -2.8), (2.5, 3, -1), cloth('a8a498 c4c0b4 dcd8cc', freq=2))
    p.box((-6, 20, -1.4), (-3.8, 28, 1.4), m); p.box((-6.2, 19, -1), (-4, 21, 5), m, rot=('x', 22.5, (-5, 20, 0))); p.box((3.8, 20, -1.4), (6, 28, 1.4), m); p.box((4, 15, -.8), (6, 21, 1.4), m, rot=('x', -22.5, (5, 20.6, 0))); p.box((4.4, 13.6, 1.6), (5.8, 15.6, 3.2), s_)
    p.box((4.9, 10.4, 2.6), (5.3, 14, 3), flat('6a7058 8a9074')); p.box((4.3, 9.4, 2.2), (5.9, 10.8, 3.6), s_)
    def wing(d, w, h):
        px = d._image.load()
        for y in range(h):
            for x in range(w):
                u = x / w; top = .16 + .5 * u * u - .1 * math.sin(u * 3); L = 1 - .62 * u ** 1.4 - .05 * (x % 6 < 1)
                if y / h < top or y / h > L: px[x, y] = (0, 0, 0, 0); continue
                k = (x % 6) / 6; row = int((y / h) * 7); v = 214 + int(30 * k) - 34 * (x % 6 == 0) - 22 * ((y % 9 == 0) and y / h < .55) - 10 * (row % 2); px[x, y] = (v, v - 4, v - 14, 255)
    for s in (-1, 1):
        with p.at(s * 2, 0, -2.8, 'y', s * 22.5): p.plane('z', -.3, (0, 8), (s * 17, 43), (lambda d, w, h: wing(d, w, h)) if s > 0 else (lambda d, w, h: (wing(d, w, h), d._image.paste(d._image.transpose(A.Image.Transpose.FLIP_LEFT_RIGHT)))), d=2); p.box((0, 30, -1), (s * 4, 38, .4), s_); p.box((s * 2, 34, -1), (s * 9, 40, .4), s_)


def _iron_cross(kind):
    def art(d, w, h):
        c = w // 2; k, l = hx('14161c'), hx('4a505c'); a = int(h * .3)
        d.rectangle((c - 1, 2, c + 1, h - 1), fill=k); d.rectangle((3, a - 1, w - 4, a + 1), fill=k); d.line((c, 2, c, h - 1), fill=l); d.line((3, a, w - 4, a), fill=l)
        for x, y in ((c, 2), (2, a), (w - 3, a)): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=k)
        if kind == 'a': [d.arc((c + sx * 7 - 6, a + sy * 7 - 6, c + sx * 7 + 6, a + sy * 7 + 6), 0, 360, fill=k) for sx in (-1, 1) for sy in (-1, 1)]; [d.arc((c - 7 + 7 * (sx > 0), h - 20, c + 7 * (sx > 0), h - 8), 0, 360, fill=k) for sx in (-1, 1)]
        if kind == 'b': [d.line((c, a, c + sx * 10, a + sy * 10), fill=k) for sx in (-1, 1) for sy in (-1, 1)]; d.ellipse((c - 7, a - 7, c + 7, a + 7), outline=k); d.rectangle((c - 7, h - 22, c + 7, h - 14), fill=hx('d4d5e0'), outline=k)
        if kind == 'c': [d.arc((c + sx * 5 - 5, h * .62 - 5, c + sx * 5 + 5, h * .62 + 5), 0, 360, fill=hx('4b2113')) for sx in (-1, 1)]; [d.point((x, y), hx('74361a')) for x in range(w) for y in range(h) if d._image.getpixel((x, y))[3] and hs(x // 2, y // 2, 3) > .55]
    return art


for _k in 'abc': prop('cross_' + _k, 1.)(lambda p, k=_k: (p.plane('z', .35, (-11, 0), (11, 32), _iron_cross(k)), p.plane('z', -.35, (-11, 0), (11, 32), _iron_cross(k)), p.box((-3, 0, -1.6), (3, 1.4, 1.6), flat('5a5a60 7c7a80 9a98a0'))))


@prop('bullets', 1.)
def bullets(p):
    """Bullet marks for the wall, flat, 44 x 30."""
    def art(d, w, h):
        for i in range(38):
            q = [hs(i, k, 7) for k in range(4)]; x, y = int(w * (.5 + (q[0] - .5) * (.5 + q[3] * .5))), int(h * (.45 + (q[1] - .5) * .9)); r = 1 + int(q[2] * 2.4); d.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), fill=hx('8a7864', 235)); d.ellipse((x - r, y - r, x + r, y + r), fill=hx('5a4a3c')); d.ellipse((x - r + 1, y - r + 1, x + r - 1, y + r - 1), fill=hx('1c1612'))
            (i % 3 == 0) and d.line((x, y, x + int((q[2] - .5) * 16), y + int(3 + q[3] * 8)), fill=hx('6a5a4a', 200))
    p.plane('z', 0, (-22, 0), (22, 30), art, back=False)


@prop('pickaxe', 1.)
def pickaxe(p):
    """Spade and pick leaning together. 30 high."""
    p.box((-4.5, 0, -.5), (-3.5, 24, .5), W_OAK); p.box((-6.4, 0, -.4), (-1.6, 7, .4), M_IRON); p.box((3.4, 0, -.6), (4.6, 26, .6), W_OAK, rot=('z', 22.5, (4, 0, 0))); p.box((-12, 23, -.6), (0, 24.6, .6), M_IRON, rot=('z', 22.5, (-6, 24, 0)))


# ------------------------------------------------------------------ a few more
@prop('ledger', .5)
def ledger(p):
    """Open account book, pen, coins."""
    for s in (-1, 1): p.box((s * .1, 0, -6), (s * 9, 1.4, 6), A.pages()); p.box((s * .1, 1.4, -6), (s * 8.8, 1.5, 6), flat('ead6a2 f6ead0 fffaf0', base=.7), faces='up', art={'up': lambda d, w, h: ([d.line((2, y, w - 5, y), fill=hx('4a3a2a', 170)) for y in range(3, h - 2, 3)], d.line((w - 7, 1, w - 7, h - 2), fill=hx('b9252f', 170)))})
    p.box((-9.6, 0, -6.6), (9.6, .4, 6.6), leather(LRED)); p.box((2, 1.6, -4), (2.5, 2.1, 7), flat(LINEN), rot=('y', 22.5)); [p.rod('y', (12, -2 + i * 2.4), 0, .5 * (4 - i), 1, M_GOLD, 4) for i in range(3)]


@prop('shaving', .5)
def shaving(p):
    """Barber's things: bowl of lather, brush, razor, three bottles. 24 wide."""
    p.lathe(-8, 1, [(0, 1, 2), (1, 3.6, 3.4)], china('cbd8ea f7fbfd ffffff', BLUEP, lambda c: (c.j == 1) * 1.)); p.ball(-8, 4, 1, 2.6, flat('ebebef ffffff', mottle=.3), 3); p.rod('y', (-3, 0), 0, 3, .9, W_EBONY); p.rod('y', (-3, 0), 3, 5.6, 1.3, flat('a88a58 e6d0a0'))
    p.box((-5, 0, 4.4), (1, .6, 5.6), W_EBONY); p.box((0, 0, 4), (6, .4, 5.8), M_STEEL, rot=('y', 22.5))
    for x, c, h in ((3.6, '2a7ae0 8ad0ff', 9), (7.2, 'c48a1c ffdc48', 11), (10.8, '3f7a62 b4dcbc', 8)): p.cube(x, 0, -1, 2.8, h * .7, 2.8, liquid(c, 235)); p.cube(x, h * .7, -1, 1.2, h * .3, 1.2, M_SILVER)


@prop('fezzes', .6)
def fezzes(p):
    """A pile of red fezzes."""
    for x, y, z in ((-5, 0, 0), (5, 0, 0), (0, 0, 5), (0, 6.4, 1.6)): p.lathe(x, z, [(y, y + 3.4, 4), (y + 3.4, y + 6.4, 3.4)], flat(VELVET, base=.62)); p.cube(x, y + 6.4, z, .8, .5, .8, W_EBONY); p.box((x, y + 6.5, z - .2), (x + 3.4, y + 6.9, z + .2), W_EBONY); p.box((x + 3, y + 3, z - .4), (x + 3.8, y + 6.9, z + .4), W_EBONY)


@prop('cobweb', 1.)
def cobweb(p):
    """Cobweb across an upper corner (corner at the top west). 14 x 14."""
    def art(d, w, h):
        g = hx('e8e8ec', 150)
        for a in (4, 24, 45, 66, 86): d.line((0, 0, w * 1.2 * math.cos(math.radians(a)), h * 1.2 * math.sin(math.radians(a))), fill=g)
        for r in (6, 11, 17, 23): d.line([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (4, 24, 45, 66, 86)], fill=g)
    p.plane('z', 0, (-7, 0), (7, 14), art)


@prop('birdstand', 1.)
def birdstand(p):
    """Perch with a blue-and-yellow macaw and a price tag. 20 wide, 32 high."""
    W = W_WALNUT; p.lathe(0, 0, [(0, 1, 5), (1, 2, 3.4), (2, 17, .8), (17, 18, 1.4)], W); p.rod('x', (18.6, 0), -9, 9, .6, W); b, y = flat(BLUEP, base=.5), flat(YELP, base=.6)
    p.box((-2, 19, -1.8), (2, 25, 1.8), y); p.box((-2.3, 19.4, -2), (2.3, 26, .4), b); p.box((-1.7, 25, -1.4), (1.7, 28.6, 2), b); p.box((-1.4, 25.4, 1.4), (1.4, 27.6, 2.3), flat(LINEN)); p.box((-.7, 25.4, 2), (.7, 27.2, 3.6), W_EBONY); p.box((-1.1, 9, -1.8), (1.1, 19.4, -.8), b); p.box((-.6, 7, -1.7), (.6, 10, -.9), y); p.cube(0, 28.6, .4, 2, .7, 2, flat('3f7a62 55a852'))
    for s in (-1, 1): p.rod('y', (s * 8.4, 0), 18.8, 21, 1.4, M_BRASS)
    p.box((4, 12, .6), (8, 16, .9), flat(CREAM), rot=('z', 22.5)); p.box((5.8, 15, .5), (6, 18, .7), flat(ROPE))


# ------------------------------------------------------------------ painted trade signs on iron brackets
_K = {'k': '14161f', 'w': 'fbf5e4', 'r': 'b9252f', 'y': 'f0c95c', 'b': '2478d2', 'n': '7a4a22', 'g': '55a852', 'p': 'd85a80', 's': '8a94a4', 'o': 'd8742a', 'l': 'c8dcf0'}
_ICON = {
    'shoe': ('..............', '...rrr........', '...rrrr.......', '...yrrr.......', '...rrrr.......', '...yrrrrr.....', '...rrrrrrrrr..', '...rrrrrrrrrr.', '...kkkkkkkkkk.', '...kk....kkk..'),
    'lamp': ('......k.......', '......k.......', '.....yyy......', '....yoyoy.....', '...yryoyry....', '..yoyryoyoy...', '..yryoyryry...', '...yoyryoy....', '....yyyyy.....', '......y.......'),
    'scissors': ('..s.......s...', '...s.....s....', '....s...s.....', '.....s.s......', '......s.......', '.....s.s......', '...rrs.srr....', '..r..r.r..r...', '..r..r.r..r...', '...rr...rr....'),
    'key': ('..............', '...yyyy.......', '..yy..yy......', '..y....y......', '..yy..yy......', '...yyyyyyyyyy.', '.....y..y.y.y.', '........y.y...', '..............', '..............'),
    'cup': ('....w..w......', '...w..w.......', '....w..w......', '..............', '..wwwwwwww....', '..wnnnnnnwww..', '..wwwwwwww.w..', '..wwwwwwwww...', '...wwwwww.....', '.bbbbbbbbbb...'),
    'ring': ('.....bb.......', '....bllb......', '.....bb.......', '....yyyy......', '...yy..yy.....', '..yy....yy....', '..y......y....', '..yy....yy....', '...yy..yy.....', '....yyyy......'),
    'eye': ('..............', '..............', '....wwwwww....', '..wwwbbbwww...', '.wwwbbkbbwww..', '.wwwbbkbbwww..', '..wwwbbbwww...', '....wwwwww....', '...y..y..y....', '..y...y...y...'),
    'candy': ('..............', '..p........p..', '..pp.rrrr.pp..', '..pprwwrrppp..', '....rrwwrr....', '....rrrwwr....', '..ppwwrrrwpp..', '..pp.wrrr.pp..', '..p........p..', '..............'),
    'camera': ('......ss......', '.....ssss.....', '..nnnnnnnnnn..', '..nnnkkkknnn..', '..nnkkllkknn..', '..nnkklllknn..', '..nnkkkkkknn..', '..nnnkkkknnn..', '..nnnnnnnnnn..', '....n....n....'),
    'tooth': ('..............', '...www.www....', '..wwwwwwwww...', '..wwwwwwwww...', '..wwwwwwwww...', '...wwwwwww....', '...www.www....', '...ww...ww....', '....w...w.....', '..............'),
    'moon': ('.....www..y...', '...www........', '..www......y..', '..ww..........', '..ww....y.....', '..ww..........', '..www.......y.', '...www..ww....', '.....wwww.....', '...........y..'),
    'violin': ('......nn......', '......kk......', '......kk......', '.....okko.....', '....oookoo....', '.....okko.....', '....oookoo....', '...ooookooo...', '...oookkooo...', '....oooooo....'),
    'hammer': ('..ssssssss....', '..sssssssss...', '..ssssssss....', '.....nn.......', '.....nn.......', '.....nn.......', '.....nn.......', '.....nn.......', '.....nn.......', '.....nn.......'),
    'dummy': ('......n.......', '.....www......', '...wwwwwww....', '...wwwwwww....', '...wwwwwww....', '....wwwww.....', '....wwwww.....', '...wwwwwww....', '......n.......', '....nnnnn.....'),
    'duck': ('...yyy........', '..yykyy.......', '.ooyyyy.......', '...yyy.....y..', '...yyyyyyyyy..', '...yyyyyyyyy..', '...yyyyyyyy...', '....yyyyyy....', '..bbbbbbbbbb..', '.bb.bbb.bbb...'),
    'bird': ('....rrr.......', '...rrkrr......', '..kkrrrr......', '..k.rrrrr.....', '....yyybb.....', '....yybbb.....', '.....rbbb.....', '..nnnnnnnnnn..', '.......bb.....', '........b.....'),
}
_BACK = {'shoe': 'f1e4c8', 'lamp': '2a1c4a', 'scissors': '1d5a4a', 'key': '6a1420', 'cup': '8a2c22', 'ring': '1d2a52', 'eye': '3a1a50', 'candy': 'fbf5e4', 'camera': 'c8b080', 'tooth': 'a83238', 'moon': '1a2450', 'violin': '2c5a3c', 'hammer': 'e0b040', 'dummy': '4a2a3a', 'duck': 'a8d0e8', 'bird': '2c5a3c'}


def _sign(k):
    def art(d, w, h):
        d.rectangle((0, 0, w - 1, h - 1), fill=hx('f0c95c')); d.rectangle((1, 1, w - 2, h - 2), fill=hx(_BACK[k])); ic = _ICON[k]; q = 2; x0, y0 = (w - 14 * q) // 2, (h - 10 * q) // 2
        for j, r in enumerate(ic):
            for i, ch in enumerate(r):
                if ch in _K: d.rectangle((x0 + i * q, y0 + j * q, x0 + i * q + q - 1, y0 + j * q + q - 1), fill=hx(_K[ch]))
    def make(p):
        p.box((-10, 20, -.5), (10, 21, .5), M_IRON); p.box((-10.4, 14, -.6), (-9.6, 23, .6), M_IRON); p.ring('z', (-6.4, 17.6), 2.6, .5, -.2, .2, M_IRON, 8); p.ball(10.4, 20.5, 0, .9, M_GOLD, 2)
        for x in (-4, 7): p.box((x - .15, 15, -.15), (x + .15, 20, .15), M_IRON)
        p.box((-7.4, 1, -.6), (10.4, 15, .6), W_WALNUT, art={'south': art, 'north': art})
    return make


for _k in _ICON: prop('sign_' + _k, 1.)(_sign(_k))


# ------------------------------------------------------------------ furniture in one piece
def _divan(a, b, c):
    def make(p):
        f = _striped(a, b, 3, 'x'); p.box((-23, 0, -7), (23, 4, 8), W_WALNUT, art={'south': lambda d, w, h: [d.arc((x, 1, x + 9, 13), 180, 360, fill=hx('d98f5a')) for x in range(0, w, 10)]}); p.box((-22.6, 4, -6.6), (22.6, 7.6, 8.4), f)
        for i, x in enumerate((-15.2, 0, 15.2)): p.box((x - 7, 7.4, -6.8), (x + 7, 16, -3), flat((c, b, c)[i], mottle=.12), rot=('x', -22.5)); p.box((x - .5, 11, -3.6), (x + .5, 12, -2.6), M_GOLD)
        for s in (-1, 1): p.rod('z', (s * 20.4, 9.6), -5, 7, 2.2, flat(c, mottle=.1), 8)
    return make


for _k, _v in {'red': ('8a1c22', 'e0a83a', '2c5a3c'), 'blue': ('1d3a6c', 'e8dcc0', 'b9252f'), 'green': ('2c5a3c', 'e0b050', '7a1c50'), 'old': ('5a5a44', '8a8468', '6a5a40')}.items(): prop('divan_' + _k, 1.)(_divan(*_v))


@prop('cushions', .9)
def cushions(p):
    """Three floor cushions."""
    for x, y, z, c, a in ((-7, 0, 0, '8a1429 b9252f dc4a3e', 0), (6, 0, 2, NAVY, 22.5), (-1, 0, -7, 'a45c0c dc9414 fbc824', 0), (-6, 3.6, -1, LGREEN, 22.5)): p.box((x - 5.4, y, z - 5.4), (x + 5.4, y + 3.4, z + 5.4), flat(c, mottle=.14), rot=('y', a), art={'up': lambda d, w, h: (d.rectangle((3, 3, w - 4, h - 4), outline=hx('f0c95c')), d.rectangle((w // 2 - 2, h // 2 - 2, w // 2 + 1, h // 2 + 1), fill=hx('f0c95c')))})


def _tabouret(fr, inlay, top):
    """Eight-sided coffee table with arched sides and an inlaid star on top, 17 wide, 11 high."""
    def star(d, w, h):
        c = w / 2 - .5
        def f(x, y):
            u, v = abs(x - c), abs(y - c); r = math.hypot(u, v); a, b = (u + v) / 1.414, abs(u - v) / 1.414; s = min(max(u, v), max(a, b))
            return top[0] if s < 3 else inlay if s < 4 else top[1] if s < 8 else inlay if s < 9 else (inlay if (int(x) + int(y)) % 5 == 0 and r < c - 2 else top[0]) if r < c - 1 else top[1]
        _pts(d, w, h, f)
    def side(d, w, h):
        for y in range(h):
            for x in range(w):
                u = abs(x - w / 2 + .5) / (w / 2)
                if y > 4 and u < .62 and (y - 4) > (u * 1.6) ** 2 * 5: d.point((x, y), hx('0c0806'))
                elif y in (1, h - 2) or (y > 3 and .62 < u < .8 and y % 3 == 0): d.point((x, y), hx(inlay))
    def make(p):
        W = wood(fr); p.rod('y', (0, 0), 0, 10, 7, W, 8, art={k: side for k in ('north', 'south', 'east', 'west')}); p.rod('y', (0, 0), 10, 10.8, 8.5, W, 8); p.box((-6.4, 10.8, -6.4), (6.4, 11, 6.4), W, faces='up', art={'up': star})
    return make


prop('tabouret', .8)(_tabouret('2a0f10 4a1c17 6e2c1d 944326 b8653a', 'f1e4c8', ('6e2c1d', '2a0f10'))); prop('tabouret_b', .8)(_tabouret('07080d 14161f 252833 3a3e4c', 'e8dcc0', ('1d3a6c', '14182c'))); prop('tabouret_c', .8)(_tabouret('4a2a14 7a4a22 a87038 d0a060', '3f8a8a', ('c8a050', '5a3418')))


@prop('string', 3.4)
def string(p):
    """A cord with paper and glass lanterns across a street, 48 wide; the ends are its highest points."""
    for x0, x1, a in ((-23.6, -9, -22.5), (9, 23.6, 22.5)): p.box((x0, 6.2, -.12), (x1, 6.44, .12), flat(ROPE), rot=('z', a, (-9 if x0 < 0 else 9, 6.3, 0)))
    p.box((-9.2, 6.2, -.12), (9.2, 6.44, .12), flat(ROPE)); ys = lambda x: 6.3 + max(0, abs(x) - 9) * .414
    for i, x in enumerate((-19, -12.6, -6.3, 0, 6.3, 12.6, 19)):
        c = (GLOW['red'][0], GLOW['amber'][1], GLOW['blue'][1], GLOW['red'][1], GLOW['green'][0], GLOW['amber'][0], GLOW['violet'][0])[i]; y = ys(x); r = (1.5, 1.1, 1.3)[i % 3]
        p.box((x - .1, y - 1, -.1), (x + .1, y, .1), flat(ROPE)); p.cube(x, y - 1.3, 0, r * 1.1, .3, r * 1.1, M_BRASS); p.box((x - r, y - 1.3 - 2 * r, -r * .7), (x + r, y - 1.3, r * .7), flat(c, bev=0, ao=0), light=15); p.box((x - r * .7, y - 1.3 - 2 * r + .02, -r), (x + r * .7, y - 1.32, r), flat(c, bev=0, ao=0), light=15); p.cube(x, y - 1.6 - 2 * r, 0, r * 1.1, .3, r * 1.1, M_BRASS)


@prop('wires', 6.)
def wires(p):
    """Three sagging wires, 48 wide, drawn on two crossed sheets."""
    def art(d, w, h):
        for x in range(w): t = abs(x - w / 2) / (w / 2); y = int((h - 2) * (1 - t * t)); d.point((x, y), hx('14161c'))
    for z in (-1.3, 0, 1.3): p.plane('z', z, (-24, 0), (24, 2.4), art, d=4)


def _vitrine(kind):
    def make(p):
        W = W_MAHOG; p.box((-8, 0, -6), (8, 6, 6), W, art={'south': carved(kind='flower')}); p.box((-8, 36, -6), (8, 38, 6.4), W); p.box((-5, 38, -4), (5, 40, 4), W); p.box((-7.6, 6, -6), (7.6, 36, -5.4), flat(VELVET, base=.45))
        for s in (-1, 1):
            for z in (-5.4, 5.4): p.box((s * 7.2, 6, z - .6), (s * 8, 36, z + .6), W)
        for y in (15.6, 25.6): p.box((-7.4, y, -5.4), (7.4, y + .5, 5.6), glass(GLASSW, 90, 220, 180))
        p.box((-7.2, 6, 5.6), (7.2, 36, 5.9), glass(GLASSW, 16, 90, 60), faces='south'); p.box((-.4, 6, 5.4), (.4, 36, 6.2), W); p.cube(1.4, 20, 6.4, .7, .7, .7, M_BRASS)
        for j, y in enumerate((6, 16.1, 26.1)):
            for i, x in enumerate((-4.6, 0, 4.6)):
                k = (i + j * 2) % 5; c = (RED, YELP, SKYB, '3f7a62 72b08c b4dcbc', PLUM)[(i * 2 + j) % 5]
                if kind == 'boxes': p.cube(x, y, 0, 4, 2.4, 3.4, W_MAHOG); p.box((x - 2, y + 2.4, -1.8), (x + 2, y + 5.4, -1.4), flat(c, gloss=.3)); p.box((x - 1.4, y + 2.4, -1), (x + 1.4, y + 2.9, 1), M_GOLD); (k == 1) and (p.cube(x, y + 2.9, .4, .8, 2.6, .8, flat(ROSE)), p.cube(x, y + 3.6, .4, 2.4, .5, 2.4, flat(PINK)))
                elif kind == 'powder': p.rod('y', (x, 0), y, y + 2.4, 1.9, dots(flat(c, gloss=.5), GOLD, .12), 4); p.rod('y', (x, 0), y + 2.4, y + 2.8, 2.1, M_GOLD, 4); p.cube(x, y + 2.8, 0, 1.2, 2.4 + k * .4, .8, SKIN if k % 2 else M_GOLD); (k % 2) and p.cube(x, y + 3, 0, 2.2, 1.4, 1.8, flat(ROSE))
                elif kind == 'clocks': p.cube(x, y, 0, 3.6, 5.4, 2.4, (W_EBONY, M_GOLD, W_WALNUT)[k % 3]); p.plane('z', 1.3, (x - 1.5, y + 1.8), (x + 1.5, y + 4.8), dial('e0dcd0 fbf5e4 ffffff', '14161f', HOUR, MINUTE), back=False, d=4); p.cube(x, y + 5.4, 0, 1.4, 1.6, 1.2, M_GOLD)
                else: p.cube(x, y, 0, 2.6, 4 + k, 2.6, liquid(c, 235)); p.cube(x, y + 4 + k, 0, 1, 1.4, 1, M_GOLD)
    return make


for _k in ('boxes', 'powder', 'clocks', 'scent'): prop('vitrine_' + _k, 1.)(_vitrine(_k))


def _vase(cols, v):
    def make(p):
        p.lathe(0, 0, [(0, 1, 2.4), (1, 5, 3.4), (5, 8, 2.4), (8, 9, 2.8)], china('cbd8ea f7fbfd ffffff', v, lambda c: ((c.i + c.j) % 5 == 0) * .8 + (c.j == 1)))
        for i in range(9):
            a = i * 2.4; r = 1.2 + (i % 3) * 1.9; x, z = r * math.cos(a), r * math.sin(a); y = 15 - (i % 3) * 1.8; p.box((x * .5 - .2, 8.6, z * .5 - .2), (x * .5 + .2, y + .4, z * .5 + .2), flat(LEAF)); p.cube(x, y, z, 2.6, 2.2, 2.6, flat(cols[i % len(cols)], base=.62, mottle=.3, scale=1)); p.cube(x, y + 2.2, z, 1.4, .5, 1.4, flat(cols[i % len(cols)], base=.75))
            (i % 3 == 0) and p.box((x - 1.8, y - 2.4, z - .3), (x + 1.8, y - 1, z + .3), flat(LEAF), rot=('z', 22.5))
    return make


prop('vase_red', .7)(_vase((RED, ROSE), '1d3a8c 5487d8')); prop('vase_white', .7)(_vase(('d4d5e0 fbfaf6 ffffff', 'e0cbaa fbf5e4 ffffff'), '3f7a62 72b08c')); prop('vase_mixed', .7)(_vase((YELP, PLUM, ROSE), 'c54a6c f8b5b4')); prop('vase_dry', .7)(_vase(('4d2c14 7c4d22 ab7634', '6f4a24 9c6f39'), '5a4a3a 8a7a6a'))


@prop('commode', 1.)
def commode(p):
    """Chest of drawers with a gilt mirror. 28 wide, 38 high, back at the north."""
    W = W_MAHOG; p.box((-13, 1.4, -5), (13, 13, 5), W); p.box((-14, 13, -5.4), (14, 14.4, 6), flat('8d8fae c4c6da ebebef ffffff', mottle=.35))
    for y in (2.4, 6, 9.6):
        for x in (-6.4, 6.4): p.box((x - 6, y, 5), (x + 6, y + 3, 5.5), W, art={'south': carved()}); [p.cube(x + s * 3, y + 1.1, 5.8, .9, .9, .7, M_BRASS) for s in (-1, 1)]
    for s in (-1, 1): p.box((s * 11, 0, -4), (s * 13, 1.6, 5), W)
    p.box((-9, 16, -5), (9, 34, -4.4), flat('5e7a94 8cb0c8 b8d8e8 e0f2fa', mottle=.3, scale=8, gloss=.8)); [p.box((s * 8.6, 14.4, -5), (s * 10, 35, -3.6), M_GOLD) for s in (-1, 1)]; p.box((-10, 34, -5), (10, 35.6, -3.6), M_GOLD); p.box((-3, 35.6, -5), (3, 37.4, -3.8), M_GOLD); p.box((-10, 14.4, -5), (10, 16, -3.6), M_GOLD)
    p.box((-8, 14.4, -1), (3, 14.6, 4), flat(LINEN), art={'up': lambda d, w, h: [d.point((x, y), hx('b4b6cc')) for x in range(w) for y in (1, h - 2) if x % 2]})


def _bolts(cs):
    def make(p):
        for j in range(4):
            for i in range(3 - (j == 3)):
                c = cs[(i * 2 + j) % len(cs)]; x = -5.4 + i * 5.4 + (j == 3) * 2.7; m = Mat([R(c), R('d8c8a0 f1e4c8')], lambda q: (.5 + .16 * ((q.i + q.j) % 2 - .5) + .1 * (h3(q.i // 3, 1, q.s) - .5), np.zeros(q.i.shape, int)))
                p.box((x - 2.5, j * 3.6, -13), (x + 2.5, j * 3.6 + 3.4, 13), m); p.box((x - 1.4, j * 3.6 + 1, 13), (x + 1.4, j * 3.6 + 2.4, 13.6), flat('d8c8a0 f1e4c8'))
    return make


prop('bolts_a', .9)(_bolts((VELVET, NAVY, YELP, ROSE, LGREEN))); prop('bolts_b', .9)(_bolts((PLUM, SKYB, 'a63f0c d8681a f39a34', LINEN, '1f3b36 2f5f54 4a8a78 75b39c'))); prop('bolts_old', .9)(_bolts(('3a4034 5a604c 7c8068', '4a4438 6e6450 8a8068', '4a3a3a 6a5450 806a60')))


def _drape(cs, trim):
    def make(p):
        for i, c in enumerate(cs):
            x = -13 + i * 26 / len(cs); w = 26 / len(cs); L = (30, 24, 33, 27, 31)[i % 5]; m = cloth(c, freq=3.2, depth=.3); p.box((x, 38 - L, 1 + (i % 2)), (x + w - .4, 38, 2 + (i % 2)), m); p.box((x, 37, -3), (x + w - .4, 38.6, 2.4 + (i % 2)), m); p.box((x, 38 - L, .9 + (i % 2)), (x + w - .4, 39.4 - L, 2.1 + (i % 2)), flat(trim))
        p.rod('x', (37, -.6), -15, 15, .8, W_WALNUT)
    return make


prop('drape_a', 1.)(_drape((VELVET, YELP, NAVY, ROSE), GOLD)); prop('drape_b', 1.)(_drape((LGREEN, 'a63f0c d8681a f39a34', PLUM, SKYB), GOLD)); prop('drape_old', 1.)(_drape(('3a4034 5a604c 7c8068', '4a3a3a 6a5450 806a60', '4a4438 6e6450 8a8068'), '5a4a3a 8a7a6a')); prop('drape_white', 1.)(_drape((LINEN, LINEN, LINEN), 'b4b6cc fbfaf6'))


@prop('toolboard', 1.)
def toolboard(p):
    """Board with saw, hammers, pincers, keys, hinges. 38 wide, 22 high, back at the north."""
    p.box((-19, 0, -1), (19, 22, 0), W_PINE); p.box((-17, 13, 0), (-5, 17, .4), M_STEEL); p.box((-19 + .6, 12.4, -.2), (-14.6, 18, .8), W_WALNUT); [p.box((-17 + i * 1.2 + 2, 12.4, 0), (-16.4 + i * 1.2 + 2, 13, .4), M_STEEL) for i in range(8)]
    for x, h in ((-1, 11), (3.4, 9)): p.box((x - .5, 6, 0), (x + .5, 6 + h, 1), W_OAK); p.box((x - 2.4, 5 + h, -.1), (x + 2.4, 7.4 + h, 1.6), M_IRON)
    for s in (-1, 1): p.box((8 + s * .4, 5, 0), (8 + s * 1.6, 17, .8), M_IRON, rot=('z', s * 22.5, (8, 13, 0)))
    for i in range(6): p.ring('z', (13 + (i % 2) * 3.6, 18 - (i // 2) * 6), 1.3, .4, 0, .5, M_BRASS, 8); p.box((12.7 + (i % 2) * 3.6, 13.4 - (i // 2) * 6 + .6, 0), (13.3 + (i % 2) * 3.6, 17 - (i // 2) * 6, .5), M_BRASS)
    for i in range(4): p.box((-17 + i * 3.6, 3, 0), (-14.4 + i * 3.6, 9, .5), M_IRON); p.rod('y', (-15.7 + i * 3.6, .5), 3, 9, .4, M_STEEL)


@prop('brazier', .7)
def brazier(p):
    """Copper brazier with embers and a coffee pot. 18 wide."""
    p.lathe(0, 0, [(0, 1.4, 5), (1.4, 5, 2.4), (5, 6.4, 6), (6.4, 9, 8)], M_COPPER); p.rod('y', (0, 0), 8.6, 9.6, 6.6, flat('3a0a04 a82008 f07018 ffd24a', mottle=.8, scale=1, bev=0), 8, light=12); p.lathe(2, -1, [(9.6, 12.4, 2), (12.4, 14, 1.4), (14, 15, 1.9)], M_BRASS); p.box((-7, 13, -1.6), (.8, 13.6, -.8), M_BRASS)


@prop('bathset', .6)
def bathset(p):
    """Copper bowl, soap, sponge, wooden clogs, folded towels. 28 wide."""
    p.lathe(-8, 0, [(0, 1, 2.6), (1, 4, 4.4)], M_COPPER); p.rod('y', (-8, 0), 3.4, 3.8, 3.6, flat('8cc3e6 d9f2fb ffffff', gloss=.8), 8); p.box((-1.4, 0, 2), (1.6, 1.4, 4), flat('8a9a4a b8c870 e0e8a8')); p.cube(0, 0, -2.6, 3.4, 2.2, 2.6, flat('a88a38 dcb858 f0d888', mottle=.7, scale=.5))
    for s in (-1, 1): p.box((6 + s * 1.7 - 1.3, 1.2, -3.4), (6 + s * 1.7 + 1.3, 2, 4), W_OAK); p.box((6 + s * 1.7 - 1.3, 0, -2.4), (6 + s * 1.7 + 1.3, 1.2, -1.4), W_OAK); p.box((6 + s * 1.7 - 1.3, 0, 2), (6 + s * 1.7 + 1.3, 1.2, 3), W_OAK); p.box((6 + s * 1.7 - 1.4, 2, 1), (6 + s * 1.7 + 1.4, 3, 2.4), leather(LRED))
    for i, c in enumerate((LINEN, 'c54a6c f8b5b4 ffe0d8', SKYB)): p.box((11, i * 1.5, -4), (17, i * 1.5 + 1.3, 4), cloth(c))


@prop('barber_chair', 1.)
def barber_chair(p):
    """Barber's chair of 1912, red leather and white enamel. 14 wide, 27 high, faces south."""
    e = flat('8d8fae c4c6da ebebef ffffff', gloss=.5); p.lathe(0, 0, [(0, 1, 5.6), (1, 2, 4), (2, 6, 1.6)], e); r = leather(LRED, 'eb9a84'); p.box((-5, 6, -5), (5, 9, 5), r); p.box((-5, 9, -6), (5, 21, -3.6), r, rot=('x', 0)); p.box((-3, 21.6, -6), (3, 25, -3.8), r); p.box((-.8, 20, -5.4), (.8, 22, -4.4), M_SILVER)
    for s in (-1, 1): p.box((s * 5, 7, -5), (s * 6.4, 13, 4), e); p.box((s * 4.8, 13, -5), (s * 6.8, 14.2, 4.6), r)
    p.box((-4, 3, 7), (4, 4, 9.6), M_SILVER); p.box((-4, 1.8, 6), (-3.2, 7, 7), M_SILVER); p.box((3.2, 1.8, 6), (4, 7, 7), M_SILVER)


@prop('barber_pole', 1.)
def barber_pole(p):
    """Striped pole with brass caps on a wall bracket, back at the north."""
    p.rod('y', (0, 0), 3, 21, 2.2, Mat([R(CREAM), R(RED), R(BLUEP)], lambda c: (.65, np.array([0, 1, 0, 2])[((c.j + c.i * 2) // 5) % 4]), gloss=.4), 8); p.lathe(0, 0, [(1, 3, 2.8)], M_BRASS); p.lathe(0, 0, [(21, 23, 2.8), (23, 24, 1.6)], M_BRASS); p.ball(0, 25.4, 0, 1.5, M_BRASS, 3); [p.box((-.5, y, -4), (.5, y + 1, 0), M_BRASS) for y in (1.6, 21.4)]


@prop('wine', .6)
def wine(p):
    """Straw-covered flask, glass, bread, cheese, salami. 26 wide."""
    p.lathe(-8, 0, [(0, 1, 3), (1, 5, 3.8)], A.wicker('4d2c14 7c4d22 ab7634 d09d50 ebc77c')); p.lathe(-8, 0, [(5, 7, 3.2), (7, 9, 2), (9, 14, 1)], flat('0a1e10 1c4428 3a7a4a 8ac89a', gloss=.8)); p.lathe(-2, 3, [(0, .4, 1.6), (.4, 3, .3), (3, 6, 1.6)], glass(GLASSW, 80, 220, 160)); p.rod('y', (-2, 3), 3.2, 5, 1.3, flat('3a0610 7a1020 b02838'), 4)
    p.box((2, 0, -4), (13, .8, 4), W_OAK); p.box((3, .8, -3), (9.6, 3.4, 0), flat(BREAD, mottle=.3)); p.rod('z', (11, 2.6), -2, 2, 1.8, flat('6a1420 9a2c30 c06058', mottle=.5, scale=.7), 8); p.box((3.4, .8, 1), (7, 3, 3.6), flat('dc9414 fbd860 fff0b0')); p.box((7.6, .8, 2.6), (12.6, 1.1, 3.4), M_STEEL)


@prop('pumps', .5)
def pumps(p):
    """Dancing shoes, one on its side."""
    k = leather('0d0b10 1d1a22 312c36 4a434e 6d6470'); p.box((-5, 0, -5), (-1.6, 1, 5), W_EBONY); p.box((-5, 1, -5), (-1.6, 3, -1.4), k); p.box((-5, 1, -.4), (-1.6, 2.6, 5), k); p.box((-4, 2.6, .4), (-2.6, 3.2, 1.4), flat(LINEN)); p.box((1, 0, -4), (3, 3.4, 6), k, rot=('y', 22.5)); p.box((3, 0, -4), (4, 3.4, 6), W_EBONY, rot=('y', 22.5, (2, 0, 1)))


@prop('scarves', 1.)
def scarves(p):
    """Rail with silk scarves. 34 wide, 24 high, hangs from its top."""
    p.rod('x', (23, 0), -17, 17, .5, M_BRASS)
    for i, c in enumerate((VELVET, YELP, SKYB, ROSE, LGREEN, PLUM, 'a63f0c d8681a f39a34')): x = -15 + i * 5; L = (18, 14, 20, 15, 19, 13, 17)[i]; p.box((x - 2, 23.6 - L, -.5), (x + 2, 23.6, .1), cloth(c, freq=2, depth=.3)); p.box((x - 2, 23.6 - L * .7, -1.1), (x + 2, 23.6, -.6), cloth(c, freq=2)); p.box((x - 2, 23 - L, -.5), (x + 2, 23.8 - L, .1), flat(GOLD))


@prop('doll_bench', .8)
def doll_bench(p):
    """Toymaker's work: an opened ballerina, wheels, springs, tools. 28 wide, 16 deep."""
    g = M_BRASS; p.box((-14, 0, -8), (6, .5, 7), flat(LGREEN))
    for x, z, r in ((-10, -4, 2.8), (-5.4, -5.6, 1.8), (-11, 3, 1.4), (10, 3, 2.4)): p.rod('y', (x, z), .5, 1.1, r, g, 8); [p.cube(x + r * math.cos(a), .5, z + r * math.sin(a), .8, .6, .8, g) for a in np.arange(0, 6.2, math.pi / 4)]; p.cube(x, 1.1, z, .7, .8, .7, M_STEEL)
    p.box((-6, .5, -1), (0, 3, 3.4), flat(ROSE)); p.box((0, .5, .2), (3, 3, 2.6), SKIN); p.box((3, .4, .1), (4, 3.2, 2.7), flat('2a0f10 6e2c1d')); p.box((-13, .5, .6), (-6, 1.6, 1.4), SKIN); p.box((-13, .5, 2), (-6, 1.6, 2.8), SKIN); p.box((-5, 3, .4), (-3, 3.4, 2), flat('120c10 221820')); p.box((-4.6, 2.8, .8), (-3.4, 4, 1.6), g)
    p.box((6, 0, -6), (13, .6, -5), M_STEEL, rot=('y', 22.5)); p.box((11, 0, -4), (14, 1.2, -2.8), W_EBONY); [p.ring('y', (3, -5), 1.6 - i * .3, .3, .5 + i * .5, .9 + i * .5, M_STEEL, 8) for i in range(4)]


@prop('crate_toys', .8)
def crate_toys(p):
    """Open crate from Genoa, straw, half unpacked toys. 22 wide."""
    for z in (-7, 6.2):
        for y in (0, 3.4, 6.8): p.box((-11, y, z), (11, y + 2.8, z + .8), W_PINE)
    for x in (-11, 10.2):
        for y in (0, 3.4, 6.8): p.box((x, y, -7), (x + .8, y + 2.8, 7), W_PINE)
    p.box((-10, 0, -6), (10, 7.6, 6), Mat('7d6440 b89a50 e0c878 f6e8b0', lambda c: .5 + .4 * (h3(c.i, c.j // 3, c.s) - .5) + .2 * (h3(c.i // 3, c.j, c.s, 2) - .5))); p.box((-7, 7, -3), (-3, 13, 0), flat(RED)); p.box((-6.6, 13, -3), (-3.4, 16, 0), SKIN); p.box((-6.8, 15.4, -3.2), (-3.2, 17.4, .2), flat(NAVY)); p.cube(3, 7.4, -1, 5, 5, 4, W_MAHOG); p.box((1, 12.4, -3), (5.4, 15, -2.4), flat(SKYB)); p.rod('z', (6, 9), 2, 3.6, 2.6, M_BRASS, 8)
    p.box((8, 0, 8), (16, .8, 15), W_PINE, rot=('y', 22.5))


@prop('teeth', .5)
def teeth(p):
    """Glass case of pulled teeth and one gold one."""
    p.box((-6, 0, -4), (6, 1, 4), W_EBONY); p.box((-5.4, 1, -3.4), (5.4, 1.3, 3.4), flat(NAVY, base=.4)); [p.cube(-4 + (i % 5) * 2, 1.3, -2 + (i // 5) * 2, .9, 1.2, .9, M_GOLD if i == 7 else flat('d8c8a0 f6ead0 ffffff')) for i in range(15)]; p.box((-6, 1, -4), (6, 4.4, 4), glass(GLASSW, 22, 130, 90))



# ------------------------------------------------------------------ full racks and the clutter of back rooms, one model each
def _rack(kind):
    """Open shelves 34 wide, 40 high, 11 deep, loaded; back at the north."""
    def make(p):
        W = {'pawn': W_WALNUT, 'ware': W_OAK, 'kitchen': W_PINE, 'cloth': W_WALNUT, 'junk': W_OAK}[kind]
        for s in (-1, 1): p.box((s * 17, 0, -5), (s * 15.6, 40, 5), W)
        for y in (2, 14, 26, 38): p.box((-15.6, y, -5), (15.6, y + 1.2, 5), W)
        p.box((-15.6, 2, -5.2), (15.6, 40, -4.8), W); r = lambda *a: hs(*a, {'pawn': 1, 'ware': 2, 'kitchen': 3, 'cloth': 4, 'junk': 5}[kind])
        def vase(x, y, c, k=1.): p.lathe(x, 0, [(y, y + 1 * k, 1.6 * k), (y + k, y + 4 * k, 2.4 * k), (y + 4 * k, y + 5.6 * k, 1.3 * k), (y + 5.6 * k, y + 6.4 * k, 1.8 * k)], china('cbd8ea f7fbfd ffffff', c, lambda q: ((q.i + q.j) % 4 == 0) * .9))
        def clock(x, y): p.box((x - 2.6, y, -2), (x + 2.6, y + 7, 2), W_MAHOG); p.plane('z', 2.1, (x - 2, y + 2), (x + 2, y + 6), dial('e0dcd0 fbf5e4 ffffff', '14161f', int(r(x, y) * 12), int(r(y, x) * 60)), back=False, d=4); p.box((x - 1.6, y + 7, -1.4), (x + 1.6, y + 8, 1.4), W_MAHOG)
        def pot(x, y, m, k=1.): p.rod('y', (x, 0), y, y + 4 * k, 2.6 * k, m, 8); p.rod('y', (x, 0), y + 4 * k, y + 4.6 * k, 2.9 * k, m, 8); p.cube(x, y + 4.6 * k, 0, 1 * k, 1 * k, 1 * k, W_EBONY)
        def jar(x, y, c, h=6): p.rod('y', (x, 0), y, y + h * .8, 1.9, liquid(c, 235), 8); p.rod('y', (x, 0), y + h * .8, y + h, 2, W_OAK, 8)
        def box_(x, y, w, h, c): p.box((x - w / 2, y, -3.4), (x + w / 2, y + h, 3.4), c)
        def books(x, y, n):
            for i in range(n): h = 5 + 3 * r(i, x, y); p.box((x + i * 1.3, y, -3), (x + i * 1.3 + 1.15, y + h, 2.4), leather((LRED, NAVY, LGREEN, LEATH, PLUM)[int(r(i, y, x) * 5)]))
        def bolt(x, y, c, n=3):
            for i in range(n): p.box((x - 3.4, y + i * 2.4, -4), (x + 3.4, y + i * 2.4 + 2.2, 4), cloth(c[i % len(c)], freq=8))
        def hat(x, y, c): p.rod('y', (x, 0), y, y + .6, 3.6, flat(c), 8); p.rod('y', (x, 0), y + .6, y + 3.6, 2.2, flat(c), 8); p.rod('y', (x, 0), y + .8, y + 1.5, 2.3, flat(VELVET), 8)
        if kind == 'pawn':
            clock(-12, 3.2); vase(-6.4, 3.2, BLUEP); books(-3, 3.2, 6); p.lathe(9, 0, [(3.2, 4, 2.4), (4, 9, .7), (9, 11, 2.6)], M_BRASS); vase(13, 3.2, ROSE, .8)
            box_(-11, 15.2, 7, 4, leather(LRED, 'f0c95c fff3a0')); hat(-4, 15.2, SAND); clock(2.4, 15.2); p.ring('z', (9, 19), 3.6, 1, -1, 1, M_BRASS, 8); vase(13.4, 15.2, 'c48a1c ffdc48')
            box_(-10, 27.2, 9, 3, W_MAHOG); box_(-10, 30.2, 7, 3, leather(LGREEN)); vase(-2, 27.2, BLUEP, 1.3); clock(5, 27.2); hat(12, 27.2, '0d0b10 312c36')
            p.box((-14, 39.2, -3), (-4, 43, 3), leather(LEATH)); vase(2, 39.2, ROSE, 1.2); box_(10, 39.2, 8, 4, W_EBONY)
        if kind == 'ware':
            pot(-11.6, 3.2, M_IRON, 1.5); pot(-3.6, 3.2, M_IRON, 1.2); pot(3.4, 3.2, M_COPPER, 1.2); p.rod('z', (11, 7), -4, 4, 3.6, flat(ROPE), 8)
            for i in range(5): p.cube(-13 + i * 2.8, 15.2, 0, 2.2, 3 + i % 2, 6, W_PINE)
            pot(4, 15.2, M_BRASS); pot(10.6, 15.2, M_COPPER, .9); p.box((-14, 27.2, -4), (-2, 28.4, 4), M_STEEL); p.box((-13, 28.4, -3), (-3, 29.6, 3), M_STEEL); p.rod('z', (4, 30.4), -4, 4, 3, flat(ROPE), 8); p.rod('z', (11, 30.6), -4, 4, 3.2, M_IRON, 8); pot(-9, 39.2, M_IRON, 1.2); pot(0, 39.2, M_BRASS, 1.2); pot(9, 39.2, M_IRON, 1.)
        if kind == 'kitchen':
            for i, c in enumerate(('6a2a10 b05a28', 'c48a1c ffdc48', '4f8427 abd052')): jar(-12 + i * 5, 3.2, c, 8)
            p.box((3, 3.2, -4), (14, 8, 4), wicker_()); [p.cube(5 + i * 2.6, 8, (i % 2) * 2 - 1, 2.4, 1.6, 2.4, flat(BREAD, mottle=.3)) for i in range(3)]
            for i in range(6): p.box((-14 + i * 1.5, 15.2, -2.4), (-13.3 + i * 1.5, 21, 3.4), china('cbd8ea f7fbfd ffffff', BLUEP, lambda q: (q.i % 4 == 0) * 1.))
            vase(-1, 15.2, BLUEP, 1.); pot(6, 15.2, M_COPPER); jar(12, 15.2, '8a1c0a e85a30'); [jar(-13 + i * 4.6, 27.2, c, 6 + i % 3) for i, c in enumerate(('6a1420 c06058', 'dc9414 fbd860', '4a1c4c a24c8a', '3f7a62 b4dcbc', 'c8b080 fbf5e4', '8a4a28 d88040'))]; pot(-10, 39.2, M_COPPER, 1.4); vase(0, 39.2, BLUEP, 1.1); p.box((6, 39.2, -3), (14, 43, 3), wicker_())
        if kind == 'cloth':
            bolt(-11, 3.2, (VELVET, NAVY, YELP), 4); bolt(-3.4, 3.2, (LGREEN, ROSE, SKYB), 4); bolt(4.2, 3.2, (PLUM, 'a63f0c d8681a f39a34', LINEN), 4); bolt(11.6, 3.2, (YELP, VELVET), 3); bolt(-11, 15.2, (ROSE, LINEN, NAVY), 4); bolt(-3.4, 15.2, ('a63f0c d8681a f39a34', LGREEN), 3); bolt(4.2, 15.2, (SKYB, VELVET, YELP), 4); bolt(11.6, 15.2, (PLUM, ROSE), 4); bolt(-11, 27.2, (LGREEN, YELP), 3); bolt(-3.4, 27.2, (NAVY, VELVET, ROSE), 4); bolt(4.2, 27.2, (LINEN, SKYB), 3); bolt(11.6, 27.2, (VELVET, LGREEN, YELP), 4)
        if kind == 'junk':
            box_(-9, 3.2, 11, 6, W_PINE); vase(1, 3.2, '5a4a3a 8a7a6a', 1.2); p.rod('z', (9, 6.6), -4, 4, 3.4, flat('5a4a3a 8a7a6a b0a088'), 8); books(-14, 15.2, 5); pot(-3, 15.2, metal('2a120c 4b2113 74361a 9d5427')); box_(6, 15.2, 9, 4, leather('3a3a2c 5a5a44 7a7a60')); jar(13, 15.2, '4a4a3a 7a7a5a'); box_(-10, 27.2, 8, 3, W_PINE); hat(0, 27.2, '5a5a4a 8a8a74'); vase(8, 27.2, '5a4a3a 8a7a6a'); p.box((-12, 39.2, -3), (2, 42, 3), cloth('5a5a4a 7a7a66 9a9a84'))
    return make


def wicker_(): return A.wicker('4d2c14 7c4d22 ab7634 d09d50 ebc77c')


for _k in ('pawn', 'ware', 'kitchen', 'cloth', 'junk'): prop('rack_' + _k, 1.)(_rack(_k))


@prop('boxes', .9)
def boxes(p):
    """Hat boxes, a crate and parcels piled up. 24 wide, 26 high."""
    p.box((-11, 0, -6), (2, 9, 6), W_PINE); p.box((-11.2, 4, -6.2), (2.2, 5, 6.2), M_IRON); p.rod('y', (7, 1), 0, 6, 5, Mat([R(ROSE), R(CREAM)], lambda c: (.6, (c.i // 3) % 2)), 8); p.rod('y', (7, 1), 6, 7.4, 5.3, flat(PLUM), 8); p.box((-9, 9, -5), (0, 15, 4), flat('8a6a3c b5935a d6b97e')); p.box((-9.1, 9, -.6), (.1, 15.1, .2), flat(VELVET)); p.box((-4.9, 9, -5.1), (-4.1, 15.1, 4.1), flat(VELVET)); p.rod('y', (6.6, 0), 7.4, 12, 3.8, flat(SKYB), 8); p.rod('y', (6.6, 0), 12, 13.2, 4.1, flat(NAVY), 8); p.box((-7.6, 15, -3), (-2, 18.4, 3), leather(LGREEN)); p.box((3.8, 13.2, -2), (8.6, 15, 2), flat(PAPER))


@prop('broom', 1.)
def broom(p):
    """Broom and pail against the wall, back at the north."""
    p.box((-5.4, 6, -3), (-4.6, 32, -2.2), W_PINE, rot=('z', 0)); p.box((-8, 0, -4.4), (-2, 7, -1.4), Mat('6a4a1c a88038 d8b860 f0dc98', lambda c: .4 + .5 * hs_(c))); p.box((-7.4, 6.4, -4), (-2.6, 7.6, -1.6), flat(RED)); p.lathe(5, 1, [(0, 1, 3.4), (1, 7, 4)], M_STEEL); p.rod('y', (5, 1), 5.8, 6.2, 3.4, flat('4a6a7a 7aa0b0 b0d0dc', gloss=.6), 8); p.ring('y', (5, 1), 4.2, .5, 6.6, 7.4, M_STEEL, 8); p.box((1, 6, -1.6), (8, 8, 3.4), cloth('8a8a94 b0b0ba d8d8e0'))


def hs_(c): return h3(c.i, 1, 3)


@prop('herbs', 1.)
def herbs(p):
    """Garlic, chillies, onions and dry herbs on a pole. 34 wide, 20 high, hangs from its top."""
    p.rod('x', (19, 0), -17, 17, .5, W_OAK)
    for i, x in enumerate((-14, -8.6, -3, 2.6, 8, 13.6)):
        k = i % 4; L = (13, 10, 15, 11)[k]; p.box((x - .15, 19 - L, -.15), (x + .15, 19, .15), flat(ROPE))
        if k == 0: [p.ball(x + (-1) ** j * .9, 17 - j * 2.2, 0, 1.3, flat('d8ccb4 f4ecdc ffffff'), 2) for j in range(6)]
        if k == 1: p.box((x - 2, 19 - L, -2), (x + 2, 16, 2), Mat([R(LEAF), R('5a5a2c 8a8a48 b4b070')], lambda c: (.5 + .3 * (h3(c.i, 0, 1) - .5), (h3(c.i, c.j // 5, 2) > .6).astype(int)))); p.box((x - 1, 15.6, -1), (x + 1, 17, 1), flat(ROPE))
        if k == 2: [p.box((x + (-1) ** j * .3 - .5, 16.6 - j * 1.9, -.5), (x + (-1) ** j * 1.8 + .3, 18 - j * 1.9, .5), flat('6a0a08 b01c14 e04030', gloss=.4), rot=('z', 22.5 * (-1) ** j)) for j in range(7)]
        if k == 3: [p.ball(x + (-1) ** j * 1, 16.4 - j * 2.8, 0, 1.7, flat('8a4a28 c87a40 e8a868'), 2) for j in range(4)]


@prop('washstand', 1.)
def washstand(p):
    """Iron washstand with bowl, jug, towel and a small mirror, back at the north. 14 wide, 34 high."""
    for s in (-1, 1): p.box((s * 6, 0, -4), (s * 5.2, 14, -3.2), M_IRON); p.box((s * 6, 0, 3), (s * 5.2, 12, 3.8), M_IRON); p.box((s * 6, 14, -4), (s * 5.2, 33, -3.2), M_IRON)
    p.box((-6.4, 11.4, -4), (6.4, 12.2, 4), W_PINE); c = china('cbd8ea f7fbfd ffffff', 'c54a6c e67c8e', lambda q: ((q.i * 2 + q.j) % 7 == 0) * .9); p.lathe(0, 0, [(12.2, 13, 2.4), (13, 15, 4.4)], c); p.rod('y', (0, 0), 14.6, 14.9, 3.8, flat('8cc3e6 d9f2fb'), 8); p.lathe(0, 0, [(3, 4, 2), (4, 8, 2.8), (8, 10.4, 1.6)], c); p.box((-5.4, 2.4, -3.4), (5.4, 3, 3.4), W_PINE)
    p.box((-4, 20, -4), (4, 31, -3.4), flat('5e7a94 8cb0c8 e0f2fa', mottle=.3, scale=6)); p.box((-6, 31, -4), (6, 32.4, -3), M_IRON); p.box((5.6, 4, -2), (6.8, 12.6, 2.4), cloth(LINEN))


@prop('screen', 1.)
def screen(p):
    """Folding screen, four leaves with painted cranes. 44 wide, 30 high."""
    def art(d, w, h):
        d.rectangle((0, 0, w - 1, h - 1), fill=hx('d8b878'), outline=hx('4a1c17')); d.rectangle((2, 2, w - 3, h - 3), outline=hx('8a5c1e'))
        for x, y in ((6, 34), (12, 22)): d.line((x, y, x + 3, y - 8), fill=hx('fbf5e4'), width=2); d.line((x + 3, y - 8, x + 7, y - 9), fill=hx('14161f')); d.line((x, y, x - 3, y + 2), fill=hx('14161f')); d.line((x + 1, y, x + 1, y + 7), fill=hx('5a3a22'))
        for x in range(4, w - 4, 3): d.line((x, h - 5, x + 1, h - 12 - (x * 5) % 6), fill=hx('3f7a4a'))
        d.ellipse((w - 9, 5, w - 4, 10), fill=hx('b9252f'))
    for i in range(4): x = -16.2 + i * 10.8; a = 22.5 * (-1) ** i; p.box((x - 5.4, .8, -.4), (x + 5.4, 30, .4), W_MAHOG, rot=('y', a, (x, 0, 0)), art={'south': art, 'north': art}); [p.box((x + s * 5 - .4, 0, -.5), (x + s * 5 + .4, 30.6, .5), W_MAHOG, rot=('y', a, (x, 0, 0))) for s in (-1, 1)]


@prop('laundry', .8)
def laundry(p):
    """Basket of folded washing."""
    p.rod('y', (0, 0), 0, 8, 8, wicker_(), 8); p.ring('y', (0, 0), 8.6, .9, 7.4, 8.8, wicker_(), 8)
    for x, z, y, c, a in ((-2, -1, 7.4, LINEN, 0), (2.4, 1, 7.6, SKYB, 22.5), (-1, 2, 9.4, ROSE, 45), (1, -1.6, 9.8, LINEN, -22.5)): p.box((x - 4, y, z - 3), (x + 4, y + 2.2, z + 3), cloth(c), rot=('y', a))


@prop('handcart', 1.)
def handcart(p):
    """Pedlar's barrow with a striped roof, glass beads, ribbons, tin toys. 40 wide, 44 high."""
    p.box((-17, 12, -8), (17, 14, 8), W_OAK); p.box((-17, 14, -8), (17, 17, -7.2), W_OAK); p.box((-17, 14, 7.2), (17, 17, 8), flat(BLUEP), art={'south': carved('0e2a6a', 'f0c95c', 'flower')}); [p.box((s * 17, 14, -8), (s * 16.2, 17, 8), W_OAK) for s in (-1, 1)]
    for z in (-9, 9): p.ring('z', (-6, 7), 7, 1.2, z - .5, z + .5, W_WALNUT, 16); p.box((-12, 6.6, z - .3), (0, 7.4, z + .3), W_WALNUT); p.box((-6.4, 1, z - .3), (-5.6, 13, z + .3), W_WALNUT)
    p.box((12, 0, -6), (13.4, 12, -4.6), W_OAK); p.box((12, 0, 4.6), (13.4, 12, 6), W_OAK); [p.box((17, 12.4, z), (24, 13.6, z + 1), W_OAK) for z in (-6, 5)]; [p.box((x, 14, z), (x + .8, 38, z + .8), W_PINE) for x in (-16.4, 15.6) for z in (-7.6, 6.8)]
    p.box((-18, 38, -9), (18, 39, 9), _striped('b9252f', 'f1e4c8', 5)); p.box((-18, 35, 8.8), (18, 38.4, 9.2), _striped('b9252f', 'f1e4c8', 5)); p.box((-18, 35, -9.2), (18, 38.4, -8.8), _striped('b9252f', 'f1e4c8', 5))
    for i in range(9): c = (RED, YELP, SKYB, ROSE, LGREEN, PLUM)[i % 6]; p.box((-14 + i * 3.4, 22 + (i * 5) % 7, 7), (-13 + i * 3.4, 37, 7.5), flat(c))
    for i in range(8): x = -13 + (i % 4) * 8.4; z = -4 + (i // 4) * 7; c = (RED, YELP, BLUEP, ROSE, 'e0cbaa ffffff', '3f7a62 b4dcbc')[i % 6]; (p.ball(x, 16.2, z, 2, flat(c, gloss=.5), 3) if i % 3 == 0 else p.cube(x, 14, z, 4, 3 + i % 2, 3.4, flat(c)) if i % 3 == 1 else p.rod('y', (x, z), 14, 19, 1.8, flat(c, gloss=.4), 8))


@prop('gear', 1.)
def gear(p):
    """Tower clock wheel, 26 wide, standing."""
    p.ring('z', (0, 13), 11.4, 2.2, -.8, .8, M_BRASS, 16); p.rod('z', (0, 13), -1.4, 1.4, 2.6, M_IRON, 8)
    for a in (0, 45, 90, 135): p.box((-10, 12.4, -.5), (10, 13.6, .5), M_BRASS, rot=('z', a if a <= 45 else a - 180 if a == 135 else 0, (0, 13, 0))) if a != 90 else p.box((-.6, 3, -.5), (.6, 23, .5), M_BRASS)
    for i in range(16):
        with p.at(0, 13, 0, 'z', i * 22.5): p.box((-1, 11, -.7), (1, 13, .7), M_BRASS)


def _oxcart(load):
    def make(p):
        """Two-wheeled donkey cart, shafts to the west. 47 long, 26 wide, 28 high."""
        p.box((-6, 11, -9), (23, 12.4, 9), W_OAK); [p.box((-6, 12.4, z), (23, 18, z + .8), W_OAK) for z in (-9, 8.2)]; [p.box((x, 12.4, -9), (x + .8, 18, 9), W_OAK) for x in (-6, 22.2)]; [p.box((x, 11, z), (x + 1, 20, z + 1), W_WALNUT) for x in (-6, 8, 22) for z in (-9.4, 8.6)]
        for z in (-7, 6): p.box((-23.6, 10.6, z), (-6, 11.8, z + 1), W_WALNUT)
        for z in (-11, 11): p.ring('z', (8, 9), 9, 1.4, z - .7, z + .7, W_WALNUT, 16); p.box((-.4, 8.5, z - .3), (16.4, 9.5, z + .3), W_WALNUT); p.box((7.5, .6, z - .3), (8.5, 17.4, z + .3), W_WALNUT); p.rod('z', (8, 9), z - 1, z + 1, 1.8, M_IRON, 8)
        if load == 'sacks':
            for x, y, z, a in ((0, 12.4, -4, 0), (8, 12.4, 3, 22.5), (16, 12.4, -3, 0), (1, 12.4, 4, -22.5), (17, 12.4, 5, 22.5), (4, 18.4, 0, 45), (13, 18.4, 0, 0)): p.box((x - 4, y, z - 3.4), (x + 4, y + 6, z + 3.4), cloth('6f4a24 9c7a49 c3a068 dfc79d', freq=4), rot=('y', a)); p.cube(x, y + 6, z, 2.4, 1.6, 2, cloth('6f4a24 9c7a49 c3a068 dfc79d', freq=3), rot=('y', a))
        else:
            p.box((-5, 12.4, -8), (22, 22, 8), Mat('7d6420 b89a30 e0c050 f6e890', lambda c: .5 + .4 * (h3(c.i, c.j // 3, c.s) - .5) + .2 * (h3(c.i // 3, c.j, c.s, 2) - .5))); p.box((-2, 22, -6), (18, 27, 6), Mat('7d6420 b89a30 e0c050 f6e890', lambda c: .55 + .4 * (h3(c.i, c.j // 3, c.s) - .5)))
            p.box((3, 12, -8.3), (4, 27.4, 8.3), flat(ROPE)); p.box((14, 12, -8.3), (15, 27.4, 8.3), flat(ROPE)); p.box((8, 26, -1), (9, 38, 0), W_PINE, rot=('z', 22.5))
    return make


prop('oxcart', 1.05)(_oxcart('sacks')); prop('oxcart_hay', 1.05)(_oxcart('hay'))


def build(names=None):
    """Writes the models into the pack: all that are missing or older than the file that draws them, or exactly the given ids. Returns {id: (lo, hi)} of those written."""
    out = {}
    for n in names or ALL:
        f = os.path.join(rp.NS, 'models', 'item', n + '.json')
        if names is None and os.path.exists(f) and os.path.getmtime(f) >= os.path.getmtime(ALL[n][0].__code__.co_filename): continue
        fn, scale, d, k = ALL[n]; p = Prop(n, d, **k); fn(p); out[n] = p.write()
    return out
