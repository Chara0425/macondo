//The surface of the water: a short sum of waves with sharp crests that push one another along. Their slope falls out of the same sum, so one round gives height and normal.
//p = place in blocks, far_ = distance to the eye (waves too fine to be seen there are left out); gives the slope in x and z and the height from 0 to 1
vec3 WaterSurface(vec2 p, float far_) {
	float t = frametime * 0.8 * WATER_SPEED;
	float freq = 0.70, speed = 1.30, weight = 1.0, turn = 0.6, all = 0.0, high = 0.0;
	vec2 slope = vec2(0.0);
	for (int i = 0; i < 13; i++) {
		vec2 dir = vec2(sin(turn), cos(turn));
		float x = dot(dir, p) * freq + t * speed;
		float w = exp(sin(x) - 1.0);
		float dw = w * cos(x);
		float keep = weight * (1.0 - smoothstep(0.5, 1.6, freq * far_ * 0.010));
		slope += dir * dw * freq * keep;
		high += w * keep;
		all += weight;
		p -= dir * dw * weight * 0.32;
		weight *= 0.79; freq *= 1.235; speed *= 1.09; turn += 2.39996;
	}
	return vec3(slope, high) / all;
}

#ifdef SHORE_FOAM
	//How far it is to the next solid thing beside this point of the surface, up to 0.42 blocks: a ring of twelve looks into the depth picture; the share of them that meets something tells the distance to a straight edge
	float ShoreDistance(vec3 worldPos, float dither) {
		float met = 0.0;
		for (int i = 0; i < 12; i++) {
			float a = (float(i) + dither) * 0.523599;
			vec4 q = gbufferModelView * vec4(worldPos + vec3(cos(a), 0.0, sin(a)) * 0.42, 1.0);
			vec4 c = gbufferProjection * q;
			vec2 s = c.xy / c.w * 0.5 + 0.5;
			float gap = length(ScreenToView(vec3(s, texture2D(depthtex1, s).r))) - length(q.xyz);
			met += float(gap > -0.9 && gap < 0.12);
		}
		return 0.42 * cos(3.14159 * min(met / 12.0, 0.5));
	}
#endif
