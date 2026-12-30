"""The rooms of the Buendia house, one function each.  A room: floor, walls (painted by the kit), light, furniture, things on it, a trace, a story."""
import math

import numpy as np

from . import furn as F
from . import people, props_a, props_b
from . import zone_house_ceilings as ceil
from . import zone_house_kit as K
from . import zone_house_props as H
from . import zone_house_props2                                    # registers its models with H
from . import zone_house_art as art
from .blocks import S
from .zone_house_kit import HAND, ITALIC, SLAB, SLABB, TIMES
from .zone_house import ROOM, Y, G

ROOMS = {}
A_, B_ = ceil.hung(props_a.put), ceil.hung(props_b.put)


def room(fn): ROOMS[fn.__name__] = fn; return fn


def light(w, *cells, level=9):
    """Invisible light in air cells: helps a visible lamp or window to fill the room."""
    for x, y, z in cells:
        if w.is_air(x, y, z): w.set(x, y, z, S('light', level=min(15, level + 2)))


DAMASK = ['....x....', '...xyx...', '..xy.yx..', '.xy.x.yx.', 'xy.xxx.yx', '.xy.x.yx.', '..xy.yx..', '...xyx...', '....x....', '....x....', '..x.x.x..', '...xxx...', '....x....']
VINE = ['..x.......', '.xyx...z..', '..x...zxz.', '...x...z..', '....xx....', '......x...', '.......xx.']


AZULEJO = ['bb......', 'b...bb..', '...b..b.', '..b.yy..', '.b.y..bb', '.b.y.bbb', '..b.bbyy', '....bbyy']
CEMENT_A = ['tt......', 'ttt..o..', '.ttt....', '..ttt.oo', '...ttttt', '.o..ttcc', '...ottcc', '...o.tcc']
CEMENT_B = ['r..rrr..', '..r...r.', '.r.oo..r', 'r.oooo.r', 'r.oooo.r', 'r..oo.r.', '.r...r..', '..rrr..b']
KEY = ['xxxxxxxxxxxx', 'x..........x', 'x.xxxxxxxx.x', 'x.x......x.x', 'x.x.xxxx.x.x', 'x.x.x..x.x.x', '....x..x....']
LEAFY = ['............', '..x....x....', '.xx.o.xx....', '..xxoxx...o.', '...xox...ooo', '....x.....o.', 'xxxxxxxxxxxx', '..........x.']
GRAPES = ['..l.....l.......', '.lll...lll......', 'gggggggggggggggg', '..v..l....v..l..', '.vvv.ll..vvv.ll.', '.vvv....l.vv....', '..v.......v.....']


@room
def zaguan(w):
    x0, z0, x1, z1, h = ROOM['zaguan']
    K.floor(w, 'zaguan', x0, z0, x1, z1 + 1, K.bricks('b4613c', '8a4228', 'cbb59a', 8, 4, True), K.strip(['d', '.', 'w', 'w', '.', 'd', '.', '.'], {'d': '5a4a42', 'w': 'e8e0cc'}, 'c9b79a'), 8, '5a4a42', base='polished_granite', worn=[(62, -14), (62, -12), (63, -10)])
    K.skins(w, 'zaguan', x0, z0, x1, z1, K.Look('f2eee4', K.tilework(AZULEJO, {'b': '2f5aa8', 'y': 'e0a83a'}, 'eef0ea'), 24, K.paper(LEAFY, {'x': '4a7a5a', 'o': 'b8483a'}, 'f2eee4', 12, 10, False), 10, rail='2f5aa8', skirt='5a4a42', cornice='e6dcc8', casing='4a2c1c', bead='2f5aa8'), h=h)
    H.put(w, 62.99, Y + h, -12, 'farol', on='ceiling'); light(w, (62, 74, -12), level=15); light(w, (62, 74, -15), (63, 74, -10), level=10)
    H.put(w, 61.5, Y, -14, 'hallstand', -90)
    with K.melted(w, 'zaguan'): F.bench(w, 61, Y, -11, 'east', 3, 'waiting')
    K.sheet(w, 'tag_house', 61.02, 72.7, -11, 1.5, 1.0, _board('进门请脱帽\n出门请记得\n自己是谁', 'ece0c0', '3a2416', ('AL ENTRAR', SLABB, 14, '7a1e18'), ('quítese el sombrero', SLAB, 12), 5, ('AL SALIR', SLABB, 14, '7a1e18'), ('recuerde quién es', SLAB, 12)), -90, frame='4a2c1c', res=84)
    A_(w, 64.3, Y, -10.6, 'bird_cage_tall', -40); w.set(64, 70, -15, S('decorated_pot', facing='south')); K.sheet(w, 'tiles_mirrors', 64.99, 72.86, -13.95, 2.0, 2.25, art.mirrors, 90, res=32, frame='c9a24e', vr=.8)


def said(zh, draw):
    """A painter whose letters are Spanish, with what they mean."""
    draw.zh = zh; return draw


def _paper(d, W, Hh, back, seed):
    d.rectangle((0, 0, W, Hh), fill='#' + back); r = np.random.default_rng(seed)
    for _ in range(W * Hh // 14): x, y = int(r.integers(W)), int(r.integers(Hh)); d.point((x, y), fill=tuple(int(c * .93) for c in K.hx(back)))


def _board(zh, back, ink, *lines, gap=5):
    """Painter for a small notice, its lines (see K.rows) in the middle of the board. zh: what it says."""
    def draw(d, W, Hh, im):
        _paper(d, W, Hh, back, len(zh) * 7); l, h = K.rows(lines, gap)
        for m, y, c in l: K.ink(im, m, (W - m.shape[1]) // 2, (Hh - h) // 2 + y, c or ink)
    return said(zh, draw)


def tag(w, word, zh, x, y, z, yaw=0, flat=False, pt=12):
    """Paper label from the time of the insomnia, cut to the length of its word."""
    m, up = K.word(word, SLABB, pt); W = m.shape[1] + 10
    def draw(d, W, Hh, im): _paper(d, W, Hh, 'eadfb8', len(word) * 7); d.point([(2, 2), (W - 3, 2)], fill='#8a7a58'); K.ink(im, m, 5, (Hh + 9) // 2 - up, '4a3420')
    K.sheet(w, 'tag_' + ''.join('%x' % ord(c) for c in zh), x, y, z, W / 100, .19, said(zh, draw), yaw, flat, thick=.2, res=100)


@room
def sala(w):
    x0, z0, x1, z1, h = ROOM['sala']
    K.floor(w, 'sala', x0, z0, x1, z1, K.rosette(CEMENT_A, {'t': '3f8c86', 'o': 'c8763c', 'c': 'e8c26a'}, 'ece4d2'), K.strip(['t', '.', 'xxx.', '.x..', 'xxx.', '...x', '.', 't', '.', '.', '.', '.'], {'t': '2c5f5c', 'x': '3f8c86'}, 'e2d8c2'), 14, '2c5f5c', base='smooth_sandstone', worn=[(66, -11), (69, -10), (70, -12)])
    K.skins(w, 'sala', x0, z0, x1, z1, K.Look(K.paper(DAMASK, {'x': '8fae9c', 'y': 'a4bfae'}, 'b9cdbb', 12, 16), K.panels('ece6d8', 'c4b8a2', 'fbf8f0', 14), 20, K.paper(VINE, {'x': 'b98b34', 'y': 'e2bd62', 'z': 'a8483a'}, 'e9e2cd', 10, 9, False), 10,
                                              rail='c9a24e', skirt='4a2a1c', cornice='f3eee2', casing='5a3322', bead='b98b34'), h=h)
    K.rug(w, 'sala', 69.15, -14.4, 74.4, -10.75, 'persian', ('8e2630', '1e2844', 'd8a24a', 'ecdcb4', '3f6a5c'))
    with K.melted(w, 'sala_lamp'): F.chandelier(w, 71, Y + h - 1, -13, 'crystal', 1)
    H.put(w, 72.5, Y, -9.55, 'settee:red:brocade', 180); H.put(w, 70, Y, -13.6, 'armchair:red:brocade', -62); H.put(w, 74.4, Y, -14.3, 'armchair:red:brocade', 38)
    H.put(w, 72.2, Y, -12, 'tea_table:coffee', 20)
    for x in (68, 72): H.put(w, x + 1, Y + 1.72, z0, 'drapes:green', on='wall')
    A_(w, 67.2, Y, -13.6, 'bentwood_chair', -70)
    H.put(w, 75.45, Y, -11.6, 'pianola_covered', 90); w.click(75.1, Y, -11.6, 'mac_pianola', 2.0, 1.8)
    H.put(w, 75.62, Y, -9.55, 'vitrine', 90)
    # the girl who never grew old, her black bow and the lamp that has burned for a hundred years
    H.put(w, 70.99, Y, -14.68, 'console'); w.painting(71, Y + 2, z0, 'south', 'macondo:remedios_daguerreotype'); H.put(w, 71.02, Y + 3.62, -14.93, 'ribbon', on='middle')
    F.oil_lamp(w, 71.18, Y + .91, -14.6, .62, 13); B_(w, 70.6, Y + .91, -14.62, 'candlestick'); H.put(w, 66.6, Y, -14.4, 'pedestal_vase'); w.mark('remedios_lamp', 71.2, Y + 1.2, -14.6)
    w.painting(72, Y + 2, z1, 'north', 'macondo:founders_portrait')
    K.sheet(w, 'tapestry', 65.02 + .98, 72.75, -14, 1.5, 2, _tapestry, -90)
    light(w, (67, 74, -11), (74, 74, -14), (74, 74, -10), (68, 74, -14), level=10)
    H.put(w, 66.55, Y, -9.6 - 3.0, 'etagere', 0) if w.is_air(66, 70, -13) and False else None
    H.put(w, 74.7, Y, -14.55, 'palm_pot', 30, .9); H.put(w, 67.45, Y, -14.5, 'etagere', 0, .9); w.painting(74, Y + 2, z1, 'north', 'macondo:ursula_portrait')
    with K.melted(w, 'sala_wall'): F.wall_lamp(w, 70, 72, z1, 'north', 'sconce'); F.wall_lamp(w, 75, 72, -14, 'west', 'sconce'); F.wall_lamp(w, 67, 72, z0, 'south', 'sconce')
    K.sheet(w, 'miniature', 65.98 + .02, 72.4, -10.6, .8, 1.0, _tapestry, -90, frame='b98b34')
    A_(w, 71.7, Y, -10.75, 'piano_roll', 30); tag(w, 'PIANOLA', '自动钢琴', 74.92, 71.55, -11.6, 90)


def _tapestry(d, W, Hh, im):
    """Small Flemish hanging: parrots in an orange tree between borders."""
    v, u = np.mgrid[0:Hh, 0:W] + .5; q = K._vn(u / 6, v / 5, 71); a = np.where((q > .55)[..., None], K.hx('2f4a3c'), K.hx('24382f')); a = np.where((v > Hh * .78)[..., None], K.hx('5a4a2c') * (.9 + .3 * K._vn(u / 3, v / 2, 72))[..., None], a)
    b = np.minimum(np.minimum(u, W - u), np.minimum(v, Hh - v)); a = np.where((b < 5)[..., None], K.hx('7a2a2c'), a); a = np.where(((b > 1.6) & (b < 3.4) & ((np.floor(u + v) % 5) < 2))[..., None], K.hx('d8b060'), a); from PIL import Image; im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (0, 0)); m = W // 2
    d.line((m, Hh * .82, m + 1, Hh * .34), fill='#6a4a2c', width=3); r = np.random.default_rng(3)
    for k in range(150): t = r.uniform(0, 6.28); q = r.uniform(0, 1) ** .6; x, y = m + math.cos(t) * q * 17, Hh * .32 + math.sin(t) * q * 14; d.rectangle((x - 1, y - 1, x + 1, y), fill=('#3f7a4c', '#5a9a5a', '#2c5a3c')[k % 3])
    for k in range(9): t = k * .7 + .3; x, y = m + math.cos(t) * 11, Hh * .33 + math.sin(t) * 8; d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill='#e08a2c')
    for s, c in ((-1, '#c8342c'), (1, '#2c6ab0')): x, y = m + s * 9, Hh * .62; d.ellipse((x - 3, y - 5, x + 3, y + 4), fill=c); d.ellipse((x - 2 + s * -1, y - 9, x + 3 + s * -1, y - 4), fill=c); d.line((x + s, y + 4, x + s * 3, y + 12), fill=c, width=2); d.point((x - s, y - 7), fill='#f8f0d0'); d.line((x - 4, y + 5, x + 4, y + 5), fill='#6a4a2c')


PESO = None


def _peso(u, v, W, Hh):
    """Banknotes pasted edge to edge (the map's own peso picture)."""
    global PESO
    from PIL import Image
    from . import rp
    if PESO is None: PESO = np.array(Image.open(rp.NS + '/textures/painting/peso_wall.png').convert('RGB'), float)
    k = PESO.shape[0] / 32; return PESO[(np.floor(v * k).astype(int)) % PESO.shape[0], (np.floor(u * k).astype(int)) % PESO.shape[1]]


@room
def sala2(w):
    """The cool parlour on the day the banknotes come off the wall."""
    x0, z0, x1, z1, h = ROOM['sala2']
    K.floor(w, 'sala2', x0, z0, x1, z1, K.rosette(['........', '.b....b.', '..b..b..', '...bb..w', '...bb.ww', '..b..bbb', '.b..wbbb', '...wwbbb'], {'b': '4a5a78', 'w': 'c0ccd8'}, 'e6e6e0'), K.strip(['b', '.', 'b.b.b.b.', '.b.b.b.b', 'b.b.b.b.', '.', 'b', '.', '.', '.'], {'b': '3c4860'}, 'd6d8d6'), 12, '3c4860', base='polished_andesite', worn=[(69, -7), (69, -4), (69, -1)])
    def walls(img, u, v, sd, solid):
        if sd != 'e': return None
        only = u > 40; img = K.damp(img, u, v, np.random.default_rng(2), 1) or img; W, Hh = img.shape[1], img.shape[0]
        r = np.minimum(np.minimum((u - 44) / 16, (W - u) / 9), np.minimum(v / 12, (Hh - v) / 7)); q = .55 * K._vn(u / 13, v / 12, 61) + .3 * K._vn(u / 4.4, v / 4, 62) + .15 * K._vn(u / 1.7, v / 1.6, 63) + .24 * np.clip(r, 0, 1) - .24
        m = (q > .36) & (r > 0); base = _peso(u, v, W, Hh) * .97; up, le = np.roll(m, 1, 0), np.roll(m, 1, 1); img = np.where(m[..., None], base, img); img = np.where((m & ~up)[..., None], img * .66, img); img = np.where((m & ~le)[..., None], img * .84, img); lip = ~m & (np.roll(m, -1, 0) | up); return np.where(lip[..., None], np.array([252, 250, 244.]), img)
    K.skins(w, 'sala2', x0, z0, x1, z1, K.Look(K.lime('e9ebe6', 'd3dad8'), K.lime('7f97ab', '6c859b'), 18, K.paper(['.x..x.', 'x.xx.x', '.x..x.', 'x.xx.x', '.x..x.'], {'x': '7f97ab'}, 'e9ebe6', 6, 8, False), 8, rail='5a7088', skirt='3c4860', cornice='f4f4ee', casing='4a3424', after=walls), h=h)
    H.put(w, 74.2, Y, -2.3, 'cleaning', 74); B_(w, 72.7, Y, -.6, 'saint_joseph', 150); light(w, (73, 71, -1), level=8)
    K.rug(w, 'sala2', 66.2, -5.35, 68.8, -.5, 'kilim', ('6a7c94', '2a3448', 'd8d4c4', 'c8643c', 'e8dcb8'))
    A_(w, 66.9, Y, -4.6, 'wicker_rocking_chair', -35); A_(w, 67, Y, -1.3, 'wicker_rocking_chair', -140); H.put(w, 66.8, Y, -2.99, 'round_table:sky:lattice'); B_(w, 66.8, Y + .8, -2.99, 'dominoes', 90); A_(w, 67.25, Y + .8, -2.7, 'coffee_cup', 40)
    with K.melted(w, 'sala2'): F.clavichord(w, 71, Y, -8, 'south'); F.chandelier(w, 71, Y + h - 1, -4, 'brass', 1); F.plant(w, 66, Y, 0, 'fern', 2.); F.wall_lamp(w, 72, 72, 0, 'north', 'sconce')
    A_(w, 71.99, Y, -6.8, 'bentwood_chair', 172); A_(w, 71.6, Y + .98, -7.6, 'music_box', 6)
    for x, n, s in ((73.4, 'cuckoo_clock', .9), (74.45, 'wall_clock', .9), (75.4, 'cuckoo_clock', .75), (66.7, 'cuckoo_clock', .8)): A_(w, x, 72.9 - (x > 75) * .3, -8, n, 0, s, on='wall')
    A_(w, 67.5, Y + h - 1, -7, 'bird_cage_small', 20, on='ceiling'); w.painting(71, 73, z1, 'north', 'minecraft:sunset'); K.sheet(w, 'sign_wall', 74.6, 71.7, .985, 1.05, .74, _board('每张一比索\n刷了三遍\n还看得见', 'f2ead0', '3a2416', ('A PESO LA HOJA', SLABB, 14), ('Tres manos de cal', HAND, 12), ('y todavía se ven.', HAND, 12)), 180, res=120)
    light(w, (74, 74, -6), (74, 74, -2), (67, 74, -3), (69, 74, -7), level=10); w.sound_spot(74, 73, -8, 'event.clocks_noon', 1800, 14, .7)
    H.put(w, 70.6, Y, -.55, 'settee:sky:stripe:walnut:white', 180, .92); H.put(w, 75.45, Y, -7.45, 'palm_pot', 0, .95)
    H.put(w, 66.6, Y, -7.4, 'etagere', 0, .85); K.rug(w, 'sala2b', 70.1, -7.0, 73.2, -4.6, 'persian', ('5a7088', '2a3448', 'd8b060', 'eae0c8', '8a4a3a')); A_(w, 72.6, Y, -5.2, 'wicker_rocking_chair', 60, .8); A_(w, 70.8, Y, -5.6, 'toy_bear_clock', -40)
    H.put(w, 74.7, Y, -4.6, 'cleaning_small', 40); K.sheet(w, 'family_oval', 72.9, 72.95, .985, 1.2, .9, _score, 180, frame='8a6a3c'); B_(w, 73.6, Y, -3.9, 'money_bundle', 30, .34); B_(w, 74.9, Y, -2.9, 'money_bundle', -50, .3)
    with K.melted(w, 'sala2_cur'): F.wall_lamp(w, 74, 72, 0, 'north', 'sconce')


@room
def dining(w):
    x0, z0, x1, z1, h = ROOM['dining']
    K.floor(w, 'dining', x0, z0, x1, z1, K.rosette(CEMENT_B, {'r': 'a4452c', 'o': 'e0a848', 'b': '5a3226'}, 'ecd9b4'), K.strip(['b', 'b', '.', '.r..r...', 'rrrrrr..', '.r..r.rr', '......r.', '.', 'b', '.', '.', '.', '.'], {'b': '5a3226', 'r': 'a4452c'}, 'e6cfa4'), 14, '5a3226', base='smooth_sandstone', worn=[(69, 2), (71, 9), (72, 10), (77, 5)])
    K.skins(w, 'dining', x0, z0, x1, z1, K.Look(K.stripes('e3b96c', 'dcae5e', 'cf9c4a', 16, 8), K.panels('5a3422', '34190f', '8a5a38', 16), 22, K.paper(GRAPES, {'l': '5a7a3c', 'g': '7a5a30', 'v': '6a3050'}, 'f0e2bf', 16, 10, False), 10, rail='3a1f12', skirt='2a1610', cornice='f0e6cc', casing='3a1f12', bead='8a3a2c'), h=h)
    with K.melted(w, 'dining_t', 9): F.table(w, 72, Y, 6, 'south', 7, 2, 'dark_oak', 'plain')
    H.put(w, 72.5, Y + 1.04 - .27, 7, 'banquet')
    for i in range(7):
        for z, yw in ((5.35, 0), (8.65, 180)): A_(w, 69.62 + i * .965, Y, z, 'bentwood_chair', yw + ((i * 37) % 11 - 5) * 2)
    A_(w, 68.2, Y, 7, 'bentwood_chair', -90); H.put(w, 76.75, Y, 7, 'armchair:wine:brocade:ebony', 90)
    H.put(w, 66.42, Y, 6.5, 'sideboard:china', -90); H.put(w, 78.6, Y, 5.6, 'sideboard:silver', 90)
    K.sheet(w, 'arms_big', 79, 72.9, 5.6, 1.3, 1.5, _arms, 90, frame='8a6a2c')
    with K.melted(w, 'dining'): F.clock(w, 66, Y, 9, 'east'); F.chandelier(w, 71, Y + h - 1, 7, 'brass', 1, 10); F.chandelier(w, 74, Y + h - 1, 7, 'brass', 1, 10); F.wall_lamp(w, 78, 72, 3, 'west', 'sconce'); F.wall_lamp(w, 66, 72, 3, 'east', 'sconce')
    w.mark('herbert', 69.4, 71.1, 7.0); people.put(w, 68.22, Y + .52, 7, 'mr_herbert', -90, sit=True, hat=False, hand=False, pitch=16); H.put(w, 69.66, Y + 1.12, 7.02, 'banana_scale', 90, .7); A_(w, 69.98, Y + 1.12, 7.4, 'banana_bunch', 40, .3); A_(w, 67.15, Y, 7.9, 'suitcase', 70, .5); w.prop(67.2, Y + .16, 5.4, 'pith_helmet', .3, 30, extra='{view_range:.4f}') if w.is_air(67, 70, 5) else None
    people.put(w, 76.25, Y, 10.45, 'townswoman_b', 150, hat=False, hand=False); H.put(w, 78.45, 71, 10.35, 'cot_guest', 200, .8)
    w.set(77, Y, 10, 'barrel[facing=up]'); w.set(78, Y, 10, 'barrel[facing=up]'); [F.prop(w, 77.3 + k * .25, 71, 10.3 + k % 2 * .3, 'coffee_cup', .2, k * 40) for k in range(4)]
    K.sheet(w, 'sign_shift', 77.9, 72.5, 11, 1.7, .95, _board('午饭分四批\n生客先坐\n家里人最后吃', 'efe2bd', '5a1e18', ('ALMUERZO', SLABB, 18), ('en cuatro tandas', SLAB, 12), 3, ('Primero, los forasteros.', SLAB, 11), ('La casa, de último.', SLAB, 11)), 180, frame='3a1f12', res=74)
    for x in (68, 75): H.put(w, x, Y + 1.72, 10.99, 'drapes:wine:open:gold:1:34', 180, on='wall')
    H.put(w, 72.5, Y, 2.4, 'console'); A_(w, 72.2, Y + .92, 2.36, 'soup_tureen'); A_(w, 73, Y + .92, 2.42, 'bread_basket', 10); w.painting(72, 72, z0, 'south', 'minecraft:baroque')
    H.put(w, 66.6, Y, 2.5, 'pedestal_vase'); H.put(w, 75.6, Y, 2.36, 'nightstand:water:mahog')
    light(w, (67, 73, 3), (77, 73, 3), (67, 73, 9), (77, 73, 9), (72, 74, 3), (72, 73, 10), level=10)
    H.put(w, 67.0, Y, 9.95, 'cart_tea', 140); H.put(w, 78.35, Y, 2.65, 'palm_pot', 0, .95)
    K.sheet(w, 'still_a', 75.6, 72.8, 2.0, 1.3, 1.0, _still, 0, frame='8a6a2c')
    K.sheet(w, 'still_b', 70.6, 72.8, 2.0, 1.0, 1.2, _tapestry, 0, frame='8a6a2c'); [K.sheet(w, 'menu', 66.02, 72.45, 2.62, .7, .95, _board('周一\n鱼\n周二\n鱼', 'f4ecd4', '5a1e18', ('LUNES', SLABB, 12), ('pescado', HAND, 12), 3, ('MARTES', SLABB, 12), ('pescado', HAND, 12)), -90, res=84, frame='3a1f12')]
    with K.melted(w, 'dining_w', 5): F.wall_plates(w, 73, 73, 10, 'north', 3); F.wall_lamp(w, 70, 72, 10, 'north', 'sconce')
    K.rug(w, 'dining', 67.7, 4.8, 77.3, 9.2, 'runner', ('8a2c2c', '2c1c18', 'd8a24a', 'ecdcb4', '4a6a4c'))


def _arms(d, W, Hh, im):
    """Fernanda's crest on black silk."""
    d.rectangle((0, 0, W, Hh), fill='#15131f'); m = W // 2
    d.polygon([(6, 12), (W - 7, 12), (W - 7, 28), (m, Hh - 5), (6, 28)], fill='#e8c04a'); d.polygon([(8, 14), (W - 9, 14), (W - 9, 27), (m, Hh - 8), (8, 27)], fill='#8a1a24'); d.rectangle((m, 14, W - 9, 26), fill='#1c2c5c'); d.polygon([(8, 27), (m, 27), (m, Hh - 8)], fill='#1c2c5c')
    for x in (12, m + 4): d.rectangle((x, 18, x + 5, 23), fill='#f4dc84'); d.point([(x + 1, 17), (x + 3, 17), (x + 5, 17)], fill='#f4dc84')
    for k in range(5): x = 10 + k * (W - 21) // 4; d.line((x, 4 + abs(k - 2), x, 10), fill='#f4dc84', width=2)
    d.rectangle((9, 9, W - 10, 11), fill='#e8c04a'); d.line((2, 14, 5, 34), fill='#c89a30'); d.line((W - 3, 14, W - 6, 34), fill='#c89a30')


SOOT = K.hx('2a201a')


@room
def kitchen(w):
    """Ursula and the thirty-six eggs."""
    x0, z0, x1, z1, h = ROOM['kitchen']
    K.floor(w, 'kitchen', x0, z0, x1, z1, K.bricks('b06a48', '8c4a30', '6a4636', 16, 16), None, base='polished_granite', worn=[(45, 6), (46, 6), (49, 7), (50, 9), (43, 5), (51, 7)])
    def soot(img, u, v, sd, solid):
        q = K._vn(u / 14, v / 11, 81)
        if sd == 'n': d = np.hypot((u - 56) / 74, (v - 26) / 40) + .3 * (q - .5); a = np.clip(1.1 - d, 0, 1) * .7
        else: a = np.clip(1 - v / 26 + .4 * (q - .5), 0, 1) * .3
        return img * (1 - a[..., None]) + SOOT * a[..., None]
    K.skins(w, 'kitchen', x0, z0, x1, z1, K.Look(K.lime('f0e6d0', 'dccfae'), K.lime('a8583a', '8c4428'), 18, None, rail='7a3a24', skirt='5a3226', cornice=None, casing='6a4a2c', after=soot, age=.3), h=h)
    with K.melted(w, 'stove', 6): F.stove(w, 44, Y, 4, 'south', 7, plaster='smooth_quartz')
    w.fill(42, 74, 4, 46, 74, 4, 'smooth_quartz'); w.set(41, 74, 4, 'bricks'); w.set(47, 74, 4, 'bricks'); light(w, (43, 71, 5), (45, 71, 5), level=12); w.sound_spot(44, 71, 5, 'event.fire_wood', 400, 9, .6);
    with K.melted(w, 'kitchen_t'): F.table(w, 45, Y, 7, 'south', 3, 2, 'spruce', 'plain')
    H.put(w, 45.2, Y + 1.05, 7.75, 'eggs36', 4); H.put(w, 46.35, Y + 1.05, 7.9, 'dough', 78, .72)
    A_(w, 44.2, Y + 1.05, 8.5, 'coffee_pot', 30); F.prop(w, 44.1, Y + 1.05, 7.4, 'mango_basket', .42); H.put(w, 45.5, Y + h - 1, 7.4, 'lamp_hang', 0, .95, on='ceiling'); light(w, (45, 73, 7), level=13)
    people.put(w, 45.25, Y, 6.25, 'ursula', 0, pitch=22); people.put(w, 42.4, Y, 5.65, 'townswoman_a', 176, hat=False, pitch=10); people.put(w, 49.6, Y, 9.2, 'visitacion', 60)
    H.put(w, 41.55, Y, 7.8, 'candy_rack', -90); H.put(w, 42.9, Y, 10.4, 'sideboard:china:pine', 180); A_(w, 48.02, 71, 11.45, 'candy_animals_tray', 180)
    H.put(w, 51.5, Y, 9.4, 'tinajero', 90); w.set(51, Y, 4, 'barrel[facing=up]'); w.set(50, Y, 4, S('decorated_pot', facing='south')); F.prop(w, 51.5, 71, 4.5, 'bread_basket', .7, 40)
    A_(w, 48.6, Y + h - 1, 5.2, 'banana_stem', on='ceiling'); A_(w, 41.6, Y + h - 1, 5.6, 'fish_string', 90, on='ceiling')
    for i, (x, z) in enumerate(((47.4, 9.3), (43, 9.2), (50.4, 6.2), (48.4, 9.9))): H.put(w, x, Y + h - (1 if x in (47.4, 43) else 1), z, f'herbs:{i}', i * 50, on='ceiling')
    with K.melted(w, 'kitchen_s'): F.shelf_row(w, 50, 72, 4, 'south', 1, 1, 'spruce', ('honey_bottle', F.bottle(0xb03020), F.bottle(0xd8a838)), 1); F.pot(w, 47.6, Y, 5.3, .5)
    w.animal(48.7, Y, 5.4, 'chicken', 120, '{variant:"minecraft:warm"}'); tag(w, 'HUEVOS', '鸡蛋', 45.2, 70.9, 8.51, 0)
    light(w, (42, 74, 8), (49, 74, 8), (50, 74, 5), (46, 74, 10), level=10); w.mark('ursula_eggs', 48.5, Y, 8.5, yaw=120)
    H.put(w, 48.0, Y, 10.4, 'chopping', 180, .86); H.put(w, 50.4, 72.25, 4.4, 'cheese_shelf', 0, .8, 'middle'); H.put(w, 41.4, Y, 6.2, 'demijohn_row', -90, .72)
    w.set(51, Y, 5, S('water_cauldron', level=3)); [F.prop(w, x, 71.02, z, 'candy_animals_tray', .6, a) for x, z, a in ((47.6, 11.5, 90),)]
    with K.melted(w, 'kitchen_w', 5): F.pot(w, 42.2, Y, 4.9, .55); F.field_tools(w, 41, Y, 10, 'east', 1)
    for k, x in enumerate((46.4, 47.1, 47.8)): H.put(w, x, Y + h - 1, 4.4, 'garlic', k * 40, .8, 'ceiling')
    H.put(w, 45.6, 72.4, 11, 'moulds', 180, .86, 'wall'); H.put(w, 51.95, 72.2, 5.4, 'moulds', 90, .7, 'wall'); w.set(48, Y, 4, 'barrel[facing=up]'); A_(w, 48.4, Y + 1, 4.5, 'mango_basket', 20, .45); H.put(w, 42.0, Y, 9.0, 'cart_tea', 60, .85)


@room
def granary(w):
    x0, z0, x1, z1, h = ROOM['granary']
    K.floor(w, 'granary', x0, z0, x1, z1, K.planks('a8845a', '7a5a38', 8, 'x', 90), None, base='spruce_planks', worn=[(57, 10), (57, 8), (55, 7), (53, 7)])
    def marks(img, u, v, sd, solid):
        if sd == 'n':                                                    # sacks counted with charcoal, in fives
            for r in range(4):
                for g in range(6 - r):
                    x, y = 40 + g * 11, 22 + r * 7
                    for k in range(4): img[y:y + 4, x + k * 2] *= .45
                    if g < 5 - r: img[(y + 3 - np.arange(9) // 3), x - 1 + np.arange(9)] *= .45
        return img
    K.skins(w, 'granary', x0, z0, x1, z1, K.Look(K.lime('ddd3ba', 'c2b592'), None, rail=None, skirt='6a5a48', cornice=None, casing='6a4a2c', after=marks, age=.6), h=h)
    H.put(w, 55, Y + h - 1, 5.5, 'hams', 0, on='ceiling'); H.put(w, 57.2, Y + h - 1, 9.1, 'hams', 8, .92, on='ceiling')
    H.put(w, 59.55, Y, 5.6, 'wine_rack', 90, 1.1)
    with K.melted(w, 'granary', 5): F.sacks(w, 55, Y, 4, 'south', 4, ('coffee', 'rice', 'maize', 'beans')); F.pantry(w, 53, Y, 9, 'east', 3, 'spruce'); F.sack(w, 53.6, Y, 5.4, 'closed', 1.05, 20); F.shelf_row(w, 53, 72, 5, 'east', 2, 1, 'spruce', ('honey_bottle', 'bread', 'pumpkin_pie', F.bottle(0x7a1828)), .9)
    H.put(w, 58.75, Y, 9.75, 'santa_corner', 180); H.put(w, 59.4, Y, 7.6, 'demijohn_row', 90, .62)
    A_(w, 54.4, Y, 9.9, 'banana_bunch', 30, .6); H.put(w, 56.6, Y + h - 1, 7.2, 'lamp_hang', 0, .85, on='ceiling'); light(w, (56, 73, 7), level=13); light(w, (54, 73, 9), (58, 73, 5), level=9)
    K.sheet(w, 'sign_granary', 58.95, 72.6, 11, 1.4, .7, _board('火腿有数\n老鼠也有数', 'e8dcb8', '3a2416', ('JAMONES', SLABB, 14), ('CONTADOS', SLABB, 14), ('Los ratones, también.', SLAB, 12)), 180, res=90)
    H.put(w, 57.6, 72.1, 4.35, 'cheese_shelf', 0, .85, 'middle'); w.set(59, Y, 8, 'barrel[facing=up]'); w.set(53, Y, 6, 'barrel[facing=up]'); F.prop(w, 53.5, 71, 6.5, 'mango_basket', .6, 20); F.prop(w, 59.4, 71, 8.4, 'coffee_pot', .4, 200)
    with K.melted(w, 'granary_s'): F.crates(w, 58, Y, 7, 1, 1, 1, 'mango', 1); F.wall_lamp(w, 56, 72, 10, 'north', 'oil')
    A_(w, 55.4, Y + h - 1, 9.4, 'banana_stem', 0, .5, on='ceiling'); A_(w, 53.9, Y + h - 1, 7.4, 'fish_string', 90, .7, on='ceiling')


@room
def passage(w):
    x0, z0, x1, z1, h = ROOM['passage']
    K.floor(w, 'passage', x0, z0 - 1, x1, z1 + 1, K.bricks('b4613c', '8a4228', 'cbb59a', 8, 4, True), None, base='polished_granite', worn=[(62, 4), (62, 7), (63, 10)])
    K.skins(w, 'passage', x0, z0, x1, z1, K.Look('f0ebde', K.lime('5f8a72', '4a735e'), 20, K.paper(LEAFY, {'x': '4a7a5a', 'o': 'd8a03a'}, 'f0ebde', 12, 10, False), 9, rail='3e5f50', skirt='4a4038', cornice='e6dcc8', casing='4a2c1c'), h=h)
    H.put(w, 61.55, Y, 5.2, 'tinajero', -90); H.put(w, 61.02, 72.35, 8.2, 'hats17', -90, 1, on='wall')
    with K.melted(w, 'passage'): F.pot(w, 64.5, Y, 4.6, .4)
    H.put(w, 61.31, Y, 8.9, 'hall_bench:plank', -90); H.put(w, 62.4, Y + h - 1, 7.4, 'farol', 0, .8, on='ceiling'); light(w, (62, 73, 7), level=14)
    K.sheet(w, 'map_town', 64.98, 72.6, 6.5, 2.4, 1.6, _townmap, 90, frame='4a2c1c'); A_(w, 64.5, Y + h - 1, 9.2, 'bird_cage_small', 10, on='ceiling'); A_(w, 61.7, Y + h - 1, 4.4, 'bird_cage_tall', 10, .6, on='ceiling')
    with K.melted(w, 'passage2'): F.plant(w, 64, Y, 4, 'palm', 2.2); F.field_tools(w, 64, Y, 9, 'west', 2)
    w.set(64, 73, 10, 'bell[attachment=ceiling,facing=west]'); tag(w, 'CENCERRO', '羊铃', 64.0, 72.3, 10.99, 180)
    light(w, (62, 73, 4), (63, 73, 10), level=9)


def _townmap(d, W, Hh, im):
    """The house drawn by somebody who lived in it: three long bodies and a tree."""
    r = np.random.default_rng(4); v, u = np.mgrid[0:Hh, 0:W] + .5; from PIL import Image; a = K.hx('dcc894') * (.86 + .24 * K._vn(u / 9, v / 8, 91))[..., None]; im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (0, 0)); ink = '#4a2e1c'; red = '#9a3a24'
    d.rectangle((1, 1, W - 2, Hh - 2), outline=ink)
    for x, y, a, b in ((8, 7, 68, 14), (8, 20, 68, 28), (8, 32, 22, 42), (54, 32, 68, 42), (8, 7, 13, 42)): d.rectangle((x, y, a, b), outline=ink, fill='#c98a5a')
    for x in range(14, 68, 6): d.line((x, 7, x, 14), fill=ink); d.line((x, 20, x, 28), fill=ink)
    d.ellipse((32, 36, 46, 48), outline='#3f6a3a', fill='#7a9a5a'); d.line((39, 14, 39, 36), fill=red); d.text((26, 14), '', fill=ink); d.line((70, 4, 70, 10), fill=ink); d.line((68, 6, 70, 4), fill=ink); d.line((72, 6, 70, 4), fill=ink)


CRACK = [(8, 84), (38, 97), (66, 90), (98, 118), (128, 121), (152, 150), (174, 166), (208, 198)]          # pixels of the floor, 32 a metre


@room
def ursula(w):
    """The bed has always stood in this corner; what lies under it nobody asks."""
    x0, z0, x1, z1, h = ROOM['ursula']
    def crack(img, u, v):
        pts = CRACK; 
        for (a, b), (c, e) in zip(pts, pts[1:]):
            n = 40
            for t in np.linspace(0, 1, n): x, y = a + (c - a) * t, b + (e - b) * t + 1.6 * math.sin(t * 19 + a) + 1.3 * math.sin(t * 47 + b); d = np.hypot(u - x, v - y); img = np.where((d < 4.4)[..., None], img * .95, img); img = np.where((d < 1.5)[..., None], K.hx('241208'), img)
        return img
    K.floor(w, 'ursula', x0, z0, x1, z1, K.cement('b8aa94', 'a08f78'), K.strip(['o', '.', '.', '.'], {'o': '8a5a3a'}, 'a87a54'), 5, '8a5a3a', base='smooth_stone', wear=crack, worn=[(83, 10), (82, 7), (84, 8)])
    K.sheet(w, 'crack_glow', 83.5, Y + .012, 7.5, 7, 7, _crack, 0, True, res=32, thick=.05)
    w.w.ents[-1]['brightness'] = {'sky': 15, 'block': 15}
    K.skins(w, 'ursula', x0, z0, x1, z1, K.Look(K.lime('ddd6c4', 'c4bca4'), K.lime('8a7a92', '75667e'), 18, None, rail='5a4a62', skirt='4a3c44', cornice='cfc6b0', casing='4a3222', age=.7), h=h)
    H.put(w, 86, Y, 9.9, 'bed_wood:wine:knit:walnut:made:26', 180); H.put(w, 84.6, Y, 10.5, 'nightstand:bible', 180)
    H.put(w, 84.35, 71.5, 4.02, 'altar_shelf', 0, .95, on='floor'); K.sheet(w, 'almanac', 86.98, 72.4, 6.3, .7, .95, _almanac, 90)
    A_(w, 81.3, Y, 5.6, 'wicker_rocking_chair', -45); people.put(w, 81.35, Y + .55, 5.65, 'ursula_blind', -45, sit=True); H.put(w, 82.35, Y, 5.1, 'work_basket', 30)
    H.put(w, 80.45, Y, 8.1, 'wardrobe:walnut:open:black:grey:black', -90); H.put(w, 86.45, Y, 7.2, 'trunk:brown:shut', 90, .9); H.put(w, 86.5, Y, 4.8, 'dresser:walnut:saint', 90)
    K.rug(w, 'ursula', 83.0, 4.9, 85.3, 6.6, 'hide', ('e8dcc8', '5a3a28', '5a3a28', 'e8dcc8', '5a3a28'))
    for i, (x, z) in enumerate(((81.5, 7.5), (82.4, 9.5), (84.6, 5.5), (80.8, 9.5))): H.put(w, x, Y + h - 1, z, f'herbs:{i + 4}', i * 40, on='ceiling')
    with K.melted(w, 'ursula'): F.crucifix(w, 86, 72, 10, 'north', .9); F.wall_lamp(w, 80, 72, 6, 'east', 'oil')
    F.oil_lamp(w, 84.75, Y + .7, 10.35, .5, 11); A_(w, 85.0, Y, 9.2, 'chamberpot', 60); F.prop(w, 85.2, Y, 6.2, 'candlestick', .3)
    light(w, (83, 73, 7), (81, 73, 4), (85, 73, 9), level=9); w.emit(84, 70.2, 7.8, 'dust{color:[1.0,0.82,0.2],scale:0.6}', (1.2, .1, .8), 0, 1, 12, 14)
    H.put(w, 82.0, Y, 9.6, 'kneeler', 30); H.put(w, 82, Y + 1.72, 3.99, 'drapes:lilac:open:white:1:32', 0, on='wall'); B_(w, 85.9, Y, 9.75, 'mosquito_net', 90, .98); H.put(w, 84.3, Y, 7.6, 'round_table:violet:sprig:books', 0, .85)
    for x, z, a_ in ((83.2, 7.0, 40), (81.0, 6.9, -70)): H.put(w, x, Y, z, 'one_doll:' + ('red' if x > 82 else 'grey'), a_, .8)
    w.painting(80, 72, 9, 'east', 'macondo:saint_a'); K.sheet(w, 'palm_cross', 86.98, 72.6, 5.2, .5, .7, _palm, 90); tag(w, 'NO CAVE AQUÍ', '别在这里挖', 85.9, 71.55, 10.98, 180); F.prop(w, 80.4, Y, 4.45, 'bread_basket', .5, 60); w.animal(80.5, Y + .3, 4.5, 'chicken', 150, '{variant:"minecraft:warm"}')
    crypt(w)


def _crack(d, W, Hh, im):
    """The yellow light that comes out of the crack: transparent but for a bright jagged line."""
    pts = CRACK; v, u = np.mgrid[0:Hh, 0:W] + .5; m = np.full((Hh, W), 99.)
    for (a, b), (c, e) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 40): x, y = a + (c - a) * t, b + (e - b) * t + 1.6 * math.sin(t * 19 + a) + 1.3 * math.sin(t * 47 + b); m = np.minimum(m, np.hypot(u - x, v - y))
    a = np.zeros((Hh, W, 4)); a[..., :3] = K.hx('ffd23a'); a[..., 3] = np.where(m < .85, 255, np.where(m < 4.6, 62 * (1 - m / 4.6), 0)); a[m < .6, :3] = K.hx('fff2a8'); from PIL import Image; im.paste(Image.fromarray(np.uint8(a), 'RGBA'), (0, 0))


def _almanac(d, W, Hh, im):
    d.rectangle((0, 0, W, Hh), fill='#efe4c4'); d.rectangle((0, 0, W, 9), fill='#8a2a24'); d.line((3, 5, W - 4, 5), fill='#f4dc84')
    for r in range(4):
        for c in range(5): x, y = 2 + c * 4, 12 + r * 4; d.point([(x, y), (x + 1, y), (x, y + 1)], fill='#3a2a1c' if (r + c) % 4 else '#a8281e')
    d.line((8, 0, 12, -3), fill='#555')


def crypt(w):
    """Under the bed: a brick vault with three canvas sacks.  A plank lies loose behind the wardrobe; a ladder goes down."""
    w.fill(79, 62, 5, 87, 68, 11, 'stone_bricks'); w.mix(79, 62, 5, 87, 68, 11, {'stone_bricks': 5, 'mossy_stone_bricks': 3, 'cracked_stone_bricks': 2, 'tuff_bricks': 2}); w.clear(82, 64, 6, 86, 66, 10); w.mix(82, 63, 6, 86, 63, 10, {'packed_mud': 3, 'coarse_dirt': 2, 'mud_bricks': 1})
    for z in (6, 10): w.fill(82, 66, z, 86, 66, z, S('stone_brick_stairs', facing='north' if z == 6 else 'south', half='top'))
    w.clear(80, 64, 10, 81, 65, 10); w.set(80, 63, 10, 'packed_mud'); w.set(81, 63, 10, 'packed_mud'); w.clear(80, 64, 10, 80, 69, 10)
    for y in range(64, 70): w.set(80, y, 10, S('ladder', facing='north')); w.set(80, y, 11, 'stone_bricks' if y < 69 else 'smooth_quartz')
    w.set(80, 70, 10, S('spruce_trapdoor', facing='north', half='bottom', open=True))
    # the treasure hunters' tunnel ends one hand short of the sacks: their pick has just come through the wall
    w.fill(87, 64, 7, 88, 66, 9, 'rooted_dirt'); w.clear(87, 64, 8, 88, 65, 8); w.fill(89, 63, 7, 89, 66, 9, 'rooted_dirt'); w.set(87, 64, 8, S('mud_brick_slab')); w.set(88, 64, 8, 'coarse_dirt'); w.set(87, 65, 8, 'air'); w.set(88, 65, 8, S('lantern', hanging=False)); w.fill(87, 66, 8, 88, 66, 8, 'rooted_dirt'); w.set(86, 66, 8, 'hanging_roots') if w.is_air(86, 66, 8) else None
    H.put(w, 86.35, 64, 9.45, 'pick_through', 60); K.sheet(w, 'sign_dig', 86.985, 65.45, 6.75, 1.05, .62, _board('再挖一拃\n就挖到了', 'e4d6a8', '3a2416', ('UNA CUARTA MÁS', TIMES, 12), ('y lo encuentra.', SLAB, 12)), 90, res=118); K.sheet(w, 'coins', 84.5, 64.0, 8.1, 3.6, 3.0, art.coins, 0, True, thick=.05); w.w.ents[-1]['brightness'] = K.nbt.snbt('{sky:0,block:15}')
    for x, z in ((82, 9), (85, 6), (83, 10), (86, 10)): w.is_air(x, 66, z) and w.set(x, 66, z, 'hanging_roots')
    w.mark('crypt', 82.5, 64, 9.5, yaw=-65); H.put(w, 84.5, 64, 8.3, 'gold_sacks', -30, 1.25); light(w, (84, 65, 8), level=13); light(w, (82, 65, 10), level=7); w.set(86, 64, 6, 'cobweb'); w.set(82, 66, 7, 'cobweb'); w.set(83, 64, 6, S('candle', candles=2, lit=True))
    K.sheet(w, 'crack_below', 84, 66.94, 8.2, 4, 2, lambda d, W, Hh, im: [d.line((x, 30 + 9 * math.sin(x / 9.) + (x * 7 % 5), x + 4, 30 + 9 * math.sin((x + 4) / 9.) + ((x + 4) * 7 % 5)), fill='#ffe27a', width=2) for x in range(6, W - 8, 4)], 0, True); e = w.w.ents[-1]; e['brightness'] = {'sky': 15, 'block': 15}; e['Rotation'][1] = K.nbt.Float(90)
    w.emit(84.6, 65, 8.6, 'dust{color:[1.0,0.85,0.25],scale:0.7}', (.8, .4, .8), 0, 1, 8, 10); K.sheet(w, 'sign_crypt', 84.5, 65.4, 6.02, 1.6, .62, _board('7214 枚\n失主请来签字', 'e4d6a8', '3a2416', ('7214 DOBLONES', SLABB, 14), ('Pase el dueño a firmar.', SLAB, 11)), 0, res=78)


# ------------------------------------------------------------------ laboratory, workshop, Melquiades
def chart(kind, seed=1):
    """Painter of old maps: world, coast, stars, island (the founder's wrong idea: water on all sides), route."""
    def draw(d, W, Hh, im):
        from PIL import Image
        v, u = np.mgrid[0:Hh, 0:W] + .5; r = np.random.default_rng(seed); pap = K.hx('dfc88e') * (.84 + .26 * K._vn(u / 11, v / 9, seed + 60))[..., None]; ink = '#5a3a22'; cx, cy = W / 2, Hh / 2
        if kind == 'stars':
            a = K.hx('1c2648') * (.8 + .5 * K._vn(u / 9, v / 9, seed))[..., None]; im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (0, 0))
            for q in (.96, .72, .46, .2): d.ellipse((cx - cx * q, cy - cy * q, cx + cx * q, cy + cy * q), outline='#c8a04a')
            for k in range(12): t = k * math.pi / 6; d.line((cx, cy, cx + cx * .96 * math.cos(t), cy + cy * .96 * math.sin(t)), fill='#5a6690')
            P = [(r.uniform(4, W - 4), r.uniform(4, Hh - 4)) for _ in range(26)]
            for p, q in zip(P[:14], P[1:15]):
                if math.dist(p, q) < W * .34: d.line((*p, *q), fill='#8a96c0')
            for x, y in P: d.point((x, y), fill='#fff6c8'); d.point([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)], fill='#d8b860')
            d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill='#e8b03a'); return
        s = {'world': 15, 'coast': 21, 'island': 40, 'route': 26}[kind]; n = .55 * K._vn(u / s, v / s, seed) + .3 * K._vn(u / s * 2.3, v / s * 2.3, seed + 1) + .15 * K._vn(u / s * 5, v / s * 5, seed + 2)
        if kind == 'island': n = 1.05 - np.hypot((u - cx) / (W * .36), (v - cy) / (Hh * .34)) * .62 + (n - .5) * .5; lim = .55
        elif kind == 'coast': n = n + (u - cx) / W * .9; lim = .52
        else: lim = .54
        land = n > lim; edge = land & ~(np.roll(land, 1, 0) & np.roll(land, -1, 0) & np.roll(land, 1, 1) & np.roll(land, -1, 1)); a = np.where(land[..., None], pap * np.array([1.0, .94, .72]), pap * np.array([.8, .93, .98])); a = np.where(((n > lim - .045) & ~land)[..., None], a * np.array([.72, .86, .92]), a)
        a = np.where((((np.floor(u) % 16 == 0) | (np.floor(v) % 16 == 0)))[..., None], a * .86, a); a = np.where(edge[..., None], K.hx('5a3a22'), a); im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (0, 0))
        d.rectangle((0, 0, W - 1, Hh - 1), outline='#8a6a3c'); d.rectangle((2, 2, W - 3, Hh - 3), outline=ink)
        x, y = W * .8, Hh * .78
        for k in range(8): t = k * math.pi / 4; l = 7 if k % 2 == 0 else 4; d.line((x, y, x + l * math.cos(t), y + l * math.sin(t)), fill='#9a2a20' if k == 6 else ink)
        for _ in range(3):
            x, y = r.uniform(8, W - 12), r.uniform(8, Hh - 10)
            if not land[int(y), int(x)]: d.line((x - 3, y, x + 3, y), fill=ink, width=2); d.line((x, y, x, y - 6), fill=ink); d.polygon([(x + 1, y - 6), (x + 1, y - 2), (x + 5, y - 2)], fill='#f0e6cc')
        for _ in range(9 if kind != 'world' else 5):
            x, y = r.uniform(6, W - 8), r.uniform(6, Hh - 8)
            if land[int(y), int(x)]: d.line((x - 2, y, x, y - 3), fill=ink); d.line((x, y - 3, x + 2, y), fill=ink)
        if kind in ('route', 'coast'):
            pt = [(W * .12, Hh * .82)]; [pt.append((pt[-1][0] + W * .11, pt[-1][1] - Hh * r.uniform(-.05, .2))) for _ in range(7)]; [d.line((*p, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2), fill='#a8281e') for p, q in zip(pt, pt[1:])]; x, y = pt[-1]; d.line((x - 3, y - 3, x + 3, y + 3), fill='#a8281e', width=2); d.line((x - 3, y + 3, x + 3, y - 3), fill='#a8281e', width=2)
        if kind == 'island': x, y = cx, cy; d.rectangle((x - 3, y - 2, x + 3, y + 3), fill='#a8281e'); d.polygon([(x - 5, y - 2), (x, y - 6), (x + 5, y - 2)], fill='#7a1e18')
    return draw


@room
def lab(w):
    """The founder's first laboratory: maps to the ceiling, and thirty doubloons burnt to a crust."""
    x0, z0, x1, z1, h = ROOM['lab']
    def dust(img, u, v): d = np.minimum.reduce([np.hypot(u - a, v - b) for a, b in ((40, 130), (52, 122), (64, 116), (76, 108), (90, 104))]); return np.where((d < 2.2)[..., None], img * .72, img)
    K.floor(w, 'lab', x0, z0, x1, z1, K.bricks('a88460', '80603f', '6e5236', 16, 8), None, base='packed_mud', wear=dust, worn=[(36, -10), (35, -12), (33, -13)])
    K.skins(w, 'lab', x0, z0, x1, z1, K.Look(K.lime('c89e6a', 'a47c4c', 1.2), None, rail=None, skirt='6a4a30', cornice=None, casing='5a3c22', age=.5), h=h)
    S_ = lambda n, x, y, z, a, b, k, sd, yw, **q: K.sheet(w, 'chart_' + n, x, y, z, a, b, chart(k, sd), yw, **q)
    S_('world', 34, 72.95, -15, 1.9, 1.25, 'world', 3, 0); S_('stars', 38.0, 72.9, -15, 1.0, 1.0, 'stars', 5, 0); S_('coast', 38.98, 73, -13.2, 1.5, 2.0, 'coast', 8, 90); S_('isle', 38.98, 72.6, -11.2, 1.7, 1.3, 'island', 11, 90); S_('route', 38.97, 74.2, -11.6, 2.1, 1.1, 'route', 14, 90)
    S_('coast2', 33.02, 73.1, -10.9, 1.5, 1.9, 'coast', 21, -90); S_('world2', 33.02, 73.3, -14.4, 1.1, .9, 'world', 23, -90, pitch=0); S_('stars2', 33.03, 72.3, -14.5, .9, .8, 'route', 27, -90); w.painting(37, 72, z1, 'north', 'macondo:flat_earth_orange'); S_('isle2', 34.6, 73.2, -9.02, 1.9, 1.3, 'island', 31, 180); S_('route2', 38.6, 74.1, -9.02, .8, .9, 'route', 33, 180)
    H.put(w, 38.1, Y, -14.3, 'athanor', 0, .98); light(w, (37, 70, -13), level=13); w.emit(38.1, 72.4, -14.3, 'smoke', (.1, .1, .1), 0, 1, 12, 16); w.sound_spot(38, 71, -14, 'event.fire_wood', 400, 6, .5)
    H.put(w, 38.5, Y, -11.4, 'lab_table', 90); K.sheet(w, 'chart_open', 35.4, Y + .0, -10.6, 1.4, 1.0, chart('route', 41), 24, True); A_(w, 34.6, Y, -10.4, 'telescope', 200); A_(w, 33.55, Y, -13.9, 'magnet_ingots', -60, .55)
    with K.melted(w, 'lab'): F.table(w, 33, Y, -11, 'east', 2, 1, 'spruce', 'trestle')
    A_(w, 33.45, 71.05, -11.6, 'astrolabe', -90); A_(w, 33.5, 71.05, -10.8, 'sextant', -70); A_(w, 33.55, 71.05, -10.2, 'compass_box', -100); A_(w, 36.2, Y, -14.45, 'magnifying_glass', -15); H.put(w, 35.3, Y, -12.4, 'cradle_walks', -58)
    people.put(w, 37.0, Y, -11.6, 'jose_arcadio_young', -78, hand=False, pitch=18); H.put(w, 36, Y + h - 1, -12.4, 'lamp_hang', 0, .8, on='ceiling'); light(w, (36, 73, -12), level=13); light(w, (34, 73, -14), (34, 73, -10), (38, 73, -10), level=10)
    w.mark('pan_no_fire', 34.35, 71, -14.3); H.put(w, 34.35, Y, -14.3, 'pan_no_fire', 20, .85); w.emit(34.35, 70.9, -14.3, 'bubble_pop', (.16, .02, .16), 0, 1, 7, 12); w.emit(34.35, 71.0, -14.3, 'cloud', (.12, .05, .12), .005, 1, 24, 12); K.sheet(w, 'sign_pan', 34.1, 71.75, -14.99, .95, .62, _board('没有点火\n自己开了', 'e0cfa0', '3a2416', ('SIN CANDELA', SLABB, 13), ('Hirvió sola.', HAND, 14)), 0, res=110)
    A_(w, 36.6, Y, -9.7, 'book_stack', 160); tag(w, 'CUNA ANDANTE', '会走的摇篮', 35.62, 70.72, -11.86, -58); K.sheet(w, 'sign_lab', 37.58, 71.4, -15.0, .9, .68, _board('别碰锅\n里面是金子', 'e0cfa0', '3a2416', ('NO TOQUE', SLABB, 14), ('LA OLLA', SLABB, 14), ('Adentro hay oro.', SLAB, 12)), 0, res=116)


@room
def workshop(w):
    """The colonel at his bench inside the chalk circle; seventeen fishes in the tin."""
    x0, z0, x1, z1, h = ROOM['workshop']
    def circle(img, u, v):
        q = np.hypot(u - 3.5 * 32, v - 2.75 * 32); t = K._vn(np.arctan2(v - 88, u - 112) * 9 + 40, q * 0, 5); a = np.where((np.abs(q - 48) < 1.5) & (t > .16), .8, np.where((np.abs(q - 48) < 3) & (K._hash(u, v, 8) > .7), .3, 0)); return img * (1 - a[..., None]) + np.array([244, 242, 236.]) * a[..., None]
    K.floor(w, 'workshop', x0, z0, x1, z1, K.bricks('a8704c', '804c34', '5c3e2c', 16, 16), None, base='polished_granite', wear=circle, worn=[(36, 10), (36, 8)])
    def smoke(img, u, v, sd, solid):
        if sd != 'n': return None
        d = np.hypot((u - 92) / 26, (v - 26) / 44); a = np.clip(1.1 - d, 0, 1) * .55; return img * (1 - a[..., None]) + SOOT * a[..., None]
    K.skins(w, 'workshop', x0, z0, x1, z1, K.Look(K.lime('e8d6ae', 'cdb584'), K.lime('6a3a2a', '532c20'), 17, None, rail='43241a', skirt='33201a', cornice='d8c49a', casing='4a3422', age=.45, after=smoke), h=h)
    # skylight over the bench: a shaft up through the roof with a little lantern of its own
    for a in (35, 38):
        for b in range(4, 8): w.fill(a, 75, b, a, 78, b, 'smooth_quartz')
    for a in (36, 37):
        for b in (4, 7): w.fill(a, 75, b, a, 78, b, 'smooth_quartz')
    w.clear(36, 74, 5, 37, 80, 6); w.clear(37, 74, 4, 37, 74, 7); w.fill(34, 79, 3, 39, 79, 8, 'brick_slab'); w.clear(36, 79, 5, 37, 79, 6); w.fill(36, 78, 5, 37, 78, 6, 'white_stained_glass')
    H.put(w, 36.5, Y, 6.6, 'gold_bench', 0); F.prop(w, 36.45, Y + .92, 6.95, 'goldfish_unfinished', .5, 180); H.put(w, 37.1, Y + .88, 6.45, 'fish_tin', 12, .5)
    r = np.random.default_rng(17); tx, tz = 37.1, 6.45
    for i in range(17): k = i // 6; A_(w, tx - .17 + (i % 6) * .068 if k < 2 else tx - .13 + (i % 5) * .066, Y + .915 + k * .062, tz - .05 + (i % 2) * .11, 'goldfish', 12 + (90 if k % 2 else 0) + r.uniform(-25, 25), .1)
    art.shaft(w, 'sun_bench', 36.8, 70.9, 6.05, 1.9, 7.6, .5)
    w.mark('fish_tin', 37.1, 71.0, 6.45); w.click(37.1, 70.85, 6.45, 'mac_fish_tin', .6, .5)
    A_(w, 36.5, Y, 5.4, 'bentwood_chair', 0, .6); people.put(w, 36.5, Y + .5, 5.55, 'aureliano_old', 0, sit=True, pitch=26, hand=False); w.sound_spot(36.5, 71, 6.5, 'event.goldsmith', 260, 10, .8); F.oil_lamp(w, 35.78, Y + .875, 6.36, .5, 13)
    # north wall: tools, the little furnace; west: hammock across the corner, his cot; east: acids and drawers
    H.put(w, 36.3, 72.35, 4, 'smith_wall', 0, .96, 'wall'); H.put(w, 38.95, Y, 4.75, 'athanor', 0, .74); light(w, (38, 70, 6), level=9); w.emit(38.95, 71.8, 4.75, 'smoke', (.05, .1, .05), 0, 1, 14, 14)
    B_(w, 34.35, Y, 5.35, 'hammock_white', -45, 1.18); H.put(w, 33.55, Y, 8.85, 'soldier_cot', 0, .92); K.sheet(w, 'war_map', 33.02, 72.75, 8.7, 1.9, 1.3, chart('coast', 52), -90, frame='4a3422')
    H.put(w, 39.75, 72.05, 6.4, 'acids', 90, 1); H.put(w, 39.7, Y, 8.6, 'drawers', 90, .95); H.put(w, 39.55, Y, 10.3, 'trunk:black:shut', 90, .8); A_(w, 39.6, Y + .6, 10.3, 'suitcase', 80, .5)
    w.prop(33.1, 73.95, 8.7, 'sabre', .42, -90, extra='{view_range:.5f}'); w.painting(39, 73, 10, 'west', 'macondo:wanted_liberals'); B_(w, 38.2, Y, 10.4, 'rifles_stack', 0, .42); A_(w, 37.9, Y, 4.5, 'chamberpot', 0) 
    with K.melted(w, 'workshop'): F.sack(w, 34.6, Y, 4.5, 'coal', .75, 20); F.shelf_row(w, 34, 72, 10, 'north', 2, 1, 'spruce', ('decorated_pot', F.bottle(0xb06a20), F.bottle(0x3a6a8a)), .9); F.table(w, 34, Y, 10, 'north', 2, 1, 'spruce', 'trestle')
    A_(w, 34.2, 71.05, 10.4, 'retort_stand', 180, .5); A_(w, 33.5, 71.05, 10.45, 'coffee_pot', 160); B_(w, 34.75, 71.05, 10.5, 'candlestick', 0); K.rug(w, 'workshop', 34.4, 7.9, 35.9, 9.6, 'hide', ('d8c8b0', '4a3020', '4a3020', 'd8c8b0', '4a3020'))
    for k in range(5): A_(w, 33.4 + k * .14, 71.07, 10.15 + k % 2 * .1, 'goldfish', k * 70, .13)
    for t, zh, x, y, z, yw in (('TENAZAS', '铁钳', 35.4, 72.95, 4.02, 0), ('HAMACA', '吊床', 33.02, 71.75, 6.0, -90), ('ÁCIDO', '酸', 39.98, 71.78, 6.9, 90), ('BACINILLA', '夜壶', 37.9, 70.35, 4.8, 0)): tag(w, t, zh, x, y, z, yw)
    tag(w, 'YUNQUE', '砧子', 35.91, 70.68, 7.0, pt=9)
    K.sheet(w, 'sign_3m', 37.9, 71.75, 10.985, 1.35, .9, _board('粉笔圈三米\n圈里只有我\n请隔着线说', 'e6dcc0', '3a2416', ('TRES METROS', SLABB, 14), ('DE TIZA', SLABB, 14), 2, ('Adentro, solo yo.', SLAB, 12), ('Hable desde la raya.', SLAB, 12)), 180, res=92, frame='43241a')
    light(w, (34, 73, 8), (38, 73, 9), (34, 73, 5), level=11); w.mark('workshop', 36.5, Y, 9.9, yaw=180, title='金银器作坊', line='每天两条，满二十五条就熔掉重来。')


def _script(d, W, Hh, im):
    """Two inks, two ciphers."""
    r = np.random.default_rng(12); d.rectangle((0, 0, W, Hh), fill='#ecd9a6')
    for y in range(4, Hh - 3, 5):
        x = 3 + int(r.integers(3))
        while x < W - 5: n = int(r.integers(2, 5)); d.line((x, y, x + n, y), fill='#4a2a18' if (y // 5) % 2 else '#24507a'); r.random() < .6 and d.line((x + 1, y, x + 1, y + 2), fill='#4a2a18' if (y // 5) % 2 else '#24507a'); x += n + 2


@room
def melquiades(w):
    """Here it is always Monday, always March."""
    x0, z0, x1, z1, h = ROOM['melquiades']
    K.floor(w, 'melquiades', x0, z0, x1, z1, K.planks('b8804a', '94602f', 8, 'x', 90), K.strip(['d', '.', '.', 'l', '.', '.', 'd'], {'d': '4a2a14', 'l': 'e0b060'}, '8a5428'), 7, None, base='spruce_planks')
    K.skins(w, 'melquiades', x0, z0, x1, z1, K.Look(K.lime('f6eedb', 'ecdfc0', .6), K.panels('7a4a28', '54301a', 'a06a3c', 16), 18, K.paper(['..g.....', '.gyg....', 'g.y.g..g', '..g..gg.', '...gg...'], {'g': '9a7a3a', 'y': 'd8a83a'}, 'f2e6c8', 8, 7, False), 8, rail='54301a', skirt='3e2412', cornice='f4ead2', casing='6a3f20', ao=.13), h=h)
    # bright window with its seat
    w.fill(41, 71, 21, 44, 73, 21, 'glass_pane'); w.fill(40, 71, 21, 40, 73, 21, 'smooth_quartz')
    H.put(w, 43, Y, 20.45, 'window_seat', 180, 1.36 * .985); [w.set(x, Y, 20, 'spruce_slab') for x in range(40, 46)]
    H.put(w, 42.9, Y, 17.45, 'scholar_table', 0); H.bar(w, 42, 17, 43, 17, Y); A_(w, 42.95, Y + .885, 17.5, 'parchments', 4, .62); w.click(42.95, Y + .96, 17.5, 'mac_parchment', 1.2, .5); w.mark('parchment', 42.95, Y + 1, 17.5)
    A_(w, 42.95, Y, 18.55, 'bentwood_chair', 176); people.put(w, 41.0, Y, 17.2, 'melquiades', -80, pitch=22)
    H.put(w, 45.62, Y, 16.05, 'bookcase:1:walnut:.1', 90, 1.0); H.put(w, 45.62, Y, 18.1, 'bookcase:4:walnut:.08', 90, 1.0); H.put(w, 40.95, Y, 15.38, 'bookcase:7:walnut:.12', 0, .92)
    K.sheet(w, 'leaves', 40.02, 72.7, 17.3, 1.5, 1.7, _script, -90)
    K.sheet(w, 'monday', 40.02, 72.45, 19.25, .78, 1.05, art.monday, -90, res=84); A_(w, 45.2, Y, 19.5, 'water_pipe', 120, .62); A_(w, 40.7, Y, 18.9, 'suitcase_gypsy', -90, .62)
    H.put(w, 44.35, Y, 15.55, 'brazier', 0); light(w, (44, 71, 15), level=12); B_(w, 43.75, Y + .885, 17.2, 'dentures_glass', 0, .15); w.mark('teeth', 43.75, 71, 17.2)
    H.put(w, 43, Y + h - 1, 17.4, 'farol', 0, .72, on='ceiling'); light(w, (43, 73, 17), (41, 73, 19), (44, 73, 19), (41, 73, 15), (44, 72, 16), (42, 72, 19), level=15)
    K.rug(w, 'melq', 41.3, 16.5, 44.6, 18.9, 'persian', ('28407a', '7a1e2c', 'e0b04a', 'f0e4c4', '3a7a6c'))
    art.window_light(w, 'sun_window', [(41.15, 41.95), (42.75, 43.5), (43.9, 44.75)], 74.0, 20.95, 70.0, 18.45)
    w.emit(43, 72, 19.4, 'dust{color:[1.0,0.96,0.8],scale:0.4}', (1.2, .8, .6), 0, 1, 10, 10); w.sound_spot(43, 71, 17.5, 'event.page', 340, 7, .7)
    w.mark('room_box', 43, 70, 18, box=[40, 70, 15, 46, 75, 21]); w.mark('melquiades', 43.5, Y, 15.8, yaw=0, title='梅尔基亚德斯的房间', line='今天是星期一，三月。昨天也是。')


@room
def old(w):
    """The same room through the other door."""
    x0, z0, x1, z1, h = ROOM['old']; r = np.random.default_rng(100)
    def rot(img, u, v):
        n = .6 * K._vn(u / 17, v / 15, 71) + .4 * K._vn(u / 5, v / 5, 72); img = img * .62; img = np.where((n > .62)[..., None], K.hx('2c2218') * (.7 + .6 * K._vn(u / 3, v / 3, 73))[..., None], img); img = np.where(((n > .53) & (n <= .62))[..., None], img * .6, img); m = .6 * K._vn(u / 12, v / 11, 75) + .4 * K._vn(u / 3, v / 3, 76); return np.where((m > .63)[..., None], K.hx('4a6a2c') * (.7 + .5 * K._vn(u / 2, v / 2, 77))[..., None], img)
    K.floor(w, 'old', x0, z0, x1, z1, K.planks('8a7658', '5e4e38', 8, 'x', 90), None, base='coarse_dirt', wear=rot)
    K.skins(w, 'old', x0, z0, x1, z1, K.Look(K.lime('c4b794', '9c9072', 1.3), K.boards('4a3a28', '2a2016', 6), 18, K.paper(['..g.....', '.gyg....', 'g.y.g..g', '..g..gg.', '...gg...'], {'g': '7a6a44', 'y': '8a7a4a'}, 'b8aa86', 8, 7, False), 8, rail='32261a', skirt='241a12', cornice='a89c80', casing='3e2e20', after=art.ruined(31, .42, .5), ao=.4, lit=.72), h=h)
    H.put(w, 35.9, Y, 17.45, 'rotten_table', 0); H.put(w, 38.62, Y, 16.05, 'rotten_case:2', 90); H.put(w, 38.62, Y, 18.1, 'rotten_case:5', 90); H.put(w, 33.95, Y, 15.38, 'rotten_case:9', 0, .92)
    for x, z in ((34, 20), (35, 20), (36, 20), (37, 20), (38, 20), (33, 20)): w.set(x, 69, z, 'moss_block'); w.set(x, 70, z, S('mossy_cobblestone_slab') if x % 3 else 'moss_carpet')
    for x, z, p in ((33, 19, 'fern'), (38, 19, 'large_fern'), (34, 20, 'azalea'), (33, 16, 'fern'), (37, 15, 'fern')):
        w.set(x, 69, z, 'moss_block')
        if p == 'large_fern': w.tall(x, 70, z, p)
        else: w.set(x, 70, z, p)
    for x, z, p in ((36, 19, 'brown_mushroom'), (34, 18, 'red_mushroom'), (37, 17, 'brown_mushroom'), (33, 18, 'moss_carpet'), (38, 20, 'moss_carpet'), (35, 15, 'moss_carpet'), (36, 16, 'moss_carpet')): w.set(x, 69, z, 'podzol' if 'mush' in p else 'moss_block'); w.set(x, 70, z, p)
    for x, y, z in ((33, 73, 15), (38, 73, 20), (33, 72, 20), (38, 74, 15), (36, 74, 20), (34, 74, 17)): w.set(x, y, z, 'cobweb') if w.is_air(x, y, z) else None
    for x, l in ((34, 3), (35, 2), (37, 3), (36, 1)):
        for k in range(l):
            if w.is_air(x, 73 - k, 21): w.set(x, 73 - k, 20, 'vine[south=true]') if not w.is_air(x, 74 - k, 21) or k else None
    for x, z in ((33, 17), (35, 18), (37, 16), (34, 15)): w.is_air(x, 74, z) and w.set(x, 74, z, 'hanging_roots')
    w.set(37, 74, 18, 'spore_blossom') if w.is_air(37, 74, 18) else None
    K.sheet(w, 'monday_old', 33.02, 72.35, 19.25, .78, 1.05, art.monday_old, -90, res=84, vr=.6); F.prop(w, 34.2, Y + .02, 16.8, 'chamberpot', .42, 40); K.sheet(w, 'dustpage', 35.2, Y + .02, 18.6, .5, .4, lambda d, W, Hh, im: d.rectangle((0, 0, W, Hh), fill='#8a7e60'), 33, True)
    F._d(w, 36.4, Y + .02, 18.9, 'spruce_planks', (.1, .05, 1.1), 40); light(w, (35, 72, 18), level=6); light(w, (36, 72, 16), level=4)
    w.emit(35.5, 72, 18, 'white_ash', (2, 1.2, 2), 0, 1, 6, 9); w.emit(36, 71, 18, 'dust{color:[0.7,0.65,0.5],scale:0.7}', (2, 1, 2), 0, 1, 8, 9)


@room
def lobby_w(w):
    x0, z0, x1, z1, h = ROOM['lobby_w']
    K.floor(w, 'lobby_w', x0, z0, x1 + 1, z1, K.bricks('a86048', '804434', 'b8a48a', 8, 4), None, base='polished_granite', worn=[(43, 13), (36, 13), (45, 12), (40, 12)])
    K.skins(w, 'lobby_w', x0, z0, x1, z1, K.Look('ece5d3', K.lime('6a7f8c', '566a78'), 18, None, rail='465866', skirt='4a4038', cornice='ddd2bc', casing='4a2c1c', after=art.ageing), h=h)
    with K.melted(w, 'lobby_w'): F.wall_lamp(w, 41, 72, 12, 'south', 'oil'); F.clock(w, 33, Y, 12, 'east')
    H.put(w, 39.95, Y, 13.62, 'hall_bench:monk', 180); w.set(33, 70, 13, 'moss_carpet'); w.set(34, 70, 13, 'moss_carpet'); w.set(33, 73, 13, 'cobweb')
    K.sheet(w, 'twin_new', 44.75, 72.45, 13.985, .8, 1.05, art.portrait(0), 180, frame='b98b34', res=36); K.sheet(w, 'twin_old', 34.5, 72.45, 13.985, .8, 1.05, art.portrait(1), 180, frame='4a3a24', res=36); K.sheet(w, 'sign_doors', 39.99, 72.55, 13.985, 1.35, .9, _doors, 180, res=92)
    A_(w, 45.2, 73.9, 12.4, 'bird_cage_small', 0, on='ceiling'); K.rug(w, 'lobby_w', 34.4, 12.45, 45.4, 13.35, 'runner', ('7a2c2c', '2a2430', 'c89a48', 'e0d0a8', '4a6a5c')); light(w, (36, 73, 12), (43, 73, 13), (34, 73, 13), level=9)


# ------------------------------------------------------------------ bedrooms on the street
RIBBON = ['..r...r...', '.rkr.rkr..', '..rrrrr...', '...rkr....', '..rr.rr...', '.rr...rr..']
SPRIG = ['...g......', '..gvg.....', '.gvyvg....', '..gvg.....', '...g......', '...gg.....', '..g.......']
DECO = ['....a....', '...aba...', '..ab.ba..', '.ab.c.ba.', 'ab.ccc.ba', '....c....', '....c....', '...ccc...']
CROWN = ['x..x..x.', 'xx.x.xx.', 'xxxxxxx.', '.xxxxx..', '........', '.x.x.x..']
STAR = ['x.....', '.x.x..', '..x...', '.x.x..', 'x.....']


@room
def twins(w):
    """Everything twice, and nobody sure whose is whose."""
    x0, z0, x1, z1, h = ROOM['twins']
    K.floor(w, 'twins', x0, z0, x1, z1, K.planks('c09a66', '9a7848', 8, 'z', 80), None, base='oak_planks', worn=[(43, -10), (42, -11), (43, -12)])
    A1, B1 = K.stripes('ecdcc0', 'e2b8a0', 'c86a50', 12, 6), K.stripes('e6e4d4', 'a8c0d4', '5a82a8', 12, 6)
    def half(img, u, v, sd, solid):
        W, Hh = img.shape[1], img.shape[0]; m = {'n': u > 48, 's': u < 48, 'e': u * 0 == 0, 'w': u * 0 == 1}[sd] & (v > 13) & (v < Hh - 20); img = np.where(m[..., None], B1(u, v, W, Hh), img)
        if sd == 'e':
            for k, y in enumerate((38, 33, 29, 26, 22)): img[Hh - y - 0, 60:66] = K.hx('6a3a24' if k % 2 else '24406a')
        return img
    K.skins(w, 'twins', x0, z0, x1, z1, K.Look(A1, K.boards('b08a5a', '80603a', 6), 18, K.paper(STAR, {'x': 'c86a50'}, 'f0e6d0', 8, 6, False), 8, rail='6a4a2c', skirt='4a3220', cornice='efe6d2', casing='6a4a2c', after=half, age=.2), h=h)
    H.put(w, 40.62, Y, -13.95, 'bed_iron:blue:check', 0); H.put(w, 45.38, Y, -13.95, 'bed_iron:red:check', 0); H.bar(w, 40, -15, 40, -13, Y); H.bar(w, 45, -15, 45, -13, Y)
    H.put(w, 43, Y + 1.72, z0, 'drapes:ochre:open:wine:1:32', on='wall'); H.put(w, 42.99, Y, -14.55, 'dresser:oak:none:16'); F.oil_lamp(w, 43, Y + .92, -14.5, .5, 13); A_(w, 42.5, Y + .92, -14.45, 'toy_bear_clock', 10, .3); A_(w, 43.5, Y + .92, -14.45, 'toy_bear_clock', -10, .3)
    H.put(w, 40.02, 72.0, -10.8, 'twins_shelf', -90, on='wall'); H.put(w, 42.9, Y, -11.55, 'empty_mirror', 90); people.put(w, 41.85, Y, -11.55, 'child_boy', -90); people.put(w, 43.95, Y, -11.55, 'child_boy', 90)
    K.rug(w, 'twins', 41.1, -13.0, 44.9, -10.3, 'kilim', ('c8a868', '8a3a2c', 'ecdcb4', '3a5a80', 'b86a3a'))
    A_(w, 45.4, Y, -10.4, 'trunk_stack', 90, .62); A_(w, 40.6, Y, -12.35, 'toy_monkey_drum', -60); A_(w, 45.35, Y, -12.4, 'toy_monkey_drum', 60)
    for x, n, a, b in ((40.62, 'a', 'Aureliano', 'José Arcadio'), (45.38, 'b', 'José Arcadio', 'Aureliano')): K.sheet(w, 'name_' + n, x, 72.55, -14.985, .92, .34, said('（划掉）奥雷里亚诺，阿尔卡蒂奥' if n == 'a' else '（划掉）阿尔卡蒂奥，奥雷里亚诺', _crossed(a, b)), 0, res=120)
    K.sheet(w, 'mirror_sign', 44.85, 72.3, -9.02, 1.25, .62, _board('谁先眨眼\n谁是另一个', 'eadfb8', '3a2416', ('El que parpadee', SLAB, 13), ('primero,', SLAB, 13), ('es el otro.', SLABB, 14)), 180, res=98)
    light(w, (43, 73, -12), level=13); light(w, (41, 73, -14), (45, 73, -14), (41, 73, -10), (45, 73, -10), level=11)


def _doors(d, W, Hh, im):
    """Hangs between two doors and points at both."""
    _paper(d, W, Hh, 'e6dcc0', 98); c = '#3a2416'
    for t, y, s in (('IZQUIERDA', 25, -1), ('DERECHA', 45, 1)):
        m, up = K.word(t, SLABB, 14); x = W - 8 - m.shape[1] if s < 0 else 8; K.ink(im, m, x, y - up, c[1:]); a, b = (W - 8 - m.shape[1] - 6, 8) if s < 0 else (m.shape[1] + 14, W - 9); d.line((a, y - 5, b, y - 5), fill=c, width=2); d.polygon([(b, y - 5), (b - s * 6, y - 10), (b - s * 6, y)], fill=c)
    d.line((30, 53, W - 31, 53), fill='#a89a78'); m, up = K.word('El mismo cuarto.', SLAB, 12); K.ink(im, m, (W - m.shape[1]) // 2, 70 - up, c[1:])


said('左边的门\n右边的门\n同一间屋子', _doors)


def _crossed(a, b):
    """Name board: one name struck out, the other written below."""
    def draw(d, W, Hh, im):
        d.rectangle((0, 0, W - 1, Hh - 1), fill='#d8c08a', outline='#6a4a2c'); p, u = K.word(a, SLABB, 14); q, v = K.word(b, HAND, 14); x = W - 7 - q.shape[1]
        K.ink(im, p, 7, 15 - u, '5a2a1c'); d.line((4, 12, p.shape[1] + 10, 9), fill='#a8281e', width=2); K.ink(im, q, x, Hh - 9 - v, '24406a')
    return draw


@room
def segundo(w):
    """Aureliano Segundo packs his trunks for good every few weeks."""
    x0, z0, x1, z1, h = ROOM['segundo']
    K.floor(w, 'segundo', x0, z0, x1, z1, K.rosette(['y..yy..y', '.yy..yy.', '.y.rr.y.', 'y.rbbr.y', 'y.rbbr.y', '.y.rr.y.', '.yy..yy.', 'y..yy..y'], {'y': 'd89a3a', 'r': '9a3a2a', 'b': '2c5a6a'}, 'ead8b0'), K.strip(['b', '.', 'rr..rr..', '..rr..rr', '.', 'b', '.', '.', '.'], {'b': '2c5a6a', 'r': '9a3a2a'}, 'e2caa0'), 11, '2c5a6a', base='smooth_sandstone', worn=[(50, -10), (50, -11)])
    K.skins(w, 'segundo', x0, z0, x1, z1, K.Look(K.paper(['..o..', '.oyo.', 'oy.yo', '.oyo.', '..o..'], {'o': 'c8603c', 'y': 'e09a5c'}, 'd87c50', 10, 12), K.lime('2f6a70', '235258'), 18, K.paper(LEAFY, {'x': 'f0c860', 'o': 'f4ead0'}, '2f6a70', 12, 10, False), 10, rail='e8b84a', skirt='1c3a40', cornice='f0e0b8', casing='5a2c1a', bead='f0c860'), h=h)
    H.put(w, 51.55, Y, -13.85, 'bed_iron:wine:brocade:open:brass:28', 0); H.bar(w, 51, -15, 52, -13, Y)
    H.put(w, 50, Y + 1.72, z0, 'drapes:wine:open:gold:1:34', on='wall'); H.put(w, 47.95, Y, -13.6, 'party_table', 90); H.bar(w, 47, -14, 47, -13, Y); people.put(w, 49.3, Y + .52, -13.3, 'aureliano_segundo', 80, sit=True); A_(w, 49.4, Y, -13.3, 'bentwood_chair', 80)
    w.painting(47, 72, -13, 'east', 'macondo:cotes_raffle'); w.painting(52, 72, -11, 'west', 'macondo:lottery_divine_providence')
    H.put(w, 47.6, Y, -10.7, 'champagne', -90, .85); H.put(w, 51.9, Y, -10.35, 'trunk:brown:open', 180); H.put(w, 51.95, Y, -11.45, 'trunk:green:shut', 90, .85); A_(w, 51.9, Y + .6, -11.4, 'suitcase', 90, .55)
    B_(w, 48.6, Y, -10.4, 'accordion', 200, .42); B_(w, 50.3, Y, -11.8, 'lottery_tickets', 30, .34); B_(w, 49.4, Y, -11.2, 'money_bundle', -20, .32); K.rug(w, 'segundo', 48.9, -12.6, 51.3, -10.9, 'hide', ('ecdfc8', '3a2418', '', '', '')[:2] + ('3a2418', 'ecdfc8', '3a2418'))
    with K.melted(w, 'segundo'): F.chandelier(w, 49, Y + h - 1, -12, 'brass', 0, 6); F.wall_lamp(w, 47, 72, -15, 'east', 'sconce')
    K.sheet(w, 'sign_segundo', 48.4, 72.5, -9.02, 1.45, .9, _board('这次真的走\n箱子别拆\n周四回来吃饭', 'f0d890', '7a1e18', ('ESTA VEZ SÍ ME VOY', TIMES, 11), 3, ('No deshagan el baúl.', ITALIC, 12), ('El jueves', ITALIC, 12), ('vengo a comer.', ITALIC, 12)), 180, res=86)
    light(w, (51, 73, -13), (48, 73, -10), (51, 73, -10), (48, 73, -14), level=11)


@room
def amaranta(w):
    """Two girls, one screen, letters to the same man."""
    x0, z0, x1, z1, h = ROOM['amaranta']
    K.floor(w, 'amaranta', x0, z0, x1, z1, K.planks('8a6242', '684628', 7, 'x', 90), K.strip(['d', '.', '.', 'd'], {'d': '3a2414'}, '9a7250'), 5, None, base='spruce_planks', worn=[(57, -10), (56, -11)])
    def earth(img, u, v, sd, solid):                                        # where Rebeca has scratched the whitewash off to eat it
        if sd != 'e': return None
        q = np.hypot((u - 74) / 13, (v - 52) / 8) + .5 * (K._vn(u / 3, v / 3, 44) - .5); m = q < .72; img = np.where(m[..., None], K.lime('b08a62', '8a6844')(u, v, img.shape[1], img.shape[0]), img); return np.where((m & ~np.roll(m, 1, 0))[..., None], img * .7, img)
    K.skins(w, 'amaranta', x0, z0, x1, z1, K.Look(K.paper(SPRIG, {'g': '6a8a6a', 'v': '8a6aa8', 'y': 'e8c860'}, 'e8dfe8', 14, 14), K.boards('f0ece2', 'c8c0b0', 6), 18, None, rail='a89cb4', skirt='4a3a44', cornice='f6f0ea', casing='4a2c1c', after=earth), h=h)
    H.put(w, 54.65, Y, -13.95, 'bed_iron:violet:sprig:made:white', 0); H.bar(w, 54, -15, 54, -13, Y); H.put(w, 59.35, Y, -13.95, 'bed_iron:cream:sprig:open:white', 0); H.bar(w, 59, -15, 59, -13, Y)
    H.put(w, 57, Y + 1.72, z0, 'drapes:lilac:open:white:1:34', on='wall'); H.put(w, 55.65, Y, -14.65, 'nightstand:candle:white'); H.put(w, 58.3, Y, -14.65, 'nightstand:water:white'); light(w, (55, 71, -15), level=9)
    H.put(w, 57.6, Y, -13.0, 'screen:lilac', 78)
    H.put(w, 54.55, Y, -11.2, 'dresser:white:toilet', -90); A_(w, 54.65, Y + .9, -10.75, 'music_box', -90, .3); H.put(w, 55.65, Y + .72, -14.6, 'letters', 10, .3)
    A_(w, 56.0, Y, -12.4, 'embroidery_frame', 60, .8); A_(w, 58.7, Y, -11.9, 'embroidery_frame', -70, .8); H.put(w, 59.3, Y, -10.35, 'bones_bag', 120); H.put(w, 58.4, Y, -10.2, 'work_basket', 40)
    K.rug(w, 'amaranta', 55.3, -12.2, 58.2, -10.4, 'crochet', ('f0ead8', 'c8a8c0', '8a6aa8', 'e8d8a0', 'c8a8c0'))
    w.painting(59, 72, -11, 'west', 'minecraft:plant'); w.painting(54, 72, -13, 'east', 'macondo:ursula_portrait'); A_(w, 57.8, Y, -10.35, 'bentwood_chair', 150); tag(w, 'HUESOS', '骨头', 59.05, 70.55, -9.95, 150)
    K.sheet(w, 'earth_cloth', 58.6, Y, -13.1, .5, .5, lambda d, W, Hh, im: (d.rectangle((1, 1, W - 2, Hh - 2), fill='#d8c8a8'), d.ellipse((4, 4, W - 5, Hh - 5), fill='#6a4428'), d.ellipse((6, 6, W - 8, Hh - 8), fill='#8a5c38')), 20, True)
    H.put(w, 57, Y + h - 1, -11.4, 'lamp_hang', 0, .7, on='ceiling'); light(w, (57, 73, -12), level=13); light(w, (55, 73, -10), (59, 73, -10), (55, 73, -14), (59, 73, -14), level=11)
    K.sheet(w, 'crespi_card', 55.5, 72.4, -15.0, .5, .7, _rome, 0, frame='a89cb4'); A_(w, 54.6, Y, -10.35, 'suitcase', -70, .5)


@room
def meme(w):
    """1920-something: records, hats, and a book that does not close properly."""
    x0, z0, x1, z1, h = ROOM['meme']
    K.floor(w, 'meme', x0, z0, x1, z1, K.rosette(['p......p', '.p.gg.p.', '..gwwg..', '.gwwwwg.', '.gwwwwg.', '..gwwg..', '.p.gg.p.', 'p......p'], {'p': 'd88a94', 'g': '4a9a8c', 'w': 'f8f4ea'}, 'f0dcd0'), K.strip(['g', '.', 'ppp.', '.', 'g', '.', '.', '.'], {'g': '2f7468', 'p': 'd88a94'}, 'f0dcd0'), 10, '2f7468', base='smooth_quartz')
    K.skins(w, 'meme', x0, z0, x1, z1, K.Look(K.paper(DECO, {'a': 'd8a04a', 'b': 'f0cc80', 'c': '3f8a7c'}, 'f0c8c0', 14, 16), K.lime('3f8a7c', '34766a'), 18, K.paper(['aabb', 'abba', 'bbaa', 'baab'], {'a': '2a2a34', 'b': 'e8c060'}, 'f0c8c0', 4, 4, False), 5, rail='e8c060', skirt='20443e', cornice='f8f0e4', casing='f0e8da', bead='2a2a34', ao=.14), h=h)
    H.put(w, 81.9, Y, -13.95, 'bed_iron:rose:quilt:made:white:20', 0); H.bar(w, 81, -15, 82, -13, Y); H.put(w, 80, Y + 1.72, z0, 'drapes:mint:open:rose:1:34', on='wall'); H.put(w, 80.75, Y, -14.65, 'nightstand:candle:white')
    H.put(w, 77.55, Y, -14.2, 'dresser:white:toilet', -90); H.put(w, 77.6, Y, -12.3, 'round_table:rose:sprig:none', 0); A_(w, 77.6, Y + .79, -12.3, 'gramophone', -70); w.click(77.6, Y + .8, -12.3, 'mac_meme_gramophone', .9, .9)
    H.put(w, 82.35, Y, -10.45, 'hat_boxes', 150, .72); H.put(w, 81.4, Y, -11.7, 'nightstand:none:white', 60); H.put(w, 81.4, Y + .72, -11.7, 'pressed_book', 60, .42); w.mark('pressed_butterflies', 81.4, 71, -11.7)
    with K.melted(w, 'meme'): F.clavichord(w, 77, Y, -10, 'east'); F.fan(w, 80, Y + h - 1, -12)
    H.put(w, 77.03, 72.7, -10.6, 'diploma', -90, on='wall'); w.painting(82, 71, -12, 'west', 'macondo:cinema_poster_a'); w.painting(78, 71, z1, 'north', 'macondo:cinema_poster_b')
    K.rug(w, 'meme', 78.3, -13.6, 80.9, -10.9, 'crochet', ('f4eee0', 'e0a0a8', '3f8a7c', 'e8c060', 'f4eee0')); people.put(w, 78.9, Y, -12.2, 'meme', 75); K.sheet(w, 'records', 78.6, Y, -11.2, .5, .5, _record, 10, True, res=40); K.sheet(w, 'records', 79.0, Y + .01, -11.45, .5, .5, _record, 60, True, res=40); A_(w, 78.4, Y, -13.55, 'bentwood_chair', 100, .6)
    light(w, (80, 73, -13), level=13); light(w, (78, 73, -14), (82, 73, -14), (78, 73, -10), (82, 73, -10), level=11)
    with K.melted(w, 'meme_w'): F.wall_lamp(w, 82, 72, -10, 'west', 'electric'); F.wall_lamp(w, 77, 72, -14, 'east', 'electric'); F.plant(w, 78, Y, -15, 'flowering_azalea_bush', 1.6)


def _record(d, W, Hh, im):
    d.ellipse((0, 0, W - 1, Hh - 1), fill='#15151a'); d.ellipse((3, 3, W - 4, Hh - 4), outline='#2e2e38'); d.ellipse((5, 5, W - 6, Hh - 6), outline='#2e2e38'); d.ellipse((7, 7, W - 8, Hh - 8), fill='#a8281e'); d.point((W // 2, Hh // 2), fill='#f0e0c0')


@room
def fernanda(w):
    """A room from a cold city: shutters closed, thirty-two bells in the head, forty-two golden keys a year."""
    x0, z0, x1, z1, h = ROOM['fernanda']
    K.floor(w, 'fernanda', x0, z0, x1, z1, K.rosette(['bbbbbbbb', 'bbbbbbbb', 'bb....bb', 'bb.bb.bb', 'bb.bb.bb', 'bb....bb', 'bbbbbbbb', 'bbbbbbbb'], {'b': '24222c'}, 'b8b4b4', gk=.2), K.strip(['b', 'b', '.', 'b', 'b', 'b', 'b', 'b'], {'b': '1c1a24'}, 'a8a4a4'), 8, None, base='polished_blackstone')
    K.skins(w, 'fernanda', x0, z0, x1, z1, K.Look(K.paper(DAMASK, {'x': '584868', 'y': '4c3e5a'}, '40344e', 12, 16), K.panels('2c2026', '150f14', '4a3840', 16), 22, K.paper(CROWN, {'x': 'b8902e'}, '2e2438', 8, 8, False), 9, rail='b8902e', skirt='120c10', cornice='4a3c56', casing='1c1216', bead='b8902e', ao=.34, lit=.8), h=h)
    [w.set(x, y, -16, S('dark_oak_trapdoor', facing='south', open=True)) for x in (86, 87, 88) for y in (70, 71, 72)]; H.put(w, 87.5, Y + 1.72, z0, 'drapes:black:shut:violet:0:40', 0, 1.22, 'wall')
    H.put(w, 89.85, Y, -12.4, 'bed_canopy:black:brocade:violet:ebony', 90); H.bar(w, 89, -13, 90, -12, Y); H.put(w, 90.4, Y, -14.4, 'nightstand:bible:ebony', 90); B_(w, 90.45, Y + .72, -14.7, 'candlestick', 0, .24); light(w, (90, 71, -15), level=9)
    H.put(w, 85.0, Y, -14.3, 'queen_dress', -35); H.put(w, 84.75, Y, -11.9, 'palm_work', -90, .85); [H.put(w, 84.02, 72.75 - k % 2 * .25, z, f'wreath:{c}:{k + 1}', -90, .72, on='wall') for k, (z, c) in enumerate(((-13.1, 'violet'), (-11.9, 'grey'), (-10.7, 'violet')))]
    K.sheet(w, 'golden_calendar', 88.95, 72.45, -9.02, 1.1, 1.5, _keys, 180, frame='8a6a2c', res=30)
    H.put(w, 87.7, Y, -13.35, 'pot_stool', 0); A_(w, 87.7, Y + .52, -13.35, 'chamberpot_gold', 0, .46); w.mark('gold_pot', 87.7, 71, -13.35); people.put(w, 86.4, Y, -12.0, 'fernanda', -50); K.rug(w, 'fernanda', 86.2, -14.1, 88.6, -10.6, 'persian', ('3a2030', '14121c', 'b8902e', 'a89cb0', '5a3a5c'))
    with K.melted(w, 'fernanda'): F.crucifix(w, 86, 72, -10, 'north', .9)
    H.put(w, 89.9, Y, -9.9 - .15, 'trunk:black:shut', 180, .9); H.put(w, 84.7, Y, -10.35, 'round_table:black:brocade:none', 0, .8); B_(w, 84.7, Y + .64, -10.35, 'candelabra', 20, .28); light(w, (84, 72, -11), level=12)
    light(w, (87, 73, -13), (87, 73, -10), (89, 73, -10), level=7)
    K.sheet(w, 'letter_doctors', 84.95, Y + .66, -10.2, .34, .26, _script, 65, True)
    H.put(w, 86.4, Y, -10.3, 'armchair:violet:brocade:ebony', 200, .9); w.painting(90, 73, -11, 'west', 'macondo:fernanda_arms')


def _keys(d, W, Hh, im):
    """Her calendar: purple ink for forbidden days, golden keys for the others."""
    d.rectangle((0, 0, W, Hh), fill='#e4d8bc'); d.rectangle((0, 0, W, 7), fill='#4a2a5c'); d.line((4, 4, W - 5, 4), fill='#e8c04a')
    for r in range(8):
        for c in range(6):
            x, y = 2 + c * 5, 10 + r * 4; k = (r * 6 + c) % 9 == 4
            d.rectangle((x, y, x + 3, y + 2), fill='#e8b42a' if k else '#8a6a9a'); k and d.point([(x + 1, y + 1)], fill='#7a5010')
    d.line((W - 8, 0, W - 5, 3), fill='#e8c04a')


@room
def pope(w):
    """Jose Arcadio, who was to be pope: velvet, asthma, and what was left in the granary."""
    x0, z0, x1, z1, h = ROOM['pope']
    K.floor(w, 'pope', x0, z0, x1, z1, K.rosette(['w......w', '.wwggww.', '.w.gg.w.', '.gg..gg.', '.gg..gg.', '.w.gg.w.', '.wwggww.', 'w......w'], {'w': 'f0e8d8', 'g': 'c89a3a'}, '7a2430'), K.strip(['g', '.', 'gw', 'wg', '.', 'g', '.', '.'], {'g': 'c89a3a', 'w': 'f0e8d8'}, '5a1822'), 10, 'c89a3a', base='red_terracotta')
    K.skins(w, 'pope', x0, z0, x1, z1, K.Look(K.paper(DAMASK, {'x': 'a83040', 'y': '962836'}, '7e1c2a', 12, 16), K.tilework(['gwwwwwwg', 'w......w', 'w.gggg.w', 'w.g..g.w', 'w.g..g.w', 'w.gggg.w', 'w......w', 'gwwwwwwg'], {'g': 'd0a040', 'w': 'e8e0d4'}, 'f6f0e6', 'c8bca8'), 16, K.paper(GRAPES, {'l': 'd8a83a', 'g': 'b8862a', 'v': 'f0d070'}, '4a101a', 16, 10, False), 10, rail='d8a83a', skirt='2a0a10', cornice='e8cf90', casing='3a1410', bead='d8a83a'), h=h)
    H.put(w, 97.85, Y, -12.7, 'bed_canopy:red:brocade:wine:mahog', 90); H.bar(w, 97, -13, 98, -13, Y); H.put(w, 92.75, Y, -12.5, 'throne', -90); H.put(w, 92.02, 72.2, -12.5, 'baldachin', -90, on='wall')
    H.put(w, 96, Y + 1.72, z0, 'drapes:red:half:gold:1:34', on='wall'); H.put(w, 98.4, Y, -14.55, 'nightstand:pills:mahog', 90); H.put(w, 93.0, Y, -14.55, 'console'); B_(w, 92.6, Y + .92, -14.6, 'candelabra', 0, .26); B_(w, 93.45, Y + .92, -14.6, 'crucifix', 0, .22); w.painting(93, 72, z0, 'south', 'macondo:saint_a')
    H.put(w, 92.55, Y, -10.45, 'dresser:mahog:shave:18', -90); H.put(w, 98.2, Y, -10.3, 'champagne', 90, .8); K.rug(w, 'pope', 93.7, -14.1, 96.6, -10.7, 'persian', ('8a1a28', '2a0c14', 'd8a83a', 'f0e0b8', '3a5a6a')); A_(w, 95.4, Y, -13.2, 'mango_basket', 0, .4)
    with K.melted(w, 'pope'): F.chandelier(w, 95, Y + h - 1, -12, 'crystal', 0)
    w.painting(97, 72, z1, 'north', 'macondo:saint_b'); F.prop(w, 94.2, Y, -11.0, 'suitcase', .7, 30); K.sheet(w, 'sign_pope', 93.2, 72.3, -9.02, 1.2, .62, _board('罗马来信\n尚未收到', 'f0e0b0', '5a1018', ('CORREO', TIMES, 14), ('DE ROMA', TIMES, 14), ('No ha llegado.', HAND, 12)), 180, res=100)
    light(w, (93, 73, -14), (97, 73, -14), (93, 73, -10), (97, 73, -10), level=10)
    H.put(w, 97.4, Y, -14.55, 'palm_pot', 0, .8); K.sheet(w, 'rome', 92.02, 72.5, -10.4, 1.3, 1.0, _rome, -90, frame='b98b34')


# ------------------------------------------------------------------ rooms round the two inner halls
@room
def dolls(w):
    """Remedios Moscote was married here with her dolls."""
    x0, z0, x1, z1, h = ROOM['dolls']
    K.floor(w, 'dolls', x0, z0, x1, z1, K.planks('dcc49a', 'c0a478', 8, 'x', 80), K.strip(['p', '.', 'pp..', '..pp', '.', 'p'], {'p': 'd08a90'}, 'e8d4b0'), 7, None, base='birch_planks')
    K.skins(w, 'dolls', x0, z0, x1, z1, K.Look(K.paper(RIBBON, {'r': 'e0909c', 'k': 'c0687a'}, 'f6e6dc', 14, 14), K.panels('f2eee4', 'd0c4b4', 'ffffff', 12), 18, K.paper(VINE, {'x': '8ab08a', 'y': 'e8a0a8', 'z': 'e8c060'}, 'f8f0e4', 10, 9, False), 9, rail='e0a8ac', skirt='a08a78', cornice='ffffff', casing='e8e0d0', ao=.14), h=h)
    H.put(w, 33.8, Y, 1.0, 'bed_wood:rose:sprig:white:made:15', 180, .92); H.bar(w, 33, 0, 33, 2, Y); H.put(w, 33.02, 72.2, -2.4, 'doll_shelf', -90, on='wall'); H.put(w, 33.55, Y, -2.5, 'trunk:cream:open', -90, .9); H.put(w, 38.45, Y, -3.2, 'dress_form', 60); H.put(w, 38.2, Y, -.9, 'doll_house', 90); H.put(w, 38.3, Y, 1.4, 'twin_cradle', 90, .85)
    H.put(w, 36.1, Y, 2.35, 'dresser:white:none:16', 180); F.oil_lamp(w, 36.4, Y + .92, 2.4, .5, 13); A_(w, 35.75, Y + .92, 2.35, 'toy_ballerina', 180, .32); H.put(w, 34.7, Y, 2.4, 'nightstand:water:white', 180, .85); K.sheet(w, 'primer', 35.3, Y, -.9, .5, .36, _script, 20, True)
    K.rug(w, 'dolls', 34.5, -2.3, 37.3, .6, 'crochet', ('fff8ee', 'f0b8bc', 'a8c8a8', 'e8c878', 'fff8ee')); people.put(w, 36.0, Y, -1.4, 'remedios_moscote', -40); H.put(w, 36.9, Y, -.2, 'one_doll:rose', 110); H.put(w, 35.0, Y, .1, 'one_doll:sky', -60); H.put(w, 33.8, Y + .72, 1.72, 'one_doll:violet', 200, .8); A_(w, 37.5, Y, -3.4, 'chamberpot', 20)
    A_(w, 34.5, 73.9, -.6, 'bird_cage_small', 0, .55, on='ceiling'); H.put(w, 36, Y + h - 1, -1.4, 'lamp_hang', 0, .7, on='ceiling'); light(w, (36, 73, -1), level=14); light(w, (34, 73, -3), (38, 73, -3), (34, 73, 1), (38, 73, 1), level=11)
    H.put(w, 34.8, Y, -3.55, 'one_doll:ochre', 20, .9); H.put(w, 37.3, Y, 2.2, 'one_doll:mint', 170, .9); K.sheet(w, 'abc', 34.6, 72.5, 2.985, 1.0, .8, _board('妈妈疼我\n尿布几块', 'fff6e0', 'c0687a', ('mi mamá', HAND, 18), ('me mima', HAND, 18), 4, ('¿Cuántos pañales?', SLAB, 11)), 180, res=108, frame='e8e0d0'); w.painting(38, 72, 2, 'west', 'minecraft:plant')


@room
def bath(w):
    """The tank, the gourd, and the tiles a foreigner came through."""
    x0, z0, x1, z1, h = ROOM['bath']
    def wet(img, u, v): q = .6 * K._vn(u / 19, v / 17, 31) + .4 * K._vn(u / 6, v / 6, 32); return np.where((q > .56)[..., None], img * .72 + np.array([10, 24, 28.]), img)
    K.floor(w, 'bath', x0, z0, x1, z1, K.rosette(['........', '.gg..gg.', '.g....g.', '...gg...', '...gg...', '.g....g.', '.gg..gg.', '........'], {'g': '5a9a94'}, 'd8dcd0', gk=.5), None, base='smooth_stone', wear=wet)
    K.skins(w, 'bath', x0, z0, x1, z1, K.Look(K.lime('e8ebe2', 'c8d0c4'), K.tilework(['bbbbbbbb', 'b......b', 'b..bb..b', 'b.bwwb.b', 'b.bwwb.b', 'b..bb..b', 'b......b', 'bbbbbbbb'], {'b': '4a90a8', 'w': 'e8c860'}, 'eef2ee', 'b0bcb8'), 32, None, rail='2f6a80', skirt='4a6a6a', cornice='dde2d8', casing='6a5a44', age=.8), h=h)
    # tank of two by three with a wall one block high, water standing still
    w.fill(40, Y, 0, 43, Y, 2, 'smooth_stone'); w.fill(40, Y, 0, 42, Y, 1, 'smooth_stone'); w.fill(40, 70, -1, 43, 70, 2, 'smooth_stone'); w.fill(40, 69, 0, 42, 69, 2, 'smooth_stone'); w.fill(40, 70, 0, 42, 70, 2, 'water'); w.fill(43, 70, -1, 43, 70, 2, 'smooth_stone'); w.fill(40, 70, -1, 43, 70, -1, 'smooth_stone')
    K.sheet(w, 'tank_n', 42, 70.5, -1.0, 4, 1, art.tank_side(3), 180, vr=.8); K.sheet(w, 'tank_e', 44.0, 70.5, 1.0, 4, 1, art.tank_side(5), -90, vr=.8); K._lay(w, 'tank_rim', 40, -1.05, 44.05, 3, art.tank_rim(), 71, .035, 1., [(40, -1.05, 44.05, .02), (42.98, .02, 44.05, 3)])
    art.shaft(w, 'sun_bath', 42.55, 69.95, -2.0, 1.9, 7.2, .8); K.sheet(w, 'sun_spot', 42.5, 70.012, -2.05, 1.7, 1.6, lambda d, W, Hh, im: d.ellipse((1, 1, W - 2, Hh - 2), fill=(255, 248, 214, 70)), 0, True, thick=.02); w.w.ents[-1]['brightness'] = {'sky': 15, 'block': 15}
    H.put(w, 43.5, Y + 1, .6, 'gourd', 60); H.put(w, 45.35, Y, -.2, 'washing', 90, .85); H.put(w, 45.5, Y, 2.0, 'washstand:sky', 90)
    for x, y, z, yw, pt in ((44.6, Y, 1.2, 40, 0), (42.2, Y, -2.2, -70, 0), (41.4, Y + 1, -.55, 100, 0)): B_(w, x, y, z, 'scorpion', yw, .15)
    for x, y, z, yw, pt in ((40.03, 72.6, .8, -90, 90), (45.97, 72.9, -1.6, 90, 90), (42.4, 73.3, 2.97, 180, 90)): w.prop(x, y, z, 'scorpion', .15, yw, pt, '{view_range:.4f}')
    # the hole: broken boards, sky, tiles and a hat on the floor
    w.clear(42, 74, -3, 43, 80, -2); w.set(42, 75, -4, 'spruce_slab[type=top]'); w.set(44, 74, -2, 'air'); light(w, (42, 73, -2), level=11); H.put(w, 42.7, Y, -2.6, 'broken_tiles', 20); w.emit(42.9, 74, -2.4, 'dust{color:[0.9,0.85,0.7],scale:0.5}', (.5, .6, .5), 0, 1, 14, 10)
    with K.melted(w, 'bath'): F.ladder_towel(w, 40, Y, -4, 'south'); F.wall_lamp(w, 45, 72, 2, 'north', 'oil')
    K.sheet(w, 'sign_bath', 44.75, 72.55, -3.985, 1.1, .9, _board('看人洗澡者\n后果自负\n瓦已数过', 'e4e8dc', '244a5a', ('ESPIAR EL BAÑO', TIMES, 12), ('corre por su cuenta.', SLAB, 11), 3, ('Las tejas', SLAB, 12), ('están contadas.', SLAB, 12)), 0, res=100); A_(w, 40.6, Y, -2.2, 'chamberpot', 30)
    light(w, (44, 73, 1), (41, 73, 1), level=10); light(w, (44, 73, -4), level=8); w.sound_spot(42, 71, 1, 'place.river', 600, 5, .15)


@room
def saints(w):
    """Christmas presents from a father-in-law: nine saints and then himself."""
    x0, z0, x1, z1, h = ROOM['saints']
    K.floor(w, 'saints', x0, z0, x1, z1, K.rosette(['bbbbbbbb', '........', 'bbbbbbbb', '........', 'bbbbbbbb', '........', 'bbbbbbbb', '........'], {'b': '6a2a34'}, 'cbbd9c'), K.strip(['g', 'g', '.', 'g', '.', '.'], {'g': 'b8902e'}, '4a1c26'), 7, 'b8902e', base='red_terracotta')
    K.skins(w, 'saints', x0, z0, x1, z1, K.Look(K.paper(STAR, {'x': 'd8b04a'}, '22305c', 14, 14), K.panels('5a2028', '34101a', '8a3a40', 16), 18, K.paper(CROWN, {'x': 'e0b84a'}, '18224a', 8, 8, False), 9, rail='d8a83a', skirt='220a10', cornice='d8b04a', casing='3a1816', bead='d8a83a'), h=h)
    for k, (n, x) in enumerate((('michael', 86.8), ('bishop', 88.9), ('lucy', 90.0 + .95))): H.put(w, x, Y + .5, 2.35, 'saint:' + n, 180 + (k - 1) * 8, 1.02)
    w.fill(86, Y, 2, 91, Y, 2, 'dark_oak_slab'); B_(w, 87.86, Y + .5, 2.4, 'saint_joseph_whole', 180); B_(w, 89.95, Y + .5, 2.4, 'virgin', 180); H.put(w, 91.4, Y, -.2, 'saint:sebastian', 90); H.put(w, 86.55, Y, .55, 'saint:rita', -90)
    H.put(w, 86.85, Y, -2.0, 'lead_box', -90, 1.0); A_(w, 91.45, Y, -2.5, 'trunk_stack', 90, .62); w.set(91, Y, -4, 'barrel[facing=up]'); K.sheet(w, 'label_box', 91.5, 71.0, -3.5, .9, .4, _board('圣诞快乐\n岳父', 'eadcb0', '5a1018', ('FELIZ NAVIDAD', TIMES, 13), ('Su suegro', HAND, 14)), -20, True, res=120)
    with K.melted(w, 'saints'): F.candle_stand(w, 88, Y, 1, 'north'); F.candle_stand(w, 90, Y, 1, 'north'); F.curtains(w, 88, Y, 2, 'north', 6, 4, 'purple', .72, False)
    people.put(w, 88.6, Y, -.9, 'child_girl', 95, pose='crouching'); people.put(w, 90.1, Y, -.6, 'child_boy', 8)
    w.painting(91, 72, -3, 'west', 'macondo:saint_b'); light(w, (88, 71, 1), (90, 71, 1), level=11); light(w, (88, 73, -2), (90, 73, -3), (87, 73, 1), level=9); w.emit(89, 72, 1.6, 'smoke', (1.4, .2, .1), 0, 1, 16, 12)
    K.sheet(w, 'sign_saints', 90.4, 72.5, -3.985, 1.1, .62, _board('玻璃眼睛\n夜里也看', 'e8d8a8', '3a1018', ('OJOS', TIMES, 14), ('DE VIDRIO', TIMES, 14), ('De noche también ven.', SLAB, 11)), 0, res=114)


@room
def gaston(w):
    """Amaranta Ursula and Gaston, with a velocipede and a plane that is always in the next post."""
    x0, z0, x1, z1, h = ROOM['gaston']
    K.floor(w, 'gaston', x0, z0, x1, z1, K.planks('d0a870', 'b48a54', 6, 'z', 60), K.strip(['d', 'l', 'd', '.'], {'d': '5a3a20', 'l': 'e8cc98'}, 'c09a64'), 5, None, base='oak_planks')
    K.skins(w, 'gaston', x0, z0, x1, z1, K.Look(K.paper(['..b.....', '.bbb....', '..b...w.', '.....www', '......w.'], {'b': '7ab0b8', 'w': 'f0c080'}, 'e8efe4', 14, 12), K.lime('f0b070', 'e4a05e'), 14, K.paper(['oo..', '..oo'], {'o': '3a7a88'}, 'e8efe4', 4, 4, False), 4, rail='3a7a88', skirt='3a5a60', cornice='ffffff', casing='f4f0e4', ao=.12), h=h)
    w.clear(99, 71, -2, 99, 72, -1); [w.set(99, y, z, 'white_stained_glass_pane') for y in (71, 72) for z in (-2, -1)]; H.put(w, 98.99, Y + 1.72, -1, 'drapes:mint:open:ochre:1:32', 90, on='wall')
    H.put(w, 97.2, Y, 1.7 - .2, 'bed_iron:mint:quilt:open:brass:26', 180); H.bar(w, 96, 1, 97, 2, Y); H.put(w, 95.7, Y, 2.55, 'nightstand:candle:white', 180, .9); H.put(w, 94.1, Y, 2.0, 'modern_trunk', 180); H.put(w, 93.9, Y, -2.2, 'plane_desk', -90); people.put(w, 94.95, Y, -2.2, 'gaston', 88, pitch=24)
    B_(w, 97.7, Y, -3.4, 'bicycle', 82); H.put(w, 93.25, Y, -.1, 'propeller', -90); w.prop(95.6, 73.1, -1.6, 'aeroplane_toy', .42, 130, 0, '{view_range:.6f}'); A_(w, 98.4, Y, .2, 'bird_cage_tall', 0)
    K.sheet(w, 'planb', 93.02, 72.8, -2.4, 1.7, 1.1, _blueprint, -90, frame='8a6a3c'); K.sheet(w, 'planc', 94.7, Y, -.6, .9, .62, _blueprint, 35, True); w.painting(95, 72, z1, 'north', 'macondo:butterflies_case'); H.put(w, 95.9, Y, 0.0, 'hat_boxes', 40, .62); K.rug(w, 'gaston', 95.1, -2.8, 97.7, -.3, 'kilim', ('e8a860', '3a7a88', 'f0ead8', 'd86a4a', '8ab8b0'))
    w.prop(94.0, 71.16, -3.0, 'hat_panama', .6, 60, 0, '{view_range:.5f}'); K.sheet(w, 'ribbon_leash', 95.6, Y, -1.5, 1.8, .7, _leash, -20, True)
    with K.melted(w, 'gaston'): F.fan(w, 96, Y + h - 1, -1); K.sheet(w, 'sign_gaston', 96.9, 72.4, -3.985, 1.35, .9, _board('飞机已寄出\n寄到了哪里\n正在查询', 'f0ead0', '24485a', ('EL AEROPLANO', SLABB, 14), ('YA SALIÓ', SLABB, 14), 2, ('Adónde llegó,', SLAB, 12), ('se está averiguando.', SLAB, 12)), 0, res=92)
    light(w, (96, 73, -2), level=13); light(w, (94, 73, -3), (94, 73, 1), (98, 73, 1), (98, 73, -3), level=11)


def _blueprint(d, W, Hh, im):
    c = '#dce8f4'; d.rectangle((0, 0, W, Hh), fill='#1f4a80'); [d.line((x, 0, x, Hh), fill='#2a5890') for x in range(0, W, 5)]; [d.line((0, y, W, y), fill='#2a5890') for y in range(0, Hh, 5)]; y = Hh // 2; d.rectangle((6, y - 3, W - 12, y + 2), outline=c); d.rectangle((11, 3, 17, Hh - 4), outline=c); d.rectangle((20, 5, 25, Hh - 6), outline=c); d.rectangle((W - 15, y - 6, W - 11, y + 5), outline=c); d.line((3, y - 5, 3, y + 4), fill=c); d.line((30, 5, W - 6, 5), fill=c); d.line((30, 3, 30, 7), fill=c); d.line((W - 6, 3, W - 6, 7), fill=c)


def _leash(d, W, Hh, im):
    p = [(2 + i * (W - 6) / 9, Hh / 2 + math.sin(i * 1.3) * Hh * .34) for i in range(10)]; d.line([(a, b) for a, b in p], fill='#c02a4a', width=3); d.line([(a, b - 1) for a, b in p], fill='#e86a84'); d.ellipse((W - 9, Hh / 2 - 5, W - 1, Hh / 2 + 4), outline='#c02a4a', width=2)


@room
def girls(w):
    """Sixty-eight schoolgirls and four nuns; this is one corner of them."""
    x0, z0, x1, z1, h = ROOM['girls']
    K.floor(w, 'girls', x0, z0, x1, z1, K.rosette(['ggggwwww', 'ggggwwww', 'ggggwwww', 'ggggwwww', 'wwwwgggg', 'wwwwgggg', 'wwwwgggg', 'wwwwgggg'], {'g': '8a9a8c', 'w': 'e4e2d4'}, 'e4e2d4', gk=.2), None, base='smooth_stone', worn=[(91, 10), (91, 8), (91, 6), (94, 7)])
    K.skins(w, 'girls', x0, z0, x1, z1, K.Look(K.lime('f0eee0', 'dcdcc8'), K.lime('9ab4a4', '86a090'), 20, None, rail='5a7a6a', skirt='4a5a50', cornice=None, casing='6a5a44', age=.2), h=h)
    for k, z in enumerate((4.75, 6.05, 7.35, 8.65)): H.put(w, 89.0, Y, z, f'cot:{("grey", "blue", "wine", "grey")[k]}:{k % 4}', -90, .96); (k != 2) and H.put(w, 93.55 + .0, Y, z, f'cot:{("blue", "grey", "ochre", "wine")[k]}:{(k + 1) % 4}', 90, .8)
    H.put(w, 91.1, Y, 4.6, 'school_things', 0, .8); H.put(w, 93.8, Y, 10.2, 'school_things', 180, .8); people.put(w, 91.3, Y, 6.2, 'nun', 20); people.put(w, 90.5, Y, 8.6, 'child_girl', 160); people.put(w, 91.9, Y, 7.5, 'child_girl', -90); people.put(w, 92.6, Y, 7.3, 'child_girl', -90)
    with K.melted(w, 'girls'): F.crucifix(w, 91, 72, 4, 'south', 1.0); F.wall_lamp(w, 90, 72, 10, 'north', 'oil')
    K.sheet(w, 'sign_girls', 94.985, 72.75, 8.9, 1.5, .9, _board('夜壶在隔壁\n请排队\n哭要小声', 'f0ecd8', '24405a', ('BACINILLAS', SLABB, 14), ('AL LADO', SLABB, 14), ('Hagan fila.', SLAB, 12), ('Lloren pasito.', HAND, 13)), 90, res=84); w.painting(88, 72, 6, 'east', 'macondo:saint_b'); H.put(w, 88.5, Y, 10.2, 'nightstand:bible:oak', 180)
    H.put(w, 91.5, Y + h - 1, 7.2, 'lamp_hang', 0, .8, on='ceiling'); light(w, (91, 73, 7), level=13); light(w, (89, 73, 5), (93, 73, 5), (89, 73, 9), (93, 73, 9), level=11)
    H.put(w, 91.4, 74.0, 4.4, 'uniform_line', 0, 1.0, 'ceiling')
    [H.put(w, x, Y, z, 'school_things', a, .72) for x, z, a in ((90.5, 9.9, 160), (88.35, 5.4, 60))]; w.prop(89.0, 73.6, 7.3, 'mosquito_net', .8, 0, 0, '{view_range:.6f}'); A_(w, 93.9, Y, 9.55, 'suitcase', 70); A_(w, 94.4, Y, 6.7, 'suitcase', 95, .55)


@room
def pots(w):
    """Seventy-two, bought on one day, all but one thrown out later."""
    x0, z0, x1, z1, h = ROOM['pots']
    K.floor(w, 'pots', x0, z0, x1, z1, K.bricks('a07a5c', '7c5a42', '5c4434', 16, 8), None, base='packed_mud'); K.skins(w, 'pots', x0, z0, x1, z1, K.Look(K.lime('d8d2c0', 'bcb49c'), None, rail=None, skirt='6a5a48', cornice=None, casing='6a4a2c', age=.7), h=h)
    for k, (x, z, yw) in enumerate(((98.68, 5.0, 90), (98.68, 6.95, 90), (98.68, 8.9, 90), (96.32, 5.0, -90), (96.32, 9.3, -90), (97.5, 10.68, 180))): H.put(w, x, Y, z, f'potrack:{k + 1}', yw, 1.0)
    H.bar(w, 98, 4, 98, 9, Y, Y + 1); H.bar(w, 96, 4, 96, 5, Y, Y + 1); H.bar(w, 96, 9, 98, 10, Y, Y + 1); w.mark('chamber_pots', 97.5, Y, 7.5); K.sheet(w, 'sign_pots', 97.5, 72.6, 4.02, 1.5, .9, _board('七十二只\n一个晚上\n用完请刷', 'f0ecd8', '3a2416', ('72 BACINILLAS', SLABB, 14), ('para una sola noche', SLAB, 12), 2, ('Úsela y lávela.', HAND, 14)), 0, res=84)
    H.put(w, 97.3, Y + h - 1, 7.3, 'lamp_hang', 0, .7, on='ceiling'); light(w, (97, 73, 7), level=13); light(w, (97, 73, 4), (97, 73, 9), level=9)


# ------------------------------------------------------------------ the founder's dream
@room
def dream(w):
    """Seven rooms that are one room.  In the fifth he sat down."""
    def virgin(d, W, Hh, im): d.rectangle((0, 0, W, Hh), fill='#d8c48c'); d.ellipse((3, 2, W - 4, Hh - 3), fill='#eadfb0'); d.polygon([(W // 2, 5), (W // 2 - 5, Hh - 3), (W // 2 + 5, Hh - 3)], fill='#3a5aa0'); d.ellipse((W // 2 - 2, 4, W // 2 + 2, 8), fill='#f0c8a8'); d.rectangle((W // 2 - 1, 9, W // 2 + 1, Hh - 4), fill='#e8a0a8')
    L = K.Look(K.lime('efece2', 'dedacb', .7), None, rail=None, skirt='b8b0a0', cornice=None, casing='cfc8b8', ao=.2)
    for i in range(7):
        x0, z0, x1, z1, h = ROOM[f'dream{i}']
        K.floor(w, f'dream{i}', x0, z0, x1, z1, K.cement('cfcabd', 'bdb7a8'), None, base='smooth_stone'); K.skins(w, f'dream{i}', x0, z0, x1, z1, L, h=h)
        H.put(w, 28.62, Y, z0 + 1.35, 'bed_iron:white:plain:made:iron', 0); H.bar(w, 28, z0, 28, z0 + 1, Y); A_(w, 31.4, Y, z0 + 2.7, 'wicker_rocking_chair', 100, .68); K.sheet(w, 'virgin_small', 28.7, 72.0, z1 + .985, .42, .54, virgin, 180, frame='4a2c1c')
        H.put(w, 28.4, Y, z1 + .58, 'nightstand:candle:walnut', 180, .9); light(w, (28, 71, z1), level=11); light(w, (30, 73, z0 + 1), level=9)
    x0, z0, x1, z1, h = ROOM['dream4']; people.put(w, 28.95, Y + .62, z0 + 1.7, 'jose_arcadio_old', -90, sit=True); w.mark('dream_room', 30.5, Y, z0 + 2.2)
    K.floor(w, 'dream_out', 28, 20, 31, 20, K.cement('cfcabd', 'bdb7a8'), None, base='smooth_stone'); w.fill(28, 74, 20, 31, 74, 20, 'pale_oak_planks'); K.skins(w, 'dream_out', 28, 20, 31, 20, L, h=4); K.sheet(w, 'sign_dream', 28.9, 71.75, 20.01, 1.0, .62, _board('不是这一间\n再走一遍', 'eee6cc', '3a2416', ('NO ES', SLABB, 14), ('ESTE CUARTO', SLABB, 14), ('Vuelva a empezar.', SLAB, 12)), 0, res=120); light(w, (30, 72, 20), level=9); K.sheet(w, 'virgin_small', 31.98, 71.9, 20.5, .42, .54, virgin, 90, frame='4a2c1c')



def _score(d, W, Hh, im):
    """A page of music with the notes in the order the founder put them back."""
    d.rectangle((0, 0, W, Hh), fill='#f0e6cc'); r = np.random.default_rng(7)
    for k in range(3):
        y = 4 + k * 9; [d.line((2, y + i * 1.5, W - 3, y + i * 1.5), fill='#a89a80') for i in range(4)]
        for i in range(9): x, q = 4 + i * 4, y + r.integers(-2, 6); d.ellipse((x, q, x + 1.6, q + 1.4), fill='#2a1c14'); d.line((x + 2, q, x + 2, q - 4 if i % 2 else q + 5), fill='#2a1c14')


def _still(d, W, Hh, im):
    """Still life: parrot tulip, pineapple, a knife over the edge."""
    d.rectangle((0, 0, W, Hh), fill='#2a1c16'); d.rectangle((0, Hh * .68, W, Hh), fill='#5a3a24'); d.ellipse((6, Hh * .42, 18, Hh * .76), fill='#c8862c'); [d.line((8, y, 16, y + 2), fill='#8a5418') for y in range(int(Hh * .46), int(Hh * .74), 3)]; [d.line((12, Hh * .44, 12 + k * 3, Hh * .2), fill='#4a7a3a', width=2) for k in (-2, -1, 0, 1, 2)]
    d.ellipse((20, Hh * .54, 29, Hh * .8), fill='#a8322c'); d.ellipse((26, Hh * .6, 33, Hh * .82), fill='#d8a23a'); d.point((23, int(Hh * .6)), fill='#f0b0a0'); d.line((24, Hh * .86, W - 3, Hh * .78), fill='#d8dce0', width=2); d.rectangle((31, Hh * .26, 36, Hh * .7), fill='#3a5a8a'); [d.ellipse((30 + k * 2, Hh * .14 + k % 2 * 3, 34 + k * 2, Hh * .26 + k % 2 * 3), fill=c) for k, c in enumerate(('#e07a8a', '#f4e8d0', '#c8344a'))]


def _rome(d, W, Hh, im):
    """Engraving of a dome he said he saw every day."""
    d.rectangle((0, 0, W, Hh), fill='#e0cfa4'); i = '#5a4028'; m = W // 2; g = Hh - 5; d.line((2, g, W - 3, g), fill=i); d.rectangle((m - 8, g - 9, m + 8, g), outline=i); [d.line((x, g - 9, x, g), fill=i) for x in range(m - 6, m + 8, 3)]; d.pieslice((m - 7, g - 19, m + 7, g - 3), 180, 360, outline=i, fill='#cbb888'); d.line((m, g - 19, m, g - 23), fill=i); d.line((m - 1, g - 22, m + 1, g - 22), fill=i); [d.line((x, g, x, g - 5), fill=i) for x in (4, 7, W - 7, W - 5)]; [d.point((6 + k * 5, 5 + k % 3), fill=i) for k in range(5)]


def _palm(d, W, Hh, im):
    m = W // 2; d.line((m, 2, m, Hh - 2), fill='#b89a50', width=3); d.line((2, Hh // 3, W - 3, Hh // 3), fill='#c8aa60', width=3); d.line((m - 1, 2, m - 1, Hh - 2), fill='#e0c880'); d.rectangle((m - 2, Hh // 3 - 2, m + 2, Hh // 3 + 2), fill='#8a6a30')


# ------------------------------------------------------------------ what everybody has just put down: name, x, y (None = floor), z, yaw, scale, on
_W = 'wall'
TRACES = dict(
    zaguan=[('hooks:keys', 61.02, 72.6, -12.55, -90, None, _W), ('newspaper', 61.5, 70.55, -10.5, -80), ('left:boots', 61.45, None, -12.9, -80), ('wall_piece:umbrellas', 64.98, 72.35, -10.45, 90, .8, _W)],
    sala=[('bell_pull', 70.55, 72.3, -9.02, 180, None, _W), ('ashtray', 72.62, 70.61, -12.2, 30), ('floor_things:petals', 67.0, None, -13.9, 0, .6), ('small_frames:1', 75.98, 73.1, -13.9, 90, None, _W), ('shawl:white:sprig:rose', 73.7, 71.18, -9.75, 170, .6), ('left:fan', 71.75, 70.61, -11.75, 30)],
    sala2=[('dead_bird', 71.1, 71.14, -.75, 200), ('knick_shelf:1', 72, 72.5, -8, 0, None, _W), ('floor_things:nails', 73.2, None, -1.4, 0), ('small_frames:2', 67.2, 72.9, .985, 180, None, _W), ('broom', 75.97, None, -5.4, 90), ('left:chocolate', 66.55, 70.79, -3.25, 60, .6), ('shawl:green:stripe:white', 72.6, 70.62, -5.2, 60, .55)],
    dining=[('bell_pull', 66.02, 72.3, 4.4, -90, None, _W), ('small_frames:3', 78.98, 72.8, 8.5, 90, None, _W), ('wall_piece:horns', 74.32, 72.85, 2.0, 0, .9, _W), ('knick_shelf:1', 78.98, 72.2, 3.9, 90, None, _W)],
    kitchen=[('hooks:aprons', 51.98, 72.2, 8.35, 90, .9, _W), ('broom', 49.15, None, 10.97, 180), ('knick_shelf:3', 41.02, 72.7, 9.4, -90, None, _W), ('left:guava', 43.9, 71.05, 7.95, 30), ('floor_things:nails', 47.0, None, 9.3, 0, .5)],
    granary=[('hooks:nets', 59.98, 72.4, 9.0, 90, None, _W), ('floor_things:nails', 55.6, None, 9.5, 0), ('knick_shelf:3', 53.02, 73.6, 5.4, -90, None, _W), ('left:boots', 54.3, None, 10.55, 190)],
    passage=[('watering_can', 63.5, None, 10.4, 30), ('shawl:brown:stripe:ochre', 61.6, 70.56, 9.6, -90, .6), ('wall_piece:turtle', 64.98, 72.3, 9.0, 90, .8, _W), ('left:guava', 61.5, 70.56, 8.3, -100, .7)],
    ursula=[('slippers:violet', 84.45, None, 9.4, 100), ('hooks:coats', 80.02, 72.4, 4.9, -90, .9, _W), ('small_frames:4', 81.9, 73.3, 10.98, 180, .8, _W), ('left:thread', 84.45, 71.36, 7.75, 40, .5)],
    lab=[('floor_things:papers', 34.7, None, -12.2, 0), ('knick_shelf:2', 33.02, 71.6, -9.7, -90, .8, _W), ('shawl:brown:plain', 33.6, 71.05, -11.0, -90, .5), ('floor_things:nails', 37.2, None, -13.0, 40, .6)],
    workshop=[('floor_things:nails', 37.9, None, 8.6, 0), ('hooks:coats', 39.0, 72.6, 10.98, 180, .9, _W), ('left:poems', 33.62, 70.5, 8.75, 20, .6), ('ashtray', 33.35, 71.06, 9.95, 0), ('left:boots', 34.55, None, 8.2, -80), ('knick_shelf:2', 33.02, 73.2, 6.0, -90, .8, _W)],
    melquiades=[('knick_shelf:2', 44.7, 72.6, 15, 0, None, _W), ('hooks:coats', 45.98, 72.6, 19.9, 90, .7, _W)],
    old=[('floor_things:papers', 34.6, None, 18.7, 0), ('floor_things:nails', 37.0, None, 16.6, 0)],
    lobby_w=[('wall_piece:keys', 39.4, 72.5, 12.01, 0, None, _W), ('watering_can', 45.4, None, 13.55, 200), ('left:gloves', 39.5, 70.59, 13.45, 160, .7)],
    dolls=[('floor_things:toys', 37.0, None, -2.7, 0), ('knick_shelf:4', 38.98, 72.7, .3, 90, None, _W), ('slippers:rose', 34.75, None, .6, 90, .5), ('small_frames:5', 33.02, 73.3, .9, -90, .8, _W), ('floor_things:toys', 35.3, None, 1.3, 90, .6)],
    bath=[('slippers:sky', 44.3, None, .1, 30), ('hooks:aprons', 45.98, 72.7, -2.7, 90, .9, _W), ('floor_things:petals', 41.6, None, -1.9, 0, .5)],
    saints=[('floor_things:petals', 89.6, None, .7, 0), ('floor_things:nails', 88.2, None, -3.2, 0), ('small_frames:6', 86.02, 73.2, -1.3, -90, .8, _W)],
    gaston=[('floor_things:papers', 95.0, None, -1.2, 0), ('slippers:mint', 95.75, None, 1.2, 90), ('knick_shelf:2', 93.02, 72.9, .9, -90, None, _W), ('ashtray', 93.55, 70.9, -1.6, 0), ('small_frames:7', 98.35, 73.2, -3.98, 0, .7, _W), ('shawl:mint:stripe:white', 97.6, 70.72, .4, 0, .7)],
    girls=[('slippers:grey', 90.3, None, 5.4, 60, .5), ('slippers:blue', 90.3, None, 6.7, 100, .5), ('slippers:wine', 92.4, None, 8.7, -60, .5), ('hooks:coats', 88.02, 72.6, 9.1, -90, .8, _W), ('wall_piece:bell', 94.98, 72.9, 5.3, 90, 1.1, _W)],
    pots=[('broom', 96.03, None, 7.9, -90), ('left:ticket', 97.3, None, 6.2, 30)],
    twins=[('floor_things:toys', 41.6, None, -12.75, 0, .6), ('floor_things:toys', 44.4, None, -12.75, 0, .6), ('slippers:blue', 41.45, None, -13.7, 90, .5), ('slippers:red', 44.55, None, -13.7, -90, .5), ('hooks:nets', 45.98, 72.5, -11.4, 90, .8, _W), ('small_frames:8', 41.2, 73.0, -9.02, 180, .8, _W)],
    segundo=[('ashtray', 48.4, 70.86, -12.95, 40), ('slippers:green', 50.55, None, -14.1, 80), ('hooks:coats', 52.98, 72.6, -12.7, 90, .9, _W), ('floor_things:papers', 49.8, None, -10.6, 0, .7), ('shawl:red:lattice:ochre', 51.6, 70.75, -12.95, 10, .7), ('small_frames:9', 47.02, 73.2, -10.7, -90, .8, _W)],
    amaranta=[('floor_things:sewing', 56.4, None, -11.3, 0), ('shawl:black:plain', 54.75, 70.72, -12.9, 0, .7), ('slippers:lilac', 55.55, None, -13.4, 90), ('slippers:white', 58.4, None, -13.7, -80), ('small_frames:5', 54.02, 73.2, -11.0, -90, .8, _W), ('knick_shelf:1', 59.98, 73.4, -13.0, 90, .8, _W)],
    meme=[('slippers:rose', 81.05, None, -13.7, 80), ('shawl:mint:plain', 78.4, 70.6, -13.5, 100, .55), ('small_frames:6', 82.98, 73.0, -13.6, 90, .85, _W), ('floor_things:papers', 80.6, None, -12.3, 0, .6), ('knick_shelf:1', 77.02, 72.9, -14.3, -90, .8, _W)],
    fernanda=[('bell_pull', 90.98, 72.4, -14.0, 90, .9, _W), ('small_frames:7', 85.2, 73.0, -9.02, 180, .85, _W), ('slippers:violet', 88.4, None, -11.6, 70), ('floor_things:petals', 85.2, None, -12.8, 0, .7), ('shawl:black:brocade:violet', 88.9, 70.95, -12.4, 90, .6)],
    pope=[('slippers:red', 96.5, None, -11.7, 90), ('bell_pull', 98.98, 72.4, -10.9, 90, .9, _W), ('shawl:wine:brocade:gold', 92.9, 70.75, -12.5, -90, .55), ('floor_things:papers', 94.4, None, -12.3, 30, .6), ('small_frames:3', 97.1, 73.3, -15.98 + .98, 0, .7, _W)],
    hall_w=[('hooks:coats', 34.2, 72.5, -5.02, 180, .95, _W), ('small_frames:8', 34.2, 72.9, -7.99, 0, None, _W), ('wall_piece:horns', 45.0, 72.8, -7.99, 0, .9, _W), ('left:cards', 39.9, 70.56, -5.5, 180, .7), ('slippers:ochre', 42.0, None, -5.6, 100, .5)],
    hall_e=[('wall_piece:font', 85.7, 71.75, -7.99, 0, .95, _W), ('wall_piece:bell', 94.35, 73.4, -7.99, 0, 1.1, _W), ('small_frames:9', 97.4, 72.9, -7.99, 0, None, _W), ('left:missal', 90.45, 70.62, -5.5, 170, .6), ('floor_things:petals', 80.5, None, -5.6, 0, .7), ('wall_piece:mirror', 91.0, 73.0, -5.02, 180, 1.1, _W), ('niche:rita', 98.98, 72.7, -7.0, 90, .95, _W)],
    gallery=[('watering_can', 51.2, None, -5.55, 60), ('wall_piece:tiple', 58.3, 72.5, -7.95, 0, 1., _W), ('left:cards', 52.6, 70.55, -7.6, 10, .7), ('left:chocolate', 54.68, 70.79, -7.62, 0, .6)],
    porch=[('watering_can', 58.7, None, 14.4, 60), ('floor_things:sewing', 56.6, None, 14.3, 0, .7), ('laundry', 48.2, None, 12.45, 0, .8), ('floor_things:petals', 53.4, None, 14.4, 0, .7), ('floor_things:petals', 68.6, None, 14.3, 50, .7), ('shawl:black:plain', 56.65, 70.6, 12.5, -20, .55), ('left:chocolate', 70.55, 70.78, 14.2, -90, .6), ('hooks:aprons', 51.7, 72.5, 12.02, 0, .9, _W), ('small_frames:2', 63.2 + 5.4, 72.9, 12.02, 0, .8, _W)],
    sunk1=[('floor_things:papers', 83.6, None, 17.4, 0, .8), ('slippers:ochre', 82.5, None, 16.0, 70), ('shawl:ochre:knit:wine', 84.9, None, 18.4, 0, .6)],
)


def traces(w, names):
    for n in names:
        for t in TRACES.get(n, ()):
            q, x, y, z, yaw, *r = t; H.put(w, x, y or Y, z, q, yaw, r[0] if r else None, r[1] if len(r) > 1 else 'floor')
