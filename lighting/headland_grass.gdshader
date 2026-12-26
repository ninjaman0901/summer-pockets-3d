shader_type spatial;
render_mode cull_disabled, specular_disabled;

// The low sedges and daisy heads drift together just above their roots.
// Model origin is the flat headland pad at 2.60 m. At the lower margins
// cap the gust amplitude instead of unpinning flowers on the rock descent.
varying vec3 tint;

void vertex() {
	float level = smoothstep(.0, .45, VERTEX.y);
	float gust = sin(dot(VERTEX.xz,vec2(.94,.48)) - TIME*1.83);
	gust += .41*sin(dot(VERTEX.xz,vec2(1.97,-.57)) - TIME*2.55);
	VERTEX.xz += vec2(-.026,.013)*level*gust;
	tint = COLOR.rgb;
}

void fragment() {
	// The blades are thin and translucent: shade both sides from above.
	NORMAL = normalize((VIEW_MATRIX * vec4(.04,1.,-.12,0.)).xyz);
	ALBEDO = tint * vec3(.855,.89,.86) + vec3(.019,.037,.015);
	ROUGHNESS = 1.;
}
