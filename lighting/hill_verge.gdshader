shader_type spatial;
render_mode cull_disabled,specular_disabled;
uniform int family=0;
varying vec3 pigment;
void vertex() {
    vec3 anchor=MODEL_MATRIX[3].xyz;
    float seed=fract(sin(anchor.x*21.387+anchor.z*7.63)*16543.561);
    float k=COLOR.r;
    vec3 shadow=vec3(.121,.212,.061);
    vec3 tip=mix(vec3(.526,.678,.212),vec3(.741,.786,.332),seed);
    if(family==1){shadow=vec3(.051,.205,.135);tip=mix(vec3(.343,.622,.202),vec3(.469,.692,.295),seed);}
    if(family==2){shadow=vec3(.061,.196,.092);tip=mix(vec3(.353,.568,.112),vec3(.573,.725,.251),seed);}
    pigment=mix(shadow,tip,k*k*.59+.41*k)*(.85+.22*seed);
    vec2 phase=anchor.xz*vec2(.41,.71);
    float wave=.5*sin(dot(phase,vec2(.43,.91))+TIME*1.43)+.21*sin(3.9*TIME+phase.x*.235);
    VERTEX.xz+=vec2(.038,.024)*wave*k*k;
}
void fragment() {
    if(!FRONT_FACING) NORMAL=-NORMAL;
    NORMAL=normalize(mix(NORMAL,mat3(VIEW_MATRIX)*vec3(.0,1.,.0),.72));
    ALBEDO=pigment;
    EMISSION=pigment*.083;
    ROUGHNESS=1.;
}
