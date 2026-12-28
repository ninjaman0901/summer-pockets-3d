"""An original courtyard study. Run from the Godot project:
blender -b -t 2 --factory-startup --python-exit-code 1 -P tools/build_naruse_court.py

Dimensions are local (X, up, Z) metres; the viewer enters from +Z.
No sampled artwork or textures. World placement and material in naruse_court.gd.
"""
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, floor
from random import Random
import json, struct, sys

import bpy
from mathutils import Vector as V
base = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/"tools"))
import build_landmarks as b

rng=Random(430721)
rand=rng.uniform
pick=rng.choice
rock='Stonework'
tiles='Kawara'
thatch='Reed'
wood='Cypress'
glass='PaperGlass'
plaster='Lime'
green='Garden'
detail='SmallDetails'
coll='CourtSolids-colonly'
D='3d3437'; W='684a3a'; INK='362d2c'; C='996e51'; M='686563'; ST='ada99e'; PL='eee7d5'; T='617181'
O=V((0,0,0))
U=V((0,1,0))
def tint(c,m): return ''.join('%02x'%max(1,min(255,round(m*int(c[i:i+2],16)))) for i in (0,2,4))
def box(g,c,x,y,z,w,h,d,a=0): b.box(g,c,(x,y,z),(w,h,d),a)
def hull(x,y,z,w,h,d,a=0): box(coll,'ff00aa',x,y,z,w,h,d,a)
def beam(g,c,p,q,w,h=None): b.beam(g,c,p,q,w,h)
def line(g,c,p,q,r,s=None,n=8): b.tube(g,c,p,q,r,s,n)
def face(g,c,v,up=False):
    if up and (V(v[1])-V(v[0])).cross(V(v[2])-V(v[0])).y<0: v=v[::-1]
    b.pts(g,c,v,[tuple(range(len(v)))])
def fan(g,c,v):
    p=sum((V(i) for i in v),O)/len(v)
    for i,x in enumerate(v): face(g,c,[v[i-1],x,p],True)
def loft(g,c,a,d,r=0):
    for i,p in enumerate(a): face(g,tint(c,rand(1-r,1+r)) if r else c,[a[i-1],p,d[i],d[i-1]])
def path(g,c,pts,r,n=6):
    for i in range(1,len(pts)): line(g,c,pts[i-1],pts[i],r,n=n)

def fieldstone(g,c,x,y,z,rx,ry,rz,n=9,noise=.16):
    a=rand(0,tau)
    v=[(rand(1-noise,1+noise)*rx*cos(a+i*tau/n),rand(1-noise,1+noise)*rz*sin(a+i*tau/n)) for i in range(n)]
    rings=[]
    for j,(r,h) in enumerate(((.75,-.94),(1,-.24),(.84,.53),(.44,.91))):
        ring=[(x+vx*r+rx*h*.09,y+(h+rand(-noise,noise))*ry,z+vz*r) for vx,vz in v]
        if rings: loft(g,tint(c,(.7,.69,.92,1.04)[j]),rings[-1],ring,noise*.6)
        rings.append(ring)
    fan(g,tint(c,1.07),ring)
    face(g,tint(c,.63),rings[0])

def slab(g,c,x,y,z,w,h,d,f=.02,r=.04,a=0):
    q=min(d,w)*.18
    xl=w*.5; zl=d*.5
    corners=[(-xl,-zl+q),(-xl+q,-zl),(xl-q,-zl),(xl,-zl+q),(xl,zl-q),(xl-q,zl),(-xl+q,zl),(-xl,zl-q)]
    edge=[(sx+rand(-r,r),sz+rand(-r,r)) for sx,sz in corners]
    def rim(s,t): return [(x+(sx*cos(a)-sz*sin(a))*(1-s/xl),y+t,z+(sz*cos(a)+sx*sin(a))*(1-s/zl)) for sx,sz in edge]
    lo=rim(0,-h); shoulder=rim(0,-f); top=rim(f,0)
    face(g,c,top,True); loft(g,tint(c,.87),lo,shoulder,.055);loft(g,tint(c,1.12),shoulder,top,.035)

def ground_sampler():
    raw=(base/"assets/village/ground.glb").read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    meta=json.loads(raw[20:n+20])
    ground=next(m for m in meta['meshes'] if m['name']=='IslandGround-col')
    acc=meta['accessors'][ground['primitives'][0]['attributes']['POSITION']]
    view=meta['bufferViews'][acc['bufferView']]
    assert acc['componentType']==5126 and view.get('byteStride',12)==12
    offset=n+28+view.get('byteOffset',0)+acc.get('byteOffset',0)
    h={(round(x),round(z)): y for x,y,z in struct.iter_unpack('<3f',raw[offset:offset+12*acc['count']]) if -402<x<-368 and -61<z<-31}
    def get(u,v):
        x,z=-383-v,-45+u
        a,c=floor(x*.5)*2,floor(z*.5)*2
        s,t=(x-a)*.5,(z-c)*.5
        if ((a+790)//2+(c+344)//2)%2:
            if s+t>1: a,c,s,t=a+2,c+2,s-1,t-1
        elif s>t: a,s=a+2,s-1
        else: c,t=c+2,t-1
        return (1-abs(s)-abs(t))*h[a,c]+abs(s)*h[a+(2 if s>=0 else -2),c]+abs(t)*h[a,c+(2 if t>=0 else -2)]-4.52
    return get
grade=ground_sampler()

def masonry(x0,x1,z,lo,hi,side=False):
    # Split, weathered courses with real setbacks, not a flat repeating photo.
    x=(x0+x1)*.5; y=(hi+lo)*.5
    a,b0=(z,x) if side else (x,z)
    w,d=(.36,x1-x0) if side else (x1-x0,.36)
    box(rock,M,a,y,b0,w,hi-lo,d)
    hull(a,y,b0,w+.05,hi-lo,d+.05)
    rows=max(1,round((hi-lo)/.37)); pitch=(hi-lo)/rows
    for j in range(rows):
        x=x0
        while x<x1-.018:
            end=min(x1,x+rand(.48,.92))
            if x1-end<.32: end=x1
            n=(x+end)/2; t=z+rand(-.014,.014)
            a,b0=(t,n) if side else (n,t)
            c=tint(pick(['a6a59e','9b9c97','959693','b4aa96','a39d93']),(.91+.09*j/rows)*rand(.89,1.08))
            slab(rock,c,a,lo+(j+1)*pitch-.008,b0,end-x-.014,pitch-.007,.442,.027,.01,pi/2 if side else 0)
            x=end

def terrace():
    # The court is retained over unmodified hillside triangles.
    # Buff compacted soil fills the foreground: the stone thresholds stop
    # at the doors. West alignment and exterior stairs are map choices.
    box(rock,'d7c8aa',0,-.783,0,16.0,1.566,15.96)
    hull(0,-.775,0,16,1.55,16)
    for side in [-1,1]:
        masonry(-8.04,8,side*7.99,-1.4,.54,True)
        box(rock,'b7b4aa',side*8,.59,0,.51,.1,16.33)
    masonry(-7.8,7.8,-7.88,-1.37,.57)
    for x0,x1 in [(-7.78,.43),(3.57,7.78)]:
        masonry(x0,x1,7.93,-1.49,.323)
        box(rock,'c2bdb0',(x0+x1)/2,.365,7.93,x1-x0+.075,.087,.523)
        hull((x0+x1)/2,.354,7.93,x1-x0,.12,.472)
    # The gate opens directly onto a short flight of segmented granite.
    # A single, continuous ramp collider removes the stair-lip stutter.
    for x in [.397,3.603]:
        slab(rock,'898d8a',x,.188,7.93,.523,.24,.56,.028,.008)
        slab(rock,'a3a197',x,.928,7.93,.394,.76,.418,.025,.009)
        slab(rock,'b4b3a8',x,1.032,7.93,.478,.114,.481,.023,.008)
        hull(x,.505,7.93,.425,1.01,.476)
    for i in range(9):
        z=8+i*.48; y=-.14*i
        box(rock,'88857d',2,y-.1,z+.24,2.97,.18,.48)
        w=rand(1.04,1.9)
        for x,span in [(.51+w*.5,w),(3.49-(2.98-w)*.5,2.98-w)]:
            slab(rock,tint('bdbab0',rand(.93,1.03)),x,y+.014,z+.24,span-.009,.186,.477,.013,.004)
        for x in [.38,3.62]:
            box(rock,'8b8980',x,(y-1.35)/2,z+.24,.285,1.57+y,.498)
            slab(rock,'aba698',x,y+.163,z+.24,.331,.082,.495,.013,.004)
    # Upward surface; sides supported by solid slabs matching the cheek rise.
    face(coll,'ff00aa',[(.48,0,7.97),(3.52,0,7.97),(3.52,-1.31,12.4),(.48,-1.31,12.4)],True)
    for x in [.37,3.63]:
        a=[(u,v,z) for u in [x-.14,x+.14] for v,z in [(.201,7.92),(-1.11,12.34)]]
        face(coll,'ff00aa',[a[0],a[1],a[3],a[2]],True)
        for i in [0,2]:
            p,q=a[i:i+2]
            face(coll,'ff00aa',[p,q,(q[0],-1.57,q[2]),(p[0],-1.57,p[2])][::1 if i==2 else -1])
        hull(x,-1.25,12.31,.288,.291,.057)
    # Narrow set-down at the veranda; there is no paved cross in the yard.
    slab(rock,'c9beab',-3.391,.068,1.044,3.38,.09,.362,.019,.012)
    for i in range(685):
        x,z=rand(-7.55,7.53),rand(.05,7.7)
        if x>3.51 and z<5.53: continue
        a=rand(.014,.063)
        face(rock,pick(['c4b79f','e3d6be','cbbb9d','e5d5b7']),[(x,.005,z),(x+a,.005,z+a*.51),(x-a*.69,.005,z+a*.62)],True)
    garden_fence()

def garden_fence():
    # View from the shut door: green diamond mesh above a low rubble wall.
    # Interrupted at BOTH masonry posts. No bar, mesh or collider spans the gate.
    z=7.927
    y0,y1=.444,1.296
    for start,end,bays in [(-7.786,.163,4),(3.837,7.786,2)]:
        step=(end-start)/bays
        for i in range(bays+1):
            x=start+i*step
            box(detail,'719583',x,.875,z,.061,.953,.067)
            box(detail,'97b6a6',x,1.35,z,.073,.033,.076)
            box(detail,'556f63',x,.435,z,.099,.072,.098)
        for i in range(6):
            y=y0+(y1-y0)*i/5
            line(detail,'83a997',(start,y,z),(end,y,z),.015 if i in (0,5) else .008,n=5)
        # Clip strands to the wall rather than end each section with a fringe.
        for sign in (1,-1):
            x0=start-(y1-y0) if sign==1 else start
            while x0<=end+(y1-y0):
                a,c=sorted(((start-x0)/sign,(end-x0)/sign))
                a=max(0.,a); c=min(y1-y0,c)
                if c-a>.019:
                    line(detail,'608c76',(x0+sign*a,y0+a,z+sign*.006),(x0+sign*c,y0+c,z+sign*.006),.0051,n=4)
                x0+=.146
        hull((start+end)*.5,.869,z,end-start,.931,.069)

def tiled_slope(p0,p1,p2,p3,n,m):
    # Raised curved saddles, troughs and staggered lapped courses.
    a,b0,c,d=map(V,[p0,p1,p2,p3])
    def p(t,s,dy=0): return a.lerp(b0,t).lerp(d.lerp(c,t),s)+U*dy
    face(tiles,T,[a,b0,c,d],True)
    face(wood,D,[a-U*.108,b0-U*.108,c-U*.108,d-U*.108])
    for k in [0,1]:
        beam(wood,D,p(k,0,-.079),p(k,1,-.079),.14,.16)
        line(tiles,'788592',p(k,0,.042),p(k,1,.042),.078,n=8)
    beam(wood,'534546',p(0,1,-.075),p(1,1,-.075),.17,.159)
    for i in range(m):
        s=i/m
        beam(tiles,'4a5662',p(0,s,.008),p(1,s,.008),.029,.034)
    for i in range(n):
        t=(i+.5)/n
        start=p(t,0,.008); e=p(t,1,.008)
        c1=tint('758493',rand(.931,1.057))
        line(tiles,c1,start,e,.049,n=8)
        line(tiles,'556473',e,p(t,1.021,.006),.064,n=8)
        line(tiles,'8a99a8',p(t,1.021,.006),p(t,1.027,.005),.042,n=8)
        if i%2==0: beam(wood,'604638',p(t,.0,-.122),p(t,.988,-.122),.075,.078)
    line(wood,'8c6556',p(-.005,1.023,-.106),p(1.005,1.023,-.106),.054,n=10)
    for i in range(n//6+1):
        t=(i+.5)/(n//6+1)
        line(wood,'564845',p(t,1.023,-.104),p(t,1.023,-.04),.055,n=6)

def reed_roof():
    # Steep, cropped hip with a deep sacrificial reed fringe, darker lower
    # cap and several creels of tied straw on the ridge. Handmade silhouette.
    mid=-2.987
    rim=[(-7.43,3.55,mid-4.00),(4.16,3.55,mid-4),(4.16,3.55,mid+4),(-7.43,3.55,mid+4)]
    peak=[(-5.677,7.31,mid),(2.517,7.31,mid),(2.517,7.31,mid),(-5.677,7.31,mid)]
    for j in range(4):
        xa,xb=V(rim[j-1]),V(rim[j]); ya,yb=V(peak[j-1]),V(peak[j])
        def q(x,y,dy=0):
            pt=xa.lerp(xb,x).lerp(ya.lerp(yb,x),y)
            pt.y+=dy-.295*sin(pi*y)+.115*(2*x-1)**4*(1-y)
            return pt
        # Rim backs meet an inset soffit to keep the broad eave legible.
        length=(xb-xa).length; n=round(length*4.8)
        for k in range(n):
            t=k/n; f=(k+1)/n
            face(thatch,tint('564946',rand(.89,1.12)),[q(t,0,-.39),q(f,0,-.39),q(f,0),q(t,0)])
            for a,b1 in zip([0,.19,.47,.78],[.19,.47,.78,1]):
                vs=[q(t,a),q(f,a),q(f,b1),q(t,b1)]
                if ya==yb and b1==1: vs=vs[:3]
                face(thatch,tint('aa9e8d',rand(.936,1.06)),vs,True)
            for idx in range(4):
                s=rand(t,f); h=rand(-.559,-.39)
                line(thatch,tint('665850',rand(.73,1.18)),q(s,.023,-.211),q(s,0,h),rand(.013,.024),.006,4)
        for i in range(round(length*17)):
            x=rand(.005,.995); y=rand(.002,.879); f=min(.99,y+rand(.024,.215))
            face(thatch,pick(['7c7267','b0a392','9a8b80','c2b3a1']),[q(x,y,.012),q(x+.0018,y,.012),q(x,f,.012)],True)
    box(wood,'433b37',-1.638,3.217,mid,11.576,.135,7.985)
    # Five pale U-saddles hold three long horizontal courses. The upper
    # edge of the reed is left visible; no array of tiny timber hoops.
    for dy,d,w,c in [(0,.835,8.324,'62554e'),(.128,.728,8.257,'a4907b'),(.269,.574,8.216,'b8aa97')]:
        box(tiles,c,-1.58,7.278+dy,mid,w,.134,d)
        for k in (-1,1):
            line(tiles,'d0c3b3',(-1.58-w*.5,7.315+dy,mid+k*d*.50),(-1.58+w*.5,7.315+dy,mid+k*d*.50),.036,n=8)
    for i in range(5):
        x=-5.247+i*1.832
        pts=[(x,7.216,mid-.504),(x,7.587,mid-.303),(x,7.665,mid-.163),
             (x,7.665,mid+.163),(x,7.587,mid+.303),(x,7.216,mid+.504)]
        for k,(p,q) in enumerate(zip(pts,pts[1:])):
            beam(tiles,'d4cbbc' if k in (1,2,3) else 'b9ad9d',p,q,.172,.094)
        for k in (-1,1):
            line(tiles,'9f9487',(x,7.231,mid+k*.487),(x,7.209,mid+k*.536),.082,n=9)
            line(tiles,'6e665f',(x,7.225,mid+k*.527),(x,7.212,mid+k*.538),.053,n=9)

def screen(x,y,z,w,h,n,light='819594',side=0):
    # side: 0 front, 1 right, -1 left, 2 back
    def r(g,c,dx,dy,depth,dw,dh,dd):
        if side in (-1,1): box(g,c,x+side*depth,y+dy,z+dx,dd,dh,dw)
        else: box(g,c,x+dx,y+dy,z+(-depth if side else depth),dw,dh,dd)
    r(wood,D,0,0,.042,w+.154,h+.14,.084)
    r(glass,light,0,0,.092,w,h,.041)
    for i in range(n+1):
        dx=w*(i/n-.5)
        r(wood,W,dx,0,.139,.039 if i%3 else .061,h+.037,.058)
    for j in [-.49,-.098,.33,.49]:
        r(wood,W,0,j*h,.137,w,.045,.059)
    r(wood,C,0,-h*.51-.042,.124,w+.194,.088,.218)

def plaque(x,y,z):
    # Two freehand monoline kanji strokes in raised burnt-ink grooves. No font.
    box(wood,'553a2f',x,y,z,.208,.51,.048)
    box(wood,'d6ab60',x,y,z+.027,.194,.494,.022)
    for dy in (-.22,.22): line(detail,'955c30',(x,y+dy,z+.035),(x,y+dy,z+.043),.005,n=6)
    chars=[
      [[(2,4),(2,14)],[(2,5),(7,5),(7,13),(2,13)],[(13,0),(11,3)],[(9,14),(9,3),(18,3),(18,9),(9,9)],[(9,6),(18,6)],[(9,11.5),(21,11.5)],[(9,14),(20,14),(19,21),(16.8,20)],[(9,16),(7.4,20)],[(11.3,16),(11.7,19)],[(14,16),(14.7,18.4)],[(16.5,16),(17.3,17.8)]],
      [[(1,2),(3,4)],[(1,8),(3,9.6)],[(.6,19),(3.7,14)],[(4.4,4),(11.8,4)],[(5,6.4),(5,11),(11.1,11),(11.1,6.4),(5,6.4)],[(8.1,.9),(8.1,21)],[(7.8,11.1),(4,17)],[(8.2,11.5),(11.2,15.6)],[(12.6,2),(21.1,2)],[(16.8,2),(15.7,5)],[(13.4,16.5),(13.4,5),(20,5),(20,16.5),(13.4,16.5)],[(13.4,8.7),(20,8.7)],[(13.4,12.5),(20,12.5)],[(15.5,17),(12.5,20.4)],[(18,17),(21,20)]]]
    for char,dy in zip(chars,[.099,-.099]):
        for marks in char: path(detail,'372b24',[(x+(u-11)*.00775,y+dy+(.083-v*.0078),z+.042) for u,v in marks],.0049,5)

def house():
    # Recessed veranda at left, a full-height pair of translucent doors and
    # an orthogonal white-plaster return. The narrow joint tucks under flashings.
    x0,x1=-6.69,3.78
    box(plaster,PL,-1.455,1.619,-3.414,10.47,3.24,5.38)
    box(plaster,PL,1.614,1.61,-.356,4.33,3.22,.738)
    hull(-1.455,1.609,-3.414,10.47,3.22,5.38)
    hull(1.614,1.601,-.344,4.34,3.21,.794)
    box(rock,'807870',-1.46,.1,-3.383,10.58,.36,5.57)
    box(wood,D,-1.44,3.02,-3.009,10.73,.227,6.436)
    for xx in [-6.61,-4.53,-2.51,-.63]:
        box(wood,W,xx,1.48,-.631,.163,3,.186)
    for x in [-5.56,-1.59]:
        box(wood,'413431',x,1.447,-.678,1.918,2.016,.094)
        box(glass,'686f74',x,1.543,-.623,1.822,1.666,.049)
        for dx in [-.923,0,.923]:box(wood,'5b453b',x+dx,1.491,-.574,.057,1.988,.059)
        for y in [.55,.727,2.385]:box(wood,'594234',x,y,-.566,1.91,.056,.073)
        box(wood,'523f38',x,.623,-.604,1.85,.176,.041)
    # A sliding shoji tucked away under the left porch roof. Deep reveal
    # and two offset screens read as a cool inner recess from the gate.
    box(wood,'2c2927',-3.52,1.471,-.668,1.892,2.029,.119)
    box(wood,'4d4035',-3.618,1.411,-.597,1.523,1.869,.046)
    box(wood,'302a28',-3.572,1.53,-.564,1.512,1.483,.029)
    for y in [.477,.692,2.19,2.435]:
        box(wood,'574336',-3.51,y,-.535,1.801,.035,.058)
    for xx in [-4.187,-3.206]:
        box(wood,'403731',xx,1.47,-.545,.051,1.831,.049)
    screen(-2.941,1.443,-.573,.756,1.972,4,'646765')
    box(wood,'775643',-2.557,1.451,-.366,.044,2.025,.166)
    box(wood,'795a46',-4.451,1.42,-.442,.056,2.021,.325)
    box(wood,'584033',-3.535,2.487,-.449,1.924,.082,.396)
    box(wood,'937353',-3.54,.449,-.423,1.938,.05,.455)
    # Square-sawn veranda, every plank is capped; support stones below.
    box(wood,D,-3.59,.285,.002,6.32,.187,1.623)
    hull(-3.61,.211,.004,6.28,.422,1.658)
    for i in range(40):
        box(wood,tint('987057',rand(.86,1.061)),-6.67+i*.157,.395,.042,.151,.055,1.636)
    for i in range(5):
        x=-6.48+i*1.413
        box(rock,'938a7d',x,.132,.66,.248,.267,.256)
    for x in [-6.613,-4.51,-.643]:
        box(wood,W,x,1.528,.629,.146,2.449,.162)
        hull(x,1.53,.629,.151,2.465,.167)
    for xx in [-.51,.583,3.259,3.74]:
        box(wood,'604534',xx,1.563,.036,.122,3.175,.137)
    box(wood,'493732',-.018,.467,.056,1.021,.904,.045)
    for i in range(7): box(wood,tint('896148',rand(.86,1.09)),-.402+i*.135,.467,.055,.128,.9,.086)
    box(wood,W,-.006,.92,.091,1.09,.083,.153)
    box(wood,C,1.616,2.763,.047,4.52,.24,.167)
    box(wood,INK,1.916,1.39,.084,2.653,2.68,.139)
    for sign in [-1,1]:
        x=1.915+sign*.649
        z=.182+.03*sign
        box(glass,'52443f',x,1.559,z,1.248,2.039,.047)
        box(wood,'584437',x,.352,z,1.258,.383,.057)
        for i in range(11):
            xx=x-.628+i*.1256
            box(wood,'73564a',xx,1.43,z+.038,.035 if i not in [0,10] else .059,2.402,.037)
        for j in [.166,.534,2.593]:
            box(wood,W,x,j,z+.044,1.301,.056,.045)
        box(detail,'342b2b',x-sign*.516,1.146,z+.07,.043,.265,.018)
        box(detail,'a98858',x-sign*.516,1.146,z+.08,.012,.207,.006)
    hull(1.92,1.414,.152,2.671,2.636,.213)
    slab(rock,'999990',1.904,.147,.337,2.92,.168,.679,.018,.017)
    hull(1.904,.069,.337,2.92,.157,.679)
    box(wood,'785440',3.38,1.328,.091,.273,2.669,.176)
    plaque(3.38,1.56,.198)
    box(wood,D,-1.454,2.69,.864,10.781,.192,.158)
    for x in [-6.627,-.501,3.634]:
        box(wood,'594334',x,1.423,.843,.123,2.522,.129)
        hull(x,1.412,.842,.133,2.54,.143)
        box(rock,'908877',x,.134,.843,.21,.26,.204)
    tiled_slope((-7.09,3.182,-.266),(3.82,3.182,-.266),(3.82,2.761,1.573),(-7.09,2.761,1.573),49,6)
    hull(-1.597,2.765,.703,10.92,.128,1.781)
    # Woven shade tucked under the veranda blades, angled fern shadows.
    for i in range(26):
        y=2.552-i*.031
        line(wood,tint('a48359',rand(.878,1.044)),(-6.44,y,.836),(-4.654,y,.836),.014,n=5)
    for x in [-6.312,-5.464,-4.77]:
        line(detail,'4f4035',(x,1.749,.833),(x,2.635,.833),.009,n=5)
    for s in [-1,1]:
        for y in [.456,.984,2.835]:
            box(wood,W,-1.45+s*5.233,y,-3.387,.149,.113,5.512)
        screen(-1.45+s*5.233,1.839,-3.31,2.25,1.25,7,'758b91',s)
    for x in [-5,-2.11,.687,2.849]:
        screen(x,1.76,-6.111,1.57,1.302,5,'83918c',2)
        box(wood,W,x-1.02,1.566,-6.117,.15,3.136,.125)
    reed_roof()
    right_wing()

def right_wing():
    # A taller lime-washed return and a distinct, lower plank-fronted room.
    # The small vent is the only opening in the upper gable end. Keep side
    # windows in the courtyard recess rather than covering its face in grilles.
    cx=5.426
    box(plaster,'ece6d9',cx,2.362,-.86,3.31,4.74,10.234)
    hull(cx,2.37,-.86,3.335,4.75,10.27)
    box(rock,'948878',5.435,.168,-.846,3.436,.361,10.336)
    box(wood,'47342b',cx,.765,-.846,3.372,.938,10.283)
    for j in range(8):
        box(wood,tint('735546',rand(.88,1.05)),cx,.344+j*.117,-.846,3.391,.113,10.309)
    box(wood,'624a3c',3.681,1.52,.162,.306,3.096,.334)
    box(wood,'856150',3.643,1.199,2.26,.115,.061,4.352)
    for x in [3.785,7.054]:
        for z in [-5.948,-2.997,.042,4.192]:
            box(wood,'584338',x,2.393,z,.139,4.79,.151)
        for y in [1.217,2.749,4.62]: box(wood,W,x,y,-.854,.126,.117,10.453)
    for y in [1.223,2.746,4.51]: box(wood,W,cx,y,-5.957,3.455,.148,.152)
    for y in [1.965,3.728]: screen(cx,y,-5.957,2.376,1.056,8,'70898b',2)
    for side,x in [(-1,3.77),(1,7.082)]:
        for z in [.986,2.97]:
            screen(x,3.657,z,1.153,.961,4,'63787c',side)
            screen(x,1.899,z,1.496,1.161,6,'657778',side)
        if side>0: screen(x,1.84,-3.26,1.931,.841,5,'859392',side)
    for s in [-1,1]:
        z=4.257 if s==1 else -5.977
        face(plaster,'ece6d9',[(3.771,4.732,z),(7.081,4.732,z),(cx,5.318,z)])
        box(wood,'463c35',cx,4.913,z+s*.014,.433,.181,.031)
        for y in [4.853,4.895,4.937,4.979]:
            box(detail,'675950',cx,y,z+s*.035,.415,.012,.023)
        for k in [-1,1]:
            beam(wood,'584538',(cx,5.331,z+s*.011),(cx+k*1.89,4.626,z+s*.011),.123,.143)
    for k in [-1,1]:
        x=cx+2.154*k
        tiled_slope((cx,5.453,-6.502),(cx,5.453,4.932),(x,4.671,4.932),(x,4.671,-6.502),48,7)
    line(tiles,'53606b',(cx,5.481,-6.609),(cx,5.481,5.02),.103,n=10)
    line(tiles,'708191',(cx,5.566,-6.655),(cx,5.566,5.079),.072,n=10)
    # Low shed extends one bay into the garden; its collision and warp
    # landing guard both stop at the jamb, far from the eastern walking line.
    u=5.688
    box(rock,'948c83',u,.119,4.841,3.614,.278,1.395)
    box(wood,'493831',u,1.262,4.824,3.556,2.114,1.357)
    hull(u,1.223,4.831,3.593,2.458,1.39)
    for j in range(14):
        y=.291+j*.143
        for k in range(7):
            x=u+(k-3)*.503
            box(wood,tint('735644',rand(.874,1.05)),x,y,5.521,.497,.139,.047)
        for side in (-1,1):
            box(wood,tint('61473a',rand(.897,1.04)),u+side*1.788,y,4.873,.042,.137,1.304)
    for i in range(8):
        x=u+(i-3.5)*.503
        box(wood,'514038',x,1.273,5.555,.042 if i in (0,7) else .031,2.123,.043)
    for k in [-1,1]:
        box(wood,'493b32',u+k*1.771,1.298,5.524,.108,2.321,.111)
    box(wood,'513d32',u,2.369,5.519,3.62,.169,.144)
    face(plaster,'e7dfcc',[(u-1.795,2.417,5.503),(u+1.795,2.417,5.503),(u,3.087,5.503)])
    for k in [-1,1]:
        x=u+2.04*k
        tiled_slope((u,3.179,3.732),(u,3.179,5.911),(x,2.418,5.911),(x,2.418,3.732),10,7)
        beam(wood,'554137',(u,3.1,5.809),(x,2.338,5.809),.118,.106)
    line(tiles,'667784',(u,3.215,3.677),(u,3.215,6.081),.079,n=10)
    for x,z,z2,h in [(-6.772,1.624,.58,2.654),(3.215,4.074,3.996,4.634),(3.616,5.791,5.395,2.314)]:
        wx=x if x<0 else (3.52 if h>4 else 3.817)
        path(wood,'835f51',[(x,h,z),(x,h-.167,z),(wx,h-.355,z2),(wx,.231,z2),(wx,.114,z2+.201)],.038,9)
        for y in [.367,1.873]:line(detail,'ab8065',(wx,y,z2),(wx,y+.063,z2),.048,n=8)

def branch(points,radii,n=8):
    prev=None
    for j,v in enumerate(points):
        tangent=(V(points[min(len(points)-1,j+1)])-V(points[max(0,j-1)])).normalized()
        local=tangent.cross(V((0,0,1))).normalized()
        up=tangent.cross(local)
        ring=[V(v)+(local*cos(k*tau/n)+up*sin(k*tau/n))*radii[j]*rand(.917,1.061) for k in range(n)]
        if prev:
            for i in range(n):
                face(wood,['644d3f','776052','80634c','665246','725744'][i%5],[prev[i-1],prev[i],ring[i],ring[i-1]])
        prev=ring
    face(wood,'6c5240',ring)

def canopy(center,radius,h=1.,bush=False):
    # Each pine tier has an irregular, shadowed underside and finer
    # lobes. Needles trace the pad rather than rendering as a solid sphere.
    x,y,z=center
    palette=['488045','608d4f','497042','638d41','608748'] if bush else ['527e39','558342','628f43','466c34','4a792e']
    c=pick(palette)
    fieldstone(green,tint(c,.87),x,y,z,radius,radius*h*.276,radius*.719,10,.19)
    for i in range(10):
        a=i*tau/10+rand(-.44,.44)
        l=radius*rand(.546,.946)
        xx=x+cos(a)*l; yy=y+rand(-.095,.123)*radius; zz=z+sin(a)*l*.73
        f=radius*rand(.26,.443)
        fieldstone(green,tint(c,rand(.88,1.16)),xx,yy,zz,f,f*.691*h,f*.918,7,.188)
        for k in range(12):
            b0=a+rand(-1.89,1.89)
            radial=V((cos(b0),0,sin(b0)))
            p=V((xx,yy,zz))+radial*f*.65+U*f*rand(-.35,.373)*h
            d=radial.cross(U)*f*.182
            tip=p+radial*f*rand(.47,.79)+U*f*rand(.081,.513)
            face(green,tint(c,rand(.916,1.253)),[p-d,p+d,tip],True)
    fieldstone(green,tint(c,1.134),x+.053,y+h*.109*radius,z,radius*.746,radius*.241*h,radius*.595,9,.214)

def frond(x,y,z,h,tone):
    base=V((x,y,z)); axis=rand(-pi,pi)
    side=V((cos(axis),0,sin(axis)))
    other=side.cross(U)
    for i in range(7):
        a=2.39*i; direction=side*cos(a)+other*sin(a)
        edge=direction.cross(U)
        length=rand(.56,1.17)*h
        bend=base+direction*length*rand(.233,.543)+U*(.708*length)
        tip=base+direction*length*.883+U*rand(.37,.83)*length
        v=edge*length*rand(.062,.123)
        face(green,tint(tone,.65),[base,bend-v,bend,bend+v])
        for s in [-1,1]: face(green,tint(tone,rand(.8,1.154)),[bend+v*s,bend+U*length*.057,tip])

def matsu():
    # Stage ALL pine surfaces, their proxies and the left boulders together.
    # b.pts stores (x,-z,y): remap in that order, never scales unrelated props.
    before={g:len(parts[0]) for g,parts in b.buckets.items()}
    trunk=[(-4.683,-.052,4.421),(-4.432,.916,4.514),(-4.541,1.695,4.31),
        (-3.856,2.596,4.217),(-3.177,3.022,3.813),(-3.263,3.769,3.86),(-4.692,4.593,3.754),
        (-5.179,5.111,3.982),(-5.564,5.66,4.164),(-5.367,6.189,4.09)]
    branch(trunk,[.417,.335,.282,.248,.199,.187,.149,.129,.09,.045],11)
    for k in range(8):
        a=tau*k/8
        line(wood,'62513e',trunk[0],(-4.683+cos(a)*rand(.54,1.13),.093,4.421+sin(a)*.972),.339,.056,n=7)
    tips=[(2,-6.19,2.24,4.15,1.072),(3,-3.419,2.13,5.79,.926),
        (3,-6.6,3.59,3.89,.986),(4,-5.781,4.579,4.04,1.163),
        (4,-2.71,3.43,4.321,.878),(5,-2.435,4.093,5.481,1.029),
        (6,-3.861,4.619,3.691,1.241),(6,-.473,4.954,4.556,.946),
        (7,.471,5.339,4.616,.833),(7,-2.332,5.217,4.604,.89),
        (8,-4.079,5.775,4.135,.926),(9,-5.365,6.438,4.27,1.168)]
    for j,x,y,z,r in tips:
        a=V(trunk[j]);e=V((x,y,z))
        mid=a.lerp(e,.51)+V((.057,-.288,.053))
        branch([a,mid,mid.lerp(e,.66)-U*.172,e],[.111,.071,.041,.018],7)
        for theta in [-.937,.74,2.33]:
            q=e+V((cos(theta)*r*.721,-.008,sin(theta)*r*.473))
            branch([mid,q.lerp(mid,.22)-U*.151,q],[.038,.025,.009],5)
        canopy(e,r)
    for x,z,h,r in [(-4.51,4.423,1.97,.372),(-4,4.241,2.701,.237)]:
        line(coll,'ff00aa',(x,-.082,z),(x,h,z),r,n=8)

    # Slanting brace/leader visible across the clipped pine canopy.
    aa,bb=V((-8.721,3.025,4.987)),V((.995,5.765,4.842))
    line(wood,'b19763',aa,bb,.057,.035,7)
    branch([(-5.179,5.111,3.982),aa.lerp(bb,.417),aa.lerp(bb,.663),aa.lerp(bb,.969)],
           [.106,.096,.073,.034],7)
    branch([(-3.263,3.769,3.86),aa.lerp(bb,.33),aa.lerp(bb,.065)],[.103,.084,.022],7)
    for j in range(10):
        p=aa.lerp(bb,.073+j*.09)
        canopy(p+V((0,.22,-.12)),rand(.334,.579),.94)
    for x,y,z,h,w,d in [(-5.626,.326,5.577,.641,1.187,.841),
               (-4.617,.242,5.763,.364,.677,.492),(-6.321,.43,4.162,.825,.857,.863),
               (-2.938,.181,5.137,.551,.931,.746),(-2.089,.157,4.799,.43,.493,.623),
               (-3.809,.239,5.654,.596,.821,.763),(-6.754,.369,5.107,.591,.738,.637)]:
        fieldstone(rock,tint('b6b2a3',rand(.958,1.116)),x,y,z,w,h,d,8,.14)
        line(coll,'ff00aa',(x,-.06,z),(x,y+h*.824,z),min(w,d)*.94,min(w,d)*.671,8)
    # Two low flanking tufts nest into the boulder apron.
    for x,y,z,r in [(-5.68,.706,4.559,.777),(-3.038,.476,4.681,.688),(-7.362,.34,4.437,.672)]:
        canopy((x,y,z),r,1.93,True)
    for g,(verts,_,__) in b.buckets.items():
        start=before.get(g,0)
        for i in range(start,len(verts)):
            x,mz,y=verts[i]
            verts[i]=(-1.13+(x+4.683)*.54,-3.76+(mz+4.421)*.72,y*.56)
        if len(verts)>start:
            new=verts[start:]
            print('NARUSE_PINE',g, 'bounds(x,-z,y)',[ (round(min(p[k] for p in new),3),round(max(p[k] for p in new),3)) for k in range(3)])

def gardens():
    matsu()
    # Retain a taller left cluster and one exposed garden boulder at the edge.
    fieldstone(rock,'aba9a1',-5.85,.213,5.784,.938,.559,.738,8,.124)
    line(coll,'ff00aa',(-5.85,-.04,5.784),(-5.85,.671,5.784),.71,.382,8)
    for x,y,z,r in [(-6.82,.442,6.34,.85),(-5.71,.5,6.66,.692),(-6.855,1.182,5.362,1.125),
             (-5.987,.882,4.629,.815),(-6.969,.48,3.37,.659),(-3.688,.317,6.741,.579),
             (4.291,.273,7.257,.447),(7.18,.334,7.119,.521)]:
        canopy((x,y,z),r,2.44,True)
        line(coll,'ff00aa',(x,-.022,z),(x,y+r*.693,z),r*.716,r*.56,7)
    for xx,zz,dx,dz in [(-1.391,4.204,1.715,.941),(-6.338,5.262,1.352,1.688),(5.78,6.976,1.526,.526),(-3.771,6.85,.902,.618)]:
        for k in range(23):
            a=rand(0,tau); dist=rand(.22,.96)
            x=xx+cos(a)*dist*dx;z=zz+sin(a)*dist*dz
            r=rand(.147,.392)
            fieldstone(green,tint('829c4d',rand(.802,1.032)),x,.017,z,r,r*.191,r*.718,7)
        for j in range(45):
            angle=rand(0,tau); r=rand(.626,1.03)
            x=xx+cos(angle)*dx*r;z=zz+sin(angle)*dz*r
            frond(x,.011,z,rand(.063,.276),pick(['628446','6f9348','819f58','7c9d39']))
    # Three distinct terracotta pots in front of the low plank wall.
    for x,z,h in [(5.081,5.774,.374),(5.606,5.855,.238),(6.127,5.794,.33)]:
        line(wood,'86533f',(x,.004,z),(x,h,z),.116,.183,12)
        line(detail,'9f6042',(x,h*.89,z),(x,h+.021,z),.19,.19,12)
        line(detail,'4c3d2f',(x,h+.022,z),(x,h+.024,z),.161,n=12)
        line(wood,'5a4832',(x,h,z),(x,h*2.42,z),.026,.011,7)
        for j in range(6):
            a=j*2.391
            frond(x+cos(a)*.062,h+j*.198*h,z+sin(a)*.062,(1.3-.111*j)*h,pick(['467b33','679340','78a647']))
        line(coll,'ff00aa',(x,-.013,z),(x,h+.061,z),.163,n=7)
    # Lane-side vegetation follows actual terrain, not the court's local datum.
    for x0,x1 in [(-7.7,-.16),(4.146,7.584)]:
        for i in range(12):
            x=x0+(x1-x0)*i/11;z=8.61+rand(0,.751)
            h=grade(x,z)
            fieldstone(rock,tint('a59c85',rand(.917,1.079)),x,h+.042,z,rand(.16,.396),rand(.107,.325),rand(.18,.362),7)
        for i in range(32):
            x=rand(x0,x1);z=rand(8.11,9.521)
            frond(x,grade(x,z)-.022,z,rand(.211,.545),pick(['718e39','688839','9baa58']))
        for i in range(4):
            x=rand(x0,x1); z=rand(8.22,8.41)
            canopy((x,grade(x,z)+.341,z),rand(.433,.733),2.33,True)
    # Two small ceramic pots and morning-glory foliage on the veranda.
    for x,z,sz in [(-.24,1.057,.283),(-.712,1.186,.179),(-5.173,1.161,.237)]:
        y=.039; h=sz*1.47
        line(wood,'a57557',(x,.002,z),(x,h,z),sz*.638,sz*.964,10)
        line(detail,'c7926a',(x,h*.86,z),(x,h*1.06,z),sz,sz*1.009,10)
        line(detail,'56443a',(x,h*1.061,z),(x,h*1.079,z),sz*.866,n=10)
        for j in range(5):
            a=j*2.391
            p=x+cos(a)*sz*.33; q=z+sin(a)*sz*.33
            frond(p,h,q,sz*1.49,'709455')
            if j%2:
                tip=V((p+cos(a)*sz*.36,h+rand(.732,1.091)*sz,q+sin(a)*sz*.31))
                line(green,'547030',(p,h,q),tip,.009,n=4)
                line(detail,'8886bb',tip,tip+V((.016,.062,.042)),.012,.055,9)
        hull(x,h*.5,z,sz*1.87,h,sz*1.87)
    # Small suspended glazed wind bell; no audio or new game systems.
    x,z=-.011,1.568
    line(detail,'715441',(x,2.724,z),(x,2.451,z),.006,n=5)
    line(detail,'5c9fa2',(x,2.455,z),(x,2.379,z),.027,.079,10)
    line(detail,'83bcc0',(x,2.379,z),(x,2.328,z),.08,.068,10)
    line(detail,'6f5e41',(x,2.328,z),(x,2.177,z),.006,n=5)
    box(detail,'d6ddbf',x,2.089,z,.068,.216,.011,.139)
    for j in [0,1]:box(detail,'6b9990',x,2.051-j*.026,z+.006,.071,.01,.006,.139)

def lane_apron():
    # East margin of the *narrowed* WestRoad from actual GLB edge samples
    # at world Z=-45..-41 step .25; local axes map to (-383-z,-45+x).
    # Match its 5 cm visual cap, then bury the final lip beneath the gravel.
    # Ground collision underneath is already continuous and unaltered.
    edge=[14.9274,14.9874,15.0474,15.1083,15.1691,15.2305,15.2965,
          15.3626,15.4290,15.4984,15.5679,15.6371,15.7035,15.7699,
          15.8356,15.8941,15.9526]
    def point(x,t):
        ix=min(15,floor(x*4)); k=x*4-ix
        end=edge[ix]*(1-k)+edge[ix+1]*k
        start=12.231
        z=start+(end-start)*t if t<=1 else end+.031
        y=grade(x,z)+(.083-.042*min(t,1))
        return V((x,y,z))
    # Soft sun-bleached earth rather than long tiles or an extra paved road.
    u=[.227]+[i*.25 for i in range(1,16)]+[3.773]
    for i,(a,c) in enumerate(zip(u,u[1:])):
        for t,h in [(0,.38),(.38,.83),(.83,1.),(1.,1.01)]:
            v=[point(a,t),point(a,h),point(c,h),point(c,t)]
            colour=tint('c6b89e',rand(.986,1.014))
            for ids in [(0,1,2),(0,2,3)]:
                face(rock,colour,[v[k] for k in ids],True)
            if i==0 or i==len(u)-2:
                p,q=v[:2] if i==0 else v[2:]
                face(rock,'988974',[p,q,q-U*.129,p-U*.129])
    for i in range(185):
        p=point(rand(.314,3.661),rand(.066,.966))+U*.005
        a=rand(.009,.041)
        face(rock,pick(['b8aa91','d3c3a8','bbae99']),[p,p+V((a,0,a*.48)),p+V((-a*.57,0,a*.73))],True)
    # Runner grasses, a thin root line and small rocks break the side-wall
    # silhouette. Everything is planted at the actual road-side hill grade.
    for side in [-1,1]:
        for i in range(63):
            z=rand(-7.55,8.18); x=side*(8.12+rand(.098,.7))
            y=grade(x,z)
            if i%7==0:
                fieldstone(green,'728e4a',x,y+.042,z,.389,.19,.516,7)
            frond(x,y-.037,z,rand(.16,.561),pick(['819957','7f963f','627d35']))
        x=-.159 if side==-1 else 4.134
        for i in range(36):
            z=rand(8.92,11.874+.556*side)
            xx=x+side*rand(-.196,.579)
            y=grade(xx,z)
            if i%6==0:
                fieldstone(rock,tint('a39f8c',rand(.88,1.094)),xx,y+.041,z,.188,.171,.221,7)
            frond(xx,y-.028,z,rand(.154,.485),pick(['a5b94f','799533','647c34']))
    # Irregular trailing leaves along the fence line.
    for t in [(-6.451,8.177),(-2.241,8.173),(5.259,8.169)]:
        x,z=t
        for j in range(4):
            xx=x+j*.083
            v=(xx,.435,z-.198)
            for i in range(2+j*2):
                p=(xx+.207*sin(i*.44+j*.8),.406-i*.097,z+.072)
                line(green,'58743a',v,p,.009,n=4)
                side=(-1)**(i+j)
                tip=V(p)+V((side*.084,-.118,.024))
                edge=V((.059,.035*side,.017))
                m=V(p).lerp(tip,.51)
                face(green,pick(['5d813f','659451','738b35','8aaf4a']),[V(p),m+edge,tip,m-edge])
                v=p

def porch():
    # This vignette is an original interpretation, not a gameplay pickup.
    for j in [0,1]:
        x=-3.251+.138*j; z=1.134+.034*j
        slab(wood,'5d3e30',x,.033,z,.124,.033,.253,.009,.007,.067-.068*j)
        slab(wood,'ad8764',x,.048,z,.117,.019,.252,.006,.009,.012)
        for side in [-1,1]:
            line(detail,'405e61',(x+side*.049,.045,z+.027),(x,.103,z-.052),.014,.011,6)
        line(detail,'52686a',(x,.103,z-.052),(x,.043,z-.059),.008,n=5)
    # Copper-lined drain at the edge of the pale gravel court.
    x,z=-6.771,.921
    slab(rock,'767469',x,.084,z,.553,.093,.613,.018,.015)
    box(wood,'473e37',x,.088,z,.371,.015,.444)
    for i in range(7):
        box(detail,'88614b',x,.106,z-.178+.058*i,.371,.022,.031)
    # Barely visible straw strands in the shadow of the main eave.
    for i in range(220):
        x=rand(-7.366,3.412); h=rand(3.117,3.385)+.065*((x+1.47)/5.8)**4
        face(thatch,pick(['715f49','625243','8b6e53','695843']),[(x-.017,3.511,1.017),(x+.009,h,1.024),(x+.016,3.52,1.019)])
    # Thin ramie cord and a small stone bowl under the garden pine.
    x,z=-4.163,3.692
    line(rock,'a29883',(x,.023,z),(x,.481,z),.201,.276,9)
    line(rock,'b8ae9d',(x,.464,z),(x,.509,z),.293,.283,10)
    line(detail,'668586',(x,.508,z),(x,.513,z),.233,n=10)
    line(coll,'ff00aa',(x,-.031,z),(x,.505,z),.243,n=7)
    for i in range(12):
        a=rand(0,tau)
        p=x+.381*cos(a); q=z+.34*sin(a)
        frond(p,.008,q,rand(.154,.347),pick(['4b772d','669546','68983b']))

def emit():
    for grp,(vertices,faces,colours) in b.buckets.items():
        mesh=bpy.data.meshes.new(grp)
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        assert not mesh.validate(verbose=True),grp
        obj=bpy.data.objects.new(grp,mesh)
        bpy.context.collection.objects.link(obj)
        if grp!=coll:
            attr=mesh.color_attributes.new(name='Surface',type='BYTE_COLOR',domain='CORNER')
            palette={c:b.col(c) for c in set(colours)}
            for poly,c in zip(mesh.polygons,colours):
                for idx in poly.loop_indices: attr.data[idx].color=palette[c]
            mesh.materials.append(finish)
        else: obj.display_type='WIRE'
        print('NARUSE',grp,len(vertices),'verts',sum(len(f)-2 for f in faces),'triangles')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.name='West Road | a summer courtyard'
finish=bpy.data.materials.new('Summertime | painted courtyard')
finish.use_nodes=True; finish.use_backface_culling=False
nodes=finish.node_tree.nodes
shader=nodes.get('Principled BSDF')
shader.inputs['Roughness'].default_value=.93
vertex=nodes.new('ShaderNodeVertexColor');vertex.layer_name='Surface'
finish.node_tree.links.new(vertex.outputs['Color'],shader.inputs['Base Color'])
terrace(); house(); gardens(); lane_apron(); porch(); emit()
src=base/'source_blender/village/NaruseCourt.blend'
src.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True)
bpy.ops.export_scene.gltf(filepath=str(base/'assets/village/NaruseCourt.glb'),export_format='GLB',export_yup=True,export_vertex_color='MATERIAL',export_animations=False)
