shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Separate limestone mixes for coping, retaining slabs and splash-saturated
// toe. Fixed to the actual stone, not the view. The source boat meshes and
// their openings at the float are not remeshed or retinted.
uniform int layer=0;
uniform int cape_time=0;
varying vec3 p;
varying vec3 n;
float grain(vec2 p0){
    vec3 a=fract(p0.xyx*vec3(.1031,.11369,.13787));
    a+=dot(a,a.yzx+19.917);
    return fract((a.x+a.y)*a.z);
}
float wash(vec2 p0){
    vec2 i=floor(p0),f=fract(p0);f=f*f*(3.-2.*f);
    return mix(mix(grain(i),grain(i+vec2(1.,0.)),f.x),
               mix(grain(i+vec2(0.,1.)),grain(i+1.),f.x),f.y);
}
void vertex(){
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    float cap=abs(n.y);
    vec2 uv=vec2(p.x-.63*p.z,p.y+.29*p.z);
    if(cap>.72) uv=p.xz;
    float near=1.-smoothstep(14.,58.,length(VERTEX));
    float sand=wash(uv*3.1)-.5;
    float aggregate=wash(uv*19.5)-.5;
    float patina=wash(uv*vec2(.757,1.37))-.5;
    float seam=abs(fract((p.x-53.74)/2.52)-.5);
    float join=smoothstep(.49-fwidth(p.x)*.088,.499,seam);
    float damp=1.-smoothstep(.24,.98,p.y+.22*patina+.069*aggregate);
    float drips=wash(uv*vec2(8.52,.78))-.5;
    float tide=1.-smoothstep(.14,.42,p.y+.081*aggregate+.066*sand);
    vec3 base=vec3(.637,.657,.63);
    float m=0.;
    if (layer==1)base=vec3(.788,.795,.749);
    if (layer==2)base=vec3(.568,.582,.567);
    if (layer==3)base=vec3(.613,.629,.599);
    if (layer==4)base=vec3(.705,.716,.705);
    if (layer==0)m=p.y-2.801;
    if (layer==4)m=p.y-4.323;
    float face=1.-smoothstep(.62,.941,cap);
    float bleed=(1.-smoothstep(.033,.596,-m+.036*sand))*(1.-step(.001,m))*face;
    vec3 color=base+(.094*patina+.072*sand+.085*drips+.069*aggregate*near);
    color-=vec3(.094,.082,.07)*join;
    color*=1.-.18*bleed;
    color=mix(color,vec3(.393,.431,.336)+.143*patina+.059*drips,damp*.81);
    color=mix(color,vec3(.231,.318,.286)+.113*patina+.067*sand,tide*.72);
    color=mix(color,vec3(.506,.631,.664),.35*smoothstep(58.,157.,length(VERTEX)));
    ALBEDO=color*.828;
    EMISSION=color*(cape_time==0?(layer==3?.391:.295):(cape_time==1?.196:.056));
    ROUGHNESS=.958;
}
