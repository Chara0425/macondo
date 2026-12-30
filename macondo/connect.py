"""Joins what the game normally joins when a player places blocks: fences, walls, panes, stair corners, redstone dust.
Run once over a region after building. Also a checker for things that would pop off or flow away in the game."""
import numpy as np

from . import blocks as bl
from . import models
from .blocks import STATE_NAME as NM, STATE_PROPS as PR, S

_B = models.bake()
_FULL = _B['fullface']                 # [state][down, up, north, south, west, east]
_D = {'north': (0, -1, 2), 'south': (0, 1, 3), 'west': (-1, 0, 4), 'east': (1, 0, 5)}
_OPPI = {2: 3, 3: 2, 4: 5, 5: 4}
_OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}

_NOCONN = ('leaves', 'shulker_box')


def _sturdy(s, side):
    n = NM[s]
    if n is None: return False
    if n.endswith(_NOCONN) or n in ('barrier', 'pumpkin', 'carved_pumpkin', 'jack_o_lantern', 'melon'): return False
    if n.endswith('glass') or n == 'ice': return True                       # full cubes with see-through pictures
    if n.endswith('_stairs'):
        f, sh = PR[s]['facing'], PR[s]['shape']
        if sh == 'straight': return {2: 'north', 3: 'south', 4: 'west', 5: 'east'}[side] == f
        return bool(sh.startswith('inner') and {2: 'north', 3: 'south', 4: 'west', 5: 'east'}[side] == f)
    return bool(_FULL[s, side])


_is_fence = bl.ids_where(lambda n, p: n.endswith('_fence'))
_is_gate = bl.ids_where(lambda n, p: n.endswith('_fence_gate'))
_is_wall = bl.ids_where(lambda n, p: n.endswith('_wall') and 'up' in p)
_is_pane = bl.ids_where(lambda n, p: n.endswith('_pane') or n.endswith('bars'))
_is_stair = bl.ids_where(lambda n, p: n.endswith('_stairs'))
_is_wire = bl.ids_where(lambda n, p: n == 'redstone_wire')
_is_trip = bl.ids_where(lambda n, p: n == 'tripwire')
_todo = _is_fence | _is_wall | _is_pane | _is_stair | _is_wire | _is_trip | _is_gate


def hang(w):
    """Doors lie in one plane with the open panel above them, and the leaves of a pair have their hinges on the outside."""
    a = w.a; H, D, W = a.shape; is_door = bl.ids_where(lambda n, p: n.endswith('_door')); left = {'north': (0, -1), 'west': (1, 0), 'south': (0, 1), 'east': (-1, 0)}; other = {'left': 'right', 'right': 'left'}; turned = 0         # left: (dz, dx) of the neighbour on the left of whoever walks in
    low = [(y, z, x) for y in range(H - 2) for z, x in zip(*np.nonzero(is_door[a[y]])) if PR[a[y, z, x]]['half'] == 'lower' and is_door[a[y + 1, z, x]]]
    def leaf(y, z, x, **props): [a.__setitem__((k, z, x), bl.with_props(int(a[k, z, x]), **props)) for k in (y, y + 1)]
    for y, z, x in low:
        t, p = int(a[y + 2, z, x]), PR[a[y, z, x]]
        if NM[t].endswith('_trapdoor') and PR[t]['open'] == 'true' and PR[t]['facing'] == _OPP[p['facing']]: leaf(y, z, x, facing=PR[t]['facing'], hinge=other[p['hinge']]); turned += 1
    for y, z, x in low:
        p = PR[a[y, z, x]]; dz, dx = left[p['facing']]; q = PR[a[y, z + dz, x + dx]] if is_door[a[y, z + dz, x + dx]] else {}
        if q.get('facing') == p['facing'] and q['half'] == 'lower' and (q['hinge'], p['hinge']) == ('right', 'left'): leaf(y, z, x, hinge='right'); leaf(y, z + dz, x + dx, hinge='left'); turned += 2
    return turned


def join(w, box=None):
    """Fix connections inside box (x0,y0,z0,x1,y1,z1), or everywhere."""
    a = w.a
    H, D, W = a.shape
    if box:
        x0, y0, z0, x1, y1, z1 = box[0] - w.X0, box[1] - w.Y0, box[2] - w.Z0, box[3] - w.X0, box[4] - w.Y0, box[5] - w.Z0
        x0, y0, z0, x1, y1, z1 = max(x0, 0), max(y0, 0), max(z0, 0), min(x1, W - 1), min(y1, H - 1), min(z1, D - 1)
    else: x0, y0, z0, x1, y1, z1 = 0, 0, 0, W - 1, H - 1, D - 1
    pts = []
    for y in range(y0, y1 + 1):
        zz, xx = np.nonzero(_todo[a[y, z0:z1 + 1, x0:x1 + 1]])
        pts.append(np.stack([np.full(len(zz), y), zz + z0, xx + x0], 1))
    pts = np.concatenate(pts) if pts else np.zeros((0, 3), int)
    st = _is_stair[a[pts[:, 0], pts[:, 1], pts[:, 2]]]
    g = lambda y, z, x: int(a[y, z, x]) if 0 <= y < H and 0 <= z < D and 0 <= x < W else 0
    # stairs first: other blocks look at their final shape
    new = []
    for y, z, x in pts[st]:
        if (int(x) + w.X0, int(y) + w.Y0, int(z) + w.Z0) in w.fixed: continue
        s = g(y, z, x); p = PR[s]; f, h = p['facing'], p['half']
        def same(nz, nx, need=None):
            n = g(y, nz, nx)
            return _is_stair[n] and PR[n]['half'] == h and (need is None or PR[n]['facing'] == need)
        ccw = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}; axis = {'north': 'z', 'south': 'z', 'east': 'x', 'west': 'x'}
        dx, dz, _ = _D[f]; shape = 'straight'
        nb = g(y, z + dz, x + dx)
        def can(face):                                      # a neighbour stair on that side continuing this one blocks a corner
            ddx, ddz, _ = _D[face]; n = g(y, z + ddz, x + ddx)
            return not (_is_stair[n] and PR[n]['facing'] == f and PR[n]['half'] == h)
        if _is_stair[nb] and PR[nb]['half'] == h and axis[PR[nb]['facing']] != axis[f] and can(_OPP[PR[nb]['facing']]):
            shape = 'outer_left' if PR[nb]['facing'] == ccw[f] else 'outer_right'
        else:
            nb = g(y, z - dz, x - dx)
            if _is_stair[nb] and PR[nb]['half'] == h and axis[PR[nb]['facing']] != axis[f] and can(PR[nb]['facing']):
                shape = 'inner_left' if PR[nb]['facing'] == ccw[f] else 'inner_right'
        if shape != p['shape']: new.append((y, z, x, bl.with_props(s, shape=shape)))
    for y, z, x, s in new: a[y, z, x] = s
    for y, z, x in pts[~st]:
        s = g(y, z, x); p = PR[s]; q = {}
        if _is_gate[s]:
            f = p['facing']; l, r = (('west', 'east') if f in ('north', 'south') else ('north', 'south'))
            inw = any(_is_wall[g(y, z + _D[d][1], x + _D[d][0])] for d in (l, r))
            q['in_wall'] = inw
        elif _is_wire[s]:
            up_clear = not _B['klass'][g(y + 1, z, x)] == 1
            for d, (dx, dz, i) in _D.items():
                n = g(y, z + dz, x + dx); v = 'none'
                nn = NM[n]
                if _B['klass'][n] == 1 and up_clear and _is_wire[g(y + 1, z + dz, x + dx)]: v = 'up'
                elif _is_wire[n] or nn in ('redstone_block', 'lever', 'redstone_torch', 'target', 'daylight_detector'): v = 'side'
                elif _B['klass'][n] != 1 and _is_wire[g(y - 1, z + dz, x + dx)]: v = 'side'
                q[d] = v
            on = [d for d in q if q[d] != 'none']
            if len(on) == 1: q[_OPP[on[0]]] = 'side'
            if not on: q = {d: 'none' for d in _D}
        elif _is_trip[s]:
            for d, (dx, dz, i) in _D.items(): q[d] = NM[g(y, z + dz, x + dx)] in ('tripwire', 'tripwire_hook')
        else:
            conn = {}
            for d, (dx, dz, i) in _D.items():
                n = g(y, z + dz, x + dx); st_ = _sturdy(n, _OPPI[i])
                gate = _is_gate[n] and ((PR[n]['facing'] in ('north', 'south')) == (d in ('east', 'west')))
                if _is_fence[s]: c = st_ or gate or (_is_fence[n] and ((NM[n] == 'nether_brick_fence') == (NM[s] == 'nether_brick_fence')))
                elif _is_pane[s]: c = st_ or _is_pane[n] or _is_wall[n]
                else: c = st_ or gate or _is_wall[n] or _is_pane[n]
                conn[d] = bool(c)
            if _is_wall[s]:
                ab = g(y + 1, z, x)
                for d, (dx, dz, i) in _D.items():
                    tall = _FULL[ab, 0] or (_is_wall[ab] and PR[ab].get(d) not in (None, 'none')) or (_is_wall[ab] and conn[d] and _is_wall[g(y + 1, z + dz, x + dx)])
                    q[d] = ('tall' if tall else 'low') if conn[d] else 'none'
                straight = (conn['north'] and conn['south'] and not conn['east'] and not conn['west']) or (conn['east'] and conn['west'] and not conn['north'] and not conn['south'])
                allf = all(conn.values())
                q['up'] = not (straight or allf) or bool(_is_wall[ab] and PR[ab]['up'] == 'true') or NM[ab] in ('torch', 'lantern', 'soul_lantern', 'soul_torch', 'flower_pot') or NM[ab].startswith('potted')
            else: q = conn
        ns = bl.with_props(s, **q)
        if ns != s: a[y, z, x] = ns


# ------------------------------------------------------------------ checks
_soil = ('dirt', 'grass_block', 'podzol', 'coarse_dirt', 'mycelium', 'rooted_dirt', 'moss_block', 'pale_moss_block', 'mud', 'muddy_mangrove_roots', 'farmland')
_plants = {n for n in bl.BLOCK_PROPS if n.endswith(('_tulip', '_sapling')) and not n.startswith('potted_') or n in (
    'short_grass', 'fern', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'tall_grass', 'large_fern', 'rose_bush', 'peony',
    'lilac', 'sunflower', 'pink_petals', 'wildflowers', 'bush', 'firefly_bush', 'torchflower', 'open_eyeblossom', 'closed_eyeblossom')}
_falling = bl.ids_where(lambda n, p: n in ('sand', 'red_sand', 'gravel', 'anvil', 'chipped_anvil', 'damaged_anvil', 'dragon_egg', 'pointed_dripstone') or n.endswith('concrete_powder'))


def check(w, box, limit=12):
    """List of problems in a region: things that would fall, pop off or flow when the game touches them."""
    a = w.a; out = {}
    X, Y, Z = w.X0, w.Y0, w.Z0
    H, D, W = a.shape
    g = lambda x, y, z: int(a[y - Y, z - Z, x - X]) if X <= x < X + W and Y <= y < Y + H and Z <= z < Z + D else 0

    def bad(kind, x, y, z): out.setdefault(kind, []).append((x, y, z))
    x0, y0, z0, x1, y1, z1 = box
    v = w._view(*box); idx = np.argwhere(~bl.IS_AIR[v] & (_B['klass'][v] != 1) | _falling[v])
    for dy, dz, dx in idx:
        x, y, z = max(x0, X) + int(dx), max(y0, Y) + int(dy), max(z0, Z) + int(dz)
        s = g(x, y, z); n = NM[s]; p = PR[s]; b = g(x, y - 1, z); bn = NM[b]
        if _falling[s] and (bl.IS_AIR[b] or bn in ('water', 'short_grass')) and not (n == 'pointed_dripstone'): bad('falls: ' + n, x, y, z)
        elif n in _plants:
            if p.get('half') == 'upper':
                if bn != n: bad('upper half without lower: ' + n, x, y, z)
            elif bn not in _soil: bad(f'plant on {bn}: ' + n, x, y, z)
        elif n.endswith('_door'):
            o = g(x, y + (1 if p['half'] == 'lower' else -1), z)
            if NM[o] != n or PR[o]['half'] == p['half']: bad('half a door', x, y, z)
            elif p['half'] == 'lower' and not _B['fullface'][b, 1]: bad('door without floor', x, y, z)
        elif n.endswith('_bed'):
            dx_, dz_ = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[p['facing']]; k = 1 if p['part'] == 'foot' else -1
            if NM[g(x + k * dx_, y, z + k * dz_)] != n: bad('half a bed', x, y, z)
        elif n in ('torch', 'redstone_torch', 'soul_torch', 'copper_torch') and not (_B['fullface'][b, 1] or bn.endswith(('fence', 'wall', 'glass')) or (bn.endswith('_slab') and PR[b]['type'] != 'bottom') or (bn.endswith('_stairs') and PR[b]['half'] == 'top')): bad(f'torch on {bn}', x, y, z)
        elif n.endswith('wall_torch') or n == 'ladder' or n.endswith('_wall_sign') or n.endswith('_wall_banner'):
            dx_, dz_ = {'north': (0, 1), 'south': (0, -1), 'east': (-1, 0), 'west': (1, 0)}[p['facing']]
            if bl.IS_AIR[g(x + dx_, y, z + dz_)]: bad('nothing behind ' + n, x, y, z)
        elif n.endswith('_carpet') and bl.IS_AIR[b]: bad('carpet on air', x, y, z)
        elif n.endswith('lantern') and 'hanging' in p:
            o = g(x, y + 1, z) if p['hanging'] == 'true' else b
            if bl.IS_AIR[o] or NM[o] == 'water': bad('lantern without support', x, y, z)
        elif n in ('water', 'lava') and p['level'] == '0':
            for ddx, ddy, ddz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                if bl.IS_AIR[g(x + ddx, y + ddy, z + ddz)]: bad(n + ' would flow', x, y, z); break
        elif n == 'redstone_wire' and not (_B['fullface'][b, 1] or (bn.endswith('_slab') and PR[b]['type'] != 'bottom') or (bn.endswith('_stairs') and PR[b]['half'] == 'top')): bad(f'redstone on {bn}', x, y, z)
        elif n.endswith('_sign') and (x, y, z) not in w.be: bad('sign without text', x, y, z)
        elif n in ('rail', 'powered_rail', 'activator_rail', 'detector_rail') and not (_B['fullface'][b, 1] or (bn.endswith('_slab') and PR[b]['type'] == 'top')): bad(f'rail on {bn}', x, y, z)
        elif n.endswith('leaves') and p.get('persistent') == 'false': bad('leaves that would decay', x, y, z)
        elif (n.startswith('potted') or n == 'flower_pot' or n.endswith('candle')) and bl.IS_AIR[b]: bad('pot/candle on air', x, y, z)
        elif n.endswith('coral') and p.get('waterlogged') == 'false' and not n.startswith('dead'): bad('coral out of water', x, y, z)
    for k, l in sorted(out.items()): print(f'{k}: {len(l)}  e.g. {l[:limit]}')
    if not out: print('no problems found')
    return out
