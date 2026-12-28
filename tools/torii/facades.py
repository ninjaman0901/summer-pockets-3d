"""Original hand-built volumes for the high street. No visual source assets.
Plan local axes: s eastbound on the ridge, u towards the mountain-side house row.
The volumes follow the visible rhythms, not a claim to the number of homes.
"""
from math import hypot,cos,sin,ceil,pi
from build_lane_upper import box,tube,face,beam,shade,H
D='Homesteads';G='Windows';Z='SheetZinc';T='TileBays';W='VillageWalls'
oak='684839';char='4d3932';pale='e6e0cb'; post='584136';tin='8d9387'
def band(g,cl,x,y,z,w,h,d):
    box(g,cl,(x,y,z),(w,h,d))
def foot(x,h,z,w,d):
    # Quiet courses on a concrete sill, below the timber starter rail.
    band(W,'8c8675',x,h-.115,z,w+.105,.56,d+.105)
    left=x-w/2
    for i in range(ceil(w/.74)):
        m=w/ceil(w/.74)
        band(W,('918673','aa9d8b','b1aa94','999287')[i%4],left+(i+.5)*m,h+.010,z-d/2-.06,m-.016,.259,.028)
    band(D,char,x,h+.175,z,w+.095,.106,d+.082)
def frame(x,y,z,w,d,h,wall,panels=False,first=False):
    if first:foot(x,y,z,w,d)
    base=y+(.2 if first else 0.)
    box(D,wall,(x,(base+h+y)/2,z),(w,h+y-base,d),hit=True)
    if first:box(None,char,(x,y-.074,z),(w+.051,.61,d+.051),hit=True)
    if panels:
        for axis in [0,1]:
            a,b=(w,d) if axis==0 else (d,w)
            n=ceil(a/(.19 if a<5.9 else .22))
            for j in range(n):
                s=(j+.5)*a/n-a/2
                t=shade(wall,.88+.082*sin(j*13+x)+.068*sin(j*2.78))
                for sg in [-1,1]:
                    if axis==0:band(D,t,x+s,(base+h+y)/2,z+sg*(b/2+.013),a/n-.013,h+y-base-.02,.032)
                    else:band(D,t,x+sg*(b/2+.013),(base+h+y)/2,z+s,.032,h+y-base-.02,a/n-.013)
    for sg in [-1,1]:
        for st in [-1,1]:
            band(D,post,x+sg*(w*.5-.015),.5*(base+h+y),z+st*(d*.5-.015),.125,h+y-base,.125)
        band(D,post,x,y+h-.11,z+sg*d*.5,w,.147,.115)
def roof(x,y,z,w,d,rise,tint,along=True,hip=0.,e=.36,gable=pale,tiles=True,edge=.32):
    # Local x is the ridge axis; local +z is the back garden unless 90° turned.
    half=((w if along else d)/2)
    side=((d if along else w)/2)
    a,b=half+edge,side+e
    top=a-hip
    def p(s,t,k):return (x+s,y+t,z+k) if along else (x-k,y+t,z+s)
    slope=rise/b
    for sg in (-1,1):
        if hip<.01:
            pts=[p(sg*half,-e*slope,-side),p(sg*half,rise-.07,0),p(sg*half,-e*slope,side)]
            face(D,gable,pts)
            beam(D,post,p(sg*(half+.03),-.05,0),p(sg*(half+.03),rise-.05,0),.094,.096)
            beam(D,post,p(sg*(half+.03),-.032,-side),p(sg*(half+.03),-.032,side),.102,.122)
        else:
            face(T,shade(tint,.87),[p(sg*a,0,-b),p(sg*a,0,b),p(sg*top,rise,0)])
            beam(T,char,p(sg*a,-.064,-b),p(sg*a,-.064,b),.14,.152)
            for t in (-1,1):tube(T,tint,p(sg*a,.044,t*b),p(sg*top,rise+.047,0),.08,7)
        pts=[p(-a,0,sg*b),p(a,0,sg*b),p(top,rise,0),p(-top,rise,0)]
        face(T,tint,pts)
        beam(T,char,p(-a,-.077,sg*b),p(a,-.077,sg*b),.148,.139)
        tube(T,'5a5754',p(-a,.01,sg*(b+.055)),p(a,.01,sg*(b+.055)),.058,8)
        for k in (-1,1):
            beam(T,shade(tint,.76),p(k*a,-.03,sg*b),p(k*top,rise-.03,0),.153,.132)
        if tiles:
            n=ceil(2*a/.224)
            for i in range(n):
                r=-a+(i+.5)*(2*a/n)
                t=min(1.,(a-abs(r))/max(hip,.01))
                tube(T,shade(tint,1.067+.091*cos(i*7.23)),p(r,.018,sg*b),p(r,.018+rise*t,sg*b*(1-t)),.046,5)
            n=ceil(b/.34)
            for i in range(1,n):
                t=i/n
                beam(T,shade(tint,.765),p(-a+hip*t,.012+rise*t,sg*b*(1-t)),p(a-hip*t,.012+rise*t,sg*b*(1-t)),.023,.025)
        # expressed rafters, barge and soffit under eaves
        for i in range(ceil(half*2/.595)):
            s=-half+.18+i*.595
            if abs(s)>half-.07:continue
            beam(T,'775442',p(s,-.095,sg*(b-.045)),p(s,-.095+slope*(e+.035),sg*(side-.08)),.083,.073)
        if along:band(D,'685445',x,y-.074,z+sg*(side+e*.42),w+.05,.066,e*.98)
        else:band(D,'685445',x-sg*(side+e*.42),y-.074,z,e*.98,.066,d+.05)
    tube(T,shade(tint,.85),p(-top-.087,rise+.055,0),p(top+.087,rise+.055,0),.113,8)
def window(x,y,z,w,h,n=2,shutter=False,bar=False,c='d6d4c4',blind=False,vert=False,sg=-1):
    def part(g,k,s,t,offset,u,v,b):
        if vert: band(g,k,x+sg*offset,y+t,z+s,b,v,u)
        else:band(g,k,x+s,y+t,z+sg*offset,u,v,b)
    part(D,char,0,0,.051,w+.134,h+.127,.067)
    for j in range(n):
        s=w*(j+.5)/n-w/2
        part(G,('445761','526673','40515b','566879')[j%4],s,0,.093,w/n-.024,h-.025,.025)
        part(G,('758383','84959a','6b7d87')[j%3],s,-.31*h,.109,w/n-.036,.266*h,.018)
    for i in range(n+1):part(D,c,i*w/n-w*.5,0,.121,.041 if i not in (0,n) else .065,h+.03,.052)
    for v in [-.5,-.127,.5]:part(D,c,0,v*h,.12,w+.067,.056 if v!=-.127 else .039,.053)
    part(D,shade(c,.83),0,-h*.5-.069,.116,w+.23,.096,.205)
    if shutter:
        for k in [-1,1]:
            part(D,'78503d',k*(w*.5+.225),0,.079,.38,h+.105,.081)
            for j in range(8):part(D,'976247',k*(w*.5+.225),(j-3.5)*h/8,.136,.374,.034,.044)
    if bar:
        for high in [-.48,-.08]:
            part(Z,'dedfd6',0,h*high,.303,w+.162,.04,.049)
            for j in [-1,1]:part(Z,'d0d0c3',j*w*.51,h*high,.204,.033,.036,.256)
        for j in range(ceil(w/.129)+1):
            part(Z,'d7d9d3',w*(j/ceil(w/.129)-.5),-.265*h,.303,.022,.451*h,.022)
    if blind:
        part(D,'966f42',.12*w,.04*h,.176,w*.7,h*.94,.039)
        for j in range(17):part(D,'b99862',.12*w,(j-8)*h*.053+.042*h,.201,.7*w,.02,.02)
        for s in [-.15,.393]:part(D,'6c5238',s*w,.042*h,.214,.019,.94*h,.023)
def door(x,y,z,w=1.4,c='785240',rear=False):
    s=1 if rear else -1
    band(D,char,x,y+1.157,z+s*.068,w+.132,2.148,.118)
    n=ceil(w/.113)
    for i in range(n):band(D,c,x-w*.5+(i+.5)*w/n,y+1.129,z+s*.145,w/n-.042,1.995,.057)
    for k in [-.5,0,.5]:band(D,'5b4435',x+w*k,y+1.159,z+s*.177,.055,2.137,.051)
    for h in [.22,1.06,2.096]:band(D,'745644',x,y+h,z+s*.189,w+.051,.069,.059)
    band(D,'b89352',x+.064,y+1.08,z+s*.232,.039,.208,.063)
    band(W,'bcb39d',x,y+.03,z+s*.251,w+.39,.131,.484)
def eave(x,y,z,w,d,tint='525b62',stays=False):
    a=x-w*.5;h=y-.26*d
    pts=[(a,y,z+.04),(a+w,y,z+.04),(a+w,h,z-d),(a,h,z-d)]
    face(T,tint,pts)
    band(T,'524333',x,h-.062,z-d,w,.148,.099)
    tube(T,'797969',(a,h-.053,z-d-.066),(a+w,h-.053,z-d-.066),.05)
    for j in range(ceil(w/.228)+1):
        xx=a+j*w/ceil(w/.228)
        tube(T,shade(tint,1.13),(xx,y+.01,z+.02),(xx,h+.01,z-d),.036,5)
    if stays:
        for k in [-1,1]:band(D,oak,x+k*(w*.5-.17),H+(h-H)*.5,z-d+.115,.108,h-H,.108)
def pipe(x,y,z,h):
    tube(Z,'aea392',(x,y+.084,z-.143),(x,y+h-.253,z-.143),.04)
    tube(Z,'aba293',(x,y+h-.253,z-.143),(x+.027,y+h-.04,z-.497),.039)
    for i in (.21,.44,.78):band(Z,'776a5d',x,y+i*h,z-.093,.105,.046,.156)
def plaster(x,y,z,w,d,h):
    frame(x,y,z,w,d,h,'eee9d5',False,True)
    band(D,'e5dfcc',x,y+h+.002,z,w+.36,.173,d+.351)
    band(D,'656768',x,y+h+.104,z,w+.389,.051,d+.373)
    for a in [-1,1]:
        for q in [0.,.545]:band(Z,'595b5c',x,y+h+.14+q,z+a*d/2,w+.13,.049,.043)
        for j in range(ceil(w/.19)+1):band(Z,'626260',x-w/2+w*j/ceil(w/.19),y+h+.42,z+a*d/2,.028,.57,.027)
        band(Z,'525252',x+a*w*.5,y+h+.69,z,.045,.052,d)
        for j in range(ceil(d/.3)+1):band(Z,'626260',x+a*w*.5,y+h+.42,z-d*.5+d*j/ceil(d/.3),.03,.557,.03)
def warmwing(x,y,z,w,d,h,wall='785544',end=True):
    frame(x,y,z,w,d,h,wall,True,True)
    roof(x,y+h,z,w,d,1.03,'59616e',not end,0,.323)
    window(x,y+1.584,z-d*.5,w*.65,1.31,3,c='aa967b')
def room_back(x,z,w,d,h):
    window(x,H+h-1.5,z+d*.5,min(w*.59,3.04),1.15,3,c='bdb293',sg=1)
    window(x+w/2,H+h-1.63,z+.236,min(d*.45,1.84),1.08,2,vert=True,sg=1)
    window(x-w/2,H+h-1.6,z-.41,min(d*.45,1.67),1.18,2,vert=True)
    if h>4.6:
        window(x-.509,H+1.487,z+d*.5,min(w*.36,1.77),.77,2,sg=1)
        window(x-w/2,H+1.436,z+.168,min(d*.45,1.74),.998,2,vert=True)
def frontages():
    # 08:25 a dark cedar house, tall white end-wall; low cross-wing returns in front.
    x,z=15.62,5.446
    frame(x,H,z,5.25,3.579,3.01,'73503a',True,True)
    frame(15.027,H+3.01,5.649,3.982,3.161,2.473,'835743',True)
    roof(15.027,H+5.483,5.649,3.982,3.161,1.312,'464c59',False,0,.407,edge=.479)
    window(14.985,H+4.147,4.0685,1.865,1.556,c='cebca5')
    door(15.07,H,3.657,1.546)
    eave(15.02,H+2.921,4.064,4.692,1.29)
    warmwing(17.557,H,4.974,1.854,3.597,2.782,'6c4936',False)
    room_back(15.027,5.649,3.982,3.161,5.483)
    pipe(13.417,H,3.642,2.87)
    # Butter plaster, sliding rain shutters, Juliet bars, wide off-centre hip.
    x,z=23.842,6.551;w,d=7.108,4.526;fr=z-d/2
    frame(x,H,z,w,d,2.938,'876552',True,True)
    frame(x-.19,H+2.938,z+.14,w-.45,d-.29,2.602,'f0debf')
    roof(x-.19,H+5.54,z+.14,w-.45,d-.29,1.44,'5f626a',True,1.497,.555,edge=.585)
    for xx,ww in [(22.012,1.892),(25.313,2.04)]:window(xx,H+4.073,fr+.285,ww,1.364,2,True,True,'e6e2d5')
    window(24.83,H+1.34,fr,3.493,1.808,4,blind=True)
    door(21.387,H,fr);eave(x,H+3.036,fr+.18,w+.45,1.147,stays=True)
    room_back(x-.19,z+.14,w-.45,d-.29,5.54)
    pipe(27.172,H,fr,2.975)
    # Garden house with an L-shaped portico facing the exterior taps.
    x,z=31.832,7.339;w,d=6.128,4.715;fr=z-d/2
    frame(x,H,z,w,d,3.258,'ceb99a',False,True)
    roof(x,H+3.258,z,w,d,1.307,'626771',True,1.1,.399)
    window(32.821,H+1.646,fr,3.37,1.653,4,c=oak,blind=True)
    door(29.86,H,fr);eave(29.92,H+2.774,fr,2.254,1.608,stays=True)
    room_back(x,z,w,d,3.258);pipe(34.775,H,fr,3.263)
    # Deep gable at the mirror, exposed dark timber vertical doors, misaligned ridges.
    x,z=49.833,6.774;w,d=5.064,5.539;fr=z-d/2
    frame(x,H,z,w,d,3.212,'65483c',True,True)
    roof(x,H+3.212,z,w,d,1.38,'424c59',False,0,.417,edge=.534)
    window(48.603,H+1.459,fr,2.005,1.737,3,c='84674b',blind=True)
    door(50.968,H,fr,1.768);eave(x,H+2.695,fr,5.443,.909)
    room_back(x,z,w,d,3.212);pipe(52.198,H,fr,2.677)
    window(47.301,H+1.67,7.324,1.76,1.44,2,blind=True,vert=True)
    # Stucco parapet over a pale glazed sun room. East corner set back for common return.
    plaster(56.283,H,7.82,4.253,4.72,5.186)
    for xx in (55.222,57.133):window(xx,H+3.854,5.46,1.492,1.188)
    band(D,'e5cf98',56.315,H+1.369,4.887,4.55,2.675,1.229)
    band(T,'beb18f',56.315,H+2.72,4.889,4.847,.12,1.614)
    window(55.605,H+1.413,4.272,2.79,1.89,4,c='d9bb7d')
    door(57.817,H,4.272,1.117);pipe(54.17,H,4.292,2.703)
    box(None,char,(56.315,H+1.287,4.887),(4.55,2.697,1.229),hit=True)
    room_back(56.283,7.82,4.253,4.72,5.186)
    door(57.535,H,10.18,1.137,rear=True)
    # Two uneven windows on the upper storey of the house above the descent.
    x,z,w,d=66.958,7.201,6.352,5.226;fr=z-d*.5
    frame(x,H,z,w,d,5.729,'76503e',True,True)
    roof(x,H+5.729,z,w,d,1.343,'4e535b',True,.622,.397,edge=.493)
    band(D,'e7dfcd',x,H+5.481,fr-.044,w+.047,.327,.082)
    band(D,'554032',x,H+2.925,fr-.061,w+.021,.161,.126)
    window(65.165,H+4.139,fr,1.354,1.656,2,bar=True)
    window(68.204,H+4.139,fr,2.595,1.652,3,bar=True)
    window(65.109,H+1.503,fr,1.66,1.473,3,blind=True)
    door(67.162,H,fr,1.403)
    window(68.993,H+1.61,fr,1.798,1.356,2,c='9d8471')
    eave(66.913,H+2.753,fr,6.756,.751)
    pipe(69.989,H,fr,2.691)
    room_back(x,z,w,d,5.729)
    # Pale square air unit, ring and grille, placed UNDER the high window, not on it.
    band(Z,'c8c5b7',64.569,H+.775,fr-.295,.854,.562,.442)
    tube(Z,'717474',(64.708,H+.775,fr-.524),(64.708,H+.775,fr-.545),.208,14)
    for i in range(-3,4):band(Z,'aaa99d',64.709,H+.775+i*.05,fr-.551,.316,.015,.008)
    for x0 in [64.25,64.89]:band(Z,'9a9383',x0,H+.265,fr-.353,.068,.538,.069)
    warmwing(71.378,H,6.76,2.334,3.772,2.969,'83604a')
    # White wall with a low wing and an exposed open veranda, rather than a facade panel.
    x,z,w,d=76.112,8.123,5.212,4.381;fr=z-d*.5
    frame(x,H,z,w,d,3.683,'e5dcc8',False,True)
    roof(x,H+3.683,z,w,d,1.509,'666b74',True,0,.479)
    window(77.064,H+1.698,fr,2.741,1.698,3,c='896b52')
    door(74.592,H,fr);eave(76,H+3.054,fr,5.732,1.866,stays=True)
    band(D,'80604d',76.16,H+.217,fr-.797,5.291,.137,1.595)
    room_back(x,z,w,d,3.683)
    # Landmark flat roof and an adjoining stone-and-timber bay well behind the curve.
    plaster(84.758,H,7.71,5.692,4.815,6.423)
    for i in (0,1):
        for x0 in [83.43,85.99]:window(x0,H+1.829+i*2.992,5.3025,2.02,1.37,2,c='8b8680')
    eave(85.3,H+3.453,5.298,4.741,.716,tint='848077')
    room_back(84.758,7.71,5.692,4.815,6.423)
    warmwing(88.81,H,7.847,2.231,4.505,3.196,'79594b')
    # Final house: lower hip, narrow clerestory, tiled carriage entry off-set.
    x,z,w,d=98.129,7.152,6.996,5.115;fr=z-d*.5
    frame(x,H,z,w,d,3.082,'604c40',True,True)
    roof(x,H+3.082,z,w,d,1.343,'5b6064',True,1.813,.364)
    door(95.631,H,fr,1.592)
    window(99.249,H+1.415,fr,3.698,1.71,5,shutter=True,c='a5856b')
    eave(95.834,H+2.534,fr,2.866,1.358,stays=True)
    room_back(x,z,w,d,3.082)
