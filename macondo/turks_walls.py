"""Painted walls for the rooms of the Street of the Turks: wallpaper, panelling, tiles, limewash, newspaper, each at 32 texels per metre, with a thin rail and skirting.
A wall one block thick between two rooms can only have one paint; the coverings give every room its own.  hang(w) looks at all rooms made by turks_kit.room and covers their walls.
Pictures are 96 x 96 texels = 3 x 3 m: the upper two metres paper, the lowest metre dado.  Models tw_<design>_<piece>: f3 f2 f1 = 3 high and 3, 2, 1 wide; d1 dado cell; t1 t3 b1 b3 upper and lower course of the paper, 1 or 3 wide."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from . import blocks as bl, rp
from .blocks import S
from .props_a import h3

ALL = {}                                                   # design -> function returning (96, 96, 3)


def hx(s): return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)


def design(name):
    def dec(fn): ALL[name] = fn; return fn
    return dec


# ------------------------------------------------------------------ brushes
def pn(h, w, cell, seed=0, per=32):
    """Soft noise 0..1 that repeats every `per` texels sideways."""
    n = max(1, round(per / cell)); Y, X = np.mgrid[0:h, 0:w] / float(per / n)
    x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); tx, ty = X - x0, Y - y0; tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    q = lambda i, j: h3((x0 + i) % n, y0 + j, seed * 7 + 1, seed)
    return (q(0, 0) * (1 - tx) + q(1, 0) * tx) * (1 - ty) + (q(0, 1) * (1 - tx) + q(1, 1) * tx) * ty


def plain(col, h=64, w=32, var=.1, seed=0, grain=.03):
    a = np.ones((h, w, 1)) * hx(col); Y, X = np.mgrid[0:h, 0:w]
    return a * (1 + var * (pn(h, w, 8, seed, w) - .5) + var * .6 * (pn(h, w, 3, seed + 1, w) - .5) + grain * (h3(X, Y, seed, 5) - .5))[..., None]


def draw(a, fn, wrap=True):
    """fn(d, ox) draws with PIL; repeated left and right so that the pattern closes."""
    h, w = a.shape[:2]; m = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    for ox in ((-w, 0, w) if wrap else (0,)): fn(d, ox)
    q = np.asarray(m, float); k = q[..., 3:] / 255; return a * (1 - k) + q[..., :3] * k


def C(s, al=255): return tuple(int(v) for v in hx(s)) + (al,)


def sprite(a, rows, pal, x, y, shade=0.):
    """Small picture of letters, set at x, y (wraps sideways)."""
    h, w = a.shape[:2]
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in pal and 0 <= y + j < h: a[y + j, (x + i) % w] = hx(pal[c]) * (1 - shade * j / len(rows))
    return a


def wide(a): return np.tile(a, (1, 96 // a.shape[1], 1))


# ------------------------------------------------------------------ the lowest metre
def dado(kind, col, col2=None, seed=0):
    Y, X = np.mgrid[0:32, 0:32]; a = plain(col, 32, 32, .08, seed); b = hx(col)
    if kind == 'panel':                                     # raised field in a moulded frame, one a metre
        e = np.minimum(np.minimum(X - 3, 28 - X), np.minimum(Y - 6, 26 - Y))
        a = np.where((X % 16 == 0)[..., None] * 0, a, a); a *= (1 + .05 * np.sin((Y + 3 * pn(32, 32, 16, seed)) * 1.7))[..., None]
        for lv, f in ((0, .62), (1, .8)): m = e == lv; up = (Y - 6 == lv) | (X - 3 == lv); a[m & up] *= f; a[m & ~up] *= 1.28 if lv == 0 else 1.15
        a[(e == 4)] *= 1.16; a[(e > 4)] *= 1.06
        if col2: a[(e == 3)] = hx(col2) * .95; a[(e == 2)] *= .9
    if kind == 'board':                                     # narrow boards with a bead
        a *= np.choose(X % 8, [.62, 1.16, 1.02, 1., 1., .98, .94, .86])[..., None] * (1 + .06 * np.sin(Y * .9 + (X // 8) * 2.1 + 3 * pn(32, 32, 8, seed)))[..., None]
    if kind == 'tile':                                      # eight-pointed stars and crosses, 16 texels
        x, y = (X % 16) - 7.5, (Y % 16) - 7.5; r = np.minimum(np.maximum(abs(x), abs(y)), (abs(x) + abs(y)) * .72)
        c2 = hx(col2); a = np.where((r < 5.4)[..., None], b * (.92 + .16 * h3(X // 16, Y // 16, 3, seed))[..., None], c2 * (.95 + .1 * h3(X // 8, Y // 8, 4, seed))[..., None]); a[(r >= 5.4) & (r < 6.3)] = hx('efe6d2'); a[r < 1.8] = hx('e0a83a')
    if kind == 'square':                                    # white squares with a coloured course
        a = plain('eae6dc', 32, 32, .05, seed) * (.96 + .08 * h3(X // 8, Y // 8, 1, seed))[..., None]; m = (Y // 8 == 0); a[m] = (hx(col) * (.92 + .16 * h3(X // 8, 0 * Y, 2, seed))[..., None])[m]
        a[(X % 8 == 0) | (Y % 8 == 0)] *= .8; a[((X % 8 == 1) | (Y % 8 == 1)) & (X % 8 != 0) & (Y % 8 != 0)] *= 1.05
    if kind == 'wash':                                      # a band of colour, hand painted, scuffed at the foot
        k = pn(32, 32, 5, seed + 3); a *= (1 - .3 * np.clip((Y - 20) / 12, 0, 1) * k)[..., None]; m = (Y > 25) & (k > .66); a[m] = a[m] * .45 + hx('a98a66') * .55
    if kind == 'iron':
        a *= (1 + .1 * (pn(32, 32, 4, seed) - .5))[..., None]; a[(X % 32 == 0) | (Y == 2)] *= .55; a[(X % 32 == 1)] *= 1.2
        for x in (4, 12, 20, 28):
            for y in (5, 28): a[y:y + 2, x:x + 2] *= 1.5; a[y + 2, x:x + 2] *= .5
    return a


def frame(paper, low, rail='6b4a2a', skirt=None, line=None):
    """Paper above, dado below, 96 wide; keeps the colours of rail and skirting for the model."""
    a = np.concatenate([wide(paper), wide(low)]); a[62:64] *= np.array([.93, .8])[:, None, None]; a[0:2] *= np.array([.84, .93])[:, None, None]; a[64:67] *= np.array([.72, .85, .95])[:, None, None]
    if line: a[3:5] = hx(line)
    return np.clip(a, 0, 255), rail, skirt or rail


# ------------------------------------------------------------------ papers, 64 high
def damask(ground, fig, lit=None, seed=0, half=False):
    """Pomegranate in an ogee net, two to a metre and shifted row by row."""
    a = plain(ground, 64, 32, .08, seed); Y, X = np.mgrid[0:64, 0:32]
    for oy, ox in ((0, 0), (16, 8), (32, 0), (48, 8)) if not half else ((0, 0), (32, 16)):
        k = 1 if not half else 2; P = 16 * k; x = (X - ox + P / 2) % P - P / 2 + .5; y = (Y - oy + 32) % 64 - 32 + .5; u, v = abs(x) / k, y / k
        net = abs(u - (4.6 + 3.2 * np.cos(v * math.pi / 8))) < .55; net &= abs(v) < 8; a[net] = hx(fig) * .92
        fr = (u / 2.9) ** 2 + ((v + .5) / 3.9) ** 2 < 1; a[fr] = hx(fig); a[fr & ((u / 1.5) ** 2 + ((v + .5) / 2.5) ** 2 < 1)] = hx(lit or fig) * 1.06
        a[(abs(u - (v - 3) * .8) < .7) & (v > 3) & (v < 6.4)] = hx(fig); a[(abs(u + v + 5) < .7) & (v < -4) & (v > -7)] = hx(fig)
    return a


def stripes(a, b, wd=8, line=None, seed=0):
    p = plain(a, 64, 32, .06, seed); q = plain(b, 64, 32, .06, seed + 5); X = np.arange(32); m = (X // wd) % 2 == 1; p[:, m] = q[:, m]
    if line: p[:, X % (2 * wd) == wd] = hx(line); p[:, X % (2 * wd) == 0] = hx(line)
    return p


SPRIG = ('...r.r...', '..rrrrr..', '...ryr...', '..rrrrr..', '...rgr...', '....g..l.', '.l..g.ll.', '.ll.gll..', '..llg....', '....g....', '....g....')
VIOLET = ('.vv.vv.', 'vvvvvvv', '.vvyvv.', '..vvv..', '.l.g...', '.llg.l.', '..lgll.', '...g...')
NOTE = ('...k', '...kk', '...k.k', '...k', '...k', '.kkk', 'kkkk', '.kk.')
NOTE2 = ('...kkkkk', '...k...k', '...k...k', '...k...k', '.kkk.kkk', 'kkkkkkkk', '.kk..kk.')
CLEF = ('...kk.', '..k..k', '..k..k', '..k.k.', '..kk..', '.kk...', 'k.kkk.', 'k.k.k.', '.kkkk.', '...k..', '.k.k..', '.kk...')
LEMON = ('.........gg....', '....ll..g......', '..llll.gg.ll...', '.lll..gg.llll..', '......gyy..lll.', '.....yyyyy.....', '....yywyyyy....', '....yyyyyyo....', '....yyyyyyo....', '.....yyyyo.....', '......yoo......', '.......o.......')
BOOT = ('.bbb....', '.bbb....', '.bbb....', '.bbbb...', '.bbbbbb.', '.bbbbbbb', '.kk.kkkk')
SHOE = ('r.......', 'rr....r.', 'rrrrrrrr', '.rrrrrrr', '.k...kkk')
CANDY = ('p..rrr..p', 'pprwrwrpp', 'pprrwrrpp', 'pprwrwrpp', 'p..rrr..p')
LOLLY = ('.rrr.', 'rwwwr', 'rwrwr', 'rwwrr', '.rrr.', '..s..', '..s..', '..s..', '..s..')
CUP = ('..s..s..', '...s..s.', '........', 'cccccc..', 'cnnnncc.', 'cccccc.c', 'ccccccc.', '.cccc...', 'cccccccc')
STAR8 = ('...y...', '...y...', '..yyy..', 'yyywyyy', '..yyy..', '...y...', '...y...')
MOON = ('..yyy..', '.yyo...', 'yyo....', 'yy.....', 'yyo...y', '.yyyyy.', '..yyy..')
HAND = ('..h.h...', '.h.h.h..', '.h.h.h.h', '.h.h.h.h', '.hhhhhhh', 'hhhhhrhh', '.hrrrhhh', '.hhhhrh.', '..hhhhh.', '..hhhh..')
EYE = ('...wwwww...', '.wwwbbbwww.', 'wwwbkkbbwww', '.wwwbbbwww.', '...wwwww...', '.....t.....', '.....t.....')
SUITS = (('.k.k.', 'kkkkk', 'kkkkk', '.kkk.', '..k..'), ('..k..', '.kkk.', 'kkkkk', 'k.k.k', '.kkk.'), ('..k..', '.kkk.', 'kkkkk', '.kkk.', '..k..'), ('.kkk.', 'k.k.k', 'kkkkk', '..k..', '.kkk.'))
MACAW = ('.....rrr..', '....rwkrr.', '...krrrrr.', '...k.rrrr.', '.....rrrr.', '....yrrrr.', '....yyrrr.', '...bbyrr..', '...bbbr...', '..bbbb....', '..bbb.....', '.rrb......', '.rr.......', 'rrr.......', 'rr........')
CHILI = ('...g....', '..gg....', '.rrr....', '.rrrr...', '..rrr...', '..rrrr..', '...rrr..', '....rrr.', '.....rr.', '......r.')
BOAT = ('.....w....', '.....ww...', '..w..www..', '.ww..wwww.', '.ww..wwwww', '.....k....', 'bbbbbbbbbb', '.bbbbbbbb.', '..bbbbbb..')
FISHS = ('...ff...t.', '.fffffftt.', 'fkfffffft.', '.fffffftt.', '...ff...t.')
BIRDS = ('w.....w', 'ww...ww', '.wwwww.', '...w...')
ENV = ('eeeeeeeeeeee', 'eeddddddddee', 'eddeeeeeedde', 'eeeddeeddeee', 'eeeeedddeeee'.replace('ddd', 'dvd'), 'eeeeevveeeee', 'eeeeeeeeeeee', 'eeeeeeeeeeee')


def powdered(a, items, seed=0):
    for s, pal, x, y in items: sprite(a, s, pal, x, y)
    return a


@design('rosesilk')
def _(): return frame(damask('a4405a', 'd98a94', 'f0c878', 1, True), dado('panel', 'efe7da', 'd9a441', 1), 'e2b659', 'd8cbb6', 'e2b659')


@design('garland')
def _():
    a = stripes('f4ead8', 'eadcc4', 16, 'd9b46a', 2); L, R_ = '6f9a5a', 'd0607a'
    for y in range(64):
        x = 8 + 3.2 * math.sin(y / 32 * 2 * math.pi); a[y, int(x)] = hx(L) * .9
        if y % 4 == 0: a[y, int(x) + 1] = a[y, int(x) - 2] = hx(L); a[(y + 1) % 64, int(x) + 2] = hx(L) * 1.15
    for y, x in ((6, 9), (22, 4), (38, 9), (54, 4)): sprite(a, ('.rr.', 'rwrr', 'rrrr', '.rr.'), {'r': R_, 'w': 'f3b6c0'}, x, y)
    for y in (12, 44): sprite(a, STAR8, {'y': 'd9b46a', 'w': 'f3e0a8'}, 21, y)
    return frame(a, dado('panel', 'efe7da', 'd9a441', 1), 'e2b659', 'd8cbb6', 'd9b46a')


@design('laurel')
def _(): return frame(damask('24553f', '3d7a58', 'd9b04a', 3), dado('panel', '5e3a20', 'a87234', 2), '8a5a2c', '3a2413', 'd9b04a')


@design('gears')
def _():
    a = plain('4d2a4e', 64, 32, .08, 4)
    def f(d, o):
        for x, y, r in ((8, 9, 6), (24, 25, 6), (8, 41, 6), (24, 57, 6)):
            x += o
            for k in range(8): t = k * math.pi / 4; d.rectangle((x + r * math.cos(t) - .8, y + r * math.sin(t) - .8, x + r * math.cos(t) + .8, y + r * math.sin(t) + .8), fill=C('b98a3e'))
            d.ellipse((x - r + 1, y - r + 1, x + r - 1, y + r - 1), outline=C('d8ab58')); d.line((x, y, x + 2, y - 3), fill=C('f2d79a')); d.line((x, y, x + 2, y - 2), fill=C('f2d79a')); d.point((x, y), fill=C('fff2c8'))
        for x, y in ((24, 9), (8, 25), (24, 41), (8, 57)): d.point((x + o, y), fill=C('d8ab58')); d.point((x + o + 1, y), fill=C('d8ab58')); d.point((x + o, y + 1), fill=C('d8ab58')); d.point((x + o + 1, y + 1), fill=C('d8ab58'))
    return frame(draw(a, f), dado('panel', '4c2c1c', '9a6a34', 5), 'c8973f', '2e1a10', 'c8973f')


@design('harlequin')
def _():
    Y, X = np.mgrid[0:64, 0:32]; u, v = (X + Y / 2.) % 16, (X - Y / 2.) % 16; k = ((np.floor((X + Y / 2.) / 16) * 1 + np.floor((X - Y / 2.) / 16) * 3) % 4).astype(int)
    a = np.stack([plain(c, 64, 32, .07, i)for i, c in enumerate(('f4e6c8', '7fb4d6', 'f4e6c8', 'e59aa2'))])[k, Y, X]; a[(u < 1) | (v < 1)] = hx('d8a848')
    m = ((u < 1.6) | (u > 14.6)) & ((v < 1.6) | (v > 14.6)); a[m] = hx('fff0c0')
    return frame(a, dado('board', 'b83a34', None, 6), 'f0d48a', '6e1f1c', 'c23a32')


@design('staves')
def _():
    a = plain('efe2c4', 64, 32, .07, 7)
    for y0 in (6, 27, 48):
        for j in range(5): a[y0 + 2 * j] = hx('8a6a52')
        a[y0:y0 + 9, 31] = hx('8a6a52')
    k = {'k': '2c1a18'}
    for s, x, y in ((CLEF, 1, 4), (NOTE, 9, 3), (NOTE2, 15, 6), (NOTE, 25, 5), (NOTE2, 2, 25), (NOTE, 13, 28), (NOTE2, 19, 27), (NOTE, 27, 23), (NOTE, 3, 46), (NOTE2, 9, 48), (NOTE, 20, 44), (NOTE, 26, 49)): sprite(a, s, k, x, y)
    return frame(a, dado('panel', '6e2a1c', 'b0602c', 7), 'a4552a', '3e150f', 'a4552a')


@design('violets')
def _():
    a = stripes('f3ecdf', 'ece2ee', 8, 'd8c8dc', 8)
    for i, (x, y) in enumerate(((4, 3), (20, 14), (4, 25), (20, 36), (4, 47), (20, 57))): sprite(a, VIOLET, {'v': ('7a5ab0', '8f6fc4')[i % 2], 'y': 'f2d05a', 'g': '5c8a54', 'l': '7aa86a'}, x, y)
    return frame(a, dado('panel', '9fb6cc', 'd8e2ea', 8), 'eef0f0', 'e2e6ea', 'b9a4cc')


@design('lemons')
def _():
    a = plain('bcd9e4', 64, 32, .07, 9)
    for i, (x, y) in enumerate(((0, 2), (16, 18), (1, 34), (17, 50))): sprite(a, [r[::-1] for r in LEMON] if i % 2 else LEMON, {'y': 'f2cc38', 'w': 'fff0a0', 'o': 'c8921e', 'g': '6a5a34', 'l': '4f8a4c'}, x, y)
    for x, y in ((22, 6), (7, 24), (23, 39), (6, 54)): sprite(a, ('.w.', 'wyw', '.w.'), {'w': 'fffaf0', 'y': 'f0b84a'}, x, y)
    return frame(a, dado('board', 'f0ebde', None, 9), 'f7f3e8', 'd8d2c2', 'f2cc38')


@design('blueprints')
def _():
    a = np.tile(plain('a88458', 64, 32, .1, 10), (1, 3, 1))
    def f(d, o):
        for x, y, w, h, c in ((4, 5, 25, 19, 'e9dcb8'), (33, 9, 18, 26, '35588a'), (56, 4, 30, 21, 'e9dcb8'), (7, 30, 20, 27, 'dfcfa6'), (31, 40, 27, 18, 'e9dcb8'), (64, 31, 24, 27, '35588a')):
            ink = C('dfe8f4') if c == '35588a' else C('6a3a2a'); d.rectangle((x + 1, y + 1, x + w + 1, y + h + 1), fill=C('5a3c22', 120)); d.rectangle((x, y, x + w, y + h), fill=C(c)); r = min(w, h) // 3; cx, cy = x + w // 2, y + h // 2
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ink); d.line((cx - r - 2, cy, cx + r + 2, cy), fill=ink); d.line((cx, cy - r - 2, cx, cy + r + 2), fill=ink)
            if w > h: d.ellipse((x + 3, y + 3, x + 7, y + 7), outline=ink); d.line((x + 3, y + h - 3, x + w - 6, y + h - 3), fill=ink)
            else: d.line((x + 3, y + 3, x + w - 3, y + 3), fill=ink); [d.line((x + 3, y + h - 3 - 2 * k, x + w - 4 - k * 3 % 5, y + h - 3 - 2 * k), fill=ink) for k in range(2)]
            d.point((x + 1, y + 1), fill=C('c03028')); d.point((x + w - 1, y + 1), fill=C('c03028'))
    return frame(draw(a, f, False), dado('board', '7a5630', None, 10), '5a3c20', '44301c')


@design('curtain')
def _():
    Y, X = np.mgrid[0:64, 0:32]; t = X + 1.3 * np.sin(Y / 32 * 2 * math.pi) * (X % 32 > 0); s = .5 + .5 * np.sin(t * 2 * math.pi / 8)
    a = hx('8a1a24') * (.62 + .62 * s ** 1.4)[..., None] * (1 + .06 * (pn(64, 32, 3, 3) - .5))[..., None]
    a[56:60] = hx('d8a040') * (.7 + .4 * s[56:60])[..., None]; a[60:64][:, ::2] = hx('d8a040') * .8; a[:5] = hx('d8a040') * (.8 + .25 * s[:5])[..., None]; a[5] *= .6
    return frame(a, dado('panel', '3a1614', 'a87234', 11), 'c8973f', '2a100e')


@design('envelopes')
def _():
    a = plain('7a8f9c', 64, 32, .07, 12)
    for i, (x, y) in enumerate(((2, 2), (18, 10), (3, 19), (17, 28), (1, 37), (18, 45), (3, 54))): sprite(a, ENV, {'e': ('f4ead2', 'eadcc0', 'f0e4e0')[i % 3], 'd': 'b8a488', 'v': ('7a4aa0', 'b03040')[i % 2]}, x, y)
    return frame(a, dado('panel', '4c2c1c', '9a6a34', 12), 'c8973f', '2e1a10')


@design('candy')
def _():
    a = stripes('fbf1ea', 'f3b3bf', 8, 'e88a9c', 13)
    for i, (x, y) in enumerate(((0, 4), (16, 14), (0, 25), (16, 36), (0, 47), (16, 57))): sprite(a, CANDY if i % 2 else LOLLY, {'r': ('d8344a', '3a9aa8', 'e89a2a')[i % 3], 'w': 'fff8f0', 'p': 'f2c23e', 's': 'e8d8b8'}, x + (0 if i % 2 else 2), y - (0 if i % 2 else 2))
    return frame(a, dado('panel', 'f6ece4', 'e58a9c', 13), 'e58a9c', 'f0d8d0', 'd8344a')


@design('sky')
def _():
    a = np.tile(plain('8fc0dc', 64, 32, .05, 14), (1, 3, 1)); g = np.linspace(.92, 1.08, 64)[:, None, None]; a *= g
    def f(d, o):
        for x, y, s in ((14, 14, 1.), (52, 30, 1.25), (80, 10, .8), (22, 46, .9), (74, 50, 1.)):
            for dx, dy, r in ((-7, 1, 4), (0, -2, 6), (7, 1, 4.5), (0, 2, 5)): d.ellipse((x + o + (dx - r) * s, y + (dy - r * .7) * s, x + o + (dx + r) * s, y + (dy + r * .7) * s), fill=C('f6fafa'))
    a = draw(a, f)
    for x, y in ((34, 8), (64, 18), (40, 44), (90, 36), (4, 30)): sprite(a, BIRDS, {'w': '3c5a78'}, x, y)
    return frame(a, dado('board', 'f0ede2', None, 14), 'f6f2e6', 'd8d2c2')


@design('zellij')
def _():
    Y, X = np.mgrid[0:64, 0:32]; x, y = (X % 32) - 15.5, (Y % 32) - 15.5; r1 = np.maximum(abs(x), abs(y)); r2 = (abs(x) + abs(y)) * .7071; st = np.maximum(np.minimum(r1, r2 * 1.02), 0)
    a = plain('e9dfc6', 64, 32, .05, 15); a[st < 13] = hx('1f6a70') * 1.; a[st < 11.6] = hx('e9dfc6'); a[st < 10.6] = hx('2a8a8a'); m = np.maximum(r1, r2 * 1.02); a[m < 7.4] = hx('d8963a'); a[m < 6.2] = hx('f1e6cc'); a[m < 4.6] = hx('1f5a78'); a[m < 1.8] = hx('f0c860')
    c = np.minimum(abs(abs(x) - 15.5), abs(abs(y) - 15.5)); a[(r1 > 11) & (r2 > 17.6)] = hx('b84a32'); a[(r1 > 11) & (r2 > 19)] = hx('e0a24a'); a *= (.95 + .1 * h3(X // 2, Y // 2, 1, 15))[..., None]
    return frame(a, dado('tile', '1f6a70', 'efe6d2', 15), 'e0c48a', '1c4a50', 'd8963a')


@design('kilim')
def _():
    Y, X = np.mgrid[0:64, 0:32]; u = abs((X % 16) - 7.5); v = abs((Y % 21) - 10); m = (u + v * .8); a = np.zeros((64, 32, 3))
    for lim, c in ((99, '7a1e1e'), (11, 'd8953a'), (9.4, '1f3a5a'), (7.4, 'efe0b8'), (5.8, 'a8322a'), (3, 'd8953a')): a[m < lim] = hx(c)
    a *= (.88 + .2 * ((X + Y) % 2) * .5 + .12 * h3(X, Y // 2, 2, 16))[..., None]; a[:6] = np.where(((X[:6] // 2 + Y[:6] // 2) % 2 == 0)[..., None], hx('efe0b8'), hx('1f3a5a')); a[58:] = a[:6]
    return frame(a, dado('panel', '5a1c18', 'b8742e', 16), 'b8742e', '321010')


@design('bluewash')
def _():
    a = plain('8db6c4', 64, 32, .16, 17); k = pn(64, 32, 6, 17); a = a * (.94 + .12 * k)[..., None]; a[k > .82] = a[k > .82] * .5 + hx('e8e6da') * .5
    return frame(a, dado('wash', '3f7a94', None, 17), 'dcd6c4', '8a7a62')


@design('ochrewash')
def _():
    a = plain('ddb878', 64, 32, .16, 18); k = pn(64, 32, 7, 18); a[k > .8] = a[k > .8] * .45 + hx('ece0c4') * .55
    return frame(a, dado('wash', '9a4a30', None, 18), 'c89a5a', '7a5a40')


@design('greenwash')
def _():
    a = plain('b4c8a0', 64, 32, .16, 19); k = pn(64, 32, 7, 19); a[k > .8] = a[k > .8] * .45 + hx('ebe6d2') * .55
    return frame(a, dado('wash', '4a7a5c', None, 19), 'dcd6c4', '7a6a52')


def _news(seed, ads=(), age=0.):
    """Old newspapers pasted over the boards, column by column, a few pictures among the lines."""
    a = np.tile(plain('b09468', 64, 32, .1, seed), (1, 3, 1)); r = np.random.default_rng(seed)
    def f(d, o):
        for i in range(14):
            w, h = int(r.integers(18, 30)), int(r.integers(20, 34)); x, y = int(r.integers(-6, 84)), int(r.integers(-8, 52)); c = ('e4d6ae', 'dccb9c', 'e9dfbf', 'd3bf8c')[int(r.integers(4))]; d.rectangle((x, y, x + w, y + h), fill=C(c), outline=C('b49c6c'))
            d.rectangle((x + 2, y + 2, x + w - 2, y + 4), fill=C('4a4034')); n = (w - 3) // 8
            for q in range(n):
                X = x + 2 + q * 8
                for k in range(y + 7, y + h - 1, 2):
                    if r.random() < .93: d.line((X, k, X + int(r.integers(4, 7)), k), fill=C('8c7e62'))
            if r.random() < .6: q = int(r.integers(8, 14)); X, Y = x + 2, y + 7; d.rectangle((X, Y, X + q, Y + 9), fill=C('8a7c60')); d.ellipse((X + q / 2 - 2, Y + 1, X + q / 2 + 2, Y + 5), fill=C('3e3428')); d.rectangle((X + q / 2 - 4, Y + 6, X + q / 2 + 4, Y + 9), fill=C('3e3428'))
        for x, y, w, h, c, k in ads:
            d.rectangle((x, y, x + w, y + h), fill=C(c), outline=C('3a2a20')); d.ellipse((x + w / 2 - 5, y + h / 2 - 6, x + w / 2 + 5, y + h / 2 + 4), fill=C(k)); d.rectangle((x + 2, y + h - 4, x + w - 2, y + h - 3), fill=C('fff4d8'))
    a = draw(a, f, False); k = np.tile(pn(64, 32, 8, seed), (1, 3)); a *= (.96 + .1 * k)[..., None]
    if age: m = np.clip((k - .5) * 3, 0, 1)[..., None] * age; a = a * (1 - m) + hx('6e6444') * m
    return a


@design('news')
def _(): return frame(_news(20, ((40, 18, 18, 26, 'b83a2c', 'f0c23e'),)), dado('board', '8a6a44', None, 20), '6e5030', '55401f')


@design('news_b')
def _(): return frame(_news(21, ((8, 26, 20, 24, '2f6a4a', 'f2cf4a'), (66, 8, 16, 22, 'e8b23a', 'b03028'))), dado('board', '6f7a52', None, 21), '5a5a3a', '46482c')


@design('news_old')
def _(): return frame(_news(22, (), .7), dado('board', '5c5a40', None, 22), '4a4630', '3a3826')


@design('stars')
def _():
    a = plain('1f2a5a', 64, 32, .14, 23); Y, X = np.mgrid[0:64, 0:32]; m = h3(X, Y, 3, 23) > .985; a[m] = hx('cfd8f0')
    for i, (s, x, y) in enumerate(((STAR8, 3, 3), (MOON, 19, 9), (STAR8, 12, 24), (STAR8, 25, 33), (MOON, 4, 40), (STAR8, 18, 52))): sprite(a, s, {'y': 'e8bc50', 'w': 'fff4c8', 'o': 'b08430'}, x, y)
    def f(d, o):
        for p, q in (((6, 6), (22, 12)), ((22, 12), (15, 27)), ((15, 27), (28, 36)), ((28, 36), (21, 55)), ((7, 43), (21, 55))): d.line((p[0] + o, p[1], q[0] + o, q[1]), fill=C('8fa0d0', 70))
    return frame(draw(a, f), dado('panel', '2a2038', 'b8883a', 23), 'c8973f', '181226', 'e8bc50')


@design('zodiac')
def _():
    a = np.tile(plain('241a34', 64, 32, .16, 24), (1, 3, 1))
    def f(d, o):
        g = C('caa04a')
        for r in (27, 25, 17, 6): d.ellipse((48 - r, 31 - r, 48 + r, 31 + r), outline=g)
        for k in range(12): t = k * math.pi / 6; d.line((48 + 17 * math.cos(t), 31 + 17 * math.sin(t), 48 + 25 * math.cos(t), 31 + 25 * math.sin(t)), fill=g); t += math.pi / 12; d.rectangle((48 + 21 * math.cos(t) - 1, 31 + 21 * math.sin(t) - 1, 48 + 21 * math.cos(t) + 1, 31 + 21 * math.sin(t) + 1), fill=C(('f0d890', 'c85a4a', '6ab0b8')[k % 3]))
        for k in range(8): t = k * math.pi / 4 + .2; d.line((48 + 6 * math.cos(t), 31 + 6 * math.sin(t), 48 + 15 * math.cos(t), 31 + 15 * math.sin(t)), fill=C('e8c060'))
        d.ellipse((44, 27, 52, 35), fill=C('e8c060'))
        for x, y in ((8, 10), (14, 34), (5, 54), (88, 8), (80, 30), (90, 50), (20, 6), (74, 58)): d.line((x - 2, y, x + 2, y), fill=C('f0dca0')); d.line((x, y - 2, x, y + 2), fill=C('f0dca0'))
    return frame(draw(a, f, False), dado('panel', '14101e', '8a6a34', 24), 'a87c3a', '0c0a14', 'caa04a')


@design('eyes')
def _():
    a = damask('5a2050', '742c66', '8a3a78', 25)
    for i, (x, y) in enumerate(((2, 6), (18, 18), (2, 30), (18, 42), (2, 54))): sprite(a, EYE, {'w': 'efe2c8', 'b': ('3a8ab0', '4a9a6a')[i % 2], 'k': '14101c', 't': '8ac8e0'}, x + 1, y)
    return frame(a, dado('panel', '3c1436', 'c89a4a', 25), 'c89a4a', '240c20', 'c89a4a')


@design('hands')
def _():
    a = plain('9a3424', 64, 32, .1, 26)
    for i, (x, y) in enumerate(((3, 4), (19, 15), (3, 26), (19, 37), (3, 48))): sprite(a, HAND if i % 2 else [q[::-1] for q in HAND], {'h': 'e8b88a', 'r': 'a02a20'}, x, y)
    for x, y in ((22, 6), (6, 18), (22, 28), (6, 40), (22, 50)): sprite(a, ('.y.', 'yyy', '.y.'), {'y': 'e8b03e'}, x, y)
    return frame(a, dado('panel', '5a1c14', 'c88a3a', 26), 'c88a3a', '380f0a', 'e8b03e')


@design('cups')
def _():
    a = plain('4a3222', 64, 32, .1, 27)
    for i, (x, y) in enumerate(((3, 3), (19, 13), (3, 24), (19, 35), (3, 45), (19, 54))): sprite(a, CUP, {'c': ('e8d8b4', 'c86a3a', '3a8a88')[i % 3], 'n': '1c100a', 's': 'a88a68'}, x, y)
    return frame(a, dado('panel', '2f6a66', 'd8b060', 27), 'd8b060', '1c3a3a', 'd8b060')


@design('jungle')
def _():
    a = np.tile(plain('e8c25a', 64, 32, .07, 28), (1, 3, 1))
    def f(d, o):
        for x, y, s, n in ((12, 60, 1, 7), (44, 40, -1, 6), (70, 62, 1, 7), (92, 34, -1, 6)):
            for k in range(n):
                t = -math.pi * (k + .5) / n; ex, ey = x + o + 19 * math.cos(t), y + 17 * math.sin(t)
                for q in range(3): d.line((x + o, y, ex, ey + q - 1), fill=C(('2f6a3a', '3f8a48', '2a5a34')[q]))
                for m in range(3, 10): px, py = x + o + (ex - x - o) * m / 10, y + (ey - y) * m / 10; d.line((px, py, px + 2 * math.cos(t + 1.2), py + 3), fill=C('4a9a50'))
    a = draw(a, f)
    for x, y, p in ((24, 4, 'c02a28'), (56, 14, '2a6ac0'), (82, 2, 'c02a28')): sprite(a, MACAW, {'r': p, 'w': 'fff4e0', 'k': '1c1410', 'y': 'f0c030', 'b': '2a6ac0' if p != '2a6ac0' else 'e8b030'}, x, y)
    for x, y in ((40, 6), (6, 14), (72, 26), (30, 32)): sprite(a, ('.r.r.', 'rryrr', '.ryr.', 'rryrr', '.r.r.'), {'r': 'd84a5a', 'y': 'f8e08a'}, x, y)
    return frame(a, dado('board', '2f7a7a', None, 28), 'f0dc9a', '1c4a4a')


@design('pomegranate')
def _():
    a = plain('f0e2c4', 64, 32, .07, 29); R_ = {'r': 'b83c30', 'o': 'd86a3a', 'g': '3f7a58', 'y': 'e0a83a'}; P_ = ('...y.y...', '....y....', '...rrr...', '..rroorr.', '.rroyyorr', '.rroyyorr', '..rroorr.', '...rrr...', '.g..g..g.', 'ggg.g.ggg', '.gggggg..'.replace('gggggg', 'ggggggg')[:9], '....g....')
    for x, y in ((3, 3), (19, 18), (3, 34), (19, 49)): sprite(a, P_, R_, x, y)
    a[0:3] = hx('b83c30'); X = np.arange(32); a[3, X % 4 < 2] = hx('3f7a58'); a[61:64] = hx('b83c30'); a[60, X % 4 < 2] = hx('3f7a58')
    return frame(a, dado('tile', '2f7a68', 'f0e2c4', 29), 'd8b06a', '1c4a40')


def _sprigs(g, r, seed, lf='6f9a5a', dd=('panel', 'efe7da', None), rail='efe7da', skirt='d8cbb6'):
    a = plain(g, 64, 32, .06, seed)
    for i, (x, y) in enumerate(((3, 2), (19, 13), (3, 24), (19, 35), (3, 45), (19, 54))): sprite(a, SPRIG if i % 2 else [q[::-1] for q in SPRIG], {'r': r, 'y': 'f4d06a', 'g': lf, 'l': lf}, x, y)
    return frame(a, dado(*dd, seed), rail, skirt)


@design('sprig_rose')
def _(): return _sprigs('f1d9cc', 'c84a5e', 30, dd=('board', 'e9d5c4', None), rail='f6e8da')


@design('sprig_blue')
def _(): return _sprigs('c8d8e2', 'c0455a', 31, '55806a', ('board', 'a8433a', None), 'e8dcc8', '6a241e')


@design('sprig_terra')
def _(): return _sprigs('e4b48c', '9a3a2c', 32, '5c7a4c', ('panel', '7a4a2a', 'c08a4a'), 'c08a4a', '4a2a16')


@design('sprig_yellow')
def _(): return _sprigs('f0dfa4', 'c8583a', 33, '5f8a52', ('board', '3f7a6c', None), 'f4ead0', '264a42')


@design('boats')
def _():
    a = plain('d9e6e4', 64, 32, .05, 34); Y, X = np.mgrid[0:64, 0:32]
    for y0 in (12, 33, 54): m = abs(Y - (y0 + 1.4 * np.sin(X * math.pi / 4))) < .7; a[m] = hx('4a8ab0'); m = abs(Y - (y0 + 4 + 1.2 * np.sin(X * math.pi / 4 + 2))) < .6; a[m] = hx('8ab8cc')
    for x, y, b in ((3, 2, 'c0402e'), (19, 23, '2f6a4a'), (4, 44, 'd8983a')): sprite(a, BOAT, {'w': 'fffaf0', 'k': '6a4a2a', 'b': b}, x, y)
    return frame(a, dado('board', '4f86a4', None, 34), 'f4efe0', '2f5a74')


@design('fishes')
def _():
    a = plain('e6cf8e', 64, 32, .07, 35)
    for i, (x, y) in enumerate(((2, 5), (18, 14), (3, 24), (19, 33), (1, 43), (17, 52))): sprite(a, FISHS if i % 2 else [q[::-1] for q in FISHS], {'f': ('3a7aa0', 'c85a3a', '3a8a72')[i % 3], 't': ('2a5a7a', '9a3a26', '2a6a54')[i % 3], 'k': 'fff4e0'}, x, y)
    return frame(a, dado('board', '2f7a78', None, 35), 'f0e2b8', '1e4a4a')


@design('cuir')
def _(): return frame(damask('4a2a18', '8a5a2a', 'e0b04a', 36, True), dado('panel', '3a1f12', '9a6a34', 36), 'b8863c', '20110a', 'd8a848')


@design('cuir_red')
def _(): return frame(damask('5e1a1c', '8a3428', 'd8a848', 37, True), dado('panel', '32120f', '9a6a34', 37), 'b8863c', '1c0a08', 'd8a848')


@design('toile')
def _():
    a = np.tile(plain('f1e8d6', 64, 32, .05, 38), (1, 3, 1)); B = '4a6a9a'
    def f(d, o):
        def tree(x, y, s=1):
            d.line((x + o, y, x + o, y - 12 * s), fill=C(B)); [d.ellipse((x + o + q * s - 4 * s, y - 12 * s + j * s - 3 * s, x + o + q * s + 4 * s, y - 12 * s + j * s + 3 * s), fill=C(c)) for q, j, c in ((-4, 1, '7a94b8'), (4, 0, B), (0, -4, '6a88b0'))]
        tree(14, 24); tree(66, 58); tree(84, 24, .8); d.line((2 + o, 25, 40 + o, 25), fill=C('8aa0c0')); d.line((52 + o, 59, 92 + o, 59), fill=C('8aa0c0')); d.line((6 + o, 50, 40 + o, 50), fill=C('8aa0c0'))
        d.polygon([(26 + o, 25), (26 + o, 17), (31 + o, 12), (36 + o, 17), (36 + o, 25)], fill=C('9ab0cc'), outline=C(B)); d.rectangle((30 + o, 20, 32 + o, 25), fill=C(B))
        for x, y in ((76, 58), (82, 59)): d.line((x + o, y, x + o, y - 7), fill=C(B)); d.ellipse((x + o - 1, y - 10, x + o + 1, y - 7), fill=C(B)); d.line((x + o - 2, y - 5, x + o + 2, y - 5), fill=C(B))
        d.polygon([(10 + o, 50), (13 + o, 53), (30 + o, 53), (34 + o, 50)], fill=C(B)); d.line((21 + o, 50, 21 + o, 36), fill=C(B)); d.polygon([(22 + o, 37), (22 + o, 48), (32 + o, 48)], fill=C('9ab0cc'))
    a = draw(a, f)
    for x, y in ((48, 8), (56, 14), (44, 40), (90, 40)): sprite(a, BIRDS, {'w': B}, x, y)
    return frame(a, dado('panel', '8aa2bc', 'dfe6ea', 38), 'eef0ec', '6a829c')


@design('suits')
def _():
    a = damask('1f4a32', '2a5c40', '2a5c40', 39)
    for i, (x, y) in enumerate(((5, 5), (21, 13), (5, 21), (21, 29), (5, 37), (21, 45), (5, 53))): sprite(a, SUITS[i % 4], {'k': ('d8433a', 'e8d8a8', 'd8433a', 'e8d8a8')[i % 4]}, x, y)
    return frame(a, dado('panel', '5e1f1a', 'c08a3a', 39), 'c08a3a', '34100c', 'c08a3a')


@design('fair')
def _():
    a = stripes('f0e0bc', 'c23a30', 8, None, 40); X = np.arange(32)
    for y in range(9): a[y] = np.where(((X % 16 - 7.5) ** 2 / 64 + y * y / 64. < 1)[:, None], hx('2a5a8a'), a[y])
    for x, y in ((12, 22), (28, 40), (12, 54)): sprite(a, STAR8, {'y': 'f0c040', 'w': 'fff4c8'}, x - 4 + 8, y)
    return frame(a, dado('board', '2a5a8a', None, 40), 'f0c040', '1a3450', 'f0c040')


@design('burgundy')
def _(): return frame(stripes('6a2230', '7e2c3a', 4, None, 41) * .5 + damask('74283a', 'a8505a', 'd8a848', 41, True) * .5, dado('panel', '3c2014', '9a6a34', 41), 'b8863c', '22110a', 'd8a848')


@design('posters')
def _():
    a = np.tile(plain('8a6a48', 64, 32, .14, 42), (1, 3, 1))
    def f(d, o):
        for x, y, w, h, c, k, s in ((3, 6, 24, 34, 'd8a83a', 'b02a24', 0), (30, 2, 20, 28, '2f6a8a', 'f0dca8', 1), (53, 9, 27, 38, 'c03a2a', 'f4d878', 2), (32, 33, 19, 27, 'e8d8b0', '3a5a3a', 1), (6, 43, 22, 18, '3a7a5a', 'f0dca8', 0), (82, 4, 13, 26, 'e8c860', '6a2a5a', 1), (80, 34, 15, 25, 'dcccb0', 'b03a2a', 2)):
            d.rectangle((x, y, x + w, y + h), fill=C(c), outline=C('4a3018')); cx, cy = x + w / 2, y + h * .45
            if s == 0: d.ellipse((cx - w * .3, cy - w * .3, cx + w * .3, cy + w * .3), fill=C(k)); d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=C(c))
            if s == 1: d.polygon([(cx, cy - h * .3), (cx + w * .3, cy + h * .2), (cx - w * .3, cy + h * .2)], fill=C(k)); d.ellipse((cx - 2, cy - h * .36, cx + 2, cy - h * .24), fill=C(k))
            if s == 2: d.rectangle((cx - 3, cy - 3, cx + 3, cy + 9), fill=C(k)); d.ellipse((cx - 3, cy - 10, cx + 3, cy - 4), fill=C(k)); d.line((cx - 9, cy - 6, cx, cy + 1), fill=C(k)); d.line((cx + 9, cy - 6, cx, cy + 1), fill=C(k))
            d.rectangle((x + 2, y + h - 5, x + w - 2, y + h - 4), fill=C('f8ecc8')); d.rectangle((x + 4, y + h - 3, x + w - 4, y + h - 3), fill=C('f8ecc8')); d.rectangle((x + 2, y + 2, x + w - 2, y + 3), fill=C('f8ecc8'))
    a = draw(a, f, False); k = np.tile(pn(64, 32, 7, 42), (1, 3)); a[k > .84] = hx('8a6a48') * .95
    return frame(a, dado('board', '6e5030', None, 42), '55401f', '44301c')


@design('whitetile')
def _():
    Y, X = np.mgrid[0:64, 0:32]; a = plain('f1efe6', 64, 32, .04, 43); o = (Y // 8 % 2) * 8; m = (Y % 8 == 0) | ((X + o) % 16 == 0); a *= (.97 + .06 * h3((X + o) // 16, Y // 8, 1, 43))[..., None]; a[m] *= .82; a[(Y % 8 == 1) & ~m] *= 1.03
    for y in (8, 9): a[y] = np.where((X[y] % 8 < 4)[:, None], hx('2f6aa0'), hx('e9f0f2'))
    a[7] = a[10] = hx('2f6aa0')
    return frame(a, dado('square', '2f6aa0', None, 43), 'd8a848', '2a4a6a')


@design('greentile')
def _():
    Y, X = np.mgrid[0:64, 0:32]; a = plain('e6e8dc', 64, 32, .04, 44); m = (Y % 8 == 0) | (X % 8 == 0); a *= (.95 + .08 * h3(X // 8, Y // 8, 1, 44))[..., None]; a[m] *= .84; a[:9] = plain('d8dcc8', 9, 32, .05, 44); k = pn(64, 32, 6, 9); a[k > .86] *= .9
    return frame(a, dado('square', '3f7a62', None, 44), '3f7a62', '2a5244')


@design('chilli')
def _():
    a = plain('d8862e', 64, 32, .1, 45); a[:, 7] = a[:, 8] = hx('5f7a34') * .9; a[:, 23] = a[:, 24] = hx('5f7a34') * .9
    for i, (x, y) in enumerate(((8, 2), (24, 12), (0, 18), (16, 27), (8, 34), (24, 44), (0, 50))): sprite(a, CHILI if i % 3 else [q[::-1] for q in CHILI], {'g': '4f7a34', 'r': ('b82418', 'd8401e', 'e8b02a')[i % 3]}, x, y)
    return frame(a, dado('tile', 'a83a24', 'f0dca4', 45), 'e8c060', '4a1c12', 'e8c060')


@design('boots')
def _():
    a = plain('ecdcc0', 64, 32, .06, 46)
    for i, (x, y) in enumerate(((3, 4), (20, 11), (4, 20), (19, 28), (3, 36), (20, 43), (4, 52))): sprite(a, BOOT if i % 2 else SHOE, {'b': ('7a3a20', '3a3a4a')[i % 4 == 1], 'k': '2a1a14', 'r': ('b8342c', '2f6a7a')[i % 4 == 2]}, x, y)
    return frame(a, dado('panel', '8a2f28', 'd89a4a', 46), 'd89a4a', '4a1614', 'b8342c')


@design('waterline')
def _():
    a = np.tile(damask('c4ccb0', 'a4b494', 'a4b494', 47), (1, 3, 1)); Y, X = np.mgrid[0:64, 0:96]; k = np.tile(pn(64, 32, 6, 47), (1, 3)); lv = 26 + 2.2 * (k - .5) * 4
    a[Y > lv] = a[Y > lv] * .62 + hx('6c7048') * .38
    for t, f in ((0, .55), (6, .78), (13, .86), (21, .8), (30, .88)): a[abs(Y - lv - t) < .8] *= f
    m = (Y > lv + 6) & (np.tile(pn(64, 32, 4, 48), (1, 3)) > .7); a[m] = hx('4a5a3a') * (.8 + .4 * h3(X, Y, 1, 2))[m][:, None]
    d = dado('board', '4c5a44', None, 47); d *= (.85 + .3 * pn(32, 32, 4, 49))[..., None]; return frame(a, d, '5c5a40', '3a3a2a')


def _mouldy(p, dd, seed, peel='b49a78'):
    """An old paper after four years of rain: tide marks, black spots, strips hanging off."""
    a = np.tile(p, (1, 3, 1)); Y, X = np.mgrid[0:64, 0:96]; k = np.tile(pn(64, 32, 9, seed), (1, 3)) + .25 * (np.tile(pn(64, 32, 3, seed + 1), (1, 3)) - .5); g = a.mean(-1, keepdims=True); a = a * .62 + g * .2 + hx('7c8060') * .18
    s = np.clip((k - .52 + (Y - 32) / 150) * 4, 0, 1)[..., None]; a = a * (1 - .5 * s) + hx('4f5a3c') * .5 * s; m = (h3(X, Y, 2, seed) > .9) & (k + (Y - 32) / 160 > .6); a[m] = hx('2c3224')
    r = np.random.default_rng(seed)
    for _ in range(4):
        x, w, l = int(r.integers(0, 88)), int(r.integers(5, 12)), int(r.integers(14, 40)); jag = (r.random(w) * 6).astype(int)
        for i in range(w): a[2:l + jag[i], (x + i) % 96] = hx(peel) * (.86 + .2 * h3(np.arange(2, l + jag[i]) // 2, x + i, 1, seed))[:, None]; a[l + jag[i]:l + jag[i] + 2, (x + i) % 96] *= .5
    d = np.tile(dd, (1, 3, 1)); kk = np.tile(pn(32, 32, 7, seed + 4), (1, 3)); m = np.clip((kk - .4) * 2.4, 0, 1)[..., None]; d = d * (1 - .5 * m) + hx('4a5a38') * .5 * m; return a, d


@design('mould_green')
def _(): a, d = _mouldy(damask('5a7a68', '7c9a80', 'c8b878', 50, True), dado('panel', '4a4632', None, 50), 50); return frame(a, d, '5a5238', '34301f')


@design('mould_rose')
def _(): a, d = _mouldy(damask('a07870', 'c09a88', 'd0b890', 51, True), dado('panel', '5a4230', None, 51), 51); return frame(a, d, '6a5438', '3a2c1c')


@design('mould_stripe')
def _(): a, d = _mouldy(stripes('9a9a88', '7c7c74', 4, None, 52), dado('board', '5c5038', None, 52), 52, 'a08a68'); return frame(a, d, '5a4c32', '382e1c')


@design('crape')
def _(): a, d = _mouldy(stripes('8a8294', 'a49cac', 8, '5a5264', 53), dado('panel', '3a3440', None, 53), 53, 'b0a088'); return frame(a, d, '4a4250', '2a2430')


@design('faded')
def _():
    a = stripes('a08c60', '8c9068', 8, 'c8b078', 54); g = a.mean(-1, keepdims=True); a = a * .7 + g * .3; k = pn(64, 32, 8, 54); a *= (.9 + .2 * k)[..., None]
    for x, y in ((2, 8), (18, 24), (2, 40), (18, 55)): sprite(a, SPRIG, {'r': 'a8705a', 'y': 'c8b078', 'g': '6a7450', 'l': '6a7450'}, x, y)
    return frame(a, dado('panel', '5a4228', 'a08048', 54), 'a08048', '33240f')


@design('faded_rose')
def _():
    a = plain('c4a890', 64, 32, .1, 55); k = pn(64, 32, 8, 55); a *= (.9 + .2 * k)[..., None]
    for i, (x, y) in enumerate(((3, 2), (19, 13), (3, 24), (19, 35), (3, 45), (19, 54))): sprite(a, SPRIG, {'r': 'a86a62', 'y': 'd0b888', 'g': '7c8262', 'l': '7c8262'}, x, y)
    return frame(a, dado('board', '7a6040', None, 55), '6a5030', '4a381f')


@design('ironplate')
def _():
    Y, X = np.mgrid[0:64, 0:32]; a = plain('565b64', 64, 32, .12, 56); a[(X == 0) | (Y % 32 == 0)] *= .5; a[(X == 1) | (Y % 32 == 1)] *= 1.2
    for x in (4, 12, 20, 28):
        for y in (4, 28, 36, 60): a[y:y + 2, x:x + 2] *= 1.5; a[y + 2, x:x + 2] *= .5
    return frame(a, dado('iron', '4c515a', None, 56), '3a3e46', '2c3038')


@design('bluetile')
def _():
    Y, X = np.mgrid[0:64, 0:32]; x, y = (X % 16) - 7.5, (Y % 16) - 7.5; r = np.hypot(x, y); t = np.arctan2(y, x); a = plain('eef0ea', 64, 32, .03, 57); f = r < 3.4 + 2.4 * abs(np.cos(2 * t)); a[f] = hx('2a5aa0'); a[r < 2.2] = hx('e8b84a'); a[(abs(abs(x) - 7.5) < 1) | (abs(abs(y) - 7.5) < 1)] = hx('b8c4cc'); c = (abs(x) > 5) & (abs(y) > 5); a[c & (abs(x) + abs(y) > 11.6)] = hx('4a84c0')
    a *= (.95 + .1 * h3(X // 16, Y // 16, 1, 57))[..., None]
    return frame(a, dado('tile', '2a5aa0', 'eef0ea', 57), 'e8c87a', '1c3460', 'e8b84a')


@design('suntile')
def _():
    Y, X = np.mgrid[0:64, 0:32]; x, y = (X % 16) - 7.5, (Y % 16) - 7.5; r = np.hypot(x, y); t = np.arctan2(y, x); a = plain('f2e4c4', 64, 32, .03, 58); a[r < 4.4 + 2.6 * abs(np.cos(4 * t)) ** 2] = hx('d8762e'); a[r < 3.6] = hx('f2e4c4'); a[r < 2.6] = hx('2f7a74'); a[(abs(abs(x) - 7.5) < 1) | (abs(abs(y) - 7.5) < 1)] = hx('b06a40')
    a *= (.95 + .1 * h3(X // 16, Y // 16, 1, 58))[..., None]
    return frame(a, dado('tile', 'c8602a', 'f2e4c4', 58), 'e8c87a', '5a2c14', 'd8762e')


@design('hammam')
def _():
    """Hot room: pointed niches of white and blue tile."""
    Y, X = np.mgrid[0:64, 0:32]; a = plain('e4ece6', 64, 32, .04, 59) * (.96 + .08 * h3(X // 4, Y // 4, 1, 59))[..., None]; u = abs(X - 15.5); top = 10 + (u / 11) ** 2 * 11
    ins = (u < 11) & (Y > top); e = (u < 13) & (Y > top - 4) & ~ins; a[e] = np.where(((X + Y) % 4 < 2)[..., None], hx('1f6a80'), hx('e8d8a0'))[e]; x, y = (X % 8) - 3.5, (Y % 8) - 3.5; m = abs(x) + abs(y); q = np.where((m < 2.6)[..., None], hx('f0e4b8'), np.where((m < 4)[..., None], hx('2a90a0'), hx('1c6078'))); a[ins] = q[ins]
    a[:5] = np.where(((X[:5] // 4) % 2 == 0)[..., None], hx('1f6a80'), hx('e8d8a0'))
    return frame(a, dado('tile', '1f7a88', 'f0ead0', 59), 'e8d8a0', '184a58')


@design('nightgold')
def _():
    a = damask('1a2444', '2c4078', 'c89a40', 60, True); return frame(a, dado('panel', '2a1a14', 'a87a34', 60), 'c8973f', '160d0a', 'c89a40')


@design('tealstar')
def _():
    a = plain('2c5e68', 64, 32, .1, 61)
    for i, (x, y) in enumerate(((4, 3), (20, 13), (4, 24), (20, 35), (4, 46), (20, 56))): sprite(a, STAR8 if i % 2 else MOON, {'y': 'dcb45a', 'w': 'fff0c0', 'o': 'a88438'}, x, y)
    return frame(a, dado('panel', '4a2c1c', 'a87a34', 61), 'c8973f', '2a180e', 'dcb45a')


@design('arabesque')
def _():
    a = damask('7e2a22', 'b8562e', 'e8b850', 62, True); return frame(a, dado('panel', '4a2414', 'c08a3a', 62), 'c89a4a', '2a120a', 'e8b850')


@design('arabgreen')
def _():
    a = damask('4a6a3c', '7a9450', 'e0c060', 63, True); return frame(a, dado('panel', '4c3018', 'b08a3a', 63), 'c0984a', '2c1a0c', 'e0c060')


@design('stamps')
def _():
    a = np.tile(plain('c8a470', 64, 32, .09, 64), (1, 3, 1))
    def f(d, o):
        for x in range(0, 96, 12): d.line((x, 0, x, 63), fill=C('8a6a40'))
        for x, y, w, h, c in ((6, 8, 26, 14, 'a83226'), (40, 22, 30, 16, '2a3a4a'), (72, 6, 20, 20, 'a83226'), (10, 38, 22, 18, '2a3a4a'), (60, 44, 28, 14, 'a83226')):
            d.rectangle((x, y, x + w, y + h), outline=C(c, 190)); [d.line((x + 3, y + 4 + 4 * k, x + w - 3 - k * 4, y + 4 + 4 * k), fill=C(c, 170)) for k in range(max(1, (h - 4) // 4))]
        d.polygon([(82, 32), (87, 40), (77, 40)], outline=C('2a3a4a', 200))
    return frame(draw(a, f, False), dado('board', '8a6a44', None, 64), '6e5030', '55401f')


FEATHER = ('.....ff', '....ffw', '...fffw', '..fffwf', '.ffffwf', '.fffwf.', 'ffffwf.', 'fffwf..', '.fwf...', '.wf....', 'w......', 'w......')
CAMEL = ('....c.....cc..', '...ccc...ccc..', '..ccccc.cc....', '.ccccccccc....', 'crrrrcccc.....', '.crrrccc......', '.cccccc.......', '.c.c.cc.......', '.c.c..c.......', '.c.c..c.......', '.k.k..k.......')
PALM = ('.gg...gg.', 'gggg.gggg', 'g..ggg..g', '.gg.t.gg.', '.g..t..g.', '....t....', '....tt...', '.....t...', '.....t...', '....tt...')


@design('feathers')
def _():
    a = plain('3f7a5c', 64, 32, .1, 65)
    for i, (x, y) in enumerate(((3, 1), (19, 11), (3, 22), (19, 33), (3, 43), (19, 52))): sprite(a, FEATHER if i % 2 else [q[::-1] for q in FEATHER], {'f': ('d8402e', '2a6ac0', 'f0b83a')[i % 3], 'w': ('f0b060', '8ac0e8', 'fff0b0')[i % 3]}, x, y)
    return frame(a, dado('board', 'c88a3a', None, 65), 'e8c060', '6a4418', 'd8402e')


@design('cameo')
def _():
    a = stripes('5e3a34', '6e463e', 8, 'a87c50', 66)
    def f(d, o):
        for x, y, s in ((4, 16, 1), (20, 48, -1)):
            d.ellipse((x + o - 7, y - 9, x + o + 7, y + 9), fill=C('e8dcc0'), outline=C('d0a04c')); d.ellipse((x + o - 3.5, y - 6, x + o + 3.5, y + 1), fill=C('1c1418')); d.polygon([(x + o - 6, y + 8), (x + o - 2, y + 1), (x + o + 2, y + 1), (x + o + 6, y + 8)], fill=C('1c1418')); d.point((x + o + 4 * s, y - 2), fill=C('1c1418'))
    a = draw(a, f)
    for x, y in ((17, 13), (1, 45)): sprite(a, STAR8, {'y': 'd0a04c', 'w': 'f4e0a8'}, x, y)
    return frame(a, dado('panel', '3a2018', 'a87a40', 66), 'c0924a', '22100c', 'd0a04c')


@design('greycurtain')
def _():
    Y, X = np.mgrid[0:64, 0:32]; s = .5 + .5 * np.sin((X + 1.1 * np.sin(Y / 32 * 2 * math.pi)) * 2 * math.pi / 10.667); a = hx('7a8c98') * (.72 + .5 * s ** 1.5)[..., None] * (1 + .05 * (pn(64, 32, 3, 67) - .5))[..., None]; a[:4] = hx('c8b27a') * (.8 + .3 * s[:4])[..., None]; a[60:] = hx('c8b27a') * (.7 + .3 * s[60:])[..., None]
    return frame(a, dado('board', 'b8b2a0', None, 67), 'd8d0b8', '7a7466')


@design('arabblue')
def _(): return frame(damask('1f3f5a', '3a6a80', 'e0a848', 68, True), dado('panel', '5a2a18', 'c08a3a', 68), 'c89a4a', '32150c', 'e0a848')


@design('camels')
def _():
    a = np.tile(plain('f2d79c', 64, 32, .05, 69), (1, 3, 1)); Y, X = np.mgrid[0:64, 0:96]
    for y0, f, c in ((26, 1, 'e6bd78'), (56, 1, 'e6bd78')): a[Y > y0 + 3 * np.sin(X * 2 * math.pi / 48 * f)] = hx(c); a[(Y > y0 + 9) & (Y < y0 + 11)] = hx('f2d79c')
    a[Y < 33] = np.where((Y[Y < 33] > 29)[:, None], hx('f2d79c'), a[Y < 33])
    for x, y in ((4, 15), (22, 13), (52, 16), (30, 45), (62, 43), (80, 46)): sprite(a, CAMEL, {'c': 'a8703a', 'r': ('c03a2e', '2f7a78', '7a4aa0')[(x + y) % 3], 'k': '6a4424'}, x, y)
    for x, y in ((40, 14), (74, 12), (12, 44), (50, 42)): sprite(a, PALM, {'g': '4a8a4a', 't': '7a5430'}, x, y)
    for x, y in ((84, 4), (10, 34)): sprite(a, STAR8, {'y': 'e0902e', 'w': 'fff0b0'}, x, y)
    return frame(a, dado('board', '3a7f88', None, 69), 'f0e4c0', '20505a', 'c03a2e')


@design('crypt')
def _():
    """Marble tablets, one a metre, with names nobody has read for a while."""
    Y, X = np.mgrid[0:64, 0:32]; a = plain('dcd8d0', 64, 32, .06, 85); v = abs(pn(64, 32, 12, 86) - .5) < .02; a[v] *= .84; e = np.minimum(np.minimum(X, 31 - X), np.minimum(Y % 32, 31 - Y % 32)); a[e == 0] *= .7; a[e == 1] *= 1.05; a[e == 3] = hx('b89a5a')
    for y0, w_ in ((10, 7), (15, 9), (20, 5), (42, 8), (47, 6), (52, 9)): a[y0, 16 - w_:16 + w_] = np.where((h3(np.arange(16 - w_, 16 + w_), y0, 1, 85) > .25)[:, None], hx('5a5048'), a[y0, 16 - w_:16 + w_])
    for y0 in (5, 37): a[y0 - 1:y0 + 3, 15:17] = hx('b89a5a'); a[y0, 13:19] = hx('b89a5a')
    return frame(a, dado('panel', '4a4a50', 'b89a5a', 85), 'b89a5a', '2c2c32')


@design('prints')
def _():
    """Darkroom: wet prints on three lines, pale faces in the red light."""
    a = np.tile(plain('3a1614', 64, 32, .2, 87), (1, 3, 1)); r = np.random.default_rng(87)
    def f(d, o):
        for y0 in (6, 26, 45):
            d.line((0, y0, 95, y0), fill=C('8a6a50'))
            for x in range(2, 92, 12):
                if r.random() < .12: continue
                k = int(r.integers(6)); h = 13 if k % 2 else 15; d.rectangle((x, y0 + 1, x + 9, y0 + h), fill=C('e0b8a0')); d.rectangle((x + 1, y0 + 2, x + 8, y0 + h - 2), fill=C(('8a4a3a', '6a322a', 'a8604c')[k % 3])); c = x + 4.5
                if k == 5: d.ellipse((c - 3, y0 + 4, c + 3, y0 + 10), fill=C('f0ccb0'))                                          # attempt no. 41: only light
                else: d.ellipse((c - 1.6, y0 + 3, c + 1.6, y0 + 7), fill=C('f0ccb0')); d.polygon([(c - 3.5, y0 + h - 2), (c - 1, y0 + 7), (c + 1, y0 + 7), (c + 3.5, y0 + h - 2)], fill=C('2a0e0c'))
                d.rectangle((x + 4, y0 - 1, x + 5, y0 + 1), fill=C('d8a070'))
    return frame(draw(a, f, False), dado('board', '2a1210', None, 87), '4a2018', '160806')


# ------------------------------------------------------------------ ceilings, 3 x 3 m between the beams
CEIL = {}


def ceiling(name):
    def dec(fn): CEIL[name] = fn; return fn
    return dec


def _boards(col, seed, dirt=.0):
    Y, X = np.mgrid[0:96, 0:96]; b = X // 8; a = plain(col, 96, 96, .1, seed) * (.93 + .12 * h3(b, 0 * Y, 1, seed))[..., None] * (1 + .05 * np.sin(Y * .5 + b * 2.3 + 4 * pn(96, 96, 16, seed, 96)))[..., None]
    a[X % 8 == 0] *= .66; a[X % 8 == 1] *= 1.06; j = (Y + 37 * b) % 48 == 0; a[j] *= .72; a[((Y + 37 * b) % 48 == 2) & ((X % 8 == 2) | (X % 8 == 5))] *= .6
    if dirt:
        k = pn(96, 96, 16, seed + 2, 96) * .7 + pn(96, 96, 6, seed + 3, 96) * .3; m = np.clip((k - .5) * 4, 0, 1)[..., None] * dirt; a = a * (1 - m) + hx('5a4a34') * m
    return a


ceiling('white')(lambda: _boards('dcd6c6', 70))
ceiling('blue')(lambda: _boards('9dbfcc', 71))
ceiling('green')(lambda: _boards('a4bc98', 72))
ceiling('sooty')(lambda: _boards('b4a68a', 73, .55))


@ceiling('damp')
def _():
    a = _boards('a8a48e', 74, .35); k = pn(96, 96, 24, 75, 96) * .75 + pn(96, 96, 8, 76, 96) * .25
    for t, f in ((.56, .74), (.62, .84), (.69, .78)): a[abs(k - t) < .012] *= f
    a[k > .69] = a[k > .69] * .6 + hx('4e5a3a') * .4; return a


@ceiling('coffer')
def _():
    """Cream coffers with gilt mouldings and a rosette, one a metre."""
    Y, X = np.mgrid[0:96, 0:96]; x, y = X % 32 - 15.5, Y % 32 - 15.5; e = np.maximum(abs(x), abs(y)); a = plain('f0e6d2', 96, 96, .05, 77); a[(e < 12.6) & (e > 11.4)] = hx('d8a441'); a[(e <= 11.4) & (e > 10)] *= .8; a[e <= 10] = hx('d9a0a4') * .98; a[(e < 9) & (e > 8)] = hx('f2d9d0')
    r = np.hypot(x, y); t = np.arctan2(y, x); a[r < 4.2 + 2.2 * abs(np.cos(3 * t))] = hx('e2b659'); a[r < 3] = hx('fff0c0'); a[r < 1.4] = hx('b8762e'); a[e > 14.6] *= .9; return a


@ceiling('stars')
def _():
    """Joined woodwork in the Moorish manner: eight-pointed stars, red, blue and gold."""
    Y, X = np.mgrid[0:96, 0:96]; x, y = X % 32 - 15.5, Y % 32 - 15.5; r1, r2 = np.maximum(abs(x), abs(y)), (abs(x) + abs(y)) * .7071; st = np.minimum(r1, r2); a = plain('6a3c20', 96, 96, .12, 78)
    a[(st < 13.6)] = hx('d8a040'); a[st < 12.4] = hx('7a2a20'); a[st < 10.4] = hx('d8a040'); a[st < 9.4] = hx('1f4a5a'); m = np.maximum(r1, r2); a[m < 6.4] = hx('d8a040'); a[m < 5.2] = hx('a83a28'); a[m < 2.4] = hx('f4d880'); q = (r1 > 14.6) | (abs(abs(x) - abs(y)) < .8) & (m > 14); a[q] = hx('b87a34')
    c = (r1 > 11.5) & (r2 > 18.5); a[c] = hx('1f4a5a'); a[c & (r2 > 20)] = hx('d8a040'); return a * (.94 + .1 * h3(X // 2, Y // 2, 1, 79))[..., None]


@ceiling('tin')
def _():
    """Pressed tin from the banana years, painted cream."""
    Y, X = np.mgrid[0:96, 0:96]; x, y = X % 16 - 7.5, Y % 16 - 7.5; e = np.maximum(abs(x), abs(y)); r = np.hypot(x, y); a = plain('d8d4c4', 96, 96, .05, 80); lt = (x + y < 0)
    for q, f in ((7.5, .74), (6.5, 1.1), (5.5, .88)): m = abs(e - q) < .5; a[m] *= f
    m = abs(r - 4) < .7; a[m & lt] *= 1.12; a[m & ~lt] *= .78; a[r < 1.6] *= 1.1; a[(abs(abs(x) - abs(y)) < .6) & (r > 5) & (e < 6)] *= .85; return a


# ------------------------------------------------------------------ models
def _save(name, cells, boxes):
    """cells: [(x, y, 32x32 picture)] in metres from the middle; boxes: thin mouldings (x0, y0, x1, y1, depth, colour)."""
    ids, el, tex = {}, [], {}
    def page(im):
        k = im.tobytes()
        if k not in ids: ids[k] = f'{len(ids)}'; rp.texture(f'item/{name}_{ids[k]}', im); tex[ids[k]] = f'item/{name}_{ids[k]}'
        return '#' + ids[k]
    for x, y, im in cells: el.append(rp.box((8 + 16 * x, 8 + 16 * y, 8), (24 + 16 * x, 24 + 16 * y, 8), page(im), 'south', None, {'south': [0, 0, 16, 16]}))
    for x0, y0, x1, y1, dp, col in boxes:
        c = hx(col); Y, X = np.mgrid[0:32, 0:32]; im = np.dstack([np.clip(np.ones((32, 32, 1)) * c * (np.where(Y < 10, 1.2, np.where(Y > 24, .72, 1.)) * (.96 + .08 * h3(X, Y // 4, 1, 3)))[..., None], 0, 255), np.full((32, 32), 255)]).astype(np.uint8); t = page(im)
        el.append(rp.box((8 + 16 * x0, 8 + 16 * y0, 8), (8 + 16 * x1, 8 + 16 * y1, 8 + 16 * dp), t, 'south up down', None, {'south': [0, 0, 16, 16], 'up': [0, 0, 16, 4], 'down': [0, 13, 16, 16]}))
    rp.model(name, el, tex, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})


def paint(names=None):
    """Writes the missing or outdated models of all designs (or of the given ones)."""
    born = os.path.getmtime(__file__)
    for n in names or ALL:
        f = os.path.join(rp.NS, 'models', 'item', f'tw_{n}_b1.json')
        if names is None and os.path.exists(f) and os.path.getmtime(f) >= born: continue
        a, rail, skirt = ALL[n](); a = np.dstack([np.clip(a, 0, 255), np.full(a.shape[:2], 255.)]).astype(np.uint8); cut = lambda i, j: a[32 * j:32 * j + 32, 32 * i:32 * i + 32]
        for wd in (3, 2, 1):
            x0 = -wd / 2; i0 = 1 if wd == 1 else 0
            _save(f'tw_{n}_f{wd}', [(x0 + i, .5 - j, cut(i0 + i, j)) for i in range(wd) for j in range(3)], [(x0, -.53, -x0, -.44, .034, rail), (x0, -1.5, -x0, -1.36, .03, skirt)])
        _save(f'tw_{n}_d1', [(-.5, -.5, cut(0, 2))], [(-.5, .4, .5, .5, .034, rail), (-.5, -.5, .5, -.36, .03, skirt)]); _save(f'tw_{n}_t1', [(-.5, -.5, cut(0, 0))], [])
        for q, j in (('t', 0), ('b', 1)): _save(f'tw_{n}_{q}3', [(-1.5 + i, -.5, cut(i, j)) for i in range(3)], [])
        _save(f'tw_{n}_b1', [(-.5, -.5, cut(0, 1))], [])


    for n, fn in CEIL.items():
        f = os.path.join(rp.NS, 'models', 'item', f'twc_{n}.json')
        if os.path.exists(f) and os.path.getmtime(f) >= born: continue
        a = np.dstack([np.clip(fn(), 0, 255), np.full((96, 96), 255.)]).astype(np.uint8); ids, tex, el = {}, {}, []
        for i in range(3):
            for j in range(3):
                im = a[32 * j:32 * j + 32, 32 * i:32 * i + 32]; k = im.tobytes()
                if k not in ids: ids[k] = str(len(ids)); rp.texture(f'item/twc_{n}_{ids[k]}', im); tex[ids[k]] = f'item/twc_{n}_{ids[k]}'
                el.append(rp.box((16 * i - 16, 8, 16 * j - 16), (16 * i, 8, 16 * j), '#' + ids[k], 'down', None, {'down': [0, 0, 16, 16]}))
        rp.model(f'twc_{n}', el, tex, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})


# ------------------------------------------------------------------ on the wall
_full = np.array([not bl.IS_AIR[i] and not n.endswith(('_stairs', '_slab', '_door', '_trapdoor', '_pane', '_bars', '_glass', '_fence', '_gate', '_wall', '_sign', '_shelf', '_carpet', '_button', '_lantern', '_leaves', '_chain')) and n not in ('light', 'barrier', 'water', 'lantern', 'glass', 'cobweb', 'ladder', 'torch', 'wall_torch', 'lever', 'chest', 'lectern', 'cauldron', 'water_cauldron', 'vine', 'iron_bars', 'campfire', 'anvil', 'bell') and not n.startswith('potted') for i, n in enumerate(bl.STATE_NAME)])
YAW = {'n': 0, 's': 180, 'w': 270, 'e': 90}


def cover(w, box, y, n, name, sides='nsew', dado_=True):
    """Covers the walls of a room (free cells x0, z0, x1, z1 in world coordinates; y = first air layer; n rows from the floor)."""
    x0, z0, x1, z1 = box; full = lambda x, yy, z: bool(_full[w._get(x, yy, z)])
    for s in sides:
        L = (x1 - x0 if s in 'ns' else z1 - z0) + 1
        wall = lambda u, r: (x0 + u, y + r, z0 - 1) if s == 'n' else (x0 + u, y + r, z1 + 1) if s == 's' else (x0 - 1, y + r, z0 + u) if s == 'w' else (x1 + 1, y + r, z0 + u)
        front = lambda u, r: (x0 + u, y + r, z0) if s == 'n' else (x0 + u, y + r, z1) if s == 's' else (x0, y + r, z0 + u) if s == 'w' else (x1, y + r, z0 + u)
        need = np.array([[full(*wall(u, r)) and not full(*front(u, r)) for r in range(n)] for u in range(L)]); hid = np.array([[full(*wall(u, r)) for r in range(n)] for u in range(L)])
        def put(piece, u, wd, r, h):
            cu, cy = u + wd / 2, y + r + h / 2; e = .004
            px, pz = (x0 + cu, z0 + e) if s == 'n' else (x0 + cu, z1 + 1 - e) if s == 's' else (x0 + e, z0 + cu) if s == 'w' else (x1 + 1 - e, z0 + cu)
            c = (int(math.floor(px)), int(math.floor(cy)), int(math.floor(pz)))
            w.prop(px, cy, pz, f'tw_{name}_{piece}', 1., YAW[s])
            if full(*c):                                                  # lit by a free cell of its own area
                free = [(uu, rr) for rr in range(r + h - 1, r - 1, -1) for uu in range(u, u + wd) if need[uu, rr]]
                f = front(*free[0]); q = w.ents[-1]; X, Y, Z = f[0] + .5, f[1] + .5, f[2] + .5; X, Z = (X, pz) if s in 'ns' else (px, Z)
                from . import nbt
                du = ((px - X) if s == 'n' else (X - px) if s == 's' else (Z - pz) if s == 'w' else (pz - Z)); q['Pos'] = [nbt.Double(X), nbt.Double(Y), nbt.Double(Z)]; q['transformation']['translation'] = [nbt.Float(du), nbt.Float(cy - Y), nbt.Float(0)]
        done = np.zeros_like(need); u = 0
        while u < L:
            wd = 0
            while u + wd < L and wd < 3 and n >= 3 and dado_ and hid[u + wd, :3].all() and need[u + wd, :3].any(): wd += 1
            if wd: put(f'f{wd}', u, wd, 0, 3); done[u:u + wd, :3] = True; u += wd
            else: u += 1
        for r in range(n):
            u = 0; left = lambda u: u < L and need[u, r] and not done[u, r] and (r or dado_)
            while u < L:
                if not left(u): u += 1; continue
                wd = 3 if r and left(u + 1) and left(u + 2) else 1; put(('d' if r == 0 else 'b' if r % 2 else 't') + str(wd), u, wd, r, 1); u += wd


ROOMS = {   # function of the house, its rooms in the order they are made; None = the bare wall stays
    'vault': ('crypt', 'crypt', 'crypt'),
    'hall': ('rosesilk', 'garland'), 'office': ('laurel',), 'clocks': ('gears',), 'toys': ('harlequin',), 'instruments': ('staves',), 'packing': ('stamps',), 'bedroom': ('violets',), 'dining': ('lemons',), 'workshop': ('blueprints',), 'bruno': ('curtain',), 'tower': ('envelopes',),
    'sweets': ('candy', 'bluetile', 'sky', 'ochrewash'), 'coffee': ('zellij', 'kilim', 'bluewash', 'arabgreen', 'sprig_yellow', 'tealstar'), 'bath': ('bluetile', 'greentile', 'suntile', 'hammam'),
    'lamps': ('nightgold', 'ochrewash', 'news'), 'jeweller': ('cuir', 'bluewash', 'ironplate', 'toile', 'sprig_terra', 'ochrewash'), 'carpets': ('arabblue', 'ochrewash', 'stamps', 'pomegranate', 'bluetile', 'sprig_rose', 'camels', 'greenwash'),
    'alley': ('eyes', 'cups', 'stars', 'hands', 'feathers', 'zodiac'), 'gamble': ('suits', 'fair', 'cuir_red', 'stamps', 'burgundy', 'news_b', 'posters'), 'barber': ('whitetile', 'greentile', 'news'), 'photo': ('cameo', 'greycurtain', 'prints', 'news_old'),
    'pawn': ('faded', 'news_old', 'faded_rose'), 'wreaths': ('mould_green', 'news_old', 'crape'), 'tailor': ('mould_stripe', 'mould_stripe', 'news_old'), 'hardware': (None, 'stamps', 'news_b'), 'barter': ('jungle', 'sprig_yellow', 'greenwash'), 'shoes': ('boots', 'news', 'sprig_blue', 'news_b'),
    'spices': ('chilli', 'arabesque'), 'swimmers': ('waterline', 'waterline', 'fishes', 'bluewash', 'boats', 'greenwash'), 'cloth': ('mould_rose', 'faded', 'news_old'), 'last': ('news_old', 'ochrewash', 'greenwash')}
GLOW = {'photo2': 5, 'cellar0': 7, 'tailor1': 7, 'cloth2': 7, 'swimmers1': 8, 'alley5': 6, 'alley2': 7, 'office0': 11}


def band(w, r, row, block):
    """One course of a wall in the paint of this room where the block belongs to the neighbour: thin block displays."""
    x0, y, z0, x1, _, z1 = r['box']; want = S(block); nm = bl.STATE_NAME[want]; step = 1 if 'glazed' in nm else 3
    for s in 'nsew':
        L = (x1 - x0 if s in 'ns' else z1 - z0) + 1; u = 0
        at = lambda u, d: (x0 + u, y + row, z0 - d) if s == 'n' else (x0 + u, y + row, z1 + d) if s == 's' else (x0 - d, y + row, z0 + u) if s == 'w' else (x1 + d, y + row, z0 + u)
        bad = lambda u: u < L and bool(_full[w._get(*at(u, 1))]) and bl.STATE_NAME[w._get(*at(u, 1))] != nm and not _full[w._get(*at(u, 0))]
        while u < L:
            if not bad(u): u += 1; continue
            wd = 1
            while wd < step and bad(u + wd): wd += 1
            cu = u + wd / 2; e = .003; px, pz = (x0 + cu, z0 + e) if s == 'n' else (x0 + cu, z1 + 1 - e) if s == 's' else (x0 + e, z0 + cu) if s == 'w' else (x1 + 1 - e, z0 + cu)
            w.block_display(px, y + row + .0, pz, block, (wd, 1, .004), YAW[s]); u += wd


def lid(w, box, y, name, along='z'):
    """Boards or panels under the ceiling whose lower side is at height y; holes for stairs and lamps of glass stay open."""
    x0, z0, x1, z1 = box; free = np.array([[bool(_full[w._get(x, y, z)]) for z in range(z0, z1 + 1)] for x in range(x0, x1 + 1)]); W, D = free.shape; top = 4 if max(W, D) % 3 else 3
    for i in range(W):
        for j in range(D):
            if not free[i, j]: continue
            a = b = 1
            while a < top and i + a < W and free[i + a, j]: a += 1
            while b < top and j + b < D and free[i:i + a, j + b].all(): b += 1
            free[i:i + a, j:j + b] = False; w.prop(x0 + i + a / 2, y - .005, z0 + j + b / 2, 'twc_' + name, (a / 3, 1, b / 3) if along == 'z' else (b / 3, 1, a / 3), 0 if along == 'z' else 90)


CASE = {}                                                  # design -> finish of its door-cases, by the colour of the rail


def cases(w, box, y, name):
    """A frame round every plain doorway of the room."""
    if name not in CASE: r = hx(ALL[name]()[1]); CASE[name] = 'cream' if r.sum() > 560 else 'walnut'
    if name in ('bluewash', 'sprig_blue', 'sky', 'boats', 'violets', 'toile', 'lemons', 'camels'): CASE[name] = 'blue'
    x0, z0, x1, z1 = box; full = lambda x, yy, z: bool(_full[w._get(x, yy, z)]); solid = lambda q: bl.STATE_NAME[w._get(*q)].endswith(('_stairs', '_slab', '_bars', '_pane', '_fence'))
    for s in 'nsew':
        L = (x1 - x0 if s in 'ns' else z1 - z0) + 1; at = lambda u, r: (x0 + u, y + r, z0 - 1) if s == 'n' else (x0 + u, y + r, z1 + 1) if s == 's' else (x0 - 1, y + r, z0 + u) if s == 'w' else (x1 + 1, y + r, z0 + u)
        u = 0
        while u < L:
            if full(*at(u, 0)) or solid(at(u, 0)): u += 1; continue
            wd = 1
            while u + wd < L and not full(*at(u + wd, 0)): wd += 1
            h = 0
            while h < 5 and not any(full(*at(i, h)) or solid(at(i, h)) for i in range(u, u + wd)): h += 1
            if wd < 3 and h in (2, 3) and all(full(*at(i, h)) for i in range(u, u + wd)) and all(full(*at(i, r)) for i in (u - 1, u + wd) for r in range(h)):
                c = u + wd / 2; e = .008; px, pz = (x0 + c, z0 + e) if s == 'n' else (x0 + c, z1 + 1 - e) if s == 's' else (x0 + e, z0 + c) if s == 'w' else (x1 + 1 - e, z0 + c)
                from .turks_kit import P
                P(w, px, y, pz, f'case_{CASE[name]}_{wd}{h}', YAW[s], 1. if h == 2 else 1 / .88, on='wall')
            u += wd


LIDS = {'hall': ('coffer',), 'office': ('coffer',), 'clocks': ('stars',), 'toys': ('blue',), 'instruments': ('stars',), 'packing': ('white',), 'dining': ('white',), 'workshop': ('white',), 'bruno': ('stars',), 'coffee': ('stars', 'stars', 'sooty', 'white', 'blue', 'white'), 'bath': (None, 'blue', 'white'),
        'lamps': (None, 'sooty', 'white'), 'jeweller': ('stars', 'sooty', None, 'tin', 'white', 'white'), 'carpets': ('stars', 'white', 'white', 'green', 'sooty', 'white', 'blue', 'white'), 'gamble': ('tin', 'blue', 'stars', 'sooty', 'tin', 'sooty', None), 'barber': ('tin', 'white', 'white'), 'photo': ('stars', None, None, 'sooty'),
        'pawn': ('sooty', 'sooty', 'sooty'), 'wreaths': ('damp', 'damp', 'damp'), 'tailor': ('damp', 'damp', 'damp'), 'hardware': ('white', 'sooty', 'sooty'), 'barter': ('green', 'white', None), 'shoes': ('white', 'sooty', 'blue', 'sooty'), 'spices': ('stars', 'green'), 'swimmers': ('damp', 'damp', 'blue', 'sooty', 'white', 'sooty'),
        'cloth': ('damp', 'damp', 'damp'), 'last': ('sooty', 'damp', 'sooty')}


def hang(w):
    """All rooms of the zone, after every wall has its last coat."""
    seen = {}
    for r in w.__dict__.get('_rooms', []):
        k = seen.get(r['fn'], 0); seen[r['fn']] = k + 1; x0, y, z0, x1, _, z1 = r['box']; h = r['h']; d = ROOMS.get(r['fn'], ()); d = d[k] if k < len(d) else None
        if d: cover(w, (x0, z0, x1, z1), y, h - 1 if r['rows'][-1] != r['rows'][-2] else h, d)
        if d and r['fn'] != 'vault': cases(w, (x0, z0, x1, z1), y, d)
        if d and r['rows'][-1] != r['rows'][-2]: band(w, r, h - 1, r['rows'][-1])
        q = LIDS.get(r['fn'], ()); q = q[k] if k < len(q) else None
        if q: lid(w, (x0, z0, x1, z1), y + h, q, 'x' if (x1 - x0) > (z1 - z0) else 'z')
        g = GLOW.get(f"{r['fn']}{k}", 10 if d else 8)
        for x in range(x0 + 1, x1 + 1, 3):
            for z in range(z0 + 1, z1 + 1, 3):
                yy = y + h - 2
                if g and w.is_air(x, yy, z) and bl.STATE_NAME[w._get(x, yy, z)] != 'light': w.set(x, yy, z, S('light', level=g))
