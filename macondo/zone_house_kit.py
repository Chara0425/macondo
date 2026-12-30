"""Tools of the Buendia house: wallpapers and painted walls as one thin model per wall, flat painted sheets, and a baker that melts the many
block displays of a piece of furniture into one item model (one entity instead of thirty).  All models are named house_* and go into the pack."""
import contextlib
from .paths import font as font_of
import math

import numpy as np
from PIL import Image, ImageDraw

from . import blocks as bl
from . import es, models, nbt, rp, shapes
from .blocks import S

_B = models.bake()
_NAMES = {i: n for n, i in _B['tex_ids'].items()}
_AIRY = bl.ids_where(lambda n, p: n in ('air', 'cave_air', 'void_air', 'light', 'barrier'))
_FULL = _B['klass'] == 1


# ------------------------------------------------------------------ melting block displays into one model
def _uvs(uv0, uu, vv, wh, tl, tr, br_):
    """uv rectangle and rotation of a model face whose corners have the texture coordinates tl, tr, bl (pixels)."""
    k = 16 / np.array(wh, float); a, b, c = tl * k, tr * k, br_ * k
    if abs(a[0] - c[0]) < 1e-4: r = [a[0], a[1], b[0], c[1]], 0
    else: r = [a[0], b[1], c[0], a[1]], 90
    return [round(float(v), 3) for v in r[0]], r[1]


def _quad_element(q, c, k):
    """One free quad (centre c, world vectors already scaled) as a flat element."""
    o, U, V, n, uv0, uu, vv, t, emi = q; wh = _B['twh'][t]
    def at(p): d = p - o; return uv0 + (d @ U) / (U @ U) * uu + (d @ V) / (V @ V) * vv
    m = o + (U + V) / 2; f = {}
    if abs(n[1]) > .99:
        side = U if abs(U[0]) >= abs(U[2]) else V; other = V if side is U else U
        th = math.atan2(-side[2], side[0]); X = np.array([math.cos(th), 0, -math.sin(th)]); Z = np.array([math.sin(th), 0, math.cos(th)])
        w, d = abs(side @ X), abs(other @ Z); up = n[1] > 0; a, b = (-w / 2, 0, -d / 2), (w / 2, 0, d / 2)
        tl = m - X * w / 2 + (-Z if up else Z) * d / 2; tr = tl + X * w; bl_ = tl + (Z if up else -Z) * d; f = 'up' if up else 'down'
    elif abs(n[1]) < .01:
        th = math.atan2(n[0], n[2]); X = np.array([math.cos(th), 0, -math.sin(th)]); Y = np.array([0, 1., 0])
        side, other = (U, V) if abs(U @ X) > abs(V @ X) else (V, U); w, h = abs(side @ X), abs(other @ Y); a, b = (-w / 2, -h / 2, 0), (w / 2, h / 2, 0)
        tl = m - X * w / 2 + Y * h / 2; tr = tl + X * w; bl_ = tl - Y * h; f = 'south'
    else: return None
    uv, r = _uvs(uv0, uu, vv, wh, at(tl), at(tr), at(bl_)); p = (m - c) * k + 8; e = _element([p + np.array(a) * k, p + np.array(b) * k], {f: (t, uv, r)}, math.degrees(th), p, emi); return e


def _element(box, faces, ang, org, emi):
    e = {'from': [round(float(v), 4) for v in box[0]], 'to': [round(float(v), 4) for v in box[1]], 'faces': {}}
    for f, (t, uv, r) in faces.items():
        e['faces'][f] = {'uv': uv, 'texture': f'#t{t}'}
        if r: e['faces'][f]['rotation'] = r
    ang = (ang + 180) % 360 - 180
    if abs(ang) > .01: e['rotation'] = {'axis': 'y', 'angle': round(ang, 3), 'origin': [round(float(v), 4) for v in org]}
    if emi: e['light_emission'] = int(emi)
    return e


def _quads(sid):
    a = _B['st_alt0'][sid]; q0 = _B['astart'][a]; n = _B['acount'][a]
    return _B['qf'][q0:q0 + n].astype(float), _B['qi'][q0:q0 + n]


def _boxes(e):
    """(elements in metres around the display point, corner points) of one block display, or None if it cannot be melted."""
    p = [float(v) for v in e['Pos']]; yaw, pitch = [float(v) for v in e.get('Rotation', [0, 0])]
    if e['id'] != 'minecraft:block_display' or 'Tags' in e or abs(pitch) > .01: return None
    b = e['block_state']; sid = bl.state_of(b['Name'][10:], b.get('Properties')); qf, qi = _quads(sid)
    if not len(qf) or qi[:, 1].any() or any(not _NAMES[int(i)].startswith('block/') for i in qi[:, 0]): return None
    tr = e['transformation']; T = np.array([float(v) for v in tr['translation']]); sc = np.array([float(v) for v in tr['scale']])
    if (sc <= 0).any(): return None
    emi = max(int(e['brightness']['block']) if 'brightness' in e else 0, 0)
    return np.array(p), yaw, T, sc, qf, qi, emi


def melt(w, i0, name, size=4.2, vr=.75, lift=0.):
    """Replaces the block displays among w.ents[i0:] by item models house_<name>_0, 1, ... each at most `size` metres wide.  Everything else stays."""
    keep, todo = [], []
    for e in w.ents[i0:]:
        r = _boxes(e); (keep if r is None else todo).append(e if r is None else r)
    del w.ents[i0:]; w.ents.extend(keep)
    if not todo: return 0
    def ext(r):
        p, yaw, T, sc, *_ = r; R = models._rot('y', -yaw); c = np.array([T + sc * np.array([x, y, z]) for x in (0, 1) for y in (0, 1) for z in (0, 1)]) @ R.T + p; return c.min(0), c.max(0)
    E = [ext(r) for r in todo]; groups = [list(range(len(todo)))]; done = []
    while groups:
        g = groups.pop(); lo, hi = np.min([E[i][0] for i in g], 0), np.max([E[i][1] for i in g], 0); d = hi - lo; ax = 0 if d[0] >= d[2] else 2
        if d[ax] > size and len(g) > 1:
            mid = [(E[i][0][ax] + E[i][1][ax]) / 2 for i in g]; cut = (min(mid) + max(mid)) / 2; a = [i for i, m in zip(g, mid) if m <= cut]; b = [i for i, m in zip(g, mid) if m > cut]
            if a and b: groups += [b, a]; continue
        done.append((g, lo, hi))
    for n, (g, lo, hi) in enumerate(done):
        C = (lo + hi) / 2; C[1] += lift; best = None
        for x in range(math.floor(lo[0]) - 1, math.floor(hi[0]) + 2):                       # the model takes the light of the cell its point lies in: choose a free one
            for z in range(math.floor(lo[2]) - 1, math.floor(hi[2]) + 2):
                for y in range(math.floor(lo[1]), math.floor(hi[1]) + 2):
                    if _AIRY[w._get(x, y, z)]:
                        q = np.array([x + .5, y + .5, z + .5]); dd = float(((q - C) ** 2).sum()) + (3 if not (lo[0] <= q[0] <= hi[0] and lo[2] <= q[2] <= hi[2]) else 0)
                        if best is None or dd < best[0]: best = (dd, q)
        A = best[1] if best else C
        s = max(1., float(np.max(np.maximum(np.abs(lo - A), np.abs(hi - A)))) / 1.499); k = 16 / s; el, used = [], set()
        for i in g:
            p, yaw, T, sc, qf, qi, emi = todo[i]; R = models._rot('y', -yaw); qs = []
            for f, qq in zip(qf, qi):
                U, V = R @ (f[3:6] * sc), R @ (f[6:9] * sc); N = np.cross(U, V); L = np.linalg.norm(N)
                if L < 1e-10: continue
                nn = R @ (f[9:12] / sc); nn /= np.linalg.norm(nn); em = max(emi, int(qq[4]))
                qs.append((R @ (T + f[0:3] * sc) + p, U, V, nn, f[12:14], f[14:16], f[16:18], int(qq[0]), em))
            if len(qs) == 6 and abs(np.abs(qf[:, 9:12]).max(1) - 1).max() < 1e-6 and _cuboid(qf):
                P = np.array([f[0:3] + s_ * f[3:6] + t_ * f[6:9] for f in qf for s_ in (0, 1) for t_ in (0, 1)]); a, b = T + P.min(0) * sc, T + P.max(0) * sc
                faces = {}
                for f, qq in zip(qf, qi):
                    d = ('down', 'up', 'north', 'south', 'west', 'east')[int(np.argmax(models.NORMALS @ f[9:12]))]
                    if d == 'down' and abs((a[1] + p[1]) - round(a[1] + p[1])) < .03 and _FULL[w._get(math.floor(p[0]), math.floor(a[1] + p[1] - .5), math.floor(p[2]))]: continue
                    tl, u, v, _ = models._face(d, P.min(0), P.max(0)); tl, u, v = np.array(tl, float), np.array(u, float), np.array(v, float)
                    at = lambda x: f[12:14] + ((x - f[0:3]) @ f[3:6]) / (f[3:6] @ f[3:6]) * f[14:16] + ((x - f[0:3]) @ f[6:9]) / (f[6:9] @ f[6:9]) * f[16:18]
                    uv, r = _uvs(0, 0, 0, _B['twh'][int(qq[0])], at(tl), at(tl + u), at(tl + v)); faces[d] = (int(qq[0]), uv, r); used.add(int(qq[0]))
                o = (p - A) * k + 8; el.append(_element([o + a * k, o + b * k], faces, -yaw, o, max([emi] + [int(q[4]) for q in qi]))); continue
            for q in qs:
                e = _quad_element(q, A, k)
                if e: el.append(e); used.add(q[7])
        for e in el:                                                             # rounding at the rim of the allowed space
            for key in ('from', 'to'): e[key] = [min(32., max(-16., v)) for v in e[key]]
        nm = f'house_{name}_{n}'.lower()
        rp.model(nm, el, {f't{t}': 'minecraft:' + _NAMES[t] for t in used}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
        w.prop(*A, nm, s, extra='{view_range:%.2ff}' % vr)
    return len(done)


def _cuboid(qf):
    P = np.array([f[0:3] + s_ * f[3:6] + t_ * f[6:9] for f in qf for s_ in (0, 1) for t_ in (0, 1)]); lo, hi = P.min(0), P.max(0)
    return len({int(np.argmax(models.NORMALS @ f[9:12])) for f in qf}) == 6 and all(np.minimum(np.abs(p - lo), np.abs(p - hi)).max() < 1e-6 for p in P)


@contextlib.contextmanager
def melted(w, name, size=4.2, vr=.75, lift=0.):
    """with melted(w, 'parlour'): furniture calls ...   Their block displays become a few models."""
    i0 = len(w.ents); yield; melt(w, i0, name, size, vr, lift)


# ------------------------------------------------------------------ paint
TILT = 46.                                      # The game lights a face by its nearest axis: walls to the east and west would stand at half strength.  So upright pictures lean
_LEAN = {'axis': 'x', 'angle': -TILT, 'origin': [8, 8, 8]}                      # back 46 degrees in the model (nearest axis: up) and the display is pitched forward by as much.


def hx(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def _vn(x, y, s=0):
    fx, fy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); tx, ty = x - fx, y - fy; tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    def h(a, b):
        n = (a * 374761393 + b * 668265263 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
    return (h(fx, fy) * (1 - tx) + h(fx + 1, fy) * tx) * (1 - ty) + (h(fx, fy + 1) * (1 - tx) + h(fx + 1, fy + 1) * tx) * ty


def _hash(x, y, s=0): return _vn(np.floor(x), np.floor(y), s)


def lime(col, col2=None, rough=1.):
    """Limewash: clouds and broad brush marks between two near colours."""
    a = hx(col); b = hx(col2) if col2 else a * .86
    def f(u, v, W, H):
        q = .5 * _vn(u / 21, v / 17, 1) + .28 * _vn(u / 5, v / 11, 2) + .22 * _vn(u / 2.1, v / 7.3, 3); q = np.clip((q - .5) * 1.7 * rough + .5, 0, 1); q = np.round(q * 7) / 7
        return a * (1 - q[..., None] * .8) + b * q[..., None] * .8
    return f


def stripes(c1, c2, c3=None, period=12, wide=6):
    """Striped wallpaper."""
    a, b, d = hx(c1), hx(c2), hx(c3 or c2)
    def f(u, v, W, H):
        m = np.floor(u) % period; r = np.where((m < wide)[..., None], a, b); r = np.where(((m == wide) | (m == period - 1))[..., None], d, r); return r * (1 + .05 * (_vn(u / 9, v / 9, 5) - .5))[..., None]
    return f


def paper(rows, colours, back, dx=None, dy=None, drop=True):
    """Wallpaper from a little pixel picture: rows of characters, colours {'x': hex}; back: ground colour or function."""
    h, wd = len(rows), max(map(len, rows)); dx, dy = dx or wd, dy or h; g = lime(back, rough=.5) if isinstance(back, str) else back
    im = np.zeros((h, wd), int); keys = list(colours); pal = np.stack([hx(colours[k]) for k in keys])
    for j, r in enumerate(rows):
        for i, ch in enumerate(r): im[j, i] = keys.index(ch) + 1 if ch in keys else 0
    def f(u, v, W, H):
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); col = i // dx; jj = j + (col % 2) * (dy // 2) * drop
        a, b = i % dx, jj % dy; ok = (a < wd) & (b < h); k = np.where(ok, im[np.minimum(b, h - 1), np.minimum(a, wd - 1)], 0); base = g(u, v, W, H)
        return np.where((k > 0)[..., None], pal[np.maximum(k - 1, 0)] * (.96 + .08 * _vn(u / 7, v / 7, 9))[..., None], base)
    return f


def tilework(rows, colours, back='eef0ea', grout='c9cfd0', n=8):
    """Glazed tiles n x n pixels: rows = picture of one tile, mirrored to make a rosette of four."""
    p = paper(rows, colours, back, n, n, False); g = hx(grout)
    def f(u, v, W, H):
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = i % (2 * n), j % (2 * n); a, b = np.where(a >= n, 2 * n - 1 - a, a), np.where(b >= n, 2 * n - 1 - b, b)
        r = p(a.astype(float), b.astype(float), W, H) * (.95 + .1 * _hash(i // n, j // n, 4))[..., None]; return np.where(((i % n == 0) | (j % n == 0))[..., None], r * .82 + g * .1, r)
    return f


def boards(col, dark, w=5, upright=True):
    """Tongue-and-groove boards."""
    a, b = hx(col), hx(dark)
    def f(u, v, W, H):
        p, q = (u, v) if upright else (v, u); i = np.floor(p).astype(int); k = i // w; g = .3 * _vn(p * 1.1, q / 9, 11) + .35 * _hash(k, k * 0, 6)
        r = a * (1 - g[..., None]) + b * g[..., None]; return np.where((i % w == 0)[..., None], b * .8, np.where((i % w == 1)[..., None], np.minimum(r * 1.07, 255), r))
    return f


def panels(col, dark, light, pw=16):
    """Wainscot: raised panels pw pixels wide."""
    a, b, c = hx(col), hx(dark), hx(light)
    def f(u, v, W, H):
        n = max(1, round(W / pw)); st = W / n; i = u % st; top, bot = 3, H - 3; g = (.35 * _vn(u / 1.3, v / 8, 12))[..., None]; r = a * (1 - g) + b * g
        e = lambda m, col_: np.where(m[..., None], col_, r)
        ins = (i >= 3) & (i < st - 3) & (v >= top) & (v < bot)
        r = np.where((ins & ((i < 4) | (v < top + 1)))[..., None], b, r); r = np.where((ins & ((i >= st - 4) | (v >= bot - 1)))[..., None], c, r)
        r = np.where((ins & (i >= 6) & (i < 7) & (v >= top + 3) & (v < bot - 3))[..., None], c, r); r = np.where((ins & (v >= top + 3) & (v < top + 4) & (i >= 6) & (i < st - 6))[..., None], c, r)
        r = np.where((ins & (i >= st - 7) & (i < st - 6) & (v >= top + 3) & (v < bot - 3))[..., None], b, r); r = np.where((ins & (v >= bot - 4) & (v < bot - 3) & (i >= 6) & (i < st - 6))[..., None], b, r)
        return np.where((i < 1)[..., None], b * .9, r)
    return f


def damp(img, u, v, rng, n=2, col='8a7f5e', top=False, k=.35):
    """Damp clouds rising from the floor (or coming down from the ceiling)."""
    H, W = img.shape[:2]; c = hx(col)
    for _ in range(n):
        x, r = rng.uniform(0, W), rng.uniform(12, 34); y = 0 if top else H; d = np.hypot((u - x) / 1.0, (v - y) * 1.1) / r + .35 * (_vn(u / 5, v / 5, 20) - .5); a = np.clip(1 - d, 0, 1) * k; a = np.where(np.abs(d - 1) < .05, k * .5, a)
        img[...] = img * (1 - a[..., None]) + c * a[..., None]


def peel(img, u, v, amount, under, seed=0, only=None):
    """Flaking paint: patches where `under` (colour or painter) shows, with a lit lower and a shaded upper lip."""
    H, W = img.shape[:2]; n = .6 * _vn(u / 11, v / 9, 30 + seed) + .4 * _vn(u / 3.3, v / 3.1, 31 + seed)
    m = n > 1 - amount
    if only is not None: m &= only
    base = under(u, v, W, H) if callable(under) else np.broadcast_to(hx(under), img.shape)
    up = np.roll(m, 1, 0); dn = np.roll(m, -1, 0); img[...] = np.where(m[..., None], base, img); img[...] = np.where((m & ~up)[..., None], img * .72, img); img[...] = np.where((~m & up)[..., None], np.minimum(img * 1.1 + 6, 255), img)
    return m


class Look:
    """How the walls of a room are painted.  Every field is a painter f(u, v, W, H) -> rgb or a colour."""
    def __init__(self, wall, dado=None, dado_h=17, frieze=None, frieze_h=9, rail='4a2f1c', skirt='33241a', cornice='e9e2d2', casing='4a2f1c', age=0., ao=.2, after=None, skirt_h=4, bead=None, lit=1.):
        p = lambda c: lime(c, rough=.35) if isinstance(c, str) else c; self.lit = lit                  # lit: how bright the room is meant to be, 1 = full light
        self.wall, self.dado, self.dado_h, self.frieze, self.frieze_h = p(wall), p(dado) if dado else None, dado_h if dado else 0, p(frieze) if frieze else None, frieze_h if frieze else 0
        self.rail, self.skirt, self.cornice, self.casing, self.age, self.ao, self.after, self.skirt_h, self.bead = rail and p(rail), p(skirt), cornice and p(cornice), p(casing) if casing else None, age, ao, after, skirt_h, bead


_SIDES = {'n': (1, 0, 0, 1), 's': (-1, 0, 0, -1), 'w': (0, -1, 1, 0), 'e': (0, 1, -1, 0)}           # along, inwards


_queue = []


def skins(w, name, x0, z0, x1, z1, look, y=70, h=5, sides='nsew', lift=0, thick=1.):
    """Notes a room whose walls paint_all() will paint when all furniture stands (see _skins)."""
    _queue.append((name, x0, z0, x1, z1, look, y, h, sides, lift, thick))


def paint_all(w):
    for q in _queue: _skins(w, *q)
    for q in _floors: _floor(w, *q)
    for n, x0, z0, x1, z1, img, y, lift in _rugs: _lay(w, 'rug_' + n, x0, z0, x1, z1, img, y + lift, .004)
    _queue.clear(); _floors.clear(); _rugs.clear()


def _skins(w, name, x0, z0, x1, z1, look, y=70, h=5, sides='nsew', lift=0, thick=1.):
    """Paints the walls round the free cells x0..x1, z0..z1 from height y, h cells high.  Holes in the walls (doors, windows, arches) are found by themselves and get
    a wooden casing.  The picture of every wall is painted as a whole, so patterns, stains and corner shadows run through.  One entity per wall."""
    rng = np.random.default_rng(sum(map(ord, name)) * 31)
    for sd in sides:
        ax, az, ix, iz = _SIDES[sd]; L = (x1 - x0 if ax else z1 - z0) + 1
        o = {'n': (x0, z0 - 1), 's': (x1, z1 + 1), 'w': (x0 - 1, z1), 'e': (x1 + 1, z0)}[sd]        # wall cell at the left end, seen from inside
        solid = np.array([[_FULL[w._get(o[0] + ax * i, y + h - 1 - j, o[1] + az * i)] for i in range(L)] for j in range(h)])
        if not solid.any(): continue
        W, H = L * 16, h * 16; v, u = np.mgrid[0:H, 0:W] + .5; img = look.wall(u, v, W, H).copy(); K = look
        def band(a, b, fn): img[a:b] = fn(u[a:b], v[a:b] - a, W, b - a)
        if K.dado: band(H - K.dado_h, H, K.dado)
        if K.frieze: band(3 if K.cornice else 0, (3 if K.cornice else 0) + K.frieze_h, K.frieze)
        if K.bead and K.dado: img[H - K.dado_h - 4:H - K.dado_h - 3] = hx(K.bead)
        if K.bead and K.frieze: img[(3 if K.cornice else 0) + K.frieze_h + 1:(3 if K.cornice else 0) + K.frieze_h + 2] = hx(K.bead)
        if K.age: damp(img, u, v, rng, 1 + int(K.age * 3)); damp(img, u, v, rng, 1, top=True, k=.22)
        if K.after:
            r = K.after(img, u, v, sd, solid)
            if r is not None: img = r
        d = np.minimum(np.minimum(u, W - u) / 7, np.minimum(v / 9, (H - v) / 6)); img *= (1 - K.ao * np.clip(1 - d, 0, 1) ** 1.6)[..., None]
        bands = []                                                                                 # (first row, last row, thickness, painter)
        if K.cornice: bands.append((0, 3, 1.9 * thick, K.cornice))
        top = 3 if K.cornice else 0
        if K.frieze: bands.append((top, top + K.frieze_h, .5 * thick, None))
        low = H - K.dado_h if K.dado else H - K.skirt_h
        bands.append((top + K.frieze_h, low - (2 if K.rail and K.dado else 0), .3 * thick, None))
        if K.dado:
            if K.rail: bands.append((low - 2, low, 1.5 * thick, K.rail))
            bands.append((low, H - K.skirt_h, .7 * thick, None))
        bands.append((H - K.skirt_h, H, 1.1 * thick, K.skirt))
        for a, b, t, fn in bands:
            if fn: img[a:b] = fn(u[a:b], v[a:b] - a, W, b - a) * (1 + .13 * np.where(v[a:b] - a < 1, 1, np.where(v[a:b] > b - 1, -1.3, 0)))[..., None]
        pad = np.zeros((16, W, 3)); pv, pu = np.mgrid[0:16, 0:W] + .5; pad[:] = K.casing(pv * 1.0, pu, 16, W) if K.casing else 90; pad[:, ::1] *= (.9 + .2 * ((pu % 16) / 16))[..., None]
        full = np.clip(np.concatenate([img, pad]) * K.lit * {'n': .97, 's': .94, 'w': .86, 'e': .88}[sd], 0, 255); SW, SH = max(W, H + 16), H + 16; tex = np.zeros((SH, SW, 4), np.uint8); tex[..., 3] = 255; tex[:H + 16, :W, :3] = full
        rects = []
        for j in range(h):
            a0, b0 = j * 16, j * 16 + 16; i = 0
            while i < L:
                if not solid[j, i]: i += 1; continue
                e = i
                while e < L and solid[j, e]: e += 1
                for a, b, t, _ in bands:
                    if min(b, b0) > max(a, a0): rects.append([i * 16, e * 16, max(a, a0), min(b, b0), t])
                i = e
        merged = []
        for r in sorted(rects, key=lambda r: (r[0], r[1], r[4], r[2])):
            if merged and merged[-1][:2] == r[:2] and merged[-1][4] == r[4] and merged[-1][3] == r[2]: merged[-1][3] = r[3]
            else: merged.append(r)
        free = [(abs(i + .5 - L / 2) + abs(j + .5 - h / 2), i, j) for i in range(L) for j in range(h) if _AIRY[w._get(o[0] + ax * i + ix, y + j, o[1] + az * i + iz)]]
        _, i, j = min(free); mx, my, mz = i + .5, j + .5, .5; s = max(1., max(mx, L - mx, my, h - my, .5) / 1.499); k = 1 / s; el = []
        def box(a0, a1, b0, b1, t, uv=None):
            """rectangle a0..a1 (pixels from the left), b0..b1 (from the top), t thick, in model space: wall behind, looking +z."""
            p = [(a0 - mx * 16) * k + 8, (h * 16 - my * 16 - b1) * k + 8, (-mz * 16 + lift) * k + 8]; q = [(a1 - mx * 16) * k + 8, (h * 16 - my * 16 - b0) * k + 8, (-mz * 16 + lift + t) * k + 8]; f = (16 / SW, 16 / SH) * 2
            U = uv or [a0, b0, a1, b1]; fc = {'south': {'uv': [round(c * g, 4) for c, g in zip(U, f)], 'texture': '#t'}}
            if t > .45:
                fc['up'] = {'uv': [round(c * g, 4) for c, g in zip((U[0], U[1], U[2], U[1] + 1), f)], 'texture': '#t'}; fc['down'] = {'uv': [round(c * g, 4) for c, g in zip((U[0], U[3] - 1, U[2], U[3]), f)], 'texture': '#t'}
                fc['west'] = {'uv': [round(c * g, 4) for c, g in zip((U[0], U[1], U[0] + 1, U[3]), f)], 'texture': '#t'}; fc['east'] = {'uv': [round(c * g, 4) for c, g in zip((U[2] - 1, U[1], U[2], U[3]), f)], 'texture': '#t'}
            el.append({'from': [round(max(-16., c), 4) for c in p], 'to': [round(min(32., c), 4) for c in q], 'rotation': _LEAN, 'faces': fc})
        for a0, a1, b0, b1, t in merged: box(a0, a1, b0, b1, t)
        hole = lambda j, i: K.casing is not None and 0 <= i < L and 0 <= j < h and not solid[j, i]
        for i in range(L):                                                                          # casings: upright and level strips on the wall beside a hole
            for side in (-1, 1):
                j = 0
                while j < h:
                    if hole(j, i) and 0 <= i + side < L and solid[j, i + side]:
                        e = j
                        while e < h and hole(e, i) and solid[e, i + side]: e += 1
                        a = i * 16 - 3 if side < 0 else i * 16 + 16; up = 3 if j > 0 and solid[j - 1, i] else 0; dn = 3 if e < h and solid[e, i] else 0
                        n = min(W, (e - j) * 16 + up + dn); box(a, a + 3, j * 16 - up, e * 16 + dn, 1.6 * thick, [0, H + 2, 3, H + 14]); j = e
                    else: j += 1
        for j in range(h):
            for side in (-1, 1):
                i = 0
                while i < L:
                    if hole(j, i) and 0 <= j + side < h and solid[j + side, i]:
                        e = i
                        while e < L and hole(j, e) and solid[j + side, e]: e += 1
                        b = j * 16 - 3 if side < 0 else j * 16 + 16; box(i * 16, e * 16, b, b + 3, (1.5 if side < 0 else 2.6) * thick, [0, H + 5, min(W, (e - i) * 16), H + 8]); i = e
                    else: i += 1
        nm = f'house_wall_{name}_{sd}'; rp.texture(f'item/{nm}', tex); rp.model(nm, el, {'t': f'item/{nm}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
        X, Z = o[0] + .5 + ax * (mx - .5) + ix, o[1] + .5 + az * (mx - .5) + iz; yaw = {'n': 0, 's': 180, 'w': -90, 'e': 90}[sd]
        w.prop(X, y + my, Z, nm, s, yaw, TILT, extra='{view_range:1f}')


# ------------------------------------------------------------------ painted floors and rugs (32 pixels a metre)
def _lay(w, name, x0, z0, x1, z1, tex, y, thick, vr=1., cut=None):
    """Lays the picture tex [rows from north to south, columns from west to east, rgb(a)] over the free coordinates x0..x1, z0..z1 on height y."""
    H, W = tex.shape[:2]; p2 = lambda q: -(-q // 32) * 32; SH = p2(H); SW = max(p2(W), SH); im = np.zeros((SH, SW, 4), np.uint8); im[:H, :W, :tex.shape[2]] = np.clip(tex, 0, 255)
    if tex.shape[2] == 3: im[:H, :W, 3] = 255
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; free = [((x + .5 - cx) ** 2 + (z + .5 - cz) ** 2, x + .5, z + .5) for x in range(math.floor(x0), math.ceil(x1)) for z in range(math.floor(z0), math.ceil(z1)) if _AIRY[w._get(x, math.floor(y + .01), z)]]
    _, ax, az = min(free) if free else (0, cx, cz); s = max(1., max(ax - x0, x1 - ax, az - z0, z1 - az) / 1.499); k = 16 / s; el = []
    for a, b, c, d in cut or [(x0, z0, x1, z1)]:
        u0, v0, u1, v1 = ((a - x0) * W / (x1 - x0), (b - z0) * H / (z1 - z0), (c - x0) * W / (x1 - x0), (d - z0) * H / (z1 - z0))
        el.append({'from': [round((a - ax) * k + 8, 4), 8, round((b - az) * k + 8, 4)], 'to': [round((c - ax) * k + 8, 4), 8 + thick * k, round((d - az) * k + 8, 4)], 'faces': {'up': {'uv': [round(16 * u0 / SW, 4), round(16 * v0 / SH, 4), round(16 * u1 / SW, 4), round(16 * v1 / SH, 4)], 'texture': '#t'}}})
    nm = 'house_' + name; rp.texture(f'item/{nm}', im); rp.model(nm, el, {'t': f'item/{nm}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); w.prop(ax, y + .004, az, nm, s, extra='{view_range:%.2ff}' % vr)


_floors = []


def floor(w, name, x0, z0, x1, z1, field, border=None, bw=12, line=None, y=70, wear=None, base=None, worn=()):
    """Painted floor over the cells x0..x1, z0..z1: field painter f(u, v, W, H), border painter of width bw pixels, line = colour of the seam between them.
    base: block that is laid below it.  worn: [(x, z), ...] cells where feet have rubbed the pattern pale."""
    if base: w.fill(x0, y - 1, z0, x1, y - 1, z1, base)
    _floors.append((name, x0, z0, x1, z1, field, border, bw, line, y, wear, worn))


def _floor(w, name, x0, z0, x1, z1, field, border, bw, line, y, wear, worn):
    W, H = (x1 - x0 + 1) * 32, (z1 - z0 + 1) * 32; v, u = np.mgrid[0:H, 0:W] + .5; img = field(u, v, W, H).copy()
    if border:
        d = np.minimum(np.minimum(u, W - u), np.minimum(v, H - v)); side = np.where(np.minimum(v, H - v) <= np.minimum(u, W - u), u, v); b = border(side, d, W, bw); m = d < bw; img = np.where(m[..., None], b, img)
        if line: img = np.where(((d >= bw) & (d < bw + 2))[..., None], hx(line), img)
    g = _vn(u / 37, v / 31, 41) * .6 + _vn(u / 9, v / 8, 42) * .4; img *= (.93 + .12 * g)[..., None]
    for a, b in worn:
        d = np.hypot(u - (a + .5 - x0) * 32, v - (b + .5 - z0) * 32) / 26; k = np.clip(1 - d, 0, 1) * .16; img = img * (1 - k[..., None]) + np.array([222, 214, 200.]) * k[..., None]
    if wear: img = wear(img, u, v)
    d = np.minimum(np.minimum(u, W - u), np.minimum(v, H - v)) / 13; img *= (1 - .24 * np.clip(1 - d, 0, 1) ** 1.5)[..., None]; _lay(w, 'floor_' + name, x0, z0, x1 + 1, z1 + 1, img, y, .004)


def rosette(rows, colours, back, n=8, grout='b9b4aa', gk=.35):
    """Cement tiles n pixels wide; the picture of one tile is mirrored so that four make a rosette."""
    p = paper(rows, colours, back, n, n, False); g = hx(grout)
    def f(u, v, W, H):
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = i % (2 * n), j % (2 * n); a, b = np.where(a >= n, 2 * n - 1 - a, a), np.where(b >= n, 2 * n - 1 - b, b)
        r = p(a + .5, b + .5, W, H) * (.94 + .12 * _hash(i // n, j // n, 4))[..., None]; e = ((i % n == 0) | (j % n == 0))[..., None]; return np.where(e, r * (1 - gk) + g * gk * .75, r)
    return f


def strip(rows, colours, back):
    """Border ornament: rows run from the wall inwards, the picture repeats along it."""
    p = paper(rows, colours, back, None, None, False); return lambda along, d, W, bw: p(along, d, W, bw)


def planks(col, dark, w_=7, along='x', length=70):
    """Floor boards with nails and grain."""
    a, b = hx(col), hx(dark)
    def f(u, v, W, H):
        p, q = (v, u) if along == 'x' else (u, v); k = np.floor(p / w_); q2 = q + _hash(k, k * 0, 9) * length; m = np.floor(q2 / length); g = .42 * _vn(p * .9, q / 14 + k * 7, 13) + .5 * _hash(k, m, 14); r = a * (1 - g[..., None]) + b * g[..., None]
        seam = (np.floor(p) % w_ == 0) | (np.floor(q2) % length == 0); nail = (np.floor(q2) % length == 3) & ((np.floor(p) % w_ == 2) | (np.floor(p) % w_ == w_ - 2)); return np.where(nail[..., None], b * .5, np.where(seam[..., None], b * .62, r))
    return f


def bricks(col, dark, joint, bw=8, bh=4, herring=False):
    """Brick floor, in running bond or herringbone."""
    a, b, c = hx(col), hx(dark), hx(joint)
    def f(u, v, W, H):
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        if herring:                                              # 2:1 bricks laid zigzag: period 4 units of bh
            n = bh; x, y = i // n, j // n; k = (x - y) % 4; hor = k < 2; bx, by = np.where(hor, x - k, x), np.where(hor, y, y - (3 - k)); fx = np.where(hor, (i - bx * n), i % n); fy = np.where(hor, j % n, j - by * n); e = (fx == 0) | (fy == 0); idx, idy = bx, by
        else: idy = j // bh; o = (idy % 2) * (bw // 2); idx = (i + o) // bw; e = ((i + o) % bw == 0) | (j % bh == 0)
        g = .7 * _hash(idx, idy, 15) + .3 * _vn(u / 2, v / 2, 16); r = a * (1 - g[..., None]) + b * g[..., None]; return np.where(e[..., None], c, r)
    return f


def cement(col, col2=None):
    g = lime(col, col2 or None, .8)
    return lambda u, v, W, H: g(u / 2, v / 2, W, H)


# rugs: pictures drawn once, four times mirrored
def rug(w, name, x0, z0, x1, z1, kind, cols, y=70, fringe=True, lift=.006):
    """Woven rug between the free coordinates x0..x1, z0..z1.  kind: persian, kilim, crochet, straw, hide, runner.  cols: list of hex colours (field, border, line, light, accent)."""
    W, H = round((x1 - x0) * 32), round((z1 - z0) * 32); v, u = np.mgrid[0:H, 0:W] + .5; C = [hx(c) for c in cols]; a = np.full((H, W), 255.); mu, mv = np.minimum(u, W - u), np.minimum(v, H - v); d = np.minimum(mu, mv); cx, cy = np.abs(u - W / 2), np.abs(v - H / 2)
    wv = (.94 + .07 * ((np.floor(u) + np.floor(v)) % 2) + .06 * (_vn(u / 6, v / 2.2, 50) - .5))[..., None]; pick = lambda m, c: np.where(m[..., None], c, img); img = np.broadcast_to(C[0], (H, W, 3)).copy()
    if kind in ('persian', 'runner'):
        b1, b2, b3 = (2, 5, 13) if min(W, H) > 60 else (1, 3, 8)
        side = np.where(mv <= mu, u, v); q = np.floor(side) % 10; s = np.floor(d)
        img = pick(d < b3, C[1]); img = pick((d >= b1) & (d < b2 - 1), C[2]); img = pick((d >= b3 - 1) & (d < b3), C[2]); m = (b2 + b3) // 2
        img = pick((d < b3) & (np.abs(s - m) + np.abs(q - 4.5) < 3), C[4]); img = pick((d < b3) & (np.abs(s - m) + np.abs(q - 4.5) < 1.2), C[3]); img = pick((d >= b2) & (d < b3 - 1) & (np.abs(s - m) < 1) & (q == 9), C[3])
        iu, iv = cx / max(W / 2 - b3, 1), cy / max(H / 2 - b3, 1); L = W >= H; long, short = (iu, iv) if L else (iv, iu)
        r = (cx + cy) / (min(W, H) / 2 - b3); ring = lambda lo, hi, c: pick((r >= lo) & (r < hi) & (d >= b3), c)
        img = pick((iu + iv > 1.28) & (d >= b3), C[1]); img = pick((iu + iv > 1.28) & (iu + iv < 1.36) & (d >= b3), C[2])
        n = (np.floor(cx) % 9 == 4) & (np.floor(cy) % 9 == 4) | ((np.abs(np.floor(cx) % 9 - 4) + np.abs(np.floor(cy) % 9 - 4)) == 1) & ((np.floor(cx / 9) + np.floor(cy / 9)) % 2 == 0); img = pick(n & (d >= b3 + 2), C[2])
        for lo, hi, c in ((0, .92, C[1]), (.84, .92, C[2]), (0, .74, C[4]), (.66, .74, C[3]), (0, .5, C[0]), (.44, .5, C[2]), (0, .24, C[3]), (0, .12, C[1])): img = ring(lo, hi, c)
        t = np.abs(cx - cy) < 1.2; img = pick(t & (r < .84) & (d >= b3), C[3]); img = pick((np.minimum(cx, cy) < 1) & (r < .9) & (d >= b3), C[2])
    elif kind == 'kilim':
        p, q = (u, v) if W >= H else (v, u); L = W if W >= H else H; k = np.floor(np.minimum(p, L - p) / 6).astype(int) % 7; img = np.stack([C[i % len(C)] for i in (0, 2, 0, 1, 4, 1, 3)])[k]; z = np.abs((np.floor(q) % 12) - 5.5); pp = np.floor(np.minimum(p, L - p)) % 42; img = pick((np.abs(pp - 21 + 0) + z < 6.5), C[3]); img = pick((np.abs(pp - 21) + z < 3.5), C[1])
    elif kind == 'crochet':
        R = np.hypot(cx / (W / 2), cy / (H / 2)); a = np.where(R < 1, 255., 0); k = np.floor(R * 9); img = np.where((k % 2 == 0)[..., None], C[0], C[1]); th = np.arctan2(cy, cx); img = pick((np.floor(th * 14) % 2 == 0) & (k % 3 == 1), C[2]); img = pick(R < .13, C[3])
    elif kind == 'straw':
        i, j = np.floor(u / 4), np.floor(v / 4); g = (i + j) % 2; img = np.where((g == 0)[..., None], C[0], C[1]) * (.88 + .2 * np.where(g == 0, np.floor(v) % 4 / 3, np.floor(u) % 4 / 3))[..., None]; img = pick((d < 6) & (d >= 3), C[2])
    elif kind == 'hide':
        th = np.arctan2(v - H / 2, u - W / 2); R = np.hypot((u - W / 2) / (W / 2), (v - H / 2) / (H / 2)); lim = .74 + .2 * np.abs(np.cos(2 * th)) ** 3 + .05 * _vn(th * 5 + 9, th * 0, 51); a = np.where(R < lim, 255., 0); n = .7 * _vn(u / 17, v / 15, 52) + .3 * _vn(u / 5, v / 5, 53); img = np.where((n > .52)[..., None], C[1], C[0])
    img = np.concatenate([img * wv, a[..., None]], -1)
    if fringe and kind in ('persian', 'kilim', 'runner'):
        f = np.zeros((H, 4, 4)); f[..., :3] = hx('e9dfc6'); f[..., 3] = (np.arange(H) % 2 == 0)[:, None] * 255
        if W >= H: img = np.concatenate([f, img, f], 1); x0, x1 = x0 - 4 / 32, x1 + 4 / 32
        else: g = np.zeros((4, W, 4)); g[..., :3] = hx('e9dfc6'); g[..., 3] = (np.arange(W) % 2 == 0)[None] * 255; img = np.concatenate([g, img, g], 0); z0, z1 = z0 - 4 / 32, z1 + 4 / 32
    _rugs.append((name, x0, z0, x1, z1, img, y, lift))


_rugs = []


# ------------------------------------------------------------------ flat sheets: maps, plans, notes, pictures
_FONT = {}
SLAB, SLABB, ITALIC, TIMES, BODONI, HAND = 'ROCK.TTF', 'ROCKB.TTF', 'ROCKI.TTF', 'timesbd.ttf', 'BOD_B.TTF', 'segoesc.ttf'          # printed, painted, written


def word(text, face=None, size=12, gap=0):
    """(ink, rows above the line) of a word without smoothing. face None: the game's own letters, five pixels wide and seven high. gap: more air between the letters."""
    if face is None:
        G = [(shapes._glyph(c)[0][::2, ::2], shapes._glyph(c)[1] // 2 + gap, 7 + shapes._HIGH.get(c, 0) // 2) for c in text]; m = np.zeros((14, sum(a for _, a, _ in G) + 6), bool); x, up = 0, 11
        for g, a, h in G: h_ = min(g.shape[0], 14 - (up - h)); m[up - h:up - h + h_, x:x + g.shape[1]] |= g[:h_]; x += a
    else:
        f = _FONT.setdefault((face, size), font_of(face, size)); up = size + 6; im = Image.new('1', (int(f.getlength(text)) + len(text) * gap + 2 * size, up + size)); d = ImageDraw.Draw(im); d.fontmode = '1'; x = size // 2
        if gap:
            for c in text: d.text((x, up), c, font=f, fill=1, anchor='ls'); x += round(f.getlength(c)) + gap
        else: d.text((x, up), text, font=f, fill=1, anchor='ls')
        m = np.array(im)
    r, c = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; return m[r[0]:r[-1] + 1, c[0]:c[-1] + 1], up - int(r[0])


def rows(lines, gap=4):
    """Lines of lettering set one under the other: [(ink, y, colour)] and the height of it all. A line: (text, face, size[, colour[, gap of its letters]]), or a number: so much more air.
    gap: from the foot of one line to the capitals of the next; accents and tails live in it, and it grows where they would touch."""
    out, base, tail, more = [], None, 0, 0
    for l in lines:
        if isinstance(l, (int, float)): more += l; continue
        m, up = word(l[0], l[1], l[2], l[4] if len(l) > 4 else 0); cap = word('H', l[1], l[2])[1]; base = up if base is None else base + max(cap + gap, up + tail + 1) + more; tail, more = m.shape[0] - up, 0; out.append((m, base - up, l[3] if len(l) > 3 else None))
    return out, base + tail


def ink(im, m, x, y, col):
    """Lay the ink of a word on a picture, its upper left corner at (x, y)."""
    im.paste(Image.new('RGBA', m.shape[::-1], '#' + col), (int(x), int(y)), Image.fromarray(np.uint8(m) * 255))


def sheet(w, name, x, y, z, wid, hei, draw, yaw=0, flat=False, res=32, thick=.35, edge='d9c9a0', frame=None, vr=.5, pitch=0, double=False):
    """Flat thing wid x hei metres painted by draw(ImageDraw, W, H, img).  Upright: (x, y, z) = middle, back on the wall plane at z (looking south at yaw 0).
    flat=True: lies on height y with its top to the north (turn with yaw).  frame: colour of a wooden frame.  A name used twice is painted once."""
    W, H = max(1, round(wid * res)), max(1, round(hei * res)); SZ = 1 << max(4, math.ceil(math.log2(max(W, H))))
    k = 16.; s = max(1., max(wid, hei) / 2.99); k = 16 / s; lean = not flat and not pitch; name += '_u' * lean
    if name not in _done:
        if hasattr(draw, 'zh'): es.picture('house_' + name, es.meaning(draw.zh))
        _done.add(name); im = Image.new('RGBA', (SZ, SZ), (0, 0, 0, 0)); part = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(part); d.fontmode = '1'; draw(d, W, H, part); im.paste(part, (0, 0))
        if frame: ImageDraw.Draw(im).rectangle((SZ - 1, SZ - 1, SZ, SZ), fill='#' + frame)
        rp.texture(f'item/house_{name}', im); a, b = wid * k / 2, hei * k / 2; t = thick / s; f = 16 / SZ; uv = [0, 0, W * f, H * f]; e = [min(W, 1) * f * .2, .2 * f, f * .8, f * .8]
        fc = {'south': {'uv': uv, 'texture': '#t'}}
        if double: fc['north'] = {'uv': [uv[2], 0, 0, uv[3]], 'texture': '#t'}
        el = [{'from': [8 - a, 8 - b, 8], 'to': [8 + a, 8 + b, 8 + t], 'faces': fc}]
        if frame:
            c = [16 - f * .7, 16 - f * .7, 16 - f * .2, 16 - f * .2]; g = 1.2 / s
            for p, q in (((-a - g, b), (a + g, b + g)), ((-a - g, -b - g), (a + g, -b)), ((-a - g, -b), (-a, b)), ((a, -b), (a + g, b))):
                el.append({'from': [8 + p[0], 8 + p[1], 8], 'to': [8 + q[0], 8 + q[1], 8 + t + .8 / s], 'faces': {n: {'uv': c, 'texture': '#t'} for n in ('south', 'up', 'down', 'west', 'east')}})
        if lean: [e.update(rotation=_LEAN) for e in el]
        rp.model(f'house_{name}', el, {'t': f'item/house_{name}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
    ex = '{view_range:%.2ff}' % vr
    if flat: w.prop(x, y + .012, z, f'house_{name}', s, yaw, -90, ex)
    else: a = math.radians(yaw); w.prop(x - math.sin(a) * .008, y, z + math.cos(a) * .008, f'house_{name}', s, yaw, TILT if lean else pitch, ex)


_done = set()


def reset(): _done.clear(); _queue.clear(); _floors.clear(); _rugs.clear()
