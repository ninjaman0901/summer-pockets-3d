shader_type sky;
uniform sampler2D painted_day_sky : source_color, filter_linear, repeat_enable;
uniform int cape_time = 0;
uniform vec3 cape_sun;

float spark(vec2 cell) {
	vec3 h=fract(cell.xyx * vec3(.1731,.1112,.1719));
	h+=dot(h,h.yzx + 32.65);
	return fract((h.x+h.y)*h.z);
}
// Extra cumulus over the short street, continuous in world angle. The
// painted panorama remains the horizon source, including elsewhere on P1.
float soft_rag(vec2 p) {
	vec2 i=floor(p), f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(spark(i),spark(i+vec2(1.,0.)),f.x),mix(spark(i+vec2(0.,1.)),spark(i+1.),f.x),f.y);
}
vec3 high_summer(vec3 d, vec3 old) {
	vec2 q=vec2(atan(d.x,d.z),asin(clamp(d.y,-1.,1.)));
	float h=smoothstep(.0,.48,d.y);
	vec3 blue=mix(vec3(.66,.855,.986),vec3(.259,.475,.904),h);
	float stain=soft_rag(q*12.+vec2(-134.,11.));
	float wash=soft_rag(q*35.+vec2(-21.,5.));
	float grain=soft_rag(q*97.);
	blue+=.032*(stain-.5)+.018*(wash-.5);
	// Six broad cloud towers around the horizon. The light catches the
	// crowns first; soft gray cores and a few bright tufts break the outline.
	float k=(q.x+.13)*5./TAU;
	float u=fract(k+.5)-.5;
	float v=q.y-.122+.022*sin(q.x*11.2);
	float height=.205+.154*spark(vec2(floor(k+.5),12.));
	vec2 a=vec2(u,v);
	float cloud=max(.306-length(a*vec2(.81,1.47)),height-length((a-vec2(.01,.114))*vec2(1.48,1.)));
	cloud=max(cloud,.141-length((a-vec2(-.15,.137))*vec2(1.08,.93)));
	cloud=max(cloud,.113-length((a-vec2(.195,.109))*vec2(1.09,1.)));
	cloud+=.138*(stain-.5)+.081*(wash-.5)+.034*(grain-.5);
	float wh=smoothstep(.12,.861,.274+1.05*v+.355*(wash-.5)+.22*stain-.64*cloud+.149*grain);
	float topping=1.-smoothstep(.0,.043,cloud);
	vec3 pearl=mix(vec3(.665,.78,.928),vec3(1.,1.,.999),max(.87*topping,wh));
	pearl=mix(pearl,vec3(.949,.977,1.),smoothstep(.35,.91,grain)*.193);
	vec3 ink=mix(blue,pearl,smoothstep(-.009,.006,cloud));
	return mix(old,ink,.84*smoothstep(.004,.092,d.y)*(1.-smoothstep(.63,.93,d.y)));
}
void sky() {
	float longitude=atan(EYEDIR.x,EYEDIR.z);
	float latitude=asin(clamp(EYEDIR.y,-1.,1.));
	vec2 uv=vec2(longitude/TAU+.5,.5-latitude/PI);
	vec3 painted=texture(painted_day_sky,uv).rgb;
	float rise=clamp(EYEDIR.y,0.,1.);
	// Preserve the hand-painted cloud silhouettes at all three times.
	float vapor=smoothstep(.43,.93,painted.r-.16*(1.-rise));
	if (cape_time==2) {
		vec3 sky=mix(vec3(.092,.233,.38),vec3(.017,.058,.162),smoothstep(.0,.71,rise));
		vec2 p=uv*vec2(1072.,536.);
		vec2 cell=floor(p);
		float intensity=spark(cell);
		vec2 center=.24+.52*vec2(spark(cell+1.),spark(cell+7.));
		float grain=1.-smoothstep(.02,.205,distance(fract(p),center));
		float stars=smoothstep(.899,.992,intensity)*smoothstep(.04,.2,rise)*grain;
		vec3 moonlit_clouds=mix(vec3(.084,.195,.319),vec3(.165,.295,.425),vapor);
		COLOR=mix(sky+stars*vec3(.61,.75,.87),moonlit_clouds,vapor*.78);
	} else if (cape_time==1) {
		float sun=max(0.,dot(normalize(cape_sun),EYEDIR));
		float beam=pow(sun,5.0);
		vec3 blue=mix(vec3(.99,.864,.71),vec3(.28,.687,.875),smoothstep(0.,.46,rise));
		vec3 clouds=mix(vec3(.74,.66,.62),vec3(1.,.92,.76),painted.r);
		vec3 sky=mix(blue,clouds,vapor);
		sky=mix(sky,vec3(1.,.932,.779),beam*.43);
		float halo=pow(sun,35.)*.26+pow(sun,320.)*.22;
		float disc=smoothstep(.99983,.99992,sun);
		COLOR=sky+vec3(1.,.84,.56)*halo+vec3(disc);
	} else {
		vec3 blue=mix(vec3(.522,.821,.967),vec3(.137,.38,.785),smoothstep(0.,.63,rise));
		COLOR=mix(painted,mix(blue,painted,vapor),.55);
		float inlet=1.-smoothstep(98.,164.,distance(POSITION.xz,vec2(-552.,-286.)));
		// A sharper, luminous summer sky over the cove only. Existing
		// hand-painted clouds are the source for every hour.
		vec3 wet=mix(vec3(.56,.820,.965),vec3(.107,.388,.798),smoothstep(.0,.465,rise));
		vec3 white=mix(vec3(.776,.879,.986),vec3(1.,.994,.942),smoothstep(.672,.975,painted.r));
		wet=mix(wet,white,smoothstep(.29,.9,painted.r-.14*(1.-rise)));
		COLOR=mix(COLOR,wet,inlet*.481);
		float shop=1.-smoothstep(22.,42.,distance(POSITION.xz,vec2(-472.,-309.)));
		if(shop>.001)COLOR=mix(COLOR,high_summer(EYEDIR,COLOR),shop);
        float school=1.-smoothstep(49.,91.,distance(POSITION.xz,vec2(-300.,-142.)));
        if(school>.001) {
            float h=smoothstep(.0,.53,rise);
            vec3 smaller=normalize(vec3(EYEDIR.x, EYEDIR.y*1.29, EYEDIR.z));
            vec3 summer=high_summer(smaller,COLOR);
            vec3 blues=mix(vec3(.638,.857,1.),vec3(.156,.426,.897),h);
            float bank=max(.0,dot(EYEDIR,normalize(vec3(.321,.477,-.817))));
            float fleck=soft_rag(vec2(longitude*119.,latitude*128.));
            float flare=pow(bank,12.)+.336*pow(bank,38.);
            vec3 sky=mix(blues,summer,.877);
            sky=mix(sky,vec3(.944,.999,1.),.43*flare);
            sky+=vec3(.247,.196,.139)*flare+vec3(.018,.028,.032)*(fleck-.5);
            COLOR=mix(COLOR,sky,school);
        }
	}
}
