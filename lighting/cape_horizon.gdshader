shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, shadows_disabled;
uniform int cape_time = 0;
uniform vec3 cape_sun;
varying vec3 p;
varying vec3 haze;
varying float high_fold;
float hash(vec2 pnt) {
	vec3 q = fract(pnt.xyx * vec3(0.1031,0.11369,0.13787));
	q += dot(q, q.yzx+32.15);
	return fract((q.x+q.y)*q.z);
}
float grove(vec2 q) {
	vec2 i=floor(q),f=fract(q);
	f=f*f*(3.-2.*f);
	return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
void vertex() {
	p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	haze=COLOR.rgb;
	high_fold=1.-COLOR.a;
}
void fragment() {
	vec3 view=p-CAMERA_POSITION_WORLD;
	float distance_layer=smoothstep(285.,970.,length(view));
	float ridge=clamp(haze.g+.4*haze.r-.12*haze.b,0.,1.);
	float detail=hash(floor(p.xz*.46))+hash(floor(p.xy*.34))-.99;
	vec3 hills=mix(vec3(.18,.42,.41),vec3(.29,.55,.57),ridge)+.021*detail;
	float shore=1.-smoothstep(.2,1.65,p.y);
	vec3 scatter=vec3(.7,.84,.92);
	float air=.20+.68*distance_layer;
	if (cape_time == 1) {
		float warm=pow(max(0.,dot(normalize(view),normalize(cape_sun))),6.);
		hills=mix(vec3(.17,.29,.34),vec3(.28,.39,.35),ridge)+.022*detail;
		hills=mix(hills,vec3(.83,.65,.42),warm*.57);
		scatter=mix(vec3(.78,.83,.88),vec3(1.,.90,.73),warm);
	} else if (cape_time == 2) {
		hills=mix(vec3(.03,.085,.135),vec3(.07,.166,.226),ridge)+.011*detail;
		scatter=vec3(.11,.23,.35);
	}
	vec3 result=mix(hills,scatter,air);
	result=mix(result,scatter,shore*.24);
	if (cape_time==2 && p.y<4.8) {
		vec2 cell=(p.xz+vec2(p.y*.3,p.y))*.085;
		float lamp=hash(floor(cell));
		vec2 local=abs(fract(cell)-.5);
		float shine=1.-smoothstep(.045,.18,max(local.x,local.y));
		result+=vec3(.81,.56,.29)*shine*step(.861,lamp)*(1.-.84*distance_layer);
	}
	float inlet=1.-smoothstep(98.,164.,distance(CAMERA_POSITION_WORLD.xz,vec2(-552.,-286.)));
    float height=smoothstep(25.4,32.0,CAMERA_POSITION_WORLD.y);
    float campus=height*(1.-smoothstep(48.,90.,distance(CAMERA_POSITION_WORLD.xz,vec2(-300.,-142.))));
    if(high_fold>.5 && campus<=.002)discard;
    inlet=max(inlet,campus);
	if(inlet>.001 && cape_time==0) {
		// Vary by the actual ridge and distance. Cobalt far capes recede
		// behind textured green-blue folds, with light at the waterline.
		vec2 q=p.xz+vec2(.53,-.27)*p.y;
		float face=grove(q*.044);
		float canopy=grove(q*.307+vec2(2.7*face,-1.4*face));
		float tuft=grove(q*.824);
		float fold=smoothstep(.16,.84,.46*face+.25*canopy+.29*ridge);
		vec3 back=mix(vec3(.132,.279,.461),vec3(.213,.436,.494),fold);
		vec3 fore=mix(vec3(.102,.309,.331),vec3(.24,.493,.385),fold);
		float gap=smoothstep(156.,474.,length(view));
		vec3 forest=mix(fore,back,gap);
		forest+=vec3(.049,.062,.034)*smoothstep(.48,.79,.32*canopy+.38*face+.30*tuft);
		forest+=vec3(.032,.04,.044)*(canopy-.44)+.036*(tuft-.52);
		forest=mix(forest,vec3(.626,.812,.928),.131+.156*gap+.048*(1.-smoothstep(1.,14.,p.y))+.28*distance_layer);
		float rock=1.-smoothstep(.7,2.7,p.y-.42*tuft);
		forest=mix(forest,vec3(.57,.647,.624),rock*(.11+.46*smoothstep(.405,.78,face)));
		result=mix(result,forest,inlet);
	}
	if(campus>.001 && cape_time==0) {
        vec2 q=vec2(p.x+.36*p.z,p.y+.26*p.z);
        float broad=grove(q*.067);
        float canopy=grove(q*.451+1.15*broad);
        float dapple=grove(q*1.043+1.54*canopy);
        float face=smoothstep(.16,.77,.53*broad+.28*canopy+.19*ridge);
        vec3 sunlit=mix(vec3(.124,.344,.563),vec3(.218,.515,.533),face);
        float lit=smoothstep(.52,.775,canopy*.31+broad*.31+dapple*.38);
        sunlit+=vec3(.099,.094,.073)*lit+vec3(.071,.09,.081)*(canopy-.5);
        float airlight=.173+.26*smoothstep(630.,1090.,length(view))+.069*(1.-smoothstep(1.,21.,p.y));
        vec3 fold=mix(sunlit,vec3(.585,.827,.99),airlight);
        fold+=vec3(.188,.171,.11)*pow(max(0.,dot(normalize(view.xz),vec2(.296,-.955))),8.);
        result=mix(result,fold,campus);
    }
    if(high_fold>.5){
        float haze_line=1.-smoothstep(.0,1.35,p.y);
        result=mix(result,scatter,.19*haze_line);
        if(campus<.999)result=mix(scatter,result,campus);
    }
    ALBEDO=result;
}
