shader_type spatial;
render_mode cull_disabled,blend_add,unshaded,depth_draw_never,shadows_disabled,fog_disabled;
uniform int cape_time=0;
uniform bool mote=false;
varying vec3 p;
void vertex(){
    p=VERTEX;
    if(mote){
        VERTEX+=vec3(sin(TIME*.241+p.y*4.5),sin(TIME*.291+p.z*4.4),cos(TIME*.216+p.x*2.13))*.025;
    }
}
void fragment(){
    float x=p.x-4.426;
    float q=p.z+.185*x;
    float u=min(abs(q+9.16),abs(q+5.57))/(.946+.127*x);
    float h=p.y-10.868+.579*x;
    float limit=smoothstep(4.477,5.63,p.x)*(1.-smoothstep(9.031,10.683,p.x))*smoothstep(8.04,8.367,p.y);
    float bloom=exp(-1.81*u*u-.961*h*h);
    float stripe=.888+.066*sin(30.*h+u)+.033*cos(8.33*h+u);
    float mask=1.-smoothstep(.86,1.27,abs(h));
    vec3 color=cape_time==1 ? vec3(1.,.589,.336):vec3(.989,.853,.684);
    ALBEDO=color;
    float daylight=cape_time==2?.103:1.;
    ALPHA=daylight*(mote ? .411*limit*bloom : .053*mask*limit*stripe*bloom);
}
