"""Wallpapers, pressed ceilings and woven rugs of the banana company's town (zone_company only).

    paper(f, W, D, H, 'banana')      # every free stretch of wall of a room: skirting, dado, chair rail, printed paper, border
    ceiling(f, W, D, H, 'tin')       # one plate under the boards, between the beams
    rug(f, x0, z0, x1, z1, 'red', 'white', 'blue')
    light_up(w)                      # at the very end of the build: gives every sheet the light that really falls on it

All three are single item displays, so a papered wall costs one entity however long it is. Pictures have 32 pixels to the metre and repeat every 3 m.
"""
import math

import numpy as np

from . import blocks as bl
from . import nbt, props_b as pb, render, rp
from .props_b import RAMP, noise, rgba, sprite

N = 96                                                                              # one repeat: 3 m
DONE = set()                                                                        # models written by this process


# ================================================================== small painter's tools (all pictures repeat sideways)
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)


def grid(h): y, x = np.mgrid[0:h, 0:N]; return x.astype(float), y.astype(float)


def wob(x, y, s=1., k=0., n=N):
    """Noise that joins up at the left and right edge."""
    a = 2 * math.pi * x / n; r = n / 2 / math.pi; return noise(np.cos(a) * r / (6 * s) + 40 + k, np.sin(a) * r / (6 * s) + 40, y / (6 * s) + k * 3.1)


def ground(h, c, amp=5, k=0.):
    x, y = grid(h); v = wob(x, y, 2., k) * amp + wob(x, y, .35, k + 7) * amp * .5; return np.clip(hx(c) + v[..., None], 0, 255)


def lay(i, m, c, a=1.): i[m] = i[m] * (1 - a) + hx(c) * a; return i


def stamp(i, s, x, y):
    """Sprite with alpha at (x, y), wrapped sideways."""
    h, w = s.shape[:2]
    for r in range(h):
        q = int(y) + r
        if 0 <= q < i.shape[0]:
            xs = (int(x) + np.arange(w)) % i.shape[1]; m = s[r, :, 3] > 0; i[q, xs[m]] = s[r, m, :3]
    return i


def blade(i, x0, y0, ang, L, wd, bend, cols, rib='d9e29a', step=5, notch=0.):
    """Long leaf with a midrib and slanting veins: (x0, y0) = its stem end, ang in degrees (0 right, 90 down). cols: dark, middle, light."""
    x, y = grid(i.shape[0]); a = math.radians(ang)
    for o in (-N, 0, N):
        dx, dy = x + .5 - x0 - o, y + .5 - y0; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a) - bend * u * u / L; t = u / L
        hw = wd * np.where((t > 0) & (t < 1), np.sin(np.pi * np.clip(t, 0, 1) ** .72) ** .75, 0); vein = ((u * 1.05 - np.abs(v) * .9) % step) < 1
        inn = (np.abs(v) < hw) & ~((notch > 0) & vein & (np.abs(v) > hw * (1 - notch)))
        lay(i, inn, cols[1]); lay(i, inn & (v < 0), cols[2], .75); lay(i, inn & vein, cols[0], .55); lay(i, inn & (np.abs(v) > hw - 1), cols[0]); lay(i, inn & (np.abs(v) < .8), rib); lay(i, (np.abs(v) < .8) & (t > -.16) & (t <= 0), cols[0])
    return i


def wood(h, w, ramp='walnut', k=0., lift=0, along='y'):
    x, y = np.mgrid[0:h, 0:w][::-1].astype(float); a, b = (y, x) if along == 'y' else (x, y); n = noise(a / 11, b * 1.1, k) * 1.3 + noise(a / 5, b * 2.3, k + 9) * .6
    r = RAMP[ramp]; return r[np.clip(np.rint(3 + lift + n - 1.1 * (noise(a / 15, b * 1.7, k + 21) > .62)), 0, len(r) - 1).astype(int)][..., :3].astype(float)


def panels(i, y0, y1, w, face, lo, hi, gap=4, gilt=None, deep=1):
    """Row of framed panels between the picture rows y0 and y1: raised border, light from above left."""
    x, y = grid(i.shape[0]); u = x % w; band = (y >= y0) & (y < y1)
    for k in range(3):
        a, b = gap + k, w - 1 - gap - k; t, d = y0 + gap + k, y1 - 1 - gap - k; inn = band & (u >= a) & (u <= b) & (y >= t) & (y <= d)
        if k == 1 and gilt: lay(i, inn & ((u == a) | (u == b) | (y == t) | (y == d)), gilt); continue
        lay(i, inn & ((u == a) | (y == t)), lo if deep else hi); lay(i, inn & ((u == b) | (y == d)), hi if deep else lo)
    if face is not None: a = gap + 3; lay(i, band & (u >= a) & (u <= w - 1 - a) & (y >= y0 + a) & (y <= y1 - 1 - a), face, .55)
    return i


# ================================================================== motifs
_P = {'.': None}
ROSE = sprite(['..aab..', '.abbca.', 'abccbba', 'bcaacbb', 'abbccba', '.abbba.', '.gg.gg.', 'gGg.gGg', '...g...'], {'a': 'b4566a', 'b': 'd98292', 'c': 'f3bcc2', 'g': '5f8a57', 'G': '7fa86f'})
BUD = sprite(['.a.', 'aba', '.g.', 'gg.', '.g.'], {'a': 'c9687c', 'b': 'eeb0ba', 'g': '6a9460'})
FLEUR = sprite(['...a...', '..aba..', '..aba..', 'a..a..a', 'ba.a.ab', '.baaab.', '..bab..', '...a...', '..aaa..'], {'a': 'c9a24a', 'b': 'ecd28a'})
STAR = sprite(['....a....', '....a....', '...aba...', 'aabbbbbaa', '.abbcbba.', '..abbba..', '..ab.ba..', '.aa...aa.', '.a.....a.'], {'a': 'c8983a', 'b': 'f0cd6a', 'c': 'fff3c4'})
FLY = sprite(['aa...aa', 'abb.bba', '.abkba.', '..bkb..', '.abkba.', '.aa.aa.'], {'a': 'a8741c', 'b': 'f0c440', 'k': '3a2616'})
FLY2 = sprite(['aa...aa', 'abb.bba', '.abkba.', '..bkb..', '.abkba.', '.aa.aa.'], {'a': '2f5f86', 'b': '6fb0cf', 'k': '2a1c14'})
FLY3 = sprite(['aa...aa', 'abb.bba', '.abkba.', '..bkb..', '.abkba.', '.aa.aa.'], {'a': '8a3426', 'b': 'e07a4a', 'k': '2a1c14'})
PALM = sprite(['...bb..bbb....', '.bbbabbbabbb..', 'bbabbbabbbabb.', 'b.bbbbabbb..b.', '..bb.bab.bb...', '..b..bab..b...', '.....ba.......', '.....ba.......', '....ba........', '....ba........', '....ba........', '...bba........',
               '..aabbaaaa....', 'aaaaaaaaaaaaaa'], {'a': '7f9cc0', 'b': '3f639a'})
SHIP = sprite(['......b.........', '......ba...b....', '.....bba...ba...', '....bbbaa.bba...', '....bbbba.bbaa..', '...bbbbba.bbba..', '......b....b....', '.bbbbbbbbbbbbbbb', '..babababababbb.', '...bbbbbbbbbbb..', 'aa.aaa.aaaa.aaaa', '..aa..aaa..aaa..'], {'a': '7f9cc0', 'b': '3f639a'})
HUT = sprite(['......aa......', '.....abba.....', '....abbbba....', '..aabbbbbbaa..', '.abbbbbbbbbba.', 'abbbbbbbbbbbba', '..b.abab.bab..', '..b.abab.bab..', '..b.abab.bab..', 'aaaaaaaaaaaaaa'], {'a': '7f9cc0', 'b': '3f639a'})
BIRD = sprite(['.....bbb.', '....bbabb', '...bbb.b.', '..bbb....', '.bbbb....', 'bbbbba...', '..bb.....', '..a.a....', 'aaaaaaaa.'], {'a': '7f9cc0', 'b': '3f639a'})
LOCO = sprite(['................', '..rr.........y..', '.kkkk...k...yy..', '.kwwk..kkk..kk..', '.kwwk.k...k.kk..', '.kkkkkkkkkkkkkk.', '.rrrrrrrrrrrrrr.', '.kkkkkkkkkkkkkkk', '..kk..kkk.kkk...', '..kk..kkk.kkk...'], {'k': '2c3a36', 'r': 'a8432e', 'w': 'f2e6bf', 'y': '8d9a92'})
CAR_ = sprite(['............', '.gygygygygy.', '.yyyyyyyyyy.', '.yyyyyyyyyy.', 'kkkkkkkkkkkk', '..kk....kk..', '..kk....kk..'], {'g': '5f8f4a', 'y': 'd9b23c', 'k': '2c3a36'})
BALL = sprite(['...rwr...', '..rwrwr..', '.rwrwrwr.', 'rwrwrwrwr', 'rwrwrwrwr', '.rwrwrwr.', '..rwrwr..', '...b.b...', '...b.b...', '....t....', '...ttt...'], {'r': 'cf5146', 'w': 'f8efdc', 'b': '9a8f86', 't': '8a5a34'})
CLOUD = sprite(['.....www......', '..wwwwwwww....', '.wwwwwwwwwww..', 'wwwwwwwwwwwwww', '.sswwssswwss..'], {'w': 'ffffff', 's': 'd3e3ec'})
UMB = sprite(['....k....', '..aabaa..', '.aababaa.', 'aababbaba', 'a..a.a..a', '....k....', '....k....', '..k.k....', '...k.....'], {'a': '2f5d86', 'b': '6ea6c4', 'k': '4b3527'})
FERN = sprite(['....g....', '...ggg...', '.g..g..g.', '..g.G.g..', '...gGg...', 'g...G...g', '.gg.G.gg.', '...gGg...', '.g..G..g.', '..ggGgg..', '....G....', '..g.G.g..', '...gGg...', '....G....', '....G....'], {'g': '5b8a56', 'G': '3d6340'})
FLOWER = sprite(['..p..', '.ppp.', 'ppppp', 'ypppy', '.ppp.', '..p..', '..g..', '.gg..', '..gg.', '..g..'], {'p': '7d3f68', 'y': 'd9b23c', 'g': '4f7a4a'})
FRUIT = sprite(['..kk....', '..kyy...', '.yyyyy..', 'yyoyyoy.', 'yoyyoyyy', '.oyyoyoy', '..yoyyoy', '...oyyo.'], {'y': 'e3bf3e', 'o': 'b98a22', 'k': '4b5a2a'})
FISH_ = sprite(['..aa.....', '.abba...a', 'abkbbaaba', 'abbbbbbba', '.abbbaa.a', '..aa.....'], {'a': '1f6276', 'b': '5fb0bd', 'k': '0f2a34'})
ABC = 'A B C D E F'


# ================================================================== papers: each returns the picture (h rows) without skirting and rails
def p_damask(c, m, m2):
    def fn(h):
        i = ground(h, c, 4, 1); x, y = grid(h); b = np.floor(x / 16) % 2; u = np.abs(x % 16 - 7.5) / 8; v = np.abs((y + 16 * b) % 32 - 15.5) / 16; r = u ** 1.15 + v ** 1.5
        lay(i, (r < .86) & (r > .66), m); lay(i, (r < .5) & ~((u < .14) & (v < .3)), m); lay(i, (r < .26) & (r > .12), m2); lay(i, (u < .12) & (v > .5), m); lay(i, (r > 1.02) & (r < 1.12), m2, .6); return i
    return fn


def p_banana(h):
    i = ground(h, 'efe6cb', 4, 2); G = ('23492c', '3f7a3e', '6fa650'); D = ('173a2c', '2b5f3f', '3f7f52'); L = ('5c8a35', '8cb34a', 'bdd36a')
    for x0, y0, a, l, w, b, c in ((6, -6, 62, 54, 9, .1, D), (58, -8, 118, 58, 9, -.1, D), (30, 28, 20, 48, 8, .16, D), (86, 40, 160, 50, 8, -.14, D), (4, 62, 48, 46, 8, .1, D), (52, 60, 130, 46, 8, -.12, D), (24, 96, -60, 40, 7, .1, D), (74, 98, -118, 42, 7, -.1, D),
                                  (18, -4, 100, 48, 8.5, .14, G), (70, 2, 74, 50, 9, -.14, G), (44, 22, 148, 46, 8, .16, G), (92, 30, 40, 50, 8.5, .12, G), (12, 50, 112, 48, 8.5, -.12, G), (62, 52, 60, 48, 8, .14, G), (34, 84, -28, 44, 7.5, -.14, G), (90, 88, -140, 44, 7.5, .14, G),
                                  (38, 4, 56, 36, 6, .2, L), (84, 60, 150, 36, 6, -.2, L), (4, 26, 24, 34, 5.5, -.2, L)):
        blade(i, x0, y0, a, l, w, b, c, notch=.35)
        if h > N: blade(i, x0 + 20, y0 + 92, a, l, w, b, c, notch=.35)
    for x, y in ((26, 40), (76, 78), (52, 12), (6, 88)): stamp(i, FRUIT, x, y); stamp(i, FLOWER, x + 1, y + 8)
    return i


def p_stripe(a, b, s=12, bud=None, gap=36):
    def fn(h):
        i = ground(h, a, 3, 3); x, y = grid(h); u = x % s; lay(i, u < s / 2, b, .85); lay(i, (u == 0) | (u == s // 2 - 1), a, .8); lay(i, u == s // 2 + 2, b, .45)
        if bud is not None:
            for r in range(h // gap + 1):
                for q in range(N // (2 * s)): stamp(i, bud, q * 2 * s + s // 2 + (s - bud.shape[1]) // 2 + s * (r % 2), r * gap + 4)
        return i
    return fn


def p_toile(c='f1ead6', a=None, b=None):
    """Little scenes of the coast in one ink: palm, ship, heron, hut."""
    def ink(s):
        if a is None: return s
        t = s.copy(); m = s[..., 3] > 0; k = s[..., 0] > 100; t[m & k, :3] = hx(a); t[m & ~k, :3] = hx(b); return t
    def fn(h):
        i = ground(h, c, 3, 4)
        for r in range(h // 24 + 1):
            for q in range(4): s = ink((PALM, SHIP, BIRD, HUT)[(q + r * 3) % 4]); stamp(i, s, q * 24 + 4 + 12 * (r % 2), r * 24 + 18 - s.shape[0])
        return i
    return fn


def p_boiserie(face='f0e8d2', field='e2d6b8', gilt='cda44e', w=48):
    def fn(h):
        i = ground(h, face, 2, 5); panels(i, 2, h - 34, w, field, 'b9ab88', 'fffaea', 4, gilt); panels(i, h - 32, h - 4, w, field, 'b9ab88', 'fffaea', 4, gilt); x, y = grid(h); u = np.abs(x % w - (w - 1) / 2)
        for cy, s in ((h - 48, 1), (14, -1)): v = (y - cy) * s; lay(i, (np.hypot(u / 1.5, v) < 6) & (np.hypot(u / 1.5, v) > 4.6) & (v > -2), gilt); lay(i, (u + np.abs(v)) < 3, gilt); lay(i, (np.abs(u - 11) < 2) & (np.abs(v - 2) < 1), gilt)
        return i
    return fn


def p_oak(ramp='walnut', w=32, gilt=None):
    def fn(h):
        i = np.concatenate([wood(h, 32, ramp, 3 * k) for k in range(3)], 1); x, y = grid(h); r = RAMP[ramp]; lo, hi = ('%02x%02x%02x' % tuple(int(v) for v in r[q][:3]) for q in (1, 5)); f = '%02x%02x%02x' % tuple(int(v) for v in r[3][:3])
        lay(i, (x % w == 0), lo); lay(i, (x % w == 1), hi, .5); panels(i, 0, h - 36, w, None, lo, hi, 4, gilt); panels(i, h - 34, h - 4, w, None, lo, hi, 4, gilt); return i
    return fn


def p_fleur(c, s=FLEUR, step=24):
    def fn(h):
        i = ground(h, c, 4, 6)
        for r in range(h // (step // 2) + 1):
            for q in range(N // step): stamp(i, s, q * step + (step // 2) * (r % 2) + 3, r * step // 2 + 2)
        return i
    return fn


def p_tiles(c='f3f1e8', band='3f7f8f', s=8, sprite_=None, dado=None):
    def fn(h):
        x, y = grid(h); r = np.floor(y / s); u = (x + (s if dado is None else s / 2) * (r % 2) * (dado is None)) % (2 * s if dado is None else s); i = ground(h, c, 3, 8); q = np.floor((x + s * (r % 2)) / (2 * s)) if dado is None else np.floor(x / s)
        v = np.sin(q * 12.9898 + r * 78.233) * 43758.5453; i += ((v - np.floor(v)) * 12 - 6)[..., None]
        if dado: lay(i, (y > h - 40) & ((q + r) % 2 == 0), dado); lay(i, y > h - 8, dado)
        lay(i, (y % s == 0) | (u == 0), 'cfcabb'); lay(i, (y % s == 1) | (u == 1), 'ffffff', .5)
        b = h - 48; lay(i, (y >= b) & (y < b + 8), band); lay(i, (y == b) | (y == b + 7), 'ffffff', .4)
        if sprite_ is not None: [stamp(i, sprite_, k * 16 + 3, b + 1) for k in range(6)]
        else: lay(i, (y >= b + 2) & (y < b + 6) & ((x + y) % 8 < 3), 'f0e6c8')
        return i
    return fn


def p_butterfly(h):
    i = ground(h, 'eee3b8', 3, 9); x, y = grid(h); d = 24; a, b = (x + y) % d, (x - y) % d; lay(i, (a < 1) | (b < 1), '9db06a'); lay(i, ((a < 3) | (a > d - 3)) & ((b < 3) | (b > d - 3)) & ((x * 3 + y * 5) % 7 < 3), '7c9a56')
    for r in range(h // 12 + 1):
        for q in range(4): stamp(i, (FLY, FLY2, FLY, FLY3)[(q + r) % 4], q * 24 + 12 * (r % 2) + 9, r * 12 - 3 + 9 - 3)
    return i


def p_waves(a, b, c):
    def fn(h):
        i = ground(h, a, 2, 10); x, y = grid(h); R = 12
        for r in range(-1, h // 6 + 3):
            cy = r * 6 + 6; ox = 12 * (r % 2)
            for q in range(-1, 5):
                d = np.hypot((x - (q * 24 + ox) + 48) % N - 48, y - cy); m = d < R; lay(i, m, a); lay(i, m & (d > R - 1), b); lay(i, m & (d < R - 3) & (d > R - 5), c); lay(i, m & (d < R - 7) & (d > R - 9), b, .8)
        return i
    return fn


def p_blueprint(h):
    i = ground(h, '27507c', 4, 11); x, y = grid(h); lay(i, (x % 8 == 0) | (y % 8 == 0), '3f6a96', .6); lay(i, (x % 48 == 0) | (y % 48 == 3), 'dfe9f2', .5); W = 'e6eef5'
    for cx, cy, r in ((14, h - 58, 9), (34, h - 58, 9), (66, 24, 14), (66, 24, 4), (14, h - 58, 2), (34, h - 58, 2)): lay(i, np.abs(np.hypot(x - cx, y - cy) - r) < .6, W); lay(i, (np.abs(x - cx) < .6) & (np.abs(y - cy) < r) | (np.abs(y - cy) < .6) & (np.abs(x - cx) < r), W, .5)
    def rect(a, b, c, d): lay(i, (x >= a) & (x <= c) & (y >= b) & (y <= d) & ((x == a) | (x == c) | (y == b) | (y == d)), W)
    rect(4, h - 82, 44, h - 67); rect(8, h - 90, 14, h - 82); rect(30, h - 94, 44, h - 82); rect(56, h - 60, 92, h - 44); rect(60, h - 56, 88, h - 48); lay(i, (np.abs(y - 42) < .6) & (x > 50) & (x < 82) & (x % 3 > 0), W)
    for q, k in enumerate((56, 60, 63, 70, 74, 80)): lay(i, (x >= k) & (x < k + 3) & (y >= h - 40) & (y < h - 38 + q % 2), W)
    return i


def p_railway(h):
    i = ground(h, '35564f', 3, 12); x, y = grid(h); lay(i, x % 6 == 0, '4d7168'); b = 6; lay(i, (y >= b) & (y < b + 16), 'e9dfbf'); lay(i, (y == b) | (y == b + 15), 'c9a24a'); lay(i, (y == b + 13), '4a4034'); stamp(i, LOCO, 72, b + 3); [stamp(i, CAR_, k * 13 + 6, b + 6) for k in range(5)]; return i


def p_botanical(h):
    i = ground(h, 'dfe6c9', 3, 13); x, y = grid(h)
    for r in range(h // 32 + 1):
        for q in range(4):
            a, b = q * 24 + 12 * (r % 2), r * 32; u = (x - a) % N; m = (u >= 2) & (u <= 21) & (y >= b + 2) & (y <= b + 28); lay(i, m, 'f1eed8'); lay(i, m & ((u == 2) | (u == 21) | (y == b + 2) | (y == b + 28)), '8a9a68'); s = (FERN, FLOWER, FRUIT, FERN)[(q + 2 * r) % 4]; stamp(i, s, a + 12 - s.shape[1] // 2, b + 13 - s.shape[0] // 2)
            lay(i, (u >= 6) & (u <= 17) & (y == b + 25) & (x % 4 > 0), '7c7a5c')
    return i


def p_clerks(h):
    i = p_stripe('d9bd86', 'c49a5c', 16)(h); x, y = grid(h); lay(i, wob(x, y, 3, 5) > .45, 'b98d50', .3); m = (np.hypot(x - 70, y - 20) < 9 + 3 * wob(x, y, .5, 3)); lay(i, m, 'cdbfa4'); lay(i, m & (np.hypot(x - 70, y - 20) > 8), '8f7748', .7); return i


def p_school(h):
    i = ground(h, 'f3e6a4', 3, 14); x, y = grid(h); b = 8; lay(i, (y >= b) & (y < b + 18), 'fbf6e2'); lay(i, (y == b) | (y == b + 17), 'b0563a'); q = pb.canvas(N, 18)
    for k, ch in enumerate('ABCDEF'): pb.write(q, k * 16 + 4, 2, ch, ('b0563a', '2f6f6a', 'c08a1e')[k % 3], 'timesbd.ttf', 14)
    stamp(i, q, 0, b); W = 'f4f1e4'; d = h - 32; lay(i, y >= d, '3f6e5a')
    def circ(cx, cy, r): lay(i, np.abs(np.hypot(x - cx, y - cy) - r) < .6, W)
    circ(14, d + 11, 4); [lay(i, (np.abs((x - 14) * math.sin(t) - (y - d - 11) * math.cos(t)) < .5) & (np.hypot(x - 14, y - d - 11) > 5.5) & (np.hypot(x - 14, y - d - 11) < 8), W) for t in np.arange(0, 3.1, .785)]
    lay(i, (x >= 34) & (x <= 48) & (y >= d + 12) & (y <= d + 24) & ((x == 34) | (x == 48) | (y == d + 12) | (y == d + 24)), W); lay(i, (np.abs(np.abs(x - 41) - (y - d - 4)) < .6) & (y > d + 3) & (y < d + 13), W); lay(i, (x >= 39) & (x <= 43) & (y > d + 17) & (y < d + 24) & ((x == 39) | (x == 43) | (y == d + 18)), W)
    circ(66, d + 9, 3); lay(i, (x == 66) & (y > d + 12) & (y < d + 21) | (y == d + 15) & (np.abs(x - 66) < 5) | (np.abs(np.abs(x - 66) - (y - d - 20)) < .6) & (y > d + 20) & (y < d + 26), W); f = FLY.copy(); f[f[..., 3] > 0, :3] = (246, 218, 108); stamp(i, f, 80, d + 8); stamp(i, f, 86, d + 18); return i


def p_stars(h):
    i = ground(h, '1f2f58', 5, 15)
    for r in range(h // 16 + 1):
        for q in range(4): stamp(i, STAR if (q + r) % 2 == 0 else STAR[3:6, 3:6], q * 24 + 12 * (r % 2) + (6 if (q + r) % 2 == 0 else 9), r * 16 + 4)
    return i


def p_contour(h):
    i = ground(h, 'efe5c6', 3, 16); x, y = grid(h); n = wob(x, y, 4.4, 2) * 3.4; f = n - np.floor(n); g = np.hypot(*np.gradient(n)); lay(i, np.minimum(f, 1 - f) < g * .62, 'a8794a', .85); m = np.abs(n / 4 - np.round(n / 4)) < g / 4 * .9; lay(i, m, '7c4f2c')
    lay(i, np.abs(x - 48 - 14 * np.sin(y / 15)) < 1.2, '4b86a8')
    for a, b in ((14, 18), (78, 44), (30, 70)): lay(i, (np.abs(x - a) + (b - y) * 0 <= (y - b + 4) / 2) & (y >= b - 4) & (y <= b), '5b3a22')
    return i


def p_two(lo, hi, line='2f3a34', at=44):
    def fn(h):
        i = ground(h, hi, 3, 17); x, y = grid(h); b = h - at; lay(i, y >= b, lo); lay(i, (y >= b - 2) & (y < b), line); lay(i, (y == b - 6), line, .6); lay(i, (y > b) & (wob(x, y, 1.6, 4) > .5), 'ffffff', .06); return i
    return fn


def p_news(h):
    """Pages of the company's paper pasted over the boards: ragged, some gone."""
    r = np.random.default_rng(12); o = np.zeros((h, N, 4)); T = ('e6dcc0', 'dccfae', 'd2c39d', 'ece4cc', 'c9b98f')
    for k in range(26):
        x0, y0, w, q = int(r.integers(0, N)), int(r.integers(-8, h - 14)), int(r.integers(19, 28)), int(r.integers(26, 36)); pg = ground(q, T[k % 5], 5, k)[:, :w]; I = 'a0947a'
        pg[3:7, 3:w - 3] = hx('4a4338') if k % 3 else hx('6a6052'); pg[3:7, (np.arange(w) % 5 == 4)] = hx(T[k % 5]); pg[9:q - 3:2, 3:w // 2 - 1] = hx(I); pg[9:q - 3:2, w // 2 + 1:w - 3] = hx(I)
        if k % 2: a = 11 + k % 6; pg[a:a + 9, 3:w // 2 + 4] = hx('8a7d66'); pg[a + 2:a + 7, 5:w // 2 + 1] = hx('b9ab8a')
        pg[0] = pg[-1] = hx(T[k % 5]) * .86; pg[:, 0] = pg[:, -1] = hx(T[k % 5]) * .86; cut = int(r.integers(0, 7)); m = np.add.outer(np.arange(q), np.arange(w)[::-1]) >= cut
        for y in range(q):
            if 0 <= y0 + y < h: xs = (x0 + np.arange(w)) % N; o[y0 + y, xs[m[y]], :3] = pg[y, m[y]]; o[y0 + y, xs[m[y]], 3] = 255
    return o


def p_deco(c, m, m2):
    def fn(h):
        i = p_waves(c, m, m2)(h); return i
    return fn


def p_clouds(h): return p_sky(h, False)


def p_sky(h, balls=True):
    i = ground(h, 'b9d8e2', 3, 18)
    for q, (x, y) in enumerate(((4, 8), (50, 22), (24, 46), (74, 60), (2, 78), (52, 92))): stamp(i, CLOUD, x, y)
    for x, y in ((30, 10), (78, 26), (54, 48), (6, 32), (32, 74), (82, 88)) if balls else (): stamp(i, BALL, x, y)
    return i


def p_grid(c, s, step, spr):
    def fn(h):
        i = ground(h, c, 3, 19); x, y = grid(h); lay(i, ((x + 2 * y) % 16 == 0) | ((x - 2 * y) % 16 == 0), s, .5)
        for r in range(h // step + 1):
            for q in range(N // 24): stamp(i, spr, q * 24 + 12 * (r % 2) + 7, r * step + 3)
        return i
    return fn


def torn(fn, share=.5, stain='8f8463', k=3):
    """The same paper forty rains later: faded, stained from above, hanging in strips."""
    def g(h):
        i = fn(h); i = i[..., :3] * .72 + hx('b7ac90') * .28; x, y = grid(h); d = wob(x, y * .35, 1.8, k) + (1 - y / h) * .5; lay(i, d > .42, stain, .5); lay(i, (d > .38) & (d < .42), '5f573f', .6)
        t = wob(x, y * .5, 2.2, k + 5) + .5 * wob(x, y, .6, k + 8); a = np.where(t > 1 - share * 1.5, 0, 255); e = (a > 0) & (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1) < 1020); i[e] = hx('d9cfb2'); return np.dstack([i, a])
    return g


# name: (picture, dado, chair rail, skirting, border); dado: None = paper runs down, 'wood', 'panel:<colour>', a colour; rail / skirting: ramp names or colours
PAPERS = {
    'salon': (p_damask('e9c3bd', 'd59c9c', 'f6dfd4'), 'panel:f2ead8', 'c9a24a', 'f2ead8', 'c9a24a'), 'banana': (p_banana, None, None, '3b2417', 'c9a24a'), 'patricia': (p_stripe('f7e6e2', 'eec3c8', 12, ROSE, 24), 'panel:f7efe2', 'e6a9b2', 'f7efe2', 'e6a9b2'),
    'toile': (p_toile(), 'panel:cfdbe6', '7f9cc0', 'f4efe2', '7f9cc0'), 'sepia': (p_toile('f0e2c2', 'c79a62', '8a5a34'), 'panel:efe4cc', 'a8794a', 'efe4cc', 'a8794a'), 'jungle': (p_toile('dfe8d2', '9dbb86', '4f7f52'), 'wood', '5f7a4c', '3b2417', '5f7a4c'), 'toile_': (p_toile(), 'panel:cfdbe6', '7f9cc0', 'f4efe2', '7f9cc0'), 'hall': (p_boiserie(), None, 'c9a24a', 'f0e8d2', None), 'ballroom': (p_boiserie('ece5d4', 'dfe3d6', 'd8ab4c', 32), None, 'd8ab4c', '4a2f1d', None), 'oak': (p_oak('walnut', 32, 'b98f42'), None, None, '2a1a12', None),
    'redwood': (p_oak('mahogany', 32), None, None, '3a1a14', None), 'library': (p_fleur('2c4b3a'), 'wood', 'b98f42', '2a1a12', 'b98f42'), 'office': (p_two('7d8f78', 'e8e3cd', '3d4a40'), None, None, '4a3a2a', None), 'archive': (p_two('9c8f78', 'd9d2b8', '5a4c3a'), None, None, '4a3a2a', None),
    'white': (p_tiles('f4f2ea', '3f7f8f'), None, None, '3f7f8f', None), 'fishes': (p_tiles('eef2ec', 'd8ebe8', 8, FISH_), None, None, '2f6f7f', None), 'green_tile': (p_tiles('f2f1e2', '4f8a5e', 8, None, '7fb08a'), None, None, '3f6e4c', None), 'red_tile': (p_tiles('f5efdf', 'b8543c', 8, None, 'c97a5a'), None, None, '8f3c2a', None),
    'yellow_tile': (p_tiles('f6f0dc', 'd9a62e', 8, FRUIT[:6, :8], 'e6c05a'), None, None, '8f6a1a', None), 'black_tile': (p_tiles('f4f2ea', '2b2b30', 8, None, '3a3a40'), None, None, '2b2b30', None), 'butterfly': (p_butterfly, 'wood', '7c5a30', '4a2f1d', '7c9a56'),
    'waves': (p_waves('2f6f8c', '8fc3cf', '4f97ac'), 'panel:dfe8e6', 'c9d8d6', 'dfe8e6', 'dfe8e6'), 'rain': (p_grid('d3e0e4', 'a9c3cd', 14, UMB), 'panel:eef0ea', '6ea6c4', 'eef0ea', '6ea6c4'), 'blueprint': (p_blueprint, None, None, '3a3a40', 'c9b98f'), 'railway': (p_railway, 'wood', 'c9a24a', '2a1a12', None),
    'botanical': (p_botanical, 'panel:8fa878', '5f7a4c', '4f6a40', '8a9a68'), 'fern': (p_fleur('c6d3a4', FERN, 24), 'panel:eef0da', '8a9a68', 'eef0da', '8a9a68'), 'clerks': (p_clerks, 'wood', '5a3a22', '3b2417', '7c5a30'), 'smoke': (p_two('5a4030', 'c9a878', '3a2418'), None, None, '2a1a12', None),
    'school': (p_school, None, 'f4f1e4', '2f5646', None), 'violet': (p_fleur('ece4ee', BUD, 24), 'panel:f6f0ee', 'c99ab0', 'f6f0ee', 'c99ab0'), 'stars': (p_stars, 'wood', 'c9a24a', '2a1a12', 'c9a24a'), 'sacristy': (p_damask('6e2f36', '8a4148', 'b98f42'), 'wood', 'b98f42', '2a1a12', 'b98f42'),
    'contour': (p_contour, 'wood', '7c4f2c', '3b2417', '7c4f2c'), 'ward': (p_two('9cc3ac', 'f1f1e8', '4f7a64', 48), None, None, '4f7a64', None), 'surgery': (p_tiles('eff3ee', '7fb8a4'), None, None, '4f8a78', None), 'bar': (p_damask('5c1f26', '7c3038', 'a8743a'), 'wood', 'b98f42', '1f120c', 'b98f42'),
    'cards': (p_damask('2d4d3c', '3f6a50', '7c8f4a'), 'wood', 'b98f42', '1f120c', 'b98f42'), 'deco': (p_waves('f0d9cf', 'cf9a86', 'e3b7a4'), 'panel:f6eee2', 'c9a24a', 'f6eee2', 'c9a24a'), 'balloons': (p_sky, 'panel:f4efe0', 'cf5146', 'f4efe0', 'cf5146'), 'clouds': (p_clouds, 'panel:eef2f0', '7fb0c6', 'eef2f0', '7fb0c6'), 'tobacco': (p_damask('b98f56', 'a37a45', 'd9b67a'), 'wood', '7c5a30', '2a1a12', '7c5a30'), 'blue_tile': (p_tiles('f3f3ec', '3f6a9c', 8, None, '7f9fc0'), None, None, '2f4f7c', None), 'roses': (p_fleur('efe2cc', ROSE, 24), 'panel:e3d3b6', 'b4566a', 'e3d3b6', 'b4566a'),
    'pin': (p_stripe('e9e4d2', 'cfd6c4', 6), 'panel:f2eedf', '7d8f78', 'f2eedf', '7d8f78'), 'gold': (p_stripe('efd9a0', 'e0bf78', 12, BUD, 28), 'wood', '8f6a1a', '4a2f1d', '8f6a1a'), 'news': (p_news, None, None, None, None), 'blue': (p_stripe('dfe9ec', 'a9c8d4', 12, BUD, 30), 'panel:f1f3ee', '5f93a8', 'f1f3ee', '5f93a8'),
    'butterfly_torn': (torn(p_butterfly, .46), None, None, None, None), 'clerks_torn': (torn(p_clerks, .5, k=9), None, None, None, None), 'tiles_torn': (torn(p_tiles('f4f2ea', '3f7f8f'), .3, k=21), None, None, None, None), 'sky_torn': (torn(p_stripe('f3e9e0', 'c9d9dc', 12, ROSE, 24), .5, k=14), None, None, None, None)}


def picture(name, H):
    """Whole wall of H metres: paper, dado, rail, border, skirting painted flat (rails and skirting are drawn again as thin mouldings)."""
    fn, dado, rail, skirt, top = PAPERS[name]; h = 32 * H; q = 32 if dado else 0; i = np.asarray(fn(h - q if dado else h), float); a = i.shape[-1] == 4; x, y = grid(h)
    if dado:
        d = np.concatenate([wood(q, 32, 'walnut', 5 * k, .4) for k in range(3)], 1) if dado == 'wood' else ground(q, dado[6:], 2, 21); xx, yy = np.mgrid[0:q, 0:N][::-1]
        if dado == 'wood': d[(xx % 12 == 0)] = hx('2c1a10'); d[(xx % 12 == 1)] = d[(xx % 12 == 1)] * .8 + hx('8a5c34') * .2
        else: c = hx(dado[6:]); g = np.zeros((q, N, 3)); g[:] = d; f = lambda v: '%02x%02x%02x' % tuple(int(min(255, max(0, t))) for t in c * v); panels(g, 1, q - 3, 32, None, f(.8), f(1.12), 3); d = g
        i = np.concatenate([i, d], 0)
    if not a: i = np.dstack([i, np.full(i.shape[:2], 255.)])
    if rail and dado: i[(y >= h - 35) & (y < h - 31), :3] = hx(rail)
    if top: i[(y < 3), :3] = hx(top); i[(y == 3), :3] *= .8
    if skirt: i[(y >= h - 6), :3] = hx(skirt); i[(y == h - 6), :3] = np.minimum(255, hx(skirt) * 1.2); i[(y == h - 1), :3] *= .7
    return np.clip(i, 0, 255).astype(np.uint8)


def _tex(name, img):
    """Square texture, the rest filled with the repeat so that mipmaps do not bleed."""
    S = 16
    while S < max(img.shape[:2]): S *= 2
    rp.texture('item/' + name, np.tile(img, (S // img.shape[0] + 1, S // img.shape[1] + 1, 1))[:S, :S]); return S


def _sheet_model(key, tex, S, w, h, px, v0, relief=(), off=0):
    """Upright sheet of w x h metres looking south, cut into pieces of 3 m; px = pixels per metre, v0 = first picture row, off = metres of the repeat already used up to the left. Returns the display scale (the model itself stays inside 3 blocks)."""
    kx, ky = min(16, 48 / w), min(16, 48 / h); el = []; X = lambda m: round(8 - kx * w / 2 + m * kx, 4); Y = lambda m: round(8 - ky * h / 2 + m * ky, 4); q = 16 / S; m = 0
    while m < w - 1e-6:
        n = min(3 - (off + m) % 3, w - m); a = (off + m) % 3 * px * q
        el.append(rp.box((X(m), Y(0), 8), (X(m + n), Y(h), 8), '#t', 'south', uv={'south': [a, v0 * q, a + n * px * q, (v0 + h * px) * q]}))
        for y0, y1, t in relief:                                                    # y in metres above the foot of the sheet, t = thickness in blocks
            r0 = v0 + (h - y1) * px; r1 = v0 + (h - y0) * px; el.append(rp.box((X(m), Y(y0), 8), (X(m + n), Y(y1), 8 + t * 16), '#t', 'south up down', uv={'south': [a, r0 * q, a + n * px * q, r1 * q], 'up': [a, r0 * q, a + n * px * q, (r0 + 1) * q], 'down': [a, (r1 - 1) * q, a + n * px * q, r1 * q]}))
        m += n
    rp.model(key, el, {'t': 'item/' + tex}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); return 16 / kx, 16 / ky


SHEETS = {}


def _sheet(c, X, Y, Z, key, scale, yaw, cells):
    c.prop(X, Y, Z, key, scale, yaw); e = c.w.ents[-1]; e['_cells'] = [c.pt(*q) for q in cells]; return e


NOPAPER = ('door', 'pane', 'bars', 'trapdoor', 'glass', 'leaves', 'fence')


def paper(f, W, D, H, name, faces='nsew', top=None, skip=(), y0=0):
    """Paper on every wall of the room (f = frame at its back left floor cell). top: height of the paper in metres (default: up to the frieze). skip: cells ('n', 3) = third cell of the north wall."""
    T = top or H - 1; key = f'cw_{name}_{T}'
    if key not in SHEETS: SHEETS[key] = _tex(key, picture(name, T))
    S = SHEETS[key]; fn, dado, rail, skirt, tp = PAPERS[name]; solid = lambda x, y, z: (lambda n: n not in ('air', 'light', 'barrier', 'glass', 'lantern', 'cave_air') and not n.endswith(NOPAPER) and not n.startswith('potted_') and 'candle' not in n)(bl.STATE_NAME[f.get(x, y, z)])
    for face, cells, n in (('n', [(x, 0) for x in range(W)], (0, -1)), ('s', [(x, D - 1) for x in range(W)][::-1], (0, 1)), ('w', [(0, z) for z in range(D)][::-1], (-1, 0)), ('e', [(W - 1, z) for z in range(D)], (1, 0))):
        if face not in faces: continue
        m = np.array([[solid(x + n[0], y, z + n[1]) and (face, k) not in skip for y in range(T)] for k, (x, z) in enumerate(cells)])
        used = np.zeros_like(m)
        for k in range(len(cells)):                                                 # largest upright strips first: full height, then what is left over doors
            for y in range(T):
                if not m[k, y] or used[k, y]: continue
                y1 = y
                while y1 + 1 < T and m[k, y1 + 1] and not used[k, y1 + 1]: y1 += 1
                k1 = k
                while k1 + 1 < len(cells) and all(m[k1 + 1, q] and not used[k1 + 1, q] for q in range(y, y1 + 1)) and (y == 0 or not m[k1 + 1, y - 1]) and (y1 + 1 >= T or not m[k1 + 1, y1 + 1]): k1 += 1
                used[k:k1 + 1, y:y1 + 1] = True
                if y == 0 and y1 == 0 and T > 1: continue                            # below a window: painted sill wall
                w, h = k1 - k + 1, y1 - y + 1; id_ = f'{key}_{w}_{y}_{h}_{k % 3}'
                if id_ not in SHEETS:
                    rel = [(0, .19, .035)] if y == 0 and skirt else []
                    if y == 0 and rail and dado and h > 1: rel.append((.97, 1.09, .045))
                    if y1 == T - 1 and tp: rel.append((h - .1, h, .04))
                    SHEETS[id_] = _sheet_model(id_, key, S, w, h, 32, 32 * (T - y - h), rel, k % 3)
                (x0, z0), (x1, z1) = cells[k], cells[k1]; e = .006; cx, cz = (x0 + x1) / 2 + .5, (z0 + z1) / 2 + .5
                X, Z, yaw = {'n': (cx, z0 + e, 0), 's': (cx, z0 + 1 - e, 180), 'w': (x0 + e, cz, -90), 'e': (x0 + 1 - e, cz, 90)}[face]
                sx, sy = SHEETS[id_]; _sheet(f, X, y + h / 2, Z, id_, (sx, sy, 1.), yaw, [(cells[q][0], yy, cells[q][1]) for q in range(k, k1 + 1) for yy in range(y, y1 + 1)])


# ================================================================== ceilings: seen from below
def c_tin(c='e9e4d6', lo='b9b2a0', hi='fffdf4', gilt=None):
    def fn():
        x, y = np.mgrid[0:N, 0:N][::-1].astype(float); u, v = x % 32, y % 32; i = ground(N, c, 2, 30)
        for k, s in ((1, 1), (3, 0), (6, 1)):
            r = (u >= k) & (u <= 31 - k) & (v >= k) & (v <= 31 - k); lay(i, r & ((u == k) | (v == k)), hi if s else lo); lay(i, r & ((u == 31 - k) | (v == 31 - k)), lo if s else (gilt or hi))
        a, b = u - 15.5, v - 15.5; r = np.hypot(a, b); t = np.arctan2(b, a); p = 7.4 + 1.8 * np.cos(8 * t); lay(i, (np.abs(r - p) < .8), lo); lay(i, (np.abs(r - p + 1.1) < .6) & (a + b < 0), hi); lay(i, r < 3, gilt or hi); lay(i, (r < 3) & (a + b > 1.4), lo)
        for q, w in ((4.5, 4.5), (27, 4.5), (4.5, 27), (27, 27)): lay(i, np.hypot(u - q, v - w) < 1.6, gilt or lo)
        return i
    return fn


def c_coffer(ramp='walnut', gilt='b98f42'):
    def fn():
        x, y = np.mgrid[0:N, 0:N][::-1].astype(float); i = np.concatenate([wood(N, 32, ramp, 4 * k, .2) for k in range(3)], 1); u, v = x % 48, y % 48; r = RAMP[ramp]; lo, hi = ('%02x%02x%02x' % tuple(int(q) for q in r[k][:3]) for k in (0, 5))
        for k in (5, 7, 10): m = (u >= k) & (u <= 47 - k) & (v >= k) & (v <= 47 - k); lay(i, m & ((u == k) | (v == k)), lo); lay(i, m & ((u == 47 - k) | (v == 47 - k)), hi if k != 7 else gilt); k == 7 and lay(i, m & ((u == k) | (v == k)), gilt)
        a, b = np.abs(u - 23.5), np.abs(v - 23.5); lay(i, (a + b < 9) & (a + b > 6.5), gilt); lay(i, a + b < 3, gilt); return i
    return fn


def c_stars():
    i = ground(N, '1c2c56', 5, 31); r = np.random.default_rng(4)
    for k in range(26): stamp(i, STAR if k % 3 == 0 else STAR[3:6, 3:6], int(r.integers(0, N)), int(r.integers(0, N - 9)))
    return i


def c_sky():
    x, y = np.mgrid[0:N, 0:N][::-1]; i = ground(N, 'a9cddd', 4, 32); n = wob(x, y, 2.6, 6) + .4 * wob(x, y, 1, 9); lay(i, n > .25, 'e4eef0', .7); lay(i, n > .5, 'ffffff', .8); return i


def c_paint(c, line):
    def fn():
        x, y = np.mgrid[0:N, 0:N][::-1]; i = ground(N, c, 3, 33); lay(i, x % 12 == 0, line, .6); lay(i, x % 12 == 1, 'ffffff', .35); return i
    return fn


CEILINGS = {'tin': c_tin(), 'tin_gold': c_tin('f0e6cc', 'bfa66c', 'fffaf0', 'd8ab4c'), 'tin_green': c_tin('c9d8c2', '92a68c', 'eef5ea'), 'coffer': c_coffer(), 'stars': c_stars, 'sky': c_sky, 'coffer_red': c_coffer('mahogany'), 'mint': c_paint('cfe3d6', '9db8a6'), 'rose': c_paint('f0dcd4', 'cfaea4'), 'cream': c_paint('f3ecd6', 'cfc3a0'), 'blue': c_paint('cfe0e8', '9bb6c4')}


def ceiling(f, W, D, H, name, drop=.012, x0=0, z0=0):
    """Plate under the ceiling boards of a room of W x D cells, clear height H."""
    key = 'cc_' + name
    if key not in SHEETS: SHEETS[key] = _tex(key, np.dstack([np.clip(CEILINGS[name](), 0, 255), np.full((N, N), 255)]).astype(np.uint8))
    S = SHEETS[key]; id_ = f'{key}_{W}_{D}'
    if id_ not in SHEETS:
        kx, kz = min(16, 48 / W), min(16, 48 / D); q = 16 / S; el = []
        for a in range(0, W, 3):
            for b in range(0, D, 3): n, m = min(3, W - a), min(3, D - b); el.append(rp.box((8 - kx * W / 2 + a * kx, 8, 8 - kz * D / 2 + b * kz), (8 - kx * W / 2 + (a + n) * kx, 8, 8 - kz * D / 2 + (b + m) * kz), '#t', 'down', uv={'down': [0, 0, n * 32 * q, m * 32 * q]}))
        rp.model(id_, el, {'t': 'item/' + key}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); SHEETS[id_] = (16 / kx, 16 / kz)
    sx, sz = SHEETS[id_]; _sheet(f, x0 + W / 2, H - drop, z0 + D / 2, id_, (sx, 1., sz), 0, [(x0 + a, H - 1, z0 + b) for a in range(W) for b in range(D)])


# ================================================================== rugs
WOOL = {'red': '9c2f2a', 'white': 'eadfc6', 'green': '3f6a3f', 'yellow': 'd9a640', 'orange': 'c9672c', 'blue': '2f4f86', 'cyan': '2f7f8a', 'light_blue': '7fb0c6', 'pink': 'd99aa2', 'magenta': '9c4070', 'lime': '86a548', 'brown': '6e452a', 'black': '2a2426', 'gray': '5c5a58', 'light_gray': 'a9a294', 'purple': '5f3f74'}
KINDS = ('medallion', 'key', 'garden', 'deco', 'stripes', 'lozenge')


def _rug_picture(w, d, a, b, c, kind):
    """w x d pixels (32 to the metre), a border, b line, c field."""
    y, x = np.mgrid[0:d, 0:w].astype(float); e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, d - 1 - y)); i = np.zeros((d, w, 3)); A, B, C = (hx(WOOL[k]) for k in (a, b, c)); u, v = np.abs(x - (w - 1) / 2), np.abs(y - (d - 1) / 2); L = lambda q, t: '%02x%02x%02x' % tuple(int(np.clip(k * t, 0, 255)) for k in q)
    col = lambda m, q: i.__setitem__(m, q); col(e >= 0, A * .72); col(e >= 2, A); col((e >= 10) & (e < 12), B); col(e >= 12, C); col((e >= 1) & (e < 2), B); col((e >= 14) & (e < 15), C * .75)
    s = np.where(u * d > v * w, y, x); col((e >= 4) & (e < 9) & (((s % 12) + np.abs(e - 6.5) * 1.6) < 6), B * .92); col((e >= 5) & (e < 8) & (((s % 12) + np.abs(e - 6.5) * 1.6) < 3.2), C * .9); I = e >= 16
    if kind == 'medallion':
        r = u / (w * .34) + v / (d * .34); n = u / (w * .34) + v / (d * .34) + .08 * np.cos(np.arctan2(v, u) * 8); col(I & (n < 1), B * .95); col(I & (n < .9), A * .9); col(I & (n < .58), C * 1.05); col(I & (n < .5) & (n > .42), B); col(I & (r < .18), B)
        q = (w / 2 - u) / 16 + (d / 2 - v) / 16; col(I & (q < 2.3) & (q > 2.12), B); col(I & (n > 1.1) & ((u + 2 * v) % 14 < 2) & ((u * 2 - v) % 14 < 5), A)
    elif kind == 'key': g, k = x % 12, y % 12; col(I & (e < 28) & (e > 17) & (((g < 2) | (k < 2)) | ((g > 4) & (g < 7) & (k > 4) & (k < 9))), B * .95); col(I & (e > 29) & (e < 31), A); col(I & (e > 34) & ((x + y) % 10 < 1), A * .9)
    elif kind == 'garden': g, k = (x - w / 2) % 20 - 10, (y - d / 2 + 10 * (np.floor((x - w / 2) / 20) % 2)) % 20 - 10; r = np.hypot(g, k); t = np.arctan2(k, g); col(I & (r < 5.6 + 1.8 * np.cos(5 * t)), A * 1.05); col(I & (r < 2.4), B); col(I & (r > 7.8) & (r < 9) & (np.sin(4 * t) > .5), hx('5f7f48'))
    elif kind == 'deco':
        for q in (0, 1): X = x if q == 0 else w - 1 - x; r = np.hypot(X - 14, y - d + 14); [col(I & (np.abs(r - k) < 1.6), B if j % 2 else A) for j, k in enumerate(range(12, int(max(w, d)), 11))] if q == 0 else None
    elif kind == 'stripes': k = (x if w > d else y) % 24; col(I & (k < 3), B); col(I & (k > 7) & (k < 14), A * 1.05); col(I & (np.abs(k - 10.5) < 2) & ((y if w > d else x) % 8 < 4), B); col(I & (k == 18), B * .9)
    else: g, k = (x - w / 2) % 24 - 12, (y - d / 2) % 24 - 12; r = np.abs(g) + np.abs(k); col(I & (r < 11) & (r > 8.6), B); col(I & (r < 6), A); col(I & (r < 2.6), B)
    n = noise(x / 2.6, y / 14, 3.) * 9 + noise(x / 1.2, y / 6, 8.) * 5 + ((x + y) % 2) * 3 - 6 * (noise(x / 26, y / 20, 1.) > .5); i = np.clip(i + n[..., None], 0, 255); a_ = np.full((d, w), 255.)
    if w >= d: a_[:, :3] = a_[:, -3:] = 255 * (y[:, :3] % 3 < 2); i[:, :3] = i[:, -3:] = hx('e6dcc4')                       # fringe at the short ends
    else: a_[:3] = a_[-3:] = 255 * (x[:3] % 3 < 2); i[:3] = i[-3:] = hx('e6dcc4')
    return np.dstack([i, a_]).astype(np.uint8)


_n = [0]


def rug(f, x0, z0, x1, z1, a='red', b='white', c=None, kind=None):
    """One woven rug over x0..x1, z0..z1 (cells, fractions allowed)."""
    W, D = x1 - x0 + 1, z1 - z0 + 1; w, d = round(W * 32), round(D * 32); c = c or a; _n[0] += 1; kind = kind or KINDS[(len(a) * 5 + len(b) * 3 + len(c) + w + _n[0]) % 6]; id_ = f'cr_{a}_{b}_{c}_{w}_{d}_{kind}'
    if id_ not in SHEETS:
        im = _rug_picture(w, d, a, b, c, kind); S = _tex(id_, im); q = 16 / S; kx, kz = min(16, 48 / W), min(16, 48 / D); p, r = kx * W / 2, kz * D / 2
        rp.model(id_, [rp.box((8 - p, 7.8, 8 - r), (8 + p, 8, 8 + r), '#t', 'up north south east west', uv={'up': [0, 0, w * q, d * q], 'north': [8 * q, 4 * q, w * q - 8 * q, 5 * q], 'south': [8 * q, 4 * q, w * q - 8 * q, 5 * q], 'east': [8 * q, 4 * q, d * q, 5 * q], 'west': [8 * q, 4 * q, d * q, 5 * q]})], {'t': 'item/' + id_}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); SHEETS[id_] = (16 / kx, 16 / kz)
    sx, sz = SHEETS[id_]; X, Z = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2; _sheet(f, X, .02, Z, id_, (sx, 1., sz), 0, [(p, 0, q) for p in range(math.floor(x0), math.floor(x1 + .99) + 1) for q in range(math.floor(z0), math.floor(z1 + .99) + 1)])


# ================================================================== light
def light_up(w):
    """Sheets are lit by hand: the mean light of the cells before them (a display would take the light of one single cell)."""
    S = [e for e in w.ents if '_cells' in e]
    if not S: return
    P = np.array([q for e in S for q in e['_cells']]); lo, hi = P.min(0) - 16, P.max(0) + 17; lo[1] = max(lo[1], 40); sub = np.array(w.view(*lo, *hi)); L = [render._flood(sub, render._EM, render._OP, s) for s in (True, False)]
    for e in S:
        q = np.array(e.pop('_cells')) - lo; v = [np.sort(l[q[:, 1], q[:, 2], q[:, 0]])[::-1] for l in L]; k = max(1, len(q) * 2 // 3); sky, blk = (int(round(float(t[:k].mean()))) for t in v)
        e['brightness'] = {'sky': nbt.Int(min(15, sky)), 'block': nbt.Int(min(15, blk))}
