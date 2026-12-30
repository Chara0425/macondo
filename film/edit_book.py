"""The film, 79 s to the 30 bars of score.py: four great pictures on the first four beats, then a hand touches the ice, the town rises out of a meadow, one flight goes through it, then the scenes everybody knows from the book, each with its name, and the wind at the end. One beat is 36 frames, a bar 144."""
import numpy as np
from cut import *
from cut import Shot as S
B = lambda bar, beat=1.: round((bar - 1) * BAR + (beat - 1) * BEAT)
HAND = 238; WIND = B(30); GONE = B(32) + 80; END = B(32) + 296; STILL = WIND + 212
shots, captions = [], []
LAMP = dict(kitchen_l=dict(tint=.6, gamma=1.12), goldsmith_l=dict(tint=.6, gain=1.1), fernanda_room_l=dict(gain=1.3, gamma=1.1), desk_slow=dict(tint=.6), end_face_l=dict(tint=.7, colour=.9), ants_l=dict(tint=.2, gain=1.25), night=dict(gamma=1.2))        # rooms by lamplight


def name(a, b, text, spanish, **k): captions.append(Name(a, b, text, spanish, **k))


def one(at, frames, take, text='', spanish='', side='l', deep=.55, **k):
    """A shot with its name; gives back where the next one begins."""
    shots.append(S(at, at + frames, take, **{'punch': 0, 'flash': .12, 'look': LAMP.get(take, {}), **k})); text and name(at + 4, at + frames - 2, text, spanish, side=side, deep=deep); return at + frames


class Head:
    """The title over the first four pictures, high on the left; it is there at once and fades."""
    start, end, text = 0, 186, 'title'

    def draw(self, pic, n, k):
        if n >= self.end: return
        f = min(1, (self.end - n) / 14); shade(pic, 'l', -1300, .62 * f, 3400); over(pic, rule(486, 7), 239, 216 + 243, 1, k, f)
        for text, size, weight, track, y, look in (('我用 Minecraft 复刻了', 158, 600, 16, 292, {}), ('《百年孤独》里的马孔多小镇?!', 236, 900, 4, 566, dict(fill='#FFECAE', low='#F2B233'))): im = row(text, size, weight, track, **look); over(pic, im, 304 + im.width / 2 - size, y, 1, k, f)


# ---------------------------------------------------------------- the ice, and what comes out of it
captions.append(Head())
shots += [S(36 * i, 36 * i + 36, n, skip=k, flash=.35 if i else 0) for i, (n, k) in enumerate((('galleon', 104), ('carpet', 40), ('ascension_near', 20), ('train', 124)))]
shots += [S(B(2), B(3), 'touch', skip=B(2), punch=0, look=dict(tint=.6, gain=1.1)), S(B(3), B(6) - 18, 'grow_c', punch=0)]; name(B(3) + 268, B(6) - 22, '马孔多', 'Macondo')

# ---------------------------------------------------------------- one flight: river, village, street, house, tree, roofs, church
shots.append(S(B(6), B(11), 'through', punch=0, flash=.45))
for a, b, *t in ((16, 124, '河边的村子', 'El pueblo junto al río'), (138, 222, '一夜黄花', 'Lluvia de flores amarillas'), (230, 293, '布恩迪亚家', 'La casa de los Buendía'), (297, 365, '秋海棠长廊', 'El corredor de las begonias'), (380, 500, '老栗树', 'El viejo castaño'), (600, 712, '教堂', 'La iglesia')): name(B(6) + a, B(6) + b, *t)
e = one(B(11), 288, 'blood', '流过全镇的血', 'El hilo de sangre', flash=.3); e = one(e, 144, 'camp', '吉卜赛人的营地', 'El campamento de los gitanos', flash=.3)

# ---------------------------------------------------------------- rooms and faces, two beats each, a bar for the parchments
for n, f, t, s, k in (('cow_l', 72, '失眠症：这是奶牛', 'La peste del insomnio', dict(deep=.68)), ('kitchen_l', 72, '乌尔苏拉的厨房', 'La cocina de Úrsula', {}), ('goldsmith_l', 72, '上校的小金鱼', 'Los pescaditos de oro del coronel', dict(side='r')), ('contest', 72, '大胃王比赛', 'El duelo con la Elefanta', dict(side='r', deep=.62)), ('plaza_low', 72, '热巧克力神甫', 'El cura del chocolate', dict(side='r', deep=.68)), ('carpet', 72, '飞毯', 'La estera voladora', dict(speed=2)), ('desk_slow', 144, '梅尔基亚德斯的羊皮卷', 'Los pergaminos de Melquíades', {})): e = one(e, f, n, t, s, **k)

# ---------------------------------------------------------------- the railway, the company, the rain
shots += [S(e, B(21), 'west', punch=0), S(B(21), B(21) + 72, 'water_street_l', punch=0, flash=.12), S(B(21) + 72, B(22) - 18, 'drowned_pianola_l', punch=0, flash=.12)]; name(e + 92, e + 178, '铁路修到了马孔多', 'Llega el ferrocarril'); name(e + 184, e + 330, '香蕉公司来了', 'Llega la compañía bananera'); name(B(21) + 4, B(22) - 2, '然后下了四年十一个月零两天的雨', 'Cuatro años, once meses y dos días de lluvia')

# ---------------------------------------------------------------- he runs, another place on every beat, up to the ship; then what cannot be, and was
e = B(22)
for i, n in enumerate(('bridge', 'flowers', 'roof', 'avenue', 'planks', 'sea')): e = one(e, 36, 'run_' + n, flash=.3 if i else .45)
SHIP = e; e = one(e, 144, 'galleon', flash=.3); name(SHIP + 44, e - 2, '林子里的西班牙帆船', 'El galeón español en la selva')
e = one(e, 72, 'ascension_near'); one(e, 72, 'ascension', flash=.05); name(e - 66, e + 70, '美人儿蕾梅黛丝，上天去了', 'Remedios, la bella, sube al cielo', side='r', deep=.68); e += 72
TRAIN = e; e = one(e, 144, 'train', '黄色的火车', 'El tren amarillo', skip=72, flash=.3); e = one(e, 72, 'butterflies', '黄蝴蝶', 'Mariposas amarillas'); e = one(e, 144, 'night', '没有灯的火车', 'El tren sin luces', skip=40)

# ---------------------------------------------------------------- the first of the line, the last of the line, the wind
one(B(28), 144, 'end_face_l', '家族的第一个人，绑在树上', 'El primero, atado a un árbol', flash=.4); one(B(29), 144, 'ants_l', '最后一个人，喂了蚂蚁', 'El último, para las hormigas', flash=.05)
shots.append(S(WIND, GONE, 'gust', punch=0, skip=38)); name(WIND + 14, WIND + 150, '然后来了一阵飓风', 'Y después, el huracán')


def veil(pic, n, k):
    """White when the hand is at the ice, dark when the wind has been, then the name."""
    if HAND + 5 <= n < B(3) + 26: a = max(((n - HAND - 5) / (B(3) - HAND - 5)) ** 1.5, .45 * np.exp(-(n - HAND - 5) / 9)) if n < B(3) else (1 - (n - B(3)) / 26) ** 1.5; pic[...] = (pic * (1 - a) + 255 * a).astype(np.uint8)
    if B(29) - 8 < n < B(29) + 8 or B(30) - 8 < n < B(30) + 8: a = min(abs(n - B(29) + .5), abs(n - B(30) + .5)) / 8; pic[...] = (pic * min(1, a)).astype(np.uint8)
    if n >= GONE - 30: t = min(1, (n - GONE + 30) / 30) ** 1.5; pic[...] = (pic * (1 - t)).astype(np.uint8)
    if n >= GONE: t = n - GONE; f = min(1, max(0, t - 16) / 26, max(0, END - n) / 24); pic[...] = 0; over(pic, row('马孔多', 400, 700, 150), 1920, 890, 1, k, f); X, X1, Y, Y1 = (round(v * k) for v in (1920 - 210, 1920 + 210, 1222, 1227)); pic[Y:max(Y1, Y + 1), X:X1] = np.array(ImageColor.getrgb(GOLD)) * f; over(pic, row('《百年孤独》 × Minecraft', 96, 500, 14, STRAW), 1920, 1360, 1, k, f)
veils = [veil]


def music():
    """A bar of blows, then the quiet waltz of bar 18 while he walks up to the ice; from bar 3 on it is as it was written, and the wind takes the end. It stops at once when there is no town left; then only the river is heard."""
    import sound as s
    a, b = np.concatenate([s.faded(s.score(0, 2.4), .002, .05), s.faded(s.score(40.8, 43.2), .02, .02)], 1), s.score(4.8, 72.); y = np.concatenate([a, b, np.zeros((2, round((END - B(31)) / 60 * s.SR)))], 1); w = s.town('event/wind_final'); n = round((STILL - WIND + 40) / 60 * s.SR); w = s.faded(w[-n:], 1.6, .02) * s.db(-7); at = round((WIND - 40) / 60 * s.SR); y[:, at:at + w.size] += w; r = s.town('place/river'); n = round((END - STILL) / 60 * s.SR); at = round(STILL / 60 * s.SR); r = s.faded(np.resize(r, n), .5, 1.6) * s.db(-9); y[:, at:at + n] += r[:y.shape[1] - at]; return y


def noises():
    import sound as s
    w = s.whoosh(.35, .85, 5)
    return [(HAND + 40 - 27, s.whoosh(.6, .75, 3), -13, 0), (B(6) - 4, w, -16, 0), (B(11) - 8, s.whoosh(.5), -20, -.4), (B(14) - 8, s.whoosh(.5), -20, .4), (B(22) - 4, s.whoosh(.35, .85, 7), -16, 0), (SHIP + 18, s.whoosh(.3, .8, 9), -15, 0), (TRAIN, s.town('event/train_whistle')[:int(1.1 * 48000)], -17, .2)]
