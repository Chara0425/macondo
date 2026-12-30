"""Small bright petals for the rain of yellow flowers (the particle macondo:petal)."""
import numpy as np

from . import rp

SHAPES = ['.XX.....|XXXX....|XXXX....|.XXX....|..X.....', '..X.....|.XXX....|XXXXX...|.XXX....', 'XX......|XXX.....|.XXX....|..XX....', '.XXX....|XXXXX...|.XXX....|..X.....']


def build():
    for i, s in enumerate(SHAPES):
        a = np.zeros((8, 8, 4), np.uint8)
        for y, row in enumerate(s.split('|')):
            for x, c in enumerate(row):
                if c == 'X': v = 255 - 22 * ((x + 2 * y + i) % 3); a[y + 1, x + 1] = (v, v, v, 255)
        rp.texture(f'particle/petal_{i}', a)
