"""Builds the map and everything the mod needs to draw it: terrain, zones, wilderness, things, people, rules.
python build_all.py <output folder> [--assets] [--zones a,b,c] [--no-empty]        (first of all, once: python prepare.py)"""
import argparse
import importlib
import os
import shutil
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from macondo.paths import WORK
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(WORK, 'numba'))          # not beside the sources
from macondo import blocks as bl, catalog, connect, crowd, flora, level, modpack, nbt, objects, rp, rules, save, shapes, stock, title, tongues, wild, zone_village
from macondo.blocks import S
from macondo.world import World

ZONES = ['railway', 'galleon', 'rain', 'company', 'southbank', 'wilds', 'gypsies', 'village', 'turks', 'west', 'south', 'across', 'plaza', 'yard', 'house']
_plant = bl.ids_where(lambda n, p: n in connect._plants and p.get('half') != 'upper')
_soil = bl.ids_where(lambda n, p: n in connect._soil)
_upper = bl.ids_where(lambda n, p: n in connect._plants and p.get('half') == 'upper')


def weed(w):
    """Take away small plants whose ground has become something they cannot stand on."""
    a = w.a; n = 0
    for y in range(41, 190):
        bad = _plant[a[y]] & ~_soil[a[y - 1]]
        if bad.any(): z, x = np.nonzero(bad); n += len(z); two = _upper[a[y + 1, z, x]]; a[y, z, x] = 0; a[y + 1, z[two], x[two]] = 0
    return n


def blood(w, mods):
    cells = []
    for m in ('plaza', 'across', 'house'):
        cells += list(getattr(mods[m], 'BLOOD', [])) if m in mods else []
    laid = 0
    for x, y, z in cells:
        if w.name(x, y - 1, z) == 'dirt_path': w.set(x, y - 1, z, 'coarse_dirt')          # nothing can be laid on a path
        if w.name(x, y, z).endswith('_door') or not connect._FULL[w.get(x, y - 1, z), 1] and not w.name(x, y - 1, z).endswith(('_slab', '_stairs')): continue
        w.set(x, y, z, 'redstone_wire[power=9]'); laid += 1
    return laid, len(cells)


def zones(w, names):
    mods = {}
    for n in names:
        t = time.time(); w.tag = n; w.rng = np.random.default_rng(sum(map(ord, n)) * 7919)
        others, w.ents = w.ents, []                      # a zone sees only its own entities
        mods[n] = importlib.import_module('macondo.zone_' + n); mods[n].build(w); print(f'{n}: {time.time() - t:.1f}s, {len(w.ents)} entities', flush=True)
        w.ents = others + w.ents
    return mods


def assemble(names):
    w = World.load(); base = World.load()
    mods = zones(w, names)
    print('blood trail cells', blood(w, mods))
    wild.clear_river(w, base); wild.grow(w, base); flora.retint(w); print('weeded', weed(w)); connect.join(w); print('doors turned', connect.hang(w)); print('barrels and chests filled, finds', stock.fill(w))
    return w


def assets():
    """Models, skins, paintings, sounds, petals (about three minutes). The zones add models of their own while they build."""
    from macondo import people, petals, props_a, props_b, scroll, sounds
    for m in (props_a, props_b, people, sounds, petals, scroll): t = time.time(); m.build(); print(m.__name__, f'{time.time() - t:.0f}s', flush=True)


def icon(folder):
    """The little gold fish as the picture in the world list."""
    im = rp.view('goldfish', 256, 30, 25).crop((36, 36, 240, 240)); a = np.array(im).astype(float); bg = np.abs(a - (205, 212, 220)).max(-1) < 3; y, x = np.mgrid[0:204, 0:204]; r = np.hypot(x - 102, y - 102) / 145
    a[bg] = (np.array([232, 214, 170.]) * (1 - .45 * r[..., None] ** 2))[bg]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((64, 64), Image.LANCZOS).save(os.path.join(folder, 'icon.png'))


def finish(w, out, res, name='马孔多', empty=True):
    """From the finished block array to the save folder, and what the mod needs to draw it (res: the mod's generated resources)."""
    t = time.time(); shutil.rmtree(out, ignore_errors=True); shutil.rmtree(res, ignore_errors=True)
    for e in w.ents:
        if e['id'].endswith('_boat'): e['Invulnerable'] = nbt.Byte(1)          # a bare hand breaks a boat even in adventure mode
    [shapes.item('macondo:' + n) for n in rules.SHAPES]; people, count = objects.settle(w); rules.boxes(w); print('things', dict(count), catalog.reach(w), 'cells they reach into,', len(people), 'people', flush=True)
    used = [p['m'] for d in w.be.values() if 'T' in d for x in d['T'] for p in x['p']] + catalog.write(res) + crowd.shapes_needed(people) + rules.SHAPES; print('mod', modpack.write(res, used), flush=True); print('worn', modpack.worn(res, w.ents))
    rules.write(out, w); rules.resources(res); print(crowd.write(res, people)); title.build(res); tongues.write(res); down = [p for p in people if 'mac_rise' not in str(p)]          # she who rises is drawn by the ascent
    w.ents = rules.movers(w.ents) + crowd.convert(down); print('entities, block entities', save.write_world(w, out), f'{time.time() - t:.0f}s', flush=True)
    if empty: e = World.load(); b = World.load(); zone_village.bare_stones(e); wild.clear_river(e, b); wild.grow(e, b); flora.retint(e); weed(e); connect.join(e); objects.settle(e); save.write_world(e, out, ox=rules.FAR // 16); print('empty land', f'{time.time() - t:.0f}s')
    s = w.marks['spawn']; level.write_level(out, name, (*s['pos'], s.get('yaw', 90), s.get('pitch', 0)), packs=()); icon(out)
    print('done', f'{time.time() - t:.0f}s', sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(out) for f in fs) // 1000000, 'MB')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out', help='the save folder to write'); ap.add_argument('--zones', default=','.join(ZONES)); ap.add_argument('--no-empty', action='store_true'); ap.add_argument('--assets', action='store_true', help='draw the models, skins and sounds first; needed once')
    ap.add_argument('--res', default=os.path.join(WORK, 'generated'), help="where the mod's generated resources go; mod/build.gradle looks there"); o = ap.parse_args(); t = time.time()
    if os.path.isdir(o.out) and os.listdir(o.out) and not os.path.exists(os.path.join(o.out, 'macondo_map.json')): sys.exit('这个文件夹里有别的东西，不是马孔多的存档，我不会删它：' + o.out)
    if o.assets: assets()
    w = assemble([z for z in o.zones.split(',') if z]); print('assembled', f'{time.time() - t:.0f}s'); finish(w, o.out, o.res, empty=not o.no_empty)


if __name__ == '__main__': main()
