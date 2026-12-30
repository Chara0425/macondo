"""Turns everything that stands about in the finished world into the mod's things.

The generator puts displays, frames, paintings and letters into w.ents, one entity for every cup.  Here they become things: each
is held by an empty cell close by, a macondo:thing block whose block entity says which shapes stand where.  The game draws them
into the terrain, so that they cost next to nothing.  Sorted out on the way: people (entities of the mod), animals, and what moves.
"""
import math
from collections import Counter, defaultdict

import numpy as np

from . import blocks as bl, nbt, shapes
from .world import X0, Y0, Z0

THING = bl.STATE_COUNT                                # id of macondo:thing[level=0,solid=false,waterlogged=false]; + level, + 16 in water, + 32 solid
INDOORS, SHARED, HARD, FIXED = 1, 2, 4, 8
MOVED = {'mac_fly', 'mac_swim', 'mac_rise', 'mac_rise_root', 'mac_fish', 'mac_cart', 'mac_fly_home'}                      # the map's rules move or hide these
_AIR = np.zeros(1 << 16, bool); _WATER, _BARRIER = bl.S('water[level=0]'), bl.S('barrier[waterlogged=false]')
_LEVEL = {i: int(bl.STATE_PROPS[i]['level']) for i in range(bl.STATE_COUNT) if bl.STATE_NAME[i] == 'light'}
_AIR[[i for i in range(bl.STATE_COUNT) if bl.STATE_NAME[i] in ('air', 'cave_air', 'void_air', 'light')]] = True; _AIR[[_WATER, _BARRIER]] = True; _AIR[THING:THING + 64] = True
_ROOF = ~bl.IS_AIR & ~bl.ids_where(lambda n, p: n.endswith('leaves') or n in ('water', 'vine', 'iron_chain', 'lantern', 'barrier'))


def state(i):
    """Name and properties of one of the mod's block states."""
    i -= THING; return {'Name': 'macondo:thing', 'Properties': {'level': str(i & 15), 'waterlogged': str(bool(i & 16)).lower(), 'solid': str(bool(i & 32)).lower()}}


_POT = bl.ids_where(lambda n, p: n == 'decorated_pot')


def _host_state(old):
    if old >= THING: return old
    if old == _WATER: return THING + 16
    if old == _BARRIER: return THING + 32
    return THING + _LEVEL.get(old, 0) + (16 if old in _LEVEL and bl.STATE_PROPS[old]['waterlogged'] == 'true' else 0)


def _near(a, c, r=9, lo=None, hi=None):
    """The hostable cell closest to the point c, inside lo..hi if given."""
    i = np.floor(c).astype(int); n = np.array([a.shape[2], a.shape[0], a.shape[1]]); o = np.array([X0, Y0, Z0])
    for d in (1, 3, r):
        l = np.maximum(i - d, o); h = np.minimum(i + d, o + n - 1)
        if lo is not None: l, h = np.maximum(l, lo), np.minimum(h, hi)
        if np.any(h < l): continue
        q = l - o; e = h - o + 1; y, z, x = np.nonzero(_AIR[a[q[1]:e[1], q[2]:e[2], q[0]:e[0]]])
        if len(x): g = np.stack([x + l[0], y + l[1], z + l[2]], 1); D = np.linalg.norm(g + .5 - c, axis=1); return tuple(int(v) for v in g[int(np.argmin(D))])
    return None


def _bounds(ps):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for k, A, t, _ in ps:
        a, b = shapes.SHAPES[k].box(); m, h = A @ ((a + b) / 2) + t, np.abs(A) @ ((b - a) / 2); lo, hi = np.minimum(lo, m - h), np.maximum(hi, m + h)
    return lo, hi


def _floats(v): return [nbt.Float(round(float(q), 3)) for q in v]


def _piece(k, A, t, l, cell):
    m = np.concatenate([A, (t - cell)[:, None]], 1).astype('>f4'); d = {'m': k, 't': nbt.IntArray([int(v) for v in np.frombuffer(m.tobytes(), '>i4')])}
    if l: d['l'] = int(l)
    return d


def still(e):
    i = e['id'][10:]; return not MOVED & set(e.get('Tags', [])) and not e.get('Passengers') and (i in ('painting', 'item_frame', 'glow_item_frame', 'text_display') or i in ('block_display', 'item_display') and ('item' in e or 'block_state' in e))


def is_person(e): return e['id'] == 'minecraft:mannequin' or len(e.get('Passengers', [])) == 1 and e['Passengers'][0]['id'] == 'minecraft:mannequin'


def _boards(w, count):
    """Signs, pots and what stands on shelves: the game would draw each of them anew every frame. [(pieces, flags)]"""
    a, out = w.a, []
    for (x, y, z), d in list(w.be.items()):
        i = (y - Y0, z - Z0, x - X0); sid = int(a[i]); n = bl.STATE_NAME[sid]
        if n.endswith('sign'): out.append((shapes.sign(sid, d, (x, y, z)), FIXED, d.get('zh', ''))); a[i] = _WATER if bl.STATE_PROPS[sid]['waterlogged'] == 'true' else 0; del w.be[x, y, z]; count['signs'] += 1
        elif n.endswith('_shelf') and d.get('Items'): out.append((shapes.shelf(sid, d, (x, y, z)), FIXED, '')); del d['Items']; count['shelves'] += 1
    for y, z, x in zip(*np.nonzero(_POT[a])): c = (int(x) + X0, int(y) + Y0, int(z) + Z0); out.append((shapes.pot(int(a[y, z, x]), c), 0, '')); a[y, z, x] = _BARRIER; w.be.pop(c, None); count['pots'] += 1
    return out


def settle(w):
    """Moves the still things of w into blocks. Returns (people, counts); w.ents keeps only what lives or moves."""
    a = w.a; groups = defaultdict(list); keep, people, clicks, count = [], [], [], Counter()
    for n, e in enumerate(w.ents):
        if is_person(e): people.append(e)
        elif still(e): groups[e.get('_obj', -1 - n)].append(e)
        elif e['id'] == 'minecraft:interaction' and 'mac_click' in e.get('Tags', []): clicks.append(e)
        else: keep.append(e)
    cells = defaultdict(list); jobs = [(ps, f, '', zh) for ps, f, zh in _boards(w, count)]
    for es in groups.values(): ps = [q for e in es for q in shapes.placed(e) if shapes.SHAPES[q[0]].n]; jobs.append((ps, 0, str(es[0].get('_kind', '')) or (ps[0][0] if len(ps) == 1 and '/' not in ps[0][0] else ''), '\n'.join(dict.fromkeys(str(e['_zh']) for e in es if e.get('_zh')))))
    for e in clicks:                                                            # an invisible box that answers when used
        p = np.array([float(v) for v in e['Pos']]); r, h = float(e.get('width', 1)) / 2, float(e.get('height', 1)); lo, hi = p - (r, 0, r), p + (r, h, r); c = _near(a, (lo + hi) / 2); tag = next(t for t in e['Tags'] if t != 'mac_click')
        cells[c].append({'p': [], 'b': _floats(np.concatenate([lo, hi]) - (*c, *c)), 'c': tag, 'f': FIXED}); count['clickable'] += 1
    for ps, f, kind, zh in jobs:
        if not ps: count['nothing to see'] += 1; continue
        lo, hi = _bounds(ps); m = (lo + hi) / 2; i = np.floor(m).astype(int) - (X0, Y0, Z0); top = int(hi[1]) + 1 - Y0; k = {**({'k': kind} if kind else {}), **({'z': zh} if zh else {})}
        if 0 <= i[0] < a.shape[2] and 0 <= i[2] < a.shape[1] and _ROOF[np.minimum(a[max(top, 0):top + 13, i[2], i[0]], bl.STATE_COUNT - 1)].any(): f |= INDOORS
        c = _near(a, np.array([m[0], lo[1] + min(.5, (hi[1] - lo[1]) / 2), m[2]])); count['things'] += 1
        if c is None: count['no cell'] += 1; continue
        s0 = np.floor(np.array(c) / 16) * 16
        if np.any(lo < s0 - 3.5) or np.any(hi > s0 + 19.5):                     # reaches far into the next sections: each draws its part
            S0, S1 = np.floor(lo / 16).astype(int), np.floor((hi - 1e-6) / 16).astype(int); count['shared'] += 1
            for l in np.ndindex(*(S1 - S0 + 1)):
                l = (S0 + l) * 16; q = _near(a, np.clip(m, l + .5, l + 15.5), 16, l, l + 15)
                if q is None: count['part without a cell'] += 1; continue
                cells[q].append({**k, 'p': [_piece(*x, np.array(q)) for x in ps], 'b': _floats(np.concatenate([np.clip(m, q, np.array(q) + 1)] * 2) - (*q, *q)), 'f': f | SHARED | FIXED}); count['shares'] += 1
            continue
        cells[c].append({**k, 'p': [_piece(*x, np.array(c)) for x in ps], 'b': _floats(np.concatenate([lo, hi]) - (*c, *c)), **({'f': f} if f else {})})
    for (x, y, z), l in cells.items(): i = (y - Y0, z - Z0, x - X0); a[i] = _host_state(int(a[i])); w.be[x, y, z] = {'T': l}
    w.ents = keep; count['cells'] = len(cells); count['pieces'] = sum(len(t['p']) for l in cells.values() for t in l); return people, count
