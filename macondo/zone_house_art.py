"""Painted things of the Buendia house that need more than a line: the family on the wall of the west hall, the tiles with the town of mirrors, the calendar that knows one day,
walls that have gone back to earth and moss, the bathing tank, shafts of light.  Painters for K.sheet: f(d, W, H, im); for Look(after=): f(img, u, v, side, solid)."""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import rp
from . import zone_house_kit as K
from .zone_house_kit import BODONI, SLABB, _hash, _vn, hx, lime

h_ = lambda c: tuple(int(q) for q in hx(c))


# ------------------------------------------------------------------ the family: a tree with too few names
def family_tree(d, W, H, im):
    """Seven generations from the root up.  The names repeat; the twins may have been exchanged; the last leaf is still empty."""
    r = np.random.default_rng(5); bark, dark, light = '#6a4428', '#432a18', '#8f6238'; X = lambda q: q * W; rows = [H - 18 - k * (H - 28) / 6 for k in range(7)]
    G = [[('José Arcadio', .36), ('Úrsula', .64)], [('José Arcadio', .13), ('Aureliano', .40), ('Amaranta', .655), ('Rebeca', .885)], [('Arcadio', .12), ('Aureliano', .385), ('Aureliano', .72)], [('Remedios', .13), ('José Arcadio', .40), ('Aureliano', .74)],
         [('Remedios', .24), ('José Arcadio', .52), ('Amaranta', .79)], [('Aureliano', .36)], [('', .50)]]; ink = {t: K.word(t, BODONI, 14) for g in G for t, _ in g if t}
    def branch(a, b, w):
        n = 16; m = (a[0], b[1] + (a[1] - b[1]) * .55)
        for k in range(n):
            t, s = k / n, (k + 1) / n; q = lambda t: ((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * b[1]); w_ = max(1, round(w * (1 - .55 * t))); d.line((*q(t), *q(s)), fill=bark, width=w_); w_ > 2 and d.line((q(t)[0] - w_ / 2, q(t)[1], q(s)[0] - w_ / 2, q(s)[1]), fill=light); w_ > 3 and d.line((q(t)[0] + w_ / 2, q(t)[1], q(s)[0] + w_ / 2, q(s)[1]), fill=dark)
    d.polygon([(W * .455, H), (W * .48, rows[1]), (W * .49, rows[4]), (W * .496, rows[6] + 8), (W * .504, rows[6] + 8), (W * .514, rows[4]), (W * .528, rows[1]), (W * .56, H)], fill=bark); d.line((W * .478, H, W * .497, rows[5]), fill=light); d.line((W * .541, H, W * .505, rows[5]), fill=dark, width=2)
    for s in (-1, 1): [d.line((W / 2 + s * k * 9, H - 4 + k, W / 2 + s * (k * 9 + 12), H - 1), fill=bark, width=3) for k in range(1, 5)]
    for g, row in enumerate(G):
        for n, x in row: branch((W * .5, min(H - 6, rows[g] + 12)), (X(x), rows[g] + 5), 9 - g * .9)
    for k in range(620):                                                                       # leaves along the branches, thicker towards the top
        g = int(r.integers(1, 7)); n, x = G[g][int(r.integers(len(G[g])))]; t = r.uniform(.1, 1.1); a, b = W * .5 + (X(x) - W * .5) * t + r.normal(0, 9), rows[g] + 13 - abs(t - .5) * 9 + r.normal(0, 7); c = ('#4a7a3c', '#6a9a4c', '#2f5a30', '#8ab05a')[k % 4]; d.ellipse((a - 2, b - 1.4, a + 2, b + 1.4), fill=c); k % 9 == 0 and d.ellipse((a - 1, b - 3, a + 1.4, b - .6), fill='#e8b83a')
    for g, row in enumerate(G):
        for n, x in row:
            y = rows[g]; w = ink[n][0].shape[1] // 2 + 5 if n else 26; x = X(x); d.rectangle((x - w + 1, y - 7, x + w + 1, y + 8), fill='#5a4022'); d.rectangle((x - w, y - 8, x + w, y + 7), fill='#efe2ba', outline='#8a6a3a'); d.polygon([(x - w, y - 5), (x - w - 5, y - 1), (x - w, y + 5)], fill='#d8c48c'); d.polygon([(x + w, y - 5), (x + w + 5, y - 1), (x + w, y + 5)], fill='#d8c48c')
            if n: K.ink(im, ink[n][0], x - ink[n][0].shape[1] / 2, y + 4 - ink[n][1], {'José Arcadio': '8a2a1c', 'Arcadio': '8a2a1c', 'Aureliano': '24406a'}.get(n, '4a3a24'))
    y = rows[2]; x = X(.72) + 38; m, up = K.word('×17', BODONI, 14); K.ink(im, m, x + 6, y + 4 - up, '24406a'); [d.point((x - 32 + k * 3, y + 10), fill='#5a5a5a') for k in range(17)]
    y = rows[3]; x = (X(.42) + X(.74)) / 2; d.line((x - 7, y - 3, x + 7, y - 3), fill='#8a2a1c'); d.line((x + 4, y - 6, x + 7, y - 3), fill='#8a2a1c'); d.line((x - 7, y + 2, x + 7, y + 2), fill='#24406a'); d.line((x - 7, y + 2, x - 4, y + 5), fill='#24406a')          # exchanged at play
    x, y = X(.5), rows[6]; [d.point((x - 20 + k * 6 + (k % 2), y + 9 + k % 3), fill='#a02018') for k in range(8)]; [d.point((W * .5 + math.sin(k * .9) * 2, y + 14 + k * 5), fill='#a02018') for k in range(24)]                 # ants on their way up


# ------------------------------------------------------------------ tiles in the entrance: the dream of a town with walls of looking glass
def mirrors(d, W, H, im):
    """Blue on white: a man asleep under a tree by the river, above him a town whose walls are mirrors."""
    v, u = np.mgrid[0:H, 0:W] + .5; a = hx('eef0ea') * (.96 + .07 * _hash(u / 8, v / 8, 3))[..., None]; im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (0, 0)); A_, B_, C_, D_, Y_ = '#24489a', '#4a78c0', '#8fb4dc', '#c4d8ec', '#e0a83a'
    d.rectangle((5, 5, W - 6, H - 6), fill='#dce8f2'); d.ellipse((W - 19, 9, W - 11, 17), fill=Y_); d.ellipse((W - 17, 9, W - 10, 16), fill='#dce8f2')
    r = np.random.default_rng(8)
    for k, (x, w, h, y) in enumerate(((8, 9, 13, 30), (16, 8, 17, 28), (23, 10, 11, 31), (32, 9, 20, 27), (40, 8, 13, 30), (46, 9, 16, 29), (20, 11, 9, 39), (35, 12, 10, 40))):                    # houses of glass: pale fronts, a bright slash on each
        d.rectangle((x, y - h, x + w, y), fill=(D_, '#f4f8fb', C_)[k % 3], outline=A_); d.polygon([(x - 1, y - h), (x + w / 2, y - h - 5), (x + w + 1, y - h)], fill=B_, outline=A_); d.line((x + 2, y - 2, x + w - 2, y - h + 3), fill='#ffffff', width=2); d.line((x + 1, y - h + 4, x + 4, y - h + 1), fill='#ffffff'); d.rectangle((x + w // 2 - 1, y - 4, x + w // 2 + 1, y), fill=A_)
    d.polygon([(5, 46), (20, 43), (40, 45), (W - 6, 42), (W - 6, 54), (30, 50), (5, 55)], fill=C_); [d.line((8 + k * 9, 47 + k % 3 * 2, 14 + k * 9, 47 + k % 3 * 2), fill='#ffffff') for k in range(6)]; d.rectangle((5, 55, W - 6, H - 6), fill=D_); d.polygon([(5, 53), (30, 50), (W - 6, 54), (W - 6, 57), (5, 57)], fill=D_)
    [d.ellipse((x, y, x + 3, y + 2), fill='#ffffff', outline=C_) for x, y in ((12, 53), (18, 52), (27, 51), (38, 52), (47, 53))]; d.line((13, 66, 14, 44), fill=A_, width=2); [d.ellipse((13 + 9 * math.cos(k * .7) * r.uniform(.3, 1) - 3, 42 + 6 * math.sin(k * .7) - 2, 13 + 9 * math.cos(k * .7) * r.uniform(.3, 1) + 3, 42 + 6 * math.sin(k * .7) + 2), fill=(B_, A_, C_)[k % 3]) for k in range(16)]
    d.ellipse((17, 60, 21, 64), fill='#f4e8d8', outline=A_); d.rectangle((21, 61, 33, 65), fill=B_, outline=A_); d.rectangle((33, 62, 37, 65), fill=A_); d.line((16, 65, 38, 65), fill=A_); d.ellipse((16, 58, 22, 61), fill=Y_); [d.ellipse((22 + k * 3, 57 - k * 4, 23 + k * 4, 58 - k * 4 + k), outline=B_) for k in range(3)]                       # asleep; the dream goes up
    [d.line((x, H - 7, x + (x * 3) % 3 - 1, H - 11 - x % 3), fill=B_) for x in range(40, W - 7, 3)]
    for x in range(W):
        for y in range(H):
            if min(x, W - 1 - x, y, H - 1 - y) < 5: q = min(x, W - 1 - x, y, H - 1 - y); t = (x + y) % 8; im.putpixel((x, y), h_('24489a' if q in (0, 4) else 'e0a83a' if (t < 2 and q in (2,)) else '8fb4dc' if t in (4, 5) else 'f4f6f2') + (255,))
    g = np.array(im).astype(float); m = (np.floor(u) % 8 == 0) | (np.floor(v) % 8 == 0); g[m, :3] = g[m, :3] * .86 + 14; im.paste(Image.fromarray(np.uint8(np.clip(g, 0, 255)), 'RGBA'), (0, 0))


# ------------------------------------------------------------------ the calendar of the room where it is always March and always Monday
def monday(d, W, H, im):
    d.rectangle((0, 3, W, H), fill='#f6eed8'); d.rectangle((0, 3, W, 25), fill='#9a2a24'); [d.rectangle((x, 0, x + 1, 6), fill='#6a6a70') for x in (13, W - 15)]
    for t, y, c in (('MARZO', 20, 'f8e8c0'), ('LUNES', 42, '3a2416')): m, up = K.word(t, SLABB, 14); K.ink(im, m, (W - m.shape[1]) // 2, y - up, c)
    for c in range(7):                                                         # seven Mondays a week, and every day is a one
        x = W // 2 + (c - 3) * 8; K.ink(im, K.word('L')[0], x - 2, 48, 'a8281e' if c == 0 else '8a7a64')
        for r in range(4): y = 59 + r * 6; d.line((x, y, x, y + 3), fill='#a8281e' if c == 0 else '#5a4a3a'); d.point((x - 1, y), fill='#a8281e' if c == 0 else '#5a4a3a')
    d.rectangle((0, 3, W - 1, H - 1), outline='#c8b48c'); d.polygon([(W - 8, H - 1), (W - 1, H - 8), (W - 1, H - 1)], fill='#d8c8a0')


def monday_old(d, W, H, im):
    monday(d, W, H, im); a = np.array(im).astype(float); v, u = np.mgrid[0:H, 0:W] + .5; n = .6 * _vn(u / 9, v / 8, 5) + .4 * _vn(u / 2.6, v / 2.4, 6); a[..., :3] = a[..., :3] * .5 + hx('6a5a34') * .3; a[n > .62, :3] = hx('4a3a22'); a[(_vn(u / 5, v / 5, 9) > .7), :3] = hx('4a5e30'); a[(n < .27) | (v > H - 9 * _vn(u / 5, u * 0, 11)), 3] = 0; im.paste(Image.fromarray(np.uint8(a), 'RGBA'), (0, 0))


monday.zh = monday_old.zh = '三月，星期一'; family_tree.zh = '布恩迪亚家的家谱\n每一代都是阿尔卡蒂奥和奥雷里亚诺，最上面那张还空着'


def portrait(age):
    """The same gypsy in the same frame: fresh over one door, eaten by moths over the other."""
    def f(d, W, H, im):
        d.rectangle((0, 0, W, H), fill='#3a4a4c'); d.ellipse((4, 3, W - 5, H - 2), fill='#4a5e5c'); m = W // 2; d.polygon([(m - 11, H), (m - 9, H - 11), (m, H - 15), (m + 9, H - 11), (m + 11, H)], fill='#1c1a22'); d.polygon([(m - 3, H - 14), (m, H - 6), (m + 3, H - 14)], fill='#8a2c34'); d.rectangle((m - 4, 13, m + 4, 22), fill='#c08a64'); d.rectangle((m - 4, 19, m + 4, 27), fill='#8a8078'); d.polygon([(m - 4, 26), (m, 32), (m + 4, 26)], fill='#8a8078')
        d.point([(m - 2, 16), (m + 2, 16)], fill='#1a1010'); d.rectangle((m - 5, 7, m + 5, 12), fill='#14121a'); d.polygon([(m - 14, 13), (m - 5, 10), (m + 5, 10), (m + 14, 13), (m + 9, 14), (m - 9, 14)], fill='#1c1a24'); d.line((m - 5, 11, m + 5, 11), fill='#8a2c34')
        if age: a = np.array(im).astype(float); v, u = np.mgrid[0:H, 0:W] + .5; n = .6 * _vn(u / 7, v / 6, 15) + .4 * _vn(u / 2, v / 2, 16); a[..., :3] = a[..., :3] * .55 + hx('5a5236') * .28; a[n > .6, :3] = hx('8a7a58') * .8; a[n > .7, :3] = hx('3a2c1c'); a[_vn(u / 5, v / 4, 18) > .74, :3] = hx('4a6030'); im.paste(Image.fromarray(np.uint8(a), 'RGBA'), (0, 0))
    return f


# ------------------------------------------------------------------ walls
def _moss(img, u, v, dens, seed, foot=.55):
    """Moss that climbs from the floor and runs down from cracks: four greens, ragged edge, lit from above."""
    H = img.shape[0]; n = .46 * _vn(u / 8, v / 17, seed) + .3 * _vn(u / 3, v / 6, seed + 1) + .24 * _hash(u, v / 1.6, seed + 2) + np.clip(v / H - .5, 0, 1) * foot - .5 * np.clip(.35 - v / H, 0, 1); t = 1.02 - dens * .56; m = n > t
    g = np.clip((n - t) * 4.4 + .3 * (_hash(u, v, seed + 3) - .5), 0, .99); pal = np.stack([hx(c) for c in ('2c4420', '446030', '5e7e3c', '86a052')]); q = pal[(g * 4).astype(int)]; top = m & ~np.roll(m, 1, 0); return np.where(m[..., None], np.where(top[..., None], q * 1.14, q), img)


def ruined(seed, amount=.4, moss=.5, crack=False):
    """Plaster off in broad sheets, cane and mud behind it, stains running down, moss from the foot; a crack that is another in every room."""
    def f(img, u, v, sd, solid):
        s = seed + 13 * 'nswe'.index(sd); H, W = img.shape[:2]; n = .62 * _vn(u / 21, v / 15, s) + .26 * _vn(u / 6, v / 5, s + 1) + .12 * _vn(u / 1.8, v / 1.7, s + 2); t = 1 - amount * .92; m = n > t; mud = lime('9a7450', '6f5034', 1.1)(u, v, W, H); y = np.floor(v) % 7
        mud = np.where((y == 0)[..., None], mud * .5, np.where((y == 1)[..., None], np.minimum(hx('c0a068') * (.8 + .3 * _vn(u / 5, v, s + 4))[..., None], 255), mud)) if amount > .35 else mud; deep = n > t + .11; under = np.where(deep[..., None], mud, lime('b89870', '94744e', 1.)(u, v, W, H))
        run = np.clip(_vn(u / 2.4, v / 60, s + 6) - .55, 0, 1) * np.clip(v / H * 1.3, 0, 1); img = img * (1 - .62 * run[..., None]) + hx('4a4028') * (.5 * run[..., None]); up, dn = np.roll(m, 1, 0), np.roll(m, -1, 0); img = np.where(m[..., None], under, img); img = np.where((m & ~up)[..., None], img * .6, img); img = np.where((~m & up)[..., None], np.minimum(img * 1.14 + 8, 255), img); img = np.where((deep & ~np.roll(deep, 1, 0))[..., None], img * .7, img)
        K.damp(img, u, v, np.random.default_rng(s), 3, '4a4a34', k=.42)
        if crack:
            x0 = W * (.3 + .45 * ((s * .37) % 1)); x = x0; path = np.zeros(H); r = np.random.default_rng(s); d_ = r.choice([-1, 1]) * .5
            for k in range(H): x += d_ + r.normal(0, .55) + (r.random() < .07) * r.choice([-3, 3]); path[k] = x
            c = np.abs(u - path[np.clip(np.floor(v).astype(int), 0, H - 1)]); w_ = .6 + 1.5 * v / H; img = np.where((c < w_)[..., None], hx('120c08'), np.where((c < w_ + 1.4)[..., None], img * .66, img))
        return _moss(img, u, v, moss, s + 50)
    return f


def ageing(img, u, v, sd, solid):
    """The hall with the two equal doors: new at the east end, forgotten at the west."""
    H, W = img.shape[:2]; t = {'n': 1 - u / W, 's': u / W, 'w': u * 0 + 1, 'e': u * 0}[sd]; t = np.clip((t - .42) * 1.9, 0, 1); a = ruined(23, .34, .52)(img.copy(), u, v, sd, solid); n = .6 * _vn(u / 14, v / 11, 61) + .4 * _vn(u / 4, v / 4, 62); m = n < t * 1.15 - .08; img = img * (1 - .2 * t[..., None]); return np.where(m[..., None], a, img)


# ------------------------------------------------------------------ the bathing tank
def _cement(wd, hg, seed=1):
    v, u = np.mgrid[0:round(hg * 32), 0:round(wd * 32)] + .5; img = K.lime('c4beb0', 'a49c8c', 1.2)(u / 2, v / 2, 0, 0) * (.95 + .08 * _hash(u, v, seed))[..., None]; return img, u, v


def tank_side(seed):
    """Outside of the tank: cement, a row of blue tiles under the rim, lime where it leaks, moss at the foot."""
    def f(d, W, H, im):
        img, u, v = _cement(W / 32, H / 32, seed); tl = K.tilework(['bbbbbbbb', 'b......b', 'b..bb..b', 'b.bwwb.b', 'b.bwwb.b', 'b..bb..b', 'b......b', 'bbbbbbbb'], {'b': '3f86a4', 'w': 'e8c860'}, 'eef2ee', 'b0bcb8')(u, v - 3, W, H); img = np.where(((v > 3) & (v < 11))[..., None], tl, img); r = np.clip(_vn(u / 3, v / 70, seed + 4) - .58, 0, 1) * 2.4 * (v > 10); img = img * (1 - .5 * r[..., None]) + hx('eef0e6') * (.5 * r[..., None]); img = np.where((v < 3)[..., None], img * 1.08, img); img = np.where(((v >= 11) & (v < 12))[..., None], img * .66, img)
        img *= (1 - .28 * np.clip((v - H + 5) / 5, 0, 1))[..., None]; img = _moss(img, u, v, .28, seed + 9, .8); im.paste(Image.fromarray(np.uint8(np.clip(img, 0, 255))), (0, 0))
    return f


def tank_rim():
    img, u, v = _cement(4, 4, 7); wet = _vn(u / 9, v / 9, 12) > .56; img = np.where(wet[..., None], img * .8, img); e = np.minimum(u % 128, v % 128); return img * np.where((v % 32 < 1) | (u % 32 < 1), .86, 1.)[..., None]


def coins(d, W, H, im):
    """Doubloons that ran out of the sacks: thick in the middle, single ones as far as the walls."""
    r = np.random.default_rng(72)
    for k in range(420): q = abs(r.normal(0, .3)) + .02; a = r.uniform(0, 6.283); x, y = W / 2 + math.cos(a) * q * W * .72, H / 2 + math.sin(a) * q * H * .72; c = ('#f0c040', '#d89a24', '#ffe070', '#b87818')[k % 4]; d.ellipse((x - 1.4, y - 1.1, x + 1.4, y + 1.1), fill=c); d.point((x - 1, y - 1), fill='#fff4b0')


# ------------------------------------------------------------------ light that has a body
_BRIGHT = '{view_range:.8f,brightness:{sky:15,block:15}}'


_BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.


def shaft(w, name, x, y, z, wid, hei, drift=0., col='fff4cc', alpha=28):
    """Beam of sun that falls on (x, y, z): wid wide, hei high, its head `drift` metres further east than its foot.  One sheet, shown once to the north and once to the south.
    The game drops everything under a tenth of opacity, so the edges are strewn in a fixed pattern instead of fading."""
    W, H = round((wid + abs(drift)) * 16) + 2, round(hei * 16); v, u = np.mgrid[0:H, 0:W] + .5; S = 128; k = 16 / max(1., hei / 2.9); c = W / 2 + drift * 16 * (.5 - v / H); q = np.abs(u - c) / (wid * 8); by = .4 * _BAYER[(np.floor(v / 2) % 4).astype(int), (np.floor(u) % 4).astype(int)] + .6 * _hash(u, v / 3, 9)
    ray = .12 * np.sin(u * .9 + 1) + .1 * np.sin(u * 2.3); on = (1 - q) * 2.4 + ray > by + .25 * (v / H) ** 3 * 2; tex = np.zeros((S, S, 4), np.uint8); tex[:H, :W, :3] = hx(col); tex[:H, :W, 3] = np.where(on & (q < 1), alpha, 0)
    el = [{'from': [round(8 - W / 32 * k, 4), round(8 - H / 32 * k, 4), 8], 'to': [round(8 + W / 32 * k, 4), round(8 + H / 32 * k, 4), 8], 'rotation': K._LEAN, 'light_emission': 15, 'faces': {'south': {'uv': [0, 0, W / S * 16, H / S * 16], 'texture': '#t'}}}]
    for sd, yaw in (('a', 0), ('b', 180)):
        t = tex.copy(); t[:, :W] = tex[:, :W] if sd == 'a' else tex[:, :W][:, ::-1]; nm = f'house_{name}_{sd}'
        rp.texture(f'item/{nm}', t); rp.model(nm, el, {'t': f'item/{nm}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); w.prop(x + drift / 2, y + hei / 2, z, nm, 16 / k, yaw, K.TILT, _BRIGHT)


def window_light(w, name, bands, y0, z0, y1, z1, col='fff6d8', alpha=27, spot=1.2):
    """Morning lying in a room: a slanting sheet from the head of a window (height y0, at z0) to the floor (y1, z1), one stripe for every (x0, x1) in bands, and the bright panes on the floor."""
    X0, X1 = bands[0][0], bands[-1][1]; L = math.hypot(y0 - y1, z0 - z1); wd = X1 - X0; W, H = round(wd * 16), round(L * 16); v, u = np.mgrid[0:H, 0:W] + .5; S = 128; k = 16 / max(1., L / 2.9, wd / 2.9); on = np.zeros((H, W), bool)
    for a, b in bands: e = np.minimum(u / 16 + X0 - a, b - u / 16 - X0) * 16; on |= (e > 0) & ((e > 1) | (np.floor(v) % 2 == 0))
    tex = np.zeros((S, S, 4), np.uint8); tex[:H, :W, :3] = hx(col); tex[:H, :W, 3] = np.where(on & ((v / H < .8) | (_BAYER[(np.floor(v) % 4).astype(int), (np.floor(u) % 4).astype(int)] > (v / H - .8) * 5)), alpha, 0)
    el = [{'from': [round(8 - wd / 2 * k, 4), 8, round(8 - L / 2 * k, 4)], 'to': [round(8 + wd / 2 * k, 4), 8, round(8 + L / 2 * k, 4)], 'light_emission': 15, 'faces': {'up': {'uv': [0, H / S * 16, W / S * 16, 0], 'texture': '#t'}}}]
    nm = 'house_' + name; rp.texture(f'item/{nm}', tex); rp.model(nm, el, {'t': f'item/{nm}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); a = math.degrees(math.atan2(y0 - y1, z0 - z1)); w.prop((X0 + X1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, nm, 16 / k, 0, -a, _BRIGHT)
    for i, (a, b) in enumerate(bands): K.sheet(w, f'{name}_spot{i}', (a + b) / 2, y1 + .008, z1 + spot / 2 - .1, b - a, spot, lambda d, W, Hh, im: (d.rectangle((0, 0, W, Hh // 2 - 1), fill=(255, 244, 206, 74)), d.rectangle((0, Hh // 2 + 1, W, Hh), fill=(255, 244, 206, 74))), 0, True, thick=.02); w.w.ents[-1]['brightness'] = K.nbt.snbt('{sky:15,block:15}')
