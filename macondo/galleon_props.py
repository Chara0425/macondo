"""Models that only the ship in the jungle and the grey sea need (used by zone_galleon). build() writes them into the pack.

put(c, x, y, z, name, yaw, scale) stands one with its middle over (x, z) on height y; fronts look south at yaw 0, as in props_b."""
import math

import numpy as np

from . import es, props_b as pb
from .props_b import M, Mat, canvas, flat, noise, rgba, tone

RAMP = pb.RAMP
_R = {k: pb._hex(v) for k, v in {
    'silverwood': '3a3734 5c5752 827c75 a69f97 c6c0b8 e0dbd4 f4f1ec',
    'verdigris': '1b2f2a 27473d 3a6656 54866f 78a88a a6c7a6 d9e4c4',
    'moss': '1f2a12 33431b 4b6126 678034 869d48 a9ba66 ccd592',
    'palemoss': '3b423a 535c51 6d766a 8a9285 a7ad9f c4c8ba e0e2d6',
    'orchid': '4a1240 7a1f63 a83a86 c964a4 e192c2 f3c0db fdeaf3',
    'cream': '8d8a6a b0ad88 cfcca9 e4e2c6 f2f1de fbfaf0 ffffff',
    'blood': '2a0308 4f0610 7e0b18 ad1420 d3252b ee5044 ff9a7a',
    'morpho': '0b1540 14297a 1f49b8 2f74e0 58a6f4 98d0fb dcf2ff',
    'gildworn': '3b2c17 5f4a26 8a6e3a ae9150 c9b072 dfcd9c f3e9cc',
    'bluworn': '2f3a47 455566 5f7486 7d93a2 9fb1ba c0cbcd dfe3e0',
    'redworn': '3d1a18 5e2a26 83423a a5625a bf877d d6aea4 ead3ca',
    'salam': '6a3a06 a4640c d89416 f5bf2c ffdf5a fff09a fffbd6',
}.items()}
OLDWOOD = Mat(_R['silverwood'], pb._wood, .8)
DARKWOOD = Mat(_R['silverwood'], pb._wood, .8, -1.6)
BRONZE = Mat(_R['verdigris'], pb._metal, .7)
BRONZEP = Mat(_R['verdigris'], pb._plate, .8)
MOSS = Mat(_R['moss'], lambda c: 3 + 1.5 * noise(c.X / 1.5, c.Y / 1.5, c.Z / 1.5 + c.k) + .8 * noise(c.X / 4, c.Y / 4, c.Z / 4), .5)
PMOSS = Mat(_R['palemoss'], lambda c: 3.2 + 1.4 * noise(c.X / 1.5, c.Y / 1.5, c.Z / 1.5 + c.k), .5)
ROOT = Mat('walnut', pb._wood, .7, .6)
RUSTY = pb.RUST
CARVED = Mat(_R['silverwood'], lambda c: 3.6 + .9 * noise(c.X / 3, c.Y / 5, c.Z / 3 + c.k) + .5 * noise(c.X, c.Y, c.Z), .9)
GILD = Mat(_R['gildworn'], lambda c: 3.2 + 1.5 * noise(c.X / 4, c.Y / 4, c.Z / 4 + c.k), .9)


def _leaf(m, p, yaw, lens, angles, w, mat, k=0):
    """Strap leaf: pieces of a bent ribbon from p, leaning over in direction yaw (0, 90, 180, 270)."""
    i = m.n(); y, z = 0., 0.
    for q, (l, a) in enumerate(zip(lens, angles)):
        ww = w * (1 - .16 * q); m.box((-ww / 2, y, z - .12), (ww / 2, y + l, z + .12), mat, ('x', a, (0, y, z)), faces='north south', k=k + q)
        y += l * math.cos(math.radians(a)); z += l * math.sin(math.radians(a))
    if yaw: m.turn(i, 'y', yaw)
    m.shift(i, *p)
    return (y, z)


def _bloom_orchid(ramp, lip, size=15):
    """Face of a cattleya: three narrow sepals, two broad petals, a frilled lip."""
    i = canvas(size, size); yy, xx = np.mgrid[0:size, 0:size]; c = (size - 1) / 2; x, y = (xx - c) / c, (yy - c) / c; r = np.hypot(x, y); a = np.degrees(np.arctan2(x, -y)) % 360
    R = _R[ramp]
    def petal(at, wide, long): d = (a - at + 180) % 360 - 180; return (np.abs(d) < wide * np.sqrt(np.clip(1 - (r / long - .45) ** 2 * 2.2, 0, 1))) & (r < long)
    for at, wide, long, t in ((0, 17, .98, 4), (125, 17, .95, 3.4), (235, 17, .95, 3.4), (62, 34, .92, 4.8), (298, 34, .92, 4.8)):
        m = petal(at, wide, long); i[m] = R[np.clip(np.rint(t - .8 * r + .9 * noise(xx / 2, yy / 2)), 0, 6).astype(int)][m]
    m = (((x) / .3) ** 2 + ((y - .42) / .44) ** 2 < 1); L = _R.get(lip, RAMP.get(lip)); i[m] = L[np.clip(np.rint(3.8 - 2.2 * (y - .2)), 0, 6).astype(int)][m]
    m = (np.abs(x) < .13) & (y > .02) & (y < .4); i[m] = rgba('fcdb45'); return i


def _orchid(name, ramp, lip, n=6):
    m = M(name); G = Mat('leaf', pb._cloth, .5, -.4)
    m.box((-2.4, 0, -2.4), (2.4, 1.6, 2.4), MOSS).box((-3.4, 0, -1.2), (-1.2, 1, 1.4), MOSS).box((1, 0, .4), (3.4, 1.1, 2.6), PMOSS)
    for q, yaw in enumerate((0, 90, 180, 270, 45, 225)): _leaf(m, (0, 1.2, 0), yaw, (3.4, 3.2, 2.8), (22.5, 45 + 22.5 * (q % 2), 90), 2.1, G, q)
    for (x, z) in ((-1.2, .8), (1.3, .4), (.2, -1.3)): m.cyl((x, z), .8, 1.2, 4.6, Mat('leaf', pb._smooth, .4, .5))
    f = _bloom_orchid(ramp, lip); st = Mat('leaf', pb._smooth, .3)
    spots = [(-4.2, 9.5, 3.4, -22.5), (.2, 11.6, 3.9, 0), (4.4, 10, 3, 22.5), (-1.9, 6.6, 5.2, 0), (2.6, 6.2, 5.4, 22.5), (-5.6, 5.6, 4.2, -45), (0, 9, -3.8, 180)][:n]
    for x, y, z, a in spots:
        m.box((x * .35 - .15, 2, z * .3 - .15), (x * .35 + .15, y - .4, z * .3 + .15), st); m.box((min(x * .35, x) - .1, y - .6, z * .3 - .15), (max(x * .35, x) + .1, y - .3, z * .3 + .15), st)
        i = m.n(); m.sheet((x - 2.6, y - 2.6, z), (x + 2.6, y + 2.6, z), f, ('y', a, (x, y, z)) if a else None, light=2)
    return m.done(.9)


def gal_orchid_pink(): return _orchid('gal_orchid_pink', 'orchid', 'crimson')
def gal_orchid_white(): return _orchid('gal_orchid_white', 'cream', 'orchid', 7)


def gal_orchid_hang():
    """Hanging spray of small white and violet orchids: its top (moss ball) is fixed under a yard, chain or beam; put() height = lowest flower."""
    m = M('gal_orchid_hang'); f, g = _bloom_orchid('cream', 'orchid', 11), _bloom_orchid('orchid', 'yellow', 11); st = Mat('leaf', pb._smooth, .3)
    m.box((-2.6, 28, -2.6), (2.6, 32, 2.6), PMOSS).box((-1.6, 26.6, -1.8), (1.4, 28, 1.6), MOSS)
    for q, (x, z, l) in enumerate(((-1.4, .8, 26), (1.5, 1, 20), (.2, -1.4, 16))):
        y = 28.
        m.box((x - .12, y - l, z - .12), (x + .12, y, z + .12), st)
        for k in range(int(l / 3.1)):
            yy = y - 3 - 3.1 * k; s = 1 if k % 2 else -1; X = x + s * 1.2; Z = z + .9 * (-1 if q == 2 else 1); m.sheet((X - 1.6, yy - 1.6, Z), (X + 1.6, yy + 1.6, Z), f if (k + q) % 3 else g, ('y', s * 22.5, (X, yy, Z)), light=2)
    for yaw in (0, 90, 180, 270): _leaf(m, (0, 29, 0), yaw, (3, 3, 3), (67.5, 90, 135), 1.8, Mat('leaf', pb._cloth, .5), yaw)
    return m.done(1.)


def gal_lily():
    """Blood-red lily of the enchanted region, three open flowers, faintly glowing. About 1.1 blocks tall at scale .8."""
    m = M('gal_lily'); st = Mat('leaf', pb._smooth, .3); n = 17; i = canvas(n, n); yy, xx = np.mgrid[0:n, 0:n]; c = (n - 1) / 2; x, y = (xx - c) / c, (yy - c) / c; r = np.hypot(x, y); a = np.degrees(np.arctan2(y, x)) % 60 - 30
    p = np.abs(a) < 26 * np.sqrt(np.clip(1 - ((r - .48) / .55) ** 2, 0, 1)); i[p] = _R['blood'][np.clip(np.rint(2.6 + 2.6 * r - 1.6 * (np.abs(a) < 4)), 0, 6).astype(int)][p]; i[r < .16] = rgba('ffdf5a')
    for x0, z0, h, t, ax in ((-1.5, .6, 14, 22.5, 'z'), (2, -.4, 17.5, -22.5, 'z'), (.3, -2.2, 11, 22.5, 'x')):
        e = m.rod((x0, 0, z0), ax, t * .5 if ax == 'z' else 0, h, .5, st)
        for an, b in (('x', 67.5), ('x', 112.5)): m.sheet((e[0] - 4, e[1], e[2] - 4), (e[0] + 4, e[1], e[2] + 4), i, ('x' if an == 'x' else 'z', 22.5 if b < 90 else -22.5, tuple(e)), light=7)
        for s in (-1, 1): m.rod(e, 'z', s * 22.5, 2.6, .28, flat('ffb34a'), light=9)
    for yaw in (0, 90, 180, 270): _leaf(m, (0, 0, 0), yaw, (4, 3.6, 3), (22.5, 45, 90), 1.7, Mat('leaf', pb._cloth, .5, -.8), yaw)
    return m.done(.8)


def gal_salamander():
    """Golden salamander, black spots along the back, glowing a little; faces south. .55 blocks long at scale .4."""
    m = M('gal_salamander'); sp = lambda c: 3.6 + .8 * noise(c.X / 2, c.Y / 2, c.Z / 2) - 3.4 * ((noise(c.X / 1.5, c.Z / 1.7, 3.) > .42) & (c.face == 'up')); G = Mat(_R['salam'], sp, .6)
    m.box((-2, .7, -3.4), (2, 3, 4), G, light=6, grain='z').box((-1.7, .8, 4), (1.7, 2.8, 5.4), G, light=6).box((-2.1, .7, 5.2), (2.1, 3.2, 9), G, light=6)
    for s in (-1, 1): m.box((s * 1.2 - .45, 3.1, 6.8), (s * 1.2 + .45, 3.9, 7.8), flat('10080a')).box((s * 1.2 - .15, 3.5, 7.6), (s * 1.2 + .15, 3.95, 7.9), flat('fffbd6'), light=9)
    for z, a in ((2.8, 22.5), (-2.2, -22.5)):
        for s in (-1, 1): m.box((s * 1.6, .6, z - .7), (s * 5, 1.6, z + .7), G, ('y', s * a, (s * 1.6, 1, z)), light=5).box((s * 4.3, 0, z - 1.2 + (.9 if a > 0 else -.6)), (s * 6, .5, z + 1 + (.9 if a > 0 else -.6)), G, light=5)
    m.box((-1.5, .7, -7), (1.5, 2.6, -3.2), G, ('y', 22.5, (0, 1, -3.4)), light=6, grain='z'); m.box((-1.1, .6, -11), (1.1, 2, -6.4), G, ('y', 45, (-1.4, 1, -6.6)), light=6, grain='z'); m.box((-4.6, .5, -14), (-3.2, 1.4, -9), G, ('y', 67.5, (-4, 1, -9.4)), light=6, grain='z')
    return m.done(.4)


def _wing2(ramp, edge, spot):
    i = pb._wing().copy(); a = i[..., 3] > 0; yy, xx = np.mgrid[0:32, 0:32]; r = np.hypot(xx + 1, yy - 15); inner = a.copy()
    for _ in range(3): inner &= np.roll(inner, 1, 0) & np.roll(inner, -1, 0) & np.roll(inner, -1, 1)
    v = _R[ramp][np.clip(np.rint(3.6 + 1.3 * np.sin(np.arctan2(yy - 15, xx + 1) * 7) * .5 + 1.1 * noise(xx / 6, yy / 6) - .03 * r), 0, 6).astype(int)]; i[a] = np.array(edge); i[inner] = v[inner]
    for x, y in ((25, 19), (22, 24), (17, 6), (13, 3)): i[(np.hypot(xx - x, yy - y) < 1.1) & a] = np.array(spot)
    return i


def _flutter(name, ramp, edge, spot, phase, ticks, cyc=(67.5, 45, 22.5, 0, -22.5, 0, 22.5, 45), light=0):
    m = M(name); D = Mat('hair', pb._fur, .5, .1); w = _wing2(ramp, edge, spot); blank = canvas(32, 32); s = 7.6
    m.box((-.55, -.55, -3.6), (.55, .5, .6), D, grain='z').box((-.75, -.6, .4), (.75, .75, 2.8), D, grain='z').box((-.6, -.4, 2.8), (.6, .7, 4), D)
    for x in (-.35, .35): m.box((x - .1, .5, 4), (x + .1, .7, 7), D, ('y', 22.5 if x > 0 else -22.5, (x, .5, 4)))
    for a in sorted(set(cyc)):
        key = m.anim(f'w{int((a + 90) * 10)}', [w if cyc[(t + phase) % len(cyc)] == a else blank for t in range(len(cyc))], ticks) if len(cyc) > 1 else None
        i = m.n(); m.sheet((.3, .2, -s), (.3 + 2 * s, .2, s), (key, (0, 0, 1, 1)) if key else w, ('z', a, (.3, .2, 0)), light=light); m.mirror(i)
    return m.done(.3, len(cyc) == 1)


def gal_morpho(): return _flutter('gal_morpho', 'morpho', rgba('0b0d1c'), rgba('dcf2ff'), 0, 2, light=6)
def gal_morpho_b(): return _flutter('gal_morpho_b', 'morpho', rgba('0b0d1c'), rgba('dcf2ff'), 3, 3, (22.5, 22.5, 45, 67.5, 45, 0, -22.5, 0), light=6)
def gal_morpho_rest(): return _flutter('gal_morpho_rest', 'morpho', rgba('0b0d1c'), rgba('dcf2ff'), 0, 0, (45,), light=6)
def gal_whitefly(): return _flutter('gal_whitefly', 'cream', rgba('b0ad88'), rgba('6d766a'), 2, 2)


def gal_cannon():
    """Bronze gun gone green on its ship's carriage, roots and moss over it; muzzle to the south. 2.7 blocks long at scale 1, bore 11.5 px above the deck."""
    m = M('gal_cannon'); ax = (0, 11.5)
    for r, a, b in ((3.9, -15, -9), (3.5, -9, 3), (3, 3, 14), (2.7, 14, 23)): m.cyl(ax, r, a, b, BRONZE, axis='z')
    for r, z in ((4.4, -15.4), (4.1, -8.8), (3.8, 2.8), (3.3, 13.6), (3.5, 21), (3.2, 22.4)): m.cyl(ax, r, z, z + 1.1, BRONZEP, axis='z')
    m.box((-1.3, 10.2, 23.4), (1.3, 12.8, 23.7), flat('0b1210')).box((-1.8, 10.7, 23.4), (1.8, 12.3, 23.66), flat('0b1210')); m.cyl(ax, 1.2, -17.4, -15.4, BRONZE, axis='z'); m.box((-1.7, 9.8, -20.4), (1.7, 13.2, -17.4), BRONZE)
    for s in (-1, 1): m.box((s * 1.2 - .5, 14.6, -2), (s * 1.2 + .5, 16.4, 3), BRONZEP).box((s * 3 - .2, 10.2, -1), (s * 6 + .2, 12.6, 1.4), BRONZE)
    m.box((-1.6, 15.1, -7.4), (1.6, 15.5, -4), GILD)
    for s in (-1, 1):
        x = s * 5
        m.box((x - 1.2, 3, -16), (x + 1.2, 6.4, 9), DARKWOOD, grain='z').box((x - 1.2, 6.4, -9), (x + 1.2, 8.8, 9), DARKWOOD, grain='z').box((x - 1.2, 8.8, -3), (x + 1.2, 11, 7), DARKWOOD, grain='z').box((x - 1.4, 11, -1.8), (x + 1.4, 11.7, 3), RUSTY)
        for z in (-12, 5): m.cyl((3, z), 3, x + s * 1.3, x + s * 3.3, OLDWOOD, axis='x')
    for z in (-12, 5): m.box((-8, 2.2, z - 1), (8, 3.8, z + 1), DARKWOOD, grain='x')
    m.box((-4, 4, -15.5), (4, 5.4, 8), DARKWOOD, grain='z').box((-2, 5.4, -15), (2, 8, -9), OLDWOOD, grain='z')
    # what grew over it
    for a, b in (((-5.6, 0, -4), (-4.7, 13, -3)), ((4.2, 0, 7), (5.2, 12.5, 8)), ((-6.4, 0, 9.8), (-5.4, 9.2, 10.8))): m.box(a, b, ROOT)
    m.ring((0, 11.5, -3.5), 4.8, .9, 1.1, ROOT, axis='z', skip=(4,)); m.ring((0, 11.5, 7.6), 4, .8, 1, ROOT, axis='z', skip=(4,)); m.ring((0, 11.5, 18.6), 3.6, .7, .9, ROOT, axis='z', skip=(3, 4))
    m.box((-3, 14.8, -13.6), (2.6, 16, -9.6), MOSS).box((-2.2, 14.4, 5), (2.4, 15.2, 10.4), MOSS).box((3.6, 8.8, 7), (6.6, 9.8, 9.4), MOSS).box((-6.6, 8.8, -8.6), (-3.6, 9.7, -5.2), PMOSS)
    f = _bloom_orchid('cream', 'orchid', 11)
    for x, y, z, a in ((-1.6, 17.8, -10.6, 22.5), (1.4, 17, -12, -22.5), (1, 16.8, 8, 0), (5.4, 11.6, 8.4, 45)): m.sheet((x - 1.7, y - 1.7, z), (x + 1.7, y + 1.7, z), f, ('y', a, (x, y, z)))
    return m.done(1.1)


def gal_lantern():
    """Great stern lantern: eight-sided, gilding worn, crown on top; fireflies have moved in. 2 blocks tall at scale 1."""
    m = M('gal_lantern'); g = pb._glass('fff0b0', 46)
    m.cyl((0, 0), 1.1, 0, 5, DARKWOOD); m.cyl((0, 0), 4, 4.4, 6, GILD); m.cyl((0, 0), 6, 6, 7.4, GILD); m.ring((0, 14, 0), 6, .5, 13.4, g, light=8)
    for q in range(8): i = m.n(); m.box((-.45, 7.2, 5.5), (.45, 21, 6.4), GILD, ('y', 22.5, (0, 0, 0))); m.turn(i, 'y', 45 * q)
    m.cyl((0, 0), 6.8, 20.6, 22, GILD); m.cyl((0, 0), 5.4, 22, 24, GILD); m.cyl((0, 0), 3.4, 24, 26, GILD); m.cyl((0, 0), 1.6, 26, 28, GILD); m.box((-.4, 28, -.4), (.4, 32, .4), GILD).box((-1.4, 29.6, -.4), (1.4, 30.4, .4), GILD)
    for x, y, z in ((1, 10, 2), (-2.4, 12, -1), (2.6, 14.6, -2), (-1, 16, 2.4), (.4, 18, -1.4), (-2.6, 9, 1.8), (2.2, 17.4, 2)): m.box((x - .4, y - .4, z - .4), (x + .4, y + .4, z + .4), flat('f2ff8a'), light=15)
    m.box((-3, 7.4, -3), (2.8, 8.2, 3), MOSS, light=4).box((-6.6, 21.8, -2), (-2, 22.9, 3), MOSS).box((2.6, 5, 3), (4.6, 6.2, 5.4), PMOSS); return m.done(1.)


def gal_shaft():
    """Shaft of light falling through a gap: 3 blocks high and .8 wide at scale 1, leaning to the west; stretch with scale (w, h, w). Bright, half transparent, fading to the foot."""
    m = M('gal_shaft', 1); h, w = 48, 13; yy, xx = np.mgrid[0:h, 0:w]; a = 25 * np.sin(np.pi * (xx + .5) / w) ** 1.5 * (1 - (yy / h) ** 1.2 * .95) * (.8 + .2 * noise(xx / 2., 0., 2.)); i = np.zeros((h, w, 4), np.uint8); i[..., :3] = (255, 250, 226); i[..., 3] = np.clip(a, 0, 255)
    for t in (0, 45, 90): k = m.n(); m.sheet((-6.5, 0, 0), (6.5, 48, 0), i, light=15); m.turn(k, 'y', t)
    return m.done(1.)


def gal_mist():
    """Flat bank of morning mist, 3 x 3 blocks at scale 1; lay it with scale 6 to 10 just above the ground."""
    m = M('gal_mist', 1); n = 48; yy, xx = np.mgrid[0:n, 0:n]; r = np.hypot((xx - 23.5) / 24, (yy - 23.5) / 24); a = 20 * np.clip(1 - r ** 1.3, 0, 1) * np.clip(.62 + .8 * noise(xx / 7., yy / 11.) + .35 * noise(xx / 3., yy / 4., 5.), 0, 1); i = np.zeros((n, n, 4), np.uint8); i[..., :3] = (240, 245, 243); i[..., 3] = (a // 2 * 2).astype(np.uint8)
    m.sheet((-24, 0, -24), (24, 0, 24), i, light=10); return m.done(1.)


def gal_morion():
    """Conquistador's morion, rusted through, a fern in it: comb, upturned brim, plume tube. .55 blocks wide at scale .5."""
    m = M('gal_morion'); R_ = Mat('rust', pb._plate, .9)
    for r, y in ((6, 2), (5.8, 4), (5.2, 6), (4.2, 8), (2.8, 9.6)): m.cyl((0, 0), r, y - .2, y + 2, R_)
    m.box((-.5, 9.6, -6), (.5, 14.6, 6), R_, grain='z', cut=5); m.cyl((0, 0), 6.5, 1.4, 2.4, Mat('brass', pb._plate, .8, -1.4))
    for s in (-1, 1): m.box((-7.4, 1.2, 0), (7.4, 1.8, s * 7), R_).box((-5.4, 1.2, s * 6.6), (5.4, 1.8, s * 10.6), R_, ('x', -s * 22.5, (0, 1.4, s * 6.6))).box((-2.2, 3, s * 9.6), (2.2, 3.6, s * 13), R_, ('x', -s * 45, (0, 3, s * 9.8)))
    m.box((-6.2, 5.4, -2), (-3.6, 8.6, 3), flat('140d0c')); m.box((1, 9.4, -4), (4.4, 11.4, 0), MOSS)
    for yaw in (0, 90, 180, 270): i = m.n(); _leaf(m, (0, 0, 0), yaw, (3.4, 3.4, 3), (22.5, 45, 90), 1.6, Mat('leaf', pb._cloth, .5), yaw); m.shift(i, -4.6, 7, .6)
    return m.done(.5)


def gal_anchor():
    """Ship's anchor, rust and barnacles, wooden stock, great ring; standing upright, flukes east and west. 3 blocks tall at scale 1."""
    m = M('gal_anchor'); I = RUSTY; B = Mat('plaster', pb._plaster, .6)
    m.box((-1.3, 3, -1.3), (1.3, 40, 1.3), I, grain='y'); m.ring((0, 43, 0), 4, 1, 1.1, I, axis='z', n=8); m.box((-1.6, 34, -11), (1.6, 37.4, 11), DARKWOOD, grain='z').box((-1.9, 33.7, -4), (1.9, 37.7, -3), I).box((-1.9, 33.7, 3), (1.9, 37.7, 4), I)
    for s in (-1, 1):
        x, y = 0., 2.
        for a, l in ((90, 5), (67.5, 6), (45, 6.6), (22.5, 5)): e = m.rod((x, y, 0), 'z', -s * a, l + .6, (2.4, 2.4), I); x, y = x + s * l * math.sin(math.radians(a)), y + l * math.cos(math.radians(a))
        m.box((x - 2.6, y - 6, -2.8), (x + 2.6, y + 3, -1 + 3.8), I, ('z', s * 22.5, (x, y, 0)), cut=3)
    m.box((-2, 0, -1.6), (2, 3.4, 1.6), I)
    for x, y, z in ((1, 10, 1.1), (-1.5, 16, .8), (.4, 24, 1.2), (-6, 3.6, 1), (8, 7, 1), (1.1, 28, -.6), (-10, 9, 1.1)): m.box((x - .9, y, z), (x + .9, y + 1.8, z + 1), B)
    m.box((-2, 37.2, -9), (2, 38.6, -2), MOSS).box((-9, 3, -1.6), (-3, 5, 1.8), MOSS); return m.done(1.)


def gal_chart():
    """The captain's sea chart: vellum whose coasts have grown into real moss, a compass rose, a divider stuck in the sea. 1.6 x 1.1 blocks at scale .6, flat."""
    m = M('gal_chart'); w, h = 86, 58; yy, xx = np.mgrid[0:h, 0:w].astype(float); i = RAMP['paper'][np.clip(np.rint(4 + noise(xx / 12, yy / 12) + .5 * noise(xx / 3, yy / 3)), 0, 6).astype(int)].copy(); d = pb.canvas(1, 1)
    for x0, y0 in ((66, 42), (18, 14)):
        for a in range(0, 360, 45): pb.line(i, x0, y0, int(x0 + 60 * math.cos(math.radians(a))), int(y0 + 60 * math.sin(math.radians(a))), 'c08763')
    land = noise(xx / 15, yy / 11, 6.) + .3 * noise(xx / 4, yy / 4, 2.) > .3; i[land] = _R['moss'][2]; pb.disc(i, 66, 42, 5, 5, 'a82429'); pb.disc(i, 66, 42, 3, 3, 'f5ebd2'); i[0] = i[-1] = RAMP['paper'][2]; i[:, 0] = i[:, -1] = RAMP['paper'][2]
    m.box((-21.5, 0, -14.5), (21.5, .4, 14.5), pb.PAPER, paint={'up': i})
    ld = np.argwhere(land); g = np.random.default_rng(5)
    for y, x in ld[g.permutation(len(ld))[:26]]: s = g.uniform(1, 2.4); X, Z = x / 2 - 21.5, y / 2 - 14.5; m.box((X - s, .4, Z - s), (X + s, .8 + g.uniform(.2, 1.6), Z + s), MOSS if g.random() < .8 else PMOSS)
    for s in (-1, 1): m.rod((4, .4, 2), 'z', s * 22.5, 9, .6, pb.BRASS)
    m.cyl((4, 2), .9, 8, 9.4, pb.BRASS); return m.done(.6)


es.picture('gal_sketch', '船？')


def gal_sketch():
    """The founder's sketch: his village on a peninsula with water on every side, a ship, an arrow, much crossed out. .9 x .7 blocks at scale .5, flat."""
    m = M('gal_sketch'); w, h = 56, 44; yy, xx = np.mgrid[0:h, 0:w].astype(float); i = RAMP['paper'][np.clip(np.rint(4.4 + .9 * noise(xx / 9, yy / 9)), 0, 6).astype(int)].copy()
    land = ((xx - 26) / 13) ** 2 + ((yy - 27) / 10) ** 2 + .25 * noise(xx / 5, yy / 5) < 1; rim = land & ~(np.roll(land, 1, 0) & np.roll(land, -1, 0) & np.roll(land, 1, 1) & np.roll(land, -1, 1)); i[rim] = RAMP['hair'][2]
    for y in range(3, h, 5): i[y, :][~land[y] & (np.sin(xx[y] / 1.6 + y) > .1) & ((y > 13) | (xx[y] < 7) | (xx[y] > 50))] = RAMP['blue'][3]
    for x, y in ((22, 25), (26, 23), (30, 26), (25, 29), (29, 30)): i[y:y + 2, x:x + 2] = RAMP['hair'][1]
    pb.latin(i, 9, 10, '¿BARCO?', '57301d', 'game', 1); pb.line(i, 28, 20, 34, 12, 'a82429'); pb.line(i, 5, 32, 14, 40, 'a82429'); pb.line(i, 14, 32, 5, 40, 'a82429'); m.box((-14, 0, -11), (14, .35, 11), pb.PAPER, paint={'up': i}); m.box((11, .3, -11.4), (14.6, 1.6, -8), pb.PLASTER).box((-14.8, .3, 7), (-11.8, 1.4, 11), pb.PLASTER)
    return m.done(.5)


def gal_macaw():
    """A macaw of the hungry days, salted and hung head down by its feet; the string's upper end is the highest point. 1.1 blocks at scale .7."""
    m = M('gal_macaw'); F = Mat('crimson', pb._feather, .3); Bl = Mat('blue', pb._feather, .3); Y = Mat('yellow', pb._feather, .3, -1)
    m.box((-.15, 18, -.15), (.15, 25, .15), pb.LINEN).box((-1.6, 16.6, -.5), (-.4, 18.4, .5), Mat('grey', pb._smooth, .4)).box((.4, 16.6, -.5), (1.6, 18.4, .5), Mat('grey', pb._smooth, .4))
    m.box((-2.6, 8, -2.2), (2.6, 16.8, 2.2), F).box((-2.2, 4.4, -2), (2.2, 8.2, 2), F).box((-1.9, 1.4, -1.8), (1.9, 4.6, 2.4), F).box((-1, .2, 1.4), (1, 2.4, 3.4), pb.IVORY).box((-1.95, 2.2, 1.2), (1.95, 3.6, 2.5), pb.IVORY)
    for s in (-1, 1): m.box((s * 2.4, 3, -1.4), (s * 3.4, 15.4, 1.6), Bl, ('z', -s * 22.5, (s * 2.4, 15.4, 0)), grain='y').box((s * 2.5, 9, -1.5), (s * 3.5, 12, 1.7), Y, ('z', -s * 22.5, (s * 2.4, 15.4, 0)))
    m.box((-1.4, 16, -2.6), (1.4, 24, -1.8), F, ('x', 22.5, (0, 16, -2)), grain='y').box((-.6, 16, -3), (.6, 26, -2.6), Bl, ('x', 22.5, (0, 16, -2)), grain='y'); return m.done(.7)


def gal_nest():
    """Woven nest with three pale blue eggs, .8 blocks wide at scale .7."""
    m = M('gal_nest'); T = Mat('straw', pb._straw, .4, -1); g = np.random.default_rng(8)
    m.cyl((0, 0), 6.4, 0, 1.6, T); m.ring((0, 2.4, 0), 8, 2, 2.6, T); m.ring((0, 4, 0), 8.6, 1.8, 1.4, Mat('hair', pb._straw, .4, 1))
    for q in range(14): a = g.uniform(0, 360); i = m.n(); m.box((-4.5, 3 + g.uniform(0, 2), 7), (4.5, 3.5 + g.uniform(0, 2), 7.5), Mat('straw', pb._straw, .3, -g.uniform(0, 2)), ('y', 22.5 * g.integers(-1, 2), (0, 3, 7))); m.turn(i, 'y', 90 * (q % 4)) if q % 2 else None
    for x, z in ((-2, 1), (2, 1.4), (.2, -2.2)): m.cyl((x, z), 1.6, 1.5, 4.4, Mat(pb._hex('4d7380 6b929d 8fb3ba afcfd1 c8e2e0 deefec f3faf7'), pb._smooth, .5)); m.cyl((x, z), 1, 4.3, 5.1, Mat(pb._hex('4d7380 6b929d 8fb3ba afcfd1 c8e2e0 deefec f3faf7'), pb._smooth, .5, .6))
    m.box((4, 4, 3), (7, 5.8, 6), MOSS); return m.done(.7)


def gal_captain():
    """The captain is still at his table: doublet, ruff, hat and boots, but what sits in them is a bouquet. Sitting, seat height 7 px, faces south; 1.5 blocks tall at scale .95."""
    m = M('gal_captain'); V = Mat('crimson', pb._cloth, .6, -1.2); G = GILD; Bk = Mat('black', pb._leather, .7); W = Mat('white', pb._cloth, .6)
    for s in (-1, 1):
        x = s * 2.2; m.box((x - 1.8, 7, -1), (x + 1.8, 10.6, 9.4), V, grain='z'); m.box((x - 1.7, 0, 6.4), (x + 1.7, 7.4, 9.6), Bk).box((x - 1.8, 0, 6.2), (x + 1.8, 1.8, 12), Bk).box((x - 2.1, 6.4, 5.9), (x + 2.1, 8, 10), Bk)
        m.box((s * 4.1, 12.6, -1.6), (s * 7, 21, 1.8), V, ('x', 22.5, (s * 5, 20, 0)), grain='y').box((s * 4, 11.4, 1.6), (s * 6.8, 14, 9), V, grain='z').box((s * 3.9, 11.2, 8), (s * 6.9, 14.2, 9.4), W).box((s * 3.7, 20, -2.2), (s * 7.4, 22, 2.4), G)
    m.box((-4.2, 9.4, -2.4), (4.2, 21.6, 2.4), V, grain='y').box((-4.4, 11.2, -2.6), (4.4, 12.4, 2.6), Bk)
    for y in range(13, 21, 2): m.box((-.4, y, 2.4), (.4, y + .8, 2.9), G)
    m.cyl((0, 0), 5, 21.4, 22.8, W, n=16)
    # head of flowers
    m.box((-2.6, 22.6, -2.6), (2.6, 29.6, 2.4), MOSS); L = Mat('leaf', pb._cloth, .5)
    for yaw in (0, 45, 90, 180, 225, 270): i = m.n(); _leaf(m, (0, 0, 0), yaw, (3, 3, 2.6), (45, 67.5, 112.5), 1.9, L, yaw); m.shift(i, 0, 25, 0)
    a, b, c = _bloom_orchid('orchid', 'crimson', 13), _bloom_orchid('cream', 'orchid', 13), _bloom_orchid('bluworn', 'yellow', 11)
    for x, y, z, t, f in ((-2, 25.4, 3, -22.5, b), (2, 26, 3.2, 22.5, a), (0, 23.4, 3.7, 0, b), (-4.2, 28, 1.6, -45, a), (4, 28.6, 1.4, 45, b), (.2, 29, 2.8, 0, a), (-3, 30.6, 2, 0, b), (3, 31, 1.6, 0, c), (-.4, 26, -3.2, 180, a), (0, 14.5, 3.2, 0, c)): m.sheet((x - 2.7, y - 2.7, z), (x + 2.7, y + 2.7, z), f, ('y', t, (x, y, z)) if t else None, light=2)
    i = m.n(); m.cyl((0, 0), 6, 0, .8, Bk, n=16); m.cyl((0, 0), 3.4, .8, 4.6, Bk); m.cyl((0, 0), 3.6, .8, 1.8, G); m.box((3, 1.4, -3.4), (3.7, 3, 1), Mat('white', pb._feather, .4)).box((3.1, 2.6, -5.4), (3.6, 4.2, -2.4), Mat('white', pb._feather, .4)).box((3.2, 3.6, -6.6), (3.5, 4.8, -4.6), Mat('white', pb._feather, .4)); m.turn(i, 'z', 22.5); m.shift(i, 1.6, 31.6, -2.4)
    m.box((4.4, 14, 6), (6.6, 15, 9), MOSS).box((-4.6, 10.6, 3), (-1, 11.6, 8), MOSS).box((-3, 1.8, 8), (-1, 2.8, 11), PMOSS); return m.done(.95)


def gal_glass():
    """Ship's sand-glass in its wooden frame, half an hour that never finished. .5 blocks tall at scale .5."""
    m = M('gal_glass'); g = pb._glass('dcf0f8', 60)
    for y in (0, 14.6): m.cyl((0, 0), 4.6, y, y + 1.4, OLDWOOD)
    for x, z in ((-3.4, -3.4), (3.4, -3.4), (-3.4, 3.4), (3.4, 3.4)): m.box((x - .5, 1.2, z - .5), (x + .5, 14.8, z + .5), OLDWOOD)
    for r, a, b in ((3, 1.4, 5), (2, 5, 6.6), (.7, 6.6, 9.4), (2, 9.4, 11), (3, 11, 14.6)): m.cyl((0, 0), r, a, b, g, cap=False)
    m.cyl((0, 0), 2.5, 1.5, 3.6, Mat('straw', pb._smooth, .4)); m.cyl((0, 0), 2.4, 11, 12.4, Mat('straw', pb._smooth, .4)); m.box((1, 15.9, -2), (4.6, 17.4, 3), MOSS); return m.done(.5)


def gal_oranges():
    """Wild oranges under their tree: four fallen ones with leaves, one half eaten. .8 blocks wide at scale .5."""
    m = M('gal_oranges'); O = Mat('orange', pb._smooth, .5, .2); L = Mat('leaf', pb._cloth, .5)
    for x, z, r in ((-7, -3, 3), (-1, 4, 3.2), (6, 1, 3), (1.4, -6, 2.8)):
        m.cyl((x, z), r, .8, 2 * r - .8, O); m.cyl((x, z), r * .72, 0, 2 * r, O); m.box((x, 2 * r, z), (x + 3, 2 * r + .3, z + 1.6), L, ('z', 22.5, (x, 2 * r, z)))
    i = canvas(12, 12); yy, xx = np.mgrid[0:12, 0:12]; q = np.hypot(xx - 5.5, yy - 5.5); i[q < 6] = rgba('f09b34'); i[q < 5] = rgba('fbc05c'); i[(q < 5) & (np.abs(((np.degrees(np.arctan2(yy - 5.5, xx - 5.5)) % 45) - 22.5)) > 18)] = rgba('ffe49b')
    m.cyl((10, 7), 3, 0, 2, O, paint={'up': i}, cap=False); m.sheet((7.2, 2.05, 4.2), (12.8, 2.05, 9.8), i); return m.done(.5)


def gal_mapcross():
    """The map of the peninsula nailed to a post, torn, struck out twice: 1 block wide at scale 1, back at the north side."""
    m = M('gal_mapcross'); w, h = 32, 40; yy, xx = np.mgrid[0:h, 0:w].astype(float); i = RAMP['paper'][np.clip(np.rint(3.8 + .9 * noise(xx / 9, yy / 9)), 0, 6).astype(int)].copy()
    land = ((xx - 15) / 8) ** 2 + ((yy - 20) / 9) ** 2 + .3 * noise(xx / 4, yy / 4) < 1; rim = land & ~(np.roll(land, 1, 0) & np.roll(land, -1, 0) & np.roll(land, 1, 1) & np.roll(land, -1, 1)); i[rim] = RAMP['hair'][2]
    for y in range(2, h, 4): i[y, :][~land[y] & (np.sin(xx[y] / 1.4 + y) > .1)] = RAMP['blue'][3]
    pb.line(i, 3, 4, 28, 35, 'a82429', 2); pb.line(i, 28, 5, 4, 34, 'a82429', 2); i[(yy > 34 + 3 * noise(xx / 3, 0. * yy, 4.))] = 0; m.sheet((-8, 0, .3), (8, 20, .3), i); m.box((-.5, 18.4, 0), (.5, 19.2, 1.2), pb.IRON); return m.done(1.)


def gal_coil():
    """Anchor cable coiled down, as thick as an arm, a fern growing in the eye of it. 2 blocks across, .9 high at scale 1."""
    m = M('gal_coil'); R_ = Mat('straw', pb._cloth, .8, -.8); R2 = Mat('straw', pb._cloth, .8, -1.5)
    for q in range(5): m.ring((0, 1.4 + 2.7 * q, 0), 15.6 - .5 * q + (q % 2) * .5, 3, 2.6, R_ if q % 2 else R2, n=16)
    for q in range(3): m.ring((0, 1.4 + 2.7 * q, 0), 11.6, 3, 2.6, R2 if q % 2 else R_, n=8)
    m.box((10, 0, 12), (24, 2.6, 14.6), R_, grain='x').box((-6, 13, 9), (2, 15, 14), MOSS).box((-14, 13, -7), (-8, 14.6, -2), PMOSS)
    for yaw in (0, 45, 90, 180, 225, 270): _leaf(m, (0, 0, 0), yaw, (7, 6, 5), (22.5, 45, 90), 3, Mat('leaf', pb._cloth, .5), yaw)
    return m.done(1.)


def gal_shot():
    """Rack of twelve iron shot with moss between them and a small white flower on one. 1 block long at scale .8."""
    m = M('gal_shot'); I = Mat('iron', pb._smooth, .4, .3); m.box((-10, 0, -2.6), (10, 2, 2.6), OLDWOOD, grain='x')
    for q in range(6):
        x = -8 + 3.2 * q
        for r, y0, y1 in ((1.5, 1.6, 4.2), (1.1, 1.2, 4.7)): m.cyl((x, 0), r, y0, y1, I if q != 2 else RUSTY)
        if q in (1, 2, 4): m.cyl((x + 1.6, 0), 1.4, 4.2, 6.8, I)
    m.box((-7, 2, 1), (-3, 3.4, 3), MOSS); f = _bloom_orchid('cream', 'orchid', 11); m.sheet((5.2, 5, 1.8), (8.4, 8.2, 1.8), f); return m.done(.8)


def gal_boots():
    """A sailor's pair of boots, a flower growing out of each. .5 blocks wide at scale .7."""
    m = M('gal_boots'); L = Mat('leather', pb._leather, .8, -.4); st = Mat('leaf', pb._smooth, .3)
    for s, a in ((-1, 0), (1, 22.5)):
        i = m.n(); m.box((s * 2.6 - 1.7, 0, -2), (s * 2.6 + 1.7, 7, 1.6), L).box((s * 2.6 - 1.7, 0, 1.4), (s * 2.6 + 1.7, 2.6, 5), L).box((s * 2.6 - 2, 6.2, -2.3), (s * 2.6 + 2, 7.4, 1.9), Mat('leather', pb._leather, .8, .8)).box((s * 2.6 - .15, 6, -.3), (s * 2.6 + .15, 12, 0), st)
        f = _bloom_orchid('orchid' if s > 0 else 'cream', 'crimson', 13); m.sheet((s * 2.6 - 2.4, 9.8, .2), (s * 2.6 + 2.4, 14.6, .2), f, light=2); m.turn(i, 'y', a, (s * 2.6, 0, 0)) if a else None
    return m.done(.7)


NAMES = [n for n, f in list(globals().items()) if n.startswith('gal_') and callable(f)]


def build(names=NAMES):
    for n in names: globals()[n]()


def put(c, x, y, z, name, yaw=0, scale=None, pitch=0, extra='{}'):
    b = pb.BUILT[name]; s = scale or b.scale; h = s if np.isscalar(s) else s[1]; c.prop(x, y + b.rise * h, z, name, s, yaw, pitch, extra)
