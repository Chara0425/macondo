"""Pictures and own models of the plaza zone: painted walls, frescoes, stained glass, plaster saints, and small box figures welded into one entity each.
Everything is written into the resource pack the first time it is used in a process; sweep() then removes what earlier versions left behind."""
import glob
import hashlib
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from . import arch as A
from . import es
from . import furn as F
from . import models
from . import nbt
from . import props_b as pb
from . import rp
from .zone_house_kit import BODONI, SLAB, SLABB, TIMES, rows, word

TURN = {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}              # undoes the half turn the game gives item displays
_made = set()


def _write(name, els, tex):
    if name not in _made: rp.model(name, els, tex, TURN); _made.add(name)


def _tex(name, img, atlas='block/'):
    """A model may not mix the block atlas with the item atlas: pictures that share a model with block textures go to block/."""
    if name not in _made: rp.texture(atlas + name, img); _made.add(name)


def sweep():
    """Files of this zone that no call of this process has asked for."""
    for d, e in (('models/item', '.json'), ('items', '.json'), ('textures/block', '.png'), ('textures/item', '.png')):
        for p in glob.glob(os.path.join(rp.NS, *d.split('/'), '*plaza_*' + e)):
            if os.path.basename(p)[:-len(e)].replace('pb_plaza', 'plaza', 1) not in _made: os.remove(p)


# ------------------------------------------------------------------ box figures, one entity each
_NAMES = {'hay_block': ('hay_block_side', 'hay_block_top'), 'smooth_quartz': ('quartz_block_bottom',) * 2, 'smooth_sandstone': ('sandstone_top',) * 2, 'bone_block': ('bone_block_side', 'bone_block_top'),
          'magma_block': ('magma',) * 2, 'stripped_oak_wood': ('stripped_oak_log',) * 2, 'waxed_cut_copper': ('cut_copper',) * 2, 'waxed_copper_block': ('copper_block',) * 2, 'quartz_block': ('quartz_block_side',) * 2, 'cauldron_side': ('cauldron_side', 'cauldron_top')}


def _block_tex(m):
    m = m.split('[')[0]; a, b = _NAMES.get(m, (m, m))
    for q in (a, b):
        if not os.path.exists(os.path.join(models.A, 'textures', 'block', q + '.png')): raise FileNotFoundError(q)
    return 'minecraft:block/' + a, 'minecraft:block/' + b


def kit_model(parts):
    """Model of boxes (x0, y0, z0, x1, y1, z1, block) in pixels. Returns name, middle point, shrink factor."""
    P = [(*np.minimum(p[:3], p[3:6]).astype(float), *np.maximum(p[:3], p[3:6]).astype(float), p[6]) for p in parts]
    name = 'plaza_k' + hashlib.md5(repr([(*(round(float(v), 3) for v in p[:6]), p[6]) for p in P]).encode()).hexdigest()[:12]
    lo, hi = np.min([p[:3] for p in P], 0), np.max([p[3:6] for p in P], 0); mid = (lo + hi) / 2; f = min(1., 47.9 / (hi - lo).max())
    if name not in _made:
        tex, els = {}, []
        for i, p in enumerate(P):
            side, end = _block_tex(p[6]); k = {t: tex.setdefault(t, f't{len(tex)}') for t in (side, end)}
            z = ((i * .618) % 1 - .5) * .012; a, b = 8 + (np.array(p[:3]) - mid) * f - z, 8 + (np.array(p[3:6]) - mid) * f + z; s = np.array(p[3:6]) - p[:3]; uv = {}
            for q, (u, v) in {'up': (0, 2), 'down': (0, 2), 'north': (0, 1), 'south': (0, 1), 'west': (2, 1), 'east': (2, 1)}.items():
                w, h = min(16, max(1., s[u])), min(16, max(1., s[v])); o = int((i * 5 + u * 3) % max(1, 17 - math.ceil(w))), int((i * 7 + v * 2) % max(1, 17 - math.ceil(h))); uv[q] = [o[0], o[1], min(16, o[0] + w), min(16, o[1] + h)]
            els.append(rp.box(tuple(np.clip(a, -16, 32)), tuple(np.clip(b, -16, 32)), {q: '#' + k[end if q in ('up', 'down') else side] for q in uv}, uv=uv))
        _write(name, els, {v: k for k, v in tex.items()})
    return name, mid, f


def _shift(c, x, y, z, name, scale, yaw, off, extra, keep_y=False):
    """An own model whose centre lies at `off` (blocks, in the turned frame of the display) from the point (x, y, z). The entity itself is put into the first free cell above that point: it takes its light from there."""
    dy = 0.
    for dy in (.02, .3, .7, 1.05, 1.6, -.4, -1.):
        if F._FULL[c.w._get(*(math.floor(a) for a in c.ptc(x, y + dy, z)))] != 1: break
    c.prop(x, y + dy, z, name, scale, yaw, extra=extra); c.w.ents[-1]['transformation']['translation'] = [nbt.Float(off[0]), nbt.Float(off[1] - dy), nbt.Float(off[2])]


def kit(c, x, y, z, parts, yaw=0, s=1., extra='view_range:.6f'):
    name, m, f = kit_model(parts); k = s / 16; _shift(c, x, y, z, name, s / f, yaw, m * k, '{%s}' % extra)


def put(c, x, y, z, name, yaw=0, scale=None, extra='{}'):
    """Stands a model made with props_b's M on height y."""
    q = pb.BUILT[name]; s = scale or q.scale; c.prop(x, y + q.rise * s, z, name, s, yaw, extra=extra)


# ------------------------------------------------------------------ flat pictures
def rgb(s): return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)
def seed(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)


class Said(np.ndarray):
    """A picture with letters on it, and what they mean."""
    zh = ''


def said(zh, a): a = a.view(Said); a.zh = zh; return a


def ink(a, m, x, y, col, al=1.):
    """Lay the ink of a word on an array, its upper left corner at (x, y); what hangs over the edge is lost."""
    x, y = int(x), int(y); m = m[max(0, -y):max(0, a.shape[0] - y), max(0, -x):max(0, a.shape[1] - x)]; q = a[max(0, y):max(0, y) + m.shape[0], max(0, x):max(0, x) + m.shape[1], :3]; q[m] = q[m] * (1 - al) + rgb(col) * al


def small(t): return t, SLAB, 11 if any(c.isdigit() for c in t) else 10                              # a size smaller its 2 and its 8 are the same


def setting(a, lines, y, col, gap=4, x=None, x1=None):
    """Lines of lettering (see rows) from height y down, in the middle of the picture, or from the left edge x, or up to the right edge x1. Returns the height below them."""
    l, h = rows(lines, gap)
    for m, v, c in l: ink(a, m, (a.shape[1] - m.shape[1]) // 2 if x is None and x1 is None else x if x1 is None else x1 - m.shape[1], y + v, c or col)
    return y + h


def picture(c, x, y, z, side, name, img, w, h, t=.05, depth=0., frame=None, extra='', back=True):
    """Picture of w x h metres on a wall that looks `side`; (x, y, z) = air cell in front of its lower left corner (free numbers allowed along the wall and up).
    frame = (block, width, thickness). img RGBA with sides that are multiples of 16."""
    f = A.face(c, x, y, z, side) if isinstance(side, str) else side; k = 48 / max(w, h, 1.); X, Y = w * k / 2, h * k / 2; T = t * k
    if getattr(img, 'zh', ''): es.picture(name, img.zh)
    if name not in _made:
        _tex(name + '_t', img); els = [rp.box((8 - X, 8 - Y, 8 - T / 2), (8 + X, 8 + Y, 8 + T / 2), '#a', 'south north' if back else 'south', uv={'south': [0, 0, 16, 16], 'north': [16, 0, 0, 16]})]; tex = {'a': 'macondo:block/' + name + '_t'}
        if frame:
            m, b, q = frame; tex['f'] = _block_tex(m)[0]; b, q = b * k, q * k
            for a, e in (((8 - X, 8 + Y - b), (8 + X, 8 + Y)), ((8 - X, 8 - Y), (8 + X, 8 - Y + b)), ((8 - X, 8 - Y + b), (8 - X + b, 8 + Y - b)), ((8 + X - b, 8 - Y + b), (8 + X, 8 + Y - b))):
                w_, h_ = (e[0] - a[0]) / k * 16, (e[1] - a[1]) / k * 16; els.append(rp.box((*a, 8 - T / 2), (*e, 8 - T / 2 + q), '#f', uv={'south': [0, 0, min(16, w_), min(16, h_)]}))
        _write(name, els, tex)
    _shift(f, w / 2, h / 2, .5, name, 16 / k, 0, (0, 0, -.5 + depth + t / 2 + .003), '{%s}' % extra)


# ------------------------------------------------------------------ painted walls
class Wall:
    """Paint on a wall of n x h blocks, res pixels per block. Heights v count in blocks from the floor."""
    zh = ''                                                                    # what the writing on it means

    def __init__(s, n, h, key, res=16):
        s.n, s.h, s.r, s.X, s.Y = n, h, res, n * res, h * res; s.a = np.zeros((s.Y, s.X, 3)); s.g = np.random.default_rng(seed(key)); s.k = seed(key) % 97; s.m = []
        s.yy, s.xx = np.mgrid[0:s.Y, 0:s.X]; s.v = (s.Y - .5 - s.yy) / res; s.u = (s.xx + .5) / res

    def rows(s, v0, v1): return slice(max(0, s.Y - int(round(v1 * s.r))), s.Y - int(round(v0 * s.r)))
    def noise(s, su, sv=None, o=0): return pb.noise(s.u / su, s.v / (sv or su), s.k + o)

    def lime(s, v0, v1, col, amp=5, broad=1.7, fine=.35, speck=.05):
        """Brushed whitewash or colour wash: broad clouds, short strokes, single lighter and darker pixels, in five tones."""
        q = s.rows(v0, v1); n = s.noise(broad, broad * .7) * 1.2 + s.noise(fine * 2.6, fine, 7) * .8 + (s.g.random(s.a.shape[:2]) < speck) * 1. - (s.g.random(s.a.shape[:2]) < speck) * 1.
        s.a[q] = (rgb(col) + np.rint(np.clip(n, -2.4, 2.4))[..., None] * amp * np.array([1, .97, .9]))[q]; return s

    def bar(s, v0, v1, col, light=22, dark=26):
        """A painted line or moulding with its lit upper and dark lower edge."""
        q = s.rows(v0, v1); s.a[q] = rgb(col) + (s.noise(1.2, .1, 11)[q] * 5)[..., None]; s.a[q.start] += light; s.a[q.stop - 1] -= dark; return s

    def mould(s, v0, v1, t): s.m.append((v0, v1, t)); return s

    def rail(s, v, col='5a3a22', w=.125, t=.07): return s.bar(v, v + w, col).mould(v, v + w, t)
    def skirt(s, col='3a2418', w=.19, t=.05): return s.bar(0, w, col).mould(0, w, t)
    def crown(s, col, w=.19, t=.09): return s.bar(s.h - w, s.h, col).mould(s.h - w, s.h, t)

    def stamp(s, rows, pal, x, y, wear=None):
        """Sprite with its lower left corner at pixel (x, y from the floor)."""
        H = len(rows)
        for j, r in enumerate(rows):
            Y = s.Y - y - H + j
            if not 0 <= Y < s.Y: continue
            for i, ch in enumerate(r):
                if ch in pal and 0 <= x + i < s.X and (wear is None or wear[Y, x + i]): s.a[Y, x + i] = rgb(pal[ch]) if isinstance(pal[ch], str) else s.a[Y, x + i] + pal[ch]
        return s

    def pattern(s, rows, pal, v0, v1, du, dv, brick=True, wear=.55, x0=2, spare=()):
        """Sprite repeated over a field; wear: where the noise is above it the stencil has faded."""
        m = s.noise(.9, .7, 23) < wear
        for j, y in enumerate(range(int(v0 * s.r), int(v1 * s.r) - len(rows) + 1, dv)):
            for x in range(x0 + (du // 2 if brick and j % 2 else 0) - du, s.X, du): s.stamp(rows, pal, x, y, m)
        return s

    def band(s, rows, pal, v, wear=.8, x0=0):
        m = s.noise(.8, .5, 31) < wear; w = max(map(len, rows))
        for x in range(x0 - w, s.X, w): s.stamp(rows, pal, x, int(round(v * s.r)), m)
        return s

    def tiles(s, v0, v1, pic, pal):
        """Glazed tiles of 8 x 8 pixels."""
        for j, y in enumerate(range(int(v0 * s.r), int(v1 * s.r), 8)):
            for i, x in enumerate(range(0, s.X, 8)):
                p = pic[(i + j) % 2] if isinstance(pic[0], (list, tuple)) else pic; s.stamp(p, pal, x, y)
                d = s.g.uniform(-9, 9); q = (slice(s.Y - y - 8, s.Y - y), slice(x, x + 8)); s.a[q] += d; s.a[s.Y - y - 8, x:x + 8] += 9; s.a[s.Y - y - 1, x:x + 8] -= 14; s.a[s.Y - y - 8:s.Y - y, min(s.X - 1, x + 7)] -= 9
        return s

    def panels(s, v0, v1, col, w=1., t=0.):
        """Joinery: raised fields between rails."""
        q0, q1 = int(v0 * s.r), int(v1 * s.r); c = rgb(col); s.a[s.rows(v0, v1)] = c + (s.noise(.12, 1.4, 41)[s.rows(v0, v1)] * 6)[..., None]; k = max(1, round(s.n / w)); W = s.X / k
        for i in range(k):
            a, b = int(round(i * W)) + 2, int(round((i + 1) * W)) - 3; y0, y1 = s.Y - q1 + 2, s.Y - q0 - 3
            for d, (e1, e2) in enumerate(((-30, 20), (18, -22))): s.a[y0 + d, a + d:b - d + 1] += e1; s.a[y0 + d:y1 - d + 1, a + d] += e1; s.a[y1 - d, a + d:b - d + 1] += e2; s.a[y0 + d:y1 - d + 1, b - d] += e2
        return s

    def boards(s, v0, v1, col, w=5, amp=7):
        q = s.rows(v0, v1); s.a[q] = (rgb(col) + (s.noise(.11, 1.5, 51) * amp + ((s.xx // w) * 37 % 5 - 2) * 4)[..., None])[q]; m = s.xx % w == 0; s.a[q] -= 26 * m[q][..., None]; return s

    def marble(s, v0, v1, col, vein, w=1.):
        q = s.rows(v0, v1); n = np.abs(np.sin(s.u * 2.4 + s.v * 5 + s.noise(.7, .5, 61) * 3.2)); s.a[q] = (rgb(col) + s.noise(.5, .5, 62)[..., None] * 9)[q]; m = (n < .16)[q]; s.a[q] = np.where(m[..., None], (s.a[q] + rgb(vein)) / 2, s.a[q])
        for x in range(0, s.X, int(w * s.r)): s.a[q, x] -= 34; s.a[q, min(s.X - 1, x + 1)] += 14
        return s

    def damp(s, top, col='6a6a4a', k=.42, ragged=.55, spots=True):
        """Rising damp: a tide mark, green below it."""
        e = top + s.noise(1.1, 99, 71) * ragged + s.noise(.25, .25, 72) * .12; m = s.v < e; r = (s.v >= e - .09) & m; s.a[m] = s.a[m] * (1 - k) + rgb(col) * k; s.a[r] -= 20
        if spots: p = m & (s.noise(.16, .16, 73) > .55); s.a[p] -= 18
        return s

    def runs(s, n, col='5a4a34', k=.35):
        """Rust and rain running down from the ceiling."""
        for _ in range(n):
            x, l, w = int(s.g.integers(1, s.X - 2)), s.g.uniform(.25, .8) * s.Y, int(s.g.integers(1, 4))
            for y in range(int(l)): d = int(round(1.4 * math.sin(y * .09 + x))); q = slice(max(0, x + d), x + d + w); s.a[y, q] = s.a[y, q] * (1 - k * (1 - y / l)) + rgb(col) * k * (1 - y / l)
        return s

    def flake(s, n, v0, v1, size=.5, under='9a7250'):
        """Plaster fallen off in islands: adobe behind, a lit lower rim, a shadow under the upper one."""
        for _ in range(n):
            u, v = s.g.uniform(.2, s.n - .2), s.g.uniform(v0, v1); a, b = size * s.g.uniform(.6, 1.3), size * s.g.uniform(.4, .9)
            d = np.hypot((s.u - u) / a, (s.v - v) / b) + s.noise(.22, .18, int(s.g.integers(99))) * .42; m = d < 1
            brick = ((s.yy // 5) % 2 * 5 + s.xx) % 11 == 0; s.a[m] = (rgb(under) + s.noise(.3, .2, 81)[..., None] * 10 - 24 * ((s.yy % 5 == 0) | brick)[..., None])[m]
            up = m & ~np.roll(m, 1, 0); dn = ~m & np.roll(m, 1, 0); s.a[up] = s.a[up] * .55; s.a[dn] = np.minimum(255, s.a[dn] + 22)
        return s

    def cracks(s, n, col=-46):
        for _ in range(n):
            x, y = s.g.uniform(0, s.X), s.g.uniform(0, s.Y * .8); a = s.g.uniform(.3, 2.8)
            for _ in range(int(s.g.uniform(12, 34))):
                x += math.cos(a); y += math.sin(a); a += s.g.normal(0, .5)
                if 0 <= x < s.X and 0 <= y < s.Y: s.a[int(y), int(x)] += col
        return s

    def ghost(s, u0, v0, u1, v1, d=15, nail=True):
        """Where something hung for years the wall has kept its colour."""
        q = (s.rows(v0, v1), slice(int(u0 * s.r), int(u1 * s.r))); s.a[q] += d; s.a[q[0].start, q[1]] -= d * 1.6; s.a[q[0], q[1].start] -= d * 1.3
        if nail: x = (q[1].start + q[1].stop) // 2; s.a[max(0, q[0].start - 3):max(1, q[0].start - 1), x] = 40
        return s

    def line(s, pts, col, w=1, al=1.):
        """Chalk, coal or a brush: points in blocks (u, v)."""
        im = Image.new('L', (s.X, s.Y)); ImageDraw.Draw(im).line([(u * s.r, s.Y - v * s.r) for u, v in pts], fill=255, width=w); m = np.array(im) > 0; s.a[m] = s.a[m] * (1 - al) + rgb(col) * al; return s

    def oval(s, u, v, ru, rv, col, al=1.):
        d = np.hypot((s.u - u) / ru, (s.v - v) / rv); m = np.abs(d - 1) < .6 / (min(ru, rv) * s.r); s.a[m] = s.a[m] * (1 - al) + rgb(col) * al; return s

    def stripes(s, v0, v1, col, w=2, gap=8, al=.8):
        q = s.rows(v0, v1); m = ((s.xx % gap) < w) & (s.noise(.8, .7, 91) < .8); m = m[q]; s.a[q] = np.where(m[..., None], s.a[q] * (1 - al) + rgb(col) * al, s.a[q]); return s

    def tally(s, u, v, n, col='4a3a30', al=.85):
        """Strokes in fives."""
        for k in range(n):
            x = u + (k // 5) % 7 * .62; y = v - (k // 35) * .5; i = k % 5; s.line([(x + i * .09, y), (x + i * .09, y + .3)], col, 1, al) if i < 4 else s.line([(x - .06, y + .05), (x + .34, y + .26)], col, 1, al)
        return s

    def soot(s, u, v, r, k=.6):
        d = np.hypot((s.u - u) / r, (s.v - v) / (r * 1.3)) + s.noise(.5, .5, 95) * .22; s.a *= (1 - k * np.clip(1.15 - d, 0, 1))[..., None]; return s

    def write(s, u, v, text, col, size=12, face=None, al=1., gap=0):
        """A word whose first letter stands at (u, v); without a face in the game's own letters, a brush wide."""
        m, up = word(text, face, size, gap); ink(s.a, m, u * s.r, s.Y - int(v * s.r) - up, col, al); return s

    def says(s, zh): s.zh = zh; return s

    def card(s, u, v, w, h, col='f4ecda', rim='a8988a'):
        """A slip of paper pasted on the wall."""
        q = s.rows(v, v + h), slice(int(u * s.r), int((u + w) * s.r)); s.a[q] = rgb(rim); s.a[slice(q[0].start + 1, q[0].stop - 1), slice(q[1].start + 1, q[1].stop - 1)] = rgb(col); return s

    def image(s, im, u, v, al=1.):
        """Paste an RGB(A) array, lower left corner at (u, v)."""
        h, w = im.shape[:2]; y, x = s.Y - int(v * s.r) - h, int(u * s.r); y0, x0 = max(0, -y), max(0, -x); h, w = min(h, s.Y - y), min(w, s.X - x); q = (slice(y + y0, y + h), slice(x + x0, x + w)); p = im[y0:h, x0:w].astype(float); k = al * (p[..., 3:] / 255 if im.shape[2] == 4 else 1.); s.a[q] = s.a[q] * (1 - k) + p[..., :3] * k; return s

    def shade(s, k=.16):
        """Dimmer under the ceiling and in the corners."""
        d = np.minimum(s.u, s.n - s.u); f = 1 - k * np.exp(-((s.h - s.v) / .5)) - k * .8 * np.exp(-d / .3) - k * .5 * np.exp(-s.v / .3); s.a *= f[..., None]; return s

    def done(s): return np.dstack([np.clip(np.rint(s.a), 0, 255), np.full(s.a.shape[:2], 255)]).astype(np.uint8)


def _holes(f, n, h, bare=()):
    """Cells of the wall plane that are not full opaque blocks, or are one of the blocks `bare`."""
    m = np.zeros((h, n), bool)
    for v in range(h):
        for u in range(n): b = f.w._get(*f.pt(u, v, -1)); m[v, u] = F._FULL[b] != 1 or 'glass' in f.name(u, v, -1) or f.name(u, v, -1) in bare
    return m


def wall(c, x, y, z, side, n, h, design, key, res=16, part=0, extra='view_range:.8f', cut=(), bare=()):
    """Paint the inside of a wall. (x, y, z) = air cell at the left end as one looks at the wall, side = where the painted face looks.
    design(w, part) paints on a Wall. Openings in the blocks behind are left out by themselves; cut = more cells (u, v) to leave out."""
    f = A.face(c, x, y, z, side); H = _holes(f, n, h, bare)
    for u, v in cut: H[v, u] = True
    name = f'plaza_w_{key}_{part}'
    if name not in _made:
        w = Wall(n, h, key + str(part), res); design(w, part); w.zh and es.picture(name, w.zh); _tex(name + '_t', w.done()); k = 48 / max(n, h); ox, oy = 8 - n * k / 2, 8 - h * k / 2; els = []
        def add(u0, v0, u1, v1, z0, z1, faces):
            uv = [16 * u0 / n, 16 * (1 - v1 / h), 16 * u1 / n, 16 * (1 - v0 / h)]; e = .5 / (n * w.r) * 16, .5 / (h * w.r) * 16
            els.append(rp.box((ox + u0 * k, oy + v0 * k, 8 + z0 * k), (ox + u1 * k, oy + v1 * k, 8 + z1 * k), '#a', faces, uv={'south': uv, 'up': [uv[0], uv[1] + e[1] * .5, uv[2], uv[1] + e[1]], 'down': [uv[0], uv[3] - e[1], uv[2], uv[3] - e[1] * .5], 'west': [uv[0], uv[1], uv[0] + e[0], uv[3]], 'east': [uv[2] - e[0], uv[1], uv[2], uv[3]]}))
        u = 0
        while u < n:                                                           # columns with the same openings make one strip
            e = u + 1
            while e < n and (H[:, e] == H[:, u]).all(): e += 1
            v = 0
            while v < h:
                if H[v, u]: v += 1; continue
                t = v
                while t < h and not H[t, u]: t += 1
                add(u, v, e, t, 0, .02, 'south')
                for m0, m1, d in w.m:
                    a, b = max(m0, v), min(m1, t)
                    if b - a > .01: add(u, a, e, b, .02, d, 'south up down west east')
                v = t
            u = e
        if not els: return
        _write(name, els, {'a': 'macondo:block/' + name + '_t'})
    k = 48 / max(n, h); best = [(.5, .55), (.3, .55), (.7, .55), (.5, .8), (.5, .25), (.15, .6), (.85, .6), (.05, .9), (.95, .9), (.5, .97)]
    for p, q in best:
        if F._FULL[f.w._get(*(math.floor(a) for a in f.ptc(p * n, q * h, .5)))] != 1: break
    f.prop(p * n, q * h, .5, name, 16 / k, 0, extra='{%s}' % extra); f.w.ents[-1]['transformation']['translation'] = [nbt.Float((.5 - p) * n), nbt.Float((.5 - q) * h), nbt.Float(-.5 + .004)]


def room(c, x0, z0, x1, z1, y, h, design, key, walls='nesw', res=16, cut=None, bare=()):
    """All four walls of a room given by its free cells. Parts: 0 north, 1 east, 2 south, 3 west."""
    nx, nz = x1 - x0 + 1, z1 - z0 + 1; cut = cut or {}
    for i, (q, x, z, s, n) in enumerate((('n', x0, z0, 's', nx), ('e', x1, z0, 'w', nz), ('s', x1, z1, 'n', nx), ('w', x0, z1, 'e', nz))):
        if q in walls: wall(c, x, y, z, s, n, h, design, key, res, i, cut=cut.get(q, ()), bare=bare)


# ------------------------------------------------------------------ stencils
ROSE = ['...ppp...', '.pPPPPp..', '.pPrrPPp.', 'gpPrRrPp.', 'ggpPrPPpg', '.ggppppgg', '..g.gg.g.', '....g....', '...gg....']
SPRIG = ['...a...', '..aAa..', '...a...', 'l..s..l', 'Ll.s.lL', '.Lls lL', '..lsl..', '...s...', '...s...']
FLEUR = ['....a....', '...aAa...', '...aAa...', '.a.aAa.a.', 'aAaaAaaAa', 'a..aAa..a', '...aAa...', '.aaaaaaa.', '...aAa...', '..a.a.a..']
STAR = ['...a...', '...a...', '.a.A.a.', 'aaAAAaa', '..aAa..', '.aa.aa.', '.a...a.']
BIRD = ['a.........a', 'aa.......aa', '.aAa...aAa.', '..aAAaAAa..', '....aAa....', '....a.a....']
SWALLOW = ['a..........', 'aaa........', '.aaAa......', '...aAaa..aa', '....aAAaaa.', '...aAaa.aa.', '..aaa......', '.aa........']
FISH = ['....aaa....', 'a..aAAAaa..', 'aaaAaAaAoa.', '.aaAAAAAAa.', 'aaaAaAaAaa.', 'a..aaaaa...']
LEAF = ['.....aa..', '....aAAa.', '...aAAsa.', '..aAAsAa.', '..aAsAAa.', '.aAsAAa..', '.aAsAa...', '.asAa....', '..sa.....', '.s.......']
MOTH = ['a.a...a.a', '.aAa.aAa.', 'aAAAbAAAa', '.aAAbAAa.', '..aAbAa..', '..aa.aa..']
URN = ['...p...p...', '..pPp.pPp..', '.g.p.p.p.g.', '..g.gPg.g..', '...ggpgg...', '..uuuuuuu..', '...uUUUu...', '.uuuUUUuuu.', '.u.uUUUu.u.', '..uuUUUuu..', '...uUUUu...', '....uUu....', '...uuuuu...']
CROSSP = ['.aaa.', 'a.a.a', 'aaAaa', 'a.a.a', '.aaa.']
SHELL = ['..aaaaa..', '.aAaAaAa.', 'aAaAaAaAa', 'aAaAaAaAa', '.aAaAaAa.', '..aAaAa..', '...aaa...']
BELL = ['...aa...', '..aAAa..', '..aAAa..', '..aAAa..', '.aAAAAa.', '.aAAAAa.', 'aaaaaaaa', '...AA...']
SUN = ['..a.a.a..', '.........', 'a..AAA..a', '..AAAAA..', 'a.AAAAA.a', '..AAAAA..', 'a..AAA..a', '.........', '..a.a.a..']
LILYS = ['.w..w..w.', '.ww.w.ww.', '..wwwww..', '..wwYww..', '...wYw...', '....g....', '.gg.g.gg.', '..ggggg..', '....g....', '....g....']
KEYB = ['aaaaaaa.', 'a.....a.', 'a.aaa.a.', 'a.a...a.', 'a.aaaaa.', 'a.......', 'aaaaaaaa'][::-1]
SCROLL = ['....aaa.........', '..aaA.Aaa.......', '.aA.....aA....aa', 'aA..aa...aAaaaAa', 'a..aAAa...aaaA..', 'Aa..a.Aa........', '.Aaa..aA...aa...', '...AaaA...aAAa..']
LAUREL = ['.aa..a..', 'aAAaaAa.', '.aa.aAAa', 'ssssssss', '.aa..aa.', 'aAAaaAAa', '.aa..aa.']
WAVE = ['....aaa...', '..aaAAAa..', '.aAA..aAa.', 'aAA....aA.', 'AA...aaA..', 'A.....A..a', 'aaaaaaaaaa']
DENT = ['aaaaaa', 'AAA...', 'AAA...', 'AAA...']
SWAG = ['p.............p.', 'gg...........gg.', 'pgg.........ggp.', '.gpg.......gpg..', '..ggpg...gpgg...', '....gpgpgpg.....', '......ggg.......']
NOTES = ['aaaaaaaaaaaaaaaa', '................', '...k............', 'aaakaaaaaakkkaaa', '...k......k..k..', '...k...k..k..k..', 'aakkaaakakkakkaa', '..kk...k..k.kk..', '.......k........', 'aaaaakkkaaaaaaaa', '.....kk.........']
SKULL = ['.wwwww.', 'wwwwwww', 'wkkwkkw', 'wkkwkkw', 'wwwkwww', '.wwwww.', '.wkwkw.']
AZUL = [['bbwwwwbb', 'bwwbbwwb', 'wwbwwbww', 'wbwbbwbw', 'wbwbbwbw', 'wwbwwbww', 'bwwbbwwb', 'bbwwwwbb'], ['wwwbbwww', 'wwbbbbww', 'wbbwwbbw', 'bbwyywbb', 'bbwyywbb', 'wbbwwbbw', 'wwbbbbww', 'wwwbbwww']]
AZUL2 = [['wwwwwwww', 'wbbwwbbw', 'wbwbbwbw', 'wwbwwbww', 'wwbwwbww', 'wbwbbwbw', 'wbbwwbbw', 'wwwwwwww'], ['bwwwwwwb', 'wwwbbwww', 'wwbbbbww', 'wbbyybbw', 'wbbyybbw', 'wwbbbbww', 'wwwbbwww', 'bwwwwwwb']]
CROWNS = ['a..a..a', 'aa.a.aa', 'aAaAaAa', 'aAAAAAa', 'aaaaaaa']
BANANA = ['....g......', '...gy......', '..yyYy.....', '.yYYYYy....', '.yYyYyYy...', 'yYyYyYyy...', 'yYyYyY.....', '.yYyy......', '..yy.......']
CARNATION = ['.a.a.a.', 'aAaAaAa', 'aAAAAAa', '.aAAAa.', '..ggg..', '...g...', '.g.g...', '..gg.g.', '...gg..', '...g...']


# ------------------------------------------------------------------ frescoes: the Bible, told with what the painter had seen in town
class Scene:
    """Naive painting: drawn four times too large, brought down, reduced to a small palette."""
    K = 4

    def __init__(s, w, h, sky, ground=None, horizon=.6):
        s.w, s.h = w, h; k = s.K; a = np.zeros((h * k, w * k, 3)); t = np.linspace(0, 1, h * k)[:, None, None]; C = [rgb(q) for q in sky]; p = np.clip(t / horizon * (len(C) - 1), 0, len(C) - 1.001); i = p[:, 0, 0].astype(int); f = p - i[:, None, None]
        a[:] = np.array([C[j] for j in i])[:, None] * (1 - f) + np.array([C[j + 1] for j in i])[:, None] * f; s.im = Image.fromarray(a.astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
        if ground: s.box(0, h * horizon, w, h, ground)

    def P(s, pts): return [(x * s.K, y * s.K) for x, y in pts]
    def poly(s, *pts, c='000000'): s.d.polygon(s.P(pts), fill='#' + c); return s
    def box(s, x0, y0, x1, y1, c): s.d.rectangle(s.P([(x0, y0), (x1 - .2, y1 - .2)]), fill='#' + c); return s
    def ell(s, x, y, rx, ry=None, c='000000'): ry = ry or rx; s.d.ellipse(s.P([(x - rx, y - ry), (x + rx, y + ry)]), fill='#' + c); return s
    def line(s, *pts, c='000000', w=1.): s.d.line(s.P(pts), fill='#' + c, width=max(1, int(w * s.K)), joint='curve'); return s
    def arc(s, x, y, r, a0, a1, c, w=1.): s.d.arc(s.P([(x - r, y - r), (x + r, y + r)]), a0, a1, fill='#' + c, width=max(1, int(w * s.K))); return s
    def sprite(s, rows, pal, x, y, k=1.):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in pal: s.box(x + i * k, y + j * k, x + (i + 1) * k + .2, y + (j + 1) * k + .2, pal[ch])
        return s

    def who(s, x, y, h=28, coat='7a4a34', legs='3a3028', skin='c08a62', hair='2a1c14', skirt=None, hat=None, arms=(20, -20), belt=None):
        """Somebody standing with his feet at (x, y). arms: angles of the right and left arm, 0 = hanging, 90 = pointing sideways, 170 = up."""
        u = h / 28.
        if skirt: s.poly((x - 3.2 * u, y - 14 * u), (x + 3.2 * u, y - 14 * u), (x + 6.4 * u, y - .6), (x - 6.4 * u, y - .6), c=skirt).line((x - 2 * u, y - 12 * u), (x - 3.4 * u, y - 1), c=dark(skirt), w=.6).line((x + 1.4 * u, y - 12 * u), (x + 2.4 * u, y - 1), c=dark(skirt), w=.6)
        else: s.line((x - 1.8 * u, y - 13 * u), (x - 2.4 * u, y), c=legs, w=2.6 * u).line((x + 1.8 * u, y - 13 * u), (x + 2.4 * u, y), c=legs, w=2.6 * u)
        s.poly((x - 4.2 * u, y - 21.6 * u), (x + 4.2 * u, y - 21.6 * u), (x + 3.6 * u, y - 12.6 * u), (x - 3.6 * u, y - 12.6 * u), c=coat)
        if belt: s.line((x - 3.6 * u, y - 13.4 * u), (x + 3.6 * u, y - 13.4 * u), c=belt, w=1.2)
        for sg, a in zip((1, -1), arms):
            t = math.radians(abs(a)); q = 1 if a >= 0 else -1; hx, hy = x + sg * 4 * u + q * math.sin(t) * 9 * u, y - 20 * u + math.cos(t) * 9 * u; s.line((x + sg * 3.8 * u, y - 20.4 * u), (hx, hy), c=dark(coat, .86), w=2. * u).ell(hx, hy, 1.2 * u, c=skin)
        s.ell(x, y - 25 * u, 3. * u, 3.5 * u, c=skin).d.chord(s.P([(x - 3.3 * u, y - 29 * u), (x + 3.3 * u, y - 22.4 * u)]), 180, 360, fill='#' + hair)
        if skirt: s.line((x - 2.9 * u, y - 26 * u), (x - 2.9 * u, y - 21.5 * u), c=hair, w=1.4 * u).line((x + 2.9 * u, y - 26 * u), (x + 2.9 * u, y - 21.5 * u), c=hair, w=1.4 * u)
        for q in (-1.3, 1.3): s.box(x + q * u - .3, y - 25. * u, x + q * u + .4, y - 24.1 * u, '3a241a')
        if hat: s.ell(x, y - 27.6 * u, 6 * u, 1.1 * u, c=hat).ell(x, y - 29 * u, 2.8 * u, 2 * u, c=hat)
        return s

    def hut(s, x, y, w=12, wall='d9b98a', roof='a87e3e'):
        s.box(x - w * .4, y - w * .42, x + w * .4, y, wall).box(x - w * .1, y - w * .3, x + w * .1, y, '4a3020').poly((x - w * .56, y - w * .38), (x + w * .56, y - w * .38), (x, y - w * .86), c=roof); return s.line((x - w * .56, y - w * .38), (x, y - w * .86), c=dark(roof, 1.25), w=.7)

    def fit(s, caption, colours=256):
        """In its own size; with a caption the scene gives up its lowest quarter to it."""
        im = s.im.resize((s.w, s.h), Image.LANCZOS).quantize(colours, dither=Image.Dither.NONE); a = im.convert('RGB')
        if caption: a.paste(s.im.crop((0, 0, s.im.width, (s.h - 20) * s.K)).resize((s.w, s.h - 29), Image.LANCZOS).quantize(palette=im, dither=Image.Dither.NONE).convert('RGB'))
        return a

    def done(s, zh='', title=None, line=None, colours=44, age=.12, key='x'):
        im = s.fit(bool(title), colours); a = np.asarray(im).astype(float); g = np.random.default_rng(seed(key)); y, x = np.mgrid[0:s.h, 0:s.w]
        n = pb.noise(x / 13, y / 11, seed(key) % 50); a += np.rint(n * 2.)[..., None] * 3 * [1, .95, .85] + ((g.random(n.shape) < .06) * 7. - (g.random(n.shape) < .06) * 7.)[..., None]
        off = (y < s.h - (29 if title else 21)) & (y > 3) & ((pb.noise(x / 6, y / 5, 9 + seed(key) % 40) + .35 * pb.noise(x / 1.8, y / 1.8, 3)) > 1.18 - age * .42); a[off] = a[off] * .25 + np.array([222, 210, 190]) * .75
        if title: y0 = s.h - 29; a[y0:, :] = [214, 192, 148]; a[y0] = [122, 72, 40]; a[y0 + 1] = [240, 224, 186]; setting(a, [(title, TIMES, 11, '8a2a20'), small(line)], y0 + 12 - word(title, TIMES, 11)[1], '60221a', 3)
        return said(zh, np.dstack([np.clip(a, 0, 255), np.full(a.shape[:2], 255)]).astype(np.uint8))


def dark(c, k=.72): return ''.join('%02x' % int(min(255, v * k)) for v in rgb(c))


def _genesis():
    s = Scene(128, 96, ['8fb8c8', 'd8e0cc', 'f0dcae'], 'b9a468', .46); s.ell(98, 16, 9, c='f0c24a').ell(98, 16, 7, c='ffe48a')
    for a in range(0, 360, 30): s.line((98 + 11 * math.cos(math.radians(a)), 16 + 11 * math.sin(math.radians(a))), (98 + 15 * math.cos(math.radians(a)), 16 + 15 * math.sin(math.radians(a))), c='f0c24a', w=1.3)
    s.poly((0, 44), (18, 30), (34, 40), (52, 27), (74, 41), (92, 34), (128, 44), c='7f9a86').box(0, 43, 128, 46, '8aa06a')
    for i in range(10): s.hut(8 + i * 12.4, 52 + (i % 2) * .6, 10.5)
    s.poly((0, 60), (40, 57), (86, 62), (128, 57), (128, 70), (84, 75), (38, 69), (0, 73), c='7fb6c6').line((0, 63), (40, 60), (86, 65), (128, 60), c='bfe0e2', w=1)
    for x, y, r in ((10, 67, 5), (22, 64, 4), (33, 67, 6), (50, 66, 4.4), (61, 69, 6.4), (78, 69, 5), (92, 67, 6.6), (108, 64, 5), (119, 65, 4.4)): s.ell(x, y, r, r * .66, c='d8d2c0').ell(x - r * .15, y - r * .16, r * .74, r * .42, c='fbf6e8')
    s.who(20, 80, 30, 'e8dcc0', '6a4a30', arms=(100, 15)).who(35, 80, 27, 'b8583a', skirt='6a3a2a', arms=(96, -10)).who(8, 81, 20, 'd8a64a', '4a4a5a', arms=(110, 8))
    s.ell(82, 72, 13, 6.4, c='8a4e2c').box(71, 73, 74, 81, '7a4226').box(76, 74, 79, 80, '6a3820').box(88, 73, 91, 81, '7a4226').box(92, 74, 95, 80, '6a3820').ell(68, 66, 5, 4.2, c='9a5a34').line((65, 62), (62, 58), c='efe4c8', w=1.2).line((71, 62), (74, 58), c='efe4c8', w=1.2).ell(80, 71, 5, 3, c='e8dcc4').line((95, 70), (98, 78), c='5a3018', w=1)
    s.ell(110, 76, 6, 4, c='c9b06a').line((110, 72), (110, 66), c='5a8a3a', w=1.4).ell(107, 66, 3, 1.6, c='6fa04a').ell(113, 65, 3, 1.6, c='6fa04a')
    return s.done('创世记：请用手指', 'GÉNESIS', 'Señale con el dedo', key='gen')


def _exodus():
    s = Scene(128, 96, ['c9a0a0', 'e8b98a', 'f3dcae'], '7a7a4a', .5)
    for y, c, p in ((0, 'a99ab0', (0, 40, 14, 20, 30, 34, 46, 10, 64, 32, 84, 16, 104, 36, 128, 22)), (0, '7a7a98', (0, 44, 20, 32, 38, 42, 58, 24, 80, 42, 100, 30, 128, 42)), (0, '56684e', (0, 50, 26, 42, 50, 49, 74, 40, 100, 48, 128, 42))): s.poly(*zip(p[::2], p[1::2]), (128, 60), (0, 60), c=c)
    s.poly((40, 16), (46, 10), (53, 19), (47, 17), c='f4f0ea').poly((78, 21), (84, 16), (90, 22), (84, 20), c='f4f0ea')
    s.poly((0, 82), (30, 70), (62, 74), (96, 62), (128, 66), (128, 96), (0, 96), c='8a8048').poly((0, 84), (30, 73), (62, 77), (96, 65), (128, 69), (128, 73), (96, 70), (62, 82), (30, 78), (0, 90), c='c9a466')
    s.who(112, 71, 30, 'e8dcc0', '5a4632', arms=(150, 15), hat='c9a24a').line((118, 48), (124, 38), c='c9ccd0', w=1.6)
    s.who(92, 71, 27, '7a3a3a', skirt='4a3a5a', arms=(30, -25)).ell(92, 60, 4.6, 5, c='7a3a3a')
    s.ell(66, 68, 12, 6, c='b9a48a').box(56, 70, 59, 80, 'a08a70').box(61, 72, 64, 79, '8a765e').box(70, 70, 73, 78, 'a08a70').box(74, 71, 77, 77, '8a765e').ell(79, 61, 4.6, 4, c='c4b098').line((77, 57), (74, 53), c='efe4c8', w=1.2).line((81, 57), (85, 53), c='efe4c8', w=1.2).box(58, 58, 72, 63, 'a85a3a').box(60, 54, 70, 58, 'd8b45a').line((62, 54), (62, 63), c='5a3a22', w=.7)
    s.line((22, 60), (46, 62), c='6a4a2c', w=1.4).poly((27, 61), (41, 62), (37, 72), (30, 71), c='d9c79a').ell(34, 66, 2.8, c='c08a62').who(20, 77, 26, '4a6a5a', '4a3a2a', arms=(130, 20)).who(47, 78, 26, '8a6a3a', '3a3028', arms=(20, -130))
    s.who(7, 86, 25, 'd9b45a', skirt='8a4a34', arms=(15, -15)); s.sprite(BIRD, dict(a='3a3038', A='3a3038'), 20, 18, .8).sprite(BIRD, dict(a='3a3038', A='3a3038'), 34, 12, .6)
    return s.done('出埃及记：没找到海', 'ÉXODO', 'No se halló el mar', key='exo')


def _flood():
    s = Scene(128, 96, ['5a6a72', '7a8a8c', '9aa6a0'], '6a7a78', .56)
    for x, y, r in ((14, 8, 14), (36, 5, 17), (62, 9, 15), (88, 5, 18), (114, 9, 15)): s.ell(x, y, r, r * .5, c='48545c').ell(x - 3, y - 2, r * .7, r * .3, c='6a767c')
    s.box(20, 34, 76, 66, 'd8cfba').box(20, 58, 76, 66, '8a5a44').poly((14, 35), (82, 35), (72, 20), (24, 20), c='8a5038').line((14, 35), (82, 35), c='5a3022', w=1.6)
    for x in (28, 46, 64): s.box(x - 4, 42, x + 4, 58, '3a4a50').line((x, 42), (x, 58), c='8a6a4a', w=1).line((x - 4, 50), (x + 4, 50), c='8a6a4a', w=1)
    for y, c in ((60, '6a8a90'), (68, '587a82'), (76, '4a6a74')): s.poly((0, y), *[(x, y + 1.6 * math.sin(x * .28 + y)) for x in range(0, 129, 4)], (128, 96), (0, 96), c=c)
    for x, y, q in ((46, 50, 'f09b34'), (66, 48, 'efcf4a'), (90, 48, 'e86a4a'), (30, 72, 'efcf4a')): s.sprite(FISH, dict(a=dark(q, .7), A=q, o='101010'), x - 4, y - 3, .9)
    s.poly((82, 68), (122, 68), (114, 77), (90, 77), c='7a4a2a').line((82, 68), (122, 68), c='c9945a', w=1.6).who(97, 70, 24, '3a4a6a', '2a2a2a', arms=(150, 20)).who(111, 70, 21, 'b86a7a', skirt='5a3a5a', arms=(10, -15))
    s.d.pieslice(s.P([(88, 30), (118, 56)]), 180, 360, fill='#2a2430'); s.line((103, 43), (103, 52), c='c9ccd0', w=1)
    for x in (91, 97, 103, 109, 115): s.line((x, 43), (103, 30), c='5a5464', w=.6)
    s.ell(6, 70, 6, 3, c='3a2a1c').sprite(LILYS, dict(w='c93c33', Y='efbd25', g='4a7a4a'), 2, 60, 1.)
    g = np.random.default_rng(3)
    for _ in range(80): x, y = g.uniform(0, 132), g.uniform(8, 74); s.line((x, y), (x - 2, y + 6), c='c4d2d4', w=.45)
    return s.done('大洪水：四年十一个月零两天', 'EL DILUVIO', '4 años 11 meses 2 días', key='flood')


def _babel():
    s = Scene(128, 96, ['7aaed0', 'b8d6dc', 'f0e2c0'], 'c0a066', .7); s.sprite(BIRD, dict(a='2a2a3a', A='2a2a3a'), 14, 12, .8)
    for x, y, r in ((20, 26, 10), (32, 28, 8), (110, 18, 11), (98, 21, 8)): s.ell(x, y, r, r * .5, c='fbf6ea')
    for i, (w, y0, y1) in enumerate(((23, 68, 54), (19.4, 54, 41), (16, 41, 29), (13, 29, 18))):
        s.poly((62 - w, y0), (62 + w, y0), (62 + w - 1.4, y1), (62 - w + 1.4, y1), c=('f3ece0', 'ece2d2', 'f3ece0', 'c8704e')[i]).line((62 - w - 1, y0), (62 + w + 1, y0), c='8a3428', w=2)
        for k in range(-2, 3): s.box(62 + k * w * .36 - 1.7, y1 + 4, 62 + k * w * .36 + 1.7, y0 - 3, '6a4a44').ell(62 + k * w * .36, y1 + 4, 1.7, c='6a4a44')
    for k, h in enumerate((4, 1, 6, 0, 3, 5, 1)): s.box(50 + k * 3.6, 18 - h, 53.4 + k * 3.6, 19, 'b85c40')
    s.line((80, 68), (80, 8), c='7a5a34', w=1.6).line((92, 68), (92, 14), c='7a5a34', w=1.6)
    for y in (60, 46, 32, 20): s.line((77, y), (95, y), c='9a7444', w=1.5)
    s.line((74, 10), (98, 6), c='7a5a34', w=1.8).line((97, 7), (97, 30), c='5a4a3a', w=.6).box(93, 30, 101, 36, '9a7444')
    s.who(20, 82, 25, 'c9a24a', '4a4a5a', arms=(150, -20), hat='d9b45a').line((13, 72), (8, 54), c='7a5a34', w=1.2).box(5, 50, 11, 56, '9aa0a6').who(34, 81, 25, '7a8a9a', '3a3028', arms=(30, -150), hat='d9b45a').who(108, 82, 25, 'b05a3a', '3a4a3a', arms=(100, 10), hat='d9b45a')
    s.ell(8, 80, 9, 4, c='4a3420').ell(8, 79, 6, 2.4, c='2a1a10').ell(18, 85, 1.6, 1, c='efcf4a').ell(3, 86, 1.6, 1, c='efcf4a').who(62, 82, 24, '2a2430', skirt='2a2430', arms=(160, -160), hair='d8d2c8')
    return s.done('巴别塔：泥瓦匠走了', 'BABEL', 'Se fueron los albañiles', key='babel')


def _rising():
    s = Scene(128, 96, ['4a86b8', 'a8d0dc', 'f6ecc8'], '7a9a4e', .74)
    for r, c in ((30, 'f0e6b8'), (23, 'f8f0cc'), (16, 'fffae0')): s.ell(64, 26, r, r * .84, c=c)
    for p, c in ((((22, 52), (40, 22), (54, 18), (50, 36), (38, 56), (28, 66)), 'f4f2ea'), (((106, 52), (90, 20), (74, 16), (79, 36), (90, 56), (101, 64)), 'e8e8ea'), (((44, 60), (56, 40), (72, 40), (84, 60), (74, 66), (64, 57), (54, 67)), 'fbfaf4')): s.poly(*p, c=c)
    for p in (((40, 24), (34, 54)), ((48, 21), (42, 48)), ((88, 22), (94, 54)), ((80, 20), (86, 46)), ((58, 42), (54, 62)), ((70, 42), (74, 62))): s.line(*p, c='c4c8d0', w=.8)
    s.who(64, 44, 29, 'fbf6ea', skirt='f3ead6', arms=(60, -60), hair='5a3420')
    s.box(0, 70, 128, 72, '8fae5e')
    for x, c in ((6, 'b83a5a'), (16, 'd86a4a'), (112, 'b83a5a'), (122, 'e0a03a'), (102, 'd86a8a')): s.line((x, 80), (x, 72), c='3a6a34', w=1).sprite(ROSE[:7], dict(p=c, P=dark(c, 1.2), r=dark(c), R=dark(c, .5), g='3a6a34'), x - 4.5, 65, 1.)
    s.who(30, 82, 26, '2a2a3a', skirt='3a3048', arms=(155, -40), hair='6a4a2c').who(95, 82, 26, '3a2a2a', skirt='2a2028', arms=(130, 20), hair='1a1414').who(80, 83, 18, 'c0b8a8', skirt='6a6470', arms=(10, -20), hair='e0dcd4')
    for x, y in ((50, 70), (70, 74), (58, 77), (24, 40), (100, 40)): s.ell(x, y, 1.3, .9, c='2a4a3a')
    return s.done('升天：床单没有还', 'LA ASUNCIÓN', 'Las sábanas no volvieron', key='rise')


def _wind():
    s = Scene(128, 96, ['8a6a4a', 'c49a62', 'e2c48e'], 'a07c4c', .72)
    for r in range(26, 3, -3): s.arc(34, 38, r, 20 + r * 9, 300 + r * 9, ('6a4a30', 'efd8a4', '9a7444')[r % 3], 1.5)
    for r in range(38, 27, -4): s.arc(34, 40, r, 160 + r * 5, 330 + r * 5, 'd9b878', 1.2)
    s.poly((8, 60), (24, 50), (38, 60), (34, 63), (12, 64), c='8a4430').poly((46, 22), (58, 14), (62, 20), (50, 27), c='8a4430').box(14, 18, 20, 28, 'efe4c8').box(52, 44, 57, 52, 'efe4c8').box(22, 66, 27, 74, '6a4a2c').ell(44, 58, 3, c='7a9a4e').ell(12, 40, 3.4, 2.4, c='7a9a4e').line((40, 8), (43, 15), c='5a3a22', w=1.4)
    s.who(38, 82, 26, 'e8dcc0', '3a3028', arms=(40, -40)).poly((32, 68), (44, 68), (45, 73), (31, 73), c='f6ecc8').line((33, 70), (43, 70), c='8a6a4a', w=.6)
    im = s.done('', 'APOCALIPSIS', 'El pintor no terminó', key='wind').astype(float); y, x = np.mgrid[0:96, 0:128]; e = 72 + 6 * pb.noise(y / 7, 0) + 3 * pb.noise(y / 2, 5); b = (x > e) & (y < 67); n = pb.noise(x / 15, y / 12, 7)
    plain = np.array([226, 214, 192.]) + np.rint(n * 2)[..., None] * 3; grid = ((x % 14 == 0) | (y % 14 == 0)); plain[grid] -= 14; im[..., :3] = np.where(b[..., None], plain, im[..., :3]); r = (np.abs(x - e) < 1.2) & (y < 67); im[r, :3] *= .8
    k = Scene(128, 96, ['ffffff', 'ffffff']); k.arc(104, 34, 15, 0, 360, '7a6a64', .5).line((90, 74), (90, 54), (104, 44), (118, 54), (118, 74), (90, 74), c='7a6a64', w=.5).line((100, 74), (100, 62), (108, 62), (108, 74), c='7a6a64', w=.5).ell(98, 30, 1.4, c='9a8a84').line((76, 12), (124, 12), c='a87a6a', w=.4)
    q = np.asarray(k.fit(True)).astype(float) / 255; im[..., :3] = np.where(b[..., None], im[..., :3] * q, im[..., :3]); ink(im, word('CONTINU')[0], 80, 6, '965446')          # nor did he finish "continuará"
    return said('启示录：画师没画完\n待续', np.clip(im, 0, 255).astype(np.uint8))


FRESCO = {'genesis': _genesis, 'exodus': _exodus, 'flood': _flood, 'babel': _babel, 'rising': _rising, 'wind': _wind}


# ------------------------------------------------------------------ stained glass
class Glass:
    """Coloured cells with lead between them; every shape is a new pane."""
    def __init__(s, w, h, key, ground='diamond', cols=('8ab4d8', 'b8d4e8', '6a94c4'), q=14):
        s.w, s.h = w, h; s.y, s.x = np.mgrid[0:h, 0:w].astype(float); s.g = np.random.default_rng(seed(key)); s.c = [rgb('000000')]; s.top = []
        if ground == 'diamond': i = ((s.x + s.y) // q).astype(int), ((s.x - s.y) // q).astype(int) + 60
        elif ground == 'rays': a = np.arctan2(s.y - h * .5, s.x - w * .5); i = ((a + math.pi) / (2 * math.pi) * 16).astype(int) % 16, (np.hypot(s.x - w * .5, s.y - h * .5) // 22).astype(int)
        else: i = (s.x // q).astype(int) + (s.y // (q * 1.4)).astype(int) % 2 * 40, (s.y // (q * 1.4)).astype(int)
        u, s.l = np.unique(i[0] * 1000 + i[1], return_inverse=True); s.l = s.l.reshape(s.x.shape) + 1; s.c += [rgb(cols[int(s.g.integers(len(cols)))]) for _ in u]

    def put(s, m, c): s.c.append(rgb(c)); s.l[m] = len(s.c) - 1; return s
    def poly(s, *p, c): im = Image.new('1', (s.w, s.h)); ImageDraw.Draw(im).polygon([tuple(q) for q in p], fill=1); return s.put(np.array(im), c)
    def ell(s, x, y, rx, ry=None, c='ffffff'): return s.put(((s.x + .5 - x) / rx) ** 2 + ((s.y + .5 - y) / (ry or rx)) ** 2 <= 1, c)
    def rect(s, x0, y0, x1, y1, c): return s.put((s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1), c)
    def sprite(s, rows, pal, x, y, k): s.top.append((rows, pal, int(x), int(y), k)); return s

    def done(s, shape='lancet', holes=(), lead=(24, 18, 28)):
        c = np.array(s.c); a = c[s.l] * (1 + .12 * np.array([s.g.uniform(-1, 1) for _ in s.c]))[s.l][..., None]; a += (9 * pb.noise(s.x / 7, s.y / 9, 5) + 5 * pb.noise(s.x / 1.4, s.y / 3, 8))[..., None]
        e = np.zeros(s.l.shape, bool); e[1:] |= s.l[1:] != s.l[:-1]; e[:, 1:] |= s.l[:, 1:] != s.l[:, :-1]; a[e] = lead
        for rows, pal, x, y, k in s.top:                                       # painted in small square panes, with an outline
            m = np.zeros((s.h, s.w), bool)
            for j, r in enumerate(rows):
                for i, ch in enumerate(r):
                    if ch in pal: q = (slice(max(0, y + j * k), max(0, y + (j + 1) * k)), slice(max(0, x + i * k), max(0, x + (i + 1) * k))); a[q] = rgb(pal[ch]) * s.g.uniform(.93, 1.07); m[q] = True
            o = m.copy(); o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]; a[o & ~m] = lead
        al = np.where(np.abs(a - lead).max(-1) < 1, 255, 190)                    # glass lets the sun through, lead does not
        for i in holes: al[(s.l == i) & ~e] = 0
        w = s.w / 2; X = np.abs(s.x + .5 - w)
        if shape == 'lancet': r = s.w * .5; ed = np.where(s.y < r * 1.05, w * np.sqrt(np.clip(1 - ((r * 1.05 - s.y - .5) / (r * 1.05)) ** 2, 0, 1)) ** 1.25, w); al[X > ed] = 0; a[(X > ed - 2.2) & (X <= ed)] = lead
        elif shape == 'round': r = np.hypot(X, s.y + .5 - s.h / 2); al[r > w] = 0; a[(r > w - 3) & (r <= w)] = lead
        elif shape == 'rect': a[:2] = a[-2:] = lead; a[:, :2] = a[:, -2:] = lead
        if shape == 'lancet': a[-2:] = lead
        return np.dstack([np.clip(a, 0, 255), al]).astype(np.uint8)


def _g_ash():
    g = Glass(64, 112, 'ash', cols=('6a4a8a', '8a6aa8', 'a890c0', '5a3a78')); g.rect(26, 26, 38, 96, 'c9c4cc').rect(12, 42, 52, 54, 'c9c4cc').ell(32, 48, 9, c='e8e2e4').ell(32, 48, 4.6, c='5a5660')
    for k in range(17): a = 2 * math.pi * k / 17 - math.pi / 2; r = 1. if k else 1.12; g.ell(32 + 25 * r * math.cos(a), 56 + 37 * r * math.sin(a), 3.2, 4, c='f0b83a' if k else 'e8602a')
    return g.done()


def _g_wedding():
    g = Glass(64, 112, 'wed', cols=('f0c0cc', 'f8dce0', 'e09cb0', 'f4ead8')); g.sprite(CARNATION, dict(a='c03a4a', A='e8707a', g='4a8a4a'), 4, 66, 4).sprite(CARNATION, dict(a='d8d0e0', A='fbf8fc', g='4a8a4a'), 32, 70, 4)
    g.ell(24, 46, 13, c='e8a526').ell(24, 46, 8.6, c='f8dce0').ell(40, 46, 13, c='f0c050').ell(40, 46, 8.6, c='f4ead8').ell(32, 46, 4.4, 8, c='c93c33'); return g.sprite(BIRD, dict(a='ffffff', A='dce4f0'), 10, 14, 4).done()


def _g_lost():
    g = Glass(64, 112, 'lost', cols=('4a7a4a', '6a9a5a', '36603c', '88b060')); g.ell(32, 34, 17, c='f08a2a').ell(32, 34, 11, c='fbc05c').ell(12, 60, 6, c='f08a2a').ell(52, 62, 6, c='f08a2a')
    g.poly((29, 100), (35, 100), (35, 62), (29, 66), c='c4ccd4').poly((29, 58), (35, 54), (35, 30), (32, 24), (29, 30), c='dfe6ec').rect(20, 90, 44, 94, 'e8a526').rect(29, 94, 35, 106, '7a4a2c'); return g.sprite(LAUREL[4:6], dict(a='cfe08a', A='a9c45a'), 16, 70, 4).done()


def _g_joseph():
    g = Glass(64, 112, 'jos', cols=('f0c060', 'f8dc98', 'd89a40', 'fbeac0')); g.sprite(LILYS, dict(w='fffdf4', Y='f0a020', g='4a8a4a'), 14, 14, 4).poly((10, 94), (10, 58), (18, 58), (18, 86), (50, 86), (50, 94), c='8a5a34').poly((22, 82), (22, 68), (38, 82), c='b98a54')
    for x, y in ((14, 102), (24, 104), (34, 102), (44, 104), (54, 102)): g.ell(x, y, 4.4, c='e8a526').ell(x, y, 2., c='ffe98a')
    return g.done()


def _g_birds():
    g = Glass(64, 112, 'bir', 'diamond', cols=('a8d0e8', 'c8e4f0', '7ab0d4', 'e8f4f8'), q=16); n = len(g.c); g.sprite(BIRD[::-1], dict(a='3a3a4a', A='7a4a4a'), 6, 24, 3).sprite(BIRD[::-1], dict(a='4a3a2a', A='c06a3a'), 30, 52, 3).sprite(BIRD[::-1], dict(a='c9a23a', A='efcf4a'), 8, 78, 3)
    l = [int(g.l[44, 44]), int(g.l[36, 50]), int(g.l[60, 14])]; return g.done(holes=l)


def _g_virgin():
    g = Glass(64, 112, 'vir', cols=('2a4a9a', '3a64b4', '22387a', '5a84c8'))
    for k in range(5): g.poly(*[(x, 82 + k * 6 + 3 * math.sin(x * .3 + k * 1.7)) for x in range(-2, 68, 3)], (66, 112), (-2, 112), c=('8ac4d8', '5a9cc4', '3a78a8', '6ab0cc', '2a5a8a')[k])
    g.poly((14, 74), (50, 74), (43, 85), (21, 85), c='8a4a2c').rect(31, 40, 34, 74, '5a3420').poly((35, 42), (52, 70), (35, 70), c='fbf6ea').poly((30, 46), (17, 70), (30, 70), c='e8dcc8').ell(44, 24, 9, c='f8e8a8').ell(48, 21, 8, c='22387a'); return g.sprite(STAR, dict(a='ffd850', A='fffbd8'), 4, 14, 3).sprite(FISH, dict(a='e8c03a', A='fbe47a', o='1a1420'), 16, 94, 3).done()


def _icon(key, rows, pal, k, cols, w=64, h=96, x=None, y=None):
    g = Glass(w, h, key, 'rays', cols); W, H = max(map(len, rows)) * k, len(rows) * k; g.ell(w / 2, h / 2, w * .44, c=dark(cols[0], .8)); g.ell(w / 2, h / 2, w * .39, c=dark(cols[1], 1.12)); return g.sprite(rows, pal, (w - W) / 2 if x is None else x, (h - H) / 2 if y is None else y, k).done('rect')


TRAIN = ['..............ss', '...........ss...', '.........s......', '.kk.....kk......', '.yyyy.yyyykk....', '.ywwy.ywwyrrrk..', '.yyyy.yyyyrrrrk.', 'kyyyykyyyyrrrrkk', '.k..k.k..kKkKkK.']
ICE = ['..wwwwwww..', '.wWWWWWWWb.', 'wwwwwwwwbb.', 'wWaWWaWwbb.', 'wWWaWWWwbb.', 'waWWWaWwbb.', 'wWWaWWWwbb.', 'wwwwwwwwb..']
HOUSE = ['.....r.....', '....rrr....', '..rrrrrrr..', '.rrrrrrrrr.', '..wwwwwww..', '..wbwwwbw..', '..wwwdwww..', '..wwwdwww..']
SHIP = ['.....k.....', '..ww.kww...', '..www.kwww.', '..ww.kwww..', '.....k.....', 'b....k...b.', 'bbbbbbbbbb.', '.bbbobobb..', '..bbbbbb...']
TREE = ['...ggg...', '.gggGgg..', 'ggGggggg.', '.ggggGggg', '..ggkgg..', '....k....', '....k....', '...kkk...']
MOON = ['..yyy..', '.yYy...', 'yYy....', 'yYy....', 'yYy....', '.yYy...', '..yyy..']
ANT = ['k...k...k..', '.k..k..k.k.', '..kkk.kkk.k', 'kkkKkkkKkkk', '..kkk.kkk..', '.k..k..k...', 'k...k...k..']


def _rose():
    """Round window: a gold fish in the middle, round it eight things that happened to the town."""
    N = 224; g = Glass(N, N, 'rose', 'diamond', ('1c2c6a', '24387e'), 400); c = N / 2; r = np.hypot(g.x + .5 - c, g.y + .5 - c); a = (np.degrees(np.arctan2(g.y + .5 - c, g.x + .5 - c)) + 360) % 360
    for k in range(32): g.put((r > 95) & (a >= k * 11.25) & (a < (k + 1) * 11.25), ('c93c33', 'f0b83a', '3a78c4', 'f8f0dc')[k % 4])
    for k in range(16): g.put((r > 30) & (r <= 95) & ((a + 11.25) % 360 >= k * 22.5) & ((a + 11.25) % 360 < (k + 1) * 22.5), ('a82429', '2a56a8')[k % 2])
    for k in range(8):
        t = math.radians(45 * k + 22.5); x, y = c + 80 * math.cos(t), c + 80 * math.sin(t); g.ell(x, y, 11, c='f0b83a').ell(x, y, 6, c='4a9a6a')
    I = ((MOTH, dict(a='e8a526', A='ffdf5a', b='5a3a22'), 3), (TRAIN, dict(s='c8ccd8', k='2a2430', K='2a2430', y='f0c02a', w='bfe0f0', r='c93c33'), 2), (SHIP, dict(k='6a4a2c', w='fbf6ea', b='8a5a34', o='f0c02a'), 3), (BANANA, dict(y='e8b01a', Y='ffe05a', g='4a8a3a'), 3), (ANT, dict(k='7a2a1a', K='c04a2a'), 3), (LILYS, dict(w='fffdf4', Y='f0a020', g='3a8a4a'), 3), (ICE, dict(w='dff2fa', W='bfe0f0', b='7fb0d8', a='ffffff'), 3), (BIRD, dict(a='3a4a8a', A='8aa8e0'), 3))
    for k, (s, p, z) in enumerate(I):
        t = math.radians(45 * k - 90); x, y = c + 62 * math.cos(t), c + 62 * math.sin(t); g.ell(x, y, 26, c='e8a526').ell(x, y, 22.5, c=('f8e8c0', 'dcecf4')[k % 2]); g.sprite(s, p, x - max(map(len, s)) * z / 2, y - len(s) * z / 2, z)
    g.ell(c, c, 33, c='e8a526').ell(c, c, 29, c='8a1a24').sprite(FISH, dict(a='e8a526', A='ffe98a', o='c0101a'), c - 22, c - 12, 4); return g.done('round')


def _g_font():
    g = Glass(96, 112, 'font', cols=('4a9aa8', '7ac0c8', '3a7a94', 'a8dcdc')); g.poly((26, 60), (70, 60), (62, 78), (34, 78), c='f0e8d8').rect(42, 78, 54, 98, 'd8ccb4').rect(32, 98, 64, 105, 'f0e8d8').rect(22, 54, 74, 60, 'e8a526').ell(48, 55, 20, 3.4, c='3a78c4')
    for k in range(17): x = 14 + (k % 6) * 13.6 + (k // 6) * 4; y = 14 + (k // 6) * 13; g.poly((x, y - 5), (x + 3.4, y + 2), (x, y + 5), (x - 3.4, y + 2), c=('fbfdff', 'c8ecf8')[k % 2])
    return g.done()


def _g_towers():
    g = Glass(96, 112, 'tow', cols=('f0b84a', 'f8dc90', 'd8902a', 'fbeec8')); g.rect(26, 62, 70, 104, 'fbf6ea').poly((24, 62), (72, 62), (48, 38), c='b83a2a').rect(42, 82, 54, 104, '6a3a22').ell(48, 70, 6, c='3a78c4')
    g.rect(8, 40, 26, 104, 'f0e6d0').poly((6, 40), (28, 40), (17, 12), c='b83a2a').ell(17, 52, 4.4, c='3a78c4').rect(12, 70, 22, 84, '3a78c4')
    g.rect(70, 74, 88, 104, 'f0e6d0').rect(72, 68, 76, 74, 'c8704e').rect(80, 64, 85, 74, 'c8704e').ell(79, 48, 7, 9, c='7ab0d4').rect(77, 44, 81, 48, 'fbf6ea').rect(77, 55, 81, 57, 'fbf6ea'); return g.done()


GLASS = {'font': _g_font, 'towers': _g_towers, 'ash': _g_ash, 'wedding': _g_wedding, 'lost': _g_lost, 'joseph': _g_joseph, 'birds': _g_birds, 'virgin': _g_virgin, 'rose': _rose,
         'fish': lambda: _icon('fish', FISH, dict(a='c8801a', A='ffd850', o='c0101a'), 5, ('2a56a8', '6aa0d8', '3a78c4')), 'moth': lambda: _icon('moth', MOTH, dict(a='e8a526', A='ffdf5a', b='5a3a22'), 6, ('3a8a5a', 'a8d8a0', '5aa870')),
         'train': lambda: _icon('train', TRAIN, dict(s='c8ccd8', k='2a2430', K='2a2430', y='f0c02a', w='bfe0f0', r='c93c33'), 3, ('d8782a', 'f8d8a0', 'f0a040')), 'ship': lambda: _icon('ship', SHIP, dict(k='6a4a2c', w='ffffff', b='8a5a34', o='f0c02a'), 5, ('2a7a7a', 'b0e0d8', '4aa0a0')),
         'ice': lambda: _icon('ice', ICE, dict(w='f4fcff', W='bfe0f0', b='7fb0d8', a='ffffff'), 5, ('7a3a8a', 'd8b0e0', 'a060b0')), 'banana': lambda: _icon('banana', BANANA, dict(y='e8b01a', Y='ffe05a', g='4a8a3a'), 5, ('a82429', 'f0b8a0', 'd05040')),
         'house': lambda: _icon('house', HOUSE, dict(r='b83a2a', w='fbf6ea', b='3a78c4', d='6a4a2c'), 5, ('2a56a8', 'c8e0f0', '3a78c4')), 'tree': lambda: _icon('tree', TREE, dict(g='3a8a3a', G='8ac45a', k='6a4a2c'), 6, ('d8a02a', 'fbeab0', 'f0c050')),
         'moon': lambda: _icon('moon', MOON, dict(y='e8c85a', Y='fff4c0'), 7, ('22387a', '5a78c0', '2a4a9a')), 'sun': lambda: _icon('sun', SUN, dict(a='f0902a', A='ffd850'), 6, ('a82429', 'f8c8a0', 'd8502a'))}


def light_patch(name):
    """What the sun makes of a window on the floor: the colours, no lead, soft at the rim."""
    a = GLASS[name]() if name not in _cache else _cache[name]; _cache[name] = a; im = Image.fromarray(a[..., :3]).resize((8, 12), Image.BOX).resize((32, 48), Image.BICUBIC); p = np.asarray(im).astype(float); y, x = np.mgrid[0:48, 0:32]; u, v = (x + .5) / 16 - 1, (y + .5) / 24 - 1
    m = p.mean(-1, keepdims=True); p = np.clip(m + (p - m) * 1.7 + 30, 0, 255); al = 150 * np.clip(1.25 - (np.abs(u) ** 3 + np.abs(v) ** 3) * 1.25, 0, 1); return np.dstack([p, al]).astype(np.uint8)


_cache = {}


def window(c, x, y, z, side, name, w, h, depth=0., extra='Tags:["mac_plaza_keep"],view_range:1.6f'):
    """A glowing stained glass picture before a wall opening; (x, y, z) = air cell before its lower left corner."""
    n = 'plaza_g_' + name
    if n not in _made and name not in _cache: _cache[name] = GLASS[name]()
    picture(c, x, y, z, side, n, _cache.get(name), w, h, .02, depth, None, extra + ',brightness:{sky:13,block:9}')


def sunlight(c, x, y, z, name, w=2., l=3.2, yaw=0):
    """The window's colours on the floor, middle at the free point (x, y, z)."""
    n = 'plaza_l_' + name
    if n not in _made: _tex(n + '_t', light_patch(name), 'item/'); _write(n, [rp.box((-16, 8, -16), (32, 8.02, 32), '#a', 'up', uv={'up': [0, 0, 16, 16]}, shade=False)], {'a': f'macondo:item/{n}_t'})
    c.item_display(x, y + .012, z, 'minecraft:paper', (w / 3, 1, l / 3), yaw, 0, 'fixed', '{"minecraft:item_model":"macondo:%s"}' % n, '{view_range:.8f,brightness:{sky:12,block:10}}')


# ------------------------------------------------------------------ the painted vault: one day of the world, from the sierra in the east to the sea in the west
N_VAULT = 14


def _sky(east):
    """Half of the vault, 896 x 224 pixels for 36 x 8.7 metres, unrolled; the crown is at the top, the horizon at the bottom."""
    W, H = 896, 224; y, x = np.mgrid[0:H, 0:W].astype(float); g = np.random.default_rng(31 + east); K = 3
    ramp = ['24407e', '3a66a4', '6a9cc8', 'a8cadc', 'e8dcc0', 'f2bc88', 'd8806a'] if east else ['24407e', '182c62', '121f4c', '141a44', '2a2050', '6a3058', 'c0583c']
    C = np.array([rgb(q) for q in ramp]); t = np.clip((y + 9 * pb.noise(x / 60, y / 26, 3)) / H * (len(C) - 1), 0, len(C) - 1.001); i = t.astype(int); f = np.round((t - i)[..., None] * 6) / 6; a = C[i] * (1 - f) + C[i + 1] * f
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W * K, H * K), Image.NEAREST); d = ImageDraw.Draw(im); P = lambda p: [(u * K, v * K) for u, v in p]
    ell = lambda u, v, r, c, q=None: d.ellipse(P([(u - r, v - (q or r)), (u + r, v + (q or r))]), fill='#' + c); poly = lambda p, c: d.polygon(P(p), fill='#' + c); line = lambda p, c, w=1.: d.line(P(p), fill='#' + c, width=max(1, int(w * K)))
    text = []
    def ridge(base, amp, f_, c, o): poly([(u, base - amp * (.42 + .3 * math.sin(u / f_ * 2.1 + o) + .2 * math.sin(u / f_ * 5.3 + o * 3) + .12 * abs(math.sin(u / f_ * 9 + o)))) for u in range(0, W + 6, 6)] + [(W, H), (0, H)], c)
    if east:
        for k in range(24): b = math.radians(k * 15); r1 = (62, 48)[k % 2]; poly([(640 + 36 * math.cos(b - .07), 104 + 36 * math.sin(b - .07)), (640 + r1 * math.cos(b), 104 + r1 * math.sin(b)), (640 + 36 * math.cos(b + .07), 104 + 36 * math.sin(b + .07))], ('f0b83a', 'f8dc7a')[k % 2])
        ell(640, 104, 32, 'c8862a'); ell(640, 104, 30, 'f6cc50'); ell(630, 97, 3, '7a4a1a', 4); ell(650, 97, 3, '7a4a1a', 4); line([(628, 114), (634, 119), (646, 119), (652, 114)], '7a4a1a', 1.6); line([(640, 99), (637, 108), (642, 108)], 'c8862a', 1.4)
        for u, v, s in ((90, 70, 1.2), (250, 44, 1.), (420, 84, 1.3), (530, 40, .8), (770, 62, 1.1), (860, 100, .8), (180, 112, .7)):
            for du, dv, r in ((-26, 4, 13), (-10, -3, 17), (10, -5, 15), (27, 4, 12), (0, 7, 20)): ell(u + du * s, v + dv * s + 2, r * s, 'c9a8a8', r * s * .6)
            for du, dv, r in ((-26, 4, 13), (-10, -3, 17), (10, -5, 15), (27, 4, 12), (0, 7, 18)): ell(u + du * s, v + dv * s, r * s, 'fbf0e0', r * s * .54)
        poly([(318, 92), (372, 84), (380, 91), (326, 100)], 'a82a3a'); line([(322, 95), (376, 87)], 'f0b83a', 1.6); [(ell(u, v - 11, 3, 'c08a62'), poly([(u - 4, v), (u + 4, v), (u + 3, v - 8), (u - 3, v - 8)], c)) for u, v, c in ((336, 92, '3a5a8a'), (350, 90, '6a3a6a'), (363, 88, '3a7a5a'))]      # a carpet with three passengers
        ridge(196, 74, 95, '8a86b4', 2.); ridge(206, 50, 60, '6a6c9c', 7.); ridge(214, 30, 44, '4a5a72', 12.); poly([(0, 212), (W, 208), (W, H), (0, H)], '8a7a4a')
        for k in range(20): u = 40 + k * 23.5; poly([(u - 6, 214), (u + 6, 214), (u + 6, 207), (u - 6, 207)], 'e8d0a0'); poly([(u - 8, 208), (u + 8, 208), (u, 199)], '9a6a34'); poly([(u - 1.4, 214), (u + 1.4, 214), (u + 1.4, 209), (u - 1.4, 209)], '3a2418')
        for u, c in ((560, 'b83a3a'), (590, '7a3a7a'), (618, 'e09a3a')): poly([(u - 13, 214), (u + 13, 214), (u, 194)], c); poly([(u - 4, 214), (u + 4, 214), (u, 194)], 'f0dca8'); line([(u, 194), (u, 186)], '4a3020', .8); poly([(u, 186), (u + 7, 188), (u, 191)], 'f0c04a')
        for u, h in ((680, 26), (704, 18), (820, 30), (850, 20)): line([(u, 214), (u, 214 - h * .5)], '3a2a1c', 2.4); ell(u, 214 - h * .7, h * .5, '3a5a34', h * .34); ell(u - 3, 214 - h * .76, h * .3, '5a7a44', h * .2)
    else:
        for _ in range(230): u, v = g.uniform(0, W), 150 * g.random() ** .8; r = float(g.choice([.5, .7, 1., 1.5], p=[.45, .3, .18, .07])); ell(u, v, r, ('dfe6ff', 'fff2c4', 'ffffff')[int(g.integers(3))])
        for u in range(0, W, 5): v = 60 + 26 * math.sin(u / 120.) + g.normal(0, 9); ell(u, v, float(g.uniform(.4, 1.)), 'aebbe8')
        ell(760, 62, 27, 'f4e8b8'); ell(749, 57, 25, '16244f'); ell(772, 57, 2, '8a7a4a', 2.4); line([(775, 72), (781, 70)], '8a7a4a', 1.4)
        def stars(pts, edges, name, at):
            for p, q in edges: line([pts[p], pts[q]], 'b8923a', .8)
            for k, (u, v) in enumerate(pts):
                r = 3.4 if k % 3 == 0 else 2.5; poly([(u, v - r * 1.7), (u + r * .45, v - r * .45), (u + r * 1.7, v), (u + r * .45, v + r * .45), (u, v + r * 1.7), (u - r * .45, v + r * .45), (u - r * 1.7, v), (u - r * .45, v - r * .45)], 'ffe48a')
            text.append((name, at))
        stars([(40, 92), (62, 78), (92, 72), (122, 82), (134, 96), (118, 108), (90, 112), (62, 104), (42, 74), (38, 114)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 0), (0, 8), (0, 9), (8, 9)], 'El Pescadito', 86)
        stars([(214, 60), (186, 34), (176, 66), (206, 74), (192, 96), (222, 76), (252, 96), (238, 72), (270, 60), (248, 32)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 0), (0, 5)], 'La Mariposa Amarilla', 222)
        stars([(330, 100), (330, 78), (352, 78), (352, 62), (376, 62), (376, 78), (420, 78), (430, 100), (346, 106), (384, 106), (416, 106), (412, 60)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 0), (6, 11)], 'El Tren de las Once', 381)
        stars([(500, 48), (548, 42), (574, 56), (526, 64), (500, 92), (526, 108), (574, 98)], [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (4, 5), (5, 6), (6, 2), (3, 5)], 'El Hielo (se derrite)', 527)
        stars([(640, 100), (652, 86), (668, 88), (672, 102), (660, 110), (650, 102), (658, 97)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)], 'La Cola de Cerdo', 666)
        stars([(828, 108), (828, 84), (844, 70), (862, 84), (862, 108), (845, 100)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)], 'La Casa', 846)
        ridge(206, 18, 90, '4a2850', 5.); poly([(0, 208), (330, 208), (330, H), (0, H)], '3a5a6a')
        for u in range(0, 330, 14): line([(u, 211 + u % 3), (u + 8, 211 + u % 3)], '8aa0a4', .9)
        poly([(90, 208), (150, 208), (142, 218), (98, 218)], '2a1a18'); [line([(u, 208), (u, 184)], '2a1a18', 1.2) for u in (106, 120, 136)]; [poly([(u, 204), (u, 187), (u + 9, 200)], 'd8a488') for u in (107, 121, 136)]
        poly([(330, 212), (W, 209), (W, H), (330, H)], '241628')
        for u in range(352, 560, 15): line([(u, 213), (u, 205)], '1a1220', 1.6); [line([(u, 205), (u + dx, 205 + dy)], '2c4a34', 1.4) for dx, dy in ((-8, -2), (8, -2), (-5, -7), (5, -7), (0, -9))]
        for k in range(7): u = 610 + k * 25; poly([(u, 212), (u + 22, 212), (u + 22, 201), (u, 201)], 'd8a02a'); [poly([(u + 3 + q * 6, 209), (u + 7 + q * 6, 209), (u + 7 + q * 6, 204), (u + 3 + q * 6, 204)], 'fff0a8') for q in range(3)]
        poly([(785, 212), (816, 212), (816, 203), (800, 203), (800, 197), (785, 197)], '8a2a24'); poly([(808, 203), (812, 203), (813, 193), (807, 193)], '1a1220'); [ell(808 - q * 13, 188 - q * 3.4, 4 + q * 1.5, ('d8b8a8', 'b898a0')[q % 2], 3 + q) for q in range(6)]
        for u in (586, 850): line([(u, 213), (u, 190)], '1a1220', 1.4); line([(u - 6, 192), (u + 6, 192)], '1a1220', 1.)
    a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(float); n = pb.noise(x / 14, y / 12, 5 + east); a += np.rint(n * 2)[..., None] * 3
    for s, u in text: m, up = word(s, 'BOD_BI.TTF', 14); ink(a, m, u - m.shape[1] // 2, 143 - up, 'e8c468')
    off = pb.noise(x / 9, y / 7, 44) + .3 * pb.noise(x / 2, y / 2, 2) > 1.24; a[off] = a[off] * .4 + 110
    return np.dstack([np.clip(a, 0, 255), np.full((H, W), 255)]).astype(np.uint8)


def vault(c, cy, r, z0, z1, extra):
    """Barrel vault of painted boards over x = .5, from z0 (south) to z1 (north), radius r round the height cy."""
    n = N_VAULT; h = n // 2; L = z0 - z1
    pts = [(r * math.cos(math.pi * i / n), cy + r * math.sin(math.pi * i / n)) for i in range(n + 1)]; img = {}
    for i in range(n):
        east = i < h; name = f'plaza_v{i}'
        if name not in _made:
            if east not in img: img[east] = _sky(east)
            k = i if east else n - 1 - i; east or 1 < k < 5 and es.picture(name, '小金鱼座　黄蝴蝶座　十一点火车座\n冰块座（会化）　猪尾巴座　家'); _tex(name + '_t', img[east][224 - 32 * (k + 1):224 - 32 * k], 'item/')          # strip k counts up from the horizon
            _write(name, [rp.box((-16, 8, -16), (32, 9, 32), '#a', 'down', uv={'down': [16, 16, 0, 0]}, shade=False)], {'a': f'macondo:item/{name}_t'})
        (x0, y0), (x1, y1) = (pts[i + 1], pts[i]) if east else (pts[i], pts[i + 1])                  # from the crown side down to the horizon side
        w = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(-(x1 - x0), 0.)); p = -math.degrees(math.atan2(y1 - y0, abs(x1 - x0)))
        c.item_display((x0 + x1) / 2 + .5, (y0 + y1) / 2, (z0 + z1) / 2, 'minecraft:paper', (L / 3, .05, (w + .03) / 3), a, p, 'fixed', '{"minecraft:item_model":"macondo:%s"}' % name, extra)


# ------------------------------------------------------------------ plaster saints and other fine models, built with the tools of props_b
Mt, NSM = pb.Mat, pb._smooth
HEADS = {'man': pb.FACES['man'], 'maid': pb.FACES['maid'],
         'old': (['ssSsssSss', 'sssssssss', 'swwssswws', 'sssssssss', 'sekssseks', 'srssNssrs', 'wssNNNssw', 'wwwwwwwww', 'wwwrrrwww', '.wwwwwww.', '..wWwWw..'], dict(s='e2b794', S='c68b68', w='e8e4dc', W='c9c4bc', N='c68b68', e='f8dfc6', k='34241f', r='a56b4d')),
         'youth': (['hhhhhhhhh', 'hhhhhhhhh', 'hsshhhssh', 'sbbsssbbs', 'sssssssss', 'skkssskks', 'sssSNssss', 'sssNNssss', 'sssrrrsss', '.sssssss.', '..SSSSS..'], dict(h='7a4a22', s='f0cda8', S='dca883', N='d09a74', b='5a3a22', k='34241f', r='c9807a'))}


def _plaque(m, name, line, y=.3, z=8.62):
    """The saint's name on an enamel plate, and under it what he is good for."""
    l = [(name, TIMES, 11, '8a2a20')] + ([(line, SLAB, 10)] if line else []); W, H = max(r[0].shape[1] for r in rows(l)[0]) + 10, rows(l, 3)[1] + 8; im = pb.canvas(W, H, 'e8d8b0', 255); im[0] = im[-1] = pb.rgba('8a5a2c'); im[:, 0] = im[:, -1] = pb.rgba('8a5a2c'); setting(im, l, 4, '4a2a1a', 3); k = min(.15, 12.4 / W); m.box((-W * k / 2, y, z - .3), (W * k / 2, y + H * k, z), pb.GOLDP, paint={'south': im})


def saint(name, zh, title, line, robe, mantle, head='man', hair='hair', veil=None, cope=False, attr=None):
    """Life-size plaster saint 1.75 m high on a round foot with his name. robe, mantle, hair: tone ramps of props_b."""
    es.picture(name, zh)
    if name in _made: return name
    m = pb.M(name); k = sum(map(ord, name)) % 9; R, C = pb._worn(Mt(robe, pb._cloth, .5), .66, k), pb._worn(Mt(mantle, pb._cloth, .6, .2), .66, k + 4); T = pb._worn(pb.GOLDP, .8, 5); SK = Mt('skin', NSM, .4, .5); HB = Mt(hair, pb._fur, .4)
    m.cyl((0, 0), 8.4, 0, 2.4, pb._worn(Mt('oak', pb._wood, .8), .8)); m.cyl((0, 0), 7.6, 2.4, 3.4, T); _plaque(m, title, line)
    m.cyl((0, 0), 5.4, 3.4, 12, R); m.cyl((0, 0), 4.7, 12, 21, R); m.box((-4.3, 20, -2.8), (4.3, 29.6, 2.8), R, grain='y').box((-5.2, 26.6, -2.3), (5.2, 29.8, 2.3), R)
    for x in (-3.4, -1.1, 1.3): m.box((x, 4, 4.9), (x + .8, 19 + x * .4, 5.5), Mt(robe, pb._cloth, .5, -.9), grain='y')                 # folds
    m.box((-4.6, 19.4, -3.1), (4.6, 20.6, 3.1), T, grain='x'); m.box((-5.5, 4.4, 4.6), (5.5, 5.6, 5.3), T, grain='x')
    m.box((-5.7, 5, -5.8), (5.7, 29, -2.7), C, grain='y'); m.box((3.6, 7, -3.2), (6.1, 28.6, 3.4), C, grain='y').box((-6.1, 7, -3.2), (-3.9, 28.6, 3), C, grain='y'); m.box((-5.8, 28.4, -3.4), (5.8, 30.2, 2.7), C)
    if cope: m.box((-1.9, 24.8, 2.7), (1.9, 27, 3.7), T).box((-6.2, 6.6, 3.2), (-3.4, 28, 4.), T, grain='y').box((3.4, 6.6, 3.2), (6.2, 28, 4.), T, grain='y')
    else:
        for q in range(4): m.box((4.7 - 2.2 * q, 13 + 1.9 * q, 3.2 + .3 * q), (6.6 - 2.2 * q, 21.4 + .8 * q, 4.6 + .25 * q), C, grain='y')
    m.box((-7, 20.8, -1.6), (-4.4, 28.6, 1.4), C, grain='y'); m.box((-6.8, 20.8, .6), (-4.6, 23.4, 6), R, ('x', -22.5, (0, 21.6, .6)), grain='z').box((-6.6, 23, 5.4), (-4.8, 25, 7.4), SK)
    m.box((4.4, 20.8, -1.4), (7, 28.4, 1.4), C, grain='y'); m.box((1.4, 22, 2.8), (6.6, 24.6, 4.6), R, grain='x').box((-.4, 22.4, 3), (1.6, 24.4, 4.8), SK)
    m.box((-1.6, 29.8, -1.4), (1.6, 31, 1.6), SK); f = pb.sprite(*HEADS[head]); m.box((-2.35, 30.6, -2.2), (2.35, 36, 2.3), SK, paint={'south': f, **({} if veil else {q: HB for q in ('north', 'up')})})
    if veil: V = pb._worn(Mt(veil, pb._cloth, .5), .7, 2); m.box((-3, 29, -2.8), (3, 36.6, 1.5), V, grain='y', faces='up north west east').box((-3.05, 35.6, -2.6), (3.05, 36.9, 2.5), V)
    elif head == 'old': m.box((-2.7, 31, -2.6), (2.7, 34.6, 1), HB, grain='y'); m.box((-1.7, 28.4, 1.3), (1.7, 32.2, 2.8), HB, grain='y')
    else: m.box((-2.7, 32.2, -2.6), (2.7, 36.7, 1.2), HB, grain='y'); m.box((-2.7, 29.4, -2.8), (2.7, 32.6, -.6), HB, grain='y')
    if head == 'man': m.box((-1.6, 29.4, 1.4), (1.6, 32.2, 2.8), HB, grain='y')
    m.sheet((-5.2, 29.4, -2.95), (5.2, 39.8, -2.95), pb._halo(21)); attr and attr(m, SK); m.done(.68); _made.add(name); return name


def _dog(m, SK):
    W = Mt('white', pb._fur, .4); m.box((6.4, 2.4, 1), (9.6, 7.4, 5.6), W, grain='y').box((6.8, 6.6, 3), (9.2, 9.6, 7), W).box((7.2, 6.8, 6.8), (8.8, 8.2, 8.6), W).box((7.6, 7.6, 8.4), (8.4, 8.3, 8.8), pb.EBONY).box((6.7, 9, 3), (7.4, 10.4, 4), pb.LEATHER).box((8.6, 9, 3), (9.3, 10.4, 4), pb.LEATHER).box((7.1, 5.4, 8.2), (9.4, 6.2, 9.6), Mt('oak', pb._wood))
    m.box((-6.1, 3.4, 6.2), (-5.4, 36, 6.9), Mt('oak', pb._wood, .7), grain='y').box((-6.6, 34, 6), (-4.9, 37, 7.2), pb.STRAW)


def _tower_(m, SK):
    S = Mt('plaster', pb._plaster, .7); m.box((-1, 16, 4.6), (4.4, 27, 8.6), S, grain='y').box((-1.6, 26, 4.1), (5, 28, 9.1), pb.PAINTR)
    for x in (-1.5, .4, 2.3, 4.1): m.box((x, 28, 4.2), (x + .9, 29.4, 9), pb.PAINTR)
    m.box((.9, 21, 8.4), (2.5, 24.4, 8.8), pb.EBONY).box((-.4, 17, 8.3), (1.4, 19, 8.82), pb.IRON); m.rod((-5.8, 14, 6.4), 'z', 0, 20, .7, pb.STEEL, grain='y')


def _grid(m, SK):
    for q in range(5): m.box((-3.2 + 1.7 * q, 5, 6), (-2.5 + 1.7 * q, 21, 6.7), pb.IRON, grain='y')
    for y in (5, 12.6, 20.4): m.box((-3.4, y, 5.9), (4.5, y + .8, 6.8), pb.IRON, grain='x')
    m.box((.2, 21, 6), (.9, 25, 6.7), pb.IRON, grain='y')


def _keys(m, SK):
    for x, T in ((-6.4, pb.GOLD), (-4.6, pb.SILVER)): m.box((x, 14, 6.6), (x + .8, 23.4, 7.3), T, grain='y').ring((x + .4, 25, 7), 1.6, .6, .7, T, axis='z').box((x + .8, 14.2, 6.6), (x + 2, 15, 7.3), T).box((x + .8, 16.2, 6.6), (x + 1.7, 17, 7.3), T)
    m.box((.2, 21, 4.4), (4.8, 27.4, 6.4), pb.CRIMSON, paint={'south': pb.tone('gold', np.array([[1, 1, 1, 1, 1], [1, 3, 4, 3, 1], [1, 4, 5, 4, 1], [1, 3, 4, 3, 1], [1, 3, 4, 3, 1], [1, 1, 1, 1, 1]]))})


def _eyes(m, SK):
    m.cyl((.8, 6.4), 3.4, 24.4, 25.2, pb.GOLD); [m.box((x, 25.2, 6), (x + 1.5, 26.7, 7.5), pb.WHITE, paint={'south': pb.sprite(['www', 'wbw', 'www'], dict(w='ffffff', b='2a56a8')), 'up': pb.sprite(['www', 'wbw', 'www'], dict(w='ffffff', b='2a56a8'))}) for x in (-1.2, 1.4)]
    m.box((-6.1, 20, 6.2), (-5.4, 33, 6.9), pb.LEATHER, grain='y'); L = pb.sprite(['..g..', '.gGg.', 'gGgGg', '.gGg.', 'gGgGg', '.gGg.', '..g..'], dict(g='316828', G='6fa53c')); m.sheet((-8, 27, 6.6), (-3.4, 36, 6.6), L).sheet((-5.7, 27, 4.4), (-5.7, 36, 8.8), L)


def _child(m, SK):
    m.box((-.6, 23, 4.4), (3.4, 29, 7.4), pb.WHITE, grain='y').box((.2, 29, 4.7), (2.7, 31.8, 7.2), SK, paint={'south': pb.sprite(['hhhhh', 'sssss', 'skssk', 'sssss', '.srs.'], dict(h='8a5a2a', s='f8dfc6', k='34241f', r='da8596'))}).box((.1, 31.2, 4.6), (2.8, 32.2, 7), Mt('straw', pb._fur, .4))
    m.box((-6.1, 12, 6.4), (-5.6, 30, 6.9), pb.GREEN, grain='y'); L = pb.sprite(LILYS[:6], dict(w='fafaf9', Y='efbd25', g='4c8731')); m.sheet((-8.4, 29, 6.6), (-3.2, 35, 6.6), L).sheet((-5.8, 29, 4), (-5.8, 35, 9.2), L)


def _wheel(m, SK):
    m.ring((3.2, 9, 6.6), 5.2, 1.1, 1.2, Mt('oak', pb._wood, .8), axis='z'); m.cyl((3.2, 9), 1.3, 5.8, 7.6, pb.IRON, axis='z')
    for q in range(4): m.box((2.8, 5, 6.2), (3.6, 13, 7), Mt('oak', pb._wood, .7), ('z', 45 * q, (3.2, 9, 6.6)))
    m.box((-6.2, 12, 6.2), (-5.4, 32, 6.7), pb.STEEL, grain='y').box((-7.2, 24.6, 6), (-4.4, 25.4, 6.9), pb.GOLD); m.box((-2.4, 36.6, -2.2), (2.4, 38, 2.2), pb.GOLDP)


def _birds_(m, SK):
    for x, y, z, T in ((-6.2, 25, 6.6, 'sky'), (5.2, 30.2, 0, 'red'), (1, 24.6, 4.6, 'straw'), (6.4, 3.4, 5, 'grey')): B = Mt(T, pb._feather, .3); m.box((x - .8, y, z - 1.4), (x + .8, y + 1.8, z + 1.2), B).box((x - .6, y + 1.5, z + .4), (x + .6, y + 2.9, z + 1.7), B).box((x - .2, y + 2, z + 1.7), (x + .2, y + 2.3, z + 2.4), pb.flat('e8a526')).box((x - .5, y + .6, z - 3), (x + .5, y + 1.1, z - 1.2), B)


SAINTS = {'roque': ('圣洛克与狗', 'S. ROQUE', 'con su perro', 'oak', 'green', 'man', 'hair', None, False, _dog), 'barbara': ('圣巴巴拉 防雷', 'STA. BÁRBARA', 'contra los rayos', 'crimson', 'white', 'maid', 'hair', 'yellow', False, _tower_), 'lorenzo': ('圣老楞佐 怕热', 'S. LORENZO', 'sufre del calor', 'white', 'crimson', 'youth', 'oak', None, True, _grid),
          'pedro': ('圣伯多禄 掌钥匙', 'S. PEDRO', 'el de las llaves', 'blue', 'yellow', 'old', 'white', None, False, _keys), 'lucia': ('圣路济亚 看着你', 'STA. LUCÍA', 'lo está mirando', 'green', 'red', 'maid', 'hair', 'white', False, _eyes), 'antonio': ('圣安多尼 寻失物', 'S. ANTONIO', 'objetos perdidos', 'leather', 'leather', 'youth', 'leather', None, False, _child),
          'catalina': ('圣加大利纳', 'STA. CATALINA', None, 'yellow', 'blue', 'maid', 'hair', 'red', False, _wheel), 'francisco': ('圣方济各 喂鸟', 'S. FRANCISCO', 'da maíz a los pájaros', 'rust', 'oak', 'man', 'hair', None, False, _birds_)}


def saints():
    for k, v in SAINTS.items(): saint('plaza_saint_' + k, *v)


def _once(f):
    """Each fine model is written the first time somebody asks for it."""
    def g():
        n = 'plaza_' + f.__name__[1:]
        if n not in _made: f(pb.M(n)); _made.add(n)
        return n
    return g


@_once
def _bell(m):
    """The great bell: 2.9 m high, with its inscription."""
    B = Mt(pb._hex('1c1810 34291a 544326 7a6233 a08546 c4aa66 e6d8a0'), pb._metal, .7); D = Mt(pb._hex('16211c 26382e 3a5446 527362 6f9380 95b3a0 c0d4c2'), NSM, .7)
    for r, a, b in ((23.6, 0, 2.6), (22.4, 2.6, 5), (20.4, 5, 8), (18.4, 8, 11.6), (16.8, 11.6, 16), (15.6, 16, 22), (14.8, 22, 29), (13.6, 29, 33), (11.6, 33, 35.4), (8, 35.4, 37)): m.cyl((0, 0), r, a, b, B if a > 0 else D, n=16)
    for r, y, h in ((23.9, 1.6, .8), (17.3, 11.4, .9), (17, 13, .5), (15.2, 26.6, .7), (15., 28.4, .5)): m.ring((0, y, 0), r + .5, 1.1, h, D, n=16)
    es.picture('plaza_bell', '叫醒活人，送走死人，\n吓跑鸽子，概不报时'); band = np.zeros((20, 320, 4), np.uint8)                     # two lines run round all sixteen sides
    for y, t in ((0, ('DESPIERTO A LOS VIVOS', 'DESPIDO A LOS MUERTOS')), (11, ('ESPANTO LAS PALOMAS', 'LA HORA NO LA DOY'))):
        for k, s in enumerate(t):
            q = word(s, SLABB, 11)[0]; x = 160 * k + 80 - q.shape[1] // 2
            for o, c in ((1, '1c1408'), (0, 'f6e6b0')): band[y + o:y + o + q.shape[0], x + o:x + o + q.shape[1]][q] = pb.rgba(c); band[y + 3 + o:y + 6 + o, 160 * k + 1 + o:160 * k + 4 + o] = pb.rgba(c)          # cast letters throw a shadow
    for q in range(16): j = m.n(); m.sheet((-3.13, 16.2, 15.72), (3.13, 22, 15.72), band[:, 20 * q:20 * q + 20], faces='south'); m.turn(j, 'y', 22.5 * q)
    m.cyl((0, 0), 15, -.4, 0, pb.EBONY, n=16); m.box((-1, -7, -1), (1, 4, 1), pb.IRON, grain='y'); m.cyl((0, 0), 3, -6.4, -2, pb.IRON); m.box((-6, 37, -1.6), (6, 38.2, 1.6), B)
    for x in (-4.6, 0, 4.6): m.box((x - 1.2, 37.6, -1.4), (x + 1.2, 41, 1.4), B, grain='y')
    m.done(1.12)


def _throne(m, red):
    G, V = pb.GOLDP, Mt('crimson' if red else 'pink', pb._cloth, .5) if red else Mt(pb._hex('1e0a2c 35144a 502070 6e3494 8d52b2 ae7ccc d2b0e4'), pb._cloth, .5)
    m.box((-10, 0, -9), (10, 2.6, 10), Mt('crimson', pb._plate, .9)).box((-10.4, 2, -9.2), (10.4, 3, 10.4), G); m.box((-8, 3, -7), (8, 9, 6.4), G, paint={'south': pb.tone('gold', np.array([[1] * 32] + [[1] + [3 + (abs(x - 15.5) + abs(y - 5) < 5) * 2 - (abs(x - 15.5) % 6 < 1) for x in range(30)] + [1] for y in range(10)] + [[1] * 32]))}).box((-7, 9, -6), (7, 11.6, 6), V)
    m.box((-7.6, 9, -8), (7.6, 36, -6), G, grain='y').box((-5.6, 11.4, -6.2), (5.6, 33, -5.3), V, grain='y')
    for x in (-3, 0, 3):
        for y in (16, 21, 26, 31): m.box((x - .4 + 1.5 * (y % 2 == 0) - .75, y, -5.4), (x + .4 + 1.5 * (y % 2 == 0) - .75, y + .8, -4.9), G)
    i = m.n(); m.box((6, 9, -6.6), (8.2, 16.6, 6.4), G, grain='z').box((5.6, 16.6, -6.8), (8.8, 18.4, 7), V, grain='z'); m.cyl((7.2, 7), 1.7, 3, 17.4, G); m.cyl((7.2, 7), 1.9, 17.4, 20, G); m.box((6.4, 34, -8.2), (9, 38, -5.8), G).box((6.9, 38, -7.7), (8.5, 40, -6.3), G); m.mirror(i)
    m.box((-5.4, 36, -7.8), (5.4, 38.4, -6.2), G).box((-3.4, 38.4, -7.6), (3.4, 40.6, -6.4), G).box((-1.4, 40.6, -7.5), (1.4, 44, -6.5), G); m.sheet((-4.4, 34, -5.7), (4.4, 41, -5.7), pb.sprite(CROWNS, dict(a='fdcf47', A='c93c33')), faces='south'); m.done(1.)


@_once
def _throne_red(m): _throne(m, True)
@_once
def _throne_blue(m): _throne(m, False)


@_once
def _pulpit(m):
    """Basket of a pulpit that hangs on a pillar, with its sounding board. Back at z = -8."""
    W, G = pb.WALNUT, pb.GOLDP
    for r, a, b in ((3, 0, 2.4), (5.4, 2.4, 5), (8.4, 5, 7)): m.cyl((0, 0), r, a, b, W)
    m.cyl((0, 0), 1.6, -2.4, 0, G); m.cyl((0, 0), 10.4, 7, 8.6, G); m.cyl((0, 0), 9.6, 8.6, 21, W, cap=False); m.cyl((0, 0), 10.6, 21, 23, G, cap=False); m.cyl((0, 0), 9.2, 8.6, 9.4, pb.CRIMSON)
    P = pb.tone('walnut', np.array([[5] * 12] + [[5] + [3] * 10 + [1]] * 18 + [[1] * 12])); S = pb.sprite(FISH, dict(a='c27a17', A='fdcf47', o='7f1624')); C_ = pb.sprite(CROSSP, dict(a='c27a17', A='fdcf47'))
    for q in range(-2, 3): j = m.n(); m.box((-3, 10.4, 9.4), (3, 19.6, 10), W, paint={'south': P}); m.sheet((-2.4, 13, 10.15), (2.4, 16.4 if q % 2 else 17, 10.15), S if q % 2 else C_, faces='south'); m.turn(j, 'y', 45 * q)
    m.cyl((0, 0), 11.4, 42, 43.4, G); m.cyl((0, 0), 10.6, 43.4, 45, W); m.cyl((0, 0), 6, 45, 46.4, W); m.box((-9, 7, -10.6), (9, 44, -9.6), W, grain='y'); m.box((-5, 21.6, 8.6), (5, 23.8, 13), pb.CRIMSON); m.box((-3.4, 23.4, 9), (3.4, 24.4, 12.6), pb.PAPER); m.done(1.)


@_once
def _dress(m):
    """Wedding dress on a dressmaker's figure, ten years in mothballs."""
    L = Mt(pb._hex('8f8674 b0a68f cabfa5 ddd4bd ebe4d2 f5f0e4 fffdf6'), pb._cloth, .5, .3); W = pb.WALNUT
    m.cyl((0, 0), 5, 0, 1, W); m.box((-.8, 1, -.8), (.8, 5, .8), W, grain='y')
    for k, (r, a, b) in enumerate(((10.4, 2, 5.4), (9.4, 5.4, 9), (8.2, 9, 12.6), (6.8, 12.6, 16), (5.2, 16, 19), (3.9, 19, 21.6))): m.cyl((0, 0), r, a, b, L, n=16 if r > 7 else 8); m.ring((0, a + .5, 0), r + .5, .9, 1., pb.WHITE, n=16) if k < 5 else None
    m.box((-7, 2.2, -17), (7, 3, -7), L, grain='z').box((-5, 3, -13), (5, 3.8, -6), L, grain='z')
    m.box((-3.4, 21.6, -2.2), (3.4, 30, 2.4), L, grain='y').box((-3.8, 21.2, -2.5), (3.8, 22.4, 2.7), Mt('pink', pb._cloth, .5)).box((-1, 21.4, 2.6), (1, 23, 3.6), Mt('pink', pb._cloth, .5))
    for s in (-1, 1): m.box((s * 3.2, 27.4, -1.8), (s * 6, 30.8, 2), L); m.box((s * 4.2, 19.6, -1), (s * 5.8, 27.6, 1.4), L, grain='y'); m.box((s * 4, 18.6, -1.2), (s * 6, 19.8, 1.6), pb.WHITE)
    m.box((-1.1, 30, -1.1), (1.1, 32.4, 1.1), W); m.cyl((0, 0), 1.7, 32.4, 33.6, W)
    v = pb.canvas(28, 60, 'f4f0e6', 0); yy, xx = np.mgrid[0:60, 0:28]; e = np.abs(xx - 13.5) < 6 + yy * .13; v[e] = pb.rgba('f6f2ea', 120); v[e & ((xx * 3 + yy * 5) % 23 == 0)] = pb.rgba('ffffff', 230); v[(pb.noise(xx / 4, yy / 4, 2) > .7) & e] = 0
    m.sheet((-7, 3, -4), (7, 34, -4), v); [m.box((x - .9, 33.4, z - .9), (x + .9, 34.8, z + .9), Mt(c, pb._cloth)) for x, z, c in ((-1.7, 1.2, 'pink'), (0, 1.8, 'white'), (1.7, 1.2, 'pink'), (-2, -.6, 'white'), (2, -.6, 'white'))]; m.done(.95)


def _bottle(m, x, z, h, r, c, y=0.):
    m.box((x - r, y, z - r), (x + r, y + h * .62, z + r), pb.flat(c, 175)); m.box((x - r * .42, y + h * .62, z - r * .42), (x + r * .42, y + h, z + r * .42), pb.flat(c, 205)); m.box((x - r * .3, y + h, z - r * .3), (x + r * .3, y + h + .5, z + r * .3), pb.PINE)


GLASSES = ('5f8f56', '7a4a22', '86b4c8', 'c8d8d4', 'a8b04a', '6a4a8a', '3f6a4a', '9a6a2c')


@_once
def _bottles_heap(m):
    """Forty empty bottles standing about."""
    g = np.random.default_rng(8); P = []
    while len(P) < 42:
        x, z, r = g.uniform(-13, 13), g.uniform(-7, 7), g.uniform(.9, 1.7)
        if all(math.hypot(x - a, z - b) > r + q + .3 for a, b, q in P): P.append((x, z, r)); _bottle(m, x, z, g.uniform(4.5, 8.5), r, GLASSES[int(g.integers(8))])
    m.done(1.)


@_once
def _bottles_row(m):
    """Three shelves of bottles, 2 blocks wide, to hang on a wall (back at z = -3)."""
    g = np.random.default_rng(9)
    for j in range(3):
        y = 11 * j; m.box((-16, y, -3), (16, y + 1, 3), pb.OAK, grain='x'); x = -15.
        while x < 14: r = g.uniform(.8, 1.5); _bottle(m, x + r, g.uniform(-1.4, 1), g.uniform(4.5, 8.4), r, GLASSES[int(g.integers(8))], y + 1); x += 2 * r + g.uniform(.25, 1.6)
    m.done(1.)


@_once
def _jaguar(m):
    """Skin of a jaguar, nailed to a wall. Back at z = 0."""
    H, W = 40, 30; im = pb.canvas(W, H); yy, xx = np.mgrid[0:H, 0:W]; u = np.abs(xx + .5 - W / 2)
    b = (u < 6.4 + 1.2 * np.sin(yy * .32)) & (yy > 8) & (yy < 33) | (u < 3.6) & (yy >= 1) & (yy <= 9) | (u < 13.6) & (np.abs(yy - 12 - (u - 6) * -.25) < 2.4) | (u < 12.6) & (np.abs(yy - 30 - (u - 6) * .4) < 2.5) | (u < 1.1) & (yy >= 33)
    n = pb.noise(xx / 5, yy / 5, 3); im[b] = pb.RAMP['straw'][np.clip(np.rint(3 + n), 1, 5).astype(int)][b]; s = pb.noise(xx / 1.25, yy / 1.25, 9); r = b & (s > .22) & (s < .62); im[r] = pb.rgba('2a1a10'); c = b & (s >= .62); im[c] = pb.rgba('a8702c')
    im[b & (u < 2.2) & (yy > 10) & (yy < 31) & (s < .1)] = pb.rgba('e8cf94'); im[4, [12, 17]] = pb.rgba('1a1010'); im[7, 14:16] = pb.rgba('1a1010'); m.box((-15, 0, 0), (15, 40, .5), pb.STRAW, faces='south', paint={'south': im}); m.done(1.)


@_once
def _antlers(m):
    """Deer antlers on a shield. Back at z = 0."""
    I = Mt('ivory', NSM, .5, -.6); m.box((-3, 0, 0), (3, 8, 1), pb.WALNUT).box((-2, 8, 0), (2, 9.6, 1), pb.WALNUT).box((-1.6, 3, 1), (1.6, 7, 2.6), I)
    i = m.n(); p = m.rod((1, 6, 2), 'z', -52, 7, 1.1, I); q = m.rod(p, 'z', -14, 7, .9, I); m.rod(p, 'z', 22, 4.6, .8, I); m.rod(q, 'z', 26, 4.4, .7, I); m.rod(q, 'z', -34, 4, .7, I); m.rod((2.6, 7.2, 2), 'z', 6, 3.4, .7, I); m.mirror(i); m.done(1.)


@_once
def _gunrack(m):
    """Four guns on a wall rack. Back at z = 0."""
    W = pb.WALNUT; m.box((-13, 0, 0), (13, 3, 3), W, grain='x').box((-13, 17, 0), (13, 19, 2.4), W, grain='x').box((-13, 0, 0), (-11.6, 24, 1), W, grain='y').box((11.6, 0, 0), (13, 24, 1), W, grain='y')
    for k, x in enumerate((-8.4, -2.8, 2.8, 8.4)): m.box((x - .9, 3, 1.4), (x + .9, 10, 2.8), pb.MAHOGANY if k % 2 else W, grain='y').box((x - .6, 9, 1.2), (x + .6, 14, 2.6), W, grain='y').box((x - .7, 13, 1.5), (x - .05, 28 - k % 3, 2.2), pb.IRON, grain='y').box((x + .05, 13, 1.5), (x + .7, 28 - k % 3, 2.2), pb.IRON, grain='y').box((x - .2, 8.6, 2.6), (x + .2, 10, 3.4), pb.BRASS)
    m.done(1.)


@_once
def _altar_gold(m):
    """Monstrance: a sun of gold with a small window."""
    G = pb.GOLD; m.cyl((0, 0), 4.6, 0, 1.4, G); m.cyl((0, 0), 2.4, 1.4, 3, G); m.box((-.9, 3, -.9), (.9, 11, .9), G, grain='y'); m.cyl((0, 0), 1.9, 6, 7.6, G)
    for q in range(12): m.box((-.5, 17, -.4), (.5, 26 if q % 2 else 24, .4), G, ('z', 30 * q, (0, 17, 0)), grain='y')
    m.cyl((0, 17), 4.6, -.9, .9, G, axis='z', n=16); m.cyl((0, 17), 3, -1.1, 1.1, pb.WHITE, axis='z', n=16); m.box((-.4, 26, -.3), (.4, 30, .3), G).box((-1.4, 27.4, -.3), (1.4, 28.2, .3), G); m.done(.62)


# ------------------------------------------------------------------ the walls of every room, no two alike.  part: 0 north wall, 1 east, 2 south, 3 west (chapels: 0 back, 1 and 2 sides)
GOLD2, CREAM = dict(a='a8803a', A='d8b45a'), 'e6dcc4'
RABBIT = ['.a.a......', '.a.a......', '.aaa......', 'aaaaaaaa..', '.aaaaaaaaa', '...aaaaaaa', '...a.a..aa', '..aa.aa...']
DEER = ['a.a.a.....', '.aaa......', '..aa......', '.aaa......', '..aaaaaaa.', '...aaaaaaa', '...aaaaaa.', '...a.a.a.a', '...a.a.a.a', '...a.a.a.a']
CATS = ['a.....a.', 'aa...aa.', 'aaaaaaa.', 'a.aaa.a.', 'aaaaaaa.', '.aaaaa.a', '.aaaaa.a', '.aaaaaaa', '.a.a.aa.']


def d_ash(w, p):
    w.lime(0, w.h, '6f6078', 4).panels(0, 1.05, '2c2230').rail(1.05, '8a8694').skirt('1c141e').pattern(CROSSP, dict(a='8a7c94', A='a89cb0'), 1.5, w.h - .8, 20, 15, wear=.7).band(KEYB, dict(a='a8a0b0'), w.h - .58).crown('2c2230', .13)
    w.runs(2, '3a3040').shade(.22)


def d_wedding(w, p):
    w.lime(0, w.h, 'e4c0b8', 4).pattern(ROSE, dict(p='d49a98', P='ecc4bc', r='b86a6c', R='9a4a52', g='a4ae86'), 1.35, w.h - 1, 18, 14, wear=.62).panels(0, 1.05, 'ece2d2', .75).rail(1.05, 'c89a3a').skirt('b8a890').band(SWAG, dict(p='b85a62', g='7c8a5a'), w.h - .8).crown('c89a3a', .13)
    w.damp(.35, '9a8a7a', .3).cracks(3).shade(.16)


def d_lost(w, p):
    w.lime(0, w.h, '56643e', 4).pattern(LAUREL[4:6], dict(a='7a8a52', A='94a468'), 1.4, w.h - .9, 14, 10, wear=.6).panels(0, 1.05, '3a2418').rail(1.05, '6a4426').skirt('20140c').band(KEYB, dict(a='c49a38'), w.h - .6).crown('3a2418', .13)
    if p: w.tally(.3, 2.9, 32, 'e8dfc4', .8)
    w.cracks(3, -30).shade(.22)


def d_joseph(w, p): w.lime(0, w.h, 'd8a868', 5).pattern(LILYS, dict(w='f4e8d0', Y='e8b43a', g='7a8a4a'), 1.4, w.h - 1, 18, 15, wear=.68).marble(0, 1.05, '7a4a30', 'b98a62', .75).rail(1.05, 'c89a3a').skirt('3a2014').band(DENT, dict(a='8a4a2a', A='b0703a'), w.h - .45).crown('8a4a2a', .13).flake(1, 1.6, 4, .3).shade(.18)


def d_birds(w, p):
    w.lime(0, w.h, 'a6cadc', 4); g = w.g
    for _ in range(3 if not p else 2):
        u, v = g.uniform(.5, w.n - .5), g.uniform(2.6, 5.2)
        for du, dv, r in ((-.45, 0, .26), (-.15, .12, .36), (.2, .1, .32), (.5, 0, .24)): m = np.hypot((w.u - u - du) / r, (w.v - v - dv) / (r * .62)) < 1; w.a[m] = [244, 244, 238]
    w.pattern(SWALLOW, dict(a='3a4458', A='7a5a5a'), 1.7, w.h - .5, 24, 15, wear=.8, x0=int(g.integers(3, 20))).panels(0, 1.05, 'e8e4da', .75).rail(1.05, '8a7458').skirt('a89c8a').shade(.12)


def d_virgin(w, p): w.lime(0, w.h, '223a74', 4).pattern(STAR, dict(a='c49a38', A='ffe08a'), 1.9, w.h - .2, 18, 13, wear=.9).lime(0, 1.2, '2f6c94', 5).pattern(FISH, dict(a='c8b24a', A='ecd87a', o='14101c'), .3, 1., 24, 9, wear=.9).band(WAVE, dict(a='9ad0dc', A='d4eef0'), 1.12, wear=1.1).skirt('16284e').crown('c49a38', .13).shade(.2)


def d_chancel(w, p):
    w.lime(0, w.h, 'e8dcbe', 4); q = w.rows(0, 2.9); f = np.sin(w.u * 9.5 + .5 * np.sin(w.v * 2)); t = np.rint(f * 2.4) / 2.4; w.a[q] = (rgb('9a2c2c') + t[..., None] * 24)[q]
    w.pattern(FLEUR, dict(a='c49a38', A='e8c86a'), .5, 2.3, 24, 14, wear=1.1).bar(0, .3, 'c49a38')
    for k in range(int(w.n * 1.3)): u = (k + .5) / 1.3; m = (w.v > 2.55) & (w.v < 2.55 + .42 * np.abs(np.sin((w.u - u + .385) * math.pi * 1.3))) & (np.abs(w.u - u) < .39); w.a[m] = rgb('b84038')
    w.rail(2.95, 'c49a38', .2, .1).pattern(STAR, dict(a='c8a860', A='e8d08a'), 3.6, 9.9, 26, 19, wear=.8).band(SCROLL, dict(a='8a3a2c', A='c49a38'), 10.2, wear=1.1).bar(10.05, 10.15, 'c49a38').bar(10.75, 10.9, 'c49a38').shade(.1)


def d_narthex(w, p): w.lime(0, w.h, 'ece4d2', 4).marble(0, 1.2, '8a5a48', 'c49a7e').rail(1.2, '6a2a24', .15).skirt('3a1814').band(SCROLL, dict(a='8a3a2c', A='b8683a'), w.h - .75).crown('8a3a2c', .16).damp(.3, '8a7a5a', .3).cracks(2).shade(.14)


def d_loft(w, p):
    w.lime(0, w.h, 'e8dcc0', 4).panels(0, 1.1, '4a2c1a').rail(1.1, '8a5a2c').band(NOTES, dict(a='8a7a64', k='2a2018'), 2.6, wear=1.2).band(NOTES, dict(a='8a7a64', k='2a2018'), 4., wear=1.2, x0=7).band(SWAG, dict(p='c49a38', g='a8803a'), 6.6)
    w.line([(.6, 3.9), (1.9, 4.8)], 'a83028', 2).line([(.6, 4.8), (1.9, 3.9)], 'a83028', 2); p != 2 and w.write(.6, 5.8, 'PROHIBIDO', 'a83028').write(.6, 5.15, 'DAR VUELTAS', 'a83028').says('此处不许转圈'); w.shade(.14)


def d_baptistery(w, p): w.lime(0, w.h, '9cc4c4', 5).tiles(0, 1.5, AZUL, dict(b='2f5fa8', w='eef2f0', y='e2b13c')).rail(1.5, '2a4a80').skirt('1e3460').pattern(SHELL, dict(a='cfe6e4', A='7fb0b4'), 2.1, 5.6, 24, 18, wear=.75).band(WAVE, dict(a='2f6ca0', A='8cc4d4'), 6.1, wear=1.2).crown('2a4a80', .14).shade(.12)


def d_stairs(w, p):
    """The builders have worked their sums out on the plaster."""
    c = '8a3a24'; w.lime(0, w.h, 'd8b476', 5).lime(0, 1.05, '7a5030', 4).rail(1.05, '4a2c18').skirt('2c1a10')
    if p in (0, 1):
        for u in np.arange(.5, w.n, .5): w.line([(u, 1.4), (u, 5.8)], 'b89058')
        for v in np.arange(1.5, 6, .5): w.line([(.3, v), (w.n - .3, v)], 'b89058')
    if p == 0: w.line([(1, 1.6), (1, 4), (2.2, 5.6), (3.4, 4), (3.4, 1.6), (1, 1.6)], c).oval(2.2, 3.7, .45, .45, c).line([(3.4, 1.6), (4.6, 1.6), (4.6, 5.6), (4., 5.6), (4., 1.6)], c).line([(4.3, 5.6), (4.3, 6.6)], c).line([(4.9, 1.6), (4.9, 5.6)], c).write(.5, 6., '¿ALTURA?', c).says('高？')
    elif p == 1: [w.write(u, v, a, c).write(6.8 - word(b)[0].shape[1] / 16, v, b, c) for u, v, a, b in ((3.15, 5.35, 'LADR.', '8000'), (4.2, 4.5, 'CAL', '300'), (4.2, 3.75, 'PLATA', '0'))]; w.line([(4.15, 3.4), (6.85, 3.4)], c).write(4.2, 2.65, 'ESPERAR', c).says('砖：八千　灰：三百桶　钱：0\n等于：再等等')
    elif p == 2: w.pattern(BELL, dict(a='a8703a', A='c49050'), 5.6, 6.6, 20, 14)
    else: w.write(.5, 4.9, 'HOY NO', c, 14, SLABB).write(.5, 3.9, 'SE TRABAJA', c, 14, SLABB).tally(.5, 3.2, 35, c).says('今日停工')
    w.cracks(2).shade(.15)


def d_ringer(w, p):
    w.lime(0, w.h, 'e2d6bc', 6).boards(0, 1.1, '5a4a34').rail(1.1, '4a3422'); g = w.g; k = '4a4038'
    if p == 0: w.write(1., 6.95, 'NO TIENDA ROPA', k).write(1., 6.25, 'EN ESTA CUERDA', k).says('钟绳勿晾衣')
    if p == 1: [w.stamp(CATS, dict(a=k), 10 + 22 * i, 30 + (i % 2) * 5) for i in range(4)]; w.tally(1, 4.4, 60, k)
    if p == 2: [w.stamp(BELL, dict(a=k, A='8a7c68'), x, 62) for x in (5, 19, 33, 74, 94)]; [w.write(x / 16, 3.2, t, k) for x, t in ((6.5, '1'), (20.5, '2'), (34.5, '3'), (73, 'DORMIR'))]; w.says('一，二，三，睡')
    if p == 3: w.tally(.4, 5.4, 105, k).stamp(MOON, dict(y=k, Y='8a7c68'), 80, 40)
    w.flake(2, 1.8, 6, .4).cracks(4).damp(.5).shade(.16)


def d_cannon(w, p): w.lime(0, w.h, 'dccfb4', 6).lime(0, .9, '8a7a62', 5).bar(.9, 1., '6a4a30').cracks(12, -60).flake(4, .4, 6, .5).soot((.2, w.n - .4, w.n - .4, .3)[p] if p != 1 else w.n, 2.6, 4.2, .62).runs(3, '3a3028').shade(.1)


def d_registers(w, p):
    w.lime(0, w.h, 'd4bc88', 5).panels(0, 1.05, '6a4426').rail(1.05, '4a2c18').skirt('2c1a10').band(LAUREL, dict(a='8a6a3a', A='b08c50', s='6a4a28'), 5.2, wear=.7)
    if p == 0: [w.write((12 + 17.6 * i - word(t, SLABB, 18)[0].shape[1] / 2) / 16, 4., t, '6a2a1c', 18, SLABB) for i, t in enumerate('AJAAAA')]; w.says('奥　何　奥　阿　奥　奥')
    w.runs(5, '7a5a30', .4).flake(1, 2, 4, .35).damp(.4, '7a6a3a', .3); p == 1 and w.write(.6, 4.45, '¡PIEDAD,', '6a2a1c').write(.6, 3.8, 'POLILLA!', '6a2a1c').says('蛾口留人'); w.shade(.2)


def d_sacristy(w, p): w.lime(0, w.h, 'e4d2a6', 5).pattern(FLEUR, dict(a='8a4a6a', A='b07a94'), 1.6, 5., 22, 16, wear=.7).panels(0, 1.1, '6a2c20').rail(1.1, 'b88a34').skirt('341408').band(SWAG, dict(p='a83a4a', g='6f7a4a'), 5.2).crown('6a2c20', .14).shade(.14)


def d_crypthall(w, p):
    w.lime(0, w.h, 'b4a894', 5).boards(0, 1.05, '3a2e28').rail(1.05, '241a16').skirt('1a1210').band(SKULL, dict(w='e8dfc8', k='3a302a'), 5.2, wear=.8, x0=3).band(KEYB, dict(a='6a5e50'), 4.6, wear=.8)
    if p == 1: [w.write(.6, v, t, '4a3a30') for v, t in ((3.8, 'AL BAJAR,'), (3.1, 'AGÁCHESE.'), (2.35, 'AL SUBIR,'), (1.75, 'COMO GUSTE'))]; w.says('下楼 请低头\n上楼 随意')
    w.damp(.7, '6a6a4e', .3).cracks(3).shade(.24)


def d_lastpriest(w, p):
    w.lime(0, w.h, 'b4ae90', 7).lime(0, 1.2, '6a7452', 6).bar(1.2, 1.3, '4a5238'); p == 1 and w.ghost(2.6, 2.4, 3.5, 4.2); w.flake(4, .3, 5.4, .55).runs(7, '4a4a34', .5).damp(1.7, '56603c', .5).cracks(7)
    if p == 3: w.write(.6, 4.05, 'SEÑOR,', '6a4a3a').write(.6, 3.4, 'MÁS PASITO', '6a4a3a').tally(.6, 2.75, 70, '6a5a48').says('主啊 小声点')
    w.shade(.24)


def d_parlour(w, p):
    """Rose paper from Italy, hung for visitors who did not come."""
    w.lime(0, 4, 'd6c09c', 5).stripes(1.15, 3.4, 'c8ac84', 2, 9).pattern(ROSE, dict(p='b88480', P='d0a698', r='9a5a58', R='7a3c40', g='8a8f68'), 1.25, 3.3, 18, 13, wear=.45).marble(0, 1.05, '6a4632', '9a7a5c').rail(1.05, '4a2c1c').skirt('2c1a12').band(SCROLL, dict(a='6f7f9a', A='93a2b4'), 3.42, wear=.6).crown('4a2c1c', .1)
    if p in (0, 3): w.ghost(1.1, 1.7, 2.1, 2.9, 14).ghost(5.2, 1.9, 5.9, 2.7, 12)
    w.flake(3, 1.2, 3.4, .5, 'c4b49a').runs(3, '7a6a4a').damp(.75, '5a6a42', .42).cracks(3).shade(.2)


def d_shot(w, p): w.lime(0, 4, 'e2cf94', 4).pattern(SPRIG, dict(a='c0563a', A='e8a04a', s='5a7a3c', l='7c9a50', L='5a7a3c'), 1.3, 3.2, 14, 13, wear=1.2).panels(0, 1.05, '3a5c42').rail(1.05, '7a3a26').skirt('20301f').band(DENT, dict(a='a8442e', A='c8684a'), 3.6, wear=1.2).crown('a8442e', .12).shade(.14)


def d_hunting(w, p):
    """He could not write, so he kept accounts in animals."""
    k = '43362c'; w.lime(0, 4, 'cdb792', 6).boards(0, 1.05, '5a3f28').rail(1.05, '3a2616').skirt('241710')
    if p == 1: [w.stamp(RABBIT, dict(a=k), 8 + 14 * (i % 7), 26 + 11 * (i // 7)) for i in range(17)]
    elif p == 2: [w.stamp(DEER, dict(a=k), 34 + 16 * i, 40) for i in range(4)]; w.tally(1.5, 1.6, 35, k)
    elif p == 3: w.line([(.6, 3.4), (2., 3.7), (3.4, 3.3), (5.2, 3.6)], 'a83a28', 2).line([(.6, 3.4), (1., 2.4), (3., 2.2), (5.2, 2.6), (5.2, 3.6)], 'a83a28', 2).write(1.2, 2.7, 'TODO MÍO', 'a83a28', 11, SLABB).says('都是我的')
    w.flake(1, 1.4, 3, .3).shade(.18)


def d_recluse(w, p):
    w.lime(0, 4, 'c0b29e', 6).lime(0, 1.05, '6a5a4c', 5).bar(1.05, 1.15, '4a3a2e').skirt('2a201a').stripes(1.15, 3.6, 'b0a08a', 3, 12, .6)
    if p == 0: w.ghost(1., 1.8, 1.9, 3.)
    if p == 1: w.ghost(4.3, 1.7, 5.3, 2.9)
    if p == 2:                                                                 # as far as her nails reach
        for i in range(34): u, v = w.g.uniform(4.2, 7.4), w.g.uniform(.6, 2.4); w.line([(u, v), (u + w.g.uniform(-.08, .08), v - w.g.uniform(.2, .55))], 'efe8d8', 1, .9)
        w.flake(4, .7, 1.7, .55, '9a7250')
    w.flake(2, 1.4, 3.4, .4).cracks(9).damp(.8, '5a6248', .4).runs(4).shade(.22)


def d_dining(w, p): w.lime(0, 4, 'd4d0a4', 6).pattern(LEAF, dict(a='6a9448', A='8fb25e', s='4a6a34'), 1.2, 3.8, 15, 13, wear=.8).pattern(ROSE, dict(p='c86a5a', P='e09a80', r='a03a3a', R='7a2030', g='6a9448'), 1.5, 3.6, 38, 21, wear=.8, x0=11).lime(0, 1.05, '56663a', 5).rail(1.05, '4a3a22').damp(1.5, '4a7034', .45).flake(3, .5, 3.4, .5).cracks(4).runs(3, '4a5a34').shade(.12)


def d_rabbits(w, p):
    w.lime(0, 4, 'e4d0a6', 6).tiles(0, 1., AZUL2, dict(b='b0603a', w='eadcc0', y='5a7a4a')).rail(1., '6a4426'); w.band(CARNATION[:6], dict(a='a8442e', A='c8684a', g='7a8a4a'), 3.3, wear=.6, x0=2)
    p == 3 and w.soot(2.4, 1.8, 2., .75); w.flake(1, 1.4, 3, .3).shade(.18)


def d_wash(w, p): w.lime(0, 4, 'bcd2cc', 5).tiles(0, 1.5, AZUL2, dict(b='3a7a8a', w='e8eeea', y='e2b13c')).rail(1.5, '2a5a68').band(WAVE, dict(a='4a8a98', A='8cc4c8'), 3.4, wear=1.2).pattern(FISH, dict(a='5a98a0', A='8cc0c0', o='2a4a50'), 1.9, 3.1, 26, 14, wear=.9).runs(2, '6a7a6a').shade(.14)


def d_office(w, p):
    """Half white, half the blue of the first decree; the painter has been told to go on by himself."""
    w.lime(0, 4, 'ebe7da', 4); e = (2.3, 2.3, 2.7, 2.3)[p] + .35 * np.sin(w.u * 2.1 + p) + w.noise(.3, .3, 6) * .16; m = w.v < (e if p != 1 else 9); w.a[m] = (rgb('3a6ea8') + np.rint(w.noise(.8, .12, 8) * 2)[..., None] * 7)[m]; r = (np.abs(w.v - e) < .05) & (p != 1); w.a[r] = rgb('6a98c8')
    if p != 1:
        for _ in range(7): x, l = int(w.g.integers(2, w.X - 2)), int(w.g.integers(4, 12)); y = int(w.Y - 2.3 * 16); w.a[y:y + l, x] = rgb('2a5a94')
    w.panels(0, 1.05, '24487a').rail(1.05, 'e6e0cc').skirt('16305a').band(CROWNS, dict(a='c49a38', A='e0bc5a'), 3.45, wear=1.2, x0=2); p == 2 and w.write(.6, 1.86, 'EL PUEBLO ENTERO,', 'efe9d8').write(.6, 1.25, 'DE AZUL', 'efe9d8').says('全镇 一律 蓝'); w.shade(.13)


def d_mhall(w, p): w.lime(0, 4, 'ece6d6', 4).tiles(0, 1.5, AZUL, dict(b='3a78b8', w='f0f2ec', y='d8a83a')).rail(1.5, '2a6a72').band(SWAG, dict(p='3a78b8', g='4a8a84'), 3.45, wear=1.2).shade(.12)


def d_mparlour(w, p): w.lime(0, 4, 'a4c4cc', 4).stripes(1.15, 3.4, 'b8d4d8', 3, 10).pattern(URN, dict(p='c86a6a', P='e89a90', g='5a8a5a', u='f0ead8', U='fffdf4'), 1.4, 3.2, 28, 20, brick=False, wear=1.2, x0=9).panels(0, 1.05, 'f0ebde', .8).rail(1.05, 'c89a3a').skirt('c4bca8').band(SCROLL, dict(a='2f5f8a', A='5a8ab0'), 3.4, wear=1.2).crown('c89a3a', .1).shade(.12)


def d_mshop(w, p): w.lime(0, 4, 'f0d6cc', 4).pattern(CARNATION, dict(a='c8485a', A='ec8a90', g='6a9a5a'), 1.25, 3.3, 16, 14, wear=1.2).panels(0, 1.05, 'f4eee2', .8).rail(1.05, 'a86a6a').skirt('ccbfae').band(SWAG, dict(p='c8485a', g='6a9a5a'), 3.45, wear=1.2).shade(.12)


def d_mporch(w, p): w.lime(0, 4, 'f0eadc', 4).lime(0, 1.3, '3a7ab0', 5).bar(1.3, 1.42, '2a6a72').mould(1.3, 1.42, .06).skirt('24507a').band(WAVE, dict(a='3a7ab0', A='7ab0d0'), 1.5, wear=1.2).pattern(URN, dict(p='c8485a', P='ec8a90', g='5a8a4a', u='b0603a', U='d08a5a'), 2.2, 3.2, 64, 20, brick=False, wear=1.2, x0=20).band(SWAG, dict(p='c8485a', g='5a8a4a'), 3.5, wear=1.2).shade(.08)


def d_mdining(w, p): w.lime(0, 4, 'eee2c2', 4).tiles(0, 1.5, AZUL2, dict(b='2f6a9a', w='f0f2ec', y='d8a83a')).rail(1.5, '2a6a72').pattern(BANANA, dict(y='d0a43a', Y='ecc85a', g='7a9a4a'), 1.9, 3.3, 24, 15, wear=1.2).band(LAUREL, dict(a='5a8a6a', A='7aaa84', s='4a6a4a'), 3.45, wear=1.2).shade(.12)


def d_mkitchen(w, p): w.lime(0, 4, 'eee4cc', 5).tiles(0, 1.5, AZUL2, dict(b='b8623a', w='f0e6d0', y='4a8a84')).rail(1.5, '6a4426'); p == 1 and w.soot(2.5, 2.4, 2.4, .5); w.pattern(CARNATION, dict(a='b8623a', A='d88a5a', g='7a8a4a'), 2.9, 3.9, 20, 14, wear=.8).shade(.12)


def d_mparents(w, p): w.lime(0, 4, 'c8ceb8', 4).pattern(FLEUR, dict(a='8a9a84', A='a4b29a'), 1.3, 3.3, 18, 13, wear=1.2).panels(0, 1.05, '2c4260', .8).rail(1.05, 'c89a3a').skirt('182438').band(KEYB, dict(a='2c4260'), 3.45, wear=1.2).crown('2c4260', .1).shade(.15)


def d_muphall(w, p): w.lime(0, 4, 'ece6d6', 4).stripes(1.15, 3.7, '8ab4c4', 2, 8).panels(0, 1.05, '4a8a98', .8).rail(1.05, '2a6a72').skirt('245058').crown('2a6a72', .12); p == 0 and w.ghost(3., 1.9, 3.8, 3.); w.shade(.13)


def d_mseven(w, p): w.lime(0, 4, 'c0d8de', 4).pattern(ROSE, dict(p='e0a0a4', P='f4ccc8', r='c86a74', R='a84a58', g='8aae84'), 1.3, 3.3, 20, 14, wear=1.2).panels(0, 1.05, 'f2ede2', .9).rail(1.05, '3a8a92').skirt('c8c0b0').band(SWAG, dict(p='c86a74', g='6a9a7a'), 3.45, wear=1.2); p == 0 and [w.line([(2.3, 1.3 + .13 * k), (2.75, 1.3 + .13 * k)], c, 1) for k, c in enumerate(('d86a8a', 'e08a3a', '6aa04a', '4a8ac0', 'a05ab0', 'd8b03a', 'b8322a'))] + [w.line([(2.25, 1.2), (2.25, 2.9)], '8a7a6a').card(1.1, 2.8, 2.62, .62).write(1.3, 2.89, 'CRECEN', '5a4a54').says('长高')]; w.shade(.12)


def d_nconsult(w, p):
    k = '5a3a30'; w.lime(0, 4, 'dcd2b4', 6).lime(0, 1.05, '4a6a50', 5).rail(1.05, '3a2a1a').skirt('1e2c20')
    if p == 1: w.oval(3.6, 2.5, .28, .34, k).line([(3.6, 2.15), (3.6, 1.3)], k).line([(3.1, 1.9), (4.1, 1.9)], k).line([(3.3, 1.75), (3.9, 1.75)], k).write(4.3, 2.45, 'REMEDIO', k).write(5., 1.3, 'FUSIL', k).line([(5.2, 2.2), (5.8, 1.9)], 'a83028', 2).says('药　枪')
    w.runs(3).flake(2, 1.2, 3.4, .4).cracks(4).damp(.4); p == 2 and [w.write(.2, v, t, k) for v, t in ((3.4, 'SANTO REMEDIO'), (2.65, 'SIGUE'), (2.05, 'IGUAL'))] and w.says('药到 病照旧'); w.shade(.18)


def d_nback(w, p):
    c = 'e8dcc0'; w.lime(0, 4, 'a88468', 6).lime(0, 1.05, '7a2c24', 5).rail(1.05, '3a1c14').skirt('240e0a')
    if p == 1: w.oval(3.4, 2.7, .6, .5, c).line([(1., 1.6), (1.9, 2.2), (2.6, 2.4)], c, 1).line([(2.4, 2.6), (2.7, 2.4), (2.4, 2.2)], c).line([(5.8, 1.6), (5., 2.2), (4.2, 2.5)], c).line([(4.4, 2.7), (4.1, 2.5), (4.4, 2.3)], c).write(3.12, 2.42, 'M', c, 16, SLABB).write(.3, 3.4, 'PRIMERO', c).write(.3, 2.8, 'CURAR', c).write(4.3, 3.4, 'DESPUÉS', c).write(4.3, 2.8, 'COBRAR', c).says('镇：先救人，后付钱')
    if p == 3: w.tally(1., 3., 30, c)
    w.flake(2, 1.4, 3.4, .4).cracks(3).damp(.5, '4a3a2a'); p == 2 and w.write(.6, 3.2, 'AZÚCAR PURA', c).says('糖是真的'); w.shade(.2)


# ------------------------------------------------------------------ single pictures
def portraits():
    """Sixteen brothers in two rows: other hair, other skin, the same eyes, the same cross."""
    a = np.zeros((48, 112, 4), np.uint8); g = np.random.default_rng(17)
    for k in range(16): a[24 * (k // 8):24 * (k // 8) + 24, 14 * (k % 8):14 * (k % 8) + 14] = _brother(g)[1:25, 1:15]
    return a


def _brother(g):
    im = np.zeros((26, 16, 4), np.uint8); im[..., 3] = 0; p = im[2:24, 2:14]; p[..., 3] = 255; p[..., :3] = [150, 116, 66]; p[1:-1, 1:-1, :3] = [(74, 62, 50), (92, 84, 70), (62, 70, 66)][int(g.integers(3))]
    sk = np.array([(222, 178, 138), (190, 134, 92), (146, 96, 62), (108, 70, 46), (232, 196, 160)][int(g.integers(5))]); hair = np.array([(30, 22, 18), (74, 44, 26), (150, 104, 50), (24, 24, 30), (116, 52, 30)][int(g.integers(5))]); coat = [(214, 204, 180), (60, 74, 96), (120, 60, 44), (70, 84, 58), (40, 36, 40)][int(g.integers(5))]
    p[16:21, 1:11, :3] = coat; p[15:17, 4:8, :3] = sk * .85; p[6:15, 3:9, :3] = sk; p[3:5, 3:9, :3] = hair; p[4:9, 2, :3] = hair; p[4:9, 9, :3] = hair; p[10, 4, :3] = p[10, 7, :3] = (26, 20, 18); p[13, 5:7, :3] = sk * .6
    if g.random() < .5: p[12, 4:8, :3] = hair
    if g.random() < .3: p[2:4, 3:9, :3] = (186, 150, 84); p[4, 1:11, :3] = (160, 124, 66)
    p[6:10, 5:7, :3] = p[7, 4:8, :3] = (104, 102, 112); p[5, 3:9, :3] = sk; return im


BOARDS = {'捐款芳名': (('DONANTES',), (('CRESPI', 'el órgano'), ('ÚRSULA', 'plata de dulces'), ('BUENDÍA', 'un santo pesado'), ('CORREGIDOR', 'azul, tres tarros'), ('EJÉRCITO', 'un cañonazo'))),
          '尚缺': (('AÚN FALTA',), (('UNA TORRE',), ('LA ESCALERA', 'del púlpito'), ('UN OBISPO',), ('8000 LADRILLOS',), ('RELOJ', 'no hace falta'), ('PACIENCIA', 'la que haya'))),
          '墓位价目': (('PRECIO DE', 'LAS TUMBAS'), (('A LA PARED', 'un cerdo'), ('EN EL PASILLO', 'dos gallinas'), ('CON EL OBISPO', 'a convenir'), ('LOS VIVOS', 'mitad de precio')))}


def placard(title, lines, w, h, paper='e8dcbc', col='3a2a20', head='8a2a20'):
    """Lettered board, 48 pixels a block; title and lines say in Chinese what it means, BOARDS how it is painted."""
    W, H = int(w * 48), int(h * 48); y, x = np.mgrid[0:H, 0:W]; a = rgb(paper) + np.rint(pb.noise(x / 25, y / 19, len(title)) * 2.2)[..., None] * 4; T, L = BOARDS[title]
    y = setting(a, [(t, SLABB, 13) for t in T], 9, head) + 3; a[y:y + 2, 10:-10] = rgb(head); a[y + 3, 10:-10] = rgb(head); y += 8; G = [[(s, TIMES, 10), *map(small, t)] for s, *t in L]; free = H - 10 - y - rows(sum(G, []), 3)[1]
    setting(a, [r for i, g in enumerate(G) for r in ([free // (len(G) - 1)] if i else []) + g], y, col, 3)
    return said(title + '\n' + '　'.join(' '.join(l.split()) for l in lines), np.dstack([np.clip(a, 0, 255), np.full((H, W), 255)]).astype(np.uint8))


def stations():
    """Seven small scenes of the same walk, brown on cream."""
    out = []
    for k in range(7):
        s = Scene(32, 32, ['e8d8b0', 'd8c090'], 'a88850', .72); s.line((2, 23 - k * .5), (30, 22 - k * 1.5), c='7a5a34', w=1); x = 8 + k * 2.2; y = 24 - k * .7; s.who(x, y, 15, '8a3a2a', '5a3a24', arms=(40, -20)); s.line((x - 5, y - 13), (x + 6, y - 3), c='4a2c18', w=1.6).line((x - 4.4, y - 5), (x + 1, y - 12), c='4a2c18', w=1.6)
        if k > 4: s.poly((22, 22), (32, 14), (32, 32), (18, 32), c='8a6a3c')
        out.append(s.done(key='st%d' % k, colours=16))
    return out


def d_bones(w, p):
    """Stacked neatly by somebody with time: skulls, thigh bones, skulls."""
    w.lime(0, w.h, '3a3028', 5); g = w.g; y = 1; k = p
    while y < w.Y - 5:
        if k % 3 == 0:
            for x in range(1 + (k % 2) * 4, w.X - 6, 8): d = g.uniform(-16, 10); w.stamp(SKULL, dict(w='%02x%02x%02x' % tuple(int(v) for v in np.array([206, 192, 160]) + d), k='2a201a'), x, y)
            y += 8
        else:
            for x in range((k % 2) * 3, w.X - 4, 6): c = '%02x%02x%02x' % tuple(int(v) for v in np.array([192, 174, 138]) + g.uniform(-18, 14)); w.stamp(['.a.a.', 'aaaaa', 'aaAaa', '.aaa.'], dict(a=c, A='7a6448'), x, y)
            y += 5
        k += 1
    w.shade(.3)


@_once
def _tomb(m):
    """The bishop in marble, 2.6 m long, his head to the north; he has never lain here."""
    P, G = Mt('plaster', pb._plaster, .8), pb.GOLDP; m.box((-11, 0, -21), (11, 3, 21), P).box((-9.6, 3, -19.6), (9.6, 11, 19.6), P).box((-11, 11, -21), (11, 13.4, 21), P)
    sh = pb.sprite(LILYS, dict(w='f5f0e6', Y='d6cec5', g='a1979b'))
    for q in (-1, 1): m.sheet((q * 9.75, 4, -5.5), (q * 9.75, 11, 5.5), sh, faces='east' if q > 0 else 'west'); [m.box((q * 9.4, 4, z - .5), (q * 10.2, 10.4, z + .5), P) for z in (-15, -8.6, 8.6, 15)]
    m.box((-5, 13.4, -18), (5, 15.4, -10), pb.LINEN).box((-4.4, 13.4, -10), (4.4, 16.6, 15), P, grain='z').box((-5.4, 13.4, -9), (5.4, 15.6, 12), Mt('crimson', pb._cloth, .5), grain='z').box((-1, 15.4, -9), (1, 17, 12), G, grain='z')
    m.box((-2.2, 15.2, -15.4), (2.2, 18.6, -10.6), P, paint={'up': pb.sprite(['sssss', 'skssk', 'sssss', 'ssNss', 'smmms'], dict(s='f0e8da', k='8a7e80', N='cfc4b8', m='a89a94'))}).box((-2.8, 15.2, -20), (2.8, 18.4, -15.2), P).box((-.5, 18.2, -20), (.5, 18.8, -15.2), G, grain='z')
    m.box((-1.8, 16.4, -4), (1.8, 18, -1), P); m.box((6.4, 13.4, -16), (7.4, 14.4, 14), G, grain='z'); m.ring((6.9, 14, -18), 2.4, .8, .9, G)
    m.box((-3.4, 15, 14.4), (3.4, 18, 16.4), P)
    m.done(1.)


WAYS = {'南': ('SUR', 'la otra orilla', 'luego, la ciénaga'), '北': ('NORTE', 'un barco en el monte', 'luego, un mar gris'), '西': ('OESTE', 'el tren, el banano', 'luego, la lluvia'), '东': ('ESTE', 'la casa Buendía', 'y por donde vinimos')}


def compass(lines):
    """Enamel plate, 3 x 1 blocks, 48 pixels a block; lines say in Chinese what one sees from here, WAYS how it is written."""
    a = np.zeros((48, 144, 4), np.uint8); a[..., :3] = [34, 62, 104]; a[..., 3] = 255; a[2:-2, 2:-2, :3] = [238, 234, 220]; a[3:-3, 3:-3, :3] = [34, 62, 104]; t, *l = WAYS[lines[0][0]]
    setting(a, [(t, SLABB, 14, None, 2), *((s, SLAB, 10) for s in l)], 6, 'eeeadc'); w = word(t, SLABB, 14, 2)[0].shape[1] // 2 + 6
    for s in (-1, 1): a[11:13, 72 + s * w:72 + s * 58:s, :3] = [238, 234, 220]
    for x, y in ((6, 6), (137, 6), (6, 41), (137, 41)): a[y:y + 2, x - (x > 9):x + 2 - (x > 9), :3] = [150, 120, 80]
    a[36:44, 128:138, :3] = np.where(pb.noise(*np.meshgrid(np.arange(10) / 3, np.arange(8) / 3))[..., None] > .1, [120, 72, 40], a[36:44, 128:138, :3]); return said('\n'.join(lines), a)


# ------------------------------------------------------------------ what the carnival left on the ground
def _clown(m, a, b):
    A_, B = Mt(a, pb._cloth, .5), Mt(b, pb._cloth, .5); i = m.n()
    for k, (r, y0, y1) in enumerate(((4.4, 0, 2.4), (3.7, 2.4, 4.8), (3., 4.8, 7.2), (2.3, 7.2, 9.4), (1.6, 9.4, 11.6), (1., 11.6, 13.4))): m.cyl((0, 0), r, y0, y1, A_ if k % 2 else B)
    m.box((-1.4, 13, -1.4), (1.4, 15.6, 1.4), pb.WHITE); [m.box((-.8, y, r - .2), (.8, y + 1.5, r + .8), pb.WHITE) for y, r in ((3, 3.9), (7.6, 2.4))]; m.turn(i, 'z', 78, (0, 4, 0)); m.shift(i, 2, .6, 0)
    for q in range(12): t = math.radians(30 * q); m.box((-11 + 4 * math.cos(t) - 1.3, 0, 2 + 4 * math.sin(t) - 1.3), (-11 + 4 * math.cos(t) + 1.3, 1.6 + q % 2 * .5, 2 + 4 * math.sin(t) + 1.3), pb.WHITE if q % 2 else A_)
    m.box((5, 0, 7), (7, 2, 9), pb.RED); m.box((-3, 0, 8), (5, 2.2, 11), Mt(b, pb._leather, .8), ('y', 24, (0, 0, 9))).box((2.2, 0, 7.4), (5.4, 3.2, 11.4), Mt(b, pb._leather, .8), ('y', 24, (0, 0, 9))); m.done(.85)


@_once
def _clown_a(m): _clown(m, 'red', 'yellow')
@_once
def _clown_b(m): _clown(m, 'blue', 'orange')
@_once
def _clown_c(m): _clown(m, 'green', 'pink')


@_once
def _columbine(m):
    """Half mask with a feather on a crumpled skirt of net."""
    f = pb.sprite(['..WWW.......WWW..', '.WwwwWW...WWwwwW.', 'WwwggwwWWWwwggwwW', 'Wwgkkkgwwwgkkkgww', 'WwgkkkgwpwgkkkgwW', '.WwggwwwwwwwggwW.', '..WWWWww.wwWWWW..', '......Ww.wW......'], dict(W='c9a24a', w='fbf6ea', g='e8c24a', k='14101a', p='d86a8a'))
    m.sheet((-6, 2.2, 0), (6, 8, 0), f, ('x', -62, (0, 2.2, 0))); P = pb._worn(Mt('pink', pb._cloth, .5), .7)
    for k, (x, z, r) in enumerate(((0, -4, 6), (5, 1, 4.4), (-5, 2, 4.8), (1, 4, 4))): m.cyl((x, z), r, 0, 1.2 + .3 * k, P if k % 2 else pb.WHITE)
    m.box((5.4, 2, -3), (6.4, 3, 9), pb.WHITE, ('y', 30, (6, 0, 0)), grain='z').box((6.4, 2.1, -2), (7.8, 2.8, 8), Mt('pink', pb._feather, .3), ('y', 30, (6, 0, 0)), grain='z'); m.box((-8, 0, 6), (-7, 1, 14), pb.GREEN, grain='z').box((-9, .4, 13), (-6, 2.4, 16), pb.RED); m.done(.85)


def king(red):
    """A king of the pack, painted on a board to be worn; the same upside down."""
    W, H = 44, 64; im = pb.canvas(W, H, 'f4ecd6', 255); c, o = ('b8322a', '2a4a8a') if red else ('23232d', 'b8322a'); im[1:-1, [1, W - 2]] = pb.rgba('8a6a3a'); im[[1, H - 2], 1:-1] = pb.rgba('8a6a3a'); im[7:-7, [8, W - 9]] = pb.rgba(c); im[[7, H - 8], 8:-8] = pb.rgba(c)
    S = pb.sprite(['.r.r.', 'rrrrr', 'rrrrr', '.rrr.', '..r..'] if red else ['..r..', '.rrr.', 'rrrrr', 'r.r.r', '..r..'], dict(r=c)); K = pb.sprite(['r.r', 'r.r', 'rr.', 'r.r', 'r.r'], dict(r=c)); pb.paste(im, K, 3, 3); pb.paste(im, S, 3, 10)
    p = pb.sprite(['......g..g..g..g......', '......ggggggggggg.....', '......gRgbgRgbgRg.....', '......ggggggggggg.....', '.....hhsssssssssh.....', '.....hhskksskksshh....', '.....hhssssNsssshh....', '.....hhbbbsssbbbhh....', '......hbbbbmbbbbh.....', '.......bbbbbbbbb......', '..ooooo.bbbbbbb.ooooo.', '.oogogoo.bbbbb.oogogoo', 'oogoogooocbbbcoogoogoo', 'ooccooccogcbcgoccooccg', 'occggccoggcccggoccggcg', 'cccccccgg.ccc.ggcccccg', 'ooooooggcccccccggooooo', 'ccgccgoccgggggccogccgc', 'ooogooocgcccccgcoooogo', 'cccccccgccgggccgcccccg', 'oogoogocgcgRgcgcoogoog'], dict(g='e0a82e', R='b8322a', b='7a4a26', h='5a3420', s='ecc4a2', k='21161a', N='c68b68', m='a83a3a', o=o, c=c))
    pb.paste(im, p, 11, 11); im[H // 2:] = im[:H // 2][::-1, ::-1]; im[H // 2] = pb.rgba(c); return im


def _king(m, red, up):
    im = king(red); B = Mt('paper', pb._flatcloth, .5)
    if up: m.box((-7, 0, 0), (7, 20.4, .8), B, ('x', -14, (0, 0, 0)), paint={'south': im, 'north': im}); m.box((-6.4, 0, -6), (6.4, 19, -5.3), B, ('x', 13, (0, 0, -6)), paint={'north': im, 'south': im}); [m.box((x, 18, -3.8), (x + 1.2, 18.8, -.6), pb.LEATHER) for x in (-4.6, 3.4)]
    else: m.box((-7, 0, -10.2), (7, .8, 10.2), B, paint={'up': im}); m.box((-3, .8, 6), (12, 1.5, 9), pb.CRIMSON, ('y', 20, (0, 0, 7)))
    m.done(.92)


@_once
def _king_a(m): _king(m, True, False)
@_once
def _king_b(m): _king(m, False, False)
@_once
def _king_c(m): _king(m, True, True)


@_once
def _devil(m):
    """Mask of the one devil, with his fork and his tail."""
    R, G = Mt('red', NSM, .6), pb.GOLD; f = pb.sprite(['rrrrrrrrrr', 'rkkrrrrkkr', 'rrkkrrkkrr', 'rryyrryyrr', 'rrykrrykrr', 'rrrrrrrrrr', 'rrrrkkrrrr', 'rkrrrrrrkr', 'rkwkwwkwkr', 'rrkkkkkkrr', '.rrrkkrrr.', '...rkkr...'], dict(r='c03a2c', k='1a1014', y='f0c43a', w='f8f0d8'))
    i = m.n(); m.box((-5, 0, 0), (5, 12, 4), R, paint={'south': f}).box((-.9, 4.4, 4), (.9, 6.8, 5.8), R); [(m.box((s * 3.4 - .9, 11.4, 1), (s * 3.4 + .9, 14.4, 2.8), pb.IVORY), m.box((s * 4.4 - .6, 13.8, 1.2), (s * 4.4 + .6, 17, 2.4), pb.IVORY)) for s in (-1, 1)]; m.turn(i, 'x', -34, (0, 0, 4))
    m.box((-14, 0, 6), (9, .9, 6.9), pb.EBONY, ('y', -14, (0, 0, 6)), grain='x'); j = m.n(); m.box((9, 0, 3.4), (9.9, .9, 9.6), pb.IRON).box((9.9, 0, 3.4), (14, .9, 4.3), pb.IRON).box((9.9, 0, 6), (14.6, .9, 6.9), pb.IRON).box((9.9, 0, 8.7), (14, .9, 9.6), pb.IRON); m.turn(j, 'y', -14, (0, 0, 6)); m.done(.85)


@_once
def _trumpet(m):
    B = pb.BRASS; m.box((-9, .6, -.6), (5, 1.8, .6), B, grain='x').box((-6, .6, -3.6), (4, 1.6, -2.6), B, grain='x').box((-7, .6, -3.6), (-6, 1.6, .6), B).box((4, .6, -3.6), (5, 1.6, .6), B); [m.cyl((x, -1.6), .8, .4, 4.4, B) for x in (-3, -1, 1)]
    for r, a, b in ((1.2, 5, 7), (1.9, 7, 8.6), (2.8, 8.6, 9.8), (3.8, 9.8, 10.6)): m.cyl((1.2, 0), r, a, b, B, axis='x')
    m.box((-10, .5, -.8), (-9, 1.9, .8), B); m.shift(0, 0, 2.6, 0); m.done(1.)


@_once
def _drum(m):
    R = Mt('blue', pb._plate, .8); m.cyl((0, 0), 7, 0, 9, R, n=16); m.cyl((0, 0), 7.5, 0, 1.4, pb.BRASS, n=16); m.cyl((0, 0), 7.5, 7.8, 9.2, pb.BRASS, n=16); m.cyl((0, 0), 6.8, 9.2, 9.5, pb.PAPER, n=16)
    for q in range(8): m.box((-.3, 1.2, 7.1), (.3, 8, 7.5), pb.LINEN, ('y', 45 * q + 12, (0, 0, 0)), grain='y')
    for a, z in ((24, -1), (-30, 2)): m.box((-6, 9.6, z), (6, 10.3, z + .7), pb.PINE, ('y', a, (0, 0, 0)), grain='x')
    m.done(.8)


@_once
def _guitar(m):
    W = Mt('orange', pb._wood, .8); m.cyl((0, 0), 5, 0, 2.6, W, n=16); m.cyl((0, -6.4), 4, 0, 2.6, W, n=16); m.cyl((0, -2.6), 1.7, 2.5, 2.7, pb.EBONY); m.box((-.8, 1.6, -24), (.8, 3, -8), pb.WALNUT, grain='z').box((-1.4, 1.4, -28), (1.4, 2.6, -24), pb.WALNUT)
    m.box((-1.6, 2.6, 1.6), (1.6, 3.2, 2.4), pb.EBONY).box((-.5, 3., -24), (.5, 3.15, 2), pb.SILVER, grain='z'); [m.box((s * 1.4 - .3, 1.8, z), (s * 1.4 + .3 + s * .8, 2.3, z + .7), pb.IVORY) for s in (-1, 1) for z in (-27.4, -26, -24.8)]; m.shift(0, 0, 0, 11.5); m.done(.85)


@_once
def _wig(m):
    """A peer of France: his wig, his sword, one buckled shoe."""
    W = Mt('white', pb._fur, .3); m.box((-3.4, 0, -3.4), (3.4, 5.6, 3), W); [m.cyl((y, z), 1.3, s * 3.2 if s > 0 else -5.2, 5.2 if s > 0 else -3.2, W, axis='x') for s in (-1, 1) for y, z in ((1.4, -1.8), (1.4, 1), (3.9, -.4))]
    m.box((-1, .4, -10), (1, 1.6, -3.4), W, grain='z').box((-2, .4, -7.4), (2, 1.9, -6), pb.EBONY); m.box((6, .2, -14), (6.8, .9, 9), pb.STEEL, ('y', 10, (6, 0, 0)), grain='z').box((4.4, 0, 8.6), (8.6, 1.4, 9.6), pb.GOLD, ('y', 10, (6, 0, 0))).box((6, .2, 9.6), (7, 1.2, 13), pb.EBONY, ('y', 10, (6, 0, 0)), grain='z')
    m.box((-9, 0, 2), (-6, 2, 9), pb.EBONY, grain='z').box((-9, 0, 1), (-6, 3.4, 4), pb.EBONY).box((-8.6, 2, 5), (-6.4, 2.8, 6.4), pb.GOLD); m.done(.85)


@_once
def _fan(m):
    """An empress of Japan: painted fan, comb, two sandals."""
    W, H = 60, 34; im = pb.canvas(W, H); yy, xx = np.mgrid[0:H, 0:W]; r, a = np.hypot(xx - 29.5, H - yy), np.degrees(np.arctan2(H - yy, xx - 29.5)); f = (r < 30) & (r > 11) & (a > 14) & (a < 166); im[f] = pb.rgba('f4ead0'); im[f & (r > 24)] = pb.rgba('c8443a'); g = f & (np.hypot(xx - 40, yy - 14) < 5); im[g] = pb.rgba('d8392c')
    for x, y in ((14, 16), (15, 17), (16, 18), (17, 18), (18, 17), (19, 16), (20, 16), (24, 12), (25, 11), (26, 11), (27, 12)): im[y:y + 2, x] = pb.rgba('2a4a6a')
    k = (np.abs((a - 14) % 12.6) < 1.1) & (r < 30) & (a > 12) & (a < 168); im[k] = pb.rgba('6a4426'); m.box((-7.5, .3, -4.2), (7.5, .5, 4.2), pb.PAPER, faces='up', paint={'up': im})
    m.box((8, 0, 1), (12, .8, 2), Mt('red', pb._plate, .8)).box((8, 0, -1), (12, .8, 0), Mt('red', pb._plate, .8)); [m.box((x, .4, 2), (x + .5, .7, 5), Mt('red', pb._plate, .8)) for x in (8.2, 9.2, 10.2, 11.2)]
    for x, t in ((-13, 10), (-9.6, -16)): m.box((x, 0, 2), (x + 2.6, 1.2, 9), pb.PINE, ('y', t, (x, 0, 5)), grain='z').box((x + .9, 1.2, 4), (x + 1.7, 1.8, 6), pb.RED, ('y', t, (x, 0, 5)))
    m.done(.9)


CARNIVAL = [(_clown_a, _clown_b, _clown_c)] * 9 + [(_columbine,)] * 4 + [(_king_a, _king_b, _king_a, _king_c, _king_b)] * 17 + [(_devil,), (_trumpet,), (_drum,), (_guitar,), (_wig,), (_wig,), (_fan,), (_fan,), (_fan,)]


def painting(name):
    """One of the map's pictures as an image, for places where a painting cannot hang."""
    return np.asarray(Image.open(os.path.join(rp.NS, 'textures', 'painting', name + '.png')).convert('RGBA'))


@_once
def _creature(m):
    """Hung up by the ankles: half man, half something with scales; hands like a doctor's, eyes sad and big, two stumps where wings had been. y = 0 is the lowest point, the rope's end is at 47."""
    S_, B = Mt('croc', pb._scales, .4), Mt('belly', NSM, .4); D = Mt('olive', pb._scales, .4, -.6); C_ = Mt('ivory', NSM, .5)
    m.box((-.5, 40, -.5), (.5, 47, .5), pb.STRAW, grain='y').box((-3.4, 38.4, -1.4), (3.4, 40, 1.4), pb.STRAW, grain='x')
    for s in (-1, 1):
        m.box((s * 1.2, 39, -1.6), (s * 3.6, 42, 2.6), D).box((s * 1.4, 41.6, 1), (s * 3.4, 43, 4.6), D)                              # feet
        for k in range(3): m.box((s * (1.5 + .7 * k), 42.6, 4.2), (s * (1.9 + .7 * k), 43.2, 6), C_)
        m.box((s * .6, 30, -1.8), (s * 3.8, 39.4, 1.9), S_, ('z', s * 3, (s * 2, 39, 0)), grain='y').box((s * .8, 23, -2.1), (s * 4.4, 31, 2.1), S_, grain='y')
        m.box((s * 4.6, 6, -1.4), (s * 7, 15.4, 1.4), S_, ('z', s * 7, (s * 5.6, 15, 0)), grain='y').box((s * 5.6, -1.6, -.9), (s * 7.6, 6.6, 1.5), D, ('z', s * 4, (s * 6, 6, 0)), grain='y')
        for k in range(4): m.box((s * (5.3 + .75 * k), -4.6 - (k in (1, 2)) * .8, -.4 + .1 * k), (s * (5.8 + .75 * k), -1.2, .3 + .1 * k), B, grain='y').box((s * (5.35 + .75 * k), -5.7 - (k in (1, 2)) * .8, -.3), (s * (5.75 + .75 * k), -4.4, .2), C_)
        m.box((s * 1.4, 11, -4.6), (s * 3.6, 17, -2.2), D, ('x', 18, (0, 14, -2.4)), grain='y').box((s * 1.9, 12, -6), (s * 3.1, 14.4, -4), C_, ('x', 18, (0, 14, -2.4))).box((s * 1.7, 9.6, -5.4), (s * 3.3, 12.2, -3), pb.CRIMSON, ('x', 18, (0, 14, -2.4)))       # stumps of wings
    m.box((-4.4, 14, -2.5), (4.4, 24, 2.5), S_, grain='y').box((-3, 13.6, 1.9), (3, 24, 3), B, grain='y').box((-5, 12, -2.6), (5, 16, 2.6), S_)
    for k in range(5): m.box((-.7, 13 + 3.4 * k, -3.8), (.7, 15.4 + 3.4 * k, -2.4), D)
    m.box((-1.7, 9.4, -1.6), (1.7, 12.4, 1.8), S_)
    f = pb.sprite(['bbbbbbbbbb', 'bbbmmmmbbb', 'bbmbbbbmbb', 'bbbbnnbbbb', 'swwbbbbwws', 'swkkbbkkws', 'swkhbbhkws', 'sswwbbwwss', 'ssddssddss', 'sssSssSsss'], dict(b='cfc18f', s='68713e', S='4c562e', d='363f22', m='7a4a3a', n='938358', w='f4eed8', k='1a1a14', h='f8f8f0'))
    m.box((-3.2, 2.2, -2.8), (3.2, 9.8, 3), S_, paint={'south': f}).box((-3.4, .8, -3), (3.4, 2.6, 2.6), D); [m.box((x, -2.2, z), (x + .7, 1.2, z + .7), D, grain='y') for x, z in ((-2.8, -1), (-1.2, .8), (.4, -.6), (1.9, 1), (-2, 1.6), (1.2, -2))]
    m.box((-.4, -4.6, 1.2), (.4, 2, 1.8), pb.flat('8fd05a', 190)); m.done(1.)


def d_crypt(w, p):
    """Burial niches cut for a town in which nobody dies; 32 pixels a block."""
    w.lime(0, w.h, '8a8072', 6).says('墓位：空　订　退　让'); g = w.g; t = [('LIBRE',)] * 12; t[g.integers(3)] = 'ES', 'MÍA'; t[3 + g.integers(3)] = 'YA', 'NO'; t[7] = 'SE', 'CEDE'; k = 0
    for j, v in enumerate((.25, 1.65)):
        for i in range(int(w.n / 1.25)):
            u = .2 + 1.25 * i; m = (w.u > u) & (w.u < u + 1.) & (w.v > v) & (w.v < v + .72 + .28 * np.sqrt(np.clip(1 - ((w.u - u - .5) / .5) ** 2, 0, 1))); e = m & ~(np.roll(m, 2, 0) & np.roll(m, -2, 0) & np.roll(m, 2, 1) & np.roll(m, -2, 1)); q = m & ~e
            w.a[q] = (rgb('b8ae9a') + w.noise(.4, .3, 7 + k)[..., None] * 9)[q] if (i + j) % 4 else (rgb('241f1c') + 0 * w.a)[q]; w.a[e] = rgb('5a5248')
            if (i + j) % 4: q = t[k % 12]; f = (BODONI, 9) if len(q) == 1 else (TIMES, 10); [w.write(u + .5 - word(s, *f)[0].shape[1] / 64, v + (.44, .56 - .32 * j)[len(q) - 1], s, '6a4a38', f[1], f[0]) for j, s in enumerate(q)]; k += 1
    w.bar(3., 3.12, '6a6256').damp(.5, '5a6248', .35).cracks(5).shade(.25)


@_once
def _letters(m):
    """A hundred letters to a bishop who does not answer, tied up by the year."""
    g = np.random.default_rng(6); E = Mt('paper', pb._flatcloth, .6); L = Mt('linen', pb._flatcloth, .6)
    for k, (x, z, n, a) in enumerate(((-5, -2, 9, 8), (1.5, -3, 14, -6), (6.6, .6, 6, 20), (-2, 4, 5, -14), (3.4, 5, 3, 30))):
        for q in range(n): d = g.uniform(-.5, .5, 2); m.box((x - 2.6 + d[0], q * .62, z - 1.8 + d[1]), (x + 2.6 + d[0], q * .62 + .56, z + 1.8 + d[1]), E if (q + k) % 3 else L, ('y', a + float(g.uniform(-5, 5)), (x, 0, z)))
        t = n * .62; m.box((x - .3, 0, z - 2.4), (x + .3, t + .12, z + 2.4), pb.CRIMSON, ('y', a, (x, 0, z))).box((x - .7, t, z - .7), (x + .7, t + .3, z + .7), pb.RED, ('y', a, (x, 0, z)))
    m.done(1.)


@_once
def _sunhats(m):
    """Seven straw hats on seven pegs, in the order of their owners. Back at z = 0."""
    m.box((-24, 14, 0), (24, 15.4, 1), pb.PINE, grain='x'); T = Mt('straw', pb._wicker, .4)
    for k, c in enumerate(('red', 'yellow', 'pink', 'blue', 'green', 'orange', 'coral')):
        x = -20.6 + 6.9 * k; r = (3.3, 3.2, 3.1, 3., 2.9, 2.7, 2.)[k]; y = 9.4 + (3.3 - r); m.box((x - .4, 13, .8), (x + .4, 14, 2.4), pb.PINE); m.cyl((x, y), r, 1.1, 1.8, T, axis='z'); m.cyl((x, y), r * .55, 1.8, 3.6, T, axis='z'); m.ring((x, y, 2.1), r * .62, .5, .7, Mt(c, pb._cloth, .5), axis='z')
        m.box((x - .5, y - r - 3 - k % 2, 1.2), (x + .4, y - r * .5, 1.6), Mt(c, pb._cloth, .5), grain='y').box((x + .6, y - r - 2.2, 1.2), (x + 1.4, y - r * .5, 1.5), Mt(c, pb._cloth, .5), grain='y')
    m.done(1.)


@_once
def _vanity(m):
    """Dressing table seven girls share: mirror, brushes, ribbons, one powder box, a queue. Back at z = -7."""
    W = Mt('white', pb._plate, .8); m.box((-15, 11, -7), (15, 12.6, 6), W).box((-14, 6.4, -6.6), (14, 11, 5), W); [m.box((x, 0, z), (x + 1.4, 7, z + 1.4), W, grain='y') for x in (-14, 12.6) for z in (-6, 3.6)]; [m.box((x - 3.4, 7.2, 5), (x + 3.4, 10.4, 5.5), W).box((x - .5, 8.4, 5.5), (x + .5, 9.2, 6.1), pb.BRASS) for x in (-9, 0, 9)]
    g = pb.canvas(20, 28, 'a9c4d2', 255); yy, xx = np.mgrid[0:28, 0:20]; g[(xx + yy) % 17 < 4] = pb.rgba('cfe0e8'); m.box((-6, 13.6, -6.4), (6, 30.4, -5.4), pb.GOLDP, paint={'south': g}); [m.box(a, b, pb.GOLDP) for a, b in (((-7, 12.6, -6.8), (-5.4, 31.4, -4.6)), ((5.4, 12.6, -6.8), (7, 31.4, -4.6)), ((-7, 30, -6.8), (7, 31.6, -4.6)), ((-3, 31.6, -6.6), (3, 33.4, -4.8)))]
    for k, (x, z, c) in enumerate(((-12, -3, 'red'), (-9.4, 1.6, 'yellow'), (8, -3.4, 'blue'), (11.6, 1.4, 'pink'), (9, 2.8, 'green'))): m.cyl((x, z), 1.3, 12.6, 14.4 + k % 2 * 1.6, Mt(c, pb._plate, .8)); m.box((x - .3, 14.4 + k % 2 * 1.6, z - .3), (x + .3, 16.6, z + .3), pb.GOLD)
    m.box((-6, 12.6, .6), (-1, 13.6, 2), pb.WALNUT, ('y', 18, (-3, 0, 1))).box((1, 12.6, 0), (4.6, 14, 3.4), pb.PINK).box((-3, 12.6, 3.4), (3, 12.8, 4.6), pb.CRIMSON, ('y', -9, (0, 0, 4))).box((-13, 12.6, 3), (-7, 12.8, 3.8), pb.YELLOW, ('y', 14, (-10, 0, 3))); m.done(1.)


@_once
def _fruit(m):
    """Three oranges and two leaves hanging from their twig (top at y = 0)."""
    O_ = Mt(pb._hex('8a3a10 b85a16 e07c1e f29a34 fbb552 ffd080 ffe6b0'), NSM, .6); m.box((-.4, -3, -.4), (.4, 0, .4), pb.WALNUT, grain='y')
    for x, y, z, r in ((-1.8, -5.2, .4, 1.7), (1.7, -6.4, -.6, 1.8), (.2, -4.6, 1.9, 1.5)): m.box((x - r, y - r, z - r * .7), (x + r, y + r, z + r * .7), O_).box((x - r * .7, y - r * 1.1, z - r), (x + r * .7, y + r * 1.1, z + r), O_)
    m.box((-3.4, -2.4, -.8), (-.2, -2, 1), pb.GREEN).box((.4, -2.8, -1.4), (3.2, -2.4, .4), pb.GREEN); m.done(1.)
