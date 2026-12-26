shader_type spatial;
render_mode specular_disabled, cull_disabled;
uniform bool fringe = false;
varying vec2 land;
varying vec3 tint;
float pick(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.1147,.1326,.3013));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
}
float wash(vec2 p) {
    vec2 g=floor(p), a=fract(p);
    vec2 m=a*a*(3.-2.*a);
    return mix(mix(pick(g),pick(g+vec2(1.,0.)),m.x),
               mix(pick(g+vec2(0.,1.)),pick(g+vec2(1.)),m.x),m.y);
}
void vertex() {
    land=VERTEX.xz+VERTEX.y*vec2(.14,.33);
    tint=COLOR.rgb;
}
void fragment() {
    if (fringe) {
        // Curved silhouette, broad sky-facing normal for paper-thin grass.
        // Retain true cast shadows from neighbouring canopies.
        vec3 up = (VIEW_MATRIX * vec4(0.,1.,0.,0.)).xyz;
        NORMAL=normalize(1.6*up+NORMAL*.44);
        ALBEDO=min(vec3(.9),tint*vec3(1.69,1.55,1.08)+vec3(.025,.043,.006));
    } else {
    float distance_m=length(VERTEX);
    float mid=1.-smoothstep(10.,49.,distance_m);
    float closeup=1.-smoothstep(3.,18.,distance_m);
    float stain=wash(land*2.7);
    float grain=.5;
    float fleck=.5;
    if (mid>.001) {
        grain+=mid*(wash(land*vec2(12.2,15.3))-.5);
        if (closeup>.001) {
            fleck+=closeup*(wash(land*vec2(40.1,46.1))-.5);
        }
    }
    float dust=smoothstep(.37,.49,.56*stain+.32*grain+.12*fleck);
    vec3 hue=mix(vec3(.855,.879,.917),vec3(1.037,1.038,1.022),dust);
    float soil=smoothstep(-.047,.042,tint.r-tint.g);
    float grit=grain*.48+fleck*.52;
    ALBEDO=tint*hue*(.913+.20*grit)+vec3(.052,.049,.044)*smoothstep(.686,.836,grit)*soil;
    }
    ROUGHNESS=1.;
}
