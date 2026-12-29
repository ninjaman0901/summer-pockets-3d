// G — world-space walking wear. R: village tread. G: 25 residential apron
// approaches and office. B: worn leaves on the ForestPass path. A: outdoor
// soil influence, filtered in world coordinates. No extra surface or blocker.
uniform sampler2D woodlane:filter_linear_mipmap,repeat_disable;
vec4 wood_soil_local(vec3 p, vec3 normal, float d_root, float range_d, float reclaim){
    if(p.x< -323.||p.x> -23.||p.z<48.||p.z>148.) return vec4(0.);
    vec2 uv=((p.xz+vec2(323.,-48.))*5.+vec2(.5))/vec2(1501.,501.);
    vec4 guide=texture(woodlane,uv);
    // Reclaim the red street mask only. Keep all stairs, field mouths,
    // the ForestPass branch and the original orchard ground shadow.
    guide.r*=1.-reclaim;
    if(guide.a<.003) return vec4(0.);
    vec2 border=min(uv,1.-uv)*vec2(300.,100.);
    float border_mix=smoothstep(0.,5.,min(border.x,border.y))*smoothstep(2.4,3.75,p.y);
    vec3 w=abs(normalize(normal));w*=w;w*=w;w/=max(.001,w.x+w.y+w.z);
    vec4 lay=strokes(p*.04211,w);
    vec4 leaf=strokes(p*.1443+.105*lay.rab,w);
    float surface=smoothstep(.26,.83,normal.y);
    float sun=smoothstep(.32,.65,.51*lay.r+.26*lay.g+.23*leaf.a);
    float noise=(leaf.a-.5)+.7*(leaf.r-.5)+.31*(lay.g-.5);
    float nib=.49*(leaf.b-.49)+.28*(lay.a-.5)+.13*(leaf.r-.48);
    vec3 moss=mix(vec3(.105,.225,.097),vec3(.239,.358,.115),sun);
    float mote=smoothstep(.54,.71,.68*leaf.g+.32*lay.b);
    moss+=vec3(.067,.076,.033)*mote;
    moss+=noise*vec3(.077,.092,.045);
    vec3 earth=mix(vec3(.167,.189,.129),vec3(.326,.312,.191),sun);
    moss=mix(earth+noise*.096,moss,.31+.69*surface);
    moss=soil_root(moss,1.,d_root,range_d);
    float trail=smoothstep(.18,.86,guide.b+nib);
    float door=smoothstep(.16,.89,guide.g+.78*nib);
    float verge=smoothstep(.083,.64,guide.r+.72*nib);
    float tread=smoothstep(.35,.91,guide.r+.51*nib);
    vec3 soil=mix(vec3(.267,.196,.109),vec3(.477,.40,.256),.28+.52*sun+.15*lay.b);
    soil+=.111*noise+.053*(leaf.g-.5);
    soil=mix(soil,moss,.14*mote);
    vec3 dust=mix(vec3(.341,.287,.191),vec3(.475,.418,.301),.48*sun+.26*leaf.r+.26*lay.g);
    dust+=vec3(.099,.105,.077)*noise;
    vec3 hard=mix(vec3(.36,.335,.288),vec3(.497,.478,.435),.24+.42*sun+.34*leaf.g);
    hard+=.085*noise+.054*(leaf.b-.5);
    vec3 colour=mix(moss,soil,trail*.978);
    colour=mix(colour,dust,door*.95);
    colour=mix(colour,mix(dust,moss,.31),verge*.67);
    colour=mix(colour,hard,tread*.954);
    return vec4(colour,guide.a*border_mix);
}


vec4 wood_soil(vec3 p, vec3 normal, float d_root, float range_d){
    return wood_soil_local(p,normal,d_root,range_d,0.);
}
