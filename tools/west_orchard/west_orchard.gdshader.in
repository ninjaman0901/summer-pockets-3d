shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
// I: solid-depth cutouts; shared light presets, no billboard or screen texture.
// 0 timber, 1 shoots, 2 mikan fruit, 3 granite, 4 low ground cover.
uniform int surface_kind = 0;
uniform int cape_time = 0;
uniform sampler2D orchard_atlas : source_color, filter_linear_mipmap, repeat_disable;
varying vec3 wp;
float ihash(vec2 p) {
 vec3 v = fract(p.xyx * vec3(.123, .143, .157));
 v += dot(v, v.yzx + 31.81);
 return fract(v.y * (v.x + v.z));
}
float pigment(vec2 p){
 vec2 i = floor(p), f = fract(p);
 f=f*f*(3.-2.*f);
 return mix(mix(ihash(i),ihash(i+vec2(1.,0.)),f.x),mix(ihash(i+vec2(0.,1.)),ihash(i+1.),f.x),f.y);
}
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
 vec3 c=COLOR.rgb;
 float d=length(VERTEX);
 float fine=1.-smoothstep(7.,27.,d);
 vec3 p=wp+vec3(383.,-6.,-168.);
 float fill=.12;
 if(surface_kind==1 || surface_kind==4){
  vec4 ink=texture(orchard_atlas,UV);
  if(ink.a<mix(.409,.286,smoothstep(30.,103.,d))) discard;
  c*=ink.rgb;
  // Retain a gently rounded crown normal across the folds and on its reverse.
  vec3 top=(VIEW_MATRIX*vec4(.08,.988,.124,0.)).xyz;
  NORMAL=normalize(mix(NORMAL,top,.53));
  c=mix(c,vec3(.13,.274,.178),.132*smoothstep(49.,196.,d));
  fill=.165;
 } else {
  if(!FRONT_FACING) NORMAL=-NORMAL;
  vec2 k=vec2(p.x*.797+p.z, p.y+.133*p.z);
  if(surface_kind==0){
   float strip=pigment(k*vec2(17.,2.69));
   float ridge=pigment(k*vec2(64.,10.)+.42*strip);
   float old=pigment(k*vec2(4.14,5.82));
   c*=.82+.286*strip+.132*fine*(ridge-.36);
   c=mix(c,c*vec3(.73,1.12,.73),.56*smoothstep(.698,.916,old+.08*strip));
  } else if(surface_kind==2){
   float spot=pigment(k*230.);
   c*=1.+fine*.126*(spot-.46);
   fill=.179;
  } else if(surface_kind==3){
   vec2 grain=p.xz+vec2(.73,.41)*p.y;
   float vein=pigment(grain*6.7);
   float chip=pigment(31.*grain+vein);
   c*=.87+.22*vein+.19*fine*(chip-.31);
   c+=vec3(.078,.076,.059)*smoothstep(1.12,1.43,vein+.62*chip);
  }
 }
 fill*=cape_time==0?1.:(cape_time==1?.54:.085);
 ALBEDO=c;
 EMISSION=c*fill;
 ROUGHNESS=.94;
}
