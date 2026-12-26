"""Hand-built attic table. Work in metres, y up, x right, z toward the visitor.
Run from the project root: python3 tools/build_attic_table.py
No reference frames, textures, outside models, fonts or game exports are inputs.
"""
import json,struct,random
from pathlib import Path
from math import pi,tau,cos,sin,sqrt,hypot,dist,atan2
from collections import defaultdict
from functools import lru_cache
from contextlib import contextmanager
import numpy as np

R=random.Random(81023)
G=defaultdict(lambda:[[],[],[],[]])
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);O=(0,0,0)
def plus(a,b):return a[0]+b[0],a[1]+b[1],a[2]+b[2]
def minus(a,b):return a[0]-b[0],a[1]-b[1],a[2]-b[2]
def mul(a,k):return a[0]*k,a[1]*k,a[2]*k
def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def unit(v):
    s=dot(v,v)
    assert s>1.e-27,v
    return mul(v,s**-.5)
def mix(a,b,t):return plus(a,mul(minus(b,a),t))
def sat(v):return min(max(v,0),1)
def smooth(t):
    t=sat(t);return t*t*(3-2*t)
def polar(x,y,a):return x*cos(a)-y*sin(a),y*cos(a)+x*sin(a)

@lru_cache(None)
def dye(s):
    if isinstance(s,tuple):return s
    return tuple(int(s[j:j+2],16)/255 for j in [0,2,4])
def tint(c,k):return tuple(min(1,u*k) for u in dye(c))

# Identical poses for inlays, metal layers and their sculpted backing.
pose=(O,X,Y,Z)
def vec(p):
    _,a,b,c=pose
    return plus(plus(mul(a,p[0]),mul(b,p[1])),mul(c,p[2]))
def point(p):return plus(pose[0],vec(p))
@contextmanager
def frame(base=O,x=X,y=Y,z=Z):
    global pose
    old=pose
    pose=(point(base),vec(x),vec(y),vec(z))
    try:yield
    finally:pose=old

def vertex(g,p,n,c):
    v,norm,colors,ind=G[g]
    v.append(point(p));norm.append(vec(n));colors.append(dye(c));return len(v)-1
def face(g,c,pts,n=None):
    if n is None:n=unit(cross(minus(pts[1],pts[0]),minus(pts[2],pts[0])))
    ids=[vertex(g,p,n,c) for p in pts]
    for i in range(2,len(ids)):
        G[g][3].extend((ids[0],ids[i-1],ids[i]))
def grid(g,rows,wrap=False,closed=False,reverse=False):
    for j in range(0 if closed else 1,len(rows)):
        prev,cur=rows[j-1],rows[j]
        for k in range(0 if wrap else 1,len(cur)):
            a,b,d,e=prev[k-1],prev[k],cur[k],cur[k-1]
            G[g][3].extend((a,d,b,a,e,d) if reverse else (a,b,d,a,d,e))
def strip_tube(g,c,path,r,count=9,axis=None,loop=False,caps=True,oval=1.):
    """Sweep a round/elliptical profile with a transported frame."""
    ring=[];xs=None
    for i,p in enumerate(path):
        a=path[i-1] if i or loop else path[0]; b=path[(i+1)%len(path)] if i+1<len(path) or loop else path[-1]
        t=unit(minus(b,a))
        if axis is not None:xs=axis
        if xs is None:xs=X if abs(t[0])<.88 else Z
        zs=unit(cross(t,xs));xs=unit(cross(zs,t))
        s=r if isinstance(r,(float,int)) else r[i]
        points=[];row=[]
        for j in range(count):
            q=tau*j/count
            normal=unit(plus(mul(xs,cos(q)),mul(zs,sin(q)/oval)))
            v=plus(p,plus(mul(xs,s*cos(q)),mul(zs,s*oval*sin(q))))
            points.append(v);row.append(vertex(g,v,normal,c))
        ring.append(row)
        if caps and not loop:
            if i==0:face(g,tint(c,.83),points[::-1],mul(t,-1))
            if i==len(path)-1:face(g,tint(c,.92),points,t)
    grid(g,ring,True,loop)
def rod(g,c,p,q,r,n=10,r2=None):
    strip_tube(g,c,[p,q],[r,r if r2 is None else r2],n)
def oval_loop(g,c,o,a,b,rx,ry,r,count=24,sides=7):
    line=[plus(o,plus(mul(a,rx*cos(tau*i/count)),mul(b,ry*sin(tau*i/count)))) for i in range(count)]
    strip_tube(g,c,line,r,sides,axis=unit(cross(a,b)),loop=True)
def contour(w,d,r,n=4):
    line=[]
    for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(n+1):
            a=pi*.5*(i+j/n)
            line.append((u*(w*.5-r)+r*cos(a),v*(d*.5-r)+r*sin(a),cos(a),sin(a)))
    return line
def slab(g,c,o,dimensions,r=.002,b=.00045,segments=4):
    """Rounded rectangle with shoulder, rolled edge and separate flat caps."""
    x,y,z=o;w,h,d=dimensions
    r=min(r,min(w,d)*.47)
    b=min(b,r*.88,h*.43)
    row=[]
    rings=[(-h*.5,b,-pi/2),(-h*.5+b*.31,b*.19,-.7),(-h*.5+b,0,0),(h*.5-b,0,0),(h*.5-b*.31,b*.19,.7),(h*.5,b,pi/2)] if b>0 else [(-h*.5,0,0),(h*.5,0,0)]
    for j,(dy,inset,a) in enumerate(rings):
        points=[];ids=[]
        for u,v,nx,nz in contour(w-2*inset,d-2*inset,r-inset,segments):
            p=(x+u,y+dy,z+v)
            color=tint(c,[.72,.79,.95,1.,1.09,1.][j]) if b else c
            ids.append(vertex(g,p,(nx*cos(a),sin(a),nz*cos(a)),color));points.append(p)
        row.append(ids)
        if j==0:face(g,tint(c,.73),points,(0,-1,0))
        if j==len(rings)-1:face(g,c,points[::-1],Y)
    grid(g,row,True,False,True)
def panel(g,c,outline,z0,z1):
    # CCW polygon in x,y, lit from +z
    face(g,c,[(u,v,z1) for u,v in outline],Z)
    face(g,tint(c,.75),[(u,v,z0) for u,v in outline[::-1]],(0,0,-1))
    for i,(x,y) in enumerate(outline):
        a,b=outline[i-1]
        face(g,tint(c,.82),[(a,b,z0),(x,y,z0),(x,y,z1),(a,b,z1)],unit((y-b,a-x,0)))
def stroke(g,c,p,q,w,out,bulge=.00008):
    # Narrow tapered scrapes, with an irregular midpoint rather than decals.
    d=unit(cross(minus(q,p),out));a=plus(p,mul(out,bulge));b=plus(q,mul(out,bulge))
    m=mix(a,b,.40)
    face(g,c,[a,plus(m,mul(d,w)),b,plus(m,mul(d,-w*.58))],out)
def ellipsoid(g,c,o,sz,n=14,m=8):
    rows=[]
    for i in range(m+1):
        a=(i/m-.5)*(pi-.045)
        row=[]
        for j in range(n):
            u=tau*j/n
            d=(cos(u)*cos(a),sin(a),sin(u)*cos(a))
            p=plus(o,tuple(a*b for a,b in zip(d,sz)))
            norm=unit(tuple(a/b for a,b in zip(d,sz)))
            row.append(vertex(g,p,norm,c))
        rows.append(row)
    grid(g,rows,True,False,True)
    for i in [0,m]:
        a=(i/m-.5)*(pi-.045)
        pts=[(o[0]+sz[0]*cos(tau*j/n)*cos(a),o[1]+sz[1]*sin(a),o[2]+sz[2]*sin(tau*j/n)*cos(a)) for j in range(n)]
        face(g,c,pts if i==0 else pts[::-1],(0,1 if i else -1,0))

def desk():
    g='SchoolDesk';k='EnamelFrame'
    # The unoccupied desk adjoining the stored stool. Rounded timber edge and
    # a pressed steel book shelf suspended from bent tube legs as in the loft.
    slab(g,'724936',(0,-.019,0),(.936,.036,.562),.012,.0036,7)
    slab(g,'533527',(0,-.034,0),(.931,.012,.556),.014,.0028,6)
    for i,c in enumerate(['855f4b','87604a','845f4a','805b48']):
        slab(g,c,(0,-.00315,(i-1.5)*.1405),(.935,.00630,.14025),.0063,.00058,4)
    # Broken fine splits have distinct starts and lengths, never lettering.
    for i in range(139):
        x=R.uniform(-.446,.435);z=R.uniform(-.274,.274)
        u=min(.461,x+R.uniform(.005,.12))
        stroke(g,R.choice(['73503d','94725b','a58066','6b4939']),(x,0,z),(u,0,z+R.uniform(-.002,.002)),R.uniform(.00012,.00065),Y,.000055+R.random()*.000045)
    for s in [-1,1]:
        for z in [-.171,.186]:
            rod(k,'6b6054',(s*.435,-.002,z),(s*.435,.0003,z),.0028,12)
            stroke(k,'4f463d',(s*.435-.002,.00030,z+.0006),(s*.435+.002,.00030,z-.0006),.00033,Y)
    slab(k,'736e60',(0,-.169,-.006),(.821,.013,.45),.023,.003)
    slab(k,'898476',(0,-.104,-.221),(.815,.131,.019),.006,.002)
    for s in [-1,1]:
        slab(k,'857f70',(s*.4,-.104,-.005),(.018,.131,.439),.007,.0025)
        x=s*.416
        path=[(x,-.737,-.225),(x,-.348,-.211),(x,-.115,-.197)]
        for j in range(1,8):
            t=.5*pi*j/7
            path.append((x,-.115+.057*sin(t),-.14-.057*cos(t)))
        for j in range(8):
            t=.5*pi*j/7
            path.append((x,-.115+.057*cos(t),.14+.057*sin(t)))
        path.extend([(x,-.348,.211),(x,-.737,.225)])
        strip_tube(k,'a09b88',path,.0124,12,axis=X)
        rod(k,'9f9986',(x,-.513,-.217),(x,-.513,.217),.0098)
        for a in [-1,1]:
            rod(k,'504b40',(x,-.748,.225*a),(x,-.714,.225*a),.0153,12,.014)
            rod(k,'605b50',(x,-.737,.225*a),(x,-.734,.225*a),.016,12)
            rod(k,'928a78',(x,-.232,.204*a),(x*.745,-.154,.198*a),.008,9)
        slab(k,'766f61',(s*.348,-.178,0),(.032,.011,.42),.004,.001,2)
    rod(k,'9a9382',(-.416,-.399,-.209),(.416,-.399,-.209),.0115)
    rod(k,'8a816e',(-.406,-.168,.211),(.406,-.168,.211),.0097)

def diary():
    g='DiaryLeather';p='DecklePages'
    a=.335;u=(cos(a),0,sin(a));v=(-sin(a),0,cos(a))
    with frame((-.241,0,.098),u,Y,v):
        for y in [.00147,.01855]:
            slab(g,'573a2a',(0,y,0),(.106,.00294,.176),.0074,.00086,6)
        slab(g,'835b43',(.00035,.0198,-.0003),(.1049,.00222,.1749),.0071,.00071,6)
        # Exposed text block with individual signatures and staggered deckle.
        slab(p,'9e8664',(.0001,.010,0),(.099,.0146,.168),.004,.0009,4)
        for i in range(12):
            y=.00335+i*.001145
            slab(p,R.choice(['cfb895','dfccac','d8c49f','efe3c6','d1b997']),(.0008,y,R.uniform(-.00045,.00045)),(.098+R.uniform(-.00055,.00065),.00110,.1682),.0025,.00014,2)
        for i in range(27):
            a=R.uniform(-.040,.039);y=R.uniform(.004,.016)
            stroke(p,'8e775a',(a,y,.0848),(min(.046,a+R.uniform(.002,.013)),y+.0001,.08478),.00019,Z)
        for i in range(21):
            z0=R.uniform(-.08,.067);y=R.uniform(.004,.016)
            stroke(p,'ab9170',(.0503,y,z0),(.0503,y+.00013,z0+.008),.0002,X)
        # Cupped binding with raised ribs; bookmark emerges from between sheets.
        strip_tube(g,'68452f',[(-.0477,.0107,-.0866),(-.0477,.0107,-.084),(-.0477,.0107,.083),(-.0477,.0107,.0866)],[.0064,.0079,.0079,.0064],16,axis=X,oval=1.30)
        for z in (-.071,-.064,.063,.070):
            strip_tube(g,'76503b',[(-.048,.01074,z-.0017),(-.048,.01074,z-.001),(-.048,.01074,z+.001),(-.048,.01074,z+.0017)],[.0076,.00845,.00845,.0076],16,axis=X,oval=1.27)
        for x,c in [(-.042,'543323'),(-.0411,'aa7c56')]:
            rod(g,c,(x,.02086,-.080),(x,.02086,.080),.00038,6)
        ribbon=[(-.043,.008,.081),(-.043,.0074,.085),(-.043,.0045,.088),(-.042,.00113,.09),(-.041,.00093,.099)]
        strip_tube(p,'596946',ribbon,.00178,8,axis=X,oval=.21)
        strip_tube(p,'849f6a',[(x+.00065,y+.00036,z) for x,y,z in ribbon],.00021,5,axis=X,oval=.5)
        # Thin, irregularly worn tooling around the rounded cover.
        for d,c in [(0.,'4b3023'),(.00066,'a17853')]:
            path=[(.00035+x,.021023,z-.0003) for x,z,_,_ in contour(.098-2*d,.168-2*d,.005,7)]
            strip_tube(g,c,path,.00024,5,axis=Y,loop=True,oval=.70)
        for i in range(58):
            x=R.choice((-.0458,.0464));z=-.077+(i%29)*.0055
            if i%10==8:continue
            stroke(g,R.choice(['b78961','aa7c55','a27250']),(x,.02094,z),(x,.02094,z+.0024),.00022,Y)
        for x,z in [(-.032,-.046),(.034,-.062),(-.013,.039),(.026,.062),(-.034,.073),(.015,-.08),(.036,-.026)]:
            v=R.uniform(-1.1,1.1)
            for j in range(R.randint(2,6)):
                l=R.uniform(.0018,.007)
                t=z+j*.0014
                stroke(g,R.choice(['583925','65432d','6a4733','9c7251']),(x,.021,t),(x+l,.021,t+l*v),.00045,Y)
        for sx in [-1,1]:
            for sz in [-1,1]:
                for j in range(4):
                    u=.0415-j*.0007;w=.074+j*.00083
                    stroke(g,R.choice(['513327','9d6e47','62412e']), (sx*u,.02109,sz*w),(sx*(u-.0046),.02097,sz*(w+.0036)),.00065,Y)
        # Actual leather tongue emerges from the rear and rolls over the fore edge.
        profile=[(.043,.0028),(.051,.0028),(.055,.0045),(.0562,.008),(.0562,.0175),(.0550,.0201),(.0532,.022),(.050,.0227),(.042,.0227),(.025,.0227),(.016,.0227),(.012,.0227),(.0063,.0227)]
        rows=[]
        for i,(x,y) in enumerate(profile):
            a,b=profile[max(i-1,0)],profile[min(i+1,len(profile)-1)]
            n=unit((b[1]-a[1],a[0]-b[0],0));w=.0095 if i<11 else (.0072 if i==11 else .0014)
            row=[]
            for j in range(12):
                t=tau*j/12
                q=plus((x,y,w*cos(t)),mul(n,.00172*sin(t)))
                row.append(vertex(g,q,unit(plus(mul(n,sin(t)),mul(Z,.55*cos(t)))), '956947' if j not in (0,6) else '65422c'))
            rows.append(row)
        grid(g,rows,True)
        for side in [-1,1]:
            stroke(g,'ad815b',(.014,.02399,side*.0068),(.051,.02399,side*.0068),.00024,Y)
        for z in (-.0117,.0117):
            slab(g,'674430',(.0257,.0226,z),(.0117,.0051,.0039),.0011,.00058)
        slab(g,'754a33',(.0257,.0251,0),(.0116,.00262,.0255),.0012,.00091)
        slab(g,'9a7051',(.02555,.02639,0),(.0099,.00103,.0248),.001,.00034)
        for z in [-.0102,.0102]:
            rod(g,'5a3828',(.022,.02692,z),(.0246,.02692,z),.00033,6)
        stroke(g,'5c3a29',(.037,.02437,-.003),(.045,.02437,-.0027),.00034,Y)

def fabric():
    g='LinenKnot';m='WalnutStaves'
    a=.380;u=(cos(a),0,-sin(a));v=(sin(a),0,cos(a))
    with frame((-.120,-.000566,.033),u,Y,v):
        # Two non-identical exposed ends; the longer one continues out the back.
        for i,(x,h,za,zb,r) in enumerate([(-.006,.0206,-.398,.252,.0084),(.010,.020,.006,.198,.0075)]):
            off=.009 if i else -.0014
            ox=lambda z:x+off*smooth((z-.16)/.042)
            oy=lambda z:h-.005*smooth((z-.155)/.103)
            line=[(ox(z),oy(z),z) for z in [za,za+.003,.13,.16,.179,zb-.002,zb]]
            strip_tube(m,'805537' if i else '755034',line,[r*.86,r,r,r,r*.97,r,r*.85],14,axis=X)
            rod(m,'a47b52',(ox(zb),oy(zb),zb),(ox(zb),oy(zb),zb+.0004),r*.81,14)
            for n in (.32,.65):
                oval_loop(m,'805837',(ox(zb),oy(zb),zb+.00047),X,Y,r*n,r*n*.86,.00022,13,5)
            for j in range(9):
                phi=R.uniform(.45,2.87)
                z=zb-R.uniform(.008,.026)
                q=lambda t:(ox(t)+r*cos(phi),oy(t)+r*sin(phi),t)
                stroke(m,R.choice(['533324','5c3b28','9c7150']),q(z),q(z+.007),.00032,(cos(phi),sin(phi),0))
            if not i:
                for k in range(6):
                    t=1.42+k*.21
                    z=-.35+R.random()*.117
                    stroke(m,'593823',(x+r*cos(t),h+r*sin(t),z),(x+r*cos(t+.05),h+r*sin(t+.05),z+.040),.00020,(cos(t),sin(t),0))
        def sheet(t,u):
            # Sculpt shallow spiral gathers around the bones of the bundle.
            a=t*tau
            amp=1.-.23*smooth((u-.88)/.12)-.15*smooth((.074-u)/.074)
            gather=.0015*sin(a*3+u*11)+.00071*cos(a*7-u*13)+.0016*sin(u*15+a*1.5)
            rx=(.0266+gather)*amp;ry=(.0199+gather*.75)*amp
            zz=-.154+.306*u+(.0017+.004*(1.-sin(pi*u)))*sin(a+u*8)
            yy=.0209+ry*sin(a)
            return rx*cos(a),max(.0008,yy),zz
        rows=[]
        for i in range(31):
            u=i/30;row=[]
            for j in range(32):
                t=j/32
                n=unit(cross(minus(sheet(t+.0004,u),sheet(t-.0004,u)),minus(sheet(t,u+.0004),sheet(t,u-.0004))))
                row.append(vertex(g,sheet(t,u),n,'efe9df' if i not in [0,30] else 'd4ccc4'))
            rows.append(row)
        grid(g,rows,True)
        for u,s in [(0,-1),(1,1)]:
            line=[sheet(j/32,u) for j in range(32)]
            strip_tube(g,'d4cec4',line,.00079,6,axis=Z,loop=True)
            for j in range(32):
                t=tau*j/32;v=tau*(j-1)/32
                edge=lambda a:(.0137*cos(a),.0209+.0095*sin(a),.149 if s>0 else -.15)
                face(g,'cbc6c0' if j%4 else 'b8b2aa',[line[j-1],line[j],edge(t),edge(v)],(0,0,s))
        # Loose folded selvage laid along the left of the bundle.
        flap=[]
        for i in range(29):
            u=i/28;z=-.157+.310*u
            x=-.0331-.0019*sin(pi*u*5)
            line=[]
            for w,h,c in [(x,.00141,'ded8d0'),(x+.0018,.00274,'e8e4da'),(-.028,.004,'e0dacf'),(-.022,.012,'d1c9c1'),(-.0205,.019,'bbb4ae')]:
                line.append(vertex(g,(w,h+.00085*sin(u*28+w*80),z+(w+.033)*.28),unit((-.56,1,.04)),c))
            flap.append(line)
        grid(g,flap,False,False,True)
        path=[(-.0331-.0019*sin(pi*i/28*5),.00152,-.157+.310*i/28) for i in range(29)]
        strip_tube(g,'bbb0a6',path,.00065,6)
        for s,z in [(.33,.01),(.27,.41),(.38,.60),(.21,.89)]:
            for i in range(4):
                t=s+.005*sin(i*1.6);u=z+i*.011
                a=sheet(t,u);b=sheet(t+.035*R.uniform(.52,1.29),u+.004)
                n=unit((a[0],a[1]-.021,0))
                stroke(g,'a19b96',a,b,.00027,n,.00039)
        for zz in [-.15,.147]:
            oval_loop(g,'d6d0c9',(0,.0206,zz),X,Y,.0218,.016,.00196,26,9)
        # Twisted central knot, broad folded left and right tails, short rear tag.
        ellipsoid(g,'ece6de',(.0003,.030,.1575),(.0084,.0092,.0086),16)
        oval_loop(g,'d0c9c1',(-.001,.030,.157),Y,Z,.0089,.0087,.0019,18,8)
        def tail(o,delta,wide,flip=False):
            rows=[];crease=[]
            def sample(t,s):
                x,y,z=plus(o,mul(delta,t))
                f=wide*(.19+.85*sin(pi*t)**.77)
                return (x+s*f*.21, y+sin(pi*t)*.006+f*(.46*abs(s)-.16)+.002*s, z+f*s*(1. if not flip else -1.)-.004*sin(pi*t))
            for i in range(13):
                t=i/12;row=[]
                for j in range(7):
                    s=j/3-1;n=unit((-.13*s,1.,-.52*s))
                    p=sample(t,s)
                    row.append(vertex(g,p,n,['d8d1c9','e5dfd9','ded7d2','c8c0b9','eae4dc','f7f3ed','ebe6dc'][j]))
                    if j==3:crease.append(p)
                rows.append(row)
            grid(g,rows)
            strip_tube(g,'c7bfb6',crease[:8],.00046,5)
        tail((-.004,.034,.158),(-.028,-.029,.022),.0103)
        tail((.004,.033,.1585),(.031,-.006,.004),.0100,True)
        tail((-.006,.016,-.15),(-.015,-.010,-.022),.0074)

BR='BurnishedBrass';WA='ChestWalnut';FE='ForgedChain';CU='ShieldLocks'
HINGE=.136
def bow(g,c,x0,x1,r,inside,start=0,end=pi,count=48):
    # Extruded circular shell, not a half-sphere or faceted triangular roof.
    def p(x,d,a):return (x,HINGE+d*sin(a),d*cos(a))
    for part in range(4):
        rows=[]
        for i in range(count+1):
            a=start+(end-start)*i/count
            n=(0,sin(a),cos(a))
            if part==0: pts=[p(x0,r,a),p(x1,r,a)]
            elif part==1:pts=[p(x1,inside,a),p(x0,inside,a)];n=mul(n,-1)
            elif part==2:pts=[p(x0,inside,a),p(x0,r,a)];n=mul(X,-1)
            else:pts=[p(x1,r,a),p(x1,inside,a)];n=X
            rows.append([vertex(g,d,n,c) for d in pts])
        grid(g,rows)
    for a in (start,end):
        face(g,tint(c,.7),[p(x0,r,a),p(x1,r,a),p(x1,inside,a),p(x0,inside,a)],(0,-cos(a),sin(a)))

def chains():
    # Each link is a bent, closed rod with a genuine opening. Alternate the
    # link plane along the three arched, splayed routes. All three continue
    # behind and beneath the chest, in the gap between its feet.
    total=0
    for s in (-1,0,1):
        path=[]
        def pt(k,y,z,ny,nz):
            path.append(((s*k,y,z),unit((0,ny,nz))))
        for i in range(32):
            t=i/32; a=t*pi
            k=.018+.067*smooth(t/.44)-.011*smooth((t-.73)/.27)
            rise=.091+.003*sin(pi*t*3)**2
            pt(k,HINGE+rise*sin(a),rise*cos(a),sin(a),cos(a))
        pt(.074,HINGE,-.091,0,-1)
        pt(.074,.028,-.091,0,-1)
        for j in range(1,9):
            t=pi*.5*j/8
            pt(.074,.028-.0215*sin(t),-.0695-.0215*cos(t),-sin(t),-cos(t))
        for j in range(9):
            t=pi*.5*j/8
            pt(.074,.028-.0215*cos(t),.0695+.0215*sin(t),-cos(t),sin(t))
        for j in range(1,11):
            t=j/10
            pt(.074-.060*t,.028+.075*t,.091+.003*t,0,1)
        pt(.016,.122,.096,0,1)
        path.append(path[0]);d=[0.]
        for (p,_),(q,_) in zip(path,path[1:]):d.append(d[-1]+dist(p,q))
        n=round(d[-1]/.01265/2)*2;step=d[-1]/n
        def sample(f):
            f%=d[-1]
            j=next(i for i,v in enumerate(d) if v>f)
            p,w=path[j-1];q,h=path[j]
            t=(f-d[j-1])/(d[j]-d[j-1])
            return mix(p,q,t),unit(mix(w,h,t))
        total+=n
        for i in range(n):
            f=i*step+step*(.16+s*.10)
            o,norm=sample(f)
            t=unit(minus(sample(f+.0048)[0],sample(f-.0048)[0]))
            a=unit(cross(norm,t));b=unit(cross(t,a))
            tilt=(i%2)*pi/2+.12*sin(f*34+s*1.7)+.14*s
            e=plus(mul(a,cos(tilt)),mul(b,sin(tilt)))
            contour3=[]
            for sign in [-1,1]:
                for j in range(7):
                    theta=(j/6-.5)*pi
                    u=sign*(.00450+.00394*cos(theta));v=sign*.00394*sin(theta)
                    contour3.append(plus(o,plus(mul(t,u),mul(e,v))))
            strip_tube(FE,tint('514f54',R.uniform(.91,1.09)),contour3,.00178,7,axis=cross(t,e),loop=True)
    print('Individually formed links:',total)

def shield(x,y,z,angle):
    a=cos(angle);b=sin(angle)
    with frame((x,y,z),(a,b,0),(-b,a,0),Z):
        arch=[(-.0108,.008,-.0023),(-.0108,.013,-.0023)]
        for i in range(1,15):
            t=i*pi/14
            arch.append((-.0108*cos(t),.013+.0108*sin(t),-.0023))
        arch.append((.0108,.008,-.0023))
        strip_tube(CU,'99704b',arch,.00225,9,axis=Z)
        # Broad five-sided plate, recessed escutcheon and open dark keyway.
        shape=[(-.0153,.0096),(-.0154,-.0037),(-.0136,-.0061),(-.0021,-.0131),(.0021,-.0131),(.0136,-.0061),(.0154,-.0037),(.0153,.0096),(.0137,.0115),(-.0137,.0115)]
        for size,q,t,c in [(1.,-.004,.0021,'624232'),(.968,.00205,.00285,'ce925f'),(.896,.0028,.00325,'81583e'),(.822,.00318,.00365,'bd875d')]:
            panel(CU,c,[(x*size,y*size) for x,y in shape],q,t)
        rod(CU,'422d27',(0,.0044,.00361),(0,.0044,.00397),.00225,13)
        panel(CU,'3d2b25',[(-.001,.0031),(-.00168,-.0066),(.00168,-.0066),(.001,.0031)],.00363,.00391)
        for s in [-1,1]:
            rod(CU,'d6a374',(s*.010,.0068,.00358),(s*.010,.0068,.004),.00057,8)
        stroke(CU,'e2b184',(-.009,.0083,.00364),(-.004,.0083,.00364),.00027,Z)

def chest():
    with frame((.139,0,.101)):
        # Four low feet exactly meet the timber around the three chain runs.
        for x in (-.094,.094):
            for z in (-.0645,.0645):
                slab(BR,'8b622f',(x,.0078,z),(.022,.0156,.029),.002,.001,3)
        slab(WA,'4e382b',(0,.074,0),(.214,.122,.159),.004,.0015)
        slab(WA,'604b3a',(0,.075,0),(.210,.105,.160),.002,.00073)
        for s in [-1,1]:
            slab(WA,'48362b',(s*.1068,.072,0),(.0026,.102,.15),.0011,.0004)
        for i in range(5):
            y=.026+i*.017
            for s in (-1,1):
                stroke(WA,'4a382f',(-.078,y,.08012),(.082,y+.00019,.08013),.00017,Z)
                stroke(WA,'32271f',(s*.10815,y,-.066),(s*.10815,y,.068),.00015,(s,0,0))
        # Angular end grain and dark under-lip inside the gold hoops.
        for s in [-1,1]:
            p=[(s*.106,HINGE+.0792*sin(pi*j/36),.0792*cos(pi*j/36)) for j in range(37)]
            face(WA,'4f3a2e',p,(s,0,0))
        bow(WA,'3e2b23',-.106,.106,.0795,.074)
        for j in range(6):
            a,b=j*pi/6,(j+1)*pi/6
            bow(WA,['6a5544','6e5846','715b48','6e5543','66503d','5d4838'][j],-.105,.105,.0801,.0793,a+.0013,b-.0013,11)
        for s in [-1,1]:
            a,b=sorted([s*.0864,s*.110])
            x=(a+b)*.5
            bow(BR,'734d27',a-.00048,b+.00048,.0826,.0698)
            bow(BR,'d7b360',a,b,.0836,.071)
            for x0 in [a,b]:
                bow(BR,'845d33',x0-.00029,x0+.00029,.08372,.0823)
            # Top bands are lightly rolled into catches of light.
            bow(BR,'ebce7f',a+.0004,a+.00126,.08386,.0833)
            for sign in [-1,1]:
                slab(BR,'775028',(x,.073,sign*.072),(.0239,.116,.0215),.00055,.00031,2)
                slab(BR,'c7a059',(x,.072,sign*.072),(.0232,.112,.0225),.00093,.00048,2)
        for mid,h,w,d,c in [(.022,.019,.220,.167,'c5a357'),(.121,.019,.220,.166,'c9a352'),(.137,.0177,.222,.169,'d9b55b')]:
            slab(BR,'714c2e',(0,mid-.0004,0),(w-.00039,h+.00126,d-.00039),.0014,.00046,2)
            slab(BR,c,(0,mid,0),(w,h,d),.0015,.00054,3)
        for x in [-.065,.065]:
            slab(BR,'90612e',(x,.134,-.085),(.028,.025,.004),.0011,.0006)
            rod(BR,'c59c51',(x-.015,.135,-.088),(x+.015,.135,-.088),.0035,9)
        # Sparse irregular nicks in the rim and faint scratches on the lid.
        for x,y,z,angle in [(-.107,.143,.0845,-1.52),(-.084,.139,.0845,1.41),(.031,.131,.0845,1.65),(-.073,.119,.083,1.7),(.091,.092,.08325,.2),(-.107,.060,.08325,.15),(-.045,.021,.0835,-.03),(.036,.026,.0835,.34),(.097,.025,.0835,-1.39)]:
            for j in range(R.randint(2,4)):
                length=R.uniform(.003,.009)
                xx=x+j*.0016*sin(angle);yy=y+j*.0015*cos(angle)
                stroke(BR,'8c6336',(xx,yy,z),(xx+length*cos(angle),yy+length*sin(angle),z),.00033,Z,.00013)
        for x,t in [(-.064,.91),(-.074,.928),(.025,1.03),(.031,.51),(-.092,.91),(.091,1.13),(.096,.528),(.093,.46),(-.101,.40)]:
            m=BR if abs(x)>.085 else WA
            r=.08385 if m==BR else .0804
            for j in range(R.randint(2,5)):
                a=t+.021*j
                length=R.uniform(.002,.009 if m==BR else .021)
                q=min(.1093,x+length)
                stroke(m,'8f6837' if m==BR else '4f382b',(x,HINGE+r*sin(a),r*cos(a)),(q,HINGE+r*sin(a),r*cos(a)),.00032,(0,sin(a),cos(a)))
        chains()
        oval_loop(FE,'4a4442',(0,.123,.097),X,Y,.020,.013,.00245,30,9)
        oval_loop(FE,'5c5450',(0,.114,.100),X,Y,.013,.015,.00233,28,8)
        shield(-.0127,.095,.106,.375)
        shield(.0116,.094,.111,-.292)
        shield(.0213,.116,.115,.725)
        shield(-.0066,.121,.119,-.054)

def footprint(keys):
    points=sorted(set((x,z) for g in keys for x,y,z in G[g][0]))
    def half(p):
        h=[]
        for x,z in p:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(z-h[-2][1]) <= (h[-1][1]-h[-2][1])*(x-h[-2][0]):h.pop()
            h.append((x,z))
        return h[:-1]
    return np.array(half(points)+half(points[::-1]))
def separating_gap(a,b):
    gaps=[]
    for hull in [a,b]:
        for v in hull-np.roll(hull,1,axis=0):
            e=np.array([v[1],-v[0]])/np.linalg.norm(v)
            u=a@e;w=b@e
            gaps.append(max(u.min()-w.max(),w.min()-u.max()))
    return max(gaps)
def audit():
    props={'diary':['DiaryLeather','DecklePages'],'cloth':['WalnutStaves','LinenKnot'],'chest':[BR,WA,FE,CU]}
    groups={}
    for tag,keys in props.items():
        v=np.array([p for k in keys for p in G[k][0]])
        print(tag,'bounds',v.min(0).round(5),v.max(0).round(5))
        assert -.000001<=v[:,1].min()<=.000015
        assert np.max(abs(v[:,0]))<.467 and v[:,2].max()<.2805 and v[:,2].min()>-.343
        assert np.max(abs(v[v[:,1]<.002,2]))<.281
        a=footprint(keys)
        for prev,b in groups.items():
            g=separating_gap(a,b)
            print(prev,tag,'minimum separating plane gap (mm)',round(g*1000,2))
            assert g>.001
        groups[tag]=a
    print('Four feet on floor at B03 y',8.169+min(p[1] for p in G['EnamelFrame'][0]))
    assert abs(8.169+min(p[1] for p in G['EnamelFrame'][0])-7.421)<.0001

def export(path):
    doc={'asset':{'version':'2.0','generator':'Bird White / Attic still life'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'buffers':[{}],'bufferViews':[],'accessors':[]}
    blob=bytearray()
    def attr(a,kind,fmt,xyz=False):
        while len(blob)%4:blob.append(0)
        v={'buffer':0,'byteOffset':len(blob),'byteLength':a.nbytes}
        d={'bufferView':len(doc['bufferViews']),'componentType':fmt,'type':kind,'count':len(a)}
        if xyz:d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        if fmt==5121:d['normalized']=True
        doc['bufferViews'].append(v);doc['accessors'].append(d)
        blob.extend(a.tobytes());return len(doc['accessors'])-1
    total=0
    for j,(name,(pos,norm,col,indices)) in enumerate(G.items()):
        p=np.array(pos,dtype='<f4');n=np.array(norm,dtype='<f4');index=np.array(indices,dtype='<u4').reshape(-1,3)
        assert np.isfinite(p).all() and np.isfinite(n).all() and np.allclose(np.linalg.norm(n,axis=1),1,rtol=1e-5)
        a,b,c=p[index].transpose(1,0,2)
        f=np.cross(b-a,c-a)
        assert np.min(np.linalg.norm(f,axis=1))>1.e-13,name
        rev=(np.sum(f*n[index].mean(axis=1),axis=1)<0)
        index[rev]=index[rev][:,::-1]
        # Keep 16-bit indices and float pigments to preserve the difference
        # between warm, cool and dark browns even after Godot import.
        assert len(pos)<65534
        s=np.array(col)
        pigment=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
        colors=np.c_[pigment,np.ones(len(pos))].astype('<f4')
        d={'POSITION':attr(p,'VEC3',5126,True),'NORMAL':attr(n,'VEC3',5126),'COLOR_0':attr(colors,'VEC4',5126)}
        ix=attr(index.flatten().astype('<u2'),'SCALAR',5123)
        doc['materials'].append({'name':name,'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':.0,'roughnessFactor':.82}})
        doc['meshes'].append({'name':name,'primitives':[{'attributes':d,'indices':ix,'material':j}]})
        doc['nodes'].append({'name':name,'mesh':j});doc['scenes'][0]['nodes'].append(j)
        total+=len(index)
        print('%18s %6s vertices %6s triangles'%(name,len(pos),len(index)))
    while len(blob)%4:blob.append(0)
    doc['buffers'][0]['byteLength']=len(blob)
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    path.write_bytes(data)
    print('Result:',path,len(data),'bytes;',total,'triangles')

if __name__=='__main__':
    desk();diary();fabric();chest();audit()
    export(Path('assets/village/AtticDesk.glb'))
