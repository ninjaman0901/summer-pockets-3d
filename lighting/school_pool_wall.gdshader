shader_type spatial;
render_mode cull_disabled,specular_disabled;
uniform int coat=0;
varying vec3 stone;
varying vec3 p;
float hash2(vec2 a){
	vec3 q=fract(a.xyx*vec3(.1231,.1172,.1428));
	q+=dot(q,q.yzx+33.17);
	return fract((q.x+q.y)*q.z);
}
float wash(vec2 a){
	vec2 i=floor(a),f=fract(a);
	f=f*f*(3.-2.*f);
	return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+vec2(1.,1.)),f.x),f.y);
}
void vertex(){
	p=VERTEX;
	vec3 c=COLOR.rgb;
	stone=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666667))-.055,step(vec3(.0031308),c));
}
void fragment(){
	vec2 xy=vec2(p.x*.777-p.z*.627,p.y);
	float rain=wash(xy*vec2(5.133,.374))-.5;
	float grit=wash(xy*vec2(15.9,18.3))-.5;
	float washout=wash(xy*vec2(1.074,.837))-.5;
	float d=1.-smoothstep(10.,26.,length(VERTEX));
	float texture=.064*washout+.045*rain+.041*grit+(wash(xy*61.)-.5)*d*.073;
	float runoff=smoothstep(.19,.49, rain+.05*washout)*(1.-smoothstep(-.9,-.16,p.y));
	float earth=(1.-smoothstep(-6.36,-2.41,p.y+.26*washout))*(.4+.4*rain+.15*grit);
	vec3 col=mix(stone*vec3(1.036,1.019,.971),vec3(.737,.709,.646),earth*.74)+texture;
	col-=runoff*vec3(.09,.062,.033);
	if(coat==1){ col*=vec3(1.019,1.008,1.0); }
	ALBEDO=col;
	EMISSION=col*.164+vec3(.079,.072,.057);
	ROUGHNESS=.99;
}
void light(){
	float n=max(dot(NORMAL,LIGHT),0.);
	DIFFUSE_LIGHT+=LIGHT_COLOR*(.70/PI)*ATTENUATION*(.84*n+.16*smoothstep(.07,.55,n));
}
