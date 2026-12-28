// H: the public coast walk turns into a quiet inland foot passage; one
// world-position field on both native skins, no floating path mesh.
uniform sampler2D headland_wear:filter_linear_mipmap,repeat_disable;
vec4 headland_soil(vec3 here,vec3 axis,float range_metres){
    if(here.x< -233.5||here.x> -152.5||here.z<118.5||here.z>203.5||here.y<.08)return vec4(0.);
    vec2 uv=((here.xz+vec2(234.,-118.))*10.+vec2(.5))/vec2(821.,861.);
    vec2 ink=texture(headland_wear,uv).rg;
    if(ink.g<.005)return vec4(0.);
    vec2 p=here.xz+here.y*vec2(.39,.31);
    float sun=rail_wash(p*.284)-.5;
    float grain=rail_wash(p*1.62+sun*.57)-.5;
    float bits=rail_wash(p*7.3+grain*.36)-.5;
    float powder=(rail_wash(p*28.7)-.5)*(1.-smoothstep(8.,43.,range_metres));
    float wash=.139*sun+.117*grain+.065*bits+.075*powder;
    float foot=smoothstep(.15,.87,ink.r+.227*grain+.175*bits+.098*sun);
    float coast=1.-smoothstep(2.38,5.32,here.y+grain*.26);
    vec3 ochre=mix(vec3(.248,.182,.096),vec3(.479,.383,.234),.55+sun*.39)+vec3(wash);
    vec3 stone=mix(vec3(.339,.326,.241),vec3(.582,.497,.336),.4+.157*grain+.46*sun)+vec3(wash);
    vec3 grass=mix(vec3(.064,.117,.045),vec3(.13,.206,.062),.4+.29*sun+.4*grain)+vec3(.267,.34,.135)*wash;
    vec3 under=mix(grass,mix(ochre,stone,coast),.902*foot+.049);
    float line=max(ink.g*.77,ink.r)*smoothstep(.58,.79,abs(axis.y));
    return vec4(max(under,vec3(.002)),line);
}

// H landforms: film of weathered salt rock below the wooded rise. Always
// shade the genuine geometry, not a hidden overhang or draped fake cliff.
vec4 headland_swale(vec3 here,vec3 axis,float dist){
    if(here.z<113.||here.z>222.||here.x< -413.||here.x> -142.)return vec4(0.);
    float reach=smoothstep(119.,139.,here.z)*(1.-smoothstep(195.,216.,here.z))
               *smoothstep(-409.,-380.,here.x)*(1.-smoothstep(-164.,-143.,here.x));
    float lee=smoothstep(113.,120.,here.z)*(1.-smoothstep(133.,144.,here.z))
             *smoothstep(-413.,-401.,here.x)*(1.-smoothstep(-377.,-364.,here.x));
    float weight=max(reach,lee)*(1.-smoothstep(15.7,22.9,here.y));
    if(weight<.002)return vec4(0.);
    // Viewed across the inlet, a south-facing cut collapses single
    // planar coordinates into parallel streaks. Sample the rock in Y too.
    vec3 tr=pow(abs(normalize(axis)),vec3(3.35));
    tr/=max(.001,tr.x+tr.y+tr.z);
    vec2 p=here.xz;
    float slow=dot(tr,vec3(rail_wash(here.zy*.217),rail_wash(p*.217),rail_wash(here.xy*.217)))-.5;
    float mineral=dot(tr,vec3(rail_wash(here.zy*1.23+slow*.32),rail_wash(p*1.22+slow*.3),rail_wash(here.xy*1.21+slow*.26)))-.5;
    float spar=dot(tr,vec3(rail_wash(here.zy*4.42+mineral*.31),rail_wash(p*4.63+mineral*.34),rail_wash(here.xy*4.13+mineral*.23)))-.5;
    float frost=0.;
    if(dist<40.)frost=(rail_wash(p*32.2+.17*spar)-.5)*(1.-smoothstep(14.,40.,dist));
    float steep=1.-abs(axis.y);
    float chip=.087*slow+.077*mineral+.061*spar+.069*frost;
    float rock=smoothstep(.123,.437,steep+.186*slow+.126*mineral+.041*spar);
    float near_water=1.-smoothstep(.54,2.34,here.y+.51*slow+.25*mineral);
    float dry_sand=(1.-rock)*near_water;
    float salt=rail_wash(vec2(here.x-here.z*.711,here.y*1.12)*.823+.183*mineral);
    float spray=1.-smoothstep(.10,.66,here.y+.083*mineral+.07*salt);
    vec3 turf=mix(vec3(.076,.136,.036),vec3(.201,.292,.089),.43+.58*slow+.26*mineral);
    vec3 slate=mix(vec3(.115,.134,.09),vec3(.363,.336,.239),.28+.44*salt+.52*slow+.47*mineral);
    vec3 margin=mix(vec3(.474,.41,.278),vec3(.721,.642,.475),.5+.75*slow);
    vec3 fill=mix(mix(turf,slate,rock),margin,dry_sand);
    fill=(fill+vec3(chip*.69))*(1.-.466*spray);
    return vec4(max(fill,vec3(.002)),weight*.782);
}
