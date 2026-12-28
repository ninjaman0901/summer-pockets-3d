shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Real branch geometry and a depth-writing leaf silhouette; sun exposure
// follows each twig instead of illuminating flat transparent rectangles.
uniform sampler2D strokes : filter_linear_mipmap,repeat_disable;
varying vec3 p;
varying float variation;
varying float glint;
float hash(vec2 x) {
    vec3 k=fract(x.xyx*vec3(.113,.137,.101));
    k+=dot(k,k.yzx+27.21);
    return fract((k.x+k.y)*k.z);
}
float stain(vec2 p0){
    vec2 i=floor(p0),f=fract(p0);f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
               mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
void vertex(){
    vec2 k=MODEL_MATRIX[3].xz;
    // Toe tendrils on steep, newly settled banks should taper INTO soil.
    // Only the lowest outboard vertices move. Keep trunk height and crown.
    if ((k.x> -349. && k.x< -208. && k.y> -205. && k.y< -115.) ||
        (k.x> -136. && k.x< 17. && k.y> -88. && k.y< -24.)) {
        float toe=(1.-smoothstep(-.035,.046,VERTEX.y))*smoothstep(.032,.086,length(VERTEX.xz));
        VERTEX.y-=toe*.204;
    }
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    variation=hash(k*.793)-.5;
    glint=.106*(hash(k*.43)-.5)+.064*sin(k.y*.19+k.x*.127);
}
void fragment(){
    vec3 c;
    float d=length(VERTEX);
    float far=smoothstep(49.,189.,d);
    if(UV2.y<0.) {
        if(!FRONT_FACING) NORMAL=-NORMAL;
        vec2 b=vec2(.32*p.x+p.z,p.y+.076*p.x);
        float stripes=stain(b*vec2(27.,3.1))-.5;
        float bark=stain(b*vec2(9.51,1.76))-.5;
        c=mix(vec3(.184,.157,.138),vec3(.384,.331,.266),.368+UV2.x*.62+bark*.62);
        c+=.078*stripes+.024*variation;
        c=mix(c,vec3(.186,.237,.128),.48*smoothstep(.48,.77,stain(b*vec2(4.2,2.17))+.21*stripes));
    }else{
        vec2 ink=texture(strokes,UV).rg;
        vec2 local=fract(UV*2.)-.5;
        float head=abs(dot(NORMAL,VIEW));
        float edge=smoothstep(.054,.314,head);
        if(ink.g<mix(.504,.393,far)||dot(local,local)>.237*edge)discard;
        float shade=ink.r+UV2.x+glint+.021*UV2.y;
        float tone=clamp(shade,0.,1.);
        vec3 low=vec3(.079,.168,.146);
        vec3 middle=vec3(.199,.364,.157);
        vec3 high=vec3(.459,.571,.235);
        c=mix(low,middle,smoothstep(.082,.574,tone));
        c=mix(c,high,smoothstep(.54,1.,tone));
        c+=vec3(.087,.041,-.034)*variation;
        // Gentle flat upper light and cooler undersides, also at dusk.
        c=mix(c,vec3(.204,.358,.316),.345*far);
        NORMAL=(VIEW_MATRIX*vec4(.107,.985,.119,0.)).xyz;
    }
    ALBEDO=c;
    ROUGHNESS=1.;
}
