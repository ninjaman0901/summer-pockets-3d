shader_type spatial;
render_mode cull_disabled, specular_disabled;
varying vec3 p;
void vertex(){p=VERTEX;}
void fragment(){
    float h=p.y-4.05;
    float s=(p.z-192.)*1.07;
    vec2 lattice=vec2(s+h,s-h)*1.06;
    vec2 f=abs(fract(lattice)-.5);
    float joint=smoothstep(.44,.495,max(f.x,f.y));
    float tone=fract(sin(dot(floor(lattice),vec2(31.2,57.7)))*319.3);
    vec3 cement=vec3(.43,.445,.44)*(.92+.145*tone);
    float grain=sin(p.z*12.2+h*.78)*.019 + sin(p.z*47.31)*.009;
    ALBEDO=(cement+grain)*(1.-.32*joint)*mix(.73,1.,smoothstep(0.,.9,h));
    ROUGHNESS=.94;
}
