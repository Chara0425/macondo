"""Once, before the first build: takes the block list, models and pictures of Minecraft 1.21.11 out of the installed game and makes the bare land.
python prepare.py [version folder] [java.exe]        needs numpy, scipy, numba, Pillow, soundfile"""
import json
import os
import shutil
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from macondo.paths import ASSETS, WORK

VERSION = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('MACONDO_MC', r'D:\PCL\.minecraft'), r'versions\1.21.11-OptiFine_J9')
JAVA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ['APPDATA'], r'.minecraft\runtime\java-runtime-delta\bin\java.exe')
WANT = ('assets/minecraft/blockstates/', 'assets/minecraft/font/include/', 'assets/minecraft/items/', 'assets/minecraft/models/', 'assets/minecraft/textures/', 'data/minecraft/worldgen/biome/')


def libraries(name):
    """The game's class path, from the version's own file list."""
    root = os.path.join(os.path.dirname(os.path.dirname(VERSION)), 'libraries'); out = []
    for l in json.load(open(os.path.join(VERSION, name + '.json'), encoding='utf-8'))['libraries']:
        p = l.get('downloads', {}).get('artifact', {}).get('path')
        if not p: g, a, v = l['name'].split(':')[:3]; p = f"{g.replace('.', '/')}/{a}/{v}/{a}-{v}.jar"
        if os.path.exists(os.path.join(root, p)): out.append(os.path.join(root, p))
    return out


def main():
    name = os.path.basename(VERSION.rstrip('\\/')); jar = os.path.join(VERSION, name + '.jar'); os.makedirs(ASSETS, exist_ok=True)
    with zipfile.ZipFile(jar) as z:
        for n in z.namelist():
            if n.startswith(WANT) and not n.endswith('/'): z.extract(n, ASSETS)
    gen = os.path.join(WORK, 'reports'); cp = os.pathsep.join([p for p in libraries(name) if 'optifine' not in p.lower()] + [jar])
    subprocess.run([JAVA, '-cp', cp, 'net.minecraft.data.Main', '--reports', '--output', gen], check=True, cwd=WORK); shutil.copy(os.path.join(gen, 'reports', 'blocks.json'), ASSETS)
    root = os.path.join(os.path.dirname(os.path.dirname(VERSION)), 'assets')                  # the game's Chinese letters
    index = json.load(open(os.path.join(root, 'indexes', json.load(open(os.path.join(VERSION, name + '.json'), encoding='utf-8'))['assetIndex']['id'] + '.json'), encoding='utf-8'))['objects']
    with open(os.path.join(ASSETS, 'unifont.hex'), 'wb') as f:
        for n in ('unifont_jp', 'unifont'):
            h = index[f'minecraft/font/{n}.zip']['hash']
            with zipfile.ZipFile(os.path.join(root, 'objects', h[:2], h)) as z: f.write(b''.join(z.read(q) for q in z.namelist() if q.endswith('.hex')))
    from macondo import terrain
    terrain.build().store('base')


if __name__ == '__main__': main()
