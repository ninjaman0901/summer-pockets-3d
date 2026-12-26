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
    return prior;
}
