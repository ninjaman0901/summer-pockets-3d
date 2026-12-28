shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
// Footfall and rock exposures are authored on the physics terrain. World-fixed
// grain softens their margins; no cutout lane, decals or lifted side plates.
varying vec3 ground;
varying vec3 layer;
float hash21(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.1378,.1671));
    q+=dot(q,q.yzx+15.97);
    return fract((q.x+q.y)*q.z);
}
float wash(vec2 p){
    vec2 i=floor(p), f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash21(i),hash21(i+vec2(1.,0.)),f.x),
               mix(hash21(i+vec2(0.,1.)),hash21(i+vec2(1.)),f.x),f.y);
}
void vertex(){
    ground=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    layer=COLOR.rgb;
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    vec2 l=ground.xz+ground.y*vec2(.339,.714);
    float near_field=1.-smoothstep(8.,45.,length(VERTEX));
    float sweep=wash(l*.15);
    float moss=wash(l*.431+vec2(2.3,3.7));
    float bits=wash(l*1.796);
    float grain=wash(l*5.71);
    float finely=.5;
    if(near_field>.02) finely=mix(.5,.6*wash(l*19.2)+.4*wash(l*35.9),near_field);
    float stain=.39*sweep+.27*moss+.18*bits+.16*grain;
    vec3 leaves=mix(vec3(.093,.217,.084),vec3(.285,.443,.117),smoothstep(.20,.88,stain+.21*(layer.b-.5)));
    vec2 slanted=vec2(ground.x+.64*ground.z+.24*ground.y,ground.y+.13*ground.x-.068*ground.z);
    float fracture=wash(slanted*vec2(.67,2.49));
    float line=smoothstep(.00,.095,abs(fracture-.43+.19*bits));
    float exposure=smoothstep(.06,.93,layer.g+.86*(moss-.5)+.39*(bits-.5));
    vec3 mineral=mix(vec3(.193,.211,.167),vec3(.452,.431,.332),stain+.24*(fracture-.5))*(.82+.18*line);
    float pockets=smoothstep(.42,.72,.49*moss+.19*grain+.19*bits+.13*sweep+.08*fracture);
    vec3 ledges=mix(mineral,leaves*(.85+.34*bits),pockets*.79);
    vec3 sward=mix(leaves,ledges,exposure*(.78+.21*grain));
    float edge=layer.r+.26*(bits-.54)+.23*(grain-.48)+.15*(finely-.47);
    float foot=smoothstep(.12,.67,edge);
    vec3 earth=mix(vec3(.321,.234,.131),vec3(.584,.475,.303),smoothstep(.18,.83,stain+.036*finely));
    vec3 result=mix(sward,earth,foot)+(.072*(grain-.5)+.104*(finely-.5));
    result+=vec3(.098,.085,.063)*foot*smoothstep(.77,.92,finely);
    ALBEDO=max(result,vec3(.018));
    ROUGHNESS=.98;
    EMISSION=ALBEDO*.087;
}
