"""The land of Macondo: sierra in the east, river with white egg stones, jungle and an ash-grey sea in the north,
great swamp in the south and west.  build() returns a World without vegetation."""
import numpy as np
from numba import njit
from scipy import ndimage as ndi

from . import biomes
from .blocks import S
from .smooth import ball
from .world import World, X0, X1, Y0, Y1, Z0, Z1, SEA

N = 1024
ZZ, XX = np.mgrid[Z0:Z1, X0:X1].astype(np.float32)

RIVER = [(345, -195), (318, -172), (280, -140), (235, -80), (212, -45), (206, -10), (204, 25), (200, 60), (194, 95), (180, 132), (140, 180), (100, 196),
         (60, 205), (20, 212), (-20, 215), (-60, 224), (-95, 238), (-125, 255), (-150, 275), (-185, 320), (-215, 370)]
# the bed the banana company dug to move the river away, behind the cemetery
RIVER2 = [(20, -262), (-20, -244), (-60, -226), (-100, -216), (-135, -214), (-170, -216), (-210, -224), (-260, -236), (-320, -240), (-390, -236), (-450, -232), (-505, -232)]
STREAM = [(455, -275), (440, -262), (428, -240), (408, -232), (392, -215), (378, -212), (366, -203), (356, -199)]       # high stream above the fall

# grass, foliage, water
biomes.own('founding', 0x8DBB58, 0x6FAF3C, 0x5FC6D8)
biomes.own('town', 0x8AB556, 0x6BA83A, 0x4FB0C8)
biomes.own('jungle', 0x5FAE3C, 0x3F9A2C, 0x3E9E94)
biomes.own('sierra', 0x7FA765, 0x5F9A48, 0x55B8CF)
biomes.own('swamp', 0x6F8A3E, 0x64863A, 0x5C6B3A)
biomes.own('grey_sea', 0x8C9A78, 0x7C8E5C, 0x7D8785)
biomes.own('company', 0x5DAA97, 0x4F9E5A, 0x36B7D6)
biomes.own('rain', 0x6A8A55, 0x557D42, 0x6E7752)
biomes.own('galleon', 0x86BE78, 0x57A650, 0x6FB8A8)


def smoothstep(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def noise(scale, seed, octaves=4, gain=.5):
    """Smooth random field in 0..1 (mean .5), features about `scale` blocks wide."""
    rng = np.random.default_rng(seed); out = np.zeros((N, N), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = max(2, int(N / scale * 2 ** o)) + 4
        g = rng.random((n, n)).astype(np.float32)
        z = np.linspace(1, n - 3, N); q = np.meshgrid(z, z, indexing='ij')
        out += amp * ndi.map_coordinates(g, q, order=3, mode='nearest'); tot += amp; amp *= gain
    out /= tot
    return np.clip((out - .5) * 1.9 + .5, 0, 1)


def polyline(pts, step=1.0):
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    from scipy.interpolate import PchipInterpolator, CubicSpline
    s = np.arange(0, t[-1], step); return np.stack([CubicSpline(t, p[:, 0])(s), CubicSpline(t, p[:, 1])(s)], 1)


def distance_to(path):
    """Distance of every column to a path, and the index of the nearest path point."""
    m = np.ones((N, N), bool); ix = np.clip(np.round(path[:, 0]).astype(int) - X0, 0, N - 1); iz = np.clip(np.round(path[:, 1]).astype(int) - Z0, 0, N - 1)
    m[iz, ix] = False; own = np.zeros((N, N), int); own[iz, ix] = np.arange(len(path))
    d, (a, b) = ndi.distance_transform_edt(m, return_indices=True)
    return d.astype(np.float32), own[a, b]


@njit(cache=True)
def _erode(h, mask, drops, seed):
    """Rain drops that carve gullies and drop their load at the foot of the slopes."""
    np.random.seed(seed); n = h.shape[0]
    for _ in range(drops):
        x = np.random.random() * (n - 3) + 1; z = np.random.random() * (n - 3) + 1
        if mask[int(z), int(x)] < .05: continue
        dx = 0.; dz = 0.; v = 1.; w = 1.; load = 0.
        for _s in range(70):
            ix = int(x); iz = int(z); fx = x - ix; fz = z - iz
            a, b, c, d = h[iz, ix], h[iz, ix + 1], h[iz + 1, ix], h[iz + 1, ix + 1]
            gx = (b - a) * (1 - fz) + (d - c) * fz; gz = (c - a) * (1 - fx) + (d - b) * fx
            dx = dx * .1 - gx * .9; dz = dz * .1 - gz * .9; l = (dx * dx + dz * dz) ** .5
            if l < 1e-6: break
            dx /= l; dz /= l; nx = x + dx; nz = z + dz
            if nx < 1 or nz < 1 or nx > n - 3 or nz > n - 3: break
            jx = int(nx); jz = int(nz); gx2 = nx - jx; gz2 = nz - jz
            h0 = a * (1 - fx) * (1 - fz) + b * fx * (1 - fz) + c * (1 - fx) * fz + d * fx * fz
            h1 = h[jz, jx] * (1 - gx2) * (1 - gz2) + h[jz, jx + 1] * gx2 * (1 - gz2) + h[jz + 1, jx] * (1 - gx2) * gz2 + h[jz + 1, jx + 1] * gx2 * gz2
            dh = h1 - h0; cap = max(-dh, .01) * v * w * 5
            if load > cap or dh > 0: q = min(dh, load) if dh > 0 else (load - cap) * .3; load -= q
            else: q = -min((cap - load) * .25, -dh); load -= q
            q *= mask[iz, ix]
            h[iz, ix] += q * (1 - fx) * (1 - fz); h[iz, ix + 1] += q * fx * (1 - fz); h[iz + 1, ix] += q * (1 - fx) * fz; h[iz + 1, ix + 1] += q * fx * fz
            v = (max(0., v * v - dh * 3)) ** .5; w *= .985; x = nx; z = nz
    return h


def town_level(x):
    return np.interp(x, [-345, -160, -146, 0, 26, 100, 130, 190], [68, 68, 69, 69, 68, 68, 66, 66])


def heights():
    n1, n2, n3 = noise(180, 1), noise(60, 2), noise(24, 3, 3)
    warp = (noise(140, 4) - .5) * 70; warp2 = (noise(150, 5) - .5) * 70
    x, z = XX + warp, ZZ + warp2
    h = 66 + (n1 - .5) * 9 + (n2 - .5) * 5 + (n3 - .5) * 1.6
    # hills of the jungle
    jungle = smoothstep(-128, -190, ZZ) * smoothstep(-490, -440, XX)
    h += jungle * (noise(90, 6) * 22 - 4)
    # sierra
    m = smoothstep(262, 390, x + .12 * np.abs(ZZ - 20)) * (1 - smoothstep(455, 512, XX))
    r = 1 - np.abs(noise(170, 7, 6, .52) * 2 - 1); r2 = 1 - np.abs(noise(70, 8, 5, .5) * 2 - 1)
    h += m * (18 + 92 * r ** 1.7 + 26 * r2 ** 1.5) * (1 - .35 * smoothstep(150, 420, np.abs(ZZ)))
    h = _erode(h.astype(np.float64).copy(), (m * .9 + jungle * .35 + .03).astype(np.float64), 420000, 9).astype(np.float32)
    soft = ndi.gaussian_filter(h, 1.5); h = h * (1 - .8 * m) + soft * .8 * m + m * (n3 - .5) * 3
    # clearing of the galleon: a stony shelf
    g = np.hypot((XX - 120) / 46, (ZZ + 300) / 30) + (n2 - .5) * .9 + (n3 - .5) * .3; k = smoothstep(1.7, .85, g); h = h * (1 - k) + (66 + (n3 - .5) * 2) * k
    # plantation plain
    k = smoothstep(-345, -362, XX) * smoothstep(-225, -205, ZZ) * smoothstep(240, 222, ZZ) + smoothstep(-182, -192, XX) * smoothstep(-352, -340, XX) * smoothstep(68, 80, ZZ) * smoothstep(240, 226, ZZ)
    h = h * (1 - np.clip(k, 0, 1)) + (65.6 + (n2 - .5) * 1.6) * np.clip(k, 0, 1)
    # town terrace
    k = smoothstep(-358, -345, XX + (n2 - .5) * 10) * (1 - smoothstep(186, 204, XX)) * smoothstep(-158, -141, ZZ + (n2 - .5) * 10) * (1 - smoothstep(84, 112, ZZ + (n2 - .5) * 16))
    h = h * (1 - k) + town_level(XX) * k
    k = smoothstep(-168, -158, XX) * (1 - smoothstep(-76, -64, XX)) * smoothstep(-206, -194, ZZ) * (1 - smoothstep(-140, -130, ZZ))
    h = h * (1 - k) + 70 * k                                                                            # cemetery hill
    # swamp, sea
    sw = smoothstep(232, 268, ZZ + (n1 - .5) * 50); h = h * (1 - sw) + (59.6 + n2 * 3.6 + (n3 - .5) * 2.2) * sw
    sw2 = smoothstep(-468, -492, XX + (n2 - .5) * 24); h = h * (1 - sw2) + (58.5 + n2 * 4) * sw2
    coast = -432 + (n1 - .5) * 46 + (n2 - .5) * 14
    sea = smoothstep(26, -40, ZZ - coast); h = h * (1 - sea) + 47 * sea
    beach = np.exp(-((ZZ - coast - 4) / 13) ** 2); h = h * (1 - beach * .9) + 63.2 * beach * .9
    far = np.maximum.reduce([smoothstep(425, 505, ZZ), smoothstep(486, 508, XX), smoothstep(-486, -508, XX), smoothstep(-470, -508, ZZ)]); h = h * (1 - far) + 50 * far
    # river
    path = polyline(RIVER); d, own = distance_to(path); s = own / len(path)
    hw = 8.5 + 3.5 * np.exp(-((s - .33) / .12) ** 2) + 3 * smoothstep(.75, 1, s) + (noise(55, 11) - .5) * 7
    bed = SEA - .2 - (3.6 + (n3 - .5) * 1.5) * np.sqrt(np.clip(1 - (d / hw) ** 2, 0, 1))
    bank = SEA + .55 + np.maximum(0, d - hw) * (.30 + .5 * smoothstep(12, 60, d))
    lowland = sw < .35; open_ = smoothstep(14, 78, d + (noise(30, 13) - .5) * 34)
    h = np.where(d < hw, np.minimum(h, bed), np.where(lowland & (d < hw + 22), np.maximum(np.minimum(h, bank), SEA + .6), np.minimum(h, bank) * (1 - open_) + h * open_))
    dryland = (1 - sw) * (1 - sw2) * (1 - sea) * (1 - far); h = np.where((d > hw + 1) & (dryland > .6), np.maximum(h, SEA + 1.4 + n2 * 1.2), h)
    d2, own2 = distance_to(polyline(RIVER2)); s2 = own2 / len(polyline(RIVER2)); w2 = 1.5 + 5 * smoothstep(0, .18, s2) + (n3 - .5) * 1.5
    k = smoothstep(4, 40, d2 + (n2 - .5) * 14); bank2 = SEA + 1.2 + np.maximum(0, d2 - w2) * .45
    h = np.where(d2 < w2, np.minimum(h, SEA - .4 - 2.4 * np.sqrt(np.clip(1 - (d2 / w2) ** 2, 0, 1))), np.where((d2 < 42) & (dryland > .6), np.maximum(np.minimum(h, bank2) * (1 - k) + h * k, SEA + .7), h))
    f_river2 = d2 < w2 + 1
    # plunge pool
    p = np.hypot(XX - 343, ZZ + 196); h = np.where(p < 11, np.minimum(h, 55 + p * .55), h)
    return h, d, own, hw, dict(n1=n1, n2=n2, n3=n3, mount=m, swamp=np.maximum(sw, sw2), sea=sea, coast=coast, jungle=jungle, s=s, river2=f_river2)


def build():
    hf, d, own, hw, f = heights()
    sp = polyline(STREAM, .5); sd, so = distance_to(sp)
    # the high stream runs in steps down to the lip of the fall
    lv = np.round(np.interp(np.arange(len(sp)), [0, len(sp) * .25, len(sp) * .5, len(sp) * .8, len(sp) - 1], [132, 124, 117, 109, 106])).astype(int)
    near = np.hypot(XX - 352, ZZ + 198)
    wob = (f['n2'] - .5) * 26 + (f['n3'] - .5) * 9; side = np.abs(ZZ + 199 + wob * .5)
    face = smoothstep(343, 350, XX + np.where(side > 7, wob * smoothstep(7, 26, side), 0) - smoothstep(20, 80, side) * 22)       # the rock wall, stepping back to both sides
    cliff = face * smoothstep(118, 20, side + (XX - 352) * .25) * (1 - smoothstep(400, 440, XX))
    ledge = np.round((f['n3'] * .6 + f['n1'] * .4) * 5) / 5
    hf = np.maximum(hf, 60 + cliff * (47 + (f['n2'] - .5) * 16 + (ledge - .5) * 10 * smoothstep(8, 30, side)))
    p = np.hypot((XX - 340) / 1.15, ZZ + 196); hf = np.where((p < 10) & (XX < 349), np.minimum(hf, 56 + p * .55), hf)
    se = np.maximum(sd, 3) + smoothstep(5, 22, sd) * ((noise(46, 31, 5, .6) - .5) * 60 + (f['n1'] - .5) * 40); se = np.maximum(se, 3)
    lvl = lv[so]; cut = np.clip(hf, np.where(sd < 8, lvl + .3, 0), lvl + 1 + (se - 3) * (.75 + .03 * se))
    k = smoothstep(9, 40, sd + (f['n2'] - .5) * 16); hf = np.where((sd < 3) & (XX > 350), lvl - 1.0, np.where((sd < 60) & (XX > 350), cut * (1 - k) + hf * k, hf))
    steep = np.maximum(np.abs(np.gradient(hf, axis=0)), np.abs(np.gradient(hf, axis=1)))
    crag = (noise(20, 41, 3, .6) - .5) * 15 + (noise(8, 42, 2) - .5) * 5
    hf = hf + crag * smoothstep(.9, 2.6, ndi.gaussian_filter(steep, 2)) * f['mount'].clip(0, 1) ** .5 * smoothstep(5, 14, sd) * smoothstep(9, 16, np.hypot(XX - 345, ZZ + 198))
    H = np.clip(np.floor(hf + .5), 40, Y1 - 6).astype(np.int16)

    a = np.zeros((Y1 - Y0, N, N), np.uint16)
    n1, n2, n3 = f['n1'], f['n2'], f['n3']
    grain = np.random.default_rng(3).random((N, N)).astype(np.float32); patch = noise(12, 21, 2); vein = noise(35, 22, 3)
    slope = np.maximum(np.abs(np.gradient(hf, axis=0)), np.abs(np.gradient(hf, axis=1)))
    pick = lambda edges, ids, v: np.array([S(i) for i in ids], np.uint16)[np.digitize(v, edges)]
    dry = H >= SEA
    top = np.full((N, N), S('grass_block'), np.uint16); soil = np.full((N, N), S('dirt'), np.uint16)
    top = np.where((patch + (grain - .5) * .12 > .80) & (f['jungle'] > .3), S('podzol'), top); top = np.where((patch + (grain - .5) * .12 < .2) & (f['jungle'] > .3), S('moss_block'), top)
    top = np.where((patch * .7 + n3 * .3 > .77) & (f['jungle'] <= .3) & (grain > .45), S('coarse_dirt'), top)
    rock = pick([.28, .44, .56, .70, .84], ['tuff', 'andesite', 'stone', 'stone', 'cobblestone', 'mossy_cobblestone'], vein * .7 + patch * .3)
    warm = pick([.3, .5, .7], ['tuff', 'stone', 'andesite', 'granite'], vein * .6 + grain * .4)
    stone_at = (slope > 1.25 + (patch - .5) * .5) | ((H > 128) & (slope > .85 + (patch - .5) * .8)) | ((H > 150) & (patch > .3))
    top = np.where(stone_at & dry, np.where(H > 100, warm, rock), top); soil = np.where(stone_at & dry, rock, soil)
    snow = H > 157 + (n2 - .5) * 16 + slope * 2
    top = np.where(snow & (slope < 2.4), S('snow_block'), top)
    # banks and beds
    river = (d < hw + 1) | f['river2']; fade = 1 - smoothstep(.70, .90, f['s']); shore = (d < hw + (2.5 + patch * 5) * (.4 + .6 * fade)) & (H <= SEA + 2) & (grain < fade)
    beach_mix = patch * .75 + grain * .25
    pebble = pick([.34, .45, .56, .66], ['sand', 'gravel', 'calcite', 'diorite', 'gravel'], beach_mix)
    top = np.where(shore, np.where(patch > .3, pebble, top), top)
    top = np.where(river & (H < SEA), pick([.3, .42, .5, .6, .72], ['sand', 'gravel', 'calcite', 'polished_diorite', 'gravel', 'sand'], beach_mix), top)
    sw = f['swamp'] > .5
    top = np.where(sw & (H < SEA), pick([.55, .68], ['mud', 'mud', 'muddy_mangrove_roots'], patch * .8 + grain * .2), top)
    top = np.where(sw & (H == SEA), pick([.45, .7, .85], ['mud', 'moss_block', 'grass_block', 'muddy_mangrove_roots'], patch * .6 + grain * .4), top)
    grey = pick([.22, .42, .6, .78], ['gravel', 'light_gray_concrete_powder', 'dead_bubble_coral_block', 'sand', 'light_gray_concrete_powder'], grain * .55 + patch * .45)
    sea = (ZZ < f['coast'] + 15 + (patch - .5) * 8) & (H <= SEA + 3)
    top = np.where(sea, grey, top); soil = np.where(sea, S('andesite'), soil)
    lake = (H < SEA) & ~river & ~sw & ~sea; top = np.where(lake, pick([.5], ['gravel', 'sand'], grain), top)

    mossy = (patch > .5) & (H < 112)
    strata = ndi.gaussian_filter1d(np.random.default_rng(12).random(Y1 - Y0 + 60), 1.6); strata = (strata - strata.min()) / np.ptp(strata)
    lean = (n2 * 26 + n1 * 20).astype(int)
    for y in range(Y1 - Y0):
        q = strata[np.clip(y + lean, 0, len(strata) - 1)] * .72 + vein * .28
        deep = np.where(mossy, pick([.3, .48, .62, .8], ['mossy_cobblestone', 'tuff', 'stone', 'andesite', 'cobblestone'], q), pick([.3, .46, .62, .74], ['tuff', 'andesite', 'stone', 'granite', 'stone'], q))
        a[y] = np.where(y < H - 3, deep, np.where(y < H, soil, np.where(y == H, top, np.where(y <= SEA, S('water'), 0))))
    a[0] = S('bedrock')

    names = ['macondo:town', 'macondo:founding', 'macondo:jungle', 'macondo:sierra', 'macondo:swamp', 'macondo:grey_sea', 'macondo:company', 'macondo:rain', 'macondo:galleon', 'ocean']
    q = lambda v: v[::4, ::4]
    b = np.zeros((N // 4, N // 4), np.uint8); x, z = q(XX) + (q(n2) - .5) * 24, q(ZZ) + (q(n3) - .5) * 24
    b[x > 102] = 1; b[z < -125] = 2; b[x > 268] = 3; b[(q(f['swamp']) > .35)] = 4
    b[(x < -348) & (z > -210)] = 7; b[(x < -188) & (z >= 74) & (z < 238)] = 7
    b[(q(XX) >= -344) & (q(XX) < -188) & (q(ZZ) >= -128) & (q(ZZ) < 68)] = 6
    b[np.hypot((q(XX) - 120) / 60, (q(ZZ) + 300) / 42) < 1] = 8; b[q(ZZ) < q(f['coast']) + 14] = 5
    w = World(a, H, b, names)
    _stream(w, sp, lv); _eggs(w, polyline(RIVER), .33, 77); _eggs(w, polyline(RIVER2), .42, 79, 4.5); _boulders(w, f, slope)
    return w


def _stream(w, sp, lv):
    """Water of the high stream, its little steps, and the great fall into the pool."""
    a = w.a; W = S('water'); F = S('water', level=8)
    done = {}
    for (px, pz), l in zip(sp, lv):
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                x, z = int(round(px)) + dx, int(round(pz)) + dz
                if dx * dx + dz * dz <= 7 and x > 350: done[(x, z)] = min(done.get((x, z), 999), l)
    for (x, z), l in done.items():
        i, k = x - X0, z - Z0; a[l - Y0 + 1:l - Y0 + 7, k, i] = 0; a[l - Y0, k, i] = W; a[l - Y0 - 1, k, i] = S('stone'); w.height[k, i] = l - 1
    for (x, z), l in done.items():
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = done.get((x + dx, z + dz))
            if o and o < l:
                a[o - Y0 + 1:l - Y0 + 1, z + dz - Z0, x + dx - X0] = F
    lip = lv[-1]
    for z in range(-202, -194):
        for x in range(344, 352):
            edge = 1 if z in (-202, -195) else 0
            if 349 - edge <= x <= 351 - edge:
                a[SEA - Y0 + 1:lip - Y0 + 1, z - Z0, x - X0] = F
                a[56 - Y0:SEA - Y0 + 1, z - Z0, x - X0] = W; w.height[z - Z0, x - X0] = 55
            if x > 351 - edge: a[lip - Y0, z - Z0, x - X0] = W


EGG = {'full': {'smooth_quartz': 5, 'calcite': 4, 'polished_diorite': 2, 'white_terracotta': 1}, 'stairs': 'smooth_quartz_stairs', 'slab': 'smooth_quartz_slab'}
EGG2 = {'full': {'polished_diorite': 5, 'calcite': 3, 'diorite': 2}, 'stairs': 'polished_diorite_stairs', 'slab': 'polished_diorite_slab'}


def _eggs(w, path, thick, seed, half=9.5):
    """White polished boulders like prehistoric eggs, thickest where the village stands."""
    rng = np.random.default_rng(seed); placed = []; n = len(path); big = half > 6
    for i in range(26, n - 90, 1):
        s = i / n; p = .40 * np.exp(-((s - thick) / .11) ** 2) + .07
        if rng.random() > p: continue
        t = path[min(i + 1, len(path) - 1)] - path[i - 1]; t /= np.linalg.norm(t)
        o = rng.normal(0, 1) * half * .68 if rng.random() < .75 else rng.choice([-1, 1]) * rng.uniform(half, half * 1.6)
        x, z = path[i] + np.array([-t[1], t[0]]) * o
        r = rng.choice([1.3, 1.7, 2.2, 2.8, 3.6], p=[.3, .28, .22, .14, .06]) * (1.1 if p > .3 else .85) * (1 if big else .72)
        if any((x - a) ** 2 + (z - b) ** 2 < (r + c + .3) ** 2 for a, b, c in placed): continue
        placed.append((x, z, r)); y = w.height[int(z) - Z0, int(x) - X0]
        ball(w, x, y + r * .42, z, r * 1.25, r * .92, r * .9, EGG if rng.random() < .7 else EGG2, tilt=rng.uniform(0, 3.1))


def _boulders(w, f, slope):
    """Mossy rocks in the jungle and grey ones on the slopes."""
    rng = np.random.default_rng(78)
    moss = {'full': {'mossy_cobblestone': 4, 'tuff': 2, 'stone': 1, 'moss_block': 1}, 'stairs': 'mossy_cobblestone_stairs', 'slab': 'mossy_cobblestone_slab'}
    grey = {'full': {'andesite': 3, 'stone': 2, 'tuff': 2}, 'stairs': 'andesite_stairs', 'slab': 'andesite_slab'}
    for _ in range(420):
        x, z = rng.integers(-100, 490), rng.integers(-420, 240)
        i = (z - Z0, x - X0)
        if not (f['jungle'][i] > .6 or f['mount'][i] > .25) or w.height[i] < SEA + 1 or w.height[i] > 150: continue
        if np.hypot((x - 120) / 40, (z + 300) / 26) < 1: continue
        r = rng.choice([1.2, 1.8, 2.6, 3.6], p=[.4, .3, .2, .1])
        ball(w, x, w.height[i] + r * .3, z, r * 1.2, r * .9, r, moss if f['jungle'][i] > .3 else grey, tilt=rng.uniform(0, 3))
