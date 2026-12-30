"""A small resource pack for the trailer only: the maker's own skin and cape, on his hand and on the stand-in, drops that hit the ground pale instead of bright blue, and ants that run evenly. film.py setup calls it."""
import io, json, os, zipfile
import numpy as np
from PIL import Image


def make(out, pack, me):
    """pack: the resource pack whose drops are made pale; me: folder with skin.png and cape.png."""
    def png(a): b = io.BytesIO(); Image.fromarray(a).save(b, 'PNG'); return b.getvalue()
    p = zipfile.ZipFile(pack); skin, cape = (open(os.path.join(me, n), 'rb').read() for n in ('skin.png', 'cape.png'))
    with zipfile.ZipFile(out, 'w') as z:
        z.writestr('pack.mcmeta', json.dumps({'pack': {'description': 'trailer', 'min_format': 75, 'max_format': 75}})); z.writestr('assets/macondo/textures/me/skin.png', skin); z.writestr('assets/macondo/textures/me/cape.png', cape)
        for n in 'alex ari efe kai makena noor steve sunny zuri'.split(): z.writestr(f'assets/minecraft/textures/entity/player/wide/{n}.png', skin)                       # desk.py gives the test player an id with a wide arm
        for i in range(4): n = f'assets/minecraft/textures/particle/splash_{i}.png'; a = np.array(Image.open(p.open(n)).convert('RGBA')); a[a[..., 3] > 0, :3] = (176, 196, 206); z.writestr(n, png(a))
        for n, t in (('cluster_swarm', 3), ('trail_march', 2)): z.writestr(f'assets/macondo/textures/moving/pb_ants_{n}.png.mcmeta', json.dumps({'animation': {'frametime': t, 'interpolate': True}}))          # ten pictures a second look like a fault beside a camera with sixty
        for i in ('fall', 'hang', 'land'): z.writestr(f'assets/minecraft/textures/particle/drip_{i}.png', png(np.zeros((8, 8, 4), np.uint8)))        # the game paints these blue itself
