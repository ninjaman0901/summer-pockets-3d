shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_schlick_ggx;
// One approach opens out into a trampled forecourt. Opposite the panelled
// service gate, separate worn silt surrounds the grate. No new street.
varying vec2 p;
float seed(vec2 u){
    vec3 k=fract(u.xyx*vec3(.1431,.1539,.0963));
    k+=dot(k,k.zxy+23.7);
    return fract((k.x+k.z)*k.y);
}
float brush(vec2 u){
    vec2 m=floor(u);
    vec2 s=fract(u);s=s*s*(3.-2.*s);
    return mix(mix(seed(m),seed(m+vec2(1.,.0)),s.x),mix(seed(m+vec2(.0,1.)),seed(m+vec2(1.,1.)),s.x),s.y)-.5;
}
float capsule(vec2 q,vec2 a,vec2 b){
    vec2 v=b-a;
    return length(q-a-v*clamp(dot(q-a,v)/dot(v,v),0.,1.));
}
void vertex(){p=VERTEX.xz;}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    float dist=length(VERTEX);
    float variation=brush(p*.73);
    float clumps=brush(p*2.71);
    float pebble=brush(p*11.);
    float near=1.-smoothstep(7.,27.,dist);
    float hair=near*brush(p*57.);
    float detail=.37*variation+.163*clumps+.103*pebble;
    float g=length((p-vec2(4.23,4.64))*vec2(.332,.211));
    float silt=1.-smoothstep(.795,1.225,g+detail*.72);
    float march=min(capsule(p,vec2(9.78,-4.64),vec2(7.59,-.95)),capsule(p,vec2(7.59,-.95),vec2(5.34,3.8)));
    march=min(march,capsule(p,vec2(9.61,-4.47),vec2(11.37,-5.75)));
    silt=max(silt,1.-smoothstep(.60,1.27,march+detail));
    silt=max(silt,1.-smoothstep(.89,1.33,capsule(p,vec2(1.93,5.7),vec2(4.55,5.64))+.5*detail));
    silt*=smoothstep(.26,1.14,p.x);
    float drive=abs(p.y-14.468+.06*(p.x-5.6)+detail);
    float service=(1.-smoothstep(.96,1.83,drive))*smoothstep(3.73,4.26,p.x);
    float threshold=(1.-smoothstep(1.91,2.17,abs(p.y-14.468)))*smoothstep(4.06,4.22,p.x)*(1.-smoothstep(7.1,7.81,p.x));
    float sun=smoothstep(-4.71,2.27,p.y);
    vec3 earth=mix(vec3(.422,.373,.276),vec3(.626,.538,.384),sun);
    earth+=variation*.071+clumps*.042+pebble*.035+hair*.055;
    vec3 service_earth=mix(vec3(.406,.363,.261),vec3(.426,.423,.383),threshold);
    service_earth+=variation*.052+clumps*.062+pebble*.044+hair*.047;
    vec3 green=COLOR.rgb;
    float root=min(length(p-vec2(1.,13.)),min(length(p-vec2(-3.,-3.)),length(p-vec2(-9.,-5.))));
    float shade=(1.-smoothstep(.0,4.4,root));
    green=mix(green,green*vec3(.59,.625,.568)+vec3(.022,.016,.014),shade);
    green*=1.-.132*(1.-smoothstep(.01,1.32,p.x));
    vec3 turf=mix(green,vec3(.323,.358,.142)+.048*clumps,silt*(1.-silt)*1.22);
    ALBEDO=mix(mix(turf,earth,silt),service_earth,max(service,threshold*.89));
    ROUGHNESS=.95;
    SPECULAR=.5;
}
