shader_type spatial;
render_mode cull_disabled, specular_disabled;

// glTF COLOR_0 is linear. The P1 compatibility renderer lights in sRGB.
// Only the nine replacement meshes use this finish.
varying vec3 local_p;
varying vec3 pigment;
varying float leaf;
varying float wood;
varying float pane;

float grain(vec3 p) {
	p = fract(p * vec3(.1023, .0937, .0973));
	p += dot(p, p.yzx + 19.19);
	return fract((p.x + p.y) * p.z);
}

void vertex() {
	local_p = VERTEX;
	vec3 c = COLOR.rgb;
	vec3 swatch = mix(12.92*c, 1.055*pow(c, vec3(1.0/2.4))-.055, step(vec3(.0031308), c));
	leaf = step(.032, swatch.g-swatch.r) * step(.089, swatch.g-swatch.b);
	wood = step(.049,swatch.r-swatch.g) * (1.0-step(.633,swatch.r));
	pane = step(.027,swatch.g-swatch.r) * step(-.026,swatch.b-swatch.g) * step(.35,swatch.g) * (1.0-step(.57,swatch.g));
	pigment = OUTPUT_IS_SRGB ? swatch : c;
}

void fragment() {
	vec3 p = local_p;
	vec3 c = pigment;
	float close = 1.0-smoothstep(5.0,23.0,length(VERTEX));
	if (leaf > .5) {
		float under = smoothstep(.31,.68,grain(floor(p*vec3(11.0,16.0,13.0))));
		float glitter = smoothstep(.51,.81,grain(floor(p*vec3(36.0,41.0,32.0))))*close;
		c = mix(c*vec3(.83,.94,1.05),c*vec3(1.17,1.13,.87),under) + vec3(.091,.095,.028)*glitter;
	} else if (pane > .5) {
		float sky = smoothstep(.0,1.0,fract((p.y-.965)/2.69));
		c += vec3(.095,.13,.16)*sky;
	} else if (wood > .5 && close>.001) {
		float fibre = grain(floor(p*vec3(73.,2.4,73.)));
		c *= 1.0+.16*(fibre-.5)*close;
	}
	ALBEDO = c;
	ROUGHNESS = .91;
}

