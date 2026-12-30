"""Twenty people of the west quarter who exist nowhere else: the four friends, the last defender in his dress, tradesmen, singers, a veteran.
Same drawing language as people.py; put them with people.put(w, x, y, z, 'west_alvaro', ...).  build() writes their skins into the pack."""
from . import rp
from .people import A_SHIRT, B_SHIRT, F_SHIRT, L_TROU, PEOPLE, apron, barefoot, belt, bodice, boots, coat, cuffs, face, flesh, hair, hang, hat, hem_worn, rolled, shawl, shirt, shoes, skin, skirt, trousers, waistcoat, who


def braces(s, m, y1=10):
    s.B.fill(m, 5, 0, 5, y1); s.B.fill(m, 10, 0, 10, y1); s.Bt.fill(m, 1, 0, 1, 3); s.Bt.fill(m, 6, 0, 6, 3)
    s.B.art(17, 0, ["3....3", ".3..3.", "..33..", "..33..", ".3..3."] + ["3....3"] * (y1 - 4), m)


def spectacles(s, m='glas'):
    """Two round frames on the hat layer, a bridge between them."""
    s.H.art(8, 3, [".33..33.", "3..33..3", ".33..33."], m)


# ------------------------------------------------------------------ four friends who read for a living
@who('west_alvaro', '阿尔瓦罗', scale=1.03)
def _(s):
    flesh(s, 'wheat', hair='#1d1512', eyes='#3a2414'); s.mats_(shirt=('#c8433a', 'cloth'), leaf=('#f2c14e', 'flat'), palm=('#2f7a6a', 'flat'), trou=('#e4dcc6', 'linen', .9), shoe=('#8a4a2a', 'leather'), belt=('#3a2418', 'leather'), brass=('#d9b04c', 'metal'))
    face(s, ["cccccccc", "33444433", "34455443", "3nn33nn3", "3wk33kw3", "34344343", "33wwww33", "233rr332"]); s.h.art(8, 6, ["33rwwr33"])
    hair(s, side=5, back=6, burn=5, front=["fedefede", "ed_ede_d", "d______c"])
    shirt(s, 'shirt', sleeve=5, neck='open'); rolled(s, 'shirt', 4); trousers(s, 'trou', to=9); shoes(s, 'shoe'); belt(s, 'belt', 11, 'brass')
    for x, y, m in ((5, 2, 'leaf'), (10, 4, 'palm'), (6, 6, 'palm'), (9, 8, 'leaf'), (4, 9, 'leaf'), (18, 2, 'palm'), (21, 4, 'leaf'), (17, 6, 'leaf'), (20, 8, 'palm'), (1, 4, 'leaf'), (13, 6, 'palm'), (2, 8, 'palm'), (14, 2, 'leaf')):
        s.b.art(x, y, [".4", "34"], m)
    for x, y, m in ((2, 1, 'leaf'), (5, 3, 'palm'), (12, 2, 'leaf')): s.a.art(x, y, ["4", "3"], m)


@who('west_german', '赫尔曼', scale=1.)
def _(s):
    flesh(s, 'olive', hair='#2c2019', eyes='#5a4630'); s.mats_(coat=('#6a6f5a', 'coarse', .9), shirt=('#e9e3d2', 'linen', .8), tie=('#7a2c34', 'cloth'), trou=('#4c4a44', 'cloth'), shoe=('#2c201a', 'leather'), glas=('#33291f', 'flat'), paper=('#efe6cc', 'flat'))
    face(s, ["cccddccc", "33444433", "34444443", "3nn33nn3", "3wk33kw3", "33344333", "32333323", "223rr322"]); spectacles(s)
    hair(s, side=5, back=6, burn=5, front=["dddeeddd", "c______c"])
    s.H.art(8, 3, [".33..33.", "3..33..3", ".33..33."], 'glas')
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); s.b.art(7, 1, ["44", "33", "33", "33", "33", "2."], 'tie')
    coat(s, 'coat', length=14); s.B.art(9, 5, ["p.", "pp", "pp"], p=('paper', 4)); s.B.art(4, 12, ["ppp", "ppp"], p=('paper', 3))


@who('west_alfonso', '阿尔丰索', scale=1.02)
def _(s):
    flesh(s, 'tan', hair='#120e0d', eyes='#2a1a10'); s.mats_(coat=('#ddd3bb', 'linen', .9), shirt=('#7fa0b8', 'cloth'), bow=('#2a2530', 'flat'), trou=('#d3c8ae', 'linen', .9), shoe=('#5a3622', 'leather'), ker=('#c2433a', 'flat'), brass=('#c2a04c', 'flat'))
    face(s, ["bbbbbbbb", "33444433", "34444443", "3nn33nn3", "3wk33kw3", "33244233", "3bbbbbb3", "2b3rr3b2"])
    hair(s, side=5, back=6, burn=6, front=["bccdccbb", "c______b"], over=True)
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); coat(s, 'coat', open_=False, length=13, buttons='brass'); s.B.art(6, 0, ["4334"], 'bow'); s.B.art(10, 4, ["44", ".3"], 'ker'); cuffs(s, 'shirt', 9, 1, 4)


@who('west_gabriel', '加夫列尔', scale=.98)
def _(s):
    flesh(s, 'wheat', hair='#17100d', eyes='#2f1c10'); s.mats_(shirt=('#f0ead8', 'linen', .9), line=('#6f97ad', 'flat'), trou=('#5f5a6a', 'cloth'), belt=('#4a2f1c', 'leather'), shoe=('#3a261a', 'leather'), brass=('#c2a04c', 'metal'), ink=('#4a3a8c', 'flat'))
    face(s, ["cdccdccc", "c344443c", "34455443", "nnn33nnn", "3wk33kw3", "34344343", "3bbccbb3", "233rr332"])
    hair(s, side=6, back=7, burn=5, front=["egfegfeg", "fegefdfe", "e_f__e_d"])
    for x in range(0, 32, 2): s.H.tone(1.2 if x % 4 else -1., x, 0, x, 3)                          # curls
    s.Ht.add(0, 0, ["+-+-+-+-", "-+-+-+-+"] * 4, 1.1)
    shirt(s, 'shirt', sleeve=7, neck='open'); rolled(s, 'shirt', 6); trousers(s, 'trou', to=9); shoes(s, 'shoe'); belt(s, 'belt', 11, 'brass')
    for x in range(0, 24, 3): s.b.fill('line', x, 0, x, 10)
    for x in range(1, 16, 3): s.a.fill('line', x, 0, x, 5)
    s.a.art(4, 10, ["....", "i.i."], i=('ink', 3))


# ------------------------------------------------------------------ the garrison of one
@who('west_defender', '兵营最后一人', scale=1.02, hand='rifle')
def _(s):
    flesh(s, 'tan', hair='#241812', eyes='#2c1b10'); s.mats_(dress=('#e08a9c', 'cloth', 1.1), lace=('#f6ece0', 'flat', .9), flo=('#b8364c', 'flat'), sha=('#5a4a7c', 'cloth', 1.1), boot=('#2e2018', 'leather'), belt=('#4a2f1c', 'leather'), brass=('#d2a84a', 'metal'))
    face(s, ["cbccbccb", "33444433", "33444433", "NNN33NNN", "3wk33kw3", "2b2442b2", "bbbccbbb", "bcbmmbcb"]); s.h.art(8, 5, ["b324423b"])
    hair(s, side=5, back=6, burn=8, front=["dcddccdd", "c______c"]); s.H.art(8, 6, ["cb____bc", "bcbccbcb"])
    bodice(s, 'dress', sleeve=9, neck='square'); s.a.fill('lace', 0, 8, 15, 8); skirt(s, 'dress', 0, 9, tiers=(4, 7), flare=1.2, trim=[('lace', 3), ('lace', 9)]); boots(s, 'boot', 2, cuff=False, shine=False)
    for x, y in ((5, 14), (9, 16), (13, 14), (2, 17), (18, 15), (21, 17), (16, 19), (7, 19)): s.B.dot(x, y, 'flo', 4)
    shawl(s, 'sha', y1=3, arms=2, fringe='lace', knot=True)
    for k in range(9): s.B.dot(4 + k * 7 // 8, 3 + k, 'belt', 4 if k % 2 else 2.6); s.B.dot(5 + k * 7 // 8, 3 + k, 'brass' if k % 2 else 'belt', 4)


# ------------------------------------------------------------------ trades
@who('west_tailor', '裁缝', scale=.95)
def _(s):
    flesh(s, 'olive', hair='#8a857c', eyes='#4a3a2a'); s.mats_(shirt=('#ece4d2', 'linen', .8), vest=('#2f3f52', 'velvet', 1.1), tape=('#f0c840', 'flat'), mark=('#5a3a14', 'flat'), trou=('#5a5450', 'cloth'), shoe=('#241a16', 'leather'), glas=('#c2a04c', 'flat'), pin=('#d9dde0', 'metal'), cush=('#b8323c', 'cloth'))
    face(s, ["e334433e", "33444433", "32444423", "2NN33NN2", "3wk33kw3", "23344332", "3deeeed3", "223rr322"]); hair(s, side=5, back=6, burn=5, front=["ef____fe", "e______e"]); s.ht.art(1, 0, ["d....d", ".4444.", "344443", "344443", ".3443."], 'skin'); s.H.art(8, 5, [".33..33."], 'glas')
    shirt(s, 'shirt', sleeve=10, neck='high'); s.A.fill('mark', 0, 4, 15, 4, 2); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=False, bottom=11)
    for x in (5, 10): s.B.fill('tape', x, 0, x, 12 if x == 5 else 9, 4); [s.B.dot(x, y, 'mark', 2) for y in range(1, 9, 2)]
    s.B.fill('tape', 4, 0, 4, 0); s.B.fill('tape', 11, 0, 11, 0); s.B.fill('tape', 17, 0, 22, 0, 4); s.Bt.fill('tape', 1, 0, 1, 3); s.Bt.fill('tape', 6, 0, 6, 3); s.Al.fill('cush', 0, 8, 3, 9); s.Al.art(0, 8, ["5.5."], 'pin'); s.B.art(8, 4, ["5.", ".5"], 'pin')


@who('west_lawyer', '法律代表', scale=1.)
def _(s):
    flesh(s, 'pale', hair='#6b4a2c', eyes='#4a5a60'); s.mats_(coat=('#1f1d24', 'cloth', 1.3), shirt=('#f2ede0', 'linen', .8), bow=('#7a1f2a', 'flat'), trou=('#26242c', 'cloth', 1.2), str=('#4a4754', 'flat'), shoe=('#17120f', 'leather', 1.4), beard=('#a4622c', 'coarse', 1.2), glas=('#d2b25c', 'flat'), paper=('#f0e8d0', 'flat'))
    face(s, ["cccccccc", "33444433", "34455443", "3NN44NN3", "3wi44iw3", "34344343", "33333333", "23333332"]); hair(s, side=4, back=5, burn=4, front=["ddcddcdd"], over=True)
    s.H.art(8, 5, ["4......4", "44344344", "34433443"], 'beard'); s.H.art(6, 4, ["3.", "33", ".3"], 'beard'); s.H.art(16, 4, [".3", "33", "3."], 'beard'); s.B.art(6, 0, ["3443", ".33."], 'beard'); s.H.dot(9, 4, 'glas', 4)       # a beard on two hooks
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); coat(s, 'coat', length=16)
    for x in range(1, 24, 3): s.b.fill('str', x, 13, x, 20)
    s.b.art(6, 0, ["3553"], 'bow'); cuffs(s, 'shirt', 9, 1, 4.4); s.B.art(9, 4, ["44"], 'paper')


@who('west_dentist', '游方牙医', scale=1.)
def _(s):
    flesh(s, 'ruddy', hair='#a8492a', eyes='#4a6a50'); s.mats_(coat=('#eeeae0', 'linen', .8), spot=('#a83a34', 'flat'), shirt=('#8a9aa6', 'cloth'), trou=('#4f4a44', 'cloth'), shoe=('#2a1f1a', 'leather'), mir=('#d9e4e8', 'metal'), lea=('#4a2f1c', 'leather'))
    face(s, ["dddddddd", "33444433", "34455443", "3nn33nn3", "3wk33kw3", "3q3443q3", "dddwwddd", "2d3rr3d2"]); s.h.art(8, 6, ["ddrwwrdd"]); hair(s, side=5, back=6, burn=8, front=["efeefefe", "e______e"]); s.H.art(8, 6, ["e______e", "de____ed"])
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); coat(s, 'coat', open_=False, length=18, buttons='lea'); s.H.fill('lea', 0, 1, 31, 1, 2.4); s.H.art(11, 0, ["45", "54"], 'mir')
    for x, y in ((6, 7), (9, 9), (5, 13), (10, 14)): s.B.dot(x, y, 'spot', 4)
    s.A.fill('coat', 0, 9, 15, 9, 4); s.Ar.dot(5, 9, 'spot', 4)


@who('west_clerk', '金库职员', scale=.96)
def _(s):
    flesh(s, 'sallow', hair='#3a2c22', eyes='#4a3a2a'); s.mats_(shirt=('#e2ddcc', 'linen', .9), vest=('#4a4038', 'cloth'), gar=('#b8323c', 'flat'), vis=('#2f7a4a', 'flat'), trou=('#3c3a40', 'cloth'), shoe=('#241a16', 'leather'), over=('#2a262c', 'cloth'), dust=('#cfc6b0', 'flat'), key=('#d2a84a', 'metal'))
    face(s, ["cccccccc", "33333333", "33444433", "2nn33nn2", "3wk33kw3", "33244233", "32bbbb23", "223mm322"]); hair(s, side=5, back=6, burn=5, front=["cddccddc"]); s.H.fill('vis', 6, 1, 17, 1, 2.4); s.H.fill('vis', 8, 2, 15, 2, 4.4); s.H.fill('vis', 0, 1, 5, 1, 2); s.H.fill('vis', 18, 1, 31, 1, 2)
    shirt(s, 'shirt', neck='high'); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=False, bottom=10); s.A.fill('gar', 0, 2, 15, 2); s.A.fill('over', 0, 6, 15, 9); s.A.add(0, 6, A_SHIRT[5:9]); s.B.art(10, 11, ["3", "4", "3"], 'key')
    for x, y in ((0, 0), (5, 0), (12, 1), (18, 0), (22, 1)): s.H.dot(x, y, 'dust', 4)                # plaster of the front door
    for x, y in ((4, 0), (6, 2), (11, 1), (16, 0), (20, 2), (9, 6)): s.B.dot(x, y, 'dust', 3.4)


@who('west_printer', '印刷工', scale=1.)
def _(s):
    flesh(s, 'copper', hair='#1a1210', eyes='#2a1a10'); s.mats_(shirt=('#5f7f92', 'cloth'), apr=('#d9cfb4', 'coarse', .9), ink=('#1c1a22', 'flat'), cap=('#efe8d4', 'flat', .8), print=('#6a6458', 'flat'), trou=('#4a4038', 'cloth'), shoe=('#2e2018', 'leather'))
    face(s, ["bbbbbbbb", "33444433", "33444433", "3nn33nn3", "3wk33kw3", "33244233", "3bbbbbb3", "223rr322"]); s.h.art(14, 5, ["k", "k"]); hair(s, side=5, back=6, burn=5, over=False)
    s.H.fill('cap', 0, 0, 31, 1); s.Ht.fill('cap'); s.H.art(0, 1, ["3.33.3.3" * 4], 'print'); s.H.art(0, 0, [".3.3..3." * 4], 'print'); s.H.fill('cap', 11, 0, 12, 0, 5)                # hat folded from yesterday's sheet
    shirt(s, 'shirt', sleeve=6, neck='open'); rolled(s, 'shirt', 5); trousers(s, 'trou', to=9); shoes(s, 'shoe'); apron(s, 'apr', y1=8); s.a.fill('ink', 0, 10, 15, 11); s.a.fill('ink', 4, 8, 6, 9); s.ab.fill('ink')
    for x, y, r in ((5, 5, ["33.", "333", ".3."]), (8, 13, [".33", "333"]), (5, 17, ["33", "3."]), (10, 8, ["3"])): s.B.art(x, y, r, 'ink')


@who('west_baker', '面包师', scale=1.04)
def _(s):
    flesh(s, 'pink', hair='#4a342a', eyes='#4a3a2a'); s.mats_(shirt=('#f4efe4', 'linen', .7), apr=('#fbf7ee', 'linen', .7), cap=('#f7f2e8', 'cloth', .7), chk=('#8fa3b0', 'flat'), trou=('#e4ddcc', 'linen', .8), shoe=('#8a6a4a', 'leather'), flour=('#ffffff', 'flat'))
    face(s, ["33444433", "34455443", "34455443", "3nn44nn3", "3wk44kw3", "3q4554q3", "3cc44cc3", "33wrrw33"]); hair(s, side=5, back=6, burn=5, over=False); s.H.fill('cap', 0, 0, 31, 1); s.Ht.fill('cap', l=4); s.H.add(0, 0, ["+'.-+'.-" * 4]); s.H.fill('cap', 0, 2, 31, 2, 2.4)
    shirt(s, 'shirt', sleeve=6, neck='round'); rolled(s, 'shirt', 5); trousers(s, 'trou', to=9); shoes(s, 'shoe'); apron(s, 'apr', y1=8)
    for x in range(0, 24, 2): s.b.dot(x, 13 + (x // 2) % 2, 'chk'); s.b.dot(x, 16 + (x // 2) % 2, 'chk'); s.b.dot(x, 19 + (x // 2) % 2, 'chk')
    for x, y in ((9, 5), (14, 4), (12, 6)): s.h.dot(x, y, 'flour', 4)
    s.a.fill('flour', 0, 10, 15, 11, 3)


@who('west_ironer', '洗衣妇', slim=True, scale=.99)
def _(s):
    flesh(s, 'brown', hair='#1a1210', eyes='#2a1a10', lips='#a84c4a', brow=.55); s.mats_(blouse=('#f2ecdc', 'linen', .8), sk=('#4a7f9c', 'cloth'), apr=('#e9e2d0', 'linen', .8), ker=('#f7f2e6', 'cloth', .8), dot=('#4f86a4', 'flat'), sand=('#4a3020', 'leather'))
    face(s, ["33333333", "34444443", "34455443", "3nn33nn3", "3wk33kw3", "3q3443q3", "333rr333", "23344332"]); hair(s, side=6, back=7, burn=4, over=False)
    s.H.fill('ker', 0, 0, 31, 1); s.H.fill('ker', 16, 2, 31, 5); s.H.fill('ker', 0, 2, 7, 4); s.Ht.fill('ker'); s.H.add(0, 0, ["'.-+'.-." * 4, "-.'+-.'." * 4]); s.H.art(26, 5, ["3443", ".33.", "3..3"], 'ker')
    for x in range(1, 32, 4): s.H.dot(x, x % 3 % 2, 'dot', 3)
    shirt(s, 'blouse', sleeve=5, neck='round'); rolled(s, 'blouse', 4); s.b.fill('sk', 0, 10, 23, 11); skirt(s, 'sk', 0, 9); barefoot(s, 10, sandal='sand'); apron(s, 'apr', y1=8)


@who('west_jacob', '雅各', scale=1.02, hat='fez')
def _(s):
    flesh(s, 'olive', hair='#d9d2c4', eyes='#3a2a18'); s.mats_(fez=('#7a1f2c', 'velvet', 1.1), robe=('#b89a5c', 'cloth', 1.), str=('#6a3f2a', 'flat'), under=('#efe6d0', 'linen', .9), sash=('#3f6a6a', 'cloth'), slip=('#c2862e', 'leather', 1.2), key=('#dcae48', 'metal', 1.2), ring=('#e6bc52', 'metal'))
    face(s, ["33444433", "34455443", "34444443", "2NN33NN2", "3wk33kw3", "33244233", "ddeffedd", "deemmeed"]); hair(s, side=5, back=6, burn=7, over=False); s.H.fill('fez', 0, 0, 31, 2); s.Ht.fill('fez'); s.H.art(8, 5, ["e......e", "ef....fe", "feffffef"]); s.H.fill('hair', 6, 5, 7, 7); s.H.fill('hair', 16, 5, 17, 7); s.B.art(6, 0, ["feef", "efge", ".fe."]); s.H.dot(4, 6, 'ring', 5); s.H.dot(19, 6, 'ring', 5)
    s.b.fill('under', 0, 0, 23, 23); s.bt.fill('under'); skirt(s, 'under', over=False); s.a.fill('robe', 0, 0, 15, 9); s.at.fill('robe'); s.a.add(0, 0, A_SHIRT); s.B.fill('robe', 0, 0, 23, 21); s.Bt.fill('robe'); s.B.fill(None, 7, 0, 8, 21); s.B.fill(None, 6, 0, 9, 1); s.B.add(4, 0, F_SHIRT, .6); s.B.add(16, 0, B_SHIRT, .6); s.B.add(0, 12, L_TROU[:10], .6)
    for x in range(0, 24, 2): x not in (6, 8) and s.B.fill('str', x, 0, x, 21, 3)
    for x in range(0, 16, 2): s.a.fill('str', x, 0, x, 9)
    s.b.fill('slip', 4, 23, 11, 23); s.B.fill('sash', 0, 10, 23, 11); s.B.add(0, 10, ["'.-+" * 6, "-.'." * 6]); s.B.art(10, 11, ["343", "4.4", "343", ".5.", ".4.", ".5."], 'key')


@who('west_cobbler', '鞋匠', scale=.97)
def _(s):
    flesh(s, 'ruddy', hair='#6a5a4c', eyes='#3a2a1c'); s.mats_(shirt=('#8f9a86', 'linen'), apr=('#6b3f22', 'leather', 1.1), trou=('#4a4038', 'cloth'), shoe=('#2a1c14', 'leather', 1.4), sock=('#c94a3a', 'cloth'), nail=('#c8ced6', 'flat'))
    face(s, ["33444433", "34455443", "34444443", "2NN33NN2", "3wk33kw3", "3q3443q3", "dddeeddd", "2dedded2"]); hair(s, side=5, back=6, burn=7, over=False); s.ht.art(1, 0, ["d....d", ".4444.", "344443", "345543", "345543", ".3443."], 'skin'); s.H.art(8, 6, ["d______d", "de____ed"]); s.h.art(11, 7, ["55"], 'nail')
    shirt(s, 'shirt', sleeve=6, neck='open'); rolled(s, 'shirt', 5); trousers(s, 'trou', to=9); shoes(s, 'shoe'); s.b.fill('sock', 0, 21, 5, 21); s.b.fill('skin', 6, 22, 11, 23); apron(s, 'apr', y1=7); s.B.art(9, 14, [".3", "3."], 'nail')


@who('west_gerineldo', '赫里内勒多·马尔克斯上校', scale=1.02, cape='blanket')
def _(s):
    flesh(s, 'wheat', hair='#9a948a', eyes='#4a3a2a'); s.mats_(uni=('#7f7f5c', 'cloth'), red=('#8a2f2c', 'cloth'), brass=('#c4a04c', 'metal'), trou=('#6a6a50', 'cloth'), boot=('#2a201b', 'leather', 1.2), belt=('#4a2f1c', 'leather'), paper=('#efe6cc', 'flat'))
    face(s, ["dddeeddd", "33444433", "34444443", "2NN33NN2", "3wk33kw3", "23344332", "3efeefe3", "2e3rr3e2"]); s.h.add(8, 5, [".-....-."]); hair(s, side=5, back=6, burn=6, front=["deedeedd", "d______d"])
    shirt(s, 'uni', neck='high'); trousers(s, 'trou', to=7); boots(s, 'boot', 5); belt(s, 'belt', 10, 'brass'); s.B.fill('red', 4, 0, 5, 0); s.B.fill('red', 10, 0, 11, 0); s.b.art(9, 3, ["33", "33"], 'paper'); cuffs(s, 'red', 9, 1, 3)
    for y in (2, 4, 6, 8): s.b.dot(7, y, 'brass', 5)


# ------------------------------------------------------------------ singers of the West Indian street
@who('west_singer_m', '唱诗的男人', scale=1.05)
def _(s):
    flesh(s, 'ebony', hair='#0f0c0c', eyes='#1f120b'); s.mats_(shirt=('#f6f2e8', 'linen', .7), vest=('#3a3f5c', 'cloth'), bow=('#c23a3a', 'flat'), trou=('#3c3a44', 'cloth'), shoe=('#1c1614', 'leather', 1.4), btn=('#d2a84a', 'flat'))
    face(s, ["bbbbbbbb", "33444433", "34455443", "3nn33nn3", "3kk33kk3", "34344343", "33rkkr33", "233rr332"]); hair(s, side=4, back=5, burn=4, front=["bcbcbcbc"])
    shirt(s, 'shirt', neck='high'); cuffs(s, 'shirt', 9, 1, 4.6); trousers(s, 'trou', to=9); shoes(s, 'shoe'); waistcoat(s, 'vest', open_=False, bottom=10, buttons='btn'); s.B.art(6, 0, ["4334"], 'bow')


@who('west_singer_w', '唱诗的女人', slim=True, scale=1.02, hat='ribbon_straw')
def _(s):
    flesh(s, 'ebony', hair='#0f0c0c', eyes='#1f120b', lips='#8a3634', brow=.6); s.mats_(dress=('#f4efe6', 'linen', .8), blue=('#5a8fc0', 'cloth', 1.1), shoe=('#efe8da', 'leather'), straw=('#e2cf98', 'straw', .8), gold=('#e2b850', 'metal'))
    face(s, ["33444433", "34455443", "34455443", "3NN33NN3", "3kk33kk3", "34344343", "333kk333", "233rr332"]); hair(s, side=6, back=7, burn=4, front=["cbcbcbcb"], over=True); hat(s, 'straw', 'blue', crown=2)
    bodice(s, 'dress', sleeve=9, neck='high'); skirt(s, 'dress', tiers=(5, 8), trim=[('blue', 9)]); s.b.fill('shoe', 4, 23, 11, 23); s.B.fill('blue', 0, 10, 23, 11); s.B.add(0, 10, ["'.-." * 6, "-.'." * 6]); s.B.art(18, 11, ["3443", ".33.", "3443", "3..3", "3..3", "2..2"], 'blue'); s.b.art(7, 2, ["45", "34"], 'gold')


# ------------------------------------------------------------------ old ones
@who('west_priest', '安东尼奥·伊莎贝尔神甫', scale=.9)
def _(s):
    flesh(s, 'ash', hair='#e4ded2', eyes='#6a6a66'); s.mats_(cass=('#4a443c', 'dirty', 1.1), col=('#e9e2d2', 'flat'), patch=('#6b5a44', 'coarse'), fea=('#c2502c', 'cloth'), cord=('#8a7450', 'coarse'))
    face(s, ["33444433", "32444423", "31311313", "2NN22NN2", "3kk33kk3", "12144121", "13133131", "e12mm21e"]); s.h.add(8, 4, [".-....-.", ",......,"]); hair(s, side=5, back=6, burn=6, over=False); s.ht.art(0, 0, ["dddddddd", "d344443d", "34455443", "34555543", "34555543", "34455443", "d344443d", "dddddddd"]); s.H.fill('hair', 24, 3, 31, 6); s.H.fill('hair', 0, 3, 5, 5); s.H.fill('hair', 18, 3, 23, 5); s.H.add(24, 3, ["'+.'.+'.", ".'.+.'.'", "+.'+.'+."]); s.H.fill(None, 25, 6, 25, 6); s.H.fill(None, 29, 6, 29, 6)
    s.b.fill('cass', 0, 0, 23, 22); s.bt.fill('cass'); s.a.fill('cass', 0, 0, 15, 9); s.at.fill('cass'); s.b.add(4, 0, F_SHIRT); s.b.add(16, 0, B_SHIRT); s.a.add(0, 0, A_SHIRT); skirt(s, 'cass', 0, 10); s.B.fill(None, 0, 22, 23, 23); barefoot(s, 11, sandal=None); s.b.art(7, 0, ["33"], 'col'); s.B.fill('cord', 0, 10, 23, 10); s.B.art(6, 11, ["3", "4", "3", "4"], 'cord'); s.b.art(9, 15, ["333", "323", "333"], 'patch'); s.B.art(5, 6, ["4", "3"], 'fea'); s.B.art(19, 14, ["4", "3"], 'fea')


@who('west_veteran', '等抚恤金的人', scale=.93)
def _(s):
    flesh(s, 'brown', hair='#cfc8ba', eyes='#4a3a2c'); s.mats_(uni=('#8a8468', 'dirty', .9), red=('#8a2f2c', 'cloth'), trou=('#7a7460', 'dirty', .9), patch=('#a08a5c', 'coarse'), brass=('#a88c48', 'metal'), sand=('#4a3020', 'leather'), blk=('#1c1818', 'flat'))
    face(s, ["33444433", "32333323", "31311313", "2NN22NN2", "3wk22kk3", "12144121", "eeeffeee", "1e2mm2e1"]); hair(s, side=5, back=6, burn=6, front=["efeffefe"], over=True); s.H.art(12, 4, ["333", "33."], 'blk'); s.H.fill('blk', 15, 3, 22, 3); s.H.fill('blk', 8, 3, 12, 3)     # one eye given for the liberal cause
    shirt(s, 'uni', neck='high'); trousers(s, 'trou', to=8); hem_worn(s, 8); barefoot(s, 9, sandal='sand'); s.A.fill('red', 0, 3, 15, 4); s.b.art(9, 16, ["333", "343", "333"], 'patch'); s.b.art(5, 5, ["33", "33"], 'patch')
    for y in (2, 4, 6): s.b.dot(7, y, 'brass', 4)
    s.B.art(9, 3, ["4", "3"], 'red'); s.B.dot(9, 5, 'brass', 5)


@who('west_matron', '收钱的老太太', slim=True, scale=1.06)
def _(s):
    flesh(s, 'copper', hair='#5a5450', eyes='#2a1a10', lips='#7a3a34', brow=.6); s.mats_(dress=('#3a2c3c', 'cloth', 1.2), lace=('#c9bfae', 'flat'), sha=('#7a2c34', 'cloth', 1.1), gold=('#e2b850', 'metal', 1.2), purse=('#5a3a20', 'leather'), shoe=('#1f1715', 'leather'))
    face(s, ["33444433", "33444433", "32444423", "2NN33NN2", "2wk33kw2", "24344342", "33233233", "221rr122"]); s.h.add(8, 6, ["-.....,-", "--.,,.--"]); hair(s, side=6, back=7, burn=5, front=["cddeeddc", "c______c"]); s.Ht.art(2, 2, ["effe", "fggf", "fggf", "effe"]); s.H.dot(5, 6, 'gold', 5); s.H.dot(18, 6, 'gold', 5)
    bodice(s, 'dress', sleeve=10); skirt(s, 'dress', tiers=(6,), flare=1.2); s.b.fill('shoe', 4, 23, 11, 23); shawl(s, 'sha', y1=5, arms=5, fringe='lace', knot=False); s.B.art(6, 1, ["5..5", ".55.", ".45."], 'gold'); s.B.art(9, 11, ["333", "343", "333"], 'purse'); s.B.dot(10, 11, 'gold', 5)


MINE = [i for i in PEOPLE if i.startswith('west_')]


def build():
    for i in MINE:
        rp.texture(f'entity/people/{i}', skin(i))
        if PEOPLE[i]['slim']: rp.texture(f'entity/people/{i}_slim', skin(i, True))
