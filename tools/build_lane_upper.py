"""Upper residential ridge, roofs, juncture, stone gate and weathered rails.
Original Godot meshes in metres, generated without external model/texture files.
Run 'python tools/build_lane_upper.py' in the project root after grading.
"""
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,hypot,ceil,floor,dist
from collections import defaultdict
from functools import lru_cache
import struct,json,random,sys
import numpy as np
root=Path.cwd()
assets=root/'assets/village'
R=random.Random(4369)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def dif(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def lerp(a,b,t):return add(a,mul(dif(b,a),t))
def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def unit(a):
    l=sqrt(sum(v*v for v in a))
    return mul(a,1/max(1e-8,l))
UP=(0,1,0)
@lru_cache(None)
def rgb(c):
    if isinstance(c,tuple): return c
    return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def shade(c,f):return tuple(min(1,v*f) for v in rgb(c))
# Indexed faces with flat normals and linear vertex pigments, joined by sector.
groups=defaultdict(lambda: [[],[],[],[]])
def face(g,c,points):
    a,b,d=points[:3]
    n=unit(cross(dif(b,a),dif(d,a)))
    if n==(0.,0.,0.): return
    v,norm,col,idx=groups[g]; o=len(v)
    v.extend(points); norm.extend([n]*len(points)); col.extend([rgb(c)]*len(points))
    for j in range(1,len(points)-1): idx.extend((o,o+j,o+j+1))
def solid(g,c,vs):
    for inds in ((3,2,1,0),(4,5,6,7),(0,4,7,3),(5,1,2,6),(0,1,5,4),(3,7,6,2)):
        face(g,c,[vs[k] for k in inds])
def box(g,c,o,size,yaw=0,hit=False):
    x,y,z=o;w,h,d=mul(size,.5);co,si=cos(yaw),sin(yaw)
    vs=[(x+i*co-k*si,y+j,z+i*si+k*co) for i,j,k in ((-w,-h,-d),(w,-h,-d),(w,h,-d),(-w,h,-d),(-w,-h,d),(w,-h,d),(w,h,d),(-w,h,d))]
    if g:solid(g,c,vs)
    if hit:solid('HillsideLimits-colonly','858585',vs)
def beam(g,c,a,b,w,d=None):
    if a==b:return
    f=unit(dif(b,a)); u=mul(unit(cross(f,UP if abs(f[1])<.98 else (1,0,0))),.5*(d or w)); v=mul(unit(cross(f,u)),.5*w)
    vs=[add(p,add(mul(u,i),mul(v,j))) for p in (a,b) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    solid(g,c,vs)
def tube(g,c,a,b,r,sides=8,r2=None):
    f=unit(dif(b,a)); u=unit(cross(f,UP if abs(f[1])<.98 else (1,0,0))); v=cross(f,u)
    rings=[[add(p,add(mul(u,rad*cos(tau*i/sides)),mul(v,rad*sin(tau*i/sides)))) for i in range(sides)] for p,rad in ((a,r),(b,r if r2 is None else r2))]
    face(g,c,rings[0][::-1]); face(g,c,rings[1])
    for i in range(sides):
        face(g,c,[rings[0][i-1],rings[0][i],rings[1][i],rings[1][i-1]])
def export(path):
    blob=bytearray()
    doc={'asset':{'version':'2.0','generator':'UpperLane: local street atelier'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'buffers':[{}],'bufferViews':[],'accessors':[]}
    def attr(ar,typ,comp,xyz=False):
        while len(blob)%4:blob.append(0)
        av={'buffer':0,'byteOffset':len(blob),'byteLength':ar.nbytes}
        x={'bufferView':len(doc['bufferViews']),'componentType':comp,'type':typ,'count':len(ar)}
        if comp==5121:x['normalized']=True
        if xyz:x.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
        doc['bufferViews'].append(av);doc['accessors'].append(x);blob.extend(ar.tobytes())
        return len(doc['accessors'])-1
    for g,(v,n,c,i) in groups.items():
        # supplied geometry is local; basis is a rigid rotation, no handedness swap
        pos=np.array(v,dtype='<f4') @ ROT + ORIGIN
        norm=np.array(n,dtype='<f4') @ ROT
        positions=attr(pos.astype('<f4'),'VEC3',5126,True)
        normals=attr(norm.astype('<f4'),'VEC3',5126)
        pigments=np.c_[np.array(c)*255,np.full(len(c),255)]
        colors=attr(np.rint(pigments).clip(0,255).astype('u1'),'VEC4',5121)
        indices=attr(np.array(i,dtype='<u4'),'SCALAR',5125)
        mat={'name':g+'Finish','pbrMetallicRoughness':{'metallicFactor':.07 if g in ('Reflector','SheetZinc','Windows') else .0,'roughnessFactor':.35 if g in ('Windows','Reflector') else .9},'doubleSided':g in ('Canopy','Climbers','TileBays','BelowTheRail','Reflector')}
        doc['materials'].append(mat)
        prim={'material':len(doc['materials'])-1,'attributes':{'POSITION':positions,'NORMAL':normals,'COLOR_0':colors},'indices':indices,'mode':4}
        doc['nodes'].append({'mesh':len(doc['meshes']),'name':g})
        doc['scenes'][0]['nodes'].append(len(doc['nodes'])-1)
        doc['meshes'].append({'name':g,'primitives':[prim]})
        print(f'{g:25} {len(i)//3:6} tris')
    doc['buffers'][0]['byteLength']=len(blob)
    info=json.dumps(doc,separators=(',',':')).encode('utf-8')
    info+=b' '*(-len(info)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(info)+len(blob),len(info),b'JSON')+info+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    path.write_bytes(data)
    print(path,len(data),'bytes,',sum(len(a[3])//3 for a in groups.values()),'faces')
ORIGIN=np.array([-604,0,-274])
ROT=np.eye(3)
H=21.6
DARK='453432'; CLAY='7a5541'; WOOD='604638'; CREAM='e3dbc4'; TILE='535660'; ROCK='b5afa2'
def road(z):
    return H+max(0,min(2,(z-5)*2/9))
def bush(x,y,z,r,h=None,bright=1,detail=1):
    h=h if h else .85*r
    # Rounded uneven crowns; scatter secondary sprays beyond the main outline.
    g='Canopy'
    turns=8 if detail else 6
    c=R.choice(['5b8740','51763d','62904a','659146','477838'])
    sy=R.uniform(.83,1.03); shift=R.uniform(-.18,.18)
    rings=[]
    for k in range(5):
        a=-pi/2+k*pi/4
        ring=[]
        for j in range(turns):
            t=j*tau/turns+k*.32
            u=r*cos(a)*R.uniform(.946,1.07)
            ring.append((x+cos(t)*u+shift*r*sin(a),y+h*sin(a),z+sy*u*sin(t)))
        rings.append(ring)
    first=len(groups[g][0])
    for k in range(4):
        for j in range(turns):
            a,b,d,e=rings[k][j-1],rings[k][j],rings[k+1][j],rings[k+1][j-1]
            col=shade(c,(.38+.28*k)*bright*R.uniform(.76,1.27))
            if k:face(g,col,[a,d,b])
            if k!=3:face(g,col,[a,e,d])
    # Soft normals over crowns; keep attached, low-pressure leaf clusters faceted.
    verts,norm=groups[g][:2]
    for i in range(first,len(verts)):
        xx,yy,zz=verts[i]
        norm[i]=unit(((xx-x)/r,(yy-y)/h,(zz-z)/r))
    for j in range(42*detail):
        a=R.uniform(-.65,1.45); t=R.uniform(0,tau)
        u=r*cos(a)*R.uniform(.91,.99)
        p=(x+u*cos(t)+shift*r*sin(a),y+h*sin(a),z+u*sin(t)*sy)
        v=R.uniform(.064,.157)*r
        for i in (-1,1):
            color=shade(c,(.96+sin(a)*.63)*bright*R.uniform(.8,1.4))
            tip=add(p,(v*cos(t),v*.8,v*sin(t)))
            aux=(i*v*sin(t),-.25*v,-i*v*cos(t))
            face(g,color,[p,add(p,aux),tip])
def tree(x,y,z,h,r):
    g='Gardens'
    trunk=(x+.24,y+.64*h,z-.12)
    tube(g,'524433',(x,y-.65,z),trunk,h*.038,7,h*.015)
    for i in range(6):
        a=tau*i/5
        j=0 if i==5 else .6*r
        p=(trunk[0]+cos(a)*j,y+h*(.9 if i==5 else R.uniform(.54,.77)),trunk[2]+sin(a)*j)
        tube(g,'634d39',lerp((x,y,z),trunk,.59),p,h*.02,6,h*.008)
        bush(*p,.69*r,.23*h,1 if i!=5 else 1.36,1)
def planter(x,y,z):
    g='Gardens'
    tube(g,'a3694b',(x,y-.04,z),(x,y+.29,z),.14,10,.225)
    tube(g,'bd8560',(x,y+.26,z),(x,y+.325,z),.25,10)
    tube(g,'584439',(x,y+.324,z),(x,y+.331,z),.2,10)
    bush(x,y+.535,z,.343,.32,1.6)
def block(a,b,height=1.54,ground=H,gate=False):
    x,z=a; dx,dz=dif(b,a);length=hypot(dx,dz)
    along=abs(dx)>abs(dz)
    assert dx*dz==0
    g='VillageWalls'
    n=max(1,round(length/.52)); m=round(height/.237)
    w=length/n; h=height/m
    def place(color,d,y,width,h,depth,hit=False):
        x,z=lerp(a,b,d/length)
        box(g,color,(x,ground+y,z),(width,h,depth) if along else (depth,h,width),hit=hit)
    place('807c76',length*.5,height*.5-.18,length,height+.36,.18,True)
    place('b2aea5',length*.5,.07,length,.23,.225)
    place('c9c6b9',length*.5,height+.038,length+.025,.082,.25)
    for k in range(m):
        # Inset bed and staggered relief reveals at exposed faces only.
        for j in range(n):
            c=shade('c4c0b8',R.uniform(.92,1.05)*(.75 if not k else 1))
            for sign in (-1,1):
                lo=j*w+.006;hi=(j+1)*w-.006
                pts=[]
                for s,t in [(lo,k*h+.006),(hi,k*h+.006),(hi,(k+1)*h-.006),(lo,(k+1)*h-.006)]:
                    xx,zz=lerp(a,b,s/length)
                    pts.append((xx if along else xx+sign*.098,ground+t,zz+sign*.098 if along else zz))
                face(g,c,pts if (dx-dz)*sign>0 else pts[::-1])
    if gate:
        for xx,zz in (a,b):
            for dep,base,hh,col in ((.33,-.15,height+.43,'bcb8ae'),(.4,height+.28,.093,'d3cfc3')):
                box(g,col,(xx,ground+base+.5*hh,zz),(dep,hh,dep),hit=True)
def tiled_roof(x,y,z,w,d,facing,v=0,hip=False,below=False):
    g='BelowTheRail' if below else 'TileBays'
    col=('565762','434758','60616a','535669','656064')[v%5]
    if below:
        col=('81818a','777e8b','93918e','888795','767986')[v%5]
    # Ridge in the local X direction. Turn 90 degrees for a street gable.
    def p(i,j,k):return (x-k,y+j,z+i) if facing else (x+i,y+j,z+k)
    if facing:w,d=d,w
    W=w/2+.61; D=d/2+.61; B=min(.375*D,1.67); E=W-(min(.57*D,W*.47) if hip else 0)
    for s in (-1,1):
        quad=(p(-W,0,D*s),p(W,0,D*s),p(E,B,0),p(-E,B,0))
        face(g,col,quad if s>0 else quad[::-1])
        beam(g,DARK,p(-W,-.126,D*s),p(W,-.126,D*s),.17,.17)
        beam(g,shade(col,1.28),p(-W-.03,-.014,D*s),p(W+.03,-.014,D*s),.115,.21)
        beam(g,'8e8e90',p(-W,-.086,D*s),p(W,-.086,D*s),.025,.22)
        n=round(W*2/(.39 if below else .235))
        for j in range(n+1):
            t=2*j/n-1
            beam(g,shade(col,R.uniform(1.18,1.48)),p(t*W,.017,D*s),p(t*E,B+.017,0),.055,.071)
        if not below or y>15.:
            for j in range(1,round(D/.335)):
                t=j/round(D/.335);w2=W+(E-W)*t
                beam(g,shade(col,.68),p(-w2,B*t+.005,D*s*(1-t)),p(w2,B*t+.005,D*s*(1-t)),.018,.035)
        if hip:
            face(g,col,[p(s*W,0,-D),p(s*E,B,0),p(s*W,0,D)])
        else:
            a=s*(W-.605)
            face(g,CREAM,[p(a,-.04,(-D+.55)*s),p(a,B,0),p(a,-.04,(D-.55)*s)])
            beam(g,WOOD,p(a,0,0),p(a,B,0),.13)
            beam(g,WOOD,p(a,-.015,-D+.58),p(a,-.015,D-.58),.135)
        for e in (-1,1):
            beam(g,WOOD,p(s*W,-.104,D*e),p(s*E,B-.104,0),.22,.167)
            beam(g,shade(col,1.21),p(s*W,.03,D*e),p(s*E,B+.03,0),.11,.21)
        if not below:
            for j in range(round(w/.55)):
                xx=-w/2+j*.55+.12
                beam(g,WOOD,p(xx,-.2,s*(D-.28)),p(xx,-.026,s*(D-.75)),.079,.098)
    beam(g,shade(col,.83),p(-E-.12,B+.076,0),p(E+.12,B+.076,0),.155,.205)
    tube(g,shade(col,1.36),p(-E-.15,B+.181,0),p(E+.15,B+.181,0),.086,8)
def house(x,y,z,w,d,v,stories=1,facefront=False,hip=False,band=False,below=False):
    g='BelowTheRail' if below else 'Homesteads'
    wood=('745446','5c473e','6d5446','6a483b','54473e')[v%5]
    plaster=('e0dbc8','d4d0bf','c6bdad','d4c6b0')[v%4]
    box(g,'847d73',(x,y-.405,z),(w+.13,1.31,d+.13),hit=True)
    end=y+.25
    for j in range(stories):
        h=2.77 if not j else 2.5
        W=w-.61*j;D=d-.78*j
        dark=(j==0 or band or v%2==0)
        col=wood if dark else plaster
        box(g,col,(x,end+h*.5,z),(W,h,D),hit=True)
        for side in range(4):
            front=(side==0)
            extent=(W if side%2==0 else D)
            depth=(D if side%2==0 else W)
            def put(c,i,t,l,a,b,f,group=g):
                co,si=[(1,0),(0,1),(-1,0),(0,-1)][side]
                box(group,c,(x+co*i+si*(depth/2+l),end+t,z+si*i-co*(depth/2+l)),(a,b,f) if side%2==0 else (f,b,a))
            if band and j:
                put(plaster,0,h-.356,.034,extent,.77,.11)
                put(wood,0,h-.762,.082,extent,.113,.071)
            for t in (.077,h-.082):put(DARK,0,t,.035,extent+.1,.154,.095)
            for no in (-1,1):put(DARK,no*(extent-.07)*.5,h*.5,.027,.129,h,.094)
            if below and side in (1,2):continue
            if dark and not below and side!=2:
                planks=round(extent/.205)
                for k in range(1,planks):
                    t=h-.82 if j and band else h
                    put(shade(wood,R.uniform(.65,1.18)),extent*(k/planks-.5),t/2,.011,.029,t,.03)
            panels=max(2,round(extent/2.37)); stride=extent/panels
            for off in range(panels):
                cx=-extent/2+stride*(off+.5)
                if off>0:put(DARK,cx-stride*.5,h/2,.043,.092,h,.072)
                entry=front and j==0 and off==v%panels and not below
                if not entry and not front and (v+off+side)%3==1:continue
                yw=.16 if entry else (.86 if not band else .57)
                aperture=(1.95 if entry else (1.16 if not band else .973))
                c=yw+aperture*.5; a=stride*(.78 if entry else .696)
                put('382f2e',cx,c,.067,a+.16,aperture+.15,.099)
                put(('8d9fa3','89969b','9aabae','6c7c84')[(v+off+side)%4],cx,c,.126,a,aperture,.043,'Windows')
                trim='95765f' if entry else ('bbb3a4' if band else '6e5344')
                if entry:
                    put(wood,cx,c-.65,.162,a,.57,.054)
                    for slat in range(14):
                        put(DARK,cx+(slat/13-.5)*a,c,.216,.03,aperture,.057)
                    for k in (0,1):
                        put('8b8580',cx,-.135-.07*k,.385+k*.369,a+.31,.27-.081*k,.448)
                for i in (-1,0,1):put(trim,cx+i*a/2,c,.163,.055,aperture+.09,.046)
                for i in (-1,1):put(trim,cx,c+i*aperture*.5,.166,a+.13,.065,.074)
                if not below:
                    put(trim,cx,c+.114,.165,a,.035,.063)
                    put(DARK,cx,c+aperture*.5+.103,.212,a+.315,.093,.403)
                    put(shade(TILE,1.25),cx,c+aperture*.5+.164,.216,a+.365,.044,.469)
        end+=h
        if not j and stories==2:
            box(g,WOOD,(x,end-.178,z),(W+.762,.155,D+.761))
            box(g,TILE,(x,end-.06,z),(W+.88,.102,D+.88))
        if not below:
            tube(g,'726b62',(x-W*.5+.186,end-h,z-D*.5-.113),(x-W*.5+.186,end,z-D*.5-.113),.051,6)
    if band:
        box(g,'666465',(x,end+.109,z),(W+.286,.23,D+.28))
        box(g,'aeaaa1',(x,end+.27,z),(W+.35,.09,D+.35))
    else:
        tiled_roof(x,end,z,W,D,facefront,v,hip,below)
def rail(a,b):
    g='CrashBarrier'
    z=-2.03
    profile=[(-.076,.81),(.066,.778),(.074,.708),(-.042,.637),(.074,.581),(.065,.505),(-.072,.475)]
    for (u,y),(u2,y2) in zip(profile,profile[1:]):
        points=[(a,H+y,z+u),(a,H+y2,z+u2),(b,H+y2,z+u2),(b,H+y,z+u)]
        face(g,'dadad4',points)
        face(g,'a5a6a8',[add(pt,(0,0,-.012)) for pt in points[::-1]])
    n=ceil((b-a-.24)/2.87)
    for j in range(n+1):
        x=a+.12+j*(b-a-.24)/n
        tube(g,'bdbdc1',(x,H-.14,z-.155),(x,H+.875,z-.155),.075,9)
        tube(g,'e4e2df',(x,H+.868,z-.155),(x,H+.904,z-.155),.082,9)
        box(g,'888988',(x,H+.63,z-.086),(.122,.29,.131))
        for dy in (.54,.738):tube(g,'999a9c',(x,H+dy,z+.02),(x,H+dy,z+.091),.022,6)
        if not j%3:
            box(g,'b1b2b2',(x,H+.92,z-.15),(.044,.175,.035))
            tube(g,'c9c8be',(x-.033,H+.99,z-.15),(x+.033,H+.99,z-.15),.075,10)
            tube(g,'d48824',(x-.043,H+.99,z-.15),(x+.04,H+.99,z-.15),.063,10)
    for x in [a,b]:box(g,'cbcbc9',(x,H+.642,z),(.092,.344,.17))
    box(None,ROCK,((a+b)/2,H+.45,z-.07),(b-a,.94,.27),hit=True)
def retaining(a,b):
    # battered face, expressed ribbed diagonal concrete panels in long courses
    g='CastDiamond'
    def p(s,v,r=0):return (s,21.56-8.5*v,-2.449-1.65*v-r)
    face(g,'a9a597',[p(a,0),p(b,0),p(b,1),p(a,1)])
    box(g,'b9b3a6',((a+b)/2,H-.213,-2.289),(b-a,.414,.375))
    n=round((b-a)/1.22);width=(b-a)/n
    for i in range(n):
        s=a+i*width
        for j in range(7):
            c=shade('c1bdaf',R.uniform(.86,1.12))
            def node(k,t,r=.067):return p(s+k*width,.047+.136*(j+t),r)
            lo=[node(.01,.5,.019),node(.5,.01,.019),node(.99,.5,.019),node(.5,.99,.019)]
            hi=[node(.105,.5),node(.5,.105),node(.895,.5),node(.5,.895)]
            inside=[node(.184,.5),node(.5,.184),node(.816,.5),node(.5,.816)]
            face(g,shade(c,.81),lo)
            for k in range(4):
                face(g,c,[hi[k-1],hi[k],inside[k],inside[k-1]])
                face(g,shade(c,.86),[lo[k-1],lo[k],hi[k],hi[k-1]])
        if not i%4:beam(g,'a39f94',p(s,.04,.056),p(s,1,.056),.113,.084)
def shed(x,y,z,w,d,green=False):
    g='SheetZinc'
    col='778571' if green else '808184'
    box(g,'656566',(x,y-.418,z),(w+.14,1.3,d+.14),hit=True)
    box(g,col,(x,y+1.615,z),(w,2.86,d),hit=True)
    for s in (-1,1):
        for k in range(int(d/.097)):
            zz=z-d/2+.05+k*.097
            box(g,shade(col,R.uniform(.81,1.22)),(x+s*w/2,y+1.676,zz),(.062,2.94,.044))
        for k in range(int(w/.097)):
            xx=x-w/2+.05+k*.097
            box(g,shade(col,R.uniform(.8,1.18)),(xx,y+1.67,z+s*d/2),(.039,2.96,.056))
        box(g,DARK,(x+s*w/2,y+1.59,z+d/2+.042),(.1,3.16,.106))
    for s in (-1,1):
        box(g,'46403e',(x+s*w*.16,y+1.22,z+d/2+.054),(w*.31,2.39,.087))
        for j in range(9):
            box(g,'695347',(x+s*w*.16+(j/8-.5)*.288*w,y+1.23,z+d/2+.11),(.041,2.28,.04))
    box(g,'3c3935',(x,y+2.493,z+d/2+.097),(w*.71,.136,.211))
    for s in (-1,1):
        beam(g,'414346',(x+s*(w/2+.241),y+3.013,z+d/2+.31),(x+s*(w/2+.241),y+3.411,z-d/2-.218),.129,.132)
        box(g,WOOD,(x,y+3.134-.15*s,z+s*d/2),(w+.02,.314,.143))
    beam(g,'575a57',(x,y+3.055,z+d/2+.34),(x,y+3.453,z-d/2-.233),.124,w+.59)
def pole(x,z,warning=False):
    g='OverheadLines'
    tube(g,'9c9c97',(x,H-.61,z),(x,H+8.6,z),.152,12,.096)
    box(None,'787674',(x,H+1.75,z),(.3,3.74,.3),hit=True)
    if warning:
        for i in range(18):
            pts=[]
            for j,h in [(i,.56),(i+1,.56),(i+1,1.113),(i,1.113)]:
                pts.append((x+cos(j*tau/18)*.159,H+h,z+sin(j*tau/18)*.159))
            face(g,'eeb92c' if i%2 else '282832',pts[::-1])
    for h in (5.6,6.65,7.81):
        tube(g,'5b5b5f',(x,H+h,z),(x,H+h+.069,z),.151,9)
    for h,d in ((6.64,.875),(7.82,1.92)):
        box(g,'68686a',(x,H+h,z),(.109,.084,d))
        for s in (-1,1):
            beam(g,'7d7973',(x,H+h-.44,z),(x,H+h,z+s*d*.39),.043)
            for j in range(3):
                tube(g,'d6d3be',(x,H+h+.05+j*.07,z+s*d*.439),(x,H+h+.112+j*.07,z+s*d*.439),.068,7)
def cables(a,b):
    for height,dz,sag in ((8.063,.843,.67),(8.063,-.843,.63),(6.89,.384,.91),(6.89,-.384,1.05)):
        last=None
        for j in range(13):
            t=j/12; x,z=lerp(a,b,t); pos=(x,H+height-4*sag*t*(1-t),z+dz)
            if last:beam('OverheadLines','383943',last,pos,.023)
            last=pos
def mirror(x,z):
    g='Reflector'
    ORANGE='dc6929'
    tube(g,ORANGE,(x,H-.3,z),(x,H+3.24,z),.055,12)
    tube(g,'997d63',(x,H-.081,z),(x,H+.313,z),.09,10)
    box(None,ROCK,(x,H+1.53,z),(.129,3.15,.129),hit=True)
    for off,height,angle in [(.132,2.43,.51),(-.137,1.517,pi-.65)]:
        n=(cos(angle),0,sin(angle)); side=cross(n,UP)
        q=(x+off,H+height,z+.362)
        beam(g,'7d7466',(x,H+height-.052,z),q,.103)
        def m(a,b,c):return add(q,add(mul(n,c),add(mul(side,a),mul(UP,b))))
        tube(g,ORANGE,m(0,0,-.049),m(0,0,.071),.437,32)
        tube(g,'4c4745',m(0,0,-.071),m(0,0,-.05),.412,32)
        tube(g,'c1bfaf',m(0,0,.071),m(0,0,.098),.411,32)
        # curved sky, diffuse lower town and railing bands in silvered steel
        def sphere(r,t):return m(cos(t)*r*.38,sin(t)*r*.38,.099+.097*(1-r*r))
        for k in range(6):
            for j in range(28):
                t=j*tau/28;u=t+tau/28; r=k/6; v=(k+1)/6
                color='9bbcd2' if sin(t)*v>.26 else ('dacda8' if sin(t)*v>-.245 else '969da0')
                quad=[sphere(v,t),sphere(r,t),sphere(r,u),sphere(v,u)]
                face(g,shade(color,1.2-v*.2),quad if k else [quad[0],quad[1],quad[3]])
        for j in range(14):
            a=j*pi/14;b=a+pi/14
            face(g,'bd5218',[m(.435*cos(a),.435*sin(a),.067),m(.448*cos(a),.448*sin(a),.191),m(.448*cos(b),.448*sin(b),.191),m(.435*cos(b),.435*sin(b),.067)])
def torii():
    """A low road sill, split approach and weathered, unnamed granite gate.
    Both forks begin on the existing supported road. They rejoin at the short,
    planted turning head. The connection is an authored stitch, not a shrine.
    """
    g='StoneGate'
    x=39.35; z=9.65; y=road(z)
    granite='dddccf'
    for s in (-1,1):
        a=(x+s*1.068,y-.24,z);b=(x+s*.97,y+4.061,z)
        tube(g,granite,a,b,.174,18,.144)
        box(g,'918f85',(a[0],y+.063,z),(.491,.271,.491))
        tube(g,'bbb8af',(a[0],y+.181,z),(a[0],y+.271,z),.208,14,.177)
        box(None,granite,(x+s*1.023,y+1.71,z),(.36,4.1,.39),hit=True)
        box(g,'bdbeb6',(b[0],y+3.745,z),(.441,.103,.38))
        for base,h,w,tone in [(3.888,.324,.365,granite),(4.104,.124,.461,'ede8dc')]:
            beam(g,tone,(x,y+base,z),(x+s*1.29,y+base+.009,z),h,w)
            beam(g,tone,(x+s*1.278,y+base+.009,z),(x+s*1.774,y+base+.132,z),h,w)
    box(g,'d0d0c7',(x,y+3.325,z),(3.12,.229,.262))
    box(g,'edead9',(x,y+3.763,z),(.478,.878,.465))
    box(g,'c8c6bb',(x,y+3.784,z-.242),(.426,.769,.022))
    box(g,'ece9d9',(x,y+3.784,z-.257),(.337,.681,.03))

    # A garden fork follows the existing 2 m rise. Sand-colored, shallow gutter
    # descending into the shared, nearly horizontal apron by the two end walls.
    bend=[(5.25,40.73,40.78),(6.5,39.555,40.77),(7.5,38.562,40.765),
          (8.5,38.477,40.78),(9.65,38.352,40.78),(11,38.405,40.761),
          (13,38.58,40.777),(14,38.705,41.108),(15,38.82,41.831),(16.5,39.02,42.14)]
    def stone(u,v,t=0): return (u,road(v)+.044+t,v)
    for (a,l,r),(b,L,Q) in zip(bend,bend[1:]):
        face('CourtVein',shade('ded5c1',R.uniform(.969,1.017)),[stone(l,a),stone(L,b),stone(Q,b),stone(r,a)])
        beam('CourtVein','afa99c',stone(l,a),stone(L,b),.09,.135)
        if a>7.6:beam('CourtVein','a6a296',stone(r,a),stone(Q,b),.094,.146)
    for dx,dz,sx,sz in [(40.98,7.46,.49,.69),(42.58,6.81,.56,.453),(43.013,6.81,.311,.449)]:
        for w,d,c,t in [(sx,sz,'948a7a',.009),(sx-.045,sz-.045,'c7bca8',.014)]:
            face('CourtVein',c,[stone(dx+w*i,dz+d*k,t) for i,k in ((-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5))])
    # Asymmetrical middle bed: broken rubble course and a light, open sapling.
    for j in range(12):
        z=8.61+j*.438
        center=40.87-.033*j
        width=.29+min(j*.125,.49)
        for side in (-1,1):
            xx=center+side*width*.54
            box('VillageWalls',R.choice(['aaa699','afa895','908e80','b9b5a6']), (xx,road(z)+.083,z),(.22,R.uniform(.24,.34),.43),R.uniform(-.13,.13))
        for k in (-1,1):
            a=(center+k*width*.55,road(z-.223)+.167,z-.223)
            c=(center+k*width*.55-.032,road(z+.224)+.167,z+.224)
            face('Gardens','7c974f',[a,c,(center-.032,road(z+.224)+.265,z+.224),(center,road(z-.223)+.265,z-.223)])
        bush(center,road(z)+.253,z,R.uniform(.17,.27) if j<=3 else R.uniform(.25,.417),.225 if j<=3 else .417,1.42)
    tree(40.74,road(11.82),11.82,2.79,1.023)
    box(None,ROCK,(40.733,23.4,11.573),(.644,3.2,3.98),hit=True)
    # Batters and shorter, staggered courses step away towards the wooded rear.
    for s in (-1,1):
        edge=38.066 if s==-1 else 43.806
        for j in range(17):
            u=7.765+j*.557; base=road(u)
            for row in range(1+min(3,j//3)):
                xx=edge+s*(row*.139+R.uniform(-.032,.029))
                box('VillageWalls',R.choice(['b2ab9b','898b7c','848276','a3a299']),
                    (xx,base+.131+row*.297,u+.062*row),(.43,.344,.557),R.uniform(-.083,.061))
            if j%2==0:
                bush(edge+s*.39,base+.377+min(3,j//3)*.266,u,.616,.588,1.17)
        box(None,ROCK,(edge,23.63,12.372),(.44,4.12,9.37),hit=True)
    for k in range(13):
        xx=38.051+k*.486
        box('VillageWalls',R.choice(['a49e90','949285','a8a190']),(xx,23.796,16.668),(.499,.43,.48))
        if k%2==0:bush(xx,24.04,17.248,.772,.69,1.09)
    for i in range(12):
        u=43.361-.19*i
        v=15.94+.161*i
        for row in range(1+round(i*.22)):
            box('VillageWalls',R.choice(['918d80','9b9a8c','abaa9b','9a9689']),
                (u,23.743+row*.198,v+.066*row),(.236,.207,.225),-.396)
        if i%2==0:bush(u,24.019+i*.043,v+.117,.427,.54,1.15)
    box(None,ROCK,(41.031,24.57,16.805),(6.22,3.46,.36),hit=True)
    # Canopies close the perspective behind the fork without placing a wall or
    # a fabricated shrine hall across it. Tall trunks root on the upper bench.
    for xx,zz,h,r in [(37.82,17.22,11.47,3.58),(39.447,17.97,8.46,3.87),
            (41.72,18.049,11.755,4.298),(44.202,17.381,9.19,4.296),
            (45.685,14.602,7.75,2.83),(37.713,13.125,7.28,2.913)]:
        tree(xx,23.067 if 38.5<xx<44.8 else 21.537,zz,h,r)
    for i in range(17):
        a=R.uniform(37.24,45.94)
        bush(a,R.uniform(24.36,26.92),17.836+R.random()*.71,R.uniform(.927,2.04),R.uniform(1.57,2.39),1.06)
    # A deep brown eave on the right returns around the short wall. The iron
    # upper floor on the left stops behind a low wall with a thin gutter.
def alley_fronts():
    for xx,limit,h in [(40.588,6.996,2.112),(43.487,5.842,2.055)]:
        block((xx,2.25),(xx,limit),h)
        box('VillageWalls','786459' if xx<42 else 'cbc7bd',(xx,H+h+.133,(2.23+limit)/2),(.348,.117,limit-2.161))
        box('VillageWalls','e0d7c3',(xx,H+h+.195,(2.23+limit)/2),(.379,.047,limit-2.134))
    house(37.872,H+.055,4.174,2.754,3.197,0,1,True)
    for i in range(35):
        z=3.068+i*.113
        beam('TileBays','80655a',(40.38,H+2.288,z),(40.702,H+2.149,z),.079,.078)
    tube('Homesteads','958678',(40.673,H+2.143,2.3),(40.673,H+2.143,7.047),.058,9)
    tube('Homesteads','998978',(40.557,H+2.121,6.852),(40.558,H+.076,6.852),.044,8)
    g='SheetZinc'
    # Return the building face BEHIND the short outer wall; the view sees
    # a short run of silver boards, not a solid body spanning the whole lane.
    box(g,'98978c',(44.822,H+1.316,5.907),(2.052,3.073,2.745),hit=True)
    box(g,'757e69',(44.822,H+3.832,5.907),(2.064,2.162,2.754))
    for j in range(32):
        z=4.538+j*.087
        box(g,shade('748871',R.uniform(.81,1.06)),(43.744,H+3.87,z),(.095,2.122,.05))
    for j in range(23):
        xx=43.821+j*.089
        box(g,shade('748270',R.uniform(.92,1.19)),(xx,H+3.87,4.514),(.045,2.117,.049))
    box(g,'727977',(44.786,H+4.96,5.90),(2.36,.124,2.971))
    box(g,'bebcb2',(43.734,H+2.73,5.95),(.174,.192,2.73))
    box(g,'a1a396',(43.821,H+1.334,7.218),(.271,3.09,.211))
    for j in range(9):
        z=4.685+j*.284
        bush(43.647,H+2.858,z,.191,.157,.72)
        if j<3: bush(43.734,H+3.26+j*.23,z,.337,.6,1.08)
    tube(g,'d3ccbd',(43.257,H+2.239,2.352),(43.257,H+2.239,5.849),.053,9)
    for xx,z in [(43.561,7.26),(43.31,4.61),(40.47,5.946),(40.47,6.65)]:
        bush(xx,road(z)+.13,z,.161,.19,1.11)
# Residential frontage. Gaps between walls either face a door or planted court.
def frontage():
    for x,w,h in [(2.58,4.94,1.27),(10.73,6.51,1.53),(17.87,3.12,1.39),(24.87,6.12,1.37),(34.296,1.62,1.643),(38.99,3.04,1.83),(46.183,5.38,1.85),(54.55,6.3,1.64),(61.747,3.65,1.36),(66.93,6.642,1.174),(75.63,6.313,1.36),(82.34,3.432,1.181),(89.642,6.94,1.15)]:
        block((x-w*.5,2.227),(x+w*.5,2.227),h,gate=True)
    for x,z,r in [(2.33,3.69,1.26),(5.71,4.27,.81),(7.78,3.79,1.06),(9.7,3.77,1.46),(26.53,4.1,.91),(48.719,3.664,.842),(63.548,3.817,1.09),(74.73,3.616,1.17),(84.386,4.737,1.85),(89.68,4.611,1.22)]:
        bush(x,H+r*.556,z,r,1.08*r,1.38)
    house(15.824,H,4.492,5.286,3.155,2,1,False,True)
    house(23.79,H,6.442,7.863,4.788,1,2,False,True)
    house(31.884,H,6.871,6.437,6.057,0,2,True,False)
    house(49.684,H+.237,6.225,5.886,5.117,3,1,True)
    house(57.121,H,7.118,6.953,5.459,3,2,False)
    house(65.354,H,7.443,7.024,5.3,0,1,False,True)
    house(74.52,H,6.827,8.796,6.064,2,2,False,False,True)
    house(84.609,H,7.872,6.853,4.783,1,2,False,True)
    house(98.433,H,7.153,6.182,5.62,4,1,True)
    for x,z,r,h in [(6.27,4,1.86,4.257),(19.148,5.24,1.641,4.258),(28.031,3.881,1.56,4.526),(53.272,4.627,2.122,5.584),(61.394,6.25,1.924,5.89),(80.055,4.114,1.895,5.528),(91.886,6.719,3.054,7.481),(103.692,5.893,2.614,6.42)]:
        tree(x,H,z,h,r)
    for x,z in [(12.426,2.841),(19.919,2.801),(20.615,2.776),(28.62,3.318),(34.946,3.097),(47.594,2.817),(49.478,2.798),(51.064,2.932),(60.209,2.931),(72.929,2.846),(89.559,3.318),(102.835,3.592)]:
        planter(x,H,z)
    alley_fronts()
    # Reinforced service shed overlooking the bay, supported on seaward folded legs.
    shed(18.97,H,-3.38,3.648,2.592)
    for x in (17.404,20.516):
        box('SheetZinc','84827c',(x,17.32,-4.38),(.343,8.86,.321),hit=True)
        beam('SheetZinc','766a5b',(x,19.42,-3.073),(x,21.087,-4.571),.246)
    for a,b in [(0,17.122),(20.82,68.8),(75.2,108)]:
        rail(a,b)
    retaining(0,68.8)
    poles=[(5.092,-1.917),(31.722,-1.911),(42.961,-2.109),(64.526,-1.89),(85.51,-1.907),(106.242,-1.9)]
    for a,b in zip(poles,poles[1:]):cables(a,b)
    for a,b in poles:pole(a,b,a in (42.961,64.526))
    mirror(41.844,-1.884)
    torii()
    for j in range(9):
        x=93.09+j*1.688
        bush(x,H+.482,3.434,.959,.914,1.22)
    for j in range(23):
        x=.55+j*4.65
        if 39.8<x<44 or 68<x<76:continue
        for k in range(4):
            a=x+R.random()*.5; z=2.044+R.uniform(-.067,.067)
            for s in (-1,1):
                face('Climbers',R.choice(['668339','7c8e4f','809049']),[(a-.027,H-.012,z),(a+.027,H-.012,z),(a+s*R.uniform(.017,.128),H+R.uniform(.091,.201),z-.075)])
def below():
    for x,y,z,w,d,v,f in [(5.165,13.451,-12.367,5.567,5.956,0,0),(13.319,13.1,-11.538,7.264,6.777,1,1),(22.162,13.1,-12.031,7.926,6.667,3,0),(31.43,13.1,-9.133,7.839,6.372,4,0),(40.672,13.1,-11.29,7.344,6.178,2,1),(5.318,5.4,-24.071,7.082,5.239,4,1),(15.106,5.4,-24.651,7.316,5.35,3,0),(26.756,5.4,-24.481,8.023,5.366,1,0),(36.124,5.4,-24.77,7.613,5.381,2,1),(45.353,5.4,-24.561,7.973,5.792,0,0)]:
        # The rail-facing ridge has a pair of overlapping two-floor gables
        # and a smaller hip wing beyond. Keep the opening next to the shed.
        stories = 2 if y<10 or 19<x<45 else 1
        if y>10 and 19<x<27:
            f=0
            y+=.34
        if y>10 and 29<x<35:
            v,f=1,1
        house(x,y,z,w,d,v,stories,f,v in (2,4),False,True)
    for x,z,h,r in [(2.548,-7.664,6.855,2.03),(8.665,-13.386,5.431,1.831),(16.485,-6.331,5.21,1.96),(17.562,-10.22,4.782,1.19),(24.912,-7.143,6.839,2.372),(28.523,-14.441,6.847,2.347),(36.201,-11.051,4.654,1.491),(38.812,-5.887,7.212,2.162),(45.931,-7.831,6.726,3.748),(49.372,-14.669,7.867,3.091),(11,-22.135,8.31,3.22),(20.412,-25.667,6.17,2.89),(31.661,-21.76,7.4,2.644),(40.608,-24.915,5.286,2.829)]:
        tree(x,13.1 if z>-17 else 5.4,z,h,r)
    for x in (2.882,11.318,14.256,15.713,21.731,29.132,30.748,35.36,45.57,47.931):
        bush(x,20.462,-3.021,1.264,1.522,1.34)
if __name__=='__main__':
    frontage()
    below()
    # A few climbing branches soften the view without blocking the gables.
    for x,y,z,r,h in [(13.71,21.284,-3.022,.67,.842),(14.68,21.57,-3.022,.87,.977),
            (15.63,21.39,-3.121,.72,.834),(16.15,21.76,-3.397,.57,.612),
            (9.534,23.06,2.872,.82,.57),(10.121,23.02,2.643,.621,.604),
            (10.811,22.99,2.733,.554,.463),(13.681,22.21,2.678,.53,.731)]:
        bush(x,y,z,r,h,1.07)
    from build_lane_street_trim import street_trim
    street_trim(sys.modules[__name__])
    assets.mkdir(parents=True,exist_ok=True)
    export(assets/'LaneUpper.glb')
