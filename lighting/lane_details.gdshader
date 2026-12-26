shader_type spatial;
render_mode cull_disabled, specular_disabled;

// sRGB compatibility lighting needs the correct input colour space for
// the linear vertex paints. The tiny mineral flecks recede by 12 m.
uniform bool mineral = false;
varying vec3 local;
varying vec3 ink;

void vertex() {
    local = VERTEX;
    vec3 c = COLOR.rgb;
    vec3 rgb = mix(c*12.92, 1.055*pow(c,vec3(1.0/2.4))-.055,step(vec3(.0031308),c));
    ink = OUTPUT_IS_SRGB ? rgb : c;
}

void fragment() {
    vec3 c = ink;
    if (mineral) {
        float near = 1.0-smoothstep(3.0,12.0,length(VERTEX));
        vec3 grit = fract(floor(local*vec3(40.0,9.0,39.0))*vec3(.1489,.1217,.1013));
        grit += dot(grit, grit.yzx + 23.81);
        float sand = fract((grit.x+grit.y)*grit.z)-.5;
        c *= (OUTPUT_IS_SRGB ? .788 : .595) * (1.0+sand*.097*near);
    }
    ALBEDO = c;
    ROUGHNESS = .95;
}
