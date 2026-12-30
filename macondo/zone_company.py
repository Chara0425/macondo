"""The banana company's town: a clean foreign place behind an electric fence, at dusk, with its own end already standing at the western edge.

Ground surface y = 68.  Gate in the east (x -190, z -30), Gate Avenue runs west to Mr Brown's house.
Houses are drawn from letter plans, see house().
"""
import math

import numpy as np

from . import arch as A
from . import connect, flora
from . import furn as F
from . import mechanics                                          # registers the colours of the map's biomes, which flora.tint asks for
from . import people, props_a, props_b
from . import props_company as pc
from . import company_things as CT
from . import company_decor as DC
from . import company_finish as CF
from . import blocks as bl
from .blocks import S, AIR
from .world import VEC, OPP

G = 68
X0, Z0, X1, Z1 = -345, -128, -188, 68
WHITE = 'pale_oak_planks'
_T = {'south': 0, 'west': 1, 'north': 2, 'east': 3}


# ================================================================== small tools
def put(c, x, y, z, name, yaw=0, scale=None):
    """Any prop of the map, standing on height y (props_a, props_b or our own)."""
    if name in pc.pb.BUILT and name in pc.NAMES: pc.put(c, x, y, z, name, yaw, scale)
    elif name in props_b.INFO: props_b.put(c, x, y, z, name, yaw, scale)
    else: props_a.put(c, x, y, z, name, yaw, scale)


def hung(c, x, y, z, name, scale=None, yaw=0):
    """One of our own lamps with its highest point at height y."""
    b = pc.pb.BUILT[name]; k = scale or b.scale; c.prop(x, y - (b.size[1] / 16 - b.rise) * k, z, name, k, yaw)


def hang(c, x, y, z, name, yaw=0, on='ceiling', scale=None): props_a.put(c, x, y, z, name, yaw, scale, on=on)


def flat(c, x, y, z, item, s=.4, yaw=0): F._i(c, x, y, z, item, s, yaw, True)


def bits(c, *parts, at=(0, 0, 0), vr=.5): F._px(c, *parts, at=at, vr=vr)


def light(c, x, y, z, n=11):
    if c.is_air(x, y, z): c.set(x, y, z, S('light', level=n))


def who(c, x, y, z, name, yaw=0, **k): people.put(c, x, y, z, name, yaw=yaw, **k)


def leaves(k): return S(k + '_leaves', persistent=True)


def items(*l):
    """Chest contents: 'paper' or ('paper', 3) or a ready item dictionary."""
    from . import nbt
    out = []
    for i, q in enumerate(l):
        d = dict(q) if isinstance(q, dict) else {'id': 'minecraft:' + (q if isinstance(q, str) else q[0]), 'count': 1 if isinstance(q, str) else q[1]}
        out.append({'Slot': nbt.Byte(i * 5 % 27), **d})
    return out


# ================================================================== houses from letter plans
HOUSES, AT = [], {}               # every house of the last build, and the same by part: for looking into the rooms


class House:
    """rooms[letter] = (frame at the room's back left cell on the floor, w, d); .F floor block, .H clear height, .roof"""


PAINT = {  # dado, wall, frieze
    'sage': ('green_terracotta', 'stripped_birch_wood', 'smooth_sandstone'), 'sea': ('smooth_quartz', 'smooth_quartz', 'smooth_quartz'), 'sky': ('smooth_quartz', 'smooth_quartz', 'smooth_quartz'),
    'rose': ('pink_terracotta', 'stripped_cherry_wood', 'smooth_quartz'), 'cream': ('stripped_oak_wood', 'smooth_sandstone', 'smooth_quartz'), 'white': ('smooth_quartz', 'smooth_quartz', 'smooth_quartz'),
    'ochre': ('brown_terracotta', 'stripped_oak_wood', 'smooth_sandstone'), 'wine': ('stripped_mangrove_wood', 'red_terracotta', 'smooth_sandstone'), 'blue': ('smooth_quartz', 'smooth_quartz', 'smooth_quartz'),
    'lemon': ('yellow_terracotta', 'stripped_bamboo_block', 'smooth_quartz'), 'tile': ('smooth_quartz', 'smooth_quartz', 'smooth_quartz'), 'mint': ('smooth_quartz', 'smooth_quartz', 'smooth_quartz'),
    'linen': ('mushroom_stem', 'bone_block', 'smooth_quartz'), 'wood': ('stripped_dark_oak_wood', 'stripped_spruce_wood', 'smooth_sandstone'), 'grey': ('smooth_quartz', 'smooth_quartz', 'smooth_quartz'), 'lilac': ('purple_terracotta', 'magenta_terracotta', 'smooth_quartz')}


def house(c, plan, rooms, F_=3, H=4, roof='red', porch=(), porch_posts='pale_oak_fence', part='linen', out=WHITE, corner='stripped_pale_oak_log', shut='warped', mesh='light_gray_stained_glass_pane', glow='orange_stained_glass_pane', transom='waxed_copper_bulb[lit=true]', door='pale_oak', gables='', skirt=3, pitch=1,
          steps=(), base='open', over=1, rail='pale_oak_fence', monitor=True, doors='spruce', noroof=False, feet=True):
    """Company house from a letter plan (list of strings, back row first, front row last; local z of the last row = 0, x of the first column = 0).
    The outer ring of the plan is the inner wall, a second skin of boards stands one block outside it, so windows sit in niches.
      ring:   -  wall    w  window (sill, two high)    D  outside door    G  double glass door / french window (2 cells)    v  small high window
      inside: letters = rooms   #  partition    d  door in it    o  archway    blank = not part of the house
    rooms: {letter: (paint, floor function(c, x0, z0, x1, z1, y) or block)}.  porch: rectangles (x0, z0, x1, z1) of verandah floor.  steps: (x, z, facing you walk up, width)."""
    n, m = max(map(len, plan)), len(plan); P = [r.ljust(n) for r in plan]; z0 = 1 - m; at = lambda x, z: P[z - z0][x] if 0 <= x < n and 0 <= z - z0 < m else ' '
    h = House(); h.F, h.H, h.c = F_, H, c; HOUSES.append(h); f1, top = F_ + 1, F_ + H; pc_ = PAINT[part]; w = c.w
    cells = [(x, z) for z in range(z0, 1) for x in range(n) if at(x, z) != ' ']; ring = {(x, z) for x, z in cells if at(x, z) in '-wDGv'}
    # boxes: floor, walls
    skin = {(x + a, z + b) for x, z in ring for a in (-1, 0, 1) for b in (-1, 0, 1) if at(x + a, z + b) == ' '}
    for x, z in list(skin) + cells: c.fill(x, F_, z, x, F_ + H + 2, z, AIR)
    for x, z in skin | set(cells): c.set(x, F_, z, 'spruce_planks')
    rect = {}
    for x, z in cells:
        ch = at(x, z)
        if ch.isupper() and (x, z) not in ring:
            a = rect.setdefault(ch, [x, z, x, z]); a[0], a[1], a[2], a[3] = min(a[0], x), min(a[1], z), max(a[2], x), max(a[3], z)
    def near(x, z):
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            q = at(x + a, z + b)
            if q.isupper() and (x + a, z + b) not in ring: return q
    for x, z in cells:
        ch = at(x, z)
        if (x, z) in ring:
            q = near(x, z); p = PAINT[rooms[q][0]] if q else pc_; c.set(x, f1, z, p[0]); c.fill(x, f1 + 1, z, x, top - 1, z, p[1]); c.set(x, top, z, p[2]); c.set(x, top + 1, z, WHITE)
        elif ch in '#do': c.set(x, f1, z, pc_[0]); c.fill(x, f1 + 1, z, x, top - 1, z, pc_[1]); c.set(x, top, z, pc_[2]); c.set(x, top + 1, z, WHITE)
        else: c.set(x, top + 1, z, WHITE)
    for x, z in skin: c.set(x, F_, z, WHITE if out == WHITE else 'polished_andesite')
    for x, z in skin:
        k = sum((x + a, z + b) in ring for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); c.fill(x, f1, z, x, top, z, out if k else corner)
    h.rect, h.rooms = rect, {}
    for q, (a, b, d, e) in rect.items():
        fl = rooms[q][1]; fl(c, a, b, d, e, F_) if callable(fl) else c.fill(a, F_, b, d, F_, e, fl); h.rooms[q] = (c.frame(a, f1, b), d - a + 1, e - b + 1)
        ax = 'x' if d - a <= e - b else 'z'                                                                          # beams across the short way
        for t in range((b if ax == 'x' else a) + 1, (e if ax == 'x' else d), 3):
            if rooms[q][2:] != ('nobeam',): c.fill(*((a, top, t, d, top, t) if ax == 'x' else (t, top, b, t, top, e)), S('pale_oak_slab' if rooms[q][0] not in ('wood', 'wine', 'ochre') else 'dark_oak_slab', type='top'))
    # openings
    def outward(x, z):
        return next((f for f, (a, b) in VEC.items() if at(x + a, z + b) == ' '), 'south')
    for x, z in cells:
        ch = at(x, z); f = outward(x, z); dx, dz = VEC[f]; ox, oz = x + dx, z + dz
        if ch in 'wv' and (x, z) in ring:
            lo, hi = (f1 + 1, top - 1) if ch == 'w' else (top - 1, top - 1); c.fill(x, lo, z, x, hi, z, AIR); c.fill(ox, lo, oz, ox, hi, oz, mesh); glow and ch == 'w' and (c.set(ox, hi, oz, glow), transom and c.set(ox, top, oz, transom)); c.set(x, lo - 1, z, 'smooth_quartz' if ch == 'w' else c.get(x, lo - 1, z) and PAINT[rooms[near(x, z)][0]][1])
            sx, sz = abs(dz), abs(dx)
            for s in (-1, 1):
                a, b = ox + s * sx, oz + s * sz
                if at(x + s * sx, z + s * sz) not in 'wv' and shut and ch == 'w' and c.is_air(a + dx, lo, b + dz): c.fill(a + dx, lo, b + dz, a + dx, hi, b + dz, S(shut + '_trapdoor', facing=f, open=True, half='bottom'))
            if c.is_air(ox + dx, lo - 1, oz + dz): pass
        elif ch == 'D': c.fill(x, f1, z, x, f1 + 2, z, AIR); c.door(ox, f1, oz, OPP[f], door); c.set(ox, f1 + 2, oz, glow or mesh); c.set(x, F_, z, c.get(x, F_, z) and 'spruce_planks')
        elif ch == 'G' and (x, z) in ring:
            c.fill(x, f1, z, x, f1 + 2, z, AIR); sx, sz = abs(dz), abs(dx); first = at(x - sx, z - sz) != 'G'
            left = {'south': first, 'north': not first, 'west': first, 'east': not first}[f]; c.door(ox, f1, oz, OPP[f], door, 'left' if left else 'right'); c.set(ox, f1 + 2, oz, glow or mesh); transom and c.set(ox, top, oz, transom)
        elif ch in 'do':
            along_x = at(x - 1, z) in '#-wdo' and at(x + 1, z) in '#-wdo' and not (at(x, z - 1) in '#-wdo' and at(x, z + 1) in '#-wdo')
            if ch == 'o': c.fill(x, f1, z, x, f1 + 2, z, AIR)
            else: c.fill(x, f1, z, x, f1 + 1, z, AIR); c.door(x, f1, z, 'north' if along_x else 'west', doors)
    # verandah
    for r in porch:
        a, b, d, e = r; c.fill(a, F_, b, d, F_, e, 'spruce_planks'); c.fill(a, f1, b, d, top, e, AIR)
    pset = {(x, z) for a, b, d, e in porch for x in range(a, d + 1) for z in range(b, e + 1)} - skin - set(cells); solid = skin | set(cells)
    stepcells = set()
    for x, z, f, wd in steps:
        dx, dz = VEC[f]; sx, sz = abs(dz), abs(dx)
        for i in range(wd): stepcells.add((x + i * sx + dx, z + i * sz + dz))
    edge = {p for p in pset if any((p[0] + a, p[1] + b) not in pset | solid for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, z in edge:
        cr = not (((x + 1, z) in edge or (x + 1, z) in solid) and ((x - 1, z) in edge or (x - 1, z) in solid)) and not (((x, z + 1) in edge or (x, z + 1) in solid) and ((x, z - 1) in edge or (x, z - 1) in solid))
        horiz = (x + 1, z) in edge or (x - 1, z) in edge; t = x if horiz else z
        c.set(x, top, z, S('stripped_pale_oak_log', axis='x' if horiz else 'z'))
        if (x, z) in stepcells: c.fill(x, f1, z, x, top - 1, z, AIR)
        elif cr or t % 4 == 0: c.fill(x, f1, z, x, top - 1, z, porch_posts)
        elif rail: c.set(x, f1, z, rail)
        c.set(x, F_, z, S('stripped_pale_oak_log', axis='x' if horiz else 'z'))
    h.edge, h.porch = edge, pset
    # feet
    allf = solid | pset
    for x, z in allf:
        rim = any((x + a, z + b) not in allf for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if F_ == 1 or not feet: continue
        if base == 'solid': c.fill(x, 1, z, x, F_ - 1, z, 'stone_bricks' if rim else 'cobblestone')
        elif (x - 0) % 4 == 0 and z % 4 == 0 or rim and (x % 4 == 0 and ((x, z + 1) not in allf or (x, z - 1) not in allf) or z % 4 == 0 and ((x + 1, z) not in allf or (x - 1, z) not in allf)): c.set(x, 1, z, 'andesite_wall'); c.fill(x, 2, z, x, F_ - 1, z, 'andesite_wall') if F_ > 2 else None
        elif rim and F_ > 1 and base == 'lattice':
            q = next(f for f, (a, b) in VEC.items() if (x + a, z + b) not in allf); c.fill(x, 1, z, x, F_ - 1, z, S('pale_oak_trapdoor', facing=q, open=True))
    for x, z, f, wd in steps:
        k = {'north': 0, 'east': 1, 'south': 2, 'west': 3}[f]; dx, dz = VEC[f]
        for i in range(F_):
            for j in range(wd):
                px, pz = x + j * abs(dz) - dx * (F_ - 1 - i) * 0 - dx * i, z + j * abs(dx) - dz * i; yy = F_ - i
                c.set(px, yy, pz, S('smooth_quartz_stairs' if base == 'solid' else 'pale_oak_stairs', facing=f)); yy > 1 and c.set(px, yy - 1, pz, 'stone_bricks' if base == 'solid' else S('pale_oak_stairs', facing=OPP[f], half='top'))
            for j in (-1, wd):
                px, pz = x + j * abs(dz) - dx * i, z + j * abs(dx) - dz * i; c.fill(px, 1 if base == 'solid' else F_ - i, pz, px, F_ - i, pz, 'stone_bricks' if base == 'solid' else 'pale_oak_fence'); c.set(px, F_ - i + 1, pz, 'pale_oak_fence')
    if noroof:                                                                                                       # another storey follows: close the ceiling of this one, verandah included
        for x, z in allf: c.set(x, top + 1, z, WHITE)
        return h
    # roof over everything
    rects = _rects(allf, over); kind = ROOF[roof]
    h.roof = ro = A.roof(c, rects, top + 1, kind, pitch, gables=gables, ridge=None, wear=.15, skirt=skirt)
    for x, z in skin:
        r = ro.at(x, z)
        if r is not None and r - 1 > top: c.fill(x, top + 1, z, x, r - 1, z, out)
    for x, z in ring:
        r = ro.at(x, z)
        if r is not None and r - 1 > top + 1: c.fill(x, top + 2, z, x, r - 1, z, WHITE)
    if monitor and pitch == 1:                                                                                       # raised ridge that lets the hot air out
        ys, xs = np.nonzero(ro.mask & (ro.h == ro.top)); xs, ys = xs + ro.x0, ys + ro.z0; ax, bx, az, bz = xs.min(), xs.max(), ys.min(), ys.max()
        for x in range(ax, bx + 1):
            for z in range(az, bz + 1):
                if ro.at(x, z) == ro.top: c.set(x, ro.top, z, S('pale_oak_trapdoor', facing='south' if bx > ax else 'east', open=True)); c.set(x, ro.top + 1, z, S(A.fam(kind[0] if not isinstance(kind, str) else 'mangrove').sl))
        for x, z in ((ax - 1, az), (bx + 1, bz)) if bx > ax else ((ax, az - 1), (bx, bz + 1)):
            c.is_air(x, ro.top + 1, z) and c.set(x, ro.top + 1, z, S(A.fam(kind[0] if not isinstance(kind, str) else 'mangrove').sl))
    return h


ROOF = {'red': ['mangrove'] * 8, 'green': ['green'] * 8, 'grey': 'zinc', 'rust': 'zinc_rojo', 'blue': ['warped'] * 8, 'dark': ['deepslate', 'deepslate', 'blackstone', 'deepslate', 'deepslate', 'blackstone', 'deepslate', 'deepslate']}


def _rects(cells, over):
    """Runs of cells per row, grown by the overhang: rectangles for arch.roof."""
    rows = {}
    for x, z in cells: rows.setdefault(z, []).append(x)
    out = []
    for z, xs in rows.items(): out.append((min(xs) - over, z - over, max(xs) + over, z + over))
    return out


# ================================================================== floors
def boards(a='spruce_planks', b='oak_planks', along='x', border=None):
    def fl(c, x0, z0, x1, z1, y):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): u, v = (x, z) if along == 'x' else (z, x); c.set(x, y, z, a if (v * 7 + (u + v * 3) // 4) % 3 else b)
        if border: c.walls(x0, y, z0, x1, y, z1, border)
    return fl


def tiled(pattern, border='polished_blackstone'):
    """Cement tiles; the dark border only where the room is big enough to carry it."""
    return lambda c, x0, z0, x1, z1, y: F.tiles(c, x0, z0, x1, z1, y, pattern, border if min(x1 - x0, z1 - z0) > 4 else None)


def check(a, b, border=None):
    def fl(c, x0, z0, x1, z1, y):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): c.set(x, y, z, a if (x + z) % 2 else b)
        if border: c.walls(x0, y, z0, x1, y, z1, border)
    return fl


LAMP = ['pendant']                # the lamp of the house being built: pendant, lamp_silk, lamp_opal, lamp_tiffany


def bulb(c, x, y, z, drop=0, bare=False):
    """Electric lamp under the ceiling: y = the cell under it. Enamel shade, or a bare bulb on its wire for workshops."""
    if bare:
        for i in range(drop): c.set(x, y - i, z, S('iron_chain', axis='y'))
        c.set(x, y - drop, z, S('end_rod', facing='down'))
    else: b = pc.pb.BUILT[LAMP[0]]; k = b.scale; c.prop(x + .5, y + 1 - (b.size[1] / 16 - b.rise) * k, z + .5, LAMP[0], k); c.set(x, y, z, S('light', level=14))


_PICK = [0, 0]


def dress(h, wide, small, rooms=None, share=.5):
    """Walls that are still bare get something: the lists are used up in order (own wall props, or painting names with their size as 'macondo:timetable/1'),
    then the company's pictures, a different one each time.  Looks for free cells before a solid wall, keeps away from doors, windows, tall furniture and from what already hangs there."""
    w = h.c.w; wide, small = list(wide), list(small); n = len(CT.WIDE); wide += [CT.WIDE[(_PICK[0] + i) % n] for i in range(n)]; _PICK[0] += 5; n = len(CT.SMALL); small += [CT.SMALL[(_PICK[1] + i) % n] for i in range(n)]; _PICK[1] += 3; wide, small = list(dict.fromkeys(wide)), [t for t in dict.fromkeys(small) if t not in CT.WIDE or t not in wide]; r = w.rng; free_ = lambda n: n in ('air', 'light')
    for q, (f, W, D) in h.rooms.items():
        if rooms and q not in rooms: continue
        c0 = f.ptc(W / 2, 0, D / 2); near = [tuple(float(v) for v in e['Pos']) for e in w.ents if abs(float(e['Pos'][0]) - c0[0]) < 9 and abs(float(e['Pos'][2]) - c0[2]) < 9 and .9 < float(e['Pos'][1]) - c0[1] < 3.2]
        for face, cells, n in (('south', [(x, 0) for x in range(W)], (0, -1)), ('north', [(x, D - 1) for x in range(W)], (0, 1)), ('east', [(0, z) for z in range(D)], (-1, 0)), ('west', [(W - 1, z) for z in range(D)], (1, 0))):
            def ok(x, z):
                bx, bz = x + n[0], z + n[1]
                if not all(bl.STATE_NAME[f.get(bx, y, bz)] not in NOWALL and not bl.STATE_NAME[f.get(bx, y, bz)].endswith(('door', 'pane', 'bars', 'trapdoor')) for y in (0, 1, 2)): return False
                if not (free_(f.name(x, 1, z)) and free_(f.name(x, 2, z))): return False
                p = f.ptc(x + .5, 0, z + .5); return not any(abs(a - p[0]) < .8 and abs(b - p[2]) < .8 for a, _, b in near)
            run = []
            for x, z in cells + [(None, None)]:
                if x is not None and ok(x, z): run.append((x, z)); continue
                while run:
                    k = 2 if len(run) >= 2 and wide else 1; lst = wide if k == 2 else small
                    if not lst: break
                    if r.random() > share: run = run[k + 1:]; continue
                    t = lst.pop(0); (ax, az), (bx, bz) = run[0], run[k - 1]; low = f.is_air(ax, 0, az) and f.is_air(bx, 0, bz)
                    if '/' in t:
                        nm, sz = t.split('/'); P = (bx, bz) if face in ('north', 'east') else (ax, az)
                        if face == 'east': P = (bx, bz)
                        if face in ('south', 'west'): P = (ax, az)
                        y = 2 if sz in '12' else 1 if low else 2
                        if sz == '3' and not low: lst.append(t)
                        else: f.painting(P[0], y, P[1], face, nm if ':' in nm else 'minecraft:' + nm)
                    else:
                        gx, gz = {'south': (.5, .015), 'north': (.5, .985), 'east': (.015, .5), 'west': (.985, .5)}[face]; b = pc.pb.BUILT[t]; Y = 1.9 if low else 2.15
                        f.prop((ax + bx) / 2 + gx, Y, (az + bz) / 2 + gz, t, b.scale * (.92 if k == 2 else .9), {'south': 0, 'north': 180, 'east': -90, 'west': 90}[face])
                    run = run[k + (1 if len(run) > k + 1 else 0):]
                run = []


NOWALL = {'air', 'light', 'barrier', 'glass', 'lantern'}


# ================================================================== ground, roads, fence
def patch(w, x0, z0, x1, z1, pal, y=G, scale=3.2, seed=5, only=None):
    """Soft blotches of the blocks in `pal`, list neighbours lie side by side."""
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1)); t = A.noise(X, 0 * X, Z, scale, seed) * .75 + A.noise(X, 0 * X, Z, 1.3, seed + 1) * .25
    ids = np.array([S(p) for p in pal])[np.clip(((t - .2) / .6 * len(pal)).astype(int), 0, len(pal) - 1)]
    w.paint(X.ravel(), np.full(X.size, y), Z.ravel(), lambda a, b, c: ids.ravel(), only)


SHELL = ['calcite', 'diorite', 'calcite', 'smooth_sandstone', 'calcite']
CEMENT = ['light_gray_concrete', 'smooth_stone', 'light_gray_concrete', 'andesite']


def way(w, x0, z0, x1, z1, pal=CEMENT, kerb=True, seed=7):
    """Straight road over the box; white kerb slabs along its long sides, outside the box."""
    if pal is CEMENT:                                                                                                # poured slabs with a joint every five metres, a crack here and there
        w.fill(x0, G, z0, x1, G, z1, 'light_gray_concrete'); long_ = x1 - x0 > z1 - z0
        for t in range(x0 if long_ else z0, (x1 if long_ else z1) + 1, 5): w.fill(*((t, G, z0, t, G, z1) if long_ else (x0, G, t, x1, G, t)), 'smooth_stone')
        for _ in range((x1 - x0 + z1 - z0) // 12): x, z = int(w.rng.integers(x0, x1 + 1)), int(w.rng.integers(z0, z1 + 1)); w.set(x, G, z, ('andesite', 'polished_andesite', 'cracked_stone_bricks')[int(w.rng.integers(3))])
    else: patch(w, x0, z0, x1, z1, pal, seed=seed)
    w.clear(x0, G + 1, z0, x1, G + 3, z1)
    if kerb:
        long_x = x1 - x0 > z1 - z0
        for a in ((x0, z0 - 1, x1, z0 - 1), (x0, z1 + 1, x1, z1 + 1)) if long_x else ((x0 - 1, z0, x0 - 1, z1), (x1 + 1, z0, x1 + 1, z1)):
            for x in range(a[0], a[2] + 1):
                for z in range(a[1], a[3] + 1):
                    if w.name(x, G, z) == 'grass_block': w.set(x, G, z, 'smooth_stone'); w.set(x, G + 1, z, 'smooth_quartz_slab')


def path(w, points, width=2, pal=SHELL):
    """Garden path of crushed shell, edges a little loose."""
    for (a, b), (c, d) in zip(points, points[1:]):
        n = max(abs(c - a), abs(d - b)) or 1
        for i in range(n + 1):
            x, z = round(a + (c - a) * i / n), round(b + (d - b) * i / n)
            for u in range(width):
                for v in range(width):
                    if w.name(x + u, G, z + v) in ('grass_block', 'dirt', 'coarse_dirt', 'podzol') and w.is_air(x + u, G + 1, z + v): w.set(x + u, G, z + v, pal[int((A._h(np.array(x + u), np.array(z + v), np.array(1), 3)) * len(pal)) % len(pal)])


def lamp(w, x, z, h=4, twin=None, y=G):
    """Street lamp: slim iron post with one globe, or two (twin = 'x' | 'z', the way the arm runs)."""
    w.set(x, y + 1, z, 'andesite_wall'); w.fill(x, y + 2, z, x, y + h, z, 'warped_fence')
    if twin:
        pc.put(w, x + .5, y + h + 1, z + .5, 'lamp_twin', 0 if twin == 'x' else 90)
        for s in (-1, 1): light(w, x + (s if twin == 'x' else 0), y + h + 1, z + (s if twin == 'z' else 0), 15)
    else: pc.put(w, x + .5, y + h + 1, z + .5, 'lamp_one'); w.set(x, y + h + 1, z, S('light', level=15))


def wires(w, points, h=8):
    """Power line: wooden poles with a cross arm, two sagging wires in few pieces."""
    for x, z in points: w.fill(x, G + 1, z, x, G + h, z, 'spruce_fence'); w.set(x, G + h + 1, z, 'white_candle')
    for (a, b), (c, d) in zip(points, points[1:]):
        for o in (0, .9):
            y = G + h + 1.2 - o; P = [(a + .5 + (c - a) * t, y - 4 * .9 * t * (1 - t), b + .5 + (d - b) * t) for t in (0, .22, .5, .78, 1)]; [A.slat(w, p, q, 'black_concrete', .04, .04, 2.4) for p, q in zip(P, P[1:])]


def string(w, p, q):
    """Bulbs on a wire between two points at the same height."""
    d = math.dist(p, q); n = max(1, round(d / 3)); yaw = math.degrees(math.atan2(q[2] - p[2], q[0] - p[0]))
    for i in range(n):
        t = (i + .5) / n; x, y, z = (a + (b - a) * t for a, b in zip(p, q)); k = d / n / 3
        w.prop(x, y - .42, z, 'bulb_string', (k, 1, 1), yaw, extra='{view_range:1.2f,Tags:["mac_bulbs"]}'); light(w, math.floor(x), math.floor(y - 1), math.floor(z), 12)


def palm(w, x, z, size=1.0, white=True):
    flora.royal_palm(w, x, G, z, size)
    v = w.view(x, G + 3, z, x, G + 24, z); v[w.names_mask(v, 'acacia_wood')] = S('stone'); v[w.names_mask(v, 'pale_oak_wood')] = S('smooth_stone')                    # a royal palm is a grey column
    if white: w.fill(x, G + 1, z, x, G + 2, z, 'smooth_quartz'); [w.set(x + a, G + 1, z + b, AIR) for a, b in VEC.values() if w.name(x + a, G + 1, z + b).endswith('wood')]


FX0, FX1, FZ0, FZ1 = -343, -190, -126, 36                                            # the electric fence


def fence(w):
    """Iron mesh between stone posts, a live wire on top, swallows that did not know."""
    def seg(x, z, i, along):
        post = i % 5 == 0
        if post: w.set(x, G + 1, z, 'polished_andesite'); w.fill(x, G + 2, z, x, G + 5, z, 'andesite_wall'); w.set(x, G + 6, z, S('lightning_rod', facing='up'))
        else: w.fill(x, G + 1, z, x, G + 4, z, 'iron_bars'); w.set(x, G + 5, z, S('iron_chain', axis=along))
        w.set(x, G, z, 'smooth_stone')
    for i, x in enumerate(range(FX0, FX1 + 1)):
        for z in (FZ0, FZ1):
            if not (z == FZ1 and -221 <= x <= -215) and not (z == FZ1 and -291 <= x <= -289): seg(x, z, i, 'x')
    for i, z in enumerate(range(FZ0, FZ1 + 1)):
        for x in (FX0, FX1):
            if not (x == FX1 and -34 <= z <= -26): seg(x, z, i, 'z')
    r = w.rng
    for x, z, n in ((-190, -44, 3), (-190, -16, 4), (-201, 36, 3), (-233, 36, 3), (-262, 36, 3), (-300, 36, 2), (-190, -80, 2), (-343, -60, 2), (-250, -126, 2)):
        for _ in range(n):
            a = r.uniform(-7, 7); u, v = (x + .5, z + a) if x in (FX0, FX1) else (x + a, z + .5); s = 1 if x == FX0 or z == FZ0 else -1; o = r.uniform(.5, 1.6) * s
            put(w, u + (o if x in (FX0, FX1) else 0), G + 1, v + (0 if x in (FX0, FX1) else o), 'swallow', float(r.uniform(-180, 180)))
        a = int(r.integers(-6, 6)); u, v = (x + .5, z + a + .5) if x in (FX0, FX1) else (x + a + .5, z + .5); put(w, u, G + 5.55, v, 'swallow', float(r.uniform(-180, 180)))
        w.emit(u, G + 5.7, v, 'electric_spark', (.3, .05, .3), .02, 2, 47, 40)


def gate(w):
    """East gate, seen from the station: two stone piers with globes, board, guard box, barrier up."""
    x = FX1
    for z in (-35, -25):
        w.fill(x - 1, G + 1, z - 1 if z < -30 else z, x, G + 7, z if z < -30 else z + 1, 'smooth_quartz'); w.fill(x - 1, G + 1, z - 1 if z < -30 else z, x, G + 1, z if z < -30 else z + 1, 'polished_andesite'); w.fill(x - 1, G + 8, z - 1 if z < -30 else z, x, G + 8, z if z < -30 else z + 1, 'smooth_quartz_slab')
        for s, f in ((x + 1, 'west'), (x - 2, 'east')): w.fill(s, G + 7, z - 1 if z < -30 else z, s, G + 7, z if z < -30 else z + 1, S('smooth_quartz_stairs', facing=f, half='top'))
        pc.put(w, x, G + 8.5, z if z < -30 else z + 1, 'lamp_twin', 90); light(w, x, G + 9, z, 15); light(w, x - 1, G + 9, z + (-1 if z < -30 else 1), 15)
    # iron arch with the name board
    for i, z in enumerate(range(-34, -25)):
        h = G + 7 + round(1.6 * math.sin(math.pi * (i + 1) / 10)); w.set(x, h, z, S('iron_bars')); w.set(x, h - 1, z, S('iron_bars'))
    w.fill(x, G + 6, -33, x, G + 7, -27, WHITE); w.fill(x, G + 8, -33, x, G + 8, -27, 'mangrove_slab'); w.fill(x, G + 5, -33, x, G + 5, -27, S('mangrove_slab', type='top'))
    for f, dx in (('east', 1), ('west', -1)):
        yaw = -90 if f == 'east' else 90; w.text(x + .5 + dx * .53, G + 6.55, -29.5, '香 蕉 公 司', 3.4, yaw, color='#7a1f1c', extra='{view_range:2f,Tags:["mac_board"]}'); w.text(x + .5 + dx * .53, G + 6.12, -29.5, 'C . B . M .' if dx > 0 else '出门请交还公司的影子', 1.3, yaw, color='#4a5a4a', extra='{view_range:1.2f,Tags:["mac_board"]}')
    light(w, x + 1, G + 7, -30, 13); light(w, x - 1, G + 7, -30, 13); light(w, x + 1, G + 4, -30, 10)
    for z in (-34, -26): w.fill(x - 4, G + 1, z, x - 1, G + 4, z, 'iron_bars'); w.fill(x - 4, G + 5, z, x - 1, G + 5, z, S('iron_chain', axis='x'))
    # guard box, north side inside; barrier pole lifted
    c = w.frame(x - 8, G, -37); c.fill(-2, 0, -2, 2, 0, 2, 'smooth_stone'); c.walls(-2, 1, -2, 2, 3, 2, WHITE); c.walls(-2, 1, -2, 2, 1, 2, 'green_terracotta'); c.clear(-1, 1, -1, 1, 3, 1)
    for a in (-2, 2):
        for b in (-2, 2): c.fill(a, 1, b, a, 3, b, 'stripped_pale_oak_log')
    c.fill(-1, 2, 2, 1, 3, 2, 'light_gray_stained_glass_pane'); c.fill(2, 2, -1, 2, 3, 0, 'light_gray_stained_glass_pane'); c.set(2, 1, 1, AIR); c.door(2, 1, 1, 'west', 'pale_oak', open=False); c.set(2, 3, 1, 'light_gray_stained_glass_pane')
    c.fill(-2, 4, -2, 2, 4, 2, WHITE); A.roof(c, [(-3, -3, 3, 3)], 5, ['mangrove'] * 8, .5, ridge=None); c.set(0, 3, 0, S('end_rod', facing='down'))
    c.set(-1, 1, -1, 'spruce_planks'); put(c, -.5, 2, -.5, 'telephone', 30); F.shelf(c, 0, 2, -1, 'south', ['clock', 'paper', 'glass_bottle'], 'spruce'); c.set(-1, 1, 1, S('spruce_stairs', facing='west')); flat(c, -.3, 2, -.3, 'writable_book', .4, 20)
    F.shelf(c, -1, 2, 0, 'east', ['lantern', None, 'iron_sword'], 'spruce'); who(c, 1.1, 1, .7, 'soldier', -90 + 180 + 180); c.frame_item(1, 2, -1, 'south', '{id:"minecraft:clock",count:1}')
    c.sign(3, 2, 2, ['工人走南门', '绅士走这里', '燕子请绕行'], facing='east', wood='pale_oak') if c.name(2, 2, 2).startswith('stripped') else None
    w.sign(x + 1, G + 2, -36, ['有电', '摸过的人', '都没有意见'], facing='east', wood='pale_oak', color='red'); w.sign(x + 1, G + 2, -24, ['草坪是蓝的', '孔雀是真的', '请勿喂公司'], facing='east', wood='pale_oak')
    pass


def ground(w):
    """The clipped blue lawn, weeds and litter only where nobody looks, growing wild towards the west."""
    w.clear(FX0, G + 1, FZ0, FX1, G + 4, FZ1); X, Z = np.meshgrid(np.arange(FX0, FX1 + 1), np.arange(FZ0, FZ1 + 1)); w.fill(FX0, G, FZ0, FX1, G, FZ1, 'grass_block'); w.fill(FX0, G - 2, FZ0, FX1, G - 1, FZ1, 'dirt')
    r = w.rng; wild = np.clip((-306 - X) / 14, 0, 1); n = A.noise(X, 0 * X, Z, 5, 21); u = r.random(X.shape)
    bare = (wild > .2) & (n > .72); w.paint(X[bare], np.full(bare.sum(), G), Z[bare], {'coarse_dirt': 3, 'rooted_dirt': 1, 'mud': 1})
    pl = ~bare & (u < .004 + wild * .55 * (n < .62)); w.paint(X[pl], np.full(pl.sum(), G + 1), Z[pl], lambda a, b, c: np.array([S('short_grass'), S('fern'), S('azure_bluet'), S('bush')])[np.minimum(3, (r.random(a.size) * np.where(a < -306, 2.6, 3.2)).astype(int))])
    w.height[FZ0 + 512:FZ1 + 513, FX0 + 512:FX1 + 513] = G


def roads(w):
    way(w, -252, -33, FX1, -27); way(w, FX1 + 1, -33, X1, -27, CEMENT, False)                   # Gate Avenue
    way(w, -234, -90, -230, 7); way(w, -300, -95, -196, -91); way(w, -300, 3, -196, 7)                                                       # Water Tower Street, White House Street, South Street
    way(w, -306, -120, -302, 30, ['light_gray_concrete', 'cracked_stone_bricks', 'andesite', 'gravel', 'coarse_dirt', 'tuff'], False)                      # the last street
    for x in range(-306, -301):
        for z in range(-120, 31):
            if w.rng.random() < .10: w.set(x, G, z, 'grass_block'); w.set(x, G + 1, z, 'short_grass')
    for z in (-95, 3): patch(w, -307, z, -300, z + 4, ['light_gray_concrete', 'andesite', 'gravel', 'andesite'])
    # roundabout with a white fountain lit from below
    cx, cz = -232, -30; Xs, Zs = np.meshgrid(np.arange(-11, 12), np.arange(-11, 12)); d = np.hypot(Xs, Zs)
    q = (d < 10.6) & (d > 6.4); w.paint(Xs[q] + cx, np.full(q.sum(), G), Zs[q] + cz, {'light_gray_concrete': 5, 'smooth_stone': 3, 'andesite': 1}); w.paint(Xs[d < 10.6] + cx, np.full((d < 10.6).sum(), G + 1), Zs[d < 10.6] + cz, AIR)
    q = (d <= 6.4); w.paint(Xs[q] + cx, np.full(q.sum(), G), Zs[q] + cz, 'grass_block'); q = (d <= 6.4) & (d > 5.5); w.paint(Xs[q] + cx, np.full(q.sum(), G), Zs[q] + cz, 'smooth_stone'); w.paint(Xs[q] + cx, np.full(q.sum(), G + 1), Zs[q] + cz, 'smooth_quartz_slab')
    q = (d >= 10.6) & (d < 11.4) & (np.abs(Xs) > 4) & (np.abs(Zs) > 4); w.paint(Xs[q] + cx, np.full(q.sum(), G), Zs[q] + cz, 'smooth_stone', only=('grass_block',)); w.paint(Xs[q] + cx, np.full(q.sum(), G + 1), Zs[q] + cz, 'smooth_quartz_slab')
    A.fountain(w.frame(cx, G, cz), 4, 'white')
    for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, 2), (2, -2), (-2, -2)): w.set(cx + a, G - 1, cz + b, 'sea_lantern')
    for a in range(8):
        x, z = round(cx + 5 * math.cos(a * math.pi / 4 + .4)), round(cz + 5 * math.sin(a * math.pi / 4 + .4)); w.name(x, G, z) == 'grass_block' and w.set(x, G + 1, z, ('red_tulip', 'white_tulip')[a % 2])
    w.emit(cx + .5, G + 6.4, cz + .5, 'splash', (.3, .1, .3), .1, 6, 3, 40); w.emit(cx + .5, G + 4.2, cz + .5, 'falling_water', (.9, .1, .9), 0, 2, 4, 32)


def avenue(w):
    """Royal palms with white feet, twin lamps, beds of red cannas between them."""
    for i, x in enumerate((-197, -207, -217, -247, -257)):
        for z in (-37, -23): (x, z) != (-197, -37) and palm(w, x, z, 1 + .06 * ((i * 7 + z) % 3 - 1))                 # the guard box stands there
    for x in (-202, -212, -222, -243, -252):
        for z in (-35, -25): lamp(w, x, z, 4, 'x')
    for x in (-200, -205, -210, -215, -220):
        for z in (-37, -23): flora.shrub(w, x, G, z, 'rose' if (x // 5) % 2 else 'jasmine')
    for x in (-206, -216, -246, -256):
        for z, f in ((-35, 'south'), (-25, 'north')):
            for i in range(2): w.set(x + i, G + 1, z, S('pale_oak_stairs', facing=OPP[f]))
    for z in (-86, -76, -66, -56, -46, -14, -6): palm(w, -237 if z % 4 else -227, z, .92 + .05 * (z % 3))
    for z in (-82, -62, -48, -10, 0):
        for x in (-236, -228): (x == -236) == (z % 4 == 2) and lamp(w, x, z)
    for x in (-296, -276, -254, -240, -222, -208): lamp(w, x, -97); lamp(w, x + 7, -89) if x not in (-240,) else None
    for x in (-291, -268, -246, -221, -203): lamp(w, x, 1 if x % 2 else 9)
    for x, z in ((-303, -96), (-303, -52), (-303, 9)): w.set(x - 4, G + 1, z, 'andesite_wall'); w.fill(x - 4, G + 2, z, x - 4, G + 4, z, 'warped_fence')         # lamps of the last street: dead
    for x in (-268, -244, -220):
        for z in (-98, ): palm(w, x, z - 1, .9)


# ================================================================== furniture of the company: light, few parts
_WD = {'dark_oak': 'dark', 'spruce': 'red', 'oak': 'oak', 'pale_oak': 'white'}


def desk(f, x, y, z, face='south', wood='dark_oak', items=('oil_lamp',), w=3):
    """Writing desk of three cells (one prop over real boards to bump into)."""
    q = F._f(f, x, y, z, face); [q.set(i, 0, 0, S('dark_oak_trapdoor' if wood != 'pale_oak' else 'pale_oak_trapdoor', half='top', facing='north')) for i in (-1, 0, 1)]; pc.put(q, .5, .0, .5, 'desk_' + _WD[wood])
    for k, it in enumerate(items): put(q, -.55 if k < 1 else 1.55, 1.04, .4, it)
    if 'oil_lamp' in items: light(q, -1, 1, 0, 11)


def sofa(f, x, y, z, face='south', w=3, color='green', wood=None): pc.put(F._f(f, x, y, z, face), .5, 0, .5, 'sofa_' + color)


def side_table(f, x, y, z, face='south', wood='dark_oak', kind='drawer', thing=None):
    q = F._f(f, x, y, z, face); pc.put(q, .5, 0, .5, 'bedside_' + _WD[wood])
    if thing: put(q, .5, .94, .45, thing)
    if thing in ('oil_lamp', 'candlestick'): light(q, 0, 1, 0, 10)


def basin(f, x, y, z, face='south'): pc.put(F._f(f, x, y, z, face), .5, 0, .5, 'wash_basin')


def filing_cabinet(f, x, y, z, face='south', h=2, color=None): f.fill(x, y, z, x, y + 1, z, 'barrier'); pc.put(F._f(f, x, y, z, face), .5, 0, .5, 'file_cabinet')


def safe(f, x, y, z, face='south'): f.set(x, y, z, 'barrier'); pc.put(F._f(f, x, y, z, face), .5, 0, .5, 'iron_safe')


def plant(f, x, y, z, kind='fern', s=1.9):
    if kind == 'palm': pc.put(f, x + .5, y, z + .5, 'palm_pot', (x * 47 + z * 31) % 360)
    else: F.plant(f, x, y, z, kind, s)


def chair(f, x, y, z, face='south', kind='ladder', wood='dark_oak', seat=None, yaw=0):
    if kind == 'arm': pc.put(F._f(f, x, y, z, face), .5, 0, .5, 'armchair_' + (seat or 'red'), yaw)
    else: F.chair(f, x, y, z, face, kind, wood, seat, yaw)


def mat(f, x0, z0, x1, z1, a='red', b='white', c=None, kind=None):
    """Woven rug over the cells x0..x1, z0..z1 (may be fractions of cells): border a, line b, field c."""
    DC.rug(f, x0, z0, x1, z1, a, b, c or a, kind)


def drape(f, x, z, face, w=2, h=3, color='white', tie='yellow'):
    """Two gathered curtains and a pelmet in front of a window; (x, z) = the cell before the window's middle (left middle for even widths)."""
    q = F._f(f, x, 0, z, face); a, b = F._w(w)[0] * 16 - 5, F._w(w)[-1] * 16 + 21; k = f'{color}_wool'; t = h * 16
    F._px(q, (a, 3, .2, a + 6, t - 3, 2.6, k), (b - 6, 3, .2, b, t - 3, 2.6, k), (a - 1, t - 5, 0, b + 1, t + 1, 3.4, k), (a - .4, 20, 0, a + 6.4, 22, 3.2, f'{tie}_wool'), (b - 6.4, 20, 0, b + .4, 22, 3.2, f'{tie}_wool'))


def counter(f, cells, top='smooth_quartz', front='pale_oak_trapdoor', face='south'):
    """Kitchen counter over cells [(x, z), ...]."""
    for x, z in cells: f.set(x, 0, z, top)
    if front:
        dx, dz = VEC[face]
        for x, z in cells:
            if f.is_air(x + dx, 0, z + dz): F._d(f, x + .5 + dx * .53, .08, z + .5 + dz * .53, front, (.9 if dx == 0 else .07, .8, .9 if dz == 0 else .07))


def stove(f, x, z, face='south', kind='white'):
    """Enamelled range, two cells wide (x and the next to its right)."""
    q = F._f(f, x, 0, z, face); [q.set(i, 0, 0, 'barrier') for i in (0, 1)]; pc.put(q, 1, 0, .45, 'stove_' + kind); light(q, 1, 1, 0, 9)


def sink2(f, x, z, face='south', kind='white'):
    """Porcelain sink with its draining board, two cells wide."""
    q = F._f(f, x, 0, z, face); [q.set(i, 0, 0, 'barrier') for i in (0, 1)]; pc.put(q, 1, 0, .5, 'sink_' + kind)


def dresser(f, x, z, face='south'):
    """Kitchen cabinet with a flour bin, two cells wide, 2.3 m high."""
    q = F._f(f, x, 0, z, face); [q.fill(i, 0, 0, i, 1, 0, 'barrier') for i in (0, 1)]; pc.put(q, 1, 0, .47, 'hoosier')


def range_(f, x, z, face='south', pipe=4, lit=True):
    """Iron cooking range with a stove pipe, a pot and a pan on it."""
    f.set(x, 0, z, S('smoker', facing=face, lit=lit)); dx, dz = VEC[OPP[face]]; F._d(f, x + .5 + dx * .3, 1, z + .5 + dz * .3, 'polished_blackstone', (.22, pipe - 1, .22), vr=.8); F.pot(f, x + .5 - dx * .12, 1, z + .5 - dz * .12, .42, True)


def sink(f, x, z, face='south'): f.set(x, 0, z, S('water_cauldron', level=2)); q = F._f(f, x, 1, z, face); F._px(q, (7.4, 0, 1, 8.6, 5, 2, 'gold_block'), (7.4, 4, 1.4, 8.6, 5, 6, 'gold_block'))


def cup(f, x, y, z, yaw=0): props_a.put(f, x, y, z, 'coffee_cup', yaw)


def pin(f, x, y, z, facing, item, rot=0): f.frame_item(x, y, z, facing, '{id:"minecraft:%s",count:1}' % item if '{' not in item else item, invisible=True, rot=rot)


def beddy(f, x, z, face='south', blanket='brown', wood='pale_oak'):
    F.bed_simple(f, x, 0, z, face, 'white', blanket, wood)


def tins(f, x, y, z, face, w=2, rows=1, wood='pale_oak', things=None, gap=1): F.shelf_row(f, x, y, z, face, w, rows, wood, things or TINS, .85, gap)


TINS = ('honey_bottle', 'bread', 'glass_bottle', 'flower_pot', 'apple', 'cocoa_beans', 'bowl', F.bottle(0xA03020), F.bottle(0xD8C060), 'white_candle')
BOOKS = ('book', 'writable_book', 'book', 'paper', 'enchanted_book', 'map', 'white_candle')
TOOLS = ('shears', 'iron_nugget', 'iron_ingot', 'string', 'compass', 'spyglass', 'clock', 'lead')
LABS = ('potion', F.bottle(0x3F8F4A), F.bottle(0x2E6FB0), F.bottle(0xD9C23A), 'glass_bottle', 'wheat_seeds', 'sugar_cane', 'bowl', 'slime_ball')
CLOTHES = ('leather_boots', 'white_wool', 'leather_chestplate', 'light_blue_wool', 'leather_helmet', 'red_wool')


def fanlight(f, x, z, H=4): F.fan(f, x, H - 1, z)


def fill_light(f, w, d, H=4, n=8):
    """Invisible light under the ceiling, a little every five cells, so that no corner is black."""
    for x in range(min(2, w // 2), w, 5):
        for z in range(min(2, d // 2), d, 5): light(f, x, H - 1, z, n)


def lot(w, x0, z0, x1, z1, kind='rose', hedge=True, side='s'):
    """Clipped hedge and beds round a house plot; the side of the street stays open."""
    if hedge:
        y = G
        for a, b, c, d in ((x0, z0, x0, z1), (x1, z0, x1, z1), (x0, z0 if side == 's' else z1, x1, z0 if side == 's' else z1)):
            for x in range(a, c + 1):
                for z in range(b, d + 1):
                    if w.name(x, y, z) == 'grass_block' and w.is_air(x, y + 1, z): w.set(x, y + 1, z, leaves('azalea' if (x * 3 + z) % 7 else 'flowering_azalea'))


def base_beds(w, x0, z0, x1, z1, kinds=('rose', 'fern', 'jasmine')):
    """Flowers at the foot of a house, in clumps with gaps."""
    n = 0
    for x in range(x0, x1 + 1, 3):
        for z in (z0, z1):
            n += 1
            if w.rng.random() < .7 and w.name(x, G, z) == 'grass_block' and w.is_air(x, G + 1, z): flora.shrub(w, x, G, z, kinds[n % len(kinds)], 1)


def under(c, *things):
    """Things kept under a house on posts: (x, z, name, yaw[, scale])."""
    for t in things: put(c, t[0], 1, t[1], *t[2:])


# ------------------------------------------------------------------ 1 Mr Herbert, butterflies and balloons
def herbert(w):
    c = w.frame(-298, G, -104)
    h = house(c, ['--ww--v--ww---ww-', '-AAAAAA#BBBBBBBB-', 'wAAAAAA#BBBBBBBBw', 'wAAAAAA#BBBBBBBBw', '-AAAAAAdBBBBBBBB-', '-AAAAAA#BBBBBBBB-', '-##d######o#####-', '-CCCCCCCCCCC#EEE-', 'wCCCCCCCCCCC#EEEw',
                  'wCCCCCCCCCCCdEEEw', '-CCCCCCCCCCC#EEE-', '-CCCCCCCCCCC#EEE-', '-ww--GG---ww--v--'],
              {'A': ('sky', boards('birch_planks', 'birch_planks', border='oak_planks')), 'B': ('lemon', tiled('sun')), 'C': ('cream', boards('oak_planks', 'oak_planks', border='spruce_planks')), 'E': ('tile', tiled('check'))},
              porch=[(-1, 2, 17, 4), (18, -7, 20, 4)], steps=[(5, 5, 'north', 2)], porch_posts='mangrove_fence', shut='warped', part='sage')
    f, W, D = h.rooms['A']; F.bed_net(f, 4, 0, 0, 'south', True, 'white', 'light_blue', 'pale_oak', 'prop'); side_table(f, 3, 0, 0, 'south', 'pale_oak', thing='oil_lamp'); F.wardrobe(f, 5, 0, 4, 'north', 'pale_oak', ('brown', 'white', 'yellow'))
    put(f, .6, 0, 4.4, 'trunk_stack', -90 + 180)
    mat(f, .4, 1.4, 2.6, 3.2, 'cyan', 'white', 'yellow'); f.pot(-1, 1, 1, 'fern'); f.pot(-1, 1, 2, 'red_tulip'); drape(f, 1, 0, 'south', 2, 3, 'white'); F.trunk(f, 4, 0, 3, 'south', items=items('leather_boots', 'map', 'spyglass', ('yellow_dye', 5)))
    put(f, 4.5, .9, 3.5, 'pith_helmet', 30); put(f, 5.2, .62, .6, 'butterfly_rest', 40); f.painting(0, 1, 3, 'east', 'macondo:flat_earth_orange'); put(f, 1.2, 0, 3.7, 'suitcase', 200); bulb(f, 2, 3, 2)
    # the butterfly cabinet: silk on the table, cases on the walls
    f, W, D = h.rooms['B']; F.table(f, 4, 0, 1, 'south', 4, 2, 'pale_oak'); bits(f, (40, 17, 14, 92, 18, 46, 'red_wool'), (52, 18, 13, 60, 18.7, 50, 'white_wool'), (72, 18, 13, 80, 18.7, 50, 'white_wool'), (44, 1, 46, 88, 17.6, 48, 'red_wool'), (52, 1, 46.4, 60, 17.8, 48.6, 'white_wool'), (72, 1, 46.4, 80, 17.8, 48.6, 'white_wool'), (36, 0, 47, 92, 1.4, 62, 'red_wool'), (50, .2, 47, 60, 1.9, 60, 'white_wool'), (70, .2, 47, 82, 1.9, 60, 'white_wool'))
    put(f, 3.6, 1.12, 1.9, 'balloon_model', 0, .5); F.scales(f, 5.3, 1.12, 1.4, .8); put(f, 5.9, 1.05, 2.3, 'banana_bunch', 20, .3); put(f, 6.4, 1.05, 1.5, 'magnifying_glass', -30, .32); cup(f, 2.6, 1.05, 2.5)
    for z in (0, 2): f.painting(0, 2, z + 1, 'east', 'macondo:butterflies_case')
    for x in (4, 6): f.painting(x + 1, 2, 4, 'north', 'macondo:butterflies_case')
    pass
    for x, z in ((0, 0), (7, 4), (7, 0)):
        f.set(x, 0, z, 'pale_oak_planks'); f.fill(x, 1, z, x, 2, z, AIR); F._d(f, x + .5, 1, z + .5, 'glass', (.94, 1.3, .94), vr=.8); F._d(f, x + .5, 2.28, z + .5, 'pale_oak_planks', (1, .08, 1))
        for y, a in ((1.25, 20), (1.65, 160), (1.95, 260)): put(f, x + .5, y, z + .5, 'butterfly_rest', a, .24)
        light(f, x, 1, z, 6)
    who(f, 6.5, 0, 3.4, 'mr_herbert', 100); f.pot(1, 1, -1, 'azure_bluet'); f.set(2, 1, -1, 'white_candle[candles=2,lit=true]'); f.pot(8, 1, 1, 'fern'); fanlight(f, 5, 2); bulb(f, 2, 3, 2); put(f, 1.2, 0, 3.9, 'telescope', 200, .8)
    # living room
    f, W, D = h.rooms['C']; mat(f, .3, 1, 4.2, 3.6, 'green', 'white', 'red'); sofa(f, 1, 0, 0, 'south', 3, 'green', 'pale_oak'); chair(f, 0, 0, 3, 'east', 'wicker', yaw=20); F.table_low(f, 1, 0, 2, 'south', 2, 'pale_oak'); put(f, 1.3, .58, 2.5, 'drinks_tray', 20); put(f, 2.5, .58, 2.4, 'book_stack', 0, .34)
    pc.wall(f, 1, 2.05, 0, 'south', 'pic_ship'); F.hat_stand(f, 4, 0, 0, 'pith_helmet')
    F.table(f, 8, 0, 2, 'south', 2, 2, 'pale_oak', 'cloth'); [chair(f, *q, 'bentwood') for q in ((7, 0, 2, 'east'), (10, 0, 3, 'west'), (8, 0, 4, 'north'))]; put(f, 9, 1.05, 3, 'bread_basket'); put(f, 8.4, 1.05, 3.5, 'plate_setting', 0, .36); put(f, 9.6, 1.05, 2.5, 'coffee_pot', 40); F.sideboard(f, 7, 0, 0, 'south', 'pale_oak', 3); put(f, 7.5, 1.08, .4, 'gramophone', 0, .5)
    f.pot(-1, 1, 1, 'oxeye_daisy'); f.set(-1, 1, 2, 'lantern'); f.pot(0, 1, 5, 'fern'); f.pot(9, 1, 5, 'azalea_bush'); f.set(10, 1, 5, 'lantern'); fanlight(f, 2, 2); bulb(f, 9, 3, 3); bulb(f, 5, 3, 2); plant(f, 0, 0, 4, 'fern'); hang(f, 5.5, 4, 1.5, 'banana_stem', 0, scale=.42)
    F.lamp(f, 5, 2, 3, 9)
    f, W, D = h.rooms['E']; sink2(f, 2, 1, 'west'); stove(f, 0, 0, 'south', 'green'); counter(f, [(2, 0)], face='west'); put(f, 2.5, 1, .5, 'coffee_pot', 40); pc.put(f, 1.6, 0, 4.5, 'net_dryer', 180, .82); f.set(2, 0, 3, 'smooth_quartz'); pc.put(f, 2.5, 1, 3.5, 'killing_jars', 90, .62); put(f, .5, 0, 3.4, 'fridge', -90, .74); f.set(0, 0, 4, 'barrel[facing=up]'); put(f, .5, 1, 4.5, 'mango_basket', 20, .5); bulb(f, 1, 3, 2); f.sign(2, 2, 4, ['左瓶：糖', '中瓶：盐', '右瓶：', '请勿品尝'], facing='north', wood='pale_oak'); put(f, 1.5, 1.32, .3, 'butterfly_rest', 60, .2)
    porch_set(c, [(0.8, 3.4), (12.5, 3.2)], F_=3); put(c, 19.5, 4, -3, 'wicker_rocking_chair', -90, .8); put(c, 19.4, 4, .4, 'telescope', -80, .85); hang(c, 19.5, 7.9, -5.4, 'bird_cage_tall'); c.set(19, 7, 2, S('lantern', hanging=True)); c.set(3, 7, 3, S('lantern', hanging=True)); c.set(9, 7, 3, S('lantern', hanging=True)); c.set(15, 7, 3, S('lantern', hanging=True))
    under(c, (2.5, -3, 'bicycle', 70), (8.5, -7, 'croquet', 20), (13, -4, 'suitcase', 0)); c.set(5, 1, -10, 'barrel'); c.set(6, 1, -10, S('barrel', facing='south')); c.sign(8, 5, 2, ['赫伯特先生', '收蝴蝶', '卖气球', '量香蕉'], facing='south', wood='pale_oak') if c.is_air(8, 5, 2) else None
    dress(h, ['photos_a', 'pegs', 'photos_b'], ['barometer', 'calendar', 'mirror_oval'])
    lot(w, -303, -120, -270, -98); base_beds(w, -299, -98, -286, -98)


def porch_set(c, spots, F_=3, yaw=0):
    """Small white tables with chairs on a verandah."""
    for i, (x, z) in enumerate(spots):
        pc.put(c, math.floor(x) + .5, F_ + 1, math.floor(z) + .5, 'tea_table'); X, Z = math.floor(x), math.floor(z)
        chair(c, X - 1, F_ + 1, Z, 'east', 'bentwood' if i % 2 else 'wicker', yaw=-15); chair(c, X + 1, F_ + 1, Z, 'west', 'bentwood', yaw=10)
        put(c, X + .5, F_ + 1.82, Z + .5, 'coffee_cup' if i % 2 else 'drinks_tray', 30 * i, None if i % 2 else .3)


def balloon(w, x=-274, z=-110, y=88):
    """The captive balloon over the lawn, lit from inside like a paper lantern: striped silk, wicker car, ropes down to four pegs."""
    R = 5.4
    def inside(a, b, c): t = np.clip((b - y) / R, -1.6, 1); r = np.where(b >= y, R * np.sqrt(np.maximum(0, 1 - ((b - y) / R) ** 2)), R * np.sqrt(np.maximum(0, 1 - ((y - b) / (R * 1.45)) ** 2)) ); return (a - x) ** 2 + (c - z) ** 2 <= r * r
    hollow = lambda a, b, c: (a - x) ** 2 + ((b - y) / np.where(b > y, 1, 1.4)) ** 2 + (c - z) ** 2 <= (R - 1.3) ** 2
    ys, zs, xs = np.mgrid[y - 8:y + 7, z - 7:z + 8, x - 7:x + 8]; m = inside(xs, ys, zs) & ~hollow(xs, ys, zs) & (ys > y - 7); a = ((np.degrees(np.arctan2(zs - z, xs - x)) + 360 + 11.25) // 22.5).astype(int)
    w.paint(xs[m], ys[m], zs[m], lambda X, Y, Z: np.where((a[m] % 2 == 0), S('red_wool'), S('ochre_froglight'))); top = m & (ys >= y + 5); w.paint(xs[top], ys[top], zs[top], 'yellow_wool'); band = m & (ys == y - 1); w.paint(xs[band], ys[band], zs[band], lambda X, Y, Z: np.where((X + Z) % 2 == 0, S('yellow_wool'), S('cyan_wool')))
    w.fill(x - 1, y - 7, z - 1, x + 1, y - 7, z + 1, AIR); w.walls(x - 1, y - 7, z - 1, x + 1, y - 7, z + 1, 'stripped_spruce_log[axis=x]'); by = y - 12
    w.fill(x - 1, by, z - 1, x + 1, by, z + 1, 'bamboo_mosaic'); w.walls(x - 1, by + 1, z - 1, x + 1, by + 1, z + 1, S('bamboo_mosaic_slab', type='bottom')); w.set(x, by + 1, z, 'lantern'); w.set(x, by + 5, z, S('light', level=15)); w.set(x, y - 6, z, S('light', level=15)); w.set(x, y - 2, z, S('light', level=15))
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): w.fill(x + a, by + 2, z + b, x + a, y - 8, z + b, 'iron_chain[axis=y]')
    for a, b in ((-7, -5), (6, -6), (-6, 6), (7, 5)):
        g = (x + a + .5, G + 1.4, z + b + .5); w.set(x + a, G + 1, z + b, 'spruce_fence'); d = w.block_display
        A.rope(w, (x + .5 + math.copysign(1, a), by + 1, z + .5 + math.copysign(1, b)), g, .2, 'brown_terracotta', .09, 2, 2.4)
    for a, b in ((-1.7, 0), (1.7, .4), (.3, 1.7), (0, -1.7)): F._d(w, x + .5 + a, by + .1, z + .5 + b, 'brown_wool', (.34, .5, .34))
    w.set(x - 3, G + 1, z + 7, 'spruce_fence'); w.sign(x - 2, G + 1, z + 8, ['系留气球', '升空一次', '十五分钱', '没有人坐'], rot=0, wood='pale_oak')
    for a, b in ((-1, 8), (0, 8)): w.set(x + a, G + 1, z + b, S('pale_oak_stairs', facing='north'))


# ------------------------------------------------------------------ 2 the hydrologist who moved the river
def hydrologist(w):
    c = w.frame(-266, G, -104)
    h = house(c, ['--ww---ww---ww---', '-AAAAAAAAA#BBBBB-', 'wAAAAAAAAA#BBBBBw', 'wAAAAAAAAA#BBBBBw', '-AAAAAAAAAdBBBBB-', '-AAAAAAAAA#BBBBB-', '-###o######d####-', '-EEEE#CCCCCCCCCC-', 'wEEEE#CCCCCCCCCCw', 'wEEEEdCCCCCCCCCCw', '-EEEE#CCCCCCCCCC-', '--ww----GG--ww---'],
              {'A': ('blue', boards('spruce_planks', 'spruce_planks', border='dark_oak_planks')), 'B': ('sea', boards('oak_planks', 'oak_planks')), 'C': ('sky', tiled('blue')), 'E': ('white', tiled('diamond'))},
              porch=[(-1, 2, 17, 4)], steps=[(8, 5, 'north', 2)], roof='blue', porch_posts='warped_fence', shut='mangrove', part='sky')
    f, W, D = h.rooms['A']; F.table(f, 4, 0, 2, 'south', 4, 2, 'spruce'); pc.put(f, 5, 1.05, 3, 'river_model', 0, 1.35)
    f.painting(7, 1, 4, 'north', 'macondo:map_of_macondo'); desk(f, 7, 0, 0, 'south', 'spruce', ('oil_lamp',)); chair(f, 7, 0, 1, 'north', 'bentwood'); pc.put(f, .6, 0, 4.3, 'theodolite', 150); tins(f, 4, 1, 0, 'south', 2, 2, 'spruce', ('water_bucket', 'paper', 'map', 'compass', F.bottle(0x3A78C0)))
    f.lectern(0, 0, 0, 'south', '河的新床', '水文师', ['河原来从镇东边过。\n公司需要它从墓地后面过。\n\n量了三个星期，挖了四个月，河没有提意见。', '白石头也搬走了，一颗颗编了号。\n镇上的人每天早上还是提着桶去老地方。\n\n他们说，习惯了。', '备注：我家的水龙头至今不出水。\n已写信给公司。\n公司回信说：河已经很近了。'])
    for x, z, k in ((1, 4, 'bucket'),): pass
    f.pot(1, 1, -1, 'lily_of_the_valley'); f.pot(6, 1, -1, 'fern'); f.set(7, 1, -1, 'lantern'); fanlight(f, 2, 2); bulb(f, 6, 3, 2); mat(f, .3, 1.2, 2.4, 3.4, 'blue', 'light_blue', 'white')
    f, W, D = h.rooms['B']; beddy(f, 0, 0, 'south', 'blue'); F.chest_of_drawers(f, 3, 0, 4, 'north', 'pale_oak', 2, True); F.trunk(f, 0, 0, 2, 'south', items=items('leather_boots', 'fishing_rod', 'glass_bottle'))
    side_table(f, 1, 0, 0, 'south', 'pale_oak', thing='oil_lamp'); put(f, 4.5, 0, .5, 'umbrella_closed', 0); drape(f, 2, 0, 'south', 2, 3, 'light_blue'); mat(f, 1.2, 1.4, 3.6, 3, 'light_blue', 'white', 'blue'); fanlight(f, 2, 2); f.pot(5, 1, 1, 'fern'); f.set(5, 1, 2, 'lantern'); pin(f, 0, 2, 2, 'east', 'tropical_fish'); pin(f, 0, 2, 3, 'east', 'cod')
    put(f, 3.5, 0, 2.6, 'umbrella', 20, .55); F.lamp(f, 1, 2, 3, 8)
    f, W, D = h.rooms['C']; sofa(f, 6, 0, 0, 'south', 3, 'light_blue', 'spruce'); mat(f, 4.6, 1, 8.6, 3, 'white', 'cyan', 'blue'); F.table_low(f, 6, 0, 2, 'south', 2, 'spruce'); put(f, 6.6, .58, 2.5, 'chess_board', 0, .34); chair(f, 9, 0, 1, 'west', 'wicker'); cup(f, 7.5, .58, 2.4)
    pc.wall(f, 6, 2.1, 0, 'south', 'pic_fishes'); F.bookcase(f, 1, 0, 0, 'south', 3, 3, 'spruce'); 
    for x, z in ((0, 3), (4, 3), (9, 3)): f.set(x, 0, z, 'cauldron' if x == 9 else S('water_cauldron', level=1 + x % 3)); f.emit(x + .5, 3.95, z + .5, 'dripping_water', (.05, 0, .05), 0, 1, 23, 14)
    fanlight(f, 6, 2); bulb(f, 2, 3, 2); f.pot(10, 1, 1, 'blue_orchid'); f.set(10, 1, 2, 'lantern'); f.pot(6, 1, 4, 'fern'); f.pot(7, 1, 4, 'blue_orchid'); F.hat_stand(f, 0, 0, 2, 'hat_panama')
    f, W, D = h.rooms['E']; sink2(f, 0, 1, 'east'); stove(f, 1, 0, 'south', 'blue'); pc.put(f, .5, 0, 3.4, 'water_cooler', 180 - 45); f.set(3, 0, 3, S('water_cauldron', level=3)); f.set(2, 0, 3, S('water_cauldron', level=2)); f.barrel(0, 0, 2, 'up'); put(f, .5, 1, 2.5, 'chamberpot', 40)
    for x, z, a in ((1.3, 1.6, 0), (1.8, 2.2, 60)): F._d(f, x, 0, z, 'cauldron', (.34, .34, .34), a); F._d(f, x, .24, z, 'light_blue_stained_glass', (.26, .02, .26), a)
    bulb(f, 2, 3, 2); hang(f, 1.5, 4, 2.5, 'fish_string', 0, scale=.6); f.set(2, 1, 4, 'white_candle[candles=2,lit=true]')
    f.sign(3, 2, 3, ['龙头没水', '请去河边', '河在三公里外', '（新的）'], facing='west', wood='pale_oak')
    porch_set(c, [(3.5, 3.3), (13.5, 3.3)]); [c.set(x, 7, 3, S('lantern', hanging=True)) for x in (1, 9, 15)]; under(c, (3, -4, 'bicycle', 95), (12, -6, 'tyre_stack', 0)); c.set(13, 1, -8, 'barrel'); c.set(14, 1, -8, S('barrel', facing='west')); c.set(8, 1, -6, 'white_wool')
    dress(h, ['fish_trophy', 'photos_b', 'pegs', 'plates'], ['barometer', 'mirror_oval', 'calendar'])
    # a little canal of his own round the garden, with a sluice
    for x in range(-268, -246): w.set(x, G, -99, 'water'); w.set(x, G - 1, -99, 'light_blue_concrete'); 
    for x in (-258, -257): w.set(x, G, -99, 'spruce_slab[type=top,waterlogged=true]')
    w.set(-269, G, -99, 'smooth_stone'); w.set(-246, G, -99, 'smooth_stone'); w.fill(-263, G, -100, -263, G + 1, -100, 'smooth_quartz'); w.set(-263, G + 1, -99, 'iron_trapdoor[half=bottom,open=true,facing=west]')
    for x in range(-268, -246, 3): w.set(x, G + 1, -99, 'lily_pad') if x % 2 else None
    lot(w, -271, -120, -245, -100)


# ------------------------------------------------------------------ 3 the engineer, who wants everything to run on time
def engineer(w):
    c = w.frame(-240, G, -104)
    h = house(c, ['---ww-----ww---ww--', '-AAAAAA#BBBBB#EEEE-', 'wAAAAAA#BBBBB#EEEEw', 'wAAAAAAdBBBBBdEEEEw', '-AAAAAA#BBBBB#EEEE-', '-AAAAAA#BBBBB#EEEE-', '-####d####d#######-', '-CCCCCCCCC#LLLLLLL-', 'wCCCCCCCCC#LLLLLLLw', 'wCCCCCCCCCoLLLLLLLw', '-CCCCCCCCC#LLLLLLL-', '-CCCCCCCCC#LLLLLLL-', '--ww---GG---ww--v--'],
              {'A': ('sage', boards('oak_planks', 'oak_planks', border='dark_oak_planks')), 'B': ('rose', boards('birch_planks', 'birch_planks')), 'E': ('tile', tiled('check')), 'C': ('cream', boards('spruce_planks', 'spruce_planks', border='oak_planks')), 'L': ('grey', check('polished_andesite', 'smooth_stone', 'polished_blackstone'))},
              porch=[(-1, 2, 19, 4), (-4, -7, -2, 4)], steps=[(7, 5, 'north', 2)], roof='red', porch_posts='pale_oak_fence', shut='dark_oak', part='cream')
    # toy railway through the living room, plantation to port
    f, W, D = h.rooms['C']; loop = [(x, 1) for x in range(1, 8)] + [(7, 2), (7, 3)] + [(x, 4) for x in range(7, 0, -1)] + [(1, 3), (1, 2)]
    shape = {(1, 1): 'south_east', (7, 1): 'south_west', (7, 4): 'north_west', (1, 4): 'north_east'}
    for x, z in loop: f.set(x, 0, z, S('rail', shape=shape.get((x, z), 'north_south' if (x in (1, 7) and z in (2, 3)) else 'east_west')))
    f.entity(3.5, .06, 1.5, '{id:"minecraft:minecart",DisplayState:{Name:"minecraft:yellow_wool"},DisplayOffset:6,NoGravity:1b,Invulnerable:1b,Tags:["mac_cart"]}', 90); f.entity(4.9, .06, 1.5, '{id:"minecraft:furnace_minecart",NoGravity:1b,Invulnerable:1b,Tags:["mac_cart"]}', 90)
    pc.put(f, 4.5, 0, 3, 'mini_town'); light(f, 4, 1, 2, 9); pc.put(f, 6.3, 0, .45, 'gauge_panel', 0, .42); put(f, 2.4, 0, .5, 'signal_lamp', 0)
    chair(f, 8, 0, 0, 'south', 'wicker', yaw=20); F.clock(f, 0, 0, 0, 'south', 'case'); F.clock(f, 4, 2, 0, 'south', 'wall'); F.clock(f, 6, 2, 0, 'south', 'cuckoo'); f.painting(2, 2, 0, 'south', 'macondo:timetable'); f.pot(-1, 1, 1, 'bamboo'); f.set(-1, 1, 2, 'lantern'); f.pot(1, 1, 5, 'fern'); f.pot(2, 1, 5, 'fern'); fanlight(f, 4, 3); bulb(f, 1, 3, 3); bulb(f, 7, 3, 2)
    put(f, 8.5, 0, 4.4, 'toy_bear_clock', 150, .55)
    f, W, D = h.rooms['L']; F.table(f, 3, 0, 1, 'south', 4, 2, 'oak'); flat(f, 3, 1.06, 2, 'map', 1.2, 0) ; flat(f, 4.4, 1.06, 2.2, 'paper', .7, 15); flat(f, 2.4, 1.07, 2.5, 'filled_map', .5, -12); put(f, 5.4, 1.05, 1.6, 'telephone', 30); put(f, 1.8, 1.05, 1.5, 'compass_box', 0, .32); chair(f, 3, 0, 3, 'north', 'bentwood')
    filing_cabinet(f, 6, 0, 0, 'south', 2, 'oak_planks'); tins(f, 1, 1, 0, 'south', 2, 2, 'oak', TOOLS); F.tool_rack(f, 4, 1, 4, 'north', 3); f.painting(0, 1, 1, 'east', 'macondo:ice_factory_poster'); pc.put(f, 6.4, 0, 3.6, 'engine_stand', -90, .7); bulb(f, 1, 3, 2); bulb(f, 5, 3, 2); f.pot(7, 1, 1, 'cactus'); f.set(7, 1, 2, 'lantern')
    f, W, D = h.rooms['A']; F.bed_brass(f, 1, 0, 0, 'south', 'white', 'green'); side_table(f, 0, 0, 0, 'south', thing='oil_lamp'); side_table(f, 3, 0, 0, 'south', thing=None); put(f, 3.5, .94, .5, 'toy_bear_clock', 0, .3); F.wardrobe(f, 1, 0, 4, 'north', 'dark_oak', ('gray', 'black', 'green')); mat(f, 1, 2.4, 4.4, 3.4, 'green', 'white', 'yellow'); f.pot(-1, 1, 1, 'fern'); f.set(-1, 1, 2, 'lantern'); bulb(f, 4, 3, 2); fanlight(f, 2, 2)
    chair(f, 5, 0, 1, 'west', 'bentwood'); put(f, 5.4, 0, 3.7, 'umbrella_closed', 40)
    f, W, D = h.rooms['B']; F.bed_child(f, 0, 0, 0, 'south', 'red'); F.bed_child(f, 4, 0, 0, 'south', 'light_blue', False); F.chest_of_drawers(f, 2, 0, 0, 'south', 'pale_oak', 1); put(f, 2.5, 1.1, .5, 'toy_ballerina', 0); mat(f, .8, 2, 4, 3.6, 'yellow', 'white', 'red'); put(f, 1.4, .04, 2.8, 'toy_monkey_drum', 30); pc.put(f, 3.3, .04, 3.2, 'car_orange', 120, .22); put(f, 2.4, 3.2, 2.5, 'aeroplane_toy', 30, .3)
    F.shelf(f, 0, 1, 4, 'north', ['red_wool', 'clock', 'blue_wool'], 'pale_oak'); F.shelf(f, 4, 1, 4, 'north', ['book', None, 'slime_ball'], 'pale_oak'); pin(f, 0, 2, 3, 'east', 'yellow_dye'); bulb(f, 2, 3, 2); fill_light(f, W, D, 4, 13); who(f, 2.3, 0, 4.3, 'child_boy', 170)
    f, W, D = h.rooms['E']; stove(f, 1, 0, 'south', 'black'); f.set(0, 0, 0, 'smooth_quartz'); f.set(3, 0, 0, 'smooth_quartz'); put(f, 3.5, 1, .5, 'cuckoo_clock', 0, .3); pc.put(f, .5, 1, .5, 'cream_pie'); sink2(f, 3, 1, 'west'); dresser(f, 1, 4, 'north'); pc.put(f, .5, 0, 4.5, 'fridge', 180); F.table_round(f, 1, 0, 2, 'pale_oak', 'white', 15); chair(f, 0, 0, 2, 'east', 'bentwood'); put(f, 1.5, .95, 2.5, 'plate_setting', 90, .34); put(f, 1.3, .95, 2.8, 'toy_bear_clock', 20, .16); bulb(f, 2, 3, 2); [F.clock(f, *q, k) for q, k in (((0, 2, 1, 'east'), 'wall'), ((0, 2, 3, 'east'), 'cuckoo'))]; f.sign(3, 2, 4, ['蛋：三分钟', '咖啡：四分钟', '谈话：', '不超过两分钟'], facing='north', wood='pale_oak')
    porch_set(c, [(2.5, 3.3), (13.5, 3.3)]); [c.set(x, 7, 3, S('lantern', hanging=True)) for x in (1, 6, 11, 17)]; c.set(-3, 7, -2, S('lantern', hanging=True)); F.hammock(c, -3, 4, -3, 'east', 'red', 3.6); put(c, -2.5, 4, 1.6, 'wicker_rocking_chair', 60)
    dress(h, ['photos_a', 'plates', 'pegs'], ['macondo:timetable/1', 'macondo:station_clock/1', 'calendar', 'barometer', 'mirror_oval', 'macondo:timetable/1'])
    under(c, (3, -5, 'toolbox', 30), (15, -5, 'tyre_stack', 0), (9, -3, 'croquet', 100)); c.set(17, 1, -9, 'barrel'); lot(w, -246, -120, -219, -98); base_beds(w, -240, -98, -222, -98)
    w.sign(-236, G + 1, -98, ['总工程师', '十一点整请敲门', '十一点零一分', '请明天再来'], rot=0, wood='pale_oak')


# ------------------------------------------------------------------ 4 the agronomist: laboratory with a greenhouse
def agronomist(w):
    c = w.frame(-215, G, -104)
    h = house(c, ['--ww--ww-----ww--', '-LLLLLLLLL#AAAAA-', '-LLLLLLLLL#AAAAAw', '-LLLLLLLLLdAAAAAw', '-LLLLLLLLL#AAAAA-', '-LLLLLLLLL#AAAAA-', '-###o#######d###-', '-CCCCCCCCCC#EEEE-', 'wCCCCCCCCCC#EEEEw', 'wCCCCCCCCCCdEEEEw', '-CCCCCCCCCC#EEEE-', '--GG---ww---vv---'],
              {'L': ('mint', tiled('check')), 'A': ('sage', boards('oak_planks', 'oak_planks')), 'C': ('linen', boards('spruce_planks', 'spruce_planks', border='oak_planks')), 'E': ('white', tiled('diamond'))},
              porch=[(-1, 2, 17, 4)], steps=[(2, 5, 'north', 2)], roof='green', porch_posts='warped_fence', shut='oak', F_=2, base='lattice', door='oak', part='sage')
    f, W, D = h.rooms['L']; F.table(f, 3, 0, 2, 'south', 5, 1, 'pale_oak'); pc.put(f, 2, 1.05, 2.5, 'microscope', 180); pc.put(f, 3.6, 1.05, 2.5, 'lab_glass', 0, .62); put(f, 5.3, 1.05, 2.4, 'banana_bunch', 0, .4); put(f, 5.4, 1.05, 2.8, 'magnifying_glass', 30, .24); chair(f, 2, 0, 1, 'south', 'stool')
    for x in range(0, 9): f.set(x, 0, 0, 'smooth_quartz' if x not in (2, 6) else S('water_cauldron', level=3))
    put(f, .6, 1, .5, 'retort_stand', 0, .62); put(f, 1.6, 1, .5, 'alembic', 0, .6); pc.put(f, 4, 1, .5, 'lab_glass', 0, .6); f.set(5, 1, 0, 'brewing_stand[has_bottle_0=true,has_bottle_2=true]'); f.pot(7, 1, 0, 'jungle_sapling'); f.pot(8, 1, 0, 'bamboo'); tins(f, 8, 2, 0, 'south', 1, 1, 'pale_oak', LABS); tins(f, 4, 2, 0, 'south', 2, 1, 'pale_oak', LABS); tins(f, 0, 2, 0, 'south', 1, 1, 'pale_oak', LABS)
    F.bookcase(f, 7, 0, 4, 'north', 3, 3, 'pale_oak'); f.painting(2, 1, 4, 'north', 'macondo:company_poster'); f.painting(0, 1, 4, 'north', 'macondo:anatomy_chart'); who(f, 4.6, 0, 3.6, 'gaston', 180, hat=False); bulb(f, 1, 3, 2); bulb(f, 4, 3, 2); bulb(f, 7, 3, 2)
    hang(f, 7.5, 4, 2.4, 'banana_stem', 0, scale=.5)
    f, W, D = h.rooms['A']; beddy(f, 0, 0, 'south', 'green'); side_table(f, 1, 0, 0, 'south', 'pale_oak', thing='oil_lamp'); F.trunk(f, 4, 0, 0, 'south', items=items('wheat_seeds', 'melon_seeds', 'leather_helmet')); desk(f, 3, 0, 4, 'north', 'oak'); chair(f, 3, 0, 3, 'south', 'bentwood'); f.pot(5, 1, 1, 'fern'); f.pot(5, 1, 2, 'oxeye_daisy'); mat(f, 1.4, 1.4, 3.8, 2.6, 'lime', 'white', 'green'); fanlight(f, 2, 2); [pin(f, x, 2, 4, 'north', k) for x, k in ((0, 'fern'), (1, 'oak_leaves'))]; put(f, .7, 0, 4.4, 'book_stack', 20); fill_light(f, W, D)
    f, W, D = h.rooms['C']; sofa(f, 6, 0, 0, 'south', 3, 'lime', 'oak'); F.table_low(f, 6, 0, 2, 'south', 2, 'oak'); put(f, 6.5, .58, 2.5, 'mango_basket'); put(f, 7.5, .58, 2.5, 'pineapple'); chair(f, 9, 0, 3, 'west', 'wicker', yaw=-20); mat(f, 4.8, .9, 9, 3, 'lime', 'white', 'yellow')
    F.table(f, 1, 0, 0, 'south', 2, 1, 'oak') ; [f.pot(x, 1, 0, k) for x, k in ((1, 'jungle_sapling'), (2, 'mangrove_propagule'))]; pin(f, 4, 2, 0, 'south', 'wheat'); plant(f, 0, 0, 3, 'palm'); plant(f, 9, 0, 0, 'palm'); f.pot(-1, 1, 1, 'red_tulip'); f.set(-1, 1, 2, 'lantern'); f.pot(6, 1, 4, 'fern'); f.pot(7, 1, 4, 'bamboo'); fanlight(f, 6, 2); bulb(f, 2, 3, 2); F.hat_stand(f, 4, 0, 0, 'hat_panama')
    pc.wall(f, 6, 2.05, 0, 'south', 'pic_fruit')
    f, W, D = h.rooms['E']; stove(f, 2, 0, 'south', 'green'); f.set(0, 0, 0, 'smooth_quartz'); f.set(1, 0, 0, 'smooth_quartz'); sink2(f, 3, 1, 'west', 'green'); F.table(f, 1, 0, 3, 'south', 2, 1, 'pale_oak'); [pc.put(f, x, 1.05, z, n, a, k) for x, z, n, a, k in ((.8, 3.4, 'aspic', 0, .5), (1.7, 3.5, 'cream_pie', 0, .5))]; put(f, 2.3, 1.05, 3.3, 'banana_bunch', 70, .26); put(f, .5, 1, .5, 'banana_bunch', 10); pc.put(f, 1.4, 1, .5, 'cream_pie', 60, .4); pc.put(f, 3.5, 0, 3.5, 'fridge', 90); f.sign(1, 2, 3, ['香蕉十二做', '第十三做：', '不做'], facing='north', wood='pale_oak') if not f.is_air(1, 2, 4) else None; bulb(f, 2, 3, 2); hang(f, .6, 4, 1.6, 'banana_stem', 0, scale=.4)
    # greenhouse at the east side
    g = c.frame(18, 0, -9); g.fill(0, 0, 0, 5, 0, 8, 'smooth_stone'); g.clear(0, 1, 0, 5, 6, 8)
    for z in range(0, 9):
        for x in range(0, 6):
            e = x in (0, 5) or z in (0, 8)
            if e: g.set(x, 1, z, 'smooth_quartz'); g.fill(x, 2, z, x, 3, z, 'pale_oak_fence' if x in (0, 5) and z in (0, 8) else 'light_gray_stained_glass_pane')
    for z in range(0, 9):
        for x, y in ((0, 4), (5, 4), (1, 5), (4, 5), (2, 6), (3, 6)): g.set(x, y, z, 'white_stained_glass' if z % 4 else 'smooth_quartz')
    for z in (0, 8): g.fill(1, 4, z, 4, 4, z, 'light_gray_stained_glass_pane'); g.fill(2, 5, z, 3, 5, z, 'light_gray_stained_glass_pane')
    g.clear(2, 1, 8, 3, 3, 8); g.door(2, 1, 8, 'north', 'pale_oak', 'left'); g.door(3, 1, 8, 'north', 'pale_oak', 'right', open=True); g.fill(2, 3, 8, 3, 3, 8, 'light_gray_stained_glass_pane')
    for x in (1, 4): g.fill(x, 0, 1, x, 0, 7, 'rooted_dirt')
    for i, z in enumerate(range(1, 8)):
        g.set(1, 1, z, ('jungle_sapling', 'azalea', 'big_dripleaf[facing=east]', 'fern', 'azalea', 'big_dripleaf[facing=east]', 'red_tulip')[i]); g.set(4, 1, z, ('big_dripleaf[facing=west]', 'blue_orchid', 'jungle_sapling', 'allium', 'big_dripleaf[facing=west]', 'fern', 'azalea')[i])
    g.set(2, 5, 4, S('end_rod', facing='down')); g.set(3, 4, 2, S('light', level=12)); g.set(3, 4, 6, S('light', level=12)); hang(g, 2.6, 5.9, 2.5, 'banana_stem', 0, scale=.5); g.fill(2, 0, 1, 3, 0, 7, 'gravel'); g.set(3, 1, 1, S('water_cauldron', level=2)); g.set(2, 1, 1, 'barrel')
    g.sign(4, 2, 9, ['温室', '香蕉请排队'], facing='south', wood='pale_oak')
    porch_set(c, [(8.5, 3.3)], 2); [c.set(x, 6, 3, S('lantern', hanging=True)) for x in (3, 9, 15)]
    dress(h, ['pegs', 'photos_a', 'plates'], ['macondo:anatomy_chart/3', 'calendar', 'mirror_oval', 'barometer'])
    # sample rows of bananas behind
    for i, x in enumerate(range(-214, -193, 4)): flora.banana(w, x, G, -122, 1 + (i % 3)); w.set(x + 1, G + 1, -120, 'pale_oak_fence'); w.set(x + 1, G + 2, -120, 'pale_oak_pressure_plate')
    lot(w, -219, -124, -192, -98, hedge=False)


# ------------------------------------------------------------------ 5 four bachelor clerks
def clerks(w):
    c = w.frame(-208, G, -81, 2)                                                       # front to the north
    h = house(c, ['--ww--ww-vv--ww-ww--', '-AAAAAA#WWWW#EEEEEE-', 'wAAAAAA#WWWW#EEEEEEw', 'wAAAAAA#WWWW#EEEEEEw', '-AAAAAA#WWWW#EEEEEE-', '-##d######d####d###-', '-CCCCCCCCCCC#KKKKKK-', 'wCCCCCCCCCCC#KKKKKKw', 'wCCCCCCCCCCCoKKKKKKw',
                  '-CCCCCCCCCCC#KKKKKK-', '-CCCCCCCCCCC#KKKKKK-', '-ww--GG---ww---ww---'],
              {'A': ('grey', boards('spruce_planks', 'spruce_planks')), 'E': ('blue', boards('spruce_planks', 'spruce_planks')), 'W': ('tile', tiled('check')), 'C': ('wine', boards('oak_planks', 'oak_planks', border='spruce_planks')), 'K': ('white', tiled('diamond'))},
              porch=[(-1, 2, 20, 4)], steps=[(5, 5, 'north', 2)], roof='red', porch_posts='mangrove_fence', shut='spruce', part='ochre')
    # first pair: the tidy one and the other one
    f, W, D = h.rooms['A']; beddy(f, 0, 0, 'south', 'gray', 'spruce'); beddy(f, 4, 0, 'south', 'red', 'spruce'); side_table(f, 5, 0, 0, 'south', 'spruce', thing=None); put(f, 5.4, .94, .5, 'drinks_tray', 10, .24); F.trunk(f, 0, 0, 2, 'south', items=items('leather_boots', 'paper', ('gold_nugget', 7)))
    bits(f, (66, 0, 34, 80, 3, 44, 'white_wool'), (70, 3, 36, 78, 5, 42, 'light_blue_wool'), (84, 0, 40, 92, 2, 52, 'brown_wool')); pc.put(f, 3.4, 0, 3.4, 'shoes_c', 30, .4); put(f, 5.4, 0, 3.4, 'suitcase', 200); put(f, 1.5, 0, 3.5, 'book_stack', 10); mat(f, 1.3, .8, 3.6, 2.4, 'gray', 'light_gray', False); bulb(f, 2, 3, 2); f.pot(-1, 1, 1, 'cactus'); f.set(-1, 1, 2, 'white_candle[candles=1,lit=true]')
    f, W, D = h.rooms['E']; beddy(f, 0, 0, 'south', 'blue', 'spruce'); beddy(f, 5, 0, 'south', 'green', 'spruce'); F.wardrobe(f, 1, 0, 3, 'north', 'spruce', ('white', 'gray', 'white')); desk(f, 3, 0, 0, 'south', 'spruce', ('oil_lamp',)); chair(f, 3, 0, 1, 'north', 'bentwood'); put(f, 4.3, 1.05, .4, 'daguerreotype_camera', 0, .2)
    mat(f, 1.6, 1.4, 4.2, 2.6, 'blue', 'white', 'light_blue'); bulb(f, 2, 3, 2); f.pot(6, 1, 1, 'fern'); f.set(6, 1, 2, 'lantern'); put(f, 5.4, 0, 3.3, 'accordion', 200, .4); pc.put(f, 3.6, 0, 3.6, 'rackets', 180, .42)
    f, W, D = h.rooms['W']; basin(f, 0, 0, 0, 'south'); basin(f, 2, 0, 0, 'south'); F.toilet(f, 3, 0, 1, 'west'); F.shower(f, 0, 0, 3, 'north', False); put(f, 3.4, 0, 3.4, 'chamberpot_stack', 200, .42); bulb(f, 1, 3, 2); bits(f, (30, 40, 8, 62, 41, 9, 'white_wool'), (34, 26, 8, 44, 40, 9, 'light_gray_wool'), (50, 30, 8, 58, 40, 9, 'pink_wool'))
    # common room: Friday's card game has not finished, it is Monday
    f, W, D = h.rooms['C']; mat(f, 1.2, .8, 5.6, 3.6, 'red', 'black', 'orange'); F.table(f, 3, 0, 1, 'south', 2, 2, 'dark_oak'); put(f, 4, 1.05, 2, 'playing_cards', 20, .34); put(f, 3.4, 1.05, 1.5, 'money_bundle', 40, .16); put(f, 4.6, 1.05, 2.5, 'drinks_tray', 200, .26); put(f, 4.6, 1.05, 1.5, 'lottery_tickets', 0, .18)
    for q, a in (((2, 0, 2, 'east'), 10), ((5, 0, 1, 'west'), -12), ((3, 0, 3, 'north'), 25), ((4, 0, 0, 'south'), 0)): chair(f, *q, 'bentwood', yaw=a)
    who(f, 2.6, .5, 2.5, 'townsman_b', -90, sit=True); sofa(f, 9, 0, 0, 'south', 3, 'brown', 'spruce'); F.table_low(f, 8, 0, 2, 'south', 2, 'spruce'); put(f, 8.6, .58, 2.5, 'dominoes', 20, .3); put(f, 9.6, .58, 2.5, 'coffee_pot', 60)
    f.set(0, 0, 0, 'spruce_planks'); put(f, .5, 1, .5, 'gramophone', 30, .62); f.click(.5, 1, .5, 'mac_gramophone', .8, .8); put(f, .6, 0, 4.4, 'banana_stem', 0, .5); put(f, 6.5, 0, .4, 'rifles_stack', 0, .3); F.cue_rack(f, 10, 0, 4, 'north'); hang(f, 7.5, 4, 3.5, 'bird_cage_small', 20)
    fanlight(f, 4, 2); bulb(f, 8, 3, 2); bulb(f, 1, 3, 3); f.pot(-1, 1, 1, 'dead_bush'); f.set(-1, 1, 2, 'lantern'); f.pot(0, 1, 5, 'fern')
    f, W, D = h.rooms['K']; sink2(f, 0, 0, 'south', 'dishes'); stove(f, 3, 0, 'south', 'black'); pc.put(f, 5.5, 0, .5, 'fridge', 0); put(f, 4.6, 1.05, 3.5, 'soup_tureen', 0, .4); pc.put(f, .6, 0, 4.2, 'beer_crate', 20); pc.put(f, 5.3, 0, 4.3, 'beer_crate', -30); pc.put(f, 5.4, .4, 4.3, 'beer_crate', -10, .6); tins(f, 0, 2, 0, 'south', 2, 1, 'spruce')
    F.table(f, 3, 0, 3, 'south', 3, 1, 'spruce'); F.bench(f, 3, 0, 4, 'north', 3); F.bench(f, 3, 0, 2, 'south', 3); pc.put(f, 2.7, 1.05, 3.5, 'ham_pineapple', 0, .36); put(f, 3.8, 1.05, 3.5, 'bread_basket', 20, .36); f.pot(6, 1, 1, 'red_mushroom'); bulb(f, 2, 3, 2); bulb(f, 4, 3, 3); f.sign(0, 2, 1, ['洗碗轮值', '周一到周日：', '新来的'], facing='east', wood='spruce')
    dress(h, ['pennants', 'pegs', 'macondo:carnival_queen/2', 'photos_a'], ['macondo:cinema_poster_a/3', 'calendar', 'macondo:cinema_poster_b/3', 'mirror_oval', 'macondo:company_poster/3'])
    porch_set(c, [(3.5, 3.3), (14.5, 3.3)]); [c.set(x, 7, 3, S('lantern', hanging=True)) for x in (1, 6, 12, 18)]; F.hammock(c, 9, 4, 3, 'south', 'white', 3.6)
    under(c, (4, -4, 'bicycle', 90), (4.8, -6, 'bicycle', 80), (14, -5, 'suitcase', 20), (9, -7, 'trunk_stack', 0)); c.set(16, 1, -8, 'barrel'); c.set(17, 1, -8, 'barrel')
    # their washing, one shirt each
    for x in (-224, -214): w.fill(x, G + 1, -66, x, G + 2, -66, 'pale_oak_fence')
    put(w, -221.5, G + .6, -65.5, 'sheets_line'); put(w, -218.5, G + .6, -65.5, 'sheets_line'); put(w, -215.7, G + .6, -65.5, 'sheets_line', 0, .9)
    base_beds(w, -226, -88, -209, -88)


# ------------------------------------------------------------------ 6 the school teacher
def teacher(w):
    c = w.frame(-312, G, 28, 3)                                                       # the last house of the last street, front to the east
    h = house(c, ['--ww---ww---ww---', '-AAAAA#KKKK#LLLL-', 'wAAAAA#KKKK#LLLLw', 'wAAAAA#KKKK#LLLLw', '-AAAAA#KKKK#LLLL-', '-##d####d####d##-', '-CCCCCCCCCC#PPPP-', 'wCCCCCCCCCC#PPPPw', 'wCCCCCCCCCCoPPPPw', '-CCCCCCCCCC#PPPP-', '-CCCCCCCCCC#PPPP-', '-ww--ww--ww-GG---'],
              {'A': ('rose', boards('birch_planks', 'birch_planks')), 'K': ('tile', tiled('check')), 'L': ('sage', boards('oak_planks', 'oak_planks')), 'C': ('lemon', boards('spruce_planks', 'spruce_planks', border='oak_planks')), 'P': ('sea', tiled('sun'))},
              porch=[(10, 2, 17, 3)], steps=[(12, 4, 'north', 2)], roof='grey', F_=1, base='solid', porch_posts='pale_oak_fence', shut='warped', part='cream', monitor=False)
    f, W, D = h.rooms['C']; F.blackboard(f, 5, 0, 0, 'south', 4, ('一根香蕉加一根香蕉', '＝两根公司的香蕉'))
    for x, z in ((1, 3), (4, 3), (7, 3)): F.school_desk(f, x, 0, z, 'north')
    desk(f, 1, 0, 0, 'south', 'oak', ()); put(f, .7, 1.05, .5, 'coffee_cup'); f.pot(-1, 1, 1, 'dandelion'); put(f, 1.8, 1.05, .4, 'book_stack', 10, .3); who(f, 8.4, 0, 1.4, 'townswoman_a', 60); who(f, 1.5, .55, 4.3, 'child_girl', 180, sit=True); who(f, 5.4, .55, 4.3, 'child_boy', 180, sit=True)
    F.shelf(f, 9, 1, 0, 'south', ['book', 'book', 'apple'], 'oak'); F.shelf(f, 9, 2, 0, 'south', ['book', None, 'book'], 'oak'); bulb(f, 2, 3, 2); bulb(f, 7, 3, 2); f.set(-1, 1, 2, 'lantern'); [f.pot(x, 1, 5, k) for x, k in ((0, 'fern'), (1, 'poppy'), (4, 'oxeye_daisy'), (5, 'fern'), (8, 'red_tulip'))]; f.set(9, 1, 5, 'lantern'); put(f, 9.5, 0, 4.5, 'banana_bunch', 30)
    for i, a in enumerate((.6, 2.4, 6.4, 8.2)): flat(f, a, .02, 2.4 + i % 2 * .3, 'paper', .3, i * 40)
    f, W, D = h.rooms['P']; F.bench(f, 0, 0, 0, 'south', 2, 'waiting', 'oak'); pc.wall(f, 3, 1.7, 1, 'west', 'pegs', .8); [pc.put(f, x, 0, 4.4, 'shoes_c', a, .3) for x, a in ((3, 0), (3.5, 60))]; plant(f, 0, 0, 4, 'fern'); f.pot(4, 1, 1, 'azure_bluet'); bulb(f, 1, 3, 2); F.globe(f, 3.5, 0, .5, .8); f.lectern(0, 0, 2, 'east', '识字课本（公司版）', '女教师', ['第一课：香蕉。\n这是香蕉。\n香蕉是公司的。', '第二课：河。\n这是河。\n河原来在那边。', '第三课：雨。\n雨也是公司的。\n下课。'])
    f, W, D = h.rooms['A']; F.bed_simple(f, 0, 0, 0, 'south', 'white', 'pink', 'pale_oak'); side_table(f, 1, 0, 0, 'south', 'pale_oak', thing='oil_lamp'); F.chest_of_drawers(f, 3, 0, 0, 'south', 'pale_oak', 2, False); drape(f, 1, 0, 'south', 2, 3, 'pink'); mat(f, 1.2, 1.4, 3.8, 3, 'pink', 'white', 'magenta'); put(f, 4.4, 0, 2.6, 'bentwood_chair', 90); put(f, .6, 0, 3.4, 'trunk_stack', 180); bulb(f, 2, 3, 2); f.pot(-1, 1, 1, 'pink_tulip'); f.set(-1, 1, 2, 'pink_candle[candles=2,lit=true]')
    f, W, D = h.rooms['K']; sink2(f, 1, 0); stove(f, 3, 1, 'west', 'blue'); dresser(f, 0, 2, 'east'); F.table_round(f, 3, 0, 3, 'pale_oak', 'pink'); put(f, 3.5, .95, 3.5, 'candy_animals_tray', 20, .4); chair(f, 2, 0, 3, 'east', 'bentwood', yaw=-20); f.barrel(0, 0, 0, 'up'); put(f, .5, 1, .5, 'bread_basket', 0, .4); bulb(f, 1, 3, 2); F._px(f, *[(3 + i * 5, 34, 63, 7 + i * 5, 39, 63.6, k) for i, k in enumerate(('yellow_wool', 'white_wool', 'red_wool'))])
    f, W, D = h.rooms['L']; F.bookcase(f, 0, 0, 1, 'east', 2, 3, 'oak'); chair(f, 2, 0, 0, 'south', 'arm', seat='red'); f.set(3, 0, 0, 'oak_planks'); put(f, 3.5, 1, .5, 'oil_lamp'); light(f, 3, 2, 0, 11); mat(f, 1.2, 1, 3.6, 2.8, 'green', 'white', 'red'); put(f, 2.6, .55, .6, 'book_stack', 0, .22); f.pot(4, 1, 1, 'fern'); f.pot(4, 1, 2, 'bamboo'); bulb(f, 2, 3, 2); put(f, 3.5, 0, 3.4, 'music_box', 180, .5)
    dress(h, ['photos_b', 'macondo:map_of_macondo/2', 'plates', 'pegs', 'photos_a'], ['calendar', 'mirror_oval', 'macondo:company_poster/3', 'barometer'])
    c.set(12, 5, 3, S('lantern', hanging=True)); c.set(16, 5, 3, S('lantern', hanging=True)); c.fill(14, 6, 1, 14, 6, 1, WHITE)
    # bell on a post, a swing, a hopscotch, in the yard to the north
    c.fill(19, 1, 3, 19, 4, 3, 'pale_oak_fence'); c.set(20, 4, 3, 'pale_oak_fence'); c.set(20, 3, 3, S('bell', attachment='ceiling', facing='north')); c.click(20.5, 3, 3.5, 'mac_schoolbell', .9, .9)
    for x in (19, 23): c.fill(x, 1, -6, x, 4, -6, 'pale_oak_fence')
    c.fill(19, 5, -6, 23, 5, -6, 'stripped_pale_oak_log[axis=x]')
    for x in (20, 22): c.fill(x, 2, -6, x, 4, -6, 'iron_chain[axis=y]'); c.set(x, 1, -6, S('pale_oak_slab', type='top'))
    for i in range(6): c.set(19 + i % 2, 0, -2 + i, 'white_concrete' if i % 3 else 'red_terracotta')
    c.sign(10, 1, 5, ['公司学校', '上午：算术', '下午：称香蕉'], rot=0, wood='pale_oak'); path(w, [(-308, 15), (-307, 15)]); base_beds(w, -324, 11, -312, 29)


# ------------------------------------------------------------------ 7 the doctor with one pill
def doctor(w):
    c = w.frame(-242, G, 16, 2)
    h = house(c, ['--ww---v---ww----', '-AAAAA#BBB#CCCCC-', 'wAAAAA#BBB#CCCCCw', 'wAAAAAdBBB#CCCCCw', '-AAAAA#BBB#CCCCC-', '-AAAAA#BBB#CCCCC-', '-##d########d###-', '-PPPPPPPP#LLLLLL-', 'wPPPPPPPP#LLLLLLw', 'wPPPPPPPPdLLLLLLw', '-PPPPPPPP#LLLLLL-', '-PPPPPPPP#LLLLLL-', '--ww--ww--GG--v--'],
              {'A': ('sky', boards('birch_planks', 'birch_planks')), 'B': ('tile', tiled('check')), 'C': ('cream', boards('oak_planks', 'oak_planks')), 'P': ('white', tiled('check')), 'L': ('rose', boards('spruce_planks', 'spruce_planks', border='oak_planks'))},
              porch=[(-1, 2, 17, 4), (-4, -6, -2, 4)], steps=[(10, 5, 'north', 2)], roof='green', porch_posts='pale_oak_fence', shut='warped', part='sea')
    f, W, D = h.rooms['P']; F.shop_shelves(f, 5, 0, 0, 'south', 5, 3, 'pale_oak', 'pharmacy', '一 药 治 百 病'); desk(f, 1, 0, 0, 'south', 'pale_oak', ()); pc.put(f, 1.5, 1.05, .5, 'pill_jar', 0); pc.put(f, .5, 1.05, .5, 'pill_jar', 20, .28); chair(f, 1, 0, 1, 'north', 'bentwood'); F.hospital_bed(f, 0, 0, 3, 'north', False)
    pc.put(f, 3.6, 0, 4.3, 'pill_jar', 0, .9); F.bench(f, 6, 0, 4, 'north', 2, 'waiting', 'pale_oak'); who(f, 2.4, 0, 2.6, 'townsman_a', 200, hat=False); f.lectern(3, 0, 1, 'south', '病历（全体）', '公司医生', ['病人：脚气。\n处方：蓝药片一粒。', '病人：疟疾。\n处方：蓝药片一粒。', '病人：断腿。\n处方：蓝药片一粒，\n放在腿上。', '病人：想家。\n处方：蓝药片两粒。', '病人：没有病。\n处方：蓝药片一粒，\n以防。'])
    f.pot(-1, 1, 1, 'fern'); f.set(-1, 1, 2, 'lantern'); bulb(f, 2, 3, 2); bulb(f, 5, 3, 2); f.pot(1, 1, 5, 'lily_of_the_valley'); f.click(1.5, 1.05, .5, 'mac_pill', .6, .7)
    f, W, D = h.rooms['L']; sofa(f, 2, 0, 0, 'south', 3, 'pink', 'dark_oak'); F.table_low(f, 2, 0, 2, 'south', 2, 'dark_oak'); put(f, 2.6, .58, 2.5, 'drinks_tray', 0, .34); mat(f, .6, 1, 4.6, 3.2, 'magenta', 'white', 'pink'); put(f, 5.4, 0, 1.4, 'wicker_rocking_chair', 90, .85); plant(f, 5, 0, 4, 'palm'); hang(f, 1.5, 4, 3.4, 'bird_cage_tall'); f.pot(6, 1, 1, 'pink_tulip'); f.set(6, 1, 2, 'lantern'); fanlight(f, 2, 2); bulb(f, 4, 3, 2); F.hat_stand(f, 4, 0, 4, 'hat_panama'); F.lamp(f, 3, 2, 3, 8)
    f, W, D = h.rooms['A']; F.bed_net(f, 0, 0, 0, 'south', True, 'white', 'pink', 'pale_oak', 'prop'); side_table(f, 2, 0, 0, 'south', 'pale_oak', thing='oil_lamp'); pc.put(f, 2.8, .94, .45, 'pill_jar', 0, .2); F.wardrobe(f, 1, 0, 4, 'north', 'pale_oak', ('white', 'white', 'white')); mat(f, 2, 1.6, 4.4, 3, 'light_blue', 'white', 'pink'); put(f, 4.4, 0, .6, 'trunk_stack', 0, .7); f.pot(-1, 1, 1, 'fern'); f.set(-1, 1, 2, 'white_candle[candles=3,lit=true]'); bulb(f, 3, 3, 2); fill_light(f, W, D)
    f, W, D = h.rooms['B']; F.bathtub(f, 0, 0, 0, 'south'); basin(f, 2, 0, 0, 'south'); F.toilet(f, 0, 0, 4, 'north'); F.shelf(f, 2, 1, 4, 'north', [F.bottle(0x2E6FB0)] * 3, 'pale_oak'); bits(f, (8, 0, 34, 40, .6, 54, 'light_blue_wool')); bulb(f, 1, 3, 2); put(f, 2.5, 0, 4.4, 'bedpan', 0)
    f, W, D = h.rooms['C']; F.table_round(f, 2, 0, 2, 'dark_oak', 'white', 22); put(f, 2.5, .96, 2.5, 'soup_tureen', 0, .42); [chair(f, *q, 'bentwood') for q in ((1, 0, 2, 'east'), (3, 0, 2, 'west'), (2, 0, 3, 'north'))]; mat(f, .8, .9, 3.9, 3.9, 'orange', 'white', False); sink2(f, 0, 0); stove(f, 2, 0, 'south', 'white'); pc.put(f, 4.5, 0, .5, 'fridge', 0); pc.put(f, .5, 0, 4.4, 'pill_jar', 0, .7); f.pot(5, 1, 1, 'fern'); f.pot(5, 1, 2, 'red_tulip'); bulb(f, 2, 3, 2); F.sideboard(f, 3, 0, 4, 'north', 'pale_oak', 3, False)
    dress(h, ['photos_b', 'plates', 'pegs', 'photos_a'], ['macondo:anatomy_chart/3', 'calendar', 'mirror_oval', 'barometer', 'macondo:anatomy_chart/3'])
    porch_set(c, [(3.5, 3.3), (15, 3.3)]); [c.set(x, 7, 3, S('lantern', hanging=True)) for x in (1, 7, 13)]; put(c, -2.4, 4, -2, 'wicker_rocking_chair', -90); hang(c, -2.5, 7.9, 1.5, 'bird_cage_small'); under(c, (3, -5, 'bicycle', 70), (12, -4, 'trunk_stack', 0)); c.sign(9, 5, 2, ['医生', '问诊免费', '药片', '也只有一种'], facing='south', wood='pale_oak'); lot(w, -264, 9, -238, 33, side='n'); base_beds(w, -258, 9, -243, 9)


# ------------------------------------------------------------------ 8 the chaplain
def chaplain(w):
    c = w.frame(-272, G, 16, 2)
    h = house(c, ['--vv---ww---ww---', '-AAAAA#SSSSSSSSS-', 'wAAAAA#SSSSSSSSSw', 'wAAAAAdSSSSSSSSSw', '-AAAAA#SSSSSSSSS-', '-AAAAA#SSSSSSSSS-', '-#########o##d##-', '-CCCCCCCCCC#KKKK-', 'wCCCCCCCCCC#KKKKw', 'wCCCCCCCCCC#KKKKw', '-CCCCCCCCCC#KKKK-', '-CCCCCCCCCC#KKKK-', '---ww-GG-ww--vv--'],
              {'A': ('linen', boards('spruce_planks', 'spruce_planks')), 'S': ('wood', boards('oak_planks', 'oak_planks', border='dark_oak_planks')), 'C': ('sky', tiled('star')), 'K': ('white', tiled('brick', None))},
              porch=[(4, 2, 11, 4)], steps=[(6, 5, 'north', 2)], roof='blue', porch_posts='pale_oak_fence', shut='dark_oak', part='linen', F_=2, base='lattice')
    f, W, D = h.rooms['C']; F.altar(f, 1, 0, 2, 'east', 3, 'white'); [F.pew(f, x, 0, 2, 'west', 3, 'pale_oak') for x in (4, 7, 8)]
    f.painting(0, 1, 0, 'east', 'macondo:saint_a'); f.painting(0, 1, 4, 'east', 'macondo:saint_b'); f.lectern(3, 0, 0, 'south', '布道词：论雨', '随军牧师', ['弟兄们，雨是恩典。\n公司的雨是有编号的恩典。', '（此处停顿）', '香蕉弯曲，\n是为了教我们谦卑。', '（此处传募捐盘。收公司券。）']); F.candle_stand(f, 9, 0, 0); bulb(f, 5, 3, 2); bulb(f, 2, 3, 2); [f.pot(-1, 1, z, k) for z, k in ((1, 'white_tulip'), (2, 'lily_of_the_valley'))]; f.set(2, 1, 5, 'white_candle[candles=3,lit=true]'); f.pot(3, 1, 5, 'fern'); f.pot(8, 1, 5, 'fern'); f.set(9, 1, 5, 'white_candle[candles=2,lit=true]'); put(f, 5.6, 0, .5, 'umbrella_closed', 0); pc.put(f, 1.6, 1.08, 1.6, 'voucher', 60, .3)
    f, W, D = h.rooms['S']; desk(f, 1, 0, 0, 'south', 'dark_oak', ('oil_lamp',)); chair(f, 1, 0, 1, 'north', 'arm', seat='green'); put(f, 1.7, 1.05, .4, 'crucifix', 0, .24); F.bookcase(f, 5, 0, 0, 'south', 3, 3, 'dark_oak'); f.set(5, 1, 0, S('chiseled_bookshelf', facing='south')); [put(f, 5.2 + i * .3, 1.0, .25, 'drinks_tray', 0, .14) for i in range(1)]; F.table(f, 6, 0, 3, 'south', 3, 1, 'dark_oak', 'cloth'); [chair(f, *q, 'bentwood') for q in ((4, 0, 3, 'east'), (8, 0, 3, 'west'))]; put(f, 6.5, 1.05, 3.5, 'candelabra', 0); put(f, 5.4, 1.05, 3.6, 'plate_setting', 90, .36); put(f, 7.5, 1.05, 3.5, 'chess_board', 0, .3)
    mat(f, .4, 1.2, 3.6, 3.4, 'brown', 'white', 'red'); put(f, .6, 0, 4.4, 'saint_joseph_whole', 150, .5); f.pot(9, 1, 1, 'fern'); f.set(9, 1, 2, 'lantern'); bulb(f, 2, 3, 2); bulb(f, 6, 3, 2); f.barrel(8, 0, 0, 'up', items(('honey_bottle', 6), ('glass_bottle', 9))); put(f, 8.5, 1, .5, 'coffee_pot', 0)
    f, W, D = h.rooms['A']; F.bed_simple(f, 0, 0, 0, 'south', 'white', 'black', 'dark_oak'); F.crucifix(f, 0, 2, 0, 'south', .8); side_table(f, 1, 0, 0, 'south', 'dark_oak', thing='candlestick'); F.trunk(f, 4, 0, 0, 'west', items=items('book', ('glass_bottle', 4), 'black_wool')); F.washbasin(f, 4, 0, 4, 'north') ; put(f, 1.6, 0, 3.6, 'bentwood_chair', 180); f.set(-1, 1, 1, 'white_candle[candles=1,lit=true]'); mat(f, 1.6, 1.2, 3.2, 3, 'black', 'gray', False); bulb(f, 2, 3, 2)
    f, W, D = h.rooms['K']; stove(f, 3, 3, 'west', 'black'); sink2(f, 3, 1, 'west', 'white'); F._f(f, 0, 0, 1, 'east').fill(0, 0, 0, 1, 0, 0, 'barrier'); pc.put(f, .42, 0, 2, 'wine_rack', -90); f.set(3, 0, 0, 'oak_planks'); put(f, 3.5, 1, .5, 'bread_basket', 60, .4); f.barrel(0, 0, 4, 'up'); put(f, .5, 1, 4.5, 'banana_bunch', 40); f.sign(0, 2, 3, ['弥撒用', '（共七年份）'], facing='east', wood='dark_oak'); bulb(f, 1, 3, 2); put(f, .5, 0, 3.5, 'suitcase', -80, .5)
    dress(h, ['macondo:flat_earth_orange/2', 'photos_b', 'pegs'], ['macondo:saint_a/3', 'calendar', 'macondo:saint_b/3', 'barometer'], rooms='SAKC')
    # belfry over the door
    r = h.roof; y = r.at(7, 3) + 1; c.fill(6, r.at(7, 1), 0, 9, y + 2, 2, WHITE); c.clear(7, y, 0, 8, y + 1, 2); c.fill(6, y, 0, 9, y + 1, 0, AIR); c.fill(6, y, 1, 6, y + 1, 1, WHITE); [c.fill(x, y, z, x, y + 1, z, 'pale_oak_fence') for x in (6, 9) for z in (0, 2)]; c.fill(6, y, 1, 6, y + 1, 1, AIR); c.fill(9, y, 1, 9, y + 1, 1, AIR)
    c.fill(6, y + 2, 0, 9, y + 2, 2, WHITE); A.roof(c, [(5, -1, 10, 3)], y + 3, ['warped'] * 8, 1, ridge=None); c.set(7, y + 1, 1, S('bell', attachment='ceiling', facing='north')); t = c.top(7, 1); c.fill(7, t + 1, 1, 7, t + 3, 1, 'iron_bars'); c.set(6, t + 2, 1, 'iron_bars'); c.set(8, t + 2, 1, 'iron_bars'); c.click(8, y, 1.5, 'mac_bell', 1.2, 1.6)
    [c.set(x, 6, 3, S('lantern', hanging=True)) for x in (5, 10)]; c.sign(9, 4, 2, ['公司礼拜堂', '主日十点', '募捐十点五分'], facing='south', wood='pale_oak'); lot(w, -292, 9, -269, 33, side='n'); base_beds(w, -290, 9, -283, 9, ('jasmine', 'jasmine', 'fern'))
    for x, z in ((-296, 16), (-297, 27), (-265, 31)): flora.orange_tree(w, x, G, z)


# ------------------------------------------------------------------ 9 the topographer and his tower
def topographer(w):
    c = w.frame(-312, G, 1, 3)
    h = house(c, ['--------ww-----', '-MMMMMMMM#AAAA-', 'wMMMMMMMM#AAAAw', 'wMMMMMMMMdAAAAw', '-MMMMMMMM#AAAA-', '-MMMMMMMM#AAAA-', '-##o#######d##-', '-CCCCCCC#TTTTT-', 'wCCCCCCC#TTTTTw', 'wCCCCCCCoTTTTTw', '-CCCCCCC#TTTTT-', '-CCCCCCC#TTTTT-', '--ww-GG----ww--'],
              {'M': ('ochre', boards('spruce_planks', 'spruce_planks', border='dark_oak_planks')), 'A': ('sage', boards('oak_planks', 'oak_planks')), 'C': ('cream', boards('oak_planks', 'oak_planks')), 'T': ('white', check('polished_andesite', 'smooth_stone'))},
              porch=[(-1, 2, 8, 4)], steps=[(5, 5, 'north', 2)], roof='red', porch_posts='pale_oak_fence', shut='mangrove', part='sage')
    f, W, D = h.rooms['M']; f.painting(3, 1, 0, 'south', 'macondo:map_of_macondo'); F.table(f, 4, 0, 2, 'south', 4, 2, 'spruce'); flat(f, 4, 1.06, 2.8, 'filled_map', 1.3, 4); flat(f, 5.2, 1.06, 2.6, 'map', .9, -14); put(f, 3.2, 1.05, 2.4, 'compass_box', 0, .34); put(f, 5.8, 1.05, 3.4, 'sextant', 20, .4); put(f, 3.2, 1.05, 3.5, 'oil_lamp'); light(f, 3, 2, 3, 11); chair(f, 4, 0, 4, 'north', 'bentwood'); pc.put(f, 7.3, 0, 4.2, 'theodolite', 150); tins(f, 0, 1, 0, 'south', 2, 2, 'spruce', ('map', 'filled_map', 'compass', 'paper', 'spyglass', 'string'))
    # strings and pins: the whole country on the floor
    for x in (0, 1, 2): bits(f, (x * 16 + 4, 0, 30, x * 16 + 4.4, .4, 78, 'red_wool'))
    for z in (2, 3, 4): bits(f, (2, 0, z * 16 + 4, 44, .4, z * 16 + 4.4, 'red_wool'))
    [bits(f, (x, 0, z, x + 1.4, 3, z + 1.4, 'gold_block')) for x, z in ((4, 36), (20, 52), (36, 68), (20, 36))]; bulb(f, 2, 3, 2); bulb(f, 6, 3, 2); f.pot(-1, 1, 1, 'cactus'); f.set(-1, 1, 2, 'lantern')
    f, W, D = h.rooms['A']; beddy(f, 0, 0, 'south', 'orange'); side_table(f, 1, 0, 0, 'south', 'oak', thing='oil_lamp'); F.trunk(f, 3, 0, 0, 'south', items=items('leather_boots', 'map', 'bread')); put(f, 3.5, .9, .5, 'pith_helmet'); mat(f, 1.2, 1.2, 3.4, 3.2, 'orange', 'white', 'brown'); put(f, 3.5, 0, 4.4, 'suitcase', 170); f.pot(4, 1, 1, 'fern'); f.set(4, 1, 2, 'lantern'); bulb(f, 1, 3, 2); flat(f, .8, .62, 1.4, 'filled_map', .5, 20)
    f, W, D = h.rooms['C']; sofa(f, 5, 0, 0, 'south', 3, 'orange', 'oak'); F.table(f, 5, 0, 3, 'south', 2, 1, 'oak'); [chair(f, *q, 'bentwood') for q in ((4, 0, 3, 'east'), (5, 0, 4, 'north'))]; put(f, 5.4, 1.05, 3.5, 'plate_setting', 90, .36); put(f, 6.4, 1.05, 3.5, 'coffee_pot', 0, .32); mat(f, 3.4, 1, 6.6, 2.4, 'brown', 'white', 'orange'); put(f, .5, 0, 4.3, 'snake', 200, .3); plant(f, 0, 0, 1, 'fern'); f.pot(-1, 1, 1, 'oxeye_daisy'); f.set(-1, 1, 2, 'lantern'); fanlight(f, 4, 2); bulb(f, 1, 3, 3); put(f, 1.5, 0, .5, 'macaw_perch', 20)
    f, W, D = h.rooms['T']; pc.put(f, 2.6, 0, 4.4, 'camp_kitchen', 180); [f.set(x, 0, 4, 'barrier') for x in (2, 3)]; F.water_jars(f, 4, 0, 0, 'south'); F.crates(f, 0, 0, 0, 1, 1, 2, 'mango'); f.barrel(0, 0, 1, 'east', items(('bread', 4), 'cooked_porkchop')); pc.put(f, 4.4, 0, 2.4, 'bundle', 60, .7); put(f, .6, 0, 4.4, 'suitcase', 150); chair(f, 3, 0, 3, 'south', 'stool', 'spruce'); F.shelf(f, 0, 2, 1, 'east', ['bowl', 'cocoa_beans', 'bread'], 'spruce'); f.pot(2, 1, 5, 'fern'); f.set(3, 1, 5, 'lantern'); bulb(f, 1, 3, 3)
    # tower: a ladder in the kitchen corner, up through the roof to a platform with a telescope
    dress(h, ['photos_a', 'pegs', 'plates'], ['macondo:company_poster/3', 'calendar', 'barometer', 'mirror_oval'])
    F0 = h.F; t = c.frame(9, F0, -5); H0, T = 5, 15                                                # tower cells x 0..4, z 0..4 above the kitchen, ladder on the north wall
    t.fill(-1, H0 + 1, -1, 5, T, 5, AIR); t.walls(-1, H0 + 1, -1, 5, T - 5, 5, WHITE)
    for a in (-1, 5):
        for b in (-1, 5): t.fill(a, H0 + 1, b, a, T, b, 'stripped_pale_oak_log')
    t.fill(0, T - 5, 0, 4, T - 5, 4, 'spruce_planks'); t.walls(-2, T - 5, -2, 6, T - 5, 6, S('mangrove_slab', type='top')); t.walls(-1, T - 5, -1, 5, T - 5, 5, 'stripped_pale_oak_log[axis=x]')
    t.walls(-1, T - 4, -1, 5, T - 4, 5, 'pale_oak_fence'); [t.fill(a, T - 4, b, a, T - 1, b, 'pale_oak_fence') for a in (-1, 5) for b in (-1, 5)]; t.walls(-1, T, -1, 5, T, 5, 'stripped_pale_oak_log[axis=x]'); A.roof(t, [(-2, -2, 6, 6)], T + 1, ['mangrove'] * 8, .5, ridge=None); t.fill(0, T, 0, 4, T, 4, WHITE)
    for yy in range(1, T - 4): t.set(2, yy, 0, S('ladder', facing='south'))
    t.set(2, T - 5, 0, S('ladder', facing='south')); t.set(2, H0 + 1, 5, AIR)
    for yy in (H0 + 2, H0 + 3): [t.set(a, yy, b, 'light_gray_stained_glass_pane') for a, b in ((2, 5), (-1, 2), (5, 2))]
    t.set(2, T - 7, 2, S('light', level=12)); t.set(2, H0 + 2, 2, S('light', level=10)); t.set(2, T - 1, 2, S('lantern', hanging=True)); put(t, 1.4, T - 4, 3.6, 'telescope', 30, 1); put(t, 3.7, T - 4, 1.4, 'wicker_rocking_chair', 60, .8); t.set(4, T - 4, 4, 'oak_planks'); flat(t, 4.4, T - 3, 4.4, 'filled_map', .8, 10); put(t, 4.7, T - 3, 4.7, 'coffee_cup', 0); t.set(0, T - 4, 4, 'barrel'); put(t, .5, T - 3, 4.5, 'astrolabe', 0)
    porch_set(c, [(2, 3.3)]); [c.set(x, 7, 3, S('lantern', hanging=True)) for x in (1, 7)]; under(c, (3, -5, 'bicycle', 90), (9, -4, 'luggage_cart', 20)); c.sign(7, 5, 2, ['测绘员', '画过的地方', '都已不在原处'], facing='south', wood='pale_oak')
    for i in range(4): c.fill(17 + i * 2, 1, -8 + i, 17 + i * 2, 2, -8 + i, 'pale_oak_fence'); c.set(17 + i * 2, 3, -8 + i, ('red_carpet', 'white_carpet')[i % 2])


# ================================================================== Mr Brown's house, two storeys, at the end of the avenue
def mansion(w):
    c = w.frame(-276, G, -18, 3); porch = [(-3, 2, 27, 4), (-4, -15, -2, 4), (26, -15, 28, 4)]
    g = house(c, ['--ww---ww--ww---ww--ww---', '-KKKKKK#EEEEEEEEE#OOOOOO-', 'wKKKKKK#EEEEEEEEE#OOOOOOw', 'wKKKKKK#EEEEEEEEE#OOOOOOw', '-KKKKKKdEEEEEEEEEdOOOOOO-', '-KKKKKK#EEEEEEEEE#OOOOOO-', '-KKKKKK#EEEEEEEEE#OOOOOO-', '-########o###########d##-',
                  '-SSSSSSS#HHHHHHHH#LLLLLL-', 'wSSSSSSS#HHHHHHHH#LLLLLLw', 'wSSSSSSS#HHHHHHHH#LLLLLLw', '-SSSSSSSoHHHHHHHHoLLLLLL-', 'wSSSSSSS#HHHHHHHH#LLLLLLw', 'wSSSSSSS#HHHHHHHH#LLLLLLw', '-SSSSSSS#HHHHHHHH#LLLLLL-', '--ww-ww---w-GG-w---ww-w--'],
              {'K': ('tile', tiled('check')), 'E': ('sage', boards('dark_oak_planks', 'dark_oak_planks', border='oak_planks')), 'O': ('wood', boards('oak_planks', 'oak_planks', border='dark_oak_planks')), 'S': ('rose', boards('birch_planks', 'birch_planks', border='oak_planks')), 'H': ('cream', check('smooth_quartz', 'polished_blackstone', 'polished_andesite')), 'L': ('wine', boards('spruce_planks', 'spruce_planks', border='dark_oak_planks'))},
              F_=2, H=5, porch=porch, base='solid', steps=[(11, 5, 'north', 4)], noroof=True, shut='dark_oak', part='cream', doors='dark_oak')
    u = c.frame(0, 8, 0)
    h = house(u, ['--ww--ww--vv--ww--ww-ww--', '-PPPPPPPP#TTTTT#MMMMMMMM-', 'wPPPPPPPP#TTTTT#MMMMMMMMw', 'wPPPPPPPP#TTTTT#MMMMMMMMw', '-PPPPPPPP#TTTTT#MMMMMMMM-', '-PPPPPPPP#TTTTT#MMMMMMMM-', '-PPPPPPPP#TTTTT#MMMMMMMM-', '-#######d#d#####d#######-',
                  '-UUUUU#VVVVVVVVVV#YYYYYY-', 'wUUUUU#VVVVVVVVVV#YYYYYYw', 'wUUUUU#VVVVVVVVVV#YYYYYYw', '-UUUUUdVVVVVVVVVVdYYYYYY-', '-UUUUU#VVVVVVVVVV#YYYYYY-', 'wUUUUU#VVVVVVVVVV#YYYYYYw', '-UUUUU#VVVVVVVVVV#YYYYYY-', '--ww-w------GG-----ww-w--'],
              {'P': ('rose', boards('birch_planks', 'birch_planks', border='oak_planks')), 'T': ('tile', tiled('star')), 'M': ('sky', boards('oak_planks', 'oak_planks', border='dark_oak_planks')), 'U': ('ochre', boards('spruce_planks', 'spruce_planks')), 'V': ('cream', boards('oak_planks', 'oak_planks', border='dark_oak_planks')), 'Y': ('lemon', boards('birch_planks', 'birch_planks'))},
              F_=1, H=4, porch=porch, roof='green', shut='dark_oak', part='cream', feet=False, doors='dark_oak', monitor=False)
    # stairs from the hall to the landing, along the back wall
    f, W, D = g.rooms['H']; v = h.rooms['V'][0]
    f.fill(0, 4, 0, 7, 4, 1, AIR); f.fill(3, 5, 0, 6, 6, 1, AIR); [v.set(x, -1, z, AIR) for x in range(5, 9) for z in (0, 1)]
    for i in range(7):
        for z in (0, 1): f.set(1 + i, i, z, S('dark_oak_stairs', facing='east')); i and f.set(1 + i, i - 1, z, S('dark_oak_stairs', facing='west', half='top'))
        for dx, dy, sz in ((.25, .5, (.52, .03, 1.2)), (.75, 1, (.52, .03, 1.2)), (.49, .5, (.03, .5, 1.2)), (-.01, 0, (.03, .5, 1.2))): F._d(f, 1 + i + dx, i + dy, 1, 'red_wool', sz)
        if i in (1, 2, 3): f.set(1 + i, i + 1, 2, 'dark_oak_fence'); f.fill(1 + i, 0, 2, 1 + i, i, 2, 'dark_oak_planks' if i < 3 else 'stripped_dark_oak_log')
    f.set(1, 0, 2, 'dark_oak_planks'); f.set(1, 1, 2, 'dark_oak_fence'); f.set(1, 2, 2, 'lantern')
    [v.set(x, 0, 2, 'dark_oak_fence') for x in range(5, 9)]; [v.set(4, 0, z, 'dark_oak_fence') for z in (0, 1, 2)]
    hung(f, 4.5, 5, 4.5, 'chandelier_ball', .85); light(f, 4, 2, 4, 14); mat(f, 2, 3, 5, 6, 'red', 'yellow', 'orange'); F.clock(f, 0, 0, 5, 'east', 'case'); F.hat_stand(f, 7, 0, 5, 'hat_panama'); plant(f, 0, 0, 6, 'palm'); plant(f, 7, 0, 6, 'palm'); pc.wall(f, 7, 1.8, 4, 'west', 'mirror_oval') ; f.painting(0, 1, 2, 'east', 'macondo:company_poster'); f.pot(1, 1, 7, 'fern'); f.pot(6, 1, 7, 'fern'); side_table(f, 7, 0, 2, 'west', 'dark_oak'); pc.put(f, 7.5, .94, 2.5, 'telephone', 90)
    # dining room: Saturday's ham
    f, W, D = g.rooms['E']; F.dining_table(f, 4, 0, 2, 'south', 10, 'dark_oak', 'white', None, False); [chair(f, x, 0, z, a, 'bentwood') for x in (2, 3, 5, 6) for z, a in ((1, 'south'), (4, 'north'))]; chair(f, 1, 0, 2, 'east', 'velvet', 'dark_oak', 'red'); chair(f, 7, 0, 3, 'west', 'velvet', 'dark_oak', 'red')
    pc.put(f, 4.5, 1.06, 3, 'ham_pineapple', 15, .66); [pc.put(f, x, 1.06, 3 + d, 'pineapple', x * 40, .3) for x, d in ((3.2, .1), (5.9, -.1))]; [put(f, x + .5, 1.05, z, 'plate_setting', a, .4) for x in (2, 3, 5, 6) for z, a in ((2.3, 180), (3.72, 0))]; put(f, 6.6, 1.05, 3, 'candelabra', 90); put(f, 2.4, 1.05, 3, 'candelabra', 90)
    F.sideboard(f, 1, 0, 0, 'south', 'dark_oak', 3); pc.put(f, 1.7, 1.08, .5, 'drinks_tray', 0, .36); F.sideboard(f, 7, 0, 0, 'south', 'dark_oak', 3); pc.put(f, 7.3, 1.08, .5, 'pineapple', 0, .32); F.fan(f, 4, 4, 3); bulb(f, 1, 4, 3); bulb(f, 7, 4, 3); light(f, 4, 2, 0, 8); f.pot(4, 1, -1, 'red_tulip'); f.pot(5, 1, -1, 'fern')
    # office: the map, the safe, the man
    f, W, D = g.rooms['O']; F.map_wall(f, 5, 1, 4, 'west'); safe(f, 0, 0, 0, 'south'); put(f, .5, 1.22, .5, 'money_bundle', 20, .2); desk(f, 2, 0, 2, 'north', 'dark_oak', ('oil_lamp',)); pc.put(f, 1.6, 1.05, 2.4, 'telephone', 190); pc.put(f, 2.8, 1.05, 2.3, 'voucher', 180, .3); F.swivel_chair(f, 2, 0, 1, 'south', 'green'); who(f, 3.6, 0, 1.4, 'mr_brown', 20); mat(f, .4, 2.2, 4.4, 4.6, 'green', 'yellow', 'red')
    filing_cabinet(f, 5, 0, 0, 'south', 2, 'dark_oak_planks'); filing_cabinet(f, 4, 0, 0, 'south', 2, 'dark_oak_planks'); [chair(f, *q, 'arm', seat='brown') for q in ((1, 0, 4, 'north'), (3, 0, 4, 'north'))]; f.pot(1, 1, -1, 'fern'); F.globe(f, .5, 0, 5.4, .9); bulb(f, 1, 4, 3); bulb(f, 4, 4, 3); F.fan(f, 3, 4, 1); f.set(6, 1, 1, 'lantern'); f.pot(6, 1, 2, 'bamboo'); hang(f, 5.2, 5, 5.3, 'banana_stem', 0, scale=.45); f.lectern(0, 0, 3, 'east', '备忘', '布朗先生', ['一、河：已移走。', '二、雨：待办。', '三、收成：改为每月两次。\n已通知香蕉。', '四、工人：\n据本公司律师证明，\n本公司没有工人。'])
    # salon
    f, W, D = g.rooms['S']; sofa(f, 3, 0, 0, 'south', 3, 'pink', 'dark_oak'); chair(f, 0, 0, 3, 'east', 'arm', seat='pink'); chair(f, 5, 0, 2, 'west', 'arm', seat='pink'); F.table_low(f, 2, 0, 2, 'south', 2, 'dark_oak'); put(f, 3, .58, 2.5, 'coffee_pot', 0, .32); [cup(f, x, .58, z) for x, z in ((2.4, 2.3), (3.6, 2.7))]; F.piano(f, 2, 0, 6, 'north', 'dark_oak'); mat(f, .6, 1.2, 5.4, 4.4, 'pink', 'yellow', 'magenta'); drape(f, 0, 1, 'east', 2, 3.6, 'red'); drape(f, 0, 4, 'east', 2, 3.6, 'red'); plant(f, 6, 0, 0, 'palm')
    side_table(f, 6, 0, 5, 'west', 'dark_oak'); put(f, 6.45, .94, 5.5, 'gramophone', 90, .5); f.click(6.45, .94, 5.5, 'mac_gramophone', .8, .8); hang(f, 5.5, 5, 5, 'bird_cage_tall'); hung(f, 3.5, 5, 3.5, 'chandelier_ball', .85); light(f, 3, 2, 3, 12); f.pot(1, 1, 7, 'pink_tulip'); f.pot(5, 1, 7, 'fern'); light(f, 6, 3, 6, 8)
    # library with billiards
    f, W, D = g.rooms['L']; F.billiard_table(f, 2, 0, 3, 'south'); F.cue_rack(f, 5, 0, 5, 'west'); F.bookcase(f, 1, 0, 0, 'south', 3, 3, 'dark_oak'); chair(f, 5, 0, 0, 'south', 'arm', seat='green'); bulb(f, 2, 4, 3); bulb(f, 4, 4, 3); f.pot(6, 1, 2, 'fern'); f.set(6, 1, 4, 'lantern'); F.sideboard(f, 1, 0, 6, 'north', 'dark_oak', 3, False); pc.put(f, 1.4, 1.08, 6.5, 'drinks_tray', 180); mat(f, .5, 1.6, 5.4, 5.4, 'red', 'black', 'brown'); light(f, 3, 3, 6, 8)
    # kitchen
    f, W, D = g.rooms['K']; sink2(f, 1, 0); stove(f, 3, 0, 'south', 'black'); counter(f, [(0, 0), (5, 0)]); dresser(f, 1, 5, 'north'); counter(f, [(2, 5), (3, 5)], face='north'); pc.put(f, .5, 0, 3.2, 'fridge', -90, .84); pc.wall(f, 5, 2., 1, 'west', 'copper_pans'); F.table(f, 3, 0, 2, 'south', 2, 2, 'pale_oak'); pc.put(f, 3.5, 1.05, 2.5, 'ham_pineapple', 200, .36); put(f, 4.4, 1.05, 3.4, 'mango_basket', 0, .44); put(f, 3.4, 1.05, 3.5, 'soup_tureen', 0); pc.put(f, 4.6, 1.05, 2.4, 'pineapple', 0); [put(f, 2.5 + i, 1, 5.5, n, 180, s) for i, (n, s) in enumerate((('bread_basket', .4), ('coffee_pot', .3)))]; pc.put(f, 5.5, 1, .5, 'aspic', 0, .5); pc.put(f, .5, 1, .5, 'cream_pie', 0, .5); bulb(f, 1, 4, 3); bulb(f, 4, 4, 3); hang(f, 5.4, 5, 4.6, 'banana_stem', 0, scale=.5); who(f, 2, 0, 1.7, 'worker_woman', 180, hat=False)
    dress(g, ['photos_a', 'fish_trophy', 'macondo:butterflies_case/2'], ['macondo:timetable/1', 'barometer', 'macondo:company_poster/3'])
    # upstairs: Patricia
    f, W, D = h.rooms['P']; F.bed_canopy(f, 3, 0, 0, 'south', 'pale_oak', 'white', 'pink', 'pink'); side_table(f, 2, 0, 0, 'south', 'pale_oak', thing='oil_lamp'); F.chest_of_drawers(f, 6, 0, 0, 'south', 'pale_oak', 2, True); pc.put(f, 6.5, 1.1, .6, 'glove', 60); F.wardrobe(f, 2, 0, 5, 'north', 'pale_oak', ('pink', 'white', 'yellow')); mat(f, 1.6, 2.4, 6, 4.4, 'pink', 'white', 'magenta'); chair(f, 6, 0, 1, 'north', 'bentwood'); pc.put(f, 7.3, 0, 4.4, 'rackets', 120); f.set(0, 0, 4, 'pale_oak_planks'); put(f, .5, 1, 4.5, 'gramophone', -60, .55); f.click(.5, 1, 4.5, 'mac_gramophone', .8, .8); put(f, 4.6, .04, 3.6, 'piano_roll', 30); pc.put(f, 5.3, 0, 2.6, 'shoes_c', 80, .3); drape(f, 0, 1, 'east', 2, 3, 'pink', 'white'); [bits(f, (28 + i * 9, .5, 60 + i % 2 * 5, 35 + i * 9, 1.1, 67 + i % 2 * 5, k)) for i, k in enumerate(('black_concrete', 'black_concrete', 'black_concrete'))]
    f.painting(4, 1, 5, 'north', 'macondo:cinema_poster_a'); f.pot(5, 1, -1, 'pink_tulip'); fanlight(f, 4, 3); bulb(f, 1, 3, 3); bulb(f, 6, 3, 3); F.shelf(f, 5, 1, 5, 'north', ['book', 'pink_dye', 'book'], 'pale_oak'); f.sign(6, 2, 5, ['手套一双', '（现存一只）'], facing='north', wood='pale_oak'); put(f, .6, 0, .6, 'toy_ballerina', 0, .6)
    f, W, D = h.rooms['M']; F.bed_brass(f, 3, 0, 0, 'south', 'white', 'light_blue'); side_table(f, 2, 0, 0, 'south', 'dark_oak', thing='oil_lamp'); side_table(f, 5, 0, 0, 'south', 'dark_oak', thing='candlestick'); F.wardrobe(f, 6, 0, 0, 'south', 'dark_oak', ('white', 'gray', 'white')); F.divider(f, 1, 0, 4, 'south', 4, 'light_blue_glazed_terracotta', 'dark_oak'); F.chest_of_drawers(f, 5, 0, 5, 'north', 'dark_oak', 2, True); put(f, 6.6, 0, 3.4, 'wicker_rocking_chair', 120); mat(f, 1.8, 2.3, 5.8, 4, 'light_blue', 'white', 'blue'); drape(f, 7, 1, 'west', 2, 3, 'light_blue', 'white'); fanlight(f, 4, 3); bulb(f, 1, 3, 3); bulb(f, 6, 3, 3); pc.put(f, 1.2, 0, .6, 'pill_jar', 0, .5); put(f, .7, 0, 1.6, 'trunk_stack', -90, .7)
    f, W, D = h.rooms['T']; F.bathtub(f, 1, 0, 0, 'south'); basin(f, 4, 0, 1, 'west'); basin(f, 4, 0, 3, 'west'); F.toilet(f, 4, 0, 5, 'north'); bits(f, (14, 0, 30, 56, .7, 56, 'white_wool'), (18, .7, 34, 52, 1, 52, 'light_blue_wool')); f.pot(2, 2, -1, 'fern'); bulb(f, 2, 3, 3); F.ladder_towel(f, 0, 0, 3, 'east'); put(f, 3.4, 0, .5, 'bentwood_chair', 0); f.set(0, 0, 0, 'smooth_quartz'); f.set(0, 1, 0, 'white_candle[candles=3,lit=true]')
    f, W, D = h.rooms['U']; F.luggage(f, 1, 0, 0, 'south', 2); put(f, 3.6, 0, .5, 'trunk_stack', 0, .9); put(f, 4.4, 0, 1.6, 'suitcase', 90); [put(f, .5, .0, z, 'suitcase', -90, s) for z, s in ((3.4, .7), (4.4, .55))]; F.trunk(f, 4, 0, 5, 'west', items=items('leather_chestplate', 'map', ('gold_ingot', 2))); F.trunk(f, 4, 0, 6, 'west'); put(f, 4.5, .9, 5.5, 'pith_helmet', 90); pc.put(f, 2.2, 0, 5.4, 'balloon_model', 0, .5); put(f, 1.6, 0, 6.4, 'umbrella_closed', 40); mat(f, 1, 2, 3.2, 4.2, 'brown', 'white', 'yellow'); bulb(f, 2, 3, 3); f.sign(0, 2, 3, ['行李随时', '可以出发', '（四年后', '用上了）'], facing='east', wood='spruce'); put(f, 2.6, .02, 3.2, 'aeroplane_toy', 30)
    f, W, D = h.rooms['V']; mat(f, .6, 3, 8.6, 5.6, 'red', 'yellow', 'orange'); sofa(f, 2, 0, 6, 'north', 3, 'red', 'dark_oak'); put(f, 7.6, 0, 6, 'telescope', 0, .95); plant(f, 9, 0, 6, 'palm'); plant(f, 0, 0, 6, 'fern'); bulb(f, 2, 3, 4); bulb(f, 7, 3, 4); F.fan(f, 4, 3, 3); light(f, 6, 1, 0, 9); F.clock(f, 0, 0, 1, 'east', 'case')
    f, W, D = h.rooms['Y']; desk(f, 1, 0, 0, 'south', 'pale_oak', ('oil_lamp',)); chair(f, 1, 0, 1, 'north', 'bentwood'); put(f, 4.5, 0, .7, 'sewing_machine', 0); chair(f, 4, 0, 1, 'north', 'bentwood'); F.table_round(f, 3, 0, 4, 'pale_oak', 'white', 20); put(f, 3.5, .96, 4.5, 'mango_basket', 0, .34); f.pot(2, 1, 7, 'red_tulip'); [plant(f, x, 0, z, k) for x, z, k in ((0, 6, 'flowering_azalea_bush'), (5, 6, 'palm'))]; put(f, 1.6, 0, 4.4, 'embroidery_frame', 200); hang(f, 1.5, 4, 5.4, 'bird_cage_small'); mat(f, 1.4, 2.2, 4.6, 5, 'yellow', 'white', 'lime'); bulb(f, 2, 3, 3); fill_light(f, W, D)
    dress(h, ['photos_b', 'plates'], ['mirror_oval', 'macondo:cinema_poster_b/3', 'calendar'])
    # galleries: wicker, hammock, lamps
    for y, q in ((7, (0, 7, 17, 24)), (13, (2, 8, 17, 23))): [c.set(x, y, 3, S('lantern', hanging=True)) for x in q]
    for i, z in enumerate((-3, -8, -13)): c.set(-3, 7, z, S('lantern', hanging=True)); c.set(27, 7, z, S('lantern', hanging=True)); i % 2 or (c.set(-3, 13, z, S('lantern', hanging=True)), c.set(27, 13, z, S('lantern', hanging=True)))
    porch_set(c, [(3.5, 3.3), (20.5, 3.3)], 2); porch_set(c, [(6.5, 3.3), (18.5, 3.3)], 9); F.hammock(c, 27, 3, -8, 'west', 'white', 4); put(c, -2.4, 3, -6, 'wicker_rocking_chair', 90); put(c, -2.4, 3, -9, 'macaw_perch', 90); [c.pot(x, 4, 4, 'fern') for x in (1, 9, 15, 23) if c.name(x, 3, 4).endswith('fence') and c.is_air(x, 4, 4)]
    # belvedere on the roof
    r = h.roof; y = 8 + r.top; b = c.frame(12, y - 2, -6); b.fill(-3, 0, -2, 3, 3, 2, WHITE); b.walls(-3, 4, -2, 3, 6, 2, 'light_gray_stained_glass_pane'); [b.fill(x, 4, z, x, 6, z, 'stripped_pale_oak_log') for x in (-3, 0, 3) for z in (-2, 2)]; b.clear(-2, 4, -1, 2, 6, 1); b.set(0, 6, 0, 'lantern'); b.fill(-3, 7, -2, 3, 7, 2, WHITE); A.roof(b, [(-4, -3, 4, 3)], 8, ['green'] * 8, .5, ridge=None); t = b.top(0, 0); b.fill(0, t + 1, 0, 0, t + 5, 0, 'pale_oak_fence'); [F._d(b, .5 + .55, t + 4.2 + i * .28, .5, k, (1.1, .27, .04)) for i, k in enumerate(('red_wool', 'white_wool', 'red_wool', 'white_wool', 'blue_wool'))]; b.set(0, 5, 0, S('light', level=15)); b.set(0, 6, 0, S('lantern', hanging=True))
    forecourt(w)


def forecourt(w):
    """Oval drive before the house: the orange car, two shepherds, peacocks on the grass, clipped balls of green."""
    X, Z = np.meshgrid(np.arange(-271, -248), np.arange(-44, -15)); d = np.hypot((X + 259) / 9.5, (Z + 30) / 11.5); q = (d < 1) & (d > .62); w.paint(X[q], np.full(q.sum(), G), Z[q], lambda a, b, c: np.array([S('calcite'), S('diorite'), S('smooth_sandstone')])[np.clip((A.noise(a, 0 * a, c, 3, 9) * 3).astype(int), 0, 2)]); w.paint(X[q], np.full(q.sum(), G + 1), Z[q], AIR)
    e = ((d >= 1) & (d < 1.1)) | ((d <= .62) & (d > .52)); w.paint(X[e], np.full(e.sum(), G + 1), Z[e], lambda a, b, c: np.where((a > -252) & (np.abs(c + 30) < 4) | (a < -266) & (np.abs(c + 30) < 5), S(AIR), S('smooth_quartz_slab')), only=('air', 'short_grass', 'azure_bluet'))
    patch(w, -269, -33, -267, -27, SHELL, seed=9); w.clear(-269, G + 1, -33, -267, G + 2, -27)
    pc.put(w, -262.6, G + 1, -38.2, 'car_orange', -62); w.click(-262.6, G + 1, -38.2, 'mac_horn', 2.4, 1.6); light(w, -260, G + 1, -37, 9)
    flora.flower_bed(w, -261, -32, -257, -28, G, 'yellow', None); w.set(-259, G + 1, -30, 'smooth_quartz'); w.fill(-259, G + 2, -30, -259, G + 9, -30, 'pale_oak_fence'); [F._d(w, -258.5 + .85, G + 8 + i * .36, -29.5, k, (1.7, .35, .05), vr=1.4) for i, k in enumerate(('yellow_wool', 'white_wool', 'green_wool', 'yellow_wool'))]
    pc.put(w, -268.4, G + 1, -34.6, 'shepherd_sit', -90); pc.put(w, -268.2, G + 1, -25.2, 'shepherd_lie', -80)
    for x, z in ((-270, -36), (-270, -24), (-253, -40), (-253, -20)): w.fill(x - 1, G + 1, z - 1, x + 1, G + 2, z + 1, leaves('azalea')); w.set(x, G + 3, z, leaves('azalea')); [w.set(x + a, G + 2, z + b, AIR) for a in (-1, 1) for b in (-1, 1)]
    for x, z in ((-268, -40), (-268, -20)): lamp(w, x, z, 4)
    for x, z, n, a in ((-250.5, -43.4, 'peacock', -70), (-245, -45.5, 'peacock_walk', 60), (-247.5, -20.5, 'peacock', 200), (-240.5, -42.5, 'peacock_walk', 200), (-222.5, -41 + 26, 'peacock_walk', 100)): pc.put(w, x, G + 1, z, n, a)
    for i, (x, z) in enumerate(((-243.5, -19.5), (-242.8, -20.3), (-242.2, -19.2), (-243, -18.6), (-241.4, -20), (-214, -42), (-213.3, -42.6), (-212.9, -41.7))): pc.put(w, x, G + 1, z, 'quail', 60 + i * 37, .34 if i % 4 else .24)
    for x in range(-300, -246, 6): flora.shrub(w, x, G, -47, 'rose' if x % 4 else 'jasmine') if w.is_air(x, G + 1, -47) else None
    w.fill(-300, G + 1, -48, -254, G + 2, -48, leaves('azalea')); w.replace(-300, G + 1, -48, -254, G + 2, -48, 'azalea_leaves', leaves('flowering_azalea'), .12); w.fill(-269, G + 1, -17, -246, G + 1, -17, leaves('azalea'))


# ================================================================== club, pool, tennis
def club(w):
    c = w.frame(-266, G, -71)
    h = house(c, ['--vv---ww--ww---ww--ww--v--', '-KKKKK#BBBBBBBB#CCCCCC#WWW-', 'wKKKKK#BBBBBBBB#CCCCCC#WWWw', 'wKKKKKdBBBBBBBB#CCCCCC#WWWw', '-KKKKK#BBBBBBBB#CCCCCC#WWW-', '-KKKKK#BBBBBBBB#CCCCCC#WWW-', '-#########o########o####d#-',
                  '-AAAAAAAAAAAAAAAA#LLLLLLLL-', 'wAAAAAAAAAAAAAAAA#LLLLLLLLw', 'wAAAAAAAAAAAAAAAA#LLLLLLLLw', '-AAAAAAAAAAAAAAAA#LLLLLLLL-', '-AAAAAAAAAAAAAAAAoLLLLLLLL-', 'wAAAAAAAAAAAAAAAAoLLLLLLLLw', 'wAAAAAAAAAAAAAAAA#LLLLLLLLw', '-AAAAAAAAAAAAAAAA#LLLLLLLL-', '-AAAAAAAAAAAAAAAA#LLLLLLLL-', '--GG-ww-GG-ww-GG-----GG----'],
              {'K': ('tile', tiled('check')), 'B': ('wine', boards('dark_oak_planks', 'dark_oak_planks')), 'C': ('sage', boards('oak_planks', 'oak_planks', border='dark_oak_planks')), 'W': ('rose', tiled('star')), 'A': ('cream', _parquet), 'L': ('sea', boards('spruce_planks', 'spruce_planks', border='dark_oak_planks'))},
              F_=2, H=5, base='solid', porch=[(-2, 2, 28, 5)], steps=[(6, 6, 'north', 6)], roof='red', porch_posts='mangrove_fence', shut='warped', part='cream', doors='dark_oak')
    # ballroom on Saturday
    f, W, D = h.rooms['A']; f.fill(12, 0, 0, 15, 0, 2, S('dark_oak_slab')) ; f.set(14, 0, 1, 'dark_oak_planks'); put(f, 14.5, 1, 1.5, 'gramophone', -30, .9); f.click(14.5, 1, 1.5, 'mac_gramophone', 1.1, 1.1); put(f, 12.9, .5, .7, 'pianola', 0); f.click(12.9, .5, .7, 'mac_pianola', 1.4, 1.6); plant(f, 15, 0, 3, 'palm'); plant(f, 0, 0, 0, 'palm'); plant(f, 0, 0, 8, 'palm')
    for x, z, a, m, l in ((4.2, 3.4, 40, 'aureliano_segundo', 'petra_cotes'), (8.6, 5.6, 150, 'townsman_a', 'townswoman_a')):
        r = math.radians(a); d = .34; who(f, x + d * math.sin(r), 0, z - d * math.cos(r), 'gaston' if m == 'pietro_crespi' else m, a, hat=False, hand=False); who(f, x - d * math.sin(r), 0, z + d * math.cos(r), l, a + 180, hat=False, hand=False)
    for x in (3, 8, 13): hung(f, x + .5, 9, 4.5, 'chandelier_ball', 1.25); light(f, x, 5, 4, 15); light(f, x, 2, 4, 13)
    for z in (2, 6): [pc.put(f, x + 1.5, 4.2, z + .5, 'bulb_string', 0) for x in (0, 3, 6, 9, 12)]
    for x in range(1, 12, 2): chair(f, x, 0, 0, 'south', 'bentwood') if x not in (9,) else None
    for x, k in ((5, 'balloon_model'),): pass
    pc.wall(f, 6, 3.6, 0, 'south', 'pennants', 1.2); f.painting(3, 2, 0, 'south', 'macondo:carnival_queen'); [f.pot(x, 1, 9, k) for x, k in ((4, 'red_tulip'), (5, 'fern'), (10, 'fern'), (11, 'red_tulip'))]; f.set(-1, 1, 1, 'lantern'); f.pot(-1, 1, 2, 'fern'); f.pot(-1, 1, 5, 'fern'); f.set(-1, 1, 6, 'lantern'); F.table_round(f, 1, 0, 4, 'dark_oak', 'white'); put(f, 1.5, .95, 4.5, 'drinks_tray', 40, .3); chair(f, 0, 0, 4, 'east', 'bentwood'); F.table_round(f, 14, 0, 6, 'dark_oak', 'white'); pc.put(f, 14.5, .95, 6.5, 'ham_pineapple', 0, .36); chair(f, 15, 0, 6, 'west', 'bentwood')
    f.emit(8, 3, 4.5, 'note', (4, .6, 2), 1, 1, 30, 24)
    # bar
    f, W, D = h.rooms['B']; F.bar_back(f, 3, 0, 0, 'south', 5, 'dark_oak', '香蕉公司俱乐部'); F.bar_counter(f, 3, 0, 2, 'south', 5, 'dark_oak'); pc.put(f, 4.6, 1.12, 2.5, 'drinks_tray', 0, .34); pc.put(f, 1.6, 1.12, 2.4, 'pineapple', 0); F.table_round(f, 7, 0, 3, 'dark_oak'); put(f, 7.5, .95, 3.5, 'dominoes', 20, .32); chair(f, 7, 0, 4, 'north', 'bentwood'); F.fan(f, 4, 4, 3); bulb(f, 1, 4, 3); bulb(f, 6, 4, 3); pc.put(f, 7.4, 0, .7, 'fridge', 0, .8); F.shelf(f, 0, 1, 3, 'east', ['honey_bottle', 'glass_bottle', F.bottle(0xA05020)], 'dark_oak')
    # card room
    f, W, D = h.rooms['C']; F.table(f, 2, 0, 2, 'south', 2, 2, 'dark_oak'); bits(f, (33, 16.7, 33, 63, 17, 63, 'green_wool')); put(f, 3, 1.07, 3, 'playing_cards', 0, .34); put(f, 2.5, 1.07, 2.6, 'money_bundle', 40, .2); put(f, 3.6, 1.07, 3.6, 'coffee_cup', 0); [chair(f, *q, 'arm', seat='red') for q in ((1, 0, 2, 'east'), (4, 0, 3, 'west'), (2, 0, 4, 'north'))]; chair(f, 3, 0, 1, 'south', 'arm', seat='red'); mat(f, .6, .8, 4.4, 4.2, 'green', 'yellow', 'red'); safe(f, 5, 0, 0, 'south'); bulb(f, 2, 4, 2); bulb(f, 4, 4, 2); f.pot(1, 1, -1, 'fern'); plant(f, 5, 0, 4, 'palm'); f.sign(0, 2, 4, ['本桌赌注', '上不封顶', '下面是镇子'], facing='east', wood='dark_oak'); who(f, 1.6, .55, 2.5, 'apolinar_moscote', -90, sit=True)
    # ladies' room
    f, W, D = h.rooms['W']; basin(f, 0, 0, 1, 'east'); F.toilet(f, 2, 0, 0, 'south'); F.mirror_wall(f, 0, 0, 3, 'east', 1, 14); chair(f, 2, 0, 3, 'west', 'velvet', seat='pink'); f.pot(3, 1, 1, 'pink_tulip'); bulb(f, 1, 4, 2); put(f, .5, 0, 4.4, 'umbrella_closed', 0); pc.put(f, 2.4, 0, 2.4, 'shoes_c', 0, .3)
    # kitchen
    f, W, D = h.rooms['K']; stove(f, 0, 0, 'south', 'black'); stove(f, 2, 0, 'south', 'black'); counter(f, [(4, 0)]); F.table(f, 2, 0, 3, 'south', 3, 1, 'pale_oak'); pc.put(f, 2.5, 1.05, 3.5, 'ham_pineapple', 0, .4); pc.put(f, 1.4, 1.05, 3.5, 'pineapple', 0); put(f, 3.6, 1.05, 3.5, 'bread_basket', 0, .4); sink2(f, 0, 2, 'east'); pc.put(f, .5, 0, 4.4, 'fridge', 180); pc.put(f, 4.5, 1, .5, 'cream_pie', 0, .5); pc.put(f, 3.6, 0, 1.6, 'tea_trolley', 80); pc.wall(f, 3, 2.1, 4, 'north', 'copper_pans'); bulb(f, 2, 4, 2); hang(f, 3.5, 5, 2.5, 'banana_stem', 0, scale=.45); f.set(-1, 1, 1, 'lantern')
    # reading lounge
    f, W, D = h.rooms['L']; sofa(f, 6, 0, 4, 'west', 3, 'red', 'dark_oak'); [chair(f, *q, 'wicker', yaw=a) for q, a in (((2, 0, 2, 'south'), 20), ((4, 0, 6, 'north'), -20))]; F.table_low(f, 4, 0, 4, 'south', 2, 'dark_oak'); put(f, 4.6, .58, 4.5, 'chess_board', 0); put(f, 5.5, .58, 4.5, 'coffee_pot', 0); F.bookcase(f, 4, 0, 0, 'south', 3, 3, 'dark_oak'); mat(f, 2, 2.4, 6.6, 6, 'red', 'white', 'blue'); F.fan(f, 3, 4, 4); bulb(f, 6, 4, 2); bulb(f, 2, 4, 7); plant(f, 7, 0, 8, 'palm'); f.pot(8, 1, 1, 'fern'); f.set(8, 1, 2, 'lantern'); f.pot(8, 1, 5, 'fern'); f.set(8, 1, 6, 'lantern'); put(f, .6, 0, 8.4, 'macaw_perch', 150); F.hat_stand(f, 0, 0, 1, 'hat_panama'); f.lectern(2, 0, 0, 'south', '会员须知', '俱乐部', ['一、星期六有舞会。', '二、本地人可以听，\n隔着铁丝网。', '三、梅梅小姐例外。\n她琴弹得好。', '四、蝴蝶不得入内。'])
    dress(h, ['photos_a', 'fish_trophy', 'macondo:butterflies_case/2', 'macondo:flat_earth_orange/2', 'photos_b'], ['macondo:cinema_poster_b/3', 'mirror_oval', 'macondo:company_poster/3', 'barometer'])
    for x in (-1, 4, 13, 19, 25): c.set(x, 7, 4, S('lantern', hanging=True)) if not c.is_air(x, 8, 4) else None
    porch_set(c, [(2.5, 3.5), (15.5, 3.5), (24.5, 3.5)], 2); c.sign(12, 4, 2, ['周六舞会', '七点', '留声机', '不付小费'], facing='south', wood='pale_oak')
    # cupola with a weather cock
    r = h.roof; b = c.frame(13, r.top - 1, -8); b.fill(-1, 0, -1, 1, 3, 1, WHITE); b.fill(0, 2, -1, 0, 3, 1, AIR); b.fill(-1, 2, 0, 1, 3, 0, AIR); b.set(0, 2, 0, 'lantern'); A.roof(b, [(-2, -2, 2, 2)], 4, ['mangrove'] * 8, 1, ridge=None); b.fill(0, 7, 0, 0, 8, 0, 'iron_bars'); b.set(0, 9, 0, S('lightning_rod', facing='up'))


def _parquet(c, x0, z0, x1, z1, y):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): u, v = x - x0, z - z0; c.set(x, y, z, 'dark_oak_planks' if u in (0, x1 - x0) or v in (0, z1 - z0) else 'smooth_sandstone' if (u + v) % 4 == 0 and (u - v) % 4 == 0 else S('stripped_oak_log', axis='x') if (u // 2 + v // 2) % 2 else S('stripped_oak_log', axis='z'))


def pool(w):
    """Lit from below; cabins, parasols, a springboard, strings of bulbs up to the club."""
    x0, z0, x1, z1 = -262, -60, -245, -51
    patch(w, x0 - 9, z0 - 3, x1 + 6, z1 + 3, ['smooth_quartz', 'smooth_quartz', 'polished_diorite', 'smooth_quartz'], scale=2.4); w.clear(x0 - 9, G + 1, z0 - 3, x1 + 6, G + 3, z1 + 3); w.walls(x0 - 9, G, z0 - 3, x1 + 6, G, z1 + 3, 'smooth_stone')
    for x in range(x0 - 8, x1 + 6):
        for z in range(z0 - 2, z1 + 3):
            if (x + z) % 2 == 0 and (x < x0 - 1 or x > x1 + 1 or z < z0 - 1 or z > z1 + 1) and (x // 2) % 3 == 0 and z % 3 == 0: w.set(x, G, z, 'light_blue_concrete')
    w.fill(x0 - 1, G, z0 - 1, x1 + 1, G, z1 + 1, 'prismarine_bricks'); w.fill(x0 - 1, G - 4, z0 - 1, x1 + 1, G - 1, z1 + 1, 'light_blue_concrete')
    for x in range(x0, x1 + 1):
        dp = 2 if x > x1 - 6 else 3; w.fill(x, G - dp + 1, z0, x, G, z1, 'water'); 
        for z in range(z0, z1 + 1): w.set(x, G - dp, z, 'white_concrete' if z in (z0 + 2, z0 + 5, z0 + 7) else 'light_blue_concrete' if (x + z) % 5 else 'light_blue_concrete')
        if x % 4 == 0:
            for z in (z0 - 1, z1 + 1): w.set(x, G - 1, z, 'sea_lantern')
        if x % 5 == 2: [w.set(x, G - dp, z, 'sea_lantern') for z in (z0 + 1, z0 + 4, z1 - 1)]
    for z in (z0 + 2, z1 - 2): w.set(x0 - 1, G - 1, z, 'sea_lantern'); w.set(x1 + 1, G - 1, z, 'sea_lantern')
    for z in range(z0 + 1, z0 + 4): [w.set(x1 - i, G - i, z, S('smooth_quartz_stairs', facing='east', waterlogged=True)) for i in range(2)]
    # springboard, ladder, chair for the attendant
    w.fill(x0 - 2, G + 1, -56, x0 - 2, G + 2, -56, 'pale_oak_fence'); w.fill(x0 - 4, G + 3, -56, x0 + 1, G + 3, -56, S('pale_oak_slab', type='bottom')); [w.set(x0 - 4 - i, G + 2 - i, -56, S('pale_oak_stairs', facing='east')) for i in range(2)]
    for z in (z0 - 1, z1 + 1): w.set(-250, G + 1, z, 'iron_bars'); w.set(-249, G + 1, z, 'iron_bars')
    # cabins on the west side, five striped doors
    for i, k in enumerate(('mangrove', 'warped', 'birch', 'mangrove', 'warped')):
        b = w.frame(-273, G, -63 + i * 3, 0); b.fill(0, 0, 0, 3, 0, 2, 'smooth_quartz'); b.fill(0, 1, 0, 3, 3, 2, WHITE); b.fill(1, 1, 1, 2, 2, 1, AIR); b.set(3, 1, 1, AIR); b.set(3, 2, 1, AIR); b.door(3, 1, 1, 'west', k, open=i == 2); b.fill(0, 4, 0, 3, 4, 2, S(('mangrove', 'warped', 'smooth_quartz', 'mangrove', 'warped')[i] + '_slab')); b.set(3, 3, 1, S(k + '_trapdoor', facing='east', open=True))
        F.wall_lamp(b, 1, 2, 1, 'south', 'electric'); b.set(1, 1, 1, S('pale_oak_stairs', facing='west'))
        bits(b, (30, 20, 17, 32, 34, 21, ('white_wool', 'red_wool', 'light_blue_wool', 'yellow_wool', 'pink_wool')[i]), (34, 16, 17, 38, 32, 20, ('pink_wool', 'white_wool', 'yellow_wool', 'white_wool', 'green_wool')[i])); pc.put(b, 2.5, 1, 1.75, 'shoes_c', i * 70, .26)
        w.text(-269.45, G + 3.02, -61.5 + i * 3, str(i + 1), .9, -90, color='#4a5a4a', extra='{view_range:.6f}')
    for i, (x, z, a) in enumerate(((-265.5, -48.9, 20), (-257, -48.8, 70), (-248.6, -48.8, 130), (-241.6, -57, 10), (-241.6, -51, 200))): put(w, x, G + 1, z, 'parasol_white_table', a); chair(w, math.floor(x) - 1, G + 1, math.floor(z), 'east', 'bentwood', yaw=a % 30 - 10); chair(w, math.floor(x) + 1, G + 1, math.floor(z), 'west', 'bentwood', yaw=-(a % 30)) if i != 3 else None
    for x, z, k in ((-260, -63.3, 'light_blue'), (-257, -63.3, 'yellow'), (-251, -63.3, 'light_blue'), (-248, -63.3, 'pink')):            # deck chairs
        bits(w.frame(math.floor(x), G + 1, -64), (2, 4, 6, 14, 5, 26, k + '_wool'), (2, 0, 6, 3, 4, 7, 'stripped_pale_oak_log'), (13, 0, 6, 14, 4, 7, 'stripped_pale_oak_log'), (2, 0, 25, 3, 4, 26, 'stripped_pale_oak_log'), (13, 0, 25, 14, 4, 26, 'stripped_pale_oak_log')); F._d(w, math.floor(x) + .5, G + 1.3, -63.75, k + '_wool', (.75, .06, .8), 0, -48)
    who(w, -240.4, G + 1.5, -56.6, 'amaranta_ursula', 100, sit=True); pc.put(w, -242.2, G + 1, -55.4, 'rackets', 200); w.set(-267, G + 1, -50, 'smooth_quartz'); w.set(-267, G + 1, -50, AIR)
    # bulbs from the club to four poles round the water
    P = [(-268, -49), (-259, -48), (-243, -48), (-240, -62)]
    for x, z in P: w.set(x, G + 1, z, 'andesite_wall'); w.fill(x, G + 2, z, x, G + 6, z, 'warped_fence')
    eave = [(-265, -66), (-256, -66), (-246, -66), (-240, -66)]; Y = G + 6.6
    for (a, b), (d, e) in zip(P[:3] + P[3:], eave): string(w, (a + .5, Y, b + .5), (d + .5, Y, e + .5))
    for (a, b), (d, e) in zip(P, P[1:]): string(w, (a + .5, Y, b + .5), (d + .5, Y, e + .5))
    path(w, [(-254, -47), (-254, -35)], 3); w.fill(-254, G + 1, -48, -252, G + 2, -48, AIR); lamp(w, -256, -44); lamp(w, -250, -40)
    for x, z in ((-271, -47), (-238, -47), (-238, -66)): flora.coconut(w, x, G, z, .9, 20 * (x % 5))


def tennis(w):
    """Clay court under two lamps, wire netting behind the base lines, an umpire's chair, a game left at forty all."""
    x0, z0, x1, z1 = -293, -86, -277, -54; w.fill(x0, G, z0, x1, G, z1, 'smooth_red_sandstone'); patch(w, x0, z0, x1, z1, ['red_terracotta', 'terracotta', 'red_terracotta'], scale=5); w.clear(x0, G + 1, z0, x1, G + 2, z1); a, b, d, e = x0 + 3, z0 + 5, x1 - 3, z1 - 5; Q = 'smooth_quartz'
    w.walls(a, G, b, d, G, e, Q); m = (b + e) // 2
    for x in (a + 1, d - 1): w.fill(x, G, b, x, G, e, Q)
    for z in (b + 5, e - 5): w.fill(a + 1, G, z, d - 1, G, z, Q)
    w.fill((a + d) // 2, G, b + 5, (a + d) // 2, G, e - 5, Q); w.fill(a, G + 1, m, d, G + 1, m, 'white_stained_glass_pane'); [w.fill(x, G + 1, m, x, G + 2, m, 'pale_oak_fence') for x in (a - 1, d + 1)]
    for z in (z0 - 1, z1 + 1):
        w.fill(x0, G + 1, z, x1, G + 4, z, 'iron_bars'); [w.fill(x, G + 1, z, x, G + 5, z, 'warped_fence') for x in range(x0, x1 + 1, 4)]
    w.fill(d + 2, G + 1, m - 1, d + 2, G + 2, m - 1, 'pale_oak_fence'); w.set(d + 2, G + 3, m - 1, S('pale_oak_stairs', facing='east'))
    pc.put(w, a + 2.4, G + 1, m + 4, 'rackets', 40); put(w, d + 2.5, G + 1, m + 2.5, 'drinks_tray', 0); w.sign(d + 2, G + 1, m + 5, ['四十比四十', '一九一几年起', '一直是平局'], rot=4, wood='pale_oak'); w.set(d + 2, G + 1, m + 2, S('pale_oak_slab')); [w.set(d + 2, G + 1, z, S('pale_oak_stairs', facing='east')) for z in (m - 5, m - 6)]
    put(w, d + 2.5, G + 1.5, m + 2.5, 'drinks_tray', 0, .3)
    for x, z in ((x0 - 1, m), (x1 + 1, m), (x1 + 1, z0 + 2), (x0 - 1, z1 - 2)): lamp(w, x, z, 6)
    path(w, [(x1 + 1, m), (-268, m)], 2); path(w, [(-268, m), (-268, -66)], 2)


# ================================================================== offices, telephone, shop, hospital
def clerk_desk(f, x, z, face, i=0, machine=True):
    """Desk of two cells with a typewriter, papers and a chair, few parts."""
    q = F._f(f, x, 0, z, face); [q.set(k, 0, 0, S('oak_trapdoor', half='top', facing='north')) for k in (0, 1)]; bits(q, (-.4, 15, 0, 32.4, 16.4, 16, 'oak_planks'), (.6, 0, 1, 9, 15, 15, 'stripped_oak_log'), (23, 0, 1, 31.4, 15, 15, 'stripped_oak_log'))
    if machine: put(q, 1, 1.03, .5, 'typewriter', 0)
    put(q, .3, 1.03, .4, ('coffee_cup', 'telephone', 'book_stack', 'adding_machine', 'coffee_cup', 'voucher')[i % 6], i * 50, None if i % 6 in (0, 1, 3, 4) else .28); flat(q, 1.6, 1.04, .6, ('paper', 'writable_book', 'map')[i % 3], .4, i * 23)


def office(w):
    c = w.frame(-227, G, -44)
    g = house(c, ['--ww--ww---ww---ww---ww----', '-PPPPPPPP#AAAAAAAAA#XXXXXX-', '-PPPPPPPP#AAAAAAAAA#XXXXXXw', '-PPPPPPPP#AAAAAAAAA#XXXXXXw', '-PPPPPPPP#AAAAAAAAA#XXXXXX-', '-##d########d########o####-', '-TTTTTTTTTTTTTTTT#LLLLLLLL-', 'wTTTTTTTTTTTTTTTT#LLLLLLLLw', 'wTTTTTTTTTTTTTTTToLLLLLLLLw', 'wTTTTTTTTTTTTTTTToLLLLLLLLw', 'wTTTTTTTTTTTTTTTT#LLLLLLLLw', '-TTTTTTTTTTTTTTTT#LLLLLLLL-', '--ww--ww--ww--ww---GG--ww--'],
              {'P': ('ochre', boards('spruce_planks', 'spruce_planks')), 'A': ('grey', check('polished_andesite', 'smooth_stone')), 'X': ('white', check('polished_andesite', 'smooth_stone')), 'T': ('mint', boards('oak_planks', 'oak_planks', border='spruce_planks')), 'L': ('white', check('smooth_quartz', 'polished_blackstone', 'polished_andesite'))},
              F_=1, H=4, base='solid', porch=[(16, 2, 26, 3)], steps=[(19, 4, 'north', 2)], noroof=True, porch_posts='pale_oak_fence', shut='warped', part='cream', door='pale_oak', doors='oak', out='smooth_quartz', corner='quartz_pillar')
    u = c.frame(0, 6, 0)
    h = house(u, ['--ww--ww---ww---ww---ww----', '-CCCCCCCC#RRRRRRRRR#XXXXXX-', '-CCCCCCCC#RRRRRRRRR#XXXXXXw', '-CCCCCCCC#RRRRRRRRR#XXXXXXw', '-CCCCCCCC#RRRRRRRRR#XXXXXX-', '-##d########d########o####-', '-ZZZZZZZZZ#JJJJJJJJ#QQQQQQ-', 'wZZZZZZZZZ#JJJJJJJJ#QQQQQQw', 'wZZZZZZZZZdJJJJJJJJdQQQQQQw', 'wZZZZZZZZZ#JJJJJJJJ#QQQQQQw', 'wZZZZZZZZZ#JJJJJJJJ#QQQQQQw', '-ZZZZZZZZZ#JJJJJJJJ#QQQQQQ-', '--ww--ww--ww--ww---ww--ww--'],
              {'C': ('wood', boards('oak_planks', 'oak_planks', border='dark_oak_planks')), 'R': ('sky', boards('spruce_planks', 'spruce_planks')), 'X': ('white', check('polished_andesite', 'smooth_stone')), 'Z': ('white', boards('birch_planks', 'birch_planks', border='oak_planks')), 'J': ('wine', boards('dark_oak_planks', 'dark_oak_planks')), 'Q': ('cream', check('smooth_quartz', 'polished_blackstone'))},
              F_=1, H=4, porch=[(16, 2, 26, 3)], roof='grey', shut='warped', part='cream', feet=False, doors='oak', porch_posts='pale_oak_fence', out='smooth_quartz', corner='quartz_pillar')
    f, W, D = g.rooms['X']; v = h.rooms['X'][0]; f.fill(0, 3, 0, 5, 3, 1, AIR); f.fill(1, 4, 0, 4, 4, 1, AIR); [v.set(x, -1, z, AIR) for x in (1, 2, 3, 4) for z in (0, 1)]
    for i in range(6):
        for z in (0, 1): f.set(i, i, z, S('stone_stairs', facing='east')); i and f.set(i, i - 1, z, S('stone_stairs', facing='west', half='top'))
    for x in (2, 3, 4): f.set(x, x, 2, 'iron_bars') if x < 3 else None
    [v.set(x, 0, 2, 'iron_bars') for x in (0, 1, 2, 3, 4)]; [v.set(0, 0, z, 'iron_bars') for z in (0, 1)]
    bulb(f, 1, 3, 3); bulb(v, 4, 3, 3); plant(f, 0, 0, 3, 'fern')
    # lobby with the punch clock
    f, W, D = g.rooms['L']; pc.put(f, 5.4, .55, .3, 'punch_clock', 0, .8); F.bench(f, 7, 0, 4, 'west', 2, 'waiting', 'oak'); F.counter(f, 2, 0, 1, 'south', 3, 'oak'); pc.put(f, 1.6, 1.1, 1.5, 'telephone', 0); put(f, 2.7, 1.1, 1.5, 'book_stack', 0, .3); who(f, 2.2, 0, .5, 'townswoman_a', 0); plant(f, 0, 0, 5, 'palm'); mat(f, 1.6, 3, 4.4, 4.6, 'green', 'yellow', False); F.fan(f, 4, 3, 3); bulb(f, 1, 3, 3); bulb(f, 6, 3, 3); f.sign(4, 2, 0, ['迟到一分钟', '扣一小时', '早到一小时', '没人看见'], facing='south', wood='oak');  f.click(5.4, .6, .3, 'mac_punch', 1.2, 1.2)
    # typing hall
    f, W, D = g.rooms['T']; n = 0
    for x in (1, 5, 9, 13):
        for z in (1, 4): clerk_desk(f, x, z, 'south', n); chair(f, x, 0, z - 1, 'south', 'bentwood', yaw=(n * 37) % 40 - 20); n += 1
    who(f, 5.5, .5, 3.5, 'mercedes_pharmacist', 0, sit=True); f.sound_spot(8, 1, 3, 'event.typewriter', 210, 13, .7); f.click(1.9, 1.05, 1.5, 'mac_typewriter', .7, .6); [F.fan(f, x, 3, 3) for x in (4, 11)]; [bulb(f, x, 3, z) for x in (1, 7, 14) for z in (3,)]; [f.pot(x, 1, 6, k) for x, k in ((1, 'fern'), (5, 'cactus'), (10, 'fern'))]; [flat(f, x, .02, z, 'paper', .34, x * 50) for x, z in ((3.4, 2.3), (7.6, 5.1), (11.5, 2.6), (12.2, 3.1))]; F.clock(f, 8, 2, 0, 'south', 'wall'); f.sign(10, 2, 0, ['打字时', '请不要想'], facing='south', wood='oak')
    # pay office
    f, W, D = g.rooms['P']; F.ticket_office(f, 4, 0, 2, 'south', 3, '以券代薪', 'oak'); f.fill(6, 0, 2, 7, 2, 2, 'oak_planks'); f.fill(6, 1, 2, 7, 1, 2, 'iron_bars'); f.fill(0, 0, 2, 2, 0, 2, 'oak_planks'); f.fill(0, 1, 2, 1, 2, 2, 'iron_bars'); f.set(2, 0, 2, 'oak_fence_gate[facing=south]'); safe(f, 0, 0, 0, 'south'); safe(f, 1, 0, 0, 'south'); F.table(f, 5, 0, 0, 'south', 3, 1, 'oak'); [pc.put(f, x, 1.05, .5, 'voucher', x * 40, .36) for x in (4.6, 5.8)]; put(f, 6.6, 1.05, .5, 'money_bundle', 0, .12); hang(f, 3.5, 3.9, .6, 'banana_stem', 0, scale=.4); who(f, 4.5, 0, 1.4, 'townsman_a', 0); bulb(f, 2, 3, 1); bulb(f, 5, 3, 3); F.shelf(f, 7, 1, 0, 'south', ['paper', 'porkchop', 'paper'], 'oak')
    # archive
    f, W, D = g.rooms['A']; [filing_cabinet(f, x, 0, 0, 'south', 2, 'oak_planks') for x in (0, 1, 2, 5, 6)]; [f.set(x, 2, 0, 'barrel') for x in (0, 2, 6)]; F.bookcase(f, 7, 0, 3, 'north', 3, 3, 'spruce'); F.table(f, 3, 0, 2, 'south', 2, 1, 'spruce'); put(f, 3.5, 1.05, 2.5, 'book_stack', 0); put(f, 4.6, 1.05, 2.5, 'oil_lamp'); light(f, 4, 2, 2, 9); [put(f, x, 0, z, 'book_stack', a, .6) for x, z, a in ((1.4, 2.4, 0), (6.4, 2.6, 80), (.6, 3.4, 140))]; bulb(f, 2, 3, 2); bulb(f, 6, 3, 2); f.sign(4, 2, 0, ['死亡登记：', '空', '（空的一直', '是空的）'], facing='south', wood='spruce')
    dress(g, ['photos_b', 'photos_a', 'plates'], ['macondo:company_poster/3', 'calendar', 'macondo:station_clock/1', 'macondo:timetable/1', 'barometer', 'macondo:ice_factory_poster/3'], rooms='TLX')
    # upstairs: drawing office, manager, council, weather
    f, W, D = h.rooms['Z']; n = 0
    for x in (1, 5):
        for z in (1, 4): F.table(f, x, 0, z, 'south', 2, 1, 'oak'); bits(f, (x * 16 + 2, 17, z * 16 - 1, x * 16 + 30, 18, z * 16 + 15, 'white_concrete')); flat(f, x + 1, 1.15, z + .5, 'filled_map' if n % 2 else 'map', 1, n * 5); chair(f, x, 0, z - 1, 'south', 'stool', 'oak'); put(f, x + 1.75, 1.05, z + .25, ('compass_box', 'coffee_cup', 'astrolabe', 'magnifying_glass')[n], 0, (.26, .2, .3, .24)[n]); n += 1
    pc.put(f, 8.3, 0, 5.2, 'theodolite', 150); f.painting(6, 1, 0, 'south', 'macondo:map_of_macondo'); bulb(f, 2, 3, 3); bulb(f, 6, 3, 3); f.pot(1, 1, 6, 'fern'); f.set(-1, 1, 2, 'lantern'); f.sign(2, 2, 0, ['河：第三稿', '山：不动', '雨：待批'], facing='south', wood='oak')
    f, W, D = h.rooms['J']; desk(f, 3, 0, 1, 'south', 'dark_oak', ('oil_lamp',)); F.swivel_chair(f, 3, 0, 0, 'south', 'red'); [pc.put(f, x, 1.05, 1.4, 'telephone', a) for x, a in ((2.8, 0), (3.5, 20), (4.6, -20))]; pc.put(f, 4.2, 1.05, 1.7, 'voucher', 0, .24); [chair(f, *q, 'arm', seat='brown') for q in ((2, 0, 4, 'north'), (5, 0, 4, 'north'))]; safe(f, 7, 0, 5, 'north'); mat(f, 1, 2.4, 6, 4.8, 'red', 'black', 'yellow'); F.globe(f, 7.5, 0, .5, 1); F.fan(f, 3, 3, 3); bulb(f, 6, 3, 2); f.pot(1, 1, 6, 'fern'); f.pot(4, 1, 6, 'fern'); F.hat_stand(f, 0, 0, 5, 'hat_panama')
    f, W, D = h.rooms['Q']; F.bench(f, 5, 0, 3, 'west', 3, 'waiting', 'oak'); plant(f, 0, 0, 0, 'palm'); clerk_desk(f, 2, 1, 'south', 1); chair(f, 2, 0, 0, 'south', 'bentwood'); bulb(f, 2, 3, 3); mat(f, 1, 2.6, 4, 4.4, 'green', 'yellow', False); f.pot(0, 1, 6, 'fern'); f.sign(0, 2, 5, ['经理不在', '经理在', '也说不在'], facing='east', wood='oak')
    f, W, D = h.rooms['C']; F.table(f, 3, 0, 1, 'south', 5, 2, 'dark_oak'); [chair(f, x, 0, z, a, 'velvet', 'dark_oak', 'green') for x, z, a in ((2, 0, 'south'), (4, 0, 'south'), (2, 3, 'north'), (4, 3, 'north'))]; chair(f, 7, 0, 1, 'west', 'arm', seat='green'); pc.put(f, 3.6, 1.05, 2, 'pineapple', 0, .3); put(f, 2.4, 1.05, 1.5, 'banana_bunch', 40); [flat(f, x, 1.06, z, 'paper', .4, x * 30) for x, z in ((1.6, 2.4), (4.8, 1.5), (5.2, 2.5))]; bulb(f, 2, 3, 2); bulb(f, 5, 3, 2)
    f, W, D = h.rooms['R']; F.telegraph_desk(f, 2, 0, 0, 'south', 3); chair(f, 2, 0, 1, 'north', 'bentwood'); pc.put(f, 5.6, 0, .7, 'cloud_jar', 0, .72); put(f, 7.4, 0, .6, 'umbrella', 30, .5); F.table(f, 6, 0, 3, 'south', 3, 1, 'spruce'); put(f, 5.6, 1.05, 3.5, 'compass_box', 180, .3); put(f, 7.4, 1.05, 3.5, 'sextant', 180, .4); bulb(f, 2, 3, 2); bulb(f, 6, 3, 2); pc.wall(f, 8, 1.8, 1, 'west', 'barometer', 1); pc.wall(f, 0, 1.8, 2, 'east', 'barometer', 1); f.sign(4, 2, 3, ['明日天气：', '按计划'], facing='north', wood='spruce')
    dress(h, ['photos_a', 'macondo:flat_earth_orange/2', 'fish_trophy', 'photos_b'], ['macondo:company_poster/3', 'calendar', 'macondo:timetable/1', 'barometer'])
    for x in range(-1, 28):
        for z in (2, -13):
            if c.is_air(x, 1, z) and not 18 <= x <= 21: c.set(x, 1, z, S('polished_andesite_stairs', facing='north' if z > 0 else 'south'))
        if c.is_air(x, 6, 2): c.set(x, 6, 2, S('dark_prismarine_slab', type='bottom'))
    for x in (4, 8, 12): c.fill(x, 2, 2, x, 5, 2, 'quartz_pillar') if c.is_air(x, 3, 2) else None
    for x in (17, 22, 25): c.set(x, 5, 3, S('lantern', hanging=True)) if c.is_air(x, 5, 3) else None
    c.text(8.5, 7.1, 2.05, '香 蕉 公 司  办 公 楼', 3.1, 0, color='#fff1cf', extra='{view_range:1.4f,Tags:["mac_board"]}'); path(w, [(-208, -39), (-208, -34)], 3)


def exchange(w):
    c = w.frame(-193, G, -81, 2)
    h = house(c, ['---ww----', '-BBBBBBB-', '-BBBBBBB-', '-###d###-', '-SSSSSSS-', 'wSSSSSSSw', 'wSSSSSSSw', '-SSSSSSS-', '-ww-D-ww-'], {'B': ('grey', check('polished_andesite', 'smooth_stone')), 'S': ('sage', boards('oak_planks', 'oak_planks', border='dark_oak_planks'))},
              F_=1, H=4, base='solid', porch=[(2, 2, 6, 3)], steps=[(4, 4, 'north', 1)], roof='red', shut='dark_oak', part='wine', monitor=False, porch_posts='pale_oak_fence')
    f, W, D = h.rooms['S']; [pc.put(f, x, 0, .55, 'switchboard', 0) for x in (1.2, 5.6)]; [F.swivel_chair(f, x, 0, 1, 'north', k) for x, k in ((1, 'green'), (5, 'red'))]; who(f, 1.5, .55, 1.5, 'townswoman_a', 180, sit=True, hat=False); put(f, .5, 0, 3.4, 'suitcase', 160); mat(f, 1, 1.4, 5.8, 3.2, 'green', 'white', 'yellow'); bulb(f, 1, 3, 2); bulb(f, 5, 3, 2); f.pot(-1, 1, 1, 'fern'); f.set(7, 1, 1, 'lantern'); f.pot(7, 1, 2, 'red_tulip'); put(f, 6.4, 0, 3.4, 'wicker_rocking_chair', 130, .7); f.lectern(2, 0, 3, 'north', '接线记录', '话务员', ['三号响。\n没有人接。', '三号又响。\n接过去，是雨声。', '三号的人已经搬走了。\n电话还在响。\n公司说：继续接。'])
    f, W, D = h.rooms['B']; [f.set(x, y, 0, 'oak_planks') for x in (0, 1, 5, 6) for y in (0,)]; F.shelf_row(f, 1, 1, 0, 'south', 2, 2, 'oak', ('glass_bottle', 'copper_ingot', F.bottle(0x3A78C0), 'redstone'), .95); F.shelf_row(f, 5, 1, 0, 'south', 2, 2, 'oak', ('glass_bottle', 'copper_ingot', F.bottle(0x9AC25C), 'redstone'), .95); [f.set(x, 0, 0, S('waxed_copper_bulb', lit=False)) for x in (3,)]; f.fill(3, 1, 0, 3, 3, 0, 'waxed_copper_grate'); f.set(3, 2, 0, S('waxed_copper_bulb', lit=True)); bulb(f, 2, 3, 1); pc.wall(f, 6, 1.9, 1, 'west', 'telephone_wall', .7); bits(f, (2, 40, 1, 110, 41, 2, 'red_wool'), (2, 43, 1, 110, 44, 2, 'black_wool'), (2, 46, 1, 110, 47, 2, 'blue_wool')); F.trunk(f, 0, 0, 1, 'east', items=items('copper_ingot', 'redstone', 'shears')); f.barrel(6, 0, 1, 'up')
    dress(h, ['photos_b', 'pegs', 'plates'], ['calendar', 'macondo:company_poster/3', 'mirror_oval'], rooms='S'); c.set(4, 5, 3, S('lantern', hanging=True)) if c.is_air(4, 5, 3) else None; c.sign(6, 3, 2, ['电话局', '一号：布朗', '三号：空'], facing='south', wood='pale_oak')
    wires(w, [(-204, -88), (-204, -68), (-196, -52)]); base_beds(w, -201, -87, -194, -87, ('fern', 'jasmine'))


def commissary(w):
    c = w.frame(-208, G, -17, 2)
    h = house(c, ['---vv----vv---ww---', '-RRRRRRR#VVVV#JJJJ-', '-RRRRRRR#VVVV#JJJJw', '-RRRRRRR#VVVV#JJJJw', '-RRRRRRR#VVVV#JJJJ-', '-##d######d####d##-', '-SSSSSSSSSSSSSSSSS-', 'wSSSSSSSSSSSSSSSSSw', 'wSSSSSSSSSSSSSSSSSw', 'wSSSSSSSSSSSSSSSSSw', '-SSSSSSSSSSSSSSSSS-', '-SSSSSSSSSSSSSSSSS-', '-ww-ww--GG--ww-ww--'],
              {'R': ('ochre', boards('spruce_planks', 'spruce_planks')), 'V': ('white', check('smooth_stone', 'polished_andesite')), 'J': ('sage', boards('oak_planks', 'oak_planks')), 'S': ('cream', boards('oak_planks', 'oak_planks', border='spruce_planks'))},
              F_=1, H=5, base='solid', porch=[(-1, 2, 19, 4)], steps=[(8, 5, 'north', 2)], roof='rust', out='bamboo_planks', corner='stripped_mangrove_log', shut='dark_oak', part='ochre', porch_posts='mangrove_fence', door='mangrove')
    f, W, D = h.rooms['S']; F.shop_shelves(f, 6, 0, 0, 'south', 5, 4, 'spruce', 'general', '火腿 火腿 火腿'); F.counter(f, 6, 0, 2, 'south', 7, 'oak', (0, 1)); F.scales(f, 4.4, 1.1, 2.5, .9); F.cash_register(f, 8.4, 1.1, 2.5, 'south'); pc.put(f, 6.6, 1.1, 2.6, 'ham_pineapple', 0, .4); pc.put(f, 5.5, 1.1, 2.7, 'voucher', 0, .36); who(f, 7.2, 0, 1.4, 'townsman_a', 0, hat=False); who(f, 5.8, 0, 3.9, 'worker', 180, hand=False)
    F.sacks(f, 13, 0, 0, 'south', 3, ('rice', 'coffee', 'flour')); F.barrels(f, 15, 0, 5, 'north', 3, 2); F.crates(f, 0, 0, 4, 2, 2, 2, 'banana_bunch'); put(f, 12.6, 0, 3, 'mango_basket', 0, .7); F.shelf_row(f, 14, 2, 0, 'south', 5, 1, 'spruce', ('honey_bottle', 'bread', 'porkchop', 'cooked_porkchop', 'potato', 'leather_boots', 'glass_bottle'), .9); F.table(f, 14, 0, 3, 'south', 3, 1, 'spruce'); [f.set(x, 1, 3, k) for x, k in ((13, 'melon'), (14, 'pumpkin'))]; put(f, 15.5, 1.05, 3.5, 'bread_basket', 20, .5)
    from_ceiling = ((3.5, 4.3), (4.4, 4.5), (9.4, 4.4), (10.3, 4.2), (11.4, 1.4)); [hang(f, x, 4.9, z, 'banana_stem' if i % 2 else 'fish_string', i * 40, scale=.5) for i, (x, z) in enumerate(from_ceiling)]; [pin(f, x, 3, 5, 'north', k) for x, k in ((3, 'porkchop'), (6, 'cooked_porkchop'))]; [bulb(f, x, 4, z) for x, z in ((2, 3), (7, 3), (12, 3), (15, 3))]; F.fan(f, 9, 4, 3); f.sign(10, 2, 0, ['今日特价：', '火腿', '明日特价：', '同上'], facing='south', wood='spruce'); f.sign(0, 2, 5, ['只收公司券', '货比三家', '三家都是本店'], facing='east', wood='spruce'); f.painting(16, 1, 4, 'west', 'macondo:company_poster'); f.lectern(1, 0, 1, 'south', '赊账簿', '小卖部', ['赊火腿：三千四百零八人。', '还清的：无。', '备注：\n火腿是从新奥尔良来的。\n船回去的时候装香蕉。\n所以船从来不空。'])
    f, W, D = h.rooms['R']; F.crates(f, 0, 0, 0, 2, 2, 2, 'mango'); F.barrels(f, 4, 0, 0, 'south', 3, 2); F.sacks(f, 5, 0, 3, 'north', 3, ('flour', 'maize', 'salt')); [hang(f, x, 4.95, z, 'banana_stem', 0, scale=.5) for x, z in ((2.5, 2.4), (4.6, 1.8), (6.3, 2.2))]; f.barrel(6, 0, 0, 'south', items('porkchop', 'porkchop', 'porkchop')); f.barrel(6, 1, 0, 'south', items('porkchop')); bulb(f, 3, 4, 2, 0, True); [pc.put(f, .6 + i * .9, 2.02, .8, 'pineapple', i * 60, .3) for i in range(2)]
    f, W, D = h.rooms['V']; [f.fill(x, 2, z, x, 2, z, S('iron_chain', axis='x')) for x in range(4) for z in (0, 2)]
    for x in range(4):
        for z in (0, 2): pc.put(f, x + .5, 1.02, z + .5, 'ham_hung', x * 70 + z * 40)
    f.set(0, 0, 3, 'packed_ice'); f.set(3, 0, 3, 'packed_ice'); f.set(3, 1, 3, 'ice'); bulb(f, 1, 4, 1, 0, True); f.emit(2, .4, 2, 'cloud', (1.2, .1, 1.2), 0, 1, 17, 12)
    f, W, D = h.rooms['J']; desk(f, 1, 0, 0, 'south', 'oak', ('oil_lamp',)); chair(f, 1, 0, 1, 'north', 'bentwood'); safe(f, 3, 0, 0, 'south'); pc.put(f, 1.7, 1.05, .5, 'adding_machine', 0, .34); pc.put(f, .5, 0, 3.4, 'voucher', 40, .8); [pc.put(f, .5 + i * .7, 0, 2.3 + i * .4, 'voucher', i * 50, .6) for i in range(3)]; f.pot(4, 1, 1, 'fern'); f.set(4, 1, 2, 'lantern'); bulb(f, 2, 4, 2)
    dress(h, ['photos_b', 'pegs', 'plates'], ['calendar', 'macondo:ice_factory_poster/3', 'macondo:company_poster/3', 'macondo:lottery_divine_providence/1', 'barometer'], rooms='SRJ')
    for x in (2, 16): c.set(x, 6, 3, S('lantern', hanging=True)) if c.is_air(x, 6, 3) else None
    c.text(9, 6.12, 5.03, '公 司 小 卖 部', 3.2, 0, color='#7a1f1c', extra='{view_range:1.4f,Tags:["mac_board"]}'); put(c, 3.4, 2, 2.6, 'luggage_cart', 0, .8); F.crates(c, 14, 2, 2, 2, 1, 1, 'banana_bunch'); F.barrels(c, 17, 2, 2, 'south', 2, 2); put(c, .5, 2, 3.4, 'wicker_rocking_chair', 0); path(w, [(-218, -25), (-218, -23)], 3)


def hospital(w):
    c = w.frame(-265, G, -3)
    h = house(c, ['--ww--ww---ww---ww--ww--', '-OOOOOOO#PPPPPP#NNNNNNN-', 'wOOOOOOO#PPPPPP#NNNNNNNw', 'wOOOOOOO#PPPPPP#NNNNNNNw', '-OOOOOOO#PPPPPP#NNNNNNN-', '-####d######d######d###-', '-WWWWWWWWWWWWW#RRRRRRRR-', 'wWWWWWWWWWWWWW#RRRRRRRRw', 'wWWWWWWWWWWWWWoRRRRRRRRw', '-WWWWWWWWWWWWW#RRRRRRRR-', '--ww--ww--ww----GG--ww--'],
              {'O': ('tile', tiled('check')), 'P': ('mint', tiled('star')), 'N': ('sky', boards('birch_planks', 'birch_planks')), 'W': ('white', tiled('check')), 'R': ('mint', check('smooth_quartz', 'light_gray_concrete'))},
              F_=1, H=4, base='solid', porch=[(13, 2, 23, 3)], steps=[(16, 4, 'north', 2)], roof='grey', shut='oak', part='white', porch_posts='pale_oak_fence', door='pale_oak', doors='pale_oak', out='smooth_quartz', corner='quartz_pillar')
    f, W, D = h.rooms['W']
    for i, x in enumerate((0, 2, 6, 9)): F.hospital_bed(f, x, 0, 0, 'south', True); f.set(x + 1, 0, 0, 'smooth_quartz'); pc.put(f, x + 1.5, 1, .5, 'pill_jar', i * 20, .2)
    who(f, 4.6, 0, 2.3, 'nun', 200); [bulb(f, x, 3, 2) for x in (2, 7, 11)]; F.fan(f, 4, 3, 2); F.divider(f, 10, 0, 3, 'south', 4, 'white_wool', 'pale_oak'); f.set(-1, 1, 1, 'lantern'); [f.pot(x, 1, 4, 'fern') for x in (1, 5)]; F.crucifix(f, 12, 2, 0, 'south', .8); put(f, 9.5, 0, 2.6, 'bedpan', 0); pc.put(f, 7.4, 0, 2.4, 'shoes_c', 40, .3)
    f, W, D = h.rooms['R']; F.counter(f, 5, 0, 1, 'south', 3, 'pale_oak'); pc.put(f, 5.5, 1.1, 1.5, 'pill_jar', 0, .4); pc.put(f, 4.6, 1.1, 1.5, 'telephone', 0); F.bench(f, 5, 0, 3, 'north', 3, 'waiting', 'pale_oak'); plant(f, 0, 0, 0, 'palm'); plant(f, 7, 0, 3, 'fern'); bulb(f, 2, 3, 2); bulb(f, 5, 3, 2); who(f, 4.6, 0, .5, 'mercedes_pharmacist', 0); f.sign(3, 2, 0, ['请先吃药', '再说病情'], facing='south', wood='pale_oak')
    f, W, D = h.rooms['O']; F.table(f, 3, 0, 1, 'south', 3, 1, 'pale_oak', 'cloth'); f.set(3, 0, 2, AIR); F._d(f, 3.5, 2.55, 1.5, 'light_gray_concrete', (1.1, .1, 1.1), 45); F._d(f, 3.5, 2.47, 1.5, 'ochre_froglight', (.8, .08, .8), 45, bright=15); bits(f, (55, 42, 23, 57, 64, 25, 'iron_block')); light(f, 3, 2, 1, 15); basin(f, 0, 0, 1, 'east'); f.set(0, 0, 3, 'smooth_quartz'); F.shelf(f, 0, 1, 3, 'north', ['shears', 'iron_sword', 'shears'], 'pale_oak'); f.painting(6, 1, 3, 'north', 'macondo:anatomy_chart'); f.set(6, 0, 0, S('water_cauldron', level=2)); put(f, 4.6, 1.05, 1.4, 'drinks_tray', 0, .24); put(f, 6.4, 0, 2.4, 'bentwood_chair', 90); bulb(f, 5, 3, 2); f.sign(5, 2, 3, ['截肢：免费', '回程：自理'], facing='north', wood='pale_oak')
    f, W, D = h.rooms['P']; F.shop_shelves(f, 2, 0, 0, 'south', 5, 3, 'pale_oak', 'pharmacy', '同 一 种'); F.table(f, 3, 0, 2, 'south', 2, 1, 'pale_oak'); F.scales(f, 3.4, 1.05, 2.5, .8); [pc.put(f, x, 1.05 if i else 0, z, 'pill_jar', x * 30, s) for i, (x, z, s) in enumerate(((5.4, 1.4, .8), (4.5, 2.5, .3), (2.8, 2.5, .24)))]; bulb(f, 2, 3, 2); f.set(0, 0, 3, 'barrel'); put(f, .5, 1, 3.5, 'alembic', 180, .6)
    f, W, D = h.rooms['N']; beddy(f, 0, 0, 'south', 'white'); desk(f, 4, 0, 0, 'south', 'pale_oak', ('oil_lamp',)); chair(f, 4, 0, 1, 'north', 'bentwood'); put(f, 4.6, 1.05, .5, 'virgin', 0, .22); F.wardrobe(f, 2, 0, 3, 'north', 'pale_oak', ('white', 'white', 'black')); mat(f, 1.4, 1.2, 5.4, 2.4, 'light_blue', 'white', False); f.pot(7, 1, 1, 'lily_of_the_valley'); f.set(7, 1, 2, 'lantern'); bulb(f, 2, 3, 2); bulb(f, 5, 3, 2); F.trunk(f, 6, 0, 0, 'south', items=items('white_wool', 'paper')); put(f, 5.5, 0, 3.4, 'chamberpot_stack', 180, .4)
    dress(h, ['photos_b', 'pegs', 'plates'], ['macondo:anatomy_chart/3', 'calendar', 'mirror_oval', 'macondo:saint_b/3', 'barometer'])
    [c.set(x, 5, 3, S('lantern', hanging=True)) for x in (15, 21) if c.is_air(x, 5, 3)]; c.text(17, 5.14, 4.03, '公 司 医 院', 2.9, 0, color='#7a1f1c', extra='{view_range:1.2f,Tags:["mac_board"]}'); base_beds(w, -264, -1, -253, -1, ('jasmine', 'fern', 'jasmine')); y = c.top(18, 0) + 1; c.fill(17, y - 2, 1, 19, y + 2, 1, 'smooth_quartz'); c.fill(18, y - 1, 2, 18, y + 1, 2, 'red_concrete'); c.fill(17, y, 2, 19, y, 2, 'red_concrete')
    # croquet on the strip to the west, under a flame tree
    flora.flamboyant(w, -291, G, -4, .8); lamp(w, -278, -10); lamp(w, -299, 1); flora.flower_bed(w, -271, -10, -269, -3, G, 'rose', None); flora.flower_bed(w, -238, -12, -237, -4, G, 'mixed', None)
    for x, z in ((-296, -9), (-287, -8), (-286, -1), (-281, -7), (-276, -4)): w.set(x, G + 1, z, 'iron_bars'); pc.put(w, x + 1.4, G + 1, z + .6, 'croquet', x * 40, .3) if x == -286 else None
    put(w, -282, G + 1, 0, 'parasol_white_table', 40); [chair(w, x, G + 1, z, a, 'bentwood') for x, z, a in ((-284, 0, 'east'), (-281, -1, 'west'))]; pc.put(w, -289.4, G + 1, -1.4, 'peacock', 160); pc.put(w, -274, G + 1, -9, 'peacock_walk', 80)


# ================================================================== power, ice, water, garage, artificial rain
def powerhouse(w):
    x0, z0, x1, z1 = -208, 11, -193, 28; w.clear(x0 - 1, G + 1, z0 - 1, x1 + 1, G + 14, z1 + 1); w.fill(x0, G, z0, x1, G, z1, 'smooth_stone'); w.walls(x0, G + 1, z0, x1, G + 7, z1, 'bricks'); w.walls(x0, G + 1, z0, x1, G + 1, z1, 'polished_andesite')
    for x in (x0, -203, -198, x1):
        for z in (z0 - 1, z1 + 1): w.fill(x, G + 1, z, x, G + 7, z, 'bricks'); w.set(x, G + 8, z, 'smooth_stone_slab')
    for z in (z0, 15, 19, 23, z1): w.fill(x1 + 1, G + 1, z, x1 + 1, G + 7, z, 'bricks'); w.fill(x0 - 1, G + 1, z, x0 - 1, G + 7, z, 'bricks')
    # tall windows, warm from inside
    def win(x, z, along): 
        for y in (3, 4, 5): w.set(x, G + y, z, 'orange_stained_glass_pane'); w.set(x + (along == 'x'), G + y, z + (along == 'z'), 'orange_stained_glass_pane')
        w.set(x, G + 6, z, 'smooth_quartz'); w.set(x + (along == 'x'), G + 6, z + (along == 'z'), 'smooth_quartz'); w.set(x, G + 2, z, 'smooth_quartz'); w.set(x + (along == 'x'), G + 2, z + (along == 'z'), 'smooth_quartz')
    for x in (-206, -201, -196): win(x, z1, 'x')
    for z in (13, 17, 21, 25): win(x0, z, 'z'); win(x1, z, 'z')
    win(-196, z0, 'x'); w.fill(-206, G + 1, z0, -203, G + 4, z0, AIR); w.fill(-206, G + 5, z0, -203, G + 5, z0, 'smooth_quartz'); [w.fill(x, G + 1, z0 - 1, x, G + 4, z0 - 1, S('spruce_trapdoor', facing='north', open=True)) for x in (-207, -202) if w.is_air(x, G + 1, z0 - 1)]
    r = A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], G + 8, 'zinc', .5, gables='ns', ridge=None, wear=.3)
    for sd, z in (('n', z0), ('s', z1)): A.roof_gables(w, r, sd, z, x0, x1, G + 8, 'bricks')
    for z in range(z0 + 2, z1 - 1, 4): w.fill(x0 + 1, G + 7, z, x1 - 1, G + 7, z, 'stripped_spruce_log[axis=x]')
    # chimney and the smoke that never stops
    w.fill(x1 - 1, G + 1, z1 + 2, x1 + 1, G + 6, z1 + 4, 'bricks'); w.fill(x1 - 1, G + 7, z1 + 3, x1 + 1, G + 17, z1 + 3, 'bricks'); w.fill(x1, G + 7, z1 + 2, x1, G + 17, z1 + 4, 'bricks'); w.fill(x1 - 1, G + 18, z1 + 2, x1 + 1, G + 18, z1 + 4, 'polished_andesite'); w.set(x1, G + 18, z1 + 3, 'campfire[lit=false]'); w.fill(x1, G + 12, z1 + 2, x1, G + 12, z1 + 4, 'polished_andesite')
    w.emit(x1 + .5, G + 20, z1 + 3.5, 'campfire_signal_smoke', (.2, .2, .2), .006, 2, 6, 90)
    # generator: engine, flywheel, belt, dynamo
    H = w.frame(-207, G + 1, 12); H.fill(0, -1, 0, 7, -1, 15, 'polished_andesite'); H.fill(1, -1, 4, 6, -1, 12, 'smooth_stone'); H.walls(1, 0, 3, 6, 0, 13, 'iron_bars'); H.fill(6, 0, 8, 6, 0, 8, AIR); H.fill(2, 0, 4, 5, 0, 12, 'polished_blackstone')
    H.shape(3, 0, 6, 3, 6, 12, lambda x, y, z: (y - 3) ** 2 + (z - 9) ** 2 <= 9.6, 'polished_blackstone_bricks'); H.shape(3, 0, 6, 3, 6, 12, lambda x, y, z: (y - 3) ** 2 + (z - 9) ** 2 <= 4.4, AIR); H.shape(3, 0, 6, 3, 6, 12, lambda x, y, z: (abs(y - 3) < .6) | (abs(z - 9) < .6), 'iron_bars', only=('air',)); H.set(3, 3, 9, 'waxed_copper_block'); H.fill(2, 3, 9, 5, 3, 9, 'stripped_warped_stem[axis=x]'); H.set(3, 3, 9, 'waxed_copper_block')
    H.fill(4, 1, 7, 5, 2, 11, 'waxed_weathered_copper'); H.fill(5, 3, 8, 5, 3, 10, 'waxed_cut_copper'); H.fill(4, 3, 7, 4, 3, 7, 'blast_furnace[facing=north,lit=true]'); H.fill(2, 1, 4, 4, 2, 5, 'dark_prismarine'); H.set(3, 3, 4, S('waxed_copper_bulb', lit=True)); H.set(2, 3, 5, 'lightning_rod[facing=up]'); H.set(4, 3, 5, 'lightning_rod[facing=up]'); H.fill(5, 1, 4, 5, 1, 6, 'polished_andesite'); H.fill(2, 1, 12, 5, 1, 12, 'waxed_copper_grate'); H.fill(5, 4, 9, 5, 7, 9, 'waxed_copper_grate')
    pc.put(H, 2.6, 0, .5, 'gauge_panel', 0, .84); pc.put(H, .5, 0, 14.4, 'gauge_panel', -90, .8); pc.put(H, 6.4, 0, 1.4, 'toolbox', 30); [bulb(H, x, 5, z, 1, True) for x, z in ((2, 3), (6, 6), (6, 12), (2, 14))]; F.chair(H, 7, 0, 14, 'north', 'bentwood'); H.sign(7, 2, 12, ['禁止停机', '停了会', '听见别的'], facing='west', wood='spruce')
    H.sound_spot(4, 2, 9, 'event.generator', 320, 28, 1.6); H.emit(3.5, 4.4, 4.5, 'electric_spark', (.2, .1, .2), .03, 2, 31, 20)
    w.fill(-199, G + 1, 12, -199, G + 7, 27, 'bricks'); w.fill(-198, G + 1, 18, -194, G + 7, 18, 'bricks'); [w.fill(-199, G + 1, z, -199, G + 2, z, AIR) or w.door(-199, G + 1, z, 'east', 'spruce') for z in (15, 23)]; w.fill(-198, G + 6, 12, -194, G + 6, 27, 'spruce_planks')
    # control room
    f = w.frame(-198, G + 1, 12); f.fill(0, -1, 0, 4, -1, 5, 'oak_planks'); desk(f, 2, 0, 0, 'south', 'oak', ('oil_lamp',)); F.chair(f, 2, 0, 1, 'north', 'bentwood'); pc.put(f, 3.5, 1.05, .5, 'telephone', 0); pc.wall(f, 4, 1.7, 3, 'west', 'pegs', .9); pc.wall(f, 0, 1.8, 1, 'east', 'calendar'); f.painting(4, 1, 4, 'west', 'macondo:company_poster'); F.bench(f, 1, 0, 5, 'north', 3); put(f, 1.6, .5, 5.5, 'coffee_pot', 0); bulb(f, 2, 4, 2, 1, True); f.sign(0, 2, 4, ['电灯：公司的', '黑夜：公共的'], facing='east', wood='oak'); mat(f, 1, 1.6, 3.4, 3.4, 'brown', 'yellow', False)
    # ice room
    f = w.frame(-198, G + 1, 19); f.fill(0, -1, 0, 4, -1, 8, 'packed_ice'); f.fill(1, -1, 1, 3, -1, 7, 'bamboo_mosaic'); [f.fill(4, 0, z, 4, 1, z, 'blue_ice' if z % 2 else 'packed_ice') for z in (5, 6, 7, 8)]; f.fill(3, 0, 7, 3, 0, 8, 'packed_ice'); f.set(4, 2, 7, 'ice'); put(f, 1.6, 0, 6.4, 'ice_block', 90, .9); f.click(1.6, 0, 6.4, 'mac_ice', 1.8, 1.5); [f.set(x, 0, 0, S('water_cauldron', level=3) if x % 2 else S('powder_snow_cauldron', level=3)) for x in (0, 1, 2, 3)]; F.tool_rack(f, 2, 1, 0, 'south', 2, ('iron_pickaxe', 'shears', 'iron_hoe', 'iron_axe')); f.painting(0, 1, 6, 'east', 'macondo:ice_factory_poster'); hang(f, 1.5, 5, 3, 'fish_string', 90, scale=.7); hang(f, 3.4, 5, 2.4, 'fish_string', 90, scale=.7); F._d(f, .5, 0, 3.5, 'white_wool', (.8, .04, .8)); bulb(f, 2, 4, 3, 1, True); light(f, 2, 3, 7, 8); f.emit(2, .2, 5, 'cloud', (1.6, .05, 2.4), 0, 1, 9, 16); f.sign(4, 1, 2, ['冰', '给威士忌的', '不许摸'], facing='west', wood='spruce')
    # lines to the town, coal, fence of the yard
    wires(w, [(-209, 9), (-222, 9), (-238, 9), (-260, 8), (-283, 8), (-300, 8)]); [w.set(x, G + 1, z, 'coal_block') for x, z in ((-196, 31), (-197, 31), (-197, 32), (-198, 31))]; w.set(-197, G + 2, 31, 'coal_block'); w.set(-196, G + 1, 32, 'spruce_slab'); patch(w, -199, 29, -191, 35, ['gravel', 'coarse_dirt', 'andesite', 'gravel'], only=('grass_block',)); patch(w, -207, 8, -202, 10, CEMENT)


def tower(w):
    """Water tower by the gate, the first thing one sees over the palms."""
    c = w.frame(-200, G, -12); A.water_tank(c, 12, 3); c.fill(-3, 0, -3, 3, 0, 3, 'smooth_stone')
    for i, yaw in enumerate((0, 90, 180, 270)):
        r = math.radians(yaw); c.text(.5 - 3.62 * math.sin(r), 16.4, .5 + 3.62 * math.cos(r), 'C.B.M.', 6, yaw, color='#f6ead0', extra='{view_range:3f,Tags:["mac_board"]}')
    for x, z in ((-4, 0), (4, 0), (0, -4)): c.set(x, 14, z, S('light', level=13)); c.set(x, 13, z, S('spruce_slab', type='top')); c.set(x, 14, z, 'lantern')
    c.sign(2, 1, 4, ['水', '属于公司', '口渴', '属于您'], rot=0, wood='pale_oak'); [flora.shrub(w, x, G, z, 'fern') for x, z in ((-205, -14), (-196, -7), (-204, -8))]; [w.set(-206 + i, G + 1, -9, S('pale_oak_stairs', facing='south')) for i in range(2)]; flora.mango(w, -196, G, -18, .8)


def garage(w):
    x0, z0, x1, z1 = -229, 11, -211, 28; w.clear(x0 - 2, G + 1, z0 - 2, x1 + 2, G + 12, z1 + 2); w.fill(x0, G, z0, x1, G, z1, 'smooth_stone'); patch(w, x0 + 1, z0 + 1, x1 - 1, z1 - 1, ['light_gray_concrete', 'light_gray_concrete', 'light_gray_concrete', 'smooth_stone', 'andesite'], scale=2.6); [w.set(x0 + a, G, z0 + b, 'gray_concrete') for a, b in ((3, 5), (4, 5), (4, 8), (11, 6), (12, 7), (11, 8), (8, 13))]; w.walls(x0, G + 1, z0, x1, G + 5, z1, 'bamboo_planks'); w.walls(x0, G + 1, z0, x1, G + 1, z1, 'dark_prismarine')
    for x in (x0, -222, -215, x1):
        for z in (z0, z1): w.fill(x, G + 1, z, x, G + 6, z, 'stripped_mangrove_log')
    for z in (17, 22): [w.fill(x, G + 1, z, x, G + 6, z, 'stripped_mangrove_log') for x in (x0, x1)]
    w.walls(x0, G + 6, z0, x1, G + 6, z1, WHITE)
    for a in (-227, -220): w.fill(a, G + 1, z0, a + 3, G + 4, z0, AIR); w.fill(a, G + 5, z0, a + 3, G + 5, z0, 'stripped_mangrove_log[axis=x]'); [w.fill(q, G + 1, z0 - 1, q, G + 4, z0 - 1, S('dark_oak_trapdoor', facing='north', open=True)) for q in (a - 1, a + 4)]
    w.fill(-220, G + 1, z1, -217, G + 4, z1, AIR); w.fill(-220, G + 5, z1, -217, G + 5, z1, 'stripped_mangrove_log[axis=x]'); [w.fill(q, G + 1, z1 + 1, q, G + 4, z1 + 1, S('dark_oak_trapdoor', facing='south', open=True)) for q in (-221, -216)]
    w.clear(-213, G + 1, z0, -213, G + 2, z0); w.door(-213, G + 1, z0, 'south', 'mangrove')
    for z in (13, 14, 15, 19, 20, 24, 25, 26): w.fill(x0, G + 3, z, x0, G + 4, z, 'light_gray_stained_glass_pane'); w.fill(x1, G + 3, z, x1, G + 4, z, 'light_gray_stained_glass_pane')
    r = A.roof(w, [(x0 - 1, z0 - 1, x1 + 1, z1 + 1)], G + 7, 'zinc_rojo', .5, gables='ns', ridge=None, wear=.3)
    for sd, z in (('n', z0), ('s', z1)): A.roof_gables(w, r, sd, z, x0, x1, G + 7, 'bamboo_planks')
    for z in range(z0 + 3, z1, 4): w.fill(x0 + 1, G + 6, z, x1 - 1, G + 6, z, 'stripped_spruce_log[axis=x]')
    w.text(-219.5, G + 7.5, z0 - .06, '公 司 车 库', 3.6, 180, color='#7a1f1c', extra='{view_range:1.6f,Tags:["mac_board"]}')
    f = w.frame(x0 + 1, G + 1, z0 + 1)                                              # cells 0..16 x 0..15, floor at 0
    # pit under the black car
    f.fill(2, -3, 4, 3, -1, 8, AIR); f.fill(2, -4, 4, 3, -4, 8, 'polished_andesite'); f.walls(1, -3, 3, 4, -1, 9, 'stone_bricks'); f.fill(2, -3, 4, 3, -1, 8, AIR); [f.set(2, y, 8, S('ladder', facing='north')) for y in (-3, -2, -1)]; f.set(3, -3, 4, 'lantern'); f.set(3, -3, 8, 'barrel'); flat(f, 2.4, -2.96, 5.2, 'iron_nugget', .4); put(f, 3.3, -3, 6.4, 'signal_lamp', 0) ; pc.put(f, 3, 0, 5.6, 'car_black', 180); w.fill(x0 + 2, G, z0 + 10, x0 + 5, G, z0 + 10, 'smooth_stone')
    pc.put(f, 10, 0, 6.6, 'truck_company', 180); who(f, 4.6, 0, 9.3, 'mauricio_babilonia', 215); pc.put(f, 5.4, 0, 8.4, 'toolbox', 160)
    # benches and walls
    F.workbench(f, 2, 0, 15, 'north', 3); F.tool_rack(f, 6, 1, 15, 'north', 3); pc.put(f, 6.5, 0, 14.4, 'engine_stand', 180, .85); [pc.put(f, x, 0, z, 'tyre_stack', a) for x, z, a in ((.7, 12.6, 0), (.8, 11.2, 60), (15.6, 14.6, 200))]; f.set(0, 0, 0, 'barrel'); f.set(1, 0, 0, 'barrel'); f.set(0, 1, 0, 'barrel'); [f.fill(16, y, 9, 16, y, 11, S('spruce_slab', type='top')) for y in (0, 2)]; [pc.put(f, 16.4, 1.0, z, k, -90 + 180, s) for z, k, s in ((9.5, 'toolbox', .4), (10.6, 'desk_fan', .4))]; pc.put(f, 16.4, 3, 9.8, 'tyre_stack', 90, .3); f.set(15, 0, 12, 'cauldron'); f.set(14, 0, 15, 'spruce_planks'); f.set(13, 0, 15, 'spruce_planks'); put(f, 13.5, 1, 15.5, 'aeroplane_toy', 160, .3)
    for x, z in ((3, 2), (3, 12), (10, 2), (10, 13), (14, 6)): bulb(f, x, 4, z, 1, True)
    for x, z in ((3, 6), (10, 6), (6, 10)): light(f, x, 4, z, 12)
    f.painting(16, 1, 13, 'west', 'macondo:cinema_poster_b'); pc.wall(f, 0, 1.8, 14, 'east', 'calendar'); f.sign(5, 2, 0, ['进厂请先', '赶走蝴蝶'], facing='south', wood='spruce'); f.lectern(6, 0, 12, 'north', '修车记录', '学徒马·巴', ['布朗先生的橙色敞篷车：\n喇叭太响。\n狗不同意，狗跑了。', '十四号卡车：\n车厢里有香蕉，有蜘蛛。\n香蕉已送走。', '水箱里捞出黄蝴蝶\n二十二只。\n都活着。', '下午，有一位小姐来看车。\n她没有车。'])
    # his corner: a locker, a jar, a shirt, a cinema ticket
    g = w.frame(-215, G + 1, 12); g.fill(0, 0, 4, 3, 3, 4, 'bamboo_planks'); g.fill(-1 + 1, 0, 0, 0, 3, 4, 'bamboo_planks'); g.fill(0, 0, 2, 0, 1, 2, AIR); g.door(0, 0, 2, 'east', 'spruce'); g.clear(1, 0, 0, 3, 3, 3); g.set(3, 0, 3, 'spruce_planks'); g.set(3, 1, 3, 'glass'); [put(g, 3.5 + a, 1.3 + b, 3.5, 'butterfly_rest', q, .22) for a, b, q in ((-.1, .05, 20), (.12, .3, 140), (0, .5, 260))]; pc.wall(g, 2, 1.8, 3, 'north', 'pegs', .8); g.painting(3, 1, 1, 'west', 'macondo:cinema_poster_a'); bulb(g, 2, 2, 1, 0, True); put(g, 1.6, 0, 3.4, 'suitcase', 180, .5); flat(g, 2.6, .02, 1.6, 'paper', .3, 40); g.set(3, 0, 0, 'cauldron')
    # apron, pump, swarm
    way(w, -228, 8, -212, 10, CEMENT, False); patch(w, -222, 29, -214, 40, ['coarse_dirt', 'packed_mud', 'gravel', 'packed_mud'], only=('grass_block',)); w.fill(-230 + 1, G + 1, 9, -229, G + 2, 9, 'red_concrete'); w.set(-229, G + 3, 9, S('waxed_copper_bulb', lit=True)); w.set(-229, G + 4, 9, 'red_terracotta'); w.sign(-227, G + 1, 9, ['汽油', '只加公司车'], rot=8, wood='spruce'); w.set(-228, G + 1, 9, 'barrel')
    lamp(w, -210, 30); lamp(w, -223, 33); lamp(w, -213, 34)
    w.butterflies(-218.5, G + 5, 32, 14, 6); w.butterflies(-219.5, G + 13, 20, 10, 7)
    [put(w, x, y, z, 'butterfly_rest', a, .24) for x, y, z, a in ((-224.4, G + 2.9, 21.2, 30), (-218.6, G + 4.2, 17, 200), (-213.4, G + 2.1, 27.4, 80), (-226.6, G + 1.0, 26.4, 140), (-222.5, G + 1.02, 12.6, 0))]


def rainlab(w):
    """Laboratory of artificial rain: a white drum under a copper dome.  It rains on this roof and nowhere else in town."""
    cx, cz = -325, -110; c = w.frame(cx, G, cz); R = 6
    def ring_(r0, r1): return lambda x, y, z: (np.hypot(x, z) <= r1 + .3) & (np.hypot(x, z) > r0 + .3)
    c.shape(-8, 0, -8, 8, 0, 8, lambda x, y, z: np.hypot(x, z) <= 8.3, 'smooth_stone'); c.shape(-8, 1, -8, 8, 16, 8, lambda x, y, z: np.hypot(x, z) <= 8.3, AIR); c.shape(-7, 1, -7, 7, 1, 7, ring_(6, 7), 'polished_andesite'); c.shape(-7, 2, -7, 7, 6, 7, ring_(6, 7), 'smooth_quartz'); c.shape(-7, 1, -7, 7, 1, 7, lambda x, y, z: np.hypot(x, z) <= 6.3, 'polished_blackstone'); c.shape(-7, 1, -7, 7, 1, 7, lambda x, y, z: np.hypot(x, z) <= 5.3, lambda x, y, z: np.where((np.floor(np.degrees(np.arctan2(z, x)) / 22.5) + np.floor(np.hypot(x, z) / 2)) % 2 == 0, S('light_blue_terracotta'), S('smooth_quartz')))
    A.dome(c.frame(0, 6, 0), 6, 'cal_verde', 1, ('weathered_copper',) * 7, True, False); y = c.top(0, 0); c.fill(0, y - 3, 0, 0, y, 0, AIR); [c.set(a, yy, 0, AIR) for a in (-1, 1) for yy in range(y - 3, y + 1) if c.name(a, yy, 0) == 'iron_bars']; [c.set(0, yy, a, AIR) for a in (-1, 1) for yy in range(y - 3, y + 1) if c.name(0, yy, a) == 'iron_bars']; y = c.top(0, 0); c.fill(0, y + 1, 0, 0, y + 3, 0, 'waxed_weathered_lightning_rod[facing=up]'); f = c.frame(0, 2, 0)          # floor block y 1, stand at y 2
    for a in range(8):
        t = a * math.pi / 4 + math.pi / 8; x, z = round(7 * math.cos(t)), round(7 * math.sin(t))
        for y in (3, 4, 5): c.set(x, y, z, 'light_blue_stained_glass_pane') if c.name(x, y, z) == 'smooth_quartz' else None
        x, z = round(8.4 * math.cos(t)), round(8.4 * math.sin(t)); c.fill(x, 1, z, x, 9, z, 'andesite_wall'); c.set(x, 10, z, S('waxed_oxidized_lightning_rod', facing='up')); c.set(x, 1, z, 'polished_andesite')
    c.fill(7, 2, -1, 7, 4, 1, AIR); c.fill(6, 2, -1, 8, 4, 1, AIR); c.fill(7, 5, -1, 7, 5, 1, 'smooth_quartz'); [c.fill(7, 2, z, 7, 4, z, 'smooth_quartz') for z in (-1, 1)]; c.door(7, 2, 0, 'west', 'pale_oak'); c.set(7, 4, 0, 'light_blue_stained_glass_pane'); c.fill(8, 1, -1, 8, 1, 1, S('smooth_quartz_stairs', facing='west')); c.fill(6, 1, -1, 7, 1, 1, 'polished_andesite')
    # inside: the apparatus, a square of garden that has had enough
    f.fill(-1, -1, -1, 1, -1, 1, 'moss_block'); f.walls(-2, -1, -2, 2, -1, 2, 'smooth_stone'); f.set(0, 0, 0, 'fern'); f.set(1, 0, 0, 'brown_mushroom'); f.set(-1, 0, 1, 'red_mushroom'); f.set(1, 0, 1, 'fern'); f.set(-1, 0, -1, 'moss_carpet')
    f.fill(0, 5, 0, 0, 7, 0, 'waxed_weathered_copper_grate'); [f.set(a, 5, b, S('waxed_weathered_cut_copper_stairs', facing=k, half='top')) for a, b, k in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south'))]; f.emit(.5, 4.6, .5, 'falling_water', (.7, 0, .7), 0, 3, 3, 24); f.emit(.5, 4.8, .5, 'cloud', (.8, .1, .8), 0, 1, 11, 20)
    pc.put(f, -3.6, 0, -2.6, 'cloud_jar', 0, 1); pc.put(f, 3.4, 0, -3.2, 'gauge_panel', -40, .62); f.fill(-3, 0, 4, 1, 0, 4, S('pale_oak_slab', type='top')); [put(f, -2.4 + i * 1.05, 1, 4.5, n, 180, s) for i, (n, s) in enumerate((('alembic', .6), ('retort_stand', .55), ('compass_box', .32), ('book_stack', .34)))]; [F.shelf(f, x, 1, 5, 'north', it, 'pale_oak') for x, it in ((-2, [F.bottle(0x9FC4DC)] * 3), (-1, [F.bottle(0x7FA9C6)] * 3), (0, [F.bottle(0x9FC4DC), 'glass_bottle', F.bottle(0x5F8CB0)]))]; f.sign(2, 0, 4, ['周一的雨', '周二的雨', '周三的雨', '（样品）'], rot=8, wood='pale_oak')
    desk(f, -1, 0, -5, 'south', 'pale_oak', ('oil_lamp',)); F.chair(f, -1, 0, -4, 'north', 'bentwood'); f.lectern(3, 0, 3, 'west', '人工降雨日志', '雨水科', ['第一次试验：\n云来了，看了看，走了。', '第二次试验：\n下了十一分钟。\n大家鼓掌。', '第三次试验：\n下起来了。\n关不掉。', '布朗先生说：\n先这样吧。']); [put(f, x, 0, z, 'umbrella', a, .55) for x, z, a in ((-4.4, 1.2, 0), (4.2, .8, 40)) if x < 0]; put(f, 4.6, 0, 1.8, 'umbrella_closed', 0); [None]; who(f, 2.2, 0, 1.6, 'townsman_b', 110, hat=False)
    for a in range(5): t = a * 1.2566 + .3; F._d(f, .5 + 4.4 * math.cos(t), 3.4, .5 + 4.4 * math.sin(t), 'ochre_froglight', (.3, .4, .3), 0, bright=15); light(f, round(4 * math.cos(t)), 3, round(4 * math.sin(t)), 13)
    w.emit(cx + .5, G + 17, cz + .5, 'falling_water', (5, .2, 5), 0, 14, 2, 70); w.emit(cx + .5, G + 18.5, cz + .5, 'cloud', (4, .4, 4), 0, 3, 8, 70); w.sound_spot(cx, G + 8, cz, 'place.rain_zinc', 600, 18, .8)
    [A.puddle(w, cx + a, cz + b, 1.5, G) for a, b in ((11, 3), (9, -9), (-10, 6), (4, 11), (10, 9))]; path(w, [(-316, -110), (-307, -110)], 2, ['calcite', 'gravel', 'calcite']); w.sign(-314, G + 1, -112, ['人工降雨', '实验室', '出门带伞', '进门也带'], rot=12, wood='pale_oak'); lamp(w, -313, -107)


# ================================================================== the workers' side, the meadow
def shack(w, x0, z0, n, seed):
    """Barrack on posts: n rooms of 4 x 4 over an open hammock floor, gallery to the north, zinc roof.  Returns the room frames."""
    L = n * 5; x1, z1 = x0 + L, z0 + 5; B = 'acacia_log'; F_ = G + 4; out = []; w.clear(x0 - 2, G + 1, z0 - 4, x1 + 2, G + 12, z1 + 2)
    for x in range(x0, x1 + 1, 5):
        for z in (z0 - 2, z0, z1): w.set(x, G + 1, z, 'cobblestone_wall'); w.fill(x, G + 2, z, x, G + 3, z, 'stripped_spruce_log' if z != z0 - 2 else 'spruce_fence')
    w.fill(x0, F_, z0 - 2, x1, F_, z1, 'spruce_planks'); w.replace(x0, F_, z0 - 2, x1, F_, z1, 'spruce_planks', 'oak_planks', .2); w.walls(x0, F_ + 1, z0, x1, F_ + 3, z1, B); w.replace(x0, F_ + 1, z0, x1, F_ + 3, z1, B, 'pale_oak_log', .16)
    for i in range(n + 1): x = x0 + i * 5; w.fill(x, F_ + 1, z0, x, F_ + 3, z1, B); w.fill(x, F_ + 1, z0 - 2, x, F_ + 3, z0 - 2, 'spruce_fence')
    for x in range(x0, x1 + 1): w.is_air(x, F_ + 1, z0 - 2) and w.set(x, F_ + 1, z0 - 2, 'spruce_fence')
    w.fill(x0, F_ + 4, z0 - 2, x1, F_ + 4, z1, 'spruce_planks'); A.roof(w, [(x0 - 1, z0 - 3, x1 + 1, z1 + 1)], F_ + 4, 'zinc_rojo', .5, ridge=None, wear=.8)
    for i in range(n):
        x = x0 + i * 5 + 1; w.fill(x, F_ + 1, z0 + 1, x + 3, F_ + 3, z1 - 1, AIR); d = x + 1 + (i + seed) % 2; w.door(d, F_ + 1, z0, 'south', 'spruce', open=(i + seed) % 3 == 1); w.set(d, F_ + 3, z0, S('spruce_trapdoor', facing='north', open=True)); w.set(x + 2, F_ + 2, z1, S('spruce_trapdoor', facing='south', open=True)); out.append(w.frame(x, F_ + 1, z0 + 1))
    for i in range(4): w.set(x1 + 1 + i, F_ - i, z0 - 1, S('spruce_stairs', facing='west'))
    for i in range(4): w.set(x1 + 1 + i, F_ - i + 1, z0 - 2, 'spruce_fence'); w.set(x1 + 1 + i, F_ - i, z0 - 2, 'spruce_fence')
    w.set(x1, F_ + 1, z0 - 1, AIR)
    for x in (x0 + 2, x0 + 12, x1 - 3): w.set(x, F_ + 3, z0 - 1, S('lantern', hanging=True))
    # hammocks in two tiers under the floor
    for i in range(n):
        for z in (z0 + 1, z0 + 3):
            for y in ((.1, 1.25) if (i + z + seed) % 3 else (.4,)): F.hammock(w, x0 + i * 5 + 2, G + 1, z, 'south', 'white' if (i + z) % 2 else 'red', 4.4) if y < .3 else w.prop(x0 + i * 5 + 3, G + 1 + y + 1.01, z + .5, 'hammock_white' if (i + z) % 2 else 'hammock_red', (1.46, 1, 1), 0)
        light(w, x0 + i * 5 + 2, G + 3, z0 + 2, 7)
    return out


def barracks(w):
    patch(w, -341, 39, -236, 67, ['rooted_dirt', 'packed_mud', 'packed_mud', 'coarse_dirt', 'packed_mud', 'packed_mud'], scale=5, seed=31); w.clear(-341, G + 1, 39, -236, G + 4, 67); r = w.rng
    for x, z in ((-326, 44), (-308, 49), (-283, 46), (-262, 50), (-298, 41), (-275, 41), (-333, 51)): A.puddle(w, x, z, 1.8, G)
    a = shack(w, -338, 56, 4, 0); b = shack(w, -311, 56, 4, 1); c = shack(w, -284, 56, 4, 2)
    CF.bunks(w, a + b + c)
    # yard: kitchen roof, one latrine and its queue, one tap, washing, the pay table
    for x in (-303, -297):
        for z in (43, 47): w.fill(x, G + 1, z, x, G + 3, z, 'spruce_fence')
    A.roof(w, [(-304, 42, -296, 48)], G + 4, 'zinc_rojo', .5, ridge=None, wear=.9); [w.set(x, G + 1, 45, 'mud_bricks') for x in (-302, -301, -299)]; [w.set(x, G + 2, 45, 'campfire[signal_fire=false,lit=true]') for x in (-302, -299)]; F.pot(w, -300.5, G + 2, 45.5, .8); w.set(-300, G + 1, 45, 'cauldron'); F.table(w, -300, G + 1, 47, 'south', 3, 1, 'spruce', 'trestle'); [put(w, x, G + 2.05, 47.5, n, 0, s) for x, n, s in ((-300.8, 'bread_basket', .5), (-299.6, 'fish_string', .01), (-299.2, 'soup_tureen', .3)) if s > .1]; who(w, -300.4, G + 1, 43.8, 'worker_woman', 0, hat=False); w.emit(-301.5, G + 4.4, 45.5, 'campfire_cosy_smoke', (.2, .1, .2), .005, 1, 12, 50)
    c_ = w.frame(-270, G, 44); c_.fill(0, 1, 0, 2, 3, 2, 'acacia_log'); c_.fill(1, 1, 1, 1, 2, 1, AIR); c_.set(1, 1, 0, AIR); c_.set(1, 2, 0, AIR); c_.door(1, 1, 0, 'south', 'spruce'); c_.fill(0, 4, 0, 2, 4, 2, 'waxed_exposed_cut_copper_slab'); c_.set(1, 1, 1, 'spruce_slab'); c_.set(1, 3, 1, 'light[level=6]'); c_.sign(2, 2, -1, ['厕所：一间', '人数：五十', '节日：同上'], facing='north', wood='spruce')
    for i, (x, k) in enumerate(((-268.4, 'worker'), (-267.2, 'worker_woman'))): who(w, x, G + 1, 42.4 + i % 2 * .3, k, 90, hand=False)
    w.fill(-288, G + 1, 47, -288, G + 2, 47, 'andesite_wall'); w.set(-287, G + 2, 47, S('tripwire_hook', facing='east')); w.set(-287, G + 1, 47, S('water_cauldron', level=1)); w.sign(-289, G + 1, 47, ['自来水', '（有时）'], rot=8, wood='spruce')
    for x, z in ((-322, 48), (-318, 48), (-314, 48)): put(w, x, G + .8, z + .5, 'sheets_line'); w.fill(-324, G + 1, 48, -324, G + 2, 48, 'spruce_fence'); w.fill(-312, G + 1, 48, -312, G + 2, 48, 'spruce_fence')
    F.table(w, -254, G + 1, 45, 'south', 3, 1, 'spruce'); [pc.put(w, x, G + 2.05, 45.5, 'voucher', x * 40) for x in (-254.4, -252.8)]; who(w, -253.5, G + 1, 47, 'townsman_a', 180); [who(w, x, G + 1, z, 'worker', 0, hand=False) for x, z in ((-253.6, 43.6), (-252.4, 42.4))]; w.sign(-250, G + 1, 45, ['发薪处', '（火腿券）', '找零：无'], rot=8, wood='spruce'); w.fill(-256, G + 1, 47, -256, G + 3, 47, 'spruce_fence'); w.set(-255, G + 3, 47, 'spruce_fence'); w.set(-255, G + 2, 47, S('lantern', hanging=True))
    for x, z in ((-330, 47), (-309, 45), (-280, 43), (-258, 53)): w.fill(x, G + 1, z, x, G + 4, z, 'spruce_fence'); w.set(x + 1, G + 4, z, 'spruce_fence'); w.set(x + 1, G + 3, z, S('lantern', hanging=True))
    for x in range(-339, -246, 2): w.set(x, G + 1, 53, S('spruce_slab')) if r.random() < .8 and w.name(x, G, 53) != 'water' else None; w.set(x + 1, G + 1, 53, S('oak_slab')) if r.random() < .6 and w.name(x + 1, G, 53) != 'water' else None
    [w.animal(x, G + 1, z, k, a, e) for x, z, k, a, e in ((-292.5, 50.5, 'chicken', 60, '{variant:"minecraft:warm"}'), (-291.2, 51.4, 'chicken', 200, '{variant:"minecraft:warm"}'), (-276.5, 51.5, 'pig', 120, '{variant:"minecraft:warm"}'), (-306.5, 52, 'chicken', 300, '{}'))]
    for x, z in ((-340, 41), (-237, 62), (-339, 65), (-243, 51)): flora.banana(w, x, G, z, 3)
    pass
    for x0, crop in ((-259, 'cassava'), (-251, 'maize'), (-244, 'beans')): flora.vegetables(w, x0, 57, x0 + 5, 65, crop)
    # south gate, for the ones who may come in between six and six
    [w.set(x, G + 1, 36, S('dark_oak_fence_gate', facing='south', open=x == -290)) for x in (-291, -290, -289)]; [w.fill(x, G + 1, 36, x, G + 4, 36, 'andesite_wall') for x in (-292, -288)]; w.fill(-292, G + 5, 36, -288, G + 5, 36, 'stripped_mangrove_log[axis=x]'); w.set(-290, G + 4, 36, S('lantern', hanging=True)); w.sign(-291, G + 5, 37, ['工人入口', '六点到六点', '请带影子', '出门查身'], facing='south', wood='spruce'); path(w, [(-290, 9), (-290, 35)], 2); path(w, [(-290, 37), (-290, 52)], 2, ['packed_mud', 'gravel', 'coarse_dirt'])


def meadow(w):
    """The deserted meadow behind the garage: high grass, a leaning fence, a bench of planks, Meme, and what follows him about."""
    b = (-232, 38, -191, 67); w.clear(b[0], G + 1, b[1], b[2], G + 3, b[3]); w.replace(b[0], G, b[1], b[2], G, b[3], ('coarse_dirt', 'podzol', 'rooted_dirt', 'dirt'), 'grass_block', .7)
    keep = np.zeros((1024, 1024), bool); [keep.__setitem__((slice(z - 1 + 512, z + 2 + 512), slice(x - 1 + 512, x + 3 + 512)), True) for x, z in [(-218, z) for z in range(37, 47)] + [(-218 + i, 46 + i // 2) for i in range(0, 14)]]
    flora.meadow(w, b, 1.5, keep=keep, trees=.12); path(w, [(-218, 37), (-218, 46), (-205, 52)], 2, ['packed_mud', 'coarse_dirt', 'packed_mud', 'rooted_dirt'])
    flora.guayacan(w, -209, G, 45, .9); who(w, -216.4, G + 1, 42.4, 'meme', 150); w.set(-216, G + 1, 44, 'lantern'); lamp(w, -214, 40, 3); [w.set(-212 + i, G + 1, 50, S('spruce_slab')) for i in range(3)]; put(w, -210.6, G + 1.5, 50.5, 'book_stack', 30, .3)
    w.butterflies(-215, G + 3.5, 47, 34, 8)
    r = w.rng
    for _ in range(60):
        x, z = int(r.integers(b[0], b[2])), int(r.integers(b[1], b[3]))
        if w.name(x, G, z) == 'grass_block' and w.name(x, G + 1, z) in ('air', 'short_grass'): w.set(x, G + 1, z, 'firefly_bush' if r.random() < .5 else 'wildflowers[flower_amount=4]')
    w.emit(-212, G + 2.5, 52, 'firefly', (12, 1.2, 9), 0, 3, 9, 48); w.emit(-245, G + 2.2, -42, 'firefly', (12, 1, 5), 0, 1, 14, 40)
    put(w, -224.5, G + 1, 55, 'bicycle', 60); w.sound_spot(-215, G + 3, 46, 'event.wings', 130, 12, .5)


# ================================================================== the western edge: the same town, afterwards
RUST = (('light_blue_concrete', 'light_blue_terracotta', .38, 3.4, 5), ('light_blue_terracotta', 'cyan_terracotta', .66, 2.6, 9), ('white_concrete', 'light_gray_concrete', .5, 3, 15), ('smooth_quartz', 'calcite', .45, 3, 19), ('prismarine_bricks', 'mossy_stone_bricks', .58, 2.4, 25), ('polished_diorite', 'diorite', .3, 3, 31), ('light_blue_terracotta', 'mossy_cobblestone', .78, 2, 37))


def dry_pool(w):
    """The pool again, block for block, years later: dry, cracked, and full of shoes.  A goldfish lies in the drain."""
    dx = -71; dz = -29; x0, z0, x1, z1 = -262 + dx, -60 + dz, -245 + dx, -51 + dz; v = w.view(x0 - 7, G - 4, z0 - 3, x1 + 6, G, z1 + 3); src = w.view(-271, G - 4, -63, -239, G, -48).copy(); w.clear(x0 - 7, G + 1, z0 - 3, x1 + 6, G + 3, z1 + 3)
    k = v.shape[2]; v[...] = src[:, :, -k:]; ax = x1 + 6 - k + 1; box = (ax, G - 4, z0 - 3, x1 + 6, G, z1 + 3); w.replace(*box, 'water', AIR)
    w.replace(*box, 'sea_lantern', 'tuff'); [stain(w, box, (a,), b, at, sc, sd) for a, b, at, sc, sd in RUST]
    w.replace(*box, 'smooth_quartz_stairs', 'calcite'); r = w.rng
    X = [(x0 + 3.5, z0 + 3), (x0 + 5.2, z0 + 6), (x0 + 7.4, z0 + 2.4), (x0 + 9.2, z0 + 7), (x0 + 2.4, z0 + 8), (x0 + 11, z0 + 4), (x0 + 6.6, z0 + 4.6), (x0 + 8.8, z0 + 4.2), (x0 + 4.4, z0 + 1.4), (x0 + 10.4, z0 + 8.8), (x0 + 1.4, z0 + 5.2), (x0 + 7.2, z0 + 8.8)]
    for i, (x, z) in enumerate(X): pc.put(w, x, G - 2 + (.3 if i == 6 else 0), z, ('shoes_a', 'shoes_b', 'shoes_a', 'shoes_b', 'shoes_c')[i % 5], i * 47, .62)
    for i, (x, z) in enumerate(((x1 - 3.5, z0 + 3), (x1 - 1.4, z0 + 7), (x1 - 2.4, z0 + 5.4))): pc.put(w, x, G - 1, z, 'shoes_c' if i else 'shoes_b', i * 80, .55)
    for _ in range(26):
        x, z = int(r.integers(x0, x1 + 1)), int(r.integers(z0, z1 + 1)); y = G - 1 if x > x1 - 6 else G - 2
        if w.is_air(x, y, z) and not w.is_air(x, y - 1, z): w.set(x, y, z, ('leaf_litter[segment_amount=3]', 'leaf_litter[segment_amount=4]', 'moss_carpet', 'leaf_litter')[int(r.integers(4))])
    w.set(x0 + 1, G - 3, z0 + 1, AIR); w.set(x0 + 1, G - 4, z0 + 1, 'polished_andesite'); w.set(x0 + 1, G - 2, z0 + 1, S('iron_trapdoor', facing='south', half='bottom', open=True)); w.goldfish(x0 + 1.5, G - 2.7, z0 + 1.5)
    # what is left standing: springboard, one cabin, a parasol without cloth, a dead lamp
    w.fill(x0 - 2, G + 1, z0 + 4, x0 - 2, G + 2, z0 + 4, 'pale_oak_fence'); w.fill(x0 - 2, G + 3, z0 + 4, x0, G + 3, z0 + 4, S('pale_oak_slab')); b = w.frame(x1 + 3, G, z0 - 1); b.fill(0, 1, 0, 3, 3, 2, 'acacia_log'); b.fill(1, 1, 1, 2, 2, 1, AIR); b.set(0, 1, 1, AIR); b.set(0, 2, 1, AIR); b.door(0, 1, 1, 'east', 'mangrove', open=True); b.fill(0, 4, 0, 1, 4, 2, 'mangrove_slab'); b.set(2, 1, 1, S('pale_oak_stairs', facing='east')); pc.put(b, 1.6, 1, 1.4, 'shoes_c', 0, .3); b.set(3, 3, 1, AIR); b.set(1, 2, 1, S('soul_lantern', hanging=True))
    for x, z in ((x1 + 3, z1 + 1), (x0 + 6, z1 + 2)): w.fill(x, G + 1, z, x, G + 3, z, 'pale_oak_fence'); [w.set(x + a, G + 3, z + c, 'pale_oak_fence') for a, c in VEC.values()]
    [w.set(x, G + 1, z, k) for x, z, k in ((x0 + 9, z1 + 2, S('pale_oak_stairs', facing='east', half='top')), (x1 + 4, z0 + 5, 'short_grass'), (x0 - 1, z0 - 2, 'fern'), (x0 + 12, z0 - 2, 'fern'))]; w.sign(x1 + 5, G + 1, z1 - 2, ['泳池', '水：请自带', '鞋：请自取'], rot=12, wood='pale_oak')


def stain(w, q, old, new, at, scale, seed, low=99):
    """Swap `old` for `new` in soft blotches (noise above `at`), only up to `low` blocks above the bottom of the box."""
    v = w.view(*q); ys, zs, xs = np.mgrid[q[1]:q[1] + v.shape[0], q[2]:q[2] + v.shape[1], q[0]:q[0] + v.shape[2]]; m = w.names_mask(v, old) & (A.noise(xs, ys, zs, scale, seed) > at) & (ys < G + 4 + low); v[m] = S(new)


def ruin(w):
    """An empty bungalow where the telephone still rings.  The same plan as Mr Herbert's, seen from the other end of time."""
    c = w.frame(-312, G, -45, 3)
    h = house(c, ['--ww--v--ww---ww-', '-AAAAAA#BBBBBBBB-', 'wAAAAAA#BBBBBBBBw', 'wAAAAAA#BBBBBBBBw', '-AAAAAAdBBBBBBBB-', '-AAAAAA#BBBBBBBB-', '-##d######o#####-', '-CCCCCCCCCCC#EEE-', 'wCCCCCCCCCCC#EEEw', 'wCCCCCCCCCCCdEEEw', '-CCCCCCCCCCC#EEE-', '-CCCCCCCCCCC#EEE-', '-ww--GG---ww--v--'],
              {'A': ('grey', boards('spruce_planks', 'spruce_planks')), 'B': ('linen', check('polished_andesite', 'tuff')), 'C': ('cream', boards('spruce_planks', 'spruce_planks', border='dark_oak_planks')), 'E': ('white', check('tuff', 'smooth_stone'))},
              porch=[(-1, 2, 17, 4)], steps=[(5, 5, 'north', 2)], roof='rust', porch_posts='pale_oak_fence', shut='warped', part='linen', monitor=False, glow=None, transom='waxed_oxidized_copper_bulb')
    r = w.rng; X = lambda x, y, z: c.pt(x, y, z)
    # the roof first, then the paint, then the green
    ro = h.roof; hx, hz = 11, -8
    for x in range(-2, 19):
        for z in range(-14, 6):
            y = ro.at(x, z); d = math.hypot(x - hx, (z - hz) * 1.2)
            if y is not None and (d < 3.2 + r.random() or math.hypot(x - 3, z + 1) < 1.6): c.set(x, y, z, AIR); d < 3 and c.set(x, 8, z, AIR); d < 3 and c.name(x, 7, z).endswith('slab') and c.set(x, 7, z, AIR)
    a, b = X(-2, 0, -14), X(18, 0, 5); q = (min(a[0], b[0]), G + 1, min(a[2], b[2]), max(a[0], b[0]), G + 16, max(a[2], b[2]))
    stain(w, q, ('pale_oak_planks',), 'acacia_log', .62, 2.4, 3); stain(w, q, ('smooth_quartz', 'bone_block', 'smooth_sandstone', 'light_gray_terracotta'), 'mushroom_stem', .5, 3.2, 11); stain(w, q, ('mushroom_stem', 'smooth_quartz', 'stripped_oak_wood'), 'packed_mud', .8, 2.2, 17); stain(w, q, ('smooth_quartz', 'mushroom_stem', 'gray_terracotta'), 'mossy_stone_bricks', .84, 2., 23, 2); w.replace(*q, 'light_gray_stained_glass_pane', AIR, .7); w.replace(*q, 'spruce_planks', {'spruce_planks': 3, 'dark_oak_planks': 1, 'mossy_cobblestone': .3}, .25)
    for x, z in ((10, -8), (11, -8), (11, -7), (12, -9), (4, 3), (13, -2)): c.set(x, 3, z, AIR)
    # rooms: what nobody packed
    f, W, D = h.rooms['C']; f.set(4, 0, 2, 'barrel'); pc.put(f, 4.5, 1, 2.5, 'telephone', 200); f.click(4.5, 1, 2.5, 'mac_phone', .8, .8); f.sound_spot(4.5, 1.2, 2.5, 'event.telephone', 300, 26, 1.4); f.emit(4.5, 1.5, 2.5, 'note', (.2, .1, .2), 1, 1, 60, 14); F.chair(f, 5, 0, 3, 'west', 'bentwood', yaw=40); put(f, 1.6, 0, .9, 'wicker_rocking_chair', 20); f.set(8, 0, 0, 'cobweb'); f.set(0, 3, 0, 'cobweb'); [f.set(x, 0, z, 'leaf_litter[segment_amount=3]') for x, z in ((2, 3), (7, 1), (9, 3), (6, 4))]; f.sign(0, 1, 3, ['如有来电', '请说', '我们不在'], facing='east', wood='spruce'); light(f, 4, 2, 2, 7); f.pot(-1, 1, 1, 'dead_bush'); f.pot(0, 1, 5, 'dead_bush'); F.bookcase(f, 9, 0, 0, 'south', 3, 2, 'spruce', .9, False); pc.wall(f, 6, 1.6, 0, 'south', 'calendar'); [flat(f, x, .02, z, 'paper', .34, x * 60) for x, z in ((3.2, 1.6), (6.4, 3.4), (8.6, 2.3))]
    f, W, D = h.rooms['A']; F.bed_simple(f, 4, 0, 0, 'south', 'gray', 'gray', 'spruce'); f.set(1, 0, 0, 'cobweb'); put(f, 1.6, 0, 3.6, 'suitcase', 30); f.set(0, 0, 2, 'brown_mushroom'); f.set(5, 2, 0, 'vine[north=true]'); [f.set(x, 0, z, 'moss_carpet') for x, z in ((2, 2), (3, 2), (2, 3))]; put(f, 2.8, 0, 1.4, 'umbrella', 0, .5); light(f, 2, 2, 2, 6); pc.wall(f, 5, 1.7, 2, 'west', 'mirror_oval'); put(f, .6, 0, 4.4, 'chamberpot', 0)
    f, W, D = h.rooms['B']; [f.set(x, 0, z, k) for x, z, k in ((3, 2, 'fern'), (4, 1, 'short_grass'), (2, 1, 'moss_carpet'), (5, 3, 'brown_mushroom'), (1, 2, 'moss_carpet'), (6, 1, 'fern'))]; F.table(f, 1, 0, 3, 'south', 2, 1, 'spruce'); put(f, 1.5, 1.05, 3.5, 'butterfly_rest', 0, .26); f.painting(7, 1, 2, 'west', 'macondo:butterflies_case'); f.set(7, 2, 4, 'cobweb'); f.emit(4, 4, 2, 'dripping_water', (1.6, 0, 1.4), 0, 1, 15, 16); light(f, 4, 2, 2, 6)
    f, W, D = h.rooms['E']; f.set(2, 0, 1, 'smoker[facing=west,lit=false]'); f.set(2, 0, 2, 'cauldron'); pc.put(f, .5, 0, .5, 'fridge', 20); f.set(1, 0, 4, 'cobweb'); f.set(2, 0, 0, 'mossy_cobblestone'); light(f, 1, 2, 2, 6); put(f, .8, 0, 3.4, 'coffee_pot', 0)
    cells = []
    for t in range(-12, 3):
        for x, k in ((-2, 'east'), (18, 'west')):
            if r.random() < .5:
                n = int(r.integers(1, 5)); wx = -1 if x < 0 else 17
                for y in range(7, 7 - n, -1):
                    if not c.is_air(wx, y, t) and c.is_air(x, y, t) and c.name(wx, y, t) != 'warped_trapdoor': c.set(x, y, t, S('vine', **{k: True}))
    # the chain and the one who waited at the end of it
    c.fill(13, 1, 9, 13, 2, 9, 'spruce_fence'); [c.set(x, 1, z, S('iron_chain', axis=a)) for x, z, a in ((12, 9, 'x'), (11, 9, 'x'), (10, 9, 'x'))]; pc.put(c, 8.6, 1, 9.4, 'shepherd_bones', 100); c.sign(14, 1, 10, ['当心恶犬', '（曾经）'], rot=2, wood='pale_oak'); c.set(13, 1, 11, 'cauldron'); [c.set(x, 1, z, 'short_grass') for x, z in ((7, 8), (9, 11), (12, 11), (15, 8))]


def lost_car(w):
    """The dry fountain on the old axis of the avenue, and the orange car in a sea of wild pansies, one glove on its seat."""
    w.clear(-337, G + 1, -36, -325, G + 7, -24); A.fountain(w.frame(-331, G, -30), 4, 'white'); q = (-336, G - 1, -35, -326, G + 7, -25); w.replace(*q, 'water', AIR); w.replace(*q, 'smooth_quartz', {'calcite': 3, 'mossy_stone_bricks': 1, 'smooth_quartz': 2}, .6); w.replace(*q, 'lily_pad', AIR); [w.set(-331 + a, G, -30 + b, k) for a, b, k in ((2, 2, 'fern'), (-2, 1, 'short_grass'), (1, -2, 'leaf_litter'), (-1, 3, 'moss_carpet')) if w.set(-331 + a, G - 1, -30 + b, 'rooted_dirt') is None]
    for a, b in ((0, -1), (1, 0)): w.set(-331 + a, G + 3, -30 + b, AIR)
    cx, cz = -318, -28; r = w.rng; X, Z = np.meshgrid(np.arange(cx - 9, cx + 10), np.arange(cz - 8, cz + 9)); d = np.hypot((X - cx) / 9., (Z - cz) / 7.6) + (A.noise(X, 0 * X, Z, 2.5, 77) - .5) * .5; P = {'allium': 3, 'cornflower': 2, 'azure_bluet': 1, 'blue_orchid': 1, 'pink_petals[flower_amount=4]': 3, 'wildflowers[flower_amount=4]': 3, 'oxeye_daisy': .6, 'closed_eyeblossom': .4}
    m = (d < 1) & (r.random(X.shape) < .9); w.paint(X[d < 1], np.full((d < 1).sum(), G), Z[d < 1], 'grass_block'); w.paint(X[m], np.full(m.sum(), G + 1), Z[m], P, only=('air', 'short_grass', 'fern', 'azure_bluet', 'bush'))
    pc.put(w, cx + .5, G + 1, cz + .5, 'car_orange_ruin', 115); pc.put(w, cx + .82, G + 1.78, cz + .66, 'glove', 40, .46)
    for a, b, k in ((2, 0, 'allium'), (-2, 1, 'cornflower'), (0, 2, 'allium'), (-1, -2, 'rose_bush')): k == 'rose_bush' and w.tall(cx + a, G + 1, cz + b, 'lilac')
    for i, (a, b, y) in enumerate(((.9, .5, 1.95), (-.7, .2, 1.75), (.2, 1.1, 1.65), (-1.5, .7, 1.95), (1.4, -.1, 1.6))): F._d(w, cx + .5 + a, G + y, cz + .5 + b, ('allium', 'cornflower', 'pink_petals[flower_amount=4]', 'wildflowers[flower_amount=4]', 'allium')[i], .8, i * 70)
    w.emit(cx, G + 2.4, cz, 'firefly', (6, .8, 5), 0, 1, 12, 36); light(w, cx, G + 3, cz, 11); [w.set(cx + a, G + 1, cz + b, 'firefly_bush') for a, b in ((3, 2), (-3, -2), (4, -3))]
    # stumps of the palms, a bed frame in the grass, bath with ferns
    for x, z in ((-310, -36), (-323, -37), (-337, -37), (-323, -22), (-338, -21), (-311, -20)): w.fill(x, G + 1, z, x, G + 1 + (x * z) % 4, z, 'acacia_wood')
    flora.fallen_log(w, -330, G, -18, 9, 1); put(w, -334.5, G + 1, -62.5, 'bathtub', 40); w.set(-337, G + 1, -64, 'fern'); [flora.bush(w, x, G, z, 1) for x, z in ((-339, -98), (-336, -66), (-313, -66), (-340, -8), (-329, 6), (-338, 31), (-309, 34), (-327, 33), (-339, 12))]; flora.dead_tree(w, -335, G, 4); flora.dead_tree(w, -338, G, -75, .8); flora.guava(w, -331, G, 24)
    # the fence is down here; the bananas have come in
    for z in range(2, 12): w.fill(FX0, G + 1, z, FX0, G + 6, z, AIR); w.set(FX0, G, z, 'coarse_dirt')
    for x, z in ((-342, 3), (-341, 7), (-340, 10)): w.set(x, G + 1, z, 'iron_bars')
    [flora.banana(w, x, G, z, s) for x, z, s in ((-340, 5, 3), (-337, 9, 2), (-341, 19, 3), (-336, 15, 1))]
    [A.puddle(w, x, z, 1.7, G) for x, z in ((-338, -12), (-317, 7), (-334, -44), (-310, -70), (-333, 28), (-316, -96))]


def marks(w):
    w.mark('company_gate', -195.5, G + 1, -29.5, yaw=90, pitch=-6, title='香蕉公司', line='草坪是蓝的。燕子死在铁丝上。')
    w.mark('company_pool', -252.5, G + 1, -44.5, yaw=172, pitch=-5, title='公司的游泳池', line='星期六有舞会，火腿配菠萝。')
    w.mark('company_garage', -218.5, G + 1, 44.5, yaw=184, pitch=-10, title='公司车库', line='先看见黄蝴蝶，后看见他。')


# ================================================================== everything
PARTS = 'ground roads fence gate avenue herbert balloon hydrologist engineer agronomist clerks teacher doctor chaplain topographer mansion club pool tennis office exchange commissary hospital powerhouse tower garage rainlab barracks meadow dry_pool ruin lost_car marks'.split()


PLANTS = ('short_grass', 'fern', 'azure_bluet', 'bush', 'short_dry_grass', 'poppy', 'allium', 'cornflower', 'oxeye_daisy', 'dandelion', 'wildflowers', 'pink_petals', 'firefly_bush', 'red_tulip', 'white_tulip')
SOIL = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'farmland', 'packed_mud', 'muddy_mangrove_roots'}


def tidy(w):
    """Plants that a later path or floor pulled the soil away from: gone outdoors, on moss indoors.  Upper halves without a foot too."""
    v = w.view(X0, G - 2, Z0, X1, G + 14, Z1); m = w.names_mask(v, PLANTS)
    for y, z, x in zip(*np.nonzero(m)):
        X, Y, Z = x + X0, y + G - 2, z + Z0
        if w.name(X, Y - 1, Z) in SOIL and w.name(X, Y - 1, Z) != 'packed_mud': continue
        if Y == G + 1: w.set(X, Y, Z, AIR)
        else: w.set(X, Y - 1, Z, 'moss_block')
    for y, z, x in zip(*np.nonzero(w.names_mask(v, ('rose_bush', 'peony', 'lilac', 'tall_grass', 'large_fern', 'sunflower')))):
        X, Y, Z = x + X0, y + G - 2, z + Z0
        if bl.STATE_PROPS[w.get(X, Y, Z)]['half'] == 'upper' and w.name(X, Y - 1, Z) != w.name(X, Y, Z): w.set(X, Y, Z, AIR)


def build(w, only=None):
    """The whole town. `only`: names of parts for trying things out."""
    w.tag = 'company'; pc.build(); F.SKIP = .12; HOUSES.clear(); _PICK[:] = [0, 0]; DC._n[0] = 0; at = AT; at.clear()
    for p in PARTS:
        if only is None or p in only: LAMP[0] = CF.LAMPS.get(p, 'pendant'); n = len(HOUSES); globals()[p](w); at[p] = HOUSES[n:]
    CF.vaults(at); CF.rooms(w, at); CF.more(w, at); 'garage' in at and 'barracks' in at and CF.outside(w); CF.fuse(w, at); tidy(w); F.SKIP = 0.
    connect.join(w, (X0, 60, Z0, X1, 120, Z1)); DC.light_up(w)
