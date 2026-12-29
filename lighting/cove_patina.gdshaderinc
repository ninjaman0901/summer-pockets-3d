// J / KamomeCove only. Keep the soil atlas on the soil; a map projected from
// overhead has zero area on a cliff. Tangent-free weighted projections ensure
// the same metre-scale detail on every stone, including undercuts and end caps.
uniform sampler2D cove_ink : filter_linear_mipmap,repeat_enable;
uniform int cove_layer=0; // original rock, steel, tie, new outcrop, ivy
vec4 cove_litho(vec3 pos,vec3 axis){
    vec3 uv=pos*.171;
    uv.y+=.078*uv.x-.117*uv.z;
    vec3 w=axis*axis; w*=w*w; w/=max(.0001,w.x+w.y+w.z);
    return texture(cove_ink,uv.zy+.44)*w.x+texture(cove_ink,uv.xz+.71)*w.y+texture(cove_ink,uv.xy)*w.z;
}
vec4 cove_pigment(vec3 island_pt,vec3 axis,vec3 pigment){
    vec3 pos=island_pt-vec3(-212.,0.,146.);
    if(cove_layer==5) return vec4(pigment,1.);
    if(cove_layer==1 && pos.x> -239. && pos.x< -201. && pos.y>13. && pos.z>119. && pos.z<151.){
        float curve_bed=(1.-smoothstep(.56,.88,abs(axis.y)))*smoothstep(13.,17.,pos.y);
        if(curve_bed>.005){
            vec4 s=cove_litho(pos,normalize(axis));
            vec4 t=cove_litho(pos*3.13+vec3(.23,.63,.13),normalize(axis));
            float d=(s.r-.56)*.84+.30*(t.r-.54);
            vec3 stone=mix(vec3(.128,.14,.114),vec3(.576,.563,.395),clamp(.46+d,0.,1.));
            vec3 weed=mix(vec3(.049,.135,.047),vec3(.255,.348,.135),t.r);
            return vec4(mix(stone,weed,smoothstep(.2,.6,s.g+.33*(t.g-.4))),curve_bed*.91);
        }
    }
    // Cove bay only. The tunnel exits north of z=179, the strand and
    // deck are left unpainted. All three projections use existing ink.
    if(cove_layer==1 && pos.z>181.4 && pos.z<222. && pos.x> -320. && pos.x< -246.){
        vec3 face=normalize(axis);
        float wing=max(1.-smoothstep(-304.,-299.,pos.x),smoothstep(-267.,-261.,pos.x));
        float arch=smoothstep(206.,212.,pos.z);
        float extent=smoothstep(181.4,185.6,pos.z)*(1.-smoothstep(217.,222.,pos.z))
            *smoothstep(-320.,-316.,pos.x)*(1.-smoothstep(-251.,-246.,pos.x));
        float inner=max(wing,arch)*extent*(1.-smoothstep(.57,.94,face.y));
        if(inner>.002){
            vec3 tilted=pos;
            tilted.y+=pos.x*.12-pos.z*.165+.31*sin(pos.z*.83+pos.x*.51);
            vec4 strata=cove_litho(tilted*vec3(.39,.42,.45),face);
            vec4 flake=cove_litho(tilted*vec3(1.15,1.52,1.04)+.68*strata.b,face);
            vec4 chalk=cove_litho(pos*4.07+vec3(.41,.13,.62),face);
            float bed=(strata.r-.57)*.96+(flake.r-.58)*.56+(chalk.b-.49)*.28;
            float lip=smoothstep(.12,.93,-face.y);
            float line=1.-smoothstep(.11,.38,flake.g+.27*(chalk.a-.54));
            vec3 body=mix(vec3(.179,.189,.165),vec3(.578,.515,.401),clamp(.52+bed,0.,1.));
            body*=1.-line*.17-lip*.38;
            // Uneven fingers of scrub descend the wooded headland. Salt-
            // stripped rock is still visible below them and under the arch.
            float wooded=(1.-smoothstep(-308.,-302.,pos.x))*(1.-smoothstep(206.,214.,pos.z));
            float leaf=smoothstep(18.9,24.8,pos.y+wooded*4.1+7.6*(strata.g-.48)+4.7*(flake.b-.51));
            vec3 leafrock=mix(vec3(.047,.113,.059),vec3(.255,.356,.112),clamp(.42+bed,0.,1.));
            // Shade the gullies beneath their actual scrub sites. Distinct
            // intermittent rock gutters run all the way to the waterline.
            float wrinkle=(strata.g-.51)*2.55+(flake.r-.53)*1.8+.62*(chalk.a-.53);
            float chain=pos.z+wrinkle;
            float c1=abs(chain-185.6-.14*(pos.y-12.));
            float c2=abs(chain-191.5-.42*(pos.y-8.));
            float c3=abs(chain-198.9-.16*(pos.y-9.));
            float c4=abs(chain-204.1-.31*(pos.y-15.));
            float shelf=max(max((1.-smoothstep(.4,2.16,c1))*smoothstep(8.,13.,pos.y),
                (1.-smoothstep(.46,2.01+.16*pos.y,c2))*smoothstep(3.4,8.,pos.y+wrinkle)),
                max((1.-smoothstep(.33,1.84,c3))*smoothstep(5.,9.,pos.y-wrinkle),
                    (1.-smoothstep(.52,2.83,c4))*smoothstep(11.,17.,pos.y+wrinkle)));
            float underleaf=wooded*shelf*(.61+.32*chalk.g);
            body=mix(body,leafrock,max(underleaf,leaf*(1.-lip)*(.46+.44*wooded)));
            body*=1.-underleaf*.44;
            float tide=1.-smoothstep(.39,2.18,pos.y+.71*(flake.g-.52)+.92*(strata.r-.59));
            body*=mix(vec3(1.),vec3(.38,.52,.60),tide);
            return vec4(body,inner*.81);
        }
    }
    if(pos.y<16.95||pos.x< -329.||pos.x> -212.||pos.z<116.||pos.z>155.) return vec4(0.);
    vec3 u=normalize(axis);
    float top=abs(u.y);
    vec2 gate=pos.xz-vec2(-310.5,140.5);
    float off=dot(gate,vec2(-.8326,-.5538));
    float outcrop=dot(gate,vec2(.5538,-.8326));
    float h=pos.y-17.8;
    float daylight=smoothstep(-.045,.105,outcrop)+smoothstep(2.5,4.,max(abs(off),h-.85))*(1.-smoothstep(-.045,.105,outcrop));
    float skyward=(1.-smoothstep(10.,16.4,length(gate)))*smoothstep(-.68,.1,h)*daylight*smoothstep(-4.2,-1.1,outcrop);
    float mouth=skyward*max(1.-smoothstep(.64,.92,top),smoothstep(2.1,3.2,h));
    bool flank=pos.x> -266.2&&pos.x< -252.8&&pos.z>127.2&&pos.z<136.7&&pos.y<23.2&&pigment.g>pigment.r+.001;
    if(cove_layer==4|| (cove_layer==1 && (mouth>.001||flank))){
        vec4 fractal=cove_litho(pos,u);
        vec4 dust=cove_litho(pos*3.781+vec3(.43,.14,.4),u);
        float silt=(fractal.r-.58)*.95+(dust.r-.58)*.41+(fractal.b-.49)*.24;
        float mottle=(fractal.g-.52)*1.38+(dust.g-.52)*.57+(fractal.b-.49)*.53;
        float shadow=smoothstep(.0,.77,-u.y);
        // The lip is light limestone, the wet lower margin and upper canopy darker.
        float collar=smoothstep(.07,1.15,max(abs(off)-1.62,h-3.2)+.12*silt);
        float surround=smoothstep(2.69,6.9,max(abs(off),h-.60)+1.18*mottle);
        float wet=1.-smoothstep(-.04,.72,h+.32*mottle);
        float tone=mix(.86,.32,surround)+silt-.21*wet-.16*shadow;
        float green=.15+.57*surround+.24*wet+.15*u.y+.71*mottle-.26*silt;
        float tint=mix(.70,1.0,collar)*(.99-.23*shadow);
        if(flank){
            tone=.42+2.64*(pigment.r-.100)+silt;
            green=.35+.18*u.y+.94*mottle-.19*silt;
            tint=.91;
            if(pigment.r<.085){tone=.09+.56*silt; green+=.24; tint=.58;}
        }
        if(cove_layer==4){tint*=clamp(.55+pigment.g*1.32,.54,1.18);}
        vec3 rock=mix(vec3(.135,.161,.156),vec3(.704,.667,.535),clamp(tone,0.,1.));
        vec3 moss=mix(vec3(.046,.103,.041),vec3(.249,.347,.073),clamp(.29+.34*u.y+.62*silt+.39*dust.b,0.,1.));
        float lichen=smoothstep(.61,.86,dust.g+.22*(fractal.b-.5))*(.2+.56*smoothstep(.34,.7,green));
        rock=mix(rock,moss,smoothstep(.39,.67,green));
        rock=mix(rock,vec3(.548,.588,.313),lichen*.60);
        return vec4(max(rock*tint,vec3(.018)),(cove_layer==4||flank)?1.:mouth);
    }
    // The old rail field is painted from the actual steel, including both
    // legs of the switch. Keep the mine supports, sign, shed and tents intact.
    if(pos.x< -313.6||pos.y>26.1||pos.z<120.2||pos.z>153.1) return vec4(0.);
    vec4 rail=texture(old_rail_field,((pos.xz+vec2(324.,-104.))*5.+.5)/vec2(601.,301.));
    if(rail.r<.30) return vec4(0.);
    vec4 wear=texture(cove_ink,pos.xz*.63);
    float wash=wear.r-.58;
    if(cove_layer==2 && pigment.r>pigment.g*1.80 && pigment.r<.45){
        float stripe=.7*wash+.31*(wear.g-.5);
        vec3 iron=mix(vec3(.123,.039,.022),vec3(.452,.154,.085),clamp(.41+stripe+pigment.r*.74,0.,1.));
        iron+=vec3(.10,.082,.066)*smoothstep(.67,.99,top)*(.35+.91*wear.b);
        return vec4(iron,.88*smoothstep(.42,.80,rail.r));
    }
    if(cove_layer==3 && pigment.r<.145 && pigment.g<.085 && pigment.b<.046){
        float ash=.36+.77*wash+.67*(wear.a-.50)+.59*top+.57*(pigment.r-.10);
        vec3 timber=mix(vec3(.111,.074,.051),vec3(.398,.323,.243),clamp(ash-.23,0.,1.));
        timber=mix(timber,vec3(.143,.171,.073),.78*smoothstep(.61,.83,wear.g+.22*(1.-rail.r)));
        return vec4(timber,.84*smoothstep(.42,.81,rail.r));
    }
    if(cove_layer==1 && top>.85){
        vec4 strata=texture(cove_ink,pos.xz*.137);
        float shade=.68+wash*.31+.49*(strata.b-.49)+.8*(wear.b-.49);
        vec3 gravel=mix(vec3(.297,.244,.157),vec3(.692,.621,.463),clamp(shade,0.,1.));
        gravel=mix(gravel,vec3(.186,.277,.085),smoothstep(.58,.88,strata.g+.45*wash)*.66);
        float chips=smoothstep(.71,.92,wear.b+.18*wash);
        gravel=mix(gravel,vec3(.687,.658,.529),.59*chips);
        return vec4(gravel,.68*smoothstep(.31,.83,rail.r)*smoothstep(.85,.95,top));
    }
    return vec4(0.);
}
