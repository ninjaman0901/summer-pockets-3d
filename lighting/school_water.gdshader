shader_type spatial;
render_mode cull_disabled;

varying vec2 deck;
// Analytic, opaque water: no screen texture, separate viewport, SSR or camera.
void vertex() {
    deck = VERTEX.xz;
}

void fragment() {
    vec2 p = (deck - vec2(-29.25, 18.04)).yx;
    float t = TIME * 0.73;
    vec2 s = vec2(dot(p, vec2(0.732, 1.0)), dot(p, vec2(-1., .82)));
    float q = sin(s.x*2.75 + t) + .55*sin(s.y*5.05 - 1.5*t);
    float r = sin(s.y*2.42 + .91*t) + .53*sin(s.x*6.30 - 1.85*t);
    vec2 warp = p + vec2(q,r) * 0.029;
    float ripples = sin(warp.x*6.2 + r + t) + sin(warp.y*6.9 + q - t);
    float soft = clamp(.49 + q*.16 + r*.16,0.,1.);
    vec3 shallow = vec3(.09,.588,.742);
    vec3 sky = vec3(.389,.797,.915);
    vec3 blue = vec3(.035,.329,.622);
    float rim = max(smoothstep(4.39,5.02,abs(warp.x)),smoothstep(11.65,12.5,abs(warp.y)));
    vec3 c = mix(blue, shallow, .51+.46*soft);
    c = mix(c, blue, rim*.43);
    // Painted lane tiles refract independently of the real floating separators.
    vec2 tile = vec2(abs(mod(warp.x+.993,2.016)-1.008),abs(warp.y));
    float line = (1.-smoothstep(.043,.09,tile.x))*(1.-smoothstep(10.86,10.97,tile.y));
    float cap = (1.-smoothstep(.325,.425,tile.x))*(1.-smoothstep(.045,.092,abs(tile.y-10.91)));
    c=mix(c,vec3(.028,.246,.401),max(line,cap)*.78);
    float fresnel = pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),3.);
    c=mix(c,sky,clamp((.43+.38*soft)*fresnel,0.,.86));
    c+=vec3(.017,.041,.054)*(1.-smoothstep(.03,.19,abs(ripples)));
    float fleck = smoothstep(1.60,1.93,ripples) * smoothstep(.16,.95,soft);
    c=mix(c,vec3(.72,.895,.987),fleck*.31);
    // A deeper lap lane as seen from the timber classroom, retaining the
    // pool rim and true water underneath, not a glowing cyan sign.
    float skyview=smoothstep(11.,24.,length(VERTEX));
    c=mix(c,c*vec3(.723,.837,.959),.84*skyview);
    ALBEDO=c;
    EMISSION=c*.058;
    SPECULAR=.18;
    ROUGHNESS=.36;
}

