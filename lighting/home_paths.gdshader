shader_type spatial;
render_mode specular_disabled, diffuse_burley;
varying vec3 w;
float line_dist(vec2 p,vec2 a,vec2 b) {
 vec2 r=b-a;
 return length((p-a)-r*clamp(dot(r,p-a)/dot(r,r),0.0,1.0));}
float hash(vec2 p){
 return fract(11473.3*sin(dot(p,vec2(1.633,16.87))));}
void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;}
void fragment(){
 vec2 p=w.xz;
 float d=50.0;
 d=min(d,line_dist(p,vec2(-308.000,70.000),vec2(-318.000,69.400)));
 d=min(d,line_dist(p,vec2(-318.000,69.400),vec2(-326.000,68.500)));
 d=min(d,line_dist(p,vec2(-326.000,68.500),vec2(-331.000,69.200)));
 d=min(d,line_dist(p,vec2(-331.000,69.200),vec2(-335.000,71.000)));
 d=min(d,line_dist(p,vec2(-335.000,71.000),vec2(-338.300,73.000)));
 d=min(d,line_dist(p,vec2(-338.300,73.000),vec2(-341.800,75.450)));
 d=min(d,line_dist(p,vec2(-341.800,75.450),vec2(-345.000,76.250)));
 d=min(d,line_dist(p,vec2(-345.000,76.250),vec2(-356.000,76.210)));
 d=min(d,line_dist(p,vec2(-356.000,76.210),vec2(-367.610,76.200)));
 d=min(d,line_dist(p,vec2(-341.800,75.450),vec2(-339.000,76.200)));
 d=min(d,line_dist(p,vec2(-339.000,76.200),vec2(-335.610,76.250)));
 d=min(d,line_dist(p,vec2(-33.200,31.580),vec2(-33.270,30.240)));
 d=min(d,line_dist(p,vec2(-33.270,30.240),vec2(-33.540,29.000)));
 d=min(d,line_dist(p,vec2(-33.540,29.000),vec2(-33.190,28.000)));
 d=min(d,line_dist(p,vec2(-33.190,28.000),vec2(-32.720,27.000)));
 d=min(d,line_dist(p,vec2(-32.720,27.000),vec2(-32.160,25.180)));
 d=min(d,line_dist(p,vec2(-32.160,25.180),vec2(-32.440,23.200)));
 d=min(d,line_dist(p,vec2(-32.440,23.200),vec2(-32.500,22.720)));
 float grain=hash(floor(p*35.))*0.091;
 d+=.076*sin(.79*p.x-.7*p.y)+.052*cos(2.67*p.x+3.7*p.y)+grain;
 if(d>1.05){discard;}
 float band=smoothstep(.4,1.048,d);
 ALBEDO=mix(vec3(.407,.337,.231)-grain*.72,vec3(.211,.342,.102),band);
 ROUGHNESS=.94;
}
