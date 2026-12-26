shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled,shadows_disabled;
uniform int grain_type=0;
uniform float clip_at=1000.;
uniform int cape_time=0;
varying vec3 p;
varying vec3 brush;
varying vec3 n;
float hash2(vec2 a){
    vec3 q=fract(a.xyx*vec3(.1231,.1172,.1428));
    q+=dot(q,q.yzx+33.17);
    return fract((q.x+q.y)*q.z);
}
float ink(vec2 a){
    vec2 i=floor(a), f=fract(a);
    f=f*f*(3.-2.*f);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+vec2(1.,1.)),f.x),f.y);
}
float hollow(vec2 q,vec2 x,vec2 h){
    vec2 d=max(abs(q-x)-h,vec2(0.));
    return exp(-6.2*length(d));
}
void vertex(){
    p=VERTEX;
    vec3 c=COLOR.rgb;
    brush=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666667))-.055,step(vec3(.0031308),c));
    n=NORMAL;
}
void fragment(){
    if(p.y>clip_at)discard;
    vec3 normal=normalize(n);
    float height=p.y-8.03;
    bool floorboard=abs(height)<.027 && abs(normal.y)>.94 && grain_type==0;
    vec2 uv=abs(normal.y)>.48 ? p.xz : vec2(p.y,p.x+p.z);
    float fade=1.-smoothstep(4.,13.,length(VERTEX));
    float plume=ink(uv*vec2(7.9,.63));
    float vein=ink(uv*vec2(53.6,2.87)+plume*.51);
    float pore=ink(uv*vec2(174.2,16.47)+vein*.72);
    float grain=(.57*vein+.24*plume+.19*pore-.5);
    float mottled=ink(p.xz*1.399+p.y*.279)-.5;
    vec3 c=brush;
    float fibre=.152*grain+.022*fade*(pore-.5);
    if(grain_type==1)fibre=.05*grain+.022*(pore-.51);
    if(grain_type==2)fibre=.076*grain+.032*(pore-.5);
    c=max(vec3(.015),c+fibre+vec3(.034,.024,.021)*mottled);
    // Secondary diffuse bounce from the rear pair of windows, then the two
    // sunlit western wells. Low eaves fall off sharply to old umber.
    float x=p.x-4.426;
    float z=min(abs(p.z+9.16),abs(p.z+5.57));
    float bleed=exp(-1.125*z-.283*abs(x-.152)-.538*abs(height-1.96));
    float soft=exp(-.661*z-.535*abs(p.x-12.347)-.433*abs(height-1.58));
    float cap=(1.-smoothstep(2.88,4.56,height));
    float facing=clamp(.41*normal.y-.28*normal.x+.098*normal.z+.62,.119,1.12);
    float wall=min(min(12.26-p.x,p.x-5.06),min(p.z+15.34,-3.34-p.z));
    float occl=mix(.69,1.,smoothstep(.0,1.27,wall))*(.71+.29*cap);
    if(grain_type==3)occl*=.814;
    vec3 glow=vec3(.284,.299,.324)+vec3(.224,.205,.191)*facing;
    glow+=vec3(.353,.324,.275)*bleed+vec3(.222,.247,.311)*soft;
    if(floorboard){
        float shadows=max(hollow(p.xz,vec2(6.15,-7.34),vec2(.784,.652)),hollow(p.xz,vec2(6.11,-11.87),vec2(.54,1.391)));
        shadows=max(shadows,hollow(p.xz,vec2(8.42,-13.596),vec2(1.2,.974)));
        shadows=max(shadows,hollow(p.xz,vec2(10.922,-13.224),vec2(.849,.994)));
        shadows=max(shadows,hollow(p.xz,vec2(10.662,-11.119),vec2(.333,.49)));
        shadows=max(shadows,hollow(p.xz,vec2(6.973,-6.65),vec2(.302,.569)));
        shadows=max(shadows,hollow(p.xz,vec2(10.723,-9.86),vec2(.779,.111)));
        shadows=max(shadows,hollow(p.xz,vec2(8.562,-3.91),vec2(2.43,.45)));
        occl*=1.-.563*shadows;
    }
    if(!floorboard)occl*=mix(.605,1.,smoothstep(.0,.19,height));
    float q=p.z+.185*x;
    float u=min(abs(q+9.16),abs(q+5.57));
    float h=height+.579*x-.72;
    float direct=(1.-smoothstep(.57,1.02,u))*smoothstep(.54,1.36,h)*(1.-smoothstep(2.796,3.261,h));
    float halo=exp(-.708*u*u-.648*(h-2.058)*(h-2.058));
    float slats=1.-.65*(1.-smoothstep(.022,.12,abs(h-2.119)));
    float edge=1.-abs(dot(normalize(NORMAL),normalize(VIEW)));
    vec3 color=c*glow*occl+vec3(.029,.031,.047);
    // Leave the window-side purlin in raking warm light while keeping the
    // far corners muted. Wood must not read as polished yellow plastic.
    float well=exp(-.317*abs(p.z+9.37)-.595*abs(p.x-6.11)-.314*abs(p.y-10.74));
    color+=vec3(.092,.079,.061)*well;
    if(grain_type==2){
        float fold=.41*normal.y-.36*normal.x+.379*normal.z;
        color=color*(.76+.26*fold)+vec3(.026,.027,.037);
    }
    color+=vec3(.051,.041,.036)*pow(edge,4.)*facing;
    if(grain_type==1)color+=vec3(.057,.062,.061)*pow(edge,2.);
    if(cape_time!=2){
        vec3 sun=cape_time==1 ? vec3(1.25,.761,.48):vec3(1.,.912,.727);
        float a=facing*occl;
        color+=sun*(.123+.147*c)*halo*a;
        color+=sun*(.078+.127*c)*direct*slats*a*(.792+.447*vein);
        if(floorboard)color+=sun*.117*pow(1.-abs(dot(normalize(NORMAL),VIEW)),1.159)*halo*(.36+.77*grain)*a;
    }else{
        color*=vec3(.478,.54,.672);
        color+=vec3(.057,.098,.136)*bleed;
    }
    // Light, warm air in the long room. Retain the real surfaces and
    // silhouettes even at the back wall; this is not a screen-space overlay.
    float air=smoothstep(1.3,11.1,length(VERTEX));
    if(cape_time!=2)color=mix(color,vec3(.723,.62,.526),air*.139);
    if(!floorboard)color*=.791+.209*smoothstep(-.59,.612,normal.y+.86*normal.z);
    else color*=.853+.122*halo;
    // Raking light on the aisle rather than emissive bins or luminous wood.
    float sweep=exp(-.458*pow(abs(p.x-8.291),2.)-.17*pow(abs(p.z+10.43),2.));
    float lower=1.-smoothstep(.04,1.27,height);
    float backoff=(1.-smoothstep(.07,1.1,abs(p.x-6.63)))*(1.-smoothstep(.22,1.23,abs(p.z+9.99)));
    color*=1.-.192*lower*backoff;
    if(floorboard && cape_time!=2){
        color+=vec3(.073,.071,.063)*sweep*occl;
    }
    color=mix(color,vec3(dot(color,vec3(.27,.62,.11))),.054);
    ALBEDO=OUTPUT_IS_SRGB ? color : pow(max(color,vec3(.0)),vec3(2.2));
}
