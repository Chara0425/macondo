"""Small tools shared by the buildings of the Street of the Turks: props on their feet, rooms carved out of solid walls, painted interiors, windows, stairs."""
import math
import sys

import numpy as np

from . import arch as A, furn as F, props_a as pa, props_b as pb, turks_props as T, turks_props2, turks_people, people as PP
from .blocks import S, IS_AIR
from .world import VEC, OPP

YAW = {'south': 0, 'west': 90, 'north': 180, 'east': 270}


# ------------------------------------------------------------------ props
KINDS = {'boxes': ('boxes', 'bundles', 'tins', 'bottlecrate', 'bookcrate'), 'laundry': ('laundry', 'basket_yarn', 'laundry', 'basket_fruit'), 'screen': ('screen', 'screen_wave', 'screen_leather'), 'washstand': ('washstand', 'washstand_wood')}


def P(c, x, y, z, name, yaw=0, k=None, on='floor', pitch=0, vr=None, extra=None):
    """A prop with its middle over (x, z). on='floor': stands on height y; 'ceiling': hangs from height y; 'wall': back against the wall plane through (x, z), foot at height y.
    Names of turks_props go without their prefix. yaw: 0 south, 90 west, 180 north, 270 east, or a facing."""
    if name == 'tabouret': name = ('tabouret', 'tabouret_b', 'tabouret_c')[int(abs(x * 7 + z * 13 + y)) % 3]                    # three kinds of coffee table
    if name in KINDS:                                                                                                                 # no two corners filled alike; Crespi keeps his hat boxes
        X, Y, Z = c.ptc(x, y, z); q = KINDS[name]; name = name if (name == 'boxes' and X > -6 and Z > -92) else q[int(abs(X) * 3 + abs(Z) * 5 + Y) % len(q)]
    n = 'turks_' + name if 'turks_' + name in T.ALL else name
    if isinstance(yaw, str): yaw = YAW[yaw]
    k = k or (T.ALL[n][1] if n in T.ALL else pa.ALL[n][1] if n in pa.ALL else pb.INFO[n][0])
    b, t = F._size(n); r = math.radians(yaw)
    y -= (b[4] if on == 'ceiling' else b[1]) * k
    if on == 'wall': d = -b[2] * k + .006; x -= math.sin(r) * d; z += math.cos(r) * d
    e = '{%s}' % (('view_range:%.2ff' % vr) if vr else '') if extra is None else extra
    c.prop(x, y, z, n, k, yaw + t, pitch, e)


def solid(c, *cells):
    """Invisible walls inside things made of displays."""
    for x, y, z in cells: c.set(x, y, z, 'barrier')


def lit(c, x, y, z, level=12):
    if c.is_air(x, y, z): c.set(x, y, z, S('light', level=level))


def lamp(c, x, y, z, name='lamp_red', k=None, level=14):
    """Hanging lamp from the ceiling whose underside is at height y (free point), with real light below it."""
    P(c, x, y, z, name, 0, k, 'ceiling'); lit(c, math.floor(x), int(math.floor(y - 1.2)), math.floor(z), level)


def lantern(c, x, y, z, hang=True, copper=False): c.set(x, y, z, S('lantern' if not copper else 'waxed_copper_lantern', hanging=hang))


# ------------------------------------------------------------------ rooms
def _al(b, ax):
    """Block with its grain along ax where it has one."""
    if '[' in b: return S(b)
    return S(b, axis=ax) if b.endswith(('_log', '_wood', '_stem', '_hyphae', 'bamboo_block')) else S(b)


class Room:
    def __init__(self, c, x0, z0, x1, z1, y, h): self.c, self.x0, self.z0, self.x1, self.z1, self.y, self.h = c, x0, z0, x1, z1, y, h

    def glow(self, level=7, step=3, y=None):
        """Weak invisible lights under the ceiling so that no corner is black."""
        y = self.y + self.h - 2 if y is None else y
        for x in range(self.x0 + 1, self.x1 + 1, step):
            for z in range(self.z0 + 1, self.z1 + 1, step): lit(self.c, x, y, z, level)
        return self


def room(c, x0, z0, x1, z1, y, h, wall='white_terracotta', dado=None, line=None, frieze=None, floor='spruce_planks', ceil='spruce_planks', beam=None, every=3, along=None, sides='nsew', corner=None):
    """Hollows out the free cells x0..x1, z0..z1 (y = first air layer, h clear height) and paints the walls round them.
    floor: block, or function(x, z) -> block, or 'tiles:<pattern>[:border]' (furn.tiles). beam: slab family or log under the ceiling, `every` cells, running along `along` ('x'|'z', default the short way)."""
    c.clear(x0, y, z0, x1, y + h - 1, z1)
    rows = [dado if (i == 0 and dado) else frieze if (i == h - 1 and frieze) else line if (i == 1 and line) else wall for i in range(h)]
    q = {'fn': sys._getframe(1).f_code.co_name, 'box': tuple(int(v) for v in c._box(x0, y, z0, x1, y, z1)), 'h': h, 'rows': rows}; have = c.w.__dict__.setdefault('_rooms', [])      # turks_walls.hang papers them at the end
    if q['box'] not in [r['box'] for r in have]: have.append(q)
    # a wall shared by two rooms keeps the paint of the finer one
    rank = 2 * bool(frieze) + bool(line) + 2 * (wall != 'packed_mud') + ('glazed' in (dado or '')); ring = c.w.__dict__.setdefault('_ring', {})
    cells = [(x, z0 - 1, 'x') for x in range(x0, x1 + 1) if 'n' in sides] + [(x, z1 + 1, 'x') for x in range(x0, x1 + 1) if 's' in sides] + [(x0 - 1, z, 'z') for z in range(z0, z1 + 1) if 'w' in sides] + [(x1 + 1, z, 'z') for z in range(z0, z1 + 1) if 'e' in sides]
    for x, z, ax in cells:
        for i, b in enumerate(rows):
            q = c.pt(x, y + i, z)
            if b is not None and rank > ring.get(q, -1): ring[q] = rank; c.set(x, y + i, z, _al(b, ax))
    if corner:
        for X, q in ((x0 - 1, 'w'), (x1 + 1, 'e')):
            for Z, r in ((z0 - 1, 'n'), (z1 + 1, 's')):
                if q in sides and r in sides: c.fill(X, y, Z, X, y + h - 1, Z, corner)
    pave(c, x0, z0, x1, z1, y - 1, floor)
    if ceil: c.fill(x0, y + h, z0, x1, y + h, z1, _al(ceil, 'x'))
    if beam:
        beam = {'stripped_spruce_log': 'dark_oak' if 'dark_oak' not in (ceil or '') else 'spruce', 'stripped_dark_oak_log': 'dark_oak' if 'dark_oak' not in (ceil or '') else 'spruce', 'stripped_mangrove_log': 'mangrove'}.get(beam, beam)
        ax = along or ('x' if x1 - x0 <= z1 - z0 else 'z'); a0, a1 = (z0, z1) if ax == 'x' else (x0, x1)
        s = S(beam + '_slab', type='top') if beam + '_slab' in _names() else _al(beam, ax)
        o = ((a1 - a0) % every) // 2
        for t in range(a0 + o, a1 + 1, every): c.fill(x0, y + h - 1, t, x1, y + h - 1, t, s) if ax == 'x' else c.fill(t, y + h - 1, z0, t, y + h - 1, z1, s)
    return Room(c, x0, z0, x1, z1, y, h)


def _names():
    from .blocks import BLOCK_PROPS
    return BLOCK_PROPS


def pave(c, x0, z0, x1, z1, y, floor):
    if callable(floor):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): c.set(x, y, z, floor(x - x0, z - z0, x1 - x, z1 - z))
    elif floor.startswith('tiles:'):
        q = floor.split(':'); F.tiles(c, x0, z0, x1, z1, y, q[1], q[2] if len(q) > 2 else None)
    else: c.fill(x0, y, z0, x1, y, z1, _al(floor, 'x' if x1 - x0 > z1 - z0 else 'z'))


def checker(a, b, border=None, size=1):
    return lambda x, z, X, Z: border if border and min(x, z, X, Z) == 0 else (a if (x // size + z // size) % 2 else b)


def framed(field, border, line=None):
    """Boards with a border and an inner line."""
    def f(x, z, X, Z):
        e = min(x, z, X, Z); return border if e == 0 else line if (line and e == 1) else field
    return f


def diamond(a, b, d, border=None):
    """Big tiles with small dark ones where four meet."""
    return lambda x, z, X, Z: border if border and min(x, z, X, Z) == 0 else d if (x % 3 == 0 and z % 3 == 0) else (a if (x // 3 + z // 3) % 2 else b)


def mould(c, x0, y0, z0, x1, y1, z1, k=.35, palette=('green_terracotta', 'moss_block', 'mossy_cobblestone', 'mud_bricks', 'packed_mud'), only=None):
    """Damp climbing up walls and floors in soft patches, thickest at the foot. Changes plain wall blocks only."""
    from . import blocks as bl
    ys, zs, xs = np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1]; X, Y, Z = A._wpts(c, xs, ys, zs)
    t = A.noise(X, Y, Z, (2.8, 2.2, 2.8), 77) * .8 + A.noise(X, Y, Z, 1.2, 78) * .2 - .10 * (ys - y0)
    for x, y, z, q in zip(xs.ravel(), ys.ravel(), zs.ravel(), t.ravel()):
        n = c.name(int(x), int(y), int(z))
        if q > 1 - k and (n in only if only else n.endswith(('terracotta', '_planks', '_wood', 'plaster', '_stem', 'smooth_quartz', 'sandstone', 'bone_block', 'clay')) and 'glazed' not in n): c.set(int(x), int(y), int(z), palette[int((q - 1 + k) / k * 2.2 * len(palette)) % len(palette)])


# ------------------------------------------------------------------ openings
def gap(c, x0, z0, x1, z1, y, h=2, floor=None):
    """Hole through a wall."""
    c.clear(x0, y, z0, x1, y + h - 1, z1)
    if floor: c.fill(x0, y - 1, z0, x1, y - 1, z1, floor)


def idoor(c, x, y, z, facing, kind='spruce', open=True, hinge='left', over=None, w=1, depth=1, floor=None):
    """Inner door: x, z = the cell of the (left) leaf; the wall may be `depth` thick (behind the leaf in `facing`). over: block above the leaf."""
    dx, dz = VEC[facing]; rx, rz = -dz, dx                                 # to the right when walking in
    for i in range(w):
        for d in range(depth):
            X, Z = x + rx * i + dx * d, z + rz * i + dz * d; c.clear(X, y, Z, X, y + 1, Z); over and c.set(X, y + 2, Z, over)
            if floor: c.set(X, y - 1, Z, floor)
        c.door(x + rx * i, y, z + rz * i, facing, kind, hinge='left' if (i == 0 and w > 1) else 'right' if w > 1 else hinge, open=open)


def archway(c, x0, x1, z, y, h, trim='smooth_quartz', axis='x', depth=1):
    """Round-headed opening in a wall at z (axis x) or x = z (axis z), 2 or more wide."""
    fs = trim.rstrip('s') + '_stairs' if trim.rstrip('s') + '_stairs' in _names() else trim.replace('_planks', '') + '_stairs'
    for d in range(depth):
        if axis == 'x': c.clear(x0, y, z - d, x1, y + h - 1, z - d); c.set(x0, y + h - 1, z - d, S(fs, facing='west', half='top')); c.set(x1, y + h - 1, z - d, S(fs, facing='east', half='top'))
        else: c.clear(z - d, y, x0, z - d, y + h - 1, x1); c.set(z - d, y + h - 1, x0, S(fs, facing='north', half='top')); c.set(z - d, y + h - 1, x1, S(fs, facing='south', half='top'))


def showwin(f, u, w, y=2, h=4, trim='quartz', wood='dark_oak', glass='glass_pane', fan='yellow_stained_glass_pane', deck=True, sill=True):
    """Shop window in the facade frame f (wall z=0, second layer z=-1 becomes the deck of the display)."""
    f.clear(u, y, -1, u + w - 1, y + h - 1, 0); f.fill(u, y, 0, u + w - 1, y + h - 1, 0, glass); q = A.fam(trim)
    f.fill(u, y + h - 2, 0, u + w - 1, y + h - 1, 0, fan); f.set(u, y + h - 1, 0, S(q.st, facing='west', half='top')); f.set(u + w - 1, y + h - 1, 0, S(q.st, facing='east', half='top'))
    if deck: f.fill(u, y, -1, u + w - 1, y, -1, S(wood + '_slab'))
    if sill: f.fill(u, y - 1, 1, u + w - 1, y - 1, 1, S(q.st, facing='north', half='top'))


def window_in(f, u, y, w, h, depth=2):
    """Opens the inner layers behind a window that arch.py drew in the outer layer."""
    f.clear(u, y, -(depth - 1), u + w - 1, y + h - 1, -1)


def steps(c, x, y, z, dir, n, block='spruce_stairs', w=1, fill=None, head=3, rail=None):
    """Straight stair: first step at (x, y, z), climbing towards `dir`, w wide to the right. Clears the head room, fills below with `fill`."""
    dx, dz = VEC[dir]; rx, rz = -dz, dx
    for i in range(n):
        for j in range(w):
            X, Z = x + dx * i + rx * j, z + dz * i + rz * j
            c.clear(X, y + i, Z, X, y + i + head, Z); c.set(X, y + i, Z, S(block, facing=dir))
            if fill and i: c.fill(X, y, Z, X, y + i - 1, Z, fill)


def mass(c, x0, z0, x1, z1, y0, y1, s='packed_mud'): c.fill(x0, y0, z0, x1, y1, z1, s)


def shelves(c, x0, x1, y, z, face, things, wood='spruce', rows=1, gap=1, fill=.9):
    """Rows of real shelf blocks along x (face north/south) or along z (face east/west; then x0..x1 is z and z is x)."""
    r = c.w.rng
    for j in range(rows):
        for u in range(x0, x1 + 1):
            it = [things[int(r.integers(len(things)))] if r.random() < fill else None for _ in range(3)]
            F.shelf(c, *((u, y + j * (1 + gap), z) if face in ('north', 'south') else (z, y + j * (1 + gap), u)), face, it, wood)


def person(c, x, y, z, id, yaw=0, **k): turks_people.put(c, x, y, z, id, yaw=yaw, **k)


def book(c, x, y, z, facing, title, author, pages): c.lectern(x, y, z, facing, title, author, pages)


def sign(c, x, y, z, facing, lines, wood='dark_oak', color='white', glow=True): c.sign(x, y, z, lines, facing=facing, wood=wood, color=color, glow=glow)


def gables(c, ro, ends, a, b, y, paint, sch=None, wear=.4):
    """Closes gable ends: ends = ((side, line), ...). paint: a block, or a wall style of arch.wall with its scheme."""
    for s, line in ends: A.roof_gables(c, ro, s, line, a, b, y, (lambda q, *r, s=s: A.wall(q, *r, paint, sch, wear, s, plinth=0)) if sch else paint)


def outer(c, x0, z0, x1, z1, y0, h, out, style, sch, wear):
    """Paints the outside of a wall that is only one block thick once more, after the rooms: what can be seen from outside belongs to the outside. Doors, windows and holes stay."""
    keep = {}
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            for y in range(y0, y0 + h):
                n = c.name(x, y, z)
                if n in ('air', 'light') or n.endswith(('_door', '_trapdoor', '_stairs', '_slab', '_pane', '_bars', '_glass', '_fence', '_gate')): p = c.pt(x, y, z); keep[p] = (c.w._get(*p), c.w.be.get(p))
    A.wall(c, x0, z0, x1, z1, y0, h, style, sch, wear, out)
    for p, (sid, data) in keep.items(): c.w._put(*p, sid, data)
