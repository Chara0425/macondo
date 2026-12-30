"""What is filmed: the shots of shots.json as the two plans need them. takes.py -> takes.json in the work folder. Kinds: plain, long (_l, a slow push for the wide-screen and the quiet version), first person."""
import json, os
import numpy as np
HOME = os.path.join(os.environ['MACONDO_WORK'], 'film'); S = {s['id']: s for s in json.load(open(HOME + '/shots.json', encoding='utf-8'))}; out = []
HOUR = dict(cow_l=5500, ascension=3700, ascension_near=3700, carpet=2400)        # where another hour than the town's shows more
BANK, SHIP = [246.5, 70, -40.5, 82, 0], [131.5, 67, -273.5, 178, 0]                          # where the maker of the map stands, and which way he looks
smooth = lambda x: x * x * (3 - 2 * x)


def add(s, **k): d = {q: v for q, v in s.items() if q in ('id', 'path', 'from', 'to', 'fov', 'frames', 'ease', 'hour', 'rain', 'reach')} | k; out.append(d); return d


def long(name, frames=84, far=1.0, id=None):
    """The same push, slower and even, a little further back at the start."""
    s = S[name]; a, b = np.array(s['from'], float), np.array(s['to'], float); return add(s, id=id or name + '_l', frames=frames, to=(a + (b - a) * far).tolist(), ease='linear')


def turn(a, b): return a + (b - a + 180) % 360 - 180


def keyed(keys, at):
    """Positions at given moments, smoothly between them; yaw goes the short way."""
    t = [k[0] for k in keys]; p = np.array([k[1:] for k in keys], float)
    for i in range(1, len(p)): p[i, 3] = turn(p[i - 1, 3], p[i, 3])
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(t, p)(at)


def behind(me, yaw, pitch, fov, sx, sy, d, aspect=16 / 9):
    """Camera d blocks away from the maker of the map, looking the given way, so that his middle is at sx, sy of the picture (-1..1, right and down)."""
    y, p = np.radians([yaw, pitch]); f = np.array([-np.sin(y) * np.cos(p), -np.sin(p), np.cos(y) * np.cos(p)]); r = np.array([-np.cos(y), 0, -np.sin(y)]); u = np.array([-np.sin(y) * np.sin(p), np.cos(p), np.cos(y) * np.sin(p)]); t = np.tan(np.radians(fov / 2)); v = f + r * sx * t * aspect - u * sy * t
    return [*(np.array(me[:3]) + [0, 1., 0] - v / np.linalg.norm(v) * d), yaw, pitch]


PLACES = [('bridge', [216, 65, -22.6, 90, 0], 9000, 0), ('flowers', [100, 69, -23.4, 90, 0], 2600, 0), ('roof', [-170.6, 78, -104, 0, 0], 11500, 0), ('avenue', [-198, 69, -29, 90, 0], 12250, 0), ('planks', [-376.6, 68, 155, 90, 0], 7000, 1), ('sea', [114.5, 65, -421, 180, 0], 1500, 0)]


def places():
    """Always the same back in the same place of the picture, running; what he runs through is another part of the town on every beat."""
    for name, me, hour, rain in PLACES:
        a = np.radians(me[3]); goal = [me[0] - 3.4 * np.sin(a), me[1], me[2] + 3.4 * np.cos(a)]; at = np.linspace(me[:3], goal, 37)[:36]
        out.append(dict(id='run_' + name, frames=36, path=[behind(p, me[3], 2, 70, .30, .42, 4.6) for p in at], fov=70, hour=hour, rain=rain, reach=8, me=me, goal=goal, acting='run', parts=8))


def ship():
    """The run ends before the galleon; there the camera draws away from him."""
    back = 4.6; far = np.interp(np.arange(144), [0, 20, 32, 42, 144], [back, back * .34, .15, 0, 0]); u = smooth(np.clip((np.arange(144) - 26) / 117, 0, 1)); path = []
    for f, q in zip(far, u): mix = lambda a, b: a + (b - a) * q; path.append(behind([SHIP[0], SHIP[1], SHIP[2] + f], mix(178, 174), mix(2, 1), mix(70, 66), mix(.30, .55), mix(.42, .60), 4.6 * (20 / 4.6) ** q) + [0, mix(70, 66)])
    out.append(dict(id='galleon', frames=144, path=path, fov=66, hour=2600, rain=0, reach=10, me=SHIP, back=back, acting='ship', parts=8))


def over_town(id, frames, hour, g, rise, acting, near=(2.8, 4.2, 7, 11), first=0):
    """From behind his back on the river bank away and then up, until the whole town lies there; it rises meanwhile. The end of the opening. first: leaves out the pictures before it."""
    f = 62; a = [behind(BANK, 78, 8, f, .55, .60, d) for d in near]; p = keyed([(0, *a[0]), (.14, *a[1]), (.30, *a[2]), (.45, *a[3]), (.60, 257.5, 93, -38.8, 80, 13), (.78, 265, 115, -36, 85, 18), (1, 272, 128, -31, 88, 19.5)], np.linspace(0, 1, frames))
    out.append(dict(id=id, frames=frames - first, path=p[first:].tolist(), fov=f, hour=hour, rain=0, reach=10, me=BANK, grow=g, rise=[r - first for r in rise], acting=acting))


def gust(g, frames=440):
    """The end: he stands on the bank while the wind of the map goes through the town on the other side; the sun runs meanwhile, as it does when the last page is read, and is low when nothing is left (mod: Whirl.java)."""
    n = np.arange(frames); see = lambda d, yaw, pitch: behind(BANK, yaw, pitch, 62, .52, .56, d); p = keyed([(0, *see(6.4, 80, 1)), (70, *see(6.9, 82, -2)), (160, *see(8.6, 84, -5)), (225, *see(9.6, 84, -5)), (300, *see(11.5, 82, 1)), (frames - 1, *see(13.5, 81, 3))], n)
    k = np.interp(n, [20, 80, 215, 250], [0, 1, 1, 0]); w = lambda *q: sum(a * np.sin(n / 60 * f * 6.283 + c) for a, f, c in q); p[:, 3] += .17 * k * w((1, 3.1, 0), (.7, 5.3, 1), (.5, 8.7, 2)); p[:, 4] += .15 * k * w((1, 3.7, 2), (.7, 6.1, 0), (.5, 9.3, 1))
    o = np.zeros((frames, 9)); o[:, :5] = p[:, :5]; o[:, 6] = 62; o[:, 7] = np.interp(n, [0, 30, 250, frames - 1], [4800, 4850, 11300, 12050]); out.append(dict(id='gust', frames=frames, path=o.tolist(), fov=62, reach=10, me=BANK, gust=g, tear=[.55, 3.65], acting='gust'))


def touch(name, frames, there, hand):
    """First person: out of the dark behind the curtain and up to the ice, at a slow walk, his head going back as it towers over him; there at picture `there`, the hand goes out at picture `hand`."""
    p = np.load(S['ice']['path'])[150:]; p = np.vstack([p, [[143.2, 69.7, -102.0, 272, -8], [144.4, 69.62, -102.1, 273, -19]]]); p[:, 3] = np.degrees(np.unwrap(np.radians(p[:, 3]))); way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]
    n = np.arange(frames); u = np.clip(n / there, 0, 1); u = np.where(u < .82, u * 1.0989, .9011 + .0989 * (1 - (1 - (np.clip(u, .82, 1) - .82) / .18) ** 2)) * way[-1]                     # slows down before it
    p = np.stack([np.interp(u, way, p[:, c]) for c in range(5)], 1); p[:, 1] = 69.62 + .045 * np.abs(np.sin(n * .19)) * np.clip((there - n) / 20, 0, 1); p[:, 3] += .5 * np.sin(n * .061) + .25 * np.sin(n * .17); p[:, 4] += .4 * np.sin(n * .083)
    out.append(dict(id=name, frames=frames, path=p.tolist(), fov=70, gui=True, act=[[hand, 'touch']], reach=6))


def sunny(p, fov):
    """The path with the hour and the rain of its own: the last of the night at the river, noon at the plaza, late light at the station, lamps at the company, then rain with a low sun behind it. The sun goes one way only."""
    x = p[:, 0]; hour = np.interp(-x, [-240, -190, -130, -60, 30, 110, 170, 210, 250, 300, 400], [22900, 23600, 24900, 27200, 30500, 33600, 35000, 35600, 35850, 35930, 36000]); rain = np.interp(-x, [236, 276], [0, 1]); o = np.zeros((len(p), 9)); o[:, :5] = p[:, :5]; o[:, 6] = fov; o[:, 7] = hour; o[:, 8] = rain; return o.tolist()


def daylight(p, fov, hours):
    """The path with an hour of its own, evenly spread over the shot, and no rain: the town's clock is too slow for a flight."""
    o = np.zeros((len(p), 9)); o[:, :5] = p[:, :5]; o[:, 6] = fov; o[:, 7] = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(hours)), hours); return o.tolist()


def main():
    def day(d): h = S[d['id'].removesuffix('_l')].get('map_hour'); d['hour'] = HOUR.get(d['id'], sum(h) / 2); d['rain'] = 0; return d                                  # the hour this place has, held still, or the clouds race while the town's clock catches up
    def some(name, a, b, frames, id): add(S[name], id=id, path=np.load(S[name]['path'])[a:b].tolist(), frames=frames)
    touch('touch', 288, 222, 238); g = os.path.join(HOME, 'grow.bin').replace('\\', '/'); over_town('grow_c', 414, 4800, g, [50, 368], 'bank')
    add(S['house'], id='through', frames=720, path=daylight(np.load(S['house']['path']), S['house']['fov'], [900, 2700, 3600, 5400])); some('thread', 300, 576, 288, 'blood'); some('camp', 0, 122, 144, 'camp')
    day(long('cow')); long('kitchen'); long('goldsmith', 150)
    add(S['walk_low'], id='west', path=sunny(np.load(S['walk_low']['path'])[262:], S['walk_low']['fov'])); places(); ship(); day(add(S['contest'])); day(add(S['plaza_low'], **{'from': (np.array(S['plaza_low']['from']) + .42 * (np.array(S['plaza_low']['to']) - S['plaza_low']['from'])).tolist()}, me=[-33.6, 70.2, -52.4, 8, 0], up=3.3, acting='cocoa'))
    for n in ('ascension', 'ascension_near'): day(add(S[n], age=240, frames=72))                                       # she rises once in 2229 ticks
    for n in 'train butterflies carpet night'.split(): day(add(S[n]))
    out[-1]['hour'] = 12750; out[-1]['rain'] = 0                                                             # the train without lights: just dark enough
    over_town('grow_slow', 1178, 4800, g, [508, 1098], 'calm', (5.4, 6, 7.6, 11), 388); gust(g)
    add(S['walk_low'], id='walk_slow', frames=1500, path=sunny(np.load(S['walk_low']['path']), 64)); day(long('ants', 170)); day(long('end_face', 170)); long('melquiades_desk', 170, id='desk_slow'); [long(q, 100) for q in ('drowned_pianola', 'horse', 'water_street')]
    for d in out:
        if d['id'] == 'walk_slow': d['parts'] = 6
        if d['id'] in ('through', 'blood', 'west', 'train', 'camp'): d['parts'] = 12                             # fast: more pictures in one exposure, or the blur falls into steps
    json.dump(out, open(HOME + '/takes.json', 'w', encoding='utf-8')); print(len(out), 'takes,', sum(s['frames'] for s in out), 'pictures')


if __name__ == '__main__': main()
