shader_type spatial;
render_mode specular_disabled;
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
    ROUGHNESS=.96;
}
