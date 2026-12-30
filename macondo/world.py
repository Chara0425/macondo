"""The world being built: a block array, block entities, entities, biomes, and drawing tools.

Coordinates are Minecraft coordinates: +x east, +y up, +z south.  All boxes include both ends.
Every drawing method lives on Canvas.  World is a Canvas in world coordinates; `w.frame(x, y, z, turn)` gives a
Canvas with its own origin and orientation, so a house drawn once facing south can stand anywhere, any way round.
"""
import json
import math
import os

import numpy as np

from . import blocks as bl
from . import es
from . import nbt
from .blocks import S, AIR, ROT
from .paths import WORLD as WORLD_DIR

X0, X1, Y0, Y1, Z0, Z1 = -512, 512, 0, 192, -512, 512         # upper ends excluded
SEA = 62                                                       # y of the top water block of sea, swamp and river

_YAW = {'south': 0, 'west': 90, 'north': 180, 'east': 270}
_CW = ['north', 'east', 'south', 'west']
VEC = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}


def turn(facing, k):
    """Facing after k quarter turns clockwise."""
    return _CW[(_CW.index(facing) + k) % 4] if facing in _CW else facing


class Canvas:
    # subclasses / instances provide: w (World), and the transform (ox, oy, oz, k, mir)
    def __init__(self, w, ox, oy, oz, k=0, mir=False):
        self.w, self.ox, self.oy, self.oz, self.k, self.mir = w, ox, oy, oz, k % 4, mir
        self.rot = ROT[(4 if mir else 0) + self.k]

    def frame(self, x, y, z, turns=0, mirror=False):
        """New canvas whose local (0,0,0) is this canvas' (x,y,z). turns = quarter turns clockwise seen from above:
        what is drawn facing south faces west after 1, north after 2, east after 3. mirror swaps east and west first."""
        X, Y, Z = self.pt(x, y, z)
        if self.mir: turns = -turns
        return Canvas(self.w, X, Y, Z, self.k + turns, self.mir != mirror)

    # -- transform
    def pt(self, x, y, z):
        if self.mir: x = -x
        for _ in range(self.k): x, z = -z, x
        return x + self.ox, y + self.oy, z + self.oz

    def ptc(self, x, y, z):
        """Same for free (entity) positions, where block centres are at .5."""
        x -= .5; z -= .5
        if self.mir: x = -x
        for _ in range(self.k): x, z = -z, x
        return x + self.ox + .5, y + self.oy, z + self.oz + .5

    def dir(self, facing):
        """World facing of a local facing."""
        if self.mir: facing = {'east': 'west', 'west': 'east'}.get(facing, facing)
        return turn(facing, self.k)

    def yaw(self, y):
        """World yaw of a local yaw (0 = looking south, 90 = west)."""
        return ((-y if self.mir else y) + 90 * self.k + 180) % 360 - 180

    # -- single blocks
    def set(self, x, y, z, s, nbt_text=None):
        X, Y, Z = self.pt(x, y, z)
        self.w._put(X, Y, Z, int(self.rot[S(s)]), nbt_text)

    def get(self, x, y, z):
        """World state id at a local position (already rotated; compare names, not facings)."""
        X, Y, Z = self.pt(x, y, z); return self.w._get(X, Y, Z)

    def name(self, x, y, z):
        return bl.STATE_NAME[self.get(x, y, z)]

    def is_air(self, x, y, z): return bool(bl.IS_AIR[self.get(x, y, z)])

    # -- boxes
    def _box(self, x0, y0, z0, x1, y1, z1):
        a, b = self.pt(x0, y0, z0), self.pt(x1, y1, z1)
        return [min(p, q) for p, q in zip(a, b)] + [max(p, q) for p, q in zip(a, b)]

    def view(self, x0, y0, z0, x1, y1, z1):
        """Writable numpy view [y, z, x] of a box, in WORLD orientation."""
        a = self._box(x0, y0, z0, x1, y1, z1); return self.w._view(*a)

    def fill(self, x0, y0, z0, x1, y1, z1, s):
        v = self.view(x0, y0, z0, x1, y1, z1); v[...] = self.rot[S(s)]
        if self.w.be: self.w._drop_be(*self._box(x0, y0, z0, x1, y1, z1))

    def clear(self, x0, y0, z0, x1, y1, z1): self.fill(x0, y0, z0, x1, y1, z1, AIR)

    def mix(self, x0, y0, z0, x1, y1, z1, palette, only=None):
        """Fill with a random mix. palette: {'white_terracotta': 6, 'calcite': 2, ...} weights. only: block names to replace."""
        v = self.view(x0, y0, z0, x1, y1, z1)
        ids = np.array([self.rot[S(s)] for s in palette], np.uint16); p = np.array(list(palette.values()), float)
        r = ids[self.w.rng.choice(len(ids), size=v.shape, p=p / p.sum())]
        if only is None: v[...] = r
        else: m = self.w.names_mask(v, only); v[m] = r[m]

    def replace(self, x0, y0, z0, x1, y1, z1, old, new, chance=1.0):
        """Replace blocks by name (list or string) with a state or a {state: weight} mix, each with a probability."""
        v = self.view(x0, y0, z0, x1, y1, z1); m = self.w.names_mask(v, old)
        if chance < 1: m &= self.w.rng.random(v.shape) < chance
        if isinstance(new, dict):
            ids = np.array([self.rot[S(s)] for s in new], np.uint16); p = np.array(list(new.values()), float)
            v[m] = ids[self.w.rng.choice(len(ids), size=int(m.sum()), p=p / p.sum())]
        else: v[m] = self.rot[S(new)]

    def walls(self, x0, y0, z0, x1, y1, z1, s):
        """The four vertical sides of a box."""
        self.fill(x0, y0, z0, x1, y1, z0, s); self.fill(x0, y0, z1, x1, y1, z1, s)
        self.fill(x0, y0, z0, x0, y1, z1, s); self.fill(x1, y0, z0, x1, y1, z1, s)

    def line(self, p, q, s):
        """Straight line of blocks between two points."""
        n = int(max(abs(a - b) for a, b in zip(p, q))) or 1
        for i in range(n + 1): self.set(*(int(round(a + (b - a) * i / n)) for a, b in zip(p, q)), s)

    def shape(self, x0, y0, z0, x1, y1, z1, inside, s, only=None):
        """Fill where inside(x, y, z) is true; x, y, z arrive as local-coordinate arrays (block centres are integers).
        s: a state, a {state: weight} mix, or a function(x, y, z, mask) -> array of state ids."""
        ys, zs, xs = np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1]
        m = np.asarray(inside(xs.astype(float), ys.astype(float), zs.astype(float))).astype(bool) & np.ones(xs.shape, bool)
        self.paint(xs[m], ys[m], zs[m], s, only)

    def paint(self, xs, ys, zs, s, only=None):
        """Set many separate blocks at once (arrays of local coordinates)."""
        xs, ys, zs = np.asarray(xs), np.asarray(ys), np.asarray(zs)
        if xs.size == 0: return
        X = -xs if self.mir else xs; Z = zs
        for _ in range(self.k): X, Z = -Z, X
        X, Y, Z = X + self.ox, ys + self.oy, Z + self.oz
        if isinstance(s, dict):
            ids = np.array([S(q) for q in s]); p = np.array(list(s.values()), float); ids = ids[self.w.rng.choice(len(ids), size=X.shape, p=p / p.sum())]
        elif callable(s): ids = np.asarray(s(xs, ys, zs))
        else: ids = np.full(X.shape, S(s))
        ids = self.rot[ids]
        ok = (X >= X0) & (X < X1) & (Y >= Y0) & (Y < Y1) & (Z >= Z0) & (Z < Z1)
        X, Y, Z, ids = X[ok] - X0, Y[ok] - Y0, Z[ok] - Z0, ids[ok]
        if only is not None:
            m = self.w.names_mask(self.w.a[Y, Z, X], only); X, Y, Z, ids = X[m], Y[m], Z[m], ids[m]
        self.w.a[Y, Z, X] = ids

    def keep(self, xs, ys, zs):
        """Stairs at these places keep the corner shape they were given (connect.join leaves them alone)."""
        for x, y, z in zip(np.atleast_1d(xs), np.atleast_1d(ys), np.atleast_1d(zs)): self.w.fixed.add(self.pt(int(x), int(y), int(z)))

    def ellipsoid(self, cx, cy, cz, rx, ry, rz, s, only=None):
        self.shape(math.floor(cx - rx), math.floor(cy - ry), math.floor(cz - rz), math.ceil(cx + rx), math.ceil(cy + ry), math.ceil(cz + rz),
                   lambda x, y, z: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1, s, only)

    def disc(self, cx, y, cz, r, s, only=None):
        self.shape(math.floor(cx - r), y, math.floor(cz - r), math.ceil(cx + r), y, math.ceil(cz + r), lambda x, _, z: (x - cx) ** 2 + (z - cz) ** 2 <= r * r + .25, s, only)

    # -- ground
    def ground(self, x, z):
        """Local y of the terrain surface block (top solid ground, plants and buildings ignored) at a column."""
        X, _, Z = self.pt(x, 0, z); return int(self.w.height[Z - Z0, X - X0]) - self.oy

    def top(self, x, z):
        """Local y of the highest non-air block as it is now."""
        X, _, Z = self.pt(x, 0, z); c = self.w.a[:, Z - Z0, X - X0]; n = np.nonzero(~bl.IS_AIR[c])[0]
        return (int(n[-1]) + Y0 if len(n) else Y0) - self.oy

    def level(self, x0, z0, x1, z1, y, surface='grass_block', soil='dirt', clear_to=40, skirt=6):
        """Flatten a building plot to local height y, clear plants and hills above, and ease the slope down/up around it."""
        a = self._box(x0, y, z0, x1, y, z1); self.w._level(a[0], a[2], a[3], a[5], a[1], S(surface), S(soil), clear_to, skirt)

    # -- parts
    def door(self, x, y, z, facing, kind='oak', hinge='left', open=False):
        """Two-high door in the block (x, z). facing = the way you look when you walk in from outside."""
        d = f'{kind}_door' if not kind.endswith('door') else kind
        for h, half in ((0, 'lower'), (1, 'upper')): self.set(x, y + h, z, S(d, facing=facing, half=half, hinge=hinge, open=open))

    def bed(self, x, y, z, facing, color='white'):
        """Foot at (x, y, z); the head lies one block further in `facing`."""
        dx, dz = VEC[facing]
        self.set(x, y, z, S(f'{color}_bed', facing=facing, part='foot')); self.set(x + dx, y, z + dz, S(f'{color}_bed', facing=facing, part='head'))

    def tall(self, x, y, z, plant):
        """Two-block plant: tall_grass, large_fern, rose_bush, peony, lilac, sunflower, tall_seagrass, pitcher_plant."""
        self.set(x, y, z, S(plant, half='lower')); self.set(x, y + 1, z, S(plant, half='upper'))

    def sign(self, x, y, z, lines, facing=None, rot=0, wood='oak', color='black', glow=False, hanging=False, back=None):
        """facing given: wall sign whose text looks that way. Otherwise a standing sign with rot 0-15 (0 = text to the south, 4 west, 8 north, 12 east).
        Up to four lines; about 15 Latin letters or 8 Chinese characters fit in a line (hanging signs: 5 Chinese characters)."""
        if color == 'black' and wood in ('spruce', 'dark_oak', 'mangrove', 'crimson'): color = 'white'          # black on dark wood cannot be read
        def side(ls):
            ls = es.lines(list(ls)) if ls else []
            return {'messages': ls, 'color': color, 'has_glowing_text': nbt.Byte(1 if glow else 0)}
        data = {'front_text': side(lines), 'back_text': side(back or (lines if hanging else [])), 'is_waxed': nbt.Byte(1), 'zh': es.meaning(list(lines), *([list(back)] if back else []))}
        kind = 'hanging_sign' if hanging else 'sign'
        s = S(f'{wood}_wall_{kind}', facing=facing) if facing else S(f'{wood}_{kind}', rotation=rot)
        self.set(x, y, z, s, data)

    def chest(self, x, y, z, facing='south', items=(), kind='chest', type='single'):
        """items: SNBT strings like '{Slot:4b,id:"minecraft:gold_nugget",count:3}'."""
        self.set(x, y, z, S(kind, facing=facing, type=type), {'Items': [nbt.snbt(i) if isinstance(i, str) else i for i in items]})

    def barrel(self, x, y, z, facing='up', items=()):
        self.set(x, y, z, S('barrel', facing=facing), {'Items': [nbt.snbt(i) if isinstance(i, str) else i for i in items]})

    def lectern(self, x, y, z, facing, title, author, pages):
        """Lectern with an open written book. pages: list of strings (about 14 Chinese characters x 14 lines per page)."""
        book = {'id': 'minecraft:written_book', 'count': 1, 'components': {'minecraft:written_book_content': {
            'title': {'raw': title}, 'author': author, 'pages': [{'raw': p} for p in pages], 'resolved': nbt.Byte(1)}}}
        self.set(x, y, z, S('lectern', facing=facing, has_book=True), {'Book': book, 'Page': 0})

    def book_item(self, title, author, pages, slot=None):
        d = {'id': 'minecraft:written_book', 'count': 1, 'components': {'minecraft:written_book_content': {
            'title': {'raw': title}, 'author': author, 'pages': [{'raw': p} for p in pages], 'resolved': nbt.Byte(1)}}}
        if slot is not None: d = {'Slot': nbt.Byte(slot), **d}
        return d

    def pot(self, x, y, z, plant):
        """Flower pot: 'fern', 'azure_bluet', 'red_tulip', ... or '' for an empty one."""
        self.set(x, y, z, f'potted_{plant}' if plant else 'flower_pot')

    # -- roofs
    def gable(self, x0, z0, x1, z1, y, axis='x', stair='brick_stairs', slab='brick_slab', block='bricks', gable_wall=None, step=1, soffit=None):
        """Pitched roof over x0..x1, z0..z1 (give the overhang yourself). Ridge runs along `axis`.
        step=1: 45 degrees (stairs). step=2: low pitch, half a block per block (slabs). gable_wall fills the end triangles one block in."""
        a0, a1 = (z0, z1) if axis == 'x' else (x0, x1)
        half = (a1 - a0) // 2
        odd = (a1 - a0) % 2 == 0
        def row(o, yy, s):
            if axis == 'x': self.fill(x0, yy, o, x1, yy, o, s)
            else: self.fill(o, yy, z0, o, yy, z1, s)
        lo, hi = ('south', 'north') if axis == 'x' else ('east', 'west')     # stairs climb towards the ridge
        for i in range(half + 1):
            for o, f in ((a0 + i, lo), (a1 - i, hi)):
                mid = odd and i == half
                if step == 1:
                    row(o, y + i, S(slab) if mid else S(stair, facing=f))
                    if soffit and not mid and i > 0: row(o, y + i - 1, soffit)
                else:
                    row(o, y + i // 2, S(slab, type='bottom' if i % 2 == 0 else 'top'))
        if gable_wall:
            for i in range(1, half + 1):
                if step == 2 and i < 2: continue
                yy = y + i - 1 if step == 1 else y + i // 2 - 1
                for e in ((x0 + 1, x1 - 1) if axis == 'x' else (z0 + 1, z1 - 1)):
                    if axis == 'x': self.fill(e, yy, a0 + i + (0 if step == 1 else 0), e, yy, a1 - i, gable_wall)
                    else: self.fill(a0 + i, yy, e, a1 - i, yy, e, gable_wall)

    def hip(self, x0, z0, x1, z1, y, stair='brick_stairs', slab='brick_slab', step=1, top=None):
        """Hipped roof: slopes on all four sides. step as in gable. Corners join by themselves in the connection pass."""
        i = 0
        while x0 + i <= x1 - i and z0 + i <= z1 - i:
            a, b, c, d = x0 + i, z0 + i, x1 - i, z1 - i
            yy = y + i if step == 1 else y + i // 2
            if step == 2:
                self.walls(a, yy, b, c, yy, d, S(slab, type='bottom' if i % 2 == 0 else 'top'))
            elif c - a < 1 or d - b < 1: self.fill(a, yy, b, c, yy, d, S(slab))
            else:
                self.fill(a, yy, b, c, yy, b, S(stair, facing='south')); self.fill(a, yy, d, c, yy, d, S(stair, facing='north'))
                self.fill(a, yy, b + 1, a, yy, d - 1, S(stair, facing='east')); self.fill(c, yy, b + 1, c, yy, d - 1, S(stair, facing='west'))
            i += 1

    # -- entities (positions may be fractional; block centre = +0.5)
    def entity(self, x, y, z, text, yaw=0, pitch=0):
        """Any entity from summon-style SNBT with an id: '{id:"minecraft:donkey",NoAI:1b}'."""
        d = nbt.snbt(text) if isinstance(text, str) else dict(text)
        X, Y, Z = self.ptc(x, y, z)
        d['Pos'] = [nbt.Double(X), nbt.Double(Y), nbt.Double(Z)]
        d['Rotation'] = [nbt.Float(self.yaw(yaw)), nbt.Float(pitch)]
        self.w.add_entity(d)

    def block_display(self, x, y, z, state, scale=(1, 1, 1), yaw=0, pitch=0, shift=(-.5, 0, -.5), extra='{}'):
        """A free block model: its bottom centre stands at (x, y, z), scaled, turned by yaw. State strings as in S()."""
        sid = S(state); sid = int(ROT[4, sid]) if self.mir else sid; p = bl.STATE_PROPS[sid]
        sx, sy, sz = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        d = nbt.snbt(extra)
        d.update({'id': 'minecraft:block_display', 'block_state': {'Name': 'minecraft:' + bl.STATE_NAME[sid], **({'Properties': dict(p)} if p else {})},
                  'transformation': {'left_rotation': [nbt.Float(0)] * 3 + [nbt.Float(1)], 'right_rotation': [nbt.Float(0)] * 3 + [nbt.Float(1)],
                                     'translation': [nbt.Float(shift[0] * sx), nbt.Float(shift[1] * sy), nbt.Float(shift[2] * sz)], 'scale': [nbt.Float(sx), nbt.Float(sy), nbt.Float(sz)]}})
        self.entity(x, y, z, d, yaw, pitch)

    def item_display(self, x, y, z, item, scale=1.0, yaw=0, pitch=0, mode='fixed', components='{}', extra='{}'):
        """A free item model centred on (x, y, z). item: 'minecraft:golden_apple'; components e.g. '{"minecraft:item_model":"macondo:goldfish"}'."""
        sx, sy, sz = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        d = nbt.snbt(extra); comp = nbt.snbt(components)
        d.update({'id': 'minecraft:item_display', 'item': {'id': item if ':' in item else 'minecraft:' + item, 'count': 1, **({'components': comp} if comp else {})}, 'item_display': mode,
                  'transformation': {'left_rotation': [nbt.Float(0)] * 3 + [nbt.Float(1)], 'right_rotation': [nbt.Float(0)] * 3 + [nbt.Float(1)],
                                     'translation': [nbt.Float(0)] * 3, 'scale': [nbt.Float(sx), nbt.Float(sy), nbt.Float(sz)]}})
        self.entity(x, y, z, d, yaw, pitch)

    def prop(self, x, y, z, model, scale=1.0, yaw=0, pitch=0, extra='{}'):
        """One of the map's own 3D models (resource pack namespace macondo), e.g. prop(.5, 70, .5, 'pianola')."""
        self.item_display(x, y, z, 'minecraft:paper', scale, yaw, pitch, 'fixed', '{"minecraft:item_model":"macondo:%s"}' % model, extra)

    def text(self, x, y, z, lines, scale=1.0, yaw=0, pitch=0, color='white', background=0, billboard='fixed', shadow=False, width=400, opacity=None, extra='{}'):
        """Floating text."""
        from . import shapes
        d = nbt.snbt(extra); zh = lines if isinstance(lines, str) else '\n'.join(lines); lines = '\n'.join(es.lines(zh)); scale *= min(1, shapes.width(zh) * es.ROOM.get(zh, 1.12) / max(shapes.width(lines), 1), 1.3 * (zh.count('\n') + 1) / (lines.count('\n') + 1))          # no wider than it was
        d.update({'id': 'minecraft:text_display', '_zh': es.meaning(zh), 'text': {'text': lines, 'color': color}, 'billboard': billboard,
                  'background': nbt.Int(background), 'line_width': width, 'shadow': nbt.Byte(1 if shadow else 0),
                  'transformation': {'left_rotation': [nbt.Float(0)] * 3 + [nbt.Float(1)], 'right_rotation': [nbt.Float(0)] * 3 + [nbt.Float(1)],
                                     'translation': [nbt.Float(0)] * 3, 'scale': [nbt.Float(scale)] * 3}})
        if opacity is not None: d['text_opacity'] = nbt.Byte(opacity if opacity < 128 else opacity - 256)
        self.entity(x, y, z, d, yaw, pitch)

    def person(self, x, y, z, skin, yaw=0, pitch=0, pose='standing', name=None, slim=False, hand=None, extra='{}'):
        """A motionless human figure (mannequin) with one of the map's skins: textures/entity/people/<skin>.png.
        pose: standing, crouching, swimming, fall_flying, sleeping. name: shown when looked at closely (description line)."""
        d = nbt.snbt(extra)
        d.update({'id': 'minecraft:mannequin', 'profile': {'texture': f'macondo:entity/people/{skin}', 'model': 'slim' if slim else 'wide'}, 'pose': pose,
                  'immovable': nbt.Byte(1), 'Invulnerable': nbt.Byte(1), 'hide_description': nbt.Byte(1), 'NoGravity': nbt.Byte(1), 'Silent': nbt.Byte(1)})
        if name: d['CustomName'] = name
        if hand: d['equipment'] = {'mainhand': nbt.snbt(hand)}
        self.entity(x, y, z, d, yaw, pitch)

    def animal(self, x, y, z, kind, yaw=0, extra='{}', still=True):
        """An animal that stays put: 'cow', 'chicken', 'parrot', 'cat' ... extra SNBT for variant, Age, Sitting."""
        d = nbt.snbt(extra)
        d.update({'id': f'minecraft:{kind}', 'PersistenceRequired': nbt.Byte(1), 'Invulnerable': nbt.Byte(1)})
        if still: d['NoAI'] = nbt.Byte(1)
        self.entity(x, y, z, d, yaw)

    def frame_item(self, x, y, z, facing, item='{}', glow=False, invisible=False, rot=0):
        """Item frame in the air block (x, y, z), hung on the block behind it, looking `facing` (also 'up', 'down')."""
        X, Y, Z = self.pt(x, y, z); f = self.dir(facing)
        n = {'down': 0, 'up': 1, 'north': 2, 'south': 3, 'west': 4, 'east': 5}[f]
        d = {'id': 'minecraft:glow_item_frame' if glow else 'minecraft:item_frame', 'Facing': nbt.Byte(n), 'Fixed': nbt.Byte(1), 'Invulnerable': nbt.Byte(1),
             'Invisible': nbt.Byte(1 if invisible else 0), 'ItemRotation': nbt.Byte(rot), 'block_pos': nbt.IntArray([X, Y, Z])}
        it = nbt.snbt(item) if isinstance(item, str) else item
        if it: d['Item'] = it
        v = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}[f]
        d['Pos'] = [nbt.Double(p + .5 - .46875 * q) for p, q in zip((X, Y, Z), v)]
        d['Rotation'] = [nbt.Float(_YAW.get(f, 0)), nbt.Float({'up': -90, 'down': 90}.get(f, 0))]
        self.w.add_entity(d)

    def painting(self, x, y, z, facing, variant):
        """Painting whose block is (x, y, z), looking `facing`. For even sizes the picture extends as in the game (left/up of the block is included)."""
        X, Y, Z = self.pt(x, y, z); f = self.dir(facing)
        n = {'south': 0, 'west': 1, 'north': 2, 'east': 3}[f]
        self.w.add_entity({'id': 'minecraft:painting', 'variant': variant if ':' in variant else 'minecraft:' + variant, 'facing': nbt.Byte(n), 'block_pos': nbt.IntArray([X, Y, Z]),
                           'Invulnerable': nbt.Byte(1), 'Pos': [nbt.Double(X + .5), nbt.Double(Y + .5), nbt.Double(Z + .5)], 'Rotation': [nbt.Float(_YAW[f]), nbt.Float(0)], '_kind': 'picture_' + variant.split(':')[-1]})

    def goldfish(self, x, y, z, yaw=0):
        """One of the eight lost gold fishes the player can pick up (centre of the fish)."""
        self.prop(x, y, z, 'goldfish', .4, yaw, extra='{Tags:["mac_fish"],brightness:{sky:15,block:12}}')
        self.entity(x, y - .25, z, '{id:"minecraft:interaction",width:.6f,height:.5f,response:1b,Tags:["mac_fish_hit"]}')

    def click(self, x, y, z, tag, width=1.0, height=1.0):
        """Invisible box a player can right-click; the scripts react to its tag."""
        self.entity(x, y, z, '{id:"minecraft:interaction",width:%ff,height:%ff,response:1b,Tags:["mac_click","%s"]}' % (width, height, tag))

    def sound_spot(self, x, y, z, event, period=200, radius=20, volume=1.0):
        """A sound of the map's own list, e.g. 'event.goldsmith', repeated every `period` ticks while a player is within `radius`."""
        self.w.sounds.append(dict(pos=[round(v, 2) for v in self.ptc(x, y, z)], event=event, period=period, radius=radius, volume=volume))

    def emit(self, x, y, z, particle, spread=(0, 0, 0), speed=0.0, count=1, every=4, radius=64):
        """A steady particle source, e.g. emit(.5, 80, .5, 'campfire_cosy_smoke', every=5) or 'dust{color:[1.0,0.9,0.2],scale:1.0}'."""
        self.w.emits.append(dict(pos=[round(v, 2) for v in self.ptc(x, y, z)], particle=particle, spread=spread, speed=speed, count=count, every=every, radius=radius))

    def butterflies(self, x, y, z, n, radius=6):
        """n yellow butterflies that keep fluttering around this point."""
        self.entity(x, y, z, '{id:"minecraft:marker",Tags:["mac_fly_home"]}')
        for _ in range(n):
            d = self.w.rng.normal(0, radius / 2.5, 3)
            self.prop(x + d[0], y + abs(d[1]) * .6, z + d[2], 'butterfly', .45, yaw=float(self.w.rng.uniform(-180, 180)), extra='{Tags:["mac_fly"],teleport_duration:3}')

    def mark(self, name, x, y, z, **data):
        """Remember a named place (world coordinates) for the scripts and the travel book."""
        X, Y, Z = self.ptc(x, y, z); self.w.marks[name] = {'pos': [round(X, 2), round(Y, 2), round(Z, 2)], **data}


class World(Canvas):
    def __init__(self, a, height, biome, biome_names, seed=1967):
        super().__init__(self, 0, 0, 0)
        self.a, self.height, self.biome, self.biome_names = a, height, biome, list(biome_names)
        self.X0, self.Y0, self.Z0 = X0, Y0, Z0
        self.be, self.ents, self.marks, self.fixed = {}, [], {}, set()
        self.sounds, self.emits = [], []
        self.rng = np.random.default_rng(seed)
        self._nm = {}
        self.tag = 'base'

    # -- low level
    def _get(self, X, Y, Z):
        if not (X0 <= X < X1 and Y0 <= Y < Y1 and Z0 <= Z < Z1): return AIR
        return int(self.a[Y - Y0, Z - Z0, X - X0])

    def _put(self, X, Y, Z, sid, data=None):
        if not (X0 <= X < X1 and Y0 <= Y < Y1 and Z0 <= Z < Z1): raise IndexError(f'outside the map: {X} {Y} {Z}')
        self.a[Y - Y0, Z - Z0, X - X0] = sid
        self.be.pop((X, Y, Z), None)
        if data is not None: self.be[(X, Y, Z)] = nbt.snbt(data) if isinstance(data, str) else data

    def _view(self, x0, y0, z0, x1, y1, z1):
        x0, x1, y0, y1, z0, z1 = max(x0, X0), min(x1, X1 - 1), max(y0, Y0), min(y1, Y1 - 1), max(z0, Z0), min(z1, Z1 - 1)
        return self.a[y0 - Y0:y1 - Y0 + 1, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]

    def _drop_be(self, x0, y0, z0, x1, y1, z1):
        if len(self.be) > 0:
            for k in [k for k in self.be if x0 <= k[0] <= x1 and y0 <= k[1] <= y1 and z0 <= k[2] <= z1]: del self.be[k]

    def names_mask(self, arr, names):
        key = tuple([names] if isinstance(names, str) else names)
        if key not in self._nm: s = set(key); self._nm[key] = bl.ids_where(lambda n, p: n in s)
        return self._nm[key][arr]

    def add_entity(self, d):
        d.setdefault('_zone', self.tag); self.ents.append(d)

    def _level(self, x0, z0, x1, z1, y, surface, soil, clear_to, skirt):
        H = self.height
        for z in range(z0 - skirt, z1 + skirt + 1):
            for x in range(x0 - skirt, x1 + skirt + 1):
                if not (X0 <= x < X1 and Z0 <= z < Z1): continue
                d = max(x0 - x, x - x1, z0 - z, z - z1, 0)
                h = int(H[z - Z0, x - X0]); t = y if d == 0 else int(round(y + (h - y) * d / (skirt + 1)))
                if d and t == h: continue
                c = self.a[:, z - Z0, x - X0]
                if d and h < SEA and t < SEA: continue
                top = c[h - Y0] if d else surface
                if t > h: c[h - Y0:t - Y0] = soil
                c[t - Y0 + 1:max(h, t) - Y0 + 1 + (clear_to if d == 0 else 3)] = AIR
                c[t - Y0] = top
                if t >= 1: c[max(0, t - Y0 - 2):t - Y0] = soil
                H[z - Z0, x - X0] = t

    # -- storage
    def save_npz(self, path):
        np.savez(path, a=self.a, height=self.height, biome=self.biome, biome_names=np.array(self.biome_names))

    @staticmethod
    def load(name='base', seed=1967, writable=False):
        """The shared terrain, opened copy-on-write: nothing you draw changes the file."""
        d = os.path.join(WORLD_DIR, name)
        a = np.load(d + '_blocks.npy', mmap_mode='c'); m = json.load(open(d + '_meta.json'))
        w = World(a, np.load(d + '_height.npy'), np.load(d + '_biome.npy'), m['biome_names'], seed)
        return w

    def store(self, name):
        d = os.path.join(WORLD_DIR, name); os.makedirs(WORLD_DIR, exist_ok=True)
        np.save(d + '_blocks.npy', self.a); np.save(d + '_height.npy', self.height); np.save(d + '_biome.npy', self.biome)
        json.dump({'biome_names': self.biome_names}, open(d + '_meta.json', 'w'))

    def set_biome(self, x0, z0, x1, z1, name, mask=None):
        """Biome of a rectangle (rounded to 4x4 columns)."""
        if name not in self.biome_names: self.biome_names.append(name)
        i = self.biome_names.index(name)
        self.biome[(z0 - Z0) // 4:(z1 - Z0) // 4 + 1, (x0 - X0) // 4:(x1 - X0) // 4 + 1] = i
