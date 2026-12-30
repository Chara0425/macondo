"""Block states of Minecraft 1.21.11, using the game's own numeric state ids.

S("oak_stairs[facing=east,half=top]") -> int id.  Missing properties take the game's defaults.
Unknown blocks, properties or values raise at once, so a typo never reaches the save.
"""
import functools
import json
import os

import numpy as np

from .paths import ASSETS

_raw = json.load(open(os.path.join(ASSETS, 'blocks.json'), encoding='utf-8'))
STATE_COUNT = max(s['id'] for v in _raw.values() for s in v['states']) + 1
STATE_NAME = [None] * STATE_COUNT          # id -> 'oak_stairs'
STATE_PROPS = [None] * STATE_COUNT         # id -> {'facing': 'east', ...}
BLOCK_PROPS = {}                           # name -> {prop: [values]}
_default = {}
_lookup = {}
for _full, _v in _raw.items():
    _n = _full.split(':', 1)[1]
    BLOCK_PROPS[_n] = _v.get('properties', {})
    for _s in _v['states']:
        _p = _s.get('properties', {})
        STATE_NAME[_s['id']] = _n
        STATE_PROPS[_s['id']] = _p
        _lookup[(_n, tuple(sorted(_p.items())))] = _s['id']
        if _s.get('default'):
            _default[_n] = _s['id']
del _raw


def state_of(name, props=None):
    """Id of block `name` with `props` laid over the defaults."""
    if name not in _default:
        raise KeyError(f'no such block in 1.21.11: {name}')
    base = dict(STATE_PROPS[_default[name]])
    for k, v in (props or {}).items():
        v = str(v).lower() if isinstance(v, bool) else str(v)
        if k not in base:
            raise KeyError(f'{name} has no property {k}; it has {BLOCK_PROPS[name]}')
        if v not in BLOCK_PROPS[name][k]:
            raise KeyError(f'{name}[{k}={v}]: allowed {BLOCK_PROPS[name][k]}')
        base[k] = v
    return _lookup[(name, tuple(sorted(base.items())))]


@functools.lru_cache(maxsize=None)
def _parse(text):
    text = text.strip()
    if text.startswith('minecraft:'):
        text = text[10:]
    if '[' not in text:
        return state_of(text)
    name, rest = text.split('[', 1)
    props = dict(p.split('=') for p in rest.rstrip(']').replace(' ', '').split(',') if p)
    return state_of(name, props)


def S(spec, **props):
    """State id from a string like 'oak_log[axis=x]' (extra keyword properties override), or pass an id through."""
    if isinstance(spec, (int, np.integer)):
        return with_props(int(spec), **props) if props else int(spec)
    sid = _parse(spec)
    return with_props(sid, **props) if props else sid


def with_props(sid, **props):
    p = dict(STATE_PROPS[sid])
    for k, v in props.items():
        p[k] = str(v).lower() if isinstance(v, bool) else str(v)
    return state_of(STATE_NAME[sid], p)


def text_of(sid):
    p = STATE_PROPS[sid]
    return STATE_NAME[sid] + ('[' + ','.join(f'{k}={v}' for k, v in p.items()) + ']' if p else '')


AIR = S('air')
WATER = S('water')

# ---------------------------------------------------------------- rotation and mirroring
_CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
_SIDES = ('north', 'east', 'south', 'west')
_RAIL_CW = {'north_south': 'east_west', 'east_west': 'north_south',
            'ascending_north': 'ascending_east', 'ascending_east': 'ascending_south',
            'ascending_south': 'ascending_west', 'ascending_west': 'ascending_north',
            'south_east': 'south_west', 'south_west': 'north_west',
            'north_west': 'north_east', 'north_east': 'south_east'}


def _rot_once(sid):
    n, p = STATE_NAME[sid], STATE_PROPS[sid]
    if not p:
        return sid
    q = dict(p)
    if 'facing' in p and p['facing'] in _CW:
        q['facing'] = _CW[p['facing']]
    if 'axis' in p and p['axis'] in 'xz':
        q['axis'] = 'z' if p['axis'] == 'x' else 'x'
    if 'rotation' in p:
        q['rotation'] = str((int(p['rotation']) + 4) % 16)
    if 'north' in p and 'east' in p:
        for s in _SIDES:
            q[_CW[s]] = p[s]
    if 'shape' in p and p['shape'] in _RAIL_CW:
        q['shape'] = _RAIL_CW[p['shape']]
    if 'orientation' in p:
        q['orientation'] = '_'.join(_CW.get(t, t) for t in p['orientation'].split('_'))
    return _lookup[(n, tuple(sorted(q.items())))]


def _mirror_x(sid):
    """Mirror east <-> west."""
    n, p = STATE_NAME[sid], STATE_PROPS[sid]
    if not p:
        return sid
    q = dict(p)
    sw = {'east': 'west', 'west': 'east'}
    if 'facing' in p:
        q['facing'] = sw.get(p['facing'], p['facing'])
    if 'rotation' in p:
        q['rotation'] = str((16 - int(p['rotation'])) % 16)
    if 'north' in p and 'east' in p:
        q['east'], q['west'] = p['west'], p['east']
    if 'hinge' in p:
        q['hinge'] = 'left' if p['hinge'] == 'right' else 'right'
    if 'shape' in p:
        s = p['shape']
        if s in ('inner_left', 'inner_right', 'outer_left', 'outer_right'):
            q['shape'] = s.replace('left', '#').replace('right', 'left').replace('#', 'right')
        elif s in _RAIL_CW:
            q['shape'] = s.replace('east', '#').replace('west', 'east').replace('#', 'west') if s != 'east_west' else s
    if p.get('type') in ('left', 'right') and n.endswith('chest'):
        q['type'] = 'left' if p['type'] == 'right' else 'right'
    if 'orientation' in p:
        q['orientation'] = '_'.join(sw.get(t, t) for t in p['orientation'].split('_'))
    return _lookup[(n, tuple(sorted(q.items())))]


ROT = np.zeros((8, STATE_COUNT), np.uint16)     # ROT[k] rotates k quarter turns clockwise; ROT[4+k] mirrors in x first
_ids = [i for i in range(STATE_COUNT) if STATE_NAME[i]]
ROT[0] = np.arange(STATE_COUNT)
for _i in _ids:
    ROT[1, _i] = _rot_once(_i)
    ROT[4, _i] = _mirror_x(_i)
ROT[2] = ROT[1][ROT[1]]
ROT[3] = ROT[1][ROT[2]]
for _k in (1, 2, 3):
    ROT[4 + _k] = ROT[_k][ROT[4]]


def ids_where(pred):
    """Boolean table over all states: pred(name, props)."""
    t = np.zeros(STATE_COUNT, bool)
    for i in _ids:
        t[i] = bool(pred(STATE_NAME[i], STATE_PROPS[i]))
    return t


IS_AIR = ids_where(lambda n, p: n in ('air', 'cave_air', 'void_air', 'light', 'structure_void', 'barrier'))
HAS_WATER = ids_where(lambda n, p: n in ('water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') or p.get('waterlogged') == 'true')
