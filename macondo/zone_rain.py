"""The banana plantation and the four years of rain.
East (x -345..-190, z 78..230): the plantation still works, dripping. The land falls towards the west (shore about x -362) under the
water of the great swamp (y 62): flooded rows, then the drowned village along one canal street (z 149), the ark, the jetty, one dry chair."""
import math
import os

import numpy as np

from . import arch as A
from . import blocks as bl
from . import flora
from . import furn as F
from . import nbt
from . import people
from . import props_a as pa
from . import props_b as pb
from . import rain_props, rp
from . import shapes, smooth
from .blocks import S, AIR
from .world import VEC, OPP

WATER = 62                                     # top water block of the drowned land: the same water as the swamp
CANAL = 64                                     # top water block of the plantation's own canals
SX, SZ = -362, 149                             # where the road goes under; axis of the canal street
_B = (-496, -204, -186, 234)


# ------------------------------------------------------------------ small tools
def _st(a, b, t):
    t = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def _n(x, z, scale, seed):
    return A.noise(np.asarray(x, float), 0, np.asarray(z, float), scale, seed)


def D(c, x, y, z, state, size, yaw=0, pitch=0, view=.5, extra=''):
    """Small free piece of a block, standing on (x, y, z)."""
    c.block_display(x, y, z, state, size, yaw=yaw, pitch=pitch, extra='{view_range:%.2ff%s}' % (view, extra))


def put(c, x, y, z, name, yaw=0, scale=None, **k):
    """A prop of either library standing on height y."""
    (pa if name in pa.ALL else pb).put(c, x, y, z, name, yaw=yaw, scale=scale, **k)


def light(c, x, y, z, n=10):
    if c.is_air(x, y, z): c.set(x, y, z, S('light', level=n))


def P(c, x, y, z, name, size, yaw=0, hang=False, pitch=0, vr=.5, back=False, tags=''):
    """Any item model of the pack by its longest side in metres, standing on height y (hang: hanging from y).  back: (x, z) is where the middle of its back touches."""
    b, t = F._size(name); k = size / max(b[3] - b[0], b[4] - b[1], b[5] - b[2]); u, v = (b[0] + b[3]) / 2 * k, b[2] * k if back else (b[2] + b[5]) / 2 * k; a = math.radians(yaw)
    c.prop(x - u * math.cos(a) + v * math.sin(a), y - (b[4] if hang else b[1]) * k, z - u * math.sin(a) - v * math.cos(a), name, k, yaw + t, pitch, extra='{view_range:%.2ff%s}' % (vr, tags))


def hung(c, u, y, wall, face, name, size, off=.01, **k):
    """A prop on a wall whose face lies in the plane `wall` (z for face south / north, x for east / west); u runs along it, y = its lower edge."""
    yaw = {'south': 0, 'west': 90, 'north': 180, 'east': -90}[face]; d = VEC[face]
    P(c, wall + d[0] * off if d[0] else u, y, wall + d[1] * off if d[1] else u, name, size, yaw, back=True, **k)


YELLOW, OLD_OIL = 0xE0A21C, 0x5E6A34


def oiled(c, coat=YELLOW, hood=True, boots=0x20261C):
    """Dresses the figure placed last in oilskins: coat and trousers, sou'wester or bare head, rubber boots."""
    e = c.w.ents[-1]; e = e['Passengers'][0] if 'Passengers' in e else e; q = e.setdefault('equipment', {}); it = lambda n, col: nbt.snbt('{id:"minecraft:leather_%s",count:1,components:{"minecraft:dyed_color":%d}}' % (n, col))
    q['chest'], q['legs'], q['feet'] = it('chestplate', coat), it('leggings', coat), it('boots', boots)
    if hood: q['head'] = it('helmet', coat)


def drip(c, x, y, z, every=14, radius=24):
    """A leak: a drop now and then from the free point (x, y, z)."""
    c.emit(x, y, z, 'falling_water', every=every, radius=radius)


# ------------------------------------------------------------------ the land
# main canal and the ditches that feed it (boxes x0, z0, x1, z1)
CANALS = [(-338, 163, -196, 168), (-231, 86, -230, 142), (-231, 156, -230, 162), (-290, 86, -289, 142), (-290, 156, -289, 162), (-322, 169, -321, 222), (-262, 169, -261, 222), (-206, 169, -205, 222)]
# banks that still show: x, z, radius x, radius z, height
ISLES = [(-356, -16, 17, 19, 65.6), (-418, 57, 30, 8, 61.6), (-370, -104, 13, 11, 64.4), (-446, 96, 8, 6, 64.6), (-388, 88, 6, 9, 63.6), (-452, -40, 9, 14, 63.4), (-408, -150, 13, 9, 64.2), (-440, 212, 13, 8, 63.8), (-376, 204, 9, 12, 63.8)]


def land(w):
    """New ground for the whole area: plantation plain with canals in the east, a shore, and a drowned plain in the west."""
    x0, z0, x1, z1 = _B
    zz, xx = np.mgrid[z0:z1 + 1, x0:x1 + 1]
    I = (slice(z0 + 512, z1 + 513), slice(x0 + 512, x1 + 513)); base = w.height[I].astype(int); g = base.astype(float)
    n40, n18, n9, n4 = _n(xx, zz, 40, 901), _n(xx, zz, 18, 902), _n(xx, zz, 9, 903), _n(xx, zz, 4, 904)
    k = 1 - _st(-378, -354, xx + (n40 - .5) * 20 + (n9 - .5) * 9)
    k = k * _st(-201, -172, zz + (n18 - .5) * 12) * (1 - _st(206, 231, zz + (n18 - .5) * 10)) * _st(-496, -490, xx)
    low = 60.7 - 1.0 * _st(-385, -420, xx) - 1.0 * _st(-425, -468, xx) + (n18 - .5) * 1.8 + (n9 - .5) * 1.0
    for a, b, rx, rz, t in ISLES:
        d = np.sqrt(((xx - a) / rx) ** 2 + ((zz - b) / rz) ** 2) + (n9 - .5) * .5; low = np.maximum(low, low + (t - low) * (1 - _st(.55, 1.15, d)))
    g = g * (1 - k) + low * k
    ours = (xx <= -347) | ((zz >= 77) & (xx <= -190))
    e = (xx > -347) & (zz > 76); g = np.where(e, np.maximum(g, 65.2), g)
    H = np.where(ours, np.rint(g).astype(int), base)
    west = xx <= -347
    ax = SZ + 1.6 * np.sin(xx / 17.)                     # canal street, the square before the chapel, the village lots
    vil = (xx >= -466) & (xx <= -386) & (zz >= 118) & (zz <= 214) & west; H[vil] = np.clip(H[vil], 58, 61)
    st = (np.abs(zz - ax) <= 4.2 + (n4 - .5)) & (xx < -368) & (xx > -496); H[st] = np.minimum(H[st], 60)
    can = np.zeros(H.shape, bool)
    for a, b, c, d in CANALS: can |= (xx >= a) & (xx <= c) & (zz >= b) & (zz <= d)
    H[can] = 62
    _soil(w, xx, zz, base, H, can, ours, n18 * .55 + n9 * .33 + n4 * .12)
    w.height[I] = H


def _soil(w, xx, zz, base, H, canal, ours, t):
    q = ours.ravel(); X, Z = xx.ravel()[q] + 512, zz.ravel()[q] + 512; h, b, can, t = H.ravel()[q], base.ravel()[q], canal.ravel()[q], t.ravel()[q]
    west = X - 512 <= -347; r = w.rng.random(h.size); wl = np.where(can, CANAL, np.where(west, WATER, 0)); wet = h < wl
    pick = lambda l: np.array([S(k) for k in l])[np.clip((((t + (r - .5) * .13) - .5) * 1.9 + .5) * len(l), 0, len(l) - 1).astype(int)]
    top = pick(['mud', 'mud', 'coarse_dirt', 'podzol', 'grass_block', 'grass_block', 'grass_block', 'grass_block', 'moss_block', 'moss_block'])
    near = west & (h <= WATER + 1); top = np.where(near, pick(['mud', 'mud', 'mud', 'muddy_mangrove_roots', 'mud', 'grass_block', 'moss_block', 'grass_block']), top)
    top = np.where(wet, pick(['mud', 'mud', 'mud', 'mud', 'mud', 'mud', 'mud', 'muddy_mangrove_roots', 'mud', 'moss_block']), top)
    a = w.a
    for y in range(54, 90):
        c = a[y, Z, X]; hi = y > h
        a[y, Z, X] = np.where(hi & (y <= wl), S('water'), np.where(hi, AIR, np.where(y == h, top, np.where((y < h) & (y >= np.minimum(h, b) - 3), S('mud') if y < 62 else S('dirt'), c))))


# ------------------------------------------------------------------ ground that must stay free of plants
KEEP = np.zeros((1024, 1024), bool)


def reserve(x0, z0, x1, z1, m=1):
    KEEP[z0 - m + 512:z1 + m + 513, x0 - m + 512:x1 + m + 513] = True


def _set_ground(w, x, z, s, y=None):
    """Repaint one ground block and take small plants off it."""
    y = w.ground(x, z) if y is None else y
    w.set(x, y, z, s)
    if not w.is_air(x, y + 1, z) and w.name(x, y + 1, z) != 'water': w.set(x, y + 1, z, AIR)
    KEEP[z + 512, x + 512] = True


def mudroad(w, pts, width=4, planks=.0, seed=1):
    """A street the rain has had for four years: two ruts full of water, a trodden crown between them, mud and moss at the edges, brushwood thrown across the worst of it."""
    x0, x1 = min(p[0] for p in pts) - width - 2, max(p[0] for p in pts) + width + 2; z0, z1 = min(p[1] for p in pts) - width - 2, max(p[1] for p in pts) + width + 2
    zz, xx = np.mgrid[z0:z1 + 1, x0:x1 + 1]; d, s, sd = (q.reshape(xx.shape).ravel() for q in A._along(pts, xx.astype(float).ravel(), zz.astype(float).ravel())); X, Z = xx.ravel(), zz.ravel()
    lo, mi, n2 = _n(s, s * 0, 9, 911 + seed), _n(s, np.sign(sd) * 40, 5, 912 + seed), _n(X, Z, 2, 913 + seed); sd = sd + (_n(s, s * 0, 13, 914 + seed) - .5) * 1.4; hw = width / 2 + .3; e = d + (n2 - .5) * .9; wide = width >= 4; r = w.rng.random(e.size); wet = []
    for i in np.nonzero(e < hw + .8)[0]:
        x, z = int(X[i]), int(Z[i]); y = w.ground(x, z)
        if w.name(x, y, z) == 'water' or w.name(x, y + 1, z) == 'water' or y <= WATER: continue
        t = abs(sd[i]); rut = .55 < t < 1.6 if wide else t < .55
        if e[i] > hw: s_ = 'mud' if n2[i] < .42 else 'coarse_dirt' if n2[i] < .62 else 'moss_block'
        elif rut: s_ = 'mud'
        elif t <= .55: s_ = 'packed_mud' if lo[i] > .42 else 'coarse_dirt'
        else: s_ = 'coarse_dirt' if n2[i] > .56 else 'muddy_mangrove_roots' if n2[i] < .3 else 'mud'
        if lo[i] > .8 and wide and t < 1.7: s_ = 'muddy_mangrove_roots'                                                                # brushwood
        elif rut and (mi[i] > .38 if wide else mi[i] > .66): wet.append((x, z, y))
        _set_ground(w, x, z, s_, y)
    for x, z, y in wet: shallow(w, x, z, y, 'mud_brick_slab')


def shallow(w, x, z, y=None, bed='mud_brick_slab'):
    """A puddle one shin deep (a slab under water), only where the water stays."""
    y = w.ground(x, z) if y is None else y
    if y <= WATER: return
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        if w.is_air(x + a, y, z + b) or w.ground(x + a, z + b) != y: return
    if w.is_air(x, y + 1, z) or w.name(x, y + 1, z) in A._WEEDS: w.set(x, y, z, S(bed, waterlogged=True)); w.set(x, y + 1, z, AIR); KEEP[z + 512, x + 512] = True


# ------------------------------------------------------------------ ways
ROAD_Z, RAIL_Z = 146, 152                       # plantation road and the banana line, both run west until they are under water


def ways(w):
    mudroad(w, [(-190, ROAD_Z), (-300, ROAD_Z), (-364, 147)], 5, seed=1)                                   # the farm road
    mudroad(w, [(-218, 69), (-219, 100), (-218, ROAD_Z)], 4, seed=2)                                       # from the company's workers' gate
    mudroad(w, [(-290, 69), (-286, 84), (-286, ROAD_Z)], 2, seed=5)                                         # footpath from its broken corner
    mudroad(w, [(-348, -18), (-353, 20), (-355, 70), (-350, 110), (-352, ROAD_Z)], 3, seed=3)              # shore road, north along the water
    mudroad(w, [(-252, 169), (-252, 222)], 3, seed=4)                                                      # under the cableway
    rail(w); banks(w); street(w)


def rail(w):
    """The banana line: ballast and rails from the main track to the shore, then down under the water."""
    end = -392
    for x in range(-190, end - 1, -1):
        y0 = w.ground(x, RAIL_Z); y = 66 if x > -345 else max(y0, 65) if x > -350 else y0
        for z in range(RAIL_Z - 2, RAIL_Z + 3):
            g = w.ground(x, z); r = w.rng.random()
            if abs(z - RAIL_Z) == 2 and r < .5: _set_ground(w, x, z, 'coarse_dirt' if g > WATER else 'mud', g); continue
            for yy in range(min(g, y), y): w.set(x, yy, z, 'dirt')
            for yy in range(y + 1, g + 1): w.set(x, yy, z, AIR if yy > WATER or x > -347 else 'water')
            _set_ground(w, x, z, 'gravel' if r < .5 else 'andesite' if r < .75 else 'tuff' if r < .9 else 'mossy_cobblestone', y); w.height[z + 512, x + 512] = y
    for x in range(-190, end - 1, -1):
        y = w.ground(x, RAIL_Z); n = w.ground(x - 1, RAIL_Z) if x > end else y; p = w.ground(x + 1, RAIL_Z) if x < -190 else y
        sh = 'ascending_west' if n > y else 'ascending_east' if p > y else 'east_west'
        w.set(x, y + 1, RAIL_Z, S('rail', shape=sh, waterlogged=y + 1 <= WATER))


def banks(w):
    """Canals of the plantation: muddy edges with cane, sluices, plank bridges, lily pads."""
    r = w.rng
    for a, b, c, d in CANALS:
        for x in range(a - 1, c + 2):
            for z in range(b - 1, d + 2):
                if a <= x <= c and b <= z <= d: KEEP[z + 512, x + 512] = True; continue
                g = w.ground(x, z)
                if g == 62: continue
                q = r.random(); _set_ground(w, x, z, 'mud' if q < .45 else 'muddy_mangrove_roots' if q < .6 else 'moss_block' if q < .8 else 'coarse_dirt', g)
                if .60 < q < .72 or q > .92:
                    for k in range(1, 2 + int(r.integers(3))): w.set(x, g + k, z, 'sugar_cane')
                elif q > .74: w.set(x, g + 1, z, 'short_grass' if q > .8 else 'fern')
    for x, z in ((-230, 162), (-289, 162), (-321, 169), (-261, 169), (-205, 169)): sluice(w, x, z)
    for x in (-252, -302, -214): plank_bridge(w, x, 162, 169)
    for a, b, c, d in CANALS:
        for x in range(a, c + 1):
            for z in range(b, d + 1):
                if r.random() < .10 and w.is_air(x, CANAL + 1, z) and w.name(x, CANAL, z) == 'water': w.set(x, CANAL + 1, z, 'lily_pad')


def sluice(w, x, z):
    """Little gate between a ditch and the main canal: two posts, a beam, an iron leaf standing in the water, a hand wheel on its screw."""
    for dx in (-1, 1): w.fill(x + dx, 63, z, x + dx, 65, z, 'stripped_spruce_log'); w.fill(x + dx, 66, z, x + dx, 67, z, 'spruce_fence')
    w.fill(x - 1, 68, z, x + 1, 68, z, S('dark_oak_slab')); w.set(x, 65, z, S('iron_trapdoor', facing='south', open=True)); w.fill(x, 66, z, x, 67, z, S('iron_chain', axis='y'))
    for a in (0, 45, 90, 135): D(w, x + .5, 68.72, z + .5, 'waxed_exposed_copper', (.9, .07, .09), a, view=.9)
    D(w, x + .5, 68.5, z + .5, 'polished_blackstone', (.12, .45, .12), view=.8)


def plank_bridge(w, x, z0, z1):
    """Two planks wide over the main canal, a rail on one side."""
    y = max(w.ground(x, z0 - 1), w.ground(x, z1 + 1), CANAL + 1)
    for z in range(z0 - 1, z1 + 2):
        for dx in (0, 1):
            if w.rng.random() > .05 or z in (z0, z1): w.set(x + dx, y, z, S(('spruce_slab', 'oak_slab', 'dark_oak_slab')[int(w.rng.integers(3))], type='top'))
        KEEP[z + 512, x - 1 + 512:x + 3 + 512] = True; w.clear(x - 1, y + 1, z, x + 2, y + 2, z)
    for z in (z0 + 2, z1 - 2):
        for dx in (-1, 2): w.fill(x + dx, 63, z, x + dx, y, z, 'spruce_log'); w.set(x + dx, y + 1, z, 'spruce_fence')
    for z in range(z0 + 2, z1 - 1): w.set(x - 1, y + 1, z, 'spruce_fence')


PLANKS = ('spruce_slab', 'spruce_slab', 'dark_oak_slab', 'oak_slab', 'mossy_cobblestone_slab', 'spruce_slab', 'dark_oak_slab')


def walk(w, x0, z0, x1, z1, y=WATER + 1, gaps=.06, posts=True, only=None):
    """Boardwalk of loose boards on posts, half a block above the water; boards lie in short runs of one wood."""
    r = w.rng; along = 'x' if abs(x1 - x0) >= abs(z1 - z0) else 'z'; x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            KEEP[z + 512, x + 512] = True
            if not w.is_air(x, y, z) and w.name(x, y, z) != 'lily_pad': continue
            u = x if along == 'x' else z; edge = (z in (z0, z1)) if along == 'x' else (x in (x0, x1))
            if r.random() < gaps and edge and u % 4 and (only is None or (z if along == 'x' else x) == only): continue
            w.set(x, y, z, S(PLANKS[int(float(A._h(np.array(u // 2), np.array(int(edge)), np.array(x0 + z0), 77)) * 6.99)], type='bottom'))
            if posts and u % 4 == 0 and edge:
                for yy in range(w.ground(x, z) + 1, y): w.set(x, yy, z, S('spruce_fence', waterlogged=yy <= WATER))


def post_lamp(w, x, z, y=WATER + 1, h=3, arm=None, lamp='lantern'):
    """Post in the water with a lantern."""
    KEEP[z + 512, x + 512] = True
    for yy in range(w.ground(x, z) + 1, y): w.set(x, yy, z, S('spruce_fence', waterlogged=yy <= WATER))
    w.fill(x, y, z, x, y + h - 1, z, 'spruce_fence')
    if arm:
        dx, dz = VEC[arm]; w.set(x + dx, y + h - 1, z + dz, 'spruce_fence'); w.set(x + dx, y + h - 2, z + dz, S(lamp, hanging=True))
    else: w.set(x, y + h, z, S(lamp, hanging=False))


def boat(w, x, z, kind='spruce_boat', yaw=0, y=WATER + .55):
    w.entity(x, y, z, '{id:"minecraft:%s",Invulnerable:1b}' % kind, yaw=yaw)


def street(w):
    """The canal street: boardwalks in front of the houses on both banks, crossings, mooring posts, lamps."""
    walk(w, -372, 144, -464, 145, only=145); walk(w, -374, 153, -464, 154, only=153)
    for x, z, arm in ((-376, 146, 'south'), (-389, 152, 'north'), (-401, 146, 'south'), (-417, 146, 'south'), (-428, 152, 'north'), (-440, 146, 'south'), (-452, 152, 'north'), (-463, 146, 'south')): post_lamp(w, x, z, h=4, arm=arm)
    for x in (-392, -434): crossing(w, x)
    reserve(-470, 142, -366, 156, 0)


def crossing(w, x):
    """Humped foot bridge knocked together from doors and table tops: boats pass under it."""
    for z in range(146, 153):
        for dx in (0, 1):
            if z in (146, 152): w.set(x + dx, 63, z, S('spruce_stairs', facing='south' if z == 146 else 'north'))
            elif z in (147, 151): w.set(x + dx, 64, z, S('dark_oak_slab', type='bottom'))
            else: w.set(x + dx, 64, z, S('dark_oak_trapdoor' if (z + dx) % 2 else 'spruce_trapdoor', half='top', facing='north'))
        KEEP[z + 512, x - 1 + 512:x + 3 + 512] = True
    for z in (147, 151):
        for dx in (-1, 2):
            for yy in range(w.ground(x + dx, z) + 1, 64): w.set(x + dx, yy, z, S('spruce_fence', waterlogged=yy <= WATER))
            w.fill(x + dx, 64, z, x + dx, 65, z, 'spruce_fence')
    for z in (148, 149, 150): w.set(x - 1, 65, z, 'spruce_fence')
    w.set(x - 1, 66, 151, S('lantern'))


def street_life(w):
    """What the water has taken out of the houses and what people have hung over it."""
    r = w.rng
    for x, zz in ((-384.5, 0), (-411.5, 1), (-447.5, 0)):                            # washing across the canal
        a, b = (x, 67.4, 143.0), (x - (2 if zz else -2), 67.2, 155.9); A.rope(w, a, b, .5, 'white_wool', .035, 4)
        for i in range(6):
            t = .18 + i * .13; hh = float(r.uniform(.45, 1.0)); px, pz = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t; D(w, px, 67.3 - 2. * t * (1 - t) - hh, pz, ('white_wool', 'light_gray_wool', 'red_wool', 'cyan_wool', 'white_wool', 'yellow_wool', 'brown_wool')[int(r.integers(7))], (.035, hh, float(r.uniform(.4, .8))), float(r.uniform(-6, 6)), view=.9)
    W = WATER + .82
    D(w, -388.4, W - .5, 147.6, 'dark_oak_planks', (1.1, 1.9, .6), 34, 82, view=1.); D(w, -388.0, W + .3, 148.3, 'dark_oak_trapdoor[half=bottom]', (.9, .3, .5), 34, view=1.); w.animal(-388.1, W + .36, 148.0, 'chicken', yaw=70, extra='{variant:"minecraft:warm",Silent:1b}')      # a wardrobe with a hen
    put(w, -405.6, W - .35, 147.4, 'bathtub', 74, .7); put(w, -405.4, W + .35, 147.3, 'umbrella', 0, .5); A.slat(w, (-406.6, W + .6, 146.6), (-404.8, W - .1, 148.6), 'stripped_birch_log', .08, .06, 1.)      # somebody goes shopping in a bathtub
    F.chair(w.frame(-429, 62, 147), 0, 0, 0, 'east', 'cane', yaw=20); put(w, -449.6, W - .2, 147.7, 'toy_monkey_drum', 40, .5); put(w, -430.4, W - .1, 147.6, 'suitcase', 60, .6, pitch=80); w.prop(-456.2, W + .06, 151.6, 'hat_panama', .6, 30)
    for x, z in ((-379, 147), (-384, 151), (-410, 151), (-415, 147), (-426, 150), (-442, 147), (-446, 151), (-458, 147), (-461, 150)):
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if r.random() < .6 and w.name(x + dx, WATER, z + dz) == 'water' and w.is_air(x + dx, WATER + 1, z + dz): w.set(x + dx, WATER + 1, z + dz, 'lily_pad')
    # on the boards: pots, sandbags at the sills, a fish trap, a cat that waits
    for x, z, k in ((-374, 144, 'fern'), (-389, 144, 'dead_bush'), (-401, 144, 'crimson_fungus'), (-421, 144, 'azalea_bush'), (-437, 144, 'fern'), (-388, 154, 'fern'), (-405, 154, 'poppy'), (-427, 154, 'blue_orchid'), (-443, 154, 'fern')):
        if w.name(x, 63, z).endswith('_slab'): w.set(x, 63, z, S('spruce_slab', type='double')); w.pot(x, 64, z, k)
    for x, z in ((-389.4, 154.8), (-402.6, 154.7), (-431.6, 154.8), (-418.6, 144.4)):
        for i in range(3): D(w, x + (i % 2) * .5 - .1, 63.5 + (i // 2) * .2, z, 'packed_mud', (.52, .2, .36), float(r.uniform(-12, 12)), view=.5)
    D(w, -398.6, 63.5, 145.4, 'bamboo_trapdoor[half=bottom]', (.7, 2.4, .7), 15, view=.6); w.item_display(-398.6, 63.8, 145.4, 'cod', .5, yaw=30, extra='{view_range:.5f}'); w.animal(-397.6, 63.5, 145.2, 'cat', yaw=70, extra='{variant:"minecraft:tabby",Sitting:1b,Silent:1b}'); put(w, -371.6, 63.5, 154.3, 'umbrella', 30, .5, pitch=180)
    w.sign(-374, 64, 145, ['水街', '靠左划船', '禁止钓门'], rot=12, wood='spruce', color='white') if w.is_air(-374, 64, 145) else None
    for x in (-374, -414, -430, -452): w.emit(x, 63.02, 149, 'splash', (8, 0, 2.6), 0, 3, 3, 34)


def street_people(w):
    """Who is about on Water Street: oilskins, boats that sell and boats that move house, a man asleep in his bed, umbrellas for a sky."""
    r = w.rng
    # the umbrella maker's present to the street: a ceiling of colours; no rain falls below it (barriers high up keep it off)
    for i, x in enumerate((-388.4, -391.8, -395.2, -398.6, -402.0)):
        a, b = _tie(w, x, 70.4, 143.6, -1), _tie(w, x + (.6 if i % 2 else -.6), 70.2, 155.4, 1); A.rope(w, a, b, .7, 'white_wool', .035, 4)
        for k in range(4): t = .2 + k * .2 + (.05 if i % 2 else -.03); P(w, a[0] + (b[0] - a[0]) * t, 70.45 - .7 * 4 * t * (1 - t) - .02 * k, a[2] + (b[2] - a[2]) * t, UMBS[(i * 3 + k * 5) % 8], 1.36, float(r.uniform(0, 90)), hang=True, pitch=float(r.uniform(-8, 8)), vr=1.6)
    w.fill(-405, 77, 145, -386, 77, 153, 'barrier'); w.sign(-400, 64, 154, ['此段不下雨', '伞店敬赠', '限带干货'], rot=9, wood='spruce', color='white') if w.is_air(-400, 64, 154) else None
    for x, z in ((-390, 149), (-396, 149), (-402, 149)): light(w, x, 67, z, 12)
    # the market boat below it: the only dry matches in the zone
    B = WATER + .6; P(w, -396.6, B, 149.4, 'vil_canoe', 3.6, -5, vr=1.4); people.put(w, -397.6, B + .34, 149.5, 'worker_woman', yaw=-60, sit=True, hand=False); P(w, -396.5, B + .36, 149.4, 'yard_loaves', .85, 5); P(w, -395.6, B + .36, 149.35, 'yard_soap', .55, 30); P(w, -397.0, B + .3, 149.5, 'house_laundry', .4, 0); _peg(w, -396.0, B + .62, 149.95, ['干火柴', '干面包'], 10)
    # a ferryman with a family and its dog
    P(w, -443.4, B, 149.6, 'vil_canoe', 3.8, 7, vr=1.4); people.put(w, -444.7, B + .16, 149.4, 'worker', yaw=-84, hat=False, hand=False); oiled(w); A.slat(w, (-444.2, 65.9, 149.9), (-444.9, 61.4, 150.7), 'stripped_birch_log', .08, .08, 1.4, 6)
    people.put(w, -443.2, B + .36, 149.6, 'child_girl', yaw=80, sit=True); oiled(w); put(w, -442.4, B + .2, 149.7, 'white_dog', -80, .42); P(w, -443.0, 64.0, 149.95, 'rain_umb_pink', 1.2, 20, vr=1.)
    # the man whose bed left with him, reading; his bedside table keeps up
    a = 62; dx, dz = -math.sin(math.radians(a)), math.cos(math.radians(a)); X, Z = -421.2, 149.2; P(w, X, 62.42, Z, 'house_bed_iron_ochre_knit', 2.3, a, vr=1.4); people.put(w, X - dx * .55, 63.1, Z - dz * .55, 'townsman_b', yaw=a, sit=True, hand=BOOK); P(w, X - dx * .55 - dz * .45, 63.55, Z - dz * .55 + dx * .45, 'rain_umb_candy', 1.4, 10, pitch=6, vr=1.2); P(w, X - dx * .9 + dz * 1.25, 62.4, Z - dz * .9 - dx * 1.25, 'bedside_oak', .72, a, vr=1.); float_candle(w, X - dx * .9 + dz * 1.25, 63.1, Z - dz * .9 - dx * 1.25, 1, .42)
    # on foot: across the bridges, along the boards
    for x, y, z, who, yaw, umb, col in ((-391.4, 64.55, 150.2, 'townswoman_a', 170, 'rain_umb_red', YELLOW), (-433.2, 64.2, 148.7, 'child_boy', 60, None, YELLOW), (-433.5, 64.2, 149.8, 'child_girl', 100, None, OLD_OIL), (-405.6, 63.5, 144.6, 'worker', -88, None, OLD_OIL), (-417.4, 63.5, 145.4, 'townsman_b', 95, 'umbrella', YELLOW), (-457.2, 63.5, 144.7, 'worker_woman', -80, 'rain_umb_leaf', YELLOW), (-427.4, 63.5, 153.8, 'worker', 88, None, YELLOW)):
        people.put(w, x, y, z, who, yaw=yaw, hat=False, hand=False); oiled(w, col, umb is None)
        if umb: t = math.radians(yaw); P(w, x - .34 * math.cos(t), y + 1.0, z - .34 * math.sin(t), umb, 1.32, float(r.uniform(0, 90)), vr=1.2)
    people.put(w, -383.6, 63.5, 153.9, 'townsman_b', yaw=-150, hand=False); P(w, -383.2, 63.5, 153.4, 'house_broom', 1.5, 30, pitch=12)                                # sweeping the water out of the bar
    for x, z, y in ((-410.6, 144.4, 67.9), (-395.6, 144.5, 67.3), (-426.4, 144.5, 66.9), (-444.4, 144.5, 66.2), (-382.6, 153.6, 66.9), (-397.6, 153.6, 67.9), (-433.4, 153.6, 66.8), (-450.4, 153.6, 67.4)): P(w, x, y, z, 'house_farol', 1.05, 0, hang=True, vr=1.4); light(w, math.floor(x), 65, math.floor(z), 14)


def shore_road(w):
    """The road along the water: lamps, a shrine with its umbrella, a cart that gave up, signposts."""
    r = w.rng
    for x, z in ((-357, 122), (-353, 92), (-358, 62), (-351, 34), (-355, 8)):
        g = w.ground(x, z)
        if g > WATER: A.lamp(w.frame(x, g, z, 3 if x < -354 else 1), 'aceite'); KEEP[z - 1 + 512:z + 2 + 512, x - 1 + 512:x + 2 + 512] = True
    # shrine
    x, z = -350, 78; g = w.ground(x, z)
    for a in range(-1, 3):
        for b in range(-1, 3): h = w.ground(x + a, z + b); w.fill(x + a, min(h, g), z + b, x + a, g, z + b, 'mossy_cobblestone' if r.random() < .5 else 'cobblestone'); w.fill(x + a, g + 1, z + b, x + a, max(h, g) + 3, z + b, AIR); w.height[z + b + 512, x + a + 512] = g; KEEP[z + b + 512, x + a + 512] = True
    c = w.frame(x, g, z, 1); c.fill(0, 1, -1, 1, 1, -1, 'smooth_quartz'); c.fill(0, 2, -2, 1, 3, -2, 'smooth_quartz') if w.is_air(*c.pt(0, 2, -2)) else None; c.w.replace(x - 3, g + 1, z - 2, x + 4, g + 4, z + 4, ['smooth_quartz'], 'mossy_cobblestone', .25)
    put(c, 1., 2, -.5, 'virgin', 0, .42); put(c, 1.3, 2.5, -.55, 'umbrella', 0, .72, pitch=-6); c.set(0, 1, 0, S('candle', candles=3, lit=True)); c.set(1, 1, 0, S('candle', candles=2, lit=True)); c.set(-1, 1, 0, 'potted_poppy'); c.sign(2, 1, 1, ['圣母在上', '伞是信徒的', '请别借走'], rot=14, wood='spruce', color='white'); light(c, 0, 3, 0, 9)
    # cart that gave up
    x, z = -352, 48; g = w.ground(x, z); c = w.frame(x, g + 1, z, 2); F.cart(c, 0, 0, 0, 'south', load='sacks'); put(c, 2.3, 0, .6, 'umbrella', 30, .6, pitch=150); c.set(0, 1, 0, 'fern') if c.is_air(0, 1, 0) and c.name(0, 0, 0) == 'grass_block' else None
    KEEP[z - 4 + 512:z + 5 + 512, x - 3 + 512:x + 4 + 512] = True
    for x, z, l, q in ((-349, 143, ['← 水街', '↑ 停雨机', '→ 种植园'], 0), (-350, -2, ['停雨机', '请勿催促'], 4), (-362, 73, ['方舟', '单身免进'], 12)):
        g = w.ground(x, z)
        if g > WATER and w.name(x, g, z) != 'water': w.is_air(x, g + 1, z) or w.set(x, g + 1, z, AIR); w.sign(x, g + 1, z, l, rot=q, wood='spruce', color='white'); KEEP[z + 512, x + 512] = True


# ------------------------------------------------------------------ houses: an outer wall, a painted lining inside it, so windows and doors are two deep
# Local frames: front looks south at z=0, y=0 is the floor block, things stand on y=1.
PAINT = {   # dado, rail, body (blotches of close tones), frieze, stain
    'aqua': ('dark_prismarine', 'stripped_birch_wood', ('stripped_warped_hyphae',) * 4, 'smooth_sandstone', 'stripped_warped_hyphae'),
    'rose': ('stripped_mangrove_wood', 'stripped_birch_wood', ('stripped_cherry_wood',) * 4, 'smooth_sandstone', 'pink_terracotta'),
    'cream': ('stripped_spruce_wood', 'stripped_dark_oak_wood', ('smooth_sandstone',) * 4, 'stripped_birch_wood', 'stripped_birch_wood'),
    'lime': ('cyan_terracotta', 'stripped_spruce_wood', ('smooth_quartz',) * 4, 'light_gray_terracotta', 'mushroom_stem'),
    'ochre': ('stripped_mangrove_wood', 'stripped_dark_oak_wood', ('yellow_terracotta',) * 4, 'stripped_birch_wood', 'stripped_jungle_wood'),
    'sky': ('stripped_warped_hyphae', 'smooth_quartz', ('clay',) * 4, 'smooth_quartz', 'smooth_stone'),
    'chapel': ('stripped_warped_hyphae', 'stripped_birch_wood', ('smooth_quartz', 'smooth_quartz', 'mushroom_stem', 'smooth_quartz'), 'stripped_warped_hyphae', 'mushroom_stem'),
    'olive': ('stripped_spruce_wood', 'stripped_birch_wood', ('lime_terracotta',) * 4, 'stripped_birch_wood', 'lime_terracotta'),
    'mauve': ('stripped_crimson_hyphae', 'stripped_birch_wood', ('magenta_terracotta',) * 4, 'white_terracotta', 'purple_terracotta'),
    'boards': ('spruce_planks', 'stripped_dark_oak_wood', ('acacia_log', 'acacia_log', 'acacia_log', 'pale_oak_log'), 'spruce_planks', 'pale_oak_log'),
    'white': ('green_terracotta', 'stripped_dark_oak_wood', ('pale_oak_planks', 'pale_oak_planks', 'birch_planks', 'pale_oak_planks'), 'pale_oak_planks', 'mushroom_stem'),
    'clay': ('packed_mud', 'stripped_spruce_wood', ('packed_mud', 'mud_bricks', 'packed_mud', 'packed_mud'), 'stripped_spruce_wood', 'muddy_mangrove_roots'),
    'plank': ('dark_oak_planks', 'stripped_dark_oak_wood', ('spruce_planks', 'spruce_planks', 'oak_planks', 'spruce_planks'), 'dark_oak_planks', 'mud_bricks'),
}
WET_ZINC = ['mossy', 'mossy', 'tuff_', 'andesite_', 'andesite_', 'andesite', 'andesite', 'exposed_copper']
RUST = ['weathered_copper', 'granite', 'exposed_copper', 'exposed_copper', 'exposed_copper', 'exposed_copper', 'granite', 'mossy']
OLD_THATCH = ['mud', 'spruce', 'mud', 'mossy', 'mud', 'spruce', 'dark_oak', 'mossy']


# what a water stain turns a colour into, one step browner or greyer
RUN = {'smooth_sandstone': 'stripped_oak_wood', 'stripped_birch_wood': 'stripped_oak_wood', 'white_terracotta': 'light_gray_terracotta', 'smooth_quartz': 'mushroom_stem', 'light_gray_terracotta': 'mushroom_stem', 'pale_oak_planks': 'birch_planks', 'bone_block': 'mushroom_stem',
       'stripped_warped_hyphae': 'dark_prismarine', 'stripped_cherry_wood': 'pink_terracotta', 'yellow_terracotta': 'stripped_jungle_wood', 'clay': 'smooth_stone', 'magenta_terracotta': 'purple_terracotta', 'spruce_planks': 'dark_oak_planks', 'dark_oak_planks': 'mud_bricks', 'stripped_spruce_wood': 'stripped_dark_oak_wood'}


def lining(c, x0, z0, x1, z1, y, h, paint, dado=1, wet=.3):
    """Painted inner face round the free cells x0..x1, z0..z1: dado, blotched body, frieze, damp rising from the floor and running down from the ceiling."""
    d, rail, body, fr, stain = PAINT[paint]; pts = []
    for x in range(x0 - 1, x1 + 2): pts += [(x, z0 - 1), (x, z1 + 1)]
    for z in range(z0, z1 + 1): pts += [(x0 - 1, z), (x1 + 1, z)]
    for x, z in pts:
        X, Y, Z = c.pt(x, y, z)
        up = float(_n(X, Z, 2.6, 951)); dn = float(_n(X, Z, 2.2, 952))
        for v in range(1, h + 1):
            t = float(A.noise(np.array(X, float), np.array(Y + v, float), np.array(Z, float), 3.1, 953))
            s = d if v <= dado else fr if v == h else body[min(int(t * len(body) * 1.15 - .2), len(body) - 1) if t > .17 else 0]
            if (v == dado + 1 and up < wet * .7 or v == dado + 2 and up < wet * .3): s = stain
            if v >= h - 1 and dn < wet * (.8 if v == h else .45): s = RUN.get(fr if v == h else s, s)
            c.set(x, y + v, z, S(s, axis='y') if s in ('acacia_log', 'pale_oak_log') else s)


def rails(c, x0, z0, x1, z1, y, h, paint, dado=1, crown=None, skirt=True):
    """Thin mouldings along the walls of a room (skirting, dado rail, crown), broken at doors and windows.  Call after the openings are cut."""
    crown = paint not in ('boards', 'clay', 'lime', 'plank') if crown is None else crown; r = PAINT[paint][1]; rows = ([(dado + 1 - .06, .1, .05)] if dado else []) + ([(1, .14, .05)] if skirt else []) + ([(h + 1 - .16, .16, .08)] if crown else [])
    for off, hh, t in rows:
        v = int(math.floor(off + .001))
        for side, n in (('n', x1 - x0 + 1), ('s', x1 - x0 + 1), ('w', z1 - z0 + 1), ('e', z1 - z0 + 1)):
            cell = {'n': lambda i: (x0 + i, z0 - 1), 's': lambda i: (x0 + i, z1 + 1), 'w': lambda i: (x0 - 1, z0 + i), 'e': lambda i: (x1 + 1, z0 + i)}[side]
            i = 0
            while i < n:
                if not bl_full(c, *_at(cell(i), y + v)): i += 1; continue
                j = i
                while j < n and bl_full(c, *_at(cell(j), y + v)): j += 1
                m, L = (i + j) / 2, j - i
                if side in 'ns': D(c, x0 + m, y + off, z0 + t / 2 if side == 'n' else z1 + 1 - t / 2, r, (L, hh, t), view=.45)
                else: D(c, x0 + t / 2 if side == 'w' else x1 + 1 - t / 2, y + off, z0 + m, r, (t, hh, L), view=.45)
                i = j


def _at(p, y): return p[0], y, p[1]


from .connect import _FULL                      # [state][side]: which faces are full squares


def bl_full(c, x, y, z): return bool(_FULL[c.get(x, y, z)].all())


def shell(c, x0, z0, x1, z1, y, h, style='clapboard', sch='gris', wear=.7, core='spruce_planks', floor='spruce_planks', plinth=1, posts=4, foot=None, **k):
    """Outer walls of a house round x0..x1, z0..z1 (the outermost blocks), floor layer y, h high; everything inside is solid until rooms are cut."""
    c.fill(x0, y, z0, x1, y, z1, floor); c.fill(x0 + 1, y + 1, z0 + 1, x1 - 1, y + h, z1 - 1, core)
    for a in ((x0, z0, x1, z0, 'n'), (x0, z1, x1, z1, 's'), (x0, z0, x0, z1, 'w'), (x1, z0, x1, z1, 'e')): A.wall(c, *a[:4], y + 1, h, style, sch, wear, a[4], plinth=plinth, posts=posts, **k)
    a, b = c.pt(x0, 0, z0), c.pt(x1, 0, z1); reserve(min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2]), 2)


def cut(c, x0, z0, x1, z1, y, h, paint, floor=None, dado=1, wet=.3):
    """One room inside a shell: free cells x0..x1, z0..z1."""
    lining(c, x0, z0, x1, z1, y, h, paint, dado, wet); c.clear(x0, y + 1, z0, x1, y + h, z1)
    if floor: floor(c, x0, z0, x1, z1, y) if callable(floor) else A.floor(c, x0, z0, x1, z1, y, floor) if floor in ('tablas', 'tablas_z', 'ladrillo', 'cemento', 'cemento_rojo', 'cocina', 'tierra', 'marmol') else c.fill(x0, y, z0, x1, y, z1, floor)


def wetfloor(slab='spruce_slab', other='mud_brick_slab', dry='spruce_planks'):
    """Floor one shin under water: bottom slabs with the water standing on them.  The floor layer must be the water layer."""
    def f(c, x0, z0, x1, z1, y):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                X, Y, Z = c.pt(x, y, z); c.set(x, y, z, S(other if float(_n(X, Z, 2.3, 961)) > .66 else slab, type='bottom', waterlogged=True))
    return f


WETTER = {'pale_oak_planks': ('birch_planks', 'oak_planks'), 'birch_planks': ('oak_planks', 'jungle_planks'), 'spruce_planks': ('spruce_planks', 'dark_oak_planks'), 'dark_oak_planks': ('dark_oak_planks', 'dark_oak_planks')}      # rim and heart of a stain


def ceiling(c, x0, z0, x1, z1, y, h, board='spruce_planks', beam='stripped_spruce_log', step=3, axis=None, stain=.12):
    """Board ceiling above y+h with beams hanging in the top cell, and a brown patch where the roof leaks."""
    c.fill(x0 - 1, y + h + 1, z0 - 1, x1 + 1, y + h + 1, z1 + 1, board)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            X, Y, Z = c.pt(x, y, z)
            q = float(_n(X, Z, 2.4, 971)) / (stain * 1.6 + 1e-6)
            if q < 1 and board in WETTER: c.set(x, y + h + 1, z, WETTER[board][int(q < .55)])
    axis = axis or ('z' if x1 - x0 >= z1 - z0 else 'x')
    for u in range((x0 if axis == 'z' else z0) + 1, (x1 if axis == 'z' else z1) + 1, step):
        if axis == 'z': D(c, u + .5, y + h + .74, (z0 + z1 + 1) / 2, beam, (.3, .26, z1 - z0 + 1), view=.6)
        else: D(c, (x0 + x1 + 1) / 2, y + h + .74, u + .5, beam, (x1 - x0 + 1, .26, .3), view=.6)


def side(c, x, y, z, s): return A.face(c, x, y, z, s)


def win(c, x, y, z, s, w=1, h=2, sch='gris', open=True, pane=None, lamp=None, things=(), sill='stairs', hood=True, flowers=None):
    """Window in the outer wall cell (x, z), looking s: shutters outside, a niche two deep inside; lamp / things stand in the niche."""
    f = side(c, x, y, z, s); f.clear(0, 0, -1, w - 1, h - 1, -1); A.window_shutters(f, w, h, sch, open, sill, pane, hood, flowers)
    if lamp: f.set(lamp[1] if isinstance(lamp, tuple) else w // 2, 0, -1, lamp[0] if isinstance(lamp, tuple) else lamp)
    for i, (n, sc) in enumerate(things): put(f, (i + .5) * w / len(things), 0, -.5, n, scale=sc)
    return f


def entry(c, x, y, z, s, w=1, h=3, sch='gris', open=False, top='lattice', hood='slab', step=False, depth=1, **k):
    """Front door in the outer wall cell (x, z), looking s, cut through the lining as well."""
    f = side(c, x, y, z, s); f.clear(0, 0, -depth, w - 1, h - 1, -1); A.door(f, w, h, sch, top, hood, step, open, **k); return f


def gap(c, x0, z0, x1, z1, y, h=2, lintel='stripped_dark_oak_log', floor=None, door=None, facing='north', hinge='left', open=True):
    """Doorway through inner walls: the cells x0..x1, z0..z1 opened h high, with a beam over them and optionally a door leaf in the first cell."""
    c.clear(x0, y + 1, z0, x1, y + h, z1)
    ax = 'x' if facing in ('north', 'south') else 'z'
    c.fill(x0, y + h + 1, z0, x1, y + h + 1, z1, S(lintel, axis=ax))
    if floor: c.fill(x0, y, z0, x1, y, z1, floor)
    if door: c.door(x0, y + 1, z0, facing, door, hinge, open)


def mould(c, x0, z0, x1, z1, y, h, amount=.3, saffron=0.):
    """What grows on the walls of a room in the wet years: grey-green lichen in the damp corners, saffron crusts where cloth or iron is near.  Call when the room is furnished."""
    r = c.w.rng
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for d, (dx, dz) in VEC.items():
                if x0 <= x + dx <= x1 and z0 <= z + dz <= z1: continue
                X, _, Z = c.pt(x, 0, z); q = float(_n(X, Z, 2.1, 991)); u = float(_n(X, Z, 1.9, 994))
                for v in (1, 2, h - 1, h):
                    if not c.is_air(x, y + v, z) or not bl_full(c, x + dx, y + v, z + dz): continue
                    if (q if v < 3 else u) < amount * (1. if v in (1, h) else .55): c.set(x, y + v, z, S('resin_clump' if r.random() < saffron else 'glow_lichen', **{d: True}))


ALGAE = ('mossy_cobblestone', 'moss_block', 'green_terracotta', 'moss_block', 'mossy_stone_bricks')


def soak(c, x0, z0, x1, z1, wl, amount=.7, vines=.25, top=3):
    """Green line on the outer walls round a house: local y of the water line wl; algae below, moss creeping up, vines from the eaves."""
    ring = [(x, z, d) for x in range(x0, x1 + 1) for z, d in ((z0, 'n'), (z1, 's'))] + [(x, z, d) for z in range(z0 + 1, z1) for x, d in ((x0, 'w'), (x1, 'e'))]
    for x, z, d in ring:
        X, _, Z = c.pt(x, 0, z); q = float(_n(X, Z, 2.4, 981)); r = float(_n(X, Z, 1.1, 982))
        for v in range(-2, top + 1):
            p = amount * (1.25 if v <= 0 else .72 - .24 * v)
            if q * .7 + r * .3 < p and bl_full(c, x, wl + v, z): c.set(x, wl + v, z, ALGAE[int(r * 4.99)])
    if vines:
        for d, b in (('s', (x0, z1 + 1, x1, z1 + 1)), ('n', (x0, z0 - 1, x1, z0 - 1)), ('w', (x0 - 1, z0, x0 - 1, z1)), ('e', (x1 + 1, z0, x1 + 1, z1))):
            at = {'s': 'north', 'n': 'south', 'w': 'east', 'e': 'west'}[d]
            for x in range(b[0], b[2] + 1):
                for z in range(b[1], b[3] + 1):
                    X, _, Z = c.pt(x, 0, z)
                    if float(_n(X, Z, 1.6, 983)) > vines: continue
                    dx, dz = VEC[at]; t = next((v for v in range(9, 1, -1) if c.is_air(x, wl + v, z) and bl_full(c, x + dx, wl + v, z + dz)), None)
                    if t is None: continue
                    for v in range(t, max(1, t - 2 - int(c.w.rng.integers(4))), -1):
                        if c.is_air(x, wl + v, z) and bl_full(c, x + dx, wl + v, z + dz): c.set(x, wl + v, z, S('vine', **{at: True}))
                        else: break


def piles(c, x0, z0, x1, z1, y=-1, step=4, state='spruce_log', deck=True):
    """Stilts from the floor down to the ground (or lake bed) under a house."""
    for x in sorted({*range(x0, x1 + 1, step), x1}):
        for z in sorted({*range(z0, z1 + 1, step), z1}):
            for v in range(y, y - 12, -1):
                n = c.name(x, v, z)
                if n not in ('water', 'air', 'lily_pad'): break
                c.set(x, v, z, state)


def pail(c, x, y, z, s=.42, kind=None):
    """Vessel under a leak: a pail or a basin, full."""
    P(c, x, y, z, kind or ('rain_pail', 'rain_pail', 'rain_basin')[int(abs(x * 7 + z * 3)) % 3], s + .04, float(c.w.rng.uniform(0, 360)), vr=.45)


def leak(c, x, z, y0, y1, vessel='pail', every=16):
    """A leak in the ceiling at height y1 dripping into something on height y0."""
    drip(c, x, y1 - .05, z, every)
    if vessel == 'pail': pail(c, x, y0, z)
    elif vessel: put(c, x, y0, z, vessel)


def stack(c, x, y, z, h, state='bricks', s=.26, yaw=0):
    """Little pile of bricks, h high, under one foot of a piece of furniture."""
    D(c, x, y, z, state, (s, h, s), yaw)


def full(c, x0, z0, x1, z1, y, state='bricks'):
    """Bricks laid in a flooded floor (layer y), so that furniture stands just above the water."""
    c.fill(x0, y, z0, x1, y, z1, state)


def note(c, x, y, z, text, yaw=0, scale=.5, color='#e8e2d0', **k): c.text(x, y, z, text, scale, yaw, color=color, extra='{view_range:.35f}', **k)


def fish(c, x, y, z, yaw=None, kind=None, s=.3, swim=True):
    r = c.w.rng; kind = kind or ('fish_tropical', 'fish_tropical_red', 'fish_tropical_blue')[int(r.integers(3))]; yaw = float(r.uniform(-180, 180)) if yaw is None else yaw
    c.prop(x, y, z, kind, s * float(r.uniform(.8, 1.35)), yaw, extra='{Tags:["mac_swim"],teleport_duration:2}' if swim else '{}')


BOOK = '{id:"minecraft:book",count:1}'


# ------------------------------------------------------------------ N3: the air is so wet that fish swim through the rooms
def weed(c, x, y, z, n, s=.8):
    """Water weed growing out of the floor boards into the air."""
    for i in range(n): D(c, x, y + i * s, z, 'kelp_plant' if i < n - 1 else 'kelp', (s, s, s), yaw=float(c.w.rng.uniform(0, 90)), view=.6)


def fish_house(w):
    c = w.frame(-409, 63, 143); n = c.frame(0, 0, -1); h = 4; r = w.rng                          # n: everything on the back wall
    piles(c, -9, -12, 9, 0); shell(c, -9, -12, 9, 0, 0, h, 'clapboard', 'turquesa', .75)
    cut(c, 3, -5, 7, -2, 0, h, 'rose', 'tablas', wet=.3); cut(n, 3, -9, 7, -7, 0, h, 'lime', 'cocina', wet=.4)
    cut(c, -7, -10, 0, -2, 0, h, 'aqua', wet=.4); F.tiles(c, -7, -10, 0, -2, 0, 'blue', 'dark_prismarine')
    for a in ((-7, -10, 0, -2), (3, -5, 7, -2), (3, -10, 7, -8)): ceiling(c, *a, 0, h, 'pale_oak_planks' if a[0] < 0 else 'spruce_planks', 'stripped_dark_oak_log')
    f = entry(c, -4, 1, 0, 's', 2, 3, 'turquesa', open=True, top='glass', glass='light_blue_stained_glass_pane')
    win(n, -3, 1, -11, 'n', 3, 3, 'turquesa', True, sill='stairs')                                       # out they go
    win(c, 5, 2, 0, 's', 2, 2, 'turquesa', 'half', lamp=('lantern', 0), things=()); c.set(5, 2, -1, 'sea_pickle[pickles=2,waterlogged=false]')
    win(c, -9, 2, -7, 'w', 2, 2, 'turquesa', True, 'light_blue_stained_glass_pane'); c.set(-8, 2, -7, 'lantern')
    win(n, 9, 2, -8, 'e', 1, 2, 'turquesa', True); gap(c, 1, -3, 2, -3, 0, 2, 'stripped_warped_stem', facing='east'); gap(c, 4, -7, 4, -6, 0, 2)
    ro = A.roof(c, [(-10, -13, 10, 1)], h + 1, WET_ZINC, .5, ridge=None, wear=.7, gables='ew', eave='spruce')
    for s, l in (('w', -9), ('e', 9)): A.roof_gables(c, ro, s, l, -12, 0, h + 1, 'acacia_log')
    soak(c, -9, -12, 9, 0, 0, .55, .3); c.sign(-2, 2, 1, ['随手关门', '鱼会跑'], facing='south', wood='warped', color='white')
    y = 1
    # parlour
    F.rug(c, -6, -7, -2, -4, y, 'blue'); F.sofa(c, -7, y, -5, 'east', 3, 'cyan'); people.put(c, -6.35, y + .5, -4.4, 'townswoman_a', yaw=-80, sit=True, hand='{id:"minecraft:string",count:1}')
    F.clock(n, 0, y, -9, 'south', 'case'); F.bookcase(n, -6, y, -9, 'south', 2, 3, gaps=.6); F.sideboard(c, 0, y, -6, 'west', 'dark_oak', 3)
    F.table_round(c, -1, y, -3, cloth='white'); F.chair(c, 0, y, -3, 'west', 'cane'); F.chair(c, -1, y, -2, 'north', 'cane')
    put(c, -.62, y + .96, -2.4, 'plate_setting', 90, .34); put(c, -.4, y + .96, -2.75, 'coffee_cup'); D(c, -.75, y + .96, -2.72, 'cake[bites=3]', .28)
    F.chandelier(c, -4, y + 3, -6, 'crystal', 0); F.pictures(c, -7, y + 2, -4, 'east', 'modest')
    F.side_table(c, -7, y, -2, 'east', thing=None)                                                       # the tank: glass outside, a dry bird inside
    D(c, -6.5, y + .95, -1.5, 'glass', (.74, .62, .74)); D(c, -6.5, y + .96, -1.5, 'sand', (.66, .08, .66)); D(c, -6.5, y + 1.57, -1.5, 'waxed_copper_block', (.78, .05, .78))
    c.animal(-6.5, y + 1.05, -1.5, 'parrot', yaw=-60, extra='{Variant:3,Silent:1b,Invulnerable:1b,attributes:[{id:"minecraft:scale",base:.42d}]}'); c.sign(-7, 3, -2, ['缸里养鸟', '水别加满'], facing='east', wood='warped', color='white')
    for x, z, k in ((-5.2, -8.4, 3), (-6.2, -2.6, 2), (-1.3, -9.3, 4), (.55, -4.2, 2), (-2.2, -9.6, 2)): weed(c, x, y, z, k, .85)
    for x, yy, z, s, k in ((-6.4, y + 1.02, -3.1, 'fire_coral_fan', .5), (.6, y + 1.1, -4.6, 'brain_coral', .34), (.5, y + 1.08, -6.7, 'horn_coral', .3), (-5.5, y + 3.02, -8.5, 'tube_coral_fan', .6), (-6.4, y + 3.0, -8.4, 'bubble_coral', .5)): D(c, x, yy, z, s, k)
    for x, z, k in ((-4.7, -3.1, 'nautilus_shell'), (-1.7, -6.1, 'nautilus_shell'), (-2.4, -2.4, 'turtle_scute')): c.item_display(x, y + .04, z, k, .35, yaw=float(r.uniform(0, 360)), pitch=-90, extra='{view_range:.4f}')
    put(c, -4.9, y + 1.1, -1.35, 'umbrella', 20, .42, pitch=180); F.hat_stand(c, -6, y, -2, hat='hat_vueltiao')
    put(c, .5, y + .45, -8.0, 'umbrella_closed', 0, .4, pitch=12)
    for x, yy, z in ((-3.4, 2.9, 1.2), (-3, 2.3, -1.6), (-3.7, 3.3, -3.6), (-4.9, 2.6, -5.2), (-2.6, 2.2, -5.6), (-5.6, 3.5, -6.6), (-1.6, 3.3, -7.2), (-3.4, 2.7, -8.2), (-4, 2.2, -10.6), (-4.6, 3.0, -12.8), (-.6, 2.7, -4.8)): fish(c, x, yy, z)
    fish(c, -1.5, 2.35, -2.6, kind='fish_tropical_red', s=.24)
    for i in range(15):                                                                  # the shoal: a ribbon of small ones that knows the way
        t = i / 14; z = 2.4 - 14.6 * t; x = -3.2 + 1.5 * math.sin(t * 5.2); fish(c, x, y + 1.75 + .55 * math.sin(t * 6.5) + .16 * (i % 3), z + .15 * (i % 2), s=.15 + .05 * (i % 3), swim=False, yaw=180 + 26 * math.cos(t * 5.2))
    mould(c, -7, -10, 0, -2, 0, h, .22); mould(c, 3, -5, 7, -2, 0, h, .2)
    # bedroom: one of them got in under the net
    F.bed_net(c, 5, y, -5, 'south', color='white', blanket='light_blue'); F.side_table(c, 7, y, -5, 'south', thing='oil_lamp'); light(c, 7, y + 2, -5, 9); F.washbasin(c, 7, y, -3, 'west'); F.trunk(c, 3, y, -2, 'east', items=['{Slot:4b,id:"minecraft:tropical_fish",count:1}', '{Slot:11b,id:"minecraft:leather_boots",count:1}'])
    fish(c, 6, 2.55, -3.9, s=.2, swim=False, yaw=70); fish(c, 4.4, 3.4, -2.6); F.rug(c, 4, -3, 6, -2, y, 'straw', 'stripes'); F.crucifix(c, 3, y + 1, -5, 'south'); put(c, 3.5, y, -2.7, 'chamberpot'); weed(c, 7.5, y, -2.2, 2, .7)
    c.sign(3, 3, -4, ['蚊帐里那条', '是自己进去的'], facing='east', wood='warped', color='white')
    # kitchen: dinner came by itself
    F.hearth(n, 5, y, -9, 'south'); F.water_jars(n, 3, y, -9, 'south'); F.shelf_row(n, 7, y + 1, -8, 'west', 1, 2, 'spruce', ('bowl', 'cod', 'honey_bottle', 'dried_kelp')); F.table(n, 7, y, -7, 'west', 1, 1); put(n, 7.5, y + 1.05, -6.5, 'soup_tureen')
    put(n, 4.4, y + 3.96, -7.2, 'fish_string', 0, .6, on='ceiling'); fish(n, 5.4, 3.1, -7.6, s=.24); light(n, 4, 4, -8, 9); n.sign(3, 3, -7, ['菜单：看运气', '自己来的先吃'], facing='east', wood='warped', color='white')
    P(n, 6.2, y, -7.5, 'vil_fish_trap', 1.0, 70); n.sign(6, 3, -7, ['退休的鱼笼'], facing='north', wood='warped', color='white'); hung(n, 3.6, 2.5, -9, 'south', 'house_garlic', .6); mould(n, 3, -9, 7, -7, 0, h, .3)
    for a in ((-7, -10, 0, -2, 'aqua'), (3, -5, 7, -2, 'rose'), (3, -10, 7, -8, 'lime')): rails(c, *a[:4], 0, h, a[4])
    for x, z in ((-6, -8), (-1, -3), (-4, -4), (4, -3), (6, -3)): light(c, x, 4, z, 8)
    for x, yy, z in ((-4, 1.3, -5), (-1.4, 1.4, -7), (4.6, 1.3, -3.6)): c.emit(x, yy, z, 'bubble_pop', (1.4, 1., 1.4), .02, 2, 7, 18)
    c.emit(-3.5, 3.6, -5, 'falling_water', (2.4, .1, 2.6), 0, 1, 9, 18); c.sound_spot(-3.5, 2, -5, 'place.river', 600, 7, .35)
    # outside: fish on their way in
    for x, yy, z, s in ((-4.6, 2.2, 3.4, .3), (-1.8, 2.9, 5.2, .34), (-3.2, 1.9, 6.6, .3), (-6.2, 3.3, 7.8, .36), (-.4, 3.8, 9.4, .32), (-3.9, 4.6, 11.2, .3), (-5.6, 3.6, -14.4, .3), (-3.2, 4.4, -16.4, .34), (-6.8, 5.4, -18.2, .3)): fish(c, x, yy, z, s=s)
    for i in range(14):                                                                  # and the queue: out of the canal, over the boards, up to the door
        t = i / 13; fish(c, 4.6 - 7.4 * t + .3 * math.sin(i * 2.1), .55 + 1.9 * t ** .7 + .22 * (i % 3), 9.2 - 8.2 * t + .4 * math.cos(i * 1.7), s=.2 + .06 * (i % 4), swim=False, yaw=138 + 22 * math.sin(i))
    w.mark('fish_house', -409.5, 63.5, 153.6, yaw=178, pitch=2, title='有鱼的房子', line='屋里比河里还湿。鱼住得很惯。')


def scatter(c, x0, z0, x1, z1, y, things, n, size=.32, flat=True):
    """Small things lying about on a floor or table: item ids, laid flat, turned any way."""
    r = c.w.rng
    for _ in range(n):
        t = things[int(r.integers(len(things)))]; c.item_display(float(r.uniform(x0, x1)), y + .02, float(r.uniform(z0, z1)), t, size, yaw=float(r.uniform(0, 360)), pitch=-90 if flat else 0, extra='{view_range:.35f}')


def shards(c, x, y, z, n=14, r_=1.1):
    """Broken china."""
    r = c.w.rng
    for _ in range(n):
        a, d = r.uniform(0, 6.28), r_ * r.random() ** .6; k = float(r.uniform(.06, .17))
        D(c, x + d * math.cos(a), y, z + d * math.sin(a), ('white_glazed_terracotta', 'smooth_quartz', 'blue_glazed_terracotta', 'smooth_quartz')[int(r.integers(4))], (k, .025, k * .8), float(r.uniform(0, 90)), pitch=float(r.uniform(-12, 12)), view=.3)


# ------------------------------------------------------------------ N1: Aureliano Segundo mends everything in the house
def repair_house(w):
    c = w.frame(-379, 63, 143); n = c.frame(0, 0, -1); h = 4; y = 1; r = w.rng; sch = 'ocre'
    piles(c, -9, -17, 9, 0); c.fill(-9, 0, -2, 9, 0, 0, 'spruce_planks')
    shell(c, -9, -17, 9, -3, 0, h, 'cal', sch, .8, plinth=2)
    A7, B, C, E = (-7, -9, 1, -5), (4, -9, 7, -5), (-7, -14, -1, -11), (2, -14, 7, -11)
    cut(n, *C, 0, h, 'lime', 'cocina', wet=.45); cut(n, *E, 0, h, 'mauve', 'tablas', wet=.45); cut(c, *B, 0, h, 'sky', 'tablas_z', wet=.35); cut(c, *A7, 0, h, 'ochre', 'cemento_rojo', wet=.4)
    for q, a, b in ((c, A7, 'spruce_planks'), (c, B, 'birch_planks'), (n, C, 'dark_oak_planks'), (n, E, 'spruce_planks')): ceiling(q, *a, 0, h, b, 'stripped_dark_oak_log', stain=.2)
    entry(c, -3, 1, -3, 's', 2, 3, sch, open=True, top='lattice'); gap(c, 2, -7, 3, -7, 0, 2, facing='east', door='mangrove_door', open=True); gap(c, -4, -11, -4, -10, 0, 2, facing='north', door='mangrove_door', open=True)
    gap(n, 0, -13, 1, -13, 0, 2, facing='east')
    win(c, 5, 2, -3, 's', 2, 2, sch, True, lamp='lantern', things=()); win(c, -7, 2, -3, 's', 2, 2, sch, 'half', lamp='lantern'); win(n, -9, 2, -13, 'w', 2, 2, sch, True); win(c, 9, 2, -7, 'e', 2, 2, sch, True); win(n, 5, 2, -16, 'n', 2, 2, sch, 'half')
    ro = A.roof(c, [(-10, -18, 10, 1)], h + 1, 'teja_vieja', .5, wear=.7, gables='ew', eave=None)
    for s, l in (('w', -9), ('e', 9)): A.roof_gables(c, ro, s, l, -17, -3, h + 1, 'mud_bricks')
    for x in (-9, -5, 0, 4, 9): c.fill(x, 1, 0, x, h, 0, 'spruce_fence'); c.set(x, 0, 0, 'stripped_spruce_log')
    c.fill(-9, h + 1, 0, 9, h + 1, 0, S('stripped_spruce_log', axis='x')); c.fill(-8, 1, 0, -6, 1, 0, 'spruce_fence'); c.fill(5, 1, 0, 8, 1, 0, 'spruce_fence')
    # a tin sheet patches the roof, moss does the rest
    c.w.replace(-389, 66, 125, -369, 76, 145, ['mud_brick_slab'], 'mossy_cobblestone_slab', .22); soak(c, -9, -17, 9, -3, 0, .5, .22)
    # porch: he broke the china after a whole day of complaints, piece by piece, and has not swept it up
    F.bench(c, 7, y, -1, 'south', 2, 'settle'); F.barrels(c, -8, y, -2, 'south', 2, 1); shards(c, 1.6, y, -.6, 22, 1.3); shards(c, .2, y, -1.8, 8, .6); put(c, -5.4, y, -1.2, 'umbrella_closed', 20, pitch=14); c.set(3, 1, -2, 'potted_fern'); c.set(4, 1, -1, 'potted_dead_bush')
    c.sign(0, 2, -2, ['听她说了一天', '砸了一套瓷器', '现在很安静'], facing='south', wood='mangrove', color='white'); F.tool_rack(c, 7, y + 1, -2, 'south', 2); F.sack(c, -6.4, y, -.4, 'coal', .8)
    pail(c, 5.4, y, -.6, .5); drip(c, 5.4, 4.9, -.6)
    # workshop: clocks, a pump in pieces, a door on trestles, hinges by the dozen
    F.workbench(c, -7, y, -7, 'east', 3); F.table(c, -2, y, -7, 'south', 3, 1, 'spruce', 'trestle')
    P(c, -2.55, y + 1.05, -6.55, 'toolbox', .7, 12); P(c, -1.35, y + 1.05, -6.45, 'across_gears', .62, 40); P(c, -.35, y + 1.05, -6.5, 'vil_clock_open', .55, -10); P(c, -4.5, y, -8.35, 'rain_pump', 1.7, 10); hung(c, .1, 2.05, -4, 'north', 'rain_hinges', 1.9)
    scatter(c, -3, -6.9, 0, -6.1, y + 1.05, ['iron_nugget', 'copper_nugget', 'flint_and_steel', 'iron_nugget', 'clock'], 9, .24)
    people.put(c, -1.3, y, -5.3, 'aureliano_segundo', yaw=170, hand='wrench')
    for x in (-6.3, -5.1): D(c, x + .5, y, -4.55, 'spruce_fence', (.6, .8, .5))                                     # trestles under the door he is hanging again
    D(c, -5.75, y + .8, -4.5, 'mangrove_trapdoor[half=bottom]', (1.1, .5, .9)); D(c, -4.7, y + .8, -4.5, 'mangrove_trapdoor[half=bottom]', (1., .5, .9)); D(c, -5.2, y + .9, -4.7, 'gold_block', (.12, .02, .2), 20); D(c, -4.6, y + .9, -4.3, 'gold_block', (.12, .02, .2), 60); c.item_display(-5.6, y + .93, -4.4, 'iron_axe', .45, yaw=40, pitch=-90, extra='{view_range:.4f}')
    for x, yy, k in ((-6, 3, 'wall'), (-2, 3, 'cuckoo'), (0, 3, 'wall'), (1, 3, 'cuckoo')): F.clock(c, x, yy, -9, 'south', k)
    F.clock(c, -7, y, -9, 'east', 'case'); F.clock(c, -1, y, -9, 'south', 'case'); put(c, -5.4, y + 2.1, -8.7, 'wall_clock', 0, .5, on='wall'); F.table_round(c, 0, y, -9, cloth='brown'); put(c, .5, y + .96, -8.5, 'clock_dancing', 0, .22); put(c, .2, y + .96, -8.2, 'oil_lamp', 0, .3)
    for x, z in ((-3, -8), (-6, -6), (0, -6)): light(c, x, 4, z, 9)
    c.sign(-3, 3, -9, ['十一座钟修好了', '走得都对', '说的不一样'], facing='south', wood='mangrove', color='white'); c.sign(1, 2, -5, ['修好：全部', '还漏：全部'], facing='west', wood='mangrove', color='white')
    put(c, 1.45, y, -5.2, 'sewing_machine', 90); F.chandelier(c, -3, y + 3, -7, 'wheel', 0)
    leak(c, -3.6, -8.2, y, 5); leak(c, .6, -7.4, y, 5, 'chamberpot', 22); mould(c, *A7, 0, h, .3)
    c.chest(-7, y, -5, 'east', ['{Slot:%db,id:"minecraft:%s",count:%d}' % (i, n, k) for i, (n, k) in enumerate((('iron_nugget', 40), ('clock', 3), ('iron_door', 2), ('shears', 1), ('tripwire_hook', 12), ('honeycomb', 5)))])
    # children's room: he explains the English encyclopaedia from its pictures
    F.bookcase(c, 6, y, -9, 'south', 3, 3, gaps=.35); F.rug(c, 4, -8, 6, -6, y, 'rose'); c.lectern(4, y, -5, 'north', '英文百科全书 第四卷', '念的人：奥雷里亚诺第二', ['图一。\n这是一位将军。\n他打了三十二次仗，都输了。\n\n（书上写的什么，不认识。）', '图二。\n这是将军的马。\n它不认识将军。', '图三。\n这是一只鸟，住在没有雨的地方。\n\n孩子们问：没有雨的地方在哪儿？\n\n他翻到下一页。'])
    people.put(c, 5.6, y - .06, -7.6, 'child_girl', yaw=200, sit=True); people.put(c, 6.5, y - .06, -6.4, 'child_boy', yaw=110, sit=True)
    P(c, 5.5, y + .06, -6.5, 'rain_book', 1.15, 160); P(c, 4.7, y + .06, -7.5, 'house_school_things', .7, 30); mould(c, *B, 0, h, .28); put(c, 7.35, y, -5.4, 'toy_monkey_drum', 150); put(c, 4.6, y, -8.5, 'book_stack', 40); F.globe(c, 7.4, y, -7.9, .5); F.blackboard(c, 7, y, -7, 'west', 2, ('雨 雨 雨', '雨 雨 鱼'), stand=False)
    put(c, 5.4, 4.6, -7, 'aeroplane_toy', 120, .28); c.painting(4, 3, -9, 'south', 'macondo:flat_earth_orange'); light(c, 5, 4, -7, 11); leak(c, 6.6, -5.4, y, 5)
    note(c, 3.98 + .06, 3.2, -6.3, '图上的狮子\n说它不会游泳', -90, .42, '#4a3a2a')
    # dining corner and kitchen: silver laid for a dinner nobody has cooked
    F.table(n, -5, y, -12, 'south', 3, 1, 'dark_oak', 'cloth', 'white'); put(n, -4.5, y + 1.08, -11.5, 'candelabra'); light(n, -5, y + 2, -12, 11); put(n, -5.6, y + 1.08, -11.4, 'plate_setting', 90, .42); put(n, -3.4, y + 1.08, -11.5, 'plate_setting', -90, .42)
    F.chair(n, -7, y, -12, 'east', 'velvet', seat='red'); F.chair(n, -3, y, -12, 'west', 'velvet', seat='red'); people.put(n, -6.3, y + .52, -11.5, 'fernanda', yaw=-90, sit=True)
    F.hearth(n, -3, y, -14, 'south'); F.shelf_row(n, -6, y + 1, -14, 'south', 2, 2, 'spruce', ('bowl', 'flower_pot', 'bowl'), .35); F.washbasin(n, -1, y, -11, 'west'); F.sacks(n, -6, y, -14, 'south', 2, ('closed', 'beans')); n.item_display(-5.6, y + 1.14, -11.45, 'beetroot', .28, pitch=-90, extra='{view_range:.4f}')
    leak(n, -4.6, -12.7, y, 5, 'soup_tureen'); leak(n, -1.5, -13.3, y, 5); n.sign(-1, 3, -12, ['今晚：一根', '海芋，分六份', '银刀伺候'], facing='west', wood='mangrove', color='white'); n.painting(-7, 3, -11, 'east', 'macondo:fernanda_arms')
    hung(n, -2.2, 1.95, -10, 'north', 'house_hooks_aprons', 1.1); hung(n, -6.1, 2.1, -10, 'north', 'house_small_frames_1', .95); P(n, -5.5, y + 2.98, -13.6, 'vil_herbs', .8, 0, hang=False); mould(n, *C, 0, h, .4)
    # bedroom: an umbrella over the bed, the accordion resting
    F.bed_canopy(n, 4, y, -14, 'south', color='white', blanket='purple', drape='white')
    for x, z in ((4.3, -13.7), (5.7, -13.7), (4.3, -12.4), (5.7, -12.4)): stack(n, x, y, z, .12)
    F.wardrobe(n, 7, y, -12, 'west'); F.side_table(n, 2, y, -14, 'south', thing='oil_lamp'); light(n, 2, y + 2, -14, 11); put(n, 5, y + 1.0, -12.9, 'accordion', 25); put(n, 3.4, y, -11.6, 'umbrella', 10, .5, pitch=180); F.rug(n, 3, -12, 6, -11, y, 'persian'); leak(n, 6.4, -13.5, y, 5, 'chamberpot'); D(n, 6.5, y + 2.7, -11.4, 'resin_clump[down=true]', (.6, .5, .5))
    hung(n, 3.6, 2.0, -10, 'north', 'photos_a', 1.35); mould(n, *E, 0, h, .35)
    for q, a, p in ((c, A7, 'ochre'), (c, B, 'sky'), (n, C, 'lime'), (n, E, 'mauve')): rails(q, *a, 0, h, p)
    c.sound_spot(-2, 2, -7, 'event.goldsmith', 420, 12, .5); c.click(-2, y + 2, -8.6, 'mac_clocks', 5, 1.6)


# ------------------------------------------------------------------ N2: umbrellas, new and mended
UMBS = ('rain_umb_red', 'rain_umb_yellow', 'rain_umb_sky', 'rain_umb_orange', 'rain_umb_leaf', 'rain_umb_candy', 'rain_umb_blue', 'rain_umb_pink')


def umbrella_shop(w):
    c = w.frame(-394, 63, 143); y = 1; sch = 'verdemar'; r = w.rng
    piles(c, -4, -12, 4, 0); shell(c, -4, -12, 4, 0, 0, 9, 'clapboard', sch, .7)
    G, U = (-2, -10, 2, -2), (-2, -10, 2, -2)
    cut(c, *G, 0, 4, 'cream', 'tablas', wet=.3); cut(c, *U, 5, 4, 'olive', 'tablas_z', wet=.3); c.fill(-3, 5, -11, 3, 5, -1, 'spruce_planks'); A.floor(c, -2, -10, 2, -2, 5, 'tablas_z')
    for i in range(5): c.set(-2, 1 + i, -4 - i, S('spruce_stairs', facing='north')); i and c.fill(-2, 1, -4 - i, -2, i, -4 - i, 'spruce_planks')
    c.clear(-2, 5, -7, -2, 5, -5); c.fill(-1, 6, -7, -1, 6, -5, 'spruce_fence'); c.set(-2, 6, -4, 'spruce_fence')
    entry(c, 1, 1, 0, 's', 1, 3, sch, open=True, top='glass', glass='lime_stained_glass_pane'); win(c, -2, 2, 0, 's', 2, 2, sch, True, lamp='lantern')
    win(c, -1, 7, 0, 's', 3, 2, sch, True, lamp=('lantern', 2), flowers=None); win(c, 4, 7, -5, 'e', 1, 2, sch, True); win(c, -4, 7, -9, 'w', 1, 2, sch, 'half', lamp='lantern'); win(c, 4, 2, -7, 'e', 1, 2, sch, True)
    ro = A.roof(c, [(-5, -13, 5, 1)], 10, RUST, 1, ridge=None, wear=.7, gables='ns', eave='spruce')
    for s, l in (('s', 0), ('n', -12)): A.roof_gables(c, ro, s, l, -4, 4, 10, 'waxed_oxidized_cut_copper')
    ceiling(c, *U, 5, 4, 'birch_planks', 'stripped_dark_oak_log', stain=.2); c.clear(1, 10, -7, 1, 10, -7)
    A.window_round(A.face(c, -1, 10, 0, 's'), sch); soak(c, -4, -12, 4, 0, 0, .55, .3, top=5)
    # shop sign: the biggest umbrella of the house
    c.fill(-3, 5, 1, -3, 5, 2, S('spruce_fence')); P(c, -2.5, 3.1, 2.5, 'rain_umb_candy', 2.1, 0, vr=1.); c.sign(3, 2, 1, ['修伞  卖伞', '天晴关门'], facing='south', wood='warped', color='white', glow=True)
    # an umbrella mends the roof
    c.clear(1, 13, -7, 1, 14, -7); c.clear(1, 11, -7, 1, 12, -7); P(c, 1.5, 13.0, -6.5, 'rain_umb_red', 1.75, 0, vr=1.)
    # shop
    F.counter(c, 1, y, -5, 'south', 3, 'dark_oak', glass=(0,)); people.put(c, 1.6, y, -6.6, 'arab_merchant', yaw=10); F.cash_register(c, 2.4, y + 1.1, -4.5, 'south', .6)
    F.shelf_row(c, 1, y + 1, -10, 'south', 4, 2, 'dark_oak', ('leather', 'black_dye', 'string', 'stick', 'phantom_membrane', 'honeycomb'), .9); F.barrels(c, 1, y, -10, 'south', 2, 1)
    for i, (x, z, s, yy) in enumerate(((-1.1, -2.7, .5, 3.0), (.4, -3.2, .42, 3.4), (1.7, -3.1, .55, 2.9), (-.6, -4.6, .46, 3.3), (1.0, -5.6, .5, 3.35), (2.1, -6.6, .4, 3.1), (-.2, -6.6, .52, 3.2), (.9, -8.0, .48, 3.25), (-.6, -8.6, .42, 3.45))): P(c, x, yy, z, UMBS[i % len(UMBS)] if i != 4 else 'umbrella', 2.1 * s, float(r.uniform(0, 90)), pitch=float(r.uniform(-9, 9)))
    c.set(2, y, -2, S('barrel', facing='up'))
    for i in range(6): put(c, 2.5 + .22 * math.cos(i), y + .75, -1.5 + .22 * math.sin(i), 'umbrella_closed', i * 60, .42, pitch=float(r.uniform(-7, 7)))
    for i in range(5): put(c, 2.86, y + 1.4, -7.6 - i * .42, 'umbrella_closed', 90, .4)
    F.table(c, -1, y, -9, 'south', 1, 2, 'spruce', 'trestle'); P(c, -.5, y + 1.05, -8.2, 'rain_umb_blue', .9, 30, pitch=165); scatter(c, -1, -9, 0, -8, y + 1.05, ['stick', 'string', 'shears', 'iron_nugget'], 6, .3); scatter(c, -.9, -4, 1.8, -2, y, ['stick', 'black_dye', 'string', 'leather'], 9, .28)
    c.sign(2, 3, -4, ['第四年起', '每人限修一把'], facing='west', wood='warped', color='white'); F.rug(c, -1, -3, 0, -2, y, 'green', 'stripes'); light(c, 0, 4, -4, 9); light(c, 0, 4, -8, 10); F.wall_lamp(c, 2, y + 2, -9, 'west', 'oil')
    # upstairs
    y = 6
    F.bed_simple(c, 2, y, -10, 'south', 'white', 'green'); F.side_table(c, 1, y, -10, 'south', thing='oil_lamp'); light(c, 1, y + 2, -10, 11); F.desk(c, 1, y, -2, 'north', items=('oil_lamp',), w=3); F.chair(c, 1, y, -3, 'south', 'cane'); light(c, 0, y + 2, -3, 11); D(c, 1.5, y + .52, -2.5, 'green_wool', (.5, .12, .5), 10, view=.4)
    F.rug(c, 0, -7, 1, -4, y, 'green'); F.wardrobe(c, 2, y, -7, 'west', dresses=('gray', 'black', 'white')); put(c, -1.4, 9.96, -9.2, 'bird_cage_tall', 0, on='ceiling'); F.birdcage(c, -2, y + 3, -2, 'hanging', 0, bird=1); F.table(c, -2, y, -10, 'south', 1, 1); put(c, -1.5, y + 1.05, -9.5, 'coffee_pot', 40); put(c, -1.2, y + 1.05, -9.2, 'coffee_cup')
    pail(c, 1.5, y, -6.45, .5); drip(c, 1.5, 9.8, -6.5); A.rope(c, (-1.95, 8.9, -8), (2.95, 8.7, -8), .25, 'white_wool', .03, view=.5)
    for i, k in enumerate(('black_wool', 'gray_wool', 'white_wool', 'light_gray_wool', 'black_wool')): D(c, -1.2 + i * .85, 8.1 + (i % 2) * .05, -7.98, k, (.42 if i != 2 else .6, .55, .04), view=.5)
    c.sign(2, y + 2, -4, ['这袜子', '晾了三年'], facing='west', wood='warped', color='white')
    P(c, .5, y, -8.6, 'house_trunk_brown_open', .95, 20); hung(c, -3.6, y + 1.3, 3, 'west', 'photos_b', .95); P(c, 1.5, y + .02, -5.6, 'yard_basket_linen', .7, 40); mould(c, *U, 5, 4, .3); mould(c, *G, 0, 4, .22)
    for i, k in enumerate(UMBS): P(c, -1.35 + .2 * math.sin(i * 2.4), 6 + .05 * i, -7.9 + .12 * i, k, .62, i * 45, pitch=168 + i)                             # nobody buys the coloured ones: they wait stacked by the bed
    hung(c, -8.6, 7.4, -2, 'east', 'house_small_frames_3', 1.2); hung(c, -2.6, 7.3, -2, 'east', 'photos_a', 1.3); hung(c, -4.2, 7.5, 3, 'west', 'house_hooks_coats', 1.1)
    for v, a, p in ((0, G, 'cream'), (5, U, 'olive')): rails(c, *a, v, 4, p)


# ------------------------------------------------------------------ N4: the schoolroom, knee-deep
def on_bricks(c):
    """Same frame half a block lower: for displays, props and people that stand on the flooded slab floor."""
    return A_shift(c, -.5)


def A_shift(c, dy):
    q = c.frame(0, 0, 0); q.oy = c.oy + dy; return q


def school(w):
    c = w.frame(-428, 62, 143); h = 4; y = 1; r = w.rng; sch = 'crema'; k = on_bricks(c)
    c.fill(-7, -4, -11, 7, -1, 0, 'mossy_cobblestone'); shell(c, -7, -11, 7, 0, 0, h, 'cal', sch, .85, core='mud_bricks', floor='mud_bricks', plinth=1)
    R = (-5, -9, 5, -2); cut(c, *R, 0, h, 'cream', wetfloor(), dado=1, wet=.55); ceiling(c, *R, 0, h, 'spruce_planks', 'stripped_spruce_log', stain=.25)
    c.fill(-1, 0, 0, 0, 0, -1, 'spruce_planks'); entry(c, -1, 1, 0, 's', 2, 3, sch, open=True, top='flat')
    for x in (-5, 3): win(c, x, 2, 0, 's', 2, 2, sch, True if x < 0 else 'half', lamp='lantern' if x > 0 else None)
    win(c, 7, 2, -6, 'e', 2, 2, sch, True); win(c, 2, 2, -11, 'n', 2, 2, sch, 'half', lamp='lantern')
    ro = A.roof(c, [(-8, -12, 8, 1)], h + 1, 'teja_vieja', .5, wear=.8, gables='', eave='spruce'); w.replace(-438, 66, 130, -418, 74, 146, ['mud_brick_slab', 'granite_slab', 'tuff_slab'], 'mossy_cobblestone_slab', .3)
    for x in (-2, 1): c.fill(x, h + 1, 0, x, h + 6, 0, 'spruce_fence')
    c.fill(-2, h + 2, 0, 1, h + 2, 0, 'stripped_birch_wood'); c.fill(-2, h + 7, 0, 1, h + 7, 0, S('stripped_spruce_log', axis='x')); c.set(-1, h + 6, 0, S('bell', attachment='ceiling', facing='north')); c.click(-.5, h + 5.6, .5, 'mac_school_bell')
    c.fill(-3, h + 8, 0, 2, h + 8, 0, S('mossy_cobblestone_slab')); c.fill(-2, h + 8, -1, 1, h + 8, -1, S('mossy_cobblestone_slab')); c.fill(-2, h + 8, 1, 1, h + 8, 1, S('mossy_cobblestone_slab')); c.fill(-1, h + 8, 0, 0, h + 8, 0, S('spruce_planks'))
    soak(c, -7, -11, 7, 0, 0, .8, .35); c.sign(2, 2, 1, ['学校', '正常上课', '课桌请系好'], facing='south', wood='warped', color='white')
    # blackboard on the west wall, the teacher on his desk
    F.blackboard(c, -5, y, -6, 'east', 5, ('昨天  雨    今天  雨', '明天 ______  （填空）'), stand=False)
    full(c, -4, -7, -4, -5, 0); F.table(c, -4, y, -6, 'east', 3, 1, 'spruce', 'plain'); people.put(c, -3.75, y + 1.02, -5.0, 'catalan_bookseller', yaw=-90, sit=True, hand=BOOK)
    put(c, -3.6, y + 1.05, -6.4, 'book_stack', 60, .4); F.globe(c, -3.4, y + 1.05, -4.3, .45); put(c, -3.3, y + 1.05, -5.9, 'oil_lamp'); light(c, -4, y + 2, -6, 11)
    # pupils look west, desks on bricks
    seats = [('child_boy', -1, -3), ('child_girl', -1, -7), ('child_girl', 2, -3), ('child_boy', 2, -7)]
    for i, (who, x, z) in enumerate(seats):
        full(c, x, z - 1, x + 1, z, 0, 'bricks' if i % 2 else 'mud_bricks'); F.school_desk(c, x, y, z, 'west')
    for x, z, t, q, a in ((-.4, -6.4, 'house_sums', .4, 90), (-.5, -2.4, 'house_primer', .32, 80), (2.6, -6.3, 'house_primer', .32, 60), (2.5, -2.4, 'house_sums', .4, 110)): P(c, x + .1, y + 1.06, z, t, q, a)
    people.put(c, .75, y + .55, -6.5, 'child_girl', yaw=95, sit=True); c.item_display(.7, y + .62, -3.3, 'leather_boots', .4, yaw=70, extra='{view_range:.4f}'); put(c, 3.75, y + .56, -3.5, 'book_stack', 40, .36)
    people.put(k, 1.5, y, -5.2, 'child_boy', yaw=140, hand='{id:"minecraft:fishing_rod",count:1}')
    c.animal(3.4, y + .5, -7.5, 'frog', yaw=90, extra='{variant:"minecraft:warm",Silent:1b}')                                 # present every day
    put(k, 4.7, y + .02, -8.2, 'crocodile', 60, .62); c.sign(5, 2, -8, ['旁听生', '一位', '不提问'], facing='west', wood='warped', color='white'); c.sign(-3, 3, -2, ['出勤：', '两名，青蛙一名', '（全勤）'], facing='north', wood='warped', color='white')
    for i, (x, z, a) in enumerate(((-2.4, -2.7, 20), (.4, -4.7, 70), (-1.8, -8.2, 130), (3.6, -5.4, 200), (-.4, -8.6, 10), (4.6, -2.8, 80), (-2.6, -4.6, 160), (.9, -2.4, 40))): paper_boat(c, x, .9, z, a, 1 + .25 * (i % 3))
    F.shelf_row(c, 5, y + 1, -3, 'west', 2, 2, 'spruce', ('book', 'glass_bottle', 'paper', 'tadpole_bucket', 'ink_sac'), .75); F.map_wall(c, 0, y + 1, -9, 'south'); F.pictures(c, -4, y + 1, -9, 'south', 'modest'); F.clock(c, 5, y + 1, -9, 'south', 'wall')
    full(c, -5, -9, -4, -9, 0); F.trunk(c, -5, y, -9, 'south', items=['{Slot:0b,id:"minecraft:paper",count:64}', '{Slot:3b,id:"minecraft:ink_sac",count:9}', '{Slot:13b,id:"minecraft:frogspawn",count:2}']); P(c, -3.5, y, -8.5, 'rain_umb_yellow', .85, 0, pitch=180); hung(c, 1.9, 1.7, -1, 'north', 'rain_oilskins', 1.7); mould(c, *R, 0, h, .4)
    c.set(5, y, -2, 'air'); A.rope(c, (-4.9, 4.4, -2.2), (5.9, 4.3, -5.6), .3, 'white_wool', .03, view=.5)
    for i, (t, col) in enumerate((('日', '#d8a040'), ('月', '#c8c8d8'), ('雨', '#8fb0c0'), ('雨', '#8fb0c0'), ('雨', '#8fb0c0'))):       # drawings hung up to dry
        x = -3.6 + i * 1.9; z = -2.6 - i * .6; D(c, x, 3.5, z, 'white_wool', (.7, .55, .02), 17, view=.5); note(c, x, 3.62, z + .02, t, 17, 1.4, col); note(c, x, 3.62, z - .02, t, 197, 1.4, col)
    leak(c, 1.4, -8.6, .9, 5, None, 9); leak(c, -4.4, -2.4, .9, 5, None, 13)
    for x, z in ((-3, -8), (0, -5), (4, -3), (4, -8), (-3, -3)): light(c, x, 4, z, 9)
    rails(c, *R, 0, h, 'cream', skirt=False)


def paper_boat(c, x, y, z, yaw, s=1.):
    """Boat folded out of a newspaper, afloat."""
    P(c, x, y - .05, z, 'rain_paperboat', .52 * s, yaw)


# ------------------------------------------------------------------ N5: only the roof is left above the water; in it a dry loft, a lamp, two people
def loft(w):
    c = w.frame(-447, 64, 143); y = 1; r = w.rng; sch = 'coral'
    g = -7
    c.fill(-7, g, -12, 7, -1, 0, 'spruce_planks'); 
    for a in ((-7, -12, 7, -12, 'n'), (-7, 0, 7, 0, 's'), (-7, -12, -7, 0, 'w'), (7, -12, 7, 0, 'e')): A.wall(c, *a[:4], g, 7, 'cal', sch, .8, a[4])
    c.fill(-6, g, -11, 6, g, -1, 'mossy_cobblestone'); c.fill(-6, g + 1, -11, 6, -2, -1, 'water'); c.clear(-6, -1, -11, 6, -1, -1)           # the drowned room, water up to y -2
    c.fill(-7, 0, -12, 7, 0, 0, 'spruce_planks'); A.floor(c, -5, -11, 5, -1, 0, 'tablas_z')
    a, b = c.pt(-7, 0, -12), c.pt(7, 0, 0); reserve(a[0] - 1, a[2] - 1, b[0] + 1, b[2] + 1, 2)
    ro = A.roof(c, [(-9, -13, 9, 1)], -1, OLD_THATCH, 1, wear=.7, gables='ns', thick=True, fringe=False, ridge='mud')
    for s, l in (('s', 0), ('n', -12)): A.roof_gables(c, ro, s, l, -7, 7, 1, 'acacia_log')
    # inside: planked slopes, collar beams
    for x in range(-6, 7):
        t = ro.at(x, -5)
        for z in range(-11, 0):
            if t - 2 >= 1 and abs(x) >= 5: c.set(x, 1, z, 'acacia_log')
    for z in (-3, -7, -10): D(c, .5, 5.05, z + .5, 'stripped_dark_oak_log', (6.4, .24, .24), view=.6)
    for z in (-1, -5, -9):
        for s_ in (-1, 1): A.slat(c, (.5 + s_ * 5.4, .9, z + .5), (.5 + s_ * .3, 6.2, z + .5), 'stripped_spruce_log', .2, .2, .5, 8)
    # the way in: a loading door in the gable
    c.clear(0, 1, 0, 1, 3, 0); c.set(-1, 1, 1, S('spruce_trapdoor', facing='south', open=True)); c.set(-1, 2, 1, S('spruce_trapdoor', facing='south', open=True)); c.set(2, 1, 1, S('spruce_trapdoor', facing='south', open=True)); c.set(2, 2, 1, S('spruce_trapdoor', facing='south', open=True)); c.fill(-1, 4, 1, 2, 4, 1, 'spruce_slab')
    c.set(0, -1, 1, 'barrel[facing=up]'); c.set(1, -1, 1, 'spruce_planks'); c.set(0, 0, 1, S('spruce_stairs', facing='north')); c.set(1, 0, 1, S('spruce_stairs', facing='north'))
    c.set(0, 5, 1, S('stripped_spruce_log', axis='z')); c.set(0, 5, 2, S('stripped_spruce_log', axis='z')); A.rope(c, (.5, 5, 2.5), (.5, 1.2, 2.5), 0, 'brown_terracotta', .05); put(c, .5, .62, 2.5, 'bread_basket', 20)
    c.clear(-3, 2, -12, -3, 3, -12); c.set(-3, 2, -12, 'lantern'); c.sign(-2, 2, 1, ['楼下的事', '等水退了再说'], facing='south', wood='spruce', color='white')
    # hole with a ladder: the dining table is still laid down there
    c.clear(3, 0, -4, 4, 0, -3); c.fill(5, 1, -4, 5, 1, -3, 'acacia_log'); 
    for yy in range(-5, 1): c.set(4, yy, -5, 'spruce_planks'); c.set(4, yy, -4, S('ladder', facing='south', waterlogged=yy <= -2))
    c.set(4, 0, -5, 'spruce_planks')
    for x in (2, 3): c.set(x, g + 1, -2, S('dark_oak_stairs', facing='east' if x == 2 else 'west', waterlogged=True))
    c.set(3, g + 1, -3, S('dark_oak_fence', waterlogged=True)); c.set(3, g + 2, -3, S('dark_oak_slab', waterlogged=True)); c.set(2, g + 2, -3, S('dark_oak_slab', waterlogged=True)); c.set(2, g + 1, -3, S('dark_oak_fence', waterlogged=True)); c.set(2, g + 3, -3, 'sea_pickle[pickles=3,waterlogged=true]'); put(c, 3.4, g + 2.55, -2.4, 'plate_setting'); fish(c, 3.6, -3.2, -2.6, swim=False, yaw=40, s=.34); fish(c, 2.7, -4.4, -3.4, swim=False, yaw=200, s=.3)
    # the dry part
    F.rug(c, -4, -9, -1, -7, y, 'rose'); F.rug(c, -1, -6, 1, -4, y, 'straw', 'stripes'); P(c, -.4, y + .02, -5.4, 'yard_basket_linen', .75, 30); P(c, 1.4, y + .02, -4.6, 'vil_canoe', .7, 60); P(c, 2.4, y, -8.9, 'rain_boots', .6, 150)
    D(c, -2.5, y, -9.3, 'hay_block[axis=x]', (3.2, .3, 1.7)); D(c, -2.5, y + .3, -9.3, 'white_wool', (3., .12, 1.55)); D(c, -1.9, y + .42, -9.3, 'red_wool', (1.7, .06, 1.6)); D(c, -3.6, y + .42, -9.6, 'white_wool', (.5, .14, .6), 8); D(c, -3.55, y + .42, -8.95, 'white_wool', (.5, .14, .55), -6)
    people.put(c, -2.35, y + .46, -8.75, 'townsman_b', yaw=-14, sit=True, hat=False, hand=False); people.put(c, -1.62, y + .46, -8.75, 'townswoman_b', yaw=24, sit=True, hat=False, hand=False)
    F.side_table(c, -4, y, -8, 'east', 'spruce', 'crate'); put(c, -3.5, y + .95, -7.5, 'oil_lamp', 0, .5); light(c, -4, y + 2, -8, 13); put(c, -3.7, y, -6.5, 'book_stack', 30, .4)
    put(c, 1.6, y, -10.2, 'gramophone', 20); c.click(1.6, y, -10.2, 'mac_gramophone', .9, 1.)
    F.trunk(c, -4, y, -11, 'south', items=['{Slot:12b,id:"minecraft:poppy",count:1}', '{Slot:13b,id:"minecraft:paper",count:21}', '{Slot:14b,id:"minecraft:poppy",count:1}'])
    c.item_display(-.2, y + .03, -6.7, 'leather_boots', .5, yaw=20, extra='{view_range:.4f}'); c.item_display(.5, y + .03, -6.2, 'golden_boots', .45, yaw=70, extra='{view_range:.4f}')
    F.sacks(c, 3, y, -11, 'south', 2, ('maize', 'closed')); c.fill(3, y, -9, 4, y, -8, S('hay_block', axis='x')); c.set(4, y + 1, -9, S('hay_block', axis='z')); c.animal(4.5, y + 2, -8.4, 'chicken', yaw=60, extra='{variant:"minecraft:warm",Silent:1b}')
    for x, k, s_ in ((-2.5, 'house_garlic', .7), (-.9, 'vil_herbs', .9), (2.3, 'yard_onions', .7)): P(c, x, 5.05, -6.5, k, s_, 10, hang=True)
    for z in (-2.6, -9.6): P(c, .5, 5.02, z, 'sb_farolillos', 2.9, 0, hang=True, vr=.6); light(c, 0, 4, math.floor(z), 12)                       # paper lanterns of the last carnival
    c.set(0, 4, -4, S('lantern', hanging=True)); c.set(0, 5, -4, S('iron_chain', axis='y')); c.set(0, 6, -4, S('stripped_dark_oak_log', axis='z')); F.table_low(c, 1, y, -8, 'south', 1); put(c, 1.5, y + .57, -7.5, 'coffee_pot', 30); put(c, 1.2, y + .57, -7.2, 'coffee_cup'); put(c, 1.8, y + .57, -7.15, 'coffee_cup', 80)
    # what was saved from downstairs: chairs on chairs, a net, oars, the costumes of the last carnival
    F.chair(c, -4, y, -2, 'east', 'cane'); F.chair(c.frame(0, 0, 0), -3, y, -2, 'south', 'cane', yaw=20); q = A_shift(c, .92); F.chair(q, -4, y, -2, 'west', 'ladder', yaw=9); F.sack(c, 3.4, y, -6.2, 'closed', .8); F.trunk(c, 3, y, -7, 'west')
    for i, (z, k) in enumerate(((-2.4, 'white_wool'), (-3.3, 'red_wool'), (-4.2, 'yellow_wool'), (-5.0, 'purple_wool'))): D(c, -3.0, 2.45, z, k, (.05, 1.15, .7), float(r.uniform(-8, 8)), view=.5); D(c, -2.98, 3.5, z, k, (.06, .2, 1.0), 0, view=.5)
    A.rope(c, (-3, 3.75, -1.2), (-3, 3.75, -6), .12, 'brown_terracotta', .03, view=.5); c.item_display(-2.94, 3.75, -3.3, 'golden_helmet', .5, yaw=90, extra='{view_range:.4f}')
    for i in range(2): A.slat(c, (4.7 - i * .3, 1, -1.6), (5.3 - i * .3, 3.3, -1.2), 'stripped_birch_log', .09, .05, .5, 8); D(c, 5.25 - i * .3, 3.1, -1.2, 'birch_planks', (.2, .6, .05), 0, 14, view=.5)
    D(c, 2.2, y, -2.6, 'cobweb', (1.4, .3, 1.2), 20, view=.5); D(c, 2.2, y + .1, -2.6, 'white_wool', (.9, .12, .7), 35, view=.4)
    put(c, 1.8, y, -1.5, 'umbrella', 0, .45, pitch=180); F.shelf_row(c, -4, y + 1, -4, 'east', 2, 1, 'spruce', ('book', 'honey_bottle', 'bread'), .8)
    for x, z in ((-3, -3), (3, -6), (0, -10)): light(c, x, 3, z, 8)
    c.w.replace(-458, 62, 130, -436, 74, 146, ['mud_brick_stairs', 'spruce_stairs'], 'mossy_cobblestone_stairs', 0)


# ------------------------------------------------------------------ S1: the bar, cards with the feet in the water
def bar(w):
    c = w.frame(-380, 62, 155, 2); n = c.frame(0, 0, -1); h = 4; y = 1; r = w.rng; sch = 'ocre'; k = on_bricks(c)
    c.fill(-8, -4, -15, 8, -1, 0, 'mossy_cobblestone'); shell(c, -8, -15, 8, 0, 0, h, 'clapboard', sch, .8, floor='mud_bricks')
    M, S1, O = (-6, -8, 6, -2), (-6, -12, -2, -10), (1, -12, 6, -10)
    cut(n, *S1, 0, h, 'boards', wetfloor('mud_brick_slab'), wet=.4); cut(n, *O, 0, h, 'mauve', 'spruce_planks', wet=.3); cut(c, *M, 0, h, 'ochre', wetfloor(), dado=1, wet=.35)
    ceiling(c, *M, 0, h, 'dark_oak_planks', 'stripped_dark_oak_log', 2, stain=.15); ceiling(n, *S1, 0, h, 'spruce_planks'); ceiling(n, *O, 0, h, 'birch_planks')
    c.fill(-1, 0, 0, 0, 0, -1, 'spruce_planks'); entry(c, -1, 1, 0, 's', 2, 3, sch, open=True, top='glass', glass='orange_stained_glass_pane')
    win(c, 3, 2, 0, 's', 3, 2, sch, True, lamp=('lantern', 1)); win(c, -6, 2, 0, 's', 3, 2, sch, True, lamp=('lantern', 1)); win(c, 8, 2, -6, 'e', 2, 2, sch, True); win(c, -8, 2, -4, 'w', 2, 2, sch, 'half', lamp='lantern'); win(n, 4, 2, -14, 'n', 2, 2, sch, True)
    gap(c, -5, -10, -5, -9, 0, 2, floor='spruce_planks'); gap(c, 5, -10, 5, -9, 0, 2, floor='spruce_planks', door='mangrove_door', open=True)
    ro = A.roof(c, [(-9, -16, 9, 1)], h + 1, 'zinc_rojo', .5, ridge=None, wear=.8, gables='ew', eave='spruce')
    for s, l in (('w', -8), ('e', 8)): A.roof_gables(c, ro, s, l, -15, 0, h + 1, 'bamboo_planks')
    soak(c, -8, -15, 8, 0, 0, .8, .25)
    c.fill(-4, h + 2, 1, 3, h + 2, 1, 'spruce_planks') ; c.w.text(*c.ptc(-.0, h + 2.18, 2.04), '卡塔利诺分店', 2.6, 180, color='#f0d9a0', extra='{view_range:1.2f}'); c.sign(1, 2, 1, ['本店不供水', '自己舀'], facing='south', wood='mangrove', color='white')
    # bar on bricks
    full(c, -3, -8, 3, -8, 0, 'mud_bricks'); full(c, -3, -6, 3, -6, 0, 'bricks'); F.bar_back(c, 0, y, -8, 'south', 5, sign=None); F.bar_counter(c, 0, y, -6, 'south', 5, stools=False); people.put(k, .9, y, -6.8, 'catarino', yaw=5)
    for x in (-2, 0, 2): F.chair(k, x, y, -5, 'north', 'stool')
    put(c, -1.5, y + 1.12, -5.4, 'coffee_cup'); c.item_display(.6, y + 1.32, -5.5, 'honey_bottle', .5, yaw=20, extra='{view_range:.4f}'); c.item_display(2.4, y + 1.3, -5.4, 'potion', .5, yaw=60, components='{"minecraft:potion_contents":{custom_color:11819053}}', extra='{view_range:.4f}')
    # the card table
    F.table_round(k, -4, y, -4, 'dark_oak', cloth=None, h=17); D(k, -3.5, y + 1.05, -3.5, 'dark_oak_trapdoor[half=bottom]', (1.7, .4, 1.7)); put(k, -3.5, y + 1.13, -3.5, 'playing_cards', 12, .24); put(k, -3.0, y + 1.13, -3.0, 'coffee_cup'); scatter(k, -4.2, -4.2, -2.9, -2.9, y + 1.12, ['gold_nugget', 'copper_nugget', 'gold_nugget'], 9, .2)
    for (x, z, a, who, hh) in ((-3.5, -2.1, 180, 'worker', True), (-3.5, -4.9, 0, 'townsman_b', True), (-4.95, -3.5, -90, 'townsman_a', True), (-2.05, -3.5, 90, 'arab_merchant', True)):
        F.chair(k, math.floor(x), y, math.floor(z), {180: 'north', 0: 'south', -90: 'east', 90: 'west'}[a], 'hide'); people.put(k, x, y + .55, z, who, yaw=a, sit=True, hat=hh, hand='{id:"minecraft:paper",count:1}')
    # dominoes and a chess game nobody will ever finish
    F.table_round(k, 4, y, -4, 'dark_oak'); put(k, 4.5, y + .97, -3.5, 'chess_board', 0, .34); F.chair(k, 4, y, -3, 'north', 'cane'); F.chair(k, 4, y, -5, 'south', 'cane')
    c.sign(6, 3, -4, ['这盘棋下了', '四年。该谁走', '记不清了'], facing='west', wood='mangrove', color='white')
    put(k, 1.9, y + .02, -2.9, 'crocodile', 110, .7); c.sign(-6, 3, -6, ['鳄鱼已喂过', '别信它的眼神'], facing='east', wood='mangrove', color='white')
    F.chandelier(c, -4, y + 3, -4, 'wheel', 0); F.chandelier(c, 4, y + 3, -4, 'wheel', 0); put(c, -2.4, y + 1.12, -5.5, 'accordion', 15, .4); c.click(-2.4, y + 1.1, -5.5, 'mac_accordion', .9, .7)
    F.shelf_row(c, 6, y + 1, -3, 'west', 1, 1, 'dark_oak', ('honey_bottle', 'glass_bottle'), 1); F.blackboard(c, -6, y, -4, 'east', 2, ('酒钱', '雨停再付'), stand=False); c.painting(1, 3, -2, 'north', 'macondo:cinema_poster_b'); c.painting(-3, 3, -2, 'north', 'macondo:lottery_divine_providence')
    for x, z, a in ((2.7, -4.6, 40), (-.8, -3.3, 100), (5.4, -7.3, 10)): c.item_display(x, .93, z, 'lily_pad', .5, yaw=a, pitch=-90, extra='{view_range:.4f}')
    c.item_display(-1.7, .95, -2.8, 'glass_bottle', .4, yaw=30, pitch=-80, extra='{view_range:.4f}'); leak(c, 3.3, -6.9, .9, 5, None, 10)
    for x, z in ((-5, -7), (0, -3), (0, -7), (5, -7)): light(c, x, 4, z, 9)
    for x, z in ((-4, -3), (0, -5), (3.4, -7)): P(c, x + .5, 4.92, z + .5, 'across_garland_a', 2.8, 0, hang=True)                 # last carnival's garland: nobody has had the heart
    hung(c, 3.9, 1.7, -8, 'south', 'rain_oilskins', 1.6); people.put(k, 2.5, y + .62, -4.45, 'worker', yaw=178, sit=True, hand=False); P(c, -1.6, .84, -3.4, 'rain_candles_a', .55, 20); P(c, 2.6, .84, -7.2, 'rain_candles_c', .5, 60); mould(c, *M, 0, h, .3)
    # store: barrels afloat, tied to the wall
    full(n, -6, -12, -4, -12, 0, 'mud_bricks'); F.barrels(n, -5, y, -12, 'south', 3, 2); full(n, -2, -12, -2, -11, 0); hung(n, -11, y, -1, 'west', 'house_wine_rack', 1.9); P(n, -3.4, .84, -10.4, 'rain_candles_b', .5, 10); mould(n, *S1, 0, h, .5); mould(n, *O, 0, h, .3); hung(n, 2.2, 2.2, -9, 'north', 'photos_b', 1.0); hung(n, 3.7, 2.0, -9, 'north', 'house_hooks_coats', 1.0); D(n, -4.6, .55, -9.3, 'barrel[facing=east]', (.7, .7, .7), 30); A.rope(n, (-4.4, .95, -9.4), (-5.9, 2.6, -9.6), .3, 'brown_terracotta', .05, view=.5); put(n, -3, 4.96, -10.6, 'fish_string', 30, .7, on='ceiling'); light(n, -4, 4, -11, 9); F.wall_lamp(n, -6, y + 2, -11, 'east', 'lantern'); n.sign(-2, 3, -10, ['酒桶会漂', '请顺水推回来'], facing='west', wood='spruce', color='white')
    # Catarino's room, two steps from the water
    F.bed_simple(n, 2, y, -12, 'south', 'white', 'pink'); F.chest_of_drawers(n, 6, y, -11, 'west', w=2, mirror=True); F.side_table(n, 3, y, -12, 'south', thing='oil_lamp'); light(n, 3, y + 2, -12, 11); F.rug(n, 3, -11, 5, -10, y, 'rose'); put(n, 1.5, y, -9.6, 'chamberpot'); put(n, 6.4, y, -9.5, 'umbrella_closed', 0, pitch=10); F.crucifix(n, 1, y + 1, -11, 'east')
    n.pot(1, y, -12, 'poppy'); n.item_display(4.6, y + .04, -9.7, 'golden_boots', .4, yaw=40, extra='{view_range:.4f}'); n.sign(1, 3, -10, ['耳朵上那朵花', '是毡的，不怕雨'], facing='east', wood='mangrove', color='white')
    for q, a, p in ((c, M, 'ochre'), (n, S1, 'boards'), (n, O, 'mauve')): rails(q, *a, 0, h, p, skirt=a == O)
    c.sound_spot(0, 2, -5, 'event.accordion', 1400, 14, .6)


# ------------------------------------------------------------------ S2: the woman who counts the days
def counting_house(w):
    c = w.frame(-397, 63, 155, 2); n = c.frame(0, 0, -1); h = 4; y = 1; sch = 'rosa'
    piles(c, -6, -13, 6, 0); shell(c, -6, -13, 6, 0, 0, h, 'clapboard', sch, .75)
    R, K = (-4, -6, 4, -2), (-4, -10, 4, -8); cut(n, *K, 0, h, 'lime', 'tablas', wet=.4); cut(c, *R, 0, h, 'lime', 'tablas', wet=.0)
    for x in range(-5, 6): c.fill(x, 1, -7, x, 4, -7, 'smooth_quartz')
    for z in range(-7, 0): c.fill(-5, 1, z, -5, 4, z, 'smooth_quartz'); c.fill(5, 1, z, 5, 4, z, 'smooth_quartz')
    ceiling(c, *R, 0, h, 'pale_oak_planks', 'stripped_spruce_log', stain=.1); ceiling(n, *K, 0, h, 'spruce_planks')
    entry(c, 2, 1, 0, 's', 1, 3, sch, open=True, top='lattice'); win(c, -3, 2, 0, 's', 3, 2, sch, True, lamp=('lantern', 0)); gap(c, 4, -8, 4, -7, 0, 2, door='pale_oak_door', open=True); win(n, -6, 2, -9, 'w', 1, 2, sch, True, lamp=None); win(n, 2, 2, -12, 'n', 1, 2, sch, True, lamp='lantern')
    ro = A.roof(c, [(-7, -14, 7, 1)], h + 1, WET_ZINC, .5, ridge=None, wear=.8, gables='ns', eave='spruce')
    for s, l in (('s', 0), ('n', -13)): A.roof_gables(c, ro, s, l, -6, 6, h + 1, 'cherry_planks')
    soak(c, -6, -13, 6, 0, 0, .55, .3); c.sign(3, 2, 1, ['里面在数数', '别出声', '会数错'], facing='south', wood='cherry')
    # 359 full signs of five strokes and one of three: 1798 days, four walls of a year and what is left
    years = [('第一年', -3.985, -5.85, 90, 3.42), ('第二年', -3.985, -5.85, 90, 2.02), ('第三年', 4.985, -2.15, -90, 3.42), ('第四年', 4.985, -2.15, -90, 2.02), ('还在下', -3.9, -5.985, 0, 3.42)]
    left = 1798
    for i, (name, a, b, yaw, top) in enumerate(years):
        m = 365 if i < 4 else left; left -= m; s = '正' * (m // 5) + ('', '一', '丅', '下', '止')[m % 5]; dirx = {90: (0, 1), -90: (0, -1), 0: (1, 0)}[yaw]
        # west wall seen from the room runs from its far end; east wall the other way
        L = 4.7 if yaw else 7.0; per = 20; k_ = (1.0, .29) if yaw else (1.36, .46)
        note(c, a + dirx[0] * .5, top + .30, b + dirx[1] * .5, name, _look(yaw), .8, '#6a3b34')
        for row in range(0, len(s), per):
            line = s[row:row + per]
            for g in range(0, len(line), 5):
                t = (g / 5 + .5) * L / (per / 5); jit = float(w.rng.uniform(-1.6, 1.6))
                c.text(a + dirx[0] * t, top - k_[1] * (row // per) + float(w.rng.uniform(-.015, .015)), b + dirx[1] * t, line[g:g + 5], k_[0], _look(yaw), color=('#3a3f46', '#40454c', '#33383f')[int(w.rng.integers(3))], extra='{view_range:.4f}')

    people.put(c, 1.9, y, -4.7, 'townswoman_a', yaw=170, hand='{id:"minecraft:bone_meal",count:1}')
    F.rocking_chair(c, -3, y, -3, 'east', 20); F.table_round(c, -4, y, -2, cloth='white'); put(c, -3.5, y + .96, -1.5, 'oil_lamp', 0, .42); light(c, -4, y + 2, -2, 12); put(c, -3.25, y + .96, -1.3, 'coffee_cup'); F.rug(c, -2, -4, 1, -3, y, 'straw', 'stripes')
    F.chair(c, 0, y, -6, 'south', 'stool'); D(c, .5, y + .62, -5.5, 'water_cauldron[level=2]', .3); scatter(c, -.6, -5.8, 2.6, -4.6, y, ['bone_meal', 'quartz', 'bone_meal'], 9, .2); c.animal(-1.6, y, -4.9, 'cat', yaw=160, extra='{variant:"minecraft:calico",Sitting:1b,Silent:1b}')
    c.sign(3, 3, -2, ['每个字五笔', '每笔一天', '不许擦'], facing='north', wood='cherry'); c.painting(1, 3, -2, 'north', 'macondo:timetable'); light(c, 0, 4, -4, 13); light(c, -3, 4, -5, 10); light(c, 3, 4, -5, 10)
    for x in (-.35, .35): A.slat(c, (3.2 + x, 1, -3.4), (3.2 + x, 3.3, -3.0), 'stripped_birch_log', .08, .08, .5, 8); A.slat(c, (3.2 + x, 1, -2.4), (3.2 + x, 3.3, -3.0), 'stripped_birch_log', .08, .08, .5, 8)
    for i in range(5): D(c, 3.2, 1.35 + i * .4, -3.34 + i * .07, 'stripped_birch_log[axis=x]', (.7, .05, .14), view=.5)
    D(c, 3.2, 3.24, -2.98, 'birch_planks', (.8, .06, .4), view=.5); D(c, 3.05, 3.3, -2.98, 'quartz_block', (.22, .1, .14), 20, view=.4); mould(c, *R, 0, h, .12); F.trunk(c, 4, y, -4, 'west', items=['{Slot:%db,id:"minecraft:bone_meal",count:64}' % i for i in (2, 3, 4, 11, 12, 13)]); put(c, -.4, y, -1.6, 'umbrella_closed', 0, pitch=11); F.hat_stand(c, -1, y, -2, hat='hat_ribbon_straw')
    # behind: every month's rain in a bottle, the bed, the stove
    greens = [0xDDF4FF, 0xB4E4F0, 0x8FD6DC, 0x74CBB4, 0x5CBB84, 0x4BA658, 0x43923A, 0x3E7A24, 0x4A6416, 0x3A4A10]
    for i in range(5):
        for j in range(2): F.shelf(n, -4 + i, y + 2 + j, -10, 'south', [F.bottle(greens[min(9, i * 2 + (1 if q else 0))]) for q in range(3)], 'dark_oak')
    F.sideboard(n, -2, y, -10, 'south', 'spruce', 5, china=False); n.sign(-4, 3, -8, ['逐年的雨', '第一瓶还算清'], facing='east', wood='cherry'); [P(n, -3.55 + i * .98, y + 1.05, -9.45, f'rain_carboy_{i}', .84, float((i * 37) % 24 - 12), vr=.6) for i in range(5)]; mould(n, *K, 0, h, .25)
    F.bed_simple(n, 4, y, -10, 'south', 'white', 'light_gray'); F.hearth(n, 1, y, -10, 'south'); F.side_table(n, 3, y, -10, 'south', thing='candlestick'); light(n, 3, y + 2, -10, 11); put(n, -3.4, y, -7.5, 'chamberpot_stack', 20); leak(n, 1.6, -7.6, y, 5)
    F.chair(n, -1, y, -8, 'north', 'ladder'); P(n, -.4, y + .55, -7.4, 'house_laundry', .5, 20); F.crucifix(n, 4, y + 1, -8, 'west')
    hung(n, -1.9, 1.9, -7, 'north', 'photos_a', 1.5); hung(n, 1.4, 2.0, -7, 'north', 'house_hooks_aprons', 1.1); hung(n, -3.2, 2.2, -7, 'north', 'calendar', .8); hung(n, 2.6, 2.1, -7, 'north', 'house_small_frames_1', .8)
    rails(c, *R, 0, h, 'lime', dado=0, crown=True); rails(n, *K, 0, h, 'lime')


def _look(yaw):
    """Panels are named by the wall's normal: 90 = the wall whose face looks to +x."""
    return {90: -90, -90: 90, 0: 0}[yaw]


# ------------------------------------------------------------------ S4: leeches, bricks under the bed
def leech_house(w):
    c = w.frame(-436, 63, 155, 2); n = c.frame(0, 0, -1); h = 4; y = 1; r = w.rng; sch = 'cal_verde'
    piles(c, -6, -15, 6, 0); shell(c, -6, -15, 6, 0, 0, h, 'bahareque', sch, .85, core='packed_mud', floor='spruce_planks')
    L, B = (-4, -5, 4, -2), (-4, -12, 4, -7); cut(c, *L, 0, h, 'cream', 'cocina', wet=.5); cut(n, *B, 0, h, 'aqua', 'tablas', wet=.5)
    ceiling(c, *L, 0, h, 'spruce_planks', stain=.2); ceiling(n, *B, 0, h, 'birch_planks', 'stripped_dark_oak_log', stain=.25)
    entry(c, -1, 1, 0, 's', 2, 3, sch, open=True, top='lattice'); win(c, 3, 2, 0, 's', 2, 2, sch, True, lamp='lantern'); win(c, -4, 2, 0, 's', 2, 2, sch, 'half'); gap(c, -2, -7, -2, -6, 0, 2, door='waxed_weathered_copper_door', open=True); win(n, 6, 2, -10, 'e', 2, 2, sch, True, lamp='lantern'); win(n, -6, 2, -10, 'w', 2, 2, sch, 'half', lamp='lantern')
    ro = A.roof(c, [(-7, -16, 7, 1)], h + 1, OLD_THATCH, 1, wear=.7, gables='', fringe=True, thick=True); soak(c, -6, -15, 6, 0, 0, .6, .3)
    c.sign(1, 2, 1, ['蚂蟥自取', '不收钱'], facing='south', wood='spruce', color='white')
    # front room: everything that has been drying since the first year
    for z, items in ((-3, ('white_wool', 'gray_wool', 'brown_wool', 'white_wool', 'black_wool', 'light_blue_wool')), (-5, ('red_wool', 'white_wool', 'light_gray_wool', 'green_wool', 'white_wool'))):
        A.rope(c, (-3.95, 3.9, z + .5), (4.95, 3.8, z + .5), .22, 'white_wool', .03, view=.5)
        for i, q in enumerate(items):
            x = -3.0 + i * 1.45; hh = (.9, .55, 1.1, .6, .8, 1.0)[i]; D(c, x, 3.62 - hh, z + .5, q, (.7 if hh > .6 else .42, hh, .035), float(r.uniform(-4, 4)), view=.5)
            if i % 2: P(c, x + .08, 3.62 - hh + .08, z + .53, 'rain_fungus', .3, 0, vr=.45)      # the saffron growth of those years
    F.hearth(c, 3, y, -5, 'south'); F.table(c, -4, y, -4, 'south', 1, 2); put(c, -3.5, y + 1.05, -3.6, 'coffee_pot'); put(c, -3.4, y + 1.05, -2.8, 'mango_basket', 0, .4); F.chair(c, -3, y, -3, 'west', 'ladder'); D(c, -2.5, y + .56, -2.5, 'white_wool', (.5, .2, .5), 15, view=.4)
    for x, k, s_ in ((-.3, 'across_boots', .42), (.5, 'rain_boots', .62), (1.3, 'across_boots', .4)): P(c, x, y, -4.55, k, s_, float(r.uniform(-20, 20)))
    hung(c, 1.9, 1.7, -1, 'north', 'rain_oilskins', 1.7); P(c, -.6, y, -3.4, 'rain_umb_pink', 1.0, 30, pitch=172); mould(c, *L, 0, h, .4); [hung(c, u, v, a, f, 'rain_fungus', q) for u, v, a, f, q in ((-3.2, 1.3, -5, 'south', .5), (-2.3, 1.9, -4, 'east', .38), (.9, 1.2, -5, 'south', .42), (4.4, 1.6, -1, 'north', .4))]
    c.sign(4, 3, -3, ['晾：第一年', '收：等通知'], facing='west', wood='spruce', color='white'); light(c, 0, 4, -4, 9); light(c, 3, 4, -3, 9); leak(c, .8, -2.6, y, 5); D(c, 2.5, y, -2.3, 'bamboo_planks', (.8, .1, .3), 20)
    F.bench(c, 2, y, -2, 'north', 2, 'plank'); D(c, 1.9, y + .55, -1.5, 'white_wool', (.7, .16, .5), 8, view=.4); D(c, 2.7, y + .55, -1.5, 'light_gray_wool', (.6, .24, .46), -5, view=.4); D(c, 1.9, y + .71, -1.5, 'polished_blackstone', (.3, .1, .16), 30, view=.4); F.sack(c, -3.5, y, -1.5, 'salt', .9); F.wall_lamp(c, -4, y + 2, -5, 'east', 'oil'); c.painting(0, 3, -5, 'south', 'macondo:saint_a')
    # bedroom: a layer of bricks a year
    for x in (-.7, 1.7):
        for z in (-11.6, -9.9):
            for i in range(6): D(n, x + (.03 if i % 2 else -.03), y + i * .2, z, 'bricks' if (i // 1) % 3 else 'mud_bricks', (.42, .195, .3), 90 * (i % 2) + 4 * i, view=.5)
    F.bed_brass(n.frame(0, 1, 0), 0, y, -12, 'south', color='white', blanket='brown'); people.put(n, .55, y + 1.62, -11.2, 'ursula_blind', yaw=0, sit=True)
    for i in range(4): D(n, 2.55, y + .25 + i * .3, -10.4 + i * .0, 'stripped_spruce_log[axis=x]', (.12, .06, .6), view=.5)
    for z in (-10.68, -10.12): D(n, 2.55, y, z, 'stripped_spruce_log', (.08, 1.6, .08), view=.5)
    for i, t in enumerate(('第一年', '第二年', '第三年', '第四年')): yy = 1.32 + i * .32; D(n, 4.97, yy, -8.4, 'black_terracotta', (.03, .03, 1.1), view=.5); note(n, 4.96, yy + .02, -8.4, t + '的水', 90, .5, '#e9e2cf')
    F.wardrobe(n, -4, y, -9, 'east', dresses=('yellow', 'orange', 'gray')); F.side_table(n, 3, y, -12, 'south', thing='oil_lamp'); light(n, 3, y + 2, -12, 11); people.put(n, 2.1, y, -9.1, 'townswoman_a', yaw=150, hand='{id:"minecraft:blaze_rod",count:1}')
    D(n, 3.4, y, -8.9, 'waxed_copper_block', (.62, .16, .62)); D(n, 3.4, y + .14, -8.9, 'magma_block', (.5, .06, .5), extra=',brightness:{sky:0,block:13}'); light(n, 3, y + 1, -9, 8); n.emit(3.4, y + .4, -8.9, 'small_flame', (.12, .05, .12), 0, 1, 12, 14)
    F.table_round(n, 3, y, -8, 'dark_oak'); P(n, 3.66, y + .95, -7.62, 'rain_leechjar', .46, 10); P(n, 3.3, y + .95, -7.66, 'rain_leechjar', .36, 50); P(n, 3.62, y + .95, -7.2, 'rain_leechjar', .3, 80); D(n, 3.26, y + .95, -7.24, 'white_concrete_powder', (.2, .16, .2)); mould(n, *B, 0, h, .4); P(n, -3.4, y, -11.4, 'rain_leechjar', .55, 0); hung(n, -.6, 2.2, -6, 'north', 'house_small_frames_1', 1.)
    leeches(n, [(1.2, y + .01, -8.2, 20), (.1, y + .01, -8.9, 70), (-1.6, y + .01, -8.0, 130), (-2.6, y + .01, -10.4, 10), (2.3, y + .01, -10.9, 160), (-.4, y + 1.25, -9.72, 90), (1.1, y + 1.66, -10.2, 30), (-1.8, y + .01, -11.3, 60)])
    leeches(n, [(-3.98, 2.5, -7.6, 90), (4.98, 3.2, -9.6, 90), (-1.2, 3.1, -11.98, 0), (2.6, 2.3, -11.98, 20)], wall=True)
    F.rug(n, -2, -9, 0, -8, y, 'blue'); F.crucifix(n, -2, y + 1, -12, 'south'); pail(n, -2.6, y, -7.4, .4); drip(n, -2.6, 4.95, -7.4); n.sign(-4, 3, -7, ['盐在桌上', '背上够不着的', '喊一声'], facing='east', wood='spruce', color='white')
    n.painting(4, 3, -11, 'west', 'macondo:ursula_portrait')
    for x, z in ((-3, -8), (0, -8), (-2, -11)): light(n, x, 4, z, 9)
    for q, a, p in ((c, L, 'cream'), (n, B, 'aqua')): rails(q, *a, 0, h, p)


def leeches(c, l, wall=False):
    for x, y, z, a in l:
        if wall: D(c, x, y, z, 'black_terracotta', (.05, .17, .05) if a in (90,) else (.06, .16, .04), view=.35); D(c, x, y - .05, z, 'brown_terracotta', (.045, .06, .045), view=.35)
        else: D(c, x, y, z, 'black_terracotta', (.06, .05, .2), a, view=.35); D(c, x, y, z, 'brown_terracotta', (.075, .035, .1), a, view=.35)


# ------------------------------------------------------------------ S5: the ballroom, open to the swamp, a pianola up to its keys in water
def ballroom(w):
    c = w.frame(-453, 61, 155, 2); y = 1; h = 6; r = w.rng; sch = 'rosa'
    c.fill(-9, -4, -17, 9, 0, 0, 'mossy_cobblestone'); shell(c, -9, -17, 9, 0, 0, h, 'cal', sch, .95, core='mud_bricks', floor='mossy_cobblestone', plinth=2, pilasters=())
    H, K = (-7, -15, 7, -5), (-7, -3, -3, -2)
    lining(c, -7, -15, 7, -2, 0, h, 'rose', 2, .6); c.clear(-7, 1, -15, 7, h, -2); A.floor(c, -7, -15, 7, -2, 0, 'cemento_rojo'); c.w.replace(-462, 61, 155, -444, 61, 172, ['smooth_sandstone', 'red_terracotta'], {'mossy_cobblestone': 2, 'mud': 1}, .22)
    c.fill(-7, 1, -15, 7, 1, -2, 'water')
    # front: a wide arched door, tall windows; the west side has fallen open to the swamp
    f = side(c, -1, 1, 0, 's'); f.clear(0, 0, -1, 2, 4, 0); f.fill(0, 0, -1, 2, 0, 0, 'water'); f.set(0, 4, 0, S('mangrove_stairs', facing='west', half='top')); f.set(2, 4, 0, S('mangrove_stairs', facing='east', half='top')); f.fill(-1, 0, 0, -1, 4, 0, 'stripped_mangrove_wood'); f.fill(3, 0, 0, 3, 4, 0, 'stripped_mangrove_wood'); f.fill(-1, 5, 0, 3, 5, 0, 'smooth_quartz')
    for x in (-7, 4): win(c, x, 3, 0, 's', 3, 3, sch, True if x > 0 else 'half', lamp=('lantern', 1))
    for z in (-12, -7): win(c, -9, 3, z, 'w', 3, 3, sch, 'half', lamp=('lantern', 1) if z == -7 else None)
    for x in (8, 9):                                                              # local +x looks west
        for z in range(-14, -3):
            t = 1 + int(3.2 * abs(float(_n(z * 1.0, x * 3., 3, 992)) - .15) + .9 * abs(abs(z + 8.5) / 5.5) ** 4 * 5)
            c.fill(x, max(2, t + 1), z, x, h, z, AIR); c.set(x, 1, z, 'water' if t < 1 else 'mossy_cobblestone')
            if t > 1: c.fill(x, 2, z, x, min(h, t), z, 'mud_bricks' if (z % 3) else 'smooth_quartz')
    # roof: what is left of it, over the north and east parts
    ro = A.roof(c, [(-10, -18, 10, 1)], h + 1, 'teja_vieja', .5, wear=.9, gables='')
    for z in range(-18, 2):
        for x in range(-10, 11):
            t = ro.at(x, z); q = ((x - 4) / 7.5) ** 2 + ((z + 9) / 6.2) ** 2 + (float(_n(x, z, 2.2, 993)) - .5) * .9
            if q < 1 and t is not None: c.fill(x, t, z, x, t, z, AIR)
    for z in (-14, -11, -8, -5): 
        c.fill(-8, h + 1, z, 8, h + 1, z, S('stripped_dark_oak_log', axis='x'))
        if z in (-11, -8): c.clear(4 + (z == -8), h + 1, z, 8, h + 1, z)
    c.set(5, 1, -9, S('dark_oak_log', axis='x')); c.set(6, 1, -9, S('dark_oak_log', axis='x')); c.set(6, 2, -10, S('dark_oak_log', axis='z')); c.set(6, 1, -10, 'mossy_cobblestone'); c.set(4, 1, -10, 'mud_bricks'); c.set(5, 1, -11, 'mud_brick_slab[waterlogged=true]')
    # gallery columns along the north
    for x in (-5, 0, 5):
        c.fill(x, 1, -13, x, h, -13, 'quartz_pillar'); c.set(x, 1, -13, 'mossy_stone_bricks')
    soak(c, -9, -17, 9, 0, 1, .75, .35, top=4)
    # the pianola and its light
    full(c, -2, -9, -1, -9, 1, 'mossy_cobblestone'); D(c, -1, 1.85, -8.5, 'stripped_mangrove_wood', (2.2, .16, 1.1)); put(c, -1, 2.0, -8.5, 'pianola', 0); light(c, -1, 4, -8, 13); c.click(-1, 2, -8.2, 'mac_pianola', 1.8, 1.8)
    F.chandelier(c, -1, h - 1, -8, 'crystal', 1); c.set(-1, h, -8, S('iron_chain', axis='y')); F.chandelier(c, -5, h, -4, 'crystal', 0)
    people.put(c, -4.2, 1.02, -6.2, 'townsman_a', yaw=-60, hand=False); people.put(c, -3.65, 1.02, -5.9, 'townswoman_a', yaw=120)                  # still dancing
    # chairs afloat, music on the lily pads, mirrors, the fallen chandelier
    q = c.frame(0, 0, 0); q.oy = c.oy + .72
    for x, z in ((2, -5), (3, -12), (-6, -11), (1, -13), (-3, -4)): F.chair(q, x, 1, z, ('north', 'east', 'south', 'west')[int(r.integers(4))], 'velvet', seat=('red', 'pink')[int(r.integers(2))], yaw=float(r.uniform(-14, 14)))
    for x, z in ((1.6, -6.7), (-3.2, -10.6), (.2, -11.6), (2.9, -8.6), (-6.2, -8.2)): c.set(math.floor(x), 2, math.floor(z), 'lily_pad'); c.item_display(x, 2.06, z, 'paper', .5, yaw=float(r.uniform(0, 360)), pitch=-90, extra='{view_range:.4f}'); note(c, x, 2.09, z - .1, '♪ ♫ ♪', 0, .5, '#2c2a28', pitch=-90)
    for z in (-10, -13): F.mirror_wall(c, -7, 3, z, 'east', 2, 0, 'gold_block', 34)
    put(c, 4.6, 1.75, -6.6, 'candelabra', 30, .4, pitch=70); D(c, 3.7, 1.72, -7.7, 'gold_block', (1.3, .06, .1), 35, 12); D(c, 3.7, 1.72, -7.7, 'gold_block', (1.3, .06, .1), 125, -9)
    c.painting(-1, 3, -15, 'south', 'macondo:carnival_queen'); F.wall_lamp(c, -4, 4, -15, 'south', 'sconce'); F.wall_lamp(c, 2, 4, -15, 'south', 'sconce'); light(c, -4, 5, -14, 11); light(c, 2, 5, -14, 10); light(c, -5, 5, -4, 11); light(c, 4, 5, -4, 9)
    # cloakroom corner on a platform by the door: hats and coats waiting for their owners
    c.fill(-7, 1, -3, -4, 1, -2, 'spruce_planks'); F.hat_stand(c, -7, 2, -2, hat='hat_panama'); F.hat_stand(c, -6, 2, -2, hat='hat_plume'); F.bench(c, -5, 2, -2, 'north', 2, 'waiting'); put(c, -6.6, 2, -2.6, 'umbrella_closed', 0, pitch=9); put(c, -4.6, 2, -2.7, 'trunk_stack', 30, .6); c.sign(-7, 4, -3, ['衣帽间', '寄存满四年', '请补交房租'], facing='east', wood='mangrove', color='white')
    # what the orchestra left behind, garlands and paper lanterns of the last carnival, the one nobody has asked
    P(c, 2.7, 1.0, -4.2, 'turks_cello', 1.9, 60, pitch=78, vr=.6); P(c, -4.6, 1, -9.9, 'turks_music_stand', 1.35, 30); P(c, 1.4, 1, -10.4, 'turks_music_stand', 1.35, -30); P(c, -3.2, 1.86, -10.6, 'turks_violin', .62, 70, pitch=84); P(c, 5.4, 1.6, -13.2, 'suitcase', .7, 30, pitch=70)
    for x, z in ((-5, -14), (-2, -11), (1.6, -14), (-5, -5), (0, -5), (4.6, -14)): P(c, x + .5, h + .98, z + .5, 'across_garland_a', 2.9, 0, hang=True, vr=.6)
    for x, z in ((-4.2, -8), (.2, -11), (2.4, -5)): P(c, x + .5, h + .98, z + .5, 'sb_farolillos', 2.8, 0, hang=True, vr=.7); light(c, math.floor(x), h - 1, z, 12)
    hung(c, -5.5, 2.6, -1, 'north', 'turks_drape_old', 3.0); hung(c, 5.5, 2.6, -1, 'north', 'turks_drape_old', 3.0); c.set(-7, 1, -9, 'mossy_cobblestone'); F.chair(c, -7, 2, -9, 'east', 'velvet', seat='pink'); people.put(c, -6.45, 2.52, -8.5, 'townswoman_b', yaw=-80, sit=True, hat=False, hand=False); c.sign(-7, 4, -8, ['还有一位', '没人请'], facing='east', wood='mangrove', color='white')
    people.put(c, 1.2, 1.02, -3.6, 'townsman_b', yaw=80, hand=False); people.put(c, .66, 1.02, -3.5, 'worker_woman', yaw=-96, hat=False)
    for i, (x, z) in enumerate(((-2.4, -5.0), (3.6, -11.2), (-5.4, -12.2), (5.8, -4.6), (.6, -13.6), (-6.2, -4.6), (4.4, -2.8))): float_candle(c, x, 1.89, z, i)
    for x, z, a in ((-1.5, -4.6, 30), (4.4, -12.4, 100), (-5.6, -10.4, 200), (2.2, -8.8, 260), (-3.4, -13.4, 320)): fish(c, x, 1.42, z, a, s=.26, swim=False)
    mould(c, -7, -15, 7, -2, 1, h - 1, .3)
    c.sign(3, 3, 1, ['今晚舞会', '请穿雨鞋'], facing='south', wood='mangrove', color='white', glow=True)
    for x, z in ((-4, -13), (3, -10), (1, -3)): fish(c, x, 1.45, z, s=.3, swim=False)
    drip(c, 2.5, 7.4, -12, 9); drip(c, -5.5, 7.2, -9.5, 13); c.emit(4, 2.05, -9, 'splash', (2.2, 0, 2.4), 0, 3, 4, 30)


# ------------------------------------------------------------------ the flooded square and the chapel at its end
def chapel(w):
    c = w.frame(-414, 61, 184, 2); h = 8; y = 1; r = w.rng; sch = 'cal_azul'
    c.fill(-8, -4, -26, 8, 0, 0, 'mossy_cobblestone'); shell(c, -8, -26, 8, 0, 0, h, 'cal', sch, .8, core='mud_bricks', floor='mossy_cobblestone', plinth=2)
    lining(c, -6, -24, 6, -2, 0, h, 'chapel', 2, .5); c.clear(-6, 1, -24, 6, h, -2); A.floor(c, -6, -19, 6, -2, 0, 'marmol'); c.fill(-6, 1, -19, 6, 1, -2, 'water')
    c.w.replace(-421, 61, 184, -407, 61, 204, ['smooth_quartz', 'polished_deepslate'], {'moss_block': 1, 'mossy_cobblestone': 1}, .16)
    c.fill(-6, 0, -24, 6, 1, -20, 'polished_andesite'); c.fill(-2, 1, -19, 2, 1, -19, S('polished_andesite_stairs', facing='north', waterlogged=True))
    f = side(c, -1, 1, 0, 's'); f.clear(0, 0, -1, 2, 4, 0); f.fill(0, 0, -1, 2, 0, 0, 'water'); f.fill(-1, 0, 0, -1, 4, 0, 'stripped_warped_hyphae'); f.fill(3, 0, 0, 3, 4, 0, 'stripped_warped_hyphae'); f.set(0, 4, 0, S('warped_stairs', facing='west', half='top')); f.set(2, 4, 0, S('warped_stairs', facing='east', half='top')); f.fill(-1, 5, 0, 3, 5, 0, 'smooth_quartz')
    f.set(-1, 5, 1, S('warped_slab')); f.set(3, 5, 1, S('warped_slab')); f.fill(0, 5, 1, 2, 5, 1, S('warped_stairs', facing='north', half='top'))
    for x in (0, 2): 
        for yy in (1, 2, 3): f.set(x, yy, -1, S('warped_trapdoor', facing='east' if x == 0 else 'west', open=True))
    for z in (-6, -11, -16):
        for s_, x in (('e', 8), ('w', -8)):
            g = side(c, x, 3, z, s_); g.clear(0, 0, -1, 1, 3, 0); A.window_arch(g, 2, 4, sch, 'round', 'light_blue_stained_glass_pane'); g.set(0, 0, -1, S('candle', candles=3, lit=True)); g.set(1, 0, -1, S('candle', candles=2, lit=True))
    for x in (-6, 5): win(c, x, 3, 0, 's', 2, 2, sch, True, lamp='lantern')
    ro = A.roof(c, [(-9, -27, 9, 1)], h + 1, WET_ZINC, 1, ridge=None, wear=.8, gables='ns', eave='spruce')
    for s, l in (('s', 0), ('n', -26)): A.roof_gables(c, ro, s, l, -8, 8, h + 1, 'smooth_quartz')
    # tower gable with the bell
    b = c.frame(0, h + 9, 0); b.fill(-3, -4, 0, 3, 7, 0, 'smooth_quartz'); b.clear(-1, 2, 0, 1, 5, 0); b.set(-1, 5, 0, S('smooth_quartz_stairs', facing='west', half='top')); b.set(1, 5, 0, S('smooth_quartz_stairs', facing='east', half='top')); b.set(0, 6, 0, 'stripped_dark_oak_log'); b.set(0, 5, 0, S('bell', attachment='ceiling', facing='north')); b.fill(-4, 0, 1, 4, 0, 1, S('warped_stairs', facing='north', half='top')); b.fill(-3, 1, 1, 3, 1, 1, S('warped_slab')); b.fill(-3, 8, 0, 3, 8, 0, S('warped_slab')); b.fill(-1, 8, 0, 1, 8, 0, 'smooth_quartz'); b.fill(-1, 9, 0, 1, 9, 0, S('warped_slab')); A.cross(b.frame(0, 9, 0), 'iron', 3); b.set(-1, 2, 0, S('lantern')); b.set(1, 2, 0, S('lantern')); c.click(.5, h + 13.6, .5, 'mac_bell', 1.4, 1.6)
    c.w.replace(-423, 74, 183, -405, 90, 185, ['smooth_quartz'], {'mushroom_stem': 3, 'stripped_oak_wood': 1}, .2)
    A.window_round(c.frame(-1, 7, 0), sch, 'light_blue_stained_glass_pane'); soak(c, -8, -26, 8, 0, 1, .75, .3, top=4)
    # inside: tie beams, one hole in the roof with the rain coming through
    for z in (-5, -10, -15, -20): c.fill(-7, h + 1, z, 7, h + 1, z, S('stripped_dark_oak_log', axis='x'))
    for x in (2, 3):
        for z in (-8, -7): t = ro.at(x, z); c.set(x, t, z, AIR)
    c.set(3, ro.at(3, -9), -9, AIR); c.emit(3, 11.5, -7, 'falling_water', (.8, 0, .8), 0, 2, 4, 26); c.emit(3, 2.02, -7, 'splash', (.8, 0, .8), 0, 2, 5, 26)
    # sanctuary: the last dry step
    F.retable(c, 0, 2, -24, 'south', wood='warped', gild='smooth_sandstone'); F.altar(c, 0, 2, -21, 'south', 3); F.side_altar(c, -5, 2, -23, 'south', saint='virgin'); put(c, -4.5, 5.0, -22.3, 'umbrella', 0, .8); F.font(c, 5, 2, -21) ; F.candle_stand(c, -3, 2, -20, 'south'); F.candle_stand(c, 3, 2, -20, 'south')
    for x, z in ((-4, -21), (0, -22), (4, -22), (0, -20)): light(c, x, 6, z, 10)
    # pews: the front ones stand, the last ones have gone boating
    for z, x, wd in ((-17, -4, 4), (-17, 4, 4), (-14, -4, 4), (-14, 4, 4), (-11, -4, 4)): full(c, x - 2, z, x + 1, z, 1, 'mud_bricks'); F.pew(c, x, 2, z, 'north', wd, 'spruce')
    q = c.frame(0, 0, 0); q.oy = c.oy + .75
    F.bench(q, 4, 1, -11, 'south', 3, 'plank'); F.bench(q, -3, 1, -5, 'west', 3, 'plank')
    put(c, 4.6, 2.55, -16.5, 'umbrella_closed', 90, .42, pitch=75); c.item_display(-3.5, 2.6, -13.4, 'book', .4, yaw=30, pitch=-90, extra='{view_range:.4f}')
    # the old priest hears the rain from his hammock
    F.hammock(c, -4, 2, -8, 'south', 'white', 4, True); people.put(c, -3.6, 2.62, -7.5, 'father_nicanor', yaw=90, sit=True); c.sign(-6, 4, -8, ['神甫在值班', '有事请划过来'], facing='east', wood='warped', color='white')
    # floating candles, in through the door and out over the square
    pts = [(-1.4, -3.2), (.6, -4.4), (2.7, -3.4), (-4.6, -3.0), (4.8, -5.2), (.1, -6.6), (1.9, -8.9), (-1.7, -8.4), (-.4, -10.2), (1.2, -11.8), (-.9, -12.9), (.7, -14.4), (-.5, -15.8), (1.4, -17.1), (5.1, -8.6), (-5.2, -10.2), (5.3, -13.0), (-1.2, -17.9), (.4, 1.6), (-1.3, 3.2), (2.1, 4.6), (-.4, 6.2), (3.6, 7.4), (-3.2, 5.6), (1.0, 9.4),
           (-3.2, -5.9), (3.6, -6.8), (-.2, -8.2), (.9, -5.6), (-2.8, -11.6), (2.6, -10.4), (-5.4, -6.4), (5.6, -3.6), (-2.2, -14.9), (2.4, -15.6), (-5.6, -12.6), (.2, -11.0), (-.3, -13.9), (3.2, -13.2), (-1.0, -6.0), (5.4, -10.4), (-4.4, 3.4), (4.6, 2.2)]
    for i, (x, z) in enumerate(pts): float_candle(c, x, 1.89, z, i, .56 + .05 * (i % 4)); (i % 3 == 0) and light(c, math.floor(x), 2, math.floor(z), 12)
    paper_boat(c, 2.6, 1.9, -5.6, 30); c.sign(3, 4, -2, ['求雨：免费', '求晴：排队'], facing='north', wood='warped', color='white'); D(c, 6.4, 3.1, -5.5, 'dark_oak_trapdoor[half=bottom]', (.9, 1, .9)); put(c, 6.35, 3.3, -5.5, 'saint_joseph_whole', 90, .5); D(c, -5.6, 3.1, -4.5, 'dark_oak_trapdoor[half=bottom]', (.9, 1, .9)); D(c, -5.6, 3.29, -4.5, 'gold_block', (.3, .2, .24)); note(c, -5.12, 3.3, -4.5, '修屋顶', -90, .5, '#3a2a18')
    F.chandelier(c, 0, h, -12, 'iron', 1); F.chandelier(c, 0, h, -5, 'iron', 1); c.sound_spot(.5, 6, -10, 'place.rain_zinc', 600, 12, .4)
    # votive ships under the beams, all bound for the altar; saints and sconces between the windows
    for x, z, s_ in ((0, -8.6, 2.1), (-3.6, -13.4, 1.7), (3.6, -4.0, 1.6), (3.4, -17.0, 1.7)): P(c, x + .5, h + .95, z, 'rain_ship', s_, 90, hang=True, vr=.8)
    for x, z, f, v in ((6, -9, 'west', 'saint_b'), (6, -14, 'west', 'saint_a'), (-6, -13, 'east', 'saint_b')): c.painting(x, 4, z, f, 'macondo:' + v)
    for x, z, f in ((6, -8, 'west'), (6, -13, 'west'), (6, -3, 'west'), (-6, -12, 'east'), (-6, -9, 'east'), (-6, -3, 'east')): F.wall_lamp(c, x, 4, z, f, 'sconce')
    mould(c, -6, -19, 6, -2, 1, h - 1, .3)
    w.mark('chapel', -413.5, 63.6, 166.5, yaw=0, pitch=-6)


def float_candle(c, x, y, z, n=1, s=.66):
    """A lit candle on a scrap of wood, afloat."""
    P(c, x, y - .05, z, 'rain_candles_' + 'abc'[n % 3], s, float(c.w.rng.uniform(0, 360)), vr=.9)


def square(w):
    """Square of water with a dead almond, the colonel's cart stuck on its mud bank, the procession that asks for half a day of sun."""
    r = w.rng
    walk(w, -414, 155, -413, 183); reserve(-428, 155, -400, 186, 0)
    # the mud bank with the cart
    for x in range(-410, -400):
        for z in range(161, 173):
            d = ((x + 404.5) / 5.2) ** 2 + ((z - 167) / 5.2) ** 2 + (float(_n(x, z, 2.2, 995)) - .5) * .5
            if d < 1: w.fill(x, 60, z, x, 62, z, 'mud'); w.set(x, 62, z, 'mud' if r.random() < .75 else 'muddy_mangrove_roots'); w.height[z + 512, x + 512] = 62
    c = w.frame(-405, 63, 167, 1); F.cart(c, 0, 0, 0, 'south', load=None)
    D(c, .5, .82, .3, 'dark_oak_planks', (.86, .52, 2.3)); D(c, .5, 1.34, .3, 'dark_oak_planks', (.62, .16, 2.1)); D(c, .5, 1.5, .3, 'gold_block', (.1, .03, 1.2)); D(c, .5, 1.5, .0, 'gold_block', (.5, .03, .1)); D(c, .86, 1.32, .4, 'red_wool', (.06, .24, 1.0), view=.8); D(c, .14, 1.32, .4, 'yellow_wool', (.06, .24, 1.0), view=.8)
    for i, (dx, dz, a, p) in enumerate(((-.2, -.5, 80, 20), (.4, .3, 95, -14), (.9, .9, 70, 24), (.2, 1.3, 100, -18), (.7, -.8, 88, 12))): D(c, dx + .1, 1.62 + i * .035, dz, 'big_dripleaf[facing=south]', (1.2, .28, 1.5), a, p, view=1.1)          # banana leaves over it
    for dz in (3.4,): w.animal(*c.ptc(-.25, 0, dz), 'cow', yaw=90, extra='{variant:"minecraft:warm",Silent:1b}'); w.animal(*c.ptc(1.25, 0, dz), 'cow', yaw=90, extra='{variant:"minecraft:warm",Silent:1b}')
    w.sign(-407, 63, 164, ['赫里内勒多', '马尔克斯上校', '暂停于此'], rot=6, wood='dark_oak', color='white')
    # dead almond with a lantern, a hen, a hat
    flora.dead_tree(w, -424, 61 if w.ground(-424, 165) < 62 else w.ground(-424, 165), 165, size=1.0); post_lamp(w, -417, 160, h=4, arm='east'); post_lamp(w, -410, 178, h=4, arm='west'); post_lamp(w, -421, 175, h=4, arm='east')
    # the procession for the sun, along the boards towards the chapel
    L = [('child_boy', None, '{id:"minecraft:sunflower",count:1}'), ('nun', None, '{id:"minecraft:candle",count:1}'), ('townswoman_a', 1, None), ('townsman_a', 1, None), ('worker_woman', 1, None)]
    for i, (who, umb, hand) in enumerate(L):
        x = -413.5 + (.05 if i % 2 else 1.0) - .5; z = 176 - i * 1.9; people.put(w, x, 63.5, z, who, yaw=float(r.uniform(-6, 6)), hand=hand if hand else False if umb else True)
        if umb: put(w, x + .32, 64.55, z + .2, 'umbrella', float(r.uniform(0, 90)), .55, pitch=float(r.uniform(-6, 6)))
    for i, (who, umb) in enumerate((('worker', 'umbrella'), ('child_girl', None), ('worker', 'rain_umb_red'), ('townsman_b', None), ('child_boy', None), ('worker_woman', 'umbrella'))):          # the end of the line, in oilskins
        x = -413.95 if i % 2 else -413.05; z = 166.4 - i * 1.55; people.put(w, x, 63.5, z, who, yaw=float(r.uniform(-9, 9)), hat=False, hand=False if umb else '{id:"minecraft:candle",count:1}'); oiled(w, YELLOW, i not in (2, 3))
        if umb: P(w, x + .34, 64.5, z + .2, umb, 1.25, float(r.uniform(0, 90)), pitch=float(r.uniform(-6, 6)), vr=1.)
    # the sun itself, carried on two poles
    D(w, -413.0, 65.55, 178.2, 'gold_block', (.95, .95, .12), 0, view=1.2)
    for i in range(12):
        a = i * math.pi / 6; D(w, -413 + .82 * math.cos(a), 66.02 + .82 * math.sin(a) - .09, 178.2, 'yellow_concrete', (.2, .2, .08), 0, view=1.2)
    D(w, -413, 63.5, 178.2, 'stripped_spruce_log', (.12, 2.1, .12), view=1.2); w.text(-413, 65.72, 178.13, '晴', 2.6, 180, color='#7a3a10', extra='{view_range:.8f}'); w.text(-413, 65.72, 178.27, '晴', 2.6, 0, color='#7a3a10', extra='{view_range:.8f}'); people.put(w, -413.4, 63.5, 178.6, 'townsman_b', yaw=0); 
    for x, z, a in ((-419.5, 158.4, 40), (-409.4, 176.4, 120), (-423, 172, 10), (-398.5, 157.6, 90)): boat(w, x, z, ('spruce_boat', 'oak_boat', 'dark_oak_boat', 'jungle_boat')[int(r.integers(4))], a)
    red_lilies(w)


def red_lilies(w):
    """What is left of a horse, grown over with red lilies, on the edge of the square."""
    r = w.rng; X, Z = -423, 179
    for x in range(X - 3, X + 4):
        for z in range(Z - 2, Z + 3):
            if ((x - X) / 3.4) ** 2 + ((z - Z) / 2.4) ** 2 < 1.05 and w.name(x, 62, z) in ('water', 'mud', 'air'): w.fill(x, 60, z, x, 62, z, 'mud'); w.height[z + 512, x + 512] = 62
    P(w, X + .5, 62.96, Z + .5, 'rain_horse', 3.1, 14, vr=1.2)
    for x, z, q in ((-2.6, 1.7, 1.1), (2.7, 1.5, 1.2), (1.6, -1.7, 1.0), (-1.4, -1.6, 1.15), (3.2, -.4, .95)): P(w, X + .5 + x, 63, Z + .5 + z, 'rain_lilies', q, float(r.uniform(0, 360)), vr=1.)
    for dx, dz in ((-3, 0), (0, -2), (1, 2), (-2, -2), (3, 1)):
        x, z = X + dx, Z + dz
        if w.name(x, 62, z) == 'mud' and w.is_air(x, 63, z): w.set(x, 63, z, 'red_tulip' if r.random() < .75 else 'poppy')


# ------------------------------------------------------------------ the end of the street: a jetty into the great swamp, one dry chair
def jetty(w):
    walk(w, -465, 144, -468, 154, gaps=0); walk(w, -469, 148, -486, 150, gaps=.03)
    for x in (-472, -480): post_lamp(w, x, 151 if x == -472 else 147, h=3, arm='north' if x == -472 else 'south')
    c = w.frame(-489, 63, 149)
    for x in range(-3, 3):
        for z in range(-2, 3): c.set(x, 0, z, S('spruce_slab' if (x + z) % 3 else 'oak_slab', type='top'))
    piles(c, -3, -2, 2, 2, -1, 5); reserve(-494, 145, -484, 153, 1)
    for x in (-3, 2):
        for z in (-2, 2): c.fill(x, 1, z, x, 3, z, 'spruce_fence')
    A.roof(c, [(-4, -3, 3, 3)], 4, ['spruce', 'mud', 'spruce', 'mossy', 'dark_oak', 'mud', 'spruce', 'mud'], .5, ridge=None, wear=.6)
    c.set(2, 0, 0, S('spruce_stairs', facing='west')); c.fill(-1, 3, 0, -1, 3, 0, S('lantern', hanging=True)); c.set(-1, 4, 0, 'spruce_planks')
    F.rug(c, -2, -1, 0, 1, 1, 'rose'); put(c, -.6, 1, .5, 'bentwood_chair', 90, .72); F.table_round(c, -1, 1, -2, cloth='white'); put(c, -.4, 1.96, -1.4, 'coffee_cup'); c.emit(-.4, 2.1, -1.4, 'white_smoke', (.02, .02, .02), 0, 1, 14, 20); put(c, .35, 1, -1.5, 'umbrella_closed', 0, pitch=8); c.item_display(-.66, 1.75, .5, 'book', .42, yaw=40, pitch=-90, extra='{view_range:.5f}')
    c.sign(3, 1, 1, ['唯一一把', '干椅子', '请坐'], rot=12, wood='spruce', color='white')
    boat(w, -485, 146.6, 'oak_boat', 100); w.click(-489.6, 64, 149.5, 'mac_dry_chair', .9, 1.4)
    c.set(3, 0, 1, S('spruce_planks')); w.mark('last_chair', -485.5, 63.6, 149.5, yaw=90, pitch=2)


# ------------------------------------------------------------------ on the way to the ark
def wayside(w):
    """Two stops on the long boardwalk: a door whose house has left, and the ferry stop."""
    walk(w, -424, 101, -421, 103, gaps=0); reserve(-431, 98, -421, 106, 0); c = w.frame(-424, 63, 102)
    for z in (-1, 1): c.fill(-1, 0, z, -1, 3, z, 'stripped_mangrove_wood')
    c.set(-1, 0, 0, 'spruce_planks'); c.set(-1, 3, 0, S('mangrove_slab', type='top')); c.fill(-1, 4, -1, -1, 4, 1, S('mangrove_slab')); c.door(-1, 1, 0, 'west', 'mangrove', 'left', False)
    for z in (-1, 1): c.set(0, 3, z, S('mangrove_stairs', facing='west', half='top'))
    P(c, .5, 2.95, 1.75, 'house_farol', .9, -90, hang=True, vr=1.); light(c, 0, 2, 0, 13); D(c, .55, .5, .5, 'brown_wool', (.6, .04, 1.1), view=.6); P(c, .5, .5, 1.45, 'across_boots', .42, -80, vr=.6); c.sign(0, 1, -1, ['房子先走了', '门等它回来'], facing='east', wood='mangrove', color='white'); note(c, .04, 2.72, .5, '请敲门', -90, .6, '#f0dcb0')
    for x, z in ((-4, 0), (-6, 2)): w.fill(-424 + x, w.ground(-424 + x, 102 + z) + 1, 102 + z, -424 + x, 62, 102 + z, 'spruce_log'); w.set(-424 + x, 63, 102 + z, S('spruce_slab'))
    F.hat_stand(A_shift(c, -.5), -4, 1, 0, hat='hat_panama'); P(c, -5.5, .5, 2.5, 'wicker_rocking_chair', 1.25, -70, vr=.8)                 # behind it: the hall stand and the rocking chair, still in their places
    # ferry stop
    walk(w, -418, 82, -415, 86, gaps=0); reserve(-419, 80, -413, 88, 0); c = w.frame(-416, 63, 84, 1)
    for x in (-2, 2): c.fill(x, 0, -1, x, 3, -1, 'spruce_fence'); c.fill(x, 0, 1, x, 3, 1, 'spruce_fence')
    for x in range(-3, 4):
        for z in range(-2, 3): c.set(x, 4, z, S(('andesite', 'waxed_weathered_cut_copper', 'andesite', 'mossy_cobblestone', 'polished_andesite', 'waxed_exposed_cut_copper', 'andesite')[x + 3] + '_slab', type='bottom' if z < 0 else 'top'))
    q = A_shift(c, -.5); F.bench(q, 0, 1, -1, 'south', 3, 'waiting'); people.put(q, -.4, 1.52, -.5, 'townsman_a', yaw=4, sit=True, hand=False); oiled(q, YELLOW, False); put(q, 1.3, 1, -.4, 'suitcase', 20, .62); P(q, 1.5, 1, -.9, 'rain_umb_sky', .9, 0, pitch=176, vr=.8)
    c.sign(3, 1, 1, ['渡船站', '班次：有水就有', '末班：雨停时'], rot=2, wood='spruce', color='white'); put(c, 0, 3.0, -1.3, 'wall_clock', 0, .6, on='wall'); P(c, .5, 3.95, .4, 'house_farol', .8, 0, hang=True, vr=1.); light(c, 0, 3, 0, 13)


# ------------------------------------------------------------------ the ark
def _hull(x, y):
    """Half breadth of the ark at length x (-21 bow .. 20 stern) and height y (0 keel .. 8 rail)."""
    t = (x + 21 - (8 - np.clip(y, 0, 8)) * .62 * np.clip(-x / 21., 0, 1)) / 41.; b = 5.7 * np.clip(t / .34, 0, 1) ** .74 * (1 - .22 * np.clip((t - .78) / .22, 0, 1) ** 2); sec = .52 + .48 * np.clip(y / 6., 0, 1) ** .55
    return np.where((t < 0) | (t > 1), -1, b * sec)


def _sheer(x):
    t = (x + 21) / 41.; return 7.4 + 2.6 * np.clip(1 - t / .32, 0, 1) ** 1.7 + 1.3 * np.clip((t - .72) / .28, 0, 1) ** 1.5


def ark(w):
    c = w.frame(-418, 61, 57); r = w.rng; reserve(-441, 48, -394, 67, 1)
    c.w.fill(-440, 63, 50, -396, 75, 64, AIR)
    body = lambda x, y, z: (np.abs(z) <= _hull(x, y)) & (y <= _sheer(x)) & (y >= -.6 - .5 * np.clip((x + 21) / 10, 0, 1) + 1.6 * np.clip(-(x + 14) / 7, 0, 1))
    void = lambda x, y, z: (np.abs(z) <= _hull(x, y) - 1.05) & (y > 1.4) & (x > -17.5) & (x < 18.6)
    smooth.smooth(c, -22, -1, -7, 21, 11, 7, body, {'full': {'spruce_planks': 14, 'dark_oak_planks': 1}, 'stairs': 'spruce_stairs', 'slab': 'spruce_slab'}, hollow=void)
    zz, yy, xx = np.meshgrid(np.arange(-6, 7), np.arange(2, 7), np.arange(-18, 19), indexing='ij')
    m = void(xx, yy, zz).ravel(); c.paint(xx.ravel()[m], yy.ravel()[m], zz.ravel()[m], AIR)
    m2 = (np.abs(zz) <= _hull(xx, 6.) - 1.05) & (yy == 6); m2 = m2.ravel(); c.paint(xx.ravel()[m2], yy.ravel()[m2], zz.ravel()[m2], 'spruce_planks')                       # deck
    m3 = (void(xx, 2., zz) & (yy == 2)).ravel(); c.paint(xx.ravel()[m3], yy.ravel()[m3] - 1, zz.ravel()[m3], 'spruce_planks')
    for x in range(-20, 21):                                                       # wales and moss
        for s_ in (-1, 1):
            for y in (0, 1, 2, 5):
                h = float(_hull(np.array(float(x)), np.array(float(y)))); z = int(round(h)) * s_
                for zq in (z, z - s_):
                    if bl_full(c, x, y, zq) and abs(zq) >= abs(z) - 1 and not bl_full(c, x, y, zq + s_):
                        if y == 5: c.set(x, y, zq, S('stripped_dark_oak_log', axis='x'))
                        elif y < 2 and r.random() < (.8, .55)[y]: c.set(x, y, zq, ALGAE[int(r.integers(5))])
    for x in range(-14, 18, 4):                                                     # shores
        for s_ in (-1, 1):
            z = int(round(float(_hull(np.array(float(x)), np.array(5.))))) * s_
            if x not in (-2, 2): A.slat(c, (x + .5, 4.6, z + .5 + s_ * .6), (x + .5, .2, z + .5 + s_ * 3.6), 'spruce_log', .22, .22, 1.4)
    # a stretch of the stern is still without planks: the timber ran out
    for x in range(13, 18):
        for y in (3, 4):
            for s_ in (-1,):
                h = int(round(float(_hull(np.array(float(x)), np.array(float(y)))))) * s_
                for zq in (h, h - s_, h + s_):
                    if not c.is_air(x, y, zq) and abs(zq) >= 3: c.set(x, y, zq, AIR if x % 2 else 'stripped_spruce_log')
    # rail
    for x in range(-17, 19):
        for s_ in (-1, 1):
            z = int(round(float(_hull(np.array(float(x)), np.array(7.))) - .55)) * s_
            if c.is_air(x, 7, z) and not c.is_air(x, 6, z): c.set(x, 7, z, 'spruce_fence')
    # the way in through the side
    zq = 6
    for z in range(3, 8): c.clear(-1, 2, z, 0, 3, z)
    c.fill(-1, 1, 3, 0, 1, 7, 'spruce_planks'); c.fill(-2, 2, 5, -2, 4, 5, 'stripped_dark_oak_log'); c.fill(1, 2, 5, 1, 4, 5, 'stripped_dark_oak_log'); c.fill(-2, 4, 5, 1, 4, 5, S('stripped_dark_oak_log', axis='x')); c.sign(2, 3, 6, ['成对登船', '单身请等', '下一场'], facing='south', wood='dark_oak', color='white') if bl_full(c, 2, 3, 5) else c.sign(1, 3, 6, ['成对登船', '单身请等', '下一场'], facing='south', wood='dark_oak', color='white')
    _ark_hold(c); _ark_house(c)
    # mast with a lantern and a weathercock, a pile of timber, the plank ways
    c.fill(-10, 7, 0, -10, 16, 0, 'stripped_spruce_log'); c.fill(-10, 17, 0, -10, 19, 0, 'spruce_fence'); c.set(-10, 20, 0, S('lantern')); c.fill(-10, 13, -3, -10, 13, 3, 'spruce_fence')
    A.rope(c, (-9.5, 19, .5), (-19.5, 10.4, .5), .3, 'brown_terracotta', .05); A.rope(c, (-9.5, 16, .5), (3.5, 12.6, .5), .5, 'brown_terracotta', .05); A.cloth(c, (-9.3, 13.4, .5), (-5.4, 10.6, .5), 5.4, ['white_wool', 'light_gray_wool', 'white_wool'], .4)
    F.dove(c, -9.5, 13.98, 2.4, 60)
    walk(w, -420, 143, -419, 64); walk(w, -418, 70, -366, 71); walk(w, -418, 72, -418, 72)
    for x, z in ((-420, 122), (-419, 100), (-420, 82), (-404, 72), (-388, 69)): post_lamp(w, x - (1 if x == -420 else -1 if x == -419 else 0), z, h=3)
    c.emit(3, 14.6, -1.5, 'campfire_cosy_smoke', (.05, 0, .05), .01, 1, 16, 60)


def _ark_hold(c):
    """Hold: stalls on both sides of a gangway, two of everything he could catch."""
    r = c.w.rng; y = 2
    for x in range(-14, 18, 3): D(c, x + .5, 5.72, .5, 'stripped_dark_oak_log[axis=z]', (.3, .28, 8.6), view=.6)
    for x in (-11, -5, 2, 8, 14): c.set(x, 5, 0, S('lantern', hanging=True))
    stalls = [(4, 1, 'pig', '{variant:"minecraft:warm",Silent:1b}', ['猪 两头', '一头不想走']), (8, 1, 'chicken', '{variant:"minecraft:warm",Silent:1b}', ['鸡 两只', '都是母鸡']), (12, 1, 'cat', None, ['猫 两只', '互相不承认']),
              (4, -1, 'frog', None, ['青蛙 两只', '来串门的']), (8, -1, 'turtle', '{Silent:1b}', ['乌龟 两只', '最早出的门']), (12, -1, None, None, ['蛇 两条', '请勿抚摸']), (-4, -1, 'parrot', None, ['鹦鹉 两只', '在吵架']), (-8, -1, None, None, ['凤凰 缺货', '独角兽 缺货'])]
    for x, s_, kind, ex, txt in stalls:
        z0, z1 = (2, 4) if s_ > 0 else (-4, -2)
        for xx in (x - 1, x + 3):
            for z in range(z0, z1 + 1):
                if c.is_air(xx, y, z): c.set(xx, y, z, 'spruce_fence')
        front = 2 if s_ > 0 else -2
        for yy in (.42, .86): A.slat(c, (x - .4, y + yy, front + .5), (x + 3.4, y + yy, front + .5), 'stripped_spruce_log', .1, .12, .6, 8)
        for xx in range(x, x + 3):
            for z in range(z0 if s_ < 0 else z0 + 1, (z1 if s_ > 0 else z1 - 1) + 1):
                if c.is_air(xx, y, z): c.set(xx, y - 1, z, 'hay_block' if r.random() < .75 else 'packed_mud')
        c.set(x - 1, y + 1, front, 'spruce_fence'); _peg(c, x + 1.5, y + 1.08, front + .5, txt, 0 if s_ < 0 else 180)
        cz = 3.4 if s_ > 0 else -2.4 + -.6
        for i in range(2):
            px, pz, a = x + .75 + i * 1.5, cz + (.1 if i else -.15), float(r.uniform(-50, 50)) + (180 if s_ > 0 else 0)
            if kind == 'cat': c.animal(px, y + .06, pz, 'cat', yaw=a, extra='{variant:"minecraft:%s",Sitting:1b,Silent:1b}' % ('calico' if i else 'tabby'))
            elif kind == 'frog': c.animal(px, y + .06, pz, 'frog', yaw=a, extra='{variant:"minecraft:%s",Silent:1b}' % ('warm' if i else 'temperate'))
            elif kind == 'parrot': c.animal(px, y + .06, pz, 'parrot', yaw=60 if i else -60, extra='{Variant:%d,Silent:1b}' % (0 if i else 3))
            elif kind: c.animal(px, y + .06, pz, kind, yaw=a, extra=ex)
            elif '蛇' in txt[0]: put(c, px, y + .06, pz, 'snake', a)
    # ladder deck to deck, stores in the bow
    for i in range(4): c.set(-6 - i, y + i, 1, S('spruce_stairs', facing='west')); i and c.fill(-6 - i, y, 1, -6 - i, y + i - 1, 1, 'spruce_planks')
    c.clear(-9, 6, 1, -7, 6, 1); c.set(-10, 6, 1, 'spruce_planks')
    for z in (0, 2): c.fill(-9, 7, z, -7, 7, z, 'spruce_fence')
    c.set(-6, 7, 0, 'air')
    for x, z, k in ((-13, 1, 'maize'), (-13, 0, 'rice'), (-14, 0, 'closed'), (-12, -2, 'beans'), (-13, -1, 'closed')): F.sack(c, x + .5, y, z + .5, k)
    F.crates(c, -12, y, 2, 2, 1, 2, 'mango'); put(c, -14.4, y, .6, 'trunk_stack', 90, .7); D(c, -11.5, y, -1.5, 'barrel[facing=up]', (.8, .9, .8), view=.5); D(c, 1.5, y, -3.4, 'water_cauldron[level=3]', .9, view=.5); F.field_tools(c, 1, y, -4, 'south', 2) if bl_full(c, 1, y, -5) else None
    for x, z in ((-3, 3), (2, 3)): D(c, x + .5, y, z + .5, 'hay_block', (.9, .8, .9), 12, view=.5)
    put(c, 16.4, y, -1.4, 'ants_trail', 90, .5); put(c, 15.4, y, -1.4, 'ants_trail', 90, .5); _peg(c, 16.2, y + .9, .9, ['蚂蚁 若干', '自己上来的'], 180); _peg(c, -3.2, y + 1.6, 1.9, ['鱼：不收', '它们不需要'], 180); _peg(c, 2.6, y + 1.3, -1.6, ['蚊子 两只', '（跑了一只）'], 0)
    # stern: casks, coiled rope, the crew's hammock; food hung from the beams, blankets over the rails
    F.barrels(c, 17, y, 0, 'west', 3, 2); D(c, 15.4, y, 2.6, 'brown_terracotta', (.7, .12, .7), 10, view=.5); D(c, 15.4, y + .12, 2.6, 'packed_mud', (.55, .12, .55), 40, view=.5); D(c, 15.4, y + .24, 2.6, 'brown_terracotta', (.4, .1, .4), 70, view=.5); c.prop(0.5, y + 1.75, -2.6, 'hammock_white', (1.0, 1, 1), 0, extra='{view_range:.5f}')
    for i, x in enumerate((-9.6, -3.4, 3.6, 6.4, 9.6, 12.6)): put(c, x, 5.96, (-1.2, 1.3, -1.1, 1.2, -1.25, 1.1)[i], 'banana_stem' if i % 2 else 'fish_string', i * 40, .46, on='ceiling')
    for x, z, k in ((7.5, 2.5, 'red_wool'), (15.5, 2.5, 'light_blue_wool'), (11.5, -1.5, 'yellow_wool'), (-4.5, -1.5, 'brown_wool')): D(c, x, y + .35, z, k, (.8, .78, .2), view=.5)
    D(c, 16.9, y + 2.3, -2.2, 'birch_planks', (.06, .8, 1.2), 0, view=.5); note(c, 16.84, y + 2.75, -2.2, '载重：全世界\n实载：十七只\n蚂蚁不报数', 90, .5, '#3a2a1c')
    for x in (-12, -8, -2, 5, 11, 16): light(c, x, 4, 0, 11)
    for x in range(-13, 18, 3):                                                       # ribs
        for s_ in (-1, 1): z0, z1 = (float(_hull(np.array(float(x)), np.array(v))) - .72 for v in (2., 5.6)); A.slat(c, (x, 2, .5 + s_ * z0), (x, 5.7, .5 + s_ * z1), 'stripped_dark_oak_log', .3, .3, .6, 8)
    F.rug(c, 3, -1, 12, 1, y, 'wayuu', 'stripes'); F.table(c, 2, y, -2, 'south', 3, 1, 'spruce', 'trestle'); P(c, 2.2, y + 1.05, -1.5, 'vil_plan', .8, 8); P(c, 3.3, y + 1.05, -1.55, 'rain_ship', .72, 0); P(c, 1.3, y + 1.05, -1.6, 'oil_lamp', .5, 0); light(c, 1, y + 2, -2, 13); _peg(c, 2.4, y + 1.05, -2.2, ['模型：会浮', '大的：还没试'], 0)
    for x, k, s_ in ((-8.4, 'bird_cage_small', .62), (-7.2, 'bird_cage_small', .62), (4.9, 'bird_cage_tall', 1.2), (6.0, 'bird_cage_tall', 1.2), (10.8, 'bird_cage_small', .66), (12.0, 'bird_cage_small', .66)): P(c, x, 5.95, -.95 if x > 0 else 1.0, k, s_, x * 40, hang=True, vr=.6)
    for x, k, s_ in ((-10.4, 'vil_herbs', .9), (-5.0, 'house_garlic', .6), (-12.6, 'yard_onions', .6), (-2.8, 'house_hams', 1.3)): P(c, x, 5.95, -1.0, k, s_, 0, hang=True, vr=.6)
    F.rug(c, -13, -1, -6, 0, y, 'straw', 'stripes'); P(c, 16.2, y, -1.9, 'macaw_perch', 1.5, 60); P(c, 16.4, y, 1.9, 'macaw_perch', 1.45, 120)
    for z, a in ((-1.05, 84), (2.05, 98)): c.animal(14.6, y, z, 'donkey', yaw=a, extra='{Silent:1b}')
    _peg(c, 13.1, y + 1.0, -2.2, ['驴 两头', '木料是他俩拉的'], 90); P(c, -.6, y, -2.6, 'rain_bowls', .9, 30); P(c, -10.4, y, -1.4, 'yard_pail', .45, 0); hung(c, -12.4, y + .9, -2.6, 'south', 'rain_oilskins', 1.5); P(c, 5.5, y, -.9, 'house_broom', 1.3, 60)
    for x, z, k, a in ((-12.6, -1.6, 'goat', 100), (-11.6, 2.6, 'goat', 60), (-15.6, .8, 'sheep', 90), (-14.2, -.4, 'sheep', 130)): c.animal(x, 7, z, k, yaw=a, extra='{Silent:1b}')
    for x, z, a in ((-6.5, 9.4, 96), (-11.8, 10.2, 84)): put(c, x, 1.52, z, 'crocodile', a, .9)
    c.w.sign(-421, 64, 67, ['鳄鱼 两条', '不买票', '一直跟着'], rot=12, wood='spruce', color='white') if not c.w.is_air(-421, 63, 67) else c.w.sign(-420, 64, 67, ['鳄鱼 两条', '不买票', '一直跟着'], rot=12, wood='spruce', color='white')


def _peg(c, x, y, z, txt, yaw):
    """Little painted board on a stake."""
    D(c, x, y, z, 'birch_planks', (.95, .42, .05), yaw, view=.5); a = math.radians(yaw); dx, dz = -math.sin(a) * .032, math.cos(a) * .032
    for i, t in enumerate(txt): note(c, x + dx, y + .22 - i * .19, z + dz, t, yaw, .62, '#3a2a1c')


def _ark_house(c):
    """House on the deck: the library of the man who read too much, and his galley."""
    r = c.w.rng; y = 7; Y = 6
    c.fill(-4, Y + 1, -4, 15, Y + 5, 4, 'spruce_planks')
    for a in ((-4, -4, 15, -4, 'n'), (-4, 4, 15, 4, 's'), (-4, -4, -4, 4, 'w'), (15, -4, 15, 4, 'e')): A.wall(c, *a[:4], Y + 1, 4, 'clapboard', 'almagre', .6, a[4])
    c.clear(-3, Y + 5, -3, 14, Y + 5, 3); c.fill(-4, Y + 5, -4, 15, Y + 5, 4, 'spruce_planks')
    L, G = (-2, -2, 6, 2), (9, -2, 13, 2); cut(c, *G, Y, 4, 'boards', 'tablas', wet=.1); cut(c, *L, Y, 4, 'cream', 'tablas_z', wet=.1)
    ceiling(c, *L, Y, 4, 'spruce_planks', 'stripped_dark_oak_log', stain=0); ceiling(c, *G, Y, 4, 'spruce_planks', stain=0)
    entry(c, -4, y, 0, 'w', 1, 3, 'almagre', open=True, top='glass', glass='orange_stained_glass_pane'); gap(c, 7, 0, 8, 0, Y, 2, facing='east')
    for x in (0, 3): win(c, x, y + 1, 4, 's', 2, 2, 'almagre', True, lamp='lantern' if x == 0 else None); win(c, x + 1, y + 1, -4, 'n', 2, 2, 'almagre', True, lamp='lantern' if x else None)
    win(c, 11, y + 1, 4, 's', 1, 2, 'almagre', True, lamp='lantern'); win(c, 15, y + 1, 0, 'e', 1, 2, 'almagre', True, lamp='lantern')
    ro = A.roof(c, [(-5, -5, 16, 5)], Y + 5, 'tabla', 1, ridge=None, wear=.5, gables='ew')
    for s, l in (('w', -4), ('e', 15)): A.roof_gables(c, ro, s, l, -4, 4, Y + 5, 'spruce_planks')
    c.fill(3, ro.at(3, -2), -2, 3, 13, -2, 'bricks'); c.set(3, 14, -2, 'brick_wall')
    # library
    F.bookcase(c, 5, y, -2, 'south', 3, 3, gaps=.2); F.bookcase(c, 6, y, 2, 'west', 1, 3, gaps=.2)
    F.desk(c, 1, y, -2, 'south', items=('oil_lamp',), w=3); light(c, 1, y + 2, -2, 12); F.chair(c, 1, y, -1, 'north', 'cane'); people.put(c, 1.5, y + .52, -.4, 'aureliano_babilonia', yaw=180, sit=True, hand=BOOK)
    c.lectern(-2, y, -2, 'east', '造船说明', '读得太多的人', ['长三百肘，宽五十肘，高三十肘。\n\n我量了量自己的胳膊。\n短了。\n\n改成长四十步。', '每样一公一母。\n\n抓到两只鸡，后来才知道都是母的。\n\n书上没说抓错了怎么办。', '第一年：邻居笑。\n第二年：邻居笑。\n第三年：邻居借梯子。\n第四年：邻居问还有没有铺位。', '船造好了。\n\n它没有浮起来。\n\n水还差一肘。\n再等等。'])
    c.painting(2, y + 1, 2, 'north', 'macondo:flat_earth_orange'); F.rug(c, -1, 0, 4, 1, y, 'blue'); F.book_piles(c, 4, y, 2, 2, 1, .9); put(c, -1.2, y, 2.4, 'telescope', 200, .8); put(c, 4.6, y, -.6, 'book_stack', 40, .5); F.globe(c, 2.5, y + 1.06, -1.5, .4); put(c, .3, y + 1.06, -1.4, 'compass_box', 10, .32)
    F.chandelier(c, 2, y + 3, 0, 'wheel', 0); scatter(c, -1, 0, 4, 2, y + .02, ['paper', 'book', 'map', 'paper', 'feather'], 9, .32); put(c, -1.3, y, -.2, 'astrolabe', 90, .5)
    # galley
    F.hearth(c, 10, y, -2, 'south'); F.shelf_row(c, 13, y + 1, -1, 'west', 2, 2, 'spruce', ('wheat_seeds', 'pumpkin_seeds', 'melon_seeds', 'beetroot_seeds', 'cocoa_beans'), 1); F.bed_simple(c, 9, y, 2, 'north', 'white', 'cyan'); F.table(c, 13, y, 1, 'west', 2, 1); F.barrels(c, 13, y, -2, 'south', 1, 1); F.sack(c, 12.5, y, -1.6, 'flour', .8); F.water_jars(c, 9, y, -2, 'south'); F.rug(c, 10, 0, 11, 1, y, 'straw', 'stripes'); put(c, 13.5, y + 1.05, 1.0, 'coffee_pot', 60); put(c, 13.4, y + 1.05, 2.1, 'bread_basket', 90)
    c.sign(13, y + 2, 2, ['种子每样', '两粒'], facing='west', wood='dark_oak', color='white'); put(c, 11.5, Y + 4.9, .5, 'fish_string', 0, .6, on='ceiling'); F.crucifix(c, 9, y + 1, -1, 'east')
    for x, z in ((-1, 1), (4, 0), (11, 0)): light(c, x, y + 3, z, 9)
    hung(c, 12.9, y + 1.5, 3, 'north', 'calendar', .75); hung(c, 1.8, y + 1.3, 9, 'east', 'house_small_frames_3', .8); P(c, 12.2, Y + 4.9, -.6, 'vil_herbs', .8, 0, hang=True); P(c, 9.6, Y + 4.9, .4, 'house_garlic', .6, 0, hang=True); P(c, 11.6, y, 1.7, 'across_boots', .42, 40); hung(c, 3.9, y + 1.2, 3, 'north', 'rain_oilskins', 1.5)
    for a, p in ((L, 'cream'), (G, 'boards')): rails(c, *a, Y, 4, p)


# ------------------------------------------------------------------ the company's picnic and its machine to stop the rain
def rain_machine(w):
    X, Z = -358, -16; r = w.rng; gy = 66
    for x in range(X - 13, X + 11):
        for z in range(Z - 14, Z + 15):
            d = ((x - X + 1) / 11.5) ** 2 + ((z - Z) / 13.5) ** 2 + (float(_n(x, z, 4, 1001)) - .5) * .3
            if d < 1:
                g = w.ground(x, z)
                if g < gy: w.fill(x, g, z, x, gy, z, 'dirt')
                w.fill(x, gy + 1, z, x, gy + 12, z, AIR); w.set(x, gy, z, 'grass_block' if d < .86 and r.random() < .93 else 'mud'); w.height[z + 512, x + 512] = gy; KEEP[z + 512, x + 512] = True
    for x in range(X - 19, X + 14):                                                # ease the ground round the lawn
        for z in range(Z - 21, Z + 22):
            d = ((x - X + 1) / 11.5) ** 2 + ((z - Z) / 13.5) ** 2 + (float(_n(x, z, 4, 1001)) - .5) * .3
            if 1 <= d < 2.1 and x <= -345:
                g = w.ground(x, z); t = int(round(gy + (g - gy) * min(1, (d - 1) / 1.0)))
                if t > g: w.fill(x, g, z, x, t - 1, z, 'dirt'); w.set(x, t, z, 'grass_block'); w.height[z + 512, x + 512] = t
                elif t < g: w.fill(x, t + 1, z, x, g + 1, z, AIR); w.set(x, t, z, 'grass_block'); w.height[z + 512, x + 512] = t
    c = w.frame(X, gy, Z)
    # stone path, sods floating off, puddles in the lawn
    for x, z in ((8, 2), (7, 2), (6, 3), (5, 3), (4, 3), (3, 4), (2, 4), (1, 4), (0, 4), (-1, 3), (-2, 2)): c.set(x, 0, z, S('polished_andesite'))
    for x, z in ((3, 9), (4, 9), (-6, 7), (-7, 7), (-7, 8), (6, -6), (5, -7), (-1, 10), (0, 7)): shallow(w, X + x, Z + z, gy, 'mud_brick_slab')
    # tables of the picnic: parasols against the wrong weather
    for i, (x, z, a) in enumerate(((-5, 5, 10), (2, 8, 50), (5, -2, 80))):
        put(c, x + .5, 1, z + .5, 'parasol_white_table', a)
        for k_ in range(3 - i % 2):
            b = a + 120 * k_ + 30; bx, bz = x + .5 + 1.35 * math.cos(math.radians(b)), z + .5 + 1.35 * math.sin(math.radians(b)); fallen = (i + k_) % 3 == 2
            put(c, bx, 1 + (.25 if fallen else 0), bz, 'bentwood_chair', b + 90, .62, pitch=88 if fallen else 0)
        c.item_display(x + .9, 1.98, z + .2, ('cooked_porkchop', 'golden_apple', 'cake')[i], .4, yaw=40 * i, pitch=-90, extra='{view_range:.5f}')
    people.put(c, -2.4, 1, 1.4, 'mr_brown', yaw=150, hand='{id:"minecraft:map",count:1}'); put(c, -2.75, 2.1, 1.55, 'umbrella', 20, .72); people.put(c, .8, 1, 1.0, 'mr_herbert', yaw=200)
    put(c, 3.4, 1, 5.4, 'gramophone', -30, .7); put(c, -6.6, 1, 3.6, 'umbrella', 40, .55, pitch=100); put(c, 6.8, 1, 5.2, 'luggage_cart', 60, .8)
    for a, b in (((-8, 3.6, 8.5), (7.5, 3.4, 9.5)),): A.pennants(c, a, b, ('red_wool', 'white_wool', 'light_blue_wool', 'white_wool'), .7)
    for x, z in ((-8, 8), (7, 9)): c.fill(x, 1, z, x, 3, z, 'pale_oak_fence')
    c.sign(5, 1, 4, ['香蕉公司野餐', '雨停即开始', '请柬永久有效'], rot=13, wood='pale_oak')
    c.w.fill(X - 6, 84, Z + 4, X - 4, 84, Z + 6, 'barrier'); c.sign(-7, 1, 6, ['有效范围：', '一张桌子', '（已验收）'], rot=1, wood='pale_oak'); balloon(w, X + 3, Z + 7, gy); people.put(c, -4.2, 1, 6.6, 'worker', yaw=150, hat=False, hand=False); oiled(c); P(c, -3.7, 2.0, 6.9, 'umbrella_closed', 1.0, 0)
    machine(c.frame(-3, 0, -5)); machine_hut(c.frame(4, 0, -7))
    for x, z in ((8, 4), (-8, 3)): A.lamp(c.frame(x, 0, z), 'farol')


def machine(c):
    """Boiler on its side, three horns that shout at the clouds, a flywheel, saffron growth and flowers between the gears."""
    r = c.w.rng
    c.fill(-7, 1, -4, 3, 1, 1, S('polished_andesite_slab')); c.fill(-6, 1, -3, 2, 1, 0, 'polished_andesite')
    cyl = lambda x, y, z: ((y - 3.4) ** 2 + (z + 1.5) ** 2 <= 2.05 ** 2) & (x > -5.6) & (x < 1.6)
    smooth.smooth(c, -7, 1, -5, 3, 6, 2, cyl, {'full': {'waxed_weathered_cut_copper': 5, 'waxed_exposed_cut_copper': 3, 'waxed_oxidized_cut_copper': 1}, 'stairs': 'waxed_weathered_cut_copper_stairs', 'slab': 'waxed_weathered_cut_copper_slab'})
    for x in (-5, -2, 1): c.shape(x, 1, -4, x, 6, 1, lambda X, Y, Z_: ((Y - 3.4) ** 2 + (Z_ + 1.5) ** 2 <= 2.4 ** 2) & ((Y - 3.4) ** 2 + (Z_ + 1.5) ** 2 > 1.2), 'polished_blackstone', only=['waxed_weathered_cut_copper', 'waxed_exposed_cut_copper', 'waxed_oxidized_cut_copper'])
    c.fill(2, 2, -3, 3, 4, 0, 'polished_blackstone_bricks'); c.set(3, 2, -1, S('blast_furnace', facing='east', lit=True)); c.set(3, 2, -2, S('blast_furnace', facing='east', lit=False)); c.set(4, 3, -1, S('iron_trapdoor', facing='east', open=True))
    c.fill(2, 5, -2, 2, 8, -2, 'polished_blackstone_wall'); c.set(2, 9, -2, 'cauldron'); c.emit(2.5, 10.2, -1.5, 'campfire_cosy_smoke', (.1, 0, .1), .02, 1, 9, 70)
    def horn(x, z, h_, st, sl, full_):                                              # a trumpet turned to the clouds: pipe, throat, bell
        for y in range(5, h_ + 1): c.set(x, y, z, full_ if y % 2 else S('waxed_exposed_copper_grate'))
        for dx, dz, f in ((0, -1, 'south'), (0, 1, 'north'), (-1, 0, 'east'), (1, 0, 'west')):
            c.set(x + dx, h_ + 1, z + dz, S(st, facing=OPP[f], half='top'))
            for q in (-1, 0, 1): c.set(x + dx * 2 + q * (dx == 0), h_ + 2, z + dz * 2 + q * (dz == 0), S(st, facing=OPP[f], half='top'))
        for dx in (-1, 1):
            for dz in (-1, 1): c.set(x + dx, h_ + 1, z + dz, S(sl, type='top')); c.set(x + dx, h_ + 2, z + dz, AIR)
        c.set(x, h_ + 1, z, 'hopper'); c.emit(x + .5, h_ + 2.4, z + .5, 'cloud', (.5, .1, .5), .03, 1, 11, 70)
    horn(-5, -2, 8, 'waxed_cut_copper_stairs', 'waxed_cut_copper_slab', 'waxed_cut_copper'); horn(-1, -2, 11, 'waxed_exposed_cut_copper_stairs', 'waxed_exposed_cut_copper_slab', 'waxed_exposed_cut_copper')
    c.fill(-4, 6, -2, -2, 6, -2, S('lightning_rod', facing='west')); c.set(-3, 7, -2, S('lever', face='floor', facing='north'))
    # flywheel and gears on the front
    def gear(x, y, z, R, n, st, spokes=3):
        for i in range(n): a = i * 2 * math.pi / n; D(c, x + R * math.cos(a), y + R * math.sin(a) - .13, z, st, (.3, .3, .2), view=1.2)
        for i in range(spokes): _bar(c, x, y, z, R * 2, i * 180 / spokes, st)
    gear(-4.2, 3.3, 1.35, 1.35, 16, 'iron_block'); gear(-1.7, 2.6, 1.3, .75, 10, 'waxed_copper_block'); gear(-.3, 3.6, 1.3, .6, 8, 'polished_blackstone', 2)
    for x, y, k in ((-2.4, 3.5, 'dandelion'), (-1.0, 3.0, 'torchflower'), (.3, 4.1, 'dandelion'), (-4.9, 4.3, 'orange_tulip'), (-3.3, 2.0, 'dandelion'), (.8, 2.2, 'torchflower'), (-5.6, 2.1, 'dandelion')): D(c, x, y, 1.35, k, .62, float(r.uniform(0, 90)), view=.9)
    for x in range(-6, 3):
        for y in range(2, 7):
            for z in (-4, 1):
                if c.is_air(x, y, z) and bl_full(c, x, y, z + (1 if z < 0 else -1)) and r.random() < .5: c.set(x, y, z, S('resin_clump', **{'south' if z < 0 else 'north': True}))
        t = next((y for y in range(7, 1, -1) if bl_full(c, x, y - 1, -1) and c.is_air(x, y, -1)), None)
        if t and r.random() < .5: c.set(x, t, -1, 'moss_carpet' if r.random() < .6 else 'resin_clump[down=true]')
    for x, y, q in ((-5.2, 2.3, .8), (-2.9, 4.3, .95), (.2, 2.6, .7), (1.3, 3.8, .6)): P(c, x, y, 1.06, 'rain_fungus', q, 0, back=True, vr=1.)
    for x, y, z, q in ((-4.4, 5.6, -.6, .75), (-.4, 5.6, -.8, .6), (3.6, 2., 1.2, .7), (-6.6, 2., .8, .8)): P(c, x, y, z, 'rain_cups', q, x * 60, vr=1.)
    for z in (-3, 0): c.set(-7, 2, z, S('lever', face='floor', facing='west', powered=z < 0))
    D(c, -6.6, 2, -1.0, 'spruce_planks', (.1, 1.2, .1), view=.8); _peg(c, -6.9, 2.9, .2, ['停雨机 一号', '压力：很大'], 0); c.click(-3, 1.6, 1.8, 'mac_rain_lever', 1.6, 2.4); c.set(-3, 2, 1, S('lever', face='wall', facing='south', powered=False)) if bl_full(c, -3, 2, 0) else c.set(-3, 2, 1, S('lever', face='floor', facing='south'))
    c.sound_spot(-2, 3, 0, 'event.train_idle', 560, 18, .5)


def _bar(c, x, y, z, L, ang, st):
    """Bar in a vertical plane facing south, turned by ang degrees."""
    a = math.radians(ang) / 2; q = [0., 0., math.sin(a), math.cos(a)]
    c.block_display(x, y, z, st, (L, .12, .1), shift=(0, 0, 0), extra='{view_range:1.2f}')
    e = c.w.ents[-1]['transformation']; th = math.radians(ang); from_ = (-L / 2 * math.cos(th) + .06 * math.sin(th), -L / 2 * math.sin(th) - .06 * math.cos(th))
    e['left_rotation'] = [nbt.Float(v) for v in q]; e['translation'] = [nbt.Float(from_[0]), nbt.Float(from_[1]), nbt.Float(-.05)]


def _tie(w, x, y, z, s):
    """Where a line across the street ends: at the wall it meets on side s (1 south, -1 north), else at a pole."""
    for k in range(5):
        q = math.floor(z) + s * k
        if not w.is_air(math.floor(x), math.floor(y), q): return (x, y, q + (s < 0))
    h = next(h for h in range(math.floor(y), 58, -1) if not w.is_air(math.floor(x), h - 1, math.floor(z))); A.slat(w, (x, h - .2, z), (x, y + .35, z), 'stripped_spruce_log', .13, .13, 1.6); return (x, y, z)


def balloon(w, X, Z, gy):
    """Mr Herbert's captive balloon, back in service: he looks for the end of the rain from above and reports 'more of it'."""
    R_, cy = 6.6, gy + 36; ids = [S('red_wool'), S('white_wool')]; band = S('yellow_wool')
    def skin(x, y, z): a = np.arctan2(z - Z, x - X); q = ((a / (2 * math.pi) * 8 + 60).astype(int)) % 2; return np.where(np.abs(y - cy + .5) < 1, band, np.where(q == 0, ids[0], ids[1]))
    def d(x, y, z): v = y - cy; k = np.where(v < 0, 1 + .055 * v, 1); return np.sqrt(((x - X) / np.maximum(k, .3)) ** 2 + (v * .92) ** 2 + ((z - Z) / np.maximum(k, .3)) ** 2)
    w.shape(X - 8, cy - 9, Z - 8, X + 8, cy + 9, Z + 8, lambda x, y, z: (d(x, y, z) <= R_) & (d(x, y, z) > R_ - 1.5) & (y > cy - 6.6), skin)
    b = cy - 13; w.fill(X - 1, b, Z - 1, X + 1, b, Z + 1, 'stripped_bamboo_block'); w.walls(X - 1, b + 1, Z - 1, X + 1, b + 1, Z + 1, 'bamboo_fence'); w.clear(X, b + 1, Z, X, b + 1, Z); people.put(w, X + .5, b + 1, Z + .5, 'mr_herbert', yaw=60, hand='{id:"minecraft:spyglass",count:1}')
    for x in (-1, 1):
        for z in (-1, 1): A.rope(w, (X + .5 + x, b + 1.7, Z + .5 + z), (X + .5 + x * 1.7, cy - 5.7, Z + .5 + z * 1.7), 0, 'brown_terracotta', .08, 1, view=2.4)
    for x, z in ((-1.7, 0), (1.7, .6)): D(w, X + .5 + x, b + .2, Z + .5 + z, 'white_wool', (.5, .7, .5), view=2.)
    t = 'SI ESCAMPA, HALE LA CUERDA   ' * 2; W = [shapes.width(q) for q in t]; at = np.cumsum(W) - np.array(W) / 2                     # round the band, letter by letter
    for q, a in zip(t, at * -2 * math.pi / sum(W)): q == ' ' or w.text(X + .5 - 7.3 * math.sin(a), cy - 1.15, Z + .5 + 7.3 * math.cos(a), q, 5.5, math.degrees(a), color='#5a1c14', extra='{view_range:3f}')
    # winch on the lawn
    A.rope(w, (X + .5, b, Z + .5), (X + .5, gy + 2.3, Z + .5), 0, 'brown_terracotta', .09, 1, view=3.); f = w.frame(X, gy, Z); f.fill(-1, 1, 0, 1, 1, 0, 'spruce_slab'); D(f, .5, 1.55, .5, 'stripped_spruce_log[axis=x]', (1.3, .7, .7), view=1.4); D(f, .5, 1.62, .5, 'brown_terracotta', (.8, .84, .84), view=1.4)
    for q in (-.35, 1.35): D(f, q, 1.5, .5, 'dark_oak_planks', (.14, 1.1, .9), view=1.4)
    f.sign(2, 1, 1, ['上去看过了', '上面也在下'], rot=14, wood='pale_oak')


def machine_hut(c):
    """The engineer's cabin: dials, a log of four years of failure, a cot."""
    h = 4; y = 1; r = c.w.rng
    shell(c, -3, -7, 4, 0, 0, h, 'clapboard', 'cal_verde', .45); R = (-1, -5, 2, -2); cut(c, *R, 0, h, 'white', 'cemento', wet=.2); ceiling(c, *R, 0, h, 'pale_oak_planks', 'stripped_pale_oak_log', stain=.1)
    entry(c, 1, 1, 0, 's', 1, 3, 'cal_verde', open=True, top='flat'); win(c, -1, 2, 0, 's', 1, 2, 'cal_verde', True, lamp='lantern'); win(c, 4, 2, -4, 'e', 2, 2, 'cal_verde', True)
    ro = A.roof(c, [(-4, -8, 5, 1)], h + 1, 'zinc_rojo', .5, ridge=None, wear=.5, gables='', eave='spruce'); soak(c, -3, -7, 4, 0, 1, .3, .15)
    # wall of dials
    for i in range(3):
        c.frame_item(-1 + i, 3, -5, 'south', '{id:"minecraft:clock",count:1}'); c.frame_item(-1 + i, 4, -5, 'south', '{id:"minecraft:compass",count:1}')
    F.typewriter_desk(c, 0, y, -5, 'south', 'pale_oak')
    c.lectern(-1, y, -2, 'east', '停雨记录', '停雨机操作员', ['第一天。\n拉杆。\n下雨。', '第二天。\n换了一根杆。\n下雨。', '第四百天。\n把说明书倒过来读。\n下雨。', '第一千天。\n公司来电：雨停之前不发工资，雨停之后不需要我。', '今天。\n雨小了一点。\n\n（划掉）是我耳朵进了水。'])
    F.filing_cabinet(c, 2, y, -5, 'west', 2, 'pale_oak_planks'); F.shelf_row(c, -1, y + 1, -4, 'east', 1, 1, 'pale_oak', ('glass_bottle', 'paper'), 1); put(c, 2.4, y, -2.4, 'umbrella', 0, .4, pitch=180)
    A.slat(c, (2.85, 1, -4.2), (2.85, 5, -4.2), 'waxed_copper_block', .12, .12, .5, 8); A.slat(c, (2.85, 3.4, -4.2), (2.85, 3.4, -1.2), 'waxed_copper_block', .1, .1, .5, 8); c.set(2, 2, -2, S('lever', face='wall', facing='west', powered=False)); c.set(2, 3, -2, S('lever', face='wall', facing='west', powered=True))
    c.sign(2, 4, -2, ['上：停雨', '下：也停雨', '实际：下雨'], facing='west', wood='pale_oak'); light(c, 0, 4, -3, 13); F.fan(c, 0, 4, -4, light=False)
    rails(c, *R, 0, h, 'white')


# ------------------------------------------------------------------ flooded rows, wrecks, roofs with somebody on them
def drowned_roof(w, x, z, L, W, axis, kind, who):
    """A house of which only the roof is left, and what lives on it now."""
    c = w.frame(x, 60, z, 0 if axis == 'x' else 1)
    for a in ((0, 0, L - 1, 0, 'n'), (0, W - 1, L - 1, W - 1, 's'), (0, 0, 0, W - 1, 'w'), (L - 1, 0, L - 1, W - 1, 'e')): A.wall(c, *a[:4], -2, 5, 'clapboard', ('gris', 'crema', 'rosa', 'turquesa')[int(w.rng.integers(4))], .9, a[4])
    ro = A.roof(c, [(-1, -1, L, W)], 3, kind, .5, ridge=None, wear=.8, gables='ew')
    for s, l in (('w', 0), ('e', L - 1)): A.roof_gables(c, ro, s, l, 0, W - 1, 3, 'acacia_log')
    a, b = c.pt(-1, 0, -1), c.pt(L, 0, W); reserve(min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2]), 1)
    top = ro.at(L // 2, W // 2); f = c.frame(L // 2, top, W // 2)
    for i, t in enumerate(who):
        dx = (i - (len(who) - 1) / 2) * 1.9 + .5
        if t in ('cow', 'goat', 'pig', 'chicken', 'donkey', 'cat', 'sheep'): f.animal(dx, .55, .5, t, yaw=float(w.rng.uniform(-90, 90)), extra='{Silent:1b%s}' % (',variant:"minecraft:warm"' if t in ('cow', 'pig', 'chicken') else ''))
        elif t == 'lamp': f.set(int(dx), 1, 0, S('lantern'))
        elif t == 'umbrella': put(f, dx, 1.72, .5, 'umbrella', 0, .7)
        elif t == 'table': F.table_round(f, int(dx), 1, 0, cloth='white')
        elif ':' in t: n, sit = t.split(':'); people.put(f, dx, .55, .5, n, yaw=float(sit), sit=False)
        elif t == 'smoke': f.set(int(dx), 0, 0, 'bricks'); f.set(int(dx), 1, 0, 'brick_wall'); f.emit(dx, 2.1, .5, 'campfire_cosy_smoke', (.05, 0, .05), .01, 1, 14, 60)


def fallen_banana(w, x, z, axis, y=None):
    """Banana plant the storm has laid over, leaves trailing in the water."""
    y = (WATER if w.ground(x, z) < WATER else w.ground(x, z) + 1) if y is None else y; r = w.rng; s = 1 if r.random() < .5 else -1; L = int(r.integers(4, 7))
    dx, dz = (s, 0) if axis == 'x' else (0, s)
    for i in range(L):
        if w.name(x + dx * i, y, z + dz * i) in ('water', 'air', 'lily_pad', 'short_grass'): w.set(x + dx * i, y, z + dz * i, S('stripped_bamboo_block', axis=axis))
    f = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
    ex, ez = x + dx * L, z + dz * L
    for (a, b) in ((dx, dz), (dz, dx), (-dz, -dx)):
        for k in range(1, 3):
            X, Z = ex + a * k - dx, ez + b * k - dz
            if w.is_air(X, y + 1, Z) and w.name(X, y, Z) in ('water', 'mud', 'grass_block') and r.random() < .8: w.set(X, y + 1, Z, S('big_dripleaf', facing=f[(a, b)], tilt='full' if k == 2 else 'partial'))


def rows_west(w):
    """Plantation rows going under: upright near the shore, then leaning, broken, gone."""
    r = w.rng; P2 = flora.pool('p_b2', lambda q, i: flora._banana(q, 2), 6); P3 = flora.pool('p_b3', lambda q, i: flora._banana(q, 3), 12); P1 = flora.pool('p_b1', lambda q, i: flora._banana(q, 1), 4)
    n = 0
    for z in range(-186, 226, 5):
        for x in range(-350, -440, -5):
            X, Z = x + int(r.integers(-1, 2)) * (r.random() < .4), z + int(r.integers(-1, 2)) * (r.random() < .4)
            if KEEP[Z - 2 + 512:Z + 3 + 512, X - 2 + 512:X + 3 + 512].any(): continue
            g = w.ground(X, Z); dep = WATER - g; west = (-350 - x) / 90.
            if dep > 3 or not w.is_air(X, max(g, WATER) + 1, Z): continue
            q = r.random() + west * .95 + (float(_n(X, Z, 22, 1010)) - .5) * .7
            if dep <= 0 and w.name(X, g, Z) not in ('mud', 'grass_block', 'moss_block', 'coarse_dirt', 'podzol', 'muddy_mangrove_roots'): continue
            if q < .95: s = (P3 if r.random() < .7 else P2)[int(r.integers(6))]; s.put(w, X, g, Z, int(r.integers(4)), bool(r.integers(2)), KEEP, 4); n += 1
            elif q < 1.12: fallen_banana(w, X, Z, 'x' if r.random() < .5 else 'z')
            elif q < 1.3 and dep > 0:                                              # bare stump of a trunk
                for yy in range(g + 1, WATER + 1 + int(r.integers(1, 4))): w.set(X, yy, Z, S('bamboo_fence', waterlogged=yy <= WATER))
    return n


def wreck(w):
    """The little plantation engine, gone down with its line: a flower pot with a chimney.  Body: the railway zone's black engine, sunk to the footplate."""
    from . import zone_railway_props as rw
    from .zone_railway import engine
    if 'rw_pilot_k' not in pb.BUILT: rw.build()                                      # sizes of its parts are known once the models have been drawn
    r = w.rng; reserve(-416, -107, -383, -93, 1)
    for x in range(-416, -383):
        for z in range(-106, -93):
            g = w.ground(x, z); e = max(abs(z + 100) - 4, -412 - x, x + 387, 0); b = 59 + int(e * .6)
            if g > b: w.fill(x, b + 1, z, x, max(g, 62) + 3, z, AIR); w.fill(x, b + 1, z, x, 62, z, 'water'); w.set(x, b, z, 'mud'); w.height[z + 512, x + 512] = b
    w.fill(-416, 60, -105, -384, 62, -95, 'water'); w.fill(-416, 59, -105, -384, 59, -95, 'mud'); w.height[-105 + 512:-94 + 512, -416 + 512:-383 + 512] = 59
    c = w.frame(-412, 59, -100, 1); engine(c, live=False)
    v = w.view(-416, 60, -106, -383, 62, -94); v[bl.IS_AIR[v]] = S('water')
    # flowers: in the chimney, on the coal, wherever a sill holds a handful of mud
    D(c, .5, 9.8, -2.6, 'sunflower[half=upper]', 1.5, 90, view=1.6); D(c, .2, 9.75, -2.3, 'dandelion', 1.1, 70, view=1.4); D(c, .9, 9.75, -2.9, 'orange_tulip', 1.0, 10, view=1.4); D(c, .5, 9.7, -3.1, 'fern', 1.0, 50, view=1.4)
    for x, y, z, a, b in ((-2.4, 7.5, -13.4, 1.8, 1.4), (3.4, 7.5, -15.6, 1.4, 2.2), (.6, 8.5, -15.2, 2.2, 1.6), (-1.6, 8.0, -17.6, 1.6, .9), (1.4, 8.0, -12.4, 1.9, 1.0), (-3.6, 7.5, -16.8, 1.0, 1.8)): D(c, x, y, z, 'moss_block', (a, .07, b), 90 * (x > 0), view=1.2)
    for x, y, z, k, q, a in ((.2, 5.4, -22.5, 'rain_lilies', 1.3, 20), (-1.2, 5.3, -21.2, 'rain_lilies', 1.0, 80), (1.6, 5.3, -23.6, 'rain_cups', .9, 0), (.4, 6.5, -5.4, 'rain_cups', .85, 40), (.9, 6.4, -12.2, 'rain_cups', .7, 100)): P(c, x, y, z, k, q, a, vr=1.2)
    for z, y, q in ((-4.2, 4.6, 1.0), (-7.6, 5.0, .8), (-10.4, 4.5, 1.1)): P(c, 2.38, y, z, 'rain_fungus', q, -90, back=True, vr=1.); P(c, -1.38, y + .2, z - 1.1, 'rain_fungus', q * .9, 90, back=True, vr=1.)
    for x in range(-4, 5):
        for z in range(-26, -11):
            t = next((y for y in range(9, 3, -1) if not c.is_air(x, y, z)), None)
            if t and bl_full(c, x, t, z) and c.is_air(x, t + 1, z) and r.random() < .5: c.set(x, t + 1, z, 'moss_carpet')
    for x, d in ((-4, 'east'), (4, 'west')):
        for z in range(-25, -13):
            for y in (6, 5):
                if c.is_air(x, y, z) and bl_full(c, x + (1 if x < 0 else -1), y, z) and r.random() < .45: c.set(x, y, z, S('vine', **{d: True}))
    c.sign(4, 5, -22, ['二号机车', '改行了', '现在是花盆'], facing='east', wood='dark_oak', color='white'); put(c, -1.5, 8.5, -16, 'heron_white', 160, .42)
    A.slat(w, (-385, 62.6, -96.5), (-392.5, 63.3, -96.7), 'spruce_planks', 1., .1, 1.4); w.click(-399, 63, -97.4, 'mac_wreck', 3, 2.4)


def west_life(w):
    drowned_roof(w, -462, 118, 11, 8, 'x', WET_ZINC, ['cow', 'umbrella', 'lamp'])
    drowned_roof(w, -380, 184, 12, 9, 'x', 'zinc_rojo', ['goat', 'goat', 'smoke'])
    drowned_roof(w, -452, 196, 10, 8, 'z', OLD_THATCH, ['chicken', 'lamp', 'chicken'])
    drowned_roof(w, -398, 10, 12, 8, 'x', RUST, ['donkey', 'lamp'])
    drowned_roof(w, -440, -20, 10, 8, 'z', WET_ZINC, ['pig', 'pig'])
    drowned_roof(w, -404, -62, 11, 8, 'x', 'teja_vieja', ['worker:180', 'table', 'smoke'])
    wreck(w); diggers(w)
    for x, z, a in ((-372, 147, 90), (-402, 148.4, 80), (-438, 147.2, 100), (-431, 151, 60), (-423.4, 68, 0), (-459, 151.5, 95)): boat(w, x, z, 'mangrove_boat' if a == 80 else 'spruce_boat', a)
    for x, z, k, a in ((-430, 66, 'heron_white', 40), (-441, 92, 'heron_pink', 100), (-376, 74, 'heron_white', -60), (-464, 158, 'heron_pink', 70), (-364, 130, 'heron_white', 100)): put(w, x + .5, max(w.ground(x, z) + 1, WATER + .55), z + .5, k, a)
    put(w, -385.5, 64, 88.5, 'crocodile', 30)


def diggers(w):
    """Ditches dug by hand on the slope, men still at it: the water comes in faster than it goes out."""
    r = w.rng
    for zc, L in ((86, 12), (98, 10), (118, 14)):
        x1 = next(x for x in range(-340, -385, -1) if w.ground(x, zc) <= WATER)
        for i in range(L):
            x = x1 + i + 1
            for z in (zc, zc + 1):
                g = w.ground(x, z)
                if g > WATER: w.fill(x, WATER, z, x, g + 1, z, AIR); w.set(x, WATER, z, 'water'); w.set(x, WATER - 1, z, 'mud'); w.height[z + 512, x + 512] = WATER - 1; KEEP[z - 1 + 512:z + 2 + 512, x + 512] = True
            for z in (zc - 1, zc + 2):
                if w.ground(x, z) >= WATER and r.random() < .6: g = w.ground(x, z); w.set(x, g, z, 'mud'); w.is_air(x, g + 1, z) and r.random() < .5 and w.set(x, g + 1, z, S('mud_brick_slab')); KEEP[z + 512, x + 512] = True
        x = x1 + L + 2; g = w.ground(x, zc); people.put(w, x + .5, g + 1, zc + 1., 'worker', yaw=90, hand='{id:"minecraft:iron_shovel",count:1}') if zc == 118 else w.item_display(x + .5, g + 1.5, zc + 1., 'iron_shovel', .9, yaw=60, pitch=20, extra='{view_range:.8f}'); KEEP[zc - 1 + 512:zc + 3 + 512, x - 1 + 512:x + 3 + 512] = True
    w.sign(x1 + 6, w.ground(x1 + 6, 121) + 1, 121, ['排水沟', '挖得比雨慢', '仍在挖'], rot=4, wood='spruce', color='white')


def green_west(w):
    """Reeds, lilies, moss, drowned trees: the swamp has moved in."""
    n = rows_west(w)
    flora.reeds(w, (-470, -196, -346, 228), .5, KEEP); flora.lilies(w, (-492, -196, -350, 228), .42, KEEP)
    mask = np.zeros((431, 95), bool); zz, xx = np.mgrid[-200:231, -492:-397]; mask |= (xx < -446 + 14 * np.sin(zz / 23.)) & ((zz < 104) | (zz > 214)) | (zz < -70) & (xx < -412)
    flora.swamp_growth(w, (-492, -200, -398, 230), .8, KEEP, mask, trees=.7)
    r = w.rng
    for x, z in ((-383, 118), (-409, 108), (-389, 40), (-372, 60), (-396, 200), (-432, 206), (-425, 24)):
        g = w.ground(x, z)
        if not KEEP[z + 512, x + 512]: flora.dead_tree(w, x, g, z, size=float(r.uniform(.6, 1.0)))
    for x, z in ((-399, 124), (-457, 134), (-380, 168), (-440, 186), (-372, 32)):
        if not KEEP[z + 512, x + 512]: flora.elephant_ear(w, x, w.ground(x, z), z)
    box = (-347 - 45, -200, -346, 230); land_mask = np.zeros((431, 47), bool); zz, xx = np.mgrid[-200:231, -392:-345]; land_mask |= w.height[312:743, 120:167] > WATER
    flora.meadow(w, box, 1.2, KEEP, land_mask, trees=.05)


# ------------------------------------------------------------------ the plantation that still works: shed, line, cableway
def plot(w, x0, z0, x1, z1, y=66, mud=.5, skirt=3):
    """Trodden yard round a building."""
    w.level(x0, z0, x1, z1, y, 'mud', clear_to=24, skirt=skirt); r = w.rng
    for x in range(x0 - 3, x1 + 4):
        for z in range(z0 - 3, z1 + 4):
            g = w.ground(x, z); n = float(_n(x, z, 3.4, 1021)); inside = x0 <= x <= x1 and z0 <= z <= z1
            if not inside and (r.random() < .4 or w.name(x, g, z) in ('gravel', 'andesite', 'tuff', 'water') or w.name(x, g + 1, z) == 'water'): continue
            w.set(x, g, z, 'mud' if n < mud else 'packed_mud' if n < mud + .2 else 'coarse_dirt' if n < mud + .36 else 'moss_block'); w.is_air(x, g + 1, z) or w.set(x, g + 1, z, AIR); KEEP[z + 512, x + 512] = True


def packing_shed(w):
    """Open shed over the line: bunches come in from the cableway, are washed, cut, weighed, crated, loaded."""
    y = 66; r = w.rng; x0, x1, z0, z1 = -264, -240, 149, 161
    plot(w, x0, 155, x1, 160, y, skirt=1); c = w.frame(x0, y, z0); n = x1 - x0                # local x 0..24, z 0..12, rail at z=3
    c.fill(0, 0, 6, n, 0, 11, 'smooth_stone'); c.fill(0, 1, 6, n, 1, 11, 'smooth_stone'); c.fill(0, 1, 6, n, 1, 6, 'stone_bricks'); c.w.replace(x0, y + 1, 155, x1, y + 1, 160, ['smooth_stone'], {'andesite': 2, 'mossy_cobblestone': 1, 'polished_andesite': 2}, .3)
    c.fill(-1, 1, 8, -1, 1, 10, S('stone_brick_stairs', facing='east')); c.fill(n + 1, 1, 8, n + 1, 1, 10, S('stone_brick_stairs', facing='west')); c.fill(10, 1, 12, 13, 1, 12, S('stone_brick_stairs', facing='north'))
    posts = [(x, z) for x in range(0, n + 1, 6) for z in (0, 6, 12)]
    for x, z in posts:
        b = 1 if z != 6 else 2; g = c.ground(x, z); c.fill(x, min(g, b) + 0, z, x, 6, z, 'andesite_wall') if z != 12 else c.fill(x, 1, z, x, 6, z, 'andesite_wall')
        if z == 0: c.fill(x, g, z, x, g, z, 'stone_bricks')
        c.set(x, 6, z, 'stripped_spruce_log')
    for z in (0, 6, 12): c.fill(-1, 7, z, n + 1, 7, z, S('stripped_spruce_log', axis='x'))
    for x in range(0, n + 1, 6): c.fill(x, 7, 0, x, 7, 12, S('stripped_spruce_log', axis='z')); A.slat(c, (x + .5, 7.6, 1), (x + .5, 10.2, 6.5), 'stripped_spruce_log', .2, .2, .8); A.slat(c, (x + .5, 7.6, 12), (x + .5, 10.2, 6.5), 'stripped_spruce_log', .2, .2, .8)
    ro = A.roof(c, [(-2, -2, n + 2, 14)], 8, 'zinc', .5, ridge=None, wear=.75, gables='ew'); w.replace(x0 - 3, 70, 146, x1 + 3, 80, 164, ['granite_slab'], 'mossy_cobblestone_slab', .5)
    for s, l in (('w', -1), ('e', n + 1)): A.roof_gables(c, ro, s, l, 1, 11, 9, 'acacia_log')
    reserve(x0 - 4, 146, x1 + 4, 165, 0)
    for x in range(3, n, 6): c.set(x, 6, 6, S('lantern', hanging=True)); c.set(x, 6, 3, S('lantern', hanging=True)) if (x // 6) % 2 else None
    for x in range(3, n, 6): c.set(x, 7, 3, S('stripped_spruce_log', axis='x')) if not c.name(x, 6, 3) == 'lantern' else c.set(x, 7, 3, S('stripped_spruce_log', axis='x'))
    k = c.frame(0, 1, 0)                                                            # platform frame: things stand on y=1
    # washing troughs, cutting table, scales, crates
    for x in (3, 4, 5, 6): k.set(x, 1, 9, S('spruce_slab', type='top'))
    k.set(2, 1, 9, 'spruce_planks'); k.set(7, 1, 9, 'spruce_planks'); D(k, 5., 1.98, 9.5, 'spruce_planks', (4., .1, 1.), view=.8)
    for x in (9, 10, 11): k.set(x, 1, 9, S('water_cauldron', level=3))
    for x, a in ((3.4, 20), (4.4, 80), (5.3, 160), (6.2, 40)): put(k, x, 2.08, 9.45, 'banana_bunch', a, .42)
    c.item_display(4.9, 3.12, 9.2, 'iron_sword', .5, yaw=60, pitch=-90, extra='{view_range:.5f}')
    people.put(k, 4.2, 1, 10.7, 'worker_woman', yaw=180)
    F.crates(k, 14, 1, 10, 3, 1, 2); F.crates(k, 18, 1, 9, 2, 2, 2); F.crates(k, 21, 1, 10, 2, 1, 1, 'mango'); F.scales(k, 13.5, 1.9, 8.5, 1.5); D(k, 13.5, 1, 8.5, 'barrel[facing=up]', (.8, .9, .8))
    for x, z in ((16.2, 7.6), (16.9, 7.4), (22.6, 7.5), (1.2, 10.8), (1.7, 7.4)): put(k, x, 1, z, 'banana_stem', float(r.uniform(0, 360)), .5)
    for x in range(1, 24, 2): put(c, x + .5, 6.98, 9.5 if x % 4 == 1 else 8.4, 'banana_stem', float(r.uniform(0, 360)), .5, on='ceiling') if x not in (13,) else None
    scatter(k, 1, 7, 23, 11, 1.01, ['big_dripleaf', 'bamboo', 'green_dye', 'small_dripleaf'], 26, .5)
    F.field_tools(k, 23, 1, 11, 'north', 2) if bl_full(k, 23, 1, 12) else None; put(k, 20.5, 1, 7.4, 'umbrella', 0, .5, pitch=180)
    c.sign(6, 4, 0, ['一号包装棚', '湿的也收'], facing='north', wood='spruce', color='white') if bl_full(c, 6, 4, 1) else c.sign(6, 5, 13, ['一号包装棚', '湿的也收'], facing='south', wood='spruce') if bl_full(c, 6, 5, 12) else None
    c.w.text(x0 + 12.5, y + 7.12, 148.98, '香 蕉 公 司 · 一号棚', 2.6, 180, color='#e9dcb4', extra='{view_range:1.4f}'); D(c, 12.5, 7.05, .02, 'dark_oak_planks', (8.4, .85, .1), view=1.4)
    # the train of the day: a rake of flat cars, one half full, rust on the wheels
    for i, x in enumerate((-243, -248, -253, -258)):
        f = w.frame(x, 66, 152)
        D(f, .5, 1.42, .5, 'spruce_planks', (4.2, .16, 1.9), view=1.4); D(f, .5, 1.24, .5, 'polished_blackstone', (4.3, .2, 1.3), view=1.4)
        for dx in (-1.3, 2.3):
            for dz in (-.28, 1.28): D(f, dx, 1.02, dz, 'waxed_exposed_copper', (.62, .62, .1), view=1.2)
        for dx in (-1.5, 2.5):
            for dz in (-.4, 1.4): D(f, dx, 1.58, dz, 'spruce_fence', (.6, .9, .6), view=1.2)
        for q in range((0, 3, 7, 7)[i]): put(f, -1.1 + (q % 4) * 1.05, 1.58, .05 + (q // 4) * .9, 'banana_stem', q * 70, .5)
    for i in range(16): c.emit(-1.6 + i * 1.7, 7.9, -1.6 if i % 2 else 13.6, 'falling_water', (.5, 0, .1), 0, 1, 5 + i % 3, 40)
    c.sound_spot(12, 6, 6, 'place.rain_zinc', 600, 18, .6)


def cableway(w):
    """One line of iron frames through the south field, over the canal and into the shed, bunches riding on it."""
    r = w.rng; X = -250; zs = list(range(224, 162, -6)); Y = 71
    for z in zs:
        if 163 <= z <= 168: continue
        g = w.ground(X, z)
        for dx in (-2, 2): gg = w.ground(X + dx, z); w.fill(X + dx, gg + 1, z, X + dx, Y, z, 'andesite_wall'); w.set(X + dx, gg, z, 'stone_bricks'); KEEP[z + 512, X + dx + 512] = True
        w.fill(X - 2, Y + 1, z, X + 2, Y + 1, z, S('stripped_spruce_log', axis='x')); w.set(X, Y, z, S('iron_chain', axis='y'))
    for z in range(156, 226): w.is_air(X, Y - 1, z) and w.set(X, Y - 1, z, S('iron_chain', axis='z'))
    for i, z in enumerate((222.4, 219, 214.6, 208.7, 205, 200.2, 196, 190.3, 184.6, 181, 175.2, 171, 166.4)): put(w, X + .5, Y - .58, z, 'banana_stem', i * 77, .5, on='ceiling'); D(w, X + .5, Y - .62, z, 'waxed_exposed_copper', (.12, .34, .3), view=1.)
    reserve(X - 3, 169, X + 3, 226, 0)


def commissary(w):
    """The company's shop: vouchers in, ham out."""
    plot(w, -281, 125, -263, 143); c = w.frame(-272, 67, 140); n = c.frame(0, 0, -1); h = 4; y = 1; r = w.rng; sch = 'crema'
    c.fill(-8, -1, -14, 8, -1, 3, 'stone_bricks'); shell(c, -8, -14, 8, 0, 0, h, 'clapboard', 'ocre', .5); c.fill(-8, 0, 1, 8, 0, 3, 'spruce_planks'); c.fill(-1, 0, 4, 1, 0, 4, S('spruce_stairs', facing='north'))
    M, B = (-6, -7, 6, -2), (-6, -11, 6, -9); cut(n, *B, 0, h, 'boards', 'spruce_planks', wet=.3); cut(c, *M, 0, h, 'olive', 'tablas', wet=.25); ceiling(c, *M, 0, h, 'birch_planks', 'stripped_dark_oak_log', stain=.12); ceiling(n, *B, 0, h)
    entry(c, -1, 1, 0, 's', 2, 3, 'ocre', open=True, top='lattice'); f = side(c, -6, 2, 0, 's'); win(c, -6, 2, 0, 's', 3, 2, 'ocre', True, 'iron_bars', lamp=('lantern', 1)); win(c, 4, 2, 0, 's', 3, 2, 'ocre', True, 'iron_bars', lamp=('lantern', 1)); win(c, 8, 2, -5, 'e', 2, 2, 'ocre', True, 'iron_bars'); gap(c, 5, -9, 5, -8, 0, 2, door='mangrove_door', open=True); win(n, -8, 2, -11, 'w', 2, 2, 'ocre', 'half', 'iron_bars', lamp='lantern')
    ro = A.roof(c, [(-9, -15, 9, 4)], h + 1, 'zinc_rojo', .5, ridge=None, wear=.6, gables='ew', eave=None)
    for s, l in (('w', -8), ('e', 8)): A.roof_gables(c, ro, s, l, -14, 0, h + 1, 'bamboo_planks')
    for x in (-8, -3, 2, 8): c.fill(x, 1, 3, x, h, 3, 'mangrove_fence')
    soak(c, -8, -14, 8, 0, 0, .35, .2)
    c.sign(2, 3, 1, ['公司商店', '只收火腿券', '只卖火腿'], facing='south', wood='mangrove', color='white', glow=True); c.sign(-3, 3, 1, ['找零：火腿'], facing='south', wood='mangrove', color='white')
    F.bench(c, 5, 1, 1, 'south', 3, 'plank'); F.barrels(c, -6, 1, 1, 'south', 2, 2); put(c, -3.4, 1, 2.2, 'umbrella', 30, .5, pitch=180)
    # shop: a wall of the same tin, hams like a choir
    F.shop_shelves(c, 0, y, -7, 'south', 7, 3, 'spruce', 'general', sign='火腿 火腿 火腿'); F.counter(c, 0, y, -4, 'south', 7, 'spruce', glass=(1,)); F.cash_register(c, -1.6, y + 1.1, -3.5, 'south', .7); F.scales(c, 2.6, y + 1.1, -3.5, .8); people.put(c, .6, y, -5.4, 'townsman_b', yaw=0)
    for i in range(8): P(c, -5.2 + i * 1.5, 4.95 - .12 * (i % 3), -5.5 + .2 * (i % 2), 'ham_hung', .82, float(r.uniform(-180, 180)), hang=True, vr=.6)
    for i, (x, z, k) in enumerate(((-6, -7, 'rice'), (-6, -6, 'salt'), (6, -6, 'closed'), (6, -7, 'coffee'))): F.sack(c, x + .5, y, z + .5, k)
    F.crates(c, -6, y, -3, 1, 2, 2, 'mango'); F.wall_lamp(c, -6, y + 2, -5, 'east', 'lantern'); c.painting(6, 2, -3, 'west', 'macondo:company_poster'); scatter(c, -2.6, -3.9, -.6, -3.1, y + 1.12, ['paper', 'paper', 'gold_nugget'], 6, .26); c.sign(-6, 3, -2, ['欠：四年', '付：四年后'], facing='east', wood='spruce', color='white'); F.clock(c, 6, y + 2, -4, 'west', 'wall'); light(c, -3, 4, -3, 10); light(c, 3, 4, -3, 10); light(c, 0, 4, -6, 9); leak(c, 3.6, -2.5, y, 5)
    # store: the ham reserve and four years of vouchers in sacks
    for i in range(12): P(n, -5.3 + (i % 6) * 1.9, 4.95 - .1 * (i % 2), -9.6 - (i // 6) * 1.1, 'ham_hung', .9, float(r.uniform(-180, 180)), hang=True)
    F.crates(n, -6, y, -11, 2, 1, 2, 'mango'); F.barrels(n, -2, y, -11, 'south', 3, 2); F.sacks(n, 2, y, -11, 'south', 3, ('closed', 'flour', 'closed')); put(n, 5.4, y, -10.2, 'money_bundle', 20, .5); put(n, 4.6, y, -9.6, 'money_bundle', 80, .42); scatter(n, 3.4, -10, 6.4, -8.4, y, ['paper'], 10, .3); n.sign(6, 3, -10, ['火腿券：四麻袋', '已经泡发'], facing='west', wood='spruce', color='white'); n.set(-1, 4, -10, S('lantern', hanging=True)); light(n, 4, 4, -10, 9); light(n, -5, 4, -10, 8); F.ladder_towel(n, 6, y, -9, 'west')
    # the queue: vouchers in hand; one has fallen asleep over it
    people.put(c, -.3, y, -2.3, 'worker', yaw=176, hand='{id:"minecraft:paper",count:1}'); people.put(c, 1.2, y, -2.0, 'worker_woman', yaw=168, hat=False, hand='{id:"minecraft:paper",count:1}'); oiled(c); F.bench(c, -4, y, -2, 'north', 3, 'plank'); people.put(c, -4.2, y + .52, -1.6, 'worker', yaw=170, sit=True, pitch=30, hand=False)
    P(c, 4.7, y, -1.8, 'rain_tins', 1.45, 190); P(c, -4.6, y, -6.5, 'rain_tins', 1.3, 8); hung(c, -4.6, y + 1.75, -7, 'south', 'calendar', .8); P(c, 5.6, y, -4.6, 'house_broom', 1.35, -70); P(c, -2.3, y, -1.4, 'rain_boots', .6, 200); c.animal(3.6, y, -2.6, 'cat', yaw=150, extra='{variant:"minecraft:tabby",Sitting:1b,Silent:1b}'); note(c, -.3, y + 1.45, -3.02, '今日特价：火腿', 0, .55, '#e8dcb0')
    mould(c, *M, 0, h, .28); mould(n, *B, 0, h, .45); P(n, 3.2, y, -9.1, 'adding_machine', .5, 30); P(n, -.6, y, -9.0, 'rain_tins', 1.4, 20)
    for q, a, p in ((c, M, 'olive'), (n, B, 'boards')): rails(q, *a, 0, h, p)


def pay_office(w):
    """Little cabin where the wages are not paid."""
    plot(w, -303, 131, -294, 143, skirt=2); c = w.frame(-298, 67, 141); h = 4; y = 1; r = w.rng
    c.fill(-4, -1, -9, 4, -1, 0, 'stone_bricks'); shell(c, -4, -9, 4, 0, 0, h, 'brick', 'cal_almagre', .6); R = (-2, -7, 2, -2); cut(c, *R, 0, h, 'cream', 'cemento', wet=.3); ceiling(c, *R, 0, h, 'spruce_planks', 'stripped_dark_oak_log')
    entry(c, -2, 1, 0, 's', 1, 3, 'cal_almagre', open=True, top='flat'); win(c, 1, 2, 0, 's', 2, 2, 'cal_almagre', True, 'iron_bars', lamp='lantern'); win(c, 4, 2, -6, 'e', 2, 2, 'cal_almagre', True, 'iron_bars'); c.fill(-2, 0, 1, -1, 0, 1, S('stone_brick_stairs', facing='north'))
    ro = A.roof(c, [(-5, -10, 5, 1)], h + 1, 'zinc_rojo', .5, ridge=None, wear=.7, gables='', eave='spruce'); soak(c, -4, -9, 4, 0, 0, .4, .3)
    c.sign(0, 2, 1, ['账房', '今日不发薪', '（同昨日）'], facing='south', wood='mangrove', color='white')
    F.ticket_office(c, 0, y, -4, 'south', 3, '发薪处', 'spruce'); F.typewriter_desk(c, 0, y, -7, 'south', 'spruce'); c.sign(-2, 3, -5, ['出纳员', '去领工资了'], facing='east', wood='mangrove', color='white')
    F.safe(c, 2, y, -7, 'south'); F.filing_cabinet(c, -2, y, -7, 'south', 2, 'spruce_planks'); put(c, 2.4, y + 1.22, -6.5, 'money_bundle', 30, .3); F.fan(c, 0, 4, -3, light=False); F.clock(c, -2, y + 2, -3, 'east', 'wall'); c.painting(2, 3, -5, 'west', 'macondo:timetable')
    c.lectern(2, y, -2, 'north', '第四号账', '账房', ['工人姓名：\n多。\n\n欠薪：\n多。\n\n已付：\n火腿。', '雨期工资按晴天计算。\n\n晴天数：零。', '每五十人一个活动厕所。\n\n圣诞节前送到。\n没写哪一年的圣诞节。'])
    people.put(c, .7, y, -2.3, 'worker', yaw=178, hand='{id:"minecraft:paper",count:1}'); oiled(c, OLD_OIL, hood=False); P(c, 1.9, y, -1.5, 'rain_umb_leaf', 1.1, 20, pitch=180); hung(c, -.6, y + 1.2, -7, 'south', 'calendar', .8); mould(c, *R, 0, h, .35)
    scatter(c, -2, -4, 2, -1, y, ['paper', 'paper', 'map'], 7, .3); light(c, 0, 4, -6, 11); light(c, 0, 4, -2, 9); leak(c, -1.4, -5.4, y, 5); rails(c, *R, 0, h, 'cream')


def barrack(w):
    """Workers' barrack on stilts: four rooms in a row, hammocks underneath, duckboards to everywhere."""
    plot(w, -340, 118, -310, 142); c = w.frame(-325, 69, 137); h = 3; y = 1; r = w.rng
    c.fill(-13, 0, -9, 13, 0, 1, 'spruce_planks'); A.floor(c, -13, -9, 13, 1, 0, 'tablas'); piles(c, -13, -9, 13, 1, -1, 5, 'spruce_log')
    for x in range(-13, 14, 13): c.fill(x, -1, -9, x, -1, 1, S('stripped_spruce_log', axis='z'))
    c.fill(-13, 1, -8, 13, h, -2, 'spruce_planks')
    for a in ((-13, -2, 13, -2, 's'), (-13, -9, 13, -9, 'n'), (-13, -9, -13, -2, 'w'), (13, -9, 13, -2, 'e')): A.wall(c, *a[:4], 1, h, 'clapboard', 'gris', .8, a[4], plinth=0)
    rooms = [(-12, -7), (-5, -1), (1, 5), (7, 12)]; paint = ('boards', 'plank', 'clay', 'white')
    for (a, b), p in zip(rooms, paint): _bare(c, a, b, h, p)
    ro = A.roof(c, [(-14, -10, 14, 2)], h + 1, WET_ZINC, .5, ridge=None, wear=.85, gables='ew')
    for s, l in (('w', -13), ('e', 13)): A.roof_gables(c, ro, s, l, -9, -2, h + 1, 'acacia_log')
    for x in (-13, -7, 0, 7, 13): c.fill(x, 1, 1, x, h, 1, 'spruce_fence')
    A.rail(c, -12, 1, -2, 1, 1); A.rail(c, 2, 1, 12, 1, 1)
    for i in range(3): c.fill(-1, -i, 2 + i, 1, -i, 2 + i, S('spruce_stairs', facing='north'))
    for (a, b), n in zip(rooms, ('一', '二', '三', '四')):
        m = (a + b) // 2; c.door(m, 1, -2, 'north', 'spruce', 'left', n in '二三'); c.set(m, 3, -2, S('oak_trapdoor', facing='south', open=True)); c.clear(m + 2, 2, -2, m + 2, 2, -2); c.set(m + 2, 2, -2, 'lantern'); c.clear(m, 2, -9, m + 1, 2, -9); c.sign(m + 1, 3, -1, [n + '号'], facing='south', wood='spruce', color='white')
        c.set(m, 2, -9, 'iron_bars'); c.set(m + 1, 2, -9, 'iron_bars')
    # washing that never dries, along the gallery
    A.rope(c, (-12.5, 3.75, .9), (-1.5, 3.75, .9), .15, 'white_wool', .03, view=.8)
    for i in range(8): hh = float(r.uniform(.5, 1.1)); D(c, -11.8 + i * 1.35, 3.66 - hh, .92, ('white_wool', 'light_gray_wool', 'red_wool', 'white_wool', 'cyan_wool', 'brown_wool')[int(r.integers(6))], (float(r.uniform(.4, .8)), hh, .035), view=.8)
    F.bench(c, 9, y, 0, 'south', 3, 'plank'); people.put(c, 9.6, y + .5, .5, 'worker', yaw=10, sit=True, hand='{id:"minecraft:bowl",count:1}'); P(c, 8.1, y, .4, 'rain_boots', .6, 20); put(c, 11.6, y, .4, 'umbrella_closed', 0, pitch=10); pail(c, 5.5, y, .3, .5); drip(c, 5.5, 4.6, .3)
    # one: three to a hook
    F.straw_mat(c, -12, y, -8, 'south', 'brown'); F.straw_mat(c, -11, y, -8, 'south', 'gray'); F.straw_mat(c, -10, y, -8, 'south', 'red')
    D(c, -9, y, -5.4, 'stripped_spruce_log', (.18, 3, .18), view=.5)
    for x, z, low, k, who in ((-10.5, -5.4, 1.5, 'hammock_white', 'worker'), (-7.5, -5.4, 1.42, 'hammock_red', 'townsman_b'), (-10.5, -6.5, 2.35, 'hammock_red', None), (-7.5, -4.3, 1.55, 'hammock_white', 'worker')):      # two tiers, a man in every other one
        pb.put(c, x, low, z, k, 0, 1.); who and people.put(c, x + .1, low + .34, z, who, yaw=90 if x > -9 else -90, sit=True, hand=False, pitch=20)
    people.put(c, -11.4, 1.1, -7.3, 'worker', yaw=30, sit=True, hand='{id:"minecraft:bread",count:1}'); P(c, -8.4, y, -7.5, 'vil_bedroll', .85, 12); P(c, -6.7, y, -6.4, 'shoes_a', 1.05, 80); P(c, -7.0, y, -3.3, 'rain_boots', .6, 100); hung(c, -6.9, 1.9, -8, 'south', 'house_hooks_coats', 1.15); A.rope(c, (-12, 3.75, -3.4), (-6, 3.75, -3.4), .15, 'white_wool', .03, view=.5)
    for x, k, hh in ((-11.2, 'white_wool', .8), (-10.2, 'light_blue_wool', .5), (-7.8, 'red_wool', .7), (-7.0, 'white_wool', .55)): D(c, x, 3.62 - hh, -3.4, k, (.66, hh, .04), view=.45)
    for a, b in rooms:
        for x in (a + 1.5, b - .5): D(c, x, 3.7, -5, 'stripped_spruce_log', (.24, .26, 6), view=.6)                        # tie beams under the tin
        mould(c, a, -8, b, -3, 0, h, .34)
    put(c, -7.6, y, -7.6, 'suitcase', 30, .55); F.trunk(c, -7, y, -4, 'west'); c.sign(-10, 3, -8, ['限住六人', '现住十一人', '雨天加铺'], facing='south', wood='spruce', color='white'); F.tool_rack(c, -12, 2, -5, 'east', 2, ('iron_shovel', 'iron_hoe', 'iron_sword')); D(c, -11.6, y, -3.4, 'lantern[hanging=false]', .8); light(c, -9, 3, -5, 11); scatter(c, -12, -7, -7, -3, y, ['glass_bottle', 'bowl', 'paper'], 5, .34); light(c, -12, 2, -4, 8)
    # two: a family and its bucket
    F.bed_simple(c, -5, y, -8, 'south', 'white', 'yellow'); F.crib(c, -4, y, -8, 'south', 'light_blue'); F.table(c, -2, y, -8, 'south', 2, 1); put(c, -1.8, y + 1.05, -7.5, 'coffee_pot', 30); put(c, -1.1, y + 1.05, -7.4, 'mango_basket', 0, .38); F.shelf_row(c, -1, 2, -6, 'west', 2, 1, 'spruce', ('bowl', 'flower_pot', 'honey_bottle'), .8); people.put(c, -2.9, y, -5.6, 'worker_woman', yaw=120, hat=False); F.rug(c, -5, -5, -3, -4, y, 'wayuu'); put(c, -1.4, y, -3.7, 'toy_ballerina', 160, .3); F.crucifix(c, -3, 2, -8, 'south', .5); leak(c, -4.5, -3.6, y, 4); c.pot(-5, y, -3, 'fern'); F.wall_lamp(c, -5, 2, -5, 'east', 'oil'); light(c, -3, 3, -5, 11)
    people.put(c, -4.4, 1.66, -6.6, 'child_girl', yaw=20, sit=True); hung(c, -6.6, 2.2, -5, 'east', 'house_small_frames_3', .85); P(c, -4.5, y + .32, -3.6, 'rain_paperboat', .3, 30); A.rope(c, (-5, 3.7, -4.5), (0, 3.7, -4.5), .2, 'white_wool', .03, view=.5); P(c, -1.6, y, -3.4, 'rain_boots', .5, 200)
    for i in range(5): D(c, -4.4 + i * .9, 3.05, -4.5, 'white_wool' if i % 2 else 'light_gray_wool', (.5, .5, .04), float(r.uniform(-6, 6)), view=.4)
    P(c, -1.2, y, -5.3, 'yard_washtub', 1.2, 200)
    # three: the petition
    F.table(c, 3, y, -6, 'south', 3, 1, 'spruce', 'trestle'); put(c, 3.4, y + 1.05, -5.5, 'typewriter', 0, .36); put(c, 2.5, y + 1.05, -5.5, 'oil_lamp', 0, .42); light(c, 3, 3, -6, 12); scatter(c, 2, -5.9, 5, -5.1, y + 1.05, ['paper', 'paper', 'feather', 'ink_sac'], 9, .28); F.bench(c, 3, y, -7, 'south', 3, 'plank'); F.bench(c, 3, y, -4, 'north', 3, 'plank')
    c.sign(3, 3, -8, ['要求：', '一、厕所', '二、不要火腿', '三、停雨'], facing='south', wood='spruce', color='white'); c.painting(1, 2, -5, 'east', 'macondo:wanted_liberals'); F.crates(c, 5, y, -8, 1, 1, 2, 'mango'); put(c, 1.5, y, -7.6, 'book_stack', 20, .5); note(c, 5.96, 2.7, -5.5, '罢工名单\n（已湿，看不清）', 90, .62, '#5a2a20'); D(c, 5.95, 2.45, -5.5, 'white_wool', (.02, 1.0, 1.5), view=.45); F.barrels(c, 1, y, -4, 'east', 1, 1); put(c, 1.5, y + 1.0, -3.5, 'signal_lamp', 60); [D(c, 4.4 + (i % 3) * .34, y + (i // 3) * .1, -3.6 + (i % 2) * .1, 'white_wool', (.3, .09, .42), 8 * i, view=.4) for i in range(8)]; F.wall_lamp(c, 5, 2, -7, 'west', 'oil'); note(c, 4.75, y + .33, -3.55, '传单：还剩\n三千四百零八张', 0, .32, '#e8dcc0', pitch=-90); c.item_display(2.6, y + 1.08, -5.75, 'leather_helmet', .5, yaw=30, extra='{view_range:.4f}'); D(c, 1.4, y, -3.5, 'red_wool', (.1, .1, 1.6), 0, -70); D(c, 1.5, y + 1.2, -3.4, 'red_wool', (.04, .5, .8), 10)
    people.put(c, 3.4, 1.52, -3.55, 'worker', yaw=178, sit=True, hand=False); people.put(c, 2.5, 1.52, -6.5, 'worker_woman', yaw=5, sit=True, hat=False, hand='{id:"minecraft:paper",count:1}'); F.chair(c, 1, y, -6, 'east', 'ladder'); c.sign(1, 3, -6, ['工会代表席', '官方说：没有', '这个人'], facing='east', wood='spruce', color='white'); P(c, 1.5, y + .52, -5.5, 'hat_straw', .5, 40)
    # four: one pill for everything
    F.hospital_bed(c, 7, y, -8, 'south'); F.hospital_bed(c, 9, y, -8, 'south'); F.cot(c, 11, y, -8, 'south'); F.table(c, 11, y, -4, 'south', 2, 1); D(c, 11.6, y + 1.05, -3.4, 'white_terracotta', (.4, .14, .4)); D(c, 11.6, y + 1.17, -3.4, 'light_blue_concrete_powder', (.34, .06, .34)); D(c, 12.4, y + 1.05, -3.5, 'glass', (.24, .4, .24)); D(c, 12.4, y + 1.06, -3.5, 'light_blue_concrete', (.18, .3, .18))
    c.sign(8, 3, -8, ['头疼：等雨停', '肚子疼：等雨停', '想家：等雨停', '（一日三次）'], facing='south', wood='pale_oak')
    D(c, 8.6, y, -4.6, 'birch_planks', (1.1, .03, 1.1)); [D(c, 8.2 + (i % 4) * .27, y + .03, -4.98 + (i // 4) * .27, 'light_blue_concrete', (.1, .05, .1), view=.35) for i in (0, 2, 3, 5, 8, 10, 13, 15)]; note(c, 8.6, y + .05, -4.2, '摸彩', 0, .5, '#6a3b34', pitch=-90); people.put(c, 7.7, y - .06, -4.3, 'child_boy', yaw=-90, sit=True); light(c, 10, 3, -5, 12); F.wall_lamp(c, 7, 2, -6, 'east', 'oil'); F.shelf_row(c, 12, 2, -7, 'west', 1, 1, 'spruce', (F.bottle(0x4aa0d8), F.bottle(0x4aa0d8)), 1); pail(c, 11.2, y, -6.0, .4); c.painting(6 + 1, 2, -5, 'east', 'macondo:anatomy_chart'); D(c, 11.0, y, -5.2, 'white_wool', (.04, 1.7, 1.5), 0, view=.5); [D(c, 11.0, y, -5.2 + s_ * .78, 'stripped_birch_log', (.07, 1.85, .07), view=.5) for s_ in (-1, 1)]; put(c, 8.6, y, -7.6, 'bedpan', 30); D(c, 10.6, y, -7.4, 'barrel[facing=up]', (.5, .55, .5), view=.4); put(c, 10.6, y + .56, -7.4, 'candlestick', 0, .2)
    # below: hammocks in two tiers over the mud, a dog kept dry, planks to the kitchen
    for x, z, yy, k in ((-10.5, -4, -1.99, 'hammock_red'), (-5.5, -6, -1.99, 'hammock_white'), (4.5, -5, -1.99, 'hammock_red'), (9.5, -3, -1.99, 'hammock_white')): c.prop(x, yy + 1.0, z + .5, k, (1.6, 1, 1), 0, extra='{view_range:.8f}')
    put(c, 1.4, -2, -1.4, 'white_dog', 20); c.set(-1, -1, -5, S('lantern', hanging=True)); c.set(7, -1, -5, S('lantern', hanging=True))
    for x in range(-344, -308):                                                      # duckboards
        for z in (141, 142):
            if w.is_air(x, w.ground(x, z) + 1, z) and r.random() < .88: w.set(x, w.ground(x, z) + 1, z, S(PLANKS[(x // 3) % 7]))
    c.sound_spot(0, 3, -4, 'place.rain_zinc', 600, 16, .5)


def _bare(c, a, b, h, p):
    """Room of the barrack: single board walls, nothing painted twice."""
    c.clear(a, 1, -8, b, h, -3); d, rail, body, fr, st = PAINT[p]
    for x in ((a - 1, b + 1)):
        if abs(x) == 13: continue
        c.fill(x, 1, -8, x, h, -3, S(body[0], axis='y') if body[0].endswith('log') else body[0]); c.fill(x, 1, -8, x, 1, -3, d)


def kitchen_hut(w):
    """Open kitchen of the camp under palm leaves: one pot, forty bowls."""
    plot(w, -347, 122, -341, 134, mud=.7); c = w.frame(-344, 66, 128); r = w.rng
    c.fill(-3, 0, -5, 3, 0, 5, 'packed_mud')
    for x in (-3, 3):
        for z in (-5, 0, 5): c.fill(x, 1, z, x, 3, z, 'jungle_fence')
    ro = A.roof(c, [(-4, -6, 4, 6)], 4, 'palma_gris', 1, wear=.7, gables=''); F.hearth(c, 0, 1, -4, 'south'); c.fill(-1, 1, -5, 2, 2, -5, 'mud_bricks'); F.table(c, 0, 1, 2, 'east', 4, 2, 'spruce', 'trestle')
    for i in range(7): put(c, .1 + (i % 2) * 1.0, 2.05, .9 + (i // 2) * .95, 'plate_setting', 90 if i % 2 else -90, .34)
    put(c, .6, 2.05, 3.2, 'soup_tureen'); F.bench(c, -1, 1, 2, 'east', 4, 'plank'); F.bench(c, 2, 1, 2, 'west', 4, 'plank')
    F.sacks(c, -2, 1, -4, 'south', 2, ('maize', 'beans')); F.water_jars(c, 3, 1, -3, 'west') if bl_full(c, 4, 1, -3) else D(c, -2.5, 1, -2.4, 'decorated_pot', .8); c.set(0, 4, 2, S('lantern', hanging=True)); c.set(0, 5, 2, S('iron_chain', axis='y')); put(c, .5, 3.9, -1.5, 'fish_string', 0, .6, on='ceiling'); c.sign(-3, 2, 1, ['今日：香蕉', '明日：香蕉'], facing='west', wood='spruce', color='white') if bl_full(c, -2, 2, 1) else c.sign(-3, 1, 7, ['今日：香蕉', '明日：香蕉', '周日：香蕉'], rot=1, wood='spruce', color='white')
    people.put(c, .4, 1, -2.7, 'worker_woman', yaw=176, hand='{id:"minecraft:wooden_shovel",count:1}'); people.put(c, -.55, 1.52, 1.5, 'worker', yaw=-90, sit=True, hand=False); people.put(c, 2.55, 1.52, 2.6, 'worker', yaw=90, sit=True, hand='{id:"minecraft:bowl",count:1}'); people.put(c, 2.55, 1.52, 3.7, 'child_boy', yaw=100, sit=True); P(c, -1.9, 1, -2.6, 'rain_bowls', 1.15, -60); put(c, 3.4, 1, 1.2, 'white_dog', 60)
    for x, z in ((-2.2, -.6), (2.5, -1.8), (-2.3, 4.2), (3.2, 4.4)): put(c, x, 4.55, z, 'banana_stem', x * 50, .5, on='ceiling')
    c.emit(0, 6.4, -3.5, 'campfire_cosy_smoke', (.3, 0, .3), .01, 1, 8, 60); light(c, 0, 3, -2, 10)


def overseer(w):
    """The overseer's house: every barometer says fair, the crates have been packed for years."""
    plot(w, -217, 115, -195, 141, mud=.35); r = w.rng
    for x in range(-217, -194):
        for z in range(118, 142):
            if float(_n(x, z, 3, 1031)) > .42: w.set(x, 66, z, 'grass_block'); w.is_air(x, 67, z) and r.random() < .55 and w.set(x, 67, z, ('short_grass', 'fern', 'short_grass', 'bush')[int(r.integers(4))])
    c = w.frame(-206, 69, 136); n = c.frame(0, 0, -1); h = 4; y = 1; sch = 'cal_verde'
    c.fill(-9, 0, -15, 9, 0, 0, 'pale_oak_planks'); c.clear(-10, 1, -16, 10, 12, 4); piles(c, -9, -15, 9, 0, -1, 3, 'pale_oak_fence')
    for x in range(-9, 10, 3): c.set(x, -2, 0, 'stone_bricks')
    shell(c, -9, -15, 9, -3, 0, h, 'clapboard', sch, .55, core='pale_oak_planks', floor='pale_oak_planks')
    L, B, T = (-7, -13, 0, -5), (3, -9, 7, -5), (3, -12, 7, -11); cut(n, *T, 0, h, 'sky', 'cemento', wet=.3); cut(c, *B, 0, h, 'rose', 'tablas_z', wet=.3); cut(c, *L, 0, h, 'lime', 'tablas', wet=.25)
    ceiling(c, *L, 0, h, 'pale_oak_planks', 'stripped_pale_oak_log', stain=.12); ceiling(c, *B, 0, h, 'pale_oak_planks', 'stripped_pale_oak_log'); ceiling(n, *T, 0, h, 'pale_oak_planks', stain=.2)
    entry(c, -4, 1, -3, 's', 2, 3, sch, open=True, top='glass', glass='lime_stained_glass_pane'); gap(c, 1, -7, 2, -7, 0, 2, facing='east', door='pale_oak_door'); gap(c, 5, -11, 5, -10, 0, 2, door='pale_oak_door')
    win(c, 4, 2, -3, 's', 3, 2, sch, True, 'light_gray_stained_glass_pane', lamp=('lantern', 1)); win(c, -7, 2, -3, 's', 2, 2, sch, True, 'light_gray_stained_glass_pane', lamp='lantern'); win(c, -9, 2, -10, 'w', 3, 2, sch, True, 'light_gray_stained_glass_pane'); win(c, 9, 2, -6, 'e', 2, 2, sch, True, 'light_gray_stained_glass_pane'); win(n, -3, 2, -14, 'n', 3, 2, sch, True, 'light_gray_stained_glass_pane', lamp=('lantern', 0)); win(n, 7, 2, -14, 'n', 1, 2, sch, 'half', 'light_gray_stained_glass_pane')
    ro = A.roof(c, [(-10, -16, 10, 1)], h + 1, 'zinc_pintado', .5, ridge=None, wear=.6, gables='', eave=None); w.replace(-217, 73, 119, -195, 84, 138, ['mangrove_slab'], {'waxed_exposed_cut_copper_slab': 1, 'granite_slab': 1}, .22)
    for x in (-9, -5, -1, 3, 9): c.fill(x, 1, 0, x, h, 0, 'mangrove_fence')
    A.rail(c, -8, 0, -4, 0, 1, 'pale_oak', .3); A.rail(c, 1, 0, 8, 0, 1, 'pale_oak', .4)
    for i in range(3): c.fill(-3, -i, 1 + i, -1, -i, 1 + i, S('pale_oak_stairs', facing='north'))
    for i in range(2): c.fill(-3, -i - 1, 1 + i, -1, -i - 1, 1 + i, 'pale_oak_planks')
    soak(c, -9, -15, 9, -3, 0, .2, .25)
    # verandah
    F.rocking_chair(c, 5, y, -1, 'south', 10); F.rocking_chair(c, 7, y, -1, 'south', -15); F.table_round(c, 6, y, -2, 'dark_oak'); put(c, 6.5, y + .96, -1.5, 'coffee_cup'); put(c, -7.4, y, -1.4, 'trunk_stack', 20, .8); put(c, -6.0, y, -1.8, 'suitcase', 60, .6); put(c, -5.2, y, -.9, 'umbrella_closed', 0, pitch=10); c.sign(0, 2, -2, ['监工', '仍在等', '放晴的电报'], facing='south', wood='pale_oak')
    # living room and office
    F.typewriter_desk(n, -2, y, -12, 'south', 'oak')
    for x, k, s_ in ((-6.55, 'barometer', 1.0), (-5.6, 'barometer', 1.15), (-4.65, 'barometer', .85)): hung(n, x, 2.15, -12, 'south', k, s_); note(n, x, 1.86, -11.96, '晴', 0, .8, '#7a3a10')
    n.sign(-6, 4, -12, ['晴雨计三只', '都说晴'], facing='south', wood='pale_oak'); P(n, -5.5, y, -11.2, 'theodolite', 1.5, 200); P(n, -3.1, y + 1.06, -11.5, 'rain_weatherhouse', .5, 10); P(c, -1.3, y, -5.8, 'house_modern_trunk', 1.35, 178); P(c, -1.6, y, -9.3, 'rain_umb_candy', .8, 40, pitch=180); F.map_wall(c, 0, y + 1, -10, 'west'); hung(c, -4.4, 2.3, -4, 'north', 'photos_b', 1.1); mould(c, *L, 0, h, .25)
    F.sofa(c, 0, y, -10, 'west', 3, 'green'); F.rug(c, -5, -9, -2, -7, y, 'green'); F.table_low(c, -3, y, -8, 'south', 2); put(c, -3.4, y + .57, -7.5, 'dominoes', 20); put(c, -2.4, y + .57, -7.6, 'coffee_pot', 70); D(c, -2.0, y + .57, -7.3, 'glass', (.42, .62, .42)); put(c, -2.0, y + .6, -7.3, 'banana_bunch', 30, .22); note(c, -2.0, y + 1.28, -7.3, '样品一号', 0, .4, '#3a2a18')
    F.fan(c, -3, 4, -8, light=False); people.put(c, -4.5, y, -10.3, 'mr_herbert', yaw=170, hat=False, hand='{id:"minecraft:spyglass",count:1}'); F.crates(c, -7, y, -6, 2, 2, 2, 'mango'); note(c, -5.96, 1.7, -5, '寄往：有太阳的地方', -90, .5, '#2c2018'); F.plant(n, 0, y, -12, 'palm', 1.9); put(c, -6.4, y, -8.6, 'gramophone', 90, .7); F.hat_stand(c, 0, y, -6, hat='pith_helmet'); c.painting(-1, 3, -5, 'north', 'macondo:company_poster') if bl_full(c, -1, 3, -4) and bl_full(c, -1, 2, -4) else None
    F.wall_lamp(c, 0, y + 2, -8, 'west', 'electric'); c.lectern(-7, y, -9, 'east', '天气日报', '监工', ['明日放晴。\n\n（第一天）', '明日放晴。\n\n（第一百天）', '明日放晴。\n\n（第一千天）', '后日放晴。\n\n第一次承认自己可能错了一天。']) ; leak(c, -5.4, -11.0, y, 5); leak(c, -.6, -6.6, y, 5, 'chamberpot'); scatter(c, -6, -11, -1, -6, y, ['paper', 'paper', 'book'], 8, .3)
    for x, z in ((-5, -8), (-1, -10), (-2, -6)): light(c, x, 4, z, 10)
    # bedroom and bath
    F.bed_net(c, 6, y, -9, 'south', color='white', blanket='green'); F.chest_of_drawers(c, 3, y, -9, 'south', w=2, mirror=True); F.rug(c, 4, -7, 6, -6, y, 'rose'); put(c, 3.5, y, -5.4, 'suitcase', 80, .6); light(c, 4, 4, -7, 11); F.wall_lamp(c, 3, y + 2, -6, 'east', 'electric'); c.item_display(5.2, y + .05, -5.6, 'leather_boots', .5, yaw=30, extra='{view_range:.4f}'); D(c, 5.25, y + .2, -5.62, 'moss_carpet', (.2, .4, .2)); put(c, 7.4, y, -6.4, 'chamberpot')
    F.bathtub(n, 3, y, -12, 'south'); F.basin(n, 7, y, -12, 'south'); F.ladder_towel(n, 7, y, -11, 'west'); n.sign(6, 3, -11, ['洗澡请开窗', '省水'], facing='south', wood='pale_oak') if bl_full(n, 6, 3, -12) else n.sign(3, 3, -11, ['洗澡请开窗', '省水'], facing='east', wood='pale_oak'); light(n, 5, 4, -12, 11)
    P(c, 4.6, y, -6.9, 'house_slippers_wine', .34, 160); mould(c, *B, 0, h, .25); mould(n, *T, 0, h, .5); P(n, 3.9, y + .5, -11.45, 'rain_umb_yellow', 1.2, 30, pitch=8); drip(n, 3.9, 4.95, -11.45, 9)
    for q, a, p in ((c, L, 'lime'), (c, B, 'rose'), (n, T, 'sky')): rails(q, *a, 0, h, p)
    A.fence(w, [(-217, 143), (-209, 143)], 'compania'); A.fence(w, [(-204, 143), (-195, 143)], 'compania')


def wires(w, pts):
    """Telegraph line with a single wire: it still says every day that it rains."""
    tops = []
    for x, z in pts:
        g = w.ground(x, z); w.fill(x, g + 1, z, x, g + 8, z, 'spruce_fence'); w.set(x, g, z, 'cobblestone'); w.fill(x, g + 8, z - 1, x, g + 8, z + 1, 'spruce_fence'); w.set(x, g + 9, z + 1, 'end_rod'); w.set(x, g + 9, z - 1, 'end_rod'); KEEP[z + 512, x + 512] = True; tops.append((x + .5, g + 9.3, z + 1.5))
    for p, q in zip(tops, tops[1:]): A.rope(w, p, q, .9, 'black_concrete', .05, 5)


def east_life(w):
    """Carts, lamps, a handcar, wires, people who still go to work."""
    r = w.rng
    for x in (-200, -226, -262, -286, -306, -334): z = 149; g = w.ground(x, z); w.fill(x, 66, z, x, max(g, 66), z, 'dirt') if g < 66 else None; A.lamp(w.frame(x, w.ground(x, z), z, 2), 'aceite'); KEEP[z + 512, x + 512] = True
    wires(w, [(-192, 143), (-222, 143), (-246, 143), (-262, 144), (-284, 144), (-306, 144), (-330, 144), (-354, 144)])
    c = w.frame(-224, w.ground(-224, 146) + 1, 146, 1); F.cart(c, 0, 0, 0, 'south', load='wood'); w.animal(-228.4, w.ground(-228, 146) + 1, 146.5, 'mule', yaw=90, extra='{Silent:1b}')
    for i in range(6): put(w, -223.4 + i * .5, w.ground(-224, 146) + 2.3, 146.2 + (i % 2) * .5, 'banana_stem', i * 60, .42)
    people.put(w, -227.2, w.ground(-227, 145) + 1, 144.7, 'worker', yaw=80, hand=False)
    # handcar at the place where the rails go under
    f = w.frame(-363, w.ground(-363, 152), 152); D(f, .5, 1.35, .5, 'spruce_planks', (1.9, .14, 1.5), 90, 6, view=1.2); D(f, .5, 1.5, .5, 'polished_blackstone_wall', (.3, .8, .3), view=1.2); D(f, .5, 2.2, .5, 'spruce_log[axis=x]', (1.7, .12, .12), 90, 14, view=1.2)
    for a in (-.6, .6):
        for b in (-.5, .5): D(f, .5 + a, .95, .5 + b * 1.3, 'waxed_exposed_copper', (.5, .5, .1), view=1.2)
    w.sign(-361, w.ground(-361, 149) + 1, 149, ['终点站', '以下路段', '请换船'], rot=12, wood='spruce', color='white'); post_lamp(w, -364, 150, y=max(w.ground(-364, 150) + 1, 63), h=3)
    # cut bunches under leaves beside the rows
    for x, z in ((-236, 140), (-301, 158), (-272, 144), (-318, 158), (-204, 158)):
        g = w.ground(x, z)
        for i in range(5): put(w, x + .5 + (i % 3) * .7 - .7, g + 1, z + .5 + (i // 3) * .7, 'banana_stem', i * 50, .5, pitch=0 if i % 2 else 84)
        KEEP[z - 1 + 512:z + 3 + 512, x - 2 + 512:x + 3 + 512] = True
    # the shift that never ends: a file of oilskins carrying stems to the shed
    for i, x in enumerate((-285.4, -281.6, -277.4, -273.8, -269.2)):
        z = 147.9 + .35 * (i % 2); y = w.ground(math.floor(x), math.floor(z)) + 1; people.put(w, x, y, z, 'worker', yaw=-92 + 6 * (i % 3), hat=i % 2 == 0, hand=False); oiled(w, (YELLOW, YELLOW, OLD_OIL)[i % 3], i % 2 == 1); put(w, x - .1, y + 1.05, z + .52, 'banana_stem', i * 70, .5, pitch=78)
    w.mark('plantation', -291.5, 67.2, 145.4, yaw=-84, pitch=-2, title='香蕉种植园', line='雨下到第四年，公司还在记账。')


def fields(w):
    """Rows and rows, all the same and none the same."""
    a = flora.banana_rows(w, (-345, 80, -191, 143), 4, 'x', KEEP); b = flora.banana_rows(w, (-345, 170, -191, 228), 4, 'x', KEEP); r = w.rng
    flora.banana_rows(w, (-345, 155, -191, 161), 4, 'x', KEEP)
    for x in range(-343, -192):                                                      # standing water between the rows
        for z in list(range(82, 142)) + list(range(171, 226)):
            if float(_n(x, z, 5, 1041)) > .72 and not KEEP[z + 512, x + 512]: shallow(w, x, z)
    for x, y, z in (a + b)[::23]: w.emit(x + .5, y + 6.2, z + .5, 'falling_water', (2.4, .3, 2.4), 0, 1, 7, 26)
    return len(a) + len(b)


PARTS = ['land', 'ways', 'packing_shed', 'cableway', 'commissary', 'pay_office', 'barrack', 'kitchen_hut', 'overseer', 'east_life', 'fields', 'fish_house', 'repair_house', 'umbrella_shop', 'school', 'loft', 'bar',
         'counting_house', 'leech_house', 'ballroom', 'chapel', 'square', 'street_life', 'street_people', 'jetty', 'wayside', 'ark', 'rain_machine', 'west_life', 'shore_road', 'green_west']


def seal(w):
    """No water may stand beside a hole: a puddle whose rim was cut away later becomes mud."""
    wet = bl.ids_where(lambda n, p: n == 'water' or p.get('waterlogged') == 'true'); gone = bl.IS_AIR | bl.ids_where(lambda n, p: n == 'light')
    x0, z0, x1, z1 = _B; v = w.view(x0, 56, z0, x1, 72, z1); m = wet[v]; a = gone[v]; bad = np.zeros(m.shape, bool)
    bad[:, 1:] |= a[:, :-1]; bad[:, :-1] |= a[:, 1:]; bad[:, :, 1:] |= a[:, :, :-1]; bad[:, :, :-1] |= a[:, :, 1:]; bad[1:] |= a[:-1]
    v[m & bad] = S('mud')


# free cells and feet height of every room (x0, z0, x1, z1, y, clear height); the last box of a part takes what stands on its porch
ROOMS = {
    'packing_shed': [(-265, 148, -239, 162, 66, 9)], 'commissary': [(-278, 133, -266, 138, 68, 4), (-278, 128, -266, 130, 68, 4), (-281, 139, -263, 144, 67, 6)], 'pay_office': [(-300, 137, -296, 139, 68, 4), (-300, 134, -296, 136, 68, 4)],
    'barrack': [(-337, 129, -332, 134, 70, 4), (-330, 129, -326, 134, 70, 4), (-324, 129, -320, 134, 70, 4), (-318, 129, -313, 134, 70, 4), (-339, 135, -311, 139, 69, 5)], 'kitchen_hut': [(-348, 122, -340, 134, 66, 7)],
    'overseer': [(-213, 123, -206, 131, 70, 4), (-203, 127, -199, 131, 70, 4), (-203, 123, -199, 124, 70, 4), (-216, 133, -196, 137, 69, 5)], 'fish_house': [(-416, 133, -409, 141, 64, 4), (-406, 138, -402, 141, 64, 4), (-406, 133, -402, 135, 64, 4)],
    'repair_house': [(-386, 134, -378, 138, 64, 4), (-375, 134, -372, 138, 64, 4), (-386, 128, -380, 131, 64, 4), (-377, 128, -372, 131, 64, 4), (-389, 140, -369, 144, 63, 5)], 'umbrella_shop': [(-396, 133, -392, 141, 64, 4), (-396, 133, -392, 141, 69, 4)],
    'school': [(-433, 134, -423, 141, 62, 5)], 'loft': [(-453, 131, -441, 142, 64, 7)], 'bar': [(-386, 157, -374, 163, 62, 5), (-378, 166, -374, 168, 62, 5), (-386, 166, -381, 168, 62, 5)], 'counting_house': [(-401, 157, -393, 161, 64, 4), (-401, 164, -393, 166, 64, 4)],
    'leech_house': [(-440, 157, -432, 160, 64, 4), (-440, 163, -432, 168, 64, 4)], 'ballroom': [(-460, 157, -446, 170, 61, 8)], 'chapel': [(-420, 186, -408, 203, 61, 9), (-420, 204, -408, 208, 62, 10)], 'jetty': [(-493, 146, -486, 152, 63, 5)],
    'ark': [(-433, 52, -399, 62, 62, 4), (-420, 55, -412, 59, 68, 4), (-409, 55, -405, 59, 68, 4)], 'rain_machine': [(-355, -28, -352, -25, 67, 4), (-369, -27, -356, -18, 66, 5)]}


def fuse(w, part, i0):
    """The block displays of a room become a few item models (the baker of the Buendia house): same look, a tenth of the entities."""
    from .zone_house_kit import melt
    left = w.ents[i0:]; del w.ents[i0:]
    for k, (x0, z0, x1, z1, y, h) in enumerate(ROOMS.get(part, ())):
        inside = lambda p: x0 - .9 <= p[0] <= x1 + 1.9 and z0 - .9 <= p[2] <= z1 + 1.9 and y - 1.1 <= p[1] <= y + h + .9
        hit = [e['id'] == 'minecraft:block_display' and 'Tags' not in e and abs(float(e['transformation']['left_rotation'][2])) < 1e-6 and inside([float(v) for v in e['Pos']]) for e in left]; i = len(w.ents); w.ents.extend(e for e, q in zip(left, hit) if q); left = [e for e, q in zip(left, hit) if not q]
        if len(w.ents) > i: melt(w, i, f'rain_{part}_{k}')
    w.ents.extend(left)


def build(w, only=None):
    w.tag = 'rain'; KEEP[:] = False; rain_props.build([n for n in (*rain_props.RAIN, *rain_props.UMB) if not os.path.exists(os.path.join(rp.NS, 'items', n + '.json'))])      # drawn once, then they stay in the pack
    for p in PARTS:
        if only is None or p in only: F.SKIP = 0.; i0 = len(w.ents); globals()[p](w); fuse(w, p, i0)
    seal(w)
