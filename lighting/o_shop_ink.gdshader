shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Natural-weather timber, powder plaster, clay-tile glazes and painted metal.
// Only the rebuilt island shop, road and neighbours use this pigment model.
uniform int finish=0; // 0 timber, 1 clay, 2 masonry, 3 zinc, 4 glass, 5 tide, 6 plaster, 7 enamel, 8 concrete retaining
uniform int cape_time=0;
varying vec3 lamp;
varying vec3 p;
varying vec3 n;
varying vec3 paint;
float hash2(vec2 a) {
	vec3 q=fract(a.xyx*vec3(.1231,.1172,.1428));
	q+=dot(q,q.yzx+33.17);
	return fract((q.x+q.y)*q.z);
}
float ink(vec2 a) {
	vec2 i=floor(a),f=fract(a);
	f=f*f*(3.-2.*f);
	return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),f.x),f.y);
}
// O: only the moved group uses this inverse chart. Direction has no offset.
vec3 o_direction(vec3 w) {
    return vec3(dot(w.xz,vec2(-0.650053643,0.759888321)),w.y,dot(w.xz,vec2(-0.759888321,-0.650053643)));
}
vec3 o_legacy(vec3 position) {
    return o_direction(position-vec3(105.700000000,0.,58.400000000))+vec3(-674.733000000,0.,-242.862000000);
}
void vertex(){
	p=o_legacy((MODEL_MATRIX*vec4(VERTEX,1.)).xyz);
	n=normalize(o_direction(MODEL_NORMAL_MATRIX*NORMAL));
	vec3 c=COLOR.rgb;
	paint=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666667))-.055,step(vec3(.0031308),c));
}
void fragment(){
	vec3 c=paint;
	vec3 local=vec3(-471.-p.x,p.y-3.20,-303.-p.z);
	float d=length(VERTEX);
	vec2 uv=abs(n.y)>.6?p.xz:vec2(p.x+p.z,p.y);
	float grit=ink(uv*4.41)-.5;
	float stain=ink(uv*.821)-.5;
	float run=ink(uv*vec2(3.82,.709))-.5;
	float near_mask=1.-smoothstep(9.,38.,d);
	float grain=grit*.025+stain*.052+run*.026;
	if(near_mask>.01)grain+=near_mask*(ink(uv*44.41)-.5)*.033;
	float lum=dot(c,vec3(.27,.55,.18));
	float high=smoothstep(.23,.87,n.y);
	float down=smoothstep(.12,.88,-n.y);
	float sun_face=smoothstep(-.8,.7,dot(n,vec3(.6,.18,-.76)));
	vec3 bounce=vec3(.037,.044,.069);
	float diffuse=.626;
	float ambient=1.;
	float fade=.21*smoothstep(11.,61.,d);
	// A cool inner half-tone keeps the open corridor legible without
	// flattening the sunlit plaster on its far side.
	if(finish==6){
		c=mix(c,vec3(.93,.856,.806),.12*lum)+grain*.64;
		ambient=1.02;
		bounce+=vec3(.06,.046,.028);
		if(local.x>10.18 && local.z<1.0){
			float brim=smoothstep(.55,.98,abs(n.z));
			bounce+=vec3(.271,.249,.216)*brim;
			ambient=mix(.808,1.156,brim);
			diffuse=.259;
		}
		if(local.z>5.5 && local.x>3.0){
			ambient*=.679;
			diffuse=.243;
		}
	} else if(finish==3) {
		float rust=smoothstep(.704,.905,ink(uv*vec2(9.6,18.31))*.54+.34*stain+.282+.184*grit);
		c=mix(c*.945+vec3(.015,.02,.022)+grain,vec3(.53,.34,.25),rust*.34);
		ambient=1.04-down*.29;
		bounce+=vec3(.028,.022,.02)*(1.-down);
	} else if(finish==4) {
		float band=smoothstep(.19,.64,ink(vec2(p.x+p.z,p.y*2.3)*.54));
		float sheen=pow(1.-abs(dot(VIEW,NORMAL)),3.);
		c=mix(c*.54,vec3(.47,.61,.76),.32*band+.29*sheen)+grain*.52;
		ambient=.923;
		bounce+=vec3(.008,.012,.022);
		diffuse=.343;
	} else if(finish==8 || finish==2){
		c=mix(c,vec3(.79,.748,.694),.09)+grain;
		if(finish==8){
			c*=vec3(1.065,1.015,.956);
			bounce+=vec3(.072,.046,.025);
		}
		if(finish==2 && local.x>3. && local.x<16. && local.z<7. && n.y>.95 && local.y<.3){
			c=mix(c,vec3(.941,.877,.829),.71)+grain;
			float shadow=smoothstep(9.17,9.23,local.x+.33*local.z)*(1.-smoothstep(10.0,10.075,local.x+.33*local.z));
			shadow*=1.-smoothstep(-.28,.53,local.z);
			c=mix(c,vec3(.356,.375,.481)+grain,shadow*.84);
			bounce+=vec3(.116,.093,.081)*(1.-shadow);
			diffuse=.45-.34*shadow;
		}
		if(finish==2 && local.y<.087 && n.y>.90){
			// Set the path flush visually with the sun-weathered lane.
			float shoulder=smoothstep(1.5,3.62,local.z)*(1.-smoothstep(4.0,5.14,local.x));
			c=mix(c,vec3(.742,.668,.637)+grain*1.64,shoulder);
			bounce=mix(bounce,vec3(.046,.025,.035),shoulder);
		}
	} else if(finish==1) {
		float crest=smoothstep(.12,.92,n.y);
		c=mix(c,vec3(.672,.668,.724),.17)+grain;
		bounce+=vec3(.153,.169,.190)*crest;
		ambient=1.063;
	} else if(finish==5) {
		if(p.z< -340.27 && p.y<1.65 && abs(n.z)>.72){
			float tide=smoothstep(.18,1.26,p.y+.095*grit+.08*stain);
			float rain=.36*ink(uv*vec2(4.83,.69))+.64*ink(uv*vec2(15.0,1.43));
			float drain=smoothstep(.61,.89,rain);
			c=mix(c,mix(vec3(.75,.689,.528),vec3(.928,.857,.785),tide),.907);
			c+=(rain-.5)*.193+grain*1.37;
			c-=vec3(.129,.201,.20)*drain*smoothstep(.45,1.46,p.y);
			bounce+=vec3(.256,.198,.158);
		}
	} else if(finish==7) {
		float light=clamp(lum*1.13,.20,.83);
		c=c*1.021+grain*.4;
		bounce+=vec3(.069,.064,.035)*light;
		ambient=1.07;
		diffuse=.47;
	} else {
		vec2 flow=uv*vec2(14.,.55);
		float fibre=ink(flow+grit*.15)-.5;
		float pores=(ink(flow*vec2(4.27,1.74)+.57*fibre)-.5)*near_mask;
		c+=grain*.68+.048*fibre+.022*pores;
		ambient=1.009+.063*sun_face-down*.238;
		bounce*=.58;
		if(local.z>1.76 && local.z<2.15 && local.y>2.03 && local.y<2.39 && local.x>3. && local.x<9.5){
			ambient*=.68;
			diffuse*=.73;
			bounce*=.54;
		}
		if(local.x>3. && local.z<1.36 && local.z>-.5 && local.y<2.6){
			ambient*=1.073;
			bounce*=1.032;
		}
	}
	vec3 base=mix(c*ambient*vec3(1.012,.958,.946),vec3(.826,.88,.955),fade);
	vec3 lift=bounce+base*vec3(.102,.069,.031);
	if(cape_time==1)lift*=vec3(.85,.66,.56);
	if(cape_time==2)lift*=vec3(.18,.227,.303);
	ALBEDO=base;
	EMISSION=lift;
	lamp=vec3(diffuse);
	ROUGHNESS=.97;
}
void light(){
	float cosine=max(dot(NORMAL,LIGHT),0.);
	float tone=.62*cosine+.38*smoothstep(.056,.52,cosine);
	DIFFUSE_LIGHT+=LIGHT_COLOR*ATTENUATION*(lamp/PI)*tone;
}
