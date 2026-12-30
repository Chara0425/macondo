"""What lies in the barrels and chests nobody has filled: ordinary goods of the time and place, and now and then something somebody has put away.

    stock.fill(w)          # after the zones; keeps what is in there already
"""
import numpy as np

from . import blocks as bl, nbt
from .world import X0, Y0, Z0

_BOX = bl.ids_where(lambda n, p: n in ('barrel', 'chest', 'trapped_chest'))
# part of the town -> what one finds there anyway: item, at most so many
GOODS = {
    'early': [('bread', 3), ('apple', 5), ('wheat', 9), ('potato', 8), ('carrot', 7), ('stick', 12), ('string', 6), ('leather', 4), ('coal', 6), ('wheat_seeds', 12), ('dried_kelp', 5), ('clay_ball', 9), ('torch', 6), ('feather', 5), ('white_wool', 3)],
    'town': [('bread', 4), ('egg', 9), ('sugar', 12), ('candle', 4), ('paper', 6), ('cocoa_beans', 10), ('melon_slice', 6), ('glass_bottle', 5), ('cookie', 8), ('wheat', 12), ('potato', 9), ('apple', 6), ('cooked_chicken', 2), ('string', 8), ('pumpkin_pie', 2), ('honey_bottle', 2)],
    'company': [('cooked_porkchop', 3), ('apple', 6), ('paper', 14), ('cookie', 9), ('glass_bottle', 6), ('white_dye', 4), ('sugar', 10), ('iron_nugget', 9), ('ink_sac', 3), ('book', 2), ('melon_slice', 9), ('charcoal', 5)],
    'rain': [('kelp', 7), ('charcoal', 4), ('candle', 3), ('bread', 2), ('salmon', 3), ('cod', 4), ('stick', 9), ('glass_bottle', 4), ('string', 5), ('potato', 5), ('lily_pad', 2)],
    'rail': [('coal', 12), ('iron_nugget', 14), ('bread', 3), ('paper', 8), ('stick', 7), ('string', 6), ('glass_bottle', 3), ('apple', 4), ('leather', 3), ('charcoal', 8)]}
# item, how many, its name, the line below
FINDS = {
    'early': [('iron_nugget', 7, '散落的钉子', '磁铁走过以后，钉子都朝北。'), ('clock', 1, '对过的表', '全村十二点，它十二点零二分。'), ('egg', 3, '斑鸠蛋', '孵了一半，轻拿。'), ('paper', 1, '泡过水的海图', '有海的那一页粘住了，撕不开。'),
              ('bone', 1, '十五世纪的指头', '铠甲里那位少了一根。'), ('string', 5, '量过地的绳子', '一节一步，到河边七十二节。'), ('gold_nugget', 1, '锅巴里的金子', '抠了一下午，就这一粒。'), ('leather_boots', 1, '走了二十六个月的靴子', '鞋底换到第四副了。'),
              ('glass_bottle', 1, '隐身糖浆', '也可能是空的，看不出来。'), ('feather', 2, '赢了那场的公鸡毛', '他后来没再养过鸡。'), ('beetroot_seeds', 8, '没撒完的种子', '本来是给海边准备的。'), ('iron_ingot', 2, '磁铁渣', '两小块，谁也不肯先松手。'),
              ('white_dye', 1, '假牙粉', '泡一晚上，第二天又年轻了。'), ('leather', 1, '骡子的旧笼头', '骡子换了磁铁，笼头没人要。')],
    'town': [('paper', 1, '没写地址的信', '“等雨停了我就寄。”'), ('gold_nugget', 1, '半片鱼鳞', '差一片，整条重做。'), ('cookie', 4, '缺腿的小糖马', '便宜卖。'), ('rabbit_foot', 1, '中奖的兔子脚', '兔子自己跑了。'), ('name_tag', 1, '标签：桌子', '忘了的时候再贴回去。'),
             ('name_tag', 1, '标签：这是奶牛', '每天早上要挤奶。'), ('sugar', 12, '小动物糖的渣', '舔一口，今晚别想睡。'), ('tripwire_hook', 1, '不知道开哪扇门的钥匙', '试过十七扇了。'), ('purple_dye', 1, '干掉的紫墨水', '他写信只用这种颜色。'),
             ('black_dye', 1, '染纱布剩下的', '绑在手上，一辈子没拆。'), ('clay_ball', 3, '藏起来的好土', '雨后的最好，带一点蚯蚓味。'), ('paper', 1, '起义的名单', '第三十二次。最后一行是他自己。'), ('egg', 9, '双黄蛋', '佩特拉那边吹过来的风。'), ('string', 9, '拆下来的线', '寿衣上的，明天还用。'),
             ('bowl', 1, '排队用的碗', '第四轮才轮到它。'), ('book', 1, '空账本', '封面上写着：欠款另记。'), ('dandelion', 5, '压干的黄花', '夹在那一天的那一页。'), ('phantom_membrane', 1, '床单的一角', '抓住了一点，没抓住人。'), ('candle', 1, '等人用的蜡烛', '窗户没关，没人来。'),
             ('gold_nugget', 3, '圣像肚子里掉出来的', '擦干净了再还，还给谁还没想好。'), ('writable_book', 1, '没写完的诗', '最后三首的炉灰也在里面。'), ('sweet_berries', 4, '浆果，不是樱桃', '孩子都说是樱桃。'), ('leather_helmet', 1, '晒褪色的帽子', '等船那年买的。'), ('spider_eye', 1, '抓蝎子的罐子，满了', '别开。')],
    'company': [('paper', 1, '代金券', '只能在本公司换弗吉尼亚火腿。'), ('blue_dye', 6, '蓝色药片', '治一切，一天三次，饭前。'), ('paper', 2, '合同副本', '第九条：没有工人。'), ('shears', 1, '修草坪的剪子', '只剪蓝草。'), ('glass_bottle', 1, '开过的香水', '太太嫌它太像花。'),
                ('iron_nugget', 3, '三颗螺丝', '拆下来的时候有四颗。'), ('paper', 1, '香蕉测量表', '长度、弯度、甜度、后果。最后一栏空着。'), ('snowball', 2, '威士忌用的冰', '化得比工钱快。'), ('leather_boots', 1, '一只鞋', '另一只在广场上。'), ('string', 2, '电话线头', '听筒里还有一句“喂”。'),
                ('name_tag', 1, '工牌：第 3408 号', '前面的都没人来领。'), ('white_dye', 1, '网球场的白线', '下雨以后又画了一遍。')],
    'rain': [('kelp', 3, '桌腿上割下来的水草', '昨天刚割过。'), ('cod', 1, '进屋的鱼', '从窗户进，从门口出。'), ('slime_ball', 2, '蚂蟥', '撒盐就掉，别撒在汤里。'), ('paper', 1, '雨天日历', '一千六百多道杠，后来不数了。'), ('bread', 1, '长了绒毛的面包', '绿的那面朝下。'),
             ('flint', 1, '点不着的火石', '三年没响过。'), ('lily_pad', 1, '客厅里的睡莲', '昨天还没有。'), ('stick', 1, '伞骨头', '伞面漂走了。'), ('book', 1, '泡发了的百科全书', 'A 到 F 还能翻，G 以后是一整块。'), ('sponge', 1, '用过的海绵', '它也想晒太阳。')],
    'rail': [('paper', 1, '没盖章的车票', '星期三，十一点，晚八个月。'), ('coal', 6, '司炉留的煤', '留着过冬，这儿没有冬天。'), ('lantern', 1, '没点过的灯', '第二百盏。那趟车没要灯。'), ('red_dye', 1, '旗子上掉的红', '挥一次淡一点。'), ('paper', 1, '电报底稿', '“无事发生。”抄了四份。'),
             ('iron_nugget', 4, '铁轨上的道钉', '拧松了，又拧回去了。'), ('leather_helmet', 1, '没人领的帽子', '行李房里还有一大堆。'), ('sugar', 1, '餐车的方糖', '过弯的时候从桌上滑下来的。')]}


def part(x, y, z):
    """Which of these parts of the town a place belongs to."""
    if x >= 122 or z <= -225 or z >= 185: return 'early'
    if x < -250: return 'rain'
    if x < -188: return 'company'
    return 'rail' if x < -142 or z < -165 else 'town'


def _named(slot, item, n, name, line):
    t = lambda s, c: {'text': s, 'color': c, 'italic': nbt.Byte(0)}
    return {'Slot': nbt.Byte(slot), 'id': 'minecraft:' + item, 'count': n, 'components': {'minecraft:custom_name': t(name, '#f0e2bd'), 'minecraft:lore': [t(line, 'gray')]}}


def fill(w):
    """Returns (filled, finds)."""
    r = np.random.default_rng(1967); boxes = {}; n = m = 0
    for y, z, x in zip(*np.nonzero(_BOX[np.minimum(w.a, bl.STATE_COUNT - 1)] & (w.a < bl.STATE_COUNT))):
        p = int(x) + X0, int(y) + Y0, int(z) + Z0
        if not w.be.get(p, {}).get('Items'): boxes.setdefault(part(*p), []).append(p)
    for k, l in boxes.items():
        r.shuffle(l); treasure = FINDS[k] * 2                                    # nothing lies about more than twice
        for i, p in enumerate(l):
            p = tuple(int(v) for v in p); slots = [int(v) for v in r.permutation(27)]; items = []
            for j in r.choice(len(GOODS[k]), int(r.integers(2, 6)), replace=False): g, most = GOODS[k][int(j)]; items.append({'Slot': nbt.Byte(slots.pop()), 'id': 'minecraft:' + g, 'count': int(r.integers(1, most + 1))})
            if i < len(treasure): items.append(_named(slots.pop(), *treasure[i])); m += 1
            w.be.setdefault(p, {})['Items'] = items; n += 1
    return n, m
