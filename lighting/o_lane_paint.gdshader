shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Local pigment response: the survey GLBs store LINEAR, not display-referred,
// vertex colors. Compatibility renders spatial fragment light in sRGB.
uniform int finish=0; // 1 roof, 2 stone, 3 galvanized, 4 window, 5 tide, 6 zinc/wood
uniform int cape_time=0;
varying vec3 p;
varying vec3 n;
varying vec3 paint;
float hash2(vec2 a) {
    vec3 q=fract(a.xyx*vec3(.1231,.1172,.1428));
    q+=dot(q,q.yzx+33.17);
    return fract((q.x+q.y)*q.z);
}
float wash(vec2 a) {
    vec2 i=floor(a),f=fract(a);
    f=f*f*(3.-2.*f);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),f.x),f.y);
}
// O: only the moved group uses this inverse chart. Direction has no offset.
vec3 o_direction(vec3 w) {
    return vec3(dot(w.xz,vec2(-0.650053643,0.759888321)),w.y,dot(w.xz,vec2(-0.759888321,-0.650053643)));
}
vec3 o_legacy(vec3 position) {
    return o_direction(position-vec3(105.700000000,0.,58.400000000))+vec3(-674.733000000,0.,-242.862000000);
}
void vertex(){
    p=o_legacy((MODEL_MATRIX*vec4(VERTEX,1.)).xyz);
    n=normalize(o_direction(MODEL_NORMAL_MATRIX*NORMAL));
    vec3 c=COLOR.rgb;
    paint=mix(c*12.92,1.055*pow(max(c,vec3(.0)),vec3(.41666667))-.055,step(vec3(.0031308),c));
}
void fragment(){
    vec3 c=paint;
    float d=length(VERTEX);
    vec2 uv=abs(n.y)>.6?p.xz:vec2(p.x+p.z,p.y);
    float grit=wash(uv*3.71)-.5;
    float cloud=wash(uv*.621)-.5;
    float sheet=wash(uv*vec2(1.72,.309))-.5;
    float nearness=1.-smoothstep(7.,36.,d);
    float stone=grit*.035+cloud*.041+sheet*.039;
    if(nearness>.01) stone+=nearness*(wash(uv*36.41)-.5)*.044;
    float lum=dot(c,vec3(.3,.54,.16));
    if(finish==3) {
        float rust=smoothstep(.765,.918,wash(uv*vec2(9.6,18.31))*.54+.34*cloud+.282+.184*grit);
        c=mix(c*vec3(.846,.844,.852)+vec3(.005,.008,.01)+stone,vec3(.53,.34,.25),rust*.478);
    } else if(finish==4) {
        float band=smoothstep(.27,.47,wash(vec2(p.x+p.z,p.y*2.3)*.54));
        c=mix(c*.66,vec3(.515,.625,.705),.37*band+.15)+stone*.41;
    } else if(finish==2||finish==5) {
        c=mix(c,vec3(.76,.722,.689),.081)+stone;
        if(finish==5)c+=vec3(.074,.078,.081)+.041*sheet;
    } else if(finish==1 || (abs(n.y)>.52 && abs(c.r-c.b)<.135 && lum<.69)) {
        // Cloud light across a tile plane, retaining highlights on each crest.
        c=mix(c,vec3(.61,.611,.623),.106)*.903+vec3(.031,.026,.025)+stone*.81;
    } else {
        float fibre=wash(uv*vec2(13.,.69))-.5;
        c+=vec3(.018,.011,.006)+stone*.7+.048*fibre*nearness;
    }
    if (finish==0 && p.z< -303. && p.x< -543.) c*=vec3(.976,.943,.914);
    if (finish==7) c=mix(c, vec3(.95,.944,.92),.40);
    if (finish==2 && p.z< -303. && p.x< -543.) c*=.905;
    if (finish==6 || (finish==0 && p.z>-273. && p.z< -270.8 && n.z<-.6)){
        float fleck=smoothstep(.58,.763,grit*.49+cloud*.67+.51+sheet*.27);
        c=mix(c,vec3(.97,.88,.72),fleck*.22);
    }
    float high=smoothstep(.12,.85,n.y);
    vec3 cool=vec3(.051,.054,.078)+high*vec3(.02,.019,.019);
    float mist=.15*smoothstep(13.,86.,d);
    float side=1.;
    // East wall and white stone lintel catch warm reflected sun. Opposite
    // walls sit in the blue shade of the lower eaves.
    if(p.x> -567. && p.x< -558. && p.z> -271.88 && p.z< -255.2){
        float left=smoothstep(-562.0,-560.84,p.x);
        side=.99+.198*left;
        cool+=vec3(.114,.103,.071)*left;
        if(p.x< -562.86 && p.z< -267.02 && p.y<24.31){side*=.418;cool+=vec3(.006,.01,.054);}
    }
    if(finish==7){
        cool+=vec3(.151,.139,.109);
        side*=1.081;
    }
    vec3 base=mix(c*vec3(.993,.962,.938)*side,vec3(.82,.885,.942),mist);
    // Warm afternoon reflected off the pale eastern retaining face, with
    // tidal staining below the cable posts. Only the new turn is affected.
    if(finish==5 && p.x> -510. && p.z < -340.27 && p.y < 1.60 && abs(n.z)>.72){
        float tide=smoothstep(.28,1.4,p.y+.095*grit+.08*cloud);
        float rain=.36*wash(uv*vec2(4.83,.69))+.64*wash(uv*vec2(15.0,1.43));
        float drain=smoothstep(.61,.89,rain);
        base=mix(base,mix(vec3(.705,.663,.488),vec3(.90,.819,.758),tide),.81);
        base+=(rain-.5)*.17+stone*.77;
        base-=vec3(.109,.171,.17)*drain*smoothstep(.45,1.46,p.y);
        cool+=vec3(.052,.042,.029);
    }
    vec3 lift=cool+base*vec3(.083,.059,.033);
    if(cape_time==1)lift*=vec3(.85,.66,.56);
    if(cape_time==2)lift*=vec3(.18,.227,.303);
    ALBEDO=base;
    EMISSION=lift;
    ROUGHNESS=.97;
}
void light(){
    float cosine=max(dot(NORMAL,LIGHT),0.);
    float paint_band=.836*cosine+.164*smoothstep(.047,.49,cosine);
    DIFFUSE_LIGHT+=LIGHT_COLOR*(ATTENUATION*(.694/PI)*paint_band);
}
