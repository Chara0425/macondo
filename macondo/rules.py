"""What the mod has to know about the town, and the mod's own data that comes out of the generator.

After objects.settle(w):  rules.boxes(w); rules.write(folder, w); w.ents = rules.movers(w.ents); then save.write_world(w, folder).
The one person tagged mac_rise is left out of the people: the ascent has her.   SHAPES go into models.bin with the shapes of the things.

write(folder, w): macondo_map.json in the save (places, sun, travel stops, sounds, smoke, the ending); read by macondo.map.MapFile.
movers(ents): whatever flies, swims or rises becomes an entity of the mod.   boxes(w): what answers when used.   resources(folder): biomes, reactions, sounds, particles, the scroll."""
import json
import os
import shutil

import numpy as np
from PIL import Image

from . import es, biomes, mechanics, nbt, objects, props_company, rp, sounds                    # props_company adds two sounds to the list
from .clicks import CLICKS
from .world import X0, Y0, Z0

FAR = mechanics.FAR; EMPTY = [180.5, -5.5, -90, 2]                                              # where the reader wakes up on the empty land: x z yaw pitch, the river before him
REGIONS = [('山那边，开头之前', 'riohacha pass falls behind_water'), ('林子、海、大泽', 'galleon galleon_hold grey_sea neerlandia swamp'), ('河边的村子', 'camp village gypsies gypsy_ice'),
           ('布恩迪亚家', 'house_door workshop melquiades begonia_porch chestnut ascension yellow_street'), ('河南岸', 'ice_factory nino_de_oro raft'),
           ('镇上', 'theatre petra plaza church bell_tower rebeca turks crespi catarino bookshop'), ('墓园和铁路', 'cemetery station night_train'), ('香蕉公司，然后下雨', 'company_gate company_pool company_garage plantation fish_house')]          # the pages of the parchment, from east to west
MOVES = {'mac_fly', 'mac_fly_home', 'mac_swim', 'mac_rise', 'mac_fish', 'mac_fish_hit'}
PETAL = 'macondo:petal'
SHAPES = ['butterfly_rest', 'fish_tropical', 'fish_tropical_red', 'fish_tropical_blue', 'sheets_ascending', 'goldfish']                      # drawn by what moves: to be written into models.bin with the rest (modpack.write)


def _own(p): return p.replace('tinted_leaves{color:[1.0,0.86,0.16', PETAL + '{color:[1.0,0.86,0.16')


def _dump(path, v):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f: json.dump(v, f, ensure_ascii=False, separators=(',', ':'))


# ---------------------------------------------------------------- the save
def write(folder, w):
    m = w.marks; room = m['room_box']['box']; s = m['spawn']; rain = [z[1] for z in mechanics.ZONES if z[0].startswith('rain')]
    zones = [{'id': i, 'box': list(room if i == 'room' else b), 'title': t, 'line': l, 'sound': 'macondo:' + snd if snd else '', 'rain': i.startswith('rain') or i == 'sea'} for i, b, t, l, snd in mechanics.ZONES]
    flat = lambda t: [[0, t]]
    sun = {'curve': mechanics.SUN, 'places': [{'box': [40, 40, -420, 270, 230, -170], 'axis': 'x', 'curve': flat(1500)},                       # the white morning of the ship
                                              {'box': [-330, 40, -512, -162, 190, -130], 'axis': 'z', 'curve': [[-130, 11700], [-168.75, 13250]]},   # night falls along the line
                                              {'box': [300, 50, -240, 348, 84, -164], 'axis': 'z', 'curve': [[-164, 1400], [-181, 8800]]},                 # at the pool the sun stands before the great fall, not behind it
                                              *({'box': b, 'axis': 'x', 'curve': flat(7000)} for b in rain), {'box': room, 'axis': 'x', 'curve': flat(2600)}]}
    stop = lambda k: {'id': k, 'title': m[k]['title'], 'line': m[k].get('line', ''), 'pos': m[k]['pos'], 'yaw': m[k].get('yaw', 0), 'pitch': m[k].get('pitch', 0)}
    regions = [{'title': t, 'stops': [stop(k) for k in ks.split() if k in m]} for t, ks in REGIONS]
    assert {k for k, v in m.items() if 'title' in v} == {p['id'] for r in regions for p in r['stops']}, 'a place is missing on the parchment'
    assert {q['event'] for q in w.sounds} <= set(sounds.SOUNDS), 'a sound nobody has made'
    _dump(os.path.join(folder, 'macondo_map.json'), {'title': '马孔多', 'line': '往西走，天就会黑', 'spawn': [*s['pos'], s.get('yaw', 90), s.get('pitch', 0)], 'far': FAR, 'empty': EMPTY, 'river': [150, 280], 'zones': zones, 'sun': sun, 'regions': regions,
          'sounds': [{**q, 'event': 'macondo:' + q['event']} for q in w.sounds], 'emits': [{**e, 'particle': _own(e['particle'])} for e in w.emits],
          'clicks': w.clicks, 'room': room, 'tin': m['fish_tin']['pos'], 'fish': sum('mac_fish' in e.get('Tags', []) or e['id'] == 'macondo:goldfish' for e in w.ents), 'ending': [{'at': t, 'line': l} for t, l in mechanics.END_LINES], 'after': [{'at': 921, 'line': '没有镇子。还没有人来过。'}, {'at': 1120, 'line': '河在东边。水很清。'}]})


def movers(ents):
    """The list with butterflies, fishes, sheets and gold fishes as entities of the mod; everything else stays."""
    tag = lambda t: [e for e in ents if t in e.get('Tags', [])]; at = lambda e: np.array([float(v) for v in e['Pos']])
    out = [e for e in ents if not MOVES & set(e.get('Tags', []))]; new = lambda i, p, **k: out.append({'id': 'macondo:' + i, 'Pos': [nbt.Double(round(float(v), 3)) for v in p], **k})
    homes = tag('mac_fly_home'); near = {i: [] for i in range(len(homes))}
    for e in tag('mac_fly'): near[min(near, key=lambda i: np.linalg.norm(at(homes[i]) - at(e)))].append(at(e))
    for i, l in near.items():
        if l: new('butterflies', at(homes[i]), n=len(l), r=nbt.Float(round(float(np.sqrt(np.mean((np.array(l)[:, [0, 2]] - at(homes[i])[[0, 2]]) ** 2)) * 2.5), 1)))
    shoals = {}
    for e in tag('mac_swim'): shoals.setdefault(e['_zone'], []).append(e)
    for l in shoals.values():
        c = np.mean([at(e) for e in l], 0)
        new('shoal', c, fish=';'.join(' '.join([e['item']['components']['minecraft:item_model'][8:], *(f'{v:.2f}' for v in at(e) - c), f"{float(e['Rotation'][0]):.0f}", f"{float(e['transformation']['scale'][0]):.2f}"]) for e in l))
    for e in tag('mac_rise_root'): new('ascent', at(e) - (0, .83, 0), top=nbt.Float(78))
    for e in tag('mac_fish'): new('goldfish', at(e) - (0, .25, 0), Rotation=[nbt.Float(float(e['Rotation'][0])), nbt.Float(0)])
    return out


def boxes(w):
    """A look only meets what the cell it passes through holds: every box that answers is cut up along the free cells it lies in.
    w.clicks keeps the whole boxes for the solid blocks and animals inside them."""
    w.clicks = []
    for c, d in [q for q in w.be.items() if 'T' in q[1]]:
        for t in [t for t in d['T'] if 'c' in t and not t['p']]:
            d['T'].remove(t); lo, hi = (np.array(t['b'][i:i + 3], float) + c for i in (0, 3)); a, b = np.floor(lo).astype(int), np.ceil(hi).astype(int); w.clicks.append({'tag': t['c'], 'box': [round(float(v), 2) for v in (*lo, *hi)]})
            for x, y, z in np.ndindex(*(b - a)):
                p = (int(x + a[0]), int(y + a[1]), int(z + a[2])); i = (p[1] - Y0, p[2] - Z0, p[0] - X0)
                if not objects._AIR[w.a[i]]: continue
                l, h = np.maximum(lo, p), np.minimum(hi, np.array(p) + 1)
                if np.min(h - l) < .04: continue
                w.a[i] = objects._host_state(int(w.a[i])); w.be.setdefault(p, {}).setdefault('T', []).append({**t, 'b': objects._floats(np.concatenate([l, h]) - (*p, *p))})


# ---------------------------------------------------------------- the mod
def resources(folder):
    """folder: the mod's resources. The biomes are those the generator made (biomes.OWN), so build or load the world first."""
    d, a = os.path.join(folder, 'data', 'macondo'), os.path.join(folder, 'assets', 'macondo'); src = os.path.join(rp.NS, 'sounds')
    for n in biomes.OWN: _dump(os.path.join(d, 'worldgen', 'biome', n[8:] + '.json'), json.loads(json.dumps(mechanics.biome_json(n[8:])).replace('minecraft:tinted_leaves', PETAL)))
    _dump(os.path.join(d, 'clicks.json'), CLICKS)
    _dump(os.path.join(d, 'pictures.json'), es.PICTURES)
    shutil.copytree(src, os.path.join(a, 'sounds'), dirs_exist_ok=True); pictures(os.path.join(a, 'textures'))
    long = lambda f: sounds.sf.info(os.path.join(src, f + '.ogg')).duration > 5
    _dump(os.path.join(a, 'sounds.json'), {e: {'sounds': [{'name': 'macondo:' + f, 'attenuation_distance': reach, 'volume': v, 'stream': long(f)} for f in sounds.files(e)]} for e, (_, _, reach, v) in sounds.SOUNDS.items()})
    for old, new in [('item/travel_scroll', 'item/parchment'), ('entity/people/remedios_beauty_slim', 'entity/remedios'), *((f'particle/petal_{n}',) * 2 for n in range(4))]:
        q = os.path.join(a, 'textures', new + '.png'); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy(os.path.join(rp.NS, 'textures', old + '.png'), q)
    for n in ('petal', 'page', 'dust', 'glint'): _dump(os.path.join(a, 'particles', n + '.json'), {'textures': [f'macondo:{n}_{i}' for i in range(4)]})
    m = json.load(open(os.path.join(rp.NS, 'models', 'item', 'travel_scroll.json'), encoding='utf-8')); m['textures'] = {'layer0': 'macondo:item/parchment'}; m['display']['firstperson_righthand'] = {'rotation': [0, -90, 20], 'translation': [1.13, 2.4, 1.13], 'scale': [.34, .34, .34]}
    _dump(os.path.join(a, 'models', 'item', 'parchment.json'), m); _dump(os.path.join(a, 'items', 'parchment.json'), {'model': {'type': 'minecraft:model', 'model': 'macondo:item/parchment'}})


def _hex(s): return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)


def _ramp(v, *cols):
    """v (0..1) as one of the colours, neighbours mixed like in a drawn texture."""
    c = np.array([_hex(q) for q in cols]); return c[np.clip((v * len(cols)).astype(int), 0, len(cols) - 1)]


def _waves(n, m, r, f0=1, f1=7):
    """Seamless soft noise of n rows and m columns, 0..1."""
    y, x = np.mgrid[0:n, 0:m]; a = np.zeros((n, m))
    for _ in range(26): k, l = r.integers(-f1, f1 + 1, 2); a += np.sin(2 * np.pi * (k * x / m + l * y / n) + r.uniform(0, 7)) / (f0 + np.hypot(k, l))
    return (a - a.min()) / np.ptp(a)


def pictures(folder):
    """The scroll of the travel screen (one sheet, see ScrollScreen), torn pages, dust and the glint of the little fishes."""
    r = np.random.default_rng(1967); im = np.zeros((256, 256, 4)); put = lambda x, y, c: im.__setitem__((slice(y, y + c.shape[0]), slice(x, x + c.shape[1])), c)
    rgba = lambda c, a=255: np.concatenate([c, np.broadcast_to(np.asarray(a, float)[..., None] if np.ndim(a) else [[[a]]], (*c.shape[:2], 1))], 2)
    paper = lambda n, m, v: _ramp(np.clip(v + r.normal(0, .07, (n, m)), 0, .999), 'd9bd84', 'e0c791', 'e6cf9c', 'ead6a6', 'eedcb0', 'f1e1b9')
    v = .25 + .6 * _waves(128, 128, r) + .12 * (_waves(128, 128, r, .2, 30) - .5); put(0, 0, rgba(paper(128, 128, v)))                                # the sheet, repeats every 128
    for x0, flip in ((128, False), (144, True)):                                                                                                    # torn sides
        w = 3 + 5 * _waves(128, 1, r, .4, 12)[:, 0]; x = np.arange(12)[None] - w[:, None]; c = paper(128, 12, v[:, :12] - .35 * np.exp(-np.maximum(x, 0) / 2.2)); c[(x >= 0) & (x < 1)] = _hex('a9854c'); q = rgba(c, np.where(x < 0, 0, 255)); put(x0, 0, q[:, ::-1] if flip else q)
    t = np.linspace(0, 1, 18); lit = np.clip(.98 - 1.25 * (t - .22) ** 2 * 1.9, 0, 1); roll = paper(18, 64, np.repeat(lit[:, None], 64, 1) * .95 + .1 * (_waves(18, 64, r) - .5))                 # the rolls: a cylinder of paper on a wooden rod
    roll *= (.55 + .45 * np.clip(1.25 - 1.1 * np.abs(t - .3), 0, 1))[:, None, None]; put(16, 139, rgba(roll)); im[139, 16:80, :3] = _hex('f6e8c4'); im[156, 16:80, :3] = _hex('6d4c24')
    for x0, s in ((0, 1), (80, -1)):                                                                                                                # turned wooden ends, 16 x 24
        e = np.zeros((24, 16, 4)); prof = [0, 3, 4, 5, 4, 3, 2, 4, 6, 7, 6, 4, 3, 9, 9, 9]
        for x, h in enumerate(prof):
            for y in range(12 - h, 12 + h):
                k = (y - 12 + h) / (2 * h); c = _ramp(np.array([np.clip(1 - abs(k - .28) * 1.5, 0, .99)]), '3a2412', '55351a', '74491f', '97632c', 'bb8443', 'dcae6a')[0] if x < 13 else _ramp(np.array([np.clip(1 - abs(k - .3) * 1.35, 0, .99)]), '7d5a2c', '9f7840', 'c6a162', 'e2c78d', 'f3e3bb')[0]
                e[y, x] = (*c, 255)
        a = e[..., 3] > 0; o = np.zeros_like(a)
        for dy, dx in ((0, 1), (1, 0), (-1, 0), (0, -1)): o |= np.roll(a, (dy, dx), (0, 1))
        o[:, -1] &= a[:, -1] | (np.abs(np.arange(24) - 11.5) < 10.5); e[o & ~a] = (40, 24, 10, 255); put(x0, 136, e[:, ::s])
    y, x = np.mgrid[0:32, 0:32] - 15.5; d = np.hypot(x, y) + .9 * np.sin(np.arctan2(y, x) * 7 + 1) + .5 * np.sin(np.arctan2(y, x) * 11); k = np.clip(.62 - (x + y) / 52 + (np.abs(d - 10.5) < 1.2) * np.where(x + y > 0, .22, -.25), 0, .99)          # red wax
    put(160, 0, rgba(_ramp(k, '5a0f14', '7a161b', '961d22', 'b3282d', 'cc4238', 'e06a55'), np.where(d < 14.2, 255, 0)))
    fish = ['....11......', '..111111..1.', '.12111111.11', '1311111211..', '.12111111.11', '..111111..1.', '....11......']; col = {'1': 'f0b429', '2': 'b87a12', '3': 'b3282d'}
    for y0, own in ((0, True), (8, False)):                                                                                                          # a caught fish, one still missing
        for j, l in enumerate(fish):
            for i, ch in enumerate(l):
                if ch != '.': im[y0 + j, 200 + i] = (*(_hex(col[ch]) if own else _hex('b99a62')), 255 if own else 150)
    for i, l in enumerate(fish):                                                                                                                    # pressed into the wax
        for j, ch in enumerate(l):
            if ch != '.': im[12 + i, 160 + 10 + j, :3] = im[12 + i, 160 + 10 + j, :3] * .62
    save = lambda n, q: (os.makedirs(os.path.dirname(os.path.join(folder, n)), exist_ok=True), Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).save(os.path.join(folder, n + '.png')))
    save('gui/scroll', im)
    for n in range(4):
        h = 16; q = rgba(paper(h, h, .5 + .5 * _waves(h, h, r))); m = 2 + (r.random((4, h)) * 2).astype(int); y, x = np.mgrid[0:h, 0:h]; q[(x < m[0][:, None]) | (x >= h - m[1][:, None]) | (y < m[2][None]) | (y >= h - m[3][None])] = 0          # a torn page with lines of writing
        for l in range(4, 12, 2):
            for i in range(4, 12):
                if r.random() < .72: q[l, i, :3] = _hex('5a3a18')
        save(f'particle/page_{n}', q)
        y, x = np.mgrid[0:8, 0:8] - 3.5; b = np.clip(1.15 - np.hypot(x, y) / 3.6 + r.normal(0, .16, (8, 8)), 0, 1); save(f'particle/dust_{n}', rgba(np.full((8, 8, 3), 255.), b * 235))
        g = np.zeros((7, 7, 4)); s = (1, 2, 3, 2)[n]; g[3, 3 - s:4 + s] = g[3 - s:4 + s, 3] = (255, 214, 92, 255); g[3, 3] = (255, 250, 220, 255); save(f'particle/glint_{n}', g)
