"""The sentences in the town that are Gabriel García Márquez's own, from Cien años de soledad; everything else is new. Who speaks them in the book speaks them here; what the book itself tells is read by Melquíades, who wrote it all down. Each has a star before it, and a book in the Catalan's shop says where they come from.
To take one out again: delete its line here and build the mod."""
MARK = '* '
LINES = [                                                                      # chapter, voice (crowd.py), his words, what they mean in Chinese and English (our translation)
    (1, 'jose_arcadio_young/village', 'Uno no es de ninguna parte mientras no tenga un muerto bajo la tierra.', '地下没埋着自己的死人，人就不算是哪儿的人。', 'A man is from nowhere as long as he has no dead of his own in the earth.'),
    (1, 'ursula_young/village', 'Si es necesario que yo me muera para que se queden aquí, me muero.', '要是非得我死了你们才肯留下，那我就死。', "If it takes my dying to keep you here, I'll die."),
    (1, 'melquiades/house', 'Muchos años después, frente al pelotón de fusilamiento, el coronel Aureliano Buendía había de recordar aquella tarde remota en que su padre lo llevó a conocer el hielo.', '许多年以后，面对行刑队，奥雷里亚诺·布恩迪亚上校会想起那个遥远的下午，父亲带他去认识了冰。', 'Many years later, facing the firing squad, Colonel Aureliano Buendía would think back to that far-off afternoon when his father took him to see what ice was.'),
    (3, 'visitacion/village', 'Esta es la vaca, hay que ordeñarla todas las mañanas para que produzca leche...', '这是奶牛，每天早上都得挤奶，它才会产奶……', 'This is the cow. She has to be milked every morning so that she gives milk...'),
    (4, 'jose_arcadio_old', 'Mira el cielo, mira las paredes, mira las begonias.', '你看看天，看看墙，看看秋海棠。', 'Look at the sky. Look at the walls. Look at the begonias.'),
    (6, 'melquiades/house', 'El coronel Aureliano Buendía promovió treinta y dos levantamientos armados y los perdió todos.', '奥雷里亚诺·布恩迪亚上校发动过三十二次武装起义，全都输了。', 'Colonel Aureliano Buendía started thirty-two armed uprisings and lost every one.'),
    (7, 'west_gerineldo', 'Por qué ha de ser, compadre: por el gran partido liberal.', '还能为什么，老兄：为了伟大的自由党。', 'What else would it be for, compadre: the great Liberal party.'),
    (7, 'aureliano_colonel', 'Dichoso tú que lo sabes. Yo, por mi parte, apenas ahora me doy cuenta que estoy peleando por orgullo.', '你知道，算你走运。我是到现在才明白，我是为了自尊在打。', "Lucky you, to know that. As for me, I've only now found out that I'm fighting for pride."),
    (7, 'ursula', '¿Qué esperabas? El tiempo pasa.', '你还指望什么？日子在过啊。', 'What did you expect? Time goes by.'),
    (7, 'aureliano_colonel', 'Así es, pero no tanto.', '是在过，可也没那么快。', 'So it does. But not as fast as that.'),
    (7, 'melquiades/house', 'Un hilo de sangre salió por debajo de la puerta, atravesó la sala, salió a la calle...', '一道血从门底下流出来，穿过客厅，上了街……', 'A thread of blood came out from under the door, crossed the living room, went out into the street...'),
    (7, 'ursula/house', '¡Ave María Purísima!', '圣母玛利亚啊！', 'Holy Mary, most pure!'),
    (8, 'melquiades/house', '...de tanto odiar a los militares, de tanto combatirlos, de tanto pensar en ellos, has terminado por ser igual a ellos.', '……你恨军人恨得太久，打他们打得太久，想他们想得太久，到头来变得跟他们一样。', "...you've hated soldiers so long, fought them so long, thought about them so long, that in the end you're just the same."),
    (10, 'aureliano_old', 'Aquí. Esperando que pase mi entierro.', '就这样。等着我自己的送葬队伍过去。', 'Here I am. Waiting for my funeral to go by.'),
    (15, 'jose_arcadio_segundo/railway', 'Debían ser como tres mil.', '怕有三千个。', 'There must have been three thousand or so.'),
    (15, 'rail_washer', 'Aquí no ha habido muertos. Desde los tiempos de tu tío, el coronel, no ha pasado nada en Macondo.', '这儿没死过人。从你叔叔那位上校的年月到现在，马孔多什么事也没出过。', 'There have been no dead here. Since the days of your uncle, the colonel, nothing has happened in Macondo.'),
    (17, 'jose_arcadio_segundo', 'Qué quería, el tiempo pasa.', '您还想怎样，日子在过啊。', 'What did you want. Time goes by.'),
    (17, 'ursula_blind', 'Así es, pero no tanto.', '是在过，可也没那么快。', 'So it does. But not as fast as that.'),
    (17, 'ursula_blind', '...el tiempo no pasaba... sino que daba vueltas en redondo.', '……时间没有往前走……它在原地转圈。', "...time wasn't passing... it was going round and round."),
    (19, 'pilar_old', '...una rueda giratoria que hubiera seguido dando vueltas hasta la eternidad, de no haber sido por el desgaste progresivo e irremediable del eje.', '……一个转着的轮子，要不是车轴一天天磨损、没法补救，它会一直转到永远。', '...a turning wheel that would have gone on until eternity, had the axle not been wearing away, little by little and past mending.'),
    (20, 'west_gabriel', '...que el pasado era mentira, que la memoria no tenía caminos de regreso...', '……过去是假的，记忆里没有回去的路……', '...that the past was a lie, that memory has no roads back...'),
]
END = [                                                                        # while the last page is read, in the wind and after it: everybody reads them in Spanish, as he wrote them (EndScene.java finds them by the Chinese); what they mean stands in the book
    (20, 'Entonces empezó el viento, tibio, incipiente, lleno de voces del pasado, de murmullos de geranios antiguos...', '这时候起风了，温的，才刚刚起，满是从前的说话声，和旧日天竺葵的低语……', 'Then the wind began, warm, only just beginning, full of voices from the past, of the murmuring of long-ago geraniums...'),
    (20, 'Macondo era ya un pavoroso remolino de polvo y escombros centrifugado por la cólera del huracán bíblico...', '马孔多已经是一个吓人的漩涡，灰尘和瓦砾，被《圣经》里那种飓风的怒气甩着转……', 'Macondo was already a fearful whirl of dust and rubble, flung round by the rage of a hurricane out of the Bible...'),
    (20, '...las estirpes condenadas a cien años de soledad no tenían una segunda oportunidad sobre la tierra.', '……注定要孤独一百年的家族，在这世上没有第二次机会。', '...the families condemned to a hundred years of solitude had no second chance on earth.'),
    (1, 'El mundo era tan reciente, que muchas cosas carecían de nombre...', '世界还太新，许多东西都没有名字……', 'The world was so new that many things had no name yet...'),
]

WHERE = ('* 书店里有一本《出处》。', '* There is a book called Sources in the bookshop.', '* En la librería hay un libro que se llama Fuentes.')          # the last thing shown, in the player's language

BOOK = {'title': ('出处', 'Sources', 'Fuentes'), 'author': ('书店老板', 'The Bookseller', 'El librero'), 'pages': [
    ('带 * 的话是他的原话：\n\n加夫列尔·加西亚·马尔克斯\n《百年孤独》\n\n别的话大多是新写的，\n不在书里。\n\n带 * 的中文是我们\n自己翻的。', 'Lines marked * are his own words:\n\nGabriel García Márquez\nCien años de soledad\n\nMost of the others are new and not in the book.\n\nThe English of the marked ones is ours.', 'Las frases con * son suyas:\n\nGabriel García Márquez\nCien años de soledad\n\nCasi todas las demás son nuevas y no están en el libro.'),
    ('第1章\n搬家：没埋过自家人的\n地方。河边的村子。\n行刑队和冰。\n梅尔基亚德斯的房间。\n\n第3章\n奶牛的标签。\n河边的村子。\n\n第4章\n还是星期一。\n栗树下。', 'Chapter 1\nStaying or leaving: the village by the river.\nThe firing squad and the ice: Melquíades\' room.\n\nChapter 3\nThe cow\'s label: the village.\n\nChapter 4\nStill Monday: under the chestnut.', 'Capítulo 1\nIrse o quedarse: la aldea junto al río.\nEl fusilamiento y el hielo: el cuarto de Melquíades.\n\nCapítulo 3\nEl letrero de la vaca: la aldea.\n\nCapítulo 4\nSigue siendo lunes: el castaño.'),
    ('第6章\n三十二次起义。\n梅尔基亚德斯的房间。\n\n第7章\n为什么打仗：两位上校。\n时间：乌尔苏拉和儿子。\n那道血：布恩迪亚家。\n\n第8章\n将军临刑前的话。\n梅尔基亚德斯的房间。', 'Chapter 6\nThirty-two uprisings: Melquíades\' room.\n\nChapter 7\nWhy they fight: the two colonels.\nTime: Úrsula, her son.\nThe blood: the house.\n\nChapter 8\nA general\'s last words: Melquíades\' room.', 'Capítulo 6\n32 levantamientos: el cuarto de Melquíades.\n\nCapítulo 7\nPor qué pelean: los dos coroneles.\nEl tiempo: Úrsula.\nLa sangre: la casa.\n\nCapítulo 8\nUn general antes de morir: Melquíades.'),
    ('第10章\n等自己的送葬队伍。\n作坊里的上校。\n\n第15章\n三千人，和没死过人。\n车站。\n\n第17章\n时间在转圈。\n双胞胎里的一个，\n和看不见了的乌尔苏拉。', 'Chapter 10\nWaiting for his funeral: the old colonel.\n\nChapter 15\nThree thousand, and no dead at all: the station.\n\nChapter 17\nTime goes round: one of the twins, and Úrsula, blind.', 'Capítulo 10\nEsperando su entierro: el coronel viejo.\n\nCapítulo 15\nTres mil, y ningún muerto: la estación.\n\nCapítulo 17\nEl tiempo da vueltas: uno de los gemelos, y Úrsula, ya ciega.'),
    ('第19章\n轮子和车轴。\n一百四十五岁的庇拉尔。\n\n第20章\n书店老板的来信。\n加夫列尔。\n\n第20章\n风，漩涡，\n和全书最后一句。\n羊皮卷的最后一页。', 'Chapter 19\nThe wheel and its axle: Pilar, 145 years old.\n\nChapter 20\nThe bookseller\'s letter: Gabriel.\n\nChapter 20\nThe wind, the whirl, and the last sentence of the book: the last page of the parchments.', 'Capítulo 19\nLa rueda y su eje: Pilar, a los 145 años.\n\nCapítulo 20\nLa carta del librero: Gabriel.\n\nCapítulo 20\nEl viento, el remolino y la última frase del libro: la última página de los pergaminos.'),
    ('第1章\n\n还有一句，在风停了、\n镇子没了以后。\n\n它在他的书里，\n是第一页。', 'Chapter 1\n\nAnd one more, when the wind has stopped and there is no town.\n\nIn his book it is on the first page.', 'Capítulo 1\n\nY una más, cuando el viento ha parado y ya no hay pueblo.\n\nEn su libro está en la primera página.'),
    ('结尾是西班牙语原文，\n意思是：\n\n风起了，温的，才刚\n刚起，满是从前的说\n话声，和旧日天竺葵\n的低语。\n\n马孔多已经是一个吓\n人的漩涡，灰尘和瓦\n砾，被飓风甩着转。', 'The end is in Spanish, as he wrote it. It says:\n\nThe wind began, warm, full of voices from the past and the murmuring of old geraniums.\n\nMacondo was already a fearful whirl of dust and rubble.', 'El final va por este orden:\n\nel viento que empieza,\n\nel remolino,\n\nla última frase del libro\n\ny una de la primera página.'),
    ('注定要孤独一百年的\n家族，在这世上没有\n第二次机会。\n\n世界还太新，许多东\n西都没有名字。\n\n\n剩下的在他的书里。\n这儿放不下。', 'Families condemned to a hundred years of solitude had no second chance on earth.\n\nThe world was so new that many things had no name yet.\n\n\nThe rest is in his book. There is no room for it here.', 'Lo demás está en su libro.\n\nAquí no cabe.')]}


def voices(v):
    """Puts them among what everybody says, behind the first line of his own."""
    for _, key, _, zh, _ in LINES[::-1]: v[key] = v[key][:1] + [MARK + zh] + v[key][1:]
    return v


def words():
    """(English, Spanish) for the dictionaries, from Chinese."""
    en = {MARK + zh: MARK + e for _, _, _, zh, e in LINES} | {MARK + zh: MARK + e for _, _, zh, e in END}; es = {MARK + zh: MARK + s for _, _, s, zh, _ in LINES} | {MARK + zh: MARK + s for _, s, zh, _ in END}
    for a, b, c in (WHERE, BOOK['title'], BOOK['author'], *BOOK['pages']): en[a], es[a] = b, c
    return en, es
