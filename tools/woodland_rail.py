#!/usr/bin/env python3
"""D -> EP05 forest study. All writes strictly inside a new private /tmp folder.
python3 -B ep05_finish.py ~/Downloads/Summer-Pockets-3D-P1-HarborTerrace-Preview /tmp/EXAMPLE/candidate
No engine calls, no install flag. Coordinates & paths are authoring, not canon.
"""
import sys,os,json,hashlib,random
from math import sin,cos,hypot,pi,tau,atan2,ceil
from pathlib import Path
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
if len(sys.argv)!=3:raise SystemExit(__doc__)
ROOT=Path(sys.argv[1]).resolve(strict=True);OUT=Path(sys.argv[2]).resolve()
if (len(OUT.parts)<3 or not OUT.is_relative_to(Path('/tmp')) or OUT.is_relative_to(ROOT)
  or not OUT.parent.is_dir() or OUT.is_symlink() or OUT.exists() and (not OUT.is_dir() or any(OUT.iterdir()))):
    raise SystemExit('Refusing: use a new or empty /tmp directory; its parent must exist.')
A=ROOT/'assets/village'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frozen={'KamomeCove.glb':'bbe18b4606c16d67a85d4ff2a260bb352310e73af7fe9c26814ce784b9c0a060',
        'kamome_route_waypoints.json':'9333a6f42c6b7f5cb40c7aa973cd81a66f370863ae1056ad88d73e862a5e0d1e',
        'kamome_cove_sprays.json':'f390a9348af9eb8e998bbd83ac81e76eea0737d4cac94b3e508b3af293a981be'}
def guard():
    for n,hs in frozen.items():
        if sha(A/n)!=hs:raise SystemExit('Refusing to cut unexpected source version: '+n)
guard()
sys.path.insert(0,str(ROOT/'tools'))
import numpy as np
import build_natural_forest as nf
from ground_sampler import GroundSampler,GLB
from anime_mesh_lib import MeshBuilder,shade,mix_rgb,rgb
rng=random.Random(50319)
get=lambda n:json.loads((A/n).read_text())
meta=get('kamome_route_waypoints.json');spr=get('kamome_cove_sprays.json')
source=get('kamome_route_waypoints.json');source_spr=get('kamome_cove_sprays.json')
g=GLB(A/'KamomeCove.glb'); terrain=GroundSampler(ROOT); h=terrain.new
fp=np.array(get('terrain_contract.json')['trails']['ForestPass'])
t=[]; rr,oldsign,fi,ci,gl=nf.build_ep05_abandoned_railway(nf.load_ground_sampler(),t)
r=np.array(rr); assert len(r)==82 and t==spr[:len(t)]
C='KamomeSolids-colonly';E='EarthRock';G='GrassTerrain';W='TimberWood';S='Stonework';M='MetalTrim';B='PaintedCloth'
m=MeshBuilder(seed=50319,col_name=C)
# Half-open VERTEX (not face or index) spans; the stock portal, cave, mooring,
# hull, route and all collision corrections downstream survive byte-for-byte.
cuts={
 M:[(2400,2880),(3648,3888),(3888,3936),(3936,4368)],
 W:[(5598,6390),(7680,7752),(7920,8064),(8064,8106),(8106,8148),(8148,8316),(8316,8676),(8724,8832)],
 C:[(6396,6420),(6444,6468)],
 B:[(0,126),(126,140)]
}
check={}
for name,prim in g.meshes.items():
    p=g.read(name); tri=g.read(name,'indices')
    if name in nf.M.groups:
        v,n,col,idx=nf.M.groups[name]
        assert np.allclose(p[:len(v)],np.array(v,dtype='<f4'),atol=.00003,rtol=0),name
        assert np.array_equal(tri.ravel()[:len(idx)],idx),name
    keep=np.ones(len(p),bool)
    for a,b in cuts.get(name,[]):
        assert 0<=a<b<=len(nf.M.groups[name][0]) and keep[a:b].all()
        keep[a:b]=False
    assert np.array_equal(keep[tri].all(1),keep[tri].any(1)),name
    kept=tri[keep[tri].all(1)]
    remap=(np.cumsum(keep)-1)[kept]
    ck=(keep,remap,len(kept));check[name]=ck
    co=g.read(name,'COLOR_0')[keep];assert np.all(co[:,3]==255)
    m.groups[name]=[p[keep].tolist(),g.read(name,'NORMAL')[keep].tolist(),(co[:,:3]/255.).tolist(),remap.ravel().tolist()]
XZ=lambda a:(float(a[0]),float(a[-1]))
round3=lambda a:np.round(np.asarray(a,dtype=float),3).tolist()
blend=lambda a,b,f:a+(b-a)*f
def smooth(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
def circ(a,b):return hypot(a[0]-b[0],a[-1]-b[-1])
def lerp(a,b,t):return tuple(blend(i,j,t) for i,j in zip(a,b))
def wet(a,y):return (a[0],y,a[-1])
def xz_st(i,o):return XZ(gl.pos(i,o))
def frame(st,d):
    i=min(80,int(st));return lerp(gl.pos(i,d),gl.pos(i+1,d),st-i)
def add_spray(x,y,z,w,depth,d,seed):spr.append(round3([x,y,z,w,depth,d,seed]))
def patch_crown(color,x,z,d):
    soft=['789456','76924d','748d52','75934f','778f54']
    return mix_rgb(shade(color,1.+.035*sin(x*2.9+z*.91)),soft[int(abs(x*2.97+z*1.6))%5],smooth(.44,.94,d))
skins=[];skinGroups={};seams=[];SeamRuns={}
def sheet(rows,shadefn,label):
    # Triangulate once; exact same winding/indices for visible soil & support.
    first=len(skins);piv=[]
    for ri,(a,b) in enumerate(zip(rows,rows[1:])):
        piv.append((a[0],b[0]))
        for j in range(len(a)-1):
            vs=[a[j],a[j+1],b[j+1],b[j]]
            for ids in ((0,1,2),(0,2,3)):
                q=[vs[v] for v in ids]
                n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))
                if abs(n[1])<1.e-8:continue
                if n[1]<0:q.reverse()
                colors=[]
                for v in q:
                    # Edge pigment and normal feather into the existing bed.
                    edge=np.asarray(a[0]);along=np.asarray(b[0])-edge
                    t=min(1.,max(0.,float(np.dot(np.subtract(v,edge),along)/np.dot(along,along))))
                    u=min(1.,max(0.,circ(v,edge+along*t)/1.64))
                    colors.append(mix_rgb('787458',shadefn(*v),smooth(0.,1.,u)))
                typ=G if j>=len(a)-3 else E
                m.face(typ,colors[0],q,vcols=colors);m.face(C,'808080',q)
                skins.append(q)
    skinGroups[label]=(first,len(skins));seams.extend(piv);SeamRuns[label]=piv
def app_color(x,y,z):
    return patch_crown('a69671',x,z, max((125.7-z)/2.55,(x+233.16)/3.04,(-242-x)/3.4))
def camp_color(x,y,z):
    return patch_crown('9d906b',x,z,max((abs(x+311.45)-3.35)/6.1,(abs(z-134.42)-2.8)/2.32))
# A rail turnout apron. It reaches native soil before the passing footpath.
rows=[]
for st in [3,4,5,6,7,8,9,10,11,12]:
    root=frame(st,-1.66)
    x,y,z=root
    end=min(z-.45,max(123.08,123.12+.22*sin(.6*x)))
    boost=smooth(3.,5.,st)*smooth(12.,10.,st)
    row=[root]
    for dist in [.14,.28,.43,.59,.72,.84,1.]:
        z1=blend(z,end,dist);earth=h(x,z1)
        # A shallow crossfall from the shared edge, then roll under native soil.
        rise=blend(y,max(earth+.077,min(16.87,y-.07)),smooth(0,1.,z-z1))
        h1=blend(rise,earth-.17,smooth(.6,.99,dist))
        row.append((x,blend(blend(y,earth-.23,min(1.,dist*2.6)),h1,boost),z1))
    if st in (3,12):row=[root]*len(row)
    rows.append(row)
sheet(rows,app_color,'shed')
# Cross-sections keep the existing 3.32m bed intact. No ramp collision or
# crossbeam is subtracted. Outer skirts roll under native soil and the rock.
for sg in (1,-1):
    rows=[]
    if sg==1: targets=[(75,0,19.62),(76,-317.55,18.92),(77,-318.55,18.43),(78,-318.56,18.395),(79,-317.55,18.03),(80,-315.57,17.83),(81,0,17.8)]
    else: targets=[(75,0,19.6),(76,-306.48,19.25),(77,-304.0,18.72),(78,-303.34,18.25),(79,-303.61,18.09),(80,-305.11,17.91),(81,0,17.8)]
    for st,end,lvl in targets:
        root=frame(st,sg*1.66);x,y,z=root
        row=[root]
        if end:
            # Narrow feather up to the campsite; soil-bearing top.
            length=abs(end-x)
            for d in [.43,.89,1.53,2.31,3.12,4.2,5.16,6.04,7.5]:
                if d>=length:continue
                x1=x-sg*d
                y1=blend(y,lvl,smooth(0.,.83 if sg==1 else 3.85,d))
                row.append((x1,max(y1,h(x1,z)+.09),z))
            while len(row)<10:
                prev=row[-1]
                x1=blend(prev[0],end,1/(11-len(row)))
                row.append((x1,max(lvl,h(x1,z)+.09),z))
            row.append((end,max(lvl,h(end,z)+.09),z))
            l=row[-1][1]
            for off,fall in [(.72,.08),(1.58,.31),(2.63,.65),(3.62,.93),(4.5,1.)]:
                xn=end-sg*off;row.append((xn,blend(l,h(xn,z)-.55,fall),z))
        else:row=[root]*16
        assert len(row)==16
        rows.append(row)
    sheet(rows,camp_color,'camp_right' if sg>0 else 'curve_left')
def collect(tri):
    tri=np.asarray(tri,float)
    a=tri[:,0];b=tri[:,1]-a;c=tri[:,2]-a
    den=b[:,0]*c[:,2]-c[:,0]*b[:,2]
    ok=abs(den)>1.e-9
    return a[ok],b[ok],c[ok],den[ok]
def sample(t,x,z,fallback=-1.e5):
    a,b,c,den=t; dx=x-a[:,0];dz=z-a[:,2]
    u=(dx*c[:,2]-dz*c[:,0])/den;v=(b[:,0]*dz-b[:,2]*dx)/den
    ok=(u>=-.000015)&(v>=-.000015)&(u+v<=1.000015)
    return float(np.max(a[ok,1]+b[ok,1]*u[ok]+c[ok,1]*v[ok])) if ok.any() else fallback
overlay=collect(skins)
def Y(x,z):return max(gl.grade(x,z),sample(overlay,x,z),h(x,z))
def at(x,z,off=0.):return (float(x),Y(x,z)+off,float(z))
def normal(a,b):
    d=circ(a,b);return (-(b[-1]-a[-1])/d,(b[0]-a[0])/d)
def drift(p,n,d):return (p[0]+d*n[0],p[-1]+d*n[1])
def station_path(path,spacing=.56):
    points=[path[0]]
    for a,b in zip(path,path[1:]):
        count=int(ceil(circ(a,b)/spacing))
        points.extend(lerp(a,b,j/count) for j in range(1,count+1))
    return points
rail_qa={};ties=[]
def drawrail(key,path,skip=0.,fwd0=None,fwd1=None,fade=False):
    pts=station_path(path,.53)
    ns=[normal(pts[max(0,i-1)],pts[min(i+1,len(pts)-1)]) for i in range(len(pts))]
    if fwd0 is not None:ns[0]=fwd0
    if fwd1 is not None:ns[-1]=fwd1
    length=sum(circ(a,b) for a,b in zip(pts,pts[1:]))
    qa={'length_m':round(length,3),'centerline':round3([at(*p) for p in path])}
    maxgap=0.;gmax=0.
    for sgn in (-1,1):
        def railp(i):
            t=1 if not fade else 1-smooth(.795,1.,i/(len(pts)-1))
            return at(*drift(pts[i],ns[i],sgn*.48),.055*t-.014*(1.-t))
        guide=[railp(i) for i in range(len(pts))]
        def section(i):
            # One continuous rust web and chamfered running face. No internal
            # caps per span, doubled coplanar crowns or separated beam ends.
            p=guide[i];n=ns[i]
            if key in ('fork_left','shed_curve'):
                p=wet(p,p[1]-.009*(1.-smooth(0.,.36,i/len(guide))))
            return [wet(drift(p,n,d),p[1]+v) for d,v in
                ((-.032,-.024),(-.032,.014),(-.022,.025),(.022,.025),(.032,.014),(.032,-.024))]
        rings=[section(i) for i in range(len(guide))]
        for j,(a,b) in enumerate(zip(guide,guide[1:])):
            gap=(a[1]+b[1])*.5-Y(*XZ(lerp(a,b,.5)))-.025
            maxgap=max(maxgap,gap)
            gmax=max(gmax,abs(a[1]-b[1])/max(.03,circ(a,b)))
            for e,col in enumerate(('70442c','946944','ae815e','8b5b3a','67432e')):
                m.face(M,col,[rings[j][e],rings[j][e+1],rings[j+1][e+1],rings[j+1][e]])
    qa.update(max_rail_under_m=round(maxgap,3),max_segment_grade=round(gmax,3))
    q=0.;nexttie=skip+.28
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        l=circ(a,b)
        if q<=nexttie<=q+l:
            u=(nexttie-q)/l;p=lerp(a,b,u);n=lerp(ns[j],ns[j+1],u)
            off=.013 if not fade else .013-.048*smooth(.81,1.,nexttie/length)
            A0=at(*drift(p,n,-.745),off);B0=at(*drift(p,n,.745),off)
            if not any(circ(p,bp)<.29 for bp in ties):
                m.beam(W,m.tint('5b412c',.13),A0,B0,.055,.154)
                ties.append(p)
            nexttie+=.642+rng.uniform(-.046,.046)
        q+=l
    rail_qa[key]=qa
    return qa['centerline']
def fern(x,z,size=.50):
    y=Y(x,z)-.028
    for i in range(8):
        theta=2.39996*i+rng.random()*.33;w=size*rng.uniform(.09,.18)
        dx=cos(theta);dz=sin(theta);l=size*rng.uniform(.52,1.12)
        a=x,y,z;b=x+dx*l*.42,y+l*.68,z+dz*l*.42;c=x+dx*l,y+rng.uniform(.33,.74)*l,z+dz*l
        l1=b[0]+dz*w,b[1]-.041,b[2]-dx*w;r1=b[0]-dz*w,b[1]-.041,b[2]+dx*w
        color=m.tint('698347',.24)
        for tri in [(a,b,l1),(a,r1,b),(b,c,l1),(r1,c,b)]:
            m.face(G,color,tri,vcols=[shade(color,.68),color,shade(color,1.07)])

# EP05 05:15.5. Both tracks physically and visually meet, shoulder-level switch
# on viewer's left, assembled dry-stone bank on the right. Which leg became
# the cave walk is an interpolation in this candidate, not a source claim.
right=[xz_st(i+50,w) for i,w in enumerate([0.,.44,1.25,2.04,2.57,2.69,2.34,1.66,.89,.26,0.])]
left=[xz_st(i+50,w) for i,w in enumerate([0.,-.18,-.62,-1.39,-2.38,-3.35,-3.91,-4.08,-4.])]
main=drawrail('fork_right',right,0.,gl.frames[50][2:],gl.frames[60][2:])
siding=drawrail('fork_left',left,1.33,gl.frames[50][2:],None,True)
meta['siding']=siding
for i in range(26,30):
    j=2*i-50;meta['walk_waypoints'][i]=round3(wet(main[j],main[j][1]-.02))
meta['glades']['b'][-1]=main[8]
meta['glades']['d'][0]=main[2]
# Fine ballast, moss and a few visibly overgrown ties. Keep the final point
# clear of solid objects; no made-up destinations, dead-end barrier or gates.
for i in range(18):
    x,z=drift(left[-1],normal(left[-2],left[-1]),rng.uniform(-1.35,1.4))
    fern(x+rng.uniform(-1.25,.84),z+rng.uniform(-.45,.45),rng.uniform(.32,.78))
for j,(ix,off) in enumerate([(58.4,-4.53),(59.12,-3.93)]):
    x,_,z=frame(ix,off)
    add_spray(x,Y(x,z)+.66,z,2.34,1.48,2.04,41.2+j*.81)
# Replace the false buffer's overgrowth with one tapered cover in perspective.
for idx,s in zip((104,105),[(58.98,-5.11),(60.22,-4.73)]):
    x,_,z=frame(*s)
    spr[idx]=round3([x,Y(x,z)+.67,z,2.9,1.7,2.7,source_spr[idx][-1]])
q=gl.frames[50];ux,uz,nx,nz=q;swx,swz=xz_st(50,-1.73);swy=Y(swx,swz)
def sw(u,v,w):return swx+u*ux+w*nx,swy+v,swz+u*uz+w*nz
yaw=atan2(uz,ux)
m.box(M,'60615a',sw(0,.043,0),(.61,.11,.44),yaw)
m.box(M,'403f38',sw(0,.14,0),(.41,.137,.26),yaw)
m.tube(M,'53453a',sw(0,.10,0),sw(0,1.01,0),.03,8)
m.tube(M,'3d3b34',sw(0,.15,0),sw(-.18,.50,-.24),.021,7)
m.tube(M,'cbc8b3',sw(-.18,.50,-.24),sw(-.23,.59,-.304),.047,8)
m.box(M,'463c31',sw(0,1.06,0),(.041,.381,.164),yaw)
m.box(B,'dedcc6',sw(-.024,1.06,0),(.013,.327,.112),yaw)
m.tube(M,'4e4535',sw(0,.077,.14),sw(0,.077,1.25),.023,6)
for s0 in (-1,1):
    for s1 in (-1,1): m.tube(M,'ad9474',sw(s0*.24,.095,s1*.167),sw(s0*.24,.127,s1*.167),.018,6)
# A tapered bank formed by solid, irregular stones rather than a flat wall.
# Position its body behind the route and outside the old glade b. Keep the
# corner clear of the fading Y spur and the return.
bankoffs=[(46.26,3.17,.38),(46.96,2.86,1.06),(47.63,2.66,1.82),(48.21,2.61,2.30),
          (48.87,2.70,2.38),(49.52,2.89,2.29),(50.2,3.14,2.03),(50.86,3.48,1.66),
          (51.48,3.98,1.10),(52.12,4.48,.43)]
def bankpt(st,offset,height):
    x,_,z=frame(st,offset)
    return x,Y(x,z)+height,z
ridge=[]
for (st,ofs,height) in bankoffs:
    a=bankpt(st,ofs,-.34);x,y,z=a
    ux,uz,nx,nz=gl.frames[int(st)]
    top=(x+nx*.36,y+height+.31,z+nz*.36)
    rear=(x+nx*1.44,Y(x+nx*1.44,z+nz*1.44)-.16,z+nz*1.44)
    ridge.append((a,top,rear))
    for k in range(max(1,int(ceil(height/.69)))):
        t0=st+rng.uniform(-.135,.135)
        px,_,pz=frame(t0,ofs+k*.103)
        yaw=atan2(uz,ux)+pi+rng.uniform(-.18,.18)
        col=rng.choice(['777964','848976','6e7563','7c8068','929175','727756'])
        yy=y+.636+k*.603
        m.fieldstone_boulder(E,col,(px,yy,pz),rng.uniform(.68,.89),rng.uniform(.385,.517),.39,yaw=yaw,sides=7)
    m.sphere(G,m.tint('67823e',.21),top,.79,.23,.66,seg=8,rings=4,fuzz=.18)
    if st>47.3 and st<50.95:
        add_spray(top[0]+nx*.31,top[1]+.27,top[2]+nz*.31,1.63,1.04,1.33,st)
    for j in range(3):
        x1,_,z1=frame(st+rng.uniform(-.27,.26),ofs-rng.uniform(.46,.79))
        fern(x1,z1,rng.uniform(.18,.53))
for a,b in zip(ridge,ridge[1:]):
    for ja,cc in [(0,'4e5841'),(1,'657a4d')]:
        p=[a[ja],b[ja],b[ja+1],a[ja+1]]
        n=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]))
        if (ja==1 and n[1]<0) or (ja==0 and n[2]<0):p.reverse()
        m.face(E if ja==0 else G,cc,p);m.face(C,'808080',p)
for a in (ridge[0],ridge[-1]):m.face(E,'5a6246',a);m.face(C,'808080',a)

# EP05 03:21.1 round orange-rimmed traffic mirror; pale reflective sleeve.
# This is a fixed authored environment/rim, not a live reflection camera.
mx,mz=-244.85,118.35; my=Y(mx,mz)
ux,uz=.91,.4146;nx,nz=-uz,ux
def mp(u,w,t,ux=ux,uz=uz,nx=nx,nz=nz):return mx+ux*u+nx*w,my+t,mz+uz*u+nz*w
m.tube(M,'928b77',mp(0,0,-.18),mp(0,0,.16),.095,9)
m.tube(M,'c76327',mp(0,0,.071),mp(0,-.18,.66),.041,9)
m.tube(M,'df6e27',mp(0,-.18,.646),mp(0,-.18,2.63),.038,10)
m.tube(B,'dfddcb',mp(0,-.18,1.854),mp(0,-.18,2.19),.042,10)
m.tube(M,'834428',mp(.01,-.18,2.56),mp(.107,-.18,2.56),.077,10)
m.tube(M,'e27728',mp(.06,-.18,2.67),mp(.15,-.18,2.67),.372,36)
def pane(a,j):
    rad=.345*j/5
    return mp(.152+.055*(1-(j/5)**2),-.18+cos(a)*rad,2.67+sin(a)*rad)
def pane_color(p):
    alt=p[1]-my-2.67;w=(p[2]-mz)*nz+(p[0]-mx)*nx+.18
    if alt<-.08: return mix_rgb('a2b477','d9dfad',smooth(-.09,-.28,alt))
    c=mix_rgb('516532','7c9643',.48+.45*sin(w*22+alt*16)*cos(w*9-alt*19))
    return mix_rgb(c,'c6e2dd',smooth(.04,.33,alt+.062*sin(w*24)))
for j in range(5):
    for i in range(36):
        a,b=tau*i/36,tau*(i+1)/36
        ps=[pane(a,j),pane(a,j+1),pane(b,j+1)]+([pane(b,j)] if j else [])
        m.face(B,'93a46c',ps,vcols=[pane_color(p) for p in ps])
for i in range(2,10):
    m.tube(B,'fbf3ba',pane(tau*i/36,5),pane(tau*(i+1)/36,5),.0055,4)
# Outside of ForestPass walking width. No invisible barricade across the fork.
m.tube(None,'808080',mp(0,-.12,-.09),mp(0,-.18,2.64),.048,7,hit=True)
for i in range(7):
    fern(mx+rng.uniform(-.52,.40),mz+rng.uniform(-.42,.22),rng.uniform(.22,.43))

# EP05 03:39.5. The short curve into a double-door store appears before the
# forest switch. The store is a closed scenic structure; no invented interior.
short=[XZ(rr[4]),(-244.38,126.83),(-243.54,127.01),(-242.66,127.01),
       (-241.65,126.86),(-240.71,126.56),(-239.76,126.26),(-238.88,126.055),
       (-237.65,125.93),(-236.25,125.91)]
meta['store_siding']=drawrail('shed_curve',short,2.15,gl.frames[4][2:],(0.,1.))
front=-236.20; back=-232.33; lz=124.29;rz=127.53; mid=(lz+rz)*.5;tc=(front+back)*.5;wide=back-front;depth=rz-lz
base=16.951; low=base+2.63; high=base+3.71
roof=lambda z:blend(high,low,(z-lz)/(rz-lz))
m.box(S,'6a6e64',(tc,base-.45,mid),(wide+.066,.90,depth+.042),bot_ao=.58)
m.colbox((tc,base+.946,mid),(wide,3.496,depth))
m.box(W,'433d34',(tc,base+1.246,mid),(wide-.025,2.513,depth-.028))
# Walls, standing seams, corner returns, and two independently framed leaves.
for z,hei in [(lz,high),(rz,low)]:
    m.fluted_corrugated_wall(M,front,z,back,z,base,hei-.025,'758a8f',pitch=.118,amp=.012,hit=False)
    for x in (front,back):
        m.box(M,'51656c',(x,(base+hei)/2,z),(.096,hei-base+.042,.078))
    m.box(M,'4c5855',(tc,base+.052,z),(wide,.092,.077))
    m.box(M,'50595a',(tc,hei-.081,z),(wide,.135,.062))
    for i in range(1,4):
        x=blend(front,back,i/4.)
        m.box(M,'64777c',(x,(base+hei)/2,z),(.047,hei-base,.061))
for x in (front,back):
    for j in range(32):
        a=blend(lz,rz,j/32);b=blend(lz,rz,(j+1)/32)
        y0=base+2.43 if x==front else base
        m.face(M,m.tint('7d939d',.12),[(x,y0,a),(x,y0,b),(x,roof(b),b),(x,roof(a),a)])
        m.beam(M,m.tint('647981',.09),(x,y0,b),(x,roof(b),b),.015,.025)
        if j%5==1:
            m.beam(M,'8a6e55',(x-.016 if x==front else x+.016,roof(b)-.055,b),
                   (x-.016 if x==front else x+.016,roof(b)-rng.uniform(.13,.62),b),.009,.018)
for j in (-1,1):
    a=mid+j*(depth/4-.014);door_x=front-.031
    m.box(M,'73848b',(door_x,base+1.196,a),(.053,2.446,depth/2-.055),bot_ao=.75)
    m.fluted_corrugated_wall(M,front-.07,a-.73,front-.07,a+.73,base+.04,base+2.411,
                             'a9bbc1' if j==1 else 'a1b2b9',pitch=.115,amp=.008,hit=False)
    for z in [a-.753,a+.753]:
        m.box(M,'4e6065',(front-.088,base+1.217,z),(.066,2.434,.052))
    for dy in [.051,1.06,2.387]:
        m.box(M,'4d5d5b',(front-.101,base+dy,a),(.056,.063,1.534))
    for dy in (.32,1.92):
        m.box(M,'54483b',(front-.116,base+dy,a+j*.71),(.056,.097,.157))
    z=mid+j*.111
    for dy in (.926,1.119):m.tube(M,'4f493c',(front-.1,base+dy,z),(front-.222,base+dy,z),.016,6)
    m.tube(M,'493831',(front-.222,base+.934,z),(front-.222,base+1.121,z),.021,7)
m.box(M,'414b46',(front-.065,base+2.463,mid),(.142,.125,depth+.082))
for x in (front-.139,back+.159):
    m.beam(M,'46565a',(x,roof(lz-.165),lz-.165),(x,roof(rz+.175),rz+.175),.125,.064)
for z in (lz-.165,rz+.175):
    m.box(M,'4a5753',(tc,roof(z)-.015,z),(wide+.351,.102,.08))
m.fluted_sloped_sheet(M,(back+.16,roof(lz-.17)+.038,lz-.17),(front-.148,roof(lz-.17)+.038,lz-.17),
                      (back+.16,roof(rz+.174)+.038,rz+.174),(front-.148,roof(rz+.174)+.038,rz+.174),
                      '61777d',pitch=.118,amp=.018)
# Short side canopy over the high flank; no extra room consuming ForestPass.
eave1=(front+.29,base+3.31,lz-.023);eave2=(back+.06,base+3.31,lz-.023)
aw1=(front+.29,base+2.946,lz-.497);aw2=(back+.06,base+2.946,lz-.497)
m.fluted_sloped_sheet(M,eave1,eave2,aw1,aw2,'69797a',pitch=.113,amp=.016)
m.beam(W,'424844',aw1,aw2,.071,.067)
for q in (.05,.485,.93):
    e=lerp(aw1,aw2,q);m.beam(W,'564d3e',(e[0],base+2.52,lz-.042),e,.061)
# Foreground weathered equipment chest and loose flanged axle to the side.
xx,zz=-239.52,124.63;yy=Y(xx,zz)+.013
m.box(W,'634b35',(xx,yy+.25,zz),(.648,.63,.736),bot_ao=.63)
m.colbox((xx,yy+.245,zz),(.629,.545,.70))
for z in [zz-.288,zz+.288]:
    m.box(M,'524539',(xx,yy+.557,z),(.679,.055,.056))
    for x in (xx-.325,xx+.325):m.box(M,'544337',(x,yy+.248,z),(.035,.62,.058))
for i in range(4):
    m.box(W,m.tint('755a3a',.14),(xx-.33,yy+.042+.141*i,zz),(.028,.132,.535))
m.box(M,'473d36',(xx-.359,yy+.412,zz),(.046,.178,.143))
ax=-239.933;az=125.50
m.tube(M,'5b483a',at(ax,az-.319,.133),at(ax,az+.316,.133),.031,8)
for off in [-.271,.271]:
    z=az+off
    m.tube(M,'533c2e',at(ax,z-.033,.131),at(ax,z+.033,.131),.136,14)
    m.tube(M,'876242',at(ax,z-.041,.132),at(ax,z+.042,.132),.093,14)
    m.tube(M,'4d4034',at(ax,z-.047,.132),at(ax,z+.046,.132),.045,9)
# Stacked short squared timbers on the near outside shoulder; leave the
# adjacent rail's full gauge clear on the +Z side.
for j in range(3):
    for q in range(3-j):
        x=-236.948;z=127.555+(q+j*.5)*.153
        y0=Y(x,z)
        m.box(W,m.tint('816344',.16),(x+j*.036,y0+.046+j*.123,z),(.782,.129,.153))
for x,z in [(-239.02,124.33),(-236.55,124.44),(-237.3,127.75),(-240.51,124.38),(-238.05,124.27),(-241.11,124.73)]:
    fern(x,z,.26)
# Woodland around the old gauge, not across its centre. A row of saplings
# and bracken masks metal ends without adding another hard barrier.
for i in [6,7,9,11,12,14,15]:
    for s in [1.,-1.]:
        if s<0 and i<11:continue
        x,z=xz_st(i,1.79*s)
        fern(x,z,rng.uniform(.26,.58))
# Curve into vegetation LEFT before the cave, leaving a walkable soil threshold
# between the rail and the mouth. Existing inside geometry is not touched.
curve=[XZ(rr[76]),(-311.574,131.04),(-311.74,131.90),(-311.734,132.64),
       (-311.55,133.41),(-311.204,134.031),(-310.672,134.611),(-310.042,135.015),
       (-309.308,135.26),(-308.471,135.416),(-307.666,135.434),(-306.756,135.344),(-305.528,135.033)]
meta['forest_curve']=drawrail('left_into_trees',curve,0.,gl.frames[76][2:],None,True)
# Two former road trees would pierce the approach and the second tent. Retain
# their canopy count; translate the two trunks to the woods and reground.
for idx,x,z in [(98,-305.37,133.68),(101,-318.53,131.44)]:
    old=spr[idx]
    newy=Y(x,z);dx=x-old[0];dz=z-old[2];dy=newy-h(old[0],old[2])
    pole=old[1]+dy
    m.tube(W,m.tint('52402f',.11),(x,newy-1.32,z),(x,pole-1.32,z),.363,8,.16)
    for j in (idx,idx+1):
        s=spr[j];spr[j]=round3([s[0]+dx,s[1]+dy,s[2]+dz]+s[3:])
    spr[idx+2]=round3([x-.35,newy+.75,z+.015,1.88,1.54,1.93,old[-1]+.13])
# Gently stepped terminal cover, not an abrupt rail stop.
for i,(x,z) in enumerate([(-305.71,135.06),(-304.65,135.83),(-305.35,136.59),(-306.11,136.97),(-305.10,134.24)]):
    add_spray(x,Y(x,z)+.76,z,2.42,2.22,2.41,11.15+i)
for i in range(19):
    x=rng.uniform(-307.75,-305.14);z=rng.uniform(133.88,137.14)
    fern(x,z,rng.uniform(.32,.81))

# Clear the eye line to the two tents; keep low greenery in the hollow.
spr[96]=round3([-315.21,Y(-315.21,128.87)+.39,128.87,1.25,.89,1.61,source_spr[96][-1]])
# EP05 07:52/07:56. Two pitched tents with slightly staggered ridges,
# gussets, folded rain flaps, sewn edges, and tensioned cords. Anchor each
# skirt and stake to its own surface, not to one plane hovering above the site.
tents=[]
def tent(cx,cz,yaw,w,d,height,col):
    co,si=cos(yaw),sin(yaw)
    def foot(u,v):return cx+co*u-si*v,cz+si*u+co*v
    base=Y(cx,cz);p=base+height
    def P(u,v,off=0.):return at(*foot(u,v),off)
    def V(u,v,y):return wet(foot(u,v),y)
    def fabric(u,v):
        # Concave panel and a slightly taut ridge.
        a=P(u*w,v*d,-.054);delta=(1-abs(u))*(1-v*v)
        y=blend(p,a[1],abs(u))-.045*delta-.062*sin(pi*abs(u))+.009*cos(11.*v)*sin(pi*abs(u))
        return wet(a,y)
    for side in (-1,1):
        cloth=shade(col,.93 if side<0 else 1.08)
        for i in range(5):
            for j in range(6):
                k=i/5;l=(i+1)/5;lo,hi=(j-3)/3,(j-2)/3
                vertices=[fabric(k*side,lo),fabric(k*side,hi),fabric(l*side,hi),fabric(l*side,lo)]
                if side<0:vertices.reverse()
                m.face(B,shade(cloth,1.-.212*k),vertices)
        for v in (-1,0,1):
            for k in range(5):
                a,b=fabric(k*side/5,v),fabric((k+1)*side/5,v)
                m.tube(B,shade(cloth,1.175),a,b,.009,4)
        for v in (-.909,.909):
            stake=P(side*(w+.122),v*d,.041)
            m.tube(W,'70563b',wet(stake,stake[1]-.106),wet(stake,stake[1]+.085),.020,5)
            m.tube(B,'b9a881',fabric(side*.627,v),stake,.007,4)
        for end in (-1,1):
            v=end*d
            apex=V(0,v,p);e=P(side*w,v,-.035);foot_mid=P(0,v,-.027)
            m.face(B,shade(col,.61 if end<0 else .86),[e,apex,foot_mid])
            if end<0:
                seam=P(side*.077,v-.01,-.013)
                flap=V(side*.53*w,v-.025,blend(p,e[1],.55))
                a=V(0,v-.009,p-.016)
                b=P(side*(w-.017),v-.016,-.021)
                m.face(B,shade(col,.84),[a,b,seam])
                m.face(B,shade(col,.77),[a,flap,seam])
                m.tube(B,shade(col,.98),a,seam,.008,4)
                for y in (.21,.49,.76):
                    t=lerp(a,seam,y)
                    m.tube(W,'534637',(t[0]-.029,t[1],t[2]-.005),(t[0]+.029,t[1],t[2]-.005),.012,5)
            m.tube(B,shade(col,.73),apex,e,.013,4)
    m.tube(W,'7d5b3d',V(0,-d-.053,p+.004),V(0,d+.053,p+.004),.024,7)
    for v in (-d-.037,d+.037):
        m.tube(W,'674e34',P(0,v,-.056),V(0,v,p+.09),.022,7)
    # Match the A profile with two narrow inner volumes, not a full-size cube.
    m.colbox((cx,base+.158,cz),(1.625*w,.637,1.946*d),yaw)
    m.colbox((cx,base+.827,cz),(.77*w,.775,1.946*d),yaw)
    tents.append(dict(center=round3((cx,base,cz)),front=round3(P(0,-d)),width=2*w,length=2*d,ridge=round3(V(0,0,p)),
                      bearings=round3([P(k*w,v*d) for k in (-1,1) for v in (-1,1)])))
tent(-314.86,133.39,.083,.878,1.14,1.556,'b69b71')
tent(-316.895,132.967,-.042,.867,1.135,1.528,'ad956e')
for x,z in [(-317.78,134.82),(-314.64,135.02),(-317.97,131.84),(-316.46,131.22),(-317.12,135.45),(-318.28,134.41),(-314.9,135.62)]:
    fern(x,z,rng.uniform(.23,.54))
# A few small dull stones bury seams in the soil and vary the forecourt.
for i in range(33):
    x,z=rng.choice([(-311.34,136.37),(-313.72,135.46),(-307.11,136.41),(-310.64,137.55)])
    x+=rng.uniform(-.94,.96);z+=rng.uniform(-.72,.72)
    m.sphere(S,m.tint('938a76',.21),at(x,z,-.017),rng.uniform(.027,.107),.035,rng.uniform(.032,.074),seg=5,rings=3,fuzz=.08)
# Reduce three old ground clumps over the open side of the relocated Y.
# No old cave or cliff sprays are touched.
for i in (305,306,307):
    x,y,z,w,d,r0,seed=spr[i]
    spr[i]=round3([x,Y(x,z)+.066,z,w*.46,d*.42,r0*.46,seed])
# A wooded margin behind the orange mirror. D's urban trail runs along the
# other side of the shed. Use live saplings and an uneven hedge instead of
# pretending a third connection has a mountain gate or a solid barrier.
for j,(x,z,height,w) in enumerate([(-244.62,115.87,6.98,.132),(-241.77,115.45,7.95,.188),
                                  (-246.82,115.28,8.54,.181),(-238.86,117.02,7.36,.171),
                                  (-233.23,116.74,8.56,.203),(-229.56,125.78,7.41,.186),
                                  (-226.54,125.71,8.09,.181),(-225.69,117.25,6.68,.151)]):
    y=Y(x,z)
    assert min(circ(a,(x,z)) for a in fp)>2.83
    assert min(circ(a,(x,z)) for a in rr)>3.03
    stem=[(x,y-.38,z),(x-.18,y+height*.41,z+.09),(x+.36,y+height*.79,z+.27),(x+.26,y+height,z-.05)]
    for i in range(3):
        m.tube(W,'574737',stem[i],stem[i+1],w*(1.-.29*i),7,w*(1.-.29*(i+1)))
    for i in range(3):
        a=i*2.399+j*.994
        a0=lerp(stem[1],stem[2],.32*i);a1=(x+1.25*cos(a),a0[1]+1.05,z+1.17*sin(a))
        a2=(x+1.91*cos(a),a0[1]+1.89,z+1.65*sin(a))
        m.tube(W,'604a34',a0,a1,w*.49,6,w*.32);m.tube(W,'64503b',a1,a2,w*.35,6,.029)
        add_spray(*a2,3.62,2.41,3.38,a)
    add_spray(x+.22,y+height,z,4.52,3.53,4.12,9.42+j*.55)
for j,(x,z,width,ht) in enumerate([(-245.99,116.2,1.62,1.53),(-244.51,116.88,1.47,1.86),
        (-242.73,117.70,2.32,2.10),(-242.01,117.01,2.56,2.41),(-240.86,117.69,2.01,1.86),
        (-238.96,118.18,2.6,2.14),(-247.77,115.12,3.23,2.12),(-238.07,124.14,.95,.74),
        (-240.77,124.01,1.28,.79),(-235.17,124.155,1.11,1.31),(-233.1,124.18,.99,.91),
        (-230.89,124.99,2.17,1.73),(-229.76,125.35,2.96,2.25),(-227.88,125.96,3.17,2.37)]):
    add_spray(x,Y(x,z)+ht*.268,z,width,ht,width*.814,8.02+j*.74)
    fern(x+.25,z+.13,.327)
# Pale, irregular cheek fractures embedded into the outside cap. The
# source's original cave arch, floor, forbidden sign, and geometry remain.
# No stones are placed in the free 3.2m throat or its player-height sweep.
px,pz=-310.5,140.5;fx,fz=-.5538,.8326;nx,nz=-fz,fx;faceyaw=atan2(fx,-fz)
def cheek(d,y,near):
    return (px+nx*d-fx*near,y,pz+nz*d-fz*near)
stones=[(-3.43,19.34,1.18,1.31,.37,'8d8b73'),
        (-3.24,20.81,.95,.92,.25,'969787'),(-2.43,21.96,1.33,.79,.345,'989682'),
        (-1.05,22.54,1.63,1.04,.239,'b0aa91'),(.96,22.25,1.38,.887,.34,'aaa68c'),
        (2.71,21.65,1.17,1.14,.382,'9c9781'),(3.11,20.04,.82,1.14,.327,'848574'),
        (3.36,18.76,1.18,.81,.424,'787d69'),(4.27,20.29,.72,.67,.438,'949778')]
for j,(off,y,r1,r2,dep,pc) in enumerate(stones):
    center=cheek(off,y,.017)
    m.fieldstone_boulder(E,pc,center,r1,r2,dep,faceyaw+.038*sin(j*2),sides=8)
for j,(off,y,w,ht) in enumerate([(-3.5,19.44,1.45,1.74),(-3.53,20.38,1.91,1.90),
        (-2.83,21.84,1.81,1.31),(-2.17,22.56,1.46,1.41),(3.47,19.27,1.37,1.49),
        (3.90,20.30,1.59,1.89),(4.06,21.73,2.19,1.44),(.54,23.08,2.6,1.59)]):
    add_spray(*cheek(off,y,.37),w,ht,w*.716,26.16+.37*j)
# Camera points are at player FOOT level plus start clearance, not eye-height.
def camera(x,z,tx,ty,tz,fov=65):
    return [round3(at(x,z,.11)),round3([tx,ty,tz]),fov]
cams={
 'railmirror':camera(fp[150,0],fp[150,2],-248.33,16.87,119.03,60),
 'railyard':camera(r[3,0],r[3,2],-236.4,18.50,127.36,50),
 'railfork':camera(-258.54,136.96,-266.59,22.37,133.05,55),
 'railcamp':camera(-310.01,127.85,-313.58,19.85,136.78,58),
 'railportal':camera(r[77,0],r[77,2],-310.44,19.11,140.51,67)
}
for a,b in [('camp','railcamp'),('yswitch','railfork'),('store','railyard'),('mirror','railmirror'),('portal','railportal')]:
    pos,target,fov=cams[b]
    meta['qa_anchors'][a+'_eye']=round3(wet(pos,pos[1]-.11))
    meta['qa_anchors'][a+'_tgt']=target
meta['ep05_study']={'source':'EP05 03:21,03:39,05:15,07:52,07:56,11:17; not a continuous map. Rail destinations not established.',
    'right_continuation':'playable design choice, not an anime claim',
    'tents':tents,'store_door':round3([front,base,mid]),'mirror':round3(mp(.154,-.18,2.67)),
    'original_through_road_unchanged':True}
assert meta['walk_waypoints'][30:]==source['walk_waypoints'][30:]
assert meta['walk_waypoints'][:26]==source['walk_waypoints'][:26]
for key in ('cabin_center','cabin_stern','cave_lights','portal','cave_exit','portal_sign','trail_sign'):
    assert source[key]==meta[key]
assert source_spr[106:305]==spr[106:305] and source_spr[308:]==spr[308:len(source_spr)]
assert set(g.meshes)==set(m.groups)
assert len(rail_qa)==4
assert len(tents)==2
# Verify surface sheet geometry against exact triangulation before export.
T=np.asarray(skins); normalv=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
assert np.min(normalv[:,1])>1e-8
skinArea={key:round(float(normalv[lo:hi,1].sum()/2),2) for key,(lo,hi) in skinGroups.items()}
assert all(v['max_rail_under_m']<=.055 for v in rail_qa.values())
# Check outside ties and front approach with the real collision surface only;
# the original tunnel/elevated sea are layered, never ray-sample those in 2D.
def planeindex(tris):
    t=np.asarray(tris,float);s=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    return collect(t[s[:,1]>1.e-6])
cgroups=m.groups[C]
xyz=np.array(cgroups[0]);cid=np.array(cgroups[3]).reshape(-1,3)
cnew=xyz[cid[check[C][2]:]]
basecoll=np.asarray(gl.triangles)
# Keep first cave floor in last outdoor casts: the tunnel lip turns slightly.
retained=xyz[cid[:check[C][2]]]
lip=retained[(retained[:,:,0].min(1)<-309.) & (retained[:,:,0].max(1)>-312.) & (retained[:,:,2].max(1)>=139.9) & (retained[:,:,2].min(1)<141.5) & (retained[:,:,1].max(1)<18.) & (retained[:,:,1].min(1)>17.)]
topindex=planeindex(np.vstack([basecoll,cnew,lip,retained[:12]]))
newindex=planeindex(cnew[len(skins):])
def floor(x,z):
    return max(sample(topindex,x,z),h(x,z))
def scan(label,route,half=.28):
    p=station_path([XZ(v) for v in route],.157)
    centre=[];rim=[];excess=[]
    for i,a in enumerate(p):
        c=floor(*a);centre.append(c);excess.append(sample(newindex,*a)-Y(*a))
        n=normal(p[max(0,i-1)],p[min(i+1,len(p)-1)])
        for sgn in (-1,1):
            w=drift(a,n,half*sgn);y=floor(*w)
            rim.append(abs(y-c))
            excess.append(sample(newindex,*w)-Y(*w))
    dist=np.array([circ(a,b) for a,b in zip(p,p[1:])])
    dy=abs(np.diff(centre))
    return dict(samples=len(p),metres=round(float(sum(dist)),2),
         max_step=round(float(max(dy)),3),max_forward_grade=round(float(max(dy/dist)),3),
         max_cross=round(float(max(rim)),3),intrusion_above_earth=round(max(0.,float(max(excess))),4))

# Check both the old and new travel line, and the alternative leg of the Y.
routes={
 'rail_all_outside':meta['walk_waypoints'][:42],
 'old_K0_K41':source['walk_waypoints'][:42],
 'forestpass_near_mirror':fp[134:163],
 'store_turnout':short[:-1]+[(-236.712,125.91)],
 'fork_left':left,
 'fork_right':right,
 'camp_walk': [XZ(r[76]),(-312.98,130.87),(-314.4,131.18),(-315.56,131.04),(-316.91,130.88)],
 'left_curve':curve,
 **{'arm_'+k:v for k,v in meta['glades'].items()}}
report={}
for key,route in routes.items():
    report[key]=scan(key,route)
    print('static',key,report[key],flush=True)
for name,rec in report.items():
    assert rec['intrusion_above_earth']<.09 and rec['max_step']<.10 and rec['max_cross']<.20,(name,rec)
# Verify seam heights along the shared boundary, not only at the vertices.
maxerr=0
for key,lines in SeamRuns.items():
    for a,b in lines:
        for f in np.linspace(.02,.98,13):
            p=lerp(a,b,float(f));x,y,z=p
            delta=abs(sample(overlay,x,z)-y)
            maxerr=max(delta,maxerr)
            assert delta<.0005,(key,p,delta)
for camp in tents:
    for bearing in camp['bearings']:
        assert abs(floor(*XZ(bearing))-bearing[1])<.008,bearing
assert abs(floor(-236.48,mid)-base)<.14
assert abs(floor(-236.48,mid)-Y(-236.48,mid))<.08
guard()
OUT.mkdir(exist_ok=True,mode=0o700)
def emit(path,obj):
    with (OUT/path).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,separators=(',',':'),allow_nan=False)
m.export(OUT/'KamomeCove.glb')
after=GLB(OUT/'KamomeCove.glb')
again={}
for name,(keep,remap,ct) in check.items():
    for attr in ['POSITION','NORMAL','COLOR_0']:
        expected=g.read(name,attr)[keep];actual=after.read(name,attr)
        assert np.array_equal(expected,actual[:len(expected)]),(name,attr)
        assert np.isfinite(actual).all()
    ind=after.read(name,'indices');assert np.array_equal(remap,ind[:ct])
    assert ind.max()<len(after.read(name)) and (not len(ind[ct:]) or ind[ct:].min()>=keep.sum())
    again[name]=dict(kept=int(ct),retired=int(len(g.read(name,'indices'))-ct),added=int(len(ind)-ct))
# Check float32 round-trip of every new supporting soil triangle.
post=after.read(C)[after.read(C,'indices')][check[C][2]:check[C][2]+len(skins)]
assert np.array_equal(post,np.asarray(skins,'<f4'))
def trisigs(t):return set(tuple(tr.reshape(-1).tolist()) for tr in t)
visible=set()
for name in [E,G]:
    visible|=trisigs(after.read(name)[after.read(name,'indices')][check[name][2]:])
assert trisigs(post).issubset(visible)
emit('kamome_route_waypoints.json',meta)
emit('kamome_cove_sprays.json',spr)
emit('ep05_qa.json',dict(base=frozen,sha256={f:sha(OUT/f) for f in frozen},
    surfaces_m2_including_buried_skirts=skinArea,bed_join_samples=13*len(seams),bed_join_worst_m=round(maxerr,8),
    paired_soil_triangles=len(skins),unchanged_mesh_check=again,static_sweeps=report,rail=rail_qa,views=cams,
    limits='Static candidate only. 2D samples of D glade, ground, added terrain + obstruction tops; no player/controller, Godot, sprig sprites, runtime material, or visibility validation.'))
guard()
gdlines=['  "'+key+'": [Vector3('+', '.join(map(str,a))+'), Vector3('+', '.join(map(str,b))+'), '+str(float(f))+'],' for key,(a,b,f) in cams.items()]
readme="""EP05 · OUT-OF-TREE STUDY / 非实装
* 仅供审核。3 个同名资产必须配套，未触碰任何工程。原有洞、湾、船、修补后的碰撞三角面原样保留；未重新运行早期覆盖生成器。
* EP05 03:21 林口橙色凸面镜（静态绘制镜面，并非实时反射），03:39 起双门斜顶小库和通入短岔，05:15 林中Y岔、左转辙杆与右石壁，07:52/07:56 洞外前场左弯铁道与右双帐，11:17 洞口。03:21与03:39之间、Y岔具体通向和轨道末端方向是设计串联，非动画测量。未加鸟居。洞内特意保留原有残轨。
* walk_waypoints 代表玩家通行线，并非铁路中心线。若在地图上单独画轨迹，K0..38 后改接 forest_curve，另画 store_siding 和 siding。保留原 K38..41 通往洞口的脚程，不能将偏左的林中轨端当作洞门。
* 交接：在另一个副本重新导入，并由主作者实际启动和测试。建议 cameras 如下（已有 railcamp/railfork 就替换而非重复；新增入口请留意数字索引，亦可仅作自动拍摄机位）：
"""+'\n'.join(gdlines)+"""
* tests/verify_natural_forest.gd 步行与 --sprint 两种，洞→船舱复跑。新增支路额外走 railmirror→K0→K2→store_siding（闭门前止步）→返回；K25 下两支分别行走；K38→两帐前与左弯林地各回；比对镜面、库门、Y岔石壁、洞口与帐篷无遮挡。林口侧翼如受程序植被侵扰，可在 WalkExclusion 添加 store_siding / forest_curve 并留出帐篷和库门轮廓，别删整林。
* 旧 railcamp 机位仍在旧营地（留有火圈、木栏、灯）；若更换为新机位，保留旧营地林深绕行 glades.c。图册不得再标现存车挡。EP05 Y 岔主支仅为保持游玩联通，不代表正片选定此支。上述未实机验收，请不要报告成实走通过。
"""
with (OUT/'INTEGRATION.txt').open('x',encoding='utf8') as f:f.write(readme)
print('out-of-tree only:',OUT,'paired triangles',len(skins),'edge samples',13*len(seams),'max error',maxerr)


