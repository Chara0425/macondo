"""The two covers for Bilibili: the galleon in the wood, he stands before it, the title low on the left.

cover.py shots <file.json> [wide|square]                 what film.py still has to photograph (3840x2160 or 2880x2160)
cover.py put <wide.jpg> <4 to 3.jpg> <folder>            sets the title and writes both, 1920x1080 and 1440x1080
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageColor, ImageFilter
from cut import CREAM, GOLD, grade, over, row
from takes import SHIP, behind
VIEW = dict(wide=(176, -6, 70, .64, .40, 9, 16 / 9), square=(175, -6, 72, .70, .40, 9, 4 / 3))


def shots(name, which): y, p, f, sx, sy, d, a = VIEW[which]; json.dump([dict(id=which, frames=1, path=[behind(SHIP, y, p, f, sx, sy, d, a)], fov=f, hour=2600, rain=0, reach=8, me=SHIP)], open(name, 'w'))


def cover(name, x, y, size, small, wide):
    """x, y: the upper left corner of the title in a picture 2160 high. The place for the clock and the clicks at the lower edge stays free."""
    p = np.asarray(Image.open(name).convert('RGB').filter(ImageFilter.UnsharpMask(3, 50, 2))); p = grade(p, gain=1.10, gamma=1.06, contrast=1.08, colour=1.12); h, w = p.shape[:2]; v, u = np.mgrid[0:h, 0:w].astype(np.float32); g = np.exp(-np.clip(np.abs(u - x - wide * .45) / (wide * .72), 0, 9) ** 2.4 - ((v - y - size * .85) / (size * 1.25)) ** 2) * .60; p = (p * (1 - g)[..., None]).astype(np.uint8)
    p[round(y + small * .16):round(y + small * 1.62 + size * 1.0), x:x + 12] = ImageColor.getrgb(GOLD)
    a, b = row('我用 Minecraft 复刻了', small, 700, round(small * .08), CREAM), row('《百年孤独》', size, 900, 0, '#FFF3C4', low='#F0A628'); over(p, a, x + 84 + a.width / 2 - small, y + small * .56, 1, 1); over(p, b, x + 84 + b.width / 2 - size, y + small * 1.62 + size * .50, 1, 1); return Image.fromarray(p)


def main():
    if sys.argv[1] == 'shots': return shots(*sys.argv[2:4])
    a, b, out = sys.argv[2:5]; cover(a, 190, 1150, 456, 190, 2500).resize((1920, 1080), Image.LANCZOS).save(os.path.join(out, '封面_16比9.jpg'), quality=95, subsampling=0); cover(b, 150, 1230, 372, 156, 2000).resize((1440, 1080), Image.LANCZOS).save(os.path.join(out, '封面_4比3.jpg'), quality=95, subsampling=0)


if __name__ == '__main__': main()
