shader_type spatial;
render_mode specular_disabled;
uniform vec4 tint: source_color;
varying vec3 world;
// Match the relief woodland's two bands of noise. No vertex distortion:
// B03 foliage is drawn in one local mesh and its foot positions are fixed.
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
}
void fragment(){
    float detail=1.-smoothstep(12.,52.,length(VERTEX));
    float coarse=smoothstep(.28,.70,noise3(world*1.86));
    float small=0.;
    if(detail>.025) small=detail*(smoothstep(.30,.66,noise3(world*6.8))-.5);
    vec3 shade=vec3(.53,.66,.79);
    vec3 sun=vec3(1.10,1.07,.99);
    ALBEDO=tint.rgb*mix(shade,sun,coarse)*(.96+.39*small);
    ROUGHNESS=1.;
}
