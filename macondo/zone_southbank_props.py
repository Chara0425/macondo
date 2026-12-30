"""Item models that only the south bank uses (names start with sb_): the golden boy, two hundred bitterns, the women-fish,
strings of coloured bulbs, camellias, machines of the ice factory ...   build() writes them into the pack (3 s).

    put(c, x, y, z, 'sb_winch', yaw=90)         # stands on height y, real size; yaw 0 = front to the south
"""
import json
import math
import os

import numpy as np
from PIL import Image

from . import es, props_b as B, rp
from .props_b import M, Mat, canvas, flat, latin, line, noise, rgba, sprite, tone, disc

SIZE = {}                                                           # name -> (scale, rise at scale 1)


def put(c, x, y, z, name, yaw=0, scale=None, pitch=0, extra='{}'):
    s, r = SIZE[name]; s = scale or s; c.prop(x, y + r * s, z, name, s, yaw, pitch, extra)


def _done(m, scale, rest=False):
    m.done(scale, rest); b = B.BUILT[m.name]; SIZE[m.name] = (scale, b.rise)


def _recolour(src, name, ramp, keep=None, scale=None):
    """A copy of one of the library's models with its main ramp exchanged. keep: function(rgb array) -> mask of pixels that stay."""
    j = json.load(open(os.path.join(rp.NS, 'models', 'item', src + '.json'), encoding='utf-8'))
    t = j['textures']['t'].split(':')[1]; im = np.array(Image.open(os.path.join(rp.NS, 'textures', t + '.png')).convert('RGBA'))
    lum = im[..., :3].astype(float) @ (.3, .59, .11); lo, hi = np.percentile(lum[im[..., 3] > 0], [3, 97])
    new = tone(ramp, np.clip((lum - lo) / (hi - lo), 0, 1) * 6); new[..., 3] = im[..., 3]
    if keep is not None: k = keep(im[..., :3].astype(int)); new[k] = im[k]
    rp.texture('item/pb_' + name, new); j['textures'] = {k: ('macondo:item/pb_' + name if k in ('t', 'particle') else v) for k, v in j['textures'].items()}
    rp._w(os.path.join(rp.NS, 'models', 'item', name + '.json'), j); rp._w(os.path.join(rp.NS, 'items', name + '.json'), {'model': {'type': 'minecraft:model', 'model': f'macondo:item/{name}'}})
    s, r, _ = B.INFO[src]; SIZE[name] = (scale or s, r)


# ------------------------------------------------------------------ the garden
def golden_boy():
    """The gilded boy over the gate: tunic, laurel, a lantern held up to the road."""
    m = M('sb_golden_boy'); G, P = B.GOLD, B.GOLDP; S = Mat('gold', B._smooth, .8, .6); C = Mat('gold', B._cloth, .8, .2)
    m.cyl((0, 0), 9, 0, 3, P, n=16).cyl((0, 0), 7, 3, 5, P, n=16)
    for s in (-1, 1): m.box((s * 2.4 - 1.5, 5, -1.5), (s * 2.4 + 1.5, 13, 1.5), S, grain='y').box((s * 2.4 - 1.6, 5, -1.6), (s * 2.4 + 1.6, 6.6, 3.2), P)
    m.box((-4.8, 11, -3), (4.8, 15, 3), C, grain='y').box((-4.2, 14, -2.6), (4.2, 23, 2.6), C, grain='y').box((-4.5, 16.4, -2.9), (4.5, 17.8, 2.9), G, grain='x')
    m.box((-3.2, 23.4, -3.2), (3.2, 30, 3.2), S, grain='y').box((-3.7, 27.4, -3.7), (3.7, 30.8, 3.3), Mat('gold', B._fur, .6, -.4), grain='y')
    for a in range(0, 360, 45): i = m.n(); m.box((-1, 28.2, 3.4), (1, 29.6, 4.2), G); m.turn(i, 'y', a, (0, 0, 0))
    for x in (-1.4, 1.4): m.box((x - .5, 26.4, 3.2), (x + .5, 27.4, 3.35), flat('5c2c0d'))
    m.box((-.9, 24.8, 3.2), (.9, 25.2, 3.35), flat('8e4d10'))
    m.box((4.2, 14.4, -1.3), (6.6, 22.6, 1.3), S, ('z', 22.5, (5, 22, 0)), grain='y')
    e = m.rod((-5, 21, 0), 'z', 22.5, 9, 2.4, S); m.box((e[0] - .3, e[1] - .4, -.3), (e[0] + .3, e[1] + 1.4, .3), G)
    x, y = e[0], e[1] + 1; m.box((x - 1.8, y, -1.8), (x + 1.8, y + .8, 1.8), G).box((x - 1.4, y + .8, -1.4), (x + 1.4, y + 4.2, 1.4), flat('ffe9a0'), light=15).box((x - 1.9, y + 4.2, -1.9), (x + 1.9, y + 5, 1.9), G).box((x - .9, y + 5, -.9), (x + .9, y + 6, .9), G)
    _done(m, .92)


def _bittern(m, x, z, yaw, pose, k):
    """Stone-curlew: streaked sand and brown, long yellow legs, large yellow eye, heavy bill. pose: up, look, peck, sit, call."""
    i = m.n(); R = np.concatenate([B.RAMP['wicker'], B.RAMP['hair']])
    fn = lambda c: 3.4 + 1.1 * noise(c.X / 2, c.Y / 2, c.Z / 2 + k) - 0 + np.where(noise(c.across * 2.4, c.along / 3, k + 7) > .42, 7.2 + noise(c.X, c.Y, c.Z) - 3.4, 0)
    F = Mat(R, fn, .3); W = Mat('linen', B._feather, .3, .3); L = Mat('yellow', B._smooth, .3, -.8); K = flat('21161a')
    h = 0 if pose == 'sit' else 5
    if h:
        for s in (-1, 1): m.box((s * 1 - .3, 0, -.3), (s * 1 + .3, h + .6, .3), L, grain='y').box((s * 1 - .5, 0, -.2), (s * 1 + .5, .3, 1.4), L)
    m.box((-1.9, h, -3.4), (1.9, h + 3.6, 2.6), F, grain='z').box((-1.5, h - .2, -1.6), (1.5, h + .8, 2.8), W, grain='z').box((-1.2, h + 1, -5.2), (1.2, h + 2.4, -3), F, grain='z')
    if pose == 'peck': a, l = 112.5, 3.4
    else: a, l = {'up': (0, 4), 'look': (22.5, 3.2), 'sit': (0, 1.8), 'call': (0, 4.4)}[pose]
    e = m.rod((0, h + 2.6, 2), 'x', a, l, 1.9, F); y, z_ = e[1], e[2]; j = m.n()
    m.box((-1.3, y - .8, z_ - 1.3), (1.3, y + 1.6, z_ + 1.7), F, grain='z').box((-1.35, y - .5, z_ - .4), (1.35, y + .1, z_ + 1.5), W)
    for s in (-1.36, 1.36): m.box((s - .06, y + .2, z_ - .1), (s + .06, y + 1.2, z_ + .9), flat('fcdb45'), paint={f: sprite(['yyy', 'yky', 'yyy'], dict(y='fcdb45', k='14101c')) for f in ('east', 'west')})
    m.box((-.35, y - .1, z_ + 1.6), (.35, y + .6, z_ + 4), Mat('orange', B._smooth, .4, -.6), grain='z', paint={'south': K})
    if pose == 'call': m.turn(j, 'x', -45, (0, y, z_))
    if pose == 'peck': m.turn(j, 'x', 45, (0, y, z_))
    m.turn(i, 'y', yaw); m.shift(i, x, 0, z)


def bitterns():
    """Eight birds to a model: twenty-five models make the two hundred."""
    P = {'a': [(-16, -9, 0, 'up'), (-3, -12, 90, 'peck'), (13, -8, 180, 'call'), (-11, 6, 90, 'look'), (3, 3, 0, 'up'), (16, 9, 270, 'peck'), (-19, 1, 270, 'sit'), (4, 13, 180, 'look')],
         'b': [(-15, -4, 90, 'call'), (-4, -10, 180, 'up'), (10, -11, 0, 'sit'), (-6, 5, 0, 'peck'), (7, 1, 270, 'look'), (15, 10, 180, 'up'), (-15, 10, 0, 'look'), (19, -3, 90, 'up')],
         'c': [(-17, 2, 180, 'sit'), (-7, -8, 0, 'look'), (4, -5, 0, 'call'), (16, -10, 90, 'up'), (-3, 9, 270, 'sit'), (10, 7, 90, 'peck'), (-15, -11, 90, 'up'), (19, 3, 0, 'call')]}
    for q, l in P.items():
        m = M('sb_bitterns_' + q, d=1)
        for n, (x, z, a, p) in enumerate(l): _bittern(m, x, z, a, p, n * 5)
        m.box((-22, 0, -.05), (-21.9, .02, .05), flat('a78345')).box((21.9, 0, -.05), (22, .02, .05), flat('a78345')); _done(m, 1.0)


_BULB = 'c93c33 fcdb45 74a9d5 7dad62 f09b34 da8596 fffdf4'.split()


def bulbs():
    """A wire with coloured bulbs, 47 pixels long, hanging in a curve. sb_bulbs: 9 bulbs for spans up to 6 blocks; sb_bulbs_long: 21 small ones for spans across the dance floor."""
    for name, n, r, sag in (('sb_bulbs', 9, .8, 5), ('sb_bulbs_long', 21, .42, 6.5)):
        m = M(name, d=2); L = 23.5; W = flat('4b3627'); f = lambda x: sag * (x / L) ** 2; t = .1 if n > 9 else .2; q = 47 if n > 9 else 24
        for i in range(q):
            x0, x1 = -L + 2 * L * i / q, -L + 2 * L * (i + 1) / q; y = (f(x0) + f(x1)) / 2; h = abs(f(x0) - f(x1)) / 2 + t / 2; m.box((x0, y - h, -t / 2), (x1, y + h, t / 2), W)
        for i in range(n):
            x = -L + 2 * L * (i + .5) / n; y = f(x); m.box((x - r * .5, y - r * 1.1, -r * .5), (x + r * .5, y, r * .5), flat('35200f')); k = _BULB[i % 7]
            m.box((x - r, y - r * 3.2, -r), (x + r, y - r * 1.1, r), flat(k), light=15).box((x - r * .6, y - r * 3.8, -r * .6), (x + r * .6, y - r * 3.2, r * .6), flat(k), light=15)
        _done(m, 2.0)
    m = M('sb_bulbs_dead', d=2); L = 23.5
    for i in range(12):
        x0, x1 = -L + 2 * L * i / 12, -L + 2 * L * (i + 1) / 12; y = -8 * (i / 11) ** 1.3; m.box((x0, y - .5, -.12), (x1, y + .3, .12), flat('34241f'))
        if i % 3 != 1: x = x0 + 1.5; m.box((x - .4, y - 1, -.4), (x + .4, y, .4), flat('35200f')).box((x - .7, y - 2.6, -.7), (x + .7, y - 1, .7), flat(('7d757d', '73757d', '5d4b44', '6b7550')[i % 4]))
    _done(m, 2.0)


def farolillos():
    """Japanese paper lanterns on a cord, five of them, lit."""
    m = M('sb_farolillos'); L = 23.5; f = lambda x: 5 * (x / L) ** 2
    for i in range(12):
        x0, x1 = -L + 2 * L * i / 12, -L + 2 * L * (i + 1) / 12; y = (f(x0) + f(x1)) / 2; h = abs(f(x0) - f(x1)) / 2 + .15; m.box((x0, y - h, -.15), (x1, y + h, .15), flat('4b3627'))
    for i, (ramp, sh) in enumerate((('red', 0), ('yellow', 1), ('white', 0), ('orange', 1), ('sky', 0))):
        x = -18.8 + 9.4 * i; y = f(x) - 1.2; P = Mat(ramp, lambda c: 4.3 + .9 * np.cos(c.Y * 2.6) - .25 * (c.iu % 3 == 0), 0); K = flat('21161a')
        m.box((x - .1, y, -.1), (x + .1, y + 1.4, .1), K)
        if sh: m.cyl((x, 0), 2.6, y - 6.4, y - .8, P, n=8, light=13)
        else: m.cyl((x, 0), 3, y - 4.6, y - 1.8, P, n=8, light=13).cyl((x, 0), 2.2, y - 5.6, y - .8, P, n=8, light=13)
        b = 6.4 if sh else 5.6; m.box((x - 1.2, y - .9, -1.2), (x + 1.2, y - .2, 1.2), K).box((x - 1.2, y - b - .6, -1.2), (x + 1.2, y - b + .1, 1.2), K).box((x - .15, y - b - 3, -.15), (x + .15, y - b - .6, .15), Mat(ramp, B._cloth, 0))
    _done(m, 1.8)


def _bloom(m, x, y, z, r, ramp, k=1.):
    i = m.n(); P = Mat(ramp, lambda c: 4.4 + .8 * noise(c.X / 2, c.Z / 2, c.k) - 1.1 * (np.hypot(c.X, c.Z) < r * .35), .7)
    for q, (a, h, s) in enumerate(((0, 0, 1), (45, .5, .92), (22.5, 1.1, .7), (0, 1.7, .46))):
        w = r * s; h *= k; m.box((-w, h, -w * .8), (w, h + .55 * k, w * .8), P, ('y', a, (0, 0, 0))).box((-w * .8, h + .06, -w), (w * .8, h + .6 * k, w), P, ('y', a, (0, 0, 0)))
    m.box((-r * .2, 2 * k, -r * .2), (r * .2, 2.9 * k, r * .2), Mat('yellow', B._smooth, .6, .6))
    m.shift(i, x, y, z)


def camellias():
    """Three giant blooms with their polished leaves, lying on top of a bush (faces up) or against its side (sb_camellia_side_*, faces south)."""
    for name, ramp in (('p', 'pink'), ('r', 'red'), ('w', 'white')):
        for side, k in ((0, 1), (1, 1), (0, 1.45), (1, 1.45)):                      # big_: the same drawn larger, for small scales
            m = M(f"sb_camellia_{'big_' if k > 1 else ''}{'side_' if side else ''}{name}", d=1); G = Mat('green', B._paint, .9, .2)
            for x, z, a in ((-9, 4, 0), (8, 7, 45), (2, -10, 0), (12, -6, 45), (-13, -7, 0), (-2, 12, 45)): x, z = x * k, z * k; m.box((x - 3.4 * k, 0, z - 1.8 * k), (x + 3.4 * k, .5 * k, z + 1.8 * k), G, ('y', a, (x, 0, z)), grain='x')
            for x, z, r in ((-6, -3, 6.4), (8, 3, 5.4), (-1, 9, 4.6)): _bloom(m, x * k, .6 * k, z * k, r * k, ramp, k)
            if side: m.turn(0, 'x', 90)
            _done(m, .85 / k)


def sirena():
    """Woman-fish of the great swamp, seen from the reeds: wet hair down over the back and shoulders, grey cetacean body, broad tail. a = sitting up in the water, b = diving, tail out."""
    S, K = Mat('skin', B._smooth, .4, .3), Mat('sage', B._smooth, .5, .6); H = Mat('black', B._fur, .4, .9); BL = Mat('sage', B._smooth, .5, 1.6)
    m = M('sb_sirena_a'); m.box((-3.6, 0, -2.4), (3.6, 9, 2.2), S, grain='y').box((-4.4, 6.4, -2.2), (4.4, 9.6, 1.8), S, grain='x').box((-4.2, -3, -3.2), (4.2, 3.4, 3), K, grain='y').box((-3.7, 3, -2.6), (3.7, 9.6, 2.5), H, grain='y')
    m.box((-1.4, 9.4, -1.4), (1.4, 11, 1), S).box((-2.8, 10.8, -2.8), (2.8, 16.6, 2.8), S, grain='y')
    m.box((-3.2, 12, -3.3), (3.2, 17.4, 2.2), H, grain='y').box((-3.4, 15.4, -3.3), (3.4, 17.6, 3.1), H, grain='z').box((-4, 1, -3.6), (4, 14, -2.2), H, grain='y')
    for s in (-1, 1): m.box((s * 3.4 - .9, 3, -2.4), (s * 3.4 + .9, 15, 2.6), H, grain='y').box((s * 1.5 - .6, 13, 2.8), (s * 1.5 + .6, 13.9, 2.9), flat('173c2a'))
    m.box((-.9, 11.8, 2.8), (.9, 12.2, 2.9), flat('93405a'))
    m.box((4.2, 3.4, -1.3), (6.2, 9.4, 1.1), S, ('z', 22.5, (4.8, 9, 0)), grain='y'); e = m.rod((-5, 8.6, 0), 'z', 157.5, 7, 2, S)
    i = m.n(); m.box((-3.8, -3.2, -9), (3.8, 1.4, -2), K, grain='z').box((-3, -2.8, -17), (3, .4, -8.6), K, grain='z').box((-2, -2, -21), (2, -.2, -16.6), K, grain='z').box((-7, -1.4, -23.4), (7, -.5, -20), K, grain='x')
    for x, z, t in ((-2, -5, 'cc'), (1.4, -8, 'c'), (3.2, -13, 'c')): m.box((x - .5, 1.3 if z > -9 else .3, z - .5), (x + .5, 1.6 if z > -9 else .6, z + .5), Mat('leaf', B._smooth, .3))
    _done(m, 1.0)
    m = M('sb_sirena_b'); i = m.n(); m.box((-3.4, -4, -4), (3.4, 2, 6), K, grain='z').box((-2.8, -3, -11), (2.8, 5, -3), K, ('x', 22.5, (0, 1, -4)), grain='z'); e = m.rod((0, 2, -9), 'x', -22.5, 10, (4, 3), K); e = m.rod((0, e[1] - .6, e[2]), 'x', 0, 5, (2.8, 2), K)
    m.box((-8, e[1] - .6, e[2] - 1.4), (8, e[1] + .8, e[2] + 2.8), K, grain='x').box((-5, e[1] + .4, e[2] + 1), (5, e[1] + 2, e[2] + 4.4), K, grain='x').box((-3.6, -2.4, 5), (3.6, 2.4, 12), BL, grain='z').box((-3.8, -1, 6), (3.8, 2.8, 16), H, grain='z'); _done(m, 1.0)


def parrot():
    """Sitting parrot, 35 cm, for chair backs, bed rails, lamps and tables. Copies in four colours."""
    for name, ra, wi, hd in (('g', 'leaf', 'green', 'yellow'), ('r', 'red', 'blue', 'red'), ('b', 'blue', 'yellow', 'sky'), ('y', 'yellow', 'orange', 'white')):
        m = M('sb_parrot_' + name); F, W, H = Mat(ra, B._feather, .4, .6), Mat(wi, B._feather, .4, .3), Mat(hd, B._fur, .4, .8)
        for s in (-1, 1): m.box((s * 1.2 - .5, 0, .2), (s * 1.2 + .5, 1.6, 1.2), Mat('grey', B._smooth, .4))
        m.box((-2.4, 1.2, -2), (2.4, 7.6, 2.2), F, ('x', -22.5, (0, 3, 0)), grain='y').box((-1.4, -4, -5), (1.4, 3.4, -3.6), W, ('x', -22.5, (0, 3, -3)), grain='y')
        for s in (-1, 1): m.box((s * 2.5 - .4, 1.4, -2.6), (s * 2.5 + .4, 7, 1.4), W, ('x', -22.5, (0, 3, 0)), grain='y')
        m.box((-2, 7, -1), (2, 11, 3), H, grain='y').box((-.8, 8, 2.8), (.8, 10, 4.6), Mat('grey' if name != 'g' else 'black', B._smooth, .5, .4)).box((-.6, 7.2, 3.4), (.6, 8.2, 4.4), Mat('black', B._smooth, .4, .4))
        for s in (-2.04, 2.04): m.box((s - .05, 8.8, .8), (s + .05, 10.2, 2.2), flat('ffffff'), paint={f: sprite(['www', 'wkw', 'www'], dict(w='f5f0e6', k='14101c')) for f in ('east', 'west')})
        _done(m, .62)


def jewels():
    """What the women threw into the grave: earrings, brooches, rings, a comb, a string of pearls."""
    m = M('sb_jewels'); r = np.random.default_rng(3)
    for i in range(9):
        x, z = r.uniform(-11, 11, 2); m.ring((x, .25 + .1 * i, z), 1.3 + .5 * r.random(), .45, .5, B.GOLD, n=8)
        if i % 2: m.box((x - .5, .4, z + 1), (x + .5, 1.3, z + 2), flat(('c93c33', '4884be', '53904f', 'eeabb2')[i % 4]), light=3)
    for i in range(14): a = i * .42; m.box((-4 + 5 * math.cos(a), 0, 3 + 3.4 * math.sin(a)), (-3.2 + 5 * math.cos(a), .8, 3.8 + 3.4 * math.sin(a)), flat('f4f0e8'))
    m.box((4, 0, -8), (10, .6, -5), B.GOLDP, ('y', 22.5, (7, 0, -6))).box((-9, 0, -7), (-5, .7, -4.6), Mat('mahogany', B._smooth, .7)); _done(m, .5)


# ------------------------------------------------------------------ the ice factory
def machines():
    """sb_flywheel: spoked wheel in the x-y plane, 3 blocks at scale 1; sb_engine: horizontal steam engine with ammonia compressor, 2.9 long at scale 1; sb_ice_can: galvanised mould; sb_gauges: brass dials on a board; sb_crane_hook."""
    m = M('sb_flywheel', d=1); w = B._spokes(48, 6, .2, .8, 'green', 3); m.cyl((0, 23.5), 22.5, -2, 2, Mat('green', B._paint, .7), n=16, axis='z', cap=False, skip='')
    for z in (-2.05, 2.05): m.sheet((-23, .5, z), (23, 46.5, z), w)
    m.cyl((0, 23.5), 4.4, -4, 4, B.IRON, axis='z').cyl((0, 23.5), 2, -7, 7, B.STEEL, axis='z'); _done(m, 1.5)
    m = M('sb_engine'); G, R = Mat('green', B._paint, .8), Mat('red', B._paint, .8, -.3)
    m.box((-22, 0, -7), (22, 3, 7), B.IRONP, grain='x').box((-21, 3, -5), (21, 5, 5), G, grain='x')
    m.cyl((10.5, 0), 5.6, 6, 20, G, n=16, axis='x').cyl((10.5, 0), 6.3, 6, 7.6, B.BRASS, n=16, axis='x').cyl((10.5, 0), 6.3, 18.6, 20.4, B.BRASS, n=16, axis='x').box((8, 15.4, -2.4), (18, 19, 2.4), G, grain='x')
    m.cyl((10.5, 0), .9, -8, 6, B.STEEL, axis='x').box((-9, 5, -4), (3, 6.6, 4), B.STEEL, grain='x').box((-6, 6.6, -2.6), (-2, 13.6, 2.6), R).box((-20, 9.4, -.9), (-5, 11.6, .9), B.STEEL, grain='x')
    m.cyl((-18, 10.5), 5.4, -2.2, -.8, B.IRON, axis='z'); m.box((-20.5, 4, -6), (-15.5, 9, -3), G).box((-20.5, 4, 3), (-15.5, 9, 6), G)
    e = m.rod((13, 19, 0), 'z', 0, 5, 1, B.BRASS); m.box((e[0] - 4, e[1] - .4, -.4), (e[0] + 4, e[1] + .4, .4), B.BRASS)
    for x in (e[0] - 4, e[0] + 4): m.cyl((x, 0), 1.3, e[1] - 3.4, e[1] - .8, B.BRASS)
    for x, z in ((4, 6), (12, 6.6)): m.cyl((x, 13), 1.6, z, z + .8, B.BRASS, axis='z', paint={'south': disc(disc(canvas(8, 8), 4, 4, 4, 4, 'ecc765'), 4, 4, 3, 3, 'fffdf4')}).rod((x, 5, z), 'x', 0, 8, .7, B.COPPER)
    _done(m, 1.35)
    m = M('sb_ice_can'); Z = Mat('steel', B._plate, .9, -.2); m.box((-3.6, 0, -2.2), (3.6, 15, 2.2), Z, grain='y', paint={'up': tone('sky', 4.6 + noise(np.arange(14)[None] / 4, np.arange(9)[:, None] / 4))}).box((-4, 14.4, -2.6), (4, 15.6, -2), B.IRON).box((-4, 14.4, 2), (4, 15.6, 2.6), B.IRON).box((-4, 14.4, -2.6), (-3.4, 15.6, 2.6), B.IRON).box((3.4, 14.4, -2.6), (4, 15.6, 2.6), B.IRON)
    m.box((-4, 5, -2.5), (4, 6, 2.5), B.IRON); _done(m, 1.15)
    m = M('sb_ice_stick'); I = Mat(np.array([[*c, 210] for c in B.RAMP['sky'][:, :3]], np.uint8), lambda c: 4.6 + 1.3 * noise(c.across / 1.2, c.along / 9, c.k), .9); m.box((-3.2, 0, -2), (3.2, 15, 2), I, grain='y', light=6).box((-.5, 1, -.4), (.4, 14, .4), Mat('white', B._fur, 0, .6), light=8); _done(m, 1.15)
    m = M('sb_gauges'); m.box((-11, 0, -1), (11, 15, 0), B.WALNUT, grain='x').box((-12, 14.6, -1.2), (12, 16, .4), B.WALNUT)
    for x, y, r, a in ((-5.6, 8.6, 4.4, 200), (5.6, 8.6, 4.4, 320), (0, 3.2, 2.2, 90)):
        i = canvas(20, 20); disc(i, 10, 10, 9.6, 9.6, 'b0792a'); disc(i, 10, 10, 8, 8, 'fffdf4')
        for t in range(0, 300, 30): u = math.radians(t + 120); line(i, 10 + 6.6 * math.cos(u), 10 + 6.6 * math.sin(u), 10 + 7.6 * math.cos(u), 10 + 7.6 * math.sin(u), '21161a')
        u = math.radians(a); line(i, 10, 10, 10 + 6 * math.cos(u), 10 + 6 * math.sin(u), 'c93c33'); m.cyl((x, y), r, 0, 1, B.BRASS, axis='z', cap=False).sheet((x - r, y - r, 1.02), (x + r, y + r, 1.02), i, faces='south')
    for x in (-8, -3, 3, 8): m.box((x - .5, -5, -.6), (x + .5, 0, .1), B.COPPER, grain='y')
    _done(m, .8)


def ices():
    """sb_ices: a zinc tray of the first fruit ices of the world, six glasses. sb_ice_tub: hand-cranked freezer, the drum in its bucket of salt and ice."""
    m = M('sb_ices'); m.box((-11, 0, -7), (11, .8, 7), B.STEEL).box((-11.6, .4, -7.6), (11.6, 1.4, -6.8), B.STEEL).box((-11.6, .4, 6.8), (11.6, 1.4, 7.6), B.STEEL).box((-11.6, .4, -7.6), (-10.8, 1.4, 7.6), B.STEEL).box((10.8, .4, -7.6), (11.6, 1.4, 7.6), B.STEEL)
    GL = Mat(np.array([[*c, 110] for c in B.RAMP['sky'][:, :3]], np.uint8), B._glaze, .9)
    for i, r in enumerate(('pink', 'yellow', 'orange', 'white', 'leaf', 'crimson')):
        x, z = -7.4 + 7.4 * (i % 3), -3.4 + 6.6 * (i // 3); I = Mat(r, B._plaster, .5, .3)
        m.cyl((x, z), 1.6, .8, 1.3, GL).cyl((x, z), .5, 1.3, 3, GL).cyl((x, z), 2, 3, 5.6, GL); m.cyl((x, z), 1.7, 3.4, 6.2, I).cyl((x, z), 1.1, 6.2, 7.6, I)
        m.box((x + .6, 5, z - .2), (x + 1, 9.6, z + .2), B.SILVER, ('z', -22.5, (x + .8, 5, z)), grain='y')
    _done(m, .5)
    m = M('sb_ice_tub'); W = Mat('oak', B._wood, .8); m.cyl((0, 0), 7.4, 0, 13, W, n=16)
    for y in (2, 10): m.ring((0, y, 0), 7.8, .6, 1.2, B.IRON, n=16)
    m.cyl((0, 0), 6.6, 12.6, 13.4, Mat('white', B._plaster, 0, .4)).cyl((0, 0), 3.8, 12, 17, B.STEEL).cyl((0, 0), 4.2, 16.4, 17.6, B.STEEL).box((-8, 17.4, -1.2), (8, 19, 1.2), B.IRON, grain='x').box((-1.6, 18.6, -1.6), (1.6, 21, 1.6), B.IRON)
    m.box((1, 19.4, -.5), (10, 20.4, .5), B.IRON, grain='x').box((9.4, 19, -.6), (10.6, 24, .6), W, grain='y'); _done(m, .72)


# ------------------------------------------------------------------ river works
def works():
    """sb_winch: hand winch with a rope drum. sb_barrow: wheelbarrow of broken white stone. sb_net: fishing net hung to dry, 3 x 2 blocks, thin. sb_sock: wind sock blown to the east. sb_drawing: drawing board with the flying-field plan. sb_mailbags."""
    m = M('sb_winch'); W = Mat('oak', B._wood, .9)
    for s in (-1, 1): m.box((s * 9 - 1, 0, -8), (s * 9 + 1, 2, 8), W, grain='z').rod((s * 9, 1, -7), 'x', 22.5, 17, 1.8, W); m.rod((s * 9, 1, 7), 'x', -22.5, 17, 1.8, W)
    R = Mat('straw', lambda c: 3.4 + 1.4 * np.cos(c.along * 4.2) + .3 * noise(c.X, c.Y, c.Z), 0); m.cyl((13, 0), 4.6, -7, 7, R, n=16, axis='x').cyl((13, 0), 5.8, -8, -7, W, n=16, axis='x').cyl((13, 0), 5.8, 7, 8, W, n=16, axis='x').cyl((13, 0), 1, -13, 13, B.IRON, axis='x')
    for s in (-1, 1): m.box((s * 12 - .6, 13, -.6), (s * 12 + .6, 20, .6), B.IRON, grain='y').box((s * 12.4, 18.8, -.6), (s * 15.4, 20.2, .6), W, grain='x')
    m.cyl((13, 0), 5, 8.4, 9.4, B.IRON, n=16, axis='x'); _done(m, 1.0)
    m = M('sb_barrow'); m.box((-5, 6, -8), (5, 7, 8), W, grain='z').box((-6, 7, -8), (-5, 11, 8), W, grain='z').box((5, 7, -8), (6, 11, 8), W, grain='z').box((-5, 7, 7), (5, 12, 8), W, grain='x')
    for s in (-1, 1): m.box((s * 5 - .7, 5, -19), (s * 5 + .7, 6.4, 13), W, grain='z').box((s * 5 - .7, 0, -7), (s * 5 + .7, 5.6, -5.6), W, grain='y')
    m.cyl((4, 12), 4, -1, 1, W, n=8, axis='x').cyl((4, 12), 4.3, -.6, .6, B.IRON, n=8, axis='x', cap=False); S = Mat('white', B._plaster, .9, .3); r = np.random.default_rng(4)
    for i in range(9): x, z, y = r.uniform(-3.6, 3.6), r.uniform(-6, 5.6), 7.4 + r.random() * 4; q = 1.4 + r.random() * 1.6; m.box((x - q, y, z - q), (x + q, y + q * 1.3, z + q * .8), S, ('y', (0, 22.5, 45)[i % 3], (x, y, z)))
    _done(m, 1.0)
    n = canvas(96, 64); yy, xx = np.mgrid[0:64, 0:96]
    for a in (xx + yy, xx - yy): n[(a % 8) == 0] = rgba('a8977f')
    top = 3 + (3 * np.sin(np.arange(96) / 9)).astype(int); bot = 54 + (7 * np.sin(np.arange(96) / 14 + 1)).astype(int)
    n[(yy < top[None]) | (yy > bot[None]), 3] = 0; n[(yy == top[None]) | (yy == bot[None])] = rgba('5a3a22')
    m = M('sb_net'); m.sheet((-24, 0, 0), (24, 32, 0), n)
    for x in range(-22, 23, 7): m.box((x - .8, 28.6 - 1.4 * math.sin((x + 24) * 2 / 9), -.7), (x + .8, 30.4 - 1.4 * math.sin((x + 24) * 2 / 9), .7), Mat('red' if x % 2 else 'white', B._cloth, .4))
    _done(m, 1.0)
    m = M('sb_sock'); m.box((0, 14, -3.4), (.8, 21, 3.4), B.IRON)
    for i in range(6): r = 3.2 - .33 * i; m.box((.6 + 6 * i, 17.5 - .5 * i - r, -r), (6.8 + 6 * i, 17.5 - .5 * i + r, r), Mat('red' if i % 2 == 0 else 'white', B._cloth, .5), grain='x', faces='up down north south')
    _done(m, 1.2, True)
    i = canvas(64, 44, '22427d', 255); w_ = 'cfe4f5'
    for q in range(0, 64, 8): line(i, q, 0, q, 43, '2f5393')
    for q in range(0, 44, 8): line(i, 0, q, 63, q, '2f5393')
    line(i, 8, 14, 56, 14, w_, 2); line(i, 8, 20, 56, 20, w_, 2); line(i, 14, 14, 14, 20, w_); line(i, 24, 14, 24, 20, w_); line(i, 40, 14, 40, 20, w_); line(i, 50, 14, 50, 20, w_); line(i, 32, 8, 32, 38, w_, 3); line(i, 25, 36, 39, 36, w_, 2); line(i, 27, 8, 37, 8, w_)
    i = np.repeat(np.repeat(i, 2, 0), 2, 1); latin(i, 31, 62, 'LÍNEA', w_, 'game', 1, at='m', gap=1); latin(i, 99, 62, 'MACONDO', w_, 'game', 1, at='m', gap=1)
    m = M(es.picture('sb_drawing', '马孔多 航线')); T = m.n(); m.box((-13, 10, -.6), (13, 28, .6), Mat('pine', B._wood, .8), grain='x').sheet((-11.6, 11.4, .7), (11.6, 27, .7), i, faces='south').box((-13, 9.2, .4), (13, 10, 2.6), B.OAK, grain='x').box((-12, 21, .8), (12, 21.8, 1.2), B.MAHOGANY, grain='x').box((2, 10, 1), (7, 10.6, 2), flat('fcdb45')); m.turn(T, 'x', -22.5, (0, 12, 0))
    for s in (-1, 1): m.rod((s * 11, 0, 5), 'x', -22.5, 24, 1.3, B.OAK); m.rod((s * 11, 0, -10), 'x', 22.5, 20, 1.3, B.OAK)
    m.box((-11, 5, 2.4), (11, 6.2, 3.6), B.OAK, grain='x'); _done(m, 1.1)
    m = M('sb_mailbags'); L = Mat('linen', B._cloth, .5, -.9)
    for x, z, a, h in ((-6, 0, 0, 11), (5, -2, 22.5, 9), (0, 5, 45, 6)):
        q = m.n(); m.box((-4, 0, -3.4), (4, h, 3.4), L, grain='y').box((-3, h, -2.4), (3, h + 1.6, 2.4), L, grain='y').box((-3.2, h - .2, -2.6), (3.2, h + .5, 2.6), Mat('leather', B._leather, .5)); m.turn(q, 'y', a); m.shift(q, x, 0, z)
    m.box((-9, 3, 3.45), (-3, 7, 3.6), flat('fffdf4'), paint={'south': sprite(['wwwwwwww', 'wrwwwwrw', 'wwrwwrww', 'wwwrrwww', 'wwwwwwww'], dict(w='f5ebd2', r='a82429'))}); _done(m, .8)


def bits():
    """sb_mesh: chicken wire, 3 x 3 blocks, almost nothing. sb_ice_pick: the pick, lying. sb_ice_town: Jose Arcadio Buendia's city of mirrors as an ice model. sb_ice_flower: a yellow flower frozen in a block."""
    i = canvas(192, 192); W = 'b1bac2'
    for y in range(0, 192, 12):
        for x in range(-12, 204, 12):
            o = 6 * ((y // 12) % 2); line(i, x + o, y, x + o, y + 6, W); line(i, x + o, y + 6, x + o + 6, y + 12, W); line(i, x + o, y + 6, x + o - 6, y + 12, '7b828b')
    m = M('sb_mesh'); m.sheet((-24, 0, 0), (24, 48, 0), i); _done(m, 1.0, True)
    m = M('sb_ice_pick'); m.cyl((0, 1), 1, -8, 1, B.OAK, axis='z').cyl((0, 1), 1.2, .6, 1.8, B.BRASS, axis='z').box((-.35, .65, 1.8), (.35, 1.35, 11), B.STEEL, grain='z'); _done(m, .55)
    m = M('sb_ice_town', d=1); I = Mat(np.array([[*c, 226] for c in B.RAMP['sky'][:, :3]], np.uint8), lambda c: 4.8 + .9 * noise(c.X / 3, c.Y / 3, c.Z / 3), .9); r = np.random.default_rng(20); m.box((-23, 0, -15), (23, 1.4, 15), B.MAHOGANY).box((-22, 1.4, -14), (22, 1.8, 14), Mat('white', B._plaster, .4))
    for z in (-9.5, 0, 9.5):
        for x in (-17, -9, 0, 9, 17):
            if x == 0 and z == 0: continue
            w, h, d = r.uniform(2.4, 3.4), r.uniform(4, 7), r.uniform(2.2, 3.2); k = m.n(); m.box((-w, 1.8, -d), (w, 1.8 + h, d), I, light=5).box((-w - .5, 1.8 + h, -d - .4), (w + .5, 2.4 + h, d + .4), Mat('white', B._smooth, .6, .6), light=3).box((-w * .5, 2.4 + h, -d - .3), (w * .5, 3.8 + h, d + .3), I, light=5).box((-.7, 1.8, d), (.7, 4.2, d + .15), flat('4884be')); m.shift(k, x, 0, z)
    m.box((-2.6, 1.8, -2.6), (2.6, 9, 2.6), I, light=7).box((-1.7, 9, -1.7), (1.7, 14, 1.7), I, light=7).box((-.4, 14, -.4), (.4, 17, .4), B.SILVER); _done(m, .62)
    m = M('sb_ice_flower'); m.cyl((0, 0), .35, 1, 9, B.GREEN)
    for a in (0, 45): m.box((-3, 9, -.9), (3, 10, .9), Mat('yellow', B._smooth, .4, .4), ('y', a, (0, 0, 0))).box((-.9, 9.06, -3), (.9, 9.9, 3), Mat('yellow', B._smooth, .4, .4), ('y', a, (0, 0, 0)))
    m.box((-1, 9.8, -1), (1, 10.8, 1), flat('b85016')).box((-3, 4, -.3), (0, 5, .3), B.GREEN); m.box((-6, 0, -5), (6, 15, 5), Mat(np.array([[*c, 96] for c in B.RAMP['sky'][:, :3]], np.uint8), lambda c: 5 + 1.2 * noise(c.X / 2, c.Y / 5, c.Z / 2), .9), light=7); _done(m, .7)


def stars():
    """Nigromanta's roof: sb_stars_floor = spots of noon light on floor and bed (lies flat, 3 x 3), sb_stars_beams = the thin rays themselves (3 x 3 x 3), sb_stars_roof = the holes seen from below."""
    r = np.random.default_rng(145); P = [(r.uniform(-22, 22), r.uniform(-22, 22), r.choice([.35, .5, .5, .8])) for _ in range(46)]; Y = flat('fff3c4')
    m = M('sb_stars_roof'); m.box((-23.9, 0, -23.9), (-23.8, .05, -23.8), Y)
    for x, z, s in P: m.box((x - s, 0, z - s), (x + s, .12, z + s), Y, ('y', 45, (x, 0, z)) if s > .4 else None, light=15)
    m.box((23.8, 0, 23.8), (23.9, .05, 23.9), Y); _done(m, 1.0)
    m = M('sb_stars_floor'); G = np.array([rgba('fff0b8', 90)] * 7); G2 = Mat(G, lambda c: 3, 0); m.box((-23.9, 0, -23.9), (-23.8, .05, -23.8), Y)
    for x, z, s in P: m.box((x - s * 2.1, 0, z - s * 2.1), (x + s * 2.1, .06, z + s * 2.1), G2, faces='up', light=12).box((x - s, .05, z - s), (x + s, .14, z + s), Y, ('y', 45, (x, 0, z)) if s > .4 else None, light=15)
    m.box((23.8, 0, 23.8), (23.9, .05, 23.9), Y); _done(m, 1.0)
    m = M('sb_stars_beams', d=1); T = Mat(np.array([rgba('ffedb0', 18)] * 7), lambda c: 3, 0)
    for x, z, s in P[::3]: m.box((x - s * .45, 0, z - s * .45), (x + s * .45, 47, z + s * .45), T, faces='north south east west', light=15)
    _done(m, 1.0)


# ------------------------------------------------------------------ painted things
def _board(name, zh, lines, w, h, bg, rim, scale, frame=B.GOLDP, wood=B.MAHOGANY):
    """Signboard w x h pixels of the model (picture at 4 texels a pixel): lines = [(text, font, size, row the letters stand on, colour, gap)], zh: what it says in Chinese."""
    m = M(name, d=2); i = tone(bg, 3.2 + .8 * noise(np.arange(w * 4)[None] / 40, np.arange(h * 4)[:, None] / 3) + .4 * noise(np.arange(w * 4)[None] / 9, np.arange(h * 4)[:, None] / 7)); W, H = w * 4, h * 4
    for q in (2, 3): i[q, q:W - q] = i[H - 1 - q, q:W - q] = i[q:H - q, q] = i[q:H - q, W - 1 - q] = rgba(rim)
    for t, font, z, y, col, *gap in lines: latin(i, None, y, t, col, font, z, '100a08' if font != 'game' or bg != 'linen' else None, gap=sum(gap))
    es.picture(name, zh)
    a, b = w / 2, h
    m.box((-a, 0, -.7), (a, b, .4), wood, grain='x').sheet((-a, 0, .5), (a, b, .5), i, faces='south')
    for y in (-.8, b): m.box((-a - .8, y, -1), (a + .8, y + .8, .7), frame, grain='x')
    for x in (-a - .8, a): m.box((x, -.8, -1), (x + .8, b + .8, .7), frame, grain='y')
    _done(m, scale, True)


def boards():
    RC, G = 'ROCCB___.TTF', ('game', 1)
    _board('sb_sign_nino', '金童乐园\n动物与爱情', [('EL NIÑO DE ORO', 'PLAYBILL.TTF', 37, 36, 'ffe06a'), ('ANIMALES Y AMORES', *G, 51, 'f5ebd2', 1)], 46, 15, 'crimson', 'fdcf47', 1.9)
    _board('sb_sign_ice', '特里斯特制冰厂\n冰 · 从此不必等吉卜赛人', [('FÁBRICA DE HIELO', RC, 20, 24, 'f8fbff'), ('DE AURELIANO TRISTE', *G, 34, 'f8fbff', 1), ('No espere más a los gitanos', *G, 45, 'bfe0f6')], 47, 13, 'blue', 'e8f5f8', 2.6, frame=B.SILVERP)
    _board('sb_sign_port', '马孔多港\n离海还差最后几块石头', [('PUERTO DE MACONDO', 'BERNHC.TTF', 20, 26, 'fffdf4'), ('El mar, a unas piedras de aquí', *G, 41, 'fcdb45')], 44, 13, 'blue', 'fcdb45', 1.9)
    _board('sb_sign_air', '马孔多航空邮政\n飞机在路上', [('CORREO AÉREO', RC, 21, 25, 'fffdf4'), ('DE MACONDO', *G, 35, 'fffdf4', 2), ('El avión viene en camino', *G, 45, 'fcdb45')], 46, 13, 'red', 'fffdf4', 1.9, frame=B.SILVERP)
    _board('sb_sign_boats', '造船 修船\n先造后找水', [('ASTILLERO', 'ROCKB.TTF', 19, 20, 'fbeec4'), ('Primero el barco,', *G, 31, 'e8a273'), ('después el agua', *G, 41, 'e8a273')], 34, 12, 'walnut', 'dcbf79', 1.4, frame=B.OAK, wood=B.WALNUT)
    _board('sb_sign_ices', '水果冰\n先舔 后问', [('HELADOS', 'ROCKB.TTF', 20, 21, 'c93c33'), ('Primero la lengua,', *G, 32, '22427d'), ('después la pregunta', *G, 42, '22427d')], 30, 12, 'linen', 'c93c33', 1.0, frame=B.PAINTR)
    for old, night in ((0, 0), (1, 0), (0, 1), (1, 1)):                          # the smallest ocean in the world: one wall by day, one by night
        W, H = 192, 96; yy, xx = np.mgrid[0:H, 0:W]; n = lambda a, b, k: noise(xx / a, yy / b, k); f = .55 if old else 0.
        i = tone('sky', 4.4 - yy / 34 + .7 * n(30, 6, 1)); q = np.hypot(xx - 40, yy - 24); q = np.hypot(xx - 146, yy - 21) if night else q; i[q < 13] = rgba('ffe07a'); i[(q >= 13) & (q < 16)] = rgba('fcc95c')
        for cx, cy, r in ((96, 17, 9), (107, 14, 12), (120, 18, 9), (158, 24, 7), (168, 22, 9)): disc(i, cx, cy, r * 1.5, r * .62, 'fafcfb')
        for k in range(4): x, y = 60 + 13 * k, 30 + 5 * (k % 2); line(i, x, y, x + 4, y + 3, '2b303c'); line(i, x + 4, y + 3, x + 8, y, '2b303c')
        for r_, top, amp, le, ph, ra in ((0, 46, 3, 26, 0, 'sky'), (1, 54, 4, 34, 9, 'blue'), (2, 64, 5, 30, 20, 'sky'), (3, 75, 6, 38, 5, 'blue'), (4, 86, 5, 34, 16, 'blue')):
            u = ((xx + ph) % le) / le; cr = top - amp * (np.abs(u * 2 - 1) ** 1.6 * 2 - 1); m_ = yy > cr; i[m_] = tone(ra, 3.6 - (yy - cr) / 9 + .6 * n(9, 2.4, r_) - .5 * r_ * (ra == 'blue') * .4)[m_]; i[(yy > cr) & (yy < cr + 1.9)] = rgba('ffffff'); w_ = (yy > cr + 3) & (yy < cr + 4) & (u > .3) & (u < .7); i[w_] = rgba('c9e2ef')
        x = 128; [line(i, x - 11 + k, 44 + k, x + 13 - k, 44 + k, '78301f') for k in range(6)]; line(i, x, 24, x, 44, '301a12', 2)
        for k in range(15): line(i, x + 2, 26 + k, x + 2 + int(10 * math.sin(k / 14 * 3)), 26 + k, 'fffdf4'); line(i, x - 2 - int(7 * math.sin(k / 14 * 3)), 28 + k * .9, x - 2, 28 + k * .9, 'f0b0a0')
        line(i, 170, 52, 174, 34, '7d4e2c', 2); disc(i, 172, 54, 17, 5, 'eed89c')
        for a in range(0, 360, 45): u = math.radians(a); line(i, 174, 34, 174 + 11 * math.cos(u), 34 + 6 * math.sin(u) + 3, '367343', 2)
        if night:                                                               # the same water after dark: moon road, stars, a whale, the galleon with one lamp
            g = i[..., :3].astype(float) @ np.array([.3, .59, .11]); i[..., :3] = np.clip(np.stack([g * .16 + 8, g * .27 + 14, g * .48 + 34], -1), 0, 255); q = np.hypot(xx - 146, yy - 21); i[q < 12] = rgba('f6f0d2'); i[np.hypot(xx - 150, yy - 17) < 3] = rgba('d8cfa8'); i[np.hypot(xx - 141, yy - 26) < 2] = rgba('d8cfa8'); r = np.random.default_rng(12)
            for k in range(70): x, y = int(r.integers(2, 190)), int(r.integers(2, 40)); i[y, x] = rgba('fffbe6'); (k % 9 == 0) and (line(i, x - 1, y, x + 1, y, 'fffbe6'), line(i, x, y - 1, x, y + 1, 'fffbe6'))
            for y in range(47, 95, 3): w_ = int(3 + (y - 46) * .22 + r.integers(0, 4)); line(i, 146 - w_, y, 146 + w_ - int(r.integers(0, 4)), y, 'cfd6c0')
            for a in range(0, 181, 3): u = math.radians(a); line(i, 58 + 17 * math.cos(u), 66, 58 + 17 * math.cos(u), 66 - 9 * math.sin(u), '0c1626')
            line(i, 41, 64, 33, 56, '0c1626', 3); line(i, 33, 56, 28, 55, '0c1626', 2); line(i, 33, 56, 34, 50, '0c1626', 2); [line(i, 64, 55, 64 + d, 45 + abs(d) // 3, 'cfe0ea') for d in (-6, -3, 0, 3, 6)]; i[60, 70] = rgba('fffbe6')
            [line(i, 112 + k, 48 + k, 134 - k, 48 + k, '241410') for k in range(5)]; [line(i, x, 28, x, 48, '241410') for x in (117, 123, 129)]; i[45:48, 131:134] = rgba('ffd66a')
        if old: g = i[..., :3].astype(float); m_ = g.mean(-1, keepdims=True); g = g * .45 + m_ * .3 + 46; hole = (n(9, 7, 40) > .5) | (n(5, 14, 44) > .72); g[hole] = np.array([152, 121, 96]) + 14 * n(3, 3, 5)[hole][:, None]; i[..., :3] = np.clip(g, 0, 255)
        m = M(('sb_mural_oldnight' if old else 'sb_mural_night') if night else 'sb_mural_old' if old else 'sb_mural_sea'); m.box((-24, 0, -.3), (24, 24, 0), B.PLASTER, faces='up down west east').sheet((-24, 0, .02), (24, 24, .02), i, faces='south'); _done(m, 2.66, True)
    i = canvas(180, 120, 'eadabb', 255); r = np.random.default_rng(9); xx = np.arange(180); yc = 66 + 16 * np.sin(xx / 30) + 6 * np.sin(xx / 11)              # Jose Arcadio Segundo's river survey
    for x in range(180):
        for y in range(int(yc[x]) - 7, int(yc[x]) + 8): i[y, x] = rgba('9cc3cf' if abs(y - yc[x]) < 6 else '5a7f8c')
    for x in range(100, 180, 9): y = yc[x] + r.uniform(-4, 4); disc(i, x, y, 4, 3, 'fffdf4'); (x < 145) and (line(i, x - 5, y - 4, x + 5, y + 4, 'a82429', 2), line(i, x - 5, y + 4, x + 5, y - 4, 'a82429', 2))
    for x in range(0, 100, 6): line(i, x, yc[x], x + 3, yc[min(x + 3, 179)], 'a82429')
    latin(i, 7, 20, 'RÍO MACONDO', '301a12', 'ROCCB___.TTF', 18); latin(i, 7, 31, 'Carta de navegación', '301a12', 'game', 1); latin(i, 7, 113, 'MAR', '182a5a', 'ROCCB___.TTF', 16); latin(i, 176, 37, 'PUEBLO', '301a12', 'ROCCB___.TTF', 13, at='r'); latin(i, 8, 57, 'todo va bien', 'a82429', 'segoesc.ttf', 14); latin(i, 175, 112, 'faltan 800.000 piedras', '7f1624', 'game', 1, at='r')
    m = M(es.picture('sb_chart', '马孔多河 通航图\n海　一切顺利　镇　还剩八十万块石头')); m.sheet((-22, 0, 0), (22, 29, 0), i, faces='south').box((-23, 28.4, -.6), (23, 29.8, .5), B.WALNUT, grain='x').box((-23, -.8, -.6), (23, .6, .5), B.WALNUT, grain='x'); _done(m, .72)
    W = 256; i = canvas(W, W); C = 'f4f1ea'                                      # the aeroplane that is not there, in chalk
    def dash(x0, y0, x1, y1): n = int(math.hypot(x1 - x0, y1 - y0) / 9); [line(i, x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, x0 + (x1 - x0) * (k + .6) / n, y0 + (y1 - y0) * (k + .7) / n, C, 5) for k in range(n)]
    P = [(120, 40), (136, 40), (142, 70), (240, 76), (244, 104), (142, 108), (138, 190), (172, 198), (172, 214), (132, 212), (128, 226), (124, 212), (84, 214), (84, 198), (118, 190), (114, 108), (12, 104), (16, 76), (114, 70), (120, 40)]
    for a, b in zip(P, P[1:]): dash(*a, *b)
    dash(96, 34, 160, 34); latin(i, 65, 101, 'AVIÓN', C, 'segoescb.ttf', 22, at='m'); latin(i, 185, 100, 'VA AQUÍ', C, 'segoescb.ttf', 20, at='m'); latin(i, 250, 246, 'NO BORRAR', C, 'segoescb.ttf', 16, at='r')
    m = M(es.picture('sb_outline', '飞机 停这里\n（留）')); m.sheet((-23.9, 0, -23.9), (23.9, 0, 23.9), i, faces='up'); _done(m, 3.0, True)


# ------------------------------------------------------------------ second look: what the rooms still lacked
def orchestra():
    """sb_bass: double bass on its spike. sb_drums: big drum with the garden's name, snare, cymbal. sb_stand: music stand, the same waltz since 1920. sb_shell: tin footlight shell with a candle."""
    m = M('sb_bass'); W, P, K = Mat('mahogany', B._wood, 1., .3), Mat('orange', B._wood, .6, -.6), Mat('black', B._smooth, .5, .4)
    m.box((-.4, 0, -.4), (.4, 3, .4), B.STEEL).box((-5.6, 4, -2.2), (5.6, 10, 2), W, grain='y').box((-4.8, 2.6, -2), (4.8, 11.6, 1.9), W, grain='y').box((-3.4, 11, -2), (3.4, 14.4, 1.8), W, grain='y').box((-4.6, 14, -2.1), (4.6, 18, 1.9), W, grain='y').box((-3.4, 17, -1.9), (3.4, 19.4, 1.8), W, grain='y')
    m.box((-4.9, 4.6, 1.9), (4.9, 9.6, 2.3), P, grain='y').box((-2.8, 9, 1.9), (2.8, 15, 2.25), P, grain='y').box((-3.9, 14.4, 1.9), (3.9, 17.6, 2.3), P, grain='y')
    for s in (-1, 1): m.box((s * 2.9 - .3, 8.4, 2.2), (s * 2.9 + .3, 12, 2.36), flat('21161a')).box((s * 2.4 - .3, 11.8, 2.2), (s * 2.4 + .3, 12.4, 2.36), flat('21161a'))
    m.box((-1.7, 9.4, 2.2), (1.7, 11, 3), B.PINE).box((-.8, 3.4, 2.2), (.8, 6.4, 2.8), K).box((-.8, 13.6, 2.2), (.8, 28, 3), K, grain='y').box((-.7, 18.6, .8), (.7, 28.4, 2.2), W, grain='y').box((-.9, 28, 0), (.9, 31, 2.4), W, grain='y').box((-.8, 30.2, 1.8), (.8, 31.6, 3.4), W)
    for y in (28.8, 30): m.box((-2, y, .8), (2, y + .5, 1.3), B.BRASS)
    for x in (-.5, 0, .5): m.box((x - .06, 6, 3), (x + .06, 28.4, 3.12), flat('cfc7b4'))
    _done(m, 1.02)
    m = M('sb_drums'); R, S = Mat('crimson', B._paint, .7, .4), Mat('ivory', B._smooth, .6, .5); i = canvas(64, 64); disc(i, 32, 32, 31, 31, 'f5ebd2'); disc(i, 32, 32, 27, 27, 'efe0bd'); latin(i, None, 29, 'EL NIÑO', 'a82429', 'PLAYBILL.TTF', 19); latin(i, None, 47, 'DE ORO', 'a82429', 'PLAYBILL.TTF', 21); line(i, 15, 51, 49, 51, 'b0792a', 2); es.picture('sb_drums', '金童')
    m.cyl((0, 8.2), 8, -3.4, 3.4, R, n=16, axis='z', capmat=S).sheet((-7.6, .6, 3.5), (7.6, 15.8, 3.5), i, faces='south'); m.ring((0, 8.2, 3), 8.4, .7, .9, B.BRASS, n=16, axis='z').ring((0, 8.2, -3), 8.4, .7, .9, B.BRASS, n=16, axis='z')
    for s in (-1, 1): m.rod((s * 7, 0, 2), 'z', -22.5 * s, 5, .6, B.STEEL)
    m.cyl((13.6, 1), 4.4, 9, 12.4, B.BRASS, n=16).cyl((13.6, 1), 4.2, 12.2, 12.8, S, n=16)
    for a in (0, 120, 240): u = math.radians(a); m.box((13.6 + 2.6 * math.cos(u) - .3, 0, 1 + 2.6 * math.sin(u) - .3), (13.6 + 2.6 * math.cos(u) + .3, 9, 1 + 2.6 * math.sin(u) + .3), B.STEEL)
    m.box((-13.3, 0, -.3), (-12.7, 19, .3), B.STEEL).box((-15.4, 0, -2.4), (-10.6, .6, 2.4), B.IRON); k = m.n(); m.cyl((-13, 0), 5.4, 18.6, 19, B.BRASS, n=16).cyl((-13, 0), 1.6, 19, 19.8, B.BRASS); m.turn(k, 'x', 22.5, (-13, 19, 0))
    for a, z in ((22.5, 0), (-22.5, 1.6)): m.box((10, 13, z), (18, 13.5, z + .5), B.PINE, ('y', a, (14, 13, z)), grain='x')
    _done(m, 1.)
    n = canvas(56, 40, 'f7efd8', 255)
    for y in range(6, 38, 9):
        for q in range(4): line(n, 4, y + q * 1.4, 52, y + q * 1.4, '8a7a64')
        for x in range(8, 50, 5): disc(n, x + (y * x) % 3, y + (x * 7 + y) % 5, 1.2, 1, '21161a')
    m = M('sb_stand'); m.box((-.3, 0, -.3), (.3, 17, .3), B.IRON)
    for a in (0, 120, 240): m.box((-.3, 0, 0), (.3, .6, 4), B.IRON, ('y', {0: 0, 120: 135, 240: -135}[a], (0, 0, 0)))
    k = m.n(); m.box((-6, 16, -.4), (6, 24, 0), B.IRON).box((-6, 15.6, 0), (6, 16.2, 1.2), B.IRON).sheet((-5.4, 16.4, .1), (5.4, 23.6, .1), n, faces='south'); m.turn(k, 'x', -22.5, (0, 17, 0)); _done(m, .95)
    m = M('sb_shell'); G = Mat('gold', B._plate, .8, .2)
    for a in (-45, -22.5, 0, 22.5, 45): m.box((-1.1, .4, -.8), (1.1, 6.6, -.4), G, ('z', a, (0, .4, 0)), grain='y')
    m.cyl((0, .8), .8, 0, 2.6, Mat('white', B._smooth, .3, .6)).box((-.35, 2.6, .45), (.35, 4, 1.15), flat('ffd66a'), light=15).box((-2, 0, -1), (2, .5, 2), G); _done(m, .8)


def _bird(m, ra, wi, hd, x=0., y=0., z=0., yaw=0, k=1.6, open_=0, tail=1):
    """A carved and painted parrot k times life size (feet at x, y, z); open_: wings lifted."""
    i = m.n(); F, W, H = Mat(ra, B._feather, .4, .6), Mat(wi, B._feather, .4, .3), Mat(hd, B._fur, .4, .8); q = lambda a, b, mat, rot=None, **kw: m.box(tuple(v * k for v in a), tuple(v * k for v in b), mat, rot and (rot[0], rot[1], tuple(v * k for v in rot[2])), **kw)
    for s in (-1, 1): q((s * 1.2 - .5, 0, .2), (s * 1.2 + .5, 1.6, 1.2), Mat('grey', B._smooth, .4))
    q((-2.4, 1.2, -2), (2.4, 7.6, 2.2), F, ('x', -22.5, (0, 3, 0)), grain='y'); tail and q((-1.4, -4, -5), (1.4, 3.4, -3.6), W, ('x', -22.5, (0, 3, -3)), grain='y')
    for s in (-1, 1):
        if open_: q((s * 2.6 if s > 0 else -8.6, 3.6, -1.2), (8.6 if s > 0 else -2.6, 6.8, -.4), W, ('z', 22.5 * s, (s * 2.4, 6, -.8)), grain='x')
        else: q((s * 2.5 - .4, 1.4, -2.6), (s * 2.5 + .4, 7, 1.4), W, ('x', -22.5, (0, 3, 0)), grain='y')
    q((-2, 7, -1), (2, 11, 3), H, grain='y'); q((-.8, 8, 2.8), (.8, 10, 4.6), Mat('grey', B._smooth, .5, .4)); q((-.6, 7.2, 3.4), (.6, 8.2, 4.4), Mat('black', B._smooth, .4, .4))
    for s in (-2.04, 2.04): q((s - .05, 8.8, .8), (s + .05, 10.2, 2.2), flat('ffffff'), paint={f: sprite(['www', 'wkw', 'www'], dict(w='f5f0e6', k='14101c')) for f in ('east', 'west')})
    yaw and m.turn(i, 'y', yaw); m.shift(i, x, y, z)


PARROTS = {'g': ('leaf', 'green', 'yellow'), 'r': ('red', 'blue', 'red'), 'b': ('blue', 'yellow', 'sky'), 'y': ('yellow', 'orange', 'white')}


def parrot_furniture():
    """Furniture that is parrots. sb_post_*: bed post 1.95 high, a turned pillar with a big parrot on it, wings up. sb_parrot_table: round table on three heads. sb_parrot_lamp: bracket for a wall, the lantern hangs from the beak. sb_parrot_hooks: five birds in a row to hang coats on."""
    G = Mat('gold', B._metal, .7, -.2); W = Mat('mahogany', B._wood, .9, .2)
    for n, c in PARROTS.items():
        m = M('sb_post_' + n); m.box((-1.7, 0, -1.7), (1.7, 3, 1.7), W).cyl((0, 0), 1.1, 3, 14, W).cyl((0, 0), 1.6, 5, 6, G).cyl((0, 0), 1.6, 11, 12, G).cyl((0, 0), 2.6, 14, 15.4, G); _bird(m, *c, 0, 15.4, .4, 0, 1.36, True); _done(m, 1.)
    m = M('sb_parrot_table')
    for a, n in ((0, 'r'), (135, 'g'), (-135, 'b')): u = math.radians(a); _bird(m, *PARROTS[n], 2.9 * math.sin(u), .8, 2.9 * math.cos(u), a, 1.05, tail=0)
    m.cyl((0, 0), 6, 0, .8, W, n=16).cyl((0, 0), 8.6, 12.2, 13.2, W, n=16).ring((0, 12.7, 0), 8.9, .5, 1.3, G, n=16); _done(m, 1.)
    m = M('sb_parrot_lamp'); m.box((-3, 3, 0), (3, 13, .7), W).box((-.6, 5, .5), (.6, 6, 7), G, grain='z'); _bird(m, *PARROTS['r'], 0, 6, 4, 0, .78)
    m.box((-.1, 8, 8), (.1, 11.6, 8.2), flat('21161a')).cyl((0, 8.1), 1.5, 3, 7, flat('ffe9a0'), light=15).cyl((0, 8.1), 1.8, 6.8, 7.6, G).cyl((0, 8.1), 1.8, 2.4, 3.1, G); _done(m, 1.)
    m = M('sb_parrot_hooks'); m.box((-22, 6, 0), (22, 11, .8), W, grain='x').box((-22, 10.8, 0), (22, 11.6, 1.6), G, grain='x')
    for k, n in enumerate('rgybr'): _bird(m, *PARROTS[n], -17.6 + 8.8 * k, 6.4, 1.6, 0, .55)
    for x, r, l in ((-17.6, 'black', 13), (0, 'sky', 9), (8.8, 'yellow', 12)): m.box((x - 2.6, 6.4 - l, .8), (x + 2.6, 6.4, 2.4), Mat(r, B._cloth, .5), grain='y')
    _done(m, 1.)


def bird_clock():
    """The clock of the garden: twelve bitterns on a painted dial, one on every hour; the hand is a thirteenth who lies down where it is."""
    m = M('sb_bittern_clock', d=1); i = canvas(192, 192); disc(i, 96, 96, 95, 95, '7a4a2c'); disc(i, 96, 96, 92, 92, 'f3e6c4'); disc(i, 96, 96, 60, 60, 'a82429'); disc(i, 96, 96, 57, 57, 'f3e6c4'); disc(i, 96, 96, 9, 9, 'b0792a'); names = 'XII I II III IIII V VI VII VIII IX X XI'.split()
    for h, t in enumerate(names):
        u = math.radians(30 * h); latin(i, 96 + 41 * math.sin(u), int(101.5 - 45 * math.cos(u)), t, '3a1f14', 'timesbd.ttf', 16, at='m')
        for q in range(5): v = math.radians(30 * h + 6 * q); line(i, 96 + 84 * math.sin(v), 96 - 84 * math.cos(v), 96 + 90 * math.sin(v), 96 - 90 * math.cos(v), '3a1f14', 3 if q == 0 else 1)
    m.sheet((-23.8, .1, -23.8), (23.8, .1, 23.8), i, faces='up')
    for h in range(12): u = math.radians(30 * h); _bittern(m, 18.6 * math.sin(u), -18.6 * math.cos(u), (180, 180, 90, 90, 90, 0, 0, 0, 270, 270, 270, 180)[h], ('call', 'up', 'look', 'up', 'peck', 'look', 'up', 'sit', 'up', 'look', 'call', 'up')[h], h * 3 + 1)
    _bittern(m, 1, -4, 180, 'look', 50); _done(m, 1.35)


def hangar_things():
    """sb_rotary: aeroplane engine with eight finned cylinders on a trestle. sb_wing: bare wing, ribs and spars, half covered with linen. sb_wheels: two wire wheels on their axle."""
    m = M('sb_rotary'); W = Mat('oak', B._wood, .9)
    for s in (-1, 1): m.rod((s * 8, 0, -4), 'z', s * 22.5, 14, 1.6, W); m.rod((s * 8, 0, 3), 'z', s * 22.5, 14, 1.6, W); m.box((s * 8 - .8, 2, -4), (s * 8 + .8, 3.4, 3.6), W, grain='z')
    m.box((-7, 9.4, -4), (7, 10.8, 4), W, grain='x'); y = 16.4; m.cyl((0, y), 4.2, -2.6, 3, B.IRON, n=16, axis='z').cyl((0, y), 1.6, 3, 7, B.STEEL, axis='z').cyl((0, y), 2.6, 5.6, 6.4, B.BRASS, axis='z')
    for q in range(8):
        k = m.n(); m.box((-1.5, y + 3.6, -1.5), (1.5, y + 9.6, 1.5), B.STEEL, grain='y')
        for h in range(4): m.box((-2.2, y + 4.6 + 1.3 * h, -2.2), (2.2, y + 5.1 + 1.3 * h, 2.2), B.IRON)
        m.box((-.4, y + 3, 1.7), (.4, y + 10, 2.3), B.COPPER, grain='y'); m.turn(k, 'z', 45 * q, (0, y, 0))
    _done(m, 1.05)
    m = M('sb_wing', d=1); L = B.LINEN; m.box((-23.5, 3, -.5), (23.5, 4.2, .5), W, grain='x').box((-23.5, 11, -.4), (23.5, 12, .4), W, grain='x').box((-22.6, 14.6, -.2), (23.5, 15, .2), W, grain='x')
    for x in range(-22, 24, 4): m.box((x - .25, 1.4, -.8), (x + .25, 15, .8), B.PINE, grain='y')
    m.box((-23.6, 1, -1), (-1, 15.2, 1), Mat('linen', B._flatcloth, .4, .4), grain='x'); i = canvas(44, 28, 'f0e4c8', 255); disc(i, 22, 14, 11, 11, 'c93c33'); disc(i, 22, 14, 7, 7, 'fcdb45'); disc(i, 22, 14, 3, 3, '182a5a'); m.sheet((-22, 1.4, 1.03), (-3, 14.4, 1.03), i, faces='south'); _done(m, 1.5)
    m = M('sb_wheels', d=1); w = B._spokes(32, 6, .3, .8, 'steel', 2)
    for z in (-7, 7): m.sheet((-7, .5, z), (7, 14.5, z), w); m.ring((0, 7.5, z), 7.4, 1.1, 1.4, Mat('black', B._smooth, .4, .8), n=16, axis='z')
    m.cyl((0, 7.5), .7, -8.4, 8.4, B.STEEL, axis='z'); _done(m, .9)


def garland():
    """sb_wreath: the mound of camellias in one piece, three tiers round a hill of earth, open to the north where the slab lies; 5.2 blocks wide."""
    m = M('sb_wreath', d=1); r = np.random.default_rng(45); G = Mat('green', B._paint, .9, .2); C = ('pink', 'red', 'pink', 'white', 'pink', 'white', 'red')
    for q, (n, R_, y, s, a0, a1) in enumerate(((13, 18.0, .4, 4.6, -56, 236), (11, 13.8, 4.6, 4.2, -48, 228), (8, 8.9, 8.2, 3.6, -25, 205))):
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / (n - 1)); x, z = R_ * math.cos(a) * (1 - .05 * r.random()), R_ * math.sin(a) * (1 - .05 * r.random()); k = m.n(); _bloom(m, 0, 0, 0, s * r.uniform(.82, 1.12), C[(i * 3 + q * 2) % 7]); m.shift(k, x, y + r.uniform(0, 1.2), z)
            for t in (-1, 1): X, Z = x + t * s * .9 * math.sin(a), z - t * s * .9 * math.cos(a); m.box((X - 2.6, y, Z - 1.4), (X + 2.6, y + .4, Z + 1.4), G, ('y', (0, 45, 22.5, -22.5)[(i + t) % 4], (X, y, Z)), grain='x')
    _done(m, 2.0)


def condenser():
    """The ammonia coils on the roof of the store: four storeys of pipe, white with rime at every bend; 8.3 long (along z), 3.2 wide, 2.2 high."""
    m = M('sb_condenser', d=1); P, F, V = Mat('steel', B._metal, .5, .8), Mat('white', B._plaster, .3, .5), B.BRASS
    for k in range(4):
        y = 1 + 3.4 * k
        for x in (-8.4, 0, 8.4): m.cyl((x, y), .55, -23, 23, P, axis='z', cap=False)
        for z, a, b in ((23, -8.4, 0), (-23, 0, 8.4)): m.cyl((y, z), .55, a, b, P, axis='x', cap=False)
        for x, z in ((-8.4, 22.4), (0, 22.4), (0, -22.4), (8.4, -22.4), (-8.4, -6), (8.4, 9), (0, 3)): m.box((x - .95, y - .9, z - 1.3), (x + .95, y + .95, z + 1.3), F)
    for x, z in ((8.4, 23), (-8.4, -23)): m.cyl((x, z), .55, 1, 11.2, P, cap=False)
    m.box((-1.2, 12, -1.2), (1.2, 14.4, 1.2), V).ring((0, 15, 0), 2.6, .6, .6, B.PAINTR, n=8)
    _done(m, 2.8)


def bather():
    """A woman-fish at her toilet on a flat stone, her back to the world: hair to the ground, a shell comb, the tail in the water."""
    S, K, H = Mat('skin', B._smooth, .4, .3), Mat('sage', B._smooth, .5, .6), Mat('black', B._fur, .4, .9); m = M('sb_sirena_c')
    m.box((-9, 0, -7), (9, 3.4, 6), Mat('white', B._plaster, .8, .2)).box((-6.6, 3, -5), (7, 5, 4.4), Mat('white', B._plaster, .8, .5))
    m.box((-4, 4.6, -3), (4, 9, 3), K, grain='y').box((-3.3, 8.6, -2.2), (3.3, 16.4, 2), S, grain='y').box((-4.1, 14, -2), (4.1, 17, 1.8), S, grain='x').box((-1.3, 16.6, -1.2), (1.3, 18.4, 1), S).box((-2.8, 18, -2.8), (2.8, 23.8, 2.8), S, grain='y')
    m.box((-3.3, 19, -1), (3.3, 24.6, 3.4), H, grain='y').box((-3.4, 22.6, -3.2), (3.4, 24.8, 3.4), H, grain='z').box((-4.6, 5.6, 1.6), (4.6, 21, 3.8), H, grain='y').box((-4, 8.4, -2.8), (4, 20, -1.8), H, grain='y')
    for s in (-1, 1): m.box((s * 3.7 - 1, 8, -2.4), (s * 3.7 + 1, 21, 2.4), H, grain='y')
    e = m.rod((4.6, 15.6, 0), 'z', -45, 6, 1.9, S); m.rod(e, 'z', 22.5, 6.4, 1.8, S); m.box((4.2, 21, 1), (8.4, 23.4, 1.9), Mat('ivory', B._smooth, .5)); m.box((-6.4, 8.6, -1), (-4.4, 15.4, 1), S, grain='y')
    m.box((-3.6, 3.4, -11), (3.6, 7.4, -2), K, grain='z').box((-2.8, -.6, -15.4), (2.8, 4.4, -9.6), K, ('x', -22.5, (0, 3, -10)), grain='z').box((-2, -4, -18), (2, -.6, -13), K, grain='z').box((-6.8, -4, -22), (6.8, -3, -17), K, grain='x'); _done(m, 1.05)


def build():
    for f in (golden_boy, bitterns, bulbs, farolillos, camellias, sirena, parrot, jewels, machines, ices, works, bits, stars, boards, orchestra, parrot_furniture, bird_clock, hangar_things, garland, condenser, bather): f()
    leg = lambda a: (a[..., 0] < 70) & (a[..., 1] < 70) | (a[..., 0] > a[..., 2] + 90)
    _recolour('heron_white', 'sb_heron_red', 'red', leg); _recolour('heron_white', 'sb_heron_blue', 'blue', leg); _recolour('heron_white', 'sb_heron_gold', 'orange', lambda a: (a[..., 0] < 70) & (a[..., 1] < 70))
    _recolour('heron_pink', 'sb_heron_coral', 'coral'); _recolour('heron_pink', 'sb_heron_violet', np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255] for h in '2b1a44 45286b 663f94 8a5fb8 b08bd6 d2b8ea f0e2fa'.split()], np.uint8))


if __name__ == '__main__':
    import sys, time
    t = time.time(); build(); print(len(SIZE), 'models', round(time.time() - t, 1), 's')
    rp.preview(list(SIZE), sys.argv[1], size=260, cols=7)
