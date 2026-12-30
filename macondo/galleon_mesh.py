"""The skin of the galleon: smooth planking, spars, sails, painted cabins and flowers, laid over the block ship as item models.

The blocks of zone_galleon carry the player; what he sees is made here of flat facets that may lean any way.  Everything is drawn in ship
coordinates (X forward of the sternpost, Y above the keel, Z to starboard, in blocks) and stands in the world leaning with the ship.
`Skin` collects facets and paints them all at once: a shade function gets flat arrays (P, N, u, v) and returns RGBA 0..255."""
import json
import math
import os
import zlib

import numpy as np
from PIL import Image

from . import props_b as pb, rp
from .galleon_props import _R

PAGE = 128
RAMPS = {k: v[:, :3].astype(float) for k, v in {**pb.RAMP, **_R}.items()}
RAMPS |= {k: np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in v.split()], float) for k, v in {
    'bleach': '4a4540 6d665d 928a7e b3ab9e cdc6b9 e2dcd0 f3efe6',                    # wood after a century of sun and dust
    'drift': '2e2a27 48423c 655d54 837a6f a0978b bcb4a8 d8d1c6',
    'oldoak': '1d1613 31261f 48382c 60493a 7a5f4a 957760 b0927a',
    'lime': '8a857a a8a397 c2bdb0 d6d2c6 e5e2d8 f0eee6 faf9f4',                      # whitewash
    'oxblood': '2c1210 471a17 65241f 832f28 9c4436 b4624f c98a75',
    'indigo': '10162b 1a2442 26345b 354876 4b6290 6b82a9 98abc6',
    'vellum': '6d5636 8f744b ae9161 c9ad7b dcc596 ebdab4 f6ebd0',
    'leaf2': '122413 1d3a1b 2b5526 3d7331 57933f 7bb157 a9cf7e',
    'fresh': '20401a 2f5f22 44822d 60a53c 84c253 aeda78 d6efab',
    'violet': '2a1450 432274 623598 8353b8 a57dd0 c7aae4 e6d8f5',
    'azure': '10295e 1b448c 2c66b4 4a8bd0 78b1e4 aad2f2 daeefb',
    'peach': '7a3420 a5512f cc7646 e59a68 f3ba90 fad6b8 fff0e0',
    'rose': '5d1230 8a1f47 b43661 d55c82 e98aa6 f6b8c8 fde3e8',
    'scarlet': '3a0509 660b10 971519 c42823 e04a34 f07a55 fbb08a',
    'sun': '7a4a08 a86c0c d3930f f0b81f fbd547 fee981 fff8cc',
    'milk': '9aa088 b9bfa4 d3d8c0 e6e9d8 f2f4e8 fafbf4 ffffff',
    'tin': '2e343a 47505a 636e79 828e99 a2adb6 c2cad0 e2e7ea',
    'soot': '0c0a0a 171312 241e1b 332a25 443832 584941 6f5e54'}.items()}


def noise(x, y, z=0.): return pb.noise(x, y, z)


def hsh(*q):
    """Even random number 0..1 for whole-number arrays."""
    s = 0.
    for k, v in enumerate(q): s = s + np.asarray(v, float) * (12.9898 + 65.233 * k)
    f = np.sin(s) * 43758.5453; return f - np.floor(f)


def ramp(name, t):
    """Colours at tones 0..6, in half steps so that it stays a drawing."""
    r = RAMPS[name]; t = np.clip(np.round(np.asarray(t, float) * 2.5) / 2.5, 0, len(r) - 1); i = np.minimum(t.astype(int), len(r) - 2); f = (t - i)[..., None]; return r[i] * (1 - f) + r[i + 1] * f


def rgba(c, a=255.): return np.concatenate([c, np.broadcast_to(np.asarray(a, float)[..., None] if np.ndim(a) else np.float64(a), c.shape[:-1] + (1,))], -1)


def mixin(c, m, d):
    """d where m, else c."""
    return np.where(np.asarray(m)[..., None], d, c)


def _unit(v): return v / max(np.linalg.norm(v), 1e-9)


MEMO = os.path.join(os.path.dirname(rp.PACK), 'galleon_models.json')                  # what is in the pack already: {'code': checksum of these modules, name: scale}
_here = os.path.dirname(os.path.abspath(__file__)); _code = zlib.crc32(b''.join(open(os.path.join(_here, n), 'rb').read() for n in ('galleon_mesh.py', 'galleon_skin.py', 'galleon_rooms.py', 'galleon_flora.py', 'galleon_props.py', 'galleon_shore.py', 'zone_galleon.py')))
_memo = {}


def recall():
    """Models painted by the same code before need not be painted again."""
    _memo.clear(); d = json.load(open(MEMO)) if os.path.exists(MEMO) else {}; _memo.update(d if d.get('code') == _code else {'code': _code})


def remember(): json.dump(_memo, open(MEMO, 'w'))


class Skin:
    def __init__(self, name, at, px=2., spin=False):
        """at: anchor in ship coordinates; px: texels per sixteenth of a block (2 = 32 to the block)."""
        self.name, self.at, self.px, self.q = name, np.asarray(at, float), px, []

    def facet(self, c, U, V, shade, two=False, uv=(0, 1, 0, 1), light=None, px=None):
        """Middle c, picture's right edge vector U, down edge vector V (made square to U)."""
        c, U, V = (np.asarray(a, float) for a in (c, U, V)); n = _unit(np.cross(U, -V)); x = _unit(U); y = np.cross(n, x); w, h = np.linalg.norm(U), abs(V @ y)
        if w < 1e-4 or h < 1e-4: return
        p = (px or self.px) * 16; tw, th = (0, 0) if isinstance(shade, tuple) else (min(PAGE, max(1, round(w * p))), min(PAGE, max(1, round(h * p)))); self.q.append((c, x, y, n, w, h, tw, th, shade, two, uv, light))

    def face(self, c, U, V, n, shade, **k):
        """facet() that looks towards n."""
        U, V = np.asarray(U, float), np.asarray(V, float); self.facet(c, U if np.cross(U, -V) @ np.asarray(n, float) > 0 else -U, V, shade, **k)

    def surface(self, f, us, vs, shade, two=False, over=.03, light=None, px=None, keep=None):
        """Skin over the points f(u, v): one facet per cell, a little larger than the cell so that no gap opens. keep(4 corners) drops cells."""
        P = [[np.asarray(f(u, v), float) for v in vs] for u in us]
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                a, b, c, d = P[i][j], P[i + 1][j], P[i][j + 1], P[i + 1][j + 1]
                if keep is not None and not keep(a, b, c, d): continue
                U = ((b + d) - (a + c)) / 2; V = ((c + d) - (a + b)) / 2
                if np.linalg.norm(np.cross(U, V)) < 1e-6: continue
                x = _unit(U); wu = max(np.linalg.norm(b - a), np.linalg.norm(d - c)); V = V - (V @ x) * x
                self.facet((a + b + c + d) / 4, x * wu * (1 + over), V * (1 + over), shade, two, (us[i], us[i + 1], vs[j], vs[j + 1]), light, px)

    def tube(self, pts, r, shade, n=6, light=None, px=None, caps=False):
        """Round spar or cord through points; r = radius or one per point."""
        pts = [np.asarray(p, float) for p in pts]; r = np.broadcast_to(np.asarray(r, float), (len(pts),))
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            t = _unit(b - a); s = _unit(np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0))); q = np.cross(t, s); R = (r[i] + r[i + 1]) / 2
            for k in range(n):
                g = (k + .5) * 2 * math.pi / n; o = s * math.cos(g) + q * math.sin(g); e = -s * math.sin(g) + q * math.cos(g); L = b - a + o * (r[i + 1] - r[i])
                w = np.cross(t, o); w = w * (1 if np.cross(b - a, -w) @ o > 0 else -1)
                self.facet((a + b) / 2 + o * R, L * 1.02, w * (2 * R * math.tan(math.pi / n) * 1.03), shade, False, (i, i + 1, k / n, (k + 1) / n), light, px)

    def bar(self, a, b, w, h, shade, up=(0, 1, 0), light=None, px=None, ends=True):
        """Squared timber from a to b, w wide and h high (measured along `up`)."""
        a, b, up = (np.asarray(q, float) for q in (a, b, up)); t = _unit(b - a); s = _unit(np.cross(t, up)); u = np.cross(s, t); m = (a + b) / 2; L = b - a
        for n, V, d in ((u, s * w, h / 2), (-u, -s * w, h / 2), (s, -u * h, w / 2), (-s, u * h, w / 2)):
            V = V * (1 if np.cross(L, -V) @ n > 0 else -1); self.facet(m + n * d, L, V, shade, light=light, px=px)
        if ends:
            for n, c in ((t, b), (-t, a)): U = s * w; V = -u * h; U = U * (1 if np.cross(U, -V) @ n > 0 else -1); self.facet(c, U, V, shade, light=light, px=px)

    def block(self, a, b, shade, light=None, px=None):
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); m = (a + b) / 2; self.bar((a[0], m[1], m[2]), (b[0], m[1], m[2]), b[2] - a[2], b[1] - a[1], shade, light=light, px=px)

    def shift(self, i, d): self.q[i:] = [(c + np.asarray(d, float), *r) for c, *r in self.q[i:]]

    def turn(self, i, R, o=(0, 0, 0)):
        R, o = np.asarray(R, float), np.asarray(o, float); self.q[i:] = [(R @ (c - o) + o, R @ x, R @ y, R @ n, *r) for c, x, y, n, *r in self.q[i:]]

    def paint(self):
        """All pictures, one call per shade function."""
        by = {}; out = [None] * len(self.q)
        for i, q in enumerate(self.q):
            if not isinstance(q[8], tuple): by.setdefault(id(q[8]), (q[8], []))[1].append(i)
        for fn, ids in by.values():
            Ps, Ns, us, vs, sh = [], [], [], [], []
            for i in ids:
                c, x, y, n, w, h, tw, th, _, _, uv, _ = self.q[i]; a, b = np.meshgrid((np.arange(tw) + .5) / tw, (np.arange(th) + .5) / th); a, b = a.ravel(), b.ravel()
                Ps.append(c + (a[:, None] - .5) * w * x + (.5 - b[:, None]) * h * y); Ns.append(np.broadcast_to(n, (tw * th, 3))); us.append(uv[0] + (uv[1] - uv[0]) * a); vs.append(uv[2] + (uv[3] - uv[2]) * b); sh.append((th, tw))
            im = np.clip(np.asarray(fn(np.concatenate(Ps), np.concatenate(Ns), np.concatenate(us), np.concatenate(vs)), float), 0, 255).astype(np.uint8); k = 0
            for i, (th, tw) in zip(ids, sh): out[i] = im[k:k + th * tw].reshape(th, tw, 4); k += th * tw
        return out

    def write(self):
        """Writes the model; returns the scale at which it has to be shown (0 = nothing visible)."""
        if self.name in _memo and os.path.exists(os.path.join(rp.NS, 'models', 'item', self.name + '.json')): self.scale = _memo[self.name]; return self.scale
        ims = self.paint(); live = [i for i in range(len(ims)) if ims[i] is None or ims[i][..., 3].max() > 8]
        if not live: self.scale = _memo[self.name] = 0; return 0
        M = np.array([-16., 16., -16.]); C = {i: (self.q[i][0] - self.at) * M for i in live}; D = np.array([-1., 1., -1.]); far = 0.
        for i in live: c, x, y, n, w, h = self.q[i][:6]; far = max(far, float(np.abs(C[i]).max() + 8 * math.hypot(w, h)))
        k = min(1., 23.8 / far); order = sorted((i for i in live if ims[i] is not None), key=lambda i: (-ims[i].shape[0], -ims[i].shape[1])); pages, pos = [], {}; X = Y = rh = PAGE
        for i in order:
            h, w = ims[i].shape[:2]
            if X + w > PAGE: X, Y = 0, Y + rh; rh = h
            if Y + h > PAGE: pages.append(np.zeros((PAGE, PAGE, 4), np.uint8)); X = Y = 0; rh = h
            pages[-1][Y:Y + h, X:X + w] = ims[i]; pos[i] = (len(pages) - 1, X, Y, w, h); X += w
        for q, pg in enumerate(pages):
            m = pg[..., 3] > 0
            if m.any() and not m.all(): pg[~m, :3] = np.round(pg[m][:, :3].mean(0))
            used = pg[..., 3].any(1); s = PAGE
            while s > 16 and not pg[s // 2:, :, 3].any() and not pg[:, s // 2:, 3].any(): s //= 2
            pages[q] = pg[:s, :s]; rp.texture(f'item/{self.name}_{q}', pages[q])
        r4 = lambda v: [round(float(a), 4) for a in v]; el = []; tex = {str(g): f'item/{self.name}_{g}' for g in range(len(pages))}
        for i in live:
            _, x, y, n, w, h, tw, th, sh, two, _, light = self.q[i]
            if ims[i] is None: g, uv = 's' + sh[0][-1], sh[1]; tex[g] = 'item/' + sh[0]
            else: g, tx, ty, tw, th = pos[i]; t = 16 / pages[g].shape[0]; uv = [tx * t, ty * t, (tx + tw) * t, (ty + th) * t]
            o = C[i] * k + 8; w, h = w * 16 * k, h * 16 * k
            e = {'from': r4((o[0] - w / 2, o[1] - h / 2, o[2] - .02 * two)), 'to': r4((o[0] + w / 2, o[1] + h / 2, o[2])), 'faces': {'south': {'uv': r4(uv), 'texture': f'#{g}'}}}
            if two: e['faces']['north'] = {'uv': r4([uv[2], uv[1], uv[0], uv[3]]), 'texture': f'#{g}'}
            R = np.stack([x * D, y * D, n * D], 1); b = math.asin(max(-1, min(1, -R[2, 0]))); a, t = math.atan2(R[2, 1], R[2, 2]), math.atan2(R[1, 0], R[0, 0])            # R = Rz(t) Ry(b) Rx(a), the order of the client
            if abs(R[2, 0]) > .99999: a, t = math.atan2(-R[0, 1] * math.copysign(1, R[2, 0]), R[1, 1]), 0.
            q = [round(math.degrees(v), 3) for v in (a, b, t)]
            if any(q): e['rotation'] = {'origin': r4(o), 'x': q[0], 'y': q[1], 'z': q[2]}
            if light: e['light_emission'] = light
            el.append(e)
        rp.model(self.name, el, tex, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}}); self.scale = _memo[self.name] = 1 / k; self.pages = len(pages); return self.scale


# ------------------------------------------------------------------ painting tools (all work on flat arrays, lengths in blocks)
def grain(a, b, k=0.):
    """Wood grain, about -2..1.5: a along, b across."""
    return noise(a * 1.5, b * 17, k) * 1.1 + noise(a * 3.3, b * 34, k + 9) * .5 - 1.0 * (noise(a * 1.1, b * 26, k + 21) > .6)


def planks(a, b, w, seed=0., length=5.5, seam=.075, nails=1.):
    """Boards along a, w wide across b.  Returns tone (3 = middle), number of each board, dark-seam mask."""
    i = np.floor(b / w); f = b / w - i; L = length * (.7 + .6 * hsh(i, seed + 1.)); s = a / L + hsh(i, seed + 2.) * 9; j = np.floor(s); g = (s - j) * L; r = hsh(i, j, seed)
    t = 3.4 + (r - .5) * 1.5 + grain(a + 31 * r, b + 7 * r, seed + i * .37); seamed = (f < seam) | (g < .035); t = t + .7 * (f > .86) - .5 * (f < seam * 2.4)
    if nails: n = np.abs(a / nails - np.floor(a / nails) - .5) * nails < .035; t = t - 2.2 * (n & (np.abs(np.abs(f - .5) - .24) < .05))
    return np.where(seamed, t - 2.3, t), r, seamed


def worley(x, y, s, seed=0.):
    """Distance (in cells) to the nearest of scattered points, and that point's own random number."""
    X, Y = x / s, y / s; i, j = np.floor(X), np.floor(Y); best = np.full(X.shape, 9.); own = np.zeros(X.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = i + a, j + b; r = hsh(p, q, seed); d = np.hypot(p + .2 + .6 * hsh(p, q, seed + 3) - X, q + .2 + .6 * hsh(p, q, seed + 5) - Y); m = d < best; best = np.where(m, d, best); own = np.where(m, r, own)
    return best, own


def barnacles(c, m, a, b, seed=0.):
    """Petrified barnacles over the picture c where m (a field, > 0 = covered)."""
    d, r = worley(a, b, .2, seed); q = r < np.clip(m * 1.6, 0, .97); rim = (d < .47) & q; t = np.where(d < .13, 2.4, np.where(d < .22, 4., 5.2 - 1.6 * (d - .22) / .25)) + .7 * (r * 7 % 1 - .5) + .5 * noise(a * 9, b * 9, 3.)
    c = np.where((((d >= .47) & (d < .56)) & q)[..., None], c * .74, c); return mixin(c, rim, ramp('bleach', t))


def mossy(c, m, a, b, kind='moss', th=.0):
    """Moss cushions where the field m passes th; frayed rim."""
    q = m + .30 * noise(a * 4.2, b * 4.2, 7.) + .22 * noise(a * 11, b * 11, 8.); t = 2.2 + 1.5 * np.clip((q - th) * 2.2, 0, 1) + 1.1 * noise(a * 7, b * 7, 9.) + .8 * noise(a * 15, b * 15, 4.); c = np.where(((q > th - .07) & (q <= th))[..., None], c * .62, c); return mixin(c, q > th, ramp(kind, t))


def shade_over(c, k): return c * np.asarray(k)[..., None]
