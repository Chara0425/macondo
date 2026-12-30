"""The quiet one, a minute: the town rises out of the bare river bank, one goes west through its hundred years into the rain, and a wind takes it back. The old pianola plays."""
import numpy as np
from cut import *
from cut import Shot as S, Caption as C
from edit_book import LAMP
soft = dict(contrast=1.05)
GROWN, RAIN = 780, 780 + 1500; ROOMS = RAIN; TREE = ROOMS + 3 * 100 + 168; WIND = TREE + 2 * 160; GONE = WIND + 440; END = GONE + 260; STILL = WIND + 253
shots = [S(0, GROWN, 'grow_slow', punch=0, look=soft), S(GROWN, RAIN, 'walk_slow', punch=0, look=soft)] + [S(ROOMS + 100 * i, ROOMS + 100 * (i + 1), n, punch=0, look=soft) for i, n in enumerate(('water_street_l', 'drowned_pianola_l', 'horse_l'))] \
    + [S(ROOMS + 300, TREE, 'desk_slow', punch=0, look=LAMP['desk_slow']), S(TREE, TREE + 160, 'end_face_l', punch=0, look=LAMP['end_face_l']), S(TREE + 160, WIND, 'ants_l', punch=0, look=LAMP['ants_l']), S(WIND, GONE, 'gust', punch=0, look=soft)]
line = lambda a, b, t, x=1920: C(a, b, t, 160, (x, 1840), rise, quiet=True, track=14)
captions = [line(20, 170, '一开始，这里什么也没有。', 1400), line(420, 640, '后来有了一座镇子。', 1400), line(GROWN + 160, GROWN + 330, '有人来这里躲一个鬼。'), line(GROWN + 420, GROWN + 590, '有人起义三十二次，次次都输。'), line(GROWN + 690, GROWN + 850, '有人抓着床单，上天去了。'), line(GROWN + 885, GROWN + 1060, '火车带来了香蕉公司。'),
            line(RAIN - 140, RAIN - 8, '香蕉公司带来了雨。'), line(ROOMS + 30, ROOMS + 270, '雨下了四年十一个月零两天。'), line(ROOMS + 316, TREE - 12, '这些事，早就有人写好了。'), line(TREE + 20, TREE + 150, '家里的头一个，拴在树上。'), line(TREE + 176, WIND - 10, '最后一个，归了蚂蚁。'), line(WIND + 60, WIND + 260, '然后来了一阵风。', 1400)]


def veil(pic, n, k):
    """Out of the black at the start, short dips between the parts, dark after the wind and then the name."""
    a = min(1, n / 50)
    for c in (GROWN, RAIN, ROOMS + 100, ROOMS + 200, ROOMS + 300, TREE, TREE + 160, WIND): a = min(a, abs(n - c + .5) / 9)
    if a < 1: pic[...] = (pic * max(a, 0)).astype(np.uint8)
    if n >= GONE - 90: t = min(1, (n - GONE + 90) / 90) ** 1.5; pic[...] = (pic * (1 - t)).astype(np.uint8)
    if n >= GONE: t = n - GONE; f = min(1, max(0, t - 30) / 30, max(0, END - n) / 40); pic[...] = 0; over(pic, plain('马孔多', 430, face=SERIF, weight=900, track=80), 1920, 960, 1, k, f); over(pic, plain('《百年孤独》 × Minecraft', 100, fill='#CFC2A6', track=12), 1920, 1330, 1, k, f)
veils = [veil]


def music():
    import sound as s
    w, r, z, v = s.town('event/pianola_waltz'), s.town('place/river'), s.town('place/rain_zinc'), s.town('event/wind_final'); n = round(END / 60 * s.SR); y = np.zeros((2, n + s.SR))
    def put(x, at, level, a=.5, b=.5): x = s.faded(x, a, b) * s.db(level); i = round(at / 60 * s.SR); e = min(y.shape[1], i + x.size); y[:, i:e] += x[:e - i]
    put(np.resize(r, int(16 * s.SR)), 0, -6, 1.5, 6); put(w[:int((WIND - 150) / 60 * s.SR) - int(.55 * s.SR)], 150, -2, .05, 3.5); put(np.resize(z, int(16 * s.SR)), RAIN - 330, -7, 4, 3); put(v[-int((STILL - WIND + 150) / 60 * s.SR):], WIND - 150, -7, 2.5, .02); put(np.resize(r, int((END - STILL) / 60 * s.SR)), STILL, -8, .5, 2.5); return y


def noises(): return []
