"""Numbers for captions, counted from the finished save and the mod's jar: writes SPF/facts.json, every number with the way it was counted."""
import collections
import json
import os
import zipfile

import numpy as np
from scipy import ndimage as ndi

from town import JAR, ORG, SPF, Town, bl
from macondo.paths import WORLD                                                  # after town, which knows where the generator lies

F = {}


def fact(key, n, name, how, **more): F[key] = dict(n=int(n), what=name, how=how, **more); print(key, int(n), more or '')


def rooms(t):
    """Closed, furnished rooms: free floor under a roof, cut at every door and at every passage one block wide; counted if it has a made floor, walls all round, is darker than the street and holds at least five things."""
    a = np.asarray(t.a); soft = bl.ids_where(lambda n, p: n in ('air', 'cave_air', 'void_air', 'light', 'barrier', 'redstone_wire', 'torch', 'wall_torch', 'lantern', 'leaf_litter', 'lever', 'tripwire', 'snow') or n.endswith(('carpet', 'button', 'pressure_plate')) or n in ('short_grass', 'fern', 'wildflowers', 'pink_petals')); free = soft[a]; wall = ~free
    roof = (~bl.IS_AIR & ~bl.ids_where(lambda n, p: n.endswith('leaves') or n in ('water', 'vine', 'iron_chain', 'lantern', 'barrier')))[a]; stand = np.zeros_like(free); stand[1:-1] = free[1:-1] & free[2:] & wall[:-2]; over = np.zeros_like(free)
    for k in range(2, 16): over[:-k] |= roof[k:]
    narrow = np.zeros_like(free); narrow[:, :, 1:-1] |= wall[:, :, :-2] & wall[:, :, 2:]; narrow[:, 1:-1] |= wall[:, :-2] & wall[:, 2:]; m = stand & over & ~narrow; m[:55] = False; lab, n = ndi.label(m, np.ones((3, 3, 3))); size = np.bincount(lab.ravel()); c = (t.box[:, :3] + t.box[:, 3:]) / 2 + ORG
    own = np.array([q[3] == 0 for q in t.inst]); c = c[own]; first = {}; [first.setdefault(id(q[4]), i) for i, q in enumerate([q for q in t.inst if q[3] == 0])]; c = c[list(first.values())]; sky = np.asarray(t.light) >> 4; earth = bl.ids_where(lambda n, p: n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'water', 'gravel', 'sand', 'dirt_path', 'stone', 'rooted_dirt', 'mud'))[a]; ang = np.radians(np.arange(0, 360, 15)); d = np.stack([np.cos(ang), 0 * ang, np.sin(ang)], 1); out = []
    for i, s in enumerate(ndi.find_objects(lab), 1):
        if size[i] < 6 or size[i] > 1200: continue
        y, z, x = np.nonzero(lab[s] == i); y, z, x = y + s[0].start, z + s[1].start - 512, x + s[2].start - 512; k = len(y) // 2; j = np.argmin((x - x.mean()) ** 2 + (z - z.mean()) ** 2); p = np.array([x[j] + .5, y[j] + 1.9, z[j] + .5]); inside = ((c[:, 0] > x.min() - 1) & (c[:, 0] < x.max() + 2) & (c[:, 2] > z.min() - 1) & (c[:, 2] < z.max() + 2) & (c[:, 1] > y.min() - .5) & (c[:, 1] < y.max() + 3.5)).sum()
        if inside < 5: continue
        if np.median(sky[y + 1, z + 512, x + 512]) > 12 or earth[y - 1, z + 512, x + 512].mean() > .5: continue
        if np.mean([bl_hit(a, wall, p, v) for v in d]) >= .9: out.append((int(x[j]), int(y[j]), int(z[j]), int(size[i]), int(inside)))
    return out


def bl_hit(a, wall, p, v, far=16):
    """Does one run into a wall or a window within `far` blocks?"""
    q = np.floor(p + np.arange(0, far, .25)[:, None] * v - ORG).astype(int); q = np.clip(q, 0, [1023, 191, 1023]); return wall[q[:, 1], q[:, 2], q[:, 0]].any()


def main():
    t = Town(); z = zipfile.ZipFile(JAR); js = lambda n: json.loads(z.read(n)); T = [q for e in t.things for q in e['T']]
    names = {e['name'] for e in t.folk if e.get('name')}; fact('people', len(t.folk), '镇上的人', '存档 entities 里 macondo:person 的个数，不算升天的那一位', looks=len({e['skin'] for e in t.folk}), different_names=len(names))
    fact('animals', sum(e['id'].startswith('minecraft:') and not e['id'].endswith(('boat', 'raft', 'minecart', 'armor_stand')) for e in t.ents), '动物', '存档里原版生物的个数，不含船、矿车、盔甲架', most=collections.Counter(e['id'].split(':')[1] for e in t.ents if e['id'].startswith('minecraft:')).most_common(6))
    voices = js('data/macondo/voices.json'); keys = [(e.get('says') or e['who']).split(',') for e in t.folk]; used = {k for q in keys for k in q}; said = {l for k in used for l in voices.get(k, [])}; fact('lines', len(said), '台词', '模组 voices.json 里，图上至少有一个人会说的句子（按他的 says，没有就按 who），同一句只算一次', speaking_people=sum(any(k in voices for k in q) for q in keys), all_lines_in_file=len({l for v in voices.values() for l in v}))
    seen = set(); own = collections.Counter(); models = set()                                    # one thing that reaches over several sections is written once in each: the same shapes in the same places count once
    for q in T:
        if not q['p']: continue
        k = tuple(sorted((p['m'], *(round(float(v) + (q['at'][i // 4] if i % 4 == 3 else 0), 2) for i, v in enumerate(np.array(p['t'], '>i4').view('>f4')))) for p in q['p'])); models |= {p['m'] for p in q['p']}
        if k not in seen: seen.add(k); own[q.get('k', '') or 'pieces'] += 1
    fact('things', len(seen), '摆出来的东西（家具、画、灯、杯子、招牌……）', '存档里 macondo:thing 方块实体的 T 列表，跨区块重复写的只算一次，看不见的点击框不算', clickable=sum(1 for q in T if q.get('c')))
    drawn = [m for m in models if '/' not in m or m[:2] == 'p/']; fact('models', len(drawn), '自己画的不同模型', '图上用到的模型名去重，只算模组自己的模型和画，不算原版方块、原版物品和文字牌', all_shapes=len(models), of_them_paintings=sum(m[:2] == 'p/' for m in drawn), named_kinds=len([k for k in own if k != 'pieces']))
    rec = [n for n in z.namelist() if n.startswith('data/macondo/recipe/') and n.endswith('.json')]; cat = js('data/macondo/catalog.json')['things']; ids = {q['id'] for q in cat}; fact('furniture', sum(os.path.basename(n)[:-5] in ids for n in rec), '能合成的家具', '模组 jar 里 data/macondo/recipe 的文件，名字在 catalog.json 里有的', recipes_in_all=len(rec), others=sorted(os.path.basename(n)[:-5] for n in rec if os.path.basename(n)[:-5] not in ids), pages=len(js('data/macondo/catalog.json')['groups']))
    fact('viewpoints', sum(len(r['stops']) for r in t.map['regions']), '羊皮卷能去的地方', 'macondo_map.json 里 regions 的 stops', named_zones=len({q['title'] for q in t.map['zones']}))
    a = np.asarray(t.a); base = np.load(os.path.join(WORLD, 'base_blocks.npy'), mmap_mode='r'); fin = a; d = np.asarray(base) != fin; there = d & ~bl.IS_AIR[fin]
    nature = bl.ids_where(lambda n, p: n.endswith(('leaves', '_log', '_wood', 'grass', 'fern', 'vine', 'vines', 'bush', 'roots', '_tulip', 'flowers', 'petals', 'dirt', 'mud', 'sand', 'gravel', 'water', '_ore', 'lily_pad', 'bamboo', 'sugar_cane', 'seagrass', 'dripleaf')) and not n.startswith('stripped') or n in ('stone', 'grass_block', 'podzol', 'moss_block', 'moss_carpet', 'clay', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'cobblestone', 'mossy_cobblestone', 'calcite', 'snow_block', 'snow', 'dirt_path', 'farmland', 'leaf_litter', 'poppy', 'dandelion', 'light', 'packed_mud', 'terracotta', 'mycelium', 'azalea', 'kelp', 'kelp_plant'))
    fact('blocks', there.sum(), '放下去的方块', '存档和光秃秃的地形（base_blocks.npy）逐格比，不一样而且现在不是空气的格子', changed_in_all=int(d.sum()), dug_away=int((d & bl.IS_AIR[fin]).sum()), leaves_of_them=int(bl.ids_where(lambda n, p: n.endswith('leaves'))[fin[there]].sum()), kinds=len({bl.STATE_NAME[i] for i in np.unique(fin[there])}), biomes_of_its_own=sum(n.startswith('macondo:') for n in t.biomes), without_plants_and_ground=int((~nature[fin[there]]).sum()))
    fact('size', 1024, '地图边长（格）', '存档里 x、z 都是 -512 到 511；东边 2048 格外还有同样大的一块空地', walk_east_to_west=620, area_km2='1.05')
    r = rooms(t); fact('rooms', len(r), '布置好的房间', '把有屋顶的室内空地按门和一格宽的过道切开，要求地板是铺过的、四周 24 个方向里九成撞墙、比街上暗、里面至少五件东西；教堂大厅、船舱、车厢都算。随机抽 42 间看过图，41 间是正经房间。没有门的套间会并成一间，拐弯窄的会切成两间，所以字幕写“五百多间”', at=r)
    door = bl.ids_where(lambda n, p: n.endswith('_door') and p.get('half') == 'lower')[a]; fact('doors', door.sum(), '门', '存档里门方块的下半截，双开门算两扇', doorways=int(ndi.label(door, np.ones((3, 3, 3)))[1]), open_ones=int((door & bl.ids_where(lambda n, p: p.get('open') == 'true')[a]).sum()))
    fact('first_village', len({m.split('_')[2] for m in models if m.startswith('vil_wall_')}), '建村时一模一样的房子', '墙面模型 vil_wall_<房号>_ 里有几个不同的房号；全镇的“栋数”数不清楚：街上的房子共用山墙，没有一种老实的切法')
    s = js('assets/macondo/sounds.json'); ogg = [n for n in z.namelist() if n.endswith('.ogg')]; tune = [n for n in s if any(k in n for k in ('waltz', 'foxtrot', 'accordion', 'fanfare'))]; fact('sounds', len(ogg), '自己做的声音', '模组 jar 里的 ogg 文件', events=len(s), tunes=tune, sound_spots_on_the_map=len(t.map['sounds']))
    fact('gold_fishes', sum(e['id'] == 'macondo:goldfish' for e in t.ents), '藏着的小金鱼', '存档 entities 里 macondo:goldfish'); fact('clocks', sum(v for k, v in own.items() if 'clock' in k.lower()), '钟', '名字里有 clock 的东西'); fact('cages', sum(v for k, v in own.items() if 'cage' in k), '鸟笼', '名字里有 cage 的东西'); fact('chairs', sum(v for k, v in own.items() if 'chair' in k), '椅子', '名字里有 chair 的东西')
    fact('most_common', own.most_common(12)[1][1], '同一种摆得最多的', '按种类名数', top=own.most_common(14)); json.dump(F, open(os.path.join(SPF, 'facts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
