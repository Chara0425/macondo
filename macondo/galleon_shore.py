"""Models on the ground round the galleon: blood lilies of the dark region, flowers of the clearing and the gorge, the camp's shelter,
and the grey sea with its surf, driftwood and the ship's boat that got this far.  Drawn in blocks relative to a point of the world."""
import math
from .paths import font as font_of

import numpy as np

from . import blocks as bl
from .galleon_flora import Bed, KINDS
from .galleon_mesh import Skin, noise, hsh, ramp, rgba, mixin, _unit, grain, planks, worley, mossy
from .galleon_skin import bark, spar, timber, cordage

DAY = '{view_range:2.2f,Tags:["gal_far"],brightness:{sky:15,block:0}}'
NEAR = '{view_range:.8f}'
TUFT = '{view_range:.8f,Tags:["gal_far"],brightness:{sky:15,block:0}}'


def stand(w, sk, x, y, z, extra=NEAR):
    if sk.write(): w.prop(x, y, z, sk.name, sk.scale, 180, 0, extra)


class LandBed(Bed):
    def __init__(self, name, seed): super().__init__(name, (0, 0, 0), seed); self.up = np.array([0, 1., 0])


def beds(w, name, spots, seed, extra=NEAR, cell=6., light=None):
    """spots = [(x, y, z, kind, colour, size)]: baked together by squares of `cell` blocks."""
    g = {}
    for s in spots: g.setdefault((math.floor(s[0] / cell), math.floor(s[2] / cell)), []).append(s)
    for q, (k, L) in enumerate(sorted(g.items())):
        cx, cz = (k[0] + .5) * cell, (k[1] + .5) * cell; cy = float(np.median([s[1] for s in L])) + 1.; B = LandBed(f'gal_land_{name}{q}', seed * 1000 + q); B.glow = light
        for x, y, z, kind, col, size in L:
            p = np.array([x - cx, y - cy, z - cz]); KINDS[kind](B, p, col, size) if kind in KINDS else getattr(Bed, kind)(B, p, col, size)
        c = [math.floor(v) for v in (cx, cy, cz)]; k_ = 0
        while not bl.IS_AIR[w.get(*c)] and k_ < 6: c[1] += 1; k_ += 1
        B.shift(0, (0, cy - (c[1] + .5), 0)); stand(w, B, cx, c[1] + .5, cz, extra)
    return len(g)


def drifts(w, L, mask, share, tall, low, seed, step=.9):
    """Free soil cells of the mask, sown in patches."""
    from . import zone_galleon as Z
    r = np.random.default_rng(seed); x0, z0 = Z.LAND[:2]; out = []; idx = np.argwhere(mask); f = noise(L.xx / 5., L.zz / 5., seed)
    for j, i in idx:
        if r.random() > share * (1 + 1.2 * f[j, i]): continue
        x, z, y = i + x0, j + z0, int(L.H[j, i]) + 1
        if L.water[j, i] >= 0 or L.path[j, i] or w.name(x, y, z) not in ('air', 'light', 'short_grass', 'fern', 'moss_carpet', 'pale_moss_carpet', 'leaf_litter') or bl.STATE_NAME[w.get(x, y - 1, z)] not in Z.SOIL: continue
        if w.name(x, y, z) in ('short_grass', 'fern'): w.set(x, y, z, 'air')
        T = tall if r.random() < .5 else low; kind, col = T[int((f[j, i] * 2.3 + r.random() * .8 + 9) * 1.7) % len(T)]; out.append((x + r.uniform(.2, .8), y, z + r.uniform(.2, .8), kind, col, r.uniform(.75, 1.25)))
    return out


F = lambda s: [tuple(q.split(':')) if ':' in q else (q, None) for q in s.split()]


def dark(w, L):
    """The region without sun: lilies the colour of blood, ferns, and what glows."""
    m = (L.dark > .3) & (L.d['way'] > 1.5) & (L.d['way'] < 5.2); beds(w, 'dark', drifts(w, L, m, .34, F('lily:scarlet fern broad lily:scarlet fern'), F('lily:scarlet cover:scarlet fern'), 7), 7, '{view_range:.7f,brightness:{sky:3,block:8}}', 9., light=6)
    # moss beards and lit sprays from the roof of the hollow way
    r = np.random.default_rng(8); out = []; ks = np.nonzero((L.way[:, 1] < -180) & (L.way[:, 1] > -236))[0]
    from . import zone_galleon as Z
    for k in ks[::5]:
        for sd in (-1, 1):
            x, z, _ = Z._at(L, int(k), sd * r.uniform(.8, 4)); X, Zz = math.floor(x), math.floor(z); y = int(L.pw[k]) + 3
            while w.is_air(X, y, Zz) and y < L.pw[k] + 12: y += 1
            if y - L.pw[k] > 4.4 and not w.is_air(X, y, Zz) and r.random() < .7: out.append((X + .5, y - .02, Zz + .5, 'raceme' if r.random() < .6 else 'bells', 'scarlet' if r.random() < .7 else 'violet', r.uniform(.8, 1.3)))
    beds(w, 'darkroof', out, 9, '{view_range:.7f,brightness:{sky:3,block:8}}', 9., light=4)


def meadow(w, L):
    ship = np.abs(L.zz + 303) + np.maximum(np.abs(L.xx - 122) - 26, 0) * .7; m = L.clear & (ship > 8.) & (L.d['way'] > 2.2) & ~L.pad; near_ = m & (ship < 13)
    beds(w, 'clear', drifts(w, L, m & ~near_, .085, F('fern lily:milk spire:milk broad bush:milk fern'), F('daisy:milk cover:milk fern daisy:azure cover:azure'), 11), 11, TUFT, 15.); beds(w, 'hull', drifts(w, L, near_, .22, F('fern spire:azure bush:milk fern lily:milk broad'), F('cover:azure daisy:milk cover:milk'), 12), 12, TUFT, 15.)
    pad = (L.d['way'] > 2) & ~L.pad & (np.hypot((L.xx - 149) / 11., (L.zz + 270) / 9.) < 1); beds(w, 'camp', drifts(w, L, pad, .30, F('fern broad fern bush:peach'), F('fern cover:milk daisy:peach'), 13), 13, TUFT, 24.)
    g = (L.inside | L.wall) & (L.zz > -406) & (L.d['gorge'] > 2.) & (L.d['gorge'] < 9); beds(w, 'gorge', drifts(w, L, g, .16, F('fern broad fern spire:milk fern'), F('fern cover:milk cover:violet'), 14), 14, TUFT, 15.)
    o = (L.zz < -140) & (L.zz > -180) & (L.d['way'] > 2) & (L.d['way'] < 9); beds(w, 'orange', drifts(w, L, o, .13, F('bush:peach fern daisy:sun'), F('daisy:milk cover:peach daisy:peach'), 15), 15, TUFT, 15.)


def shelter(w, x, y, z):
    """Palm leaves over four crooked poles, two bedrolls, a kettle, the leader's coat on a nail."""
    sk = Skin('gal_shelter', (0, 0, 0), 2.); wood = bark('oldoak', .4, 3.); r = np.random.default_rng(4); P = [(-1.9, -1.4, 2.0), (1.9, -1.4, 2.1), (-1.9, 1.4, 2.7), (1.9, 1.4, 2.8)]
    for a, b, h in P: sk.tube([(a + r.normal(0, .05), 0, b), (a + r.normal(0, .06), h / 2, b + r.normal(0, .06)), (a, h, b)], [.09, .075, .06], wood, 5)
    for b, h in ((-1.4, 2.05), (1.4, 2.75)): sk.tube([(-2.3, h, b), (0, h - .05, b), (2.3, h + .04, b)], .065, wood, 5)
    for a in np.linspace(-1.9, 1.9, 6): sk.tube([(a, 2.05 - .28, -1.95), (a, 2.75 + .22, 1.8)], .045, wood, 4)
    def leaf(P, N, u, v): t = np.abs(u - .5) * 2; q = (v * 26 + t * 5) % 1; return rgba(ramp('vellum', 2.6 + 2.1 * (q < .55) + .8 * noise(P[:, 0] * 3, P[:, 2] * 3) - 1.6 * (t < .05)), ((t < .96) & ((q < .78) | (t < .35))) * 255.)
    for row in range(5):
        for a in np.linspace(-2.1, 2.1, 8): t = row / 4; c = np.array([a + r.uniform(-.12, .12), 1.95 + t * .82 + .06 + row * .012, -1.65 + t * 3.1]); sk.facet(c, (.72, r.uniform(-.06, .06), 0), np.array([0, -.36, -1.25]) * r.uniform(.9, 1.12), leaf, two=True)
    for a, col in ((-1.0, 'oxblood'), (.9, 'indigo')):
        cl = lambda P, N, u, v, col=col: rgba(ramp(col, 3.4 + .7 * noise(P[:, 0] * 6, P[:, 2] * 3) - 1.5 * (np.abs((P[:, 2] * 3.3) % 1 - .5) < .09))); sk.bar((a, .07, -1.1), (a, .07, .75), .74, .12, cl); sk.tube([(a - .36, .2, .82), (a + .36, .2, .82)], .14, cl, 7)
    coat = lambda P, N, u, v: rgba(ramp('drift', 2.6 + 1.2 * noise(P[:, 0] * 7, P[:, 1] * 1.6)), ((np.abs(u - .5) < .28 + .2 * v) & (v < .96 + .05 * np.sin(u * 20))) * 255.); sk.facet((1.9 - .1, 1.25, 1.33), (.62, 0, 0), (0, -1.05, 0), coat, two=True)
    stand(w, sk, x, y, z, DAY)


# ------------------------------------------------------------------ the grey sea
def lace(seed, dens=.0):
    """Foam: a net of white threads with holes, thinning towards the edges of the sheet."""
    def f(P, N, u, v):
        d, r = worley(P[:, 0] + .4 * noise(P[:, 0], P[:, 2], seed), P[:, 2] * 1.5 + .4 * noise(P[:, 0], P[:, 2], seed + 4), .62, seed); d2, _ = worley(P[:, 0], P[:, 2] * 1.5, .27, seed + 9); e = np.minimum(np.minimum(u, 1 - u) * 5, np.minimum(v, 1 - v) * 3); m = (d > .56 - .12 * dens) | (d2 > .60); m &= noise(P[:, 0] / 1.4, P[:, 2] / .9, seed + 2) + 1.1 * np.clip(e, 0, 1) + dens > .62
        return rgba(ramp('milk', 4.8 + .9 * noise(P[:, 0] * 5, P[:, 2] * 5)), m * 225.)
    return f


def surf(w, L, r):
    """Three slow rows of small waves, grey-green, with dirty foam on their brows, and sheets of foam left on the sand."""
    def glass(P, N, u, v):
        y = P[:, 1]; s = P[:, 2]; c = ramp('tin', 2.5 + 1.7 * np.clip(y, 0, 1.2) - 1.1 * ((v > .5) & (v < .7)) + .7 * noise(P[:, 0] * .9, v * 7, 3.) + .4 * noise(P[:, 0] * 4, v * 19, 5.)) * np.array([.86, .97, .92]); fo = noise(P[:, 0] * 1.6, v * 4, 8.) + .6 * noise(P[:, 0] * 5, v * 12, 2.) + 2.2 * np.exp(-((v - .50) / .07) ** 2) - .45 + 1.5 * (v > .70) + .5 * ((v > .55) & (v < .7)); c = mixin(c, fo > .55, ramp('milk', 4.4 + 1. * noise(P[:, 0] * 6, v * 20))); e = np.minimum(u, 1 - u); a = np.where(v < .1, 235 * v / .1, 240.); a = np.where((v > .8) & (noise(P[:, 0] * 2.4, v * 9, 6.) + .5 * noise(P[:, 0] * 7, v * 20, 6.) < (v - .8) * 5 - .4), 0, a); return rgba(c, a)
    prof = [(-2.6, 0), (-1.5, .10), (-.7, .30), (-.2, .48), (.12, .50), (.34, .34), (.46, .12), (.7, .03), (1.7, .02), (2.5, .01)]
    for row, (dz, k) in enumerate(((-3.4, 1.25), (-9.5, 1.9), (-17., 2.4))):
        for n, x in enumerate(range(57 + 7 * row, 160, 21)):
            z = float(np.mean([L.shore[min(max(x + d, 56), 167)] for d in range(0, 21, 3)])) + dz + r.uniform(-1.4, 1.4); sk = Skin(f'gal_wave_{row}{n}', (0, 0, 0), .8); q = 23.
            def f(u, v): i = min(len(prof) - 2, int(v)); t = v - i; a, b = prof[i], prof[i + 1]; e = math.sin(math.pi * min(1, max(0, u * .96 + .02))) ** .45; return np.array([(u - .5) * q, (a[1] + (b[1] - a[1]) * t) * k * e, (a[0] + (b[0] - a[0]) * t) * k + 1.1 * math.sin(u * 5. + n * 2.1 + row) + .3 * math.sin(u * 13. + n)])
            sk.surface(f, np.linspace(0, 1, 13), range(len(prof)), lambda P, N, u, v: glass(P, N, u, v / (len(prof) - 1)), two=True, over=.02); stand(w, sk, x + 10.5, 62.86, z, DAY)
    for n, x in enumerate(range(58, 164, 7)):
        z = float(np.mean([L.shore[min(max(x + d, 56), 167)] for d in range(0, 7, 2)])); sk = Skin(f'gal_lace_{n}', (0, 0, 0), 1.); wd = r.uniform(6.5, 8.6); dp = r.uniform(2., 3.4); fn = lace(20. + n, .1); sk.surface(lambda u, v: np.array([(u - .5) * wd, 0, (v - .5) * dp + .35 * math.sin(u * 9 + n)]), np.linspace(0, 1, 5), np.linspace(0, 1, 3), fn, two=True); stand(w, sk, x + 3.5, 63.03 + .012 * (n % 3), z + 1.1, DAY)


def logs(w, L, r, y_):
    """Bleached trees the sea has thrown back: one giant with its plate of roots, and smaller ones."""
    def pale(P, N, u, v): s = P[:, 0] * .9 + P[:, 2] * .5; a = v * 6.3; t = 4. + 1.5 * noise(a * 2.4, s * .7, 6.) + .8 * noise(a * 7, s * 1.6, 3.) - 1.7 * (noise(a * 5, s * .5, 9.) > .55) + .5 * N[:, 1]; return rgba(ramp('bleach', t))
    for q, (x, d, l, an, t) in enumerate(((101, 6.5, 10.5, .30, .74), (142, 6, 6., -.4, .36), (76, 7, 5., .9, .30), (152, 4, 7., .3, .42), (105, 9.5, 3.6, -.5, .22))):
        z = L.shore[x] + d; y = y_(x, z); sk = Skin(f'gal_log_{q}', (0, 0, 0), 2.); D = np.array([math.cos(an), 0, math.sin(an)]); S = np.array([-D[2], 0, D[0]])
        at = lambda s: D * l * (s - .5) + np.array([0, t * .72 + .10 * math.sin(s * 5 + q), 0]) + S * .22 * math.sin(s * 4 + q); sk.tube([at(s) for s in np.linspace(0, 1, 8)], np.interp(np.linspace(0, 1, 8), [0, .1, 1], [t * 1.25, t, t * .42]), pale, 8)
        for k in range(9 if q in (0, 3) else 5): a = k * 6.283 / (9 if q in (0, 3) else 5) + r.uniform(-.2, .2); o = S * math.cos(a) + np.array([0, 1, 0]) * math.sin(a); e = at(0); L_ = t * r.uniform(1.6, 3.1); sk.tube([e, e + o * L_ * .5 - D * .3 * t, e + o * L_ - D * r.uniform(.2, 1.) * t + np.array([0, -.1 * t, 0])], [t * .42, t * .26, t * .07], pale, 5)
        for s in (.36, .55, .74, .9)[:3 + (q == 0)]: a = r.uniform(.3, 2.8); o = S * math.cos(a) + np.array([0, 1, 0]) * math.sin(a); e = at(s); h = t * r.uniform(1.8, 3.6); sk.tube([e, e + o * h * .5 + D * .2 * h, e + o * h + D * .75 * h], [t * .3, t * .2, t * .06], pale, 5)
        stand(w, sk, x, y, z, DAY)


def boat(w, L, r, y_):
    """The boat of the galleon: it did get to the sea, a hundred years before him. Keel, ribs, the planks of one side."""
    bx = 121; bz = L.shore[bx] + 5.2; y = y_(bx, bz); sk = Skin('gal_boat', (0, 0, 0), 2.); H = 3.5; wood, plank = timber('bleach', .7, 3., 0, -2), None
    wd = lambda s: 1.28 * max(0., 1 - abs(s) ** 2.6) ** .6; K = lambda s: .05 + .55 * abs(s) ** 3; top = lambda s: 1.02 + .38 * s * s
    def rib(s, sd): return [np.array([s * H, K(s) + (top(s) - K(s)) * v, sd * wd(s) * min(1., (v * 1.02) ** .55)]) for v in (0, .12, .3, .55, .8, 1.06)]
    sk.tube([(s * H, K(s) - .02, 0) for s in np.linspace(-1, .98, 11)], .10, wood, 5); sk.tube([(.97 * H, K(.97), 0), (1.02 * H, .95, 0), (1.05 * H, 1.75, 0)], [.10, .09, .07], wood, 5)
    for q, s in enumerate(np.linspace(-.84, .84, 9)):
        for sd in (-1, 1):
            if (q, sd) in ((3, 1), (7, 1)): continue
            p = rib(s, sd); p = p[:4] if (q, sd) in ((4, 1), (6, 1)) else p; sk.tube(p, np.linspace(.062, .045, len(p)), wood, 5)
    def boards_(sd, gone):
        def f(P, N, u, v): i = np.floor(v * 7); g = v * 7 - i; t = planks(P[:, 0], v * 7 * .2, .2, 40. + sd, 2.6)[0]; miss = (noise(P[:, 0] / 1.1, i * 1.7, 5. + sd) > gone) | (np.abs(g - .5) > .46); c = ramp('bleach', t + .7); c = mixin(c, i == 6, ramp('bluworn', t + .4)); return rgba(mossy(c, noise(P[:, 0], v * 4, 3.) - .3, P[:, 0], v * 1.4, 'palemoss', .5), ~miss * 255.)
        return f
    for sd, gone in ((-1, .42), (1, -.12)): sk.surface(lambda s, v: (lambda p: p + np.array([0, 0, sd * .06]))(np.array([s * H, K(s) + (top(s) - K(s)) * v, sd * wd(s) * min(1., (v * 1.02) ** .55)])), np.linspace(-.95, .95, 9), np.linspace(1, 0, 6), boards_(sd, gone), two=True)
    name = Image_text('SOLEDAD'); W = wd(-.84) * 2
    for U, d, k in (((0, 0, 1.5), 0, 1), ((0, 0, -1.5), .02, 0)): sk.facet((-.95 * H + d, .82, 0), U, (0, -.55, 0), lambda P, N, u, v, k=k: rgba(mixin(ramp('bleach', 4.4 + noise(P[:, 2] * 4, P[:, 1] * 9)), name(u, v) & bool(k), ramp('indigo', 2.6)), (np.abs(u - .5) < .5 - .12 * v) * 255.))      # the name only outside
    for s in (-.3, .32): sk.bar((s * H, .62, -wd(s) * .95), (s * H, .62, wd(s) * (.95 if s < 0 else .2)), .26, .05, wood)          # thwarts
    a = math.radians(17); R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); b = math.radians(-14); R = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ R; sk.turn(0, R); sk.q = [(c * 1.42, x, y_1, n, w_ * 1.42, h_ * 1.42, *q_) for c, x, y_1, n, w_, h_, *q_ in sk.q]; sk.shift(0, (0, -.16, 0)); stand(w, sk, bx, y, bz, DAY)
    sk = Skin('gal_oar', (0, 0, 0), 2.); sk.tube([(-1.5, .06, .2), (0, .07, 0), (1.1, .05, -.12)], .04, wood, 5); sk.bar((1.05, .05, -.11), (1.9, .05, -.2), .22, .035, wood); stand(w, sk, bx - 5.6, y_(bx - 5, bz + 1.9), bz + 1.9, DAY)
    w.barrel(int(bx) + 6, int(y_(bx + 6, bz + 1.4)), int(math.floor(bz + 1.4)), 'south', [w.book_item('瓶中信', '船长', ['捡到这封信的人：\n\n我们的船没有沉。\n它只是停在了\n一个没有水的地方。', '小艇派出去找海。\n如果海看见这张纸，\n请转告它：\n我们还在等。', '又及：\n不用急。\n花开得很好。'], 13)]); return bx, y, bz


def Image_text(s):
    from PIL import Image, ImageDraw
    f = font_of('timesbd.ttf', 11); im = Image.new('1', (48, 17)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((24, 8), s, font=f, fill=1, anchor='mm'); a = np.array(im); return lambda u, v: a[np.clip((v * 17).astype(int), 0, 16), np.clip((u * 48).astype(int), 0, 47)]


def weed(w, L, r, y_):
    """Tide line: ropes of brown weed, sea grapes, a net with floats."""
    def f(P, N, u, v): return rgba(ramp('oldoak', 2.4 + 1.6 * noise(P[:, 0] * 6, P[:, 2] * 6) + .8 * N[:, 1]))
    for n, x in enumerate(range(61, 164, 9)):
        z0 = L.shore[x] + 2.6; sk = Skin(f'gal_weed_{n}', (0, 0, 0), 1.5); y = y_(x, z0)
        for k in range(7): a = r.uniform(-1.6, 1.6); c = np.array([r.uniform(-3.5, 3.5), .03, r.uniform(-.5, .5)]); sk.tube([c + np.array([s * math.cos(a * .3), .02 * math.sin(s * 5), s * math.sin(a * .3) + .1 * math.sin(s * 6 + k)]) for s in np.linspace(-.8, .8, 6)], [.02, .045, .05, .045, .04, .015], f, 4)
        stand(w, sk, x, y, z0, DAY)


def strand(w, L):
    """Skin of the beach: ash-grey sand with ripples, tide lines, a wet mirror along the water, shells."""
    x0, x1 = 84, 146; g = {}
    H = lambda x, z: int(w.height[z - w.Z0, x - w.X0]); sh = lambda X: np.interp(X, sorted(L.shore), [L.shore[k] for k in sorted(L.shore)])
    def sand(P, N, u, v):
        X, z = P[:, 0], P[:, 2]; d = z - sh(X) + .9 * noise(X / 3., 0 * X, 3.) + .4 * noise(X * 1.1, 0 * X, 4.); rp_ = np.sin((z + .5 * noise(X / 2.2, z / 1.3, 5.) + .06 * X) * 11.); t = 3.7 + .30 * rp_ * (d > 3.2) + .45 * noise(X / 4, z / 2.4, 6.) + .9 * (hsh(np.floor(X * 16), np.floor(z * 16), 2.) - .5) + .5 * noise(X * 3, z * 3, 7.) + .4 * np.clip((d - 4) / 6, 0, 1); c = ramp('tin', t) * .28 + ramp('drift', t + .5) * .76
        wet = np.clip((3.1 - d) / 1.6, 0, 1); c = c * (1 - .34 * wet)[:, None] + np.array([96, 112, 124.]) * (.30 * wet * (.75 + .5 * noise(X / 2.6, z / .8, 9.)))[:, None]
        for q, k in ((3.2, .55), (5.7, .7), (8.4, .8)): m = (np.abs(d - q) < .07 + .06 * noise(X * 2, 0 * X, q)) & (noise(X * 1.7, z * 3, q) > -.25); c = np.where(m[:, None], c * k, c)
        a, r = worley(X, z, .37, 12.); m = (a < .15) & (r > .955); c = mixin(c, m, ramp('milk', 2.6 + 2 * r)); m = (a < .21) & (r < .05); c = mixin(c, m, ramp('drift', 2.2 + 9 * r)); return rgba(c)
    rows = {}
    for z in range(-440, -408):
        run = None
        for x in range(x0, x1 + 1):
            h = H(x, z); n = bl.STATE_NAME[w.get(x, h, z)]; ok = h >= 61 and n in ('gravel', 'light_gray_concrete_powder', 'sand', 'dead_bubble_coral_block') and x < x1 and L.water[L.at(x, z)] < 0; t = w.name(x, h + 1, z); top = h + 1 + (.5 if ok and t.endswith('_slab') else 0);
            if run and (not ok or top != run[1] or x - run[0] >= 6): rows.setdefault((run[0] // 12, z // 8), []).append((run[0], x, z, run[1])); run = None
            if ok and not run: run = (x, top)
    for q, (k, R_) in enumerate(sorted(rows.items())):
        cx, cz = k[0] * 12 + 6., k[1] * 8 + 4.; cy = 63.6; sk = Skin(f'gal_strand_{q}', (0, 0, 0), 1.); o = np.array([cx, cy, cz]); f = lambda P, N, u, v, o=o: sand(P + o, N, u, v)
        for a, b, z, y in R_:
            sk.facet(np.array([(a + b) / 2, y + .012, z + .5]) - o, (b - a + .01, 0, 0), (0, 0, 1.01), f)
            for x in range(a, b):
                for dz, n in ((1, 1), (-1, -1)):
                    hh = H(x, z + dz) + 1; hh = hh + .5 if w.name(x, hh, z + dz).endswith('_slab') else hh
                    if y - 1.6 < hh < y - .2: sk.face(np.array([x + .5, (y + hh) / 2, z + .5 + dz * .512]) - o, (1.01, 0, 0), (0, hh - y, 0), (0, 0, dz), f)
            for x, dx in ((a, -1), (b - 1, 1)):
                hh = H(x + dx, z) + 1; hh = hh + .5 if w.name(x + dx, hh, z).endswith('_slab') else hh
                if y - 1.6 < hh < y - .2: sk.face(np.array([x + .5 + dx * .512, (y + hh) / 2, z + .5]) - o, (0, 0, 1.01), (0, hh - y, 0), (dx, 0, 0), f)
        stand(w, sk, cx, cy, cz, DAY)


def shore(w, L):
    r = np.random.default_rng(31)
    def y_(x, z):
        x, z = int(math.floor(x)), int(math.floor(z)); h = int(w.height[z - w.Z0, x - w.X0]) + 1; return h - .0 if w.is_air(x, h, z) else h + (.5 if w.name(x, h, z).endswith('_slab') else 0)
    strand(w, L); surf(w, L, r); logs(w, L, r, y_); boat(w, L, r, y_); weed(w, L, r, y_)


def everything(w, L):
    from . import galleon_flora as V
    if not V.SHEET: V.sheet()
    dark(w, L); meadow(w, L); shelter(w, 156.3, 67, -268.2); shore(w, L)
