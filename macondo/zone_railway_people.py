"""Railway people: staff in the company's navy blue, the crew of engine no. 11, passengers, and those who have been waiting since the first train.
Same drawing language as people.py; put them with people.put(w, x, y, z, 'rail_guard', ...).  build() writes skins and three caps into the pack."""
from . import rp
from . import people as P
from .people import A_SHIRT, B_SHIRT, F_SHIRT, L_TROU, PEOPLE, apron, barefoot, belt, bodice, boots, coat, cuffs, face, flesh, hair, hang, hem_worn, rolled, shawl, shirt, shoes, skin, skirt, trousers, waistcoat, who

NAVY = ('#2c3f5e', 'cloth', 1.1)


def braces(s, m, y1=10):
    s.B.fill(m, 5, 0, 5, y1); s.B.fill(m, 10, 0, 10, y1); s.Bt.fill(m, 1, 0, 1, 3); s.Bt.fill(m, 6, 0, 6, 3)
    s.B.art(17, 0, ["3....3", ".3..3.", "..33..", "..33..", ".3..3."] + ["3....3"] * (y1 - 4), m)


def soot(s, m, spots, v=None, l=3):
    for x, y in spots: (v or s.B).art(x, y, [".3", "33"], m); (v or s.B).dot(x + 1, y + 1, m, l + 1)


# ------------------------------------------------------------------ on the platform
@who('rail_guard', '列车长', scale=1.03, hat='rail')
def _(s):
    flesh(s, 'olive', hair='#5a4a3c', eyes='#3a2a1c'); s.mats_(uni=NAVY, red=('#a3302c', 'flat'), brass=('#e2b850', 'metal', 1.2), shoe=('#1c1614', 'leather', 1.4), shirt=('#eee7d6', 'linen', .8), chain=('#d9dde0', 'metal'))
    face(s, ["cccccccc", "33444433", "34455443", "3NN33NN3", "3wk33kw3", "33344333", "defffeed", "2dc33cd2"]); hair(s, side=5, back=6, burn=6, over=False)
    shirt(s, 'shirt', neck='high'); trousers(s, 'uni', to=9); shoes(s, 'shoe'); coat(s, 'uni', open_=False, length=16, buttons='brass'); s.b.fill('red', 3, 12, 3, 21); s.b.fill('red', 12, 12, 12, 21); s.A.fill('red', 0, 8, 15, 8); s.A.fill('uni', 0, 9, 15, 9)
    s.B.art(5, 0, ["r4__4r"], 'brass', r='red'); s.At.fill('brass', 0, 1, 3, 2, 3); s.B.art(8, 4, ["45.", "..5", ".5."], 'chain'); s.B.art(4, 6, ["333"], 'red')
    for y in (3, 5, 7, 9): s.B.dot(9, y, 'brass', 4)


@who('rail_clerk', '售票员', scale=.95)
def _(s):
    flesh(s, 'sallow', hair='#2a211c', eyes='#4a3a2a'); s.mats_(shirt=('#e7e0cd', 'linen', .9), vest=NAVY, gar=('#a3302c', 'flat'), vis=('#2f7a4a', 'flat'), trou=('#3c3a44', 'cloth'), shoe=('#241a16', 'leather'), ink=('#4a3a8c', 'flat'), glas=('#c2a04c', 'flat'), brass=('#e2b850', 'metal'))
    face(s, ["cccccccc", "33333333", "33444433", "2nn33nn2", "3wk33kw3", "33244233", "32bbbb23", "223mm322"]); hair(s, side=5, back=6, burn=5, front=["cddccddc"]); s.H.fill('vis', 6, 1, 17, 1, 2.4); s.H.fill('vis', 8, 2, 15, 2, 4.6); s.H.fill('vis', 0, 1, 5, 1, 2); s.H.fill('vis', 18, 1, 31, 1, 2); s.H.art(8, 4, ["4______4", ".44..44."], 'glas')
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=False, bottom=10, buttons='brass'); s.A.fill('gar', 0, 2, 15, 2); s.a.art(4, 10, ["i..i", ".ii."], i=('ink', 3)); s.b.art(7, 1, ["33", "33", "3."], 'gar')


@who('rail_telegraph', '报务员', scale=.98)
def _(s):
    flesh(s, 'wheat', hair='#7a4a2c', eyes='#4a5a40'); s.mats_(shirt=('#9db4bd', 'linen', .9), vest=('#5a4636', 'cloth'), tape=('#f3ead0', 'flat'), trou=('#4c4a44', 'cloth'), shoe=('#2a1c14', 'leather'), pen=('#e0b040', 'flat'), gar=('#3a2f2a', 'flat'), k_=('#2a2320', 'flat'))
    face(s, ["cddccddc", "33444433", "34444443", "2nn33nn2", "3wk33kw3", "3q3443q3", "33333333", "223rr322"]); s.h.add(8, 5, [".-....-."]); hair(s, side=5, back=6, burn=6, front=["defedefe", "d__d___d"]); s.H.art(17, 3, ["444."], 'pen')
    shirt(s, 'shirt', sleeve=8, neck='open'); rolled(s, 'shirt', 6); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=True, bottom=10); s.A.fill('gar', 0, 3, 15, 3)
    for k in range(14): s.B.dot(9 + (k % 3), 1 + k, 'tape', 4 if k % 2 else 3); s.B.dot(6 - (k % 2), 0 + k // 2, 'tape', 4)
    s.B.art(5, 8, ["34343", "k3k3."], 'tape', k='k_')


@who('rail_porter', '搬运工', scale=1.04, hat='rail')
def _(s):
    flesh(s, 'dark', hair='#120e0d', eyes='#22140c'); s.mats_(shirt=('#d9cfb8', 'linen', .9), vest=('#2f6a5a', 'cloth'), str=('#e2c04c', 'flat'), num=('#e2b850', 'metal', 1.2), trou=('#5a4c40', 'cloth'), sand=('#4a3020', 'leather'), belt=('#6b3d22', 'leather', 1.2), rope=('#c9a868', 'coarse'))
    face(s, ["bbbbbbbb", "33444433", "34455443", "3nn33nn3", "3wk33kw3", "34344343", "33wwww33", "233rr332"]); hair(s, side=4, back=5, burn=4, over=False)
    shirt(s, 'shirt', sleeve=6, neck='open'); rolled(s, 'shirt', 5); trousers(s, 'trou', to=8); barefoot(s, 9, sandal='sand'); waistcoat(s, 'vest', open_=False, bottom=10)
    for x in (1, 4, 11, 13, 17, 20, 22): s.B.fill('str', x, 0, x, 10, 3)
    s.B.art(9, 4, ["55", "44"], 'num'); belt(s, 'belt', 11, 'num'); s.B.art(12, 5, ["343", "4.4", "3.3", "4.4", "343", ".3."], 'rope')


@who('rail_lampman', '灯匠', scale=.97)
def _(s):
    flesh(s, 'copper', hair='#b9b0a2', eyes='#4a3a2a'); s.mats_(shirt=('#7a4a44', 'cloth'), apr=('#3f3026', 'leather', 1.1), trou=('#4a4640', 'cloth'), shoe=('#1f1815', 'leather'), glas=('#d2b25c', 'metal'), oil=('#1a1614', 'flat'), rag=('#d8cdb0', 'coarse'), cap=('#2c3f5e', 'cloth', 1.1), brass=('#e2b850', 'metal'))
    face(s, ["33444433", "33444433", "32444423", "2NN33NN2", "3wk33kw3", "23344332", "eeffffee", "defmmfed"]); hair(s, side=5, back=6, burn=8, over=False); s.H.fill('cap', 0, 0, 31, 1); s.Ht.fill('cap'); s.H.fill('cap', 8, 2, 15, 2, 1.6); s.H.dot(11, 1, 'brass', 5); s.H.art(8, 6, ["e______e", "eeffffee"]); s.H.fill('hair', 6, 5, 7, 7); s.H.fill('hair', 16, 5, 17, 7)
    shirt(s, 'shirt', sleeve=6); rolled(s, 'shirt', 5); trousers(s, 'trou', to=9); shoes(s, 'shoe'); apron(s, 'apr', y1=9); s.B.art(9, 11, ["33", "43", "3.", "4."], 'rag'); soot(s, 'oil', ((5, 5), (8, 14), (6, 18)))
    s.a.fill('oil', 4, 10, 7, 11, 2); s.a.fill('oil', 0, 11, 3, 11, 3)


@who('rail_signal', '道口工', scale=.99, hat='rail')
def _(s):
    flesh(s, 'ruddy', hair='#d8d2c4', eyes='#4a5a68'); s.mats_(jer=('#6d7f5c', 'coarse', 1.), collar=('#e4dcc6', 'linen'), trou=NAVY, shoe=('#2a1c14', 'leather', 1.3), patch=('#a8763c', 'coarse'), pipe=('#5a3018', 'leather', 1.3), red=('#a3302c', 'cloth'))
    face(s, ["33444433", "33444433", "34444443", "2NN33NN2", "3wk33kw3", "3q3443q3", "defffffd", "eeffffee"]); hair(s, side=5, back=6, burn=8, over=False); s.H.fill('hair', 6, 5, 7, 7); s.H.fill('hair', 16, 5, 17, 7); s.H.art(8, 6, ["ef____fe", "effeeffe"]); s.H.art(12, 7, ["34"], 'pipe')
    shirt(s, 'collar', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); coat(s, 'jer', open_=False, length=13, buttons='patch'); s.A.art(1, 4, ["343", "333", "343"], 'patch'); s.A.art(12, 4, ["343", "333"], 'patch'); s.B.art(4, 0, ["34....43", ".34..43.", "..3443..", "...3...."], 'red')


# ------------------------------------------------------------------ engine no. 11 and its train
@who('rail_driver', '司机', scale=1.05, hat='cap')
def _(s):
    flesh(s, 'tan', hair='#33271f', eyes='#2c1b10'); s.mats_(den=('#4f6f8e', 'coarse', 1.), shirt=('#b8c4c2', 'linen', .9), brass=('#d9b04c', 'metal'), ker=('#c2433a', 'cloth'), shoe=('#1c1614', 'leather', 1.3), oil=('#1c1a1e', 'flat'), glove=('#8a5a30', 'leather', 1.1))
    face(s, ["cccccccc", "33444433", "34455443", "3NN33NN3", "3wk33kw3", "33344333", "3cdeedc3", "2c3rr3c2"]); hair(s, side=5, back=6, burn=6, over=False)
    shirt(s, 'shirt', sleeve=7, neck='high'); rolled(s, 'shirt', 6); trousers(s, 'den', to=9); shoes(s, 'shoe')
    s.B.fill('den', 5, 4, 10, 11); s.B.add(5, 4, ["++''++", "'....'", ".----.", ".'..'.", "..''..", ",....,", ".,..,.", "'+..+'"]); braces(s, 'den', 4); s.B.dot(5, 4, 'brass', 5); s.B.dot(10, 4, 'brass', 5); s.B.art(6, 6, ["4343"], 'brass'); s.B.fill('den', 0, 10, 23, 11)
    s.B.art(5, 0, ["344443", ".3443.", "..34.."], 'ker'); s.a.fill('glove', 0, 9, 15, 11); s.ab.fill('glove'); s.A.fill('glove', 0, 8, 15, 8, 4); soot(s, 'oil', ((8, 9), (5, 15), (9, 17), (19, 7)))


@who('rail_stoker', '司炉', scale=1.02)
def _(s):
    flesh(s, 'brown', hair='#0f0c0c', eyes='#24150c'); s.mats_(vest=('#8b8478', 'dirty', 1.), trou=('#2f2d33', 'dirty', 1.1), ker=('#d9743a', 'cloth'), shoe=('#17120f', 'leather'), oil=('#17141a', 'flat'), belt=('#4a2f1c', 'leather'), brass=('#a88c48', 'metal'), sweat=('#e8b48c', 'flat'))
    face(s, ["bbbbbbbb", "33444433", "33444433", "3nn33nn3", "3wk33kw3", "33244233", "33wwww33", "223rr322"]); hair(s, side=4, back=5, burn=4, front=["bccbbccb"], over=False); s.H.fill('ker', 0, 0, 31, 1); s.Ht.fill('ker'); s.H.add(0, 0, [".-+." * 8, "+.-." * 8]); s.H.art(27, 2, ["34", "3.", ".3"], 'ker')
    s.h.art(9, 5, ["o....o", "oo..oo"], o=('oil', 4)); s.h.dot(14, 2, 'oil', 4)
    shirt(s, 'vest', sleeve=0, neck='open'); s.b.fill('skin', 4, 0, 11, 0); trousers(s, 'trou', to=8); shoes(s, 'shoe', h=3); belt(s, 'belt', 11, 'brass')
    for x, y in ((0, 2), (5, 4), (9, 3), (13, 5), (3, 6), (10, 7), (6, 8), (14, 9)): s.a.art(x, y, ["o.", "oo"], o=('oil', 4))
    s.a.fill('oil', 0, 10, 15, 11, 4); s.ab.fill('oil'); soot(s, 'oil', ((6, 3), (9, 6), (17, 4), (20, 8), (4, 8)), s.b)


@who('rail_mail', '邮务员', scale=.98, hat='rail')
def _(s):
    flesh(s, 'pale', hair='#3a2c22', eyes='#3a4a5a'); s.mats_(shirt=('#e9e2d0', 'linen', .8), vest=('#6b7550', 'cloth'), trou=('#4c4a3c', 'cloth'), shoe=('#241a16', 'leather'), brass=('#d9b04c', 'metal'), glas=('#2a2320', 'flat'), wax=('#b8323c', 'flat'), bag=('#8a5a30', 'leather', 1.2), env=('#f6f0de', 'flat'))
    face(s, ["cddccddc", "33444433", "34444443", "3nn33nn3", "3wk33kw3", "33344333", "3c3333c3", "223mm322"]); hair(s, side=5, back=6, burn=5, over=False); s.H.art(8, 3, [".33..33.", "3..33..3", ".33..33."], 'glas')
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=False, bottom=11, buttons='brass'); s.A.fill('vest', 0, 5, 15, 9, 2.4); s.b.art(7, 1, ["33", "33"], 'wax')
    for k in range(11): s.B.dot(4 + k * 7 // 10, k, 'bag', 4 if k % 2 else 3)
    s.B.art(12, 10, ["3443", "3333", "2222"], 'bag'); s.B.art(12, 8, ["e.e.", "eeee"], e=('env', 4))


@who('rail_waiter', '侍者', scale=1.01)
def _(s):
    flesh(s, 'cinnamon', hair='#14100f', eyes='#2a1a10'); s.mats_(jac=('#f4f0e4', 'linen', .8), bow=('#1c1a20', 'flat'), brass=('#e2b850', 'metal'), trou=('#26242c', 'cloth', 1.2), shoe=('#141110', 'leather', 1.5), shirt=('#fbf8f0', 'flat'), soup=('#e2a83a', 'flat'), nap=('#fbf8f0', 'linen', .6))
    face(s, ["bccccccb", "34444443", "34455443", "3NN33NN3", "3wk33kw3", "34344343", "3nn33nn3", "233rr332"]); hair(s, side=5, back=6, burn=4, front=["dcb__bcd"], over=True); s.Ht.fill('hair', 3, 0, 3, 7, 1)
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); coat(s, 'jac', open_=False, length=12, buttons='brass'); s.B.art(6, 0, ["4334"], 'bow'); s.Al.fill('nap', 4, 6, 7, 10, 4); s.Al.add(4, 6, ["+-+-"] * 4); s.B.dot(9, 7, 'soup', 4); s.B.dot(9, 8, 'soup', 3)
    for y in (3, 5, 7): s.B.dot(9, y, 'brass', 4)


@who('rail_cook', '厨娘', slim=True, scale=1.03, hat='cook')
def _(s):
    flesh(s, 'dark', hair='#120d0c', eyes='#23140c', lips='#8f3b38', brow=.6); s.mats_(dress=('#5a8fa0', 'cloth'), apr=('#f2ecdc', 'linen', .8), sau=('#c9542c', 'flat'), yel=('#e8c23c', 'flat'), shoe=('#2c1e16', 'leather'), ker=('#d8a23c', 'cloth'))
    face(s, ["bbccccbb", "33444433", "34455443", "3NN33NN3", "3wk33kw3", "3q3443q3", "34rrrr43", "23344332"]); hair(s, side=6, back=7, burn=5, over=False)
    bodice(s, 'dress', sleeve=5, neck='round'); s.A.fill('dress', 0, 3, 15, 5); s.A.add(0, 3, A_SHIRT[:3]); skirt(s, 'dress', 0, 9); shoes(s, 'shoe'); apron(s, 'apr', y1=8); s.B.art(5, 0, ["344443", ".3443."], 'ker')
    for x, y, m in ((6, 5, 'sau'), (9, 7, 'yel'), (5, 14, 'sau'), (10, 13, 'yel'), (8, 16, 'sau')): s.B.dot(x, y, m, 4)


# ------------------------------------------------------------------ night side
@who('rail_walker', '巡道工', scale=1.)
def _(s):
    flesh(s, 'brown', hair='#8a8276', eyes='#2c1c12'); s.mats_(oil=('#4a5a50', 'leather', 1.2), und=('#c9bda0', 'dirty'), trou=('#4c463c', 'dirty'), boot=('#1f1a18', 'leather', 1.4), bra=('#d9b04c', 'metal'), cap=('#39453f', 'cloth', 1.1), rope=('#b8955c', 'coarse'))
    face(s, ["33333333", "33444433", "32444423", "2NN22NN2", "1wk33kw1", "12344321", "d2dccd2d", "cd2mm2dc"]); s.h.add(8, 4, ["-......-"]); hair(s, side=5, back=6, burn=7, over=False); s.H.fill('cap', 0, 0, 31, 2); s.Ht.fill('cap'); s.H.fill('cap', 8, 2, 15, 2, 1.6); s.H.fill('cap', 0, 3, 5, 5); s.H.fill('cap', 18, 3, 31, 6); s.H.add(16, 3, ["..'.,..'.,..'.,."] * 3)
    shirt(s, 'und', neck='open'); trousers(s, 'trou', to=6); boots(s, 'boot', 6); coat(s, 'oil', open_=True, length=18); s.A.fill('oil', 0, 0, 15, 5); s.Bt.fill('oil'); s.B.fill('oil', 4, 0, 11, 1, 4); s.B.fill('rope', 0, 10, 23, 10); s.B.art(6, 11, ["34", "3.", "4."], 'rope'); s.B.dot(9, 3, 'bra', 5); s.B.dot(6, 6, 'bra', 4)


# ------------------------------------------------------------------ passengers, neighbours, those who wait
@who('rail_washer', '洗衣女人', slim=True, scale=1.0)
def _(s):
    flesh(s, 'copper', hair='#3a2c28', eyes='#2a180e', lips='#8f3f34', brow=.6); s.mats_(blouse=('#a8c0c4', 'linen', .9), sk=('#8a4a54', 'cloth'), apr=('#d9d2c0', 'dirty', .8), ker=('#e0a83c', 'cloth'), dot=('#fbf4e0', 'flat'), wet=('#6f8890', 'flat'))
    face(s, ["33444433", "33444433", "34455443", "2NN33NN2", "3wk33kw3", "23344332", "333mm333", "22344322"]); hair(s, side=5, back=6, burn=4, over=False); s.H.fill('ker', 0, 0, 31, 1); s.Ht.fill('ker'); s.H.fill('ker', 24, 2, 31, 5); s.H.fill('ker', 0, 2, 3, 3); s.H.fill('ker', 20, 2, 23, 3); s.H.art(26, 6, ["3443", ".33."], 'ker')
    for x in range(0, 32, 4): s.H.dot(x, x // 4 % 2, 'dot', 4)
    shirt(s, 'blouse', sleeve=5, neck='open'); rolled(s, 'blouse', 4); s.b.fill('sk', 0, 10, 23, 11); skirt(s, 'sk', 0, 9); barefoot(s, 10); apron(s, 'apr', bib=False, y1=7, sash='apr'); s.B.fill('wet', 5, 17, 10, 19, 4); s.B.add(5, 17, ["'.,.'.", ".',.,'", ",.'.,."])


@who('rail_widow', '抱母鸡的老太太', slim=True, scale=.86)
def _(s):
    flesh(s, 'brown', hair='#cfc9be', eyes='#3a2c22', brow=.5); s.mats_(dress=('#2c2830', 'coarse', 1.2), sha=('#1f1c24', 'cloth', 1.4), lace=('#5a5460', 'flat'), hen=('#b8703a', 'coarse', 1.2), comb=('#c2332c', 'flat'), beak=('#e8b83c', 'flat'), shoe=('#17120f', 'leather'))
    face(s, ["33333333", "32333323", "31311313", "2NN22NN2", "1wk22kw1", "12144121", "13133131", "2132231" + "2"]); hair(s, side=6, back=7, burn=5, over=False); s.H.fill('sha', 0, 0, 31, 0); s.Ht.fill('sha'); s.H.fill('sha', 0, 1, 6, 7); s.H.fill('sha', 17, 1, 31, 7); s.H.art(7, 1, ["3........3"] * 7, 'sha'); s.H.fill('lace', 8, 1, 15, 1)
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', tiers=(6,)); s.b.fill('shoe', 4, 23, 11, 23); shawl(s, 'sha', y1=4, arms=5, fringe='lace', knot=False)
    s.B.art(5, 5, ["c.....", "hh...h", "bhhhhh", ".hhhh.", "..hh.."], h=('hen', 4), c='comb', b=('beak', 4)); s.B.dot(6, 6, 'dress', 1)


@who('rail_beggar', '等车的人', scale=.95)
def _(s):
    flesh(s, 'brown', hair='#b8b0a4', eyes='#5a5a5a'); s.mats_(rag=('#8a7a5c', 'dirty', 1.1), pat=('#5f6f7a', 'coarse'), pat2=('#a0563c', 'coarse'), trou=('#6a5c48', 'dirty', 1.1), rope=('#c9a868', 'coarse'))
    face(s, ["33333333", "32333323", "31311313", "2NN22NN2", "1vk22kv1", "12133121", "eeedeeee", "deeffeed"]); hair(s, side=7, back=8, burn=8, front=["efdefdfe", "e______e"], over=True); s.H.art(8, 6, ["e______e", "eeffffee"]); s.B.art(6, 0, ["efef", ".fe."], e=('hair', 4), f=('hair', 5))
    shirt(s, 'rag', sleeve=8, neck='open'); trousers(s, 'trou', to=6); hem_worn(s, 6); barefoot(s, 7); s.b.art(9, 5, ["343", "333", "343"], 'pat'); s.b.art(5, 14, ["343", "333"], 'pat2'); s.b.art(18, 3, ["3333", "3443", "3333"], 'pat2'); s.a.art(4, 4, ["33", "43"], 'pat'); s.B.fill('rope', 0, 11, 23, 11); s.B.art(7, 12, ["3", "4", "3"], 'rope')


@who('rail_beggar_w', '也在等车的人', slim=True, scale=.92)
def _(s):
    flesh(s, 'cinnamon', hair='#8a8078', eyes='#3a2c22', brow=.5); s.mats_(sha=('#7a4a5a', 'dirty', 1.1), dress=('#9a8f78', 'dirty', 1.), pat=('#c2943c', 'coarse'), bead=('#4f9a8c', 'metal'), lace=('#b8ad98', 'flat'))
    face(s, ["33444433", "32333323", "32344323", "2NN33NN2", "2wk33kw2", "12344321", "13233231", "213mm312"]); hair(s, side=6, back=8, burn=8, front=["defddfed", "d______d"], over=True); hang(s, 5, 16, 8)
    bodice(s, 'dress', sleeve=9); skirt(s, 'dress', 0, 9, tiers=(4,)); barefoot(s, 10); shawl(s, 'sha', y1=5, arms=5, fringe='lace'); s.B.art(9, 15, ["343", "333", "343"], 'pat'); s.B.art(17, 17, ["343", "333"], 'pat'); s.b.art(6, 0, ["b..b", ".bb."], b=('bead', 5))


@who('rail_drummer', '带鼓去赴狂欢节的人', scale=1.03, hat='vueltiao')
def _(s):
    flesh(s, 'ebony', hair='#0f0c0c', eyes='#1f120b'); s.mats_(shirt=('#e8dcc0', 'linen', .8), ker=('#c2332c', 'cloth'), trou=('#e4dcc6', 'linen', .8), sand=('#5a3c26', 'leather'), moch=('#e2dcc8', 'flat'), geo=('#c2542c', 'flat'), blk=('#241d1a', 'flat'), blu=('#3f7f96', 'flat'))
    face(s, ["bbbbbbbb", "33444433", "34455443", "3nn33nn3", "3wk33kw3", "34344343", "3rwwwwr3", "2333rr32"]); hair(s, side=4, back=5, burn=4, over=False)
    shirt(s, 'shirt', sleeve=9, neck='open', buttons='blk'); trousers(s, 'trou', to=8); barefoot(s, 9, sandal='sand'); s.B.art(5, 0, ["344443", "..34..", "..3..."], 'ker')
    for k in range(10): s.B.dot(11 - k * 7 // 9, k, 'moch', 4 if k % 2 else 3)
    s.B.art(0, 9, ["mgmg", "gbgb", "mgmg", "bmbm", "mgmg"], m=('moch', 4), g='geo', b='blu')


MINE = [i for i in PEOPLE if i.startswith('rail_')]


def caps():
    """hat_rail: navy cap with a red band and brass wheel · hat_cap: the driver's greasy leather cap with goggles · hat_cook: starched toque."""
    vis = lambda z, r: [rp.box((3.6, 9.4, z - 3.4), (12.4, 9.8, z), '#visor', rot=('x', r, (8, 9.6, z)), uv={'up': [0, 0, 8.8, 3.4], 'down': [0, 0, 8.8, 3.4]})]
    V = P._band(['#1a1718'], [(0, 5), (0, 3), (0, 2), (0, 1)], grain='x')
    A, *_ = P._weave('felt', ('#2c3f5e', 1.1), seed=31, crown=9); B = P._brass(P._band(['#a3302c'], [(0, 4), (0, 2)], grain='x'))
    P._hat('rail', [P._crown(9.3, 11.3, 4.9, side='#band'), P._crown(11.3, 12.6, 5.3)] + P._disc(12.6, 5.6, .9, plan='#plan', edge='#side') + vis(3.3, -22), {'plan': A, 'side': P._band(['#2c3f5e'], [(0, 4), (0, 3), (0, 2)], grain='x'), 'band': B, 'visor': V})
    A, *_ = P._weave('felt', ('#33302f', 1.3), seed=32, crown=9); G = P._art(["bbbbb", "bggGb", "bgGgb", "bGggb", "bbbbb"], {'b': ('#c79a48', 4), 'g': ('#7fb4c2', 3), 'G': ('#7fb4c2', 6)})
    P._hat('cap', [P._crown(9.4, 11.6, 4.9)] + P._disc(11.6, 5.8, 1.2, plan='#plan', edge='#side') + vis(3.4, -20) + [rp.box((x, 9.9, 2.2), (x + 3.4, 12.6, 3.3), {'north': '#glass', 'up': '#side', 'down': '#side', 'west': '#side', 'east': '#side'}, faces='north up down west east', uv={'north': [0, 0, 5, 5]}) for x in (4.2, 8.4)],
           {'plan': A, 'side': P._band(['#33302f'], [(0, 5), (0, 3), (0, 2)], grain='x'), 'visor': V, 'glass': G})
    A, *_ = P._weave('felt', ('#f6f3ea', .6), seed=33, crown=9); S = P._band(['#f6f3ea', '#d9d8d6'], [(0, 5), (0, 4), (1, 4), (0, 4), (0, 3)], grain='x')
    P._hat('cook', [P._crown(9.4, 12.4, 4.8)] + P._disc(12.4, 6, 3, plan='#plan', edge='#side'), {'plan': A, 'side': S})


def build():
    caps()
    for i in MINE:
        rp.texture(f'entity/people/{i}', skin(i))
        if PEOPLE[i]['slim']: rp.texture(f'entity/people/{i}_slim', skin(i, True))
