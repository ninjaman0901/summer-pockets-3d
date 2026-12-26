shader_type spatial;
render_mode specular_disabled;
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
    // Local cast from the ivy along the low street. Air on the raised
    // lane stays bright; the lane under the trees has a lilac undertone.
    float near_street=smoothstep(-322.,-315.,p.y)*(1.-smoothstep(-307.,-296.,p.y));
    float apron=smoothstep(-476.,-473.,p.x)*(1.-smoothstep(-470.,-466.,p.x));
    float falloff=.16*grain(p*1.11)+.072*grain(p*4.5)+.17*(blot+.5);
    float shadowline=1.-smoothstep(-314.4,-307.,p.y+.20*(p.x+471.)+1.36*falloff);
    float dapple=grain(p*2.42)*.51+.48*grain(p*7.01);
    float pool=(1.-smoothstep(-472.8,-469.,p.x+falloff));
    float projected=near_street*(.63+.28*apron)*(.49*shadowline+.44+.15*pool);
    float stain=near_street*pool*(.15+.23*smoothstep(.42,.67,dapple));
    ALBEDO*=vec3(1.,.964,.916)*(.964-.198*projected-.09*stain);
    ALBEDO+=vec3(.022,.019,.042)*projected;
    ROUGHNESS=.965;
}
