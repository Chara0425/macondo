"""Which blocks have to vanish and come back so that the town rises out of the bare river bank, and when: writes SPF/grow.npz.

pos   (n, 3) int16   x y z of every block between x -200..260, z -210..240 in which the finished town differs from the bare terrain
time  (n,)  float32  0..1, when it comes: a wave from the river to the west, in every place ground, then walls from the floor up, then trees, then furniture
base  (n,)  uint16   what lies there before, index into names (names with properties, as in a command)
kind  (n,)  uint8    0 ground and streets, 1 buildings, 2 plants, 3 furniture, lamps' light and other holders of things
lot   (n,)  int32    number of the piece of building it rises with, -1 for the rest
wild  (n,)  bool     the empty land further east (x + 2048) has the very same block here
SPF/grow_far.npz is the same for x -512..-201 (banana company and rain), which can be seen on the horizon behind the town; its times follow the same wave.
SPF/grow.bin and SPF/grow_all.bin (town, town and west) hold the same in the order of time, as Growth.java of the camera mod reads it: count, length of the names, names with line breaks, then x y z name (short), time (float)."""
import os
import struct

import numpy as np
from scipy import ndimage as ndi

import town as T
from town import SPF, bl
from macondo.paths import WORLD

Z0, Z1 = -210, 240
THING = 65535


def finished(rx0):
    """State ids of the four regions from x = rx0 * 512 on; cells that hold furniture are THING."""
    keep = T._state; T._state = lambda p: THING if p['Name'] == 'macondo:thing' else keep(p)
    try: return T.read_blocks(rx0)[0]
    finally: T._state = keep


def lots(tall, r):
    """Footprint cut into pieces of a house's size: connected parts, large ones cut along a crooked net."""
    lab, n = ndi.label(tall, np.ones((3, 3))); out = np.full(tall.shape, -1); k = 0
    for i, s in enumerate(ndi.find_objects(lab), 1):
        z, x = np.nonzero(lab[s] == i)
        if len(z) < 6: continue
        a = max(1, round(np.ptp(z) / 13)) * max(1, round(np.ptp(x) / 13)); c = np.stack([z, x], 1)[r.choice(len(z), min(a, len(z)), replace=False)].astype(float); P = np.stack([z, x], 1)
        for _ in range(8): q = ((P[:, None] - c) ** 2).sum(-1).argmin(1); c = np.array([P[q == j].mean(0) if (q == j).any() else c[j] for j in range(len(c))])
        out[z + s[0].start, x + s[1].start] = k + q; k += len(c)
    return out, k


P = []


def binary(file, parts):
    pos, t, n = (np.concatenate(q) for q in zip(*parts)); names, i = np.unique(n, return_inverse=True); o = np.argsort(t, kind='stable'); b = np.zeros(len(t), [('p', '<i2', 3), ('n', '<i2'), ('t', '<f4')]); b['p'], b['n'], b['t'] = pos[o], i[o], t[o]; q = '\n'.join(names.tolist()).encode()
    with open(os.path.join(SPF, file), 'wb') as f: f.write(struct.pack('<ii', len(t), len(q)) + q + b.tobytes())


def part(town, land, X0, X1, file, scale=None):
    cut = np.s_[:, Z0 + 512:Z1 + 513, X0 + 512:X1 + 513]; a, e = town[cut], land[cut]; b = np.load(os.path.join(WORLD, 'base_blocks.npy'), mmap_mode='r')[cut].astype(np.uint16); h = np.load(os.path.join(WORLD, 'base_height.npy'))[cut[1:]]; r = np.random.default_rng(1967); d = a != b; y, z, x = np.nonzero(d); s = a[d]; print(len(y), 'blocks')
    plant = np.zeros(65536, bool); plant[:bl.STATE_COUNT] = bl.ids_where(lambda n, p: n.endswith(('leaves', '_log', '_wood', '_sapling', 'vine', 'vines', 'grass', 'fern', '_tulip', 'bush', 'roots', 'azalea', 'petals', 'flowers', 'blossom', 'lily_pad', 'bamboo', 'sugar_cane', 'moss_carpet', 'dripleaf', '_stem')) and not n.startswith('stripped') or n in (
        'dandelion', 'poppy', 'allium', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'blue_orchid', 'lilac', 'peony', 'sunflower', 'wheat', 'carrots', 'potatoes', 'melon', 'pumpkin', 'cactus', 'leaf_litter', 'firefly_bush', 'tall_seagrass', 'seagrass', 'kelp', 'cocoa', 'lily_of_the_valley', 'torchflower', 'pitcher_plant'))
    air = np.zeros(65536, bool); air[:bl.STATE_COUNT] = bl.IS_AIR; thing = np.zeros(65536, bool); thing[THING] = True; thing[:bl.STATE_COUNT] = bl.ids_where(lambda n, p: n in ('light', 'barrier', 'lantern', 'chest', 'barrel', 'flower_pot', 'bell', 'lectern') or n.endswith(('carpet', 'candle', 'torch', '_bed', '_banner', '_shelf', '_lantern', 'button', 'lever')) or n.startswith('potted_'))
    timber = plant.copy(); wood = np.zeros(65536, bool); wood[:bl.STATE_COUNT] = bl.ids_where(lambda n, p: n.endswith(('_log', '_wood')) and not n.startswith('stripped')); leaf = np.zeros(65536, bool); leaf[:bl.STATE_COUNT] = bl.ids_where(lambda n, p: n.endswith('leaves'))
    near = np.stack([ndi.maximum_filter(np.asarray(leaf[a[k]]), 7) for k in range(a.shape[0])]); timber[wood] = False                          # a log is a tree only if leaves hang near it or above it
    tree = near.copy(); [np.logical_or(tree[k], tree[k + 1], out=tree[k]) for k in range(a.shape[0] - 2, 0, -1)]; up = np.maximum(h, 60); above = y > up[z, x]
    kind = np.where(thing[s], 3, np.where(timber[s] | wood[s] & tree[y, z, x] & (ndi.uniform_filter1d(wood[a].astype(np.float32), 9, axis=0)[y, z, x] > .4), 2, np.where(above & ~air[s], 1, 0))).astype(np.uint8)
    wall = np.zeros(d.shape[1:], int); np.add.at(wall, (z[kind == 1], x[kind == 1]), 1); L, n = lots(ndi.binary_closing(wall >= 3, np.ones((2, 2))), r); lot = np.where(kind == 1, L[z, x], -1); print(n, 'pieces of buildings'); wave = lambda X: .54 * np.clip((215. - X) / 400, 0, 1.1)
    c = np.array(ndi.center_of_mass(np.ones(L.shape), L, np.arange(n))); start = wave(c[:, 1] + X0) + .05 + r.uniform(0, .10, n); lo = np.full(n, 999); hi = np.zeros(n, int); m = lot >= 0; np.minimum.at(lo, lot[m], y[m]); np.maximum.at(hi, lot[m], y[m]); span = np.maximum(hi - lo, 7)
    t = wave(x + X0) + r.uniform(0, .035, len(x)); lone = (kind == 1) & ~m; t[lone] += .08 + .008 * np.clip(y[lone] - up[z[lone], x[lone]], 0, 12); t[m] = start[lot[m]] + (y[m] - lo[lot[m]]) / span[lot[m]] * (.09 + .004 * np.minimum(span[lot[m]], 20)) + r.uniform(0, .008, m.sum())
    g = kind == 2; clump = r.uniform(0, .06, (L.shape[0] // 9 + 1, L.shape[1] // 9 + 1)); t[g] += .15 + clump[z[g] // 9, x[g] // 9] + .004 * np.clip(y[g] - up[z[g], x[g]], 0, 30); f = kind == 3; own = L[z, x]; t[f] = np.where(own[f] >= 0, start[own[f]] + .2, wave(x[f] + X0) + .2) + r.uniform(0, .13, f.sum())
    scale = scale or (t.min(), np.ptp(t)); t = np.clip((t - scale[0]) / scale[1], 0, 1); u, base = np.unique(b[d], return_inverse=True); names = np.array(['minecraft:' + bl.text_of(int(i)) for i in u]); o = np.argsort(t, kind='stable')
    np.savez_compressed(os.path.join(SPF, file), pos=np.stack([x + X0, y, z + Z0], 1).astype(np.int16)[o], time=t.astype(np.float32)[o], base=base.astype(np.uint16)[o], names=names, kind=kind[o], lot=lot.astype(np.int32)[o], wild=(e[d] == s)[o])
    P.append((np.stack([x + X0, y, z + Z0], 1)[o], t[o], names[base][o])); print(dict(zip(('ground', 'buildings', 'plants', 'things'), np.bincount(kind, minlength=4).tolist())), 'also in the empty land', int((e[d] == s).sum()), 'base names', len(names)); return scale


def main(): a, e = finished(-1), finished(3); part(a, e, -512, -201, 'grow_far.npz', part(a, e, -200, 260, 'grow.npz')); binary('grow.bin', P[:1]); binary('grow_all.bin', P)


if __name__ == '__main__': main()
