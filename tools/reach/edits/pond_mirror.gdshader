shader_type spatial;
render_mode blend_mix, unshaded, cull_disabled, depth_draw_never;
// The opaque bed and stones do the refraction-free shallow-water work.
// No depth/screen texture, vertex motion, normal map, or reflection viewport.
uniform int cape_time=0;
varying vec2 still_xz;
varying vec3 eye_local;
varying float depth_mark;
void vertex() {
    still_xz=VERTEX.xz;
    vec3 view_ray=CAMERA_POSITION_WORLD-(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    eye_local=transpose(mat3(MODEL_MATRIX))*view_ray;
    depth_mark=UV.x;
}
float pl_seed(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.1612,.1374,.1797));
    q+=dot(q,q.zxy+27.36);
    return fract((q.z+q.x)*q.y);
}
float pl_wash(vec2 p) {
    vec2 c=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(pl_seed(c),pl_seed(c+vec2(1.,0.)),f.x),
               mix(pl_seed(c+vec2(0.,1.)),pl_seed(c+vec2(1.)),f.x),f.y);
}
void fragment() {
    vec2 p=still_xz;
    vec3 look=normalize(eye_local);
    float grazing=1.-abs(look.y);
    float motion=1.-smoothstep(13.,38.,length(eye_local));
    float time_p=TIME*.64;
    float bow=sin(p.y*6.83-1.93*p.x+.89*time_p);
    float stem=sin(p.x*4.17+3.37*p.y+1.17*bow-.84*time_p);
    float w0=sin(p.y*22.6+2.4*p.x+2.07*bow+.81*stem+1.39*time_p);
    float w1=sin(8.7*p.x-14.9*p.y+1.79*stem-.98*time_p);
    float w2=sin(33.1*p.y+9.2*p.x-1.7*bow+1.17*time_p);
    vec2 tremble=vec2(w0+.53*stem,w1+.46*w2)*(.043+.041*grazing)*motion;
    vec2 image_p=p-look.xz*(3.84/max(.33,abs(look.y)))+tremble;
    float cover=pl_wash(image_p*vec2(.48,.47));
    float glade=pl_wash(image_p*vec2(1.77,1.83)+.35*cover);
    float gaps=smoothstep(.44,.74,.64*cover+.36*glade+.073*w0);
    float slit=pl_wash(vec2((image_p.x+.29*image_p.y)*1.06,.11*image_p.y));
    float trunks=1.-smoothstep(.146,.253,slit+.039*w0);
    vec3 trees=mix(vec3(.032,.152,.138),vec3(.213,.414,.247),glade);
    trees=mix(trees,vec3(.033,.088,.064),.86*trunks);
    vec3 sky=mix(trees,vec3(.696,.916,.948),gaps*(1.-trunks));
    // Keep the one known shore tree in the right place in the reflection.
    // The eye ray reflected across a level plane grazes the actual trunk,
    // rather than adding a screen-fixed dark stripe.
    vec2 root=vec2(.48,-8.36);
    vec2 flat_ray=-look.xz;
    float hit=dot(root-p,flat_ray)/max(.001,dot(flat_ray,flat_ray));
    float ht=hit*abs(look.y);
    vec2 limb=vec2(.075,.03)*ht;
    vec2 delta=p+hit*flat_ray-root-limb+tremble*(.75+.35*max(ht,0.));
    float trunk=(1.-smoothstep(.215,.53,length(delta)))*smoothstep(.0,.46,ht)*(1.-smoothstep(3.0,5.2,ht));
    float crown_t=6.08/max(.19,abs(look.y));
    vec2 crown_xy=p+crown_t*flat_ray-root-vec2(.15,.44)+tremble*3.1;
    float crown=1.-smoothstep(3.39,5.34,length(crown_xy)+.95*(glade-.5));
    sky=mix(sky,vec3(.019,.112,.055)+glade*vec3(.08,.121,.018),crown*.83);
    sky=mix(sky,vec3(.241,.239,.151)*(.70+.64*cover),trunk*.87);
    float depth=smoothstep(.024,.924,depth_mark);
    float sun=pl_wash(p*.63+vec2(.71,.62));
    vec3 tint=mix(vec3(.202,.555,.415),vec3(.047,.363,.372),depth);
    tint+=vec3(.019,.088,.054)*sun;
    float sheen=.105+.744*grazing*grazing+.21*trunk;
    vec3 result=mix(tint,sky,sheen);
    float fleck=smoothstep(2.20,2.75,w0+w1+.79*w2)*motion*smoothstep(.23,.69,sun);
    float flicker=smoothstep(1.21,1.82,w0+stem)*motion;
    result+=vec3(.48,.56,.49)*fleck+vec3(.026,.048,.045)*flicker;
    if (cape_time==1) { result=result*vec3(1.12,.76,.67)+vec3(.049,.024,.013); }
    if (cape_time==2) { result*=vec3(.144,.224,.34); }
    // Let reflected highlights trace the small wavelets above the stones.
    float rim=smoothstep(1.28,1.76,w1+w2*.78+.24*bow);
    float roll=smoothstep(.52,.795,sun+.12*stem);
    float lance=motion*(1.-smoothstep(.023,.11,abs(w0-.74*w1)))*rim;
    float arch=1.-smoothstep(.035,.13,abs(w0+.7*w2));
    float edge=(1.-smoothstep(.41,.71,depth_mark))*smoothstep(.07,.245,depth_mark);
    vec2 lip=p-vec2(1.154,-6.529);
    float orbit=fract(length(lip)*2.04-TIME*.29+.022*w0);
    float sip=(1.-smoothstep(.66,1.17,length(lip)))*smoothstep(.093,.25,length(lip))*(1.-smoothstep(.01,.106,abs(orbit-.52)));
    float sparkle=.136*lance+.142*arch*roll*edge+.23*sip;
    result+=vec3(.71,.85,.93)*sparkle*(cape_time==2 ? .12 : 1.);
    ALBEDO=result;
    ALPHA=smoothstep(.001,.068,depth_mark)*clamp(.340+.294*depth+.436*grazing*grazing+.32*fleck+.236*trunk+.22*sparkle,.24,.89);
}
