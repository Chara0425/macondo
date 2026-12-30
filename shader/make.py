"""Makes "Macondo Light" from Complementary Shaders 4.7.2 (EminGT): water on the lens when the camera comes up out of water, foam where the water meets something, threads in falling water,
finer ripples, eyes that get used to the dark, and the fine things the pack has but leaves off. make.py <ComplementaryShaders_v4.7.2.zip> <out.zip>   The agreement of the pack allows changed versions
under another name; it stays inside, unchanged. The long strings that are looked for here are pieces of that pack's own code and belong to its authors."""
import os, re, sys, tempfile, zipfile
D = tempfile.mkdtemp(); zipfile.ZipFile(sys.argv[1]).extractall(D); R = os.path.join(D, 'ComplementaryShaders_v4.7.2'); B = R + '/shaders/'
open(B + 'lib/post/lensWater.glsl', 'w', encoding='utf-8', newline='\n').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lensWater.glsl'), encoding='utf-8').read())
ON = 'WATER_REFRACT PROJECTED_CAUSTICS WATER_ABSORPTION COLORED_SHADOWS GENERATED_NORMALS WAVING_LEAVES WAVING_VINES REFLECTION_RAIN LIGHT_SHAFT_QUALITY=2 LIGHT_SHAFT_STRENGTH=0.85 WATER_R=116 WATER_G=214 WATER_B=232 WATER_V=0.5 SCATTERING_LEAVES=0.70 SCATTERING_FOLIAGE=0.95 BLOOM_STRENGTH=0.50 VIBRANCE=1.25 LIGHT_MR=238 LIGHT_MG=198 LIGHT_MB=158 LIGHT_ER=238 LIGHT_EG=190 LIGHT_EB=146 LIGHT_DI=1.32 AUTO_EXPOSURE=1 BLOCKLIGHT_I=0.60 BLOCKLIGHT_G=164 BLOCKLIGHT_B=120'.split()
def ed(f,*rs):
    s=open(B+f,encoding='utf-8',newline='').read(); crlf='\r\n' in s; s=s.replace('\r\n','\n')
    for a,b in rs: assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b)
    open(B+f,'w',encoding='utf-8',newline='').write(s.replace('\n','\r\n') if crlf else s)
ed('program/final.glsl',
 ("#if THE_FORBIDDEN_OPTION > 0\n\tuniform float frameTimeCounter;\n#endif","#if THE_FORBIDDEN_OPTION > 0 || defined LENS_RAIN\n\tuniform float frameTimeCounter;\n#endif\n\n#if defined LENS_WATER || defined LENS_RAIN\n\tuniform int isEyeInWater;\n\tuniform float lensWater, rainStrengthS, isRainy;\n\tuniform ivec2 eyeBrightnessSmooth;\n\tuniform mat4 gbufferModelView;\n\tuniform sampler2D noisetex;\n\t#include \"/lib/post/lensWater.glsl\"\n#endif"),
 ("\t#if CHROMATIC_ABERRATION < 1\n","\t#if defined LENS_WATER || defined LENS_RAIN\n\t\tLensWater(texCoord2);\n\t\ttexCoord2 = clamp(texCoord2 + lensBend * vec2(viewHeight / viewWidth, 1.0), vec2(0.001), vec2(0.999));\n\t#endif\n\n\t#if CHROMATIC_ABERRATION < 1\n"),
 ("\t#if THE_FORBIDDEN_OPTION > 0\n\t\t#if THE","\t#if defined LENS_WATER || defined LENS_RAIN\n\t\tif (lensDrop > 0.0) {\n\t\t\tvec2 w = vec2(viewHeight / viewWidth, 1.0) * 0.0042 * lensDrop;\n\t\t\tcolor = color * 0.28 + 0.18 * (texture2DLod(colortex1, texCoord2 + w * vec2(0.7, 0.7), 0).rgb + texture2DLod(colortex1, texCoord2 + w * vec2(-0.7, 0.7), 0).rgb + texture2DLod(colortex1, texCoord2 + w * vec2(0.7, -0.7), 0).rgb + texture2DLod(colortex1, texCoord2 - w * vec2(0.7, 0.7), 0).rgb);\n\t\t\tcolor *= 1.0 - 0.30 * lensRim * lensDrop;\n\t\t}\n\t#endif\n\n\t#if THE_FORBIDDEN_OPTION > 0\n\t\t#if THE"))
ed('shaders.properties',("    uniform.float.rainStrength=clamp(rainStrength, 0.0, 1.0)\n","    uniform.float.lensWater=smooth(401, if(isEyeInWater == 1, 1, 0), 0.05, 6)\n\n    uniform.float.rainStrength=clamp(rainStrength, 0.0, 1.0)\n"),
 ("LENS_FLARE LENS_FLARE_STRENGTH VIGNETTE","LENS_WATER LENS_WATER_STRENGTH LENS_RAIN LENS_FLARE LENS_FLARE_STRENGTH VIGNETTE"),("WATER_CAUSTICS PROJECTED_CAUSTICS WATER_ABSORPTION\n","WATER_CAUSTICS PROJECTED_CAUSTICS WATER_ABSORPTION SHORE_FOAM\n"))
ed('lib/common.glsl',("    //#define LENS_FLARE\n","    #define LENS_WATER\n    #define LENS_WATER_STRENGTH 1.00 //[0.40 0.60 0.80 1.00 1.25 1.50 2.00]\n    #define LENS_RAIN\n    //#define LENS_FLARE\n"),("    //#define WATER_REFRACT\n","    //#define WATER_REFRACT\n    #define SHORE_FOAM\n"))
# water: waves of its own (water.glsl), clear where it is shallow and deep blue green where it is deep, a thin line of foam where it touches something, streams in falling water
open(B + 'lib/surface/macondoWater.glsl', 'w', encoding='utf-8', newline='\n').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'water.glsl'), encoding='utf-8').read())
ed('program/gbuffers_water.glsl',
 ("""#if defined ADV_MAT && defined GENERATED_NORMALS
	#include "/lib/surface/autoGenNormals.glsl"
#endif

//Program//
void main() {""", """#if defined ADV_MAT && defined GENERATED_NORMALS
	#include "/lib/surface/autoGenNormals.glsl"
#endif
#include "/lib/surface/macondoWater.glsl"
vec3 FoamColor(vec3 n) { return dot(n, upVec) > 0.9 ? vec3(0.58, 0.65, 0.67) : vec3(0.46, 0.56, 0.60); } //falling water stands in the full sun: a little less white, or it burns out

//Program//
void main() {"""),
 ("""				normalMap = GetWaterNormal(worldPos, nViewPos, viewVector, lViewPos);""", """				vec3 at3 = worldPos + cameraPosition;
				bool level = abs(dot(normal, upVec)) > 0.9;
				vec3 surface = WaterSurface(level ? at3.xz : vec2(at3.x + at3.z, at3.y * 0.35 + frametime * 1.1), lViewPos);
				waterHigh = surface.z;
				normalMap = normalize(vec3(surface.xy * WATER_BUMP * WAVES * (lmCoord.y * 0.75 + 0.25) * (level ? 1.0 : 0.5) / (1.0 + lViewPos * 0.012), 1.0));"""),
 ("""		vec3 normalMap = vec3(0.0, 0.0, 1.0);
		
		mat3 tbnMatrix""", """		vec3 normalMap = vec3(0.0, 0.0, 1.0);
		float waterHigh = 0.5, waterBare = 0.5;
		
		mat3 tbnMatrix"""),
 ("""		float difT = 0.0;
""", """		float difT = 0.0;
		float foam = 0.0;
"""),
 ("""				albedo.a = GetWaterOpacity(albedo.a, difT, fresnel, lViewPos);
""", """				albedo.a = GetWaterOpacity(albedo.a, difT, fresnel, lViewPos);
				waterBare = albedo.a;

				#ifdef SHORE_FOAM
					if (dot(normal, upVec) > 0.9) {
						if (lViewPos < 48.0) {
							float shore = ShoreDistance(worldPos, dither);
							float beat = 0.5 + 0.5 * sin(frametime * 0.9 + waterHigh * 5.0);
							float rim = smoothstep(0.13, 0.02, shore + 0.12 * (waterHigh - 0.45));
							float lap = exp(-pow2((shore - 0.17 - 0.10 * beat) * 26.0)) * 0.42;
							foam = min(rim * 0.72 + lap, 1.0) * (1.0 - smoothstep(30.0, 48.0, lViewPos));
						}
					} else if (abs(dot(normal, upVec)) < 0.35) {
						vec3 at3 = worldPos + cameraPosition;
						float side = at3.x + at3.z;
						float run = texture2D(noisetex, vec2(side * 0.030, at3.y * 0.0045 + frametime * 0.022)).g * 0.55 + texture2D(noisetex, vec2(side * 0.075 + 0.4, at3.y * 0.0080 + frametime * 0.036)).g * 0.45;
						foam = smoothstep(0.36, 0.72, run) * 0.85 + 0.05;
					}
				#endif
"""),
 ("""		vec3 shadow = vec3(0.0);
		vec3 lightAlbedo = vec3(0.0);
""", """		vec3 waterDeep = albedo.rgb;
		if (water > 0.5 && isEyeInWater == 0) albedo.rgb = vec3(1.0);

		vec3 shadow = vec3(0.0);
		vec3 lightAlbedo = vec3(0.0);
"""),
 ("""				terrainColor = terrainColor * 2.0;
				terrainColor *= terrainColor;
				vec3 absorbColor = (normalize(waterColor.rgb + vec3(0.01)) * sqrt(UNDERWATER_I)) * terrainColor * 1.92;
				float absorbDist = 1.0 - clamp(difT / 8.0, 0.0, 1.0);
				vec3 newAlbedo = mix(absorbColor * absorbColor, terrainColor * terrainColor, absorbDist * absorbDist);
				newAlbedo *= newAlbedo * 0.7;
""", """				vec3 lit = albedo.rgb; //the light that falls on it
				terrainColor *= 2.0;
				terrainColor *= terrainColor;
				terrainColor *= terrainColor;
				terrainColor *= terrainColor * GROUND;
				float way = clamp(difT, 0.0, 40.0);
				vec3 body = terrainColor * exp(-way * vec3(0.460, 0.105, 0.080) * WATER_DEPTH) + waterDeep * lit * (1.0 - exp(-way * 0.16 * WATER_DEPTH)) * DEEP;
				body = mix(body, lit * FoamColor(normal), foam * 0.8);
"""),
 ("""				fixAtmFog *= 1.0 - rainStrengthS;

				float absorb = (1.0 - albedo.a) * fixAtmFog * skyLightFactor;
				albedo.rgb = mix(albedo.rgb, newAlbedo / (1.0 - WATER_OPACITY), absorb);
			}
		#endif
""", """
				albedo.rgb = mix(mix(waterDeep, FoamColor(normal), foam * 0.8) * lit, body, fixAtmFog);
				albedo.a = mix(max(waterBare, foam * 0.8), 1.0, fixAtmFog);
			}
		#else
			if (water > 0.5 && isEyeInWater == 0) {
				albedo.rgb *= mix(waterDeep, FoamColor(normal), foam * 0.8);
				albedo.a = max(waterBare, foam * 0.8);
			}
		#endif
"""),
 ("""			fresnel = fresnel4 * 0.95 + 0.05;
""", """			fresnel = (fresnel4 * 0.95 + 0.05) * (1.0 - 0.75 * foam);
"""))
ed('lib/common.glsl', ("    //#define WATER_DISPLACEMENT\n", "    //#define WATER_DISPLACEMENT\n    #define WAVES 0.20 //[0.05 0.10 0.15 0.20 0.25 0.30 0.40]\n    #define WATER_DEPTH 1.00 //[0.25 0.50 0.75 1.00 1.50 2.00 3.00]\n    #define GROUND 0.70\n    #define DEEP 1.00\n"))
ed('shaders.properties', ("WATER_CAUSTICS PROJECTED_CAUSTICS WATER_ABSORPTION SHORE_FOAM\n", "WATER_CAUSTICS PROJECTED_CAUSTICS WATER_ABSORPTION SHORE_FOAM WATER_DEPTH WAVES\n"))
# light: what the sun hits throws warm light back; mist over the low land when the sun is low, bright towards the sun
ed('lib/lighting/forwardLighting.glsl', ("""			#ifdef LIGHT_LEAK_FIX
				if (isEyeInWater == 0) sceneLighting *= pow(lightmap.y, 2.5);
			#endif
""", """			#ifdef LIGHT_LEAK_FIX
				if (isEyeInWater == 0) sceneLighting *= pow(lightmap.y, 2.5);
			#endif

			#ifdef BOUNCE_LIGHT
				//strongest on what looks down or aside, and it reaches a little way into the houses
				vec3 bounce = lightingCol * vec3(1.0, 0.82, 0.58) * (sunVisibility * (1.0 - rainStrengthS) * BOUNCE_STRENGTH * 0.10);
				sceneLighting += bounce * (1.35 - quarterNdotU) * pow2(lightmap.y * lightmap.y) * (1.0 - min(shadowDecider.g, 1.0));
			#endif
"""))
ed('lib/atmospherics/fog.glsl', ("vec3 WaterFog(vec3 color, float lViewPos, float fogrange) {", """#ifdef LOW_MIST
#ifdef OVERWORLD
	//Mist that gets thinner with every block of height, summed up along the way to the eye
	vec3 LowMist(vec3 color, vec3 nViewPos, float lViewPos, vec3 worldPos) {
		float low = sunVisibility * pow2(pow2(1.0 - timeBrightness)) * (1.0 - rainStrengthS);
		low += 0.35 * (1.0 - sunVisibility) * (1.0 - rainStrengthS);
		if (low < 0.01) return color;
		float a = max(eyeAltitude - 62.0, 0.0) * 0.075, b = max(eyeAltitude + worldPos.y - 62.0, 0.0) * 0.075;
		float thick = abs(b - a) < 0.01 ? exp(-a) : (exp(-a) - exp(-b)) / (b - a);
		float mist = (1.0 - exp(-max(lViewPos - 10.0, 0.0) * thick * 0.0030 * low * MIST_STRENGTH)) * eBS;
		float to = max(dot(nViewPos, sunVec), 0.0);
		vec3 glow = lightCol * (0.22 + 0.30 * to * to + 1.1 * pow2(pow2(to * to)) * sunVisibility) + ambientCol * 0.40;
		return mix(color, glow, mist);
	}
#endif
#endif

vec3 WaterFog(vec3 color, float lViewPos, float fogrange) {"""),
 ("""				color.rgb = Fog2(color.rgb, lViewPos, worldPos);
			#endif
""", """				color.rgb = Fog2(color.rgb, lViewPos, worldPos);
			#endif
			#if defined LOW_MIST && defined OVERWORLD
				color.rgb = LowMist(color.rgb, nViewPos, lViewPos, worldPos);
			#endif
"""))
ed('lib/common.glsl', ("    #define LIGHT_SHAFTS\n", "    #define BOUNCE_LIGHT\n    #define BOUNCE_STRENGTH 1.00 //[0.50 0.75 1.00 1.25 1.50 2.00]\n    #define LOW_MIST\n    #define MIST_STRENGTH 1.00 //[0.25 0.50 0.75 1.00 1.50 2.00 3.00]\n    #define LIGHT_SHAFTS\n"))
ed('shaders.properties', ("screen.LIGHTING=<empty> <empty> [OVERWORLD_COLOR] NETHER_I", "screen.LIGHTING=BOUNCE_LIGHT BOUNCE_STRENGTH LOW_MIST MIST_STRENGTH [OVERWORLD_COLOR] NETHER_I"))
# shafts of light: looked for along the whole way to the wall instead of at ten fixed distances
open(B + 'lib/atmospherics/macondoBeams.glsl', 'w', encoding='utf-8', newline='\n').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beams.glsl'), encoding='utf-8').read())
ed('lib/atmospherics/volumetricLight.glsl', ("//Volumetric light from Robobo1221 (highly modified)\n", """#if defined OVERWORLD && defined BEAMS
	#include "/lib/atmospherics/macondoBeams.glsl"
#endif

//Volumetric light from Robobo1221 (highly modified)
"""), ("""	vec3 vl = vec3(0.0);

	#if AA > 1
		float ditherAnimate""", """	vec3 vl = vec3(0.0);

	#ifdef BEAMS
		#ifdef OVERWORLD
			if (isEyeInWater == 0) return AirLight(depth0, depth1, vlAlbedo, dither, cosS);
		#endif
	#endif

	#if AA > 1
		float ditherAnimate"""))
ed('program/composite.glsl', ("	uniform sampler2D shadowcolor0;\n", "	uniform sampler2D shadowcolor0;\n	uniform sampler2D shadowcolor1;\n"))
ed('program/shadow.glsl', ('albedoCS.rgb *= 1.0 - albedo.a * albedo.a;', 'albedoCS.rgb *= water > 0.5 ? 1.0 - albedo.a * albedo.a : 1.0 - 0.35 * albedo.a * albedo.a; //a church window lets the sun in, in its colours'))
ed('program/composite1.glsl', ("				vl *= NdotU * NdotU;\n", """				#ifndef BEAMS
					vl *= NdotU * NdotU;
				#endif
"""), ("				vl *= mix(1.0, LIGHT_SHAFT_NOON_MULTIPLIER * 0.4, timeBrightness * (1.0 - rainStrengthS * 0.8));\n", """				#ifdef BEAMS
					vl *= mix(1.0, 0.75, timeBrightness * (1.0 - rainStrengthS * 0.8));
				#else
					vl *= mix(1.0, LIGHT_SHAFT_NOON_MULTIPLIER * 0.4, timeBrightness * (1.0 - rainStrengthS * 0.8));
				#endif
"""), ("		float vlFactor = (1.0 - min((timeBrightness)*2.0, 0.75));\n", """		#ifdef BEAMS
			float vlFactor = 1.0 - 0.35 * timeBrightness;
		#else
			float vlFactor = (1.0 - min((timeBrightness)*2.0, 0.75));
		#endif
"""))
ed('lib/common.glsl', ("    #define LIGHT_SHAFTS\n", "    #define LIGHT_SHAFTS\n    #define BEAMS\n    #define BEAM_STEPS 24 //[10 14 18 24 32 48 96]\n    #define BEAM_STRENGTH 1.00 //[0.25 0.50 0.75 1.00 1.25 1.50 2.00 3.00]\n    #define BEAM_REACH 96.0 //[48.0 64.0 96.0 128.0 160.0]\n"))
ed('shaders.properties', ("screen.LIGHTING=BOUNCE_LIGHT", "screen.LIGHTING=BEAMS BEAM_STRENGTH BEAM_STEPS BEAM_REACH BOUNCE_LIGHT"))
# a setting sun in thin rain: the veil of cloud before it began at a line straight across it
ed('program/gbuffers_skybasic.glsl',("roundSunMoon *= pow2(pow2(pow2(pow2(pow2(1.0 - cloudMaskR * cloudMaskR * rainStrengthS)))));","roundSunMoon *= pow2(pow2(pow2(pow2(pow2(1.0 - cloudMaskR * cloudMaskR * rainStrengthS * smoothstep(0.025, 0.16, NdotU))))));"),
 ("roundSunMoon *= pow2(1.0 - rainStrengthS);","roundSunMoon *= pow2(pow2(1.0 - rainStrengthS));"))
# eyes that get used to the dark, gently
ed('program/composite5.glsl',("\t\tcolor /= 2.5 * clamp(tempExposure, 0.001, 0.5) + 0.125;","\t\tcolor /= pow(2.5 * clamp(tempExposure, 0.001, 0.5) + 0.125, EYE_ADAPTION);"))
ed('lib/common.glsl',("    #define VIGNETTE 1","    #define EYE_ADAPTION 0.35 //[0.10 0.15 0.20 0.25 0.30 0.35 0.40 0.50 0.60 0.80 1.00]\n    #define VIGNETTE 1"))
ed('shaders.properties',("screen.TONEMAP=<empty> <empty> AUTO_EXPOSURE <empty>","screen.TONEMAP=<empty> <empty> AUTO_EXPOSURE EYE_ADAPTION"))
# what the pack has but leaves off (defines); values
on=[a for a in ON if '=' not in a]; val=dict(a.split('=') for a in ON if '=' in a); p=B+'lib/common.glsl'; s=open(p,encoding='utf-8',newline='').read()
for o in on:
    if o[0]=='-': s,n=re.subn(r'(?m)^(\s*)#define '+o[1:]+r'(?=\s*$)',r'\1//#define '+o[1:],s)
    else: s,n=re.subn(r'(?m)^(\s*)//#define '+o+r'(?=\s*$)',r'\1#define '+o,s)
    assert n==1,(o,n)
for k,v in val.items():
    s,n=re.subn(r'(?m)^(\s*#define '+k+r'\s+)\S+',lambda m:m[1]+v,s); 
    assert n==1,(k,n)
open(p,'w',encoding='utf-8',newline='').write(s)

TEXT = {'LENS_WATER': ('Water On Lens', 'A sheet of water and running drops when you come up out of water.', '出水时镜头上的水', '从水里出来时，水帘滑落，水珠挂在镜头上慢慢流下来。'), 'LENS_WATER_STRENGTH': ('Water On Lens Strength', 'How much the water bends the picture.', '镜头水的强度', '水把画面扭曲得多厉害。'),
        'LENS_RAIN': ('Rain On Lens', 'Drops of rain on the lens, more when you look up.', '镜头上的雨滴', '下雨时有几滴落在镜头上，抬头看会更多。'), 'SHORE_FOAM': ('Shore Foam', 'White lace where water touches something, threads in waterfalls.', '岸边水沫', '水碰到岸和石头的地方有白沫，瀑布有水丝。'),
        'BOUNCE_LIGHT': ('Bounced Light', 'Warm light thrown back by what the sun hits.', '反弹光', '太阳照到的地面和墙，把暖光弹回阴影里。'), 'BOUNCE_STRENGTH': ('Bounced Light Strength', 'How strong it is.', '反弹光强度', '反弹光有多强。'),
        'BEAMS': ('Shafts Of Light', 'Light that stands in the air behind trees and windows, coloured by coloured glass.', '光束', '树缝、门窗里漏进来的光柱，彩色玻璃会把它染上颜色。'), 'BEAM_STRENGTH': ('Shafts Strength', 'How bright they are.', '光束强度', '光柱有多亮。'), 'BEAM_STEPS': ('Shafts Quality', 'More steps, finer shafts, fewer pictures a second.', '光束精细度', '越高越细，越吃显卡。'), 'BEAM_REACH': ('Shafts Reach', 'How far away they are drawn, in blocks.', '光束距离', '多远以内有光柱，单位是格。'),
        'LOW_MIST': ('Low Mist', 'Mist near the ground when the sun is low, bright towards the sun.', '低处的薄雾', '清晨和傍晚贴着地面的雾，朝太阳那边发亮。'), 'MIST_STRENGTH': ('Low Mist Strength', 'How thick it is.', '薄雾浓度', '雾有多浓。'),
        'WATER_DEPTH': ('Water Depth Colour', 'How fast water gets deep blue green.', '水的深浅', '数值越大，水越快变深变浑。'), 'WAVES': ('Wave Height', 'How steep the small waves are.', '水波', '水面起伏多大。'),
        'EYE_ADAPTION': ('Eye Adaption Strength', 'How far Auto Exposure goes.', '眼睛适应的强度', '自动曝光调整得多厉害。')}
for f, k in (('en_us', 0), ('zh_cn', 2)):
    p = B + f'lang/{f}.lang'; t = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; open(p, 'w', encoding='utf-8', newline='').write(t + nl + nl.join(f'option.{o}={v[k]}{nl}option.{o}.comment={v[k + 1]}' for o, v in TEXT.items()) + nl)
open(R + '/Macondo Light.txt', 'w', encoding='utf-8', newline='\r\n').write("""Macondo Light 1.2

由 Complementary Shaders 4.7.2 修改而来，原作者 EminGT，基于 Capt Tatsu 的 BSL Shaders。原来的许可 License.txt 原样留在里面。
加的：重写的水面（有深有浅、波浪互相推挤、岸边一圈细水线、瀑布的水流）、出水时镜头上的水膜和水滴、下雨时偶尔落在镜头上的雨滴、阳光照到地面再弹回来的暖光、树缝和门窗里漏下来的一根根光柱、清晨和傍晚贴地的薄雾、眼睛适应明暗。
打开的：水下折射、投射到水底的光斑、水的吸收、彩色投影、材质凹凸、树叶摇动、雨天积水倒影、更细的光束。
调过的：水色、清晨和傍晚的阳光、灯光亮度。
""")
i = os.path.join(R, 'Information.txt'); t = open(i, encoding='utf-8').read(); open(i, 'w', encoding='utf-8').write('Macondo Light 是改过的版本。它有问题请不要去找 Complementary 的作者，到 Macondo 的发布页说。下面是原来的内容。\nMacondo Light is a changed version. If it has a problem, please do not turn to the authors of Complementary, but to the page of Macondo. What follows is their own text.\n\n' + t)
with zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in os.walk(R):
        for f in sorted(fs): z.write(os.path.join(d, f), os.path.relpath(os.path.join(d, f), R))
__import__('shutil').rmtree(D); print(sys.argv[2], os.path.getsize(sys.argv[2]))
