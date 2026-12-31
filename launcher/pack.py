"""Packs the launcher for other people, twice over, and every part of it by itself.
python pack.py <folder with 材质包 and 光影> <macondo-1.1.1.jar> <macondo-launcher-1.0.1.jar> <folder the packs go to>
....mrpack          for launchers that still import modpacks (Prism, Modrinth's own app, HMCL outside mainland China, PCL up to 2.14). What others have made is not inside: the list says where its author offers it, and the launcher fetches it from there.
...-windows.zip   with INSTALL.bat to double-click, for everybody else: since 20 October 2026 PCL, HMCL and PCL CE install no modpacks in mainland China. Holds everything whose licence lets it be handed on, Fabric's own files too; JICKLUS is not among it, setup/install.ps1 fetches it from its author's page. The folder game can also be copied by hand.
parts\\          the map, the two mods, the shaders and the leaves, one file each."""
import hashlib
import io
import json
import os
import sys
import urllib.request
import zipfile

GOODS, TOWN, JAR, OUT = sys.argv[1:5]; NAME, VERSION, LOADER = 'Macondo-Launcher', '1.0.1', '0.20.1'; CDN = 'https://cdn.modrinth.com/data/'; HERE = os.path.dirname(os.path.abspath(__file__))
FROM_AUTHORS = [('mods/fabric-api-0.141.7+1.21.11.jar', 'P7dR8mSH/versions/aBAd8A8F/fabric-api-0.141.7%2B1.21.11.jar'), ('mods/sodium-fabric-0.8.14+mc1.21.11.jar', 'AANobbMI/versions/rkdTcxoT/sodium-fabric-0.8.14%2Bmc1.21.11.jar'),
                ('mods/iris-fabric-1.10.8+mc1.21.11.jar', 'YL57xq9U/versions/ka9PDlsN/iris-fabric-1.10.8%2Bmc1.21.11.jar'), ('resourcepacks/JICKLUS.zip', 'E4PmmlqX/versions/ZFJ0cqI1/JICKLUS.zip')]
COPY = 'game/'; BUSHY, LIGHT = 'Better Bushy Leaves 5.0 fixed for 1.21.11.zip', 'Macondo Light 1.2.zip'
# Everything as the game has it by itself; only the two packs are switched on, and the questions of a very first start are left out.
OPTIONS = {'version': 4671, 'lang': 'en_us', 'onboardAccessibility': 'false',
           'resourcePacks': json.dumps(['vanilla', 'file/JICKLUS.zip', 'file/' + BUSHY]), 'incompatibleResourcePacks': '[]'}


def fetch(url): return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'macondo-launcher-pack/1.0'})).read()


def listed(path, address):
    """Size and fingerprints as the author's page has them."""
    f = next(f for f in json.loads(fetch('https://api.modrinth.com/v2/version/' + address.split('/')[2]))['files'] if f['url'] == CDN + address)
    return {'path': path, 'hashes': {k: f['hashes'][k] for k in ('sha1', 'sha512')}, 'env': {'client': 'required', 'server': 'unsupported'}, 'downloads': [f['url']], 'fileSize': f['size']}


class Plain(zipfile.ZipFile):
    """Says nothing about when and where a file was written."""
    def write(self, name, arcname, how=None): self.writestr(arcname, open(name, 'rb').read(), how)
    def writestr(self, name, data, how=None): i = zipfile.ZipInfo(name.filename if isinstance(name, zipfile.ZipInfo) else name); super().writestr(i, data, self.compression if how is None else how, 9)


def leaves():
    """The pack of leaves with the licence it asks for."""
    b = io.BytesIO(open(os.path.join(GOODS, '材质包', BUSHY), 'rb').read()); t = open(os.path.join(HERE, 'notice.txt'), encoding='utf-8').read(); t = t[t.index('Better Bushy Leaves: MIT licence'):]
    with zipfile.ZipFile(b, 'a', zipfile.ZIP_DEFLATED) as z: z.writestr(zipfile.ZipInfo('LICENSE.txt'), 'modrinth.com/resourcepack/MRGNnVDf\nOne file was changed: pack.mcmeta, so that Minecraft 1.21.11 reads it.\n\n' + t)
    return b.getvalue()


def own(z, to):
    """What is ours or was changed by us, and the settings."""
    z.write(TOWN, to + 'mods/macondo-1.1.1.jar', zipfile.ZIP_STORED); z.write(JAR, to + 'mods/macondo-launcher-1.0.1.jar', zipfile.ZIP_STORED)
    z.writestr(to + 'resourcepacks/' + BUSHY, leaves(), zipfile.ZIP_STORED); z.write(os.path.join(GOODS, '光影', LIGHT), to + 'shaderpacks/' + LIGHT, zipfile.ZIP_STORED)
    z.writestr(to + 'config/iris.properties', f'enableShaders=true\nshaderPack={LIGHT}\ndisableUpdateMessage=true\nmaxShadowRenderDistance=32\n'); z.writestr(to + 'options.txt', ''.join(f'{k}:{v}\n' for k, v in OPTIONS.items()))


def fabric():
    """How Fabric is started, and its files with the paths they have among the libraries."""
    d = json.loads(fetch(f'https://meta.fabricmc.net/v2/versions/loader/1.21.11/{LOADER}/profile/json')); d['time'] = d['releaseTime'] = '2025-12-09T12:23:30+00:00'; files = []
    for l in d['libraries']:
        g, a, v = l['name'].split(':'); n = f'{g.replace(".", "/")}/{a}/{v}/{a}-{v}.jar'; b = fetch(l['url'] + n); assert hashlib.sha1(b).hexdigest() == (l.get('sha1') or fetch(l['url'] + n + '.sha1').decode().strip()), n; files.append((n, b))
    return d, files


MAP = '''把 Macondo 文件夹放进存档文件夹 saves。必须装 macondo-1.1.1.jar 和 Fabric API：没有它们，家具和人都不见，一存盘就没了。
Put the folder Macondo into saves. It needs macondo-1.1.1.jar and Fabric API: without them all furniture and people are lost as soon as the world is saved.
Excels1or and Claude, CC BY 4.0。带 * 的二十五句是马尔克斯的原文，不在内。Not the twenty-five lines marked *: those are García Márquez's own.
'''


def parts(to):
    os.makedirs(to, exist_ok=True); copy = lambda a, n: open(os.path.join(to, n), 'wb').write(open(a, 'rb').read())
    copy(TOWN, 'macondo-1.1.1.jar'); copy(JAR, 'macondo-launcher-1.0.1.jar'); copy(os.path.join(GOODS, '光影', LIGHT), 'Macondo-Light-1.2.zip'); open(os.path.join(to, 'Better-Bushy-Leaves-5.0-fixed-1.21.11.zip'), 'wb').write(leaves())
    with Plain(os.path.join(to, 'Macondo-map.zip'), 'w', zipfile.ZIP_DEFLATED) as z, zipfile.ZipFile(JAR) as j:
        z.writestr('先看这个 READ FIRST.txt', MAP); [z.writestr('Macondo/' + n[4:], j.read(n)) for n in j.namelist() if n.startswith('map/') and not n.endswith('/')]


def main():
    os.makedirs(OUT, exist_ok=True); files = [listed(*f) for f in FROM_AUTHORS]; notice = os.path.join(HERE, 'notice.txt')
    index = {'formatVersion': 1, 'game': 'minecraft', 'versionId': VERSION, 'name': 'Macondo Launcher', 'summary': 'The town of One Hundred Years of Solitude, from east to west. By Excels1or and Claude. Shaders changed from Complementary Shaders by EminGT. NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.', 'files': files, 'dependencies': {'minecraft': '1.21.11', 'fabric-loader': LOADER}}
    a, b = (os.path.join(OUT, f'{NAME}-{VERSION}{e}') for e in ('.mrpack', '-windows.zip')); setup = os.path.join(HERE, 'setup')
    with Plain(a, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('modrinth.index.json', json.dumps(index, ensure_ascii=False, indent=2)); own(z, 'overrides/'); z.write(notice, 'overrides/说明 README.txt')
    with Plain(b, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('双击安装 INSTALL.bat', open(os.path.join(setup, 'INSTALL.bat'), encoding='utf-8').read().replace('\n', '\r\n')); z.writestr('setup/install.ps1', b'\xef\xbb\xbf' + open(os.path.join(setup, 'install.ps1'), encoding='utf-8').read().replace('\n', '\r\n').encode()); d, libs = fabric(); z.writestr('setup/fabric.json', json.dumps(d, indent=2)); [z.writestr('setup/libraries/' + n, q) for n, q in libs]
        j = next(f for f in files if 'JICKLUS' in f['path']); z.writestr('setup/jicklus.json', json.dumps({'url': j['downloads'][0], 'sha512': j['hashes']['sha512']}, indent=2)); z.write(os.path.join(HERE, 'by_hand.txt'), '先看这个 READ FIRST.txt'); z.write(notice, '说明 README.txt'); own(z, COPY)
        for f in files:
            if 'JICKLUS' not in f['path']: d = fetch(f['downloads'][0]); assert hashlib.sha512(d).hexdigest() == f['hashes']['sha512'], f['path']; z.writestr(zipfile.ZipInfo(COPY + f['path']), d)
        for n, u in (('Iris 的许可 LGPL-3.0.txt', 'https://www.gnu.org/licenses/lgpl-3.0.txt'), ('LGPL 引用的 GPL-3.0.txt', 'https://www.gnu.org/licenses/gpl-3.0.txt'), ('glsl-transformer 的许可 AGPL-3.0.txt', 'https://raw.githubusercontent.com/IrisShaders/glsl-transformer/main/LICENSE'), ('Fabric 和 jcpp 的许可 Apache-2.0.txt', 'https://www.apache.org/licenses/LICENSE-2.0.txt'),
                     ('ASM 的许可 BSD.txt', 'https://gitlab.ow2.org/asm/asm/-/raw/master/LICENSE.txt'), ('ANTLR 4 的许可 BSD.txt', 'https://raw.githubusercontent.com/antlr/antlr4/master/LICENSE.txt'), ('Mixin 的许可 MIT.txt', 'https://raw.githubusercontent.com/FabricMC/Mixin/main/LICENSE.txt')): z.writestr('许可/' + n, fetch(u))
    parts(os.path.join(OUT, 'parts'))
    for p in (a, b): print(p, f'{os.path.getsize(p) / 1e6:.0f} MB')


if __name__ == '__main__': main()
