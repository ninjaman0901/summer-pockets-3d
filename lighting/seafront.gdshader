shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Shared, world-fixed brushwork. The straight measurements are metres, not a
// rendered picture on a sheet. Each wall has its own formwork pitch and foot.
uniform int face = 0; // 0 walk; 1 tide face; 2 filled bank; 3 fittings; 4 stone
uniform int cape_time = 0;
varying vec3 p;
varying vec3 orientation;
varying vec3 paint;
float hash2(vec2 a){
    vec3 k=fract(a.xyx*vec3(.113,.137,.101));
    k+=dot(k,k.yzx+27.21);
    return fract((k.x+k.y)*k.z);
}
float stain(vec2 q){
    vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);
    return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),
               mix(hash2(i+vec2(0.,1.)),hash2(i+vec2(1.,1.)),f.x),f.y);
}
float groove(float t,float w){
    return 1.-smoothstep(w*.31,w+clamp(fwidth(t),.001,.032),abs(t));
}
void vertex(){
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    orientation=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    paint=pow(max(COLOR.rgb,vec3(.0001)),vec3(.45454545));
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    vec3 n=normalize(orientation);
    float prox=1.-smoothstep(12.,63.,length(VERTEX));
    float far=smoothstep(47.,178.,length(VERTEX));
    vec3 c=paint;
    if(face==0){
        vec2 a=p.xz;
        float longwash=stain(a*.254)-.50;
        float sand=stain(a*1.417)-.50;
        float bits=stain(a*6.31)-.50;
        float texture_value=.081*longwash+.063*sand+.043*bits;
        if(prox>.007)texture_value+=prox*(.058*(stain(a*35.9)-.5)+.05*(stain(a*97.)-.5));
        float lane=UV.y;
        float turn=abs(lane);
        // Unmarked pale concrete with expansion cuts, coping and a landward
        // open-drain edge. No painted centre or motorway-style markings.
        float station=UV.x+.024*bits+.029*sand;
        float joint=(1.-smoothstep(.002,.006+fwidth(station)*.204,abs(fract(station/5.042)-.5)));
        float hair=groove(station-floor(station/17.)*17.-5.+sand*.88+.072*bits,.012);
        float dirt=smoothstep(.42,.984,turn);
        float channel=smoothstep(.806,.853,lane)*(1.-smoothstep(.93,.95,lane));
        float porthole=1.-smoothstep(.016,.052+fwidth(station),abs(fract(station/.177)-.5));
        float inlet=smoothstep(.838,.849,lane)*(1.-smoothstep(.920,.931,lane))*smoothstep(.913,.957,fract(station*.078));
        float edge=groove(turn-.831,.006);
        vec3 concrete=mix(vec3(.662,.650,.608),vec3(.583,.566,.518),dirt);
        concrete+=vec3(texture_value);
        concrete=mix(concrete,concrete*vec3(.83,.83,.81),channel);
        concrete-=.048*joint+.063*edge+.031*hair;
        concrete=mix(concrete,vec3(.42,.412,.371)+.1*bits-.185*porthole,inlet*prox);
        c=concrete;
    }else if(face==1){
        // Copper runoff under galvanized fasteners, lime wash, cold joints and
        // the darker splash band. UV.x increments once per major anchor.
        vec2 a=vec2(UV.x*4.96,p.y);
        float broad=stain(a*vec2(.47,.48))-.5;
        float form=stain(a*vec2(3.28,.39))-.5;
        float hair=stain(a*vec2(24.,1.23))-.5;
        float salt=stain(a*6.13)-.5;
        float chips=(stain(a*31.)-.5)*prox;
        float tide=1.-smoothstep(.173,.923,p.y+.185*broad+.08*salt);
        float wet=1.-smoothstep(.065,.256,p.y+.075*salt);
        float green=1.-smoothstep(.36,1.75,p.y-.24*broad+.16*form);
        float top=1.-smoothstep(.078,.216,UV.y);
        float runoff=(1.-smoothstep(.14,1.57,UV.y+.183*salt+.165*form));
        float u=fract(UV.x+.5)*4.96-2.48;
        float join=groove(fract(UV.x+.277)-.5,.00145);
        float patina=runoff*(groove(u-.089+.027*salt,.022)+groove(u+.111+.018*hair,.013)+.67*groove(u-.168,.016));
        float down=runoff*(1.-smoothstep(.03,.236,abs(u-.037)));
        float block=hash2(vec2(floor(UV.x+.277),2.))-.5;
        vec3 shell=mix(vec3(.841,.772,.704),vec3(.742,.693,.539),green);
        shell=mix(shell,vec3(.673,.632,.439),tide*.61);
        shell+=vec3(.131*broad+.103*form+.069*hair+.104*salt+.055*chips+.049*block);
        shell-=join*.095+.104*wet;
        shell=mix(shell,vec3(.517,.287,.158),clamp(.824*patina+.407*down,0.,.93));
        c=mix(shell,vec3(.819,.785,.727)+.043*form+.04*salt,top*.623);
        if(p.x>30. && p.z< -11. && p.z> -43.){
            float basin=smoothstep(30.,40.,p.x)*(1.-smoothstep(98.,109.,p.x))*smoothstep(-43.,-33.,p.z);
            c=mix(c,c*vec3(.913,1.027,1.162),basin);
        }
        c*=1.-.118*groove(UV.y-.149,.021);
        float stain_below=1.-smoothstep(.113,.36,abs(u+.11*salt+.09*form));
        float longdrip=stain_below*(1.-smoothstep(.58,1.48,UV.y+.276*form))*smoothstep(.66,.767,UV.y);
        c=mix(c,vec3(.445,.231,.101),longdrip*clamp(.435+.697*hair+.52*form,.0,.86));
    }else if(face==2){
        vec2 a=p.xz+vec2(.37,.84)*p.y;
        float grain=stain(a*.353)-.5;
        float fleck=stain(a*3.1)-.5;
        float humus=stain(a*19.1)-.5;
        float rock=1.-smoothstep(.45,.817,abs(n.y)+.11*grain);
        float edge=1.-smoothstep(.026,.19,UV.y+.035*fleck);
        vec3 earth=mix(vec3(.184,.283,.094),vec3(.318,.406,.153),.5+grain);
        earth+=vec3(.096*fleck+.069*prox*humus);
        earth=mix(earth,vec3(.396,.383,.297)+.164*grain+.11*fleck+.076*prox*humus,rock);
        c=mix(earth,vec3(.444,.412,.327)+.07*fleck,edge*.85);
    }else if(face==5){
        // The existing weathered slip, with a single turned edge, soft
        // variation and joints across the slope at close range.
        vec2 a=p.xz+vec2(.31,.43)*p.y;
        float stone=stain(a*2.34)-.5;
        float dust=stain(a*13.2)-.5;
        float pock=stain(a*58.7)-.5;
        float curbstone=smoothstep(.887,.914,abs(UV.y));
        float joint=groove(fract(UV.x*.392)-.5,.004);
        float tint=smoothstep(8.17,11.98,UV.x+.61*stone);
        float grout=groove(abs(UV.y)-.885,.013);
        c=mix(vec3(.619,.616,.558),vec3(.748,.695,.539),tint);
        c=mix(c,vec3(.858,.838,.744),curbstone);
        c+=.095*stone+.081*dust+.104*prox*pock-.076*joint-.072*grout;
    }else if(face==4){
        vec2 q=vec2(p.x+.41*p.z+.28*p.y,p.z-.47*p.x+.91*p.y);
        float strata=stain(q*1.21)-.52;
        float rift=stain(q*5.78)-.46;
        float detail=stain(q*25.47)-.5;
        float grain=stain(q*74.23)-.5;
        float rain=stain(vec2(p.x+.645*p.z,p.y)*vec2(1.142,.24));
        float split=1.-smoothstep(.0,.086,abs(2.*strata+.77*rift+.188*detail));
        float crown=smoothstep(.36,.81,n.y+.58*strata+.18*rift);
        float moss=smoothstep(.646,.845,rain+.211*rift+.10*strata+.291*crown);
        vec3 stone=paint+vec3(.205*strata+.141*rift+.123*detail+.082*prox*grain);
        stone*=.842+.191*crown-.152*split;
        c=mix(stone,vec3(.224,.315,.095)+.155*rift+.08*detail,moss*.827);
    }else{
        vec2 q=p.xz+vec2(.433,.981)*p.y;
        c*=1.+.054*(stain(q*5.66)-.5)+.069*prox*(stain(q*29.3)-.5);
    }
    float sunny=(cape_time==0?1.0:(cape_time==1?.75:.149));
    c=clamp(c,vec3(.025),vec3(.958));
    ALBEDO=mix(c,vec3(.433,.562,.531),.208*far);
    // Modest open sky reflected in the lime and galvanized fittings.
    EMISSION=ALBEDO*(face==1?.18:(face==3?.089:.046))*sunny;
    if(face==1){
        // Limewash gets a warm bounced-light component even when the
        // whole west face is in open shade. The tide stipple stays legible.
        ALBEDO*=.631;
        EMISSION=c*vec3(.785,.733,.652)*sunny;
    }
    ROUGHNESS=.98;
}
void light(){
    float s=max(dot(NORMAL,LIGHT),0.);
    float ink=s*.814+.186*smoothstep(.07,.63,s);
    DIFFUSE_LIGHT+=LIGHT_COLOR*(ATTENUATION*(.724/PI)*ink);
}
