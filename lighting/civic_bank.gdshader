shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D edge_mask:filter_linear_mipmap,repeat_disable;
uniform sampler2D litter:filter_linear_mipmap,repeat_disable;
uniform sampler2D slope_axis:filter_linear_mipmap,repeat_disable;
uniform sampler2D rootfall:filter_linear_mipmap,repeat_disable;
uniform sampler2D root_shade : filter_linear_mipmap, repeat_disable;
#include "res://lighting/terrace_blend.gdshaderinc"
#include "res://lighting/summer_ground.gdshaderinc"
#include "res://lighting/seahouse_doors.gdshaderinc"
#include "res://lighting/home_approaches.gdshaderinc"
#include "res://lighting/woodlane.gdshaderinc"
#include "res://lighting/rail_glade.gdshaderinc"
#include "res://lighting/south_reach.gdshaderinc"
#include "res://lighting/headland_wear.gdshaderinc"
#include "res://lighting/west_harvest.gdshaderinc"
#include "res://lighting/byway_wear.gdshaderinc"
varying vec3 real_up;
varying vec3 soil;
varying float steep;

float ink(vec2 p){
	vec3 a = fract(p.xyx * vec3(.109, .1137, .0843));
	a += dot(a, a.yzx + 19.19);
	return fract((a.x + a.y) * a.z);
}

float stain(vec2 p) {
	vec2 q=floor(p), t=fract(p);
	t=t*t*(3.-2.*t);
	return mix(mix(ink(q),ink(q+vec2(1,0)),t.x),
	    mix(ink(q+vec2(0,1)),ink(q+vec2(1.)),t.x),t.y);
}

void vertex(){
	soil = VERTEX;
    real_up=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	steep = 1.-NORMAL.y;
}

void fragment(){
	if (!FRONT_FACING){NORMAL = -NORMAL;}
	ALBEDO=COLOR.rgb;
	ROUGHNESS=.95;
	SPECULAR=.5;
	vec2 uv=(soil.xz+vec2(172.,-72.))/vec2(176.,56.);
	vec2 frame=min(uv,1.-uv)*vec2(176.,56.);
	float weight=smoothstep(2.,10.,frame.x)*smoothstep(3.,9.,frame.y);
	weight*=smoothstep(4.2,6.1,soil.y)*(1.-smoothstep(28.,38.,soil.y));
	if (weight>.001) {
		float d=length(VERTEX);
		float n=smoothstep(.02,.32,steep);
		float base=texture(root_shade,uv).r;
		vec2 p=vec2(soil.x+soil.z*.23, soil.y+soil.z*.49);
		float field=stain(p*vec2(.37,.72));
		float fleck=stain(p*vec2(1.7,3.2));
		float closeup=1.-smoothstep(14.,44.,d);
		float grain=.5;
		if (closeup>.002) grain=mix(.5,stain(p*vec2(6.1,8.6)),closeup);
		float face=n*smoothstep(.45,.74,.52*field+.3*fleck+.18*grain);
		float skirt=.5+.5*smoothstep(.4,.54,.45*field+.29*fleck+.26*grain);
		vec3 moss=vec3(.146,.254,.092)*(.55+.68*skirt);
		vec3 rock=vec3(.375,.345,.228)*(.76+.23*fleck+.17*grain);
		vec3 tint=mix(COLOR.rgb,moss,.38+.32*n);
		tint=mix(tint,rock,.77*face);
		tint*=1.-.63*base;
		ALBEDO=mix(COLOR.rgb,tint,weight);
	}
    ALBEDO=flank(soil,ALBEDO,1.-steep,length(VERTEX));
    vec2 loc=soil.xz;
    // The stand-alone, upper hill shares an atlas with its surroundings.
    // Leave painted seaboard, rice banks, paved streets and tidal sand alone.
    vec2 shade_span=abs(loc-vec2(-135.,-19.));
    float footland=(1.0-smoothstep(94.,132.,shade_span.x))*(1.0-smoothstep(39.,71.,shade_span.y));
    vec2 behind_school=abs(loc-vec2(-266.,-122.));
    float buffer_land=(1.0-smoothstep(33.,65.,behind_school.x))*(1.0-smoothstep(18.,32.,behind_school.y));
    vec2 folded=abs(loc-vec2(-61.,-58.));
    float saddle=(1.-smoothstep(76.,89.,folded.x))*(1.-smoothstep(29.,41.,folded.y));
    float field_weight=max(saddle,max(footland,buffer_land))*smoothstep(2.9,4.23,soil.y);
    vec2 west_margin=abs(loc-vec2(-369.,106.));
    float leaf_border=(1.-smoothstep(23.,52.,west_margin.x))*(1.-smoothstep(9.,28.,west_margin.y));
    float track_margin=smoothstep(.43,.78,real_up.y)*smoothstep(2.1,2.98,soil.y);
    field_weight=max(field_weight,leaf_border*track_margin*.77);
    // J. Dappled inland forest floor across the former overlaid shells.
    vec2 grove_bed=abs(loc-vec2(-207.,111.));
    float inland_weight=(1.-smoothstep(46.,66.,grove_bed.x))*(1.-smoothstep(28.,42.,grove_bed.y))*smoothstep(4.7,7.1,soil.y);
    field_weight=max(field_weight,.967*inland_weight);
    float same_ground=saddle_zone(soil);
    field_weight=max(field_weight,same_ground);
    vec3 axis=real_up;
    if(same_ground>.001){
        axis=soft_bank(slope_axis,soil,real_up,same_ground);
        NORMAL=normalize(mat3(VIEW_MATRIX)*axis);
    }
    if (field_weight>.003) {
        float earth_exposure=.0;
        vec3 sward=paint_ground(soil,axis,COLOR.rgb,0,earth_exposure);
        ALBEDO=mix(ALBEDO,sward,field_weight);
        EMISSION=ALBEDO*(.019+.041*earth_exposure)*field_weight;
    }
    // F: same samples on both sides of the former cut. No backplate.
    vec2 shoulder=abs(loc-vec2(-289.,-174.));
    float school_mix=(1.-smoothstep(72.,85.,shoulder.x))*(1.-smoothstep(25.,37.,shoulder.y))*smoothstep(1.7,4.,soil.y);
    if(school_mix>.001){
        float open_rock=0.;
        vec3 hill=school_earth(soil,real_up,open_rock);
        ALBEDO=mix(ALBEDO,hill,school_mix);
        EMISSION=mix(EMISSION,hill*(.019+.041*open_rock),school_mix);
    }
    float root=texture(rootfall,(loc+vec2(824.,388.))/vec2(1024.,800.)).r;
    float dist=length(VERTEX);
    float cape=smoothstep(248.,269.,loc.y)*smoothstep(-135.,-116.,loc.x);
    float bank=smoothstep(15.,39.,loc.x)*smoothstep(-67.,-53.,loc.y)*(1.-smoothstep(-30.,-18.,loc.y));
    float active=max(cape,max(bank,root))*(1.-smoothstep(117.,246.,dist))*(1.-same_ground);
    // A few earth tones, soft, uneven grass edges and a penumbra at the
    // actual feet of trees throughout the island.
    if (active>.012){
        vec2 ground=loc+soil.y*vec2(.27,.42);
        float closeup=1.-smoothstep(13.,57.,dist);
        float slow=stain(ground*.261)-.5;
        float fine=stain(ground*1.48)-.5;
        float point=stain(ground*6.16)-.5;
        float dust=0.;
        if (closeup>.001) dust=closeup*(stain(ground*55.8)-.5);
        float ink=.105*slow+.087*fine+.078*point+.098*dust;
        float turf=smoothstep(.2,.69,soil.y);
        vec3 meadow_tint=mix(vec3(.134,.238,.084),vec3(.319,.39,.135),.486+slow+.25*fine)+.53*ink;
        vec3 orchard=mix(ALBEDO,meadow_tint,.539*turf);
        orchard*=1.-.457*root;
        orchard=mix(orchard,vec3(.198,.212,.118)+ink,.546*root*root);
        if(cape>.002){
            float sand=1.-smoothstep(1.13,2.637,soil.y+.127*fine+.38*slow+.09*point);
            float shelf=1.-smoothstep(.068,.532,soil.y+.032*point+.188*fine);
            float cliffs=smoothstep(.102,.36,steep+.078*fine);
            vec3 shell=mix(vec3(.616,.544,.428),vec3(.748,.676,.539),.5+slow);
            float scallop=stain(vec2(loc.x+loc.y*.432,soil.y*18.)*.46);
            shell*=1.-shelf*(.288+.129*scallop);
            shell+=ink*.675;
            shell+=vec3(.063,.075,.08)*(1.-smoothstep(.01,.116,abs(soil.y-.118+.083*point+.036*scallop)));
            vec3 cliff_tint=mix(vec3(.319,.322,.255),vec3(.51,.456,.371),.5+fine)+ink;
            orchard=mix(orchard,cliff_tint,cliffs*.858);
            orchard=mix(orchard,shell,sand);
            // A natural opening in the undergrowth, visible from either
            // side as compressed leaves and a few patches of worn earth.
            vec2 q=(loc-vec2(-129.,263.))/48.;
            float wear=texture(litter,q).r;
            float tread=smoothstep(.31,.944,wear+.233*point+.272*fine+.229*slow);
            vec3 soil_tint=mix(vec3(.298,.294,.143),vec3(.511,.446,.275),wear+.138*point);
            soil_tint+=ink;
            orchard=mix(orchard,soil_tint,tread*(.862+.114*slow));
            vec2 at=(loc-vec2(-120.,252.))/vec2(64.,48.);
            vec2 wear_mass=texture(edge_mask,at).rg;
            if (wear_mass.g>.001) {
                float land=0.;
                vec3 floor_pigment=paint_ground(soil,real_up,vec3(.125,.219,.078),0,land);
                orchard=mix(orchard,floor_pigment,wear_mass.g*.57);
                float track=smoothstep(.17,.88,wear_mass.r+.258*point+.218*fine-.109*slow);
                vec3 dust_mix=mix(vec3(.318,.239,.125),vec3(.516,.414,.241),.59+slow*.46+.26*fine);
                orchard=mix(orchard,dust_mix+ink*.64,track*.87);
            }
        }
        ALBEDO=mix(ALBEDO,orchard,active);
    }
    ALBEDO=home_soil(soil,real_up,ALBEDO);
    ALBEDO=seahouse_toes(soil,ALBEDO);
    ALBEDO=soil_root(ALBEDO,same_ground,root,dist);
    SPECULAR*=1.-same_ground;
    ROUGHNESS=mix(ROUGHNESS,.99,same_ground);
    vec4 byway=byway_at(loc);
    vec4 village=wood_soil_local(soil,axis,root,dist,byway.r);
    ALBEDO=mix(ALBEDO,village.rgb,village.a);
    SPECULAR*=1.-village.a;
    EMISSION=mix(EMISSION,village.rgb*.017,village.a);
    if(true){
        vec4 rail=rail_earth(soil,axis,dist);
        ALBEDO=mix(ALBEDO,rail.rgb,rail.a);
        EMISSION=mix(EMISSION,rail.rgb*.229,rail.a);
        SPECULAR*=1.-rail.a;
    }
    if(true){
        vec4 swale_h=headland_swale(soil,real_up,length(VERTEX));
        ALBEDO=mix(ALBEDO,swale_h.rgb,swale_h.a);
        EMISSION=mix(EMISSION,swale_h.rgb*.042,swale_h.a);
        SPECULAR*=1.-swale_h.a;
        vec4 shore_paint= headland_soil(soil,real_up,length(VERTEX));
        ALBEDO=mix(ALBEDO,shore_paint.rgb,shore_paint.a);
        EMISSION=mix(EMISSION,.076*shore_paint.rgb,shore_paint.a);
        SPECULAR*=1.-shore_paint.a;
    }
    vec4 west=west_meadow(soil,real_up,length(VERTEX));
    ALBEDO=mix(ALBEDO,west.rgb,west.a);
    EMISSION=mix(EMISSION,.074*west.rgb,west.a);
    SPECULAR*=1.-west.a;
    ROUGHNESS=mix(ROUGHNESS,.966,west.a);
    if(soil.x< -210. && soil.x> -576. && soil.z>108. && soil.z<308.){
        vec4 reach_ink=southern_bed(soil,real_up,length(VERTEX),ALBEDO);
        ALBEDO=mix(ALBEDO,reach_ink.rgb,reach_ink.a);
        EMISSION=mix(EMISSION,reach_ink.rgb*.054,reach_ink.a);
        SPECULAR*=1.-reach_ink.a;
        vec3 pool_local=soil-vec3(-546.,16.4,253.);
        if(dot(pool_local.xz,pool_local.xz)<240.) ALBEDO=pond_bed(pool_local,ALBEDO);
    }

    // BW08: the worn path is part of the physical hill surface. Its two
    // edges follow different widths, with rough dirt and interrupted turf.
    if(byway.r>.002 && byway.a>.01){
        vec4 foot=byway_tread(loc,byway,dist);
        float light=1.-.34*root;
        float side=byway_noise(loc*.45);
        float broken=byway_noise(loc*2.24+side*.46);
        float tips=byway_noise(loc*8.31)*(1.-smoothstep(9.,32.,dist));
        float stain_mix=clamp(.43+.77*side+.57*broken+.21*tips,.0,1.);
        vec3 regrowth=mix(vec3(.103,.195,.059),vec3(.272,.397,.105),stain_mix)*light;
        float fringe=1.-smoothstep(.17,.56,abs(byway.g-.38));
        vec3 healed=mix(ALBEDO,regrowth,.47*fringe+.15);
        vec3 dry=mix(healed,foot.rgb*light,.96*foot.a);
        float touch=byway.r;
        if (loc.y<0. || loc.x> -80.) touch=smoothstep(.018,.63,touch);
        ALBEDO=mix(ALBEDO,dry,touch);
        SPECULAR*=1.-.84*byway.r;
        ROUGHNESS=mix(ROUGHNESS,.989,byway.r);
    }
}
