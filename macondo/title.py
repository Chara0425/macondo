"""What stands on the title screen: the words under the logo, the veil over the town, the yellow lines (splashes.txt). The six pictures of the town itself are kept with the mod (mod/src/main/resources)."""
import os
import shutil

import numpy as np
from PIL import Image

from . import shapes


def _words(text, scale=3, gap=2):
    """Letters of the game's own font, cut out of brass: light from above, a dark rim and a shadow below."""
    g = [shapes._glyph(c)[0] for c in text]; H = max(len(q) for q in g); a = np.concatenate([np.pad(q, ((H - len(q), 0), (0, gap))) for q in g], 1); a = np.pad(a, ((1, 3), (1, 1))).repeat(scale, 0).repeat(scale, 1); h, w = a.shape
    grow = lambda m, r: np.any([np.roll(m, (dy, dx), (0, 1)) for dy in range(-r, r + 1) for dx in range(-r, r + 1)], 0)
    rim = grow(a, scale); im = np.zeros((h, w, 4)); shade = np.roll(rim, scale, 0) | rim; im[shade] = (24, 12, 6, 255); im[rim] = (58, 32, 14, 255)
    y = np.linspace(0, 1, h)[:, None, None]; face = np.array([255, 226, 120.]) * (1 - y) + np.array([214, 140, 40.]) * y; im[..., :3] = np.where(a[..., None], face, im[..., :3])
    top = a & ~np.roll(a, 1, 0); low = a & ~np.roll(a, -1, 0); im[top, :3] = (255, 246, 196); im[low, :3] = (150, 88, 22); return im


def build(res):
    d = os.path.join(res, 'assets', 'macondo', 'textures', 'gui', 'title'); os.makedirs(d, exist_ok=True); 
    for name, text, scale in (('edition', '马孔多版', 3), ('edition_en', 'MACONDO  EDITION', 2), ('edition_es', 'EDICIÓN  MACONDO', 2)): im = np.zeros((64, 512, 4)); a = _words(text, scale); h, w = a.shape[:2]; h = min(h, 56); im[:h, 256 - w // 2:256 - w // 2 + w] = a[:h]; Image.fromarray(im.astype(np.uint8)).save(os.path.join(d, name + '.png'))
    y = np.linspace(-1, 1, 128); v = np.zeros((128, 16, 4)); v[..., :3] = (22, 12, 6); v[..., 3] = (24 + 96 * np.abs(y) ** 2.2)[:, None]; Image.fromarray(v.astype(np.uint8)).save(os.path.join(d, 'veil.png'))
    t = os.path.join(res, 'assets', 'macondo', 'texts'); os.makedirs(t, exist_ok=True); shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'splashes.txt'), t)
