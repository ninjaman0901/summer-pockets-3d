shader_type spatial;
render_mode blend_mix, unshaded, cull_disabled, depth_draw_never;
uniform int cape_time = 0;
varying vec3 patch_pos;
varying float fill;
void vertex(){
	patch_pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
	fill = clamp((COLOR.r-.037)/.124,0.,1.);
}
void fragment(){
	vec2 p = patch_pos.xz + vec2(514.,-259.);
	float t = TIME;
	float reach = 1.-smoothstep(11.,31.,length(VERTEX));
	float bow = sin(p.y*3.83 + p.x*1.37 + .64*t);
	float pulse = sin(p.x*6.91 + .63*bow + 1.73*t);
	float r1 = sin(17.21*p.x + 3.84*p.y + 1.17*bow + .37*pulse + 2.97*t);
	float r2 = sin(12.63*p.x - 11.74*p.y + .86*bow + 2.31*t);
	float fleck = smoothstep(1.44,1.96,r1 + .91*r2 + .19*pulse)*reach;
	float sky = clamp(.47 + .26*bow + .15*pulse + .081*r2 + .071*r1,0.,1.);
	float eye = 1.-clamp(abs(dot(NORMAL,VIEW)),0.,1.);
	float reflectance = .16 + .55*eye*eye;
	vec3 water = mix(vec3(.099,.371,.291),vec3(.014,.186,.183),fill);
	vec3 canopy = mix(vec3(.054,.192,.094),vec3(.404,.712,.746),smoothstep(.22,.86,sky));
	vec3 ink = mix(water,canopy,reflectance)+vec3(.46,.53,.48)*fleck;
	// No screen grab, depth texture, or animated displacement at the bank.
	if(cape_time==1)ink = ink*vec3(1.07,.725,.583) + vec3(.07,.026,.013);
	if(cape_time==2)ink = ink*vec3(.12,.18,.27);
	ALBEDO = ink;
	ALPHA = smoothstep(.046,.274,fill)*(.28+.14*fill+.22*eye+.24*fleck);
}
