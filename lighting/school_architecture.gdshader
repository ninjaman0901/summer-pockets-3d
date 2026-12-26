shader_type spatial;
render_mode cull_disabled,specular_disabled;
uniform int finish=0;
uniform int cape_time=0;
varying vec3 p;
varying vec3 n;
varying vec3 tint;
float hash2(vec2 a){
	vec3 q=fract(a.xyx*vec3(.1231,.1172,.1428));
	q+=dot(q,q.yzx+33.17);
	return fract((q.x+q.y)*q.z);
}
float wash(vec2 a){
	vec2 i=floor(a),f=fract(a);
	f=f*f*(3.-2.*f);
	return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+vec2(1.,1.)),f.x),f.y);
}
void vertex(){
	p=VERTEX;
	n=NORMAL;
	vec3 c=COLOR.rgb;
	tint=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666667))-.055,step(vec3(.0031308),c));
}
void fragment(){
	vec3 c=tint;
	vec2 uv=abs(n.y)>.583?p.xz:vec2(p.x+p.z,p.y);
	float near_view=1.-smoothstep(12.,65.,length(VERTEX));
	float little=wash(uv*vec2(17.23,10.84))-.5;
	float drip=wash(uv*vec2(5.87,.46))-.5;
	float cloud=wash(uv*.67)-.5;
	float grain=.071*cloud+.029*drip+.040*little*near_view;
	float down=clamp(-n.y,0.,1.);
	vec3 ambient=vec3(.051,.051,.076);
	
	if(finish==1){
		// Light dry sand courtyard and stonier warm deck, no neon wash.
		float courts=smoothstep(-14.3,-13.9,p.x);
		c=mix(c*.887+grain*.73,vec3(.769,.723,.657)+grain*1.274,courts*.764);
		c=mix(c,vec3(.717,.688,.610),smoothstep(.278,.501,cloud+.27*little)*.363);
		ambient+=vec3(.04,.031,.021)+(.013-.017*courts)*grain;
        c*=.919+.056*cloud;
        float nearwall=exp(-3.32*max(.0,p.z+3.9)) * smoothstep(-9.82,-9.24,p.x);
        c*=1.-.199*nearwall;
	} else if(finish==2) {
		float f0=wash(uv*vec2(1.86,18.11))-.5;
		float f1=wash(uv*vec2(9.82,106.4))-.5;
		float fibre=.053*f0+.043*f1*near_view;
		float sun=.105+.212*smoothstep(-.15,.5,n.z);
		c=mix(c,vec3(.689,.561,.456),.151)+grain*.46+fibre;
        float eave=smoothstep(5.52,6.455,p.y)*(1.-smoothstep(6.439,6.71,p.y));
        float broad=wash(uv*vec2(.354,7.251));
        float siding=smoothstep(.12,.19,p.y)*(1.-smoothstep(6.253,6.42,p.y));
        float logcourse=fract((p.y-.147)/.16023);
        float course_width=fwidth(p.y)*6.241;
        float drape=(1.-smoothstep(.012,.228,logcourse))*(1.-smoothstep(.123,.349,course_width));
        c*=1.-.387*siding*drape*smoothstep(.72,.93,abs(n.z));
        c*=.977-.268*eave+.083*(broad-.51);
        c+=vec3(.053,.027,.013)*smoothstep(.47,.83,broad);
        c*=1.-.169*(1.-smoothstep(.04,.641,p.y));
		c*=1.-.309*down;
		ambient+=vec3(.151,.107,.076)*sun+vec3(.052,.037,.024);
	} else if(finish==6) {
        // Curved overlap of locally fired roof tiles. Match the ribs on the
        // two classroom wings and the separate steep clock slopes in metres.
        float steep=step(8.713,p.y);
        float col=p.x<8.66?(p.x+9.788)*(44./14.875):(p.x-12.233)*(69./23.18);
        float row=(4.56-abs(p.z+8.1))*(15./4.56);
        if(steep>.5){
            col=(p.z+15.61)*(17./5.485);
            if(p.z> -8.195 && p.z< -6.535)col=(p.z+8.195)*(5./1.660);
            else if(p.z> -4.605)col=(p.z+4.605)*(4./1.404);
            row=abs(p.x-8.66)/.274;
        }
        float phase=col*6.2831853;
        float curl=.5+.5*cos(phase);
        float lap=row-.191*curl+.013*little;
        float pixel=max(fwidth(lap),.003);
        float fine=(1.-smoothstep(.20,.72,pixel))*(1.-smoothstep(.18,.66,fwidth(col)));
        float joint=abs(fract(lap+.509)-.5);
        float edge=1.-smoothstep(.015,.091+pixel*.33,joint);
        float halfpipe=smoothstep(.53,.985,curl);
        float glaze=pow(max(.0,cos(phase-.52)),6.);
        float score=pow(max(.0,cos(phase+1.04)),5.);
        float tint_variance=hash2(floor(vec2(col,lap)))-.5;
        float fascia=smoothstep(.353,.652,abs(n.y));
        // The cast ridge is continuous, not a repeat of the scalloped rows.
        fascia*=smoothstep(.071,.144,mix(abs(p.z+8.1),abs(p.x-8.66),steep));
        float ceramic=(.118*glaze-.124*score-.066*halfpipe-.215*edge+.059*tint_variance)*fine;
        c=mix(c,vec3(.534,.582,.674),.338)+grain*.764;
        c*=.983-.119*(1.-fine);
        c+=ceramic*fascia;
        c*=.963+.05*drip;
        ambient+=vec3(.062,.071,.103);
	} else if(finish==3) {
		float high=smoothstep(.0,.91,n.y);
		float old=wash(uv*vec2(11.13,.613));
		c=mix(c*.923,vec3(.635,.726,.799),high*(.165+.261*old))+grain*.699;
		ambient+=vec3(.046,.065,.089)*high+vec3(.001,.006,.011)*(1.-high);
	} else if(finish==4) {
		float f=pow(1.-abs(dot(NORMAL,VIEW)),2.8);
		float streak=smoothstep(.12,.85,wash(vec2(p.x+.837*p.z,p.y*2.56)*.428));
		c=mix(c*vec3(.74,.826,.934),vec3(.617,.677,.756),.37*streak+.31*f)+grain*.35;
		float summer=wash(vec2(uv.x*.23,uv.y*.54)+f*.412);
        float clouds=smoothstep(.611,.858,summer+.041*little);
        c+=vec3(.061,.105,.124)*smoothstep(3.86,6.155,p.y);
        c=mix(c,vec3(.745,.848,.921),.31*clouds);
        float sea=smoothstep(.3,1.,abs(n.z))*smoothstep(3.7,4.6,p.y)*(1.-smoothstep(5.027,5.945,p.y));
        c=mix(c,c*vec3(.66,.79,.73),.411*sea);
        c*=1.-.177*(1.-smoothstep(1.08,2.88,p.y));
        ambient+=vec3(.041,.052,.077)*f;
	} else {
		float shade_=finish==5?.873:1.018;
		c=mix(c,vec3(.914,.894,.862),.109)+grain*.864;
		c*=shade_-.06*n.y;
		ambient+=vec3(.088,.078,.084)*(1.-down);
		ambient+=vec3(.053,.048,.082)*(1.-shade_);
	}
	if(cape_time==1)ambient*=vec3(.8,.65,.58);
	if(cape_time==2)ambient*=vec3(.24,.25,.38);
	ALBEDO=c;
	EMISSION=ambient+c*.03;
	ROUGHNESS=.97;
}
void light(){
	float k=max(dot(NORMAL,LIGHT),0.);
	float roll=.841*k+.159*smoothstep(.051,.512,k);
	DIFFUSE_LIGHT+=LIGHT_COLOR*ATTENUATION*(.61/PI)*roll;
}
