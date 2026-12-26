shader_type spatial;
render_mode depth_draw_never,unshaded,fog_disabled,cull_back;
varying vec2 ground;
void vertex(){ground=VERTEX.xz;}
void fragment(){
    vec2 d=abs(ground+vec2(.046,.007))-vec2(.405,.207);
    float broad=1.-smoothstep(-.057,.161,length(max(d,vec2(0.)))+min(0.,max(d.x,d.y)));
    float foot=distance(abs(ground),vec2(.416,.225));
    ALBEDO=vec3(.069,.045,.037);
    ALPHA=.24*broad+.49*exp(-49.*foot);
}
