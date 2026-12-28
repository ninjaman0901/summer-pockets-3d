shader_type spatial;
render_mode specular_disabled;
#include "res://lighting/terrace_blend.gdshaderinc"
varying vec3 land;
varying vec3 pigment;
varying vec3 slope;
float hash2(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.121,.131,.164));
    q+=dot(q,q.yzx+19.3);
    return fract((q.x+q.y)*q.z);
}
float field(vec2 p) {
    vec2 i=floor(p),u=fract(p);
    u=u*u*(3.-2.*u);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),u.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),u.x),u.y);
}
// O: only the moved group uses this inverse chart. Direction has no offset.
vec3 o_direction(vec3 w) {
    return vec3(dot(w.xz,vec2(-0.650053643,0.759888321)),w.y,dot(w.xz,vec2(-0.759888321,-0.650053643)));
}
vec3 o_legacy(vec3 position) {
    return o_direction(position-vec3(105.700000000,0.,58.400000000))+vec3(-674.733000000,0.,-242.862000000);
}
void vertex() {
    land=o_legacy((MODEL_MATRIX*vec4(VERTEX,1.)).xyz);
    pigment=COLOR.rgb;
    slope=normalize(o_direction(MODEL_NORMAL_MATRIX*NORMAL));
}
float terrace_dist(vec2 p,vec2 a,vec2 b) {
    vec2 t=b-a;
    return length((p-a)-t*clamp(dot(p-a,t)/dot(t,t),0.,1.));
}
void fragment() {
    vec3 n=normalize(slope);
    float near_detail=1.-smoothstep(15.,70.,length(VERTEX));
    vec2 soil=land.xz+land.y*vec2(.36,.93);
    float large=field(soil*.46)-.5;
    float small=field(soil*2.23)-.5;
    float grass=0.;
    if(near_detail>.015) {
        grass=.09*(field(soil*12.9)-.5)+.061*(field(soil*62.)-.5);
    }
    vec3 turf=pigment*(1.+.28*large+.185*small)+vec3(grass*near_detail);
    turf=mix(turf,turf*vec3(1.06,.98,.85),smoothstep(0.,.47,large));
    float steep=1.-smoothstep(.44,.76,n.y);
    // Natural cut; the actual concrete diamond face has a separate mesh.
    // Blend two vertical projections and the horizontal projection. All three
    // are smooth continuous fields. No bricks, tile grid or stretched cap.
    if(steep>.001){
        vec3 w=pow(max(abs(n),vec3(.001)),vec3(3.));
        w/=w.x+w.y+w.z;
        vec2 t1=vec2(land.z+.27*land.x,land.y-.169*land.z);
        vec2 t2=vec2(land.x+.21*land.z,land.y+.135*land.x);
        float weather=w.x*field(t1*.692)+w.z*field(t2*.692)+w.y*field(land.xz*.692);
        float chips=w.x*field(t1*vec2(2.65,5.62))+w.z*field(t2*vec2(2.65,5.62))+w.y*field(land.xz*3.52);
        float hue=field((t1+t2)*.165);
        float ledge=(field(vec2(land.z*.31+land.x*.295,land.y*2.07+.34*weather+large))-.5);
        vec3 earth=mix(vec3(.227,.193,.134),vec3(.306,.308,.25),hue)+
               vec3((weather-.5)*.134+(chips-.5)*.121+ledge*.06+grass*near_detail);
        vec3 moss=mix(vec3(.069,.118,.043),vec3(.179,.257,.077),weather)+vec3((chips-.5)*.061);
        float colonised=smoothstep(.282,.671,.58*weather+.177*chips+.554*n.y-large*.085);
        turf=mix(turf,mix(earth,moss,colonised),steep);
    }
    ALBEDO=clamp(turf*vec3(1.07,.97,1.02)+vec3(.068,.087,.085),vec3(.012),vec3(.93));
    // Air between the old ridge and the new shops. The bank geometry
    // and the walking surface above it remain in the same location.
    float street=1.-smoothstep(18.,37.,distance(o_legacy(CAMERA_POSITION_WORLD).xz,vec2(-473.,-316.)));
    float distant=street*smoothstep(19.,44.,length(VERTEX))*smoothstep(4.85,14.2,land.y);
    ALBEDO=mix(ALBEDO,vec3(.326,.512,.476)+vec3(.124*large+.058*small),distant*.64);
    EMISSION=vec3(.063,.092,.142)*distant;
    ROUGHNESS=.96;
    ALBEDO=flank(land,ALBEDO,n.y,length(VERTEX));
    // A worn shortcut on the actual collision terrain, never a decal plane.
    if (land.x>-572. && land.x< -541. && land.z> -273. && land.z< -258. && land.y>20.7) {
        vec2 u=land.xz+vec2(604.,274.);
        float d=terrace_dist(u,vec2(34.9,12.61),vec2(37.3,13.38));
        d=min(d,terrace_dist(u,vec2(37.3,13.38),vec2(44.2,13.8)));
        d=min(d,terrace_dist(u,vec2(44.2,13.8),vec2(47.,13.29)));
        d=min(d,terrace_dist(u,vec2(47.,13.29),vec2(58.79,11.81)));
        d=min(d,terrace_dist(u,vec2(58.79,11.81),vec2(59.51,10.38)));
        d=min(d,terrace_dist(u,vec2(59.51,10.38),vec2(59.45,6.37)));
        d=min(d,terrace_dist(u,vec2(59.45,6.37),vec2(58.87,1.93)));
        float wd=1.-smoothstep(.42,.99,d+.16*large+.18*small+.027*sin(land.z*3.));
        vec3 dirt=vec3(.493,.383,.228)+vec3(.075*large+.087*small+.68*grass*near_detail);
        ALBEDO=mix(ALBEDO,dirt,wd*.962);
    }

}
