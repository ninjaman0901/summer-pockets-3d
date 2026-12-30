shader_type spatial;
render_mode cull_back;
uniform int cape_time = 0;
uniform bool screen_glass = false;
varying vec3 room;
void vertex() {
	room = VERTEX;
}
float speck(vec2 pos) {
	vec3 q = fract(pos.xyx * vec3(0.123, 0.117, 0.143));
	q += dot(q, q.yzx + 33.17);
	return fract((q.x + q.y) * q.z);
}
float stain(vec2 p) {
	vec2 i = floor(p);
	vec2 s = smoothstep(vec2(0.0),vec2(1.0),fract(p));
	return mix(mix(speck(i),speck(i+vec2(1,0)),s.x),mix(speck(i+vec2(0,1)),speck(i+vec2(1,1)),s.x),s.y);
}
void fragment() {
	if (screen_glass) {
		vec2 uv = (room.xy - vec2(0.952, 2.682)) / vec2(0.21, 0.166);
		float center = 1.0 - smoothstep(0.05, 1.4, length(uv));
		float raster = 0.965 + 0.035 * sin(uv.y * 118.0);
		ALBEDO = vec3(0.024,0.034,0.039) + 0.025 * center;
		EMISSION = vec3(0.92,0.97,1.0) * (cape_time == 2 ? raster * (0.61 + 0.37 * center) : 0.031 * center);
		ROUGHNESS = 0.23;
		SPECULAR = 0.42;
	} else {
		vec2 p = room.xz;
		float soft = stain(p * 1.88) - 0.5;
		float fleck = stain(p * 52.0) - 0.5;
		float door = 1.0 - smoothstep(0.04, 0.92, abs(p.x + 1.27 - 0.18 * p.y + soft * 0.12));
		float sash = 1.0 - smoothstep(0.65, 2.84, length((p + vec2(3.23,1.45)) * vec2(1.38,0.53)));
		float band = max(door * smoothstep(-4.4, 0.84, p.y), 0.51 * sash);
		float day = cape_time == 0 ? 1.0 : (cape_time == 1 ? 0.38 : 0.035);
		ALBEDO = vec3(0.173,0.167,0.173) * (1.0 + 0.067 * soft + 0.042 * fleck);
		EMISSION = vec3(0.235, 0.248, 0.292) * (band * day * (1.0 + 0.12 * soft));
		ROUGHNESS = 0.53;
		SPECULAR = 0.20;
	}
}
