"""Every thing that stands about in the map as plain quads, the way the mod draws them.

A display entity of the generator (a prop, a scaled block, an apple, a painting, a line of text) is one shape and one placing:
shape_of(entity) -> (name, Shape, A, t); a point p of the shape lies at A p + t in the world.
Shapes are written once into the mod's models file (modpack.py); the map only says which shape stands where.
"""
import json
import math
import os
import zlib

import numpy as np
from PIL import Image

from . import blocks as bl, models, rp, see
from .paths import ASSETS

NONE, GRASS, FOLIAGE, WATER = 0, 1, 2, 3                       # colour taken from the biome; anything from 16 on is a fixed colour (0xRRGGBB + 16)
_I3 = np.eye(3)
_im = {}


def image(ref):
    """First frame of a texture as RGBA."""
    if ref not in _im:
        ns, n = ref.split(':') if ':' in ref else ('minecraft', ref)
        p = os.path.join(rp.NS if ns == 'macondo' else models.A, 'textures', n + '.png'); a = np.array(Image.open(p).convert('RGBA')); h, w = a.shape[:2]
        _im[ref] = a[:w] if h > w and h % w == 0 and os.path.exists(p + '.mcmeta') else a
    return _im[ref]


def _alpha(ref, uv):
    """(all opaque, partly see-through) of the part of a texture a face shows."""
    a = image(ref)[..., 3]; h, w = a.shape; u0, v0 = uv.min(0); u1, v1 = uv.max(0)
    b = a[int(max(0, math.floor(v0 * h / 16 + .01))):max(1, math.ceil(v1 * h / 16 - .01)), int(max(0, math.floor(u0 * w / 16 + .01))):max(1, math.ceil(u1 * w / 16 - .01))]
    if not b.size: return True, False
    return bool(b.min() >= 250), bool(((b > 12) & (b < 243)).mean() > .06)


class Shape:
    """P (n,4,3) corners TL BL BR TR, uv (n,4,2) in sixteenths of the texture, N normals, tex names, shade, emi 0-15, glass, tint."""

    def __init__(self, parts=(), P=_I3, off=np.zeros(3), centre=.5):
        """parts: [(elements, textures, model rotation, uvlock, tints)]; tints: a list by tintindex, or one value for all."""
        self.F, self._b = [], []
        for els, tex, Rm, lock, tints in parts:
            for e in els or []: self._element(e, tex, Rm, lock, tints, P, off, centre)
        self._close()

    def _element(self, e, tex, Rm, lock, tints, P, off, centre):
        a, b = np.array(e['from'], float) / 16, np.array(e['to'], float) / 16; M, o = np.eye(3), np.zeros(3)
        if 'rotation' in e:
            r = e['rotation']; o = np.array(r.get('origin', [8, 8, 8]), float) / 16
            M = models._rot(r['axis'], r['angle']) if 'axis' in r else models._rot('z', r.get('z', 0)) @ models._rot('y', r.get('y', 0)) @ models._rot('x', r.get('x', 0))
            if r.get('rescale'): M = M @ np.diag(1 / np.abs(M).max(0))
        L = P @ Rm @ M; at = lambda p: P @ (Rm @ (M @ (p - o) + o - .5) + .5 - centre) + off
        i = len(self._b); Ni = np.linalg.inv(L).T; op = []
        for d, f in e['faces'].items():
            p, u, v, uv = models._face(d, a * 16, b * 16); p, u, v = (np.array(q, float) / 16 for q in (p, u, v)); uv = f.get('uv', uv)
            C = np.array([at(p), at(p + v), at(p + u + v), at(p + u)])
            if lock: q4 = self._locked(Rm, M, d, C)
            else: q4 = [(uv[0], uv[1]), (uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1])]; k = f.get('rotation', 0) // 90; q4 = np.array([q4[(j + k) % 4] for j in range(4)], float)
            t = models._tex(tex, f['texture']); t = t if ':' in t else 'minecraft:' + t; x = _alpha(t, q4); op.append(x[0]); N = Ni @ models.NORMALS[models.DIRS[d]]; ti = f.get('tintindex', -1)
            self.F.append((i, C, q4, N / np.linalg.norm(N), t, e.get('shade', True), e.get('light_emission', 0), x[1], NONE if ti < 0 or tints is None else tints if isinstance(tints, int) else tints[ti] if ti < len(tints) else NONE, 0 if e.get('kind') == 1 and d == 'north' else e.get('kind', 0)))
        n_ = np.linalg.norm(L, axis=0); self._b.append((L / n_, at((a + b) / 2), (b - a) / 2 * n_, len(op) == 6 and all(op)))

    @staticmethod
    def _locked(Rm, M, d, C):
        """Texture that stays put while the model is turned by quarter turns: read off the finished corners."""
        n = np.round(Rm @ M @ models.NORMALS[models.DIRS[d]]).astype(int); x, y, z = (C * 16).T
        return np.stack({(0, 1, 0): (x, z), (0, -1, 0): (x, 16 - z), (0, 0, -1): (16 - x, 16 - y), (0, 0, 1): (x, 16 - y), (-1, 0, 0): (z, 16 - y), (1, 0, 0): (16 - z, 16 - y)}[tuple(int(q) for q in n)], 1)

    def _close(self):
        F = self.F; self.n = len(F)
        if not F: return
        self.P = np.array([f[1] for f in F]); self.uv = np.array([f[2] for f in F]); self.N = np.array([f[3] for f in F]); self.tex = [f[4] for f in F]
        self.shade, self.emi, self.glass, self.tint = np.array([f[5] for f in F]), np.array([f[6] for f in F]), np.array([f[7] for f in F]), np.array([f[8] for f in F], int); self.kind = np.array([f[9] for f in F], int)                  # kind: 1 front of a flat item, 2 its rim (the game cuts that anew from the picture it really uses)
        keep = ~_covered(self.P, self.N, np.array([f[0] for f in F]), *(np.array([b[j] for b in self._b]) for j in range(4)))
        flat = np.linalg.norm(np.cross(self.P[:, 1] - self.P[:, 0], self.P[:, 3] - self.P[:, 0]), axis=1) > 1e-9; keep &= flat
        for k in ('P', 'uv', 'N', 'shade', 'emi', 'glass', 'tint', 'kind'): setattr(self, k, getattr(self, k)[keep])
        self.tex = [t for t, k in zip(self.tex, keep) if k]; self.n = len(self.tex); del self.F, self._b

    def box(self): return self.P.min((0, 1)), self.P.max((0, 1))


def _covered(P, N, ei, B, c, h, solid, eps=.0012):
    """Which faces lie completely inside (or flush against) one solid box."""
    out = np.zeros(len(P), bool); s = np.nonzero(solid)[0]
    if not len(s) or len(P) < 2: return out
    m = P.mean(1, keepdims=True); X = np.concatenate([m, m + (P - m) * .97], 1) + N[:, None] * eps                              # face, 5 points
    for j in s:
        near = np.all(np.abs(m[:, 0] - c[j]) <= np.abs(B[j]) @ h[j] + eps * 2, 1) & ~out & (ei != j); i = np.nonzero(near)[0]
        if len(i): out[i] = np.all(np.abs((X[i] - c[j]) @ B[j]) <= h[j] + 1e-5, (1, 2))
    return out


def flat(tex):
    """A flat item (bread, feather) as the game draws it: the picture on two sides of a plate and thin edges around it."""
    els = []
    for i in range(5):
        if f'layer{i}' not in tex: break
        t = tex[f'layer{i}']; t = t if ':' in t else 'minecraft:' + t; a = image(t)[..., 3] > 25; h, w = a.shape; k = 16 / w; z0, z1 = 7.5 - .02 * i, 8.5 + .02 * i; A = np.pad(a, 1); ti = {'tintindex': i}
        els.append({'kind': 1, 'from': [0, 0, z0], 'to': [16, 16, z1], 'faces': {'south': {'texture': t, 'uv': [0, 0, 16, 16], **ti}, 'north': {'texture': t, 'uv': [16, 0, 0, 16], **ti}}})
        def runs(m): d = np.diff(np.concatenate([[0], m.astype(int), [0]])); return zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0])
        for r_ in range(h):
            for f, m, y in (('up', a[r_] & ~A[r_, 1:-1], 16 - r_ * k), ('down', a[r_] & ~A[r_ + 2, 1:-1], 16 - (r_ + 1) * k)):
                els += [{'kind': 2, 'from': [p * k, y, z0], 'to': [q * k, y, z1], 'faces': {f: {'texture': t, 'uv': [p * k, (r_ + .2) * k, q * k, (r_ + .8) * k], **ti}}} for p, q in runs(m)]
        for c in range(w):
            for f, m, x in (('west', a[:, c] & ~A[1:-1, c], c * k), ('east', a[:, c] & ~A[1:-1, c + 2], (c + 1) * k)):
                els += [{'kind': 2, 'from': [x, 16 - q * k, z0], 'to': [x, 16 - p * k, z1], 'faces': {f: {'texture': t, 'uv': [(c + .2) * k, p * k, (c + .8) * k, q * k], **ti}}} for p, q in runs(m)]
    return els


# ---------------------------------------------------------------- shapes by name
SHAPES = {}


def _hand(prop, p):
    """What a clock or a compass standing at p shows, 0..1: the hour that belongs to its part of the town; a needle that points somewhere."""
    if prop != 'time': return zlib.crc32(repr([round(float(v)) for v in p]).encode()) % 32 / 32
    from . import mechanics
    c = sorted(mechanics.SUN); t = 7000 if any(z[0].startswith('rain') and all(z[1][i] <= p[i] <= z[1][i + 3] + 1 for i in range(3)) for z in mechanics.ZONES) else np.interp(float(p[0]), [a for a, _ in c], [b for _, b in c]); f = (t / 24000 - .25) % 1; return (f * 2 + .5 - math.cos(f * math.pi) / 2) / 3


def _shown(d, ctx, p=None):
    """Walks down an item definition to the model the game would show lying about at p."""
    while True:
        k = d['type'].split(':')[-1]
        if k in ('model', 'special', 'empty'): return d
        if k == 'select': d = next((c['model'] for c in d['cases'] if ctx in ([c['when']] if isinstance(c['when'], str) else c['when'])), None) or d.get('fallback') or d['cases'][0]['model']
        elif k == 'condition': d = d['on_false']
        elif k == 'range_dispatch':
            v = _hand(d['property'].split(':')[-1], p) * d.get('scale', 1) if p is not None and d['property'].split(':')[-1] in ('time', 'compass') else -1; d = next((e['model'] for e in sorted(d['entries'], key=lambda e: -e['threshold']) if e['threshold'] <= v), d['entries'][0]['model'] if d['entries'] else d.get('fallback'))
        elif k == 'composite': d = d['models'][0]
        else: return d


def _context(disp, ctx):
    dc = disp.get(ctx) or {}; q = dc.get('rotation', [0, 0, 0]); M = models._rot('x', q[0]) @ models._rot('y', q[1]) @ models._rot('z', q[2]) @ np.diag(np.array(dc.get('scale', [1, 1, 1]), float))
    return M, np.array(dc.get('translation', [0, 0, 0]), float) / 16


def item(name, ctx='fixed', comp=None, at=None):
    """(key, shape) of an item model: 'macondo:pianola', 'minecraft:apple'. at: where it stands, for clocks and compasses."""
    name = name if ':' in name else 'minecraft:' + name; comp = comp or {}; dye = comp.get('minecraft:dyed_color'); potion = (comp.get('minecraft:potion_contents') or {}).get('custom_color') if isinstance(comp.get('minecraft:potion_contents'), dict) else None
    own = name.startswith('macondo:'); col = dye if dye is not None else potion; key = ('' if own else 'i/') + name.split(':')[1] + ('' if ctx == 'fixed' else '@' + ctx) + ('' if col is None else f'#{int(col) & 0xFFFFFF:06x}')
    if name in ('minecraft:clock', 'minecraft:compass') and at is not None: key += f'~{int(_hand("time" if name.endswith("clock") else "compass", at) * 64)}'
    else: at = None
    if key in SHAPES: return key, SHAPES[key]
    if own: ref, tints = 'macondo:item/' + name[8:], None
    else:
        d = _shown(json.load(open(os.path.join(models.A, 'items', name[10:] + '.json'), encoding='utf-8'))['model'], ctx, at)
        if d['type'].split(':')[-1] == 'special': return block_like(name[10:], key, ctx, d)
        ref, tints = d['model'], []
        for t in d.get('tints', []):
            k = t['type'].split(':')[-1]; v = t.get('default', t.get('value', -1)); v = v if isinstance(v, int) else -1; v = int(col) if col is not None and k in ('dye', 'potion') else v
            tints.append(GRASS if k == 'grass' else 16 + (v & 0xFFFFFF))
    tex, el, disp, gen = see._item_model(ref); el = flat(tex) if gen or el is None else el; M, tr = _context(disp, ctx)
    SHAPES[key] = Shape([(el, tex, _I3, False, tints)], M, tr); return key, SHAPES[key]


def block_like(name, key, ctx, d):
    """Items the game draws with special code (beds, pots, skulls): the stand-ins of models.special."""
    q = _drawn(name, {'rotation': 8}); M, tr = _context(see._item_model(d['base'])[2], ctx)
    if q: _made(key, [(t, wh, uv, lo, s, M @ A, M @ (o - .5) + tr) for t, wh, uv, lo, s, A, o in q]); return key, SHAPES[key]
    p = {'facing': 'south', 'part': 'head', 'rotation': 0, 'type': 'single'}; el, yr, _ = models.special(name, p) or ([models._box((2, 0, 2), (14, 12, 14), 'block/oak_planks')], 0, 0)
    SHAPES[key] = Shape([(el, {}, models._rot('y', -yr), False, None)], M, tr); return key, SHAPES[key]


_bs = {}
_PLANT = {'grass_block': GRASS, 'short_grass': GRASS, 'tall_grass': GRASS, 'fern': GRASS, 'large_fern': GRASS, 'potted_fern': GRASS, 'bush': GRASS, 'sugar_cane': GRASS, 'pink_petals': GRASS, 'wildflowers': GRASS, 'lily_pad': 16 + 0x208030,
          'spruce_leaves': 16 + 0x619961, 'birch_leaves': 16 + 0x80A755, 'water_cauldron': WATER}


def block(sid):
    """(key, shape) of a block state, corner at the origin."""
    n, p = bl.STATE_NAME[sid], bl.STATE_PROPS[sid]; p = {k: v for k, v in p.items() if k != 'waterlogged'}; key = 'b/' + n + ('[' + ','.join(f'{k}={v}' for k, v in sorted(p.items())) + ']' if p else '')
    if key in SHAPES: return key, SHAPES[key]
    q = _drawn(n, bl.STATE_PROPS[sid])
    if q and n != 'bell': _made(key, q); return key, SHAPES[key]
    s = models.special(n, bl.STATE_PROPS[sid]) if n != 'bell' else None
    if s: el, yr, free = s; SHAPES[key] = Shape([(el, {}, models._rot('y', -yr - free), False, None)], centre=0.); return key, SHAPES[key]
    if n not in _bs: _bs[n] = json.load(open(os.path.join(models.A, 'blockstates', n + '.json'), encoding='utf-8'))
    bs, p = _bs[n], bl.STATE_PROPS[sid]; vs = []
    if 'variants' in bs:
        for k, v in bs['variants'].items():
            if all(p.get(a) == b for a, b in (kv.split('=') for kv in k.split(',') if kv)): vs = [v[0] if isinstance(v, list) else v]; break
    else:
        def ok(q):
            if 'OR' in q: return any(ok(x) for x in q['OR'])
            if 'AND' in q: return all(ok(x) for x in q['AND'])
            return all((p.get(a) not in str(b)[1:].split('|')) if str(b).startswith('!') else (p.get(a) in str(b).lower().split('|')) for a, b in q.items())
        for part in bs['multipart']:
            if 'when' not in part or ok(part['when']): v = part['apply']; vs.append(v[0] if isinstance(v, list) else v)
    parts = []; tint = _PLANT.get(n, FOLIAGE if n.endswith('leaves') or n == 'vine' else NONE)
    for v in vs:
        tex, el = models._load(v['model']); parts.append((el, tex, models._rot('y', -v.get('y', 0)) @ models._rot('x', -v.get('x', 0)) @ models._rot('z', -v.get('z', 0)), bool(v.get('uvlock') and (v.get('x') or v.get('y'))), tint or None))
    SHAPES[key] = Shape(parts, centre=0.)
    if q: _made(key + '/bell', q); SHAPES[key] = _both(SHAPES[key], SHAPES[key + '/bell'])
    return key, SHAPES[key]


def picture(v):
    """(key, shape, width, height) of a painting, back at z = 0, looking south."""
    ns, n = v.split(':'); wd, hg = see.SIZES.get(v) or see._psize(v); key = 'p/' + (n if ns == 'macondo' else 'mc_' + n)
    if key not in SHAPES:
        t = f'{ns}:painting/{n}'; a, b = wd * 8, hg * 8; edge = {'west': [0, 0, .25, 16], 'east': [15.75, 0, 16, 16], 'up': [0, 0, 16, .25], 'down': [0, 15.75, 16, 16]}
        f = {'south': {'texture': t, 'uv': [0, 0, 16, 16]}, **{d: {'texture': t, 'uv': u} for d, u in edge.items()}}; SHAPES[key] = Shape([([{'from': [-a, -b, 0], 'to': [a, b, 1], 'faces': f}], {}, _I3, False, None)], centre=0.)
    return key, SHAPES[key], wd, hg


# ---------------------------------------------------------------- letters
_font = {}


def _glyph(ch):
    """(ink, advance in half pixels): the game's own letters, two texels to a pixel."""
    if ch not in _font:
        a = _ascii().get(ch)
        if a is not None: _font[ch] = a
        else:
            g = _unihex().get(ord(ch))
            if g is None: _font[ch] = np.zeros((16, 8), bool), 8
            else:
                c = np.nonzero(g.any(0))[0]; full = g.shape[1] == 16 and ord(ch) > 0x2E80; x0, x1 = (0, 16) if full else (int(c[0]), int(c[-1]) + 1) if len(c) else (0, 8); _font[ch] = g[:, x0:x1], (x1 - x0) // 2 * 2 + 2
    return _font[ch]


_HIGH = {}                                           # letter -> half pixels by which it stands above the line


def _ascii(memo={}):
    if not memo:
        im = np.array(Image.open(os.path.join(models.A, 'textures', 'font', 'ascii.png')).convert('RGBA'))[..., 3] > 0; memo[' '] = (np.zeros((16, 0), bool), 8)
        for i in range(33, 127):
            g = im[i // 16 * 8:i // 16 * 8 + 8, i % 16 * 8:i % 16 * 8 + 8]; c = np.nonzero(g.any(0))[0]; w = int(c[-1]) + 1 if len(c) else 3; memo[chr(i)] = (np.kron(np.pad(g[:, :w], ((0, 0), (0, 0))), np.ones((2, 2), bool)), 2 * w + 2)
        with open(os.path.join(models.A, 'font', 'include', 'default.json'), encoding='utf-8') as f: sheets = json.load(f)['providers']
        for p in sheets:                                                          # letters with accents stand higher than the others
            if p['file'].endswith('ascii.png'): continue
            im = np.array(Image.open(os.path.join(models.A, 'textures', *p['file'].split(':')[1].split('/'))).convert('RGBA'))[..., 3] > 0; h, wd = im.shape[0] // len(p['chars']), im.shape[1] // len(p['chars'][0])
            for r, row in enumerate(p['chars']):
                for q, ch in enumerate(row):
                    g = im[r * h:r * h + h, q * wd:q * wd + wd]; c = np.nonzero(g.any(0))[0]
                    if len(c) and ch not in memo: w = int(c[-1]) + 1; memo[ch] = (np.kron(g[:, :w], np.ones((2, 2), bool)), 2 * w + 2); _HIGH[ch] = 2 * (p['ascent'] - 7)
    return memo


def _unihex(memo={}):
    if not memo:
        with open(os.path.join(ASSETS, 'unifont.hex'), encoding='ascii') as f:
            for l in f: k, h = l.strip().split(':'); w = len(h) // 4; b = np.array([int(h[i:i + w // 4], 16) for i in range(0, len(h), w // 4)]); memo[int(k, 16)] = (b[:, None] >> np.arange(w - 1, -1, -1)) & 1 > 0
    return memo


def width(lines): return max(sum(_glyph(c)[1] for c in l) for l in lines.split('\n')) / 2              # of the widest line, in the letters' own pixels


PICTURES = {}                                        # drawn here, not found in any pack: name -> RGBA


def text(lines, color, background=0):
    """(key, shape) of letters: a picture with two texels to a letter's pixel, origin at the bottom centre, a pixel = 1/40 block, looking south."""
    rows = []; top = 0
    for l in lines.split('\n'):
        g = [(*_glyph(c), _HIGH.get(c, 0)) for c in l]; w = sum(a for _, a, _ in g); r = np.zeros((26, max(w, 1)), bool); x = 0; top = max(top, max([u for *_, u in g] or [0]) if not rows else 0)
        for ink, a, u in g: r[6 - u:6 - u + ink.shape[0], x:x + ink.shape[1]] |= ink[:26 - 6 + u, :max(0, w - x)]; x += a
        rows.append(r)
    W = max(r.shape[1] for r in rows); a = np.zeros((20 * len(rows) + 6, W), bool)
    for i, r in enumerate(rows): q = (W - r.shape[1]) // 2; a[20 * i:20 * i + 26, q:q + r.shape[1]] |= r
    a = a[6 - top:]; edge = 5 if background else 0; a = np.pad(a, ((edge, 0), (edge, edge)))                      # paper goes on a little beyond the letters
    im = np.zeros((*a.shape, 4), np.uint8); im[..., :3] = color
    if background: im[..., :3] = [background >> 16 & 255, background >> 8 & 255, background & 255]; im[..., 3] = 255; im[a, :3] = color
    im[a, 3] = 255; key = f't/{zlib.crc32(im.tobytes() + bytes(str(im.shape), "ascii")):08x}'
    if key not in SHAPES:
        t = 'text:' + key[2:]; PICTURES[t] = _im[t] = im; h, w = a.shape; s = SHAPES[key] = Shape(); s.n = 1; s.P = np.array([[[-w / 160, h / 80, 0], [-w / 160, 0, 0], [w / 160, 0, 0], [w / 160, h / 80, 0]]]); s.uv = np.array([[[0, 0], [0, 16], [16, 16], [16, 0]]], float)
        s.N = np.array([[0, 0, 1.]]); s.tex = [t]; s.shade, s.emi, s.glass, s.tint = np.array([False]), np.array([0]), np.array([False]), np.array([0])
    return key, SHAPES[key]


_NAMED = dict(black=0x000000, dark_blue=0x0000AA, dark_green=0x00AA00, dark_aqua=0x00AAAA, dark_red=0xAA0000, dark_purple=0xAA00AA, gold=0xFFAA00, gray=0xAAAAAA, dark_gray=0x555555, blue=0x5555FF, green=0x55FF55, aqua=0x55FFFF, red=0xFF5555, light_purple=0xFF55FF, yellow=0xFFFF55, white=0xFFFFFF)


def _words(t, color='white'):
    if isinstance(t, str): return t, color
    c = str(t.get('color', color)); return str(t.get('text', '')) + ''.join(_words(q, c)[0] for q in t.get('extra', [])), c


# ---------------------------------------------------------------- blocks the game draws with code: signs, beds, pots
def _made(key, parts):
    """parts: [(texture, (width, height), (u, v), corner, size, linear map, shift)], boxes as in the game's entity models: pixels, y down, the picture folded round them."""
    if key in SHAPES: return key
    P, U, N, T = [], [], [], []
    for t, (tw, th), (u, v), lo, (w, h, d), A, o in parts:
        x0, y0, z0 = lo; x1, y1, z1 = x0 + w, y0 + h, z0 + d
        for *c, a, b, p, q, n in [((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0), u + d, v + d, w, h, (0, 0, -1)), ((x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1), u + 2 * d + w, v + d, w, h, (0, 0, 1)),
                                  ((x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0), u, v + d, d, h, (-1, 0, 0)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), u + d + w, v + d, d, h, (1, 0, 0)),
                                  ((x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), u + d, v, w, d, (0, -1, 0)), ((x0, y1, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), u + d + w, v, w, d, (0, 1, 0))]:
            if p * q == 0: continue
            P.append((np.array(c, float) / 16) @ A.T + o); U.append(np.array([(a, b), (a, b + q), (a + p, b + q), (a + p, b)], float) * (16 / tw, 16 / th)); n = A @ np.array(n, float); N.append(n / np.linalg.norm(n)); T.append('minecraft:entity/' + t)
    s = SHAPES[key] = Shape(); s.P, s.uv, s.N, s.tex, s.n = np.array(P), np.array(U), np.array(N), T, len(P); s.shade, s.emi, s.glass, s.tint = np.ones(s.n, bool), np.zeros(s.n, int), np.zeros(s.n, bool), np.zeros(s.n, int); return key


def _both(a, b):
    """Two shapes as one."""
    s = Shape(); s.n = a.n + b.n; s.tex = [*a.tex, *b.tex]
    for k in ('P', 'uv', 'N', 'shade', 'emi', 'glass', 'tint'): setattr(s, k, np.concatenate([getattr(a, k), getattr(b, k)]))
    return s


_SKULL = {'skeleton_skull': ('skeleton/skeleton', (64, 32)), 'wither_skeleton_skull': ('skeleton/wither_skeleton', (64, 32)), 'zombie_head': ('zombie/zombie', (64, 64)), 'player_head': ('player/wide/steve', (64, 64)), 'creeper_head': ('creeper/creeper', (64, 32))}


def _drawn(n, p):
    """Boxes for _made of a block the game draws with code, with the game's own picture, in a cell 0..1; None if it is not one of these."""
    o = np.array([.5, 0, .5]); wall = '_wall_' in n; k = _SKULL.get(n.replace('_wall', ''))
    if k:
        R = models._rot('y', 180 - _TURN[p['facing']]) if wall else models._rot('y', -int(p.get('rotation', 0)) * 22.5); return [(*k, (0, 0), (-4, -8, -4), (8, 8, 8), R @ np.diag([-1., -1., 1.]), o + (R @ np.array([0, .25, .25]) if wall else 0))]
    if n.endswith('shulker_box'): t = 'shulker/' + (n.replace('_box', '') if n == 'shulker_box' else 'shulker_' + n[:-12]); return [(t, (64, 64), (0, 0), (-8, 8, -8), (16, 12, 16), _FLIP, o + (0, 1.5, 0)), (t, (64, 64), (0, 28), (-8, 16, -8), (16, 8, 16), _FLIP * .997, o + (0, 1.496, 0))]
    if n == 'decorated_pot': return _pot()
    if n == 'bell': return [('bell/bell_body', (32, 32), (0, 0), (5, 6, 5), (6, 7, 6), _I3, np.zeros(3)), ('bell/bell_body', (32, 32), (0, 13), (4, 4, 4), (8, 2, 8), _I3, np.zeros(3))]


_FLIP, _DYE = np.diag([1., -1., -1.]), dict(white=0xFFFFFF, orange=0xFF681F, magenta=0xFF00FF, light_blue=0x9AC0CD, yellow=0xFFFF00, lime=0xBFFF00, pink=0xFF69B4, gray=0x808080, light_gray=0xD3D3D3, cyan=0x00FFFF, purple=0xA020F0, blue=0x0000FF, brown=0x8B4513, green=0x00FF00, red=0xFF0000, black=0)
_TURN = {'south': 0, 'west': 90, 'north': 180, 'east': 270}
_PALE = ('birch', 'pale_oak', 'cherry', 'oak', 'bamboo', 'jungle')


def _written(t, wood):
    """(text, colour, light) of one side of a sign: letters in full colour on dark wood, darker ones on pale wood."""
    l = [_words(m)[0] for m in t.get('messages', [])]
    while l and not l[-1].strip(): l.pop()
    c = _DYE[str(t.get('color', 'black'))]; g = int(t.get('has_glowing_text', 0)); k = .5 if wood in _PALE and not g else 1; c = (255, 244, 214) if c == 0xFFFFFF else (255, 214, 70) if c == 0xFFFF00 else (c >> 16, c >> 8 & 255, c & 255)
    return '\n'.join(l), tuple(int(v * k) for v in c), 15 if g else 0


def sign(sid, d, pos):
    """Board and letters of a sign standing at pos, as placed() gives them."""
    n, p = bl.STATE_NAME[sid], bl.STATE_PROPS[sid]; hang = 'hanging_sign' in n; wall = '_wall_' in n; wood = n.replace('_wall', '').replace('_hanging_sign', '').replace('_sign', ''); R = models._rot('y', -(_TURN[p['facing']] if wall else int(p['rotation']) * 22.5)); c = np.array(pos) + .5; Z = np.zeros(3)
    if hang:
        t, S = 'signs/hanging/' + wood, (64, 32); chain = [(t, S, (6 * (i % 2), 6), (-1.5, 0, 0), (3, 6, 0), models._rot('y', (-45, 45)[i % 2]), np.array([(-5, 5)[i // 2], -6, 0]) / 16) for i in range(4)] + [(t, S, (6 * (i % 2), 6), (-1.5, 0, 0), (3, 6, 0), models._rot('y', (135, 225)[i % 2]), np.array([(-5, 5)[i // 2], -6, 0]) / 16) for i in range(0)]
        k = _made(f's/hang_{"wall" if wall else "mid" if p.get("attached") == "true" else "two"}_{wood}', [(t, S, (0, 12), (-7, 0, -1), (14, 10, 2), _I3, Z), *([(t, S, (0, 0), (-8, -6, -2), (16, 2, 4), _I3, Z)] if wall else []), *([(t, S, (14, 6), (-6, -6, 0), (12, 6, 0), _I3, Z)] if not wall and p.get('attached') == 'true' else chain)])
        o = c + (0, .125, 0); f, at, h = .015625 * .9, np.array([0, -.32, .073]), 9; out = [(k, R @ _FLIP, o, 0)]
    else:
        t, S = 'signs/' + wood, (64, 32); k = _made(f's/{"wall" if wall else "post"}_{wood}', [(t, S, (0, 0), (-12, -14, -1), (24, 12, 2), _I3, Z), *([] if wall else [(t, S, (0, 14), (-1, -2, -1), (2, 14, 2), _I3, Z)])])
        o = c + (R @ np.array([0, -.3125, -.4375]) if wall else 0); f, at, h = .015625 * 2 / 3, np.array([0, 1 / 3, .046666667]), 10; out = [(k, R @ _FLIP * (2 / 3), o, 0)]
    for side, Q in (('front_text', _I3), ('back_text', models._rot('y', 180))):
        l, col, lit = _written(d.get(side, {}), wood)
        if l.strip(): key, _ = text(l, col); rows = l.count('\n') + 1; g = f * min(1, (62 if hang else 92) / width(l), 4.2 / rows); out.append((key, R @ Q * g * 40, o + R @ Q @ (at + (0, 2 * h * f - rows * 10 * g, .002)), lit))
    return out


def _pot():
    F = models._rot('x', 180); p1, I = 'decorated_pot/decorated_pot_base', _I3; p2 = 'decorated_pot/decorated_pot_side'; v = lambda *q: np.array(q, float) / 16; Y = lambda y, z: models._rot('z', z) @ models._rot('y', y)
    return [(p1, (32, 32), (0, 0), (4.1, 17.1, 4.1), (7.8, 2.8, 7.8), F, v(0, 37, 16)), (p1, (32, 32), (0, 5), (4.8, 19.8, 4.8), (6.4, 1.4, 6.4), F, v(0, 37, 16)), (p1, (32, 32), (-14, 13), (0, 0, 0), (14, 0, 14), I, v(1, 16, 1)), (p1, (32, 32), (-14, 13), (0, 0, 0), (14, 0, 14), I, v(1, 0, 1)),
                         *[(p2, (16, 16), (1, 0), (0, 0, 0), (14, 16, 0), A, o) for A, o in ((Y(0, 180), v(15, 16, 1)), (Y(-90, 180), v(1, 16, 1)), (Y(90, 180), v(15, 16, 15)), (F, v(1, 16, 15)))]]


def pot(sid, pos):
    """A decorated pot without pictures."""
    return [(_made('s/pot', _pot()), _I3, np.array(pos, float), 0)]


def shelf(sid, d, pos):
    """What stands on a wall shelf."""
    R = models._rot('y', -_TURN[bl.STATE_PROPS[sid]['facing']]); low = int(d.get('align_items_to_bottom', 0)); out = []
    for it in d.get('Items', []):
        c = it.get('components', {}); k, s = item(str(c.get('minecraft:item_model', it['id'])), 'on_shelf', c, pos)
        if s.n: a, b = s.box(); out.append((k, R * .25, np.array(pos) + .5 + R @ np.array([(int(it['Slot']) - 1) * .3125, (-.25 if low else 0) + .25 * (-a[1] - (0 if low else (b[1] - a[1]) / 2)), -.25]), 0))
    return out


# ---------------------------------------------------------------- where an entity puts its shape
def placed(e):
    """(key, A, t, light 0-15 of its own) of a still display, item frame or painting; a list, since a frame holds a thing."""
    i = e['id'][10:]
    if i == 'painting':
        key, _, wd, hg = picture(str(e['variant'])); M = models._rot('y', -{0: 0, 1: 90, 2: 180, 3: 270}[int(e['facing'])]); X, Y, Z = (int(q) for q in e['block_pos'])
        return [(key, M, np.array([X + .5, Y + .5, Z + .5]) + M @ np.array([0 if wd % 2 else .5, 0 if hg % 2 else .5, -.5]), 0)]
    if i.endswith('item_frame'): return _frame(e)
    p = np.array([float(v) for v in e['Pos']]); yaw, pitch = [float(v) for v in e.get('Rotation', [0, 0])]; M = models._rot('y', -yaw) @ models._rot('x', pitch); tr = e['transformation']
    f4 = lambda q: [float(v) for v in tr[q]]; A = M @ see._q(f4('left_rotation')) @ np.diag(f4('scale')) @ see._q(f4('right_rotation')); lit = int(e['brightness']['block']) if 'brightness' in e else 0; t = p + M @ np.array(f4('translation'))
    if i == 'item_display':
        c = e['item'].get('components', {}); key, _ = item(str(c.get('minecraft:item_model', e['item']['id'])), e.get('item_display', 'none'), c, p); return [(key, A @ models._rot('y', 180), t, lit)]
    if i == 'block_display': return [(block(bl.state_of(e['block_state']['Name'][10:], e['block_state'].get('Properties')))[0], A, t, lit)]
    if i == 'text_display':
        l, c = _words(e['text']); c = _NAMED[c] if c in _NAMED else int(c[1:], 16); bg = int(e.get('background', 0)) & 0xFFFFFFFF; key, _ = text(l, (c >> 16 & 255, c >> 8 & 255, c & 255), bg if bg >> 24 > 127 else 0)
        return [(key, A, t, 15 if int(e.get('text_opacity', -1)) == -1 and 'brightness' in e else 0)]
    raise ValueError(i)


def _frame(e):
    """An item frame: wooden rim and back, and what is in it."""
    f = int(e['Facing']); X, Y, Z = (int(q) for q in e['block_pos']); M = {0: models._rot('x', 90), 1: models._rot('x', -90), 2: models._rot('y', 180), 3: _I3, 4: models._rot('y', -90), 5: models._rot('y', 90)}[f]; o = np.array([X + .5, Y + .5, Z + .5]) + M @ np.array([0, 0, -.5]); out = []
    if not int(e.get('Invisible', 0)):
        glow = e['id'].startswith('minecraft:glow'); key = 'frame_glow' if glow else 'frame'
        if key not in SHAPES:
            w, b = 'block/birch_planks', 'block/glow_item_frame' if glow else 'block/item_frame'; bx = lambda a, c, t: models._box(a, c, t); SHAPES[key] = Shape([([bx((3, 3, 0), (13, 13, .5), b), bx((2, 2, 0), (14, 3, 1), w), bx((2, 13, 0), (14, 14, 1), w), bx((2, 3, 0), (3, 13, 1), w), bx((13, 3, 0), (14, 13, 1), w)], {}, _I3, False, None)], off=np.array([-.5, -.5, 0]), centre=0.)
        out.append((key, M, o, 0))
    if 'Item' in e:
        c = e['Item'].get('components', {}); key, _ = item(str(c.get('minecraft:item_model', e['Item']['id'])), 'fixed', c, o); A = M @ models._rot('z', -45 * int(e.get('ItemRotation', 0))) @ models._rot('y', 180) * .5
        out.append((key, A, o + M @ np.array([0, 0, .0625 if not int(e.get('Invisible', 0)) else .03]), 0))
    return out
