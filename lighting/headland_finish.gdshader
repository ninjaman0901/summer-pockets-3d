shader_type spatial;
render_mode specular_disabled;

// 0: salt pine & scrub, 1: abraded stone, 2: worn shell track.
// Speckles are anchored to the model instead of screen-space and fade with distance.
uniform int face_type = 0;
varying vec3 point;
varying vec3 pigment;
varying vec3 surface_normal;

float hash(vec3 p) {
	p = fract(p * vec3(0.1381,0.1297,0.1629));
	p += dot(p,p.yzx + 19.321);
	return fract((p.x + p.y) * p.z);
}

float field(vec3 p) {
	vec3 a = floor(p);
	vec3 b = fract(p);
	b = b*b*(3.0-2.0*b);
	vec3 d = vec3(1.,0.,0.);
	vec4 l = vec4(hash(a),hash(a+d),hash(a+d.yxy),hash(a+d.xxy));
	a.z += 1.0;
	vec4 h = vec4(hash(a),hash(a+d),hash(a+d.yxy),hash(a+d.xxy));
	vec4 m = mix(l,h,b.z);
	return mix(mix(m.x,m.y,b.x),mix(m.z,m.w,b.x),b.y);
}

void vertex() {
	point = VERTEX;
	// A 1 cm rise on the down-slope clears the break in the support grid.
	if (face_type == 2) {
		VERTEX.y += .010 * smoothstep(8.5, 10.0, VERTEX.x);
	}
	pigment = COLOR.rgb;
	surface_normal = NORMAL;
}

void fragment() {
	float near_field = 1.0 - smoothstep(13.,50.,length(VERTEX));
	float micro = 1.0 - smoothstep(4.,21.,length(VERTEX));
	vec3 c = pigment;
	float y = surface_normal.y;
	if (face_type == 0) {
		float broad = field(point*vec3(3.7,6.1,3.5));
		float sprig = .5;
		if (near_field > 0.01) {
			sprig += (field(point*vec3(11.1,18.3,10.5))-.5)*near_field;
		}
		float daub = smoothstep(.45,.57,broad*.71+sprig*.29+y*.21);
		float glint = smoothstep(.68,.81,sprig*.7+broad*.3+y*.09);
		float sky = clamp(y*.37+.57,.13,1.);
		vec3 lower = vec3(.045,.167,.113) + .39*c;
		vec3 upper = c*.86 + vec3(.094,.143,.019);
		vec3 brush = mix(lower,upper,sky);
		brush *= mix(vec3(.70,.83,.91), vec3(1.29,1.17,1.04),daub);
		brush += glint*vec3(.104,.121,.026);
		c = brush;
	} else if (face_type == 1) {
		vec3 p = vec3(point.x,point.y+point.x*.13-point.z*.21,point.z);
		float mineral = field(p*vec3(2.7,5.6,2.75));
		float chips = .5;
		if (near_field>.01) {
			chips += near_field*(field(p*vec3(13.7,23.,14.1))-.5);
		}
		float grain = mineral*.71+chips*.29;
		vec3 hue = mix(vec3(.68,.72,.78),vec3(1.11,1.09,1.06),smoothstep(.39,.45,grain+y*.08));
		c *= hue*(.91+.14*chips);
		float streak = abs(fract(p.y*5.6+mineral*.86+chips*.17)-.5);
		float vein = (1.-smoothstep(.002,.04,streak))*.19*micro;
		c = mix(c,vec3(.77,.792,.694),vein);
	} else {
		float grit = .5;
		if (near_field>.01) {
			grit += near_field*(field(point*18.)-.5);
		}
		float pale = smoothstep(.58,.77,grit);
		c *= .94+.12*grit;
		c += vec3(.041,.039,.03)*pale;
	}
	ALBEDO = c;
	ROUGHNESS = 1.;
}

