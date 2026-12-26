shader_type spatial;
render_mode specular_disabled;
varying vec3 world;
varying vec3 tint;
varying float canopy;

float hash3(vec3 p) {
    p = fract(p * vec3(.1031, .11369, .13787));
    p += dot(p, p.yzx + 19.19);
    return fract((p.x + p.y) * p.z);
}
float noise3(vec3 p) {
    vec3 i=floor(p), f=fract(p);
    f = f*f*(3.0-2.0*f);
    vec2 x=vec2(1.,0.);
    vec4 v=vec4(hash3(i),hash3(i+x.xyy),hash3(i+x.yxy),hash3(i+x.xxy));
    vec4 w=vec4(hash3(i+x.yyx),hash3(i+x.xyx),hash3(i+x.yxx),hash3(i+1.0));
    vec4 a=mix(v,w,f.z);
    return mix(mix(a.x,a.y,f.x),mix(a.z,a.w,f.x),f.y);
}
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    float bulge=hash3(floor(world*2.6))-.5;
    VERTEX*=1.+.245*bulge;
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    canopy=clamp(VERTEX.y+.48,0.,1.);
    tint=COLOR.rgb;
}
void fragment(){
    float clumps=noise3(world*1.8);
    float detail=1.-smoothstep(12.,64.,length(VERTEX));
    float light=smoothstep(.36,.69,clumps+.44*canopy-.22);
    float flecks=0.;
    if(detail>.02)flecks=detail*(smoothstep(.34,.65,noise3(world*7.6))-.5);
    vec3 shadow=vec3(.68,.8,.9);
    vec3 sun=vec3(1.13,1.13,1.02);
    ALBEDO=tint*mix(shadow,sun,light)*(.90+.28*flecks);
    ROUGHNESS=1.;
}
