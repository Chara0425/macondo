"""The two covers for Bilibili, drawn with Blender: the plaza stands on the pages of an old book, the title is on the square moon, and he sits before it.

cover.py make <blender.exe> <folder>           writes 封面_16比9.jpg and 封面_4比3.jpg (needs Blender 5.2 and an RTX card; half a minute for the model, some seconds a picture)
cover.py draw <blender.exe> <folder>           the same with what make has put into the work folder (film\cover)
"""
import io, json, math, os, random, re, shutil, subprocess, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import town as tw
from town import Town, bl, models, R, ORG
HOME = tw.SPF.replace('\\', '/') + '/cover'; BOX = (-92, 60, -122, 36, 130, -22)


def export():
    """The quads of BOX of the finished town, blocks, things and people, with one atlas of all textures."""
    x0, y0, z0, x1, y1, z1 = BOX; t = Town(); B = R._B; lo, hi = np.array(BOX[:3]), np.array(BOX[3:])
    pic, key = [], {}                                                            # textures: name -> number
    Z = zipfile.ZipFile(os.path.join(os.path.dirname(tw.SOURCE), '材质包', 'JICKLUS.zip')); names = set(Z.namelist())
    def jick(n, im):
        f = f'assets/minecraft/textures/{n}.png'
        if f not in names: return im
        try: q = np.array(Image.open(io.BytesIO(Z.read(f))).convert('RGBA'))
        except Exception: return im
        if q.shape[0] > q.shape[1]: q = q[:q.shape[1]]
        return q if q.shape[0] * im.shape[1] == q.shape[1] * im.shape[0] else im
    def tex(k, im):
        m = max(im.shape[:2])
        if m > 256: im = np.array(Image.fromarray(im).resize((max(1, im.shape[1] * 256 // m), max(1, im.shape[0] * 256 // m)), Image.BOX))
        if k not in key: key[k] = len(pic); pic.append(im)
        return key[k]
    back = {v: k for k, v in B['tex_ids'].items()} if isinstance(B['tex_ids'], dict) else {}
    def block_tex(i):
        w, h = B['twh'][i]; im = B['tdata'][B['toff'][i]:B['toff'][i] + w * h].reshape(h, w, 4); n = str(back.get(i, '')); n = n.split(':')[-1]; j = jick(n, im); return tex(('b', i), j), w, h
    P, UV, TX, COL, EM, KIND = [], [], [], [], [], []
    a = np.asarray(t.a[y0:y1 + 1, z0 - ORG[2].astype(int):z1 + 1 - int(ORG[2]), x0 - int(ORG[0]):x1 + 1 - int(ORG[0])]).astype(int); pad = np.pad(a, 1); ff = B['fullface']; N6 = models.NORMALS.round().astype(int); opp = [int(np.argmax(N6 @ -N6[d])) for d in range(6)]
    G = t.G; ys, zs, xs = np.nonzero(~bl.IS_AIR[a]); ids = a[ys, zs, xs]; em_, op_ = R._EM, R._OP; rng = np.random.default_rng(5)
    hard = {'grass': (.42, .62, .24), 'leaf': (.30, .52, .16)}
    for sid in np.unique(ids):
        m = ids == sid; pos = np.stack([xs[m] + x0, ys[m] + y0, zs[m] + z0], 1).astype(float); k = B['klass'][sid]; n = bl.STATE_NAME[sid]
        if k in (3, 4) or n in ('barrier', 'light', 'structure_void'):
            if k not in (3, 4): continue
            top = pad[ys[m] + 2, zs[m] + 1, xs[m] + 1] != sid; p = pos[top]                                       # water: its surface only
            q = np.array([(0, .88, 0), (0, .88, 1), (1, .88, 1), (1, .88, 0)]); P.append(p[:, None] + q); c = len(p); UV.append(np.tile([(0, 0), (0, 1), (1, 1), (1, 0)], (c, 1, 1)).astype(float)); TX.append(np.full(c, tex('white', np.full((1, 1, 4), 255, np.uint8)))); COL.append(np.tile((.10, .42, .45) if k == 3 else (1., .35, .05), (c, 1))); EM.append(np.full(c, 0. if k == 3 else 1.)); KIND.append(np.full(c, 2 if k == 3 else 0)); continue
        alt = B['st_alt0'][sid] + (rng.integers(0, max(1, B['st_altn'][sid]), m.sum()) if B['st_altn'][sid] > 1 else np.zeros(m.sum(), int))
        for al in np.unique(alt):
            s = alt == al; p = pos[s]; nb = pad[ys[m][s] + 1, zs[m][s] + 1, xs[m][s] + 1]; q0 = B['astart'][al]; bi = G[((zs[m][s] + z0 - int(ORG[2])) // 4), ((xs[m][s] + x0 - int(ORG[0])) // 4)]
            for qi in range(q0, q0 + B['acount'][al]):
                f = B['qf'][qi].astype(float); T_, tint, cull, shade, em, al_ = B['qi'][qi]; o, u, v, nr, uv0, uu, uv = f[0:3], f[3:6], f[6:9], f[9:12], f[12:14], f[14:16], f[16:18]; keep = np.ones(len(p), bool)
                if 0 <= cull < 6:
                    d = N6[cull]; o2 = pad[ys[m][s] + 1 + d[1], zs[m][s] + 1 + d[2], xs[m][s] + 1 + d[0]]; keep = ~ff[o2, opp[cull]]
                    if n.endswith(('glass', 'leaves')) : keep &= o2 != sid if n.endswith('glass') else True
                c = int(keep.sum())
                if not c: continue
                ti, w, h = block_tex(T_); quad = np.array([o, o + v, o + v + u, o + u]); tc = np.array([uv0, uv0 + uv, uv0 + uv + uu, uv0 + uu]) / (w, h)
                P.append(p[keep][:, None] + quad); UV.append(np.tile(tc, (c, 1, 1))); TX.append(np.full(c, ti)); col = np.ones((c, 3))
                if tint == 1: col = bi[keep][:, :3]
                elif tint == 2: col = bi[keep][:, 3:6]
                elif tint >= 4: v_ = int(tint) - 4; col = np.tile([(v_ >> 16 & 255) / 255, (v_ >> 8 & 255) / 255, (v_ & 255) / 255], (c, 1))
                COL.append(col); EM.append(np.full(c, em_[sid] / 15. if em_[sid] >= 7 else 0.)); KIND.append(np.full(c, 1 if 'glass' in n else 0))
    nq = sum(map(len, P)); print('block quads', nq)
    V = t.V; wh = V[11]; to = V[10]; td = V[9]; tk = {}
    def thing_tex(i):
        if i not in tk: w, h = wh[i]; tk[i] = tex(('t', i), td[to[i]:to[i] + w * h].reshape(h, w, 4)), w, h
        return tk[i]
    c = (t.box[:, :3] + t.box[:, 3:]) / 2 + ORG; inside = np.nonzero(((c >= lo - .5) & (c <= hi + 1.5)).all(1))[0]; cnt = 0; done = set()
    for i in inside:
        name, M, l, who, about = t.inst[i]; Ps, U, Nn, tx, tint, flag, glow = t.models[name]
        if not len(Ps): continue
        sig = (name, tuple(np.round(M.ravel(), 3)))                                                              # shared pieces are listed once for every section
        if sig in done: continue
        done.add(sig); W = Ps @ M[:, :3].T + M[:, 3] + ORG; P.append(W); q = np.empty(len(Ps), int); uvn = np.empty_like(U)
        for k in np.unique(tx): s = tx == k; j, w, h = thing_tex(int(k)); q[s] = j; uvn[s] = U[s] / (w, h)
        TX.append(q); UV.append(uvn); col = np.ones((len(Ps), 3)); s = tint >= 16; v_ = tint[s] - 16; col[s] = np.stack([(v_ >> 16 & 255), (v_ >> 8 & 255), (v_ & 255)], 1) / 255; bi = G[min(max(int(c[i][2] - ORG[2]) // 4, 0), G.shape[0] - 1), min(max(int(c[i][0] - ORG[0]) // 4, 0), G.shape[1] - 1)]; col[tint == 1] = bi[:3]; col[tint == 2] = bi[3:6]; COL.append(col); EM.append(np.maximum(glow, l) / 15. * (np.maximum(glow, l) >= 10)); KIND.append(np.zeros(len(Ps), int)); cnt += len(Ps)
    print('thing and people quads', cnt, 'of', len(done))
    P, UV, TX, COL, EM, KIND = (np.concatenate(q) for q in (P, UV, TX, COL, EM, KIND)); P = P[:, :, :] - 0.
    XN = ['grass_block[snowy=false]', 'oak_planks', 'bricks', 'white_concrete', 'mossy_cobblestone', 'terracotta', 'dirt', 'gold_block', 'stripped_dark_oak_log[axis=y]', 'cherry_leaves[distance=1,persistent=true,waterlogged=false]', 'oak_leaves[distance=1,persistent=true,waterlogged=false]']
    XP, XU, XT, XC, XI = [], [], [], [], []
    for j, nme in enumerate(XN):
        try: sid = bl.S(nme)
        except Exception as e_: print('no', nme, e_); continue
        al = B['st_alt0'][sid]; q0 = B['astart'][al]
        for qi in range(q0, q0 + B['acount'][al]):
            f = B['qf'][qi].astype(float); T_, tint, *_ = B['qi'][qi]; o, u, v, uv0, uu, uv = f[0:3], f[3:6], f[6:9], f[12:14], f[14:16], f[16:18]; ti, w, h = block_tex(T_)
            XP.append(np.array([o, o + v, o + v + u, o + u]) - .5); XU.append(np.array([uv0, uv0 + uv, uv0 + uv + uu, uv0 + uu]) / (w, h)); XT.append(ti); XC.append((.45, .72, .28) if tint in (1, 2) else (1, 1, 1)); XI.append(j)
    XP, XU, XT, XC, XI = map(np.array, (XP, XU, XT, XC, XI))
    # atlas: shelves, every picture with a rim of its own edge
    order = sorted(range(len(pic)), key=lambda i: (-pic[i].shape[0], -pic[i].shape[1])); S = 4096; x = y = sh = 0; place = {}
    for i in order:
        h, w = pic[i].shape[:2]
        if x + w + 2 > S: x = 0; y += sh; sh = 0
        place[i] = (x + 1, y + 1); x += w + 2; sh = max(sh, h + 2)
    H = y + sh; A = np.zeros((H, S, 4), np.uint8)
    for i, (px, py) in place.items(): h, w = pic[i].shape[:2]; A[py - 1:py + h + 1, px - 1:px + w + 1] = np.pad(pic[i], ((1, 1), (1, 1), (0, 0)), 'edge')
    off = np.array([place[i] for i in range(len(pic))], float); sz = np.array([pic[i].shape[1::-1] for i in range(len(pic))], float); e = .02 / sz; uvw = np.clip(UV, 0, 1); uvw = (uvw * sz[TX][:, None] + off[TX][:, None]) / (S, H); uvw[..., 1] = 1 - uvw[..., 1]
    xu = (np.clip(XU, 0, 1) * sz[XT][:, None] + off[XT][:, None]) / (S, H); xu[..., 1] = 1 - xu[..., 1]
    Image.fromarray(A).save(HOME + '/town.png'); np.savez(HOME + '/town.npz', P=P.astype(np.float32), UV=uvw.astype(np.float32), COL=COL.astype(np.float32), EM=EM.astype(np.float32), KIND=KIND.astype(np.int8), XP=XP, XU=xu, XC=XC, XI=XI); print('quads', len(P), 'pictures', len(pic), 'atlas', S, H)


def figure():
    """The maker of the map, sitting, from his skin and cape; height two, feet towards -Y, looking along +Y (Blender's axes)."""
    ME = os.environ['MACONDO_WORK'] + '/film/me/'; T = tw.Pictures(); rot = tw.rot
    def add(name, f): im = np.array(Image.open(f).convert('RGBA')); T.ids[name] = len(T.off); T.off.append(T.n); T.wh.append(im.shape[1::-1]); T.n += im.shape[0] * im.shape[1]; T.data.append(im.reshape(-1, 4)); return im
    skin, cape = add('me', ME + 'skin.png'), add('cape', ME + 'cape.png')
    slim = bool((skin[20:32, 54:56, 3] < 10).all()); w = 3 if slim else 4
    def J(x, y, z, rx=0, ry=0, rz=0): return np.c_[rot('z', rz) @ rot('y', ry) @ rot('x', rx), np.array([x, y, z]) / 16]       # y down, as the game's models have it
    def figure(pose):
        head, body, ra, la, rl, ll, cp = (J(*pose[k]) for k in ('head', 'body', 'ra', 'la', 'rl', 'll', 'cape'))
        B = [(0, 0, 32, 0, -4, -8, -4, 4, 0, 4, .5), (16, 16, 16, 32, -4, 0, -2, 4, 12, 2, .25), (40, 16, 40, 32, 1 - w, -2, -2, 1, 10, 2, .25), (32, 48, 48, 48, -1, -2, -2, w - 1, 10, 2, .25), (0, 16, 0, 32, -2, 0, -2, 2, 12, 2, .25), (16, 48, 0, 48, -2, 0, -2, 2, 12, 2, .25)]
        a = tw._boxes(T, 'me', [r for (u, v, u2, v2, *b, g), m in zip(B, (head, body, ra, la, rl, ll)) for r in ((u, v, *b, 0, m), (u2, v2, *b, g, m))]); A = cp[:, :3] @ rot('y', 180); c = tw._boxes(T, 'cape', [(0, 0, -5, 0, -1, 5, 16, 0, 0, np.c_[A, cp[:, 3] + cp[:, :3] @ np.array([0, 0, .125])])], 64, 32); return a, c
    P_ = {'sit': dict(head=(0, 0, 0, -16, 8, 0), body=(0, 0, 0, 4, 0, 0), ra=(-5, 2, 0, 26, 0, 14), la=(5, 2, 0, 24, 0, -12), rl=(-1.9, 12, .8, -80, 16, 0), ll=(1.9, 12, .8, -74, -14, 0), cape=(0, 0, 0, 16, 0, 0)),
          'stand': dict(head=(0, 0, 0, -20, 10, 0), body=(0, 0, 0, 0, 0, 0), ra=(-5, 2, 0, -128, -18, 0), la=(5, 2, 0, 10, 0, -6), rl=(-1.9, 12, 0, 6, 0, 2), ll=(1.9, 12, 0, -8, 0, -2), cape=(0, 0, 0, 22, 0, 0))}
    out = {}
    for n, pose in P_.items():
        for part, q in zip(('me', 'cape'), figure(pose)):
            P, U = q[0], q[1]; h, wd = (skin if part == 'me' else cape).shape[:2]; X = np.stack([-P[..., 0], P[..., 2] * -1, -P[..., 1]], -1); out[f'{n}_{part}_P'] = X; uv = U / (wd, h); uv[..., 1] = 1 - uv[..., 1]; out[f'{n}_{part}_U'] = uv
    np.savez(HOME + '/me.npz', **out); [shutil.copy(ME + n, HOME) for n in ('skin.png', 'cape.png')]


def pages():
    """The two printed pages and the edge of the book."""
    W, H = 1900, 2600; r = np.random.default_rng(3); SER = r'C:\Windows\Fonts\NotoSerifSC-VF.ttf'
    L_, seen = [], re.findall(r'\w+', open(os.path.join(tw.SOURCE, 'macondo', 'quotes.py'), encoding='utf-8').read().lower()); seen = {tuple(seen[i:i + 4]) for i in range(len(seen) - 3)}
    for t in dict.fromkeys(v.replace('\n', ' ').strip() for v in json.load(open(os.path.join(tw.SOURCE, 'macondo', 'es_words.json'), encoding='utf-8')).values() if isinstance(v, str)):       # the town's own sentences; nothing of the novel
        w = re.findall(r'\w+', t.lower())
        if '*' not in t and 6 <= len(w) <= 40 and t[-1] in '.!?…' and not any(tuple(w[i:i + 4]) in seen for i in range(len(w) - 3)): L_.append(t)
    def paper():
        n = sum(np.asarray(Image.fromarray(r.integers(0, 255, (H // k + 1, W // k + 1), np.uint8)).resize((W, H), Image.BICUBIC), float) * a for k, a in ((400, .5), (90, .3), (12, .12), (2, .08))) / 255; v, u = np.mgrid[0:H, 0:W]; e = np.minimum(np.minimum(u, W - u) / 260, np.minimum(v, H - v) / 260).clip(0, 1); base = np.array([238, 218, 172.]); dark = np.array([176, 132, 74.]); k = (.30 + .45 * (n - .5)) * (1.35 - e) ; k = k.clip(0, 1)[..., None]; return Image.fromarray((base * (1 - k) + dark * k).astype(np.uint8))
    def f(s, w=600): q = ImageFont.truetype(SER, s); q.set_variation_by_axes([w]); return q
    def page(side):
        im = paper(); d = ImageDraw.Draw(im); x0, x1 = (170, W - 260) if side == 'l' else (260, W - 170); y = 190
        q = ImageFont.truetype(r'C:\Windows\Fonts\georgia.ttf', 33); L = list(L_); r.shuffle(L); words = ' '.join(L).split(); it = iter(words * 20)
        while y < H - 230:                                                       # the town's own Spanish words, sentence by sentence
            x = x0 + (70 if r.random() < .13 else 0); end = x1 if r.random() > .12 else x0 + (x1 - x0) * r.uniform(.3, .8); line = []
            while True:
                w = next(it)
                if x + sum(q.getlength(v) for v in line + [w]) + 9 * len(line) > end: break
                line.append(w)
            gap = (end - x - sum(q.getlength(v) for v in line)) / max(1, len(line) - 1) if end == x1 else 10
            for w in line: d.text((x, y), w, (78, 54, 34), q); x += q.getlength(w) + gap
            y += 46
        return im.filter(ImageFilter.GaussianBlur(.7))
    for s in 'lr': page(s).save(HOME + f'/page_{s}.png')
    r = np.random.default_rng(4); t = r.uniform(.80, 1.0, 1024); t[::4] *= .80; Image.fromarray((np.array([232, 208, 156.]) * t[:, None, None] * np.ones((1, 64, 1))).astype(np.uint8)).save(HOME + '/edge.png')


def moon(name, n, size, at, base, ink, cut=110, edge=.10, seed=4):
    """A square moon of n dots a side with the title in it."""
    r = np.random.default_rng(seed); v, u = np.mgrid[0:n, 0:n] / (n - 1) - .5; q = n // 16; b0 = np.array(base, float) * (1 - edge * (np.maximum(abs(u), abs(v)) / .5) ** 4)[..., None]
    for x, y, w, h in ((1, 1, 2, 2), (13, 1, 2, 1), (7, 7, 2, 2), (0, 8, 1, 3), (14, 7, 2, 2), (6, 14, 4, 1), (13, 14, 2, 2), (1, 14, 2, 1), (7, 0, 2, 1)): b0[y * q:(y + h) * q, x * q:(x + w) * q] *= (.90, .87, .80)
    big = np.kron(r.uniform(.975, 1.01, (16, 16)), np.ones((q, q)))[..., None]; a = b0 * big; f = ImageFont.truetype(r'C:\Windows\Fonts\NotoSerifSC-VF.ttf', size * 8); f.set_variation_by_axes([900]); m = Image.new('L', (n * 8, n * 8)); d = ImageDraw.Draw(m)
    for c, x, y in zip('百年孤独', (at[0], at[1]) * 2, (at[2], at[2], at[3], at[3])): b = d.textbbox((0, 0), c, f); d.text((x * 8 - (b[0] + b[2]) / 2, y * 8 - (b[1] + b[3]) / 2), c, 255, f)
    k = np.asarray(m.resize((n, n), Image.BOX)) > cut; a[k] = (np.array(ink, float) * r.uniform(.94, 1.05, (n, n, 1)))[k]; e = k & ~np.roll(k, 1, 0); a[e] *= .72; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(name)


def blocks():
    """Those that are still on their way up."""
    r = random.Random(21)
    cubes = []
    for i in range(70):
        a = r.uniform(-.5, math.pi + .5) if r.random() < .7 else r.uniform(0, 6.283); q = r.uniform(.95, 1.25); x, y = 44 * q * math.cos(a), 38 * q * math.sin(a); h = r.expovariate(1 / 12); f = min(1, h / 14); s = r.choice((1.2, 1.6, 2.2, 2.8, 3.4))
        if not (x < 6 and y > 0 and h > 12) and not (y < -20 and abs(x) < 34): cubes.append([round(v, 2) for v in (x, y, 13 + h, s)] + [r.choice((0, 0, 0, 1, 2, 3, 4, 6, 10))] + [round(r.uniform(-1, 1) * f * 1.2, 2) for _ in range(3)])
    cubes += [[62, -44, 24, 4.6, 0, .5, .3, .6], [-66, -14, 36, 3.6, 0, -.4, .5, .2], [84, -14, 44, 3.4, 2, .8, .2, .5]]
    return cubes


WIDE = dict(town='@/town.npz', origin=[-30, 62, -70], radius=[43, 38], square=3.0, lift=5.4, book=[80, 56, 12], left='@/page_l.png', right='@/page_r.png', glow=9, pane=1.3, sky='#1B3566', sky_power=0.16, exposure=0, wing_glow=0.8, dust=110, flies=[[-82, 0, 60, 11, 35, 28, 40], [-39, -50, 45, 12, -30, 24, 44], [50, 0, 80, 11, 60, 22, 46], [24, 10, 98, 9, 160, 25, 40], [78, 10, 100, 9, 20, 12, 38], [40, -10, 64, 9, -60, 20, 42]], view='Khronos PBR Neutral', look='None', man=dict(pose='sit', at=[-52, -37, 23.4], size=28, yaw=-38), moon=dict(at=[-52, 150, 56], size=88, power=1.3, pic='moon_warm.png', glow=0.46, glow_color='#FF8A28'), halo=dict(at=[-20, 300, 80], size=[330, 280], near='#1E4A74', mid='#0E2A54', far='#050B1C', mid_at=0.45, power=0.8), lights=[{'at': [-30, 130, 84], 'to': [0, -10, 14], 'size': 80, 'power': 15500, 'color': '#FFCB80'}, {'at': [-60, -150, 120], 'to': [0, 0, 24], 'size': 80, 'power': 1350, 'color': '#FFEBD0'}, {'at': [170, -20, 110], 'to': [0, 0, 25], 'size': 70, 'power': 2600, 'color': '#7FA0FF'}, {'kind': 'POINT', 'at': [-8, -30, 30], 'size': 4, 'power': 460, 'color': '#FFAE4C'}, {'kind': 'POINT', 'at': [24, -22, 28], 'size': 4, 'power': 230, 'color': '#FFAE4C'}], camera=dict(at=[-38, -176, 72], to=[-10, -2, 43], lens=37.5), size=[1920, 1080], samples=96)
TALL = {**WIDE, **dict(flies=[[-70, -4, 62, 11, 35, 28, 40], [-35, -50, 44, 12, -30, 24, 44], [34, 0, 82, 11, 60, 22, 46], [8, 10, 88, 9, 160, 25, 40], [38, -12, 60, 10, 20, 12, 38]], man=dict(pose='sit', at=[-45, -41, 23.4], size=27, yaw=-38), moon=dict(at=[-46, 150, 66], size=80, power=1.3, pic='moon_warm.png', glow=0.46, glow_color='#FF8A28'), camera=dict(at=[-38, -176, 72], to=[-14, -2, 44], lens=43), size=[1440, 1080])}


def shine(name, out):
    """A soft glow round what is bright, a little more colour, darker corners."""
    a = Image.open(name).convert('RGB'); w, h = a.size; f = np.asarray(a, np.float32) / 255; k = .5; l = f.max(-1, keepdims=True); b = Image.fromarray((f * np.clip((l - .72) / .28, 0, 1) * 255).astype(np.uint8)); g = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(w * s)), np.float32) / 255 * q for s, q in ((.004, .35), (.014, .40), (.045, .45)))
    f = 1 - (1 - f) * (1 - np.clip(g * k, 0, 1)); m = f.mean(-1, keepdims=True); f = m + (f - m) * 1.10; v, u = np.mgrid[0:h, 0:w]; d = ((u / w - .5) / .62) ** 2 + ((v / h - .48) / .66) ** 2; f *= (1 - .42 * np.clip(d - .35, 0, 1))[..., None]; f = np.clip(f, 0, 1); f = f + .10 * (f - .5) * (1 - np.abs(2 * f - 1)); Image.fromarray((f.clip(0, 1) * 255 + .5).astype(np.uint8)).save(out, quality=95, subsampling=0)


def main():
    what, blender, folder = sys.argv[1:4]; os.makedirs(HOME, exist_ok=True)
    if what == 'make': export(); figure(); pages(); moon(HOME + '/moon_warm.png', 128, 47, (36.5, 91.5, 37, 90), (255, 217, 138), (96, 40, 12))
    for name, plan in (('封面_16比9', WIDE), ('封面_4比3', TALL)):
        plan = json.loads(json.dumps({**plan, 'cubes': blocks(), 'out': '@/' + name + '.png'}).replace('@', HOME)); json.dump(plan, open(HOME + '/plan.json', 'w')); subprocess.run([blender, '-b', '--factory-startup', '-P', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cover_scene.py'), '--', HOME + '/plan.json'], check=True, stdout=subprocess.DEVNULL); shine(HOME + f'/{name}.png', os.path.join(folder, name + '.jpg'))


if __name__ == '__main__': main()
