shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform int part = 0;
varying vec3 pos;
varying vec3 paint;

float mince(vec3 p) {
	p = fract(p*vec3(.1031, .1109, .0973));
	p += dot(p, p.yzx+33.33);
	return fract((p.x+p.y)*p.z);
}

float haze(vec3 p) {
	vec3 a = floor(p);
	vec3 d = fract(p);
	d *= d*(3.-2.*d);
	return mix(mix(mix(mince(a),mince(a+vec3(1.,0.,0.)),d.x),mix(mince(a+vec3(0.,1.,0.)),mince(a+vec3(1.,1.,0.)),d.x),d.y),
			   mix(mix(mince(a+vec3(0.,0.,1.)),mince(a+vec3(1.,0.,1.)),d.x),mix(mince(a+vec3(0.,1.,1.)),mince(a+vec3(1.)),d.x),d.y),d.z);
}
void vertex(){
	pos = VERTEX;
	vec3 c = COLOR.rgb;
	vec3 srgb = mix(12.92*c,1.055*pow(c,vec3(1./2.4))-.055,step(vec3(.0031308),c));
	paint = OUTPUT_IS_SRGB ? srgb : c;
}
void fragment(){
	vec3 c = paint;
	float d = length(VERTEX);
	float near = 1.0 - smoothstep(4.,17.,d);
	float wash = haze(pos*vec3(1.13,1.27,1.38));
	if (part == 0) {
		c *= .94 + .13*wash + near*.097*(mince(floor(pos*143.))-.5);
		float edge = smoothstep(.2,1.2,abs(pos.x-1.97))*smoothstep(6.7,7.9,pos.z);
		float moss = smoothstep(.43,.76,haze(pos*vec3(2.42,4.35,2.45)));
		c *= mix(vec3(1.),vec3(.74,.835,.614),edge*moss*.76);
	} else if (part == 1) {
		float n = haze(pos*vec3(23.,.84,27.));
		float grain = haze(pos*vec3(131.,6.91,139.));
		float dim = 1.-smoothstep(.0,.51,abs(pos.y-2.54));
		c *= .96 + .111*wash + near*(.123*(n-.5)+.094*(grain-.5))-.067*dim;
		c *= vec3(1.085,1.012,.976);
	} else if (part == 2) {
		float y = pos.y>2.91 ? pos.y-1.741 : pos.y;
		bool frosted = pos.x>0.55 && pos.x<3.26 && abs(pos.z)<.36;
		float t = smoothstep(.52,2.44,y);
		float band = 1.-smoothstep(.025,.114,abs(fract((pos.x+.96*pos.z+pos.y*.59)*.395)-.48));
		float speck = mince(floor(pos * 117.));
		// Smoked glass behind the eaves. A barely perceptible, fractured
		// hedge line breaks up the cooler sky reflection toward the foot.
		float bushes = smoothstep(.42,.708, haze(pos*vec3(2.473,3.17,2.49))+.28-.41*t);
		float occult = smoothstep(2.21,2.72,y);
		c *= mix(vec3(.89,.87,.746),vec3(1.142,1.116,1.062),t);
		c *= 1. + .12*(wash-.5) + .041*near*(speck-.5)-.154*occult;
		c = mix(c,c*vec3(.709,.842,.721),bushes*(frosted ? .48 : .87));
		c += vec3(.084,.083,.067)*band*(frosted ? .47 : .71);
		if (frosted) { c *= vec3(1.126,1.011,.951); }
	} else if (part == 4) {
		vec3 p = vec3(pos.x*67.,pos.y*2.73,pos.z*1.83);
		float n = mince(floor(p));
		float reed = haze(pos*vec3(8.24,1.08,1.37));
		float storage = haze(pos*vec3(3.28,2.07,2.51));
		c *= .793 + wash*.214 + .131*reed + near*.181*(n-.5) +.114*storage;
		c *= mix(vec3(.71,.705,.702),vec3(.981,.969,1.03),smoothstep(3.41,3.90,pos.y));
	} else if (part == 5) {
		float patch = haze(pos*vec3(6.73,8.22,6.31));
		float sun = smoothstep(.608,.70,patch + .18*(mince(floor(pos*23.))-.5));
		c = c*mix(vec3(.817,.881,.977),vec3(1.214,1.136,.949),patch) + vec3(.09,.084,.037)*sun;
	} else if (part == 6) {
		float top = smoothstep(2.18,2.7,pos.y)*(1.-smoothstep(2.77,3.07,pos.y));
		float soil = 1.-smoothstep(.1,.84,pos.y);
		float fine = haze(pos*vec3(29.9,30.17,31.24));
		c *= (1.0 - .16*top - .19*soil + .068*(wash-.5)+near*.061*(fine-.5))*vec3(1.045,1.01,.963);
	}
	ALBEDO = c;
	ROUGHNESS = .93;
}
