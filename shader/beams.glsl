//Light in the air: the way from the eye to the first surface is looked at in BEAM_STEPS places, is it in the sun there? Close walls get all the steps, so the light from a window stands in a room as a shaft.
//Coloured glass colours it. Where all of the way is in the sun there is nothing to see but haze, so that is held back and the shafts stand out.
vec3 AirLight(float depth0, float depth1, vec3 vlAlbedo, float dither, float cosS) {
	#if AA > 1
		dither = fract(dither + 1.61803398875 * mod(float(frameCounter), 3600.0));
	#endif
	float reach = min(vlAlbedo == vec3(0.0) ? min(depth0, depth1) : depth1, BEAM_REACH);
	vec4 v = gbufferProjectionInverse * (vec4(texCoord.st, GetDistX(reach), 1.0) * 2.0 - 1.0);
	vec4 w = gbufferModelViewInverse * vec4(v.xyz / v.w, 1.0);
	vec3 a = (shadowProjection * (shadowModelView * vec4(0.0, 0.0, 0.0, 1.0))).xyz;
	vec3 b = (shadowProjection * (shadowModelView * vec4(w.xyz, 1.0))).xyz;
	float low = pow2(1.0 - timeBrightness) * sunVisibility;
	float inside = 1.0 - smoothstep(0.55, 1.00, eBS);
	float stepBase = 1.0 / float(BEAM_STEPS), before = 0.0, all = 0.0;
	vec3 sum = vec3(0.0);
	for (int i = 0; i < BEAM_STEPS; i++) {
		float next = pow((float(i) + 1.0) * stepBase, 1.6);
		float u = mix(before, next, dither);
		vec3 p = mix(a, b, u);
		p.xy /= 1.0 - shadowMapBias + length(p.xy) * shadowMapBias;
		p.z *= 0.2;
		p = p * 0.5 + 0.5;
		vec3 lit = vec3(1.0);
		if (length(p.xy * 2.0 - 1.0) < 1.0) {
			lit = vec3(shadow2D(shadowtex0, p).z);
			#ifdef COLORED_SHADOWS
				if (lit.r < 0.999 && shadow2D(shadowtex1, p).z > 0.999) lit += (1.0 - lit) * texture2D(shadowcolor1, p.xy).rgb * 1.6;
			#endif
		}
		if (u * reach > depth0) lit *= vlAlbedo;
		float thick = (next - before) * reach * (0.55 + 2.1 * low * exp(-max(eyeAltitude + w.y * u - 62.0, 0.0) * 0.055) + (1.0 + 16.0 * inside) * exp(-u * reach * 0.045));
		sum += lit * thick;
		all += thick;
		before = next;
	}
	float share = clamp(dot(sum, vec3(0.333)) / max(all, 0.001), 0.0, 1.0);
	float to = max(cosS, 0.0);
	float phase = 0.42 + 0.30 * inside + 0.55 * to * to + 1.10 * pow2(pow2(to * to));
	vec3 light = (1.0 - exp(-sum * 0.0165 * BEAM_STRENGTH)) * phase * mix(0.72 + 0.28 * inside, 1.0, low) * (1.0 - (0.86 - 0.22 * low) * smoothstep(0.22, 0.90, share));
	return sqrt(clamp(light, 0.0, 1.0));
}
