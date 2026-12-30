"""Skins of the zone's own Arabs and townsfolk: the map's figures in other clothes (textures entity/people/turks_*)."""
import colorsys
import os

import numpy as np
from PIL import Image

from . import people as PP, rp

# new id: (figure it is made from, name, [(hue from, hue to, least saturation, new colour)], beard colour or None, hat)
WHO = {
    'turks_arab_b': ('arab_merchant', '阿拉伯商人', [(.5, .6, .2, '7a2a30'), (.7, .86, .06, 'c8b48a'), (.08, .13, .6, '2f7a78')], None, 'fez'),
    'turks_arab_c': ('arab_merchant', '阿拉伯商人', [(.5, .6, .2, '3f6a3a'), (.7, .86, .06, '4a5a7a'), (.08, .13, .6, 'b8432e')], '8a847c', 'fez'),
    'turks_arab_d': ('arab_merchant', '阿拉伯商人', [(.5, .6, .2, 'c88a2e'), (.7, .86, .06, '6a4a34')], None, None),
    'turks_arab_e': ('arab_merchant', '阿拉伯商人', [(.5, .6, .2, '6a3a7a'), (.7, .86, .06, '9aa89a'), (.08, .13, .6, 'd8d0b8')], None, 'fez'),
    'turks_arab_old': ('arab_merchant', '老阿拉伯商人', [(.5, .6, .2, '6e6a5a'), (.7, .86, .06, '7a7468'), (.08, .13, .6, '8a7a58')], 'd8d4cc', 'fez'),
    'turks_woman_red': ('townswoman_a', '镇民', [(.2, .42, .12, 'a03a34')], None, None),
    'turks_woman_blue': ('townswoman_a', '镇民', [(.2, .42, .12, '3a6a9a')], None, None),
    'turks_woman_violet': ('townswoman_a', '镇民', [(.2, .42, .12, '7a4a8a')], None, None),
    'turks_man_white': ('townsman_a', '镇民', [(.04, .13, .3, 'b8a888'), (.55, .7, .08, 'd8d0bc')], None, 'panama'),
    'turks_man_green': ('townsman_b', '镇民', [(.07, .13, .5, '4a7a4a')], None, 'straw'),
    'turks_man_blue': ('townsman_b', '镇民', [(.07, .13, .5, '3a6a9a')], None, None),
    'turks_girl_yellow': ('child_girl', '女孩', [(.9, 1.01, .25, 'd8a83a'), (0, .02, .3, 'd8a83a')], None, None),
    'turks_boy_red': ('child_boy', '男孩', [(.2, .42, .12, 'a83a30')], None, None)}


def dye(a, rules, beard, src=''):
    out = a.copy(); rgb = a[..., :3] / 255.; hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb.reshape(-1, 3)]).reshape(rgb.shape); vis = a[..., 3] > 0
    for lo, hi, sat, col in rules:
        m = vis & (hsv[..., 0] >= lo) & (hsv[..., 0] < hi) & (hsv[..., 1] > sat); m[:16] = False                 # never the face
        if src == 'townsman_a' and hi < .2: m[:, :16] = m[:, 40:] = False
        if m.any(): c = np.array([int(col[i:i + 2], 16) for i in (0, 2, 4)], float); v = hsv[..., 2][m]; out[m, :3] = np.clip(c * (v / max(.05, np.median(v)))[:, None], 0, 255)
    if beard:                                                # dark hair of the head only
        m = vis & (hsv[..., 2] < .2) & (hsv[..., 1] < .5); m[16:] = False; c = np.array([int(beard[i:i + 2], 16) for i in (0, 2, 4)], float); out[m, :3] = np.clip(c * (.75 + 2.2 * hsv[..., 2][m])[:, None], 0, 255)
    return out


def put(c, x, y, z, id, **k):
    """people.put for these figures too; the shared table of people stays as it is."""
    if id not in WHO: return PP.put(c, x, y, z, id, **k)
    src, zh, _, _, hat = WHO[id]; PP.PEOPLE[id] = {**PP.PEOPLE[src], 'zh': zh, 'hat': hat, 'hand': None}
    try: PP.put(c, x, y, z, id, **k)
    finally: del PP.PEOPLE[id]


def paint():
    for n, (src, zh, rules, beard, hat) in WHO.items():
        q = PP.PEOPLE[src]
        for tail in ('', '_slim') if q['slim'] else ('',):
            f = os.path.join(rp.NS, 'textures', 'entity', 'people', n + tail + '.png'); s = os.path.join(rp.NS, 'textures', 'entity', 'people', src + tail + '.png')
            if not os.path.exists(f) or os.path.getmtime(f) < max(os.path.getmtime(__file__), os.path.getmtime(s)): Image.fromarray(dye(np.asarray(Image.open(s).convert('RGBA')).copy(), rules, beard, src).astype(np.uint8)).save(f)
