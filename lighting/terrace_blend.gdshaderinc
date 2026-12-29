// One world-space, sun-bleached ground palette across the old terrain cut.
// The winding foot of the retaining wall is irregular; never paint a planar
// divider at the old terrain tile's X or Z border.
float meadow(vec2 q) {
    vec3 a=fract(q.xyx*vec3(.123,.131,.169));
    a+=dot(a,a.yzx+19.32);
    return fract((a.x+a.y)*a.z);
}
float mulch(vec2 p) {
    vec2 i=floor(p),u=fract(p);u*=u*(3.-2.*u);
    return mix(mix(meadow(i),meadow(i+vec2(1.,0.)),u.x),
               mix(meadow(i+vec2(0.,1.)),meadow(i+1.),u.x),u.y);
}
float basin_edge(vec2 p,vec2 a,vec2 b){
    vec2 basis=b-a;
    return length(p-a-basis*clamp(dot(p-a,basis)/dot(basis,basis),0.,1.));
}
vec3 flank(vec3 p,vec3 prior,float up,float dist) {
    float c=smoothstep(-722.,-701.,p.x)*(1.-smoothstep(-407.,-381.,p.x));
    c*=smoothstep(-281.,-262.,p.z)*(1.-smoothstep(-220.,-206.,p.z));
    // Run the same hand-flecked tones up the lower school approach.
    // This also matches the edge of the new landings to the older grade.
    float school_cut=smoothstep(-366.,-339.,p.x)*(1.-smoothstep(-210.,-191.,p.x));
    school_cut*=smoothstep(-299.,-278.,p.z)*(1.-smoothstep(-191.,-174.,p.z));
    c=max(c,school_cut);
    c*=smoothstep(.46,.91,up);
    if(c>.002){
        vec2 s=p.xz+p.y*vec2(.37,.49);
        float a=mulch(.29*s), b=mulch(1.24*s),fine=1.-smoothstep(19.,63.,dist);
        float l=.46*a+.36*b+.18*mulch(.085*s);
        vec3 glade=mix(vec3(.114,.202,.083),vec3(.279,.361,.124),smoothstep(.24,.79,l));
        glade+=vec3(.049,.038,.031)*(b-.46);
        if(fine>.02)glade+=vec3(.069,.072,.058)*(mulch(s*37.)-.5)*fine+vec3(.072)*(mulch(s*7.)-.49)*fine;
        prior=mix(prior,glade,c);
    }
    // The path leaves the cape walk at an angle. Its soil and irregular
    // margins live on the actual walking surface, including the mantle seam.
    if(p.x < -541. && p.x > -556. && p.z > -265. && p.z < -237.) {
        float gap=4.;
        gap=min(gap,basin_edge(p.xz,vec2(-544.4150,-239.9000),vec2(-546.9800,-242.1700)));
        gap=min(gap,basin_edge(p.xz,vec2(-546.9800,-242.1700),vec2(-549.2800,-243.8400)));
        gap=min(gap,basin_edge(p.xz,vec2(-549.2800,-243.8400),vec2(-550.8500,-245.9900)));
        gap=min(gap,basin_edge(p.xz,vec2(-550.8500,-245.9900),vec2(-551.1600,-247.9500)));
        gap=min(gap,basin_edge(p.xz,vec2(-551.1600,-247.9500),vec2(-551.5300,-249.7000)));
        gap=min(gap,basin_edge(p.xz,vec2(-551.5300,-249.7000),vec2(-552.5300,-252.8500)));
        gap=min(gap,basin_edge(p.xz,vec2(-552.5300,-252.8500),vec2(-552.6300,-255.8900)));
        gap=min(gap,basin_edge(p.xz,vec2(-552.6300,-255.8900),vec2(-552.1500,-258.9200)));
        gap=min(gap,basin_edge(p.xz,vec2(-552.1500,-258.9200),vec2(-551.0000,-262.0000)));
        float worn=mulch(p.xz*.58), grit=mulch(p.xz*3.38);
        float pressure=.91+.19*worn+.21*(grit-.45)+.193*(mulch(p.xz*.17)-.46);
        float edge=1.-smoothstep(pressure-.24,pressure+.31,gap);
        float coarse=mulch(p.xz*17.36);
        float detail=.19*(worn-.51)+.112*(grit-.53)+.12*(coarse-.53);
        vec3 clay=mix(vec3(.355,.298,.191),vec3(.492,.422,.277),1.-smoothstep(.21,1.11,gap));
        vec3 sand=clay+vec3(1.04,.96,.79)*detail;
        sand=mix(sand,vec3(.203,.238,.094),smoothstep(.5,1.02,gap)*.28*worn);
        prior=mix(prior,sand,edge*.95);
    }
    return prior;
}
