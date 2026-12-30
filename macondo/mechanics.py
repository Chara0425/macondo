"""Tables of the map: its biomes with their own sky and sound, the course of the sun, the places and their lines, the last page. rules.py hands them to the mod."""
from . import biomes, terrain                                          # noqa: F401  (terrain names the first of the biomes)

FAR = 2048                    # the empty land lies this many blocks further east: the same ground before the town

# ------------------------------------------------------------------ biomes
# sky, fog, water fog, loop sound, extra attributes
_AIR = {
    'founding': ('#8ec7ff', '#dbe9ee', '#4fb3c4', 'place.village_morning', {}),
    'town': ('#6fb0ff', '#d6e4ee', '#3f9db0', None, {}),
    'market': ('#74b1ff', '#e6dcc6', '#3f9db0', 'place.crowd_market', {}),
    'yellow_flowers': ('#86bdff', '#efe6c0', '#3f9db0', None, {'visual/ambient_particles': [{'particle': {'type': 'minecraft:tinted_leaves', 'color': [1.0, .86, .16, 1.0]}, 'probability': .0035}]}),
    'cemetery': ('#8fb2d6', '#cfd2cc', '#3f9db0', 'place.wind_low', {}),
    'jungle': ('#7fb4f0', '#b9d2b4', '#2f6f63', 'place.jungle_day', {'visual/fog_end_distance': 340.0}),
    'night_jungle': ('#5f7fb0', '#6d7f86', '#223a3a', 'place.jungle_night', {'visual/fog_end_distance': 210.0, 'visual/ambient_particles': [{'particle': {'type': 'minecraft:firefly'}, 'probability': .0006}]}),
    'galleon': ('#b8d8f0', '#e9efe6', '#5fa79a', 'place.jungle_day', {'visual/fog_end_distance': 230.0}),
    'sierra': ('#7db6ff', '#cfe0ee', '#3f9db0', 'place.wind_low', {}),
    'river': ('#8ec7ff', '#dbe9ee', '#5cc3d6', 'place.river', {}),
    'swamp': ('#93ab8f', '#a9b38d', '#2c3318', 'place.swamp_frogs', {'visual/fog_end_distance': 260.0}),
    'grey_sea': ('#aab0b0', '#b9bcb8', '#5b6462', 'place.sea_grey', {'visual/fog_end_distance': 260.0}),
    'company': ('#6fa4e8', '#e2c9b0', '#2fa6c6', 'place.crickets_dusk', {}),
    'rain': ('#7c878a', '#8b9490', '#39402c', 'place.rain_zinc', {'visual/fog_start_distance': 140.0, 'visual/fog_end_distance': 430.0, 'visual/cloud_color': '#cc8a9090'}),
    'march': ('#a9d6ff', '#fff3d2', '#5cc3d6', None, {}),
}
_COLOR = {'market': 'town', 'yellow_flowers': 'town', 'cemetery': 'town', 'night_jungle': 'jungle', 'river': 'founding', 'march': 'town'}
for _n, _b in _COLOR.items():
    if 'macondo:' + _n not in biomes.OWN: biomes.own(_n, *biomes.OWN['macondo:' + _b])


def _base(name):
    return next(n for n in sorted(_AIR, key=len, reverse=True) if name == n or name.startswith(n + '_'))


def biome_json(name):
    """name: one of _AIR, or a tinted copy of it made by flora.tint (town_red, ...)."""
    sky, fog, wfog, loop, extra = _AIR[_base(name)]; g, f, w = biomes.OWN['macondo:' + name]
    at = {'minecraft:visual/sky_color': sky, 'minecraft:visual/fog_color': fog, 'minecraft:visual/water_fog_color': wfog, 'minecraft:audio/background_music': {}}
    if loop: at['minecraft:audio/ambient_sounds'] = {'loop': {'sound_id': 'macondo:' + loop}}
    at |= {'minecraft:' + k: v for k, v in extra.items()}
    return {'attributes': at, 'carvers': [], 'downfall': .9, 'effects': {'water_color': f'#{w:06x}', 'grass_color': f'#{g:06x}', 'foliage_color': f'#{f:06x}', 'dry_foliage_color': '#f5c21c' if _base(name) == 'yellow_flowers' else '#a6743c'},
            'features': [], 'has_precipitation': _base(name) == 'rain', 'spawn_costs': {}, 'spawners': {}, 'temperature': .8}


# ------------------------------------------------------------------ the day laid out from east to west
SUN = [(512, 1500), (310, 1300), (272, 250), (225, 200), (200, 450), (170, 1000), (130, 1700), (100, 2400), (62, 3300), (26, 4400), (-6, 5500), (-34, 6000), (-62, 6900), (-110, 9100), (-150, 11000),
       (-170, 11700), (-190, 12150), (-240, 12650), (-300, 13050), (-345, 13500), (-352, 7000), (-512, 7000)]


# ------------------------------------------------------------------ places: id, box, title, line, sound
ZONES = [
    ('room', (0, 0, 0, 0, 0, 0), '梅尔基亚德斯的房间', '没有灰，墨水没干，星期一还没过完。', 'event.page'),          # box is set from w.marks['room_box']
    ('camp', (106, 55, -114, 188, 130, -36), '吉卜赛人的帐篷', '每年三月。磁铁先到，冰最后到。', 'event.gypsy_fanfare'),
    ('village', (103, 55, -16, 200, 130, 95), '二十座一样的房子', '每家到河边，步数相同。', None),
    ('house', (26, 55, -17, 101, 110, 22), '布恩迪亚家', '白的。镇长下令刷成蓝的，它就更白了。', None),
    ('yard', (26, 55, 23, 101, 130, 76), '栗树下的院子', '树上解下来的绳子还在，人已经不肯走了。', None),
    ('street', (5, 55, -66, 103, 130, -18), '下过一夜黄花的街', '铲子靠在墙边。花还没铲完。', None),
    ('church', (-52, 55, -106, -18, 140, -67), '教堂', '神甫喝下一杯热巧克力，离地十二厘米。', 'event.church_bell'),
    ('plaza', (-88, 55, -66, 4, 130, -28), '广场', '正午。全镇的钟一起响。', 'event.clocks_noon'),
    ('turks', (-150, 55, -135, 18, 130, -92), '土耳其人大街', '拿小玩意儿换金刚鹦鹉。', None),
    ('cemetery', (-160, 55, -202, -78, 130, -142), '墓园', '第一块碑上只有一个名字。', None),
    ('south', (-62, 55, -17, 25, 130, 76), '戏院和佩特拉·科特斯家', '兔子多得院子里没处下脚。', None),
    ('west', (-150, 55, -91, -63, 130, 76), '后街', '再往前走，天就要黑了。', None),
    ('station', (-186, 55, -80, -151, 130, 16), '车站', '后半夜下起大雨。谁都说没死过人。', 'event.train_idle'),
    ('company', (-346, 55, -130, -187, 130, 70), '香蕉公司', '铁丝网通着电。燕子不知道。', None),
    ('rain', (-512, 40, -210, -347, 140, 235), '雨', '四年十一个月零两天。', None),
    ('rain2', (-346, 40, 74, -187, 140, 235), '雨', '四年十一个月零两天。', None),
    ('galleon', (60, 50, -345, 180, 150, -255), '林子里的船', '离海还有四天路。', None),
    ('night', (-280, 50, -431, -130, 140, -140), '没有灯的火车', '近二百节车厢，三个车头，一盏灯也没有。', None),
    ('sea', (-512, 40, -512, 512, 130, -400), '海', '走了四天才到。没人说好看。', None),
    ('gold', (-70, 55, 76, 105, 130, 206), '金童乐园和河岸', '河特意为船挖通了。船来过一次。', None),
    ('riohacha', (462, 55, -152, 512, 130, -86), '里奥阿查', '开头之前。海盗来过，炉子还热着。', 'place.sea_grey'),
    ('neerlandia', (136, 55, 205, 236, 140, 262), '尼兰迪亚', '镇子还没有。先有一棵树。', None),
    ('swamp', (-80, 50, 301, 16, 100, 396), '大泽区', '往前两天，有一个每月来信的村子。', None),
    ('fall', (300, 50, -240, 512, 191, -140), '山那边', '他们从那边翻过来，走了二十六个月。', None),
]


# ------------------------------------------------------------------ the ending: (tick, line)
END_LINES = [(40, '头一行写的是一棵栗树，树上拴着一个人。'), (120, '往下是一条血，过了广场，拐了三次弯，回家。'), (200, '是一场下了一夜的黄花。'), (270, '是一条床单，越来越高。'), (335, '是二十五条鱼。又是二十五条鱼。'),
             (395, '是一列没有灯的火车。'), (450, '是雨。'), (500, '是一个人，在一间屋子里，读羊皮卷。'), (560, '是你。'), (620, '翻页。'), (680, '翻快一点。'), (740, '最后一页')]
