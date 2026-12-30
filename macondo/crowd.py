"""The people of the map as entities of the mod (macondo:person), and everything the mod needs to draw them.

    people, count = objects.settle(w); w.ents += crowd.convert(people)
    modpack.write(folder, used + crowd.shapes_needed(people)); crowd.write(folder, people)          # in this order: write() adds to the atlas list

convert turns the mannequins of the generator into persons that stand, sit, crouch, lie or swim in exactly the same place.
write puts the skins (with closed eyelids in the unused corner of the sheet), the cast list, the album's pages and its icon into the mod.
"""
import json
import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import catalog, nbt, people as P, quotes, rp, shapes, turks_people, west_people, zone_railway_people  # noqa: F401  (the last two fill P.PEOPLE)

SKINS = os.path.join(rp.NS, 'textures', 'entity', 'people')
_S = lambda *ids: list(ids)
# the album: (letter on the tab, title, a line at the foot of the page, at most 14 letters, who)
ALBUM = [
    ('一', '布恩迪亚家 · 第一代', '走了两年多，停在一条河边。', _S('jose_arcadio_young', 'jose_arcadio_old', 'ursula_young', 'ursula', 'ursula_blind')),
    ('二', '第二代', '上校不肯照相，这两张不算。', _S('jose_arcadio_giant', 'rebeca', 'rebeca_old', 'aureliano_colonel', 'aureliano_old', 'remedios_moscote', 'amaranta')),
    ('四', '第四代', '双胞胎谁是谁，葬礼上也没分清。', _S('remedios_beauty', 'aureliano_segundo', 'jose_arcadio_segundo', 'fernanda')),
    ('五', '第五代，第六代', '第七代太小，照相时一直在动。', _S('meme', 'mauricio_babilonia', 'amaranta_ursula', 'gaston', 'aureliano_babilonia', 'nigromanta')),
    ('客', '算半个家里人', '吃饭时要多摆几副盘子。', _S('pilar_ternera', 'pilar_old', 'pietro_crespi', 'visitacion', 'petra_cotes', 'west_gerineldo')),
    ('吉', '吉卜赛人', '这一页是磁铁吸上去的。', _S('melquiades', 'gypsy_giant', 'gypsy_man', 'gypsy_woman', 'gypsy_man_b', 'gypsy_woman_b', 'gypsy_man_c', 'gypsy_woman_c', 'gypsy_man_d')),
    ('镇', '镇上有名有姓的', '有一位已经死了，不影响照相。', _S('apolinar_moscote', 'father_nicanor', 'west_priest', 'catarino', 'francisco_the_man', 'across_townsman_b_ghost', 'nun', 'wil_novice', 'west_singer_m', 'west_singer_w')),
    ('书', '书店和四个朋友', '书太多，后来带走了三箱。', _S('catalan_bookseller', 'mercedes_pharmacist', 'west_alvaro', 'west_german', 'west_alfonso', 'west_gabriel')),
    ('民', '镇民', '马孔多最多的就是他们。', _S('townsman_a', 'townswoman_a', 'townsman_b', 'townswoman_b', 'child_boy', 'child_girl', 'turks_man_white', 'turks_woman_red', 'turks_man_green', 'turks_woman_blue', 'turks_man_blue', 'turks_woman_violet',
                             'turks_boy_red', 'turks_girl_yellow', 'across_townsman_b_flour_man', 'across_townsman_b_painter')),
    ('街', '土耳其人大街', '小摆设换金刚鹦鹉，不退换。', _S('arab_merchant', 'turks_arab_b', 'turks_arab_c', 'turks_arab_d', 'turks_arab_e', 'turks_arab_old', 'west_jacob')),
    ('艺', '手艺和生意', '牙医拔牙不打麻药，请先付钱。', _S('west_tailor', 'west_cobbler', 'west_baker', 'west_printer', 'west_dentist', 'west_ironer', 'west_lawyer', 'west_clerk', 'west_matron', 'fat_matron')),
    ('车', '铁路', '火车十一点到。人一早就来了。', _S('rail_guard', 'rail_driver', 'rail_stoker', 'rail_clerk', 'rail_telegraph', 'rail_porter', 'rail_mail', 'rail_lampman', 'rail_signal', 'rail_walker', 'rail_waiter', 'rail_cook', 'rail_washer', 'rail_widow', 'rail_drummer',
                             'rail_beggar', 'rail_beggar_w')),
    ('蕉', '香蕉公司', '公司否认有过这一页。', _S('mr_brown', 'mr_herbert', 'worker', 'worker_woman')),
    ('兵', '当兵的', '三十二场仗，一张合影。', _S('officer', 'soldier', 'west_defender', 'west_veteran'))]
# what stands under a picture where the name alone would not tell people apart
CAPTIONS = {'ursula_young': '年轻时的乌尔苏拉', 'jose_arcadio_old': '栗树下的何塞·阿尔卡蒂奥', 'ursula_blind': '百岁之后的乌尔苏拉', 'jose_arcadio_giant': '何塞·阿尔卡蒂奥', 'rebeca_old': '独居多年的丽贝卡', 'aureliano_old': '晚年的上校', 'pilar_old': '一百四十五岁的庇拉尔', 'meme': '梅梅',
            'gypsy_man_b': '变戏法的吉卜赛人', 'gypsy_man_c': '卖地图的吉卜赛人', 'gypsy_man_d': '看冰的吉卜赛人', 'gypsy_woman_b': '算命的吉卜赛女人', 'gypsy_woman_c': '吹笛子的吉卜赛女人', 'across_townsman_b_ghost': '普鲁邓希奥·阿基拉尔', 'townsman_a': '戴草帽的镇民', 'townsman_b': '年轻镇民',
            'townswoman_a': '去望弥撒的太太', 'townswoman_b': '赶集的女人', 'turks_man_white': '穿白外套的镇民', 'turks_man_green': '穿绿衬衫的镇民', 'turks_man_blue': '穿蓝衬衫的镇民', 'turks_woman_red': '红衣女人', 'turks_woman_blue': '蓝衣女人', 'turks_woman_violet': '紫衣女人',
            'turks_boy_red': '穿红衣服的男孩', 'turks_girl_yellow': '穿黄裙子的女孩', 'fat_matron': '法国女士', 'turks_arab_b': '卖布的阿拉伯人', 'turks_arab_c': '卖钟的阿拉伯人', 'turks_arab_d': '卖咖啡的阿拉伯人', 'turks_arab_e': '卖香料的阿拉伯人', 'rail_drummer': '带鼓的乐手'}
# who -> name, lines; places: other lines (and another name) in one part of the town; spots: for whoever stands or sits just there
LINES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lines.json')
_HATS = {i: v[4] for i, v in turks_people.WHO.items()}
# what nobody can speak of there: before the railway came, and under the four years of rain. {name: (parts of the town, pattern)}
UNHEARD = {'early': (('galleon', 'wilds', 'gypsies', 'village', 'southbank'), '火车|公司|香蕉|弥撒|神甫|昨晚|星期三|仗让|叫奥雷里亚诺的'), 'rain': (('rain',), '太阳|日头|影子|鞋好奇怪')}


def _files():
    """who -> file of the skin: the thin-armed one where there is one."""
    n = sorted(f[:-4] for f in os.listdir(SKINS) if not f.startswith('cape_')); return {i: i + '_slim' if i + '_slim' in n else i for i in n if not i.endswith('_slim')}


def _base(who):
    """The person of people.py whose face this one wears."""
    if who in P.PEOPLE: return who
    for s in ('across_', 'turks_', 'gypsy_'):
        if who.startswith(s):
            if s == 'turks_': return turks_people.WHO[who][0]
            return max((i for i in P.PEOPLE if who.removeprefix('across_').startswith(i)), key=len)
    return {'wil_novice': 'nun', 'yard_prudencio': 'townsman_b'}[who]


def _hand(h): return 'i/' + nbt.snbt(h)['id'][10:] if h and '{' in h else f'hold_{h}' if h else ''


def cast():
    """Everybody there is: who -> what the mod must know."""
    out = {}; words = json.load(open(LINES, encoding='utf-8'))
    for i, f in _files().items():
        b = _base(i); p = P.PEOPLE[b]; own = i == b; hat = p['hat'] if own else _HATS.get(i)
        out[i] = {'name': words[i]['name'], 'caption': CAPTIONS.get(i, p['zh'] if own else words[i]['name']), 'skin': f, 'slim': f.endswith('_slim'), 'scale': p['scale'], 'sit': bool(p['sit']), 'hat': f'hat_{hat}' if hat else '', 'hand': _hand(p['hand']) if own else '', 'cape': f'cape_{p["cape"]}' if p['cape'] else '', 'like': b}
    return out


# ---------------------------------------------------------------- the people of the world
_STANCE = {'standing': 'standing', 'crouching': 'crouching', 'sleeping': 'lying', 'swimming': 'swimming'}


def _voices(memo={}):
    """key -> lines: 'worker', 'worker/rain' for a part of the town, 'worker#3' for a single spot, 'worker!rain' for the general ones that fit there."""
    if not memo:
        for i, v in json.load(open(LINES, encoding='utf-8')).items():
            memo[i] = v['lines']; memo.update({f'{i}!{a}': l for a, (_, p) in UNHEARD.items() if len(l := [s for s in v['lines'] if not re.search(p, s)]) < len(v['lines'])}); memo.update({f'{i}/{p}': q['lines'] for p, q in v.get('places', {}).items() if 'lines' in q}); memo.update({f'{i}#{n}': q['lines'] for n, q in enumerate(v.get('spots', []))})
        quotes.voices(memo)
    return memo


def _voice(who, pos, home, memo={}):
    """(name, keys of the lines) of one person: those of the very spot first, then of the place, then the general ones. Who has a part of his own there says nothing else."""
    if not memo: memo.update(json.load(open(LINES, encoding='utf-8')))
    v = memo[who]; keys = []; n = next((n for n, q in enumerate(v.get('spots', [])) if math.dist(q['pos'], pos) < .15), None); parts = [(f'{who}#{n}', v['spots'][n])] if n is not None else []
    if home in v.get('places', {}): parts.append((f'{who}/{home}', v['places'][home]))
    for k, q in parts:
        if 'lines' in q: keys.append(k)
        if 'name' in q: return q['name'], ','.join(keys) or who
    for a, (homes, _) in UNHEARD.items():
        if home in homes and f'{who}!{a}' in _voices(): return v['name'], ','.join([*keys, *([f'{who}!{a}'] if _voices()[f'{who}!{a}'] else [])]) or who
    return v['name'], ','.join([*keys, who])


def _colour(e): return format(int(e['components']['minecraft:dyed_color']) & 0xFFFFFF, '06x')


def _worn(eq):
    """(hat, thing in the hand, coat) of a mannequin's equipment, as the mod names them."""
    hat = hand = coat = ''
    if 'head' in eq: m = str(eq['head'].get('components', {}).get('minecraft:item_model', '')); hat = m[8:] if m else '#' + _colour(eq['head'])
    if 'mainhand' in eq:
        m = str(eq['mainhand'].get('components', {}).get('minecraft:item_model', eq['mainhand']['id'])); hand = 'aim' if m == 'minecraft:air' else m[8:] if m.startswith('macondo:') else 'i/' + m[10:]
    if 'chest' in eq: coat = _colour(eq['chest'])
    return hat, hand, coat


def convert(people):
    """Entity NBT of the mod's persons, one for each mannequin (sitting ones ride on something, .6 of their size above their feet)."""
    out = []
    for e in people:
        sits = bool(e.get('Passengers')); m = e['Passengers'][0] if sits else e; pr = m['profile']; skin = str(pr['texture']).split('/')[-1]; k = next((float(a['base']) for a in m.get('attributes', []) if a['id'].endswith('scale')), 1.)
        hat, hand, coat = _worn(m.get('equipment') or {}); x, y, z = (float(v) for v in e['Pos']); yaw, pitch = (float(v) for v in m.get('Rotation', e.get('Rotation', [0, 0]))); stance = 'sitting' if sits else _STANCE[str(m['pose'])]
        d = {'id': 'macondo:person', 'Pos': [nbt.Double(x), nbt.Double(y - .6 * k * sits), nbt.Double(z)], 'Rotation': [nbt.Float(yaw), nbt.Float(pitch)], 'who': skin.removesuffix('_slim'), 'skin': skin, 'slim': nbt.Byte(str(pr.get('model', 'wide')) == 'slim'), 'scale': nbt.Float(k), 'stance': stance}
        home = str(e.get('_zone') or m.get('_zone') or ''); name, says = _voice(d['who'], (x, y, z), home)
        for n, v in (('name', name), ('says', says), ('hat', hat), ('hand', hand), ('cape', str(pr.get('cape', '')).split('/')[-1]), ('coat', coat), ('home', home)):
            if v: d[n] = v
        tags = [*e.get('Tags', []), *(m.get('Tags', []) if sits else [])]
        if tags: d['Tags'] = [str(t) for t in tags]
        out.append(d)
    return out


def shapes_needed(people):
    """Keys of the hats and tools of all these people and of everybody in the album; the shapes are registered on the way."""
    want = {(q[a], b) for q in [*convert(people), *cast().values()] for a, b in (('hat', 'head'), ('hand', 'thirdperson_righthand')) if q.get(a) and q[a] != 'aim' and q[a][0] != '#'}
    return [shapes.item(('minecraft:' + n[2:]) if n.startswith('i/') else 'macondo:' + n, ctx)[0] for n, ctx in sorted(want)]


# ---------------------------------------------------------------- skins
def _eyes(who, memo={}):
    """Rows of the face that hold open eyes, and a mask of bare skin round them (8x8)."""
    b = _base(who)
    if b not in memo:
        s = P.Skin(b); P.PEOPLE[b]['draw'](s); M = s.M[8:16, 8:16]; open_ = np.isin(M, [s.id['white'], s.id['eye']]); memo[b] = [y for y in range(2, 6) if open_[y, 1] or open_[y, 6]], M == s.id['skin']
    return memo[b]


def lidded(who, im):
    """The skin with closed eyelids drawn into the unused corner (0, 0)-(8, 8), where the face would be."""
    a = np.array(im.convert('RGBA')); a[:8, :8] = 0; rows, bare = _eyes(who)
    if rows:
        f = a[8:16, 8:16, :3].astype(float); near = bare.copy(); near[:rows[0]] = near[rows[-1] + 2:] = False; tone = np.median(f[near if near.any() else bare], 0)
        for y in rows: a[y, [1, 2, 5, 6], :3] = tone * (.7 if y == rows[-1] else .9); a[y, [1, 2, 5, 6], 3] = 255
    return Image.fromarray(a)


# ---------------------------------------------------------------- the album
_TILE = 64, 80
_COLS = 16


def _photo(who, c):
    """One portrait, bust size, in its own colours."""
    im = Image.open(os.path.join(SKINS, c['skin'] + '.png')); ex = []
    if c['hat']: ex += P._quads(c['hat'], P._tr(0, 28, 0) @ np.diag([-1., 1., -1., 1.]) @ P._tr(-8, -8, -8))[0]
    r = np.random.default_rng(sum(map(ord, who))); yaw = float(r.choice([-1, 1]) * r.uniform(14, 30)); return P.figure(im, yaw=yaw, tilt=3, s=15, slim=c['slim'], extra=ex, size=(19.2, 24), cy=27.6, bg=(92, 84, 70)).resize(_TILE, Image.LANCZOS)


def _mounted(im, sepia, seed):
    """The portrait on its plate: studio light, grain and scratches if it is still a photograph, an oval mat of brass."""
    w, h = _TILE; y, x = np.mgrid[0:h, 0:w]; r = np.random.default_rng(seed); a = np.asarray(im).astype(float); q = np.hypot((x - w / 2 + .5) / (w / 2 - 6), (y - h / 2 + .5) / (h / 2 - 6))
    back = (np.abs(a - (92, 84, 70)).sum(-1) < 6)[..., None]; a = np.where(back, np.array([150, 134, 104.]) * (1.05 - .45 * np.hypot((x - 22) / w, (y - 26) / h))[..., None], a)
    if sepia:
        g = np.clip(((a @ [.35, .5, .15]) / 255 - .04) * 1.12, 0, 1) ** .86; g = g + r.normal(0, .022, g.shape); g[:, r.integers(8, 56)] += .05 * (r.random(h) < .5); lo, hi = np.array([44, 28, 18.]), np.array([242, 222, 184.]); a = lo + (hi - lo) * np.clip(g, 0, 1)[..., None]
        for _ in range(3): u, v = r.uniform(8, 56), r.uniform(8, 72); a = a * (1 - .16 * np.exp(-((x - u) ** 2 + (y - v) ** 2) / r.uniform(4, 40)))[..., None]
    a = a * (1 - .5 * np.clip((q - .55) / .45, 0, 1) ** 2)[..., None]
    t = (x + y) / (w + h); brass = np.array([176, 136, 72.]) * (.78 + .34 * np.abs(np.sin(t * 7)) ** 3 + r.normal(0, .03, q.shape))[..., None]; e = np.minimum.reduce([x, y, w - 1 - x, h - 1 - y])
    a = np.where((q > 1)[..., None], brass, a); a[(q > .96) & (q <= 1.03)] = (52, 34, 18); a[e < 1] = (46, 30, 16); a[e == 1] = (214, 180, 112); a[(e == 2) | (e == 3)] *= .74
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def _book():
    """The open album, two pixels to one of the screen: leather, brass corners, two pages of thick card."""
    W, H = 720, 460; r = np.random.default_rng(1967); y, x = np.mgrid[0:H, 0:W]; blur = lambda a, s: np.asarray(Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(float) / 255
    n1, n2, n3 = (blur(r.random((H, W)), s) for s in (1, 5, 26)); st = lambda a: (a - a.mean()) / a.std(); im = np.zeros((H, W, 4)); im[..., 3] = 255
    im[..., :3] = np.array([92, 52, 32.]) * (1 + .1 * st(n1) + .07 * st(n2))[..., None]; e = np.minimum.reduce([x, y, W - 1 - x, H - 1 - y]); im[e < 2, :3] *= .5; im[(e == 7) | (e == 8), :3] = (170, 128, 62)
    c = np.minimum(np.hypot(x - 0, y - 0), np.minimum.reduce([np.hypot(x - W + 1, y), np.hypot(x, y - H + 1), np.hypot(x - W + 1, y - H + 1)])); im[c < 34, :3] = np.array([184, 142, 74.]) * (.8 + .3 * np.abs(np.sin((x + y)[c < 34] * .09)))[:, None]; im[(c >= 34) & (c < 36), :3] = (54, 32, 18)
    for k in range(4, 0, -1): m = (x > 12 - k) & (x < W - 13 + k) & (y > 13 + k) & (y < H - 14 + k); im[m, :3] = (196 - 14 * (k % 2), 172 - 14 * (k % 2), 128 - 12 * (k % 2))     # the edges of the other pages
    m = (x > 12) & (x < W - 13) & (y > 13) & (y < H - 14); page = np.array([222, 200, 154.]) * (1 + .018 * st(n1) + .03 * st(n2) + .035 * st(n3))[..., None]; d = np.abs(x - W / 2 + .5)
    page *= (1 - .42 * np.exp(-d / 9) - .1 * np.exp(-d / 60))[..., None]; b = np.minimum.reduce([x - 12, W - 13 - x, y - 13, H - 14 - y]); page *= (1 - .22 * np.exp(-np.maximum(b, 0) / 16))[..., None]
    for _ in range(60): u, v, q = r.uniform(20, W - 20), r.uniform(20, H - 20), r.uniform(1, 5); page *= (1 - r.uniform(.05, .2) * np.exp(-((x - u) ** 2 + (y - v) ** 2) / q ** 2))[..., None]                       # foxing
    im[m, :3] = page[m]; im[d < 1.5, :3] = (70, 46, 28); return Image.fromarray(im.clip(0, 255).astype(np.uint8))


def _icon():
    """The album in the hand: a leather book with a small oval portrait on the cover."""
    n = 32; im = np.zeros((n, n, 4), np.uint8); r = np.random.default_rng(31); y, x = np.mgrid[0:n, 0:n]
    def put(m, c, j=0.):
        for i in zip(*np.nonzero(m)): k = 1 + r.uniform(-j, j); im[i] = (*(int(min(255, int(c[q:q + 2], 16) * k)) for q in (0, 2, 4)), 255)
    put((x > 5) & (x < 28) & (y > 2) & (y < 29), '6d3f26', .07); put((x > 5) & (x < 9) & (y > 2) & (y < 29), '4c2a19', .06); put((x > 24) & (x < 28) & (y > 4) & (y < 28), 'e4d2a4', .05); put((x == 27) & (y > 4) & (y < 28), 'b59c6c', .05)
    put((x > 5) & (x < 26) & ((y == 3) | (y == 28)), '8a5536'); put((x > 9) & (x < 24) & ((y == 5) | (y == 26)) | ((x == 10) | (x == 23)) & (y > 4) & (y < 27), 'c79a4a')
    q = ((x - 16.5) / 5.4) ** 2 + ((y - 15.5) / 7.4) ** 2; put(q < 1, 'c79a4a'); put(q < .66, 'cdb58a', .04); f = ((x - 16.5) / 2.1) ** 2 + ((y - 13.4) / 2.5) ** 2; put((q < .66) & (((x - 16.5) / 3.9) ** 2 + ((y - 20.6) / 3.8) ** 2 < 1), '3a281c'); put(f < 1.5, '3a281c'); put((f < 1) & (y > 12), 'e8d2a6')
    for a, b in ((6, 3), (6, 28), (25, 3), (25, 28)): put((np.abs(x - a) < 2) & (np.abs(y - b) < 2) & (y > 2) & (y < 29) & (x > 5) & (x < 26), 'd9b566')
    a = im[..., 3] > 0; o = np.zeros_like(a)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): o |= np.roll(a, (dy, dx), (0, 1))
    im[o & ~a] = (40, 22, 12, 255); return Image.fromarray(im)


# ---------------------------------------------------------------- into the mod
ATLAS = [{'type': 'minecraft:directory', 'source': 'entity/people', 'prefix': 'entity/people/'}] + [{'type': 'minecraft:single', 'resource': f'minecraft:entity/equipment/{l}/{t}', 'sprite': f'macondo:coat/{l}_{t}'} for l in ('humanoid', 'humanoid_leggings') for t in ('leather', 'leather_overlay')]


def write(folder, people):
    """All of the above into the mod's resources; after modpack.write, whose list of sprites it completes."""
    A, D = os.path.join(folder, 'assets', 'macondo'), os.path.join(folder, 'data', 'macondo'); C = cast(); used = {str(q['skin']) for q in convert(people)} | {c['skin'] for c in C.values()}; t = lambda n: os.path.join(A, 'textures', n + '.png')
    for d in ('entity/people', 'gui', 'item'): os.makedirs(os.path.join(A, 'textures', d), exist_ok=True)
    os.makedirs(D, exist_ok=True)
    for f in used: who = f.removesuffix('_slim'); lidded(who, Image.open(os.path.join(SKINS, f + '.png'))).save(t('entity/people/' + f))
    for f in os.listdir(SKINS):
        if f.startswith('cape_'): Image.open(os.path.join(SKINS, f)).save(os.path.join(A, 'textures', 'entity', 'people', f))
    ids = list(dict.fromkeys([*(i for *_, l in ALBUM for i in l), *C])); w, h = _TILE; n = -(-len(ids) // _COLS); S = Image.new('RGB', (w * _COLS, h * n * 2))
    for j, i in enumerate(ids):
        im = _photo(i, C[i])
        for k in (0, 1): S.paste(_mounted(im, not k, j), (j % _COLS * w, (j // _COLS + n * k) * h))
    S.save(t('gui/album_photos')); _book().save(t('gui/album')); _icon().save(t('item/album'))
    rp._w(os.path.join(D, 'voices.json'), _voices())
    for i, c in C.items(): c['photo'] = ids.index(i) if i in ids else -1
    rp._w(os.path.join(D, 'people.json'), {'people': C, 'album': [{'tab': a, 'title': b, 'note': c, 'who': l} for a, b, c, l in ALBUM], 'columns': _COLS, 'rows': n})
    rp._w(os.path.join(A, 'models', 'item', 'album.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'macondo:item/album'}}); rp._w(os.path.join(A, 'items', 'album.json'), {'model': {'type': 'minecraft:model', 'model': 'macondo:item/album'}})
    rp._w(os.path.join(D, 'recipe', 'album.json'), {'type': 'minecraft:crafting_shapeless', 'category': 'equipment', 'ingredients': ['minecraft:book', 'minecraft:copper_ingot', 'minecraft:glass_pane', 'minecraft:leather'], 'result': {'id': 'macondo:album'}}); catalog._learn(folder, 'album', ['minecraft:book', 'minecraft:copper_ingot'])
    f = os.path.join(folder, 'assets', 'minecraft', 'atlases', 'blocks.json'); a = json.load(open(f, encoding='utf-8')); a['sources'] = [s for s in a['sources'] if s not in ATLAS] + ATLAS; rp._w(f, a); return {'people': len(C), 'skins': len(used), 'photos': len(ids)}
