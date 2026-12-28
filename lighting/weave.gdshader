shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
#include "res://lighting/summer_ground.gdshaderinc"
varying vec3 w;
varying vec3 axis;
varying vec3 base;
void vertex(){
    w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    axis=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    base=COLOR.rgb;
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    vec3 n=normalize(axis);
    float rad=0.;
    vec3 g=paint_ground(w,n,base,2,rad);
    vec4 brush1=texture(brush,w.xz*.091+vec2(.27,.77));
    vec4 brush2=texture(brush,w.xz*.57+brush1.rg*.05);
    vec4 brush3=texture(brush,w.xz*.024);
    float moss=(brush1.g-.51)*.32+(brush2.g-.51)*.27+(brush3.g-.5)*.29;
    float soft=smoothstep(.19,.88,UV.x+moss*1.37);
    float hard=smoothstep(.16,.77,UV.y+moss*.84);
    vec3 trail=mix(vec3(.212,.161,.077),vec3(.443,.342,.192),clamp(.26+.45*brush1.r+.62*(brush2.a-.46),0.,1.));
    trail=mix(trail,vec3(.149,.222,.067),smoothstep(.63,.87,brush1.g+.36*brush2.g-UV.x*.24)*.56);
    vec3 earth=mix(vec3(.234,.204,.129),vec3(.475,.414,.307),.77*brush1.r+.23*brush2.a);
    float face=smoothstep(.34,.70,1.-n.y);
    vec4 strata=texture(brush,(w.xy*.4+w.zy*.53)*vec2(.08,.19)+brush1.rg*.071);
    vec3 rock=mix(vec3(.113,.105,.073),vec3(.296,.304,.213),strata.g+.45*(strata.r-.54));
    g=mix(g,rock,(.4+.4*strata.g)*face);
    g=mix(g,trail,soft*.90);
    g=mix(g,earth,hard*.93);
    g*=.97+(.071*brush2.b+.116*(brush2.r-.5));
    ALBEDO=g;
    EMISSION=g*(.024+.029*rad);
    ROUGHNESS=.978;
    SPECULAR=.18;
}
