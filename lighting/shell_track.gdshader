shader_type spatial;
render_mode specular_disabled;
varying vec2 plan;
varying vec3 pigment;

float scatter(vec2 p) {
    vec3 q = fract(p.xyx * vec3(.287, .378, .127));
    q += dot(q, q.yzx + 17.73);
    return fract((q.x + q.y) * q.z);
}
float fiber(vec2 p) {
    vec2 base=floor(p);
    vec2 a = fract(p);
    vec2 t = a*a*(3.0-2.0*a);
    return mix(mix(scatter(base),scatter(base+vec2(1,0)),t.x),
               mix(scatter(base+vec2(0,1)),scatter(base+vec2(1)),t.x),t.y);
}
void vertex() {
    pigment=COLOR.rgb;
    plan=VERTEX.xz;
}
void fragment() {
    float dist=length(VERTEX);
    float details = 1.-smoothstep(8.,34.,dist);
    float dry = fiber(plan*vec2(2.63,1.97));
    float fleck=.5;
    float grit=.5;
    if (details>.001) {
        fleck+=details*(fiber(plan*13.47)-.5);
        grit+=(1.-smoothstep(2.,15.,dist))*(fiber(plan*44.73)-.5);
    }
    float patches = smoothstep(.32,.43, dry*.66+fleck*.34);
    vec3 hue = mix(vec3(.865,.895,.891),vec3(1.019,1.018,1.043),patches);
    float dots = smoothstep(.674,.86, grit*.73+fleck*.27);
    ALBEDO = pigment*hue*(.944+.065*grit) + vec3(.043,.039,.029)*dots;
    ROUGHNESS = 1.;
}
