// Local compressed earth on original surfaces only. No duplicate silhouette,
// UV seam, detached decal or invented collision. Metric XZ, 8 texels/m.
uniform sampler2D home_pressure:hint_default_black,filter_linear_mipmap,repeat_disable;
vec3 home_soil(vec3 at_world, vec3 normal_world, vec3 original) {
    float east_fold=step(-205.,at_world.x);
    vec2 uv=(at_world.xz+mix(vec2(330.,274.),vec2(154.,192.),east_fold))/vec2(116.,66.);
    if(min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y))<=0.)return original;
    float foot=texture(home_pressure,vec2(uv.x,(uv.y+east_fold)*.5)).r;
    if(foot<.008)return original;
    // Earth grains use the same filtered island brush as the slope.
    vec4 wash=texture(brush,at_world.xz*.112+vec2(.47,.16));
    vec4 mineral=texture(brush,at_world.xz*.474+vec2(.3,.61));
    float noise=.31*(wash.g-.5)+.22*(mineral.b-.5)+.16*(mineral.g-.5);
    float edge=smoothstep(.045,.88,foot+noise*clamp(foot*4.,0.,1.));
    float shoulder=smoothstep(.023,.32,foot)*(1.-smoothstep(.39,.76,foot));
    float grime=.075*(wash.b-.5)+.108*(mineral.g-.5)+.078*(mineral.a-.5);
    vec3 dust=mix(vec3(.327,.279,.187),vec3(.487,.420,.315),.72*foot+.24*wash.r)+grime;
    vec3 bank=mix(original,vec3(.278,.293,.147)+grime*.45,shoulder*.46);
    vec3 worn=mix(bank,dust,edge*(.81+.10*wash.a));
    // Never carry foot wear up the throat of an adjacent rocky scarp.
    return mix(original,worn,smoothstep(.605,.757,abs(normalize(normal_world).y)));
}
