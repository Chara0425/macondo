"""The shots of the trailer: where the lens stands and how it moves.
python shots.py            works out the flights (SPF/path_*.npy), checks every move against the map, writes SPF/shots.json
python shots.py house end  only these flights, or only these shots
Positions are those of the lens, not of feet. What a flight passes on which frame (keys) sits on the beat grid of 36 frames."""
import json
import os
import sys

import numpy as np

from eye import Eye
from town import SPF, Town, axes, look_at, project, _smooth

FLIGHTS, SHOTS = {}, []


# ---------------------------------------------------------------- flights
def flight(f): FLIGHTS[f.__name__] = f; return f


def _aimed(p, look):
    d = np.asarray(look, float) - p; return np.column_stack([p, np.degrees(np.unwrap(np.arctan2(-d[:, 0], d[:, 2]))), -np.degrees(np.arctan2(d[:, 1], np.hypot(d[:, 0], d[:, 2])))])


def _ring(c, r0, r1, a0, a1, y0, y1, n, look, soft=0.):
    """Part of a circle round (x, z), angles in degrees from east over south; soft: share of the way used to start and stop."""
    u = np.linspace(0, 1, n); u = u if not soft else np.interp(u, np.linspace(0, 1, 400), _slow(400, soft)); a = np.radians(a0 + (a1 - a0) * u); r = r0 + (r1 - r0) * u; return _aimed(np.stack([c[0] + r * np.cos(a), y0 + (y1 - y0) * u, c[1] + r * np.sin(a)], 1), look)


def _slow(n, k): v = np.clip(np.minimum(np.linspace(0, 1, n), np.linspace(1, 0, n)) / k, 0, 1); v = v * v * (3 - 2 * v); s = np.cumsum(v) - v[0]; return s / s[-1]


KNOTS_Y, KNOTS_Z = [(0, 70.55), (.2, 70.6), (.42, 76), (1, 108)], [(0, 44.6), (.2, 38), (.42, 28), (1, 2)]                # back from the hut first, then up
CHURCH, SHIP, ENGINE = (-35, 84, -68), (118, 82, -303), (-170, 73.2, -39)


@flight
def grow_a(t): return _ring((60, -25), 205, 205, 8, -17, 126, 116, 432, (66, 60, -25), .25)


@flight
def grow_b(t): return _ring((45, -20), 215, 228, 62, 30, 142, 122, 432, (48, 58, -22), .25)


@flight
def grow_c(t): s = _slow(432, .35); p = np.stack([210 + 58 * s, 69.5 + 58 * s ** 1.2, -10 - 12 * s], 1); return _aimed(p, (90, 70, -24))


@flight
def house(t):
    return t.fly([(228, 74.5, -24), (208, 71.8, -23.5), (150, 70.8, -23), (80, 71, -23), (63.3, 71.2, -21), (63, 71.3, -16), (63, 71.3, -11), (63.5, 71.5, -4), (63.4, 71.4, 7), (62.5, 71.5, 12.2), (57, 71.6, 13.6), (50.5, 71.6, 13.6), (48.3, 71.6, 19), (49, 71.8, 28), (52, 72.4, 36), (53.5, 72.6, 46), (58, 72.8, 56),
                  (68, 73.2, 57), (74, 75, 48), (72, 82, 36), (60, 93, 18), (34, 96, -2), (8, 95, -22), (-16, 92, -34)], .36, 576, like=1.5, loose=(20, 21, 22), turn=.2, aim=[(405, 576, CHURCH)],
                 keys=[(0, (228, 74.5, -24)), (36, (190, 70, -24)), (108, (104, 71, -23)), (180, (63.2, 71.2, -19)), (216, (63.4, 71.4, 7)), (252, (51, 71.6, 13.6)), (324, (53.5, 72.6, 46)), (360, (74, 75, 48)), (432, (60, 93, 18))])


@flight
def line(t): return t.fly([(80, 71.2, -23), (66, 71.2, -22), (63.1, 71.2, -18.5), (63, 71.3, -14), (63.2, 71.4, -4), (63.3, 71.4, 7), (63.1, 71.4, 13), (63, 71.2, 20), (62.6, 70.8, 34), (62.5, 70.6, 44)], .36, 216, like=1.2, turn=.15, soft=1., keys=[(36, (66, 71.2, -22)), (54, (63, 71.3, -16)), (108, (63.1, 71.4, 13)), (180, (62.6, 70.8, 36))], aim=[(120, 216, (62.5, 70.6, 46.8))])


@flight
def market(t):
    return t.fly([(-20, 78, -48), (-13, 74.5, -60), (-10.2, 72.5, -68), (-10, 72, -78), (-10, 72, -100), (-14, 72, -110), (-30, 72, -112), (-80, 72.3, -112), (-138, 72, -112), (-146.5, 72.5, -108), (-147, 72.8, -90), (-147.5, 75, -76), (-147.5, 83, -56), (-150, 84, -38), (-158, 76, -22)], .42, 432, like=2., turn=.2,
                 keys=[(36, (-10, 72, -71)), (144, (-16, 72, -111)), (288, (-138, 72, -112)), (360, (-147, 74, -78))], aim=[(385, 432, ENGINE)])


@flight
def thread(t):
    return t.fly([(-61.5, 71.7, -56.6), (-40, 71.3, -56.5), (-18, 70.9, -56.5), (.5, 70.8, -56.3), (.5, 70.8, -40), (.5, 70.8, -23.2), (20, 69.9, -22.5), (55, 69.9, -22.5), (62.6, 69.9, -22), (63.1, 70.7, -17.5), (63.1, 70.8, -14), (64, 70.8, -11.5), (66.5, 70.8, -11.4), (69.4, 70.8, -10), (69.4, 70.8, -7), (69.4, 70.8, 0),
                  (69.4, 70.8, 3.2), (76.8, 70.8, 3.6), (77.3, 70.8, 8.6), (72.5, 70.8, 9.5), (72, 70.8, 13.3), (60, 70.8, 13.4), (57.6, 70.8, 12.5), (57.6, 70.8, 8), (50, 70.8, 7.3), (47.4, 71.1, 6.6)], .35, 576, like=.6, step=.125, pad=2.5, soft=.8, ahead=4, turn=.12, pitch=(-5, 25),
                 keys=[(144, (.5, 70.8, -55)), (216, (.5, 70.8, -24)), (360, (62.6, 69.9, -22)), (432, (69.4, 70.8, 0)), (504, (72, 70.8, 13.3))], aim=[(556, 576, (45.2, 71.3, 7.4))])


@flight
def church(t): return t.fly([(-34.5, 72.2, -24), (-34.5, 75.5, -43), (-34.5, 73.6, -58), (-34.5, 74.3, -66), (-34.5, 75, -76), (-34.5, 79, -88), (-34.5, 82, -94)], .45, 288, like=2., keys=[(72, (-34.5, 76.5, -43)), (144, (-34.5, 74.3, -66)), (216, (-34.5, 77, -84))], aim=[(190, 288, (-34.5, 91, -104))], pitch=(-60, 35))


@flight
def camp(t): return t.fly([(147.5, 71, -31), (147, 69.3, -44), (151, 70.3, -55), (157, 71.2, -67), (152, 73, -81), (143, 75.2, -83), (135, 77, -78), (131, 82, -66), (134, 86, -50)], .45, 288, like=1.6, aim=[(150, 288, (147, 71, -72))], keys=[(72, (151, 70.3, -55)), (144, (152, 73, -81))])


@flight
def ice(t):
    return t.fly([(152, 72, -60), (148, 69.8, -78), (147, 69.4, -88), (147, 69.4, -94), (140, 69.5, -95.2), (140, 69.6, -98), (140.3, 69.7, -101.5), (142.4, 69.9, -102)], .3, 216, like=1.2, step=.25, turn=.15, ahead=4, loose=(4, 5, 6), keys=[(72, (147, 69.4, -88)), (144, (140, 69.6, -96.5))], aim=[(170, 216, (147.5, 70.3, -101))])


@flight
def train(t): return t.fly([(-165.3, 72.2, -122), (-165.3, 72.2, -60), (-166.3, 72.2, -44), (-167, 72.2, -34), (-172, 72.5, -28)], .4, 216, like=1.4, aim=[(160, 216, ENGINE)], keys=[(144, (-166.3, 72.2, -44))])


@flight
def coaches(t): return t.fly([(-170, 74.2, -132), (-170, 74.1, -118), (-170, 74.1, -100), (-170, 74.1, -80)], .35, 144, like=.7, step=.125, pad=2.5, turn=.15)


@flight
def tower(t): return _ring((-45, -68), 30, 30, 35, 190, 104, 100, 216, (-44, 96, -69))


@flight
def walk_low(t):
    return t.fly([(224, 77, -24), (210, 74.5, -23.5), (185, 71, -24), (150, 71.5, -23), (100, 75, -23), (62, 74, -23), (0, 74, -23), (-62, 74, -23), (-120, 74, -23), (-150, 74.5, -24), (-170, 75, -27), (-190, 73, -30), (-222, 75, -31), (-238, 77, -42), (-252, 76, -54), (-268, 78, -60), (-292, 81, -56), (-330, 80, -38), (-390, 69.5, -24)],
                 .5, 576, like=2.6, soft=4, ahead=16, turn=.3)


@flight
def walk_roof(t): return t.fly([(228, 82, -24), (200, 79, -24), (100, 82, -24), (0, 82, -24), (-100, 82, -24), (-150, 81, -26), (-200, 82, -30), (-280, 92, -30), (-340, 80, -26), (-392, 70, -24)], 1., 576, like=4., soft=8, ahead=40, turn=.4, step=1., pitch=(4, 25))


@flight
def galleon(t): return t.fly([(134, 80, -243), (126, 84, -268), (104, 84, -277), (86, 84, -291), (90, 85, -309), (110, 88, -319), (130, 91, -318)], .5, 288, like=2.2, soft=3, aim=[(0, 288, SHIP)])


@flight
def galleon_in(t): return t.fly([(126, 76, -262), (122.7, 73, -283), (122.7, 71.8, -295.5), (122.4, 70.2, -300.5), (127, 69, -303), (131.5, 68.7, -303.5)], .33, 216, like=1.2, step=.25, soft=1.5, keys=[(108, (122.6, 72, -293)), (144, (122.4, 70.2, -300))])


@flight
def falls(t): return t.fly([(354, 120, -212), (350.5, 113.5, -200), (347, 107, -192.5), (345, 88, -189.5), (343.5, 72, -188.5), (334, 66.5, -184), (318, 67, -176)], .6, 216, like=2., soft=2.5, turn=.18, tilt=1., pitch=(-20, 85), ahead=9, keys=[(36, (350.5, 113.5, -200)), (108, (344, 74, -189))])


@flight
def night(t): return t.fly([(-163.3, 72.4, -203), (-163.4, 73.0, -222), (-163.6, 75, -240), (-163.6, 79, -262)], .5, 216, like=1., aim=[(0, 216, (-170, 73, -330))])


@flight
def carpet(t): return _ring((171.5, 9.5), 7.5, 5.5, 200, 330, 84.5, 82.2, 144, (171.5, 82., 9.5))


@flight
def end_a(t):
    return t.fly([(62.5, 70.55, 44.9), (62.5, 70.9, 41), (62.5, 74.5, 40), (64.5, 77, 43.5), (66, 81, 46.5), (65, 86, 50), (65, 89, 49), (62.5, 92, 47), (61, 104, 46), (60, 112, 50)], .36, 432, like=1., soft=1., ahead=3, turn=.5, pitch=(-85, 60), aim=[(0, 50, (62.5, 70.9, 46.8)), (50, 176, (62.5, 110, 47)), (190, 432, (-30, 76, -30))],
                 keys=[(54, (62.5, 74.5, 40)), (180, (58, 95, 50))])


@flight
def end_b(t):
    s = _slow(432, .4); p = np.stack([62.5 + 0 * s, np.interp(s, *zip(*KNOTS_Y)), np.interp(s, *zip(*KNOTS_Z))], 1); p = _smooth(p, 14.); look = np.stack([62.5 + 0 * s, 70.8 + 10 * s ** 2, 46.8 + 0 * s], 1); return _aimed(p, look)


# ---------------------------------------------------------------- moves in a straight line
def shot(id, section, see, why, cam, fov, frames, d=(0, 0, 0), look=None, ease='out', risk='', of=''):
    """cam: x y z (yaw pitch) at the end of the move; d: how far it has come by then (forward, right, up); look: a point both ends look at; of: what must be seen, a name for Town.find or a person's key, @ x y z picks the nearest."""
    c = np.array(cam[:3], float); y, p = look_at(c, look) if look is not None else cam[3:5]; f, r, u = axes(y, p); a = c - d[0] * f - d[1] * r - d[2] * np.array([0, 1, 0]); A = look_at(a, look) if look is not None else (y, p)
    SHOTS.append(dict(id=id, section=section, see=see, why=why, **{'from': [round(float(v), 3) for v in (*a, *A)], 'to': [round(float(v), 3) for v in (*c, *(A[0] + (y - A[0] + 180) % 360 - 180, p))]}, fov=fov, frames=frames, ease=ease, risk=risk, _of=of))


def path(id, section, see, why, file, fov, risk='', of='', keys='', hour=''): SHOTS.append(dict(id=id, section=section, see=see, why=why, file=file, fov=fov, ease='linear', risk=risk, keys=keys, hour=hour, _of=of))          # hour: ticks of the day, if it must not be the map's own


SEAT = {'ursula@45.2 70 6.2': (45.2, 6.2), 'aureliano_old@36.5 70 5.5': (36.5, 5.6), 'gypsy_giant@147 69 -103': (147.2, -103.5), 'father_nicanor@-31.5 74.3 -51.5': (-31.5, -51.4), 'francisco_the_man@81.5 69 -19.6': (81.5, -19.6), 'aureliano_segundo@-40 70 51': (-40.4, 51.6), 'pilar_old@-23 65 106': (-23.2, 106.7),
        'jose_arcadio_giant@-92 71 -83': (-92.6, -83.2), 'arab_merchant@-24.4 71 -118': (-24.5, -118.3), 'yard_prudencio@61 69 44': (61.1, 44.8)}                # where they are, x z
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots_list.py'), encoding='utf-8').read())


# ---------------------------------------------------------------- checks
def check(t, e, q):
    """Clearance along the move, what of the subject is in the picture at start, middle and end, light."""
    P = np.load(os.path.join(SPF, f"path_{q['file']}.npy")) if 'file' in q else np.linspace(q['from'], q['to'], max(9, q['frames'] // 6)); d = t.near(P, 2.5, False); q['least'] = round(float(d.min()), 2); q['close_frames'] = int((d < .34).sum()) if 'file' in q else int((d < .34).any()); i = [0, len(P) // 2, len(P) - 1]
    if 'file' in q: q.update({'path': os.path.join(SPF, f"path_{q['file']}.npy").replace('\\', '/'), 'from': [round(float(v), 3) for v in P[0]], 'to': [round(float(v), 3) for v in P[-1]], 'frames': len(P)}); v = np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1); q['blocks'] = round(float(v.sum())); w = [(t.zone(p) or {'title': '野外'})['title'] for p in P]; q['quarters'] = [[k, w[k]] for k in range(len(w)) if not k or w[k] != w[k - 1]]; q['turn'] = round(float(np.abs(np.diff(P[:, 3])).max()), 2)
    pic = [e.what(P[k], q['fov'], (160, 90)) for k in i]; q['near'] = [round(float((w[1] < .6).mean()), 3) for w in pic]; q['water'] = bool(t.wet(P).any())
    if q['_of']:
        ids = t.which(q['_of']); m = np.zeros(len(t.inst) + 2, bool); m[ids] = True; q['subject'] = [round(float(m[w[0]].mean()), 3) for w in pic]; b = t.box[ids]; c = (b[:, :3].min(0) + b[:, 3:].max(0)) / 2 + (-512, 0, -512); q['subject_at'] = [round(float(v), 2) for v in project(P[-1], c, q['fov'])[:2]]
    q['light'] = [list(t.lit(P[k])) for k in (0, -1)]; q['map_hour'] = [round(t.time(P[k])) for k in (0, -1)]; z = t.zone(P[-1]); q['zone'] = z['title'] if z else ''; q['faults'] = [w for w, b in (('close', q['close_frames']), ('something before the lens', max(q['near']) > .06), ('subject small', q['_of'] and max(q['subject']) < .008), ('under water', q['water'])) if b]


def main():
    t = Town(); e = Eye(t); only = sys.argv[1:]
    for n, f in FLIGHTS.items():
        if only and n not in only or not only and '-k' in sys.argv: continue
        p = f(t); np.save(os.path.join(SPF, f'path_{n}.npy'), p); print(n, len(p), 'frames, least room', round(float(t.near(p, 2.).min()), 2), flush=True)
    for q in SHOTS: check(t, e, q)
    out = [{k: v for k, v in q.items() if k[0] != '_' and not (isinstance(v, (str, list)) and len(v) == 0)} for q in SHOTS]; json.dump(out, open(os.path.join(SPF, 'shots.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(out), 'shots')
    for q in SHOTS: q['faults'] and print(q['id'], q['faults'], q['least'], q['near'], q.get('subject'))


if __name__ == '__main__': main()
