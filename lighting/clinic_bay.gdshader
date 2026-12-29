shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Local finishes only, driven by the same T key and sun as the island.
// No reflection or opaque card is drawn across a view window.
uniform int surface_kind = 0;
uniform int cape_time = 0;
varying vec3 site;
varying vec3 pigment;
varying vec3 axis;
varying float contribution;
float grain(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.1147,.1421,.1377));
    q+=dot(q,q.zxy+27.84);
    return fract((q.y+q.z)*q.x);
}
float noise2(vec2 p) {
    vec2 u=fract(p);
    u=u*u*(3.-2.*u);
    vec2 q=floor(p);
    return mix(mix(grain(q),grain(q+vec2(1.,0.)),u.x),mix(grain(q+vec2(0.,1.)),grain(q+vec2(1.)),u.x),u.y)-.5;
}
void vertex() {
    site=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-vec3(-411.,4.72,55.);
    axis=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    // The modelling library packs linear byte colours. On the compatibility
    // renderer, the lighting pipeline works in sRGB; decode once.
    pigment=mix(COLOR.rgb, mix(COLOR.rgb*12.92,1.055*pow(max(COLOR.rgb,vec3(.0)),vec3(.41666667))-.055,step(vec3(.0031308),COLOR.rgb)),float(OUTPUT_IS_SRGB));
}
void fragment() {
    vec3 normal=normalize(axis);
    vec2 uv=abs(normal.y)>.62?site.xz:vec2(site.x+site.z,site.y);
    vec3 col=pigment;
    vec3 tint=vec3(1.,.988,.975);
    float near_bay=1.-smoothstep(9.,34.,length(VERTEX));
    float grain1=noise2(uv*vec2(3.5,4.8));
    float grain2=noise2(uv*26.7)*near_bay;
    float wash=.027*grain1+.017*grain2;
    float ambient=.157;
    float ceiling=step(2.73,site.y);
    float indoors=(1.-smoothstep(3.08,3.34,site.y))*smoothstep(-.13,.01,site.y)*smoothstep(-10.27,-10.,site.x)*(1.-smoothstep(1.79,1.97,site.x))*smoothstep(.08,.20,site.z)*(1.-smoothstep(7.08,7.27,site.z));
    float foot=1.-smoothstep(.00,.32,site.y);
    contribution=.78;
    if (surface_kind==1) { // Painted, horizontally laid siding
        wash+=noise2(uv*vec2(2.7,42.))*.024;
        col*=.936;contribution=.66;ambient=.134;
        col*=1.-.095*smoothstep(2.9,3.40,site.y);
        col*=1.-.087*foot;
    } else if (surface_kind==2) { // Windows of unmodelled back rooms
        float rim=pow(1.-abs(dot(normalize(NORMAL),VIEW)),3.);
        col=mix(col*vec3(.70,.76,.84),vec3(.66,.80,.91),.14+rim*.34+.071*noise2(site.xz*vec2(.41,1.77)));
        col*=.82+.23*fract(site.y*.65);
        contribution=.34;ambient=.215;
    } else if (surface_kind==3) { // Fired tile
        wash+=noise2(uv*4.)*.027;
        col=mix(col,vec3(.68,.74,.79),.136*max(normal.y,0.));
        contribution=.72;
    } else if (surface_kind==4) { // Bedding, curtains
        wash+=.023*noise2(uv*vec2(67.,93.))*near_bay;
        col=mix(col,col*vec3(.80,.855,.946),.35*(1.-normal.y));
        contribution=.54;ambient=.245;
    } else if (surface_kind==5) { // Flooring, furniture
        float grain3=noise2(uv*vec2(1.8,63.)+.31*grain1);
        wash+=.080*grain3+.026*noise2(uv*vec2(4.,167.))*near_bay;
        col*=.965+.061*max(normal.y,.0);
    } else if (surface_kind==6) { // Old tile
        wash+=noise2(uv*3.)*.014;
        if (site.x>1.63) col*=.74;
        if (site.y<.01 && site.z<4.6 && site.x< -1.) {
            vec2 delta=abs(site.xz-vec2(-2.28,2.273));
            float shade=smoothstep(.0,.6,max(delta.x-1.02,abs(delta.y-.905)-.414));
            col*=.68+.32*shade;
        }
    } else if (surface_kind==8) { // Plants
        wash+=.126*noise2(site.xz*12.+site.y*4.7);
        ambient=.174;contribution=.86;
    } else if (surface_kind==9) { // Shaded metal joinery
        wash*=.37;contribution=.52;
    }
    col=clamp(col+vec3(wash),vec3(.011),vec3(1.));
    col*=mix(1.,.92+.08*ceiling,indoors);
    float artificial=0.;
    if (indoors>.0) {
        float lamplight=1.-smoothstep(.0,3.84,length(site.xz-vec2(-3.66,2.31)));
        float halllight=(1.-smoothstep(.86,2.76,abs(site.z-5.86)))*smoothstep(-10.8,-9.2,site.x);
        artificial=indoors*(.14+.22*max(lamplight,halllight));
    }
    tint=cape_time==2?vec3(.99,.90,.72):(cape_time==1?vec3(1.,.923,.795):tint);
    float daylight=cape_time==2?.16:(cape_time==1?.62:1.);
    ALBEDO=col;
    EMISSION=col*tint*(ambient*daylight+artificial*(1.20-daylight*.84));
    if (surface_kind==10) {
        EMISSION=vec3(.95,.955,.84)*(.68+.23*(1.-daylight));
        ALBEDO=vec3(.31); contribution=.0;
    }
    ROUGHNESS=.91;
}
void light() {
    float ndl=max(dot(NORMAL,LIGHT),0.);
    float toon=mix(ndl,smoothstep(.04,.61,ndl),.35);
    DIFFUSE_LIGHT+=LIGHT_COLOR*ATTENUATION*(contribution/PI)*toon;
}
