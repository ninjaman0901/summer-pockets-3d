shader_type spatial;
render_mode cull_disabled, specular_disabled;

// The swatches are deliberately authored as display RGB (no source_color hint).
// All coordinates are in the original H_Tile / H_Blue local metres.
uniform vec3 pigment = vec3(.6);
uniform vec3 boards = vec3(.4,.3,.24);
uniform int type_id = 0;
uniform int wall_style = 0;
uniform float height_m = 3.56;
uniform float shift = 0.0;
varying vec3 pos_m;
varying vec3 face_n;
varying vec3 trim_rgb;

float fleck(vec2 co) {
    vec3 v=fract(co.xyx*vec3(.1231,.1172,.1428));
    v+=dot(v,v.yzx+33.17);
    return fract((v.x+v.y)*v.z);
}
float wash(vec2 co) {
    vec2 a=floor(co);
    vec2 b=fract(co);
    b=b*b*(3.0-2.0*b);
    return mix(mix(fleck(a),fleck(a+vec2(1.,0.)),b.x),
               mix(fleck(a+vec2(0.,1.)),fleck(a+vec2(1.)),b.x),b.y)-.5;
}
float seam(float s, float half_width, float aa) {
    float gap=abs(fract(s+.5)-.5);
    return (1.-smoothstep(half_width,half_width+clamp(aa,.004,.19),gap))*(1.-smoothstep(.055,.30,aa));
}
void vertex() {
    pos_m=VERTEX;
    face_n=NORMAL;
    trim_rgb=COLOR.rgb;
}
void fragment() {
    vec3 p=pos_m;
    vec3 c=pigment;
    float u=abs(face_n.x)>.6?p.z:p.x;
    vec2 st=abs(face_n.y)>.7?p.xz:vec2(u,p.y);
    vec2 pixel=fwidth(st);
    float near_detail=1.-smoothstep(6.,28.,length(VERTEX));
    vec2 seed=vec2(shift,shift*.37);
    float soft=wash(st*vec2(1.65,1.23)+seed);
    float fine=wash(st*vec2(27.7,32.3)+seed)*near_detail;
    float splatter=wash(st*vec2(4.87,.72)+seed);
    if (type_id==1 || type_id==10) {
        // Lime above a rain board, a boarded upper storey or a weathered
        // lower storey. The joint lines use the original storey dimensions.
        bool lower=p.y<3.21;
        bool clad=type_id==1 && ((wall_style==1 && lower) || (wall_style==2 && !lower) || wall_style==3);
        if (clad) {
            bool upright=wall_style==3 || wall_style==2;
            float line=upright?u/.177:(p.y-1.036)/.158;
            float px=upright?pixel.x/.177:pixel.y/.158;
            float plank=fleck(vec2(floor(line),shift))-.5;
            float fibre=wash(st*(upright?vec2(56.,1.56):vec2(1.57,56.))+seed);
            float hem=seam(line,.021,px);
            c=boards*(1.+plank*.131+fibre*.143*near_detail+soft*.088-hem*.219);
            c+=vec3(.04,.043,.048)*smoothstep(.08,.47,splatter);
        } else {
            c*=1.+soft*.069+fine*.053+splatter*.049;
        }
        if (type_id==1) {
            float shelter=1.-smoothstep(0.,.66,height_m-p.y);
            float foot=1.-smoothstep(.95,1.40,p.y+.084*splatter);
            c*=1.-shelter*.14-foot*.096;
        }
    } else if (type_id==2) {
        // A single course of individually cut, damp-footed field stone.
        float s=(u+shift)*1.69+.067*soft;
        float edge=seam(s,.013,pixel.x*1.69);
        c*=1.+.172*(fleck(vec2(floor(s),11.))-.5)+soft*.145+fine*.179-edge*.265;
        c=mix(c,c*vec3(.69,.79,.70),1.-smoothstep(.025,.26,p.y+.093*splatter));
    } else if (type_id==3 || type_id==4) {
        vec2 f=type_id==3?vec2(1.83,52.8):vec2(54.3,1.79);
        c*=1.+.117*soft+.092*splatter+.155*wash(st*f+seed)*near_detail;
        c+=vec3(.026,.025,.022)*smoothstep(.06,.39,splatter);
    } else if (type_id==5) {
        float tile=fleck(floor((p.xz+vec2(3.30,.23))*vec2(3.94,3.584))+seed)-.5;
        c*=1.+.086*soft+.087*tile+.041*fine;
    } else if (type_id==6) {
        // Preserve each opening and the real transom. Replace the cyan
        // stripes with a softer sky wash over shaded inner glass.
        float high=p.y>3.?smoothstep(3.7,5.15,p.y):smoothstep(.54,2.50,p.y);
        float ripple=wash(vec2(1.94*u+.07*p.y,p.y*.68)+seed);
        c*=.79+.255*high+.095*ripple;
        c+=vec3(.023,.037,.047)*smoothstep(.09,.40,soft+high*.21);
    } else if (type_id==7) {
        float rim=smoothstep(.357,.383,p.y)-smoothstep(.402,.415,p.y);
        c*=.90+.10*rim+.13*fine+.097*soft;
        if (p.x>.0) c=mix(c,vec3(.48,.43,.367),.36);
    } else if (type_id==8) {
        if (p.x>0.) c=mix(c,vec3(.93,.82,.635),.43);
    } else if (type_id==9) {
        c=trim_rgb*(1.+.068*soft+.075*fine);
    } else {
        c*=1.+.095*soft+.072*fine;
    }
    c=clamp(c,vec3(.018),vec3(.965));
    ALBEDO=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
    ROUGHNESS=.916;
}
