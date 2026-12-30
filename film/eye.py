"""Pictures of the finished map without the game: blocks, things and people with their own textures, the light the game worked out, the sun of the place.

    from eye import Eye;  e = Eye(town);  e.shot((x, y, z, yaw, pitch), fov=70, size=(640, 360)).save('a.png')
    e.sheet([(label, cam, fov), ...], 'sheet.jpg')          # many small ones on one page
    e.reel(path, fov, 'a.mp4')                               # a path as a small moving picture"""
import math

import numpy as np
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont

import town as T
from town import ORG, R, axes


@njit(inline='always')
def _glow(L, a, op, x, y, z):
    """Sky and lamp light around a point, and how much of the surroundings is solid."""
    x -= .5; y -= .5; z -= .5; ix = int(math.floor(x)); iy = int(math.floor(y)); iz = int(math.floor(z)); fx = x - ix; fy = y - iy; fz = z - iz; H, D, W = L.shape; s = 0.; b = 0.; w = 0.; dark = 0.
    for j in range(8):
        cx = ix + (j & 1); cy = iy + (j >> 1 & 1); cz = iz + (j >> 2); k = (fx if j & 1 else 1 - fx) * (fy if j >> 1 & 1 else 1 - fy) * (fz if j >> 2 else 1 - fz)
        if cx < 0 or cy < 0 or cz < 0 or cx >= W or cy >= H or cz >= D: s += 15 * k; w += k; continue
        if op[a[cy, cz, cx]] == 3: dark += k; continue
        v = L[cy, cz, cx]; s += k * (v >> 4); b += k * (v & 15); w += k
    return (s / w, b / w, dark) if w > 1e-6 else (0., 0., 1.)


@njit(parallel=True, cache=True)
def _paint(a, TB, G, F, op, em, L, V, ox, oy, oz, DX, DY, DZ, sun, sunc, sky, hor, amb, blk, fog, start, night, out, deep):
    clip = np.array([0, 0, 0, a.shape[2] - 1, a.shape[0] - 1, a.shape[1] - 1])
    for i in prange(len(DX)):
        dx, dy, dz = DX[i], DY[i], DZ[i]; hit = np.zeros(16); far = 1500.; h = R._trace(a, TB, clip, G, F, ox, oy, oz, dx, dy, dz, far, False, hit); k = (1 - max(0., dy)) ** 4; c = sky * (1 - k) + hor * k; cs = dx * sun[0] + dy * sun[1] + dz * sun[2]; t = hit[0] if h > 0 else far
        if cs > .9992: c = np.array([3., 2.8, 2.3])
        elif cs > 0: c = c + cs ** 60 * .35 * sunc
        wt = 1.; add = np.zeros(3); t0 = .02; th = np.zeros(16); layers = 0; solid = False; nx = ny = nz = 0.; gl = 0.; col = np.zeros(3); shade = True
        while layers < 5 and T._things(V, ox, oy, oz, dx, dy, dz, t0, t, th):                          # things in front of the wall, through their glass
            layers += 1; al = 1. if th[4] > .92 else th[4]; fl = int(th[9]); s, b, dark = _glow(L, a, op, ox + dx * th[0] + th[5] * .2, oy + dy * th[0] + th[6] * .2, oz + dz * th[0] + th[7] * .2)
            if al < 1:
                li = (amb * .8 ** (15 - s) + blk * .8 ** (15 - b)) if th[8] < 8 else np.ones(3); q = np.array([th[1] ** 2.2, th[2] ** 2.2, th[3] ** 2.2]) * li; add += wt * al * q; wt *= 1 - al; t0 = th[0] + 1e-3; continue
            t = th[0]; col = np.array([th[1] ** 2.2, th[2] ** 2.2, th[3] ** 2.2]); nx, ny, nz = th[5], th[6], th[7]; gl = th[8]; solid = True; shade = not fl & 1; break
        thing = solid
        if not solid and h > 0: col = np.array([hit[1] ** 2.2, hit[2] ** 2.2, hit[3] ** 2.2]); nx, ny, nz = hit[4], hit[5], hit[6]; gl = max(hit[7], 15. if em[int(hit[12])] >= 10 else 0.); solid = True
        deep[i] = t if solid else 1e9
        if solid:
            px, py, pz = ox + dx * t, oy + dy * t, oz + dz * t; e = .3 if thing else .52; s, b, dark = _glow(L, a, op, px + nx * e, py + ny * e, pz + nz * e); sh = (1. if ny > .7 else .55 if ny < -.7 else .82 if abs(nz) > abs(nx) else .66) if shade else 1.
            nl = nx * sun[0] + ny * sun[1] + nz * sun[2]; li = 0.; ao = 1 - .62 * min(1., dark * 1.25)
            if nl > 0 and sun[1] > .02 and s > 3:
                h2 = np.zeros(16); li = R._trace(a, TB, clip, G, F, px + nx * .01, py + ny * .01, pz + nz * .01, sun[0], sun[1], sun[2], 220., True, h2) * nl
                if li > .02 and T._things(V, px + nx * .01, py + ny * .01, pz + nz * .01, sun[0], sun[1], sun[2], .02, 24., h2) and h2[4] > .6: li = 0.
            sf = .8 ** (15 - s); bf = .8 ** (15 - b) if b > 0 else 0.; l = (amb * sf * sh + blk * bf * (.55 + .45 * sh)) * ao + sunc * li + night * ao * sh
            if gl >= 8: l = np.maximum(l, np.array([1.15, 1.08, .92]))
            c = col * l; f = 1 - math.exp(-(max(t - start, 0.) * fog) ** 2); c = c * (1 - f) + hor * f
        am = .35 + .65 * (amb[1] + sunc[1] * .4)
        if h > 0 and not thing or not solid:                                          # water and glass blocks before it
            for j in range(3): c[j] = hit[11] * c[j] + hit[8 + j] * am * .8
            if hit[13] > 0:
                fr = hit[14]; kk = (1 - max(0., -dy)) ** 4; c = c * (1 - fr) + fr * (sky * (1 - kk) + hor * kk)
                if dx * sun[0] - dy * sun[1] + dz * sun[2] > .995 and sun[1] > 0: c = c + sunc * .8
        elif thing and hit[13] > 0 and hit[13] < t: c = c * .55 + G[min(max(int(oz + dz * t), 0), a.shape[1] - 1) >> 2, min(max(int(ox + dx * t), 0), a.shape[2] - 1) >> 2, 6:9] * am * .35
        c = c * wt + add
        for j in range(3): out[i, j] = c[j]


class Eye:
    def __init__(self, t): self.t = t; self.a = np.asarray(t.a); self.L = np.asarray(t.light); self.font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 13)

    def shot(self, cam, fov=70, size=(640, 360), time=None, rain=None, ss=1, exposure=1., deep=False, fog=None):
        """cam: x y z yaw pitch of the lens; fov: vertical degrees; time: ticks of the day (default: what the map keeps there)."""
        cam = [float(v) for v in cam]; z = self.t.zone(cam); zid = z['id'] if z else ''; time = self.t.time(cam) if time is None else time; rain = bool(z and z['rain'] and zid.startswith('rain')) if rain is None else rain
        f, r, u = axes(cam[3], cam[4]); W_, H_ = size; k = math.tan(math.radians(fov) / 2); X, Y = np.meshgrid((np.arange(W_ * ss) + .5) / (W_ * ss) * 2 - 1, 1 - (np.arange(H_ * ss) + .5) / (H_ * ss) * 2); d = f + X[..., None] * r * k * W_ / H_ + Y[..., None] * u * k; d = (d / np.linalg.norm(d, axis=-1, keepdims=True)).reshape(-1, 3)
        sun, sunc, sky, hor, amb = R._sun(time); hor = np.minimum(hor, 1.)
        if rain: sunc = sunc * 0; g = float(amb.mean()); sky = np.array([.30, .33, .36]) * (g * 2.2); hor = np.array([.40, .43, .45]) * (g * 2.2); amb = np.array([.9, .95, 1.]) * g * 1.15
        haze, start = (1 / 260, 60.) if rain else (1 / 200, 20.) if zid in ('galleon', 'night', 'sea', 'swamp') else (1 / 620, 60.); out = np.empty((len(d), 3)); dp = np.empty(len(d)); o = np.array(cam[:3]) - ORG
        _paint(self.a, R._tables, self.t.G, R._PLANTS, R._OP, R._EM, self.L, self.t.V, o[0], o[1], o[2], *(np.ascontiguousarray(d[:, i]) for i in range(3)), sun, sunc, sky, hor, amb, np.array([1.25, .82, .48]), haze if fog is None else fog, start, .014, out, dp)
        im = out.reshape(H_, ss, W_, ss, 3).mean((1, 3)) * exposure; lum = (im * [.2126, .7152, .0722]).sum(-1, keepdims=True); im = np.clip(1 - np.exp(-1.25 * (im * .86 + lum * .14)), 0, 1) ** (1 / 2.2); im = Image.fromarray((im * 255 + .5).astype(np.uint8))
        return (im, dp.reshape(H_ * ss, W_ * ss)) if deep else im

    def sheet(self, shots, out, cols=4, size=(400, 225), **k):
        """shots: [(label, cam, fov)] or [(label, cam, fov, time)] on one page."""
        w, h = size; rows = -(-len(shots) // cols); s = Image.new('RGB', (cols * (w + 4), rows * (h + 22)), (24, 24, 24)); d = ImageDraw.Draw(s)
        for i, (l, c, f, *tm) in enumerate(shots): x, y = i % cols * (w + 4), i // cols * (h + 22); s.paste(self.shot(c, f, size, *tm, **k), (x, y + 18)); d.text((x + 3, y), str(l), font=self.font, fill=(255, 230, 150))
        s.save(out, quality=88); return s

    def reel(self, path, fov, out, size=(480, 270), every=3, label=''):
        """Every third frame of a path as a film of 20 frames a second."""
        import av
        c = av.open(out, 'w'); v = c.add_stream('libx264', rate=60 // every); v.width, v.height = size; v.pix_fmt = 'yuv420p'; v.options = {'crf': '23', 'preset': 'veryfast'}; v.thread_count = 4; fov = np.broadcast_to(fov, len(path))
        for i in range(0, len(path), every): im = self.shot(path[i], fov[i], size); ImageDraw.Draw(im).text((4, 2), f'{label} {i}', font=self.font, fill=(255, 230, 90)); [c.mux(p) for p in v.encode(av.VideoFrame.from_image(im))]
        [c.mux(p) for p in v.encode()]; c.close()


@njit(parallel=True, cache=True)
def _what(a, TB, G, F, V, ox, oy, oz, DX, DY, DZ, who, deep):
    clip = np.array([0, 0, 0, a.shape[2] - 1, a.shape[0] - 1, a.shape[1] - 1])
    for i in prange(len(DX)):
        hit = np.zeros(16); h = R._trace(a, TB, clip, G, F, ox, oy, oz, DX[i], DY[i], DZ[i], 1500., False, hit); t = hit[0] if h > 0 else 1500.; who[i] = -1 if h > 0 else -2; deep[i] = t; t0 = .02
        for _ in range(5):
            if not T._things(V, ox, oy, oz, DX[i], DY[i], DZ[i], t0, t, hit): break
            if hit[4] < .6: t0 = hit[0] + 1e-3; continue
            who[i] = int(hit[10]); deep[i] = hit[0]; break


def what(self, cam, fov=70, size=(128, 72)):
    """Which thing (number in Town.inst; -1 a block, -2 the sky) every dot of the picture shows, and how far away it is."""
    f, r, u = axes(cam[3], cam[4]); W, H = size; k = math.tan(math.radians(fov) / 2); X, Y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, 1 - (np.arange(H) + .5) / H * 2); d = f + X[..., None] * r * k * W / H + Y[..., None] * u * k; d = (d / np.linalg.norm(d, axis=-1, keepdims=True)).reshape(-1, 3)
    who, dp, o = np.empty(len(d), np.int64), np.empty(len(d)), np.array(cam[:3], float) - ORG; _what(self.a, R._tables, self.t.G, R._PLANTS, self.t.V, *o, *(np.ascontiguousarray(d[:, i]) for i in range(3)), who, dp); return who.reshape(H, W), dp.reshape(H, W)


Eye.what = what


def close(self, ids, fov=42, fill=.55, front=None, spread=70, up=(-5, 40), n=160, seed=0, point=None, size=None, free=.4, light=None):
    """Good places for the lens to look at some things (numbers in Town.inst): [(score, cam)], best first.  fill: share of the picture's height the subject takes;
    front: yaw the subject looks to, the lens stays within `spread` degrees of it; up: how far it may stand above (degrees); point, size: use these instead of the middle and height of the box."""
    b = self.t.box[ids]; lo, hi = b[:, :3].min(0) + ORG, b[:, 3:].max(0) + ORG; c = (lo + hi) / 2 if point is None else np.array(point, float); s = max(hi[1] - lo[1], .55 * float(np.hypot(hi[0] - lo[0], hi[2] - lo[2]))) if size is None else size; r = np.random.default_rng(seed); out = []; mine = np.zeros(len(self.t.inst) + 2, bool); mine[ids] = True
    d0 = s / fill / 2 / math.tan(math.radians(fov) / 2) + (0 if size is not None else .25 * s); d = np.maximum(d0 * r.uniform(.85, 1.5, n), .45); az = r.uniform(-spread, spread, n) + (0 if front is None else front) if front is not None else r.uniform(-180, 180, n); el = r.uniform(*up, n)
    a, e = np.radians(az), np.radians(el); P = c + np.stack([-np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], 1) * d[:, None]; ok = self.t.near(P, 1.) >= free
    for p, q, dd in zip(P[ok], (az if front is None else np.abs(az - front))[ok], d[ok]):
        aim = c + r.normal(0, .06, 3) * s; cam = (*p, *T.look_at(p, aim)); w, dp = self.what(cam, fov); m = mine[w]; share = m.mean(); rest = w[(w >= 0) & ~m]; kinds = len({self.t.inst[i][0] for i, k in zip(*np.unique(rest, return_counts=True)) if k > 12}); free_ = float(np.mean(self.t.seen(p, c + r.normal(0, .12, (12, 3)) * s) > .9 - .5 * s / dd))
        close_ = ((dp < min(.6, .4 * dd)) & ~m).mean(); out.append((min(share / .2, 1.) + .5 * free_ + .05 * min(kinds, 8) - 4 * close_ - (0 if front is None else .004 * q) - .5 * (w == -2).mean() - (m[0].mean() + m[-1].mean()) * .3, [round(float(v), 2) for v in cam], round(float(share), 3)))
    return sorted(out, key=lambda q: -q[0])


Eye.close = close
