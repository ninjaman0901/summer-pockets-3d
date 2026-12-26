shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Compact optical pigment pair: leaf values and coverage of individual
// tapering strokes. Mipmaps naturally mass the marks in the background.
uniform sampler2D strokes : filter_linear_mipmap,repeat_disable;
varying float complexion;
varying float exposure;
varying vec3 origin;
void vertex() {
    origin=MODEL_MATRIX[3].xyz;
    float seed=fract(dot(origin,vec3(.8197,.27437,.35331)));
    complexion=.25*sin(origin.x*.37+origin.z*.55)+seed*.5;
    exposure=UV2.x*.32+UV2.y*.052+.22*seed-.339;

}
void fragment() {
    vec2 ink=texture(strokes,UV).rg;
    vec2 local=fract(UV*2.)-.5;
    float edge=smoothstep(.25,.58,abs(dot(NORMAL,VIEW)));
    if(ink.y<.44 || dot(local,local)>.231*edge)discard;
    float atmosphere=smoothstep(22.,89.,length(VERTEX));
    float tone=clamp(ink.x+exposure,0.,1.);
    vec3 low=vec3(.119,.206,.187);
    vec3 mid=vec3(.236,.385,.201);
    vec3 light=vec3(.525,.607,.265);
    vec3 color=mix(low,mid,smoothstep(.03,.58,tone));
    color=mix(color,light,smoothstep(.53,.99,tone));
    color+=vec3(.13,.076,-.042)*(complexion-.27);
    color=mix(color,vec3(.235,.393,.347),atmosphere*.46);
    NORMAL=(VIEW_MATRIX*vec4(.12,.982,.119,0.)).xyz;
    ALBEDO=color;
    ROUGHNESS=1.;
}
