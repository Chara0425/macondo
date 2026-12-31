"""Takes the shots of the trailer: starts the game on a desktop nobody sees, tells the camera mod where to go and stores what it draws.

film.py setup                          a game folder of its own in the work folder, with the map, the mods, the packs and the shader
film.py take <shots.json> [ids ...]    takes the shots (all if no id is given); options: size=3840x2160 parts=4 shader=1 far=16 limit=260 warm=6 into=<folder>
film.py back <folder> <id> <new id>   the same take, last picture first
film.py still <shots.json> [ids ...]   only first, middle and last picture of each, small, put together in sheets

"me": [x, y, z, yaw, pitch] in a shot puts the maker of the map there, in his own skin and cape (work folder, film\me\skin.png and cape.png).
A shot: {id, frames, path: [[x, y, z, yaw, pitch, roll, lens, hour, rain], ...] one row for every picture, or from/to/fov/ease}. Hour and rain -1: as the town has them there. parts in a shot goes before the option.
"""
import json, os, shutil, socket, struct, subprocess, sys, time
import numpy as np
WORK = os.environ['MACONDO_WORK'].replace('/', '\\'); HOME = os.path.join(WORK, 'film'); GAME = os.path.join(HOME, os.environ.get('FILM_GAME', 'game')); MAP = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
PORT = 28741; OF = 'Macondo Light 1.2.zip'; SHADERS = {'0': 0, '1': 1}                 # or the file name of another pack in game\shaderpacks
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
import desk, extras


def setup():
    old = os.path.join(os.environ.get('MACONDO_MC', r'D:\PCL\.minecraft'), r'versions\1.21.11-Macondo'); [os.makedirs(os.path.join(GAME, d), exist_ok=True) for d in ('mods', 'resourcepacks', 'shaderpacks', 'saves')]
    iris = os.path.join(HOME, 'iris') if os.path.basename(GAME) != 'game' else ''; iris and [shutil.copy(os.path.join(iris, f), os.path.join(GAME, 'mods')) for f in os.listdir(iris)]
    for f in os.listdir(old + r'\mods'): 'opti' in f.lower() and iris or shutil.copy(os.path.join(old, 'mods', f), os.path.join(GAME, 'mods'))
    shutil.copy(os.path.join(HOME, r'mod\libs\macondo-film-1.0.0.jar'), os.path.join(GAME, 'mods')); iris and shutil.copy(os.path.join(WORK, r'launcher\libs\macondo-launcher-1.0.1.jar'), os.path.join(GAME, 'mods')); shutil.copy(MAP + r'\材质包\JICKLUS.zip', os.path.join(GAME, 'resourcepacks')); shutil.copy(MAP + r'\材质包\Better Bushy Leaves 5.0 fixed for 1.21.11.zip', os.path.join(GAME, r'resourcepacks\bushy.zip')); extras.make(os.path.join(GAME, r'resourcepacks\extras.zip'), MAP + r'\材质包\JICKLUS.zip', os.path.join(HOME, 'me'))
    shutil.copy(MAP + rf'\光影\{OF}', os.path.join(GAME, 'shaderpacks')); shutil.copy(old + r'\optionsof.txt', GAME); shutil.rmtree(GAME + r'\saves\film', ignore_errors=True); shutil.copytree(MAP + r'\马孔多', GAME + r'\saves\film')


def ease(t, how):
    return {'linear': t, 'in': t ** 2.2, 'out': 1 - (1 - t) ** 2.2, 'inout': t * t * (3 - 2 * t)}[how or 'inout']


def path(s, parts):
    """One row for every part of every exposure; the shutter is open for half the time between two pictures."""
    n = s['frames']; u = (np.arange(n)[:, None] + .5 * np.arange(parts)[None] / parts).ravel()
    if 'path' in s: p = np.asarray(np.load(s['path']) if isinstance(s['path'], str) else s['path'], float); k = np.linspace(0, n - 1, len(p)); rows = np.stack([np.interp(u, k, p[:, c]) for c in range(p.shape[1])], 1)
    else: a, b = np.array(s['from'], float), np.array(s['to'], float); rows = a + (b - a) * ease(np.clip(u / max(n - 1, 1), 0, 1), s.get('ease'))[:, None]
    full = np.zeros((len(u), 9)); full[:, 6] = s.get('fov', 60); full[:, 7] = s.get('hour', -1); full[:, 8] = s.get('rain', -1); full[:, :rows.shape[1]] = rows; return full


def acted(s, parts):
    """The acting of a shot at the same moments as path: "acting" names a function of acting.py, which gets the picture numbers."""
    if 'acting' not in s: return None
    import acting
    u = np.repeat(np.array(s['moment'], float), parts) if 'moment' in s else (np.arange(s['frames'])[:, None] + .5 * np.arange(parts)[None] / parts).ravel(); return getattr(acting, s['acting'])(u, {**s, 'frames': s.get('whole', s['frames'])})


class Set:
    """The running game. shoot(shot) gives its pictures one after the other."""
    def __init__(self, size=(3840, 2160), shader=1, far=16, limit=260, world='film'):
        self.w, self.h = size; self.limit = limit; desk.GD = GAME; os.environ.update(JARGS=f'-Dfilm.port={PORT}', MAXFPS='260', HEAP='6g'); s = socket.socket(); s.bind(('127.0.0.1', PORT)); s.listen(1)
        os.makedirs(GAME + r'\config', exist_ok=True); open(GAME + r'\config\iris.properties', 'w').write(f'enableShaders={str(bool(shader)).lower()}\nshaderPack={(OF if shader == 1 else shader) or ""}\ndisableUpdateMessage=true\nmaxShadowRenderDistance=32\n')
        open(GAME + r'\optionsshaders.txt', 'w').write(f'shaderPack={(OF if shader == 1 else shader) or "OFF"}\n'); turn = desk.turn(); log = GAME + r'\logs\latest.log'; os.path.exists(log) and os.remove(log)
        desk.start(world, extra_opts={'resourcePacks': '["vanilla","file/JICKLUS.zip","file/bushy.zip","file/extras.zip"]', 'incompatibleResourcePacks': '[]', 'renderDistance': str(far), 'simulationDistance': '5', 'chunkSectionFadeInTime': '0.0', 'prioritizeChunkUpdates': '0', 'maxFps': '260', 'cloudRange': '128', 'guiScale': str(max(1, self.h // 360))})
        open(turn, 'w').write(open(GAME + r'\pid').read()); s.settimeout(300); self.c, _ = s.accept(); self.c.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 22); self.new = True; print('camera ready', flush=True)        # ray traced lamps come one after the other when a world has just been opened

    def shoot(self, s, parts=1, warm=4, **more):
        warm += 40 * self.new; self.new = False; rows = path(s, parts); say = dict(id=s['id'], w=self.w, h=self.h, parts=parts, frames=s['frames'], warm=warm, reach=s.get('reach', 7), limit=self.limit, **{k: s[k] for k in ('grow', 'rise', 'gust', 'tear', 'age', 'gui', 'act', 'bench', 'me') if k in s}, **more); act = acted(s, parts); act is not None and say.update(acting=1); t = json.dumps(say).encode()
        self.c.sendall(struct.pack('>i', len(t)) + t + rows.astype('<f8').tobytes() + (act.astype('<f8').tobytes() if act is not None else b'')); n = self.w * self.h * 3; b = bytearray(n)
        for _ in range(s['frames']):
            v = memoryview(b); got = 0
            while got < n: got += self.c.recv_into(v[got:], n - got)
            yield np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3)

    def close(self): desk.stop()


class Reel:
    """A video file of nearly no loss for the cutting room."""
    def __init__(self, name, w, h, qp=14):
        import av
        self.f = av.open(name, 'w'); self.s = self.f.add_stream('hevc_nvenc', rate=60); self.s.width, self.s.height, self.s.pix_fmt = w, h, 'yuv420p'; self.s.options = {'preset': 'p4', 'rc': 'constqp', 'qp': str(qp), 'g': '30', 'bf': '0'}; c = self.s.codec_context; c.color_range = 1; c.colorspace = 1; c.color_primaries = 1; c.color_trc = 1; self.av = av

    def add(self, im):
        f = self.av.VideoFrame.from_ndarray(im, 'rgb24').reformat(format='yuv420p', src_colorspace='ITU709', dst_colorspace='ITU709', src_color_range='JPEG', dst_color_range='MPEG'); [self.f.mux(p) for p in self.s.encode(f)]

    def close(self): [self.f.mux(p) for p in self.s.encode(None)]; self.f.close()


def back(folder, name, new, qp=14):
    """The same take, last picture first."""
    import av
    f = av.open(os.path.join(folder, name + '.mkv')); s = f.streams.video[0]; s.thread_type = 'AUTO'; r = Reel(os.path.join(folder, new + '.mkv'), s.width, s.height, qp); n = [p.pts for p in f.demux(s) if p.pts is not None]; step = 60; total = len(n); f.close()
    for a in range((total - 1) // step * step, -1, -step):
        f = av.open(os.path.join(folder, name + '.mkv')); s = f.streams.video[0]; s.thread_type = 'AUTO'; f.seek(int(a / 60 / s.time_base), stream=s); part = []
        for x in f.decode(s):
            i = round(float(x.pts * s.time_base) * 60)
            if i >= a + step: break
            if i >= a: part.append(x.to_ndarray(format='rgb24', src_colorspace='ITU709', src_color_range='MPEG', dst_color_range='JPEG'))
        [r.add(im) for im in part[::-1]]; f.close()
    r.close()


def main():
    if ARGS[0] == 'setup': return setup()
    if ARGS[0] == 'back': return back(*ARGS[1:4])
    o = dict(a.split('=', 1) for a in ARGS if '=' in a); ids = [a for a in ARGS[2:] if '=' not in a]; shots = [s for s in json.load(open(ARGS[1], encoding='utf-8')) if not ids or s['id'] in ids]; still = ARGS[0] == 'still'
    size = tuple(map(int, o.get('size', '960x540' if still else '3840x2160').split('x'))); into = o.get('into', os.path.join(HOME, 'stills' if still else 'takes')); os.makedirs(into, exist_ok=True); S = Set(size, SHADERS.get(o.get('shader', '1'), o.get('shader')), int(o.get('far', 16)), int(o.get('limit', 260)), o.get('world', 'film')); warm = float(o.get('warm', 4))
    from PIL import Image
    for s in shots:
        t = time.time()
        if still:
            full = path(s, 1); full = np.asarray(full); k = [0] if s['frames'] < 2 else [0, s['frames'] // 2, s['frames'] - 1] if int(o.get('three', 1)) else [s['frames'] // 2]
            for i, im in enumerate(S.shoot(dict(s, path=np.repeat(full[k], 6, 0).tolist(), frames=6 * len(k), moment=np.repeat(np.array(k) + s.get('first', 0), 6).tolist(), whole=s.get('whole', s['frames'])), 1, warm)):
                if i % 6 == 5: Image.fromarray(im).save(os.path.join(into, f"{s['id']}_{i // 6}.jpg"), quality=int(o.get('quality', 90)), subsampling=0)
        else:
            r = Reel(os.path.join(into, s['id'] + '.mkv'), *size, qp=int(o.get('qp', 14)))
            for im in S.shoot(s, s.get('parts', int(o.get('parts', 4))), warm): r.add(im)
            r.close()
        print(s['id'], s['frames'], f'{time.time() - t:.1f} s', flush=True)
    S.close()


if __name__ == '__main__': main()
