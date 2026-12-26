shader_type spatial;
render_mode specular_disabled, diffuse_burley;

// Torishirojima organic summer hillside & foothill grass shader.
// Matches IslandGround-col linear vertex palette directly (NO double-gamma washout,
// NO pastel sky emission) so sculpted foothills, 270-deg School wooded hillsides,
// and Kamome mossy embankments blend seamlessly into ground.glb.

varying vec3 world_pos;
varying vec3 vcol;
varying vec3 wnorm;

float hash21(vec2 p) {
	vec3 q = fract(p.xyx * vec3(0.1213, 0.1371, 0.1647));
	q += dot(q, q.yzx + 19.31);
	return fract((q.x + q.y) * q.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
		u.y
	);
}

float fbm3(vec2 p) {
	const mat2 rot = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8));
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 3; i++) {
		v += a * vnoise(p);
		p = rot * p * 2.03 + vec2(17.1, 31.7);
		a *= 0.5;
	}
	return v * 1.142857;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	vcol = COLOR.rgb;
}

void fragment() {
	vec2 land = world_pos.xz;
	float dist = length(VERTEX);
	float near_detail = 1.0 - smoothstep(10.0, 48.0, dist);

	// Exact IslandGround-col linear RGB grass tones (sampled in rural_island_lane.gdshader):
	// valley meadow: (0.214, 0.344, 0.103), forested hillside (y >= 15.5m): (0.118, 0.233, 0.081)
	float hill_t = smoothstep(5.0, 17.0, world_pos.y);
	vec3 valley_grass = vec3(0.214, 0.344, 0.103);
	vec3 forest_grass = vec3(0.118, 0.233, 0.081);
	vec3 ground_match = mix(valley_grass, forest_grass, hill_t);

	// Preserve subtle local artistic variation from baked vertex colors while staying anchored to ground.glb
	vec3 base = mix(ground_match, clamp(vcol, vec3(0.04, 0.08, 0.02), vec3(0.28, 0.42, 0.15)), 0.38);

	// Multi-scale Seto Inland Sea summer meadow & woodland turf undulation
	float macro_wave = fbm3(land * 0.042) - 0.5;
	float mid_patch = fbm3(land * 0.22 + vec2(5.7, -3.1)) - 0.5;
	vec3 col = base * (1.0 + 0.18 * macro_wave + 0.14 * mid_patch);

	// Warm sunlit meadow warmth on upper crests, cooler lush moss on steeper shaded slopes
	float steep = 1.0 - smoothstep(0.45, 0.90, clamp(wnorm.y, 0.0, 1.0));
	col = mix(col, col * vec3(0.86, 0.94, 0.88), steep * 0.42);
	col = mix(col, col * vec3(1.06, 1.01, 0.88), smoothstep(0.05, 0.45, macro_wave) * 0.35);

	// Crisp near-field grass blades & clover grain when walking nearby
	if (near_detail > 0.008) {
		float g1 = vnoise(land * 3.1) - 0.5;
		float g2 = vnoise(land * 18.5) - 0.5;
		col += vec3(0.015, 0.024, 0.006) * (g1 * 0.65 + g2 * 0.35) * near_detail;
	}

	ALBEDO = clamp(col, vec3(0.015), vec3(0.92));
	ROUGHNESS = 0.96;
}
