shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
#include "res://lighting/summer_ground.gdshaderinc"
// Gate, toe, verge and the residential lane are one indexed surface. The two
// signed distances are in metres, independent of camera and time of day.
varying vec3 p;
varying vec2 field;
varying vec3 land_world;
varying vec3 slope;
varying vec3 east_relief;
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
    east_relief=COLOR.rgb;
    land_world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    slope=normalize(MODEL_NORMAL_MATRIX*NORMAL);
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
    if(!FRONT_FACING) NORMAL=-NORMAL;
    float exposure=0.;
    vec3 grassy=school_earth(land_world,slope,exposure);
    // Single bank below the lower pool homes. Encoded from this terrain's
    // measured elevation relief; earlier terrain has blue below .10.
    float east_weight=smoothstep(.115,.795,east_relief.b);
    if(east_weight>.001){
        vec3 en=normalize(slope);
        float lip=clamp((east_relief.r-.50)*2.,-1.,1.);
        float spur=clamp((east_relief.g-.50)*2.,-1.,1.);
        vec2 escarp=vec2(dot(land_world.xz,vec2(.922,.387)),land_world.y);
        float fold=wash(escarp*vec2(.46,.69)+vec2(1.31,3.72))-.5;
        float gritbank=wash(escarp*vec2(2.05,2.82)+fold*.68)-.5;
        float wetbank=1.-smoothstep(4.43,6.37+.74*fold,land_world.y);
        float lightface=smoothstep(.135,.635,en.y+.11*fold+.04*gritbank);
        float hollow=smoothstep(.036,.657,-.68*lip-.38*spur+.25*fold);
        float growth=smoothstep(.208,.636,.63*lightface+.37*wetbank+.32*hollow+.46*fold+.165*gritbank);
        vec3 lichen=mix(vec3(.082,.192,.088),vec3(.260,.379,.131),clamp(.33+.46*lightface+.26*fold+.21*gritbank,.0,1.));
        vec3 mineral=mix(vec3(.185,.214,.188),vec3(.494,.434,.328),clamp(.54+.23*lip+.37*spur+.28*fold,.0,1.));
        // Align broken strata to the exposed, very confined road-cut.
        // The screen-facing facets get cool grain; the sunward ledges
        // keep the warmth of the terraces. No painted brickwork or deck.
        vec2 cross_rock=vec2(dot(land_world.xz,vec2(.713,-.717)),land_world.y);
        float rock_fade=1.-smoothstep(.44,.80,en.y);
        float outcrop=wash(escarp*vec2(.156,.32)+vec2(.141,.29))-.5;
        float patina=wash(cross_rock*vec2(.33,.49)+fold*.22)-.5;
        float bed=escarp.y-.217*escarp.x+.18*cross_rock.x+.695*outcrop+.061*patina;
        vec2 strata=vec2(escarp.x*.56+1.18*patina,bed*1.638-.13*fold);
        float ledge_base=wash(strata);
        float stone_grain=wash(strata*vec2(3.71,3.91)+outcrop*.417)-.5;
        float exposed=1.-smoothstep(.093,.326,ledge_base+.081*stone_grain+.035*fold);
        float shard=wash(cross_rock*vec2(1.08,.258)+.096*gritbank+.062*fold);
        float bright=smoothstep(.56,.737,shard+.173*gritbank+.226*outcrop);
        float color_band=.68*(ledge_base-.5)+.43*patina+.36*fold+.37*stone_grain;
        vec3 rock_wash=mix(vec3(.267,.281,.265),vec3(.435,.411,.359),smoothstep(-.39,.625,color_band+.264*lip));
        rock_wash=mix(rock_wash,vec3(.574,.488,.36),.18*bright);
        rock_wash*=1.-.23*exposed;
        mineral=mix(mineral,rock_wash,.796*rock_fade);
        vec3 ledge=mix(grassy,mineral,.765*(1.-.65*lightface));
        ledge=mix(ledge,lichen,.575*growth);
        ledge*=clamp(1.01+.119*lip+.106*spur+.12*fold+.087*gritbank-.14*hollow-.067*wetbank,.738,1.247);
        grassy=mix(grassy,ledge,east_weight);
    }
    // J. Work in world space on the exposed residential cuts: moss on the
    // shoulders, warm seams in the actual earth, never a blanket brick mask.
    vec2 dp=abs(land_world.xz-vec2(-270.,-195.));
    float bank_face=(1.-smoothstep(23.,30.,dp.x))*(1.-smoothstep(13.,17.5,dp.y));
    float steep_wall=bank_face*(1.-smoothstep(.36,.803,slope.y));
    if(steep_wall>.002){
        vec3 nn=normalize(slope);
        vec2 axis0=land_world.xy+vec2(1.17,.5)*land_world.z;
        vec2 axis1=land_world.zy+vec2(.43,.31)*land_world.x;
        float h=land_world.y;
        float meander=wash(axis0*.79)+.8*wash(axis1*.67);
        float ridge=wash(vec2((land_world.x+land_world.z*.48)*.83,2.8*h+.74*meander));
        float mottling=wash(axis0*2.78+axis1*.95+.24*ridge);
        float sharp=wash(axis1*16.-axis0*8.03)+.54*wash(axis0*39.);
        float loam=clamp(.38+ridge*.32+.13*mottling+.12*sharp,0.,1.);
        vec3 stone_mix=mix(vec3(.125,.103,.078),vec3(.467,.429,.344),loam);
        float moss=smoothstep(.73,1.22,meander*.6+(.41*mottling+.15*sharp)+.47*(nn.y-.37));
        vec3 leaf=mix(vec3(.032,.079,.031),vec3(.265,.354,.092),mottling+.09*sharp);
        vec3 raw=mix(stone_mix,leaf,moss*.84);
        raw*=.835+.23*smoothstep(.05,.27,ridge+.10*sharp)+.051*sharp;
        grassy=mix(grassy,raw,.86*steep_wall);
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
    EMISSION=grassy*(.019+.041*exposure+.109*east_weight*(1.-smoothstep(.38,.75,slope.y)))*(1.-smoothstep(-.13,.01,edge));
    // O3. The hand-worn rise beside the old stand shares the original
    // 20 cm sill slope. Keep the real channel and third-lane threshold.
    vec2 porch_zone=abs(land_world.xz+vec2(242.6,199.22));
    if(porch_zone.x<13. && porch_zone.y<4.2 && east_relief.b<.098 && cut<.04){
        float travel=clamp((east_relief.r-.146)/.822,0.,1.);
        float rain=clamp((east_relief.g-.273)/.708,0.,1.);
        float worn=smoothstep(.06,.77,travel+travel*(.29*grain+.18*fleck+.21*daylight));
        vec3 ochre=mix(vec3(.299,.248,.161),vec3(.485,.408,.287),clamp(.43+.51*daylight+.29*travel,0.,1.));
        ochre+=.079*grain+.063*fleck+.077*grit;
        vec3 shoulder_tint_o=mix(grassy,vec3(.241,.291,.125)+.069*grain,.62);
        vec3 earthen_o=mix(shoulder_tint_o,ochre,worn);
        float washline=smoothstep(.18,.86,rain+.20*grain+.16*fleck);
        earthen_o=mix(earthen_o,vec3(.245,.232,.164)+.074*grain+.12*fleck,.58*washline);
        float stain_o=smoothstep(.021,.281,max(travel,rain))*(1.-smoothstep(-.11,.02,cut));
        ALBEDO=mix(ALBEDO,earthen_o,stain_o*.94);
        EMISSION=mix(EMISSION,earthen_o*.019,stain_o);
    }
    ROUGHNESS=.99;
}

