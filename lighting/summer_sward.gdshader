shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
// P1 natural walk. All physical surfaces retain their original normals,
// collision, XZ coordinates and corner values. World-fixed dry-brush washes
// are mip-filtered; there is no normal-map grit or screen-space banding.
// Domain 0: original low ground. 1: mixed walk/exposure saddle. 2: wooded
// sites. 3: pre-authored forest trail with colored-in tread (not a decal).
#include "res://lighting/summer_ground.gdshaderinc"
#include "res://lighting/woodlane.gdshaderinc"
#include "res://lighting/rail_glade.gdshaderinc"
#include "res://lighting/south_reach.gdshaderinc"
#include "res://lighting/headland_wear.gdshaderinc"
uniform int domain=0;
uniform sampler2D grove_light : repeat_disable,filter_linear_mipmap;
uniform sampler2D slope_axis:filter_linear_mipmap,repeat_disable;
uniform sampler2D rootfall:filter_linear_mipmap,repeat_disable;
varying vec3 ground;
varying vec3 wall;
varying vec3 layer;
// Kamome's high rail approach passes above the departing footpath. Work on
// its north-facing soil, NOT the separate EarthRock material or walking tread.
// Projection follows the long tangent of the cut instead of flattening Y.
uniform sampler2D fork_ink:filter_linear_mipmap,repeat_enable;
vec4 fork_lip(vec3 v,vec3 n){
    float x=v.x+216.;
    float across=v.z-(130.65+.365*x);
    float drop=21.04+.24*x-v.y;
    float weight=smoothstep(-222.45,-219.90,v.x)*(1.-smoothstep(-211.75,-208.04,v.x));
    weight*=smoothstep(14.,15.48,v.y)*smoothstep(-4.62,-2.24,across)*(1.-smoothstep(1.48,2.75,across));
    weight*=smoothstep(.075,.52,drop)*smoothstep(.05,.137,n.y)*(1.-smoothstep(.559,.723,n.y))*smoothstep(.46,.70,-n.z);
    if(weight<.001) return vec4(0.);
    vec2 xy=vec2(.913*v.x+.408*v.z,v.y-.146*v.x+.063*v.z);
    vec4 wash=texture(brush,xy*vec2(.057,.094));
    vec2 grain=xy+vec2(.37,.48)*(wash.ra-.5);
    vec4 cut=texture(fork_ink,grain*vec2(.132,.193));
    vec4 chip=texture(fork_ink,xy*vec2(.527,.592)+vec2(.31,.64));
    float coarse=(cut.r-.55)*1.08+.36*(chip.r-.53)+.153*(chip.b-.50);
    float damp=smoothstep(3.25,5.31,drop+.44*(wash.a-.5));
    float lip=1.-smoothstep(.23,1.16,drop+.25*(wash.r-.5));
    float gleam=.45+coarse+.52*(wash.r-.48)+.26*(n.y-.28)-.17*damp;
    float overgrowth=.365+.281*(n.y-.31)+.229*smoothstep(-214.5,-210.,v.x)+.26*damp+.49*lip+.78*(wash.a-.50)+.84*(cut.g-.52)+.38*(chip.g-.5)-.38*coarse;
    vec3 rock=mix(vec3(.151,.161,.137),vec3(.529,.480,.352),clamp(gleam,0.,1.));
    vec3 moss=mix(vec3(.082,.163,.073),vec3(.239,.353,.104),clamp(.53+.51*coarse+.49*(wash.g-.5)+.66*(chip.g-.5),0.,1.));
    vec3 colour=mix(rock,moss,smoothstep(.273,.593,overgrowth));
    colour+=vec3(.121,.138,.068)*smoothstep(.64,.92,chip.g+.27*(cut.b-.5))*.57;
    return vec4(colour,.964*weight);
}

void vertex(){
    ground=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    wall=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    layer=COLOR.rgb;
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    float exposure=0.;
    vec3 axis=wall;
    float shade_saddle=(domain==1)?saddle_zone(ground):0.;
    if(shade_saddle>.001){
        axis=soft_bank(slope_axis,ground,wall,shade_saddle);
        NORMAL=normalize(mat3(VIEW_MATRIX)*axis);
    }
    ALBEDO=paint_ground(ground,axis,layer,domain,exposure);
    // Compatibility still adds the indirect sky reflection when
    // specular_disabled is set. Match dielectric F0 on both primitives.
    SPECULAR=.5*(1.-shade_saddle);
    ROUGHNESS=.99;
    EMISSION=ALBEDO*(.019+.041*exposure);
    if(domain==1){

        float hit_root=texture(rootfall,(ground.xz+vec2(824.,388.))/vec2(1024.,800.)).r;
        ALBEDO=soil_root(ALBEDO,shade_saddle,hit_root,length(VERTEX));
    }
    if(domain==2 && ground.z>=48. && ground.z<=148. && ground.x>=-323. && ground.x<=-23.){
        float foot_root=texture(rootfall,(ground.xz+vec2(824.,388.))/vec2(1024.,800.)).r;
        vec4 village=wood_soil(ground,axis,foot_root,length(VERTEX));
        ALBEDO=mix(ALBEDO,village.rgb,village.a);
        SPECULAR*=1.-village.a;
        EMISSION=mix(EMISSION,village.rgb*.017,village.a);
    }
    if(domain==2){
        vec4 rail=rail_earth(ground,axis,length(VERTEX));
        ALBEDO=mix(ALBEDO,rail.rgb,rail.a);
        EMISSION=mix(EMISSION,rail.rgb*.229,rail.a);
        SPECULAR*=1.-rail.a;
        vec3 bed_local=ground-vec3(-212.,0.,146.);
        if(bed_local.x> -222.45 && bed_local.x< -208.04 && bed_local.z>123.5 && bed_local.z<136.6 && bed_local.y>14. && bed_local.y<23. && axis.z< -.37){
            vec4 ledge=fork_lip(bed_local,normalize(axis));
            ALBEDO=mix(ALBEDO,ledge.rgb,ledge.a);
            EMISSION=mix(EMISSION,ledge.rgb*.154,ledge.a);
            SPECULAR*=1.-ledge.a;
        }
    }
    if(domain==3){
        vec4 swale_h=headland_swale(ground,axis,length(VERTEX));
        ALBEDO=mix(ALBEDO,swale_h.rgb,swale_h.a);
        EMISSION=mix(EMISSION,swale_h.rgb*.042,swale_h.a);
        SPECULAR*=1.-swale_h.a;
        vec4 shore_paint= headland_soil(ground,axis,length(VERTEX));
        ALBEDO=mix(ALBEDO,shore_paint.rgb,shore_paint.a);
        EMISSION=mix(EMISSION,.076*shore_paint.rgb,shore_paint.a);
        SPECULAR*=1.-shore_paint.a;
        // Only MountainEarth carries these shoulder coordinates.
        if(ground.x > -160. && ground.x < -36. && ground.z < 139.0 && ground.z>85.){
            vec4 blade=texture(brush,ground.xz*vec2(.187,.263));
            vec4 patch=texture(brush,ground.xz*.032);
            float slate=smoothstep(.09,.86,UV.x+.29*(blade.g-.47));
            float glade=UV.y*(1.-slate);
            vec3 gravel=mix(vec3(.404,.393,.367),vec3(.539,.529,.471),.6*patch.r+.4*blade.g);
            gravel+=(blade.g-.5)*.099+(blade.r-.5)*.046;
            ALBEDO=mix(ALBEDO,gravel,slate);
            vec3 sward=mix(vec3(.229,.389,.106),vec3(.381,.536,.154),smoothstep(.24,.75,patch.r+.30*(blade.r-.5)));
            vec4 ceiling=texture(grove_light,(ground.xz-vec2(-160.,84.))/vec2(128.,64.));
            // Natural, broken exposed seams on the upland foot, not brick or a tiled wall.
            float face=smoothstep(.32,.73,1.-axis.y)*(1.-smoothstep(90.,99.,ground.z));
            vec4 grain=texture(brush,ground.xy*vec2(.051,.089)+blade.rg*.061);
            float strata=smoothstep(.19,.62,grain.g+.29*(grain.r-.5)+.32*(patch.r-.5));
            vec3 shale=mix(vec3(.105,.132,.091),vec3(.311,.303,.214),strata);
            float scurf=smoothstep(.44,.69,grain.a+.42*(grain.r-.5));
            ALBEDO=mix(ALBEDO,shale+(grain.b-.49)*.07,face*(.22+.68*scurf));
            vec3 livewash=sward*(.89+.205*blade.r+.118*(ceiling.b-.5));
            vec4 furrow=texture(brush,ground.xz*vec2(.671,.218)+.07*blade.rg);
            float ear=smoothstep(.57,.79,furrow.b+.33*(blade.g-.48));
            livewash+=vec3(.066,.078,.036)*(ear+.73*(ceiling.a-.5));
            livewash=mix(livewash,vec3(.167,.209,.071),.72*ceiling.g);
            ALBEDO=mix(ALBEDO,livewash,.80*glade);
            float pools=smoothstep(25.,38.,ground.y)*(.68*ceiling.r+.26*ceiling.g);
            ALBEDO *= mix(vec3(1.),vec3(.51,.61,.72),pools);
            EMISSION=mix(EMISSION,ALBEDO*.055,max(glade,slate));
            SPECULAR*=1.-.86*max(glade,slate);
        }
    }
    if(domain==2 && ground.x< -210. && ground.x> -576. && ground.z>108. && ground.z<308.){
        vec4 reach_ink=southern_bed(ground,axis,length(VERTEX),ALBEDO);
        ALBEDO=mix(ALBEDO,reach_ink.rgb,reach_ink.a);
        EMISSION=mix(EMISSION,reach_ink.rgb*.054,reach_ink.a);
        SPECULAR*=1.-reach_ink.a;
        vec3 pool_local=ground-vec3(-546.,16.4,253.);
        if(dot(pool_local.xz,pool_local.xz)<240.) ALBEDO=pond_bed(pool_local,ALBEDO);
    }
}
