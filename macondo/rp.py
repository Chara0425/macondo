"""Writes the map's own resource pack (namespace macondo) and shows its models without starting the game.

    import macondo.rp as rp
    rp.texture('item/brass', array_or_image)                    # RGBA uint8, square, or a vertical strip with frames=
    rp.model('telescope', elements, {'brass': 'item/brass'})    # elements as in the game's model JSON, texture refs '#brass'
    rp.preview(['telescope', 'alembic'], 'sheet.png')
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from . import models
from .paths import PACK

NS = os.path.join(PACK, 'assets', 'macondo')


def _w(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, separators=(',', ':'))


def texture(name, img, frametime=None, interpolate=False):
    """Save textures/<name>.png. With frametime (ticks) the image is a vertical strip of square animation frames."""
    p = os.path.join(NS, 'textures', name + '.png'); os.makedirs(os.path.dirname(p), exist_ok=True)
    im = img if isinstance(img, Image.Image) else Image.fromarray(np.asarray(img, np.uint8))
    im.convert('RGBA').save(p)
    if frametime: _w(p + '.mcmeta', {'animation': {'frametime': frametime, 'interpolate': interpolate}})
    elif os.path.exists(p + '.mcmeta'): os.remove(p + '.mcmeta')


def model(name, elements, textures, display=None):
    """Item model + item definition. Coordinates are pixels, -16..32 allowed (3 blocks), centre 8,8,8.
    textures: {'key': 'item/brass'} (own) or 'minecraft:block/gold_block'. Item textures must live under item/ or block/."""
    t = {k: (v if ':' in v else 'macondo:' + v) for k, v in textures.items()}
    t.setdefault('particle', next(iter(t.values())))
    m = {'textures': t, 'elements': elements, 'display': display or {'fixed': {'scale': [1, 1, 1]}}}
    for e in elements:
        for c in list(e['from']) + list(e['to']):
            if not -16 <= c <= 32: raise ValueError(f'{name}: coordinate {c} outside -16..32')
    _w(os.path.join(NS, 'models', 'item', name + '.json'), m)
    _w(os.path.join(NS, 'items', name + '.json'), {'model': {'type': 'minecraft:model', 'model': f'macondo:item/{name}'}})


def box(a, b, tex, faces='down up north south west east', rot=None, uv=None, light=None, shade=None):
    """One element. tex: '#key' or {face: '#key'}. rot: (axis, angle, origin). uv: {face: [u0, v0, u1, v1]} in 0..16."""
    e = {'from': list(a), 'to': list(b), 'faces': {}}
    for f in faces.split():
        e['faces'][f] = {'texture': tex[f] if isinstance(tex, dict) else tex}
        e['faces'][f]['uv'] = list(uv[f]) if uv and f in uv else _uv(f, a, b)
    if rot: e['rotation'] = {'axis': rot[0], 'angle': rot[1], 'origin': list(rot[2])}
    if light: e['light_emission'] = light
    if shade is not None: e['shade'] = shade
    return e


def _uv(f, a, b):
    d = [q - p for p, q in zip(a, b)]
    w, h = {'up': (d[0], d[2]), 'down': (d[0], d[2]), 'north': (d[0], d[1]), 'south': (d[0], d[1]), 'west': (d[2], d[1]), 'east': (d[2], d[1])}[f]
    return [0, 0, min(16, max(w, .5)), min(16, max(h, .5))]


# ------------------------------------------------------------------ preview
class _T:
    def __init__(self): self.im, self.wh, self.ids = [], [], {}

    def get(self, ref):
        if ref in self.ids: return self.ids[ref]
        ns, n = ref.split(':') if ':' in ref else ('minecraft', ref)
        p = os.path.join(NS if ns == 'macondo' else models.A, 'textures', n + '.png')
        if not os.path.exists(p): raise FileNotFoundError(f'texture {ref} -> {p}')
        a = np.array(Image.open(p).convert('RGBA'))
        if a.shape[0] > a.shape[1]: a = a[:a.shape[1]]
        self.ids[ref] = len(self.im); self.im.append(a); self.wh.append((a.shape[1], a.shape[0])); return self.ids[ref]


def view(name, size=256, yaw=35, tilt=25, span=None):
    """Picture of one model (yaw 0 = seen from the south)."""
    m = json.load(open(os.path.join(NS, 'models', 'item', name + '.json'), encoding='utf-8')); T = _T()
    q = models.quads_of(m['elements'], m['textures'], T)
    P = np.array([o + s * u + t * v for (o, u, v, *_r) in q for s in (0, 1) for t in (0, 1)])
    c = (P.min(0) + P.max(0)) / 2; span = span or np.linalg.norm(P.max(0) - P.min(0)) * 1.02
    ya, ti = math.radians(yaw), math.radians(tilt)
    d = np.array([-math.sin(ya) * math.cos(ti), -math.sin(ti), -math.cos(ya) * math.cos(ti)]); r = np.cross(d, [0, 1, 0]); r /= np.linalg.norm(r); up = np.cross(r, d)
    g = (np.arange(size) + .5) / size - .5
    O = c + g[None, :, None] * span * r - g[:, None, None] * span * up - d * 10
    img = np.tile(np.array([205, 212, 220.]), (size, size, 1))
    layers = []
    for (o, u, v, n, uv0, uu, vv, t, *_r) in q:
        dn = d @ n
        if abs(dn) < 1e-6: continue
        th = ((o - O) @ n) / dn; h = O + th[..., None] * d - o
        s, tt = h @ u / max(u @ u, 1e-9), h @ v / max(v @ v, 1e-9)
        ok = (s >= 0) & (s <= 1) & (tt >= 0) & (tt <= 1)
        a = T.im[t]; H, W = a.shape[:2]
        k = W / T.wh[t][0]
        px = np.clip(uv0[0] + s * uu[0] + tt * vv[0], 0, W - 1e-3).astype(int); py = np.clip(uv0[1] + s * uu[1] + tt * vv[1], 0, H - 1e-3).astype(int)
        col = a[py, px].astype(float); ok &= col[..., 3] > 25
        sh = 1.0 if abs(n[1]) > .7 and dn * n[1] <= 0 and n[1] > 0 else .8 if abs(n[2]) > .7 else .65 if abs(n[0]) > .7 else .72
        layers.append((np.where(ok, th, 1e9), col[..., :3] * sh, col[..., 3:] / 255))
    if layers:
        D = np.stack([l[0] for l in layers])          # blend the six nearest layers, far to near
        srt = np.sort(D, 0)[:6][::-1]; ord6 = np.argsort(D, 0)[:6][::-1]
        C = np.stack([l[1] for l in layers]); A_ = np.stack([l[2] for l in layers])
        yy, xx = np.mgrid[0:size, 0:size]
        for j in range(ord6.shape[0]):
            hit = (srt[j] < 1e8)[..., None]; al = A_[ord6[j], yy, xx] * hit; img = img * (1 - al) + C[ord6[j], yy, xx] * al
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def preview(names, out, size=230, cols=6, yaw=35, tilt=25):
    rows = (len(names) + cols - 1) // cols
    s = Image.new('RGB', (cols * size, rows * (size + 14)), (30, 30, 30)); dr = ImageDraw.Draw(s)
    for i, n in enumerate(names):
        x, y = i % cols * size, i // cols * (size + 14)
        s.paste(view(n, size - 4, yaw, tilt), (x + 2, y + 2)); dr.text((x + 4, y + size), n, fill=(255, 255, 255))
    s.save(out)
