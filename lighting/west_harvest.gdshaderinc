// I. Keep both free returns and the high traverse unmarked. A short tread
// is worn at the village side only; the shoulders remain open meadow.
uniform sampler2D west_harvest:filter_linear_mipmap,repeat_disable;
vec4 west_meadow(vec3 at,vec3 axis,float dist) {
    if(at.x< -427.9||at.x> -338.1||at.z<108.1||at.z>231.9||at.y<-.66)return vec4(0.);
    vec2 uv=((at.xz+vec2(428.,-108.))*8.+vec2(.5))/vec2(721.,993.);
    vec4 parcel=texture(west_harvest,uv);
    float mask=smoothstep(-427.7,-416.,at.x)*(1.-smoothstep(-350.,-338.7,at.x));
    mask*=smoothstep(110.4,146.7,at.z+1.52*parcel.a)*(1.-smoothstep(225.,231.7,at.z));
    mask=max(mask,smoothstep(.014,.885,parcel.r)*smoothstep(112.08,114.12,at.z));
    if(mask<.0008)return vec4(0.);
    vec3 n=abs(normalize(axis));vec3 weights=pow(n,vec3(3.05));
    weights/=max(.001,weights.x+weights.y+weights.z);
    vec4 broad=strokes(at*.0194,weights);
    vec3 jitter=at+.39*(broad.bga-vec3(.54,.52,.55));
    vec4 leaf=strokes(jitter*.128,weights);
    vec2 q=at.xz+at.y*vec2(.157,.262);
    float salt=rail_wash(q*.172+vec2(.44,-.39))-.5;
    float streak=dot(weights,vec3(rail_wash(at.zy*vec2(.61,1.92)),rail_wash(at.xz*1.58),rail_wash(at.xy*vec2(.72,2.08))))-.5;
    float fiber=(rail_wash(q*vec2(6.8,10.8)+salt*.311)-.5)*(1.-smoothstep(18.,86.,dist));
    float grains=(rail_wash(q*19.43+streak*.76)-.5)*(1.-smoothstep(6.,21.,dist));
    float west_pigment=.31*(broad.a-.48)+.245*(leaf.g-.49)+.17*(leaf.r-.51)+.326*salt+.134*streak+.092*fiber;
    float dry=smoothstep(141.,204.,at.z+15.*salt)*.6+smoothstep(4.,14.12,at.y)*.16;
    float yellow=smoothstep(.11,.91,.21+dry*.41+west_pigment*1.2+parcel.a*.37);
    vec3 grass=mix(vec3(.156,.258,.088),vec3(.339,.418,.153),yellow);
    grass+=vec3(.096,.126,.066)*(west_pigment+.14*fiber+.13*grains);
    // Low rock near water. Apply the same gradual tideline on the old
    // and new ground; big summer grass tufts give way to wet rock.
    float rock=1.-smoothstep(.56,.856,n.y+.087*streak+.131*salt);
    float sea=at.y+.195*salt+.131*streak+.049*fiber;
    float margin=1.-smoothstep(.27,1.33,sea);
    float wet=1.-smoothstep(.105,.512,sea);
    float stepped=smoothstep(.21,.86,.52+.27*streak+.328*salt+.285*(leaf.b-.457));
    vec3 granite=mix(vec3(.133,.149,.117),vec3(.403,.356,.257),stepped);
    granite+=vec3(.25,.23,.21)*(.21*fiber+.23*west_pigment+.18*grains);
    vec3 shore=mix(vec3(.344,.271,.157),vec3(.662,.54,.319),.5+.77*salt+.29*streak+.17*grains);
    vec3 ground=mix(mix(grass,shore,margin),granite,rock);
    ground=mix(ground,ground*vec3(.36,.46,.55),wet);
    float knock=parcel.r*(1.+.29*(1.-smoothstep(112.,115.8,at.z)));
    float press=smoothstep(.049,.82,knock+(.14*streak+.193*fiber+.15*salt+.08*grains)*smoothstep(.004,.247,knock));
    float bark=smoothstep(.057,.878,parcel.g+.061*streak+.041*salt+.11*fiber);
    vec3 walk=mix(vec3(.255,.229,.095),vec3(.504,.412,.248),.31+press*.27+west_pigment);
    vec3 soil_tone=mix(vec3(.162,.127,.051),walk,press);
    soil_tone=mix(soil_tone,vec3(.53,.482,.323),.86*(1.-smoothstep(114.,119.26,at.z)));
    ground=mix(ground,soil_tone+vec3(.15,.129,.077)*(.38*streak+.32*grains+.36*fiber),max(press*.89,bark*.85)*(1.-rock));
    ground*=1.-parcel.b*(.24-.135*streak);
    return vec4(max(ground,vec3(.002)),mask);
}
