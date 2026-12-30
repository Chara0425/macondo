"""People and pictures: every human figure (player skins), their hats and capes, and every painting of the map.

    import macondo.people as people
    people.build()                                             # writes all textures into the pack, returns the painting list
    people.put(w, 12, 69, -30, 'ursula', yaw=90)               # a figure with its right size, hat, cape and tool in hand
    people.put(w, 12, 69.5, -30, 'pilar_old', sit=True)        # sitting; y is then the height of the seat

Skins are drawn on unrolled strips: the body strip is 24 wide (right side 0-3, front 4-11, left side 12-15, back 16-23) and 24 high
(torso 0-11, legs 12-23), so a dress or a coat runs round the figure in one piece. Tones are steps 0..6 of a hue-shifted ramp, 3 = the cloth itself.
"""
import math
from .paths import font as font_of
import os
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import es, nbt, rp


# ================================================================== colour
def _lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def _gam(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


_M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
_M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
_I1, _I2 = np.linalg.inv(_M1), np.linalg.inv(_M2)


def _rgb8(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def _oklab(rgb): return np.cbrt(_lin(np.asarray(rgb, float) / 255) @ _M1.T) @ _M2.T
def _unlab(lab): return np.clip(_gam(np.clip((np.asarray(lab) @ _I2.T) ** 3 @ _I1.T, 0, 1)) * 255, 0, 255)


def ramp(col, spread=1., kind='cloth'):
    """Seven tones round a colour: shadows drift to violet (skin: to red), lights to yellow."""
    L, a, b = _oklab(_rgb8(col)); out = []
    for i in range(7):
        k = (i - 3) * spread; j = abs(k)
        if k < 0:
            l = L * (1 - .125) ** j; h, m = (math.radians(20), .006) if kind == 'skin' else (math.radians(295), .007)
        else:
            l = L + (1.02 - L) * .125 * j; h, m = (math.radians(78), .006) if kind == 'skin' else (math.radians(88), .007)
        m *= min(1, .25 + L * 1.1)
        c = 1 - .05 * j if k > 0 else (l / L) ** (.75 if kind == 'skin' else .4)
        out.append([l, a * c + m * j * math.cos(h), b * c + m * j * math.sin(h)])
    return _unlab(np.array(out)).round()


# ================================================================== the skin sheet, unrolled
def _faces(u, v, w, h, d, order):
    """Index arrays of side faces of a box whose sheet corner is (u, v)."""
    x0 = {'r': (u, d), 'f': (u + d, w), 'l': (u + d + w, d), 'b': (u + 2 * d + w, w)}
    xs = np.concatenate([np.arange(x0[c][0], x0[c][0] + x0[c][1]) if c.islower() else np.arange(x0[c.lower()][0] + x0[c.lower()][1] - 1, x0[c.lower()][0] - 1, -1) for c in order])
    return np.repeat(np.arange(v + d, v + d + h)[:, None], len(xs), 1), np.repeat(xs[None], h, 0)


def _rect(u, v, w, h, flip=False):
    xs = np.arange(u, u + w); xs = xs[::-1] if flip else xs
    return np.repeat(np.arange(v, v + h)[:, None], w, 1), np.repeat(xs[None], h, 0)


def _hs(*p): return np.hstack([q[0] for q in p]), np.hstack([q[1] for q in p])
def _vs(*p): return np.vstack([q[0] for q in p]), np.vstack([q[1] for q in p])


class View:
    """Part of the sheet, unrolled. Coordinates run round the body, x wraps."""
    def __init__(self, sk, *idx): self.sk, self.idx = sk, idx; self.h, self.w = idx[0][0].shape

    def dot(self, x, y, m, l=3):
        x %= self.w
        for yy, xx in self.idx:
            if m is None: self.sk.M[yy[y, x], xx[y, x]] = -1
            else: self.sk.M[yy[y, x], xx[y, x]] = self.sk.id[m]; self.sk.V[yy[y, x], xx[y, x]] = l

    def fill(self, m, x0=0, y0=0, x1=None, y1=None, l=3):
        for y in range(y0, (self.h - 1 if y1 is None else y1) + 1):
            for x in range(x0, (self.w - 1 if x1 is None else x1) + 1): self.dot(x, y, m, l)
        return self

    def add(self, x, y, rows, k=1.):
        """Shift tones: = -2, - -1, , -.5, ' +.5, + +1, * +2."""
        d = {'=': -2, '-': -1, ',': -.5, "'": .5, '+': 1, '*': 2}
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c in d:
                    for yy, xx in self.idx: self.sk.V[yy[y + j, (x + i) % self.w], xx[y + j, (x + i) % self.w]] += d[c] * k
        return self

    def tone(self, d, x0=0, y0=0, x1=None, y1=None):
        for y in range(y0, (self.h - 1 if y1 is None else y1) + 1):
            for x in range(x0, (self.w - 1 if x1 is None else x1) + 1):
                for yy, xx in self.idx: self.sk.V[yy[y, x % self.w], xx[y, x % self.w]] += d
        return self

    def art(self, x, y, rows, m=None, /, **leg):
        """Pixel picture: digits are tones of material m, letters come from leg or the face legend, '.' keeps, '_' erases."""
        L = {**self.sk.leg, **leg}
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c in '. ': continue
                if c == '_': self.dot(x + i, y + j, None)
                elif c.isdigit(): self.dot(x + i, y + j, m or 'skin', int(c))
                else:
                    t = L[c]; self.dot(x + i, y + j, *(t if isinstance(t, tuple) else (t, 3)))
        return self


class Skin:
    """One figure. Views: h/H head strip (right 0-7, front 8-15, left 16-23, back 24-31) base/overlay, ht/Ht crown, hb jaw;
    b/B body strip with legs, bt/Bt shoulders, fb soles; a/A both arms mirrored, ar al Ar Al one arm (outer 0-3, front 4-7, inner 8-11, back 12-15), at/At arm tops, ab hands."""
    def __init__(self, name):
        self.name = name; self.rng = np.random.default_rng(zlib.crc32(name.encode()))
        self.M, self.V, self.alpha = -np.ones((64, 64), int), np.full((64, 64), 3.), np.full((64, 64), 255)
        self.id, self.mats, self.leg = {}, [], {}
        V = lambda *i: View(self, *i)
        for lay, dx, dy in (('b', 0, 0), ('o', 32, 16)):
            hd = _faces(dx, 0, 8, 8, 8, 'rflb'); up = lambda n: n if lay == 'b' else n.upper()
            setattr(self, up('h'), V(hd)); ht = up('h') + 't'
            setattr(self, ht, V(_rect(8 + dx, 0, 8, 8))); setattr(self, up('h') + 'b', V(_rect(16 + dx, 0, 8, 8)))
            tor = _faces(16, 16 + dy, 8, 12, 4, 'rflb')
            R = lambda c, dy=dy: _faces(0, 16 + dy, 4, 12, 4, c)
            lx, ly = (16, 48) if lay == 'b' else (0, 48)
            Lg = lambda c, lx=lx, ly=ly: _faces(lx, ly, 4, 12, 4, c)
            legs = _hs(R('r'), R('f'), Lg('f'), Lg('l'), Lg('b'), R('b'))
            setattr(self, up('b'), V(_vs(tor, legs)))
            setattr(self, up('b') + 't', V(_rect(20, 16 + dy, 8, 4))); setattr(self, up('f') + 'b', V(_hs(_rect(8, 16 + dy, 4, 4), _rect(lx + 8, ly, 4, 4))))
            setattr(self, up('w') + 'b', V(_rect(28, 16 + dy, 8, 4)))
            setattr(self, up('l') + 'i', V(R('l'), Lg('r'))); setattr(self, up('l') + 't', V(_rect(4, 16 + dy, 4, 4), _rect(lx + 4, ly, 4, 4)))
            ax, ay = (32, 48) if lay == 'b' else (48, 48)
            ar, al = _faces(40, 16 + dy, 4, 12, 4, 'rflb'), _faces(ax, ay, 4, 12, 4, 'LFRB')
            setattr(self, up('a'), V(ar, al)); setattr(self, up('a') + 'r', V(ar)); setattr(self, up('a') + 'l', V(al))
            setattr(self, up('a') + 't', V(_rect(44, 16 + dy, 4, 4), _rect(ax + 4, ay, 4, 4, True)))
            setattr(self, up('a') + 'b', V(_rect(48, 16 + dy, 4, 4), _rect(ax + 8, ay, 4, 4, True)))

    def mat(self, name, col, grain='cloth', spread=1.):
        self.id[name] = len(self.mats); self.mats.append((ramp(col, spread, 'skin' if grain == 'skin' else 'cloth'), grain)); return name

    def mats_(self, **k):
        for n, v in k.items(): self.mat(n, *(v if isinstance(v, tuple) else (v,)))

    # ---- light and colour
    def image(self, slim=False):
        M, V = self.M, self.V.copy(); r = self.rng
        noise = r.uniform(-.5, .5, (64, 64)); yy, xx = np.mgrid[0:64, 0:64]
        # overlay pieces catch light on their upper edge and throw a shadow on what lies under their lower edge
        for lo, up in ((self.h, self.H), (self.b, self.B), (self.ar, self.Ar), (self.al, self.Al)):
            ly, lx = lo.idx[0]; oy, ox = up.idx[0]; O = M[oy, ox] >= 0
            free_above = np.vstack([np.ones((1, O.shape[1]), bool), ~O[:-1]]); free_below = np.vstack([~O[1:], np.zeros((1, O.shape[1]), bool)])
            V[oy, ox] += np.where(O & free_above, .5, 0) - np.where(O & free_below, .45, 0)
            sh = np.vstack([np.zeros((1, O.shape[1]), bool), O[:-1]]) & ~O
            V[ly, lx] -= np.where(sh, .9, 0)
            h = O.shape[0]; g = np.linspace(.35, -.45, h)[:, None]
            soft = .5 if h == 8 else 1.
            V[ly, lx] += g * soft; V[oy, ox] += g * soft
            if O.shape[1] == 24:
                e = np.zeros(24); e[[4, 11, 16, 23]] = -.35; e[[0, 3, 12, 15]] = -.2
                V[ly, lx] += e; V[oy, ox] += e
            if O.shape[1] == 16:
                e = np.zeros(16); e[[7, 12]] = -.35; e[8:12] = -.8; V[ly, lx] += e; V[oy, ox] += e
        for vw, d in ((self.bt, .4), (self.Bt, .4), (self.at, .4), (self.At, .4), (self.ht, .4), (self.Ht, .4), (self.hb, -1.3), (self.ab, -.6), (self.li, -1.2), (self.Li, -1.2), (self.fb, -1)):
            for iy, ix in vw.idx: V[iy, ix] += d
        out = np.zeros((64, 64, 4), np.uint8)
        for i, (R, g) in enumerate(self.mats):
            q = M == i; n = noise * {'cloth': .22, 'linen': .2, 'coarse': .6, 'velvet': .1, 'leather': .7, 'skin': .1, 'hair': .4, 'straw': .4, 'flat': 0, 'metal': .3, 'dirty': 1.2}[g]
            if g == 'linen': n = n + np.where(xx % 2, .12, -.12)
            if g == 'coarse': n = n + np.where((xx + yy) % 2, .3, -.3)
            if g == 'hair': n = n + (np.sin(xx * 2.7 + zlib.crc32(self.name.encode()) % 7) * .45)
            if g == 'straw': n = n + np.where((xx + 2 * yy) % 4 < 2, .35, -.35)
            v = V if g != 'flat' else np.full((64, 64), 3.) + (self.V - 3)
            t = np.clip(np.floor(v + n + .5), 0, 6).astype(int)
            out[q, :3] = R[t[q]]; out[q, 3] = self.alpha[q]
        im = Image.fromarray(out)
        if slim:
            s = im.copy()
            for u, v in ((40, 16), (40, 32), (32, 48), (48, 48)):
                s.paste((0, 0, 0, 0), (u, v, u + 16, v + 16)); p = im.crop((u, v, u + 16, v + 16)); keep = [0, 1, 3] if (u, v) in ((40, 16), (40, 32)) else [0, 2, 3]
                col = lambda a, b: s.paste(p.crop((a, 4, a + 1, 16)), (u + b, v + 4))
                for i in range(4): col(i, i)
                for i, k in enumerate(keep): col(4 + k, 4 + i)
                for i in range(4): col(8 + i, 7 + i)
                for i, k in enumerate([3 - k for k in keep][::-1]): col(12 + k, 11 + i)
                for i, k in enumerate(keep):
                    s.paste(p.crop((4 + k, 0, 5 + k, 4)), (u + 4 + i, v)); s.paste(p.crop((8 + k, 0, 9 + k, 4)), (u + 7 + i, v))
            im = s
        return im


# ================================================================== previewer
def _parts(slim=False, ov=True):
    """(x0, y0, z0, w, h, d, u, v, inflate) of every box; x to the viewer's right, z towards the viewer, feet at y 0."""
    a = 3 if slim else 4
    base = [(-4, 24, -4, 8, 8, 8, 0, 0, 0), (-4, 12, -2, 8, 12, 4, 16, 16, 0), (-4 - a, 12, -2, a, 12, 4, 40, 16, 0), (4, 12, -2, a, 12, 4, 32, 48, 0), (-4, 0, -2, 4, 12, 4, 0, 16, 0), (0, 0, -2, 4, 12, 4, 16, 48, 0)]
    over = [(-4, 24, -4, 8, 8, 8, 32, 0, .5), (-4, 12, -2, 8, 12, 4, 16, 32, .25), (-4 - a, 12, -2, a, 12, 4, 40, 32, .25), (4, 12, -2, a, 12, 4, 48, 48, .25), (-4, 0, -2, 4, 12, 4, 0, 32, .25), (0, 0, -2, 4, 12, 4, 0, 48, .25)]
    return base + (over if ov else [])


def _box_quads(x, y, z, w, h, d, u, v, g):
    x0, y0, z0, x1, y1, z1 = x - g, y - g, z - g, x + w + g, y + h + g, z + d + g; W, H, D = x1 - x0, y1 - y0, z1 - z0
    return [((x0, y1, z1), (W, 0, 0), (0, -H, 0), (u + d, v + d, w, h)), ((x0, y1, z0), (0, 0, D), (0, -H, 0), (u, v + d, d, h)),
            ((x1, y1, z1), (0, 0, -D), (0, -H, 0), (u + d + w, v + d, d, h)), ((x1, y1, z0), (-W, 0, 0), (0, -H, 0), (u + 2 * d + w, v + d, w, h)),
            ((x0, y1, z0), (W, 0, 0), (0, 0, D), (u + d, v, w, d)), ((x0, y0, z0), (W, 0, 0), (0, 0, D), (u + d + w, v, w, d))]


def figure(img, yaw=0, tilt=10, s=9, slim=False, overlay=True, extra=(), size=(26, 40), bg=(120, 128, 132), cy=16.5, arm=0, sit=False):
    """Picture of a skin as a standing figure. yaw 0 = its face, 90 = its left side, 180 = its back. s = pixels per skin pixel.
    extra: more quads (origin, u, v, (px, py, w, h) or (uv0, du, dv), texture array) in the same space, for hats and capes. arm: angle of the right arm; sit: legs forward as on a chair."""
    A = np.asarray(img.convert('RGBA')).astype(float)
    q = []; piv = _tr(0, 22, 0) @ _rot('x', arm) @ _tr(0, -22, 0)
    for bx in _parts(slim, overlay):
        for p, a, b, r in _box_quads(*bx):
            m = piv if arm and bx[6] == 40 else None
            if sit:                                                        # the game's riding pose
                r_ = bx[6] == 40; l_ = bx[1] == 12 and bx[3] != 8 and not r_; k = 1 if r_ or bx[0] < 0 else -1
                if r_ or l_: m = _tr(0, 22, 0) @ _rot('x', -36 + arm / 2 * r_) @ _tr(0, -22, 0)
                if bx[1] == 0: m = _tr(-1.9 * k, 12, 0) @ np.diag([1., -1., -1., 1.]) @ _rot('z', 4.5 * k) @ _rot('y', 18 * k) @ _rot('x', -81) @ np.diag([1., -1., -1., 1.]) @ _tr(1.9 * k, -12, 0)
            if m is not None: p, a, b = (m @ [*p, 1])[:3], m[:3, :3] @ a, m[:3, :3] @ b
            q.append((np.array(p, float), np.array(a, float), np.array(b, float), r, A))
    q += [(np.array(p, float), np.array(a, float), np.array(b, float), r, np.asarray(t, float)) for p, a, b, r, t in extra]
    ya, ti = math.radians(yaw), math.radians(tilt); W, H = int(size[0] * s), int(size[1] * s)
    d = np.array([math.sin(ya) * math.cos(ti), math.sin(ti), math.cos(ya) * math.cos(ti)]); rt = np.array([math.cos(ya), 0, -math.sin(ya)]); up = np.cross(d, rt)
    col, dep = np.tile(np.array(bg, float), (H, W, 1)), np.full((H, W), -1e9); hits = []
    gy, gx = np.mgrid[0:H, 0:W]; X, Y = (gx + .5) / s - size[0] / 2, size[1] / 2 - (gy + .5) / s
    for p, a, b, uv, T in q:
        n = np.cross(b, a); n /= np.linalg.norm(n)
        p2 = p - np.array([0, cy, 0]); P, U, V = [np.array([k @ rt, k @ up]) for k in (p2, a, b)]
        det = U[0] * V[1] - U[1] * V[0]
        if abs(det) < 1e-6: continue
        dx, dy = X - P[0], Y - P[1]; S, R = (dx * V[1] - dy * V[0]) / det, (dy * U[0] - dx * U[1]) / det
        m = (S >= 0) & (S < 1) & (R >= 0) & (R < 1); iy, ix = np.nonzero(m)
        if not len(iy): continue
        S, R = S[m], R[m]; (u0, v0), (ux, uy), (vx, vy) = uv if len(uv) == 3 else (uv[:2], (uv[2], 0), (0, uv[3])); c = T[np.clip(v0 + S * uy + R * vy, 0, T.shape[0] - 1e-3).astype(int), np.clip(u0 + S * ux + R * vx, 0, T.shape[1] - 1e-3).astype(int)]
        z = p2 @ d + S * (a @ d) + R * (b @ d); k = c[:, 3] > 2
        nn = n if n @ d > 0 else -n; lit = min(1, .42 + .6 * max(0, nn @ np.array([.16, .8, .57])) + .6 * max(0, nn @ np.array([-.16, .8, -.57]))) if abs(nn[1]) < .9 else 1.
        hits.append((iy[k], ix[k], z[k], c[k, :3] * lit, c[k, 3] / 255))
    order = [[], []]
    for hh in hits: order[0 if hh[4].min(initial=1) > .99 else 1].append(hh)
    for iy, ix, z, c, al in order[0]:
        o = z > dep[iy, ix]; col[iy[o], ix[o]] = c[o]; dep[iy[o], ix[o]] = z[o]
    for iy, ix, z, c, al in sorted(order[1], key=lambda t: t[2].mean()):
        o = z > dep[iy, ix] - 1e-6; col[iy[o], ix[o]] = col[iy[o], ix[o]] * (1 - al[o, None]) + c[o] * al[o, None]; f = al[o] > .9; dep[iy[o][f], ix[o][f]] = z[o][f]
    return Image.fromarray(col.clip(0, 255).astype(np.uint8))


# ================================================================== wardrobe (all work on a Skin; m = material name)
PEOPLE = {}

SKIN = {'ivory': '#f0cbb0', 'pale': '#e8bd9c', 'olive': '#d9a983', 'wheat': '#cd976d', 'tan': '#bd8359', 'brown': '#a06a47', 'cinnamon': '#b0754c', 'copper': '#aa6a48', 'dark': '#7a4c34', 'ebony': '#623b28',
        'pink': '#eeb59c', 'ruddy': '#e09c7c', 'sallow': '#d3b08a', 'ash': '#d6bfa6'}

F_SHIRT = ["........", "'+....+'", ".++..++.", "-.+..+.-", ".-....-.", "..-..-..", "'......'", "+'....'+", ".+-..-+.", "..-..-..", ".-.''.-.", "-..--..-"]
B_SHIRT = ["........", "'++''++'", "'+.''.+'", ".-....-.", ".--..--.", "..-..-..", "..'..'..", ".''..''.", ".'-..-'.", ".--..--.", "..-''-..", "-..--..-"]
S_SHIRT = ["....", ".''.", ".'..", "....", "..-.", ".-..", "....", "..'.", ".''.", "....", "..-.", ".--."]
A_SHIRT = ["'++''++'....'++'", ".++..++.....'++.", ".'+..'+.....'+'.", "..'...'......'..", "--..--.......--.", ".--..--.....-..-", "'..-'..-....'..-", "'+..'+......'+..", ".'..-'......-'..", "-.--.-.-....-.--"]
_F = [".''..''.", "'+'..'+'", "'+'--'+'", "'+.--.+'", ".'.--.'.", "-..--..-", ".--..--.", "'..--..'", "'+.--.+'", ".'.--.'.", "-..--..-", ".-.--.-."]
_B = ["...''...", ".'+..+'.", "'+'--'+'", ".'.--.'.", ".-.--.-.", "-..--..-", "'-.--.-'", "'..--..'", "'+.--.+'", ".'.--.'.", "..-..-..", "-..--..-"]
_S = ["....", ".'..", ".'..", ".'..", "....", "..-.", ".-..", "....", ".'..", ".'..", "..-.", ".-.."]
L_TROU = [_S[i] + _F[i] + _S[i][::-1] + _B[i] for i in range(12)]


def flesh(s, tone, hair='#2a1c14', eyes='#4a2a18', lips=None, brow=.72):
    """Skin, hair and face colours, all bare skin laid down, fingers drawn."""
    c = SKIN.get(tone, tone); s.mat('skin', c, 'skin', .9); s.mat('hair', hair, 'hair', 1.25)
    mix = lambda t, k: '#%02x%02x%02x' % tuple(int(v) for v in _unlab(_oklab(_rgb8(c)) * (1 - k) + _oklab(_rgb8(t)) * k))
    s.mats_(lip=(lips or mix('#a83a34', .45), 'flat'), eye=(eyes, 'flat', 1.3), white=(mix('#f4f1ea', .86), 'flat', 1.), dark=(mix('#1a0c0a', .84), 'flat'), blush=(mix('#d0503c', .28), 'flat'), brow=(mix(hair, brow), 'flat', 1.))
    s.leg = dict(a=('hair', 0), b=('hair', 1), c=('hair', 2), d=('hair', 3), e=('hair', 4), f=('hair', 5), g=('hair', 6), w='white', v=('white', 2), u=('white', 1), i='eye', I=('eye', 4), k='dark', K=('dark', 4), m=('lip', 1), r='lip', R=('lip', 5),
                 q='blush', Q=('blush', 2), n=('brow', 2), N=('brow', 4), M=('brow', 4))
    s.h.fill('skin'); s.ht.fill('skin'); s.hb.fill('skin'); s.b.fill('skin'); s.bt.fill('skin'); s.a.fill('skin'); s.at.fill('skin'); s.ab.fill('skin'); s.li.fill('skin'); s.fb.fill('skin'); s.lt.fill('skin'); s.wb.fill('skin')
    s.a.add(0, 10, ["....'''.........", "-.-..-.-....-.-."]); s.a.add(0, 0, ["''++"] + ["....'.,."] * 3 + [".,'.,'.."])
    for x in (2, 21): s.h.art(x, 3, ["343", "424", ".2."])          # ears
    s.h.add(0, 6, ["......--", ".....,.,"]); s.h.add(16, 6, ["--......", ",.,....."]); s.h.add(24, 6, [".,,,,,,.", "--------"])


def face(s, rows, y=0): s.h.art(8, y, rows)


def hair(s, side=4, back=6, burn=5, front=None, over=True, m='hair', oy=0):
    """Hair on the skull: side/back = rows covered, burn = row the sideburns reach, over = also on the hat layer (volume)."""
    for v in (s.h, s.H) if over else (s.h,):
        for x in range(8):
            r = side + (1 if x < 3 else 0) if x < 6 else burn
            if x in (3, 4) and side < 6: r = min(r, 3)
            for y in range(min(r, 8)):
                if v is s.H and y >= r - (1 if x > 5 and r < 8 else 0): continue
                v.dot(x, y, m, 3); v.dot(23 - x, y, m, 3)
        for x in range(24, 32):
            for y in range(back if v is s.h else back - 1): v.dot(x, y, m, 3 - (y > back - 3) * .6)
    s.ht.fill(m); s.ht.add(0, 0, ["..''....", ".'++'...", ".+*+'.,.", "'++'....", ".''....,", "....,...", ".',.'.,.", "'.'+.'.,"])
    if over: s.Ht.fill(m); s.Ht.add(0, 0, [".''+''..", "'+**+'..", "'*++*'.,", "'+'.+'..", ".'...',.", ",.','.,.", "'.+.'+.,", "+'.+'.+'"])
    for v in (s.h, s.H) if over else (s.h,):                               # highlight band round the head
        v.add(0, 1, ["''+'''+." + "........" + ".+'''+''" + "'+''+'''"])
    if front: (s.H if over else s.h).art(8, oy, front)


def hang(s, rows, x0=16, w=8, m='hair', y=0, view=None):
    """Long hair falling over the back (body overlay), rows deep."""
    v = view or s.B
    for i in range(w):
        for j in range(rows - (1 if i in (0, w - 1) else 0) - (s.rng.random() < .35)): v.dot(x0 + i, y + j, m, 3.2 + (.8 if i % 3 == 1 else -.5 if i % 3 == 2 else 0) - j * .12)


def shirt(s, m, sleeve=10, neck='round', buttons=None, body=True, folds=1.):
    """Shirt on the base layer. sleeve = rows of arm covered; neck: round, open, high, v."""
    if body:
        s.b.fill(m, 0, 0, 23, 11); s.bt.fill(m); s.wb.fill(m)
        s.b.add(4, 0, F_SHIRT, folds); s.b.add(16, 0, B_SHIRT, folds); s.b.add(0, 0, S_SHIRT, folds); s.b.add(12, 0, [r[::-1] for r in S_SHIRT], folds)
        if neck == 'round': s.b.fill('skin', 6, 0, 9, 0); s.bt.fill('skin', 2, 1, 5, 3); s.b.tone(-.6, 6, 0, 9, 0)
        if neck == 'open': s.b.art(6, 0, ["2332", "3443", ".32.", ".2.."]); s.bt.fill('skin', 2, 1, 5, 3); s.b.add(5, 0, ["+....+", ".-..-.", "..-.+."])
        if neck == 'v': s.b.art(6, 0, ["2332", ".33."]); s.bt.fill('skin', 2, 1, 5, 3)
        if neck == 'high': s.bt.fill(m); s.b.add(5, 0, ["+++++*"])
    if sleeve:
        s.a.fill(m, 0, 0, 15, sleeve - 1); s.at.fill(m); s.a.add(0, 0, A_SHIRT[:sleeve], folds); s.at.add(0, 0, [".''.", "'++'", "'+*'", ".''."])
    if buttons:
        for y in range(1 if neck != 'open' else 4, 11, 2): s.b.dot(7, y, buttons, 4)
        for y in range(0 if neck != 'open' else 3, 12): s.b.tone(-.8, 8, y, 8, y)


def cuffs(s, m, y=9, h=1, l=3.6): s.A.fill(m, 0, y, 15, y + h - 1, l)


def rolled(s, m, y=4):
    """Rolled-up sleeve edge, two rows on the overlay."""
    s.A.fill(m, 0, y, 15, y + 1, 3.6); s.A.add(0, y, ["'+'.'+'.....'+'.", "-..--..-....-..-"])


def trousers(s, m, to=11, folds=1.):
    """Trousers from the waist (leg row 0) down to leg row `to`."""
    s.b.fill(m, 0, 12, 23, 12 + to); s.b.add(0, 12, L_TROU[:to + 1], folds * .8); s.lt.fill(m); s.li.fill(m, 0, 0, 7, to)
    for y in range(13, 13 + to): s.b.tone(-.45, 1, y, 1, y); s.b.tone(-.45, 14, y, 14, y)       # side seams


def hem_worn(s, y=11):
    """Frayed trouser ends with dust."""
    for x in range(24):
        if s.rng.random() < .45: s.b.dot(x, 12 + y, 'skin', 2.6)
        else: s.b.tone(-1, x, 12 + y, x, 12 + y)


def boots(s, m, h=5, sole='#1c1512', cuff=True, shine=True):
    """Leather boots h rows high; the overlay carries the shaft edge and the toe cap."""
    s.mat(m + '_sole', sole, 'flat'); y = 24 - h
    s.b.fill(m, 0, y, 23, 23); s.li.fill(m, 0, 12 - h, 7, 11); s.fb.fill(m + '_sole'); s.b.fill(m + '_sole', 0, 23, 23, 23); s.li.fill(m + '_sole', 0, 11, 7, 11)
    if cuff: s.B.fill(m, 0, y, 23, y, 3.8)
    s.B.fill(m, 4, 22, 11, 22); s.B.fill(m, 2, 22, 3, 22, 2.6); s.B.fill(m, 12, 22, 13, 22, 2.6)
    s.B.add(4, 22, ["'*'..'*'"]) if shine else None
    s.b.add(4, y + 1, (["'+.--.+'", ".+.--.+.", "'.,--,.'", ".,'--',.", ".+.--.+."] * 3)[:h - 2]); s.b.add(16, y + 1, [".'.--.'."] * (h - 2)); s.b.add(0, y + 1, (["..'.", ".,'.", "..,'"] * 4)[:h - 2]); s.b.add(12, y + 1, ([".'..", ".',.", "',.."] * 4)[:h - 2])


def shoes(s, m, sole='#1c1512', h=2):
    s.mat(m + '_sole', sole, 'flat'); s.b.fill(m, 0, 24 - h, 23, 23); s.b.fill(m + '_sole', 0, 23, 23, 23); s.fb.fill(m + '_sole'); s.B.fill(m, 4, 22, 11, 22); s.li.fill(m, 0, 12 - h, 7, 11)
    s.B.add(4, 22, ["'+..+'.."])


def barefoot(s, y=9, sandal=None):
    """Bare feet below the trouser end, toes in front; sandal = material of straps and sole."""
    s.b.fill('skin', 0, 12 + y, 23, 23, 2.7); s.b.add(4, 23, ["-'-'-'-'"]); s.b.add(4, 22, ["''..''.."]); s.li.fill('skin', 0, y, 7, 11)
    if sandal:
        s.fb.fill(sandal, l=2); s.b.fill(sandal, 0, 23, 3, 23, 2); s.b.fill(sandal, 12, 23, 23, 23, 2); s.B.art(4, 21, ["3......3", ".4.33.4.", "..3..3.."], sandal); s.B.art(16, 21, ["33333333"], sandal); s.B.dot(3, 21, sandal, 2.6); s.B.dot(12, 21, sandal, 2.6)


def belt(s, m, y=11, buckle=None, over=True):
    v = s.B if over else s.b
    v.fill(m, 0, y, 23, y); v.add(4, y, ["'..--..'"])
    if buckle: v.dot(7, y, buckle, 4.5); v.dot(8, y, buckle, 3)


def waistcoat(s, m, open_=False, back=None, lapel=True, buttons=None, bottom=10, y0=0):
    """Waistcoat on the body overlay, V-neck, points at the bottom."""
    s.B.fill(m, 0, y0, 23, bottom); s.Bt.fill(m, 0, 0, 1, 3); s.Bt.fill(m, 6, 0, 7, 3); s.Bt.fill(m, 0, 0, 7, 0)
    if back: s.B.fill(back, 16, y0, 23, bottom)
    s.B.add(4, 0, F_SHIRT[:bottom + 1], .7); s.B.add(16, 0, B_SHIRT[:bottom + 1], .7)
    if open_: s.B.fill(None, 7, 0, 8, bottom); s.B.fill(None, 6, 0, 9, 3); s.B.add(6, 3, [".", "+", "'", "+", "'", "+", "'"]); s.B.add(9, 3, [".", "+", "'", "+", "'", "+", "'"])
    else:
        s.B.art(6, 0, ["____", "____", "_{}_".replace('{', '_').replace('}', '_'), ".__."]); s.B.fill(None, 7, 3, 8, 3); s.B.add(6, 1, ["....", "....", "....", "+..+", ".+-."])
        s.B.art(4, bottom, ["...__..."])
        for y in range(4, bottom): s.B.tone(-.7, 8, y, 8, y)
        if buttons:
            for y in range(5, bottom, 2): s.B.dot(7, y, buttons, 4.5)
    if lapel: s.B.add(5, 0, ["+....+", "+....+", ".+..+.", ".-..-."])


def coat(s, m, open_=True, sleeves=True, length=12, lapel=None, buttons=None, vent=True, collar=None):
    """Jacket or coat on the overlay: length counted in strip rows (12 = hip, 16 = thigh, 20 = calf)."""
    s.B.fill(m, 0, 0, 23, length - 1); s.Bt.fill(m); s.Bt.fill(None, 2, 1, 5, 3)
    s.B.add(4, 0, F_SHIRT, .6); s.B.add(16, 0, B_SHIRT, .7)
    if length > 12: s.B.add(0, 12, L_TROU[:length - 12], .5)
    if sleeves:
        s.A.fill(m, 0, 0, 15, 9); s.At.fill(m); s.A.add(0, 0, A_SHIRT, .8); s.A.tone(-.8, 0, 9, 15, 9); s.At.add(0, 0, [".''.", "'++'", "'+*'", ".''."])
    lp = lapel or m
    if open_:
        s.B.fill(None, 7, 0, 8, length - 1); s.B.fill(None, 6, 0, 9, 2)
        s.B.art(5, 0, ["5....5", "5....5", "45..54", ".4..4."], lp); s.B.add(5, 3, ["-....-", ".-..-."])
        for y in range(5, length): s.B.tone(.5, 6, y, 6, y); s.B.tone(-.4, 9, y, 9, y)
    else:
        s.B.fill(None, 7, 0, 8, 1); s.B.art(6, 0, ["5__5", "4__4", ".45."], lp)
        for y in range(3, length): s.B.tone(-.9, 8, y, 8, y)
        if buttons:
            for y in range(3, min(length, 12), 2): s.B.dot(7, y, buttons, 5)
    if vent and length > 11:
        for y in range(9, length): s.B.tone(-1, 20, y, 20, y)
    if collar: s.B.fill(collar, 4, 0, 5, 0, 4); s.B.fill(collar, 10, 0, 11, 0, 4); s.B.fill(collar, 16, 0, 23, 0, 4)


SKIRT = [0, 1, 0, -1, 0, 1.2, .3, -1, 0, 1, -.6, -1, .4, 1, 0, -1.1, .2, 1, 0, -1, .6, 1, -.3, -1]


def skirt(s, m, y0=0, y1=11, over=True, flare=1., tiers=(), trim=None, shift=0):
    """Skirt round both legs, rows y0..y1 of the legs (y1 11 = to the ground), folds deepen downward."""
    for v in (s.b, s.B) if over else (s.b,):
        v.fill(m, 0, 12 + y0, 23, 12 + y1)
        for y in range(y0, y1 + 1):
            for x in range(24): v.tone(SKIRT[(x + shift + (y > 6) * (x % 5 == 2)) % 24] * flare * (.35 + .65 * (y - y0 + 1) / (y1 - y0 + 1)), x, 12 + y, x, 12 + y)
        for t in tiers: v.tone(-1.2, 0, 12 + t, 23, 12 + t); v.tone(.8, 0, 13 + t, 23, 13 + t)
        if trim:
            for t in trim if isinstance(trim, (list, tuple)) else [trim]: v.fill(t[0], 0, 12 + t[1], 23, 12 + t[1], 3.4); v.add(0, 12 + t[1], ["'.,." * 6])
    s.li.fill(m, 0, y0, 7, y1, 1.5); s.lt.fill(m); s.fb.fill(m, l=.5)


def bodice(s, m, sleeve=10, neck='high', waist=True):
    """Fitted top of a dress with darts and a waist line; sleeves gathered at shoulder and wrist."""
    s.b.fill(m, 0, 0, 23, 11); s.bt.fill(m); s.wb.fill(m)
    s.b.add(4, 0, [".'....'.", "'+'..'+.", "++'..'++", "'++,,++'", ".'+--+'.", "-.'--'.-", "-,.--.,-", ",'.--.',", "-.'..'.-", "..,..,..", ".',..,'.", "-..--..-"]); s.b.add(16, 0, B_SHIRT, .8)
    s.b.add(0, 2, [".-..", "..-.", ".-..", "-..-", ".,..", "..,."]); s.b.add(12, 2, ["..-.", ".-..", "..-.", "-..-", "..,.", ".,.."])
    if sleeve: s.a.fill(m, 0, 0, 15, sleeve - 1); s.at.fill(m); s.a.add(0, 0, ["'+'+'+'+....+'+'", "+*'++*'+....'+*'", ".+.'.+.,....,.+."] + A_SHIRT[3:max(3, sleeve)]); s.at.add(0, 0, ["'+'+", "+*+'", "'+*+", "+'+'"])
    if neck == 'round': s.b.fill('skin', 6, 0, 9, 0); s.bt.fill('skin', 2, 1, 5, 3); s.b.tone(-.6, 6, 0, 9, 0)
    if neck == 'square': s.b.fill('skin', 6, 0, 9, 1); s.bt.fill('skin', 2, 1, 5, 3); s.b.tone(-.6, 6, 0, 9, 0)
    if waist: s.b.tone(-.9, 0, 10, 23, 10)


def apron(s, m, bib=True, y1=8, pocket=True, straps=True, sash=None):
    """Apron on the overlay: bib, waistband tied at the back, skirt part down to leg row y1."""
    if bib:
        s.B.fill(m, 5, 3, 10, 9); s.B.add(5, 3, ["++''++", "'....'", ".'..'.", "..''..", ",....,", ".,..,."])
        if straps: s.B.fill(m, 5, 0, 5, 2, 3.4); s.B.fill(m, 10, 0, 10, 2, 3.4); s.Bt.fill(m, 1, 0, 1, 3); s.Bt.fill(m, 6, 0, 6, 3); s.B.art(17, 0, ["3....3", ".3..3.", "..33..", ".3..3.", "3....3"], m)
    s.B.fill(m, 4, 11, 11, 12 + y1); s.B.add(4, 11, ["........", "'+.'.+'.", ".+'.'+.,", "'.+..'+.", ".,'.,.'.", "'.,+'.,'", ".'.'+..-", "'+..'+..", ".'-.+'-.", "-'.-'.-'"][:y1 + 2])
    s.B.fill(sash or m, 0, 10, 23, 10, 3.5); s.B.add(0, 10, ["'.'.,...'...,.'.'..,..'."])
    if pocket: s.B.add(8, 14, ["***", "...", ",.,"]); s.B.tone(-.8, 8, 17, 10, 17); s.B.tone(-.7, 11, 14, 11, 16)
    s.B.art(18, 9, ["3..3", "4334", ".33.", "3..3", "3..3", "2..2"], sash or m)


def shawl(s, m, y1=4, arms=4, fringe=None, point=True, knot=True):
    """Shawl over the shoulders, longer in a point at the back, front ends crossed."""
    s.B.fill(m, 0, 0, 23, y1); s.Bt.fill(m); s.Bt.fill(None, 3, 2, 4, 3); s.A.fill(m, 0, 0, 15, arms); s.At.fill(m)
    s.B.add(4, 0, ["'+....+'", ".+'..'+.", "'.+'+..'", ".-.+-.-.", "'.-..-.'"][:y1 + 1]); s.A.add(0, 0, ["'+'''+''....'+'.", ".+-..+-.....-+..", "-.+'-.+.....+.-.", ".'-.+.-'....-'.+", "'.-'.-'.....'.-."][:arms + 1])
    s.B.fill(None, 7, 0, 8, 0)
    if point: s.B.art(16, y1 + 1, ["33333333", ".333333.", "..3333..", "...33..."], m); s.B.add(16, 1, ["'+.-'..+", ".'+-.+'.", "..'+.+..", "...++...", "..+..+.."])
    if knot: s.B.art(6, y1, ["3443", ".34.", "3..3", "2..3"], m)
    if fringe:
        for x in range(0, 24):
            y = y1 + 1 + (0 if not 16 <= x < 24 or not point else [1, 2, 3, 4, 4, 3, 2, 1][x - 16] - 0)
            if x % 2 == 0 and y < 23 and not (6 <= x <= 9): s.B.dot(x, y, fringe, 3)
        for x in range(16): s.A.dot(x, arms + 1, fringe if x % 2 == 0 else None, 3)


def hat(s, m, band=None, crown=3, brim=True, dent=False, brim_m=None):
    """Hat on the head overlay: crown rows, band, brim as a light upper and dark lower row. A 3D hat (HATS) hides it."""
    s.H.fill(m, 0, 0, 31, crown - 1); s.Ht.fill(m); s.H.add(0, 0, ["'''.'''." * 4])
    s.Ht.add(0, 0, ["''''''''", "'......'", "'.,--,.'", "'.-,,-.'", "'.-..-.'", "'.,++,.'", "'......'", "''++++''"] if dent else ["''''''''", "'.'++'.'", "''+..+''", "'+....+'", "'+....+'", "''+..+''", "'.'++'.'", "''''''''"])
    if band: s.H.fill(band, 0, crown - 1, 31, crown - 1)
    if brim: s.H.fill(brim_m or m, 0, crown, 31, crown, 4.2)


# ================================================================== the people
def who(id, zh, slim=False, scale=1., hand=None, hat=None, cape=None, sit=False):
    def deco(f): PEOPLE[id] = dict(draw=f, zh=zh, slim=slim, scale=scale, hand=hand, hat=hat, cape=cape, sit=sit); return f
    return deco


@who('jose_arcadio_old', '何塞·阿尔卡蒂奥·布恩迪亚', scale=1.14)
def _(s):
    flesh(s, 'tan', hair='#cfc8ba', eyes='#5a4326'); s.mats_(shirt=('#c9b998', 'dirty'), trou=('#6d5a41', 'dirty'), rope=('#b08d55', 'coarse'))
    face(s, ["cdedcded", "d343343d", "33455433", "2NN33NN2", "3wk23kw3", "33144133", "cd3443dc", "dcdeedcd"])
    hair(s, side=7, back=8, burn=8, front=["efefefee", "e_____fe", "d______d", "d______d", "d______d"])
    s.H.art(8, 5, ["d______e", "ede__efe", "dfefeefd"]); s.H.fill('hair', 0, 5, 7, 7); s.H.fill('hair', 16, 5, 23, 7); s.H.fill('hair', 24, 5, 31, 7, 2.6)
    shirt(s, 'shirt', sleeve=8, neck='open'); trousers(s, 'trou', to=8); hem_worn(s, 8); barefoot(s, 9)
    hang(s, 4, 16, 8)
    s.B.art(4, 0, ["defeefed", "cefefefd", ".dfeefd.", ".cefefd.", "..dfed..", "..cedc..", "...dd..."])       # the beard
    s.b.art(9, 7, ["23", "3."]); s.b.art(18, 5, ["33", ".2"]); s.a.art(1, 5, ["3.", "33"]); s.b.art(5, 17, ["343", "232"]); s.b.art(9, 16, [".3"])   # holes
    s.B.fill('rope', 0, 8, 23, 8); s.B.fill('rope', 0, 10, 23, 10, 3.4); s.A.fill('rope', 0, 7, 15, 7); s.B.art(4, 8, ["45345435", "........", "53453545"], 'rope')


@who('jose_arcadio_young', '何塞·阿尔卡蒂奥·布恩迪亚', scale=1.1, hand='{id:"minecraft:iron_axe",count:1}')
def _(s):
    flesh(s, 'tan', hair='#33211a', eyes='#5c3a1c'); s.mats_(shirt=('#d8cbaa', 'linen'), trou=('#54483a', 'cloth'), vest=('#6b4a2f', 'leather'), belt=('#3a2418', 'leather'), brass=('#c79a3e', 'metal'), boot=('#46301f', 'leather'))
    face(s, ["bcccdccb", "c344443c", "34455443", "3nn33nn3", "3wi33iw3", "23344332", "c3b33b3c", "bccmmccb"])
    hair(s, side=5, back=7, burn=7, front=["dcedcedc", "ed_c__de", "c______d"]); s.H.art(8, 6, ["c______c", "bcd__dcb"]); s.H.fill('hair', 5, 6, 7, 7, 2.6); s.H.fill('hair', 16, 6, 18, 7, 2.6)
    shirt(s, 'shirt', sleeve=5, neck='open'); rolled(s, 'shirt', 4); trousers(s, 'trou', to=8); boots(s, 'boot', 5)
    waistcoat(s, 'vest', open_=True, bottom=9); belt(s, 'belt', 11, 'brass'); s.B.art(12, 11, ["332", ".32", ".3.", ".3.", ".2."], 'belt')
    s.b.add(4, 18, ["-.....-.", ".-..-..-"])


@who('ursula', '乌尔苏拉', slim=True, scale=.92)
@who('ursula_young', '乌尔苏拉（年轻时）', slim=True, scale=.95)
def _(s):
    young = s.name == 'ursula_young'; flesh(s, 'wheat', hair='#33231a' if young else '#8d8780', eyes='#3c2616'); s.mats_(dress=('#39405a', 'cloth'), dot=('#8d95ad', 'flat'), apron=('#d9ceb4', 'linen'), lace=('#e8e0cc', 'flat'), shoe=('#2b1f1a', 'leather'))
    face(s, ["cdeddedc", "d444444d", "34455443", "3nn33nn3", "3wk33kw3", "33344333", "333rr333", "23333332"] if young else ["cdeddedc", "de4444ed", "d345543d", "3NN33NN3", "3wk33kw3", "33244233", "323rr323", "23333332"])
    hair(s, side=6, back=6, burn=4, front=["defddfed", "ef____fe", "d______d"]); s.h.fill('skin', 24, 6, 31, 7, 2.4)
    s.H.art(25, 1, [".cddc.", "cefeec", "dffedd", "cedddc", ".cddc."]); s.Ht.art(1, 0, [".efge.", ".dfed."])         # the bun
    bodice(s, 'dress', sleeve=7); s.A.fill('dress', 0, 6, 15, 7, 3.4); skirt(s, 'dress'); shoes(s, 'shoe')
    s.b.fill('dress', 0, 22, 23, 23, 2); s.B.fill('dress', 0, 22, 23, 23, 2.2)
    for v in (s.b, s.B, s.a):
        for y in range(1, v.h - 1):
            for x in range(v.w):
                if (x * 2 + y * 3) % 7 == 0 and (y < 6 or v.h == 24) and not (v is s.B and y < 12): v.dot(x, y, 'dot', 3 - (y > 14) * .6)
    s.B.fill('lace', 5, 0, 10, 0, 4); s.B.dot(7, 0, 'dress', 2); s.B.dot(8, 0, 'dress', 1)
    apron(s, 'apron')


@who('ursula_blind', '乌尔苏拉（百岁之后）', slim=True, scale=.66)
def _(s):
    flesh(s, 'sallow', hair='#e4dfd6', eyes='#a9b7bb'); s.mats_(dress=('#4c4648', 'cloth'), shawl=('#8a7f86', 'coarse'), fr=('#a99ea3', 'flat'), shoe=('#3a302c', 'cloth'))
    s.mat('cloud', '#c3ccca', 'flat')
    face(s, ["defeeefd", "e323323e", "2232232d", "24322342", "2ci23ic2", "12322321", "23122132", "12333321"])
    s.h.art(8, 4, ["1.i..i.1"], i=('cloud', 3)); s.h.art(9, 4, ["K"], K=('cloud', 2)); s.h.art(14, 4, ["K"], K=('cloud', 2)); s.h.add(8, 5, [".-....-."])
    hair(s, side=6, back=7, burn=5, front=["efeffefe", "e_f__f_e", "d______d"]); s.H.art(25, 2, [".deed.", "dfeefd", "eefeed", ".deed."])
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress'); shoes(s, 'shoe'); s.b.fill('dress', 0, 22, 23, 22, 2)
    s.B.fill('dress', 0, 22, 23, 23, 2.)
    shawl(s, 'shawl', y1=5, arms=6, fringe='fr')
    for x in range(0, 24, 3): s.B.tone(.8, x, 2, x, 2); s.B.tone(.8, x + 1, 4, x + 1, 4)


@who('melquiades', '梅尔基亚德斯', scale=1.04, hat='raven', cape='gypsy')
def _(s):
    flesh(s, 'tan', hair='#4a4440', eyes='#3d4a34'); s.mats_(hat=('#1d1a20', 'velvet', 1.3), shirt=('#c9bd9c', 'linen'), vest=('#3f5238', 'velvet', 1.3), gold=('#c39a42', 'metal'), sash=('#7a2230', 'cloth'), trou=('#3b3238', 'cloth'), boot=('#2e2018', 'leather'), sil=('#aab0ae', 'metal'), feather=('#2a2c3a', 'cloth', 1.3))
    face(s, ["bcbccbcb", "c234432c", "23455432", "2NN33NN2", "2wi33iw2", "21344312", "cd2442dc", "dceccedc"])
    hair(s, side=8, back=8, burn=8, front=["________"] * 3); s.H.art(8, 3, ["d______d", "e______e", "de____ed", "cde__edc", "edcddcde"])
    for x in list(range(0, 8)) + list(range(16, 32)): s.H.fill('hair', x, 4, x, 7, 2 + (x * 7 % 3)); s.H.dot(x, 3, 'hair', 2)
    s.H.fill(None, 3, 7, 3, 7); s.H.fill(None, 20, 7, 20, 7); s.H.fill(None, 25, 7, 25, 7); s.H.fill(None, 29, 7, 29, 7)
    hat(s, 'hat', 'sash', crown=2, dent=True); s.H.art(0, 0, ["..45....", ".453...."], 'feather')
    shirt(s, 'shirt', sleeve=9, neck='open'); cuffs(s, 'shirt', 8, 2); trousers(s, 'trou', to=8); boots(s, 'boot', 5)
    for x in range(1, 24, 3): s.b.tone(.9, x, 12, x, 18)
    waistcoat(s, 'vest', open_=True, bottom=10); s.B.art(6, 3, ["g..g", "g..g", "g..g", "g..g", "g..g", "g..g", "g..g"], g=('gold', 3)); s.B.add(4, 3, ["'.", ".'", "+.", "-+", ".-"]); s.B.add(17, 2, ["..++..", ".+--+.", "+-..-+", ".+--+.", "..++.."])
    s.B.fill('sash', 0, 11, 23, 12); s.B.add(0, 11, ["+.-+.-'.+.-.+-.+-.'+.-.'", "-.+-.'-.-.+.-.+.-'.-.+-."]); s.B.art(9, 13, ["34", "32", "43", "2."], 'sash')
    s.B.art(5, 0, ["d.cc.d", ".edde.", "..dc.."]); s.a.art(4, 11, ["3.4."], 'gold'); s.B.art(7, 4, ["43"], 'sil')


@who('gypsy_giant', '吉卜赛巨人', scale=1.28)
def _(s):
    flesh(s, 'brown', hair='#241813', eyes='#2f1c10'); s.mats_(vest=('#3d2a22', 'leather', 1.2), trou=('#8c2f2a', 'cloth'), sash=('#d0a03c', 'cloth'), copper=('#d9824a', 'metal', 1.3), boot=('#3a2719', 'leather'), brac=('#4a2d1b', 'leather'))
    face(s, ["34555543", "34455443", "23444432", "1nn22nn1", "2wk22kw2", "33244233", "23344332", "1cemmec1"])
    s.ht.add(0, 0, ["..''....", ".'++'...", ".'+*+'..", "..'++'.."]); s.h.art(11, 5, ["55"], 'skin'); s.H.art(11, 6, ["oO"], o=('copper', 5), O=('copper', 2))
    s.H.art(8, 6, ["......"]); s.h.add(8, 7, ["--....--"]); s.h.add(0, 0, ["''++''''"]); s.h.add(16, 0, ["''++''''"])
    s.h.art(2, 5, [".o"], o=('copper', 4)); s.h.art(20, 5, ["o"], o=('copper', 4))
    s.b.add(4, 0, [".-.''.-.", "'++--++'", "+*+--+*+", "'++--++'", ".-+--+-.", "-.'--'.-", ".+.--.+.", "-.'--'.-", ".+.--.+.", "-.'--'.-", "........", "........"])
    s.b.art(6, 1, [".cc.", "c.cc", "cc.c", ".cc.", "..c.", ".c..", "..c.", ".cc.", "..c."], c=('hair', 3)); s.a.add(0, 1, ["'++'.++.....'++'", ".+*+.+*+....'++.", "'++'.++'....-+..", "-..--..-....-..-", "'++'.++.....'+'.", ".'+..'+......'.."])
    s.a.art(0, 4, [".c..c.c.....c..c", "c..c.c.......cc.", "..c...c.....c..."], c=('hair', 4))
    waistcoat(s, 'vest', open_=True, bottom=9, lapel=False); s.B.fill(None, 6, 0, 9, 9); s.B.add(5, 0, ["*....*"] + ["'....'"] * 9)
    s.A.fill('brac', 0, 7, 15, 9); s.A.add(0, 7, ["'+'+'+'+'.'.'+'+", "................", "-.-.-.-.-.-.-.-."])
    trousers(s, 'trou', to=8, folds=1.4); boots(s, 'boot', 4); s.B.fill('trou', 0, 13, 23, 19); s.B.add(0, 13, [L_TROU[i] for i in (1, 2, 3, 6, 7, 1, 2)], .9); s.B.tone(-.8, 7, 14, 8, 19); s.B.tone(-.8, 19, 14, 20, 19)
    s.B.fill('sash', 0, 10, 23, 12); s.B.add(0, 10, ["+.-+.-'.+.-.+-.+-.'+.-.'", ".+-.+-.'-.+.-'.-.+-.'-+.", "-.+-.'-.-.+.-.+.-'.-.+-."])


@who('gypsy_woman', '吉卜赛女人', slim=True)
def _(s):
    flesh(s, 'brown', hair='#1f1512', eyes='#2c1a0e', lips='#b02a30', brow=0.5); s.mats_(scarf=('#c8372f', 'cloth'), gold=('#e0b045', 'metal', 1.2), blouse=('#e8dcc0', 'linen'), bod=('#37604f', 'velvet', 1.2), sk1=('#c4382f', 'cloth'), sk2=('#e0a32e', 'cloth'), sk3=('#2f7a78', 'cloth'), shoe=('#3a2018', 'leather'))
    face(s, ["bcbccbcb", "c344443c", "33455433", "3nn33nn3", "3wk33kw3", "3q4334q3", "3q3rr3q3", "23344332"])
    hair(s, side=8, back=8, burn=8, front=["________"]); s.H.art(8, 2, ["c______c", "c______d", "d______c", "c______c", "d______d", "c______c"])
    s.H.fill('scarf', 0, 0, 31, 2); s.Ht.fill('scarf'); s.H.art(8, 2, ["33____33"], 'scarf'); s.H.art(9, 2, ["4.4.4.4"], 'gold'); s.H.art(8, 2, ["g.g..g.g"], g=('gold', 4)); s.H.add(0, 0, [".'+.'..'+.-.'.+.'.-+.'.+", "-.+'.-.+-.'.-+.'-.+.-.'."]); s.H.art(26, 2, ["3443", ".32.", ".33.", "3..3", "2..3"], 'scarf')
    s.H.dot(5, 6, 'gold', 5); s.H.dot(18, 6, 'gold', 5); s.H.dot(5, 7, 'gold', 3); s.H.dot(18, 7, 'gold', 3)
    shirt(s, 'blouse', sleeve=7, neck='open'); s.A.fill('blouse', 0, 0, 15, 6); s.A.add(0, 0, A_SHIRT, 1.2); s.At.fill('blouse')
    s.B.fill('bod', 0, 4, 23, 10); s.B.add(4, 4, F_SHIRT[4:], .7); s.B.art(7, 4, ["g.", ".g"] * 3, g=('gold', 4)); s.B.fill('blouse', 0, 3, 23, 3, 4); s.b.art(5, 1, ["g....g", ".g..g.", "..gg.."], g=('gold', 5)); hang(s, 5, 16, 8)
    skirt(s, 'sk1', 0, 3); skirt(s, 'sk2', 4, 7, shift=5); skirt(s, 'sk3', 8, 11, shift=2); s.B.fill('gold', 0, 23, 23, 23, 3); s.b.fill('gold', 0, 23, 23, 23, 2)
    for y in (15, 19): s.B.tone(-1.2, 0, y, 23, y); s.B.tone(.8, 0, y + 1, 23, y + 1)
    s.B.art(12, 11, ["33", "34", "32", "3."], 'sk2'); s.A.fill('gold', 0, 8, 15, 8)


@who('gypsy_man', '吉卜赛人')
def _(s):
    flesh(s, 'brown', hair='#1c1411', eyes='#35200f'); s.mats_(shirt=('#ded2b4', 'linen'), vest=('#8b2432', 'velvet', 1.2), gold=('#d9ab45', 'metal'), sash=('#2f6f73', 'cloth'), trou=('#2c2730', 'cloth'), boot=('#4a2f1e', 'leather'), ker=('#d78a2e', 'cloth'))
    face(s, ["bcbccbcb", "c344443c", "34455443", "2nn33nn2", "3wk33kw3", "33244233", "33abba33", "2abmmba2"])
    hair(s, side=6, back=7, burn=6, front=["cdcedcde", "dec_dedc", "c__d___d", "_______c"]); s.H.dot(5, 5, 'gold', 5)
    shirt(s, 'shirt', sleeve=10, neck='open'); s.A.fill('shirt', 0, 1, 15, 8); s.A.add(0, 1, A_SHIRT, 1.1); cuffs(s, 'shirt', 9, 1, 4.4); trousers(s, 'trou', to=7); boots(s, 'boot', 6)
    waistcoat(s, 'vest', open_=True, bottom=9); s.B.art(6, 3, ["g..g"] * 7, g=('gold', 3)); s.B.art(4, 4, ["g", ".", "g"], g=('gold', 4)); s.B.art(11, 4, ["g", ".", "g"], g=('gold', 4)); s.B.art(17, 2, ["..gg..", ".g..g.", "g....g", ".g..g.", "..gg.."], g=('gold', 3))
    s.B.fill('ker', 4, 0, 11, 0, 3.6); s.B.art(6, 0, ["3443", ".33.", ".2.."], 'ker'); s.B.fill('ker', 16, 0, 23, 0); s.B.fill('ker', 0, 0, 3, 0); s.B.fill('ker', 12, 0, 15, 0)
    s.B.fill('sash', 0, 10, 23, 11); s.B.add(0, 10, ["+.-+.-'.+.-.+-.+-.'+.-.'", "-.+-.'-.-.+.-.+.-'.-.+-."]); s.B.art(4, 12, ["33", "43", "3.", "2."], 'sash')


@who('aureliano_colonel', '奥雷里亚诺·布恩迪亚上校', scale=1.02)
def _(s):
    flesh(s, 'olive', hair='#1e1714', eyes='#3a2616'); s.mats_(drill=('#7f7c58', 'linen'), brass=('#8d8152', 'metal'), belt=('#3b2519', 'leather'), boot=('#241a15', 'leather', 1.2), gun=('#3a3d40', 'metal'), wood=('#6e4526', 'leather'))
    face(s, ["bccdccbb", "c344443c", "33455433", "2nn33nn2", "3wk33kw3", "2N3443N2", "23bNNb32", "123rr321"])
    s.h.add(8, 4, ["........", ",......,"]); hair(s, side=4, back=6, burn=5, front=["cdddeddc", "dc____cd"])
    shirt(s, 'drill', neck='high', folds=.8); trousers(s, 'drill', to=7); boots(s, 'boot', 6)
    coat(s, 'drill', open_=False, length=14, buttons='brass'); s.B.fill('drill', 5, 0, 10, 0, 4.4); s.B.fill('drill', 16, 0, 23, 0, 4.4); s.B.dot(7, 0, 'drill', 2); s.B.dot(8, 0, 'drill', 1); s.bt.fill('drill', 2, 1, 5, 3, 1.5)
    s.B.art(5, 4, ["454", "323"], 'drill'); s.B.dot(6, 5, 'brass', 4); s.B.art(9, 4, ["454", "323"], 'drill'); s.B.dot(10, 5, 'brass', 4)
    s.B.fill('belt', 0, 10, 23, 10); s.B.add(0, 10, ["'.,.'..,.'..'.,.'..,..'."]); s.B.art(7, 10, ["54"], 'brass')
    for k in range(10): s.B.dot(4 + min(7, k * 8 // 10), k, 'belt', 3.4 if k % 2 else 2.6)
    s.B.art(1, 11, ["333", "343", "232", "33.", "22."], 'belt'); s.B.art(1, 10, ["34", "5."], 'wood')


@who('aureliano_old', '奥雷里亚诺·布恩迪亚上校（老年）', cape='blanket')
def _(s):
    flesh(s, 'olive', hair='#a7a096', eyes='#3a2a1c'); s.mats_(shirt=('#b9b196', 'linen'), trou=('#4c4a45', 'cloth'), blk=('#6d3c33', 'coarse'), st=('#c2a877', 'coarse'), apr=('#6f4a2c', 'leather'), stitch=('#b08a58', 'flat'), slip=('#5b4636', 'cloth'), gold=('#e9bd4b', 'metal', 1.2))
    face(s, ["cddeedcd", "d234432d", "23233232", "2NN23NN2", "2wk23kw2", "23244232", "2cdeedc2", "1c2rr2c1"]); s.h.add(8, 5, [".-....-."])
    hair(s, side=4, back=6, burn=5, front=["dedfdeed", "dd____dd"])
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'slip')
    s.B.fill('apr', 4, 4, 11, 18); s.B.add(4, 4, ["*+++++++", "+'....'.", "+.'..'.-", ".'....'-", "'.-..-.-", ".,.--.,-", "+..''..-", "'.-..'.-", ".'..-..-", "'..-...-", ".,'..'.-", "'..,..,-", ".-..-.-=", ".,.-.,.-", "--------"]); s.B.fill('stitch', 5, 11, 10, 11, 2.6); s.B.art(8, 12, ["3", "3", "3"], 'stitch'); s.B.dot(9, 11, 'gold', 5); s.B.dot(10, 11, 'gold', 4)
    s.B.art(16, 9, ["3......3", ".33..33.", "...33...", "..3..3.."], 'apr')
    shawl(s, 'blk', y1=4, arms=6, point=False, knot=False); s.B.fill(None, 6, 0, 9, 5); s.Bt.fill(None, 2, 1, 5, 3)
    s.B.fill('blk', 16, 5, 23, 8)
    for y in (3, 6): s.A.fill('st', 0, y, 15, y, 3)
    for y in (3, 7): s.B.fill('st', 16, y, 23, y, 3)
    s.B.fill('st', 0, 3, 5, 3); s.B.fill('st', 10, 3, 15, 3); s.B.art(5, 0, ["5....5", "5....5", "4....4", "4....4", "3....3"], 'blk')


@who('jose_arcadio_giant', '何塞·阿尔卡蒂奥（长子）', scale=1.2)
def _(s):
    flesh(s, 'ruddy', hair='#2a1a12', eyes='#38261a'); s.mats_(sing=('#d6cdb8', 'linen'), trou=('#3a4358', 'cloth'), ink=('#6d6a72', 'flat', .8), red=('#a4564c', 'flat', .8), belt=('#4a2b18', 'leather'), brass=('#dcae4c', 'metal', 1.2), boot=('#33231a', 'leather'), copper=('#c9733c', 'metal'))
    face(s, ["ccdccdcc", "c444444c", "34555543", "3nnnnnn3", "3wk33kw3", "34344343", "33bccb33", "2b3mm3b2"])
    hair(s, side=4, back=5, burn=4, front=["dedeeded"]); s.h.tone(-.4, 9, 6, 14, 7)
    s.a.art(0, 0, ["................", ".rr..i.......i..", "rrrriii.....iii.", ".rr..i.......i..", "................", "iiiiiiiiiiiiiiii", "i.i.i.i.i.i.i.i.", "................", ".i...i.......i..", "i.i.i.i.....i.i."], i=('ink', 3), r=('red', 3))
    shirt(s, 'sing', sleeve=0, neck='open'); s.b.art(5, 0, ["342243", "334433", ".3i3i.", ".3ii3.", "..33.."], i=('ink', 3)); s.b.art(8, 1, ["g", ".", "."], g=('brass', 5)); s.bt.fill('skin'); s.bt.art(0, 0, ["i......i", ".i....i.", ".i....i.", "i......i"], i=('ink', 3)); s.bt.fill('sing', 1, 0, 2, 3); s.bt.fill('sing', 5, 0, 6, 3)
    s.b.fill('skin', 0, 0, 3, 2); s.b.fill('skin', 12, 0, 15, 2); s.b.fill('skin', 4, 0, 4, 1); s.b.fill('skin', 11, 0, 11, 1); s.b.fill('skin', 16, 0, 16, 1); s.b.fill('skin', 23, 0, 23, 1)
    trousers(s, 'trou', to=7, folds=1.2); boots(s, 'boot', 6); belt(s, 'belt', 10); belt(s, 'belt', 11); s.B.add(0, 10, ["++++++++++++++++++++++++", "------------------------"]); s.B.art(6, 10, ["4553", "3442"], 'brass')
    s.A.fill('copper', 0, 9, 15, 9); s.A.fill('copper', 0, 7, 15, 7)


@who('rebeca', '丽贝卡', slim=True, scale=.98)
def _(s):
    flesh(s, 'ivory', hair='#2b1d18', eyes='#33221a', lips='#b4545a', brow=0.5); s.mats_(dress=('#ece6da', 'linen', .9), lace=('#fbf7ee', 'flat', .8), sash=('#b9a8a0', 'cloth'), shoe=('#8f8478', 'cloth'), earth=('#7a4f33', 'dirty'))
    face(s, ["bccddccb", "b344443b", "33455433", "3nn33nn3", "3wk33kw3", "2wk33kw2", "323rr323", "22333322"]); s.h.art(9, 5, ["12....21"[1:7]], 'white')
    s.h.art(8, 5, ["2v4334v2"], v=('white', 1)); s.h.art(10, 5, ["K..K"], K=('eye', 4))
    hair(s, side=8, back=8, burn=8, front=["cdec_edc", "dc____cd", "c______c", "c______c", "_______c", "_______c"]); hang(s, 7, 16, 8); s.H.art(26, 2, ["4..4", "3443", ".33.", "3..3"], 'sash')
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', flare=.8, tiers=(5,), trim=[('lace', 6), ('lace', 11)]); s.li.fill('dress')
    s.B.fill('lace', 4, 0, 11, 0, 4); s.B.fill('lace', 16, 0, 23, 0, 4); s.B.art(5, 1, ["3.55.3", ".3553.", "..33..", "..5...", "..5..."], 'lace'); s.A.fill('lace', 0, 0, 15, 1, 3); s.A.add(0, 1, ["-.-.-.-.-.-.-.-."]); cuffs(s, 'lace', 9, 1, 3.4); s.B.fill('sash', 0, 10, 23, 10); s.B.art(18, 11, ["3443", "3..3", "3..3", "2..2"], 'sash')
    s.a.art(4, 11, ["ee.e"], e=('earth', 3)); s.b.art(4, 21, ["e.....e."], e=('dress', 1))


@who('rebeca_old', '丽贝卡（独居多年）', slim=True, scale=.88)
def _(s):
    flesh(s, 'ash', hair='#b7ada0', eyes='#4a3a34'); s.mats_(dress=('#b9ae98', 'dirty', .9), lace=('#d8cfba', 'coarse', .9), scarf=('#6f665e', 'coarse'), shoe=('#7f8a94', 'metal'), dust=('#a2937a', 'dirty'))
    face(s, ["d32232d2", "32333323", "22344322", "2N2332N2", "1vk32kv1", "1vk32kv1", "21222212", "13211231"])
    s.h.art(9, 4, ["wk..kw", "wK..Kw"], K=('eye', 3)); s.h.add(8, 4, ["-......-", "-......-"]); s.h.art(10, 6, ["1mm1"])
    hair(s, side=5, back=6, burn=4, front=None, over=False); s.ht.art(0, 0, ["d..33..d", ".3334.3.", "33443..d", "d3343.3.", "..333dd.", "3...33d3", "d33.3333", "33d33.3d"])
    s.H.fill('scarf', 0, 0, 31, 1); s.Ht.fill('scarf'); s.H.fill('scarf', 24, 2, 31, 5); s.H.fill('scarf', 0, 2, 3, 5); s.H.fill('scarf', 20, 2, 23, 5); s.H.art(8, 1, ["33____33", "3______3"], 'scarf'); s.H.add(0, 0, ["'.,'.'.,.'.'.,'.,.'.'.,."] * 5); s.H.art(9, 0, [".__...", "......"]); s.Ht.art(1, 5, ["__...", "_____", ".__.."]); s.H.art(26, 6, ["3443", ".22."], 'scarf')
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', tiers=(5,)); s.b.fill('shoe', 4, 23, 11, 23); s.B.fill(None, 0, 23, 23, 23); s.B.fill('lace', 0, 22, 23, 22)
    for x in range(24):
        if s.rng.random() < .35: s.B.dot(x, 22, None)
        if s.rng.random() < .3: s.B.dot(x, 21, None)
    s.B.fill('lace', 4, 0, 11, 1); s.B.fill('lace', 16, 0, 23, 1); s.B.art(5, 2, ["3.33.3", "..33..", "..3..."], 'lace'); s.A.fill('lace', 0, 8, 15, 9)
    for x in range(16):
        if x % 2: s.A.dot(x, 9, None)
    s.B.art(6, 5, ["2..1", ".1.."], 'dust')


@who('amaranta', '阿玛兰妲', slim=True)
def _(s):
    flesh(s, 'olive', hair='#2a211f', eyes='#33241a', lips='#9c4a48', brow=0.5); s.mats_(dress=('#2a272e', 'velvet', 1.25), jet=('#5a5866', 'metal', 1.2), gauze=('#17151a', 'coarse', 1.5), shoe=('#1c1716', 'leather'), grey=('#6d6664', 'flat'))
    face(s, ["cccddccc", "c344443c", "34455443", "3n2332n3", "3wk33kw3", "33244233", "323rr323", "23222232"]); s.h.add(8, 6, ["..-..-.."]); s.h.art(9, 3, ["2nn33nn2"[1:7]])
    hair(s, side=6, back=6, burn=4, front=["dedccded", "ed____de", "d______d"]); s.H.art(25, 2, [".dccd.", "cdeedc", "cdeedc", ".cddc."]); s.H.art(9, 0, ["g"], g=('grey', 3)); s.H.art(9, 1, ["g"], g=('grey', 3)); s.Ht.art(1, 4, ["g", ".g", "g.", "g."], g=('grey', 3))
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', flare=1.1); s.b.fill('shoe', 4, 23, 11, 23)
    s.B.fill('dress', 5, 0, 10, 0, 4); s.B.fill('dress', 16, 0, 23, 0, 4)
    for y in range(1, 10, 2): s.B.dot(7, y, 'jet', 4.5)
    s.B.art(5, 1, ["4....4", ".4..4.", ".4..4.", ".4..4."], 'dress'); s.B.fill('jet', 0, 10, 23, 10, 2); s.B.dot(7, 10, 'jet', 5); s.B.fill('dress', 0, 21, 23, 21, 4.5); cuffs(s, 'dress', 9, 1, 4.4)
    for v in (s.Ar, s.ar): v.fill('gauze', 0, 9, 15, 11, 2.6); v.add(0, 9, ["+.-.+.-.+.-.+.-.", ".+.-.+.-.+.-.+.-", "-.+.-.+.-.+.-.+."])
    s.ab.fill('skin'); s.Ab.idx = s.Ab.idx; View(s, s.Ab.idx[0]).fill('gauze', l=2); s.Ar.art(3, 7, ["33", ".3"], 'gauze')


@who('remedios_beauty', '美人儿蕾梅黛丝', slim=True)
def _(s):
    flesh(s, 'pale', hair='#3a2a20', eyes='#3f6a5c', lips='#c65f5c', brow=0.36); s.mats_(sack=('#b99a6a', 'coarse', .9), hem=('#8f744c', 'coarse'), stub=('#a98a72', 'flat'))
    face(s, ["34455443", "44555544", "44555544", "3n4444n3", "3ki44ik3", "3wI44Iw3", "4q3443q4", "334RR433"]); s.h.art(9, 3, ["4n44n4"]); s.h.art(9, 3, ["nN..Nn"])
    s.h.art(8, 4, ["3kk44kk3"], k=('brow', 2)); s.h.art(8, 5, ["3wi44iw3"]); s.h.art(11, 7, ["rr"])
    s.ht.add(0, 0, ["..''''..", ".'++++'.", "'+****+'", "'+****+'", "'+****+'", ".'++++'.", "..''''..", "..''''.."]); s.ht.tone(.2)
    for x in list(range(0, 8)) + list(range(16, 32)):
        for y in range(0, 4 if x < 24 else 6): s.h.tone(-.35, x, y, x, y)
    s.b.fill('sack', 0, 0, 23, 23); s.bt.fill('sack'); s.wb.fill('sack'); s.a.fill('sack', 0, 0, 15, 8); s.at.fill('sack'); s.b.add(4, 0, F_SHIRT, .7); s.b.add(16, 0, B_SHIRT, .7); s.a.add(0, 0, A_SHIRT, .7)
    skirt(s, 'sack', 0, 10, flare=.8); s.b.art(6, 0, ["3443", ".33."]); s.bt.fill('skin', 2, 1, 5, 3); s.b.fill('skin', 0, 23, 23, 23, 3); s.b.add(4, 23, ["-'-'-'-'"]); s.li.fill('skin', 0, 11, 7, 11); s.fb.fill('skin')
    s.B.fill('hem', 0, 22, 23, 22); s.A.fill('sack', 0, 7, 15, 8, 3.4); s.A.add(0, 8, ["----------------"]); s.B.fill('hem', 7, 2, 7, 4); s.B.fill('hem', 16, 0, 23, 0, 4)


@who('remedios_moscote', '蕾梅黛丝·摩斯科特', slim=True, scale=.8)
def _(s):
    flesh(s, 'ivory', hair='#4a3022', eyes='#4c8a5e', lips='#cc6c6c', brow=0.45); s.mats_(dress=('#f2ede2', 'linen', .8), lace=('#fffaf0', 'flat', .8), rib=('#d8a0a8', 'cloth'), shoe=('#e4ddd0', 'leather'), blossom=('#fff7e0', 'flat'), leaf=('#6d8a52', 'flat'), veil=('#fbf8f2', 'linen', .7))
    face(s, ["ccddddcc", "c344443c", "34455443", "3NN44NN3", "3wi44iw3", "3wk44kw3", "4q3443q4", "334rr433"]); s.h.art(9, 5, ["vI..Iv"], I=('eye', 5))
    hair(s, side=8, back=8, burn=7, front=["dedddded", "ed____de", "d______d", "d______d", "d______d"]); s.H.art(0, 0, ["bBbwbBbw" * 4], b=('leaf', 3), B=('blossom', 3), w=('blossom', 2)); s.H.art(8, 0, ["BbBwBbBw"], b=('leaf', 3), B=('blossom', 4), w=('blossom', 3))
    for x in list(range(0, 4)) + list(range(20, 32)): s.H.fill('veil', x, 1, x, 7, 3.4 if x % 3 else 2.4)
    s.B.fill('veil', 16, 0, 23, 13, 3.3)
    for x in range(16, 24): s.B.tone([0, .8, -.6, .3, .8, -.8, .5, 0][x - 16], x, 0, x, 13)
    yy, xx = s.B.idx[0]; s.alpha[yy[0:14, 16:24], xx[0:14, 16:24]] = 205; yy, xx = s.H.idx[0]
    for x in list(range(0, 4)) + list(range(20, 32)): s.alpha[yy[1:, x], xx[1:, x]] = 205
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', 0, 10, tiers=(3, 7), flare=.7); s.b.fill('shoe', 0, 23, 23, 23); s.B.fill('lace', 0, 22, 23, 22); s.B.fill('lace', 0, 15, 23, 15); s.B.fill('lace', 0, 19, 23, 19)
    s.B.fill('lace', 4, 0, 11, 1, 3.6); s.B.add(4, 1, [".-.-.-.-"]); s.B.fill('rib', 0, 10, 15, 10); s.B.art(6, 2, ["3443", ".33.", "3..3"], 'rib'); s.A.fill('lace', 0, 9, 15, 9); s.A.fill('dress', 0, 0, 15, 2, 4); s.A.add(0, 2, ["-.-.-.-.-.-.-.-."])


@who('pilar_ternera', '庇拉尔·特尔内拉', slim=True, scale=1.02)
def _(s):
    flesh(s, 'cinnamon', hair='#1f1511', eyes='#3a2212', lips='#b8383c', brow=0.5); s.mats_(blouse=('#e0862f', 'cloth'), flo=('#f3d9a0', 'flat'), sk=('#8f2f45', 'cloth'), apron=('#e6dabb', 'linen'), rose=('#d43c46', 'flat', 1.3), shoe=('#4a2e20', 'leather'), gold=('#e2b04a', 'metal'))
    face(s, ["bcddddcb", "c344443c", "34455443", "3nn33nn3", "3wk33kw3", "3q4444q3", "33wwww33", "233rr332"]); s.h.art(9, 6, ["rwwwwr"], w=('white', 4))
    hair(s, side=8, back=8, burn=8, front=["dedecded", "ede__ded", "dc____cd", "c______c", "d______d", "c______d"]); hang(s, 6, 16, 8); s.H.art(6, 2, ["rR", "Rr"], r=('rose', 3), R=('rose', 5)); s.H.dot(5, 6, 'gold', 5); s.H.dot(18, 6, 'gold', 5)
    shirt(s, 'blouse', sleeve=5, neck='open'); s.A.fill('blouse', 0, 0, 15, 4); s.A.add(0, 0, A_SHIRT, 1.2); s.At.fill('blouse'); s.A.fill('flo', 0, 4, 15, 4)
    for v in (s.A, s.b):
        for y in range(0, 10 if v is s.b else 4):
            for x in range(v.w):
                if (x * 3 + y * 5) % 11 == 0 and s.M[v.idx[0][0][y, x], v.idx[0][1][y, x]] == s.id['blouse']: v.dot(x, y, 'flo', 3)
    skirt(s, 'sk', trim=[('flo', 10)]); s.b.fill('shoe', 4, 23, 11, 23); apron(s, 'apron', bib=False, y1=7); s.B.art(5, 1, ["g....g", ".g..g.", "..gg.."], g=('gold', 4)); s.A.fill('gold', 0, 9, 15, 9)


@who('pilar_old', '庇拉尔·特尔内拉（一百四十五岁）', slim=False, scale=1.12, sit=True)
def _(s):
    flesh(s, 'cinnamon', hair='#e9e4da', eyes='#2f2018'); s.mats_(robe=('#7a2f4a', 'cloth', 1.1), flo=('#e2b75a', 'flat'), flo2=('#d8744a', 'flat'), shawl=('#d9cba6', 'coarse'), gold=('#e2b04a', 'metal'), slip=('#5a3a2c', 'cloth'))
    face(s, ["effeffee", "e233332e", "22322322", "2NN22NN2", "21k22k12", "23144132", "3122221", "31rmmr13"]); s.h.art(8, 6, ["32122123"]); s.h.add(8, 7, ["-......-"]); s.h.art(9, 4, ["ukddku"[:6]], d='skin', u=('white', 1))
    s.h.art(11, 4, ["22"]); hair(s, side=6, back=7, burn=5, front=["fgffgfgf", "ff____ff", "e______e"]); s.H.art(25, 1, [".fggf.", "fgggff", "efggfe", ".effe."]); s.Ht.art(1, 0, [".fggf.", ".effe."])
    shirt(s, 'robe', neck='open', folds=1.3); s.A.fill('robe', 0, 0, 15, 8); s.A.add(0, 0, A_SHIRT, 1.4); s.At.fill('robe'); s.A.fill('flo', 0, 8, 15, 8)
    skirt(s, 'robe', flare=1.2, trim=[('flo', 10)]); s.B.fill('robe', 0, 3, 23, 11); s.B.add(4, 3, F_SHIRT[3:]); s.B.add(16, 3, B_SHIRT[3:]); s.b.fill('slip', 4, 23, 11, 23); s.fb.fill('slip', l=1)
    for v in (s.B, s.A):
        for y in range(0, 21 if v is s.B else 8):
            for x in range(v.w):
                if (x * 5 + y * 3) % 13 == 0 and s.M[v.idx[0][0][y, x], v.idx[0][1][y, x]] == s.id['robe']: v.dot(x, y, 'flo', 3); v.dot(x + 1, y, 'flo2', 3)
    shawl(s, 'shawl', y1=2, arms=2, point=True, knot=False); s.B.art(6, 2, ["gg.g", ".gg."], g=('gold', 4)); s.a.art(4, 11, ["g.g."], g=('gold', 5))


@who('pietro_crespi', '皮埃特罗·克雷斯皮', slim=True, scale=1.02)
def _(s):
    flesh(s, 'pale', hair='#d8a84e', eyes='#4d7486', lips='#c9706a'); s.mats_(shirt=('#f2ece0', 'linen', .8), vest=('#4a6a86', 'velvet', 1.1), gold=('#e4b64e', 'metal', 1.2), trou=('#d9c9a6', 'cloth', .9), shoe=('#1f1a1c', 'leather', 1.4), crav=('#7a2f3a', 'cloth'), white2=('#f6f1e6', 'flat'))
    face(s, ["cdededdc", "d344443d", "34455443", "3NN44NN3", "3wi44iw3", "34344343", "343rr343", "23433432"])
    hair(s, side=6, back=7, burn=5, front=["egefgefe", "fdegfdef", "ef____ge", "d______e"])
    for y in range(6):
        for x in range(32):
            if (x + 2 * y) % 3 == 0 and s.M[s.H.idx[0][0][y, x], s.H.idx[0][1][y, x]] == s.id['hair']: s.H.tone(-1.3, x, y, x, y)
    for y in range(8):
        for x in range(8):
            if (x + 2 * y) % 3 == 0: s.Ht.tone(-1.2, x, y, x, y)
    shirt(s, 'shirt', neck='high'); s.A.fill('shirt', 0, 0, 15, 8); s.A.add(0, 0, A_SHIRT); s.At.fill('shirt'); s.A.fill('white2', 0, 9, 15, 9, 3); s.A.dot(1, 9, 'gold', 5)
    trousers(s, 'trou', to=9, folds=.5); shoes(s, 'shoe'); s.b.fill('white2', 0, 21, 23, 21, 2.4); s.B.add(4, 22, ["'*....*'"])
    waistcoat(s, 'vest', open_=False, bottom=11, buttons='gold', back='trou'); s.B.fill('vest', 16, 0, 23, 11, 2); s.B.add(16, 0, B_SHIRT, .6); s.B.art(18, 8, ["3443"], 'gold')
    s.B.art(4, 5, ["...", ".4..", "4..4"], 'vest'); s.B.art(8, 7, [".g.g", "..g."], g=('gold', 5)); s.B.art(6, 0, ["3443", "2332", ".43.", ".3.."], 'crav'); s.B.fill('white2', 5, 0, 5, 0); s.B.fill('white2', 10, 0, 10, 0)


@who('apolinar_moscote', '堂阿波利纳尔·摩斯科特', hand=None)
def _(s):
    flesh(s, 'olive', hair='#5b5048', eyes='#3b2a1c'); s.mats_(suit=('#e4dcc8', 'linen', .9), shirt=('#f3eee2', 'flat', .8), tie=('#2b2628', 'cloth'), gold=('#c9a24a', 'metal'), shoe=('#5a3a26', 'leather'), vest=('#d5cab0', 'linen'))
    face(s, ["cdddcddc", "c444444c", "34555543", "3nn33nn3", "3wk33kw3", "33244233", "33dccd33", "2d3rr3d2"])
    hair(s, side=5, back=6, burn=5, front=["edddcdee", "d______d"]); s.h.art(11, 7, ["mm"]); s.H.art(14, 0, ["d", "d"]); s.h.art(6, 4, ["e", "e"]); s.h.art(16, 4, ["e", "e"])
    shirt(s, 'shirt', neck='high'); s.b.fill('vest', 4, 3, 11, 11); trousers(s, 'suit', to=9); shoes(s, 'shoe')
    coat(s, 'suit', length=14); s.b.art(7, 0, ["34", "33", "32", "33", "22"], 'tie'); s.b.art(5, 0, ["5....5"], 'shirt'); s.b.dot(7, 6, 'gold', 4); s.b.dot(7, 8, 'gold', 4); s.B.art(9, 4, ["5"], 'shirt'); s.B.art(9, 8, ["-"[:0]]); s.b.art(8, 8, ["g."], g=('gold', 5)); cuffs(s, 'shirt', 9, 1, 3); s.A.fill('suit', 0, 8, 15, 8, 2.2)
    s.B.art(9, 8, ["555", "222"], 'suit'); s.B.art(4, 8, ["555", "222"], 'suit'); s.b.tone(-.6, 0, 12, 23, 20); s.B.tone(-.9, 0, 13, 23, 13)


@who('father_nicanor', '尼卡诺尔·雷伊纳神甫', scale=.98, hand=None)
def _(s):
    flesh(s, 'sallow', hair='#c9c2b6', eyes='#5a4a3a'); s.mats_(cass=('#262329', 'cloth', 1.25), col=('#f5f1e8', 'flat'), stole=('#6d3a7c', 'velvet', 1.1), gold=('#d9ae4c', 'metal'), shoe=('#2a2220', 'leather'), wood=('#6b4a2c', 'leather'))
    face(s, ["33444433", "34444443", "32322323", "2NN33NN2", "2wk23kw2", "13244231", "12311321", "31211213"]); s.h.art(10, 6, ["1mm1"]); s.h.add(8, 5, [",-....-,"])
    hair(s, side=5, back=6, burn=4, over=False); s.ht.art(0, 0, ["dddddddd", "dd4444dd", "d445544d", "d455554d", "d455554d", "d445544d", "d444444d", "44444444"]); s.H.fill('hair', 24, 3, 31, 5); s.H.fill('hair', 0, 2, 5, 4); s.H.fill('hair', 18, 2, 23, 4); s.H.add(24, 3, ["'+.'.+'.", ".'.+.'.'"])
    s.b.fill('cass', 0, 0, 23, 23); s.bt.fill('cass'); s.a.fill('cass', 0, 0, 15, 9); s.at.fill('cass'); s.b.add(4, 0, F_SHIRT, .7); s.b.add(16, 0, B_SHIRT); s.a.add(0, 0, A_SHIRT); skirt(s, 'cass', flare=1.); s.b.fill('shoe', 4, 23, 11, 23); s.B.fill(None, 0, 23, 23, 23)
    s.B.fill('cass', 0, 3, 23, 9); s.B.add(4, 3, F_SHIRT[3:10], .6); s.B.add(4, 5, [".++++++.", "..++++..", "...''..."]); s.B.fill('cass', 0, 10, 23, 10, 4); s.B.fill('cass', 0, 11, 23, 11)
    for y in range(1, 22, 2): s.B.dot(7, y, 'cass', 6)
    s.b.fill('cass', 4, 0, 11, 0, 4); s.b.art(7, 0, ["33"], 'col'); s.bt.fill('col', 2, 2, 5, 3)
    s.B.fill('stole', 5, 0, 5, 15); s.B.fill('stole', 10, 0, 10, 15); s.B.fill('stole', 4, 0, 4, 1); s.B.fill('stole', 11, 0, 11, 1); s.Bt.fill('stole', 0, 0, 1, 3); s.Bt.fill('stole', 6, 0, 7, 3); s.Bt.fill('stole', 0, 0, 7, 0); s.B.fill('stole', 16, 0, 23, 0)
    for x in (5, 10): s.B.art(x, 11, ["5", ".", "5", "5", "4"], 'gold'); s.B.dot(x, 16, 'gold', 3)
    cuffs(s, 'cass', 8, 2, 4)


@who('visitacion', '比西塔西翁', slim=True, scale=.94)
def _(s):
    flesh(s, 'copper', hair='#15100f', eyes='#2a180e', lips='#8f3f34', brow=0.5); s.mats_(manta=('#b8452c', 'cloth', .9), blk=('#2c2430', 'flat'), yel=('#e2a83a', 'flat'), teal=('#2f7d74', 'flat'), bead=('#d98a3c', 'metal'), pom=('#d94f6a', 'coarse'), ochre=('#7a2f24', 'flat'))
    face(s, ["bbccccbb", "b344443b", "34455443", "3nn33nn3", "3wk33kw3", "33433433", "323rr323", "23344332"]); s.h.art(9, 5, ["o....o", "......"], o=('ochre', 5))
    hair(s, side=8, back=8, burn=8, front=["cdc__cdc", "dc____cd", "c______c", "c______c", "c______c", "c______c", "c______c"]); hang(s, 8, 16, 8); s.B.art(4, 0, ["c......c", "c......c", ".......b"])
    s.b.fill('manta', 0, 0, 23, 22); s.bt.fill('manta'); s.a.fill('manta', 0, 0, 15, 7); s.at.fill('manta'); s.b.add(4, 0, F_SHIRT, .6); s.b.add(16, 0, B_SHIRT, .6); skirt(s, 'manta', 0, 10, flare=.9); s.A.fill('manta', 0, 0, 15, 7); s.A.add(0, 0, A_SHIRT); s.At.fill('manta')
    s.b.art(6, 0, ["3443", ".33."]); s.bt.fill('skin', 2, 1, 5, 3)
    s.B.art(4, 0, ["yk....ky", "kyk..kyk", "tkykkykt", ".tkyykt.", "..tkkt..", "...tt..."], y='yel', k='blk', t='teal'); s.B.art(16, 0, ["ykykykyk"], y='yel', k='blk')
    s.B.art(0, 20, ["kykykykykykykykykykykykykykykyky"[:24], "tktktktktktktktktktktktk", "yyyyyyyyyyyyyyyyyyyyyyyy"], y='yel', k='blk', t='teal'); s.A.art(0, 6, ["kykykykykykykyky", "tttttttttttttttt"], y='yel', k='blk', t='teal')
    s.b.fill('skin', 0, 23, 23, 23); s.B.art(4, 23, ["3443" * 2], 'pom'); s.fb.fill('blk'); s.b.art(6, 0, ["b..b", ".bb."], b=('bead', 5))


@who('aureliano_segundo', '奥雷里亚诺第二', scale=1.12)
def _(s):
    flesh(s, 'ruddy', hair='#3a2418', eyes='#4a321c', lips='#b04a42'); s.mats_(shirt=('#f0e2c0', 'linen', .9), brace=('#a8302c', 'cloth'), trou=('#6b5a86', 'cloth', .9), gold=('#eabf52', 'metal', 1.2), wine=('#a04a58', 'flat', .7), shoe=('#7a4a2c', 'leather'), spat=('#ece4d2', 'flat'), tie=('#2f7f6a', 'cloth'))
    face(s, ["ccddddcc", "c444444c", "44555544", "3nn44nn3", "3wk44kw3", "4q4554q4", "4bNccNb4", "343RR343"]); s.h.add(8, 7, [",......,"])
    hair(s, side=4, back=6, burn=5, front=["effededd", "de____dc"])
    shirt(s, 'shirt', sleeve=6, neck='open', folds=1.1); rolled(s, 'shirt', 5); s.b.art(5, 0, ["S2333S", "S3443S", ".4343.", ".343S.", "..43..", "..3..."], S=('shirt', 5)); s.b.art(7, 3, [".b", "b."], b=('hair', 4)); s.b.art(9, 6, ["w.", "ww", ".w"], w=('wine', 4))
    s.B.fill('shirt', 0, 6, 23, 10); s.B.add(4, 6, ["'+....+'", "'++..++.", ".'+++'..", "..'+'...", "-,....,-"]); s.B.add(16, 6, B_SHIRT[6:11]); s.b.add(4, 11, ["========"]); s.B.fill(None, 7, 6, 7, 6)
    trousers(s, 'trou', to=9); shoes(s, 'shoe'); s.B.fill('spat', 0, 21, 23, 21); s.B.fill('spat', 5, 22, 6, 22, 2.6); s.B.fill('spat', 9, 22, 10, 22, 2.6)
    for x in range(1, 24, 2): s.b.tone(-.8, x, 12, x, 20)
    s.B.fill('brace', 5, 0, 5, 10); s.B.fill('brace', 10, 0, 10, 10); s.Bt.fill('brace', 1, 0, 1, 3); s.Bt.fill('brace', 6, 0, 6, 3); s.B.art(16, 0, [".3....3.", ".3....3.", "..3..3..", "...33...", "...33...", "..3..3..", ".3....3.", ".3....3.", ".3....3.", ".3....3.", ".3....3."], 'brace'); s.B.dot(5, 9, 'gold', 5); s.B.dot(10, 9, 'gold', 5)
    s.B.art(4, 0, ["t......t", "tt....tt", ".t....t.", ".t....t.", ".tt...t.", "..t....."], t=('tie', 3)); s.a.dot(5, 11, 'gold', 6)


@who('petra_cotes', '佩特拉·科特斯', slim=True, scale=1.02)
def _(s):
    flesh(s, 'cinnamon', hair='#1c1311', eyes='#8a5a24', lips='#c0463f', brow=0.5); s.mats_(dress=('#e8b23a', 'cloth', .95), red=('#c8413a', 'flat', 1.2), leaf=('#3f7f58', 'flat'), ruf=('#f7efda', 'linen'), shoe=('#a83a34', 'leather'), gold=('#edc258', 'metal'), sash=('#c8413a', 'cloth'))
    face(s, ["bccddccb", "c344443c", "34455443", "3nn44nn3", "kwi33iwk", "34344343", "3q3rr3q3", "23R33R32"]); s.h.art(8, 6, ["343RR343", "23444432"]); s.h.art(8, 4, ["3wi33iw3"]); s.h.art(8, 3, ["3kk44kk3"], k=('dark', 5))
    hair(s, side=8, back=8, burn=8, front=["dedecede", "eded_ede", "de_____d", "c______d", "d______c", "e______e", "d______d"]); hang(s, 5, 16, 8)
    for y in range(8):
        for x in range(32):
            if (x * 2 + y * 3) % 5 == 0 and s.M[s.H.idx[0][0][y, x], s.H.idx[0][1][y, x]] == s.id['hair']: s.H.tone(1.2, x, y, x, y)
    s.H.dot(5, 6, 'gold', 5); s.H.dot(18, 6, 'gold', 5); s.H.dot(5, 7, 'gold', 4); s.H.dot(18, 7, 'gold', 4)
    bodice(s, 'dress', sleeve=4, neck='square'); s.b.art(5, 0, ["S3443S"], S=('dress', 4)); skirt(s, 'dress', 0, 10, tiers=(6,)); s.li.fill('dress'); s.b.fill('shoe', 0, 23, 23, 23)
    s.A.fill('ruf', 0, 3, 15, 4); s.A.add(0, 3, ["'.'.'.'.'.'.'.'.", "-'-'-'-'-'-'-'-'"]); s.A.fill('dress', 0, 0, 15, 2, 4); s.At.fill('dress'); s.B.fill('ruf', 4, 1, 11, 2); s.B.fill('ruf', 16, 1, 23, 2); s.B.fill('ruf', 0, 1, 3, 2); s.B.fill('ruf', 12, 1, 15, 2); s.B.fill(None, 6, 0, 9, 1); s.B.add(0, 2, ["-'" * 12])
    for y in range(3, 22):
        for x in range(24):
            k = (x * 7 + y * 4) % 23
            if k == 0: s.B.dot(x, y, 'red', 3); s.B.dot(x + 1, y, 'red', 4); s.B.dot(x, y + 1, 'leaf', 3)
    s.B.fill('sash', 0, 10, 23, 10); s.B.art(18, 11, ["3443", "3..3", "3..3", "3..2"], 'sash'); s.B.fill('ruf', 0, 22, 23, 22); s.b.art(6, 0, [".gg."], g=('gold', 5)); s.A.fill('gold', 0, 9, 15, 9); hang(s, 5, 16, 8)


@who('fernanda', '费尔南达·德尔·卡皮奥', slim=True, scale=1.02, cape='ermine')
def _(s):
    flesh(s, 'ivory', hair='#3c2a22', eyes='#4a4a3c', lips='#b0585a', brow=0.5); s.mats_(dress=('#29252c', 'velvet', 1.3), fur=('#f2eee4', 'coarse', .8), tail=('#1a1718', 'flat'), gold=('#e6bc52', 'metal', 1.2), glove=('#3a353d', 'cloth'), shoe=('#1a1517', 'leather'))
    face(s, ["ccddddcc", "c344443c", "34455443", "3NN44NN3", "3wi44iw3", "33344333", "332rr233", "22333322"]); s.h.art(9, 3, ["nn44nn"]); s.h.art(9, 5, [".-"[:0]])
    hair(s, side=6, back=6, burn=3, front=["defeefed", "ed____de"]); s.Ht.art(1, 1, [".dffd.", "dfggfd", "dfggfd", ".dffd."]); s.H.art(8, 0, ["dgdggdgd"], g=('gold', 5)); s.H.art(25, 0, ["deffed", "dfggfd", "defffd"])
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', flare=1.1); s.B.fill('dress', 0, 21, 23, 21, 4.6); s.b.fill('shoe', 4, 23, 11, 23)
    s.B.fill('fur', 0, 0, 23, 2, 3.4); s.Bt.fill('fur', l=3.4); s.Bt.fill(None, 2, 2, 5, 3); s.A.fill('fur', 0, 0, 15, 1, 3.4); s.At.fill('fur', l=3.4); s.B.fill('fur', 5, 3, 6, 5, 3.2); s.B.fill('fur', 9, 3, 10, 5, 3.2)
    for x, y in ((1, 1), (5, 1), (10, 0), (14, 1), (18, 1), (21, 0), (5, 4), (10, 4), (9, 2), (23, 2)): s.B.dot(x, y, 'tail')
    for x, y in ((1, 0), (5, 1), (13, 1)): s.A.dot(x, y, 'tail')
    for x, y in ((1, 1), (6, 2), (4, 0)): s.Bt.dot(x, y, 'tail')
    s.B.fill(None, 7, 0, 8, 1); s.B.art(7, 2, ["g.", "gg", "g.", "g."], g=('gold', 5)); s.a.fill('glove', 0, 9, 15, 11, 3.4); s.a.add(0, 10, ["....'''.........", "-.-..-.-....-.-."]); s.ab.fill('glove'); s.a.dot(5, 11, 'gold', 6)


@who('jose_arcadio_segundo', '何塞·阿尔卡蒂奥第二', hat='straw')
def _(s):
    flesh(s, 'olive', hair='#1f1713', eyes='#33231a'); s.mats_(shirt=('#6f8aa0', 'linen'), trou=('#7a6a4c', 'cloth'), ker=('#b8352e', 'cloth'), straw=('#d8b76e', 'straw', .9), band=('#3a2a20', 'flat'), belt=('#4a2f1c', 'leather'), brass=('#b8984c', 'metal'), boot=('#54382a', 'leather'), btn=('#e8e0cc', 'flat'))
    face(s, ["bccccccb", "c344443c", "33444433", "3nn33nn3", "2wk33kw2", "23244232", "32233223", "223rr322"]); s.h.tone(-.45, 9, 6, 14, 7); s.h.add(8, 5, ["-......-"])
    hair(s, side=5, back=7, burn=6, front=None, over=False); s.H.fill('hair', 24, 4, 31, 6); s.H.fill('hair', 0, 4, 2, 5); s.H.fill('hair', 21, 4, 23, 5)
    hat(s, 'straw', 'band', crown=2)
    shirt(s, 'shirt', sleeve=7, neck='open', buttons='btn'); rolled(s, 'shirt', 6); trousers(s, 'trou', to=8); boots(s, 'boot', 4)
    s.B.fill('shirt', 5, 3, 6, 5, 3.6); s.B.fill('shirt', 9, 3, 10, 5, 3.6); s.B.add(5, 3, ["++..++", "......", "--..--"]); s.B.fill('ker', 0, 0, 23, 0); s.B.art(5, 0, ["344443", ".3333.", "..42..", "..3..."], 'ker'); s.B.art(17, 1, ["333333", ".3333.", "..33.."], 'ker')
    belt(s, 'belt', 11, 'brass'); s.B.art(8, 12, ["33", "32"], 'trou'); s.Ar.fill('ker', 0, 2, 15, 2)


@who('meme', '梅梅（雷纳塔·蕾梅黛丝）', slim=True, scale=.97)
def _(s):
    flesh(s, 'pale', hair='#4a2e1f', eyes='#5a3c22', lips='#c23c48', brow=0.5); s.mats_(dress=('#3f9a94', 'cloth', .9), trim=('#f0dca6', 'flat'), pearl=('#fbf5e8', 'flat'), band=('#e0b54e', 'metal'), stock=('#d8b79a', 'cloth'), shoe=('#efe6d6', 'leather'), fringe=('#9fd0c2', 'flat'))
    face(s, ["ccddddcc", "ccdcddcc", "34444443", "3NN44NN3", "3wk44kw3", "4q4444q4", "344rr443", "23444432"]); s.h.art(9, 3, ["nN..Nn"])
    hair(s, side=7, back=7, burn=7, front=["dedfdede", "dededdfd", "d______d", "d______d", "c______c", "ed____de"]); s.H.fill('band', 0, 1, 31, 1); s.H.art(6, 0, ["3", "5"], 'pearl'); s.H.art(14, 6, ["d_"]); s.H.fill(None, 16, 7, 18, 7)
    s.b.fill('dress', 0, 0, 23, 18); s.bt.fill('dress'); s.b.add(4, 0, F_SHIRT, .7); s.b.add(16, 0, B_SHIRT, .7); s.b.art(6, 0, ["2332", ".33."]); s.bt.fill('skin', 2, 1, 5, 3); s.at.fill('dress'); s.a.fill('dress', 0, 0, 15, 2); s.A.fill('trim', 0, 2, 15, 2)
    skirt(s, 'dress', 1, 7, flare=.9); s.B.fill('dress', 0, 11, 23, 13); s.B.fill('trim', 0, 12, 23, 12); s.B.art(13, 11, ["33", "44", "33", "3."], 'trim'); s.B.fill('fringe', 0, 19, 23, 19); s.b.fill('stock', 0, 20, 23, 22); s.b.add(4, 20, [".'.--.'."] * 3); s.li.fill('stock', 0, 8, 7, 11); s.b.fill('shoe', 0, 22, 23, 23); s.b.fill('stock', 5, 22, 6, 22); s.b.fill('stock', 9, 22, 10, 22); s.li.fill('shoe', 0, 11, 7, 11); s.fb.fill('shoe')
    for x in range(1, 24, 2): s.B.dot(x, 20, 'fringe', 2)
    s.B.art(5, 0, ["p....p", "p....p", ".p..p.", ".p..p.", ".p..p.", "..pp..", "..p..."], p=('pearl', 3)); s.B.art(5, 14, ["t....t", ".t..t.", "t....t"], t=('trim', 3))


@who('mauricio_babilonia', '马乌里肖·巴比伦', hand='wrench')
def _(s):
    flesh(s, 'brown', hair='#17110f', eyes='#3a2414'); s.mats_(over=('#54697a', 'linen'), shirt=('#c9bfa6', 'linen'), oil=('#23262a', 'dirty'), brass=('#c8a04c', 'metal'), boot=('#2f241e', 'leather'), wing=('#f7d43c', 'flat', 1.2), body=('#2a1c10', 'flat'), rag=('#a8493a', 'cloth'))
    face(s, ["bccbccbb", "b344443b", "34455443", "3nn33nn3", "3wk33kw3", "33244233", "33333333", "233rr332"]); s.h.art(11, 6, ["22"]); s.h.art(11, 7, ["rr"]); s.h.art(13, 6, ["o"], o=('oil', 4)); s.h.art(9, 5, ["o"], o=('skin', 1))
    hair(s, side=5, back=7, burn=6, front=["cedcedcd", "dcedc_ec", "c______d"])
    shirt(s, 'shirt', sleeve=5, neck='open'); rolled(s, 'shirt', 4); trousers(s, 'over', to=8); boots(s, 'boot', 4)
    s.B.fill('over', 5, 3, 10, 11); s.B.fill('over', 0, 8, 4, 11); s.B.fill('over', 11, 8, 23, 11); s.B.add(4, 3, [".++++++.", ".......", ".-....-."]); s.B.fill('over', 17, 4, 22, 7); s.B.fill('over', 5, 0, 5, 2); s.B.fill('over', 10, 0, 10, 2); s.Bt.fill('over', 1, 0, 1, 3); s.Bt.fill('over', 6, 0, 6, 3); s.B.art(17, 0, ["3....3", "3....3", ".3..3.", ".3333."], 'over'); s.B.dot(5, 3, 'brass', 5); s.B.dot(10, 3, 'brass', 5)
    s.B.art(6, 5, ["5555", "3334", "2222"], 'over'); s.B.add(4, 9, F_SHIRT[8:11], .8); s.B.art(8, 5, ["4", "5"], 'brass'); s.B.tone(-.7, 7, 9, 7, 11)
    for x, y, v in ((6, 8, s.B), (9, 10, s.B), (5, 15, s.b), (10, 14, s.b), (9, 18, s.b), (2, 14, s.b), (18, 10, s.B), (13, 9, s.B)): v.dot(x, y, 'oil', 3); v.dot(x + 1, y, 'oil', 4); v.dot(x, y + 1, 'oil', 5)
    s.a.fill('oil', 0, 11, 15, 11, 3.4); s.a.art(0, 9, ["o...o..o....o..o", ".oo..o.o......o."], o=('oil', 4)); s.ab.fill('oil'); s.B.art(18, 12, ["33", "34", "23", "3."], 'rag')
    s.Al.art(1, 0, ["y.y", "yby", ".b."], y=('wing', 4), b=('body', 3)); s.H.art(25, 1, ["yy.yy", "yybyy", ".yby."], y=('wing', 4), b=('body', 6)); s.At.art(1, 2, ["yy"], y=('wing', 5)); s.B.art(9, 7, ["y", "b"], y=('wing', 5), b=('wing', 3))


@who('mr_brown', '布朗先生', scale=1.05, hat='panama')
def _(s):
    flesh(s, 'pink', hair='#cfc4a8', eyes='#6fa0c0'); s.mats_(suit=('#ece6d4', 'linen', .85), shirt=('#fbf8f0', 'flat', .8), tie=('#3b4a6b', 'cloth'), glas=('#3a3a40', 'flat'), boot=('#6b3f22', 'leather', 1.3), panama=('#eee2c2', 'linen', .8), band=('#1f1c1e', 'flat'), gold=('#dcb04c', 'metal'))
    face(s, ["dedeeded", "d444444d", "34555543", "3NN44NN3", "34444443", "3q4554q3", "33444433", "233rr332"][0:4] + ["34444443", "3q4554q3", "343rr343", "23333332"]); s.h.art(8, 4, ["kwikkiwk"], k=('glas', 3)); s.h.art(10, 6, [".mm."]); s.h.dot(7, 4, 'glas'); s.h.dot(16, 4, 'glas'); s.h.dot(6, 4, 'glas'); s.h.dot(17, 4, 'glas')
    hair(s, side=5, back=6, burn=5, front=None, over=False); hat(s, 'panama', 'band', crown=2, dent=True)
    shirt(s, 'shirt', neck='high'); trousers(s, 'suit', to=6); boots(s, 'boot', 7); s.B.fill('suit', 0, 12, 23, 15); s.B.add(0, 12, L_TROU[:4], .6); s.B.fill(None, 7, 14, 8, 15)
    coat(s, 'suit', length=15); s.b.art(7, 0, ["34", "33", "32", "33", "32", "33", "22"], 'tie'); s.b.art(5, 0, ["5....5"], 'shirt'); s.b.fill('suit', 4, 8, 11, 11, 2.6); s.b.dot(7, 9, 'gold', 4); s.b.tone(-.7, 0, 12, 23, 16); s.B.tone(-.8, 0, 14, 23, 14); cuffs(s, 'shirt', 9, 1, 3); s.A.fill('suit', 0, 8, 15, 8, 2.4); s.B.art(9, 4, ["55"], 'shirt'); s.B.art(9, 8, ["455"], 'suit'); s.B.art(4, 8, ["554"], 'suit')
    s.a.dot(5, 11, 'gold', 6)


@who('mr_herbert', '赫伯特先生', scale=.98, hat='pith', hand='net')
def _(s):
    flesh(s, 'pink', hair='#c98a4a', eyes='#e2a83c'); s.mats_(khaki=('#c7b184', 'linen'), pith=('#e2d6b4', 'linen', .8), band=('#8a7a52', 'flat'), strap=('#6e4a2c', 'leather'), sock=('#d9cfb4', 'coarse'), boot=('#7a5232', 'leather'), brass=('#c8a04c', 'metal'), net=('#f1ecd8', 'flat'))
    face(s, ["dddddddd", "44444444", "44555544", "4NN44NN4", "4wi44iw4", "qq4554qq", "44cddc44", "34q33q43"]); s.h.art(8, 5, ["4q5445q4"]); s.h.art(11, 7, ["rr"]); s.h.dot(11, 5, 'blush', 4); s.h.dot(12, 5, 'blush', 4); s.h.add(8, 7, ["-......-"])
    hair(s, side=5, back=6, burn=5, over=False); hat(s, 'pith', 'band', crown=2); s.H.art(5, 4, ["3", "3", "3", "2"], 'strap'); s.H.art(18, 4, ["3", "3", "3", "2"], 'strap'); s.Ht.art(3, 3, ["55", "55"], 'band')
    shirt(s, 'khaki', sleeve=6, neck='open'); rolled(s, 'khaki', 5); trousers(s, 'khaki', to=5, folds=.8); s.b.fill('skin', 0, 18, 23, 18); s.b.fill('sock', 0, 19, 23, 21); s.b.add(0, 19, ["+" * 24]); s.li.fill('sock', 0, 6, 7, 9); shoes(s, 'boot'); s.B.fill('khaki', 0, 12, 23, 17); s.B.add(0, 12, L_TROU[:6], .7); s.B.fill(None, 7, 15, 8, 17)
    s.B.fill('khaki', 0, 6, 23, 10); s.B.add(4, 6, ["'+++++'.", "''++++'.", ".''''...", "........", "-,....,-"]); s.B.art(4, 3, ["555..555", "343..343", "232..232"], 'khaki'); s.B.dot(5, 4, 'brass', 4); s.B.dot(10, 4, 'brass', 4); s.B.art(4, 8, ["555..555", "343..343", "222..222"], 'khaki'); s.B.fill('strap', 0, 11, 23, 11); s.B.dot(7, 11, 'brass', 5)
    for k in range(11): s.B.dot(11 - k * 7 // 10, k, 'strap', 3)
    s.B.art(16, 0, [".......3", "......3.", ".....3..", "....3...", "...3....", "..3.....", ".3......", "3......."], 'strap'); s.B.art(0, 9, ["444", "343", "333", "222"], 'strap')


@who('soldier', '士兵', scale=.92, hat='kepi', hand='rifle')
def _(s):
    flesh(s, 'copper', hair='#15100e', eyes='#24160e'); s.mats_(uni=('#8b8d86', 'cloth'), belt=('#3f2a1c', 'leather'), brass=('#c4a04c', 'metal'), put=('#6f6e60', 'coarse'), boot=('#2a201b', 'leather'), vis=('#1c1a1b', 'leather', 1.4), red=('#8a2f2c', 'flat'))
    face(s, ["bbbbbbbb", "33333333", "33444433", "2nn33nn2", "3wk33kw3", "33244233", "32333323", "223mm322"])
    hair(s, side=4, back=5, burn=4, over=False); hat(s, 'uni', 'red', crown=2, brim=False); s.H.fill('vis', 8, 2, 15, 2); s.H.fill('uni', 0, 2, 7, 2, 2); s.H.fill('uni', 16, 2, 31, 2, 2); s.H.dot(11, 1, 'brass', 5); s.H.dot(12, 1, 'brass', 4)
    shirt(s, 'uni', neck='high'); trousers(s, 'uni', to=6); s.b.fill('put', 0, 18, 23, 21); s.li.fill('put', 0, 6, 7, 9)
    for y in range(18, 22):
        for x in range(24): s.b.tone(.9 if (x + 2 * y) % 5 == 0 else -.5 if (x + 2 * y) % 5 == 1 else 0, x, y, x, y)
    shoes(s, 'boot'); s.B.fill('uni', 0, 12, 23, 15, 3.2); s.B.add(0, 12, L_TROU[:4], .7); s.B.fill(None, 7, 14, 8, 15)
    s.B.fill('uni', 0, 0, 23, 11); s.B.add(4, 0, F_SHIRT, .6); s.B.add(16, 0, B_SHIRT, .7); s.Bt.fill('uni'); s.Bt.fill(None, 2, 2, 5, 3); s.B.fill('uni', 4, 0, 11, 0, 4.5); s.B.art(7, 0, ["22"], 'uni')
    for y in (2, 4, 6, 8): s.B.dot(7, y, 'brass', 4)
    s.B.art(4, 3, ["555..555", "323..323"], 'uni'); belt(s, 'belt', 10, 'brass'); s.B.add(0, 10, ["++++"]); s.B.art(4, 9, ["343..343", "333..333", "222..222"], 'belt')
    for k in range(10): s.B.dot(4 + k * 7 // 9, k, 'belt', 4 if k % 2 else 2.4)
    s.B.art(16, 0, ["3.......", ".3......", "..3.....", "...3....", "....3...", ".....3..", "......3.", ".......3"], 'belt'); s.At.fill('uni', 0, 1, 3, 2, 4.6)


@who('officer', '军官', scale=1., hat='peaked', hand='sabre')
def _(s):
    flesh(s, 'olive', hair='#1b1513', eyes='#2c1d14'); s.mats_(uni=('#73776f', 'cloth'), belt=('#6b3d22', 'leather', 1.2), brass=('#e0b850', 'metal', 1.2), boot=('#1d1717', 'leather', 1.5), vis=('#171516', 'leather', 1.5), red=('#9c2f2c', 'flat'), glove=('#e8e2d2', 'cloth', .8), trou=('#8a8b7e', 'cloth'), shirt=('#d8d2bf', 'flat'))
    face(s, ["bbbbbbbb", "33444433", "34444443", "3nn33nn3", "2wk33kw2", "33244233", "33bNNb33", "223rr322"])
    hair(s, side=4, back=5, burn=5, over=False); hat(s, 'uni', 'red', crown=2, brim=False); s.H.fill('vis', 8, 2, 15, 2, 3.4); s.H.fill('red', 0, 2, 7, 2, 2); s.H.fill('red', 16, 2, 31, 2, 2); s.H.fill('red', 8, 1, 15, 1); s.H.art(11, 0, ["54", "43"], 'brass'); s.H.fill('uni', 0, 0, 31, 0, 4)
    shirt(s, 'uni', neck='high'); trousers(s, 'trou', to=6, folds=.8); boots(s, 'boot', 7); s.B.fill('trou', 0, 12, 23, 15); s.B.fill('trou', 0, 13, 3, 15, 4); s.B.fill('trou', 12, 13, 15, 15, 4)
    s.B.fill('uni', 0, 0, 23, 13); s.B.add(4, 0, F_SHIRT, .5); s.B.add(16, 0, B_SHIRT, .6); s.Bt.fill('uni'); s.Bt.fill(None, 2, 2, 5, 3); s.B.fill('red', 5, 0, 6, 0); s.B.fill('red', 9, 0, 10, 0); s.B.fill('uni', 7, 13, 7, 13, 1); s.B.tone(-.8, 8, 1, 8, 13)
    for y in (1, 3, 5, 7): s.B.dot(7, y, 'brass', 5)
    s.B.art(4, 3, ["555..555", "343..343", "222..222"], 'uni'); s.B.art(9, 2, ["rgb"], r='red', g=('brass', 5), b=('shirt', 3)); belt(s, 'belt', 10, 'brass'); s.B.add(0, 10, ["+" * 24])
    for k in range(10): s.B.dot(4 + k * 7 // 9, k, 'belt', 4 if k % 2 else 3)
    s.B.art(16, 0, ["3.......", ".3......", "..3.....", "...3....", "....3...", ".....3..", "......3.", ".......3"], 'belt'); s.B.art(12, 11, ["343", "333", "222"], 'belt'); s.At.fill('brass', 0, 1, 3, 2, 3); s.At.add(0, 1, ["+.+.", ".-.-"]); s.a.fill('glove', 0, 10, 15, 11); s.a.add(0, 11, ["-.-..-.-....-.-."]); s.ab.fill('glove'); s.A.fill('uni', 0, 8, 15, 9, 4); s.A.fill('red', 0, 8, 15, 8)


@who('worker', '香蕉工人', hat='straw', hand='machete')
def _(s):
    flesh(s, 'brown', hair='#17110f', eyes='#2a190e'); s.mats_(cot=('#e4dcc6', 'dirty', .8), straw=('#d2ae62', 'straw', .9), band=('#7a5a34', 'flat'), belt=('#4a2f1c', 'leather'), ker=('#3f6a86', 'cloth'), sap=('#8a7a4a', 'flat'), scab=('#5c3a22', 'leather'), brass=('#b8984c', 'metal'), sand=('#5a3c26', 'leather'))
    face(s, ["bbbbbbbb", "33333333", "33444433", "2nn33nn2", "3wk33kw3", "33244233", "32333323", "223rr322"]); s.h.tone(-.5, 9, 6, 14, 7)
    hair(s, side=5, back=6, burn=5, over=False); hat(s, 'straw', 'band', crown=2)
    shirt(s, 'cot', sleeve=6, neck='open'); rolled(s, 'cot', 5); trousers(s, 'cot', to=7); s.B.fill('cot', 0, 18, 23, 19); s.B.add(0, 18, ["'+'.'+'.'.+'" * 2, "-.--.-.--.-." * 2]); barefoot(s, 8, sandal='sand')
    s.B.fill('cot', 4, 11, 23, 12); s.B.fill('cot', 0, 11, 3, 12); s.B.add(0, 12, ["-.'-.'-.'-..'-.'-.'-.'-."]); belt(s, 'belt', 10, 'brass'); s.B.art(12, 10, ["343", "333", ".33", ".33", ".33", ".3.", ".3.", ".2."], 'scab'); s.B.dot(13, 9, 'brass', 3)
    s.B.fill('ker', 0, 0, 23, 0); s.B.art(5, 0, ["344443", ".3443.", "..33.."], 'ker')
    for x, y in ((6, 5), (9, 7), (10, 4), (5, 14), (9, 16), (18, 4), (20, 8), (21, 13)): s.b.dot(x, y, 'sap', 3); s.b.dot(x, y + 1, 'sap', 5)


@who('worker_woman', '香蕉女工', slim=True, scale=.95, hat='ribbon_straw')
def _(s):
    flesh(s, 'dark', hair='#120d0c', eyes='#23140c', lips='#8f3b38', brow=0.62); s.mats_(blouse=('#c9d0c0', 'linen'), sk=('#7a5a72', 'cloth'), apr=('#c2a878', 'coarse'), ker=('#d9743a', 'cloth'), straw=('#cfa95c', 'straw', .9), band=('#8a3a2c', 'flat'), sand=('#4a3020', 'leather'))
    face(s, ["bbbbbbbb", "33333333", "34444443", "3nn33nn3", "3wk33kw3", "34344343", "333rr333", "23444432"])
    hair(s, side=6, back=7, burn=4, over=False); s.H.fill('ker', 0, 1, 31, 5); s.H.fill('ker', 0, 6, 31, 6, 2); s.H.fill(None, 9, 2, 14, 6); s.H.art(8, 2, ["34____43", "3______3", "3______3", "3______3", "34____43", ".34__43."], 'ker'); s.H.add(16, 3, ["'+.-'.+.-.'+.-.'", ".'+.-.'+.-.'.-.+"]); hat(s, 'straw', 'band', crown=1); s.H.fill('straw', 0, 0, 31, 0); s.H.fill('straw', 0, 1, 31, 1, 4.4)
    shirt(s, 'blouse', sleeve=7, neck='round'); rolled(s, 'blouse', 6); s.b.fill('sk', 0, 10, 23, 11); skirt(s, 'sk', 0, 9); barefoot(s, 10, sandal='sand'); s.b.fill('skin', 0, 22, 23, 22); apron(s, 'apr', bib=False, y1=6, sash='apr'); s.B.art(5, 0, ["33..33", ".3333.", "..33.."], 'ker')


@who('arab_merchant', '阿拉伯商人', hat='fez')
def _(s):
    flesh(s, 'olive', hair='#1a1412', eyes='#2e1e12'); s.mats_(fez=('#9c2a2c', 'velvet', 1.1), tas=('#1c181a', 'flat'), vest=('#2f4f5c', 'velvet', 1.2), gold=('#dcae48', 'metal', 1.2), shirt=('#ece2c8', 'linen', .9), sash=('#c98a2c', 'cloth'), trou=('#8a7a92', 'cloth', .9), slip=('#c2562e', 'leather', 1.2))
    face(s, ["b444444b", "34455443", "34444443", "2nn33nn2", "3wk33kw3", "34244243", "3abccba3", "2bammab2"]); s.h.art(9, 5, [".-..-."[:0]]); s.h.add(8, 5, ["-......-"])
    hair(s, side=4, back=5, burn=6, over=False); s.H.fill('hair', 6, 5, 7, 6); s.H.fill('hair', 16, 5, 17, 6); s.H.art(8, 6, ["b______b", "bb____bb"]); s.H.fill('fez', 0, 0, 31, 2); s.Ht.fill('fez'); s.H.add(0, 0, ["''''" * 8, "........", "-" * 32]); s.Ht.add(0, 0, ["--------", "-......-", "-......-", "-..**..-", "-..**..-", "-......-", "-......-", "--------"]); s.Ht.art(3, 3, ["33333", "....."], 'tas'); s.H.art(20, 0, ["3", "3", "3", "4", "2"], 'tas'); s.H.dot(4, 6, 'gold', 5); s.H.dot(19, 6, 'gold', 5)
    shirt(s, 'shirt', neck='high'); s.A.fill('shirt', 0, 1, 15, 8); s.A.add(0, 1, A_SHIRT, 1.2); s.A.fill('gold', 0, 9, 15, 9, 2)
    waistcoat(s, 'vest', open_=True, bottom=9); s.B.art(6, 3, ["g..g"] * 7, g=('gold', 3)); s.B.art(4, 2, ["g......g", ".g....g.", "g......g", ".g....g.", "g......g"], g=('gold', 4)); s.B.art(17, 2, ["g.gg.g", ".g..g.", "g.gg.g", ".g..g.", "g.gg.g"], g=('gold', 3))
    trousers(s, 'trou', to=9, folds=1.6); s.B.fill('trou', 0, 13, 23, 20); s.B.add(0, 13, L_TROU[1:9], 1.3); s.B.tone(-.8, 7, 15, 8, 20); s.B.tone(-1, 0, 20, 23, 20); shoes(s, 'slip'); s.b.fill('skin', 16, 21, 23, 22); s.b.fill('skin', 0, 21, 23, 21); s.B.art(4, 22, [".43..34."], 'gold')
    s.B.fill('sash', 0, 10, 23, 12); s.B.add(0, 10, ["+.-+.-'.+.-.+-.+-.'+.-.'", ".+-.+-.'-.+.-'.-.+-.'-+.", "-.+-.'-.-.+.-.+.-'.-.+-."]); s.a.art(4, 11, ["g..g"], g=('gold', 5))


@who('catarino', '卡塔利诺')
def _(s):
    flesh(s, 'olive', hair='#2a1c16', eyes='#4a3a2a', lips='#c0555a'); s.mats_(shirt=('#d8a8a0', 'linen', .9), gar=('#2a2226', 'flat'), rose=('#c22f3c', 'cloth', 1.3), leaf=('#4a7a4a', 'flat'), apr=('#e8e0cc', 'linen'), trou=('#3c3a42', 'cloth'), shoe=('#241c1a', 'leather'), brace=('#5c4a3a', 'leather'))
    face(s, ["ccddddcc", "c344443c", "34455443", "3n4334n3", "3wk33kw3", "3q4334q3", "333rr333", "23344332"]); s.h.art(9, 3, ["nn..nn"]); s.h.art(10, 6, [".rr."])
    hair(s, side=5, back=6, burn=5, front=["cdddeeed", "dc_____e"]); s.H.art(17, 2, ["rR.", "RrR", "lr."], r=('rose', 3), R=('rose', 5), l=('leaf', 3)); s.H.art(15, 3, ["R", "r"], r=('rose', 2), R=('rose', 4))
    shirt(s, 'shirt', neck='open'); s.A.fill('gar', 0, 4, 15, 4); s.A.fill('shirt', 0, 5, 15, 8); s.A.add(0, 5, A_SHIRT[5:9], 1.1); s.A.fill('shirt', 0, 9, 15, 9, 4.4); trousers(s, 'trou', to=9); shoes(s, 'shoe')
    s.B.fill('brace', 5, 0, 5, 9); s.B.fill('brace', 10, 0, 10, 9); s.Bt.fill('brace', 1, 0, 1, 3); s.Bt.fill('brace', 6, 0, 6, 3); s.B.art(17, 0, ["3....3", ".3..3.", "..33..", "..33..", ".3..3.", "3....3", "3....3", "3....3", "3....3"], 'brace'); apron(s, 'apr', bib=False, y1=6, pocket=False); s.B.art(10, 12, ["33", "43", "34", "3."], 'shirt')


@who('francisco_the_man', '好汉弗朗西斯科', scale=1.05, hat='vueltiao', hand='accordion')
def _(s):
    flesh(s, 'dark', hair='#d6d0c4', eyes='#2f2016'); s.mats_(vue=('#e8d9ac', 'flat', .9), blk=('#231d1a', 'flat'), shirt=('#d8d0ba', 'linen', .9), trou=('#5a5348', 'cloth'), strap=('#5a3a24', 'leather'), moch=('#c8b48c', 'coarse'), patt=('#5c3c2c', 'flat'), sand=('#3a2a1e', 'leather'), ker=('#a8332c', 'cloth'))
    face(s, ["bbbbbbbb", "33333333", "22322322", "2NN22NN2", "1vk23kv1", "12144121", "2dd22dd2", "1cdeedc1"]); s.h.art(11, 6, ["dd"]); s.h.art(11, 7, ["mm"]); s.h.add(8, 5, [".-....-."])
    hair(s, side=5, back=6, burn=6, over=False); s.H.fill('hair', 6, 5, 7, 7); s.H.fill('hair', 16, 5, 17, 7); s.H.art(8, 6, ["d______d", "de____ed"])
    s.H.fill('vue', 0, 0, 31, 2); s.Ht.fill('vue'); s.H.art(0, 0, ["33kk" * 8, "k3k3" * 8, "kkkkkkkk" * 4], 'vue', k='blk'); s.H.fill('vue', 0, 2, 31, 2, 4); s.Ht.art(0, 0, ["kkkkkkkk", "k333333k", "k3kkkk3k", "k3k33k3k", "k3k33k3k", "k3kkkk3k", "k333333k", "kkkkkkkk"], 'vue', k='blk')
    shirt(s, 'shirt', neck='open', folds=1.1); rolled(s, 'shirt', 7); s.a.fill('skin', 0, 9, 15, 9); trousers(s, 'trou', to=9); barefoot(s, 10, sandal='sand'); s.B.fill('ker', 0, 0, 23, 0); s.B.art(5, 0, ["33..33", "33..33", ".3333.", "..33.."], 'ker'); s.B.art(6, 0, ["deed", "cdec", ".de."])
    for k in range(12): s.B.dot(11 - k * 7 // 11, k, 'strap', 3.4 if k % 2 else 2.6)
    s.B.art(16, 0, ["3.......", "3.......", ".3......", "..3.....", "...3....", "....3...", ".....3..", "......3.", ".......3"], 'strap'); s.B.fill('moch', 0, 10, 4, 15); s.B.art(0, 11, ["p.p.p", ".p.p.", "p.p.p"], p=('patt', 3)); s.B.art(0, 16, ["3.3.3"], 'moch'); s.b.tone(-.8, 4, 18, 11, 18)


@who('catalan_bookseller', '加泰罗尼亚智者', scale=.98)
def _(s):
    flesh(s, 'pink', hair='#f0ece2', eyes='#5f8fc0'); s.mats_(shirt=('#d5dbe0', 'linen', .9), short=('#6b5f4c', 'cloth'), brace=('#3a4a68', 'cloth'), ink=('#4a3a8c', 'flat'), sock=('#e0d8c4', 'coarse'), shoe=('#4a3626', 'leather'), glas=('#6b5a3c', 'flat'), paper=('#efe6cc', 'flat'))
    face(s, ["effgffee", "e344443e", "34455443", "3NN33NN3", "3wi33iw3", "3q2442q3", "32333323", "223rr322"]); s.h.add(8, 5, [".-....-."])
    hair(s, side=7, back=8, burn=6, front=["fgggfgfe", "gggggffe", "fgfg___e", "e_f____e", "e______e"]); hang(s, 2, 16, 8)
    shirt(s, 'shirt', sleeve=7, neck='open', buttons='paper'); rolled(s, 'shirt', 6); trousers(s, 'short', to=6, folds=.8); s.B.fill('short', 0, 13, 23, 18); s.B.add(0, 13, L_TROU[1:7], .9); s.B.fill(None, 7, 16, 8, 18); s.b.fill('skin', 0, 19, 23, 19); s.b.fill('sock', 0, 20, 23, 21); s.b.add(0, 20, ["+" * 24]); s.li.fill('skin', 0, 7, 7, 7); s.li.fill('sock', 0, 8, 7, 9); shoes(s, 'shoe')
    s.B.fill('brace', 5, 0, 5, 11); s.B.fill('brace', 10, 0, 10, 11); s.Bt.fill('brace', 1, 0, 1, 3); s.Bt.fill('brace', 6, 0, 6, 3); s.B.art(17, 0, ["3....3", ".3..3.", "..33..", "..33..", ".3..3.", "3....3", "3....3", "3....3", "3....3", "3....3", "3....3"], 'brace'); s.B.art(9, 3, ["p.", "ppp"[:2]], p=('paper', 4)); s.a.art(4, 10, ["....", "i.i."], i=('ink', 3)); s.a.art(5, 10, ["i"], i=('ink', 5)); s.b.art(6, 7, ["i", "."], i=('ink', 5))


@who('mercedes_pharmacist', '梅尔塞德斯', slim=True)
def _(s):
    flesh(s, 'brown', hair='#120d0d', eyes='#1f140e', lips='#a84a48', brow=0.5); s.mats_(coat=('#eff0ea', 'linen', .8), dress=('#4f7a5c', 'cloth'), btn=('#c8c8c0', 'flat'), shoe=('#2a2220', 'leather'), gold=('#dcb04c', 'metal'), pen=('#3a4a6b', 'flat'))
    face(s, ["bccddccb", "b344443b", "34455443", "3nn44nn3", "3kk33kk3", "34344343", "334rr433", "23344332"]); s.h.art(8, 4, ["3wk33kw3"]); s.h.art(8, 3, ["3kk44kk3"], k=('dark', 5)); s.h.art(9, 3, ["n....n"])
    hair(s, side=8, back=8, burn=8, front=["cdecdced", "dcd__dcd", "c______c", "c______c", "c______c", "c______c", "b______b"]); hang(s, 5, 16, 8)
    bodice(s, 'dress', sleeve=9, neck='round'); skirt(s, 'dress', 0, 8, over=False); s.b.fill('skin', 0, 21, 23, 22); s.li.fill('skin', 0, 9, 7, 10); s.b.add(4, 21, [".'.--.'."] * 2); shoes(s, 'shoe', h=1); s.B.fill(None, 0, 22, 23, 22); s.b.fill('shoe', 4, 22, 4, 22); s.b.fill('shoe', 11, 22, 11, 22)
    coat(s, 'coat', length=19); s.B.art(9, 4, ["55", "44", "33"], 'coat'); s.B.dot(10, 3, 'pen', 3); s.B.art(9, 11, ["555", "333", "333", "222"], 'coat'); s.B.art(4, 11, ["555", "333", "333", "222"], 'coat'); s.B.dot(6, 8, 'btn', 1); s.B.dot(6, 10, 'btn', 1); s.H.dot(18, 6, 'gold', 5); s.H.dot(5, 6, 'gold', 5)


@who('nigromanta', '尼格罗曼妲', slim=True, scale=1.08)
def _(s):
    flesh(s, 'ebony', hair='#0f0b0b', eyes='#1c100a', lips='#7a3434', brow=0.62); s.mats_(dress=('#c8b7d2', 'linen', .9), wrap=('#d9a43a', 'cloth', 1.1), stripe=('#7a3a5c', 'flat'), gold=('#e6bb52', 'metal', 1.2), shoe=('#3a2820', 'leather'), sash=('#7a3a5c', 'cloth'))
    face(s, ["33444433", "34455443", "44555544", "3nn44nn3", "3wk44kw3", "44344344", "344rr443", "33444433"]); s.h.art(8, 5, ["4.3443.4"]); s.h.art(9, 5, ["5....5"])
    hair(s, side=5, back=6, burn=2, over=False); s.H.fill('wrap', 0, 0, 31, 1); s.H.fill('wrap', 24, 2, 31, 4); s.H.fill('wrap', 0, 2, 4, 2); s.H.fill('wrap', 19, 2, 23, 2); s.Ht.fill('wrap'); s.H.add(0, 0, ["+.-'+.-.'+.-.+'.-.+.-'.+.-'.+.-'", ".'+.-.'+.-.'.-+.'.-.+.'-.'+.-.+'"]); s.H.art(0, 1, ["ss..ss..ss..ss..ss..ss..ss..ss.."], s=('stripe', 3)); s.Ht.add(0, 0, ["+.-..-.+", ".+*++*+.", "-+*--*+-", ".+-**-+.", ".+-**-+.", "-+*--*+-", ".+*++*+.", "+.-..-.+"]); s.Ht.art(2, 2, ["s..s", ".ss."], s=('stripe', 3)); s.H.dot(5, 5, 'gold', 5); s.H.dot(18, 5, 'gold', 5); s.H.dot(5, 6, 'gold', 4); s.H.dot(18, 6, 'gold', 4)
    bodice(s, 'dress', sleeve=5, neck='square'); skirt(s, 'dress', 0, 10, flare=1.); s.b.fill('shoe', 0, 23, 23, 23); s.A.fill('dress', 0, 4, 15, 4, 4.4); s.B.fill('sash', 0, 10, 23, 10); s.B.fill('stripe', 0, 20, 23, 20); s.B.fill('stripe', 0, 22, 23, 22); s.B.art(5, 0, ["g....g", ".gggg."], g=('gold', 4)); s.A.fill('gold', 0, 9, 15, 9)


@who('gaston', '加斯通', slim=True, scale=1.03, hat='goggles')
def _(s):
    flesh(s, 'pink', hair='#8a5a34', eyes='#7fa8bc'); s.mats_(shirt=('#efe8d6', 'linen', .8), vest=('#a58a5c', 'coarse', .9), scarf=('#f4efe2', 'linen', .8), knick=('#8b7250', 'coarse', .9), arg=('#6d7d5c', 'flat'), arg2=('#c9b98c', 'flat'), shoe=('#5a3622', 'leather', 1.3), lea=('#5c3820', 'leather'), glass=('#8fc0cc', 'metal', 1.2), brass=('#cfa54c', 'metal'), silk=('#b8395c', 'cloth', 1.2))
    face(s, ["ccddddcc", "c344443c", "34455443", "3NN44NN3", "3wi44iw3", "3c4554c3", "33cddc33", "234rr432"]); s.h.art(8, 5, ["3N4554N3"])
    hair(s, side=4, back=6, burn=5, front=["efeddede", "ed____dd"]); s.H.fill('lea', 0, 1, 31, 1); s.H.art(8, 0, ["bggbbggb", "bgGbbgGb"], b=('brass', 3), g=('glass', 4), G=('glass', 6))
    shirt(s, 'shirt', neck='high'); s.A.fill('shirt', 0, 5, 15, 6, 4); trousers(s, 'knick', to=6); s.B.fill('knick', 0, 13, 23, 18); s.B.add(0, 13, L_TROU[1:7], 1.1); s.B.tone(-1, 0, 18, 23, 18); s.B.tone(-.8, 7, 14, 8, 18); s.b.art(0, 19, ["yggy" * 6, "gyyg" * 6, "yggy" * 6], y=('arg2', 3), g=('arg', 3)); s.li.fill('arg', 0, 7, 7, 9); shoes(s, 'shoe')
    s.B.fill('vest', 0, 1, 23, 11); s.B.fill(None, 6, 1, 9, 2); s.B.fill(None, 7, 3, 8, 3); s.B.add(4, 1, F_SHIRT[1:], .6); s.B.add(0, 3, ["'.,." * 6, "", "", "'.,." * 6, "", "", "'.,." * 6]); s.B.add(0, 11, ["-" * 24]); s.Bt.fill('vest', 0, 0, 0, 3); s.Bt.fill('vest', 7, 0, 7, 3)
    s.B.fill('scarf', 0, 0, 23, 1); s.Bt.fill('scarf', 1, 0, 6, 1); s.B.add(0, 0, ["'.-'.-'.-.'-.'-.'-.'-.'-", "-.'-.'-.'-.'.-.'-.'-.'-."]); s.B.art(9, 2, ["34", "43", "34", "33", "3."], 'scarf'); s.B.art(17, 2, ["34.", "43.", "34.", "33.", "34.", "3.3"], 'scarf'); s.B.fill('silk', 5, 0, 10, 0); s.B.art(6, 1, ["34", "3.", "2."], 'silk')


@who('amaranta_ursula', '阿玛兰妲·乌尔苏拉', slim=True)
def _(s):
    flesh(s, 'pale', hair='#5a3520', eyes='#4a6a4a', lips='#c8303c', brow=0.5); s.mats_(dress=('#b9d8d3', 'cloth', .85), geo=('#d9694a', 'flat'), blue=('#4a7f9a', 'flat'), stock=('#e6cdb4', 'flat'), shoe=('#c23a34', 'leather', 1.2), pearl=('#fffaf0', 'flat'), clip=('#e2b64e', 'metal'), scarf=('#4a7f9a', 'cloth'))
    face(s, ["ccddddcc", "cdedcdcc", "34444443", "3N4444N3", "3wi44iw3", "44444444", "34wrrw43", "23444432"]); s.h.art(9, 3, ["nn..nn"]); s.h.art(8, 5, ["4o3443o4"], o=('blush', 4)); s.h.art(8, 6, ["343rr343"])
    hair(s, side=6, back=6, burn=6, front=["dedefede", "dededefd", "d_____de", "c______d", "c______c", "dc____cd"]); s.H.art(14, 1, ["4", "5"], 'clip'); s.H.art(3, 6, ["ccc", "..."]); s.h.fill('skin', 24, 6, 31, 7, 2.6)
    s.b.fill('dress', 0, 0, 23, 18); s.bt.fill('dress'); s.b.add(4, 0, F_SHIRT, .5); s.b.add(16, 0, B_SHIRT, .5); s.b.art(6, 0, ["3443", ".33."]); s.bt.fill('skin', 2, 1, 5, 3); s.at.fill('dress'); s.a.fill('dress', 0, 0, 15, 1); s.A.fill('geo', 0, 1, 15, 1)
    skirt(s, 'dress', 0, 7, flare=1.); s.B.fill('blue', 0, 12, 23, 12); s.B.art(0, 16, ["g...g...g...g...g...g...", "gg.ggg.ggg.ggg.ggg.ggg.g", "gggggggggggggggggggggggg", "bbbbbbbbbbbbbbbbbbbbbbbb"], g=('geo', 3), b=('blue', 3)); s.b.fill('stock', 0, 20, 23, 22); s.b.add(4, 20, [".'.--.'."] * 3); s.li.fill('stock', 0, 8, 7, 10); s.b.fill('shoe', 0, 22, 23, 23); s.b.fill('stock', 5, 22, 6, 22); s.b.fill('stock', 9, 22, 10, 22); s.li.fill('shoe', 0, 11, 7, 11); s.fb.fill('shoe')
    s.B.art(5, 0, ["p....p", ".p..p.", ".p..p.", "..pp.."], p=('pearl', 3)); s.B.art(7, 5, ["gb", "bg", "gb"], g=('geo', 3), b=('blue', 3)); s.B.art(13, 11, ["33", "33", "44", "3."], 'scarf')


@who('aureliano_babilonia', '奥雷里亚诺·巴比伦')
def _(s):
    flesh(s, 'pale', hair='#2a1d16', eyes='#5a4a34'); s.mats_(shirt=('#d9d2be', 'linen', .9), vest=('#5a5040', 'cloth'), trou=('#46424a', 'cloth'), shoe=('#4a3424', 'leather'), ink=('#2a2a3c', 'flat'), glas=('#8a7a52', 'flat'), patch=('#7a6a4c', 'coarse'), paper=('#e8dcb8', 'flat'))
    face(s, ["bccdcccb", "c344443c", "33455433", "2nn33nn2", "3wk33kw3", "2b2442b2", "bcbccbcb", "bcdmmdcb"]); s.h.add(8, 4, ["-......-", ".-....-."]); s.h.art(8, 5, ["b324423b"])
    hair(s, side=8, back=8, burn=8, front=["dcedcedd", "ed_dce_d", "d__c___c", "c______c", "c______d"]); s.H.art(8, 6, ["c______c", "cd____dc"]); hang(s, 2, 16, 8); s.H.fill(None, 2, 7, 4, 7); s.H.fill(None, 19, 7, 21, 7)
    shirt(s, 'shirt', neck='open'); s.A.fill('shirt', 0, 8, 15, 9, 3.4); s.a.art(0, 8, ["....c.c.........", "..c..c.........."], c=('hair', 4)); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=True, bottom=10); s.B.art(9, 6, ["p.", "pp"], p=('paper', 4)); s.a.art(4, 11, ["i.i."], i=('ink', 4)); s.b.art(9, 17, ["33", "33"], 'patch'); s.B.art(17, 8, ["444444"], 'vest'); s.B.fill('vest', 5, 1, 5, 9, 3.8)


@who('nun', '修女', slim=True, scale=.98, hat='cornette')
def _(s):
    flesh(s, 'ivory', hair='#4a3a30', eyes='#4a5a5c', lips='#b8706c'); s.mats_(hab=('#2b2a32', 'cloth', 1.2), wim=('#f4f0e6', 'linen', .8), bead=('#6b4428', 'metal'), gold=('#d9ae4c', 'metal'), shoe=('#1f1a1a', 'leather'))
    face(s, ["33333333", "34444443", "34455443", "3NN44NN3", "3wi44iw3", "3q3443q3", "333rr333", "23344332"])
    s.H.fill('hab', 0, 0, 31, 7); s.Ht.fill('hab'); s.H.fill(None, 9, 2, 14, 6); s.H.fill('wim', 7, 1, 16, 7); s.H.fill(None, 9, 2, 14, 6); s.H.fill('wim', 9, 1, 14, 1, 4); s.H.fill('hab', 8, 0, 15, 0, 4); s.H.add(0, 1, ["'.-'.-'"] * 6); s.H.add(24, 1, ["'.-''-.'"] * 7); s.H.fill('hab', 7, 1, 7, 7, 4); s.H.fill('hab', 16, 1, 16, 7, 4)
    s.b.fill('hab', 0, 0, 23, 23); s.bt.fill('hab'); s.a.fill('hab', 0, 0, 15, 9); s.at.fill('hab'); s.b.add(4, 0, F_SHIRT, .8); s.b.add(16, 0, B_SHIRT, .8); s.a.add(0, 0, A_SHIRT); skirt(s, 'hab', flare=1.1); s.b.fill('shoe', 4, 23, 11, 23); s.B.fill(None, 0, 23, 23, 23)
    s.B.fill('wim', 4, 0, 11, 2); s.B.art(4, 3, ["_333333_", "__3333__"], 'wim'); s.B.add(4, 0, ["'+....+'", ".'....'.", "'.-..-.'", "--.--.--"]); s.Bt.fill('wim', 1, 1, 6, 3); s.B.fill('hab', 16, 0, 23, 8); s.B.add(16, 0, ["'.-''-.'"] * 9); s.B.add(16, 8, ["--------"]); s.A.fill('hab', 0, 6, 15, 9); s.A.add(0, 6, A_SHIRT[5:9]); s.A.add(0, 9, ["--------" * 2])
    s.B.fill('hab', 0, 10, 23, 10, 4.4); s.B.art(9, 10, ["33", "3.", "3.", ".3", "3.", ".3", "gg", ".g", ".g"], 'bead', g=('gold', 4)); s.B.dot(7, 5, 'gold', 4)


@who('fat_matron', '法国老鸨', scale=1.1, hat='plume', hand='parasol')
def _(s):
    flesh(s, 'pink', hair='#b0522c', eyes='#5a7a6c', lips='#c4283c'); s.mats_(dress=('#6b3a6e', 'velvet', 1.1), lace=('#efe4ec', 'flat', .9), gold=('#e2b850', 'metal', 1.2), hat=('#3f2444', 'velvet', 1.2), plume=('#e89a4a', 'cloth', 1.1), glove=('#efe4ec', 'cloth', .8), boa=('#d8788c', 'coarse', 1.1), shoe=('#2a1a28', 'leather'), kohl=('#4a6a7c', 'flat'))
    face(s, ["ddeeeedd", "44555544", "45555554", "4kk55kk4", "4wi44iw4", "4q5555q4", "44rRRr44", "34433443"]); s.h.art(8, 3, ["4hh55hh4"], h=('kohl', 4)); s.h.art(8, 2, ["4NN55NN4"]); s.h.art(14, 5, ["k"]); s.h.art(10, 7, ["2332"])
    hair(s, side=7, back=7, burn=7, front=["fegfefge", "ef____fe", "e______e", "d______d", "e______e", "d______e"]); s.H.fill('hat', 0, 0, 31, 0); s.Ht.fill('hat'); s.H.art(12, 0, ["3344", "...5"], 'plume'); s.Ht.art(1, 1, [".3454.", "34543.", ".35443", "..343."], 'plume'); s.H.art(16, 0, ["4544", "3453", ".34."], 'plume')
    bodice(s, 'dress', sleeve=9, neck='high'); s.b.fill('lace', 6, 0, 9, 2, 3); s.B.fill('dress', 0, 4, 23, 11); s.B.add(4, 4, ["'++++++'", "'++**++'", ".'+..+'.", "-.'..'.-", "..'++'..", ".'++++'.", "--....--"]); s.B.add(16, 4, B_SHIRT[4:]); skirt(s, 'dress', tiers=(5,), flare=1.2, trim=[('lace', 6), ('lace', 11)]); s.b.fill('shoe', 5, 23, 6, 23); s.B.fill('lace', 0, 22, 23, 22); s.B.fill('dress', 0, 23, 23, 23, 2)
    s.B.fill('boa', 0, 0, 23, 2); s.Bt.fill('boa'); s.Bt.fill(None, 2, 2, 5, 3); s.B.fill(None, 6, 0, 9, 1); s.B.art(5, 3, ["33..33", "3....3", "3....3", "3....3", "3....3", "2....2"], 'boa'); s.B.art(7, 2, ["gg", "3g"], g=('gold', 5)); s.a.fill('glove', 0, 8, 15, 11); s.a.add(0, 11, ["-.-..-.-....-.-."]); s.ab.fill('glove'); s.A.fill('lace', 0, 7, 15, 8); s.A.add(0, 7, ["'.'.'.'.'.'.'.'.", "-.-.-.-.-.-.-.-."]); s.A.fill('boa', 0, 0, 15, 0); s.a.dot(5, 11, 'gold', 5)


@who('townsman_a', '镇民（男）', hat='panama')
def _(s):
    flesh(s, 'wheat', hair='#2a1d18', eyes='#3c2616'); s.mats_(shirt=('#dfd8c4', 'linen', .9), vest=('#7a5a3c', 'cloth'), trou=('#5c6068', 'cloth'), hat=('#e6d6ac', 'linen', .9), band=('#3a2f2a', 'flat'), shoe=('#4a3020', 'leather'), belt=('#3a2418', 'leather'), brass=('#c2a04c', 'metal'), btn=('#c2a04c', 'flat'))
    face(s, ["cccccccc", "33444433", "34444443", "3nn33nn3", "3wk33kw3", "34344343", "3NbNNbN3", "2N3rr3N2"])
    hair(s, side=5, back=6, burn=6, over=False); hat(s, 'hat', 'band', crown=2, dent=True)
    shirt(s, 'shirt', neck='high'); cuffs(s, 'shirt', 9, 1, 4); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=False, bottom=10, buttons='btn'); belt(s, 'belt', 11, 'brass'); s.B.art(5, 5, ["..."], 'vest'); s.B.art(9, 7, ["555"], 'vest'); s.b.art(5, 0, ["55..55"], 'shirt')


@who('townsman_b', '镇民（男，乙）', scale=.98)
def _(s):
    flesh(s, 'dark', hair='#141010', eyes='#22140c'); s.mats_(shirt=('#c8883c', 'cloth', .9), stripe=('#f0ddb0', 'flat'), trou=('#d8cdb0', 'linen', .9), sand=('#4a3020', 'leather'), belt=('#5a3a24', 'leather'), brass=('#c2a04c', 'metal'), hat=('#6b4a30', 'cloth'), band=('#2f2018', 'flat'))
    face(s, ["bccccccb", "b444444b", "34455443", "3nn33nn3", "3wk33kw3", "34344343", "33wwww33", "233rr332"]); s.h.art(8, 6, ["33rwwr33"]); s.h.tone(-.3, 9, 7, 14, 7)
    hair(s, side=5, back=6, burn=5, front=["cdcdcdcd"])
    for y in range(8):
        for x in range(8): s.Ht.tone(1. if (x * 3 + y) % 4 == 0 else -.6 if (x + y * 2) % 3 == 0 else 0, x, y, x, y)
    shirt(s, 'shirt', sleeve=5, neck='open'); rolled(s, 'shirt', 4); trousers(s, 'trou', to=8); barefoot(s, 9, sandal='sand')
    for x in (5, 10, 13, 2, 17, 22): s.b.fill('stripe', x, 1, x, 10)
    s.B.fill('shirt', 0, 11, 23, 11); s.B.tone(-.6, 0, 11, 23, 11); belt(s, 'belt', 12, 'brass', over=False); s.B.fill('trou', 0, 20, 23, 20, 3.6)


@who('townswoman_a', '镇民（女，去望弥撒）', slim=True, scale=.97)
def _(s):
    flesh(s, 'wheat', hair='#241a18', eyes='#33221a', lips='#a84c4a', brow=0.5); s.mats_(dress=('#5c6e4c', 'cloth'), lace=('#e8dfca', 'flat'), mant=('#1f1b20', 'coarse', 1.4), shoe=('#2a201c', 'leather'), gold=('#d9ae4c', 'metal'), book=('#6b2a28', 'leather'))
    face(s, ["ccddddcc", "c344443c", "34455443", "3NN33NN3", "3wk33kw3", "34344343", "333rr333", "23344332"]); s.h.art(9, 3, ["nn..nn"])
    hair(s, side=6, back=7, burn=5, front=["dedccded", "ed____de"]); s.H.fill('mant', 0, 0, 5, 7); s.H.fill('mant', 18, 0, 31, 7); s.Ht.fill('mant', 0, 0, 7, 5); s.H.fill('mant', 6, 0, 17, 0); s.B.fill('mant', 16, 0, 23, 6); s.B.fill('mant', 0, 0, 5, 3); s.B.fill('mant', 10, 0, 15, 3); s.Bt.fill('mant'); s.Bt.fill(None, 2, 1, 5, 3); s.A.fill('mant', 0, 0, 15, 3); s.At.fill('mant')
    for v, r in ((s.H, range(8)), (s.B, range(7)), (s.A, range(4))):
        for y in r:
            for x in range(v.w):
                yy, xx = v.idx[0]
                if s.M[yy[y, x], xx[y, x]] == s.id['mant'] and (x + y) % 2 == 0 and y > 1:
                    for a, b in v.idx: s.alpha[a[y, x], b[y, x]] = 170
    for x in range(16, 24): s.B.dot(x, 7, 'mant' if x % 2 else None, 3)
    for x in range(16): s.A.dot(x, 4, 'mant' if x % 2 else None, 3)
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', tiers=(8,), trim=[('lace', 9)]); s.b.fill('shoe', 4, 23, 11, 23); s.B.fill('lace', 6, 0, 9, 0); s.B.dot(7, 1, 'gold', 5); cuffs(s, 'lace', 9, 1, 3)
    for y in (3, 5, 7): s.b.dot(7, y, 'gold', 4)


@who('townswoman_b', '镇民（女，赶集）', slim=True, hat='fruit')
def _(s):
    flesh(s, 'dark', hair='#120d0c', eyes='#22130b', lips='#8a3634', brow=0.62); s.mats_(blouse=('#efe6d0', 'linen', .8), sk=('#3f7f96', 'cloth'), flo=('#f0c24c', 'flat'), wrap=('#b83a4c', 'cloth', 1.1), dot=('#f4e6c4', 'flat'), sand=('#4a3020', 'leather'), bead=('#d9533a', 'metal'), apr=('#e0b04a', 'cloth', .9))
    face(s, ["33444433", "34455443", "34455443", "3nn44nn3", "3wk44kw3", "44344344", "34wwww43", "334rr433"]); s.h.art(8, 6, ["34rwwr43"])
    hair(s, side=5, back=6, burn=3, over=False); s.H.fill('wrap', 0, 0, 31, 1); s.H.fill('wrap', 24, 2, 31, 4); s.H.fill('wrap', 0, 2, 3, 3); s.H.fill('wrap', 20, 2, 23, 3); s.Ht.fill('wrap'); s.H.add(0, 0, ["+.-'+.-.'+.-.+'.-.+.-'.+.-'.+.-'", ".'+.-.'+.-.'.-+.'.-.+.'-.'+.-.+'"])
    for v in (s.H, s.Ht):
        for y in range(5 if v is s.H else 8):
            for x in range(v.w):
                yy, xx = v.idx[0]
                if (x * 2 + y * 3) % 7 == 0 and s.M[yy[y, x], xx[y, x]] == s.id['wrap']: v.dot(x, y, 'dot', 3)
    s.H.art(26, 3, ["3443", ".33.", "3..3"], 'wrap'); s.H.dot(5, 5, 'flo', 4); s.H.dot(18, 5, 'flo', 4)
    shirt(s, 'blouse', sleeve=5, neck='open'); s.B.fill('blouse', 0, 1, 23, 2); s.B.fill(None, 6, 0, 9, 2); s.B.add(0, 2, ["-'" * 12]); s.A.fill('blouse', 0, 0, 15, 4); s.A.add(0, 0, A_SHIRT, 1.2); s.A.add(0, 4, ["-'" * 8]); s.At.fill('blouse'); s.b.fill('sk', 0, 10, 23, 11)
    skirt(s, 'sk', 0, 10)
    for y in range(12, 22):
        for x in range(24):
            if (x * 5 + y * 3) % 17 == 0: s.B.dot(x, y, 'flo', 3)
    s.B.fill('flo', 0, 22, 23, 22); s.b.fill('skin', 0, 23, 23, 23); s.b.fill('sand', 4, 23, 11, 23, 2.4); s.fb.fill('sand'); apron(s, 'apr', bib=False, y1=5, pocket=True); s.B.art(5, 0, ["b....b", ".b..b.", "..bb.."], b=('bead', 4)); s.A.fill('bead', 0, 9, 15, 9)


@who('child_boy', '男孩', slim=True, scale=.66)
def _(s):
    flesh(s, 'tan', hair='#2a1a14', eyes='#3f2612', lips='#b05a4c'); s.mats_(shirt=('#e6dcc0', 'linen', .9), short=('#6a7a54', 'cloth'), brace=('#7a4a2c', 'leather'), btn=('#c8a04c', 'flat'), mud=('#7a5a3c', 'dirty'))
    face(s, ["bccdccdb", "c344443c", "34455443", "3nn44nn3", "3wk44kw3", "4wk44kw4", "4q4554q4", "344rr443"]); s.h.art(9, 5, ["vK..Kv"], K=('eye', 4), v=('white', 2)); s.h.art(10, 7, ["rwwr"])
    hair(s, side=5, back=6, burn=4, front=["dcedcedc", "edcdecde", "dc_d_c_d", "c______c"])
    shirt(s, 'shirt', sleeve=5, neck='open', folds=.9); rolled(s, 'shirt', 4); trousers(s, 'short', to=5); s.B.fill('short', 0, 16, 23, 17); s.B.add(0, 16, ["'.,.'.,.'.,.'.,.'.,.'.,.", "-" * 24]); s.b.fill('skin', 0, 18, 23, 23); s.li.fill('skin', 0, 6, 7, 11); s.b.add(4, 18, ["''.--.''", "'+.--.+'", ".'.--.'.", "........", "''..''..", "-'-'-'-'"]); s.b.art(5, 18, ["m...m."], m=('mud', 4)); s.b.art(4, 22, [".m....m.", "m.m.m..m"], m=('mud', 4)); s.fb.fill('mud')
    s.B.fill('brace', 5, 0, 5, 11); s.B.fill('brace', 10, 0, 10, 11); s.Bt.fill('brace', 1, 0, 1, 3); s.Bt.fill('brace', 6, 0, 6, 3); s.B.art(17, 0, ["3....3", ".3..3.", "..33..", "..33..", ".3..3.", "3....3", "3....3", "3....3", "3....3", "3....3", "3....3"], 'brace'); s.B.dot(5, 10, 'btn', 4); s.B.dot(10, 10, 'btn', 4); s.b.art(8, 7, ["33", "23"], 'short')


@who('child_girl', '女孩', slim=True, scale=.64)
def _(s):
    flesh(s, 'cinnamon', hair='#1f1512', eyes='#3a2010', lips='#b8544c', brow=0.5); s.mats_(dress=('#d8737c', 'cloth', .9), pin=('#f3ecd8', 'linen', .8), rib=('#e8c04a', 'cloth'), sock=('#f0e8d8', 'coarse', .8), shoe=('#4a2f22', 'leather'))
    face(s, ["bccddccb", "c344443c", "34455443", "3NN44NN3", "3wk44kw3", "4wk44kw4", "4q4554q4", "344rr443"]); s.h.art(9, 5, ["vK..Kv"], K=('eye', 4), v=('white', 2))
    hair(s, side=7, back=7, burn=5, front=["dedeeded", "ede_eded", "d______d"]); s.B.art(4, 0, ["d......d", "c......c", "d......d", "c......c", "y......y", "d......d"], y=('rib', 4)); s.H.art(5, 6, ["yy", "cd"], y=('rib', 4)); s.H.art(17, 6, ["yy", "dc"], y=('rib', 4)); s.H.art(27, 0, ["bb", "bb", "bb", "bb", "bb", "bb"], b=('hair', 1)); s.Ht.fill('hair', 3, 0, 4, 6, 1); s.H.art(11, 0, ["b"])
    bodice(s, 'dress', sleeve=6); s.A.fill('dress', 0, 0, 15, 2, 4); s.A.add(0, 2, ["-.-.-.-.-.-.-.-."]); s.At.fill('dress'); s.A.fill('pin', 0, 5, 15, 5); skirt(s, 'dress', 0, 7); s.b.fill('skin', 0, 20, 23, 20); s.b.fill('sock', 0, 21, 23, 22); s.li.fill('sock', 0, 9, 7, 10); s.li.fill('skin', 0, 8, 7, 8); shoes(s, 'shoe', h=1); s.B.fill(None, 0, 22, 23, 22); s.b.art(4, 22, ["33333333"], 'shoe'); s.b.add(4, 22, ["'..''..'"])
    apron(s, 'pin', bib=True, y1=6, pocket=True); s.B.fill('pin', 5, 2, 10, 2, 4); s.B.fill('pin', 4, 0, 5, 1, 3); s.B.fill('pin', 10, 0, 11, 1, 3); s.B.art(4, 0, ["d......d", "c......c", "d......d", "c......c", "y......y", "d......d"], y=('rib', 4)); s.B.art(17, 10, ["334433", "3.33.3", "..33..", ".3..3."], 'rib')


# ================================================================== hats, things in the hand, capes
# A hat is an item model worn in the head slot: the head fills 4..12 of the model, its face looks north, brow line at y 10.
def _weave(kind, cols, n=32, seed=1, crown=5.2):
    """Plan view of a hat, 1 pixel = 1 model pixel, centre in the middle: rings of plaited straw, felt or cloth."""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; d = np.hypot(x, y); sq = np.maximum(abs(x), abs(y)); a = np.arctan2(y, x)
    R = ramp(cols[0], cols[1] if len(cols) > 1 else 1.); t = np.full((n, n), 3.) + r.uniform(-.3, .3, (n, n))
    if kind == 'straw': t += np.where(d.astype(int) % 2, .45, -.35) + np.where(((a * d * .8).astype(int) + d.astype(int)) % 3 == 0, -.7, .15) + r.uniform(-.4, .4, (n, n))
    if kind == 'felt': t += .35 * np.sin(a * 3 + 1) + r.uniform(-.25, .25, (n, n))
    t += np.where((sq > crown) & (sq < crown + 1.2), -1.4, 0) + np.where(d > 8.6, .5, 0) + np.where(sq < 2, .3, 0)
    im = np.zeros((n, n, 4), np.uint8); im[..., :3] = R[np.clip(np.rint(t), 0, 6).astype(int)]; im[..., 3] = 255
    return im, d, a, sq


def _band(cols, rows, w=16, seed=2, grain='straw'):
    """Side strip of a hat, 16 wide: rows from the top, each (colour index, tone); a tuple of colours in cols."""
    r = np.random.default_rng(seed); R = [ramp(c) for c in cols]; im = np.zeros((16, w, 4), np.uint8); im[..., 3] = 255
    for y in range(16):
        c, t = rows[min(y, len(rows) - 1)]
        for x in range(w):
            n = (.5 if (x + y) % 2 else -.4) if grain == 'straw' else r.uniform(-.5, .5)
            im[y, x, :3] = R[c][int(np.clip(round(t + n - (.6 if x % 16 in (0, 15) else 0)), 0, 6))]
    return im


def _p(x, z, w, d):                                                       # plan uv of a rectangle
    return [(x + 8) / 2, (z + 8) / 2, (x + w + 8) / 2, (z + d + 8) / 2]


def _disc(y, r, th, rz=None, cx=8, cz=8, plan='#plan', edge='#edge', step=2):
    """Round plate out of strips that never overlap; plan texture on top and below."""
    out, rz = [], rz or r; n = int(math.ceil(rz / step)); rows = []
    for k in range(-n, n):
        zc = (k + .5) * step
        if abs(zc) >= rz: continue
        w = max(1, round(r * math.sqrt(1 - (zc / rz) ** 2))); z0 = cz + k * step
        if rows and rows[-1][0] == w: rows[-1][2] = z0 + step
        else: rows.append([w, z0, z0 + step])
    for w, z0, z1 in rows:
        a, b = (cx - w, y, z0), (cx + w, y + th, z1); u = _p(a[0], z0, 2 * w, z1 - z0)
        out.append(rp.box(a, b, {'up': plan, 'down': plan, 'north': edge, 'south': edge, 'west': edge, 'east': edge}, uv={'up': u, 'down': u, 'north': [0, 0, min(16, 2 * w), th], 'south': [0, 0, min(16, 2 * w), th], 'west': [0, 0, z1 - z0, th], 'east': [0, 0, z1 - z0, th]}))
    return out


def _crown(y0, y1, h=4.8, side='#side', plan='#plan', x0=None, x1=None, z0=None, z1=None):
    a = (8 - h if x0 is None else x0, y0, 8 - h if z0 is None else z0); b = (8 + h if x1 is None else x1, y1, 8 + h if z1 is None else z1); H = y1 - y0
    u = lambda w: [0, 0, min(16, w), H]
    return rp.box(a, b, {'up': plan, 'down': plan, 'north': side, 'south': side, 'west': side, 'east': side}, uv={'up': _p(a[0], a[2], b[0] - a[0], b[2] - a[2]), 'down': _p(a[0], a[2], b[0] - a[0], b[2] - a[2]), 'north': u(b[0] - a[0]), 'south': u(b[0] - a[0]), 'west': u(b[2] - a[2]), 'east': u(b[2] - a[2])})


HEAD = {'head': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [1.6, 1.6, 1.6]}, 'fixed': {'scale': [1, 1, 1]}, 'ground': {'scale': [.5, .5, .5]}, 'gui': {'rotation': [30, 225, 0], 'scale': [.6, .6, .6]}}


def _hat(name, el, tex):
    t = {}
    for k, im in tex.items(): rp.texture(f'item/hat_{name}_{k}', im); t[k] = f'item/hat_{name}_{k}'
    rp.model('hat_' + name, el, t, HEAD)


def hats():
    """Writes the hats as item models hat_<name>: raven, straw, vueltiao, panama, pith, kepi, peaked, fez, plume, fruit, cornette, goggles, ribbon_straw."""
    dent = lambda y, h, t: [_crown(y, y + h - 1, t), _crown(y + h - 1, y + h, t, x0=8 - t, x1=8 - 1.4), _crown(y + h - 1, y + h, t, x0=8 + 1.4, x1=8 + t), _crown(y + h - 1, y + h, t, x0=8 - 1.4, x1=8 + 1.4, z0=8 + t - 1.6)]
    # Melquíades: brim like the open wings of a raven
    P, d, a, sq = _weave('felt', ('#1b1920', 1.35), seed=5); P[(sq > 5.2) & (sq < 6.3), :3] = ramp('#3a1a24')[2]
    W = np.zeros((16, 16, 4), np.uint8); R = ramp('#201f2a', 1.4)
    for z in range(14):                                                    # long flight feathers: root at the brim, ragged tips outside
        L = [4, 6, 8, 9, 10, 10, 9, 10, 8, 9, 7, 6, 5, 3][z]
        for x in range(L): W[z, x] = (*R[int(np.clip(2.2 + (z % 2) * 1.3 + (x > L - 3) * 1.2 - (x < 2) * .8 + ((x + z * 2) % 5 == 0) * .8, 0, 6))], 255)
    wing = [rp.box((15.2, 9.7, 1), (25.2, 10, 15), '#wing', faces='up down', rot=('z', 30, (15.2, 9.7, 8)), uv={'up': [0, 0, 10, 14], 'down': [0, 14, 10, 0]}), rp.box((-9.2, 9.7, 1), (.8, 10, 15), '#wing', faces='up down', rot=('z', -30, (.8, 9.7, 8)), uv={'up': [10, 0, 0, 14], 'down': [10, 14, 0, 0]})]
    _hat('raven', _disc(9.5, 8, .7, 9) + dent(10.1, 6.4, 4.8) + wing, {'plan': P, 'edge': _band(['#1b1920'], [(0, 4), (0, 2)], grain='x'), 'side': _band(['#1b1920', '#5c2030'], [(0, 4), (0, 4), (0, 3), (0, 3), (1, 4), (1, 2), (0, 1)], grain='x'), 'wing': W})
    # field hat
    for nm, col, band, r, h in (('straw', '#d6b163', '#6b4a2c', 9.4, 4.4), ('ribbon_straw', '#dcbc74', '#8a2f2c', 9, 3.8)):
        P, d, a, sq = _weave('straw', (col, 1.), seed=7); g = np.random.default_rng(3).random((32, 32)); P[(d > r - .4) & (g < .25), 3] = 0
        _hat(nm, _disc(9.6, r, .5) + [_crown(10.1, 10.1 + h, 4.8), _crown(10.1 + h, 11.1 + h, 3.6)], {'plan': P, 'edge': _band([col], [(0, 2)]), 'side': _band([col, band], [(0, 4), (0, 3), (0, 3), (1, 4), (1, 2), (0, 2)])})
    # sombrero vueltiao, black cane plait in rings
    P, d, a, sq = _weave('straw', ('#e6d7aa', .8), seed=8); K = ramp('#241d1a'); dd = d.astype(int)
    k = (dd == 9) | (dd == 6) | ((dd == 8) & ((np.rint(a * 8.5 / 2) % 2) == 0)) | ((dd == 7) & ((np.rint(a * 7.5 / 2) % 2) == 1)) | (sq.astype(int) == 3) | ((sq.astype(int) == 1))
    P[k, :3] = K[4]; S = _band(['#e6d7aa'], [(0, 4), (0, 3), (0, 3), (0, 2)])
    for y, row in enumerate(["kkkkkkkkkkkkkkkk", ".k.k.k.k.k.k.k.k", "k...k...k...k...", ".k.k.k.k.k.k.k.k", "kkkkkkkkkkkkkkkk"]):
        for x, c in enumerate(row):
            if c == 'k': S[y, x, :3] = K[3]
    up = [rp.box((8 + 7.8, 9.7, 3), (8 + 10.4, 10.2, 13), {'up': '#plan', 'down': '#plan', 'east': '#edge', 'west': '#edge', 'north': '#edge', 'south': '#edge'}, rot=('z', 24, (15.8, 9.7, 8)), uv={'up': _p(16, 3, 2.6, 10), 'down': _p(16, 3, 2.6, 10)}), rp.box((8 - 10.4, 9.7, 3), (8 - 7.8, 10.2, 13), {'up': '#plan', 'down': '#plan', 'east': '#edge', 'west': '#edge', 'north': '#edge', 'south': '#edge'}, rot=('z', -24, (.2, 9.7, 8)), uv={'up': _p(-2.6, 3, 2.6, 10), 'down': _p(-2.6, 3, 2.6, 10)})]
    _hat('vueltiao', _disc(9.6, 8, .55, 9.4) + up + dent(10.1, 5, 4.8), {'plan': P, 'edge': _band(['#241d1a'], [(0, 3)]), 'side': S})
    P, d, a, sq = _weave('straw', ('#efe4c6', .7), seed=9); _hat('panama', _disc(9.6, 7.6, .5, 8.4) + dent(10.1, 4.8, 4.8), {'plan': P, 'edge': _band(['#e2d3ae'], [(0, 3)]), 'side': _band(['#efe4c6', '#1f1c1e'], [(0, 4), (0, 3), (0, 3), (1, 4), (1, 3)])})
    # pith helmet
    P, d, a, sq = _weave('felt', ('#e3d8b8', .7), seed=10, crown=5.4); P[(np.abs(a) < .12) | (np.abs(np.abs(a) - math.pi / 2) < .12) | (np.abs(a) > 3.02), :3] = ramp('#cbbd96')[2]
    _hat('pith', _disc(8.9, 7.6, .6, 9, cz=8.6) + [_crown(9.4, 12.2, 5.2), _crown(12.2, 14, 4.4), _crown(14, 15.1, 3), _crown(15.1, 15.9, .9)], {'plan': P, 'edge': _band(['#cbbd96'], [(0, 3)], grain='x'), 'side': _band(['#e3d8b8', '#9a8a60'], [(0, 4), (0, 3), (1, 4), (1, 2)], grain='x')})
    # soldier's kepi and officer's peaked cap
    vis = lambda z, r: [rp.box((3.6, 9.4, z - 3.4), (12.4, 9.8, z), '#visor', rot=('x', r, (8, 9.6, z)), uv={'up': [0, 0, 8.8, 3.4], 'down': [0, 0, 8.8, 3.4]})]
    V = _band(['#1a1718'], [(0, 5), (0, 3), (0, 2), (0, 1)], grain='x')
    P, d, a, sq = _weave('felt', ('#8b8d86', 1.), seed=11, crown=4.4); _hat('kepi', [_crown(9.3, 11.1, 4.9, side='#band'), _crown(11.1, 13, 4.7), _crown(13, 13.6, 4.7, z0=5.4)] + vis(3.3, -18), {'plan': P, 'side': _band(['#8b8d86'], [(0, 4), (0, 3)], grain='x'), 'band': _brass(_band(['#8a2f2c'], [(0, 4), (0, 2)], grain='x')), 'visor': V})
    P, d, a, sq = _weave('felt', ('#73776f', 1.), seed=12, crown=9); P[(sq > 4.8) & (sq < 5.8), :3] = ramp('#9c2f2c')[2]; _hat('peaked', [_crown(9.3, 11.5, 4.9, side='#band')] + _disc(11.5, 6.4, 1.5, plan='#plan', edge='#side') + [rp.box((5, 11, 2.6), (11, 13.6, 3.2), '#badge', faces='north', uv={'north': [0, 0, 6, 2.6]})] + vis(3.3, -24), {'plan': P, 'side': _band(['#73776f'], [(0, 4), (0, 2)], grain='x'), 'band': _brass(_band(['#9c2f2c'], [(0, 4), (0, 3), (0, 2)], grain='x'), 1), 'visor': V, 'badge': _art(["..45..", ".4554.", "..43.."], {'4': ('#e0b850', 4), '5': ('#e0b850', 6), '3': ('#e0b850', 2)})})
    # fez
    P, d, a, sq = _weave('felt', ('#9c2a2c', 1.), seed=13, crown=9); P[sq < 1, :3] = ramp('#1c181a')[3]; T = np.zeros((16, 16, 4), np.uint8); T[..., :3] = ramp('#201b1e', 1.4)[3]; T[::1, ::2, :3] = ramp('#201b1e', 1.4)[5]; T[..., 3] = 255
    _hat('fez', [_crown(9.6, 13.2, 4.75), _crown(13.2, 17, 4.35), rp.box((8, 17, 7.8), (12.6, 17.3, 8.2), '#tas'), rp.box((12.6, 12.4, 7.5), (13.3, 17.3, 8.5), '#tas')], {'plan': P, 'side': _band(['#9c2a2c'], [(0, 4), (0, 3), (0, 3), (0, 2)], grain='x'), 'tas': T})
    # the French matron's plumed hat, worn tilted
    P, d, a, sq = _weave('felt', ('#4a2850', 1.2), seed=14); F = np.zeros((16, 16, 4), np.uint8); R = ramp('#eaa04e', 1.1); R2 = ramp('#d8788c')
    for x in range(16):                                                    # an ostrich feather curling over, fronds hanging from the quill
        q = 10.5 - 8.6 * math.sin(min(1, (x + 1) / 13) * math.pi / 2) + max(0, x - 11) * 1.5; w = [2, 3, 3, 4, 5, 6, 6, 7, 7, 7, 7, 6, 6, 5, 4, 2][x]
        for y in range(16):
            if q - 1.4 <= y <= q + w - (x % 3 == 1) * 1.6: F[y, x] = (*(R if x < 11 else R2)[int(np.clip(4.6 - (y - q) * .42 + (abs(y - q) < .6) * 1.2 + (x % 2) * .8, 0, 6))], 255)
    pl = [rp.box((3.5, 11.6, 9), (15.5, 20.6, 9), '#plume', faces='north south', rot=('y', -38, (11, 12, 9)), uv={'north': [16, 0, 0, 16], 'south': [0, 0, 16, 16]}), rp.box((6, 11.2, 11), (17, 18.6, 11), '#plume', faces='north south', rot=('y', -64, (9, 12, 9)), uv={'north': [16, 0, 0, 16], 'south': [0, 0, 16, 16]}), rp.box((5, 11.4, 7), (15, 18, 7), '#plume', faces='north south', rot=('y', -14, (9, 12, 7)), uv={'north': [16, 0, 0, 16], 'south': [0, 0, 16, 16]})]
    ro = _art([".rR.", "rRrr", "RrRl", ".lr."], {'r': ('#c22f4c', 2), 'R': ('#c22f4c', 5), 'l': ('#4a7a4a', 3)})
    _hat('plume', _disc(9.9, 9.2, .5) + [_crown(10.4, 13.4, 4.8), _crown(13.4, 14.2, 3.8)] + pl + [rp.box((9.5, 10.4, 1.6), (13.5, 14.4, 3), '#rose', uv={f: [0, 0, 4, 4] for f in ('north', 'south', 'up', 'down', 'west', 'east')})], {'plan': P, 'edge': _band(['#4a2850'], [(0, 4)], grain='x'), 'side': _band(['#4a2850', '#e2b850'], [(0, 4), (0, 3), (1, 4), (0, 1)], grain='x'), 'plume': F, 'rose': ro})
    # market woman's basket of fruit
    B = _band(['#b98a4a'], [(0, 5), (0, 2), (0, 4), (0, 2), (0, 4), (0, 1)]); P, d, a, sq = _weave('straw', ('#a87a3e', 1.2), seed=15, crown=9); pad, *_ = _weave('felt', ('#e0b04a', 1.), seed=16, crown=9)
    col = lambda c, s=1.: _band([c], [(0, 5), (0, 4), (0, 3), (0, 2), (0, 1)], grain='x')
    fr = []
    for x, z, c, w, h, an in ((3, 5, 'mango', 4, 3.4, 10), (9.5, 3.5, 'papaya', 4.5, 4, -15), (4.5, 10.5, 'papaya', 4, 3.6, 20), (11.4, 9.4, 'mango', 3.6, 3.4, 0), (7.4, 7.4, 'avocado', 3.2, 4.6, 40)): fr.append(rp.box((x, 16.6, z), (x + w, 16.6 + h, z + w), '#' + c, rot=('y', an, (x + w / 2, 17, z + w / 2))))
    ban = [rp.box((6 + i * 1.3, 18.6, 1.5), (7.2 + i * 1.3, 19.9, 9), '#banana', rot=('x', -14 - 3 * i, (8, 18.6, 9))) for i in range(4)]
    _hat('fruit', _disc(12.6, 4.6, 1.4, plan='#pad', edge='#padside') + _disc(14, 7, 3, edge='#side') + fr + ban, {'plan': P, 'side': B, 'pad': pad, 'padside': col('#e0b04a'), 'mango': col('#d9662c'), 'papaya': col('#d8a23c'), 'avocado': col('#4d6b34'), 'banana': col('#eccb3e')})
    # cornette of the sisters of charity: a starched white boat
    L = _band(['#f6f3ea', '#d9d8d6'], [(0, 5), (0, 4), (0, 4), (0, 3), (0, 3), (1, 3)], grain='x'); P, d, a, sq = _weave('felt', ('#f6f3ea', .6), seed=17, crown=9)
    wg = [rp.box((8 + 4.2, 9, 2.4), (8 + 15, 9.4, 13), '#plan', rot=('z', 26, (12.2, 9.2, 8)), uv={'up': _p(12, 2, 10.8, 10.6), 'down': _p(12, 2, 10.8, 10.6)}), rp.box((8 - 15, 9, 2.4), (8 - 4.2, 9.4, 13), '#plan', rot=('z', -26, (3.8, 9.2, 8)), uv={'up': _p(-7, 2, 10.8, 10.6), 'down': _p(-7, 2, 10.8, 10.6)})]
    wf = [rp.box((8 + 4, 9, 2.2), (8 + 14.5, 12.6, 2.6), '#side', rot=('z', 26, (12.2, 9.2, 8))), rp.box((8 - 14.5, 9, 2.2), (8 - 4, 12.6, 2.6), '#side', rot=('z', -26, (3.8, 9.2, 8)))]
    _hat('cornette', [_crown(9.6, 13.4, 4.9), _crown(13.4, 14.6, 3.6)] + wg + wf, {'plan': P, 'side': L})
    # Gaston's flying goggles pushed up on the forehead
    G = _art(["bbbbb", "bggGb", "bgGgb", "bGggb", "bbbbb"], {'b': ('#c79a48', 4), 'g': ('#7fb4c2', 3), 'G': ('#7fb4c2', 6)}); le = _band(['#5c3820'], [(0, 4), (0, 2)], grain='x')
    _hat('goggles', [rp.box((3.3, 10, 3.3), (12.7, 11.6, 12.7), '#lea', faces='north south west east')] + [rp.box((x, 9.4, 2.3), (x + 3.6, 12.6, 3.4), {'north': '#glass', 'up': '#lea', 'down': '#lea', 'west': '#lea', 'east': '#lea'}, faces='north up down west east', uv={'north': [0, 0, 5, 5]}) for x in (3.9, 8.5)], {'lea': le, 'glass': G})


def _art(rows, leg):
    """Small texture from letters, on a transparent 16x16 sheet; leg: letter -> (colour, tone)."""
    im = np.zeros((16, 16, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in leg: im[y, x] = (*ramp(leg[c][0])[leg[c][1]], 255)
    return im


def _brass(im, y=0):
    im[y:y + 2, 4:6, :3] = ramp('#e0b850')[5]; im[y + 1, 5, :3] = ramp('#e0b850')[2]; return im


# ---- held things: the model is placed where it should be in front of the standing figure, the hand transform is solved for that place
def _rot(ax, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); m = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]; m[i, i] = m[j, j] = c; m[i, j], m[j, i] = -s, s; return m


def _tr(x, y, z): m = np.eye(4); m[:3, 3] = (x, y, z); return m


FIG = _tr(0, 24, 0) @ np.diag([1., -1., -1., 1.])                          # game model space (y down, face to -z) -> figure space (feet at 0, face to +z)


def _hand(slim=False): return FIG @ _tr(-5 + .5 * slim, 2, 0) @ _rot('x', -18) @ _rot('x', -90) @ _rot('y', 180) @ _tr(1, 2, -10)


def _hold(name, el, tex, at, tilt=(), scale=1.):
    """Held item hold_<name>: its model centre comes to `at` in figure space (hand is near (-6, 13, 3)), turned by tilt [(axis, degrees)...]."""
    t = {}
    for k, im in tex.items(): rp.texture(f'item/hold_{name}_{k}', im); t[k] = f'item/hold_{name}_{k}'
    R = np.eye(4)
    for ax, dg in tilt: R = R @ _rot(ax, dg)
    D = np.linalg.inv(_hand()) @ _tr(*at) @ R @ np.diag([-1., 1., -1., 1.]); m = D[:3, :3]
    ry = math.asin(max(-1, min(1, m[0, 2]))); rx = math.atan2(-m[1, 2], m[2, 2]); rz = math.atan2(-m[0, 1], m[0, 0])
    tf = {'rotation': [round(math.degrees(v), 3) for v in (rx, ry, rz)], 'translation': [round(float(v), 3) for v in D[:3, 3]], 'scale': [scale] * 3}
    rp.model('hold_' + name, el, t, {'thirdperson_righthand': tf, 'fixed': {'scale': [1, 1, 1]}, 'ground': {'scale': [.5, .5, .5]}, 'firstperson_righthand': {'rotation': [0, 180, 0], 'translation': [2, 2, 0], 'scale': [.5, .5, .5]}, 'gui': {'rotation': [20, 200, 0], 'scale': [.5, .5, .5]}})


def held():
    """Writes the things people hold as item models hold_<name>: rifle, machete, net, parasol, accordion, sabre, wrench."""
    c = lambda col, s=1., g='x': _band([col], [(0, 4), (0, 3), (0, 3), (0, 2)], grain=g)
    st, wd, br, ir = c('#8d9498'), c('#7a4a28'), c('#cda24a'), c('#3f4246')
    _hold('rifle', [rp.box((7.4, -14, 7.2), (8.8, -7, 9.4), '#wood'), rp.box((7.5, -7, 7.6), (8.7, -3, 9), '#wood', rot=('x', 8, (8, -7, 8))), rp.box((7.5, -3, 7.2), (8.7, 14, 8.6), '#wood'), rp.box((7.7, -4, 6.6), (8.5, 1, 7.4), '#iron'), rp.box((7.75, 1, 6.7), (8.45, 24, 7.4), '#iron'), rp.box((8.6, -2.6, 7.2), (10.4, -2, 7.7), '#iron'), rp.box((7.4, 6, 6.5), (8.8, 6.8, 8.7), '#steel'), rp.box((7.4, 13, 6.5), (8.8, 13.8, 8.7), '#steel'), rp.box((7.4, -14.5, 7.1), (8.8, -14, 9.5), '#steel'), rp.box((7.9, -5.4, 8.9), (8.3, -3.6, 10.3), '#iron'), rp.box((7.9, 24, 7), (8.3, 31, 7.4), '#steel'), rp.box((7.9, -10, 9.4), (8.3, 8, 9.7), '#strap')], {'wood': wd, 'iron': ir, 'steel': st, 'strap': c('#5a3a24')}, (-6.6, 14.8, 4.4), [('x', 3), ('z', 2)], .65)
    bl = _band(['#a9b0b2'], [(0, 6), (0, 4), (0, 3), (0, 2)], grain='x')
    _hold('machete', [rp.box((7.4, 4.5, 7.2), (8.6, 8.5, 8.8), '#wood'), rp.box((7.2, 8.3, 7), (8.8, 8.9, 9), '#steel'), rp.box((7.8, 8.9, 6.6), (8.2, 19, 8.8), '#blade'), rp.box((7.8, 19, 5.6), (8.2, 22, 8.4), '#blade'), rp.box((7.8, 22, 5.4), (8.2, 23, 7.2), '#blade')], {'wood': c('#5a3a24'), 'steel': st, 'blade': bl}, (-6, 14, 3.4), [('x', 74)])
    N = np.zeros((16, 16, 4), np.uint8); N[::2, :] = (238, 234, 218, 150); N[:, ::2] = (238, 234, 218, 150); ring = [rp.box((8 + 5 * math.cos(q) - .4, 22 + 5 * math.sin(q) - 1.35, 7.6), (8 + 5 * math.cos(q) + .4, 22 + 5 * math.sin(q) + 1.35, 8.4), '#ring', rot=('z', math.degrees(q) if abs(math.degrees(q)) <= 45 else math.degrees(q) - 180 if math.degrees(q) > 135 else math.degrees(q) + 180 if math.degrees(q) < -135 else 0, (8 + 5 * math.cos(q), 22 + 5 * math.sin(q), 8))) if abs(math.cos(q)) > .6 else rp.box((8 + 5 * math.cos(q) - 1.35, 22 + 5 * math.sin(q) - .4, 7.6), (8 + 5 * math.cos(q) + 1.35, 22 + 5 * math.sin(q) + .4, 8.4), '#ring', rot=('z', math.degrees(q) - math.copysign(90, q), (8 + 5 * math.cos(q), 22 + 5 * math.sin(q), 8))) for q in np.arange(-3.0, 3.1, math.pi / 6)]
    _hold('net', [rp.box((7.6, -14, 7.6), (8.4, 17, 8.4), '#wood')] + ring + [rp.box((3.6, 17.6, 8.2), (12.4, 26.4, 12), '#net', faces='up down west east'), rp.box((4.6, 18.6, 12), (11.4, 25.4, 16), '#net'), rp.box((6, 20, 16), (10, 24, 19), '#net')], {'wood': c('#b58a52'), 'ring': st, 'net': N}, (-7, 17.6, 4.8), [('x', 6), ('z', 7)], .78)
    # an open parasol, eight painted gores with a scalloped edge
    n = 32; yy, xx = np.mgrid[0:n, 0:n] - 15.5; an, d = np.arctan2(yy, xx), np.hypot(xx, yy); A, B = ramp('#d8475c'), ramp('#f6e3b6', .8); S = np.zeros((n, n, 4), np.uint8); g = ((an + math.pi) / (2 * math.pi) * 8).astype(int) % 2; t = np.clip(np.rint(3.6 - d * .12 + np.where(np.abs(((an + math.pi) / (2 * math.pi) * 8) % 1 - .5) > .42, -1, 0)), 0, 6).astype(int)
    S[..., :3] = np.where(g[..., None] == 0, A[t], B[t]); S[..., 3] = 255; S[(d > 13) & (d < 14.2), :3] = ramp('#e2b850')[4]
    fr = _band(['#f6e3b6', '#d8475c'], [(1, 4), (0, 4)], grain='x')
    _hold('parasol', [rp.box((7.6, 0, 7.6), (8.4, 28, 8.4), '#wood'), rp.box((7.2, -1, 7.2), (8.8, 2, 8.8), '#gold')] + _disc(24.6, 14, .6, plan='#top', edge='#edge') + _disc(25.6, 11.5, 1.1, plan='#top', edge='#edge') + _disc(26.7, 8, 1.1, plan='#top', edge='#edge') + _disc(27.8, 4, 1, plan='#top', edge='#edge') + [rp.box((7.6, 28.8, 7.6), (8.4, 31, 8.4), '#gold')], {'wood': c('#8a5a34'), 'gold': br, 'top': S, 'edge': fr}, (-8.4, 21, 3.2), [('x', -4), ('z', 13)])
    # button accordion in front of the belly
    bel = _band(['#a8332c', '#e2c060'], [(0, 4)], grain='x')
    for x in range(16): bel[:, x, :3] = ramp('#a8332c')[[5, 1, 3, 2][x % 4]]
    for x in range(1, 16, 4): bel[0, x, :3] = bel[8, x, :3] = ramp('#e2c060')[4]
    cs = _band(['#5a2a20', '#d9b45a'], [(1, 4), (0, 4), (0, 3), (0, 3), (0, 2), (0, 3), (0, 3), (0, 2), (1, 2)], grain='x'); cs[2:7:2, 1:4:2, :3] = (240, 234, 214)
    _hold('accordion', [rp.box((0, 4, 5.5), (4, 13, 11), '#case'), rp.box((12, 4, 5.5), (16, 13, 11), '#case'), rp.box((4, 4.6, 6), (12, 12.4, 10.5), '#bellows'), rp.box((-.6, 6, 7), (0, 11, 9.5), '#strap'), rp.box((16, 6, 7), (16.6, 11, 9.5), '#strap')], {'case': cs, 'bellows': bel, 'strap': c('#5a3a24')}, (0, 16, 5.6), [('z', -6), ('x', -8)], 1.)
    _hold('sabre', [rp.box((7.5, 5, 7.4), (8.5, 8.4, 8.6), '#grip'), rp.box((7.3, 8.4, 6.6), (8.7, 8.9, 9.6), '#gold'), rp.box((7.7, 4.6, 9.2), (8.3, 8.6, 9.7), '#gold'), rp.box((7.8, 8.9, 7.2), (8.2, 17, 8.7), '#blade'), rp.box((7.8, 16.9, 7.1), (8.2, 24, 8.4), '#blade', rot=('x', -8, (8, 17, 8)))], {'grip': c('#1f1b1c'), 'gold': br, 'blade': bl}, (-6, 14, 3.2), [('x', 118)])
    _hold('wrench', [rp.box((7.3, 2, 7.6), (8.7, 12, 8.4), '#steel'), rp.box((6.2, 12, 7.4), (9.8, 14, 8.6), '#steel'), rp.box((6.2, 14, 7.4), (7.4, 16.4, 8.6), '#steel'), rp.box((8.6, 14, 7.4), (9.8, 16.4, 8.6), '#steel'), rp.box((6.6, 0, 7.5), (9.4, 2, 8.5), '#steel')], {'steel': c('#7d8488')}, (-6, 14, 3.4), [('x', 80)], .8)


def capes():
    """Writes the capes textures/entity/people/cape_<name>.png (64x32): blanket, ermine, gypsy."""
    r = np.random.default_rng(4)
    def sheet_(paint):
        im = np.zeros((32, 64, 4), np.uint8)
        for y in range(18):
            for x in range(23):
                c, t = paint((x - 1) if x < 12 else 22 - x, y - 1, x >= 12); im[y, x] = (*ramp(c)[int(np.clip(round(t), 0, 6))], 255)
        return im
    fold = lambda x, y: [.2, .9, 0, -.9, .3, .9, -.2, -.9, .5, .2, 0][x % 11] * (.4 + y / 22) - (y > 14) * .7 + (y < 1) * .8
    stripes = {2: '#c2a877', 3: '#2f4a52', 4: '#c2a877', 9: '#c2a877', 13: '#2f4a52', 14: '#c2a877'}
    rp.texture('entity/people/cape_blanket', sheet_(lambda x, y, i: (stripes.get(y, '#6d3c33') if y < 15 else '#c2a877' if x % 2 else '#8a6a48', 3 + fold(x, y) - i * 1.2 + r.uniform(-.7, .7) + ((x + y) % 2) * .3)))
    tail = {(2, 3), (7, 2), (4, 6), (9, 7), (1, 9), (6, 10), (3, 13), (8, 13), (5, 15)}
    rp.texture('entity/people/cape_ermine', sheet_(lambda x, y, i: ('#6b1f2c', 1.6) if i else ('#1a1718', 3) if (x, y) in tail or (x, y - 1) in tail else ('#d9ae4c', 4) if y == 16 else ('#f2eee4', 3.6 + fold(x, y) * .7 + r.uniform(-.4, .4))))
    star = {(4, 7), (5, 7), (4, 8), (5, 8), (4, 5), (5, 5), (2, 7), (2, 8), (7, 7), (7, 8), (4, 10), (5, 10), (3, 6), (6, 6), (3, 9), (6, 9)}
    rp.texture('entity/people/cape_gypsy', sheet_(lambda x, y, i: ('#5c2030', 2) if i else ('#c39a42', 4) if (x, y) in star or y in (13,) or (y == 14 and x % 2) else ('#7a5a34', 3) if (x, y) in {(1, 11), (2, 11), (1, 12), (2, 12), (8, 3), (8, 4), (7, 3)} else ('#26303a', 3.2 + fold(x, y) + r.uniform(-.3, .3) - (y > 15) * 1)))


def _quads(name, M):
    """Quads of one item model of the pack for figure(), carried by the 4x4 matrix M (model pixels -> figure space)."""
    import json
    from . import models
    m = json.load(open(os.path.join(rp.NS, 'models', 'item', name + '.json'), encoding='utf-8')); T = rp._T(); out = []
    for o, u, v, n, uv0, uu, vv, t, *_r in models.quads_of(m['elements'], m['textures'], T):
        out.append(((M @ [*(o * 16), 1])[:3], M[:3, :3] @ (u * 16), M[:3, :3] @ (v * 16), (uv0, uu, vv), T.im[t]))
    return out, m.get('display', {})


def dressed(id, **k):
    """figure() of a person with the hat, cape and held thing it gets from put()."""
    p = PEOPLE[id]; ex = []
    if p['hat']: ex += _quads('hat_' + p['hat'], _tr(0, 28, 0) @ np.diag([-1., 1., -1., 1.]) @ _tr(-8, -8, -8))[0]
    if p['hand'] and '{' not in p['hand']:
        q, d = _quads('hold_' + p['hand'], np.eye(4)); t = d['thirdperson_righthand']; rx, ry, rz = t['rotation']
        ex += _quads('hold_' + p['hand'], _hand(p['slim']) @ _tr(*t['translation']) @ _rot('x', rx) @ _rot('y', ry) @ _rot('z', rz) @ np.diag([t['scale'][0]] * 3 + [1.]) @ _tr(-8, -8, -8))[0]
    if p['cape']:
        A = np.asarray(Image.open(os.path.join(rp.NS, 'textures', 'entity', 'people', 'cape_' + p['cape'] + '.png')).convert('RGBA')); C = _tr(0, 24, -2) @ _rot('x', 6)
        for o, u, v, r in _box_quads(-5, -16, -1, 10, 16, 1, 0, 0, 0):
            S = C @ _rot('y', 180) @ _tr(0, 0, .5); ex.append(((S @ [*o, 1])[:3], S[:3, :3] @ u, S[:3, :3] @ v, r, A))
    return figure(skin(id, p['slim']), slim=p['slim'], extra=ex, arm=-18 if p['hand'] else 0, **k)


# ================================================================== paintings
class Pic:
    """A picture drawn K times larger than its final pixels, in final-pixel coordinates, then brought down with care."""
    def __init__(self, w, h, bg='#000000', K=10, seed=1):
        self.W, self.H, self.K = w, h, K; self.rng = np.random.default_rng(seed)
        self.a = np.tile(_rgb8(bg), (h * K, w * K, 1)); self.y, self.x = np.mgrid[0:h * K, 0:w * K].astype(np.float32); self.x = (self.x + .5) / K; self.y = (self.y + .5) / K

    # -- masks (0..1 arrays)
    def _pil(self, f):
        im = Image.new('L', (self.W * self.K, self.H * self.K), 0); f(ImageDraw.Draw(im)); return np.asarray(im, np.float32) / 255

    def poly(self, *p): return self._pil(lambda d: d.polygon([(x * self.K, y * self.K) for x, y in p], fill=255))
    def ell(self, cx, cy, rx, ry=None, rot=0):
        ry = ry or rx; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); X, Y = self.x - cx, self.y - cy
        return (((X * c + Y * s) / rx) ** 2 + ((-X * s + Y * c) / ry) ** 2 <= 1).astype(np.float32)

    def box(self, x0, y0, x1, y1): return ((self.x >= x0) & (self.x < x1) & (self.y >= y0) & (self.y < y1)).astype(np.float32)

    def curve(self, pts, w, w1=None):
        """Smooth stroke through the points, width w (tapering to w1)."""
        P = _spline(pts); w1 = w if w1 is None else w1
        def f(d):
            for i, (x, y) in enumerate(P):
                r = (w + (w1 - w) * i / len(P)) / 2 * self.K; d.ellipse([x * self.K - r, y * self.K - r, x * self.K + r, y * self.K + r], fill=255)
        return self._pil(f)

    def shape(self, *pts): return self.poly(*_spline(list(pts) + [pts[0]], closed=True))     # smooth closed outline

    def text(self, s, x, y, h, font='ROCKB.TTF', anchor='mm', sx=1.):
        """Letters of height h (final pixels), stretched sideways by sx."""
        f = font_of(font, 200); b = f.getbbox(s); g = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(g).text((4 - b[0], 4 - b[1]), s, font=f, fill=255)
        hh = max(1, int(h * self.K)); ww = max(1, int(g.width * hh / g.height * sx)); g = g.resize((ww, hh), Image.LANCZOS); im = Image.new('L', (self.W * self.K, self.H * self.K), 0)
        px = x * self.K - (ww / 2 if anchor[0] == 'm' else 0 if anchor[0] == 'l' else ww); py = y * self.K - (hh / 2 if anchor[1] == 'm' else 0); im.paste(g, (int(px), int(py))); return np.asarray(im, np.float32) / 255

    # -- painting
    def paint(self, m, col, al=1.):
        c = _rgb8(col) if isinstance(col, str) else col; m = (m * al)[..., None]; self.a = self.a * (1 - m) + c * m; return self

    def soft(self, m, col, r, al=1.): return self.paint(self.blur(m, r), col, al)
    def blur(self, m, r):
        from scipy.ndimage import gaussian_filter
        return gaussian_filter(m, r * self.K)

    def solid(self, m, col, r=3., amb=.62, lit=.62, light=(-.55, -.62, .56), spec=0., grain=0., spread=1., tex=None):
        """Shape with volume: the outline is blown up like a cushion of edge radius r and lit from the upper left."""
        from scipy.ndimage import distance_transform_edt, gaussian_filter
        b = m > .5; d = distance_transform_edt(b) / self.K; h = np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)) * r; h = gaussian_filter(h, self.K * min(1.2, r / 3))
        gy, gx = np.gradient(h * self.K); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array(light) / np.linalg.norm(light)
        t = np.clip(n @ L, 0, 1); v = amb + lit * t
        if grain: v = v + gaussian_filter(self.rng.normal(0, 1, v.shape), self.K * .45) * grain * 3
        if tex is not None: v = v + tex
        R = ramp(col, spread); q = np.clip((v - 1.0) * 5 + 3, 0, 6); lo = np.floor(q).astype(int); f = (q - lo)[..., None]; c = R[lo] * (1 - f) + R[np.minimum(lo + 1, 6)] * f
        if spec: c = c + (np.clip(n @ (L + np.array([0, 0, .6])) / np.linalg.norm(L + np.array([0, 0, .6])), 0, 1) ** 28)[..., None] * 255 * spec
        self.a = self.a * (1 - m[..., None]) + np.clip(c, 0, 255) * m[..., None]; return self

    def noise(self, amp, scale=1.):
        from scipy.ndimage import gaussian_filter
        n = gaussian_filter(self.rng.normal(0, 1, self.a.shape[:2]), scale * self.K, mode='wrap'); n /= n.std(); self.a = np.clip(self.a + n[..., None] * amp, 0, 255); return self

    def weave(self, amp=3):                                               # brush strokes along a slow swirl
        from scipy.ndimage import gaussian_filter
        n = gaussian_filter(self.rng.normal(0, 1, self.a.shape[:2]), (self.K * .25, self.K * 1.6), mode='wrap'); n /= n.std(); self.a = np.clip(self.a + n[..., None] * amp, 0, 255); return self

    def vignette(self, k=.5, p=2.2):
        d = np.hypot((self.x - self.W / 2) / self.W * 2, (self.y - self.H / 2) / self.H * 2) / 1.414; self.a *= (1 - k * d ** p)[..., None]; return self

    def grade(self, dark, mid, light, gamma=1.):
        """Turns the picture into three-tone print or photograph colours."""
        g = (self.a @ [.3, .59, .11] / 255) ** gamma; D, M, L = _rgb8(dark), _rgb8(mid), _rgb8(light); g = g[..., None]
        self.a = np.where(g < .5, D + (M - D) * g * 2, M + (L - M) * (g * 2 - 1)); return self

    def done(self, colours=40, sharp=1.2, dither=False):
        im = Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8)).resize((self.W, self.H), Image.BOX)
        if sharp: im = im.filter(ImageFilter.UnsharpMask(1.1, int(sharp * 100), 0))
        self.im = im.quantize(colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE, kmeans=2).convert('RGB') if colours else im
        self.px = self.im.load(); return self

    # -- after done(): single pixels
    def dots(self, x, y, rows, leg):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c in leg and 0 <= x + i < self.W and 0 <= y + j < self.H: self.px[x + i, y + j] = tuple(int(v) for v in _rgb8(leg[c]))
        return self

    def say(self, s, x, y, col, big=False, gap=1):
        """Text in the small pixel lettering (3x5, big = 5x7); returns the width."""
        x0 = x
        for ch in s:
            g, up = small(ch, big)
            for j, r in enumerate(g):
                for i, c in enumerate(r):
                    if c == '#' and 0 <= x + i < self.W and 0 <= y + j - up < self.H: self.px[x + i, y + j - up] = tuple(int(v) for v in _rgb8(col))
            x += len(g[0]) + gap
        return x - x0 - gap

    def mid(self, s, y, col, big=False, gap=1, cx=None):
        w = sum(len(small(c, big)[0][0]) + gap for c in s) - gap; self.say(s, int(round((cx if cx is not None else self.W / 2) - w / 2)), y, col, big, gap); return self

    def frame(self, col='#b08a3e', w=2, inner='#2a1a10'):
        """Moulded frame round the picture, lit from the upper left."""
        R = ramp(col, 1.3); I = ramp(inner)
        for k in range(w):
            for x in range(k, self.W - k): self.px[x, k] = tuple(int(v) for v in R[min(6, 5 - k + (x % 3 == 0))]); self.px[x, self.H - 1 - k] = tuple(int(v) for v in R[max(0, 1 + k - (x % 3 == 0))])
            for y in range(k, self.H - k): self.px[k, y] = tuple(int(v) for v in R[min(6, 4 - k + (y % 3 == 0))]); self.px[self.W - 1 - k, y] = tuple(int(v) for v in R[max(0, 2 + k - (y % 3 == 0))])
        for x in range(w, self.W - w): self.px[x, w] = tuple(int(v) for v in I[2])
        for y in range(w, self.H - w): self.px[w, y] = tuple(int(v) for v in I[2])
        return self


def _spline(p, closed=False, n=14):
    p = [np.array(q, float) for q in p]; out = []; m = len(p)
    for i in range(m - 1):
        a = p[i - 1] if i > 0 else (p[-2] if closed else p[0]); b, c = p[i], p[i + 1]; d = p[i + 2] if i + 2 < m else (p[1] if closed else p[-1])
        for t in np.linspace(0, 1, n, endpoint=False): out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(p[-1])]


def _font(txt):
    out = {}
    for ln in txt.strip('\n').split('\n'):
        ch, *rows = ln.split(' '); out[ch if ch != '_' else ' '] = rows
    return out


FONT3 = _font("""A .#. #.# ### #.# #.#
B ##. #.# ##. #.# ##.
C .## #.. #.. #.. .##
D ##. #.# #.# #.# ##.
E ### #.. ##. #.. ###
F ### #.. ##. #.. #..
G .## #.. #.# #.# .##
H #.# #.# ### #.# #.#
I # # # # #
J ..# ..# ..# #.# .#.
K #.# #.# ##. #.# #.#
L #.. #.. #.. #.. ###
M #...# ##.## #.#.# #...# #...#
N #..# ##.# #.## #..# #..#
Ñ #### ##.# #.## #..# #..#
O .#. #.# #.# #.# .#.
P ##. #.# ##. #.. #..
Q .#. #.# #.# .#. ..#
R ##. #.# ##. #.# #.#
S .## #.. .#. ..# ##.
T ### .#. .#. .#. .#.
U #.# #.# #.# #.# ###
V #.# #.# #.# #.# .#.
W #...# #...# #.#.# ##.## #...#
X #.# #.# .#. #.# #.#
Y #.# #.# .#. .#. .#.
Z ### ..# .#. #.. ###
0 ### #.# #.# #.# ###
1 .# ## .# .# .#
2 ##. ..# .#. #.. ###
3 ##. ..# .#. ..# ##.
4 #.# #.# ### ..# ..#
5 ### #.. ##. ..# ##.
6 .## #.. ### #.# ###
7 ### ..# ..# .#. .#.
8 ### #.# ### #.# ###
9 ### #.# ### ..# ##.
. . . . . #
, . . . # #
: . # . # .
- .. .. ## .. ..
$ .## ##. .#. .## ##.
_ .. .. .. .. ..
! # # # . #
/ ..# ..# .#. #.. #..""")
FONT5 = _font("""A .###. ##.## ##.## ##### ##.## ##.## ##.##
B ####. ##.## ##.## ####. ##.## ##.## ####.
C .#### ##... ##... ##... ##... ##... .####
D ####. ##.## ##.## ##.## ##.## ##.## ####.
E ##### ##... ##... ####. ##... ##... #####
F ##### ##... ##... ####. ##... ##... ##...
G .#### ##... ##... ##.## ##.## ##.## .####
H ##.## ##.## ##.## ##### ##.## ##.## ##.##
I ## ## ## ## ## ## ##
L ##... ##... ##... ##... ##... ##... #####
M ##...## ###.### ####### ##.#.## ##...## ##...## ##...##
N ##..## ###.## ###### ##.### ##..## ##..## ##..##
O .###. ##.## ##.## ##.## ##.## ##.## .###.
P ####. ##.## ##.## ####. ##... ##... ##...
R ####. ##.## ##.## ####. ##.## ##.## ##.##
S .#### ##... ##... .###. ...## ...## ####.
T ###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##..
U ##.## ##.## ##.## ##.## ##.## ##.## .###.
V ##.## ##.## ##.## ##.## ##.## .###. ..#..
0 .###. ##.## ##.## ##.## ##.## ##.## .###.
1 .## ### .## .## .## .## .##
2 ####. ...## ...## .###. ##... ##... #####
3 ####. ...## ...## .###. ...## ...## ####.
4 ##.## ##.## ##.## ##### ...## ...## ...##
5 ##### ##... ####. ...## ...## ...## ####.
7 ##### ...## ...## ..##. ..##. .##.. .##..
$ ..#.. .#### ##.#. .###. .#.## ####. ..#..
_ ... ... ... ... ... ... ...""")


def small(ch, big=False):
    """(rows, rows that stand above the capitals) of a small letter; ÁÉÍÓÚ get their accent as a dot or two."""
    F = FONT5 if big else FONT3
    if ch in F: return F[ch], 0
    g = F['AEIOU'['ÁÉÍÓÚ'.index(ch)]]; w = max(len(g[0]), 2); a = ('.' * (w // 2) + '#').ljust(w, '.'); return ([a, a[1:] + '.', '.' * w] if big else [a, '.' * w]) + [r.ljust(w, '.') for r in g], 3 if big else 2


def bust(p, cx, cy, s=1., skin='#c98f66', hair='#241a16', coat='#2c2a30', hair_shape='short', beard=None, stache=None, turn=.0, eyes='#2a1a12', female=False, old=0., collar=None, sh=11, lips=None):
    """Painted head and shoulders. (cx, cy) = middle of the face, s = scale (1: face 12 wide, 16 high); turn > 0 looks to the right."""
    S = lambda *q: [(cx + x * s, cy + y * s) for x, y in q]; e = lambda x, y, rx, ry=None, rot=0: p.ell(cx + x * s, cy + y * s, rx * s, (ry or rx) * s, rot)
    if hair_shape == 'long': p.solid(p.shape(*S((-7.5, -4), (-6, -9.5), (0, -11), (6, -9.5), (7.5, -4), (8.4, 6), (7.4, 13), (-7.4, 13), (-8.4, 6))), hair, 3 * s, grain=.1)
    p.solid(p.shape(*S((-sh, 24), (-sh + .6, 15), (-5.4, 11.4), (0, 11), (5.4, 11.4), (sh - .6, 15), (sh, 24), (0, 27))), coat, 4.2 * s, grain=.05)
    p.solid(p.shape(*S((-3, 5), (3, 5), (3.4, 12), (0, 14.4), (-3.4, 12))), skin, 2.4 * s, amb=.44)
    p.soft(e(turn, 7.4, 3.4, 3), _rgb8(skin) * .5, .7 * s, .75)
    if collar == 'shirt': p.solid(p.poly(*S((-4.4, 10), (0, 15.4), (-2.8, 17), (-5.6, 12))), '#e8dfca', 1.2 * s); p.solid(p.poly(*S((4.4, 10), (0, 15.4), (2.8, 17), (5.6, 12))), '#e8dfca', 1.2 * s, amb=.52)
    if collar == 'stand': p.solid(p.shape(*S((-5, 9.6), (0, 11.4), (5, 9.6), (5.6, 13), (0, 14.6), (-5.6, 13))), coat, 1.4 * s, amb=.72)
    if collar == 'lace': p.solid(p.shape(*S((-6, 10.4), (0, 12.6), (6, 10.4), (7.4, 14), (3, 16.6), (0, 17.4), (-3, 16.6), (-7.4, 14))), '#efe8d8', 1.2 * s, grain=.16)
    if not female and hair_shape != 'bald': p.solid(e(-6.3 + turn, .4, 1.3, 2.2), skin, 1 * s, amb=.5); p.solid(e(6.3 + turn, .4, 1.3, 2.2), skin, 1 * s, amb=.42)
    jaw = 4.4 if female else 5.2
    p.solid(p.shape(*S((-6, -5), (0, -8.6), (6, -5), (6.2, 1), (jaw, 5.4), (1.8 + turn, 8.6 - .7 * female), (-1.8 + turn, 8.6 - .7 * female), (-jaw, 5.4), (-6.2, 1))), skin, 4.6 * s, amb=.6)
    dk = _rgb8(skin) * .42 + np.array([30, 6, 0]) * .3
    for sx in (-1, 1): p.soft(e(sx * 2.7 + turn, -.6, 1.9, 1.2), dk, .5 * s, .62); p.soft(e(sx * 3.7 + turn, 3.2, 1.6, 1.7), '#c8604a', .8 * s, .32 if female or old < .3 else .12)
    p.soft(p.curve(S((.5 + turn, -.6), (1 + turn * 1.4, 1.8), (.4 + turn, 2.9)), .8 * s), dk, .28 * s, .6); p.soft(p.curve(S((-.3 + turn, -1.4), (-.1 + turn * 1.3, 1.8)), .8 * s), '#fff0d8', .3 * s, .42)
    for sx in (-1, 1):
        x = sx * 2.7 + turn; p.paint(e(x, -.6, 1.3, .72), '#f1e9dc', .85); p.paint(e(x + turn * .3, -.55, .72, .78), eyes); p.paint(p.curve(S((x - 1.6, -.7), (x, -1.55), (x + 1.6, -.8)), .42 * s), '#1c100c', .85)
        p.paint(e(x - .25 + turn * .3, -.85, .22), '#fffaf0'); by = -2.5 if not female else -2.7
        p.paint(p.curve(S((x - 1.9 * (1 if sx < 0 else .9), by + (.4 if sx < 0 else -.1)), (x, by - .55), (x + 1.9 * (.9 if sx < 0 else 1), by + (-.1 if sx < 0 else .4))), (.62 if female else 1.) * s, .4 * s), hair, .9)
    lc = lips or ('#a8433c' if female else '#96503f'); up = .45 * female; p.paint(p.curve(S((-1.9 - up + turn, 5.0 - up), (turn, 5.2), (1.9 + up + turn, 4.9 - up)), .42 * s), '#4a1a16'); p.paint(p.shape(*S((-1.8 + turn, 4.9), (-.6 + turn, 4.3), (turn, 4.5), (.6 + turn, 4.3), (1.8 + turn, 4.9), (turn, 6.1))), lc, .72); p.paint(p.curve(S((-1.8 + turn, 5.), (turn, 5.15), (1.8 + turn, 4.95)), .3 * s), '#3a1210', .8)
    if old:
        for sx in (-1, 1):
            p.soft(p.curve(S((sx * 1.8 + turn, 2.6), (sx * 3 + turn, 5.4)), .5 * s), dk, .18 * s, old); p.soft(p.curve(S((sx * 1.6 + turn, .7), (sx * 3.8 + turn, .9)), .4 * s), dk, .15 * s, old)
        for k in (-4.3, -5.6): p.soft(p.curve(S((-3.4, k + .3), (0, k), (3.4, k + .3)), .4 * s), dk, .15 * s, old * .8)
    if stache:
        g = {'wax': [(-5.6, 2.4), (-4.4, 4), (-2.2, 4.3), (0, 3.4)], 'droop': [(-4, 7.6), (-3.8, 5), (-2, 3.8), (0, 3.4)], 'neat': [(-2.6, 4.4), (-1.4, 3.8), (0, 3.4)]}[stache]
        for sx in (1, -1): p.solid(p.curve(S(*[(sx * x + turn, y) for x, y in g]), .5 * s, 1.9 * s), hair if beard is None else beard, .9 * s, amb=.66)
    if beard: p.solid(p.shape(*S((-6.4, 1), (-5, 4.4), (-2.4, 5.8), (0, 5.9), (2.4, 5.8), (5, 4.4), (6.4, 1), (6.8, 8), (4.6, 15), (0, 19), (-4.6, 15), (-6.8, 8))), beard, 3 * s, grain=.16); p.solid(p.shape(*S((-3.6, 5.6), (-1.6, 3.6), (0, 3.4), (1.6, 3.6), (3.6, 5.6), (0, 4.6))), beard, 1.2 * s, amb=.72)
    if hair_shape == 'short': p.solid(p.shape(*S((-6.9, .6), (-7.2, -5), (-4, -9.8), (1, -10.6), (6, -8.4), (7.2, -4), (6.9, .6), (5.6, -3.6), (3.4, -5.6), (-1.6, -5.2), (-4.4, -6), (-5.6, -3))), hair, 2.4 * s, grain=.09)
    if hair_shape in ('bun', 'long', 'braid'):
        if hair_shape == 'bun': p.solid(e(0, -10.4, 3.6, 2.8), hair, 2.4 * s, grain=.08)
        p.solid(p.shape(*S((-7, 2.4 if hair_shape != 'long' else 5), (-7.4, -4), (-4.6, -9), (0, -10.2), (4.6, -9), (7.4, -4), (7, 2.4 if hair_shape != 'long' else 5), (6, -2), (3.6, -5.4), (0, -7.2), (-3.6, -5.4), (-6, -2))), hair, 2.2 * s, grain=.09); p.paint(p.curve(S((0, -7.2), (0, -10)), .35 * s), '#1a1210', .5)
    if hair_shape == 'wild': p.solid(p.shape(*S((-7.4, 7), (-9.4, 1), (-8.6, -6), (-4, -11), (2, -11.6), (7.6, -8), (9.4, -1), (7.6, 7), (6.2, -1), (4, -5.4), (-1, -5.6), (-4.6, -4.6), (-6.2, -1))), hair, 2.6 * s, grain=.16)


def _oilground(p, a, b):
    """Dark painted background, lighter behind the head."""
    d = np.hypot(p.x - p.W * .42, p.y - p.H * .4) / max(p.W, p.H); t = np.clip(1.15 - d * 1.7, 0, 1)[..., None]; p.a = _rgb8(a) * t + _rgb8(b) * (1 - t); p.noise(7, 2.5).weave(5); return p


def _parchment(w, h, seed, K=10, base='#d8c08c', edge='#7a5228'):
    from scipy.ndimage import gaussian_filter
    p = Pic(w, h, base, K, seed); p.noise(9, 5).noise(6, 1.2).noise(3, .2); q = np.minimum.reduce([p.x, p.y, w - p.x, h - p.y]); n = gaussian_filter(p.rng.normal(0, 1, q.shape), 1.6 * K); n = n / n.std() * .9
    m = np.clip(1.35 - (q + n) / 3.2, 0, 1); p.paint(m, edge, .75); p.paint((q + n * .8 < .7).astype(np.float32), '#3a2412', .8)
    for _ in range(int(w * h / 900) + 2):
        cx, cy, r = p.rng.uniform(3, w - 3), p.rng.uniform(3, h - 3), p.rng.uniform(2, 6); p.soft(p.ell(cx, cy, r, r * p.rng.uniform(.5, 1)), '#a87f48', .8, .3); ring = np.clip(p.ell(cx, cy, r) - p.ell(cx, cy, r - .5), 0, 1); p.soft(ring, '#8a5f30', .2, .35)
    return p


def _script(p, x, y, w, col, rng, kind=0):
    """One line of an invented script on finished pixels: letters hang from a head stroke (kind 0) or stand like cipher marks (1)."""
    c = tuple(int(v) for v in _rgb8(col)); put = lambda a, b: p.px.__setitem__((a, b), c) if x <= a < x + w and 0 <= b < p.H else None; i = x
    GL = [["#.#", "###", "..#"], [".#", "##", ".#"], ["##.", "#.#", "#.."], ["#..", "###", ".#."], ["#.#", ".##", "..#"], [".#.", "#.#", ".#."], ["#", "#", "#"], ["##", ".#", "#."], ["###", "#.#", "..#"], ["#.", "##", "#."], ["..#", "###", "#.#"], [".##", "#..", ".##"]]
    CI = [["#.#", ".#.", "#.#"], [".#.", "###", ".#."], ["#", ".", "#"], ["##", "#.", "##"], ["#.#", "###"], [".#", "#.", ".#"], ["###", "..#", ".#."], ["#", "#", "#"]]
    while i < x + w - 2:
        n = int(rng.integers(2, 5)); s = i
        for _ in range(n):
            g = (GL if kind == 0 else CI)[int(rng.integers(0, 12 if kind == 0 else 8))]
            if i + len(g[0]) > x + w: break
            for b, r in enumerate(g):
                for a, ch in enumerate(r):
                    if ch == '#': put(i + a, y + 1 + b)
            if kind == 0 and rng.random() < .3: put(i + 1, y - 1)
            if kind == 0 and rng.random() < .25: put(i, y + 4)
            i += len(g[0]) + (0 if kind == 0 and rng.random() < .3 else 1)
        if kind == 0:
            for a in range(s, min(i - 1, x + w)): put(a, y)
        i += 2


PAINT = {}
for _k, _zh in dict(map_of_macondo='马孔多', company_poster='香蕉 香蕉公司（C.B.M.）', timetable='火车 11:00 周三', cinema_poster_a='永别', cinema_poster_b='归来', wanted_liberals='悬赏 5000 比索', cotes_raffle='抽奖', ice_factory_poster='冰 马孔多').items(): es.picture('p/' + _k, _zh)          # those with letters in them


def painting(id, w, h):
    def deco(f): PAINT[id] = (f, w, h); return f
    return deco


def _photo(p, k=.55):
    """Silvered brown photograph: tones, scratches, spots, darkening rim."""
    p.vignette(k); p.grade('#1c120c', '#8a6a48', '#eadbb8', 1.05); r = p.rng
    for _ in range(int(p.W * p.H / 160)):
        x, y = r.uniform(0, p.W), r.uniform(0, p.H); p.paint(p.curve([(x, y), (x + r.uniform(-.6, .6), y + r.uniform(2, 14))], .22), '#f4e8c8', r.uniform(.15, .45))
    for _ in range(int(p.W * p.H / 90)): p.paint(p.ell(r.uniform(0, p.W), r.uniform(0, p.H), r.uniform(.15, .5)), '#2a1a10' if r.random() < .6 else '#f4e8c8', .5)
    return p


@painting('remedios_daguerreotype', 1, 2)
def _():
    p = Pic(32, 64, '#8f8a84', 12, 3); d = np.hypot(p.x - 16, (p.y - 25) * .8) / 24; p.a = _rgb8('#a8a298') * (1 - np.clip(d, 0, 1))[..., None] + _rgb8('#3c3834') * np.clip(d, 0, 1)[..., None]
    p.solid(p.shape((7.6, 22), (9, 14.6), (16, 12.6), (23, 14.6), (24.4, 22), (25.4, 34), (22, 40), (10, 40), (6.6, 34)), '#2c2724', 3, grain=.06)
    bust(p, 16, 26.4, .9, '#e2d6c8', '#2c2724', '#ece8e0', 'none', female=True, collar='lace', eyes='#1c2420', sh=11.4, lips='#8a5c56')
    p.solid(p.shape((9, 34), (8.2, 25), (9.8, 18.6), (16, 15.6), (22.2, 18.6), (23.8, 25), (23, 34), (21.4, 28), (20.2, 23.6), (16.2, 21), (11.8, 23.6), (10.6, 28)), '#2a2420', 2, grain=.05); p.paint(p.curve([(16.2, 21), (16, 15.8)], .35), '#6a5c50', .7)
    for x in (9, 23): p.solid(p.shape((x - 2.4, 16.4), (x, 18), (x + 2.4, 16.4), (x + 2, 20.4), (x, 18.8), (x - 2, 20.4)), '#dcd4ca', .9)
    p.solid(p.shape((8, 49), (16, 45), (24, 49), (27, 64), (5, 64)), '#e6e1d8', 5, amb=.66)
    for k in range(4): p.soft(p.curve([(10 + k * 4, 52), (9.2 + k * 4.5, 58), (8 + k * 5.2, 64)], .6), '#9a948c', .2, .7)
    p.solid(p.shape((11, 52), (13.6, 50), (18.4, 50), (21, 52), (18.6, 55), (13.4, 55)), '#d8cabc', 1.6); p.paint(p.curve([(16, 50.6), (16, 54.4)], .35), '#6a5c50', .8); p.solid(p.ell(16, 40.6, 1), '#c8c0b4', .8, spec=.3)
    p.vignette(.3); p.grade('#1a110b', '#8c6a46', '#f3e6c6', .95)
    for x, y0, y1 in ((8.6, 6, 22), (23.4, 34, 52), (19.4, 3, 9)): p.paint(p.curve([(x, y0), (x + .4, (y0 + y1) / 2), (x - .2, y1)], .22), '#f6ecd0', .4)
    ov = 1 - p.ell(16, 32, 12.6, 27.4); q = Pic(32, 64, '#4a2e1c', 12, 4); q.noise(5, 1.4).weave(5); rim = p.ell(16, 32, 14, 28.8) - p.ell(16, 32, 12.6, 27.4)
    p.a = p.a * (1 - ov[..., None]) + q.a * ov[..., None]; L = np.clip(.5 - ((p.x - 16) / 14 + (p.y - 32) / 28) * .5, 0, 1)[..., None]; p.a = p.a * (1 - rim[..., None]) + (_rgb8('#8a6230') * (1 - L) + _rgb8('#f2d284') * L) * rim[..., None]
    rb = p.poly((19, 0), (32, 13), (32, 7), (25, 0)); p.solid(rb, '#17141a', 1.6); p.done(40, 1.).frame('#6a452a', 1, '#1a100a')
    return p.im


@painting('colonel_portrait', 1, 2)
def _():
    p = Pic(32, 64, '#000000', 12, 5); _oilground(p, '#6a5a3a', '#1e1812')
    p.solid(p.shape((5, 38), (9, 32), (16, 30.5), (23, 32), (27, 38), (28.6, 52), (27, 64), (5, 64), (3.4, 52)), '#77734f', 5, grain=.04)
    bust(p, 16, 19.5, .86, '#c0875c', '#1c1512', '#77734f', 'short', stache='wax', turn=-.5, collar='stand', sh=11.4)
    p.solid(p.shape((2, 36), (7, 32), (11, 33), (9, 44), (10, 64), (0, 64)), '#6b2f2a', 3, grain=.08); p.solid(p.shape((30, 36), (25, 32), (21.6, 33), (24, 44), (23, 64), (32, 64)), '#6b2f2a', 3, amb=.5, grain=.08)
    for y in (42, 47, 58): p.paint(p.curve([(1, y), (6, y + .8), (9.6, y)], .8), '#c9a868', .8); p.paint(p.curve([(23, y), (27, y + .8), (32, y)], .8), '#a88a50', .8)
    for y in (36, 40, 44, 48): p.solid(p.ell(16, y, .7), '#c0a050', .6)
    p.solid(p.box(10, 51, 23, 53.4), '#3a2416', 1.2); p.solid(p.box(15, 50.6, 18, 53.8), '#d0a648', .8)
    p.vignette(.35).done(44, 1.2).dots(10, 50, ["....yYYy....", ".....yY.....", "..sSs.yYsSs.", ".sSSSssSSSSs", ".sdSdSdSdSds", ".dsdsdsdsdsd", "..ddddddddd.", ".....gG.....", ".....gG.....", ".....gG.....", ".....gG....."], {'y': '#8a6224', 'Y': '#e2ba5c', 's': '#a86c44', 'S': '#c88c60', 'd': '#6e3e24', 'g': '#4a5258', 'G': '#9aa6aa'}).frame('#b8903f', 2); return p.im


@painting('ursula_portrait', 1, 1)
def _():
    p = Pic(32, 32, '#000000', 14, 6); _oilground(p, '#7a6248', '#2a1c14'); bust(p, 16, 14.8, .82, '#bd8a62', '#9a948c', '#2e3450', 'bun', female=True, old=.55, collar='lace', turn=.3, sh=12, lips='#94544a')
    p.solid(p.ell(16, 27.2, .8), '#d8b04c', .6); p.vignette(.3).done(40, 1.2).frame('#8a5a2c', 2); return p.im


@painting('founders_portrait', 2, 2)
def _():
    p = Pic(64, 64, '#000000', 10, 7); _oilground(p, '#7c6c46', '#231a12')
    p.solid(p.shape((3, 8), (0, 0), (22, 0), (18, 10), (9, 26), (5, 46), (0, 60), (0, 20)), '#5a2024', 4, grain=.06); p.paint(p.curve([(17, 8), (10, 22), (7, 40)], .7), '#c79a48', .8)
    for x, y, r in ((52, 14, 3), (57, 10, 3.2), (59, 17, 3), (54, 20, 2.6), (61, 24, 2.6)): p.soft(p.ell(x, y, r, r * .7), '#4a5a34', .6, .7)
    p.solid(p.shape((8, 64), (9, 46), (16, 38), (27, 35.4), (37, 39), (42, 48), (43, 64)), '#4a3828', 7, grain=.05); bust(p, 26, 22, 1.18, '#b87c50', '#2c1d16', '#4a3828', 'wild', beard='#30201a', turn=.7, collar='shirt', sh=13)
    p.solid(p.shape((36, 64), (37, 52), (41, 47), (48, 45), (55, 47.6), (59, 53), (60, 64)), '#343c5c', 5, grain=.05); bust(p, 47.4, 34.4, .9, '#c58e64', '#33241c', '#343c5c', 'bun', female=True, turn=-.6, collar='lace', sh=11)
    p.solid(p.shape((30, 57), (35, 54.5), (40, 55.4), (43, 58), (39, 61), (32, 61)), '#b87c50', 1.8); p.solid(p.shape((37, 57.4), (42, 55.6), (46, 57.6), (43, 60.4), (38, 60.4)), '#c58e64', 1.6)
    p.solid(p.ell(22, 57, 4), '#c98a34', 3.2, spec=.2); p.paint(p.curve([(18.4, 56), (22, 54.6), (25.8, 56)], .35), '#7a4a18', .7); p.paint(p.curve([(22, 53), (21, 57), (22, 61)], .35), '#7a4a18', .7); p.solid(p.shape((17, 60), (20, 58.6), (27, 60), (25, 64), (17, 64)), '#b87c50', 1.6)
    p.vignette(.4).done(56, 1.15).frame('#b8903f', 3); return p.im


def _ink(p, pts, w=.5, col='#3a2412', al=.9): return p.paint(p.curve(pts, w), col, al)


@painting('map_of_macondo', 3, 2)
def _():
    p = _parchment(96, 64, 11, 8, '#dcc592'); X = lambda x: 5 + (x + 470) / 840 * 86; Z = lambda z: 5.5 + (z + 330) / 620 * 54; q = lambda *a: [(X(x), Z(z)) for x, z in a]
    p.soft(p.box(4, 4, 92, 9.5), '#7d9a9a', 1, .75)                                                                 # grey sea in the north
    p.soft(p.shape(*q((-90, -140), (-60, -215), (40, -235), (180, -215), (260, -140), (200, -120), (80, -125), (-20, -118))), '#6f8a4a', .8, .62)
    p.soft(p.shape(*q((-470, -200), (-350, -200), (-345, 90), (-200, 90), (-190, 230), (-340, 235), (-470, 215))), '#94a548', .8, .6)
    p.soft(p.shape(*q((-120, 262), (60, 240), (240, 200), (370, 180), (370, 290), (-160, 290))), '#7c8e62', .9, .6)     # swamp
    p.soft(p.shape(*q((300, -260), (370, -300), (370, 120), (330, 60), (300, -60))), '#b08a5c', 1, .6)
    riv = q((345, -195), (280, -140), (235, -80), (206, -10), (200, 60), (188, 125), (140, 180), (60, 205), (-20, 215), (-95, 238), (-150, 275), (-185, 300)); p.paint(p.curve(riv, 3.4), '#4f7a86', .85); p.paint(p.curve(riv, 2), '#8fb6b8', .9)
    p.paint(p.curve(q((-150, -23), (190, -23)), 1.3), '#b98a54', .8); p.paint(p.curve(q((-150, -46), (-62, -46)), 1), '#b98a54', .8); p.paint(p.curve(q((190, -23), (260, -40), (330, -90)), .8), '#b98a54', .7); p.paint(p.curve(q((-139, -46), (-138, -126)), .7), '#b98a54', .7)
    p.done(34, .5); K = {'k': '#2e1c10', 'r': '#a83a2a', 'R': '#c8583a', 'w': '#efe2bc', 'g': '#4a6a34', 'G': '#6d8c44', 'y': '#d9a83a', 'b': '#3f6470', 'o': '#8a5a34', 'n': '#6a4a2c', 's': '#a89878', 'S': '#cfc2a0', 'p': '#8c4a6a'}
    P = lambda x, z, rows, dx=0, dy=0: p.dots(int(round(X(x))) + dx, int(round(Z(z))) + dy, rows, K)
    house, tree, palm, tent, ban, mt = [".r.", "rRr", "wkw"], [".G.", "GgG", ".n."], ["g.g", ".g.", ".n."], ["..k..", ".RyR.", "RyRyR"], ["GG", "g."], ["....k....", "...kSk...", "..kSssk..", ".kSs.ssk."]
    for x, z in ((330, -240), (352, -165), (325, -90), (350, -20), (333, 50)): P(x, z, mt, -4, -3)
    P(-34, -104, ["..k..", "..w..", ".www.", ".wkw.", "wwwww", "wkwkw"], -2, -3); P(62, 10, [".rrrrrr.", "rRRRRRRr", "wkwwkwkw", "wwwkwwww"], -4, -1)
    for x, z in ((120, 5), (152, 0), (172, 25), (120, 38), (150, 44), (128, 74), (164, 66)): P(x, z, [".y.", "yoy", "wkw"], -1, -1)
    for x, z in ((122, -85), (150, -100), (166, -66)): P(x, z, tent, -2, -1)
    for x, z in ((-52, 6), (-20, 4), (-50, 44), (-18, 46), (8, 24)): P(x, z, house, -1, -1)
    for x, z in ((-138, -76), (-112, -74), (-88, -76), (-126, -16), (-92, -14)): P(x, z, house, -1, -1)
    P(-34, -44, ["g.g", "...", "g.g"], -1, -1)
    for z in range(-325, 290, 11): P(-170, z, ["k", "."] if z % 2 else ["n", "k"])                                      # the railway
    for i in range(int(Z(-325)), int(Z(290))): p.dots(int(round(X(-170))), i, ["k"] if i % 2 else ["n"], K); p.dots(int(round(X(-170))) + 1, i, ["o"] if i % 2 == 0 else ["."], K)
    P(-168, -34, ["yyyy", "rwkw", "wwww"], 2, -1); P(-182, -170, ["k..", "yky", "yyy", "k.k"], -1, 0); P(-182, -195, ["ss", ".s"], 0, -1)
    for x, z in ((-300, -100), (-262, -104), (-224, -100), (-300, -50), (-258, -44), (-222, -52), (-300, 10), (-256, 14), (-220, 6)): P(x, z, [".bb.", "wwww", "kwwk"], -1, -1)
    for z in range(-185, 215, 34):
        for x in range(-460, -360, 26): P(x, z, ban, 0, 0)
    for z in range(105, 225, 34):
        for x in range(-330, -200, 26): P(x, z, ban, 0, 0)
    P(-108, -152, [".k...k.", "kkk.kkk", ".k...k.", "...k...", "..kkk..", "...k..."], -3, -3)
    for x, z in ((-60, -170), (-30, -190), (0, -165), (30, -200), (60, -175), (90, -160), (190, -200), (220, -170), (170, -160), (240, -150), (-50, -210), (10, -222), (200, -225), (70, -222)): P(x, z, tree if (x + z) % 4 else palm, -1, -1)
    P(120, -215, ["...k...", "..wkw..", ".wwkww.", "...k...", "noooon.", ".nooon."], -3, -4)
    for x, z in ((-40, 268), (30, 258), (110, 236), (200, 226), (290, 210), (340, 240), (250, 262), (150, 272)): P(x, z, ["g.g", ".g."], -1, 0)
    for x, z in ((-60, 90), (0, 110), (60, 100), (110, 130), (150, 116)): P(x, z, house if x != 60 else [".bb.", "wwww", "wkww"], -1, 0)
    for i, x in enumerate(range(9, 88, 9)): p.dots(x, 5 + i % 2, ["b.b", ".b."], K)
    p.dots(77, 47, ["..k..", ".....", "k.w.k", ".....", "..k.."], K); p.dots(75, 45, ["....r....", "....r....", "...rwr...", "..rwkwr..", "kkwk.kwkk", "..kwkwk..", "...kwk...", "....k....", "....k...."], K); p.say('N', 78, 39, '#2e1c10')
    w = 42
    for y in range(52, 62):
        for x in range(8, 8 + w): p.px[x, y] = tuple(int(v) for v in _rgb8('#efdcae' if 52 < y < 61 and 8 < x < 7 + w else '#5a3418'))
    for x, y in ((8, 52), (48, 52), (8, 61), (48, 61)): p.px[x, y] = tuple(int(v) for v in _rgb8('#d8c08c'))
    p.say('MACONDO', 11, 55, '#8a2a1e', gap=2); p.frame('#6a4426', 1, '#8a6034'); return p.im


@painting('parchment_sanskrit', 2, 2)
def _():
    p = _parchment(64, 64, 21).done(30, .5); r = np.random.default_rng(5); y = 6
    for k in range(9):
        if k == 4: y += 9; continue
        _script(p, 7 + (k % 3), y, 50 - (k % 2) * 4, '#4a2814' if k % 2 == 0 else '#2c4a5c', r, kind=k % 2); y += 6
    G = {'k': '#4a2814', 'g': '#b9862e', 'G': '#e2b852', 'r': '#a23a28', 'b': '#2c4a5c'}
    p.dots(13, 30, ["....ggg...g", "..gGGGgg.gg", ".gkGgGGgGGg", "..gGGGgg.gg", "....ggg...g"], G); p.dots(29, 28, ["....r....", ".r..r..r.", "..rkkkr..", "..kGgGk..", "rrkgkgkrr", "..kGgGk..", "..rkkkr..", ".r..r..r.", "....r...."], G); p.dots(43, 30, ["k...k...k", ".k.kbk.k.", "..k.b.k..", ".k.kbk.k.", "k...k...k"], G)
    p.dots(5, 5, ["rr", "r."], G); return p.im


@painting('parchment_genealogy', 3, 3)
def _():
    p = _parchment(96, 96, 31, 7); cx = 48
    p.solid(p.shape((40, 92), (43, 82), (43.6, 70), (45, 50), (46.6, 30), (47.4, 16), (49, 16), (50, 30), (51.4, 50), (53, 70), (53.6, 82), (57, 92), (48, 89)), '#7a5230', 3, grain=.1, spread=1.1)
    br = [((47, 76), (36, 71), (22, 70)), ((49, 76), (60, 71), (74, 70)), ((46, 64), (32, 60), (17, 56)), ((50, 64), (62, 59), (80, 56)), ((47, 51), (38, 47), (28, 43)), ((49, 51), (60, 47), (69, 43)), ((47, 38), (39, 34), (30, 30)), ((49, 38), (58, 34), (67, 30))]
    for b in br: p.solid(p.curve(b, 2.6, .9), '#7a5230', 1, grain=.08)
    r = p.rng
    for b in br + [((48, 24), (48, 12), (48, 6))]:
        P = _spline(b)
        for k in range(16 if b[0][1] > 30 else 7):
            x, y = P[int(r.integers(8, len(P) if b[0][1] > 30 else 16))]; x += r.uniform(-7, 7); y += r.uniform(-5, 2.5); p.paint(p.ell(x, y, 1.7, .9, r.uniform(0, 180)), ['#6f8a44', '#5c7638', '#8a9a4c', '#4e6632'][k % 4], .75)
    p.done(38, .6); rr = np.random.default_rng(3)
    def med(x, y, hair, coat, skin='#c98f66'):
        L = {'o': '#6a4420', 'p': '#ead6a0', 'h': hair, 's': skin, 'c': coat, 'e': '#2a1a12', 'g': '#c79a42'}
        p.dots(x - 4, y - 4, ["..ggggg..", ".gpppppg.", "gpphhhppg", "gphhhhhpg", "gphsssh" + "pg", "gppesep" + "pg", "gpcsssc" + "pg", ".gcccccg.", "..ggggg.."], L)
    K1, K2, K3 = '#2a1c16', '#5a3420', '#8a8078'
    gen = [[(41, 84, '#d8d2c4', '#5a4a34'), (55, 84, K3, '#343c5c')], [(22, 70, K1, '#6a4a34'), (48, 71, K1, '#77734f'), (74, 70, K1, '#2a272e')], [(17, 56, K1, '#7a3a2c'), (48, 58, K1, '#4a5a6a'), (80, 56, K2, '#8a7a4a')], [(28, 43, '#c9a27c', '#b99a6a'), (48, 45, K1, '#6f8aa0'), (69, 43, K2, '#6b5a86')], [(30, 30, K2, '#6b3a6e'), (48, 32, K2, '#3f9a94'), (67, 30, '#6a3e24', '#d9694a')], [(48, 19, K1, '#5a5040')]]
    for g in gen:
        for x, y, h, c in g: med(x, y, h, c)
    for i, g in enumerate(gen):
        for x, y, h, c in g: _script(p, x - 6, y + 6, 13, '#4a2814' if i % 2 else '#2c4a5c', rr, kind=0) if (x, y) not in ((41, 84), (55, 84)) else None
    A = {'k': '#2a1410', 'r': '#8a2a1c', 's': '#d9a27c', 'w': '#efe2c0', 'g': '#c79a42', 'p': '#c98a70'}
    p.dots(42, 4, ["...ggggggg...", "..gpppppppg..", ".gppphhhpppg.", ".gppsssssppg.", ".gppsksksppg.", ".gppsssssppg.", ".gwwwwwwwwwg.", "..gwwwwwwwg.q", "...ggggggg.q.", "..........qq."], {'g': '#c79a42', 'p': '#ead6a0', 'h': '#7a5434', 's': '#e2ad88', 'k': '#2a1410', 'w': '#f4ecd6', 'q': '#d8806a'})              # the last one, with his tail
    for x in list(range(12, 40, 4)) + list(range(58, 86, 4)): p.dots(x, 8 + (x // 4) % 2 * 1 + abs(x - 48) // 9, ["kr"], A)
    for k in range(9): p.dots(56 + (k % 2), 14 + k * 9 - (k % 3), ["r", "k"], A)
    p.dots(43, 88, ["kwkwkwkwkwk"], {'k': '#a07a44', 'w': '#d8b878'})                                          # the rope on the first one's chestnut
    for k, y in enumerate((12, 17, 22, 78, 83, 88)): _script(p, 7, y, 15 if k < 3 else 22, '#4a2814', rr, kind=k % 2); _script(p, 74 if k < 3 else 68, y, 15 if k < 3 else 21, '#2c4a5c', rr, kind=1 - k % 2)
    return p.im


@painting('company_poster', 1, 2)
def _():
    p = Pic(32, 64, '#e8d4a0', 12, 41); t = np.clip((p.y - 12) / 34, 0, 1)[..., None]; p.a = _rgb8('#1f6a6e') * (1 - t) + _rgb8('#f0b850') * t
    for k in range(16): a = k * math.pi / 8 + .1; p.paint(p.poly((16, 36), (16 + 60 * math.cos(a), 36 + 60 * math.sin(a)), (16 + 60 * math.cos(a + .2), 36 + 60 * math.sin(a + .2))), '#f8dc8c', .35)
    p.paint(p.ell(16, 40, 9.4), '#e8622c'); p.paint(p.poly((0, 46), (8, 43.4), (16, 45), (24, 43), (32, 45.6), (32, 56), (0, 56)), '#2a5a3c'); p.paint(p.poly((0, 50), (32, 48.6), (32, 56), (0, 56)), '#1d4030')
    for x0, L in ((4, 9), (28, 10)):                                                                            # palms at the sides
        p.paint(p.curve([(x0, 56), (x0 + (.6 if x0 < 16 else -.6), 46), (x0, 40)], .9, .6), '#3a2418')
        for a in range(-160, 10, 24): p.paint(p.curve([(x0, 40), (x0 + 3.4 * math.cos(math.radians(a)), 40 + 3 * math.sin(math.radians(a))), (x0 + 6 * math.cos(math.radians(a)), 41.6 + 3 * math.sin(math.radians(a)))], 1, .3), '#17382a')
    p.solid(p.curve([(16.2, 13), (16.6, 24), (15.8, 45)], 2), '#7a8a34', 1)
    for row, (y, n, w) in enumerate(((18, 5, 8.6), (24, 6, 10), (30, 6, 10), (36, 5, 8.4), (41, 4, 6))):             # the stem of bananas
        for k in range(n):
            x = 16 + (k - (n - 1) / 2) * w * 2 / n; d = (x - 16) / w; p.solid(p.shape((x - 1.2, y + 2.4), (x - 1.3 + d * 1.2, y - 2), (x + d * 2.8, y - 4.6), (x + 1.3 + d * 1.6, y - 2), (x + 1.3, y + 2.4)), '#f2c230' if (k + row) % 3 else '#dca21e', 1.4, amb=.6, spread=1.4); p.paint(p.ell(x + d * 2.8, y - 4.4, .5), '#4a3414')
    p.solid(p.shape((12.6, 45), (16, 43.6), (19.4, 45), (18.4, 49), (16, 52), (13.6, 49)), '#7a2a4a', 1.8)
    p.paint(p.box(0, 0, 32, 12), '#8a1f24'); p.paint(p.box(0, 11.2, 32, 12), '#f2d27a'); p.paint(p.box(0, 53, 32, 64), '#f0dfb0'); p.paint(p.box(0, 53, 32, 53.8), '#8a1f24'); p.done(30, 1.)
    p.mid('BANANO', 4, '#f8e2a0'); W = {'k': '#241a18', 'w': '#f4e6c0', 'r': '#8a1f24', 's': '#cfc6b0'}
    p.mid('C.B.M', 56, '#8a1f24', gap=1); p.dots(6, 47, ["s...................", ".s..................", "k.kk.rrrr.wwww.wwww.", "kkkk.rkrk.wkwk.wkwk.", "k.k..k..k.k..k.k..k."], W)
    p.frame('#c8a050', 1, '#5a1418'); return p.im


@painting('lottery_divine_providence', 1, 1)
def _():
    p = Pic(32, 32, '#efe0b4', 12, 51); p.noise(5, 1.2)
    for k in range(24): a = k * math.pi / 12; p.paint(p.poly((16, 12.5), (16 + 22 * math.cos(a), 12.5 + 22 * math.sin(a)), (16 + 22 * math.cos(a + .13), 12.5 + 22 * math.sin(a + .13))), '#d98a3a', .6)
    p.paint(p.poly((16, 4.4), (24.4, 18), (7.6, 18)), '#9a2a2a'); p.paint(p.poly((16, 6.6), (22.4, 17), (9.6, 17)), '#f4e2a4'); p.paint(p.shape((11.8, 13.4), (16, 10.8), (20.2, 13.4), (16, 15.8)), '#fffaf0'); p.paint(p.ell(16, 13.3, 1.9), '#2f6a7a'); p.paint(p.ell(16, 13.3, .9), '#10181c'); p.paint(p.curve([(11.6, 13.4), (16, 10.6), (20.4, 13.4)], .5), '#5a1a18')
    p.done(24, 1.); G = '#2f6a4a'
    for x in range(1, 31):
        for y in (1, 30): p.px[x, y] = tuple(int(v) for v in _rgb8(G if x % 3 else '#e2b84a'))
    for y in range(1, 31):
        for x in (1, 30): p.px[x, y] = tuple(int(v) for v in _rgb8(G if y % 3 else '#e2b84a'))
    for y in range(20, 29):
        for x in range(3, 29): p.px[x, y] = tuple(int(v) for v in _rgb8('#f8eecb'))
    p.mid('4175', 21, '#8a1f24', big=True); return p.im


@painting('timetable', 1, 1)
def _():
    p = Pic(32, 32, '#efe8d2', 8, 61); p.noise(3, 1); p.paint(p.box(0, 0, 32, 9), '#1f3f5a'); p.done(12, 0); C = '#22282c'
    p.mid('TRENES', 2, '#f4ecd0', gap=1); K = {'r': '#a83228', 'k': C, 'y': '#e2b23a', 'g': '#9a9484'}
    p.say('11:00', 13, 10, K['r']); p.dots(3, 10, ["yy..k..", "yyyykk.", "yyyyyyk", "k.kk.k."], K); p.mid('CADA', 17, C).mid('MIÉRC.', 25, C)
    for x in range(2, 30): p.px[x, 15] = p.px[x, 30] = (190, 182, 160)
    for x, y in ((29, 12), (2, 26), (28, 28), (6, 29)): p.dots(x, y, ["g"], {'g': '#8a5a38'})
    p.frame('#6a4a2c', 1, '#3a2614'); return p.im


def _star_man(p, cx, cy, s, turban=False):
    """The film star both posters share: the hero buried in one picture is an Arab in the next."""
    bust(p, cx, cy, s, '#d8a882', '#1a1518', '#e8dcc4' if turban else '#1c1c26', 'short', stache='neat', turn=.8, collar=None if turban else 'shirt', sh=11)
    if turban:
        S = lambda *q: [(cx + x * s, cy + y * s) for x, y in q]
        p.solid(p.shape(*S((-8, -1), (-9, -6), (-5, -11.5), (2, -12.6), (8, -9), (8.6, -3), (6.4, -4.4), (0, -5.6), (-6, -3.6))), '#f0e6d0', 3 * s, grain=.05)
        for a, b in (((-8, -5), (7, -10)), ((-7, -8.4), (4, -12)), ((-7.6, -3), (8, -6.6))): p.paint(p.curve(S(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .9), b), .45 * s), '#a08a68', .8)
        p.solid(p.shape(*S((-8, -3), (-6.4, 2), (-7.4, 12), (-11, 20), (-12, 6))), '#f0e6d0', 2 * s); p.solid(p.ell(*S((1, -8))[0], 1.4 * s), '#c23a3a', 1.2 * s, spec=.5)


@painting('cinema_poster_a', 1, 2)
def _():
    p = Pic(32, 64, '#1a2440', 12, 71); g = np.clip(p.y / 44, 0, 1)[..., None]; p.a = _rgb8('#141a34') * (1 - g) + _rgb8('#7a2a3c') * g; p.paint(p.ell(23, 15, 7.4), '#f0dca0'); p.soft(p.ell(23, 15, 7.4), '#f0dca0', 2.4, .4); p.paint(p.ell(21, 13.6, 1.4), '#d8c080', .6)
    _star_man(p, 12.4, 23, .92)
    p.solid(p.shape((19, 50), (19.6, 40), (23, 35), (27, 36), (30, 41), (32, 52)), '#b03048', 3); bust(p, 24.6, 31, .62, '#ecc8a8', '#5a2a1c', '#b03048', 'long', female=True, turn=-1, sh=10, lips='#c01c2c')
    for x, y in ((27, 33.6), (27.2, 35.4)): p.paint(p.ell(x, y, .5), '#e8f4ff')
    p.paint(p.poly((0, 44), (32, 40), (32, 64), (0, 64)), '#c8a03c'); p.paint(p.poly((0, 45.2), (32, 41.2), (32, 64), (0, 64)), '#161222'); p.done(34, 1.1)
    p.mid('ADIÓS', 47, '#e8503c', big=True).mid('ETERNO', 57, '#f2d068'); p.frame('#c8a03c', 1, '#0e0c18'); return p.im


@painting('cinema_poster_b', 1, 2)
def _():
    p = Pic(32, 64, '#e8a83c', 12, 72); g = np.clip(p.y / 40, 0, 1)[..., None]; p.a = _rgb8('#2a7a86') * (1 - g) + _rgb8('#f2c05a') * g
    p.paint(p.shape((-4, 44), (6, 34), (16, 37), (26, 32), (38, 40), (38, 64), (-4, 64)), '#d8843a'); p.paint(p.shape((-4, 48), (8, 41), (20, 44), (36, 38), (38, 64), (-4, 64)), '#a8522c')
    for x, y, r in ((26, 34, 1), (29, 35, .8)): p.paint(p.poly((x - 2.4 * r, y + 1), (x, y - 3 * r), (x + 2.4 * r, y + 1)), '#7a3a24')
    _star_man(p, 14.6, 23.6, 1.06, turban=True); p.solid(p.curve([(25, 44), (28.6, 34), (26, 25)], 1.6, .4), '#dfe6e8', .8); p.solid(p.curve([(23.4, 43), (27, 45)], 1.2), '#c89a34', .6)
    p.paint(p.box(0, 45, 32, 64), '#7a1f2c'); p.paint(p.box(0, 45, 32, 45.9), '#f2c05a'); p.done(34, 1.1)
    p.mid('VUELVE', 48, '#f2a05a').mid('VIVO', 55, '#f8e0a0', big=True); p.frame('#f2c05a', 1, '#3a1218'); return p.im


@painting('cinema_screen', 4, 3)
def _():
    p = Pic(128, 96, '#8a8a88', 6, 73); g = np.clip(p.y / 62, 0, 1)[..., None]; p.a = _rgb8('#3a3a3c') * (1 - g) + _rgb8('#b8b6b0') * g; p.noise(6, 4)
    p.soft(p.ell(107, 25, 16), '#ffffff', 5, .5); p.paint(p.ell(107, 25, 11.5), '#f4f2ea')
    for x, y, r in ((103, 21, 2.4), (111, 28, 3), (109, 19, 1.4), (102, 30, 1.6)): p.soft(p.ell(x, y, r), '#c8c6c0', .5, .7)
    for x, y, w in ((30, 16, 16), (52, 22, 10), (112, 40, 14)): p.soft(p.shape((x - w, y + 1), (x - w * .4, y - 2), (x + w * .3, y - 1.2), (x + w, y + 1), (x, y + 2.6)), '#d8d6d0', 1, .5)
    dune = lambda pts, c, r=9: p.solid(p.shape(*pts), c, r, amb=.58, lit=.7, light=(.6, -.6, .5), spread=1.2)
    dune(((-10, 70), (14, 54), (40, 60), (66, 52), (100, 60), (138, 50), (138, 110), (-10, 110)), '#8c8a86'); dune(((-10, 84), (24, 66), (60, 74), (96, 62), (138, 74), (138, 110), (-10, 110)), '#a4a29c'); dune(((-14, 96), (30, 82), (74, 88), (138, 80), (138, 112), (-14, 112)), '#6e6c6a')
    for x0, y0, h in ((17, 66, 24), (23, 67, 18)):
        p.paint(p.curve([(x0, y0), (x0 + 2, y0 - h * .5), (x0 + 1, y0 - h)], 1.5, 1), '#1e1e1e')
        for a in range(-170, 20, 27): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p.paint(p.curve([(x0 + 1, y0 - h), (x0 + 1 + 5 * c, y0 - h + 4.6 * s), (x0 + 1 + 9.6 * c, y0 - h + 5 * s + 4)], 1.7, .5), '#1a1a1a')
    p.solid(p.poly((30, 68), (38, 57), (47, 68)), '#54524f', 2); p.paint(p.poly((36.6, 68), (38, 60), (40, 68)), '#161616')
    # the horse at a gallop and its rider, dark against the moon
    D = '#1c1b1b'; p.solid(p.shape((58, 60), (62, 53), (72, 51.6), (82, 52.4), (88, 49), (91, 44), (92.6, 40.6), (95.4, 39.8), (99.4, 43.6), (102, 47.4), (100, 49), (96.6, 48), (94.6, 51), (91, 57), (85, 60.6), (74, 60), (64, 62.6)), '#4c4946', 3.4, amb=.6, lit=.75, light=(.7, -.6, .4), spread=1.3)
    for L in (((87, 57), (96, 59.4), (104, 64), (106, 65)), ((84, 59), (92, 62), (90, 68.6), (86, 69.6)), ((63, 59), (57, 64), (50, 66.4), (45, 71)), ((67, 60), (63, 67), (55, 70), (52, 75))): p.solid(p.curve(L, 3.2, 1.5), '#45423f', 1.4, light=(.7, -.6, .4))
    p.paint(p.shape((59, 56), (52, 52), (45, 53.6), (40, 58), (47, 57.6), (54, 60), (59, 60)), D); p.paint(p.shape((93, 41), (89, 43), (84, 50), (80, 52), (86, 53), (91, 47), (95, 42)), D); p.paint(p.ell(98, 44.6, .5), '#e8e6e0')
    p.solid(p.shape((74, 54), (72, 44), (74.6, 35.4), (79, 33.4), (83, 36.6), (83.6, 45), (81.6, 54)), '#c8c4ba', 3, light=(.7, -.6, .4), spread=1.4); p.solid(p.shape((74, 37), (66, 38), (56, 43.6), (46, 45), (54, 48.6), (64, 48), (73, 50)), '#d8d4ca', 2.6, grain=.05, light=(.3, -.8, .4), spread=1.4)
    p.solid(p.shape((76, 53), (82, 53), (86.4, 58), (87.6, 63), (84, 63), (81, 59.6), (76, 57)), '#b0aca4', 1.6); p.solid(p.ell(79.4, 29.6, 3, 3.6), '#a49a90', 2.6, light=(.7, -.6, .4)); p.solid(p.shape((75.4, 31), (74.6, 26), (79, 23.8), (83.4, 26), (83, 28.4), (78.6, 27.4), (77.4, 34), (74, 37)), '#e2ded4', 1.8, light=(.7, -.6, .4)); p.paint(p.ell(81.2, 29.4, .5), '#161616'); p.paint(p.curve([(80.4, 32), (82.2, 31.8)], .7), '#161616')
    p.solid(p.curve([(82, 38), (87, 34), (88.4, 27)], 2.6, 1.9), '#d8d4ca', 1.2); p.paint(p.curve([(88.4, 27), (89.6, 18), (95, 10)], 1.9, 1.), '#1a1a1a'); p.solid(p.curve([(88.4, 27), (89.4, 18), (94.6, 10.4)], 1.3, .6), '#fbfaf4', .6)
    for x, y, r in ((46, 74, 6), (53, 78, 7), (38, 72, 5), (60, 78, 5)): p.soft(p.ell(x, y, r, r * .6), '#d8d6d0', 1.6, .55)
    d = np.hypot((p.x - 64) / 64, (p.y - 48) / 48); p.a *= np.clip(1.16 - .5 * d ** 2.6, 0, 1.1)[..., None]; rr = np.maximum(abs(p.x - 64) - 56, 0) ** 2 + np.maximum(abs(p.y - 48) - 40, 0) ** 2; p.paint(p.blur((rr > 25).astype(np.float32), .5), '#0c0b0b')
    p.a = p.a @ np.array([[.3, .3, .3], [.59, .59, .59], [.11, .11, .11]]) * np.array([1.03, 1., .93]); r = p.rng
    for x in (22.4, 70.6, 109.2): p.paint(p.box(x, 0, x + .35, 96), '#ffffff', .22)
    for _ in range(46): p.paint(p.ell(r.uniform(5, 123), r.uniform(5, 91), r.uniform(.25, .7)), '#0c0b0b' if r.random() < .5 else '#ffffff', .6)
    p.noise(5, .15).done(28, 1.); return p.im


@painting('carnival_queen', 2, 2)
def _():
    p = Pic(64, 64, '#3a1a34', 10, 81); d = np.hypot(p.x - 32, p.y - 26) / 46; g = np.clip(d, 0, 1)[..., None]; p.a = _rgb8('#c86a4a') * (1 - g) + _rgb8('#2a1634') * g; p.noise(5, 3).weave(4); r = p.rng
    for k in range(20): a = k * math.pi / 10; p.soft(p.poly((32, 24), (32 + 60 * math.cos(a), 24 + 60 * math.sin(a)), (32 + 60 * math.cos(a + .14), 24 + 60 * math.sin(a + .14))), '#f0b458', .4, .3)
    for x, c in ((6, '#e8b040'), (15, '#d8503c'), (50, '#3f9a8a'), (58, '#e8b040')): p.paint(p.curve([(x, 0), (x + .2, 6), (x, 9)], .3), '#2a1410'); p.solid(p.ell(x, 12, 3.4, 4), c, 3, amb=.8, spec=.2); p.paint(p.curve([(x - 3, 10.6), (x, 11.4), (x + 3, 10.6)], .3), '#5a1a18', .6); p.paint(p.curve([(x - 3.2, 13.4), (x, 14.2), (x + 3.2, 13.4)], .3), '#5a1a18', .6)
    p.solid(p.shape((12, 64), (13, 50), (20, 43), (32, 40.6), (44, 43), (51, 50), (52, 64)), '#3f8a5e', 6, grain=.03); bust(p, 32, 26, 1.24, '#dba882', '#1f1612', '#3f8a5e', 'long', female=True, turn=.5, eyes='#2f6a52', sh=11, lips='#b8343c')
    p.solid(p.shape((14, 50), (19, 43.6), (26, 40.6), (28.6, 44), (24, 50), (19, 58), (15, 64), (9, 64)), '#f4efe4', 3.4, grain=.06); p.solid(p.shape((50, 50), (45, 43.6), (38, 40.6), (35.4, 44), (40, 50), (45, 58), (49, 64), (55, 64)), '#f4efe4', 3.4, amb=.52, grain=.06)
    for x, y in ((18, 48), (23, 45), (15, 55), (20, 54), (13, 61), (46, 48), (41, 45), (49, 55), (44, 54), (51, 61)): p.paint(p.shape((x - .5, y - .8), (x + .5, y - .8), (x + .3, y + 1.3), (x - .3, y + 1.3)), '#1a1416')
    p.solid(p.poly((22, 17), (21, 7), (26, 11), (29, 4.4), (32, 10), (35, 4.4), (38, 11), (43, 7), (42, 17), (32, 15)), '#e8b43c', 1.6, amb=.7, spec=.3, spread=1.3)
    for x, y, c in ((26, 14.4, '#2fa06a'), (32, 12.8, '#2fa06a'), (38, 14.4, '#2fa06a'), (29, 4.8, '#d8344a'), (35, 4.8, '#d8344a'), (21, 7, '#f4f0e0'), (43, 7, '#f4f0e0')): p.solid(p.ell(x, y, 1.2), c, 1, amb=.8, spec=.6)
    for k in range(9): a = math.pi * (.12 + .095 * k); p.solid(p.ell(32 + 7.4 * math.cos(a), 40 + 6.4 * math.sin(a), 1.1), '#2fa06a' if k == 4 else '#f4eee0', .9, spec=.4)
    p.done(52, 1.1); C = ['#f0c048', '#e85a44', '#4fb09a', '#f4e8d0', '#c86aa0']
    for _ in range(70):
        x, y = int(r.integers(3, 61)), int(r.integers(3, 61))
        if not (21 < x < 43 and 16 < y < 42): p.px[x, y] = tuple(int(v) for v in _rgb8(C[int(r.integers(0, 5))]))
    p.frame('#c8963c', 2); return p.im


@painting('wanted_liberals', 1, 1)
def _():
    p = _parchment(32, 32, 91, 12, '#e2d0a0', '#8a6438'); p.a = p.a * .55 + _rgb8('#e6d6a8') * .45
    p.paint(p.box(9, 9.4, 23, 22.6), '#c9b27c'); bust(p, 16, 15.6, .62, '#cdb488', '#2a1c12', '#6a5a3c', 'short', stache='wax', collar='stand', sh=10.6)
    p.a[(p.y > 22.6) & (p.x > 8) & (p.x < 24)] = _rgb8('#e6d6a8'); m = (p.x > 9) & (p.x < 23) & (p.y > 9.4) & (p.y < 22.6); s = (p.a @ [.3, .59, .11])[..., None] / 255; p.a = np.where(m[..., None], _rgb8('#2a1a10') * (1 - s) + _rgb8('#ecdcae') * s, p.a); p.done(20, 1.3); K = '#2a1a10'
    p.mid('BUSCADO', 3, '#8a2418')
    for x in range(8, 24): p.px[x, 9] = p.px[x, 22] = (42, 26, 16)
    for y in range(9, 23): p.px[8, y] = p.px[23, y] = (42, 26, 16)
    p.mid('$5000', 24, K, gap=1); return p.im


def _pesos(n, seed):
    """Sheet of glued one-peso notes that repeats without a seam in both directions; n = blocks."""
    W = 32 * n; K = 10; p = Pic(W, W, '#6a7a5a', K, seed); r = p.rng; cols, rows = (3, 6) if n == 2 else (2, 4); bw = W / cols; f = bw / 21.33; out = np.zeros((W * K, W * K, 3)); out[:] = _rgb8('#5a5a3c')
    tint = ['#8fae7c', '#c4b478', '#9caa84', '#c8a07c', '#7fa694', '#b0a87c']; spots = [((i + (j % 2) / 2) * bw, j * W / rows) for j in range(rows) for i in range(cols)]
    r.shuffle(spots); yy, xx = np.mgrid[0:W * K, 0:W * K] / K; w2, h2 = 10.97, 5.74; D, L = _rgb8('#3f5a42'), _rgb8('#e8e2c4')
    for q, (x0, y0) in enumerate(spots):
        a = math.radians(r.uniform(-3.4, 3.4)); c, s = math.cos(a), math.sin(a); dx, dy = (xx - x0 - r.uniform(-.4, .4) + W / 2) % W - W / 2, (yy - y0 - r.uniform(-.3, .3) + W / 2) % W - W / 2; u, v = (dx * c + dy * s) / f, (-dx * s + dy * c) / f
        in_ = (abs(u) < w2) & (abs(v) < h2); sh = (abs(u - .7) < w2) & (abs(v - .8) < h2) & ~in_; out[sh] *= .72; C = _rgb8(tint[q % 6]); T = np.zeros_like(out); T[:] = L
        e = np.minimum(w2 - abs(u), h2 - abs(v)); T[e < 1.5] = C; T[(e > .5) & (e < 1.0)] = D; T[(abs(np.sin(u * 2.2) * 1.4 + np.sin(v * 2.6)) < .5) & (e > 1.5)] = C * .5 + L * .5
        o = np.hypot(u / 2.7, v / 3.4) < 1; T[o] = C * .8; T[np.hypot(u / 2.3, v / 3) < 1] = L * .92; T[np.hypot(u / 1.1, (v + .7) / 1.35) < 1] = D * 1.25; T[(np.hypot(u / 1.9, (v - 2.2) / 1.6) < 1) & o] = D
        for sx in (-1, 1): z = u - sx * (w2 - 4.1); T[(abs(z) < .5) & (abs(v) < 2.1) | (abs(z) < 1.15) & (abs(v - 1.9) < .45) | (abs(z + .6) < .5) & (abs(v + 1.5) < .5)] = D * .8
        T[(abs(v + 3.1) < .28) & (abs(u) < 5) & (np.sin(u * 5) > -.2) & ~o] = _rgb8('#8a3a2a'); T *= (1 + .05 * np.sin(u * .8 + q) - .06 * (v / h2) - (abs(u + 1.7) < .22) * .1)[..., None]; out[in_] = T[in_]
    p.a = out; p.noise(3.5, 1.2); p.done(30, .8); return p.im


@painting('peso_wall', 2, 2)
def _(): return _pesos(2, 101)


@painting('peso_wall_small', 1, 1)
def _(): return _pesos(1, 102)


def _altar(p, sky, floor):
    """Gold-stamped niche for a saint: arch, rays, checked floor."""
    p.a = _rgb8('#6a1f24') * np.ones_like(p.a); p.noise(5, 1.5)
    for x in np.arange(2.5, 32, 4.5):
        for y in np.arange(3, 64, 5): p.paint(p.shape((x, y - 1.3), (x + 1, y), (x, y + 1.3), (x - 1, y)), '#d8a83c', .55)
    ar = np.clip(p.box(5, 17, 27, 60) + p.ell(16, 17, 11, 12), 0, 1); o = np.clip(p.box(3.8, 17, 28.2, 60) + p.ell(16, 17, 12.2, 13.2), 0, 1); p.solid(o, '#d8a83c', 1.4, amb=.7, spread=1.3); g = np.clip((p.y - 4) / 50, 0, 1)[..., None]; c = _rgb8(sky[0]) * (1 - g) + _rgb8(sky[1]) * g; p.a = p.a * (1 - ar[..., None]) + c * ar[..., None]
    fl = ar * (p.y > 52); ch = ((np.floor((p.x - 16) / (1.2 + (p.y - 52) * .22)) + np.floor((p.y - 52) / 2.2)) % 2); p.a = np.where((fl > .5)[..., None], np.where(ch[..., None] > 0, _rgb8(floor[0]), _rgb8(floor[1])), p.a); return ar


def _halo(p, x, y, r, col='#f2cc5c'):
    p.soft(p.ell(x, y, r * 1.15), col, 1.2, .5); p.paint(p.ell(x, y, r), col); p.paint(p.ell(x, y, r - .8), '#f8e4a0')
    for k in range(20): a = k * math.pi / 10; p.paint(p.poly((x + r * math.cos(a - .07), y + r * math.sin(a - .07)), (x + (r + (2.4 if k % 2 else 1.5)) * math.cos(a), y + (r + (2.4 if k % 2 else 1.5)) * math.sin(a)), (x + r * math.cos(a + .07), y + r * math.sin(a + .07))), col)


@painting('saint_a', 1, 2)
def _():
    p = Pic(32, 64, '#000000', 12, 111); _altar(p, ('#2f5a7a', '#e8c88c'), ('#7a5a3c', '#e2cf9c')); _halo(p, 15.6, 15.6, 6)
    p.solid(p.shape((9, 57), (8.6, 42), (9.8, 28), (13, 23.6), (18.6, 23.6), (22, 28), (23, 42), (22.8, 57), (16, 58.6)), '#4a6a3c', 4, spread=1.2); p.solid(p.shape((8, 56), (6.8, 40), (9, 27), (14, 23.4), (13.4, 32), (17.4, 40), (22, 46), (22, 53), (15, 48), (12.4, 57)), '#c8842c', 2.6, spread=1.2, grain=.04)
    for x, y in ((10, 34), (10.6, 42), (10, 50), (15, 43), (19, 48)): p.paint(p.ell(x, y, .6), '#f6da80')
    bust(p, 15.6, 16.6, .5, '#d8a47c', '#4a2c1c', '#c8842c', 'wild', beard='#4a2c1c', turn=.4, sh=8)
    p.solid(p.shape((18, 37), (17.6, 31.4), (20.6, 29.4), (23.8, 31.4), (23.6, 38), (20.6, 40)), '#f0e2d0', 1.8); p.solid(p.ell(20.8, 26.8, 2.5, 2.7), '#eab898', 2); p.solid(p.shape((18.2, 26.6), (18.8, 24), (21, 23.4), (23.2, 24.6), (23.3, 26.6), (21, 25)), '#a8743a', 1); _ = [p.paint(p.ell(x, 27, .42), '#2a1812') for x in (20, 21.8)]
    p.solid(p.shape((15.4, 36.4), (18.6, 35.2), (21.6, 36.4), (19, 38.2)), '#d8a47c', 1); p.paint(p.curve([(8, 58), (8.6, 38), (9.6, 23)], .8), '#6a4a24')
    for x, y in ((9.8, 21.6), (8, 23.6), (11.2, 24.6), (8.6, 26.6)):
        for a in range(0, 360, 72): p.paint(p.ell(x + .9 * math.cos(math.radians(a)), y + .9 * math.sin(math.radians(a)), .62), '#fbf6e8')
        p.paint(p.ell(x, y, .42), '#e8b040')
    p.done(48, 1.2).frame('#b88a34', 2); return p.im


@painting('saint_b', 1, 2)
def _():
    p = Pic(32, 64, '#000000', 12, 112); ar = _altar(p, ('#e8a860', '#f6e0a8'), ('#5a7a8c', '#e8e0cc'))
    for k in range(28): a = k * math.pi / 14; p.paint(p.poly((16, 34), (16 + 40 * math.cos(a), 34 + 40 * math.sin(a)), (16 + 40 * math.cos(a + .1), 34 + 40 * math.sin(a + .1))) * ar * (p.y < 54), '#f2c04c', .6)
    p.solid(p.curve([(8, 52.6), (12, 57), (16, 58), (20, 57), (24, 52.6)], 1.8), '#eceadc', .9, spec=.2); p.solid(p.shape((16, 21), (20, 23), (23, 32), (25.6, 48), (24, 55.6), (16, 57), (8, 55.6), (6.4, 48), (9, 32), (12, 23)), '#2f5a9a', 4, spread=1.25); p.solid(p.shape((16, 24), (18.6, 28), (20, 40), (20.8, 55), (16, 56.4), (11.2, 55), (12, 40), (13.4, 28)), '#d86a72', 2.4, spread=1.1)
    for x, y in ((9.4, 36), (8.8, 43), (9.6, 50), (22.8, 36), (23.2, 43), (22.6, 50), (11.6, 28), (20.6, 28)): p.paint(p.poly((x, y - .9), (x + .35, y - .3), (x + .9, y), (x + .35, y + .3), (x, y + .9), (x - .35, y + .3), (x - .9, y), (x - .35, y - .3)), '#f6dc7c')
    p.paint(p.curve([(12.2, 24), (9.6, 33), (7, 47), (8.6, 55)], .7), '#e8b83c'); p.paint(p.curve([(19.8, 24), (22.4, 33), (25, 47), (23.4, 55)], .7), '#e8b83c'); _halo(p, 16, 15, 5.4)
    p.solid(p.shape((10.6, 25), (10.8, 14), (16, 9.6), (21.2, 14), (21.4, 25), (16, 27)), '#2f5a9a', 2.2); bust(p, 16, 16.4, .5, '#e2b48c', '#4a2c1c', '#d86a72', 'none', female=True, sh=5, lips='#b84a44'); p.solid(p.shape((11.8, 20), (11.6, 14.6), (16, 11.6), (20.4, 14.6), (20.2, 20), (19.4, 16), (16, 13.8), (12.6, 16)), '#5a3420', .9)
    p.solid(p.poly((11.8, 11.6), (11, 7), (13.4, 9), (14.4, 5.6), (16, 8.4), (17.6, 5.6), (18.6, 9), (21, 7), (20.2, 11.6), (16, 10.6)), '#e8b43c', 1, amb=.75, spec=.3); p.solid(p.shape((14, 36), (15.4, 30), (16, 28.6), (16.6, 30), (18, 36), (16, 38)), '#dba982', 1.2); p.paint(p.curve([(16, 29), (16, 37)], .3), '#7a4a34', .8)
    for x, y, c in ((7.4, 57.6, '#d8404c'), (10.6, 58.8, '#f0a8a4'), (21.6, 58.8, '#d8404c'), (24.8, 57.6, '#f0a8a4')): p.solid(p.ell(x, y, 1.5), c, 1.2, grain=.1)
    p.done(48, 1.2).frame('#b88a34', 2); return p.im


@painting('flat_earth_orange', 2, 1)
def _():
    p = _parchment(64, 32, 121, 12); _ink(p, [(15.5, 16), (15.5, 16.01)], .5); cx, cy = 32, 16.4
    for k in range(3): _ink(p, [(cx + (13.6 + k * .1) * math.cos(a), cy + 4.4 * math.sin(a) - (a - math.pi) * 0) for a in np.linspace(.3, 2.84, 14)], .4)
    p.solid(p.ell(cx, cy, 10.6), '#e8862c', 9, amb=.52, lit=.78, spec=.18, grain=.05, spread=1.3)
    for pts in (((25.4, 11), (28, 8.6), (31, 9.4), (30.4, 12.4), (28.6, 13), (29.6, 16), (31.4, 18.6), (29.4, 22.6), (27.6, 19), (26, 15)), ((35.4, 9.4), (39, 10), (40.8, 14), (39.4, 17.6), (37, 20.6), (35.6, 17), (34.4, 13.6))): p.paint(p.shape(*pts), '#7a8a3c', .85); _ink(p, list(pts) + [pts[0]], .3, '#5a3414')
    for w in (3.6, 7.6): _ink(p, [(cx + w * math.cos(a), cy + 10.4 * math.sin(a)) for a in np.linspace(-1.5, 1.5, 12)], .28, '#7a3a10', .6); _ink(p, [(cx - w * math.cos(a), cy + 10.4 * math.sin(a)) for a in np.linspace(-1.5, 1.5, 12)], .28, '#7a3a10', .6)
    for y in (-5, 0, 5): h = math.sqrt(110 - y * y); _ink(p, [(cx - h, cy + y), (cx, cy + y + 1.6), (cx + h, cy + y)], .28, '#7a3a10', .6)
    p.paint(p.shape((31, 5.6), (32, 4.4), (34, 4), (36.4, 2.4), (37, 4.4), (34.6, 6), (32.6, 6.4)), '#4a7a34'); p.paint(p.ell(32, 5.8, .8), '#3a2412')
    p.paint(p.ell(8.4, 9, 3), '#e2a83a'); [_ink(p, [(8.4 + 3.8 * math.cos(a), 9 + 3.8 * math.sin(a)), (8.4 + 5.4 * math.cos(a), 9 + 5.4 * math.sin(a))], .4, '#8a4a18') for a in np.arange(0, 6.2, math.pi / 4)]
    p.done(34, .8); K = {'k': '#3a2412', 'w': '#f4e8c8', 'r': '#a83a2a', 'o': '#7a4a24', 'b': '#3f6470'}
    p.dots(46, 9, ["...k.....", "..wkw....", ".wwkww...", ".wwkwww..", "...k...r.", "oooooooo.", ".oooooo..", "b.bb.bb.b"], K); r = np.random.default_rng(8)
    for k in range(3): _script(p, 47, 19 + k * 3, 12, '#4a2814', r, kind=1)
    p.dots(6, 15, ["...k...", "..kok..", ".kowok.", "kowkwok", "kokrrok", "kowkwok", ".kowok.", "..kkk.."], K); _script(p, 5, 24, 11, '#2c4a5c', r, kind=1); return p.im


@painting('anatomy_chart', 1, 2)
def _():
    p = Pic(32, 64, '#ecdfb8', 12, 131); p.noise(4, 2).noise(3, .4); sk, mu = '#d9b48a', '#b4483c'; cx = 16
    p.solid(p.shape((13, 12.6), (12.4, 8.6), (13.6, 5.4), (16, 4.4), (18.4, 5.4), (19.6, 8.6), (19, 12.6), (17.4, 15), (14.6, 15)), sk, 2.4); p.solid(p.shape((14, 14), (18, 14), (18.6, 17.4), (22.4, 19), (22, 30), (20.6, 36), (21, 41), (11, 41), (11.4, 36), (10, 30), (9.6, 19), (13.4, 17.4)), sk, 3)
    for s in (-1, 1):
        p.solid(p.curve([(cx + s * 6.6, 20.6), (cx + s * 8.4, 29), (cx + s * 9.2, 38.6)], 2.9, 1.8), sk if s < 0 else mu, 1.3, grain=.1 if s > 0 else 0); p.solid(p.shape((cx + s * 8.4, 38), (cx + s * 10.4, 38), (cx + s * 10.6, 42), (cx + s * 9.4, 43.4), (cx + s * 8.6, 41)), sk, 1); p.solid(p.curve([(cx + s * 2.9, 40), (cx + s * 3.2, 48), (cx + s * 2.8, 57)], 4.4, 2.2), sk if s < 0 else mu, 2, grain=.1 if s > 0 else 0); p.solid(p.shape((cx + s * 1.7, 56.6), (cx + s * 4, 56.6), (cx + s * 5.4, 59), (cx + s * 1.8, 59)), sk, .9)
    p.solid(p.shape((11, 40), (21, 40), (21.4, 45), (18.6, 46.4), (16, 44.6), (13.4, 46.4), (10.6, 45)), '#efe8d4', 1.6)
    p.paint(p.shape((12, 19.6), (20, 19.6), (20.6, 28), (19.4, 37), (12.6, 37), (11.4, 28)), '#7a2a24'); 
    for s in (-1, 1): p.solid(p.shape((cx + s * .7, 20.4), (cx + s * 2.8, 20.4), (cx + s * 4, 25), (cx + s * 3.6, 28), (cx + s * .9, 27)), '#e08a86', 1.2)
    p.solid(p.shape((15.4, 23), (17.4, 22.4), (18.6, 24.4), (17, 27), (15.4, 25.4)), '#a81f24', 1, spec=.2); p.solid(p.shape((12.4, 28.6), (18, 28), (19.6, 29.4), (15, 31.6), (12.4, 31)), '#7a3a2c', 1); p.solid(p.shape((17, 30), (19.6, 30), (19, 32.4), (16.8, 32)), '#d8a06a', .8)
    for k in range(3): p.solid(p.curve([(12.8, 33 + k * 1.4), (15, 32.7 + k * 1.4), (17, 33.4 + k * 1.4), (19.2, 32.9 + k * 1.4)], 1.1), '#e2a088' if k % 2 else '#d08a74', .6)
    p.done(38, 1.1); K = '#4a3222'; r = np.random.default_rng(2); p.dots(14, 8, ["k..k", "....", ".nn.", ".kk."], {'k': '#2a1812', 'n': '#b88a64'})
    for x0, y, x1 in ((3, 24, 12), (3, 31, 12), (3, 35, 12), (28, 25, 19), (28, 32, 20), (28, 47, 21)):
        for x in range(min(x0, x1), max(x0, x1)): p.px[x, y] = tuple(int(v) for v in _rgb8(K)) if (x + y) % 2 == 0 else p.px[x, y]
        for k in range(3): p.px[x0 - 1 + k if x0 < 16 else x0 - 1 + k, y - 1] = tuple(int(v) for v in _rgb8(K))
    for x in range(1, 31): p.px[x, 2] = p.px[x, 61] = tuple(int(v) for v in _rgb8('#8a5a34'))
    for x in range(1, 31): p.px[x, 0] = p.px[x, 63] = tuple(int(v) for v in _rgb8('#5a3420' if x % 6 else '#c89a4c')); p.px[x, 1] = p.px[x, 62] = tuple(int(v) for v in _rgb8('#7a4a2c'))
    return p.im


@painting('cotes_raffle', 2, 1)
def _():
    p = Pic(64, 32, '#f2c84c', 10, 141); g = np.clip(p.y / 26, 0, 1)[..., None]; p.a = _rgb8('#5ab0b4') * (1 - g) + _rgb8('#f8dc84') * g; p.paint(p.shape((-4, 24), (12, 20), (30, 22.4), (50, 19.6), (70, 23), (70, 40), (-4, 40)), '#5a9a4a'); p.paint(p.shape((-4, 28), (20, 25), (44, 27.4), (70, 25), (70, 40), (-4, 40)), '#3f7a3c')
    p.solid(p.shape((7, 17), (8, 14.6), (14, 13.8), (21, 14.4), (25, 12.4), (29, 12.6), (31.4, 16), (30.6, 18), (27, 18), (25, 21), (22, 23), (12, 23), (8, 21)), '#f4ece0', 3, spread=1.1)
    for x, y, a, b in ((12, 16.6, 2.4, 1.9), (18.6, 19.6, 2.8, 2), (22, 15.6, 1.6, 1.4), (27, 14, 1.2, .9)): p.paint(p.shape((x - a, y), (x - a * .2, y - b), (x + a, y - b * .3), (x + a * .6, y + b * .8), (x - a * .5, y + b)), '#8a3a24')
    for x in (10, 13, 21, 23.6): p.solid(p.curve([(x, 21), (x, 28)], 1.7, 1.3), '#e8dccb', .7); p.paint(p.box(x - .8, 27.4, x + .8, 28.6), '#3a2418')
    p.paint(p.shape((29, 16.4), (31.6, 15.6), (32, 18), (30, 18.4)), '#e8a49a'); p.paint(p.curve([(25.6, 12.6), (24, 10.4), (24.6, 8.8)], .8, .4), '#6a4a2c'); p.paint(p.curve([(28.6, 12.4), (30.4, 10.6), (30, 8.8)], .8, .4), '#6a4a2c'); p.solid(p.shape((15, 22.6), (18, 22.4), (19, 24.6), (15.4, 24.8)), '#eab0a4', 1); p.paint(p.curve([(7.4, 16), (4.8, 19), (5.4, 23)], .7), '#e8dccb'); p.paint(p.ell(5.4, 23.4, .9), '#8a3a24'); p.paint(p.ell(28.2, 14.6, .55), '#1a1010')
    p.solid(p.shape((35, 28.6), (35, 25), (38, 23), (41.4, 24), (43, 26.4), (42, 28.8)), '#d8cfc0', 1.8); p.solid(p.ell(42.4, 23.6, 1.7), '#d8cfc0', 1.3); p.solid(p.curve([(41.6, 22.4), (40.6, 18.6)], 1.2, .8), '#d8cfc0', .5); p.solid(p.curve([(43, 22.2), (43, 18.4)], 1.2, .8), '#d8cfc0', .5); p.paint(p.ell(43, 23.4, .4), '#1a1010'); p.paint(p.ell(35, 26, .9), '#ffffff')
    p.done(40, 1.)
    for y in range(3, 14):
        for x in range(33, 61): p.px[x, y] = tuple(int(v) for v in _rgb8('#b8302c' if 3 < y < 13 and 33 < x < 60 else '#f8e4a0'))
    p.mid('RIFA', 5, '#f8ecc8', big=True, gap=1, cx=47.5)
    for i in range(3):
        for y in range(17, 29):
            for x in range(47 + i * 5, 51 + i * 5): p.px[x, y] = tuple(int(v) for v in _rgb8('#f8ecc8' if (y - 17) % 4 != 3 else '#a88a4c'))
            if (y - 17) % 4 == 1: p.px[48 + i * 5, y] = tuple(int(v) for v in _rgb8('#b8302c')); p.px[49 + i * 5, y] = tuple(int(v) for v in _rgb8('#3a2418'))
    p.frame('#b8302c', 1, '#f8e4a0'); return p.im


@painting('fernanda_arms', 1, 1)
def _():
    p = Pic(32, 32, '#241c2c', 14, 151); p.noise(3, 1.4)
    for x in np.arange(2, 34, 5):
        for y in np.arange(2, 34, 5): p.paint(p.shape((x, y - 1), (x + .8, y), (x, y + 1), (x - .8, y)), '#4a3a5a', .8)
    for s in (-1, 1): p.solid(p.shape((16 + s * 7, 12), (16 + s * 11, 9), (16 + s * 13.4, 13), (16 + s * 11, 16), (16 + s * 13.6, 20), (16 + s * 10.6, 25), (16 + s * 6, 27), (16 + s * 8, 20)), '#d8a43a', 1.4, amb=.68, spread=1.3)
    sh = p.shape((8, 11), (16, 10.4), (24, 11), (24, 19), (21, 25), (16, 28.4), (11, 25), (8, 19)); p.solid(sh, '#e8b84a', 1.2, amb=.7, spread=1.3); i = p.shape((9.4, 12.4), (16, 11.8), (22.6, 12.4), (22.6, 18.8), (20, 24), (16, 26.8), (12, 24), (9.4, 18.8)); p.paint(i, '#f0e6d0'); p.paint(i * (p.x < 16) * (p.y < 19), '#8a1f2c'); p.paint(i * (p.x >= 16) * (p.y >= 19), '#1f3f6a')
    p.solid(p.poly((9.4, 11), (8.4, 4.6), (11.6, 7.4), (13.4, 3.4), (16, 6.8), (18.6, 3.4), (20.4, 7.4), (23.6, 4.6), (22.6, 11), (16, 10)), '#e8b43c', 1.4, amb=.72, spec=.3, spread=1.3); p.done(30, 1.1)
    G = {'g': '#f2c858', 'k': '#241c2c', 'r': '#b02c34', 'w': '#f4ecd8', 'b': '#1f3f6a', 'y': '#c8902c'}
    p.dots(10, 13, ["g.g.g", "ggggg", ".ggg.", ".gkg.", "ggkgg"], G); p.dots(17, 13, ["k.k.k", ".kkk.", "kkkkk", "..k..", ".k.k."], G); p.dots(11, 20, [".r.r.", "rrrrr", ".rrr.", "..r.."], G); p.dots(17, 20, [".gg..", "gggg.", ".ggg.", "..g.."], G); p.dots(15, 5, ["rr"], G); p.dots(11, 8, ["w..w..w..w"], G)
    p.frame('#c8963c', 1, '#14101a'); return p.im


@painting('ice_factory_poster', 1, 2)
def _():
    p = Pic(32, 64, '#123a5a', 12, 161); g = np.clip(p.y / 50, 0, 1)[..., None]; p.a = _rgb8('#0e2c50') * (1 - g) + _rgb8('#5ab4c8') * g
    for k in range(18): a = k * math.pi / 9 + .08; p.soft(p.poly((16, 31), (16 + 60 * math.cos(a), 31 + 60 * math.sin(a)), (16 + 60 * math.cos(a + .17), 31 + 60 * math.sin(a + .17))), '#a8e4ec', .3, .35)
    p.soft(p.ell(16, 32, 11), '#e8fcff', 3, .8); A, B, C, D, E_, F, G = (6.4, 26), (16, 21.4), (25.6, 26), (16, 30.8), (6.4, 40.6), (16, 46), (25.6, 40.6)
    p.paint(p.poly(A, B, C, D), '#e2f8fb'); p.paint(p.poly(A, D, F, E_), '#8ccfe2'); p.paint(p.poly(D, C, G, F), '#5aa8c8'); r = p.rng
    for a, b, w, c, o in ((A, D, .7, '#ffffff', 1), (D, C, .7, '#ffffff', 1), (D, F, .7, '#f2feff', 1), (A, E_, .4, '#d8f4fa', .8), (C, G, .4, '#b8e4f0', .8), (E_, F, .4, '#d8f4fa', .6), (F, G, .4, '#b8e4f0', .6)): p.paint(p.curve([a, b], w), c, o)
    for _ in range(26): x, y, a = r.uniform(8, 24), r.uniform(29, 42), r.uniform(-.6, .6); p.paint(p.curve([(x, y), (x + 1.8 * math.sin(a), y + 1.8 * math.cos(a))], .28), '#f4ffff', .7) if abs(x - 16) * .5 + 29 < y + 3 else None
    for x, y, s in ((8.6, 30, 1.8), (21.6, 34, 1.4), (14, 24.6, 1.2)): p.paint(p.poly((x, y - s), (x + .3, y - .3), (x + s, y), (x + .3, y + .3), (x, y + s), (x - .3, y + .3), (x - s, y), (x - .3, y - .3)), '#ffffff')
    for x in (9, 13, 19, 23): p.solid(p.shape((x - .7, 45), (x + .7, 44.4), (x + .4, 48.6), (x, 49.6), (x - .4, 48.6)), '#c8f0f6', .6)
    p.paint(p.box(0, 0, 32, 17), '#f4ead0'); p.paint(p.box(0, 16, 32, 17), '#c83a2c'); p.paint(p.text('HIELO', 16, 8.6, 11, 'BERNHC.TTF', sx=.86), '#16507a'); p.paint(p.box(0, 51, 32, 64), '#c83a2c'); p.paint(p.box(0, 51, 32, 51.8), '#f4ead0'); p.done(36, 1.1)
    p.mid('MACONDO', 55, '#f8ecc8')
    for x in range(4, 28): p.px[x, 62] = (248, 208, 112) if x % 3 else (200, 58, 44)
    return p.im


@painting('butterflies_case', 2, 1)
def _():
    p = Pic(64, 32, '#efe6cf', 10, 171); p.noise(3, .8); p.a *= np.clip(.82 + np.minimum.reduce([p.x, p.y, 64 - p.x, 32 - p.y]) * .05, 0, 1)[..., None]
    def bf(x, y, s, up, lo, sp=None, rim='#2a1c14', tail=False):
        for m in (-1, 1):
            q = lambda *v: [(x + m * a * s, y + b * s) for a, b in v]
            if tail: p.paint(p.shape(*q((1.4, 2.4), (2.4, 4.8), (2, 5.8), (1.2, 4.6))), lo)
            p.paint(p.shape(*q((.3, .4), (2.2, .2), (3.9, 1.6), (3.5, 3.4), (2, 4), (.7, 2.4))), rim); p.solid(p.shape(*q((.3, .5), (2.1, .5), (3.4, 1.7), (3, 3), (1.9, 3.4), (.7, 2.2))), lo, 1.6 * s, amb=.8, spread=.8)
            p.paint(p.shape(*q((.2, .2), (1.4, -2.8), (4.2, -4.2), (5.2, -3.4), (4.7, -1), (2.6, .8))), rim); p.solid(p.shape(*q((.3, .1), (1.6, -2.4), (3.9, -3.6), (4.5, -3), (4.1, -1.1), (2.4, .5))), up, 1.8 * s, amb=.8, spread=.8)
            if sp: p.paint(p.ell(*q((3, -2))[0], .55 * s), sp); p.paint(p.ell(*q((2.4, 2))[0], .6 * s), sp)
        p.solid(p.curve([(x, y - 2 * s), (x, y + 2.4 * s)], .8 * s, .5 * s), '#2a1c14', .4); p.paint(p.curve([(x, y - 2 * s), (x - .9 * s, y - 3.7 * s)], .25), '#2a1c14'); p.paint(p.curve([(x, y - 2 * s), (x + .9 * s, y - 3.7 * s)], .25), '#2a1c14')
    bf(32, 15.4, 1.6, '#f2c62c', '#f7dc62'); bf(14, 9.6, 1.05, '#2f86c8', '#4aa8dc'); bf(50, 9.6, 1.05, '#d8622c', '#e88a3c', '#fff0d0'); bf(13, 22.6, 1, '#8a6a42', '#a8855a', '#e8c23c'); bf(51, 22.4, 1, '#3f9a5c', '#6ab87c', None, '#1a2a1c', True)
    p.done(40, 1.1)
    for x, y in ((29, 26), (11, 15), (47, 15), (10, 28), (48, 28)):
        for i in range(6): p.px[x + i, y] = (250, 244, 226); p.px[x + i, y + 1 if y < 28 else y] = (150, 128, 96) if i % 2 else (226, 214, 186)
    for x, y in ((32, 14), (14, 9), (50, 9), (13, 22), (51, 22)): p.px[x, y] = (236, 240, 244)
    for k in range(9): x, y = 6 + k, 11 - k; p.px[x, y] = tuple(min(255, v + 26) for v in p.px[x, y]); p.px[x + 3, y] = tuple(min(255, v + 18) for v in p.px[x + 3, y])
    p.frame('#6a4024', 2, '#2a160c'); return p.im


@painting('station_clock', 1, 1)
def _():
    p = Pic(32, 32, '#2f4a3c', 14, 181); p.noise(3, 1.2); p.solid(p.box(0, 0, 32, 32), '#2f5244', 1.6, amb=.62)
    for x, y in ((4, 4), (28, 4), (4, 28), (28, 28)): p.solid(p.ell(x, y, 1.9), '#c89a3c', 1.2, amb=.7); s = 1 if x < 16 else -1; t = 1 if y < 16 else -1; p.paint(p.curve([(x + 2.4 * s, y), (x + 5 * s, y - .6 * t), (x + 6 * s, y - 1.6 * t)], .7, .4), '#c89a3c'); p.paint(p.curve([(x, y + 2.4 * t), (x - .6 * s, y + 5 * t), (x - 1.6 * s, y + 6 * t)], .7, .4), '#c89a3c')
    p.soft(p.ell(16.6, 17, 13.4), '#101a16', .7, .7); p.solid(p.ell(16, 16, 13.4), '#1f1c1e', 1.6, spread=1.6, amb=.7); p.solid(p.ell(16, 16, 12), '#d8a848', .8, amb=.7); p.paint(p.ell(16, 16, 11.2), '#f4ecd4'); p.soft(p.ell(13, 12, 5), '#ffffff', 3, .5); K = '#1c1818'
    for k in range(60): a = k * math.pi / 30; p.paint(p.curve([(16 + 10.6 * math.cos(a), 16 + 10.6 * math.sin(a)), (16 + 10.9 * math.cos(a), 16 + 10.9 * math.sin(a))], .22), K, .6)
    for k in range(12): a = k * math.pi / 6; p.paint(p.curve([(16 + 7.6 * math.cos(a), 16 + 7.6 * math.sin(a)), (16 + 9.9 * math.cos(a), 16 + 9.9 * math.sin(a))], 1.5 if k % 3 == 0 else .8), K)
    p.done(26, 1.); a = math.radians(-90 - 30 + 0)
    for t in range(0, 6): p.px[int(round(15.5 + t * math.cos(a))), int(round(15.5 + t * math.sin(a)))] = (28, 24, 24)
    for t in range(0, 9): p.px[16, 15 - t] = (28, 24, 24)
    p.dots(15, 15, ["rk", "kr"], {'r': '#a82c24', 'k': '#1c1818'}); return p.im


# ================================================================== build and look
def skin(id, slim=False):
    """The skin of one person as a 64x64 picture (slim = 3 pixel arms)."""
    s = Skin(id); PEOPLE[id]['draw'](s); return s.image(slim)


def build():
    """Writes all skins (<id>.png with classic arms, also <id>_slim.png where the person is slim), hats, held things, capes and paintings
    into the pack. Returns the painting variants as [(id, width, height)] in blocks."""
    for i, p in PEOPLE.items():
        rp.texture(f'entity/people/{i}', skin(i))
        if p['slim']: rp.texture(f'entity/people/{i}_slim', skin(i, True))
    hats(); held(); capes()
    for i, (f, _w, _h) in PAINT.items(): rp.texture(f'painting/{i}', f())
    return [(i, w, h) for i, (_f, w, h) in PAINT.items()]


def put(w, x, y, z, id, yaw=0, sit=None, hat=True, cape=True, hand=True, scale=None, pitch=0, pose='standing', extra='{}'):
    """Puts a person on a canvas the way they should look: right size, slim or classic arms, 3D hat, cape and thing in the hand.
    (x, y, z) = where the feet stand, .5 = middle of a block; yaw 0 looks south, 90 west, 180 north, 270 east.
    sit=True: y is the height of the seat instead (chair, stool, bed edge), legs go forward. Default for pilar_old.
    hat / cape / hand: True = the person's own, False = none, or a name: hat 'straw', cape 'blanket', hand 'machete' or item SNBT
    '{id:"minecraft:book",count:1}'. scale overrides the size. PEOPLE[id]['zh'] is the Chinese name."""
    p = PEOPLE[id]; pick = lambda v, own: own if v is True else v or None; k = scale or p['scale']; sit = p['sit'] if sit is None else sit
    w.person(x, y - .6 * k if sit else y, z, id + '_slim' * p['slim'], yaw=yaw, pitch=pitch, pose=pose, slim=p['slim'], extra=extra); e = w.w.ents[-1]
    if k != 1: e['attributes'] = [{'id': 'minecraft:scale', 'base': nbt.Double(k)}]
    q = e.get('equipment', {}); h, c, i = pick(hat, p['hat']), pick(cape, p['cape']), pick(hand, p['hand'])
    if h: q['head'] = nbt.snbt('{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"macondo:hat_%s"}}' % h)
    if i: q['mainhand'] = nbt.snbt(i if '{' in i else '{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"macondo:hold_%s"}}' % i)
    if q: e['equipment'] = q
    if c: e['profile']['cape'] = f'macondo:entity/people/cape_{c}'
    if sit:                                                                # riding an empty display is what bends the knees
        X, Y, Z = e['Pos']; z_ = e.pop('_zone', None)
        w.w.ents[-1] = {'id': 'minecraft:item_display', 'Pos': [X, nbt.Double(float(Y) + .6 * k), Z], 'Rotation': e['Rotation'], 'Passengers': [e], '_zone': z_}


def sheet(ids, out, s=7, cols=4, views=(25, 205, 90)):
    """Contact sheet: every figure from the front left, from behind and from its left side."""
    f = font_of('segoeui.ttf', 15); ims = []
    for i in ids:
        v = [dressed(i, yaw=a, s=s, size=(26, 45), cy=18) for a in views]; c = Image.new('RGB', (sum(q.width for q in v), v[0].height + 20), (40, 42, 44)); x = 0
        for q in v: c.paste(q, (x, 0)); x += q.width
        ImageDraw.Draw(c).text((6, v[0].height), i, fill=(240, 240, 235), font=f); ims.append(c)
    w, h = ims[0].size; r = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (w * cols, h * r), (40, 42, 44))
    for k, c in enumerate(ims): S.paste(c, (k % cols * w, k // cols * h))
    S.save(out); return S.size
