shader_type spatial;
render_mode cull_disabled,specular_disabled;
// The outer bend uses the same limestone paint as the old quarry, but is
// darkened by soil and full shade. No horizontal UVs on a vertical face.
uniform sampler2D bend_wash : filter_linear_mipmap,repeat_enable;
uniform int cape_time=0;
uniform bool vine=false;
varying vec3 world;
varying vec3 face;
varying vec3 dye;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    face=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    dye=COLOR.rgb;
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    vec3 c=dye;
    float shade=cape_time==2?.014:(cape_time==1?.083:.113);
    if(!vine){
        vec3 v=world;
        vec3 u=normalize(face);
        vec2 bed=vec2(v.x*.947+v.z*.278,v.y-.175*v.x+.082*v.z);
        vec4 stratum=texture(bend_wash,bed*vec2(.166,.226));
        vec4 flake=texture(bend_wash,(bed+vec2(v.z*.12,.058*v.z))*.723);
        vec4 spurs=texture(bend_wash,vec2(v.z-.16*v.x,v.y-.11*v.x)*.253);
        float exposed=smoothstep(.0,.76,u.y);
        float nick=1.13*(stratum.r-.58)+.48*(flake.r-.57)+.18*(spurs.r-.58)+.19*(stratum.b-.49);
        float stone=clamp(.089+.39*dye.r+.404*dye.b+.31*exposed+.84*nick,0.,1.);
        float damp=1.-smoothstep(4.91,6.42,world.y+stratum.g*.73);
        float leaf=dye.g+.88*(stratum.g-.50)+.48*(flake.g-.5)+.38*(spurs.g-.51)+.25*exposed-.24*nick+.15*damp;
        vec3 mineral=mix(vec3(.135,.150,.125),vec3(.480,.447,.369),stone);
        vec3 lichen=mix(vec3(.082,.142,.079),vec3(.248,.334,.128),clamp(.54*dye.b+.54*exposed+.47*nick+.31*flake.r,0.,1.));
        c=mix(mineral,lichen,smoothstep(.364,.636,leaf)*.96);
        float chalk=smoothstep(.672,.89,flake.g+.21*(stratum.b-.5))*(.25+.47*exposed);
        c=mix(c,vec3(.337,.376,.189),chalk*.61);
        c*=.894+.122*dye.b+.067*exposed-.076*damp-.126*smoothstep(.11,.69,-u.y);
        // Exposed faces recede into the same cooler soil as the lower road.
        // dye.b measures relief relative to the actual GateRoad triangles.
        // Fade pigment rather than alpha: single opaque pass with no fringes.
        float toe_light=smoothstep(-289.5,-279.5,v.x)-.73*damp;
        vec3 soil=vec3(.296,.327,.243)+vec3(.043,.035,.039)*toe_light;
        soil+=vec3(.052,.048,.041)*nick;
        float lip=smoothstep(.055,.727,dye.b+.126*nick);
        c=mix(soil,c,.029+.971*lip);
    }else{
        c=pow(max(dye,vec3(.0)),vec3(.75));
        shade*=1.59;
    }
    ALBEDO=c;
    EMISSION=c*shade;
    SPECULAR=0.;
    ROUGHNESS=.986;
}
