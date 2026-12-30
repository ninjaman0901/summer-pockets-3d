/* B14. Only set on a duplicate of the last HeadlandFootpath material.
   The two branches retain their original physical ground, and the lower
   SandSlip remains completely independent of this upper surface. */
uniform bool keeper_corner = false;
vec4 keeper_approach(vec2 q, vec3 old, float proximity) {
    vec2 d=q-vec2(-52.0,307.4);
    float s=dot(d,vec2(-.754,.656));
    float crossway=dot(d,vec2(.656,.754));
    // Coordinates measured against the actual curved headland trace.
    float axis=mix(-.20,.69,smoothstep(-.6,3.86,s))-.25*smoothstep(5.4,10.5,s)-.47*smoothstep(12.2,14.77,s);
    axis-=.24*smoothstep(4.,10.8,s);
    float v=crossway-axis;
    float peb=grain(q*4.07)-.5;
    float mist=grain(q*.942)-.5;
    float grit=grain(q*26.1)-.5;
    float salt=grain(q*57.4)-.5;
    float rough=.087*peb+.054*mist+(.131*grit+.073*salt)*proximity;
    float gravel=smoothstep(5.52,8.01,s+.61*peb+.91*mist+.37*grit);
    float crack=abs(v-.27-.083*sin(s*1.22)-.083*peb-.14*mist-.04*grit);
    float fissure=(1.-smoothstep(.006,.032,crack))*smoothstep(.33,1.83,s);
    float moss=(1.-smoothstep(.025,.068,crack))*smoothstep(.58,.91,grain(q*6.7));
    vec3 grey=vec3(.389,.386,.385)+rough-.18*fissure;
    grey=mix(grey,vec3(.183,.250,.075),moss*.79);
    vec3 dust=vec3(.592,.517,.376)+.98*rough+.063*mist;
    dust+=.025*sin(s*27.+mist*5.)*(.4+peb);
    float half_w=mix(1.344,.624,smoothstep(2.1,9.5,s))+.072*sin(s*1.08+.53);
    float taper=abs(v)-half_w-.31*mist-.225*peb-.082*grit-.037*salt;
    float verge=smoothstep(-.087,.152,taper)*smoothstep(1.77,3.7,s);
    vec3 turf=mix(vec3(.105,.232,.036),vec3(.194,.324,.066),grain(q*3.12))+.74*rough;
    vec3 result=mix(mix(grey,dust,gravel),turf,verge);
    float use=smoothstep(301.16,304.35,q.y);
    return vec4(mix(old,result,use),1.-step(.92,verge));
}
