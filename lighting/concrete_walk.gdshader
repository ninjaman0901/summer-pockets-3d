shader_type spatial;
render_mode specular_disabled;
#include "res://lighting/byway_wear.gdshaderinc"
uniform bool byway_local=false;
varying vec2 land;
varying vec3 tint;
float hash(vec2 p){
    vec3 q=fract(p.xyx*vec3(.121,.131,.164));
    q+=dot(q,q.yzx+19.3);
    return fract((q.x+q.y)*q.z);
}
float grain(vec2 p){
    vec2 i=floor(p),a=fract(p);
    a=a*a*(3.-2.*a);
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),a.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),a.x),a.y);
}
#include "res://lighting/keeper_corner.gdshaderinc"
void vertex(){land=VERTEX.xz;tint=COLOR.rgb;}
void fragment(){
    float detail=1.-smoothstep(7.,34.,length(VERTEX));
    float variation=.095*(grain(land*.72)-.5)+.055*(grain(land*4.1)-.5);
    if(detail>.015)variation+=detail*.058*(grain(land*43.)-.5);
    ALBEDO=tint+vec3(variation);
    if(land.y>278. && land.x> -108.){
        float blend=smoothstep(278.,299.,land.y);
        float worn=grain(land*.31);
        vec3 stone=mix(vec3(.617,.596,.536),vec3(.753,.706,.586),worn);
        ALBEDO=mix(ALBEDO,stone+variation,blend*.76);
    }
    // Maintain the original concrete port and house fronts. New inner-loop
    // tread is tagged in the blue channel and fades out towards its verge.
    if(tint.b<.35) {
        float ditch=grain(land*.65)*.65+grain(land*4.4)*.35;
        float edge=smoothstep(.18,.376,tint.r+(ditch-.5)*.26);
        if(edge<.37)discard;
        vec3 earth=mix(vec3(.345,.292,.178),vec3(.488,.426,.307),ditch);
        vec3 lane=mix(vec3(.21,.332,.104),earth,edge)+variation;
        ALBEDO=mix(lane,ALBEDO,smoothstep(.28,.35,tint.b));
    }
    // Three selected mesh instances only. Their old display triangles
    // recede into broken edges, revealing the continuous textured ground.
    // No global colour rule: untouched meshes use the default false.
    if(byway_local){
        vec4 stretch=byway_at(land);
        if(stretch.r>.002){
            vec4 feet=byway_tread(land,stretch,length(VERTEX));
            // Oblique two-sided failure of the old binder. Crushed
            // aggregate and grasses encroach sooner from the uphill edge.
            float rip=byway_noise(land*.83)+.5*byway_noise(land*2.37)+.32*byway_noise(land*8.43);
            float side=(stretch.b-.5);
            float lip=clamp(.2+.55*feet.a+.17*rip-.31*side,.11,.91);
            if(stretch.r>lip) discard;
            float travel=stretch.r/lip;
            float rubble=byway_noise(land*5.43)+.49*byway_noise(land*14.22);
            float chip=smoothstep(.107,.45,rubble+.24*rip);
            vec3 grit=mix(vec3(.355,.313,.241),vec3(.444,.397,.307),chip);
            grit+=.045*rip+.061*rubble+.42*variation;
            vec3 canopy=vec3(.154,.274,.061)+.064*rip+.051*rubble;
            vec3 edge=mix(canopy,feet.rgb,feet.a);
            float grind=smoothstep(.016,.61,travel+.34*rip+.17*rubble);
            float breach=smoothstep(.33,.99,travel+.27*rip-.14*chip);
            ALBEDO=mix(mix(ALBEDO,grit,grind),edge,breach);
        }
    }
    if(keeper_corner && land.y > 301.16 && land.x < -45.) {
        vec4 landing=keeper_approach(land,ALBEDO,detail);
        if(landing.a<.5)discard;
        ALBEDO=landing.rgb;
    }
    ROUGHNESS=.96;
}
