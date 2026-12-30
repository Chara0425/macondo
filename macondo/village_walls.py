"""Hand-painted inside walls of the twenty houses: mud on cane, limewash worn thin, and on it whatever its people have drawn, counted, tried or covered up.

Every room has four pictures (vil_wall_<number>_<side>), 5 x 3 m at 32 texels per metre, seen from inside:
b back wall (left = west), w west wall (left = front), e east wall (left = back), f front wall (left = east).  Openings are left out.
hang(c, n) puts them up.  Colours are earths, lime, soot, indigo and brick, as people had them.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import rp
from .props_a import h3, vn

W_, H_ = 160, 96
MUD = np.array([148, 112, 82.]); CANE = np.array([172, 142, 84.])
HOLES = {'b': (), 'w': ((64, 0, 96, 64),), 'e': ((64, 0, 96, 64),), 'f': ((64, 0, 96, 96), (0, 32, 32, 64))}
INK, SOOT, CHALK, RED, OCH, BLU, GRN, WHT = (58, 40, 30), (44, 38, 36), (232, 226, 210), (158, 52, 38), (206, 148, 50), (52, 92, 132), (78, 112, 62), (240, 234, 220)
YX = np.mgrid[:H_, :W_].astype(float)


class Wall:
    """One wall being painted.  Coordinates are texels; at(...) turns room coordinates into them."""
    def __init__(s, side, seed, whole=False):
        s.side, s.seed = side, seed; s.y, s.x = YX; s.r = np.random.default_rng(seed); s.p = np.zeros((H_, W_, 4)); s.d = None
        x, y, k = s.x, s.y, seed % 97; n = vn(x / 9, y / 9, 0, k) * .6 + vn(x / 3.2, y / 3.2, 1, k) * .4; g = h3(x, y, 2, k)
        s.mud = MUD * (.86 + .3 * n + .08 * (g - .5))[..., None]
        for _ in range(70): a, b = int(s.r.integers(W_)), int(s.r.integers(H_)); l = int(s.r.integers(2, 6)); s.mud[b, a:a + l] = s.mud[b, a:a + l] * .55 + CANE * .55       # straw
        ed = np.minimum(x, W_ - 1 - x); fall = vn(x / 13 + 3, y / 8, 5, k) + .2 * np.exp(-ed / 14) + .16 * np.exp(-(H_ - y) / 16) - .1; s.fall = (fall > .86) & (not whole)                                                                                          # mud fallen off: canes
        q = (y % 5); cane = CANE * np.select([q < 1, q > 3], [.5, .78], 1.)[..., None] * (.9 + .16 * h3(x // 9, y // 5, 1, k))[..., None]; s.mud = np.where(s.fall[..., None], cane, s.mud)
        s.mud = np.where((s.fall ^ np.roll(s.fall, 1, 0))[..., None], s.mud * .62, s.mud)

    def at(s, a, y):
        """Texel of room coordinates: a = x on the back and front wall, z on the side walls."""
        return {'b': (a + 2) * 32, 'w': -a * 32, 'e': (a + 5) * 32, 'f': (3 - a) * 32}[s.side], (4 - y) * 32

    # -- layers
    def lay(s, m, col, a=1.):
        """Paint where m (0..1): colour over what is there."""
        m = np.clip(np.asarray(m, float), 0, 1) * a; k = m[..., None]; s.p[..., :3] = s.p[..., :3] * (1 - k) + np.asarray(col, float) * k; s.p[..., 3] = 1 - (1 - s.p[..., 3]) * (1 - m)

    def lime(s, col, worn=.35, streak=.5):
        """Whitewash or earth colour brushed over the mud; thin places, brush marks, bare at the foot."""
        x, y, k = s.x, s.y, s.seed % 89; b = vn(x / 2.1, y / 13, 7, k) * streak + vn(x / 17, y / 3, 8, k) * (1 - streak); n = vn(x / 13, y / 13, 9, k) * .5 + vn(x / 4, y / 6, 11, k) * .5
        foot = np.clip((y - 84 + 10 * vn(x / 7, 0 * y, 3, k)) / 12, 0, 1); a = np.clip(1.26 - worn * (.25 + .85 * n) - .8 * foot * worn * 2, 0, 1); a = np.where(vn(x / 7 + 20, y / 4, 4, k) > 1.11 - worn * .42, a * .35, a); a = np.where(s.fall, 0, a)
        s.cover = a; s.lay(a, np.minimum(np.asarray(col, float) * (1. + .14 * b)[..., None], 250))

    def dado(s, col, h=34, line=None, wave=0., a=.92):
        top = H_ - h + wave * np.sin(s.x / 5.1) + 1.2 * (vn(s.x / 6, 0 * s.x, 5, s.seed % 71) - .5); b = vn(s.x / 14, s.y / 2.4, 6, s.seed % 71); m = (s.y >= top) & ~s.fall
        s.lay(m * np.clip(a - .75 * np.clip((s.y - 87) / 9, 0, 1) * (vn(s.x / 5, s.y / 5, 2, 9) > .4), 0, 1), np.asarray(col, float) * (.88 + .2 * b)[..., None])
        if line is not None: s.lay((np.abs(s.y - top) < 1.3), line, .9)

    def mask(s, fn, col, a=.85): s.lay(fn(s.x, s.y), col, a)

    # -- drawing with a brush: PIL on an own sheet, then mixed in a little uneven
    def draw(s, fn, a=.88, dry=.35):
        im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); fn(ImageDraw.Draw(im)); q = np.asarray(im, float); m = q[..., 3] / 255 * (1 - dry * (vn(s.x / 2.3, s.y / 2.3, 3, s.seed % 53) > .62)); s.lay_rgb(m * a, q[..., :3])

    def lay_rgb(s, m, rgb): k = m[..., None]; s.p[..., :3] = s.p[..., :3] * (1 - k) + rgb * k; s.p[..., 3] = 1 - (1 - s.p[..., 3]) * (1 - m)

    def soot(s, x, y, r=16, a=.5):
        """Smoke mark over a lamp or a fire."""
        d = np.hypot((s.x - x) / .7, np.where(s.y < y, (s.y - y) / 2.1, (s.y - y) * 1.6)) / r; s.lay(np.clip(1 - d, 0, 1) ** 1.4 * (.75 + .5 * vn(s.x / 5, s.y / 5, 1, 4)), SOOT, a)

    def stain(s, x, y, r, col, a=.4): d = np.hypot(s.x - x, (s.y - y) * .8) / r + .35 * (vn(s.x / 5, s.y / 5, 1, int(x)) - .5); s.lay(np.clip(1.1 - d, 0, 1), col, a)

    def finish(s):
        k = s.p[..., 3:]; im = s.mud * (1 - k) + s.p[..., :3] * k; x, y = s.x, s.y
        edge = np.minimum(x, W_ - 1 - x); ao = 1 - .2 * np.exp(-edge / 5) - .16 * np.exp(-y / 7) - .14 * np.exp(-(H_ - 1 - y) / 5); im = im * ao[..., None] * (1 + .035 * (h3(x, y, 9, s.seed % 31) - .5))[..., None]
        a = np.full((H_, W_), 255.)
        for x0, y0, x1, y1 in HOLES[s.side]: a[y0:y1, x0:x1] = 0
        return np.clip(np.concatenate([im, a[..., None]], -1), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ stamps
def spr(d, rows, pal, x, y, flip=False, s=1):
    x, y = int(round(x)), int(round(y))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r[::-1] if flip else r):
            if ch in pal: d.rectangle((x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1), fill=(*pal[ch], 255))


COCK = ('......rr....', '.....rggr...', 'g....gkgyy..', 'gg...ggg....', 'ggg.gggr....', '.gggggggg...', '.ggwwgggg...', '..gwwwgg....', '...ggggg....', '....y.y.....', '...yy.yy....')
FISH = ('...pp.......', '..pppppp..p.', '.pkpppwppppp', 'ppppppwwpppp', '.pppppwpp.pp', '..ppppp...p.', '...pp.......')
PONY = ('..y.........', '.yyy........', 'ykyyy.......', 'yyyyyyyyyy..', '...yyyyyyyyy', '...yywyywyy.', '...yyyyyyy.y', '...y.y.y.y.y', '...y.y.y.y..', '...k.k.k.k..')
COW = ('.k........k...', '..www.........', 'kwkwwwwwwwww..', 'wwwwkkwwwkkwk.', '.ppwkkkwwkkw.k', '...wwkkwwwww.k', '...wwwwwwwww..', '...w.w..pw.w..', '...w.w...w.w..', '...k.k...k.k..')
SHEEP = ('..wwwww.', 'kkwwwwww', 'kkwwwwww', '..wwwww.', '..k..k..')
HAND = ('.h.h.h..', '.h.h.h.h', '.h.h.h.h', '.hhhhh.h', 'hhhhhhhh', '.hhhhhh.', '.hhhhhh.', '..hhhh..')
BIRD = ('k...k', '.k.k.', '..k..')
STAR = ('..s..', '..s..', 'sssss', '.sss.', '.s.s.')
BEE = ('.w.w', 'yky.', '.w..')
HEART = ('.rr.rr.', 'rrrrrrr', 'rrrrrrr', '.rrrrr.', '..rrr..', '...r...')
MAN = ('.o.', 'ooo', '.o.', 'aaa', '.a.', '.a.', 'l.l', 'l.l')


def tally(d, x, y, n, col, s=7, step=9, per=9):
    """Counting in fives: four strokes and a fifth across."""
    for i in range((n + 4) // 5):
        a, b, k = x + i % per * (step + 1), y + i // per * (s + 3), min(5, n - i * 5); f = (*col, 255)
        for q in range(min(k, 4)): d.line((a + q * 2, b, a + q * 2, b + s - 1), fill=f)
        k > 4 and d.line((a - 1, b + s - 2, a + 7, b + 1), fill=f)


def dash(d, pts, col, on=3, off=2, w=1):
    """Dashed line through points."""
    t = 0.
    for (a, b), (c, e) in zip(pts, pts[1:]):
        L = math.hypot(c - a, e - b); n = int(L)
        for i in range(n):
            if (t + i) % (on + off) < on: x, y = int(a + (c - a) * i / L), int(b + (e - b) * i / L); d.rectangle((x, y, x + w - 1, y + w - 1), fill=(*col, 255))
        t += L


def flower(d, x, y, r, c, m=OCH):
    for i in range(6): a = i * math.pi / 3; q, z = x + r * math.cos(a), y + r * math.sin(a); d.ellipse((q - r * .55, z - r * .55, q + r * .55, z + r * .55), fill=(*c, 255))
    d.ellipse((x - r * .5, y - r * .5, x + r * .5, y + r * .5), fill=(*m, 255))


def scribble(d, x, y, w, n, col, r, lead=5):
    """Lines of handwriting nobody has to read."""
    for j in range(n):
        a = x; L = w * (1 if j < n - 1 else r.uniform(.3, .8))
        while a < x + L:
            k = int(r.integers(2, 6)); b = y + j * lead
            for i in range(k): d.point((a + i, b + int(r.integers(-1, 2))), fill=(*col, 255)); d.point((a + i, b), fill=(*col, 255))
            a += k + 2


def sun(d, x, y, r, c, rays=10, w=2):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, 255))
    for i in range(rays): a = i * 2 * math.pi / rays; d.line((x + (r + 2) * math.cos(a), y + (r + 2) * math.sin(a), x + (r + 6 - i % 2 * 2) * math.cos(a), y + (r + 6 - i % 2 * 2) * math.sin(a)), fill=(*c, 255), width=w)


def cloud(s, x, y, k=1., col=(238, 238, 232), a=.8):
    m = np.zeros((H_, W_))
    for i, (dx, dy, r) in enumerate(((0, 0, 7), (8, -3, 8), (17, 0, 7), (-8, 2, 5), (25, 2, 5))): m = np.maximum(m, (np.hypot((s.x - x - dx * k) / 1.25, s.y - y - dy * k) < r * k) & (s.y < y + 4 * k))
    s.lay(m, col, a); s.lay(m * (s.y > y + 1.5 * k), (176, 190, 200), .3)


def kanasu(s, y0, h, cols, kind=0):
    """Woven patterns of the Guajira painted as a band: stepped diamonds, hooks, turtle backs."""
    x, y = s.x, s.y - y0; m = (y >= 0) & (y < h); c = (h - 1) / 2; v = np.abs(y - c)
    if kind == 0: p = 24; u = np.abs((x % p) - p / 2 + .5); q = np.floor((np.floor(u / 2) * 2 + np.floor(v / 2) * 2) / 4).astype(int) % 3
    elif kind == 1: p = 16; u = x % p; q = np.select([(np.floor(u / 2) + np.floor(y / 2)) % 8 < 2, (np.floor(u / 2) - np.floor(y / 2)) % 8 < 2], [1, 2], 0)
    else: p = 12; q = (((np.floor(x / 2) + np.where(y < h / 2, np.floor(y / 2), np.floor((h - 1 - y) / 2))) % 6) < 3).astype(int)
    for i, k in enumerate(cols): s.lay(m & (q == i), k, .93)
    s.lay((np.abs(y + 1) < 1) | (np.abs(y - h) < 1), INK, .8)


# ------------------------------------------------------------------ twenty rooms
def w1(s):
    """Sweets: a frieze of what she sells, sugar where the kettle spits."""
    s.lime((214, 164, 150), .4); s.dado((158, 78, 76), 32, (238, 214, 196), 1.6); G, P, Y = (76, 140, 80), (214, 110, 124), (222, 170, 58)
    def f(d):
        for i in range(9): k = i + 'bwef'.index(s.side); x = 4 + i * 17.6; spr(d, (COCK, FISH, PONY)[k % 3], dict(g=G, r=RED, y=Y, w=WHT, k=INK, p=P), x, 5 + (k % 3 == 1) * 2, k % 2 == 1)
    s.mask(lambda x, y: (np.abs(y - 3) < .8) | (np.abs(y - 18.5) < .8), (238, 214, 196)); s.draw(f)
    if s.side in 'bw':
        a = 38 if s.side == 'b' else 128; s.soot(a, 34, 22, .38)
        for _ in range(26): x, y = a + s.r.normal(0, 13), 60 + abs(s.r.normal(0, 14)); l = s.r.uniform(1, 9); s.mask(lambda X, Y: (np.abs(X - x) < .9) & (Y > y) & (Y < y + l), (196, 116, 34), .9)


def w2(s):
    """Cages: she has painted them a sky, so that they do not feel shut in; the tree has a branch for each."""
    s.lime((150, 184, 196), .3); [cloud(s, x, y, k) for x, y, k in ((22, 15, .9), (108, 11, 1.1), (140, 28, .7), (60, 30, .6))]
    s.mask(lambda x, y: y > 74 + 5 * np.sin(x / 13 + s.seed) + 3 * vn(x / 4, 0 * y, 1, 5), (112, 134, 84), .9)
    def f(d):
        for x in (12, 118) if s.side != 'f' else (118, 148):
            d.line((x, 96, x + 3, 40), fill=(*(104, 74, 50), 255), width=4)
            for i in range(6): a = -1.2 + i * .5; d.line((x + 2, 60 - i * 3, x + 2 + 24 * math.sin(a), 44 - 14 * math.cos(a)), fill=(*(104, 74, 50), 255), width=2)
            for _ in range(80): a, b = x + s.r.normal(3, 12), 36 + s.r.normal(0, 9); d.ellipse((a, b, a + 3, b + 2), fill=(*[(70, 116, 66), (96, 142, 74), (126, 160, 84)][int(s.r.integers(3))], 255))
        for _ in range(9): spr(d, BIRD, dict(k=(70, 62, 60)), s.r.uniform(4, 150), s.r.uniform(6, 40))
    s.draw(f, .85, .3)


def w3(s):
    """Cradle: night sky by a man who has never painted, both parents' hands, and a measure for a child of zero hands' height."""
    s.lime((104, 138, 168), .42); s.dado((222, 214, 198), 28, (206, 160, 70)); r = s.r
    def f(d):
        for _ in range(16): spr(d, STAR, dict(s=(238, 214, 128)), r.uniform(3, 150), r.uniform(8, 50))
        for _ in range(26): d.point((r.uniform(2, 158), r.uniform(5, 58)), fill=(*WHT, 255))
        for i in range(5): spr(d, HAND, dict(h=((170, 74, 52), (222, 170, 76))[i % 2]), 8 + i * 32, 56, i % 2 == 1)
        if s.side == 'b': d.ellipse((112, 10, 140, 38), fill=(*(238, 226, 184), 255)); d.ellipse((104, 6, 130, 32), fill=(*(104, 138, 168), 255)); d.point((133, 25), fill=(*INK, 255)); d.line((134, 31, 137, 29), fill=(*INK, 255))
        if s.side == 'e': d.line((20, 20, 20, 95), fill=(*INK, 255)); [d.line((20, 95 - i * 8, 24 + (i % 4 == 0) * 4, 95 - i * 8), fill=(*INK, 255)) for i in range(10)]; d.line((27, 93, 36, 93), fill=(*RED, 255), width=2)
    s.draw(f, .92, .25)


def w4(s):
    """Clocks: the paint has kept the shape of every clock that ever hung here."""
    s.lime((74, 98, 98), .25); s.dado((92, 62, 46), 30, (186, 142, 66)); r = np.random.default_rng(s.seed + 5)
    for _ in range(9):
        x, y, k = r.uniform(10, 150), r.uniform(12, 56), r.uniform(5, 10); g = lambda X, Y: (np.hypot(X - x, Y - y) < k) | ((np.abs(X - x) < k * .55) & (Y > y) & (Y < y + k * 2.1)); s.mask(g, (122, 146, 140), .5); s.mask(lambda X, Y: np.hypot(X - x, Y - y + k * .7) < 1, INK)
    s.draw(lambda d: [tally(d, 5 + 40 * i, 71 + i % 2 * 5, 15 + i * 5, (206, 190, 160), 6, 8, 4) for i in range(4)], .7)


def w5(s):
    """The founder's own wall: circles, the earth as an orange, sums that come out."""
    s.lime((226, 218, 202), .32); s.dado((178, 104, 56), 28, (108, 66, 40)); c = (*(74, 60, 54), 255); r = s.r
    def f(d):
        if s.side == 'b':
            for k, a in ((9, 0), (15, .8), (21, 2.4)): d.ellipse((18 - k, 30 - k, 18 + k, 30 + k), outline=c); d.ellipse((18 + k * math.cos(a) - 2, 30 + k * math.sin(a) - 2, 18 + k * math.cos(a) + 2, 30 + k * math.sin(a) + 2), fill=(*OCH, 255))
            sun(d, 18, 30, 3, OCH, 8, 1); d.ellipse((122, 38, 146, 62), outline=c); d.arc((127, 38, 141, 62), 0, 360, fill=c); d.line((122, 50, 146, 50), fill=c); d.line((134, 34, 134, 66), fill=c); scribble(d, 60, 54, 44, 2, (74, 60, 54), r)
        if s.side == 'w': [d.line((30 + 26 * math.cos(i * math.pi / 6), 34 + 26 * math.sin(i * math.pi / 6), 30, 34), fill=c) for i in range(12)]; d.ellipse((4, 8, 56, 60), outline=c); d.ellipse((12, 16, 48, 52), outline=c); d.line((104, 58, 150, 58, 104, 24, 104, 58), fill=c); d.arc((94, 48, 114, 68), 270, 0, fill=(*RED, 255)); scribble(d, 104, 10, 46, 2, (74, 60, 54), r)
        if s.side == 'e': [d.line((8 + i * 4, 58, 8 + i * 4, 58 - int(16 * abs(math.sin(i * .7))) - 2), fill=c) for i in range(13)]; d.line((6, 58, 60, 58), fill=c); scribble(d, 104, 12, 48, 5, (74, 60, 54), r); d.line((104, 40, 150, 40), fill=(*RED, 255)); d.line((104, 42, 150, 42), fill=(*RED, 255))
        if s.side == 'f': scribble(d, 104, 10, 48, 4, (74, 60, 54), r); d.line((104, 8, 152, 32), fill=(*RED, 255)); d.line((104, 32, 152, 8), fill=(*RED, 255)); scribble(d, 104, 40, 48, 3, (74, 60, 54), r)
    s.draw(f, .85, .3)


def w6(s):
    """Seven painters, none taller than a metre."""
    s.lime((224, 204, 166), .42); s.dado((86, 138, 160), 32, (168, 84, 56)); r = s.r; C = [RED, OCH, BLU, GRN, INK, (150, 84, 128)]
    def f(d):
        if s.side == 'b':
            sun(d, 22, 20, 7, OCH); d.polygon(((50, 62), (62, 48), (74, 62)), fill=(*OCH, 255)); d.rectangle((53, 62, 71, 78), outline=(*INK, 255)); d.rectangle((59, 68, 64, 78), fill=(*RED, 255)); d.line((84, 78, 84, 58), fill=(*(110, 76, 50), 255), width=2); d.ellipse((76, 46, 92, 60), fill=(*GRN, 255))
            for i in range(7): k = 1 + (i < 3); spr(d, MAN, dict(o=(196, 142, 100), a=C[i % 6], l=INK), 98 + i * 8, 80 - 8 * k + 0, False, k) if k == 1 else spr(d, MAN, dict(o=(196, 142, 100), a=C[i % 6], l=INK), 96 + i * 8, 62, False, 2)
            [d.arc((x, y, x + 8, y + 8), 180, 360, fill=(*WHT, 255)) for x, y in ((100, 24), (108, 24), (126, 34), (134, 34))]
        if s.side == 'w': spr(d, COW, dict(w=RED, k=INK, p=OCH), 14, 52, False, 2); [d.arc((108 + i * 5, 40 - i * 3, 140 - i * 5, 74), 180, 360, fill=(*C[i], 255), width=2) for i in range(4)]; [spr(d, HAND, dict(h=C[(i * 2) % 6]), 106 + i * 12, 14 + i % 2 * 5) for i in range(4)]
        if s.side == 'e': spr(d, FISH, dict(p=BLU, k=WHT, w=WHT), 12, 50, False, 3); d.line((8, 22, 20, 14, 34, 24, 46, 12, 56, 22), fill=(*(150, 84, 128), 255), width=2); spr(d, COCK, dict(g=OCH, r=RED, y=INK, k=INK, w=WHT), 112, 48, False, 2); [d.line((104 + i, 26 + int(6 * math.sin(i * .5)), 105 + i, 26 + int(6 * math.sin((i + 1) * .5))), fill=(*GRN, 255), width=2) for i in range(46)]
        if s.side == 'f': [d.line((106, 90 - i * 9, 114, 90 - i * 9), fill=(*INK, 255)) for i in range(7)]; d.line((106, 94, 106, 30), fill=(*INK, 255)); [spr(d, STAR, dict(s=C[i]), 122 + (i % 3) * 10, 40 + (i // 3) * 10) for i in range(6)]; d.ellipse((124, 12, 146, 32), outline=(*RED, 255), width=2); d.point((131, 20), fill=(*INK, 255)); d.point((139, 20), fill=(*INK, 255)); d.arc((129, 18, 141, 29), 20, 160, fill=(*INK, 255))
    s.draw(f, .95, .25)


def w7(s):
    """Fisherman: lines where the river stood, and in charcoal the one that got away, life size."""
    s.lime((222, 214, 196), .55); s.dado((58, 112, 118), 26, None, 1.4)
    for i, h in enumerate((30, 37, 41, 52)): s.mask(lambda x, y, h=h: np.abs(y - (H_ - h) - 1.2 * np.sin(x / 9 + h)) < .7, (120, 110, 84), .55)
    c = (*(60, 52, 48), 255)
    def f(d):
        if s.side == 'b':
            up = [(8, 34), (20, 22), (44, 14), (78, 13), (104, 20), (124, 31)]; lo = [(124, 34), (104, 46), (76, 54), (44, 52), (20, 45), (8, 34)]; d.line(up, fill=c, width=2); d.line(lo, fill=c, width=2); d.line([(124, 32), (150, 14), (143, 33), (151, 52), (124, 34)], fill=c, width=2)
            d.ellipse((18, 28, 24, 34), outline=c); d.point((21, 31), fill=c); d.arc((22, 20, 46, 48), 290, 70, fill=c); [d.arc((50 + i * 12, 22 + j * 9 - i % 2 * 4, 60 + i * 12, 31 + j * 9 - i % 2 * 4), 300, 60, fill=c) for i in range(6) for j in range(3)]; d.line((8, 59, 150, 59), fill=(*RED, 255)); d.line((8, 56, 8, 62), fill=(*RED, 255)); d.line((150, 56, 150, 62), fill=(*RED, 255))
        if s.side == 'e': [spr(d, FISH, dict(p=(90, 100, 104), k=WHT, w=(150, 156, 156)), 6 + i % 4 * 13, 10 + i // 4 * 10) for i in range(16)]; d.line((4, 52, 60, 52), fill=c); tally(d, 104, 12, 43, (60, 52, 48), 7, 9, 5)
        if s.side == 'w': [d.arc((100 + i * 8, 20, 112 + i * 8, 32), 0, 180, fill=(*BLU, 255)) for i in range(5)]; tally(d, 8, 14, 23, (60, 52, 48))
        if s.side == 'f': spr(d, FISH, dict(p=(178, 90, 60), k=INK, w=OCH), 108, 14, True, 3)
    s.draw(f, .85, .3)


def w8(s):
    """The house without cocks: fresh lime over something with a comb, claw marks at the foot, bets rubbed out."""
    s.lime((196, 156, 128), .5); s.dado((94, 58, 44), 26, (150, 60, 44)); r = s.r
    def f(d):
        for _ in range(9 if s.side != 'f' else 4): x, y = r.uniform(4, 150), r.uniform(72, 90); [d.line((x + k * 3, y, x + k * 3 + 2, y + 6), fill=(*(222, 196, 164), 255)) for k in range(3)]
    s.draw(f, .7)
    if s.side == 'b':
        s.draw(lambda d: spr(d, COCK, dict(g=(70, 40, 34), r=RED, y=OCH, w=(120, 60, 40), k=WHT), 108, 8, True, 4), .9); s.mask(lambda x, y: (x > 100 + 2 * np.sin(y / 3)) & (x < 158) & (y > 4 + np.sin(x / 4)) & (y < 58 + 2 * np.sin(x / 5)), (232, 226, 212), .74)
    if s.side == 'w':
        s.draw(lambda d: (tally(d, 104, 12, 65, (110, 60, 46)), tally(d, 8, 10, 30, (110, 60, 46))), .8); s.mask(lambda x, y: (vn(x / 7, y / 3, 2, 8) > .5) & (y < 60), (196, 156, 128), .75)
    if s.side == 'e': s.stain(18, 66, 9, (112, 34, 26), .55); s.stain(36, 78, 5, (112, 34, 26), .5); s.draw(lambda d: [d.point((r.normal(24, 10), r.normal(66, 9)), fill=(*(112, 34, 26), 255)) for _ in range(40)], .7)


def w9(s):
    """Letters: the post road, as she supposes it to run."""
    s.lime((226, 208, 172), .3); s.dado((74, 92, 62), 30, (120, 84, 54)); c = (74, 52, 40); r = s.r
    def f(d):
        w = lambda x: 40 + 9 * math.sin(x / 17 + 'bwef'.index(s.side) * 1.4); dash(d, [(x, w(x)) for x in range(0, 160, 5)], RED, 4, 3, 2)
        if s.side == 'b': d.polygon(((8, 50), (15, 42), (22, 50)), outline=(*c, 255)); d.rectangle((10, 50, 20, 58), outline=(*c, 255)); [d.line((104 + i * 13, 58, 111 + i * 13, 44, 118 + i * 13, 58), fill=(*c, 255)) for i in range(4)]
        if s.side == 'e': [d.arc((6 + i * 9, 18 + j * 6, 15 + i * 9, 25 + j * 6), 180, 360, fill=(*BLU, 255)) for i in range(6) for j in range(3)]; d.polygon(((26, 14), (44, 14), (40, 19), (30, 19)), fill=(*c, 255)); d.line((35, 14, 35, 3), fill=(*c, 255)); d.polygon(((36, 4), (36, 12), (43, 12)), fill=(*WHT, 255), outline=(*c, 255)); d.arc((120, 16, 134, 30), 180, 60, fill=(*RED, 255), width=2); d.line((127, 32, 127, 36), fill=(*RED, 255), width=2); d.rectangle((126, 40, 128, 42), fill=(*RED, 255))
        if s.side == 'w': [(d.line((x, 60, x, 50), fill=(*GRN, 255)), d.ellipse((x - 4, 42, x + 4, 52), outline=(*GRN, 255))) for x in (12, 24, 34, 48)]; [d.line((104 + i * 8, 56, 106 + i * 8, 50, 108 + i * 8, 56), fill=(*GRN, 255)) for i in range(6)]
        if s.side == 'f': scribble(d, 104, 10, 46, 4, c, r); [d.ellipse((104 + i * 9, 60, 110 + i * 9, 64), outline=(*c, 255)) for i in range(5)]
        for _ in range(8): x, y = r.uniform(0, 158), r.uniform(4, 70); q = r.uniform(.5, 1.8); d.ellipse((x - q, y - q, x + q, y + q), fill=(*(40, 46, 78), 255))
    s.draw(f, .85, .25)


def w10(s):
    """Beeswax: the comb has begun to grow up the paint, and the bees agree with it."""
    s.lime((224, 184, 108), .35); s.dado((190, 128, 44), 28, None, 2.4); x, y = s.x, s.y
    R = 6.; q = (np.sqrt(3) / 3 * x - y / 3) / R; t = 2 / 3 * y / R; a, b, c = q, -q - t, t; ra, rb, rc = np.round(a), np.round(b), np.round(c); da, db, dc = np.abs(ra - a), np.abs(rb - b), np.abs(rc - c)
    ra2 = np.where((da > db) & (da > dc), -rb - rc, ra); rc2 = np.where((dc >= da) & (dc >= db), -ra - rb, rc); cx, cy = R * np.sqrt(3) * (ra2 + rc2 / 2), R * 1.5 * rc2; dx, dy = np.abs(x - cx), np.abs(y - cy)
    rim = np.maximum(dx, dx * .5 + dy * np.sqrt(3) / 2) > R * .72; g = h3(ra2, rc2, 3, s.seed % 41); on = cy > 58 - 34 * vn(cx / 23, 0 * cy, 2, s.seed % 41) + 12 * (g - .5)
    s.lay(on & rim, (150, 92, 26), .9); s.lay(on & ~rim & (g > .45), (236, 170, 52), .9); s.lay(on & ~rim & (g < .16), (112, 62, 20), .8)
    def f(d):
        for i in range(5): x0, y0 = s.r.uniform(8, 150), s.r.uniform(8, 32); dash(d, [(x0 - 3 - k, y0 + 2 + 4 * math.sin(k / 3.)) for k in range(0, 24, 2)], (120, 78, 30), 1, 2); spr(d, BEE, dict(w=WHT, y=OCH, k=INK), x0, y0)
    s.draw(f, .95, .1)


def w11(s):
    """The sea as he found it: ash-grey, foam, dirt; in front of it one ship standing in flowers.  Not finished: the front wall is still charcoal."""
    s.lime((178, 176, 164), .2, .2); x, y = s.x, s.y; hz = 44; k = 'bwef'.index(s.side) * 1.9
    if s.side == 'f':
        s.p[:] = 0; s.lime((198, 182, 152), .75); s.draw(lambda d: (d.line((100, hz, 160, hz), fill=(*SOOT, 255)), [d.line([(104 + i * 3, 56 + j * 9 + 2 * math.sin(i * .9 + j)) for i in range(18)], fill=(*SOOT, 255)) for j in range(4)], d.polygon(((8, 18), (30, 18), (26, 26), (12, 26)), outline=(*SOOT, 255))), .7); return
    s.lay(y < hz, np.stack([150 + 34 * (y / hz) + 10 * vn(x / 20, y / 5, 2, 7), 152 + 32 * (y / hz) + 10 * vn(x / 20, y / 5, 2, 7), 150 + 24 * (y / hz) + 8 * vn(x / 20, y / 5, 2, 7)], -1), 1); s.lay((y < hz - 4) & (vn(x / 26 + k, y / 7, 3, 8) > .6), (122, 122, 124), .5)
    dp = np.clip((y - hz) / 52, 0, 1); w = np.sin((y - hz) / (1.6 + 4.6 * dp) + 1.7 * vn(x / (9 + 10 * dp) + k, y / 9, 1, 3) + x / 70); s.lay(y >= hz, np.stack([92 + 20 * dp + 8 * w, 98 + 14 * dp + 8 * w, 98 + 4 * dp + 8 * w], -1), 1)
    s.lay((y >= hz) & (w > .86 - .25 * dp) & (vn(x / 7 + k * 3, y / 3, 4, 6) > .4), (206, 202, 186), .9); s.lay((y > 80 + 5 * np.sin(x / 17 + k)), (150, 134, 104), .92); e = 80 + 5 * np.sin(x / 17 + k); s.lay((y > e - 3) & (y < e + 1) & (h3(x // 2, y // 2, 1, 5) > .25), (222, 216, 198), .95)
    r = s.r
    def f(d):
        if s.side == 'b': [spr(d, BIRD, dict(k=(70, 70, 72)), a, b) for a, b in ((12, 14), (22, 10), (142, 20), (128, 13))]
        if s.side == 'e':                                                    # the ship in the jungle, left of the window
            d.rectangle((0, 58, 62, 96), fill=(*(64, 84, 52), 255)); hull = (112, 104, 92); d.polygon(((8, 50), (58, 44), (52, 70), (16, 72)), fill=(*hull, 255)); [d.line((10 + i, 54 + i * 4, 56 - i, 49 + i * 4), fill=(*(84, 78, 70), 255)) for i in range(5)]
            for a, h in ((20, 8), (34, 3), (47, 10)): d.line((a + 2, 50, a, h), fill=(*(92, 78, 62), 255), width=2); d.line((a - 8, h + 8, a + 9, h + 6), fill=(*(92, 78, 62), 255)); d.polygon(((a - 7, h + 9), (a + 8, h + 7), (a + 3, h + 22), (a - 3, h + 17)), fill=(*(196, 190, 170), 255))
            for _ in range(46): a, b = r.uniform(4, 58), r.uniform(6, 66); d.ellipse((a, b, a + 2, b + 2), fill=(*[(176, 98, 160), (226, 170, 196), (240, 226, 214), (208, 150, 60)][int(r.integers(4))], 255))
            for _ in range(60): a, b = r.uniform(0, 62), r.uniform(62, 95); d.line((a, b, a + r.uniform(-6, 6), b - r.uniform(4, 12)), fill=(*[(84, 112, 60), (58, 78, 48), (112, 134, 70)][int(r.integers(3))], 255))
        if s.side == 'w': d.polygon(((20, 62), (30, 60), (32, 64), (22, 66)), fill=(*(80, 60, 44), 255)); [d.point((r.uniform(0, 160), r.uniform(84, 94)), fill=(*(90, 74, 54), 255)) for _ in range(40)]
    s.draw(f, .95, .15)


def w12(s):
    """Flight school: sky to aim for, wings copied from hens, and the places where he met the wall."""
    s.lime((156, 188, 204), .32); [cloud(s, a, b, k) for a, b, k in ((18, 20, 1.), (112, 13, 1.1), (136, 40, .7), (40, 46, .6))]; s.dado((206, 192, 164), 18, None, 1.)
    c = (*(66, 62, 64), 255)
    def hit(a, b, q):
        d = np.hypot(s.x - a, s.y - b) + 5 * (vn(np.arctan2(s.y - b, s.x - a) * 3 + 9, 0 * s.x, 1, int(a)) - .5); m = d < q; cane = CANE * np.where(s.y % 5 < 1, .5, .95)[..., None]; s.lay_rgb((m * .97), np.broadcast_to(cane, (H_, W_, 3))); s.lay((d >= q) & (d < q + 2), (104, 78, 58), .9)
        s.draw(lambda D: [D.line((a + q * math.cos(t), b + q * math.sin(t), a + (q + l) * math.cos(t + .2), b + (q + l) * math.sin(t + .2)), fill=(*(74, 60, 52), 255)) for t, l in ((.3, 13), (1.2, 8), (2.2, 15), (3.3, 10), (4.4, 14), (5.4, 9))], .85, 0)
    def f(d):
        if s.side == 'b':
            for k in range(7): d.line((92, 36, 92 + 30 * math.cos(-.2 - k * .16), 36 - 24 * math.sin(.15 + k * .19)), fill=c); d.line((88, 36, 88 - 30 * math.cos(-.2 - k * .16), 36 - 24 * math.sin(.15 + k * .19)), fill=c)
            d.line((90, 28, 90, 48), fill=c, width=2); d.line((60, 52, 122, 52), fill=(*RED, 255)); d.line((60, 50, 60, 54), fill=(*RED, 255)); d.line((122, 50, 122, 54), fill=(*RED, 255))
        if s.side == 'e': spr(d, COCK, dict(g=(66, 62, 64), r=(66, 62, 64), y=(66, 62, 64)), 108, 14, False, 3); d.line((112, 10, 128, 4), fill=(*RED, 255)); d.line((128, 4, 124, 3), fill=(*RED, 255)); d.line((128, 4, 126, 8), fill=(*RED, 255))
        if s.side == 'f': dash(d, [(150, 20), (136, 12), (122, 16), (112, 34), (106, 70), (104, 88)], RED, 3, 2)
    s.draw(f, .85)
    if s.side == 'w': hit(26, 34, 9); hit(118, 52, 6)
    if s.side == 'e': hit(30, 44, 7)
    if s.side == 'b': hit(26, 58, 8)


def w13(s):
    """Carpenter: bare mud, chalk drawings with measures, and the outline of every tool that has to come home."""
    s.lime((186, 158, 122), .8); c = (*CHALK, 255)
    def f(d):
        if s.side == 'b':
            d.rectangle((26, 24, 48, 58), outline=c); d.polygon(((22, 24), (37, 12), (52, 24)), outline=c); d.ellipse((30, 28, 44, 42), outline=c); [d.line((29 + i * 4, 46, 29 + i * 4, 56), fill=c) for i in range(5)]; d.line((18, 24, 18, 58), fill=(*(226, 120, 86), 255)); d.line((16, 24, 20, 24), fill=(*(226, 120, 86), 255)); d.line((16, 58, 20, 58), fill=(*(226, 120, 86), 255)); d.line((26, 63, 48, 63), fill=(*(226, 120, 86), 255)); scribble(d, 4, 70, 40, 2, CHALK, s.r)
            [d.line((92 + i * 7, 16, 92 + i * 7, 16 + (12 if i % 5 else 18)), fill=c) for i in range(9)]
        if s.side == 'f': d.line((108, 14, 108, 60), fill=c, width=2); d.arc((104, 8, 124, 22), 180, 330, fill=c, width=2); d.rectangle((130, 20, 136, 26), outline=c); d.line((133, 26, 133, 62), fill=c, width=2); d.polygon(((144, 16), (152, 16), (150, 48), (146, 48)), outline=c); d.line((148, 48, 148, 62), fill=c)
        if s.side == 'w': tally(d, 104, 12, 19, CHALK); [d.ellipse((8 + i * 13, 14, 18 + i * 13, 24), outline=c) for i in range(4)]; [d.line((13 + i * 13, 19, 13 + i * 13 + int(4 * math.cos(i)), 19 - int(4 * math.sin(i + .5))), fill=c) for i in range(4)]
    s.draw(f, .85)


def w14(s):
    """Pilar Ternera: the pack she knows by heart, painted large, because the light is bad."""
    s.lime((172, 82, 52), .28); s.dado((112, 40, 36), 34, (214, 164, 72)); G = (224, 176, 82)
    def card(d, x, y, k):
        d.rectangle((x, y, x + 19, y + 31), fill=(*(232, 214, 176), 255), outline=(*INK, 255)); d.rectangle((x + 2, y + 2, x + 17, y + 29), outline=(*RED, 255)); a, b = x + 9.5, y + 15
        if k == 0: sun(d, a, b, 3, OCH, 8, 1)
        if k == 1: d.ellipse((a - 5, b - 6, a + 5, b + 6), fill=(*BLU, 255)); d.ellipse((a - 1, b - 6, a + 8, b + 6), fill=(*(232, 214, 176), 255))
        if k == 2: spr(d, HEART, dict(r=RED), a - 3, b - 4); d.line((a - 6, b + 7, a + 6, b - 8), fill=(*INK, 255))
        if k == 3: d.polygon(((a - 5, b - 6), (a + 5, b - 6), (a + 2, b + 1), (a - 2, b + 1)), fill=(*OCH, 255), outline=(*INK, 255)); d.line((a, b + 1, a, b + 6), fill=(*INK, 255)); d.line((a - 3, b + 6, a + 3, b + 6), fill=(*INK, 255))
        if k == 4: d.line((a, b - 9, a, b + 9), fill=(*BLU, 255), width=2); d.line((a - 4, b + 4, a + 4, b + 4), fill=(*OCH, 255), width=2)
        if k == 5: spr(d, HAND, dict(h=(176, 110, 74)), a - 4, b - 5); d.point((a, b), fill=(*INK, 255)); d.point((a - 1, b), fill=(*WHT, 255))
        if k == 6: [spr(d, STAR, dict(s=OCH), a - 6 + i * 6, b - 7 + i % 2 * 7) for i in range(2)]; d.line((a - 5, b + 9, a + 5, b + 9), fill=(*GRN, 255))
    def f(d):
        n = 'bwef'.index(s.side)
        for i, x in enumerate((6, 34, 108, 136) if s.side != 'b' else (6, 40, 100, 134)):
            if s.side == 'f' and x < 64: continue
            card(d, x, (14 if s.side != 'b' else 29) + i % 2 * 2, (i + n * 2) % 7)
        for i in range(11): x = 3 + i * 15; spr(d, STAR, dict(s=G), x, 5 if i % 2 else 2)
        [d.ellipse((4 + i * 10, 70, 7 + i * 10, 73), fill=(*G, 255)) for i in range(16)]
    s.draw(f, .93, .2)


def w15(s):
    """Kept for the first: three coats of lime, a wreath with no name in it."""
    s.lime((236, 232, 224), .14); g = (164, 176, 158)
    def f(d):
        for i in range(27): x = i * 6; d.line((x, 12 + 2 * math.sin(i * .9), x + 6, 12 + 2 * math.sin((i + 1) * .9)), fill=(*g, 255)); i % 2 and d.ellipse((x - 1, 13, x + 2, 15), fill=(*g, 255)); i % 4 == 0 and flower(d, x + 2, 11, 1.8, (250, 248, 244), (222, 200, 140))
        if s.side == 'b':
            for i in range(30): a = i * 2 * math.pi / 30; x, y = 80 + 23 * math.cos(a), 42 + 16 * math.sin(a); d.ellipse((x - 2, y - 1, x + 2, y + 1), fill=(*[g, (134, 150, 128)][i % 2], 255)); i % 5 == 0 and flower(d, x, y, 2.2, (252, 250, 246), (226, 198, 120))
        d.line((0, 80, 160, 80), fill=(*(196, 190, 180), 255))
    s.draw(f, .85, .15); s.mask(lambda x, y: y > 81, (198, 192, 184), .5)


def w16(s):
    """Seamstress: walls printed like calico with half a potato; the pattern pieces of the one size drawn over it."""
    s.lime((232, 216, 188), .3); s.dado((112, 146, 162), 30, (170, 82, 66)); c = (92, 70, 62)
    def f(d):
        for j in range(5):
            for i in range(14): x, y = 6 + i * 12 + j % 2 * 6, 7 + j * 12; flower(d, x, y, 1.8, [(190, 92, 80), (102, 132, 160)][(i + j) % 2]); d.point((x + 2, y + 4), fill=(*GRN, 255)); d.point((x + 3, y + 5), fill=(*GRN, 255))
        dash(d, [(0, 70), (160, 70)], WHT, 4, 3)
        if s.side == 'e': dash(d, [(106, 14), (126, 10), (130, 20), (146, 24), (142, 58), (108, 58), (106, 14)], c, 3, 2); d.line((124, 24, 124, 50), fill=(*c, 255)); d.line((124, 24, 121, 29), fill=(*c, 255)); d.line((124, 24, 127, 29), fill=(*c, 255))
        if s.side == 'f': dash(d, [(104, 12), (150, 12), (142, 56), (112, 56), (104, 12)], c, 3, 2)
        if s.side == 'w': [d.line((104, 8 + i * 5, 107 + (i % 5 == 0) * 4, 8 + i * 5), fill=(*c, 255)) for i in range(12)]; d.line((104, 8, 104, 63), fill=(*c, 255))
    s.draw(f, .85, .2)


def w17(s):
    """Two years of cards in chalk."""
    s.lime((104, 116, 78), .38); s.dado((98, 68, 48), 32, (176, 138, 66)); r = np.random.default_rng(s.seed)
    def f(d):
        for i, x in enumerate((6, 108) if s.side != 'f' else (106,)):
            for k in range(3): y = 8 + k * 18; d.line((x - 2, y - 3, x + 46, y - 3), fill=(*CHALK, 255)) if k else None; tally(d, x, y, int(r.integers(22, 48)), CHALK, 6, 8, 5)
        if s.side == 'b': tally(d, 60, 30, 25, CHALK, 6, 8, 5); d.ellipse((66, 8, 94, 26), outline=(*CHALK, 255)); d.point((75, 15), fill=(*CHALK, 255)); d.point((85, 15), fill=(*CHALK, 255)); d.arc((73, 16, 87, 27), 200, 340, fill=(*CHALK, 255))         # the loser, from life
        for i, x in enumerate(range(6, 156, 25)): spr(d, HEART, dict(r=[RED, (40, 36, 34)][i % 2]), x, 74)
    s.draw(f, .85, .4)


def w18(s):
    """Weaver: when the loom was full she went on along the walls."""
    s.lime((228, 212, 180), .3); s.dado((142, 52, 42), 26, None); kanasu(s, 40, 25, ((228, 212, 180), (158, 46, 38), (46, 36, 34)), 0); kanasu(s, 12, 13, ((208, 150, 52), (46, 36, 34), (158, 46, 38)), 1); kanasu(s, 74, 9, ((142, 52, 42), (226, 176, 74)), 2)


def w19(s):
    """The guest: a house still in its mud; chalk guesses at who he was."""
    s.lime((170, 142, 110), .95, .3); c = (*CHALK, 255); s.soot(20 if s.side == 'e' else 140, 40, 18, .3)
    if s.side == 'b': s.stain(80, 60, 34, (138, 66, 34), .5); s.stain(80, 84, 40, (120, 56, 30), .4)
    def f(d):
        if s.side == 'b':
            for x, k in ((22, 0), (136, 1)):
                d.ellipse((x - 5, 14, x + 5, 25), outline=c); d.line((x - 5, 19, x + 5, 19), fill=c); d.rectangle((x - 7, 26, x + 7, 44), outline=c); d.line((x - 4, 45, x - 5, 62), fill=c, width=2); d.line((x + 4, 45, x + 5, 62), fill=c, width=2); d.line((x + (12 if k else -12), 14, x + (12 if k else -12), 56), fill=c); d.line((x + (7 if k else -7), 30, x + (12 if k else -12), 36), fill=c)
            d.arc((52, 8, 60, 16), 180, 60, fill=(*(232, 126, 84), 255)); d.line((57, 17, 57, 20), fill=(*(232, 126, 84), 255)); d.point((57, 22), fill=(*(232, 126, 84), 255))
        if s.side == 'w': d.polygon(((104, 44), (150, 40), (142, 56), (110, 57)), outline=c); [d.line((x, 44, x, 18), fill=c) for x in (116, 128, 139)]; [d.polygon(((x + 1, 20), (x + 1, 34), (x + 9, 32)), outline=c) for x in (116, 128, 139)]; [d.arc((100 + i * 8, 56, 108 + i * 8, 62), 0, 180, fill=c) for i in range(7)]
        if s.side == 'e': tally(d, 108, 14, 9, CHALK); d.line((108, 40, 150, 40), fill=c); d.polygon(((150, 40), (143, 36), (143, 44)), fill=c); d.line((114, 34, 114, 46), fill=c)
    s.draw(f, .8, .45)


def w20(s):
    """Nobody has slept: the whole wall is writing, and the same cow, so as not to lose her."""
    s.lime((230, 224, 206), .34); c = (62, 56, 60); r = s.r; s.dado((176, 160, 138), 20, None)
    def f(d):
        n = 'bwef'.index(s.side); x0 = 104 if s.side == 'f' else 4
        for j in range(2):
            for i in range(5):
                x, y = x0 + i * 31, 5 + j * 25
                if s.side != 'b' and (58 < x + 28 and x < 98) or x > 132: continue
                if (i + j + n) % 4 == 3: spr(d, SHEEP, dict(w=(196, 190, 178), k=(70, 62, 60)), x + 4, y + 7, False, 2)
                else: spr(d, COW, dict(w=(172, 104, 68), k=(60, 40, 34), p=(224, 160, 140)), x, y + 1, False, 2)
                d.line((x + 24, y + 21, x + 26, y + 23, x + 30, y + 17), fill=(150, 60, 50, 255))                                       # seen today
        for x in ((4, 104) if s.side != 'f' else (104,)): scribble(d, x, 56, 50, 4, c, r, 5)
        tally(d, x0, 78, 45, (150, 60, 50), 6, 8, 12)
    s.draw(f, .85, .3)


ROOMS = {k: globals()[f'w{k}'] for k in range(1, 21)}


def build(names=None):
    """Writes the eighty walls: one texture and one flat model each, 5 x 3 m when shown at scale 2."""
    for n in names or ROOMS:
        for i, side in enumerate('bwef'):
            s = Wall(side, n * 7 + i * 31, n in (15, 11)); ROOMS[n](s); nm = f'vil_wall_{n}_{side}'; rp.texture('item/' + nm, s.finish())
            rp.model(nm, [{'from': [-12, -4, 8], 'to': [28, 20, 8], 'faces': {'south': {'uv': [0, 0, 16, 16], 'texture': '#0'}}}], {'0': 'item/' + nm}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})


def hang(c, n):
    """Puts the four walls of house n up, a finger before the mud."""
    e = .012
    for side, x, z, yaw in (('b', .5, -5 + e, 0), ('w', -2 + e, -2.5, 270), ('e', 3 - e, -2.5, 90), ('f', .5, -e, 180)): c.prop(x, 2.5, z, f'vil_wall_{n}_{side}', 2, yaw, extra='{view_range:.7f}')
