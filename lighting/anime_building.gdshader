shader_type spatial;
render_mode cull_disabled, specular_disabled;
// S-Tier Summer Pockets Anime Surface Shader
// Synthesizes the pigment, texture-free procedural grain, glaze, paving and warm/cool light
// roll-off of shop_ink.gdshader, school_architecture.gdshader, and shop_paving.gdshader.
//
// finish modes:
//   0: Timber / Wood siding / Furniture (dual-freq wood grain + close-up pores + down-face eave AO)
//   1: Glazed Clay Kawara Roof Tiles (ceramic glaze crest glint + tile hue variance + mineral wash)
//   2: Stonework / Concrete Paving / Gravel / Ishigaki (multi-scale aggregate + slab seams + mossy lows)
//   3: Corrugated Totan Metal / Zinc / Iron (vertical brushed sheen + warm base rust patina)
//   4: Window Glass (Fresnel sky reflection + diagonal summer cloud reflection bands)
//   5: Warm Glowing Glass / Shoji / Lanterns (paper/frosted day -> golden sunset -> warm yellow night)
//   6: Shikkui Lime Plaster (hand-troweled clouding + rain drip weathering + warm sunlight bounce)
//   7: Painted Cloth / Enamel / Noren / Ping-Pong Tabletop (matte painterly pigment + crisp micro-weave)
//   8: Natural Earth / Cavern Basalt / Woodland Ballast / Beach Sand (true linear RGB, ZERO sidewalk grid seams!)
#include "res://lighting/rail_glade.gdshaderinc"
#include "res://lighting/cove_patina.gdshaderinc"
uniform bool is_old_cove=false;
uniform int finish = 0;
uniform int cape_time = 0;
varying vec3 p;
varying vec3 n;
varying vec3 paint;
varying vec3 lin_col;
varying vec3 lamp_weight;

float hash2(vec2 a) {
	vec3 q = fract(a.xyx * vec3(0.1231, 0.1172, 0.1428));
	q += dot(q, q.yzx + 33.17);
	return fract((q.x + q.y) * q.z);
}

float ink(vec2 a) {
	vec2 i = floor(a), f = fract(a);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x), mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	n = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	vec3 c = COLOR.rgb;
	lin_col = c;
	paint = mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0)), vec3(0.41666667)) - 0.055, step(vec3(0.0031308), c));
}

void fragment() {
	vec3 c = paint;
	float d = length(VERTEX);
	vec2 uv = abs(n.y) > 0.62 ? p.xz : vec2(p.x + p.z, p.y);
	float grit = ink(uv * 4.41) - 0.5;
	float stain = ink(uv * 0.821) - 0.5;
	float run = ink(uv * vec2(3.82, 0.709)) - 0.5;
	float near_mask = 1.0 - smoothstep(8.0, 38.0, d);
	float grain = grit * 0.028 + stain * 0.054 + run * 0.028;
	if (near_mask > 0.01) {
		grain += near_mask * (ink(uv * 44.41) - 0.5) * 0.038;
	}

	float lum = dot(c, vec3(0.27, 0.55, 0.18));
	float high = smoothstep(0.18, 0.88, n.y);
	float down = smoothstep(0.12, 0.88, -n.y);
	float sun_face = smoothstep(-0.8, 0.7, dot(n, vec3(0.60, 0.18, -0.76)));
	vec3 bounce = vec3(0.036, 0.044, 0.068);
	float diffuse = 0.635;
	float ambient = 1.0;

	if (finish == 6) {
		// Shikkui plaster: hand-troweled lime wash + vertical rain-drip streaks
		float drip = smoothstep(0.60, 0.88, ink(uv * vec2(5.4, 0.52)));
		c = mix(c, vec3(0.91, 0.86, 0.80), 0.10 * lum) + grain * 0.72 - vec3(0.030, 0.028, 0.024) * drip;
		ambient = 0.98 - down * 0.18;
		bounce += vec3(0.042, 0.034, 0.024);
	} else if (finish == 1) {
		// Glazed clay kawara tiles: subtle per-tile ceramic shimmer & cool sky sheen on crests
		float tile_cell = hash2(floor(p.xz * 4.2)) - 0.5;
		float glaze = smoothstep(0.45, 0.92, n.y) * (0.5 + 0.5 * ink(p.xz * 6.5));
		c = mix(c, vec3(0.63, 0.67, 0.74), 0.15) + grain * 0.85 + tile_cell * 0.035;
		c += vec3(0.05, 0.06, 0.08) * glaze * high;
		bounce += vec3(0.065, 0.075, 0.095) * high;
		ambient = 1.02;
	} else if (finish == 2) {
		// Stonework / concrete / gravel / ishigaki: rich multi-scale aggregate + subtle joint & moss variation
		float agg = 0.065 * (ink(uv * 1.15) - 0.5) + 0.045 * (ink(uv * 6.88) - 0.5);
		if (near_mask > 0.01) {
			agg += near_mask * (0.042 * (ink(uv * 51.0) - 0.5) + 0.028 * (ink(uv * 128.0) - 0.5));
		}
		// Subtle poured-slab joint lines on flat horizontal paving (n.y > 0.9)
		if (n.y > 0.90 && near_mask > 0.05) {
			float seam_x = abs(fract((p.x + 0.12 * stain) * 0.34) - 0.5);
			float seam_z = abs(fract((p.z + 0.12 * grit) * 0.34) - 0.5);
			float line_s = 1.0 - smoothstep(0.004, 0.014, min(seam_x, seam_z));
			agg -= 0.055 * line_s * near_mask;
		}
		float moss = smoothstep(0.58, 0.85, ink(uv * 1.85)) * (1.0 - high * 0.5);
		c = mix(c, vec3(0.76, 0.72, 0.66), 0.08) + grain * 0.75 + agg;
		c = mix(c, c * vec3(0.84, 0.92, 0.76), moss * 0.22);
		bounce += vec3(0.035, 0.028, 0.020) * high;
	} else if (finish == 3) {
		// Corrugated totan metal & galvanized trim: brushed patina + subtle warm rust bloom
		float vertical_streak = ink(uv * vec2(18.0, 0.75)) - 0.5;
		float rust = smoothstep(0.70, 0.91, ink(uv * vec2(8.8, 15.2)) * 0.54 + 0.34 * stain + 0.24 + 0.16 * grit);
		c = mix(c * 0.96 + grain * 0.85 + vertical_streak * 0.04, vec3(0.54, 0.35, 0.24), rust * 0.26);
		ambient = 1.02 - down * 0.24;
		bounce += vec3(0.026, 0.024, 0.028) * (1.0 - down);
	} else if (finish == 4) {
		// Window glass: Fresnel sky reflection + bright cloud reflection diagonal streak
		float band = smoothstep(0.20, 0.62, ink(vec2(p.x + p.z, p.y * 2.3) * 0.52));
		float sheen = pow(1.0 - abs(dot(VIEW, NORMAL)), 2.8);
		c = mix(c * 0.58, vec3(0.52, 0.66, 0.79), 0.34 * band + 0.30 * sheen) + grain * 0.42;
		ambient = 0.94;
		bounce += vec3(0.012, 0.018, 0.030);
		diffuse = 0.38;
	} else if (finish == 5) {
		// Warm translucent shoji / frosted glass / orb lamps
		c += grain * 0.30;
	} else if (finish == 8) {
		// Natural earth, mossy woodland ballast, subterranean cavern rock & cove beach sand:
		// True linear vertex color (NO double-gamma blowout, NO concrete sidewalk grid lines!)
		vec3 rc = lin_col;
		float macro_r = ink(uv * 0.42) - 0.5;
		float med_r = ink(uv * 2.15) - 0.5;
		float fine_r = near_mask > 0.01 ? near_mask * (0.075 * (ink(uv * 16.5) - 0.5) + 0.045 * (ink(uv * 54.0) - 0.5)) : 0.0;
		rc *= (1.0 + 0.24 * macro_r + 0.16 * med_r + fine_r);
		float moss_r = smoothstep(0.56, 0.86, ink(uv * 0.95 + vec2(3.1, -2.4))) * (1.0 - smoothstep(0.45, 0.72, dot(rc, vec3(0.3, 0.5, 0.2))));
		rc = mix(rc, rc * vec3(0.76, 0.98, 0.68), moss_r * 0.28);
		float under = smoothstep(0.10, 0.85, -n.y);
		rc *= (1.0 - under * 0.22);
		c = clamp(rc, vec3(0.015), vec3(0.86));
		diffuse = 0.74;
	} else if (finish == 7) {
		// Painted cloth (noren), enamel signs, ping-pong surface: rich velvety matte pigment
		float weave = (ink(uv * 64.0) - 0.5) * near_mask * 0.03;
		c = c * 1.01 + grain * 0.45 + weave;
		ambient = 1.03 - down * 0.16;
		bounce += vec3(0.045, 0.040, 0.032) * clamp(lum, 0.2, 0.85);
		diffuse = 0.52;
	} else {
		// Timber / cedar siding / beams: dual-frequency directional wood fibre + close-up pores
		vec2 flow = uv * vec2(14.0, 0.55);
		float fibre = ink(flow + grit * 0.15) - 0.5;
		float pores = (ink(flow * vec2(4.27, 1.74) + 0.57 * fibre) - 0.5) * near_mask;
		c += grain * 0.65 + 0.056 * fibre + 0.028 * pores;
		ambient = 1.01 + 0.06 * sun_face - down * 0.25;
		bounce *= 0.64;
	}

	if (finish == 8) {
		ALBEDO = c;
		EMISSION = c * (cape_time == 2 ? 0.02 : 0.045);
		lamp_weight = vec3(diffuse);
		ROUGHNESS = 0.965;
		if(is_old_cove){
			vec4 rail=rail_earth(p,n,d);
			float sunlight=cape_time==2?.023:(cape_time==1?.213:.379);
			ALBEDO=mix(ALBEDO,rail.rgb,rail.a);
			EMISSION=mix(EMISSION,rail.rgb*sunlight,rail.a);
			lamp_weight=mix(lamp_weight,vec3(.84),rail.a);
			SPECULAR=.5*(1.-rail.a);
			vec3 rock_pt=p-vec3(-212.,0.,146.);
			// Only the outward skin exposed by the western extension.
			// No tints inside the cave, no horizon card or plaster over a gap.
			if(rock_pt.x < -318.5 && rock_pt.z>126. && rock_pt.z<205.){
				float west_fall=(1.-smoothstep(-327.5,-318.55,rock_pt.x))*smoothstep(126.,139.,rock_pt.z)*(1.-smoothstep(195.,205.,rock_pt.z));
				float face_west=smoothstep(-.05,.56,-n.x+.26*abs(n.z))*(1.-smoothstep(.61,.88,abs(n.y)));
				float mass=ink(vec2(rock_pt.x*.043+rock_pt.z*.115,rock_pt.y*.093-.032*rock_pt.z));
				float beach_veil=ink(rock_pt.zy*vec2(.61,1.173)-rock_pt.x*.216+mass*.93);
				float ledge_line=ink(vec2(rock_pt.z*.209+rock_pt.x*.155,rock_pt.y*1.32+mass*3.6+rock_pt.z*.32-.17*rock_pt.x));
				float flake=ink(vec2(rock_pt.z*2.42+rock_pt.x*1.38,rock_pt.y*3.95-.6*rock_pt.x)+ledge_line*.57);
				float chalk=smoothstep(.207,.91,.45*mass+.216*beach_veil+.227*ledge_line+.116*flake);
				vec3 worn_rock=mix(vec3(.205,.216,.189),vec3(.462,.414,.315),chalk);
				float cut=1.-smoothstep(.062,.256,ledge_line+.055*(flake-.5));
				worn_rock*=1.-.224*cut;
				float green_rim=smoothstep(13.4,21.5,rock_pt.y+4.7*(beach_veil-.5)+5.*(mass-.5)) * smoothstep(-.04,.62,n.y+.6*mass-.27);
				worn_rock=mix(worn_rock,vec3(.201,.273,.111)*(.84+.24*mass+.15*flake),green_rim);
				float tide=1.-smoothstep(.18,1.96,rock_pt.y+.35*(flake-.51)+.8*(mass-.45));
				vec3 tide_rock=worn_rock*mix(vec3(1.),vec3(.46,.587,.628),tide);
				float mantle=west_fall*face_west;
				ALBEDO=mix(ALBEDO,tide_rock,mantle*.699);
				EMISSION=mix(EMISSION,tide_rock*sunlight*.458,mantle*.77);
			}
			// The five fixed wall lights and the still pool occur only in the side
			// chamber. This is a local pigment pass; no screen read, TIME or new lights.
			if (rock_pt.x > -287.0 && rock_pt.x < -265.0 && rock_pt.y > 6.62 && rock_pt.y < 14.40 && rock_pt.z > 157.20 && rock_pt.z < 168.92) {
			    vec3 cdl0 = rock_pt - vec3(-283.711, 11.409, 162.223);
			    vec3 cdl1 = rock_pt - vec3(-280.506, 11.027, 161.470);
			    vec3 cdl2 = rock_pt - vec3(-276.707, 10.498, 161.110);
			    vec3 cdl3 = rock_pt - vec3(-272.649,  9.994, 161.445);
			    vec3 cdl4 = rock_pt - vec3(-268.700,  9.489, 162.427);
			    float cd_d2 = min(min(dot(cdl0,cdl0),dot(cdl1,cdl1)), min(dot(cdl2,cdl2),min(dot(cdl3,cdl3),dot(cdl4,cdl4))));
			    float cd_lens = exp(-cd_d2 * 1.58) + 0.28 * exp(-cd_d2 * 0.48);
			    EMISSION += vec3(0.089,0.046,0.016) * cd_lens * (0.70 + 2.8 * c.r);
			    // Exact 7 m horizontal triangles and the small authored reflection flecks
			    // 6-11 mm above them. Do not recolor the stone bank, shore, or ground.
			    bool cd_surface = abs(rock_pt.y - 7.0) < 0.0016 && n.y > 0.9999 && lin_col.b > lin_col.r;
			    bool cd_broken = rock_pt.y > 7.005 && rock_pt.y < 7.012 && abs(n.y) > 0.9999;
			    if ((cd_surface || cd_broken) && rock_pt.z > 163.90 && rock_pt.z < 167.92 && rock_pt.x > -281.94 && rock_pt.x < -269.76) {
			        vec3 cd_eye = normalize(CAMERA_POSITION_WORLD - rock_pt);
			        float cd_rim = pow(1.0 - clamp(abs(cd_eye.y),0.0,1.0), 2.2);
			        float cd_fine = ink(rock_pt.xz * vec2(14.1,2.5) + vec2(0.19,1.2));
			        float cd_wide = ink(rock_pt.xz * vec2(3.7,0.72));
			        float cd_weight = smoothstep(0.026,0.058,lin_col.g);
			        float cd_crest = smoothstep(0.51,0.87,cd_fine*0.68 + cd_wide*0.32);
			        float cd_x = rock_pt.x + (cd_fine - 0.5)*0.21;
			        float cd_delta = min(abs(cd_x+280.506), min(abs(cd_x+276.707),abs(cd_x+272.649)));
			        float cd_gold = exp(-cd_delta*cd_delta*5.1)*(0.13 + 0.78*cd_crest);
			        vec3 cd_water = mix(vec3(0.004,0.010,0.014),vec3(0.014,0.033,0.038),cd_weight);
			        cd_water *= 0.72 + 0.34*cd_fine + 0.28*cd_wide;
			        cd_water += vec3(0.015,0.027,0.033) * (cd_rim + 0.42*cd_crest);
			        cd_water += vec3(0.119,0.065,0.026) * cd_gold;
			        if (cd_broken) {
			            cd_water += vec3(0.148,0.086,0.039) * (0.23 + cd_fine) * smoothstep(0.036,0.19,lin_col.r);
			        }
			        ALBEDO = lin_col * 0.41;
			        EMISSION = cd_water;
			        lamp_weight = vec3(0.16);
			        ROUGHNESS = 0.36;
			    }
			}
		}
	} else {
		float fade = 0.16 * smoothstep(13.0, 86.0, d);
		vec3 base = mix(c * ambient * vec3(0.985, 0.958, 0.940), vec3(0.82, 0.885, 0.942), fade);
		vec3 lift = bounce + base * vec3(0.048, 0.035, 0.022);

		if (finish == 5) {
			if (cape_time == 0) {
				lift += vec3(0.08, 0.075, 0.06);
			} else if (cape_time == 1) {
				base = mix(base, vec3(0.98, 0.85, 0.56), 0.48);
				lift = vec3(0.52, 0.40, 0.18);
			} else {
				base = mix(base, vec3(1.0, 0.90, 0.58), 0.78);
				lift = vec3(0.90, 0.76, 0.38);
			}
		} else {
			if (cape_time == 1) {
				lift *= vec3(0.85, 0.66, 0.56);
			}
			if (cape_time == 2) {
				lift *= vec3(0.18, 0.227, 0.303);
			}
		}

		ALBEDO = base;
		EMISSION = lift;
		lamp_weight = vec3(diffuse);
		ROUGHNESS = 0.965;

	}
	if (cove_layer>0) {
		vec4 patina=cove_pigment(p,n,lin_col);
		if (patina.a>.001) {
			float sun=cape_time==2?.022:(cape_time==1?.188:.344);
			if (cove_layer==5) sun*=1.04;
			ALBEDO=mix(ALBEDO,patina.rgb,patina.a);
			EMISSION=mix(EMISSION,patina.rgb*sun,patina.a);
			lamp_weight=mix(lamp_weight,vec3(.838),patina.a);
			SPECULAR=.0;
		}
	}
}

void light() {
	float cosine = max(dot(NORMAL, LIGHT), 0.0);
	float tone = 0.66 * cosine + 0.34 * smoothstep(0.052, 0.51, cosine);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (lamp_weight / PI) * tone;
}
