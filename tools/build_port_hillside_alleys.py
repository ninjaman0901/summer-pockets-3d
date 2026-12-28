"""EP01 private walking-study edition. Usage: python tools/build_port_hillside_alleys.py /path/to/unchanged/902a8fc
The animated references establish local compositions, not a surveyed street network.
"""
from pathlib import Path
import random,sys,json
from math import sqrt,pi,tau,cos,sin,hypot,atan2,ceil
import numpy as np
from anime_mesh_lib import MeshBuilder,shade
from kato_grade import xyz_grade,Land,MAIN,TIERS,BACK,CROSS,FINAL,DEST,arc,split,rails,offset,xyz,lerp,rnd,length,write_data
from kato_houses import W,T,M,P,G,S,A,B,PILE,world,stamp,local,solid,wall,house,boards,lean,masonry,window
from kato_lots import lots
from kato_finish import tiled,street_detail
D=local(67681); RNG=random.Random(6748)
sprays=[];signs=[];checks=[];supports=[]
def spray(x,y,z,w,h,d):
    sprays.append([rnd(k) for k in (x,y,z,w,h,d,RNG.uniform(0,tau))])
def shift(p,v):return (p[0],p[1]+v,p[2])
def quad(g,col,a,b,c,d,colors=None):
    # Face-up triangles, including at a bend where the four heights differ.
    D.face(g,col,[a,b,c],vcols=None if not colors else colors[:3])
    D.face(g,col,[a,c,d],vcols=None if not colors else [colors[0],colors[2],colors[3]])
laid=[]
def marry(edge):
    # An entering ribbon inherits the exact grade under BOTH shoulders before
    # it fans away. Cap the longitudinal gradient at the heel so a pair of
    # sloping paths never form an ankle-high cross-wall in the overlap.
    if not laid:return edge
    tri=np.asarray(laid)
    p=tri[:,0];u=tri[:,1]-p;v=tri[:,2]-p
    det=u[:,0]*v[:,2]-u[:,2]*v[:,0]
    valid=abs(det)>.000001
    det[~valid]=1.
    p0=tri.reshape(-1,3)
    vec=np.roll(tri,-1,axis=1).reshape(-1,3)-p0
    dot=np.maximum(.0001,vec[:,0]**2+vec[:,2]**2)
    ret=[]
    for x,y,z in edge:
        dx=x-p[:,0];dz=z-p[:,2]
        su=(dx*v[:,2]-dz*v[:,0])/det
        sv=(dz*u[:,0]-dx*u[:,2])/det
        inside=(su>=-.0001)&(sv>=-.0001)&(su+sv<=1.0001)&valid
        if inside.any():
            y=float(np.max((p[:,1]+u[:,1]*su+v[:,1]*sv)[inside]))-.012
        else:
            t=np.clip(((x-p0[:,0])*vec[:,0]+(z-p0[:,2])*vec[:,2])/dot,0.,1.)
            dsq=(x-p0[:,0]-t*vec[:,0])**2+(z-p0[:,2]-t*vec[:,2])**2
            j=int(dsq.argmin());dist=sqrt(dsq[j])
            if dist<2.36:
                at=p0[j,1]+t[j]*vec[j,1]+.014
                y=float(np.clip(y,at-.72*dist,at+.72*dist))
        ret.append((x,y,z))
    # Distribute the final few centimetres along the entering run.
    for direction in [1,-1]:
        if direction==-1:ret.reverse()
        for i in range(1,len(ret)):
            a=ret[i-1];x,y,z=ret[i]
            rise=.836*hypot(x-a[0],z-a[2])
            ret[i]=(x,max(a[1]-rise,min(a[1]+rise,y)),z)
        if direction==-1:ret.reverse()
    return ret
def deck(path,half,is_main=False,is_back=False):
    pts=split(path,.7 if is_main else .24); ns=rails(pts)
    lo=[offset(p,n,-half) for p,n in zip(pts,ns)]
    hi=[offset(p,n,+half) for p,n in zip(pts,ns)]
    # The visible ribbon is millimetres above the walk surface. At each tie-in
    # ease the capsule onto it from BELOW the terrain instead of a vertical toe.
    if is_main:
        lo=list(map(xyz_grade,lo));hi=list(map(xyz_grade,hi))
        lo_vis=lo.copy();hi_vis=hi.copy()
        for edge in (lo,hi):
            for i in (0,1,-2,-1):
                x,y,z=edge[i]
                if i in (0,-1):edge[i]=(x,float(L(x,z))-.018,z)
                else:edge[i]=(x,y-.022,z)
    if not is_main:
        lo=marry(lo)
        hi=marry(hi)
        if path in TIERS:
            # Fade the crossfall inherited at the entry rather than carrying a
            # twist to the ridge. The natural grade is constant across each tier.
            for i in range(1,len(pts)):
                distance=abs(pts[i][1]-pts[0][1])
                y=.5*(lo[i][1]+hi[i][1])
                f=min(1,max(0,(distance-1.11)/1.50))
                for edge in ([lo_vis,hi_vis] if is_main else [lo,hi]):
                    x,h,z=edge[i]
                    last=edge[i-1]
                    rise=(.786 if distance<4.0 else .823)*hypot(x-last[0],z-last[2])
                    h=h+(y-h)*f
                    edge[i]=(x,max(last[1]-rise,min(last[1]+rise,h)),z)
    # Sweep a closed skirt into the actual soil; mitered top, not intersecting slabs.
    samples=[]
    for edge in ([lo_vis,hi_vis] if is_main else [lo,hi]):
        arr=np.array(edge)
        ys=L(arr[:,0],arr[:,2])
        floor=[(x,min(y-.24,f-.88),z) for (x,y,z),f in zip(edge,ys)]
        for i in range(len(edge)-1):
            top,next= edge[i:i+2]
            first,last=floor[i:i+2]
            if edge is lo or (is_main and edge is lo_vis):top,next,first,last=next,top,last,first
            color='877f73' if not is_main else 'a59b84'
            D.face(B,color,[shift(top,.006),shift(next,.006),last,first],vcols=[color,color,'665f53','665f53'])
            D.face(PILE,'808080',[shift(top,-.36),shift(next,-.36),last,first])
            supports.append([list(map(rnd,p)) for p in [top,next,last,first]])
        samples.append(floor)
    for k in [0,-1]:
        f=[lo_vis[k] if is_main else lo[k],hi_vis[k] if is_main else hi[k],samples[1][k],samples[0][k]]
        f[0],f[1]=shift(f[0],.006),shift(f[1],.006)
        D.face(S,'8d887b',f if k==0 else f[::-1])
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        edge=lo[j],lo[j+1],hi[j+1],hi[j]
        # X moving east: low (+Z), hi (-Z), dir cross (-Z) is +Y.
        quad(PILE,'808080',*edge)
        laid.extend([edge[:3],[edge[0],edge[2],edge[3]]])
        if is_main:
            edge=lo_vis[j],lo_vis[j+1],hi_vis[j+1],hi_vis[j]
        dh=.006
        for (s,e,ca,cb) in [(-1.,-.86,.74,.97),(-.86,.86,.97,.96),(.86,1.,.96,.72)]:
            col='bdb8ab' if is_main else 'b8b4a9'
            quad(A,col,shift(lerp(edge[0],edge[3],(s+1)*.5),dh),shift(lerp(edge[1],edge[2],(s+1)*.5),dh),shift(lerp(edge[1],edge[2],(e+1)*.5),dh),shift(lerp(edge[0],edge[3],(e+1)*.5),dh),[shade(col,k) for k in [ca,ca,cb,cb]])
        for side,edge in [(-1,lo),(1,hi)]:
            if j in [0,len(pts)-2]:continue
            a,b=edge[j],edge[j+1]
            def step(s,t):return shift(lerp(lo[s],hi[s],.5+side*(half+t)/half*.5),.015)
            q=[step(j,-.102),step(j+1,-.102),step(j+1,-.009),step(j,-.009)]
            if side<0:q.reverse()
            D.face(S,'a3a093',q)
            if j%4==2 and length(pts[j],pts[j+1])>.45:
                D.beam(M,'797972',shift(lo[j],.013),shift(hi[j],.013),.003,.012)
        checks.append([*map(rnd,edge[0]),*map(rnd,edge[1]),*map(rnd,edge[2]),*map(rnd,edge[3])])
def lane(path,width,lift,drain=True,urban=True):
    """Surface on the continuous terrain collider; a longitudinal spoon drain,
    covers and scuppers have no independent collision at ankle height."""
    pts=split(path,.32); n=rails(pts)
    widths=np.array([width(p) if callable(width) else width for p in pts])
    a=np.array(pts);nn=np.array(n)
    def strip(k,delta=0,dy=0):
        xz=a[:,:2]+nn*((k*widths+delta)[:,None])
        # Align each pavement and gutter edge with the *actual* east edge of
        # IslandRingRoad. The finish is seated under the ring surface. Cutting
        # square to the diagonal walk instead leaves one gutter out on grass.
        surface=lift+dy
        if path is FINAL:
            d=np.linalg.norm(a[:,:2]-a[-1,:2],axis=1)
            w=np.clip(1.-d/2.08,0.,1.); w=w*w*(3.-2.*w)
            # Measured edge strip through the three nearby source stations.
            alignment=float(np.interp(xz[-1,1],
                [44.0442,44.8050,45.5439,46.2828,47.0218],
                [-318.2406,-318.2690,-318.2968,-318.3246,-318.3524]))
            xz[:,0]+=(alignment-.066-xz[-1,0])*w
            r=np.clip(1.-d/.95,0.,1.); r=r*r*(3.-2.*r)
            surface=surface*(1.-r)+(.0758+dy*.037)*r
        return np.stack((xz[:,0],L(xz[:,0],xz[:,1])+surface,xz[:,1]),axis=1).tolist()
    strips=[strip(-1+k/6) for k in range(13)]
    outer=[strips[0],strips[-1]]
    for j in range(len(a)-1):
        pa,pb=outer
        c='d0c9bb' if urban else 'c1bbac'
        for u in range(12):
            f0,f1=[min(1,.80+min(v,12-v)*.104) for v in [u,u+1]]
            quad(A,c,strips[u][j],strips[u][j+1],strips[u+1][j+1],strips[u+1][j],[shade(c,v) for v in (f0,f0,f1,f1)])
        for edge in outer:
            e,f=edge[j],edge[j+1]
            D.face(S,'9b998d',[e,f,shift(f,-.27),shift(e,-.27)])
        if j%13==3 and drain and length(pts[j],pts[j+1])>.185:
            for k in range(12):D.beam(A,'9a968a',shift(strips[k][j],.009),shift(strips[k+1][j],.009),.005,.011)
    if not drain:return
    for s in [-1,1]:
        inner=strip(s,-s*.251,.009);channel=strip(s,-s*.230,.016)
        rim=strip(s,-s*.015,.016)
        for j,(p,q) in enumerate(zip(pts,pts[1:])):
            x,z,y=p
            if urban and ((-266.46<x<-259.75 and -1<z<7) or (-294.8<x<-289.6 and z<16.5 and s>0) or (x<-289 and z<16.2 and s<0)):continue
            if length(p,q)<.043:continue
            D.face(A,'68695f',[inner[j],inner[j+1],outer[s>0][j+1],outer[s>0][j]])
            if j%16 in [3,4] and length(p,q)>.18:
                D.face(M,'464844',[channel[j],channel[j+1],rim[j+1],rim[j]])
                for k in range(12):
                    f=(k+.5)/12
                    aa=lerp(channel[j],channel[j+1],f);bb=lerp(rim[j],rim[j+1],f)
                    D.beam(M,'84867f',shift(aa,.007),shift(bb,.007),.011,.023)
            else:
                t=min(.2,.009/length(p,q))
                D.face(S,D.tint('b9b7ab',.062),[lerp(channel[j],channel[j+1],t),channel[j+1],rim[j+1],lerp(rim[j],rim[j+1],t)])
def viewrail(path,half,side,start,end):
    """Three slightly weathered, painted steel tubes; local lookouts only."""
    ns=rails(path)
    foot=[offset(path[j],ns[j],(half-.058)*side) for j in range(start,end+1)]
    if path is MAIN:foot=list(map(xyz_grade,foot))
    run=0.;prev=-100.
    for j,q in enumerate(foot):
        if j:
            p=foot[j-1];run+=hypot(p[0]-q[0],p[2]-q[2])
            for k,h in enumerate([.37,.65,.945]):
                D.tube(M,'e1e2dc',shift(p,h),shift(q,h),.027 if k<2 else .036,8,caps=j==1 or j==len(foot)-1)
            D.beam(None,'777777',shift(p,.478),shift(q,.478),.96,.091,hit=True)
        if (j and run-prev<1.74 and j!=len(foot)-1):continue
        if j>0 and j<len(foot)-1 and hypot(foot[-1][0]-q[0],foot[-1][2]-q[2])<.79:continue
        prev=run
        D.tube(M,'c9cbc8',shift(q,-.08),shift(q,1.023),.055,10)
        D.tube(M,'929595',shift(q,-.017),shift(q,.088),.096,10)
        for h in (.37,.65,.945):
            D.tube(M,RNG.choice(['aaa79d','986949','b3aba1']),shift(q,h-.041),shift(q,h+.04),.066,8)
        D.tube(M,'ecede6',shift(q,1.024),shift(q,1.062),.057,9,r2=.047)
def sign(x,z,y,yaw,text):
    co,si=cos(yaw),sin(yaw)
    base=min(y-.37,float(L(x,z))-.17)
    D.box(W,'594337',(x,(y+1.262+base)*.5,z),(.078,y+1.262-base,.082),yaw=-yaw,hit=True)
    D.box(W,'976e48',(x+si*.068,y+1.092,z+co*.068),(.973,.277,.061),yaw=-yaw)
    D.box(P,'e0d3af',(x+si*.103,y+1.092,z+co*.103),(.927,.225,.021),yaw=-yaw)
    signs.append([text,rnd(x+si*.121),rnd(y+1.092),rnd(z+co*.121),rnd(yaw)])
def pole_run(points):
    prev=None
    for i,(x,z) in enumerate(points):
        y=float(L(x,z));t=y+8.26+RNG.uniform(-.3,.3)
        D.tube(M,'777776',(x,y-.43,z),(x,t,z),.133,12,.092,hit=True)
        for yy in [y+.23,y+1.85,t-1.7,t-.53,t-.41]:
            D.tube(M,'524e48',(x,yy,z),(x,yy+.065,z),.143 if yy<y+3 else .116,10)
        v=(points[min(len(points)-1,i+1)][0]-points[max(0,i-1)][0],points[min(len(points)-1,i+1)][1]-points[max(0,i-1)][1])
        d=hypot(*v);nx,nz=v[1]/d,-v[0]/d
        def pt(w,h):return (x+nx*w,t+h,z+nz*w)
        D.beam(M,'504945',pt(-1.08,-.483),pt(1.08,-.483),.096,.092)
        pins=[]
        for side in (-.89,-.49,.49,.89):
            D.tube(M,'d3d3bc',pt(side,-.435),pt(side,-.25),.051,7,r2=.046)
            D.tube(M,'b0b8af',pt(side,-.34),pt(side,-.296),.064,8)
            pins.append(pt(side,-.218))
        pins.append(pt(.081,-1.67))
        if prev:
            for k,(a,b) in enumerate(zip(prev,pins)):
                sag=hypot(a[0]-b[0],a[2]-b[2])*.027
                last=a
                for l in range(1,13):
                    f=l/12;q=shift(lerp(a,b,f),-4*f*(1-f)*sag)
                    D.tube(M,'34373c',last,q,.017 if k==4 else .011,5,caps=False)
                    last=q
        prev=pins
def torii(x=-262.65,z=-.72,gate_only=False):
    y=float(L(x,z))
    m=local();c='d5d4cb';dark='a8aaa6'
    for s in (-1,1):
        ax=s*1.986;bx=s*1.793
        m.tube(S,'888988',(ax,-.55,0),(ax,.225,0),.365,12,.31,hit=True)
        m.tube(S,'b2b1a8',(ax,.217,0),(ax,.332,0),.31,14,.284,hit=True)
        m.tube(P,c,(ax,.298,0),(bx,4.14,0),.224,16,.18,hit=True,c2='b5b5b3')
        m.tube(S,'b3b3ad',(bx,3.97,0),(bx,4.125,0),.253,14)
        solid(m,P,c,bx,4.124,0,.51,.122,.50)
        for k in range(13):
            f0=k/13;f1=(k+1)/13
            for h,w,d,color in [(4.09,.156,.433,'b6b6af'),(4.266,.196,.504,'deddd4'),(4.382,.057,.552,'b4b4ae')]:
                def p(f):return (s*2.93*f,h+.417*f**2.72,0)
                m.beam(P,color,p(f0),p(f1),w,d)
    solid(m,P,'dddbd0',0,3.34,0,4.964,.23,.213,bot_ao=.72)
    solid(m,P,'c8c8c0',0,3.711,0,.34,.625,.27)
    solid(m,M,'6a6459',0,3.728,.178,.56,.927,.103)
    solid(m,M,'394443',0,3.728,.238,.477,.844,.035)
    for i in range(3):
        solid(m,M,'9b906c',0,3.53+i*.205,.26,.071,.124,.013)
    def rope(t):return (1.84*(2*t-1),3.197-1.37*t*(1-t),.199)
    for j in range(30):
        a=rope(j/30);b=rope((j+1)/30);m.tube(W,'a99a78',a,b,.024,7,caps=False)
    for k in [.152,.375,.625,.848]:
        u,v,t=rope(k)
        for i in range(4):
            m.beam(P,'eee9dc',(u+(-1)**i*.027,v-i*.078,t),(u-(-1)**i*.027,v-(i+1)*.078,t),.098,.024)
    stamp(D,m,x,z,y,-.048,.99885)
    if gate_only:return
    wall(D,L,(-265.29,1.59),(-265.06,-5.06),1.58,'clay')
    wall(D,L,(-265.06,-5.06),(-265.18,-10.77),1.48,'clay')
    wall(D,L,(-265.29,1.59),(-268.08,2.30),1.45,'clay')
    wall(D,L,(-260.21,-.64),(-260.04,-5.46),1.19,'block',face=-1)
    wall(D,L,(-260.18,-6.04),(-260.26,-11.7),1.65,'clay',face=-1)
    # Two raised planters stop before the intersecting street, on opposite sides.
    wall(D,L,(-260.47,6.29),(-254.42,5.46),1.22,'clay',face=-1)
    wall(D,L,(-267.32,7.64),(-270.14,8.62),1.06,'block')
    for side in [-1,1]:
        for j in range(7):
            xx=x+side*RNG.uniform(3.6,5.2); zz=-7.88-j*1.41
            spray(xx,float(L(xx,zz))+2.32,zz,3.1,2.64,2.83)
def territory():
    country=[(x,z,y) for x,y,z in L.db['trails']['CountryRoad']]
    side=[(x,z,y) for x,y,z in L.db['trails']['SchoolLane']]
    # The continuous valley and farm walk remains a country track; tighter
    # pale cast concrete starts only at the first actual village buildings.
    lane(country[0:98][::-1],1.59,.08)
    lane(side[75:100],1.68,.099,False)
    def home_hw(p):
        x,z,y=p
        return float(np.interp(z,[14,24,31,38,41,43,44,46],[1.47,1.58,1.50,1.38,1.30,1.17,1.108,1.27]))
    lane(FINAL,home_hw,.091)
    for i,row in enumerate(lots(L.db)):house(D,L,row,i)
    torii()
    # Repair the exposed reverse sides of the original row without editing
    # their origin, silhouette, door, collision, roof or glazing assets.
    for j,z in enumerate([24.,32.,40.,48.]):
        m=local(782+j)
        col=['594639','665144'][j%2]
        for k in range(1+(j%2)):
            h=2.74+k*2.511
            lean(m,0,h,.054,5.115,.578,'5a5c63')
            for u in [-1.33,1.33]:
                if (k+j)%2:
                    for n in range(8):
                        solid(m,W,col,u+(n-3.5)*.196,h-.77,.19,.037,1.18,.049)
                    solid(m,W,col,u,h-1.21,.19,1.64,.078,.087)
        boards(m,0,.59,.061,5.34,.68,col,.129)
        m.tube(M,'706560',(2.47,-.14,.172),(2.47,3.45+j%2*2.52,.172),.041,8)
        stamp(D,m,-307.56,z,4.20,1.,0.)
    wall(D,L,(-305.11,20.55),(-306.06,25.98),1.03,'block',face=-1)
    wall(D,L,(-306.06,25.98),(-306.49,30.32),.87,'stone',face=-1)
    wall(D,L,(-306.49,30.32),(-306.91,34.65),.71,'block',face=-1)
    wall(D,L,(-306.91,34.65),(-307.03,38.34),.63,'stone',face=-1)
    wall(D,L,(-307.03,38.34),(-307.11,42.38),.48,'block',face=-1)
    wall(D,L,(-306.67,45.66),(-301.66,45.57),1.61,'clay',face=-1)
    wall(D,L,(-301.73,45.58),(-300.77,45.21),1.46,'clay',face=-1)
    wall(D,L,(-302.51,38.2),(-302.42,41.01),.77,'stone')
    wall(D,L,(-288.02,18.78),(-285.27,17.36),1.25,'block',face=-1)
    wall(D,L,(-289.68,11.96),(-285.77,10.83),1.23,'clay')
    wall(D,L,(-281.36,8.74),(-278.73,7.51),.62,'stone')
    wall(D,L,(-276.02,12.11),(-273.99,11.31),1.21,'clay',face=-1)
    wall(D,L,(-274.6,5.34),(-272.13,4.32),1.15,'block')
    wall(D,L,(-253.03,-.49),(-249.37,-.76),1.47,'block')
    # Clipped evergreen garden edge and small eave shrubs.
    for x,z,n,dx,dz,h in [(-305.98,21.57,7,-.064,.585,1.31),(-306.8,27.1,5,-.053,.62,1.13),
       (-307.12,34.81,6,-.031,.57,.92),(-306.49,46.05,8,.589,0,1.92),
       (-289.37,11.23,7,.56,-.21,1.55),(-278.61,13.48,4,.505,-.22,1.04),
       (-285.38,17.99,5,-.51,.274,1.56),(-272.61,3.44,5,-.622,.202,1.36)]:
        for k in range(n):
            a=x+dx*k;b=z+dz*k;g=float(L(a,b))
            spray(a,g+h+.13*RNG.random(),b,.89,.87,.85)
    pole_run([(-245.47,4.1),(-252.67,.142),(-267.13,2.71),(-276.52,6.71),(-289.11,12.09),(-298.25,17.66),(-305.72,26.37),(-306.89,35.37),(-306.58,45.37)])
    sign(-298.08,18.26,float(L(-298.08,18.26)),1.88,'↖ 加藤家')
def doorsteps():
    # Original berthing asset stays byte-identical. Its 30 hillside houses
    # have window pairs and a narrow sill, not a modelled interior doorway.
    homes=json.loads((DEST/'dock_homes.json').read_text())
    for i,(x,y,z,w,d,h) in enumerate(homes[:30]):
        j=next(j for j,b in enumerate([7,14,20,26,30]) if i<b)
        line=np.array(TIERS[j][::-1])
        front=x+d*.5; over=front+.96
        # Favour the HIGHER end of a sloping frontage. Each stair reaches the
        # grade at its own centre instead of repeating three free-floating boxes.
        options=[]
        for at in (-1.34,1.34):
            zz=z+at
            level=np.interp(zz,line[:,1],line[:,2])
            gap=np.interp(zz,line[:,1],line[:,0])-over
            delta=y+.115-level
            cost=abs(delta-.26)+max(0,-delta)*1.4
            options.append((cost,zz,level,gap,delta))
        _,zz,level,gap,delta=min(options)
        small=local(921+i)
        color=['58483b','655143','5c4942'][i%3]
        window(small,0,1.20,.254,1.248,2.03,'40332c',color,i,True)
        lean(small,0,2.57,.16,1.78,.73,'51585f')
        solid(small,M,'a39787',.799,1.02,.32,.227,.33,.145)
        stamp(D,small,front,zz,y,1.,0.)
        # Existing stone sill is 0.965 m deep; use its inside portion where
        # the opposing eaves and the footpath are close together.
        run=max(.14,min(.84,gap-.44))
        n=max(1,min(5,int(ceil(max(delta,.04)/.176))))
        if delta>.031:
            for k in range(n):
                hi=y+.115-delta*(k+.24)/n
                lo=level-.47
                if hi>lo+.01:
                    solid(D,S,D.tint('a5a195'),over+run*(k+.5)/n,(hi+lo)*.5,zz,run/n+.018,hi-lo,1.11,bot_ao=.65)
            D.beam(None,'808080',(over-.15,y+.08,zz),(over+run,level-.082,zz),.126,1.05,hit=True)
        if gap>1.24:
            qz=z-(zz-z)*1.37
            sy=float(np.interp(qz,line[:,1],line[:,2]))
            spray(over+.026,max(sy,y)+.42,qz,.63,.87,.73)
            D.tube(S,'a37356',(over+.042,sy-.07,qz),(over+.042,max(sy,y)+.33,qz),.162,8,.216)
    shutter_shed()
def shutter_shed(level=8.24):
    # Shuttered shed immediately below the first lookout, covered by a short
    # vermilion sheet. Its two ridged sliding leaves have different widths.
    m=local()
    solid(m,P,'c5c1b3',0,.38,-1.07,3.75,3.55,2.14,hit=True)
    m.fluted_corrugated_wall(M,-1.75,.035,1.75,.035,.08,2.06,'bdc3bd',.093,.024,False)
    for u in [-1.79,.35,1.79]:solid(m,M,'7b7974',u,1.06,.073,.068,2.12,.106)
    for j in range(14):
        solid(m,M,'8b8e8b',0,.17+j*.13,.077,3.5,.017,.031)
    lean(m,0,2.34,-2.24,4.2,2.73,'9e4437',True)
    stamp(D,m,-32.55,22.06,level,.072,.9974)
    for i in range(6):
        x=-30.7-i*.644;z=22.51+RNG.uniform(-.25,.4)
        spray(x,float(L(x,z))+.34,z,1.01,.821,.95)
def garden():
    # Mature foliage stands beside, not across, the lit face of the lane.
    for i,(x,z) in enumerate([(-23.9,20.85),(-27.19,20.58),(-30.96,16.95),(-35.2,16.78),
           (-38.48,11.65),(-45.91,9.62),(-49.4,9.95),(-56.27,9.19),(-62.6,10.22),
           (-69.21,10.55),(-74.65,15.62),(-84.26,15.08),(-92.32,9.3),(-99.43,8.91)]):
        y=float(L(x,z))
        if i in [0,1,2,3,4,5,8,10,11]:
            spray(x,y+.54,z,1.15,1.05,1.13)
            spray(x+.29,y+.77,z-.51,1.19,1.24,1.47)
            continue
        D.tube(W,'513c2b',(x,y-.34,z),(x-.36,y+3.67,z-.18),.118,8,.053)
        for u in (-1,1):
            a=x+u*.82;c=z+u*.47
            D.tube(W,'594739',(x-.156,y+2.48,z-.12),(a,y+3.62,c),.071,7,.033)
            spray(a,y+4.25,c,2.55,2.08,2.21)
        spray(x-.59,y+4.92,z,2.91,2.39,2.76)
    # A small fan palm crowns the old stone spillway.
    x,z=-35.30,21.31; y=float(L(x,z))
    D.tube(W,'735745',(x,y-.14,z),(x+.12,y+1.17,z),.179,10,.146)
    for i in range(14):
        a=i*tau/14;u=cos(a);v=sin(a)
        start=(x+.12,y+1.12,z)
        for j in range(8):
            t=(j+1)/8
            end=(x+.12+u*1.15*t,y+1.12+2.33*t-1.93*t*t+(i%3)*t*.15,z+v*1.15*t)
            D.beam(W,'7f9348',start,end,.018,.018)
            for side in [1,-1]:
                tip=(end[0]+v*side*.22+u*.14,end[1]-.13,end[2]-u*side*.22+v*.14)
                D.face(P,RNG.choice(['528139','799447','72994e']),[start,tip,end])
            start=end

def port():
    deck(MAIN,1.021,True)
    for path in TIERS:deck(path,.816)
    deck(BACK,.797)
    for p in CROSS:deck(p,.732)
    lane([MAIN[-1],(-103.69,13.45,4.82),(-105.67,15.14,4.82)],1.04,.078,False,False)
    # Keep open the actual cross streets and the entry steps at every end.
    for a,b,s in [(18,22,1),(25,28,1),(34,39,1),(44,48,1),(54,61,1)]:
        viewrail(MAIN,1.021,s,a,b)
    viewrail(TIERS[2],.816,-1,1,6)
    sign(-37.52,1.37,23.34,.22,'← 加藤家')
    sign(-46.57,2.28,26.16,1.55,'← 加藤家')
    # Local enamel marker clipped to the seaward rail at the lookout.
    D.box(M,'40607d',(-35.658,22.74,4.46),(.028,.29,.239))
    doorsteps();garden()
    sign(-11.48,20.58,float(L(-11.48,20.58)),1.435,'坂道・加藤家')

    sign(-35.34,12.04,float(L(-35.34,12.04)),.0,'↑ 海見坂')
    sign(-105.13,17.10,float(L(-105.13,17.10)),2.04,'加藤家 ↗')
    sign(-110.92,12.9,float(L(-110.92,12.9)),.916,'← 加藤家')

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit(__doc__)
    L=Land(sys.argv[1])
    port()
    territory()
    tiled(D)
    street_detail(D,L,FINAL,spray,wall)
    from kato_corner import detail
    detail(D,L,spray)
    D.export(DEST/'PortHillsideAlleys.glb')
    write_data('port_alleys_sprays.json',sprays)
    country=[(x,z,y) for x,y,z in L.db['trails']['CountryRoad']]
    landing=[(-103.69,13.45,4.82),(-105.67,15.14,4.82)]
    scenic=MAIN[:49]+TIERS[2][1:5]+CROSS[0][1:]+TIERS[3][1::-1]+MAIN[64:]+landing
    data={'rise':xyz(MAIN+landing),'scenic':xyz(scenic),'alleys':[xyz(p) for p in TIERS+[BACK]+CROSS],
         'village':xyz(country[35:252][::-1]),'final':xyz(FINAL),'signs':signs,
         'retaining_panels':len(supports),'torii':[-262.65,rnd(L(-262.65,-.72)),-.72],
         'houses':[[rnd(v) for v in p[:7]] for p in lots(L.db)]}
    write_data('kato_walk.json',data)
    print(len(sprays),'sprays | panels',len(checks),'| retaining edges',len(supports))
