"""Models of the west quarter (ids west_*): printing press with its eagle, type cases, books in every state of collapse, loose pages, false beards,
a balloon in its bag, the medal nobody fetched, and a whole household of painted cardboard.  Drawn with the tools of props_a; build() writes them into the pack.
Units: 16 = 1 metre at scale 1, front to the south, y up from the floor."""
import math

from . import props_a as A
from .props_a import (Mat, Prop, book, wood, metal, flat, cloth, leather, paper, pages, glass, wicker, h3, vn, hx, M_BRASS, M_GOLD, M_SILVER, M_IRON, M_STEEL, W_MAHOG, W_WALNUT, W_OAK, W_PINE,
                      RED, VELVET, NAVY, LINEN, ROSE, LEAF, PAPER, LEATH, LRED, LGREEN, YELP, PLUM, ROPE, SKYB, GOLD, WICK, GLASSW, BLUEP)

ALL = {}


def prop(name, scale=1., d=2, **k):
    def dec(fn): ALL['west_' + name] = (fn, scale, d, k); return fn
    return dec


def _px(d, w, h, f):
    for y in range(h):
        for x in range(w):
            q = f(x, y)
            if q: d.point((x, y), q if isinstance(q, tuple) else hx(q))


INK, VIOLET = '1c1622', '6a35a8'
M_BLACK = metal('08090c 14161c 23262e 383c46 565c68 8a92a0', shine=.7, base=.4)


# ------------------------------------------------------------------ the press and its letters
@prop('press', 1.)
def press(p):
    """Iron hand press, 34 wide, 24 deep, 46 high: two columns, lever, screw, bed on rails with a printed sheet, and the eagle that goes up when the paper goes down."""
    for s in (-1, 1):
        for z in (-5, 5): p.box((s * 11 - 2, 0, z - 2), (s * 11 + 2, 2, z + 2), M_IRON); p.box((s * 11 - 1.3, 2, z - 1.3), (s * 11 + 1.3, 9, z + 1.3), M_BLACK); p.ball(s * 11, 3.4, z, 1.9, M_GOLD, 3)
        p.box((s * 11 - 2.6, 9, -7), (s * 11 + 2.6, 11, 7), M_BLACK); p.rod('y', (s * 11, 0), 11, 30, 2.2, M_BLACK, 8); p.rod('y', (s * 11, 0), 11, 12.4, 3, M_GOLD, 8); p.rod('y', (s * 11, 0), 28.6, 30, 3, M_GOLD, 8); p.ring('y', (s * 11, 0), 2.7, .6, 19.4, 20.6, M_GOLD, 8)
    p.box((-15, 30, -3.4), (15, 34.4, 3.4), M_BLACK); p.box((-15.4, 30.6, -3.7), (15.4, 31.2, 3.7), M_GOLD); p.box((-15.4, 33.4, -3.7), (15.4, 34, 3.7), M_GOLD)
    def wreath(d, w, h):
        for k in range(14): a = k / 13 * math.pi; x, y = int(w / 2 + math.cos(a) * w * .36), int(h * .25 + math.sin(a) * h * .5); d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=hx('f3b21c' if k % 2 else 'd0800f'))
    p.box((-7, 31.2, 3.4), (7, 33.4, 3.8), M_BLACK, art={'south': wreath})
    p.rod('y', (0, 0), 22, 30, 2, M_STEEL, 8); p.rod('y', (0, 0), 25, 27.4, 3.1, M_GOLD, 8); p.box((-9.4, 19.4, -7.4), (9.4, 22, 7.4), M_BLACK); p.box((-9.8, 18.8, -7.8), (9.8, 19.4, 7.8), M_BRASS)
    p.box((-1, 25.6, 2), (1, 27, 12.4), M_IRON); p.box((-13, 25.8, 11.4), (1, 26.8, 12.4), M_IRON); p.rod('x', (26.3, 11.9), -21, -13, 1.1, W_MAHOG, 4)                                                       # the pull
    for z in (-6.4, 5.4): p.box((-22, 11, z), (22, 12.4, z + 1), M_STEEL)
    p.box((-9, 12.4, -7), (20, 14, 7), W_OAK); p.box((-8.4, 14, -6.4), (8, 15.2, 6.4), M_STEEL)
    def sheet(d, w, h):
        d.rectangle([0, 0, w, h], fill=hx('f6ead0'))
        for x in range(4, w - 4):
            for y, t in ((3, 3), (4, 3), (5, 3)):
                if h3(x // 3, 7, 1) > .3: d.point((x, y), hx('2a2430'))
        for y in range(9, h - 2, 2):
            for x in range(3, w - 3):
                if h3(x, y, 3) < .62: d.point((x, y), hx('4a4450'))
    p.box((9, 14, -6), (19.4, 14.5, 6), paper(PAPER), art={'up': sheet}); p.box((19.4, 14, -6.6), (20.4, 23, 6.6), W_WALNUT, rot=('z', -22.5, (19.4, 14, 0))); p.box((18.6, 15, -5.6), (19.2, 22.4, 5.6), paper(PAPER), rot=('z', -22.5, (19.4, 14, 0)), art={'west': sheet})
    p.rod('z', (-16, 12), 6.4, 9, .8, M_IRON); p.ring('z', (-16, 12), 4.4, .9, 8.4, 9.4, M_IRON, 8); p.rod('z', (-19.6, 12), 9, 12, .7, W_MAHOG, 4)                                                          # crank of the bed
    p.box((-.8, 34.4, -.8), (.8, 38, .8), M_IRON); p.box((-14, 36.6, -1), (14, 38, 1), M_BLACK); p.ball(13, 35.4, 0, 2.2, M_BLACK, 3)                                                                       # counterweight arm
    with p.at(-6, 38, 0):                                                                  # the eagle
        p.box((-2, 0, -2), (2, 1.2, 2), M_GOLD); p.box((-1.8, 1.2, -1.6), (1.8, 5.4, 1.8), M_GOLD); p.box((-1.3, 5, -1), (1.3, 7.4, 2.6), M_GOLD); p.box((-.5, 5.6, 2.6), (.5, 6.6, 4), M_BRASS)
        for s in (-1, 1): p.box((s * 1.6, 2.4, -1), (s * 7, 5.6, 0), M_GOLD, rot=('z', s * 22.5, (s * 1.6, 3, 0))); p.box((s * 5.6, 3.6, -1.1), (s * 9, 7.6, -.1), M_GOLD, rot=('z', s * 45, (s * 5.6, 4, 0)))
        p.box((-1.4, -.6, -3.4), (1.4, 1.4, -1.6), M_GOLD)


@prop('typecase', 1.)
def typecase(p):
    """Compositor's cabinet, 28 wide, 16 deep, 25 high: drawers of letters, the sloping case open on top, a line half set."""
    p.box((-13, 0, -7), (13, 15, 6), W_WALNUT); p.box((-14, 15, -8), (14, 16, 7), W_OAK)
    for k in range(5): p.box((-12, 1.4 + 2.7 * k, 6), (12, 3.7 + 2.7 * k, 6.7), W_OAK); [p.box((x - 1.2, 2.1 + 2.7 * k, 6.7), (x + 1.2, 2.9 + 2.7 * k, 7.2), M_BRASS) for x in (-7, 7)]
    def cells(d, w, h):
        d.rectangle([0, 0, w, h], fill=hx('5c3a22'))
        for x in range(0, w, 6):
            for y in range(0, h, 6):
                d.rectangle([x + 1, y + 1, x + 4, y + 4], fill=hx('2a1a12'))
                for q in range(5):
                    if h3(x + q, y, 5) < .75: d.point((x + 1 + int(h3(q, x, y) * 4), y + 1 + int(h3(x, q, y, 3) * 4)), hx('c8ced6' if q % 2 else '7c8598'))
    with p.at(0, 16, -7, 'x', 22.5): p.box((-13.4, 0, 0), (13.4, 1.8, 14.6), W_WALNUT, art={'up': cells})
    p.box((-13.4, 16, -7.4), (13.4, 22.4, -6.4), W_WALNUT); p.box((3, 19.6, 2), (11, 20.6, 4.4), M_STEEL, rot=('x', 22.5)); p.box((-10, 16, 5.4), (-6, 17.2, 7), M_BLACK)


# ------------------------------------------------------------------ books, more books, and what is written on the leaves between them
_BC = (LEATH, LGREEN, LRED, NAVY, PLUM, '3a2a14 6a5020 9a7a34 c8a85a e8d090', '1f3b36 2f5f54 4a8a78 75b39c', LEATH)


def _layers(p, x, z, r, h, seed, y=0.):
    """Pile of books between height y and y + h, every layer turned a little."""
    k = 0
    while y < h:
        t = 1.7 + 1.7 * h3(seed, k, 1); w = r * (1.5 + .5 * h3(seed, k, 2)); dp = w * (.62 + .16 * h3(seed, k, 3)); a = (0, 22.5, -22.5, 45, 0, -22.5, 0, 22.5)[int(h3(seed, k, 4) * 8)]
        book(p, x + r * .3 * (h3(seed, k, 5) - .5), y, z + r * .3 * (h3(seed, k, 6) - .5), w, t, dp, _BC[int(h3(seed, k, 7) * 8)], a); y += t; k += 1
    return y


@prop('books_tower', 1.)
def books_tower(p):
    """Column of books that ought to have fallen, 14 wide, 35 high."""
    y = _layers(p, 0, 0, 7, 17, 11); y = _layers(p, 1.4, .4, 6.4, 27, 23, y); _layers(p, .2, -.4, 5.6, 34, 37, y)


@prop('books_tower_b', 1.)
def books_tower_b(p):
    """Two columns propping each other up, 27 wide, 30 high."""
    y = _layers(p, -6, 0, 7, 21, 41); y = _layers(p, -4.8, .6, 6.2, 29, 47, y); _layers(p, 7, 1, 7, 15, 53); book(p, 4.4, 15.2, 0, 13, 2.4, 9.6, NAVY, -22.5)


@prop('books_hill', 1.)
def books_hill(p):
    """The heap in the middle of a bookshop, 40 wide, 34 deep, 22 high."""
    for i, (x, z, h) in enumerate(((0, 0, 21), (-11, 2, 13), (10, -2, 15), (2, 10, 9), (-3, -10, 11), (-14, -8, 6), (14, 8, 5), (-9, 11, 5), (12, -11, 4.6))): _layers(p, x, z, 7, h, 61 + 5 * i)
    with p.at(-16, 0, 6, 'z', 45): book(p, 3, 0, 0, 11, 2.2, 8, LRED, 0)
    with p.at(16, 0, -2, 'z', -45): book(p, -3, 0, 2, 11, 2.2, 8, LGREEN, 0)


@prop('books_open', .6)
def books_open(p):
    """A thick book lying open, reading glasses on it, violet notes in the margin. 22 wide."""
    p.box((-11, 0, -7), (11, .5, 7), leather(LRED))
    def side(d, w, h, s=0):
        for y in range(3, h - 2, 2):
            for x in range(3, w - 3):
                if h3(x + s, y, 1) < .66: d.point((x, y), hx('4a3a2c'))
        for y in range(4, h - 6, 3): d.line([w - 3 if s else 1, y, w - 2 if s else 2, y + 1], fill=hx(VIOLET))
    for s in (-1, 1): p.box((s * .2, .5, -6.4), (s * 10.4, 2.1, 6.4), pages()); p.box((s * .6, 2.1, -6.4), (s * 9.4, 2.7, 6.4), paper(PAPER), art={'up': lambda d, w, h, s=s: side(d, w, h, 40 * (s > 0))})
    for s in (1, 6): p.ring('y', (s, 1), 2.1, .5, 2.7, 3.1, M_GOLD)


def _script_page(seed, ink=VIOLET):
    def f(d, w, h):
        d.rectangle([0, 0, w, h], fill=hx('f6ead0'))
        for y in range(2, h - 1, 2):
            e = w - 2 - int(h3(seed, y, 1) * w * .35)
            for x in range(1, e):
                if h3(x + seed * 31, y, 2) < .6: d.point((x, y), hx(ink))
        if h3(seed, 9, 9) > .55: x, y = int(w * .6), int(h * .5); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=hx('5a2c94'))
    return f


@prop('pages_floor', 1., far=2.)
def pages_floor(p):
    """Leaves of school paper dropped on the floor, written over in violet. 36 wide, flat."""
    for i, (x, z, a) in enumerate(((-10, -6, 22.5), (2, -10, 0), (11, -4, -22.5), (-13, 6, 0), (-2, 3, 45), (8, 7, 22.5), (1, 12, -22.5), (14, -13, 45), (-4, -14, -22.5))):
        p.box((x - 3.6, .02 + i * .05, z - 4.8), (x + 3.6, .1 + i * .05, z + 4.8), paper(PAPER), rot=('y', a), art={'up': _script_page(i + 3)}, faces='up north south east west')


@prop('pages_flight', 1.)
def pages_flight(p):
    """Pages that have left the desk and climb in a curve, 40 wide, 38 high."""
    for i in range(13):
        a = i * .52; r = 17 - i * .62; x, z, y = r * math.cos(a), r * math.sin(a) * .8, 2.5 + i * 2.75; ax = 'xzyxz'[i % 5]; an = (22.5, -22.5, 45, -45, 22.5)[i % 5]
        lo, hi = ((x - 3, y - .05, z - 4), (x + 3, y + .05, z + 4)) if i % 3 else ((x - 3, y - 4, z - .05), (x + 3, y + 4, z + .05))
        p.box(lo, hi, paper(PAPER), rot=(ax, an), art={'up': _script_page(i + 20), 'down': _script_page(i + 40), 'south': _script_page(i + 20), 'north': _script_page(i + 40)})


# ------------------------------------------------------------------ things that belong to somebody
@prop('beards', .8)
def beards(p):
    """Three false beards on wooden heads, a comb and a pot of glue; 30 wide, 13 high."""
    p.box((-15, 0, -4), (15, 1, 5), W_MAHOG)
    for x, c, L in ((-9.6, '4a1c08 8a3a14 b8622c d88a4a', 6), (0, '0d0b10 1d1a22 312c36 4a434e', 5.6), (9.6, '8d8fae b4b6cc d4d5e0 fbfaf6', 5)):
        p.rod('y', (x, 0), 1, 3.4, 1.1, W_PINE, 4); p.ball(x, 7.6, 0, 4, wood('8a5a2c b98247 dcae72 f2d2a0'), 5, 8); B = A.fur(c)
        p.box((x - 3.6, 8.6 - L, 2.4), (x + 3.6, 6.6, 4.8), B); p.box((x - 2.4, 6.6 - L, 2.8), (x + 2.4, 8.6 - L, 4.6), B); p.box((x - 2.8, 6.4, 3.4), (x + 2.8, 7.4, 5), B); [p.box((x + s * 3.4, 5, 0), (x + s * 4.2, 9.4, 3.6), B) for s in (-1, 1)]
    p.rod('y', (-4.8, 3.4), 1, 3, 1.4, flat('b9252f e34b42', gloss=.4), 8); p.box((3.4, 1, 2.4), (7, 1.5, 4), flat('3a2210 7d5430'))


@prop('balloon_bag', 1.)
def balloon_bag(p):
    """A captive balloon packed for travelling: striped silk in folds, net, sand bags, the wicker car upside down. 42 wide, 30 deep, 24 high."""
    S = [cloth(c, 'z', 4., .3) for c in ('5a0c14 a01c26 cf3a34 ee6a4a', '9a5c0c d99414 f5c430 ffe880', '8d8fae d4d5e0 f6f2e4 ffffff', '4a1c4c 74306c a24c8a')]
    for i, (x, y, z, w, h, d_, a) in enumerate(((-8, 0, 0, 26, 6, 24, 0), (-9, 6, -1, 23, 5, 20, 0), (-7, 11, 1, 19, 4, 16, 0), (-12, 14.6, 0, 9, 3.4, 12, 22.5), (-3, 14.4, 2, 8, 3, 10, -22.5), (-20, 0, 7, 8, 4, 10, 45), (3, 0, 12, 13, 3, 7, 0))):
        n = max(2, int(w // 5))
        for k in range(n): x0 = x - w / 2 + w * k / n; p.box((x0, y, z - d_ / 2), (x0 + w / n, y + h + (k % 2) * .5, z + d_ / 2), S[(k + i) % 4], rot=('y', a, (x, y, z)) if a else None)
    W = wicker(WICK); p.box((8, 0, -11), (20, 11, 1), W); p.box((7.4, 0, -11.6), (20.6, 1.4, 1.6), leather(LEATH)); p.box((8.6, 11, -10.4), (19.4, 11.6, .4), wood('3b2415 5f3e20 87602f b08745'))
    for x, z in ((9, -10), (19, -10), (9, 0), (19, 0)): p.box((x - .3, 11, z - .3), (x + .3, 15, z + .3), flat(ROPE))
    for x, z in ((11, 6), (16.4, 5), (13.4, 10)): p.rod('y', (x, z), 0, 4.4, 2.4, cloth('6f4a24 9c7a49 c3a068 dfc79d'), 8); p.rod('y', (x, z), 4.4, 5.6, 1.2, flat(ROPE), 4)


@prop('medal', .8)
def medal(p):
    """An order on a cushion under a glass bell, dust on the glass, on a column. 16 wide, 44 high."""
    W = flat('7486b4 b4b6cc d9dbe6 f4f4f8', mottle=.12); p.box((-8, 0, -8), (8, 2, 8), W); p.box((-6.6, 2, -6.6), (6.6, 3.4, 6.6), W); p.rod('y', (0, 0), 3.4, 21, 4.6, W, 16); p.box((-6.6, 21, -6.6), (6.6, 22.4, 6.6), W); p.box((-7.6, 22.4, -7.6), (7.6, 24.2, 7.6), W)
    p.rod('y', (0, 0), 24.2, 25.2, 7, W_MAHOG, 16); p.box((-5, 25.2, -4), (5, 27.6, 4), cloth(VELVET, 'x', 6)); p.box((-5.4, 25.8, -4.4), (5.4, 26.4, 4.4), M_GOLD)
    for x, z in ((-5, -4), (5, -4), (-5, 4), (5, 4)): p.ball(x, 26.4, z, .8, M_GOLD, 2)
    for i in range(8):
        with p.at(0, 27.9, .4, 'y', i * 22.5): p.box((-.55, 0, -3), (.55, .5, 3), M_GOLD)
    p.rod('y', (0, .4), 28, 28.8, 1.7, flat('5a0c14 bf2430 f58a6c', gloss=.5), 8); p.box((-1.2, 27.7, -4), (1.2, 28, -2.4), flat(BLUEP))
    G = glass(GLASSW); p.rod('y', (0, 0), 25.2, 36, 6.4, G, 16); p.rod('y', (0, 0), 36, 38.4, 5.2, G, 8); p.rod('y', (0, 0), 38.4, 39.8, 3, G, 8); p.ball(0, 40.8, 0, 1, M_GOLD, 3)


@prop('dream_mobile', 1.)
def dream_mobile(p):
    """What people dreamt this week, cut out of tin and hung from two rods: moon, fish, eye, key, ladder, tooth. 38 wide, 30 high; hangs."""
    p.box((-.2, 25, -.2), (.2, 32, .2), flat(ROPE)); p.box((-17, 24.4, -.4), (17, 25.2, .4), M_BRASS); p.box((-.4, 24.4, -12), (.4, 25.2, 12), M_BRASS)
    def cut(x, z, L, w, h, f, axis='z'):
        q = (x, 24.4 - L, z); p.box((x - .12, 24.4 - L, z - .12), (x + .12, 24.4, z + .12), flat(ROPE)); a, b = ((x - w / 2, q[1] - h), (x + w / 2, q[1])) if axis == 'z' else ((q[1] - h, z - w / 2), (q[1], z + w / 2))
        p.plane(axis, z if axis == 'z' else x, a, b, lambda d, W, H: _px(d, W, H, lambda i, j: f((i + .5) / W * 2 - 1, (j + .5) / H * 2 - 1)), d=3)
    G = lambda x, y: 'ffdb4a' if (x + y) % .5 < .25 else 'f3b21c'
    cut(-16, 0, 5, 9, 9, lambda x, y: G(x, y) if x * x + y * y < 1 and (x - .45) ** 2 + (y + .1) ** 2 > .62 else None)
    cut(-8, 0, 12, 8, 5, lambda x, y: ('2478d2' if (x * 5) % 1 < .5 else '4aa8ec') if (x + .15) ** 2 / .6 + y * y < .9 or (x > .5 and abs(y) < (x - .35) * 1.4) else None)
    cut(8, 0, 9, 9, 6, lambda x, y: ('10141c' if x * x * 2.2 + y * y < .16 else '3f7a62' if x * x * 2.2 + y * y < .5 else 'fbfaf6') if x * x + y * y * 1.6 < .95 and abs(y) < 1 - x * x else None)
    cut(16, 0, 4, 5, 10, lambda x, y: G(x, y) if (x * x + (y + .6) ** 2 * 4 < 1 and x * x + (y + .6) ** 2 * 4 > .25) or abs(x) < .18 and y > -.2 or (.4 < y < .55 or .75 < y < .9) and 0 < x < .8 else None)
    cut(0, -11, 7, 5, 11, lambda x, y: 'c49a4c' if abs(abs(x) - .7) < .18 or abs(x) < .7 and (y * 5) % 2 < .4 else None, 'x')
    cut(0, 11, 10, 6, 7, lambda x, y: ('ffffff' if x < .2 else 'd4d5e0') if abs(x) < .8 - .25 * (y > .1) and (y < .15 or abs(x) > .18) and y > -.9 else None, 'x')
    for i, (x, z, L) in enumerate(((-12, 0, 15), (3.6, 0, 16), (12, 0, 17), (0, -5.6, 13), (0, 5.6, 4))): cut(x, z, L, 4, 4, lambda x, y: 'fff3a0' if abs(x * y) < .1 and abs(x) + abs(y) < 1 else None, 'z' if z == 0 else 'x')


@prop('dream_map', 1., d=3)
def dream_map(p):
    """Chart of a night: rooms instead of stars, the way from one to the next in gold. 28 wide, 30 high; its back is a wall."""
    p.box((-15, 0, -.6), (15, 31, 0), W_WALNUT)
    def night(d, w, h):
        _px(d, w, h, lambda x, y: ('1c1440', '251a52', '2c2064', '181038')[int(vn(x / 9., y / 9., 0) * 3.99)])
        for k in range(90): x, y = int(h3(k, 1, 1) * w), int(h3(k, 2, 1) * h); d.point((x, y), hx('fff3c0' if k % 3 else '9ab4f0'))
        P = [(.14, .8), (.3, .6), (.2, .36), (.44, .24), (.6, .42), (.5, .66), (.74, .78), (.86, .5), (.78, .2)]
        Q = [(int(a * w), int(b * h)) for a, b in P]; d.line(Q, fill=hx('d09d50'))
        for i, (x, y) in enumerate(Q):
            c = hx('ffe28a'); d.rectangle([x - 5, y - 4, x + 5, y + 4], fill=hx('3a2a7a'), outline=c); d.rectangle([x - 1, y, x + 1, y + 4], fill=hx('f7c860' if i == 8 else '120c2c')); d.line([x - 6, y - 4, x, y - 8, x + 6, y - 4], fill=c)
        d.ellipse([w - 20, 5, w - 8, 17], fill=hx('fff0b0')); d.ellipse([w - 16, 3, w - 5, 14], fill=hx('251a52'))
    p.box((-13.6, 1.4, 0), (13.6, 29.6, .3), flat('181038 2c2064'), art={'south': night})


# ------------------------------------------------------------------ a household of painted card
CARD = Mat('7a5530 a37a48 c9a068 e2c08a f1d8aa', lambda c: .62 + .1 * (vn(c.W[..., 0] / 5, c.W[..., 1] / 5, c.W[..., 2] / 5, c.s) - .5) - .22 * ((c.i % 2 == 0) & (min(c.w, c.h) <= 2)), form=0)


def _card(p, w, h, z, art, t=.7, strut=True, y=0, x=0):
    """Sheet of cardboard standing up, painted on the south side; strut = the stick that holds it, seen from behind."""
    p.box((x - w / 2, y, z - t), (x + w / 2, y + h, z), CARD, art={'south': art})
    if strut: p.box((x - .7, 0, z - t - 1), (x + .7, h * .72, z - t), W_PINE, rot=('x', 22.5, (x, h * .72, z - t))); p.box((x - 2, y + h * .6, z - t - .3), (x + 2, y + h * .72, z - t), flat('b8a070 e6d8b0'))


def _line(d, pts, c=INK, w=1): d.line([tuple(q) for q in pts], fill=hx(c), width=w)


@prop('card_sofa', 1.)
def card_sofa(p):
    """Sofa: a picture of a sofa, with one sheet bent forward as a seat that nobody should trust. 42 wide, 20 high."""
    def back(d, w, h):
        d.rounded_rectangle([1, 2, w - 2, h - 1], 7, fill=hx('c2436b'), outline=hx(INK)); d.rounded_rectangle([6, 6, w - 7, h - 8], 5, fill=hx('d9668a'), outline=hx('8a2a4a'))
        for x in range(14, w - 8, 12):
            for y in (13, 21): d.point((x + (y == 21) * 6, y), hx(INK)); _line(d, [(x + (y == 21) * 6 - 4, y - 4), (x + (y == 21) * 6 + 4, y + 4)], '8a2a4a')
        for x in (10, w - 14): d.ellipse([x, h - 7, x + 4, h - 1], fill=hx('6e2c1d'))
    _card(p, 42, 19, -4, back)
    def seat(d, w, h): d.rectangle([0, 0, w, h], fill=hx('d9668a')); [_line(d, [(x, 0), (x, h)], '8a2a4a') for x in (w // 3, 2 * w // 3)]; d.rectangle([0, 0, w - 1, h - 1], outline=hx(INK))
    p.box((-18, 7.4, -4), (18, 8, 6), CARD, rot=('x', 22.5, (0, 8, -4)), art={'up': seat}); [p.box((s * 18 - .3, 0, -4), (s * 18 + .3, 7, 5), CARD) for s in (-1, 1)]


@prop('card_piano', 1.)
def card_piano(p):
    """Upright piano with eleven painted keys that all play the same silence. 30 wide, 27 high."""
    def body(d, w, h):
        d.rectangle([1, 1, w - 2, h - 1], fill=hx('5a3322'), outline=hx(INK)); d.rectangle([5, 5, w - 6, 19], fill=hx('7d4a2e'), outline=hx('2a1810')); d.rectangle([5, 36, w - 6, h - 5], fill=hx('6b3f28'), outline=hx('2a1810'))
        d.rectangle([w // 2 - 8, 7, w // 2 + 8, 17], fill=hx('f6ead0')); [_line(d, [(w // 2 - 6, y), (w // 2 + 6, y)], '8a7a5a') for y in (9, 11, 13, 15)]; [d.ellipse([w // 2 - 5 + 4 * k, 9 + (k * 3) % 6, w // 2 - 4 + 4 * k, 10 + (k * 3) % 6], fill=hx(INK)) for k in range(3)]
        for x in (9, w - 13): d.rectangle([x, 9, x + 3, 15], fill=hx('f1e4c8')); d.point((x + 1, 7), hx('f39a34')); d.point((x + 2, 7), hx('fbc824'))
    _card(p, 30, 27, -3, body)
    def keys(d, w, h):
        d.rectangle([0, 0, w, h], fill=hx('fbf5e4'))
        for x in range(0, w, 5): _line(d, [(x, 0), (x, h)], '3a3030'); x % 15 and d.rectangle([x - 1, 0, x + 1, h // 2 + 1], fill=hx(INK))
        d.rectangle([0, 0, w - 1, h - 1], outline=hx(INK))
    p.box((-14, 11.6, -3), (14, 12.2, 3), CARD, art={'up': keys}); [p.box((s * 13 - .3, 0, 2.2), (s * 13 + .3, 11.6, 2.8), CARD) for s in (-1, 1)]


@prop('card_bar', 1.)
def card_bar(p):
    """Shelf of bottles painted on one sheet; the prices are painted too. 34 wide, 24 high."""
    C = ('2f7a2f', 'c87a20', '701818', 'e8d8a0', '2e6fd0', 'd04f8a', '8a4a18')
    def bottles(d, w, h):
        d.rectangle([0, 0, w - 1, h - 1], fill=hx('8a5a34'), outline=hx(INK))
        for r in range(2):
            y = h // 2 - 2 + r * (h // 2) - r; d.rectangle([2, y, w - 3, y + 2], fill=hx('5a3a20'))
            for k in range(8):
                x = 5 + k * 8; c = C[(k * 3 + r * 2) % 7]; t = 11 + (k * 5 + r) % 5; d.rectangle([x, y - t + 4, x + 4, y - 1], fill=hx(c), outline=hx(INK)); d.rectangle([x + 1, y - t, x + 3, y - t + 4], fill=hx(c), outline=hx(INK)); d.rectangle([x + 1, y - 6, x + 3, y - 3], fill=hx('f6ead0'))
    _card(p, 34, 24, 0, bottles)


@prop('card_fish', 1.)
def card_fish(p):
    """Aquarium: blue paper, three fish on wire, sand made of sandpaper. 22 wide, 20 high."""
    def water(d, w, h):
        _px(d, w, h, lambda x, y: ('4aa8ec', '2478d2', '58b4f0')[int(vn(x / 6., y / 3., 1) * 2.99)] if y < h - 6 else ('e6d0a0' if (x + y) % 3 else 'cdb07a')); d.rectangle([0, 0, w - 1, h - 1], outline=hx(INK))
        for x in (6, 34): [_line(d, [(x + (k % 2) * 2, h - 6 - 4 * k), (x + 2 - (k % 2) * 2, h - 10 - 4 * k)], '318040', 2) for k in range(5)]
        for k in range(8): x, y = 14 + (k * 7) % 22, 4 + (k * 5) % 20; d.ellipse([x, y, x + 2, y + 2], outline=hx('d8edfb'))
    _card(p, 22, 16, -3, water, y=4); p.box((-12, 0, -5), (12, 4, 4), CARD); p.box((-11.4, 20, -4), (11.4, 20.6, 1), CARD)
    for x, y, c, e in ((-5, 13, 'e34b42', 'fbc824'), (4, 9, 'fbc824', 'dc9414'), (0, 16.4, 'e67c8e', 'ffffff')):
        p.box((x - .1, y + 1, -.6), (x + .1, 20, -.4), flat(ROPE))
        p.plane('z', -.5, (x - 3, y - 1.6), (x + 3, y + 1.6), lambda d, w, h, c=c, e=e: (d.ellipse([3, 0, w - 1, h - 1], fill=hx(c), outline=hx(INK)), d.polygon([(0, 0), (4, h // 2), (0, h - 1)], fill=hx(e), outline=hx(INK)), d.point((w - 4, 2), hx(INK))), d=3)


@prop('card_palm', 1.)
def card_palm(p):
    """Two flat palms slotted into each other, in a flat pot. 30 wide, 36 high."""
    def palm(d, w, h):
        d.rectangle([w // 2 - 8, h - 14, w // 2 + 8, h - 1], fill=hx('c4562c'), outline=hx(INK)); _line(d, [(w // 2 - 7, h - 9), (w // 2 + 7, h - 9)], 'f0c95c', 2); d.polygon([(w // 2 - 2, h - 14), (w // 2 + 2, h - 14), (w // 2 + 1, 24), (w // 2 - 1, 24)], fill=hx('87602f'), outline=hx(INK))
        for k in range(9):
            a = math.pi * (.04 + .115 * k); L = w * .47; pts = [(w / 2 + math.cos(a) * L * t, 26 - math.sin(a) * L * t * .9 + 13 * t * t) for t in (0, .35, .7, 1)]; _line(d, pts, '1d5a2c', 3); _line(d, pts, '55a852', 1)
            for t in (.4, .55, .7, .85): x, y = w / 2 + math.cos(a) * L * t, 26 - math.sin(a) * L * t * .9 + 13 * t * t; _line(d, [(x, y), (x + 1, y + 5)], '318040')
    p.plane('z', 0, (-15, 0), (15, 36), palm); p.plane('x', 0, (0, -15), (36, 15), palm)


@prop('card_window', 1., d=3)
def card_window(p):
    """A window with a view: sea, ship, sunset, signed by the painter. 24 wide, 22 high; hangs on a wall."""
    def view(d, w, h):
        for y in range(h): d.line([0, y, w, y], fill=hx(('ffcf6a', 'f9a45a', 'ee7a5a', 'c9587a')[min(3, y * 4 // (h * 6 // 10 + 1))] if y < h * .6 else ('2f4d86', '3a5c9a')[y % 3 == 0]))
        d.ellipse([w // 2 - 9, int(h * .6) - 9, w // 2 + 9, int(h * .6) + 9], fill=hx('fff0b0')); d.rectangle([0, int(h * .6) + 1, w, h], fill=hx('2f4d86')); [_line(d, [(w // 2 - 8 + (y * 7) % 9, y), (w // 2 + 4 + (y * 5) % 7, y)], 'ffd98a') for y in range(int(h * .6) + 3, h, 4)]
        d.polygon([(14, int(h * .6)), (30, int(h * .6)), (27, int(h * .6) + 4), (17, int(h * .6) + 4)], fill=hx(INK)); d.polygon([(21, int(h * .6) - 1), (21, int(h * .6) - 14), (29, int(h * .6) - 2)], fill=hx('f6ead0'))
        for x in (0, w // 2 - 1, w - 3): d.rectangle([x, 0, x + 2, h], fill=hx('8a5a34'))
        for y in (0, h // 2 - 1, h - 3): d.rectangle([0, y, w, y + 2], fill=hx('8a5a34'))
        d.rectangle([w - 14, h - 7, w - 5, h - 5], fill=hx('f6ead0'))
    p.box((-12, 0, 0), (12, 22, .5), CARD, art={'south': view})
    for s in (-1, 1): p.box((s * 12, 0, .2), (s * 17.6, 22, .7), flat('b9252f dc4a3e', mottle=.1), rot=('y', s * 22.5, (s * 12, 0, .4)))


@prop('card_bed', 1.)
def card_bed(p):
    """Bed, folded out of one box: the pillow is drawn, so is the sleep. 18 wide, 32 long, 18 high."""
    def quilt(d, w, h):
        d.rectangle([0, 0, w, h], fill=hx('f1e4c8')); d.rounded_rectangle([5, 3, w - 6, 14], 4, fill=hx('ffffff'), outline=hx(INK))
        for x in range(0, w, 9):
            for y in range(20, h, 9): d.rectangle([x, y, x + 8, y + 8], fill=hx(('c2436b', 'f0c24c', '3f7f96', 'd9668a')[(x // 9 + y // 9 * 2) % 4]), outline=hx(INK))
    p.box((-9, 6, -15), (9, 7, 15), CARD, art={'up': quilt}); p.box((-9, 0, -15), (9, 6, -14.4), CARD); p.box((-9, 0, 14.4), (9, 6, 15), CARD); p.box((-9.2, 0, -15), (-8.6, 6, 15), CARD); p.box((8.6, 0, -15), (9.2, 6, 15), CARD)
    p.box((-9, 7, -15.6), (9, 18, -15), CARD, art={'south': lambda d, w, h: (d.rounded_rectangle([1, 1, w - 2, h - 1], 6, fill=hx('8a5a34'), outline=hx(INK)), d.ellipse([w // 2 - 5, 5, w // 2 + 5, 15], fill=hx('ffe28a')), d.ellipse([w // 2 - 2, 4, w // 2 + 8, 14], fill=hx('8a5a34')))})


@prop('card_lamp', 1.)
def card_lamp(p):
    """Chandelier: two cut-out rings with drawn flames, 28 wide, 18 high; hangs."""
    p.box((-.2, 12, -.2), (.2, 20, .2), flat(ROPE))
    def ring(d, w, h):
        d.arc([2, h - 22, w - 3, h - 3], 0, 180, fill=hx('c48a1c'), width=3); d.rectangle([w // 2 - 2, 2, w // 2 + 2, h - 4], fill=hx('edba28'), outline=hx('6b4416'))
        for k in range(5): x = 3 + k * (w - 9) // 4; y = h - 13 + int(9 * math.sin(k / 4 * math.pi)) - 2; d.rectangle([x, y - 6, x + 3, y], fill=hx('fbf5e4'), outline=hx('8a7a5a')); d.polygon([(x + 1, y - 13), (x + 4, y - 7), (x - 1, y - 7)], fill=hx('f39a34')); d.point((x + 1, y - 8), hx('fff3a0'))
    p.plane('z', 0, (-14, 0), (14, 16), ring, light=9); p.plane('x', 0, (0, -14), (16, 14), ring, light=9)


@prop('phono_hen', .8)
def phono_hen(p):
    """Phonograph with its works taken out: straw where the spring was, eggs, the horn on the floor. 30 wide, 20 high. The hen is a real one."""
    W = W_MAHOG; p.box((-10, 0, -9), (10, 1.4, 9), W); [p.box((s * 10, 1.4, -9), (s * 9, 11, 9), W) for s in (-1, 1)]; p.box((-9, 1.4, -9), (9, 11, -8), W); p.box((-9, 1.4, 8), (9, 9, 9), W, art={'south': lambda d, w, h: d.rectangle([4, 3, w - 5, h - 4], outline=hx('d19d35'))})
    H = Mat('7d6420 b89a30 e0c050 f6e890', lambda c: .5 + .5 * (h3(c.i, c.j // 2, c.s) - .5)); p.box((-9, 1.4, -8), (9, 9.4, 8), H); [p.box((x, 8 + (k % 3) * .8, z), (x + 6, 10.4 + (k % 2), z + 1), H, rot=('y', a)) for k, (x, z, a) in enumerate(((-9, 5, 22.5), (2, 6, -22.5), (-3, -8, 0), (4, -6, 45), (-10, -4, 45)))]
    for x, z in ((-3, 4), (0, 5.6), (3.4, 4.4)): p.ball(x, 10.4, z, 1.3, flat('d8b48a f1dcc0 fff4e4'), 3, sy=1.2)
    for k in range(4): p.ring('z', (15, 5), 3 + k * 1.6, .8, 6 + k * 1.6, 7.6 + k * 1.6, flat('a8325c d85a80 f8b5b4', gloss=.3), 8)
    p.ring('x', (4, -13), 3, .5, 11, 12, M_STEEL); p.box((-15, 0, 6), (-12, .8, 11), M_BRASS); p.rod('y', (-13, -4), 0, 1, 2, M_BRASS, 8)


@prop('paper_flower_a', 1.)
def paper_flower_a(p, c=('c2436b', 'e67c8e', 'ffbcc0'), core='fbc824', n=0):
    """Paper flower on a wire, taller than life. 14 wide, 24 high."""
    p.box((-.3, 0, -.3), (.3, 18, .3), flat('2f5c1c 4f8427')); p.box((-4.6, 7, -.1), (0, 9.6, .1), flat('318040 55a852', mottle=.1), rot=('z', -22.5, (0, 7, 0))); p.box((0, 10, -.1), (4.2, 12.4, .1), flat('318040 55a852', mottle=.1), rot=('z', 22.5, (0, 10, 0)))
    for k in range(3):
        r = 6.4 - k * 1.7; m = flat(c[k] + ' ' + c[k], mottle=.02, form=0)
        for a in (0, 45): p.box((-r, 17.6 + k * .7, -r * .5), (r, 17.9 + k * .7, r * .5), m, rot=('y', a + 22.5 * (k % 2), (0, 18, 0)) if a + k % 2 else None); p.box((-r * .5, 17.7 + k * .7, -r), (r * .5, 18 + k * .7, r), m, rot=('y', a + 22.5 * (k % 2), (0, 18, 0)) if a + k % 2 else None)
    p.box((-1.4, 19.8, -1.4), (1.4, 21, 1.4), flat(core + ' ' + core))


prop('paper_flower_b', 1.)(lambda p: paper_flower_a(p, ('2478d2', '4aa8ec', 'd8edfb'), 'ffffff'))
prop('paper_flower_c', 1.)(lambda p: paper_flower_a(p, ('dc9414', 'fbc824', 'fff8a8'), '87602f'))
prop('paper_flower_d', 1.)(lambda p: paper_flower_a(p, ('d4d5e0', 'f4f4f8', 'ffffff'), 'e34b42'))


def build(names=None):
    """Writes the models (all, or the given ids) into the pack; returns {id: (lo, hi)}."""
    out = {}
    for n in names or ALL:
        fn, scale, d, k = ALL[n]; p = Prop(n, d, **k); fn(p); out[n] = p.write()
    return out
