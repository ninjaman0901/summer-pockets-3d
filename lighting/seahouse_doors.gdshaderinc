// Hm64-66 only: native ground, last metres from the actual BeachRoad edge.
// No additional sampler or mesh. No tint beyond the front wall or under houses.
vec3 seahouse_toes(vec3 pos, vec3 base_turf) {
    vec2 q=pos.xz;
    if (q.x < -108.1 || q.x > -86.95 || q.y < -205.99 || q.y > -199.02) return base_turf;
    vec4 lot=q.x < -101.6 ? vec4(-105.6100,-1.3100,0.2570,0.4110) : (q.x < -93.6 ? vec4(-97.6100,0.7400,-0.3410,0.4370) : vec4(-89.6100,1.4200,0.3590,0.3920));
    float mouth=q.x < -101.6 ? -205.7390 : (q.x < -93.6 ? -205.0600 : -205.0440);
    float v=clamp((q.y-mouth)/(-199.215-mouth),0.,1.);
    float arch=sin(v*3.141592654);
    float path=lot.x+lot.y*(1.-v*v*(3.-2.*v))+lot.z*arch*arch;
    if (abs(q.x-path)>1.0) return base_turf;
    vec4 grain=texture(brush,q*.112+vec2(.47,.16));
    vec4 mineral=texture(brush,q*.474+vec2(.3,.61));
    float side=q.x-path+.089*(mineral.g-.5)+.064*(grain.b-.5)+.03*sin(3.6*q.y+q.x);
    float radius=lot.w*(1.+.095*sin(q.y*1.7+lot.x)+.18*(1.-arch));
    float grit=.105*(grain.b-.5)+.132*(mineral.b-.5)+.079*(mineral.a-.5);
    float weight=1.-smoothstep(.38*radius,1.54*radius,abs(side)+.13*(mineral.r-.5));
    weight*=smoothstep(mouth-.204,mouth+.039,q.y)*(1.-smoothstep(-199.275,-199.033,q.y));
    float fringe=smoothstep(.048,.34,weight)*(1.-smoothstep(.36,.85,weight));
    vec3 edge=mix(base_turf,vec3(.303,.300,.185)+grit*.5,.41*fringe);
    vec3 dust=mix(vec3(.329,.281,.185),vec3(.504,.439,.323),.62*weight+.29*grain.r)+grit;
    return mix(edge,dust,weight*(.73+.17*grain.a));
}
