"""Nine square pictures for a post: eight scenes of the book with their names and, in the middle, the town with the title.

nine.py <folder with the pictures of film.py still, size=2880x2880> <folder for the nine>
"""
import glob, os, sys
import numpy as np
from PIL import Image
from cut import SERIF, SUN, grade, over, plain
W = 2160; K = W / 3840                                                      # cut.py measures in a picture 3840 wide
NINE = [('ice', '冰块', dict(tint=.6, gain=1.1)), ('galleon', '林子里的西班牙帆船', {}), ('flower', '一夜黄花', {}),
        ('ascension_near', '美人儿蕾梅黛丝，上天去了', {}), ('over', '', dict(gain=1.12, gamma=1.08)), ('train', '黄色的火车', {}),
        ('water_street', '四年十一个月零两天的雨', {}), ('desk', '梅尔基亚德斯的羊皮卷', dict(tint=.6)), ('church', '喝了热巧克力的神甫', {})]
TITLE = [('我用Minecraft', 330, '#FFFFFF', 480), ('复刻了《百年孤独》', 330, '#FFFFFF', 900), ('的马孔多?!', 480, SUN, 1400)]


def main():
    here, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    for i, (key, text, look) in enumerate(NINE, 1):
        p = grade(np.asarray(Image.open(glob.glob(f'{here}/*_{key}*.jpg')[0]).convert('RGB').resize((W, W), Image.LANCZOS)), **look).copy()
        if text: t = plain(text, 175, weight=800, track=16); over(p, t, 170 + t.width / 2 - 88, 3640, 1, K)
        else: [over(p, plain(l, s, f, 900, SERIF, 10), 1920, y, 1, K) for l, s, f, y in TITLE]
        Image.fromarray(p).save(f"{out}/{i}_{text.split('，')[0] or '标题'}.jpg", quality=95, subsampling=0)


if __name__ == '__main__': main()
