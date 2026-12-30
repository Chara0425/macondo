"""Writes the finished world as a Minecraft 1.21.11 save folder."""
import os
import struct
import uuid
import zlib

import numpy as np

from . import blocks as bl
from . import nbt, objects
from .world import X0, Y0, Y1, Z0

DATA_VERSION = 4671
_PAL = [None] * bl.STATE_COUNT


def _entry(sid):
    if sid >= objects.THING: return objects.state(sid)
    if _PAL[sid] is None:
        p = bl.STATE_PROPS[sid]
        _PAL[sid] = {'Name': 'minecraft:' + bl.STATE_NAME[sid], **({'Properties': dict(p)} if p else {})}
    return _PAL[sid]


def _pack(idx, bits):
    per = 64 // bits; n = -(-len(idx) // per)
    v = np.zeros(n * per, np.uint64); v[:len(idx)] = idx
    sh = (np.arange(per, dtype=np.uint64) * np.uint64(bits))
    return nbt.LongArray(np.bitwise_or.reduce(v.reshape(n, per) << sh, axis=1))


def _solid(name): return {'palette': [{'Name': 'minecraft:' + name}]}


def _section(cube):
    u, inv = np.unique(cube, return_inverse=True)
    d = {'palette': [_entry(int(i)) for i in u]}
    if len(u) > 1: d['data'] = _pack(inv.ravel().astype(np.uint64), max(4, int(np.ceil(np.log2(len(u))))))
    return d


_floor_section = None


def chunk(w, cx, cz, ox, oz, ents_by_chunk, be_by_chunk):
    """NBT of the chunk whose world position before the shift is (cx, cz); (ox, oz) shifts it, in chunks."""
    global _floor_section
    i, k = cx * 16 - X0, cz * 16 - Z0
    col = w.a[:, k:k + 16, i:i + 16]
    bi = w.biome[k // 4:k // 4 + 4, i // 4:i // 4 + 4]
    u, inv = np.unique(bi, return_inverse=True)
    names = [w.biome_names[j] for j in u]; names = [n if ':' in n else 'minecraft:' + n for n in names]
    biomes = {'palette': names}
    if len(u) > 1: biomes['data'] = _pack(np.tile(inv.reshape(4, 4), (4, 1, 1)).ravel().astype(np.uint64), int(np.ceil(np.log2(len(u)))))
    if _floor_section is None:
        f = np.full((16, 16, 16), bl.S('deepslate'), np.uint16); f[0] = bl.S('bedrock'); _floor_section = _section(f)
    secs = [{'Y': nbt.Byte(-4), 'block_states': _floor_section, 'biomes': biomes}]
    for y in (-3, -2, -1): secs.append({'Y': nbt.Byte(y), 'block_states': _solid('deepslate' if y < -1 else 'stone'), 'biomes': biomes})
    for y in range((Y1 - Y0) // 16):
        cube = col[y * 16:y * 16 + 16]
        secs.append({'Y': nbt.Byte(y + Y0 // 16), 'block_states': _section(cube), 'biomes': biomes})
    for y in range(Y1 // 16, 20): secs.append({'Y': nbt.Byte(y), 'block_states': _solid('air'), 'biomes': biomes})
    bes = []
    for (x, y, z), d in be_by_chunk.get((cx, cz), {}).items():
        e = {'id': _be_of(w._get(x, y, z)), 'x': x + ox * 16, 'y': y, 'z': z + oz * 16, 'keepPacked': nbt.Byte(0)}
        e.update({q: v for q, v in d.items() if q not in ('x', 'y', 'z')}); bes.append(e)
    return {'DataVersion': DATA_VERSION, 'xPos': cx + ox, 'yPos': -4, 'zPos': cz + oz, 'Status': 'minecraft:full', 'LastUpdate': nbt.Long(0), 'InhabitedTime': nbt.Long(0),
            'isLightOn': nbt.Byte(0), 'sections': secs, 'block_entities': bes, 'block_ticks': [], 'fluid_ticks': [], 'PostProcessing': [[] for _ in range(24)],
            'structures': {'starts': {}, 'References': {}}, 'Heightmaps': {}}


_BE = {'sign': 'sign', 'hanging_sign': 'hanging_sign', 'chest': 'chest', 'bed': 'bed', 'banner': 'banner', 'skull': 'skull', 'head': 'skull', 'shulker_box': 'shulker_box', 'campfire': 'campfire',
       'shelf': 'shelf', 'copper_golem_statue': 'copper_golem_statue'}
_SAME = {'barrel', 'lectern', 'bell', 'decorated_pot', 'furnace', 'smoker', 'blast_furnace', 'brewing_stand', 'jukebox', 'enchanting_table', 'chiseled_bookshelf', 'hopper', 'dispenser', 'dropper',
         'beacon', 'conduit', 'daylight_detector', 'command_block', 'end_portal', 'trapped_chest', 'ender_chest', 'crafter', 'beehive', 'comparator', 'sculk_sensor'}


def _be_id(name):
    """Block entity type of a block, or None."""
    if name in _SAME: return 'minecraft:' + name
    if name == 'bee_nest': return 'minecraft:beehive'
    if name.endswith('command_block'): return 'minecraft:command_block'
    if name.endswith('hanging_sign'): return 'minecraft:hanging_sign'
    if name.endswith('campfire'): return 'minecraft:campfire'
    for k, v in _BE.items():
        if name == k or name.endswith('_' + k): return 'minecraft:' + v
    return None


_HAS_BE = np.concatenate([bl.ids_where(lambda n, p: _be_id(n) is not None), np.zeros(64, bool)])


def _be_of(sid): return 'macondo:thing' if sid >= objects.THING else _be_id(bl.STATE_NAME[sid])


def region_files(folder, sub, chunks):
    """chunks: {(cx, cz): nbt root}."""
    os.makedirs(os.path.join(folder, sub), exist_ok=True); regs = {}
    for (cx, cz), root in chunks: regs.setdefault((cx >> 5, cz >> 5), {})[(cx & 31, cz & 31)] = zlib.compress(nbt.dumps(root), 6)
    for (rx, rz), cs in regs.items():
        head = bytearray(8192); body = []; at = 2
        for (x, z), data in sorted(cs.items(), key=lambda t: (t[0][1], t[0][0])):
            blob = struct.pack('>iB', len(data) + 1, 2) + data; n = -(-len(blob) // 4096)
            struct.pack_into('>I', head, 4 * (x + z * 32), (at << 8) | n); body.append(blob.ljust(n * 4096, b'\0')); at += n
        with open(os.path.join(folder, sub, f'r.{rx}.{rz}.mca'), 'wb') as f: f.write(bytes(head)); f.write(b''.join(body))


def write_world(w, folder, ox=0, oz=0, chunks=None):
    """Blocks, block entities and entities of w into folder/region and folder/entities, shifted by (ox, oz) chunks."""
    a = w.a
    ys, zs, xs = [], [], []
    for y in range(a.shape[0]):
        z, x = np.nonzero(_HAS_BE[a[y]]); ys.append(np.full(len(z), y)); zs.append(z); xs.append(x)
    for y, z, x in zip(np.concatenate(ys), np.concatenate(zs), np.concatenate(xs)):
        w.be.setdefault((int(x) + X0, int(y) + Y0, int(z) + Z0), {})
    be = {}
    for (x, y, z), d in w.be.items():
        if _be_of(w._get(x, y, z)): be.setdefault((x >> 4, z >> 4), {})[(x, y, z)] = d
    rng = np.random.default_rng(5); ents = {}
    for e in w.ents:
        d = {k: v for k, v in e.items() if not k.startswith('_')}
        p = d['Pos']; cx, cz = int(np.floor(p[0])) >> 4, int(np.floor(p[2])) >> 4
        if ox or oz:
            d['Pos'] = [nbt.Double(p[0] + ox * 16), p[1], nbt.Double(p[2] + oz * 16)]
            if 'block_pos' in d: b = d['block_pos']; d['block_pos'] = nbt.IntArray([b[0] + ox * 16, b[1], b[2] + oz * 16])
        d.setdefault('UUID', nbt.IntArray([int(v) for v in rng.integers(-2 ** 31, 2 ** 31 - 1, 4)])); d.setdefault('Motion', [nbt.Double(0)] * 3)
        ents.setdefault((cx, cz), []).append(d)
    cs = chunks or [(x, z) for z in range(Z0 // 16, -Z0 // 16) for x in range(X0 // 16, -X0 // 16)]
    region_files(folder, 'region', (((cx + ox, cz + oz), chunk(w, cx, cz, ox, oz, ents, be)) for cx, cz in cs))
    region_files(folder, 'entities', (((cx + ox, cz + oz), {'DataVersion': DATA_VERSION, 'Position': nbt.IntArray([cx + ox, cz + oz]), 'Entities': l}) for (cx, cz), l in ents.items()))
    return sum(len(v) for v in ents.values()), sum(len(v) for v in be.values())
