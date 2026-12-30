"""Things that exist only in the Buendia house, modelled and painted with the prop painter of props_a (16 units = 1 metre at scale 1, front to the south).
put(c, x, y, z, name, yaw, scale, on) works like props_a.put; a model is written into the pack (as house_<name>) when it is first used."""
import hashlib
import inspect
import json
import math
import os

import numpy as np

from . import props_a as P
from . import rp
from .props_a import (BANANA, BLUE, BLUEP, BRASS, BREAD, CARAM, CHINA, COPPER, CREAM, EBONY, GOLD, IRON, LBLACK, LEAF, LEATH, LGREEN, LINEN, LRED, MAHOG, NAVY, OAK, PAPER, PINE, PINK, RED, ROPE, ROSE, RUST, SAND, SILVER, SKYB, STEEL,
                      VELLUM, VELVET, WALNUT, WICK, YELP, GLASSW, GLASSG, Mat, china, cloth, flame, flat, fur, glass, h3, hx, leather, metal, paper, pages, sprite, vn, wicker, wood,
                      M_BRASS, M_COPPER, M_GOLD, M_IRON, M_JAPAN, M_OLDBRASS, M_SILVER, M_STEEL, W_EBONY, W_MAHOG, W_OAK, W_PINE, W_WALNUT)

ALL, B = {}, {}


def prop(name, scale=1., d=2, **k):
    def dec(fn): ALL[name] = (fn, scale, d, k); return fn
    return dec


_CACHE = os.path.join(os.path.dirname(rp.PACK), 'house_props.json')              # what is already in the pack: painting two hundred things takes a minute
_known = json.load(open(_CACHE)) if os.path.exists(_CACHE) else {}


def _key(n):
    fn = ALL[n][0]; src = inspect.getsource(FAM[_FROM[n]] if n in _FROM else fn)
    return hashlib.sha1((n + src + str(ALL[n][1:]) + ''.join(inspect.getsource(f) for f in (fabric, _bedding, fern, _doll, _carving, _inlay, _quill))).encode()).hexdigest()


def _build(n):
    k = _key(n)
    if _known.get(n, [0])[0] == k and os.path.exists(os.path.join(rp.NS, 'models', 'item', f'house_{n}.json')): B[n] = tuple(_known[n][1]); return
    _paint(n); _known[n] = [k, [float(q) for q in B[n]]]; t = f'{_CACHE}.{os.getpid()}'
    with open(t, 'w') as f: json.dump(_known, f)
    os.replace(t, _CACHE)


def _paint(n):
    fn, s, d, k = ALL[n]; p = P.Prop('house_' + n, d, **k); fn(p); lo, hi = p.write(); m = np.array([0, (lo[1] + hi[1]) / 2, 0]); B[n] = (*(lo - m), *(hi - m))


def put(c, x, y, z, n, yaw=0, scale=None, on='floor', pitch=0, extra='{view_range:.6f}'):
    """on='floor': stands at height y; 'ceiling': hangs from y; 'wall': back on the wall plane, y = its middle; 'middle'."""
    if n not in B: _build(n)
    s = scale or ALL[n][1]; b = B[n]
    if on == 'floor': y -= b[1] / 16 * s
    if on == 'ceiling': y -= b[4] / 16 * s
    if on == 'wall': q = -b[2] / 16 * s + .005; x -= math.sin(math.radians(yaw)) * q; z += math.cos(math.radians(yaw)) * q
    c.prop(x, y, z, 'house_' + n, s, yaw, pitch, extra)


SHEET = lambda ax='y', dp=.2, fr=4.5: cloth('8f8ea8 b4b4c4 d2d1da e8e6e8 f7f4ee fffdf8', ax, fr, dp, .66)
LACE = Mat(LINEN, lambda c: .86 - .4 * (((c.i // 1 + c.j // 1) % 3 == 0) & ((c.i - c.j) % 3 == 0)), bev=.3)
WAX = flat('c8a878 e8d2a4 fbf0d0 fffbe8', base=.7, mottle=.1)
CLAYPOT = flat('5e2a18 8a4226 b5603a d6845a eab088', base=.5, mottle=.25, scale=3)
CRYSTAL = glass(GLASSW, 70, 235, 150)


# ------------------------------------------------------------------ parlours
@prop('pianola_covered')
def pianola_covered(p):
    """The pianola under its white sheet; one corner is lifted, five keys and a pedal show, two screws lie on the floor."""
    S = SHEET()
    p.box((-11.2, 0, -4.8), (11.2, 18, 3), W_MAHOG); p.box((-11.2, 8.8, 2), (11.2, 11, 8), W_MAHOG)
    p.box((-10.4, 11, 3.2), (10.4, 11.5, 7.8), Mat('8d8fae d4d5e0 ffffff', lambda c: np.where(c.i % 3 == 2, .1, .95), bev=0))
    for k in range(5): p.box((-10 + k * 1.5 + .9, 11.4, 3.2), (-10 + k * 1.5 + 1.5, 12, 5.8), W_EBONY)
    p.box((-12, 26.4, -5.6), (12, 27.4, 4), S); p.box((-12.2, 1.2, -5.8), (12.2, 26.8, -4.6), S)
    p.box((-12.4, 8, -5.4), (-11.2, 27, 3.6), S); p.box((11.2, .8, -5.4), (12.4, 27, 4), S)
    p.box((-4.6, 11.6, 3.4), (12.2, 26.8, 4.6), S); p.box((-12.2, 14.5, 3.2), (-4.4, 26.8, 4.4), S)                                 # front fall, one corner turned up
    p.box((-4.6, 11.4, 4.2), (12.4, 12.6, 9.2), S); p.box((-4.4, .4, 8.4), (12.6, 12.2, 9.6), S); p.box((11.4, .4, 3.8), (12.8, 12, 9.4), S)
    for k, x in enumerate((-2.6, 1.2, 4.6, 8.4, 11)): p.box((x - .9, .3, 9.2), (x + .9, 11.6 - k % 2, 10.2), S)
    p.box((-12.8, 13.6, 2.8), (-5.4, 16.4, 5.4), S, rot=('z', -22.5)); p.box((-6.4, 9.4, 4.4), (-4, 14, 7.2), S, rot=('z', 22.5))
    for x in (-10, -7): p.box((x - .9, .6, 3), (x + .9, 1.4, 6.8), M_BRASS)
    p.cube(-11.6, 0, 9, .8, .5, .8, M_BRASS); p.cube(-9.6, 0, 11, .5, 1.6, .5, M_STEEL, rot=('z', 90)); p.box((-15, 0, 7), (-14, .4, 11), M_STEEL, rot=('y', 22.5)); p.box((-15.1, 0, 10.6), (-13.9, .9, 14), wood(RED), rot=('y', 22.5))


@prop('vitrine')
def vitrine(p):
    """Glass cabinet with Bohemian crystal: cut goblets, a ruby decanter, a blue bowl, china of the Indies Company."""
    F = W_MAHOG
    p.box((-9.5, 0, -5.5), (9.5, 7, 5), F, art={'south': _inlay}); p.box((-10, 6.6, -6), (10, 7.6, 5.6), F); p.box((-9.2, 7.6, -5.6), (9.2, 30, -4.8), wood(EBONY, base=.4))
    for s in (1, -1):
        p.box((s * 8.6, 7.6, -5.4), (s * 9.6, 30, -4), F); p.box((s * 8.6, 7.6, 3.8), (s * 9.6, 30, 5), F); p.box((s * 9.2, 8, -4), (s * 9.35, 30, 3.8), glass(GLASSW, 40, 180, 90)); p.cube(s * 8.6, 0, 4.4, 1.4, 1.2, 1.4, M_BRASS)
    for y in (14.6, 21.8): p.box((-8.8, y, -4.8), (8.8, y + .5, 3.6), CRYSTAL)
    p.box((-9.9, 30, -6), (9.9, 31.4, 5.6), F); p.box((-7, 31.4, -5), (7, 32.6, 3.6), F); p.box((-3, 32.6, -4), (3, 34.4, 2), F, art={'south': _inlay}); p.box((-.4, 8, 4), (.4, 30, 4.8), F)
    p.box((-8.6, 8, 4.3), (-.4, 30, 4.45), glass(GLASSW, 26, 170, 80)); p.box((.4, 8, 4.3), (8.6, 30, 4.45), glass(GLASSW, 26, 170, 80)); p.cube(1, 18, 4.9, .7, 1.2, .5, M_GOLD)
    def goblet(x, y, z, r, h=4.4): G = glass(r, 120, 245, 190); p.lathe(x, z, [(y, y + .3, 1.1), (y + .3, y + h * .45, .3), (y + h * .45, y + h * .6, .9), (y + h * .6, y + h, 1.25)], G)
    RUB, COB, AMB = '7a0a1c c01a34 f0506a ffc0c8', '0e2a7a 2458c8 6a9cf0 d0e4ff', 'a45c0c e09a2a ffd06a fff4d0'
    for i, r in enumerate((RUB, RUB, GLASSW, GLASSW, AMB)): goblet(-6.8 + i * 3.3, 22.3, -1.6 + (i % 2) * 2, r, 5)
    for i in range(6): goblet(-7 + i * 2.8, 15.1, -2.2 + (i % 2) * 3, GLASSW if i % 3 else COB, 4.6)
    G = glass(RUB, 150, 250, 210); p.lathe(-4.4, -.4, [(7.7, 8.4, 2.4), (8.4, 11, 2.6), (11, 12.2, 1.6), (12.2, 13.8, .7)], G); p.ball(-4.4, 14.1, -.4, .8, CRYSTAL, 3)
    p.lathe(1, -.6, [(7.7, 8.2, 1.4), (8.2, 9.4, 2.4), (9.4, 10.4, 3.2)], glass(COB, 150, 250, 210)); M = china(CHINA, BLUE, lambda c: ((c.i + c.j) % 4 == 0) * .8)
    p.lathe(6, -.8, [(7.7, 8.6, 1.2), (8.6, 11, 2.2), (11, 12.4, 1.5), (12.4, 13.2, 1)], M)


def _inlay(d, w, h):
    """A pale line and a small rosette let into the wood."""
    c = hx('d9a45c'); x, y = w // 2, h // 2
    if h > 7: d.rectangle((2, 2, w - 3, h - 3), outline=c)
    for a, b in ((0, 0), (-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (1, -1), (-1, 1)): d.point((x + a, y + b), c)
    for s in (-1, 1): d.line((x + s * 4, y, x + s * min(9, w // 2 - 4), y), fill=c); d.point((x + s * 6, y - 1), c); d.point((x + s * 7, y + 1), c)


@prop('console', .95)
def console(p):
    """Half-round console on three curved legs with a marble top and a lace runner."""
    F = W_MAHOG; M = flat('a89c90 cfc6ba ebe4da fbf8f2', base=.72, mottle=.35, scale=3.4)
    p.box((-9, 14, -5), (9, 15.2, 3), M); p.box((-7, 14, 3), (7, 15.2, 5.4), M); p.box((-8.2, 11.6, -5), (8.2, 14, 2.4), F); p.box((-6.2, 11.6, 2.4), (6.2, 14, 4.6), F, art={'south': _inlay})
    for x, z in ((-7.6, 1.4), (7.6, 1.4), (-4.6, 3.8), (4.6, 3.8)): p.cube(x, 6, z, 1.6, 5.8, 1.6, F); p.cube(x * .93, 1, z - .4, 1.1, 5, 1.1, F); p.cube(x * 1.02, 0, z + .2, 1.8, 1.2, 1.8, F)
    p.box((-6, 3, -4), (6, 3.8, 3), F); p.box((-5, 15.2, -5), (5, 15.4, 5.6), LACE); p.box((-5, 12, 5.5), (5, 15.3, 5.7), LACE)


@prop('ribbon', .5)
def ribbon(p):
    """Black mourning bow with two long ends."""
    M = cloth('06060a 14141c 262632 44445a', 'y', 2, .3, .5)
    for s in (1, -1): p.box((s * .6, -1.6, 0), (s * 6, 2, 1.4), M, rot=('z', s * 22.5)); p.box((s * .3, -12, .1), (s * 2.6, -.4, .8), M, rot=('z', s * 22.5, (0, 0, 0)))
    p.box((-1.2, -1.2, 0), (1.2, 1.2, 2), M)


@prop('pedestal_vase')
def pedestal_vase(p):
    """Turned column with an Indies Company vase and dried flowers."""
    p.cube(0, 0, 0, 7, 1.4, 7, W_EBONY); p.lathe(0, 0, [(1.4, 2.6, 2.8), (2.6, 11, 1.7), (11, 12, 2.4), (12, 13.2, 3.6)], W_EBONY, 8)
    V = china(CHINA, BLUE, lambda c: (vn(c.W[..., 0] * .9, c.W[..., 1] * .8, c.W[..., 2] * .9, 5) > .56) * .7); p.lathe(0, 0, [(13.2, 14, 1.6), (14, 16, 2.4), (16, 19, 3.1), (19, 21, 2.3), (21, 22.6, 1.4), (22.6, 23.4, 1.9)], V)
    for i in range(9):
        a = i * 2.4; r = 1.2 + (i % 3) * 1.3; x, z = r * math.cos(a), r * math.sin(a); h = 28 + (i * 7) % 5; p.cube(x * .5, 23, z * .5, .3, h - 23, .3, flat(LEAF)); p.ball(x, h, z, 1.3, flat((ROSE, SAND, VELVET)[i % 3], mottle=.4, scale=1), 3, 4)


# ------------------------------------------------------------------ furniture in many colours: put(w, x, y, z, 'bed_iron:blue:quilt')
C = dict(red=VELVET, wine='1c0814 3c1022 641a30 8c2c40 b0505a d48a86', green='0e2414 1c4024 2e6036 4c8450 7cac72 b4d4a0', blue=NAVY, sky=SKYB, rose=ROSE, white=LINEN, cream=CREAM, ochre='5e3a10 8a5a1a b88028 dca848 f0cc7c fbe8b4',
         violet='2a1030 4a1c4c 74306c a24c8a cf80ac ecb8d2', black='0a0910 16141e 262430 3c3a48 5c5a6c 8a889c', grey='3a3c46 5a5e6a 828896 acb2bc d2d6dc f0f2f4', mint='3c6a5c 5e9280 8ab8a2 b4d8c4 d8eee0 f4fcf6', brown='2c140c 4c2414 723a1e 98562c bd7a42 dda468',
         teal='0a2c30 124a4e 1e7074 3a9a98 74c4ba b8e6da', lilac='4a3a66 6e5a92 9680ba bca8d8 dccef0 f6eefe', sand=SAND, gold=GOLD)
WOODS = dict(mahog=MAHOG, walnut=WALNUT, oak=OAK, pine=PINE, ebony=EBONY, white='8a8478 b4aea2 d6d1c6 ebe7de f7f4ee ffffff')
FAM, _FROM = {}, {}


def fam(fn): FAM[fn.__name__] = fn; return fn


def _family(n):
    k, *a = n.split(':'); m = n.replace(':', '_'); _FROM[m] = k; ALL.setdefault(m, (lambda p: FAM[k](p, *a), getattr(FAM[k], 'scale', 1.), getattr(FAM[k], 'd', 2), {})); return m


_put0 = put


def put(c, x, y, z, n, yaw=0, scale=None, on='floor', pitch=0, extra='{view_range:.6f}'):
    """on='floor': stands at height y; 'ceiling': hangs from y; 'wall': back on the wall plane, y = its middle; 'middle'.  Names with colons are families: 'bed_iron:blue:quilt'."""
    m = _family(n) if ':' in n or n in FAM else n; _put0(c, x, y, z, m, yaw, scale, on, pitch, extra)
    if on == 'ceiling': HANG.append((x, y, z))
    if on == 'floor' and c.w.tag == 'house' and n.split(':')[0] in SOLID: _solid(c, x, y, z, B[m], scale or ALL[m][1], yaw)


SOLID = set('settee armchair vitrine console sideboard wardrobe dresser bookcase bed_iron bed_wood bed_canopy cot lab_table gold_bench drawers throne plane_desk modern_trunk doll_house twin_cradle potrack queen_dress palm_work party_table '
            'tinajero hallstand wine_rack athanor candy_rack chopping rotten_case rotten_table lead_box saint pianola_covered cart_tea trunk soldier_cot dress_form shrine_ tea_table round_table scholar_table kneeler etagere palm_pot pedestal_vase cradle_walks'.split())


def _solid(c, x, y, z, b, s, yaw):
    """Invisible solid cells wherever a piece of furniture fills more than half of a cell."""
    a = math.radians(yaw); P_ = [(x + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a)) for u in (b[0] / 16 * s, b[3] / 16 * s) for v in (b[2] / 16 * s, b[5] / 16 * s)]
    x0, x1, z0, z1 = min(p[0] for p in P_), max(p[0] for p in P_), min(p[1] for p in P_), max(p[1] for p in P_); h = (b[4] - b[1]) / 16 * s
    if yaw % 90: m = .17 * min(x1 - x0, z1 - z0); x0, x1, z0, z1 = x0 + m, x1 - m, z0 + m, z1 - m                  # a turned piece fills less than its box
    for i in range(math.floor(x0), math.ceil(x1)):
        for k in range(math.floor(z0), math.ceil(z1)):
            if (min(x1, i + 1) - max(x0, i)) * (min(z1, k + 1) - max(z0, k)) < .5 or (i, k) in FREE: continue
            for q in range(max(1, min(2, round(h)))):
                if c.is_air(i, math.floor(y + .01) + q, k): c.set(i, math.floor(y + .01) + q, k, 'barrier')


HANG = []                                      # tops of everything that hangs: the ceilings let a rope down to it
FREE = set()                                   # cells that must stay open whatever stands there (the thread of blood)


def bar(c, x0, z0, x1, z1, y, y1=None):
    """Invisible solid cells inside a piece of furniture, so that nobody walks through it."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for yy in range(y, (y1 or y) + 1):
                if c.is_air(x, yy, z): c.set(x, yy, z, 'barrier')


def fabric(col, pat='plain', col2='white', fold='y', dp=.1):
    """Cloth of colour col with a woven or printed pattern in col2."""
    A, D = C[col], C[col2]; base = cloth(A, fold, 6, dp, .55)
    def fn(c):
        lev = base.fn(c); i, j = c.i + c.oi, c.j + c.oj; m = np.zeros(lev.shape, bool)
        if pat == 'stripe': m = (i % 8 < 2) | (i % 8 == 4)
        if pat == 'check': m = ((i // 4 + j // 4) % 2 == 0)
        if pat == 'lattice': m = ((i + j) % 10 == 0) | ((i - j) % 10 == 0)
        if pat == 'sprig': u, v = i % 9, (j + (i // 9 % 2) * 4) % 9; m = (np.abs(u - 4) + np.abs(v - 4) < 2)
        if pat == 'brocade': u, v = np.abs(i % 14 - 6.5), np.abs((j + (i // 14 % 2) * 7) % 14 - 6.5); m = (np.abs(u + v - 5) < 1) | (u + v < 2)
        if pat == 'knit': m = (np.abs(i % 12 - 5.5) + np.abs(j % 12 - 5.5)) % 6 < 1.2
        if pat == 'quilt':
            a, b = i // 7, j // 7; h = h3(a, b, 0, 77); e = (i % 7 == 0) | (j % 7 == 0); keys = [A, D, C['cream'], C['sky'], C['rose'], C['ochre']]; k = (h * 6).astype(int); dot = (i % 7 == 3) & (j % 7 == 3); return np.where(e, .3, lev + .16 * dot), k
        return np.where(m, .66 + (lev - .55) * .6, lev), m.astype(int)
    return Mat([A, D] + ([C['cream'], C['sky'], C['rose'], C['ochre']] if pat == 'quilt' else []), fn, bev=.6, form=.2)


def _bedding(p, w, l, y, col, pat, pillows=1, open_=False, col2='white'):
    """Mattress, sheet, blanket and pillows on a frame w x l, the head at -z.  y = top of the slats."""
    x = w / 2; z0, z1 = -l / 2, l / 2; Q = fabric(col, pat, col2); Wt = SHEET('x', .14, 7); T = Mat('b0a898 dcd6c8 f4f0e6 8a9ab8', lambda c: .75 - .25 * (c.i % 5 == 0), bev=.4)
    p.box((-x + .5, y, z0 + .6), (x - .5, y + 3.4, z1 - .6), T); p.box((-x + .2, y + 3, z0 + .5), (x - .2, y + 4, z1 - .4), Wt)
    if open_: p.box((-x - .2, y + 1, z0 + l * .52), (x + .2, y + 4.7, z1 - .3), Q); p.box((-x * .1, y + 4.4, z0 + l * .33), (x + .1, y + 5.6, z0 + l * .56), Q, rot=('y', 22.5)); p.box((-x - .1, y + 4.5, z0 + l * .47), (x * .3, y + 5.5, z0 + l * .6), Q)
    else: p.box((-x - .3, y - .6, z0 + l * .33), (x + .3, y + 4.7, z1 - .2), Q); p.box((-x - .35, y + .4, z0 + l * .29), (x + .35, y + 5, z0 + l * .37), Wt)
    pw = (w - 2) / pillows
    for k in range(pillows):
        a = -x + 1 + k * pw; p.box((a + .5, y + 3.8, z0 + 1), (a + pw - .5, y + 6.2, z0 + 7.4), Wt); p.box((a + 1.2, y + 5.8, z0 + 1.8), (a + pw - 1.2, y + 6.8, z0 + 6.6), Wt)


@fam
def bed_iron(p, col='blue', pat='plain', state='made', metal_='iron', w='16'):
    """Single bed of black (or white) iron with scrolls, 1 x 2 m, head at the back."""
    w = float(w); I = {'iron': M_IRON, 'white': flat('8a8a92 b8bac0 dcdee2 f4f5f6 ffffff'), 'brass': M_BRASS}[metal_]; x = w / 2; _bedding(p, w - .6, 31, 6, col, pat, 1 if w < 20 else 2, state == 'open')
    for z, h in ((-16, 20), (15.6, 14)):
        for s in (1, -1): p.rod('y', (s * x, z), 0, h, .55, I); p.ball(s * x, h + .9, z, 1, M_BRASS, 3)
        p.box((-x, 6, z - .4), (x, 7, z + .4), I); p.box((-x, h - 3.6, z - .4), (x, h - 2.8, z + .4), I); p.box((-x * .55, h - .4, z - .4), (x * .55, h + .4, z + .4), I)
        for s in (1, -1): p.box((s * x * .52, h - 1.4, z - .35), (s * x * .98, h - .6, z + .35), I, rot=('z', -s * 22.5))
        n = 5 if w < 20 else 9
        for k in range(n): u = -x + (k + 1) * w / (n + 1); p.rod('y', (u, z), 7, h - (3 if abs(k - n // 2) > 1 else .2), .3, I)
        p.ring('z', (0, h - 6), 2.1, .5, z - .5, z + .5, I)
    for s in (1, -1): p.box((s * x - .4, 5, -16), (s * x + .4, 6.4, 15.6), I)


@fam
def bed_wood(p, col='red', pat='plain', wd='walnut', state='made', w='17'):
    """Carved wooden bed; w 17 = single, 28 = double."""
    w = float(w); F = wood(WOODS[wd]); x = w / 2; _bedding(p, w - 1, 31, 7, col, pat, 1 if w < 22 else 2, state == 'open')
    for z, h in ((-16.4, 21), (15.8, 12.4)):
        for s in (1, -1): p.lathe(s * x, z, [(0, 2, 1.1), (2, h - 1, .95), (h - 1, h, 1.2), (h, h + 1.6, .8)], F, 4)
        p.box((-x, 5, z - .5), (x, h - 3, z + .5), F, art={'south': _carving, 'north': _carving}); p.box((-x * .8, h - 3, z - .6), (x * .8, h - 1, z + .6), F); p.box((-x * .45, h - 1, z - .6), (x * .45, h + .8, z + .6), F); p.box((-x * .16, h + .8, z - .6), (x * .16, h + 2, z + .6), F)
    for s in (1, -1): p.box((s * x - .6, 4.6, -16), (s * x + .6, 8, 15.6), F)


def _carving(d, w, h):
    """Carved panel: sunk field, scrolls round a flower."""
    dk, lt = hx('000000', 70), hx('ffd9a0', 80); x, y = w // 2, h // 2
    if h > 9 and w > 9: d.rectangle((3, 2, w - 4, h - 3), outline=dk); d.rectangle((4, 3, w - 3, h - 2), outline=lt)
    for s in (-1, 1):
        for r, k in ((3, 4), (2, 10), (3, 16)):
            if w // 2 - k - r > 5: d.arc((x + s * k - r, y - r, x + s * k + r, y + r), 0 if s > 0 else 180, 300 if s > 0 else 480, fill=lt); d.arc((x + s * k - r + 1, y - r + 1, x + s * k + r + 1, y + r + 1), 0 if s > 0 else 180, 300 if s > 0 else 480, fill=dk)
    d.ellipse((x - 2, y - 2, x + 2, y + 2), outline=lt)


@fam
def bed_canopy(p, col='red', pat='brocade', drape='white', wd='mahog', col2='gold'):
    """Four-poster 1.8 x 2.1 m under a cloth sky, curtains gathered at the posts."""
    F, D = wood(WOODS[wd]), cloth(C[drape], 'y', 3.4, .3, .58); x, z = 14, 16.4; _bedding(p, 27, 32, 8, col, pat, 2, False, col2)
    p.box((-14, 5, -17), (14, 22, -16), F, art={'south': _carving}); p.box((-9, 22, -17), (9, 25, -16), F, art={'south': _carving}); p.box((-4, 25, -17), (4, 27, -16), F); p.box((-14, 5, 16), (14, 11, 17), F, art={'south': _carving})
    for s in (1, -1): p.box((s * 14 - .6, 5, -16.4), (s * 14 + .6, 8.6, 16.4), F)
    for sx in (1, -1):
        for sz in (1, -1):
            p.lathe(sx * x, sz * z, [(0, 3, 1.3), (3, 9, 1), (9, 11, 1.4), (11, 42, .75), (42, 43, 1.2)], F, 4)
            a, b = (1.2, 4.2) if sz > 0 else (1.2, 3); p.box((sx * x - 1.4, 2, sz * z - (b if sz > 0 else -.4)), (sx * x + 1.4, 41, sz * z + (.4 if sz > 0 else b)), D); p.box((sx * x - 1.7, 17, sz * z - (b + .3 if sz > 0 else -.2)), (sx * x + 1.7, 18.6, sz * z + (.7 if sz > 0 else b + .3)), fabric(col, 'plain'))
    p.box((-15.4, 42.6, -17.8), (15.4, 44, 17.8), F); p.box((-15, 44, -17.4), (15, 44.6, 17.4), D)
    V = fabric(col, 'plain'); val = lambda a, b: p.box(a, b, V)
    for s in (1, -1): val((-15.6, 38.6, s * 17.8), (15.6, 43, s * 18.4)); val((s * 15.4, 38.6, -17.8), (s * 16, 43, 17.8))
    for i in range(8): u = -13.6 + i * 3.9; p.box((u - 1.2, 37.4, 18), (u + 1.2, 38.8, 18.5), V); p.box((u - .35, 36.6, 18), (u + .35, 37.5, 18.5), M_GOLD)


@fam
def cot(p, col='grey', n='0'):
    """Folding canvas bed of the schoolgirls, blanket folded, a missal on the pillow."""
    F = W_OAK; Cn = cloth('8a7f62 b4a988 d2c9a8 ece5cc f8f4e4', 'z', 9, .12, .62)
    for s in (1, -1): p.box((s * 6.6, 6.4, -15.6), (s * 7.6, 7.6, 15.6), F)
    p.box((-6.7, 6.2, -15), (6.7, 7, 15), Cn)
    for z in (-11, 0, 11):
        for s in (1, -1): p.box((-7.4, 2.8, z - .5 + s * .5), (7.4, 3.8, z + .5 + s * .5), F, rot=('z', s * 22.5))
        for s in (1, -1): p.cube(s * 6.6, 0, z, 1, 1.4, 2, F)
    p.box((-5.6, 7, -14.4), (5.6, 9, -8.6), SHEET('x', .12)); p.box((-6.8, 6.9, -6.6), (6.8, 7.8, 14.4), SHEET('x', .1)); p.box((-6.2, 7.8, 5.6), (6.2, 10.2, 13.6), fabric(col, 'stripe'))
    if n in '02': p.box((-2, 9, -13), (1.6, 9.8, -9.8), leather(LBLACK), art={'up': lambda d, w, h: (d.line((w // 2, 1, w // 2, h - 2), fill=hx('d19d35')), d.line((2, h // 3, w - 3, h // 3), fill=hx('d19d35')))}, rot=('y', 22.5))
    if n in '13': p.cube(1, 10.2, 9, 5, 2.4, 5, cloth(C['white'], 'y', 3)); p.rod('y', (-3, 9), 10.2, 10.6, 3, wicker(WICK), 8); p.rod('y', (-3, 9), 10.6, 12, 1.7, wicker(WICK), 8); p.rod('y', (-3, 9), 10.6, 11.2, 1.8, flat(NAVY), 8)


@fam
def armchair(p, col='red', pat='plain', wd='mahog', col2='gold'):
    """Upholstered Viennese armchair with a carved crest."""
    F, U = wood(WOODS[wd]), fabric(col, pat, col2); 
    for s in (1, -1):
        p.box((s * 5.4, 0, 4.4), (s * 6.8, 6, 5.8), F); p.box((s * 5.4, 0, -6), (s * 6.8, 6, -4.8), F); p.box((s * 5.6, 6, -5.4), (s * 7, 11.4, 5), U); p.box((s * 5.4, 11.4, -5.6), (s * 7.2, 12.4, 5.4), F); p.cube(s * 6.3, 10.6, 5.2, 1.6, 2.6, 1.4, F)
    p.box((-6.6, 5, -6), (6.6, 7, 5.8), F); p.box((-5.8, 7, -4.6), (5.8, 9.6, 6), U)
    with p.at(0, 8, -5, 'x', -11.25 * 0): p.box((-5.8, 0, -1.2), (5.8, 11, .8), U); p.box((-6.4, 10.4, -1.6), (6.4, 12, 1), F); p.box((-3.6, 12, -1.4), (3.6, 13.6, .8), F); p.box((-1.2, 13.6, -1.2), (1.2, 14.6, .6), F)
    for x in (-3, 0, 3): p.cube(x, 14 if x else 15.6, -4.1, .7, .7, .4, flat(C[col], base=.25))
    p.box((-2.6, 12.4, -4.2), (2.6, 17, -3.9), LACE)


@fam
def settee(p, col='red', pat='plain', wd='mahog', col2='gold'):
    """Settee for three with a triple back, bolsters and two cushions."""
    F, U = wood(WOODS[wd]), fabric(col, pat, col2)
    for x in (-19, -7, 7, 19): p.cube(x, 0, 5, 1.5, 5.4, 1.5, F); p.cube(x, 0, -5, 1.4, 5.4, 1.4, F)
    p.box((-20.4, 5, -6), (20.4, 7, 6), F); p.box((-19, 7, -4.6), (19, 9.8, 6.2), U)
    for a, b, h in ((-19.6, -7.4, 18.4), (-7, 7, 21), (7.4, 19.6, 18.4)): p.box((a, 8.6, -6.4), (b, h, -4.4), U); p.box((a - .4, h, -6.8), (b + .4, h + 1.5, -4), F); m = (a + b) / 2; p.box((m - 2.6, h + 1.5, -6.6), (m + 2.6, h + 2.7, -4.4), F, art={'south': lambda d, w, hh: d.ellipse((w // 2 - 2, 0, w // 2 + 2, hh), outline=hx('e8b868'))})
    for s in (1, -1): p.box((s * 18.8, 7, -5.6), (s * 20.6, 12.4, 5.6), U); p.box((s * 18.6, 12.4, -5.8), (s * 21, 13.4, 6), F); p.rod('z', (s * 17, 11.2), -4.2, 5.6, 1.5, fabric(col2 if col2 != 'gold' else 'cream', 'stripe', col), 8)
    p.box((-13.6, 9.8, -4), (-8, 15, -2), fabric('cream', 'sprig', col), rot=('z', 22.5)); p.box((9, 9.8, -3.8), (14, 14.6, -1.8), fabric('ochre', 'lattice', 'wine'), rot=('z', -22.5))
    for x in (-13.5, 0, 13.5): p.box((x - 3, 15.4 if x else 17.6, -4.4), (x + 3, 18.4 if x else 21, -4.2), LACE)


@fam
def tea_table(p, kind='coffee', wd='mahog'):
    """Low round table with a marble top."""
    F = wood(WOODS[wd]); M = flat('a89c90 cfc6ba ebe4da fbf8f2', base=.72, mottle=.35, scale=3.4); p.rod('y', (0, 0), 8.4, 9.6, 9, M, 16); p.rod('y', (0, 0), 7.4, 8.4, 8, F, 16); p.lathe(0, 0, [(2, 3.6, 2.4), (3.6, 7.4, 1.3)], F, 8)
    for a in range(3):
        with p.at(axis='y', angle=a * 112.5 + 22.5): p.box((-.8, 0, 0), (.8, 2.4, 7), F); p.cube(0, 0, 7, 1.8, 1.6, 1.8, F)
    if kind == 'coffee':
        W = china(CHINA, BLUE, lambda c: ((c.j % 4 == 1) & (c.i % 3 != 0)) * .8); p.rod('y', (0, 0), 9.6, 9.8, 5.6, LACE, 8); p.lathe(-2, -1.4, [(9.8, 10.4, 1.3), (10.4, 13, 2), (13, 14, 1.4), (14, 14.6, .5)], W); p.box((-4.8, 11.4, -1.8), (-3.6, 12.2, -1), W, rot=('z', -22.5)); p.box((.1, 10.8, -1.6), (.9, 13, -1.2), W)
        for x, z in ((3.4, 2.4), (-3, 4), (4.4, -2.6)): p.rod('y', (x, z), 9.7, 10, 1.6, W, 8); p.rod('y', (x, z), 10, 11.3, .95, W, 8); p.rod('y', (x, z), 11.25, 11.32, .7, flat('2a1208 4a2410'), 8, caps='hi')
    if kind == 'album': p.box((-5, 9.6, -3.4), (1.6, 11, 4), leather(LRED, 'd19d35'), rot=('y', 22.5)); p.lathe(4, -2.4, [(9.6, 10.6, 1), (10.6, 13, 1.7), (13, 14.6, .8)], glass(GLASSG, 90, 230, 150)); [p.ball(4 + math.cos(i * 1.3) * 1.6, 16.4 + i % 3, -2.4 + math.sin(i * 1.3) * 1.6, 1.1, flat((ROSE, SAND, C['violet'])[i % 3]), 3, 4) for i in range(6)]
    if kind == 'fan': p.box((-4, 9.6, -2), (3, 9.9, 3), cloth(C['violet'])); p.lathe(2, -3, [(9.6, 10, 1.4), (10, 12.6, .5), (12.6, 13.4, 1.6)], M_SILVER)


@fam
def round_table(p, col='white', pat='plain', kind='lamp'):
    """Round table with a cloth down to the floor and a crocheted top."""
    U = fabric(col, pat, 'white' if col != 'white' else 'sky'); p.rod('y', (0, 0), .3, 12, 7.4, U, 8); p.rod('y', (0, 0), 11.6, 12.4, 7.8, U, 8); p.rod('y', (0, 0), 12.4, 12.6, 5.6, LACE, 8)
    for i in range(8):
        a = i * math.pi / 4 + .2; p.cube(7.3 * math.cos(a), .2, 7.3 * math.sin(a), 1.2, 10.8, 1.2, U)
    if kind == 'books': p.box((-4, 12.6, -3), (2, 14, 1.4), leather(LGREEN)); p.box((-3.6, 14, -2.6), (1.8, 15, 1.2), leather(LRED), rot=('y', 22.5)); p.rod('y', (3.6, 2.6), 12.6, 13.8, 1.1, M_OLDBRASS)


@fam
def nightstand(p, thing='candle', wd='walnut'):
    """Bedside table, .55 m wide, with a drawer; thing: candle, pills, bible, water, none."""
    F = wood(WOODS[wd]); p.box((-4.6, 10, -4), (4.6, 11, 4), F); p.box((-4, 6.6, -3.6), (4, 10, 3.4), F); p.box((-3.2, 7.2, 3.4), (3.2, 9.6, 3.8), F); p.cube(0, 8.1, 4, .7, .7, .6, M_BRASS)
    for x in (-3.5, 3.5):
        for z in (-3.1, 2.9): p.cube(x, 0, z, 1, 6.6, 1, F)
    p.box((-3.6, 2.4, -3.2), (3.6, 3, 3), F)
    if thing == 'candle': p.lathe(-1.4, -.6, [(11, 11.5, 1.8), (11.5, 12, .6)], M_BRASS); p.rod('y', (-1.4, -.6), 12, 15, .55, WAX); flame(p, -1.4, 15.2, -.6); p.box((.8, 11, .4), (3.6, 11.4, 3), paper(PAPER))
    if thing == 'bible': p.box((-2.6, 11, -2), (2.4, 12.6, 2.6), leather(LBLACK, 'd19d35')); p.box((-.3, 12.6, -1), (.3, 12.8, 2), M_GOLD); p.box((-1.4, 12.6, -.2), (1.2, 12.8, .4), M_GOLD); p.ring('y', (3.2, -2.4), 1, .3, 11, 11.3, W_EBONY)
    if thing == 'water': p.lathe(-1.6, -.4, [(11, 11.6, 1.5), (11.6, 14.4, 1.7), (14.4, 16, .7)], glass(GLASSW, 80, 235, 150)); p.rod('y', (1.9, .8), 11, 13.2, .9, CRYSTAL, 8)
    if thing == 'pills': [p.lathe(x, z, [(11, 13 + k % 2, .8), (13 + k % 2, 13.8 + k % 2, .4)], glass(r, 160, 250, 210)) for k, (x, z, r) in enumerate(((-3, -1.6, '4a2408 8a4a10 d08a30 ffd890'), (-1, -2.2, BLUEP), (1.2, -1.4, GLASSG), (3, -2, '4a2408 8a4a10 d08a30 ffd890')))]; p.box((-2, 11, .6), (2.4, 11.3, 3), paper(PAPER, (3, .6))); p.box((.8, 11.3, 1.6), (2.4, 11.6, 2), M_SILVER)


@fam
def wardrobe(p, wd='walnut', state='shut', c1='red', c2='white', c3='sky'):
    """Wardrobe 1.3 m wide with an arched cornice; state shut, mirror or open (one leaf open, clothes in it)."""
    F, I = wood(WOODS[wd]), wood(WOODS[wd], base=.28); p.box((-10.6, 0, -5.4), (10.6, 3, 5.6), F); p.box((-10, 3, -5.2), (10, 33, -4.4), I)
    for s in (1, -1): p.box((s * 9.2, 3, -5), (s * 10.2, 33, 5), F); p.lathe(s * 9.8, 5.2, [(3, 5, .9), (5, 31, .6), (31, 33, .9)], F, 4)
    p.box((-10, 32, -5), (10, 33.4, 5), I); p.box((-11, 33, -5.8), (11, 34.8, 6.4), F); p.box((-7.6, 34.8, -5), (7.6, 36.4, 5.4), F, art={'south': _carving}); p.box((-3.6, 36.4, -4.6), (3.6, 37.8, 5), F)
    leaf = lambda a, b, z=5: (p.box((a, 3.4, z - .9), (b, 32, z), F), p.box((a + 1.4, 5, z), (b - 1.4, 16, z + .3), F, art={'south': _carving}), p.box((a + 1.4, 18, z), (b - 1.4, 30.6, z + .3), F, art={'south': _carving}))
    leaf(.1, 9.2); p.cube(1, 16.4, 5.3, .6, 1.6, .6, M_BRASS)
    if state == 'mirror': p.box((1.4, 5, 5.2), (8, 30.6, 5.4), flat('8a9cb0 b4c6d6 dceaf2 ffffff', base=.6, mottle=.5, scale=6)); leaf(-9.2, -.1)
    elif state == 'shut': leaf(-9.2, -.1); p.cube(-1, 16.4, 5.3, .6, 1.6, .6, M_BRASS)
    else:
        with p.at(-9.2, 0, 5, 'y', 67.5): p.box((0, 3.4, -.9), (9, 32, 0), F); p.box((1.4, 5, -.1), (7.6, 30.6, .2), F, art={'south': _carving, 'north': _carving})
        p.rod('x', (29.6, 0), -9, 9, .4, M_BRASS)
        for k, q in enumerate((c1, c2, c3, c1)): x = -7.4 + k * 2.1; p.box((x - .8, 10 + k % 2 * 3, -3.4), (x + .8, 28.6, 3.4), cloth(C[q], 'y', 3, .3)); p.box((x - .3, 28.4, -2), (x + .3, 29.6, .4), M_STEEL)
        for k, (x, z) in enumerate(((-7.4, 0), (-4.4, .6), (-1.6, .2))): p.box((x - 1.2, 3.4, z - 2.4), (x + 1.2, 5.4, z + 2.8), leather((LBLACK, LEATH, LRED)[k]))


@fam
def dresser(p, wd='mahog', kind='toilet', w='18'):
    """Chest of three drawers with an oval mirror; kind says what stands on it: toilet, dolls, saint, shave, hats, none."""
    F = wood(WOODS[wd]); x = float(w) / 2; M = flat('a89c90 cfc6ba ebe4da fbf8f2', base=.72, mottle=.3, scale=3)
    p.box((-x, 1.4, -4.6), (x, 13, 4), F)
    for k in range(3):
        y = 2.2 + k * 3.6; p.box((-x + .8, y, 4), (x - .8, y + 3, 4.6), F, art={'south': _inlay})
        for s in (1, -1): p.cube(s * x * .5, y + 1.1, 4.8, 1.6, .7, .5, M_BRASS)
    for s in (1, -1):
        for z in (-4, 3.6): p.cube(s * (x - .8), 0, z, 1.6, 1.5, 1.6, F)
    p.box((-x - .6, 13, -5), (x + .6, 14.2, 4.8), M if wd != 'white' else F); p.box((-x * .7, 14.2, -3), (x * .7, 14.35, 4.4), LACE); p.box((-x * .7, 12.4, 4.7), (x * .7, 14.3, 4.95), LACE)
    if kind != 'none':
        G = flat('8a9cb0 b4c6d6 dceaf2 ffffff', base=.6, mottle=.5, scale=5)
        for s in (1, -1): p.box((s * 6 - .5, 14.2, -4.4), (s * 6 + .5, 24, -3.4), F)
        p.rod('z', (0, 22.6), -4.2, -3.6, 6.4, F, 8); p.rod('z', (0, 22.6), -3.6, -3.4, 5.3, G, 8); p.box((-2, 28.6, -4.3), (2, 30.4, -3.5), F)
    if kind == 'toilet':
        p.lathe(-6, 0, [(14.4, 15, 1), (15, 17, 1.4), (17, 18.4, .5), (18.4, 19.4, .8)], glass(ROSE, 140, 250, 200)); p.lathe(-3.6, 1.6, [(14.4, 15.8, 1.1), (15.8, 17, .5)], glass(BLUEP, 140, 250, 200)); p.rod('y', (4.6, .8), 14.4, 16, 1.7, china(CHINA, ROSE, lambda c: ((c.i + c.j) % 5 == 0) * .8), 8); p.ball(4.6, 16.6, .8, 1.2, flat('d8c8c0 fff4f0 ffffff'), 3)
        p.box((0, 14.4, 1.6), (4, 15, 2.8), M_SILVER, rot=('y', 22.5)); p.box((1.4, 14.4, 3), (4.8, 14.8, 3.6), flat(WICK))
    if kind == 'shave': p.lathe(-4.6, .4, [(14.4, 15, 1), (15, 16.6, 1.8)], china(CHINA)); p.box((-.6, 14.4, .4), (4, 15, 1.2), M_STEEL); p.box((3.4, 14.4, .2), (7, 15, 1.4), W_EBONY); p.lathe(5.6, -1.2, [(14.4, 16.6, .9), (16.6, 18.6, 1.2)], flat(SAND))
    if kind == 'saint':
        p.lathe(-4.4, .4, [(14.4, 15, 1.1), (15, 16, .5)], M_BRASS); p.rod('y', (-4.4, .4), 16, 19, .55, WAX); flame(p, -4.4, 19.2, .4); p.box((3, 14.4, -1), (6, 19, .4), M_GOLD, art={'south': lambda d, w, h: (d.rectangle((1, 1, w - 2, h - 2), fill=hx('2a3a76')), d.ellipse((w // 2 - 1, 2, w // 2 + 1, 4), fill=hx('f2c8a4')), d.rectangle((w // 2 - 1, 5, w // 2 + 1, h - 3), fill=hx('77a6dc')))})
    if kind == 'hats': p.rod('y', (-4, .4), 14.4, 19, 3.2, flat(C['lilac'], mottle=.1), 8); p.rod('y', (-4, .4), 19, 20.4, 3.5, flat(C['violet']), 8); p.rod('y', (5, .8), 14.4, 14.8, 3.4, wicker(WICK), 8); p.rod('y', (5, .8), 14.8, 17, 1.9, wicker(WICK), 8); p.rod('y', (5, .8), 14.8, 15.6, 2, flat(C['red']), 8)


@fam
def washstand(p, col='blue'):
    """Washstand: marble slab, painted basin and jug, towel on the rail, slop pail."""
    F = W_WALNUT; W = china(CHINA, C[col], lambda c: (((c.i + c.oi) % 7 - 3) ** 2 + (c.j % 8 - 4) ** 2 < 4) * .8)
    for x in (-6, 6):
        for z in (-3.6, 3.6): p.cube(x, 0, z, 1.1, 12, 1.1, F)
    p.box((-6.6, 12, -4.4), (6.6, 13.2, 4.4), flat('a89c90 cfc6ba ebe4da fbf8f2', base=.72, mottle=.3)); p.box((-6.6, 13.2, -4.4), (6.6, 17, -3.8), flat('a89c90 cfc6ba ebe4da fbf8f2', base=.72, mottle=.3)); p.box((-6, 3, -3.6), (6, 3.8, 3.6), F)
    p.lathe(-1.6, .4, [(13.2, 13.8, 1.8), (13.8, 15, 3), (15, 16, 3.8)], W); p.rod('y', (-1.6, .4), 15.7, 15.8, 3.2, flat('6a9cb8 a8d4e4 d8f0f8'), 8, caps='hi'); p.lathe(4.4, -1, [(13.2, 14, 1.3), (14, 17, 2), (17, 19.4, 1.2), (19.4, 20.4, 1.6)], W); p.box((6, 15, -1.4), (6.8, 18.6, -.6), W)
    p.rod('z', (7.4, 10.6), -3.6, 3.6, .35, M_BRASS); p.box((7, 3.8, -2.6), (7.9, 10.8, 2.2), fabric('white', 'stripe', col)); p.lathe(0, 0, [(3.8, 8, 2.4), (8, 8.8, 2.8)], W)


@fam
def bookcase(p, seed='1', wd='walnut', gaps='.12', w='30'):
    """Bookcase 1.9 m wide, 2.6 m high, every book its own; things between them."""
    F, I = wood(WOODS[wd]), wood(WOODS[wd], base=.25); sd = int(seed); x = float(w) / 2; g = float(gaps); r = np.random.default_rng(sd * 977)
    p.box((-x, 0, -5), (x, 2.4, 4.4), F); p.box((-x + .6, 2.4, -4.8), (x - .6, 40, -4), I); p.box((-x - .4, 39.4, -5), (x + .4, 41, 5), F); p.box((-x * .6, 41, -4.6), (x * .6, 42.6, 4.4), F, art={'south': _carving})
    for s in (1, -1): p.box((s * x - .6 * s - .6, 2.4, -4.8), (s * x - .6 * s + .6, 39.4, 4), F)
    m = 0
    cols = (LEATH, LRED, LGREEN, NAVY, LBLACK, 'c49a5a e8c88a fdeab8', '5a3018 8a5228 b87a44', C['wine'], C['ochre'], C['teal'])
    for k in range(5):
        y = 2.4 + k * 7.4; p.box((-x + .6, y + 6.6, -4.4), (x - .6, y + 7.4, 3.8), F); u = -x + 1.4
        while u < x - 2.4:
            t = 1. + r.random() * 1.5; q = r.random()
            if q < g: u += t * 1.6; continue
            if q > .955:
                M = (M_BRASS, china(CHINA, BLUE, lambda c: ((c.i + c.j) % 4 == 0) * .8), glass(GLASSG, 110, 230, 170), flat('bfae8a e8dcc0 fbf5e4'))[int(r.integers(4))]; p.lathe(u + 1.4, 0, [(y, y + .8, 1.1), (y + .8, y + 2.6, 1.3), (y + 2.6, y + 3.8, .6)], M); u += 3.2; continue
            h = 4.4 + r.random() * 1.9; dp = 5 + r.random() * 1.6; c1 = cols[int(r.integers(len(cols)))]; gold = r.random() < .7; tilt = r.random() < .06 and u < x - 5
            b = p.box((u, y, 3.2 - dp), (u + t, y + h, 3.2 - r.random() * .8), leather(c1, base=.5, wear=.15), art={'south': (lambda d, w, hh, gold=gold: ([d.line((0, a, w, a), fill=hx('d8b050' if gold else 'f0e6c8')) for a in (2, 4, hh - 3)]) if w > 1 else None)}, rot=('z', 22.5) if tilt else None); u += t + (.08 if not tilt else 2.6); m += 1


@fam
def drapes(p, col='green', state='open', pelmet='gold', lace='1', w='34'):
    """Pair of lined curtains for a street window, gathered at half height, pelmet with tassels, a veil of lace between.  2.1 x 3.2 m; its back on the wall."""
    x = float(w) / 2; D = cloth(C[col], 'y', 3.2, .3, .56); H = 46
    p.rod('x', (H, 1.6), -x - 1.6, x + 1.6, .6, M_BRASS)
    for s in (1, -1): p.ball(s * (x + 2.4), H, 1.6, 1, M_BRASS, 3)
    p.box((-x, H - 7, 2.2), (x, H - .6, 3.4), D); n = int(x // 3)
    for i in range(n): u = -x + (i + .5) * 2 * x / n; p.box((u - x / n * .8, H - 8.6, 2.4), (u + x / n * .8, H - 6.6, 3.3), D); p.cube(u, H - 9.8, 2.8, .6, 1.3, .6, flat(C[pelmet], base=.7))
    p.box((-x, H - 7.4, 3.3), (x, H - 6.8, 3.6), flat(C[pelmet], base=.7))
    a = {'open': (6.6, 4.2), 'half': (11, 7), 'shut': (x, x)}[state]
    for s in (1, -1):
        out = s * x
        p.box((out, H * .42, .8), (out - s * a[0], H - 6, 2.4), D); p.box((out, .6, .9), (out - s * a[1], H * .42 + 1, 2.3), D)
        if state != 'shut': p.box((out - s * a[1] * .4, H * .42, .6), (out - s * (a[0] + a[1]) * .56, H * .62, 2.6), D, rot=('z', s * 22.5)); p.box((out + s * .5, H * .4, .4), (out - s * (a[1] + .5), H * .4 + 1.7, 3), flat(C[pelmet], base=.7)); p.cube(out - s * a[1] * .6, H * .4 - 3.6, 2.9, .8, 3.8, .8, flat(C[pelmet], base=.6))
        for k in range(2): u = out - s * (a[1] * (.28 + .5 * k)); p.box((u - .5, .6, 2.1), (u + .5, H * .4, 2.9), D)
    if lace == '1' and state != 'shut': p.box((-x + a[1] - .5, 1, .5), (x - a[1] + .5, H - 6, .55), Mat(LINEN, lambda c: (.9 - .2 * ((c.i % 4 == 0) | (c.j % 4 == 0)), 0, np.where(((c.i // 2 + c.j // 2) % 4 == 0) | (c.j % 24 < 4) | (c.i % 13 == 0), 190, 70)), bev=0, ao=0, solid=False))


drapes.scale = 1.12


@fam
def trunk(p, col='brown', state='shut'):
    """Traveller's trunk with straps and brass corners; open: linen inside."""
    L = leather(C[col] if col in C else LEATH, 'e8b868'); p.box((-10, 0, -5.6), (10, 7, 5.6), L)
    for s in (1, -1): p.box((s * 5.4 - .8, -.05, -5.9), (s * 5.4 + .8, 7, 5.9), leather(LEATH)); [p.cube(s * 9.6, y, z, 1.2, 1.4, 1.2, M_BRASS) for y in (0, 5.6) for z in (-5.2, 5.2)]
    p.cube(0, 4.6, 5.8, 2, 2.2, .7, M_BRASS)
    if state == 'shut': p.box((-10.2, 7, -5.8), (10.2, 9.8, 5.8), L); p.box((-9.6, 9.8, -4.6), (9.6, 11, 4.6), L); [p.box((s * 5.4 - .8, 7, -6), (s * 5.4 + .8, 11.2, 6), leather(LEATH)) for s in (1, -1)]
    else: p.box((-10.2, 7, -7), (10.2, 17.6, -5.4), L); p.box((-9, 8.4, -5.5), (9, 16.4, -5.2), fabric('cream', 'sprig', 'rose')); p.box((-9, 5, -5), (0, 8, 5), SHEET('x')); p.box((.4, 5, -4.6), (9, 7.4, 4.8), fabric('sky', 'stripe')); p.box((2, 7.4, -3), (7, 8.6, 2), fabric('rose', 'sprig'))


def fern(p, x, y, z, r=8, m=None, n=8):
    """Fronds that rise, arch and hang: stepped flat pieces round a middle."""
    m = m or flat(LEAF, mottle=.5, scale=1)
    for k in range(n):
        q = r * (.8 + .3 * h3(k, 3, 3, 1)); t = .7 + .4 * h3(k, 5, 5, 1)
        with p.at(x, y, z, 'y', k * 360 / n): 
            for a, b, h in ((.02, .3, .2), (.24, .56, .34), (.5, .8, .3), (.74, .94, .08), (.9, 1.02, -.16)): p.box((a * q, h * q * t, -.09 * q - .2), (b * q, h * q * t + .35, .09 * q + .2), m)


# ------------------------------------------------------------------ parlour, dining room, passage
EGG = flat('b08a5c d8b888 f0d8b0 fcecd0 fffaf0', base=.62, mottle=.1, form=.4)


@prop('banquet', 2.42, 4)
def banquet(p):
    """The table cloth of the long table with sixteen places, silver, soup, fruit and bread.  1 unit = 15 cm: 7.2 m long."""
    Cl = Mat(LINEN, lambda c: .84 + .1 * (vn(c.L[..., 0] * .8, c.L[..., 2] * .8, 0, 3) - .5) - .07 * ((c.i + c.j) % 2) - .16 * (((c.i % 24 == 0) | (c.i % 24 == 2)) & (abs(c.n0[1]) < .5)), bev=.5)
    p.box((-23.5, 0, -7), (23.5, .5, 7), Cl); p.box((-23.8, -2.6, -7.2), (23.8, .3, 7.2), Cl); p.box((-22.8, .5, -1.4), (22.8, .56, 1.4), fabric('wine', 'brocade', 'gold'))
    Pl = china(CHINA, BLUE, lambda c: (np.abs(np.hypot(c.W[..., 0] - c.ctr[0], c.W[..., 2] - c.ctr[2]) - .92) < .14) * .8); S_ = M_SILVER
    def place(x, z, s, a=0):
        with p.at(x, .5, z, 'y', a):
            p.rod('y', (0, 0), 0, .1, 1.1, Pl, 8, caps='hi'); p.rod('y', (0, 0), .1, .2, .8, Pl, 8, caps='hi'); p.box((-1.5, 0, -.8), (-1.36, .08, .7), S_); p.box((1.4, 0, -.8), (1.54, .08, .7), S_); p.box((1.7, 0, -.7), (1.82, .08, .7), S_)
            p.box((-.5, .2, -.4), (.5, .55, .4), flat(LINEN, base=.85)); p.rod('y', (1.5, -1.5), 0, 1.1, .32, glass(GLASSW, 120, 245, 190), 8)
    for i in range(7): place(-19.2 + i * 6.4, -5.2, 1, 180); place(-19.2 + i * 6.4, 5.2, 1)
    place(-22, 0, 1, 90); place(22, 0, 1, -90)
    for x in (-12, 12):                                          # candelabra
        p.lathe(x, 0, [(.5, .8, .9), (.8, 1.2, .5), (1.2, 3.4, .2)], S_)
        for u in (-1.5, -.75, 0, .75, 1.5): h = 3.2 + .5 * (1.5 - abs(u)); p.box((x + u - .1, 2.7, -.1), (x + u + .1, h, .1), S_); p.rod('y', (x + u, 0), h, h + 1.3, .14, WAX); flame(p, x + u, h + 1.35, 0, .3)
        p.box((x - 1.6, 2.6, -.1), (x + 1.6, 2.85, .1), S_)
    M = china(CHINA, BLUE, lambda c: ((c.i + c.j) % 5 == 0) * .8); p.lathe(0, 0, [(.5, .8, 1.5), (.8, 2, 1.9), (2, 2.5, 1.4), (2.5, 2.9, .5)], M); p.box((-2.5, 1.2, -.2), (-1.7, 1.6, .2), M); p.box((1.7, 1.2, -.2), (2.5, 1.6, .2), M)
    W = wicker(WICK); p.lathe(-6, 0, [(.5, 1.3, 1.6)], W); [p.box((-7 + k * .8, 1.2, -.9 + k % 2 * .6), (-6.2 + k * .8, 1.9, .5 + k % 2 * .3), flat(BREAD)) for k in range(3)]
    p.lathe(6, 0, [(.5, .8, .8), (.8, 1.1, .3), (1.1, 1.6, 1.7)], M); [p.ball(6 + .8 * math.cos(k * 1.26), 2, .8 * math.sin(k * 1.26), .55, flat((RED, YELP, 'a84a10 d8701a f59a2c ffc060', LEAF, 'a84a10 d8701a f59a2c ffc060')[k]), 3) for k in range(5)]; p.box((5.4, 2.3, -.7), (6.8, 2.8, .3), flat(BANANA), rot=('y', 22.5))
    p.lathe(-17, .2, [(.5, 1.8, .55), (1.8, 2.8, .22)], glass(C['wine'], 190, 255, 230)); p.lathe(17, -.2, [(.5, 1.8, .55), (1.8, 2.8, .22)], glass(C['wine'], 190, 255, 230)); p.lathe(18.6, .5, [(.5, .9, .4), (.9, 1.1, .3)], S_)


@fam
def sideboard(p, what='silver', wd='mahog'):
    """Buffet 2.4 m wide.  what: silver (Fernanda's service), china (plates standing in a rack), glasses."""
    F = wood(WOODS[wd]); p.box((-19, 1.6, -5.4), (19, 14.6, 5), F); p.box((-20, 14.6, -6), (20, 16, 5.8), flat('6a5a54 94827a bfb0a6 e0d6cc f6f0e8', base=.6, mottle=.4, scale=3))
    for i in range(4): a = -18 + i * 9.1; p.box((a, 2.6, 5), (a + 8.6, 10, 5.5), F, art={'south': _carving}); p.box((a, 10.8, 5), (a + 8.6, 13.8, 5.5), F, art={'south': _inlay}); p.cube(a + (8 if i % 2 == 0 else .6), 6, 5.6, .7, 1.2, .5, M_BRASS)
    for x in (-18, 18):
        for z in (-4.6, 4.4): p.cube(x, 0, z, 2, 1.8, 2, F)
    p.box((-13, 16, -4), (13, 16.2, 5.9), LACE); p.box((-13, 13, 5.7), (13, 16.1, 6), LACE); Sv = M_SILVER
    if what == 'silver':
        p.lathe(0, -1, [(16.2, 17, 3), (17, 19, 4), (19, 21, 3.4), (21, 22, 1.6), (22, 23, .6)], Sv); p.box((-5.6, 18.6, -1.5), (-3.8, 20, -.5), Sv); p.box((3.8, 18.6, -1.5), (5.6, 20, -.5), Sv)
        for s in (1, -1): p.lathe(s * 9, -1, [(16.2, 17, 1.6), (17, 23, .5), (23, 24, 1.2)], Sv); p.rod('y', (s * 9, -1), 24, 28, .6, WAX); flame(p, s * 9, 28.2, -1, .9)
        p.lathe(14.6, 0, [(16.2, 17, 1.5), (17, 20, 2.2), (20, 22.6, 1.3), (22.6, 23.4, 1.7)], Sv); p.box((16.6, 18, -.5), (17.6, 22, .5), Sv); p.rod('z', (-15, 20.4), -4, -3.4, 4, Sv, 16)
        for k in range(5): p.rod('y', (-13.4 + k * .2, 2.4), 16.2 + k * .5, 16.6 + k * .5, 2.4, china(CHINA, 'b98b34 e2bd62', lambda c: (np.hypot(c.W[..., 0] - c.ctr[0], c.W[..., 2] - c.ctr[2]) > 2) * .8), 8)
    if what in ('china', 'glasses'):
        p.box((-18, 16, -5.6), (18, 36, -5), F)
        for y in (22.6, 29.4): p.box((-18, y, -5.2), (18, y + .8, -1.6), F)
        for s in (1, -1): p.box((s * 17.2, 16, -5.2), (s * 18.2, 36, -1.4), F)
        p.box((-19, 36, -6), (19, 37.4, -.6), F); D = lambda r: china(CHINA, r, lambda c: ((np.abs(np.hypot(c.W[..., 0] - c.ctr[0], c.W[..., 1] - c.ctr[1]) - 2.4) < .5) | (np.hypot(c.W[..., 0] - c.ctr[0], c.W[..., 1] - c.ctr[1]) < .9)) * .8)
        for j, y in enumerate((23.4, 30.2)):
            for i in range(5 if j else 6):
                if what == 'china' or i % 2: p.rod('z', (-14.4 + i * 5.8 + j * 2.4, y + 2.9), -4.4, -3.8, 2.8, D((BLUE, RED, BLUE, LEAF)[(i + j) % 4]), 8)
                else: [p.lathe(-15.4 + i * 5.8 + j * 2.4 + k * 1.8, -3, [(y, y + .3, .8), (y + .3, y + 2, .25), (y + 2, y + 4.2, .9)], CRYSTAL) for k in range(2)]
        p.lathe(-12, 0, [(16.2, 17, 2), (17, 20, 2.8), (20, 21, 2)], china(CHINA, BLUE, lambda c: ((c.i + c.j) % 5 == 0) * .8)); p.lathe(11, .6, [(16.2, 16.8, 1.2), (16.8, 17.6, 2.4), (17.6, 18.4, 3.4)], china(CHINA, LEAF, lambda c: (c.j % 3 == 0) * .7))
        for k in range(6): p.ball(11 + 1.7 * math.cos(k), 19, .6 + 1.7 * math.sin(k), 1.2, flat((YELP, RED, 'a84a10 d8701a f59a2c ffc060')[k % 3]), 3)
        for k in range(4): p.rod('y', (-2 + k * 2.2, 1.6), 16.2, 18, .8, CRYSTAL, 8)


@prop('hallstand')
def hallstand(p):
    """Hat stand with mirror, umbrellas in the tray, two straw hats, a cane, a horse whip."""
    F = W_WALNUT; p.box((-8, 0, -3), (8, 1.6, 4), F); p.box((-7, 1.6, -3), (-6, 32, -2), F); p.box((6, 1.6, -3), (7, 32, -2), F); p.box((-7.6, 30, -3.2), (7.6, 32.4, -1.8), F); p.box((-4, 32.4, -3), (4, 34, -2), F)
    p.box((-5, 16, -2.6), (5, 29, -2.2), flat('8a9cb0 b4c6d6 dceaf2 ffffff', base=.6, mottle=.5, scale=6)); p.box((-6, 14.6, -3), (6, 16, 1), F); p.box((-6, 7, 2), (6, 8, 3), F)
    for s in (1, -1): p.box((s * 6.4, 7, -2), (s * 7.2, 8, 3), F); p.box((s * 6.6 - .3, 26, -2), (s * 6.6 + .3, 26.8, 1.6), M_BRASS)
    H = wicker(WICK); p.rod('z', (-6.6, 25), 1, 1.6, 4, H, 8); p.rod('z', (-6.6, 25), 1.6, 4, 2.2, H, 8); p.rod('z', (-6.6, 25), 1.6, 2.3, 2.3, flat(LBLACK), 8); p.rod('z', (6.6, 25), 1, 1.6, 3.8, flat(CREAM), 8); p.rod('z', (6.6, 25), 1.6, 3.8, 2.1, flat(CREAM), 8)
    for x, z, m in ((-4, 1, flat(LBLACK)), (-1.6, .4, flat('1a2a4a 2c4270 4a66a0')), (2, 1, wood(PINE))): p.rod('y', (x, z), 1.6, 15, .9 if x < 2 else .4, m, 4); p.box((x - .3, 14.6, z - 1.4), (x + .3, 16.4, z + .4), W_OAK)


@prop('farol')
def farol(p):
    """Colonial lantern of iron and glass on a chain, candle inside; hangs by its ring."""
    I = M_IRON; G = glass('c8983a f0c870 ffeab0 fffbe8', 70, 220, 130)
    for k in range(4): p.box((-.3, 21 + k * 2.4, -.7), (.3, 23 + k * 2.4, .7), I) if k % 2 else p.box((-.7, 21 + k * 2.4, -.3), (.7, 23 + k * 2.4, .3), I)
    p.lathe(0, 0, [(2, 3, 1.4), (3, 4, 3.6)], I, 8); p.lathe(0, 0, [(15, 16.4, 4.4), (16.4, 18, 3), (18, 19.4, 1.6), (19.4, 21, .6)], I, 8); p.rod('y', (0, 0), 4, 15, 3.4, G, 8)
    for a in range(4):
        with p.at(axis='y', angle=22.5 + a * 90): p.box((3.3, 4, -.3), (3.9, 15, .3), I)
    p.rod('y', (0, 0), 4, 8.4, .9, WAX); flame(p, 0, 8.6, 0, 1.6); p.cube(0, 1, 0, .8, 1, .8, I)


@prop('hats17')
def hats17(p):
    """A board with seventeen hooks and seventeen hats, no two alike."""
    F = W_OAK; p.box((-23, 12, 0), (23, 14, .8), F); p.box((-23, 2, 0), (23, 4, .8), F)
    r = np.random.default_rng(17)
    for i in range(17):
        j = i % 2; x = -20.4 + i * 2.55; y = 11 if j == 0 else 1.6; q = ('e8c878 c89a48 8a5a24 fff0c0', '8a8a92 c8c8cc e8e8ea', '3a2a1c 6a4a2c 9a7040', '1a1a22 34343e 5a5a66', 'b08050 d8b080 f4e0b8', '6a2a1a 98482a c87848', '4a5a3a 708a58 a0b888')[int(r.integers(7))]
        M = wicker(' '.join(sorted(q.split()))) if r.random() < .55 else flat(' '.join(sorted(q.split()))); R_ = 2.2 + r.random() * .7; p.box((x - .2, y - .2, .8), (x + .2, y + .4, 2.6), M_IRON)
        p.rod('z', (x, y - .4), .9, 1.3, R_, M, 8); p.rod('z', (x, y - .4), 1.3, 2.6 + r.random(), R_ * .56, M, 8); p.rod('z', (x, y - .4), 1.3, 1.8, R_ * .6, flat((LBLACK, VELVET, NAVY, LEATH)[int(r.integers(4))]), 8)


@prop('cleaning')
def cleaning(p):
    """What the whitewashers left: step ladder, two buckets of lime, broad brushes, rags, a heap of scraped notes."""
    F = W_PINE
    for s in (1, -1): p.box((s * 5 - .6, 0, -.6), (s * 5 + .6, 34, .6), F, rot=('x', -11.25 * 2, (0, 17, 0)))
    for k in range(6): y = 3.4 + k * 5; q = (17 - y) * .414; p.box((-5.4, y, -1.5 + q), (5.4, y + .9, 1.5 + q), F)
    B_ = M_STEEL; L = flat('b8b4a8 dcd8cc f4f0e6 fffef8', mottle=.1)
    for x, z in ((10, 6), (-10, 9)): p.lathe(x, z, [(0, 1, 2.6), (1, 5.4, 3), (5.4, 6, 3.2)], B_); p.rod('y', (x, z), 5.2, 5.5, 2.7, L, 8, caps='hi'); p.box((x - 2.4, 0, z + 2.4), (x + 1.6, .3, z + 4.4), L)
    p.box((9.4, 5, 5), (10.4, 15, 6), F, rot=('z', 22.5, (10, 6, 6))); p.box((-8, 0, 13), (-1, 1, 14), F, rot=('y', 22.5)); p.box((-1.8, 0, 10.8), (1.6, 1.3, 13), fur('8d8fae d4d5e0 fbfaf6'), rot=('y', 22.5))
    N = Mat('4a6a4a 7a9a70 b0c49a e0e8c8', lambda c: .6 + .3 * (h3(c.i, c.j, c.s, 2) - .5) - .3 * ((c.i % 6 == 2) & (c.j % 4 == 1)), bev=.4); r = np.random.default_rng(5)
    for k in range(26): x, z = r.uniform(-7, 9), r.uniform(12, 20); p.box((x - 1.6, k % 4 * .25, z - .8), (x + 1.6, k % 4 * .25 + .2, z + .8), N, rot=('y', 22.5 * int(r.integers(-2, 3))))


@prop('tinajero')
def tinajero(p):
    """Water stand of the cool passage: dripping stone over a clay jar in a lattice cupboard, cups on hooks, a fern."""
    F = W_PINE
    for x in (-7, 7):
        for z in (-6, 6): p.cube(x, 0, z, 1.4, 36, 1.4, F)
    for y in (2, 17, 34): p.box((-7.6, y, -6.6), (7.6, y + 1.2, 6.6), F)
    J = CLAYPOT; p.lathe(0, 0, [(3.2, 5, 3), (5, 8, 5), (8, 12, 5.6), (12, 14.4, 4), (14.4, 15.6, 3), (15.6, 16.4, 3.6)], J)
    St = flat('4a4a44 6a6a60 8c8c80 aeae9e', mottle=.7, scale=1.2); p.lathe(0, 0, [(19, 21, 1.6), (21, 24, 3.6), (24, 29, 5), (29, 30.4, 5.6)], St); p.rod('y', (0, 0), 30, 30.4, 4.6, flat('4a7a8c 8ab8c8 c8e8f0'), 8, caps='hi')
    [p.cube(0, y, 0, .5, .8, .5, flat('8ab8c8 d8f0f8 ffffff'), light=4) for y in (17.4,)]
    for s in (1, -1): p.cube(s * 5, 18.2, 5, 1.6, 2, 1.6, M_STEEL); p.box((s * 7.6, 6, -4), (s * 8, 14, 4), None, faces='east west', art={k: (lambda d, w, h: [(d.line((x, 0, x + h, h), fill=hx('dcae66')), d.line((x + h, 0, x, h), fill=hx('93612f'))) for x in range(-h, w, 5)]) for k in ('east', 'west')})
    G = flat(LEAF, mottle=.5, scale=1); p.lathe(0, 0, [(35.2, 38, 2.4), (38, 39, 2.8)], J)
    fern(p, 0, 39, 0, 9, G)


@prop('demijohn_row')
def demijohn_row(p):
    """Three wicker-bound demijohns and a funnel."""
    for x, h, g in ((-9, 13, GLASSG), (0, 16, GLASSG), (9, 12, C['wine'])): p.lathe(x, 0, [(0, 1, 3.4), (1, h * .6, 4.2), (h * .6, h * .72, 3)], wicker(WICK)); p.lathe(x, 0, [(h * .72, h * .84, 2), (h * .84, h, .9)], glass(g, 150, 250, 210)); p.cube(x, h, 0, 1.2, 1, 1.2, flat(SAND))
    p.lathe(4.6, 5, [(0, 1.6, .5), (1.6, 3, 1.6), (3, 4, 2.4)], M_COPPER)


# ------------------------------------------------------------------ kitchen, granary, porch
@prop('eggs36', .56)
def eggs36(p):
    """Thirty-six eggs in a crate of six by six, straw between them."""
    F = W_PINE; St = Mat('7a5a20 b08a3a d8b860 f0dc98', lambda c: .5 + .5 * (h3(c.i, c.j, c.s, 1) - .5), bev=.3); p.box((-13, 0, -13), (13, 1, 13), F)
    for s in (1, -1): p.box((-13.6, 0, s * 12.6), (13.6, 4.4, s * 13.8), F); p.box((s * 12.6, 0, -12.6), (s * 13.8, 4.4, 12.6), F)
    p.box((-12.6, 1, -12.6), (12.6, 2.4, 12.6), St); br = flat('6e3a1c a8683c d09a6a eabf94 fbe0c0', base=.6, mottle=.12, form=.4)
    for i in range(6):
        for k in range(6):
            x, z = -10.4 + i * 4.16, -10.4 + k * 4.16; m = br if h3(i, k, 1, 5) < .4 else EGG; p.rod('y', (x, z), 2.2, 3.4, 1.55, m, 8, slope=-.5); p.rod('y', (x, z), 3.4, 4.8, 1.6, m, 8, slope=.2); p.rod('y', (x, z), 4.8, 5.8, 1.15, m, 8, slope=.8); p.rod('y', (x, z), 5.8, 6.3, .55, m, 8, slope=1.2)


@prop('dough', .8)
def dough(p):
    """Board with floured dough, rolling pin, sieve and an earthen bowl, waiting for the eggs."""
    Fl = flat('b8ac94 dcd2bc f6f0e2 fffdf6', base=.7, mottle=.3); p.box((-13, 0, -8), (13, 1, 8), W_PINE); p.box((-10, 1, -6), (4, 1.15, 6), Fl); p.ball(-4, 2.4, 0, 3.6, Fl, 3, 8, .6); p.ball(1.6, 1.8, -3.6, 1.8, Fl, 3, 8, .6); p.ball(1.4, 1.8, 3.4, 1.8, Fl, 3, 8, .6)
    p.rod('x', (1.9, 6.2), -8, 2, .9, W_OAK, 8); p.rod('x', (1.9, 6.2), -10, 4, .4, W_OAK); p.lathe(9, -2.4, [(1, 2, 2), (2, 4, 3.2), (4, 6, 4.2)], CLAYPOT); p.rod('y', (9, -2.4), 5.4, 5.6, 3.6, Fl, 8, caps='hi')
    p.ring('y', (8, 4.6), 3, .4, 1, 2.6, W_OAK); p.rod('y', (8, 4.6), 1.1, 1.3, 2.7, Mat('8d8fae d4d5e0', lambda c: ((c.i + c.j) % 2) * .8, bev=0), 8)


@prop('candy_rack')
def candy_rack(p):
    """Drying rack: sugar animals on sticks in rows of banana trunk, green roosters, pink fish, yellow ponies."""
    F = W_PINE; Tr = flat('4a5a2a 6a8038 98a858 ccd08a', mottle=.5, scale=2)
    for s in (1, -1):
        p.box((s * 13, 0, -4), (s * 14.2, 30, -2.8), F); p.box((s * 13, 0, 2.8), (s * 14.2, 26, 4), F); p.box((s * 13, 3, -4), (s * 14.2, 4.2, 4), F)
    SG = lambda r: P.SUGAR(r); G, K_, Y_ = '1c5a34 2c8c50 5cc87c a8f0b0', PINK, YELP
    for t, y in enumerate((6, 14, 22)):
        z = 2.4 - t * 2; p.rod('x', (y, z), -14, 14, 1.5, Tr, 8); st = flat('c49a5a e8c88a fdeab8')
        for i in range(8):
            x = -11.4 + i * 3.26; p.cube(x, y + 1, z, .4, 2.6, .4, st); r = (G, K_, Y_)[(i + t) % 3]; m = SG(r); Y0 = y + 3
            if r == G: p.box((x - 1, Y0, z - .5), (x + .8, Y0 + 1.6, z + .5), m); p.box((x + .4, Y0 + 1.2, z - .4), (x + 1.3, Y0 + 3, z + .4), m); p.box((x + .5, Y0 + 3, z - .2), (x + 1.2, Y0 + 3.5, z + .2), SG(RED)); p.box((x - 1.9, Y0 + .7, z - .3), (x - .8, Y0 + 2.9, z + .3), m)
            elif r == K_: p.box((x - 1, Y0 + .2, z - .4), (x + 1.2, Y0 + 2, z + .4), m); p.box((x - 2, Y0 + .9, z - .25), (x - .9, Y0 + 2.4, z + .25), m); p.box((x - 2, Y0 - .3, z - .25), (x - .9, Y0 + .8, z + .25), m)
            else: p.box((x - 1.1, Y0 + 1, z - .5), (x + .9, Y0 + 2.1, z + .5), m); p.box((x + .5, Y0 + 1.8, z - .4), (x + 1.3, Y0 + 3.3, z + .4), m); p.box((x + 1, Y0 + 2.6, z - .35), (x + 2, Y0 + 3.3, z + .35), m); [p.box((x + u, Y0, z - .4), (x + u + .5, Y0 + 1.1, z + .4), m) for u in (-1, .3)]


@prop('hams')
def hams(p):
    """Pole with three smoked hams, strings of sausages, a plait of garlic; hangs from the ceiling."""
    I = M_IRON; p.rod('x', (22, 0), -22, 22, .8, W_OAK, 8)
    for x in (-20, 20): p.cube(x, 22, 0, .5, 4, .5, I)
    H_ = flat('3a1208 6e2414 a04022 c86a3a e8a878', base=.45, mottle=.4, scale=2.4); Fat = flat('b89060 e0c090 f8e4c0', mottle=.2)
    for x, l in ((-16, 0), (-8, 1.4), (3, .6)): p.cube(x, 17.4 - l, 0, .3, 4.6 + l, .3, flat(ROPE)); p.lathe(x, 0, [(3 - l, 5 - l, 1.9), (5 - l, 9 - l, 3.1), (9 - l, 12 - l, 2.5), (12 - l, 15 - l, 1.4), (15 - l, 17.4 - l, .8)], H_, 8); p.box((x - 1.6, 5 - l, 2.7), (x + 1.4, 10 - l, 3.2), Fat)
    S_ = flat('4a1008 8a2418 b8442c e07a50', base=.5, mottle=.3)
    for x in (-12, -3.4, 8):
        for k in range(5): p.rod('y', (x + (k % 2) * .4, .2), 19 - k * 3.3, 21.6 - k * 3.3, .85, S_, 8); p.cube(x + .2, 18.4 - k * 3.3, .2, .3, .8, .3, flat(ROPE))
    for k in range(7): p.ball(14 + (k % 2) * 1.4 - .7, 19.6 - k * 2, 0, 1.3, flat('b8a8a8 e0d4d0 faf4ee', base=.7), 3, 8)
    p.cube(14, 5, 0, .7, 16, .7, flat(SAND)); p.lathe(19, 0, [(9, 10, 1), (10, 14, 2.4), (14, 17, 1.8), (17, 18, .8)], flat('8a5a14 c4932a eac45a fff0a8', mottle=.3)); p.cube(19, 18, 0, .4, 4, .4, flat(ROPE))


@prop('wine_rack')
def wine_rack(p):
    """Rack with rows of dusty bottles and two small casks on top."""
    F = W_OAK
    for x in (-12, 0, 12): p.box((x - .6, 0, -5), (x + .6, 24, 5), F)
    for y in (2, 8, 14, 20):
        p.box((-12, y, -4.6), (12, y + .8, -3.4), F); p.box((-12, y, 3.2), (12, y + .8, 4.4), F)
        for i in range(8): x = -10.4 + i * 2.95 + (.4 if i > 3 else -.3); (h3(i, int(y), 1, 1) < .86) and (p.rod('z', (x, y + 2), -4, 3, 1.15, glass(('1c3a1c 3a6a38 7aa86a', '3a1408 6a2a14 a85a34')[i % 2], 220, 255, 240), 8), p.rod('z', (x, y + 2), 3, 5.6, .5, glass('1c3a1c 3a6a38 7aa86a', 230, 255, 240)), p.rod('z', (x, y + 2), 5.6, 6.1, .55, flat((VELVET, GOLD)[i % 3 == 0])))
    p.box((-12.6, 24, -5.4), (12.6, 25, 5.4), F)
    for x in (-6, 6): p.rod('z', (x, 29.4), -5, 5, 4, wood(OAK, plank=2), 16); [p.rod('z', (x, 29.4), z, z + .8, 4.2, M_IRON, 16) for z in (-4.2, 3.4)]; p.cube(x, 27, 5.6, .8, 1, 1.4, M_BRASS)


@prop('santa_corner')
def santa_corner(p):
    """Where Santa Sofia sleeps: a mat on the granary floor, folded shawl, a comb, a saint's card, a candle end in a sardine tin."""
    Mt = Mat('8a6a30 b8924a dcb870 f0d898', lambda c: .55 + .2 * ((c.i // 2 + c.j // 2) % 2) + .1 * (h3(c.i, c.j, 1, 1) - .5), bev=.3); p.box((-7.6, 0, -15), (7.6, .7, 14), Mt); p.box((-7.4, .7, 11), (7.4, 1.6, 14.4), Mt)
    p.box((-5, .7, -14), (5, 3, -8.6), SHEET('x')); p.box((-6, .7, -2), (3, 2.6, 6), fabric('grey', 'stripe', 'black')); p.box((-5.4, 2.6, -1.4), (2.4, 3.6, 5), fabric('black', 'plain')); p.box((8.6, 0, -13), (12.4, 3, -9), W_PINE); p.box((9.4, 3, -12), (11.8, 3.8, -10), M_STEEL); p.rod('y', (10.6, -11), 3.8, 5, .6, WAX); flame(p, 10.6, 5.2, -11, .9)
    p.box((8.8, 0, -6), (12, .4, -4.6), flat(WICK)); p.box((8.4, 0, -1), (11.6, .3, 3.4), None, faces='up', art={'up': lambda d, w, h: (d.rectangle((0, 0, w, h), fill=hx('f0e0b0')), d.rectangle((1, 1, w - 2, h - 2), fill=hx('3a5aa0')), d.ellipse((w // 2 - 1, 2, w // 2 + 1, 4), fill=hx('f2c8a4')), d.rectangle((w // 2 - 1, 5, w // 2 + 1, h - 3), fill=hx('c04a5a')))})


@prop('little_rocker', .8)
def little_rocker(p):
    """Rebeca's small rocking chair; both arms are gone, only the stumps are left."""
    F = wood('4a2a18 7a4a28 a87040 d09a60', rough=1.1)
    for s in (1, -1):
        x = s * 4.6; p.box((x - .5, .4, -4), (x + .5, 1.4, 4), F); p.box((x - .5, .4, 3.6), (x + .5, 1.4, 7), F, rot=('x', -22.5, (x, .4, 3.8))); p.box((x - .5, .4, -7.4), (x + .5, 1.4, -3.6), F, rot=('x', 22.5, (x, .4, -3.8)))
        p.box((x - .5, 1.2, 2.8), (x + .5, 6.8, 3.8), F); p.box((x - .5, 1.2, -3.8), (x + .5, 6, -2.8), F); p.box((x - .3, 9, -3.4), (x + .3, 9.7, -2.2), flat('e0b888 f8dcb0'))
        with p.at(0, 6, -3.2, 'x', -22.5): p.box((x - .5, -.4, -.5), (x + .5, 13, .5), F)
    p.box((-5, 5.6, -3.8), (5, 6.6, 4), F); p.box((-4.4, 6.6, -3.4), (4.4, 7, 3.6), wicker(WICK))
    with p.at(0, 6, -3.2, 'x', -22.5): [p.box((-4.4, y, -.3), (4.4, y + 1.4, .3), F) for y in (3, 6.4, 9.8)]; p.box((-5, 12.2, -.6), (5, 13.6, .6), F)


@prop('work_basket', .7)
def work_basket(p):
    """Amaranta's basket: balls of wool, a hoop with white work, scissors, a roll of black gauze trailing."""
    W = wicker(WICK); p.lathe(0, 0, [(0, 1, 4.6), (1, 5, 5.4), (5, 6, 5.9)], W)
    for x, z, r, c in ((-2.4, -1.4, 2.2, C['white']), (2, -2, 2, C['rose']), (.6, 2, 2.3, C['sky']), (-2.8, 2.4, 1.6, C['black'])): p.ball(x, 6.4, z, r, Mat(c, lambda q: .55 + .3 * np.sin(q.W[..., 0] * 3 + q.W[..., 1] * 4)), 4)
    p.ring('y', (3, 1.8), 2.8, .4, 7.4, 8, W_OAK); p.rod('y', (3, 1.8), 7.5, 7.7, 2.5, SHEET('x'), 8); p.box((9, 0, -1), (10.6, 1.6, .6), cloth(C['black'])); p.box((7, 0, 0), (9, .3, 1.6), cloth(C['black'])); p.box((10, 0, .6), (11, .3, 8), cloth(C['black'])); p.box((-9, 0, 2), (-6.4, .5, 3), M_STEEL, rot=('y', 22.5)); p.ring('y', (-9.8, 2), 1, .4, 0, .5, M_BRASS)


@prop('sums', .6)
def sums(p):
    """Slate with a child's arithmetic, chalk and a rag."""
    p.box((-8, 0, -6), (8, .8, 6), W_PINE); p.box((-7, .8, -5), (7, 1, 5), flat('1a2226 2a363c 3c4a52', mottle=.3), art={'up': lambda d, w, h: [d.text((3 + i * 9, 1 + j * 8), t, fill=hx('e8ece8'), font=__import__('PIL.ImageFont', fromlist=['x']).load_default(8)) for j, l in enumerate(('7+8', '=15')) for i, t in enumerate(l)]})
    p.box((3, 1, 5.4), (6, 1.8, 6.2), flat('e8e8e8 ffffff')); p.box((-13, 0, -2), (-9, 1.2, 2), cloth(C['sky']), rot=('y', 22.5))


@fam
def seat_pillow(p, col='rose', pat='sprig'):
    """Loose cushion."""
    p.box((-5.6, 0, -5.6), (5.6, 2.6, 5.6), fabric(col, pat)); p.box((-4.6, 2.2, -4.6), (4.6, 3.4, 4.6), fabric(col, pat))


seat_pillow.scale = .7


@prop('lamp_hang')
def lamp_hang(p):
    """Brass paraffin lamp with a wide enamel shade; hangs."""
    p.rod('y', (0, 0), 14, 30, .3, M_BRASS); p.ring('z', (0, 13), 3.4, .5, -.4, .4, M_BRASS); p.lathe(0, 0, [(3, 4, 1.4), (4, 6, 2.6), (6, 7, 1.6)], M_BRASS); p.rod('y', (0, 0), 7, 11, .9, glass('f0c870 ffeab0 fffbe8', 90, 230, 150), 8); flame(p, 0, 7.2, 0, 1.2); p.lathe(0, 0, [(11, 12, 7), (12, 13, 5), (13, 14, 2.6)], flat('d8dcd8 f0f4f0 ffffff', base=.6)); p.rod('y', (0, 0), 10.8, 11, 6.8, flat('e8b86a ffdf9a', bev=0), 8, light=8)


# ------------------------------------------------------------------ porch, Ursula
@prop('checkers', .72)
def checkers(p):
    """Small table with a game of Chinese checkers: star board, marbles, one cup gone cold."""
    F = W_WALNUT; p.rod('y', (0, 0), 14.6, 16, 10, F, 8); p.lathe(0, 0, [(1.4, 3, 2), (3, 14.6, 1.1)], F, 8)
    for a in range(4):
        with p.at(axis='y', angle=a * 90 + 45): p.box((-.8, 0, 0), (.8, 2, 7), F)
    def star(d, w, h):
        c = w / 2; r = w / 2 - 1
        for s, col in ((0, 'dcae66'), (180, 'dcae66')): d.polygon([(c + r * math.sin(math.radians(s + k * 120)), c - r * math.cos(math.radians(s + k * 120))) for k in range(3)], fill=hx(col))
        cs = ('bf2430', '2478d2', '318040', 'fbc824', '221820', 'f7f4ee')
        for k in range(6):
            a = math.radians(k * 60)
            for n in range(4):
                for m in range(n + 1): q = r * (.92 - n * .13); x = c + q * math.sin(a) + (m - n / 2) * 2.6 * math.cos(a); y = c - q * math.cos(a) + (m - n / 2) * 2.6 * math.sin(a); d.point((x, y), hx(cs[k]))
    p.box((-7.4, 16, -7.4), (7.4, 16.5, 7.4), W_OAK, art={'up': star})
    for i in range(11): a, q = i * 2.3, 1 + (i * 37 % 40) / 9; p.ball(q * math.cos(a), 17, q * math.sin(a), .42, flat((RED, BLUEP)[i % 2]), 2, 4)
    M = china(CHINA, BLUE); p.rod('y', (8, 4.6), 16, 16.3, 1.6, M, 8); p.rod('y', (8, 4.6), 16.3, 17.8, 1, M, 8); p.rod('y', (8, 4.6), 17.7, 17.8, .8, flat('2a1208 4a2410'), 8, caps='hi')


@prop('gold_sacks')
def gold_sacks(p):
    """Three canvas sacks tied with copper wire, 7214 coins; one has burst."""
    Cv = cloth('5a4a30 86704a b0986a d4c094 efe2c0', 'y', 5, .22, .5); G = M_GOLD
    for x, z, s in ((-9, -2, 1.05), (8.6, -3, .95)): p.lathe(x, z, [(0, 2 * s, 5 * s), (2 * s, 7 * s, 5.8 * s), (7 * s, 10 * s, 4.6 * s), (10 * s, 11.6 * s, 2.4 * s), (11.6 * s, 12.4 * s, 1.4 * s), (12.4 * s, 14 * s, 2.6 * s)], Cv, 8); p.rod('y', (x, z), 11.5 * s, 12.5 * s, 1.7 * s, M_COPPER, 8)
    with p.at(0, 0, 6): p.lathe(-1, 0, [(0, 2, 4.8), (2, 5, 5.2), (5, 7.4, 3.6), (7.4, 8.4, 4.4)], Cv, 8); p.rod('y', (-1, 0), 7, 8.2, 3.4, G, 8, caps='hi')
    r = np.random.default_rng(7214)
    for k in range(64): a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .7 * 9; x, z = 2 + q * math.cos(a), 12 + q * math.sin(a) * .7; h = max(0, 3 - q * .5) * r.random(); p.rod('y', (x, z), h, h + .35, .95, G, 8, light=5)
    p.lathe(2, 12, [(0, 1.2, 6), (1.2, 2.2, 4), (2.2, 3, 2)], Mat(GOLD, lambda c: .35 + .6 * h3(c.i // 2, c.j // 2, c.s, 3), bev=.3), 8, light=4)


@fam
def herbs(p, kind='1'):
    """Bundle of drying herbs, hangs from a beam."""
    r = np.random.default_rng(int(kind)); g = (LEAF, '3a4a1c 6a7a34 98a858 c8d088', '4a3a5a 7a6a94 a89ac0 d8cce4', '6a5a2c 9a8444 c8b070 e8d8a0')[int(kind) % 4]; p.cube(0, 12, 0, .4, 5, .4, flat(ROPE)); p.rod('y', (0, 0), 11, 12.4, 1, flat(ROPE), 8)
    for k in range(13): x, z = r.uniform(-2.6, 2.6), r.uniform(-2.6, 2.6); l = r.uniform(6, 11); p.box((x * .3 - .3, 11 - l, z * .3 - .3), (x * .3 + .3, 11, z * .3 + .3), flat(g)); p.box((x - 1.1, 10.4 - l, z - .9), (x + 1.1, 13.4 - l, z + .9), flat(g, mottle=.5, scale=1))


@prop('altar_shelf')
def altar_shelf(p):
    """Home altar: draped shelf, three saints, votive lamps, palm cross, dried flowers; back on the wall."""
    F = W_WALNUT; p.box((-12, 0, -4), (12, 1.4, 5), F); p.box((-12.2, -4.4, 4.6), (12.2, 1.5, 5.4), LACE); p.box((-11, 1.4, -3.6), (11, 1.6, 4.8), LACE); p.box((-7, 1.4, -4), (7, 4.4, -1), F); p.box((-7, 4.4, -4), (7, 4.6, -.8), LACE)
    def saint(x, y, z, s, robe, cloak):
        p.lathe(x, z, [(y, y + .6 * s, 1.5 * s), (y + .6 * s, y + 5 * s, 1.1 * s)], flat(robe)); p.box((x - 1.3 * s, y + 1 * s, z - 1.2 * s), (x + 1.3 * s, y + 5.4 * s, z - .2 * s), flat(cloak)); p.ball(x, y + 6.4 * s, z, .9 * s, P.SKIN, 3); p.rod('z', (x, y + 6.6 * s), z - 1.1 * s, z - .8 * s, 1.7 * s, M_GOLD, 8); p.box((x - .5 * s, y + 3 * s, z + .8 * s), (x + .5 * s, y + 4.2 * s, z + 1.5 * s), P.SKIN)
    saint(0, 4.6, -2.4, 1.25, SKYB, NAVY); saint(-5, 4.6, -2.4, .95, '3a1a0c 6a3a1c 9a6a3a c89a60', '2a4a2c 4a7a4a 7aaa70'); saint(5, 4.6, -2.4, .95, ROSE, 'b8a898 e8dccc ffffff')
    for i, x in enumerate((-9.4, -3, 3, 9.4)): p.rod('y', (x, 2), 1.6, 4, 1, glass((VELVET, BLUEP, GLASSG, VELVET)[i], 150, 250, 210), 8); flame(p, x, 3.8, 2, .9)
    for s in (1, -1): p.lathe(s * 9.6, -2, [(1.6, 2.4, .7), (2.4, 5, 1.2), (5, 6, .6)], china(CHINA, BLUE)); [p.ball(s * 9.6 + math.cos(k * 1.5) * 1.4, 8 + k % 3, -2 + math.sin(k * 1.5) * 1.2, .9, flat((ROSE, SAND)[k % 2]), 3, 4) for k in range(5)]
    p.box((-.4, 14, -3.8), (.4, 21, -3), flat(SAND)); p.box((-2.6, 17.6, -3.8), (2.6, 18.4, -3), flat(SAND))


# ------------------------------------------------------------------ laboratory, silver workshop, Melquiades
@prop('athanor', 1.)
def athanor(p):
    """The founder's primitive furnace: clay beehive with a fire door, bellows, a pot with a black crust in which thirty doubloons have disappeared."""
    Br = Mat('4a2a1c 7a4630 a4654a c88a68', lambda c: .55 + .2 * (h3((c.i + (c.j // 4 % 2) * 4) // 8, c.j // 4, 1, 1) - .5) - .4 * ((c.j % 4 == 0) | ((c.i + (c.j // 4 % 2) * 4) % 8 == 0)), bev=.4)
    p.lathe(0, 0, [(0, 8, 8), (8, 10, 8.6), (10, 16, 7.4), (16, 20, 5.6), (20, 22, 3.6), (22, 34, 2.4), (34, 35.4, 3)], Br, 8); p.box((-3.4, 1.4, 6), (3.4, 6.6, 8.3), flat('0a0606 1a0e0a', bev=0), faces='south'); p.box((-3, 1.6, 8.25), (3, 3, 8.5), P.FIRE, light=14)
    for k in range(5): p.cube(-2.4 + k * 1.2, 2.6 + k % 2, 8.5, 1, 1.4, .3, P.FIRE, light=14)
    p.box((-4, 6.6, 7.6), (4, 7.6, 9), W_OAK); p.box((-4.4, .4, 8), (4.4, 1.4, 11), Br)
    p.lathe(0, 9.6, [(1.4, 2, 1.6), (2, 5, 2.8), (5, 5.8, 3.2)], M_IRON); p.rod('y', (0, 9.6), 4.8, 5.4, 2.6, Mat('0a0808 1c1614 38302a c89a30 ffdb4a', lambda c: .2 + .5 * h3(c.i, c.j, c.s, 4) ** 6 * 2, bev=.2), 8, caps='hi'); p.box((3, 4.6, 9.4), (8, 5.2, 9.9), M_IRON)
    p.box((8.8, 0, -3), (15, 1, 3), W_OAK); p.box((9.4, 1, -2.4), (14.6, 4.6, 2.4), leather(LEATH)); p.box((9.2, 4.6, -2.8), (15, 5.6, 2.8), W_OAK); p.box((7, 2, -.6), (9.4, 3, .6), M_IRON); p.box((14, 5.6, -.5), (16.4, 6.4, .5), W_OAK)


@prop('lab_table', 1.)
def lab_table(p):
    """Laboratory table 2.6 m: samples of the seven metals in a tray, long-necked flasks, a home-made still, an orange with a pin in it, a candle, papers, compasses."""
    F = W_OAK; p.box((-21, 12.6, -6), (21, 14, 6), F); [p.box((s * 18 - 1, 0, z - 1), (s * 18 + 1, 12.6, z + 1), F) for s in (1, -1) for z in (-4.4, 4.4)]; p.box((-18, 3, -4), (18, 4, -3), F); p.box((-18, 3, 3), (18, 4, 4), F)
    p.box((-20, 14, .4), (-7.4, 14.8, 5), W_WALNUT)
    for k, m in enumerate((M_GOLD, M_SILVER, M_COPPER, M_IRON, metal('3a4048 5a626c 88929c b8c2ca', base=.5), metal('6a747c a0aab2 d4dce0 ffffff', base=.6), metal('4a3a1c 8a7030 c8a850 f0d890', base=.5))): p.cube(-18.8 + k * 1.75, 14.8, 2.7, 1.3, .9 + (k % 3) * .3, 2, m)
    G = lambda r: glass(r, 110, 240, 180)
    for x, r, h in ((-16, 'a45c0c e09a2a ffd06a fff4d0', 1), (-12, C['violet'], .8), (-9, GLASSG, 1.15)): p.lathe(x, -2.6, [(14, 15, 1.4 * h), (15, 17 * 1, 2.1 * h), (17, 18, 1.4 * h)], G(r)); p.rod('y', (x, -2.6), 18, 22 * h + 1, .5, G(GLASSW), 4)
    p.lathe(3.4, -1.6, [(18, 19, 1.8), (19, 22, 3), (22, 23.4, 2), (23.4, 24.6, 1)], M_COPPER); [p.box((3.4 + s * 2 - .3, 14, -1.9), (3.4 + s * 2 + .3, 18, -1.3), M_IRON) for s in (1, -1)]; p.box((3.8, 23.4, -2), (9.4, 24.2, -1.2), M_COPPER); p.box((8.8, 18.4, -2), (9.6, 24, -1.2), M_COPPER); p.lathe(9.2, -1.6, [(14, 15, 1.5), (15, 17.4, 1.7), (17.4, 18.6, .8)], G(SKYB)); p.cube(3.4, 14, -1.6, 2.2, 1.8, 2.2, M_OLDBRASS); flame(p, 3.4, 16, -1.6, 1.4)
    p.ball(-3.2, 16.4, 2.8, 2.2, Mat('a84a10 d8701a f59a2c ffc060', lambda c: .5 + .3 * (c.N[..., 1] * .5) + .1 * (h3(c.i, c.j, c.s, 1) - .5)), 4); p.box((-3.3, 18.2, 2.7), (-3.1, 21, 2.9), M_STEEL); p.box((-3.1, 19.8, 2.75), (-1.4, 21, 2.85), flat(VELVET))
    p.box((-.6, 14, 1), (6, 14.2, 5.4), paper(PAPER, (3, .55)), rot=('y', 22.5)); p.box((4, 14.2, 1.6), (9, 14.4, 5.2), paper(VELLUM, (4, .4))); p.box((6, 14.4, 2), (6.6, 14.8, 5), M_BRASS); p.box((8, 14.4, 2), (8.6, 14.8, 5), M_BRASS, rot=('y', 22.5))
    p.lathe(13, 3, [(14, 14.6, 1.7), (14.6, 15.2, .7)], M_BRASS); p.rod('y', (13, 3), 15.2, 19, .6, WAX); flame(p, 13, 19.2, 3); p.box((14, 14, -4.6), (19.6, 16, -1), leather(LRED)); p.box((14.6, 16, -4.4), (19, 17.6, -1.2), leather(LGREEN)); p.box((15, 14, .6), (20, 14.3, 5), paper(VELLUM, (3, .6)))


@prop('gold_bench', 1.)
def gold_bench(p):
    """Goldsmith's bench of the colonel, 1.7 m: notch with leather apron, tiny anvil, burner, pliers, tray of scales, ruby box, two fishes begun."""
    F, G = W_OAK, M_GOLD; p.box((-13.6, 12.4, -6.6), (13.6, 14, 1.4), F); p.box((-13.6, 12.4, 1.4), (-4.4, 14, 6), F); p.box((4.4, 12.4, 1.4), (13.6, 14, 6), F); p.box((-4.8, 12.4, 1), (4.8, 14, 2.6), F)
    for s in (1, -1):
        for z in (-5.4, 4.8): p.box((s * 12.6 - 1, 0, z - 1), (s * 12.6 + 1, 12.4, z + 1), F)
        p.box((s * 12.6 - .6, 3, -5), (s * 12.6 + .6, 4, 4.6), F); p.box((s * 9.6 - 3, 8.6, 1), (s * 9.6 + 3, 12.2, 6.3), F); p.cube(s * 9.6, 10, 6.4, 1.2, .8, .6, M_BRASS)
    p.box((-12.8, 14, -6.6), (12.8, 17, -6), F); p.box((-4.4, 7.4, 2.4), (4.4, 12.4, 5.2), leather(LEATH)); p.box((-4.4, 6.8, 2), (4.4, 8, 5.6), leather(LEATH))
    p.cube(0, 14, -.6, 3, 1.2, 3, W_WALNUT); p.box((-1.4, 15.2, -1.2), (1.4, 16.4, 0), M_STEEL); p.box((1.4, 15.7, -.9), (3, 16.4, -.3), M_STEEL)
    p.lathe(-9.6, -3, [(14, 15.6, 1.4), (15.6, 16.4, .6)], M_COPPER); flame(p, -9.6, 16.6, -3, 1.3); p.box((-8, 15, -3.4), (-3.6, 15.4, -3), M_BRASS)
    p.box((-12, 14, 1.6), (-6, 14.7, 5), M_SILVER); [p.cube(-11.4 + h3(k, 1, 1, 9) * 4.8, 14.7, 2 + h3(k, 2, 1, 9) * 2.5, .6, .25, .6, G) for k in range(22)]
    p.box((6.4, 14, -4.6), (9.4, 15.6, -2.4), leather(LRED)); [p.cube(7 + k % 3 * .9, 15.6, -4 + k // 3 * .9, .45, .4, .45, glass(RED, 230, 255, 250)) for k in range(6)]
    def fish(x, z, a, n):
        with p.at(x, 14, z, 'y', a):
            p.box((-2.4, .2, -.5), (-1, 1.5, .5), G)
            for k in range(n): p.box((-1 + k * .8, .05 + k * .07, -.65 + k * .06), (-.35 + k * .8, 1.7 - k * .1, .65 - k * .06), G)
            p.cube(-2.1, 1, 0, .4, .4, 1.1, flat(RED)); n > 3 and p.box((2.2, .1, -.2), (3.4, 2.2, .2), G)
    fish(9, 3, 22.5, 5); fish(4.4, -3.4, -22.5, 3)
    for k in range(5): p.box((-6 + k * 1.3, 14, -5.4), (-5.5 + k * 1.3, 14.5, -2.6 + k % 2), M_STEEL); p.box((-6.1 + k * 1.3, 14, -2.8 + k % 2), (-5.4 + k * 1.3, 14.7, -1.2 + k % 2), flat((VELVET, LEATH)[k % 2]))
    [p.rod('y', (11.4 - k % 3 * 1.4, -4.4 + k // 3 * 1.4), 14, 14.4 + k % 4 * .4, .6, G) for k in range(7)]


@prop('acids', 1.)
def acids(p):
    """Two shelves of acids and salts with pasted labels, a mortar, a coil of silver wire."""
    F = W_WALNUT; p.box((-15, 0, -3), (15, 1, 4), F); p.box((-15, 9, -3), (15, 10, 4), F); [p.box((s * 14.4 - .6, -2, -3), (s * 14.4 + .6, 16, -2), F) for s in (1, -1)]; p.box((-15, 12, -3), (15, 12.6, -2.6), F)
    cs = ('4a2408 8a4a10 d08a30 ffd890', GLASSG, BLUEP, GLASSW, C['violet'], 'a45c0c e09a2a ffd06a fff4d0', '1c3a1c 3a6a38 7aa86a')
    for j, y in enumerate((1, 10)):
        x = -13
        while x < 12.6:
            r = 1.2 + h3(int(x * 7), j, 1, 3) * .9; h = 3 + h3(int(x * 7), j, 2, 3) * 2.6; g = glass(cs[int(h3(int(x * 7), j, 4, 3) * 7)], 190, 250, 225); p.lathe(x + r, .6, [(y, y + h, r), (y + h, y + h + .8, r * .55), (y + h + .8, y + h + 1.7, r * .7)], g); p.box((x + r * .3, y + h * .3, .6 + r - .1), (x + r * 1.7, y + h * .75, .6 + r + .15), paper(PAPER, (2, .6))); x += 2 * r + .7
    p.lathe(13, .4, [(10, 10.8, 1), (10.8, 13, 1.6)], M_BRASS)


@prop('fish_tin', .5)
def fish_tin(p):
    """Old biscuit tin without a lid: paint rubbed off, a rose left on it."""
    T = Mat(['2a3a4a 4a6478 7a98ac b0c8d4', '6a3a1c 9a5a2c c88a4a'], lambda c: (.55 + .2 * (vn(c.W[..., 0] / 2, c.W[..., 1] / 2, c.W[..., 2] / 2, 1) - .5), (vn(c.W[..., 0], c.W[..., 1], c.W[..., 2], 3) > .7).astype(int)), bev=1)
    p.box((-9, 0, -7), (9, .8, 7), T); [p.box((-9.4, 0, s * 6.6), (9.4, 8, s * 7.4), T, art={'south' if s > 0 else 'north': lambda d, w, h: (d.ellipse((w // 2 - 4, 4, w // 2 + 4, 12), fill=hx('b9252f')), d.ellipse((w // 2 - 2, 6, w // 2 + 2, 10), fill=hx('dc4a3e')))}) for s in (1, -1)]; [p.box((s * 8.6, 0, -6.8), (s * 9.4, 8, 6.8), T) for s in (1, -1)]; p.box((-9.6, 7.6, 6.4), (9.6, 8.2, 7.6), M_STEEL); p.box((-9.6, 7.6, -7.6), (9.6, 8.2, -6.4), M_STEEL)


def _quill(p, o):
    """A goose feather leaning in its ink pot at o: bare shaft below, the vane on both sides of it, thin, with barbs, narrow at the tip."""
    def barbs(d, w, h):
        for y in range(-w, h, 4): d.line((0, y, w // 2, y + w // 2), fill=hx('bdb8aa')); d.line((w - 1, y, w // 2, y + w // 2), fill=hx('bdb8aa'))
        d.line((w // 2, 0, w // 2, h), fill=hx('6e5a3c'))
    x, y, z = o; r = ('z', -22.5, o); v = flat('c4beb0 e2ddd0 f4f0e6'); art = {'south': barbs, 'north': barbs}
    p.box((x - .2, y, z - .2), (x + .2, y + 5, z + .2), flat('b8a47c e8dcc0'), rot=r)
    for a, b, w in ((3, 4.4, .9), (4.4, 8.6, 1.5), (8.6, 10, 1.1), (10, 11, .55)): p.box((x - w, y + a, z - .12), (x + w, y + b, z + .12), v, rot=r, art=art, d=4)


@prop('scholar_table', 1.)
def scholar_table(p):
    """Melquiades' table: thick top on lion feet, ink still wet, quill, sand box, seal, a lens, open book; the parchments are laid on it separately."""
    F = W_WALNUT; p.box((-17, 12.4, -8), (17, 14, 8), F); p.box((-15.6, 10, -6.8), (15.6, 12.4, 6.8), F, art={'south': _inlay, 'north': _inlay}); p.box((-14.6, 14, -6.4), (14.6, 14.12, 6.4), leather(LGREEN, 'd19d35'))
    for x in (-13.6, 13.6):
        for z in (-5.4, 5.4): p.lathe(x, z, [(0, 1.6, 1.8), (1.6, 3, 1), (3, 8, 1.4), (8, 10, 1.8)], F, 8)
    p.box((-13.6, 2.6, -.8), (13.6, 3.6, .8), F); [p.box((s * 13.6 - .8, 2.6, -5), (s * 13.6 + .8, 3.6, 5), F) for s in (1, -1)]
    p.lathe(-11, -3.6, [(14.1, 15, 1.5), (15, 16.4, 1.1)], glass('0d1230 1a2450 2a3a76 8ab0e8', 220, 255, 240)); p.rod('y', (-11, -3.6), 16, 16.45, .7, flat('050818 1a2a6a 7a9af0', gloss=1.4), 8, caps='hi'); _quill(p, (-11, 15.6, -3.6))
    p.box((9, 14.1, -5.6), (14, 15.4, -1.2), leather(LRED)); p.box((9.4, 15.4, -5.2), (13.4, 16.6, -1.6), leather(NAVY)); p.lathe(12, 3.4, [(14.1, 14.6, 1.7), (14.6, 15.4, .7)], M_BRASS); p.rod('y', (12, 3.4), 15.4, 20, .65, WAX); flame(p, 12, 20.2, 3.4)
    p.ring('y', (6.6, 4.4), 1.5, .35, 14.1, 14.6, M_BRASS); p.rod('y', (6.6, 4.4), 14.2, 14.4, 1.2, glass(GLASSW, 90, 230, 140), 8); p.box((7.6, 14.1, 4.9), (10.4, 14.5, 5.5), W_EBONY, rot=('y', -22.5))


@prop('window_seat', 1.)
def window_seat(p):
    """Built-in seat below a window, 4 m wide at scale 1.36, with three cushions and a folded gypsy shawl."""
    F = W_WALNUT; p.box((-23.4, 0, -5.6), (23.4, 6.4, 5.4), F, art={'south': lambda d, w, h: [d.rectangle((4 + i * (w // 4), 3, w // 4 * (i + 1) - 4, h - 4), outline=hx('8a5a34')) for i in range(4)]}); p.box((-23.8, 6.4, -5.8), (23.8, 7.4, 6), F)
    for i, (c, q, c2) in enumerate((('blue', 'sprig', 'gold'), ('wine', 'lattice', 'gold'), ('ochre', 'stripe', 'wine'))): a = -22.8 + i * 15.3; p.box((a, 7.4, -5.2), (a + 14.8, 9, 5.6), fabric(c, q, c2))
    p.box((13, 9, -5), (19.6, 14, -2.4), fabric('teal', 'brocade', 'gold')); p.box((-21, 9, -5), (-15, 13.6, -2.6), fabric('wine', 'knit', 'ochre')); p.box((16, 9, 0), (22, 10, 6), fabric('violet', 'stripe', 'ochre')); p.box((17, 3.6, 5.4), (21.4, 10, 6.4), fabric('violet', 'stripe', 'ochre'))


@prop('cradle_walks', .9)
def cradle_walks(p):
    """The basket cradle that walked round the room on its own; four little feet of dust behind it."""
    W = wicker(WICK); p.box((-6, 3.4, -9), (6, 4.6, 9), W); [p.box((s * 5.4, 4, -9), (s * 6.4, 9.4, 9), W) for s in (1, -1)]; p.box((-6, 4, 8.2), (6, 8.4, 9.2), W); p.box((-6.4, 4, -9.4), (6.4, 13, -8.2), W); p.box((-6.4, 12, -9), (6.4, 13, -2), W); [p.box((s * 5.6, 9, -9), (s * 6.4, 13, -3), W) for s in (1, -1)]
    p.box((-5.2, 4.6, -8), (5.2, 6.4, 8), SHEET('x')); p.box((-5, 6.4, -2), (5, 7.4, 8), fabric('sky', 'sprig')); p.box((-3.4, 6.4, -7.6), (3.4, 7.6, -4), SHEET('x'))
    for z in (-6.6, 6.6): p.box((-6.6, .6, z - .6), (6.6, 1.8, z + .6), W_PINE); [p.box((s * 5, 0, z - .6), (s * 7.6, 2.6, z + .6), W_PINE) for s in (1, -1)]; [p.cube(s * 5.4, 1.8, z, 1, 1.8, 1, W_PINE) for s in (1, -1)]


@fam
def rotten_case(p, seed='2'):
    """A bookcase after a hundred wet years: shelves slipped, books swollen to one mass, moss and fungus."""
    F = wood('1c1610 332a1e 50432f 6e5e44 8a7a5c', rough=1.4); r = np.random.default_rng(int(seed)); M = flat('1c2c10 34501c 527a2c 7aa040', mottle=.7, scale=1.2); x = 15
    p.box((-x, 0, -5), (x, 2, 4), F); p.box((-x + .6, 2, -4.8), (x - .6, 36, -4), F); [p.box((s * x - .6, 1, -4.8), (s * x + .6, 38 - (s > 0) * 5, 4), F) for s in (1, -1)]; p.box((-x, 37, -4.8), (x * .3, 38.4, 4), F, rot=('z', 0))
    for k in range(5):
        y = 2 + k * 7.2; tilt = 22.5 if k == 3 else 0; p.box((-x + .6, y + 6.4 - (3 if tilt else 0), -4.4), (x - .6, y + 7.2 - (3 if tilt else 0), 3.6), F) if k != 2 else p.box((-x + .6, y + 6.4, -4.4), (2, y + 7.2, 3.6), F)
        u = -x + 1.2
        while u < x - 2:
            t = 1 + r.random() * 1.4
            if r.random() < .38: u += t * 1.8; continue
            h = 2.6 + r.random() * 3; p.box((u, y, -3), (u + t, y + h, 2 + r.random()), leather(('2c2418 4a3c28 6a5a40 8a7a5c', '20281c 38442c 586842', '3a2a28 5a4440 7a6460')[int(r.integers(3))], wear=0)); u += t + .1
    for k in range(26): a, b = r.uniform(-x, x - 3), 2 + 7.2 * int(r.integers(0, 6)); p.box((a, b - .2, 1 + r.random() * 2), (a + r.uniform(1.4, 5), b + r.uniform(.3, 1), 4 + r.random()), M); r.random() < .4 and p.box((a, b - r.uniform(1.4, 4), 3.9), (a + 1, b, 4.4), M)
    for k in range(9): a, b = r.uniform(-x, x), r.uniform(3, 34); Q = flat('7a4a20 b87a3a e8b870 ffe8b8'); p.rod('y', (a, 4.2), b, b + .5, 1.2 + r.random(), Q, 8); p.rod('y', (a, 4), b - .8, b, .4, flat('d8c8a0 fff0d0'))


@prop('rotten_table', 1.)
def rotten_table(p):
    """The same table, one leg gone, moss on the leather, mushrooms where the candle stood."""
    F = wood('1c1610 332a1e 50432f 6e5e44 8a7a5c', rough=1.4); M = flat('1c2c10 34501c 527a2c 7aa040', mottle=.7, scale=1.2)
    with p.at(0, 0, 0, 'z', -22.5 * 0): p.box((-17, 11, -8), (4, 12.6, 8), F); p.box((3, 9.4, -8), (17, 11, 8), F, rot=('z', -22.5)); p.box((-15.6, 8.6, -6.8), (3, 11, 6.8), F)
    for x, z in ((-13.6, -5.4), (-13.6, 5.4), (3, 5)): p.lathe(x, z, [(0, 1.6, 1.8), (1.6, 3, 1), (3, 8.6, 1.4)], F, 8)
    p.rod('x', (1.4, -9.4), 2, 13, 1.3, F, 8); r = np.random.default_rng(8)
    for k in range(22): x, z = r.uniform(-16, 3), r.uniform(-7, 7); p.box((x, 12.4, z), (x + r.uniform(1.5, 5), 12.9 + r.random() * .5, z + r.uniform(1.4, 4)), M)
    for k in range(9): x, z, h = -9 + r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(1.4, 3.6); p.rod('y', (x, z), 12.6, 12.6 + h, .35, flat('d8c8a0 fff0d0')); p.rod('y', (x, z), 12.6 + h, 13.4 + h, 1 + r.random() * .5, flat('5a2c14 8a4a24 c07a44 e0a878'), 8); p.rod('y', (x, z), 13.4 + h, 13.9 + h, .6, flat('5a2c14 8a4a24 c07a44 e0a878'), 8)
    p.box((-15, 12.6, 1), (-8, 13, 6), flat('6a5a38 8a7a50 a89a70', mottle=.6, scale=1), rot=('y', 22.5)); p.box((-3, 12.6, -5), (2, 13, 0), flat('6a5a38 8a7a50 a89a70', mottle=.6, scale=1)); p.lathe(-11, -3.6, [(12.6, 13.4, 1.5), (13.4, 14.6, 1.1)], glass('2a2a20 4a4a38 6a6a50', 190, 230, 210))


# ------------------------------------------------------------------ dolls, pots, schoolgirls
def _doll(p, x, y, z, a, dress, hair, s=1., sit=True):
    """Porcelain doll with a cloth body, about 40 cm."""
    D, Hr, Sk = cloth(dress, 'y', 2, .2), flat(hair, mottle=.3, scale=.8), flat('c89a88 ecc8b4 fbe4d8 fff6f0', base=.7, mottle=.05)
    with p.at(x, y, z, 'y', a):
        if sit: p.box((-1.7 * s, 0, -1 * s), (1.7 * s, 1 * s, 2.6 * s), D); [p.box((u * s - .4 * s, 0, 2.2 * s), (u * s + .4 * s, .8 * s, 4.2 * s), Sk) for u in (-.8, .8)]; [p.box((u * s - .45 * s, 0, 3.8 * s), (u * s + .45 * s, 1.3 * s, 4.5 * s), flat(LBLACK)) for u in (-.8, .8)]; b = 0
        else: p.lathe(0, 0, [(0, .8 * s, 2.1 * s), (.8 * s, 2.4 * s, 1.7 * s), (2.4 * s, 3.4 * s, 1.1 * s)], D); b = 2.4 * s
        p.box((-1.1 * s, b + .6 * s, -.8 * s), (1.1 * s, b + 3.4 * s, .8 * s), D); p.box((-1.3 * s, b + 3 * s, -.9 * s), (1.3 * s, b + 3.5 * s, 1 * s), LACE)
        for u in (-1, 1): p.box((u * 1.1 * s, b + 1.3 * s, -.4 * s), (u * 1.7 * s, b + 3.2 * s, .5 * s), D); p.box((u * 1.1 * s, b + .9 * s, -.3 * s), (u * 1.6 * s, b + 1.4 * s, .5 * s), Sk)
        p.box((-1.2 * s, b + 3.6 * s, -1.1 * s), (1.2 * s, b + 5.8 * s, 1.1 * s), Sk, art={'south': lambda d, w, h: (d.point([(1, 1), (w - 2, 1)], hx('1a2a5a')), d.point([(w // 2, h - 2)], hx('c0344a')), d.point([(0, 2), (w - 1, 2)], hx('f0a0a0')))})
        p.box((-1.4 * s, b + 5 * s, -1.4 * s), (1.4 * s, b + 6.3 * s, .9 * s), Hr); p.box((-1.5 * s, b + 2.8 * s, -1.5 * s), (1.5 * s, b + 5.6 * s, -.6 * s), Hr); [p.box((u * 1.2 * s, b + 3.2 * s, -.8 * s), (u * 1.6 * s, b + 5.6 * s, .3 * s), Hr) for u in (-1, 1)]; p.box((-.8 * s, b + 6.2 * s, -.6 * s), (.8 * s, b + 6.8 * s, .2 * s), flat(dress))


_HAIR = ('2a1408 4a2614 7a4424', 'a8701c dca848 f8dc94', '120c10 2a2024 4a3a40', '6a2410 a8481c d87a3c')


@prop('doll_shelf')
def doll_shelf(p):
    """Two boards with nine dolls; one has turned her face to the wall."""
    F = wood(WOODS['white']); ds = (ROSE, SKYB, SAND, VELVET, C['mint'], C['violet'], LINEN, C['ochre'], NAVY)
    for y in (0, 11): p.box((-16, y, -3.4), (16, y + 1, 4.4), F); [p.box((s * 13 - .5, y - 2.6, -3.4), (s * 13 + .5, y, 1), F) for s in (1, -1)]; p.box((-16, y + 1, 3.9), (16, y + 1.6, 4.4), F)
    for i in range(5): _doll(p, -12.6 + i * 6.3, 12, -.6, (0, 22.5, 0, 180, -22.5)[i], ds[i], _HAIR[i % 4], 1.05, i % 2 == 0)
    for i in range(4): _doll(p, -11 + i * 7.2, 1, -.6, (0, -22.5, 0, 22.5)[i], ds[5 + i], _HAIR[(i + 1) % 4], 1., i != 2)


@prop('doll_house')
def doll_house(p):
    """Doll's house: the Buendia house in small, white with a red roof, front open, tiny furniture, one doll in the wrong room."""
    W, R_, F = flat('d8d2c4 f0ebe0 fbf9f4 ffffff', mottle=.1), Mat('5a1c14 8a3222 b8503a d8785a', lambda c: .55 - .3 * (c.j % 3 == 0) + .15 * (h3(c.i // 3, c.j // 3, 1, 1) - .5)), W_OAK
    p.box((-13, 0, -6), (13, 1, 7), F); p.box((-12, 1, -5.6), (12, 14, -5), W)
    for x in (-12, -4, 4, 12): p.box((x - .4, 1, -5), (x + .4, 14 if abs(x) > 5 else 13, 4), W)
    p.box((-12, 7, -5), (12, 7.6, 4), F); p.box((-12.4, 13.4, -6), (12.4, 14, 4.6), W)
    for k in range(4): p.box((-13 + k * .4, 14 + k * 1.5, -6.6 + k * 1.5), (13 - k * .4, 15.6 + k * 1.5, 5.4 - k * 1.5), R_)
    p.cube(8, 17, 0, 1.6, 5.4, 1.6, flat('8a4226 b5603a'))
    p.box((-11, 1, -3), (-7, 2.6, 1), flat(ROSE)); p.box((-11, 2.4, -4.6), (-7, 4.4, -3), W); p.cube(0, 1, -1, 4, 1.8, 2.4, W_WALNUT); [p.cube(x, 1, z, .8, 1.4, .8, W_WALNUT) for x in (-2.8, 2.8) for z in (-1,)]; p.box((6, 1, -4.6), (10.6, 4.6, -3), flat('8a4226 b5603a')); p.box((7, 2, -3), (9, 3.4, -2.8), P.FIRE, light=9)
    p.box((-10.6, 7.6, -4.6), (-7, 9.4, -1), flat(SKYB)); p.box((-2.6, 7.6, -4.4), (2.4, 11.4, -3.4), W_MAHOG); p.box((6, 7.6, -3), (10, 8.8, 0), flat(C['mint'])); _doll(p, 1, 7.6, 1, 0, VELVET, _HAIR[0], .5, False); _doll(p, 8, 1, 1.6, 22.5, SKYB, _HAIR[1], .45)


@prop('dress_form')
def dress_form(p):
    """A wedding dress made for a child, on a turned stand, with a wreath of orange blossom."""
    S = cloth('b4aeb8 d6d0d2 efeae6 fbf8f2 ffffff', 'y', 2.6, .26, .62); p.lathe(0, 0, [(0, 1, 4), (1, 6, .7)], W_WALNUT, 8); p.lathe(0, 0, [(3, 5, 7.2), (5, 8, 6.6), (8, 12, 5.4), (12, 15, 3.8), (15, 17, 2.3), (17, 20, 2.8), (20, 22, 3), (22, 23, 1.6)], S, 8); p.rod('y', (0, 0), 23, 25, .8, W_WALNUT, 8); p.ball(0, 25.6, 0, 1, W_WALNUT, 3)
    p.rod('y', (0, 0), 3, 3.8, 7.6, LACE, 8); p.rod('y', (0, 0), 15.6, 16.6, 2.6, flat('d8b8c0 f8dce0'), 8); [p.box((s * 2.4, 17.6, -1.2), (s * 4.6, 21.6, 1.2), S) for s in (1, -1)]; p.box((-3.6, 5, -8.4), (3.6, 26, -5.4), Mat(LINEN, lambda c: (.9, 0, np.where((c.i + c.j) % 2 == 0, 170, 90)), solid=False, bev=0)); p.ring('y', (0, 0), 1.9, .7, 24.6, 25.6, flat('e8e4d0 ffffff', mottle=.4, scale=.8))


@prop('twin_cradle')
def twin_cradle(p):
    """Double cradle under a veil, two caps laid out, never used."""
    F = wood(WOODS['white']); p.box((-8, 4, -6), (8, 5, 6), F); [p.box((-8.6, 4, s * 5.6), (8.6, 10, s * 6.6), F, art={'south': _carving, 'north': _carving}) for s in (1, -1)]; [p.box((s * 7.8, 3, -6), (s * 8.8, 13, 6), F, art={'west': _carving, 'east': _carving}) for s in (1, -1)]
    for s in (1, -1): p.box((s * 8.4 - .5, 0, -8), (s * 8.4 + .5, 1.4, 8), F); p.box((s * 8.4 - .5, 1.4, -5), (s * 8.4 + .5, 4, 5), F)
    p.box((-7.6, 5, -5.4), (7.6, 7.6, 5.4), SHEET('x')); p.box((-7.4, 7.4, -1), (-.3, 8.4, 5.4), fabric('sky', 'sprig')); p.box((.3, 7.4, -1), (7.4, 8.4, 5.4), fabric('rose', 'sprig')); [p.box((s * 3.7 - 1.6, 7.6, -4.6), (s * 3.7 + 1.6, 9, -2), LACE) for s in (1, -1)]
    p.box((8, 10, -.5), (9, 25, .5), F); p.box((0, 24, -.4), (9, 25, .4), F); V = Mat(LINEN, lambda c: (.9, 0, np.where((c.i + c.j) % 3 == 0, 160, 66)), solid=False, bev=0); [p.box((-9, 10 if s > 0 else 9, s * 6.9), (6, 24.5, s * 7), V) for s in (1, -1)]; p.box((-9, 24.4, -7), (6, 24.6, 7), V)


@fam
def potrack(p, seed='1'):
    """Rack with twelve chamber pots; six racks make seventy-two."""
    F = W_PINE; r = np.random.default_rng(int(seed))
    for x in (-14, 14): p.box((x - .6, 0, -4.4), (x + .6, 33, -3.2), F); p.box((x - .6, 0, 3), (x + .6, 33, 4.2), F)
    for k in range(4):
        y = 1 + k * 8; p.box((-14.6, y, -4.6), (14.6, y + 1, 4.6), F)
        for i in range(3):
            x, z = -9.4 + i * 9.4 + r.uniform(-.5, .5), r.uniform(-.4, .6); ink = (ROSE, BLUE, LEAF, 'b98b34 e2bd62', C['violet'])[int(r.integers(5))]; W = china(CHINA, ink, lambda c: (((c.i + c.oi) % 9 - 4) ** 2 + (c.j - 4) ** 2 < 5) * .8)
            p.lathe(x, z, [(y + 1, y + 1.8, 1.9), (y + 1.8, y + 3.4, 3), (y + 3.4, y + 5, 3.5)], W); p.lathe(x, z, [(y + 5, y + 5.5, 3.9)], M_GOLD if r.random() < .5 else W); p.rod('y', (x, z), y + 5.5, y + 5.52, 3.1, flat('5a6a7a 8a9aa8'), 8, caps='hi'); a = 22.5 * int(r.integers(-2, 3))
            with p.at(x, 0, z, 'y', a): p.box((3.3, y + 2.4, -.5), (5, y + 3, .5), W); p.box((4.5, y + 2.4, -.5), (5.1, y + 4.6, .5), W); p.box((3.3, y + 4.2, -.5), (5, y + 4.8, .5), W)


@prop('school_things', .8)
def school_things(p):
    """Satchel, two straw hats with navy ribbon, three pairs of shoes in a row, hymn book."""
    p.box((-9, 0, -4), (-1, 7, 0), leather(LEATH, 'e8b868')); p.box((-9.2, 3, -.4), (-.8, 7.2, .4), leather(LEATH)); p.cube(-5, 2.6, .4, 1.6, 1.6, .5, M_BRASS)
    for x, z, y in ((5, -1.4, 0), (5.4, -1, 1.2)): p.rod('y', (x, z), y, y + .5, 4.6, wicker(WICK), 8); p.rod('y', (x, z), y + .5, y + 3, 2.6, wicker(WICK), 8); p.rod('y', (x, z), y + .5, y + 1.4, 2.75, flat(NAVY), 8)
    for k in range(3): [p.box((-8 + k * 4.4 + s * 1.5, 0, 4), (-6.8 + k * 4.4 + s * 1.5, 1.4, 7.4), leather(LBLACK)) for s in (0, 1)]
    p.box((8, 0, 4), (11, .9, 7.6), leather(LBLACK), rot=('y', 22.5))


# ------------------------------------------------------------------ saints
@fam
def saint(p, kind='michael'):
    """Life-size saint with glass eyes: michael, lucy, sebastian, bishop, rita."""
    Sk, Hr = P.SKIN, flat({'michael': 'a8701c dca848 f8dc94', 'lucy': '2a1408 4a2614 7a4424', 'sebastian': '2a1408 5a3018 8a5228', 'bishop': '8a8a92 c8c8cc f4f4f4', 'rita': '120c10 2a2024 4a3a40'}[kind], mottle=.4, scale=.9)
    robe, cloak = {'michael': (C['sky'], VELVET), 'lucy': (LINEN, C['green']), 'sebastian': ('c89a88 ecc8b4 fbe4d8', LINEN), 'bishop': (LINEN, C['violet']), 'rita': (C['black'], C['black'])}[kind]; R_, K_ = cloth(robe, 'y', 3, .22), cloth(cloak, 'y', 3.6, .26)
    p.rod('y', (0, 0), 0, 2, 7, W_MAHOG, 8); p.rod('y', (0, 0), 2, 3, 6.2, M_GOLD, 8)
    if kind == 'sebastian':
        p.box((-1.4, 3, -5), (1.4, 32, -2.6), wood('3a2a1c 6a5038 9a7a58')); [p.box((s * 1.9 - 1.2, 3, -1.4), (s * 1.9 + 1.2, 13, 1.4), Sk) for s in (1, -1)]; p.box((-3.6, 12, -2), (3.6, 16, 2.2), K_); p.box((-3.4, 16, -1.7), (3.4, 23, 1.7), Sk); [p.box((s * 3.4, 18, -1.4), (s * 5, 24, 1), Sk) for s in (1, -1)]; p.box((-4.4, 17, -4), (4.4, 19, -2), Sk)
        for x, y, a in ((-2, 20, 22.5), (2, 18, -22.5), (1, 9, 22.5), (4, 21, 0)): p.box((x - .15, y - .15, 1.2), (x + .15, y + .15, 7), W_PINE); p.box((x - .6, y - .1, 5.6), (x + .6, y + .1, 7.4), flat('f4f0e8 ffffff')); p.box((x - .3, y - 1.4, 1.7), (x + .1, y, 1.85), flat('8a0a14 c01a24'))
    else:
        p.lathe(0, 0, [(3, 5, 5.2), (5, 12, 4.4), (12, 17, 3.6), (17, 23, 3.7), (23, 24.4, 2.6)], R_, 8); p.box((-5.4, 4, -4.4), (5.4, 24, -1.6), K_); [p.box((s * 3.4, 6, -3.8), (s * 5.4, 24, 1.4), K_) for s in (1, -1)]; p.box((-4.6, 22.6, -2.4), (4.6, 24.6, 1.6), K_); [p.box((s * 3, 15, .6), (s * 5, 21.4, 3.4), R_) for s in (1, -1)]; [p.box((s * 1.4 - .8, 16.6, 3), (s * 1.4 + .8, 18.4, 5), Sk) for s in (1, -1)]
        p.rod('y', (0, 0), 14.6, 15.8, 3.9, M_GOLD, 8)
    p.box((-.9, 24, -.9), (.9, 25.6, .9), Sk); p.box((-2.3, 25.2, -2.2), (2.3, 30.4, 2.3), Sk, art={'south': lambda d, w, h: (d.rectangle((1, h // 2 - 1, 3, h // 2), fill=hx('ffffff')), d.rectangle((w - 4, h // 2 - 1, w - 2, h // 2), fill=hx('ffffff')), d.point([(2, h // 2 - 1), (2, h // 2), (w - 3, h // 2 - 1), (w - 3, h // 2)], hx('1a4a8a')), d.line((w // 2 - 1, h - 3, w // 2, h - 3), fill=hx('b0444a')), d.line((1, h // 2 - 3, 3, h // 2 - 3), fill=hx('5a3018')), d.line((w - 4, h // 2 - 3, w - 2, h // 2 - 3), fill=hx('5a3018')))})
    p.box((-2.6, 28.8, -2.6), (2.6, 31.4, 2.4), Hr); p.box((-2.7, 24, -2.8), (2.7, 30, -1.2), Hr); [p.box((s * 2.2, 25, -2), (s * 2.9, 30, .8), Hr) for s in (1, -1)]
    p.ring('z', (0, 29), 5, .5, -3.2, -2.8, M_GOLD, 16); [p.box((-.3, 34, -3.2), (.3, 36, -2.8), M_GOLD)]
    if kind == 'michael': [p.box((s * 3, 14, -5.4), (s * 11, 30 - k * 3, -4.4 + k * .4), flat('d8c8a0 f4ead0 ffffff', mottle=.3, scale=1), rot=('z', s * -22.5)) for s in (1, -1) for k in (0,)]; p.box((5.6, 13, 3), (6.6, 34, 4), M_STEEL, rot=('z', -22.5)); p.box((3.6, 17.4, 2.8), (8.8, 18.6, 4.2), M_GOLD)
    if kind == 'lucy': p.rod('y', (4, 4.6), 17.6, 18.2, 2.2, M_GOLD, 8); [p.ball(3.4 + k * 1.4, 18.8, 4.6, .6, flat('ffffff', base=.9), 3, 4) for k in (0, 1)]; [p.cube(3.4 + k * 1.4, 18.7, 5.2, .5, .5, .2, flat('1a4a8a')) for k in (0, 1)]; p.box((-6, 14, 3), (-5.4, 26, 3.6), flat(LEAF)); p.box((-7, 22, 3), (-4.6, 28, 3.5), flat(LEAF))
    if kind == 'bishop': p.box((-2.6, 30.6, -1.6), (2.6, 36, 1.6), flat(LINEN), art={'south': lambda d, w, h: (d.line((w // 2, 0, w // 2, h), fill=hx('d8a030')), d.line((0, h - 3, w, h - 3), fill=hx('d8a030')))}); p.box((5.6, 3, 3), (6.4, 34, 3.8), M_GOLD); p.ring('z', (5.2, 36), 2.4, .8, 3, 3.8, M_GOLD)
    if kind == 'rita': p.box((-3, 25, -3), (3, 32, -1), cloth(C['black'])); p.box((-2.9, 30, -2.6), (2.9, 32, 2.6), cloth(C['black'])); p.box((-2.6, 23.6, -1), (2.6, 25.6, 2.6), flat(LINEN)); p.box((-1, 17, 4.6), (1, 22, 5.2), W_EBONY); p.box((-2.2, 19.6, 4.6), (2.2, 20.6, 5.2), W_EBONY); p.cube(0, 28.6, 2.4, .5, .9, .3, flat('8a0a14'))


@prop('lead_box', 1.1)
def lead_box(p):
    """The tenth Christmas box: lead soldered shut and prised open a hand wide, in its crate, straw, seals, a label."""
    L, F = metal('24282e 3e444c 5e666e 8a929a b2bac0', base=.45, shine=.4, brush=.2), W_PINE; St = Mat('7a5a20 b08a3a d8b860 f0dc98', lambda c: .5 + .6 * (h3(c.i, c.j, c.s, 1) - .5), bev=.3)
    p.box((-19, 0, -7.6), (19, 1, 7.6), F); [p.box((-19, 1, s * 6.8), (19, 5, s * 7.6), F) for s in (1, -1)]; p.box((-18, 1, -6.6), (18, 3.4, 6.6), St); p.box((-16, 2.4, -5.4), (16, 11, 5.4), L); [p.box((x - .4, 2.4, -5.7), (x + .4, 11, 5.7), L) for x in (-10, 0, 10)]
    p.box((-16.6, 11.6, -5.2), (16.6, 13, 6.4), L, rot=('y', 0)); p.box((-15, 10.9, -4.6), (15, 11.7, 4.6), flat('020204 08080c', bev=0)); p.cube(12, 13, 0, 2, .5, 2, flat(VELVET)); p.cube(-12, 13, 0, 2, .5, 2, flat(VELVET))
    p.box((-5, 4.4, 5.8), (5, 9.4, 6), paper(PAPER, (3, .6))); p.box((20, 0, 3), (21, 13, 4), M_IRON, rot=('z', 22.5)); p.box((-22, 0, -9), (-20.6, 14, 8), F, rot=('z', -22.5))
    for k in range(14): x, z = h3(k, 1, 1, 6) * 40 - 20, 8 + h3(k, 2, 1, 6) * 6; p.box((x, 0, z), (x + 3, .3, z + .4), St, rot=('y', 22.5 * (k % 5 - 2)))


@prop('brazier', .95)
def brazier(p):
    """Copper brazier on three feet, embers alive under a skin of ash, a small coffee pot keeping warm."""
    p.lathe(0, 0, [(5, 6, 3), (6, 8, 5), (8, 9, 6.2)], M_COPPER); p.ring('y', (0, 0), 6.8, .8, 9, 9.8, M_BRASS)
    for a in range(3):
        with p.at(axis='y', angle=a * 112.5 + 22.5): p.box((4, 0, -.6), (5.2, 6, .6), M_BRASS); p.box((4, 0, -1), (6.4, 1, 1), M_BRASS)
    p.rod('y', (0, 0), 8.4, 9.1, 5.6, flat('3a1a12 8a2a10 e0581a ffb03a', base=.5, mottle=.7, scale=1.1, bev=0, ao=0), 8, caps='hi', light=12)
    for k in range(9): a = k * .7; p.cube(3.2 * math.cos(a) * (.4 + k % 3 * .3), 9, 3.2 * math.sin(a) * (.4 + k % 3 * .3), 1.3, .9, 1.1, P.FIRE if k % 3 == 0 else flat('1a1616 3a3232 6a605c b8b0a8', mottle=.6, scale=.8), light=13 if k % 3 == 0 else None)
    p.lathe(1.4, -1, [(9.8, 11, 1.7), (11, 13.4, 1.9), (13.4, 14.4, 1.2), (14.4, 15, .5)], M_OLDBRASS); p.box((-1.4, 11.4, -1.4), (-.3, 13.6, -.6), M_OLDBRASS); p.box((3.2, 11, -1.4), (4.6, 11.8, -.6), W_EBONY)


# ------------------------------------------------------------------ more for the workshop
@prop('smith_wall', 1.)
def smith_wall(p):
    """Tool board 2.8 m wide: pliers, hammers, saws, files, a draw plate, coils of wire; below a rail with moulds."""
    F = W_OAK; p.box((-22, 0, 0), (22, 14, .8), wood(PINE, plank=4), grain='x'); p.box((-22.4, 13.6, 0), (22.4, 14.6, 2), F); p.box((-22.4, -.8, 0), (22.4, .4, 3), F); r = np.random.default_rng(3)
    for i in range(14):
        x = -20.4 + i * 3.15; k = i % 7; p.cube(x, 12, 1.1, .5, .5, 1.2, M_IRON)
        if k in (0, 4): h = 6 + k; p.box((x - .4, 12 - h, .9), (x + .4, 12.2, 1.6), W_WALNUT); p.box((x - 1.4, 10.6, .8), (x + 1.4, 12, 2), M_STEEL)
        elif k in (1, 5): [p.box((x + s * .2, 5.4, .9), (x + s * 1.1, 9, 1.5), flat((VELVET, NAVY)[k == 5])) for s in (1, -1)]; p.box((x - .8, 9, .9), (x + .8, 10, 1.6), M_STEEL); [p.box((x + s * .2, 10, .9), (x + s * .7, 12.4, 1.4), M_STEEL) for s in (1, -1)]
        elif k == 2: p.ring('z', (x, 9.8), 2, .7, .9, 1.8, (M_GOLD, M_SILVER, M_COPPER)[i % 3])
        elif k == 3: p.box((x - .3, 4.6, .9), (x + .3, 9.6, 1.4), M_STEEL); p.box((x - .5, 9.6, .9), (x + .5, 12.4, 1.8), W_WALNUT)
        else: p.box((x - 1.2, 5, .9), (x + 1.2, 12, 1.2), M_STEEL); [p.cube(x - .6 + a * .6, 6 + b * 1.4, 1.3, .3, .3, .2, flat('0a0a0a')) for a in range(3) for b in range(4)]
    for i in range(9): x = -19 + i * 4.7; p.cube(x, .4, 1.7, 2.6, 1.2 + i % 3 * .5, 1.8, (M_BRASS, W_WALNUT, M_OLDBRASS)[i % 3])


@prop('drawers', 1.)
def drawers(p):
    """Cabinet of forty small drawers with labels; one stands open: ruby eyes."""
    F = W_WALNUT; p.box((-11, 0, -4.6), (11, 26, 4), F); p.box((-11.6, 26, -5), (11.6, 27.2, 4.6), F); p.box((-11.4, 0, -4.8), (11.4, 1.6, 4.4), F)
    for a in range(5):
        for b in range(8):
            x, y = -8.6 + a * 4.3, 2.4 + b * 2.95; o = a == 3 and b == 5; z = 6.6 if o else 4.2
            p.box((x - 1.9, y, 3.8), (x + 1.9, y + 2.5, z), F if not o else W_OAK, art={'south': lambda d, w, h: d.rectangle((2, 1, w - 3, h - 2), fill=hx('ead6a2'))}); p.cube(x, y + .3, z + .1, .7, .5, .5, M_BRASS)
            if o: [p.cube(x - 1.2 + k % 4 * .8, y + 2.5, 4.6 + k // 4 * .8, .5, .4, .5, glass(RED, 235, 255, 250)) for k in range(8)]
    p.lathe(-6, 0, [(27.2, 28, 1.6), (28, 31, 2.2), (31, 32, 1)], M_SILVER); p.box((2, 27.2, -2), (8, 28.4, 2.4), leather(LBLACK)); p.box((2.4, 28.4, -1.8), (7.4, 29.4, 2), leather(LEATH), rot=('y', 22.5))


@prop('soldier_cot', 1.)
def soldier_cot(p):
    """Narrow cot, army blanket folded square, boots under it, a blanket on the nail above."""
    F = W_PINE; p.box((-7, 5, -15), (7, 6, 15), F); [p.box((s * 6.4 - .6, 0, z - .6), (s * 6.4 + .6, 7, z + .6), F) for s in (1, -1) for z in (-14, 14)]; p.box((-6.6, 6, -14.6), (6.6, 8, 14.6), cloth('6a624c 9a9272 c4bc98 e4dcc0', 'z', 6, .12)); p.box((-5.6, 8, -14), (5.6, 10, -8.6), SHEET('x', .1)); p.box((-5.8, 8, 6), (5.8, 11, 13.6), fabric('red', 'stripe', 'black'))
    for k in (0, 1): x = -3.4 + k * 3.4; p.box((x, 0, 15.4), (x + 2.6, 1.6, 20), leather(LBLACK)); p.box((x, 1.6, 15.4), (x + 2.6, 7, 17.8), leather(LBLACK))


# ------------------------------------------------------------------ the bedrooms' own things
@prop('pressed_book', .5)
def pressed_book(p):
    """Big book open on a stand of its own weight: a yellow butterfly pressed on either page, notes in pencil."""
    p.box((-15, 0, -9), (15, .8, 9), leather(LRED)); 
    for s in (1, -1):
        p.box((s * .3, .8, -8.4), (s * 14, 2.6, 8.4), pages())
        def pg(d, w, h, s=s):
            d.rectangle((0, 0, w, h), fill=hx('f4ead0')); c = w // 2; y = h // 2 - 4
            for m in (-1, 1): d.polygon([(c + m, y), (c + m * 9, y - 8), (c + m * 11, y - 2), (c + m * 5, y + 1)], fill=hx('f0b81c')); d.polygon([(c + m, y + 1), (c + m * 7, y + 3), (c + m * 6, y + 9), (c + m * 2, y + 6)], fill=hx('ffd84c')); d.point([(c + m * 7, y - 4), (c + m * 5, y + 5)], hx('8a4a10')); d.line((c + m * 9, y - 8, c + m * 11, y - 2), fill=hx('5a3010'))
            d.line((c, y - 4, c, y + 8), fill=hx('2a1810')); [d.line((5, h - 9 + k * 3, w - 7 - k * 6, h - 9 + k * 3), fill=hx('8a7a68')) for k in range(2)]
        p.box((s * .4, 2.6, -8.2), (s * 13.6, 3, 8.2), flat(PAPER), art={'up': pg}); 
    p.box((-.4, .8, -8.6), (.4, 3.1, 8.6), flat(VELVET)); p.box((15.6, 0, -4), (16.6, .8, 6), W_PINE, rot=('y', 22.5))


@prop('hat_boxes', .9)
def hat_boxes(p):
    """Four hat boxes from the capital, one open with a cloche in tissue paper."""
    def bx(x, y, z, r, h, c, c2, lid=True): p.rod('y', (x, z), y, y + h, r, fabric(c, 'stripe', c2), 8); lid and p.rod('y', (x, z), y + h, y + h + 1.4, r + .5, flat(C[c2]), 8)
    bx(-6, 0, 0, 6.4, 6, 'rose', 'cream'); bx(-5.4, 7.4, .4, 5.4, 5, 'mint', 'white'); bx(-6.2, 13.8, 0, 4.4, 4, 'lilac', 'violet'); bx(8, 0, 1, 6, 5.4, 'sky', 'white', False); p.rod('y', (8, 1), 4.6, 5.8, 5.4, SHEET('x'), 8); p.ball(8, 7.2, 1, 3.4, flat(C['wine'], mottle=.2), 4); p.rod('y', (8, 1), 5.4, 6.2, 4.4, flat(C['wine']), 8); p.box((10.4, 6.4, 3), (12, 8.4, 4.4), flat(C['ochre'])); p.rod('y', (15.6, 7), 0, 1.4, 6, flat(C['white']), 8)


@prop('diploma', .8)
def diploma(p):
    """Framed diploma for the clavichord, hung a little crooked."""
    p.box((-9, -6.4, 0), (9, 6.4, .8), M_GOLD); p.box((-8, -5.4, .8), (8, 5.4, 1), paper(PAPER), art={'south': lambda d, w, h: (d.line((w // 2 - 8, 4, w // 2 + 8, 4), fill=hx('8a1a24'), width=2), [d.line((5, y, w - 6 - y % 5, y), fill=hx('5a4a38')) for y in (8, 11, 14)], d.ellipse((w - 9, h - 8, w - 4, h - 3), fill=hx('c01a34')))})


@prop('queen_dress', 1.)
def queen_dress(p):
    """The queen's gown of Madagascar on its form: gold cloth, ermine cape, paper crown gone soft."""
    G, E = fabric('ochre', 'brocade', 'wine', dp=.2), Mat(['a8a0a8 d8d2d4 f4f0ee ffffff', '0a0810 221c26'], lambda c: (.8 + .16 * (h3(c.i, c.j, c.s, 1) - .5), ((c.i + (c.j // 6 % 2) * 4) % 8 == 2) & (c.j % 6 < 3)))
    p.lathe(0, 0, [(0, 1, 4.4), (1, 5, .8)], W_EBONY, 8); p.lathe(0, 0, [(2.6, 6, 9), (6, 11, 8), (11, 16, 6.2), (16, 19, 4.2), (19, 22, 3), (22, 26, 3.7), (26, 28.6, 3.6), (28.6, 30, 1.7)], G, 8); p.rod('y', (0, 0), 2.6, 4, 9.5, E, 8); p.rod('y', (0, 0), 20, 21.4, 3.5, M_GOLD, 8)
    p.box((-7, 3, -10), (7, 27, -4.4), fabric('wine', 'plain', dp=.25)); [p.box((s * 6, 3, -9.4), (s * 7.6, 25, -3), E) for s in (1, -1)]; p.box((-5.6, 25, -4.4), (5.6, 28.4, 3.4), E); p.box((-7.4, 2.6, -10.6), (7.4, 4.4, -9.6), E); p.rod('y', (0, 0), 30, 32, 1, W_EBONY, 8)
    p.rod('y', (0, 0), 32, 33.6, 2.8, M_GOLD, 8); [p.cube(2.5 * math.cos(a * .785), 33.6, 2.5 * math.sin(a * .785), .8, 2, .8, M_GOLD) for a in range(8)]; p.cube(0, 34, 2.9, .8, .8, .3, flat(RED))


@fam
def wreath(p, col='violet', n='1'):
    """Funeral wreath of waxed palm and paper flowers with a black ribbon; back on the wall."""
    r = np.random.default_rng(int(n)); L_ = flat('1a2a1c 2c4a30 4a7048 7a9c70', mottle=.5, scale=1); p.ring('z', (0, 0), 9, 2.8, 0, 2, L_, 16)
    for k in range(34): a = k * 6.283 / 34; q = 7.6 + r.uniform(-1.6, 1.8); p.cube(q * math.cos(a), q * math.sin(a) - .7, 2, 2 + r.random(), 1.2 + r.random(), 1 + r.random(), L_)
    for k in range(11): a = k * .571 + .2; q = 7.6 + r.uniform(-.8, .8); p.ball(q * math.cos(a), q * math.sin(a), 3, 1.3 + r.random() * .5, flat((C[col], LINEN, C['lilac'])[k % 3], mottle=.4, scale=.7), 3, 8)
    B_ = cloth('06060a 14141c 262632 44445a', 'y', 2, .3); [p.box((s * .4, -16, 2), (s * 2.8, -7, 2.8), B_, rot=('z', s * 22.5, (0, -7, 2))) for s in (1, -1)]; p.box((-3, -9.4, 2.4), (3, -6.4, 4), B_)


@prop('palm_work', .9)
def palm_work(p):
    """Table where funeral palms are woven: wire frames, waxed leaves, a glue pot, one wreath half done."""
    F = W_EBONY; p.box((-15, 12, -6), (15, 13.2, 6), F); [p.cube(s * 13.4, 0, z, 1.4, 12, 1.4, F) for s in (1, -1) for z in (-4.6, 4.6)]; p.box((-13, 13.2, -5), (13, 13.4, 5), fabric('black', 'plain')); L_ = flat('1a2a1c 2c4a30 4a7048 7a9c70', mottle=.5, scale=1)
    p.ring('y', (-5, 0), 5.4, .5, 13.4, 13.8, M_STEEL, 16); [p.cube(-5 + 5 * math.cos(a * .45), 13.6, 5 * math.sin(a * .45), 1.8, .8, 1.4, L_) for a in range(8)]; [p.ball(-5 + 5 * math.cos(a * .9), 15, 5 * math.sin(a * .9), 1, flat(C['violet']), 3) for a in range(4)]
    for k in range(9): p.box((3 + k * .3, 13.4 + k * .2, -4 + k * .7), (12, 13.7 + k * .2, -3.2 + k * .7), L_)
    p.lathe(12, 3.6, [(13.4, 15.4, 1.4)], M_COPPER); p.box((11.8, 15, 3.4), (12.2, 19, 3.8), W_PINE); p.box((1, 13.4, 3.4), (4.6, 13.9, 4.4), M_STEEL); [p.ball(4 + k * 1.6, 14, -4.6 + k % 2, .8, flat((LINEN, C['lilac'], C['violet'])[k % 3]), 3, 4) for k in range(4)]; p.box((-16, 0, 6), (-9, 1, 12), L_)


@prop('throne', 1.)
def throne(p):
    """Folding throne of the pope he never was: carved arms, scarlet velvet, keys embroidered in gold."""
    F = Mat(GOLD, metal(GOLD, base=.42, shine=.6).fn, bev=1.2, form=0); V = fabric('red', 'plain', dp=.16)
    p.box((-9, 0, -8), (9, 2, 10), W_MAHOG); [p.box((s * 6.6 - 1, 2, z - 1), (s * 6.6 + 1, 14 if z > 0 else 9, z + 1), F) for s in (1, -1) for z in (-5.6, 5.6)]; p.box((-7.4, 7, -6.6), (7.4, 9, 6.6), F); p.box((-6.4, 9, -5.6), (6.4, 11.4, 6.2), V)
    p.box((-7.4, 9, -7), (7.4, 30, -5.4), F); p.box((-6, 11, -5.5), (6, 28, -4.7), V, art={'south': lambda d, w, h: (d.line((w // 2 - 5, h // 2 + 6, w // 2 + 4, h // 2 - 5), fill=hx('ffdb4a'), width=2), d.line((w // 2 + 5, h // 2 + 6, w // 2 - 4, h // 2 - 5), fill=hx('e8e8f0'), width=2), d.ellipse((w // 2 + 2, h // 2 - 9, w // 2 + 7, h // 2 - 4), outline=hx('ffdb4a')), d.ellipse((w // 2 - 7, h // 2 - 9, w // 2 - 2, h // 2 - 4), outline=hx('e8e8f0')))}); p.box((-5, 30, -7), (5, 32, -5.4), F); p.box((-2, 32, -7), (2, 34.4, -5.4), F); p.cube(0, 31, -5.2, 1.4, 1.4, .5, flat(RED))
    for s in (1, -1): p.box((s * 5.8, 13.4, -6), (s * 8, 15, 7.4), F); p.ball(s * 6.9, 15.4, 7, 1.4, M_GOLD, 3); p.ball(s * 6.7, 31, -6.2, 1.2, M_GOLD, 3)
    p.box((-5, 2, 10), (5, 5, 16), V); p.box((-5.6, 0, 9.6), (5.6, 2, 16.6), W_MAHOG); [p.cube(s * 4.8, 2.4, 15.8, .9, 1.6, .9, M_GOLD) for s in (1, -1)]


@prop('champagne', .8)
def champagne(p):
    """Crate of champagne, four bottles out, one lying, corks, an ice bucket."""
    F = W_PINE; p.box((-9, 0, -6), (9, 1, 6), F); [p.box((-9, 1, s * 5.4), (9, 7, s * 6.2), F) for s in (1, -1)]; [p.box((s * 8.4, 1, -6), (s * 9.2, 7, 6), F) for s in (1, -1)]; Gb, Fo = glass('0c2412 1c4a28 4a8a58 b8e0b8', 235, 255, 245), M_GOLD
    def bt(x, z, y=0): p.lathe(x, z, [(y, y + 5, 1.5), (y + 5, y + 6.4, 1.1), (y + 6.4, y + 8.6, .6)], Gb); p.rod('y', (x, z), y + 7.4, y + 9.4, .75, Fo, 8); p.box((x - .9, y + 1.6, z + 1.2), (x + .9, y + 4, z + 1.6), paper(PAPER))
    [bt(-6 + i * 4, z, 1.4) for i in range(4) for z in (-2.6, 2.6) if (i, z) != (2, 2.6)]; bt(13, 2); bt(15.4, -2.4); p.rod('z', (12, 1.5), 6, 11, 1.5, Gb, 8); p.rod('z', (12, 1.5), 11, 15, .6, Fo, 8); [p.cube(11 + k * 1.7, 0, 4 + k % 2 * 13, .8, .8, .8, flat(SAND)) for k in range(4)]
    p.lathe(-15, 0, [(0, 1, 2.6), (1, 6, 3.6), (6, 7, 4)], M_SILVER); p.rod('y', (-15, 0), 6, 6.6, 3.4, flat('a8d4e4 d8f0f8 ffffff', mottle=.6, scale=.8), 8, caps='hi'); p.lathe(-14.6, .4, [(5, 8, 1.4), (8, 10.4, .6)], Gb); p.rod('y', (-14.6, .4), 9.4, 11, .75, Fo, 8)


@prop('bones_bag', .9)
def bones_bag(p):
    """Canvas bag tied with string, standing where nobody put it. It clicks."""
    Cv = cloth('4a4230 7a6e50 a89a74 d0c49c ece2c0', 'y', 5, .25, .5); p.lathe(0, 0, [(0, 2, 5), (2, 7, 5.8), (7, 11, 4.4), (11, 13, 2.2), (13, 14, 1.2), (14, 16, 2.6)], Cv, 8); p.rod('y', (0, 0), 12.8, 14, 1.6, flat(ROPE), 8); p.box((1, 6, 4.4), (4.6, 9, 5.8), flat('b0a488 dcd2b8 f8f2e0')); p.box((-3, 0, 6), (4, .3, 9), Mat('b89a70 d8bc90', lambda c: h3(c.i, c.j, 1, 1), bev=0))


@prop('letters', .55)
def letters(p):
    """Pietro Crespi's letters in a ribbon, pressed pansies, a postcard of a tower that leans."""
    for k in range(6): p.box((-7 + k % 2 * .5, k * .7, -4.6), (4 + k % 2 * .5, k * .7 + .6, 4), paper(PAPER if k % 2 else VELLUM)); 
    p.box((-2.4, 0, -4.8), (-.8, 4.6, 4.2), flat(ROSE)); p.box((-7.2, 1.6, -1), (4.8, 4.5, .4), flat(ROSE)); [p.box((-1.6 + s * .4, 4.4, -.6 - .4), (-1.6 + s * 3.4, 5.4, .4), flat(ROSE), rot=('y', s * 22.5)) for s in (1, -1)]
    p.box((6, 0, -4), (14, .4, 2), flat('88b8d8 b8d8ec'), art={'up': lambda d, w, h: (d.rectangle((0, 0, w, h), outline=hx('f8f4e8')), d.rectangle((1, h - 4, w - 2, h - 2), fill=hx('7aa060')), d.polygon([(w // 2 - 1, h - 3), (w // 2 + 1, 2), (w // 2 + 4, 2), (w // 2 + 3, h - 3)], fill=hx('f8f0e0')))}, rot=('y', -22.5)); [p.ball(7 + k * 2.4, .4, 4 + k % 2, .9, flat((C['violet'], YELP, C['violet'])[k]), 2, 4) for k in range(3)]


@prop('plane_desk', 1.)
def plane_desk(p):
    """Gaston's drawing board on trestles with set squares, a slide rule, a balsa wing, a mail-order catalogue."""
    F = W_OAK
    for s in (1, -1): p.box((s * 13 - .6, 0, -5), (s * 13 + .6, 13, -4), F); p.box((s * 13 - .6, 0, 4), (s * 13 + .6, 11.6, 5), F); p.box((s * 13 - .6, 4, -5), (s * 13 + .6, 5, 5), F)
    p.box((-13, 4, -.5), (13, 5, .5), F)
    def plan(d, w, h):
        d.rectangle((0, 0, w, h), fill=hx('1f4a80')); [d.line((x, 0, x, h), fill=hx('2c5c96')) for x in range(0, w, 6)]; [d.line((0, y, w, y), fill=hx('2c5c96')) for y in range(0, h, 6)]; c = hx('e4eef8'); y = h // 2
        d.rectangle((8, y - 3, w - 14, y + 2), outline=c); d.rectangle((14, 4, 20, h - 5), outline=c); d.rectangle((w - 18, y - 7, w - 13, y + 6), outline=c); d.line((5, y - 6, 5, y + 5), fill=c); d.line((24, 5, 40, 5), fill=c); d.line((24, 3, 24, 7), fill=c); d.line((40, 3, 40, 7), fill=c); d.ellipse((24, h - 11, 32, h - 4), outline=c)
    p.box((-16, 12.6, -8.6), (16, 13.8, 8.6), W_PINE); p.box((-14.6, 13.8, -7.4), (14.6, 14, 7.4), None, faces='up', art={'up': plan})
    p.box((6, 14, 2), (13, 14.4, 6.4), M_BRASS, rot=('y', 22.5)); p.box((-13, 14, 5), (-4, 14.6, 6.4), flat(CREAM)); p.box((-10, 14, 4.8), (-8, 14.8, 6.6), M_BRASS); [p.cube(x, 14, z, .5, 2, .5, flat(RED)) for x, z in ((-14, -7), (14, -7), (-14, 7), (14, 7))]
    p.box((-6, 14, -6.6), (12, 14.8, -3.6), flat('d8b888 f0dcb8 fff4dc')); [p.box((-5 + k * 3.2, 14.6, -6.6), (-4.4 + k * 3.2, 15.4, -3.6), W_PINE) for k in range(6)]; p.box((17, 0, -4), (19, 13, 3), paper(PAPER))


@prop('propeller', 1.1)
def propeller(p):
    """Laminated propeller leaning on the wall, a label still on its hub."""
    F = wood('4a2410 8a4a20 c07a3a e8a860', plank=1.2, rough=.6); p.box((-2.2, 17, -1.4), (2.2, 21, 1.4), F); p.rod('z', (0, 19), -1.8, 1.8, 2.4, M_BRASS, 8); [p.box((-1.6, a, -.8), (1.6, b, .8), F) for a, b in ((2, 17), (21, 36))]; [p.box((-2, a, -.5), (2, b, .5), F) for a, b in ((4, 13), (25, 34))]; [p.box((-1.9, a, -.9), (1.9, b, .9), M_BRASS) for a, b in ((1, 3), (35, 37))]; p.box((1.6, 14, .8), (4.6, 17, 1), paper(PAPER))


@prop('modern_trunk', 1.)
def modern_trunk(p):
    """Wardrobe trunk from Brussels standing open: hangers with short dresses, drawers, shoes, stickers of steamers."""
    L = leather('0e2430 1c4050 346478 6a98a8', 'e8b868'); H_ = 30
    p.box((-13, 0, -5), (-1, H_, 5), L); p.box((-12, 1, 4.6), (-2, H_ - 1, 5.2), wood(EBONY, base=.3)); p.box((1, 0, -5), (13, H_, 5), L); p.box((2, 1, 4.6), (12, H_ - 1, 5.2), fabric('cream', 'sprig', 'mint'))
    for k in range(4): p.box((2.4, 2 + k * 5, 5), (11.6, 6.4 + k * 5, 6), fabric('mint', 'plain')); p.cube(7, 4 + k * 5, 6.2, 1.6, .7, .5, M_BRASS)
    p.rod('x', (27, 5.6), -12, -2, .4, M_BRASS); [p.box((-11.4 + k * 2.4, 9 + k % 2 * 3, 5.2), (-9.4 + k * 2.4, 26, 7.4), cloth(C[c], 'y', 2, .3)) for k, c in enumerate(('mint', 'rose', 'white', 'ochre'))]; [p.box((-11 + k * 3, 1, 5.4), (-9.4 + k * 3, 3, 9), leather((LBLACK, LRED, 'c8c0b0 f4f0e8 ffffff')[k])) for k in range(3)]
    [p.box((s * 13 - .6, y, -5.4), (s * 13 + .6, y + 2, 5.4), M_BRASS) for s in (1, -1) for y in (0, 28)]; p.box((3, 24, 5.2), (11, 28, 5.8), flat('8a9cb0 dceaf2 ffffff', mottle=.4))


@prop('twins_shelf', .9)
def twins_shelf(p):
    """Shelf with everything twice: two tops, two tin horses, two slates, two sling shots, one lemonade glass."""
    F = W_OAK; p.box((-14, 0, -3.4), (14, 1, 4), F); p.box((-14, 10, -3.4), (14, 11, 4), F); [p.box((s * 13.4 - .6, 0, -3.4), (s * 13.4 + .6, 18, -2.6), F) for s in (1, -1)]
    for s in (-1, 1):
        q = s * 7; H_ = flat(('3a1a0c 7a3a1c b86a3a', '1a1a24 3a3a4c 6a6a80')[s > 0]); p.box((q - 2.6, 13, -1), (q + 2, 15.6, 1), H_); p.box((q + 1.4, 14.6, -.8), (q + 3, 18, .8), H_); p.box((q + 2, 16.6, -.7), (q + 4.4, 18, .7), H_); [p.box((q + u, 11.6, z - .4), (q + u + .8, 13.2, z + .4), H_) for u in (-2.6, 1) for z in (-.6, .6)]; p.box((q - 3.4, 11, -1.8), (q + 3.4, 11.7, 1.8), flat(BLUEP if s > 0 else RED))
        p.lathe(q + s * 3.4, 1, [(1, 1.8, .3), (1.8, 3, 1.4), (3, 4.4, 1.8), (4.4, 5, .5)], fabric('red' if s < 0 else 'blue', 'stripe', 'ochre')); p.box((q - 2.6, 1, -2.4), (q + 2.6, 7.4, -1.8), flat('1a2226 2a363c 3c4a52'), art={'south': lambda d, w, h, s=s: d.text((1, 2), 'A' if s < 0 else 'J', fill=hx('e8ece8'))}); p.box((q - .4, 1, 2), (q + .4, 3, 2.8), F); [p.box((q + u * .8 - .3, 3, 2), (q + u * .8 + .3, 5.6, 2.8), F) for u in (-1, 1)]
    p.rod('y', (0, 1), 1, 6, 1.3, glass('d8c860 f0e8a0 fff8d0', 130, 240, 180), 8)


@prop('party_table', 1.)
def party_table(p):
    """What is left of a feast: turkey carcass, piles of plates, glasses, dice, a paper crown, an unpaid bill."""
    F = W_WALNUT; p.box((-16, 12, -8), (16, 13.2, 8), F); [p.cube(s * 14, 0, z, 1.6, 12, 1.6, F) for s in (1, -1) for z in (-6.4, 6.4)]; p.box((-16.3, 9, -8.3), (16.3, 13.4, 8.3), fabric('white', 'check', 'rose')); W = china(CHINA, RED, lambda c: (np.hypot(c.W[..., 0] - c.ctr[0], c.W[..., 2] - c.ctr[2]) > 2.6) * .7); T = flat('4a1e08 8a4414 c4762c eab060', mottle=.3)
    p.rod('y', (-3, 0), 13.4, 13.9, 6, M_SILVER, 16); p.ball(-3, 15.6, 0, 3.6, T, 4, 8, .7); [p.box((-3 + s * 2.6, 15, 1), (-3 + s * 5.6, 17, 3), T, rot=('z', s * 22.5)) for s in (1, -1)]; [p.box((-3 + s * 5.6, 16.4, 1.6), (-3 + s * 7.6, 17, 2.4), flat('e8dcc8 fffaf0'), rot=('z', s * 22.5)) for s in (1, -1)]
    for k in range(7): p.rod('y', (9.6 + (k % 3) * .3, -4 + k % 2 * .3), 13.4 + k * .55, 13.8 + k * .55, 3.2, W, 8)
    for x, z, c in ((5, 4, C['wine']), (8, 1.4, GLASSW), (-10, 4.4, C['wine']), (-12.6, -2, GLASSW), (2.6, -5, C['wine'])): p.lathe(x, z, [(13.4, 13.7, 1), (13.7, 15.4, .3), (15.4, 17.6, 1.1)], glass(c, 150, 250, 210))
    p.lathe(-12.8, 4, [(13.4, 18, 1.5), (18, 21, .7)], glass('0c2412 1c4a28 4a8a58 b8e0b8', 235, 255, 245)); p.rod('y', (12, 4.6), 13.4, 15.6, 2.6, M_GOLD, 8); [p.cube(5 + k * 1.6, 13.4, 6.4, 1, 1, 1, flat('e8e0d0 ffffff'), art={'up': lambda d, w, h: d.point([(0, 0), (1, 1)], hx('1a1a1a'))}) for k in range(2)]; p.box((-8, 13.4, 4), (-5, 13.7, 7.6), paper(PAPER, (2, .6))); [p.box((-6 + k * 4, 13.4, -7 + k % 2), (-4 + k * 4, 14.4, -6 + k % 2), flat('e8dcc8 fffaf0')) for k in range(4)]


@prop('empty_mirror', 1.)
def empty_mirror(p):
    """Standing mirror frame without a glass."""
    F = W_MAHOG; [p.box((s * 7 - .7, 2, -.7), (s * 7 + .7, 31, .7), F) for s in (1, -1)]; p.box((-7.7, 2, -.7), (7.7, 3.4, .7), F); p.box((-7.7, 30, -.7), (7.7, 31.6, .7), F); p.box((-4, 31.6, -.6), (4, 33.4, .6), F, art={'south': _inlay, 'north': _inlay}); p.box((-1.4, 33.4, -.5), (1.4, 35, .5), F)
    for s in (1, -1): p.box((s * 9 - .6, 0, -.7), (s * 9 + .6, 22, .7), F); p.box((s * 9 - .8, 0, -6), (s * 9 + .8, 1.6, 6), F); p.cube(s * 8, 18, 0, 1.4, 1, 1, M_BRASS)
    p.box((-9, 3, -.5), (9, 4, .5), F)


@prop('washing', 1.)
def washing(p):
    """Low bench of the bath: gourd halves, soap, towels, a pair of clogs, a straw hat nobody came back for."""
    F = W_PINE; p.box((-13, 5.6, -4), (13, 6.8, 4), F); [p.box((s * 10 - .7, 0, -3.4), (s * 10 + .7, 5.6, 3.4), F) for s in (1, -1)]; G = flat('5e3a14 9a6a2a cfa050 f0d490', mottle=.4)
    p.lathe(-9, 0, [(6.8, 7.6, 1.8), (7.6, 9.4, 3)], G); p.rod('y', (-9, 0), 9.2, 9.4, 2.5, flat('6a9cb8 a8d4e4'), 8, caps='hi'); p.lathe(-3.4, 1, [(6.8, 7.4, 1.4), (7.4, 8.6, 2.2)], G); p.box((1, 6.8, -1), (3.4, 7.8, 1.4), flat('b8d0b0 dcecd0 f8fff0')); p.box((5, 6.8, -3), (12, 9.4, 3), fabric('white', 'stripe', 'blue')); p.box((5.4, 9.4, -2.6), (11.4, 11, 2.6), fabric('white', 'stripe', 'sky'))
    for k in (0, 1): p.box((-4 + k * 3.4, 0, 5), (-1.4 + k * 3.4, 1.2, 10.6), F); p.box((-4 + k * 3.4, 1.2, 7), (-1.4 + k * 3.4, 2.6, 8.6), leather(LEATH))


@prop('refuge_nest', 1.)
def refuge_nest(p):
    """The last lovers' camp: mattress on the floor, unmade, books as a bedside table, an empty jam jar with a light."""
    p.box((-13, 0, -15), (13, 3.2, 15), Mat('8a8270 c4bca4 ece6d4 8a9ab8', lambda c: .7 - .25 * (c.i % 5 == 0) + .2 * (vn(c.L[..., 0] / 4, c.L[..., 2] / 4, 0, 3) - .5), bev=.4)); p.box((-12.6, 3, -14.6), (12.6, 4, 14.6), SHEET('x', .24, 5)); p.box((-13.4, 2.6, 1), (4, 5, 15.4), fabric('ochre', 'knit', 'wine')); p.box((-2, 4.4, -1), (9, 5.8, 6), fabric('ochre', 'knit', 'wine'), rot=('y', 22.5))
    p.box((-11.4, 4, -13.4), (-1.4, 6.4, -7), SHEET('x')); p.box((1, 4, -14), (11, 6, -7.6), SHEET('x'), rot=('y', 22.5)); y = 0
    for k, c in enumerate((LEATH, LGREEN, LRED, NAVY, LEATH)): p.box((15.4 + k % 2 * .6, y, -13 + k % 3 * .3), (22 + k % 2 * .6, y + 1.8, -7.6 + k % 3 * .3), leather(c)); y += 1.8
    p.rod('y', (18.6, -10), 9, 12, 1.4, glass(GLASSW, 80, 235, 150), 8); flame(p, 18.6, 9.4, -10, 1.2); p.box((15, 0, 2), (21, .4, 8), paper(PAPER, (3, .6)), rot=('y', 22.5)); p.lathe(17, 11, [(0, 1, 2), (1, 3.4, 2.8)], flat('8a1c14 c8443a e88a70')); p.box((14.6, 0, 13), (17, 1, 17), flat(ROSE)); p.box((18, 0, 13.6), (20.4, 1, 17.6), flat(ROSE), rot=('y', 22.5))


@prop('moses_basket', .9)
def moses_basket(p):
    """Small basket, ready, empty; a ribbon on the handle."""
    W = wicker(WICK); p.box((-5, 1, -8), (5, 2, 8), W); [p.box((s * 4.6, 1, -8), (s * 5.6, 6, 8), W) for s in (1, -1)]; [p.box((-5, 1, s * 7.4), (5, 6.6, s * 8.4), W) for s in (1, -1)]; p.box((-4.6, 2, -7.4), (4.6, 4.4, 7.4), SHEET('x')); p.box((-4.4, 4.2, -1), (4.4, 5.2, 7), fabric('sky', 'sprig')); p.box((-3, 4.2, -6.6), (3, 5.4, -3.4), SHEET('x')); [p.box((s * 5 - .4, 5, -.6), (s * 5 + .4, 11, .6), W) for s in (1, -1)]; p.box((-5, 10.4, -.6), (5, 11.4, .6), W); p.box((-1.4, 9.4, -.9), (1.4, 12.2, .9), flat(BLUEP))


@prop('pot_stool', 1.)
def pot_stool(p):
    """Gilt stool with a purple cushion, for something that must not touch the floor."""
    [p.cube(s * 4.4, 0, z, 1.2, 5.6, 1.2, M_GOLD) for s in (1, -1) for z in (-4.4, 4.4)]; p.box((-5.6, 5.2, -5.6), (5.6, 6.2, 5.6), M_GOLD); p.box((-5, 6.2, -5), (5, 8.3, 5), fabric('violet', 'brocade', 'gold')); [p.ball(s * 5, 6.6, z, .8, M_GOLD, 3) for s in (1, -1) for z in (-5, 5)]


@prop('baldachin', 1.)
def baldachin(p):
    """Little velvet canopy for a wall, tassels, gold fringe."""
    V, D = fabric('red', 'plain', dp=.2), cloth(C['wine'], 'y', 3, .32); p.box((-11, 14, 0), (11, 15.6, 12), Mat(GOLD, metal(GOLD, base=.45).fn)); p.box((-10.6, 10, 11), (10.6, 14, 12), V); [p.box((s * 10, 10, 0), (s * 11, 14, 12), V) for s in (1, -1)]; [p.cube(-9 + k * 3, 8.8, 11.6, .7, 1.4, .7, M_GOLD) for k in range(7)]; p.box((-10, -14, 0), (10, 14, 1.2), D); [p.box((s * 8, -14, .8), (s * 10.4, 14, 3), D) for s in (1, -1)]; p.ball(0, 17, 6, 1.6, M_GOLD, 4); p.box((-3, 15.6, 11), (3, 17.4, 12), M_GOLD)


@fam
def one_doll(p, dress='rose'):
    """A single doll sitting on the floor."""
    _doll(p, 0, 0, 0, 0, C[dress], _HAIR[len(dress) % 4], 1.05)


@prop('gourd', .7)
def gourd(p):
    """Half a calabash for pouring water over oneself."""
    G = flat('5e3a14 9a6a2a cfa050 f0d490', mottle=.4); p.lathe(0, 0, [(0, 1, 2.4), (1, 3, 4)], G); p.rod('y', (0, 0), 2.6, 2.9, 3.4, flat('6a9cb8 a8d4e4'), 8, caps='hi'); p.box((3.6, 1.6, -.8), (9, 2.8, .8), G)


@prop('broken_tiles', 1.)
def broken_tiles(p):
    """Roof tiles and lath on the floor, and the hat of the man who came with them."""
    T = flat('5a1c14 8a3a28 b8583c d8805c', mottle=.4, scale=1.4); r = np.random.default_rng(11)
    for k in range(17): x, z = r.uniform(-11, 11), r.uniform(-9, 9); l = r.uniform(2, 5); p.box((x - l / 2, 0, z - 1.4), (x + l / 2, r.uniform(.5, 1.6), z + 1.4), T, rot=('y', 22.5 * int(r.integers(-2, 3))))
    for k in range(5): x, z = r.uniform(-9, 6), r.uniform(-7, 7); p.box((x - 5, .4, z - .4), (x + 5, 1.2, z + .4), W_PINE, rot=('y', 22.5 * int(r.integers(-2, 3))))
    p.rod('y', (7, 6), .6, 1.1, 4.4, wicker(WICK), 8); p.rod('y', (7, 6), 1.1, 3.6, 2.4, wicker(WICK), 8); p.rod('y', (7, 6), 1.1, 1.9, 2.5, flat(LBLACK), 8)


# ------------------------------------------------------------------ porch and front
@prop('rail_x', 1.34)
def rail_x(p):
    """Four metres of porch railing: crossed braces under a broad plank.  1 unit = 8.4 cm."""
    F = wood('2a160c 4a2a18 6e4226 94603a b8845a', rough=.9); p.box((-23.8, 10.4, -1.5), (23.8, 11.4, 1.5), F); p.box((-23.8, 1, -.5), (23.8, 2, .5), F); p.box((-23.8, 9.6, -.6), (23.8, 10.4, .6), F)
    for k in range(6):
        x = -18.6 + k * 7.44; p.box((x - 4.4 if k else -23.8, 2, -.6), (x - 3.4, 9.6, .6), F)
        for q in (1, -1): p.box((x - 5.3, 5.4, -.4 + q * .06), (x + 5.3, 6.3, .4 + q * .06), F, rot=('z', q * 45))
    p.box((23.2, 1.6, -.6), (23.8, 10, .6), F)


@fam
def begonia(p, kind='1', pot='clay'):
    """Begonia in a pot: big slanted leaves, dark and silver or red below, sprays of small flowers."""
    r = np.random.default_rng(int(kind) * 13); P_ = {'clay': CLAYPOT, 'tin': metal('5a6470 8a949e b8c0c8 e0e6ea', base=.5), 'blue': china(CHINA, BLUE, lambda c: ((c.i + c.j) % 6 == 0) * .8), 'red': flat('5a120c 8a2218 b83a28 d8604a')}[pot]
    p.lathe(0, 0, [(0, 1, 2.6), (1, 5, 3.4), (5, 6.4, 4.2)], P_, 8); p.rod('y', (0, 0), 6, 6.3, 3.6, flat('2a1a10 4a3020'), 8, caps='hi')
    A_, B_ = (('14281c 2c4a34 5a7a60 a8c0a4', '4a1420 7a2434 a84a58'), ('1c3a1c 3a6a34 6a9a58 a8cc88', '8a2a34 b84a54 d87a80'), ('2a1420 4a2438 7a4460 b088a0', '5a1428 8a2a40'), ('12301c 1f5230 3c8048 78b070', '3a5a34 6a8a54'))[int(kind) % 4]
    Lf = Mat([A_, B_], lambda c: (.5 + .35 * (vn(c.i / 1.7, c.j / 1.7, c.s, 2) - .5) + .24 * ((c.i + c.j) % 4 == 0), (np.minimum(np.minimum(c.i, c.w - 1 - c.i), np.minimum(c.j, c.h - 1 - c.j)) == 0).astype(int)), bev=.3)
    for k in range(13):
        a = k * 2.4 + r.random(); q = 1.6 + (k % 4) * 1.35; y = 8 + (12 - k) * .42 + r.random() * 1.4; x, z = q * math.cos(a), q * math.sin(a); p.box((x * .5 - .2, 6, z * .5 - .2), (x * .5 + .2, y, z * .5 + .2), flat(B_)); w_ = 1.9 + r.random() * 1.2
        with p.at(x, y, z, 'y', 22.5 * int(r.integers(0, 8))): p.box((-w_, 0, -w_ * .8), (w_, .35, w_), Lf); p.box((w_ * .5, -.8, -w_ * .5), (w_ * 1.35, .1, w_ * .7), Lf)
    Fl = flat(('b83a6a e06a90 ffa8bc ffdce4', 'c84a20 f07a3a ffb070 ffe0b8', 'd8d0d8 f4eef2 ffffff', 'a81c2c d83a40 ff7a70 ffc0b0')[(int(kind) // 2) % 4])
    for k in range(4): a = k * 1.7 + .5; x, z, y = 2.6 * math.cos(a), 2.6 * math.sin(a), 14 + r.random() * 2.4; p.box((x * .7 - .15, 9, z * .7 - .15), (x * .7 + .15, y, z * .7 + .15), flat(B_)); [p.cube(x * .7 + r.uniform(-1.5, 1.5), y + r.uniform(-1.2, .8), z * .7 + r.uniform(-1.5, 1.5), 1.1, .9, 1.1, Fl) for _ in range(6)]


begonia.scale = .85


@prop('fern_hang', 1.)
def fern_hang(p):
    """Fern in a wire basket on three cords; hangs."""
    p.lathe(0, 0, [(6, 7, 2.4), (7, 10, 3.8)], flat('3a2a18 5a4428 86683c b89a64', mottle=.6, scale=.9), 8); [p.box((x - .12, 9, z - .12), (x + .12, 22, z + .12), flat(ROPE)) for x, z in ((2.4, 0), (-1.2, 2), (-1.2, -2))]; p.cube(0, 21.4, 0, 3.6, .5, 3.6, M_IRON); p.cube(0, 22, 0, .3, 2, .3, M_IRON); g = flat('1c4422 2f7038 54a050 8ccc74', mottle=.5, scale=1.1)
    fern(p, 0, 9.6, 0, 9.6, g, 8)
    for k in range(9):
        with p.at(0, 9, 0, 'y', 22.5 + k * 45 - (k > 7) * 22.5):
            for a, y in ((3, 0), (4.6, -2), (5.6, -4.4), (6, -6.8)): p.box((a - 1, y - .2, -.7), (a + 1, y + .9, .7), g)


@prop('aloe_loaf', .9)
def aloe_loaf(p):
    """The aloe branch and the loaf that hung over the door since the founding, on one red thread."""
    G = flat('24482c 3c7048 6aa070 a8d0a0', mottle=.3); p.cube(0, 14, 0, 1, 3, .8, M_IRON); p.box((-.2, 6, -.2), (.2, 15, .4), flat(RED))
    for k, (a, l) in enumerate(((0, 11), (22.5, 10), (-22.5, 10), (45, 7), (-45, 7))): p.box((-1, -l + 7, -.2), (1, 7, .9), G, rot=('z', a, (0, 7, 0))); p.box((-.5, -l + 5.6, 0), (.5, -l + 7.4, .7), G, rot=('z', a, (0, 7, 0)))
    p.box((3.4, 1, 0), (9, 5.4, 2.4), flat(BREAD, mottle=.4)); p.box((4.2, .4, .1), (8.2, 6, 2.6), flat(BREAD, mottle=.4)); [p.box((4.6 + k * 1.3, 1.4, 2.5), (5.1 + k * 1.3, 5, 2.8), flat('f4cc7e fdeab4')) for k in range(3)]; p.box((6, 5.6, .8), (6.4, 14.4, 1.2), flat(RED), rot=('z', 22.5, (6.2, 5.6, 1)))


@prop('sacred_heart', .62)
def sacred_heart(p):
    """Sacred Heart for the niche: red mantle, open breast with a flaming heart, rays, two vigil lights."""
    p.rod('y', (0, 0), 0, 2, 6, M_GOLD, 8); W, V = cloth(LINEN, 'y', 3, .2), cloth(VELVET, 'y', 3.4, .28); p.lathe(0, 0, [(2, 4, 4.8), (4, 13, 3.8), (13, 20, 3.3)], W, 8); [p.box((s * 2, 4, -2.6), (s * 5, 20.6, 2.6), V) for s in (1, -1)]; p.box((-4, 5, -3.6), (4, 21, -1.6), V); p.box((-2, 21.6, -2), (2, 26, 2), P.SKIN, art={'south': lambda d, w, h: (d.point([(2, 4), (w - 3, 4)], hx('2a1a10')), d.rectangle((1, h - 3, w - 2, h), fill=hx('6a3a1c')))}); p.box((-2.3, 24, -2.4), (2.3, 26.8, 1.6), flat('4a2414 7a4424')); p.box((-2.4, 20, -2.6), (2.4, 25, -1), flat('4a2414 7a4424'))
    p.box((-1.5, 15.4, 3), (1.5, 18, 4), flat(RED), light=11); p.box((-.9, 14.6, 3.1), (.9, 15.6, 3.9), flat(RED), light=11); p.box((-.5, 18, 3.2), (.5, 19.6, 3.8), P.FIRE, light=14); [p.box((-.2, 16.6, 2.9), (.2, 21.6, 3.1), M_GOLD, rot=('z', a, (0, 16.6, 3)), light=8) for a in range(0, 360, 45)]; p.ring('z', (0, 24), 4.6, .6, -2.8, -2.4, M_GOLD, 16)
    for s in (1, -1): p.box((s * 3, 13, 1), (s * 6.4, 15, 2.6), W, rot=('z', s * 22.5)); p.rod('y', (s * 7, 2), 0, 3, 1.1, glass(VELVET, 160, 250, 210), 8); flame(p, s * 7, 2.6, 2)


@prop('rot_heap', 1.)
def rot_heap(p):
    """Collapsed roof: beams, broken tiles, plaster, ferns starting on it."""
    r = np.random.default_rng(23); T = flat('4a1c14 7a3626 a45a40 c08468', mottle=.6, scale=1.4); M = flat('1c2c10 34501c 527a2c 7aa040', mottle=.7, scale=1.2); B_ = wood('1c1610 332a1e 50432f 6e5e44 8a7a5c', rough=1.4)
    for k in range(46): x, z = r.normal(0, 8), r.normal(0, 7); x, z = max(-19, min(19, x)), max(-17, min(17, z)); h = max(0, 5 - math.hypot(x, z) * .38) * r.random(); l = r.uniform(2, 5); p.box((x - l / 2, 0, z - 1.6), (x + l / 2, h + r.uniform(.6, 1.6), z + 1.6), (T, T, flat('8a8472 b4ae9c dcd6c6', mottle=.5), M)[int(r.integers(4))], rot=('y', 22.5 * int(r.integers(-2, 3))))
    for k in range(5): x, z = r.uniform(-8, 8), r.uniform(-8, 8); p.box((x - 12, 2 + k, z - .8), (x + 12, 3.6 + k, z + .8), B_, rot=('z', 22.5 * (k % 2 * 2 - 1)) if k < 3 else ('y', 45))
    fern(p, 4, 4, 5, 7, flat(LEAF, mottle=.5)); fern(p, -7, 3, -4, 6, flat(LEAF, mottle=.5))


@prop('cleaning_small', .8)
def cleaning_small(p):
    """Bucket of quicklime with a brush across it."""
    p.lathe(0, 0, [(0, 1, 3), (1, 6, 3.8), (6, 6.8, 4.1)], M_STEEL); p.rod('y', (0, 0), 5.8, 6.3, 3.5, flat('dcd8cc f8f6f0 ffffff', mottle=.2), 8, caps='hi'); p.box((-6, 6.8, -.6), (6, 7.8, .6), W_PINE); p.box((4, 6.4, -1.4), (7.6, 8, 1.4), fur('8d8fae d4d5e0 fbfaf6')); p.box((-4, 0, 4), (2, .3, 7), flat('dcd8cc f8f6f0 ffffff'))


# ------------------------------------------------------------------ street grilles, more kitchen, more walls
@fam
def reja(p, n='2'):
    """Cage of turned spindles for a street window n blocks wide and 3 high; its back stands on the wall."""
    F = wood('1c0f0a 341c12 52301e 74482c 9a6a42', rough=.8); n = int(n); x = n * 8 / 1.1; D = 11
    for y in (0, 14.6, 29.2, 41.4): p.box((-x, y, D - 1.4), (x, y + 1.3, D), F); [p.box((s * (x - 1.4), y, 0), (s * x, y + 1.3, D), F) for s in (1, -1)]
    m = 5 if n == 2 else 7
    for i in range(m):
        u = -x + 1.4 + (i + .5) * (2 * x - 2.8) / m; p.rod('y', (u, D - .7), 1, 42, .34, F); [p.rod('y', (u, D - .7), y, y + 2.6, .75, F, 4) for y in (6.6, 20.8, 34.6)]
    for s in (1, -1): p.cube(s * (x - .7), 0, D - .7, 1.5, 43, 1.5, F); [p.rod('y', (s * (x - .7), z), 1, 42, .34, F) for z in (3, 6.4)]; p.ball(s * (x - .7), 43.4, D - .7, 1, F, 3)
    p.box((-x, 42.4, 0), (x, 43.6, D + .4), F); p.box((-x - .4, -1, 0), (x + .4, 0, D + .4), F)


reja.scale = 1.1


@prop('shrine', 1.)
def shrine(p):
    """Niche of plaster and tile for a wall: blue back with gold stars, brick hood, little step."""
    W_ = flat('c8c4b8 e6e2d8 f8f6f0 ffffff', mottle=.12); T = flat('6a2218 9a4028 c86a48 e0906a', mottle=.35); p.box((-8, 0, 0), (8, 2, 9), W_); p.box((-6.4, -1.4, 0), (6.4, 0, 6.6), W_); p.box((-4, -2.8, 0), (4, -1.4, 4), W_)
    p.box((-7, 2, 0), (7, 26, .8), Mat(['1a2c5c 2c4a8a 4a6ab0', GOLD], lambda c: (.5 + .2 * (vn(c.i / 3, c.j / 3, 1, 1) - .5), ((c.i % 9 == 4) & (c.j % 9 == 4)).astype(int)))); [p.box((s * 6.6, 2, 0), (s * 8, 24, 8), W_) for s in (1, -1)]; p.box((-8, 24, 0), (8, 26, 8), W_); p.box((-5, 22.6, 6.6), (5, 24, 8), W_)
    for k in range(4): p.box((-9.4 + k * 1.6, 26 + k * 1.4, 0), (9.4 - k * 1.6, 27.4 + k * 1.4, 10 - k * 1.2), T)
    p.box((-.4, 31.4, 1), (.4, 36, 1.8), M_IRON); p.box((-1.6, 33.6, 1), (1.6, 34.4, 1.8), M_IRON)


@prop('chopping', 1.)
def chopping(p):
    """Work bench of the kitchen: plantains, a plucked hen, onions, knife, a mortar, a coffee mill, peelings on the floor."""
    F = W_PINE; p.box((-17, 12, -5.6), (17, 13.4, 5.6), F); [p.cube(s * 15, 0, z, 1.8, 12, 1.8, F) for s in (1, -1) for z in (-4, 4)]; p.box((-15, 4, -4), (15, 5, 4), F); G = flat('2f5c1c 4f8427 7db038 abd052')
    [p.box((-15 + k * 1.3, 13.4, -4), (-14 + k * 1.3, 14.6, 3), G) for k in range(5)]; p.box((-7.6, 13.4, -4.4), (3.6, 14.2, 4.4), W_OAK); H_ = flat('b88a6a e4bc98 f8dcc0 fff0e0', mottle=.2); p.ball(-2.4, 16, 0, 2.8, H_, 4, 8, .75); [p.box((-2.4 + s * 2, 15, 1.4), (-2.4 + s * 3, 16, 4.6), H_) for s in (1, -1)]; p.box((1.2, 14.2, -3), (2, 14.6, 3), M_STEEL); p.box((1, 14.2, 3), (2.2, 15, 5.4), W_WALNUT)
    [p.ball(5.4 + k % 3 * 2.2, 14.6, -2.6 + k // 3 * 2.4, 1.2, flat(('6a1a3a a03a5e d87a94', 'b8862e e8c060 fff0b0')[k % 2]), 3) for k in range(5)]; p.lathe(13.6, -1.8, [(13.4, 14.6, 1.6), (14.6, 17.4, 2.4)], flat('4a4a44 6a6a60 8c8c80 aeae9e', mottle=.6)); p.box((13.4, 16, -2), (14.2, 21, -1.2), W_PINE, rot=('z', -22.5))
    p.box((11.4, 13.4, 2), (15, 16.4, 5), W_WALNUT); p.rod('y', (13.2, 3.5), 16.4, 17.8, 1.4, M_BRASS, 8); p.box((13, 17.8, 3.3), (16, 18.4, 3.7), M_IRON); p.lathe(-10, 0, [(5, 9, 3.4), (9, 10, 3.9)], wicker(WICK)); [p.ball(-10 + math.cos(k * 1.3) * 2, 10.4, math.sin(k * 1.3) * 2, 1.4, flat('7a5a30 b08a50 d8b880', mottle=.3), 3) for k in range(5)]; p.lathe(6, 0, [(5, 6, 2), (6, 10, 3.6)], M_COPPER)
    r = np.random.default_rng(4); [p.box((x, 0, z), (x + 1.6, .3, z + .6), G if k % 2 else flat('7a5a30 b08a50'), rot=('y', 22.5 * (k % 5 - 2))) for k, (x, z) in enumerate(zip(r.uniform(-12, 10, 9), r.uniform(5, 10, 9)))]


@prop('cheese_shelf', 1.)
def cheese_shelf(p):
    """Hanging shelf with cheeses in rind, jars of guava jelly, a mouse trap."""
    F = W_PINE; [p.box((s * 14 - .3, 0, -3), (s * 14 + .3, 20, -2.4), flat(ROPE)) for s in (1, -1)]; [p.box((s * 14 - .3, 0, 2.4), (s * 14 + .3, 20, 3), flat(ROPE)) for s in (1, -1)]; p.box((-15, 0, -4), (15, 1, 4), F); p.box((-15, 9, -4), (15, 10, 4), F); Q = flat('9a6a1c d09a34 f0c860 ffeaa0', mottle=.3)
    for x, r, h in ((-10.6, 3.4, 2.6), (-10.2, 2.8, 5), (-3, 3.4, 3)): p.rod('y', (x, 0), 1 if h != 5 else 3.6, 1 + h if h != 5 else 5.6, r, Q, 8)
    p.box((-3, 1.2, 2), (1, 3.8, 3.7), flat('fff0b0 fffbe0')); [p.lathe(3.4 + k * 3, 0, [(1, 4, 1.3), (4, 4.6, 1)], glass(('7a1018 b82a2a e8604a', 'a45c0c e09a2a ffd06a')[k % 2], 220, 255, 240)) for k in range(4)]; [p.rod('y', (3.4 + k * 3, 0), 4.6, 5.2, 1.4, fabric(('red', 'white')[k % 2], 'check'), 8) for k in range(4)]
    [p.lathe(-12 + k * 4, 0, [(10, 14, 1.6), (14, 15, 1.2)], CLAYPOT) for k in range(4)]; p.box((5, 10, -2), (12, 12.4, 2), flat(BREAD, mottle=.4)); p.box((6, 12.4, -1.6), (11, 13.4, 1.6), flat(BREAD, mottle=.4))


@prop('uniform_line', 1.)
def uniform_line(p):
    """Line with school pinafores, stockings and one nun's cap."""
    p.rod('x', (24, 0), -23, 23, .3, flat(ROPE)); r = np.random.default_rng(9)
    for i, x in enumerate((-19, -11.4, -4, 3.6, 11, 18.4)):
        if i == 3: [p.box((x + s * 1.4 - .8, 10, -.4), (x + s * 1.4 + .8, 24, .4), cloth(C['black'], 'y', 2)) for s in (1, -1)]; continue
        if i == 5: p.box((x - 3.4, 18, -1), (x + 3.4, 24, 1), cloth(LINEN)); p.box((x - 5, 20, -.4), (x + 5, 22, .4), cloth(LINEN)); continue
        c = C[('blue', 'white')[i % 2]]; p.box((x - 2.4, 16, -.6), (x + 2.4, 24, .6), cloth(c, 'y', 2.4)); p.box((x - 3.4, 8, -.8), (x + 3.4, 16.4, .8), cloth(c, 'y', 1.8, .32)); [p.box((x + s * 2.2, 19, -.5), (x + s * 4.2, 24, .5), cloth(LINEN, 'y', 2)) for s in (1, -1)]; p.box((x - 1.6, 22, .6), (x + 1.6, 24, 1), flat(RED if i % 2 else LINEN))
    for x in (-22.6, 22.6): p.cube(x, 23, 0, .8, 2, .8, M_IRON)


@prop('palm_pot', 1.)
def palm_pot(p):
    """Areca palm in a glazed pot, two metres high."""
    p.lathe(0, 0, [(0, 1.4, 4), (1.4, 8, 5.4), (8, 10, 4.8), (10, 11.4, 5.8)], flat('14403c 1f6a62 3a9a8c 8ad4c4', mottle=.3), 8); p.rod('y', (0, 0), 10.4, 11, 5, flat('2a1a10 4a3020'), 8, caps='hi'); St = flat('5a6a2a 8a9a44 b8c878 e0e8a8'); g = flat('1c4422 2f7038 54a050 9ad47c', mottle=.4, scale=1.4)
    for k in range(6): a = k * 1.05; x, z = 1.8 * math.cos(a), 1.8 * math.sin(a); p.rod('y', (x, z), 11, 17 + k % 3 * 3, .5, St)
    for k in range(11):
        q = 7 + h3(k, 1, 1, 3) * 6; t = 1 + h3(k, 2, 1, 3) * .7; y = 17 + h3(k, 3, 1, 3) * 5
        with p.at(0, 0, 0, 'y', (k % 16) * 45 + (22.5 if k > 7 else 0)):
            for a, b, h in ((.1, .34, .24), (.28, .56, .52), (.5, .78, .62), (.72, .96, .46), (.9, 1.08, .2)):
                p.box((a * q, y + h * q * t, -.25), (b * q, y + h * q * t + .35, .25), g); [p.box((a * q + .3, y + h * q * t - .5, s * .3), (b * q - .3, y + h * q * t + .1, s * (2.6 - abs(.55 - b) * 2)), g) for s in (1, -1)]


@prop('cart_tea', 1.)
def cart_tea(p):
    """Serving trolley: lemonade jug, glasses upside down, cakes under a glass bell."""
    F = W_WALNUT
    for y in (4, 12.6): p.box((-9, y, -5), (9, y + .8, 5), F); p.box((-9, y + .8, -5), (9, y + 1.6, -4.4), F); p.box((-9, y + .8, 4.4), (9, y + 1.6, 5), F)
    [p.rod('y', (s * 8.2, z), 1.6, 15, .5, M_BRASS) for s in (1, -1) for z in (-4.4, 4.4)]; [p.rod('x', (1.6, z), *sorted((s * 7.6, s * 8.8)), 1.6, M_BRASS, 8) for s in (1, -1) for z in (-4.4, 4.4)]; p.box((9, 14, -4.6), (11, 14.8, 4.6), M_BRASS)
    p.lathe(-5, 0, [(13.4, 14, 1.4), (14, 18, 2), (18, 19.4, 1.4)], glass('d8c860 f0e8a0 fff8d0', 130, 240, 180)); p.box((-3.2, 15, -.4), (-2, 18, .4), CRYSTAL); [p.rod('y', (-1.4 + k % 3 * 2, 2.6 - k // 3 * 2), 13.4, 15.4, .8, CRYSTAL, 8) for k in range(5)]; p.rod('y', (5, .6), 13.4, 14, 3.2, china(CHINA, BLUE), 8); [p.cube(5 + math.cos(k * 1.57) * 1.5, 14, .6 + math.sin(k * 1.57) * 1.5, 1.6, 1.2, 1.6, flat((ROSE, BREAD, 'f0e0c0 fff8e8', CARAM)[k])) for k in range(4)]; p.lathe(5, .6, [(14, 17, 2.8), (17, 18, 1.8)], glass(GLASSW, 50, 220, 120)); p.ball(5, 18.6, .6, .6, M_BRASS, 3); [p.rod('y', (-5 + k * 4, 0), 4.8, 6 + k, 2.2, china(CHINA, RED), 8) for k in range(3)]


@prop('etagere', 1.)
def etagere(p):
    """Three-tier corner stand: shells, a stereoscope, a ship in a bottle, a small bust."""
    F = W_MAHOG; [p.rod('y', (x, z), 0, 30, .6, F, 4) for x, z in ((-6, 5), (6, -5), (-6, -5))]
    for y in (3, 13, 23): p.box((-6.6, y, -5.6), (3, y + 1, 5.6), F); p.box((3, y, -5.6), (6.6, y + 1, 0), F)
    p.lathe(-2, -2, [(24, 25, 1.8), (25, 28, 1), (28, 31.4, 1.6)], flat('c8c0b0 ece6da ffffff')); p.rod('x', (15.6, -1), -5, 3, 1.7, glass(GLASSW, 60, 230, 130), 8); p.box((-3.6, 14.8, -1.5), (.6, 15.6, -.5), W_WALNUT); p.box((-2.6, 15.6, -1.1), (-.2, 17, -.9), flat('ffffff')); p.box((-5, 14, 2.6), (-1, 16.4, 4.6), W_WALNUT); p.ball(-3, 5.4, 0, 1.8, flat('d89a80 f8d0b8 fff0e4', mottle=.4), 3); p.ball(2, 5, -2.4, 1.4, flat('c8b890 f0e4c4 ffffff', mottle=.4), 3); p.box((-5, 4, 3), (0, 5.4, 5), leather(LRED)); p.box((-5, 24, 2.6), (-1, 29, 3.2), M_GOLD, art={'south': lambda d, w, h: (d.rectangle((1, 1, w - 2, h - 2), fill=hx('6a5a44')), d.ellipse((w // 2 - 1, 3, w // 2 + 1, 6), fill=hx('d8b890')))})


@prop('garlic', 1.)
def garlic(p):
    """Plait of garlic and dried peppers; hangs."""
    p.cube(0, 14, 0, .5, 4, .5, flat(ROPE)); [p.ball((k % 2) * 1.6 - .8, 13 - k * 1.7, (k % 3) * .8 - .8, 1.2, flat('b8a8a8 e0d4d0 faf4ee', base=.7), 3, 8) for k in range(7)]; [p.box((1.6 + k % 2 * .7, 3 + k * 1.4, -.5), (2.4 + k % 2 * .7, 5.6 + k * 1.4, .4), flat(RED)) for k in range(6)]


@prop('kneeler', 1.)
def kneeler(p):
    """Prie-dieu with a worn cushion, a rosary and a card of the souls in purgatory."""
    F = W_WALNUT; p.box((-6, 0, -5), (6, 2, 8), F); p.box((-5.4, 2, 1), (5.4, 4.2, 7.4), fabric('wine', 'plain')); p.box((-6, 2, -5), (6, 14, -3.4), F, art={'south': _carving}); p.box((-6.6, 14, -6), (6.6, 15.4, 0), F); p.box((-5.8, 15.4, -5.4), (5.8, 16, -.6), fabric('wine', 'plain'))
    p.ring('y', (2.4, -3), 1.6, .3, 16, 16.5, W_EBONY); p.box((3.6, 12, .1), (3.9, 16.2, .5), W_EBONY); p.box((3, 11, .1), (4.6, 11.6, .5), W_EBONY); p.box((-4.4, 16, -4.6), (-1, 16.3, -1), None, faces='up', art={'up': lambda d, w, h: (d.rectangle((0, 0, w, h), fill=hx('f0e0b0')), d.rectangle((1, 1, w - 2, h - 2), fill=hx('a83a1c')), d.point([(2, 3), (4, 4)], hx('ffd24a')))})


@prop('moulds', 1.)
def moulds(p):
    """Copper and tin on a rail: jelly moulds, ladles, a colander, a grater, a string of bay."""
    F = W_WALNUT; p.box((-20, 12, 0), (20, 13.4, 1), F); p.box((-20, 13.4, 0), (20, 14, 3), F); [p.lathe(-17 + k * 6.6, 1.4, [(14, 15, 1.4), (15, 17.4, 2.2), (17.4, 18.2, 1.4)], (M_COPPER, M_STEEL, M_BRASS)[k % 3]) for k in range(6)]
    for k, x in enumerate((-17, -12, -7, -1, 5, 11, 17)):
        p.cube(x, 11.4, .8, .4, 1, 1.4, M_IRON); m = (M_COPPER, M_STEEL, M_OLDBRASS)[k % 3]
        if k % 3 == 0: p.rod('z', (x, 6.6), .8, 2.4, 2.8, m, 8); p.box((x - .3, 9, 1), (x + .3, 12, 1.5), m)
        elif k % 3 == 1: p.box((x - .3, 4, 1), (x + .3, 12, 1.5), m); p.lathe(x, 2, [(2, 4, 1.4)], m)
        else: p.box((x - 1.6, 4, .8), (x + 1.6, 11.4, 1.5), m, art={'south': lambda d, w, h: [d.point((i, j), hx('1a1410')) for i in range(1, w - 1, 2) for j in range(2, h - 1, 2)]})


# ------------------------------------------------------------------ traces: small things that somebody has just put down
@fam
def slippers(p, col='wine'):
    """Pair of house slippers, one turned over."""
    U = fabric(col, 'plain'); p.box((-4, 0, -3.4), (-1, .6, 3.6), leather(LEATH)); p.box((-4, .6, .4), (-1, 2.2, 3.6), U); p.box((1.4, 0, -3), (4.4, .6, 4), leather(LEATH), rot=('y', 22.5)); p.box((1.4, .6, .8), (4.4, 2.2, 4), U, rot=('y', 22.5, (2.9, 0, .5)))


slippers.scale = .7


@fam
def shawl(p, col='violet', pat='stripe', col2='ochre'):
    """Shawl or coat thrown over a chair back or a chest: a soft heap of cloth."""
    U = fabric(col, pat, col2, dp=.26); p.box((-7, 0, -3), (6, 1.4, 4), U); p.box((-5, 1.2, -2.4), (4, 2.6, 2), U, rot=('y', 22.5)); p.box((-2, 2.2, -2), (6, 3.4, 1.6), U, rot=('y', -22.5)); p.box((4, 0, 1), (9, .8, 5), U, rot=('y', 22.5)); [p.box((-7.4 + k * 1.4, 0, 4), (-7 + k * 1.4, .5, 5.4), U) for k in range(9)]


shawl.scale = .8


@prop('newspaper', .7)
def newspaper(p):
    """Folded newspaper three weeks old, spectacles on it."""
    p.box((-6, 0, -4), (6, .7, 4), paper('8a8678 b4b0a0 d8d4c4 f0eee2'), art={'up': lambda d, w, h: (d.rectangle((2, 1, w - 3, 4), fill=hx('2a2a2a')), [d.line((2, y, w // 2 - 1, y), fill=hx('6a6a62')) for y in range(7, h - 1, 2)], d.rectangle((w // 2 + 1, 7, w - 3, h - 3), fill=hx('8a8a80')), d.line((w // 2 + 3, h - 5, w - 5, 9), fill=hx('4a4a44')))}); [p.ring('y', (x, 1), 1.4, .35, .9, 1.2, M_GOLD) for x in (-1.6, 1.8)]; p.box((-.3, .9, .8), (.5, 1.2, 1.1), M_GOLD)


@prop('broom', 1.)
def broom(p):
    """Palm broom leaning, dust pan at its foot; back to the wall."""
    p.rod('y', (0, 1.6), 9, 26, .4, W_PINE); p.box((-3, 0, .4), (3, 6, 2.8), Mat('6a4a1c a07a34 d0ac5c f0d898', lambda c: .4 + .5 * h3(c.i, c.i * 0, c.s, 1), bev=.4)); p.box((-1.6, 5.6, .8), (1.6, 9.4, 2.4), Mat('6a4a1c a07a34 d0ac5c f0d898', lambda c: .4 + .5 * h3(c.i, c.i * 0, c.s, 1), bev=.4)); p.box((-1.8, 7, .6), (1.8, 8, 2.6), flat(RED)); p.box((4, 0, 1), (9, .5, 5.4), M_STEEL); p.box((4, .5, 1), (9, 2, 1.5), M_STEEL); p.box((6.2, 1, -1.6), (6.9, 1.7, 1.2), M_STEEL)


@prop('laundry', .9)
def laundry(p):
    """Wicker basket of folded linen, a sleeve hanging out, clothes pegs."""
    W = wicker(WICK); p.lathe(0, 0, [(0, 1, 5.6), (1, 6, 6.8), (6, 7, 7.3)], W); p.box((-4.6, 5.6, -4), (4.6, 8.4, 4), SHEET('x')); p.box((-3.8, 8.2, -3.4), (3.6, 10, 3.2), fabric('sky', 'stripe')); p.box((-3, 9.8, -2.6), (3.2, 11.2, 2.6), fabric('rose', 'check')); p.box((5, 3, -1.2), (7.8, 8.6, 1.2), SHEET('y')); [p.box((-9 + k * 1.7, 0, 6 + k % 2), (-8.4 + k * 1.7, .7, 8 + k % 2), W_PINE) for k in range(4)]


@prop('watering_can', .7)
def watering_can(p):
    """Tin watering can and a trowel with earth on it."""
    T = metal('2c4a40 4a7464 7aa694 b4d4c4', patina=RUST, base=.5); p.lathe(0, 0, [(0, 7, 4), (7, 8, 3.4)], T); p.box((3, 2, -.6), (10, 3.2, .6), T, rot=('z', 22.5, (3, 2, 0))); p.lathe(10.4, 0, [(6, 7.4, 1.6)], T); p.box((-7, 3, -.5), (-6, 9, .5), T); p.box((-6.6, 8.4, -.5), (-2, 9.4, .5), T); p.box((-1, 0, 6), (1, .6, 11), M_STEEL); p.box((-.5, 0, 11), (.5, .9, 14), W_WALNUT)


@prop('ashtray', .45)
def ashtray(p):
    """Glass ashtray with a cigar, a match box."""
    p.rod('y', (0, 0), 0, 1.4, 4, glass(GLASSG, 130, 245, 190), 8); p.rod('y', (0, 0), 1.4, 1.5, 3, flat('5a5650 8a8680 b8b4ae', mottle=.8, scale=.7), 8, caps='hi'); p.rod('x', (1.9, 1), -2, 5, .6, flat('3a1a0c 6a3418 9a5a30')); p.box((-2.6, 1.3, .4), (-1.9, 2.5, 1.6), P.FIRE, light=10); p.box((6, 0, -3), (9.6, 1.4, 0), flat(YELP), art={'up': lambda d, w, h: d.ellipse((w // 2 - 2, 0, w // 2 + 2, h - 1), fill=hx('c02a24'))})


@fam
def hooks(p, kind='coats'):
    """Row of wall hooks: coats, aprons, keys, bridle, or nets; back on the wall."""
    p.box((-11, 14, 0), (11, 16, .8), W_WALNUT)
    for k in range(4): x = -8.4 + k * 5.6; p.box((x - .3, 14.4, .8), (x + .3, 15, 2.6), M_BRASS); p.box((x - .3, 15, 2), (x + .3, 16, 2.6), M_BRASS)
    if kind == 'coats': [p.box((x - 2.4, y, .8), (x + 2.4, 14.6, 3), cloth(C[c], 'y', 2.4, .3)) for x, y, c in ((-8.4, 0, 'black'), (-2.8, 3, 'brown'), (8.4, -2, 'grey'))]; p.rod('z', (2.8, 13.6), 1, 1.8, 3.4, wicker(WICK), 8); p.rod('z', (2.8, 13.6), 1.8, 3.6, 1.9, wicker(WICK), 8)
    if kind == 'aprons': [p.box((x - 2.2, y, .8), (x + 2.2, 14.6, 2.4), fabric(c, q, 'red' if c == 'white' else 'white')) for x, y, c, q in ((-8.4, 2, 'white', 'check'), (-2.8, 1, 'sky', 'stripe'), (8.4, 3, 'white', 'plain'))]; p.box((1.4, 6, .8), (4.2, 14.6, 2), fabric('white', 'stripe', 'blue'))
    if kind == 'keys': [(p.ring('z', (-8.4 + k * 5.6, 13.6), 1, .3, 1.6, 2.1, M_IRON), [p.box((-8.4 + k * 5.6 + a - .25, 9 - a, 1.6), (-8.4 + k * 5.6 + a + .25, 13, 2.1), (M_IRON, M_BRASS)[k % 2]) for a in (-.7, 0, .7)]) for k in range(4)]
    if kind == 'nets': p.box((-9.4, 2, 1), (-2, 14.4, 2.4), Mat('6a5a34 a08c54 d0bc84', lambda c: (.6, 0, np.where((c.i % 3 == 0) | (c.j % 3 == 0), 255, 0)), bev=0, solid=False)); p.box((2, 1, .9), (3.4, 14.6, 1.7), leather(LEATH)); p.ring('z', (8.4, 11), 3, .8, 1, 2, flat(ROPE)); p.ring('z', (8.4, 11), 2, .7, 1.6, 2.6, flat(ROPE))


@fam
def small_frames(p, seed='1'):
    """Little frames on one wall, every group hung another way: silhouettes, a braid under glass, a ship, a house, a hand, a dried flower, a medal, a saint, and a lighter patch where one has been taken away."""
    sd = int(seed); r = np.random.default_rng(sd * 7)
    G = [((-8, 2, 5, 7), (-1, 4, 6, 5), (6.4, 1.4, 5, 7), (-2, -4.6, 4.4, 5.6), (4.4, -5.4, 6, 4.6)), ((-6.4, 0, 6, 8), (1.4, 3.4, 4.4, 4.4), (1.4, -3.6, 4.4, 4.4), (8, 0, 6, 8)), ((0, 5.6, 7, 5), (-5.6, -2.4, 5, 6.4), (5.6, -2.4, 5, 6.4), (0, -3, 3.6, 3.6)),
         ((-9, 4.6, 4, 5), (-3.4, 2, 4.6, 5.6), (2.8, -.8, 4.6, 5.6), (8.8, -3.8, 4.6, 5.4)), ((-4, 1, 8, 10), (5.6, 3.8, 5, 4), (5.6, -3.4, 5, 5.6))][sd % 5]; Q = r.permutation(8); gone = int(r.integers(len(G) + 3))
    for k, (x, y, w, h) in enumerate(G):
        F = (M_GOLD, W_EBONY, W_WALNUT, M_SILVER)[int(r.integers(4))]; b = ('ead9b0', '9ab0b8', 'd8b8a0', 'f0e8d0', 'b8c4a4')[int(r.integers(5))]; q = int(Q[k])
        if k == gone: p.box((x - w / 2, y - h / 2, 0), (x + w / 2, y + h / 2, .12), flat('e8e2d2 f4f0e4 fbf8f0', base=.7)); p.box((x - .3, y + h / 2 - .2, .1), (x + .3, y + h / 2 + .4, 1), M_IRON); continue
        def pic(d, W, Hh, b=b, q=q):
            d.rectangle((0, 0, W, Hh), fill=hx(b)); m = W // 2; i = hx('2a1c18'); n = Hh // 2
            if q < 2: d.ellipse((m - 2, 2, m + 2, 6), fill=i); d.pieslice((m - 4, 6, m + 4, Hh + 5), 180, 360, fill=i); q and d.rectangle((m - 3, 0, m + 1, 3), fill=i)
            elif q == 2: d.line((1, Hh - 3, W - 2, Hh - 3), fill=hx('3a5a7a')); d.polygon([(m, 1), (m, Hh - 4), (m + 4, Hh - 4)], fill=hx('f8f4e8')); d.rectangle((m - 3, Hh - 4, m + 3, Hh - 3), fill=i)
            elif q == 3: [d.ellipse((m - 1 + (-1) ** j, 1 + j * 2, m + 1 + (-1) ** j, 3 + j * 2), fill=hx('8a5a2c')) for j in range(max(1, (Hh - 3) // 2))]; d.line((m - 2, 2, m + 2, 2), fill=hx('4a6ab0'))
            elif q == 4: d.rectangle((m - 3, n, m + 3, Hh - 2), fill=hx('fbf8f0')); d.polygon([(m - 4, n), (m, n - 4), (m + 4, n)], fill=hx('b4553a')); d.rectangle((m - 1, n + 2, m, Hh - 2), fill=i); d.line((1, Hh - 1, W - 2, Hh - 1), fill=hx('5a7a3a'))
            elif q == 5: d.line((m, 3, m, Hh - 2), fill=hx('5a7a3a')); d.line((m, n + 2, m + 3, n), fill=hx('5a7a3a')); [d.point((m + a, 3 + c), fill=hx('c04a5a')) for a, c in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, 1), (1, 1))]; d.point((m, 3), fill=hx('f0d060'))
            elif q == 6: d.line((m - 1, 1, m, n), fill=hx('b8282c'), width=2); d.ellipse((m - 2, n, m + 2, n + 4), fill=hx('e8c04a')); d.point((m, n + 2), fill=hx('8a5a18'))
            else: d.polygon([(m, 3), (m - 4, Hh - 2), (m + 4, Hh - 2)], fill=hx('3a5aa0')); d.ellipse((m - 2, 2, m + 2, 5), outline=hx('e8c04a')); d.point([(m, 4), (m, 5)], fill=hx('e8b490'))
        p.box((x - w / 2 - .7, y - h / 2 - .7, 0), (x + w / 2 + .7, y + h / 2 + .7, .8), F); p.box((x - w / 2, y - h / 2, .8), (x + w / 2, y + h / 2, .95), flat(PAPER), art={'south': pic})


@fam
def knick_shelf(p, kind='1'):
    """Bracket shelf with odds and ends; back on the wall.  1 parlour, 2 study, 3 kitchen, 4 nursery."""
    F = W_WALNUT; p.box((-9, 0, 0), (9, 1, 5), F); [p.box((s * 6 - .5, -3.4, 0), (s * 6 + .5, 0, 1), F) for s in (1, -1)]; [p.box((s * 6 - .5, -1, 0), (s * 6 + .5, 0, 3.6), F) for s in (1, -1)]
    if kind == '1': p.lathe(-6, 2.4, [(1, 2, 1), (2, 4.6, 1.7), (4.6, 5.8, .7)], china(CHINA, BLUE, lambda c: ((c.i + c.j) % 4 == 0) * .8)); p.box((-3, 1, 1), (1, 6, 1.8), M_GOLD, art={'south': lambda d, w, h: d.ellipse((2, 2, w - 3, h - 3), fill=hx('e8d8b8'))}); p.lathe(4, 2.4, [(1, 1.6, 1.4), (1.6, 5, .4), (5, 5.8, 1.2)], M_BRASS); p.ball(7, 2.2, 2.4, 1.2, flat(ROSE), 3)
    if kind == '2': [p.box((-8 + k * 1.5, 1, .6), (-6.8 + k * 1.5, 5 + k % 3, 4), leather((LEATH, LRED, LGREEN, NAVY)[k % 4])) for k in range(5)]; p.box((1, 1, 1), (5, 3.4, 4), W_MAHOG); p.ring('z', (3, 5), 1.6, .4, 2, 2.6, M_BRASS); p.lathe(7, 2.4, [(1, 3.4, 1), (3.4, 4, .8)], glass(BLUEP, 200, 255, 240)); p.box((6.8, 3.6, 2.2), (7.1, 7.6, 2.6), flat('ffffff'))
    if kind == '3': [p.lathe(-6.6 + k * 3.2, 2.4, [(1, 4, 1.3), (4, 4.8, .9), (4.8, 5.6, 1.1)], (CLAYPOT, china(CHINA, RED), glass('a45c0c e09a2a ffd06a', 220, 255, 240), M_STEEL, CLAYPOT)[k]) for k in range(5)]
    if kind == '4': p.box((-7, 1, 1), (-4, 4, 4), flat(RED)); p.box((-6.4, 4, 1.4), (-4, 6.4, 3.8), flat(BLUEP)); p.ball(-1, 2.6, 2.4, 1.6, fabric('ochre', 'stripe', 'red'), 4); p.box((2, 1, 1.6), (6.4, 2, 3.4), flat(LEAF)); p.box((3, 2, 1.8), (5.4, 4.4, 3.2), flat(YELP)); [p.cube(x, .9, 3.4, 1.1, 1.1, .4, W_EBONY) for x in (2.8, 5.6)]


@fam
def floor_things(p, kind='toys'):
    """Loose things on a floor: toys, sewing, papers, shells, corks, nails."""
    r = np.random.default_rng(len(kind) * 3)
    if kind == 'toys': [p.ball(*r.uniform(-7, 7, 1), .7, *r.uniform(-7, 7, 1), .7, flat((RED, BLUEP, LEAF, YELP)[k % 4]), 3, 4) for k in range(7)]; p.lathe(3, -2, [(0, .8, .3), (.8, 2, 1.2), (2, 3.4, 1.6), (3.4, 4, .4)], fabric('red', 'stripe', 'ochre')); p.box((-6, 0, 2), (-2, 2, 4), flat(BLUEP)); [p.cube(x, 0, 4.1, 1, 1, .5, W_EBONY) for x in (-5, -3)]; p.box((-5.4, 2, 2.2), (-3.4, 3.4, 3.8), flat(RED))
    if kind == 'sewing': [p.box((x, 0, z), (x + l, .25, z + 1.4), fabric(c, q), rot=('y', 22.5 * (k % 5 - 2))) for k, (x, z, l, c, q) in enumerate(((-7, -3, 5, 'rose', 'sprig'), (0, 2, 6, 'sky', 'check'), (-4, 4, 4, 'ochre', 'plain'), (3, -5, 4, 'white', 'stripe')))]; p.rod('y', (5, 5), 0, 2, .9, flat(RED), 8); p.rod('y', (6.6, 3), 0, 2, .9, flat(BLUEP), 8); p.box((-1, 0, -6), (4, .4, -5.4), M_STEEL, rot=('y', 22.5)); p.box((-1, 0, -5.6), (4, .4, -5), M_STEEL, rot=('y', -22.5))
    if kind == 'papers': [p.box((x - 2.4, k * .06, z - 1.8), (x + 2.4, k * .06 + .1, z + 1.8), paper((PAPER, VELLUM)[k % 2], (3, .5)), rot=('y', 22.5 * int(r.integers(-2, 3)))) for k, (x, z) in enumerate(zip(r.uniform(-7, 7, 9), r.uniform(-6, 6, 9)))]; p.ball(5, 1, 5, 1.1, paper(PAPER), 3); p.ball(-6, 1, 4, 1, paper(VELLUM), 3)
    if kind == 'nails': [p.box((x, 0, z), (x + 1.6, .25, z + .25), M_STEEL, rot=('y', 22.5 * int(r.integers(-2, 3)))) for x, z in zip(r.uniform(-7, 6, 16), r.uniform(-6, 6, 16))]; p.box((-3, 0, 0), (4, .9, 1), W_WALNUT, rot=('y', 22.5)); p.box((3.4, 0, 1), (5.2, 1.6, 4), M_IRON, rot=('y', 22.5)); [p.box((x, 0, z), (x + 2, .3, z + .9), flat(PINE)) for x, z in ((-6, 4), (-2, -5), (4, -4))]
    if kind == 'petals': [p.box((x, 0, z), (x + 1.2, .2, z + .9), flat((ROSE, VELVET, SAND)[k % 3]), rot=('y', 22.5 * int(r.integers(-2, 3)))) for k, (x, z) in enumerate(zip(r.uniform(-8, 8, 18), r.uniform(-7, 7, 18)))]


floor_things.scale = .8


@prop('bell_pull', 1.)
def bell_pull(p):
    """Embroidered bell pull with a brass handle nobody answers; back on the wall."""
    p.box((-1.6, -13, 0), (1.6, 13, .5), fabric('wine', 'brocade', 'gold')); p.box((-2, 12.6, 0), (2, 14, 1), M_BRASS); p.box((-2, -14, 0), (2, -12.6, 1), M_BRASS); p.ring('z', (0, -15.6), 1.6, .5, .1, .8, M_BRASS)


@prop('barometer', 1.)
def barometer(p):
    """Banjo barometer that has pointed at rain since the day it was hung; back on the wall."""
    F = W_MAHOG; p.rod('z', (0, 0), 0, 1.4, 4.6, F, 16); p.rod('z', (0, 0), 1.4, 1.6, 3.6, flat('f0ece0 ffffff', base=.8), 16); p.box((-.2, -.2, 1.6), (.2, 3, 1.8), flat('1a1a1a'), rot=('z', 45, (0, 0, 1.7))); p.box((-1.6, 4, 0), (1.6, 15, 1.2), F); p.box((-.8, 5.4, 1.2), (.8, 14, 1.4), flat('f0ece0 ffffff', base=.8)); p.box((-.2, 6, 1.4), (.2, 11, 1.6), flat(RED)); p.rod('z', (0, 15.6), 0, 1.2, 1.8, F, 8); p.rod('z', (0, -6), 0, 1.2, 1.4, F, 8)


@fam
def screen(p, col='cream'):
    """Folding screen of three painted leaves: herons, reeds, a moon."""
    F = wood(WOODS['ebony'])
    def pic(k):
        def art(d, w, h):
            d.rectangle((0, 0, w, h), fill=hx({'cream': 'efe4c8', 'lilac': 'd8cbe0'}[col])); g = hx('6a8a6a'); [d.line((x, h, x + (x * 7 + k * 5) % 5 - 2, h - 14 - (x * 5 + k * 3) % 16), fill=g) for x in range(1, w, 2)]; d.line((0, h - 5, w, h - 5), fill=hx('9ab8c0')); d.line((0, h - 3, w, h - 3), fill=hx('8aa8b4'))
            if k == 1: d.ellipse((w // 2 - 4, 6, w // 2 + 4, 14), fill=hx('d88a5a'))
            for (x, y, s) in ((w // 2, h - 26, 1), (w // 3, h - 40, -1))[: 1 + k % 2]: d.ellipse((x - 4, y, x + 4, y + 5), fill=hx('fbfaf4')); d.line((x + 3 * s, y + 1, x + 4 * s, y - 8), fill=hx('fbfaf4'), width=2); d.line((x + 4 * s, y - 8, x + 8 * s, y - 7), fill=hx('d8a030')); d.line((x - 1, y + 5, x - 1, y + 13), fill=hx('3a3a3a')); d.line((x + 1, y + 5, x + 1, y + 13), fill=hx('3a3a3a')); d.line((x - 4 * s, y + 1, x - 7 * s, y + 3), fill=hx('3a3a44'), width=2)
        return art
    for k, a in enumerate((22.5, -22.5, 22.5)):
        with p.at(-11.2 + k * 11.2, 0, 0, 'y', a):
            p.box((-6, 1, -.5), (6, 29, .5), F); p.box((-5.2, 2.6, -.7), (5.2, 27.4, .7), flat(CREAM), art={'south': pic(k), 'north': pic(k + 1)}); [p.box((s * 5.4, 0, -.7), (s * 6.2, 30, .7), F) for s in (1, -1)]; p.box((-6, 28.4, -.7), (6, 29.6, .7), F)


@prop('dead_bird', .3)
def dead_bird(p):
    """A small bird that came in through the window on a Holy Thursday."""
    B_, D = flat('6a4a18 b8862a e8c04a fff0a0', mottle=.3, scale=1), flat('2a2018 4a3a2a 7a6248', mottle=.3); p.ball(0, 2, 0, 3, B_, 4, 8, .62); p.ball(4, 1.8, 1, 1.9, B_, 3); p.box((5.6, 1.2, 1), (7.4, 1.8, 1.8), flat('a86a20 e0a040')); p.box((-7.4, 1.2, -1.2), (-2.4, 2, 1), D); p.box((-2.6, 1, 2.2), (2, 1.8, 5.8), D, rot=('y', 22.5)); p.box((-1.4, 3.6, -1), (-.9, 6, -.5), flat('a86a20 e0a040'), rot=('z', 22.5)); p.box((.4, 3.6, .6), (.9, 6, 1.1), flat('a86a20 e0a040'), rot=('z', -22.5))


@fam
def wall_pot(p, kind='1'):
    """Clay pot in an iron ring on the wall with a trailing plant; back on the wall."""
    g = flat((LEAF, '1c4422 2f7038 54a050 9ad47c', '3a4a1c 6a7a34 98a858 c8d088')[int(kind) % 3], mottle=.5, scale=1.1); f = flat((ROSE, RED, YELP, C['violet'])[int(kind) % 4]); r = np.random.default_rng(int(kind) * 5)
    p.ring('y', (0, 5), 4, .5, 5, 5.8, M_IRON); p.box((-.4, 1, 0), (.4, 8, .8), M_IRON); p.lathe(0, 5, [(1, 3, 2.4), (3, 7, 3.3), (7, 8, 3.9)], CLAYPOT); p.rod('y', (0, 5), 7.6, 7.9, 3.3, flat('2a1a10 4a3020'), 8, caps='hi')
    for k in range(11): a = k * .571; q = 2 + r.random() * 2.6; x, z = q * math.cos(a), max(-3.6, q * math.sin(a)); p.box((x - 1, 8 + r.random() * 3, 5 + z - .9), (x + 1, 9 + r.random() * 3.4, 5 + z + .9), g); k % 2 and p.cube(x, 10.6 + r.random() * 2, 5 + z, 1.2, 1, 1.2, f)
    for k in range(7):
        a = k * .8 + .2; x, z = 4.2 * math.cos(a), 5 + 3.8 * abs(math.sin(a)); n = 2 + int(r.integers(4)); [p.box((x - .7, 6.4 - j * 1.9, z - .6), (x + .7, 7.6 - j * 1.9, z + .6), g) for j in range(n)]; k % 3 == 0 and p.cube(x, 6 - n * 1.9, z, 1.1, 1, 1.1, f)


@prop('tile_fountain', 1.)
def tile_fountain(p):
    """Wall fountain: tiled back with a sun, lion's mouth, shell basin, a tin cup on a chain."""
    W_ = flat('c8c4b8 e6e2d8 f8f6f0 ffffff', mottle=.12); Bl = china(CHINA, BLUE, lambda c: (((c.i % 6 == 0) | (c.j % 6 == 0)) * .3 + (((c.i % 12 - 6) ** 2 + (c.j % 12 - 6) ** 2) < 7) * .8)); p.box((-9, 0, 0), (9, 30, 1.6), W_); p.box((-7.4, 10, 1.6), (7.4, 27, 2), Bl); p.box((-6, 30, 0), (6, 33, 1.6), W_); p.box((-3, 33, 0), (3, 35, 1.6), W_)
    p.box((-9, 0, 1.6), (9, 8, 9.6), W_); p.box((-9.8, 8, 0), (9.8, 9.4, 10.4), flat('6a5a54 94827a bfb0a6 e0d6cc', mottle=.4, scale=3)); p.box((-7.6, 8.6, 2), (7.6, 9.5, 8.8), flat('4a8a9c 7ab8c8 b4e0e8 e8fafc', mottle=.5, scale=1.4)); p.rod('z', (0, 20), 2, 4, 3, M_OLDBRASS, 8); p.cube(0, 18.6, 4.4, 1.6, 1, 1.2, flat('1a1008')); p.box((-.3, 9.4, 4.4), (.3, 18.8, 5), glass('6ab0c4 a8dcea e0f8fc ffffff', 130, 230, 170)); p.cube(5.6, 12, 2.4, .3, 5, .3, M_IRON); p.lathe(5.6, 3, [(10, 12, 1.1)], M_STEEL)
