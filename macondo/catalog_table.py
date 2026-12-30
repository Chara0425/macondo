"""The list of catalog.py: groups with their icon, then id | name | how it is made and what it does | recipe | a line below the name.
ALSO: names of things that stand in the town and can be picked up, but are not in the list."""

TABLE = '''
# seat | 马孔多·坐卧 | wicker_rocking_chair
chair_ladder | 梯背椅 | =chair() | S../PPP/S.S
chair_cane | 藤背椅 | =chair(kind='cane') | S../aaa/S.S;a=bamboo
chair_hide | 牛皮椅 | =chair(kind='hide') | S../HHH/S.S
chair_velvet | 天鹅绒椅 | =chair(kind='velvet') | S../rrr/S.S
chair_stool | 矮凳 | =chair(kind='stool') | PP/SS
bentwood_chair | 曲木椅 | @0.59 | S../SPS/S.S
wicker_rocking_chair | 藤摇椅 | @0.86 | S../arS/SSS;a=bamboo | 摇到一百四十五岁，后面的不计。
house_little_rocker | 小木摇椅 | @0.8 | S../PPP/SSS
armchair_red | 软扶手椅·红 | cloth | rr./rrr/S.S
armchair_green | 软扶手椅·绿 | cloth | aa./aaa/S.S;a=green_wool
house_armchair_red_brocade | 红锦扶手椅 | cloth | rN./rrr/P.P
swivel_chair | 转椅 | =swivel_chair() | P../aaP/.I.;a=green_wool
rw_throne | 布朗先生的专座 |  | aGa/aaa/P.P;a=purple_wool | 主教用的天鹅绒，坐的人管香蕉。
house_throne | 教皇候补座 |  | GrG/rrr/G.G | 万一当上了呢。
plaza_throne_blue | 狂欢节女王的宝座 |  | GaG/aaa/GPG;a=purple_wool | 今年有两位女王，椅子还是一把。
bench_plank | 条凳 | =bench() | PPP/S.S
bench_waiting | 候车长椅 | =bench(kind='waiting') | SSS/PPP/I.I
house_hall_bench_cane | 门厅藤椅 |  | aaa/PPP/S.S;a=bamboo
house_hall_bench_monk | 修士箱凳 |  | P.P/PXP/PPP
house_window_seat | 窗下坐榻 | @1.34 | aar/PPP;a=blue_wool
sofa | 三人沙发 | =sofa() cloth | P.P/aaa/PPP;a=green_wool
sofa_red | 软沙发·红 | cloth | r.r/rrr/S.S
house_settee_red_brocade | 红锦沙发 | cloth | rNr/rrr/S.S
house_settee_sky_stripe_walnut_white | 蓝条纹沙发 | @0.92 cloth | aWa/WaW/S.S;a=light_blue_wool
rw_chaise | 贵妃榻 | cloth | aa./aaa/G.G;a=purple_wool
rw_seat1 | 头等座 | cloth | rWr/rrr/III
turks_divan_red | 红绿长榻 | @0.95 cloth | rar/rrr;a=green_wool
hammock_red | 红条吊床 | @1 sharp cloth | T.T/rWr/.T.
hammock_white | 上校的白吊床 | @1 sharp cloth | T.T/WWW/.T. | 打了三十二场，输了三十二场，躺下。
hammock | 带桩吊床 | =hammock(color='red',posts=True,w=3.4) sharp cloth | L.L/LaL;a=macondo:hammock_red
bed_simple | 单人木床 | =bed_simple() | S../aWW/PPP;a=brown_wool
cot | 帆布行军床 | =cot() cloth | WWa/S.S;a=light_gray_wool
straw_mat | 草席 | =straw_mat() cloth | MMM/r..
bed_brass | 黄铜双人床 | =bed_brass() metal | G.G/WWW/GPG
house_bed_canopy_red_brocade_wine_mahog | 红锦四柱床 | cloth | rrr/L.L/rWr
house_bed_canopy_black_brocade_violet_ebony | 费尔南达的黑帐床 | cloth | aaa/L.L/aWa;a=black_wool | 按教会的日历用，一年能用四十二天。
bed_child | 儿童床 | =bed_child(toy=False) | S../aaW/PPP;a=light_blue_wool
crib | 婴儿床 | =crib() sharp | .WS/SaS/PPP;a=pink_wool
hospital_bed | 病床 | =hospital_bed() metal | n../WWW/nnn
house_bed_iron_blue_check | 铁床·蓝格 | metal | I../aWW/III;a=blue_wool
house_bed_iron_violet_quilt_made_brass | 铜床·百衲被 | metal | C../avW/CCC;a=purple_wool;v=orange_wool
house_bed_wood_red_lattice_oak | 雕花木床·红 |  | P../rrW/PPP
house_soldier_cot | 上校的行军床 | @0.92 | raa/S.S;a=light_gray_wool
vil_bedroll | 铺盖卷 | @0.7 cloth | HrH
house_cradle_walks | 会走的摇篮 | mac_cradle @0.9 | SaS/SWS/S.S;a=light_blue_wool | 晚上记得把门关上。
mosquito_net | 蚊帐 | c @1.19 look14,-24 sharp cloth | .h./TTT/T.T
house_screen_lilac | 白鹭屏风 |  | PaP/PWP/PaP;a=light_gray_wool
turks_screen | 花枝屏风 | @0.8 | PAP/PrP/PAP

# room | 马孔多·桌柜 | house_vitrine
table_plain | 木桌 | =table() | ZZZ/S.S
table_plain_long | 长木桌 | =table(w=3) | PPP/S.S/S.S
table_trestle | 粗木桌 | =table(kind='trestle') | ZZZ/S.S/SSS
table_cloth | 白布桌 | =table(kind='cloth') | WWW/ZZZ/S.S
table_round | 独脚圆桌 | =table_round() | ZZZ/.S./.S.
table_round_cloth | 垂布圆桌 | =table_round(cloth='green') | WWW/aPa;a=green_wool
dining_table | 八人餐桌 | =dining_table(seats=8) | uWu/aaa/uPu;a=macondo:plate_setting;u=macondo:chair_cane
house_tea_table_coffee | 咖啡桌 |  | .a./qqq/.S.;a=macondo:coffee_pot;q=quartz
tea_table | 白铁茶桌 | metal | QQQ/.n./n.n
parasol_white_table | 阳伞桌 | metal | aWa/.S./III;a=green_wool
house_round_table_violet_sprig_books | 紫布圆桌（带书） | @0.85 | .K./aWa/aPa;a=purple_wool
turks_tabouret | 螺钿小几 | @0.8 | PpP/P.P;p=nautilus_shell
house_scholar_table | 学者的长桌 |  | KOA/aaa/P.P;a=green_wool
house_party_table | 摆好的宴席 |  | aWv/rWr/P.P;a=cooked_beef;v=cake
side_table_drawer | 抽屉小几 | =side_table() | ZZZ/PNP/S.S
house_nightstand_candle_walnut | 点蜡的床头柜 | l9 @0.9 | .O./PNP/S.S
house_console | 石面条案 | @0.95 | QQQ/PPP/S.S
desk | 写字台 | =desk() | AaJ/PPP/P.P;a=green_wool | 抽屉里有三封没写完的信，收信人都一样。
desk_oak | 办公桌 |  | aaa/PPP/P.P;a=green_wool
typewriter_desk | 打字员的桌子 | =typewriter_desk() | a.t/PPP/PuP;a=macondo:typewriter;u=macondo:swivel_chair
wardrobe | 双门衣柜 | =wardrobe() | PPP/PHP/P.P
house_wardrobe_walnut_open_brown_grey_green | 敞着门的衣柜 |  | PPP/PH./PaP;a=green_wool
house_wardrobe_ebony_open_black_black_violet | 费尔南达的衣柜 |  | PPP/PG./PaP;a=black_wool
chest_of_drawers | 三屉柜 | =chest_of_drawers() | PPP/NPN/PPP
house_dresser_walnut_saint | 供圣像的梳妆台 |  | .dO/QQQ/PNP
bookcase | 大书架 | =bookcase() | KKK/PPP/KKK
house_bookcase_4_walnut_.08 | 胡桃木书柜 |  | PKP/PKP/PKP
shelf_row | 双层搁板 | w =shelf_row() | gak/PPP/PPP;a=bread
house_sideboard_china | 瓷盘餐边柜 |  | QQQ/P.P/PPP
house_sideboard_silver | 银器餐边柜 |  | OaO/QQQ/PPP;a=iron_ingot
house_vitrine | 玻璃橱 |  | PPP/dad/PPP;a=bowl
file_cabinet | 圆角文件柜 | @0.96 | PAP/PnP/PnP
iron_safe | 绿保险箱 | metal | III/IaI/IGI;a=green_dye
house_trunk_brown_shut | 牛皮衣箱 | @0.9 | HNH/HXH
house_trunk_brown_open | 敞开的衣箱 | @0.87 | W.r/HXH
hat_stand | 衣帽架 | =hat_stand() | SaS/.S./PSP;a=leather_helmet
house_hallstand | 门厅衣帽架 |  | SaS/PdP/S.S;a=leather_helmet
house_empty_mirror | 没有镜子的穿衣镜 |  | PPP/P.P/S.S | 双胞胎站两边，谁也没觉得少了什么。
trunk_stack | 一摞行李 | @0.7 | .X./XHX
suitcase | 手提箱 | @0.6 | .n./HXH
turks_rug_a | 波斯毯·红 | - @0.8 cloth | rar/aNa/rar;a=blue_wool
turks_rug_e | 波斯毯·紫 | - @0.95 cloth | rar/aNa/rar;a=purple_wool
house_rug_ax_hut0 | 条纹毯 | - @1.02 cloth | rav/rav;a=yellow_wool;v=black_wool
house_rug_ax_bed_d0 | 花牛皮 | - @1.27 cloth | HHH/HHH
house_rug_amaranta | 钩花圆毯 | - @1.13 cloth | .W./WaW/.W.;a=purple_wool

# kitchen | 马孔多·灶台与澡盆 | stove
stove | 大灶台 | =stove() stone | BBB/BaB/B.B;a=campfire
hearth | 土灶 | =hearth() stone | S.S/aUa/aaa;a=packed_mud
stove_black | 铸铁炉·黑 | metal | ..I/III/IaI;a=furnace
sink_dishes | 没人洗的碗 | clay | a.a/QUQ/PPP;a=bowl | 轮到新来的洗。昨天也是。
fridge | 冰箱 | @0.74 metal | IiI/IaI/I.I;a=ice
house_pan_no_fire | 没点火自己开的锅 | @0.85 | .a./nUn/n.n;a=ender_pearl | 科学解释正在路上。
kitchen_table | 备菜桌 | =kitchen_table() | avu/PPP/S.S;a=carrot;v=bread;u=cod
across_p_bread_wall | 面包墙 |  | aaa/PPP/aaa;a=bread
bread_basket | 面包篮 | @0.4 plant | aaa/u.u/.u.;a=bread;u=sugar_cane
pot | 小铁锅 | =pot() metal | n.n/nnn
copper_pans | 一排铜锅 | w metal | nnn/CCC
vil_syrup | 熬糖浆的锅 | l10 @1.05 metal | .S./CaC/tst;a=sugar | 全村的觉都熬在里面。
coffee_pot | 蓝搪瓷咖啡壶 | @0.3 metal | ..n/nan/nun;a=blue_dye;u=cocoa_beans
coffee_cup | 一杯不加糖的咖啡 | @0.2 clay | a/u;a=cocoa_beans;u=bowl | 有人往里放过毒药。他嫌淡。
soup_tureen | 青花汤盆 | @0.43 clay | .Y./YaY/YYY;a=blue_dye
plate_setting | 一副餐具 | @0.38 clay | nYn/YYY
candy_animals_tray | 失眠症糖果 | @0.4 plant | avu/aaa/PPP;a=sugar;v=green_dye;u=pink_dye | 好吃，提神，一个月不用铺床。
yard_candy_rooster | 糖公鸡 | @0.3 plant | .av/aaa;a=sugar;v=green_dye
yard_candy_fish | 糖鱼 | @0.28 plant | .av/aaa;a=sugar;v=pink_dye
mango_basket | 一筐芒果 | @0.5 plant | aaa/uau/.u.;a=golden_carrot;u=sugar_cane
banana_bunch | 一把香蕉 | @0.53 plant | .aa/aa.;a=yellow_dye | 有位先生用卡尺量过，镇子就变了。
banana_stem | 一整串香蕉 | c @0.5 plant | aS./aaa/aaa;a=macondo:banana_bunch
pineapple | 菠萝 | @0.3 plant | .a./aMa/.M.;a=oak_leaves
ham_pineapple | 菠萝火腿 | @0.38 plant | .a./vvv/.u.;a=macondo:pineapple;v=cooked_porkchop;u=bowl | 工人见过菠萝的叶子。
ham_hung | 吊火腿 | c @0.52 plant | T/a/a;a=cooked_porkchop
house_garlic | 蒜辫子 | c @0.68 plant | T/a/a;a=allium
fish_string | 一串河鱼 | c @0.6 look8,-15 plant | SSS/aaa;a=cod
south_turkey | 烤火鸡 | @0.55 plant | .a./aaa/.u.;a=cooked_chicken;u=bowl
south_coupes | 香槟塔 | @0.56 glass | .g./ggg/ggg
house_champagne | 奥雷里亚诺第二的香槟 | @0.82 glass | ggg/PgP/PPP | 鸡也喝。
turks_tray | 铜盘茶具 | @0.45 metal | a.a/CCC;a=bowl
turks_samovar | 茶炊 | @0.6 metal | .C./GUG/.t.
turks_spices | 香料摊子 | @0.9 | avu/PPP;a=red_dye;v=orange_dye;u=brown_dye
sack_coffee | 一袋咖啡豆 | =sack() cloth | .T./HaH/HHH;a=cocoa_beans
pantry | 食品架 | =pantry() | ava/PPP/uuu;a=honey_bottle;v=bread;u=decorated_pot
house_demijohn_row | 三个大肚酒坛 | @0.67 glass | ggg/aaa;a=sugar_cane
wine_rack | 酒架 | @0.9 | PgP/gPg/PgP
barrels | 酒桶堆 | =barrels() | .a./aaa;a=barrel
crates | 香蕉箱 | =crates(w=1,d=1,h=1) | aaa/ZaZ/ZZZ;a=macondo:banana_bunch
house_tinajero | 滤水架 | clay | .a./SuS/SvS;a=fern;u=dripstone_block;v=decorated_pot
yard_butter | 搅黄油的桶 | @0.6 | .S./PuP/PPP;u=milk_bucket
yard_mortar | 木臼 | @0.59 | S.S/LML/.L.
house_eggs36 | 三十六个鸡蛋 | @0.56 look45,-36 plant | aaa/aaa/aaa;a=egg | 正要打，门底下来了一条线。
house_cart_tea | 茶点推车 | @0.93 | aav/PPP/n.n;a=bowl;v=cookie
house_washstand_sky | 瓷盆洗脸架 | clay | .a./QUQ/S.S;a=light_blue_wool
basin | 立柱洗手盆 | =basin() clay | GdG/QUQ/.Q.
bathtub | 狮脚浴缸 | =bathtub() clay | I.I/IUI/G.G
cistern | 石砌浴池 | =cistern() stone | sUs/sUs/sss
toilet | 高水箱马桶 | =toilet() clay | PUP/.h./QQQ
shower | 木桶淋浴 | =shower() | SaS/S.S/PPP;a=water_bucket
chamberpot | 夜壶 | @0.35 clay | Y.Y/YaY/.Y.;a=pink_dye
chamberpot_gold | 费尔南达的金夜壶 | @0.41 metal | G.G/GaG/.G.;a=macondo:chamberpot | 当真去卖，才知道只有家徽是金的。
chamberpot_stack | 七十二个夜壶（样品） | @0.57 clay | aaa/aaa/aaa;a=macondo:chamberpot | 整套七十二只，请自备六十八位小姐。
yard_washtub | 洗衣盆 | mac_washing @0.63 | WaW/PUP/PPP;a=ladder
sheets_line | 晾衣绳 | - look14,-20 sharp cloth | TTT/WWW
yard_bucket | 一桶水 | @0.49 metal | .S./PUP/.P.
yard_iron | 炭熨斗 | @0.34 metal | .S./III/III

# wall | 马孔多·灯与墙 | oil_lamp
oil_lamp | 煤油灯 | l12 @0.34 glass | .d./.a./NGN;a=glowstone_dust
turks_lamp_table | 彩玻璃台灯 | l12 @0.72 glass | ava/.t./.G.;a=orange_stained_glass_pane;v=red_stained_glass_pane
candlestick | 单支烛台 | l9 @0.2 metal | O/n
candelabra | 五支烛台 | l12 @0.28 metal | OOO/nnn/.I.
turks_torchere | 落地烛台 | l13 @1.05 metal | OOO/.G./GGG
house_farol | 铁皮提灯 | c l12 @0.57 cut.62 metal | .h./dOd/nnn
gal_lantern | 大帆船的船灯 | c l12 @0.5 metal | .C./dld/CCC
signal_lamp | 红绿信号灯 | l9 @0.28 metal | .n./ata/III;a=red_stained_glass_pane
chandelier_brass | 黄铜枝形吊灯 | c =chandelier(drop=0) metal | .h./OGO/OGO
chandelier_crystal | 水晶吊灯 | c =chandelier(kind='crystal',drop=0) metal | .h./OGO/pGp
chandelier_wheel | 车轮吊灯 | c =chandelier(kind='wheel',drop=0) | .h./lPl/PlP
chandelier_iron | 铁圈烛灯 | c =chandelier(kind='iron',drop=0) metal | .h./OIO/OIO
chandelier_ball | 奶白球吊灯 | c l14 @1.25 glass | .G./aGa/DaD;a=glowstone
lamp_silk | 粉绸灯罩 | c l12 @0.9 cut.75 cloth | .G./aaa/aRa;a=pink_wool
lamp_tiffany | 铅条彩玻璃灯 | c l12 @0.95 cut.75 glass | .G./aGv/vRa;a=orange_stained_glass;v=green_stained_glass
pendant | 绿罩工矿灯 | c l13 @0.9 cut.6 metal | .I./.I./aRa;a=green_dye
turks_lamp_red | 马赛克吊灯·红 | c l11 @0.62 cut.5 glass | .N./aGa/.t.;a=red_stained_glass_pane
turks_lamp_blue | 马赛克吊灯·蓝 | c l11 @0.7 cut.5 glass | .N./aGa/.t.;a=blue_stained_glass_pane
turks_lamp_star | 星孔铜灯 | c l11 @0.6 cut.45 sharp metal | .N./CtC/.C.
turks_lamp_billiard | 台球桌灯 | c l14 @1.05 metal | S.S/aGa/R.R;a=green_stained_glass
wall_lamp_sconce | 双烛壁灯 | w =wall_lamp() metal | OGO/.G.
wall_lamp_lantern | 铁臂壁灯 | w =wall_lamp(kind='lantern') metal | II/l.
wall_lamp_oil | 煤油壁灯 | w =wall_lamp(kind='oil') glass | dG/.Z
lamp_twin | 双球壁灯 | w l14 glass | aIa/.I.;a=glowstone
ceiling_fan | 吊扇 | c @0.66 look60,-20 metal | .I./PRP/.P.
bulb_string | 彩灯泡 | w l11 glass | TTT/aRv;a=yellow_dye;v=blue_dye
sb_farolillos | 纸灯笼 | w l11 @0.99 | TTT/ata;a=red_dye
wall_clock | 摆钟 | w mac_clocks @0.49 | PaP/dNd/.P.;a=clock
cuckoo_clock | 布谷鸟钟 | w mac_clocks @0.52 | .P./PaP/bFb;a=clock | 全村的一起响，中午尤其吵。
turks_longcase | 红木落地钟 | mac_clocks @0.91 | PGP/PaP/PNP;a=clock
turks_mantel | 两点十一分的座钟 | mac_clocks @0.5 stone | .G./DaD/DGD;a=clock;D=polished_blackstone | 上发条的人走了，没有人敢碰它。
turks_sunburst | 太阳钟 | w mac_clocks @0.5 metal | N.N/.a./N.N;a=clock
vil_cage_clock | 换了鹦鹉的钟 | mac_clocks_tuned @0.92 | SSS/SaS/PPP;a=clock | 鸟飞了，笼子别浪费。
rw_clock | 站台钟 | w @0.39 metal | .I./NaN;a=clock
tower_clock_face | 教堂大钟面 | w @0.63 metal | GGG/GaG/GGG;a=clock
house_monday_u | 永远是三月的星期一 | w paper | r/A/A | 撕了三十页，还是星期一。
barometer | 气压计 | w mac_rain @0.77 | PNP/PaP/.d.;a=redstone_torch | 指着“晴”。雨下了四年，它没改口。
picture_remedios_daguerreotype | 蕾梅黛丝的银版相 | w =painting('remedios_daguerreotype') | NIN/NaN/NIN;a=poppy
picture_colonel_portrait | 上校像 | w =painting('colonel_portrait') | NAN/NaN/NAN;a=iron_sword
picture_ursula_portrait | 乌尔苏拉像 | w =painting('ursula_portrait') | NAN/NaN/NAN;a=sugar
picture_founders_portrait | 创始人全家福 | w =painting('founders_portrait') | NAN/AaA/NAN;a=painting
picture_map_of_macondo | 马孔多地图 | w =map_wall() | PPP/aaa/PPP;a=map | 四面都是水。画错了。
picture_parchment_genealogy | 家谱羊皮卷 | w =painting('parchment_genealogy') | HHH/HJH/HHH
picture_carnival_queen | 狂欢节女王 | w =painting('carnival_queen') | NAN/NaN/NAN;a=golden_helmet
picture_peso_wall | 一墙钞票 | w =painting('peso_wall') | aaa/aSa/aaa;a=macondo:money_bundle | 刮下来能买一座房子，当时只想换个颜色。
picture_flat_earth_orange | 橙子形的地球 | w =painting('flat_earth_orange') | PAP/AaA/PAP;a=orange_dye | 自己算出来的。没人信。
picture_butterflies_case | 蝴蝶标本 | w =painting('butterflies_case') | ddd/aaa/PPP;a=macondo:butterfly_rest
picture_cinema_poster_b | 死者复活续集海报 | w =painting('cinema_poster_b') | aAa/AAA/aAa;a=blue_dye
picture_fernanda_arms | 德尔·卡皮奥家徽 | w =painting('fernanda_arms') | G.G/GaG/.G.;a=red_dye
picture_saint_a | 圣像画·甲 | w =painting('saint_a') | NAN/GaG/NAN;a=blue_dye
pic_ship | 轮船油画 | w @0.92 | SSS/SaS/SSS;a=oak_boat
pic_dog | 狗的肖像 | w @0.9 | SSS/SaS/SSS;a=bone
pic_alps | 没人去过的雪山 | w @0.92 | SSS/SaS/SSS;a=snowball | 挂它的人没见过雪，画它的人也没有。
pic_cert | 香蕉评比奖状 | w @0.92 | SAS/AaA/SAS;a=macondo:banana_bunch | 头奖是一把香蕉。
photos_a | 一墙相片 | w @0.72 paper | AIA/IAI/AIA
turks_portraits | 十七个奥雷里亚诺（缺几位） | w @0.66 | AAA/GIG/AAA | 同一双眼睛，同一个灰十字，不同的妈。
poster_circus | 马戏团海报 | w paper | rAy/AAA/yAr
poster_company | 香蕉公司招工海报 | w paper | aAy/AAA/yAa;a=blue_dye | 包吃包住，天气公司负责。
strike_sheet | 星期五，车站 | w paper | A/J/A | 带上孩子，说是没事的。
turks_hang_a | 挂毯·红蓝 | w @0.88 cloth | SSS/rar/rar;a=blue_wool
mirror_oval | 椭圆镜 | w @0.9 glass | .N./NdN/.N.
turks_mirror | 镀金镜 | w @0.8 glass | GdG/GdG/GdG
house_wall_piece_mirror | 蒙了黑布的镜子 | w @1.1 glass | aaa/adG/.dG;a=black_wool | 蒙上以后，里面的人歇一会儿。
wall_plates | 墙上的盘子 | w =wall_plates() clay | a.a/.a.;a=bowl
curtains | 红窗帘 | w =curtains() cloth | SSS/r.r/r.r
house_hooks_coats | 一排外套 | w @0.84 cloth | PPP/HaH;a=brown_wool
house_wall_piece_keys | 钥匙板 | w | PPP/nNn/nNn
house_bell_pull | 拉铃绳 | w @0.95 cut.4 cloth | G/r/r
crucifix_wall | 十字架 | w =crucifix() | .S./SbS/.S.
plaza_g_fish | 彩窗·金鱼 | w glass | aaa/aua/aaa;a=blue_stained_glass_pane;u=macondo:goldfish
plaza_g_ice | 彩窗·冰块 | w glass | aaa/aua/aaa;a=light_blue_stained_glass_pane;u=ice
plaza_g_banana | 彩窗·香蕉 | w glass | aaa/aua/aaa;a=yellow_stained_glass_pane;u=macondo:banana_bunch
plaza_g_ship | 彩窗·帆船 | w glass | aaa/aua/aaa;a=cyan_stained_glass_pane;u=oak_boat
plaza_g_rose | 玫瑰花窗 | w glass | ava/vuv/ava;a=red_stained_glass_pane;v=blue_stained_glass_pane;u=yellow_stained_glass_pane

# wonder | 马孔多·奇物 | goldfish
goldfish | 小金鱼 | @0.12 look16,-20 sharp metal | NNN/N.N/NNN | 八粒金子做一条，熔了还是八粒。
goldfish_unfinished | 还差几片鳞的金鱼 | @0.28 metal | NN./N.a/III;a=redstone | 他说歇一会儿，去看马戏团了。
house_fish_tin | 装金鱼的铁罐 | mac_fish_tin @0.5 metal | III/IaI/III;a=macondo:goldfish | 十七条。凑够二十五条，全部熔掉。
goldsmith_bench | 上校的工作台 | =goldsmith_bench() | auv/PPP/S.S;a=macondo:goldfish;u=anvil;v=macondo:oil_lamp
ice_block | 冰块 | mac_ice l4 @0.81 glass | aaa/ava/aaa;a=packed_ice;v=diamond | 摸一下五个里亚尔。烫手。
magnet_ingots | 磁铁锭 | mac_gyp_magnets @0.56 metal | IRI/n.n | 锅碗瓢盆会跟着走。
telescope | 望远镜 | mac_gyp_telescope @0.89 | C../.aC/S.S;a=spyglass | 五里亚尔，邻居的睫毛就到眼前。
magnifying_glass | 大放大镜 | @0.3 glass | NDN/.N./PPP | 能烧蚂蚁，能烧船队，能烧自己。
daguerreotype_camera | 银版照相机 | @0.78 | PPP/daP/S.S;a=iron_ingot | 拍不到上帝，就算证明完毕。
alembic | 蒸馏器 | l6 @0.62 metal | .C./CgC/.t. | 出来的不是金子，是锅巴。
retort_stand | 曲颈瓶架 | l5 @0.5 metal | .S./gSg/III
athanor | 炼金炉 | =athanor() stone | .g./BaB/BBB;a=blast_furnace | 一点就冒烟，一冒烟就有人喊吃饭。
alchemy_lab | 炼金工作台 | =alchemy_lab() | gug/avx/PPP;a=macondo:athanor;u=brewing_stand;v=macondo:alembic;x=macondo:retort_stand | 七种金属，一口锅，一位生气的太太。
astrolabe | 星盘 | @0.5 metal | NGN/GaG/PPP;a=compass
compass_box | 罗盘盒 | mac_compass @0.34 | PdP/PaP;a=compass
water_pipe | 水烟 | @0.6 glass | .t./GhH/gUg;H=leather
parchments | 梅尔基亚德斯的羊皮卷 | - @0.45 paper | HJF/HHH | 写的是你。先别翻到最后。
suitcase_gypsy | 梅尔基亚德斯的皮箱 | @0.6 | .a./HXH;a=map | 装着两回死亡和一套换洗衣服。
dentures_glass | 开了黄花的假牙 | @0.2 glass | .a./bgb;a=dandelion | 牙是假的，花是真的。
book_stack | 一摞旧书 | @0.45 paper | .K/KK
west_books_tower | 摇摇欲坠的书堆 | @0.66 paper | K/K/K | 靠着蟑螂和友谊撑住。
flying_carpet | 飞毯 | - @1.23 look45,-36 cloth | arv/FFF;a=blue_carpet;r=red_carpet;v=orange_carpet | 短途，只收碎金子，不找零。
vil_memory_machine | 记忆机器 | mac_memory_machine @0.9 | AAA/SaS/P.P;a=clock | 摇到“奶牛”就卡住。
gyp_machine | 忘忧机 | mac_gyp_memory @0.6 | .R./PaP/PnP;a=clock | 用过的人都说没用过。
gyp_memory_a | 罐装往事·粉 | l5 @0.85 glass | .P./dad/.P.;a=pink_dye | 开盖后概不退换。
gyp_syrup | 隐身糖浆 | @0.56 glass | .P./.a./.g.;a=honey_bottle | 喝了看不见。发明人也找不到了。
turks_crystal | 水晶球 | mac_gyp_ball l7 @0.52 glass | .D./DaD/.G.;a=ender_pearl | 里面有座镇，正在起风。
gyp_nailbed | 钉子床 | @0.94 | nnn/nnn/PPP | 比客栈便宜，翻身加钱。
gyp_ornithopter | 扑翼机 | - @2.1 look50,40 sharp | F.F/SaS/F.F;a=phantom_membrane | 第十次。前九次在地上还能找着。
gyp_snakeman | 不听父母话的人 | mac_gyp_snake @0.9 | .a./vvv/vvv;a=leather_helmet;v=green_wool | 从小就不听话。
umbrella | 撑开的黑伞 | - @0.55 sharp cloth | .a./aaa/.S.;a=black_wool | 下了四年，它只歇过一个下午。
rain_paperboat | 纸船 | - @0.64 paper | A.A/AAA | 客厅到厨房，单程。
rain_weatherhouse | 晴雨小屋 | mac_rain @0.4 | .P./PaP/PPP;a=water_bucket | 晴天姑娘四年没出过门。
cloud_jar | 一罐天气 | l3 @0.86 glass | .G./DWD/.a.;a=moss_block | 明天的。盖子别拧松。
across_heap | 一堆黄花 | - @0.9 plant | aa/aa;a=dandelion | 下了一整夜。铲子在门外。
across_p_flowerman | 黄花堆的人 | @1.05 plant | .a./aaa/aaa;a=dandelion | 没人见过雪，照着书堆的。
money_bundle | 一捆比索 | - @0.24 paper | AaA;a=green_dye | 糊完墙还剩这么些。
house_bones_bag | 咯嗒响的骨头袋 | @0.9 cloth | bTb/bbb/HbH | 不管放哪儿，它都换地方响。
sheets_ascending | 升天的床单 | - l7 @0.8 look14,-20 cloth | W.W/.W./F.F | 绣金线的那条，费尔南达还在催。
shroud_frame | 阿玛兰妲的寿衣 | @0.85 | SSS/STS/SWS | 绣完那天她就走，所以不急。
embroidery_frame | 刺绣绷架 | @0.8 | SrS/WyW/S.S | 绣了四年，还差一朵。
sewing_machine | 踏板缝纫机 | @0.8 | III/.nP/SPS
turks_dummy_dress | 人台·红裙 | @0.9 cloth | .r./rrr/.S.
house_one_doll_red | 蕾梅黛丝的娃娃·红 | @0.8 cloth | .H./rWr/.H. | 脸朝墙的那只，是自愿的。
house_doll_house | 娃娃屋 |  | BBB/PaP/PPP;a=macondo:house_one_doll_red
pianola | 自动钢琴 | mac_pianola =pianola() | OAO/PoP/QQQ | 里面没有人。拆开看过了。
pianola_open_guts | 被拆开研究的自动钢琴 | @0.95 | T.T/ToT/QPQ | 装回去多出三颗螺丝，曲子多出一段。
piano | 立式钢琴 | =piano() | PPP/PoP/QQQ
gramophone | 留声机 | mac_gramophone @0.6 metal | .aa/.G./PRP;a=copper_ingot | 礼拜六放狐步舞，隔着铁丝网也能学会。
west_phono_hen | 放狐步舞的母鸡 | mac_henphono @0.72 | .aa/uG./PRP;a=copper_ingot;u=egg | 咯咯，咯咯，转身。
accordion | 好汉弗朗西斯科的手风琴 | mac_accordion @0.36 | PrP/ArA/PrP | 赢过魔鬼。二手。
turks_violin | 小提琴 | - @0.75 | .TS/PoT/PP.
turks_harp | 竖琴 | @1.05 | GGG/GTT/GTG
music_box | 八音盒 | mac_musicbox @0.4 | .d./PoP/PNP
toy_ballerina | 发条舞女 | @0.35 metal | .a./aNa/.C.;a=pink_dye
toy_monkey_drum | 打鼓的铁皮猴 | @0.4 metal | .r./HnH/.C.
toy_bear_clock | 肚里有钟的熊 | @0.36 | HaH/HHH;a=clock
turks_carousel | 旋转木马 | l6 @0.78 | rWr/SaS/GGG;a=saddle | 一个铜板，三圈。
south_toytheatre | 纸板戏院 | l6 @0.72 | rPr/rAr/PPP
aeroplane_toy | 铁皮飞机 | - @0.33 metal | .n./nRn/.n.
mini_train | 铁皮火车 | - @0.8 metal | nnn/yyC
chess_board | 棋盘 | @0.3 | aba/PPP;a=quartz;b=coal
playing_cards | 庇拉尔·特尔内拉的纸牌 | - mac_cards @0.2 look60,-20 paper | .A./ArA/.A. | 准不准，看你敢不敢再问。
lottery_tickets | 佩特拉的彩票 | - @0.24 paper | AAA/rJr | 中了是兔子，没中也是兔子。
turks_roulette | 轮盘 | mac_raffle @0.9 | .N./rar/PPP;a=black_dye
vil_armour | 从河里吸上来的铠甲 | mac_armour @0.99 metal | III/IbI/I.I | 里面那位不肯出来。
sabre | 军刀 | w @0.42 metal | n/n/S
rifles_stack | 架着的步枪 | @0.5 | n.n/nPn/P.P | 两派的都有，混着放，挺和气。
machine_gun_tripod | 马克沁机枪 | @0.62 metal | III/.Ia/n.n;a=gunpowder | 那天车站上有十四处，后来说是零。
gal_cannon | 长苔的船炮 | @1.12 metal | CCC/VC./P.P | 炮口里住着一窝青蛙。
gal_anchor | 离海十二公里的锚 | @1.32 metal | .I./nIn/III | 抛得很准，海没跟上。
gal_captain | 等风的船长 | @0.98 | .a./rbr/HbH;a=orange_tulip | 衣领里长了草，他说是春天。
bicycle | 加斯通的脚踏车 | @0.64 sharp metal | n.H/III/n.n | 绕镇一圈，后面跟着全镇的狗。
west_press | 印刷机 | mac_press metal | III/IAI/PJP | 缺“自由”两个字，别的都能印。
west_dream_mobile | 梦的吊饰 | c - @0.82 look10,-20 sharp | SSS/TTT/pNe | 没做梦的也可以挂。

# town | 马孔多·市井 | turks_register
counter | 柜台 | =counter(w=3) | ZZZ/PPP/PPP
counter_glass | 玻璃柜台 | =counter(w=3,glass=(-1,0,1)) | DDD/NNN/PPP
shop_shelves_general | 杂货货架 | =shop_shelves(w=4) | gag/PPP/PPP;a=barrel
shop_shelves_pharmacy | 药房货架 | =shop_shelves(w=4,kind='pharmacy') | gQg/PPP/PPP
shop_shelves_cloth | 布料货架 | =shop_shelves(w=4,kind='cloth') | rav/PPP/PPP;a=blue_wool;v=yellow_wool
turks_register | 黄铜收银机 | @0.5 metal | NNN/GRG/PPP
turks_scales | 黄铜天平 | @0.45 metal | NNN/C.C/.P.
turks_slipper_rack | 拖鞋架 | @0.8 | rar/PPP/ara;a=yellow_wool
turks_handcart | 遮阳推车 | @0.99 | rWr/S.S/aPa;a=stick
turks_awning_red | 遮阳篷·红 | w @1.42 cloth | rWr/n.n
turks_awning_blue | 遮阳篷·蓝 | w @1.28 cloth | aWa/n.n;a=blue_wool
south_brolly_red | 太阳伞·红白 | - @0.52 cloth | .r./WrW/.S.
turks_sign_key | 招牌·钥匙 | w @1.2 metal | nnn/PNP
turks_sign_cup | 招牌·咖啡 | w @1.4 metal | nnn/PaP;a=cocoa_beans
turks_sign_moon | 招牌·月亮 | w @1.3 metal | nnn/PaP;a=glowstone_dust
south_sign_scissors | 招牌·剪刀 | w @1.15 metal | nn/.a;a=shears
south_sign_cock | 招牌·公鸡 | w @1.15 metal | nn/.F
bar_counter | 吧台 | =bar_counter(w=4) | CCC/gPg/PPP
bar_back | 酒柜 | =bar_back(w=4) | gdg/gPg/aPa;a=barrel
billiard_table | 台球桌 | =billiard_table() | PaP/PPP/N.N;a=green_wool | 罢工第三天，工人领先一局。
cue_rack | 球杆架 | w =cue_rack() | PPP/SSS/P.P
barber_chair | 理发椅 | =barber_chair() | r../rrr/III
barber_corner | 理发店的一面墙 | =barber_corner() | GdG/gag/PPP;a=macondo:barber_chair
turks_barber_pole | 理发店转灯 | @1.2 metal | .G./rWa/.G.;a=blue_wool
south_dentist_chair | 梅尔基亚德斯牙科椅 | @0.8 | H../HHH/nIn | 坐上去的人，牙都不疼了。
cinema_seats | 影院座椅 | =cinema_seats(w=3) | rrr/ZZZ/PPP
cinema_screen | 死人会动的银幕 | =cinema_screen() | rWr/rWr/PPP | 观众把椅子砸了。
projector | 手摇放映机 | mac_film =projector(face='south') | nn./.It/S.S | 上周死的人，它这周又放出来了。
school_desk | 双人课桌 | =school_desk(face='south') | PPP/S.S/PPP
blackboard | 黑板 | =blackboard() | PPP/aaa/PPP;a=black_dye
globe | 地球仪 | =globe() | .N./NaN/.Z.;a=blue_terracotta
telephone | 烛台电话 | mac_telephone @0.2 metal | nR./.n./.I. | 没有人接，也没有人挂。
telephone_wall | 墙上电话 | w mac_telephone @0.61 | aPa/PRn/.P.;a=copper_nugget
telegraph | 电报机 | mac_telegraph @0.33 metal | .nn/AR./PPP | 前线来电：在下雨。
typewriter | 打字机 | mac_typewriter @0.35 metal | .A./IRI/nnn | 只写过公文。
punch_clock | 打卡钟 | mac_punch @0.8 | PaP/PAP/PRP;a=clock | 迟到扣钱，早到它看不见。
pill_jar | 公司万能蓝药片 | mac_pill @0.26 glass | ddd/aaa/ddd;a=lapis_lazuli | 治头疼、断腿、罢工。都是一种。
desk_fan | 台扇 | @0.4 sharp metal | nnn/nRn/.I.
gas_pump | 加油机 | metal | .a./rRr/III;a=glass | 方圆百里只有一辆车。
car_orange | 橙色敞篷车 | @0.84 metal | dHH/aaa/I.I;a=orange_wool | 后来让野花盖住了，座位上有只手套。
ticket_office | 售票窗口 | =ticket_office() | PaP/iNi/PPP;a=green_dye
rw_mailbag | 邮袋 | @0.82 cloth | .T./HAH/HHH
luggage_cart | 行李推车 | @0.85 | XHX/PPP/I.I
rw_name | 站牌·马孔多 | w @1.23 | IaI/aWa/IaI;a=green_dye
rw_timetable | 列车时刻表 | w @0.78 paper | PAP/PaP/PAP;a=black_dye
rw_bell | 站台铃 | w mac_station_bell @0.85 metal | II/.a;a=bell
rw_table | 炸糕摊子 |  | aaa/PPP/S.S;a=pumpkin_pie | 那天以后叠起来，没再打开。
sb_ice_tub | 手摇冰桶 | @0.63 | nnS/PaP/PPP;a=ice | 不摇不甜。
sewing_corner | 裁缝角 | =sewing_corner() | aru/PPP/S.S;a=macondo:sewing_machine;u=macondo:turks_dummy_dress
spinning_loom | 手织机 | =spinning_loom() | SSS/STS/SrS
workbench | 木匠台 | =workbench() | axv/PPP/S.S;a=iron_axe;x=shears;v=iron_ingot
tool_rack | 工具墙 | w =tool_rack() | axv/PPP;a=iron_axe;x=iron_shovel;v=iron_hoe
forge | 铁匠炉 | =forge() stone | BBB/ata/BuB;a=brick;u=anvil
cart | 干草牛车 | =cart() | mmm/PPP/SPS
pew | 教堂长椅 | =pew(face='south') | P../PPP/P.P
altar | 祭台 | =altar() stone | OaO/WWW/qqq;a=macondo:crucifix;q=quartz_block
retable | 金漆大祭坛 | =retable() | GaG/ubv/PPP;a=macondo:crucifix;u=macondo:saint_joseph_whole;b=macondo:virgin;v=gold_block
side_altar | 圣母侧坛 | =side_altar() | GGG/GaG/qqq;a=macondo:virgin;q=quartz_block
candle_stand | 许愿烛架 | =candle_stand() metal | OOO/I.I/III
confessional | 告解亭 | =confessional() | PPP/PaP/P.P;a=purple_wool | 弥撒前收小罪，大罪请预约。
font | 洗礼池 | =font() stone | DUD/.D./DDD;D=calcite
pulpit | 讲道台 | =pulpit() | PNP/PrP/PaP;a=ladder | 没有楼梯，神甫是喝着巧克力上去的。
organ | 缺三根管的管风琴 | mac_organ =organ() | III/oQo/PPP | 缺的三根在铁匠那儿。
crucifix | 台式十字架 | @0.27 | nSn/.b./.Z.
virgin | 圣母像 | @0.62 stone | .G./aWa/aYa;a=light_blue_dye
saint_joseph_whole | 圣约瑟石膏像 | @0.55 stone | .Y./YGY/YYY | 比看上去沉。
saint_joseph | 摔出金币的圣约瑟 | @0.68 stone | .Y./YaY/NNN;a=macondo:saint_joseph_whole | 三个陌生人寄存的，一直没来取。
house_kneeler | 跪凳 |  | Pa./P../Prr;a=book
plaza_altar_gold | 圣体光 | @0.62 metal | N.N/.G./NGN
censer | 香炉 | c @0.4 metal | h/G/a;a=blaze_powder
plaza_bell | 会说话的大钟 | mac_bell @0.77 metal | .C./CCC/CnC | 死人也会被吵醒，概不负责。
turks_coffin | 松木棺材 | @0.84 | PPP/PHP/PPP | 可以试躺。
house_stone_cross | 石十字架 | @1.3 stone | .D./DDD/.D.;D=mossy_cobblestone | 名字留着，慢慢填。
turks_fountain | 小喷泉 | @0.84 stone | .a./sUs/ddd;a=prismarine_shard
house_tile_fountain | 瓷砖壁泉 | stone | .d./dUd/sss
sb_golden_boy | “金童”乐园的金童 | @1.75 metal | .G./GaG/GGG;a=lantern

# green | 马孔多·花鸟 | bird_cage_tall
plant_fern | 大盆蕨 | =plant() clay | a/k;a=fern
palm_pot | 蓝盆芭蕉 | sharp clay | aaa/.k.;a=big_dripleaf
house_begonia_1_clay | 秋海棠·粉 | @0.66 clay | ava/.k.;a=oak_leaves;v=pink_dye
house_begonia_4_red | 秋海棠·白 | @0.71 clay | ava/.k.;a=oak_leaves;v=white_dye
house_begonia_7_blue | 秋海棠·红 | @0.67 clay | ava/.k.;a=oak_leaves;v=red_dye
house_fern_hang | 吊兰 | c @0.98 sharp plant | .h./aka/a.a;a=fern
turks_vase_red | 青花瓶·红玫瑰 | @0.6 clay | aa/.Y;a=poppy
turks_vase_dry | 忘了换水的花 | @0.6 clay | aa/.Y;a=dead_bush | 他说明天换水。
gal_orchid_pink | 兰花·粉 | - @1.5 sharp plant | aa/V.;a=pink_tulip
gal_lily | 血红百合 | - @0.87 sharp plant | aaa/VVV;a=red_tulip
west_paper_flower_a | 纸花·粉 | - @0.79 paper | A/a/S;a=pink_dye
across_garland_a | 毛毡玫瑰花串 | w @0.96 cloth | TTT/rar;a=pink_wool
bird_cage_small | 藤编鸟笼 | c mac_cages @0.74 sharp | .T./SFS/SSS
bird_cage_tall | 黄铜鸟笼 | c mac_cages @0.63 sharp metal | .N./NFN/NNN
birdcage_standing | 立式鸟笼 | =birdcage(kind='standing',bird=2) sharp metal | a/S/Z;a=macondo:bird_cage_tall
aviary | 铜栅大鸟舍 | =aviary(birds=0) sharp metal | aaa/v.v/vuv;a=cut_copper_slab;v=copper_bars;u=flowering_azalea
macaw_perch | 金刚鹦鹉 | @0.9 | .r./aFS/.P.;a=blue_dye | 换过一座钟，后悔的是钟。
sb_parrot_table | 鹦鹉腿茶几 | @1.12 | PPP/FrF/PPP
heron_white | 白鹭 | @0.42 cloth | .W./WFF/S.S
heron_pink | 粉鹭 | @0.46 cloth | .a./aFF/S.S;a=pink_wool
peacock | 开屏孔雀 | @0.7 sharp cloth | FeF/FaF/.S.;a=blue_wool | 晚上叫起来像在骂人。
rooster_fighting | 斗鸡 | @0.36 cloth | r../FMF/n.n | 别看它。它会当真。
cockpit_scale | 斗鸡秤 | @0.6 | nSn/HSI/.P. | 斤两要准，命不论。
dovecote | 鸽舍 | =dovecote() | mmm/PFP/.L.
chicken_coop | 鸡舍 | =chicken_coop(hens=0) | mmm/PaP/S.S;a=egg
stall | 牲口栏 | =stall() | SaS/PMP/S.S;a=water_bucket
yard_nest | 一窝蛋 | - @0.43 | MaM/.M.;a=egg
turtle_gold | 镶宝石的金乌龟 | @0.5 metal | .G./GeG/N.N | 沉，所以慢。
white_dog | 大白狗 | @0.48 cloth | b.W/WWW/W.W
crocodile | 稻草填的鳄鱼 | @0.9 plant | aaa/MMM/b.b;a=green_dye | 填的是稻草。放心。
snake | 响尾蛇（标本） | @0.36 cloth | HHb/H../HHH
scorpion | 蝎子 | - @0.15 look45,-36 plant | ..a/aa./n.n;a=black_dye | 浴室里数过四只，这是第五只。
ants_trail | 一队红蚂蚁 | - @0.75 look75,-20 sharp plant | aaa;a=redstone | 排得很齐，知道要去哪儿。
butterfly | 马乌里肖·巴比伦的黄蝴蝶 | c - @0.45 look30,-60 sharp cloth | y.y/yFy | 人没到，它们先到。
butterfly_rest | 停着的黄蝴蝶 | - @0.24 look52,-36 sharp cloth | yFy
gal_morpho | 蓝闪蝶 | c - @0.4 look30,-60 sharp cloth | a.a/aFa;a=light_blue_dye
fish_tropical | 雨大得能游进屋的鱼 | c - @0.3 look10,-65 sharp cloth | .y./yac;a=tropical_fish;c=blue_dye
'''

ALSO = '''
sack_closed 扎了口的麻袋
sack_beans 一袋豆子
sack_maize 一袋玉米
sack_rice 一袋米
sack_salt 一袋盐
sack_coal 一袋煤
pan 挂着的平底锅
book_piles 书堆
bookshop_table 堆书的长桌
shop_shelves_spices 香料货架
shop_shelves_books 书店货架
chair_stair 台阶椅
bench_cane 藤长椅
picture_company_poster 香蕉公司海报
picture_ice_factory_poster 制冰厂海报
picture_timetable 时刻表
picture_cotes_raffle 佩特拉的抽奖海报
picture_lottery_divine_providence 神意彩票
picture_station_clock 站台钟面
picture_wanted_liberals 自由派通缉令
picture_peso_wall_small 几张钞票
picture_parchment_sanskrit 看不懂的羊皮卷
picture_cinema_screen 银幕
picture_baroque 静物画
picture_prairie_ride 骑手
picture_sunset 日落
picture_plant 盆栽画
picture_tides 潮水
picture_cotan 菜窗
picture_finding 找东西的人
picture_alban 旧城
south_crate 一箱香槟
south_crate_shut 没开封的香槟
south_cans 胶片盒
south_shelf_store 杂货搁板
south_shelf_paint 颜料搁板
south_shelf_apothecary 药瓶搁板
south_shelf_sweets 糖果搁板
south_pegs_guests 客人的外套
south_pegs_shop 店里的挂钩
south_pegs_lady 夫人的挂钩
south_pegs_kitchen 厨房的挂钩
south_pegs_smith 铁匠的挂钩
south_rabbits_a 兔子
south_rabbits_b 兔子又多了
south_rabbits_c 还是兔子
south_bones 剩骨头
south_eggs 一盆鸡蛋
south_star 星星灯
south_wreath 花环
south_reel 电影胶片轮
south_moon 纸月亮
south_lion 狮子头
south_vulture 秃鹫
south_mask_joy 笑脸面具
south_mask_woe 哭脸面具
lamp_one 单球壁灯
swallow 燕子
drinks_tray 酒水托盘
voucher 公司购物券
shoes_a 几双鞋
shoes_b 又几双鞋
shoes_c 剩下的鞋
newspaper 旧报纸
photos_b 又一墙相片
pic_palms 棕榈画
pic_boat 小船画
pic_fruit 香蕉静物
pic_engine 机器图纸
pic_ball 舞会合影
pic_map_us 别人的地图
pic_sampler 十字绣
plates 一排彩盘
quail 养鹌鹑的抽屉
bedside_dark 深色小几
bedside_white 白漆小几
bedside_red 红木小几
wash_basin 小洗手盆
beer_crate 啤酒箱
bundle 行李卷
bulb_bar 灯泡杆
oil_stain 一摊机油
tyre_wall 挂着的轮胎
file_piles 一摞档案
glove 一只手套
radio 收音机
rackets 网球拍
croquet 槌球
lab_glass 实验室玻璃瓶
killing_jars 毒瓶
fish_trophy 挂着的大鱼
camp_kitchen 野餐炊具
overalls 工装裤
peacock_walk 散步的孔雀
shepherd_lie 趴着的狼狗
pith_helmet 软木盔
hat_panama 巴拿马草帽
hat_straw 草帽
hat_vueltiao 编花草帽
hat_kepi 军帽
hat_fez 红毡帽
sofa_brown 软沙发·棕
sofa_green 软沙发·绿
sofa_pink 软沙发·粉
sofa_orange 软沙发·橙
sofa_lime 软沙发·草绿
armchair_blue 软扶手椅·蓝
armchair_light_blue 软扶手椅·浅蓝
armchair_pink 软扶手椅·粉
armchair_orange 软扶手椅·橙
armchair_lime 软扶手椅·草绿
stove_green 铸铁炉·绿
stove_blue 铸铁炉·蓝
desk_dark 深色办公桌
desk_red 红木办公桌
desk_white 白漆办公桌
turks_dial 钟面
turks_petals 掉了的花瓣
turks_papers 几张纸
turks_gear 齿轮
turks_marble_col 大理石柱
turks_music_stand 谱架
turks_rack_junk 旧货架
turks_rack_ware 五金架
turks_rack_kitchen 厨具架
turks_rack_pawn 当铺架
turks_rack_cloth 布架
turks_pots 一排锅
turks_herbs 干草药
turks_sacks 三袋干货
turks_boxes 几个盒子
turks_letters 一捆信
turks_ledger 账本
turks_commode 金镜梳妆台
turks_crate_toys 一箱玩具
turks_tabouret_b 螺钿小几·黑
turks_tabouret_c 螺钿小几·绿
turks_vase_mixed 青花瓶·杂花
turks_rug_b 波斯毯·蔷薇
turks_rug_f 礼拜毯
turks_coffin_white 白棺材
turks_opera 歌剧海报
turks_hand 手相图
house_shawl_black_plain 黑披肩
house_garland 花环
house_records 唱片
house_lamp_hang 吊灯
house_washing 洗澡用的东西
house_hall_bench_plank 门厅木长椅
house_hall_bench_black 黑漆长椅
yard_bridles 马具
yard_jars 几罐蜜饯
yard_loaves 一排小面包
yard_soap 肥皂
yard_saws 锯子
yard_linen 叠好的床单
across_felt_red 毡玫瑰·红
across_felt_pink 毡玫瑰·粉
across_felt_white 毡玫瑰·白
across_felt_yellow 毡玫瑰·黄
across_scatter 撒了一地黄花
across_drift 黄花堆到门口
across_papers 散开的纸
across_boots 靴子
rain_cups 橙色蘑菇
rain_fungus 木耳
rain_boots 雨靴
rain_oilskins 雨衣
rain_pail 接雨的桶
rain_basin 接雨的盆
rain_umb_red 红伞
rain_umb_yellow 黄伞
rain_umb_blue 蓝伞
rain_umb_pink 粉伞
rain_umb_leaf 绿伞
rain_umb_sky 天蓝伞
rain_umb_candy 糖果伞
rain_umb_orange 橙白伞
rw_hats 草帽摊
rw_garland 车头花环
rw_wreath 花圈
rw_table_b 甜香摊子
rw_table_c 蓝炸糕摊子
gyp_key 被吸过来的钥匙
gyp_nail 被吸过来的钉子
gyp_pot 被吸过来的锅
gyp_horseshoe 马蹄铁
plaza_fruit 几个橙子
butterfly_b 黄蝴蝶
butterfly_c 黄蝴蝶
fish_tropical_red 红热带鱼
fish_tropical_blue 蓝热带鱼
gal_morpho_b 蓝闪蝶
map_wall 挂着的马孔多地图
chair_arm 方扶手椅
armchair_brown 软扶手椅·棕
house_armchair_violet_brocade_ebony 紫锦扶手椅
house_pot_stool 鎏金脚凳
rw_pouf 圆墩
turks_cushions 一摞坐垫
bench_settle 围板长凳
rw_bench3 站台长椅
sofa_light_blue 软沙发·蓝
turks_divan_blue 红蓝长榻
bed_canopy 白帐四柱床
bed_net 纱帐床
cot_iron 铁架床
house_bed_iron_red_stripe 铁床·红条
house_bed_iron_ochre_knit 铁床·姜黄毯
house_bed_wood_ochre_quilt_pine 雕花木床·百衲被
house_bed_wood_sky_sprig_white 雕花木床·白
house_twin_cradle 双胞胎摇篮
house_moses_basket 藤编婴儿篮
divider 粉花屏风
turks_screen_wave 海浪屏风
pram 婴儿车
table_cloth_red 红布桌
table_stone 石桌
table_low 矮茶几
house_round_table_sky_lattice 蓝格圆桌
house_checkers 棋桌
rw_tableset 餐车小桌
bedside_oak 双层小几
house_nightstand_bible 圣经床头柜
house_nightstand_water_pine 水瓶床头柜
house_nightstand_pills_mahog 药瓶床头柜
telegraph_desk 报务员的桌子
chest_of_drawers_mirror 带镜三屉柜
house_dresser_white_toilet 白漆梳妆台
plaza_vanity 化妆桌
bookcase_small 矮书架
house_etagere 多层瓷架
sideboard 餐边柜
house_drawers 百子柜
filing_cabinet 四屉文件柜
safe 黑保险箱
house_modern_trunk 立式衣箱
turks_rug_c 波斯毯·绿
turks_rug_d 回纹毯
stove_white 铸铁炉·白
hoosier 面点柜
sink_white 白瓷水槽
house_chopping 切菜台
house_dough 和面板
tin_plates 铁皮盘子
yard_candy_pony 糖马
yard_onions 洋葱串
cream_pie 奶油派
aspic 肉冻
turks_wine 红酒和奶酪
sack_flour 一袋面粉
sacks 一排麻袋
house_cheese_shelf 奶酪架
crates_stack 香蕉箱垛
crates_mango 芒果箱
water_jars 滴水石缸
yard_churn 奶桶
yard_quern 手推磨
yard_press 奶酪压机
yard_basket_eggs 一篮鸡蛋
tea_trolley 酒水推车
washbasin 带镜洗脸架
house_laundry 洗衣篮
ladder_towel 毛巾架
turks_broom 扫帚和桶
water_cooler 办公室饮水机
rain_candles_a 停电备用蜡烛
vil_clay_lamp 陶油灯
rw_coachlamp 车厢壁灯
chandelier_electric 五月花式电灯
turks_chandelier 店堂烛灯
lamp_opal 乳白碗灯
turks_lamp_green 马赛克吊灯·绿
wall_lamp_electric 单球壁灯
turks_sconce 镀金烛台
clock_case 落地钟
across_p_clock_alarm 闹钟
calendar 月历
picture_anatomy_chart 人体解剖图
picture_cinema_poster_a 电影海报
picture_saint_b 圣像画·乙
pic_train 黄火车油画
pic_lady 夫人肖像
pic_moon 月相图
pic_fishes 鱼类图谱
turks_hang_d 挂毯·回纹
turks_hang_e 挂毯·紫
mirror_wall 细框镜
house_drapes_green 绿窗帘
pegs 挂衣钉
house_hooks_aprons 一排围裙
hats_wall 挂草帽的墙
house_wall_piece_umbrellas 三把收好的伞
plaza_g_moon 彩窗·月亮
plaza_g_sun 彩窗·太阳
house_gold_sacks 藏起来的金币
flasks 彩色烧瓶
sextant 六分仪
gyp_memory_b 罐装往事·蓝
gyp_orrery 太阳系仪
gyp_dice 大骰子
gyp_kettledrum 定音鼓
umbrella_closed 收起的黑伞
rain_ship 帆船模型
embroidery 刺绣角
turks_dummy_suit 人台·礼服
house_queen_dress 马达加斯加女王礼服
house_one_doll_sky 蕾梅黛丝的娃娃·蓝
piano_roll 自动钢琴纸卷
clavichord 击弦古钢琴
turks_cello 大提琴
turks_mandolin 曼陀林
turks_zither 齐特琴
plaza_drum 军鼓
clock_dancing 不停跳舞的小人
turks_horse 带轮木马
turks_puppets 提线木偶
turks_popgun 软木气枪
dominoes 骨牌
gal_glass 船上的沙漏
west_typecase 铅字柜
shop_shelves_toys 玩具货架
cash_register 方头收银机
scales 老式天平
turks_bolts_a 一垛布匹
turks_slippers 土耳其拖鞋
turks_boots 一排皮靴
turks_last 修鞋的铁砧
turks_vitrine_scent 香水柜
turks_awning_green 遮阳篷·绿
south_brolly_sea 太阳伞·海蓝
turks_sign_shoe 招牌·靴子
turks_sign_eye 招牌·眼睛
turks_sign_lamp 招牌·油灯
south_sign_bottle 招牌·酒瓶
switchboard 电话交换台
adding_machine 加法机
microscope 显微镜
theodolite 经纬仪
engine_stand 拆开的发动机
tyre_stack 一摞轮胎
toolbox 工具箱
oil_drums 油桶
rw_mailrack 分信格
rw_points 道岔标志
rw_sandbags 沙袋
rw_ammo 空的弹药箱
rw_shoebox 擦鞋箱
ice_cart 送冰车
sb_condenser 制冰厂冷凝器
vil_loom 编吊床的织机
turks_toolboard 小工具板
field_tools 靠墙的农具
yard_lathe 木工车床
yard_saddle 鞍架
yard_barrow 独轮车
cart_empty 空牛车
bier 灵床
house_niche_rita 壁龛·圣丽塔
house_shrine 路边神龛
coffin_child 白漆小棺材
turks_wreath_a 花圈
turks_cross_a 铁十字架
plant_palm 棕榈盆栽
house_palm_pot 绿盆小棕榈
house_begonia_2_blue 秋海棠·橙
house_pedestal_vase 花瓶立柱
turks_vase_white 青花瓶·白玫瑰
gal_orchid_white 兰花·白
rain_lilies 雨后红花
west_paper_flower_c 纸花·黄
turks_birdstand 认生的鹦鹉
yard_canary 糖一样的金丝雀
yard_vulture 等着的秃鹫
dove 白鸽
shepherd_sit 狼狗
crab 红螃蟹
ants_cluster 一窝红蚂蚁
'''
