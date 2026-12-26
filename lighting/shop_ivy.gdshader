shader_type spatial;
render_mode cull_disabled,specular_disabled;
varying vec3 tint;
varying vec3 p;
varying float sky;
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
void vertex(){
	p=VERTEX;
	vec3 c=COLOR.rgb;
	tint=mix(c*12.92,1.055*pow(max(c,vec3(.0)),vec3(.41666667))-.055,step(vec3(.0031308),c));
	sky=clamp(NORMAL.y*.39+.54,.0,1.);
	NORMAL=normalize(NORMAL+vec3(.0,.63,.0));
}
void fragment(){
	vec2 uv=vec2(p.z+.827*p.x,p.y+.143*p.z);
	float cloud=ink(uv*1.15);
	float cluster=ink(uv*3.56);
	float dotting=ink(uv*18.62);
	float sun=.34*cloud+.19*cluster+.123*dotting+.258*sky+.135;
	if (p.x>4.89 && p.z>6.15) {
		sun+=.35*(.54-smoothstep(7.6,11.89,p.z));
	}
	float depth=smoothstep(.28,.90,sun);
	float chips=smoothstep(.36,.91,dotting+.34*(cluster-.44));
	vec3 col=mix(vec3(.134,.267,.134),vec3(.614,.786,.337),depth);
	col=mix(col,tint,.46)+vec3(.065,.067,.063)*(chips-.46);
	col+=.15*(depth-.61);
	float focus=smoothstep(7.94,11.71,p.z);
	col*=mix(.938,.705,focus);
	col=clamp((col-.289)*1.161+.284,.032,1.);
	float blooms=ink(uv*51.)*.42+ink(uv*vec2(22.,34.))*.58;
	float lace=smoothstep(.31,.75,cluster*.44+blooms*.48+.08*sky);
	col*=mix(.661,1.21,lace);
	// Handfuls of darker leaves nest behind the sunlit tips over the
	// slatted door. This field is local to the real vines, not the view.
	if(p.x>5.0 && p.z>5.7){
		float folded=smoothstep(.28,.735,.61*cluster+.26*cloud+.13*sky);
		col*=mix(vec3(.62,.68,.7),vec3(1.18,1.08,.95),folded);
		col+=vec3(.038,.028,.003)*chips;
	}
	ALBEDO=col;
	ROUGHNESS=.96;
}
void light(){
	float c=clamp(dot(NORMAL,LIGHT),0.,1.);
	DIFFUSE_LIGHT+=LIGHT_COLOR*ATTENUATION*(.307/PI)*(.68*c+.32);
}
