"""Makes the game version "1.21.11-Macondo" next to the one that has OptiFine: Minecraft 1.21.11 with Fabric, OptiFine and the Macondo mod.
python install_pcl.py <.minecraft folder> <folder with Fabric's libraries> <folder with the mods, packs, the shader and the map>
The version it is copied from stays as it is.  Taking macondo.jar out of the new version's mods folder leaves the plain game with OptiFine and Fabric."""
import json
import os
import shutil
import sys

ROOT, LIBS, GOODS = sys.argv[1:4]
FROM, NAME = '1.21.11-OptiFine_J9', '1.21.11-Macondo'
FABRIC = [('org.ow2.asm', 'asm', '9.10.1'), ('org.ow2.asm', 'asm-analysis', '9.10.1'), ('org.ow2.asm', 'asm-commons', '9.10.1'), ('org.ow2.asm', 'asm-tree', '9.10.1'), ('org.ow2.asm', 'asm-util', '9.10.1'),
          ('net.fabricmc', 'sponge-mixin', '0.17.5+mixin.0.8.7'), ('net.fabricmc', 'intermediary', '1.21.11'), ('net.fabricmc', 'fabric-loader', '0.20.1')]


def main():
    old, new = (os.path.join(ROOT, 'versions', n) for n in (FROM, NAME)); town = os.path.join(new, 'saves', '马孔多')
    if os.path.exists(town): sys.exit('已经装过一次了。先把这个存档移走，它不会被盖掉：' + town)
    os.makedirs(new, exist_ok=True)
    d = json.load(open(os.path.join(old, FROM + '.json'), encoding='utf-8')); d['id'] = NAME; d['mainClass'] = 'net.fabricmc.loader.impl.launch.knot.KnotClient'
    g = d['arguments']['game']; i = g.index('--tweakClass'); del g[i:i + 2]
    # not Fabric's usual "-DFabricMcEmu=...": it makes the NVIDIA driver switch to a mode in which OptiFine's shaders run at half speed
    d['libraries'] = [{'name': ':'.join(l), 'url': 'https://maven.fabricmc.net/'} for l in FABRIC] + [l for l in d['libraries'] if not l['name'].startswith('optifine:')]
    with open(os.path.join(new, NAME + '.json'), 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=4)
    shutil.copy(os.path.join(old, FROM + '.jar'), os.path.join(new, NAME + '.jar'))
    for a, b, v in FABRIC:
        p = os.path.join(ROOT, 'libraries', *a.split('.'), b, v); os.makedirs(p, exist_ok=True); shutil.copy(os.path.join(LIBS, f'{b}-{v}.jar'), p)
    for n in ('mods', 'resourcepacks', 'shaderpacks', 'saves'): os.makedirs(os.path.join(new, n), exist_ok=True)
    for n in os.listdir(os.path.join(old, 'shaderpacks')): shutil.copy(os.path.join(old, 'shaderpacks', n), os.path.join(new, 'shaderpacks'))
    for n in ('optionsof.txt', 'optionsshaders.txt', 'servers.dat'): shutil.copy(os.path.join(old, n), new)
    light = os.listdir(os.path.join(GOODS, '光影'))[0]; shutil.copy(os.path.join(GOODS, '光影', light), os.path.join(new, 'shaderpacks')); p = os.path.join(new, 'optionsshaders.txt')
    with open(p, encoding='utf-8') as f: o = [l if not l.startswith('shaderPack=') else 'shaderPack=' + light for l in f.read().split('\n')]
    with open(p, 'w', encoding='utf-8') as f: f.write('\n'.join(o))
    packs = os.listdir(os.path.join(GOODS, '材质包'))
    for n in packs: shutil.copy(os.path.join(GOODS, '材质包', n), os.path.join(new, 'resourcepacks'))
    on = json.dumps(['vanilla', 'fabric'] + [f'file/{n}' for n in sorted(packs, key=lambda n: 'JICKLUS' not in n)], ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(old, 'options.txt'), encoding='utf-8') as f: o = [l for l in f.read().split('\n') if not l.startswith(('resourcePacks:', 'incompatibleResourcePacks:'))]
    with open(os.path.join(new, 'options.txt'), 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join([*[l for l in o if l], 'resourcePacks:' + on, 'incompatibleResourcePacks:[]']) + '\n')
    shutil.copy(os.path.join(ROOT, 'libraries', 'optifine', 'OptiFine', '1.21.11_HD_U_J9', 'OptiFine-1.21.11_HD_U_J9.jar'), os.path.join(new, 'mods', 'OptiFine_1.21.11_HD_U_J9.jar'))
    for n in os.listdir(os.path.join(GOODS, '模组')): shutil.copy(os.path.join(GOODS, '模组', n), os.path.join(new, 'mods'))
    shutil.copytree(os.path.join(GOODS, '马孔多'), town)
    os.makedirs(os.path.join(new, 'PCL'), exist_ok=True)
    with open(os.path.join(new, 'PCL', 'Setup.ini'), 'w', encoding='utf-8', newline='\r\n') as f: f.write('VersionArgumentIndieV2:True\n')          # its own saves and mods, not the shared ones
    print('ready:', new)


if __name__ == '__main__': main()
