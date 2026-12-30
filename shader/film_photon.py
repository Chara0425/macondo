"""film_photon.py <photon_v1.4.zip> <out.zip>: Photon by SixthSurge, turned up as far as it goes, for the trailer only. Its licence allows videos and changes for one's own use; the changed pack is not handed out."""
import re, sys, zipfile
ON = '''BLOCK_ENTITY_SHADOWS AIR_FOG_COLORED_LIGHT_SHAFTS WATER_CAUSTICS SNELLS_WINDOW PHOTONICS_RESTIR_SOFT_SHADOWS'''.split(); OFF = 'BORDER_FOG RANDOM_WEATHER_VARIATION BIOME_WEATHER_VARIATION FXAA'.split()
SET = dict(l.split('=') for l in '''shadowMapResolution=6144 shadowDistance=192.0 SHADOW_SSRT_STEPS=20 SHADOW_PCF_STEPS_MIN=16 SHADOW_PCF_STEPS_MAX=36 SSS_STEPS=24 GTAO_SLICES=4 GTAO_HORIZON_STEPS=6 CREPUSCULAR_RAYS_STEPS_HORIZON=48 CREPUSCULAR_RAYS_STEPS_ZENITH=16
CLOUDS_TEMPORAL_UPSCALING=1 CLOUDS_CUMULUS_PRIMARY_STEPS_H=80 CLOUDS_CUMULUS_PRIMARY_STEPS_Z=40 CLOUDS_CUMULUS_LIGHTING_STEPS=10 CLOUDS_ALTOCUMULUS_PRIMARY_STEPS_H=20 CLOUDS_ALTOCUMULUS_PRIMARY_STEPS_Z=12
AIR_FOG_MIE_DENSITY_MORNING=0.0085 AIR_FOG_MIE_DENSITY_NOON=0.0010 AIR_FOG_MIE_DENSITY_EVENING=0.0085 AIR_FOG_MIE_DENSITY_BLUE_HOUR=0.0060
SSR_RAY_COUNT=8 SSR_INTERSECTION_STEPS_SMOOTH=32 SSR_INTERSECTION_STEPS_ROUGH=16 SSR_REFINEMENT_STEPS=8 WATER_WAVE_ITERATIONS=6 WATER_ABSORPTION_R=0.36 WATER_ABSORPTION_G=0.08 WATER_ABSORPTION_B=0.06 WATER_SCATTERING=0.01
SKYLIGHT_I=1.25 BOUNCED_LIGHT_I=1.40 CAS_INTENSITY=0.35 VIGNETTE_INTENSITY=0.60 GRADE_SATURATION=1.12 GRADE_CONTRAST=1.02 GRADE_ORANGE_SAT_BOOST=-0.10 PHOTONICS_LIGHTING_MODE=RESTIR PHOTONICS_ALPHA_MODE=VOXEL PHOTONICS_MAX_LIGHTS=4000 PHOTONICS_RESTIR_SPR_SAMPLES=10 PHOTONICS_RESTIR_SPR_RADIUS=20 PHOTONICS_RESTIR_ACCUMULATION=64'''.split())
a, out = sys.argv[1:3]; more = dict(x.split('=') for x in sys.argv[3:] if '=' in x); ON += [x[1:] for x in sys.argv[3:] if x[0] == '+']; OFF += [x[1:] for x in sys.argv[3:] if x[0] == '-']; SET |= more
z = zipfile.ZipFile(a); s = z.read('shaders/settings.glsl').decode()
for n in ON: s, k = re.subn(rf'(?m)^\s*(//)?\s*#define {n}\b(?!_)', f'  #define {n}', s); assert k, n
for n in OFF: s, k = re.subn(rf'(?m)^\s*#define {n}\b(?!_)', f'//#define {n}', s); assert k, n
for n, v in SET.items():
    s, k = re.subn(rf'(?m)^(\s*(?:#define|const int|const float)\s+{n}\b\s*=?\s*)([^\s;]+)', lambda m: m[1] + v, s); assert k == 1, (n, k)
# the map's lamps: light without a block to see, and things that shine
j = z.read('shaders/ph_lights.json').decode(); mine = ''.join(f'"macondo_{n}": {{ "color": "#ffb782", "intensity": {round(190 * (n / 15) ** 2)}, "blocks": [ "minecraft:light[level={n}]", "macondo:thing[level={n}]" ] }},\n' for n in range(3, 16))
j, k = re.subn(r'(?s)("medium_white_light": \{\s*"color")', lambda m: mine + m[1], j); assert k == 1, k
b = z.read('shaders/block.properties').decode(); assert b.count(' torchflower potted_torchflower') == 1; b = b.replace(' torchflower potted_torchflower', '')
new = {'shaders/settings.glsl': s, 'shaders/ph_lights.json': j, 'shaders/block.properties': b}
# light in the air and in the water, looked for in many more places: with the few of a playable shader every one of them prints its own silhouette on the sky
for f, r in {'shaders/include/fog/overworld/constants.glsl': (('min_step_count = 8', 'min_step_count = 96'), ('max_step_count = 25', 'max_step_count = 160'), ('growth = 0.1', 'growth = 0.5')), 'shaders/include/fog/water_fog_vl.glsl': (('min_step_count = 16', 'min_step_count = 64'), ('max_step_count = 25', 'max_step_count = 96'))}.items():
    t = z.read(f).decode()
    for c, d in r: assert t.count(c) == 1, (f, c); t = t.replace(c, d)
    new[f] = t
# the world is dry the moment the rain ends: takes follow each other within seconds, and wet air means a grey sky
for i in z.namelist():
    if i.startswith('shaders/') and i.endswith(('sh', 'glsl')) and b'wetness' in z.read(i): new[i] = re.sub(r'\bwetness\b', 'rainStrength', re.sub(r'(?m)^\s*uniform float wetness;.*\n', '', new.get(i) or z.read(i).decode()))
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist(): o.writestr(i, new[i.filename].encode() if i.filename in new else z.read(i.filename))
print(out)
