"""The travelling player's parchment: a small flat picture for the hot bar and the hand (the big bundle on Melquíades' table is another model)."""
import os

import numpy as np

from . import rp


def build():
    n = 32; im = np.zeros((n, n, 4), np.uint8); r = np.random.default_rng(28)
    def px(x, y, c):
        if 0 <= x < n and 0 <= y < n: im[y, x] = (*(int(c[i:i + 2], 16) for i in (0, 2, 4)), 255)
    for y in range(6, 27):                                               # the open sheet, leaning a little
        d = (26 - y) // 5
        for x in range(5 + d, 23 + d): px(x, y, 'e9d3a0' if r.random() < .82 else 'dfc58c')
        px(5 + d, y, 'c9a868'); px(22 + d, y, 'c9a868')
    for y0, d in ((3, 5), (25, 0)):                                      # rolls at both ends: light above, shadow below
        for y, c in zip(range(y0, y0 + 5), ('f6e6bd', 'f0dbab', 'e2c78d', 'c8a563', '9c7a42')):
            for x in range(3 + d, 25 + d): px(x, y, c)
        for y in range(y0, y0 + 5):
            for x in (2 + d, 25 + d): px(x, y, '7a5a2c')
        px(2 + d, y0 + 2, '3f2b12'); px(25 + d, y0 + 2, '3f2b12')
    for k, y in enumerate((10, 13, 16, 19, 22)):                         # lines hanging from a bar, as Sanskrit is written
        d = (26 - y) // 5; x = 8 + d
        while x < 20 + d:
            w = int(r.integers(2, 5))
            for q in range(w):
                if x + q < 20 + d: px(x + q, y, '4a3014'); r.random() < .55 and px(x + q, y + 1, '7b5a2e')
            x += w + 1
    for y in range(25, 30): px(13, y, 'b3282d'); px(14, y, '8a1c22')      # red ribbon round the lower roll
    px(15, 29, 'b3282d'); px(16, 30, 'b3282d'); px(12, 30, '8a1c22')
    a = im[..., 3] > 0; o = np.zeros_like(a)                             # dark outline
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): o |= np.roll(a, (dy, dx), (0, 1))
    im[o & ~a] = (58, 40, 18, 255)
    rp.texture('item/travel_scroll', im); rp._w(os.path.join(rp.NS, 'models', 'item', 'travel_scroll.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'macondo:item/travel_scroll'},
           'display': {'firstperson_righthand': {'rotation': [0, -90, 20], 'translation': [1.13, 2.2, 1.13], 'scale': [.42, .42, .42]}, 'thirdperson_righthand': {'rotation': [0, 0, 0], 'translation': [0, 3, 1], 'scale': [.45, .45, .45]}}})
    rp._w(os.path.join(rp.NS, 'items', 'travel_scroll.json'), {'model': {'type': 'minecraft:model', 'model': 'macondo:item/travel_scroll'}})
