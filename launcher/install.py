"""Puts the finished pack into a PCL folder the way a launcher would: fetches what the list names, checks it, lays the rest over it. Next to the other versions, none of them is touched.
python install.py <.minecraft folder> <folder with Fabric's libraries> <the .mrpack> [name of the new version]"""
import hashlib
import json
import os
import shutil
import sys
import urllib.request
import zipfile

ROOT, LIBS, PACK = sys.argv[1:4]; FROM = '1.21.11-OptiFine_J9'
FABRIC = [('org.ow2.asm', 'asm', '9.10.1'), ('org.ow2.asm', 'asm-analysis', '9.10.1'), ('org.ow2.asm', 'asm-commons', '9.10.1'), ('org.ow2.asm', 'asm-tree', '9.10.1'), ('org.ow2.asm', 'asm-util', '9.10.1'),
          ('net.fabricmc', 'sponge-mixin', '0.17.5+mixin.0.8.7'), ('net.fabricmc', 'intermediary', '1.21.11'), ('net.fabricmc', 'fabric-loader', '0.20.1')]


def main():
    z = zipfile.ZipFile(PACK); index = json.loads(z.read('modrinth.index.json')); name = sys.argv[4] if len(sys.argv) > 4 else index['name']; old, new = (os.path.join(ROOT, 'versions', n) for n in (FROM, name))
    if os.path.exists(new): sys.exit('这个版本已经有了，先把它移走：' + new)
    os.makedirs(new); d = json.load(open(os.path.join(old, FROM + '.json'), encoding='utf-8')); d['id'] = name; d['mainClass'] = 'net.fabricmc.loader.impl.launch.knot.KnotClient'; g = d['arguments']['game']; i = g.index('--tweakClass'); del g[i:i + 2]
    d['libraries'] = [{'name': ':'.join(l), 'url': 'https://maven.fabricmc.net/'} for l in FABRIC] + [l for l in d['libraries'] if not l['name'].startswith('optifine:')]
    with open(os.path.join(new, name + '.json'), 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=4)
    shutil.copy(os.path.join(old, FROM + '.jar'), os.path.join(new, name + '.jar'))
    for a, b, v in FABRIC:
        p = os.path.join(ROOT, 'libraries', *a.split('.'), b, v); f = f'{b}-{v}.jar'; os.makedirs(p, exist_ok=True)
        if not os.path.exists(os.path.join(p, f)): shutil.copy(os.path.join(LIBS, f), p)
    for f in index['files']:
        b = urllib.request.urlopen(urllib.request.Request(f['downloads'][0], headers={'User-Agent': 'macondo-launcher-pack/1.0'})).read(); assert len(b) == f['fileSize'] and hashlib.sha512(b).hexdigest() == f['hashes']['sha512'], f['path']
        p = os.path.join(new, f['path']); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b); print('fetched', f['path'])
    for n in z.namelist():
        if n.startswith('overrides/') and not n.endswith('/'): p = os.path.join(new, *n.split('/')[1:]); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(z.read(n))
    os.makedirs(os.path.join(new, 'PCL'), exist_ok=True); open(os.path.join(new, 'PCL', 'Setup.ini'), 'w', encoding='utf-8', newline='\r\n').write('VersionArgumentIndieV2:True\n')          # its own mods and saves, not the shared ones
    print('ready:', new)


if __name__ == '__main__': main()
