shader_type spatial;
render_mode unshaded, shadows_disabled;
varying vec3 pos;
varying float bank;
void vertex(){
    pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    bank=COLOR.g;
}
void fragment(){
    vec2 uv=pos.xz;
    float view_angle=1.-max(dot(VIEW,NORMAL),0.);
    float wave=sin(uv.y*24.0+sin(uv.x*3.0+TIME)*1.48+TIME*1.7);
    float ripple=sin(uv.x*2.8+uv.y*16.0-TIME*.84);
    float glint=smoothstep(1.65,1.97,wave+ripple);
    float mask=smoothstep(.12,.89,sin(uv.x*.45+uv.y*1.67+TIME*.14));
    vec3 water=mix(vec3(.105,.315,.446),vec3(.15,.51,.51),smoothstep(.15,.35,bank));
    water=mix(water,vec3(.54,.79,.88),.47*view_angle*view_angle);
    ALBEDO=water+vec3(.25,.35,.37)*glint*mask*(1.-smoothstep(12.,60.,length(VERTEX)));
}
