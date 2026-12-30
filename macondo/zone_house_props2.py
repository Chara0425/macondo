"""More things of the Buendia house: benches, wall pieces, what people leave lying about, the box of letters to the dead, the pan that boils without fire.
Same painter and same put() as zone_house_props (put it there: H.put(w, x, y, z, 'hall_bench:cane'))."""
import math

import numpy as np

from .props_a import (BLUE, BLUEP, BRASS, BREAD, CARAM, CHINA, CREAM, EBONY, GOLD, IRON, LBLACK, LEAF, LEATH, LINEN, LRED, MAHOG, NAVY, OAK, PAPER, PINE, RED, ROPE, ROSE, SAND, SILVER, VELLUM, WALNUT, WICK, YELP, GLASSG, GLASSW, FIRE, Mat, china, cloth,
                      flat, glass, h3, hx, leather, metal, paper, vn, wicker, wood, M_BRASS, M_COPPER, M_GOLD, M_IRON, M_OLDBRASS, M_SILVER, M_STEEL, W_EBONY, W_MAHOG, W_OAK, W_PINE, W_WALNUT)
from .zone_house_props import C, CLAYPOT, LACE, SHEET, SOLID, WAX, _carving, fabric, fam, prop

STONE = flat('4c5058 6c7078 8e9298 b0b4b6 ced0ce', base=.5, mottle=.4, scale=1.7)
MOSS = flat('26381a 3f5a26 5f7e36 88a452', base=.5, mottle=.6, scale=.9)
CANE = Mat('7a5420 b08840 d8b468 f4dc9c', lambda c: np.where(((c.i + c.j) % 4 == 0) | ((c.i - c.j) % 4 == 0), .25, .82), bev=.3)


# ------------------------------------------------------------------ benches of the halls: 2 m wide, back to the wall
@fam
def hall_bench(p, kind='cane'):
    """cane: Viennese settee; monk: chest with a carved back; plank: long kitchen bench with a goatskin; black: Fernanda's, on which nobody has sat."""
    if kind == 'cane':
        F = W_MAHOG
        for x in (-15, -5, 5, 15): p.lathe(x, 5, [(0, 1, .9), (1, 7, .6), (7, 7.8, .9)], F, 4); p.rod('y', (x, -4.6), 0, 17.6, .6, F)
        p.box((-15.6, 7, -5), (15.6, 8.2, 6), F); p.box((-14.6, 8, -4), (14.6, 8.5, 5), CANE); p.box((-15.6, 17, -5.2), (15.6, 18.4, -4), F); p.box((-14.6, 9.6, -4.9), (14.6, 16.6, -4.5), CANE); p.box((-7, 18.2, -5.2), (7, 19.6, -4.2), F, art={'south': _carving})
        for s in (1, -1): p.box((s * 15.4 - .6, 12, -4.8), (s * 15.4 + .6, 13, 5), F); p.rod('y', (s * 15.4, 4.4), 8, 12.2, .5, F)
        p.box((-13.6, 8.4, -3.4), (-6, 10.2, 4), fabric('blue', 'sprig')); p.box((-12, 9.6, -4), (-6.6, 14.6, -2.4), fabric('ochre', 'brocade', 'wine'), rot=('x', -22.5))
    if kind == 'monk':
        F = wood(WALNUT, plank=4); p.box((-16, 1, -5), (16, 8, 5.4), F, art={'south': _carving}); p.box((-16.6, 8, -5.4), (16.6, 9.2, 6), F); p.box((-16, 9.2, -5.6), (16, 20, -4.2), F, art={'south': _carving}); p.box((-16.8, 19.6, -6), (16.8, 21, -3.8), F)
        for s in (1, -1): p.box((s * 16 - .8, 0, -5.4), (s * 16 + .8, 13, 5.4), F); p.box((s * 16 - 1.1, 12.6, -5), (s * 16 + 1.1, 13.8, 5.6), F)
        p.cube(0, 6, 5.6, 1.6, 1.8, .5, M_IRON); [p.box((x, 1, 5.3), (x + .8, 8, 5.7), M_IRON) for x in (-10, 9.2)]; p.box((2, 9.2, -3), (12, 10.4, 4), fabric('green', 'stripe', 'ochre')); p.box((-2.6, 7.6, 5.2), (.6, 8.4, 6.6), fabric('white', 'plain'))
    if kind == 'plank':
        F = W_PINE; p.box((-22, 7, -4), (22, 8.2, 4), wood(PINE, plank=4)); [p.box((s * 18 - .7, 0, -3.4), (s * 18 + .7, 7, 3.4), F) for s in (1, 0, -1)]; p.box((-18, 3, -.5), (18, 4, .5), F); p.box((-22, 14, -4.6), (22, 16.4, -3.8), F); p.box((-22, 10.4, -4.6), (22, 12.2, -3.8), F); [p.box((s * 20 - .7, 7, -4.8), (s * 20 + .7, 17, -3.6), F) for s in (1, 0, -1)]
        p.box((-19, 8.2, -3.6), (-7, 8.9, 5), Mat(['3a2414 6a4628 a07a50', 'c8b8a0 ece2d0 fffaf0'], lambda c: (.55 + .4 * (h3(c.i, c.j, 1, 3) - .5), (vn(c.i / 7, c.j / 6, 0, 4) > .5).astype(int)))); p.box((-18, 4, 4.4), (-8, 8.6, 5.2), Mat('c8b8a0 ece2d0 fffaf0', lambda c: .55 + .4 * (h3(c.i, c.j, 1, 3) - .5)))
    if kind == 'black':
        F = wood(EBONY, base=.45); G = M_GOLD
        for x in (-15, 15): p.lathe(x, 5, [(0, 2, 1.1), (2, 8, .8)], F, 4); p.box((x - .8, 0, -5.4), (x + .8, 22, -4), F); p.ball(x, 22.8, -4.7, 1, G, 3)
        p.box((-15.6, 7, -5), (15.6, 8.4, 6), F); p.box((-14.6, 8.4, -4), (14.6, 9.6, 5.4), fabric('violet', 'brocade', 'gold')); p.box((-15, 10, -5.2), (15, 20, -4.4), F, art={'south': _carving}); p.box((-15, 20, -5.4), (15, 21.2, -4), F); p.box((-4, 21.2, -5.2), (4, 24, -4.2), F); p.box((-2.6, 21.8, -4.2), (2.6, 23.6, -4), G)
        p.rod('x', (11, 0), -15, 15, .5, flat('4a1a24 8a2c3c c86a7a')); [p.cube(s * 15, 9.4, 0, .8, 1.6, .8, G) for s in (1, -1)]                  # the cord across the seat


SOLID.add('hall_bench')


# ------------------------------------------------------------------ on the walls
@fam
def wall_piece(p, kind='font'):
    """Back on the wall."""
    if kind == 'font':                                                                          # holy water, dried up, a sprig of rosemary
        p.box((-3.4, -4, 0), (3.4, 9, 1), STONE); p.box((-2.2, 9, 0), (2.2, 11, 1), STONE); p.box((-.5, 1.6, 1), (.5, 8, 1.6), M_OLDBRASS); p.box((-2, 5, 1), (2, 6, 1.6), M_OLDBRASS); p.lathe(0, 3, [(-5, -3.4, 1.2), (-3.4, -1, 2.6), (-1, .4, 3.4)], STONE); p.rod('y', (0, 3), .3, .5, 2.6, flat('5a90a0 98c8d4 dff4f8'), 8, caps='hi'); [p.box((x, .4, 3), (x + .4, 4 + x, 3.4), MOSS) for x in (1, 1.8, 2.4)]
    if kind == 'horns':                                                                         # horns of the bull that Aureliano Segundo ate
        p.box((-3.6, -4, 0), (3.6, 3, 1.2), W_WALNUT); H_ = flat('3a2c20 8a7458 d8c49c f6ecd2', base=.6, mottle=.5); p.box((-1.6, -2.4, 1.2), (1.6, 1.6, 3.4), flat('3a2418 6a4a30 a07850'))
        for s in (1, -1): p.box((s * 1.4 if s > 0 else -7, -.4, 1.6), (7 if s > 0 else -1.4, 1.6, 3.2), H_); p.box((s * 8 - 1.6, .6, 1.8), (s * 8 + 1.6, 4.4, 3), H_, rot=('z', -s * 22.5)); p.box((s * 9.6 - .7, 4, 2), (s * 9.6 + .7, 8, 2.8), H_)
        p.rod('z', (-8.6, 4.4), 2.6, 4, 3.8, wicker(WICK), 8); p.rod('z', (-8.6, 4.4), 4, 6, 2.2, wicker(WICK), 8); p.box((-2.6, -5.4, 1.2), (2.6, -4.2, 1.5), flat(BRASS))
    if kind == 'tiple':                                                                         # small guitar with a broken string, ribbons
        W = wood(PINE, base=.65); p.rod('z', (0, -5), .4, 2.6, 4.6, W, 16); p.rod('z', (0, 1.6), .4, 2.6, 3.4, W, 16); p.rod('z', (0, -1), 2.6, 2.7, 1.6, W_EBONY, 8); p.box((-.9, 3, 1.4), (.9, 15, 2.8), W_MAHOG); p.box((-1.4, 15, 1), (1.4, 19, 2.2), W_MAHOG); [p.box((x - .1, -7, 2.8), (x + .1, 15, 2.95), M_STEEL) for x in (-.6, 0, .6)]; p.box((-2, -7.6, 2.6), (2, -6.8, 3.1), W_EBONY)
        [p.box((s * 1.6 - .5, y, 1.4), (s * 1.6 + .5, y + .8, 1.9), M_BRASS) for s in (1, -1) for y in (15.6, 17.4)]; [p.box((-2.2 + k * 1.3, 10 - k * 2, .6), (-1.4 + k * 1.3, 16, 1), fabric(c)) for k, c in enumerate(('red', 'ochre', 'blue'))]
    if kind == 'mirror':                                                                        # mirror hung with black crepe since the last funeral
        p.rod('z', (0, 0), 0, 1.2, 9, M_GOLD, 16); p.rod('z', (0, 0), 1.2, 1.5, 7.4, metal('5a6a78 8aa0b0 c0d4e0 f0fafc', base=.6), 16); p.box((-4, 8.4, .2), (4, 11.6, 1.6), M_GOLD); K_ = cloth('08080c 16161e 2a2a36 48485a', 'y', 2.2, .4); p.box((-10, 2, 1.4), (4, 10.4, 2.6), K_, rot=('z', 22.5)); p.box((-10.4, -11, 1.2), (-6, 8, 2.6), K_); p.box((2, 7, 1.6), (9.6, 10, 2.8), K_, rot=('z', -22.5)); p.box((8, -6, 1.2), (10.6, 7.6, 2.4), K_)
    if kind == 'keys':                                                                          # cupboard for the keys of rooms that are no longer there
        p.box((-7, -8, 0), (7, 8, 2.4), W_WALNUT); p.box((-6, -7, 2.4), (6, 7, 2.6), flat('3a5a50 4a7064 6a9084')); p.box((-7.6, 8, 0), (7.6, 9.4, 3.2), W_WALNUT)
        for r in range(3):
            for k in range(5): x, y = -4.8 + k * 2.4, 5 - r * 4.4; p.cube(x, y, 2.6, .5, .5, 1, M_BRASS); (r * 5 + k) % 4 and (p.box((x - .25, y - 2.8, 2.7), (x + .25, y + .2, 3.1), (M_IRON, M_BRASS)[(r + k) % 2]), p.box((x - .25, y - 2.8, 2.7), (x + .8, y - 2, 3.1), (M_IRON, M_BRASS)[(r + k) % 2]))
        p.box((7, -8, .4), (8, 8, 7.6), W_WALNUT, rot=('y', 22.5, (7, 0, 2.4)))
    if kind == 'turtle':                                                                        # shell of a river turtle, painted by a child
        p.rod('z', (0, 0), 0, 1.6, 7, flat('3a3420 6a5c30 9a8848', mottle=.5), 16); p.rod('z', (0, 0), 1.6, 3, 5.4, Mat(['2a2414 5a4a22 8a7434', 'c04a34 e88a5a'], lambda c: (.5 + .3 * np.sin(c.i * 1.1) * np.sin(c.j * 1.1), ((c.i % 9 < 2) & (c.j % 9 < 2)).astype(int))), 16); p.rod('z', (0, 0), 3, 3.8, 3.2, flat('5a4a22 8a7434 b89c50', mottle=.4), 8); p.box((-1.2, 6.6, .4), (1.2, 9, 1.6), flat('5a5a34 8a8a54'))
    if kind == 'bell':                                                                          # bell for the hours of an old convent
        p.box((-3, 6, 0), (3, 8, 1), M_IRON); p.box((-.5, 7, 1), (.5, 8, 6), M_IRON); p.lathe(0, 5, [(-1, 0, 3.6), (0, 2, 3), (2, 5, 2.2), (5, 6.6, 1.2)], M_OLDBRASS); p.cube(0, -2.4, 5, .9, 1.8, .9, M_IRON); p.box((-.2, -11, 4.8), (.2, -2.4, 5.2), flat(ROPE)); p.cube(0, -13, 5, 1.2, 2.2, 1.2, fabric('wine', 'stripe', 'gold'))
    if kind == 'umbrellas':                                                                     # for a rain nobody believes in yet
        p.box((-8, 7, 0), (8, 8.4, 1), W_WALNUT)
        for x, c in ((-5, 'black'), (0, 'wine'), (5, 'green')): p.box((x - .3, 7.4, 1), (x + .3, 8, 3), M_BRASS); p.box((x - 1.5, -12, 1.2), (x + 1.5, 3, 3.6), cloth(C[c], 'y', 1.4, .4)); p.box((x - .3, 3, 2), (x + .3, 6.6, 2.6), W_WALNUT); p.box((x - .3, 6, 2), (x + 1.8, 6.8, 2.6), W_WALNUT); p.box((x - .2, -14, 2.2), (x + .2, -12, 2.5), M_STEEL)


@fam
def niche(p, kind='anne'):
    """Little arched niche with a saint, two candles, paper flowers; back on the wall."""
    W_ = flat('b8b2a4 dcd6c8 f2eee4 ffffff', mottle=.14); p.box((-8, -9, 0), (8, 9, .8), Mat(['1c2c58 2c4478 4468a0', 'e8c050 fff0a0'], lambda c: (.5, ((c.i % 7 == 3) & (c.j % 7 == 3)).astype(int)))); [p.box((s * 8 - 1, -9, 0), (s * 8 + 1, 8, 3.4), W_) for s in (1, -1)]; p.box((-9.6, 8, 0), (9.6, 10, 3.8), W_); p.box((-6, 10, 0), (6, 12, 3), W_); p.box((-10, -11, 0), (10, -9, 5), W_); p.box((-7, -12.6, 0), (7, -11, 3), W_)
    for s in (1, -1): p.box((s * 6 - 1.4, 5, .6), (s * 6 + 1.4, 8, 3), W_); p.cube(s * 5.6, -9, 3, 1, 3.4 + s, 1, WAX); p.cube(s * 5.6, -5.6 + s, 3, .6, 1.2, .6, FIRE, light=12)
    a, b, q = {'anne': ('green', 'ochre', 'white'), 'roch': ('brown', 'grey', 'red'), 'rita': ('black', 'white', 'violet')}[kind]; D = fabric(a); p.box((-2.6, -9, 1), (2.6, -1, 3.4), D); p.box((-3.4, -2, 1), (3.4, 2, 3.2), fabric(b)); p.box((-1.6, 2, 1.2), (1.6, 5, 3.4), flat('b87a54 e0a880 f4c8a4')); p.box((-2.2, 3.4, .9), (2.2, 6, 2.6), fabric(q)); p.ring('z', (0, 4.4), 3.6, .4, .8, 1.1, M_GOLD); p.box((-1.2, -1.4, 3), (1.2, .6, 4), flat('b87a54 e0a880'))
    if kind == 'roch': p.box((3, -9, 2), (3.7, 5, 2.7), W_PINE); p.box((-4.6, -9, 2), (-2.4, -6.4, 4), flat('8a6a48 c8a880')); p.box((-5.4, -7.4, 2.4), (-4.2, -6, 3.6), flat('8a6a48 c8a880'))
    if kind == 'anne': p.box((-4.6, -9, 1.6), (-2.8, -4, 3.4), fabric('sky')); p.box((-4.4, -4, 1.8), (-3, -2.4, 3.2), flat('e0a880 f4c8a4'))
    if kind == 'rita': [p.cube(x, 0 + k % 2, 3.4, 1, 1, .8, flat(ROSE)) for k, x in enumerate((-1.4, 0, 1.4))]
    [p.cube(x, -9, 4, 1.3, 1.5, 1.2, flat((ROSE, YELP, LINEN, RED)[k % 4])) for k, x in enumerate((-3.4, -1.6, 1.8, 3.6))]


# ------------------------------------------------------------------ what somebody was doing a minute ago
@fam
def left(p, kind='fan'):
    """Small things put down for a moment."""
    if kind == 'fan':
        for k in range(7): p.box((-.6, .1 + k * .06, 0), (.6, .3 + k * .06, 8), (fabric('white', 'plain'), fabric('black', 'plain'))[k % 2], rot=('y', (k - 3) * 22.5, (0, 0, -1)))
        p.rod('y', (0, -1), 0, .9, .8, M_GOLD); p.box((-.2, 0, -5), (.2, .4, -1), fabric('red', 'plain'))
    if kind == 'cards':                                                                         # patience, not coming out
        def pip(d, w, h, r=0): d.rectangle((0, 0, w - 1, h - 1), fill=hx('fbf6e8'), outline=hx('8a7a5a')); d.rectangle((w // 2 - 1, h // 2 - 1, w // 2 + 1, h // 2 + 1), fill=hx(('b8281e', '1c4a8a', '2f7a3a')[r]))
        for k in range(12): x, z = -7 + (k % 5) * 3.4, -4 + (k // 5) * 4.4; p.box((x - 1.3, k % 3 * .1, z - 1.9), (x + 1.3, .2 + k % 3 * .1, z + 1.9), paper(PAPER), faces='up south', art={'up': lambda d, w, h, k=k: pip(d, w, h, k % 3)}, rot=('y', (22.5 if k == 7 else 0)))
        p.box((4, 0, 2.6), (7, 1.4, 6.4), paper(PAPER), art={'up': lambda d, w, h: (d.rectangle((0, 0, w, h), fill=hx('8a2c3c')), d.rectangle((1, 1, w - 2, h - 2), outline=hx('f0d080')))}); p.lathe(9.6, -2, [(0, 1.6, 1.1), (1.6, 2.6, .8)], glass('a45c0c e09a2a ffd06a', 200, 255, 230))
    if kind == 'missal':
        p.box((-3.6, 0, -4.6), (3.6, 1.8, 4.6), leather(LBLACK), art={'up': lambda d, w, h: (d.line((w // 2, 4, w // 2, h - 5), fill=hx('e8c04a'), width=2), d.line((w // 2 - 3, h // 3, w // 2 + 3, h // 3), fill=hx('e8c04a'), width=2))}); p.box((-3.3, .4, -4.3), (3.8, 1.4, 4.3), M_GOLD); [p.box((x, 1.2, 4), (x + .6, 1.4, 6.4), fabric(c)) for x, c in ((-2, 'red'), (0, 'green'), (1.6, 'violet'))]
        for k in range(14): a = k * .47; p.cube(5.4 + 2.6 * math.cos(a), 0, 3.4 * math.sin(a), .7, .7, .7, W_EBONY)
        p.box((5, 0, 4), (5.5, .4, 7.4), M_SILVER); p.box((4, 0, 5), (6.5, .4, 5.5), M_SILVER)
    if kind == 'poems':                                                                         # five volumes of verses the colonel has forgotten to burn
        for k in range(4): p.box((-4.4 + (k % 2) * .8, k * 1.5, -5.4), (4 + (k % 2) * .8, k * 1.5 + 1.4, 5), paper((VELLUM, PAPER)[k % 2], (2, .3)))
        p.box((-.5, 0, -5.6), (.5, 6.3, 5.2), fabric('blue')); p.box((-4.8, 0, -.5), (5, 6.3, .5), fabric('blue')); p.box((-1.6, 6, -1.6), (1.6, 7, 1.6), fabric('blue'), rot=('y', 45)); p.box((5.6, 0, -3), (9, .3, 1), paper(PAPER, (3, .4)), rot=('y', 22.5)); p.box((6, .3, -1), (10, .8, -.5), W_WALNUT, rot=('y', 45))
    if kind == 'chocolate':                                                                     # thick chocolate, one bite out of the biscuit
        P_ = china(CHINA, RED, lambda c: (c.j % 7 == 1) * .8); p.lathe(0, 0, [(0, .5, 3), (.5, .8, 4)], P_); p.lathe(0, 0, [(.8, 3, 1.6), (3, 4, 2)], P_); p.rod('y', (0, 0), 3.7, 3.9, 1.6, flat('1c0c06 3a1c10 5c3220'), 8, caps='hi'); p.box((2, 1.8, -.4), (3.2, 3.2, .4), P_); p.box((-3.6, .8, 1), (-1, 1.6, 3.4), flat(BREAD), rot=('y', 22.5)); p.box((2.2, .8, 1.4), (3.8, 1.4, 2.8), flat(BREAD))
    if kind == 'thread':                                                                        # she threads the needle by smell
        p.rod('y', (-3, 0), 0, 3, 1.4, flat(RED), 8); p.rod('y', (-3, 0), 3, 3.6, 1.7, W_PINE, 8); p.rod('y', (0, 2), 0, 2.4, 1.2, flat(BLUEP), 8); p.box((1, 0, -3), (6, 2.4, 1), fabric('rose', 'sprig')); [p.box((x, 2.4, z), (x + .15, 5, z + .15), M_STEEL) for x, z in ((2, -2), (3.4, -.6), (4.8, -1.8))]; p.box((-2, .1, .6), (3, .3, .9), flat(RED), rot=('y', 22.5)); p.ring('y', (5, 4), 1.1, .3, 0, 1.6, M_SILVER)
    if kind == 'boots':                                                                         # muddy to the ankle, side by side for once
        L = leather(LEATH); [(p.box((x - 1.6, .6, -2), (x + 1.6, 11, 1.6), L), p.box((x - 1.6, .6, 1.6), (x + 1.6, 4, 5.4), L), p.box((x - 1.8, 0, -2.2), (x + 1.8, .8, 5.6), flat('4a3420 7a5a38 9a7a50', mottle=.8, scale=1)), p.box((x - 1.8, 10, -2.2), (x + 1.8, 11.4, 1.8), leather(LBLACK))) for x in (-2.4, 2.4)]
    if kind == 'guava':                                                                         # half eaten on a leaf
        p.box((-5, 0, -3), (5, .2, 3), flat(LEAF, mottle=.4)); p.ball(-2, 1.8, 0, 1.8, flat('6a8a2a a8c04a dce07a'), 3); p.rod('y', (2, 0), .2, 1.8, 1.9, flat('6a8a2a a8c04a dce07a'), 8); p.rod('y', (2, 0), 1.8, 2, 1.5, flat('c84a5a f08a90 ffc0c0', mottle=.6, scale=.6), 8, caps='hi'); p.box((3, 0, 2), (8, .4, 2.8), M_STEEL, rot=('y', 22.5)); p.box((7.4, 0, 1.9), (10.4, .8, 3), W_WALNUT, rot=('y', 22.5, (3, 0, 2)))
    if kind == 'ticket':
        for k in range(5): p.box((-5 + k * 2.2, 0, -2 + k % 2), (-3.2 + k * 2.2, .5 + k * .05, 2 + k % 2), paper(PAPER), faces='up', art={'up': lambda d, w, h, k=k: (d.rectangle((0, 0, w, h), fill=hx(('f0d890', 'e8b0a0', 'b8d0b0')[k % 3])), d.line((1, h // 2, w - 2, h // 2), fill=hx('5a3a2a')))}, rot=('y', 22.5 * (k % 3 - 1)))
        p.cube(6, 0, 3, 1.4, 1.2, 1.4, WAX)
    if kind == 'gloves':
        for x, a in ((-2.6, 22.5), (2.4, -22.5)): p.box((x - 1.4, 0, -1), (x + 1.4, .8, 3), fabric('white'), rot=('y', a)); [p.box((x - 1.4 + k * .75, 0, -4 + abs(k - 1.5) * .6), (x - .9 + k * .75, .6, -1), fabric('white'), rot=('y', a, (x, 0, 1))) for k in range(4)]; p.box((x - 1.6, 0, 3), (x + 1.6, 1, 4), LACE, rot=('y', a, (x, 0, 1)))


left.scale = .7


# ------------------------------------------------------------------ stories
@prop('dead_post', 1.)
def dead_post(p):
    """Amaranta takes letters to the dead with her: a box, the bundles sorted by grave, a lamp, the ink still open."""
    F = W_WALNUT; p.box((-10, 0, -5), (10, 1.4, 5), F); [p.box((s * 9 - .8, 0, z - .8), (s * 9 + .8, 11, z + .8), F) for s in (1, -1) for z in (-4, 4)]; p.box((-10.6, 11, -5.6), (10.6, 12.4, 5.6), F); T = wood(PINE, plank=3)
    p.box((-8.6, 12.4, -4.4), (2.4, 21, 3), T, art={'south': lambda d, w, h: (d.rectangle((3, 3, w - 4, 5), fill=hx('1a100a')), d.rectangle((2, 2, w - 3, 6), outline=hx('5a3a1c')), d.line((w // 2, 9, w // 2, h - 3), fill=hx('2a1c14'), width=2), d.line((w // 2 - 3, 12, w // 2 + 3, 12), fill=hx('2a1c14'), width=2))}); p.box((-9.2, 21, -5), (3, 22, 3.6), F)
    E = lambda c: paper(c, (4, .3)); L = 0
    for k, (x, z, y, c) in enumerate(((-6, 1.4, 22, PAPER), (-5.6, .8, 23, VELLUM), (-6.2, 1.2, 24, PAPER))): p.box((x - 2.4, y, z - 3.4), (x + 2.6, y + 1, z + 1.8), E(c), rot=('y', (0, 22.5, 0)[k]))
    p.box((-7, 21.9, -1.4), (-5.4, 25.2, 3), fabric('black'))
    for k in range(5): p.box((4 + k % 2 * .5, 12.4 + k * .8, -3), (9 + k % 2 * .5, 13.1 + k * .8, 1), E((PAPER, VELLUM)[k % 2]))
    p.box((6.2, 12.4, -3.2), (6.9, 16.6, 1.2), fabric('red')); p.lathe(5, 3.6, [(12.4, 14, 1), (14, 14.6, .6)], glass(BLUE, 220, 255, 240)); p.box((5, 14.4, 3.4), (5.3, 19, 3.7), flat('ffffff'), rot=('z', -22.5)); p.lathe(9, 3.6, [(12.4, 12.8, 1.4), (12.8, 15.4, .7)], WAX); p.cube(9, 15.4, 3.6, .7, 1.4, .7, FIRE, light=13)
    [p.box((x - 2.2, 1.4, z - 1.6), (x + 2.2, 4 + k % 2, z + 1.6), E((VELLUM, PAPER)[k % 2])) for k, (x, z) in enumerate(((-6, 0), (-.6, 1), (5, -1)))]; [p.box((x - .4, 1.4, z - 1.8), (x + .4, 5.2 + k % 2 * 1., z + 1.8), fabric(c)) for k, (x, z, c) in enumerate(((-6, 0, 'violet'), (-.6, 1, 'black'), (5, -1, 'blue')))]


SOLID.add('dead_post')


@prop('pan_no_fire', 1.)
def pan_no_fire(p):
    """A pan on a cold tripod, full of water that boils by itself."""
    I = M_IRON; p.ring('y', (0, 0), 5, .8, 8, 9, I); [p.box((x - .5, 0, z - .5), (x + .5, 8.4, z + .5), I) for x, z in ((4, 2.4), (-4, 2.4), (0, -4.6))]; K_ = metal('1a1c22 343842 565c68 8a92a0', base=.45); p.lathe(0, 0, [(9, 10, 4.2), (10, 14, 5.2), (14, 14.8, 5.6)], K_)
    p.rod('y', (0, 0), 13.6, 14, 4.8, Mat(['4a86a0 7ab4c8 b8e0ec', 'e8f8fc ffffff'], lambda c: (.5 + .3 * np.sin(c.i * .9 + c.j * .6), (h3(c.i // 2, c.j // 2, 3, 5) > .62).astype(int))), 16, caps='hi'); [p.ball(x, 14.2 + r * .3, z, r, glass('9ad0e0 d8f4fa ffffff', 150, 240, 200), 3, 8) for x, z, r in ((-2.4, 1, 1.1), (1.6, -1.4, .9), (2.4, 1.8, 1.2), (-1, -2.6, .8), (.4, 2.6, .7))]
    p.box((5.4, 13, -.5), (11, 13.8, .5), W_WALNUT); [p.box((x, 0, z), (x + 3, .9, z + 1), W_PINE, rot=('y', a)) for x, z, a in ((-3, 0, 22.5), (-1, 1.4, -22.5), (-2.4, -1.6, 0))]                    # wood laid ready, never lit


@prop('stone_cross', 1.15)
def stone_cross(p):
    """Cross brought stone by stone from a city with thirty-two bells: steps, lichen, a wreath, one dead lantern."""
    for k, (r, y) in enumerate(((13, 0), (10, 3.4), (7, 6.4))): p.box((-r, y, -r), (r, y + 3.4 - (k > 0) * .4, r), STONE)
    p.box((-3.4, 9.4, -3.4), (3.4, 13, 3.4), STONE, art={'south': lambda d, w, h: (d.rectangle((2, 1, w - 3, h - 2), outline=hx('5a5e64')), [d.line((4, y, w - 5, y), fill=hx('5a5e64')) for y in range(3, h - 2, 2)])}); p.box((-2.2, 13, -2.2), (2.2, 42, 2.2), STONE); p.box((-9.6, 29, -2), (9.6, 33.2, 2), STONE)
    for x, y in ((-10.4, 31.1), (10.4, 31.1), (0, 43)): p.cube(x, y - 1.6, 0, 3.2, 3.2, 3.4, STONE)
    p.ring('z', (0, 31.1), 6.4, 1.2, -1, 1, STONE, 16); p.box((-3, 13, -3), (3, 14.4, 3), STONE)
    for x, y, z, a, b, c in ((-13, 3.4, 4, 7, .6, 6), (4, 3.4, -13, 8, .5, 5), (-2.4, 13, 2, 3.4, 6, .5), (-9, 33.2, -1.6, 8, .7, 3), (-7, 9, 3, 5, .8, 4), (1, 41.8, -2.3, 1.4, .8, 4.6), (5, 6.2, 4, 5, .7, 5.6)): p.box((x, y - .1, z), (x + a, y + b, z + c), MOSS)
    r = np.random.default_rng(3)
    for k in range(16): a = k * math.pi / 8; p.cube(3.6 * math.cos(a), 19 + 3.6 * math.sin(a), 2.8, 1.7, 1.7, 1.3, flat((LEAF, C['violet'], LINEN)[k % 3], mottle=.4))
    p.box((-.6, 12.6, 2.6), (.6, 15.6, 3.2), fabric('violet')); p.box((5.4, 9.4, 4.4), (8, 13.4, 7), glass(GLASSG, 90, 230, 150)); p.box((5, 13.4, 4), (8.4, 14.4, 7.4), M_IRON); p.box((5, 9, 4), (8.4, 9.6, 7.4), M_IRON); [p.cube(x, 6.4, z, 1.3, h_, 1.3, WAX) for x, z, h_ in ((-5, 6, 2.6), (-3.4, 7.4, 1.6), (-6.4, 7.6, 1.2))]


SOLID.add('stone_cross')


@prop('rail_iron', 1.)
def rail_iron(p):
    """Wrought iron railing 2 m long, spears and rings, some gilt left on the points."""
    I = M_IRON; p.box((-16, 12.6, -.5), (16, 13.6, .5), I); p.box((-16, 1.4, -.5), (16, 2.2, .5), I); p.box((-16, 10, -.35), (16, 10.6, .35), I)
    for k in range(9): x = -14.2 + k * 3.55; p.rod('y', (x, 0), 0 if k % 4 == 0 else 1.6, 15 if k % 2 == 0 else 13, .35, I); k % 2 == 0 and p.box((x - .6, 14.6, -.4), (x + .6, 16.4, .4), M_GOLD); k < 8 and p.ring('z', (x + 1.78, 11.6), 1, .35, -.3, .3, I, 8)
    for k in range(4): p.ring('z', (-10.6 + k * 7.1, 6), 2.4, .45, -.3, .3, I, 8)


@prop('cot_guest', 1.)
def cot_guest(p):
    """Stack of dirty plates, a hat and a bag somebody forgot after the third shift of lunch."""
    for k in range(9): p.rod('y', (-3, 0), k * .7, k * .7 + .5, 4.4 - (k % 3) * .3, china(CHINA, BLUE, lambda c: (c.j % 5 == 0) * .6), 8)
    p.box((-5, 6.4, -.4), (-1, 6.8, .1), M_SILVER, rot=('y', 22.5)); p.box((-3, 6.4, 1), (1, 6.8, 1.5), M_SILVER, rot=('y', -22.5)); p.rod('y', (5, 0), 0, .8, 4, wicker(WICK), 16); p.rod('y', (5, 0), .8, 4, 2.4, wicker(WICK), 8); p.rod('y', (5, 0), .8, 1.7, 2.6, fabric('black'), 8)


@prop('banana_scale', .5)
def banana_scale(p):
    """Mr Herbert's lunch: chemist's balance with a banana on one pan, callipers, lens, notebook full of sevens."""
    B_ = M_BRASS; p.box((-6, 0, -2.4), (6, 1.4, 2.4), W_MAHOG); p.rod('y', (0, 0), 1.4, 11, .5, B_); p.ball(0, 11.6, 0, .8, B_, 3); p.box((-6.4, 9.6, -.3), (6.4, 10.3, .3), B_); p.box((-.2, 6, .4), (.2, 9.6, .6), M_STEEL)
    for s, y in ((-1, 3), (1, 4.4)):
        p.rod('y', (s * 6, 0), y, y + .5, 3, B_, 8); [p.box((s * 6 + a - .1, y + .4, b - .1), (s * 6 + a + .1, 9.8, b + .1), B_) for a, b in ((-2, 0), (2, 0), (0, 1.8))]
    Y_ = flat('8a6414 d0a024 f0cc3c fff08a', mottle=.2); p.box((-8.4, 3.5, -.8), (-5, 5, .8), Y_, rot=('z', 22.5)); p.box((-6.4, 3.6, -.8), (-3.4, 5.1, .8), Y_, rot=('z', -22.5)); [p.cube(5 + k * .9, 4.9, (k % 2) * 1. - .4, .8, 1 + k * .3, .8, B_) for k in range(3)]
    p.box((-11, 0, 3.4), (-4, .5, 8), paper(PAPER, (5, .4)), rot=('y', 22.5)); p.ring('y', (3, 6), 2, .4, .2, .8, B_); p.rod('y', (3, 6), .4, .5, 1.7, glass(GLASSW, 80, 230, 140), 8); p.box((4.8, .2, 5.6), (8.6, .9, 6.4), W_EBONY); p.box((9, 0, -2), (9.7, .5, 5), M_STEEL, rot=('y', -22.5)); p.box((10, 0, -2), (10.7, .5, 5), M_STEEL, rot=('y', 22.5))


@prop('pick_through', 1.)
def pick_through(p):
    """Pickaxe leaning where its owner gave up, a hat, crumbs of brick."""
    W_ = W_PINE; p.box((-.7, 0, -.7), (.7, 17, .7), W_, rot=('z', 22.5)); p.box((-13, 14, -.8), (0, 16, .8), M_IRON, rot=('z', 22.5)); p.box((-12.4, 11.6, -.6), (-10.6, 15, .6), M_IRON, rot=('z', 22.5)); p.rod('y', (5, 4), 0, .8, 4.4, wicker(WICK), 16); p.rod('y', (5, 4), .8, 3.6, 2.4, wicker(WICK), 8); [p.cube(x, 0, z, 1.8, 1.2, 1.6, flat('5a5a5c 7c7c7e a0a0a0', mottle=.5)) for x, z in ((-3, 4), (1, 6), (-6, 2), (3, -4))]
