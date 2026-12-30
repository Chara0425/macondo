"""The Buendia house, x 26..100, z -17..22: one storey, white, a century of rooms side by side.

Floor blocks lie at y=69, everything stands on y=70; the street and the yard are at 68.  Three long bodies round two patios and the garden:
  z -15..-10  street row: dream | founder's laboratory | twins | Aureliano Segundo | Amaranta | zaguan | formal parlour | Meme | Fernanda | the pope
  z  -8..  2  gallery, dolls, bath | patio of the well | second parlour | dark patio, saints, Gaston
  z   4.. 10  workshop | kitchen | granary | passage | dining room | Ursula | schoolgirls | chamber pots
  z  12.. 20  Melquiades twice | porch of begonias, garden | the wing that sinks"""
import math

import numpy as np

from . import arch as A
from . import blocks as bl
from . import flora
from . import furn as F
from . import people, props_a, props_b
from . import zone_house_kit as K
from .blocks import S
from .zone_house_props import FREE, HANG

W_, P_ = 'smooth_quartz', 'red_terracotta'
G, Y = 69, 70                                  # floor block, first air above it


# ------------------------------------------------------------------ shell
def _wall(w, x0, z0, x1, z1, y0=69, y1=74, m=W_):
    w.fill(min(x0, x1), y0, min(z0, z1), max(x0, x1), y1, max(z0, z1), m)


SILL = dict(dark_oak='dark_oak_planks', spruce='spruce_planks', mangrove='mangrove_planks', pale_oak='smooth_stone')


def door(w, x, z, look, kind='dark_oak', n=1, open=True, top='dark_oak_trapdoor', h=3, hinge=None, sill=None):
    """Doorway in a wall, n leaves wide (second leaf at x+1 or z+1), 2 high with a pierced panel above.  look = the way one walks in."""
    ns = look in ('north', 'south')
    for i in range(n):
        X, Z = (x + i, z) if ns else (x, z + i)
        w.clear(X, Y, Z, X, Y + h - 1, Z); w.set(X, G, Z, sill or SILL.get(kind, 'polished_granite'))
        if kind:
            first = i == 0; left = first if look in ('north', 'east') else not first
            w.door(X, Y, Z, look, kind, hinge=hinge or ('left' if left or n == 1 else 'right'), open=open)
        if top and h > 2: w.fill(X, Y + 2, Z, X, Y + h - 1, Z, S(top, facing=look, open=True))


GRILLES = []                                   # street windows (x, width) that get a cage of turned spindles


def reja(w, x, n=2, h=3, z=-16, out=-1, y=Y, shut=True, wood='dark_oak', pots=(), low=1):
    """Street window: hole in the wall, cage of turned bars one block in front on a moulded foot, own little roof, shutters folded into the reveal."""
    y += low - 1; f = 'south' if out < 0 else 'north'
    w.clear(x, y, z, x + n - 1, y + h - 1, z)
    w.fill(x, y - 1, z + out, x + n - 1, y - 1, z + out, S('smooth_quartz_stairs', facing=f, half='top')); w.fill(x, y, z + out, x + n - 1, y + h - 1, z + out, 'barrier'); GRILLES.append((x, n))
    w.fill(x, y + h, z + out, x + n - 1, y + h, z + out, 'brick_slab')
    if shut:
        for j in range(h): w.set(x, y + j, z, S(f'{wood}_trapdoor', facing='east', open=True)); w.set(x + n - 1, y + j, z, S(f'{wood}_trapdoor', facing='west', open=True))
    for i, p in enumerate(pots):
        if p: w.pot(x + i, y, z, p) if not shut else None


def shell(w):
    w.fill(26, 68, -18, 100, 68, 22, 'packed_mud')
    w.clear(26, 69, -17, 100, 76, 22); w.fill(27, 69, -16, 99, 69, 21, 'polished_andesite')          # the almonds' crowns may stay above the roof
    w.replace(26, 77, -17, 100, 100, 22, ['short_grass', 'fern', 'tall_grass', 'leaf_litter'], 'air')
    q = lambda *a, **k: _wall(w, *a, **k)
    # long walls
    q(27, -16, 99, -16); q(32, -9, 99, -9); q(27, 21, 46, 21); q(79, 21, 99, 21)
    q(32, 3, 99, 3); q(32, 11, 99, 11); q(27, -16, 27, 21); q(99, -16, 99, 21); q(32, -16, 32, 21)
    # street row
    for x in (39, 46, 53, 60, 65, 76, 83, 91): q(x, -16, x, -9)
    # between the bodies
    q(33, -5, 46, -5); q(39, -5, 39, 3); q(46, -5, 46, 3); q(65, -9, 65, 3); q(76, -9, 76, 1); q(65, 1, 79, 1); q(79, 1, 79, 11); w.clear(66, 70, 3, 78, 74, 3)
    q(85, -5, 99, -5); q(85, -5, 85, 3); q(92, -5, 92, 3)
    # middle row
    for x in (40, 52, 60, 65, 87, 95): q(x, 3, x, 11)
    # south blocks
    for a, b in ((32, 46), (79, 99)): q(a, 14, b, 14)
    for x in (39, 46, 79, 86, 93): q(x, 14, x, 21)
    q(46, 11, 46, 14); q(79, 11, 79, 14)
    for z in (-11, -6, -1, 4, 9, 14, 19): q(27, z, 32, z)
    # the pavilion of the parlours stands two blocks higher
    for a in ((65, -16, 65, -9), (60, -16, 76, -16), (60, -9, 76, -9), (60, -16, 60, -9), (76, -16, 76, 1), (65, -9, 65, 1), (65, 1, 76, 1)): q(*a, y0=75, y1=76)


def tiled(w, rects, y, holes=(), old=None, gone=None, seed=0):
    """Clay tile roof of several wings: every rectangle (eaves included) is a hipped roof of its own, where wings meet the higher one wins, so valleys come by themselves.
    A rectangle may carry a string of sides without slope ('n', 's', 'e', 'w': the wing runs on into another roof or ends in a gable).  Half a block up per block.
    old(x, z) 0..1: how grey with age; gone(x, z): places without tiles.  Returns {(x, z): level}."""
    x0, z0, x1, z1 = min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects); L = np.full((z1 - z0 + 3, x1 - x0 + 3), -1)
    for r in rects:
        a, b, c, d = r[:4]; open_ = r[4] if len(r) > 4 else ''; zz, xx = np.mgrid[b:d + 1, a:c + 1]; q = np.full(zz.shape, 99)
        for side, v in (('w', xx - a), ('e', c - xx), ('n', zz - b), ('s', d - zz)):
            if side not in open_: q = np.minimum(q, v)
        t = L[b - z0 + 1:d - z0 + 2, a - x0 + 1:c - x0 + 2]; np.maximum(t, q, out=t)
    for a, b, c, d in holes: L[b - z0 + 1:d - z0 + 2, a - x0 + 1:c - x0 + 2] = -1
    zz, xx = np.nonzero(L >= 0); l = L[zz, xx]; n, s, e, o = L[zz - 1, xx], L[zz + 1, xx], L[zz, xx + 1], L[zz, xx - 1]; X, Z = xx + x0 - 1, zz + z0 - 1
    alongz = np.maximum(n, s) > l                                    # slope falls north or south: tile rows run along z
    u, v = np.where(alongz, X, Z), np.where(alongz, Z, X)
    q = A.noise(u, 0 * u, v, (1.05, 1, 3.6), 64 + seed) * .62 + A.noise(X, 0 * X, Z, 6, 65) * .33 + A._h(u, v, u * 0, 66) * .14; q = (q - .54) * 1.5 + .5 - .13 * (l == 0)
    age = np.array([old(a, b) for a, b in zip(X, Z)]) if old else np.zeros(len(l)); new, grey = [A.fam(f).sl for f in A.ROOFS['teja']], [A.fam(f).sl for f in A.ROOFS['teja_vieja']]
    ridge = ((n < l) & (s < l)) | ((e < l) & (o < l)) | ((n < l) & (s == l) & (e <= l) & (o <= l) & (np.minimum(e, o) == l) & False)
    out = {}
    for i in range(len(l)):
        if gone and gone(X[i], Z[i]): continue
        k = int(np.clip(q[i] * 8, 0, 7)); f = 'mud_brick_slab' if ridge[i] else (grey if A._h(X[i:i + 1], Z[i:i + 1], X[i:i + 1], 5)[0] < age[i] else new)[k]
        w.set(int(X[i]), y + int(l[i]) // 2, int(Z[i]), S(f, type='top' if l[i] % 2 else 'bottom')); out[int(X[i]), int(Z[i])] = int(l[i])
    for (a, b), lv in out.items():                                   # rafter ends under the free eaves
        if lv: continue
        for dx, dz, face in ((0, 1, 'south'), (0, -1, 'north'), (1, 0, 'east'), (-1, 0, 'west')):
            if (a - dx, b - dz) not in out and (a + dx, b + dz) in out and (a if dx == 0 else b) % 2 == 0 and w.is_air(a, y - 1, b) and not w.is_air(a + dx, y - 1, b + dz): w.set(a, y - 1, b, S('spruce_stairs', facing=face, half='top'))
    return out


def roofs(w):
    old = lambda x, z: .12 + max(0, (x - 74) / 26) * .75 * (z > 0) + max(0, (x - 84) / 30)
    tiled(w, [(26, -17, 61, -5, 'e'), (75, -17, 100, -5, 'w'), (26, 2, 100, 12), (26, -17, 33, 22), (32, -17, 47, 12), (84, -17, 100, 12), (31, 12, 47, 22), (78, 12, 100, 22)],
          75, holes=[(60, -17, 76, 1), (47, -4, 64, 1), (78, -4, 83, 1)], old=old)
    tiled(w, [(59, -17, 77, 2)], 77, old=old, seed=9)


# rooms: free floor cells x0, z0, x1, z1 and clear height
ROOM = dict(lab=(33, -15, 38, -10, 5), twins=(40, -15, 45, -10, 5), segundo=(47, -15, 52, -10, 5), amaranta=(54, -15, 59, -10, 5), zaguan=(61, -15, 64, -10, 6), sala=(66, -15, 75, -10, 6),
            meme=(77, -15, 82, -10, 5), fernanda=(84, -15, 90, -10, 5), pope=(92, -15, 98, -10, 5), hall_w=(33, -8, 45, -6, 5), gallery=(47, -8, 64, -6, 5), dolls=(33, -4, 38, 2, 5), bath=(40, -4, 45, 2, 5),
            sala2=(66, -8, 75, 0, 6), hall_e=(77, -8, 98, -6, 5), saints=(86, -4, 91, 2, 5), gaston=(93, -4, 98, 2, 5), workshop=(33, 4, 39, 10, 5), kitchen=(41, 4, 51, 10, 5), granary=(53, 4, 59, 10, 5),
            passage=(61, 4, 64, 10, 5), dining=(66, 2, 78, 10, 5), ursula=(80, 4, 86, 10, 5), girls=(88, 4, 94, 10, 5), pots=(96, 4, 98, 10, 5), lobby_w=(33, 12, 45, 13, 4), old=(33, 15, 38, 20, 5), melquiades=(40, 15, 45, 20, 5),
            lobby_e=(80, 12, 98, 13, 4), sunk1=(80, 15, 85, 20, 5), sunk2=(87, 15, 92, 20, 5), sunk3=(94, 15, 98, 20, 5), **{f'dream{i}': (28, -15 + 5 * i, 31, -12 + 5 * i, 4) for i in range(7)})


def openings(w):
    """All doors, arches and windows."""
    # the gate of the house: two leaves, carved panel, fan, and a moulded frame
    door(w, 62, -16, 'south', 'dark_oak', 2, top=None, h=4, sill='stone_bricks'); w.fill(62, 72, -16, 63, 72, -16, S('dark_oak_trapdoor', facing='north', open=True)); w.fill(62, 73, -16, 63, 73, -16, 'yellow_stained_glass_pane')
    door(w, 65, -12, 'east', top='dark_oak_trapdoor')
    w.clear(61, 70, -9, 64, 73, -9); w.set(61, 73, -9, S('smooth_quartz_stairs', facing='west', half='top')); w.set(64, 73, -9, S('smooth_quartz_stairs', facing='east', half='top'))
    for x, k in ((57, 'dark_oak'), (50, 'dark_oak'), (43, 'dark_oak'), (36, 'spruce')): door(w, x, -9, 'north', k)
    door(w, 32, -13, 'west', 'pale_oak', top=None, h=2)
    for z in (-11, -6, -1, 4, 9, 14): door(w, 30, z, 'south', 'pale_oak', top=None, h=2)
    door(w, 30, 19, 'south', 'pale_oak', open=False, top=None, h=2); door(w, 30, 21, 'south', 'spruce', top=None, h=2)
    door(w, 36, -5, 'south', 'pale_oak'); door(w, 43, -5, 'south', 'spruce', open=False)
    door(w, 69, -9, 'south'); door(w, 69, 1, 'south'); door(w, 76, -7, 'east', None, top=None); door(w, 65, -7, 'west', None, top=None)
    for x, k in ((80, 'dark_oak'), (87, 'dark_oak'), (95, 'dark_oak')): door(w, x, -9, 'north', k)
    door(w, 88, -5, 'south', 'mangrove'); door(w, 95, -5, 'south', 'dark_oak')
    w.clear(77, 70, -5, 84, 74, -5)
    door(w, 71, 11, 'south', 'dark_oak', 2); door(w, 57, 11, 'north', 'spruce'); door(w, 52, 7, 'west', None, top=None); door(w, 50, 11, 'north', 'spruce'); door(w, 49, 3, 'south', 'spruce')
    for z in (3, 11):
        w.clear(61, 70, z, 64, 73, z); w.set(61, 73, z, S('smooth_quartz_stairs', facing='west', half='top')); w.set(64, 73, z, S('smooth_quartz_stairs', facing='east', half='top'))
    door(w, 36, 11, 'north', 'spruce'); door(w, 43, 14, 'south', 'dark_oak'); door(w, 36, 14, 'south', 'dark_oak')
    w.clear(46, 70, 12, 46, 72, 13); w.clear(79, 70, 12, 79, 72, 13)
    door(w, 83, 11, 'north', 'dark_oak'); door(w, 91, 11, 'north', 'pale_oak'); door(w, 95, 7, 'east', 'spruce')
    for x, k in ((82, 'spruce'), (89, None), (96, None)): door(w, x, 14, 'south', k, top=None if k is None else 'spruce_trapdoor')
    # street windows
    for x, n in ((35, 2), (42, 2), (49, 2), (56, 2), (68, 2), (72, 2), (79, 2), (95, 2)): reja(w, x, n)
    reja(w, 86, 3)
    # towards patios, porch and yard
    for x, n, z, o in ((47, 2, 11, 1), (55, 2, 3, -1), (81, 2, 3, -1), (74, 2, 11, 1), (67, 2, 11, 1)): w.clear(x, 71, z, x + n - 1, 72, z)
    w.clear(41, 71, 21, 44, 73, 21); w.clear(34, 71, 21, 37, 73, 21)
    w.clear(65, 71, -4, 65, 73, -2)


CEIL = dict(sala='dark_oak_planks', dining='dark_oak_planks', fernanda='dark_oak_planks', saints='dark_oak_planks', pope='mangrove_planks', meme='pale_oak_planks', dolls='pale_oak_planks', twins='birch_planks', girls='birch_planks',
            bath='birch_planks', segundo='oak_planks', gaston='oak_planks', **{f'dream{i}': 'pale_oak_planks' for i in range(7)})


def ceilings(w):
    """Boards on top of every room; what one sees of them is painted by zone_house_ceilings."""
    for n, (x0, z0, x1, z1, h) in ROOM.items(): w.fill(x0, Y + h, z0, x1, Y + h, z1, CEIL.get(n, 'spruce_planks'))


ONLY = None                                    # for tries: names of the rooms to furnish


def build(w):
    w.tag = 'house'; K.reset(); GRILLES.clear(); HANG.clear()
    shell(w); ceilings(w); openings(w); roofs(w)
    FREE.update((x, z) for x, _, z in BLOOD)
    from . import zone_house_rooms as R, zone_house_out as O
    for n, fn in R.ROOMS.items():
        if ONLY is None or n in ONLY: fn(w)
    R.traces(w, [n for n in R.ROOMS if ONLY is None or n in ONLY]); K.paint_all(w)
    from . import zone_house_ceilings as ceil
    r = {n: q for n, q in ROOM.items() if ONLY is None or n in ONLY or n[:5] == 'dream' and 'dream' in ONLY}; r.update(dream_out=(28, 20, 31, 20, 4)) if ONLY is None else None; ceil.paint(w, r); ceil.cords(w, r)
    for x, z in ((68, -11), (72, -11), (68, -6), (72, -6)): w.is_air(x, 72, z) and w.set(x, 72, z, S('light', level=11))          # the front parlour is dim even at noon


# ------------------------------------------------------------------ the thread of blood
def _trail():
    """Every cell from the street to Ursula's feet, y = the air above the floor."""
    c = [(62, 69, -18), (62, 70, -17)]
    def go(x, z):
        while (c[-1][0], c[-1][2]) != (x, z):
            a, y, b = c[-1]; c.append((a + (x > a) - (x < a), 70, b) if a != x else (a, 70, b + (z > b) - (z < b)))
    for p in ((62, -12), (66, -12), (66, -10), (69, -10), (69, 3), (77, 3), (77, 9), (72, 9), (72, 13), (57, 13), (57, 7), (48, 7), (48, 6), (46, 6)): go(*p)
    return c


BLOOD = _trail()
