// Local XZ in metres, Y relative to the still water plane. The parent owns
// the only terrain and its collision. Apply to ALBEDO, after the forest soil.
float pn_seed(vec2 p) {
    vec3 a=fract(p.xyx*vec3(.1261,.1118,.1497));
    a+=dot(a,a.yzx+21.71);
    return fract((a.x+a.z)*a.y);
}
float pn_wash(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(pn_seed(i),pn_seed(i+vec2(1.,0.)),f.x),
               mix(pn_seed(i+vec2(0.,1.)),pn_seed(i+vec2(1.)),f.x),f.y);
}
// A dark seam between pieces of limestone, a pale facet and a shallow wet
// underside. The same floor is visible through water and on the dry bars.
vec3 pn_shingle(vec2 p,float damp,float sun,vec3 earth) {
    vec2 ip=floor(p);
    vec2 fp=fract(p);
    float nearest=5.;
    float tone=.5;
    vec2 rel=vec2(0.);
    for (int iz=-1;iz<=1;iz++) {
        for (int ix=-1;ix<=1;ix++) {
            vec2 k=vec2(float(ix),float(iz));
            float m=pn_seed(ip+k);
            float n=pn_seed(ip+k+vec2(15.15,3.71));
            vec2 q=fp-k-vec2(.12)-vec2(m,n)*.76;
            q.x+=q.y*(n-.5)*.69;
            q*=vec2(.82+.35*m,1.32-.27*n);
            float d=dot(q,q);
            if (d<nearest) {
                nearest=d;
                rel=q;
                tone=fract(n*9.628+m*7.41);
            }
        }
    }
    float size=.209+.267*tone;
    // Rounded fractured facets rather than uniformly round dots.
    vec2 chip_q=abs(rel*vec2(.85+.39*tone,1.26-.36*tone));
    float bevel=max(.76*(chip_q.x+chip_q.y),max(chip_q.x,chip_q.y));
    nearest=mix(nearest,bevel*bevel,.69);
    float rr=sqrt(nearest)/size;
    float chip=1.-smoothstep(.68,1.05,rr);
    float face=clamp(.42+.61*rel.x+.94*rel.y+.25*sun,.01,1.);
    vec3 low=mix(vec3(.156,.132,.088),vec3(.027,.098,.079),damp);
    vec3 high=mix(vec3(.63,.58,.442),vec3(.243,.361,.276),damp);
    vec3 piece=mix(low,high,clamp(.03+.59*tone+.38*face,.02,.98));
    float edge=smoothstep(.13,.28,dot(rel,vec2(.54,.81)))*chip;
    float gap=smoothstep(.54,.92,rr)*(1.-smoothstep(.98,1.64,rr));
    piece=piece*(.75+.43*face)+vec3(.101,.128,.086)*edge;
    return mix(earth*(1.-.39*gap),piece,chip);
}
vec3 pond_bed(vec3 local_p,vec3 soil) {
    vec2 q=local_p.xz;
    float h=local_p.y;
    if (abs(q.x)>10.62 || abs(q.y)>10.62 || abs(h)>.95) { return soil; }
    float radius=length(q);
    float weight=(1.-smoothstep(9.47,10.62,radius))*(1.-smoothstep(.64,.89,abs(h)));
    if (weight<.001) { return soil; }
    float broad=pn_wash(q*.79+vec2(8.12,4.75));
    float shadow=pn_wash(q*1.42+broad*.83);
    float wash=pn_wash(q*3.63+vec2(1.71*broad,.63*shadow));
    float sun=smoothstep(.345,.623,broad*.52+shadow*.29+wash*.19);
    float wet=1.-smoothstep(-.11,.059,h+.016*(wash-.45));
    float deep=1.-smoothstep(-.49,-.043,h);
    vec2 north=(q-vec2(.15,-7.07)+vec2(.32*sin(q.y*1.2),0.))/vec2(1.86,1.9);
    vec2 south=(q-vec2(1.16,7.14)-vec2(.22*cos(q.y*1.8),0.))/vec2(2.30,2.12);
    float access_pad=1.-smoothstep(.30,1.53,min(dot(north,north),dot(south,south))+.28*(wash-.5));
    float lip=1.-smoothstep(.023,.21,h+.078*(shadow-.5)+.042*(wash-.5));
    float bare=max(access_pad,lip);
    vec3 sand=mix(vec3(.287,.251,.154),vec3(.586,.531,.409),.22+.47*sun+.31*wash);
    vec3 wetgrit=mix(vec3(.114,.176,.127),vec3(.015,.068,.056),deep);
    vec3 base=mix(sand,wetgrit,wet)*(.83+.28*shadow+.16*(wash-.5));
    // Fine grains and stone markings fade as their footprint becomes subpixel.
    vec2 warped=mat2(vec2(.859,-.513),vec2(.513,.859))*q;
    vec2 tile=warped*vec2(7.47,8.39)+vec2(wash,shadow)*1.59+vec2(broad,sun)*.59;
    float fw=length(fwidth(tile));
    float detail=1.-smoothstep(.44,1.47,fw);
    if (detail>.001 && bare>.005) {
        vec3 chip=pn_shingle(tile,wet,sun,base);
        float washout=.12+.76*wet+.29*(1.-access_pad)+.47*(shadow-.5)-.57*deep*(1.-.73*sun);
        base=mix(base,chip,detail*clamp(washout,.062,.946));
        float grit=pn_wash(tile*3.38+.45*wash)-.5;
        base+=vec3(.137,.141,.111)*grit*detail;
    }
    vec3 moss=mix(vec3(.087,.216,.078),vec3(.265,.414,.111),.36*shadow+.64*sun);
    vec3 pn_patch=mix(mix(soil,moss,.38+.19*wash),base,bare);
    pn_patch*=mix(vec3(.68,.79,.81),vec3(1.09,1.11,.99),sun);
    // The far tree foot, dry shadow around the stones and a glancing
    // reflection of the canopy on the shallow bed.
    vec2 trunk_xy=(q-vec2(.48,-8.36))*vec2(.60,.77);
    float trunk_contact=1.-smoothstep(.14,1.42,dot(trunk_xy,trunk_xy)+.32*(wash-.5));
    vec2 shelf_l=(q-vec2(-3.22,-6.45))*vec2(.56,1.31);
    vec2 shelf_r=(q-vec2(3.43,-5.86))*vec2(.64,1.27);
    float shelf_shadow=1.-smoothstep(.38,1.71,min(dot(shelf_l,shelf_l),dot(shelf_r,shelf_r))+.17*(wash-.5));
    pn_patch=mix(pn_patch,pn_patch*vec3(.39,.48,.33),.76*max(trunk_contact,shelf_shadow));
    float silt=smoothstep(.53,.78,.33*wash+.67*shadow);
    pn_patch=mix(pn_patch,pn_patch*vec3(.63,.74,.70),silt*deep*.48);
    return mix(soil,clamp(pn_patch,vec3(.007),vec3(.84)),weight);
}
