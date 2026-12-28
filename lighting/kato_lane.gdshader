shader_type spatial;
render_mode cull_disabled, specular_disabled;

// Daylight wash on lime, split stone, grey-blue kawara and swept pale cement.
// Only the local alley mesh uses this palette. No photo textures are sampled.
uniform int finish = 0;
uniform int cape_time = 0;
varying vec3 p;
varying vec3 n;
varying vec3 dye;
float hash(vec2 q) {
    vec3 r = fract(vec3(q.xyx) * vec3(.1019,.1137,.1099));
    r += dot(r,r.yzx + 21.71);
    return fract((r.x + r.y) * r.z);
}
float noise2(vec2 q) {
    vec2 cell = floor(q), f = fract(q);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(cell),hash(cell+vec2(1.,0.)),f.x),
               mix(hash(cell+vec2(0.,1.)),hash(cell+1.),f.x),f.y);
}
void vertex() {
    n = normalize(MODEL_NORMAL_MATRIX*NORMAL);
    p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
    dye = COLOR.rgb;
}
void fragment() {
    vec2 uv=abs(n.y)>.65?p.xz:vec2(dot(p.xz,vec2(n.z,-n.x)),p.y);
    vec3 c = dye;
    float d=length(VERTEX);
    float near=1.-smoothstep(10.,31.,d);
    float stain=noise2(.674*uv)-.5;
    float grain=noise2(uv*3.46)-.50;
    float fine=0.;
    if(near>.02)fine=near*(noise2(uv*41.7)-.50);
    float change=.146*stain+.087*grain+.076*fine;
    if(finish==0){
        float wood=noise2(uv*vec2(38.,1.52)+stain*.73);
        c*=1.+(.27*wood-.14)*near;
        c+=vec3(.019,.016,.014);
    }else if(finish==1){
        c*=1.06+.12*grain;
        c+=vec3(.016,.019,.028);
    }else if(finish==4){
        c=mix(c,vec3(.429,.603,.72),.13);
        c+=vec3(.023,.026,.036);
    }else if(finish==9){
        vec2 cell=uv*vec2(1.36,2.43);
        cell.x+=.50*mod(floor(cell.y),2.)+.032*grain;
        float tint=hash(floor(cell));
        vec2 seam=abs(fract(cell)-.5);
        float edge=smoothstep(.432,.492,max(seam.x,seam.y)+.038*grain);
        c*=.95+.29*tint-.29*edge*near;
        change+=.19*grain;
    }else if(finish==8){
        c*=1.025;
        // The curb stays a narrow service drain, not twin black tram rails.
        // Grey sediment between occasional short runs of cast-iron grating.
        if (p.x < -46. && p.x > -98. && p.z > -26.3 && p.z < -4.2) {
            float wet=1.-smoothstep(.164,.38,dot(dye,vec3(.24,.66,.10)));
            float t=-p.x + .39*(-p.z) + max(.0,-16.-p.z)*.70;
            float ash=.54+.17*noise2(vec2(t*.73,.8));
            float bedding=mix(.62,1.,smoothstep(.04,.16,abs(fract(t*.39)-.53)));
            c=mix(c,vec3(.357,.346,.337),wet*ash*bedding);
        }
        float fleck=smoothstep(.38,.5,fine);
        change+=.036*fleck-.059*near*(.5+grain);
    }
    c*=1.+change;
    float high=smoothstep(.21,.8,n.y);
    float shade=1.-.22*smoothstep(.15,.93,-n.y);
    vec3 wash=mix(vec3(.975, .983,1.044),vec3(1.06,1.039,.995),high);
    c=mix(c*wash*shade,vec3(.65,.752,.838),smoothstep(16.,152.,d)*.18);
    ALBEDO=clamp(c,vec3(.001),vec3(1.));
    EMISSION=(vec3(.013,.017,.025)+.039*c)*(cape_time==2?.19:1.);
    // Soft port skylight in the shade of deep cedar eaves.
    if(p.x < -45. && p.x > -114. && p.z < 4. && p.z > -32. && cape_time==0) {
        if(finish==0) EMISSION+=.047*vec3(.90,.77,.74);
        if(finish==1) EMISSION+=.062*vec3(.84,.88,1.);
    }
    ROUGHNESS=.93;
}
