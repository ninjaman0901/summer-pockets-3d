shader_type spatial;
render_mode specular_disabled, diffuse_burley;

// Torishirojima interior rural country lane & wooded trail shader.
// Transforms stark flat grey footways.json ribbons and untextured dirt trails
// into warm, sun-dappled Seto Inland Sea weathered gravel/earth lanes with
// organic mossy grass-feathered verges that match IslandGround-col seamlessly.

varying vec3 world_pos;
varying vec3 tint;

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

float fbm4(vec2 p) {
	const mat2 rot = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8));
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++) {
		v += a * vnoise(p);
		p = rot * p * 2.03 + vec2(17.1, 31.7);
		a *= 0.5;
	}
	return v * 1.066667;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	tint = COLOR.rgb;
}

void fragment() {
	vec2 land = world_pos.xz;
	float dist = length(VERTEX);
	float near_detail = 1.0 - smoothstep(6.0, 34.0, dist);
	float far_blend = smoothstep(80.0, 260.0, dist);

	// 1. Exact IslandGround-col meadow & hillside forest grass match (linear RGB).
	// Sampled central valley median/mean: (0.214, 0.344, 0.103), p10..p90 +/-12%.
	// Sampled ForestPass hillside (y = 12..18m): (0.118, 0.233, 0.081).
	float hill_t = smoothstep(5.2, 15.5, world_pos.y);
	vec3 valley_grass = vec3(0.214, 0.344, 0.103);
	vec3 forest_grass = vec3(0.118, 0.233, 0.081);
	float meadow_wave = fbm3(land * 0.045) - 0.5;
	vec3 grass_base = mix(valley_grass, forest_grass, hill_t) * (1.0 + 0.16 * meadow_wave);
	if (near_detail > 0.005) {
		grass_base += vec3(0.012, 0.020, 0.004) * (vnoise(land * 2.9) - 0.5) * near_detail;
	}

	// 2. Domain-warped organic coordinates (breaks ruler-straight symmetry).
	vec2 warp = vec2(
		fbm3(land * 0.075 + vec2(3.7, 1.9)),
		fbm3(land * 0.075 + vec2(11.3, 7.1))
	) - 0.5;
	vec2 organic_xz = land + warp * 3.0;

	// 3. Separate footways.json paved interior roads (tint.b ~ 0.365..0.443)
	//    from natural earth trails ForestPass / ReservoirWalk (tint.b ~ 0.085..0.285).
	float is_paved = smoothstep(0.31, 0.35, tint.b);

	// Keep the 4 interior 4-way crossroads free of crossing verge stripes where
	// a higher road ribbon (+4.8..5.3cm) overlaps a lower road (+4.5..4.7cm).
	float junc = 0.0;
	junc = max(junc, 1.0 - smoothstep(1.85, 3.15, length(land - vec2(-108.0, 15.0))));
	junc = max(junc, 1.0 - smoothstep(1.85, 3.15, length(land - vec2(-231.0, 3.0))));
	junc = max(junc, 1.0 - smoothstep(1.85, 3.15, length(land - vec2(-263.0, 4.0))));
	junc = max(junc, 1.0 - smoothstep(1.85, 3.15, length(land - vec2(-131.0, -42.0))));

	// 4. Wavy mossy grass-feathered verges + opaque alpha-scissor silhouette.
	// Distance-filtered noise keeps far aerial views 100% shimmer-free while
	// close walking views show crisp wild-clover and grass-tuft contours.
	float verge_wave = fbm4(organic_xz * 0.18);
	float verge_tuft = vnoise(organic_xz * 1.45);
	float verge_fine = vnoise(land * 4.8);
	float verge_n = verge_wave * 0.56 + verge_tuft * 0.30 + verge_fine * 0.14;
	float verge_alpha_n = mix(verge_wave, verge_n, 0.35 + 0.65 * near_detail);

	// Paved lanes: COLOR.r ramps 0.400 (outer edge v0/v32) -> 0.4863 (v1..v31).
	float edge_paved = clamp((tint.r - 0.400) / 0.0863, 0.0, 1.0);
	float paved_alpha = smoothstep(0.0, 0.68, edge_paved + (verge_alpha_n - 0.50) * 0.56);
	paved_alpha = max(paved_alpha, junc);
	float paved_mask = smoothstep(0.46, 0.96, paved_alpha + (verge_n - 0.50) * 0.25);
	paved_mask = mix(paved_mask, 1.0, junc);

	// Natural dirt trails (ForestPass / ReservoirWalk): COLOR.r ramps ~0.18
	// across the 0.8m outer shoulders -> ~0.44 at center. Discarding the outer
	// verge lets real IslandGround-col grass & hillside shade show through with
	// zero artificial green stripe and a genuinely meandering wavy trail edge!
	float trail_alpha = smoothstep(0.114, 0.278, tint.r + (verge_alpha_n - 0.50) * 0.147);
	float trail_mask = smoothstep(0.214, 0.415, tint.r + (verge_alpha_n-0.50)*0.163);

	float alpha_cut = mix(trail_alpha, paved_alpha, is_paved);
	float road_mask = mix(trail_mask, paved_mask, is_paved);

	// 5. Warm sunlit Seto Inland Sea weathered country lane palette (summer ochre-sandstone).
	vec3 weathered_earth = vec3(0.392, 0.354, 0.252);
	vec3 warm_gravel = vec3(0.472, 0.428, 0.318);
	vec3 pale_sandstone = vec3(0.522, 0.478, 0.372);
	vec3 woodland_earth = vec3(0.325, 0.282, 0.184);
	vec3 mossy_clover = vec3(0.242, 0.354, 0.124);

	float wear_macro = fbm4(organic_xz * 0.26 + vec2(-7.3, 4.1));
	float wear_med = vnoise(organic_xz * 1.15);
	float gravel_m = vnoise(land * 3.8);

	vec3 lane_col = mix(weathered_earth, warm_gravel, smoothstep(0.26, 0.68, wear_macro));
	lane_col = mix(
		lane_col,
		pale_sandstone,
		smoothstep(0.58, 0.85, wear_macro * 0.70 + wear_med * 0.30) * 0.52
	);
	lane_col = mix(lane_col, woodland_earth, hill_t * (1.0 - is_paved) * 0.42);

	// Organic mossy-clover & rural meadow creep patches (subtle sunlit-verge
	// tufts up close; broader dappled green breakup at aerial overview height).
	float creep_macro = fbm4(organic_xz * 0.15 + vec2(9.4, -5.8));
	float creep_clump = vnoise(organic_xz * 0.82 + vec2(-2.1, 6.7));
	float creep_field = creep_macro * 0.66 + creep_clump * 0.34;
	float creep_thresh = mix(0.55, 0.44, far_blend) - (1.0 - is_paved) * 0.04;
	float moss_patch = smoothstep(creep_thresh, creep_thresh + 0.20, creep_field);
	moss_patch *= (1.0 - junc * 0.75);
	vec3 creep_col = mix(mossy_clover, grass_base, 0.35 + 0.45 * far_blend);
	lane_col = mix(lane_col, creep_col, moss_patch * mix(0.42, 0.66, far_blend));

	// Close-up weathered gravel grit & pale sandstone pebble flecks.
	float grit_mid = (gravel_m - 0.5) * 0.044;
	float grit_fine = 0.0;
	float pebble_fleck = 0.0;
	if (near_detail > 0.005) {
		float g1 = vnoise(land * 19.5);
		float g2 = vnoise(land * 52.0);
		grit_fine = near_detail * (0.040 * (g1 - 0.5) + 0.026 * (g2 - 0.5));
		pebble_fleck = near_detail * smoothstep(0.73, 0.90, g1 * 0.55 + g2 * 0.45);
	}
	lane_col += vec3(grit_mid + grit_fine);
	lane_col += vec3(0.048, 0.043, 0.032) * pebble_fleck * (1.0 - moss_patch * 0.7);

	// 6. Dappled overhead tree-canopy sun/shade mottling (scale 0.095..0.21).
	float canopy_macro = fbm3(land * 0.095 + vec2(14.2, -8.6));
	float canopy_med = vnoise(organic_xz * 0.21 + vec2(-6.4, 9.1));
	float dapple_val = canopy_macro * 0.62 + canopy_med * 0.38;
	float sunlit = smoothstep(0.35, 0.65, dapple_val);
	vec3 dapple_tint = mix(vec3(0.80, 0.85, 0.80), vec3(1.05, 1.03, 0.98), sunlit);

	// 7. Compose grass verge -> soft clover transition -> weathered country lane.
	vec3 col = mix(grass_base, lane_col, road_mask);
	float rim = road_mask * (1.0 - road_mask) * 4.0;
	col = mix(col, mossy_clover, rim * 0.22 * (1.0 - junc));
	col *= mix(vec3(1.0), dapple_tint, smoothstep(0.0, 0.45, road_mask));

	// Two foot-worn breaks in the WEST verge only, where the original road
	// touches the clinic apron. The road centre, alpha and height stay native.
	if(land.x< -398.25 && land.x> -401.26 && land.y>48.5 && land.y<71.7){
		vec2 local=land-vec2(-411.,55.);
		float nib=near_detail*(gravel_m-.5)*.16;
		float mouth=1.-smoothstep(.62,1.47,abs(local.y+4.71+.72*(local.x-9.85)+nib));
		mouth*=1.-smoothstep(10.24,10.82,local.x);
		float yard=1.-smoothstep(.89,1.73,abs(local.y-14.07+.06*(local.x-11.8)+nib));
		yard*=1.-smoothstep(12.12,12.69,local.x-.19*(local.y-14.07));
		col=mix(col,lane_col*mix(vec3(.981,.976,.94),vec3(1.),sunlit),max(mouth,.92*yard));
	}
	ALBEDO = clamp(col, vec3(0.0), vec3(1.0));
	ALPHA = alpha_cut;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.96;
}
