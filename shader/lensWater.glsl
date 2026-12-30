//Water on the lens. Out of water: a sheet runs off, then a few drops are left; some dry, some slide down and leave a thin track. In the rain now and then one lands, more when one looks up.
//A drop is a small thick lens: in it one sees the picture upside down and small, a little out of focus. It has no painted highlights.
//t = seconds since the camera left the water, worked out from lensWater, which falls to a hundredth in 6 seconds.

float LensHash(float n) { return fract(sin(n * 127.1) * 43758.5453); }
vec3 LensHash3(vec2 p) {
	vec3 q = vec3(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)), dot(p, vec2(419.2, 371.9)));
	return fract(sin(q) * 43758.5453);
}

//Everything below adds to these: how far the picture is bent, how much water is here, how near the rim
vec2 lensBend = vec2(0.0);
float lensDrop = 0.0, lensRim = 0.0;

//d = place inside a drop, from -1 to 1; r = its size on the screen; form = a number that makes its outline its own
void LensPut(vec2 d, float r, float strength, float form) {
	if (dot(d, d) > 1.7) return;
	d.y *= d.y < 0.0 ? 1.10 : 0.94;                                              //heavier below
	float a = atan(d.x, d.y);
	d *= 1.0 + 0.10 * sin(a * 2.0 + form * 6.28) + 0.06 * sin(a * 3.0 + form * 17.0);
	float q = length(d);
	if (q >= 1.0) return;
	float m = smoothstep(1.0, 0.86, q) * strength;
	lensBend = mix(lensBend, -d * r * mix(2.2, 5.0, q * q), m);
	lensRim = mix(lensRim, smoothstep(0.55, 1.0, q), m);
	lensDrop = max(lensDrop, m);
}

//Drops that stay where they are and dry
void LensBeads(vec2 uv, float cells, float t, float amount, float small, float large) {
	vec2 p = uv * cells;
	vec3 h = LensHash3(floor(p) + cells);
	if (h.y > amount) return;
	float life = 1.0 - smoothstep(1.0 + 1.6 * h.z, 2.2 + 2.6 * h.z, t);
	if (life <= 0.0) return;
	float r = mix(small, large, h.z * h.z) * (0.55 + 0.45 * life);
	vec2 d = fract(p) - 0.5 - (vec2(h.x, h.y / amount) - 0.5) * (0.90 - 2.0 * r);
	LensPut(d / r, r / cells, smoothstep(0.0, 0.35, life), h.x);
}

//At most one drop in a column: it starts somewhere, sticks, slips, and leaves a thin wet track
void LensRunner(vec2 uv, float columns, float t, float seed, float amount) {
	float x = uv.x * columns;
	float c = floor(x) + seed;
	if (LensHash(c + 5.1) > amount) return;
	float a = LensHash(c), b = LensHash(c + 17.3), e = LensHash(c + 41.7);
	float s = t - 0.20 - 1.4 * b;
	if (s <= 0.0) return;
	float w = 2.6 + 3.0 * e;
	float top = 0.55 + 0.50 * e;
	float y = top - (0.13 + 0.22 * a) * (s - 0.9 * sin(w * s) / w);
	float r = 0.10 + 0.07 * a;
	float way = 0.5 + 0.13 * sin(uv.y * 7.0 + a * 6.28) + 0.05 * sin(uv.y * 17.0 + b * 6.28);
	float fade = 1.0 - smoothstep(3.6, 5.4, t);
	vec2 d = vec2((fract(x) - way) / r, (uv.y - y) * columns / r);
	if (d.y > 0.0 && uv.y < top) {
		float n = d.x / 0.42;
		float dry = exp(-(uv.y - y) * 6.0) * fade * max(1.0 - n * n, 0.0);
		lensBend.x += -n * r / columns * 0.9 * dry;
		lensDrop = max(lensDrop, 0.35 * dry);
	}
	d.y *= d.y > 0.0 ? 0.70 : 1.0;                                               //a short tail above
	LensPut(d, r / columns, fade, b);
}

//The smooth waves of the noise picture, from 0 to 1
float LensNoise(vec2 p) { return texture2D(noisetex, p).g; }

void LensSheet(vec2 uv, float t) {
	float edge = 1.38 - 1.55 * t + 0.34 * (LensNoise(vec2(uv.x * 0.035, 0.31)) - 0.5) + 0.12 * (LensNoise(vec2(uv.x * 0.12, 0.73 + t * 0.01)) - 0.5); //the sheet hangs from the bottom up to here
	float fade = 1.0 - smoothstep(0.55, 1.10, t);
	float in_ = smoothstep(0.0, 0.10, edge - uv.y) * fade;
	vec2 flow = vec2(uv.x * 0.050, uv.y * 0.016 + t * 0.030);
	float h = LensNoise(flow);
	vec2 k = vec2(h - LensNoise(flow + vec2(0.004, 0.0)), h - LensNoise(flow + vec2(0.0, 0.004)));
	lensBend += k * vec2(0.13, 0.10) * in_;
	lensDrop = max(lensDrop, 0.5 * in_);
	lensBend.y -= 0.028 * exp(-pow2((edge - uv.y - 0.030) * 30.0)) * fade;
}

void LensRain(vec2 uv, float cells, float amount) {
	vec2 p = uv * cells;
	vec2 cell = floor(p);
	vec3 h = LensHash3(cell + cells + 7.0);
	float when = frameTimeCounter * (0.07 + 0.06 * h.x) + h.z;
	float age = fract(when);
	vec3 g = LensHash3(cell + floor(when) * 3.7);
	if (g.x > amount) return;
	float r = mix(0.05, 0.13, g.z * g.z) * smoothstep(0.0, 0.012, age) * (1.0 - smoothstep(0.35, 0.95, age));
	if (r <= 0.0) return;
	vec2 d = fract(p) - 0.5 - (vec2(g.x / amount, g.y) - 0.5) * (0.90 - 2.0 * r) + vec2(0.0, 0.16 * g.z * age * age);
	LensPut(d / r, r / cells, 1.0, g.y);
}

void LensWater(vec2 coord) {
	vec2 uv = vec2(coord.x * viewWidth / viewHeight, coord.y);
	#ifdef LENS_WATER
		if (isEyeInWater == 0 && lensWater > 0.012) {
			float t = -1.303 * log(lensWater);
			LensSheet(uv, t);
			LensBeads(uv + 3.1, 6.0, t, 0.06, 0.09, 0.15);
			LensBeads(uv + 7.7, 3.5, t, 0.14, 0.08, 0.16);
			LensRunner(uv, 5.0, t, 3.0, 0.45);
		}
	#endif
	#ifdef LENS_RAIN
		if (isEyeInWater == 0) {
			float up = clamp(0.10 - gbufferModelView[1].z * 1.3, 0.0, 1.0); //hardly any when one looks ahead
			float wet = rainStrengthS * isRainy * smoothstep(0.80, 1.0, eyeBrightnessSmooth.y / 240.0) * up;
			if (wet > 0.01) LensRain(uv, 4.0, 0.24 * wet);
		}
	#endif
	lensBend *= LENS_WATER_STRENGTH;
}
