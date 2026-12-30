"""The street opposite the Buendia house on the morning after it rained yellow flowers: x 4..104, z -66..-19, and the east lane x -4..4.

Lots from west to east, fronts on z = -29 looking south, back yards down to the lane at z -66..-64:
  28..36 the magistrate's first office (behind it, on the lane, the hut of the king's mourner)
  37..45 pharmacy | 46..54 the same half of the same front many years later: the carpenter
  55..69 the widow who lets seventeen beds      70..78 blue: the man whose clocks agree
  79..87 the white house: the woman who makes felt flowers      88..95 blue: the telegraph      96..103 the bakery
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from . import arch as A
from . import blocks as bl
from . import connect, es, flora
from . import furn as F
from . import people, rp, street
from . import zone_across_finish as finish
from . import zone_house_kit as K
from . import zone_house_props as H
from . import zone_across_props as Q
from . import props_a as pa
from . import props_b as pb
from .blocks import S

G = 68                                                         # surface block of the lots; one stands on 69
YL = lambda x: 69 if x < 14 else 68                            # surface of street and lane
# the thread of blood: down the lane, left into the main street, stops before the Buendia door
BLOOD = [(0, 70, z) for z in range(-56, -23)] + [(x, YL(x) + 1, -23) for x in range(0, 63)] + [(62, 69, z) for z in range(-22, -18)]

# two blues, both by order of the magistrate; the carpenter's half is the pharmacy's paint after a lifetime
AZUL = A.Scheme(['light_blue_concrete'] * 4, 'plomo', 'quartz', 'pale_oak', 'pale_oak', boards=['light_blue_concrete'], cloth=('white', 'blue'), under='light_blue_wool')
AZUL2 = A.Scheme(['light_blue_wool'] * 4, 'anil_vivo', 'sandstone', 'mangrove', 'mangrove', boards=['light_blue_wool'], base='anil_vivo', cloth=('white', 'light_blue'), under='light_blue_concrete')
VIEJO = A.Scheme(['light_gray_terracotta', 'mushroom_stem', 'white_terracotta', 'stripped_birch_wood'], 'plomo', 'cut_sandstone', 'spruce', 'spruce', core=('mud_bricks', 'bricks'), cloth=('gray', 'brown'), under='white_terracotta')
BLANCO = A.Scheme(['smooth_quartz', 'smooth_quartz', 'smooth_quartz', 'smooth_quartz'], 'quartz', 'quartz', 'pale_oak', 'pale_oak', boards=['pale_oak_planks'], cloth=('white', 'pink'), under='smooth_quartz')
MAGISTRADO = A.Scheme(['white_terracotta', 'mushroom_stem', 'bone_block', 'bone_block'], 'mud', 'sandstone', 'spruce', 'spruce', boards=['birch_planks'])


# ================================================================== own models: fallen flowers, felt flowers, coffin, shield, tape
_made = set()
FELT = ('red', 'yellow', 'light_blue', 'white', 'purple', 'pink', 'orange', 'black')
JARS = (('OPIVM', '鸦片'), ('ALOE', '芦荟'), ('SENNA', '番泻叶'), ('MERC.', '水银'), ('IPEC.', '吐根'), ('ACON.', '乌头'))


def _bloom(seed, cover=1., n=32):
    """Tiny yellow flowers lying close together; cover < 1 leaves see-through gaps."""
    r = np.random.default_rng(seed); im = np.zeros((n, n, 4), np.uint8)
    if cover >= 1: im[...] = (208, 152, 14, 255); im[r.random((n, n)) < .3] = (178, 126, 12, 255)
    tone = ((255, 214, 40), (255, 226, 84), (250, 196, 18), (255, 205, 30), (255, 238, 150), (238, 178, 12))
    for _ in range(int(n * n * (.5 if cover >= 1 else .16 * cover * 2))):
        x, y = r.integers(0, n, 2); c = tone[int(r.integers(len(tone)))]; k = tuple(int(v * .84) for v in c)
        for dx, dy, q in ((0, -1, c), (-1, 0, c), (1, 0, k), (0, 1, k), (0, 0, (206, 138, 10))): im[(y + dy) % n, (x + dx) % n] = (*q, 255)
    if cover >= 1:
        for _ in range(n // 4): x, y = r.integers(0, n, 2); im[y, x] = (104, 128, 40, 255)
    return im


def _pile(name, w, d, cell, height):
    """Heap of flowers as a height field over w x d pixels (centre 8, 8); height(x, z) in pixels, x and z from the centre."""
    els = []
    for i in range(int(-w / 2 // cell), int(w / 2 // cell) + 1):
        for k in range(int(-d / 2 // cell), int(d / 2 // cell) + 1):
            h = round(height((i + .5) * cell, (k + .5) * cell) * 4) / 4
            if h < .12: continue
            x0, z0 = 8 + i * cell, 8 + k * cell; tx = '#a' if h > .9 else '#b'; u, v = x0 % 16, z0 % 16
            uv = {'up': [u, v, u + cell, v + cell], 'north': [u, v, u + cell, min(16, v + h)], 'south': [u, v, u + cell, min(16, v + h)], 'west': [v, u, v + cell, min(16, u + h)], 'east': [v, u, v + cell, min(16, u + h)]}
            els.append(rp.box((x0, 0, z0), (x0 + cell, h, z0 + cell), tx, 'up north south west east' if h > .9 else 'up', uv=uv))
    _write(name, els, {'a': 'macondo:block/across_bloom', 'b': 'macondo:block/across_bloom_thin'})


def _write(name, els, tex):
    rp.model(name, els, tex, {'fixed': {'rotation': [0, 180, 0], 'scale': [1, 1, 1]}, 'ground': {'scale': [.4, .4, .4]}}); _made.add(name)


def models():
    """Writes the zone's own item models into the resource pack."""
    rp.texture('block/across_bloom', _bloom(1)); rp.texture('block/across_bloom_thin', _bloom(2, .62))
    vn = pa.vn
    def drift(seed, dep, top, w):
        return lambda x, z: max(0, top * max(0, 1 - (z + dep / 2) / dep) ** 1.25 * (.55 + .9 * float(vn(x / 5., z / 6., 0, seed))) * min(1, (w / 2 - abs(x)) / 3 + .25))
    _pile('across_drift', 16, 11, 2, drift(3, 11, 7, 17)); _pile('across_drift_low', 16, 8, 2, drift(5, 8, 3.2, 17)); _pile('across_drift_long', 46, 14, 2, drift(8, 14, 9, 47))
    _pile('across_drift_door', 36, 15, 2, drift(13, 15, 21, 37))
    corner = lambda x, z: max(0, 8 - .62 * math.hypot(x + 8, z + 8) + 3 * float(vn(x / 4., z / 4., 0, 21)) - 1.2)
    _pile('across_drift_corner', 16, 16, 2, corner)
    heap = lambda r, t, s: (lambda x, z: max(0, t * (1 - (math.hypot(x, z) / r) ** 1.35) + 3.2 * float(vn(x / 5., z / 5., 0, s)) - 1.4) if math.hypot(x, z) < r else 0)
    _pile('across_heap', 30, 30, 2, heap(15, 11, 31)); _pile('across_heap_big', 46, 40, 2, heap(22, 17, 37))
    flat = lambda r, s: (lambda x, z: .5 if math.hypot(x, z) < r * (.55 + .8 * float(vn(x / 5., z / 5., 0, s))) else 0)
    _pile('across_scatter', 32, 32, 2, flat(15, 41)); _pile('across_scatter_small', 14, 14, 2, flat(7, 43))
    spills(); _big_spills(); models_b(); wardrobe()
    # one felt flower per colour, a string of nine, a basketful
    wool = lambda c: f'minecraft:block/{c}_wool'
    def rose(x, y, z, a, b, k=1., flat_=False):
        q = lambda u0, v0, u1, v1, d0, d1, t, rot=None: rp.box(*(((x + u0 * k, y + v0 * k, z + d0 * k), (x + u1 * k, y + v1 * k, z + d1 * k)) if not flat_ else ((x + u0 * k, y + d0 * k, z + v0 * k), (x + u1 * k, y + d1 * k, z + v1 * k))),
                                                             t, rot=(('y' if flat_ else 'z'), rot, (x, y, z)) if rot else None)
        return [q(-3, -1.2, 3, 1.2, 0, .8, a), q(-1.2, -3, 1.2, 3, .02, .82, a), q(-3, -1.2, 3, 1.2, -.02, .7, a, 45), q(-1.2, -3, 1.2, 3, .01, .72, a, 45), q(-1.7, -1.7, 1.7, 1.7, .8, 1.5, a, 22.5), q(-.9, -.9, .9, .9, 1.4, 2.1, b)]
    for c in FELT:
        core = {'yellow': 'orange', 'white': 'yellow', 'black': 'gray'}.get(c, 'yellow'); _write(f'across_felt_{c}', rose(8, 8, 8, '#a', '#b'), {'a': wool(c), 'b': wool(core)})
    for n, cols in (('a', ('red', 'yellow', 'white', 'purple', 'orange')), ('b', ('pink', 'light_blue', 'white', 'yellow', 'red')), ('black', ('black', 'gray', 'black', 'black', 'purple'))):
        els = []; m = 9
        for i in range(m):
            t = (i + .5) / m; x = -15 + 46 * t; y = 14 - 4 * 6 * t * (1 - t); els += [e for j, e in enumerate(rose(x, y, 8, f'#{i % 5}', '#k', .8 + .2 * (i % 2))) if j != 3]
            x1 = min(31.9, x + 46 / m); t1 = (i + 1.5) / m; y1 = 14 - 24 * t1 * (1 - t1); els.append(rp.box((x, (y + y1) / 2 - .12, 7.7), (x1, (y + y1) / 2 + .12, 8), '#s', rot=('z', max(-45, min(45, math.degrees(math.atan2(y1 - y, x1 - x)))), ((x + x1) / 2, (y + y1) / 2, 7.8))))
        _write(f'across_garland_{n}', els, {**{str(i): wool(c) for i, c in enumerate(cols)}, 'k': wool('yellow'), 's': wool('white')})
    r = np.random.default_rng(5); els = [rp.box((1, 0, 1), (15, 1, 15), '#w')]
    for a, b in (((1, 1, 1), (15, 7, 2)), ((1, 1, 14), (15, 7, 15)), ((1, 1, 2), (2, 7, 14)), ((14, 1, 2), (15, 7, 14))): els.append(rp.box(a, b, '#w'))
    for i in range(4):
        for k in range(4): els += rose(3.6 + i * 3 + r.uniform(-.5, .5), 5.6 + r.uniform(0, 1.6), 3.6 + k * 3 + r.uniform(-.5, .5), f'#{(i * 3 + k * 2 + i * k) % 7}', '#1', .72, True)
    _write('across_felt_basket', els, {'w': 'minecraft:block/bamboo_mosaic', **{str(i): wool(c) for i, c in enumerate(FELT[:7])}})
    # the founder's coffin, a man's length and a half, with the flowers that fell on it while it was carried
    els = []
    for i, (z0, z1, hw) in enumerate(((-15, -8, 5.2), (-8, 2, 7.4), (2, 14, 6.6), (14, 24, 5.6), (24, 31, 4.6))):
        els += [rp.box((8 - hw, 1, z0), (8 + hw, 9, z1), '#w'), rp.box((8 - hw - .8, 9, z0 - (i == 0) * .8), (8 + hw + .8, 10.4, z1 + (i == 4) * .8), '#d'), rp.box((8 - hw + 1.4, 10.4, z0), (8 + hw - 1.4, 11.2, z1), '#d')]
        for s in (-1, 1): els.append(rp.box((8 + s * (hw + .05) - .5, 5, (z0 + z1) / 2 - 1.8), (8 + s * (hw + .05) + .5, 6.2, (z0 + z1) / 2 + 1.8), '#i'))
        for q in range(3):
            x, z = r.uniform(3, 11), r.uniform(max(-14, z0), min(29, z1 - 2)); els.append(rp.box((x, 11.2, z), (x + 2.6, 11.7, z + 2.6), '#f', 'up north south west east', uv={'up': [q * 3, i * 3, q * 3 + 2.6, i * 3 + 2.6]}))
    els += [rp.box((7.2, 11.2, -9), (8.8, 11.9, 12), '#g'), rp.box((3.8, 11.21, -3.4), (12.2, 11.92, -1.8), '#g')]
    _write('across_coffin', els, {'w': 'minecraft:block/dark_oak_planks', 'd': 'minecraft:block/stripped_dark_oak_log', 'i': 'minecraft:block/iron_block', 'g': 'minecraft:block/gold_block', 'f': 'macondo:block/across_bloom'})
    # the republic's shield: condor, tricolour, two cornucopias, all of it from memory
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sh = [(10, 14), (54, 14), (54, 36), (50, 46), (42, 54), (32, 60), (22, 54), (14, 46), (10, 36)]
    d.polygon(sh, fill=(232, 224, 200)); d.rectangle((13, 17, 51, 28), fill=(40, 74, 150)); d.rectangle((13, 29, 51, 39), fill=(236, 232, 218)); d.polygon([(13, 40), (51, 40), (48, 46), (41, 52), (32, 57), (23, 52), (16, 46)], fill=(66, 132, 170))
    d.line(sh + [sh[0]], fill=(196, 150, 40), width=2); d.polygon([(22, 20), (29, 24), (24, 27)], fill=(226, 180, 50)); d.polygon([(42, 20), (35, 24), (40, 27)], fill=(226, 180, 50)); d.ellipse((29, 19, 35, 26), fill=(200, 50, 50))
    d.polygon([(28, 38), (30, 31), (34, 31), (36, 38)], fill=(190, 40, 40)); d.line((32, 38, 32, 30), fill=(90, 60, 30)); d.polygon([(18, 48), (46, 48), (42, 51), (22, 51)], fill=(110, 80, 40)); d.line((26, 47, 26, 41), fill=(240, 240, 235), width=3); d.line((36, 47, 36, 42), fill=(240, 240, 235), width=3)
    d.polygon([(32, 4), (12, 8), (22, 13), (42, 13), (52, 8)], fill=(40, 34, 30)); d.ellipse((29, 2, 35, 8), fill=(230, 225, 215)); d.rectangle((14, 58, 50, 62), fill=(226, 186, 60)); d.line((16, 60, 48, 60), fill=(120, 80, 20))
    rp.texture('block/across_shield', im)
    _write('across_shield', [rp.box((-1, -1, 7), (17, 17, 8), '#w'), rp.box((0, 0, 8), (16, 16, 8.3), '#s', 'south', uv={'south': [0, 0, 16, 16]}), *(rp.box(a, b, '#g') for a, b in (((-1, 16, 7.8), (17, 17, 9)), ((-1, -1, 7.8), (17, 0, 9)), ((-1, 0, 7.8), (0, 16, 9)), ((16, 0, 7.8), (17, 16, 9))))],
           {'w': 'minecraft:block/white_terracotta', 's': 'macondo:block/across_shield', 'g': 'minecraft:block/stripped_dark_oak_log'})
    # telegraph tape in loops, and the short last bit still in the machine
    im = np.full((32, 32, 4), 255, np.uint8); im[..., :3] = (238, 230, 206); q = np.random.default_rng(9)
    for row in range(1, 32, 4):
        x = 0
        while x < 31: n = int(q.choice([1, 1, 3])); im[row:row + 2, x:min(32, x + n), :3] = (52, 60, 96); x += n + int(q.choice([1, 1, 2, 4]))
    rp.texture('block/across_tape', im); els = []
    for i in range(34):
        a, rad = i * 1.13, 2 + 5.5 * ((i * 7 % 17) / 17); x, z = 8 + rad * math.cos(a), 8 + rad * math.sin(a) * .8; y = .1 + (i * 5 % 9) / 9 * 3.2 * (1 - rad / 9); l = 2.4 + i % 3
        els.append(rp.box((x - l, y, z - .5), (x + l, y + .12, z + .5), '#t', rot=(('y', [-45, -22.5, 0, 22.5, 45][i % 5], (x, y, z)) if i % 3 else ('z', [22.5, -22.5, 45][i % 3], (x, y, z))), uv={'up': [0, (i % 8) * 2, 2 * l, (i % 8) * 2 + 2], 'down': [0, 0, 2 * l, 2]}))
    _write('across_tape', els, {'t': 'macondo:block/across_tape'})
    # porcelain jars with their Latin
    for n, (word, zh) in enumerate(JARS):
        im = Image.new('RGBA', (64, 64), (244, 243, 238, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 63, 5), fill=(52, 96, 170)); d.rectangle((0, 58, 63, 63), fill=(52, 96, 170)); d.rectangle((2, 16, 61, 47), fill=(250, 240, 206), outline=(190, 140, 40), width=2)
        im = np.array(im); pb.latin(im, None, 38, word, '28243c', 'BOD_B.TTF', 18); rp.texture(f'block/across_jar{n}', im); es.picture(f'across_jar{n}', zh)
        _write(f'across_jar{n}', [rp.box((3, 0, 3), (13, 1, 13), '#b'), rp.box((2, 1, 2), (14, 13, 14), '#j', uv={f: [0, 0, 16, 16] for f in ('north', 'south', 'west', 'east')} | {'up': [6, 2, 10, 3], 'down': [6, 2, 10, 3]}), rp.box((3, 13, 3), (13, 14, 13), '#w'), rp.box((4.5, 14, 4.5), (11.5, 15, 11.5), '#w'), rp.box((2.6, 15, 2.6), (13.4, 16.4, 13.4), '#b'), rp.box((6.6, 16.4, 6.6), (9.4, 18.6, 9.4), '#g')],
               {'j': f'macondo:block/across_jar{n}', 'w': 'minecraft:block/quartz_block_bottom', 'b': 'minecraft:block/blue_concrete', 'g': 'minecraft:block/gold_block'})
    # a rake with wooden teeth
    _write('across_rake', [rp.box((7.4, 2, 7.4), (8.6, 30, 8.6), '#w'), rp.box((1, 1.4, 7), (15, 2.8, 8.6), '#w'), *(rp.box((1.4 + i * 1.8, -1.2, 7.2), (2.2 + i * 1.8, 1.4, 8), '#w') for i in range(8))], {'w': 'minecraft:block/stripped_oak_log'})
    # iron key on a ring with a wooden tag
    _write('across_key', [rp.box((6, 9, 7.6), (10, 10, 8.4), '#i'), rp.box((6, 12, 7.6), (10, 13, 8.4), '#i'), rp.box((6, 10, 7.6), (7, 12, 8.4), '#i'), rp.box((9, 10, 7.6), (10, 12, 8.4), '#i'), rp.box((7.5, 2, 7.6), (8.5, 9, 8.4), '#i'), rp.box((8.5, 2, 7.6), (10.4, 3, 8.4), '#i'), rp.box((8.5, 4, 7.6), (10, 5, 8.4), '#i'), rp.box((10.4, 6, 7.5), (14.4, 9, 8.1), '#w')],
           {'i': 'minecraft:block/iron_block', 'w': 'minecraft:block/oak_planks'})


def put(c, x, y, z, name, yaw=0, scale=1., pitch=0, vr=.9):
    """One of the models above, its pixel height 0 on height y."""
    lit = name.startswith(('across_drift', 'across_heap', 'across_scatter')) and vr >= .9
    c.prop(x, y + .5 * scale if not pitch else y, z, name, scale, yaw, pitch, extra=(LIT if lit else '{view_range:%.2ff}') % vr)


# ================================================================== walls, rooms, doors
def box_of(w, x0, z0, x1, z1, fl, top):
    """Foundation up to the floor block fl, air above."""
    w.fill(x0, G, z0, x1, fl, z1, 'cobblestone'); w.clear(x0, fl + 1, z0, x1, top, z1)


def _band(w, cells, y, ramp):
    ramp = [ramp] if isinstance(ramp, str) else ramp
    for x, z in cells:
        t = A.noise(np.array([x * 1.]), np.array([y * 1.]), np.array([z * 1.]), 2.6, 77)[0] if len(ramp) > 1 else 0
        w.set(x, y, z, ramp[min(len(ramp) - 1, int(np.clip((t - .25) * 2, 0, .999) * len(ramp)))])


def ring(x0, z0, x1, z1, skip=''):
    out = []
    for x in range(x0 - 1, x1 + 2): out += [(x, z) for z, s in ((z0 - 1, 'n'), (z1 + 1, 's')) if s not in skip]
    for z in range(z0, z1 + 1): out += [(x, z) for x, s in ((x0 - 1, 'w'), (x1 + 1, 'e')) if s not in skip]
    return out


ROOMS, BEAMS = [], []                                           # free boxes of all rooms (no leaf may grow into them), axis and wood of their beams


def room(w, x0, z0, x1, z1, fl, h, pal, floor='ladrillo', beam='spruce', board='spruce', axis='z', every=3, skip='', flat=False, first=1, border='polished_blackstone'):
    """An empty painted room over the free cells: pal = (dado, wall, frieze), each a block or a list of near shades.  Floor block fl, h clear.
    Ceiling: beams with half-sunk boards between them; flat: boards of a floor above, the beams hang below them."""
    ROOMS.append((x0, fl + 1, z0, x1, fl + h, z1)); BEAMS.append((axis, beam)); w.clear(x0, fl + 1, z0, x1, fl + h, z1); r = ring(x0, z0, x1, z1, skip)
    for y in range(fl + 1, fl + h + 1): _band(w, r, y, pal[0] if y == fl + 1 else pal[2] if y == fl + h else pal[1])
    _band(w, r, fl + h + 1, pal[2])
    if floor in ('star', 'blue', 'sun', 'check', 'brick', 'diamond'): F.tiles(w, x0, z0, x1, z1, fl, floor, border)
    elif floor: A.floor(w, x0, z0, x1, z1, fl, floor)
    c = fl + h + 1; n = x1 - x0 + 1 if axis == 'z' else z1 - z0 + 1
    if flat:
        w.fill(x0, c, z0, x1, c, z1, f'{board}_planks')
        for i in range(first, n, every): beam_at(w, x0, z0, x1, z1, c - 1, axis, i, beam)
    else:
        w.fill(x0, c, z0, x1, c, z1, S(f'{board}_slab', type='top'))
        for i in range(first, n, every): beam_at(w, x0, z0, x1, z1, c, axis, i, beam)


def beam_at(w, x0, z0, x1, z1, y, axis, i, beam):
    s = S(f'stripped_{beam}_log', axis=axis)
    if axis == 'z': w.fill(x0 + i, y, z0, x0 + i, y, z1, s)
    else: w.fill(x0, y, z0 + i, x1, y, z0 + i, s)


def hang_fix(w, x0, z0, x1, z1, top, beam='spruce', axis='z'):
    """Wherever something hangs from the ceiling (top = highest air row) the board above becomes a beam."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            n = w.name(x, top, z)
            if ('chain' in n or n.endswith('lantern')) and w.name(x, top + 1, z).endswith('_slab'):
                if axis == 'z': w.fill(x, top + 1, z0, x, top + 1, z1, S(f'stripped_{beam}_log', axis='z'))
                else: w.fill(x0, top + 1, z, x1, top + 1, z, S(f'stripped_{beam}_log', axis='x'))


def idoor(w, x, z, fl, wood='spruce', along='x', open=False, hinge='left', deep=(), top=True):
    """Inner door in a wall that runs along x (or z), lattice over it.  deep: further wall cells to open 3 high behind it."""
    w.door(x, fl + 1, z, 'north' if along == 'x' else 'west', wood, hinge, open)
    w.set(x, fl + 3, z, S(A.lattice(wood), facing='south' if along == 'x' else 'east', half='bottom', open=True) if top else 'air')
    for a, b in deep: w.clear(a, fl + 1, b, a, fl + 3, b)


def front_door(w, x, fl, sch, n=2, h=3, z=-29, top='arch', hood='slab', open=False, wood=None, lining=1, **k):
    f = A.face(w, x, fl + 1, z, 's'); A.door(f, n, h, sch, top, hood, fl > G, open, wood, **k)
    w.clear(x, fl + 1, z - lining, x + n - 1, fl + h, z - 1)


def reja(w, x, fl, sch, n=2, h=3, z=-29, kind='wood', up=0, lining=1, base='block', **k):
    """Street window; the lining behind it is opened too, so that it becomes a niche with a seat."""
    A.window_reja(A.face(w, x, fl + 1 + up, z, 's'), n, h, sch, kind, base=base, **k); w.clear(x, fl + 1 + up, z - lining, x + n - 1, fl + h + up, z - 1)


def back_window(w, x, fl, sch, z, n=1, h=2, lining=1, flowers=None, open=True):
    A.window_shutters(A.face(w, x + n - 1, fl + 2, z, 'n'), n, h, sch, open, flowers=flowers); w.clear(x, fl + 2, z + 1, x + n - 1, fl + 1 + h, z + lining)


def back_door(w, x, fl, sch, z, wood='spruce', lining=1, open=False, step=None):
    """Door in a back wall (looking north), one wide."""
    f = A.face(w, x, fl + 1, z, 'n'); A.door(f, 1, 3, sch, 'flat', None, (fl > G) if step is None else step, open, wood, frame=False); w.clear(x, fl + 1, z + 1, x, fl + 3, z + lining)


def soil(w, x, z, y=None):
    y = w.ground(x, z) if y is None else y; w.set(x, y, z, ('coarse_dirt', 'rooted_dirt', 'coarse_dirt', 'dirt')[int(w.rng.integers(4))]); return y


def fall(w, x, z, y=None, n=4):
    """Wildflowers lying on one ground cell (y = its block), the earth under them made fit to hold them."""
    y = w.ground(x, z) if y is None else y
    if not w.is_air(x, y + 1, z) and w.name(x, y + 1, z) not in A._WEEDS: return
    if w.name(x, y, z) not in connect._soil: soil(w, x, z, y)
    w.set(x, y + 1, z, S('wildflowers', facing=('north', 'south', 'east', 'west')[int(w.rng.integers(4))], flower_amount=max(1, min(4, int(n)))))


# ================================================================== the street, the lane, the alley
def road(w):
    street.main_street(w, 4, 104, gaps=(62, 14, 20, 38, 86, 91), trees=False)
    w.replace(4, 68, -28, 104, 69, -19, 'grass_block', {'coarse_dirt': 3, 'packed_mud': 3, 'rooted_dirt': 2})
    for x, y, z in BLOOD: w.get(x, y - 1, z) and w.name(x, y - 1, z) == 'dirt_path' and w.set(x, y - 1, z, 'packed_mud')


def lane(w):
    """East lane between plaza and Moscote's garden: cobbles, a gutter each side, raised pavements."""
    A.road(w, [(0, -66), (0, -28)], 5, 'adoquin')
    for z in range(-66, -27):
        for x in (-4, -3, 3, 4):
            r = w.rng.random(); w.set(x, 69, z, 'bricks' if abs(x) == 3 and r < .75 else 'polished_granite' if r < .8 else 'terracotta' if r < .9 else 'mud_bricks'); w.clear(x, 70, z, x, 73, z)
        w.set(0, 69, z, 'polished_andesite' if z % 5 else 'andesite')
    for z in (-61, -47, -34): A.lamp(w.frame(4, 69, z, 1), 'farol', 4)
    for z in (-54, -40): A.lamp(w.frame(-4, 69, z, 3), 'farol', 4)


def lane_life(w):
    r = w.rng
    for z in range(-66, -27):
        for x in (-4, -3, -2, 2, 3, 4):
            if w.is_air(x, 70, z) and r.random() < (.34 if abs(x) == 2 else .16): w.set(x, 70, z, S('leaf_litter', segment_amount=int(r.integers(1, 5)), facing=('north', 'south', 'east', 'west')[int(r.integers(4))]))
    for k, (x, z, t, yaw, sc) in enumerate(((-2.6, -63, 'b', 90, 1.), (2.7, -59.6, 'b', 88, 1.), (-2.7, -55.4, 'b', 92, 1.), (2.6, -51.8, 'b', 90, 1.), (-2.6, -47.6, 'b', 90, 1.), (2.7, -43.6, 'b', 87, 1.), (-2.7, -39.4, 'b', 93, 1.), (2.6, -35.6, 'b', 90, 1.), (-2.6, -31.4, 'a', 20, 1.), (2.7, -30, 'a', 70, 1.))): spill(w, x, 70.02 + .012 * (k % 4), z, t, yaw, sc)
    for x, z, a in ((-3, -58, 3), (3, -44, 1), (-3, -36, 3)): A.bench(w.frame(x, 69, z, a), 3, 'hierro')
    for x, z, p in ((4, -56, 'azalea_bush'), (4, -50, 'fern'), (-4, -44, 'flowering_azalea_bush'), (4, -38, 'azalea_bush'), (-4, -31, 'fern')): w.set(x, 70, z, 'mud_brick_wall'); w.pot(x, 71, z, p)
    # she was sweeping the lane when the thread came down the middle of it
    folk(w, 1.75, 70, -44.3, 'townswoman_b', 'teal', 118, hat=False, hand=False); Q.put(w, 1.25, 70, -44.75, 'palm_broom', 60, .95, 'floor', 14, '{view_range:1.f}'); Q.put(w, 2.7, 70, -43.2, 'pail', 20, .8, extra='{view_range:1.f}')
    w.animal(-1.7, 70, -49.6, 'chicken', 280, '{variant:"minecraft:warm",EggLayTime:999999}'); people.put(w, -2.5, 70, -40.2, 'child_girl', 300, hand=False)
    put(w, 3.4, 70, -47.2, 'across_heap', 20, .8); put(w, -3.3, 70, -52.4, 'across_heap', 70, .7); rake(w, 4.2, 70, -46.2, 80, 0)


def build(w):
    w.tag = 'across'; ROOMS.clear(); BEAMS.clear()
    w.set_biome(4, -66, 103, -18, 'macondo:yellow_flowers'); w.set_biome(-4, -66, 3, -28, 'macondo:yellow_flowers')
    if 'across_heap' not in _made: models()
    w.level(26, -66, 104, -28, G, 'packed_mud', 'dirt', 40, 1)
    road(w); lane(w)
    magistrate(w); pharmacy(w); carpenter(w); shop_front(w); widow(w); clocks(w); felt(w); telegraph(w); bakery(w); lots(w); back_lane(w); yards(w); wings(w); hut(w); yard_things(w); passages(w)
    blues(w); almonds(w); petals(w); drifts(w); on_roofs(w); widow_patio(w)
    for f in (rooms_magistrate, rooms_pharmacy, rooms_carpenter, rooms_widow, rooms_clocks, rooms_felt, rooms_telegraph, rooms_bakery, rooms_hut, extras):
        with K.melted(w, 'ax_' + f.__name__, 4.2, .7): f(w)                # chairs, tables, papers: many small parts become few models
    for (a, _, b, c, top, d), (axis, beam) in zip(ROOMS, BEAMS): hang_fix(w, a, b, c, d, top, beam, axis)
    finish.paint(w)
    lamps(w); life(w); lane_life(w); sounds(w); blanket(w)


# ================================================================== 28..36 the magistrate's first office
def magistrate(w):
    x0, x1, fl, h = 28, 36, 68, 3; box_of(w, x0, -43, x1, -29, fl, 84)
    A.wall(w, x0, -29, x1, -29, 69, 4, 'cal', MAGISTRADO, .55, 's'); A.wall(w, x0, -43, x1, -43, 69, 4, 'adobe', 'cal_tierra', .5, 'n')
    pal = ('stripped_spruce_wood', 'mushroom_stem', 'spruce_planks')
    room(w, 29, -36, 35, -31, fl, h, pal, 'ladrillo', every=2); room(w, 29, -41, 35, -38, fl, h, ('packed_mud', ['mud_bricks', 'packed_mud'], 'packed_mud'), 'tierra', every=3)
    for x in (x0, x1): w.fill(x, 72, -42, x, 72, -30, S('stripped_spruce_log', axis='z'))
    ro = A.roof(w, [(x0, -44, x1, -28)], 73, 'teja_vieja', .5, gables='we', eave='spruce'); [A.roof_gables(w, ro, s, x, -43, -29, 73, lambda c, *r: A.wall(c, *r, 'cal', 'cal_tierra', .4, s, plinth=0)) for s, x in (('w', x0), ('e', x1))]
    front_door(w, 30, fl, MAGISTRADO, 2, 3, top='flat', hood='slab', open=False); A.window_shutters(A.face(w, 34, 70, -29, 's'), 1, 2, MAGISTRADO); w.clear(34, 70, -30, 34, 71, -30)
    idoor(w, 33, -37, fl, open=True); back_door(w, 30, fl, 'cal_tierra', -43, lining=1)


def shop_front(w):
    """One republican front for two shops: the left half as it was, the right half as it will be."""
    x0, x1, zf = 37, 54, -29
    A.wall(w, 37, zf, 45, zf, 69, 7, 'cal', 'crema', .12, 's', plinth=2); A.wall(w, 46, zf, 54, zf, 69, 7, 'cal', VIEJO, .92, 's', plinth=1)
    for a, b, sch, t in ((37, 45, 'crema', 'quartz'), (46, 54, VIEJO, 'cut_sandstone')):
        T = A.fam(t); s = A.scheme(sch)
        for p in ((37, 45) if a == 37 else (46, 54)): w.fill(p, 69, zf + 1, p, 75, zf + 1, T.b); w.set(p, 69, zf + 1, s.plinth.b)
        w.fill(a, 76, zf, b, 76, zf, T.b); w.fill(a, 75, zf + 1, b, 75, zf + 1, S(T.st, facing='north', half='top')); w.fill(a, 76, zf + 1, b, 76, zf + 1, S(T.sl))
        w.fill(a, 77, zf, b, 77, zf, s.body[-1])
        for x in range(a, b + 1):                                                       # parapet that rises to the middle of the double front
            k = 9 - abs(x - 45.5) - .5; top = 78 + (k > 2.5) + (k > 5.5); w.fill(x, 78, zf, x, top - 1, zf, s.body[-1]) if top > 78 else None; w.set(x, top, zf, S(T.sl))
    w.replace(46, 77, zf, 54, 80, zf, 'stripped_birch_wood', {'mud_bricks': 2, 'bricks': 1, 'mushroom_stem': 3}, .45); w.clear(52, 78, zf, 53, 79, zf); w.set(51, 79, zf, 'air')
    front_door(w, 42, 69, 'crema', 2, 3, top='arch', hood='stairs', open=False); front_door(w, 48, 69, VIEJO, 2, 3, top='lattice', hood='stairs', open=True)
    for x, sch in ((39, 'crema'), (51, VIEJO)):
        A.window_arch(A.face(w, x, 70, zf, 's'), 2, 3, sch, grille=False, pane='white_stained_glass_pane' if x == 39 else 'air'); w.clear(x, 70, zf - 1, x + 1, 72, zf - 1); w.clear(x, 70, zf, x + 1, 71, zf)
    w.fill(39, 70, zf, 40, 72, zf, 'glass_pane'); w.set(39, 72, zf, S('smooth_quartz_stairs', facing='west', half='top')); w.set(40, 72, zf, S('smooth_quartz_stairs', facing='east', half='top'))
    w.set(51, 70, zf, S('spruce_trapdoor', facing='south', half='bottom', open=True)); w.set(52, 72, zf, S('spruce_trapdoor', facing='south', half='bottom', open=True)); w.set(51, 72, zf, S('spruce_trapdoor', facing='south', half='bottom', open=True))
    # flat roofs, tiles on one side, sheets on the other
    A.floor(w, 38, -44, 44, -30, 75, 'azotea'); w.fill(47, 75, -44, 53, 75, -30, 'polished_andesite'); w.replace(47, 75, -44, 53, 75, -30, 'polished_andesite', {'waxed_exposed_cut_copper': 3, 'granite': 1, 'stone': 1}, .6)
    for x, sch in ((37, 'crema'), (45, 'crema'), (46, VIEJO), (54, VIEJO)): w.fill(x, 75, -45, x, 76, -30, A.scheme(sch).body[-1]); w.fill(x, 77, -45, x, 77, -30, S(A.scheme(sch).trim.sl))
    for a, sch in ((37, 'crema'), (46, VIEJO)): w.fill(a, 75, -45, a + 8, 76, -45, A.scheme(sch).body[-1]); w.fill(a, 77, -45, a + 8, 77, -45, S(A.scheme(sch).trim.sl))


PHARM = ('warped_planks', 'smooth_quartz', 'smooth_quartz')


def two_rooms(w, x0, pal1, pal2, f1, f2, wall_sch, fl=69, h=4, wear=.35, **k):
    """The usual narrow house, 9 wide: street room z -36..-31, back room z -43..-39, porch z -47..-46, ext. walls z -29 and -45."""
    x1 = x0 + 8; box_of(w, x0, -47, x1, -29, fl, 90)
    A.wall(w, x0, -45, x1, -45, fl, h + 2, 'cal', wall_sch, wear, 'n'); w.fill(x0, fl, -45, x1, fl, -45, 'cobblestone')
    room(w, x0 + 1, -36, x1 - 1, -31, fl, h, pal1, f1, **k); room(w, x0 + 1, -43, x1 - 1, -39, fl, h, pal2, f2, **k)


def pharmacy(w):
    two_rooms(w, 37, PHARM, ('bricks', ['smooth_quartz', 'bone_block'], 'warped_planks'), 'check', 'ladrillo', 'crema', beam='pale_oak', board='pale_oak')
    idoor(w, 43, -37, 69, 'warped', open=True, deep=[(43, -38)]); back_door(w, 39, 69, 'crema', -45, 'warped'); back_window(w, 42, 69, 'crema', -45, 2, 2)


def carpenter(w):
    old = ('packed_mud', 'mushroom_stem', 'mushroom_stem')
    two_rooms(w, 46, old, ('packed_mud', 'mushroom_stem', 'spruce_planks'), 'check', 'tablas_z', VIEJO)
    idoor(w, 48, -37, 69, 'spruce', open=True, deep=[(48, -38)]); back_door(w, 52, 69, VIEJO, -45, 'spruce'); back_window(w, 48, 69, VIEJO, -45, 2, 2)


# ================================================================== 55..69 the widow with seventeen beds
W1 = (['stripped_mangrove_wood'], ['smooth_sandstone', 'stripped_birch_wood'], 'stripped_mangrove_wood')


def widow(w):
    x0, x1, fl, u = 55, 69, 69, 74; R = A.scheme('rosa')
    box_of(w, x0, -41, x1, -29, fl, 104); box_of(w, 60, -58, x1, -42, fl, 104); w.clear(55, 69, -63, 69, 104, -59); w.clear(55, 69, -58, 59, 104, -42)
    A.wall(w, x0, -29, x1, -29, 69, 6, 'cal', 'rosa', .25, 's', plinth=2); A.wall(w, x0, -29, x1, -29, 75, 5, 'cal', R.upper(1), .2, 's', plinth=0)
    low = ('stripped_mangrove_wood', 'smooth_quartz', 'smooth_quartz'); up = ('stripped_mangrove_wood', 'smooth_sandstone', 'smooth_quartz')
    flat = dict(axis='x', flat=True)
    room(w, 56, -36, 59, -31, fl, 4, low, 'cemento_rojo', beam='dark_oak', first=1, **flat); room(w, 65, -36, 68, -31, fl, 4, low, 'ladrillo', first=2, **flat)
    room(w, 61, -36, 63, -31, fl, 4, low, 'brick', first=2, border=None, **flat)
    room(w, 64, -46, 68, -42, fl, 4, low, 'tablas', first=1, **flat); room(w, 64, -51, 68, -48, fl, 4, low, 'ladrillo', first=1, every=2, **flat); room(w, 64, -57, 68, -53, fl, 4, low, 'cocina', first=1, **flat)
    room(w, 56, -36, 59, -31, u, 4, up, 'tablas', axis='x', first=0); room(w, 65, -36, 68, -31, u, 4, up, 'tablas', axis='x', first=0); room(w, 61, -36, 63, -31, u, 4, up, 'tablas_z', axis='x', first=2)
    room(w, 64, -46, 68, -42, u, 4, up, 'tablas', axis='x', first=1); room(w, 64, -51, 68, -48, u, 4, up, 'tablas', axis='x', first=1, every=2); room(w, 64, -57, 68, -53, u, 4, up, 'tablas', beam='dark_oak', axis='x', first=1)
    for x, z0, z1, s in ((x0, -41, -29, 'w'), (x1, -58, -29, 'e')):                      # outer sides seen over the neighbours' roofs
        A.wall(w, x, z0, x, z1, 74, 6, 'cal', R.upper(1), .3, s, plinth=0)
    A.wall(w, 63, -58, x1, -58, 75, 5, 'cal', R.upper(1), .3, 'n', plinth=0)
    # street door, passage straight through to the back gate
    A.zaguan(A.face(w, 61, 70, -29, 's'), 3, 4, 'rosa', True, 2); w.clear(61, 70, -30, 63, 73, -30); w.fill(61, 69, -28, 63, 69, -28, S('stone_brick_stairs', facing='north'))
    for z in (-31, -30):
        for y in (70, 71, 72): w.set(61, y, z, S('pale_oak_trapdoor', facing='east', open=True)); w.set(63, y, z, S('pale_oak_trapdoor', facing='west', open=True))
    w.clear(61, 70, -37, 63, 72, -37); w.set(61, 72, -37, S('smooth_quartz_stairs', facing='west', half='top')); w.set(63, 72, -37, S('smooth_quartz_stairs', facing='east', half='top'))
    for x in (57, 66): reja(w, x, fl, 'rosa', 2, 3, kind='iron')
    # upper front: balcony of the house's whole width
    for x, n in ((57, 2), (62, 1), (66, 2)): front_door(w, x, u, 'rosa', n, 3, top='lattice', hood=None, open=n == 1)
    w.replace(56, 74, -28, 68, 74, -28, ('stone_brick_stairs',), 'air')
    A.balcony(w.frame(56, u, -29), 13, 'rosa', 2, 'teja', 'dark_oak', 'fence', 3, .3)
    # galleries round the patio
    A.floor(w, 56, -40, 68, -38, fl, 'ladrillo'); A.floor(w, 60, -57, 62, -41, fl, 'ladrillo'); w.fill(56, fl, -40, 59, fl, -40, S('stripped_spruce_log', axis='x')); w.fill(60, fl, -57, 60, fl, -40, S('stripped_spruce_log', axis='z'))
    w.fill(56, u, -40, 68, u, -38, 'spruce_planks'); w.fill(60, u, -57, 62, u, -41, 'spruce_planks'); w.fill(56, u, -40, 60, u, -40, S('stripped_spruce_log', axis='x')); w.fill(60, u, -57, 60, u, -41, S('stripped_spruce_log', axis='z'))
    for a, b, y in ((fl, u, 0), (u, 79, 0)):
        for x in (56, 60): w.fill(x, a + 1, -40, x, b - 1, -40, 'spruce_fence')
        for z in (-44, -48, -52, -57): w.fill(60, a + 1, z, 60, b - 1, z, 'spruce_fence')
    w.fill(56, 79, -40, 60, 79, -40, S('stripped_spruce_log', axis='x')); w.fill(60, 79, -57, 60, 79, -40, S('stripped_spruce_log', axis='z'))
    A.rail(w, 57, -40, 59, -40, 75, 'spruce', .5); A.rail(w, 60, -56, 60, -41, 75, 'spruce', .45); w.fill(61, 75, -57, 62, 75, -57, 'spruce_fence')
    for a, b in ((-43, -41), (-47, -45), (-56, -53)): A.rail(w, 60, a, 60, b, 70, 'spruce', .6)
    w.fill(60, fl, -51, 60, fl, -49, S('stone_brick_stairs', facing='east')); w.fill(57, fl, -41, 58, fl, -41, S('stone_brick_stairs', facing='south'))
    # stairs in the dry corner of the gallery, climbing east along the front rooms
    w.clear(64, 70, -38, 68, 77, -38); w.clear(64, 74, -38, 67, 74, -38)
    for i in range(5):
        w.set(64 + i, 70 + i, -38, S('spruce_stairs', facing='east'))
        if i > 1: w.set(64 + i, 69 + i, -38, S('spruce_stairs', facing='west', half='top'))
    w.fill(64, 75, -39, 67, 75, -39, 'spruce_fence'); w.set(63, 75, -38, 'spruce_fence')
    for x, z, a in ((60, -34, 'z'), (64, -34, 'z'), (63, -44, 'z'), (63, -50, 'z'), (63, -55, 'z')): idoor(w, x, z, fl, 'dark_oak' if x == 60 else 'spruce', a, open=z != -34)
    for x, z in ((60, -34), (64, -34), (63, -44), (63, -50), (63, -55)): idoor(w, x, z, u, 'spruce', 'z', open=z in (-50, -34) and x != 60)
    idoor(w, 62, -37, u, 'dark_oak', 'x', open=True)
    ro = A.roof(w, [(x0, -41, x1, -28), (59, -59, x1, -41)], 80, 'teja', .5, gables='we', eave='spruce')
    A.roof_gables(w, ro, 'w', x0, -41, -29, 80, lambda c, *r: A.wall(c, *r, 'cal', R.upper(), .3, 'w', plinth=0)); A.roof_gables(w, ro, 'e', x1, -58, -29, 80, lambda c, *r: A.wall(c, *r, 'cal', R.upper(), .3, 'e', plinth=0))


# ================================================================== 70..78 blue, 79..87 white, 88..95 blue again, 96..103 yellow boards
def clocks(w):
    two_rooms(w, 70, ('dark_oak_planks', 'smooth_sandstone', 'smooth_sandstone'), ('dark_oak_planks', 'smooth_sandstone', 'dark_oak_planks'), 'sun', 'tablas_z', AZUL, beam='dark_oak', board='spruce', border='polished_granite')
    A.wall(w, 70, -29, 78, -29, 69, 6, 'cal', AZUL, .3, 's', plinth=1); A.wall(w, 70, -30, 70, -29, 69, 6, 'cal', AZUL, .2, 's'); w.fill(70, 69, -28, 78, 69, -28, 'air')
    front_door(w, 71, 69, AZUL, 2, 3, top='glass', hood='slab', open=True, glass='yellow_stained_glass_pane'); reja(w, 75, 69, AZUL, 2, 3, kind='wood')
    ro = A.roof(w, [(70, -47, 78, -28)], 75, 'teja_vieja', 1, gables='ns')
    for s, z in (('s', -29), ('n', -45)): A.roof_gables(w, ro, s, z, 70, 78, 75, lambda c, *r: A.wall(c, *r, 'cal', AZUL.upper(), .2, s, plinth=0))
    A.window_round(A.face(w, 73, 75, -29, 's'), AZUL, 'yellow_stained_glass_pane')
    idoor(w, 72, -37, 69, 'dark_oak', open=True, deep=[(72, -38)]); back_door(w, 72, 69, AZUL, -45, 'dark_oak'); back_window(w, 75, 69, AZUL, -45, 2, 2)


def felt(w):
    two_rooms(w, 79, ('stripped_cherry_wood', 'smooth_quartz', 'pink_terracotta'), ('stripped_cherry_wood', ['smooth_quartz', 'white_terracotta'], 'smooth_quartz'), 'diamond', 'ladrillo', BLANCO, beam='pale_oak', board='birch', border='smooth_sandstone')
    A.wall(w, 79, -29, 87, -29, 69, 6, 'cal', BLANCO, .0, 's', plinth=1); w.fill(79, 69, -29, 87, 69, -29, 'smooth_quartz')
    front_door(w, 83, 69, BLANCO, 1, 3, top='glass', hood='slab', open=True, glass='pink_stained_glass_pane')
    for x in (80, 85): reja(w, x, 69, BLANCO, 2, 3, kind='wood', shutters=False)
    ro = A.roof(w, [(79, -47, 87, -28)], 75, 'teja', .5, gables='we', eave='cornice:quartz')
    for s, x in (('w', 79), ('e', 87)): A.roof_gables(w, ro, s, x, -45, -29, 75, 'smooth_quartz')
    idoor(w, 85, -37, 69, 'pale_oak', open=True, deep=[(85, -38)]); back_door(w, 84, 69, BLANCO, -45, 'pale_oak'); back_window(w, 80, 69, BLANCO, -45, 2, 2)


def telegraph(w):
    x0, x1, fl, h = 88, 95, 69, 4; box_of(w, x0, -47, x1, -29, fl, 92)
    A.wall(w, x0, -45, x1, -45, fl, 6, 'cal', AZUL2, .4, 'n')
    room(w, 89, -36, 94, -31, fl, h, ('green_terracotta', ['bone_block', 'smooth_quartz'], 'dark_oak_planks'), 'tablas', beam='dark_oak', board='birch', axis='x', first=1)
    room(w, 89, -43, 94, -39, fl, h, ('stripped_spruce_wood', ['mushroom_stem', 'bone_block'], 'spruce_planks'), 'tablas_z', axis='x', first=1)
    A.wall(w, x0, -29, x1, -29, 69, 6, 'clapboard', AZUL2, .3, 's', plinth=1, frieze='pale_oak'); A.wall(w, x0, -29, x1, -29, 75, 2, 'clapboard', AZUL2, .1, 's', plinth=0)
    T = A.fam('sandstone'); w.fill(x0, 77, -28, x1, 77, -28, S(T.st, facing='north', half='top')); w.fill(x0, 77, -29, x1, 77, -29, T.b); w.fill(x0, 78, -29, x1, 78, -28, S(T.sl)); w.fill(90, 78, -29, 93, 78, -29, T.b); w.fill(90, 79, -29, 93, 79, -29, S(T.sl))
    front_door(w, 90, fl, AZUL2, 2, 3, top='lattice', hood='slab', open=False); A.window_shutters(A.face(w, 93, 71, -29, 's'), 1, 2, AZUL2); w.clear(93, 71, -30, 93, 72, -30)
    ro = A.roof(w, [(x0, -47, x1, -30)], 75, 'zinc', .25, lean='s', ridge=None)
    for s, x in (('w', x0), ('e', x1)): A.roof_gables(w, ro, s, x, -45, -30, 75, 'light_blue_wool')
    idoor(w, 93, -37, fl, 'mangrove', open=False, deep=[(93, -38)]); back_door(w, 90, fl, AZUL2, -45, 'mangrove'); back_window(w, 92, fl, AZUL2, -45, 1, 2)


OVEN = ('bricks', 'mushroom_stem', 'bricks')


def bakery(w):
    x0, x1, fl, h = 96, 103, 68, 4; box_of(w, x0, -47, x1, -29, fl, 92)
    room(w, 97, -34, 101, -31, fl, h, ('red_terracotta', ['smooth_sandstone', 'stripped_birch_wood'], 'yellow_terracotta'), 'cemento_rojo', beam='spruce', board='birch', axis='z', first=1)
    room(w, 97, -43, 101, -36, fl, h, OVEN, 'cocina', axis='x', first=1)
    A.wall(w, x0, -29, x1, -29, 69, 5, 'clapboard', 'ocre', .35, 's', plinth=2, frieze='birch'); A.wall(w, x1, -45, x1, -29, 69, 5, 'clapboard', 'ocre', .5, 'e', plinth=2, frieze='birch'); A.wall(w, x0, -45, x1, -45, 68, 6, 'brick', 'ocre', .5, 'n')
    front_door(w, 97, fl, 'ocre', 2, 3, top='lattice', hood=None, open=True, frame=False)
    w.clear(100, 70, -30, 101, 71, -29); w.fill(100, 69, -30, 101, 69, -30, 'mangrove_planks'); w.fill(100, 72, -29, 101, 72, -29, S('birch_trapdoor', facing='south', open=True)); w.fill(100, 69, -29, 101, 69, -29, S('mangrove_stairs', facing='north', half='top'))
    A.door(A.face(w, 103, 69, -42, 'e'), 1, 3, 'ocre', 'flat', None, False, True, frame=False); w.clear(102, 69, -42, 102, 71, -42); back_door(w, 100, fl, 'ocre', -45, 'mangrove', step=False); idoor(w, 98, -35, fl, 'mangrove', open=True)
    A.window_shutters(A.face(w, 103, 70, -32, 'e'), 1, 2, 'ocre'); A.window_shutters(A.face(w, 103, 70, -38, 'e'), 1, 2, 'ocre'); w.clear(102, 70, -32, 102, 71, -32); w.clear(102, 70, -38, 102, 71, -38)
    A.floor(w, x0, -28, x1, -27, 68, 'tablas')
    for x in (96, 100, 103): w.fill(x, 69, -27, x, 72, -27, 'mangrove_fence')
    w.fill(x0, 73, -27, x1, 73, -27, S('stripped_mangrove_log', axis='x')); w.replace(x0, 73, -28, x1, 73, -28, 'air', 'air')
    ro = A.roof(w, [(x0, -47, 104, -26)], 74, 'zinc_rojo', .5, gables='w', ridge=None)
    A.roof_gables(w, ro, 'w', x0, -45, -29, 74, 'bamboo_planks')


# ================================================================== back wings, fences, lane
def wing(w, x0, x1, fl, pal, floor, kind='teja_vieja', lean='e', door=None, h=3, sch='cal_tierra', beam='spruce', skip=''):
    """Kitchen wing behind the porch: free cells x0..x1, z -53..-49; door in its south wall at x=door."""
    w.fill(x0 - 1, G, -54, x1 + 1, fl, -48, 'cobblestone'); w.clear(x0 - 1, fl + 1, -54, x1 + 1, fl + h + 5, -48)
    room(w, x0, -53, x1, -49, fl, h, pal, floor, axis='x', first=1, every=2, beam=beam, skip=skip)
    w.fill(x0 - 1, G, -55, x1 + 1, fl, -55, 'cobblestone'); A.wall(w, x0 - 1, -55, x1 + 1, -55, fl, h + 2, 'adobe', sch, .4, 'n')
    A.roof(w, [(x0 - 2 if lean == 'e' else x0 - 1, -56, x1 + 1 if lean == 'e' else x1 + 2, -48)], fl + h + 2 - (0), kind, .25, lean=lean, ridge=None)
    side = x1 + 1 if lean == 'e' else x0 - 1
    for z in range(-55, -47):
        for x in (x0 - 1, x1 + 1):
            for y in range(fl + h + 1, fl + h + 5):
                if w.is_air(x, y, z): w.set(x, y, z, pal[1][0] if isinstance(pal[1], list) else pal[1])
                else: break
    if door is not None: idoor(w, door, -48, fl, 'spruce', open=True)


def lots(w):
    """Everything behind the houses: walls between the yards, the lane, the hut."""
    for x, a, b in ((28, -44, -63), (37, -46, -63), (46, -46, -63), (55, -42, -63), (70, -46, -63), (79, -46, -63), (88, -46, -63), (96, -46, -63), (103, -46, -63)):
        A.fence(w, [(x, a), (x, b)], 'tapia', G, sch='cal_tierra' if x not in (79, 88) else BLANCO)
    gates = {33: 'estacas', 41: 'tapia', 50: 'estacas', 61: 'tapia', 74: 'estacas', 83: 'tapia', 91: 'estacas', 99: 'estacas'}
    for g, kind in gates.items():
        x0, x1 = next((a, b) for a, b in ((28, 37), (37, 46), (46, 55), (55, 70), (70, 79), (79, 88), (88, 96), (96, 103)) if a < g < b)
        A.fence(w, [(x0, -63), (x1, -63)], 'tapia' if kind == 'tapia' else ('estacas' if x0 in (46, 88, 96) else 'tapia'), G, gaps=[(g, -63), (g + 1, -63)] + ([(g - 1, -63), (g + 2, -63)] if kind == 'tapia' else []))
        A.gate(w.frame(g + 1, G, -63, 2), kind, 2, {41: 'crema', 61: 'rosa', 83: BLANCO}.get(g, 'cal_tierra'), open=True)


def back_lane(w):
    A.road(w, [(26, -65), (104, -65)], 3, 'senda', G); A.road(w, [(26, -64), (26, -28)], 2, 'senda', G)


# ================================================================== flowers
def spills():
    """Three metres of fallen flowers on one see-through leaf: round, long, against a wall."""
    n = 128; yy, xx = np.mgrid[0:n, 0:n] / n - .5
    for k, (name, shape) in enumerate((('a', lambda x, y: np.hypot(x, y) * 2), ('b', lambda x, y: np.hypot(x * 1.02, y * 1.9) * 2), ('c', lambda x, y: np.maximum(np.abs(x) * 2.02, (y + .5) * 1.25)))):
        r = np.random.default_rng(60 + k); im = np.zeros((n, n, 4), np.uint8); q = shape(xx, yy) + .5 * (pa.vn(xx * 7, yy * 7, 0, 70 + k) - .5)
        tone = ((255, 214, 40), (255, 226, 84), (250, 196, 18), (255, 205, 30), (255, 240, 170), (238, 178, 12)); P = np.clip(2.1 * (1 - q), 0, 1) ** .9
        for _ in range(9000):
            x, y = r.integers(1, n - 1, 2)
            if r.random() > P[y, x]: continue
            c = tone[int(r.integers(6))]; d = tuple(int(v * .82) for v in c); s = int(r.integers(1, 3))
            for dx, dy, t in ((0, -1, c), (-1, 0, c), (1, 0, d), (0, 1, d), (0, 0, (204, 134, 8))): im[y + dy, x + dx] = (*t, 255)
            if s == 2 and x < n - 2: im[y, x + 1] = (*c, 255)
        dens = (P > .62) & (im[..., 3] == 0) & (r.random((n, n)) < .8); im[dens] = (214, 156, 16, 255)
        rp.texture(f'block/across_spill_{name}', im)
        _write(f'across_spill_{name}', [rp.box((-16, 0, -16), (32, .1, 32), '#t', 'up', uv={'up': [0, 0, 16, 16]}, shade=False)], {'t': f'macondo:block/across_spill_{name}'})


def _big_spills():
    n = 256; yy, xx = np.mgrid[0:n, 0:n] / n - .5
    for k in range(2):
        r = np.random.default_rng(90 + k); im = np.zeros((n, n, 4), np.uint8)
        P = np.clip(2.6 * (1 - np.maximum(np.abs(xx), np.abs(yy)) * 2.05 + .5 * (pa.vn(xx * 9, yy * 9, 0, 91 + k) - .5)), 0, 1) * np.clip(2.4 * pa.vn(xx * 13, yy * 13, 0, 95 + k) - .25, 0, 1)
        tone = ((255, 214, 40), (255, 226, 84), (250, 196, 18), (255, 205, 30), (255, 240, 170), (238, 178, 12))
        for _ in range(26000):
            x, y = r.integers(1, n - 2, 2)
            if r.random() > P[y, x]: continue
            c = tone[int(r.integers(6))]; d = tuple(int(v * .82) for v in c)
            for dx, dy, t in ((0, -1, c), (-1, 0, c), (1, 0, d), (0, 1, d), (0, 0, (204, 134, 8))): im[y + dy, x + dx] = (*t, 255)
        dens = (P > .6) & (im[..., 3] == 0) & (r.random((n, n)) < .75); im[dens] = (214, 156, 16, 255)
        rp.texture(f'block/across_spill_big_{"ab"[k]}', im); _write(f'across_spill_big_{"ab"[k]}', [rp.box((-16, 0, -16), (32, .06, 32), '#t', 'up', uv={'up': [0, 0, 16, 16]}, shade=False)], {'t': f'macondo:block/across_spill_big_{"ab"[k]}'})


LIT = '{view_range:%.2ff,brightness:{sky:15,block:3}}'


def spill(c, x, y, z, kind='a', yaw=0, scale=1., pitch=0):
    c.prop(x, y + (.5 * scale if not pitch else 0), z, f'across_spill_{kind}', scale, yaw, pitch, extra=LIT % 1.4)


def petals(w):
    """The street: deep at the kerbs and beyond x=62, shovelled free where the coffin has to pass."""
    r = w.rng; blood = {(x, z) for x, y, z in BLOOD}
    X, Z = np.meshgrid(np.arange(4, 105), np.arange(-28, -18)); n = A.noise(X, 0 * X, Z, 5, 301) * .65 + A.noise(X, 0 * X, Z, 1.8, 302) * .35
    for i, z in enumerate(range(-28, -18)):
        for j, x in enumerate(range(4, 105)):
            if z == -28 and x < 26: continue                                            # the plaza lays its pavement there
            y = YL(x); edge = min(abs(z + 28), abs(z + 19), 3) / 3; clear = 25 < x < 63 and -27 < z < -21
            d = n[i, j] * 1.1 + .42 * (1 - edge) + (.22 if x < 25 else .02 if x > 62 else -.1) - (.62 if clear else 0)
            if (x, z) in blood or not w.is_air(x, y + 1, z) and w.name(x, y + 1, z) not in A._WEEDS or not bl.IS_AIR[w.get(x, y + 1, z)] and w.name(x, y + 1, z) not in A._WEEDS: continue
            if w.name(x, y, z) not in ('coarse_dirt', 'packed_mud', 'rooted_dirt', 'grass_block', 'dirt', 'brown_mushroom_block', 'stripped_jungle_wood', 'dirt_path'): continue
            if d > .5: w.set(x, y, z, ('rooted_dirt', 'dirt', 'rooted_dirt', 'coarse_dirt')[int(r.integers(4))]); fall(w, x, z, y, 2 + int(r.integers(3)))
            elif d > .36 and r.random() < .5: w.set(x, y + 1, z, S('leaf_litter', segment_amount=int(r.integers(1, 5)), facing=('north', 'south', 'east', 'west')[int(r.integers(4))]))
    # large see-through leaves of flowers over everything that has not been shovelled yet
    lay = [(x + .7 * (i % 2), z, 'cab'[(i + int(x)) % 3], yaw) for i, z in enumerate((-26.5, -24.65, -20.5, -19.2)) for x in np.arange(5.4 + .6 * i, 25, 2.5) for yaw in (int(r.integers(4)) * 90,)]
    lay += [(31, -19.6, 'b', 0), (37, -19.8, 'b', 5), (43.4, -19.4, 'b', -4), (49.6, -19.8, 'b', 3), (55.6, -19.4, 'b', 0), (31, -27.4, 'b', 0), (36.2, -27.4, 'b', 0), (46, -27.3, 'b', 0), (52.2, -27.4, 'b', 0), (58, -27.2, 'b', 0), (66.4, -27.3, 'b', 0), (64.5, -20.4, 'a', 0), (70, -19.6, 'b', 0), (76, -27.2, 'b', 0), (84, -27.2, 'b', 0), (90, -27.2, 'b', 0), (95, -19.4, 'b', 0), (103, -27, 'a', 0)]
    for k, (x, z, t, yaw) in enumerate(lay): spill(w, x, YL(int(x)) + 1.02 + .012 * (k % 5), z, t, yaw, 1.)
    for k, (x, z, t) in enumerate(((66.2, -23.6, 'big_a'), (71.2, -22.6, 'big_b'), (76.4, -23.9, 'big_a'), (81.4, -22.4, 'big_b'), (86.6, -23.8, 'big_b'), (91.8, -22.6, 'big_a'), (96.8, -23.6, 'big_b'), (101.4, -22.6, 'big_a'))): spill(w, x, 69.03 + .014 * (k % 3), z, t, 90 * k, 2.)
    for x, z, big in ((27, -26.6, 1), (30.2, -20.4, 0), (35.6, -20.1, 1), (40.6, -26.9, 0), (47.4, -20.2, 1), (53.6, -20.5, 0), (58.6, -26.8, 1), (59.4, -20.4, 0)):
        put(w, x, 69, z, 'across_heap_big' if big else 'across_heap', float(r.uniform(0, 360)), 1.)


def drifts(w):
    """Against doors, steps, plinths."""
    for x, y, z, kind, yaw, s in ((43.0, 69.9, -28.02, 'across_drift_door', 0, .92), (91.0, 69.9, -28.02, 'across_drift_door', 0, .9), (31, 69, -28.0, 'across_drift_long', 0, .75), (36.4, 69, -27.95, 'across_drift', 0, 1.), (41, 69, -27.0, 'across_drift', 0, .8), (47, 69, -27.95, 'across_drift', 0, .9), (53.4, 69, -27.95, 'across_drift_long', 0, .6),
                                (57.9, 69, -27.0, 'across_drift_low', 0, 1.), (60, 69, -27.95, 'across_drift', 0, 1.), (65, 69, -27.95, 'across_drift', 0, 1.), (67, 69, -27.0, 'across_drift', 0, .9), (69.5, 69, -28, 'across_drift', 0, 1.), (74.1, 69, -27.95, 'across_drift_long', 0, .5), (76, 69, -27., 'across_drift_low', 0, 1.1), (78.6, 69, -27.95, 'across_drift', 0, 1.),
                                (82.6, 69, -27.95, 'across_drift', 0, .8), (84.6, 69, -27.95, 'across_drift', 0, 1.), (89, 69, -27.95, 'across_drift_long', 0, .55), (94, 69, -27.95, 'across_drift', 0, 1.), (99.4, 69, -28.0, 'across_drift', 0, .9), (104.02, 69, -34, 'across_drift_long', -90, .9), (104.02, 69, -41, 'across_drift', -90, 1.)):
        put(w, x, y, z, kind, yaw, s)


def on_roofs(w):
    """Drifts in the corners of the flat roof and on the balcony; the sheet over everything is blanket()."""
    put(w, 44.0, 76, -31.5, 'across_drift_long', 0, 1.); put(w, 38.2, 76, -44.2, 'across_drift_corner', 0, 1.4)
    for x in (57.6, 60.4, 64.2, 67.4): put(w, x, 75, -27.6, 'across_scatter', 40 * x, .8)


def _carpet(n=256):
    """Seamless ground of tiny flowers: colour of every texel, and how thick the fall must be for it to show."""
    r = np.random.default_rng(77); col = np.zeros((n, n, 3), np.uint8); thr = np.full((n, n), 9.)
    tone = np.array(((255, 214, 40), (255, 226, 84), (250, 196, 18), (255, 205, 30), (255, 240, 170), (238, 178, 12)))
    base = r.random((n, n)) * .1 + .62; col[:] = (228, 176, 28); thr[:] = base
    for t in np.sort(r.random(15000))[::-1]:
        x, y = r.integers(0, n, 2); c = tone[int(r.integers(6))]; d = (c * .82).astype(int); q = .03 + .75 * t
        for dx, dy, k in ((0, -1, c), (-1, 0, c), (1, 0, d), (0, 1, d), (0, 0, (204, 134, 8))): col[(y + dy) % n, (x + dx) % n] = k; thr[(y + dy) % n, (x + dx) % n] = q
    return col, thr


def _tops(w, x0, z0, x1, z1):
    """Height of what lies open to the sky at every half block, and what it is: 0 nothing, 1 roof, 2 earth, 3 leaves."""
    H = np.full(((z1 - z0 + 1) * 2, (x1 - x0 + 1) * 2), -1.); K_ = np.zeros(H.shape, int)
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            c = w.a[:112, z - w.Z0, x - w.X0]; leaf = None
            for y in range(110, 67, -1):
                s = int(c[y]); n = bl.STATE_NAME[s]
                if n in ('air', 'light', 'barrier') or n in A._WEEDS or n in ('wildflowers', 'leaf_litter', 'iron_chain', 'lantern', 'bush', 'flower_pot') or n.startswith('potted'): continue
                if n.endswith('leaves') or n == 'vine':
                    leaf = leaf or y + 1; continue
                qs = [q for q in see_quads(s) if q[4] == 'up' and (q[1] - q[0]) * (q[3] - q[2]) > .2]
                a, b = (z - z0) * 2, (x - x0) * 2
                for u0, u1, v0, v1, _, h in qs:
                    for j in (0, 1):
                        for i in (0, 1):
                            if u0 <= .25 + .5 * i <= u1 and v0 <= .25 + .5 * j <= v1 and y + h > H[a + j, b + i]: H[a + j, b + i] = y + h; K_[a + j, b + i] = 2 if y <= G + (x < 14) else 1
                break
            if leaf and leaf > H[(z - z0) * 2, (x - x0) * 2] + 2: H[(z - z0) * 2:(z - z0) * 2 + 2, (x - x0) * 2:(x - x0) * 2 + 2] = leaf; K_[(z - z0) * 2:(z - z0) * 2 + 2, (x - x0) * 2:(x - x0) * 2 + 2] = 3
    return H, K_


_uq = {}


def see_quads(s):
    """Level upper faces of a block state as (x0, x1, z0, z1, 'up', height)."""
    if s not in _uq:
        a = K._B['st_alt0'][s]; q0 = K._B['astart'][a]; out = []
        for q in K._B['qf'][q0:q0 + K._B['acount'][a]].astype(float):
            if q[10] > .99: p = np.array([q[0:3], q[0:3] + q[3:6], q[0:3] + q[6:9], q[0:3] + q[3:6] + q[6:9]]); lo, hi = p.min(0), p.max(0); out.append((lo[0], hi[0], lo[2], hi[2], 'up', lo[1]))
        _uq[s] = out
    return _uq[s]


def blanket(w, box=(26, -66, 106, -22), name='', T_=9):
    """What fell in the night and nobody has swept: one sheet of flowers over roofs, walls, lamps and yards, painted as a whole, folded over every step, hanging a little over the edges.
    Another box (x0, z0, x1, z1) with its own name covers the roofs of a neighbour after his zone is built; the ground is only covered north of the street."""
    x0, z0, x1, z1 = box; col, thr = _carpet(); H, K_ = _tops(w, x0, z0, x1, z1); n = col.shape[0]
    vn = K._vn; nz, nx = H.shape; no = 0
    for tz in range(0, z1 - z0 + 1, T_):
        for tx in range(0, x1 - x0 + 1, T_):
            N = T_ * 16; v, u = np.mgrid[0:N, 0:N] + .5; gx, gz = x0 + tx + u / 16, z0 + tz + v / 16
            hh = np.full((T_ * 2, T_ * 2), -1.); kk = np.zeros((T_ * 2, T_ * 2), int); a, b = min(nz, tz * 2 + T_ * 2) - tz * 2, min(nx, tx * 2 + T_ * 2) - tx * 2; hh[:a, :b] = H[tz * 2:tz * 2 + a, tx * 2:tx * 2 + b]; kk[:a, :b] = K_[tz * 2:tz * 2 + a, tx * 2:tx * 2 + b]
            kind = kk.repeat(8, 0).repeat(8, 1); f = .62 * vn(gx / 5.2, gz / 4.1, 81) + .38 * vn(gx / 1.6, gz / 1.3, 82)
            P = np.where(kind == 1, 1.9 * f - .16, np.where(kind == 2, 1.5 * f - .5 - 9 * (gz > -28.02), np.where(kind == 3, 1.25 * f - .42, -1)))
            ci, cj = np.floor(gx * 16).astype(int) % n, np.floor(gz * 16).astype(int) % n; m = P > thr[cj, ci]; im = np.zeros((N, N, 4), np.uint8); im[..., :3] = col[cj, ci]; im[..., 3] = m * 255
            if m.mean() < .004: continue
            has = m.reshape(T_ * 2, 8, T_ * 2, 8).any((1, 3)) & (hh > 0); used = np.zeros_like(has); y0 = float(np.median(hh[has])); el = []; k = 16 / 3; cx = cz = T_ / 2
            X = lambda q: round((q / 2 - cx) * k + 8, 3)
            Y = lambda q: round(min(32, max(-16, (q - y0) * k + 8)), 3)
            U = lambda q: round(q * 8 * 16 / 160, 4)
            for j in range(T_ * 2):
                for i in range(T_ * 2):
                    if used[j, i] or not has[j, i] or abs(hh[j, i] - y0) > 4.4: continue
                    h = hh[j, i]; e = i
                    while e < T_ * 2 and has[j, e] and not used[j, e] and hh[j, e] == h and kk[j, e] == kk[j, i]: e += 1
                    g = j
                    while g < T_ * 2 and (has[g, i:e] & ~used[g, i:e] & (hh[g, i:e] == h) & (kk[g, i:e] == kk[j, i])).all(): g += 1
                    used[j:g, i:e] = True; el.append({'from': [X(i), Y(h + .03), X(j)], 'to': [X(e), Y(h + .03), X(g)], 'faces': {'up': {'uv': [U(i), U(j), U(e), U(g)], 'texture': '#t'}}, 'shade': False})
                    if kk[j, i] != 1: continue
                    for face, cells, (ea, eb), (fa, fb), uv in (('south', hh[g, i:e] if g < T_ * 2 else None, (X(i), X(g) + .12), (X(e), X(g) + .12), [U(i), U(g) - .32, U(e), U(g)]), ('north', hh[j - 1, i:e] if j else None, (X(i), X(j) - .12), (X(e), X(j) - .12), [U(e), U(j) + .36, U(i), U(j)]),
                                                                ('east', hh[j:g, e] if e < T_ * 2 else None, (X(e) + .12, X(j)), (X(e) + .12, X(g)), None), ('west', hh[j:g, i - 1] if i else None, (X(i) - .12, X(j)), (X(i) - .12, X(g)), None)):
                        if cells is None or uv is None or not (cells < h - .3).all(): continue
                        l = min(.42, h - float(cells.max())); el.append({'from': [ea, Y(h + .03 - l), eb], 'to': [fa, Y(h + .03), fb], 'faces': {face: {'uv': uv, 'texture': '#t'}}, 'shade': False})
            big = np.zeros((160, 160, 4), np.uint8); big[:N, :N] = im; nm = f'across_blanket_{name}{no}'; no += 1; rp.texture(f'item/{nm}', big); _write(nm, el, {'t': f'macondo:item/{nm}'})
            w.prop(x0 + tx + cx, y0, z0 + tz + cz, nm, 3., extra=LIT % 3.)


# ================================================================== people in other clothes
def wardrobe():
    """Recoloured skins across_*: the face, the hair and the hands stay, the clothes change."""
    d = os.path.join(rp.NS, 'textures', 'entity', 'people'); load = lambda n: np.array(Image.open(os.path.join(d, n + '.png')).convert('RGBA')).astype(float); r = np.random.default_rng(3)
    def save(n, a): rp.texture(f'entity/people/across_{n}', np.clip(a, 0, 255).astype(np.uint8))
    def clothes(a):
        skin = np.concatenate([a[8:16, 8:16, :3].reshape(-1, 3), a[30:32, 44:47, :3].reshape(-1, 3)]); dist = np.abs(a[..., None, :3] - skin[None, None]).sum(-1).min(-1); m = (dist > 26) & (a[..., 3] > 0); m[:16] = False; return m
    def dye(base, name, tones):
        a = load(base); m = clothes(a); lum = (a[..., :3] @ np.array([.3, .59, .11])) / 255; q = np.clip(lum * 1.15, 0, .999) * (len(tones) - 1); i = q.astype(int); T_ = np.array([[int(t[k:k + 2], 16) for k in (0, 2, 4)] for t in tones], float); f = (q - i)[..., None]
        a[m, :3] = (T_[i] * (1 - f) + T_[np.minimum(i + 1, len(tones) - 1)] * f)[m]; save(name, a); return a
    F_, M_ = 'townswoman_b_slim', 'townsman_b'; C = dict(teal=('0a2a2c', '1c5a5a', '4a9a94', 'c8e4dc'), rust=('2a100a', '7a2c1a', 'c0603a', 'f0d0b0'), ochre=('3a2408', '8a5c1c', 'd8a440', 'fbeec4'), moss=('141e10', '3a5230', '74905c', 'dce4c4'), rose=('3a1420', '9a4a5c', 'd88a98', 'fbe6e4'), black=('08080c', '16161e', '2c2c38', '4c4c5c'))
    have = lambda n: n if os.path.exists(os.path.join(d, n + '.png')) else n.replace('_slim', '')
    for base in ('townswoman_b_slim', 'townswoman_a_slim', 'townsman_a', 'townsman_b'):
        for c, t in C.items(): dye(have(base), f'{base.replace("_slim", "")}_{c}', t)
    for base, n in (('child_boy_slim', 'child_boy_flour'), ('townsman_b', 'townsman_b_flour_man')):                    # white from head to foot, only the eyes are left
        a = load(have(base)); f = .5 + .42 * (r.random((64, 64)) < .75); f = f[..., None] * (1 if 'child' in n else .55); dark = a[..., :3].sum(-1) < 120; dark[:8] = dark[16:] = False; g = a.copy(); g[..., :3] = a[..., :3] * (1 - f) + np.array([246, 242, 232]) * f; g[dark] = a[dark]; save(n, g)
    a = load('townsman_b'); lum = a[..., :3] @ np.array([.3, .59, .11]); a[..., :3] = lum[..., None] * np.array([.8, .8, .82]) + np.array([44, 45, 48]); a[20:22, 22:26, :3] = (92, 20, 24); a[15, 11:13, :3] = (92, 20, 24); a[22:25, 23:25, :3] = (120, 36, 38); save('townsman_b_ghost', a)
    a = load('townsman_b'); m = (r.random((64, 64)) < .13) & (a[..., 3] > 0); m[:20] = False; a[m, :3] = (52, 140, 196); save('townsman_b_painter', a)


def folk(w, x, y, z, base, coat, yaw=0, sit=None, **k):
    """people.put in one of the coats of wardrobe()."""
    people.put(w, x, y, z, base, yaw, sit, **k); e = w.w.ents[-1]; q = e['Passengers'][0] if e.get('Passengers') else e; q['profile']['texture'] = f'macondo:entity/people/across_{base}_{coat}'


# ================================================================== trees of the street
def almonds(w):
    boxes = [(a, b, c, d, e, f + 2) for a, b, c, d, e, f in ROOMS] + [(55, 69, -58, 69, 79, -37), (70, 69, -47, 95, 74, -46)]; old_ = [w.view(*b).copy() for b in boxes]
    for x, z, s, old, au in ((8, -27, .84, True, 0), (20, -27, .95, False, .25), (36, -27, .76, True, 0), (55, -27, .8, False, 0), (69, -27, .8, True, .25), (79, -27, .76, False, 0), (14, -19, .9, False, 0), (28, -19, .8, True, .25), (47, -19, .78, False, 0), (76, -19, .9, False, 0), (96, -19, .86, True, .25)):
        flora.almond(w, x, w.ground(x, z), z, size=s, old=old, limewash=not old, autumn=au)
    for b, v in zip(boxes, old_): w.view(*b)[...] = v
    v = w.view(4, 69, -28, 104, 73, -18); v[bl.ids_where(lambda n, p: n.endswith('leaves') or n in ('vine', 'hanging_roots', 'pale_hanging_moss', 'mangrove_propagule'))[v]] = bl.AIR      # nothing hangs before the fronts at the height of the eyes
    v = w.view(56, 74, -28, 68, 79, -26); v[bl.ids_where(lambda n, p: n.endswith('leaves') or n == 'vine')[v]] = bl.AIR            # the widow's balcony looks out on the street


def blues(w):
    """The magistrate's blue covers everything but doors and hoods; the baker's base is red, not green."""
    w.replace(70, 70, -29, 78, 74, -29, ['smooth_quartz', 'quartz_block', 'quartz_bricks'], 'light_blue_concrete'); w.replace(88, 69, -29, 95, 76, -29, ['smooth_sandstone', 'cut_sandstone', 'sandstone'], 'light_blue_wool')
    w.replace(55, 71, -29, 69, 79, -29, 'white_terracotta', 'stripped_cherry_wood')
    w.replace(96, 69, -45, 103, 72, -29, 'warped_planks', 'mangrove_planks'); w.replace(103, 69, -46, 103, 73, -29, 'warped_planks', 'mangrove_planks')


# ================================================================== behind the houses
def yards(w):
    r = w.rng
    A.earth(w, 29, -62, 102, -48, G, .16)
    for x0, x1, z0, z1 in ((29, 36, -52, -44), (38, 45, -62, -55), (47, 54, -62, -55), (56, 68, -62, -59), (71, 78, -62, -55), (80, 87, -62, -55), (89, 95, -62, -55), (97, 102, -62, -55)):
        w.fill(x0, G, z0, x1, G, z1, 'dirt')
    A.earth(w, 29, -62, 102, -44, G, .18)
    for x0, x1, z0, z1, n in ((29, 36, -52, -44, 10), (38, 45, -62, -46, 26), (47, 54, -62, -46, 18), (56, 68, -62, -59, 16), (71, 78, -62, -46, 26), (80, 87, -62, -46, 26), (89, 95, -62, -46, 22), (97, 102, -62, -46, 16), (26, 27, -62, -29, 14), (104, 104, -62, -30, 10), (26, 103, -66, -64, 60)):
        for _ in range(n):
            x, z = int(r.integers(x0, x1 + 1)), int(r.integers(z0, z1 + 1))
            if w.top(x, z) == G and w.name(x, G, z) in A._SOIL: fall(w, x, z, G, 1 + int(r.integers(4)))


def side_window(w, x, z, fl, side, sch='cal_tierra', n=1, h=2, **k):
    A.window_shutters(A.face(w, x, fl + 2, z, side), n, h, sch, hood=False, sill=None, **k)


def wings(w):
    """Six back rooms behind the porches."""
    wing(w, 38, 41, 69, ('light_blue_terracotta', ['smooth_quartz', 'bone_block'], 'smooth_quartz'), 'tablas', 'teja', 'w', 40, sch='crema'); side_window(w, 42, -51, 69, 'e', 'crema')
    wing(w, 50, 53, 69, ('mud_bricks', ['white_terracotta', 'packed_mud', 'mushroom_stem'], 'spruce_planks'), 'cocina', 'zinc', 'e', 51); side_window(w, 49, -51, 69, 'w')
    wing(w, 71, 74, 69, ('light_blue_concrete', ['smooth_quartz', 'bone_block'], 'light_blue_concrete'), 'ladrillo', 'teja_vieja', 'w', 73); side_window(w, 75, -51, 69, 'e', AZUL)
    wing(w, 83, 86, 69, ('bricks', 'smooth_quartz', 'smooth_quartz'), 'ladrillo', 'teja', 'e', 84); side_window(w, 82, -51, 69, 'w', BLANCO)
    wing(w, 89, 91, 69, ('green_terracotta', ['bone_block', 'mushroom_stem'], 'spruce_planks'), 'tablas_z', 'zinc_rojo', 'w', 90); side_window(w, 92, -51, 69, 'e', AZUL2)
    wing(w, 97, 100, 68, ('bricks', ['smooth_sandstone', 'white_terracotta'], 'bricks'), 'cocina', 'zinc_rojo', 'w', 98); side_window(w, 101, -51, 68, 'e', 'ocre')
    # tiled strips of the porches in front of them, posts, a step down into the yard
    for x0, x1, fl, step in ((38, 44, 69, 43), (47, 53, 69, 47), (71, 77, 69, 76), (80, 86, 69, 80), (89, 94, 69, 93)):
        A.floor(w, x0, -47, x1, -46, fl, 'ladrillo')
        w.fill(step, fl, -48, step + 1, fl, -48, S('stone_brick_stairs', facing='south'))
        for x in (x0, x1): w.is_air(x, fl + 1, -47) and w.fill(x, fl + 1, -47, x, fl + 5, -47, 'spruce_fence') if w.name(x, 75, -47) != 'air' else None
    for x0, x1, sch in ((37, 45, 'crema'), (46, 54, 'cal_tierra')):
        A.roof(w, [(x0, -48, x1, -46)], 73, 'teja' if x0 == 37 else 'zinc', .5, lean='s', ridge=None)
        for x in (x0 + 1, x1 - 1): w.fill(x, 70, -47, x, 72, -47, 'spruce_fence')
    w.fill(37, 73, -48, 42, 73, -48, 'smooth_quartz'); w.fill(49, 73, -48, 54, 73, -48, 'spruce_planks')


def privy(w, x, z, door='n', wood='spruce'):
    """Three by three, one seat, a moon in the door."""
    w.fill(x - 1, 69, z - 1, x + 1, 71, z + 1, f'{wood}_planks'); w.clear(x, 69, z, x, 71, z); w.fill(x - 1, G, z - 1, x + 1, G, z + 1, 'cobblestone')
    d = {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'w': (-1, 0)}[door]; w.door(x + d[0], 69, z + d[1], {'n': 'south', 's': 'north', 'e': 'west', 'w': 'east'}[door], wood)
    w.set(x + d[0], 71, z + d[1], S('mangrove_trapdoor', facing={'n': 'north', 's': 'south', 'e': 'east', 'w': 'west'}[door], open=True))
    A.roof(w, [(x - 1, z - 1, x + 1, z + 1)], 72, 'zinc', .5, lean={'n': 's', 's': 'n', 'e': 'w', 'w': 'e'}[door], ridge=None)


def line_of(w, x0, x1, z, y, cloths, h=2.7):
    """Washing line with cloths: (x, width, height, block)."""
    A.rope(w, (x0, y + h, z), (x1, y + h, z), .16, 'white_wool', .03)
    for x, a, b, s in cloths: w.block_display(x, y + h - .1 - b, z, s, (a, b, .03), extra='{view_range:.8f}')


def little_tree(w, x, z, leaf='azalea', fruit=None, h=3):
    """A yard tree one can walk under: crooked stem, crown three wide."""
    r = w.rng; w.set(x, G, z, 'rooted_dirt'); w.fill(x, 69, z, x, 68 + h, z, 'stripped_oak_log' if h > 3 else 'oak_fence')
    for dx, dy, dz in [(a, b, c) for a in (-1, 0, 1) for b in (0, 1) for c in (-1, 0, 1)] + [(0, 2, 0), (1, -1, 0), (2, 0, 0), (0, 0, -2)]:
        X, Y, Z = x + dx, 69 + h + dy, z + dz
        if w.is_air(X, Y, Z) and not (abs(dx) + abs(dz) == 2 and dy == 1) and r.random() > .1: w.set(X, Y, Z, S(f'{leaf}_leaves', persistent=True))
        if fruit and dy == 0 and w.is_air(X, Y - 1, Z) and w.name(X, Y, Z).endswith('leaves') and r.random() < .35: B(w, X + .5, Y - .3, Z + .5, fruit, .24, 0, 0, .7)


def yard_things(w):
    r = w.rng; P = lambda *a, **k: people.put(w, *a, **k)
    # 1 the six soldiers' yard: shirts, a scarecrow that has been shot at, blue paint that nobody wants
    line_of(w, 29.5, 36.5, -46.5, 69, [(30.4 + i * 1.1, .8, .95, s) for i, s in enumerate(('light_gray_wool', 'gray_wool', 'light_gray_wool', 'white_wool', 'gray_wool', 'light_gray_wool'))], 2.6)
    for x in (29, 36): w.is_air(x, 69, -47) and w.fill(x, 69, -47, x, 71, -47, 'spruce_fence')
    w.set(34, 69, -51, 'spruce_fence'); w.set(34, 70, -51, 'hay_block'); w.set(34, 71, -51, S('carved_pumpkin', facing='south')); w.set(33, 70, -51, 'spruce_fence'); w.set(35, 70, -51, 'spruce_fence')
    for x, z, k in ((29, -50, 'blue_concrete'), (30, -51, 'light_blue_concrete')): w.set(x, 69, z, 'cauldron'); w.block_display(x + .5, 69.86, z + .5, k, (.76, .05, .76))
    w.barrel(29, 69, -51)
    privy(w, 32, -50, 'e')
    # 2 the physic garden: beds in brick edges, every herb with its name
    for x0, x1, z0, z1, kind, name in ((38, 40, -57, -56, 'oregano', ('牛至', '治一切')), (38, 40, -61, -60, 'jasmine', ('缬草', '治失眠'))):
        w.fill(x0, G, z0, x1, G, z1, 'rooted_dirt'); flora.flower_bed(w, x0, z0, x1, z1, G, kind); w.sign(x1 + 1, 69, z0, ['', *name], rot=12, wood='birch')
    w.fill(43, G, -59, 44, G, -57, 'rooted_dirt'); flora.shrub(w, 44, G, -58, 'dahlia', 1); little_tree(w, 44, -60, 'azalea', 'orange_terracotta')
    w.set(38, 69, -58, S('composter', level=5)); w.set(39, 69, -58, 'water_cauldron[level=3]')
    # 3 the carpenter's timber
    for i, (x, z, n, ax) in enumerate(((47, -61, 5, 'z'), (48, -61, 5, 'z'))): w.fill(x, 69, z, x, 69 + (i == 0), z + n, S(('stripped_oak_log', 'stripped_spruce_log')[i], axis='z'))
    for z in range(-61, -56, 2): w.set(47, 71, z, S('spruce_slab'));
    F.table(w, 52, 69, -58, 'south', 3, 1, 'spruce', 'trestle'); w.fill(51, 70, -58, 53, 70, -58, S('oak_slab')); w.item_display(52.3, 70.62, -57.6, 'minecraft:iron_axe', .8, 40, 90)
    put(w, 52.5, 69, -60.6, 'across_coffin', 90, .8); put(w, 52.7, 69.55, -61.4, 'across_coffin', 82, .62)
    w.barrel(53, 69, -56, 'up')
    # 5 the clock man's yard: a sundial that has been corrected by hand
    w.clear(73, 69, -59, 75, 69, -57); w.set(74, G, -58, 'polished_andesite'); A.floor(w, 73, -59, 75, -57, G, 'cemento'); w.set(74, 69, -58, 'andesite_wall'); w.set(74, 70, -58, S('smooth_stone_slab')); w.block_display(74.5, 70.5, -57.5, 'gold_block', (.05, .42, .3), 0); w.block_display(74.5, 70.5, -57.5, 'smooth_quartz', (.8, .02, .8))
    for i in range(12): a = i * math.pi / 6; w.block_display(74.5 + .33 * math.sin(a), 70.52, -57.5 - .33 * math.cos(a), 'black_concrete', (.05, .01, .05))
    w.sign(75, 69, -59, ['日晷', '慢了四分', '已扳正'], rot=2, wood='spruce'); F.chicken_coop(w, 77, 69, -61, 'west', 'oak', 3); little_tree(w, 72, -61, 'jungle', 'lime_terracotta', 4)
    # 6 dyeing: pots, felt on the line, two sheep that are no longer white
    for x, z, c in ((86, -56, 'red_concrete'), (86, -58, 'yellow_concrete'), (84, -56, 'purple_concrete')): w.set(x, G, z, 'cobblestone'); w.set(x, 69, z, 'cauldron'); w.block_display(x + .5, 69.86, z + .5, c, (.76, .05, .76))
    line_of(w, 80.5, 87.4, -57.5, 69, [(81.3 + i * .92, .8, 1.3, s + '_wool') for i, s in enumerate(('red', 'yellow', 'white', 'purple', 'pink', 'light_blue', 'orange'))], 2.8); line_of(w, 80.5, 87.4, -60.5, 69, [(81.6 + i * 1.05, .9, 1.1, s + '_wool') for i, s in enumerate(('magenta', 'white', 'black', 'black', 'black', 'yellow'))], 2.8)
    for z in (-58, -61):
        for x in (80, 87): w.is_air(x, 69, z) and w.fill(x, 69, z, x, 71, z, 'spruce_fence')
    w.animal(82.4, 69, -55.6, 'sheep', 150, '{Color:6b}'); w.animal(83.6, 69, -61.4, 'sheep', 60, '{Color:4b,Age:-2000000000}')
    # 7 batteries and the pole
    A.pole(w.frame(94, G, -57, 1), 8, 'telegrafo'); w.fill(89, 69, -57, 90, 69, -57, 'spruce_planks')
    for i in range(4): w.block_display(89.3 + i * .46, 70, -56.5, 'light_blue_stained_glass', (.3, .5, .3)); w.block_display(89.3 + i * .46, 70.02, -56.5, 'copper_block', (.12, .56, .12))
    little_tree(w, 90, -60, 'azalea', 'green_wool', 4); A.rope(w, (94.5, 77.4, -56.5), (93.5, 73.6, -45.6), .3, 'black_concrete', .035)
    # 8 firewood, a donkey with flour, the well
    for i in range(3): w.fill(101 + i % 2, 69 + (i > 1), -61, 101 + i % 2, 69 + (i > 1), -57, S('spruce_log', axis='x'))
    w.fill(102, 70, -60, 102, 70, -58, S('oak_log', axis='x')); w.set(100, 69, -58, S('oak_log')); w.item_display(100.5, 70.3, -57.5, 'minecraft:iron_axe', .8, 20, 0)
    w.animal(98.4, 69, -57.4, 'donkey', 200, '{ChestedHorse:1b,Tame:1b}'); w.set(97, 69, -60, S('composter', level=7)); [F.sack(w, 97.6 + i * .8, 69, -61.3 + .3 * (i % 2), 'flour' if i % 2 else 'closed', 1.) for i in range(3)]


def hut(w):
    """On the lane behind the magistrate: the man who ran from the sickness of no sleep and has come back for the king's funeral."""
    x0, x1, z0, z1, fl = 29, 35, -62, -56, 68
    w.fill(x0, G, z0, x1, G, z1, 'packed_mud'); w.clear(x0 - 1, 69, z0 - 1, x1 + 1, 84, z1 + 1)
    room(w, x0 + 1, z0 + 1, x1 - 1, z1 - 1, fl, 3, ('packed_mud', ['packed_mud', 'mud_bricks', 'brown_mushroom_block'], 'packed_mud'), 'tierra')
    w.clear(x0 + 1, 72, z0 + 1, x1 - 1, 72, z1 - 1)
    for a, b in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)): w.fill(a, 69, b, a, 72, b, 'stripped_spruce_log')
    A.wall(w, x0, z0, x1, z0, 69, 4, 'bahareque', 'barro', .5, 'n', posts=3); A.wall(w, x0, z1, x1, z1, 69, 4, 'bahareque', 'barro', .5, 's', posts=3)
    A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], 73, 'palma', 1)
    w.fill(x0 + 1, 72, -59, x1 - 1, 72, -59, S('stripped_spruce_log', axis='x')); w.clear(32, 69, z0, 32, 70, z0); w.door(32, 69, z0, 'south', 'spruce', open=True); w.set(30, 70, z0, S('spruce_trapdoor', facing='north', open=True)); w.clear(34, 70, z1, 34, 70, z1); w.set(34, 70, z1, S('spruce_trapdoor', facing='south', half='bottom', open=True))
    w.clear(x0, 70, -59, x0, 70, -59)


# ================================================================== more small models for the rooms
def models_b():
    mc = lambda n: f'minecraft:block/{n}'; r = np.random.default_rng(12)
    # herbs tied head down
    for name, leaf, bloom in (('a', 'azalea_leaves', 'yellow_wool'), ('b', 'spruce_leaves', 'purple_wool'), ('c', 'moss_block', 'white_wool')):
        els = [rp.box((7.6, 13, 7.6), (8.4, 16, 8.4), '#s'), rp.box((7, 11.6, 7), (9, 13, 9), '#s')]
        for i in range(9): a = i * 2.4; u, v = 8 + 1.6 * math.cos(a), 8 + 1.6 * math.sin(a); l = 6 + r.uniform(0, 4); els += [rp.box((u - .9, 12 - l, v - .9), (u + .9, 12, v + .9), '#l'), rp.box((u - 1.1, 11.2 - l, v - 1.1), (u + 1.1, 12.6 - l, v + 1.1), '#f' if i % 3 else '#l')]
        _write(f'across_bunch_{name}', els, {'s': mc('stripped_oak_log'), 'l': mc(leaf) if leaf == 'moss_block' else mc('moss_block') if leaf == 'azalea_leaves' else mc('green_wool'), 'f': mc(bloom)})
    # what was left of the crockery
    els = []
    for i in range(26):
        x, z = r.uniform(-6, 21), r.uniform(-4, 19); a = [-45, -22.5, 22.5, 45, 22.5][i % 5]; s = r.uniform(1.2, 3.4); els.append(rp.box((x, .05 + .02 * i, z), (x + s, .5 + .02 * i, z + s * .7), ('#w', '#w', '#b')[i % 3], rot=('y', a, (x, 0, z))))
    for x, z, a in ((3, 5, 22.5), (12, 10, -22.5), (7, 14, 45)): els += [rp.box((x, 0, z), (x + 4.4, 2.6, z + .5), '#w', rot=('y', a, (x, 0, z))), rp.box((x + .6, 0, z + .5), (x + 3, 1.6, z + 1), '#b', rot=('y', a, (x, 0, z)))]
    _write('across_shards', els, {'w': mc('white_concrete'), 'b': mc('light_blue_glazed_terracotta')})
    # boots, hourglass, wheels of a clock, loose papers, shavings
    b = []
    for x, a in ((3.4, 0), (9.4, 22.5)): b += [rp.box((x, 0, 2), (x + 3.4, 1, 12), '#d', rot=('y', a, (x, 0, 8))), rp.box((x + .2, 1, 6.6), (x + 3.2, 3.6, 11.6), '#l', rot=('y', a, (x, 0, 8))), rp.box((x + .2, 1, 2.2), (x + 3.2, 9, 6.6), '#l', rot=('y', a, (x, 0, 8))), rp.box((x, 7.6, 2), (x + 3.4, 9.2, 6.8), '#d', rot=('y', a, (x, 0, 8)))]
    _write('across_boots', b, {'l': mc('brown_terracotta'), 'd': mc('black_terracotta')})
    _write('across_hourglass', [rp.box((3, 0, 3), (13, 1.4, 13), '#w'), rp.box((3, 14.6, 3), (13, 16, 13), '#w'), *(rp.box((a, 1.4, c), (a + 1, 14.6, c + 1), '#w') for a, c in ((3.4, 3.4), (11.6, 3.4), (3.4, 11.6), (11.6, 11.6))), rp.box((5, 1.4, 5), (11, 6, 11), '#g'), rp.box((6.6, 6, 6.6), (9.4, 10, 9.4), '#g'), rp.box((5, 10, 5), (11, 14.6, 11), '#g'), rp.box((5.6, 1.4, 5.6), (10.4, 3.8, 10.4), '#s'), rp.box((5.6, 10.2, 5.6), (10.4, 11.4, 10.4), '#s')],
           {'w': mc('stripped_dark_oak_log'), 'g': mc('glass'), 's': mc('sand')})
    els = []
    for i, (x, z, q) in enumerate(((2, 3, 4.4), (9, 2, 3), (12.6, 8, 3.6), (5, 10, 5), (10.6, 13, 2.4), (0, 12, 2), (15, 14, 2.2))):
        for a in (0, 22.5, 45, -22.5): els.append(rp.box((x - q / 2, .1 * i, z - q / 6), (x + q / 2, .1 * i + .7, z + q / 6), '#g' if i % 3 else '#c', rot=('y', a, (x, 0, z)))); els.append(rp.box((x - q / 6, .1 * i, z - q / 2), (x + q / 6, .1 * i + .7, z + q / 2), '#g' if i % 3 else '#c', rot=('y', a, (x, 0, z))))
        els.append(rp.box((x - .4, .1 * i, z - .4), (x + .4, .1 * i + 1.6, z + .4), '#i'))
    _write('across_gears', els, {'g': mc('gold_block'), 'c': mc('copper_block'), 'i': mc('iron_block')})
    im = np.full((16, 16, 4), 255, np.uint8); im[..., :3] = (240, 232, 208)
    for y in range(2, 15, 2): im[y, 2:int(8 + 6 * r.random()), :3] = (90, 86, 100)
    rp.texture('block/across_letter', im)
    _write('across_papers', [rp.box((x, .05 + .06 * i, z), (x + 5, .1 + .06 * i, z + 6.6), '#p', 'up north south west east', rot=('y', a, (x + 2, 0, z + 3)), uv={'up': [0, 0, 16, 16]}) for i, (x, z, a) in enumerate(((1, 1, 22.5), (6, 3, -22.5), (3, 7, 45), (9, 8, 0), (0, 9, -45), (10, 1, 22.5)))], {'p': 'macondo:block/across_letter'})
    els = []
    for i in range(30): x, z = r.uniform(0, 15), r.uniform(0, 15); els.append(rp.box((x, .03 * i % .8, z), (x + 2.2, .03 * i % .8 + r.uniform(.4, 1.4), z + .5), '#s', rot=('y', [-45, -22.5, 0, 22.5, 45][i % 5], (x, 0, z))))
    _write('across_shavings', els, {'s': mc('birch_planks')})
    # a wreath of black felt for the king
    els = []
    for i in range(12):
        a = i * math.pi / 6; cx, cy = 8 + 13 * math.cos(a), 8 + 13 * math.sin(a); k = 1.05 if i % 2 else 1.3
        els += [rp.box((cx - 4 * k, cy - 4 * k, 6.6), (cx + 4 * k, cy + 4 * k, 7.4), '#l', rot=('z', 45 if i % 2 else 22.5, (cx, cy, 7)))]
        for e in ((-3, -1.2, 3, 1.2, 0, .8, 0), (-1.2, -3, 1.2, 3, .02, .82, 0), (-3, -1.2, 3, 1.2, -.02, .7, 45), (-1.2, -3, 1.2, 3, .01, .72, 45), (-1.7, -1.7, 1.7, 1.7, .8, 1.5, 22.5)): els.append(rp.box((cx + e[0] * k, cy + e[1] * k, 7.5 + e[4]), (cx + e[2] * k, cy + e[3] * k, 7.5 + e[5]), '#v' if i == 3 else '#k', rot=('z', e[6], (cx, cy, 8)) if e[6] else None))
        els.append(rp.box((cx - .9 * k, cy - .9 * k, 9), (cx + .9 * k, cy + .9 * k, 9.8), '#g' if i != 3 else '#y'))
    els += [rp.box((2, -14, 8.6), (5.6, -5, 8.9), '#v', rot=('z', -22.5, (4, -5, 8.6))), rp.box((10.4, -14, 8.6), (14, -5, 8.9), '#v', rot=('z', 22.5, (12, -5, 8.6)))]
    _write('across_wreath', els, {'k': mc('black_wool'), 'g': mc('gray_wool'), 'l': mc('green_terracotta'), 'v': mc('purple_wool'), 'y': mc('yellow_wool')})
    # show globes for the pharmacy window
    for k, c in (('r', 'red'), ('g', 'lime'), ('b', 'light_blue')):
        _write(f'across_globe_{k}', [rp.box((4, 0, 4), (12, 1.4, 12), '#g'), rp.box((6.6, 1.4, 6.6), (9.4, 4, 9.4), '#g'), rp.box((3, 5, 3), (13, 13, 13), '#c'), rp.box((4.4, 4, 4.4), (11.6, 14.4, 11.6), '#c'), rp.box((6.8, 14.4, 6.8), (9.2, 19, 9.2), '#c'), rp.box((6.2, 19, 6.2), (9.8, 21.4, 9.8), '#g')], {'g': mc('gold_block'), 'c': mc(f'{c}_stained_glass')})


# ================================================================== small things used in many rooms
def note(c, x, y, z, face, lines, wd=.7, h=.5, scale=.3, color='#2b2838', paper='smooth_sandstone', dx=0., dy=0., tilt=0):
    """Paper on the wall behind the cell (x, y, z), its middle in the middle of the cell (dx, dy move it), with short Chinese lines."""
    f = F._f(c, x, y, z, face); n = len(lines); scale *= 1.5; wd = max(wd * 1.25, .235 * scale * max(map(len, lines)) + .1); h = max(h * 1.2, .25 * scale * n + .1)
    f.block_display(.5 + dx, .5 + dy - h / 2, .034, paper, (wd, h, .02), extra='{view_range:.6f}')
    f.text(.5 + dx, .5 + dy - n * .25 * scale / 2, .052, lines, scale, color=color, extra='{view_range:.5f}')


def T(c, x, y, z, name, size, yaw=0, vr=.6, hang=False): F.prop(c, x, y, z, name, size, yaw, hang, vr)
def I(c, x, y, z, item, s=.4, yaw=0, vr=.35): c.item_display(x, y + .02, z, item if ':' in item else 'minecraft:' + item, s, yaw, 90, extra='{view_range:%.2ff}' % vr)       # lies flat
def B(c, x, y, z, state, s, yaw=0, pitch=0, vr=.5): c.block_display(x, y, z, state, s, yaw, pitch, extra='{view_range:%.2ff}' % vr)


def hatpeg(c, x, y, z, face, hat, dx=0., s=.5):
    """A hat on a peg in the wall behind the cell; y = height of the peg."""
    f = F._f(c, x, 0, z, face); f.block_display(.5 + dx, y, .06, 'stripped_oak_log', (.04, .04, .14), extra='{view_range:.3f}')
    if hat: f.prop(.5 + dx, y - .06, .06 + .11 * s / .46, f'hat_{hat}', s, 0, 78, extra='{view_range:.6f}')


def shelf(c, x, y, z, face, items, wood='spruce'): F.shelf(c, x, y, z, face, items, wood)


def carpet_petals(w, x, y, z, s=.8, yaw=0): put(w, x, y + .01, z, 'across_scatter_small', yaw, s, vr=.5)


# ================================================================== rooms: the magistrate
def rooms_magistrate(w):
    y = 69; P = lambda *a, **k: people.put(w, *a, **k)
    F.table(w, 32, y, -34, 'south', 3, 1, 'dark_oak'); F.chair(w, 32, y, -35, 'south', 'cane', yaw=24); F.oil_lamp(w, 33.6, y + 1.05, -33.7)
    B(w, 31.9, y + 1.052, -33.45, 'blue_concrete', (.42, .012, .3), 20); B(w, 32.15, y + 1.053, -33.62, 'blue_concrete', (.2, .012, .3), -35); w.item_display(31.62, y + 1.12, -33.6, 'minecraft:ink_sac', .3, 60, 90); w.item_display(32.0, y + 1.09, -33.3, 'minecraft:feather', .4, 15, 90)
    put(w, 32.7, y + 1.06, -33.45, 'across_papers', 20, .55, vr=.5); w.block_display(33.05, y + 1.05, -33.72, 'bell[attachment=floor]', .3, extra='{view_range:.4f}')
    w.prop(32.5, 71.12, -35.93, 'across_shield', 1.05, 0, extra='{view_range:.8f}')
    # the flag of the republic in the corner
    B(w, 29.35, y, -35.6, 'stripped_oak_log', (.06, 2.7, .06)); [B(w, 29.72, y + 1.35 + h, -35.55, s, (.68, d, .03), 12) for h, d, s in ((.5, .5, 'yellow_wool'), (.25, .25, 'blue_wool'), (0, .25, 'red_wool'))]
    # three blues to choose from, and the answer
    for i, s in enumerate(('blue_concrete', 'light_blue_concrete', 'light_blue_wool')):
        f = F._f(w, 29, y, -33, 'east'); f.block_display(-.35 + i * .62, 1.0, .02, s, (.5, .62, .02), extra='{view_range:.6f}'); f.block_display(-.45 + i * .62, .72 + .08 * i, .021, s, (.05, .3, .02), extra='{view_range:.4f}'); f.block_display(-.2 + i * .62, .8, .021, s, (.06, .22, .02), extra='{view_range:.4f}')
    note(w, 29, 71, -33, 'east', ['第一号命令', '全镇房屋', '一律刷蓝'], .72, .5, .27, dx=-.05, dy=-.1); note(w, 29, 71, -34, 'east', ['不刷。', '何·阿·布'], .5, .32, .27, '#7a1f1f', dx=.12, dy=-.16)
    for i, s in enumerate(('blue_concrete', 'light_blue_concrete')): w.set(29, y, -35 + 0 * i, 'cauldron') if i else None; B(w, 29.5, y + .86, -34.5, s, (.76, .05, .76)) if i else None
    # what happened a minute ago: he was carried out by the lapels
    w.prop(31.9, y + .27, -32.1, 'bentwood_chair', .65, 200, 90, extra='{view_range:.6f}'); w.prop(30.35, y + .16, -31.2, 'hat_panama', .62, 30, 14, extra='{view_range:.6f}')
    for dx in (0, .34): B(w, 31.15 + dx, y + .004, -32.0, 'black_terracotta', (.05, .012, 2.4), 6);
    # hammock, map, law books
    F.hammock(w, 34, y, -34, 'west', 'white', 5); A.rope(w, (34.5, 70.42, -31), (34.5, 70.6, -30.02), 0, 'white_wool', .04); w.painting(35, 70, -34, 'west', 'macondo:map_of_macondo')
    shelf(w, 34, 71, -36, 'south', ['book', 'writable_book', None], 'dark_oak'); shelf(w, 35, 71, -36, 'south', ['book', 'book', 'paper'], 'dark_oak'); T(w, 35.5, 70.0, -35.55, 'suitcase', .6, -20); w.set(35, y, -36, S('barrel', facing='up')); F.wall_lamp(w, 31, 71, -36, 'south', 'oil'); F.lamp(w, 31, 71, -33, 9); F.lamp(w, 34, 71, -32, 7)
    # the six soldiers and their boots
    F.straw_mat(w, 31, y, -41, 'south', 'gray'); F.straw_mat(w, 32, y, -41, 'south', 'brown'); F.straw_mat(w, 33, y, -41, 'south', 'green'); F.straw_mat(w, 34, y, -41, 'south', 'gray'); F.straw_mat(w, 35, y, -41, 'south', 'blue'); F.straw_mat(w, 30, y, -38, 'north', 'gray')
    pb.put(w, 35.35, y, -38.6 + .8, 'rifles_stack', 20); [hatpeg(w, 31 + i, 71.2, -38, 'north', 'kepi' if i != 1 else None, .3 * (i % 2), .42) for i in (0, 1, 3, 4)]
    note(w, 29, 70, -39, 'east', ['放靴子处', '六双', '（在路上）'], .7, .5, .27, dy=.42); w.set(29, 70, -39, S('spruce_shelf', facing='east'), {'Items': []}); w.set(29, 70, -39, 'air'); f = F._f(w, 29, y, -39, 'east'); f.block_display(.5, .3, .16, 'spruce_planks', (1.5, .05, .3), extra='{view_range:.6f}'); f.block_display(.5, .7, .16, 'spruce_planks', (1.5, .05, .3), extra='{view_range:.6f}')
    w.set(35, y, -39, S('barrel', facing='up')); pb.put(w, 35.45, y + 1, -38.55, 'dominoes', 30); w.set(29, y, -41, S('spruce_slab')); T(w, 29.5, y + .5, -40.5, 'candlestick', .34); F.lamp(w, 32, 71, -40, 8); F.lamp(w, 30, 71, -39, 6); F.pot(w, 34.4, y, -38.3, .5)


# ------------------------------------------------------------------ pharmacy
def rooms_pharmacy(w):
    y = 70; P = lambda *a, **k: people.put(w, *a, **k)
    Q.put(w, 39.25, y, -35.62, 'apothecary1', 0, 1.2); Q.put(w, 41.75, y, -35.62, 'apothecary2', 0, 1.2); Q.put(w, 38.38, y, -33.75, 'apothecary3', 270, 1.2); H.bar(w, 38, -36, 42, -36, y, y + 2); H.bar(w, 38, -35, 38, -33, y, y + 2)
    F.counter(w, 40, y, -33, 'south', 4, 'pale_oak', (1,)); F.scales(w, 41.6, y + 1.1, -32.5); F.cash_register(w, 42.45, y + 1.1, -32.5, 'south')
    Q.put(w, 39.45, y + 1.1, -32.55, 'mortar', 20, .62); put(w, 40.1, y + 1.1, -32.5, 'across_jar0', -6, .34, vr=.7)
    T(w, 40.75, y + 1.1, -32.7, 'snake', .3, 20, .5); B(w, 40.75, y + 1.08, -32.7, 'glass', (.42, .5, .42), vr=.6)
    P(40.45, y, -34.5, 'mercedes_pharmacist', 8, hand='{id:"minecraft:book",count:1}')
    # window: three globes of coloured water, seen from the street
    put(w, 39.35, y, -29.55, 'across_globe_g', 0, .62); put(w, 40.55, y, -29.5, 'across_globe_r', 0, .72); F.lamp(w, 39, 72, -30, 12); F.lamp(w, 40, y, -30, 10) if w.is_air(40, y, -30) else None
    w.painting(44, 71, -33, 'west', 'macondo:anatomy_chart'); F.chair(w, 44, y, -34, 'west', 'bentwood'); F.chair(w, 44, y, -32, 'west', 'bentwood'); T(w, 44.5, y + .52, -31.5, 'book_stack', .4, 200); w.prop(44.45, y + .62, -33.55, 'hat_vueltiao', .55, -80, 6, extra='{view_range:.6f}')
    note(w, 44, 71, -32, 'west', ['头疼粉', '他买得最多', '他头不疼'], .62, .46, .26, dy=-.1)
    F.chandelier(w, 42, 73, -34, 'electric', 0)
    c = w.frame(39, 73, -31); T(w, 40.2, 72.95, -31.6, 'crocodile', 1.9, 70, .8, hang=True); [A.rope(w, (40.2 + dx, 74, -31.6 + dz), (40.2 + dx, 73.0 - .15, -31.6 + dz), 0, 'gray_concrete', .02) for dx, dz in ((.42, .15), (-.45, -.16))]
    carpet_petals(w, 42.9, y, -30.4, .9, 40); carpet_petals(w, 43.4, y, -31.5, .6, 120); [F.lamp(w, *q, 8) for q in ((39, 73, -35), (43, 73, -31), (43, 73, -36))]; F.plant(w, 44, y, -36, 'fern', 1.5)
    # the still room
    F.table(w, 38, y, -41, 'east', 3, 1, 'spruce', 'trestle'); T(w, 38.55, y + 1.05, -41.5, 'alembic', .95, -90); T(w, 38.5, y + 1.05, -40.3, 'retort_stand', .7, -90); F.flasks(F._f(w, 38, y, -41, 'east'), -.6, 1.06, .5, 3, .6)
    f = F._f(w, 41, y, -43, 'south'); F.shelf_row(w, 40, y + 1, -43, 'south', 3, 2, 'spruce', (F.bottle(0x3a7d5a), F.bottle(0xb0402a), F.bottle(0xd8b040), 'honey_bottle', 'glass_bottle', 'decorated_pot'), .95); w.set(39, y, -43, 'air')
    F.table(w, 41, y, -41, 'south', 2, 1, 'pale_oak', 'stone'); w.block_display(41.35, y + 1.02, -40.5, 'decorated_pot', .34, extra='{view_range:.5f}'); B(w, 41.35, y + 1.2, -40.5, 'bone_block[axis=y]', (.06, .42, .06), 0, 20)
    for i in range(14): a = i * 1.3; B(w, 42.1 + .035 * i % .4, y + 1.02 + .05 * (i % 3 == 0), -40.7 + .2 * math.sin(a) + .2, 'white_concrete', .055)
    note(w, 42, 71, -39, 'north', ['糖丸', '不管用', '但是甜'], .56, .46, .27, dy=.1); shelf(w, 40, 71, -39, 'north', ['sugar', 'sugar', 'bowl']); shelf(w, 41, 71, -39, 'north', [F.bottle(0x5a2f7a), 'glass_bottle', F.bottle(0x2a6fb0)]); w.set(39, y, -39, S('barrel', facing='up')); put(w, 39.5, y + 1, -38.5, 'across_jar2', 160, .5); F.sack(w, 40.6, y, -38.5, 'salt', .9); F.sack(w, 41.5, y, -38.55, 'closed', .85, 30)
    for i, (x, z, k) in enumerate(((39.3, -42.2, 'a'), (40.1, -40.2, 'b'), (40.9, -42.3, 'c'), (42.2, -39.4, 'a'), (43.3, -42.4, 'b'), (42.9, -40.8, 'c'), (39.4, -39.3, 'c'), (41.6, -41.6, 'b'))): put(w, x, 73.02 - .02 * (i % 2), z, f'across_bunch_{k}', 30 * i, .95, vr=.6)
    w.pot(42, 71, -44, 'fern') if w.name(42, 70, -44) != 'air' else None; w.animal(43.4, y, -42.4, 'cat', 160, '{variant:"minecraft:black",Sitting:1b}'); F.wall_lamp(w, 44, 72, -41, 'west', 'oil'); F.lamp(w, 41, 73, -41, 9); F.lamp(w, 43, 73, -43, 7)
    # her room: a packed suitcase and somebody else's letters
    bunk(w, 38, y, -52, 'east', 'bed_wood:sky:sprig:white'); H.put(w, 41.0, y, -52.55, 'dresser:white:toilet', 0); H.bar(w, 40, -53, 41, -53, y)
    F.table_round(w, 41, y, -50, 'dark_oak'); F.chair(w, 40, y, -50, 'east', 'bentwood'); put(w, 41.5, y + .94, -49.5, 'across_papers', 60, .5, vr=.5); T(w, 41.3, y + .94, -49.8, 'candlestick', .3)
    T(w, 39.4, y, -48.75 + .2, 'suitcase', .7, 170); note(w, 38, 71, -49, 'north', ['行李', '收好三年了'], .6, .32, .26, dy=.1); shelf(w, 38, 71, -50, 'east', ['book', 'book', None], 'pale_oak')
    F.wall_lamp(w, 38, 71, -51, 'east', 'sconce'); F.lamp(w, 40, 72, -51, 9); w.set(38, y, -50, 'air'); T(w, 38.45, y, -49.5, 'chamberpot', .34)


# ------------------------------------------------------------------ the carpenter, in the same rooms, much later
def rooms_carpenter(w):
    y = 70; r = w.rng; P = lambda *a, **k: people.put(w, *a, **k)
    fl = [n for n in ('white_concrete', 'black_concrete', 'polished_blackstone', 'smooth_quartz', 'quartz_block', 'black_terracotta')]
    for x in range(47, 54):
        for z in range(-36, -30):
            if A.noise(np.array([x]), np.array([0]), np.array([z]), 2.4, 55)[0] > .47: w.set(x, 69, z, S(('spruce_planks', 'oak_planks', 'stripped_spruce_wood[axis=x]', 'coarse_dirt')[int(r.choice(4, p=[.45, .35, .15, .05]))]))
    for x in range(49, 54):                                                       # pale oblongs on the wall where shelves of jars once stood
        for h in (71, 72): w.set(x, h, -37, 'stripped_warped_hyphae' if (x + h) % 5 else 'warped_planks')
        w.set(x, 73, -37, 'mushroom_stem')
    F.workbench(w, 51, y, -36, 'south', 3); put(w, 52.5, y, -35.2, 'across_shavings', 0, .9); put(w, 50.6, y, -34.4, 'across_shavings', 60, 1.1); put(w, 52.2, y + .01, -34, 'across_shavings', 130, .9); put(w, 48.6, y, -32.4, 'across_shavings', 20, .8)
    w.set(53, y, -36, S('barrel', facing='up')); put(w, 53.45, y + 1, -35.5, 'across_jar0', -12, .5); [B(w, 53.35 + .06 * i, y + 1.44, -35.52 + .03 * (i % 2), 'iron_block', (.02, .22, .02), 0, 8 * (i - 2), .4) for i in range(5)]
    P(50.6, y, -34.62, 'townsman_b', 176, hand='{id:"minecraft:iron_axe",count:1}')
    # a cradle and a coffin out of one plank
    F.crib(w, 53, y, -34, 'west', 'light_gray', False); B(w, 49.6, y, -33.1, 'stripped_spruce_log[axis=z]', (.1, .55, .7)); B(w, 51.6, y, -33.1, 'stripped_spruce_log[axis=z]', (.1, .55, .7)); put(w, 50.35, y + .55, -33.1, 'across_coffin', 90, .72)
    note(w, 53, 71, -33, 'west', ['摇篮 十二', '棺材 十二', '同一块板'], .66, .5, .26, dy=.25); note(w, 47, 71, -32, 'east', ['从前是药房？', '没听说过'], .74, .36, .27, dy=.1)
    # planks against the wall, a door nobody fetched, saws
    for i, (z, l, s) in enumerate(((-35.6, 2.9, 'oak_planks'), (-35.25, 2.6, 'spruce_planks'), (-34.9, 3.1, 'birch_planks'), (-34.5, 2.5, 'mangrove_planks'), (-34.1, 2.8, 'oak_planks'))): w.block_display(47.52, y, z, s, (.06, l, .3), 90, -9, extra='{view_range:.7f}')
    for i, x in enumerate((49.3, 52.8)): w.prop(x, 73.35, -32.0, 'bentwood_chair', .65, 40 + 120 * i, 180, extra='{view_range:.6f}'); A.rope(w, (x, 74, -32.0), (x, 73.6, -32.0), 0, 'white_wool', .03)
    F.wall_lamp(w, 47, 72, -33, 'east', 'lantern'); w.set(50, 73, -35, S('lantern', hanging=True)); w.fill(50, 74, -36, 50, 74, -31, S('stripped_spruce_log', axis='z')); [F.lamp(w, *q, 8) for q in ((52, 73, -32), (48, 73, -35))]
    B(w, 51.4, y, -29.6, 'oak_planks', (.7, .06, .5), 10); w.animal(52.3, y + .02, -29.6, 'cat', 0, '{variant:"minecraft:tabby",Sitting:1b}')
    carpet_petals(w, 48.7, y, -30.6, .9, 10); carpet_petals(w, 49.2, y, -31.8, .6, 80)
    # store: what is ready
    for i, (x, s, a) in enumerate(((53.62, .95, 0), (53.6, .72, 0), (53.62, .5, 0))): z = -42.4 + i * 1.15; w.prop(x, y + (16 / 16 + .02) * s * .98 + .02, z, 'across_coffin', s, 90, -90, extra='{view_range:.7f}')
    note(w, 53, 72, -40, 'west', ['大 中 小', '按身高付钱'], .72, .36, .27, dy=.2)
    for i in range(3): F.chair(w, 47, y, -43 + i * 1, 'east', ('ladder', 'cane', 'ladder')[i], 'spruce') if i != 1 else None
    F.table(w, 50, y, -42, 'south', 3, 1, 'oak'); w.prop(49.6, y + 1.06 + .58 * .98, -41.5, 'bentwood_chair', .65, 30, 180, extra='{view_range:.6f}'); put(w, 50.7, y + 1.06, -41.5, 'across_papers', 10, .6, vr=.5); T(w, 51.2, y + 1.06, -41.45, 'coffee_cup', .2); I(w, 50.3, y + 1.08, -41.3, 'iron_hoe', .5, 30)
    F.table(w, 48, y, -40, 'south', 1, 1, 'oak', 'trestle'); w.set(47, y, -39, S('barrel', facing='up')); F.sack(w, 47.5, y + 1, -38.5, 'closed', .6)
    for k, x in enumerate((49.6, 50.3, 51.0)): w.block_display(x, y, -38.12, ('dark_oak_door[half=lower]', 'spruce_door[half=lower]', 'oak_door[half=lower]')[k], (.8, 1.05, .8), 180, 0, extra='{view_range:.6f}'); w.block_display(x, y + 1.05, -38.12, ('dark_oak_door[half=upper]', 'spruce_door[half=upper]', 'oak_door[half=upper]')[k], (.8, 1.05, .8), 180, 0, extra='{view_range:.6f}')
    note(w, 50, 72, -39, 'north', ['三扇门', '房子还没有'], .7, .34, .27, dy=.42); put(w, 52.2, y, -40.6, 'across_shavings', 45, 1.2); w.set(50, 73, -41, S('lantern', hanging=True)); w.fill(50, 74, -43, 50, 74, -39, S('stripped_spruce_log', axis='z')); F.lamp(w, 48, 73, -40, 6); F.lamp(w, 52, 73, -42, 7)
    F.tool_rack(w, 47, 71, -41, 'east', 3, ('iron_axe', 'iron_hoe', 'shears', 'brush', 'iron_pickaxe', 'iron_shovel')); H.put(w, 47.45, y, -40.6, 'work_basket', 200); w.animal(51.9, y, -40.9, 'wolf', 200, '{variant:"minecraft:chestnut",Sitting:1b}')
    B(w, 49.24, y, -41.76, 'blue_wool', (.24, .07, .32), 14); B(w, 49.24, y + .012, -41.74, 'white_wool', (.22, .045, .31), 14); note(w, 50, 71, -43, 'south', ['垫桌脚的书', '写着拉丁文'], .72, .34, .26, dx=.1, dy=.3)
    # where he sleeps and cooks, with a jar whose name he cannot read
    F.hearth(w, 50, y, -53, 'south', False); bunk(w, 53, y, -49, 'north', 'bed_wood:brown:knit:pine:open'); F.table_round(w, 53, y, -52, 'spruce'); put(w, 53.35, y + .95, -51.4, 'across_jar4', 200, .34); T(w, 53.68, y + .95, -51.6, 'coffee_pot', .3, 90); F.chair(w, 52, y, -52, 'east', 'stool')
    note(w, 53, 71, -51, 'west', ['罐子写着字', '我拿来放盐'], .72, .34, .26, dy=.1); F.crucifix(w, 53, 71, -49, 'west', .6); F.wall_lamp(w, 53, 71, -53, 'west', 'oil'); F.lamp(w, 51, 72, -51, 8); w.set(50, y, -49, S('decorated_pot', facing='south')) ; put(w, 52.2, 72.2, -51.4, 'across_bunch_c', 0, .8, vr=.5); T(w, 52.4, y, -49.4, 'chamberpot', .34)


# ------------------------------------------------------------------ the widow: seventeen beds, one name
NUM = ('一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '十二', '十三', '十四', '十五', '十六', '十七')


def bunk(w, x, y, z, face, kind, wide=1):
    """One of the painted beds of zone_house_props with its head to the wall behind the cell (x, z), foot towards face; solid enough not to be walked through."""
    f = F._f(w, x, y, z, face); H.put(f, .5 * wide, 0, 1.05, kind, 0); H.bar(f, 0, 0, wide - 1, 1, 0); return f


def son(w, x, y, z, face, n, kind, cross=True):
    """One rented bed with its number on the wall and the ash cross left on the pillow."""
    f = bunk(w, x, y, z, face, kind)
    if cross: f.prop(.5, .88 if 'wood' in kind else .82, .34, 'ash_cross', .34, 0, -90, extra='{view_range:.5f}')
    f.block_display(.5, 1.6, .035, 'stripped_oak_wood', (.86, .24, .03), extra='{view_range:.5f}'); f.text(.5, 1.63, .068, '奥雷里亚诺·' + NUM[n - 1], .38, color='#2b2838', extra='{view_range:.4f}')
    return f


def stand(w, x, y, z, face, kind='candle:walnut'):
    """Night table between two beds: candle, pills, bible, water or none."""
    f = F._f(w, x, y, z, face); H.put(f, .5, 0, .32, 'nightstand:' + kind, 0); H.bar(f, 0, 0, 0, 0, 0)


def rooms_widow(w):
    y, u = 70, 75; r = w.rng; P = lambda *a, **k: people.put(w, *a, **k)
    # passage: seventeen pegs, sixteen hats that nobody came back for
    hats = ['straw', 'vueltiao', 'panama', 'straw', 'ribbon_straw', 'straw', 'vueltiao', 'panama', 'straw', 'straw', 'vueltiao', 'straw', 'panama', 'straw', 'vueltiao', 'straw']; k = 0
    for h in (71.95, 72.75):
        for z in (-36, -35, -33, -32, -31):
            if k < 16 and not (h < 72.5 and z == -31): hatpeg(w, 61, h, z, 'east', hats[k], .1 * (k % 3) - .1, .46); k += 1
        for z in (-36, -35, -33, -32, -31):
            if k < 16 and not (h < 72.5 and z == -31): hatpeg(w, 63, h, z, 'west', hats[k], .1 * (k % 3) - .1, .46); k += 1
    hatpeg(w, 63, 71.95, -32, 'west', None, .3)
    w.set(62, 73, -34, S('lantern', hanging=True)); w.pot(61, y, -36, 'azalea_bush'); w.pot(63, y, -36, 'fern'); note(w, 61, 71, -32, 'east', ['客满', '全是一家人'], .66, .34, .27, dy=-.1); w.set(62, y, -31, 'air'); carpet_petals(w, 62.3, y, -30.4, 1.1, 30)
    # her parlour with ledger and key board
    F.desk(w, 56, y, -34, 'east', 'dark_oak', ('oil_lamp',), 3); F.chair(w, 57, y, -34, 'west', 'velvet', seat='red'); folk(w, 57.42, y + .56, -33.5, 'townswoman_a', 'black', 90, sit=True)
    f = F._f(w, 58, y, -36, 'south'); f.block_display(.5, 1.02, .02, 'dark_oak_planks', (2.5, 1.1, .05), extra='{view_range:.8f}'); f.text(.5, 1.98, .06, '钥 匙', .3, color='#d8b85a', extra='{view_range:.5f}')
    for i in range(17):
        a, b = i % 6, i // 6; f.block_display(-.55 + a * .42 + .1 * (b % 2), 1.84 - b * .32, .06, 'gold_block', (.03, .03, .06), extra='{view_range:.3f}')
        if i != 10: put(f, -.55 + a * .42 + .1 * (b % 2), 1.57 - b * .32, .1, 'across_key', 8 * (i % 3) - 8, .26, vr=.45)
    w.painting(56, 71, -36, 'east', 'macondo:colonel_portrait'); [B(w, 56.05, 71.95 + dy, -35.5 + dz, 'black_wool', (.03, .5, .12), 0, 0) for dy, dz in ((-.2, .42), (-.1, -.4))]
    H.put(w, 59.5, y, -31.6, 'armchair:wine:brocade:ebony', 90); Q.put(w, 56.55, y + 1.06, -32.55, 'ledger_lamp', 270, .62); F.table_round(w, 58, y, -31, 'dark_oak', 'red'); T(w, 58.35, y + .95, -30.5, 'coffee_cup', .2); T(w, 58.65, y + .95, -30.4, 'candy_animals_tray', .4, 30); F.curtains(w, 57, y, -31, 'north', 2, 3, 'red', .5)
    w.lectern(59, y, -36, 'south', '住客登记', '房东太太', ['住客登记\n\n一号：奥雷里亚诺。\n二号：同上。\n三号：同上。\n四号：同上。\n\n（写到十七号，\n墨水只用了一行的。）', '十七个人，同一位父亲，\n三十二场仗。\n\n打碎盘子四十八只，\n账寄给上校。\n\n上校回信：记我名下。', '圣灰星期三。\n神甫给他们额头画十字，\n洗了三天，洗不掉。\n枕头也洗不掉。', '后来一周之内，\n电报一封接一封。\n\n十一号的钥匙没还。\n十一号的床，我天天铺。'])
    w.set(58, 73, -33, S('lantern', hanging=True)); F.lamp(w, 57, 72, -35, 8); F.lamp(w, 58, 72, -31, 6)
    # A: the ones who play
    for z, n, b in ((-36, 1, 'bed_iron:ochre:knit'), (-34, 2, 'bed_iron:red:stripe'), (-32, 3, 'bed_iron:green:check:open')): son(w, 68, y, z, 'west', n, b)
    stand(w, 68, y, -35, 'west'); w.set(68, y, -33, S('chest', facing='west'), {'Items': []}); pb.put(w, 67.3, y + .72, -33.45, 'accordion', 200, .34)
    F.table_round(w, 65, y, -36, 'spruce'); pb.put(w, 65.5, y + .95, -35.5, 'playing_cards', 20); F.chair(w, 65, y, -35, 'north', 'hide'); F.chair(w, 66, y, -36, 'west', 'hide')
    [w.block_display(65.3 + .16 * i, y, -31.4 + .1 * (i % 2), 'green_stained_glass', (.1, .34, .1), extra='{view_range:.4f}') for i in range(5)]; put(w, 66.4, y, -31.5, 'across_boots', 30, .5, vr=.5); put(w, 66.6, y, -33.4, 'across_boots', 80, .5, vr=.5); F.curtains(w, 66, y, -31, 'north', 2, 3, 'yellow', .6, False); w.set(66, 73, -34, S('lantern', hanging=True)); F.lamp(w, 67, 72, -32, 6); note(w, 65, 71, -33, 'east', ['欠账', '四号欠三号', '三号欠四号'], .6, .46, .25)
    # B: the ones who came through the swamp
    for z, n, b in ((-46, 4, 'bed_wood:blue:stripe:pine'), (-44, 5, 'bed_wood:teal:knit:pine:open'), (-42, 6, 'bed_wood:grey:lattice:pine')): son(w, 68, y, z, 'west', n, b)
    stand(w, 68, y, -45, 'west', 'water:pine'); T(w, 68.62, y + .7, -44.3, 'goldfish', .2, 30); stand(w, 68, y, -43, 'west', 'bible:pine'); F.lamp(w, 68, 71, -43, 9)
    for i in range(3): put(w, 64.45 + .02 * i, y, -45.6 + .55 * i, 'across_boots', 95 + 8 * i, .5, vr=.5)
    [B(w, 64.6 + .5 * i, y + .004, -45.3 + .4 * i % 1.2, 'mud', (.3, .01, .16), 60 + 20 * i, 0, .4) for i in range(5)]; F.field_tools(w, 64, y, -42, 'east', 1); T(w, 64.5, y, -42.6, 'suitcase', .6, 110); w.set(66, 73, -44, S('lantern', hanging=True)); w.painting(65, 71, -46, 'south', 'macondo:flat_earth_orange'); note(w, 65, 71, -42, 'north', ['泥 请擦', '擦过也算'], .64, .34, .27)
    # the china they danced to pieces
    F.sideboard(w, 66, y, -51, 'south', 'dark_oak', 3, False); f = F._f(w, 66, y, -51, 'south'); T(w, 66.5, y + 1.02, -50.5, 'plate_setting', .5); note(w, 66, 71, -51, 'south', ['盘子：一', '碎盘：四十八'], .8, .36, .27, dy=.35)
    for x, z, a, s in ((65.4, -49.2, 20, 1.15), (66.8, -48.7, 110, 1.), (67.6, -49.8, 200, .85), (64.7, -48.4, 60, .7)): put(w, x, y + .01, z, 'across_shards', a, s, vr=.6)
    F.barrels(w, 68, y, -49, 'west', 2, 2); B(w, 64.5, y, -50.6, 'stripped_oak_log', (.05, 1.5, .05), 0, 12); B(w, 64.5, y + .02, -50.35, 'hay_block', (.36, .3, .12), 0, 0); w.set(65, 73, -49, S('lantern', hanging=True)); F.shelf_row(w, 65, y + 1, -48, 'north', 2, 2, 'dark_oak', ('bowl', 'bowl', 'glass_bottle', 'honey_bottle'), .6); F.lamp(w, 67, 72, -49, 6)
    # the kitchen that fed them
    F.stove(w, 68, y, -55, 'west', 5); F.kitchen_table(w, 65, y, -55, 'south', 2, 2); w.set(64, y, -57, S('barrel', facing='up')); F.sack(w, 64.5, y + 1, -56.5, 'rice', .7); F.water_jars(w, 65, y, -57, 'south'); F.sack(w, 66.5, y, -56.5, 'beans', .95)
    F.pot(w, 66.6, y, -53.6, .8); B(w, 66.6, y + .5, -53.6, 'orange_terracotta', (.56, .02, .56)); folk(w, 66.75, y, -54.9, 'townswoman_b', 'moss', 40, hat=False, hand='{id:"minecraft:wooden_shovel",count:1}'); T(w, 65.4, 73.0, -53.8, 'banana_stem', 1.3, 0, hang=True); put(w, 64.6, 73.02, -56.2, 'across_bunch_a', 0, .9); put(w, 66.8, 73.02, -56.7, 'across_bunch_b', 40, .9)
    note(w, 66, 71, -53, 'north', ['汤 四锅', '米 一袋', '人 十七'], .56, .48, .27); F.shelf_row(w, 65, y + 1, -53, 'north', 2, 1, 'spruce', ('bowl', 'honey_bottle', 'bread')); w.set(66, 73, -56, S('lantern', hanging=True)); F.lamp(w, 65, 72, -54, 8)
    # upstairs, the landing: seventeen candles, one still burning
    F.table(w, 63, u, -32, 'west', 2, 1, 'dark_oak', 'cloth', 'white')
    for i in range(17):
        a, b = 63.18 + .16 * (i % 5) + .04 * (i // 5 % 2), -32.86 + .47 * (i // 5) + .06 * (i % 2)
        if i == 10: w.block_display(a, u + 1.03, b, 'white_candle[lit=true]', .9, extra='{view_range:.6f}'); w.block_display(a, u + 1.03 + .36, b, 'yellow_concrete', (.05, .1, .05), 45, extra='{view_range:.6f,brightness:{sky:15,block:15}}')
        else: B(w, a, u + 1.03, b, 'white_concrete', (.07, .05 + .03 * (i * 7 % 4), .07), 0, 0, .5); B(w, a, u + 1.08 + .03 * (i * 7 % 4), b, 'black_concrete', (.015, .04, .015), 0, 0, .3)
    F.lamp(w, 63, 77, -32, 10); w.painting(63, 77, -32, 'west', 'macondo:saint_b'); note(w, 63, 76, -36, 'west', ['灭了十六根', '第十一根', '别吹'], .64, .48, .27)
    w.set(62, 78, -34, S('lantern', hanging=True)); F.chair(w, 61, u, -31, 'east', 'bentwood'); w.pot(61, u, -36, 'flowering_azalea_bush'); hatpeg(w, 61, 76.9, -32, 'east', 'straw', 0, .46)
    # C: the two who made ice
    for z, n, b in ((-36, 7, 'bed_iron:sky:stripe:made:white'), (-34, 8, 'bed_iron:mint:quilt:made:white'), (-32, 9, 'bed_iron:white:sprig:open:white')): son(w, 56, u, z, 'east', n, b)
    w.set(56, u, -35, S('barrel', facing='up')); T(w, 56.5, u + 1, -34.5, 'ice_block', .7, 15); Q.put(w, 57.5, u, -34.6, 'pail', 20, .62); stand(w, 56, u, -33, 'east', 'none:white'); [w.block_display(56.2 + .16 * i, u + .7, -32.5, s, (.1, .18, .1), extra='{view_range:.4f}') for i, s in enumerate(('pink_stained_glass', 'orange_stained_glass', 'lime_stained_glass'))]
    w.painting(58, 76, -36, 'south', 'macondo:ice_factory_poster'); F.table(w, 59, u, -32, 'west', 2, 1, 'spruce'); put(w, 59.5, u + 1.05, -31.6, 'across_papers', 0, .75, vr=.5); T(w, 59.5, u + 1.05, -32.4, 'candlestick', .34); note(w, 59, 77, -32, 'west', ['冰厂图纸', '果汁冻住了', '也能卖'], .64, .48, .26); put(w, 58.5, u, -35.6, 'across_boots', 200, .5, vr=.5); w.set(58, 78, -34, S('lantern', hanging=True)); w.fill(56, 79, -34, 59, 79, -34, S('stripped_spruce_log', axis='x')); F.lamp(w, 57, 78, -32, 6)
    # D: the muleteers
    for z, n, b in ((-36, 10, 'bed_wood:brown:check:oak'), (-34, 12, 'bed_wood:red:lattice:oak'), (-32, 13, 'bed_wood:ochre:brocade:oak:open')): son(w, 68, u, z, 'west', n, b)
    stand(w, 68, u, -35, 'west', 'candle:oak'); F.lamp(w, 68, 77, -35, 9); w.set(65, u, -36, 'hay_block'); w.item_display(65.5, u + 1.06, -35.5, 'minecraft:saddle', .9, 45, 72); w.set(68, u, -33, S('chest', facing='west'), {'Items': []}); [hatpeg(w, 65, 76.9, -33 + i, 'east', None, 0) for i in range(3)]
    for i in range(3): A.rope(w, (65.12, 76.86, -32.5 + i), (65.12, 76.86, -32.2 + i), .5 + .1 * i, 'brown_wool', .04)
    put(w, 66.3, u, -35.4, 'across_boots', 10, .5, vr=.5); T(w, 65.5, u, -32.0, 'suitcase', .62, 90); w.set(66, 78, -34, S('lantern', hanging=True)); w.fill(65, 79, -34, 68, 79, -34, S('stripped_spruce_log', axis='x')); note(w, 67, 77, -36, 'south', ['十号打呼', '十二号报数'], .7, .34, .26, dy=-.05)
    # E: the fishermen
    for x, n, b in ((64, 14, 'bed_iron:teal:lattice'), (66, 15, 'bed_iron:ochre:stripe:open'), (68, 16, 'bed_iron:white:check')): son(w, x, u, -46, 'south', n, b)
    stand(w, 65, u, -46, 'south', 'candle:pine'); stand(w, 67, u, -46, 'south', 'none:pine'); T(w, 67.5, u + .7, -45.6, 'goldfish', .24, 20); T(w, 67.2, 78.5, -42.7, 'fish_string', 1.3, 0, hang=True); w.block_display(68.7, u, -42.4, 'stripped_spruce_log', (.07, 2.9, .07), 0, -6, extra='{view_range:.6f}'); w.block_display(68.7, u + 2.2, -42.35, 'spruce_planks', (.3, .7, .05), 0, -6, extra='{view_range:.6f}')
    f = F._f(w, 66, u, -42, 'north'); [f.block_display(-.6 + .22 * i, 1.2, .03, 'white_wool', (.015, 1.3, .015), 8 - i, extra='{view_range:.4f}') for i in range(8)]; [f.block_display(.2, 1.25 + .24 * i, .03, 'white_wool', (1.7, .015, .015), extra='{view_range:.4f}') for i in range(6)]
    w.set(66, 78, -44, S('lantern', hanging=True)); w.fill(64, 79, -44, 68, 79, -44, S('stripped_spruce_log', axis='x')); put(w, 65.6, u, -43.4, 'across_boots', 130, .5, vr=.5); w.set(68, u, -42, S('barrel', facing='up')); F.lamp(w, 65, 78, -43, 6)
    # F: number seventeen, and number eleven who got away over the roofs
    son(w, 68, u, -51, 'west', 17, 'bed_iron:violet:quilt:made:brass'); son(w, 68, u, -48, 'west', 11, 'bed_iron:grey:plain:open:brass', False)
    B(w, 66.6, u, -47.4, 'white_wool', (.7, .1, .5), 15); w.clear(69, 76, -50, 69, 77, -49)
    [w.set(69, 78, z, S('spruce_planks')) for z in (-50, -49)]; w.fill(69, 75, -50, 69, 75, -49, 'spruce_planks'); A.rope(w, (68.3, u + .5, -48.2), (68.9, 76.05, -49.0), .1, 'white_wool', .09); A.rope(w, (68.9, 76.05, -49.0), (70.3, 75.6, -49.1), .05, 'white_wool', .09)
    note(w, 65, 77, -48, 'north', ['十一号', '翻墙退的房'], .74, .34, .26); T(w, 64.6, u, -50.4, 'trunk_stack', 1.1, 60); w.set(66, 78, -49, S('lantern', hanging=True)); w.fill(66, 79, -51, 66, 79, -48, S('stripped_spruce_log', axis='z')); w.block_display(66.4, u + .0, -50.6, 'stripped_oak_log', (.3, .3, .3), 20, extra='{view_range:.4f}')
    # her own room
    H.put(w, 68.0, u, -55.9, 'bed_canopy:violet:brocade:black:ebony:lilac', 0); H.bar(w, 67, -57, 68, -56, u); H.put(w, 64.95, u, -56.6, 'wardrobe:ebony:open:black:black:violet', 0); H.bar(w, 64, -57, 65, -57, u, u + 1); stand(w, 66, u, -57, 'south', 'candle:ebony'); H.put(w, 68.6, u, -52.5, 'washstand:violet', 90); H.bar(w, 68, -53, 68, -53, u); H.put(w, 66.6, 76.3, -52.03, 'altar_shelf', 180, None, 'wall'); F.chair(w, 64, u, -55, 'east', 'wicker'); w.painting(65, 76, -53, 'north', 'macondo:colonel_portrait'); T(w, 66.4, u, -53.6, 'chamberpot', .36); note(w, 68, 77, -54, 'west', ['先夫的帽子', '第十八顶'], .7, .34, .26, dy=-.42); hatpeg(w, 68, 77.6, -54, 'west', 'panama', 0, .5); w.set(66, 78, -55, S('lantern', hanging=True)); w.fill(64, 79, -55, 68, 79, -55, S('stripped_dark_oak_log', axis='x')); F.lamp(w, 65, 77, -56, 7)
    # corner under the stairs, galleries, the long table in the yard
    w.set(67, y, -38, S('barrel', facing='south')); w.set(68, y, -38, S('barrel', facing='west')); w.set(68, 71, -38, S('barrel', facing='west')); w.set(68, 72, -38, 'spruce_planks'); w.set(68, 73, -38, 'spruce_planks'); F.water_jars(w, 68, y, -40, 'west')
    w.set(62, 73, -39, S('lantern', hanging=True)); w.set(62, 73, -48, S('lantern', hanging=True)); w.set(62, 73, -56, S('lantern', hanging=True)); w.set(61, 78, -44, S('lantern', hanging=True)); w.set(61, 78, -53, S('lantern', hanging=True)); w.fill(60, 79, -44, 62, 79, -44, S('stripped_spruce_log', axis='x')); w.fill(60, 79, -53, 62, 79, -53, S('stripped_spruce_log', axis='x')); w.set(66, 73, -40, S('lantern', hanging=True))
    F.birdcage(w, 62, 78, -47, 'hanging', 0, bird=2); F.birdcage(w, 62, 73, -52, 'hanging', 0, bird=3); F.chair(w, 62, u, -51, 'west', 'wicker')
    w.fill(56, 79, -39, 62, 79, -39, S('stripped_spruce_log', axis='x')); w.set(59, 78, -39, S('lantern', hanging=True)); line_of(w, 60.6, 60.61, -41, 75, [], 2.6)


def widow_patio(w):
    """Narrow court: a table laid for seventeen under bougainvillea, a cistern, an orange tree."""
    y = 69; A.floor(w, 56, -57, 59, -42, G, 'cocina'); r = w.rng
    for x in range(56, 60):
        for z in range(-57, -41):
            if r.random() < .16: w.set(x, G, z, ('coarse_dirt', 'packed_mud', 'moss_block')[int(r.integers(3))])
    for z in range(-54, -46): w.set(57, y, z, S('spruce_slab', type='top')); w.set(58, y, z, S('spruce_slab', type='top'))
    w.fill(56, y, -54, 56, y, -47, S('spruce_stairs', facing='west')); w.fill(59, y, -54, 59, y, -47, S('spruce_stairs', facing='east'))
    for i in range(8):
        for x, a in ((57.32, 90), (58.68, -90)): T(w, x, y + 1.01, -53.5 + i, 'plate_setting', .52, a, .5)
    T(w, 58, y + 1.01, -46.25, 'plate_setting', .52, 0, .5); T(w, 58, y + 1.01, -50.2, 'soup_tureen', .5); T(w, 58, y + 1.01, -52.4, 'bread_basket', .62, 80); T(w, 58, y + 1.01, -47.8, 'coffee_pot', .34); T(w, 58, y + 1.01, -49.1, 'mango_basket', .45)
    for z in (-55, -50, -45): w.fill(56, y, z, 56, 72, z, 'spruce_fence') if z != -50 else None
    # bougainvillea on the west wall and over the table
    A.fence(w, [(55, -42), (55, -63)], 'tapia', G, sch='rosa'); w.fill(55, 72, -57, 55, 72, -43, 'mud_bricks')
    for z in (-56, -52, -48, -44): w.fill(55, 73, z, 59, 73, z, S('stripped_spruce_log', axis='x'))
    flora.bougainvillea(w, [(x, h, z) for x in range(55, 60) for z in range(-57, -42) for h in (73, 74) if r.random() < (.5 if h == 74 else .28) and (h == 74 or z % 4)], .8, 'pink'); flora.bougainvillea(w, flora.wall_cells(w, 56, 70, -56, 56, 72, -43, 'east'), .32, 'pink')
    w.set(58, 72, -48, S('lantern', hanging=True)); w.set(57, 72, -56, S('lantern', hanging=True))
    w.set(57, y, -57, 'water_cauldron[level=3]'); w.set(56, y, -57, S('decorated_pot', facing='south')); flora.shrub(w, 59, G, -57, 'fern', 1); w.pot(56, y, -43, 'flowering_azalea_bush'); w.pot(59, y, -43, 'fern')
    # back yard with the gate to the lane
    A.road(w, [(61, -59), (61, -63)], 2, 'ladrillo', G); privy(w, 67, -61, 'w'); w.set(65, y, -62, S('composter', level=6)); w.set(64, y, -59, 'water_cauldron[level=3]'); w.set(65, y, -59, S('mud_brick_slab', type='top')); line_of(w, 56.5, 60.2, -60.5, 69, [(57.2, .9, 1.4, 'white_wool'), (58.3, .9, 1.4, 'white_wool'), (59.4, .8, 1.1, 'yellow_wool')], 2.7); [w.fill(x, y, -61, x, 71, -61, 'spruce_fence') for x in (56, 60)]
    [w.animal(57.4 + i * 1.1, y, -59.4 - .8 * (i % 2), 'chicken', 70 * i, '{variant:"minecraft:warm",EggLayTime:999999}') for i in range(3)]


# ------------------------------------------------------------------ the man whose clocks agree
def dial(w, x, y, z, face, kind='round', s=.8, dx=0., dy=0.):
    """One of his clocks on the wall behind the cell; y + dy = its middle.  The carved ones came from the Arabs for macaws, so every third has kept one."""
    f = F._f(w, x, 0, z, face)
    if kind == 'long': Q.put(f, .5 + dx, y + dy, .34, 'clock_tall', 0, 1.18 * s); return
    if kind == 'house': dial.n = (dial.n + 1) % 3; Q.put(f, .5 + dx, y + dy - .12, 0, 'clock_' + ('macaw', 'leaves', 'house')[dial.n], 0, .95 * s, 'wall'); return
    Q.put(f, .5 + dx, y + dy, 0, 'clock_brass', 0, 1.1 * s, 'wall')


dial.n = 0


def rooms_clocks(w):
    y = 70; P = lambda *a, **k: people.put(w, *a, **k)
    # parlour: twenty-two clocks, one opinion
    for x, s in ((74, 1.05), (77, 1.0)): dial(w, x, y, -36, 'south', 'long', s); H.bar(w, x, -36, x, -36, y, y + 1)
    for x, h, k, s in ((75, 72.2, 'round', .62), (76, 71.5, 'house', .62), (76, 72.95, 'round', .5), (75, 71.2, 'round', .45), (73, 73.35, 'house', .5)): dial(w, x, h, -36, 'south', k, s)
    for z, h, k, s, dx in ((-35, 72.1, 'house', .8, 0), (-34, 73.0, 'round', .7, .1), (-34, 71.5, 'round', .9, .2), (-33, 72.5, 'house', .66, .1), (-32, 71.7, 'round', .55, 0), (-32, 73.0, 'round', .66, -.1), (-36, 73.0, 'round', .5, -.1)): dial(w, 71, h, z, 'east', k, s, dx)
    for z, h, k, s, dx in ((-35, 72.6, 'round', .95, 0), (-34, 73.2, 'house', .55, .1), (-33, 72.4, 'house', .8, 0), (-32, 73.1, 'round', .6, 0)): dial(w, 77, h, z, 'west', k, s, dx)
    f = F._f(w, 77, 72, -32, 'west'); f.block_display(.5, -.25, .01, 'smooth_sandstone', (.55, 1.0, .015), extra='{view_range:.6f}'); note(w, 77, 71, -32, 'west', ['这里挂过一只', '它撒谎'], .7, .34, .26, dy=.2)
    F.chest_of_drawers(w, 77, y, -34, 'west', 'dark_oak', 2, False, False); Q.put(w, 77.5, y + 1.05, -33.55, 'clock_mantel', 90, .62); put(w, 77.45, y + 1.05, -32.7, 'across_hourglass', 20, .42, vr=.5); Q.put(w, 77.4, y + 1.05, -34.1, 'clock_alarm', 90, .4)
    F.table(w, 74, y, -33, 'south', 3, 1, 'dark_oak'); F.chair(w, 74, y, -34, 'south', 'cane'); folk(w, 74.5, y + .5, -33.55 - .12, 'townsman_a', 'moss', 0, sit=True, hat=False, hand='{id:"minecraft:spyglass",count:1}')
    w.prop(74.5, y + 1.2, -32.42, 'wall_clock', .62, 20, -90, extra='{view_range:.6f}'); put(w, 73.6, y + 1.05, -32.5, 'across_gears', 0, .62, vr=.5); T(w, 75.5, y + 1.05, -32.5, 'magnifying_glass', .5, 160); T(w, 73.25, y + 1.05, -32.75, 'candlestick', .34); note(w, 74, 71, -36, 'south', ['这只快两分', '正在劝它'], .7, .34, .26, dx=-1., dy=-.3)
    F.table_round(w, 71, y, -36, 'dark_oak', 'yellow'); Q.put(w, 71.5, y + .95, -35.5, 'clock_alarm', 30, .5); Q.put(w, 75.5, y, -29.62, 'clock_mantel', 0, .8); Q.put(w, 76.5, y, -29.62, 'clock_alarm', 0, .6); F.lamp(w, 75, 72, -30, 10)
    F.chandelier(w, 74, 73, -34, 'brass', 0); F.lamp(w, 72, 73, -32, 8); F.lamp(w, 76, 73, -32, 8); carpet_petals(w, 72, y, -30.4, 1.1, 0); carpet_petals(w, 72.4, y, -31.4, .7, 70)
    # bedroom: he is woken five times, all of them at once
    H.put(w, 76.94, y, -41.0, 'bed_iron:green:stripe:made:brass:28', 90); H.bar(w, 76, -42, 77, -41, y); F.side_table(w, 77, y, -43, 'west', 'dark_oak', 'drawer'); Q.put(w, 77.5, y + .94, -42.5, 'clock_alarm', 60, .42); F.side_table(w, 77, y, -40, 'west', 'dark_oak', 'drawer', 'oil_lamp'); F.lamp(w, 77, 71, -40, 9)
    for z, h, k, s in ((-43, 72.6, 'house', .6), (-42, 72.9, 'round', .55), (-41, 72.6, 'round', .8), (-40, 72.8, 'house', .55)): dial(w, 77, h, z, 'west', k, s)
    F.birdcage(w, 71, y, -43, 'standing', metal='waxed_copper', bird=None); Q.put(w, 71.5, y + 1.15, -42.5, 'clock_alarm', 45, .42); note(w, 72, 71, -43, 'south', ['换来的', '鸟不会报时'], .7, .34, .26, dy=-.2)
    H.put(w, 71.42, y, -41.0, 'wardrobe:walnut:open:brown:grey:green', 270); H.bar(w, 71, -42, 71, -41, y, y + 1); f = F._f(w, 74, y, -39, 'north'); note(w, 75, 71, -39, 'north', ['六点 起床', '六点零一 咖啡', '九点 不想她', '九点半 同上'], .82, .66, .25, dy=.12); F.trunk(w, 76, y, -39, 'north'); F.chair(w, 74, y, -43, 'south', 'cane'); put(w, 75.35, 71.0, -43.5, 'across_hourglass', 0, .5, vr=.5); put(w, 76.2, 71.0, -43.5, 'across_hourglass', 20, .34, vr=.5); w.set(74, 73, -41, S('lantern', hanging=True)); w.fill(74, 74, -43, 74, 74, -39, S('stripped_dark_oak_log', axis='z')); F.lamp(w, 72, 73, -40, 7)
    # kitchen by the minute
    F.hearth(w, 71, y, -53, 'south'); F.table(w, 74, y, -53, 'west', 1, 1, 'spruce'); F.table(w, 74, y, -52, 'west', 1, 1, 'spruce') ; T(w, 74.5, y + 1.05, -51.5, 'plate_setting', .5, 90); T(w, 74.5, y + 1.05, -52.5, 'coffee_pot', .3); put(w, 74.6, y + 1.05, -52.05, 'across_hourglass', 0, .3, vr=.5)
    for i in range(3): w.set(73, y, -53, 'air'); B(w, 74.28 + .2 * i, y + 1.05, -51.05 - .02, 'white_concrete', (.1, .13, .1)); B(w, 74.28 + .2 * i, y + 1.03, -51.07, 'light_blue_concrete', (.13, .05, .13))
    F.chair(w, 73, y, -52, 'east', 'cane'); f = F._f(w, 71, 72, -51, 'east'); [note(w, 71, 71, -51 + i, 'east', [a, b], .52, .34, .24, dy=.25) for i, (a, b) in enumerate((('嫩蛋', '三分'), ('老蛋', '七分')))]
    dial(w, 73, 72.1, -53, 'south', 'round', .6); F.water_jars(w, 71, y, -49, 'north'); w.set(73, 72, -51, S('lantern', hanging=True)); w.fill(71, 73, -51, 74, 73, -51, S('stripped_spruce_log', axis='x')); put(w, 72.4, 72.2, -50.2, 'across_bunch_a', 0, .8); F.lamp(w, 72, 72, -52, 6)


# ------------------------------------------------------------------ the white house, all its colours inside
def rooms_felt(w):
    y = 70; P = lambda *a, **k: people.put(w, *a, **k); r = w.rng; C = [c for c in FELT if c != 'black']
    for i, (x, z, h, k, a) in enumerate(((81.6, -35.4, 73.9, 'a', 4), (84.4, -35.2, 73.85, 'b', -5), (81.5, -34.2, 73.9, 'b', -3), (84.5, -34.0, 73.95, 'a', 6), (81.6, -33.0, 73.9, 'a', 5), (84.6, -32.9, 73.85, 'b', 2), (82.0, -31.7, 73.95, 'b', -6), (84.8, -31.7, 73.9, 'a', 0))): w.prop(x, h - .28, z, f'across_garland_{k}', 1., a, extra='{view_range:.7f}')
    F.sewing_corner(w, 82, y, -36, 'south', ('red', 'yellow', 'white', 'light_blue')); folk(w, 82.42, y + .5, -34.42, 'townswoman_b', 'rose', 180, sit=True, hat=False)
    F.shop_shelves(w, 86, y, -34, 'west', 3, 3, 'pale_oak', 'cloth')
    F.table(w, 81, y, -32, 'south', 2, 1, 'pale_oak'); put(w, 81.4, y + 1.05, -31.5, 'across_felt_basket', 15, .6, vr=.7); [w.prop(81.95 + .26 * (i % 4), y + 1.12, -31.75 + .3 * (i // 4), f'across_felt_{C[i % 7]}', .34, 40 * i, -90, extra='{view_range:.5f}') for i in range(7)]
    [B(w, 82.15 + .2 * i, y + 1.05, -31.12, f'{c}_wool', (.16, .05 + .03 * i, .16), 15 * i) for i, c in enumerate(('red', 'purple', 'yellow'))]; w.item_display(81.9, y + 1.08, -31.2, 'minecraft:shears', .34, 30, 90, extra='{view_range:.4f}')
    # the wall of finished ones, colour by colour
    f = F._f(w, 80, 0, -34, 'east'); f.block_display(.0, 70.98, .012, 'pink_terracotta', (4.4, 1.98, .02), extra='{view_range:.8f}')
    for h in range(4):
        for q in range(8):
            c = C[(q + 2 * h) % 7]
            if (h * 7 + q * 3) % 11: f.prop(-1.9 + q * .53 + .16 * (h % 2), 71.22 + h * .48, .1, f'across_felt_{c}', .62 + .1 * ((h + q) % 3 == 0), 14 * (q % 3) - 14, 6 * (h % 2) - 3, extra='{view_range:.7f}')
    # Catarino has come for a new rose; the mirror says yes
    F.mirror_wall(w, 86, y, -32, 'west', 1, 8, 'gold_block', 26); P(85.3, y, -31.7, 'catarino', -78); note(w, 84, 71, -36, 'south', ['耳后一朵', '三分钱', '不还价'], .54, .46, .26, dy=.1)
    for x, n in ((80, 7), (85, 6)):
        for i in range(n): w.prop(x + .22 + i * 1.6 / n + .05 * (i % 2), y + .16 + .1 * (i % 3), -29.62 + .22 * (i % 2), f'across_felt_{C[(i * 3 + x) % 7]}', .4, 12 * i - 30, -30, extra='{view_range:.8f}')
        F.lamp(w, x, 72, -30, 11)
    put(w, 83.7, y, -33.2, 'across_felt_basket', 40, .95, vr=.7); F.lamp(w, 83, 72, -33, 10); F.lamp(w, 85, 73, -35, 7); F.lamp(w, 81, 73, -35, 7); F.wall_lamp(w, 86, 72, -36, 'west', 'sconce'); carpet_petals(w, 83.5, y, -30.4, .9)
    [B(w, 81.2 + r.uniform(0, 4), y + .02, -34.4 + r.uniform(0, 3), f'{C[i % 7]}_wool', (.1 + .1 * r.random(), .012, .07), 50 * i, 0, .4) for i in range(16)]
    # bedroom, and the order that came in the night
    F.bed_net(w, 80, y, -42, 'east', True, 'white', 'pink', 'pale_oak'); F.side_table(w, 80, y, -40, 'east', 'pale_oak', 'drawer', 'oil_lamp'); F.lamp(w, 80, 71, -40, 10); w.prop(86.35, y + 1.42, -41.4, 'across_wreath', 1.05, 90, -8, extra='{view_range:.8f}'); w.block_display(86.6, y, -41.9, 'stripped_oak_log', (.06, 2.2, .06), 0, 0); w.block_display(86.6, y, -40.9, 'stripped_oak_log', (.06, 2.2, .06), 0, 0); note(w, 86, 72, -43, 'west', ['黑的 二十四朵', '急', '国王等着'], .78, .48, .26, dx=.05, dy=-.1)
    F.table(w, 86, y, -40, 'west', 1, 1, 'pale_oak'); [w.prop(86.3 + .2 * (i % 3), y + 1.12, -39.7 + .2 * (i // 3), f'across_felt_{("black", "black", "purple")[i % 3]}', .3, 60 * i, -90, extra='{view_range:.5f}') for i in range(6)]; T(w, 86.7, y + 1.05, -39.25, 'candlestick', .34)
    F.crib(w, 83, y, -43, 'south', 'yellow', True); w.painting(83, 72, -39, 'north', 'minecraft:plant'); F.bench(w, 82, y, -39, 'north', 2, 'plank', 'birch'); put(w, 82.6, y + .56, -38.5, 'across_felt_basket', 10, .5, vr=.6); w.prop(82, 73.1, -41, 'across_garland_a', .95, 90, extra='{view_range:.7f}'); w.prop(80.6, 73.15, -41, 'across_garland_b', .95, 90, extra='{view_range:.7f}')
    w.set(84, 73, -41, S('lantern', hanging=True)); w.fill(84, 74, -43, 84, 74, -39, S('stripped_pale_oak_log', axis='z')); F.lamp(w, 82, 73, -40, 6); w.pot(80, 71, -44, 'flowering_azalea_bush') if w.name(80, 70, -44) != 'air' else None
    # dye kitchen: four pots, none of them soup
    for x, c in ((83, 'red_concrete'), (84, 'yellow_concrete'), (85, 'blue_concrete'), (86, 'magenta_concrete')):
        w.set(x, y, -53, 'bricks' if x % 2 else S('brick_stairs', facing='north', half='top')); w.set(x, y + 1, -53, 'cauldron'); B(w, x + .5, y + 1.86, -52.5, c, (.76, .05, .76)); B(w, x + .3, y + 1.6, -52.02, c, (.08, .3, .02)); B(w, x + .62, y + 1.7, -52.02, c, (.06, .2, .02))
    for i, (x, z, c) in enumerate(((83.6, -51.3, 'red'), (84.7, -51.0, 'yellow'), (85.6, -51.6, 'blue'), (86.2, -50.4, 'magenta'), (84.1, -50.3, 'purple'))): B(w, x, y + .005, z, f'{c}_concrete', (.5 - .06 * i, .012, .34), 35 * i, 0, .5)
    F.table(w, 86, y, -50, 'west', 2, 1, 'spruce'); [w.block_display(86.3 + .22 * (i % 3), y + 1.05, -49.8 + .28 * (i // 3), f'{c}_stained_glass', (.12, .24, .12), extra='{view_range:.4f}') for i, c in enumerate(('red', 'yellow', 'blue', 'purple', 'lime', 'orange'))]; note(w, 86, 71, -51, 'west', ['不是汤', '别再尝了'], .62, .34, .28, dy=.35); A.rope(w, (83.1, 72.75, -50.4), (86.9, 72.75, -50.4), .12, 'white_wool', .03); [w.block_display(83.6 + i * .62, 71.95, -50.4, f'{c}_wool', (.5, .72, .03), extra='{view_range:.7f}') for i, c in enumerate(('pink', 'yellow', 'light_blue', 'purple', 'red'))]
    F.shelf_row(w, 83, y + 1, -49, 'north', 1, 1, 'pale_oak', ('red_dye', 'yellow_dye', 'blue_dye')); w.set(83, y, -49, S('barrel', facing='up')); w.set(85, 72, -51, S('lantern', hanging=True)); w.fill(83, 73, -51, 86, 73, -51, S('stripped_spruce_log', axis='x')); F.lamp(w, 84, 72, -52, 6)


# ------------------------------------------------------------------ the telegraph
def tunic(c, x, y, z, face):
    """The coat of a colonel on its nail: skirts, sleeves that hang, red collar, five buttons."""
    f = F._f(c, x, y, z, face); d = lambda a, b, s, m, z_=.05, yaw=0: f.block_display(a, b, z_, m, s, yaw, extra='{view_range:.6f}')
    d(.5, .72, (.5, 1.0, .1), 'gray_wool', .07); d(.5, .5, (.62, .4, .12), 'gray_wool', .075); [d(.5 + q * .31, .66, (.15, .98, .11), 'gray_wool', .06) for q in (-1, 1)]; [d(.5 + q * .31, .66, (.17, .12, .13), 'red_wool', .065) for q in (-1, 1)]; d(.5, 1.68, (.3, .09, .13), 'red_wool', .075); d(.5, .52, (.02, 1.18, .015), 'black_wool', .137)
    [d(.44 + .12 * (i % 2), .86 + .17 * (i // 2), (.035, .035, .02), 'gold_block', .13) for i in range(10)]; [d(.5 + q * .24, 1.62, (.2, .06, .16), 'gold_block', .075) for q in (-1, 1)]


def rooms_telegraph(w):
    y = 70; P = lambda *a, **k: people.put(w, *a, **k)
    F.ticket_office(w, 90, y, -34, 'south', 4, '电 报', 'dark_oak'); F.telegraph_desk(w, 90, y, -36, 'south', 3); F.chair(w, 90, y, -35, 'north', 'cane'); P(90.5, y + .5, -34.45, 'officer', 180, True, hat=False, hand=False)
    for x, z, a, s in ((92.3, -34.5, 0, 1.1), (91.8, -35.3, 70, .9), (93.5, -33.6, 140, 1.2), (92.9, -32.4, 30, 1.0), (91.4, -32.3, 200, .9), (89.6, -34.6, 90, .8)): put(w, x, y + .01, z, 'across_tape', a, s, vr=.7)
    # the wall of messages, the last ones about the weather
    f = F._f(w, 94, 71, -33, 'west'); f.block_display(.5, -.25, .012, 'spruce_planks', (2.5, 1.7, .03), extra='{view_range:.7f}')
    for i, (dx, dy, l, a) in enumerate(((-.72, .42, ['前线：', '还活着'], 3), (.04, .5, ['第几次败？', '数不清了'], -4), (.78, .4, ['停战？', '再等等'], 5), (-.66, -.18, ['这边下雨', '了。'], -3), (.1, -.1, ['八月份', '正常。'], 2), (.8, -.2, ['还在下。', '（未回）'], -6))): f.block_display(.5 + dx, .5 + dy - .22, .05 + .002 * i, 'smooth_sandstone', (.6, .42, .012), a * .0, 0, extra='{view_range:.5f}'); f.text(.5 + dx, .5 + dy - .11, .07 + .002 * i, l, .42, color='#26304a', extra='{view_range:.5f}')
    F.bench(w, 89, y, -32, 'east', 2, 'waiting', 'oak'); w.prop(94.4, y + .58, -30.6, 'umbrella', .55, 30, 168, extra='{view_range:.6f}'); B(w, 94.3, y + .004, -30.55, 'light_blue_stained_glass', (.9, .012, .8)); B(w, 93.7, y + .004, -30.9, 'light_blue_stained_glass', (.4, .012, .3), 30)
    Q.put(w, 93.55, y, -32.6, 'pail', 30, .8); Q.put(w, 94.55, y + 1.3, -35.1, 'battery_shelf', 90, .62); Q.put(w, 89.55, y + 1.12, -33.5, 'rain_chart', 0, .42)
    w.painting(89, 71, -33, 'east', 'macondo:wanted_liberals'); hatpeg(w, 89, 71.9, -31, 'east', 'peaked', 0, .48); shelf(w, 94, 72, -36, 'west', ['paper', 'paper', 'writable_book'], 'dark_oak')
    w.set(91, 73, -32, S('lantern', hanging=True)); w.fill(89, 74, -32, 94, 74, -32, S('stripped_dark_oak_log', axis='x')); F.lamp(w, 92, 73, -35, 9); F.lamp(w, 89, 73, -36, 6); carpet_petals(w, 91, y, -30.4, 1., 0)
    # the room behind: a war on the wall, a game that is waiting
    F.map_wall(w, 89, 71, -41, 'east'); F.filing_cabinet(w, 94, y, -43, 'west', 2); F.safe(w, 94, y, -42, 'west'); T(w, 94.5, y + 1.2, -41.5, 'typewriter', .45, 90)
    H.put(w, 91.5, y, -40.5, 'checkers', 20, .8); H.bar(w, 91, -41, 91, -41, y)
    F.chair(w, 90, y, -41, 'east', 'cane'); F.chair(w, 92, y, -41, 'west', 'cane'); put(w, 92.55, y + .52, -40.5, 'across_felt_basket', 0, .3, vr=.5); note(w, 91, 71, -39, 'north', ['跳棋', '等她三十年', '轮到她了'], .66, .48, .27)
    w.set(89, y, -43, S('barrel', facing='up')); T(w, 89.5, y + 1, -42.5, 'book_stack', .42, 40); F.trunk(w, 94, y, -39, 'west'); pb.put(w, 89.6, y, -38.5, 'umbrella_closed', 0, None, 8); w.prop(90.2, 72.7, -38.05, 'sabre', .42, 180, 0, extra='{view_range:.6f}'); put(w, 92.7, y + .01, -42.2, 'across_tape', 20, 1.); put(w, 90.6, y + .01, -39.5, 'across_papers', 0, .9, vr=.5); w.pot(92, 71, -44, 'azalea_bush') if w.name(92, 70, -44) != 'air' else None
    w.set(92, 73, -41, S('lantern', hanging=True)); w.fill(89, 74, -41, 94, 74, -41, S('stripped_spruce_log', axis='x')); F.lamp(w, 90, 73, -40, 6); f = F._f(w, 94, 71, -40, 'west')
    for i in range(32): f.block_display(-.62 + .15 * (i % 16) + .02 * (i // 16), 1.02 - .3 * (i // 16), .03, 'red_wool' if i != 31 else 'white_wool', (.1, .08, .015), extra='{view_range:.4f}')
    note(w, 94, 71, -40, 'west', ['起义 三十二', '输 三十二'], .7, .34, .26, dx=.4, dy=-.02)
    w.block_display(89.5, y, -39.6, 'red_terracotta', (.52, .42, .52), 0, extra='{view_range:.6f}'); w.block_display(89.5, y + .42, -39.6, 'white_wool', (.5, .02, .5), 0, extra='{view_range:.6f}'); w.block_display(89.5, y + .02, -39.6, 'gold_block', (.55, .05, .55), 0, extra='{view_range:.5f}'); w.block_display(89.5, y + .36, -39.6, 'gold_block', (.55, .05, .55), 0, extra='{view_range:.5f}')
    w.block_display(94.6, y, -39.7, 'stripped_oak_log', (.05, 2.3, .05), 0, 4, extra='{view_range:.6f}'); w.block_display(94.4, y + 1.45, -39.55, 'white_wool', (.04, .8, .55), 20, 4, extra='{view_range:.6f}')
    # where he slept when the war was over
    bunk(w, 89, y, -53, 'south', 'bed_iron:green:plain'); stand(w, 90, y, -53, 'south', 'water:walnut'); F.lamp(w, 90, 71, -53, 9); put(w, 91.4, y, -52.4, 'across_boots', 170, .55, vr=.5); F.table(w, 91, y, -50, 'west', 1, 1, 'dark_oak'); [B(w, 91.35 + .05 * (i % 2), y + 1.05 + .035 * i, -49.5, 'smooth_sandstone' if i % 2 else 'white_terracotta', (.3, .035, .42), 6 * (i % 3)) for i in range(9)]; B(w, 91.37, y + 1.05, -49.5, 'red_wool', (.34, .33, .04)); note(w, 91, 72, -50, 'west', ['给阿玛兰妲', '全部退回'], .7, .34, .26, dy=-.25)
    w.painting(90, 72, -53, 'south', 'minecraft:plant'); hatpeg(w, 89, 71.9, -50, 'east', 'kepi', 0, .46); tunic(w, 89, y, -50, 'east'); put(w, 90.7, 72.28, -49.6, 'across_bunch_b', 0, .7); F.lamp(w, 90, 72, -50, 11); H.put(w, 91.62, 71.9, -48.4, 'ribbon', 90, .5, 'wall') if 'ribbon' in H.ALL else None


# ------------------------------------------------------------------ the bakery
def rooms_bakery(w):
    y = 69; P = lambda *a, **k: people.put(w, *a, **k)
    Q.put(w, 100.5, y, -33.72, 'bread_wall', 0, 1.0); H.bar(w, 99, -34, 101, -34, y, y + 1); F.counter(w, 101, y, -33, 'west', 2, 'mangrove', (0,)); T(w, 101.5, y + 1.1, -32.35, 'candy_animals_tray', .6, 90); w.block_display(101.5, y + 1.08, -31.55, 'cake', .5, extra='{view_range:.5f}')
    folk(w, 100.3, y, -31.3, 'townswoman_b', 'ochre', 0, hat=False, hand='{id:"minecraft:bread",count:1}'); T(w, 100.45, 70.02, -28.75, 'bread_basket', .75, 0, .8); T(w, 101.4, 70.02, -29.3, 'bread_basket', .62, 90, .8); T(w, 100.45, 70.02, -29.6, 'coffee_pot', .34, 0, .8)
    F.table_round(w, 97, y, -33, 'mangrove', 'white'); F.chair(w, 97, y, -34, 'south', 'bentwood'); F.chair(w, 97, y, -32, 'north', 'bentwood'); T(w, 97.35, y + .95, -32.6, 'coffee_cup', .22); T(w, 97.65, y + .95, -32.35, 'coffee_cup', .22, 90); I(w, 97.5, y + .97, -32.2, 'bread', .3)
    note(w, 97, 71, -33, 'east', ['今天不收钱', '国王走了'], .76, .36, .28); note(w, 97, 72, -32, 'east', ['面包比', '她家的小'], .6, .36, .28, dy=-.1); w.set(99, 72, -32, S('lantern', hanging=True)); w.fill(99, 73, -34, 99, 73, -31, S('stripped_spruce_log', axis='z')); F.lamp(w, 101, 72, -33, 8); hatpeg(w, 97, 71.6, -31, 'east', 'straw', 0, .46); [B(w, 98.2 + i * .5, y + .004, -32.6 + .35 * (i % 3), 'white_concrete', (.16, .01, .1), 40 * i, 0, .4) for i in range(5)]; carpet_petals(w, 99, y, -30.2, 1.1, 0)
    # bakehouse: two mouths of fire, one boy white from head to foot
    F.stove(w, 97, y, -40, 'east', 5, pots=False); F.table(w, 100, y, -40, 'south', 2, 3, 'spruce', 'trestle')
    for i, (x, z, a) in enumerate(((100.4, -40.5, 20), (100.9, -39.9, -10), (101.5, -40.6, 40), (100.3, -39.1, 70), (101.1, -38.9, 0), (101.6, -39.5, -30))): B(w, x, y + 1.02, z, 'smooth_sandstone' if i % 2 else 'white_terracotta', (.34, .13, .2), a); B(w, x, y + 1.12, z, 'white_concrete', (.2, .03, .06), a, 0, .3)
    B(w, 100.95, y + 1.02, -41.0, 'white_concrete', (1.6, .012, .5), 4); folk(w, 99.45, y, -39.6, 'townsman_b', 'flour_man', -90, hat=False, hand='{id:"minecraft:bread",count:1}'); folk(w, 99.4, y, -37.6, 'child_boy', 'flour', 150)
    F.sacks(w, 100, y, -36, 'north', 3, ('flour', 'maize', 'flour')); Q.put(w, 101.42, y, -37.5, 'trough', 90, .85); H.bar(w, 101, -38, 101, -37, y); Q.put(w, 100.7, y + 1.03, -39.9, 'peel_loaves', 8, .78); F.sack(w, 98.6, y, -36.6, 'closed', 1.); F.sack(w, 100.6, y + .78, -35.55, 'closed', .85)
    for z in (-43,):                                                           # cooling rack
        for k in range(3): B(w, 98.2, y + .45 + .6 * k, -42.55, 'spruce_planks', (1.9, .05, .6), 0, 0, .6); [w.item_display(97.55 + .42 * i, y + .62 + .6 * k, -42.55, 'minecraft:bread', .46, 90 * (i % 2), 90, extra='{view_range:.5f}') for i in range(4)]
        for x in (97.3, 99.1): B(w, x, y, -42.8, 'stripped_spruce_log', (.08, 2, .08), 0, 0, .6); B(w, x, y, -42.3, 'stripped_spruce_log', (.08, 2, .08), 0, 0, .6)
    w.block_display(98.62, y, -37.2, 'stripped_oak_log', (.05, 2.2, .05), 0, 8, extra='{view_range:.6f}'); w.block_display(98.62, y + 2.1, -36.9, 'oak_planks', (.4, .5, .04), 0, 8, extra='{view_range:.6f}'); note(w, 98, 71, -36, 'north', ['火 从没灭过', '（灭过两次）'], .8, .36, .26, dx=-.1); w.set(100, 72, -41, S('lantern', hanging=True)); w.fill(97, 73, -41, 102, 73, -41, S('stripped_spruce_log', axis='x')); F.lamp(w, 101, 72, -38, 8); F.lamp(w, 99, 71, -40, 8); put(w, 99.6, 72.02, -42.4, 'across_bunch_a', 0, .8); T(w, 101.4, 71.9, -41.4, 'banana_stem', 1.1, 0, hang=True)
    w.fill(97, 73, -40, 97, 74, -40, 'bricks'); t = w.top(97, -40); A.chimney(w.frame(97, t, -40), 4); w.emit(97.5, t + 5.6, -39.5, 'campfire_cosy_smoke', (.05, 0, .05), .02, 1, 6, 80)
    # the loft where the bakers take turns in one bed
    bunk(w, 100, y, -52, 'west', 'bed_wood:ochre:quilt:pine'); put(w, 99.3, y, -50.6, 'across_boots', 200, .5, vr=.5); put(w, 98.6, y, -52.6, 'across_boots', 20, .5, vr=.5); F.sacks(w, 98, y, -53, 'south', 2, ('flour', 'flour')); F.sack(w, 97.5, y + .74, -52.5, 'closed', .8); F.table_round(w, 97, y, -50, 'spruce'); T(w, 97.5, y + .95, -49.5, 'oil_lamp', .5); F.lamp(w, 97, 70, -50, 12); note(w, 100, 70, -50, 'west', ['白天睡觉', '师傅在睡', '徒弟在等'], .66, .48, .26, dy=.3); F.chair(w, 100, y, -49, 'west', 'ladder', 'spruce'); w.animal(98.4, y, -50.4, 'cat', 30, '{variant:"minecraft:white",Sitting:1b}'); [hatpeg(w, 97, 70.9, -52 + i, 'east', None) for i in range(1)]; w.block_display(97.1, 69.9, -51.5, 'white_wool', (.04, .95, .5), 0, 0, extra='{view_range:.5f}'); T(w, 99.4, y, -49.4, 'chamberpot', .34); F.lamp(w, 99, 71, -51, 11)


# ------------------------------------------------------------------ the hut of the man who does not sleep
def rooms_hut(w):
    y = 69; P = lambda *a, **k: people.put(w, *a, **k)
    F.chair(w, 32, y, -59, 'north', 'hide'); P(32.5, y + .5, -58.55, 'worker', 180, True, hat=False, hand=False)
    for x, h, z, face, t in ((34, 70, -59, 'west', '墙'), (32, 70, -57, 'north', '也是墙'), (30, 70, -57, 'north', '衣服'), (33, 71, -61, 'south', '门'), (30, 70, -60, 'east', '席子'), (34, 70, -61, 'west', '灯')): note(w, x, h, z, face, [t], .1 + .17 * len(t), .2, .3, dy=.18)
    f = F._f(w, 32, y, -57, 'north'); [f.block_display(-1.0 + dx, .55 if a > .5 else .1, .07, 'black_wool', (a, b, .1), extra='{view_range:.6f}') for dx, a, b in ((.5 - .5, .56, .85), (-.35, .16, .8), (.35, .16, .8))]; f.block_display(-1.12, .1, .07, 'black_wool', (.2, .5, .09), extra='{view_range:.6f}'); f.block_display(-.88, .1, .07, 'black_wool', (.2, .5, .09), extra='{view_range:.6f}'); f.block_display(-1.0, 1.42, .06, 'stripped_oak_log', (.7, .04, .04), extra='{view_range:.5f}')
    w.block_display(30.35, y, -59.6, 'yellow_terracotta', (.34, .3, 1.3), 0, extra='{view_range:.6f}'); w.block_display(30.35, y + .02, -59.6, 'red_wool', (.36, .3, .1), 0, extra='{view_range:.5f}')
    w.set(34, y, -61, S('spruce_slab')); T(w, 34.5, y + .5, -60.5, 'oil_lamp', .55); F.lamp(w, 34, y + 1, -61, 10); w.set(34, y, -57, S('barrel', facing='up')); T(w, 34.5, y + 1, -56.5, 'suitcase', .6, 200); w.set(30, y, -61, S('decorated_pot', facing='south')); T(w, 32.4, y + .02, -60.0, 'coffee_cup', .22); hatpeg(w, 33, 70.9, -57, 'north', 'panama', .2, .46); put(w, 31, 71.2, -58, 'across_bunch_b', 0, .8); w.set(33, 71, -59, S('lantern', hanging=True)); F.lamp(w, 31, 71, -60, 5)


# ================================================================== the morning in the street
def bracket(w, x, y, z, face='s'): A.lamp_wall(A.face(w, x, y, z, face), 'aceite')


def lamps(w):
    for x, z in ((45, -27), (87, -27), (24, -27)): A.lamp(w.frame(x, YL(x), z), 'aceite', 4)
    for x, z in ((20, -19), (92, -19), (36, -19)): A.lamp(w.frame(x, YL(x), z, 2), 'aceite', 4)
    bracket(w, 33, 71, -29); bracket(w, 74, 72, -29); bracket(w, 89, 71, -29); bracket(w, 33, 70, -62, 'n'); bracket(w, 103, 71, -35, 'e')
    w.set(62, 73, -28, S('lantern', hanging=True)); w.set(98, 72, -28, S('lantern', hanging=True)); w.fill(98, 73, -28, 98, 73, -28, S('stripped_spruce_log', axis='z'))
    for x, z in ((40, -66), (58, -66), (76, -66), (94, -66)): A.lamp(w.frame(x, G, z), 'aceite', 3)
    for x, z, y in ((41, -46, 72), (50, -46, 72)): w.set(x, y, z, S('lantern', hanging=True))
    for x, z in ((74, -47), (83, -47), (92, -47)): w.fill(x, 74, -47, x, 74, -46, S('stripped_spruce_log', axis='z')); w.set(x, 73, -47, S('lantern', hanging=True))


def asleep(w, x, z, kind, yaw, extra, top, y=None):
    """An animal the flowers have covered in the night."""
    y = YL(int(x)) + 1 if y is None else y; w.animal(x, y, z, kind, yaw, extra); put(w, x, y + top, z, 'across_scatter_small', yaw, .75, vr=.7); put(w, x + .1, y, z, 'across_scatter', yaw, .62, vr=.8)


def rake(w, x, y, z, yaw=0, pitch=-10): w.prop(x, y + .92, z, 'across_rake', .95, yaw, pitch, extra='{view_range:.9f}')


def life(w):
    P = lambda *a, **k: people.put(w, *a, **k); spade = '{id:"minecraft:iron_shovel",count:1}'
    # the king goes west: six men, one coffin, everybody behind
    Q.put(w, 47.65, 69 + 1.38, -25.0, 'king_coffin', 90, 1.0, extra='{view_range:1.6f}')
    for x, z, n in ((46.6, -25.72, 'townsman_a'), (47.65, -25.74, 'arab_merchant'), (48.7, -25.72, 'townsman_b'), (46.65, -24.28, 'worker'), (47.7, -24.26, 'gypsy_man'), (48.75, -24.28, 'catarino')): P(x, 69, z, n, 90, hat=False, hand=False)
    P(43.9, 69, -25.0, 'father_nicanor', 90); pb.put(w, 43.55, 69.45, -25.5, 'censer', 90); P(51.6, 69, -25.1, 'ursula', 92); P(52.5, 69, -24.35, 'amaranta', 84); P(52.9, 69, -25.8, 'visitacion', 96); folk(w, 54.0, 69, -24.6, 'townswoman_b', 'teal', 88, hat=False); P(54.4, 69, -25.5, 'pilar_ternera', 95); P(55.6, 69, -24.5, 'child_girl', 80, hand='{id:"minecraft:dandelion",count:1}'); P(56.6, 69, -25.4, 'townswoman_a', 90)
    folk(w, 59.2, 69, -24.3, 'townsman_b', 'ghost', 92, hand=False)                         # last of all, where nobody turns round: the man with the hole in his throat
    w.ents[-1]['CustomName'] = '普鲁邓希奥·阿基拉尔'
    # those who dig the way out in front
    P(30.6, 69, -25.3, 'worker', 70, hand=spade); folk(w, 27.9, 69, -24.75, 'townsman_b', 'moss', 110, hat='straw', hand=spade); P(33.0, 69, -21.2, 'worker_woman', 60, hand=spade); folk(w, 26.5, 69, -21.3, 'townsman_a', 'rust', 100, hat='vueltiao', hand=spade); P(38.7, 69.0, -21.6, 'townsman_a', -20, hand=spade)
    F.cart(w, 38, 69, -20, 'west', None); put(w, 38.6, 70.0, -19.55, 'across_heap', 30, 1.05); w.animal(34.4, 69, -19.55, 'mule', 90, '{Tame:1b}')
    # the painter and the man who ordered blue
    w.fill(35, 69, -28, 35, 72, -28, S('ladder', facing='south')); P(33.0, 69, -26.9, 'apolinar_moscote', 205); w.set(34, 69, -28, 'air'); w.set(32, 69, -28, S('barrel', facing='up')); folk(w, 32.5, 70, -27.6, 'townsman_b', 'painter', 180, hand='{id:"minecraft:brush",count:1}')
    for x, h, s in ((36, 69, 'light_blue_concrete'), (36, 70, 'light_blue_concrete'), (36, 71, 'light_blue_concrete'), (36, 72, 'light_blue_wool'), (33, 70, 'light_blue_concrete'), (33, 69, 'light_blue_concrete'), (33, 71, 'light_blue_wool')): w.set(x, h, -29, s)
    B(w, 34.4, 69, -27.4, 'light_gray_concrete', (.32, .36, .32), 10, 0, .9); B(w, 34.4, 69.34, -27.4, 'light_blue_concrete', (.28, .04, .28), 10, 0, .9); [B(w, 33.6 + .5 * i, 69.012, -26.6 - .5 * (i % 2), 'light_blue_concrete', (.2 - .03 * i, .012, .16), 40 * i, 0, .8) for i in range(4)]
    # balcony, a door that will not open, bread, a song
    folk(w, 58.6, 75, -27.45, 'townswoman_b', 'rust', 350, hat=False, hand=False); Q.put(w, 58.95, 75.0, -27.0, 'palm_broom', 20, .95, 'floor', 24, '{view_range:1.f}'); put(w, 59.4, 75, -27.2, 'across_drift_long', 180, .55, vr=1.); P(91.1, 69, -26.4, 'child_boy', 178, hand='{id:"minecraft:paper",count:1}'); folk(w, 101.0, 69, -27.4, 'townswoman_a', 'ochre', 172, hand='{id:"minecraft:bread",count:1}')
    A.bench(w.frame(82, G, -20, 2), 3, 'madera'); P(81.5, 69.5, -19.5 - .05, 'francisco_the_man', 180, True)
    asleep(w, 65.4, -20.6, 'pig', 60, '{variant:"minecraft:warm"}', .92); asleep(w, 24.4, -20.3, 'wolf', 200, '{variant:"minecraft:spotted",Sitting:1b}', .8); asleep(w, 57.4, -20.2, 'wolf', 130, '{variant:"minecraft:black",Sitting:1b}', .8); asleep(w, 93.6, -24.6, 'pig', 280, '{variant:"minecraft:temperate",Age:-2000000000}', .5); asleep(w, 77.3, -20.4, 'chicken', 20, '{variant:"minecraft:warm",EggLayTime:999999}', .72); asleep(w, 78.2, -21.0, 'chicken', 80, '{variant:"minecraft:temperate",EggLayTime:999999}', .72); asleep(w, 11.2, -25.4, 'goat', 140, '{}', 1.3); asleep(w, 18.6, -20.2, 'chicken', 300, '{variant:"minecraft:cold",EggLayTime:999999}', .72)
    w.animal(76.5, 73.02, -27.5, 'cat', 0, '{variant:"minecraft:tabby",Sitting:1b}') if w.name(76, 72, -28) != 'air' else None; w.animal(99.4, 69, -45.9, 'chicken', 90, '{variant:"minecraft:warm",EggLayTime:999999}')
    # spades and rakes wherever there is a wall
    for x, z, a in ((47.6, -27.8, 8), (60.35, -27.75, -14), (79.4, -27.85, 5), (64.2, -27.85, 12), (102.4, -27.8, 0)): rake(w, x, 69, z, 180 + a, 10)
    F.field_tools(w, 53, 69, -28, 'south', 1); F.field_tools(w, 87, 69, -28, 'south', 1)
    snowman(w); onlookers(w); signs(w); ambush(w); w.pot(93, 71, -28, 'fern')
    # the back lane has its own morning: a goat that has found out they can be eaten, aprons emptied over the wall
    w.animal(84.6, 69, -65.4, 'goat', 40, '{}'); put(w, 83.7, 69, -64.6, 'across_heap', 60, .55); folk(w, 53.4, 69, -64.6, 'townswoman_b', 'moss', 200, hat=False, hand=False); put(w, 53.2, 69, -65.7, 'across_heap', 15, .75, vr=1.); Q.put(w, 54.3, 69, -64.2, 'palm_broom', 110, .95, 'floor', 8, '{view_range:.8f}')
    people.put(w, 70.4, 69, -65.3, 'worker', 250, hat='straw', hand=False); w.animal(68.9, 69, -65.3, 'donkey', 268, '{ChestedHorse:1b,Tame:1b}'); A.rope(w, (70.1, 69.9, -65.1), (69.6, 70.2, -65.2), .1, 'brown_wool', .03)
    w.set(38, 69, -66, S('decorated_pot', facing='south')); w.set(39, 69, -66, S('decorated_pot', facing='east')); w.set(47, 69, -66, S('spruce_log', axis='x')); w.set(48, 69, -66, S('spruce_log', axis='x')); w.pot(48, 70, -66, 'fern'); w.set(91, 69, -66, S('barrel', facing='up')); w.pot(91, 70, -66, 'azalea_bush'); w.set(62, 69, -66, S('composter', level=8))


def onlookers(w):
    """The neighbours who look on from both sides, each where there is room."""
    busy = [(float(e['Pos'][0]), float(e['Pos'][2]), 1.6 if 'heap' in str(e) or 'drift' in str(e) else .72) for e in w.ents if 68.5 < float(e['Pos'][1]) < 71.5 and 'scatter' not in str(e)]
    for x, z, base, coat, yaw, hat in ((36.4, -23.4, 'townsman_b', 'rust', 250, 'straw'), (41.6, -21.0, 'townsman_a', 'black', 215, 'vueltiao'), (44.4, -21.2, 'townswoman_b', 'black', 200, None), (50.6, -21.3, 'townsman_b', 'black', 178, None), (57.0, -21.6, 'townswoman_a', 'rust', 165, None), (61.8, -26.2, 'townsman_a', 'teal', 60, None), (64.6, -23.2, 'townsman_b', 'rose', 85, None),
                                       (67.6, -26.0, 'townswoman_a', 'teal', 70, None), (75.4, -23.0, 'townsman_a', 'ochre', 95, 'straw'), (79.4, -25.6, 'townswoman_a', 'rose', 230, None), (80.2, -24.9, 'townsman_b', 'teal', 50, None), (88.2, -22.2, 'townsman_b', 'ochre', 100, 'straw'), (95.4, -22.0, 'townswoman_a', 'moss', 120, None), (96.4, -25.4, 'townsman_a', 'rose', 80, None)):
        for d, a in ((d, a) for d in np.arange(0, 3, .25) for a in np.arange(0, 2 * np.pi, np.pi / 6)):
            p, q = x + d * np.cos(a), z + d * np.sin(a); cells = {(int(np.floor(p + i)), int(np.floor(q + j))) for i in (-.3, .3) for j in (-.3, .3)}
            if all((connect._FULL[w.get(i, 68, j), 1] or w.name(i, 68, j) == 'dirt_path') and w.name(i, 69, j) in ('air', 'wildflowers', 'leaf_litter') and w.name(i, 70, j) == 'air' for i, j in cells) and all((p - i) ** 2 + (q - j) ** 2 > n for i, j, n in busy): break
        else: raise ValueError((x, z))
        folk(w, round(p, 2), 69, round(q, 2), base, coat, yaw, hat=hat or False, hand=False); busy.append((p, q, .72))


def snowman(w):
    """The town has seen ice, never snow; the children know how it is done from a book."""
    Q.put(w, 71.4, 69, -20.5, 'flowerman', 160, 1.05, extra='{view_range:1.6f}'); people.put(w, 72.75, 69, -21.5, 'child_boy', 60, hand='{id:"minecraft:dandelion",count:1}'); people.put(w, 70.1, 69, -21.7, 'child_girl', 300, hand=False)
    put(w, 71.4, 69, -20.4, 'across_scatter', 30, 1.1); put(w, 73.0, 69, -20.2, 'across_heap', 10, .5); w.set(73, 69, -20, 'air'); w.sign(70, 69, -20, ['雪人', '没人见过雪', '照书上堆的', '不会化'], rot=9, wood='birch')
    [B(w, 70.4 + .5 * i, 69.0, -22.3 + .24 * (i % 2), 'coal_block', .09, 30 * i, 0, .8) for i in range(3)]


def signs(w):
    def board(x, y, t, wd, h, sc, paper, col, z=-27.96):
        w.block_display(x, y, z, paper, (wd, h, .06), extra='{view_range:1.f}'); w.text(x, y + h / 2 - .125 * sc, z + .05, t, sc, color=col, extra='{view_range:.9f}')
        for dy, dh in ((-.05, .07), (h - .02, .07)): w.block_display(x, y + dy, z + .02, 'stripped_dark_oak_log[axis=x]', (wd + .12, dh, .1), extra='{view_range:.9f}')
    board(41.2, 73.98, '药 房', 3.0, .92, 2.7, 'smooth_quartz', '#1f6f6a', -26.93); board(50.4, 73.98, '木 匠', 3.0, .86, 2.4, 'spruce_planks', '#efe3c4', -26.93)
    w.block_display(49.2, 74.2, -26.88, 'smooth_quartz', (.62, .4, .02), 0, 0, extra='{view_range:.7f}'); w.text(49.15, 74.1, -26.85, '药', 1.9, color='#9cc4bf', extra='{view_range:.7f}')
    board(92.0, 75.35, '电 报 局', 4.8, 1.1, 3.1, 'pale_oak_planks', '#7a1f1f')
    w.sign(32, 71, -28, ['', '镇长办公处', '有事敲门', ''], 'south', wood='birch') if w.is_air(32, 71, -28) else None
    w.sign(47, 71, -28, ['十四号', '（同上）', '', ''], 'south', wood='spruce'); w.sign(44, 71, -28, ['十四号', '', '', ''], 'south', wood='birch')
    w.sign(59, 71, -28, ['出租床位', '现有 十七', '已满', ''], 'south', wood='dark_oak', color='white'); w.sign(73, 71, -28, ['对时', '请进', '别敲', '钟会吓着'], 'south', wood='birch'); w.sign(84, 71, -28, ['毡花', '各色都有', '墙不卖', ''], 'south', wood='birch'); w.sign(99, 71, -28, ['面包', '第二好吃', '全镇一共', '两家'], 'south', wood='oak')
    w.sign(60, 71, -64, ['十七床', '后门', '', ''], 'north', wood='spruce') if w.name(60, 71, -63) != 'air' else None


def ambush(w):
    """Behind the almond opposite the Buendia door: two boxes, two rifles, years of waiting."""
    for x in range(66, 73):
        for z in (-28, -27, -26):
            if w.name(x, G + 1, z) in A._WEEDS: w.set(x, G + 1, z, 'air')
            if w.name(x, G, z) in A._SOIL and abs(x - 69) < 3 and z < -26: w.set(x, G, z, 'packed_mud')
    w.set(68, 69, -28, S('barrel', facing='up')); w.set(71, 69, -28, S('spruce_slab', type='bottom')); w.prop(68.45, 70.1, -27.5, 'hat_panama', .55, 30, extra='{view_range:.8f}'); w.prop(71.5, 69.6, -27.55, 'hat_straw', .55, -40, extra='{view_range:.8f}')
    for x, a, p in ((70.3, 170, 11), (70.75, 192, 13)): w.prop(x, 69.86, -27.12, 'hold_rifle', .62, a, p, extra='{view_range:.8f}')
    r = w.rng
    for i in range(14): B(w, 68.3 + 3.2 * r.random(), 69.01, -27.9 + 1.2 * r.random(), 'white_concrete' if i % 3 else 'gold_block', (.09, .03, .03), 37 * i, 0, .5)
    w.block_display(68.9, 69, -26.05, 'coal_block', (.05, .05, .05), 0); T(w, 71.2, 69.5, -27.25, 'coffee_cup', .22, 0, .5); w.sign(70, 70, -28, ['第一百零七个', '星期二', '门没开', ''], 'south', wood='spruce')
    w.click(69.5, 69, -27.8, 'mac_ambush', 1.6, 1.4)


def extras(w):
    """Second look at the plainer rooms."""
    P = lambda *a, **k: people.put(w, *a, **k)
    # soldiers: tally marks, bare footprints, belts, a slit of light
    f = F._f(w, 33, 69, -41, 'south')
    for i in range(23): g = i // 5; f.block_display(-1.6 + g * .62 + .09 * (i % 5), 1.05 + .02 * (i % 3), .015, 'black_concrete', (.025, .3, .01), 0, extra='{view_range:.4f}') if i % 5 < 4 else f.block_display(-1.6 + g * .62 + .14, 1.2, .018, 'black_concrete', (.46, .025, .01), extra='{view_range:.4f}')
    A.window_shutters(A.face(w, 28, 70, -39, 'w'), 1, 1, 'cal_tierra', hood=False, sill=None); w.set(32, 71, -40, S('lantern', hanging=True)); [B(w, 30.4 + .3 * i, 69.005, -41.3 + .52 * i, 'coarse_dirt', (.1, .01, .24), -25 + 12 * (i % 2), 0, .4) for i in range(6)]
    f = F._f(w, 35, 69, -40, 'west'); [f.block_display(.1 + .42 * i, .95, .05, 'brown_terracotta', (.09, .95, .05), 0, 0, extra='{view_range:.5f}') for i in range(3)]; [f.block_display(.1 + .42 * i, 1.05 + .2 * k, .09, 'black_terracotta', (.13, .13, .05), extra='{view_range:.4f}') for i in range(3) for k in range(4)]; w.painting(29, 71, -41, 'east', 'macondo:wanted_liberals')
    # the wash stand and the letters of the old colonel; a guitar nobody asked for
    F.washbasin(w, 91, 70, -53, 'south', 'dark_oak'); F.crucifix(w, 89, 72, -52, 'east', .6)
    # the hut: nights counted in white, more things that have been told their names
    f = F._f(w, 30, 69, -58, 'east'); [f.block_display(-1.2 + .09 * (i % 24), .7 + .26 * (i // 24), .015, 'white_concrete', (.02, .16, .01), 4 * (i % 3) - 4, extra='{view_range:.3f}') for i in range(48)]
    note(w, 34, 70, -58, 'west', ['我：看背面'], .56, .2, .27, dy=.15); note(w, 32, 69, -57, 'north', ['地'], .2, .2, .3, dx=.9, dy=-.2); w.set(31, 69, -57, S('decorated_pot', facing='north')); T(w, 33.2, 69, -57.6, 'crucifix', .5, 200)
    # stool and ledger in the still room, scales on the table, light on the drying herbs
    F.chair(w, 42, 70, -40, 'north', 'stool'); T(w, 42.2, 71.03, -40.75, 'book_stack', .34, 20); F.candles(w, 41, 71, -41, 2) if w.is_air(41, 71, -41) else None
    # his bedroom: a chain of alarm clocks on the wardrobe, slippers side by side at right angles
    for i in range(4): Q.put(w, 71.45, 72.55, -42.2 + .48 * i, 'clock_alarm', 90, .38)
    [B(w, 74.6 + .2 * i, 70.01, -40.6, 'brown_wool', (.14, .07, .32), 0, 0, .45) for i in range(2)]
    # carpenter's store: a paint job on trial, tools
    F.tool_rack(w, 49, 72, -43, 'south', 2, ('iron_axe', 'shears', 'iron_hoe', 'brush')) if w.name(49, 72, -44) != 'air' else None


def sounds(w):
    w.sound_spot(74.5, 72, -33.5, 'event.clocks_noon', 1500, 12, .7); w.sound_spot(90.5, 71, -35.5, 'event.typewriter', 340, 9, .6); w.sound_spot(97.5, 70, -39.5, 'event.fire_wood', 400, 9, .7); w.sound_spot(67.5, 71, -54.5, 'event.fire_wood', 400, 8, .6); w.sound_spot(81.5, 70, -19.5, 'event.accordion', 1300, 22, .7)
    for x in (28, 66): w.sound_spot(x, 74, -24, 'place.village_morning', 640, 30, .45)
    leaf = 'tinted_leaves{color:[1.0,0.86,0.16,1.0]}'
    for x, z in ((12, -23), (34, -24), (52, -24), (72, -23), (92, -24)): w.emit(x, 80, z, leaf, (7, 1.5, 3.5), 0, 1, 3, 48)
    w.emit(43.4, 70.2, -25.5, 'white_smoke', (.05, .05, .05), .01, 1, 8, 24); w.emit(66.6, 71, -53.6, 'smoke', (.1, .02, .1), .01, 1, 8, 16)
    w.emit(59.0, 74.7, -26.3, leaf, (.55, .15, .25), 0, 3, 3, 40)
    w.emit(93.5, 74.6, -27.6, 'falling_water', (.35, 0, .2), 0, 2, 2, 24); w.emit(93.5, 69.1, -27.5, 'splash', (.35, 0, .25), 0, 1, 3, 20); w.emit(93.55, 73.9, -32.6, 'dripping_water', (.02, 0, .02), 0, 1, 12, 16); w.emit(93.55, 70.7, -32.6, 'splash', (.08, 0, .08), 0, 1, 14, 12)
    w.sound_spot(93.2, 73, -30.5, 'place.rain_zinc', 600, 8, .5)
    w.click(74.5, 70, -32.5, 'mac_clocks', 1.6, 1.5); w.click(90.5, 70.9, -33.5, 'mac_telegraph', 1.2, .9)
    w.mark('yellow_street', 63.5, 69, -21.6, yaw=100, title='下过一夜黄花的街', line='铲子靠在墙边。国王要从这里过。')


def passages(w):
    """The narrow ways beside the back wings, the alley to the lane, the strip beside the bakery."""
    r = w.rng; free = lambda x, y, z: w.is_air(x, y, z)
    for x0, x1, z0, z1, kind in ((43, 45, -55, -48, 'ladrillo'), (47, 48, -55, -48, 'tierra'), (76, 78, -55, -48, 'losa'), (80, 81, -55, -48, 'ladrillo'), (93, 95, -55, -48, 'losa'), (102, 102, -55, -48, 'tierra')):
        m = (x0 + x1) // 2
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if not free(x, 69, z) and w.name(x, 69, z) != 'wildflowers' or w.top(x, z) > G + 1: continue
                q = r.random(); t = {'ladrillo': ('bricks', 'mud_bricks', 'polished_granite'), 'losa': ('smooth_stone', 'andesite', 'stone'), 'tierra': ('packed_mud', 'coarse_dirt', 'packed_mud')}[kind]
                w.set(x, G, z, t[int(r.integers(3))] if abs(x - m) < 1 or q < .5 else 'moss_block' if q > .82 else 'coarse_dirt'); w.set(x, 69, z, 'moss_carpet' if q > .86 else 'air')
    pots = lambda x, y, z, p, s=None: (w.set(x, y, z, s) if s else None, w.pot(x, y + 1 if s else y, z, p))
    for x, z, p, s in ((45, -49, 'fern', 'barrel[facing=up]'), (45, -51, 'azalea_bush', None), (45, -53, 'crimson_roots', 'mud_brick_slab[type=top]'), (78, -49, 'fern', None), (78, -50, 'flowering_azalea_bush', 'mud_brick_slab[type=top]'), (78, -53, 'azalea_bush', None), (80, -50, 'flowering_azalea_bush', 'pale_oak_slab[type=top]'), (80, -53, 'allium', None), (95, -49, 'fern', 'barrel[facing=up]'), (95, -52, 'dead_bush', None)):
        if free(x, 69, z): pots(x, 69, z, p, s)
    flora.bougainvillea(w, flora.wall_cells(w, 45, 70, -55, 45, 72, -48, 'west'), .28, 'white'); flora.bougainvillea(w, flora.wall_cells(w, 80, 70, -56, 80, 72, -49, 'east'), .45, 'pink'); flora.wall_vines(w, flora.wall_cells(w, 78, 70, -56, 78, 72, -48, 'west'), .4, 2); flora.wall_vines(w, flora.wall_cells(w, 95, 70, -56, 95, 72, -48, 'west'), .35, 2)
    for i, z in enumerate((-49.2, -49.9, -50.6, -51.4)): w.block_display(47.12 + .05 * (i % 2), 69, z, ('oak_planks', 'birch_planks', 'spruce_planks', 'mangrove_planks')[i], (.06, 2.3 + .2 * (i % 3), .34), 0, 0, extra='{view_range:.6f}')
    F.pot(w, 77.5, 69, -51.5, .55); F.field_tools(w, 47, 69, -53, 'east', 1); w.set(93, 69, -54, S('spruce_slab', type='top')) if free(93, 69, -54) else None
    # alley: gutter of cobbles, weeds along the wall, what the soldiers threw out
    for z in range(-63, -28):
        for x in (25, 26, 27):
            q = r.random(); w.set(x, G, z, ('cobblestone', 'andesite', 'mossy_cobblestone')[int(q * 3)] if x == 26 else 'coarse_dirt' if q < .5 else 'packed_mud' if q < .8 else 'gravel'); w.clear(x, 69, z, x, 70, z)
            if x == 27 and q < .3 and z not in range(-61, -56): w.set(x, 69, z, ('fern', 'short_grass', 'bush')[int(q * 10)] if w.name(x, G, z) in connect._soil else 'moss_carpet')
            elif x == 25 and q < .4: fall(w, x, z, G, 2 + int(q * 6))
    for z, k in ((-33, 'barrel[facing=up]'), (-34, 'composter[level=3]'), (-47, 'barrel[facing=north]')): w.set(27, 69, z, k)
    A.rope(w, (25.1, 71.9, -38.5), (28, 72.2, -38.5), .15, 'white_wool', .03); A.fence(w, [(25, -30), (25, -62)], 'estacas', G, gaps=[(25, z) for z in (-30, -31, -41, -42, -43, -52, -53)]); w.sign(26, 69, -28, ['后巷', '通吉卜赛人', '三月才有', ''], rot=0, wood='spruce')
    put(w, 27.4, 69, -30.4, 'across_drift', 90, 1.); put(w, 27.3, 69, -36.5, 'across_drift_long', 90, .6)
    # beside the bakery
    for z in range(-62, -29):
        q = r.random(); w.set(104, 69, z, 'air') if w.name(104, 69, z) in A._WEEDS else None; w.set(104, G, z, 'packed_mud' if q < .5 else 'coarse_dirt' if q < .8 else 'gravel')
        if q > .55 and w.is_air(104, 69, z) and w.name(104, G, z) == 'coarse_dirt': fall(w, 104, z, G, 3)
    w.set(104, 69, -36, S('barrel', facing='up')); w.set(104, 69, -45, S('composter', level=6)); w.set(104, 69, -46, S('oak_log', axis='x')); w.set(104, 69, -47, S('oak_log', axis='x'))
