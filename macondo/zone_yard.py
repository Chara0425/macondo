"""The yard behind the Buendia house, x 26..100, z 23..74, ground at y 68: chestnut, garden, baths, bakery, stable and everything that
stands, grows, digs or rises there.  North edge z 23..25 is an open strip of paving in front of the house's back porch.

Own item models (prefix yard_) are written into the resource pack by models(); everything else is drawn by one function per place."""
import math

import numpy as np

from . import arch as A
from . import blocks as bl
from . import flora
from . import furn as F
from . import mechanics                 # names the biomes that flora tints
from . import people
from . import props_a as pa
from . import props_b as pb
from . import rp
from .blocks import S
from .props_b import Mat, flat, rgba, sprite
from .smooth import smooth

G = 68                          # ground block; feet stand at 69
Y = 69
TREE = (62, 49)                 # middle of the chestnut
RISE = (41.5, 35.5)             # where Remedios goes up


# ====================================================================== item models
def _page(w, h, burnt=0., seed=0):
    """A sheet of verse: short lines, ragged right; burnt = share eaten by fire from the edges."""
    r = np.random.default_rng(seed); i = pb.canvas(w, h, 'eadabb', 255); i[::3, ::4] = rgba('f5ebd2')
    for y in range(2, h - 1, 2):
        if (y // 2) % 5 == 4: continue
        n = int(r.uniform(.4, .85) * (w - 3)); m = r.random(n) < .82; i[y, 2:2 + n][m] = rgba('5a3a30')
    if burnt:
        yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / min(w, h) + pb.noise(xx / 3., yy / 3., seed) * .12
        i[e < burnt + .1] = rgba('8a5a30'); i[e < burnt + .05] = rgba('2a1a16'); i[e < burnt] = rgba('000000', 0)
    return i


def yard_vulture(wings=False):
    """Black vulture waiting on a rail, hunched, facing south. wings: hung out to dry."""
    m = pb.M('yard_vulture' + '_wings' * wings); B = Mat('black', pb._feather, .5, -.7); D = Mat('black', pb._fur, .4, -1.2); H = Mat('ash', pb._leather, .6, -.3); L = Mat('ash', pb._smooth, .5, 1.6)
    for s in (-1, 1):
        m.box((s * 1.9 - .5, 0, -.5), (s * 1.9 + .5, 6.5, .5), L, grain='y').box((s * 1.9 - .5, 0, -1.6), (s * 1.9 + .5, .7, 2.6), L, grain='z')
        for q in (-45, 45): m.box((s * 1.9 - .35, 0, 0), (s * 1.9 + .35, .6, 2.4), L, ('y', q, (s * 1.9, 0, 0)), grain='z')
    i = m.n(); m.box((-4, 6, -6), (4, 13.5, 4.4), D, grain='z').box((-3.2, 5.2, -4.6), (3.2, 6.4, 3.4), D, grain='z').box((-3.4, 12.6, -4.6), (3.4, 15.4, 4), B, grain='z').box((-2.4, 6.5, 4), (2.4, 13, 5.4), D, grain='y')
    m.box((-2.6, 7, -12.4), (2.6, 9, -5.4), B, grain='z').box((-3.2, 7.2, -13.6), (3.2, 8, -10), B, grain='z')
    if not wings:
        for s in (-1, 1): m.box((s * 4.4 - .8, 6, -9), (s * 4.4 + .8, 14.6, 3.6), B, grain='z').box((s * 3.7 - .7, 6.6, -13), (s * 3.7 + .7, 10.6, -8.6), B, grain='z')
    m.turn(i, 'x', -22.5, (0, 9, 0))
    if wings:
        P = Mat('ash', pb._feather, .5, 1.8)
        for s in (-1, 1):
            j = m.n(); m.box((s * 3.6, 12.4, -1.4), (s * 13, 15, .8), B, grain='x').box((s * 3.8, 4.4, -1), (s * 12.6, 12.8, 0), B, grain='y')
            for q in range(5): m.box((s * (12.4 + q * 2), 3.6 + q * .7, -.9 + .1 * q), (s * (14.6 + q * 2), 14.6 - q * .5, -.1 + .1 * q), P if q > 1 else B, grain='y')
    # collar, naked wrinkled head, hooked bill
    m.box((-2.2, 13.8, 2), (2.2, 16.4, 6.4), D, grain='z').box((-1.5, 15, 5), (1.5, 18, 8.4), H, ('x', 22.5, (0, 15, 5))).box((-1.7, 16.6, 6.6), (1.7, 19.6, 10.4), H).box((-.7, 17, 10.2), (.7, 18.6, 12.8), H, grain='z').box((-.6, 16, 12.4), (.6, 18.3, 13.6), L)
    for s in (-1, 1): m.box((s * 1.75 - .08, 18, 8.4), (s * 1.75 + .08, 18.9, 9.3), flat('0a0a10'))
    m.done(.55)


def yard_poem_trunk():
    """The colonel's trunk with his verses, lid hacked off, half of the pages already scorched."""
    m = pb.M('yard_poem_trunk'); W, L, I = Mat('walnut', pb._wood, .9, -.6), pb.LEATHER, pb.IRON; C = Mat('black', pb._wood, .8, 0)
    m.box((-13, 0, -8), (13, 1.4, 8), W, grain='x').box((-13, 1.4, -8), (13, 11, -6.8), W, grain='x').box((-13, 1.4, 6.8), (13, 10, 8), W, grain='x').box((-13, 1.4, -6.8), (-11.8, 11, 6.8), W, grain='z').box((11.8, 1.4, -6.8), (13, 7.4, 6.8), C, grain='z')
    for x in (-9, 8): m.box((x, -.1, 7.9), (x + 2, 10.2, 8.4), L, grain='y')
    m.box((-1.4, 6.6, 8), (1.4, 9.8, 8.8), pb.BRASSP)
    r = np.random.default_rng(5)
    for q in range(9):
        x, z, a = r.uniform(-7.5, 7), r.uniform(-3, 3), (0, 22.5, -22.5, 45)[q % 4]; y = 7 + q * .34
        m.sheet((x - 4, y, z - 3), (x + 4, y, z + 3), _page(16, 12, (.02, .12, .2)[q % 3], q), ('y', a, (x, y, z)))
    m.box((-11.6, 1.4, -6.6), (11.6, 6.9, 6.6), pb.PAPER, grain='x')
    for q, (x, z, a) in enumerate(((-15, 10, 22.5), (4, 12.5, -22.5), (15, 4, 45), (-6, 11, 0), (17, -4, 0))): m.sheet((x - 4, .1 + .12 * q, z - 3), (x + 4, .1 + .12 * q, z + 3), _page(16, 12, .1 + .05 * (q % 3), 20 + q), ('y', a, (x, 0, z)))
    i = m.n(); m.box((-13, 0, -1), (12, 2, 13), W, grain='x').box((-9, 1.9, -1.2), (-7, 2.4, 13.2), L, grain='z').box((8, 1.9, -1.2), (10, 2.4, 13.2), L, grain='z'); m.turn(i, 'x', -67.5, (0, 0, 0)); m.shift(i, 0, 0, -13.5)      # the lid leans behind
    m.done(.62)


def yard_saddle():
    """Stock saddle with a red blanket on a trestle."""
    m = pb.M('yard_saddle'); P, L, D = Mat('pine', pb._wood, .8, -.8), pb.LEATHER, Mat('leather', pb._leather, .9, -1.4)
    for z in (-9, 9):
        for a in (-22.5, 22.5): m.rod((0, 17, z), 'z', 180 + a, 18.6, 1.6, P)
    m.box((-1, 15.6, -13), (1, 17.8, 13), P, grain='z').box((-6.6, 4.6, -9.6), (6.6, 6, -8.4), P).box((-6.6, 4.6, 8.4), (6.6, 6, 9.6), P)
    R = Mat('crimson', pb._cloth, .5, .2)
    for s in (-1, 1): m.box((0, 17.9, -8.4), (s * 9, 18.6, 8.6), R, ('z', -s * 45, (0, 17.9, 0)), grain='z').box((0, 18.6, -6), (s * 6.8, 19.8, 6.4), L, ('z', -s * 45, (0, 18.6, 0)), grain='z').box((s * 5.6 - .4, 5, -2.2), (s * 5.6 + .4, 14.6, 1.4), D, grain='y').ring((s * 5.8, 3.6, -.4), 2.6, .7, 2.6, pb.IRON, axis='z')
    m.box((-3.4, 18.6, -6.6), (3.4, 21, 5.6), L, grain='z').box((-5, 19.6, -8.4), (5, 24, -6.4), L, ('x', -22.5, (0, 19.6, -7)), grain='x').box((-1.4, 20.4, 4.4), (1.4, 24.6, 6), D, grain='y').cyl((0, 5.4), 2, 24.4, 25.4, pb.IRON)
    m.done(.72)


def yard_collar():
    """Mule collar, bridle and a coil of rope on one peg, flat against the wall behind (z = -4)."""
    m = pb.M('yard_collar'); L, D = pb.LEATHER, Mat('black', pb._leather, .9, .4); m.box((-1, 22, -4), (1, 24, 2.6), Mat('pine', pb._wood, .8, -1))
    for x, y, h in ((-6.4, 5, 13), (4.2, 5, 13)): m.box((x, y, -3.4), (x + 2.2, y + h, .6), L, grain='y')
    for s in (-1, 1): m.box((s * 5.3 - 1.1, 17.4, -3.3), (s * 5.3 + 1.1, 24.6, .5), L, ('z', s * 45, (s * 5.3, 17.6, 0)), grain='y').box((s * 5.3 - 1.1, -.6, -3.3), (s * 5.3 + 1.1, 5.6, .5), L, ('z', -s * 45, (s * 5.3, 5.2, 0)), grain='y').box((s * 7.6 - .5, 4, -2.6), (s * 7.6 + .5, 19, -.4), pb.BRASSP, grain='y')
    m.box((-.6, 1, -.4), (.2, 22, .2), D, grain='y').box((1.4, -4, .4), (2, 22.6, 1), D, grain='y').box((-3, -5, .3), (2, -4.2, .9), D).ring((-.3, 1, 0), 1.6, .4, .5, pb.BRASS, axis='z').ring((2.4, -4.4, .7), 1.5, .4, .5, pb.IRON, axis='z')
    m.done(.62)


def yard_gourd():
    """Totuma: half a gourd to pour water with, a little water left in it."""
    m = pb.M('yard_gourd'); W = Mat('oak', pb._smooth, .7, -.6); m.cyl((0, 0), 4, 0, 1.4, W); m.ring((0, 2.4, 0), 6.4, 1.2, 2.2, W); m.ring((0, 4.6, 0), 7.6, 1.1, 2.6, W); m.ring((0, 6.1, 0), 7.8, 1, .5, Mat('oak', pb._smooth, .4, 1))
    m.cyl((0, 0), 6.2, 1.5, 4, Mat('sky', pb._smooth, 0, .6)); m.done(.24)


def yard_washtub():
    """Hooped tub with suds, a ribbed board and a shirt over the rim."""
    m = pb.M('yard_washtub'); P, W = Mat('pine', pb._wood, .9, -.7), Mat('white', pb._smooth, .4, 1); m.cyl((0, 0), 12.6, 0, 1.4, P, n=16); m.ring((0, 5.6, 0), 13.6, 1.5, 9, P, n=16); m.ring((0, 2.4, 0), 14, .5, 1, pb.IRON, n=16); m.ring((0, 8.4, 0), 14, .5, 1, pb.IRON, n=16)
    m.cyl((0, 0), 12.2, 1.6, 7.4, Mat('sky', pb._smooth, 0, .4), n=16); r = np.random.default_rng(3)
    for _ in range(16): a, d, s = r.uniform(0, 6.28), r.uniform(0, 9), r.uniform(1.2, 2.6); m.box((d * math.cos(a) - s, 7.2, d * math.sin(a) - s), (d * math.cos(a) + s, 7.4 + s * .8, d * math.sin(a) + s), W)
    i = m.n(); m.box((-5, 0, -.8), (-4, 17, .8), P, grain='y').box((4, 0, -.8), (5, 17, .8), P, grain='y').box((-5, 15, -.9), (5, 17.4, .9), P)
    for q in range(10): m.box((-4, 1.6 + q * 1.3, -.6 + .3 * (q % 2)), (4, 2.5 + q * 1.3, .2 + .3 * (q % 2)), pb.SILVERP, grain='x')
    m.turn(i, 'x', -22.5, (0, 0, 0)); m.shift(i, -2, 4, 2); m.box((6, 8, 5), (13.4, 10.8, 11.6), pb.BLUE, grain='z').box((9, 1.6, 11), (13.8, 10.4, 13.6), pb.BLUE, grain='y'); m.done(.58)


def _candy(kind, seed=0):
    """One sugar animal as a picture."""
    P = {'rooster': ['...rr...', '..rgg...', 'y.gg..gg', '..ggg.gg', '...ggggg', '...gggg.', '....gg..', '....y...'], 'fish': ['..ppp...', '.ppppp.p', 'pkpppppp', 'pppppppp', '.ppppp.p', '..ppp...'],
         'pony': ['.oo.....', 'yyyo....', 'yyyo...o', '..yyyyyo', '..yyyyy.', '..y.y.y.', '..y.y.y.']}[kind]
    return sprite(P, dict(r='c93c33', g=('7dad62', '53904f')[seed % 2], y='fcdb45', o='cf9417', p=('eeabb2', 'da8596')[seed % 2], k='101018'))


def yard_candy_pole():
    """Straw bundle on a pole stuck full of sugar animals: green roosters, pink fish, yellow ponies. Whoever ate one did not sleep."""
    m = pb.M('yard_candy_pole'); m.cyl((0, 0), 6, 0, 2, Mat('pine', pb._wood, .8, -1)); m.box((-.9, 2, -.9), (.9, 24, .9), pb.PINE, grain='y'); m.cyl((0, 0), 4.4, 20, 37, pb.STRAW); m.ring((0, 23, 0), 4.8, .5, 1, pb.RED); m.ring((0, 34, 0), 4.8, .5, 1, pb.RED)
    q = 0
    for lv, y in enumerate((22, 26.5, 31, 35.4)):
        for k in range(6):
            a = 45 * k * 8 / 6 + lv * 30; t = math.radians(a); d = 9.4; x, z = d * math.sin(t), d * math.cos(t); kind = ('rooster', 'fish', 'pony')[q % 3]; q += 1; im = _candy(kind, q)
            m.box((min(0, x) if abs(x) > .1 else -.15, y, min(0, z) if abs(z) > .1 else -.15), (max(0, x) if abs(x) > .1 else .15, y + .3, max(0, z) if abs(z) > .1 else .15), pb.PINE) if min(abs(x), abs(z)) < .2 else m.rod((x * .45, y, z * .45), 'z' if abs(x) > abs(z) else 'x', (-67.5 if x > 0 else 67.5) if abs(x) > abs(z) else (67.5 if z > 0 else -67.5), 5.6, .35, pb.PINE)
            h, w = im.shape[:2]; m.sheet((x - w * .32, y, z), (x + w * .32, y + h * .64, z), im) if abs(z) >= abs(x) else m.sheet((x, y, z - w * .32), (x, y + h * .64, z + w * .32), im)
    m.done(.72)


def yard_candy_animals():
    """Rooster, fish and pony of clear sugar, one by one, for threads and hands."""
    for n in ('rooster', 'fish', 'pony'):
        im = _candy(n); h, w_ = im.shape[:2]; m = pb.M('yard_candy_' + n)
        for y in range(h):
            x = 0
            while x < w_:
                if im[y, x, 3] == 0: x += 1; continue
                e = x
                while e < w_ and im[y, e, 3] and (im[y, e] == im[y, x]).all(): e += 1
                c = Mat({(201, 60, 51): 'red', (125, 173, 98): 'green', (83, 144, 79): 'green', (252, 219, 69): 'yellow', (207, 148, 23): 'orange', (238, 171, 178): 'pink', (218, 133, 150): 'pink'}.get(tuple(int(v) for v in im[y, x, :3]), 'black'), pb._glaze, .8, .7)
                m.box((x * 2 - w_, (h - 1 - y) * 2, -1.6), (e * 2 - w_, (h - y) * 2, 1.6), c); x = e
        m.done(.3)


def yard_candy_mould():
    """Carved mould board and a tray of finished animals set to cool on a leaf."""
    m = pb.M('yard_candy_mould'); P = Mat('oak', pb._wood, .9, -.4); m.box((-13, 0, -7), (-1, 1.6, 7), P, grain='z').box((-8, 0, 7), (-6, 1.4, 12), P, grain='z')
    for q, (x, z) in enumerate(((-7, -4), (-7, 0), (-7, 4))):
        im = _candy(('rooster', 'fish', 'pony')[q]).copy(); k = im[..., 3] > 0; im[k] = rgba('3b2516'); m.sheet((x - 4, 1.66, z - 2), (x + 4, 1.66, z + 2), im)
    m.box((1, 0, -7), (14, .3, 8), Mat('leaf', pb._smooth, .6, -.6), grain='z')
    for q in range(9):
        im = _candy(('rooster', 'fish', 'pony')[(q + q // 3) % 3], q); x, z = 3.4 + (q % 3) * 4.1, -5 + (q // 3) * 5; h, w = im.shape[:2]
        c = {0: 'green', 1: 'pink', 2: 'yellow'}[(q + q // 3) % 3]; m.box((x - 1.6, .3, z - .4), (x + 1.6, 2.2, z + .4), Mat(c, pb._glaze, .8, .4)).box((x - 2.2, 1.6, z - .35), (x - .9, 3.4, z + .35), Mat(c, pb._glaze, .8, .8)); m.box((x + 1.2, 1.4, z - .3), (x + 2.2, 3, z + .3), Mat(c, pb._glaze, .8, 1.2))
    m.done(.42)


def yard_sugar_pan():
    """Copper pan of pink syrup with a wooden spoon."""
    m = pb.M('yard_sugar_pan'); C = pb.COPPER; m.cyl((0, 0), 9, 0, 1, C, n=16); m.ring((0, 3.4, 0), 10, .9, 5, C, n=16); m.ring((0, 6, 0), 10.6, 1, .7, pb.BRASS, n=16); m.cyl((0, 0), 9, 1, 4.6, Mat('pink', pb._glaze, 0, .3), n=16)
    for x, z in ((-3, 2), (2, -4), (4, 3)): m.box((x - 1, 4.4, z - 1), (x + 1, 5.2, z + 1), Mat('pink', pb._smooth, .6, 1.4))
    m.box((9.6, 4.6, -1), (17, 5.8, 1), C, grain='x'); m.rod((-4, 4, -2), 'z', 45, 14, 1, pb.PINE); m.done(.5)


def yard_panela():
    """Loaves of raw sugar, two still tied in cane leaves."""
    m = pb.M('yard_panela'); S_ = Mat('orange', pb._plaster, .8, -1.4)
    for q, (x, y, z) in enumerate(((-6, 0, -3), (1, 0, -3), (8, 0, -2), (-2.6, 4.2, -3), (4.6, 4.2, -2.6), (1, 8.4, -3))): m.box((x - 3, y, z - 3), (x + 3, y + 4, z + 3), S_)
    for x in (-7, 2): m.box((x, 0, 3), (x + 8, 4.4, 8.6), Mat('straw', pb._straw, .6, -.6), grain='x').box((x + 3.4, -.1, 2.8), (x + 4.4, 4.7, 8.8), Mat('leaf', pb._smooth, .5, -1))
    m.done(.42)


def yard_dough():
    """Floured board, dough in rounds, rolling pin, a knife, three eggs."""
    m = pb.M('yard_dough'); D = Mat('ivory', pb._smooth, .5, .4); m.box((-15, 0, -9), (15, .8, 9), pb.PINE, grain='x'); fl = pb.canvas(56, 32); yy, xx = np.mgrid[0:32, 0:56]; n = pb.noise(xx / 7., yy / 7., 3) + .3 - ((xx - 28) / 40.) ** 2; fl[n > .1] = rgba('fafaf9', 150); m.sheet((-14, .84, -8), (14, .84, 8), fl)
    for x, z, r in ((-10, -4, 3.4), (-3, -5, 3.2), (4, -4.4, 3.4), (-9, 4, 3.2)): m.cyl((x, z), r, .8, 2.6, D); m.cyl((x, z), r * .7, 2.6, 3.6, D)
    m.cyl((3.6, 2.4), 1.6, -8, 10, pb.OAK, axis='x'); m.cyl((3.6, 2.4), .7, -11, 13, pb.WALNUT, axis='x')
    for x, z in ((10, -6), (12.4, -4.4), (10.4, -3)): m.box((x - 1, .8, z - 1), (x + 1, 3, z + 1), pb.ENAMEL)
    m.done(.6)


def yard_churn(pail=False):
    """Milk can; pail: the open milking pail, full."""
    m = pb.M('yard_pail' if pail else 'yard_churn'); T = pb.SILVERP
    if pail:
        m.cyl((0, 0), 5.4, 0, .8, T); m.ring((0, 4.4, 0), 6.4, .8, 7.6, T); m.ring((0, 8.4, 0), 6.9, .9, .7, pb.STEEL); m.cyl((0, 0), 5.7, 1, 6.6, Mat('ivory', pb._smooth, 0, 1.6)); [m.box((s * 6.6 - .4, 7.6, -.5), (s * 6.6 + .4, 13.6, .5), pb.IRON, grain='y') for s in (-1, 1)]; m.box((-6.8, 13.2, -.6), (6.8, 14.2, .6), pb.IRON, grain='x').box((-2, 12.9, -.9), (2, 14.5, .9), pb.OAK); m.done(.46); return
    m.cyl((0, 0), 7, 0, 15, T, n=16); m.ring((0, .9, 0), 7.5, .7, 1.4, pb.STEEL, n=16); m.ring((0, 11, 0), 7.4, .6, .8, pb.STEEL, n=16); m.cyl((0, 0), 5.6, 15, 17.4, T); m.cyl((0, 0), 4, 17.4, 21, T); m.ring((0, 20.6, 0), 5, 1, 1, pb.STEEL); m.cyl((0, 0), 4.6, 21, 22.6, T); m.box((-1.4, 22.6, -.6), (1.4, 23.8, .6), pb.STEEL)
    for s in (-1, 1): m.box((s * 7.8 - .8, 13, -1), (s * 7.8 + .8, 14.2, 1), pb.STEEL).box((s * 8.4 - .5, 13, -1), (s * 8.4 + .5, 18.4, 1), pb.STEEL, grain='y').box((min(s * 4, s * 8.8), 17.6, -1), (max(s * 4, s * 8.8), 18.6, 1), pb.STEEL)
    m.done(.55)


def yard_cheese(bag=False):
    """White cheeses on plantain leaves; bag: curd hanging in its cloth (top at the ring)."""
    m = pb.M('yard_cheese' + '_bag' * bag); C = Mat('ivory', pb._plaster, .6, .9)
    if bag:
        m.box((-.4, 14, -.4), (.4, 24, .4), pb.LINEN, grain='y').box((-1.6, 13, -1.6), (1.6, 15.4, 1.6), pb.LINEN); m.cyl((0, 0), 3.4, 11, 13.4, pb.LINEN); m.cyl((0, 0), 5.4, 4, 11, pb.LINEN); m.cyl((0, 0), 4, 2, 4, pb.LINEN); m.box((-.4, -2, -.4), (.4, 0, .4), Mat('ivory', pb._smooth, .4, 1.4)); m.done(.5); return
    m.box((-13, 0, -8), (13, .5, 8), Mat('leaf', pb._smooth, .5, -.4), grain='x').box((-12, .4, -.4), (13, .9, .4), Mat('leaf', pb._smooth, .5, 1), grain='x')
    m.cyl((-6, -1), 5, .5, 5, C, n=16); m.cyl((5.4, -2.4), 4.6, .5, 4.6, C, n=16); m.cyl((5.4, -2.4), 4.2, 4.6, 8, C, n=16); m.box((2, .5, 4), (9, 3, 7.4), C); m.rod((-1, 1.4, 6), 'z', -67.5, 8, (.4, 1.4), pb.STEEL); m.done(.52)


def yard_bucket():
    """Wooden well bucket with a rope handle."""
    m = pb.M('yard_bucket'); P = Mat('oak', pb._wood, .9, -.8); m.cyl((0, 0), 5.6, 0, 1, P); m.ring((0, 5, 0), 6.6, 1, 9.4, P); [m.ring((0, y, 0), 7, .5, 1, pb.IRON) for y in (2.4, 7.6)]; m.cyl((0, 0), 5.7, 1, 7.6, Mat('sky', pb._smooth, 0, .2))
    for s in (-1, 1): m.box((s * 6.4 - .5, 9, -.8), (s * 6.4 + .5, 11.4, .8), P).rod((s * 6.2, 10.6, 0), 'z', s * 45, 8.4, .7, pb.STRAW)
    m.done(.55)


def yard_nest():
    """Straw nest with four eggs."""
    m = pb.M('yard_nest'); m.cyl((0, 0), 7, 0, 1.6, pb.STRAW); m.ring((0, 2.6, 0), 8.4, 2.2, 3.4, pb.STRAW)
    for a in range(0, 360, 45): m.rod((7 * math.cos(math.radians(a)), 3, 7 * math.sin(math.radians(a))), 'xz'[a // 45 % 2], 67.5 - 22.5 * (a // 45 % 3), 5, .5, pb.STRAW)
    for x, z in ((-2, -1.6), (2, -1.8), (0, 1.8), (3.4, 1.6)): m.box((x - 1.4, 1.6, z - 1.4), (x + 1.4, 4.4, z + 1.4), pb.ENAMEL).box((x - 1, 4.4, z - 1), (x + 1, 5, z + 1), pb.ENAMEL)
    m.done(.42)


def yard_hams():
    """Two hams and a chain of sausages on one hook; hangs from its top."""
    m = pb.M('yard_hams'); H, K = Mat('crimson', pb._leather, .8, .4), Mat('orange', pb._leather, .8, -1.6); m.box((-.4, 25, -.4), (.4, 30, .4), pb.IRON, grain='y').box((-7, 24.4, -.5), (7, 25.4, .5), pb.IRON, grain='x')
    for x, k in ((-4.6, 0), (4.4, 2)):
        m.box((x - .3, 18 + k, -.3), (x + .3, 24.6, .3), pb.STRAW, grain='y').box((x - 1, 15 + k, -1), (x + 1, 19 + k, 1), pb.IVORY, grain='y').box((x - 2.4, 9 + k, -1.8), (x + 2.4, 15.4 + k, 1.8), K, grain='y').box((x - 3.6, 2 + k, -2.6), (x + 3.6, 9.6 + k, 2.6), H, grain='y').box((x - 2.6, .6 + k, -1.8), (x + 2.6, 2.2 + k, 1.8), H)
    for q in range(6): t = (q - 2.5) * 1.5; m.box((t - .8, 24 - 9 * (1 - (t / 4) ** 2) * .8 - 3, 2.4), (t + .8, 24 - 9 * (1 - (t / 4) ** 2) * .8, 4), Mat('red', pb._leather, .8, -.4), grain='y')
    m.done(.6)


def yard_onions():
    """Braid of onions and garlic; hangs from its top."""
    m = pb.M('yard_onions'); m.box((-.8, 2, -.8), (.8, 24, .8), pb.STRAW, grain='y'); r = np.random.default_rng(8)
    for q in range(16): a = q * 2.4; y = 1 + q * 1.35; s = 2.1 - q * .05; x, z = 2.2 * math.cos(a), 2.2 * math.sin(a); m.box((x - s, y, z - s), (x + s, y + 2 * s * .9, z + s), Mat(('orange', 'crimson', 'ivory')[q % 3], pb._glaze, .7, (-.8, 1, .6)[q % 3])).box((x - .4, y + 1.7 * s, z - .4), (x + .4, y + 2.4 * s, z + .4), pb.STRAW)
    m.done(.5)


def yard_mortar():
    """Pilon: a mortar cut from one trunk, with its two-headed pestles, for maize and rice."""
    m = pb.M('yard_mortar'); T, P = Mat('walnut', pb._wood, .9, .2), Mat('oak', pb._wood, .8, .2); m.cyl((0, 0), 6.4, 0, 2.4, T); m.cyl((0, 0), 4.2, 2.4, 7, T); m.cyl((0, 0), 5.6, 7, 9, T); m.ring((0, 13, 0), 7.8, 2, 8.4, T); m.cyl((0, 0), 6, 9, 13.4, Mat('yellow', pb._plaster, 0, -.6))
    for x, z, a in ((-2, 1, 22.5), (3, -1, -22.5)): m.box((x - .7, 12, z - .7), (x + .7, 34, z + .7), P, ('z', a, (x, 12, z)), grain='y').box((x - 1.7, 28, z - 1.7), (x + 1.7, 36, z + 1.7), P, ('z', a, (x, 12, z)), grain='y')
    m.done(.66)


def yard_earth_plate():
    """Rebeca's supper: a tin plate of damp earth, a worm, a snail and a flake of whitewash."""
    m = pb.M('yard_earth_plate'); m.cyl((0, 0), 8.6, 0, .7, pb.ENAMEL, n=16); m.ring((0, 1, 0), 10.4, 2, .6, pb.ENAMEL, n=16); m.ring((0, 1.2, 0), 10.8, .5, .7, pb.BLUE, n=16); E = Mat('walnut', pb._leather, .6, -.6)
    m.box((-5, .7, -4), (4, 2.6, 4), E).box((-3, 2.4, -3), (2, 4, 2), E).box((-6, .7, -1), (6, 1.8, 2.4), E); m.box((-2, 4, -1), (1.4, 4.6, -.2), pb.PINK).box((1, 3.8, -1), (1.7, 4.6, 1.6), pb.PINK)
    m.cyl((3.4, 2.6), 1.7, 3.6, 5, Mat('wicker', pb._smooth, .8, .6), axis='z'); m.box((3, .8, 5), (7, 1.5, 7), Mat('ivory', pb._smooth, .6, .4)); m.box((-7, .7, 3.4), (-4, 1.3, 6), pb.PLASTER); i = m.n(); m.box((6, 1.4, -8), (7, 2, 3), pb.SILVER, grain='z').box((5.4, 1.2, 2.6), (7.6, 2, 6), pb.SILVER); m.done(.4)


def yard_iron():
    """Charcoal iron, its lid up a finger, coals inside."""
    m = pb.M('yard_iron'); I = pb.IRON; m.box((-9, 0, -4), (5, 1.4, 4), pb.STEEL).box((5, 0, -2.6), (8, 1.3, 2.6), pb.STEEL).box((8, 0, -1.2), (10, 1.2, 1.2), pb.STEEL).box((-8.6, 1.4, -3.6), (5, 6, 3.6), pb.IRONP).box((5, 1.4, -2.2), (7.6, 6, 2.2), pb.IRONP)
    m.box((-8, 6, -3), (5, 6.3, 3), Mat('orange', pb._plaster, 0, .4), light=14); m.box((-9, 6.9, -4), (6, 7.7, 4), I).box((6, 6.9, -2.4), (8.6, 7.6, 2.4), I); m.box((-7, 7.6, -.8), (-5.6, 12, .8), I, grain='y').box((3, 7.6, -.8), (4.4, 12, .8), I, grain='y').box((-7.6, 11.6, -1.4), (5, 13.6, 1.4), pb.OAK, grain='x'); m.box((7, 4, -.8), (8.6, 9, .8), pb.BRASS)
    for x in (-6, -2, 2): m.box((x, 3, 3.5), (x + 1.4, 4.4, 3.8), Mat('orange', pb._smooth, 0, .6), light=12)
    m.done(.4)


def yard_linen():
    """Fernanda's folded sheets, a crest on the uppermost, tied with a lilac ribbon."""
    m = pb.M('yard_linen'); crest = sprite(['.gggggg.', 'gddrrddg', 'gddrrddg', 'grrddrrg', 'grrddrrg', 'gddrrddg', '.gddddg.', '..gggg..'], dict(g='e8a526', d='301a12', r='932533'))
    for q in range(7): m.box((-9 + .3 * (q % 2), q * 1.7, -6.4 + .3 * (q % 3)), (9 - .3 * (q % 3), q * 1.7 + 1.6, 6.4), Mat('white', pb._cloth, .8, (.6, 0, .9)[q % 3]), grain='x')
    m.box((-1, -.05, -6.7), (1, 12.1, 6.7), Mat('sage', pb._cloth, .5, -.4)); m.sheet((3, 12.02, -3), (8, 12.02, 3), crest); m.done(.5)


def _coffin(name, M0, metal, lid=True, scale=.92):
    m = pb.M(name); m.box((-22, 0, -7.4), (22, 1, 7.4), M0, grain='x')
    m.box((-22, 1, -7.4), (22, 8, -6.2), M0, grain='x').box((-22, 1, 6.2), (22, 8, 7.4), M0, grain='x').box((-22, 1, -6.2), (-20.8, 8, 6.2), M0, grain='z').box((20.8, 1, -6.2), (22, 8, 6.2), M0, grain='z').box((-22.6, 7.2, -8), (22.6, 8.2, -6), M0, grain='x').box((-22.6, 7.2, 6), (22.6, 8.2, 8), M0, grain='x')
    for x in (-14, -.1, 14): m.box((x - 2, 4, 7.4), (x + 2, 4.8, 8.6), metal, grain='x').box((x - 2, 4.6, 7.4), (x - 1.3, 5.6, 8), metal).box((x + 1.3, 4.6, 7.4), (x + 2, 5.6, 8), metal)
    if lid:
        m.box((-22.6, 8.2, -7.8), (22.6, 9.2, 7.8), M0, grain='x').box((-21.4, 9.2, -5.6), (21.4, 11.6, 5.6), M0, grain='x').box((-20.4, 11.6, -3), (20.4, 12.6, 3), M0, grain='x').box((-16, 12.6, -.5), (4, 13, .5), metal, grain='x').box((-12, 12.6, -2.6), (-11, 13, 2.6), metal, grain='z')
    else:
        m.box((-20.8, 1, -6.2), (20.8, 3, 6.2), Mat('linen', pb._cloth, .5, .8), grain='z').box((-20, 3, -4.4), (-13, 5.6, 4.4), Mat('white', pb._cloth, .6, .6)); r = np.random.default_rng(4)
        for q in range(12): x, z = r.uniform(-10, 19), r.uniform(-5, 5); m.box((x - .9, 3, z - .6), (x + .9, 3.5 + .2 * (q % 3), z + .6), pb.STRAW)
    m.done(scale)


def yard_coffin(): _coffin('yard_coffin', Mat('pine', pb._wood, .9, -.2), pb.IRON)
def yard_coffin_dark(): _coffin('yard_coffin_dark', Mat('mahogany', pb._wood, .9, -.4), pb.SILVER)
def yard_coffin_open(): _coffin('yard_coffin_open', Mat('oak', pb._wood, .9, -.2), pb.BRASS, False)


def yard_shroud_chest():
    """Cedar chest for Amaranta's shroud: carved band, black initials, lid up, the linen folded inside with needle and thread."""
    m = pb.M('yard_shroud_chest'); W, D = Mat('mahogany', pb._wood, .9, .5), Mat('mahogany', pb._wood, .9, -.7); m.box((-14, 1.6, -7), (14, 12, 7), W, grain='x', faces='down north south west east'); m.box((-14.6, 0, -7.6), (14.6, 2, 7.6), D, grain='x').box((-14.4, 10.6, 6.6), (14.4, 12, 7.6), D, grain='x').box((-14.4, 10.6, -7.4), (-13.4, 12, 7), D).box((13.4, 10.6, -7.4), (14.4, 12, 7), D)
    band = pb.canvas(52, 12); [pb.line(band, x, 6 + 3 * math.sin(x / 4.), x + 1, 6 + 3 * math.sin((x + 1) / 4.), '5a2018') for x in range(52)]
    for x in range(4, 52, 9): pb.paste(band, sprite(['.i.', 'ioi', '.i.'], dict(i='f6ecd6', o='c27a17')), x, 2 + (x // 9 % 2) * 6)
    m.sheet((-13, 3.6, 7.06), (13, 9.6, 7.06), band); m.box((-1.4, 9, 7.2), (1.4, 12.4, 8), pb.BRASSP)
    m.box((-12.8, 7, -5.8), (12.8, 11.2, 5.8), Mat('white', pb._cloth, .7, .9), grain='x').box((-10, 11.2, -4.6), (9, 12.6, 4.8), Mat('white', pb._cloth, .7, .3), grain='z'); m.cyl((6, 2), 1.2, 12.6, 15, pb.BLACK); m.rod((2, 12.8, 1), 'z', 67.5, 4, .25, pb.SILVER)
    i = m.n(); m.box((-14.4, 0, -1.6), (14.4, 14.6, 0), W, grain='x').box((-11, 3, 0), (11, 11.6, .4), D, grain='x'); m.turn(i, 'x', -22.5, (0, 0, 0)); m.shift(i, 0, 12, -6.6); m.done(.68)


def yard_letters():
    """Box of letters for the dead, collected house by house before Amaranta left with the post."""
    m = pb.M('yard_letters'); P = Mat('pine', pb._wood, .9, -.4); m.box((-9, 0, -6), (9, 1, 6), P).box((-9, 1, -6), (9, 8, -5), P, grain='x').box((-9, 1, 5), (9, 7, 6), P, grain='x').box((-9, 1, -5), (-8, 8, 5), P).box((8, 1, -5), (9, 8, 5), P); r = np.random.default_rng(2)
    env = lambda k: sprite(['wwwwwwwwwwww', 'wlllll..wrrw'.replace('.', 'w'), 'wwwwwwwwwrrw', 'wwwllllllwww', 'wwwwwwwwwwww', 'wwwllllwwwww', 'wwwwwwwwwwww'], dict(w=('f5ebd2', 'dce2eb', 'f9cdcd', 'ebe1cb')[k % 4], l='4c4c59', r=('932533', '3060a1', '367343')[k % 3]))
    for q in range(11): x, z = -7 + q * 1.32, r.uniform(-1, 1); m.sheet((x, 2 + r.uniform(0, 1.6), z - 4), (x, 9 + r.uniform(0, 2.4), z + 4), env(q), ('z', (0, 22.5, -22.5)[q % 3], (x, 2, z)))
    for q, (x, z, a) in enumerate(((-13, 5, 22.5), (13, 3, -22.5), (2, 10, 0))): m.sheet((x - 4, .1 + q * .1, z - 2.4), (x + 4, .1 + q * .1, z + 2.4), env(q + 5), ('y', a, (x, 0, z)))
    m.done(.55)


def yard_buried_hen():
    """The broody hen that was buried alive to cure a throat: a comb, an eye, some feathers."""
    m = pb.M('yard_buried_hen'); E = Mat('walnut', pb._leather, .6, -.2); m.box((-9, 0, -7), (9, 2, 7), E).box((-6.4, 2, -5), (6, 3.8, 4.4), E).box((-3.6, 3.8, -3), (3.4, 5, 2), E)
    m.box((-1.6, 4.4, -1), (1.6, 8.6, 2.2), Mat('linen', pb._feather, .5, .2)).box((-.5, 8.2, -.8), (.5, 10.6, 1.6), pb.RED).box((-.7, 6, 2.2), (.7, 7.2, 4), Mat('orange', pb._smooth, .6, .6)).box((-.5, 4.4, 2.2), (.5, 6, 3), pb.RED)
    for s in (-1, 1): m.box((s * 1.64 - .05, 7, .6), (s * 1.64 + .05, 7.8, 1.4), flat('101018'))
    f = sprite(['.w', 'ww', 'wg', 'ww', 'wg', '.g'], dict(w='f6f0e0', g='c4b498'))
    for x, y, z, a in ((-6, 3, 3, 22.5), (5.4, 3.4, -2, -22.5), (-3, 4.6, -3.4, 45), (8, 1.6, 4, 0), (-8, 1.8, -4, -45)): m.sheet((x - 1, y, z), (x + 1, y + 4, z), f, ('z', a, (x, y, z)))
    m.done(.5)


def yard_feed():
    """Stone trough of maize with a few spilled grains."""
    m = pb.M('yard_feed'); T = Mat('grey', pb._plaster, .8, .4); m.box((-14, 0, -4.4), (14, 1.4, 4.4), T).box((-14, 1.4, -4.4), (14, 5, -3), T).box((-14, 1.4, 3), (14, 5, 4.4), T).box((-14, 1.4, -3), (-12.4, 5, 3), T).box((12.4, 1.4, -3), (14, 5, 3), T).box((-12.4, 1.4, -3), (12.4, 3.8, 3), Mat('yellow', pb._plaster, 0, -.4)); r = np.random.default_rng(6)
    for _ in range(14): x, z = r.uniform(-15, 15), (1 if r.random() < .6 else -1) * r.uniform(5, 9); m.box((x - .35, 0, z - .35), (x + .35, .6, z + .35), flat('efbd25'))
    m.done(.6)


def yard_wreath():
    """Funeral wreath from Fernanda's little trade: palm leaf, violets, a purple ribbon with gold letters. Flat, back at z = -2."""
    m = pb.M('yard_wreath'); L, D = Mat('leaf', pb._feather, .6, -1), Mat('green', pb._feather, .6, 0); r = np.random.default_rng(3)
    for q in range(16): m.box((-2.4, 6.5, -1.6), (2.4, 12.6, -.4 + .1 * (q % 3)), (L, D)[q % 2], ('z', 22.5 * q, (0, 0, 0)), grain='y')
    for q in range(16): a = q * .3927 + .1; k = ('blue', 'pink', 'white', 'crimson')[q % 4]; x, y = 9.4 * math.cos(a), 9.4 * math.sin(a); m.box((x - 1.3, y - 1.3, -.4), (x + 1.3, y + 1.3, 1.2), Mat(k, pb._cloth, .8, .6)).box((x - .5, y - .5, 1.2), (x + .5, y + .5, 1.6), flat('fcdb45'))
    m.box((-1.6, -16, .6), (.6, -6, 1), Mat('crimson', pb._cloth, .6, -.4), ('z', 22.5, (0, -7, 0)), grain='y').box((-.6, -17, .7), (1.6, -6, 1.1), Mat('crimson', pb._cloth, .6, 0), ('z', -22.5, (0, -7, 0)), grain='y').box((-3, -8.6, .4), (3, -5.6, 2), Mat('crimson', pb._cloth, .8, .8)); m.done(.55)


def yard_butter():
    """Butter churn with its dasher, a pat of butter in a leaf beside it."""
    m = pb.M('yard_butter'); P = Mat('oak', pb._wood, .9, -.4); m.cyl((0, 0), 5.4, 0, 6, P); m.cyl((0, 0), 4.6, 6, 14, P); m.cyl((0, 0), 4, 14, 19, P); m.ring((0, 4, 0), 5.9, .6, 1, pb.IRON); m.ring((0, 12, 0), 5, .6, 1, pb.IRON); m.cyl((0, 0), 4.6, 19, 20.4, P); m.box((-.6, 20, -.6), (.6, 33, .6), pb.PINE, grain='y').box((-2.6, 32, -.8), (2.6, 33.6, .8), pb.PINE)
    m.box((7, 0, 0), (15, .4, 7), Mat('leaf', pb._smooth, .5, -.4)).box((8.6, .4, 1.6), (13, 3, 5), Mat('yellow', pb._smooth, .6, .6)); m.done(.6)


def yard_press():
    """Cheese press: screw, plank, stone weight, whey running into a bowl."""
    m = pb.M('yard_press'); P, I = Mat('oak', pb._wood, .9, -.6), pb.IRON; m.box((-9, 0, -7), (9, 2, 7), P, grain='x').box((-9, 2, -1.4), (-7, 24, 1.4), P, grain='y').box((7, 2, -1.4), (9, 24, 1.4), P, grain='y').box((-10, 22, -2), (10, 25, 2), P, grain='x').cyl((0, 0), 1.3, 13, 30, I); m.box((-5, 28.6, -.6), (5, 29.8, .6), I)
    m.cyl((0, 0), 5.4, 2, 9, Mat('ivory', pb._plaster, .6, .9)); m.ring((0, 5.4, 0), 6, .8, 6.6, P); m.cyl((0, 0), 5.2, 9, 11, P); m.box((-5, 11, -5), (5, 13.4, 5), P, grain='x'); m.cyl((0, 11), 3, 0, 2.4, pb.ENAMEL); m.done(.62)


def yard_pans():
    """Three wide pans of standing milk, a skimmer, a wooden butter mould."""
    m = pb.M('yard_pans')
    for x, z, q in ((-10, 0, 0), (0, -1, 1), (10, 0.6, 2)): m.cyl((x, z), 3.4, 0, .6, pb.SILVERP); m.ring((x, 1.5, z), 4.6, .8, 2.4, pb.SILVERP); m.ring((x, 2.8, z), 5, .8, .5, pb.BLUE if q == 1 else pb.STEEL); m.cyl((x, z), 4, .6, 2.2, Mat('ivory', pb._smooth, 0, 1.6 - .5 * q))
    m.box((-2, 3.1, 3.4), (5, 3.5, 4.2), pb.STEEL, grain='x').cyl((6.4, 3.8), 1.7, 3, 3.5, pb.STEEL); m.done(.56)


def yard_lathe():
    """Treadle lathe, a coffin foot half turned on it, shavings below."""
    m = pb.M('yard_lathe'); P, I = Mat('oak', pb._wood, .9, -.7), pb.IRON
    for x in (-14, 12): m.box((x, 0, -5), (x + 2.4, 1.6, 5), P, grain='z').box((x, 1.6, -1.6), (x + 2.4, 15, 1.6), P, grain='y')
    m.box((-15, 14, -4), (15, 16.4, -1), P, grain='x').box((-15, 14, 1), (15, 16.4, 4), P, grain='x').box((-12, 16.4, -3), (-7, 23, 3), P).box((7, 16.4, -3), (11, 22, 3), P); m.cyl((20.4, 0), 1.5, -7, 7, pb.PINE, axis='x')
    for x, r_ in ((-5, 2.4), (-1.6, 1.9), (2.6, 2.5)): m.cyl((20.4, 0), r_, x, x + 1.4, pb.PINE, axis='x')
    m.ring((-13.6, 9, 0), 7.4, 1.2, 1.6, I, n=16, axis='x'); m.box((-14, 8.4, -7), (-13.2, 9.6, 7), I).box((-14, 2, -.6), (-13.2, 16, .6), I); m.box((-9, 1.6, -3), (9, 2.6, 5), P, grain='x').rod((-13.4, 2.4, 0), 'z', -22.5, 7, .5, I); m.box((-1, 16.6, 3), (4, 17.6, 5), I); m.rod((1, 17.6, 4), 'x', 67.5, 9, .7, pb.STEEL)
    r = np.random.default_rng(9); [m.box((x - 1, 0, z - .6), (x + 1, .5 + .3 * (q % 3), z + .6), pb.PINE) for q, (x, z) in enumerate(zip(r.uniform(-8, 8, 12), r.uniform(-2, 7, 12)))]; m.done(.8)


def yard_saws():
    """Frame saw, panel saw, square and two chisels on a board. Flat, back at z = -1."""
    m = pb.M('yard_saws'); P, S_ = Mat('oak', pb._wood, .9, .4), pb.STEEL; m.box((-19, -8, -1), (19, 9, 0), Mat('walnut', pb._wood, .9, 0), grain='x')
    m.box((-17, 6, .2), (1, 7.2, 1.2), P, grain='x').box((-17, -4, .2), (-15.8, 7, 1.2), P, grain='y').box((-.2, -4, .2), (1, 7, 1.2), P, grain='y').box((-16.4, -3.6, .5), (.4, -2.4, .7), S_, grain='x').box((-8.4, -3, .4), (-7.6, 6, .9), P, grain='y')
    m.box((4, 3, .2), (15, 6.6, .5), S_, grain='x').box((14.4, 2, .2), (18, 7.4, 1.2), P); m.box((4, -6.4, .2), (5, 1, .6), P, grain='y').box((4, -6.4, .2), (10, -5.6, .5), S_, grain='x')
    for x in (12, 14.6): m.box((x, -6, .2), (x + 1, -1.6, .6), S_, grain='y').box((x - .3, -1.8, .2), (x + 1.3, 1.4, 1.4), P, grain='y')
    m.done(.6)


def yard_quern():
    """Hand mill with crank on a trestle, flour in the bowl below."""
    m = pb.M('yard_quern'); I, P = pb.IRONP, Mat('oak', pb._wood, .9, -.6)
    for x in (-6, 5): m.box((x, 0, -5), (x + 1.4, 14, -3.6), P, grain='y').box((x, 0, 3.6), (x + 1.4, 14, 5), P, grain='y')
    m.box((-8, 14, -6), (8, 16, 6), P, grain='x'); m.cyl((0, 0), 2.6, 16, 20, I); m.cyl((23, 0), 3.4, -3, 4, I, axis='x'); m.ring((0, 28.6, 0), 5, .8, 2.6, I); m.cyl((0, 0), 3, 26, 28, I); m.cyl((0, 0), 4, 27.4, 29, Mat('yellow', pb._plaster, 0, -.4)); m.ring((-4, 23, 0), 6, 1, 1, I, axis='x'); m.box((-4.5, 17, -.6), (-3.5, 29, .6), I); m.box((-8, 27.6, -.8), (-4, 29.2, .8), pb.PINE, grain='x')
    m.cyl((8, 0), 4, 0, 1, pb.ENAMEL); m.ring((8, 2, 0), 4.8, .7, 2.4, pb.ENAMEL); m.cyl((8, 0), 4.2, 1, 3, Mat('yellow', pb._plaster, 0, 1)); m.done(.62)


def yard_jars():
    """Five preserving jars with cloth tops: guava, lime, chilli, honey, something nobody dares to open."""
    m = pb.M('yard_jars')
    for q, (x, z, h, c) in enumerate(((-9, 0, 8, 'crimson'), (-4.4, 1.4, 6.6, 'leaf'), (0, -.8, 9, 'red'), (4.8, 1, 7, 'orange'), (9.4, -.4, 8.4, 'sage'))):
        m.cyl((x, z), 2.1, 0, h, Mat(c, pb._glaze, .8, .3)); m.box((x - 2.3, h, z - 2.3), (x + 2.3, h + 1.5, z + 2.3), (pb.RED, pb.LINEN, pb.BLUE, pb.LINEN, pb.GREY)[q]); m.box((x - 1.4, h * .35, z + 2.05), (x + 1.4, h * .7, z + 2.2), pb.PAPER)
    m.done(.5)


def yard_loaves():
    """Peel board with six round loaves, each cut with a cross."""
    m = pb.M('yard_loaves'); m.box((-16, 0, -7), (16, .9, 7), pb.PINE, grain='x'); C = Mat('oak', pb._smooth, .8, .2)
    for q in range(6): x, z = -10.6 + (q % 3) * 10.6, -3.4 + (q // 3) * 6.8; m.cyl((x, z), 3.4, .9, 3.4, C); m.cyl((x, z), 2.6, 3.4, 4.6, Mat('orange', pb._smooth, .8, -.6)); m.box((x - 2, 4.6, z - .3), (x + 2, 4.8, z + .3), pb.LINEN).box((x - .3, 4.6, z - 2), (x + .3, 4.82, z + 2), pb.LINEN)
    m.done(.6)


def yard_broom():
    """Palm broom leaning on nothing; set it against a wall with pitch."""
    m = pb.M('yard_broom'); m.box((-.5, 8, -.5), (.5, 34, .5), pb.PINE, grain='y').box((-3.6, 0, -1.2), (3.6, 7, 1.2), pb.STRAW, grain='y').box((-2.2, 7, -1), (2.2, 9.6, 1), pb.STRAW, grain='y').box((-2.4, 7.4, -1.1), (2.4, 8, 1.1), pb.RED); m.done(.68)


def yard_boots():
    """Pair of worn riding boots, one fallen over."""
    m = pb.M('yard_boots'); L, D = pb.LEATHER, Mat('black', pb._leather, .8, 0); m.box((-6, 1, -2), (-2.4, 12, 2), L, grain='y').box((-6, .8, 1.8), (-2.4, 4, 6), L, grain='z').box((-6.2, 0, -2.2), (-2.2, 1, 6.2), D).box((-6.2, 11, -2.2), (-2.2, 12.4, 2.2), D)
    m.box((1, .4, -6), (12, 4, -2.4), L, grain='x').box((-2, .4, -6), (1, 4, -2.4), L).box((-2, 4, -5.8), (1.4, 7.4, -2.6), L, grain='y').box((-3, .2, -6.2), (-2, 8, -2.2), D).box((11.6, .2, -6.2), (13, 4.2, -2.2), D); m.done(.5)


def yard_bridles():
    """Four bridles and a row of horseshoes on a long board. Flat, back at z = -1."""
    m = pb.M('yard_bridles'); L, D = pb.LEATHER, Mat('black', pb._leather, .9, .4); m.box((-22, 6, -1), (22, 9, 0), Mat('walnut', pb._wood, .9, .4), grain='x')
    for q, x in enumerate((-17, -8.5, 0, 8.5)): c = (L, D)[q % 2]; m.box((x - .5, 7, 0), (x + .5, 8, 2), pb.IRON).ring((x, 1.6, .7), 4, .6, .7, c, axis='z').box((x - 4, -8 - q % 3, .4), (x - 3.4, 2, 1), c, grain='y').box((x + 3.2, -7, .4), (x + 3.8, 2, 1), c, grain='y').ring((x - 3.7, -8.6 - q % 3, .7), 1.2, .4, .5, pb.BRASS, axis='z').box((x - 3.6, -1, .5), (x + 3.6, -.4, 1), c, grain='x')
    for q in range(3): x = 14 + q * 3.4; y = 2 - 4 * (q % 2); m.ring((x, y, .4), 1.9, .6, .6, pb.RUST, axis='z', skip=(4,))
    m.done(.62)


def yard_toys():
    """Wheeled wooden horse, top, sling and a paper boat."""
    m = pb.M('yard_toys'); P, R = pb.PINE, pb.RED; m.box((-8, 2, -2), (4, 3, 2), R, grain='x').box((-6, 3, -1.4), (-4.6, 7, 1.4), P, grain='y').box((1, 3, -1.4), (2.4, 7, 1.4), P, grain='y').box((-6.6, 6.6, -1.8), (3, 10.4, 1.8), P, grain='x').box((-8.4, 9.4, -1.2), (-5.6, 14, 1.2), P, grain='y').box((-11, 11.4, -1), (-7.6, 14, 1), P, grain='x').box((-6.2, 9.4, -.6), (-5, 15, .6), pb.BLACK, grain='y').box((3, 5, -.5), (4, 10, .5), pb.BLACK, grain='y')
    for x in (-6.4, 2.4): [m.ring((x, 1.6, z), 1.7, .8, .7, pb.BLUE, axis='z') for z in (-2.5, 2.5)]
    m.cyl((9, 4), 1.9, 1.6, 3.4, pb.YELLOW); m.cyl((9, 4), .5, 0, 5, P); m.box((8, 0, -5), (14, 1.4, -2), pb.PAPER, grain='x').box((10, 1.4, -4.4), (12, 3.4, -2.6), pb.PAPER); m.done(.42)


def yard_soap():
    """Blocks of lye soap, box of starch, a tin of pegs."""
    m = pb.M('yard_soap'); C = Mat('yellow', pb._smooth, .7, -1.2)
    for x, y, z in ((-8, 0, -3), (-8, 0, 2), (-4, 0, -2.6), (-6.4, 3, -1)): m.box((x, y, z), (x + 3.4, y + 3, z + 4), C)
    m.box((1, 0, -3), (6, 9, 1), pb.BLUE).box((1.4, 3, .9), (5.6, 7, 1.2), pb.WHITE); m.cyl((10.4, 1), 2.8, 0, 5, pb.SILVERP); [m.box((9.4 + q, 4, .2 + q % 2), (10 + q, 7.4, .9 + q % 2), pb.PINE, grain='y') for q in range(3)]; m.done(.42)


def yard_basket(kind='linen'):
    """Wicker basket: 'linen' heaped with washing, 'eggs' with eggs in straw."""
    m = pb.M('yard_basket_' + kind); W = pb.WICKER; m.cyl((0, 0), 8, 0, 1, W); m.ring((0, 4, 0), 9, 1.2, 7, W); m.ring((0, 7.6, 0), 10, 1.4, 1.2, W); m.box((-10.6, 6, -1.6), (-9, 9.4, 1.6), W).box((9, 6, -1.6), (10.6, 9.4, 1.6), W)
    if kind == 'linen': m.cyl((0, 0), 8, 1, 8, pb.WHITE); m.box((-6, 7.4, -5), (5, 10.4, 4), pb.WHITE).box((-2, 9.6, -2), (7, 12.4, 5), Mat('sky', pb._cloth, .6, 1)).box((-9.6, 3, 3), (-3, 9, 8.8), pb.WHITE, grain='y')
    else:
        m.cyl((0, 0), 8, 1, 5, pb.STRAW); [m.box((x - 1.2, 4.6, z - 1.2), (x + 1.2, 7.6, z + 1.2), (pb.ENAMEL, Mat('oak', pb._smooth, .6, 1.4))[(k * 7) % 3 == 0]) for k, (x, z) in enumerate((x, z) for x in (-5, -2, 1, 4) for z in (-4, -1, 2, 5) if x * x + z * z < 45)]
    m.done(.55)


def yard_perfume():
    """Silver tray of scent bottles, one of them open, a puff."""
    m = pb.M('yard_perfume'); m.cyl((0, 0), 9, 0, .7, pb.SILVERP, n=16); m.ring((0, .8, 0), 9.6, .8, .8, pb.SILVER, n=16)
    for q, (x, z, h, c) in enumerate(((-5, -2, 5, 'pink'), (-1.4, -4, 7, 'sky'), (3, -3, 4.4, 'orange'), (5.6, 1, 6, 'crimson'), (-3, 3, 3.6, 'sage'))): m.box((x - 1.4, .7, z - 1), (x + 1.4, h, z + 1), Mat(c, pb._glaze, .9, .8)).box((x - .5, h, z - .5), (x + .5, h + 1, z + .5), pb.GOLD).box((x - .8, h + 1, z - .8), (x + .8, h + 2.4, z + .8), Mat(c, pb._glaze, .9, 1.4) if q else pb.CRIMSON)
    m.cyl((2, 4.4), 2, .7, 2.2, pb.PINK); m.done(.4)


def yard_barrow():
    """Wheelbarrow with a load of useless earth."""
    m = pb.M('yard_barrow'); P, E = Mat('oak', pb._wood, .9, -.7), Mat('walnut', pb._leather, .6, -.3); m.box((-7, 8, -9), (7, 9.4, 8), P, grain='z').box((-7.6, 9, -9), (-6.4, 14, 8), P, grain='z').box((6.4, 9, -9), (7.6, 14, 8), P, grain='z').box((-7, 9, 7), (7, 14, 8.2), P, grain='x').box((-6.4, 9.4, -8), (6.4, 14.4, 7), E).box((-4.6, 14.4, -5), (4, 17, 4), E).box((-2, 17, -3), (2.4, 18.6, 2), E)
    for s in (-1, 1): m.box((s * 6 - .7, 7, -22), (s * 6 + .7, 8.4, 14), P, grain='z').box((s * 6 - .7, 0, -9), (s * 6 + .7, 7.4, -7.6), P, grain='y')
    m.ring((0, 5, 14), 5.2, 1.2, 1.4, P, axis='x'); m.box((-.5, 4.4, 9.4), (.5, 5.6, 18.6), P).box((-.5, .4, 13.4), (.5, 9.6, 14.6), P).box((-6.6, 4.5, 13.5), (6.6, 5.5, 14.5), pb.IRON); m.done(.62)


def yard_can():
    """Tin watering can."""
    m = pb.M('yard_can'); T = Mat('sage', pb._plate, .9, 0); m.cyl((0, 0), 5, 0, 9, T); m.ring((0, 9, 0), 5.3, 1, .8, pb.STEEL); m.rod((0, 2, 4), 'x', 45, 12, 1.2, T); m.cyl((0, 12.8), 2.4, 10, 11.4, T); m.box((-.5, 9, -4), (.5, 15, -3), T, grain='y').box((-.5, 14.2, -4), (.5, 15.2, 4), T, grain='z').box((-.5, 9, 3), (.5, 15, 4), T, grain='y'); m.done(.5)


def yard_pesos():
    """What was left of the banknotes after the house had been papered: a paste bucket, a brush, loose notes."""
    m = pb.M('yard_pesos'); note = sprite(['gggggggggg', 'gwwggggwwg', 'gwggddggwg', 'gwggddggwg', 'gwwggggwwg', 'gggggggggg'], dict(g='7dad62', w='cbe084', d='235636')); r = np.random.default_rng(12); m.cyl((0, 0), 5, 0, 9, pb.SILVERP); m.ring((0, 9, 0), 5.4, .8, .8, pb.STEEL); m.cyl((0, 0), 4.6, 7, 8.4, Mat('ivory', pb._smooth, 0, .8)); m.rod((2, 8, 0), 'z', -45, 12, 1, pb.PINE); m.box((-1, 7.6, -1.6), (3, 9.4, 1.6), pb.STRAW)
    for q in range(16): x, z = r.uniform(-14, 14), r.uniform(-10, 12); abs(x) + abs(z) > 8 and m.sheet((x - 3, .06 + .04 * q, z - 1.8), (x + 3, .06 + .04 * q, z + 1.8), note, ('y', (0, 22.5, 45, -22.5)[q % 4], (x, 0, z)))
    m.done(.62)


def yard_rifles():
    """Three rifles going into the ground, wrapped in oilcloth."""
    m = pb.M('yard_rifles'); W, I = pb.WALNUT, pb.IRON; E = Mat('walnut', pb._leather, .6, -.6); m.box((-14, 0, -8), (13, 1.6, 8), E).box((-10, 1.6, -5), (8, 2.8, 5), E)
    for z, a in ((-3, 67.5), (0, 67.5), (3, 45)): m.box((-1, 0, z - .8), (1, 13, z + .8), W, ('z', a, (6, 1, z)), grain='y').box((-.5, 12, z - .5), (.5, 27, z + .5), I, ('z', a, (6, 1, z)), grain='y')
    m.box((-3, 2.4, -5), (5, 4.8, 5), Mat('olive', pb._cloth, .6, .4), grain='z'); m.done(.75)


def yard_canary(fly=False):
    """Yellow canary, 14 cm in life and a little more here so that one sees it. fly: wings up, feet tucked in."""
    m = pb.M('yard_canary' + '_fly' * fly); Y_, D, O_ = Mat('yellow', pb._feather, .5, .5), Mat('yellow', pb._feather, .5, -.9), Mat('orange', pb._smooth, .5, .4); L = Mat('yellow', pb._feather, .4, 1.4)
    i = m.n(); m.box((-2.2, 2.4, -3.6), (2.2, 6.6, 3), Y_, grain='z').box((-1.6, 2, -2.4), (1.6, 3, 2), L).box((-1.7, 5.2, 1.6), (1.7, 8.4, 5), Y_).box((-.5, 6.1, 5), (.5, 6.9, 6.5), O_).box((-1.1, 3.8, -9), (1.1, 4.6, -3.4), D, grain='z')
    for s in (-1, 1): m.box((s * 1.74 - .04, 6.8, 3), (s * 1.74 + .04, 7.6, 3.8), flat('101018'))
    if fly:
        for s in (-1, 1): m.box((s * 2, 5.4, -2.6), (s * 7, 6.1, 1.8), Y_, ('z', s * 22.5, (s * 2, 5.6, 0)), grain='x').box((s * 6.6, 7.2, -3.4), (s * 11.4, 7.8, 1), D, ('z', s * 22.5, (s * 6.6, 7.4, 0)), grain='x')
    else:
        for s in (-1, 1): m.box((s * 2.3 - .3, 3, -5), (s * 2.3 + .3, 6.2, 1.8), D, grain='z').box((s * 1 - .2, 0, -.2), (s * 1 + .2, 2.6, .2), O_)
    m.done(.3)


def yard_wheel():
    """Cart wheel, 1.2 m, eight spokes, iron tyre with one worn place. Upright, looks south."""
    m = pb.M('yard_wheel'); P, I = Mat('oak', pb._wood, .9, -.7), pb.RUST; m.ring((0, 0, 0), 14, 2.2, 2.2, P, n=16, axis='z'); m.ring((0, 0, 0), 14.8, .8, 2.6, I, n=16, axis='z'); m.cyl((0, 0), 2.8, -2.4, 2.4, P, axis='z'); m.cyl((0, 0), 1.2, -2.8, 2.8, I, axis='z')
    for q in range(8): m.box((-.8, 2, -.7), (.8, 13, .7), P, ('z', 45 * q, (0, 0, 0)), grain='y')
    m.done(.68)


def yard_page(q=0):
    """One loose sheet of the colonel's verses, edges eaten by the fire."""
    m = pb.M('yard_page_%d' % q); m.sheet((-4, .1, -3), (4, .1, 3), _page(16, 12, (.1, .2, .3)[q], 40 + q)); m.done(.6)


def yard_bonnet():
    """A baby's cap of white cotton with a pink frill, very small: it lies on its back edge, the hollow for the head open to the south, its two ribbons trailing on the ground. The ants have it."""
    m = pb.M('yard_bonnet', 3); W, B, D, Q, P = pb.WHITE, Mat('pink', pb._cloth, .6, .4), Mat('pink', pb._cloth, .4, -3.4), Mat('white', pb._cloth, .5, -1.6), Mat('pink', pb._cloth, .5, 2.2); y = 4.6
    for r, a, b in ((4.6, -1.4, 3.2), (4.3, -2.8, -1.4), (3.5, -3.9, -2.8), (2.2, -4.7, -3.9)): m.ring((0, y, (a + b) / 2), r, 1.1 if r > 4 else r, b - a, W, axis='z')          # the cap is only a skin
    m.cyl((0, y), 3.4, -2.7, -2.5, D, axis='z'); m.ring((0, y, .2), 3.5, .5, 5, Q, axis='z')                                              # what one sees in it: lining, and dark at the bottom
    for k in range(16):                                                                                                                    # the frill: sixteen little pleats, every second one further out
        a = 22.5 * k; o = k % 2; m.box((-1.25, y + 4.2, 3 + .35 * o), (1.25, y + 5.9 + .5 * o, 3.5 + .35 * o), B if o else P, ('z', a, (0, y, 3.2)))
    for s in (1, -1):                                                                                                                      # ribbons, lying as they fell
        m.box((s * 3.4, .1, 3.2), (s * 5.2, .4, 7.4), B, ('y', s * 45, (s * 4.3, 0, 3.2))); x, z = s * (4.3 + 2.6), 5.9
        m.box((x - .9, .15, z), (x + .9, .45, z + 4.6), B, ('y', s * (-22.5 if s > 0 else 67.5), (x, 0, z)))
    m.box((-1.6, 8.6, 3.9), (-.2, 10, 4.5), B, ('z', 22.5, (0, 9.3, 4.2))).box((.2, 8.6, 3.9), (1.6, 10, 4.5), B, ('z', -22.5, (0, 9.3, 4.2))).box((-.4, 8.9, 3.9), (.4, 9.7, 4.7), W)         # a bow on the brow
    m.done(.3)


def ghost():
    """Prudencio Aguilar as a skin: the colours washed out of him, daylight coming through, a plug of grass in the hole in his throat."""
    im = np.asarray(people.skin('townsman_b').convert('RGBA')).astype(float); l = im[..., :3] @ [.3, .59, .11]; on = im[..., 3] > 0; over = np.zeros((64, 64), bool); over[:16, 32:] = over[32:48, :56] = over[48:, :16] = over[48:, 48:] = True
    im[..., :3] = np.stack([l * .72 + 62, l * .76 + 76, l * .8 + 92], -1).clip(0, 255); im[..., 3] = np.where(on, np.where(over, 70, 112), 0)
    im[15, 10:14] = (96, 22, 26, 225); im[20, 22:26] = (110, 26, 28, 215); im[21, 23:25] = (96, 22, 26, 190); im[15, 11:13] = (206, 178, 96, 245); im[12, 9:11, 3] = im[12, 13:15, 3] = 200
    rp.texture('entity/people/yard_prudencio', im.astype(np.uint8))


MODELS = [lambda: yard_canary(), lambda: yard_canary(True), yard_wheel, lambda: yard_page(0), lambda: yard_page(1), lambda: yard_page(2), yard_bonnet, ghost, yard_vulture, lambda: yard_vulture(True), yard_poem_trunk, yard_saddle, yard_collar, yard_gourd, yard_washtub, yard_candy_pole, yard_candy_animals, yard_candy_mould, yard_sugar_pan, yard_panela, yard_dough, yard_churn, lambda: yard_churn(True), yard_cheese, lambda: yard_cheese(True),
          yard_bucket, yard_nest, yard_hams, yard_onions, yard_mortar, yard_earth_plate, yard_iron, yard_linen, yard_coffin, yard_coffin_dark, yard_coffin_open, yard_shroud_chest, yard_letters, yard_buried_hen, yard_feed,
          yard_wreath, yard_butter, yard_press, yard_pans, yard_lathe, yard_saws, yard_quern, yard_jars, yard_loaves, yard_broom, yard_boots, yard_bridles, yard_toys, yard_soap, yard_basket, lambda: yard_basket('eggs'), yard_perfume, yard_barrow, yard_can, yard_pesos, yard_rifles]


def models():
    """Write the yard's own item models into the resource pack."""
    for f in MODELS: f()


def put(c, x, y, z, name, yaw=0, k=1., hang=False, on=None, extra='{}'):
    """Stand a prop of any library on height y (hang: hang it from y). k multiplies its real size."""
    if name.startswith('yard_'):
        b = pb.BUILT[name]; s = b.scale * k; r = b.rise * s; c.prop(x, y - (b.size[1] / 16 * s - r if hang else -r), z, name, s, yaw, extra=extra)
    elif name in pa.ALL: pa.put(c, x, y, z, name, yaw, pa.ALL[name][1] * k, extra=extra, on=on or ('ceiling' if hang else 'floor'))
    else: pb.put(c, x, y, z, name, yaw, pb.INFO[name][0] * k, extra=extra)


# ====================================================================== ground, paths, walls
def _paint(w, x0, z0, x1, z1, ramp, scale=4., seed=1, only=None, y=G):
    """Soft patches of ground: ramp from dark to light over smooth noise."""
    x, z = (a.ravel() for a in np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))); t = A.noise(x, 0 * x, z, scale, seed) * .75 + A.noise(x, 0 * x, z, 1.3, seed + 1) * .25
    ids = A._pick(np.clip((t - .5) * 1.5 + .5, 0, .999), ramp); w.paint(x, 0 * x + y, z, lambda a, b, c: ids, only=only)


def ground(w):
    w.level(26, 23, 100, 74, G, skirt=0)
    _paint(w, 26, 26, 100, 74, ['grass_block', 'grass_block', 'grass_block', 'grass_block', 'coarse_dirt', 'rooted_dirt', 'packed_mud', 'packed_mud', 'packed_mud', 'stripped_jungle_wood'], 4.2, 171)
    _paint(w, 44, 32, 80, 66, ['podzol', 'rooted_dirt', 'coarse_dirt', 'coarse_dirt', 'packed_mud', 'packed_mud', 'rooted_dirt'], 5, 11)            # bare soil in the shade of the chestnut
    # the strip before the back porch: brick rows between stone, worn through where everybody walks
    x, z = (a.ravel() for a in np.meshgrid(np.arange(26, 101), np.arange(23, 26))); n = A.noise(x, 0 * x, z, 2.6, 5); m = A.noise(x, 0 * x, z, 1.2, 6)
    ids = np.where(z == 25, np.where(m > .68, S('mossy_cobblestone'), np.where(m > .4, S('cobblestone'), S('andesite'))), np.where(x % 5 == 2, S('polished_andesite'), np.where(n > .74, S('mud_bricks'), np.where(n < .24, S('polished_granite'), S('bricks')))))
    ids = np.where((z < 25) & (m > .86), S('packed_mud'), ids); w.paint(x, 0 * x + G, z, lambda a, b, c: ids)


def trail(w, points, width=3):
    """Trodden earth path: hard and even in the middle, crumbling into the yard at its edges."""
    p = np.array(points, float); x, z = (a.ravel() for a in np.meshgrid(np.arange(int(p[:, 0].min()) - width, int(p[:, 0].max()) + width + 1), np.arange(int(p[:, 1].min()) - width, int(p[:, 1].max()) + width + 1)))
    q = A._along(points, x.astype(float), z.astype(float))[0]; n = A.noise(x, 0 * x, z, 3.2, 141); f = A.noise(x, 0 * x, z, 1.4, 142); e = q + (n - .5) * 1.5 + (f - .5) * .9; h = width / 2; on = (e < h + .7) & (x >= 26) & (x <= 100) & (z >= 26) & (z <= 74)
    ids = np.where(e < h - .9, np.where(f > .66, S('stripped_jungle_wood'), S('packed_mud')), np.where(e < h, np.where(f > .5, S('packed_mud'), S('rooted_dirt')), np.where(f > .5, S('coarse_dirt'), S('rooted_dirt'))))
    w.paint(x[on], 0 * x[on] + G, z[on], lambda a, b, c: ids[on])


def paths(w):
    # founder's walk: from the porch straight to the tree, stone, three wide; forks round the trunk; earth beyond
    A.road(w, [(62, 26), (62, 40)], 3, 'losa', G)
    for x0, x1 in ((60, 60), (64, 64)): w.fill(x0, G, 26, x1, G, 39, 'mud_bricks')
    trail(w, [(62, 40), (56, 42), (52, 46), (51, 52), (54, 58), (62, 62), (62, 74)], 3); trail(w, [(62, 40), (69, 42), (73, 47), (73, 53), (70, 58), (62, 62)], 3)
    trail(w, [(52, 45), (45, 44), (37, 45), (32, 46)], 3); trail(w, [(73, 47), (77, 48)], 3); trail(w, [(70, 43), (84, 43), (100, 44)], 3)
    trail(w, [(50, 67), (50, 61), (56, 60), (66, 60), (78, 60), (92, 61)], 3); trail(w, [(36, 58), (46, 59), (54, 60)], 2)
    # the stone path of the garden, on which the ants march
    A.road(w, [(47, 26), (47, 43)], 2, 'losa', G)
    for z in range(26, 44):
        if A.noise(np.array(47), np.array(0), np.array(z), 1.4, 41) > .62: w.set(46 + z % 2, G, z, ('mossy_stone_bricks', 'cracked_stone_bricks')[z % 2])


def walls(w):
    """Mud wall with tile cap to the town in the west, living hedge and stakes to the south, bamboo to the village in the east."""
    A.fence(w, [(26, 26), (26, 74)], 'tapia', G, gaps=[(26, 27), (26, 28)]); w.fill(26, G + 1, 26, 26, G + 3, 26, 'mud_bricks'); w.fill(26, G + 1, 29, 26, G + 3, 29, 'mud_bricks')
    g = w.frame(26, G, 27, 1); A.gate(g, 'tapia', 2, 'cal_tierra', open=True)
    A.fence(w, [(26, 74), (48, 74)], 'tapia', G)
    A.fence(w, [(49, 74), (60, 74)], 'estacas', G); A.fence(w, [(64, 74), (85, 74)], 'estacas', G); A.fence(w, [(86, 74), (100, 74)], 'seto', G)
    A.fence(w, [(100, 26), (100, 73)], 'guadua', G, gaps=[(100, 43), (100, 44), (100, 45)])
    for z in (42, 46): w.fill(100, G + 1, z, 100, G + 3, z, 'bamboo_fence')
    for z in (43, 45): w.set(100, G + 1, z, S('bamboo_fence_gate', facing='east', open=True))
    w.set(100, G + 1, 44, S('bamboo_fence_gate', facing='east', open=True))
    # back gate, one hundred and twenty-two metres of rope from Ursula's bed
    for x in (60, 64): w.fill(x, G + 1, 74, x, G + 4, 74, S('stripped_spruce_log')); w.set(x, G + 5, 74, 'spruce_slab')
    w.fill(59, G + 4, 74, 65, G + 4, 74, S('stripped_spruce_log', axis='x'))
    A.roof(w, [(58, 72, 66, 76)], G + 5, 'palma_gris', 1, gables='ew')
    for x in range(61, 64): w.set(x, G + 1, 74, S('spruce_fence_gate', facing='north', open=x != 63))
    w.sign(62, G + 3, 74, ['后门', '到床边：', '122 米', '绕树一圈'], hanging=True, rot=8, wood='spruce', color='white', back=['后门', '进来的人', '先擦脚', ''])


# ====================================================================== the chestnut
def chestnut(w):
    x, z = TREE; flora.chestnut(w, x, G, z, side='north', rng=np.random.default_rng(7)); _crown(w); _buttresses(w); flora.palm_shelter(w, x, G, 44, 5, .85, rng=np.random.default_rng(3))
    for z in (42, 46): w.fill(61, G + 3, z, 63, G + 3, z, 'air'); A.slat(w, (60.5, G + 3.6, z + .5), (64.5, G + 3.6, z + .5), 'jungle_planks', .2, .2)          # a pole instead of a fence: its posts hung down before the old man's forehead


def _crown(w):
    """The library tree ends in a tuft on bare poles; here the storeys grow together into one dome with holes of sky."""
    r = np.random.default_rng(12); p = flora.Plant(r, 20, 36); f = flora
    leaf = [({f.DARK: 2, f.MANGROVE: 3}, {f.JUNGLE: 3, f.OAK: 2}, {f.JUNGLE: 2, f.ACACIA: 2}), ({f.MANGROVE: 1}, {f.OAK: 1, f.DARK: 1}, {f.AZALEA: 2, f.JUNGLE: 2}), ({f.DARK: 1}, {f.JUNGLE: 1, f.ACACIA: 1}, {f.ACACIA: 1, f.OAK: 1})]
    for n, d, h, q in ((10, 12.4, 16.4, 3.4), (9, 10.8, 19.4, 3.6), (7, 8.2, 22.2, 3.7), (5, 4.6, 24.6, 3.6), (1, 0, 26.4, 3.6)):
        for k in range(n):
            a = 2 * math.pi * (k + r.uniform(-.24, .24)) / n + h; u = d * r.uniform(.9, 1.08); c = (u * math.cos(a), h + r.uniform(-.7, .7), u * math.sin(a)); g = q * r.uniform(.9, 1.15)
            p.blob(*c, g, g * .58, None, leaf[(k + n) % 3], .36, .06, .5, .4)
            for _ in range(2): b = r.uniform(0, 6.28); p.blob(c[0] + g * math.cos(b), c[1] + r.uniform(-.8, .5), c[2] + g * math.sin(b), g * .48, g * .34, None, leaf[k % 3], .35, .1, .6)
    p.stamp().put(w, TREE[0], G, TREE[1])


def _buttresses(w):
    """What makes it a Panama tree and no chestnut: thin walls of root that run out from the trunk, higher than a man."""
    cx, cz = TREE[0] + .5, TREE[1] + .5; T = '{Tags:["mac_yard_tree"],brightness:{sky:%d,block:0}}'
    for x, y, z in [(x, y, z) for x in range(TREE[0] - 9, TREE[0] + 10) for z in range(TREE[1] - 9, TREE[1] + 10) for y in (Y, Y + 1, Y + 2)]:                     # the cubes of the library roots go, trunk stays
        if math.hypot(x + .5 - cx, z + .5 - cz) > 3.7 and w.name(x, y, z).endswith(('oak_wood', 'mangrove_wood')): w.set(x, y, z, 'air')
    for a, H, R, bend in ((4, 5.0, 8.2, .5), (178, 4.4, 8.6, -.6), (41, 3.2, 6.6, .4), (137, 3.6, 7.0, -.5), (222, 3.8, 6.6, .5), (318, 3.4, 7.0, -.5), (72, 1.7, 5.0, .2), (112, 1.9, 5.4, 0)):
        q = lambda t: (cx + (2.2 + (R - 2.2) * t) * math.cos(math.radians(a)) - bend * t * t * math.sin(math.radians(a)), cz + (2.2 + (R - 2.2) * t) * math.sin(math.radians(a)) + bend * t * t * math.cos(math.radians(a)))
        h = lambda t: H * (1 - t) ** 1.9 + .06; n = 6; yaw = -a - 90
        for i in range(n):
            (x0, z0), (x1, z1) = q(i / n), q((i + 1) / n); L = math.hypot(x1 - x0, z1 - z0); ya = math.degrees(math.atan2(-(x1 - x0), z1 - z0)); y0 = 0; top = h((i + 1) / n); th = .62 - .32 * i / n
            while y0 < top - .02:                                              # wall of the fin, in pieces about a metre high
                k = min(1.15, top - y0); mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; w.block_display(mx, Y + y0 - .02, mz, 'oak_wood', (th, k + .02, L + .06), ya, 0, extra=T % (11 if i < 2 else 13)); y0 += k
            dx, dy, dz = x1 - x0, h((i + 1) / n) - h(i / n), z1 - z0; hz = math.hypot(dx, dz)                                    # its worn back
            w.block_display(x0, Y + h(i / n) - .1, z0, 'oak_wood', (th + .1, .3, math.hypot(hz, dy) + .05), ya, -math.degrees(math.atan2(dy, hz)), (-.5, -.5, 0), T % 14)
            for u in (.25, .75):
                X, Z = (int(math.floor(v)) for v in q((i + u) / n))
                for y in range(Y, Y + int(round(h((i + u) / n)))):
                    if w.is_air(X, y, Z): w.set(X, y, Z, 'barrier')


# ====================================================================== helpers for the buildings
def d(w, x, y, z, state, s, yaw=0, pitch=0, vr=.55, light=None): F._d(w, x, y, z, state, s, yaw, pitch, vr, light)


def item(w, x, y, z, it, s=.5, yaw=0, flat=False, comp='{}'): F._i(w, x, y, z, it, s, yaw, flat, comp)


def door(w, x, z, side, sch, wood, n=1, y=Y, open=False, top='lattice', hood='slab', h=3):
    """Door n wide in a wall that looks to `side`; (x, z) = its left leaf seen from outside."""
    A.door(A.face(w, x, y, z, side), n, h, sch, top=top, hood=hood, step=False, open=open, wood=wood)


def beams(w, x0, z0, x1, z1, y, axis='z', step=3, log='stripped_spruce_log', off=0):
    for t in range((x0 if axis == 'z' else z0) + off, (x1 if axis == 'z' else z1) + 1, step):
        w.fill(*((t, y, z0, t, y, z1) if axis == 'z' else (x0, y, t, x1, y, t)), S(log, axis=axis))


def glow(w, *cells, level=7):
    """Invisible fill light in free cells."""
    for x, y, z in cells:
        if w.is_air(x, y, z): w.set(x, y, z, S('light', level=level))


def band(w, x0, z0, x1, z1, y, state, h, t=.045):
    """Painted line or moulding along the four inner walls of a room whose free cells are x0..x1, z0..z1."""
    L, D = x1 - x0 + 1, z1 - z0 + 1; mx, mz = x0 + L / 2, z0 + D / 2
    d(w, mx, y, z0 + t / 2, state, (L, h, t)); d(w, mx, y, z1 + 1 - t / 2, state, (L, h, t)); d(w, x0 + t / 2, y, mz, state, (t, h, D)); d(w, x1 + 1 - t / 2, y, mz, state, (t, h, D))


def scorpion(w, x, y, z, side=None, yaw=0, k=1.):
    """On the floor, or flat on a wall that looks to `side`: (x, y, z) then lies in the plane of the wall, head down."""
    if side is None: put(w, x, y, z, 'scorpion', yaw, k); return
    q = {'south': 0, 'west': 90, 'north': 180, 'east': 270}[side]; s = .2 * k; dx, dz = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}[side]
    w.prop(x + dx * .505 * s, y, z + dz * .505 * s, 'scorpion', s, q, 90, extra='{view_range:.5f}')


def hang(w, x, y, z, name, side, k=1.):
    """Flat yard_ piece on a wall: (x, z) in the wall plane, y = its middle."""
    b = pb.BUILT[name]; t = -b.lo[2] / 16 * b.scale * k + .003; q = {'south': 0, 'west': 90, 'north': 180, 'east': 270}[side]; dx, dz = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}[side]
    w.prop(x + dx * t, y, z + dz * t, name, b.scale * k, q, extra='{view_range:.6f}')


def tiled(w, side, wall, a0, a1, y, state='light_blue_glazed_terracotta', h=.95):
    """Glazed tiles stuck on an inner wall: side the wall looks to, wall = its plane, a0..a1 cells along it."""
    for i, a in enumerate(range(a0, a1 + 1)):
        st = S(state, facing=('north', 'south')[i % 2]) if 'glazed' in state else state
        if side in ('east', 'west'): d(w, wall + (.02 if side == 'east' else -.02), y, a + .5, st, (.04, h, .995))
        else: d(w, a + .5, y, wall + (.02 if side == 'south' else -.02), st, (.995, h, .04))


def _calm(name, body=None, **k):
    """A colour scheme of arch without its patchwork: one plaster for the whole wall, so that rooms look painted and not mended."""
    q = A.Scheme.__new__(A.Scheme); q.__dict__.update(A.SCHEMES[name].__dict__); q.__dict__.update(k); q.body = body or q.body; return q


_LIME = ['mushroom_stem'] + ['smooth_quartz'] * 5
WASH = {n: _calm(n, _LIME) for n in ('cal_azul', 'cal_verde', 'cal_almagre')}
WINE, ROSE = _calm('vino', ['smooth_sandstone']), _calm('rosa', ['pink_terracotta', 'stripped_cherry_wood', 'stripped_cherry_wood', 'stripped_cherry_wood'])
MUD, GREY = _calm('cal_tierra', ['mushroom_stem', 'bone_block', 'bone_block', 'bone_block'], boards=['birch_planks']), _calm('gris', boards=['acacia_log'])


# ====================================================================== the two baths
def baths(w):
    """Two bathrooms under one tiled roof, x 37..49, z 48..56, porch to the north; barrels on stilts behind them."""
    w.fill(36, G, 45, 50, G, 57, 'mud_bricks'); A.floor(w, 37, 45, 49, 47, G, 'ladrillo')
    for x0, x1, sch in ((37, 43, 'cal_azul'), (43, 49, 'cal_verde')): A.room(w, x0, 48, x1, 56, Y, 4, 'cal', WASH[sch], .12)
    w.fill(43, Y, 48, 43, Y + 3, 56, 'smooth_quartz'); w.fill(43, Y, 48, 43, Y, 56, 'dark_prismarine')
    ro = A.roof(w, [(36, 45, 50, 57)], Y + 4, 'teja', .5, gables='we', eave='spruce')
    for x in (37, 43, 49): A.roof_gables(w, ro, 'w', x, 46, 56, Y + 4, 'bone_block' if x != 43 else 'smooth_quartz')
    for x in (37, 41, 45, 49): w.set(x, Y, 46, 'cobblestone_wall'); w.fill(x, Y + 1, 46, x, Y + 2, 46, 'spruce_fence')
    w.fill(37, Y + 3, 46, 49, Y + 3, 46, S('stripped_spruce_log', axis='x'))
    beams(w, 38, 49, 42, 55, Y + 4, 'z', 2, off=1); beams(w, 44, 49, 48, 55, Y + 4, 'z', 2, off=1); band(w, 38, 49, 42, 55, Y + 2.86, 'gold_block', .07); band(w, 38, 49, 42, 55, Y + 3.62, 'light_blue_concrete', .3); band(w, 44, 49, 48, 55, Y + 2.9, 'dark_prismarine', .1)
    door(w, 40, 48, 'n', 'cal_azul', 'warped'); door(w, 46, 48, 'n', 'cal_verde', 'weathered_copper', open=True)
    for x in (39, 47): A.window_arch(A.face(w, x, Y + 2, 56, 's'), 2 if x == 39 else 1, 2, 'cal_azul', grille=True) if x == 39 else (w.fill(x - 1, Y + 2, 56, x, Y + 2, 56, S('acacia_trapdoor', facing='south', open=True)))
    w.fill(37, Y + 2, 51, 37, Y + 2, 53, S('warped_trapdoor', facing='west', open=True)); w.fill(49, Y + 2, 51, 49, Y + 2, 53, S('waxed_oxidized_copper_trapdoor', facing='east', open=True))
    _bath_pope(w); _bath_women(w, ro); _bath_porch(w)
    # two hooped barrels up on stilts feed both baths through split bamboo
    for x in (41, 45):
        for z in (58, 60): w.set(x, Y, z, 'cobblestone'); w.fill(x, Y + 1, z, x, Y + 5, z, 'stripped_spruce_log')
    for z in (58, 60): w.fill(41, Y + 3, z, 45, Y + 3, z, 'spruce_fence')
    w.fill(41, Y + 6, 58, 45, Y + 6, 60, 'spruce_planks'); w.fill(40, Y + 6, 57, 46, Y + 6, 57, 'spruce_slab[type=top]'); w.fill(40, Y + 6, 61, 46, Y + 6, 61, 'spruce_slab[type=top]')
    for z in (58, 59, 60): w.set(40, Y + 6, z, 'spruce_slab[type=top]'); w.set(46, Y + 6, z, 'spruce_slab[type=top]')
    for x in (41.9, 45.1):
        d(w, x, Y + 7, 59.5, 'barrel[facing=up]', (1.7, 1.9, 1.7), 0, vr=1.4); d(w, x, Y + 7, 59.5, 'barrel[facing=up]', (1.7, 1.9, 1.7), 45, vr=1.4)
        for h in (.35, 1.45): d(w, x, Y + 7 + h, 59.5, 'polished_blackstone', (1.78, .09, 1.78), 0, vr=1.); d(w, x, Y + 7 + h, 59.5, 'polished_blackstone', (1.78, .085, 1.78), 45, vr=1.)
        A.slat(w, (x, Y + 7.2, 58.6), (x - (1.6 if x < 43 else -1.6), Y + 5.6, 55.2), 'bamboo_block[axis=y]', .16, .16, 1.4)
    for y in range(Y, Y + 7): w.set(43, y, 57, S('ladder', facing='north')) if y > Y + 9 else None
    w.emit(43.2, Y + 5.8, 59.5, 'dripping_water', (.9, 0, .5), 0, 1, 14, 24)


def _bath_pope(w):
    """West: the bath of the pope who never was. Sunken pool, petals and candles, silk on the hook; four pairs of small wet feet lead out."""
    F.tiles(w, 38, 49, 42, 55, G, 'blue', border='smooth_quartz'); w.fill(39, G - 1, 52, 41, G - 1, 54, 'prismarine_bricks'); w.fill(39, G, 52, 41, G, 54, 'water')
    for x, z in ((38, 51), (42, 51), (38, 55), (42, 55)): w.set(x, Y, z, 'quartz_pillar'); w.set(x, Y + 1, z, S('candle', candles=4, lit=True))
    w.fill(39, Y, 55, 41, Y, 55, 'smooth_quartz_slab')
    r = w.rng
    for k in range(9): d(w, float(r.uniform(39.3, 41.7)), G + .9, float(r.uniform(52.3, 54.7)), S('pink_petals', flower_amount=int(r.integers(1, 4)), facing=('north', 'east', 'south', 'west')[k % 4]), .8, float(r.uniform(0, 360)))
    F.shelf(w, 39, Y + 1, 55, 'north', [F.bottle(0xE58AB0), F.bottle(0x9A6BD0), F.bottle(0xF0D27A)], 'pale_oak'); F.shelf(w, 40, Y + 1, 55, 'north', [F.bottle(0x7AC0A0), 'honey_bottle', F.bottle(0xFFFFFF)], 'pale_oak'); F.shelf(w, 41, Y + 1, 55, 'north', ['white_candle', F.bottle(0xC04A4A), 'pink_dye'], 'pale_oak')
    put(w, 40.5, Y + .5, 55.35, 'candelabra', 180); put(w, 39.45, Y + .5, 55.45, 'yard_perfume', 180); put(w, 38.45, Y, 53.4, 'coffee_cup', 40); d(w, 41.5, Y + .5, 55.5, 'white_wool', (.6, .22, .4), 10); d(w, 41.5, Y + .72, 55.5, 'white_wool', (.5, .16, .36), -6)
    # purple silk robe and a paper mitre on the hooks by the door
    d(w, 42.9, Y + .55, 50.5, 'purple_wool', (.12, 1.15, .62), 0); d(w, 42.86, Y + 1.35, 50.12, 'purple_wool', (.12, .6, .2), 0, 0); d(w, 42.86, Y + 1.35, 50.88, 'purple_wool', (.12, .6, .2)); d(w, 42.8, Y + .5, 50.5, 'gold_block', (.14, .08, .66)); d(w, 42.92, Y + 1.7, 50.5, 'gold_block', (.1, .06, .2))
    d(w, 42.8, Y + 1.95, 49.6, 'white_wool', (.14, .55, .42)); d(w, 42.78, Y + 1.95, 49.6, 'gold_block', (.14, .08, .46)); d(w, 42.78, Y + 2.05, 49.6, 'gold_block', (.13, .4, .07))
    F.lamp(w, 41, Y + 1, 50, 9); w.set(40, Y + 4, 53, S('stripped_spruce_log', axis='x')); w.set(40, Y + 3, 53, 'iron_chain[axis=y]'); w.prop(40.5, Y + 2.95 - pb.INFO['censer'][1] * .4, 53.5, 'censer', .4, 0, extra='{view_range:.5f}'); w.emit(40.5, Y + 2.3, 53.5, 'white_ash', (.1, .1, .1), 0, 1, 12, 14)
    F.chair(w, 38, Y, 50, 'east', 'velvet', seat='purple'); d(w, 38.5, Y + .58, 50.5, 'white_wool', (.5, .1, .4), 20); F.rug(w, 40, 49, 41, 50, Y, 'persian')
    w.painting(38, Y + 1, 53, 'east', 'macondo:saint_a')
    w.painting(42, Y + 1, 53, 'west', 'macondo:saint_b')
    for z0 in (51.98, 55.0):                                                                                # velvet valance over the pool, gold fringe
        for i in range(3): d(w, 39.5 + i, Y + 3.25 + .1 * (i != 1), z0, 'purple_wool', (.98, .75 - .1 * (i != 1), .06)); d(w, 39.5 + i, Y + 3.19 + .1 * (i != 1), z0, 'gold_block', (.96, .06, .07))
    for z0, yaw in ((52.75, 12), (53.05, -4)): d(w, 38.45, Y, z0, 'purple_wool', (.34, .1, .15), yaw)
    d(w, 42.35, Y + .02, 54.2, 'brown_terracotta', (.6, .06, .5), 24); d(w, 42.45, Y + .02, 53.7, 'brown_terracotta', (.5, .05, .44), 70); item(w, 42.2, Y + .09, 54.1, 'gold_nugget', .22, 80, True); F.curtains(w, 39, Y, 55, 'north', 2, 3, 'purple', .6)
    # small wet footprints from the pool to the door, and one coin
    for k in range(9): z = 51.7 - k * .36; x = 40.35 + .12 * math.sin(k * 1.7); d(w, x + (.12 if k % 2 else -.12), Y + .035, z, 'light_blue_stained_glass', (.09, .004, .17), 6 * (k % 3))
    for k in range(6): d(w, 41.2 + .1 * (k % 2), Y + .035, 51.6 - .4 * k, 'light_blue_stained_glass', (.08, .004, .15), -14)
    item(w, 40.9, Y + .04, 49.3, 'gold_nugget', .25, 30, True); F.prop(w, 38.6, Y, 49.4, 'chamberpot_gold', .45, 200)
    w.set(42, Y, 49, S('decorated_pot', facing='west')); glow(w, (40, Y + 2, 50), (40, Y + 2, 54), level=6)
    w.sign(38, Y + 1, 49, ['水里加了', '花瓣', '加不了圣油', '（没轮到我）'], 'east', wood='pale_oak')


def _bath_women(w, ro):
    """East: cement tank, gourd, scorpions, the lifted tiles; Mauricio Babilonia on the roof, Meme below."""
    A.floor(w, 44, 49, 48, 55, G, 'cemento'); F.cistern(w, 46, Y, 53, 2, 2, 'light_gray_concrete', gourd=False)
    put(w, 45.45, Y + 1.09, 53.5, 'yard_gourd', 20); put(w, 48.5, Y + 1.09, 52.4, 'candlestick'); F.lamp(w, 48, Y + 2, 52, 9); d(w, 46.7, Y + 1.09, 52.45, 'white_wool', (.5, .14, .3), 12); d(w, 45.5, Y + 1.09, 55.3, 'potted_fern', .8); d(w, 48.4, Y + 1.09, 55.4, 'yellow_terracotta', (.22, .09, .14), 30)
    # the hole: five tiles gone, two pushed aside, shards on the floor
    for x, z in ((45, 50), (46, 50), (45, 49), (46, 49), (47, 50), (46, 51)): w.set(x, ro.at(x, z), z, 'air')
    for x in (45, 47): w.set(x, Y + 4, 50, S('stripped_spruce_log', axis='z'))
    w.set(46, Y + 4, 50, 'air'); w.set(46, Y + 4, 49, 'air'); w.set(46, Y + 4, 51, 'air')
    y1 = ro.at(48, 50)
    for x, z, yaw, pt in ((44.5, 50.4, 20, 14), (47.3, 49.5, 70, -18), (46.6, 51.4, -30, 22)): d(w, x, y1 + .75, z, 'brick_slab', (.9, .8, .9), yaw, pt, 1.2)
    for x, z, k, yaw in ((45.6, 50.6, .5, 20), (46.5, 50.2, .36, 70), (46.2, 51, .28, 130), (45.3, 49.9, .3, 200), (46.9, 50.9, .22, 40), (45.9, 49.5, .18, 95)): d(w, x, Y, z, 'granite_slab' if k < .3 else 'brick_slab', (k, k * .5, k * .7), yaw)
    yr = ro.at(46, 48); people.put(w, 46.5, yr + (1 if bl.STATE_PROPS[w.get(46, yr, 48)].get('type') == 'top' else .5), 48.62, 'mauricio_babilonia', 0, pose='crouching', pitch=48)                 # between the two beams, so that he is seen from the tank
    people.put(w, 44.7, Y, 52.1, 'meme', -140, pitch=-38)
    for x, y, z, side, k in ((44.0, Y + 1.3, 54.4, 'east', .8), (49.0, Y + 2.2, 50.2, 'west', .7), (47.4, Y + 1.6, 56.0, 'north', .9)): scorpion(w, x, y, z, side, 0, k)
    scorpion(w, 45.7, Y, 52.4 - .6, None, 200, .8); scorpion(w, 47.6, Y, 49.5, None, 60, .7); d(w, 47.62, Y + .1, 49.52, 'dark_oak_planks', (.13, .05, .3), 30); d(w, 47.62, Y + .15, 49.62, 'dark_oak_planks', (.14, .06, .1), 30)
    put(w, 45.45, Y + 1.09, 54.5, 'yard_soap', 90, .9); F.wall_lamp(w, 44, Y + 1, 53, 'east', 'oil'); w.text(44.03, Y + 1.55, 51.6, '蝎子 正 正 丅', .55, 270, color='#3a2a22', extra='{view_range:.3f}')
    for k in range(4): d(w, 45.62 + .28 * k, Y, 51.62, 'spruce_planks', (.2, .05, .62))                                    # duckboard before the tank
    for k in (0, 1): d(w, 46.04, Y + .02, 51.44 + .36 * k, 'spruce_planks', (1.2, .03, .07))
    put(w, 48.55, Y, 50.4, 'yard_basket_linen', 30, .8); tiled(w, 'north', 56, 45, 48, Y + 1.08, 'white_glazed_terracotta', .5)
    # hooks, mustard plasters on the shelf
    F.shelf(w, 44, Y + 1, 50, 'east', ['yellow_dye', F.bottle(0xD8B020), 'brush'], 'spruce'); w.sign(44, Y + 2, 50, ['芥末膏', '治什么都行', '不治蝴蝶'], 'east', wood='spruce', color='white')
    d(w, 48.92, Y + .7, 51.4, 'light_blue_wool', (.08, 1.1, .5)); d(w, 48.9, Y + 1.8, 51.4, 'spruce_planks', (.12, .06, .7)); F.chair(w, 48, Y, 49, 'west', 'stool'); d(w, 48.5, Y + .5, 49.5, 'white_wool', (.5, .1, .42), 14); put(w, 44.5, Y, 55.4, 'yard_bucket', 40)
    for k, (x, y, z) in enumerate(((45.6, Y + 2.4, 50.5), (46.7, Y + 1.5, 51.6), (45.2, Y + 3.2, 49.8))): w.prop(x, y, z, ('butterfly', 'butterfly_b', 'butterfly_c')[k], .28, 40 + 110 * k, extra='{view_range:.6f}')
    for x, y, z, yaw in ((47.2, Y + 1.12, 55.5, 30), (44.6, Y + 1.32, 50.5 - .9, 110)): put(w, x, y, z, 'butterfly_rest', yaw, .8)
    glow(w, (46, Y + 2, 54), (44, Y + 2, 54), level=6)
    w.butterflies(46.5, Y + 8, 51, 16, 5); w.sound_spot(46.5, Y + 6, 51, 'event.wings', 110, 12, .8)


def _bath_porch(w):
    F.bench(w, 43, Y, 47, 'north', 2, 'settle'); w.sign(39, Y + 1, 47, ['未来的教皇', '正在泡澡', '勿扰'], 'north', wood='pale_oak'); w.sign(47, Y + 1, 47, ['女浴室', '进门先数', '蝎子'], 'north', wood='pale_oak')
    A.rope(w, (41.5, Y + 2.7, 46.5), (45.5, Y + 2.7, 46.5), .12, 'birch_planks', .03, 4, .6)
    for x, c, h, l in ((42.3, 'white_wool', .95, .5), (43.2, 'light_blue_wool', .8, .42), (44.4, 'white_wool', 1.05, .56)): d(w, x, Y + 2.62 - h, 46.5, c, (l, h, .05), 0, vr=.8)
    F.water_jars(w, 38, Y, 47, 'north'); w.set(48, Y, 47, S('decorated_pot', facing='north')); w.set(49, Y, 47, 'potted_flowering_azalea_bush'); w.set(37, Y, 47, 'potted_fern'); put(w, 44.6, Y, 46.1, 'yard_bucket', 0)
    w.set(43, Y + 2, 47, S('lantern', hanging=True)); w.set(43, Y + 3, 47, S('spruce_fence')); put(w, 47.8, Y, 46.4, 'yard_basket_linen', 80, .9); put(w, 38.9, Y, 46.4, 'yard_boots', 200)
    d(w, 40.2, Y, 47.6, 'dark_oak_planks', (.12, .06, .28), 10); d(w, 40.5, Y, 47.62, 'dark_oak_planks', (.12, .06, .28), -6)


# ====================================================================== the aviary
def aviary(w):
    """Cage of green iron, nine across, with four open gateways: the birds may go where they like."""
    cx, cz = 31, 52; c = w.frame(cx, G, cz); I = 'waxed_oxidized_copper'
    out = lambda x, z: np.maximum(np.maximum(abs(x), abs(z)), (abs(x) + abs(z)) / 1.5)
    c.shape(-5, 0, -5, 5, 0, 5, lambda x, y, z: out(x, z) <= 4.4, {'polished_diorite': 1, 'calcite': 1}); c.shape(-5, 0, -5, 5, 0, 5, lambda x, y, z: (out(x, z) > 3.4) & (out(x, z) <= 4.4), 'smooth_stone')
    c.shape(-3, 0, -3, 3, 0, 3, lambda x, y, z: (abs(x) + abs(z)) % 2 == 1, 'dark_prismarine', only=('polished_diorite', 'calcite'))
    ring = [(x, z) for x in range(-4, 5) for z in range(-4, 5) if 3.4 < out(x, z) <= 4.4]
    posts = {(4, 2), (4, -2), (-4, 2), (-4, -2), (2, 4), (-2, 4), (2, -4), (-2, -4)}
    for x, z in ring:
        if (x, z) in posts: c.fill(x, 1, z, x, 5, z, S('waxed_oxidized_lightning_rod', facing='up')); c.set(x, 6, z, 'waxed_oxidized_cut_copper')
        elif x == 0 or z == 0: c.set(x, 4, z, S('waxed_oxidized_cut_copper_slab', type='top')); c.set(x, 5, z, 'waxed_oxidized_copper_bars'); c.set(x, 6, z, 'waxed_oxidized_cut_copper')
        else: c.fill(x, 1, z, x, 5, z, 'waxed_oxidized_copper_bars'); c.set(x, 6, z, 'waxed_oxidized_cut_copper')
    for x, z, f in ((0, 4, 'south'), (0, -4, 'north'), (4, 0, 'east'), (-4, 0, 'west')):                 # the four doors stand open and have done so for years
        if x != -4: c.door(x, 1, z, A.OPP[f], 'waxed_oxidized_copper', open=True); c.set(x, 3, z, S('waxed_oxidized_copper_trapdoor', facing=f, half='top'))
    for y, r in ((7, 3.9), (8, 3.4), (9, 2.6), (10, 1.6)):                     # dome of pierced plates on solid ribs
        n = {7: 3.0, 8: 2.4, 9: 1.4, 10: -1}[y]
        for x in range(-4, 5):
            for z in range(-4, 5):
                q = out(x, z)
                if n < q <= r + .1: c.set(x, y, z, 'waxed_oxidized_cut_copper' if x == 0 or z == 0 or (abs(x) == abs(z)) else 'waxed_oxidized_copper_grate')
    c.set(0, 11, 0, 'waxed_oxidized_cut_copper'); c.fill(0, 12, 0, 0, 13, 0, S('waxed_oxidized_lightning_rod', facing='up'))
    for x, z in posts: c.set(x, 7, z, 'waxed_oxidized_cut_copper_slab') if c.is_air(x, 7, z) else None
    # a dead guava as perch, bird bath, cages left open, seed
    b = lambda p, q, t, st='stripped_jungle_log': A.slat(w, (cx + p[0], Y + p[1], cz + p[2]), (cx + q[0], Y + q[1], cz + q[2]), st, t, t, .8)
    K, K2 = (-.35, 1.9, 1.25), (-.1, 3.2, 1.0); b((-.6, -.1, 1.5), K, .3); b(K, K2, .24)
    for a, e, t in ((K, (-2.3, 3.0, 2.2), .15), (K, (1.5, 2.7, 2.6), .14), (K2, (1.9, 4.3, 1.7), .15), (K2, (-1.6, 4.6, .1), .14), (K2, (.6, 4.9, -.7), .13), ((-1.35, 2.45, 1.75), (-1.7, 3.6, 2.7), .09), ((.6, 3.65, 1.3), (1.0, 4.9, 2.4), .09), ((-.9, 3.9, .5), (-2.5, 4.0, -.6), .09)): b(a, e, t)
    for x, y, z, k in ((-2.3, 3.0, 2.2, .7), (1.9, 4.2, 1.7, .8), (-1.6, 4.5, .1, .6)): d(w, cx + x, Y + y, cz + z, S('azalea_leaves', persistent=True), k, 40 * x)
    w.set(cx - 1, Y, cz + 1, 'light[level=0]'); d(w, cx - .5, Y - .02, cz + 1.5, 'coarse_dirt', (1.3, .1, 1.2), 20)
    d(w, cx + 2.5, Y, cz - .5, 'smooth_quartz', (.6, .14, .6)); d(w, cx + 2.5, Y + .14, cz - .5, 'quartz_pillar', (.26, .74, .26)); d(w, cx + 2.5, Y + .86, cz - .5, 'smooth_quartz', (.94, .14, .94)); d(w, cx + 2.5, Y + .94, cz - .5, 'light_blue_stained_glass', (.76, .075, .76)); w.emit(cx + 2.5, Y + 1.15, cz - .5, 'splash', (.18, 0, .18), 0, 1, 9, 14)
    for k, (x, y, z, yaw) in enumerate(((-2.0, 2.95, 2.05, 200), (1.6, 4.32, 1.65, 150), (-1.3, 4.45, .25, 190), (.95, 2.55, 2.2, 20), (-3.0, 0, -1.4, -60), (2.7, .98, -.3, 100), (.2, 0, -2.0, 10), (.45, 4.85, -.45, 60))): w.animal(cx + x, Y + y, cz + z, 'parrot', yaw, '{Variant:%d,Silent:1b,Sitting:1b}' % ((0, 3, 1, 2, 4, 0, 3, 1)[k]))
    _canaries(w)
    c.set(0, 9, 0, 'waxed_oxidized_copper_chain[axis=y]'); c.fill(0, 7, 0, 0, 8, 0, 'waxed_oxidized_copper_chain[axis=y]'); put(w, cx + .5, G + 7, cz + .5, 'bird_cage_tall', 30, 1.1, hang=True)
    c.set(2, 6, 2, 'iron_chain[axis=y]') if c.is_air(2, 6, 2) else None; put(w, cx + 2.5, G + 6.02, cz + 2.5, 'bird_cage_small', 70, 1.2, hang=True); put(w, cx - 1.6, G + 1, cz - 2.2, 'macaw_perch', 160); put(w, cx + 3, G + 1, cz + 1.4, 'yard_nest', 20)
    for x, z in ((-2.5, 2.6), (.4, 2.8), (1.6, -2.6)): d(w, cx + x, G + 1, cz + z, 'hay_block', (.7, .05, .6), 30 * x)
    F.sack(w, cx - 2.3, G + 1, cz + 3.2, 'maize', .8, 20); d(w, cx + .9, G + 1.01, cz + .3, 'yellow_terracotta', (.5, .02, .4), 25)
    people.put(w, cx + 1.9, Y, cz - 6.3, 'amaranta_ursula', 150, pitch=-34); put(w, cx + 1.0, Y, cz - 6.6, 'bird_cage_tall', 200, .9); put(w, cx - 2.4, Y, cz - .4, 'yard_can', 40, .9); F.chair(w, cx + 1, Y, cz + 2, 'west', 'bentwood'); put(w, cx + 1.5, Y + .98 - .42, cz + 2.45, 'book_stack', 70, .7)
    w.sound_spot(cx + .5, Y + 3, cz + .5, 'place.village_morning', 640, 13, .7)
    w.sign(cx + 2, Y + 1, cz - 5, ['鸟笼', '四面都开着', '鸟自己不走'], 'north', wood='pale_oak'); w.sign(cx + 3, Y, cz - 6, ['金丝雀', '二十五对', '放了', '全回老家了'], rot=7, wood='pale_oak')


def _canaries(w):
    """The birds Gaston had sent from the Canaries to fill the sky again: out of the north door, once round the ascending sheets, and home."""
    x0, z0 = 31.5, 47.4; P = [(x0, 1.5, z0), (32.4, 3.2, 45.0), (35.0, 5.4, 43.0), (38.2, 7.4, 42.2), (40.8, 9.4, 40.2), (41.2, 11.4, 36.8), (39.4, 13.2, 33.6), (36.4, 15.0, 31.6), (33.0, 17.0, 30.6), (30.0, 19.4, 28.6)]; p = np.array(P); r = np.random.default_rng(31)
    for k, t in enumerate(np.linspace(0, len(P) - 1.02, 42)):
        i = int(t); q = p[i] + (p[i + 1] - p[i]) * (t - i); v = p[i + 1] - p[i]; o = r.normal(0, .34, 3); pt = math.degrees(math.atan2(v[1], math.hypot(v[0], v[2])))
        w.prop(q[0] + o[0], Y + q[1] + o[1], q[2] + o[2], 'yard_canary_fly', .4 * (1 + .1 * (k % 3)), math.degrees(math.atan2(-v[0], v[2])) + 180 + r.uniform(-25, 25), pt * .6, extra='{Tags:["mac_yard_bird"],view_range:.5f}')
    for x, y, z, a in ((29.6, 3.1, 53.8, 30), (32.0, 2.85, 54.2, 200), (30.2, 4.35, 52.6, 90), (32.3, 4.45, 53.5, 10), (31.0, 6.1, 52.5, 120), (31.2, 0, 50.2, 180), (31.7, 0, 49.4, 150), (30.7, 0, 48.6, 200)): put(w, x, Y + y, z, 'yard_canary', a)


# ====================================================================== laundry and ironing room
def laundry(w):
    """Against the town wall, x 27..33, z 29..41: Fernanda's ironing room and the open wash porch."""
    A.floor(w, 27, 29, 33, 41, G, 'ladrillo'); A.room(w, 27, 29, 33, 35, Y, 4, 'cal', WINE, .06); A.floor(w, 28, 30, 32, 34, G, 'cemento_rojo')
    ro = A.roof(w, [(26, 28, 34, 42)], Y + 4, 'teja_vieja', .5, eave='spruce')
    w.fill(27, Y, 36, 27, Y + 3, 41, 'mud_bricks'); A.wall(w, 27, 35, 27, 41, Y, 4, 'cal', MUD, .3, 'e')
    for z in (38, 41): w.set(33, Y, z, 'cobblestone_wall'); w.fill(33, Y + 1, z, 33, Y + 2, z, 'spruce_fence')
    w.set(30, Y, 41, 'cobblestone_wall'); w.fill(30, Y + 1, 41, 30, Y + 2, 41, 'spruce_fence'); w.fill(28, Y + 3, 41, 32, Y + 3, 41, S('stripped_spruce_log', axis='x')); w.fill(33, Y + 3, 36, 33, Y + 3, 40, S('stripped_spruce_log', axis='z'))
    beams(w, 28, 30, 32, 34, Y + 3, 'x', 2); beams(w, 28, 36, 32, 40, Y + 3, 'x', 2, off=1)
    door(w, 33, 32, 'e', 'vino', 'dark_oak', open=True); A.window_shutters(A.face(w, 30, Y + 1, 29, 'n'), 1, 2, 'vino', flowers='red_tulip')
    w.fill(27, Y + 2, 31, 27, Y + 2, 33, S('jungle_trapdoor', facing='west', open=True))
    # ironing room
    F.table(w, 30, Y, 33, 'south', 3, 1, 'dark_oak', 'cloth', 'white'); put(w, 29.6, Y + 1.05, 33.4, 'yard_iron', 200); d(w, 30.6, Y + 1.04, 33.5, 'white_wool', (.9, .03, .7), 6); d(w, 30.75, Y + 1.06, 33.45, 'white_wool', (.5, .05, .4), -10); put(w, 31.3, Y + 1.05, 33.5, 'coffee_cup', 60)
    F.shelf(w, 28, Y + 2, 34, 'north', ['white_dye', 'honey_bottle', 'paper'], 'dark_oak'); F.shelf(w, 29, Y + 2, 34, 'north', ['light_blue_dye', F.bottle(0xF4F0E0), None], 'dark_oak'); w.painting(31, Y + 2, 34, 'north', 'macondo:fernanda_arms')
    F.chest_of_drawers(w, 28, Y, 31, 'east', 'dark_oak', 3, items=False)
    for z, k in ((30.5, 1), (31.5, .9), (32.4, 1.05)): put(w, 28.45, Y + 1.02, z, 'yard_linen', 90, k)
    put(w, 28.5, Y + 1.02 + .76, 30.5, 'yard_linen', 86, .85)
    F.trunk(w, 32, Y, 30, 'west', 'chest', ['{Slot:%db,id:"minecraft:white_carpet",count:%d}' % (k, k + 2) for k in range(5)])
    w.set(32, Y, 31, 'air'); d(w, 30.5, Y, 30.4, 'white_wool', (.7, .34, .5), 14); put(w, 32.4, Y + .9, 30.5, 'candelabra', 90, .9); w.set(32, Y + 1, 30, S('light', level=9))
    A.rope(w, (28.02, Y + 2.72, 32.5), (32.98, Y + 2.72, 32.5), .05, 'birch_planks', .03, 3, .5)
    for x, l, h in ((28.9, .7, .8), (31.6, .8, .7)): d(w, x, Y + 2.68 - h, 32.5, 'white_wool', (l, h, .04), 0)
    w.set(30, Y + 2, 32, S('lantern', hanging=True)); band(w, 28, 30, 32, 34, Y + 2.8, 'stripped_mangrove_wood', .16); w.lectern(32, Y, 34, 'west', '床单登记簿', '费尔南达', ['一月 十二条，绣金线。\n\n二月 十二条。\n\n三月 九条。\n少三条。\n去向：天上。', '已去信。\n收信人：上帝。\n内容：请将床单归还，\n至少还那条绣花的。\n\n回信：无。', '乌尔苏拉说算了。\n我说家里没有“算了”\n这一项。'])
    w.sign(29, Y + 1, 34, ['少了三条', '在天上', '催还中'], 'north', wood='dark_oak', color='white'); glow(w, (30, Y + 1, 31), level=7)
    F.wall_lamp(w, 32, Y + 1, 31, 'west', 'sconce'); F.curtains(w, 30, Y, 30, 'south', 1, 3, 'purple', .5); put(w, 28.6, Y, 33.3, 'yard_basket_linen', 20); put(w, 31.6, Y, 31.3, 'yard_basket_linen', 200, .85); put(w, 28.5, Y + 1.02, 32.75, 'yard_soap', 90) 
    F.rug(w, 29, 31, 31, 32, Y, 'persian'); people.put(w, 30.35, Y, 32.5, 'townswoman_a', 4, hat=False, hand=False, pitch=30); _calendar(w, 28.0, Y + 1.5, 30.6)
    d(w, 30.0, Y, 33.45, 'polished_blackstone', (.5, .1, .5), 45); d(w, 30.0, Y + .1, 33.45, 'magma_block', (.36, .06, .36), 45, light=12); put(w, 30.0, Y + .16, 33.45, 'yard_iron', 120, .8)
    # wash porch: long stone trough, copper on the fire, tubs
    w.fill(28, Y, 36, 29, Y, 40, 'stone_bricks'); w.replace(28, Y, 36, 29, Y, 40, 'stone_bricks', {'mossy_stone_bricks': 1, 'cracked_stone_bricks': 1}, .4); w.fill(28, Y, 37, 28, Y, 39, 'water')
    d(w, 29.5, Y + 1, 36.5, 'white_wool', (.7, .26, .6), 10); d(w, 29.5, Y + 1, 38.2, 'light_blue_wool', (.5, .14, .5), -20); d(w, 29.45, Y + 1, 39.7, 'yellow_terracotta', (.24, .1, .16), 20); put(w, 28.6, Y + 1, 40.4, 'yard_gourd'); d(w, 29.6, Y + 1, 37.4, 'spruce_planks', (.5, .07, .8), 4)
    w.set(31, Y, 40, S('campfire', lit=True)); w.set(31, Y + 1, 40, 'cauldron'); d(w, 31.5, Y + 1.85, 40.5, 'white_wool', (.7, .12, .7), 20); A.slat(w, (31.4, Y + 1.8, 40.5), (32, Y + 2.8, 40.3), 'stripped_oak_log', .07, .07, .5); w.emit(31.5, Y + 2.2, 40.5, 'cloud', (.2, .05, .2), .01, 1, 9, 32)
    put(w, 31.6, Y, 37.5, 'yard_washtub', 200); people.put(w, 31.5, Y, 36.55, 'worker_woman', 0, hat=False, hand=False, pitch=30) ; put(w, 32.6, Y, 39.1, 'yard_bucket', 0)
    put(w, 29.5, Y + 1, 39.1, 'yard_soap', 90); put(w, 30.4, Y, 40.2, 'yard_basket_linen', 60); put(w, 32.6, Y, 36.6, 'yard_basket_linen', 140, .9); put(w, 30.3, Y, 38.6, 'yard_washtub', 90, .85); w.prop(28.4, Y + 1.62, 40.65, 'yard_broom', .68, 200, -8, extra='{view_range:.5f}'); d(w, 33.5, Y + 2.05, 39.8, 'white_wool', (.06, .9, 1.1), vr=.8)
    w.set(31, Y + 2, 37, S('lantern', hanging=True)); w.sign(28, Y + 2, 38, ['费尔南达的', '单独洗', '单独晒', '单独叹气'], 'east', wood='spruce', color='white')
    for x, z in ((33, 36), (33, 40)): w.set(x, Y, z, 'potted_fern') if x == 33 and z == 36 else w.set(x, Y, z, S('decorated_pot', facing='east'))


def _calendar(w, x, y, z):
    """Fernanda's calendar: the days with a little gold key are the ones she keeps for herself. There are few others."""
    d(w, x + .02, y, z, 'dark_oak_planks', (.04, 1.1, .92)); d(w, x + .035, y + .05, z, 'white_terracotta', (.04, 1., .82)); d(w, x + .05, y + .84, z, 'red_terracotta', (.03, .16, .82))
    for q in range(35):
        a, b = q % 7, q // 7; key = q % 9 not in (4,); d(w, x + .058, y + .68 - b * .14, z - .33 + a * .11, 'gold_block' if key else 'gray_concrete', (.012, .075 if key else .03, .035 if key else .03), vr=.35)
        key and d(w, x + .058, y + .73 - b * .14, z - .33 + a * .11, 'gold_block', (.012, .03, .07), vr=.35)


# ====================================================================== bakery, candy kitchen, flour store
def bakery(w):
    """x 79..97, z 45..59: oven hall with two clay domes at its back, pink candy kitchen, lean-to for flour and wood."""
    A.room(w, 79, 45, 89, 54, Y, 4, 'cal', WASH['cal_almagre'], .14); A.room(w, 89, 45, 97, 52, Y, 4, 'cal', ROSE, .08); w.fill(89, Y, 46, 89, Y + 3, 53, 'smooth_quartz'); w.fill(89, Y, 46, 89, Y, 53, 'red_terracotta')
    F.tiles(w, 80, 46, 88, 53, G, 'brick', None); F.tiles(w, 90, 46, 96, 51, G, 'sun', 'polished_granite')
    ro = A.roof(w, [(78, 44, 90, 55), (88, 44, 98, 53)], Y + 4, 'teja', .5, eave='spruce')
    # flour store: boards under zinc
    A.floor(w, 90, 53, 97, 57, G, 'cocina')
    for a in ((90, 57, 97, 57, 's'), (97, 53, 97, 57, 'e'), (90, 55, 90, 57, 'w')): A.wall(w, *a[:4], Y, 3, 'clapboard', GREY, .1, a[4], plinth=0)
    w.fill(90, Y, 54, 90, Y + 3, 55, 'spruce_planks'); w.fill(90, Y + 3, 56, 90, Y + 3, 56, 'spruce_slab'); w.fill(97, Y + 3, 53, 97, Y + 3, 55, 'spruce_planks'); w.set(97, Y + 3, 56, 'spruce_slab'); A.roof(w, [(90, 54, 98, 58)], Y + 2, 'zinc_rojo', .5, lean='n', ridge=None); w.fill(91, Y + 3, 53, 96, Y + 3, 53, 'spruce_slab[type=top]')
    for x in range(91, 97): w.set(x, Y + 3, 54, 'spruce_planks') if w.is_air(x, Y + 3, 54) else None
    door(w, 84, 45, 'n', 'cal_almagre', 'mangrove', n=2, open=True, top='arch')
    door(w, 89, 48, 'w', 'cal_almagre', 'mangrove', open=True); door(w, 89, 53, 'w', 'cal_almagre', 'spruce', hood=None); door(w, 97, 48, 'e', 'rosa', 'pale_oak')
    A.window_shutters(A.face(w, 81, Y + 1, 45, 'n'), 1, 2, 'cal_almagre', flowers='red_tulip'); A.window_reja(A.face(w, 79, Y + 1, 49, 'w'), 2, 2, 'cal_almagre'); A.window_shutters(A.face(w, 94, Y + 1, 45, 'n'), 2, 2, 'rosa', flowers='allium')
    w.fill(97, Y + 1, 55, 97, Y + 1, 56, S('oak_trapdoor', facing='east', open=True))
    # clay domes with their mouths indoors
    for cx in (82, 86):
        smooth(w, cx - 3, Y, 55, cx + 3, Y + 5, 60, lambda x, y, z: ((x - cx) / 2.75) ** 2 + ((z - 56.6) / 2.9) ** 2 + (np.maximum(y - Y - .6, 0) / 3.5) ** 2 <= 1, {'full': {'mud_bricks': 5, 'packed_mud': 1}, 'stairs': 'mud_brick_stairs', 'slab': 'mud_brick_slab'})
        w.shape(cx - 3, Y, 55, cx + 3, Y, 60, lambda x, y, z: ((x - cx) / 2.9) ** 2 + ((z - 56.6) / 3.1) ** 2 <= 1, {'cobblestone': 2, 'mossy_cobblestone': 1, 'tuff': 1})
        w.fill(cx - 1, Y + 1, 54, cx + 1, Y + 2, 56, 'air'); w.fill(cx - 1, Y, 54, cx + 1, Y, 56, 'bricks'); w.fill(cx - 2, Y, 54, cx - 2, Y + 3, 54, 'bricks'); w.fill(cx + 2, Y, 54, cx + 2, Y + 3, 54, 'bricks'); w.fill(cx - 1, Y + 3, 54, cx + 1, Y + 3, 54, 'bricks')
        w.set(cx - 1, Y + 2, 54, S('brick_stairs', facing='west', half='top')); w.set(cx + 1, Y + 2, 54, S('brick_stairs', facing='east', half='top')); w.fill(cx - 1, Y + 1, 57, cx + 1, Y + 2, 57, 'blackstone')
        w.fill(cx - 1, Y + 1, 56, cx + 1, Y + 1, 56, 'campfire[lit=true,signal_fire=false]'); d(w, cx + .5, Y + 1, 55.72, 'magma_block', (2.7, .1, .5), light=15); d(w, cx + .9, Y + 1.1, 55.8, 'spruce_log[axis=x]', (.9, .2, .2), 14, light=13)
        for k, (x, z) in enumerate(((-.3, 54.6), (.5, 55.1), (1.2, 54.5))): item(w, cx + x, Y + 1.08, z, 'bread', .5, 40 * k, True)
    w.fill(80, Y, 53, 80, Y, 53, 'bricks'); w.fill(88, Y, 54, 88, Y + 3, 54, 'bricks')
    w.fill(84, Y + 4, 54, 84, Y + 9, 55, 'bricks'); w.fill(83, Y + 10, 53, 85, Y + 10, 56, 'brick_slab'); w.set(84, Y + 10, 54, 'bricks'); w.set(84, Y + 10, 55, 'bricks'); w.set(84, Y + 11, 54, 'mud_brick_wall'); w.set(84, Y + 11, 55, 'mud_brick_wall')
    w.emit(84.5, Y + 12, 55, 'campfire_cosy_smoke', (.1, 0, .1), .01, 1, 8, 96); w.sound_spot(84.5, Y + 1, 53, 'event.fire_wood', 400, 11, .8)
    w.fill(80, Y + 3, 53, 88, Y + 3, 53, S('dark_oak_stairs', facing='south', half='top'))                                                   # hood shelf over both mouths
    for k, x in enumerate((80.5, 82, 83.4, 84.6, 86.2, 87.6)): d(w, x, Y + 4, 53.6, ('potted_fern', 'decorated_pot', 'cauldron', 'flower_pot', 'decorated_pot', 'potted_red_tulip')[k], .5, 30 * k)
    _oven_hall(w); _candy_kitchen(w); _flour_store(w)


def _oven_hall(w):
    beams(w, 80, 46, 88, 52, Y + 4, 'z', 4, 'stripped_dark_oak_log'); band(w, 80, 46, 88, 53, Y + 2.9, 'red_terracotta', .1)
    F.table(w, 84, Y, 49, 'south', 4, 2, 'spruce'); t = Y + 1.05                                            # x 83..86
    put(w, 84.1, t, 49.6, 'yard_dough', 4); put(w, 86.2, t, 50.2, 'candy_animals_tray', 185); put(w, 86.3, t, 49.4, 'yard_candy_mould', 160); d(w, 83.4, t, 50.6, 'white_concrete_powder', (.5, .03, .3), 20); F.sack(w, 83.35, t, 49.35, 'flour', .5, 10); put(w, 85.2, t, 50.6, 'coffee_pot', 30, .9)
    people.put(w, 84.4, Y, 51.55, 'visitacion', 180, pitch=24); people.put(w, 82.2, Y, 52.25, 'townswoman_b', -12, hat=False, hand='{id:"minecraft:wooden_shovel",count:1}', pitch=16); people.put(w, 87.55, Y, 49.4, 'child_boy', 96, pitch=-8)
    # rising bread on the west wall, sacks, water, wood
    for k in range(3):
        d(w, 80.45, Y + .5 + k * .62, 51.4, 'spruce_planks', (.8, .06, 2.1), 0)
        for q in (0, 1): put(w, 80.45, Y + .56 + k * .62, 50.9 + q, 'yard_loaves', 90 + 4 * (q - k), .8)
    for z in (50.42, 52.38): d(w, 80.12, Y, z, 'stripped_spruce_log', (.09, 2.1, .09)); d(w, 80.78, Y, z, 'stripped_spruce_log', (.09, 2.1, .09))
    F.water_jars(w, 80, Y, 46, 'east'); F.sack(w, 80.5, Y, 47.6, 'flour', 1., 20); F.sack(w, 80.45, Y, 48.5, 'flour', .9, -30)
    for k, (x, y) in enumerate(((86.0, 0), (86.33, .0), (86.66, 0), (86.17, .28), (86.5, .28))): d(w, x, Y + y, 46.6 + .02 * k, 'spruce_log[axis=z]', (.3, .3, 1.1), 3 * k)
    F.shelf_row(w, 88, Y + 1, 51, 'west', 3, 2, 'spruce', ('bread', 'bread', 'honey_bottle', 'egg', 'pumpkin_pie', 'cookie'))
    F.wall_lamp(w, 82, Y + 1, 46, 'south', 'lantern'); w.set(84, Y + 3, 50, S('lantern', hanging=True))
    [put(w, x, Y + 3.98, z, n, y, 1, True) for x, z, n, y in ((80.5, 49.5, 'yard_onions', 0), (84.5, 47.4, 'yard_onions', 50), (88.5, 48.4, 'banana_stem', 0), (88.4, 52.4, 'yard_onions', 20))]
    pa.put(w, 86.5, Y + 2.35, 46.0, 'cuckoo_clock', on='wall'); w.prop(80.25, Y + .62, 49.5, 'yard_broom', .68, 280, -8, extra='{view_range:.5f}'); put(w, 81.6, Y, 46.6, 'yard_basket_eggs', 0); put(w, 82.7, Y, 46.5, 'bread_basket', 20, 1.4); put(w, 85.6, t, 49.35, 'yard_loaves', 12, .8)
    put(w, 88.45, Y + 1.0, 46.6, 'yard_jars', 90); w.barrel(88, Y, 46, 'up', ['{Slot:0b,id:"minecraft:wheat",count:32}', '{Slot:1b,id:"minecraft:sugar",count:12}', '{Slot:2b,id:"minecraft:egg",count:8}', '{Slot:4b,id:"minecraft:cocoa_beans",count:5}', '{Slot:13b,id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"半页没烧透的诗"}}'])
    for k in range(6): d(w, 81.0 + .32 * k, Y + 3.96 - .5, 46.12, ('red_terracotta', 'orange_terracotta')[k % 2], (.07, .5 - .06 * (k % 3), .07), 20 * k)
    # the trunk of verses beside the right-hand oven, axe still in the lid, ash on the bricks
    put(w, 87.35, Y, 52.1, 'yard_poem_trunk', 200); A.slat(w, (88.3, Y + .1, 51.2), (88.6, Y + 1.1, 51.5), 'stripped_oak_log', .06, .06, .5); d(w, 88.33, Y + .02, 51.23, 'iron_block', (.3, .16, .05), 40)
    for x, z, k in ((86.2, 53.4, .7), (85.6, 53.2, .4), (87.6, 53.5, .5)): d(w, x, Y + .002 * k, z, 'gray_concrete_powder', (k, .03 + .02 * k, .34), 40 * k)
    [put(w, x, yy, z, 'yard_page_%d' % q, a) for q, x, yy, z, a in ((0, 86.5, Y + .01, 52.6, 30), (1, 85.8, Y + .01, 53.0, -40), (2, 86.1, Y + 1.03, 54.4, 12), (2, 86.9, Y + 1.12, 55.2, 70), (1, 84.4, Y + .01, 52.8, 100))]; w.click(87.35, Y, 52.1, 'mac_yard_poems', 1.3, 1.)
    w.sign(87, Y + 2, 53, ['上校的诗', '共五卷', '火候：全熟'], 'north', wood='dark_oak', color='white')
    w.set(82, Y, 47, 'air'); put(w, 88.35, Y, 47.6, 'yard_mortar', 30)
    A.slat(w, (80.2, Y + .05, 53.05), (80.35, Y + 2.6, 53.7), 'stripped_birch_log', .07, .07, .6); d(w, 80.22, Y, 52.98, 'birch_planks', (.4, .5, .05), 6, -8)
    F.crucifix(w, 86, Y + 2, 46, 'south', .6); w.sign(82, Y + 2, 46, ['面包', '清早六点', '糖动物', '别给失眠的'], 'south', wood='mangrove', color='white'); glow(w, (82, Y + 2, 49), (87, Y + 2, 50), (85, Y + 2, 47), level=7)


def _candy_kitchen(w):
    beams(w, 90, 46, 96, 51, Y + 4, 'z', 3, 'stripped_cherry_log'); band(w, 90, 46, 96, 51, Y + 2.86, 'stripped_mangrove_wood', .12); band(w, 90, 46, 96, 51, Y + 3.7, 'white_terracotta', .22)
    F.stove(w, 93, Y, 51, 'north', 5, 'bricks', 'smooth_quartz', 'dark_oak'); w.fill(93, Y + 4, 51, 93, Y + 6, 51, 'bricks'); w.set(93, Y + 7, 51, 'brick_wall'); w.emit(93.5, Y + 8, 51.5, 'campfire_cosy_smoke', (.05, 0, .05), .01, 1, 14, 80)
    put(w, 92.4, Y + 1.12, 51.35, 'yard_sugar_pan', 200); people.put(w, 92.6, Y, 49.75, 'ursula', 0, hand='{id:"minecraft:stick",count:1}', pitch=26); w.emit(92.4, Y + 1.7, 51.2, 'cloud', (.1, .02, .1), .01, 1, 16, 16)
    F.table(w, 94, Y, 48, 'south', 3, 1, 'oak'); t = Y + 1.05; put(w, 93.5, t, 48.5, 'candy_animals_tray', 0, 1.1); put(w, 94.6, t, 48.5, 'yard_candy_mould', 0, 1.05); put(w, 95.6, t, 48.45, 'yard_panela', 20)
    people.put(w, 95.2, Y + .26, 47.1, 'child_girl', 10, pitch=14); w.set(95, Y, 46, 'air')
    for z in (46, 47): F.shelf(w, 90, Y + 1, z, 'east', [F.bottle(0x53904F), F.bottle(0xEEABB2), F.bottle(0xFCDB45)] if z == 46 else ['sugar', 'honey_bottle', F.bottle(0xC93C33)], 'cherry'); F.shelf(w, 90, Y + 2, z, 'east', ['green_dye', 'pink_dye', 'yellow_dye'] if z == 47 else ['cocoa_beans', 'sugar', 'honeycomb'], 'cherry')
    put(w, 90.6, Y, 50.4, 'yard_candy_pole', 30); put(w, 96.5, Y, 46.5, 'yard_candy_pole', 100, .9); F.sack(w, 90.5, Y, 46.5, 'salt', .85, 30); w.set(90, Y, 47, S('barrel', facing='up')); put(w, 90.5, Y + 1, 47.5, 'yard_panela', 90, .8)
    for k, (x, z) in enumerate(((90.5, 49.2), (93.4, 47.2), (93.6, 49.4), (96.4, 49.3), (96.5, 47.6))):               # animals drying on threads from the beams
        n = ('rooster', 'fish', 'pony')[k % 3]; w.prop(x, Y + 2.9, z, 'yard_candy_' + n, .3, 40 * k, extra='{view_range:.5f}'); A.slat(w, (x, Y + 3.05, z), (x, Y + 4, z + .01), 'white_wool', .015, .015, .4)
    w.set(96, Y + 2, 50, S('lantern', hanging=True)); w.set(96, Y + 3, 50, 'iron_chain[axis=y]'); w.set(96, Y, 50, S('decorated_pot', facing='west')) ; w.sign(90, Y + 2, 48 + 1, ['糖动物', '绿的公鸡', '粉的鱼', '尝一口，不困'], 'east', wood='cherry')
    F.side_table(w, 91, Y, 46, 'south', 'oak'); F.scales(w, 91.5, Y + .95, 46.5); F.curtains(w, 95, Y, 46, 'south', 2, 3, 'pink', .7); put(w, 95.8, Y + 1.0, 46.2, 'yard_jars', 0, .8) ; put(w, 96.4, Y, 47.35, 'yard_basket_eggs', 40, .8); put(w, 94.4, Y, 47.2, 'yard_toys', 200)
    d(w, 95.2, Y, 47.1, 'oak_planks', (.5, .26, .5), 10); tiled(w, 'east', 90, 49, 51, Y + 1, 'orange_glazed_terracotta', .5)
    w.sign(96, Y + 1, 49, ['孩子一天', '最多三只', '（已超）'], 'west', wood='cherry'); glow(w, (93, Y + 2, 47), (95, Y + 2, 50), level=8)


def _flour_store(w):
    F.sacks(w, 93, Y, 56, 'north', 3, ('flour', 'maize', 'rice')); F.barrels(w, 95, Y, 53, 'south', 2, 2)
    for y in (0, 1): w.set(96, Y + y, 56, S('spruce_log', axis='z')); w.set(96, Y + y, 55, S('spruce_log', axis='z'))
    w.set(96, Y, 54, S('spruce_log', axis='z')); F.field_tools(w, 91, Y, 56, 'north', 1); w.animal(92.5, Y, 54.6, 'cat', 130, '{variant:"minecraft:tabby",Sitting:1b,Silent:1b}')
    F.shelf(w, 93, Y + 1, 53, 'south', ['wheat', 'bowl', 'wheat_seeds'], 'spruce'); F.shelf(w, 92, Y + 1, 53, 'south', ['bread', 'brush', None], 'spruce'); d(w, 92.6, Y, 53.5, 'composter', (.8, .7, .8), 10); w.set(93, Y + 2, 54, S('lantern', hanging=True))
    put(w, 94.1, Y, 55.0, 'yard_quern', 160); put(w, 92.6, Y + .72, 53.5, 'yard_jars', 0, .7); d(w, 95.6, Y + 1.9, 53.06, 'stripped_birch_log[axis=z]', (.62, .62, .08)); d(w, 95.6, Y + 1.95, 53.1, 'white_terracotta', (.5, .5, .06)); d(w, 92.0, Y, 53.05, 'black_concrete', (.2, .16, .02)); put(w, 92.2, Y + .02, 53.3, 'yard_cheese', 30, .3)
    # somebody small went out through the flour; the tally on the wall knows what is missing, a sieve and a scoop hang below it
    for k in range(9): t = k / 8; d(w, 94.1 - 3.3 * t + .09 * math.sin(2 * k), Y + .004, 54.5 - .55 * t + (.09 if k % 2 else -.09), 'white_concrete_powder', (.17, .012, .09), 8 * (k % 3) - 6, vr=.45)
    w.text(92.6, Y + 1.62, 56.96, '面粉 正正丅\n玉米 正一\n老鼠 正正正', .62, 180, color='#efe9da', extra='{view_range:.35f}')
    for x, q in ((94.4, .62), (95.05, .46)): d(w, x, Y + 1.35, 56.95, 'composter', (q, q, .1), 0, vr=.6); d(w, x, Y + 1.35 + q * .08, 56.9, 'white_wool', (q * .8, q * .8, .02), 0, vr=.6); d(w, x, Y + 1.35 + q, 56.95, 'polished_blackstone', (.05, .08, .05), vr=.3)
    [put(w, x, Y + 2.9, z, 'yard_onions', a, .9, True) for x, z, a in ((92.2, 54.4, 20), (95.6, 54.4, 70))]
    w.sign(94, Y + 1, 53, ['面粉', '猫负责老鼠', '老鼠不负责'], 'south', wood='spruce', color='white'); d(w, 94.6, Y, 54.6, 'white_concrete_powder', (1.1, .02, .7), 25); glow(w, (95, Y + 2, 55), level=6)


# ====================================================================== granary annex on stone mushrooms
def granary(w):
    """x 90..98, z 27..35, floor at 72: boards under old thatch, up out of the reach of rats, ants and grandsons."""
    for x in (91, 94, 97):
        for z in (28, 31, 34):
            if (x, z) != (94, 31): w.set(x, Y, z, 'stone_brick_wall'); w.set(x, Y + 1, z, 'smooth_stone')
    F_ = Y + 2; w.fill(90, F_, 27, 98, F_, 35, 'spruce_planks'); w.walls(90, F_, 27, 98, F_, 35, S('stripped_spruce_log', axis='x')); w.fill(90, F_, 27, 90, F_, 35, S('stripped_spruce_log', axis='z')); w.fill(98, F_, 27, 98, F_, 35, S('stripped_spruce_log', axis='z'))
    y = F_ + 1; A.room(w, 90, 27, 98, 35, y, 4, 'clapboard', GREY, .16, plinth=0, frieze='jungle')
    ro = A.roof(w, [(89, 26, 99, 36)], y + 4, 'palma_gris', 1, thick=True); w.replace(91, F_, 28, 97, F_, 34, 'spruce_planks', {'oak_planks': 1}, .18)
    for k, x in enumerate((87, 88, 89)): w.fill(x, Y + k, 31, x, Y + k, 32, S('spruce_stairs', facing='east')); k and w.fill(x, Y, 31, x, Y + k - 1, 32, 'mud_bricks' if k == 1 else 'spruce_planks')
    for k, x in enumerate((87, 88, 89)): w.set(x, Y + k + 1, 30, 'spruce_fence') if k else None
    door(w, 90, 31, 'w', 'gris', 'spruce', n=2, y=y, open=True, hood=None)
    z = 29; w.fill(98, y + 1, z, 98, y + 2, z + 1, S('oak_trapdoor', facing='east', open=True)); w.fill(98, y + 1, z + 3, 98, y + 2, z + 4, S('oak_trapdoor', facing='east', open=True))
    # hoist hole in the floor
    w.fill(94, F_, 31, 95, F_, 32, 'air'); [w.set(x, F_, z, S('spruce_trapdoor', half='top', facing=f, open=True)) for x, z, f in ((94, 31, 'west'), (95, 31, 'east'))]; w.fill(95, y + 4, 28, 95, y + 4, 34, S('stripped_spruce_log', axis='z'))
    for x, z0, z1 in ((93.0, 31, 33), (96.0, 31, 33)): A.slat(w, (x, y + .9, z0), (x, y + .9, z1), 'stripped_spruce_log', .09, .09, .6); [d(w, x, y, zz, 'stripped_spruce_log', (.09, .95, .09)) for zz in (z0 + .1, z1 - .1)]
    w.fill(95, y + 1, 32, 95, y + 3, 32, 'iron_chain[axis=y]'); w.fill(95, y - 1, 32, 95, y, 32, 'iron_chain[axis=y]'); F.sack(w, 95.5, Y + .92, 32.5, 'maize', 1.05, 20)
    # inside
    F.pantry(w, 93, y, 28, 'south', 3, 'spruce'); F.barrels(w, 96, y, 28, 'south', 2, 2)
    w.fill(91, y, 33, 92, y, 34, 'composter[level=7]'); d(w, 92, y + 1, 34, 'yellow_terracotta', (1.7, .16, 1.7)); d(w, 92.1, y + 1.14, 34.1, 'yellow_terracotta', (1.1, .16, 1.1), 30); [item(w, 91.4 + .3 * k, y + 1.32, 33.6 + .25 * (k % 3), 'wheat', .4, 60 * k, True) for k in range(4)]
    F.sacks(w, 95, y, 34, 'north', 3, ('coffee', 'rice', 'beans')); w.set(97, y, 32, S('decorated_pot', facing='west')); w.set(97, y, 31, S('decorated_pot', facing='west')); w.set(97, y, 30, 'barrel[facing=up]'); F.scales(w, 97.5, y + 1, 30.5)
    for k, (x, z, n) in enumerate(((92.4, 29.5, 'yard_hams'), (93.6, 30.3, 'yard_hams'), (92.5, 32.6, 'yard_onions'), (94.4, 33.4, 'banana_stem'), (96.6, 29.4, 'yard_onions'), (96.6, 32.6, 'yard_hams'), (91.6, 31.0 - 1.4, 'yard_onions'))): put(w, x, y + 4 - (.0 if n != 'banana_stem' else 0), z, n, 40 * k, 1.05, True)
    for x in (91, 93): w.fill(x, y + 4, 28, x, y + 4, 34, S('stripped_spruce_log', axis='z'))
    w.fill(96, y + 4, 28, 96, y + 4, 34, S('stripped_spruce_log', axis='z'))
    w.set(93, y + 3, 32, S('lantern', hanging=True)); w.sign(91, y + 1, 30, ['第二粮仓', '双胞胎', '不知道有', '第二个'], 'east', wood='spruce', color='white'); w.sign(97, y + 2, 33, ['火腿：7', '再数一遍', '变成 6'], 'west', wood='spruce', color='white')
    put(w, 96.6, y + 1.0, 28.35, 'yard_jars', 0, .9); put(w, 91.6, y, 30.2 - .9, 'yard_basket_eggs', 10); put(w, 93.4, y, 34.35, 'yard_mortar', 200, .9); put(w, 96.35, y, 31.5, 'yard_panela', 90); w.animal(94.0, y, 29.6, 'cat', 40, '{variant:"minecraft:calico",Sitting:1b,Silent:1b}')
    d(w, 97.45, y + 1, 30.2, 'brown_terracotta', (.3, .05, .24), 30); d(w, 97.45, y + 1.05, 30.2, 'white_terracotta', (.27, .02, .21), 30)
    for k in range(7): d(w, 90 + 1.1 + .13 * (k % 2), y + 3.1 - .62, 33.1 + .24 * k, 'yellow_terracotta', (.09, .28, .09), 20 * k); d(w, 91.1 + .13 * (k % 2), y + 3.1 - .34, 33.1 + .24 * k, 'hay_block', (.05, .4, .05), 20 * k)
    glow(w, (92, y + 2, 29), (96, y + 2, 33), level=8)
    # shade below: cart, nests
    put(w, 97.3, Y, 29.5, 'yard_nest'); put(w, 91.6, Y, 33.2, 'yard_nest', 40); w.animal(96.4, Y, 33.2, 'chicken', 200, '{variant:"minecraft:warm",Silent:1b}'); w.set(93, Y, 34, 'barrel[facing=south]'); w.set(92, Y, 28, 'hay_block')
    w.set(89, y + 2, 33, S('lantern', hanging=True)); w.set(89, y + 3, 33, 'spruce_fence')


# ====================================================================== the stable
def stable(w):
    """Barn x 28..48, z 61..73, hay under a high plank roof: six stalls on a cobbled aisle, tack room, groom's room, loft."""
    A.floor(w, 28, 61, 48, 73, G, 'tierra'); _paint(w, 29, 66, 48, 68, ['cobblestone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'tuff'], 2.2, 61)
    A.room(w, 28, 61, 48, 73, Y, 5, 'adobe', MUD, 0)
    for x in (28, 35, 39, 43, 48):
        for z in (61, 73): w.fill(x, Y, z, x, Y + 4, z, 'stripped_spruce_log')
    for z in (65, 69): w.fill(28, Y, z, 28, Y + 4, z, 'stripped_spruce_log'); w.fill(48, Y, z, 48, Y + 4, z, 'stripped_spruce_log')
    ro = A.roof(w, [(27, 60, 49, 74)], Y + 5, 'tabla', 1, gables='we', eave='spruce')
    for x in (28, 48): A.roof_gables(w, ro, 'w', x, 61, 73, Y + 5, 'acacia_log')
    w.fill(29, Y + 4, 62, 47, Y + 4, 72, 'spruce_planks'); beams(w, 29, 62, 47, 72, Y + 3, 'z', 4, off=2); w.fill(29, Y + 3, 65, 47, Y + 3, 65, S('stripped_spruce_log', axis='x')); w.fill(29, Y + 3, 69, 47, Y + 3, 69, S('stripped_spruce_log', axis='x'))
    # rooms in the west end
    for z in (65, 69): w.fill(29, Y, z, 35, Y + 3, z, 'spruce_planks')
    for z0, z1 in ((62, 64), (70, 72)): w.fill(35, Y, z0, 35, Y + 3, z1, 'spruce_planks')
    w.fill(35, Y, 65, 35, Y + 3, 65, 'stripped_spruce_log'); w.fill(35, Y, 69, 35, Y + 3, 69, 'stripped_spruce_log')
    w.door(34, Y, 65, 'north', 'spruce', open=False); w.door(33, Y, 69, 'south', 'spruce', open=False)
    # gate, hay door, hoist
    w.clear(48, Y, 66, 48, Y + 3, 68); w.set(48, Y + 3, 66, S('spruce_stairs', facing='north', half='top')); w.set(48, Y + 3, 68, S('spruce_stairs', facing='south', half='top')); w.fill(48, Y + 4, 65, 48, Y + 4, 69, S('stripped_spruce_log', axis='z'))
    for z, f in ((65, 'east'), (69, 'east')): w.fill(49, Y, z, 49, Y + 2, z, S('spruce_trapdoor', facing=f, open=True)); w.fill(49, Y, z + (-1 if z == 65 else 1), 49, Y + 2, z + (-1 if z == 65 else 1), S('spruce_trapdoor', facing=f, open=True))
    w.clear(48, Y + 6, 66, 48, Y + 8, 68); w.fill(48, Y + 9, 65, 48, Y + 9, 69, S('stripped_spruce_log', axis='z')) ; w.fill(46, Y + 10, 67, 51, Y + 10, 67, S('stripped_dark_oak_log', axis='x')); w.fill(50, Y + 6, 67, 50, Y + 9, 67, 'iron_chain[axis=y]'); d(w, 50.5, Y + 5.1, 67.5, 'hay_block', (.9, .9, .9), 20, vr=1.2)
    for z in (66, 68): w.set(49, Y + 7, z, S('spruce_trapdoor', facing='east', open=True)) if w.is_air(49, Y + 7, z) else None
    for x in (31, 38, 42, 46): w.fill(x, Y + 2, 61, x, Y + 2, 61, S('oak_trapdoor', facing='north', open=True)); w.fill(x, Y + 2, 73, x, Y + 2, 73, S('oak_trapdoor', facing='south', open=True))
    w.fill(28, Y + 6, 66, 28, Y + 7, 68, S('oak_trapdoor', facing='west', open=True))
    _stalls(w); _tack(w); _groom(w); _loft(w)
    for x in (37, 41, 45): w.set(x, Y + 3, 67, 'iron_chain[axis=y]'); w.set(x, Y + 2, 67, S('lantern', hanging=True))


def _stalls(w):
    r = w.rng; C = '{Silent:1b,Tame:1b,%s}'
    who = [(36, 'n', 'mule', '', ['骡子', '谁的话', '都不听']), (40, 'n', None, '', ['空着', '换磁铁了', '至今没后悔', '（他没有）']), (44, 'n', 'horse', 'Variant:4,equipment:{saddle:{id:"minecraft:saddle",count:1}}', ['上校的马', '三十二仗', '全输了', '马没有错']),
           (36, 's', 'donkey', '', ['驴', '比上面那位', '懂事']), (40, 's', 'horse', 'Variant:1', ['拉车的', '星期三休息']), (44, 's', 'mule', 'Age:-2000000000', ['小的', '还不会犟'])]
    for x, side, kind, tag, text in who:
        z0, z1, f = (62, 65, 'south') if side == 'n' else (72, 69, 'north'); zi = 1 if side == 'n' else -1
        for e in ((x + 3,) if x < 44 else (x + 3,)): w.fill(e, Y, min(z0, z1), e, Y, max(z0, z1), 'spruce_planks'); w.fill(e, Y + 1, min(z0, z1), e, Y + 1, max(z0, z1), 'spruce_fence'); w.fill(e, Y, z1, e, Y + 2, z1, 'stripped_spruce_log')
        w.fill(x, Y, z1, x + 2, Y, z1, 'spruce_fence'); w.set(x + 1, Y, z1, S('spruce_fence_gate', facing=f, open=kind is None))
        for i in range(3):
            for k in range(3):
                if r.random() < .8: d(w, x + i + .5, Y + .002, z0 + k * zi + .5, 'hay_block', (.9, .03 + .012 * ((i + k) % 3), .9), 90 * ((i + k) % 2))
        w.set(x, Y, z0, 'water_cauldron[level=%d]' % (3 if kind else 1)); w.set(x + 2, Y, z0, 'composter[level=0]'); kind and d(w, x + 2.5, Y + .6, z0 + .5, 'hay_block', (.84, .55, .84))
        w.set(x + 1, Y + 1, z0, S('spruce_trapdoor', facing=f, open=True)); d(w, x + 1.5, Y + 1.05, z0 + (.34 if side == 'n' else .66), 'hay_block[axis=x]', (.9, .6, .2))
        if kind: w.animal(x + 1.5, Y, z0 + 1.6 * zi + (.5 if side == 'n' else .5), kind, 8 if side == 'n' else 172, C % tag if tag else '{Silent:1b,Tame:1b}')
        w.sign(x + 3, Y + 1, z1 + zi, text, 'south' if side == 'n' else 'north', wood='spruce', color='white')
    for x, z, side in ((39.5, 65.98, 'south'), (43.5, 65.98, 'south'), (39.5, 69.02, 'north'), (43.5, 69.02, 'north')): hang(w, x, Y + 2.2, z + (.02 if side == 'south' else -.02), 'yard_collar', side, .8)
    put(w, 46.4, Y, 66.4, 'yard_barrow', 100, .9); put(w, 37.4, Y, 68.6, 'yard_bucket', 0); put(w, 38.2, Y, 68.55, 'yard_bucket', 50, .9); F.sack(w, 42.6, Y, 66.35, 'maize', .9, 20); w.prop(39.5, Y + .62, 66.2, 'yard_broom', .68, 10, -8, extra='{view_range:.5f}'); put(w, 41.4, Y, 68.6, 'yard_boots', 60)
    for x, z in ((36.4, 64.9), (46.3, 69.2)): d(w, x, Y + 3.05 - .25, z, 'mud_bricks', (.4, .26, .3)); d(w, x, Y + 3.04, z, 'black_wool', (.16, .1, .1), 30)          # swallows' nests under the beams
    put(w, 41.5, Y + .02, 63.3, 'yard_nest', 10); w.animal(41.6, Y - .16, 63.4, 'chicken', 200, '{variant:"minecraft:warm",Silent:1b}'); put(w, 41.2, Y, 64.3, 'magnet_ingots', 30, .7)


def _tack(w):
    """x 29..34, z 62..64: saddles, collars, horse medicine, a mended boot."""
    A.floor(w, 29, 62, 34, 64, G, 'tablas'); put(w, 30.6, Y, 63.2, 'yard_saddle', 70); put(w, 32.9, Y, 62.75, 'yard_saddle', 100, .95)
    for z, y in ((62.55, .9), (63.55, 1.05)): put(w, 29.17, Y + y, z, 'yard_collar', 270)
    for x in (31.6, 33.7): put(w, x, Y + 1.5, 62.17, 'yard_collar', 0, .9)
    F.shelf(w, 29, Y + 2, 64, 'east', ['glass_bottle', F.bottle(0x6A4A20), 'brush'], 'spruce'); F.shelf(w, 34, Y + 1, 62, 'west', ['leather', 'lead', 'iron_nugget'], 'spruce')
    w.set(29, Y, 64, 'barrel[facing=up]'); put(w, 29.4, Y + 1, 64.5, 'oil_lamp', 0); F.lamp(w, 29, Y + 1, 64, 10); F.bench(w, 31, Y, 64, 'north', 2, 'plank'); d(w, 31.2, Y + .52, 64.5, 'brown_wool', (.24, .5, .22), 20); d(w, 31.28, Y + .52, 64.32, 'brown_wool', (.2, .14, .4), 20); item(w, 31.8, Y + .53, 64.4, 'lead', .45, 20, True)
    d(w, 33.45, Y, 64.55, 'red_wool', (.8, .18, .6)); d(w, 33.45, Y + .18, 64.55, 'brown_wool', (.8, .18, .6), 4); d(w, 33.45, Y + .36, 64.55, 'yellow_terracotta', (.76, .14, .56), -3)
    hang(w, 31.4, Y + 2.35, 65.0, 'yard_bridles', 'north', .9); put(w, 34.45, Y, 62.45, 'yard_boots', 250); put(w, 33.4, Y + .5, 64.55, 'yard_jars', 180, .85); put(w, 33.7, Y, 62.5, 'yard_bucket', 0, .9); [d(w, 29.9, Y + .02 + .07 * k, 64.0 - .3, 'stripped_birch_log', (.42 - .03 * k, .07, .42 - .03 * k), 24 * k) for k in range(4)]
    d(w, 31.0, Y + 2.0, 62.04, 'spruce_planks', (.9, .05, .1)); F.wall_lamp(w, 34, Y + 2, 63, 'west', 'lantern')
    for k, (c1, c2) in enumerate((('red_wool', 'yellow_wool'), ('blue_wool', 'white_wool'), ('green_wool', 'red_wool'))): d(w, 30.2 + .75 * k, Y + .75, 64.95, c1, (.66, .8, .06)); d(w, 30.2 + .75 * k, Y + .95, 64.93, c2, (.67, .1, .07)); d(w, 30.2 + .75 * k, Y + 1.25, 64.93, c2, (.67, .1, .07))
    w.painting(32, Y + 1, 62, 'south', 'macondo:colonel_portrait'); w.prop(29.2, Y + 2.02, 62.6, 'hat_straw', .5, 90, 0, extra='{view_range:.5f}')
    w.sign(30, Y + 2, 62, ['鞍具', '用完挂回去', '（没人挂）'], 'south', wood='spruce', color='white'); glow(w, (32, Y + 2, 63), level=7); band(w, 29, 62, 34, 64, Y + 2.86, 'stripped_dark_oak_log', .1)


def _groom(w):
    """x 29..34, z 70..72: the groom has the day off; dominoes, circus poster, hammock."""
    A.floor(w, 29, 70, 34, 72, G, 'tablas'); F.rug(w, 31, 70, 33, 71, Y, 'wayuu'); F.hammock(w, 31, Y, 72, 'south', 'red', 3.6)
    F.table_round(w, 34, Y, 71, 'spruce'); put(w, 34.45, Y + .95, 71.45, 'dominoes', 30, .95); d(w, 34.8, Y + .95, 71.8, 'candle[lit=true]', .8); F.lamp(w, 34, Y + 1, 71, 9); F.chair(w, 33, Y, 70, 'south', 'stool'); F.chair(w, 34, Y, 70, 'south', 'hide')
    w.prop(29.06, Y + 1.62, 72.35, 'poster_circus', .9, 270)
    F.shelf(w, 31, Y + 2, 72, 'north', ['bowl', 'glass_bottle', 'book'], 'spruce'); w.chest(29, Y, 70, 'east', ['{Slot:1b,id:"minecraft:leather_boots",count:1}', '{Slot:4b,id:"minecraft:apple",count:3}', '{Slot:11b,id:"minecraft:paper",count:2}'])
    d(w, 34.9, Y + 1.6, 70.2, 'spruce_planks', (.12, .06, .5)); w.prop(34.75, Y + 1.7, 70.25, 'hat_straw', .5, 90, 0) ; w.sign(33, Y + 2, 72, ['马戏团来了', '请假半天'], 'north', wood='spruce', color='white'); put(w, 29.45, Y + .88, 70.5, 'accordion', 280, .9); put(w, 33.6, Y, 72.4, 'yard_boots', 160); w.painting(29, Y + 2, 71, 'east', 'macondo:cotes_raffle'); w.painting(31, Y + 1, 70, 'south', 'macondo:carnival_queen'); F.shelf(w, 34, Y + 2, 72, 'north', ['bread', F.bottle(0xD8C080), 'apple'], 'spruce'); put(w, 34.3, Y + .95, 71.85, 'coffee_cup', 0); w.prop(34.6, Y + 1.0, 70.7, 'playing_cards', .15, 40, extra='{view_range:.4f}'); F.wall_lamp(w, 34, Y + 1, 72, 'west', 'lantern'); glow(w, (31, Y + 2, 71), (33, Y + 2, 71), level=9)


def _loft(w):
    """Hay up to the rafters; the twins have a hiding place where they trade shirts and names."""
    y = Y + 5; r = w.rng; w.clear(29, Y + 4, 66, 34, Y + 4, 67); w.fill(29, Y + 3, 66, 34, Y + 3, 67, 'air')
    for k in range(5): w.set(33 - k, Y + k, 66, S('spruce_stairs', facing='west')); w.set(33 - k, Y + k, 67, S('spruce_stairs', facing='west'))
    w.fill(28, Y + 4, 66, 28, Y + 4, 67, 'stripped_spruce_log'); w.fill(29, Y + 4, 66, 29, Y + 4, 67, S('spruce_stairs', facing='west'))
    for k in range(1, 5): w.fill(33 - k, Y, 66, 33 - k, Y + k - 1, 67, 'spruce_planks')
    w.fill(30, y, 68, 35, y, 68, 'spruce_fence'); w.fill(35, y, 65, 35, y, 67, 'spruce_fence'); w.fill(30, y, 65, 35, y, 65, 'spruce_fence')
    for x in range(36, 48):                                                                                         # drifts of hay along both slopes
        for z in (63, 64, 65, 69, 70, 71):
            h = int(np.clip(A.noise(np.array(x), np.array(0), np.array(z), 2.2, 71) * 4.4 - 1.1 + (z in (63, 71)), 0, 3))
            for q in range(h):
                if w.is_air(x, y + q, z): w.set(x, y + q, z, S('hay_block', axis=('x', 'y', 'z')[(x + q + z) % 3]))
    for x in range(29, 48):
        for z in (62, 72): w.set(x, y, z, 'hay_block') if w.is_air(x, y, z) else None
    for k in range(34): x, z = float(r.uniform(36, 47.6)), float(r.uniform(66, 69)); d(w, x, y + .003, z, 'hay_block', (.7, .03, .5), float(r.uniform(0, 90)))
    for x in (32, 38, 44): w.fill(x, y + 4, 65, x, y + 4, 69, S('stripped_spruce_log', axis='z')); w.set(x, y + 5, 67, 'spruce_fence')
    w.set(38, y + 3, 67, S('lantern', hanging=True)); w.set(32, y + 3, 67, S('lantern', hanging=True))
    # the twins
    w.clear(40, y, 69, 43, y + 2, 71); people.put(w, 41.3, y, 70.4, 'child_boy', 200); people.put(w, 42.7, y, 70.3, 'child_boy', 160, scale=.68)
    d(w, 40.6, y + 1.1, 71.9, 'stripped_spruce_log', (.08, .08, .3)); d(w, 40.6, y + .62, 71.85, 'light_blue_wool', (.5, .55, .06)); d(w, 41.5, y + .62, 71.85, 'yellow_wool', (.5, .55, .06)); d(w, 41.5, y + 1.1, 71.9, 'stripped_spruce_log', (.08, .08, .3))
    w.sign(40, y, 69, ['我是他', '他是我', '别告诉', '曾祖母'], None, 9, wood='spruce', color='white')
    d(w, 42, y, 69.6, 'oak_planks', (.6, .3, .5), 12); put(w, 41.95, y + .3, 69.6, 'chess_board', 12, .7); put(w, 43.2, y, 69.5, 'coffee_cup')
    A.slat(w, (45.2, y, 66.4), (45.9, y + 1.7, 65.6), 'stripped_oak_log', .06, .06, .6); [A.slat(w, (45.9 + .1 * q, y + 1.68, 65.6), (46.05 + .1 * q, y + 2.1, 65.42), 'polished_blackstone', .03, .03, .5) for q in (-1, 0, 1)]
    w.animal(46.4, y, 68.6, 'cat', 60, '{variant:"minecraft:black",Sitting:1b,Silent:1b}'); put(w, 40.7, y, 69.4, 'yard_toys', 60); [w.prop(41.4 + .35 * k, y + .06, 69.15, 'yard_candy_' + n, .2, 30 * k, -90, extra='{view_range:.4f}') for k, n in enumerate(('rooster', 'fish', 'pony', 'fish'))]
    w.chest(43, y, 71, 'north', ['{Slot:3b,id:"minecraft:cookie",count:7}', '{Slot:4b,id:"minecraft:string",count:2}', '{Slot:13b,id:"minecraft:glass_bottle",count:1}', '{Slot:22b,id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"换名字的契约（按手印）"}}']); F.lamp(w, 42, y + 1, 69, 9); put(w, 42.3, y + .3, 69.75, 'oil_lamp', 0, .8); put(w, 44.4, y, 69.2, 'yard_basket_linen', 0, .8)
    for k in range(5): d(w, 34.4, y + .02 + .08 * k, 68.9, 'stripped_birch_log', (.5 - .03 * k, .08, .5 - .03 * k), 24 * k)
    glow(w, (41, y + 2, 67), (46, y + 3, 67), (36, y + 3, 67), level=9)


# ====================================================================== pigs, with the vultures' rail
def pigs(w):
    """x 50..59, z 62..73: wallow, trough, sty; the north rail belongs to the vultures who wait for the old man under the tree."""
    _paint(w, 50, 62, 59, 73, ['mud', 'packed_mud', 'mud', 'muddy_mangrove_roots', 'coarse_dirt', 'mud'], 2.6, 81)
    A.fence(w, [(50, 73), (50, 62), (59, 62), (59, 73)], 'pirca', G, gaps=[(57, 62)]); w.replace(50, Y, 62, 59, Y, 62, ('cobblestone_wall', 'mossy_cobblestone_wall', 'cobblestone', 'andesite_wall'), 'spruce_fence'); w.set(57, Y, 62, S('spruce_fence_gate', facing='north'))
    for x in (50, 53, 56, 58): w.set(x, Y + 1, 62, 'spruce_fence')
    for a, b in ((50.1, 56.9), (57.9, 60.2)): A.slat(w, (a, Y + 1.94, 62.46), (b, Y + 1.9, 62.54), 'stripped_spruce_log', .17, .15, 1.4)                  # the rail they sit on
    for x, z in ((53, 65), (54, 65), (53, 66), (54, 66), (55, 66), (54, 67)): w.set(x, G, z, 'water'); w.set(x, G - 1, z, 'mud')
    # sty
    w.fill(51, G, 69, 55, G, 72, 'packed_mud'); w.fill(51, Y, 72, 55, Y + 1, 72, 'mud_bricks'); w.fill(51, Y, 69, 51, Y + 1, 72, 'mud_bricks'); w.fill(55, Y, 69, 55, Y + 1, 72, 'mud_bricks')
    for x in (51, 55): w.fill(x, Y + 1, 69, x, Y + 1, 69, 'spruce_fence')
    A.roof(w, [(50, 68, 56, 73)], Y + 2, 'palma', .5, gables='we')
    for x, z in ((52, 71), (53, 71), (54, 71), (52, 70), (54, 70)): d(w, x + .5, Y, z + .5, 'hay_block', (.95, .12 + .06 * (x % 2), .95), 90 * (x % 2))
    put(w, 57.2, Y, 65.4, 'yard_feed', 84, 1.1)
    for x, z, yaw, b in ((53.2, 70.6, 190, ''), (56.2, 65.6, -100, ''), (52.2, 65.4, 130, ''), (54.4, 70.9, 150, ',Age:-2000000000'), (56.0, 67.8, 40, ',Age:-2000000000')): w.animal(x, Y - (.12 if z < 66 and x < 54 else 0), z, 'pig', yaw, '{Silent:1b,variant:"minecraft:warm"%s}' % b)
    w.sign(56, Y, 61, ['猪', '尾巴：正常', '已逐只查过'], 'north', wood='spruce', color='white')
    w.set(59, Y, 66, 'air'); w.set(59, Y, 66, 'cobblestone_wall'); put(w, 58.3, Y, 70.6, 'yard_bucket', 40)
    w.set(51, Y + 1, 68, 'air')


# ====================================================================== cows, milk, cheese
def dairy(w):
    """x 64..74, z 62..73: corral, milking bay open to the north, cool white dairy beside it."""
    _paint(w, 64, 62, 74, 66, ['packed_mud', 'coarse_dirt', 'packed_mud', 'rooted_dirt', 'packed_mud'], 2.6, 85)
    A.room(w, 64, 66, 74, 73, Y, 4, 'cal', WASH['cal_azul'], .14); w.fill(69, Y, 67, 69, Y + 3, 72, 'smooth_quartz'); w.fill(69, Y, 67, 69, Y, 72, 'stripped_warped_hyphae')
    w.clear(65, Y, 66, 68, Y + 2, 66); w.fill(64, Y + 3, 66, 69, Y + 3, 66, S('stripped_spruce_log', axis='x')); w.set(64, Y, 66, 'cobblestone_wall'); w.fill(64, Y + 1, 66, 64, Y + 2, 66, 'spruce_fence')
    A.floor(w, 65, 67, 68, 72, G, 'cocina'); A.floor(w, 70, 67, 73, 72, G, 'marmol')
    ro = A.roof(w, [(63, 65, 75, 74)], Y + 4, 'teja_vieja', .5, gables='we', eave='spruce'); [A.roof_gables(w, ro, 'w', x, 66, 73, Y + 4, 'bone_block') for x in (64, 69, 74)]
    door(w, 72, 66, 'n', 'cal_azul', 'warped', open=True); w.fill(74, Y + 2, 69, 74, Y + 2, 70, S('warped_trapdoor', facing='east', open=True)); w.fill(71, Y + 2, 73, 72, Y + 2, 73, S('warped_trapdoor', facing='south', open=True))
    beams(w, 65, 67, 68, 72, Y + 4, 'x', 2, off=1); beams(w, 70, 67, 73, 72, Y + 4, 'x', 2, off=1); band(w, 70, 67, 73, 72, Y + 2.86, 'stripped_warped_hyphae', .1)
    # corral
    for x in (64, 69, 74): w.fill(x, Y, 62, x, Y + 1, 62, 'spruce_fence')
    A.fence(w, [(64, 65), (64, 62), (74, 62), (74, 65)], 'estacas', G, gaps=[(72, 62), (71, 62)]); w.set(71, Y, 62, S('spruce_fence_gate', facing='north', open=True)); w.set(72, Y, 62, S('spruce_fence_gate', facing='north', open=True)); w.set(65, Y, 62, S('spruce_fence'))
    # bay: two cows at the rack, one being milked
    w.fill(65, Y, 72, 68, Y, 72, 'composter[level=4]'); [d(w, x + .5, Y + .8, 72.5, 'hay_block', (.9, .4, .8), 90 * (x % 2)) for x in range(65, 69)]
    w.animal(65.9, Y, 69.6, 'cow', 2, '{variant:"minecraft:warm",Silent:1b}'); w.animal(67.9, Y, 69.8, 'cow', -4, '{Silent:1b}'); w.animal(67.4, Y, 64.0, 'cow', 110, '{variant:"minecraft:warm",Silent:1b,Age:-2000000000}')
    d(w, 66.95, Y, 68.6, 'spruce_planks', (.42, .4, .42), 12); people.put(w, 66.95, Y + .42, 68.6, 'worker', 52, sit=True, hand=False, pitch=30); put(w, 66.35, Y, 68.95, 'yard_pail', 40)
    w.set(66, Y + 3, 68, S('lantern', hanging=True)) ; put(w, 65.5, Y, 66.6, 'yard_churn', 0); w.sign(68, Y + 1, 67, ['奶牛', '贴过标签', '标签呢', '它吃了'], 'west', wood='spruce', color='white')
    F.shelf(w, 65, Y + 2, 67, 'east', ['bucket', None, 'lead'], 'spruce'); put(w, 68.4, Y, 67.6, 'yard_pail', 80); hang(w, 69.0, Y + 2.3, 70.4, 'yard_collar', 'west', .7); F.wall_lamp(w, 68, Y + 2, 71, 'west', 'lantern'); glow(w, (67, Y + 2, 71), level=7); w.painting(65, Y + 1, 70, 'east', 'macondo:saint_a'); d(w, 65.12, Y + .9, 70.5, 'spruce_planks', (.24, .05, .7)); d(w, 65.14, Y + .95, 70.35, 'candle[lit=true]', .6); d(w, 65.14, Y + .95, 70.7, 'potted_dandelion', .4)
    _dairy_room(w)


def _dairy_room(w):
    """x 70..73, z 67..72: pans of cream, cheeses, bags of curd over the drain."""
    w.fill(70, Y, 69, 70, Y, 72, 'smooth_quartz_slab[type=top]'); w.fill(71, Y, 72, 72, Y, 72, 'smooth_quartz_slab[type=top]'); t = Y + 1.0
    [d(w, 70.5, Y, z, 'calcite', (.7, .5, .3)) for z in (69.3, 71.2)]
    put(w, 70.5, t, 69.7, 'yard_cheese', 90, 1.05); put(w, 70.5, t, 71.1, 'yard_cheese', 80); put(w, 71.4, t, 72.45, 'yard_pail', 20, .8); put(w, 72.5, t, 72.3, 'soup_tureen', 180, .8); d(w, 70.6, t, 72.4, 'white_concrete', (.6, .1, .5), 10); put(w, 70.6, t + .1, 72.4, 'yard_gourd', 60)
    F.shelf_row(w, 70, Y + 2, 70, 'east', 3, 1, 'pale_oak', ('honey_bottle', 'milk_bucket', 'bowl', 'glass_bottle')); F.shelf_row(w, 73, Y + 1, 71, 'west', 2, 2, 'pale_oak', ('milk_bucket', 'bowl', 'decorated_pot'))
    for x, z in ((71.5, 68.5), (72.6, 68.5), (71.5, 70.5), (72.6, 70.5)): put(w, x, Y + 3.98, z, 'yard_cheese_bag', 0, 1.1, True)
    put(w, 72.3, Y, 69.9, 'yard_press', 90, 1.05); put(w, 72.5, Y, 71.2, 'yard_butter', 200); put(w, 70.6, t, 70.4, 'yard_pans', 90, .95); tiled(w, 'east', 70, 69, 72, Y + 1); tiled(w, 'north', 73, 70, 73, Y + 1); F.shelf(w, 73, Y + 1, 69, 'west', ['bowl', 'milk_bucket', None], 'pale_oak'); w.painting(73, Y + 1, 68, 'west', 'macondo:lottery_divine_providence'); put(w, 72.1, Y + 1.0, 72.75, 'yard_jars', 180, .7); put(w, 73.4, Y, 67.5, 'yard_churn', 20); put(w, 73.45, Y, 68.4, 'yard_churn', 60, .85); put(w, 70.5, Y, 67.6, 'yard_churn', 0, 1.1); w.set(73, Y, 72, 'barrel[facing=up]'); put(w, 73.5, Y + 1, 72.5, 'oil_lamp'); F.lamp(w, 73, Y + 1, 72, 10)
    w.emit(72.6, Y + 2.4, 70.5, 'dripping_water', (.05, 0, .05), 0, 1, 30, 12); w.sign(70, Y + 1, 68, ['奶酪', '星期四才能吃', '谁动过', '我知道'], 'east', wood='pale_oak'); w.set(72, Y + 3, 70, S('lantern', hanging=True)); glow(w, (72, Y + 2, 68), (71, Y + 2, 71), level=9); w.animal(71.3, Y, 71.3, 'cat', 200, '{variant:"minecraft:calico",Sitting:1b,Silent:1b}')


# ====================================================================== hens and the thief who was none
def henhouse(w):
    """Wired run x 76..84, z 61..73 with the coop in its south half; a guard hides at the corner."""
    _paint(w, 76, 61, 84, 73, ['coarse_dirt', 'packed_mud', 'rooted_dirt', 'packed_mud', 'brown_mushroom_block', 'packed_mud'], 2.4, 91)
    for x, z in [(x, 61) for x in range(76, 85)] + [(x, 73) for x in range(76, 85)] + [(76, z) for z in range(62, 73)] + [(84, z) for z in range(62, 73)]:
        post = (x in (76, 80, 84) and z in (61, 73)) or (x in (76, 84) and z in (65, 69)); w.set(x, Y, z, 'spruce_planks' if not post else 'stripped_spruce_log'); w.fill(x, Y + 1, z, x, Y + 2, z, 'stripped_spruce_log' if post else 'waxed_weathered_copper_bars')
    w.clear(78, Y, 61, 78, Y + 2, 61); w.door(78, Y, 61, 'south', 'waxed_weathered_copper'); w.set(78, Y + 2, 61, 'waxed_weathered_copper_bars')
    for a, b in (((76, 61), (84, 61)), ((76, 73), (84, 73)), ((76, 61), (76, 73)), ((84, 61), (84, 73))): A.slat(w, (a[0] + .5, Y + 3.05, a[1] + .5), (b[0] + .5, Y + 3.05, b[1] + .5), 'stripped_spruce_log', .14, .1, 1.)
    # coop x 77..83, z 67..72
    A.room(w, 77, 66, 83, 72, Y, 3, 'clapboard', MUD, .3, plinth=1); A.floor(w, 78, 67, 82, 71, G, 'tablas'); ro = A.roof(w, [(76, 65, 84, 73)], Y + 3, 'zinc_rojo', .5, gables='we', ridge=None); [A.roof_gables(w, ro, 'w', x, 66, 72, Y + 3, 'birch_planks') for x in (77, 83)]
    door(w, 80, 66, 'n', 'cal_tierra', 'spruce', open=True, hood=None, h=2 + 1); w.fill(77, Y + 1, 69, 77, Y + 1, 70, S('oak_trapdoor', facing='west', open=True)); w.fill(83, Y + 1, 68, 83, Y + 1, 70, S('oak_trapdoor', facing='east', open=True))
    # inside: nest boxes, ladder roost, lantern, buckshot
    for k, z in enumerate((67, 68, 69, 70)): w.set(82, Y, z, S('spruce_slab', type='top')) ; put(w, 82.5, Y + 1, z + .5, 'yard_nest', 40 * k, 1.05); d(w, 82.5, Y + 1, z + .02, 'spruce_planks', (.95, .62, .05)); d(w, 82.5, Y + .05, z + .5, 'hay_block', (.8, .3, .8), 90 * (k % 2))
    d(w, 82.5, Y + 1.62, 69, 'spruce_planks', (1., .07, 4.05)); w.animal(82.45, Y + .86, 68.5, 'chicken', 90, '{variant:"minecraft:warm",Silent:1b}'); w.animal(82.45, Y + .86, 70.5, 'chicken', 80, '{Silent:1b}')
    for k in range(4): A.slat(w, (78.1, Y + .5 + .5 * k, 71.4 - .5 * k), (80.9, Y + .5 + .5 * k, 71.4 - .5 * k), 'stripped_birch_log', .08, .08, .6)
    for x in (78.2, 80.8): A.slat(w, (x, Y, 71.9), (x, Y + 2.3, 69.6), 'stripped_spruce_log', .1, .1, .6)
    for x, k in ((79.0, 1), (80.1, 2), (79.6, 3)): w.animal(x, Y + .55 + .5 * k, 71.45 - .5 * k, 'chicken', (0, 180, 20)[k - 1], '{variant:"minecraft:%s",Silent:1b}' % ('temperate', 'warm', 'cold')[k - 1])
    w.set(79, Y + 2, 67, S('lantern', hanging=True)); w.set(79, Y + 3, 67, 'spruce_planks'); w.sign(78, Y + 1, 67, ['少鸡：六只', '嫌疑：夜里', '那个影子'], 'east', wood='spruce', color='white'); F.sack(w, 78.45, Y, 67.5, 'maize', .8, 10); [d(w, 78.6 + .5 * k, Y + .003, 68.6 + .3 * (k % 3), 'hay_block', (.6, .03, .5), 35 * k) for k in range(6)]
    put(w, 78.5, Y, 68.7, 'yard_basket_eggs', 30); [item(w, 78.7 + .6 * k, Y + .02, 69.4 + .4 * (k % 3), 'feather', .28, 70 * k, True) for k in range(6)]; d(w, 80.9, Y + 1.4, 71.96, 'light_gray_concrete', (.5, .5, .03)); [d(w, 80.75 + .08 * k, Y + 1.45 + .07 * (k * 3 % 5), 71.93, 'black_concrete', (.03, .03, .02)) for k in range(5)]      # buckshot in the back wall
    # run: trough, dust bath, water, cock on a post
    put(w, 81.4, Y, 63.2, 'yard_feed', 10); w.set(83, Y, 62, 'water_cauldron[level=2]'); w.set(77, Y, 63, 'stripped_oak_log'); put(w, 77.5, Y + 1, 63.5, 'rooster_fighting', 250)
    for x, z, yaw, v in ((80.4, 62.6, 200, 'warm'), (81.9, 64.1, 160, 'temperate'), (78.6, 64.3, 40, 'warm'), (82.8, 64.8, 100, 'cold')): w.animal(x, Y, z, 'chicken', yaw, '{variant:"minecraft:%s",Silent:1b}' % v)
    w.sign(79, Y + 1, 60, ['偷鸡贼注意', '有哨兵', '不问姓名'], 'north', wood='spruce', color='white'); put(w, 80.5, Y + 1.7, 60.86, 'butterfly_rest', 0, .8); d(w, 80.2, Y, 60.3, 'gold_block', (.05, .04, .1), 30); d(w, 80.6, Y, 60.45, 'gold_block', (.05, .04, .1), 100)
    people.put(w, 75.3, Y, 60.0, 'soldier', 62, pose='crouching', pitch=-14)                                                              # looks over to the bathroom roof


# ====================================================================== carpenter
def carpenter(w):
    """x 86..98, z 62..73: workshop with porch; behind the partition the finished ones, each with its story."""
    A.floor(w, 86, 62, 98, 73, G, 'tierra'); A.room(w, 86, 64, 98, 73, Y, 4, 'clapboard', 'turquesa', .34, plinth=1, frieze='acacia'); w.fill(93, Y, 65, 93, Y + 3, 72, 'spruce_planks'); w.fill(93, Y, 65, 93, Y + 3, 65, 'stripped_spruce_log')
    A.floor(w, 87, 65, 92, 72, G, 'tablas'); A.floor(w, 94, 65, 97, 72, G, 'tablas_z'); ro = A.roof(w, [(85, 61, 99, 74)], Y + 4, 'zinc', .5, gables='we', ridge=None, eave='spruce'); [A.roof_gables(w, ro, 'w', x, 64, 73, Y + 4, 'acacia_log') for x in (86, 98)]
    for x in (86, 90, 94, 98): w.set(x, Y, 62, 'cobblestone_wall'); w.fill(x, Y + 1, 62, x, Y + 2, 62, 'spruce_fence')
    w.fill(86, Y + 3, 62, 98, Y + 3, 62, S('stripped_spruce_log', axis='x'))
    door(w, 90, 64, 'n', 'turquesa', 'mangrove', n=2, open=True); w.door(93, Y, 70, 'east', 'spruce', open=True); w.set(93, Y + 2, 70, S('acacia_trapdoor', facing='west', open=True)); A.window_shutters(A.face(w, 96, Y + 1, 64, 'n'), 2, 2, 'turquesa', hood=False)
    A.window_shutters(A.face(w, 86, Y + 1, 69, 'w'), 2, 2, 'turquesa', hood=False, sill=None); w.fill(98, Y + 2, 67, 98, Y + 2, 70, S('acacia_trapdoor', facing='east', open=True))
    beams(w, 87, 65, 92, 72, Y + 4, 'x', 3, 'stripped_oak_log', off=1); beams(w, 94, 65, 97, 72, Y + 4, 'x', 3, 'stripped_oak_log', off=1)
    _carpenter_shop(w); _coffin_room(w)
    # porch: sawhorses with a plank half sawn, timber, letters for the dead
    for x in (87.4, 89.0): [A.slat(w, (x + q * .28, Y, 63.5), (x, Y + .8, 63.5), 'stripped_spruce_log', .07, .07, .7) for q in (-1, 1)]
    d(w, 88.2, Y + .8, 63.4, 'birch_planks', (2.6, .07, .34), 3); d(w, 88.1, Y + .87, 63.5, 'birch_planks', (2.2, .07, .3), -4); [d(w, 87.4 + .5 * k, Y + .003, 63.2 + .3 * (k % 2), 'birch_planks', (.3, .02, .2), 40 * k) for k in range(6)]
    for k, (y, n) in enumerate(((0, 4), (1, 3), (2, 2))): [d(w, 95.6 + (q - n / 2 + .5) * .42, Y + y * .4, 63.3, ('spruce_log[axis=z]', 'dark_oak_log[axis=z]', 'mangrove_log[axis=z]')[(q + k) % 3], (.4, .4, 1.5)) for q in range(n)]
    w.sign(92, Y + 1, 63, ['木匠', '床、门、棺材', '按身量 不退换'], 'north', wood='mangrove', color='white'); w.set(92, Y + 3, 63, 'spruce_fence'); w.set(92, Y + 2, 63, S('lantern', hanging=True))
    w.set(93, Y, 63, 'barrel[facing=up]'); put(w, 93.5, Y + 1, 63.45, 'yard_letters', 180); w.click(93.5, Y + 1, 63.5, 'mac_yard_letters', .9, .8); w.sign(94, Y + 1, 63, ['捎给死人的信', '投这里', '傍晚发车'], 'north', wood='mangrove', color='white')


def _carpenter_shop(w):
    F.workbench(w, 87, Y, 68, 'east', 3); w.set(87, Y, 72, S('barrel', facing='up')); put(w, 87.5, Y + 1, 72.5, 'oil_lamp'); F.lamp(w, 87, Y + 1, 72, 11)
    # the coffin in work on trestles in the middle, carpenter planing
    for x in (89.4, 91.0): d(w, x, Y, 68.5, 'stripped_spruce_log', (.12, .62, .8)); d(w, x, Y + .55, 68.5, 'spruce_planks', (.2, .1, 1.1))
    put(w, 90.2, Y + .65, 68.5, 'yard_coffin_open', 0, .9); people.put(w, 90.3, Y, 69.6, 'townsman_b', 180, hand='{id:"minecraft:brush",count:1}', pitch=28)
    r = w.rng; [d(w, float(r.uniform(88.4, 92.4)), Y + .004 + .002 * (k % 4), float(r.uniform(67, 71)), ('birch_planks', 'oak_planks')[k % 2], (.2, .025, .12), float(r.uniform(0, 180))) for k in range(16)]
    # Amaranta's measure on the door post of the partition, the shroud chest under it
    put(w, 92.45, Y, 66.4, 'yard_shroud_chest', 90, 1.0); w.sign(92, Y + 1, 66, ['阿玛兰妲', '站着量的', '当天就要'], 'west', wood='mangrove', color='white'); d(w, 92.97, Y, 67.5, 'birch_planks', (.05, 1.9, .16)); [d(w, 92.93, Y + .2 * q, 67.5, 'polished_blackstone', (.03, .015, .12 if q % 5 else .16)) for q in range(1, 9)]; d(w, 92.92, Y + 1.72, 67.5, 'red_concrete', (.04, .03, .2))
    F.shelf_row(w, 90, Y + 2, 72, 'north', 3, 1, 'spruce', ('honey_bottle', 'brush', 'iron_nugget', 'bowl', 'glass_bottle')); F.table(w, 90, Y, 72, 'north', 3, 1, 'oak'); t = Y + 1.05
    d(w, 89.6, t, 72.4, 'white_terracotta', (.7, .012, .5), 6); d(w, 89.6, t + .012, 72.4, 'blue_terracotta', (.5, .004, .02), 6); d(w, 89.6, t + .012, 72.5, 'blue_terracotta', (.5, .004, .02), 6); d(w, 90.7, t, 72.5, 'stripped_mangrove_log', (.3, .2, .3), 20); put(w, 91.3, t, 72.5, 'coffee_cup', 200); d(w, 90.2, t, 72.3, 'iron_block', (.3, .04, .05), 30); item(w, 90.9, t + .21, 72.5, 'iron_axe', .5, 40, True)
    w.fill(87, Y, 65, 87, Y + 2, 65, S('stripped_oak_log', axis='y')); w.fill(88, Y, 65, 88, Y + 1, 65, S('stripped_birch_log', axis='y')); [A.slat(w, (87.2 + .28 * k, Y, 66.5), (87.1 + .28 * k, Y + 2.7 - .2 * k, 66.05), ('birch_planks', 'oak_planks', 'mangrove_planks')[k % 3], .24, .05, .6) for k in range(4)]
    w.set(89, Y + 3, 66, S('lantern', hanging=True))
    put(w, 87.6, Y, 70.9, 'yard_lathe', 270); hang(w, 93.0, Y + 2.35, 68.3, 'yard_saws', 'west', 1.05); hang(w, 93.0, Y + 2.2, 71.9, 'yard_wreath', 'west', .7); put(w, 91.2, Y, 71.3, 'yard_toys', 220); put(w, 88.7, Y, 65.7 + .8, 'yard_bucket', 30, .8)
    for a, b in (((65.6, 1.5), (66.8, 1.5)), ((65.6, 1.5), (65.75, 2.4)), ((66.8, 1.5), (66.65, 2.4)), ((65.75, 2.4), (66.65, 2.4))): A.slat(w, (92.98, Y + a[1], a[0] + 3.2), (92.98, Y + b[1], b[0] + 3.2), 'white_concrete', .02, .02, .5)       # a coffin sketched in chalk
    w.text(92.97, Y + 1.72, 69.4, '宽点\n他睡相差', .5, 90, color='#efe6d2', extra='{view_range:.3f}'); F.shelf(w, 92, Y + 2, 72, 'west', ['honey_bottle', F.bottle(0x5A2A10), F.bottle(0xC09040)], 'spruce')
    pa.put(w, 88.6, Y + 2.3, 73.0, 'wall_clock', 180, on='wall'); w.barrel(87, Y, 72, 'up', ['{Slot:0b,id:"minecraft:iron_nugget",count:40}', '{Slot:1b,id:"minecraft:stick",count:9}', '{Slot:9b,id:"minecraft:white_wool",count:2}', '{Slot:13b,id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"尺寸单：全家"}}'])
    F.chair(w, 91, Y, 67, 'west', 'stool'); put(w, 91.5, Y + .5, 67.5, 'coffee_pot', 40, .9); d(w, 88.9, Y, 70.3, 'birch_planks', (.9, .1, .7), 20); d(w, 88.95, Y + .1, 70.3, 'birch_planks', (.55, .1, .45), 50); d(w, 88.9, Y + .2, 70.32, 'birch_planks', (.26, .08, .2), 10)
    d(w, 91.7, Y, 69.6, 'polished_blackstone', (.4, .1, .4), 45); d(w, 91.7, Y + .1, 69.6, 'magma_block', (.3, .05, .3), 45, light=12); F.pot(w, 91.7, Y + .15, 69.6, .32)                                                      # glue on its embers
    glow(w, (91, Y + 2, 71), (88, Y + 2, 67), level=8); band(w, 87, 65, 92, 72, Y + 2.9, 'stripped_mangrove_wood', .1)


def _coffin_room(w):
    """x 94..97, z 65..72: a small one for Ursula, a giant's, and two whose lids have been changed."""
    for y, n, txt in ((0, 'yard_coffin', None), (1, 'yard_coffin_dark', None)): d(w, 97.35, Y + .1 + y * 1.0, 68.5, 'spruce_planks', (.9, .08, 7.2)); put(w, 97.3, Y + .18 + y, 66.8, n, 90, .82); put(w, 97.3, Y + .18 + y, 70.2, n, 90, .82)
    for z in (65.1, 68.5, 71.9): d(w, 96.95, Y, z, 'stripped_spruce_log', (.1, 2.2, .1))
    w.sign(97, Y + 2, 67, ['双胞胎', '盖子换过', '名字没换'], 'west', wood='dark_oak', color='white'); w.sign(97, Y + 2, 70, ['男，军人', '不要军旗', '不要讲话'], 'west', wood='dark_oak', color='white')
    d(w, 94.5, Y, 72.4, 'spruce_planks', (.9, .7, .8)); put(w, 94.5, Y + .7, 72.4, 'yard_coffin', 0, .36); w.sign(95, Y + 1, 72, ['乌尔苏拉', '比摇篮大', '不了多少'], 'north', wood='dark_oak', color='white'); put(w, 95.6, Y, 72.4, 'candlestick', 0, 1.3)
    s = pb.BUILT['yard_coffin_dark']; w.prop(94.75, Y + s.rise * 1.15, 67.3, 'yard_coffin_dark', (.86, 1.15, 1.05), 90, extra='{view_range:.6f}'); w.sign(94, Y + 1, 67, ['两米三乘', '一米一', '铁板加固', '得先拆门框'], 'east', wood='dark_oak', color='white')
    for zz, kk in ((66.0, 1.), (68.6, .85), (71.7, .95)): hang(w, 94.0, Y + 1.95, zz, 'yard_wreath', 'east', kk)
    w.sign(94, Y + 1, 71, ['费尔南达订的', '花圈三只', '先存着'], 'east', wood='dark_oak', color='white'); put(w, 96.9, Y, 72.4, 'yard_jars', 200); [A.slat(w, (94.12 + .02 * k, Y, 68.4 + .5 * k), (94.06, Y + 1.8, 68.5 + .5 * k), ('stripped_mangrove_wood', 'birch_planks')[k], .42, .05, .6) for k in (0, 1)]
    w.set(95, Y + 3, 69, S('lantern', hanging=True)); w.set(95, Y + 4, 69, S('stripped_oak_log', axis='x')); w.set(94, Y, 65, 'potted_lily_of_the_valley'); F.crucifix(w, 95, Y + 1, 65, 'south', .8); glow(w, (95, Y + 2, 67), (96, Y + 2, 71), level=7); put(w, 95.7, Y, 65.6, 'yard_bucket', 0, .8)
    d(w, 95.7, Y + .52, 65.6, 'dark_oak_planks', (.34, .03, .34)); item(w, 95.7, Y + .56, 65.6, 'brush', .5, 30, True)


def lanes(w):
    """The backs of the houses, where things are put that nobody wants to see from the porch."""
    for x, z, a, k in ((36.6, 60.55, 0, 1.), (37.5, 60.35, 14, .9)): w.prop(x, Y + .62 * k, z, 'yard_wheel', .68 * k, a, 9, extra='{view_range:.8f}')
    A.slat(w, (30.2, Y + 2.35, 60.78), (34.4, Y + 2.35, 60.78), 'stripped_spruce_log', .1, .1, .8); A.slat(w, (30.2, Y + 1.95, 60.78), (34.4, Y + 1.95, 60.78), 'stripped_spruce_log', .1, .1, .8)                  # a ladder on its hooks
    for k in range(9): d(w, 30.5 + .45 * k, Y + 1.95, 60.78, 'spruce_planks', (.06, .42, .06), vr=.5)
    flora.wall_vines(w, flora.wall_cells(w, 29, Y + 1, 60, 34, Y + 4, 60, 'north'), .35, 2, rng=np.random.default_rng(41)); w.barrel(39, Y, 60, 'up'); d(w, 39.5, Y + 1, 60.5, 'light_blue_stained_glass', (.7, .02, .7)); put(w, 40.4, Y, 60.45, 'yard_bucket', 20)
    A.bench(w.frame(47, G, 60, 2), 2, 'tronco')
    # firewood for both ovens against the flour store, a trellis of passion flower
    r = np.random.default_rng(8)
    for q, n in enumerate((7, 6, 6, 4)):
        for k in range(n): d(w, 94.0 + .42 * k + .2 * (q % 2), Y + .36 * q, 58.42, ('spruce_log[axis=z]', 'oak_log[axis=z]', 'mangrove_log[axis=z]', 'spruce_log[axis=z]')[(k * 3 + q) % 4], (.38, .36, .8 + .1 * r.random()), float(r.uniform(-4, 4)), vr=.9)
    for x in (93.75, 97.0): d(w, x, Y, 58.4, 'stripped_spruce_log', (.12, 1.7, .12), vr=.8)
    flora.bougainvillea(w, flora.wall_cells(w, 90, Y + 1, 58, 92, Y + 2, 58, 'south'), .8, 'white', rng=np.random.default_rng(42)); A.slat(w, (93.2, Y, 59.4), (93.0, Y + 3.2, 58.15), 'stripped_birch_log', .07, .07, .8); A.slat(w, (92.7, Y, 59.4), (92.5, Y + 3.2, 58.15), 'stripped_birch_log', .07, .07, .8)
    for k in range(7): t = (k + 1) / 8; A.slat(w, (92.7 - .2 * t, Y + 3.2 * t, 59.4 - 1.25 * t), (93.2 - .2 * t, Y + 3.2 * t, 59.4 - 1.25 * t), 'stripped_birch_log', .05, .05, .6)
    # chopping block between bakery and henhouse
    d(w, 90.6, Y, 59.6, 'oak_log', (.7, .5, .7), 12, vr=.9); item(w, 90.6, Y + .78, 59.6, 'iron_axe', .7, 30); [d(w, 90.0 + .5 * k, Y, 60.2 + .2 * (k % 2), 'stripped_oak_log[axis=x]', (.5, .12, .16), 40 * k, vr=.6) for k in range(4)]


# ====================================================================== the privy
def privy(w):
    """x 74..76, z 55..57, door to the west: one seat for sixty-eight schoolgirls and four nuns."""
    w.fill(74, G, 55, 76, G, 57, 'spruce_planks'); w.fill(74, Y, 55, 76, Y + 2, 57, 'warped_planks'); w.fill(74, Y, 55, 76, Y, 57, 'pale_oak_planks'); w.clear(75, Y, 56, 75, Y + 2, 56); A.roof(w, [(73, 54, 77, 58)], Y + 3, 'zinc_rojo', .5, lean='e', ridge=None); w.door(74, Y, 56, 'east', 'pale_oak', open=False); w.set(74, Y + 2, 56, 'pale_oak_trapdoor[facing=west,open=true]')
    w.fill(76, Y + 3, 55, 76, Y + 3, 57, 'pale_oak_planks'); [w.set(75, Y + 3, z, 'pale_oak_planks') for z in (55, 57) if w.is_air(75, Y + 3, z)]
    d(w, 75.72, Y, 56.5, 'spruce_planks', (.55, .5, .98)); d(w, 75.68, Y + .5, 56.5, 'polished_blackstone', (.3, .01, .34)); d(w, 75.5, Y + 1.1, 56.93, 'white_wool', (.2, .14, .14)); put(w, 75.3, Y, 56.2, 'chamberpot'); w.set(75, Y + 2, 56, 'light[level=9]'); d(w, 75.5, Y + 2.2, 56.1, 'candle[lit=true]', .7)
    w.painting(75, Y + 1, 55 + 1, 'south', 'macondo:wanted_liberals'); [d(w, 75.86, Y + 1.0 + .012 * k, 56.3, 'white_terracotta', (.2, .01, .24), 8 * k) for k in range(5)]; d(w, 75.93, Y + .9, 56.3, 'spruce_planks', (.12, .1, .3))
    w.sign(73, Y + 1, 57, ['排队', '修女优先', '第 68 号', '请自备夜壶'], 'west', wood='pale_oak'); [put(w, x, Y, z, 'chamberpot', y) for x, z, y in ((73.4, 57.6, 20), (73.3, 58.4, 60), (73.5, 59.2, 140), (73.2, 60.0, 200))]; put(w, 74.6, Y, 58.6, 'chamberpot_stack', 200)


# ====================================================================== flower garden and the ascension
def thresholds(w):
    """No grass grows under a door."""
    for x in range(27, 100):
        for z in range(26, 74):
            if w.name(x, Y, z).endswith('_door') and w.name(x, G, z) in ('grass_block', 'coarse_dirt', 'rooted_dirt', 'packed_mud', 'podzol', 'stripped_jungle_wood'): w.set(x, G, z, 'mud_bricks')


def yaw_to(x, z, tx, tz): return math.degrees(math.atan2(x - tx, tz - z))


def garden(w):
    """x 35..59, z 26..43: a round lawn with a brick walk, beds in the four corners, dahlias along the ants' path, the well court."""
    cx, cz = 41, 35; q = lambda x, y, z: np.hypot(x - cx, z - cz)
    w.shape(cx - 7, G, cz - 7, cx + 7, G, cz + 7, lambda x, y, z: q(x, y, z) < 6.4, {'bricks': 3, 'mud_bricks': 2, 'polished_granite': 1}); w.shape(cx - 7, G, cz - 7, cx + 7, G, cz + 7, lambda x, y, z: q(x, y, z) < 4.6, {'grass_block': 5, 'moss_block': 1})
    for x0, z0, x1, z1 in ((40, 26, 42, 28), (40, 42, 42, 43), (35, 34, 35, 36), (46, 34, 47, 36)): w.mix(x0, G, z0, x1, G, z1, {'bricks': 3, 'mud_bricks': 2, 'polished_granite': 1})
    edge = lambda x0, z0, x1, z1: [w.set(x, Y, z, 'mud_brick_slab') for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if (x in (x0, x1) or z in (z0, z1)) and q(x, 0, z) >= 6.4 and w.is_air(x, Y, z)]
    for (x0, z0, x1, z1), kind in zip(((35, 26, 39, 31), (43, 26, 45, 31), (35, 39, 39, 43), (43, 39, 45, 43)), ('rose', 'oregano', 'jasmine', 'rose')):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if q(x, 0, z) < 6.4: continue
                w.set(x, G, z, ('rooted_dirt', 'grass_block', 'podzol')[(x + z) % 3])
                rim = x in (x0, x1) or z in (z0, z1)
                if rim: w.set(x, Y, z, 'mud_brick_slab')
                elif w.is_air(x, Y, z): flora.shrub(w, x, G, z, kind, 0)
    flora.flower_bed(w, 48, 28, 50, 41, G, 'dahlia', fill=.95); flora.flower_bed(w, 45, 32, 45, 33, G, 'begonia'); flora.flower_bed(w, 45, 37, 45, 38, G, 'begonia')
    for z in range(27, 43): w.set(51, Y, z, 'mud_brick_slab') if z not in (32, 33) else None
    for z in (27, 42):
        for x in (48, 49, 50): w.set(x, Y, z, 'mud_brick_slab')
    for x0, k in ((58, 'begonia'), (65, 'begonia')): flora.flower_bed(w, x0, 28, x0 + 1, 38, G, k, fill=.95)                     # both sides of the founder's walk
    for x in (57, 67):
        w.fill(x, Y, 27, x, Y + 1, 39, 'air')
        for z in range(27, 40): w.set(x, Y, z, 'mud_brick_slab')
    for x in (58, 59, 65, 66): w.set(x, Y, 27, 'mud_brick_slab'); w.set(x, Y, 39, 'mud_brick_slab')
    # pots along the strip, bench under the roses, arbour at the south entrance of the round
    for x, pl in ((27, 'fern'), (30, 'flowering_azalea_bush'), (36, 'azalea_bush'), (50, 'fern'), (56, 'flowering_azalea_bush'), (68, 'fern'), (75, 'red_tulip'), (83, 'azalea_bush'), (90, 'fern')): w.set(x, Y, 26, 'mud_bricks'); w.set(x, Y + 1, 26, 'potted_' + pl)
    for x in (39, 43): w.fill(x, Y, 43, x, Y + 2, 43, 'spruce_fence')
    w.fill(39, Y + 3, 43, 43, Y + 3, 43, S('stripped_spruce_log', axis='x')); flora.bougainvillea(w, [(x, y, z) for x in range(38, 45) for y in range(Y + 1, Y + 6) for z in (42, 43, 44) if (y > Y + 2 or x in (38, 39, 43, 44)) and w.is_air(x, y, z)], .62, 'pink', rng=np.random.default_rng(4))
    F.dovecote(w, 53, Y, 38)
    # washing lines between laundry and aviary
    for x in (28, 31, 34): w.fill(x, Y, 43, x, Y + 1, 43, 'spruce_fence')
    for x in (30.0, 33.0): w.prop(x, Y + pb.INFO['sheets_line'][1], 43.5, 'sheets_line', 1, 0 if x < 31 else 180, extra='{view_range:.9f}')


def ants(w):
    """The red ants that will take the last child: along the stone path from the house to a hole between the roots."""
    k = .75
    for z in np.arange(27.0, 42.6, k): w.prop(46.9 + .1 * math.sin(z), Y + .004, float(z), 'ants_trail', k, 0, extra='{view_range:.5f}')
    for i, x in enumerate(np.arange(47.4, 53.6, k)): w.prop(float(x), Y + .005, 42.9 + .05 * (i % 2), 'ants_trail', k, 270, extra='{view_range:.5f}')
    put(w, 54.1, Y, 42.9, 'ants_cluster', 40); put(w, 52.4, Y + .05, 42.95, 'yard_bonnet', 150); put(w, 52.4, Y, 42.95, 'ants_cluster', 10, .5); [d(w, x, Y + .03, z, m, (.09, .05, .07), 40 * k) for k, (x, z, m) in enumerate(((46.95, 38.2, 'yellow_terracotta'), (46.9, 34.6, 'white_wool'), (46.85, 31.1, 'yellow_terracotta'), (49.4, 42.93, 'gold_block'), (50.7, 42.95, 'white_wool')))]; put(w, 46.9, Y, 26.7, 'ants_cluster', 0, .8); w.sound_spot(47, Y, 36, 'event.ants', 240, 8, .8)
    w.sign(48, Y, 43, ['红蚂蚁', '很守规矩', '先搬面包屑', '再搬别的'], rot=8, wood='spruce', color='white')


def ascension(w):
    """Remedios the Beauty goes up with Fernanda's sheets, about four in the afternoon of a March day that here is morning."""
    x, z = RISE; tag = '{Tags:["mac_rise"%s],teleport_duration:2,view_range:3.0f}'
    pb.put(w, x, 71.2, z, 'sheets_ascending', 180, 1.25, extra=tag % ',"mac_rise_root"'); pb.put(w, x + .5, 74.4, z + .7, 'sheets_ascending', 60, .8, extra=tag % ''); pb.put(w, x - 1.0, 70.4, z + .9, 'sheets_ascending', 300, .62, extra=tag % '')
    people.put(w, x, 72.0, z, 'remedios_beauty', 172, hand=False, pitch=-12, extra='{Tags:["mac_rise"]}')
    F_, Am, Ur = (x - 2.7, z + 1.5), (x + 2.6, z + 1.9), (x + 3.0, z - 1.9)
    people.put(w, F_[0], Y, F_[1], 'fernanda', yaw_to(*F_, x, z), pitch=-48); people.put(w, Am[0], Y, Am[1], 'amaranta', yaw_to(*Am, x, z), pitch=-52); people.put(w, Ur[0], Y, Ur[1], 'ursula_blind', yaw_to(*Ur, x, z), pitch=-40)
    A.cloth(w, (x + 2.15, Y + 1.05, z + 1.45), (x + .9, Y + 2.7, z + .7), .9, ['white_wool'], -.12, 4, .03); A.cloth(w, (x - 2.2, Y + .85, z + 1.2), (x - 1.0, Y + .06, z + .7), 1.1, ['white_wool'], .1, 4, .03)
    d(w, x - .1, Y + .01, z + .5, 'white_wool', (1.9, .03, 1.5), 14, vr=1.); d(w, x + .3, Y + .04, z + .9, 'white_wool', (.9, .03, .8), -30, vr=1.); put(w, x - 3.4, Y, z + .2, 'yard_linen', 60)
    w.emit(x, 74, z, 'cherry_leaves', (1.6, 2.5, 1.6), 0, 1, 7, 64); w.emit(x, 73, z, 'end_rod', (1.1, 1.8, 1.1), .004, 1, 9, 48); w.sound_spot(x, 73, z, 'event.sheet_flap', 170, 22, 1.)
    w.mark('ascension', x + .1, Y, 26.4, yaw=0, pitch=-12, title='升天的床单', line='三条床单去了天上，家里只有一个人在数床单。')


def well(w):
    cx, cz = 54, 32; w.shape(cx - 4, G, cz - 4, cx + 4, G, cz + 4, lambda x, y, z: np.hypot(x - cx, (z - cz) * 1.1) < 3.6, {'cobblestone': 4, 'mossy_cobblestone': 2, 'andesite': 2, 'stone_bricks': 1}); A.well(w.frame(cx, G, cz), 'stone')
    w.set(cx + 1, Y + 3, cz, S('stripped_spruce_log', axis='x')); put(w, cx + 1.9, Y, cz + 1.7, 'yard_bucket', 20); put(w, cx - .7, Y + 1.0, cz + 1.4, 'yard_bucket', 60, .9); put(w, cx + .9, Y + 1.02, cz + 1.4, 'yard_gourd', 10); w.set(cx - 2, Y, cz + 2, S('decorated_pot', facing='south')); w.set(cx + 3, Y, cz, S('decorated_pot', facing='west'))
    w.sign(cx - 2, Y + 1, cz + 1, ['井', '里面是水', '水：能喝', '喝：张嘴'], 'south', wood='spruce', color='white'); A.puddle(w, cx + 2, cz + 3, 1.2, G); flora.elephant_ear(w, cx - 1, G, cz + 5, .9); flora.elephant_ear(w, cx + 2, G, cz + 6, .7)


def hollow(w):
    """Behind the hedge east of the founder's walk: the damp corner where Rebeca eats earth when nobody looks."""
    w.mix(68, G, 27, 72, G, 31, {'rooted_dirt': 3, 'mud': 1, 'coarse_dirt': 2, 'podzol': 1})
    for x, z in ((70, 28), (70, 29), (71, 28), (71, 29), (69, 29)): w.set(x, G, z, 'air'); w.set(x, G - 1, z, ('rooted_dirt', 'mud', 'coarse_dirt')[(x + z) % 3]); w.set(x, G - 2, z, 'dirt')
    flora.hedge(w, 68, 26, 73, 26, G, 2, 'hibiscus'); flora.shrub(w, 73, G, 29, 'fern', 1); flora.shrub(w, 68, G, 31, 'begonia', 1); flora.shrub(w, 72, G, 31, 'begonia', 0)
    people.put(w, 70.6, G, 29.1, 'rebeca', 40, pose='crouching', hand='{id:"minecraft:brown_dye",count:1}', pitch=20); put(w, 69.45, G, 29.5, 'yard_earth_plate', 30)
    d(w, 71.6, G + .02, 28.4, 'rooted_dirt', (.5, .16, .4), 30); d(w, 72.4, Y, 28.2, 'calcite', (.24, .12, .2), 20); w.sign(69, Y, 27, ['此处泥土', '有人尝过', '说比墙好吃'], rot=0, wood='spruce', color='white')


# ====================================================================== the treasure hunt
def trenches(w):
    """x 70..88, z 27..42: arcs dug round one bed, through cassava and yam; two men below, a compass above, no gold."""
    x, z = np.meshgrid(np.arange(70, 89), np.arange(27, 43)); r = np.hypot(x - 79, z - 12.); a1 = abs(r - 19.3) < 1.05; a2 = abs(r - 26.4) < 1.05; join_ = (x >= 79) & (x <= 80) & (r > 19) & (r < 26.5); cut = a1 | a2 | join_
    # vegetables first, the trenches go through them
    for (x0, z0, x1, z1), crop, along in (((71, 33, 77, 36), 'cassava', 'x'), ((82, 33, 88, 36), 'yam', 'x'), ((84, 40, 88, 41), 'aubergine', 'x')): _soil_bed(w, x0, z0, x1, z1); flora.vegetables(w, x0, z0, x1, z1, crop, along)
    deep = {}
    for i, j in zip(*np.nonzero(cut)):
        X, Z = int(x[i, j]), int(z[i, j]); dp = 2
        if join_[i, j] and not (a1[i, j] or a2[i, j]): dp = 3
        if X in (70, 88): dp = 1
        deep[X, Z] = dp
    for (X, Z), dp in deep.items():                                                                        # lay bare earth round the cut, then open it
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1): w.mix(X + dx, G - dp - 1, Z + dz, X + dx, G - 1, Z + dz, {'dirt': 3, 'rooted_dirt': 3, 'coarse_dirt': 2, 'packed_mud': 2, 'clay': .5})
    for (X, Z), dp in deep.items():
        w.fill(X, G - dp + 1, Z, X, Y + 2, Z, 'air'); w.set(X, G - dp, Z, ('coarse_dirt', 'packed_mud', 'rooted_dirt', 'mud')[(X * 3 + Z) % 4])
    for (X, Z), dp in deep.items():                                                                        # one step between depths
        if dp == 3 and any(deep.get((X + dx, Z + dz)) == 2 for dx, dz in ((0, 1), (0, -1))): w.set(X, G - 2, Z, 'packed_mud')
    # what came out lies along the edges in heaps
    for k, (hx, hz, R_, H_) in enumerate(((82.9, 28.2, 1.5, 1.3), (86.4, 27.9, 1.1, .8), (82.2, 41.0, 1.4, 1.1), (76.6, 41.2, 1.1, .7))): _heap(w, hx, hz, R_, H_, k)
    for X in (74, 85):                                                                                       # planks to cross
        for Z in range(28, 43):
            if (X, Z) in deep: w.set(X, G, Z, S('spruce_slab', type='top'))
    for X, Z in ((79, 31), (80, 37)): w.set(X, G - 1, Z, S('lantern')) if w.is_air(X, G - 1, Z) else None
    w.fill(81, G - 1, 31, 81, G, 31, S('ladder', facing='south'))                                            # whoever falls in gets out again
    _cords(w, deep); _tripod(w)
    # table of calculations
    w.clear(72, Y, 27, 76, Y + 3, 28); [w.set(q, G, zz, 'packed_mud') for q in range(72, 78) for zz in (26, 27, 28)]; F.table(w, 75, Y, 27, 'south', 3, 1, 'spruce', 'trestle'); t = Y + 1.05
    put(w, 74.6, t, 27.45, 'compass_box', 10, 1.2); put(w, 75.6, t, 27.6, 'parchments', -8, 1.1); put(w, 76.3, t, 27.3, 'sextant', 30); put(w, 74.2, t, 27.75, 'coffee_cup', 80); put(w, 77.8, Y, 27.6, 'telescope', 200)
    w.set(73, Y, 27, 'spruce_fence'); w.set(73, Y + 1, 27, 'spruce_fence'); w.set(73, Y + 2, 27, S('lantern')); w.sign(76, Y, 28, ['圆心：一张床', '半径 122 米', '床上的人', '说不知道'], rot=0, wood='spruce', color='white')
    # people and finds
    people.put(w, 77.3, G - 1, 31.3, 'aureliano_segundo', 80, hand='{id:"minecraft:iron_shovel",count:1}', pitch=30); people.put(w, 83.6, G - 1, 31.0, 'worker', -100, hand='{id:"minecraft:iron_pickaxe",count:1}', pitch=26); people.put(w, 76.4, G - 1, 38.2, 'worker', 80, hand='{id:"minecraft:iron_shovel",count:1}', pitch=24)
    for X, Z, txt in ((72, 32, ['挖过了', '没有']), (86, 32, ['也挖过了', '也没有']), (83, 39, ['第二遍', '再深一米', '还是没有']), (77, 39, ['发现：', '一只鞋', '还给骡子了'])):
        for zz in (Z, Z + 1, Z - 1):
            if (X, zz) not in deep and w.name(X, zz and Y, zz) in ('air', 'mud_brick_slab', 'azalea', 'large_fern', 'potatoes', 'beetroots', 'allium', 'mud_brick_stairs'):
                w.set(X, G, zz, 'coarse_dirt'); w.set(X, Y + 1, zz, 'air'); w.sign(X, Y, zz, txt, rot=0, wood='spruce', color='white'); break
    put(w, 73.4, G - 1, 30.2, 'chamberpot', 30); d(w, 82.4, G - 1, 38.4, 'skeleton_skull[rotation=6]', .8, 30); put(w, 86.4, G - 1, 37.4, 'yard_bucket', 20); w.item_display(82.5, Y + 1.32, 41.0, 'iron_shovel', 1.1, 30, 0, extra='{view_range:.8f}'); d(w, 78.9, Y, 40.8, 'spruce_planks', (2.6, .06, .5), 12, vr=.8); put(w, 72.4, Y, 40.6, 'yard_barrow', 250)


def _heap(w, x, z, R, H, seed):
    """Bank of thrown-up earth: clods as big as a shovel barrow lets them be, sunk into one another, highest in the middle."""
    r = np.random.default_rng(100 + seed); n = int(5 + 7 * R * R)
    for q in range(n):
        u = R * math.sqrt((q + .3) / n) * .92; b = 2.4 * q + seed; k = float(r.uniform(.62, 1.0)) * min(1, .55 + .4 * R); top = H * (1 - (u / R) ** 2) + r.uniform(.06, .2)
        w.block_display(x + u * math.cos(b), Y + top - k, z + u * math.sin(b), ('coarse_dirt', 'rooted_dirt', 'dirt', 'coarse_dirt')[q % 4], k, float(r.uniform(0, 90)), float(r.uniform(-13, 13)), extra='{view_range:1.4f,brightness:{sky:13,block:0}}')
    for q in range(5): b = r.uniform(0, 6.28); d(w, x + 1.2 * R * math.cos(b), Y, z + 1.1 * R * math.sin(b), ('dirt', 'rooted_dirt')[q % 2], (.2, .13, .18), 50 * q, vr=.6)


def _cords(w, deep):
    """White cord on pegs along both arcs: the radius is always the same, which is the trouble with it."""
    for R, side in ((17.95, 1), (27.85, -1)):
        P = []
        for t in np.linspace(-27.2 if R < 20 else -17.6, 27.2 if R < 20 else 17.6, 10):
            x, z = 79 + R * math.sin(math.radians(t)), 12 + R * math.cos(math.radians(t)); X, Z = int(math.floor(x)), int(math.floor(z))
            if (X, Z) in deep or X > 86 and 30 <= Z <= 33: continue
            P.append((x, z)); d(w, x, Y - .05, z, 'stripped_birch_log', (.08, .82, .08), 13 * len(P), vr=1.2)
        for k, (a, b) in enumerate(zip(P, P[1:])):
            A.rope(w, (a[0], Y + .7, a[1]), (b[0], Y + .7, b[1]), .07, 'white_wool', .035, 2, 1.2)
            if k % 2: d(w, (a[0] + b[0]) / 2, Y + .42, (a[1] + b[1]) / 2, 'red_wool', (.16, .24, .02), 20 * k, vr=.9)


def _tripod(w):
    """Three poles over the deepest cut, a block, a bucket that has only ever brought up earth."""
    top = (80.0, Y + 3.9, 35.0)
    for x, z in ((77.9, 34.2), (82.1, 34.2), (80.0, 37.6)): A.slat(w, (x, Y, z), (top[0] + (top[0] - x) * .06, top[1], top[2] + (top[2] - z) * .06), 'stripped_spruce_log', .15, .15, 2.4)
    d(w, top[0], top[1] - .42, top[2], 'stripped_dark_oak_log', (.4, .36, .4), 45, vr=1.6); d(w, top[0], top[1] - .74, top[2], 'polished_blackstone', (.1, .3, .26), 20, vr=1.2)
    A.slat(w, (80.0, top[1] - .6, 35.0), (80.0, Y + .3, 35.02), 'birch_planks', .045, .045, 1.6); put(w, 80.0, Y - .5, 35.0, 'yard_bucket', 30, 1.1); d(w, 80.0, Y - .3, 35.0, 'coarse_dirt', (.34, .22, .34), 15, vr=.8)
    A.slat(w, (80.02, top[1] - .55, 35.0), (82.0, Y + 1.0, 34.3), 'birch_planks', .045, .045, 1.6); d(w, 81.95, Y + .75, 34.35, 'birch_planks', (.2, .3, .2), 45, vr=.8)


def tunnel(w):
    """From the first arc two steps down and north under the paving, to the foundations of the wing that sinks: x 78..81, z 24..27, floor 64."""
    w.mix(77, 63, 23, 82, G - 1, 28, {'dirt': 4, 'rooted_dirt': 3, 'coarse_dirt': 2, 'packed_mud': 2, 'clay': .6})
    w.fill(79, 66, 29, 80, G, 29, 'air'); w.fill(79, 67, 30, 80, G, 30, 'air'); w.fill(79, 65, 29, 80, 65, 29, 'packed_mud'); w.fill(79, 65, 28, 80, 67, 28, 'air'); w.fill(79, 64, 28, 80, 64, 28, 'coarse_dirt'); w.fill(78, 65, 24, 81, 66, 27, 'air')
    w.mix(78, 64, 24, 81, 64, 28, {'packed_mud': 3, 'mud': 1, 'coarse_dirt': 2}); w.fill(77, 65, 23, 82, 67, 23, 'stone_bricks'); w.replace(77, 65, 23, 82, 67, 23, 'stone_bricks', {'mossy_stone_bricks': 1, 'cracked_stone_bricks': 1}, .6); w.set(80, 66, 23, 'packed_mud')
    for z in (28, 26, 24):
        for x in ((78, 81) if z < 28 else ()): w.fill(x, 65, z, x, 66, z, 'spruce_fence')
        w.fill(78, 67, z, 81, 67, z, S('stripped_spruce_log', axis='x')) if z < 28 else w.fill(79, G, z, 80, G, z, 'spruce_planks')
    w.set(79, 66, 25, S('lantern', hanging=True)); w.set(81, 65, 25, S('lantern')); w.chest(80, 65, 24, 'south', ['{Slot:4b,id:"minecraft:leather_boots",count:1}', '{Slot:11b,id:"minecraft:clay_ball",count:3}', '{Slot:13b,id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"欠条：金子一箱"}}', '{Slot:22b,id:"minecraft:bone",count:2}'])
    w.sign(79, G - 1, 36, ['再挖两天', '就到中国', '（继续）'], 'east', wood='spruce', color='white'); w.sign(79, 66, 24, ['上面是', '费尔南达', '小声点挖'], 'south', wood='spruce', color='white'); w.set(78, 66, 27, 'hanging_roots'); w.set(81, 66, 27, 'hanging_roots'); put(w, 78.5, 65, 25.5, 'yard_bucket', 20, .9); put(w, 81.3, 65, 26.6, 'coffee_cup', 0)
    A.slat(w, (78.25, 65.05, 26.6), (78.1, 66.6, 26.2), 'stripped_oak_log', .06, .06, .5); d(w, 78.3, 65, 26.66, 'iron_block', (.2, .24, .04), 30); _shards(w); w.emit(79.8, 66.9, 25.5, 'falling_dust{block_state:"minecraft:coarse_dirt"}', (1., 0, 1.), 0, 1, 30, 10); item(w, 80.6, 65.02, 25.9, 'iron_pickaxe', .6, 40, True)


def _shards(w):
    """In the chamber: niches with candle ends, pots of people who had no gold either, a boot, roots, water that finds its way."""
    for x, y, z, side in ((77.99, 65.95, 25.3, 1), (82.01, 66.1, 24.5, -1), (82.01, 65.9, 26.2, -1)): d(w, x - .0 * side, y, z, 'black_concrete', (.05, .42, .4)); d(w, x + .1 * side, y - .03, z, 'spruce_planks', (.22, .05, .5)); d(w, x + .12 * side, y + .02, z, S('candle', candles=2, lit=True), .7, 40)
    for k, (x, z, st, q) in enumerate(((81.5, 25.4, 'terracotta', .34), (81.25, 25.75, 'orange_terracotta', .22), (81.6, 25.95, 'brown_terracotta', .16), (78.35, 24.5, 'decorated_pot', .7))): d(w, x, 65, z, st, (q, q * (.55 if k < 3 else 1), q * .8), 37 * k, 0 if k == 3 else 12)
    for k in range(5): d(w, 78.4 + .22 * k, 65, 24.25 + .05 * (k % 2), 'spruce_planks', (.2, 1.5 - .12 * k, .06), 4 * k, -7)
    d(w, 80.1, 67.0 - .02, 26.4, 'gold_block', (.04, .02, .5), 24, light=9); d(w, 79.95, 66.98, 26.0, 'gold_block', (.03, .02, .4), -30, light=9)            # a crack overhead that glows, on the wrong side of the floor
    w.set(80, 66, 27, 'hanging_roots'); put(w, 78.5, 65, 27.3, 'yard_boots', 30, .9)


def _soil_bed(w, x0, z0, x1, z1): w.mix(x0, G, z0, x1, G, z1, {'coarse_dirt': 1, 'rooted_dirt': 1})


# ====================================================================== under the tree
def founder(w):
    """North side: tied with rope, talking Latin with a priest whose board nobody wants to play on."""
    x, z = TREE; people.put(w, x + .5, Y, z - 2.2, 'jose_arcadio_old', 180, hand=False, pitch=6)
    d(w, 63.9, Y, 44.7, 'spruce_planks', (.62, .56, .62), 14); d(w, 63.9, Y + .56, 44.7, 'dark_oak_planks', (.46, .03, .46), 14); d(w, 63.9, Y + .59, 44.7, 'birch_planks', (.4, .01, .4), 14); d(w, 63.78, Y + .6, 44.62, 'spruce_planks', (.22, .1, .14), 30); d(w, 65.0, Y, 44.3, 'oak_log', (.42, .44, .42), 8); people.put(w, 65.0, Y + .44, 44.3, 'father_nicanor', yaw_to(65, 44.3, 62.6, 45.8), sit=True, pitch=4)
    w.lectern(59, Y, 43, 'north', '拉丁语入门', '栗树下的老先生', ['Pluit.\n下雨。\n\nIterum pluit.\n又下雨。\n\nDies Lunae.\n星期一。', 'Hodie quoque\ndies Lunae.\n今天也是星期一。\n\n（练习：把明天说成\n星期一以外的日子。\n不许笑。）', '学生：一名。\n学得比神甫快。\n学费：一碗汤。']); _prudencio(w); w.set(61, Y + 2, 44, S('lantern', hanging=True)); w.set(61, Y + 3, 44, 'jungle_fence'); put(w, 61.6, Y, 42.6, 'plate_setting', 170); put(w, 64.8, Y, 42.2, 'yard_gourd', 0)
    w.emit(62.5, Y + 3.7, 44.4, 'falling_water', (1.5, .1, 1.3), 0, 2, 3, 26); w.emit(62.5, Y + .15, 44.6, 'splash', (1.4, 0, 1.3), 0, 1, 7, 18); w.sound_spot(62.5, Y + 3, 44.5, 'place.rain_zinc', 600, 6, .35)      # it rains here and nowhere else in the yard
    for q in ((58.7, 42.0), (66.3, 45.7), (58.7, 46.2)): w.emit(q[0], Y + 2.6, q[1], 'dripping_water', (.2, 0, .2), 0, 1, 16, 24)
    w.sign(58, Y, 41, ['今天：星期一', '昨天：星期一', '明天：看情况'], rot=8, wood='spruce', color='white')
    A.puddle(w, 57, 45, 1.5, G); A.puddle(w, 67, 43, 1.1, G)
    w.mark('chestnut', 62.5, Y, 35.6, yaw=0, pitch=-8, title='栗树', line='他被绑在这儿的时候说拉丁语，松了绑也没走。')


def _prudencio(w):
    """The man he killed over a fighting cock calls twice a day; being dead is dull on Sundays. One can see the yard through him."""
    x, z = 61.1, 44.75; w.person(x, Y, z, 'yard_prudencio', yaw=yaw_to(x, z, 62.5, 46.8), pitch=4); w.w.ents[-1]['equipment'] = {}
    put(w, 60.75, Y, 43.75, 'rooster_fighting', 200, 1.); w.sign(59, Y, 46, ['普鲁邓希奥', '死后每天来', '两趟，谈斗鸡'], rot=9, wood='spruce', color='white'); w.emit(x, Y + 1.3, z, 'white_ash', (.25, .5, .25), 0, 1, 14, 16)


def colonel(w):
    """South side: the old colonel, forehead on the bark, after the circus has gone by. The vultures have time."""
    x, z = TREE; X = 62; Z = z + 1; w.fill(60, Y, 53, 64, Y + 1, 57, 'air')                                  # no root between him and us
    while not all(w.is_air(X, y, Z) for y in (Y, Y + 1)): Z += 1
    glow(w, (X + 1, Y + 1, Z + 1), level=10); people.put(w, X + .5, Y, Z + .3, 'aureliano_old', 180, pitch=38, hand=False)
    for k, (vx, vy, vz, yw, wg) in enumerate(((51.2, Y + 2.0, 62.5, 200, 0), (52.35, Y + 2.0, 62.5, 170, 0), (54.6, Y + 2.0, 62.5, 188, 1), (56.3, Y + 1.99, 62.5, 215, 0), (59.0, Y + 1.98, 62.5, 160, 0), (60.7, Y, 58.6, 205, 0), (59.0, Y, 57.4, 215, 0), (65.2, Y, 60.4, 140, 0))): put(w, vx, vy, vz, 'yard_vulture' + '_wings' * wg, yw, (1.25, 1.35, 1.2)[k % 3])
    w.sign(65, Y, 57, ['秃鹫请排队', '还没到点'], rot=2, wood='spruce', color='white'); people.put(w, 68.4, Y, 58.4, 'townswoman_a', yaw_to(68.4, 58.4, 62, 53), hand='{id:"minecraft:bucket",count:1}', pitch=4)
    d(w, 60.4, Y, 55.2, 'red_wool', (.5, .02, .06), 30); d(w, 63.6, Y, 56.4, 'yellow_wool', (.6, .02, .06), -50); d(w, 61.2, Y, 57.0, 'light_blue_wool', (.4, .02, .06), 80)       # streamers blown over from the parade


def hen_grave(w):
    x, z = 55, 45
    w.set(x, G, z, 'rooted_dirt'); w.clear(x, Y, z, x, Y + 1, z); put(w, x + .5, Y, z + .5, 'yard_buried_hen', 160); w.click(x + .5, Y, z + .5, 'mac_yard_hen', .9, .8); w.set(x + 1, G, z, 'coarse_dirt'); w.clear(x + 1, Y, z, x + 1, Y, z); w.sign(x + 1, Y, z, ['母鸡一只', '活埋', '专治嗓子疼'], rot=9, wood='spruce', color='white')


# ====================================================================== trees, bananas, lamps
def plants(w):
    R = np.random.default_rng
    for x, z, st, q in ((90, 38, 3, 1), (94, 39, 3, 2), (98, 38, 2, 3), (91, 41, 1, 4), (97, 41, 3, 5), (29, 45, 2, 7), (99, 58, 2, 8), (99, 48, 1, 10), (72, 36 + 25, 1, 11)): flora.banana(w, x, G, z, st, st == 3, rng=R(q))
    flora.coconut(w, 99, G, 60, 1., 250, rng=R(5))
    
    flora.heliconia(w, 27, G, 47, .8, rng=R(3)); flora.heliconia(w, 98, G, 46, .9, rng=R(4)); flora.shrub(w, 36, G, 46, 'fern', 0); flora.heliconia(w, 78, G, 45, .7, rng=R(5))
    flora.bougainvillea(w, flora.wall_cells(w, 27, Y + 1, 57, 27, Y + 4, 60, 'east'), .7, 'magenta', rng=R(11)); flora.wall_vines(w, flora.wall_cells(w, 27, Y + 1, 43, 27, Y + 3, 47, 'east'), .5, 2, rng=R(12))
    for x, z in ((85, 73), (85, 70), (99, 66), (99, 70), (63, 71), (63, 68), (49, 72), (75, 72), (75, 66), (36, 57), (36, 47), (50, 50), (51, 56), (78, 52), (78, 56), (90, 59), (93, 59), (98, 53)): flora.shrub(w, x, G, z, 'wild' if (x + z) % 3 else 'fern', 1, rng=R(x * z))


def lamps(w):
    for x, z, t in ((57, 40, 0), (52, 43, 0), (75, 42, 0), (49, 58, 3), (68, 61, 2), (86, 61, 2), (36, 44, 0), (99, 42, 1), (64, 72, 3)):
        c = w.frame(x, G, z, t)
        w.clear(x, Y, z, x, Y + 5, z); A.lamp(c, 'aceite', 3)


def rope_122(w):
    """The founder's measuring rope: with the 27.6 m between Ursula's bed (86, 9) and the edge of the porch it makes 122 to the back gate,
    provided it goes once round the tree first. A red knot every ten metres, a number every twenty."""
    cx, cz = TREE[0] + .5, TREE[1] + .5; R = 8.05; on = lambda a: (cx + R * math.sin(math.radians(a)), cz - R * math.cos(math.radians(a)))       # a: degrees from north by east
    P = [(63.95, 23.05), (63.9, 34.0), (63.8, 40.4)] + [on(a) for a in range(12, -318, -11)] + [(70.6, 50.6), (68.9, 60.6), (62.3, 73.6)]
    def top(x, z):
        X, Z = int(math.floor(x)), int(math.floor(z)); y = Y
        while y < Y + 3 and w.name(X, y, Z).endswith(('wood', '_log', '_planks')): y += 1
        return y + (.5 if w.name(X, y, Z).endswith('_slab') else 0) + .03
    run, mark_ = 27.6, 30; last = None
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); n = max(1, round(L / 1.15))
        for i in range(n):
            q0, q1 = [(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n) for j in (i, i + 1)]; y0, y1 = top(*q0) if last is None else last, top(*q1); last = y1
            A.slat(w, (q0[0], y0, q0[1]), (q1[0], y1, q1[1]), 'stripped_birch_wood', .06, .05, .6); run += L / n
            if run >= mark_:
                d(w, q1[0], y1 - .02, q1[1], 'red_wool', (.14, .12, .14), 30 * i)
                if mark_ % 20 == 0: w.text(q1[0], y1 + .22, q1[1], str(mark_), .5, 180, color='#ffe9c0', billboard='vertical', extra='{view_range:.3f}')
                mark_ += 10
    return run


def odds(w):
    """Things people have left standing about, each with a name in somebody's mouth."""
    put(w, 70.4, Y, 55.4, 'yard_rifles', 30); w.clear(70, Y, 56, 70, Y, 56); w.sign(70, Y, 56, ['此地无枪', '一共三支'], rot=14, wood='spruce', color='white')
    put(w, 29.5, Y, 27.4, 'yard_pesos', 20); w.sign(31, Y, 27, ['糊墙剩的', '一比索', '随便拿'], rot=1, wood='spruce', color='white')
    put(w, 48.4, Y, 26.8, 'yard_can', 30); people.put(w, 47.5, Y, 39.4, 'townsman_a', -86, hand='{id:"minecraft:shears",count:1}', pitch=24)
    people.put(w, 55.7, Y, 34.2, 'townswoman_b', 150, pitch=18); people.put(w, 79.2, Y, 29.0, 'child_girl', 10, pitch=30)
    for x, z, v in ((72.6, 45.6, 'minecraft:warm'),): w.animal(x, Y, z, 'chicken', 40 * x % 360, '{variant:"%s",Silent:1b}' % v)
    w.animal(67.2, Y, 47.4, 'goat', 120, '{Silent:1b}'); w.animal(68.4, Y, 48.8, 'goat', 60, '{Silent:1b,Age:-2000000000}'); w.animal(51.8, Y, 56.6, 'cat', 40, '{variant:"minecraft:white",Sitting:1b,Silent:1b}')


def litter(w):
    """Tufts, clover, twigs: no bare square metre outside the walks."""
    r = np.random.default_rng(21); soil = ('grass_block', 'coarse_dirt', 'rooted_dirt', 'podzol', 'packed_mud', 'moss_block')
    for _ in range(1500):
        x, z = int(r.integers(27, 100)), int(r.integers(26, 74)); n = w.name(x, G, z)
        if n not in soil or not w.is_air(x, Y, z): continue
        if math.hypot(x - 41, z - 35) < 6: r.random() < .25 and n == 'grass_block' and w.set(x, Y, z, 'wildflowers[flower_amount=%d]' % r.integers(1, 4) if r.random() < .6 else 'short_grass'); continue
        t = float(A.noise(np.array(x), np.array(0), np.array(z), 3.4, 33)); u = r.random()
        if n in ('grass_block', 'moss_block') and t > .35: flora.plant(w, x, Y, z, 'short_grass' if u < .5 else 'fern' if u < .62 else 'wildflowers[flower_amount=%d]' % r.integers(1, 5) if u < .74 else 'dandelion' if u < .78 else 'tall_grass' if u < .86 and w.is_air(x, Y + 1, z) else 'bush')
        elif n in ('coarse_dirt', 'rooted_dirt') and t > .5: shade = math.hypot(x - 62, z - 49) < 19; w.set(x, Y, z, 'short_grass' if u < .3 and not shade else 'short_dry_grass' if u < .4 and not shade else S('leaf_litter', facing=('north', 'south', 'east', 'west')[int(u * 40) % 4], segment_amount=int(r.integers(1, 5))) if u < .8 else 'air')


def build(w):
    w.tag = 'yard'; models()
    ground(w); paths(w); walls(w); baths(w); aviary(w); laundry(w); bakery(w); granary(w); stable(w); pigs(w); dairy(w); henhouse(w); carpenter(w); privy(w); chestnut(w)
    trenches(w); tunnel(w); hollow(w); garden(w); well(w); founder(w); colonel(w); hen_grave(w); plants(w); lanes(w); lamps(w); ants(w); ascension(w); odds(w); rope_122(w); thresholds(w); litter(w)
