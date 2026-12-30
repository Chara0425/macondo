"""The cape the maker of the map wears in the pictures: black cloth with the red heart that belongs to his skin. cape.py <out.png>"""
import sys
import numpy as np
from PIL import Image
HEART = '..rr..rr.. .rrrrrrrr. .rrrrrrrr. ..rrrrrr.. ...rrrr... ....rr....'.split(); FOLD = [.6, -.2, -1, .3, .9, .5, -.6, -1, .1, .7]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def cape():
    r = np.random.default_rng(2); t = np.arange(16)[:, None, None] / 15; b = (rgb('#1f1c27') * (1 - t) + rgb('#131118') * t) * np.ones((1, 10, 1)); b *= 1 + .10 * np.array(FOLD)[None, :, None] * (.4 + .6 * t) + r.uniform(-.03, .03, (16, 10, 1))
    lining = b * .7
    for y, l in enumerate(HEART): b[4 + y, [c == 'r' for c in l]] = rgb('#ff1f1f')
    a = np.zeros((32, 64, 4), np.uint8); a[1:17, 1:11, :3] = b; a[1:17, 12:22, :3] = lining; a[1:17, 0, :3] = lining[:, 0]; a[1:17, 11, :3] = lining[:, 9]; a[0, 1:11, :3] = lining[0]; a[0, 11:21, :3] = lining[15]; a[..., 3] = 255 * a[..., :3].any(-1); return a


if __name__ == '__main__': Image.fromarray(cape()).save(sys.argv[1])
