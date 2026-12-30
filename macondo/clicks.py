"""What happens when somebody uses a thing with a click tag (Canvas.click(tag), or a piece of furniture of the mod).
Every entry is a list of steps, written to the mod's data/macondo/clicks.json by rules.py and carried out by macondo.Clicks:
say(...) one line above the hotbar (several lines = one at random), snd(...) a sound (notes = seconds during which notes rise; a second
click stops it), paper(...) a sheet for the hand, or one of the rare steps written out."""


def say(*lines, color='#f0e2bd'): return [{'say': list(lines), 'color': color}]


def snd(event, volume=1.0, pitch=1.0, reach=24, notes=0):
    if ':' not in event: event = ('macondo:' if event.startswith(('event.', 'place.')) else 'minecraft:') + event
    return [{'sound': event, 'volume': volume, 'pitch': pitch, 'reach': reach, **({'notes': notes} if notes else {})}]


def paper(name, *lore): return [{'give': 'minecraft:paper', 'name': name, 'lore': list(lore)}]


CLICKS = {
    # things that sound
    'mac_pianola': snd('event.pianola_waltz', reach=48, notes=73), 'mac_gramophone': snd('event.gramophone_foxtrot', reach=48, notes=45), 'mac_accordion': snd('event.accordion', reach=48, notes=28),
    'mac_bell': snd('event.church_bell', 2, reach=120), 'mac_typewriter': snd('event.typewriter'), 'mac_whistle': snd('event.train_whistle', 6, reach=160),
    'mac_clocks': snd('event.clocks_noon', reach=48) + say('全都准。一天两次。'), 'mac_clocks_tuned': snd('event.clocks_noon', reach=48), 'mac_wreck': snd('event.train_whistle', 1, .7, 60),
    'mac_clocks_mixed': snd('block.note_block.hat', 1, .8) + snd('block.note_block.hat', .8, 1.3) + say('这屋的钟还没吵完。'),
    # the ending
    'mac_parchment': [{'end': True}],
    'mac_ice': snd('event.ice_crackle') + say('烫的。', color='#bfeaff'),
    # village
    'mac_goat_bell': snd('block.bell.use', .6, 1.9) + snd('block.note_block.bell', .5, 1.6) + say('登记：未失眠。'),
    'mac_founders_map': snd('event.page') + say('所有的路都试过。剩这一条河。'), 'mac_plan': say('二十座，每座七十二步。'),
    'mac_memory_machine': snd('block.lever.click', 1, .6) + snd('block.wooden_button.click_on', 1, .7) + say('奶牛。奶牛。奶牛。'),
    'mac_cages': snd('entity.parrot.ambient', 1, 1.1) + snd('entity.parrot.ambient', .7, 1.4) + say('第四十只还没回来。'), 'mac_cradle': say('嘘。'),
    'mac_cards': snd('event.page', .7, 1.4) + say('你会走很远，然后回来。', '牌说：别问牌。', '你昨天也问过。', '有人在等你。不是今天。', '这张不算，重来。'),
    'mac_armour': snd('block.iron_door.close', .4, 1.6) + say('他不答。'), 'mac_locket': say('一缕头发。不是他的。'), 'mac_washing': snd('entity.player.splash', .3, 1.2),
    # yard and street
    'mac_yard_poems': snd('event.fire_wood', .7) + say('还剩半页，写的是蕾梅黛丝。'), 'mac_yard_letters': snd('event.page') + say('你投进一封信。她答应带到。'),
    'mac_yard_hen': snd('entity.chicken.ambient', .3, .6) + say('咕。（闷闷的）'), 'mac_ambush': say('门开的那天，他们等的人正好回家。'),
    'mac_telegraph': snd('event.typewriter') + say('这边下雨了。', '八月，正常。', '街上什么事也没有。'),
    'mac_levitation': [{'particle': 'minecraft:end_rod', 'spread': [.4, .2, .4], 'speed': .02, 'count': 14}] + say('他说：这就是证据。'),
    # railway
    'mac_telephone': snd('block.note_block.bell', 1, 1.5) + snd('block.note_block.bell', 1, 1.52) + say('没有人接。'), 'mac_station_bell': snd('block.bell.use'),
    'mac_washer': say('她搓着衣服说：昨天打的是雷。'), 'mac_logbook': snd('event.page') + say('过车：无。'),
    # rain
    'mac_rain_lever': [{'dry': 60}] + snd('event.train_whistle', .6, 1.2) + say('停了三秒。公司说这不算。'),
    'mac_school_bell': snd('event.church_bell', .7, 1.7) + say('下课了。没人走，外面更湿。'), 'mac_dry_chair': say('四年来第一次坐下。'),
    # south and south bank
    'mac_ticket': paper('戏票', '座位自备', '死者今晚照常演出') + say('死者今晚照常演出。'), 'mac_film': snd('event.fan_hum', 1, 1.6) + say('换片中，主角又活了。'),
    'mac_raffle': snd('block.barrel.open', .6, 1.4) + say('兔子。', '兔子。', '又是兔子。', '一头猪。请自己牵走。', '六只母鸡，不拆卖。', '小牛！（是画的。）'), 'mac_rain': say('指针停在“晴”。再等等。'),
    'sb_bitterns': snd('entity.parrot.ambient', 1, .6) + say('整点了。大概。'),
    # back streets
    'mac_counter': say('纹丝不动。还差十个人。'), 'mac_dream': snd('event.page') + say('梦见水：带伞。', '梦见门：是你关的。', '梦见我：另收费。', '没做梦也要付钱。'),
    'mac_hotelbell': snd('block.note_block.bell', 1, 1.8) + say('客满。（有空房。）'), 'mac_banana': say('他又要了一根，接着量。'), 'mac_balloon': say('绳子系得很紧。没人来解。'),
    'mac_chocolate': [{'effect': 'minecraft:levitation', 'seconds': 1}] + say('十二厘米。'), 'mac_blackboard': say('一、二、三、四。左、右、左、右。'),
    'mac_press': paper('传单：星期五', '车站前面见', '带上孩子，没事的') + snd('block.piston.contract', .5, .7), 'mac_candy': say('今晚别想睡了。'), 'mac_henphono': snd('entity.chicken.ambient') + say('咯咯。（狐步舞）'),
    # street of the Turks, cemetery
    'mac_crespi_desk': [{'hush': ['record', 'ambient']}] + snd('block.note_block.chime', 1, .5) + say('两点十一分。没有人敢上发条。'),
    'mac_musicbox': snd('event.pianola_waltz', .3, 1.25, 16, 58) + say('八音盒还会响。'), 'mac_crystal': snd('place.wind_low', .8) + say('里面在刮风，出来再说。'),
    'mac_fortune': snd('event.page') + say('你会找到它。然后忘了找它干什么。', '明天有雨。后面四年也有。', '别往西走。你会往西走的。', '你的狗早就知道了。', '有人把你写进了羊皮卷，写错一个字。', '下一条更准。'),
    'mac_window_squad': say('星期二，早上五点。窗口的人记得两次。'),
    # house
    'mac_fish_tin': snd('event.goldsmith', .8) + say('十七条。再来八条，就该熔了。'), 'mac_meme_gramophone': snd('event.gramophone_foxtrot', reach=48, notes=45),
    # ship, company
    'mac_compass': say('四个方向都是北。'), 'mac_horn': snd('block.note_block.didgeridoo', 1, 1.4, 40) + snd('block.note_block.didgeridoo', 1, 1.06, 40) + say('狗全吓跑了。'),
    'mac_phone': snd('block.note_block.bell', 1, 1.5) + snd('block.note_block.bell', 1, 1.52) + say('响着。没有人接。'), 'mac_pill': say('治一切。包括罢工。'),
    'mac_punch': snd('block.lever.click', 1, 1.3) + say('迟到四年。'), 'mac_schoolbell': snd('block.bell.use', .7, 1.4) + say('下课。作业：草坪为什么是蓝的。'),
    # gypsies
    'mac_gyp_ball': snd('block.amethyst_block.chime', 1, .8) + say('你昨天来过。', '你小时候怕鹅。', '那封信你没寄。', '下一位。'), 'mac_gyp_monkey': say('他说：你在想一只猴子。', '他说：你在想别的。他不说是谁。', '他说：你什么也没想。'),
    'mac_gyp_hen': snd('entity.chicken.egg', 1, .8) + say('第九十八枚。还差两枚。'), 'mac_gyp_parrots': snd('entity.parrot.ambient', 1, .8) + snd('entity.parrot.ambient', .8, 1.3) + say('（全体）瓜子！'),
    'mac_gyp_memory': snd('block.lever.click', 1, .7) + say('好了。你刚才想忘掉什么？', '好了。你是第一次来吧？'), 'mac_gyp_telescope': snd('item.spyglass.use') + say('她在鹦鹉那边。她的睫毛在这边。'),
    'mac_gyp_buttons': snd('block.piston.extend', .4, 1.8) + say('扣子钉好了。体温三十六度五。'), 'mac_gyp_teeth': snd('block.bone_block.hit', 1, 1.4) + say('五十分看一眼。没有人记得是谁的。'),
    'mac_gyp_magnets': snd('block.anvil.land', .3, 1.7) + say('你口袋里的钥匙动了一下。'), 'mac_gyp_snake': snd('entity.cat.hiss', .6, .7) + say('他说：替我给我妈回封信。'),
    'mac_organ': snd('block.note_block.harp', 1, .6) + snd('block.note_block.bass', 1, .9) + say('缺三根管子。上帝听得出来。'), 'mac_pulpit': say('他又要了一杯热巧克力，上去了。'), 'mac_ballots': snd('event.page') + say('红的只留十张，别的换成蓝的。封条是新的。'),
    # wilds
    'mac_wil_baby': say('十个手指，十个脚趾。没有别的。'), 'mac_wil_bell': snd('event.church_bell', .7, 1.6) + say('有人听见了。在十四里外。'), 'mac_wil_dream': snd('block.amethyst_block.chime', 1, .7) + say('他问这座城叫什么。你也听见了。', '别碰。墙都是凉的。'),
    'mac_wil_dog': snd('entity.wolf.ambient', .7) + say('它记得回去的路。'), 'mac_wil_lance': say('拔不出来。', '他今晚又没睡。'), 'mac_wil_prudencio': snd('entity.player.splash', .3, 1.3) + say('他抬头看了你一眼，又低头找水。', '他问：马孔多怎么走？'),
    'mac_wil_paper': snd('event.page') + say('他说：别告诉我结局，我看到第七版了。'), 'mac_wil_helmet': snd('entity.parrot.ambient', .8, 1.2) + say('有人住了。'), 'mac_wil_tree': say('还烫。'), 'mac_wil_stones': say('你挪了一颗。二十家人都抬头看你。'),
    'mac_wil_hunter': say('嘘。', '他说：昨天看见了。昨天没带枪。'), 'mac_wil_stove': snd('block.fire.extinguish', .5, 1.4) + say('还热着。三百年了。'), 'mac_wil_nowindow': say('没有窗。海盗绕了三圈，走了。'), 'mac_wil_trousers': snd('block.iron_trapdoor.close', .5, 1.5) + say('扣子在里面。钥匙在母亲那里。'),
    'mac_wil_cock': snd('entity.chicken.ambient', .8, .7) + say('它赢了。从此谁也没赢过。'), 'mac_wil_alarm': snd('block.bell.use', 1, .8) + say('厨房里有人往后退了一步。'), 'mac_wil_caiman': say('稻草。女王还没回信。'), 'mac_wil_grave': say('空的。他找水去了。'),
    'mac_wil_iodine': say('医生说：心脏在这儿。医生撒了谎。'), 'mac_wil_gold': say('七十二块。没有人多拿一块。这才奇怪。'), 'mac_wil_treaty': snd('event.page') + say('一份比一份签得快。'), 'mac_wil_nuns': say('她们问：现在可以唱了吗？'),
    'mac_wil_mermaid': say('她回头了。你当没看见。', '她在梳头。水没过肩。'), 'mac_wil_letters': snd('event.page') + say('收信人：布恩迪亚。哪一个？'), 'mac_wil_raft': say('她说：三月见。她没说哪一年。'),
}
