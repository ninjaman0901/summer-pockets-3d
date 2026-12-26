shader_type spatial;
render_mode specular_disabled,cull_disabled;
varying vec3 plant;
varying vec3 tone;
varying float sky;
float hash2(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.121,.131,.164));
    q+=dot(q,q.yzx+19.3);
    return fract((q.x+q.y)*q.z);
}
float field(vec2 p) {
    vec2 i=floor(p),u=fract(p);
    u=u*u*(3.-2.*u);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),u.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),u.x),u.y);
}
void vertex() {
    plant=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    sky=clamp(NORMAL.y*.52+.49,0.,1.);
    tone=COLOR.rgb;
    NORMAL=normalize(NORMAL+vec3(.0,.47,.0));
}
void fragment() {
    vec2 p=plant.xz+plant.y*vec2(-.57,.91);
    float cluster=field(p*1.99);
    float shade=smoothstep(.18,.74,cluster+.17*sky);
    float d=1.-smoothstep(14.,57.,length(VERTEX));
    float leaf=0.;
    if(d>.025) {
        leaf=d*(smoothstep(.28,.79,field(p*10.72)*.76+field(p*24.87)*.24)-.5);
    }
    vec3 color=mix(vec3(.71,.82,.88),vec3(1.25,1.2,1.02),shade);
    ALBEDO=tone*color*(.944+.37*leaf)+vec3(.022,.039,.019);
    ROUGHNESS=.99;
}
