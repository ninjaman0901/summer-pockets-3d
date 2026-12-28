shader_type spatial;
render_mode specular_disabled;
uniform bool ridge_links=false;
varying vec2 position_xz;
varying vec3 chalk;
float hash2(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.121,.131,.164));
    q+=dot(q,q.yzx+19.3);
    return fract((q.x+q.y)*q.z);
}
float grain(vec2 p){
    vec2 i=floor(p),u=fract(p);
    u=u*u*(3.-2.*u);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),u.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),u.x),u.y);
}
void vertex() {
    position_xz=VERTEX.xz;
    chalk=COLOR.rgb*vec3(1.738,1.610,1.538);
}
void fragment() {
    vec2 p=position_xz;
    float near_detail=1.-smoothstep(5.,28.,length(VERTEX));
    float surface=grain(p*1.09)-.5;
    float grit=grain(p*6.88)-.5;
    float blot=grain(p*.375)-.5;
    float aggregate=.104*surface+.061*grit+.096*blot;
    float side=smoothstep(.78,1.,abs(UV.y));
    float gutter=smoothstep(.922,.932,abs(UV.y));
    float erosion=0.;
    float joint=0.;
    if(near_detail>.003) {
        aggregate += near_detail*(.067*(grain(p*51.)-.5)+.041*(grain(p*131.)-.5));
        // Fractured seams following the poured slabs, not painted linework.
        float w=UV.x+surface*.38+grit*.071+.21*sin(UV.y*4.7+UV.x*.12);
        float line=abs(fract(w/5.93)-.5)*5.93;
        float fw=clamp(fwidth(w),.004,.16);
        erosion=(1.-smoothstep(.004,.010+fw,line))*smoothstep(-.17,.3,blot+.6*surface);
        float crack=abs(abs(UV.y)-.921);
        joint=(1.-smoothstep(.001,.006+fwidth(UV.y),crack))*.087;
    }
    vec3 edge=mix(vec3(.976,.985,.978),vec3(.94,.95,.91),side);
    ALBEDO=chalk*edge+vec3(.046,.038,.048)+vec3(aggregate-.022*side+.052*gutter-(joint+.123*erosion)*near_detail);
    // The broad quay receives the full sky and has a lighter aggregate.
    // Preserve the warm slab joints instead of clipping them at noon.
    ALBEDO*=mix(1.,.786,1.-smoothstep(-336.92,-336.78,p.y));
    if(p.x> -563.6 && p.x< -560.4 && p.y> -272. && p.y< -256.){
        float opening=smoothstep(-271.9,-270.5,p.y);
        float shadow=smoothstep(-562.45,-561.93,p.x+.45*(p.y+269.1));
        ALBEDO+=opening*vec3(.105,.087,.058);
        ALBEDO=mix(ALBEDO,ALBEDO*vec3(.65,.68,.79),opening*(1.-shadow)*(1.-smoothstep(-268.8,-267.85,p.y)));
    }
    // Preserve texture detail on the two approaches instead of clipping to white.
    float fork=max(1.-smoothstep(-634.,-611.,p.x),smoothstep(-488.,-453.,p.x))*
               smoothstep(-288.,-269.,p.y);
    ALBEDO*=1.-.204*fork;
    ALBEDO-=vec3(.054,.046,.035)*side*fork;
    // Outside the last houses the service walk fades into a two-person
    // worn path, not 175 more metres of bleached concrete. Preserve each
    // crossing and the entrance to the school shortcut. Same solid tread.
    float east=smoothstep(-497.,-484.,p.x)*(1.-smoothstep(-448.,-439.,p.x));
    float west=smoothstep(-675.,-666.,p.x)*(1.-smoothstep(-613.,-602.,p.x));
    float path=max(east,west)*smoothstep(-285.,-279.,p.y)*(1.-smoothstep(-255.,-250.,p.y));
    if(ridge_links && path>.001){
        float warp=.08*sin(UV.x*.37)+.086*blot+.038*surface;
        float bank=abs(warp+UV.y)+.133*surface+.16*grit;
        // Only the shoulder of the thin visual topping is feathered out.
        // Its real, continuous grass substrate and collision stay intact.
        if(bank>1.41-.672*path+.057*grain(p*27.)) discard;
        float edge_wear=smoothstep(.37,.785,bank);
        vec3 pressed=mix(vec3(.392,.326,.219),vec3(.529,.47,.352),.54+.85*blot)+vec3(aggregate*.77-.058*abs(UV.y));
        vec3 green=mix(vec3(.144,.207,.082),vec3(.263,.353,.135),.48+surface)+vec3(.087*grit+.061*blot);
        ALBEDO=mix(ALBEDO,mix(pressed,green,edge_wear),path);
    }
    ROUGHNESS=.965;
}
