shader_type spatial;
render_mode unshaded, cull_back, blend_mix, depth_draw_never;

// The thin panes sit in cut openings. Inside, milky daylight diffuses the
// street; outside, a subtler sky sheen keeps the joinery and diners visible.
uniform int cape_time = 0;
varying vec3 local_p;
varying float interior;

void vertex() {
	local_p = VERTEX;
	interior = step(0.5, VERTEX.x < -4.4 ? NORMAL.x : (VERTEX.x > 4.4 ? -NORMAL.x : -NORMAL.z));
}
void fragment() {
	float u = abs(local_p.x) > 4.4 ? local_p.z : local_p.x;
	float stripe = 1.0 - smoothstep(0.03, 0.22, abs(fract((u + local_p.y * 0.52) * 0.43) - 0.48));
	float edge = 1.0 - max(dot(normalize(NORMAL), normalize(VIEW)), 0.0);
	float vent = step(4.4, local_p.x);
	vec3 tint = mix(vec3(0.54, 0.71, 0.85), vec3(1.12, 1.03, 1.11), interior);
	float opacity = mix(0.31, 0.66, interior);
	if (cape_time == 1) {
		tint = mix(vec3(0.66, 0.43, 0.34), vec3(0.78, 0.46, 0.33), interior);
		opacity = mix(0.32, 0.48, interior);
	} else if (cape_time == 2) {
		tint = mix(vec3(0.55, 0.34, 0.17), vec3(0.035, 0.074, 0.12), interior);
		opacity = mix(0.28, 0.56, interior);
	}
	ALBEDO = mix(tint * (0.964 + 0.045 * stripe), vec3(0.048, 0.073, 0.095), vent);
	ALPHA = clamp(opacity + 0.14 * edge * edge + 0.05 * stripe + vent * 0.12, 0.0, 0.91);
}
