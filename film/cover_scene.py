"""For cover.py, runs in Blender: blender -b -P cover_scene.py -- <plan.json>. An old open book; the town stands on its pages, lamps lit, yellow butterflies about it."""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector
A = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8')); HERE = os.path.dirname(A['town']); K = .1       # a block is ten centimetres
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rng = np.random.default_rng(A.get('seed', 7)); g = A.get

def mesh(name, P, uv=None, col=None, em=None, mat=None, smooth=False):
    n = len(P); k = P.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(n * k); me.vertices.foreach_set('co', P.reshape(-1).astype(np.float32)); me.loops.add(n * k); me.loops.foreach_set('vertex_index', np.arange(n * k, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32))
    if uv is not None: me.uv_layers.new(name='UV').data.foreach_set('uv', uv.reshape(-1).astype(np.float32))
    if col is not None: c = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); q = np.ones((n * k, 4), np.float32); q[:, :3] = np.repeat(col, k, 0); q[:, 3] = np.repeat(em, k) if em is not None else 0; c.data.foreach_set('color', q.reshape(-1))
    me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); mat and me.materials.append(mat); return o

def material(name): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t.nodes, t.links, t.nodes['Principled BSDF']

def rgb(h, k=1.): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k for x in c] + [1]

# ------------------------------------------------------------ the town
def town_material(img, glow):
    m, N, L, b = material('town'); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); t.interpolation = 'Closest'; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'tint'; mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
    L.new(t.outputs['Color'], mix.inputs[6]); L.new(a.outputs['Color'], mix.inputs[7]); L.new(mix.outputs[2], b.inputs['Base Color']); wm_ = N.new('ShaderNodeMix'); wm_.data_type = 'RGBA'; wm_.blend_type = 'MULTIPLY'; wm_.inputs[0].default_value = 1; wm_.inputs[7].default_value = rgb('#FFC98A'); L.new(mix.outputs[2], wm_.inputs[6]); L.new(wm_.outputs[2], b.inputs['Emission Color']); e = N.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = glow; L.new(a.outputs['Alpha'], e.inputs[0]); L.new(e.outputs[0], b.inputs['Emission Strength'])
    c = N.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .4; L.new(t.outputs['Alpha'], c.inputs[0]); L.new(c.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .3; return m

d = np.load(A['town']); P = d['P'].astype(float); ox, oy, oz = A['origin']; R = A['radius']; mid = P.mean(1); x, z = mid[:, 0] - ox, mid[:, 2] - oz; ang = np.arctan2(z, x)
wob = 1 + .07 * np.sin(ang * 3 + 1) + .05 * np.sin(ang * 7 + 2) + .03 * np.sin(ang * 13); cell = lambda s: np.sin(np.floor(mid[:, 0] + .001) * 12.9898 * s + np.floor(mid[:, 2] + .001) * 78.233 * s) * 43758.5453 % 1
r = (np.abs(x / R[0]) ** A.get('square', 2.6) + np.abs(z / R[1]) ** A.get('square', 2.6)) ** (1 / A.get('square', 2.6)) / wob; keep = (r < 1 + .05 * (cell(1.) - .5)) & (mid[:, 1] >= oy)
for q in A.get('cut', []): keep &= ~((mid[:, 0] > q[0]) & (mid[:, 0] < q[3]) & (mid[:, 1] > q[1]) & (mid[:, 1] < q[4]) & (mid[:, 2] > q[2]) & (mid[:, 2] < q[5]))
P = P[keep]; Q = np.stack([(P[..., 0] - ox), -(P[..., 2] - oz), P[..., 1] - oy + A['lift']], -1) * K; kind = d['KIND'][keep]; col = d['COL'][keep].astype(float) ** 2.2; em = d['EM'][keep]; print('quads', keep.sum())
tm = town_material(A['town'][:-4] + '.png', g('glow', 9)); solid = kind == 0; mesh('town', Q[solid], d['UV'][keep][solid], col[solid], em[solid], tm)
if (kind == 1).any():                                                       # panes: their own colours with warm light behind them
    gm, N, L, b = material('pane'); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(A['town'][:-4] + '.png'); t.interpolation = 'Closest'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = rgb('#FFB866'); L.new(t.outputs['Color'], mx.inputs[7]); L.new(t.outputs['Alpha'], mx.inputs[0]); L.new(mx.outputs[2], b.inputs['Base Color']); L.new(mx.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = g('pane', 1.2); mesh('panes', Q[kind == 1], d['UV'][keep][kind == 1], mat=gm)
if (kind == 2).any(): wm, N, L, b = material('water'); b.inputs['Base Color'].default_value = rgb('#1C7F86'); b.inputs['Roughness'].default_value = .08; mesh('water', Q[kind == 2], mat=wm)

# ------------------------------------------------------------ the book
W, D, T = (v * K for v in A['book']); fall = g('gutter', .055) * W                              # half width, half depth, thickness of one side
def page(u): return T * (1 - .16 * u ** 3) - fall * math.exp(-u / .055) + .012 * W * math.sin(min(u / .5, 1) * math.pi)      # height of the leaf from the gutter (0) to its edge (1)
def leaf(sg, lift=0., n=72): u = np.linspace(0, 1, n + 1); h = np.array([page(q) for q in u]) + lift; return [(sg * q * W, y) for q, y in zip(u, h)]
def strip(line, y0, y1, uv=True):
    P = np.array([[(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])] for a, b in zip(line[:-1], line[1:])]); n = len(P); t = np.linspace(0, 1, n + 1); U = np.array([[(t[i], 0), (t[i + 1], 0), (t[i + 1], 1), (t[i], 1)] for i in range(n)]); return P, U
def paper(img):
    m, N, L, b = material('paper'); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); L.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2; return m
for sg, img in ((-1, A['left']), (1, A['right'])):
    P_, U_ = strip(leaf(sg), -D, D)
    if sg < 0: U_[..., 0] = 1 - U_[..., 0]; P_ = P_[:, ::-1]; U_ = U_[:, ::-1]
    mesh(f'page{sg}', P_, U_, mat=paper(img))
em_, N, L, b = material('edges'); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(HERE + '/edge.png'); L.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9
for sg in (-1, 1):
    l = leaf(sg); f_ = [[(a[0], y, 0), (b_[0], y, 0), (b_[0], y, b_[1]), (a[0], y, a[1])] for y in (-D, D) for a, b_ in zip(l[:-1], l[1:])]; e = l[-1]; f_.append([(e[0], -D, 0), (e[0], D, 0), (e[0], D, e[1]), (e[0], -D, e[1])]); mesh(f'edge{sg}', np.array(f_), np.tile([[(0, 0), (1, 0), (1, 1), (0, 1)]], (len(f_), 1, 1)).astype(float), mat=em_)
lm, N, L, b = material('leather'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3; cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = rgb('#3A0F0C'); cr.color_ramp.elements[1].color = rgb('#7A241A'); L.new(no.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.12 * T)); o = bpy.context.object; o.scale = (2 * W * 1.035, 2 * D * 1.05, .24 * T); o.data.materials.append(lm); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .08 * T; bv.segments = 3
if g('table'): tab, N, L, b = material('table'); b.inputs['Base Color'].default_value = rgb(A['table']); b.inputs['Roughness'].default_value = g('table_rough', .35); bpy.ops.mesh.primitive_plane_add(size=4000 * K, location=(0, 0, -.24 * T)); bpy.context.object.data.materials.append(tab)

# ------------------------------------------------------------ butterflies: two wings of little cubes
WING = ['..kkk.', '.kyyyk', 'kyyyyk', 'kyoyyk', '.kyyk.', '..kyyk', '..kyyk', '...kk.']; tone = dict(k='#5A3204', y='#FFC800', o='#FFE680')
def cubes(cells, s): 
    f = np.array([[(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]], float); P, C = [], []
    for x, y, c in cells: P.append((f * (1, 1, .35) + (x, y, 0)) * s); C += [rgb(tone[c])[:3]] * 6
    return np.concatenate(P), np.array(C)
fm, N, L, b = material('wing'); a_ = N.new('ShaderNodeVertexColor'); a_.layer_name = 'tint'; L.new(a_.outputs['Color'], b.inputs['Base Color']); L.new(a_.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = g('wing_glow', .9); b.inputs['Roughness'].default_value = .6
wp, wc = cubes([(len(r_) - 1 - j + .6, -i + 4, c) for i, r_ in enumerate(WING) for j, c in enumerate(r_) if c != '.'], 1 / 13)
bp, bc = cubes([(-.5, y, 'k') for y in range(-3, 4)], 1 / 13)
for px, py, pz, size, yaw, pitch, flap in A['flies']:
    s = size * K; c, s_ = math.cos(math.radians(flap)), math.sin(math.radians(flap)); right = np.stack([wp[..., 0] * c - wp[..., 2] * s_, wp[..., 1], wp[..., 0] * s_ + wp[..., 2] * c], -1); left = right * (-1, 1, 1); o = mesh('fly', np.concatenate([right, left[:, ::-1], bp]) * s, col=np.concatenate([wc, wc, bc]), em=np.zeros(len(wp) * 2 + len(bp)), mat=fm); o.location = (px * K, py * K, pz * K); o.rotation_euler = (math.radians(pitch), 0, math.radians(yaw))

# ------------------------------------------------------------ the one who looks on
if g('man'):
    q = A['man']; z_ = np.load(HERE + '/me.npz')
    for part, img in (('me', 'skin.png'), ('cape', 'cape.png')):
        m, N, L, b = material(part); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(HERE + '/' + img); t.interpolation = 'Closest'; L.new(t.outputs['Color'], b.inputs['Base Color']); c = N.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .4; L.new(t.outputs['Alpha'], c.inputs[0]); L.new(c.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .8
        o = mesh(part, z_[f"{q['pose']}_{part}_P"] * q['size'] / 2 * K, z_[f"{q['pose']}_{part}_U"], mat=m); o.location = [v * K for v in q['at']]; o.rotation_euler = (0, 0, math.radians(q['yaw']))
# ------------------------------------------------------------ blocks on their way up
from mathutils import Euler
def flock(cubes):
    PP, UU, CC = [], [], []
    for x, y, z, size, kind_, a1, a2, a3 in cubes:
        s = d['XI'] == kind_; M = np.array(Euler((a1, a2, a3)).to_matrix()); q = d['XP'][s][..., [0, 2, 1]] * (1, -1, 1) * size; PP.append((q @ M.T + (x, y, z)) * K); UU.append(d['XU'][s]); CC.append(d['XC'][s] ** 2.2)
    P_, U_, C_ = map(np.concatenate, (PP, UU, CC)); mesh('flock', P_, U_, C_, np.zeros(len(P_)), tm)
if g('cubes'): flock(A['cubes'])
if g('moon'):                                                              # square, of sixteen dots a side, like the game's
    mo = A['moon']; mm = bpy.data.materials.new('moon'); mm.use_nodes = True; N, L = mm.node_tree.nodes, mm.node_tree.links; N.clear(); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(HERE + '/' + mo.get('pic', 'moon.png')); t.interpolation = 'Closest'; e_ = N.new('ShaderNodeEmission'); e_.inputs[1].default_value = mo['power']; u = N.new('ShaderNodeOutputMaterial'); L.new(t.outputs[0], e_.inputs[0]); L.new(e_.outputs[0], u.inputs[0]); h2 = mo['size'] / 2 * K
    o = mesh('moon', np.array([[(-h2, -h2, 0), (h2, -h2, 0), (h2, h2, 0), (-h2, h2, 0)]]), np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]), mat=mm); o.location = [v * K for v in mo['at']]; o.rotation_euler = (Vector(A['camera']['to']) - Vector(A['camera']['at'])).to_track_quat('-Z', 'Y').to_euler(); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    if mo.get('glow'):                                                     # the air shines round it
        gm_ = bpy.data.materials.new('aura'); gm_.use_nodes = True; N, L = gm_.node_tree.nodes, gm_.node_tree.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); r2 = h2 * mo.get('reach', 2.6); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / r2, 1 / r2, 1); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.7; e_ = N.new('ShaderNodeEmission'); e_.inputs[0].default_value = rgb(mo.get('glow_color', '#FFB95A')); tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = mo['glow']; u = N.new('ShaderNodeOutputMaterial')
        L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], gr.inputs[0]); L.new(gr.outputs['Fac'], pw.inputs[0]); L.new(pw.outputs[0], ml.inputs[0]); L.new(ml.outputs[0], e_.inputs[1]); L.new(e_.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], u.inputs[0])
        a_ = mesh('aura', np.array([[(-r2, -r2, 0), (r2, -r2, 0), (r2, r2, 0), (-r2, r2, 0)]]), mat=gm_); a_.rotation_euler = o.rotation_euler; a_.location = o.location + (Vector(A['camera']['to']) - Vector(A['camera']['at'])).normalized() * .6; a_.visible_diffuse = a_.visible_glossy = a_.visible_shadow = False
if g('dust'):                                                              # sparks of light
    r_ = np.random.default_rng(9); n = A['dust']; a_ = r_.uniform(0, 6.283, n); q_ = r_.uniform(.2, 1.25, n); c_ = np.stack([62 * q_ * np.cos(a_), 50 * q_ * np.sin(a_), 16 + r_.gamma(1.6, 22, n)], 1); w0 = r_.uniform(.16, .5, n); f6 = np.array([[(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]], float)
    dm, N, L, b = material('dust'); b.inputs['Emission Color'].default_value = rgb('#FFC24A'); b.inputs['Emission Strength'].default_value = 14; o = mesh('dust', ((f6[None] * w0[:, None, None, None] + c_[:, None, None]) * K).reshape(-1, 4, 3), mat=dm); o.visible_diffuse = o.visible_glossy = False
if g('halo'):                                                              # a glow far behind the town, seen by the lens only
    h_ = A['halo']; hm = bpy.data.materials.new('halo'); hm.use_nodes = True; N, L = hm.node_tree.nodes, hm.node_tree.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (h_['size'][0] * K), 1 / (h_['size'][1] * K), 1); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; cr = N.new('ShaderNodeValToRGB'); e_ = cr.color_ramp.elements; e_[0].color = rgb(h_['far']); e_[1].color = rgb(h_['near']); e_[1].position = 1; m_ = e_.new(h_.get('mid_at', .45)); m_.color = rgb(h_['mid']); em2 = N.new('ShaderNodeEmission'); em2.inputs[1].default_value = h_['power']; u = N.new('ShaderNodeOutputMaterial')
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], gr.inputs[0]); L.new(gr.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], em2.inputs[0]); L.new(em2.outputs[0], u.inputs[0]); w_ = 1600 * K; o = mesh('halo', np.array([[(-w_, -w_, 0), (w_, -w_, 0), (w_, w_, 0), (-w_, w_, 0)]]), mat=hm); o.location = [v * K for v in h_['at']]; dr = Vector([v * K for v in A['camera']['at']]) - o.location; o.rotation_euler = dr.to_track_quat('Z', 'Y').to_euler(); o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_volume_scatter = False
# ------------------------------------------------------------ light, lens
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = rgb(g('sky', '#1B2A4A')); bg.inputs[1].default_value = g('sky_power', .10)
for q in A['lights']:
    l = bpy.data.lights.new('l', q.get('kind', 'AREA')); l.energy = q['power']; l.color = rgb(q['color'])[:3]
    if l.type == 'AREA': l.size = q['size'] * K
    elif l.type in ('POINT', 'SPOT'): l.shadow_soft_size = q['size'] * K
    o = bpy.data.objects.new('l', l); o.location = [v * K for v in q['at']]; o.rotation_euler = (Vector([v * K for v in q.get('to', (0, 0, 0))]) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.visible_camera = False
if g('mist'): bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 60 * K)); o = bpy.context.object; o.scale = (500 * K, 500 * K, 130 * K); m = bpy.data.materials.new('mist'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); v = N.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = A['mist']; v.inputs['Anisotropy'].default_value = .3; u = N.new('ShaderNodeOutputMaterial'); L.new(v.outputs[0], u.inputs['Volume']); o.data.materials.append(m)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; C = A['camera']; co.location = [v * K for v in C['at']]; co.rotation_euler = (Vector([v * K for v in C['to']]) - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = C['lens']; cam.clip_end = 1000; cam.dof.use_dof = C.get('fstop', 0) > 0
if cam.dof.use_dof: cam.dof.focus_distance = (Vector([v * K for v in C.get('focus', C['to'])]) - co.location).length; cam.dof.aperture_fstop = C['fstop']
cam.shift_x, cam.shift_y = C.get('shift', (0, 0))
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(q, 'use', q.type == 'OPTIX') for q in pr.devices]; cy = sc.cycles; cy.device = 'GPU'; cy.samples = g('samples', 64); cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 6; cy.use_light_tree = True
sc.render.resolution_x, sc.render.resolution_y = A['size']; sc.view_settings.view_transform = g('view', 'AgX'); sc.view_settings.look = g('look', 'AgX - Punchy'); sc.view_settings.exposure = g('exposure', 0); sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = A['out']; bpy.ops.render.render(write_still=True); print('done', A['out'])
