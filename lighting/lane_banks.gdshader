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
void vertex() {
    land=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    pigment=COLOR.rgb;
    slope=NORMAL;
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
    // A battered, mortar-set basalt bank at the back of the inhabited terrace.
    // North–south sections use a second projection so the joints never stretch.
    if (steep>.001) {
        vec2 face=vec2(abs(n.z)>.63?land.x:land.z,land.y);
        float streak=field(face*vec2(2.,.086))-.5;
        float wear=field(face*5.39)-.5;
        float foot=smoothstep(4.65,6.32,land.y);
        float grain=near_detail*(field(face*39.)-.5);
        vec2 coord=face*vec2(1.25,2.22)+vec2(.049,.031)*wear;
        coord.x+=mod(floor(coord.y),2.)*.50;
        vec2 cell=floor(coord);
        vec2 g=fract(coord);
        vec2 edge=min(g,1.-g);
        float seam=1.-smoothstep(.013,.045,min(edge.x*1.83,edge.y));
        float relief=smoothstep(.89,.987,g.y)-smoothstep(.92,.996,1.-g.y);
        float stone=hash2(cell);
        float moss=smoothstep(.255,.54,.74*streak+small*.36+.27*(1.-foot)+.1*wear);
        vec3 block=mix(vec3(.202,.221,.225),vec3(.388,.39,.356),stone);
        block+=vec3(.119*streak+.068*wear+.052*grain+.044*relief-.017*small);
        block=mix(block,vec3(.137,.149,.142)+vec3(.036*grain),seam*.91);
        block=mix(block,vec3(.095,.181,.073),moss*.91);
        vec3 bedrock=vec3(.289,.28,.232)+vec3(.12*large+.08*small+.069*grain);
        float terrace=smoothstep(-280.,-269.,land.z)*(1.-smoothstep(.41,.64,n.y));
        turf=mix(turf,mix(bedrock,block,terrace),steep);
    }
    ALBEDO=clamp(turf*vec3(1.07,.97,1.02)+vec3(.068,.087,.085),vec3(.012),vec3(.93));
    // Air between the old ridge and the new shops. The bank geometry
    // and the walking surface above it remain in the same location.
    float street=1.-smoothstep(18.,37.,distance(CAMERA_POSITION_WORLD.xz,vec2(-473.,-316.)));
    float distant=street*smoothstep(19.,44.,length(VERTEX))*smoothstep(4.85,14.2,land.y);
    ALBEDO=mix(ALBEDO,vec3(.326,.512,.476)+vec3(.124*large+.058*small),distant*.64);
    EMISSION=vec3(.063,.092,.142)*distant;
    ROUGHNESS=.96;
    ALBEDO=flank(land,ALBEDO,n.y,length(VERTEX));
}
