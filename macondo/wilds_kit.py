"""Tools of the wilds: paths cut into the mountains, untouched-looking clearings, a few large models."""
import math

import numpy as np
from scipy import ndimage as ndi
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import coo_matrix

from . import arch as A, blocks as bl, connect, es, furn as F, people, props_a as pa, props_b as pb, zone_gypsies as gy
from .blocks import S
from .world import VEC, X0, Z0, SEA

TAU = math.tau
Big, cloth, scallops, pic, boards, frame_, tone = gy.Big, gy.cloth, gy.scallops, gy.pic, gy.boards, gy.frame_, gy.tone
rnd, pick = gy.rnd, gy.pick
PLACES = {}                                                                  # middle of every station, for tests and pictures
FAR = '{Tags:["wil"],view_range:%.2ff,brightness:{sky:15,block:%d}}'


def show(c, b, x, y, z, yaw=0, view=2.4, block=0, scale=1., natural=False):
    """Write a Big model (metres, origin where it stands) and stand it at the point. The tag keeps it out of the streaming."""
    if b.name not in Big.ALL: b.done()
    c.prop(x, y, z, b.name, Big.ALL[b.name] * scale, yaw, extra='{Tags:["wil"],view_range:%.2ff}' % view if natural else FAR % (view, block))


def big(name): return Big('w_' + name)


# ------------------------------------------------------------------ paths
def route(w, pts, box, steep=5.):
    """Way over the hills through the given points that avoids climbing."""
    x0, z0, x1, z1 = box; h = ndi.gaussian_filter(w.height[z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1].astype(float), 1.2); n, m = h.shape; idx = np.arange(n * m).reshape(n, m); I, J, V = [], [], []
    for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
        a = idx[:n - dz, max(0, -dx):m - max(0, dx)]; b = idx[dz:, max(0, dx):m + min(0, dx)]; L = math.hypot(dx, dz); s = np.abs(h.flat[a] - h.flat[b]) / L; hh = (h.flat[a] + h.flat[b]) / 2
        I.append(a.ravel()); J.append(b.ravel()); V.append((L * (1 + (s * steep) ** 2 + 30 * (hh < SEA + .5))).ravel())
    g = coo_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n * m, n * m)).tocsr(); out = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        _, p = dijkstra(g, False, idx[az - z0, ax - x0], return_predecessors=True); k = idx[bz - z0, bx - x0]; l = []
        while k >= 0: l.append((k % m + x0, k // m + z0)); k = p[k]
        out += l[::-1][1 if out else 0:]
    return out


def path(w, pts, h=None, smooth=3., slope=.42, step=.5):
    """Dense centre line with heights: array [x, z, y]. h: heights given for the points (else read from the ground)."""
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.arange(0, t[-1] + step / 2, step); q = np.stack([np.interp(s, t, p[:, 0]), np.interp(s, t, p[:, 1])], 1)
    if smooth: k = q.copy(); q = np.stack([ndi.gaussian_filter1d(q[:, i], smooth / step, mode='nearest') for i in (0, 1)], 1); q[0], q[-1] = k[0], k[-1]
    if h is not None: y = np.interp(s, t, h)
    else:
        g = w.height[np.rint(q[:, 1]).astype(int) - Z0, np.rint(q[:, 0]).astype(int) - X0].astype(float); y = ndi.gaussian_filter1d(g, 6 / step, mode='nearest'); d = slope * step
        up, lo = y.copy(), y.copy()
        for r in (range(1, len(y)), range(len(y) - 2, -1, -1)):
            for i in r: j = i - 1 if r.step > 0 else i + 1; up[i] = max(up[i], up[j] - d); lo[i] = min(lo[i], lo[j] + d)
        y = (up + lo) / 2
    return np.stack([q[:, 0], q[:, 1], y], 1)


def nearest(P, box):
    """For every column of a box: distance to the path and index of the nearest point."""
    x0, z0, x1, z1 = box; m = np.ones((z1 - z0 + 1, x1 - x0 + 1), bool); ix, iz = np.rint(P[:, 0]).astype(int) - x0, np.rint(P[:, 1]).astype(int) - z0
    ok = (ix >= 0) & (iz >= 0) & (ix < m.shape[1]) & (iz < m.shape[0]); own = np.zeros(m.shape, int); m[iz[ok], ix[ok]] = False; own[iz[ok], ix[ok]] = np.nonzero(ok)[0]
    d, (a, b) = ndi.distance_transform_edt(m, return_indices=True); k = own[a, b]; zz, xx = np.mgrid[z0:z1 + 1, x0:x1 + 1]
    for r in range(-3, 4): j = np.clip(k + r, 0, len(P) - 1); e = np.hypot(P[j, 0] - xx, P[j, 1] - zz); q = e < d; d = np.where(q, e, d); k = np.where(q, j, k)
    return d, k


ROCK = ('stone', 'andesite', 'tuff', 'cobblestone', 'granite')
STEPS = {'mud': (['packed_mud', 'coarse_dirt', 'packed_mud', 'dirt_path', 'gravel'], ('granite_slab', 'tuff_slab', 'cobblestone_slab', 'granite_slab', 'andesite_slab')), 'stone': (['cobblestone', 'andesite', 'gravel', 'stone', 'packed_mud'], ('cobblestone_slab', 'andesite_slab', 'tuff_slab', 'cobblestone_slab'))}


def raise_(c, h, t, top, x, z):
    """Heap up a column from surface h to t: earth on top, rock below."""
    c[h:t] = S('dirt')
    if t - h > 3: c[h:t - 2] = S(pick(('stone', 'andesite', 'cobblestone', 'tuff'), x // 2, z // 2, 'rs'))
    c[t] = top


def carve(w, P, hw=1.6, reach=9, cut=1.5, bank=1.3, kind='mud', high=5, wear=.12, edge=True, over=None):
    """Lay a walkable path of half-block steps along P and ease the slopes on both sides. over: function(x, z, y) -> free height above the path (galleries under rock)."""
    x0, z0 = np.floor(P[:, :2].min(0)).astype(int) - reach - 2; x1, z1 = np.ceil(P[:, :2].max(0)).astype(int) + reach + 2; x0, z0, x1, z1 = max(x0, 263), max(z0, X0), min(x1, 511), min(z1, 511)
    d, k = nearest(P, (x0, z0, x1, z1)); y = P[k, 2]; H = w.height; r = w.rng; zz, xx = np.nonzero(d <= reach); rag = A.noise(xx * 1. + x0, 0 * xx, zz * 1. + z0, 3., 4) - .5; body, slab = STEPS[kind]
    for i, (z, x) in enumerate(zip(zz + z0, xx + x0)):
        e = d[z - z0, x - x0]; hs = y[z - z0, x - x0]; c = w.a[:, z - Z0, x - X0]; h = int(H[z - Z0, x - X0]); top = c[h]
        if e <= hw + rag[i] * .9:
            q = round(hs * 2) / 2; f = int(math.floor(q)); half = q > f
            if f > h: raise_(c, h, f, top, x, z)
            free = (over(x, z, f) if over else None) or max(h - f, high) + 1; c[f + 1:min(f + 1 + free + half, 191)] = 0
            n_ = A.noise(x * 1., 0., z * 1., 2.6, 9) * .999; b = body[int(n_ * len(body))]; c[f] = S('packed_mud' if half and b == 'dirt_path' else b); c[f - 1] = S('dirt') if kind == 'mud' else c[f - 1]
            if half: c[f + 1] = S(slab[int(min(.999, max(0., A.noise(x * 1., 3., z * 1., 3.4, 19) * 1.2 - .1 + .12 * (r.random() - .5))) * len(slab))])
            H[z - Z0, x - X0] = f
        else:
            g = e - hw; hi, lo = hs + .3 + max(0, g - .6) * cut * (1 + .5 * rag[i]) + (rag[i] * 2 if g > 2 else 0), hs - .4 - g * bank * (1 - .4 * rag[i]); t = int(round(min(max(h, lo), hi)))
            if t == h or (over and t < h and over(x, z, int(hs))): continue
            rock = abs(t - hs) > 2.6 and t < h and rag[i] > -.25
            if t < h: c[t + 1:h + 1] = 0; c[h + 1:h + 4] = 0; c[t] = c[t] if rock else (top if not bl.STATE_NAME[top] in ('snow_block',) else top); (c.__setitem__(slice(t - 2, t), S('dirt')) if not rock else None)
            elif t - h > 7: continue
            else: raise_(c, h, t, top, x, z)
            H[z - Z0, x - X0] = t
    return P


def at(P, x, z):
    """Index of the path point nearest to (x, z)."""
    return int(np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - z)))


def shelf(w, cx, cz, r, y, squash=1., cut=1.3, bank=1.2, reach=9, ground=None, rag=1.2):
    """Level a round place of radius r at ground height y with eased slopes; keeps the natural surface unless ground is given."""
    H = w.height
    for z in range(int(cz - r * squash - reach), int(cz + r * squash + reach) + 1):
        for x in range(max(263, int(cx - r - reach)), min(511, int(cx + r + reach)) + 1):
            n = A.noise(x * 1., 0., z * 1., 4., 14) - .5; e = math.hypot(x - cx, (z - cz) / squash) - r + n * rag * 2; c = w.a[:, z - Z0, x - X0]; h = int(H[z - Z0, x - X0]); top = c[h]
            t = y if e <= 0 else int(round(min(max(h, y - .3 - e * bank), y + .3 + max(0, e - .7) * cut)))
            if t < h: c[t + 1:h + 4] = 0; c[t] = top if e < 2 or n < 0 else c[t]; c[t - 2:t] = S('dirt') if e < 2 else c[t - 2:t]
            elif t - h > 9: continue
            elif t > h: raise_(c, h, t, top, x, z)
            if e <= 0: c[t] = S('grass_block') if ground is None else S(pick(ground, x // 2, z // 2, 'g') if isinstance(ground, (list, tuple)) else ground); c[t + 1:t + 7] = 0
            H[z - Z0, x - X0] = t


def soil(w, cx, cz, r, mats=('packed_mud', 'coarse_dirt', 'dirt_path'), squash=1., rag=2.):
    """Trodden ground with a ragged rim."""
    for z in range(int(cz - r * squash - 2), int(cz + r * squash + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            n = A.noise(x * 1., 0., z * 1., 2.5, 24); y = w.ground(x, z)
            if math.hypot(x - cx, (z - cz) / squash) < r + (n - .5) * 2 * rag and w.name(x, y, z) in ('grass_block', 'moss_block', 'podzol', 'coarse_dirt', 'dirt', 'mud'):
                w.set(x, y, z, mats[min(int(A.noise(x * 1., 0., z * 1., 3.2, 25) * len(mats)), len(mats) - 1)])


GRASS = {'short_grass': 9, 'tall_grass': 1.6, 'fern': 1.2, 'dandelion': .3, 'oxeye_daisy': .25, 'azure_bluet': .3}


def tufts(w, box, mix=GRASS, cover=.3, inside=lambda x, z: True):
    """Low plants, and with them the mark 'somebody has been here' that keeps the wilderness out."""
    keys = list(mix); p = np.array(list(mix.values()), float); p /= p.sum(); r = w.rng; x0, z0, x1, z1 = box
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            if not inside(x, z): continue
            y = w.ground(x, z); n = w.name(x, y, z)
            if n not in ('grass_block', 'podzol', 'moss_block', 'dirt', 'coarse_dirt') or not w.is_air(x, y + 1, z): continue
            u = A.noise(x * 1., 0., z * 1., 5., 31); force = (x + 2 * (z % 2)) % 3 == 0 and z % 2 == 0
            if r.random() < cover * (.3 + 1.6 * u) or force and w.a[y, z - Z0, x - X0] == S('grass_block') and r.random() < .55:
                k = keys[r.choice(len(keys), p=p)]; w.set(x, y - 1, z, 'coarse_dirt')
                if k in ('tall_grass', 'large_fern', 'rose_bush', 'peony', 'lilac', 'sunflower', 'tall_dry_grass_') and w.is_air(x, y + 2, z): w.tall(x, y + 1, z, k)
                elif k not in ('tall_grass', 'large_fern', 'rose_bush'): w.set(x, y + 1, z, k)
            elif force: w.set(x, y - 1, z, 'coarse_dirt')


def claim_water(w, box, inside=lambda x, z: True):
    """Mark open water as built (the bed changes invisibly) so that no mangroves close the view."""
    for z in range(box[1], box[3] + 1):
        for x in range(box[0] + z % 2, box[2] + 1, 3):
            y = w.ground(x, z)
            if y < SEA and inside(x, z): w.set(x, y - 1, z, 'clay')


def claim_land(w, box, inside=lambda x, z: True):
    """The same for land: one buried block in three is changed, so nothing grows here afterwards."""
    for z in range(box[1], box[3] + 1):
        for x in range(box[0] + z % 2, box[2] + 1, 3):
            y = w.ground(x, z)
            if y >= SEA and inside(x, z): w.set(x, y - 2, z, 'packed_mud' if w.name(x, y - 2, z) != 'packed_mud' else 'clay')


# ------------------------------------------------------------------ small things
def sign(c, x, y, z, lines, facing=None, rot=0, wood='spruce', color='black', **k):
    """Sign; a wall sign moves along its wall to the next solid block."""
    if facing:
        dx, dz = VEC[facing]; full = lambda X, Y, Z: (bool(connect._FULL[c.get(X - dx, Y, Z - dz)].all()) or c.name(X - dx, Y, Z - dz) == 'spruce_fence') and (c.is_air(X, Y, Z) or c.name(X, Y, Z) == 'light')
        for dy in (0, -1):
            for t in (0, 1, -1, 2, -2):
                if full(x + t * abs(dz), y + dy, z + t * abs(dx)): return c.sign(x + t * abs(dz), y + dy, z + t * abs(dx), lines, facing, rot, wood, color, **k)
        return print('no wall for', lines)
    c.sign(x, y, z, lines, facing, rot, wood, color, **k)


def item(c, x, y, z, id_, s=.5, yaw=0, flat=False, comp='{}', view=.5): F._i(c, x, y, z, id_, s, yaw, flat, comp, view)


def bit(c, x, y, z, state, s, yaw=0, pitch=0, view=.6, bright=None): F._d(c, x, y, z, state, s, yaw, pitch, view, bright)


def light(c, x, y, z, l=7): c.is_air(x, y, z) and c.set(x, y, z, S('light', level=l))


def lit(c, x, y, z, kind='lantern', drop=0):
    """Lantern hung from the ceiling cell above y, `drop` chains lower."""
    for i in range(drop): c.set(x, y - i, z, 'iron_chain')
    c.set(x, y - drop, z, S(kind, hanging=True))


def fire(c, x, y, z, smoke=True, pot=False, stones=True):
    c.set(x, y, z, S('campfire', lit=True, signal_fire=False)); X, Y, Z = c.ptc(x + .5, y + .5, z + .5)
    if stones:
        for i in range(7): a = i * TAU / 7 + .3; bit(c, x + .5 + math.cos(a) * .82, y, z + .5 + math.sin(a) * .82, ('cobblestone', 'andesite', 'stone')[i % 3], (.34, .24 + .06 * (i % 3), .3), 40 * i)
    if pot:
        b = big('tripod')
        if b.name not in Big.ALL: [b.bar((math.cos(a) * .95, 0, math.sin(a) * .95), (0, 1.75, 0), .07, 'oak') for a in (0, 2.1, 4.2)]; b.bar((0, 1.0, 0), (0, 1.7, 0), .03, 'black')
        show(c, b, x + .5, y, z + .5, 0, .8, natural=True); F.pot(c, x + .5, y + .62, z + .5, .5)
    c.w.sound_spot(X, Y, Z, 'event.fire_wood', 400, 14, .7)


def grave_board(c, x, y, z, lines, yaw=0): c.sign(x, y, z, lines, None, int(round(yaw / 22.5)) % 16, 'spruce', 'black')


_ground = bl.ids_where(lambda n, p: n in connect._soil or n in ('mud', 'packed_mud', 'muddy_mangrove_roots', 'gravel') or not (n in ('air', 'water', 'light') or n.endswith(('_carpet', 'fern', 'grass', 'bush')) or n in ('stone', 'andesite', 'tuff', 'granite', 'cobblestone', 'mossy_cobblestone', 'diorite')))


def tidy(w, box):
    """Take away carpets and small plants that lost their ground."""
    v = w._view(*box); low = w.names_mask(v, ('moss_carpet', 'pale_moss_carpet', 'fern', 'short_grass', 'bush', 'short_dry_grass', 'dead_bush', 'leaf_litter', 'azalea', 'flowering_azalea')); hit = low[1:] & ~_ground[v[:-1]]; v[1:][hit] = 0


def nearest_d(P, x, z): return float(np.hypot(P[:, 0] - x, P[:, 1] - z).min())


def ridge_tent(c, x, y, z, name, cols, yaw=0, L=4.6, half=2.0, H=2.7, seed=1, view=2.):
    """Patched ridge tent, ridge along z, open to the south, as one model; (x, z) its middle, y the ground it stands on."""
    b = big('tent_' + name); pt = cloth(cols, .9, seed, .3, ('leather', 'dirty'), .6); n = 4; Z = [L / 2 - L * i / n for i in range(n + 1)]; top = lambda i: H - .16 * math.sin(i / n * math.pi)
    for s in (-1, 1):
        for i in range(n):
            a, e = (Z[i], Z[i + 1]); ta, te = top(i), top(i + 1); mid = (half * .56 * s, (ta + te) / 2 * .44)
            for (x0, f0), (x1, f1) in (((0, 1.), (.52, .42)), ((.52, .42), (1.06, 0.))):
                q = [(s * half * x0, ta * f0, a), (s * half * x0, te * f0, e), (s * half * x1, te * f1, e), (s * half * x1, ta * f1, a)]; q = q if s > 0 else [q[1], q[0], q[3], q[2]]
                b.quad(*q, lambda S_, T, P, i=i, x0=x0: pt((i + (S_ if s > 0 else 1 - S_)) * L / n, x0 * 3 + T * 1.5, P))
    b.quad((-.02, H, Z[-1]), (.02, H, Z[-1]), (half, 0, Z[-1]), (-half, 0, Z[-1]), lambda S_, T, P: pt(S_ * half * 2, T * H, P))
    for s in (-1, 1): b.quad(*((lambda A_, B_: (A_, B_, (B_[0] + s * .25, 0, Z[0] + .3), (A_[0] + s * .25, 0, Z[0] + .3)))(*sorted([(s * half * .62, H * .42, Z[0]), (s * half * 1.0, H * .1, Z[0])], key=lambda q: q[0]))), lambda S_, T, P: pt(S_ * .8 + 3, T * 1.2, P))
    for zz in (Z[0] + .02, Z[-1] - .02): b.bar((0, 0, zz), (0, H + .3, zz), .1, 'oak')
    b.bar((0, H + .02, Z[0] + .3), (0, H + .02, Z[-1] - .3), .09, 'oak')
    for s in (-1, 1):
        for zz, d in ((Z[0], 1.3), (Z[-1], -1.3)): b.rope((0, H + .1, zz), (s * 1.6, .05, zz + d), 0, .035); b.bar((s * 1.6, -.1, zz + d), (s * 1.68, .3, zz + d * 1.05), .07, 'oak')
    show(c, b, x, y, z, yaw, view)


# ------------------------------------------------------------------ painted things for walls
def board(name, im, w, frame='walnut', light=0, t=.05):
    """Picture w metres wide in a frame, flat on z = 0, looking south, origin in its middle."""
    h = w * im.shape[0] / im.shape[1]; b = big(name); W, H = w / 2, h / 2; b.quad((-W, H, .012), (W, H, .012), (W, -H, .012), (-W, -H, .012), pic(im), light=light, px=max(im.shape[1] / w, 24), grow=0, both=False)
    if frame:
        for p, q in (((-W, H, .02), (W, H, .02)), ((-W, -H, .02), (W, -H, .02)), ((-W, -H, .02), (-W, H, .02)), ((W, -H, .02), (W, H, .02))): b.bar(p, q, t, frame)
    return b


def im_window():
    """A window for a room that must not have one."""
    i = pb.canvas(56, 60, '9fd0ea', 255); i[34:] = pb.rgba('3f86ac'); i[36::4, ::3] = pb.rgba('6fb0cf'); i[52:] = pb.rgba('e6d5a0'); pb.disc(i, 42, 11, 5, 5, 'ffe27a'); pb.poly(i, [(8, 52), (10, 24), (13, 24), (13, 52)], '6b4a24')
    for a in (-1, 1, 0): pb.line(i, 11, 24, 11 + a * 9, 20 + abs(a) * 5, '2f7a35'); pb.line(i, 11, 23, 11 + a * 8, 24 + abs(a) * 5, '3f9446')
    i[:, 26:30] = pb.rgba('f0ead8'); i[28:31] = pb.rgba('f0ead8'); return i


def im_pirate():
    i = pb.canvas(48, 60, '5b3b22', 255); yy, xx = np.mgrid[0:60, 0:48]; i[(xx + yy) % 7 == 0] = pb.rgba('654428'); pb.poly(i, [(6, 60), (12, 42), (36, 42), (42, 60)], '1f2a44'); pb.disc(i, 24, 43, 11, 4, 'efe6cf'); pb.disc(i, 24, 28, 9, 11, 'd9a27a'); pb.poly(i, [(16, 32), (32, 32), (28, 46), (24, 50), (20, 46)], '8a3d1c'); pb.poly(i, [(8, 20), (40, 20), (33, 9), (24, 6), (15, 9)], '1a1512'); pb.line(i, 8, 20, 40, 20, 'c9a24a')
    pb.disc(i, 20, 27, 1.6, 1.3, 'fffaf0'); pb.disc(i, 20.4, 27, .8, .9, '1b1b1b'); pb.poly(i, [(25, 25), (31, 25), (31, 30), (26, 30)], '15110e'); pb.line(i, 16, 22, 32, 27, '15110e'); pb.line(i, 21, 36, 28, 35, '7a2a1c'); return i


def im_iguana():
    i = pb.canvas(72, 44, 'e9dfc3', 255); pb.disc(i, 34, 24, 15, 6, '5f8f3a'); pb.disc(i, 52, 19, 6, 4.5, '6fa045'); pb.line(i, 20, 24, 6, 32, '5f8f3a'); pb.line(i, 20, 25, 6, 33, '5f8f3a'); pb.line(i, 6, 32, 2, 28, '5f8f3a')
    for x in range(24, 46, 4): pb.poly(i, [(x, 19), (x + 2, 13), (x + 4, 19)], '3f6b28')
    for x in (26, 42): pb.line(i, x, 29, x - 3, 37, '4a7a30'); pb.line(i, x + 3, 29, x + 6, 37, '4a7a30')
    pb.disc(i, 54, 18, 1.2, 1.2, '1b1b1b'); pb.poly(i, [(44, 12), (60, 12), (56, 6), (48, 6)], 'd9668a'); pb.line(i, 48, 22, 57, 22, 'a82429'); return i


for _n in ('chart', 'swampchart'): es.picture('gyp_w_' + _n, '此处有海盗')


def im_chart():
    i = pb.canvas(84, 56, 'e2d3ab', 255); yy, xx = np.mgrid[0:56, 0:84]; land = xx < 30 + 6 * np.sin(yy / 6) + 3 * np.sin(yy / 2.3); i[land] = pb.rgba('c4a566'); e = land & ~np.roll(land, -1, 1); i[e] = pb.rgba('5a3a1a')
    for k in range(14): pb.disc(i, 34 + 3.2 * k, 40 - 14 * math.sin(k / 4.4), .8, .8, 'a82429')
    pb.line(i, 74, 24, 80, 30, 'a82429'); pb.line(i, 80, 24, 74, 30, 'a82429'); gy.star(i, 66, 46, 6, '7a5a2a', 4, .3); pb.latin(i, 59, 11, 'Aquí hay', '5a2018', 'palai.ttf', 12, at='m'); pb.latin(i, 59, 21, 'piratas', '5a2018', 'palai.ttf', 12, at='m'); return i


def shelf_things(c, x, y, z, yaw, things, w=1.2):
    """Board on the wall with a row of small items; (x, z) the middle on the wall plane."""
    a = math.radians(yaw); fx, fz = -math.sin(a), math.cos(a); rx, rz = -fz, fx
    bit(c, x + fx * .13, y, z + fz * .13, 'spruce_planks', (w, .05, .26), yaw)
    for i, t in enumerate(things): d = (i + .5) / len(things) * w - w / 2; item(c, x + fx * .13 + rx * d, y + .17, z + fz * .13 + rz * d, t, .26, yaw)
