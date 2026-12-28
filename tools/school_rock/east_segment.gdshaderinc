    // Single bank below the lower pool homes. Encoded from this terrain's
    // measured elevation relief; earlier terrain has blue below .10.
    float east_weight=smoothstep(.115,.795,east_relief.b);
    if(east_weight>.001){
        vec3 en=normalize(slope);
        float lip=clamp((east_relief.r-.50)*2.,-1.,1.);
        float spur=clamp((east_relief.g-.50)*2.,-1.,1.);
        vec2 escarp=vec2(dot(land_world.xz,vec2(.922,.387)),land_world.y);
        float fold=wash(escarp*vec2(.46,.69)+vec2(1.31,3.72))-.5;
        float gritbank=wash(escarp*vec2(2.05,2.82)+fold*.68)-.5;
        float wetbank=1.-smoothstep(4.43,6.37+.74*fold,land_world.y);
        float lightface=smoothstep(.135,.635,en.y+.11*fold+.04*gritbank);
        float hollow=smoothstep(.036,.657,-.68*lip-.38*spur+.25*fold);
        float growth=smoothstep(.208,.636,.63*lightface+.37*wetbank+.32*hollow+.46*fold+.165*gritbank);
        vec3 lichen=mix(vec3(.082,.192,.088),vec3(.260,.379,.131),clamp(.33+.46*lightface+.26*fold+.21*gritbank,.0,1.));
        vec3 mineral=mix(vec3(.185,.214,.188),vec3(.494,.434,.328),clamp(.54+.23*lip+.37*spur+.28*fold,.0,1.));
        vec3 ledge=mix(grassy,mineral,.46*(1.-.68*lightface));
        ledge=mix(ledge,lichen,.71*growth);
        ledge*=clamp(1.01+.182*lip+.185*spur+.139*fold+.077*gritbank-.185*hollow-.083*wetbank,.57,1.37);
        grassy=mix(grassy,ledge,east_weight);
    }
