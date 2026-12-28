shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
// 0 shore ledges, 1 small slate, 2 understory, 3 root and bark, 4 canopy.
uniform int finish=0;
varying vec3 pond_p;
varying vec3 pond_rgb;
varying vec3 pond_n;
void vertex() {
    pond_p=VERTEX;
    pond_rgb=COLOR.rgb;
    pond_n=NORMAL;
}
float pd_hash(vec2 p) {
    vec3 a=fract(p.xyx*vec3(.1213,.1271,.1479));
    a+=dot(a,a.zxy+28.08);
    return fract((a.x+a.z)*a.y);
}
float pd_wash(vec2 p) {
    vec2 c=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(pd_hash(c),pd_hash(c+vec2(1.,0.)),f.x),
               mix(pd_hash(c+vec2(0.,1.)),pd_hash(c+vec2(1.)),f.x),f.y);
}
void fragment() {
    if (!FRONT_FACING) { NORMAL=-NORMAL; }
    vec3 p=pond_p;
    float n=normalize(pond_n).y;
    float close_up=1.-smoothstep(9.,32.,length(VERTEX));
    vec3 c=pond_rgb;
    vec2 q=p.xz+p.y*vec2(.43,-.32);
    float pn_patch=pd_wash(q*1.37);
    float brush=pd_wash(q*4.15+pn_patch*.83);
    float dap=smoothstep(.338,.624,pn_patch*.65+.35*brush);
    vec3 bounce=vec3(.041,.045,.033);
    if (finish==0 || finish==1) {
        vec2 tilt=p.xz+vec2(.43,-1.72)*p.y;
        float coarse=pd_wash(tilt*3.9);
        float fleck=pd_wash(tilt*17.3+.83*coarse);
        float grit=.5;
        if (close_up>.05) { grit+=close_up*(pd_wash(tilt*67.1+vec2(fleck,coarse))-.5); }
        float moss=smoothstep(.55,.751,.52*coarse+.38*fleck+.28*(grit-.50)+.08*max(n,0.));
        float wetline=1.-smoothstep(.031,.211,p.y+.163*(coarse-.5)+.062*(fleck-.5));
        float under=1.-smoothstep(-.18,.021,p.y);
        c*=.845+.211*coarse+.167*(fleck-.5)+.176*(grit-.5);
        if (finish==0) {
            float seam=p.y*6.91-.49*p.x+.79*p.z+coarse*.61+.121*fleck;
            float cut=1.-smoothstep(.012,.078,abs(fract(seam)-.5));
            c*=1.-.56*cut*smoothstep(.27,.66,brush);
            float mineral=pd_wash(tilt*6.98+vec2(.34*fleck,.15*coarse));
            float streak=p.x-p.z*.61-p.y*.39+.143*mineral+.068*fleck;
            float rift=1.-smoothstep(.004,.038,abs(fract(streak)-.5));
            c*=1.-.63*rift*smoothstep(.242,.674,coarse);
            float flake=smoothstep(.38,.58,.45*mineral+.45*pn_patch+.1*grit);
            c*=.70+.31*flake;
            float broad_moss=smoothstep(.46,.725,.46*coarse+.37*mineral+.17*fleck+.134*wetline);
            c=mix(c,vec3(.102,.154,.050),broad_moss*(.81*wetline+.14));
            c=mix(c,vec3(.199,.283,.095),.67*moss);
            c+=vec3(.14,.131,.104)*smoothstep(.71,.92,grit)*(.42+.55*fleck);
        }
        c=mix(c,c*vec3(.441,.666,.427),wetline*.90);
        c=mix(c,vec3(.014,.060,.047)+c*vec3(.61,.801,.729),under*.85);
        if (finish==1) {
            c*=.69+brush*.27+fleck*.29+.42*max(n,0.);
            c+=vec3(.055,.072,.050)*grit*max(n,0.)*under;
        }
        c*=.76+.32*dap;
        bounce=vec3(.051,.081,.078);
    } else if (finish==3) {
        // Light, divided bark on the face toward the water, cooler root runs.
        vec2 shaft=p.xz+vec2(-.074,.052)*p.y;
        vec2 surface=shaft+vec2(.071,.128)*sin(.75*p.y+shaft.y);
        float long_stain=pd_wash(surface*5.56+p.y*.44);
        float scar=pd_wash(surface*vec2(19.7,24.3)+long_stain+.47*p.y);
        float bark=pd_wash(surface*vec2(46.1,39.6)+2.16*scar+1.85*p.y);
        float lichen=pd_wash(q*12.7+vec2(scar*.71,brush));
        float shade=long_stain*.32+scar*.28+brush*.19+.21*bark;
        c*=mix(vec3(.61,.67,.67),vec3(1.34,1.41,1.42),smoothstep(.28,.70,shade));
        float split=smoothstep(.72,.843,scar+.104*(brush-.5));
        c*=1.-.41*split;
        c*=.69+.47*bark+.21*lichen;
        float peel=smoothstep(.701,.792,scar*.54+bark*.46);
        c+=vec3(.096,.091,.062)*peel;
        c=mix(c,vec3(.268,.324,.189),smoothstep(.649,.783,lichen*.57+.43*long_stain)*.63);
        c=mix(c,vec3(.079,.173,.058),.68*(1.-smoothstep(.15,.71,p.y))*smoothstep(.3,.77,lichen));
        c*=.81+.346*dap;
        bounce=vec3(.079,.081,.067);
    } else {
        float fin=pd_wash(q*vec2(13.1,18.9)+vec2(brush,pn_patch)*1.7);
        float sun=smoothstep(.474,.681,fin*.36+brush*.45+.19*dap);
        c*=mix(vec3(.65,.80,.87),vec3(1.21,1.16,.85),dap*.65+.35*sun);
        if (finish==4) {
            float split_edge=pd_wash(vec2(p.x+.39*p.z,p.y+.62*p.z)*11.7+.97*brush);
            float tips=smoothstep(.519,.683,fin*.33+split_edge*.42+brush*.25+.071*n);
            c*=.584+.25*split_edge+.21*fin;
            c=mix(c,vec3(.187,.353,.063),.62*tips);
        }
        c+=vec3(.038,.053,.014)*sun;
        // A low, colored bounce keeps the thin, two-sided blades soft.
        bounce=vec3(.115,.162,.117);
    }
    ALBEDO=clamp(c,vec3(.004),vec3(.823));
    EMISSION=ALBEDO*bounce;
    SPECULAR=0.;
    ROUGHNESS=.988;
}
