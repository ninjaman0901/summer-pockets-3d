shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
uniform int cape_time = 0;
uniform int surface_type = 0;
varying vec3 patch_pos;
varying vec3 brush;
float rill_hash(vec2 p){
	vec3 q = fract(vec3(p.x,p.y,p.x+.23)*vec3(.149,.134,.175));
	q += dot(q.yzx,q.zxy+31.71);
	return fract((q.x+q.z)*q.y);
}
float brush_noise(vec2 p){
	vec2 k=floor(p);
	vec2 s=fract(p);
	s=s*s*(3.-2.*s);
	return mix(mix(rill_hash(k),rill_hash(k+vec2(1.,0.)),s.x),mix(rill_hash(k+vec2(0.,1.)),rill_hash(k+vec2(1.)),s.x),s.y);
}
void vertex(){
	patch_pos = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	brush = COLOR.rgb;
}
void fragment(){
	if(!FRONT_FACING)NORMAL = -NORMAL;
	vec2 p = patch_pos.xz + vec2(514.,-259.);
	vec2 w = p + vec2(.292,.632)*(patch_pos.y-22.);
	float detail = 1.-smoothstep(8.,22.,length(VERTEX));
	float leaf = brush_noise(p*1.73+.22*brush_noise(p*4.19));
	vec3 c=brush;
	float glow=.17;
	if(surface_type==0){
		float chip=brush_noise(w*12.63+.384*leaf);
		float grain=(brush_noise(35.67*w)-.47)*detail;
		float fleck=smoothstep(.58,.90,chip+grain*.37);
		float drift=sin(p.y*16.17+1.44*sin(p.x*7.3+TIME*1.13)+TIME*.87);
		float crest=sin(p.x*18.21+p.y*8.07+1.55*drift+2.24*TIME);
		float glare=smoothstep(1.26,1.9,drift+crest)*detail;
		c = mix(c*vec3(.66,.86,.88),vec3(.498,.533,.375),fleck*.64);
		c += .115*(chip-.5)+.096*grain+vec3(.121,.174,.139)*glare;
		glow=.36;
	}else if(surface_type==1){
		float mineral=brush_noise(w*7.76+.61*leaf);
		float frost=brush_noise(w*30.16)*detail;
		c *= .854+.238*mineral+.162*frost;
		c += vec3(.078,.077,.061)*smoothstep(.84,1.32,mineral+.56*frost);
		glow=.21;
	}else{
		c *= .9+.217*leaf;
		glow=.129;
	}
	c=clamp(c*(.866+.205*leaf),vec3(.012),vec3(.844));
	if(cape_time==1)glow*=.62;
	if(cape_time==2)glow*=.13;
	ALBEDO=c;
	EMISSION=c*glow;
	SPECULAR=0.;
	ROUGHNESS=.981;
}
