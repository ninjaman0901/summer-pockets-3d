#!/usr/bin/env python3
"""Build only the west clinic. From the project root:
   python3 -B tools/weave/west_clinic.py /tmp/WestClinic.glb
No imported art or footage. All dimensions are design lengths in metres, not
canonical measurements. The intact island and roadside trees are inputs.
X east, Z south; local origin (-411, 4.72, 55). Test plans in proof/weave/07-checks.
"""
from pathlib import Path
import sys, math, random, argparse
from math import sin,cos,pi,sqrt,atan2,hypot
import numpy as np
ROOT=Path.cwd().resolve()
sys.path.insert(0,str(ROOT/'tools'))
from anime_mesh_lib import MeshBuilder, shade, mix_rgb, rgb, unit, cross, dif
from ground_sampler import GLB,grid,sample_field,XS,ZS
C='ClinicHull-colonly'
M=MeshBuilder(7121314,C)
r=random.Random(71314)
b=M.box; t=M.tube; beam=M.beam; ball=M.sphere
G='Lacquer'; B='Boards'; W='OiledOak'; A='WardWalls'; N='Enamel'; R='Fishscale'
L='Fluorescent'; S='Cotton'; P='TiledFloor'; H='Hedges'; D='Dune'; O='OpaqueGlass'; V='ClearLight'
green='28533c'; jade='346342'; deep='1e3e32'; line='172f29'; mint='588160'
ivory='eeeadd'; ash='b6bdb8'; white='f6f6ee'; pl='e2dbc8'; metal='aeb5b3'; dark='59463a'
def bar(g,c,x0,x1,y0,y1,z0,z1,hit=False,ao=.92):
    assert x0<x1 and y0<y1 and z0<z1,(g,x0,x1,y0,y1,z0,z1)
    b(g,c,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),hit=hit,bot_ao=ao)
def wall(g,c,axis,across,lo,hi,bottom,top,dep=.10,hit=False,ao=.92):
    if axis=='X':bar(g,c,across-dep/2,across+dep/2,bottom,top,lo,hi,hit,ao)
    else:bar(g,c,lo,hi,bottom,top,across-dep/2,across+dep/2,hit,ao)
def collider(x0,x1,y0,y1,z0,z1):
    bar(C,'555555',x0,x1,y0,y1,z0,z1)
def sheet(g,c,pts,normal=(0,1,0),hit=False):
    # Explicit outward winding, especially at the ramp-to-sill seam.
    n=cross(dif(pts[1],pts[0]),dif(pts[2],pts[0]))
    if sum(a*b for a,b in zip(n,normal))<0:pts=pts[::-1]
    M.face(g,c,pts)
    if hit:M.face(C,'777777',pts)
def quart(a):
    a=max(0.,min(1.,a));return a*a*(3.-2.*a)
def strip(a,b,v):return quart((v-a)/(b-a))
def edge(x,x0,x1,width):
    return strip(x0-width,x0,x)*strip(x1+width,x1,x)

# A thin collar only raises ground close to the building, with XYZ keyed to
# the ORIGINAL terrain triangles. At the boundary the apron is buried, not a
# parallel floating sheet. Grade is smooth near the occupied porch and trees.
GROUND=GLB(ROOT/'assets/village/ground.glb')
VERT=GROUND.read('IslandGround-col')
RAW=grid(VERT)
# Re-sample the exact native vertex pigments around the soil seam.
COATS=[grid(np.c_[VERT[:,0],part,VERT[:,2]]) for part in GROUND.read('IslandGround-col','COLOR_0')[:,:3].T]
def native(x,z):
    return sample_field(RAW,XS,ZS,x-411.,z+55.)-4.72
def level(x,z,bed):
    pad=edge(x,-10.13,0.08,2.2)*edge(z,.05,11.42,2.3)
    raised=min(-.125, -.095-.025*math.sin(z*.49))
    # A very shallow ledge below the skirt, tailing off under the wing.
    shoulder=bed+max(0.,raised-bed)*pad
    across=strip(9.77,2.40,x)*strip(-1.97,-.41,x)
    behind=strip(-4.79,2.02,z)*strip(13.02,10.02,z)
    incline=bed+max(0.,-.019-bed)*(across*behind)
    w=max(shoulder,incline)
    # Small undulations in the verge, never on the entrance landing.
    if 3.32<x<8.13 and -3.<z<11.0:
        w+=.012*math.sin(.89*x+z*.451)*math.cos(.72*z)*strip(3.32,5.,x)*strip(8.13,6.,x)
    return w-.028*(1.-strip(.0,.045,w-bed))
def grade():
    nx=np.arange(-12.5,12.76,.25);nz=np.arange(-7.75,18.01,.25)
    xx,zz=np.meshgrid(nx,nz,indexing='ij')
    base=native(xx,zz)
    soil=np.dstack([sample_field(c,XS,ZS,xx-411.,zz+55.) for c in COATS])
    yy=np.array([[level(x,z,base[i,j])for j,z in enumerate(nz)]for i,x in enumerate(nx)])
    # Only the last 1–3 metres leading to the old ribbon are paint on native
    # ground; there is no uphill kerb to step over or floating collision.
    cap=yy.copy()
    for i,x in enumerate(nx):
        for j,z in enumerate(nz):
            public=edge(x,6.84,10.33,1.35)*edge(z,-6.12,5.17,1.61)
            service=edge(x,4.01,12.16,.58)*edge(z,11.87,16.97,.96)
            lift=max(public,service)
            cap[i,j]=max(yy[i,j],base[i,j]-.028+.048*lift)
    for i,x in enumerate(nx[:-1]):
        for j,z in enumerate(nz[:-1]):
            tile=np.s_[i:i+2,j:j+2]
            if (cap[tile]-base[tile]).max()<=-.020:continue
            if z>=.25 and z<4.5 and x>=-9.9 and x<-.36:continue
            if z>=4.5 and z<6.9 and x>=-9.9 and x<-.36:continue
            if z>=7. and z<11.0 and x>=-3.80 and x<-.35:continue
            raised=(yy[tile]-base[tile]).max()>-.020
            for ids in [[(i,j),(i,j+1),(i+1,j+1)],[(i,j),(i+1,j+1),(i+1,j)]]:
                M.face(D,'888888',[(nx[u],cap[u,v],nz[v])for u,v in ids],vcols=[tuple(soil[u,v])for u,v in ids])
                if raised:
                    M.face('GardenGrade-colonly','808080',[(nx[u],yy[u,v],nz[v])for u,v in ids])
    # A short sloping, flush stone apron at the jamb. No stairs or kerbs.
    sheet(P,'d4cdb7',[(1.916,.001,4.68),(1.916,.001,6.72),(2.78,-.016,6.72),(2.78,-.016,4.68)],hit=True)
    bar(P,'cbc3ab',1.804,1.919,-.067,-.002,4.73,6.67)
    bar(N,'98927c',1.873,1.916,-.008,.003,4.81,6.59)
def top(x,z):return max(float(native(x,z)),level(x,z,float(native(x,z))))

def weatherboard(axis,plane,lo,hi,sgn=1,bottom=-.095,top=3.49,hits=True):
    # Paired plank lips cast fine horizontal shadows against the pale siding.
    wall(B,'b6baaa',axis,plane-sgn*.077,lo,hi,bottom-.40,top,.138,hits,.87)
    count=round((top-bottom)/.129)
    for i in range(count):
        start=bottom+(top-bottom)*i/count; end=bottom+(top-bottom)*(i+1)/count
        wall(B,M.tint(ivory,.028),axis,plane+sgn*.004,lo,hi,start+.003,end,.020,False,.938)
    wall(G,deep,axis,plane+sgn*.018,lo,hi,bottom-.09,bottom-.017,.067)
    wall(G,jade,axis,plane+sgn*.013,lo,hi,bottom-.023,bottom+.004,.065)
    for height,depth,col,width in [(top-.22,.120,deep,.091),(top-.12,.141,jade,.078),(top-.075,.180,mint,.043),(top-.03,.197,green,.070)]:
        wall(G,col,axis,plane+sgn*depth*.37,lo-.046,hi+.046,height,height+width,depth)

def window(axis,at,u,w=1.0,y=.99,h=1.47,sign=1,div=3):
    # The public street rooms have shaded sashes. No opaque card is used
    # for the actual ward or glazed hall.
    def piece(g,c,p,a,bottom,top,dep,offs):
        wall(g,c,axis,at+sign*offs,p-a/2,p+a/2,bottom,top,dep)
    piece(G,line,u,w+.095,y-.037,y+h+.025,.053,.032)
    piece(O,'425465',u,w-.073,y+.053,y+h-.042,.025,.068)
    for v in [u-w/2+.015,u+w/2-.015]:
        piece(G,green,v,.082,y,y+h,.084,.080)
        piece(G,mint,v+.018,.021,y+.02,y+h-.028,.016,.13)
    for v in [y+.033,y+h-.03,y+.49*h]:
        piece(G,green,u,w-.034,v-.032,v+.032,.058,.101)
    for q in range(1,div):piece(G,green,u-w/2+w*q/div,.027,y+.043,y+h-.038,.028,.091)
    piece(G,deep,u,w+.177,y-.086,y-.032,.146,.099)
    piece(G,jade,u,w+.184,y-.038,y+.007,.183,.08)
    piece(G,mint,u,w+.122,y+h-.01,y+h+.023,.116,.077)
def flatwing():
    # A non-enterable service block behind the right eaves. Its windows and
    # railing are visible in EP13/14; no second-floor rooms are inferred.
    x0,x1,z0,z1=-10.25,-6.78,-1.54,7.40
    bar(A,'dbd4c5',x0,x1,-.28,6.19,z0,4.54,True)
    bar(A,'ded8ca',x0,x1,3.10,6.19,4.52,z1,True)
    bar(A,'c6c5b9',x0,x1,-.27,0,4.53,z1)
    for z in [z0,z1]:
        for x in [x0,x1]:bar(A,'e4ddce',x-.085,x+.085,-.19,6.18,z-.087,z+.087)
    for axis,pos,start,end,sg in [('X',x1,z0,z1,1),('Z',z0,x0,x1,-1),('X',x0,z0,z1,-1),('Z',z1,x0,x1,1)]:
        wall(A,'eee9d9',axis,pos,start-.15,end+.15,6.12,6.38,.26)
        wall(A,'a5a59b',axis,pos,start-.19,end+.19,6.38,6.44,.31)
        for y in (3.24,6.11):wall(A,'b4b4a9',axis,pos+sg*.023,start,end,y-.05,y+.05,.117)
        lo=np.linspace(start+.13,end-.13,max(3,round((end-start)/.84)+1))
        for u in lo:wall(N,'888f8d',axis,pos+sg*.015,u-.017,u+.017,6.43,7.12,.03)
        wall(N,'8f9692',axis,pos+sg*.014,start+.10,end-.10,7.10,7.14,.04)
        if axis=='X':
            for lo,hi in [(start+.39,start+3.59),(start+4.14,end-.46)]:
                for y0 in [.98,4.17]:
                    if y0<2 and lo>start+3.7:continue
                    for u in np.linspace(lo,hi,5):wall(N,'495056',axis,pos+sg*.046,u-.021,u+.021,y0,y0+1.09,.07)
                    wall(O,'526172',axis,pos+sg*.018,lo,hi,y0,y0+1.09,.023)
                    for y in (y0,y0+1.09):wall(N,'464e50',axis,pos+sg*.053,lo-.025,hi+.025,y-.023,y+.023,.07)
        else:
            wall(A,'e9e5d6',axis,pos+sg*.02,start,end,3.14,3.35,.048)
    bar(A,'e6e2d6',-9.75,-7.78,6.19,7.44,1.23,3.60,True)
    bar(A,'b6b9ad',-9.77,-7.75,7.43,7.50,1.21,3.62)
    # West end of glazed gallery with real window.
    wall(A,pl,'X',-10.15,4.53,7.32,-.01,.84,.19)
    wall(A,pl,'X',-10.15,4.53,7.32,2.28,3.20,.19)
    for a,e in [(4.54,5.04),(6.75,7.32)]:wall(A,pl,'X',-10.15,a,e,.83,2.35,.19)
    wall(C,'888888','X',-10.15,4.54,7.35,-.15,3.2,.19)
    glazing('X',-10.12,5.04,6.75,.82,2.30,2,True)
def roof(x0,x1,z0,z1,y,peak,tile=.267,accent='607478'):
    # Four ruled planes plus high convex ridge units and staggered pan tails.
    mid=(x0+x1)*.5;cen=(z0+z1)*.5
    h=min((x1-x0)/2,(z1-z0)/2)
    low=[np.array([x,y,z]) for x,z in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
    high=[np.array([min(x1-h,max(x0+h,x)),peak,min(z1-h,max(z0+h,z))]) for x,_,z in low]
    for j in range(4):
        a,c=low[j],low[(j+1)%4]; da,dc=high[j],high[(j+1)%4]
        length=np.linalg.norm(c-a);along=(c-a)/length;side=np.cross(along,[0,-1,0]);side=-side
        # hip inset and rise are independent of eave direction.
        inward=(da-a)-(da-a).dot(along)*along
        area=round(np.linalg.norm(inward)/.265)
        rev=np.linalg.norm(dc-da)>.0005
        sheet(R,'677575',[tuple(v) for v in ([c,a,da,dc] if rev else [c,a,da])])
        for d in range(area):
            u=d/area
            p=a+(da-a)*u+[0,.027,0];q=c+(dc-c)*u+[0,.027,0]
            beam(R,'86959a',tuple(p),tuple(q),.022,.023)
        # Individual seams hug the plane rather than clipping through the hips.
        for i in range(1,round(length/tile)):
            s=i*tile
            if s>=length:break
            f=min(1.,s/h,(length-s)/h)
            p=a+along*s+[0,.024,0];q=p+inward*f
            t(R,r.choice(['74868c','889397','7c888d']),tuple(p),tuple(q),.036,5,caps=False)
        t(R,accent,tuple(a+[0,.07,0]),tuple(da+[0,.07,0]),.087,7)
        for delta,w,depth,color in [(-.082,.142,.16,'423f48'),(-.023,.068,.17,'685469'),(.019,.032,.175,'837480')]:
            beam(R,color,tuple(a+[0,delta,0]),tuple(c+[0,delta,0]),w,depth)
        for i in range(round(length/tile)):
            p=a+along*tile*(i+.5)
            if np.linalg.norm(p-a)>length:continue
            t(R,'80898b',tuple(p+[0,.003,0]),tuple(p+inward*.018+[0,.017,0]),.043,6)
    if np.linalg.norm(high[2]-high[0])>.002:
        beam(G,green,tuple(high[0]+[0,.086,0]),tuple(high[2]+[0,.086,0]),.173,.186)
        t(G,mint,tuple(high[0]+[0,.154,0]),tuple(high[2]+[0,.154,0]),.066,8)
    # Opaque, continuous eaves, no overhang over the patient-room glazing.
    bar(G,'51604e',x0,x1,y-.115,y-.065,z0,z1)

def glazing(axis,at,lo,hi,y0,y1,split=3,topbar=False):
    def part(g,c,val,low,high,a,bb,thick):wall(g,c,axis,val,low,high,a,bb,thick)
    if axis=='Z':poly=[(lo,y0,at),(lo,y1,at),(hi,y1,at),(hi,y0,at)]
    else:poly=[(at,y0,lo),(at,y1,lo),(at,y1,hi),(at,y0,hi)]
    M.face(V,'def3f6',poly)
    for h in (y0,y1):
        part(N,'7f8583',at,lo-.033,hi+.033,h-.039,h+.039,.135)
        part(N,'c6cec6',at,lo-.034,hi+.034,h+.018,h+.042,.160)
    for j,v in enumerate(np.linspace(lo,hi,split+1)):
        hw=.024 if j>0 and j<split else .037
        part(N,'747d79',at,v-hw,v+hw,y0,y1,.097)
        part(N,'bdc4bd',at,v+.003,v+hw,y0,y1,.11)
    if topbar:part(N,'939991',at,lo,hi,y1-.36,y1-.317,.072)
    part(W,'8b7760',at,lo-.06,hi+.06,y0-.060,y0-.024,.256)
def shell():
    # Roof-bearing structure, set back from both the west road and existing roots.
    weatherboard('X',0,0,4.36)
    weatherboard('X',0,7.06,11.55)
    weatherboard('Z',11.55,-4.18,0.)
    weatherboard('X',-4.18,7.27,11.55,-1)
    for z in (.91,2.17,3.43,8.00,9.32,10.63):
        window('X',0,z,.849,1.027,1.435,1,3)
    for x in (-.83,-2.07,-3.36):window('Z',11.55,x,.71,1.05,1.44,1,2)
    for z in (8.40,10.19):window('X',-4.18,z,.82,1.05,1.44,-1,2)
    for x in [0,-4.18]:
        bar(G,jade,x-.065,x+.065,-.17,3.33,11.49,11.61)
        bar(G,green,x-.094,x+.094,-.15,.124,11.451,11.645)
    # North wall: broad, clear glazing. The coplanar collider lies behind
    # the timber sills; the view is over open terrain and the existing bay.
    for a,e in [(-6.79,-6.37),(-1.23,0.)]:weatherboard('Z',0,a,e,-1)
    wall(A,'cec9b7','Z',.069,-6.37,-1.23,-.46,.734,.146)
    wall(A,'d5cfb8','Z',.069,-6.37,-1.23,2.55,3.47,.146)
    wall(C,'888888','Z',.074,-6.37,-1.23,-.54,3.43,.177)
    glazing('Z',.09,-6.37,-1.23,.727,2.551,3)
    for y in (-.03,2.62,3.34):wall(G,green,'Z',-.016,-6.41,-1.18,y-.056,y+.056,.10)
    for y0,y1 in [(.0,.65),(2.68,3.17)]:
        for y in np.arange(y0,y1,.132):wall(B,ivory,'Z',-.022,-6.39,-1.2,y,y+.126,.031)
    for x,z in [(-4.185,11.77),(-.09,-.168),(-6.73,7.48)]:
        t(N,'645952',(x,-.27,z),(x,3.17,z),.049,9)
        for y in (.12,1.54,3.1):t(G,green,(x,y-.027,z),(x,y+.027,z),.062,9)
        t(N,'625955',(x,3.14,z),(x,3.50,z+(.248 if z>0 else -.209)),.049,9)
    # Main roof and smaller north shoulder meet below the central ridge.
    roof(-4.59,.43,-.453,12.01,3.51,4.62)
    roof(-7.03,-1.05,-.36,7.65,3.43,4.38,.266)
    flatwing()
    # Inaccessible portions are closed solids, not concealed room entrances.
    collider(-4.10,-.11,-.62,3.39,7.17,11.43)
    collider(-1.00,-.11,-.53,3.40,.12,4.56)
    collider(-6.81,-6.66,-.19,3.27,0.,4.65)
    # Compact vestibule. The west edge is flush with the uninterrupted hall.
    for z,sg in [(4.18,-1),(7.22,1)]:
        weatherboard('Z',z,-.035,1.895,sg,-.08,3.54)
        window('Z',z,1.087,.67,.93,1.07,sg,2)
        wall(A,pl,'Z',z-sg*.173,-.05,1.847,0,3.15,.068)
    # Foundation in stepped, narrow reveals rather than a high blank plinth.
    for x0,x1,z0,z1 in [(-6.82,-.04,.045,7.24),(-4.1,-.04,7.2,11.515),(-.02,1.879,4.22,7.17)]:
        bar(G,'646652',x0,x1,-1.11,-.036,z0,z1)
    roof(-.28,2.16,3.96,7.44,3.723,4.244,.198,'526861')
    # Clear roof caps are solid even when inspected from fly mode.
    collider(-6.82,-.04,3.1,3.39,.025,7.24)
    collider(-.03,1.879,3.1,3.51,4.22,7.17)

def fanlight():
    zmid=5.70;diam=2.26
    for sign in (-1,1):
        z=zmid+sign*1.349
        wall(G,green,'X',1.84,z-.17,z+.17,-.106,3.58,.17,True)
        wall(G,mint,'X',1.938,z-.134,z-.103,-.06,3.54,.054)
        for y,h,w in [(.05,.155,.41),(.186,.081,.37),(2.04,.107,.41),(2.19,.051,.373)]:
            wall(G,jade,'X',1.873,z-w/2,z+w/2,y-h/2,y+h/2,.24)
        a,e=sorted([zmid+sign*.773,zmid+sign*1.19])
        wall(G,deep,'X',1.853,a,e,-.033,2.135,.097,True)
        wall(N,'e5dfd4','X',1.913,a+.013,e-.013,.007,2.125,.028)
        for y in (.915,1.326,1.742):wall(O,'404752','X',1.936,a+.077,e-.077,y,y+.34,.012)
        wall(N,'c2bbaa','X',1.935,a+.091,e-.091,.127,.781,.009)
        wall(N,'d6d2c9','X',1.946,a+.104,e-.103,.142,.761,.009)
    # White lintel and panel, not speculative signage over the entrance.
    wall(G,green,'X',1.83,4.16,7.24,2.134,3.62,.189,True)
    wall(B,'e9e5d6','X',1.948,4.38,7.02,2.967,3.414,.036)
    for y,h,w,c in [(2.908,.075,.207,deep),(2.96,.035,.229,mint),(3.449,.064,.214,jade),(3.517,.066,.276,deep),(3.597,.074,.31,jade),(3.668,.056,.353,green)]:
        wall(G,c,'X',1.879,4.10,7.30,y,y+h,w)
        for zz in (4.205,7.195):wall(G,c,'Z',zz,-.047,1.963,y,y+h,w*.69)
    for y in (2.08,2.157):wall(G,deep,'X',1.93,4.48,6.92,y,y+.081,.153)
    def arch(a,b,offset=.0):
        return (1.945+offset,2.124+.798*b*sin(a),zmid+1.088*b*cos(a))
    for j in range(32):
        p,q=pi*j/32,pi*(j+1)/32
        M.face(O,'455569',[arch(0,0,.019),arch(p,1,.019),arch(q,1,.019)])
        for rad,w,g,c,dx in [(1.,.102,G,green,.031),(.928,.025,G,mint,.069),(.835,.021,N,'e9e4d9',.052),(.44,.018,N,'e8e3da',.052)]:
            t(g,c,arch(p,rad,dx),arch(q,rad,dx),w,7,caps=False)
    for j in range(7):
        u=j*pi/6
        t(N,'f1e9de',arch(u,.44,.052),arch(u,.848,.052),.018,7)
    wall(N,ivory,'X',1.999,4.83,6.57,2.137,2.164,.043)
    # Museum-style hinged leaves; active collision boxes are attached to
    # these same pivots by west_clinic.gd, not left behind in the opening.
    for sign,g in [(-1,'FrontNorth'),(1,'FrontSouth')]:
        z=zmid+sign*.38
        b(g,'f1ede1',(1.874,1.063,z),(.075,2.11,.752))
        for face in (-1,1):
            x=1.874+face*.042
            for y in (.914,1.326,1.738):
                b(g,'485562',(x,y+.165,z),(.018,.354,.612))
                b(g,'75848b',(x+face*.013,y+.299,z),(.009,.072,.58))
            b(g,'b6b8a8',(x,.466,z),(.022,.684,.59))
            b(g,'e7e2d6',(x+face*.018,.464,z),(.022,.633,.535))
            b(g,'ba934d',(x+face*.022,.862,z-sign*.30),(.041,.181,.062))
            ball(g,'c89f54',(x+face*.055,.89,z-sign*.30),.047,seg=8,rings=5)
        for yy in (.23,1.09,1.92):t(g,'807264',(1.847,yy,zmid+sign*.76),(1.847,yy+.112,zmid+sign*.76),.022,8)
def lamp(x,z,y,len_):
    b(N,'797d79',(x,y,z),(len_+.13,.058,.274))
    b(N,'e9ece4',(x,y-.048,z),(len_+.06,.046,.244))
    for offset in (-.068,.068):
        t(L,'fafdf4',(x-len_/2,y-.084,z+offset),(x+len_/2,y-.084,z+offset),.027,8)
    for dx in (-1,1):b(N,'8e9592',(x+dx*(len_/2-.044),y-.076,z),(.058,.04,.208))
def handrail(axis,at,a,e,level=.91):
    wall(W,'715240',axis,at,a,e,level-.031,level+.033,.043)
    wall(W,'996d53',axis,at,a,e,level+.011,level+.026,.055)
    wall(W,'594335',axis,at,a,e,0,.104,.034)
def gallery():
    # The actual floor slabs extend into the sliding and swinging reveals.
    collider(-10.21,.036,-.18,0.,4.545,7.293)
    collider(-.025,1.934,-.145,0.,4.318,7.086)
    bar(W,'704832',-10.18,.009,-.025,-.002,4.539,7.258)
    bar(W,'70503c',-.015,1.913,-.025,-.002,4.311,7.085)
    for j,z in enumerate(np.arange(4.561,7.25,.128)):
        a=-10.121
        for i in range(7):
            e=min(a+(.76+(.361*j)%1.85 if i==0 else r.uniform(2.12,3.07)),1.885 if z>4.48 and z<6.94 else .015)
            if e<a+.012:break
            bar(W,M.tint('ac7951',.115),a,e-.004,-.009,.0005,z,z+.124)
            a=e
    for j in range(2):
        bar(W,'ab7b56',-.063,1.866,-.011,.0005,4.322+.12*j,4.438+.12*j)
    # Doors seated in the north wall with pale metal transom.
    for a,e in [(-10.18,-5.734),(-3.965,-.025)]:
        wall(A,'e1d7c3','Z',4.718,a,e,-.016,3.18,.165,True)
        handrail('Z',4.811,a,e)
        handrail('Z',4.646,max(-6.66,a),e)
    for a,e in [(-4.2,.009)]:
        wall(A,'dbd2c1','Z',7.192,a,e,-.014,3.185,.163,True)
        handrail('Z',7.091,a,e)
    for xx in [-10.09,-6.72,-3.57,-.254]:
        bar(A,'d8cfbc',xx-.08,xx+.08,2.76,3.12,4.604,7.215)
        for z in (4.867,7.05):b(A,'e3dbca',(xx,1.428,z),(.177,2.87,.181))
    # One bank of real windows, not a painting; on the door-opposite side.
    wall(A,pl,'Z',7.26,-10.15,-4.135,-.55,.826,.18)
    wall(A,pl,'Z',7.26,-10.15,-4.135,2.663,3.274,.18)
    wall(C,'888888','Z',7.26,-10.15,-4.135,-.14,3.28,.177)
    glazing('Z',7.23,-10.11,-4.152,.82,2.664,7)
    handrail('Z',7.137,-10.1,-4.166,.777)
    for u in (4.53,6.996):handrail('Z',u,-.06,1.826)
    bar(A,'ebe7d6',-10.2,1.848,3.032,3.135,4.424,7.17)
    for x in [-8.822,-5.03,-1.86,.973]:lamp(x,5.924,2.995,1.33)
    # Two sliding pocket leaves run visibly across the wall on the ward side.
    for xx in [-5.745,-3.955]:
        bar(N,'777975',xx-.046,xx+.046,-.002,2.865,4.456,4.833)
        bar(N,'b7bab4',xx-.059,xx+.059,-.002,2.865,4.798,4.834)
    for yy in [2.21,2.781]:
        bar(N,'8f918f',-5.809,-3.889,yy,yy+.086,4.462,4.831)
    wall(A,pl,'Z',4.719,-5.782,-3.931,2.867,3.21,.17,True)
    wall(C,'888888','Z',4.712,-5.738,-3.964,2.215,2.87,.175)
    wall(O,'83938f','Z',4.70,-5.71,-3.976,2.26,2.81,.022)
    wall(N,'a3a598','Z',4.699,-4.889,-4.813,2.26,2.81,.093)
    # Above the working threshold a pair of brushed strips separates tile and oak.
    for z in (4.493,4.543,4.585):bar(N,'a5a698',-5.76,-3.94,-.001,.004,z,z+.022)
    for q,g in [(-1,'WardWest'),(1,'WardEast')]:
        x=-4.85+q*.436
        b(g,'dfc875',(x,1.116,4.529),(.869,2.222,.074))
        for view in (-1,1):
            z=4.529+view*.046
            b(g,'858675',(x,1.57,z),(.429,.467,.009))
            b(g,'99adaa',(x,1.57,z+view*.008),(.389,.425,.011))
            b(g,'b2c3bd',(x,1.722,z+view*.018),(.385,.11,.008))
            b(g,'726e57',(x+q*.31,1.015,z),(.063,.23,.018))
            b(g,'473f33',(x+q*.31,1.01,z+view*.011),(.024,.161,.009))
        for dx in (-.429,.429):b(g,'b7a65f',(x+dx,1.114,4.529),(.014,2.221,.08))
        b(g,'8f825c',(x,.048,4.529),(.868,.074,.079))

def curtain(axis,at,u,w,y0,y1,base,loops,tied=False):
    """Pleat front, back, hem and the larger open folds between track hooks."""
    def point(i,j):
        s=i/(loops*6);v=j/10.
        a=2*pi*s*loops
        pinch=math.exp(-((v-.493)/.10)**2) if tied else 0.
        d=(s-.5)*w*(.923+.26*(1.-v))*(1.-.29*pinch)
        h=y0+(y1-y0)*v+.009*(1.-v)*sin(a+.88)
        offset=at+.034*(1.-.4*pinch)*sin(a+.217*sin(4.4*s+v))-.032*pinch
        return (offset,h,u+d) if axis=='X' else (u+d,h,offset)
    for i in range(loops*6):
        for j in range(10):
            c=shade(base,(.875+.089*cos(2*pi*(i+.55)/6))*(.89+.11*j/10))
            M.face(S,c,[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)])
    for j in range(loops):
        p=point(j*6+3,10)
        t(N,'b9bfbe',p,(p[0],p[1]+.052,p[2]),.006,5)
    if tied:wall(S,'b49b7b',axis,at-.026,u-w*.4,u+w*.4,(y0+y1)*.5-.025,(y0+y1)*.5+.055,.102)

def cable(net,col,path,rad,sides=7):
    for a,v in zip(path,path[1:]):t(net,col,a,v,rad,sides,caps=False)
def bed(z):
    # White powder-coated head and foot hoops, caster forks and hubs.
    # A 0.993 m outer bed frame leaves two visitor aisles and a real space
    # between the two cots. Narrow the complete assembly about its axis,
    # including the caster forks and the collision proxy, not only the duvet.
    offsets={name:len(array[0]) for name,array in M.groups.items()}
    x0,x1=-3.343,-1.212
    for x,high in [(x0,1.012),(x1,1.222)]:
        for q in (-1,1):
            v=z+.519*q
            t(N,'c8cfcc',(x,.104,v),(x,high-.121,v),.025,10)
            arc=[(x,high-.12+.12*sin(k*pi/12),v-q*.12+q*.12*cos(k*pi/12)) for k in range(7)]
            cable(N,'e7e7de',arc,.026)
            t(N,'c8cecd',(x,.101,v),(x,.186,v),.034,8)
            t(N,'475158',(x,.077,v-.034),(x,.077,v+.034),.073,13)
            for side in (-1,1):
                d=v+side*.038
                t(N,'949b9c',(x,.077,d),(x,.077,d+side*.008),.039,11)
                beam(N,'8d9999',(x,.076,d),(x,.136,v),.025)
        t(N,'f1f2eb',(x,high,z-.399),(x,high,z+.399),.025,11)
        for off in [-.25,0,.25]:
            t(N,'c6ceca',(x,.417,z+off),(x,high-.012,z+off),.012,8)
        b(N,'929d9c',(x,.36,z),(.071,.094,1.09))
    for off in (-.48,.48):
        bar(N,'abb5b3',x0,x1,.281,.391,z+off-.032,z+off+.032)
        t(N,'9fa7a4',(x0+.05,.267,z+off),(x1-.07,.267,z+off),.022,7)
    bar(N,'b7beba',x0+.03,x1-.029,.313,.393,z-.514,z+.514)
    b(S,'d5dce0',(-2.269,.474,z),(2.047,.173,1.002),bot_ao=.79)
    b(S,'e4e7e9',(-2.269,.569,z),(2.047,.029,1.017))
    # A tucked-in quilt with piping and soft falls over the edges.
    def duvet(i,j):
        u=i/24.; v=j/20.-.5
        fold=.037*math.exp(-((u-.918)/.076)**2)-.019*math.exp(-((u-.810)/.026)**2)
        crown=.067*math.exp(-((u-.56)/.384)**2-(v/.368)**2)
        sag=max((abs(v)-.418)/.082,0.)**2
        drape=.012*sin(17*v+u*8.7)+.009*sin(28*u+43*v)*sin(6*u)+.009*cos(47*v-12*u)
        x=-3.28+1.57*u+.022*sin(7*v+.65*z)*u
        return (x,.622+fold+crown-.132*sag+drape,z+v*1.085)
    for i in range(24):
        for j in range(20):
            c='edf0f5' if i>19 else 'e4e9f2'
            sheet(S,c,[duvet(i,j),duvet(i+1,j),duvet(i+1,j+1),duvet(i,j+1)])
    for i,delta in [(0,-.095),(24,-.052)]:
        for j in range(20):
            a,v=duvet(i,j),duvet(i,j+1)
            M.face(S,'ced5df',[a,v,(v[0],v[1]+delta,v[2]),(a[0],a[1]+delta,a[2])])
    for i in (0,20):cable(S,'d5deec',[duvet(i,j)for j in range(21)],.008,5)
    ball(S,'f4f5f4',(-1.553,.652,z),.289,.115,.381,seg=20,rings=10)
    cable(S,'d2dae5',[(-1.548+.278*cos(j*pi/16),.657,z+.366*sin(j*pi/16))for j in range(33)],.008,5)
    # Bed end crank and non-passable low base. The blanket is not a step.
    cable(N,'8e9695',[(x0,.303,z-.112),(x0-.048,.303,z-.112),(x0-.048,.207,z-.112),(x0-.131,.207,z-.112)],.013)
    collider(x0-.026,x1+.035,.043,.619,z-.534,z+.534)
    for x,high in [(x0,1.012),(x1,1.222)]:collider(x-.031,x+.027,.314,high,z-.533,z+.533)

    for name,(pos,norm,c,i) in M.groups.items():
        for j in range(offsets.get(name,0),len(pos)):
            a,h,q=pos[j]
            pos[j]=(a,h,z+(q-z)*.914)
            u,v,w=norm[j]
            norm[j]=unit((u,v,w/.914))

def bed_bay():
    # The head wall faces the view from the foot of the beds. Window to the
    # sitter's left; gallery door toward the foot on their right.
    bar(A,'ede3d3',-1.119,-.94,-.005,3.14,.139,4.65,True)
    bar(A,'ded6c6',-6.819,-6.651,-.013,3.18,.143,4.65,True)
    handrail('X',-1.143,.135,4.56)
    handrail('X',-6.629,.135,4.57)
    bar(A,'e5ddcc',-6.677,-1.047,.008,.692,.136,.186)
    bar(A,'e1dbce',-6.677,-1.047,2.60,3.15,.136,.187)
    bar(W,'705139',-6.677,-1.076,.001,.104,.179,.202)
    collider(-6.711,-1.009,-.162,0,.045,4.548)
    bar(P,'928978',-6.764,-1.001,-.06,-.002,.055,4.59)
    bar(A,'b2b0a6',-6.734,-1.028,3.042,3.09,.112,4.647)
    for x in np.arange(-6.712,-1.08,.47):
        for z in np.arange(.121,4.54,.47):
            bar(P,M.tint('e3d6c1',.032),x,min(x+.4665,-1.03),-.017,.0008,z,min(z+.4665,4.57))
    for x in np.arange(-6.69,-1.11,.625):
        for z in np.arange(.121,4.55,.625):
            bar(A,M.tint('eeeee6',.021),x,min(x+.62,-1.09),3.024,3.057,z,min(z+.62,4.57))
    # Architectural posts do not intrude on the curtain path.
    for z in (.213,2.36,4.486):
        bar(W,'bda582',-1.142,-1.116,.11,2.93,z-.014,z+.014)
    for z in (1.368,3.177):
        bed(z)
        # Oak headboards, socket plates, reading light, call cord.
        b(W,'bc9267',(-1.163,1.392,z),(.055,.332,1.684),bot_ao=.87)
        b(W,'cdac82',(-1.169,1.56,z),(.068,.024,1.706))
        for j in (-1,0,1):
            b(N,'f4f1e8',(-1.201,1.392,z+.414*j),(.026,.122,.069))
            for off in (-.014,.014):b(N,'747975',(-1.216,1.393,z+.414*j+off),(.006,.028,.006))
        t(N,'b7b6a8',(-1.20,1.55,z),(-1.253,1.621,z),.023)
        t(L,'fcf4d9',(-1.253,1.622,z),(-1.253,1.757,z),.055,10,r2=.034)
        cable(N,'e8e5db',[(-1.218,1.38,z+.41),(-1.28,1.296,z+.409),(-1.346,.914,z+.393),(-1.45,.818,z+.362),(-1.529,.697,z+.34)],.008,6)
        b(N,'f5f5ec',(-1.537,.702,z+.336),(.091,.027,.04))
        ball(N,'838785',(-1.553,.721,z+.33),.009,seg=6,rings=4)
    for z in (2.068,2.481):
        bar(W,'9b6e50',-1.688,-1.169,.031,.643,z-.177,z+.177,True)
        b(W,'bd916b',(-1.435,.672,z),(.565,.061,.387))
        for y,h in [(.163,.175),(.372,.224),(.561,.131)]:
            b(W,'b27d5d',(-1.709,y,z),(.043,h,.319))
            t(N,'a59370',(-1.734,y+.033,z),(-1.761,y+.033,z),.024)
        for dz in (-.134,.134):b(W,dark,(-1.632,.039,z+dz),(.076,.075,.04))
    # Room curtains, rails, hooks and four ceiling hangers.
    for z in (.332,2.273,4.299):
        b(N,metal,(-2.615,2.483,z),(2.994,.028,.033))
        for x in (-1.336,-2.544,-4.05):
            t(N,metal,(x,2.483,z),(x,3.03,z),.009,6)
            b(N,'a7aaa7',(x,3.013,z),(.055,.017,.055))
        curtain('X',-1.753,z,.174,.12,2.419,'e7a9aa',5)
    # Panels drawn to each side of the patient window; clear centre.
    b(N,'b7b5ac',(-3.9,2.77,.279),(5.504,.035,.041))
    for x in (-6.39,-1.409):curtain('Z',.273,x,.296,.749,2.704,'e9d4bc',5,True)
    for z in (1.37,3.18):lamp(-3.216,z,2.984,1.40)
    # One blue, round stool from the foot view, not on the central line.
    x,z=-2.173,2.271
    for q in (-1,1):
        for u in (-1,1):
            t(N,'aaaead',(x+q*.152,.018,z+u*.152),(x+q*.123,.412,z+u*.117),.014,7)
            t(N,'4a4842',(x+q*.152,.002,z+u*.152),(x+q*.152,.036,z+u*.152),.019,7)
    t(N,'67686c',(x,.39,z),(x,.425,z),.207,22)
    t(S,'364a76',(x,.422,z),(x,.48,z),.201,24,r2=.19)
    ball(S,'415c8b',(x,.477,z),.189,.011,.19,seg=18,rings=4)
    t(None,'666666',(x,.024,z),(x,.48,z),.202,10,hit=True)
def palm(x,z,h,seed):
    # Two different fan palms, ring scars, split drooping fronds and loose
    # older fibres. A single collision trunk; no invisible crown wall.
    rand=random.Random(seed)
    def stem(u):return x+.064*u*u,y+h*u,z+.127*u
    y=top(x,z)
    t(None,'777777',stem(-.093),stem(.987),.102,10,r2=.052,hit=True)
    steps=round(h/.122)
    for j in range(steps):
        u=j/steps
        t(W,rand.choice(['78603f','685539','8a7246']),stem(u-.021),stem(u+1/steps),.142-.07*u,8,r2=.121-.064*u,caps=False)
        t(W,'544333',stem(u-.006),stem(u+.005),.14-.065*u,8,caps=False)
    for j in range(24):
        a=2.39996*j;d=j/23
        v=np.array((sin(a),0,cos(a)));orth=np.array((cos(a),0,-sin(a)))
        base=np.array(stem(.816+.152*d))
        length=(.76+.9*d-.3*d*d)*h*.352*rand.uniform(.79,1.06)
        height=(-.32+1.54*d)*rand.uniform(.84,1.19)
        fan=base+v*.38*length+[0,height*.456,0]
        t(H,'718434',tuple(base),tuple(fan),.022,6,r2=.012)
        color=rand.choice(['648b37','78993a','7d9d36','8aa647','94ac43'])
        if j<5:color=rand.choice(['718641','657f2d','7a713d'])
        def blade(q,s):
            reach=(.85-.23*q*q+.043*math.sin(q*43+j))*length
            up=height*.52*s-(1.-d*.72)*s*s*.68+.051*cos(q*8)*s
            return tuple(fan+v*reach*s+orth*(q*.46*length*s)+[0,up,0])
        for i in range(14):
            lo,hi=-1+i*2/14,-1+(i+.89)*2/14
            a0=blade(lo,.01);a1=blade(lo,.59);a2=blade(hi,.59)
            M.face(H,shade(color,.59+d*.43),[a0,a1,a2])
            M.face(H,shade(color,.79+d*.41),[a1,blade((lo+hi)/2,1.),a2])
    return y

def bush(x,z,h,seed,hit=True):
    rand=random.Random(7352+seed)
    y=top(x,z)
    if hit:t(None,'999999',(x,y-.085,z),(x,y+h*.62,z),h*.245,8,r2=h*.28,hit=True)
    for j in range(9):
        a=2.4*j
        q=rand.uniform(.07,.29)*h
        p=np.array([x+sin(a)*q,y+h*(.689+.24*cos(j*1.17)),z+cos(a)*q])
        t(W,'624e30',(x,y-.048,z),tuple(p),.018*h,6,r2=.009*h,caps=False)
        ball(H,shade('789439',.59+.25*cos(j*1.17)),tuple(p),.202*h,.205*h,.172*h,seg=6,rings=4,fuzz=.10)
        for k in range(19):
            th=k*2.4+j*.83;along=np.array([cos(th),rand.uniform(.1,.9),sin(th)])
            right=np.array([sin(th),0,-cos(th)])
            ctr=p+along*.169*h
            tip=ctr+along*.135*h
            ray=right*h*rand.uniform(.028,.046)
            col=shade(rand.choice(['829f3b','5f7e2c','8ead48','9eba52']),.81+.4*cos(j*1.17))
            M.face(H,col,[tuple(ctr-along*.08*h),tuple(ctr+ray),tuple(tip),tuple(ctr-ray)])
def garden():
    palm(.927,9.768,3.18,714);palm(.468,11.426,2.23,712)
    for j,(x,z,h) in enumerate([(.976,7.889,1.085),(1.042,2.538,.811),(.638,11.97,.453),(1.519,10.77,.359),(-4.866,10.6,1.273),(-6.16,10.97,1.34),(-7.54,11.407,1.018),(-8.46,10.79,1.825),(-9.686,9.78,.884),(4.56,11.71,.81),(-1.14,-1.32,.779),(-4.51,-1.11,.585),(-5.62,-1.29,.724)]):
        bush(x,z,h,j,h>.61)
    for j in range(190):
        if j<75:
            x,z=r.uniform(.15,2.81),r.uniform(8.61,12.03)
        elif j<116:
            x,z=r.uniform(-6.53,-.38),r.uniform(-1.86,-.52)
        elif j<150:
            x,z=r.uniform(-9.78,-4.82),r.uniform(8.86,12.31)
        else:
            x,z=r.uniform(.47,2.53),r.uniform(-1.02,3.24)
        y=top(x,z)
        for _ in range(5):
            dx,dz=r.uniform(-.098,.098),r.uniform(-.10,.10)
            M.face(H,r.choice(['63893e','97ac53','789531']),[(x+dx-.021,y-.043,z+dz),(x+dx+.021,y-.043,z+dz+.02),(x+dx*2,y+r.uniform(.078,.224),z+dz*1.8)])
    # One edge of the service yard only. The public street remains the original.
    # White vertical jointed panels, a closed blue-green sliding grille, and
    # a narrow drained threshold, not a second through-route over the lawn.
    xx=4.132
    def panel(axis,axispos,lo,hi):
        n=round((hi-lo)/.355)
        for i in range(n):
            a=lo+(hi-lo)*i/n;f=lo+(hi-lo)*(i+1)/n
            u=(a+f)*.5
            x,z=(axispos,u)if axis=='X'else(u,axispos)
            base=top(x,z)
            wall(B,'b8b9b1',axis,axispos,a,f-.005,base-.064,.724,.118,True,.914)
            wall(N,'aeb5aa',axis,axispos,a,a+.013,base-.035,.704,.134)
        wall(N,'bcbbad',axis,axispos,lo,hi,.706,.755,.147)
    panel('X',xx,11.59,13.391);panel('X',xx,15.55,18.648)
    panel('Z',18.648,-.84,xx+.05)
    for k in range(18):
        z=13.44+.121*k
        h=top(xx,z)
        b(N,'548882',(xx,(h+.61)/2,z),(.064,.61-h,.036))
    for z in [13.403,15.539]:
        bar(N,'46766f',xx-.093,xx+.087,-1.439,.743,z-.043,z+.043)
    for y in [-1.069,.589]:bar(N,'547f78',xx-.054,xx+.054,y,y+.068,13.41,15.533)
    collider(xx-.042,xx+.045,-1.44,.697,13.38,15.56)
    bar(N,'617774',xx+.072,xx+.115,-.145,.582,12.84,13.285)
    bar(N,'ecebe2',xx+.11,xx+.126,-.129,.57,12.85,13.267)
    for xstart,zstart,length,width in [(7.288,12.49,4.00,.189)]:
        n=20
        for j in range(n):
            x=xstart;z=zstart+j*length/n;z1=z+length/n
            pts=[(q,top(q,p)+.034,p)for q,p in [(x,z),(x,z1),(x+width,z1),(x+width,z)]]
            sheet(N,'343b38',pts)
            if width<1:
                for a in (z,z+.07,z+.14):
                    beam(N,'696e66',(x-.023,top(x,a)+.046,a),(x+width+.028,top(x+width,a)+.046,a),.028,.026)

def build():
    grade();shell();fanlight();gallery();bed_bay();garden()
    for key,(points,norms,colors,indices) in M.groups.items():
        assert len(points)==len(norms)==len(colors) and len(indices)%3==0 and int(max(indices))<len(points)
        assert np.isfinite(points).all() and np.isfinite(norms).all()
        print('%-24s %6d'%(key,len(indices)//3))
    return M

if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('output',type=Path)
    args=cmd.parse_args()
    if args.output.suffix.lower()!='.glb':cmd.error('Specify an output .glb in a scratch folder.')
    build().export(args.output)
