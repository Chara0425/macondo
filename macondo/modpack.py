"""Writes the mod's shapes and pictures: models.bin (read by macondo.client.mesh.Models) and sheets that go into the game's block atlas."""
import gzip
import io
import json
import os
import re
import shutil
import struct

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

from . import rp, shapes

SHEET, PAD = 2048, 2
SUN = 'house_sun_', 'turks_beam_', 'turks_fleck', 'gal_mist'                    # painted sunshine and mist: left out when OptiFine's shaders bring the real ones
FOAM = 'gyp_w_fall'                                                             # threads on the great waterfall: the same, Macondo Light has its own


def _utf(s): b = s.encode('utf-8'); return struct.pack('>H', len(b)) + b


class Sheets:
    """Packs pictures into square sheets, tallest first within every batch; neighbours keep a rim of their own colour."""
    def __init__(self): self.pages, self.rows = [], []

    def add(self, im):
        h, w = im.shape[0] + 2 * PAD, im.shape[1] + 2 * PAD; best = None
        for r in self.rows:
            if r[3] + w <= SHEET and h <= r[2] and r[2] <= h * 1.35 + 4 and (best is None or r[2] < best[2]): best = r
        if best is None:
            for k, used in enumerate(self.pages):
                if used[1] + h <= SHEET: break
            else: self.pages.append([np.zeros((SHEET, SHEET, 4), np.uint8), 0]); k = len(self.pages) - 1
            best = [k, self.pages[k][1], h, 0]; self.rows.append(best); self.pages[k][1] += h
        k, y, _, x = best; best[3] += w; self.pages[k][0][y:y + h, x:x + w] = np.pad(im, ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); return k, x + PAD, y + PAD


def _rim(c):
    """Clear pixels take the colour of the nearest painted one, and close to it a trace of alpha: OptiFine paints wholly clear ones with the mean of the
    sheet, which shows as brown stitches along every cut edge."""
    a = c[..., 3]; m = a == 0
    if not m.any() or m.all() or ((a > 12) & (a < 243)).mean() > .01: return
    d, i = distance_transform_edt(m, return_indices=True); c[m, :3] = c[i[0], i[1]][m][:, :3]; c[m & (d < 3), 3] = 18


def _thin(t, u):
    """Is what a face shows hardly there, like a painted beam of light?"""
    a = shapes.image(t)[..., 3]; h, w = a.shape; (x0, y0), (x1, y1) = u.min(0), u.max(0); return a[int(y0 * h / 16):int(np.ceil(y1 * h / 16)) or 1, int(x0 * w / 16):int(np.ceil(x1 * w / 16)) or 1].mean() < 64


def worn(folder, ents):
    """The hats on the costume stands are items with a model of their own: their definitions, models and pictures go into the mod as they are in the pack."""
    names = sorted(set(re.findall(r'"?minecraft:item_model"?[^a-z]+macondo:(\w+)', ' '.join(str(e) for e in ents if e['id'] == 'minecraft:armor_stand'))))
    for n in names:
        with open(os.path.join(rp.NS, 'models', 'item', n + '.json'), encoding='utf-8') as f: t = {v.split(':')[1] for v in json.load(f)['textures'].values() if v.startswith('macondo:')}
        for q in (f'items/{n}.json', f'models/item/{n}.json', *(f'textures/{v}.png' for v in t)): o = os.path.join(folder, 'assets', 'macondo', q); os.makedirs(os.path.dirname(o), exist_ok=True); shutil.copy(os.path.join(rp.NS, q), o)
    return names


def write(folder, names):
    """names: the shapes to write (keys of shapes.SHAPES). folder: the mod's resources."""
    out = os.path.join(folder, 'assets', 'macondo'); tdir = os.path.join(out, 'textures', 'sheet'); shutil.rmtree(tdir, ignore_errors=True); os.makedirs(tdir); names = [n for n in dict.fromkeys(names) if shapes.SHAPES[n].n]
    rect, first = {}, {}
    for i, n in enumerate(names):
        s = shapes.SHAPES[n]
        for t, u in zip(s.tex, s.uv):
            r = rect.setdefault(t, [16., 16., 0., 0.]); r[0], r[1] = min(r[0], u[:, 0].min()), min(r[1], u[:, 1].min()); r[2], r[3] = max(r[2], u[:, 0].max()), max(r[3], u[:, 1].max()); first.setdefault(t, i)
    sheets, sprites, where, extra, seen = Sheets(), {}, {}, [], {}
    def sprite(name): return sprites.setdefault(name, len(sprites))
    order = sorted(rect, key=lambda t: (first[t] // 40, -shapes.image(t).shape[0], first[t]))
    for t in order:
        own = t.startswith(('macondo:', 'text:')); im = shapes.image(t); h, w = im.shape[:2]; path = os.path.join(rp.NS, 'textures', t[8:] + '.png') if t.startswith('macondo:') else ''
        if not own:
            if t.startswith('minecraft:block/'): where[t] = (sprite(t), 1 / 16, 0, 1 / 16, 0)
            else: a = 'macondo:mc/' + t[10:]; extra.append({'type': 'minecraft:single', 'resource': t, 'sprite': a}); where[t] = (sprite(a), 1 / 16, 0, 1 / 16, 0)
            continue
        if path and os.path.exists(path + '.mcmeta'):                          # moving pictures stay by themselves
            n = 'moving/' + t.split('/')[-1]; d = os.path.join(out, 'textures', n + '.png'); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(path, d); shutil.copy(path + '.mcmeta', d + '.mcmeta')
            extra.append({'type': 'minecraft:single', 'resource': 'macondo:' + n}); where[t] = (sprite('macondo:' + n), 1 / 16, 0, 1 / 16, 0); continue
        r = rect[t]; x0, y0 = int(np.floor(r[0] * w / 16 + .01)), int(np.floor(r[1] * h / 16 + .01)); x1, y1 = max(x0 + 1, int(np.ceil(r[2] * w / 16 - .01))), max(y0 + 1, int(np.ceil(r[3] * h / 16 - .01))); c = im[max(y0, 0):y1, max(x0, 0):x1].copy(); x0, y0 = max(x0, 0), max(y0, 0)
        c[c[..., 3] < 13, 3] = 0; _rim(c); key = c.tobytes() + bytes(str(c.shape), 'ascii')
        if key not in seen: seen[key] = sheets.add(c)
        k, x, y = seen[key]; where[t] = (sprite(f'macondo:sheet/{k:02d}'), w / 16 / SHEET, (x - x0) / SHEET, h / 16 / SHEET, (y - y0) / SHEET)
    for k, (p, _) in enumerate(sheets.pages): Image.fromarray(p).save(os.path.join(tdir, f'{k:02d}.png'), optimize=False)
    os.makedirs(os.path.join(folder, 'assets', 'minecraft', 'atlases'), exist_ok=True)
    with open(os.path.join(folder, 'assets', 'minecraft', 'atlases', 'blocks.json'), 'w', encoding='utf-8') as f: json.dump({'sources': [{'type': 'minecraft:directory', 'source': 'sheet', 'prefix': 'sheet/'}, *sorted(extra, key=str)]}, f)
    b = io.BytesIO(); b.write(struct.pack('>i', len(sprites))); [b.write(_utf(s)) for s in sprites]; b.write(struct.pack('>i', len(names))); quads = 0
    dt = np.dtype([('s', '>i2'), ('f', 'i1'), ('g', 'i1'), ('t', '>i4'), ('n', '>f4', 3), ('p', '>f4', 12), ('u', '>f4', 8)])
    for n in names:
        s = shapes.SHAPES[n]; q = np.zeros(s.n, dt); m = np.array([where[t] for t in s.tex]); q['s'] = m[:, 0]; q['f'] = np.where(s.shade, 0, 1) | np.where(s.glass, 2, 0) | np.array([4 * bool(n.startswith(FOAM) or g and (n.startswith(SUN) or e > 13 and _thin(t, u))) for g, e, t, u in zip(s.glass, s.emi, s.tex, s.uv)]) | np.array([8 * k if t.startswith('minecraft:') else 0 for k, t in zip(getattr(s, 'kind', np.zeros(s.n, int)), s.tex)]); q['g'] = s.emi; q['t'] = s.tint; q['n'] = s.N; q['p'] = s.P.reshape(s.n, 12)
        u = s.uv.copy(); u[..., 0] = u[..., 0] * m[:, 1:2] + m[:, 2:3]; u[..., 1] = u[..., 1] * m[:, 3:4] + m[:, 4:5]; q['u'] = u.reshape(s.n, 8); b.write(_utf(n)); b.write(struct.pack('>i', s.n)); b.write(q.tobytes()); quads += s.n
    with gzip.GzipFile(os.path.join(out, 'models.bin'), 'wb', 6, mtime=0) as f: f.write(b.getvalue())
    return {'shapes': len(names), 'quads': quads, 'sheets': len(sheets.pages), 'pictures': len(rect), 'sprites': len(sprites), 'models.bin MB': round(os.path.getsize(os.path.join(out, 'models.bin')) / 1e6, 1)}
