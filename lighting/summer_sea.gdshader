shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, depth_draw_opaque, shadows_disabled;

uniform int cape_time = 0;
uniform vec3 cape_sun;
uniform sampler2D wall_shadow : filter_linear_mipmap, repeat_disable, hint_default_black;
uniform sampler2D coastal_distance : filter_linear, repeat_disable;
uniform vec4 shallow_color : source_color = vec4(0.39, 0.76, 0.73, 1.0);
uniform vec4 coastal_color : source_color = vec4(0.21, 0.65, 0.72, 1.0);
uniform vec4 deep_color : source_color = vec4(0.19, 0.50, 0.67, 1.0);
uniform vec4 horizon_color : source_color = vec4(0.70, 0.84, 0.92, 1.0);
uniform vec4 foam_color : source_color = vec4(0.92, 0.98, 0.95, 1.0);
uniform vec2 coast_min = vec2(-830.0, -390.0);
uniform vec2 coast_width = vec2(1040.0, 820.0);

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Smooth world-space wind lanes at aerial scale. At walking height the
// original shore and waves are retained exactly; no texture or added plane.
float wind_sample(vec2 v) {
    vec3 q = fract(v.xyx * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
float wind_field(vec2 v) {
    vec2 cell = floor(v);
    vec2 f = fract(v);
    f = f * f * (3.0 - 2.0*f);
    return mix(mix(wind_sample(cell), wind_sample(cell+vec2(1.,0.)), f.x),
               mix(wind_sample(cell+vec2(0.,1.)), wind_sample(cell+vec2(1.)), f.x), f.y);
}

void fragment() {
	vec2 p = world_position.xz;
	vec2 uv = (p - coast_min) / coast_width;
	float coast = 48.0 * texture(coastal_distance, clamp(uv, vec2(0.0), vec2(1.0))).r;
	if (min(min(uv.x, uv.y), min(1.0 - uv.x, 1.0 - uv.y)) < 0.0) {
		coast = 48.0;
	}
	// New apron only. Preserve the existing coast lookup beyond its shallow band.
	vec2 quay_delta=abs(p-vec2(-541.,-327.41))-vec2(47.0,13.42);
	coast=min(coast,length(max(quay_delta,vec2(0.0))));
	float time = TIME;
	vec3 to_eye = CAMERA_POSITION_WORLD - world_position;
	float distance_to_eye = length(to_eye);
	float grazing = 1.0 - clamp(to_eye.y / max(distance_to_eye, 0.01), 0.0, 1.0);
	float air = smoothstep(25.0, 840.0, distance_to_eye) * (1.0 - smoothstep(50.0, 360.0, to_eye.y) * .91);
	float far_air = 1.0 - (1.0 - air) * (1.0 - pow(grazing, 6.0) * 0.54);

	float drift = sin(dot(p, vec2(0.31, -0.17)) + time * 0.22);
	float shared_wave = sin(dot(p, vec2(0.21, 0.55)) + drift * 1.39 - time * 1.15);
	float crest = sin(dot(p, vec2(0.49, 1.96)) + shared_wave * 2.47
	                  + sin(dot(p, vec2(0.97, -0.32)) - time * 0.41) * 1.17 - time * 1.24);
	float gaps = sin(dot(p, vec2(0.92, -0.34))
	                 + sin(dot(p, vec2(0.38, 0.91)) + time * 0.31) * 2.48
	                 + sin(dot(p, vec2(0.15, -1.21))) * 0.92);
	float ripple_envelope = 0.64 * shared_wave + 0.36 * crest;
	float depth_variation = shared_wave * (1.0 - smoothstep(5.0, 19.0, coast));
	vec3 color = mix(shallow_color.rgb, coastal_color.rgb, smoothstep(0.0, 8.5, coast + depth_variation));
	color = mix(color, deep_color.rgb, smoothstep(5.8, 39.0, coast + depth_variation * 1.4));

	// Short scattered strokes sparkle where waves crest; far strokes attenuate
	// both by screen-space footprint and by distance, with no temporal filter.
	float metric = max(length(dFdx(p)), length(dFdy(p)));
	float detail = 1.0 - smoothstep(0.22, 1.92, metric);
	float wave_high = smoothstep(0.89, 0.997, crest) * smoothstep(0.21, 0.84, gaps)
	                  * smoothstep(-0.72, 0.59, 0.61 * drift + 0.39 * shared_wave);
	float airy = (0.5 + 0.5 * shared_wave) * 0.16;
	color = mix(color, foam_color.rgb, max(0.0, 0.044 + airy * 0.21 + ripple_envelope * 0.028));
	color = mix(color, horizon_color.rgb, far_air);

	// Broken strand of foam at the original coastline, never at the dock itself.
	float foam_phase = coast - 0.94 + 0.20 * sin(dot(p, vec2(0.54, -0.38)) - time * 1.35);
	float foam_width = 0.18 + clamp(metric, 0.0, 0.74);
	float shoreline = 1.0 - smoothstep(foam_width, foam_width + 0.30, abs(foam_phase));
	float strand_breakup = smoothstep(-0.48, 0.52, sin(dot(p, vec2(1.29, 0.37)) + shared_wave - time * 0.37));
	// Shelter the narrow ferry berth and concrete apron while leaving local
	// beach foam farther out. Color and distance still use the real coastline.
	vec2 berth_gap = max(abs(p - vec2(39.5, 3.0)) - vec2(13.5, 7.9), vec2(0.0));
	float dock_clear = smoothstep(1.0, 5.0, length(berth_gap));
	float light_strokes = wave_high * detail * (1.0 - far_air) * 0.60;
	color = mix(color, foam_color.rgb, clamp(light_strokes + shoreline * strand_breakup * 0.37 * dock_clear * (1.0 - air), 0.0, 0.58));
	// At a few metres per pixel a regular one-metre swell looks like woven
	// cloth. Resolve it into larger blue-green patches and broken white flecks.
	float aerial = smoothstep(72.0, 210.0, CAMERA_POSITION_WORLD.y);
	if (aerial > 0.0) {
		vec2 drift_uv = vec2(0.92*p.x-0.4*p.y, 0.4*p.x+0.92*p.y);
		float bank = wind_field(drift_uv*vec2(0.0044,0.0076)+time*vec2(0.0006,-0.0003));
		float swell = wind_field(drift_uv*vec2(0.019,0.044)+vec2(bank*2.9,time*0.002));
		float shoal = smoothstep(5.,42.,coast + 5.0*(bank-.48)+1.25*(swell-.5));
		vec3 cove = mix(vec3(0.52,.836,.768), vec3(.236,.710,.719), smoothstep(1.,15.,coast));
		vec3 offshore = mix(vec3(.105,.405,.633),vec3(.19,.586,.753),bank);
		vec3 calm = mix(cove,offshore,shoal);
		calm += vec3(.055,.055,.043)*(swell-.5);
		float lane = smoothstep(.57,.88,swell*.6+bank*.4);
		float catspaw = wind_field(drift_uv*vec2(.19,.52) + vec2(3.1*bank,2.5*swell-time*.11));
		float glint = smoothstep(.759,.971,catspaw)*(.071+.31*lane) * (1.0 - .8*smoothstep(1.1,3.2,metric));
		float breakers = shoreline * strand_breakup * .40 * dock_clear;
		calm = mix(calm,foam_color.rgb,clamp(glint + breakers,0.,.6));
		calm = mix(calm,horizon_color.rgb,far_air*.8);
		color = mix(color,calm,aerial);
	}
	// Wind-broken glints. Sample along the surface, not a fixed screen
	// overlay: rotating away from the sun removes the bright reflection.
	vec2 look_xz=-to_eye.xz/max(.01,length(to_eye.xz));
	float toward=max(0.,dot(look_xz,normalize(cape_sun.xz)));
	float edge_air=smoothstep(230.,950.,distance_to_eye);
	float breaking=clamp(shoreline*strand_breakup*dock_clear*(1.-edge_air),0.,1.);
	float shade=smoothstep(.6,34.,coast);
	// Long crests must resolve into small points rather than vertical
	// streaks when looking straight down the gulf or across the light.
	float facets=wind_field(p*vec2(3.86,2.72)+vec2(drift,.55*TIME));
	float freckle=wind_field(p.yx*vec2(7.19,6.56)+vec2(crest,.39*TIME));
	float flash=smoothstep(.61,.88,facets*.51+.17+.104*crest+.24*freckle)*(1.-smoothstep(.15,2.58,metric));
	if (cape_time==1) {
		vec3 lagoon=mix(vec3(.60,.83,.72),vec3(.24,.60,.72),shade);
		lagoon+=.033*shared_wave+.026*crest*detail;
		float silver=pow(grazing,2.2)*(.15+.89*pow(toward,6.));
		vec3 reflection=mix(vec3(.96,.94,.76),vec3(1.,.83,.56),pow(toward,24.));
		lagoon=mix(lagoon,reflection,silver);
		lagoon=mix(lagoon,vec3(.92,.845,.665),.78*edge_air);
		float shimmer=flash*(.24+.68*pow(toward,4.))+light_strokes*.22;
		lagoon+=shimmer*vec3(.86,.82,.67)*(1.-edge_air);
		color=mix(lagoon,vec3(1.,.96,.79),.47*breaking);
	} else if(cape_time==2) {
		vec3 dark=mix(vec3(.038,.221,.287),vec3(.014,.094,.215),shade);
		dark+=vec3(.026,.058,.078)*(.3+.33*shared_wave+.42*crest*detail);
		dark=mix(dark,vec3(.088,.199,.357),.83*edge_air+.12*grazing);
		dark+=vec3(.16,.39,.58)*(flash*.49+.25*light_strokes+.23*breaking)*(1.-.84*edge_air);
		color=dark;
	} else {
		vec3 blue=mix(vec3(.286,.775,.725),vec3(.094,.421,.737),shade);
		color=mix(color,blue,.46*(1.-edge_air));
		color+=vec3(.58,.75,.83)*flash*.53*(1.-edge_air);
	}
	// The north cove is sheltered by the point: long cyan wash near the wall,
	// sparse horizontal light strokes, a cooler blue band behind the roofs.
	// Locality is measured in world metres; no HUD or camera-fixed textures.
	float inlet=1.-smoothstep(98.,164.,distance(CAMERA_POSITION_WORLD.xz,vec2(-552.,-286.)));
	if(inlet>.001 && cape_time==0){
		float north=1.-smoothstep(-329.,-260.,p.y);
		vec2 axis=vec2(.968*p.x-.236*p.y,.236*p.x+.968*p.y);
		float large=wind_field(axis*vec2(.013,.046)+vec2(.0,TIME*.012));
		float bays=wind_field(axis*vec2(.042,.196)+vec2(.18*drift,TIME*.024));
		float glaze=smoothstep(3.,55.,coast+8.*(large-.51));
		vec3 wash=mix(vec3(.257,.727,.766),vec3(.084,.441,.732),glaze);
		wash=mix(wash,vec3(.168,.429,.684),smoothstep(72.,299.,distance_to_eye)*.78);
		wash+=vec3(.068,.091,.089)*(large-.46)+vec3(.037,.038,.044)*(bays-.5);
		float trim=wind_field(axis*vec2(.364,3.38)+vec2(drift*.17,.12*TIME));
		float strokes=smoothstep(.724,.911,trim*.68+bays*.32+.078*shared_wave);
		strokes*=.84*(1.-smoothstep(.16,1.65,metric));
		wash=mix(wash,vec3(.81,.938,.94),.54*breaking+strokes*.68+flash*.061);
		wash=mix(wash,vec3(.676,.827,.919),smoothstep(198.,1050.,distance_to_eye)*.93);
		color=mix(color,wash,inlet*north*.907);
	}
	// The deep water by the eastern end reflects the forest and sky in
	// broken, blue-green marks. Keep the previous harbour/quay outside it.
	float bend=(1.-smoothstep(7.4,16.4,abs(p.x+495.)))*(1.-smoothstep(6.,17.,abs(p.y+342.)));
	if(bend>.001 && cape_time==0) {
		vec2 flow=vec2(p.x*.95,p.y*3.1);
		float lane=wind_field(flow*vec2(.84,1.04)+vec2(.21*drift,.22*TIME));
		float chop=wind_field(flow*vec2(3.7,1.5)+vec2(.24*TIME,lane));
		float opacity=smoothstep(0.,5.25,abs(p.y+340.7)+.51*lane);
		vec3 green=mix(vec3(.13,.58,.682),vec3(.054,.319,.607),opacity);
		green+=(lane-.5)*vec3(.078,.123,.16)+(chop-.5)*vec3(.066,.134,.153);
		green+=vec3(.113,.146,.141)*smoothstep(.745,.95,chop*.55+lane*.45);
		color=mix(color,green,bend*.97);
	}
	// The blue band below the new high wall comes from its actual footprint.
	// No second sheet of water; old berth, sky, and school outlook left alone.
	float reflection=texture(wall_shadow,uv).r*(1.-smoothstep(9.,24.,CAMERA_POSITION_WORLD.y));
	if(reflection>.004 && cape_time==0){
		vec2 ribbons=vec2(.722*p.x-.573*p.y,.573*p.x+.722*p.y);
		float line=wind_field(ribbons*vec2(.57,1.873)+vec2(.116*TIME,.29*TIME));
		float rip=wind_field(ribbons*vec2(1.797,6.293)+vec2(.32*TIME,line+.146*TIME));
		float relief=smoothstep(.47,.99,reflection+.097*(line-.5));
		vec3 shade_water=mix(vec3(.082,.338,.588),vec3(.142,.463,.554),relief);
		shade_water+=vec3(.071,.135,.167)*(line-.5)+vec3(.083,.147,.156)*(rip-.5);
		shade_water+=vec3(.127,.183,.227)*smoothstep(.742,.93,rip*.61+line*.39);
		color=mix(color,shade_water,.935*smoothstep(0.,.49,reflection));
	}
	// Summer water as seen through humid, sunlit air from the raised
    // plateau only. Everything is anchored in world metres and viewing
    // direction, with existing coast, tide surface and the real breakwater.
    float school=(1.-smoothstep(49.,91.,distance(CAMERA_POSITION_WORLD.xz,vec2(-300.,-142.))))*smoothstep(23.,32.,CAMERA_POSITION_WORLD.y);
    if(school>.001 && cape_time==0) {
        vec2 axis=vec2(p.x*.837-p.y*.546,p.y*.837+p.x*.546);
        float broad=wind_field(axis*vec2(.029,.012)+.073*drift);
        float ripple=wind_field(axis*vec2(.263,.047)+vec2(.366*drift, .03*TIME));
        float light=wind_field(axis*vec2(1.731,.338)+vec2(.48*drift,.12*TIME));
        float belt=smoothstep(120.,621.,distance_to_eye);
        float bright=pow(max(.0,dot(look_xz,vec2(.292,-.956))),5.);
        vec3 offshore=mix(vec3(.166,.764,.842),vec3(.149,.563,.864),belt);
        offshore=mix(offshore,vec3(.477,.901,.942),.719*bright+.27*broad);
        offshore+=vec3(.093,.087,.093)*(ripple-.456)+vec3(.055,.051,.056)*(light-.466);
        float glimmer=smoothstep(.682,.967,.277*ripple+.646*light+.079*broad);
        offshore=mix(offshore,vec3(.952,.994,.979),glimmer*(.222+.547*bright));
        offshore=mix(offshore,vec3(.718,.877,.988),.854*smoothstep(556.,1375.,distance_to_eye));
        color=mix(color,offshore,.936*school);
    }
    ALBEDO = color;
}
