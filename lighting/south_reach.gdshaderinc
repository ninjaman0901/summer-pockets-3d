// The two-channel dry brush is a distance-weighted wear and shade atlas,
// never collision or navigation. Project at ground Y only. No slabs, stairs,
// concrete or highway edges. Fine rock grain disappears with distance.
#include "res://lighting/pond_bed.gdshaderinc"
uniform sampler2D south_earth: filter_linear_mipmap, repeat_disable;
vec4 southern_bed(vec3 p3,vec3 n3, float eye_d, vec3 existing) {
    if(p3.x< -560.||p3.x> -210.||p3.z< 108.||p3.z>308.||p3.y<8.)return vec4(0.);
    vec2 world=p3.xz;
    vec2 uv=(world+vec2(560.,-108.))/vec2(350.,200.);
    vec2 mask=texture(south_earth,uv).rg;
    if(max(mask.r,mask.g)<.002) return vec4(0.);
    float grain=rail_wash(world*.39+p3.y*.19)-.5;
    float shade=rail_wash(world*1.96+vec2(.61,.47)*grain)-.5;
    float chips=rail_wash(world*7.24+vec2(.78,.21)*shade)-.5;
    float fines=0.;
    if(eye_d<41.) fines=(rail_wash(world*31.49+.43*shade)-.5)*(1.-smoothstep(11.,41.,eye_d));
    float braid=rail_wash(world*.089)-.5;
    float island=rail_wash(world*.23+1.86*braid)-.5;
    float fading=smoothstep(.53,.8, .48+.74*braid+.48*island+.34*grain);
    float tread=mask.r*(1.-.546*fading)+.39*grain+.212*shade+.121*chips;
    float trodden=smoothstep(.17,.87,tread);
    float root=mask.g*smoothstep(.39,.83,n3.y);
    float summer=clamp(.48+.64*grain+.26*shade+.28*chips,0.,1.);
    vec3 shade_grass=mix(vec3(.086,.146,.049),vec3(.247,.347,.106),summer);
    vec3 pine_floor=mix(existing,shade_grass,.58);
    pine_floor=mix(pine_floor,vec3(.232,.2,.087),.19+.29*shade+.16*fines);
    vec3 path=mix(vec3(.244,.177,.098),vec3(.473,.394,.245),summer);
    path+=vec3(.086,.093,.084)*smoothstep(.18,.48,chips+.33*fines+.16*shade);
    path+=.058*shade+.048*chips+.042*fines;
    path=mix(path,pine_floor,.115+.30*fading);
    float clear=smoothstep(.11,.67,tread);
    return vec4(mix(pine_floor,path,trodden),max(.72*root,.964*clear)*smoothstep(.52,.84,n3.y));
}
