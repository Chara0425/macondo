"""What the maker of the map does in the pictures: film.py asks for one row of limbs for every part of every picture.

Every act gets the picture numbers u (with fractions) and the shot. Columns: x y z, yaw of the body; turn, nod and tilt of the head; lean forward and roll of the whole figure about its feet; right arm, left arm (forward is minus; turn; away from the body is plus on the right, minus on the left); legs; cape: swing, lift, slant; height (squash and stretch); elbows and knees, right and left. Degrees and blocks.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
NAMES = 'x y z yaw hy hp hr lean roll rax ray raz lax lay laz rl ll rlz llz flap lift slant tall rb lb rk lk'.split(); BEAT = 36


def track(u, *keys):
    """A value at some pictures, smooth between them and still outside."""
    t, v = zip(*keys); return PchipInterpolator(t, v)(np.clip(u, t[0], t[-1]))


def rows(u, me, **c):
    o = np.zeros((len(u), len(NAMES))); o[:, :4] = me[:4]; o[:, NAMES.index('raz')] = 3; o[:, NAMES.index('laz')] = -3; o[:, NAMES.index('tall')] = 1; o[:, NAMES.index('rb')] = o[:, NAMES.index('lb')] = 11
    for n, v in c.items(): o[:, NAMES.index(n)] += v
    return o


def breeze(u, lift=18, wild=1.):
    """The cape in light air, or in a storm."""
    a = u / 60; return dict(lift=lift + wild * (9 * np.sin(a * 5.1) + 5 * np.sin(a * 8.7 + 1)), flap=wild * 4 * np.sin(a * 11.3), slant=wild * (7 * np.sin(a * 3.7) + 4 * np.sin(a * 7.9)))


def stride(u, k=1.):
    """One beat is two steps, so that a foot comes down on every half beat, whatever the place. The leg that comes forward is drawn up."""
    p = 2 * np.pi * u / BEAT; s, c = np.sin(p), np.cos(p); lifted = lambda x: 14 + 88 * np.clip(x, 0, 1) ** 1.3; swing = 9 * np.sin(p + .6)
    return dict(rl=(46 * s - 14) * k, ll=(-46 * s - 14) * k, rk=lifted(-c) * k, lk=lifted(c) * k, rax=-50 * s * k, lax=50 * s * k, rb=(84 + swing) * k, lb=(84 - swing) * k, raz=6 * k, laz=-6 * k, y=(.10 * c ** 2 - .02) * k, lean=14 * k, roll=2.5 * s * k, hp=-8 * k, hy=-3 * s * k, lift=(86 + 10 * np.sin(2 * p + .8)) * k, flap=5 * np.sin(2 * p) * k, slant=9 * s * k)


def duck(k):
    """Bends the knees; the feet stay where they are."""
    a = 46 * k; return dict(rl=-a, ll=-a, rk=2 * a, lk=2 * a, y=-.70 * (1 - np.cos(np.radians(a))))


def add(*parts):
    o = {}
    for p in parts:
        for n, v in p.items(): o[n] = o.get(n, 0) + v
    return o


def run(u, s):
    """On and on westwards, 5.7 blocks a second."""
    a, b = np.array(s['me'][:3], float), np.array(s['goal'], float); q = u[:, None] / s['frames'] * (b - a); return rows(u, s['me'], **add(stride(u), dict(x=q[:, 0], y=q[:, 1], z=q[:, 2])))


def ship(u, s):
    """Runs in, brakes, and the head goes back further and further."""
    k = track(u, (0, 1), (20, 1), (32, 0)); far = track(u, (0, s['back']), (20, s['back'] * .34), (33, .15), (42, 0), (144, 0)); hand = track(u, (92, 0), (106, 1)); a = stride(u, k)
    return rows(u, s['me'], **add(a, breeze(u, 10, .6), dict(z=far, lean=track(u, (22, 0), (33, -17), (43, 5), (52, -1), (90, -7)), hp=track(u, (40, 0), (72, -40), (90, -44), (120, -40)), hy=track(u, (74, 0), (96, 14), (124, -10)), tall=track(u, (24, 0), (34, -.07), (42, .04), (50, 0)),
        rax=track(u, (22, 0), (33, 38), (46, -6), (60, 0)) + hand * -132, rb=track(u, (22, 0), (33, 26), (48, 0)) + hand * (92 + 11 * np.sin(u * .7)), ray=hand * -14, lax=track(u, (22, 0), (33, 42), (46, -6), (60, 0)), lb=track(u, (22, 0), (33, 26), (48, 0)), raz=track(u, (24, 0), (33, 26), (46, 0)), laz=track(u, (24, 0), (33, -26), (46, 0)), rl=track(u, (24, 0), (33, -34), (46, 0)), ll=track(u, (24, 0), (33, -8), (46, 0)), rk=track(u, (24, 0), (33, 26), (46, 0)), lk=track(u, (24, 0), (33, 44), (46, 0)), lift=track(u, (20, 0), (33, -60), (44, 30), (58, 0)) * .5)))


def bank(u, s):
    """The hand is still out from the ice; he looks at it; then something moves on the far bank."""
    hop = lambda a: np.where((u > a) & (u < a + 20), .5 * np.sin(np.pi * np.clip((u - a) / 20, 0, 1)), 0); amazed = track(u, (128, 0), (150, 1)); wind = track(u, (50, 0), (90, 1), (330, 1), (414, .3)); b = breeze(u, 16, .7); g = breeze(u, 52, 1.9)
    return rows(u, s['me'], **add({n: b[n] + (g[n] - b[n]) * wind for n in b}, duck(track(u, (46, 0), (54, .8), (59, 0), (74, 0), (80, .9), (94, 0))), dict(rax=track(u, (0, -88), (12, -88), (26, -48), (38, -46), (50, 0)), rb=track(u, (0, 0), (12, 0), (26, 78), (40, 78), (52, 0), (58, 0), (64, 40), (82, 30), (94, 0)), lb=track(u, (58, 0), (64, 40), (82, 30), (94, 0)) + 92 * amazed, ray=track(u, (12, 0), (26, -26), (40, -26), (50, 0)), hp=track(u, (0, 4), (12, 6), (24, 26), (40, 26), (52, 0), (100, -4), (150, -16), (200, -22)), hy=track(u, (14, 0), (26, 16), (40, 16), (52, 0), (84, 0), (98, -42), (114, -42), (130, 38), (148, 38), (166, 0)), hr=track(u, (16, 0), (28, 9), (40, 9), (50, 0)),
        y=hop(56), lean=track(u, (50, 0), (62, -13), (78, 4), (90, -3), (150, -7)), tall=track(u, (48, 0), (54, -.05), (60, .06), (74, 0), (79, -.05), (90, 0)), rl=track(u, (56, 0), (64, 16), (74, 0)), ll=track(u, (56, 0), (64, -30), (74, 0)), rk=track(u, (56, 0), (64, 50), (74, 0)), lk=track(u, (56, 0), (64, 62), (74, 0)), raz=track(u, (54, 0), (63, 78), (80, 12), (92, 0)) + 6 * amazed, laz=track(u, (54, 0), (63, -78), (80, -12), (92, 0)) - 6 * amazed, lax=-128 * amazed, lay=20 * amazed), dict(rax=-128 * amazed, ray=-20 * amazed, rb=92 * amazed)))


def calm(u, s):
    """He stands on the bank and looks over the river; only the cape moves a little. When the first things rise on the other side he takes half a step back and lifts his head."""
    k = track(u, (118, 0), (142, 1)); return rows(u, s['me'], **add(breeze(u, 12, .55), dict(hy=track(u, (0, -16), (60, -16), (104, 13), (142, 0)), hp=track(u, (0, 3), (118, 3), (150, -9), (260, -17)), lean=-4 * k + .6 * np.sin(u / 60 * 1.7), ll=9 * k, lk=5 * k, rax=2.2 * np.sin(u / 60 * 1.9), lax=-2.2 * np.sin(u / 60 * 1.9), raz=track(u, (120, 0), (146, 9)), laz=-track(u, (120, 0), (146, 9)))))


def gust(u, s):
    """The wind tears at him till there is nothing left to take; then he looks about and sits down. r: pictures of the finished film since the wind came."""
    r = u - 38.; low = track(r, (280, 0), (302, 1), (368, 1)); blow = track(r, (10, .3), (60, 1), (200, 1), (209, 0)); b = breeze(u, 10, .5); g = breeze(u * 1.5, 150, 3.2); t = r / 60; shield = track(r, (30, 0), (70, 1), (212, 1), (232, 0))
    return rows(u, s['me'], **add({n: b[n] + (g[n] - b[n]) * blow for n in b}, dict(lean=track(r, (20, 0), (70, 17), (204, 19), (212, 27), (224, -3), (234, 0)) + 2.2 * blow * np.sin(t * 9), roll=2 * blow * np.sin(t * 6.1), lax=-92 * shield + 5 * blow * np.sin(t * 13), lay=30 * shield, lb=78 * shield, hp=track(r, (30, 0), (70, 18), (206, 20), (226, 6), (240, -4), (278, -2), (302, 14)), hy=track(r, (232, 0), (242, -38), (254, -38), (264, 34), (276, 34), (288, 0)), rax=track(r, (30, 0), (70, 30), (206, 30), (216, -30), (228, 0)), rb=track(r, (30, 0), (70, 34), (206, 34), (228, 0)), rk=track(r, (30, 0), (70, 10), (206, 10), (228, 0)), lk=track(r, (30, 0), (70, 42), (206, 42), (228, 0)), raz=track(r, (30, 0), (70, 16), (206, 16), (228, 0)), rl=track(r, (30, 0), (70, 24), (206, 24), (215, -26), (228, 0)), ll=track(r, (30, 0), (70, -36), (206, -36), (228, 0))), dict(y=-.56 * low, rl=-116 * low, ll=-116 * low, rk=122 * low, lk=122 * low, rax=-58 * low, lax=-58 * low, ray=-16 * low, lay=16 * low, rb=34 * low, lb=34 * low, lean=9 * low, lift=44 * low)))


def cocoa(u, s):
    """The priest is not the only one who had a cup."""
    t = u / 60; return rows(u, s['me'], y=track(u, (0, 0), (72, s['up'])) + .06 * np.sin(t * 5), yaw=9 * np.sin(t * 3.1), hy=20 * np.sin(t * 4.3), hp=track(u, (0, 26), (30, 22), (52, -6)), lean=6 * np.sin(t * 3.7), roll=9 * np.sin(t * 4.9), raz=84 + 40 * np.sin(t * 17), laz=-84 - 40 * np.sin(t * 17), ray=90, lay=-90, rb=30 - 28 * np.sin(t * 17 - .9), lb=30 - 28 * np.sin(t * 17 - .9), rl=30 * np.sin(t * 13) - 12, ll=-30 * np.sin(t * 13) - 12, rk=46 - 38 * np.cos(t * 13), lk=46 + 38 * np.cos(t * 13), lift=14 + 12 * np.sin(t * 5), flap=5 * np.sin(t * 9))
