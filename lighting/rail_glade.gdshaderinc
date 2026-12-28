// G: weathered railway in the sun. One world-space field crosses the old
// extrusion, new turnout, forest soil, footpath into the cave and both tents.
// It never changes the tunnel, beach, hull or dark interior. Do not apply a
// radial light or a screen-space vignette: these are actual surface colours.
uniform sampler2D old_rail_field:filter_linear_mipmap,repeat_disable;
float rail_speck(vec2 v){
    vec3 q=fract(v.xyx*vec3(.1421,.1347,.1739));
    q+=dot(q,q.zyx+24.19);
    return fract((q.x+q.y)*q.z);
}
float rail_wash(vec2 p0){
    vec2 it=floor(p0),t=fract(p0);
    t*=t*(3.-2.*t);
    return mix(mix(rail_speck(it),rail_speck(it+vec2(1.,0.)),t.x),mix(rail_speck(it+vec2(0.,1.)),rail_speck(it+vec2(1.)),t.x),t.y);
}
vec4 rail_earth(vec3 island_pt,vec3 axis,float d){
    vec3 pos=island_pt-vec3(-212.,0.,146.);
    if(pos.x< -324.||pos.x> -204.||pos.z<104.||pos.z>164.||pos.y<9.0)return vec4(0.);
    vec2 uv=((pos.xz+vec2(324.,-104.))*5.+vec2(.5))/vec2(601.,301.);
    vec4 cue=texture(old_rail_field,uv);
    if(cue.b<.005)return vec4(0.);
    vec2 border=min(uv,1.-uv)*vec2(120.,60.);
    float zone=cue.b*smoothstep(0.,2.87,min(border.x,border.y))*smoothstep(9.,13.,pos.y);
    // The portal is a real opening. Limit warm spill to its sill; shaded
    // tunnel geometry stays dark even where a hill lies vertically above it.
    vec2 cave=pos.xz-vec2(-310.5,140.5);
    float depth=dot(cave,vec2(-.5538,.8326));
    float dx=abs(dot(cave,vec2(-.8326,-.5538)));
    float local=1.-smoothstep(9.,14.,length(cave));
    float inner=local*(1.-smoothstep(1.54,2.17,dx))*(1.-smoothstep(2.93,3.78,pos.y-17.8));
    zone*=1.-inner*smoothstep(-.22,.71,depth);
    zone*=1.-local*smoothstep(1.54,3.57,depth);
    float y_axis=abs(normalize(axis).y);
    vec2 plane=pos.xz+pos.y*vec2(.34,.16);
    vec2 wall_uv=vec2(pos.x-.55*pos.z,pos.y);
    float low=rail_wash(plane*.42)-.5;
    float green=rail_wash(plane*1.7+.46*low)-.5;
    float chips=rail_wash(plane*5.37)-.5;
    float dust=0.;
    if(d<47.) dust=(rail_wash(plane*34.22+.19*green)-.5)*(1.-smoothstep(13.,47.,d));
    float fleck=green*.10+low*.146+chips*.111+dust*.153;
    float grass_line=smoothstep(.32,.79,cue.r+.393*green+.17*chips+.154*low);
    float camp=smoothstep(.13,.93,cue.g+.224*green+.277*chips+.207*low);
    float gravel=max(grass_line,camp);
    float edge=smoothstep(.10,.82,cue.a+.21*low+.24*green+.12*chips);
    vec3 under=mix(vec3(.138,.251,.083),vec3(.298,.401,.147),.61+.46*green+.62*low);
    vec3 moss=mix(under,vec3(.338,.394,.121),.72*edge);
    vec3 earth=mix(vec3(.345,.279,.179),vec3(.562,.475,.331),.56+.61*green+.47*low);
    earth+=vec3(.103,.121,.092)*smoothstep(.164,.48,green+.31*chips+low*.11);
    vec3 skin=mix(moss,earth,gravel*.971);
    skin+=fleck*mix(.76,1.,gravel);
    // H. Pale flecks and broken flat slate on the fifty-odd metre approach.
    // Only rubbed earth before the first steel; pine needle edges run into it.
    float upperpath=1.-smoothstep(.075,.48,cue.r);
    float step_foot=cue.g*upperpath*smoothstep(-259.,-252.,pos.x)*(1.-smoothstep(148.,152.,pos.z));
    if(step_foot>.08&&d<39.){
        vec2 fl=plane*vec2(3.73,5.07)+vec2(green,.44*low);
        vec2 cell=floor(fl),rel=fract(fl);
        float seed=rail_speck(cell+.82);
        vec2 offset=vec2(rail_speck(cell+.13),rail_speck(cell+.94))*.22+.39;
        vec2 chip=abs(rel-offset)*vec2(.93,1.16);
        float dist=max(chip.x*.68+chip.y*.64,max(chip.x,chip.y));
        float shade=1.-smoothstep(.21+.092*seed,.31+.083*seed,dist);
        float mark=smoothstep(.15,.45,seed-.21*low+.3*chips);
        float gravel_h=shade*mark*step_foot*smoothstep(.63,.94,y_axis)*(1.-smoothstep(13.,39.,d));
        vec3 slate=mix(vec3(.266,.275,.227),vec3(.653,.586,.431),seed);
        skin=mix(skin,slate*(.77+.27*chips+.35*smoothstep(.3,.58,rel.y)),gravel_h*.86);
    }
    skin+=vec3(.153,.142,.098)*smoothstep(.34,.5,chips+.45*dust)*edge;
    vec2 w=wall_uv+low*.198;
    float seam=rail_wash(w*vec2(.663,1.09))-.5;
    float stone=rail_wash(w*vec2(4.,8.3))-.5;
    float stain=smoothstep(-.07,.43,.49*green+.32*chips+.56*seam+.42*low);
    vec3 bank=mix(vec3(.302,.292,.217),vec3(.536,.518,.382),.57+.71*seam+.68*stone);
    bank=mix(bank,vec3(.182,.262,.077),stain*.88);
    bank+=vec3(.063,.073,.038)*chips+stone*.11+dust*.093;
    float ridge=local*smoothstep(1.73,2.72,max(dx,(pos.y-17.8)*.74));
    bank=mix(bank,bank*1.16+vec3(.105,.094,.076),ridge*(1.-stain*.66));
    skin=mix(bank,skin,smoothstep(.35,.76,y_axis));
    return vec4(clamp(skin,vec3(.038),vec3(.78)),zone);
}

