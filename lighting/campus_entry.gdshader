shader_type spatial;
render_mode specular_disabled;
// Gate, toe, verge and the residential lane are one indexed surface. The two
// signed distances are in metres, independent of camera and time of day.
varying vec3 p;
varying vec2 field;
varying vec3 tint;
varying vec3 slope;
float hash2(vec2 a){
    vec3 q=fract(a.xyx*vec3(.1231,.1172,.1428));
    q+=dot(q,q.yzx+33.17);
    return fract((q.x+q.y)*q.z);
}
float wash(vec2 a){
    vec2 i=floor(a),f=fract(a);
    f=f*f*(3.-2.*f);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),f.x),f.y);
}
void vertex(){
    p=VERTEX;
    field=UV;
    tint=COLOR.rgb;
    slope=NORMAL;
}
void fragment(){
    vec2 g=p.xz;
    float nearzone=1.-smoothstep(23.,80.,length(VERTEX));
    float fine=1.-smoothstep(9.,31.,length(VERTEX));
    float daylight=wash(g*.41)-.50;
    float grain=wash(g*4.24)-.50;
    float fleck=(wash(g*18.61)-.5)*nearzone;
    float grit=(wash(g*64.8)-.5)*fine;
    float cut=field.x;
    float toe=field.y;
    float hardwidth=clamp(fwidth(cut),.004,.188);
    float edge=cut+grain*.023+fleck*.013;
    vec3 grassy=(tint*vec3(1.08,1.04,.96)+vec3(.058,.079,.056))*
        (1.+daylight*.45+grain*.265+fleck*.37+grit*.295);
    vec3 normal0=normalize(slope);
    float rock=1.-smoothstep(.49,.758,normal0.y);
    if (rock>.001) {
        // Sloped and vertical faces use a separate, undistorted projection.
        vec2 face=vec2(abs(normal0.z)>.6?p.x:p.z,p.y);
        float stain=wash(face*vec2(1.35,.068))-.5;
        vec2 grid=face*vec2(1.25,2.41)+.024*grain;
        grid.x+=.5*mod(floor(grid.y),2.);
        vec2 q=fract(grid);
        vec2 edge0=min(q,1.-q);
        float joint=1.-smoothstep(.018,.053,min(edge0.x*1.90,edge0.y));
        float moss=smoothstep(.04,.31,.58*stain+grain+daylight*.86);
        vec3 block=mix(vec3(.243,.222,.191),vec3(.417,.401,.374),hash2(floor(grid)))+
                    .115*stain+.096*grain+.087*fleck+.061*grit;
        block=mix(block,vec3(.182,.179,.153),joint*.84);
        block=mix(block,vec3(.111,.19,.080)+.053*stain,moss*.59);
        grassy=mix(grassy,block,rock);
    }
    vec3 stone=vec3(.512,.488,.458)+vec3(.089*daylight+.044*grain+.064*fleck+.069*grit);
    float dust=1.-smoothstep(-.07,.48,edge);
    stone+=dust*vec3(.025,.020,.008);
    // Small flush, mortared rain channel at the outboard shoulder; no painted
    // white road lines, no second set of asphalt faces or raised collider.
    float footwidth=clamp(fwidth(toe),.005,.129);
    float channel=1.-smoothstep(.135-footwidth,.135+footwidth,abs(toe-.155));
    float gutter=1.-smoothstep(.060-footwidth,.060+footwidth,abs(toe-.175));
    float wet=1.-smoothstep(-.024,.786,toe);
    float axis=-p.x+p.z;
    float slot=1.-smoothstep(.008,.024+fwidth(axis),abs(fract(axis*.797)-.5));
    stone=mix(stone,vec3(.550,.525,.486)+grain*.052+grit*.037,channel*.81);
    stone-=gutter*vec3(.032,.033,.028);
    stone-=vec3(.042,.038,.034)*slot*channel*fine;
    stone*=1.-.074*wet;
    // A flush, sun-faded outer shoulder turns with the lane. Gentle
    // weathering makes the length and direction readable from the sill.
    float entry=smoothstep(20.2,22.1,p.z)*(1.-smoothstep(33.1,34.5,p.z))
        *smoothstep(-18.5,-15.7,p.x)*(1.-smoothstep(-5.2,-3.8,p.x));
    float bank=entry*smoothstep(.47,1.25,toe);
    float wear=(1.-smoothstep(.19,.59,abs(cut-.15)));
    float bead=(1.-smoothstep(.019,.036+hardwidth,abs(cut-.162)));
    float shoulder=(1.-smoothstep(.06,.20,abs(cut-.072)));
    stone=mix(stone,vec3(.445,.421,.385)+grain*.031,bank*wear*.50);
    stone+=vec3(.042,.037,.026)*bank*shoulder;
    stone-=vec3(.057,.051,.045)*bank*bead;
    vec3 soil=mix(grassy,vec3(.263,.254,.175)+.13*grain+.094*fleck,
        smoothstep(-.15,.03,edge)*.73);
    ALBEDO=clamp(mix(soil,stone,smoothstep(-hardwidth,hardwidth,edge)),vec3(.018),vec3(.84));
    ROUGHNESS=.983;
}

