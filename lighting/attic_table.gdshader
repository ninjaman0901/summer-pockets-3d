shader_type spatial;
render_mode cull_disabled, unshaded, fog_disabled;

// A tiny window-lit still life. All light fields are in desk coordinates;
// rotating the camera does not move the contacts, patina or painted grain.
uniform int finish=0;
uniform int cape_time=0;
varying vec3 at;
varying vec3 rim;
varying vec3 eye;
varying vec3 coat;

vec3 ink_srgb(vec3 c){
    return mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666667))-.055,step(vec3(.0031308),c));
}
float hash2(vec2 uv){
    vec3 a=fract(uv.xyx*vec3(.1081,.1031,.0982));
    a+=dot(a,a.yxz+19.19);
    return fract((a.x+a.y)*a.z);
}
float wash(vec2 uv){
    vec2 f=fract(uv),i=floor(uv);f*=f*(3.-2.*f);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),f.x),f.y);
}
float panel(vec2 p, vec2 b, float r){
    vec2 d=abs(p)-b+r;
    return min(0.,max(d.x,d.y))+length(max(vec2(0.),d))-r;
}
float segment(vec2 p, vec2 a, vec2 b){
    vec2 f=b-a;
    return length(p-a-f*clamp(dot(p-a,f)/dot(f,f),0.,1.));
}
vec2 journal(vec2 p){
    vec2 a=p-vec2(-.241,.098);
    return vec2(.9444*a.x+.32877*a.y,.9444*a.y-.32877*a.x);
}
// Scale-dependent soft occlusion under each grounded object.
// These are projections, not painted copies of the visible forms.
float contact(vec2 p){
    vec2 d=p-vec2(.139,.101);
    float a=panel(d,vec2(.110,.084),.003);
    float b=panel(d+vec2(.055,.011),vec2(.152,.084),.039);
    float c=panel(d+vec2(.032,.003),vec2(.136,.084),.012);
    vec2 u=journal(p+vec2(.012,.001));
    float book=panel(u,vec2(.055,.089),.008);
    float pod=segment(p,vec2(-.199,-.101),vec2(-.078,.172))-.028;
    float tail=segment(p,vec2(-.289,-.33),vec2(-.049,.272))-.0088;
    float tip=segment(p,vec2(-.066,.157),vec2(-.042,.207))-.009;
    float knot=segment(p,vec2(-.100,.182),vec2(-.048,.178))-.012;
    float base=min(a,min(panel(journal(p),vec2(.054,.088),.007),segment(p,vec2(-.177,-.106),vec2(-.066,.168))-.019));
    float shade=min(.66*smoothstep(-.017,.009,min(b,c))+.34,.58*smoothstep(-.004,.005,min(min(book,pod),min(knot,min(tail,tip))))+.42);
    return shade*(.65+.35*smoothstep(-.008,.011,base));
}
float chains(vec3 p){
    // Curvilinear occlusion near the iron runs on the lid and the lower lock fan.
    vec3 q=p-vec3(.139,.136,.101);
    float theta=atan(max(0.,q.y),q.z)/PI;
    float run=q.y>0. ? .018+.067*smoothstep(0.,.44,theta)-.011*smoothstep(.73,1.,theta)
                      : (q.z>0. ? .014+.060*clamp((.103-p.y)/.075,0.,1.) : .074);
    float center=abs(q.x+.0045);
    float line=min(center,abs(center-run));
    float near_face=smoothstep(.068,.078,length(vec2(max(0.,q.y),q.z)));
    float shade=.65+.35*smoothstep(.003,.011,line);
    float lock=smoothstep(.023,.043,length((p.xy-vec2(.126,.105))*vec2(.87,1.13)));
    return mix(1.,min(shade,.60+.40*lock),near_face*(1.-smoothstep(.087,.105,abs(q.x))));
}
void vertex(){
    at=VERTEX;
    rim=NORMAL;
    coat=ink_srgb(COLOR.rgb);
    eye=transpose(mat3(MODEL_MATRIX))*(CAMERA_POSITION_WORLD-MODEL_MATRIX[3].xyz)-VERTEX;
}
void fragment(){
    vec3 n=normalize(rim),v=normalize(eye);
    vec3 source=normalize(vec3(.73,.95,.16));
    float facing=abs(dot(n,v));
    float wrap=clamp(dot(n,source)*.54+.46,0.,1.);
    float window=smoothstep(-.45,.48,at.x-at.z*.28+at.y*.21);
    float bright=.74+.31*window;
    float diffuse=.61+.50*wrap;
    vec3 c=coat;
    vec3 gleam=vec3(0.);
    vec2 plane_pos=at.xz;
    float occlusion=1.;
    float ink=.08;
    float grain=wash(plane_pos*165.+at.y*77.)-.5;
    float soft=wash(plane_pos*32.+at.y*21.)-.5;
    float reflection=max(0.,dot(n,normalize(source+v)));
    if(finish==0){
        float z=plane_pos.y+.0034*sin(plane_pos.x*12.+plane_pos.y*20.)+.0033*wash(plane_pos*vec2(4.,51.));
        float wood=wash(vec2(plane_pos.x*4.,z*95.))*.47+wash(vec2(plane_pos.x*8.,z*358.))*.34+wash(vec2(plane_pos.x*22.,z*720.))*.19;
        c+=(wood-.46)*.22+grain*.028;
        vec2 knot=(plane_pos-vec2(.302,.221))*vec2(17.,52.);
        c-=.036*(.5+.5*cos(17.*length(knot)))*exp(-.62*dot(knot,knot));
        c+=vec3(.046,.042,.034)*window;
        if(at.y>-.0014) occlusion=contact(plane_pos);
        diffuse=.53+.54*wrap;
        bright*=.90;
        gleam+=vec3(.28,.245,.207)*pow(window,3.)*max(n.y,0.);
        ink=.035;
    }else if(finish==1){
        bright=.61+.15*window;
        occlusion=.66+.33*smoothstep(-.74,-.50,at.y);
        c+=soft*.025;
        gleam+=.14*pow(reflection,18.);
    }else if(finish==2){
        vec2 u=journal(plane_pos);
        c+=.043*soft+.016*grain;
        float press=panel(u,vec2(.0505,.0845),.0052);
        c*=1.-.13*smoothstep(-.004,.002,press);
        if(at.y<.0214){
            float belt=panel(u-vec2(.028,.001),vec2(.026,.0093),.003);
            occlusion=.53+.47*smoothstep(-.001,.0031,belt);
        }
        gleam+=vec3(.072,.064,.052)*max(.0,n.y)*(.75+.25*soft);
        bright*=1.05; ink=.19;
    }else if(finish==3){
        bright=.94; c+=grain*.031;
    }else if(finish==4){
        float run=.9329*plane_pos.x-.3598*plane_pos.y;
        c+=.12*(wash(vec2(run*642.,plane_pos.y*9.))-.5);
        gleam+=vec3(.062,.048,.032)*pow(reflection,5.);
        occlusion=.66+.34*smoothstep(.000,.016,at.y);
        ink=.116;
    }else if(finish==5){
        float fiber=wash(vec2((plane_pos.x-.387*plane_pos.y)*1310.,plane_pos.y*110.))-.5;
        c+=grain*.009+fiber*.014;
        c=mix(c*vec3(.94,.947,1.0),c,wrap);
        bright=.922+.063*window;
        diffuse=.485+.582*smoothstep(-.28,1.,dot(n,source));
        occlusion=.68+.32*smoothstep(.000,.013,at.y);
        ink=.092;
    }else if(finish==6){
        occlusion=chains(at);
        c+=.018*grain+.019*soft;
        bright=.87+.16*window;
        diffuse=.537+.555*wrap;
        gleam+=(vec3(.14,.115,.082)*pow(reflection,12.)+vec3(.078,.057,.023)*pow(1.-facing,2.0));
        ink=.17;
    }else if(finish==7){
        occlusion=chains(at);
        vec2 grain_dir=vec2(plane_pos.x*14.,(at.y+plane_pos.y*.65)*390.);
        c+=.022*(wash(grain_dir)-.5)+.027*soft;
        gleam+=vec3(.105,.096,.092)*pow(reflection,7.);
        diffuse=.493+.553*wrap;
        ink=.11;
    }else if(finish==8){
        bright=.83+.15*window;
        c+=.026*grain;
        diffuse=.566+.536*wrap;
        gleam+=vec3(.258,.269,.281)*smoothstep(.85,.985,reflection)+vec3(.077,.074,.08)*smoothstep(.48,.9,n.y);
        ink=.174;
    }else if(finish==9){
        c+=.020*grain;
        diffuse=.741+.341*wrap;
        gleam+=vec3(.16,.133,.075)*pow(reflection,14.);
        occlusion=.78+.22*smoothstep(.199,.221,at.z);
        ink=.156;
    }
    vec3 base=(c*diffuse*bright+gleam)*occlusion;
    base=mix(base,base*vec3(1.005,.976,.938)+vec3(.070,.060,.055),window*.65);
    base*=1.-ink*(1.-smoothstep(.04,.27,facing));
    if(finish>1) base*=.79+.21*smoothstep(0.,.010,at.y);
    float air=smoothstep(-.15,.48,at.x-.39*at.z+.82*at.y);
    base=mix(base,vec3(dot(base,vec3(.30,.59,.11))),.155);
    base=mix(base,vec3(.982,.931,.868),.028+.165*air*air);
    if(cape_time==1)base=base*vec3(.96,.701,.484)+vec3(.034,.021,.019);
    if(cape_time==2)base=base*vec3(.302,.359,.47)+vec3(.030,.035,.060);
    base=clamp(base,vec3(.018),vec3(1.));
    ALBEDO=OUTPUT_IS_SRGB ? base : pow(base,vec3(2.2));
}
