shader_type spatial;
render_mode specular_disabled;

// Hand-painted base colours on the mesh; all weathering is object-space.
// 0: apron, 1: granite, 2: concrete, 3: masonry.
uniform int surface = 0;
varying vec3 pebble;
varying vec3 shade;
varying vec3 local_n;

float h21(vec2 p) {
    vec3 r=fract(p.xyx*vec3(.111,.117,.131));
    r+=dot(r,r.zxy+21.59);
    return fract((r.x+r.y)*r.z);
}
float pigment(vec2 p) {
    vec2 a=floor(p);
    vec2 b=fract(p);
    b=b*b*(3.-2.*b);
    vec2 dx=vec2(1.,0.);
    return mix(mix(h21(a),h21(a+dx),b.x),mix(h21(a+dx.yx),h21(a+dx.xx),b.x),b.y);
}
float inside(vec2 p, vec2 half_sizes) {
    vec2 d=abs(p)-half_sizes;
    return 1.-smoothstep(-.11,.0,max(d.x,d.y));
}
void vertex(){
    pebble=vec3(-VERTEX.x,-VERTEX.z,VERTEX.y);
    local_n=vec3(-NORMAL.x,-NORMAL.z,NORMAL.y);
    shade=COLOR.rgb;
}
void fragment(){
    vec3 p=pebble;
    float light=local_n.z;
    float near_camera=1.-smoothstep(5.,32.,length(VERTEX));
    float detail=1.-smoothstep(3.,15.,length(VERTEX));
    vec3 c=shade;
    vec2 uv=p.xy;
    if (abs(local_n.z)<.62) {
        uv=vec2(abs(local_n.x)>abs(local_n.y) ? p.y : p.x,p.z);
    }
    vec2 grain=mat2(vec2(.923,.384),vec2(-.384,.923))*uv;
    float w=pigment(uv*2.39);
    float sand=pigment(grain*7.03);
    float chips=.5;
    float dust=.5;
    if(near_camera>.005){
        chips=mix(chips,pigment(grain*23.31),near_camera);
        dust=mix(dust,pigment(uv*92.83),detail);
    }
    float grit=.38*w+.37*sand+.16*chips+.09*dust;
    float flecks=smoothstep(.69,.8,chips);
    if(surface==1 || surface==3) {
        vec2 strata=vec2(p.x+p.y*.48,p.z-.14*p.y-.34*p.x);
        float seam=pigment(strata*vec2(2.17,5.91));
        float band=smoothstep(.26,.54,grit*.7+seam*.3+.06*light);
        c*=mix(vec3(.76,.78,.83),vec3(1.09,1.08,1.06),band);
        c*=.88+.15*sand+.11*dust;
        float vein=1.-smoothstep(.015,.067,abs(fract(strata.y*1.45+grit*.71)-.5));
        c=mix(c,vec3(.77,.74,.68),near_camera*.23*vein);
        float spray=1.-smoothstep(.11,.43,p.z+.16*(w-.51)+.12*(sand-.38));
        c*=mix(vec3(1.),vec3(.38,.53,.62),spray);
        c+=vec3(.031,.076,.060)*spray*flecks;
        c=mix(c,vec3(.34,.36,.20),smoothstep(.68,.74,grit)*.41);
    } else {
        // Late sun, openings to the sky, chalk scuffing and thin rain streaks.
        float interior=inside(p.xy-vec2(23.0,6.58),vec2(1.92,1.68))
                      +inside(p.xy-vec2(22.95,.55),vec2(1.79,1.80));
        float patina=smoothstep(.25,.50,grit);
        c*=mix(vec3(.847,.849,.835),vec3(1.012,1.014,1.024),patina);
        c*=.886+.106*dust+.084*sand+.032*flecks+.046*chips;
        if(surface==2) {
            float streak=pigment(uv*vec2(12.07,.59)+sand*.26);
            float long_stain=smoothstep(.56,.69,streak*.56+w*.22+grit*.22);
            float rim=1.-smoothstep(1.45,2.11,p.z+.12*sand-.12);
            c*=1.-.109*long_stain-.15*rim;
            // Rust concentrated at the roof edge and base, not across entire panels.
            float drip=(1.-smoothstep(.31,.68,sin(p.z*4.9)))*.29;
            float roof=1.-smoothstep(3.86,4.06,p.z);
            interior*=roof;
            c=mix(c,vec3(.432,.338,.221),(.12+.20*rim+drip)*smoothstep(.63,.75,grit+.079*long_stain));
            c*=mix(vec3(1.),vec3(.54,.61,.68),interior);
            if(light < -.74) c*=.76;
            // Sky fill over rough cast indoors; no glow in direct sunlight.
            EMISSION=c*(.12+.025*interior);
        } else {
            float ground_staining=1.-smoothstep(.11,.86,p.x-25.+(grit-.5)*.39);
            float dry=inside(p.xy-vec2(23.,3.5),vec2(3.9,5.1));
            c*=1.-.11*ground_staining*dry;
            c*=mix(vec3(1.),vec3(.967,.966,.989),smoothstep(1.,6.,p.x));
            c*=mix(vec3(1.),vec3(.48,.54,.61),interior);
            c+=vec3(.031,.024,.012)*smoothstep(.63,.72,grit);
        }
    }
    ALBEDO=c;
    ROUGHNESS=1.;
}

