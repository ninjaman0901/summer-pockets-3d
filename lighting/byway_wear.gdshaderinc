// 08: sparse surface-only field. RGBA = longitudinal feather, signed
// footprint, cross-track coordinate, bounding envelope. Outside the three
// local tiles all consumers take their original code path. Units are metres.
uniform sampler2D byway_field:filter_linear,repeat_disable;
vec4 byway_at(vec2 q){
    vec2 tile;
    if(q.x> -346. && q.x< -316. && q.y> -83. && q.y< -15.){
        tile=vec2(8.,8.)+4.*(q.yx+vec2(83.,346.));
    } else if(q.x> -216. && q.x< -104. && q.y>59. && q.y<83.){
        tile=vec2(8.,144.)+4.*(q+vec2(216.,-59.));
    } else if(q.x> -34. && q.x<82. && q.y>69. && q.y<117.){
        tile=vec2(8.,257.)+4.*(q+vec2(34.,-69.));
    } else {return vec4(0.);}
    return texture(byway_field,(tile+vec2(.5))/512.);
}
float byway_hash(vec2 q){
    vec3 p=fract(q.xyx*vec3(.14739,.15307,.15351));
    p+=dot(p,p.yzx+29.61);
    return fract((p.x+p.z)*p.y);
}
float byway_noise(vec2 q){
    vec2 i=floor(q),t=fract(q);
    t*=t*(3.-2.*t);
    return mix(mix(byway_hash(i),byway_hash(i+vec2(1.,0.)),t.x),
        mix(byway_hash(i+vec2(0.,1.)),byway_hash(i+vec2(1.)),t.x),t.y)-.5;
}
// Both the retiring display strip and the underlying soil use this same
// grain field. The native ground provides the original lighting and slope.
vec4 byway_tread(vec2 q,vec4 arc,float d){
    vec2 step_xy=q*mat2(vec2(.824,-.566),vec2(.566,.824));
    float close_grit=1.-smoothstep(5.,19.,d);
    float blot=byway_noise(step_xy*.34+vec2(7.2,1.9));
    float fleck=byway_noise(q*1.51+blot*.3);
    float seed=byway_noise(step_xy*4.32);
    float grit=close_grit*byway_noise(q*17.3);
    float nib=.47*blot+.31*fleck+.19*seed+.083*grit;
    float worn=(arc.g-.5)*2.77778+nib;
    float cut=smoothstep(-.33,.30,worn);
    float within=smoothstep(-.06,.47,worn-.4*nib);
    float dry=clamp(.45+.52*blot+.37*fleck+.14*seed+.068*arc.b,0.,1.);
    vec3 path=mix(vec3(.286,.234,.146),vec3(.425,.367,.258),dry);
    vec3 straw=mix(vec3(.154,.251,.072),vec3(.307,.337,.132),dry);
    path+=vec3(.049*seed+.066*grit+.019*close_grit*byway_noise(q*39.3));
    path+=vec3(.054,.051,.047)*smoothstep(.278,.52,grit+.23*seed);
    path=mix(straw,path,.46+.54*within);
    return vec4(path,cut);
}
