shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D strokes : filter_linear_mipmap,repeat_disable;
varying float complexion;
varying float exposure;
varying vec3 origin;
void vertex() {
    origin=MODEL_MATRIX[3].xyz;
    float seed=fract(dot(origin,vec3(.8157,.27837,.39331)));
    complexion=.21*sin(origin.x*.37+origin.z*.55)+seed*.62;
    exposure=UV2.x*.21+UV2.y*.051+.18*seed-.286;
}
void fragment() {
    vec2 ink=texture(strokes,UV).rg;
    vec2 local=fract(UV*2.)-.5;
    float edge=smoothstep(.19,.62,abs(dot(NORMAL,VIEW)));
    if(ink.y<.42 || dot(local,local)>.251*edge)discard;
    float atmosphere=smoothstep(22.,89.,length(VERTEX));
    float tone=clamp(ink.x+exposure,0.,1.);
    vec3 low=vec3(.077,.161,.126);
    vec3 mid=vec3(.137,.362,.135);
    vec3 light=vec3(.362,.563,.204);
    vec3 color=mix(low,mid,smoothstep(.03,.61,tone));
    color=mix(color,light,smoothstep(.53,.99,tone));
    color+=vec3(.105,.071,-.023)*(complexion-.31);
    color=mix(color,vec3(.202,.355,.303),atmosphere*.46);
    NORMAL=(VIEW_MATRIX*vec4(.085,.993,.123,0.)).xyz;
    ALBEDO=color;
    ROUGHNESS=1.;
}
