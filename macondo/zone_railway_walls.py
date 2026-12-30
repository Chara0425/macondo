"""Painted walls and ceilings for the rooms and coaches of the railway: every room gets its own drawing, one item display per wall, windows and doors cut out by themselves.

    dress(w, 'hall', (x0, y0, z0, x1, y1, z1), hall)        # box = the FREE cells of the room; the fourth argument draws one wall
    ceiling(w, 'hall', (x0, z0, x1, z1), y, tin)            # sheet under a ceiling whose lower face is at height y

A drawing function gets a Wall: a picture of PX texels per block, positions in metres, x from the left as one looks at the wall, y up from the floor.
Whatever it registers with strip() also stands out as a real moulding.  The models rw_wall_* are written into the pack at every build."""
import math
import zlib

import numpy as np

from . import blocks as bl
from . import es, models, nbt, rp
from . import props_b as pb
from .connect import _FULL

PX = 24
R = pb.RAMP
LEFT = {'n': (1, 0), 'e': (0, 1), 's': (-1, 0), 'w': (0, -1)}           # step along the wall, seen from inside, from left to right
YAW = {'n': 0, 'e': 90, 's': 180, 'w': 270}


def ramp(r): return R[r] if isinstance(r, str) else r


def mixr(a, b, t):
    """Ramp between two ramps."""
    q = ramp(a) * (1 - t) + ramp(b) * t; return q.astype(np.uint8)


class Wall:
    def __init__(self, name, side, W, H, hole):
        self.name, self.side, self.W, self.H, self.hole = name, side, W, H, hole; self.w, self.h = int(round(W * PX)), int(round(H * PX))
        self.k = zlib.crc32((name + side).encode()) % 97; self.r = np.random.default_rng(self.k + 5)
        iy, ix = np.mgrid[0:self.h, 0:self.w]; self.X, self.Y = (ix + .5) / PX, H - (iy + .5) / PX; self.ix, self.iy = ix, self.h - 1 - iy
        self.im = np.zeros((self.h, self.w, 4), np.uint8); self.im[..., 3] = 255; self.strips = []

    # -- materials: arrays of tones 0..6 over the whole wall
    def n(self, sx, sy, s=0): return pb.noise(self.X / sx, self.Y / sy, self.k + s * 7.3)

    def vboards(self, w=.25):
        q = np.floor(self.X / w); e = self.ix - np.floor(q * w * PX + .5)
        return 3.1 + .5 * np.sin(q * 2.4 + self.k) + self.n(.06, .9, 1) * .55 - 1.5 * (e <= 0) + .7 * (e == 1)

    def hboards(self, h=.25):
        q = np.floor(self.Y / h); e = self.iy - np.floor(q * h * PX + .5); joint = (np.abs((self.X + q * 1.37) % 2.6) < 1 / PX)
        return 3.1 + .55 * np.sin(q * 2.1 + self.k) + self.n(.9, .06, 1) * .9 - 1.6 * (e <= 0) + .7 * (e == 1) - 1.4 * joint

    def plaster(self, lift=4.): return lift + self.n(.7, .5, 1) * .7 + .4 * self.n(.16, .16, 2) - .8 * (self.n(.1, .1, 3) > .66)

    def panels(self, w=1., y0=.2, y1=.95, m=.1):
        """Raised panels between y0 and y1 on calm wood."""
        v = 3. + self.n(.5, .05, 1) * .8; u = (self.X % w); a = np.minimum(np.minimum(u, w - u) - m, np.minimum(self.Y - y0, y1 - self.Y)); px = 1 / PX
        v = np.where((a >= 0) & (a < px), np.where((self.Y > (y0 + y1) / 2) & (np.minimum(u, w - u) - m >= px) | (u < w / 2) & (np.minimum(self.Y - y0, y1 - self.Y) >= px), 1.2, 5.), v)
        return np.where(a >= 2 * px, 3.5 + self.n(.05, .6, 2) * .9 + .5 * (a > 5 * px), v)

    def bricks(self, h=.25, w=.5):
        q = np.floor(self.Y / h); e = self.iy - np.floor(q * h * PX + .5); u = (self.X + (q % 2) * w / 2) % w; b = np.floor((self.X + (q % 2) * w / 2) / w)
        return 4.1 + .5 * np.sin(b * 5.1 + q * 3.3 + self.k) + .4 * self.n(.12, .1, 1) - 1.1 * ((e <= 0) | (u < 1 / PX)) + .5 * (e == 1)

    # -- drawing
    def put(self, tones, r, mask=None, y0=-1, y1=99, x0=-1, x1=999):
        m = (self.Y >= y0) & (self.Y < y1) & (self.X >= x0) & (self.X < x1)
        if mask is not None: m = m & mask
        self.im[m, :3] = ramp(r)[np.clip(np.rint(np.asarray(tones, float) * np.ones(m.shape)), 0, 6).astype(int)][m, :3]; return self

    def shade(self, f, mask=None):
        """Multiply by f (array or number)."""
        m = np.ones(self.X.shape, bool) if mask is None else mask; q = self.im[..., :3] * np.asarray(f * np.ones(self.X.shape))[..., None]; self.im[m, :3] = np.clip(q, 0, 255)[m]; return self

    def art(self, s, x, y):
        """Picture with its lower left corner at (x, y) metres."""
        pb.paste(self.im, s, int(round(x * PX)), int(round((self.H - y) * PX)) - s.shape[0]); return self

    def rows(self, s, y, step, x0=0., alt=None):
        i = 0; x = x0
        while x < self.W: self.art(alt if alt is not None and i % 2 else s, x, y); x += step; i += 1
        return self

    def field(self, s, dx, dy, y0, y1, half=True):
        """Motif repeated over the field y0..y1 (cut at its edges), every other row shifted by half a step."""
        keep = self.im.copy(); j = 0; y = y0 - dy / 2
        while y < y1: self.rows(s, y, dx, (-dx / 2 if j % 2 and half else 0) - dx * .5); y += dy; j += 1
        m = (self.Y < y0) | (self.Y >= y1); self.im[m] = keep[m]; return self

    def write(self, x, y, text, color, font='game', size=1, at='l', **k):
        """Painted letters; y: the line they stand on, at: x is their left end, middle ('m') or right end ('r')."""
        pb.latin(self.im, x * PX, int(round((self.H - y) * PX)), text, color, font, size, at=at, **k); return self

    def means(self, zh): es.picture(f'rw_wall_{self.name}_{self.side}', zh); return self

    def line(self, y, t, r, tone=3): return self.put(tone, r, y0=y, y1=y + t)

    def strip(self, y0, y1, d, r, relief=(5, 4, 3, 1.4)):
        """Moulding from y0 to y1 standing d metres out: light from above."""
        n = max(1, int(round((y1 - y0) * PX))); j = np.clip(((self.Y - y0) * PX).astype(int), 0, n - 1); t = np.interp(1 - (j + .5) / n, np.linspace(0, 1, len(relief)), relief)
        self.put(t + self.n(.8, .05, 9) * .5, r, y0=y0, y1=y1); self.strips.append((y0, y1, d)); return self

    def grime(self, y=1.9, k=.12):
        """Hands, backs and heads leave a darker band; dust climbs from the floor."""
        b = np.exp(-((self.Y - y) / .28) ** 2) * (.5 + .5 * self.n(.5, .3, 11)); f = np.exp(-self.Y / .18); return self.shade(1 - k * np.clip(b, 0, 1) - .2 * f)


def _paint_sides(w, name, box, draw, sides):
    x0, y0, z0, x1, y1, z1 = box; out = []
    for side in sides:
        n = x1 - x0 + 1 if side in 'ns' else z1 - z0 + 1; H = y1 - y0 + 1; hole = np.zeros((H, n), bool); cells = []
        face = {'n': 3, 's': 2, 'w': 5, 'e': 4}[side]
        for u in range(n):
            x, z = {'n': (x0 + u, z0 - 1), 'e': (x1 + 1, z0 + u), 's': (x1 - u, z1 + 1), 'w': (x0 - 1, z1 - u)}[side]
            for k in range(H): hole[k, u] = not _FULL[w.get(x, y0 + k, z), face]
        q = Wall(name, side, n, H, hole); draw(q)
        for k in range(H):
            for u in range(n):
                if hole[k, u]: q.im[(H - 1 - k) * PX:(H - k) * PX, u * PX:(u + 1) * PX, 3] = 0
        out.append(q)
    return out


def dress(w, name, box, draw, sides='nesw', off=.016, vr=.75, top=0.):
    """Hang the drawn walls into a room (box of free cells, world coordinates). off = distance from the wall, top = metres left free under the ceiling."""
    qs = _paint_sides(w, name, box, draw, sides); x0, y0, z0, x1, y1, z1 = box
    pos, S = pb._pack([q.im.shape[:2] for q in qs]); tex = np.zeros((S, S, 4), np.uint8)
    for q, (x, y) in zip(qs, pos): tex[y:y + q.h, x:x + q.w] = q.im
    rp.texture(f'item/rw_wall_{name}', tex); k = 16 / S
    for q, (tx, ty) in zip(qs, pos):
        n, H = q.W, q.H; s = max(n, H) / 3; m = 16 / s; ox, oy = round(8 - n * m / 2, 4), round(8 - H * m / 2, 4); uv = lambda a, b, c, d: [round(v, 4) for v in ((tx + a * PX + .02) * k, (ty + (H - d) * PX + .02) * k, (tx + c * PX - .02) * k, (ty + (H - b) * PX - .02) * k)]
        el = [{'from': [ox, oy, 8], 'to': [round(ox + n * m, 4), round(oy + (H - top) * m, 4), 8], 'faces': {'south': {'uv': uv(0, 0, n, H - top), 'texture': '#t'}}}]
        for a, b, d in q.strips:
            ks = range(int(a + 1e-6), min(H - 1, int(b - 1e-6)) + 1); free = [not any(q.hole[j, u] for j in ks) for u in range(n)]; u = 0
            while u < n:
                if not free[u]: u += 1; continue
                v = u
                while v < n and free[v]: v += 1
                y = lambda t: round(oy + t * m, 4)
                el.append({'from': [round(ox + u * m, 4), y(a), 8], 'to': [round(ox + v * m, 4), y(b), round(8 + d * m, 4)], 'faces': {'south': {'uv': uv(u, a, v, b), 'texture': '#t'}, 'up': {'uv': uv(u, b - 1 / PX, v, b), 'texture': '#t'}, 'down': {'uv': uv(u, a, v, a + 1 / PX), 'texture': '#t'},
                           'west': {'uv': uv(u, a, u + d, b), 'texture': '#t'}, 'east': {'uv': uv(v - d, a, v, b), 'texture': '#t'}}}); u = v
        nm = f'rw_wall_{name}_{q.side}'; rp.model(nm, el, {'t': f'item/rw_wall_{name}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
        cx, cz = {'n': ((x0 + x1 + 1) / 2, z0 + off), 's': ((x0 + x1 + 1) / 2, z1 + 1 - off), 'w': (x0 + off, (z0 + z1 + 1) / 2), 'e': (x1 + 1 - off, (z0 + z1 + 1) / 2)}[q.side]
        _hang(w, nm, (cx, y0 + H / 2, cz), s, YAW[q.side], _lit(w, box, q.side), vr)
    return qs


def _lit(w, box, side):
    """An air cell in front of a wall, as near its middle as possible: from there the display takes its light."""
    x0, y0, z0, x1, y1, z1 = box; best = None
    for y in range(y0 + 1, y1 + 1):
        for a in range(x0, x1 + 1) if side in 'ns' else range(z0, z1 + 1):
            for d in (0, 1):
                x, z = (a, z0 + d if side == 'n' else z1 - d) if side in 'ns' else (x0 + d if side == 'w' else x1 - d, a)
                if not bl.IS_AIR[w.get(x, y, z)]: continue
                mid = (x0 + x1) / 2 if side in 'ns' else (z0 + z1) / 2; q = abs(a - mid) + abs(y - y0 - 2) * .7 + d * .5
                if best is None or q < best[0]: best = (q, x + .5, y + .5, z + .5)
    return best[1:]


def _hang(w, name, at, s, yaw, pos, vr, bright=None, pitch=0):
    w.prop(*pos, name, s, yaw, pitch, '{view_range:%.2ff%s}' % (vr, ',brightness:{sky:%d,block:%d}' % bright if bright else ''))
    M = models._rot('y', -yaw); t = M.T @ (np.array(at) - np.array(pos)); w.w.ents[-1]['transformation']['translation'] = [nbt.Float(round(float(v), 4)) for v in t]


def ceiling(w, name, box, y, draw, off=.012, vr=.75, bright=(0, 13)):
    """Painted sheet under a ceiling; box = x0, z0, x1, z1 (free cells), y = height of the lower face of the ceiling."""
    x0, z0, x1, z1 = box; W, D = x1 - x0 + 1, z1 - z0 + 1; q = Wall(name, 'c', W, D, np.zeros((D, W), bool)); draw(q)
    pos, S = pb._pack([q.im.shape[:2]]); tex = np.zeros((S, S, 4), np.uint8); tex[:q.h, :q.w] = q.im; rp.texture(f'item/rw_ceil_{name}', tex)
    s = max(W, D) / 3; m = 16 / s; a, b = round(W * m / 2, 4), round(D * m / 2, 4)
    rp.model(f'rw_ceil_{name}', [{'from': [8 - a, 8, 8 - b], 'to': [8 + a, 8, 8 + b], 'faces': {'down': {'uv': [0, 0, q.w * 16 / S, q.h * 16 / S], 'texture': '#t'}}}], {'t': f'item/rw_ceil_{name}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
    cx, cz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2; _hang(w, f'rw_ceil_{name}', (cx, y - off, cz), s, 0, (cx, y - off - .1, cz), vr, bright)


# ------------------------------------------------------------------ little pictures
def spr(rows, **pal): return pb.sprite(rows, pal)


LOCO = spr([".........ss......", "........s........", "oo..kk..k........", "oooo.k..k..k.....", "oo.okkkkkkkkkk...", "oooookkkkkkkkkk..", "oooookkkkkkkkkkk.", ".rrrrrrrrrrrrrrrr", ".wkw..wkw.wkw..r.", "..w....w...w....."], o='c9962c', k='6b2a24', r='a83a2c', w='4a2420', s='b8a888')
WAGON = spr(["...............", "kkkkkkkkkkkkkkk", "yyyyyyyyyyyyyyy", "yddyddyddyddydy", "yddyddyddyddydy", "yyyyyyyyyyyyyyy", "rrrrrrrrrrrrrrr", ".wkw.......wkw.", "..w.........w.."], k='6b2a24', y='d9a83c', d='7f9a9c', r='a83a2c', w='4a2420')
FLOWER = spr(["..y..", ".yoy.", "yoroy", ".yoy.", "..g..", ".gg..", "..gg."], y='e0a83c', o='d9742c', r='7a2f24', g='5f7f4a')
FROG = spr(["..gg.....gg..", ".gwkg...gkwg.", ".ggggggggggg.", "ggggggggggggg", "gklllllllllkg", "ggllllllllgg.", ".gggllllggg..", "gg.gg...gg.gg", "g..g.....g..g"], g='4f8a4a', w='f4f0e0', k='23301f', l='b8cf7a')
BOAT = spr([".........m........", ".....sssmsss......", "....ssssmssss.....", "...sssssmsssss....", "..ssssssmssssss...", "........m.........", "kkkkkkkkkkkkkkkkk.", ".krrrrrrrrrrrrrk..", "..kkkkkkkkkkkkk...", "~.~~.~~~.~~.~~~.~~"], m='6b4a2c', s='f2ead6', k='4a3424', r='b8443a', **{'~': '4f8fa8'})
DAMASK = spr(["......1......", ".....121.....", "....12221....", ".1...121...1.", "121.11211.121", ".1212222212.1", "..122333221..", ".12233333221.", "..122333221..", "...1222221...", ".11..121..11.", "1221.121.1221", ".11.12221.11.", "......1......", ".....121.....", "......1......"], **{'1': '1f4a34', '2': '2f6646', '3': '6d9a5c'})
FLEUR = spr(["...2...", "..212..", "..212..", "2.212.2", "21212.2", ".22122.", "..222..", "...1...", "..2.2.."], **{'1': 'e8cf8a', '2': 'c79a4c'})
ROSE = spr([".rr..", "rRPr.", "rPRrg", ".rrgg", "..g.."], r='b8445a', R='e0808c', P='f3b6b4', g='5f8a4c')
SPRIG = spr(["..w..", ".wyw.", "..w..", ".gg..", "..g.g", "..gg."], w='f6f3ea', y='e8c25c', g='7f9fb0')
def _leaf(w=14, h=34):
    """Banana leaf: long blade, pale rib, the wind's slits."""
    i = pb.canvas(w, h); c = (w - 1) / 2
    for y in range(h - 5):
        t = y / (h - 6); r = c * math.sin(math.pi * min(1, .12 + t * .95) ** .8) + .4; b = 1.6 * math.sin(t * 2.4)
        for x in range(w):
            d = x - c - b * .6
            if abs(d) <= r and not ((y + int(abs(d) * .7)) % 7 == 0 and abs(d) > r * .45): i[y, x] = pb.rgba('d9d08a' if abs(d) < .6 else ('6fa15c', '4f7f4a', '5f9152')[(y + int(abs(d))) % 3] if d < 0 else ('4f7f4a', '3f6a40', '49784a')[(y + int(abs(d))) % 3])
    i[h - 6:, int(c)] = pb.rgba('b8a45c'); return i


LEAFB = _leaf()
TILE = spr(["bbwwwwwwwwbb", "bwwwbbbbwwwb", "wwbbwyywbbww", "wwbwwyywwbww", "wbwwybbywwbw", "wbyybwwbyybw", "wbyybwwbyybw", "wbwwybbywwbw", "wwbwwyywwbww", "wwbbwyywbbww", "bwwwbbbbwwwb", "bbwwwwwwwwbb"], b='3a6f9c', w='ece8dc', y='d9a83c')
GATE = spr([".#.#.#.#.", ".#.#.#.##", ".#.#.###.", ".#.###.#.", ".###.#.#.", "##.#.#.#.", ".#.#.#.#."], **{'#': 'e9e4d4'})          # five strokes, the fifth across the others
MORSE = {'S': '...', 'I': '..', 'N': '-.', 'O': '---', 'V': '...-', 'E': '.', 'D': '-..', 'A': '.-', ' ': ' '}


def gate(c): q = GATE.copy(); q[q[..., 3] > 0, :3] = pb.rgba(c)[:3]; return q


def newspaper(q, x, y, w, h, seed):
    """Sheet of an old paper: headline, columns, sometimes a picture."""
    r = np.random.default_rng(seed); W, H = int(w * PX), int(h * PX); c = pb.canvas(W, H, ('cdbd98', 'd6c7a2', 'c4b189')[seed % 3], 255); n = pb.noise(np.mgrid[0:H, 0:W][1] / 9, np.mgrid[0:H, 0:W][0] / 9, seed); c[..., :3] = np.clip(c[..., :3] * (1 + .06 * n[..., None]), 0, 255)
    ink = pb.rgba('7a6b52'); dark = pb.rgba('4a3f33'); c[2, 2:W - 2] = dark; k = 4 + seed % 3; c[4:4 + k, 3:int(W * (.55 + .4 * r.random()))] = dark; c[4:4 + k, ::5] = pb.rgba('cdbd98')
    for x0 in range(3, W - 5, 9):
        for yy in range(7 + k, H - 2, 2): c[yy, x0:x0 + (7 if r.random() < .8 else 4)] = ink
    if seed % 2: a = 3 + 9 * int(r.integers(0, max(1, (W - 20) // 9))); c[10 + k:22 + k, a:a + 16] = pb.rgba('9a8a6c'); c[14 + k:22 + k, a + 5:a + 11] = dark
    edge = r.random((H, W)) < .5; m = np.minimum.reduce([np.arange(W)[None] + 0 * edge, W - 1 - np.arange(W)[None] + 0 * edge, np.arange(H)[:, None] + 0 * edge, H - 1 - np.arange(H)[:, None] + 0 * edge]); c[(m < 1) & edge, 3] = 0
    return q.art(c, x, y)


# ------------------------------------------------------------------ station rooms
def hall(q):
    """Waiting hall: ox-blood matchboard, cream limewash, a stencilled train running round the room for ever."""
    q.put(q.plaster(4.2), mixr('straw', 'plaster', .55)); q.put(q.vboards(), 'crimson', y1=1.3); q.grime(2.0, .16)
    q.line(3.32, .05, 'crimson', 2); q.line(3.98, .05, 'crimson', 2); x = .1
    for i in range(12):
        if q.X.max() > x: q.art(LOCO if i % 4 == 0 else WAGON, x, 3.42)
        x += (18 if i % 4 == 0 else 16) / PX + (.25 if i % 4 == 3 else 0)
        if i % 4 == 3: q.art(FLOWER, x, 3.45); x += .4
    if q.side == 'e': q.put(q.plaster(5.), mixr('straw', 'plaster', .5), x0=2.2, x1=3.0, y0=2.05, y1=3.15)          # where the portrait of a minister was
    q.strip(0, .2, .05, 'mahogany'); q.strip(1.26, 1.4, .07, 'mahogany'); q.strip(4.2, 4.42, .09, 'mahogany', (5, 3, 4, 1.5))


def ticket(q):
    """Clerk's side: institutional green to the shoulder, black line, cream above, sums in pencil, sold tickets on pins."""
    q.put(q.plaster(4.), 'ivory'); q.put(3.3 + q.n(.8, .3, 1) * .45 + 1.2 * np.exp(-((q.Y - 1.1) / .1) ** 2), 'sage', y1=1.5); q.line(1.5, .06, 'black', 1); q.grime(1.3, .1)
    for i in range(int(q.W * 1.7)):
        x, y = q.r.uniform(.1, q.W - .3), q.r.uniform(2.5, 3.7); c = ('d9b04c', 'c2584a', '7fa8b8', 'e8dfc4', '8fae7a')[i % 5]; t = pb.canvas(5, 8, c, 255); t[0, 2] = pb.rgba('7a1f1a'); t[3:6, 1:4] = (np.array(pb.rgba(c)) * [.7, .7, .7, 1]).astype(np.uint8); q.art(t, x, y)
    for i, t in enumerate(('3 1 9', '4 1 1', '7 3 0', '1 9 0', '3 4 0 8', '3 4 0 8', '0')): c = pb.canvas(40, 6); pb.digits(c, 0, 0, t.replace(' ', ''), '8f8570'); q.art(c, .5 + (i % 2) * 1.9, 2.3 - .27 * (i // 2)); pb.line(q.im, int((.5 + (i % 2) * 1.9) * PX), int((q.H - 2.27 + .27 * (i // 2)) * PX), int((1.2 + (i % 2) * 1.9) * PX), int((q.H - 2.27 + .27 * (i // 2)) * PX), 'a89c84') if i > 3 else None
    q.strip(0, .18, .04, 'green', (3, 2, 1.4)); q.strip(4.2, 4.36, .06, 'ivory')


def stairs(q):
    """Wallpaper in broad stripes, bought for a house that was never built."""
    s = (q.X / .33).astype(int) % 2 == 0; q.put(3.7 + q.n(.05, 1.2, 1) * .5, 'crimson'); q.put(4.4 + q.n(.05, 1.2, 2) * .5, 'linen', s); q.put(3.2, 'brass', np.abs(q.X / .33 - np.rint(q.X / .33)) < .07); q.field(ROSE, .66, .7, 0, q.H, False); q.grime(1.6, .1)
    q.put(4.6, 'paper', (q.Y > q.H - 1.5 + .5 * q.n(.4, .4, 4) + .9 * q.X) & (q.side in 'e')); q.strip(q.H - .5, q.H - .35, .06, 'mahogany')


def first(q):
    """First class: bottle-green damask, mahogany panels, gilt."""
    q.put(2. + q.n(.6, .9, 1) * .4, 'green'); q.field(DAMASK, .62, .42, 1.3, 4.1); q.put(q.panels(1., .24, 1.06, .1), 'mahogany', y1=1.2); q.line(1.42, .05, 'gold', 4); q.line(4.0, .05, 'gold', 4)
    q.strip(0, .2, .05, 'mahogany'); q.strip(1.18, 1.34, .08, 'mahogany', (6, 4, 3, 1)); q.strip(4.12, 4.5, .1, 'gold', (6, 3, 5, 4, 2, 1))
    for x in np.arange(.06, q.W, .25): q.put(1.6, 'gold', y0=4.2, y1=4.3, x0=x, x1=x + .09)


def telegraph(q):
    """Sky-blue boards; the frieze is Morse and says, over and over, that there is nothing to report."""
    q.put(q.vboards(.33), 'sky'); q.shade(.95); q.put(q.vboards(.33) - .2, 'linen', y1=1.1); x = .15; q.line(2.95, .04, 'blue', 2); q.line(3.4, .04, 'blue', 2); q.put(4.6 + q.n(.5, .1, 3) * .4, 'linen', y0=2.99, y1=3.4)
    while x < q.W:
        for ch in 'SIN NOVEDAD ':
            for d in MORSE[ch]:
                if d == ' ': x += .22; continue
                L = .07 if d == '.' else .2; q.put(2, 'blue', y0=3.15, y1=3.24, x0=x, x1=x + L); x += L + .07
            x += .1
    q.grime(1.5, .1); q.strip(0, .18, .04, 'blue', (3, 2, 1.4)); q.strip(1.06, 1.2, .06, 'blue', (5, 4, 2.4)); q.strip(4.2, 4.36, .06, 'linen')


def luggage(q):
    """Raw planks, stencils, arrows that disagree, and a tally of things nobody came for."""
    q.put(q.hboards(.33), mixr('oak', 'pine', .5)); q.shade(.88); r = q.r
    up = ["....#....", "...###...", "..#####..", ".#######.", "...###...", "...###...", "...###...", "...###..."]
    zh, stencils, arrows = {'n': ('修道院　此面向上　易碎', ((2.3, 2.6, 'CONVENTO'), (.4, 3.45, 'ESTE LADO'), (5.35, 2.7, 'FRÁGIL'), (.7, 2.98, 'ARRIBA')), ((3.0, 3.35, 0), (6.0, 3.3, 1))), 'e': ('勿问　沉　无人认领', ((3.75, 3.6, 'NO PREGUNTE'), (2.1, 2.3, 'PESADO'), (4.3, 3.12, 'SIN DUEÑO')), ((5.5, 2.35, 1),)),
                            's': ('小心轻放　易碎　退回', ((.3, 3.0, 'CON CUIDADO'), (2.6, 2.25, 'FRÁGIL'), (4.4, 3.15, 'DEVUELTO')), ((5.4, 2.4, 0),)), 'w': ('此面向上　退回', ((.3, 3.15, 'ARRIBA'), (4.4, 3.2, 'DEVUELTO')), ((3.0, 3.15, 1),))}[q.side]
    for i, (x, y, t) in enumerate(stencils): q.write(x, y, t, ('5a2420', '1f2c40', '3a2c20', '1f2c40')[i], 'ROCCB___.TTF', 13)
    for x, y, d in arrows: q.art(spr(up[::-1] if d else up, **{'#': '3a2c20'}), x, y)
    q.means(zh)
    for i in range(int(q.W * 2.1)): q.art(gate('d8cdb0'), .2 + i * .46, 1.45 - .02 * (i % 3))
    for i in range(int(q.W)): q.put(1.5, 'iron', y0=3.7, y1=3.8, x0=i + .47, x1=i + .53)
    q.grime(1.2, .12); q.strip(0, .24, .05, 'walnut'); q.strip(4.1, 4.4, .06, 'walnut')


def lamps(q):
    """Whitewashed brick, tar below, a tongue of soot over every lamp that ever hung here."""
    q.put(q.bricks(), 'plaster'); q.put(2. + q.n(.4, .3, 1) * .9, 'ash', q.Y < 1.02 + .06 * q.n(.3, 1, 5)); s = np.zeros(q.X.shape)
    for i in range(int(q.W * 1.6)):
        x, y = .4 + i * .62 + q.r.uniform(-.1, .1), q.r.uniform(1.4, 2.4); h = q.r.uniform(.7, 1.5); up = q.Y - y; s = np.maximum(s, np.exp(-((q.X - x + .05 * np.sin(up * 6)) / (.05 + .1 * np.clip(up, 0, 2))) ** 2) * np.clip(1 - up / h, 0, 1) * (up > 0))
    q.shade(1 - .62 * np.round(s * 5) / 5); q.shade(1 - .35 * np.clip((q.Y - 3.4) / 1., 0, 1)); q.strip(0, .16, .03, 'ash', (3, 2, 1)); q.strip(1.0, 1.08, .04, 'ash', (4, 3, 2))
    if q.side == 'n': q.means('红 停　绿 走　黑 没看见'); [(q.write(x, 4.12, a, c, 'ROCCB___.TTF', 13, 'm'), q.write(x, 3.7, b, c, at='m')) for x, a, b, c in ((1.2, 'ROJO', 'pare', '8f2f28'), (3.4, 'VERDE', 'siga', '2f5a38'), (5.7, 'NEGRO', 'no vi nada', '3a3430'))]


def living(q):
    """The station master's wife chose roses; the pale rectangle is where their son hung in uniform."""
    q.put(4.6 + q.n(.9, .7, 1) * .5, 'ivory'); u, v = (q.X / .62) % 1, (q.Y / .62) % 1; q.put(4, 'leaf', (np.abs(u - v) < .055) | (np.abs(u + v - 1) < .055)); q.field(ROSE, .62, .31, 1., 4.); q.put(q.panels(.75, .2, .78, .08) + 1.2, 'linen', y1=1.); q.grime(1.7, .1)
    if q.side == 'n': q.put(5.4, 'ivory', x0=1.2, x1=1.95, y0=1.55, y1=2.6); q.put(2., 'iron', x0=1.55, x1=1.6, y0=2.66, y1=2.72)
    q.strip(0, .16, .05, 'linen'); q.strip(.94, 1.06, .06, 'linen', (6, 5, 3, 2)); q.strip(3.3, 3.42, .06, 'linen')


def bedroom(q):
    """Blue paper with sprigs; damp has let one corner go, and under it are the old newspapers."""
    q.put(4.1 + q.n(.8, .8, 1) * .4 - .5 * ((q.X / .25) % 1 < .12), mixr('sky', 'grey', .25)); q.field(SPRIG, .5, .36, .3, 4.); q.grime(1.4, .08)
    if q.side in 'ne':
        keep = q.im.copy(); [newspaper(q, x, y, .95, .8, i + 3) for i, (x, y) in enumerate(((q.W - 1.1, 1.7), (q.W - 1.7, 2.45), (q.W - .8, 2.4), (q.W - 1.2, 3.1), (q.W - 2.0, 3.2)))]
        a = (q.W - q.X) + .55 * (q.H - .5 - q.Y) + .3 * q.n(.3, .3, 6); q.im[a > 1.5] = keep[a > 1.5]; q.shade(.72, (a > 1.42) & (a < 1.5)); q.put(5, 'paper', (a > 1.5) & (a < 1.56))
    q.strip(0, .18, .05, 'white', (5, 4, 3, 2)); q.strip(3.3, 3.42, .05, 'white', (5, 4, 3, 2))


def office(q):
    """Tally office: bottle green, and on the cream above it every stem of the year in fives. Nobody ever wiped it."""
    q.put(q.plaster(4.), 'linen'); q.put(2.6 + q.n(.8, .3, 1) * .45, 'green', y1=1.4); q.line(1.4, .06, 'gold', 3)
    for j in range(8):
        for i in range(int((q.W - .3) * 2.1)):
            if q.r.random() < .93 - .06 * j: q.art(gate(('5a5244', '6b4a3a', '4a4f55')[(i // 5 + j) % 3]), .16 + i * .46 + .06 * (i // 5), 1.62 + j * .31)
    q.grime(1.2, .08); q.strip(0, .18, .04, 'green', (3, 2, 1.2)); q.strip(4.2, 4.38, .06, 'walnut')


def halt(q):
    """Swamp halt: mint boards; whoever waited longest drew the staff."""
    q.put(q.vboards(.33), mixr('sage', 'sky', .35)); q.shade(1.04); q.put(q.vboards(.33), 'pine', y1=1.05); q.line(2.3, .04, 'olive', 3); q.line(2.86, .04, 'olive', 3); q.put(5, 'linen', y0=2.34, y1=2.86); q.rows(FROG, 2.38, .72, .1); q.grime(1.4, .1)
    if q.side == 'w': q.means('呱　呱呱').write(.3, 1.5, 'croac', '20502a').write(1.0, 2.02, 'croac, croac', '20502a')
    q.strip(0, .16, .04, 'walnut'); q.strip(1.02, 1.14, .05, 'walnut', (5, 4, 2)); q.strip(3.5, 3.64, .05, 'walnut')


def boats(q):
    """Lagoon office: Seville tiles to the hip, salmon wash, a regatta in stencil."""
    q.put(q.plaster(4.4), mixr('coral', 'plaster', .55)); q.put(4, 'enamel', y1=1.25)
    for y in np.arange(.2, 1.2, .5): q.rows(TILE, y, .5)
    m = (q.Y < 1.2) & (((q.ix % 12) == 0) | (((q.iy - 5) % 12) == 0)); q.shade(.86, m); q.line(2.86, .04, 'blue', 3); q.rows(BOAT, 2.92, 1.1, .2); q.line(3.4, .04, 'blue', 3); q.grime(1.7, .1)
    for i in range(3): q.put(q.plaster(3.), mixr('coral', 'plaster', .4), (np.abs(q.X - q.W * (.2 + .3 * i)) < .05 + .1 * q.n(.3, .4, i)) & (q.Y > 1.25) & (q.Y < 1.25 + .8 * q.r.random()))      # salt
    q.strip(0, .18, .04, 'blue', (4, 3, 1.4)); q.strip(1.2, 1.32, .06, 'blue', (5, 4, 2)); q.strip(3.66, 3.8, .05, 'linen')


def agent(q):
    """The boat agent's room: ochre wash, a painted dado with waves, soot over the hearth."""
    q.put(q.plaster(4.2), mixr('yellow', 'plaster', .62)); q.put(3.4 + q.n(.7, .3, 1) * .8, mixr('blue', 'grey', .3), q.Y < 1.05 + .07 * np.sin(q.X * 9)); q.put(5, 'linen', np.abs(q.Y - 1.1 - .07 * np.sin(q.X * 9)) < .035); q.grime(1.5, .12)
    if q.side in 'ns': q.shade(1 - .5 * np.exp(-((q.X - (1.4 if q.side == 'n' else q.W - 1.4)) / .7) ** 2) * np.clip((q.Y - 1.3) / 1.6, 0, 1))
    q.strip(0, .16, .04, 'walnut'); q.strip(3.6, 3.74, .05, 'walnut')


def hut(q):
    """Log walls pasted over with years of newspapers against the draught; none of them mentions a train."""
    q.im[..., 3] = 0; i = 0
    for y in (.95, 1.72, 2.45):
        x = -.2 + q.r.uniform(0, .3)
        while x < q.W:
            w = q.r.uniform(.7, 1.05)
            if q.r.random() < .86: newspaper(q, x, y + q.r.uniform(-.05, .05), w, .82, int(q.r.integers(1, 900)))
            x += w - .06; i += 1
    q.shade(.86 + .1 * q.n(.6, .6, 2)); q.shade(1 - .4 * np.clip((q.Y - 2.6) / 1.2, 0, 1))


def cabin(q):
    """Signal cabin: cream boards over the wainscot, and the bell code, corrected by hand."""
    q.put(q.vboards(.33), 'linen'); q.put(q.vboards(.33), 'green', y1=.98); q.grime(1.5, .12); q.strip(0, .14, .03, 'walnut'); q.strip(.94, 1.04, .05, 'walnut', (5, 4, 2)); q.strip(3.3, 3.42, .05, 'walnut')
    if q.side == 'w': q.put(5.2, 'paper', x0=.75, x1=2.95, y0=1.25, y1=3.15); q.put(2, 'iron', (np.abs(q.X - 1.85) < .03) & (np.abs(q.Y - 3.18) < .03)); q.means('一响 停　二响 走　三响 不明').write(1.98, 2.72, 'TOQUES', '34241f', at='m'); q.put(2, 'iron', x0=1.25, x1=2.7, y0=2.6, y1=2.64); [q.write(1.12, 2.2 - .4 * i, str(i + 1), c, 'ROCKB.TTF', 11).write(1.52, 2.2 - .4 * i, t, c) for i, (t, c) in enumerate((('PARE', '8f2f28'), ('SIGA', '2f5a3c'), ('ni idea', '4a3a8c')))]


def depot(q):
    """End wall of the banana shed: the company's own coat of arms, painted by a man paid in ham."""
    q.put(q.hboards(.33), mixr('oak', 'pine', .4)); q.shade(.9); u, v = q.X - q.W / 2, q.Y - 2.7; d = np.hypot(u / 1.5, v / 1.); wear = q.n(.12, .12, 5) < .62
    q.put(2.4, 'green', (d < 1) & wear); q.put(4, 'yellow', (np.abs(d - .93) < .045) & wear)
    for k in range(5):
        a = (q.X - q.W / 2 + .62 - .3 * k); c = np.hypot(a + .55, v + .1); q.put(3.6 + 1.2 * (c < .72) - 1.3 * (c > .8), 'yellow', (np.abs(c - .75) < .1) & (a > -.35) & (np.abs(v + .02) < .5) & (d < .88) & wear)
    q.put(2, 'walnut', (np.abs(u + .2) < .5) & (np.abs(v - .52) < .07) & wear); q.means('香蕉公司 七号').write(q.W / 2, 4.05, 'COMPAÑÍA BANANERA', 'f0e2b0', 'STENCIL.TTF', 18, 'm').write(q.W / 2, 1.05, 'BODEGA 7', 'f0e2b0', 'ROCCB___.TTF', 16, 'm'); q.grime(1.2, .1); q.strip(0, .24, .05, 'walnut')


def kitchen(q):
    """Kitchen of the washerwoman: rose wash put on by hand, a red skirting line, flowers dabbed with a potato."""
    q.put(q.plaster(4.3), mixr('pink', 'plaster', .45)); q.put(3. + q.n(.8, .2, 1) * .8, mixr('red', 'rust', .4), q.Y < .95 + .03 * q.n(.3, 1, 3)); q.rows(FLOWER, 1.04, .5, .1); q.grime(1.6, .1)
    if q.side == 's': q.shade(1 - .62 * np.exp(-((q.X - (q.W - 1.9)) / .8) ** 2) * np.clip((q.Y - 1.) / 1.8, 0, 1))
    q.strip(0, .14, .03, 'rust')


def laundry(q):
    """Bedroom and laundry: limewash gone blue from years of washing blue, water marks, pencilled lists."""
    q.put(q.plaster(4.4), mixr('sky', 'white', .5)); q.put(3.4 + q.n(.8, .2, 1) * .7, mixr('blue', 'plaster', .35), y1=.95); q.shade(1 - .14 * (np.clip(q.n(.5, .8, 5), 0, 1) > .45) * (q.Y > 2.2)); q.grime(1.5, .08)
    if q.side == 'w': q.means('衬衫三百　裤子三百　人 无'); [q.write(.35, 4.3 - .42 * i, a, '5f6a78').write(3.92, 4.3 - .42 * i, b, '5f6a78', at='r') for i, (a, b) in enumerate((('Camisas', '300'), ('Pantalones', '300'), ('Hombres', 'ninguno')))]
    q.strip(0, .14, .03, 'blue', (4, 3, 2)); q.strip(.92, 1.0, .03, 'blue', (5, 4, 3))


# ------------------------------------------------------------------ coaches (3.5 high; rows: 0 dado, 1-2 windows, 3 frieze)
def c_third(q):
    q.put(q.vboards(.2), mixr('straw', 'plaster', .3)); q.put(q.vboards(.2), 'green', y1=1.); q.grime(1.6, .14); q.strip(0, .14, .03, 'walnut'); q.strip(.96, 1.06, .05, 'walnut', (5, 4, 2)); q.strip(3.0, 3.1, .04, 'green', (5, 4, 2))
    if q.side in 'ew':
        for i in range(int(q.W / 3) + 1): q.write(.6 + i * 3, 3.42, str(1 + i * 2 + (q.side == 'e')), '2c4a38', 'ROCKB.TTF', 12)
    else: a, b, zh = ('CAPACIDAD', '40 personas', '限坐四十人') if q.side == 'n' else ('GALLINAS', 'las que quepan', '鸡不限'); q.means(zh).write(2.5, 3.66, a, '7a2f24', 'ROCCB___.TTF', 14, 'm').write(2.5, 3.24, b, '7a2f24', at='m')


def c_first(q):
    q.put(q.panels(1., 1.1, 2.94, .09), 'mahogany'); q.put(q.panels(1., .2, .9, .09), 'walnut', y1=1.); q.put(3., 'mahogany', y0=2.98);
    for i in range(int(q.W)): q.art(FLEUR, i + .36, 1.85); q.put(4, 'gold', (np.abs(np.abs(q.X - i - .5) - .24) < .5 / PX) & (np.abs(q.Y - 2.02) < .62) | (np.abs(np.abs(q.Y - 2.02) - .62) < .5 / PX) & (np.abs(q.X - i - .5) < .24))
    q.strip(0, .14, .03, 'mahogany'); q.strip(.94, 1.06, .05, 'gold', (6, 5, 3, 1)); q.strip(3.0, 3.12, .06, 'gold', (6, 5, 3, 1))


def c_dining(q):
    q.put(4.9 + q.n(.8, .8, 1) * .4, 'linen'); q.put(q.panels(1., .2, .86, .09), 'oak', y1=1.)
    for i in range(int(q.W)): q.art(LEAFB, i + .21, 1.32); q.put(4, 'gold', (np.abs(np.abs(q.X - i - .5) - .36) < .5 / PX) & (np.abs(q.Y - 2.02) < .84) | (np.abs(np.abs(q.Y - 2.02) - .84) < .5 / PX) & (np.abs(q.X - i - .5) < .36))
    q.line(3.2, .05, 'gold', 4); q.strip(0, .14, .03, 'walnut'); q.strip(.94, 1.06, .05, 'walnut', (5, 4, 2)); q.strip(3.0, 3.1, .05, 'gold', (6, 5, 3, 1))


def c_galley(q):
    """Galley: white tiles, green line, the breath of ten thousand soups."""
    q.put(4.7 + .4 * q.n(.4, .4, 1) - 1.1 * ((q.ix % 6 == 0) | (q.iy % 6 == 0)), 'enamel'); q.line(2.0, .25, 'green', 4); q.put(q.vboards(.25), 'walnut', y1=.9); q.shade(1 - .38 * np.clip((q.Y - 2.4) / 1.6, 0, 1)); q.shade(1 - .22 * (q.n(.5, .5, 4) > .45)); q.strip(0, .14, .03, 'walnut'); q.strip(.9, 1.0, .05, 'walnut', (5, 4, 2))


def c_mail(q):
    q.put(q.vboards(.25), 'olive'); q.shade(1.12); q.put(q.vboards(.25), 'walnut', y1=1.); q.grime(1.5, .12)
    if q.side in 'ns': a, b, zh = ('TODA CARTA', 'se lee', '来信必读') if q.side == 's' else ('SE LEEN CARTAS', 'y se contestan', '代读回信'); q.means(zh).write(q.W / 2, 2.72, a, 'd8cdb0', 'ROCCB___.TTF', 14, 'm').write(q.W / 2, 2.3, b, 'd8cdb0', at='m')
    q.strip(0, .14, .03, 'walnut'); q.strip(.96, 1.06, .05, 'walnut', (5, 4, 2)); q.strip(3.3, 3.44, .05, 'walnut')


VIO = pb._hex('1c0a30 311250 4b1f75 673197 8a4fb8 ae7bd3 d3aeec')


def c_brown(q):
    """Mr Brown's saloon: buttoned bishop's velvet between mahogany and gilt."""
    u, v = (q.X / .34), (q.Y / .4); a, b = (u + v) % 1, (u - v) % 1; e = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)); q.put(1.6 + 3.4 * np.sqrt(np.clip(e * 2, 0, 1)) + .5 * (b < .5) - .4 * (a < .3), VIO); q.put(5, 'gold', (np.abs(a - np.rint(a)) < .09) & (np.abs(b - np.rint(b)) < .09))
    q.put(q.panels(1., .2, .92, .09), 'mahogany', y1=1.05); q.strip(0, .16, .04, 'mahogany'); q.strip(1.02, 1.14, .06, 'gold', (6, 5, 3, 1)); q.strip(q.H - .5, q.H - .36, .06, 'gold', (6, 5, 3, 1)); q.put(3 + q.n(.6, .05, 3) * .7, 'mahogany', y0=q.H - .36)


def c_brownbed(q):
    q.put(4.6 + q.n(.05, .8, 1) * .4, 'ivory'); q.field(FLEUR, .5, .42, 1.1, q.H - .5); q.put(q.panels(1., .2, .92, .09), 'mahogany', y1=1.05); q.strip(0, .16, .04, 'mahogany'); q.strip(1.02, 1.12, .05, 'gold', (6, 5, 3, 1)); q.strip(q.H - .5, q.H - .38, .05, 'gold', (6, 5, 3, 1)); q.put(3, 'mahogany', y0=q.H - .38)


# ------------------------------------------------------------------ ceilings
def tin(q):
    """Pressed tin: coffers with a flower, painted cream, a little rust."""
    u, v = (q.X * 2) % 1, (q.Y * 2) % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); d = np.hypot(u - .5, v - .5); t = 4.2 + np.where(e < .09, 1.2 * ((u < .5) == (v < .5)) - .9, 0) + np.where(np.abs(d - .27) < .05, -1.2, 0) + np.where(d < .1, 1.4, 0)
    q.put(t + .4 * q.n(.7, .7, 1), 'enamel'); q.put(4, 'rust', q.n(.35, .35, 4) > .9)


def planked(q): q.put(q.hboards(.25) + .8, 'linen'); q.shade(.94)
def slats(q): q.put(q.hboards(.2), mixr('straw', 'plaster', .4))
def goldtin(q): tin(q); u, v = (q.X * 2) % 1, (q.Y * 2) % 1; q.put(4, 'gold', np.hypot(u - .5, v - .5) < .12); q.put(4, 'gold', np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) < .03)
def stained(q): q.put(q.hboards(.25), 'mahogany')


# ------------------------------------------------------------------ the count in the tunnel
def tally(q):
    """3408 strokes scratched into the brick at the height of a man's eyes, in fives: 681 gates and three strokes."""
    q.im[..., 3] = 0; n = q.count; cols = q.w // 11; five = np.concatenate([GATE[:1], GATE, GATE[-1:]]); bad = five.copy(); bad[:] = five[:1]; bad[:, 6:] = 0
    for i in range(n + q.last):
        x, y = 1 + (i % cols) * 11 + q.r.integers(0, 2), 2 + (i // cols) * 13 + q.r.integers(0, 3); g = q.r.uniform(.72, 1.); s = (bad if i == n else five).copy(); on = s[..., 3] > 0; s[on, :3] = (np.array([188, 180, 160]) * g).astype(np.uint8)
        d = s.copy(); d[on, :3] = (52, 48, 44); pb.paste(q.im, d, x, y + 1); pb.paste(q.im, s, x, y)


def decal(w, name, W, H, draw, at, side, vr=1., bright=None, px=24, **attr):
    """One drawing on a wall or, with side 'f', on the floor; at = its middle, px = texels per block."""
    global PX
    PX = px
    q = Wall(name, side, W, H, np.zeros((max(1, math.ceil(H)), max(1, math.ceil(W))), bool)); [setattr(q, k, v) for k, v in attr.items()]; draw(q); pos, S = pb._pack([q.im.shape[:2]]); tex = np.zeros((S, S, 4), np.uint8); tex[:q.h, :q.w] = q.im; rp.texture(f'item/rw_dec_{name}', tex)
    s = max(W, H) / 3; m = 16 / s; a, b = round(W * m / 2, 4), round(H * m / 2, 4); uv = [0, 0, q.w * 16 / S, q.h * 16 / S]
    el = {'from': [8 - a, 8, 8 - b], 'to': [8 + a, 8, 8 + b], 'faces': {'up': {'uv': uv, 'texture': '#t'}}} if side == 'f' else {'from': [8 - a, 8 - b, 8], 'to': [8 + a, 8 + b, 8], 'faces': {'south': {'uv': uv, 'texture': '#t'}}}
    rp.model(f'rw_dec_{name}', [el], {'t': f'item/rw_dec_{name}'}, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}})
    dx, dz = {'n': (0, .2), 's': (0, -.2), 'e': (-.2, 0), 'w': (.2, 0), 'f': (0, 0)}[side]; _hang(w, f'rw_dec_{name}', at, s, YAW.get(side, attr.get('yaw', 0)), (at[0] + dx, at[1] + (.2 if side == 'f' else 0), at[2] + dz), vr, bright)
    PX = 24
