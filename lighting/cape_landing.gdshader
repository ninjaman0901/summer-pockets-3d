shader_type spatial;
render_mode cull_disabled, specular_disabled;
// World-space grains on solid sloping masonry. The kilometre shore and
// other retaining walls do not share this material or its dimensions.
uniform int kind=0;
uniform int cape_time=0;
varying vec3 pos;
varying vec3 tint;
varying vec3 norm;
float hsh(vec2 p0) {
    vec3 v=fract(p0.xyx*vec3(.1087,.1321,.1419));
    v+=dot(v,v.yzx+27.716);
    return fract((v.x+v.y)*v.z);
}
float wash(vec2 a) {
    vec2 i=floor(a),t=fract(a);
    t=t*t*(3.-2.*t);
    return mix(mix(hsh(i),hsh(i+vec2(1.,0.)),t.x),mix(hsh(i+vec2(0.,1.)),hsh(i+1.),t.x),t.y);
}
float margin(float a){return abs(fract(a+.5)-.5);}
void vertex() {
    pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    norm=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    tint=COLOR.rgb;
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    vec2 u=UV;
    if(kind>=3)u=pos.xz+pos.y*vec2(.82,-.4);
    float fade=1.-smoothstep(15.,51.,length(VERTEX));
    float wet=wash(u*.89)-.5;
    float grit=wash(u*4.29)-.5;
    float bits=(wash(u*28.7)-.5)*fade;
    float drip=wash(u*vec2(8.12,1.89))-.5;
    float d=.061*wet+.09*grit+.072*bits+.029*drip;
    vec3 c=vec3(.4);
    if(kind==0){
        // Irregular rounded dark fieldstones, muted pale mortared joints.
        vec2 p=(u+vec2(.026*grit+.014*bits,.03*wet+.013*bits))*vec2(2.76,3.68);
        vec2 ip=floor(p);
        vec2 fp=fract(p);
        float first=9., second=9., id=.4;
        for(int y=-1;y<=1;y++){
            for(int x=-1;x<=1;x++){
                vec2 cell=vec2(float(x),float(y));
                vec2 a=cell+.12+.76*vec2(hsh(cell+ip),hsh(cell+ip+17.28))-fp;
                float dist=dot(a,a);
                if(dist<first){second=first;first=dist;id=hsh(cell+ip+81.7);}
                else if(dist<second){second=dist;}
            }
        }
        float edge=sqrt(second)-sqrt(first)-.05*grit-.028*bits;
        float aa=min(.16,.45*fwidth(edge));
        float mortar=1.-smoothstep(.038-aa,.096+aa,edge);
        float bevel=1.-smoothstep(.068,.22,edge);
        c=mix(vec3(.114,.112,.101),vec3(.245,.235,.212),id)+d;
        c+=.047*bevel;
        c=mix(c,vec3(.501,.469,.416)+d*.94,mortar);
        c*=.84+.16*smoothstep(.0,.095,5.285-pos.y);
        c*=.77+.23*smoothstep(4.32,4.71,pos.y);
    }else if(kind==1){
        // Pale stones set diagonally on the battered face, darkened at the toe.
        vec2 st=vec2(u.x*1.34,(u.y-4.05)*1.485);
        vec2 skew=vec2(st.x+st.y,st.x-st.y)*.7071;
        skew+=vec2(.019*grit+.009*bits,.017*wet+.013*bits);
        float joint=min(margin(skew.x),margin(skew.y));
        float aa=min(.033,.46*fwidth(joint));
        float line=1.-smoothstep(.006-aa,.019+aa,joint);
        float rim=1.-smoothstep(.013,.054,joint);
        float age=hsh(floor(skew));
        float splash=1.-smoothstep(.95,2.95,pos.y+.6*wet+.43*bits+.23*grit);
        c=vec3(.685,.618,.493)+(age-.5)*.088+1.54*d+.043*rim;
        c=mix(c,vec3(.402,.324,.216)+d*.85,.55*splash);
        c=mix(c,vec3(.227,.189,.151)+d*.49,.91*line);
    }else if(kind==2){
        float joint=margin(u.x*1.172);
        float aa=min(.035,.35*fwidth(joint));
        float join=1.-smoothstep(.002-aa,.010+aa,joint);
        c=vec3(.677,.617,.504)+d-.178*join;
    }else if(kind==3){
        c=vec3(.177,.334,.066)+d;
    }else if(kind==4){
        float rust=smoothstep(.46,.63,grit+.65*bits+.37*drip+.21);
        c=mix(vec3(.75,.727,.671),vec3(.365,.135,.065),rust)+.7*d;
    }else if(kind==5){
        c=tint+.35*d;
    }else if(kind==6){
        // Only a small lens of eroded soil below the divider. Keep the
        // sand in front of the landing entirely on the continuous native
        // surface; a hard world-height cutoff sliced across the old view.
        float az=pos.z-314.04;
        vec2 loc=vec2(pos.x+54.20+.66*az,az);
        vec2 q=vec2(pos.y*.81-pos.x*.59, pos.z*.86-pos.x*.38);
        float stratum=wash(q*1.57)-.5;
        float ridge=wash(q*5.31+stratum*.34)-.5;
        float chips=wash(q*19.91+ridge*.43)-.5;
        float speck=wash(q*54.78+chips*.21)-.5;
        float rim=length(loc/vec2(2.04,3.12));
        float crest=max(0.,pos.y-3.89)*1.65+max(0.,1.76-pos.y)*1.24;
        float cut=.908+.121*stratum+.141*ridge+.071*chips+.051*speck;
        if(max(rim,crest)>cut)discard;
        float age=.084*stratum+.159*ridge+.104*chips+.073*speck;
        vec3 sand=vec3(.676,.607,.491);
        vec3 chalk=vec3(.551,.466,.355)+age;
        vec3 bank=mix(sand+age*.58, chalk, smoothstep(1.15,2.44,pos.y+.65*stratum+.44*ridge));
        float root=smoothstep(3.58,4.32,pos.y+.31*stratum+.25*chips)*smoothstep(.57,.89,rim);
        c=mix(bank, vec3(.254,.316,.114)+age*.58, root);
    }else if(kind==7){
        c=mix(vec3(.467,.514,.534),vec3(.633,.663,.654),max(0.,norm.y))+d*.45;
    }else if(kind==8){
        c=vec3(.151,.103,.065)+.57*d;
    }
    c=max(c,vec3(.026));
    ALBEDO=c*.851;
    EMISSION=c*(cape_time==0?.202:(cape_time==1?.104:.031));
    ROUGHNESS=.927;
}
