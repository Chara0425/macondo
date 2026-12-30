"""The outside of the galleon as smooth models: planking with wales, barnacles and moss, bulwarks, stem and rudder, stern with its gallery,
beak, spars, shrouds and torn sails.  `dress(w)` writes the models and stands them round the block ship of zone_galleon."""
import math
from .paths import font as font_of

import numpy as np
from PIL import Image, ImageDraw

from . import zone_galleon as Z
from .galleon_mesh import Skin, noise, hsh, ramp, rgba, mixin, _unit, grain, planks, worley, barnacles, mossy, shade_over

OFF = .47                                                                              # the planking lies this far outside the moulded side: every block corner is behind it
SKY = '{view_range:4f,Tags:["gal_far"],brightness:{sky:15,block:0}}'
CUTS = np.array([0, .04, .1, .16, .22, .28, .34, .4, .46, .52, .58, .64, .7, .76, .81, .855, .895, .93, .96, .982, .995, 1.])      # along the ship, close together at the bow
ROWS = np.array([.6, 1.4, 2.2, 3, 4, 5, 6, 7, 8.2, 9.6, 11, 12.5, 14, 15.5, 17, 18.5, 20, 21.5, 23, 24.6])


def ends(Y): return np.where(Y < 9, 3.3 * (1 - np.clip(Y / 9, 0, 1)), -(Y - 9) * .12), 40 + 8 * np.clip(Y / 11, 0, 1) ** .55


def side(u, Y, sd, off=OFF):
    """Point of the planking: u 0 (stern) .. 1 (stem), height Y, side sd (+1 starboard)."""
    a, b = ends(np.float64(Y)); X = float(a + u * (b - a)); return np.array([X, Y, sd * (float(Z.half_t(np.float64(u), np.float64(Y))) + off)])


def place(w, sk, extra=SKY):
    if sk.write(): Z.Heel(w).prop(*Z.up(*sk.at), sk.name, sk.scale, 0, 0, extra)


def deckline(X): return np.select([X < Z.PX, X < Z.QX, X < Z.FX, X < Z.BX], [Z.POOP, Z.QUARTER, Z.UPPER, Z.FORE], Z.UPPER) + Z.sheer(X)


# ------------------------------------------------------------------ paint of the sides
def coat_of_years(c, X, Y, e, sd, h0=0.):
    """What a hundred years did to the planking: streaks, barnacles below, moss from below and from the rails."""
    k = sd * 40.; st = np.zeros(X.shape)
    for y0, l in ((9.4, 2.6), (5.4, 1.8), (13.9, 2.)): q = y0 - e; st = np.maximum(st, (q > 0) * np.exp(-np.clip(q, 0, 9) / l) * np.clip(noise(X * 3.1, k, y0) + noise(X * 9, k, y0) * .5 + .1, 0, 1))
    c = c * (1 - .30 * st)[..., None] + np.array([70, 74, 58.]) * (.20 * st)[..., None]
    h = Y + 1.3 * noise(X / 3.1, k, 1.) + .5 * noise(X * 1.3, Y * 1.3, k); c = barnacles(c, (4.9 - h) / 2.2 + .55 * noise(X / 1.3, Y / 1.1, k + 4) - .12, X, Y, k)
    top = Z.rail(X, 0.); m = noise(X / 2.7, Y / 1.5, k + 31) * .9 + .35 * noise(X / .9, Y / .9, k + 5) + np.clip((3.6 - Y) / 7, -.3, .5) + .55 * np.exp(-np.clip(top - Y, 0, 9) / .55) - .22 * (Y > 7)
    return mossy(c, m, X, Y, 'moss', .52)


def lozenge(X, y, h, wd=1.15):
    """Row of diamonds in faded red, blue and ochre on a white band; y from the middle of the band, h its half height."""
    i = np.floor(X / wd); f = np.abs(X / wd - i - .5) * 2; d = f + np.abs(y) / h; pick = (i.astype(int) % 3); c = ramp('bleach', 5.2 + .4 * noise(X * 5, y * 9)); t = 3.6 + .7 * noise(X * 2, y * 3, 5.)
    for q, n in enumerate(('redworn', 'gildworn', 'bluworn')): c = mixin(c, (pick == q) & (d < .82), ramp(n, t - .5 * (d < .3)))
    return mixin(c, (d >= .82) & (d < .98), ramp('drift', 1.5))


def hullpaint(sd):
    def f(P, N, u, v):
        X, Y = P[:, 0], P[:, 1]; e = Y - Z.sheer(X); t, r, seam = planks(X, e, .47, 11. + sd * 5, 6.5); c = ramp('bleach', 3.4 + (t - 3.4) * .82 + 1.75 - .5 * np.clip((6 - Y) / 5, 0, 1) + .35 * noise(X / 5, e / 2, sd * 7.))
        c = mixin(c, (r > .87) & ~seam, ramp('drift', t + .6))                         # a plank here and there has gone grey
        aft = X < Z.QX; fr = noise(X / 1.7, e * 1.4, sd * 51.) + .4 * noise(X * 3, e * 4, 6.)
        b = np.abs(e - 13.15) < .5; m = b & (aft | (X > Z.FX)) & (fr > -.42); c = mixin(c, m, lozenge(X, e - 13.15, .5)); c = mixin(c, m & (np.abs(e - 13.15) > .43), ramp('gildworn', 4. + fr))
        # blind arcade along the quarterdeck: white arches on faded blue
        q = X / 1.02 - np.floor(X / 1.02) - .5; y = e - 14.75; arch = (np.abs(q) < .33) & (y > .12) & (y < 1.05 + np.sqrt(np.clip(.109 - q * q, 0, 1)) * 1.02); m = (X < Z.QX - .3) & (y > 0) & (y < 1.62) & (fr > -.5)
        c = mixin(c, m, np.where(arch[:, None], ramp('bluworn', 2.8 + 1. * fr + .8 * (y < .3)), ramp('bleach', 5.4 + .5 * fr - 1.6 * (np.abs(np.abs(q) - .36) < .035))))
        m = (X < Z.PX - .3) & (e > 18.1) & (e < 19.3) & (fr > -.45); w2 = np.sin(X * 3.1) * .28; s = np.abs(e - 18.7 - w2) < .13; c = mixin(c, m, np.where(s[:, None], ramp('gildworn', 4.4 + fr), ramp('redworn', 2.8 + fr)))       # a running wave of gilding on red
        c = coat_of_years(c, X, Y, e, sd); c = shade_over(c, 1 - .30 * np.clip((3.8 - Y) / 3.8, 0, 1) ** 1.3 - .10 * np.clip(-N[:, 1], 0, 1))
        a = (Y <= Z.rail(X, 0.)) * 255.; j = np.floor(e / .47); rag = (hsh(j, 3. + sd) - .5) * 1.5
        if sd < 0: a = np.where(Z.big_breach(X + rag * np.sign(X - 28.6), Y, np.full(X.shape, -5.)), 0, a)
        else: a = np.where(Z.small_breach(X + rag * .7 * np.sign(X - 36.5), Y, np.full(X.shape, 5.)), 0, a)
        for px, py in PORTAT[sd]:
            g = np.maximum(np.abs(X - px) / .56, np.abs(Y - py) / .52); c = mixin(c, (g < 1.34) & (g >= 1), ramp('redworn', 3. + .8 * noise(X * 4, Y * 4))); c = mixin(c, (g < 1.10) & (g >= 1), ramp('drift', .5)); a = np.where(g < 1, 0, a)
        return rgba(c, a)
    return f


def timber(kind, lift=0., seed=0., axis=0, green=.0):
    """Squared timber along ship axis `axis`."""
    o = [q for q in (0, 1, 2) if q != axis]
    def f(P, N, u, v):
        a, b = P[:, axis], np.where(np.abs(N[:, o[0]]) > np.abs(N[:, o[1]]), P[:, o[1]], P[:, o[0]]); t = 3.2 + lift + grain(a, b, seed + 3 * np.abs(N[:, o[0]])) - .9 * (np.abs(a - np.floor(a) - .5) < .04) * (np.abs(noise(a * 3, b * 3, seed)) < .5); c = ramp(kind, t)
        return rgba(mossy(c, noise(P[:, 0] / 1.6, P[:, 1] / 1.1, P[:, 2] / 1.6 + seed) + green + .3 * (N[:, 1] > .5), P[:, 0], P[:, 1] + P[:, 2], 'moss', .62) if green > -1 else c)
    return f


PORTAT = {1: [], -1: []}


def sides(w):
    """Planking, wales, bulwarks and rails, one model for every stretch of each side."""
    for sd in (-1, 1): PORTAT[sd] = [Z.ship(x, y, z)[:2] for X, s, x, y, z in w.gal_ports if s == sd]
    for sd in (-1, 1):
        sh = hullpaint(sd); wale = timber('drift', .2, sd * 3., 0, .12); capm = timber('bleach', .4, sd * 5., 0, .25)
        inner = lambda P, N, u, v, sd=sd: _inside(P, N, sd)
        for q in range(0, len(CUTS) - 1, 2):
            us = CUTS[q:q + 3]; X0 = float(side(us.mean(), 9., sd)[0]); sk = Skin(f'gal_side_{"ps"[sd > 0]}{q // 2}', (X0, 9.5, sd * 8.2), 1.5)
            sk.surface(lambda u, v: side(u, v, sd), us if sd > 0 else us[::-1], ROWS[::-1], sh, two=True, keep=lambda a, b, c, d: min(c[1], d[1]) < max(float(Z.rail(a[0], 0.)), float(Z.rail(b[0], 0.)), float(Z.rail((a[0] + b[0]) / 2, 0.))) + .1)
            X = lambda u, Y: float(side(u, Y, sd)[0])
            for y0, hh, th in ((5.5, .44, .2), (9.45, .5, .24), (10.35, .3, .14)):                              # wales
                for u0, u1 in zip(us, us[1:]):
                    a = side(u0, y0 + float(Z.sheer(X(u0, y0))), sd, OFF + th / 2); b = side(u1, y0 + float(Z.sheer(X(u1, y0))), sd, OFF + th / 2)
                    if y0 == 5.5 and ((sd < 0 and 24.6 < (a[0] + b[0]) / 2 < 32.4) or (sd > 0 and 34 < (a[0] + b[0]) / 2 < 38.6)): continue
                    sk.bar(a, b, th, hh, wale, ends=False)
            for u0, u1 in zip(us, us[1:]):                                             # bulwark from inside, with its stanchions, and the rail on top
                for k in range(3):
                    p0, p1 = u0 + (u1 - u0) * k / 3, u0 + (u1 - u0) * (k + 1) / 3; Xm = X((p0 + p1) / 2, 14.); top = float(Z.rail(Xm, 0.)); dk = float(deckline(np.float64(Xm))) - .3
                    if Xm > 46.6: continue
                    A, B = side(p0, dk, sd, -.02), side(p1, dk, sd, -.02); C, D = side(p0, top, sd, -.02), side(p1, top, sd, -.02); C[1], D[1] = float(Z.rail(A[0] + .001, 0.)), float(Z.rail(B[0] - .001, 0.))
                    P4 = (C, D, A, B) if sd > 0 else (D, C, B, A); U = (P4[1] - P4[0] + P4[3] - P4[2]) / 2; V = (P4[2] - P4[0] + P4[3] - P4[1]) / 2; sk.facet(sum(P4) / 4, U * 1.04, V * 1.02, inner)
                    a, b = side(p0, C[1], sd, .22), side(p1, D[1], sd, .22); a[1] += .06; b[1] += .06; sk.bar(a, b, .86, .16, capm, ends=False)
            place(w, sk)


def _inside(P, N, sd):
    X, Y = P[:, 0], P[:, 1]; t, r, _ = planks(X, Y - Z.sheer(X), .36, 71. + sd, 5.); c = ramp('bleach', t + .5); q = np.abs(X - np.floor(X / 1.3) * 1.3 - .65) < .11; c = mixin(c, q, ramp('drift', 3.2 + grain(Y, X, 5.))); c = mixin(c, (np.abs(np.abs(X - np.floor(X / 1.3) * 1.3 - .65) - .13) < .025), ramp('drift', .8))
    d = Y - deckline(X); c = shade_over(c, .78 + .22 * np.clip(d / .7, 0, 1)); return rgba(mossy(c, noise(X / 1.4, Y / .9, sd * 9.) + .7 * np.exp(-np.clip(d, 0, 9) / .35), X, Y, 'moss', .55), (Y <= Z.rail(X, 0.) + .02) * 255.)

# ------------------------------------------------------------------ the stern
GY, GX = 13.05, -1.56                                                                  # height of the gallery floor, plane of the stern wall above it
DOOR, WINS = (-.03, 1.06, GY, 15.35), [(-2.5, .46, 13.95, 15.75), (2.44, .46, 13.95, 15.75), (-2.03, .44, 18.55, 20.2), (-.04, .44, 18.55, 20.2), (1.95, .44, 18.55, 20.2)]      # middle, half width, from, to
R32 = 32


def width(Y): return float(Z.half_t(np.float64(0), np.float64(Y))) + OFF


class Art:
    """A drawing board in blocks: x to the right, y up; masks are drawn with PIL and carved out of the wood below."""
    def __init__(self, x0, y0, x1, y1, base, res=R32):
        self.x0, self.y1, self.res = x0, y1, res; self.w, self.h = int(round((x1 - x0) * res)), int(round((y1 - y0) * res)); j, i = np.mgrid[0:self.h, 0:self.w]; self.X, self.Y = x0 + (i + .5) / res, y1 - (j + .5) / res
        self.c = np.asarray(base(self.X.ravel(), self.Y.ravel()), float).reshape(self.h, self.w, 3); self.n = noise(self.X * 2.3, self.Y * 2.3, 3.) + .5 * noise(self.X * 7, self.Y * 7, 5.)

    def p(self, *pts): return [((x - self.x0) * self.res, (self.y1 - y) * self.res) for x, y in pts]

    def mask(self, draw):
        im = Image.new('1', (self.w, self.h)); draw(ImageDraw.Draw(im)); return np.array(im)

    def poly(self, *pts): return self.mask(lambda d: d.polygon(self.p(*pts), fill=1))
    def rect(self, x0, y0, x1, y1): return (self.X >= x0) & (self.X <= x1) & (self.Y >= y0) & (self.Y <= y1)
    def disc(self, x, y, rx, ry=None): return ((self.X - x) / rx) ** 2 + ((self.Y - y) / (ry or rx)) ** 2 < 1
    def ring(self, x, y, r, t): d = np.hypot(self.X - x, self.Y - y); return np.abs(d - r) < t / 2
    def line(self, pts, t): return self.mask(lambda d: (d.line(self.p(*pts), fill=1, width=max(1, int(round(t * self.res))), joint='curve')))

    def scroll(self, x, y, r, turns=1.6, start=0., s=1, t=.1):
        a = np.linspace(0, turns * 2 * math.pi, 46); k = r * (1 - a / a[-1]) ** .8 + .03; return self.line([(x + s * k_ * math.cos(b + start), y + k_ * math.sin(b + start)) for k_, b in zip(k, a)], t)

    def text(self, s, x, y, size, font='timesbd.ttf'):
        """Letters with their middle at (x, y), size = height of the font in blocks."""
        f = font_of(font, int(size * self.res)); im = Image.new('1', (self.w, self.h)); d = ImageDraw.Draw(im); d.fontmode = '1'; (px, py), = self.p((x, y)); d.text((px, py), s, font=f, fill=1, anchor='mm'); return np.array(im)

    def flat(self, m, name, t=3.4, k=.8, worn=None):
        """Paint; worn 0..1 = share where the wood shows again."""
        if worn: m = m & (self.n + .35 * noise(self.X * 13, self.Y * 4, 9.) < 1.1 - 1.7 * worn)
        self.c[m] = ramp(name, t + k * self.n)[m]

    def carve(self, m, name='bleach', t=4.2, k=.5, deep=2):
        """Raised carving: light from the upper left, a shadow thrown to the lower right."""
        sh = np.zeros_like(m)
        for q in range(1, deep + 1): sh |= np.roll(np.roll(m, q, 0), q, 1)
        self.c[sh & ~m] *= .52; hi = m & ~np.roll(np.roll(m, 1, 0), 1, 1); lo = m & ~np.roll(np.roll(m, -1, 0), -1, 1); self.c[m] = ramp(name, t + k * self.n + 1.3 * hi - 1.5 * lo)[m]

    def sample(self, x, y): return self.c[np.clip(((self.y1 - y) * self.res).astype(int), 0, self.h - 1), np.clip(((x - self.x0) * self.res).astype(int), 0, self.w - 1)]


def _oldwall(seed, name='bleach', w=.42, lift=.9): return lambda x, y: ramp(name, planks(x, y, w, seed, 4.)[0] + lift)


def lady(A, x, y, s=1.):
    """Our Lady of Solitude: black cloak, pale face, thin crown, two candles."""
    A.flat(A.disc(x, y + .35 * s, .92 * s, 1.18 * s), 'indigo', 2.4); A.carve(A.ring(x, y + .75 * s, .62 * s, .07 * s), 'gildworn', 4.6)
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]: A.carve(A.line([(x + .70 * s * math.cos(a), y + .75 * s + .70 * s * math.sin(a)), (x + .84 * s * math.cos(a), y + .75 * s + .84 * s * math.sin(a))], .05 * s), 'gildworn', 4.4, deep=1)
    A.flat(A.poly((x - .72 * s, y - .8 * s), (x - .42 * s, y + .35 * s), (x - .24 * s, y + 1. * s), (x, y + 1.12 * s), (x + .24 * s, y + 1. * s), (x + .42 * s, y + .35 * s), (x + .72 * s, y - .8 * s)), 'soot', 2.6, 1.); A.flat(A.poly((x - .2 * s, y - .8 * s), (x - .1 * s, y + .45 * s), (x + .1 * s, y + .45 * s), (x + .2 * s, y - .8 * s)), 'lime', 3.6)
    A.flat(A.disc(x, y + .76 * s, .16 * s, .21 * s), 'peach', 5.); A.flat(A.rect(x - .09 * s, y + .74 * s, x - .03 * s, y + .78 * s) | A.rect(x + .03 * s, y + .74 * s, x + .09 * s, y + .78 * s), 'drift', 1.); A.flat(A.poly((x - .1 * s, y + .2 * s), (x, y + .5 * s), (x + .1 * s, y + .2 * s)), 'peach', 4.6)
    A.carve(A.rect(x - .2 * s, y + 1.02 * s, x + .2 * s, y + 1.1 * s) | A.poly((x - .2 * s, y + 1.05 * s), (x - .23 * s, y + 1.27 * s), (x - .1 * s, y + 1.13 * s), (x, y + 1.32 * s), (x + .1 * s, y + 1.13 * s), (x + .23 * s, y + 1.27 * s), (x + .2 * s, y + 1.05 * s)), 'gildworn', 5.)
    for q in (-1, 1): A.flat(A.rect(x + q * .78 * s - .04 * s, y - .7 * s, x + q * .78 * s + .04 * s, y - .25 * s), 'milk', 5.); A.flat(A.disc(x + q * .78 * s, y - .14 * s, .05 * s, .11 * s), 'sun', 5.)


def leaded(A, x, h, y0, y1, seed):
    """Window: carved frame, lozenges in lead, some gone. Returns the picture mask of glass and holes."""
    A.carve(A.rect(x - h - .2, y0 - .16, x + h + .2, y1 + .16), 'bleach', 5.); A.carve(A.rect(x - h - .07, y0 - .05, x + h + .07, y1 + .05), 'gildworn', 4.); A.carve(A.rect(x - h - .3, y0 - .3, x + h + .3, y0 - .16) | A.rect(x - h - .3, y1 + .16, x + h + .3, y1 + .32), 'bleach', 5.4)


def panes(X, Y, x, h, y0, y1, seed):
    """Colour and opacity of the glass itself."""
    m = (np.abs(X - x) < h) & (Y > y0) & (Y < y1); a, b = (X - x) / .27 + (Y - y0) / .36, (X - x) / .27 - (Y - y0) / .36; i, j = np.floor(a), np.floor(b); r = hsh(i, j, seed); lead = (np.minimum(a - i, 1 - a + i) < .1) | (np.minimum(b - j, 1 - b + j) < .1) | (np.abs(np.abs(X - x) - h) < .035)
    c = mixin(ramp('sky', 3.8 + 2 * r), r > .8, ramp('palemoss', 3 + 3 * r)); c = mixin(c, lead, ramp('tin', 1.4)); al = np.where(lead, 255., np.where(r < .30, 0., np.where(r > .8, 150., 70 + 60 * r))); return m, c, al


def transom_art():
    A = Art(-6.5, 0, 6.5, 25.5, _oldwall(33.)); W = lambda y: width(y)
    # counter: two mouldings, a row of carved brackets
    for y, t in ((6.6, .3), (10.2, .34), (12.1, .3)): A.carve(A.rect(-7, y - t / 2, 7, y + t / 2), 'drift', 3.4, deep=3)
    for q in range(-6, 7): x = q * .78; A.carve(A.poly((x - .16, 11.9), (x - .22, 11.2), (x - .06, 10.42), (x + .06, 10.42), (x + .22, 11.2), (x + .16, 11.9)), ('redworn', 'gildworn', 'bluworn')[q % 3], 4.); A.carve(A.disc(x, 11.52, .1), 'bleach', 5.4, deep=1)
    # wall behind the gallery
    A.flat(A.rect(-7, GY - .2, 7, 16.6), 'bluworn', 3.4, .9, .42)
    for q in (-3.75, -1.42, 1.36, 3.7): A.carve(A.rect(q - .22, GY, q + .22, 16.3), 'bleach', 5.); A.carve(A.rect(q - .06, GY + .4, q + .06, 15.9), 'gildworn', 4.2, deep=1); A.carve(A.scroll(q - .13, 16.12, .16, 1.2, 1.5, -1, .06) | A.scroll(q + .13, 16.12, .16, 1.2, 1.5, 1, .06), 'gildworn', 4.8, deep=1)
    x, h, y0, y1 = DOOR; A.carve(A.rect(x - h - .16, y0, x + h + .16, y1 + .18), 'gildworn', 4.); A.carve(A.poly((x - h - .3, y1 + .18), (x, y1 + .86), (x + h + .3, y1 + .18)), 'bleach', 5.); A.flat(A.poly((x - h + .16, y1 + .26), (x, y1 + .72), (x + h - .16, y1 + .26)), 'redworn', 3.); A.carve(A.disc(x, y1 + .42, .13), 'gildworn', 5., deep=1)
    for q, (x, h, y0, y1) in enumerate(WINS): leaded(A, x, h, y0, y1, q)
    # name board
    A.carve(A.rect(-7, 17.15, 7, 18.2), 'bleach', 4.8, deep=3); A.flat(A.rect(-3.55, 17.27, 3.55, 18.08), 'indigo', 2.8, .9, .16); m = A.text('N.S. DE LA SOLEDAD', 0, 17.69, .74); A.carve(m, 'gildworn', 5.2, deep=1)
    # storey of the pilot's cabin
    A.flat(A.rect(-7, 18.3, 7, 20.5), 'redworn', 3.2, .9, .5)
    for q in (-3.2, -1.04, .96, 3.1): A.carve(A.rect(q - .17, 18.25, q + .17, 20.5), 'bleach', 5.); A.carve(A.disc(q, 19.4, .11, .34), 'gildworn', 4.6, deep=1)
    A.carve(A.rect(-7, 20.48, 7, 20.86), 'bleach', 5., deep=3); A.carve(np.abs(A.X - np.round(A.X / .42) * .42) + np.abs(A.Y - 20.67) * 1.4 < .13, 'gildworn', 4.6, deep=1)
    # crowning panel: the Lady between two dolphins
    A.flat(A.rect(-7, 20.86, 7, 25.5), 'bluworn', 3.2, 1., .34); lady(A, 0, 21.95, 1.12)
    for s in (-1, 1):
        b = [(s * (1.35 + 1.75 * t), 21.35 + 1.25 * math.sin(t * 2.6) * (1 - .35 * t) - .25 * t) for t in np.linspace(0, 1, 22)]; A.carve(A.line(b[:15], .36) | A.line(b[14:], .22) | A.poly((s * 3.02, 21.5), (s * 3.5, 21.95), (s * 3.28, 21.4), (s * 3.5, 20.98)) | A.disc(s * 1.42, 21.42, .27, .22), 'verdigris', 4.2, deep=2); A.flat(A.disc(s * 1.42, 21.5, .05), 'soot', 1.); A.carve(A.line([(s * 1.7, 21.5 + .3), (s * 1.95, 22.55), (s * 2.3, 22.2)], .1), 'gildworn', 4.6, deep=1)
    return A


def transom_top(z): return 22.3 + 1.75 * np.clip(np.cos(np.clip(z / 4.2, -1, 1) * np.pi / 2), 0, 1) ** .8 + .34 * np.exp(-((np.abs(z) - 3.35) / .42) ** 2)


def stern(w):
    A = transom_art(); chase = [Z.ship(147, 74, z) for z in Z.CHASE]
    def f(P, N, u, v):
        z, Y = P[:, 2], P[:, 1]; c = A.sample(z, Y); k = 77.; e = np.abs(z) - np.array(half0(Y)) + .55; low = Y < 10.
        st = np.clip(noise(z * 3.3, 0 * Y, k) + .5 * noise(z * 8, 0 * Y, k) + .1, 0, 1) * np.where(Y < 12, np.exp(-np.clip(12 - Y, 0, 9) / 3), .5 * np.exp(-np.clip(17 - Y, 0, 9) / 1.4) * (Y < 17)); c = c * (1 - .42 * st)[:, None]
        c = barnacles(c, (4.6 - Y - 1.2 * noise(z / 2.2, Y / 3, k)) / 2.2 + .5 * noise(z / 1.2, Y / 1.1, k + 4) - .1, z, Y, k); c = mossy(c, noise(z / 2.1, Y / 1.4, k + 31) * .9 + .3 * noise(z, Y, 3.) + np.clip((4 - Y) / 6, -.3, .5) - .12 * (Y > 9) - .3 * (Y > 16.6) + .75 * np.exp(-np.clip(transom_top(z) - Y, 0, 9) / .4), z, Y, 'moss', .55)
        a = np.where((np.abs(z) <= np.array(half0(Y)) + OFF + .01) & (Y < transom_top(z)), 255., 0.); x, h, y0, y1 = DOOR; a = np.where((np.abs(z - x) < h) & (Y > y0 - .3) & (Y < y1), 0, a)
        for q, (x, h, y0, y1) in enumerate(WINS): m, cc, al = panes(z, Y, x, h, y0, y1, q); c = np.where(m[:, None], cc, c); a = np.where(m, al, a)
        for _, py, pz in chase:
            g = np.maximum(np.abs(z - pz) / .52, np.abs(Y - py) / .5); c = mixin(c, (g < 1.36) & (g >= 1), ramp('redworn', 3.2)); c = mixin(c, (g < 1.1) & (g >= 1), ramp('drift', .5)); a = np.where(g < 1, 0, a)
        return rgba(c, a)
    half0 = lambda Y: Z.half_t(np.zeros(np.shape(Y)), np.asarray(Y, float))
    lo = Skin('gal_stern_low', (-3.4, 7, 2.6), 2.); up = Skin('gal_stern_up', (-3.4, 19.4, 2.4), 2.)
    def pt(q, Y): x = float(ends(np.float64(Y))[0]) - .74 if Y < 12.2 else GX; return np.array([x, Y, q * width(min(Y, 21.))])
    lo.surface(pt, np.linspace(1, -1, 6)[::-1], [12.1, 10.5, 9, 7.5, 6, 4.5, 3, 1.5], f); up.surface(pt, np.linspace(-1, 1, 5), [24.6, 22.6, 20.6, 18.4, 16.4, 14.4, 12.5], f, two=True)
    # the sides reach a little further aft above the counter
    for sd in (-1, 1):
        sh = hullpaint(sd); us = [GX - .03, -.9, .15] if sd > 0 else [.15, -.9, GX - .03]
        up.surface(lambda x, Y: np.array([max(x, -9) if x < 0 else float(ends(np.float64(Y))[0]) + .06, Y, sd * (width(Y))]), us, [21.6, 20, 18.4, 16.8, 15.2, 13.6, 12.1], sh, two=True)
        lo.surface(lambda x, Y: np.array([float(ends(np.float64(Y))[0]) + x, Y, sd * width(Y)]), [-.77, .2] if sd > 0 else [.2, -.77], [12.2, 10.6, 9, 7.6, 6.2, 4.8, 3.4, 2, .8], sh, two=True)
    cap = timber('gildworn', .6, 3., 2, .1)
    q = np.linspace(-1, 1, 13); T = [np.array([GX - .02, float(transom_top(z * width(21.))) + .05, z * width(21.)]) for z in q]
    for a, b in zip(T, T[1:]): up.bar(a, b, .5, .2, cap, ends=False)
    for s in (-1, 1): z = s * width(20.); up.bar((GX - .16, 12.2, s * width(12.3)), (GX - .16, 21.2, s * width(21.)), .34, .3, timber('bleach', .9, 4., 1, .1), up=(1, 0, 0), ends=False)
    W = width(22.) - .5; seat = timber('bleach', .7, 71., 2, .2); up.bar((-.98, 21.95, -W), (-.98, 21.95, W), 1.12, 1.3, seat); up.bar((-.92, 22.64, -W - .05), (-.92, 22.64, W + .05), 1.3, .12, timber('bleach', 1.2, 73., 2, .3)); [up.face((-.41, 21.95, z), (0, 0, 1.0), (0, -.8, 0), (1, 0, 0), timber('bluworn', .2, z, 2, .1)) for z in np.linspace(-W + .75, W - .75, 5)]          # flag lockers along the taffrail
    place(w, lo); place(w, up)
    gallery(w); rudder(w)


def baluster(sk, x, z, y0, y1, sh, r=.085):
    h = y1 - y0; sk.tube([(x, y0 + h * q, z) for q in (0, .12, .3, .62, .88, 1)], [r * 1.05, r * .55, r * 1.25, r * .6, r * .5, r], sh, 5)


def gallery(w):
    """Open gallery behind the great cabin: floor on carved brackets, turned balusters, roof of verdigris scales on slim columns."""
    sk = Skin('gal_gallery', (-2.9, 14.6, .3), 2.); X0, X1, B = GX, -3.62, 5.02; rail_ = timber('bleach', 1., 8., 2, .15); gold = timber('gildworn', .9, 5., 2, -.1); wood = timber('bleach', .8, 3., 1, .1)
    sk.bar((X1, GY - .3, -B), (X1, GY - .3, B), .22, .62, gold); sk.face(((X0 + X1) / 2, GY - .6, 0), (0, 0, 2 * B), (X1 - X0, 0, 0), (0, -1, 0), timber('drift', .3, 6., 2, .1))
    for s in (-1, 1): sk.bar((X0, GY - .3, s * B), (X1, GY - .3, s * B), .22, .62, timber('gildworn', .9, 5., 0, -.1))
    sk.bar((X1, GY + 1.06, -B), (X1, GY + 1.06, B), .3, .15, rail_); [sk.bar((X0, GY + 1.06, s * B), (X1, GY + 1.06, s * B), .3, .15, timber('bleach', 1., 8., 0, .15)) for s in (-1, 1)]
    for z in np.linspace(-B, B, 25):
        if min(abs(z - q) for q in (-B, -1.68, 1.68, B)) > .3: baluster(sk, X1, z, GY, GY + 1., wood)
    for s in (-1, 1): [baluster(sk, x, s * B, GY, GY + 1., wood) for x in (-2.0, -2.45, -2.9, -3.32)]
    for z in (-B, -1.68, 1.68, B):                                                     # newels carry the columns of the roof
        sk.bar((X1, GY - .02, z), (X1, GY + 1.2, z), .3, .3, wood, up=(1, 0, 0)); sk.tube([(X1, GY + 1.2, z), (X1, GY + 1.4, z), (X1, 15.6, z), (X1, 15.8, z), (X1, 15.95, z)], [.15, .1, .09, .14, .19], wood, 6)
    for z in np.linspace(-B + .2, B - .2, 8):                                          # brackets
        pts = [(X1 + .1, GY - .6, z), (X1 + .35, GY - 1., z), (-2.2, GY - 1.75, z), (-1., GY - 2.2, z)]; [sk.bar(a, b, .3, .34 - .05 * i, timber('gildworn' if i == 0 else 'bleach', .8, 7. + z, 0, .1), ends=i == 0) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    def scales(P, N, u, v):
        z, s = P[:, 2], v * 2.7; r = np.floor(s / .3); f = s / .3 - r; q = z / .34 + .5 * (r % 2); i = np.floor(q); g = q - i - .5; edge = f - (1 - 1.5 * np.abs(g) ** 1.6); t = 3.4 + 1.6 * (hsh(i, r, 3.) - .5) + 1.2 * f - .8 * (N[:, 1] < 0); c = ramp('verdigris', np.where(edge > 0, t - 1.9, t)); c = mixin(c, hsh(i, r, 8.) > .93, ramp('copper', t)); return rgba(mossy(c, noise(z / 1.6, s, 4.) + .1, z, s, 'moss', .6))
    H = lambda q, v: np.array([X0 + (X1 - .42 - X0) * v, 16.95 - 1. * v ** 1.5, (B + .42) * q * (.84 + .16 * v)])
    sk.surface(H, np.linspace(-1, 1, 7), np.linspace(0, 1, 4), scales, two=True)
    for s in (-1, 1): sk.surface(lambda q, v: H(s, v) * np.array([1, 0, 1]) + np.array([0, H(s, v)[1] - q * (H(s, v)[1] - 15.88), 0]), [0, 1], np.linspace(0, 1, 4), timber('bleach', .5, 2., 0, .1), two=True)
    sk.bar((X1 - .4, 15.9, -B - .42), (X1 - .4, 15.9, B + .42), .16, .26, gold)
    place(w, sk)


def rudder(w):
    ed = lambda Y: (3.3 * (1 - np.clip(Y / 9, 0, 1)) - .5)                               # the sternpost, slightly raking
    fr = lambda P: (P[:, 0] < ed(P[:, 1])) & (P[:, 0] > ed(P[:, 1]) - 2.3 + .17 * P[:, 1] + .3 * (P[:, 1] > 5.2))
    def f(P, N, u, v):
        X, Y = P[:, 0], P[:, 1]; t, r, s = planks(Y, X, .4, 91., 9.); c = ramp('bleach', t + .3); q = np.abs(Y - np.round((Y - 1.4) / 2.2) * 2.2 - 1.4) < .16; c = mixin(c, q, ramp('rust', 3 + noise(X * 6, Y * 6))); c = barnacles(c, (4.4 - Y) / 2 + .4 * noise(X, Y, 8.), X, Y, 5.); return rgba(mossy(c, noise(X / 1.3, Y / 1.2, 12.) + .1, X, Y, 'moss', .5), fr(P) * 255.)
    sk = Skin('gal_rudder', (.4, 5.5, 1.4), 1.6)
    for s in (-1, 1): sk.surface(lambda a, b: np.array([a, b, s * .3]), np.linspace(-2.4, 3.2, 4) if s > 0 else np.linspace(3.2, -2.4, 4), [9.2, 6.4, 3.6, .8], f)
    ys = np.linspace(9.1, .8, 8); e = timber('drift', .6, 2., 1, .3)
    for a, b in zip(ys, ys[1:]):
        q = lambda y: np.array([ed(y) - 2.3 + .17 * y + .3 * (y > 5.2), y, 0]); sk.facet((q(a) + q(b)) / 2, (0, 0, .62), q(b) - q(a), e)
        q = lambda y: np.array([ed(y) + .28, y, 0]); sk.bar(q(b), q(a), .9, .56, timber('bleach', .3, 6., 1, .25), up=(1, 0, 0), ends=False)
    sk.block((ed(8.9) - 1.0, 8.9, -.34), (ed(9.) + .1, 9.3, .34), timber('drift', .5, 1.)); place(w, sk)

# ------------------------------------------------------------------ the bow
def stem_x(Y): return float(ends(np.float64(Y))[1])


def bow(w):
    """Stem, knee of the head with its carved cheeks, the open grating of the beak and three sweeping rails a side."""
    sk = Skin('gal_beak', (48.6, 12.4, 3.4), 2.); st = timber('bleach', .5, 12., 1, .25); Y = [0.6, 2, 3.5, 5, 6.5, 8, 9.5, 11, 12.5, 14, 15.2]
    for a, b in zip(Y, Y[1:]): sk.bar((stem_x(a) + .1, a, 0), (stem_x(b) + .1, b, 0), .96, .95, st, up=(1, 0, 0), ends=False)
    lowr = lambda X: 6.2 + 5.6 * np.clip((X - 45.6) / 8.6, 0, 1) ** 1.25; upr = lambda X: 11.3 + 2.4 * np.clip((X - 45.4) / 8.8, 0, 1) ** 1.6
    A = Art(44, 4, 55, 16, _oldwall(51., 'bleach', .5, .7))
    for q in range(6):
        x = 46.6 + 1.22 * q; y = float((lowr(x) + upr(x)) / 2) + .1; r = .72 - .07 * q; A.carve(A.scroll(x, y, r, 1.7, .6, 1 if q % 2 else -1, .13), 'gildworn' if q % 2 else 'redworn', 4.4); A.carve(A.disc(x, y, .1), 'bleach', 5.4)
    def f(P, N, u, v): X, Y = P[:, 0], P[:, 1]; c = A.sample(X, Y); ok = (Y > lowr(X)) & (Y < upr(X)) & (X < 54.4) & (X > 45.2); d = np.minimum(Y - lowr(X), upr(X) - Y); c = mixin(c, d < .16, ramp('gildworn', 4.2 + noise(X * 4, Y * 4))); return rgba(mossy(c, noise(X / 1.5, Y / 1.2, 4.) - .1, X, Y, 'moss', .5), ok * 255.)
    for s in (-1, 1): sk.surface(lambda a, b: np.array([a, b, s * .32]), np.linspace(45, 54.6, 4) if s > 0 else np.linspace(54.6, 45, 4), [14, 11.4, 8.8, 6.], f)
    xs = np.linspace(45.6, 54.4, 9); e = timber('drift', .8, 3., 0, .1)
    for a, b in zip(xs, xs[1:]): sk.bar((a, float(lowr(a)), 0), (b, float(lowr(b)), 0), .76, .2, e, ends=False); sk.bar((a, float(upr(a)), 0), (b, float(upr(b)), 0), .8, .2, timber('gildworn', .6, 3., 0, .1), ends=False)
    wd = lambda X: 4.4 * np.clip(1 - (X - 43.2) / 11.4, 0, 1) ** .62 + .2; y0 = Z.UPPER + .55 + float(Z.sheer(45)); fl = lambda X: y0 + .012 * (X - 43) ** 2
    def grate(P, N, u, v): X, z = P[:, 0], P[:, 2]; g = (np.abs(X / .34 - np.floor(X / .34) - .5) > .26) | (np.abs(z / .34 - np.floor(z / .34) - .5) > .26); t = 3.6 + grain(z, X, 2.); return rgba(mossy(ramp('bleach', t), noise(X, z, 3.) + .05, X, z, 'moss', .55), ((np.abs(z) < wd(X)) & g) * 255.)
    sk.surface(lambda a, b: np.array([a, float(fl(a)), b]), np.linspace(43.6, 53.4, 6), np.linspace(-4.4, 4.4, 4), grate, two=True)
    for s in (-1, 1):
        for dy, r, k, q in ((1.55, .17, 'bleach', 0), (.62, .13, 'gildworn', 1), (-.35, .2, 'drift', 2), (-1.5, .15, 'bleach', 3)):
            pts = []
            for x in np.linspace(43.4, 54.2, 10): t = (x - 43.4) / 10.8; tip = float(upr(54.)) + .1; y = float(fl(x)) + dy; y = y + (tip - y) * t ** 2.2 - .5 * math.sin(t * math.pi) * (dy > 0); pts.append((x, y, s * max(.3, float(wd(np.float64(x))) - .3 * (dy < 0) * abs(dy))))
            sk.tube(pts, r, timber(k, .7, dy, 0, .15), 5)
        for x in (44.4, 46., 47.6, 49.2, 50.8):                                       # timbers of the head
            t = (x - 43.4) / 10.8; tip = float(upr(54.)) + .1; h = lambda dy: float(fl(x)) + dy + (tip - float(fl(x)) - dy) * t ** 2.2 - .5 * math.sin(t * math.pi) * (dy > 0); z = float(wd(np.float64(x))); sk.bar((x, h(-1.5), s * (z - .45)), (x, h(1.5), s * z), .2, .16, timber('bleach', .4, x, 1, .1), up=(1, 0, 0), ends=False)
    place(w, sk)


def siren(w):
    """Figurehead: a woman asleep, with a crown and her arms round real flowers. Blue gown, red mantle, gilding, what is left of them."""
    sk = Skin('gal_siren', (54.6, 12., 1.4), 3.); C = np.array([56.25, 15.05, 0.]); r = np.random.default_rng(6)
    P_ = np.array([(51.2, 8.4), (52.2, 9.5), (53.2, 10.7), (54.1, 11.9), (54.7, 12.8), (55.2, 13.5), (55.65, 14.1), (55.9, 14.45)]); R = np.array([.30, .62, .74, .60, .44, .56, .42, .20])
    def gown(P, N, u, v):
        a = v * 2 * math.pi; s = P[:, 1]; fold = np.sin(a * 9 + 1.5 * noise(s * .7, a, 2.)) * np.clip((13 - s) / 3, 0, 1); t = 3.6 + .9 * fold + .6 * noise(s * 3, a * 3, 4.); c = ramp('bluworn', t); m = noise(s / 1.1, a * 1.1, 8.) + .4 * noise(s * 3, a * 4, 3.); c = mixin(c, m > .42, ramp('bleach', t - .2)); c = mixin(c, (np.abs(s - 12.62) < .10) | (np.abs(s - 14.02 + .25 * np.abs(P[:, 2])) < .07) | ((np.abs(s - 9.5) < .10)), ramp('gildworn', 4.6)); return rgba(mossy(c, noise(s / .9, a, 5.) - .12, s, a, 'moss', .5))
    sk.tube([(x, y, 0) for x, y in P_], R, gown, 14)
    mant = lambda P, N, u, v: (lambda t: rgba(mossy(mixin(mixin(ramp('redworn', t), noise(P[:, 1] / .9, v * 4, 3.) > .45, ramp('bleach', t)), (v < .07) | (v > .93), ramp('gildworn', 4.4)), noise(P[:, 1], v * 5, 2.) - .1, P[:, 1], v * 4, 'moss', .5)))(3.4 + 1. * np.sin(v * 26 + noise(P[:, 1], v) * 2) + .4 * noise(P[:, 1] * 4, v * 9))
    sk.surface(lambda u, v: (lambda c, d: np.array([c[0], c[1], 0]) + np.array([-d[1], d[0], 0]) * (float(np.interp(u, np.linspace(0, 1, 8), R)) + .10 + .14 * (1 - u)) * math.cos((v - .5) * 3.6) + np.array([0, 0, 1.]) * (float(np.interp(u, np.linspace(0, 1, 8), R)) + .10 + .2 * (1 - u)) * math.sin((v - .5) * 3.6))(np.array([np.interp(u, np.linspace(0, 1, 8), P_[:, k]) for k in (0, 1)]), _unit(np.array([.66, .75]))), np.linspace(0, .86, 8), np.linspace(0, 1, 9), mant, two=True)
    def face(P, N, u, v):
        q = P - C; z, y, x = q[:, 2], q[:, 1], q[:, 0]; c = ramp('lime', 4.5 + .4 * noise(y * 5, z * 5, 3.) + .5 * x); f = x > .12; hair = (x < .10 - .25 * (y > .1)) | (y > .30 - .10 * np.abs(z)); c = mixin(c, hair, ramp('gildworn', 3.4 + 1.2 * np.sin(z * 24 + y * 9)))
        for s in (-1, 1): e = z - s * .165; c = mixin(c, f & ~hair & (np.abs(y - .02 + 1.6 * e * e) < .022) & (np.abs(e) < .095), ramp('drift', 1.)); c = mixin(c, f & ~hair & (np.abs(y - .15 + 1.4 * e * e) < .018) & (np.abs(e) < .11), ramp('oldoak', 3.)); c = mixin(c, f & ~hair & (np.hypot(e - s * .04, y + .11) < .055), c * .72 + ramp('rose', 5.4) * .28)
        c = mixin(c, f & (np.abs(y + .225 - .8 * z * z) < .018) & (np.abs(z) < .06), ramp('redworn', 3.2)); c = mixin(c, f & (np.abs(z) < .02) & (y > -.12) & (y < .02), ramp('lime', 3.4)); crack = f & (np.abs(z - .21 - .12 * np.sin(y * 9)) < .012) & (y < .2); c = mixin(c, crack, ramp('drift', 1.4)); return rgba(c)
    ball = lambda u, v: C + np.array([.42 * math.sin(v * math.pi) * math.cos(u * 2 * math.pi), .50 * math.cos(v * math.pi), .39 * math.sin(v * math.pi) * math.sin(u * 2 * math.pi)]); sk.surface(ball, np.linspace(0, 1, 13)[::-1], np.linspace(.02, .98, 9), face)
    gold = spar('gildworn', .7, 4., -.2, 2., 1)
    for s in (-1, 1):
        for k in range(4): z = s * (.20 + .07 * k); sk.tube([C + np.array([-.24, .22, z]), C + np.array([-.42, -.5, z * 1.25]), C + np.array([-.62 - .1 * k, -1.3, z * 1.45]), C + np.array([-1.0 - .12 * k, -2.1 - .15 * k, z * 1.2 + s * .1])], [.10, .12, .10, .03], gold, 5)
        sh = np.array([55.45, 13.95, s * .46]); el = np.array([56.0, 13.05, s * .78]); ha = np.array([56.35, 13.35, s * .16]); sk.tube([sh, el], [.17, .135], gown, 7); sk.tube([el, ha], [.13, .075], lambda P, N, u, v: rgba(ramp('lime', 4.4 + .5 * noise(P[:, 0] * 6, P[:, 1] * 6))), 6)
    for k in range(8): a = k * math.pi / 4; e = C + np.array([.33 * math.cos(a), .36, .33 * math.sin(a)]); sk.tube([e, e + np.array([.05 * math.cos(a), .34 - .1 * (k % 2), .05 * math.sin(a)])], [.07, .02], gold, 4)
    sk.tube([C + np.array([.36 * math.cos(k * math.pi / 5), .38, .36 * math.sin(k * math.pi / 5)]) for k in range(11)], .05, gold, 5); place(w, sk)
    from . import galleon_flora as V
    if not V.SHEET: V.sheet()
    B = V.Bed('gal_siren_f', (56.6, 13.6, 1.1), 3); hold = np.array([56.45, 13.35, 0.])
    for q in range(13): a = r.uniform(0, 6.28); d = _unit(np.array([.9, .55, 0]) + np.array([.25 * math.cos(a), .4 * math.cos(a), .65 * math.sin(a)])); B.leaf(hold, d, r.uniform(.35, .5), .16, ('leaf', q % 3)); B.bloom(hold + d * r.uniform(.22, .48), d, r.uniform(.28, .4), (('f5', 'cam', 'star')[q % 3], ('rose', 'milk', 'peach', 'violet')[q % 4], q % 2))
    place(w, B)


def lids(w):
    """Port lids standing open on their ropes, red inside; the red has lasted better than the ship."""
    red = lambda P, N, u, v: rgba(mixin(ramp('oxblood', 3.6 + .55 * grain(P[:, 0], P[:, 2] * 2 + P[:, 1], 3.)), (np.abs(u - .5) > .43) | (np.abs(v - .5) > .43), ramp('oxblood', 2.)))
    for sd in (-1, 1):
        L = [(X, *Z.ship(x, y, z)) for X, s, x, y, z in w.gal_ports if s == sd]
        for g, part in enumerate(np.array_split(np.arange(len(L)), 2)):
            k = Skin(f'gal_lids_{"ps"[sd > 0]}{g}', (float(np.mean([L[i][1] for i in part])), L[part[0]][2] + .4, sd * 8.2), 2.)
            for X, px, py, pz in (L[i] for i in part):
                h = float(Z.half(np.float64(px), np.float64(py + .6))) + OFF; a = math.radians(14 + 40 * float(hsh(X, sd))); o = np.array([0, math.sin(a), sd * math.cos(a)]); m = np.array([px, py + .60, sd * (h + .02)]); n = np.cross(o, [1., 0, 0]); n = n * (1 if n[1] > 0 else -1); L_ = 1.02
                if hsh(X, sd, 4.) < .16: o = np.array([0, -math.cos(.3), sd * math.sin(.3)]); n = np.array([0, math.sin(.3), sd * math.cos(.3)])                             # one or two hang shut
                c = m + o * L_ / 2; k.bar(m, m + o * L_, 1.2, .12, red, up=n); k.face(c + n * .066, (1.18, 0, 0), -o * L_, n, timber('bleach', .7, X, 0, .3))
                for q in (-.36, .36): k.tube([m + o * L_ * .9 + np.array([q, .02, 0]), m + np.array([q, 1.0, sd * .02])], .025, timber('drift', .5, 1., 1, -2), 3)
            place(w, k)


# ------------------------------------------------------------------ spars and sails
def spar(kind='bleach', lift=.3, seed=0., cap=.0, girth=2.5, axis=2, th=.60):
    """Round timber: grain along the tube (u counts its pieces), checks, moss on the upper side, rust-brown shadow below."""
    def f(P, N, u, v):
        s = P[:, axis]; a = np.floor(v * 7); t = 3.4 + lift + grain(s, v * girth, seed) + .8 * (hsh(a, seed) - .5) - 1.7 * (noise(s * .55, v * girth * 5, seed + 8) > .66) + .5 * N[:, 1]
        c = ramp(kind, t); return rgba(mossy(c, noise(s / 1.3, v * 3.1, seed + 2) + .35 * np.clip(N[:, 1], 0, 1) + cap, s, v * 2.4, 'moss', th))
    return f


def cordage(k=1.):
    def f(P, N, u, v): s = P.sum(1); return rgba(ramp('drift', 3.6 + .9 * np.sin((s * 7 + v) * 2 * math.pi) * k + noise(s * 3, v * 5)))
    return f


def masts(w):
    """Built masts with rope wooldings, fighting tops, yards, bowsprit."""
    for n, (X, top, r) in enumerate(Z.MASTS):
        y1 = (30.8, 27.8, 31.)[n]; base = (1.4, 1.4, Z.GUN)[n]; sh = spar('bleach', .3, n * 7., 0., 2.5, 1); rope = cordage(); at = (X - 1.2, (base + y1) / 2, 0)
        cut = (12., 16.7, 16.9)[n]
        for q, (a, b) in enumerate(((base, cut), (cut, y1), (y1 - 2., top))):
            sk = Skin(f'gal_mast_{n}{q}', (X - 1.6, (a + b) / 2, 0), 2. if q == 0 else 1.5)
            if q < 2:
                ys = np.linspace(a, b, 6); R = np.interp(ys, [0, 13, y1], [r * 1.06, r * 1.0, r * .82]); sk.tube([(X, y, 0) for y in ys], R, spar('drift' if q == 0 else 'bleach', .7 - .3 * q, n * 7. + q, 0., 6.3, 1, .74), 10)
                for y in np.arange(math.ceil(a / 1.9) * 1.9 + .6, b - .3, 1.9): rr = float(np.interp(y, [0, 13, y1], [r * 1.06, r, r * .82])); sk.tube([(X, y - .16, 0), (X, y + .16, 0)], rr + .13, rope, 10)
            else:
                m = a + (b - a) * .56; o = .55; sk.tube([(X + o, y, 0) for y in np.linspace(a, m, 4)], [.42, .40, .36, .32], sh, 8); sk.tube([(X + .15, y, 0) for y in np.linspace(m - 1.2, b, 4)], [.24, .22, .18, .13], sh, 6)
                for y in (a + .6, y1 + .3, m - 1.): sk.block((X - .5, y, -.5), (X + o + .5, y + .26, .5), timber('drift', .6, y, 2, .2))
                sk.tube([(X + .15, b, 0), (X + .15, b + .14, 0), (X + .15, b + .3, 0)], [.24, .3, .1], spar('gildworn', 1., 3.), 6)
            place(w, sk, SKY if q else '{view_range:.62f}')
    for n, (X, y, r) in enumerate(Z.TOPS):                                              # tops: round, with a carved parapet
        sk = Skin(f'gal_top_{n}', (X, y + 1.5, 0), 2.); R = r + .45; A = _oldwall(60. + n, 'bleach', .3, .7)
        dk = lambda P, N, u, v, R=R, X=X: rgba(mossy(A(P[:, 0], P[:, 2]), noise(P[:, 0], P[:, 2], 4.), P[:, 0], P[:, 2], 'moss', .4), ((np.hypot(P[:, 0] - X, P[:, 2]) < R) & ~Z.lubber(P[:, 0], P[:, 2], X)) * 255.)
        for a in (-1, 1):
            for b in (-1, 1): sk.facet((X + a * R / 2, y - .3, b * R / 2), (R, 0, 0), (0, 0, -R), dk, two=True)
        par = lambda P, N, u, v: rgba(np.where((((v > .2) & (v < .8)) & (np.abs(u * 1. - np.floor(u) - .5) < .36))[:, None], ramp('redworn', 3.2 + noise(P[:, 0] * 3, P[:, 1] * 3, P[:, 2] * 3)), ramp('bleach', 4.6 + .6 * noise(P[:, 0] * 4, P[:, 1] * 9, P[:, 2] * 4))), np.where((v > .28) & (v < .72) & (np.abs(u - np.floor(u) - .5) < .12), 0, 255))
        q = lambda a, v: np.array([X + (R + .22 * (1 - v)) * math.cos(a / 12 * 2 * math.pi), y - .32 + 1.05 * (1 - v), (R + .22 * (1 - v)) * math.sin(a / 12 * 2 * math.pi)]); sk.surface(q, range(13), [0, 1], par, two=True)
        q = lambda a, v: np.array([X + (R * (1 - v) + .8 * v) * math.cos(a / 12 * 2 * math.pi), y - .34 - 1.5 * v ** .7, (R * (1 - v) + .8 * v) * math.sin(a / 12 * 2 * math.pi)]); sk.surface(q, range(13), [0, .5, 1], timber('bleach', .4, 2., 1, .1), two=True); place(w, sk)
    for n, (X, y, h, r) in enumerate(Z.YARDS):
        k = Z.cock(y); bc, bs = Z.brace(y); sk = Skin(f'gal_yard_{n}', (X + 1.5, y + 1.4, 0), 1.5); P = lambda z, dy=0.: (X + 1.5 * bc + z * bs, y + k * z + dy, z * bc - 1.5 * bs); sk.tube([P(z) for z in np.linspace(-h, h, 9)], np.interp(np.linspace(-1, 1, 9), [-1, 0, 1], [r * .42, r * .8, r * .42]), spar('bleach', 0., 20. + n, .1), 7)
        for z in np.linspace(-h * .9, h * .9, 11): sk.tube([P(z - .05), P(z + .05)], r * .66 + .1, cordage(), 6)
        sk.tube([(X + .1, y, -.05), P(0)], .3, timber('drift', .3, 1.), 6); cloth = lambda P, N, u, v: rgba(ramp('lime', 3.8 + 1.3 * noise(P[:, 2] * .7, P[:, 1] * 2, 6.) + .7 * noise(P[:, 2] * 3, v * 9, 4.)))
        zs = np.arange(-h * .86, h * .86, .62); R = .30 + .13 * np.abs(noise(zs * 1.3, 0 * zs, n + 3.)); R = np.where(np.abs(noise(zs / 2.6, 0 * zs, n + 9.)) < .12, .1, R); sk.tube([P(z, .05 + r * .5) for z in zs], R, cloth, 6)       # canvas furled along the top of the yard
        for s in (-1, 1): z0 = s * h * .12; pts = [P(z0 + s * h * .83 * t, -1.15 * math.sin(min(1, t * 1.15) * math.pi) ** .5 - .05) for t in np.linspace(0, .98, 7)]; sk.tube(pts, .035, cordage(), 3)              # foot ropes
        place(w, sk)
    sk = Skin('gal_mizzenyard', (10.4, 31.4, 1.), 1.5); a, b = np.array([21.8, 20.2, .95]), np.array([-.8, 40.2, .95]); sk.tube([a + (b - a) * t for t in np.linspace(0, 1, 9)], [.12, .2, .27, .3, .3, .27, .22, .16, .1], spar('bleach', 0., 31., .1, 2., 1), 7); [sk.tube([a + (b - a) * (t - .003), a + (b - a) * (t + .003)], .38, cordage(), 6) for t in np.linspace(.08, .92, 10)]; place(w, sk)
    sk = Skin('gal_bowsprit', (52., 23.5, 0), 1.5); a, b = np.array([38.8, 15.9, 0]), np.array([64.4, 28., 0]); sk.tube([a + (b - a) * t for t in np.linspace(0, 1, 9)], np.linspace(.72, .26, 9), spar('bleach', .1, 41., .15, 4., 0), 9); [sk.tube([a + (b - a) * (t - .008), a + (b - a) * (t + .008)], .70 - .4 * t + .13, cordage(), 9) for t in np.linspace(.26, .95, 9)]
    X, y = 57.5, 23.3; sk.tube([(X, y, z) for z in np.linspace(-6, 6, 7)], [.1, .17, .22, .24, .22, .17, .1], spar('bleach', 0., 44., .1), 6)
    sk.tube([b, b + np.array([0, 3.6, 0])], [.16, .1], spar('bleach', 0., 47.), 5); t = b + np.array([0, 1.2, 0]); sk.surface(lambda a, v: t + np.array([math.cos(a / 8 * 2 * math.pi) * (.8 + .15 * (1 - v)), .5 * (1 - v), math.sin(a / 8 * 2 * math.pi) * (.8 + .15 * (1 - v))]), range(9), [0, 1], timber('redworn', .3, 2., 1), two=True); place(w, sk)


def canvas_paint(seed, tear, cross=None, W=1., H=1., bot=1.):
    """Old sailcloth in vertical cloths, each torn off at its own length; u across 0..1, v from the yard down 0..1."""
    def f(P, N, u, v):
        x, y = u * W, v * H; i = np.floor(x / .78); g = x / .78 - i; r = hsh(i, seed); r2 = noise(i * .31, 0 * i, seed + 5.); L = np.clip(tear + .55 * r2 + .22 * (r - .5), .16, 1.) * H
        end = L + .35 * noise(x * 3.7, 0 * x, seed) + .22 * noise(x * 11, 0 * x, seed + 1) - .5 * np.abs(g - .5) * (r > .5); hole = noise(x / 1.15, y / 1.7, seed + 2.) + .35 * noise(x * 1.9, y * 1.3, seed + 3.); a = (y < end) & (hole + .22 * y / H < .66)
        slit = (np.abs(g - .5) > .47) & (noise(i * 3.3, y / 1.6, seed + 6.) > .18) & (y > .5); a &= ~slit
        t = 4.6 + .8 * (r - .5) + .55 * noise(x * 2.1, y * .5, seed + 7) + .25 * noise(x * 9, y * 9, seed) - 1.3 * (np.abs(g - .5) > .455) - .8 * np.clip(noise(x / 1.4, y / 3, seed + 8.), 0, 1) - 1.1 * (hole > .5); c = ramp('lime', t)
        rf = np.abs(y / 1.9 - np.round(y / 1.9)) * 1.9; c = mixin(c, (rf < .05) & (y > 1), ramp('drift', 3.6)); c = mixin(c, (rf < .13) & (np.abs(g - .5) < .045) & (y > 1), ramp('drift', 2.4))
        pt = (hsh(i, np.floor(y / 1.3), seed + 9) > .88); c = mixin(c, pt & (np.abs(g - .5) < .34) & (np.abs(y / 1.3 - np.floor(y / 1.3) - .5) < .33), ramp('vellum', 4.6 + .5 * noise(x * 4, y * 4)))
        if cross: q, p = (u - .5) * W, (v - cross[1]) * H; d = np.minimum(np.abs(q - p), np.abs(q + p)) / 1.41; s = np.where(np.abs(q - p) < np.abs(q + p), q + p, q - p) / 1.41; kn = .30 + .22 * (np.abs(s / .95 - np.round(s / .95)) < .24); m = (d < kn) & (np.maximum(np.abs(q), np.abs(p)) < cross[0]) & (noise(x * 1.7, y * 1.7, 8.) + .4 * noise(x * 6, y * 6, 9.) < .55); c = mixin(c, m, ramp('redworn', 3. + .8 * noise(x * 3, y * 1.2, 2.) - .9 * (np.abs(g - .5) > .455)))
        c = mossy(c, noise(x / 1.5, y / 1.9, seed + 11) - .30 + .5 * np.exp(-y / .5), x, y, 'moss', .42); return rgba(c, a * 255.)
    return f


def sails(w):
    def square(name, X, y, z0, z1, H, belly, sh, foot=1., n=(8, 7)):
        """Square sail (or what is left of it) hanging from a yard between z0 and z1, the wind of another century still in it."""
        k = Z.cock(y); bc, bs = Z.brace(y); m = (z0 + z1) / 2; sk = Skin(name, (X + 2.3 * bc + m * bs, y - H / 2, m * bc - 2.3 * bs), 1.25)
        def f(u, v): z = z0 + (z1 - z0) * u; zz = z * (1 + (foot - 1) * v) + .1 * math.sin(v * 7 + u * 11); xx = 1.62 + belly * math.sin(v * 2.5) * (.45 + .55 * math.sin(u * math.pi)) + .16 * math.sin(u * 19 + v * 3); return np.array([X + xx * bc + zz * bs, y - .28 + k * z - H * v, zz * bc - xx * bs])
        sk.surface(f, np.linspace(0, 1, n[0]), np.linspace(0, 1, n[1]), sh, two=True, over=.02); place(w, sk)
    X, y, h, _ = Z.YARDS[0]; square('gal_sail_main_p', X, y, -h * .92, -1.4, 10.2, 1.7, canvas_paint(3., .62, None, h * .92 - 1.4, 10.2)); square('gal_sail_main_s', X, y, 2.6, h * .92, 10.2, 1.9, canvas_paint(17., .38, None, h * .92 - 2.6, 10.2))
    X, y, h, _ = Z.YARDS[1]; square('gal_sail_maintop', X, y, -h * .9, h * .9, 10.6, 1.8, canvas_paint(29., .86, (3.1, .46), h * 1.8, 10.6), 1.42, (10, 8))
    X, y, h, _ = Z.YARDS[2]; square('gal_sail_fore', X, y, -h * .9, h * .9, 7.4, 1.6, canvas_paint(41., .55, None, h * 1.8, 7.4), 1., (10, 6))
    X, y, h, _ = Z.YARDS[3]; square('gal_sail_foretop', X, y, -h * .9, h * .9, 9., 1.6, canvas_paint(53., .66, None, h * 1.8, 9.), 1.4, (8, 7))
    square('gal_sail_sprit', 56.2, 23.3, -5.2, 5.2, 4.2, .9, canvas_paint(61., .5, None, 10.4, 4.2), 1., (8, 5))
    # lateen of the mizzen (upright strips, cut off along yard and leech): a tall triangle under its slanting yard, half of it gone
    a, b, c0 = np.array([21.2, 20.4]), np.array([-.2, 39.4]), np.array([4.2, 22.4]); paint = canvas_paint(71., .80, None, 21., 14.); sk = Skin('gal_sail_mizzen', (9., 28.8, 2.4), 1.25); yard = lambda X: a[1] + (b[1] - a[1]) * (a[0] - X) / (a[0] - b[0])
    foot = lambda X: np.where(X > c0[0], c0[1] + (a[1] - c0[1]) * (X - c0[0]) / (a[0] - c0[0]) - .9 * np.sin(np.clip((X - c0[0]) / (a[0] - c0[0]), 0, 1) * math.pi) * -1, c0[1] + (b[1] - c0[1]) * np.clip((c0[0] - X) / (c0[0] - b[0]), 0, 1) ** 1.2)
    def cut(P, N, u, v): X, Y = P[:, 0], P[:, 1]; top, bot = yard(X), foot(X); c = paint(P, N, (X - b[0]) / 21.4, np.clip((top - Y) / 14., 0, 1)); c[:, 3] *= (Y < top - .1) & (Y > bot) & (X < a[0]) & (X > b[0]); return c
    sk.surface(lambda X, Y: np.array([X, Y, 1.3 + 1.2 * math.sin(max(0., min(1., (yard(X) - Y) / max(.5, yard(X) - float(foot(np.float64(X)))))) * 2.8)]), np.linspace(-.2, 21.2, 11), np.linspace(39.4, 19.6, 9), cut, two=True, over=.02, keep=lambda p, q, r, t: min(r[1], t[1]) < max(yard(p[0]), yard(q[0])) and max(p[1], q[1]) > min(float(foot(np.float64(p[0]))), float(foot(np.float64(q[0]))))); place(w, sk)


def net(w):
    """Shrouds with ratlines, stays and braces, with moss beards on them."""
    rope = cordage()
    for n, ((X, _, _), (y0, y1, spread), dead) in enumerate(zip(Z.MASTS, ((13.4, 28.6, 5.6), (13.7, 25.8, 3.6), (18.4, 29.6, 3.4)), (3, 9, 20))):
        for sd in (-1, 1):
            zb = float(Z.half(np.float64(X), np.float64(y0))) + 1.05; sk = Skin(f'gal_shrouds_{n}{"ps"[sd > 0]}', (X - 1.5, (y0 + y1) / 2, sd * (zb * .6 + .8)), 1.5); foot = [np.array([X + .9 - spread * t, y0 + .5, sd * zb]) for t in np.linspace(0, 1, 6)]; head = [np.array([X + .35 - .7 * t, y1, sd * .75]) for t in np.linspace(0, 1, 6)]
            sk.bar((X + 1.4, y0 - .02, sd * (zb - .34)), (X - spread - .1, y0 - .02 + float(Z.sheer(X - spread) - Z.sheer(X)) * .6, sd * (zb - .34)), .95, .2, timber('drift', .6, n, 0, .3))             # channel
            for q, (p, h) in enumerate(zip(foot, head)):
                broken = hsh(q, n, sd) < .12; e = p + (h - p) * (.55 if broken else 1); sk.tube([p, (p + e) / 2 + np.array([0, -.1, 0]), e], .055, rope, 3); sk.tube([p + np.array([0, -.46, 0]), p + np.array([0, .02, 0])], .14, timber('drift', -.4, q, 1), 5)
            for i, t in enumerate(np.arange(.045, .97, .0315 if n < 2 else .045)):
                r = hsh(i, n * 5., sd + 3.); P = [p + (h - p) * t for p, h in zip(foot, head)]; s0 = 0 if r > .16 else 1 + int(r * 18); s1 = 5 if r < .82 else 2 + int((1 - r) * 14)
                if hsh(i, n, sd * 7.) < .07 or s1 <= s0: continue
                sag = np.array([0, -.05 - .05 * r, 0]); sk.tube([P[s0], (P[s0] + P[s1]) / 2 + sag, P[s1]], .032, rope, 3)
            place(w, sk)
    ends_ = [((23.4, 29.8, 0), (41, 17.2, 0), .9, .09), ((38.4, 27, 0), (57, 23.4, 0), .7, .08), ((38.3, 37, 0), (64.2, 28.2, 0), 1.2, .07), ((13.2, 31, 0), (22, 14.4, 0), 1.1, .07), ((23.2, 43, 0), (13.4, 31.4, 0), 1.4, .06), ((13.1, 36.6, 0), (-1.4, 24.4, 1.5), .9, .06), ((23.3, 44, 0), (38.2, 37.4, 0), 1.3, .06),
             ((24.5, 26, -12.4), (12.4, 18.2, -4.6), .9, .05), ((24.5, 26, 12.4), (12.4, 18.2, 4.6), .9, .05), ((39.5, 23.6, -10), (30, 14, -6.2), .8, .05), ((39.5, 23.6, 10), (30, 14, 6.2), .8, .05), ((24.5, 26, -12), (23.2, 38, -.4), -.3, .045), ((24.5, 26, 12), (23.2, 38, .4), -.3, .045), ((39.5, 23.6, -9.8), (38.2, 34, -.3), -.2, .045), ((39.5, 23.6, 9.8), (38.2, 34, .3), -.2, .045)]
    beard = lambda P, N, u, v: rgba(ramp('palemoss', 3.2 + 1.6 * noise(P[:, 0] * 5 + P[:, 2] * 5, P[:, 1] * 1.4, 3.) - 1.4 * v), (noise(P[:, 0] * 7 + P[:, 2] * 7, P[:, 1] * .8, 5.) + 1.05 - 1.75 * v > 0) * 255.)
    for g in range(3):
        L = ends_[g::3]; mid = np.mean([(np.array(a) + np.array(b)) / 2 for a, b, *_ in L], 0); sk = Skin(f'gal_stays_{g}', mid, 1.25)
        for q, (a, b, sag, r) in enumerate(L):
            a, b = np.array(a, float), np.array(b, float); pts = [a + (b - a) * t + np.array([0, -sag * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 9)]; sk.tube(pts, r, rope, 4)
            for t in np.arange(.1, .95, .075):
                if hsh(t * 100, q, g) > .52: continue
                p = a + (b - a) * t + np.array([0, -sag * 4 * t * (1 - t), 0]); d = _unit((b - a) * np.array([1, 0, 1]) + 1e-6); l = .6 + 1.5 * hsh(t * 90, q, 5.); sk.facet(p + np.array([0, -l / 2, 0]), d * (.5 + .6 * hsh(t * 80, q)), (0, -l, 0), beard, two=True)
        place(w, sk)


def bark(kind='oldoak', lift=0., seed=0.):
    """Bark of the tree in the hatch: ridges, rings, lichen."""
    def f(P, N, u, v): s = P[:, 1] + .6 * P[:, 0] + .6 * P[:, 2]; a = v * 6.3; t = 2.7 + lift + 1.7 * np.abs(noise(a * 3.2, s * .9, seed)) * 2 - .5 + .7 * noise(a * 9, s * 3.5, seed + 3); c = ramp(kind, t); c = mixin(c, noise(a * 1.3, s * 1.2, seed + 6) + .4 * noise(a * 6, s * 6, 3.) > .52, ramp('palemoss', 1.7 + noise(a * 5, s * 5))); return rgba(mossy(c, noise(a * .9, s / 1.4, seed + 9) + .25 * np.clip(N[:, 1], 0, 1), a, s, 'moss', .38))
    return f


def tree(w):
    """The blossom tree: one great twisting stem from the ballast up through both hatches, roots over the hold, boughs over the waist."""
    b = bark(); P = np.array(Z.STEM, float); t = np.linspace(0, len(P) - 1, 17); path = np.stack([np.interp(t, range(len(P)), P[:, i]) for i in range(3)], 1); R = np.interp(path[:, 1], [1.6, 3, 6, 11, 16, 19.4], [1.55, 1.05, .95, .88, .72, .5])
    for q, (i, j, y) in enumerate(((0, 7, 3.6), (6, 12, 9.4), (11, 17, 15.))):
        sk = Skin(f'gal_tree_{q}', (28.6, y, .9), 2.); sk.tube(path[i:j], R[i:j], b, 9)
        if q == 0:
            for a, l, h in ((.3, 4.6, .5), (1.4, 3., .8), (2.3, 4.2, .4), (3.3, 5.6, .6), (4.4, 3.4, .9), (5.5, 4.8, .5)):
                pts = [P[0] + np.array([math.cos(a + .25 * math.sin(k * 2.2)) * k * l / 5 + math.cos(a) * .5, (1.5 * h * (1 - k / 5) ** 2 + (2.35 + float(Z.sheer(30.4 + math.cos(a) * k * l / 5)) - 1.6) + .10 * math.sin(k * 2.)), math.sin(a + .25 * math.sin(k * 2.2)) * k * l / 5 + math.sin(a) * .5]) for k in range(6)]; sk.tube(pts, [.5, .4, .32, .24, .16, .06], b, 6)
        if q == 2:
            for (o, e) in Z.BOUGHS: o, e = np.array(o), np.array(e); m = [o + (e - o) * np.array([k, k ** 1.3, k]) + np.array([.25 * math.sin(k * 7), .15 * math.sin(k * 9), .2 * math.cos(k * 6)]) * math.sin(k * math.pi) for k in np.linspace(0, 1, 6)]; sk.tube(m, [.36, .32, .27, .22, .16, .1], b, 6)
        place(w, sk, '{view_range:.62f}' if q < 2 else SKY)


def rootsteps(w):
    """Roots that have made themselves into banisters along the stairs."""
    b = bark('oldoak', .3, 4.); r = np.random.default_rng(12); ship = lambda x, y, z: np.array(Z.ship(x - .5, y - .5, z - .5))
    for q, (x, y, zs, dx, n) in enumerate(w.gal_stairs):
        m = ship(x + dx * n / 2 + .5, y + n / 2 + 1.6, zs[0]); sk = Skin(f'gal_roots_{q}', m, 2.)
        for side_, z0 in ((-1, min(zs) - .02), (1, max(zs) + 1.02)):
            for k in range(3):
                o, h, f = r.uniform(0, 6), (.80, -.05, -.35)[k], r.uniform(1.1, 1.9); pts = []
                for t in np.linspace(-.12, 1.04, 11): X = x + (.5 if dx > 0 else .5) + dx * (t * n - .5); pts.append(ship(X, y + t * n + h + .20 * math.sin(t * 7 * f + o), z0 + side_ * (.13 + .15 * math.sin(t * 6 * f + 2 * o))))
                pts[0] = ship(x + .5 - dx * 1.1, y - .25, z0 + side_ * r.uniform(0, .5)); sk.tube(pts, np.linspace(.2, .10, 11) * (1. if k else .8), b, 6)
            for t in np.linspace(.12, .92, max(3, n)): X = x + .5 + dx * (t * n - .5); sk.tube([ship(X, y + t * n - .5, z0 + side_ * .12), ship(X + r.uniform(-.2, .2), y + t * n + .25, z0 + side_ * .2), ship(X + r.uniform(-.12, .12), y + t * n + .8, z0 + side_ * .12)], [.11, .06, .05], b, 5)
            for t in np.arange(.16, .98, .13):                                     # roots running down the side
                X = x + .5 + dx * (t * n - .5); top = y + t * n - .3; pts = [ship(X + .3 * math.sin(k_ * 1.4 + t * 40) * k_ / 5 - dx * .2 * k_, top + (y - .1 - top) * k_ / 5, z0 + side_ * (.05 + .10 * (k_ == 5) * 3 + .05 * math.sin(k_ * 2.1 + t * 9))) for k_ in range(6)]; sk.tube(pts, np.linspace(.13, .055, 6), b, 5)
        place(w, sk, '{view_range:.62f}')


def breaks(w):
    """Balustrades where the high decks end, the capstan, the coaming of the main hatch."""
    wood, cap = timber('bleach', .9, 3., 1, .1), timber('bleach', 1., 8., 2, .2)
    for e, d, base, gap in ((Z.QX, -.35, Z.QUARTER, (2., 4.7)), (Z.PX, -.35, Z.POOP, (-3.9, -1.2)), (Z.FX, .35, Z.FORE, (-4.9, -2.2)), (Z.BX, -.35, Z.FORE, (-.95, .95))):
        x = e + d; y = float(base + Z.dsheer(x, base)); W = float(Z.half(np.float64(x), np.float64(y + .5))) - .1; sk = Skin(f'gal_break_{int(e)}', (x + .8 * np.sign(d) * -1, y + 1.2, 0), 2.)
        for a, b in ((-W, gap[0]), (gap[1], W)):
            if b - a < .5: continue
            sk.bar((x, y + 1.02, a), (x, y + 1.02, b), .3, .14, cap); sk.bar((x, y + .1, a), (x, y + .1, b), .26, .18, cap); [baluster(sk, x, z, y + .18, y + .96, wood, .075) for z in np.arange(a + .3, b - .15, .36)]
            for z in (a, b): sk.bar((x, y - .1, z), (x, y + 1.22, z), .26, .26, wood, up=(1, 0, 0)); sk.tube([(x, y + 1.22, z), (x, y + 1.30, z), (x, y + 1.42, z), (x, y + 1.52, z)], [.08, .14, .13, .04], timber('gildworn', .8, 2., 1), 6)
        place(w, sk)
    ship = lambda x, y, z: np.array(Z.ship(x - .5, y - .5, z - .5)); sk = Skin('gal_cheek', ship(127.6, 85., -304.), 1.5)          # the timber lashed to the main mast that carries the ladder
    for z in sorted({q for _, q in w.gal_cheek}): ys = [y for y, q in w.gal_cheek if q == z]; a, b = min(ys) - .02, max(ys) + 1.02; sk.bar(ship(125.5, a, z + .5), ship(125.5, b, z + .5), 1.03, 1.03, timber('drift', .5, 13. + z, 1, -.15), up=(1, 0, 0)); [sk.bar(ship(125.5, y, z + .5), ship(125.5, y + .24, z + .5), 1.1, 1.1, cordage(.6), up=(1, 0, 0)) for y in np.arange(a + 1.1, b - .4, 2.1)]
    place(w, sk)
    c = np.array(Z.ship(*(q - .5 for q in w.gal_capstan))); y0 = float(c[1]); sk = Skin('gal_capstan', c + np.array([1.4, .9, 0]), 2.); X, _, z = c; b = spar('drift', .3, 9., 0., 5., 1)
    sk.tube([(X, y0 + q, z) for q in (0, .16, .2, .95, 1.0)], [.86, .84, .62, .5, .52], b, 10); sk.tube([(X, y0 + q, z) for q in (1.0, 1.06, 1.36, 1.42)], [.56, .92, .94, .86], spar('bleach', .5, 9., .3, 5., 1), 12); top = lambda P, N, u, v: rgba(mossy(ramp('bleach', 3.8 + grain(P[:, 0], P[:, 2], 2.)), noise(P[:, 0] * 1.4, P[:, 2] * 1.4, 5.), P[:, 0], P[:, 2], 'moss', .1), (np.hypot(P[:, 0] - X, P[:, 2] - z) < .87) * 255.); sk.facet((X, y0 + 1.42, z), (1.76, 0, 0), (0, 0, -1.76), top)
    for q in range(8): a = q * math.pi / 4 + .2; o = np.array([math.cos(a), 0, math.sin(a)]); sk.bar(np.array([X, y0 + .55, z]) + o * .5, np.array([X, y0 + .5, z]) + o * .86, .14, .7, b)
    for q in (1, 4, 6): a = q * math.pi / 4 + .2; o = np.array([math.cos(a), 0, math.sin(a)]); sk.bar(np.array([X, y0 + 1.21, z]) + o * .9, np.array([X, y0 + (1.21 if q != 4 else .45), z]) + o * (2.3 if q != 4 else 2.2), .11, .11, wood)
    sk.tube([np.array([X, y0 + .4 + .16 * k / 6, z]) + np.array([math.cos(k * 1.05), 0, math.sin(k * 1.05)]) * .66 for k in range(20)], .055, cordage(.6), 4); place(w, sk)
    y = Z.UPPER + float(Z.sheer(30)) + .02; sk = Skin('gal_coaming', (30, y + 1., 3.2), 2.)
    for a, b in (((27.3, -2.35), (32.7, -2.35)), ((27.3, -2.35), (27.3, 2.35)), ((32.7, -2.35), (32.7, 1.)), ((27.3, 2.35), (32.7, 2.35))): sk.bar((a[0], y + .2, a[1]), (b[0], y + .2, b[1]), .24, .46, timber('bleach', .6, a[0], 0 if a[1] == b[1] else 2, .25))
    place(w, sk)


def dress(w):
    from . import galleon_rooms, galleon_mesh
    galleon_mesh.recall(); sides(w); stern(w); bow(w); siren(w); lids(w); masts(w); sails(w); net(w); tree(w); rootsteps(w); breaks(w); galleon_rooms.rooms(w)
