shader_type spatial;
render_mode specular_disabled, cull_disabled;

// Local-space hatching. Growth rings, dapple and moss stay on the object
// while the viewer moves. Only the thread of water has time-varying glints.
// 0: bark, 1: crowns, 2: granite, 3: spring, 4: split planks.
uniform int finish = 0;
varying vec3 pos;
varying vec3 hue;
varying vec3 normal_source;

float seed3(vec3 v) {
	v = fract(v * vec3(.1318,.1191,.1533));
	v += dot(v,v.zxy + 14.7);
	return fract((v.y + v.z) * v.x);
}
float fleck(vec3 p) {
	vec3 a = floor(p);
	vec3 f = fract(p);
	f = f*f*(3.0-2.0*f);
	vec2 e = vec2(0.,1.);
	vec4 lo = vec4(seed3(a), seed3(a+e.yxx), seed3(a+e.xyx), seed3(a+e.yyx));
	vec4 hi = vec4(seed3(a+e.xxy), seed3(a+e.yxy), seed3(a+e.xyy), seed3(a+1.));
	vec4 m = mix(lo,hi,f.z);
	return mix(mix(m.x,m.y,f.x),mix(m.z,m.w,f.x),f.y);
}

void vertex() {
	pos = VERTEX;
	hue = COLOR.rgb;
	normal_source = NORMAL;
}
void fragment() {
	float near = 1. - smoothstep(8.,34.,length(VERTEX));
	float micro = 1. - smoothstep(3.,14.,length(VERTEX));
	float ny = normal_source.y;
	vec3 c = hue;
	if (finish==1) {
		// Cool blue undersides and warm leaves on the upper edge; a softer,
		// broader brush on the canopy than on the individual leaf meshes.
		float shape = fleck(pos*vec3(2.76,4.97,2.82));
		float leaves = .5;
		if (near>.025) {
			leaves += near*(fleck(pos*vec3(11.9,19.46,10.6))-.5);
		}
		float stain = shape*.59 + leaves*.41 + ny*.076;
		float split = smoothstep(.432,.578,stain);
		float gloss = smoothstep(.656,.773,stain+.12*leaves);
		vec3 shadow = c*vec3(.63,.816,.979)+vec3(.011,.039,.034);
		vec3 light = c*vec3(1.09,1.061,.865)+vec3(.032,.041,.009);
		c = mix(shadow,light,split);
		c += vec3(.094,.112,.036)*gloss;
		c = pow(max(vec3(0.),c),vec3(.84,.806,.803));
		EMISSION = c*vec3(.07,.096,.118);
	} else if (finish==0 || finish==4) {
		vec3 field = pos*vec3(3.76,1.31,3.65);
		float scale = finish==4 ? 2.1 : 1.;
		float cloud = fleck(field*scale);
		float grain = .5;
		if (near>.025) {
			vec3 p = pos*vec3(18.2,3.91,18.5);
			p.xz += (cloud-.55)*2.32;
			grain += near*(fleck(p*scale)-.5);
		}
		float crease = smoothstep(.574,.732,grain);
		float scab = smoothstep(.525,.591,.62*cloud+.38*grain);
		c *= mix(vec3(.68,.712,.774),vec3(1.06,1.056,.989),.5*cloud+.5*scab);
		c *= 1.-.336*crease;
		if (finish==0 && near>.025) {
			float speck = fleck(pos*vec3(8.26,10.4,8.11)+grain*.4);
			float lichen = smoothstep(.626,.709,cloud*.43+speck*.57+ny*.093);
			c = mix(c,vec3(.351,.392,.266),lichen*near*.53);
			c += vec3(.032,.036,.026)*micro*smoothstep(.82,.91,speck);
		}
		// Soft sky bounce on the shaded bark. Keep visible dark grain and
		// the nest-box opening instead of a black silhouette against the sky.
		c = pow(max(vec3(0.),c),vec3(finish==4 ? .532 : .644));
		EMISSION = c*vec3(.143,.118,.115);
	} else if (finish==2) {
		vec3 field = vec3(pos.x,pos.y+pos.x*.15-pos.z*.1,pos.z);
		float rock = fleck(field*vec3(4.1,7.5,4.3));
		float grit = .5;
		if (near>.025) {
			grit += near*(fleck(field*vec3(24.44,29.3,24.51))-.5);
		}
		float s = .571*rock+.429*grit;
		float wash = smoothstep(.31,.52,s);
		c *= mix(vec3(.69,.746,.807),vec3(1.083,1.055,1.036),wash);
		float moss = smoothstep(.661,.738,s+ny*.033);
		c = mix(c,c*vec3(.707,.977,.562),moss*near);
		c *= .92+.181*grit;
		EMISSION = c*vec3(.099,.096,.083);
	} else {
		float ripple = fleck(pos*vec3(17.,7.,15.)+vec3(0.,TIME*4.57,0.));
		float light = smoothstep(.52,.75,ripple);
		c = mix(c*.887,vec3(.8,.978,.986),light);
		EMISSION = c*.15;
	}
	ROUGHNESS = 1.;
	ALBEDO = c;
}

