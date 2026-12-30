"""CPU ray tracer that shows the world with the real block models and textures, lit much like the game.

    from macondo import render
    render.shot(w, 'a.png', cam=(10, 75, 40), look=(40, 70, 0))           # perspective
    render.iso(w, 'b.png', box=(0, 60, 0, 60, 90, 60), side='sw')         # orthographic from above at an angle
    render.plan(w, 'c.png', box=(0, 60, 0, 60, 72, 60))                   # straight down; box top cuts roofs off
    render.section(w, 'd.png', box=..., look='north')                     # straight-on elevation; box cuts the front away
Anything outside `clip` is treated as air, which is how interiors are seen.
"""
import contextlib
import math
import msvcrt
import os
import time

import numpy as np
from numba import njit, prange
from PIL import Image

from . import blocks as bl
from . import models

_B = models.bake()
_EM, _OP = models.light_tables(_B)
_HASW = bl.HAS_WATER.astype(np.uint8)
_tables = (_B['klass'], _B['facequad'], _B['qf'], _B['qi'], _B['astart'], _B['acount'], _B['st_alt0'], _B['st_altn'], _B['tdata'], _B['toff'], _B['twh'], _HASW,
           _B['fullface'].astype(np.uint8))


# ------------------------------------------------------------------ light flood fill (region crop)
@njit(cache=True)
def _flood(a, em, op, sky):
    H, D, W = a.shape
    L = np.zeros((H, D, W), np.uint8)
    n = H * D * W
    q = np.empty(n * 2 + 16, np.int64)
    head = 0; tail = 0
    if sky:
        for z in range(D):
            for x in range(W):
                l = 15
                for y in range(H - 1, -1, -1):
                    o = op[a[y, z, x]]
                    if o == 3: break
                    if o == 2: L[y, z, x] = l; break
                    if o == 1: l -= 1
                    if l <= 0: break
                    L[y, z, x] = l
        for y in range(H):
            for z in range(D):
                for x in range(W):
                    v = L[y, z, x]
                    if v > 1 and op[a[y, z, x]] < 2:
                        edge = False
                        for k in range(6):
                            yy = y + (1 if k == 0 else -1 if k == 1 else 0); zz = z + (1 if k == 2 else -1 if k == 3 else 0); xx = x + (1 if k == 4 else -1 if k == 5 else 0)
                            if 0 <= yy < H and 0 <= zz < D and 0 <= xx < W and L[yy, zz, xx] < v - 1 and op[a[yy, zz, xx]] < 3: edge = True
                        if edge and tail < q.size: q[tail] = y * D * W + z * W + x; tail += 1
    else:
        for y in range(H):
            for z in range(D):
                for x in range(W):
                    e = em[a[y, z, x]]
                    if e: L[y, z, x] = e; q[tail] = y * D * W + z * W + x; tail += 1
    cap = q.size
    while head != tail:
        c = q[head]; head = (head + 1) % cap
        y = c // (D * W); z = (c // W) % D; x = c % W
        v = L[y, z, x]
        if v <= 1: continue
        if op[a[y, z, x]] >= 2 and em[a[y, z, x]] == 0: continue
        for k in range(6):
            yy = y + (1 if k == 0 else -1 if k == 1 else 0); zz = z + (1 if k == 2 else -1 if k == 3 else 0); xx = x + (1 if k == 4 else -1 if k == 5 else 0)
            if yy < 0 or zz < 0 or xx < 0 or yy >= H or zz >= D or xx >= W: continue
            o = op[a[yy, zz, xx]]
            if o == 3: continue
            nv = v - (2 if o == 1 else 1)
            if nv > L[yy, zz, xx] and nv > 0:
                L[yy, zz, xx] = nv
                q[tail] = yy * D * W + zz * W + xx; tail = (tail + 1) % cap
    return L


@njit(inline='always')
def _hash(x, y, z):
    h = (x * 3129871) ^ (z * 116129781) ^ y
    h = h * h * 42317861 + h * 11
    return (h >> 16) & 0xFFFF


@njit(inline='always')
def _texel(T, t, u, v):
    td, to, twh = T[8], T[9], T[10]
    w = twh[t, 0]; h = twh[t, 1]
    iu = int(math.floor(u)); iv = int(math.floor(v))
    if iu < 0: iu = 0
    if iv < 0: iv = 0
    if iu >= w: iu = w - 1
    if iv >= h: iv = h - 1
    return to[t] + iv * w + iu


@njit(inline='always')
def _tint(kind, r, g, b, gc, fc):
    if kind == 0: return r, g, b
    if kind == 1: return r * gc[0], g * gc[1], b * gc[2]
    if kind == 2: return r * fc[0], g * fc[1], b * fc[2]
    c = kind - 4
    return r * ((c >> 16) & 255) / 255., g * ((c >> 8) & 255) / 255., b * (c & 255) / 255.


@njit(inline='always')
def _cell(a, T, clip, x, y, z):
    H, D, W = a.shape
    if x < clip[0] or y < clip[1] or z < clip[2] or x > clip[3] or y > clip[4] or z > clip[5]: return 0
    if x < 0 or y < 0 or z < 0 or x >= W or y >= H or z >= D: return 0
    return a[y, z, x]


@njit(inline='always')
def _water_top(a, T, clip, x, y, z, s):
    if T[11][_cell(a, T, clip, x, y + 1, z)]: return 1.0
    return 0.875


# trace: walks the grid, returns nearest hit. mode 0 primary (collects water/translucent), mode 1 shadow (returns transmittance)
@njit
def _trace(a, T, clip, G, F, ox, oy, oz, dx, dy, dz, tmax, shadow, hit):
    klass, facequad, qf, qi, astart, acount, alt0, altn, td = T[0], T[1], T[2], T[3], T[4], T[5], T[6], T[7], T[8]
    H, D, W = a.shape
    ix = int(math.floor(ox)); iy = int(math.floor(oy)); iz = int(math.floor(oz))
    sx = 1 if dx > 0 else -1; sy = 1 if dy > 0 else -1; sz = 1 if dz > 0 else -1
    big = 1e30
    idx = 1 / dx if abs(dx) > 1e-9 else big; idy = 1 / dy if abs(dy) > 1e-9 else big; idz = 1 / dz if abs(dz) > 1e-9 else big
    tx = ((ix + (sx > 0)) - ox) * idx if abs(dx) > 1e-9 else big
    ty = ((iy + (sy > 0)) - oy) * idy if abs(dy) > 1e-9 else big
    tz = ((iz + (sz > 0)) - oz) * idz if abs(dz) > 1e-9 else big
    ax = abs(idx); ay = abs(idy); az = abs(idz)
    t = 0.0; face = -1
    tr = 1.0; wr = 0.0; wg = 0.0; wb = 0.0; wt = 1.0      # accumulated translucent colour and remaining weight
    inwater = -1.0
    prev_s = 0
    while t < tmax:
        if (iy < 0 and dy <= 0) or (iy >= H and dy >= 0) or (ix < 0 and dx <= 0) or (ix >= W and dx >= 0) or (iz < 0 and dz <= 0) or (iz >= D and dz >= 0): break
        s = _cell(a, T, clip, ix, iy, iz)
        k = klass[s]
        tn = min(tx, ty, tz)
        w_here = T[11][s]
        if w_here and not shadow:
            top = _water_top(a, T, clip, ix, iy, iz, s)
            if inwater < 0:
                # enter water: through the top surface or a side
                ytop = iy + top
                te = -1.0
                if oy + dy * t <= ytop + 1e-6: te = t
                elif dy < 0:
                    te = (ytop - oy) / dy
                    if te > tn: te = -1.0
                if te >= 0:
                    inwater = te
                    # surface sheen
                    fres = 0.10 + 0.55 * (1 - min(1.0, abs(dy))) ** 3
                    c = (G[iz >> 2, ix >> 2, 6], G[iz >> 2, ix >> 2, 7], G[iz >> 2, ix >> 2, 8])
                    if hit[13] == 0: hit[13] = te; hit[14] = fres; hit[15] = iy + top
        elif inwater >= 0 and not shadow and not w_here:
            dist = t - inwater
            c0 = G[iz >> 2 if 0 <= iz < D else 0, ix >> 2 if 0 <= ix < W else 0, 6]; c1 = G[iz >> 2 if 0 <= iz < D else 0, ix >> 2 if 0 <= ix < W else 0, 7]; c2 = G[iz >> 2 if 0 <= iz < D else 0, ix >> 2 if 0 <= ix < W else 0, 8]
            al = 1 - math.exp(-dist * 0.16) * 0.72
            wr += wt * al * c0 * .55; wg += wt * al * c1 * .55; wb += wt * al * c2 * .55; wt *= 1 - al
            inwater = -1.0
        elif w_here and shadow: tr *= 0.93
        if k == 1:
            if t > 1e-7 or face >= 0:
                if shadow: return 0.0
                if face < 0: face = 1
                ai1 = alt0[s]
                if altn[s] > 1: ai1 += _hash(ix, iy, iz) % altn[s]
                q = facequad[ai1, face]
                if inwater >= 0:
                    zz = min(max(iz, 0), D - 1) >> 2; xx = min(max(ix, 0), W - 1) >> 2
                    al = 1 - math.exp(-(t - inwater) * 0.16) * 0.72
                    wr += wt * al * G[zz, xx, 6] * .55; wg += wt * al * G[zz, xx, 7] * .55; wb += wt * al * G[zz, xx, 8] * .55; wt *= 1 - al
                px = ox + dx * t - ix; py = oy + dy * t - iy; pz = oz + dz * t - iz
                o = qf[q]
                uu = o[3] * o[3] + o[4] * o[4] + o[5] * o[5]; vv = o[6] * o[6] + o[7] * o[7] + o[8] * o[8]
                ss = ((px - o[0]) * o[3] + (py - o[1]) * o[4] + (pz - o[2]) * o[5]) / uu
                tt = ((px - o[0]) * o[6] + (py - o[1]) * o[7] + (pz - o[2]) * o[8]) / vv
                tx_ = _texel(T, qi[q, 0], o[12] + ss * o[14] + tt * o[16], o[13] + ss * o[15] + tt * o[17])
                r, g, b = td[tx_, 0] / 255., td[tx_, 1] / 255., td[tx_, 2] / 255.
                zz = iz >> 2; xx = ix >> 2
                r, g, b = _tint(qi[q, 1], r, g, b, G[zz, xx, 0:3], G[zz, xx, 3:6])
                hit[0] = t; hit[1] = r; hit[2] = g; hit[3] = b; hit[4] = o[9]; hit[5] = o[10]; hit[6] = o[11]; hit[7] = qi[q, 4]
                hit[8] = wr; hit[9] = wg; hit[10] = wb; hit[11] = wt; hit[12] = s
                return 1.0
        elif k == 4:
            if shadow: return 0.0
            hit[0] = t; hit[1] = 1.0; hit[2] = .45; hit[3] = .08; hit[4] = 0; hit[5] = 1; hit[6] = 0; hit[7] = 15
            hit[8] = wr; hit[9] = wg; hit[10] = wb; hit[11] = wt; hit[12] = s
            return 1.0
        elif k == 2:
            na = altn[s]; ai = alt0[s]
            if na > 1: ai += _hash(ix, iy, iz) % na
            q0 = astart[ai]; q1 = q0 + acount[ai]
            offx = 0.0; offz = 0.0
            if F[s]:                                  # plants are nudged at random inside their block
                h = _hash(ix, 0, iz); offx = ((h & 15) / 15. - .5) * .5; offz = (((h >> 8) & 15) / 15. - .5) * .5
            best = tn + 1e-6; bq = -1; br = 0.; bg = 0.; bb = 0.; ba = 1.
            lx = ox - ix - offx; ly = oy - iy; lz = oz - iz - offz
            lo = t - 1e-6
            if q1 - q0 > 0 and qf[q0, 0] != qf[q0, 0]: q1 = q0
            for q in range(q0, q1):
                o = qf[q]
                dn = dx * o[9] + dy * o[10] + dz * o[11]
                if abs(dn) < 1e-8: continue
                th = ((o[0] - lx) * o[9] + (o[1] - ly) * o[10] + (o[2] - lz) * o[11]) / dn
                if th < 1e-5 or th < lo - .4 or th > best + (1e-5 if bq >= 0 else .4): continue
                if bq < 0 and th >= tmax: continue
                px = lx + dx * th - o[0]; py = ly + dy * th - o[1]; pz = lz + dz * th - o[2]
                uu = o[3] * o[3] + o[4] * o[4] + o[5] * o[5]; vv = o[6] * o[6] + o[7] * o[7] + o[8] * o[8]
                if uu < 1e-9 or vv < 1e-9: continue
                ss = (px * o[3] + py * o[4] + pz * o[5]) / uu
                if ss < -1e-5 or ss > 1.00001: continue
                tt = (px * o[6] + py * o[7] + pz * o[8]) / vv
                if tt < -1e-5 or tt > 1.00001: continue
                if dn > 0 and qi[q, 5] == 0 and th < best and False: continue
                cf = qi[q, 2]
                if cf >= 0:
                    nx = ix + (1 if cf == 5 else -1 if cf == 4 else 0); ny = iy + (1 if cf == 1 else -1 if cf == 0 else 0); nz = iz + (1 if cf == 3 else -1 if cf == 2 else 0)
                    ns = _cell(a, T, clip, nx, ny, nz)
                    if klass[ns] == 1 or (ns == s and qi[q, 5] > 0 and T[12][s, cf] == 0): continue
                tex = _texel(T, qi[q, 0], o[12] + ss * o[14] + tt * o[16], o[13] + ss * o[15] + tt * o[17])
                al = td[tex, 3]
                if al < 26: continue
                if th < best - 1e-6 or (abs(th - best) <= 1e-5 and bq >= 0):       # later coplanar quads (overlays) win
                    best = th; bq = q; ba = al / 255.
                    br, bg, bb = td[tex, 0] / 255., td[tex, 1] / 255., td[tex, 2] / 255.
                    zz = min(max(iz, 0), D - 1) >> 2; xx = min(max(ix, 0), W - 1) >> 2
                    br, bg, bb = _tint(qi[q, 1], br, bg, bb, G[zz, xx, 0:3], G[zz, xx, 3:6])
            if bq >= 0:
                if qi[bq, 5] == 2 and ba < .92:                       # translucent: tint and go on
                    if shadow: tr *= (1 - ba * .6)
                    else:
                        wr += wt * ba * br; wg += wt * ba * bg; wb += wt * ba * bb; wt *= 1 - ba
                else:
                    if shadow: return 0.0
                    if inwater >= 0:
                        zz = min(max(iz, 0), D - 1) >> 2; xx = min(max(ix, 0), W - 1) >> 2
                        al2 = 1 - math.exp(-(best - inwater) * 0.16) * 0.72
                        wr += wt * al2 * G[zz, xx, 6] * .55; wg += wt * al2 * G[zz, xx, 7] * .55; wb += wt * al2 * G[zz, xx, 8] * .55; wt *= 1 - al2
                    o = qf[bq]
                    sg = -1. if dx * o[9] + dy * o[10] + dz * o[11] > 0 else 1.
                    hit[0] = best; hit[1] = br; hit[2] = bg; hit[3] = bb; hit[4] = o[9] * sg; hit[5] = o[10] * sg; hit[6] = o[11] * sg; hit[7] = qi[bq, 4]
                    hit[8] = wr; hit[9] = wg; hit[10] = wb; hit[11] = wt; hit[12] = s
                    if qi[bq, 3] == 0: hit[5] = 1.; hit[4] = 0.; hit[6] = 0.          # unshaded (plants)
                    return 1.0
        if tx <= ty and tx <= tz: t = tx; tx += ax; ix += sx; face = 4 if sx > 0 else 5
        elif ty <= tz: t = ty; ty += ay; iy += sy; face = 0 if sy > 0 else 1
        else: t = tz; tz += az; iz += sz; face = 2 if sz > 0 else 3
        prev_s = s
    if shadow: return tr
    if inwater >= 0:
        zz = min(max(iz, 0), D - 1) >> 2; xx = min(max(ix, 0), W - 1) >> 2
        al2 = 1 - math.exp(-(t - inwater) * 0.16) * 0.72
        wr += wt * al2 * G[zz, xx, 6] * .55; wg += wt * al2 * G[zz, xx, 7] * .55; wb += wt * al2 * G[zz, xx, 8] * .55; wt *= 1 - al2
    hit[0] = -1.; hit[8] = wr; hit[9] = wg; hit[10] = wb; hit[11] = wt
    return 0.0


@njit(inline='always')
def _lsample(L, off, op, a, clip, T, x, y, z):
    """Trilinear light sample over non-solid cells."""
    x -= .5; y -= .5; z -= .5
    ix = int(math.floor(x)); iy = int(math.floor(y)); iz = int(math.floor(z))
    fx = x - ix; fy = y - iy; fz = z - iz
    H, D, W = L.shape[0], L.shape[1], L.shape[2]
    acc0 = 0.; acc1 = 0.; ws = 0.; solid = 0.
    for j in range(8):
        cx = ix + (j & 1); cy = iy + ((j >> 1) & 1); cz = iz + (j >> 2)
        w = (fx if j & 1 else 1 - fx) * (fy if (j >> 1) & 1 else 1 - fy) * (fz if j >> 2 else 1 - fz)
        if w <= 0: continue
        xx = cx - off[0]; yy = cy - off[1]; zz = cz - off[2]
        if xx < 0 or yy < 0 or zz < 0 or xx >= W or yy >= H or zz >= D:
            s = _cell(a, T, clip, cx, cy, cz)
            if op[s] == 3: solid += w; continue
            acc0 += w * 15; ws += w; continue
        s = _cell(a, T, clip, cx, cy, cz)
        if op[s] == 3: solid += w; continue
        acc0 += w * L[yy, zz, xx, 0]; acc1 += w * L[yy, zz, xx, 1]; ws += w
    if ws <= 1e-6: return 0., 0., 1.
    return acc0 / ws, acc1 / ws, solid


@njit(parallel=True, cache=True)
def _render(a, T, clip, G, F, op, L, loff, O, DX, DY, DZ, ortho, sun, sunc, skyc, horc, ambc, blkc, fog, out, nightv):
    n = DX.shape[0]
    for i in prange(n):
        hit = np.zeros(16)
        if ortho: ox, oy, oz = O[i, 0], O[i, 1], O[i, 2]
        else: ox, oy, oz = O[0, 0], O[0, 1], O[0, 2]
        dx, dy, dz = DX[i], DY[i], DZ[i]
        h = _trace(a, T, clip, G, F, ox, oy, oz, dx, dy, dz, 1400., False, hit)
        up = max(0., dy)
        k = (1 - up) ** 4
        sr = skyc[0] * (1 - k) + horc[0] * k; sg = skyc[1] * (1 - k) + horc[1] * k; sb = skyc[2] * (1 - k) + horc[2] * k
        cs = dx * sun[0] + dy * sun[1] + dz * sun[2]
        if cs > .9992 and not ortho: sr, sg, sb = 3., 2.8, 2.3
        elif cs > 0: g_ = cs ** 60 * .35; sr += g_ * sunc[0]; sg += g_ * sunc[1]; sb += g_ * sunc[2]
        if h > 0:
            t = hit[0]
            px = ox + dx * t; py = oy + dy * t; pz = oz + dz * t
            nx, ny, nz = hit[4], hit[5], hit[6]
            sl, bk, sol = _lsample(L, loff, op, a, clip, T, px + nx * .52, py + ny * .52, pz + nz * .52)
            ao = 1 - .62 * min(1., sol * 1.25)
            shade = 1.0 if ny > .7 else .55 if ny < -.7 else (.82 if abs(nz) > abs(nx) else .66)
            nl = nx * sun[0] + ny * sun[1] + nz * sun[2]
            sh = 0.
            if nl > 0 and sun[1] > 0.02:
                h2 = np.zeros(16)
                sh = _trace(a, T, clip, G, F, px + nx * .003, py + ny * .003, pz + nz * .003, sun[0], sun[1], sun[2], 260., True, h2) * nl
            sf = .8 ** (15 - sl); bf = .8 ** (15 - bk) if bk > 0 else 0.
            lr = (ambc[0] * sf * shade + blkc[0] * bf * (.55 + .45 * shade)) * ao + sunc[0] * sh + nightv * ao * shade
            lg = (ambc[1] * sf * shade + blkc[1] * bf * (.55 + .45 * shade)) * ao + sunc[1] * sh + nightv * ao * shade
            lb = (ambc[2] * sf * shade + blkc[2] * bf * (.55 + .45 * shade)) * ao + sunc[2] * sh + nightv * ao * shade
            if hit[7] > 0: lr = max(lr, 1.1); lg = max(lg, 1.05); lb = max(lb, .9)
            if em_table[int(hit[12])] >= 10: lr = max(lr, 1.25); lg = max(lg, 1.15); lb = max(lb, .95)
            r = hit[1] ** 2.2 * lr; g = hit[2] ** 2.2 * lg; b = hit[3] ** 2.2 * lb
            amb = .35 + .65 * (ambc[1] + sunc[1] * .4)
            r = hit[11] * r + hit[8] ** 1.0 * amb * .8; g = hit[11] * g + hit[9] * amb * .8; b = hit[11] * b + hit[10] * amb * .8
            f = 1 - math.exp(-(t * fog) ** 2) if not ortho else 0.
            r = r * (1 - f) + horc[0] * f; g = g * (1 - f) + horc[1] * f; b = b * (1 - f) + horc[2] * f
        else:
            amb = .35 + .65 * ambc[1]
            r = hit[11] * sr + hit[8] * amb; g = hit[11] * sg + hit[9] * amb; b = hit[11] * sb + hit[10] * amb
        if hit[13] > 0:                      # sky reflection on water
            fr = hit[14]
            ry = -dy; kk = (1 - max(0., ry)) ** 4
            r = r * (1 - fr) + fr * (skyc[0] * (1 - kk) + horc[0] * kk); g = g * (1 - fr) + fr * (skyc[1] * (1 - kk) + horc[1] * kk); b = b * (1 - fr) + fr * (skyc[2] * (1 - kk) + horc[2] * kk)
            rs = dx * sun[0] - dy * sun[1] + dz * sun[2]
            if rs > .995 and sun[1] > 0: r += sunc[0] * .8; g += sunc[1] * .8; b += sunc[2] * .8
        out[i, 0] = r; out[i, 1] = g; out[i, 2] = b


em_table = _EM
_PLANTS = bl.ids_where(lambda n, p: n in (
    'short_grass', 'fern', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy',
    'cornflower', 'lily_of_the_valley', 'tall_grass', 'large_fern', 'rose_bush', 'peony', 'lilac', 'sunflower', 'bamboo', 'short_dry_grass', 'tall_dry_grass',
    'open_eyeblossom', 'closed_eyeblossom', 'torchflower', 'wither_rose', 'pitcher_plant', 'dead_bush', 'nether_sprouts', 'warped_roots', 'crimson_roots',
    'hanging_roots', 'mangrove_propagule', 'small_dripleaf', 'pointed_dripstone')).astype(np.uint8)

# ------------------------------------------------------------------ biome colours
BIOME_COLORS = {}      # name -> (grass, foliage, water) hex; filled by world.py


def _lin(c):
    return tuple((((c >> s) & 255) / 255.) for s in (16, 8, 0))


def _grid(w):
    names = w.biome_names
    pal = np.zeros((len(names), 9), np.float64)
    for i, n in enumerate(names):
        g, f, wa = BIOME_COLORS[n]
        pal[i, 0:3] = _lin(g); pal[i, 3:6] = _lin(f); pal[i, 6:9] = [v ** 2.2 for v in _lin(wa)]
    from scipy.ndimage import uniform_filter
    return np.stack([uniform_filter(pal[w.biome][..., i], 2, mode='nearest') for i in range(9)], -1)


def _sun(time):
    """Direction and colours for a game time in ticks (0 sunrise, 6000 noon, 12000 sunset, 18000 midnight)."""
    ang = (time % 24000) / 24000 * 2 * math.pi
    d = np.array([math.cos(ang), math.sin(ang), .25]); d /= np.linalg.norm(d)
    e = d[1]
    day = min(1, max(0, (e + .08) / .35)); low = max(0, 1 - abs(e) / .38) * (1 if e > -.25 else 0)
    sunc = np.array([1.55, 1.42, 1.18]) * day * (1 - low * .25) + np.array([.9, .32, .05]) * low * day
    sky = np.array([.23, .45, .92]) * day + np.array([.012, .018, .05]) * (1 - day) + np.array([.10, .02, .06]) * low
    hor = np.array([.62, .78, .98]) * day * (1 - low * .75) + np.array([1.05, .48, .20]) * low * max(day, .25) + np.array([.03, .04, .09]) * (1 - day)
    amb = np.array([.42, .50, .64]) * day * (1 - .3 * low) + np.array([.05, .065, .12]) * (1 - day) + np.array([.16, .07, .06]) * low * max(day, .3)
    return d, sunc if e > 0.02 else sunc * 0, sky, hor, amb


@contextlib.contextmanager
def _turn(slots=3):
    """Many builders draw at the same time: at most three pictures are computed at once on this machine."""
    fs = [open(os.path.join(bl.ASSETS, f'render{i}.lock'), 'w') for i in range(slots)]; got = None
    while got is None:
        for f in fs:
            try: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); got = f; break
            except OSError: pass
        else: time.sleep(.15)
    try: yield
    finally:
        got.seek(0); msvcrt.locking(got.fileno(), msvcrt.LK_UNLCK, 1)
        for f in fs: f.close()


def _go(*a, **k):
    with _turn(): return _picture(*a, **k)


def _picture(w, O, D, W_, H_, ss, ortho, clip, time, fog, out_path, light_box, exposure, rain):
    a = w.a
    ox, oy, oz = w.X0, w.Y0, w.Z0
    full = np.array([0, 0, 0, a.shape[2] - 1, a.shape[0] - 1, a.shape[1] - 1], np.int64)
    c = full if clip is None else np.array([clip[0] - ox, clip[1] - oy, clip[2] - oz, clip[3] - ox, clip[4] - oy, clip[5] - oz], np.int64)
    lb = np.array(light_box) - np.array([ox, oy, oz, ox, oy, oz])
    x0, y0, z0 = [int(max(0, v)) for v in lb[:3]]
    x1, y1, z1 = int(min(a.shape[2] - 1, lb[3])), int(min(a.shape[0] - 1, lb[4])), int(min(a.shape[1] - 1, lb[5]))
    sub = np.array(a[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1])
    L = np.stack([_flood(sub, _EM, _OP, True), _flood(sub, _EM, _OP, False)], -1)
    sun, sunc, sky, hor, amb = _sun(time)
    if rain: sunc = sunc * 0; g = float(amb.mean()); sky = np.array([.30, .33, .36]) * (g * 2.2); hor = np.array([.40, .43, .45]) * (g * 2.2); amb = np.array([.9, .95, 1.]) * g * 1.15
    out = np.empty((D.shape[0], 3))
    O = np.atleast_2d(np.asarray(O, float)) - np.array([ox, oy, oz])
    _render(a, _tables, c, _grid(w), _PLANTS, _OP, L, np.array([x0, y0, z0]), O, D[:, 0], D[:, 1], D[:, 2], ortho, sun, sunc, sky, hor, amb,
            np.array([1.25, .82, .48]), fog, out, .012)
    img = out.reshape(H_ * ss, W_ * ss, 3).reshape(H_, ss, W_, ss, 3).mean((1, 3)) * exposure
    lum = (img * [.2126, .7152, .0722]).sum(-1, keepdims=True)
    img = 1 - np.exp(-1.25 * (img * .86 + lum * .14))
    img = np.clip(img, 0, 1) ** (1 / 2.2)
    im = Image.fromarray((img * 255 + .5).astype(np.uint8))
    if out_path: im.save(out_path, quality=92) if str(out_path).lower().endswith('jpg') else im.save(out_path)
    return im


def shot(w, out, cam, look=None, yaw=None, pitch=0, fov=70, size=(1280, 720), time=3000, ss=2, clip=None, fog=.0021, light=72, exposure=1.0, rain=False):
    """Perspective picture. `look` is a point, or give yaw/pitch as the game's F3 screen shows them (yaw 0 = south, 90 = west).
    `light`: half-size in blocks of the box around the camera and target where real light levels are computed."""
    cam = np.array(cam, float)
    if look is not None:
        f = np.array(look, float) - cam
    else:
        yr, pr = math.radians(yaw), math.radians(pitch); f = np.array([-math.sin(yr) * math.cos(pr), -math.sin(pr), math.cos(yr) * math.cos(pr)])
    dist = np.linalg.norm(f); f /= dist
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    W_, H_ = size; k = math.tan(math.radians(fov) / 2)
    X, Y = np.meshgrid((np.arange(W_ * ss) + .5) / (W_ * ss) * 2 - 1, 1 - (np.arange(H_ * ss) + .5) / (H_ * ss) * 2)
    D = f + X[..., None] * r * k * W_ / H_ + Y[..., None] * u * k
    D = (D / np.linalg.norm(D, axis=-1, keepdims=True)).reshape(-1, 3)
    m = cam + f * min(dist if look is not None else light * .8, light * 1.2)
    lo, hi = np.minimum(cam, m) - light, np.maximum(cam, m) + light
    return _go(w, cam, D, W_, H_, ss, False, clip, time, fog, out, (*lo, *hi), exposure, rain)


def _ortho(w, out, box, d, up, scale, time, ss, clip, exposure, margin=0, light_pad=16, rain=False):
    x0, y0, z0, x1, y1, z1 = box
    d = np.array(d, float); d /= np.linalg.norm(d); r = np.cross(d, up); r /= np.linalg.norm(r); u = np.cross(r, d)
    P = np.array([[x, y, z] for x in (x0, x1 + 1) for y in (y0, y1 + 1) for z in (z0, z1 + 1)], float)
    pr, pu, pd = P @ r, P @ u, P @ d
    W_, H_ = int((np.ptp(pr) + 2 * margin) * scale), int((np.ptp(pu) + 2 * margin) * scale)
    X, Y = np.meshgrid(pr.min() - margin + (np.arange(W_ * ss) + .5) / (scale * ss), pu.max() + margin - (np.arange(H_ * ss) + .5) / (scale * ss))
    O = (X[..., None] * r + Y[..., None] * u + (pd.min() - 2) * d).reshape(-1, 3)
    D = np.tile(d, (O.shape[0], 1))
    return _go(w, O, D, W_, H_, ss, True, box if clip is None else clip, time, 0, out, (x0 - light_pad, y0 - 4, z0 - light_pad, x1 + light_pad, max(y1 + 8, 130), z1 + light_pad), exposure, rain)


def iso(w, out, box, side='sw', scale=None, time=3000, ss=2, tilt=35, clip=None, exposure=1.0, rain=False):
    """Orthographic view from one of the corners 'sw','se','nw','ne' (where the viewer stands) or sides 'n','s','e','w'."""
    v = {'s': (0, -1), 'n': (0, 1), 'e': (-1, 0), 'w': (1, 0), 'sw': (1, -1), 'se': (-1, -1), 'nw': (1, 1), 'ne': (-1, 1)}[side]
    h = math.hypot(*v); t = math.tan(math.radians(tilt))
    scale = scale or 1300 / max(box[3] - box[0] + box[5] - box[2], 40)
    return _ortho(w, out, box, (v[0] / h, -t, v[1] / h), (0, 1, 0), scale, time, ss, clip, exposure, rain=rain)


def plan(w, out, box, scale=None, time=5000, ss=2, exposure=1.0):
    """Straight down, north up. The top of `box` cuts everything above it away."""
    scale = scale or 1300 / max(box[3] - box[0], box[5] - box[2], 20)
    return _ortho(w, out, box, (0, -1, 0), (0, 0, -1), scale, time, ss, None, exposure)


def section(w, out, box, look='north', scale=None, time=5000, ss=2, exposure=1.0):
    """Straight-on view looking north/south/east/west; the box cuts away what stands in front."""
    d = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}[look]
    scale = scale or 1300 / max(box[3] - box[0], box[5] - box[2], 20)
    return _ortho(w, out, box, d, (0, 1, 0), scale, time, ss, None, exposure)


def sheet(images, out, cols=2, pad=6):
    """Paste several pictures into one contact sheet, to look at them in one go."""
    ims = [Image.open(i) if isinstance(i, (str, bytes)) else i for i in images]
    cw, ch = max(i.width for i in ims), max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    s = Image.new('RGB', (cols * (cw + pad) + pad, rows * (ch + pad) + pad), (24, 24, 24))
    for k, i in enumerate(ims): s.paste(i, (pad + (k % cols) * (cw + pad), pad + (k // cols) * (ch + pad)))
    s.save(out); return s
