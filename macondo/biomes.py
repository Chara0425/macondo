"""Colours of the biomes used on the map: vanilla ones from the game files, plus the map's own (see datapack)."""
import json
import os

import numpy as np
from PIL import Image

from . import blocks as bl
from . import render

_D = os.path.join(bl.ASSETS, 'data', 'minecraft', 'worldgen', 'biome')
_cm = {k: np.array(Image.open(os.path.join(bl.ASSETS, 'assets', 'minecraft', 'textures', 'colormap', k + '.png')).convert('RGB')) for k in ('grass', 'foliage')}


def _hex(c): return int(c[1:], 16) if isinstance(c, str) else int(c)


def colors(j):
    t = min(max(j['temperature'], 0), 1); d = min(max(j['downfall'], 0), 1) * t
    px, py = int((1 - t) * 255), int((1 - d) * 255)
    e = j.get('effects', {})
    c = {k: (int(_cm[k][py, px][0]) << 16) | (int(_cm[k][py, px][1]) << 8) | int(_cm[k][py, px][2]) for k in _cm}
    g = _hex(e['grass_color']) if 'grass_color' in e else c['grass']
    f = _hex(e['foliage_color']) if 'foliage_color' in e else c['foliage']
    m = e.get('grass_color_modifier')
    if m == 'swamp': g = 0x6A7039
    if m == 'dark_forest': g = ((g & 0xFEFEFE) + 0x28340A) >> 1
    return g, f, _hex(e.get('water_color', 0x3F76E4))


VANILLA = {}
for _f in os.listdir(_D):
    VANILLA[_f[:-5]] = json.load(open(os.path.join(_D, _f)))
    render.BIOME_COLORS[_f[:-5]] = colors(VANILLA[_f[:-5]])

# the map's own biomes: name -> (grass, foliage, water)
OWN = {}


def own(name, grass, foliage, water):
    OWN['macondo:' + name] = (grass, foliage, water); render.BIOME_COLORS['macondo:' + name] = (grass, foliage, water)
