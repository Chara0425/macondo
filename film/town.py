"""The finished map as it lies on the disk, for a camera: blocks, light, things, people, and what is free air among them.

    from town import Town;  t = Town()                 # reads the save if it is newer than the cache in SPF/cache (15 s)
    t.clear((60, 75, -30), .35)                        # is the ball round the point empty?     t.near(points) -> distances to the nearest surface
    t.sight(a, b)                                      # share of free lines from a to b (b a point, or a list of points)
    t.find('pianola')                                  # [dict(pos, yaw, box, kind, model)]     names may hold * and ?
    t.people('ursula*')                                # [dict(who, name, pos, yaw, eye, stance, says)]
    t.fly([(230, 72, -20), ...], .5, frames=600)       # path through free air: array (frames, 5) of x y z yaw pitch

Coordinates and angles are Minecraft's: +x east, +y up, +z south, yaw 0 south, 90 west, pitch down.  A surface is what the game draws: the quads of
the block models, of the mod's things (models.bin) and of the people in their stance, so a table is a table and not its box."""
import fnmatch
import glob
import gzip
import heapq
import json
import math
import os
import struct
import sys
import zipfile
import zlib

import numpy as np
from numba import njit, prange, set_num_threads
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__)); SOURCE = os.path.dirname(HERE); MAP = os.path.join(os.path.dirname(SOURCE), '马孔多'); sys.path.insert(0, SOURCE)
from macondo import blocks as bl, models, nbt, render as R                       # noqa: E402
from macondo.paths import WORK                                                   # noqa: E402

SPF = os.path.join(WORK, 'film'); CACHE = os.path.join(SPF, 'cache'); GEN = os.path.join(CACHE, 'mod', 'assets', 'macondo'); DATA = os.path.join(CACHE, 'mod', 'data', 'macondo'); JAR = os.path.join(os.path.dirname(SOURCE), '模组', 'macondo-1.0.0.jar')
X0, Y0, Z0, W, H, D = -512, 0, -512, 1024, 192, 1024; ORG = np.array([X0, Y0, Z0], float); CELL = 4
set_num_threads(6); FPS = 60
_I3 = np.eye(3); rot = models._rot


# ---------------------------------------------------------------- reading the save
def _chunks(path):
    b = open(path, 'rb').read()
    for i in range(1024):
        o = int.from_bytes(b[4 * i:4 * i + 3], 'big') * 4096
        if o: yield nbt.loads(zlib.decompress(b[o + 5:o + 4 + int.from_bytes(b[o:o + 4], 'big')]))


def _state(p):
    """Id of a palette entry; the mod's holders of things count as (glowing) air or water."""
    n, q = p['Name'].split(':')[1], p.get('Properties', {})
    if n == 'thing': return bl.S('light', level=q['level'], waterlogged=q['waterlogged']) if q['level'] != '0' or q['waterlogged'] == 'true' else bl.AIR
    return bl.state_of(n, q)


def _unpack(longs, n, bits):
    per = 64 // bits; v = longs.astype(np.uint64)[:, None] >> (np.arange(per, dtype=np.uint64) * np.uint64(bits)); return (v & np.uint64((1 << bits) - 1)).ravel()[:n].astype(np.int64)


def plain(v):
    """NBT values as plain Python ones."""
    if isinstance(v, dict): return {k: plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [plain(x) for x in v]
    if isinstance(v, bool) or isinstance(v, str): return v
    if isinstance(v, int): return int(v)
    if isinstance(v, float): return float(v)
    return None


def read_blocks(rx0=-1):
    """(ids, light, biomes, names, things) of the four regions from x = rx0 * 512 on. light: sky << 4 | lamp, as the game worked it out."""
    a, L, bi, names, things = np.zeros((H, D, W), np.uint16), np.zeros((H, D, W), np.uint8), np.zeros((D // 4, W // 4), np.uint8), [], []
    for rx in (rx0, rx0 + 1):
        for rz in (-1, 0):
            for c in _chunks(os.path.join(MAP, 'region', f'r.{rx}.{rz}.mca')):
                i, k = (c['xPos'] - rx0 * 32) * 16, c['zPos'] * 16 - Z0; S = {int(s['Y']): s for s in c['sections']}; lit = [y for y, s in S.items() if 'SkyLight' in s]
                for y in range(H // 16):
                    s = S[y]; b = s['block_states']; pal = np.array([_state(p) for p in b['palette']], np.uint16); v = a[y * 16:y * 16 + 16, k:k + 16, i:i + 16]
                    v[...] = pal[_unpack(b['data'].a, 4096, max(4, (len(pal) - 1).bit_length()))].reshape(16, 16, 16) if 'data' in b else pal[0]; q = np.zeros((2, 4096), np.uint8)
                    for j, n in enumerate(('BlockLight', 'SkyLight')):
                        if n in s: z = np.array(s[n], np.int8).astype(np.uint8); q[j, ::2] = z & 15; q[j, 1::2] = z >> 4
                        elif j and (not lit or y > max(lit)): q[1] = 15
                    L[y * 16:y * 16 + 16, k:k + 16, i:i + 16] = (q[1] << 4 | q[0]).reshape(16, 16, 16)
                    if y == 4:
                        m = s['biomes']; ids = [names.index(n) if n in names else names.append(n) or len(names) - 1 for n in map(str, m['palette'])]
                        g = _unpack(m['data'].a, 64, (len(ids) - 1).bit_length()).reshape(4, 4, 4)[0] if 'data' in m else np.zeros((4, 4), int); bi[k // 4:k // 4 + 4, i // 4:i // 4 + 4] = np.array(ids)[g]
                things += [plain(e) for e in c['block_entities'] if e['id'] == 'macondo:thing' and e.get('T')]
    return a, L, bi, names, things


def _cache():
    """The save once and for all as arrays."""
    os.makedirs(CACHE, exist_ok=True); z = zipfile.ZipFile(JAR); z.extractall(os.path.join(CACHE, 'mod'), [n for n in z.namelist() if n.startswith(('assets/macondo/models.bin', 'assets/macondo/textures/', 'data/macondo/'))])
    a, L, bi, names, things = read_blocks(); np.save(CACHE + '/blocks.npy', a); np.save(CACHE + '/light.npy', L); np.save(CACHE + '/biome.npy', bi)
    ents = [plain(e) for f in glob.glob(os.path.join(MAP, 'entities', 'r.*.mca')) for c in _chunks(f) for e in c['Entities']]
    json.dump(dict(biomes=names, things=things, ents=ents), open(CACHE + '/things.json', 'w', encoding='utf-8'), ensure_ascii=False)


# ---------------------------------------------------------------- shapes: the quads the mod draws
class Pictures:
    """All textures in one long array."""
    def __init__(self): self.data, self.off, self.wh, self.n, self.ids = [], [], [], 0, {}

    def get(self, name):
        if name not in self.ids:
            ns, n = name.split(':'); f = os.path.join(GEN, 'textures', n + '.png') if ns == 'macondo' and not n.startswith('mc/') else os.path.join(models.A, 'textures', n.removeprefix('mc/') + '.png'); im = np.array(Image.open(f).convert('RGBA')); h, w = im.shape[:2]
            if h > w and h % w == 0 and os.path.exists(f + '.mcmeta'): im = im[:w]
            self.ids[name] = len(self.off); self.off.append(self.n); self.wh.append(im.shape[1::-1]); self.n += im.shape[0] * im.shape[1]; self.data.append(im.reshape(-1, 4))
        return self.ids[name]


def _holes(T, i, U, memo={}):
    """Has the part U of picture i clear spots?"""
    k = i, *(int(v) for v in (*U.min(0), *np.ceil(U.max(0))))
    if k not in memo: w, h = T.wh[i]; memo[k] = bool((T.data[i].reshape(h, w, 4)[max(k[2], 0):max(k[4], k[2] + 1), max(k[1], 0):max(k[3], k[1] + 1), 3] < 26).any())
    return memo[k]


def _models(T):
    """{name: (corners (n,4,3) TL BL BR TR, uv in texels (n,4,2), normals, tex, tint, flags, glow)}"""
    b = gzip.open(os.path.join(GEN, 'models.bin')).read(); i = 0; out = {}
    def u(f): nonlocal i; r = struct.unpack_from('>' + f, b, i); i += struct.calcsize('>' + f); return r[0]
    def s(): nonlocal i; n = u('H'); r = b[i:i + n].decode(); i += n; return r
    sp = [s() for _ in range(u('i'))]; dt = np.dtype([('s', '>i2'), ('f', 'i1'), ('g', 'i1'), ('t', '>i4'), ('n', '>f4', 3), ('p', '>f4', 12), ('u', '>f4', 8)])
    for _ in range(u('i')):
        k = s(); n = u('i'); q = np.frombuffer(b, dt, n, i); i += dt.itemsize * n; tex = np.array([T.get(sp[j]) for j in q['s']], int); wh = np.array(T.wh, float)[tex]
        out[k] = q['p'].astype(float).reshape(n, 4, 3), q['u'].astype(float).reshape(n, 4, 2) * wh[:, None], q['n'].astype(float), tex, q['t'].astype(int), q['f'].astype(int), q['g'].astype(int)
    return out


def _boxes(T, tex, parts, tw=64, th=64):
    """Quads of the boxes of a figure: [(u, v, x0 y0 z0 x1 y1 z1, grow, matrix 3x4 from pixels to blocks)], pictures without a clear pixel only."""
    t = T.get(tex); w = T.wh[t][0] // tw; im = T.data[t].reshape(T.wh[t][1], T.wh[t][0], 4)[..., 3]; P, U, N = [], [], []
    for u, v, x0, y0, z0, x1, y1, z1, g, M in parts:
        a, h, d = x1 - x0, y1 - y0, z1 - z0; x0, y0, z0, x1, y1, z1 = x0 - g, y0 - g, z0 - g, x1 + g, y1 + g, z1 + g
        for c, p, q, e, f, n in (([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], u + d, v + d, a, h, (0, 0, -1)), ([(x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1)], u + 2 * d + a, v + d, a, h, (0, 0, 1)),
                                 ([(x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0)], u, v + d, d, h, (-1, 0, 0)), ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], u + d + a, v + d, d, h, (1, 0, 0)),
                                 ([(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)], u + d, v, a, d, (0, -1, 0)), ([(x0, y1, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1)], u + d + a, v, a, d, (0, 1, 0))):
            if not im[int(q * w):int((q + f) * w), int(p * w):int((p + e) * w)].any(): continue
            P.append(np.array(c, float) / 16 @ M[:, :3].T + M[:, 3]); U.append(np.array([(p, q), (p, q + f), (p + e, q + f), (p + e, q)], float) * w); m = M[:, :3] @ np.array(n, float); N.append(m / np.linalg.norm(m))
    n = len(P); return np.array(P), np.array(U), np.array(N), np.full(n, t), np.zeros(n, int), np.zeros(n, int), np.zeros(n, int)


def _join(l): return tuple(np.concatenate(q) for q in zip(*l))


def _moved(q, M): P = q[0] @ M[:, :3].T + M[:, 3]; n = q[2] @ np.linalg.inv(M[:, :3]); return P, q[1], n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), *q[3:]


def _figure(T, S, e):
    """One person in his stance, round his own position (Posture.java and Figure.java)."""
    pi = math.pi; k = e['scale']; st = e['stance'].upper(); hand, hat = e.get('hand', ''), e.get('hat', ''); yaw, pitch = e['Rotation']; sit, duck, hold = st == 'SITTING', st == 'CROUCHING', hand and hand != 'aim'; deg = 180 / pi
    lift, lean, arm, hd = 3.2 * duck, .4 * duck, -pi / 5 * sit, pitch / deg; d = 4 * duck
    p = [(0, 4.2 * duck, 0, hd, 0, 0), (0, lift, 0, .5 * duck, 0, 0), (-5, 2 + lift, 0, (arm / 2 - pi / 10 if hold else arm) + lean, 0, .05), (5, 2 + lift, 0, arm + lean, 0, -.05),
         *([(-1.9, 12, 0, -1.4137, pi / 10, .0785), (1.9, 12, 0, -1.4137, -pi / 10, -.0785)] if sit else [(-1.9, 12, d, 0, .005, .005), (1.9, 12, d, 0, -.005, -.005)])]
    if hand == 'aim': p[2] = (*p[2][:3], -pi / 2 + .1 + hd, -.3, p[2][5]); p[3] = (*p[3][:3], -1.5 + hd, .6, p[3][5])
    if st == 'SWIMMING': p[0] = (*p[0][:3], -pi / 4, 0, 0); p[2] = (*p[2][:3], 0, pi, pi); p[3] = (*p[3][:3], 0, pi, pi); p[4] = (*p[4][:3], .3, *p[4][4:]); p[5] = (*p[5][:3], -.3, *p[5][4:])
    A, o = _I3 * k, np.array([0, -.125 * k * duck, 0])
    if st == 'LYING': A = A @ rot('y', yaw) @ rot('z', 90) @ rot('y', 270)
    elif st == 'SWIMMING': A = A @ rot('y', 180 - yaw) @ rot('x', -90); o = o + A @ np.array([0, -1, .3])
    else: A = A @ rot('y', 180 - yaw)
    A = A @ np.diag([-.9375, -.9375, .9375]); o = o + A @ np.array([0, -1.501, 0]); M = []
    for x, y, z, rx, ry, rz in p: M.append(np.c_[A @ rot('z', rz * deg) @ rot('y', ry * deg) @ rot('x', rx * deg), o + A @ (np.array([x, y, z]) / 16)])
    w = 3 if e.get('slim') else 4; B = [(0, 0, 32, 0, -4, -8, -4, 4, 0, 4, .5), (16, 16, 16, 32, -4, 0, -2, 4, 12, 2, .25), (40, 16, 40, 32, 1 - w, -2, -2, 1, 10, 2, .25), (32, 48, 48, 48, -1, -2, -2, w - 1, 10, 2, .25), (0, 16, 0, 32, -2, 0, -2, 2, 12, 2, .25), (16, 48, 0, 48, -2, 0, -2, 2, 12, 2, .25)]
    out = [_boxes(T, 'macondo:entity/people/' + e['skin'], [r for (u, v, u2, v2, *b, g), m in zip(B, M) for r in ((u, v, *b, 0, m), (u2, v2, *b, g, m))])]
    if e.get('cape'): c = M[1]; A = c[:, :3] @ rot('x', 6) @ rot('y', 180); out.append(_boxes(T, 'macondo:entity/people/' + e['cape'], [(0, 0, -5, 0, -1, 5, 16, 0, 0, np.c_[A, c[:, 3] + c[:, :3] @ np.array([0, 0, .125])])], 64, 32))
    if hat and hat[0] != '#': out.append(_moved(S[hat + '@head'], np.c_[M[0][:, :3] @ rot('y', 180) @ np.diag([.625, -.625, -.625]), M[0][:, 3] + M[0][:, :3] @ np.array([0, -.25, 0])]))
    if hold: Q = rot('x', -90) @ rot('y', 180); out.append(_moved(S[hand + '@thirdperson_righthand'], np.c_[M[2][:, :3] @ Q, M[2][:, 3] + M[2][:, :3] @ (Q @ np.array([1 / 16, .125, -.625]) + (.5 / 16 if e.get('slim') else 0, 0, 0))]))
    return _join(out)


_BEAST = dict(chicken=(.4, .7, .5, 0xF2EFE8), cat=(.3, .45, .8, 0xB99B78), pig=(.8, .85, 1.2, 0xE59A95), parrot=(.35, .75, .35, 0xC8281E), goat=(.7, 1.1, 1.2, 0xD8D0C2), mule=(1., 1.6, 1.8, 0x5A3D2A), donkey=(1., 1.5, 1.7, 0x8C7F74), horse=(1.1, 1.7, 2., 0x7A4A2A), cow=(.9, 1.35, 1.7, 0x6B4630), salmon=(.25, .35, .9, 0xB04A40),
              cod=(.2, .3, .7, 0xB09A70), rabbit=(.35, .4, .5, 0xB59A78), wolf=(.5, .8, 1., 0xB0A8A0), boat=(1.3, .5, 1.8, 0x7A5230), frog=(.4, .3, .4, 0x6A9A40), other=(.5, .6, .6, 0x907060))


def _beast(T, e):
    """An animal as a box of about its size."""
    n = e['id'].split(':')[1]; a, h, d, c = _BEAST['boat' if n.endswith('boat') else n if n in _BEAST else 'other']; k = .5 if e.get('Age', 0) < 0 else next((q['base'] for q in e.get('attributes', []) if q['id'].endswith('scale')), 1.)
    if n == 'parrot': c = (0xC8281E, 0x2A50C8, 0x3CA828, 0x38C0D0, 0x909090)[e.get('Variant', 0) % 5]
    q = list(_boxes(T, 'minecraft:block/white_wool', [(0, 0, -8 * a, 0, -8 * d, 8 * a, 16 * h, 8 * d, 0, np.c_[rot('y', -e['Rotation'][0]) * k, np.zeros(3)])], 16, 16)); q[1] = np.clip(q[1], 1, 14); q[4] = np.full(len(q[0]), 16 + c); return tuple(q)


def _tree(P, leaf=6):
    """Bounding boxes in boxes over quads: nodes (n, 6), what they hold (n, 2): first child or -first quad - 1, count; and the order of the quads."""
    lo, hi = P.min(1) - 1e-4, P.max(1) + 1e-4; mid = (lo + hi) / 2; box, kid, order, todo = [None], [None], [], [(0, np.arange(len(P)))]
    while todo:
        j, i = todo.pop(); box[j] = (*lo[i].min(0), *hi[i].max(0))
        if len(i) <= leaf: kid[j] = -len(order) - 1, len(i); order += list(i); continue
        a = np.argmax(np.ptp(mid[i], axis=0)); i = i[np.argsort(mid[i, a], kind='stable')]; h = len(i) // 2; kid[j] = len(box), 0; box += [None, None]; kid += [None, None]; todo += [(kid[j][0], i[:h]), (kid[j][0] + 1, i[h:])]
    return np.array(box), np.array(kid), np.array(order)


# ---------------------------------------------------------------- kernels
@njit(inline='always')
def _in(b, ox, oy, oz, ix, iy, iz):
    """Where a ray enters and leaves a box."""
    a0 = (b[0] - ox) * ix; a1 = (b[3] - ox) * ix; b0 = (b[1] - oy) * iy; b1 = (b[4] - oy) * iy; c0 = (b[2] - oz) * iz; c1 = (b[5] - oz) * iz
    return max(min(a0, a1), min(b0, b1), min(c0, c1)), min(max(a0, a1), max(b0, b1), max(c0, c1))


@njit
def _things(V, ox, oy, oz, dx, dy, dz, t0, tmax, hit):
    """Nearest quad of a thing between t0 and tmax: fills hit with t, colour, alpha, normal, glow, flags, instance. V: the arrays of Town._view."""
    first, items, inst_m, inst_i, inst_b, node_b, node_k, qf, qi, td, to, twh, _ = V; big = 1e12; best = tmax; H_, D_, W_ = first.shape[0], first.shape[1], first.shape[2]; found = False
    jx = 1 / dx if abs(dx) > 1e-9 else big; jy = 1 / dy if abs(dy) > 1e-9 else big; jz = 1 / dz if abs(dz) > 1e-9 else big; stack = np.empty(48, np.int64)
    e0, e1 = _in(np.array([0., 0, 0, W_ * CELL, H_ * CELL, D_ * CELL]), ox, oy, oz, jx, jy, jz); t = max(t0, e0 + 1e-6)
    if e1 <= t: return False
    x = int(math.floor((ox + dx * t) / CELL)); y = int(math.floor((oy + dy * t) / CELL)); z = int(math.floor((oz + dz * t) / CELL)); sx = 1 if dx > 0 else -1; sy = 1 if dy > 0 else -1; sz = 1 if dz > 0 else -1
    tx = ((x + (dx > 0)) * CELL - ox) * jx; ty = ((y + (dy > 0)) * CELL - oy) * jy; tz = ((z + (dz > 0)) * CELL - oz) * jz; ax, ay, az = abs(jx) * CELL, abs(jy) * CELL, abs(jz) * CELL
    if abs(dx) < 1e-9: tx = big
    if abs(dy) < 1e-9: ty = big
    if abs(dz) < 1e-9: tz = big
    while t < best and 0 <= x < W_ and 0 <= y < H_ and 0 <= z < D_:
        for k in range(first[y, z, x, 0], first[y, z, x, 0] + first[y, z, x, 1]):
            i = items[k]; a, b = _in(inst_b[i], ox, oy, oz, jx, jy, jz)
            if b < max(a, t0) or a > best: continue
            m = inst_m[i]; px = m[0] * ox + m[1] * oy + m[2] * oz + m[3]; py = m[4] * ox + m[5] * oy + m[6] * oz + m[7]; pz = m[8] * ox + m[9] * oy + m[10] * oz + m[11]
            ux = m[0] * dx + m[1] * dy + m[2] * dz; uy = m[4] * dx + m[5] * dy + m[6] * dz; uz = m[8] * dx + m[9] * dy + m[10] * dz
            vx = 1 / ux if abs(ux) > 1e-12 else big; vy = 1 / uy if abs(uy) > 1e-12 else big; vz = 1 / uz if abs(uz) > 1e-12 else big; stack[0] = inst_i[i, 0]; n = 1
            while n:
                n -= 1; j = stack[n]; a, b = _in(node_b[j], px, py, pz, vx, vy, vz)
                if b < max(a, t0) or a > best: continue
                c, w = node_k[j]
                if c > 0: stack[n] = c; stack[n + 1] = c + 1; n += 2; continue
                for q in range(-c - 1, -c - 1 + w):
                    o = qf[q]; dn = ux * o[9] + uy * o[10] + uz * o[11]
                    if abs(dn) < 1e-12: continue
                    th = ((o[0] - px) * o[9] + (o[1] - py) * o[10] + (o[2] - pz) * o[11]) / dn
                    if th <= t0 or th >= best: continue
                    rx = px + ux * th - o[0]; ry = py + uy * th - o[1]; rz = pz + uz * th - o[2]; s = (rx * o[3] + ry * o[4] + rz * o[5]) * o[18]; r = (rx * o[6] + ry * o[7] + rz * o[8]) * o[19]
                    if s < 0 or s > 1 or r < 0 or r > 1: continue
                    e = qi[q, 0]; u = min(max(int(o[12] + s * o[14] + r * o[16]), 0), twh[e, 0] - 1); v = min(max(int(o[13] + s * o[15] + r * o[17]), 0), twh[e, 1] - 1); f = to[e] + v * twh[e, 0] + u
                    if td[f, 3] < 26: continue
                    best = th; found = True; g = qi[q, 1]; hit[0] = th; hit[1] = td[f, 0] / 255.; hit[2] = td[f, 1] / 255.; hit[3] = td[f, 2] / 255.; hit[4] = td[f, 3] / 255.
                    if g == 1: hit[1] *= .49; hit[2] *= .74; hit[3] *= .42
                    elif g == 2 or g == 3: hit[1] *= .28; hit[2] *= .71; hit[3] *= .1
                    elif g >= 16: g -= 16; hit[1] *= (g >> 16 & 255) / 255.; hit[2] *= (g >> 8 & 255) / 255.; hit[3] *= (g & 255) / 255.
                    nx = m[0] * o[9] + m[4] * o[10] + m[8] * o[11]; ny = m[1] * o[9] + m[5] * o[10] + m[9] * o[11]; nz = m[2] * o[9] + m[6] * o[10] + m[10] * o[11]; l = math.sqrt(nx * nx + ny * ny + nz * nz) * (-1 if nx * dx + ny * dy + nz * dz > 0 else 1)
                    hit[5] = nx / l; hit[6] = ny / l; hit[7] = nz / l; hit[8] = max(qi[q, 3], inst_i[i, 1]); hit[9] = qi[q, 2]; hit[10] = i
        if tx <= ty and tx <= tz: t = tx; tx += ax; x += sx
        elif ty <= tz: t = ty; ty += ay; y += sy
        else: t = tz; tz += az; z += sz
    return found


@njit(inline='always')
def _quad(px, py, pz, o, u, v):
    """Distance of a point to the parallelogram o + s u + t v (right-angled ones exactly)."""
    x, y, z = px - o[0], py - o[1], pz - o[2]; uu = u[0] * u[0] + u[1] * u[1] + u[2] * u[2]; vv = v[0] * v[0] + v[1] * v[1] + v[2] * v[2]
    s = min(max((x * u[0] + y * u[1] + z * u[2]) / max(uu, 1e-12), 0.), 1.); t = min(max((x * v[0] + y * v[1] + z * v[2]) / max(vv, 1e-12), 0.), 1.)
    x -= s * u[0] + t * v[0]; y -= s * u[1] + t * v[1]; z -= s * u[2] + t * v[2]; return math.sqrt(x * x + y * y + z * z)


@njit
def _cloth(px, py, pz, o, u, v, f, e, V, r):
    """The same for a picture with holes in it, a curtain or a net: distance to its nearest painted spot, on a grid of r / 6."""
    td, to, twh = V[9], V[10], V[11]; x, y, z = px - o[0], py - o[1], pz - o[2]; lu = math.sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2]) + 1e-9; lv = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) + 1e-9; s0 = (x * u[0] + y * u[1] + z * u[2]) / lu ** 2; t0 = (x * v[0] + y * v[1] + z * v[2]) / lv ** 2; best = r
    for i in range(-6, 7):
        s = s0 + i * r / 6 / lu
        if s < 0 or s > 1: continue
        for j in range(-6, 7):
            t = t0 + j * r / 6 / lv
            if t < 0 or t > 1: continue
            a = min(max(int(f[12] + s * f[14] + t * f[16]), 0), twh[e, 0] - 1); b = min(max(int(f[13] + s * f[15] + t * f[17]), 0), twh[e, 1] - 1)
            if td[to[e] + b * twh[e, 0] + a, 3] < 26: continue
            best = min(best, math.sqrt((x - s * u[0] - t * v[0]) ** 2 + (y - s * u[1] - t * v[1]) ** 2 + (z - s * u[2] - t * v[2]) ** 2))
    return best


@njit(parallel=True, cache=True)
def _near(a, T, F, V, P, r):
    """For every point: distance (at most r) to the nearest surface, to the nearest small plant, and to the nearest person; 0 inside a full block."""
    klass, qf0, qi0, astart, acount, alt0 = T[0], T[2], T[3], T[4], T[5], T[6]; first, items, inst_m, inst_i, inst_b, node_b, node_k, qf, qi = V[0], V[1], V[2], V[3], V[4], V[5], V[6], V[7], V[8]; H_, D_, W_ = a.shape; out = np.full((len(P), 3), r)
    for n in prange(len(P)):
        px, py, pz = P[n]; g = out[n]
        for iy in range(max(int(py - r - 1), 0), min(int(py + r + 1) + 1, H_)):
            for iz in range(max(int(pz - r - 1), 0), min(int(pz + r + 1) + 1, D_)):
                for ix in range(max(int(px - r - 1), 0), min(int(px + r + 1) + 1, W_)):
                    s = a[iy, iz, ix]; k = klass[s]
                    if k == 0: continue
                    if k == 1 or k == 4: dx = max(ix - px, 0., px - ix - 1); dy = max(iy - py, 0., py - iy - 1); dz = max(iz - pz, 0., pz - iz - 1); g[0] = min(g[0], math.sqrt(dx * dx + dy * dy + dz * dz)); continue
                    q0 = astart[alt0[s]]; c = 1 if F[s] else 0
                    for q in range(q0, q0 + acount[alt0[s]]):
                        if qf0[q, 0] == qf0[q, 0]: g[c] = min(g[c], _quad(px - ix, py - iy, pz - iz, qf0[q, 0:3], qf0[q, 3:6], qf0[q, 6:9]))
        for iy in range(max(int((py - r) // CELL), 0), min(int((py + r) // CELL) + 1, first.shape[0])):
            for iz in range(max(int((pz - r) // CELL), 0), min(int((pz + r) // CELL) + 1, first.shape[1])):
                for ix in range(max(int((px - r) // CELL), 0), min(int((px + r) // CELL) + 1, first.shape[2])):
                    for k in range(first[iy, iz, ix, 0], first[iy, iz, ix, 0] + first[iy, iz, ix, 1]):
                        i = items[k]; b = inst_b[i]; c = 2 if inst_i[i, 2] else 0; dx = max(b[0] - px, 0., px - b[3]); dy = max(b[1] - py, 0., py - b[4]); dz = max(b[2] - pz, 0., pz - b[5])
                        if dx * dx + dy * dy + dz * dz >= g[c] * g[c]: continue
                        A = V[12][i]; stack = np.empty(48, np.int64); stack[0] = inst_i[i, 0]; m = 1; o = np.empty(3); u = np.empty(3); v = np.empty(3)
                        while m:
                            m -= 1; j = stack[m]; e, w = node_k[j]; bb = node_b[j]; cx, cy, cz = (bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2; hx, hy, hz = bb[3] - cx, bb[4] - cy, bb[5] - cz; dd = 0.
                            for y in range(3): lo = A[y * 4] * cx + A[y * 4 + 1] * cy + A[y * 4 + 2] * cz + A[y * 4 + 3]; hw = abs(A[y * 4]) * hx + abs(A[y * 4 + 1]) * hy + abs(A[y * 4 + 2]) * hz; dd += max(abs(P[n, y] - lo) - hw, 0.) ** 2
                            if dd >= g[c] * g[c]: continue
                            if e > 0: stack[m] = e; stack[m + 1] = e + 1; m += 2; continue
                            for q in range(-e - 1, -e - 1 + w):
                                if qi[q, 2] & 4: continue                                    # painted sunshine
                                for y in range(3):
                                    o[y] = A[y * 4] * qf[q, 0] + A[y * 4 + 1] * qf[q, 1] + A[y * 4 + 2] * qf[q, 2] + A[y * 4 + 3]; u[y] = A[y * 4] * qf[q, 3] + A[y * 4 + 1] * qf[q, 4] + A[y * 4 + 2] * qf[q, 5]; v[y] = A[y * 4] * qf[q, 6] + A[y * 4 + 1] * qf[q, 7] + A[y * 4 + 2] * qf[q, 8]
                                l = _quad(px, py, pz, o, u, v)
                                if l < g[c]: g[c] = _cloth(px, py, pz, o, u, v, qf[q], qi[q, 0], V, g[c]) if qi[q, 4] else l
    return out


@njit(parallel=True, cache=True)
def _free(a, T, G, F, V, A, B):
    """How far one sees from A towards B (1: all the way), and whether through glass."""
    out = np.ones(len(A)); clip = np.array([0, 0, 0, a.shape[2] - 1, a.shape[0] - 1, a.shape[1] - 1])
    for i in prange(len(A)):
        hit = np.zeros(16); d = B[i] - A[i]; l = math.sqrt((d * d).sum()); d = d / l; h = R._trace(a, T, clip, G, F, A[i, 0], A[i, 1], A[i, 2], d[0], d[1], d[2], l, False, hit)
        if h > 0: out[i] = min(1., hit[0] / l)
        if _things(V, A[i, 0], A[i, 1], A[i, 2], d[0], d[1], d[2], 1e-3, l * out[i], hit): out[i] = hit[0] / l
    return out


# ---------------------------------------------------------------- the town
def look_at(p, q):
    """Yaw and pitch from p to q."""
    d = np.asarray(q, float) - np.asarray(p, float); return math.degrees(math.atan2(-d[0], d[2])), -math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))


def axes(yaw, pitch):
    """Forward, right, up of a camera."""
    y, p = math.radians(yaw), math.radians(pitch); f = np.array([-math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p)]); r = np.array([-math.cos(y), 0, -math.sin(y)]); return f, r, np.cross(r, f)


def project(cam, p, fov, aspect=16 / 9):
    """Where a point lies in the picture: x, y from -1 to 1 (right, up), and its depth."""
    f, r, u = axes(cam[3], cam[4]); d = np.asarray(p, float) - np.asarray(cam[:3], float); k = math.tan(math.radians(fov) / 2); z = d @ f; w = np.where(np.abs(z) < 1e-6, 1e-6, z); return np.stack([d @ r / w / k / aspect, d @ u / w / k, z], -1)


class Town:
    def __init__(self):
        seen = CACHE + '/things.json'; made = max(os.path.getmtime(f) for f in [JAR, *glob.glob(os.path.join(MAP, 'region', '*.mca'))])
        if not os.path.exists(seen) or os.path.getmtime(seen) < made: _cache()                    # a newer map: read it again
        self.a = np.load(CACHE + '/blocks.npy', mmap_mode='r'); self.light = np.load(CACHE + '/light.npy', mmap_mode='r'); self.biome = np.load(CACHE + '/biome.npy'); j = json.load(open(CACHE + '/things.json', encoding='utf-8'))
        self.biomes, self.things, self.ents = j['biomes'], j['things'], j['ents']; self.map = json.load(open(os.path.join(MAP, 'macondo_map.json'), encoding='utf-8'))
        self.folk = [{'scale': 1., 'stance': 'standing', **e} for e in self.ents if e['id'] == 'macondo:person']; self.ents = [e for e in self.ents if e['id'] != 'macondo:person'] + self.folk; self._shapes(); self._ground()

    def _ground(self):
        pal = np.zeros((len(self.biomes), 9)); h = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255
        for i, n in enumerate(self.biomes):
            f = json.load(open(os.path.join(DATA, 'worldgen', 'biome', n.split(':')[1] + '.json'), encoding='utf-8'))['effects']; pal[i] = np.concatenate([h(f['grass_color']), h(f['foliage_color']), h(f['water_color']) ** 2.2])
        self.G = pal[self.biome]

    def _shapes(self):
        """Everything that is not a block, as instances of shapes in a coarse grid."""
        T = Pictures(); S = self.models = _models(T); name, inst = {}, []                                   # inst: (shape name, 3x4, light, person?, about)
        for e in self.things:
            c = np.array([e['x'], e['y'], e['z']], float)
            for t in e['T']:
                t['at'] = c
                for p in t['p']: m = np.array(p['t'], '>i4').tobytes(); m = np.frombuffer(m, '>f4').astype(float).reshape(3, 4).copy(); m[:, 3] += c; inst.append((p['m'], m, p.get('l', 0), 0, t))
        self.plain_count = len(inst); at = lambda e: np.c_[_I3, np.array(e['Pos'])]; rng = np.random.default_rng(3)
        for i, e in enumerate(self.ents):
            k = e['id'].split(':')[1]
            if k == 'person': S[f'person/{i}'] = _figure(T, S, e); inst.append((f'person/{i}', at(e), 0, 1, e))
            elif k == 'goldfish': inst.append(('goldfish', np.c_[rot('y', 180 - e['Rotation'][0]) * .4, np.array(e['Pos'])], 12, 0, e))
            elif k == 'butterflies':
                for _ in range(e['n']): d = rng.normal(0, e['r'] / 2.5, 3); d[1] = abs(d[1]) * .6; inst.append(('butterfly', np.c_[rot('y', rng.uniform(0, 360)) * .45, np.array(e['Pos']) + d], 0, 2, e))
            elif k == 'ascent':
                up = np.array(e['Pos']) + (0, 9., 0)
                for x, y, z, yaw, s in ((0, .83, 0, 180, 1.25), (.5, 3.44, .7, 60, .8), (-1, -.79, .9, -60, .62)): inst.append(('sheets_ascending', np.c_[rot('y', 180 - yaw) * s, up + (x, y, z)], 0, 2, e))
                S['remedios'] = _figure(T, S, dict(scale=1., stance='standing', Rotation=[172, -24], skin='remedios_beauty_slim', slim=1)); inst.append(('remedios', np.c_[_I3, up], 0, 2, e))
            elif k not in ('shoal', 'gale'): S[f'beast/{i}'] = _beast(T, e); inst.append((f'beast/{i}', at(e), 0, 1, e))
        nb, nk, qf, qi = [], [], [], []; nn = nq = 0
        for k in dict.fromkeys(q[0] for q in inst):
            P, U, N, tex, tint, flag, glow = S[k]
            if not len(P): name[k] = -1, None; continue
            b, kid, o = _tree(P); kid = kid.copy(); inner = kid[:, 0] > 0; kid[inner, 0] += nn; kid[~inner, 0] -= nq; P, U = P[o], U[o]; u, v = P[:, 3] - P[:, 0], P[:, 1] - P[:, 0]; n = np.cross(u, v); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            f = np.concatenate([P[:, 0], u, v, n, U[:, 0], U[:, 3] - U[:, 0], U[:, 1] - U[:, 0], 1 / np.maximum((u * u).sum(1), 1e-12)[:, None], 1 / np.maximum((v * v).sum(1), 1e-12)[:, None]], 1)
            name[k] = nn, b[0]; nb.append(b); nk.append(kid); qf.append(f); qi.append(np.stack([tex[o], tint[o], flag[o], glow[o], [_holes(T, i, q) for i, q in zip(tex[o], U)]], 1)); nn += len(b); nq += len(P)
        inst = [q for q in inst if name[q[0]][0] >= 0]; n = len(inst); M = np.array([q[1] for q in inst]); M[:, :, 3] -= ORG; Ai = np.linalg.pinv(M[:, :, :3]); self.inst = inst; self.M = M
        inv = np.concatenate([Ai, -(Ai @ M[:, :, 3:])], 2).reshape(n, 12); B = np.array([name[q[0]][1] for q in inst]); c, h = (B[:, :3] + B[:, 3:]) / 2, (B[:, 3:] - B[:, :3]) / 2
        c = np.einsum('nij,nj->ni', M[:, :, :3], c) + M[:, :, 3]; h = np.einsum('nij,nj->ni', np.abs(M[:, :, :3]), h) + 1e-3; bb = np.concatenate([c - h, c + h], 1); self.box = bb
        lo = np.clip(bb[:, :3] // CELL, 0, None).astype(int); hi = np.minimum(bb[:, 3:] // CELL, np.array([W, H, D]) // CELL - 1).astype(int); g = [(x, y, z, i) for i in range(n) for y in range(lo[i, 1], hi[i, 1] + 1) for z in range(lo[i, 2], hi[i, 2] + 1) for x in range(lo[i, 0], hi[i, 0] + 1)]
        g = np.array(g); key = (g[:, 1] * (D // CELL) + g[:, 2]) * (W // CELL) + g[:, 0]; o = np.argsort(key, kind='stable'); key = key[o]; first = np.zeros((H // CELL * (D // CELL) * (W // CELL), 2), np.int32); u, s, m = np.unique(key, return_index=True, return_counts=True); first[u, 0] = s; first[u, 1] = m
        self.V = first.reshape(H // CELL, D // CELL, W // CELL, 2), g[o, 3].astype(np.int32), inv, np.array([(name[q[0]][0], q[2], q[3]) for q in inst], np.int64), bb, np.concatenate(nb), np.concatenate(nk), np.concatenate(qf), np.concatenate(qi).astype(np.int64), np.concatenate(T.data), np.array(T.off, np.int64), np.array(T.wh, np.int64), M.reshape(n, 12)
        self.quads = int(sum(len(S[q[0]][0]) for q in inst))

    # -- free air
    def near(self, P, r=3., plants=True):
        """Distance of points to the nearest surface, at most r. plants=False: small plants (grass, flowers, bamboo) do not count."""
        q = _near(self.a, R._tables, R._PLANTS, self.V, np.atleast_2d(np.asarray(P, float))[:, :3] - ORG, float(r)); return q.min(1) if plants else q[:, [0, 2]].min(1)

    def clear(self, p, r, plants=False): return bool(self.near([p], r + .5, plants)[0] >= r)

    def wet(self, P): i = np.floor(np.atleast_2d(P)[:, :3] - ORG).astype(int); return bl.HAS_WATER[self.a[i[:, 1], i[:, 2], i[:, 0]]]

    def lit(self, p): i = np.floor(np.asarray(p[:3]) - ORG).astype(int); v = int(self.light[i[1], i[2], i[0]]); return v >> 4, v & 15

    def seen(self, A, B):
        """For pairs of points: how far (0..1) the line is free."""
        A, B = np.broadcast_arrays(np.atleast_2d(np.asarray(A, float))[:, :3], np.atleast_2d(np.asarray(B, float))[:, :3]); return _free(self.a, R._tables, self.G, R._PLANTS, self.V, np.ascontiguousarray(A - ORG), np.ascontiguousarray(B - ORG))

    def sight(self, a, b, slack=.25):
        """Share of the points b seen from a; a line may end `slack` blocks before its goal, on the surface of the thing itself."""
        b = np.atleast_2d(np.asarray(b, float)); d = np.linalg.norm(b - np.asarray(a, float)[:3], axis=1); return float(np.mean(self.seen(a, b) >= 1 - slack / d - 1e-6))

    # -- looking things up
    def which(self, name):
        """Numbers (in inst) of the pieces of one thing or person: a model, a kind or a person's key, with 'name@x y z' the nearest one of them."""
        n, _, p = name.partition('@'); i = [i for i, q in enumerate(self.inst) if fnmatch.fnmatchcase(q[0], n) or not q[3] and fnmatch.fnmatchcase(q[4].get('k') or '-', n) or q[3] and fnmatch.fnmatchcase(q[4].get('who', q[4].get('id', '-')), n)]
        if p: c = (self.box[i][:, :3] + self.box[i][:, 3:]) / 2 + ORG; i = [i[int(np.argmin(np.linalg.norm(c - np.array([float(v) for v in p.split()]), axis=1)))]]; own = self.inst[i[0]][4]; i = [k for k, q in enumerate(self.inst) if q[4] is own]
        return i

    def find(self, model):
        """Where a model stands: centre, yaw its front looks to (its own +z), box in the world. model: name, may hold * and ?; also matches the kind of a thing."""
        out = []
        for i, (n, M, l, who, t) in enumerate(self.inst):
            if fnmatch.fnmatchcase(n, model) or not who and fnmatch.fnmatchcase(t.get('k', ''), model): b = self.box[i] + np.tile(ORG, 2); f = M[:, 2]; out.append(dict(pos=((b[:3] + b[3:]) / 2).round(2).tolist(), yaw=round(math.degrees(math.atan2(-f[0], f[2])), 1), box=b.round(2).tolist(), model=n, kind=t.get('k', '')))
        return out

    def people(self, name='*'):
        """People by the key of their look, or by name."""
        out = []
        for e in self.folk:
            if any(fnmatch.fnmatchcase(e.get(k, ''), name) for k in ('who', 'name', 'skin')):
                k = e['scale']; eye = {'sitting': 1.02, 'crouching': 1.27, 'lying': .3, 'swimming': .3}.get(e['stance'], 1.62) * k; eye += .0 if e['stance'] != 'sitting' else .6 * k
                out.append(dict(who=e['who'], name=e.get('name', ''), pos=e['Pos'], yaw=e['Rotation'][0], pitch=e['Rotation'][1], eye=[e['Pos'][0], e['Pos'][1] + eye, e['Pos'][2]], stance=e['stance'], says=e.get('says', ''), scale=k, hand=e.get('hand', ''), hat=e.get('hat', ''), home=e.get('home', '')))
        return out

    def around(self, p, r=4):
        """Names of what stands within r blocks of a point, nearest first."""
        c = (self.box[:, :3] + self.box[:, 3:]) / 2 + ORG; d = np.linalg.norm(c - np.asarray(p[:3], float), axis=1); return [(self.inst[i][0], round(float(d[i]), 1), c[i].round(1).tolist()) for i in np.argsort(d) if d[i] < r]

    def time(self, p):
        """The hour the map keeps at a place (ticks of the day)."""
        x, y, z = (float(v) for v in p[:3]); s = self.map['sun']
        for q in s['places']:
            b = q['box']
            if b[0] <= x <= b[3] and b[1] <= y <= b[4] and b[2] <= z <= b[5]: c = sorted(q['curve']); return float(np.interp(x if q['axis'] == 'x' else z, [k for k, _ in c], [v for _, v in c]))
        c = sorted(s['curve']); return float(np.interp(x, [k for k, _ in c], [v for _, v in c]))

    def zone(self, p): return next((z for z in self.map['zones'] if all(z['box'][i] <= p[i] <= z['box'][i + 3] for i in range(3))), None)

    # -- flying
    def air(self, lo, hi, step=.5, r=2.5, plants=False):
        """Distances to the nearest surface on a grid of points: (array [x, y, z], the coordinates along the axes)."""
        ax = [np.arange(a, b + 1e-6, step) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); return self.near(P, r, plants).reshape([len(q) for q in ax]), ax

    def free(self, p, radius, reach=4., step=.5):
        """The point itself, or the nearest one with room for a ball of this radius."""
        p = np.asarray(p, float)[:3]
        if self.near([p], radius + 1)[0] >= radius + .05: return p
        g, ax = self.air(p - reach, p + reach, step, radius + 1); q = np.stack(np.meshgrid(*ax, indexing='ij'), -1)[g >= radius + .1]; return q[np.argmin(np.linalg.norm(q - p, axis=1))]

    def way(self, a, b, radius, step=.5, pad=6, like=1.6):
        """A* from a to b: short, but rather in the middle of the free air than along a wall. like: distance to surfaces it would like to have."""
        a, b = np.asarray(a, float)[:3], np.asarray(b, float)[:3]; lo, hi = np.minimum(a, b) - pad, np.maximum(a, b) + pad; g, ax = self.air(lo, hi, step, max(like, radius) + .3); cost = np.where(g < radius, np.inf, 1 + 5 * np.clip((like - g) / like, 0, 1) ** 2)
        s, e = (np.round((q - lo) / step).astype(int) for q in (a, b)); path = _astar(cost, *s, *e)
        if path is None: raise ValueError(f'no way from {a} to {b}')
        return np.concatenate([[a], lo + path[1:-1] * step, [b]])

    def fly(self, points, radius=.4, frames=600, keys=(), aim=(), ahead=6., soft=1.5, like=1.6, step=.5, pitch=(-35, 35), turn=.25, tilt=1., plants=False, loose=(), pad=6):
        """A flight through the points: found by A*, pulled straight and rounded off, checked; one row x y z yaw pitch for every frame.
        keys: [(frame, point)], when the camera passes a place, for cutting to the beat (default: even speed); aim: [(from frame, to frame, point)], what it looks at
        there instead of ahead; ahead: how many blocks along the path it looks; soft: length in blocks over which corners are rounded; turn: seconds over which its
        turning is smoothed; tilt: share of the climb the pitch follows; loose: numbers of legs flown straight, without A* (open air); step, pad: grid of the search and how far round a leg it looks."""
        points = [self.free(p, radius) for p in points]; P = [points[0]]
        for i, (a, b) in enumerate(zip(points, points[1:])): P += [b] if i in loose else list(self.way(a, b, radius, step, pad, like)[1:])
        Q = _even(np.array(P), .25)
        for s in (soft * 4, soft * 2, soft, soft / 2, soft / 4, .4):                   # as round as the clearance allows, place by place
            q = _smooth(Q, s / .25); q[[0, -1]] = Q[[0, -1]]; ok = self.near(q, radius + .5, plants) >= radius + .05 * (s != .4); ok = gaussian_filter1d(ok.astype(float), s / .25 * .7, mode='nearest') ** 6; Q = Q + (q - Q) * ok[:, None]
        Q = _even(Q, .1); u = np.arange(frames); at = np.arange(len(Q)) * .1; s = u / (frames - 1) * at[-1]
        if keys:
            i0 = 0; k = []
            for f, p in keys: d = np.linalg.norm(Q[i0:] - np.asarray(p, float), axis=1); i0 += int(np.argmax(d <= d.min() + .05)); k.append((f, at[i0]))
            k = ([] if k[0][0] <= 0 else [(0, 0.)]) + k + ([] if k[-1][0] >= frames - 1 else [(frames - 1, at[-1])]); s = PchipInterpolator(*zip(*k))(u); self.keys = k
        s = gaussian_filter1d(s, 7, mode='nearest') if keys else s; pos = np.stack([np.interp(s, at, Q[:, i]) for i in range(3)], 1); end = (Q[-1] - Q[-8]) / .7
        far = np.stack([np.interp(s + ahead, at, Q[:, i]) + np.maximum(s + ahead - at[-1], 0) * end[i] for i in range(3)], 1); d = far - pos; d /= np.linalg.norm(d, axis=1, keepdims=True); w = np.zeros(frames); g = np.zeros((frames, 3))
        for a, b, p in aim: e = np.asarray(p, float) - pos; m = (u >= a) & (u < b); w[m] = 1; g[m] = (e / np.linalg.norm(e, axis=1, keepdims=True))[m]
        if len(aim): g[w == 0] = d[w == 0]; w = gaussian_filter1d(w, 14, mode='nearest')[:, None]; g = gaussian_filter1d(g, 10, axis=0, mode='nearest'); d = d * (1 - w) + g * w
        yaw = np.unwrap(np.arctan2(-d[:, 0], d[:, 2])); pt = np.arctan2(-d[:, 1], np.hypot(d[:, 0], d[:, 2])) * tilt; yaw, pt = (gaussian_filter1d(q, turn * FPS, mode='nearest') for q in (yaw, pt)); out = np.column_stack([pos, np.degrees(yaw), np.clip(np.degrees(pt), *pitch)])
        self.check(out, radius, plants); return out

    def check(self, path, radius=.35, plants=False):
        """Frames of a path that come closer than radius to anything: [(frame, distance)]; also says how close it gets at all."""
        d = self.near(path, radius + 1.5, plants); bad = [(int(i), round(float(d[i]), 2)) for i in np.nonzero(d < radius)[0]]; self.least = float(d.min()); self.worst = int(d.argmin()); return bad


def _smooth(Q, s): n = min(len(Q) - 1, int(4 * s) + 1); return gaussian_filter1d(np.pad(Q, ((n, n), (0, 0)), 'reflect', reflect_type='odd'), s, axis=0)[n:-n]


def _even(P, d):
    """The same line with points d blocks apart."""
    l = np.linalg.norm(np.diff(P, axis=0), axis=1); P = P[np.concatenate([[True], l > 1e-9])]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); q = np.linspace(0, s[-1], max(2, int(round(s[-1] / d)) + 1)); return np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1)


_STEPS = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)])


@njit(cache=True)
def _search(cost, s, e, steps, length):
    X, Y, Z = cost.shape; n = X * Y * Z; g = np.full(n, np.inf); back = np.full(n, -1, np.int64); i = (s[0] * Y + s[1]) * Z + s[2]; goal = (e[0] * Y + e[1]) * Z + e[2]; g[i] = 0; heap = [(0., i)]
    while heap:
        f, i = heapq.heappop(heap)
        if i == goal: break
        x, y, z = i // (Y * Z), i // Z % Y, i % Z; h = math.sqrt((x - e[0]) ** 2 + (y - e[1]) ** 2 + (z - e[2]) ** 2)
        if f > g[i] + h + 1e-6: continue
        for k in range(len(steps)):
            a, b, c = x + steps[k, 0], y + steps[k, 1], z + steps[k, 2]
            if a < 0 or b < 0 or c < 0 or a >= X or b >= Y or c >= Z or cost[a, b, c] == np.inf: continue
            j = (a * Y + b) * Z + c; d = g[i] + length[k] * (cost[a, b, c] + (cost[x, y, z] if cost[x, y, z] < np.inf else 1.)) / 2
            if d < g[j] - 1e-9: g[j] = d; back[j] = i; heapq.heappush(heap, (d + math.sqrt((a - e[0]) ** 2 + (b - e[1]) ** 2 + (c - e[2]) ** 2), j))
    return back


def _astar(cost, x, y, z, a, b, c):
    cost = cost.copy(); cost[x, y, z] = min(cost[x, y, z], 9); cost[a, b, c] = min(cost[a, b, c], 9); back = _search(cost, np.array([x, y, z]), np.array([a, b, c]), _STEPS, np.linalg.norm(_STEPS, axis=1)); _, Y, Z = cost.shape; i = (a * Y + b) * Z + c; s = (x * Y + y) * Z + z; out = [i]
    while i != s:
        i = back[i]
        if i < 0: return None
        out.append(i)
    q = np.array(out[::-1]); return np.stack([q // (Y * Z), q // Z % Y, q % Z], 1).astype(float)


if __name__ == '__main__':
    import time; s = time.time(); t = Town(); print(f'{time.time() - s:.0f}s', len(t.things), 'holders', len(t.inst), 'pieces', t.quads, 'quads', len(t.folk), 'people'); print(t.near([(60, 75, -30), (236.5, 72.6, -4.5)]))
