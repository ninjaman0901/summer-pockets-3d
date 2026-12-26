shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D litter:filter_linear_mipmap,repeat_disable;
uniform sampler2D rootfall:filter_linear_mipmap,repeat_disable;
uniform sampler2D root_shade : filter_linear_mipmap, repeat_disable;
#include "res://lighting/terrace_blend.gdshaderinc"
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
    float root=texture(rootfall,(loc+vec2(824.,388.))/vec2(1024.,800.)).r;
    float dist=length(VERTEX);
    float cape=smoothstep(248.,269.,loc.y)*smoothstep(-135.,-116.,loc.x);
    float bank=smoothstep(15.,39.,loc.x)*smoothstep(-67.,-53.,loc.y)*(1.-smoothstep(-30.,-18.,loc.y));
    float active=max(cape,max(bank,root))*(1.-smoothstep(117.,246.,dist));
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
        }
        ALBEDO=mix(ALBEDO,orchard,active);
    }
}
