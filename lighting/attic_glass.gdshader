shader_type spatial;
render_mode cull_disabled,blend_mix,unshaded,depth_draw_never,shadows_disabled;
uniform float clip_at=1000.;
varying vec3 p;
void vertex(){p=VERTEX;}
void fragment(){
	if(p.y>clip_at)discard;
	float f=pow(1.-abs(dot(normalize(NORMAL),normalize(VIEW))),3.);
	float line=smoothstep(.88,.96,sin((p.y+.24*p.z)*8.2))*.02;
	float far_pane=smoothstep(1.38,8.94,length(VERTEX));
    float light=.048*sin(p.y*2.17+p.z*.571);
    vec3 sky=mix(vec3(.438,.619,.766),vec3(.635,.827,.947),smoothstep(8.394,11.871,p.y));
    ALBEDO=mix(sky+light,vec3(.771,.891,.989),f);
	ALPHA=mix(.194+.321*f+line,.901,far_pane);
}
