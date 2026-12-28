// The same numeric, mip-filtered brush controls span old plains, the toe
// of the new ridge, woodland berms and the true earth surface of the climb.
uniform sampler2D brush:repeat_enable,filter_linear_mipmap;
vec4 strokes(vec3 p,vec3 weights){
    vec4 a=texture(brush,vec2(p.z,-p.y)+vec2(.376,.181));
    vec4 b=texture(brush,p.xz);
    vec4 c=texture(brush,vec2(p.x,-p.y)+vec2(.139,.672));
    return a*weights.x+b*weights.y+c*weights.z;
}
// Contact and local pigment in island coordinates, independent of which
// collision triangle forms the walkable surface. No sorted decals or levelling.
float saddle_zone(vec3 p) {
    vec2 v=abs(p.xz-vec2(-58.,-64.));
    return (1.-smoothstep(73.,85.,v.x))*(1.-smoothstep(24.,33.,v.y))*smoothstep(2.1,3.1,p.y);
}
vec3 soft_bank(sampler2D field,vec3 p,vec3 fallback,float carry) {
    vec2 uv=((p.xz+vec2(144.,100.))*4.+vec2(.5))/vec2(689.,289.);
    vec2 tilt=(texture(field,uv).rg*255.-vec2(128.))/127.;
    vec3 n=vec3(tilt.x,sqrt(max(.0001,1.-dot(tilt,tilt))),tilt.y);
    return normalize(mix(fallback,n,carry));
}
vec3 soil_root(vec3 turf,float shade_saddle,float sample_hit,float far_z) {
    float weight=shade_saddle*sample_hit*(1.-smoothstep(117.,246.,far_z));
    return mix(turf,turf*vec3(.724,.659,.608)+vec3(.012,.010,.004),weight);
}
vec3 paint_ground(vec3 sward_ground,vec3 sward_wall,vec3 sward_layer,int sward_domain,out float exposure){
    vec3 n=abs(normalize(sward_wall));
    vec3 w=n*n;w*=w;w/=max(.0001,w.x+w.y+w.z);

    vec4 tree=strokes(sward_ground*.00987,w);
    vec3 displaced=sward_ground+.87*(tree.arg-vec3(.49,.46,.49));
    vec4 fernpatch=strokes(displaced*.04331,w);
    vec4 leaf=strokes((sward_ground+.106*(fernpatch.gra-vec3(.5,.46,.49)))*.1671,w);
    float loft=smoothstep(5.5,31.,sward_ground.y);
    float grade=1.-smoothstep(.34,.91,n.y);
    float shade=tree.a-.49;
    float brushwork=leaf.g-.49;
    float wash=tree.r-.46;
    float broken=fernpatch.a-.49;
    float sunlight=.40*wash+.35*shade+.15*(fernpatch.r-.46)+.1*broken;
    float scrub=smoothstep(-.093,.091,.53*(fernpatch.r-.46)+.21*broken+.19*brushwork+.07*(leaf.b-.5));
    float vein=fernpatch.g-.49;
    float buds=smoothstep(.038,.253,brushwork+.045*(scrub-.5));
    float canvas=clamp(.3*loft+.48*grade,.0,1.);
    vec3 deep=mix(vec3(.155,.277,.105),vec3(.072,.176,.117),canvas);
    vec3 light=mix(vec3(.252,.374,.142),vec3(.212,.322,.12),canvas);
    float hue=smoothstep(-.19,.22,.75*sunlight+.085*(scrub-.5)+.32*vein);
    vec3 turf=mix(deep,light,hue);
    float fringe = smoothstep(.24,.5,(leaf.a-.49)*.54+brushwork*1.57+vein*.74);
    turf += vec3(.094,.086,.037)*fringe;
    turf += vec3(.12,.117,.035)*min(.0,vein*.84+shade*.33+.09);
    // Loose masses and a few lighter leaf tips on each fernpatch. Keep the underside
    // blue-green, not charcoal. Atlas scale stays constant even on vertical rock.
    turf+=vec3(.035,.041,.008)*(scrub-.44);
    turf+=vec3(.082,.090,.029)*buds*(.45+.55*scrub);
    turf+=vec3(.068,.079,.019)*(leaf.b-.5);
    turf+=vec3(.08,.085,.028)*min(brushwork,.0);
    exposure=smoothstep(.23,.92,grade+.41*broken+.28*vein);
    float linked=(sward_domain==0||sward_domain==1)?saddle_zone(sward_ground):0.;
    if(sward_domain==1){
        linked*=smoothstep(.204,.246,sward_layer.b)*(1.-smoothstep(.03,.57,sward_layer.r));
        exposure=mix(exposure,smoothstep(.17,.87,sward_layer.g+.45*broken+.25*vein),1.-linked);
        turf+=vec3(.030,.034,.007)*(sward_layer.b-.48)*(1.-linked);
    }
    // Mossy, cool shelves appear only at real inflections of the terrain.
    float gap=smoothstep(-.22,.048,.55*broken+.41*vein+.31*brushwork-.05*scrub+.145*(tree.b-.5));
    float shelf=smoothstep(.41,.74,.28*tree.b+.34*leaf.a+.24*fernpatch.g+.14*tree.g);
    vec3 bank=mix(vec3(.123,.160,.140),vec3(.381,.369,.284),hue*.43+.12*gap+.15*scrub+.3*shelf);
    bank+=vec3(.120,.146,.054)*min(brushwork,.22);
    vec3 result=mix(turf,bank,exposure*(.84-.57*gap));
    float worn=.0;
    if(sward_domain==0){
        // Preserve the underlying beach/rocks/docks. Only green landmass
        // is drawn with this shared palette; retain baked terrain variation.
        float gate=smoothstep(.006,.066,sward_layer.g-sward_layer.r)*smoothstep(.033,.136,sward_layer.g-sward_layer.b);
        result=mix(mix(sward_layer,mix(result,sward_layer,.24),gate),result,linked);
    } else if(sward_domain==1){
        worn=sward_layer.r;
    } else if(sward_domain==2){
        result=mix(result,sward_layer,.36);
    } else {
        worn=smoothstep(-.064,.043,sward_layer.r-sward_layer.g);
        result=mix(result,sward_layer,.22*(1.-worn));
    }
    float foot=0.;
    if(sward_domain==1 || sward_domain==3){
        float fray=.345*brushwork+.17*(leaf.b-.50)+.19*vein+.125*(leaf.r-.46);
        float sweep=worn+fray*(1.-linked);
        foot=smoothstep(.054,.69,sweep);
        float g=smoothstep(-.095,.112,.56*(fernpatch.r-.46)+.21*brushwork+.41*(leaf.r-.46));
        vec3 soil=mix(vec3(.370,.285,.169),vec3(.512,.438,.301),.21+.58*g+.21*scrub);
        soil+=vec3(.107,.089,.068)*(leaf.b-.49);
        soil+=vec3(.053,.045,.028)*(leaf.a-.49);
        soil-=vec3(.081,.067,.052)*smoothstep(.77,.92,1.-leaf.g);
        soil+=vec3(.082,.078,.061)*smoothstep(.637,.84,leaf.g);
        float shoulder=smoothstep(.012,.25,sweep)*(1.-smoothstep(.29,.61,sweep));
        vec3 scant=mix(vec3(.207,.281,.116),vec3(.323,.333,.157),.5+.47*(scrub-.5));
        result=mix(result,scant,.65*shoulder);
        result=mix(result,soil,foot);
        result=mix(result,turf,.42*shoulder*buds);
    }
    // E, one bank of residential lanes only. The B channel stores a
    // continuous wear mask below 0.2; all ordinary ground starts at .246.
    // The distant woods keep the previous dirt finish and hill palette.
    if(sward_domain==1 && sward_ground.x< -45. && sward_ground.x> -102.6 && sward_ground.z> -31. && sward_ground.z< -2.) {
        // Local aggregate continues from the gutter to the actual door
        // aprons. A worn irregular grass shoulder survives on garden lots.
        vec2 here=-sward_ground.xz;
        float x=here.x;
        float height1=mix(7.11,6.28,smoothstep(53.1,56.1,x));
        height1+=clamp((x-59.82)/11.64,0.,1.)*1.21;
        height1+=clamp((x-71.46)/7.54,0.,1.)*3.72;
        height1+=clamp((x-79.)/8.97,0.,1.)*3.5;
        height1+=clamp((x-87.97)/6.46,0.,1.)*1.387;
        float outside=abs(here.y-height1);
        float depth=(2.26+.37*sunlight+.32*vein+.46*brushwork)*smoothstep(49.4,56.,x);
        float apron=(1.-smoothstep(depth,depth+.88,outside))*(1.-smoothstep(92.4,97.,x));
        apron=max(apron,(1.-smoothstep(1.74,2.29,abs(x-65.11)))*(1.-smoothstep(17.,20.2,here.y))*smoothstep(6.44,9.02,here.y));
        vec3 gravel=vec3(.345,.316,.283)+.09*shade+.055*vein+.023*brushwork;
        result=mix(result,gravel,apron*.854);
    }
    if(sward_domain==1 && sward_layer.b<.245) {
        float grade_edge=1.-smoothstep(.076,.228,sward_layer.b);
        float lip=smoothstep(.023,.17,sward_layer.b);
        float glaze=smoothstep(.047,.085,leaf.a-.49+brushwork*.18);
        vec3 ash=mix(vec3(.440,.417,.394),vec3(.554,.523,.504),.67+.15*wash+.23*shade);
        ash*=1.-.244*lip;
        ash*=1.+.092*vein+.071*wash+.018*leaf.a;
        ash+=vec3(.078,.066,.058)*vein+vec3(.059,.057,.050)*brushwork;
        ash+=vec3(.076,.069,.070)*broken+vec3(.015)*glaze;
        ash-=vec3(.029,.032,.035)*smoothstep(.26,.44,leaf.b-.48);
        result=mix(result,ash,grade_edge);
    }
    return clamp(result,vec3(.008),vec3(.954));
}

// One soil, one exposure convention, world projections across the gate shell,
// the school hillside and the island. The path stays on the original UV field.
vec3 school_earth(vec3 p,vec3 n,out float exposure){
    vec3 turf=paint_ground(p,n,vec3(.16,.29,.097),0,exposure);
    float incl=1.-smoothstep(.32,.75,abs(normalize(n).y));
    // Short, broken moss ledges. No masonry on the natural slope.
    vec3 t=abs(normalize(n));t*=t;t*=t;t/=max(.001,t.x+t.y+t.z);
    vec4 pigment=strokes(p*vec3(.081,.166,.081),t);
    float stone=incl*smoothstep(.29,.77,pigment.b*.45+pigment.g*.55);
    vec3 soil=mix(vec3(.179,.181,.137),vec3(.349,.322,.242),pigment.r);
    vec3 earthy=mix(turf,soil,.54*stone);
    // H. On the one crowded bluff beneath the lower row there is no room
    // for a turf slope. Height-broken outcrops are in world metres, not
    // stretched XZ brickwork or a separate board against the slope.
    vec2 area=abs(p.xz-vec2(-256.7,-201.4));
    float face=incl*(1.-smoothstep(23.,31.,area.x))*(1.-smoothstep(8.,13.,area.y));
    face*=smoothstep(4.18,5.77,p.y)*(1.-smoothstep(14.6,17.44,p.y));
    if(face>.001){
        vec4 pads=strokes(p*.051+pigment.rgb*.053,t);
        vec4 broken=strokes(p*vec3(.214,.302,.214)+pads.rgb*.13,t);
        float under=(pads.g-.45)*1.04+(pigment.r-.5)*.65+(broken.g-.5)*.4;
        float stratum=.195*p.x+.113*p.z+.873*p.y+1.764*under+.64*sin(p.x*.773-.37*p.y);
        float fissure=1.-smoothstep(.07,.38,abs(sin(stratum)+.31*sin(1.7*stratum)));
        float moss=smoothstep(.12,.38,under+.29*pigment.b+.17*(1.-incl));
        vec3 shale=mix(vec3(.221,.227,.206),vec3(.521,.472,.349),clamp(.51+under*.73+broken.r*.37-.12,0.,1.));
        shale*=.955+.21*(broken.b-.42)+.104*(pigment.g-.42)-.146*fissure;
        vec3 bank=mix(shale,earthy,moss*.76);
        earthy=mix(earthy,bank,face*.92);
        exposure=mix(exposure,.94,face*.80);
    }
    return earthy;
}
