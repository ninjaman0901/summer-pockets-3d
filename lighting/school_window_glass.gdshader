shader_type spatial;
render_mode cull_disabled, blend_mix, unshaded, depth_draw_never, shadows_disabled;
uniform int cape_time = 0;
varying vec3 p;

void vertex() {
	p = VERTEX;
}

void fragment() {
	float f = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 2.6);
	float dist = length(VERTEX);
	float far_pane = smoothstep(14.0, 34.0, dist);
	float t = clamp((p.y - 1.0) / 5.0, 0.0, 1.0);
	vec3 sky = mix(vec3(0.42, 0.60, 0.76), vec3(0.66, 0.84, 0.96), t);
	if (cape_time == 1) {
		sky = mix(vec3(0.76, 0.48, 0.36), vec3(0.95, 0.72, 0.46), t);
	} else if (cape_time == 2) {
		sky = vec3(0.16, 0.22, 0.34);
	}
	float gloss = smoothstep(0.55, 0.92, sin((p.x * 0.45 + p.y * 1.15 + p.z * 0.45) * 1.8) * 0.5 + 0.5) * 0.08;
	ALBEDO = mix(sky + gloss, vec3(0.86, 0.94, 1.0), f * 0.62);
	ALPHA = mix(0.12 + 0.20 * f, 0.74, far_pane);
}
