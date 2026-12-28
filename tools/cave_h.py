#!/usr/bin/env python3
"""G → H cave only. Run: python -B cave_h.py /path/to/G /tmp/output
The original mesh is read only. Reuses ALL original vertex numbers, even orphans.
No source imagery, animation, imported shaders, audio or gameplay scripts.
"""
from pathlib import Path
from math import sin,cos,atan2,pi,exp,sqrt,ceil
import numpy as np, sys, json, random, hashlib
sys.dont_write_bytecode=True
G=Path(sys.argv[1]).resolve(); OUT=Path(sys.argv[2]).resolve()
assert OUT.is_relative_to('/tmp') and not OUT.is_relative_to(G)
OUT.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(G/'tools'))
from ground_sampler import GLB
from anime_mesh_lib import MeshBuilder,shade,rgb,mix_rgb
src=G/'assets/village/KamomeCove.glb'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(src)=='0d568551887b56ab569c315b7e6b4203f7497a19c94a5fc91cded627a7882b7f','Needs untouched Woodland G as input'
g=GLB(src);C='KamomeSolids-colonly';E='EarthRock';L='LampGlow';W='TimberWood';M='MetalTrim'
b=MeshBuilder(seed=50506,col_name=C);r=random.Random(64152)
Y=np.array([0.,1.,0.])
raw=g.read(E).astype(float)
old=np.empty((64,16,3)); o=1026
# Five timber frames, 24 rail strips, two regular basalt posts, old board-like bench,
# three floating bulbs and obsolete internal guards. Outside rails and sign stay.
drop={E:[],C:[(6504,11124)],W:[(14010,14370)],M:[(3168,3744)],L:[(192,720)]}
for i in range(63):
    for j in range(16):
        old[i,j]=raw[o];old[i+1,j]=raw[o+3]
        drop[E].append((o,o+4));o+=4
        if not (i<55 and 7<=j<=10):o+=4
    if 18<=i<=56 and i%3==0:
        drop[E].append((o,o+72));o+=72
assert o==9146
caps=[raw[o:o+64].reshape(16,4,3)[:,1],raw[o+64:o+128].reshape(16,4,3)[:,3]]
drop[E].extend([(o,9406),(18057,18705)])
# Only 7 outer third-strips of the old walkable floor become shallow water.
# Keep the continuous welded G centre floor and the remaining width intact.
A=39; B=46; sea=7.00
for i in range(A,B):
    start=12560+i*18+12
    assert np.max(np.abs(g.read(C)[start]-old[i,2]-.015*Y))<.0001
    drop[C].append((start,start+6))
keep={};stats={}
for name in g.meshes:
    v=g.read(name); ix=g.read(name,'indices')
    mask=np.zeros(len(v),bool)
    for a,z in drop.get(name,[]):mask[a:z]=True
    hit=mask[ix];assert (hit.any(1)==hit.all(1)).all(),name
    keep[name]=ix[~hit.any(1)]
    b.groups[name]=[v.tolist(),g.read(name,'NORMAL').tolist(),(g.read(name,'COLOR_0')[:,:3]/255.).tolist(),keep[name].ravel().tolist()]
    stats[name]=dict(original_vertices=len(v),kept=len(keep[name]),removed=len(ix)-len(keep[name]))
x=(old[:,0]+old[:,3])*.5
n=old[:,3]-x; width=np.linalg.norm(n,axis=1);n/=width[:,None]
f=np.stack([n[:,2],np.zeros(len(n)),-n[:,0]],1)
assert np.linalg.norm(x[0]-[-310.5,17.8,140.5])<.001 and np.linalg.norm(x[-1]-[-280.2,2.35,178.8])<.001
def blend(a,b,t):return a+(b-a)*t
def at(q,t):
    i=min(62,int(t));return blend(q[i],q[i+1],t-i)
def locate(t,u=0,h=0,s=0):
    return at(x,t)+at(n,t)*u+at(f,t)*s+Y*h
def yaw(t):
    a=at(f,t);return atan2(a[2],a[0])
def profile(p):
    p=np.array(p);return np.interp(np.arange(64),p[:,0],p[:,1])
def face(mat,col,p,vc=None):
    b.face(mat,col,list(map(tuple,p)),vcols=vc)
def tri(c,p,vc=None):
    face(E,c,p,vc)
def wall(a,b):
    # a,b are rock toe contacts; Godot collision normals point into cave.
    face(C,'808080',[a-Y*.17,a+Y*2.77,b+Y*2.77,b-Y*.17])
def crag(c,p,rx,ry,rz,angle,hit=False,jit=.17):
    # Closed irregular, broad fractured slabs with flattened planes, not spheres.
    k=r.randrange(6,10);phi=r.random()*pi
    tang=np.array([cos(angle),0.,sin(angle)]);normal=np.cross(tang,Y)
    base=[]
    for j in range(k):
        t=phi+2*pi*(j+r.uniform(-.17,.17))/k
        rr=r.uniform(1-jit,1+jit);base.append(rx*cos(t)*rr*tang+rz*sin(t)*rr*normal)
    sky=tang*r.uniform(-.20,.20)*rx+normal*r.uniform(-.20,.20)*rz
    tilt=r.uniform(-.16,.16)
    levels=[]
    for h,rad in [(-1,.84),(-.12,1.),(.76,.86),(1,.62)]:
        levels.append([p+v*(rad+r.uniform(-.04,.04))+sky*h+Y*(h+tilt*(v@tang)/rx+r.uniform(-.047,.047))*ry for v in base])
    for j in range(k):
        for l in range(3):
            lo,hi=levels[l:l+2]
            pts=[lo[j-1],hi[j-1],hi[j],lo[j]]
            tri(shade(c,(.63,.90,1.09)[l]*r.uniform(.78,1.14)),pts)
        if hit:wall(levels[0][j-1]+.75*ry*Y,levels[0][j]+.75*ry*Y)
    tri(shade(c,1.11),levels[-1][::-1]);tri(shade(c,.55),levels[0])
# Cross-sections follow station positions, NOT a rescaled round bore. The 114 m
# playable path compresses the story distance. Right/left undercuts are independent.
wr=profile([(0,1.68),(2,1.67),(4,1.31),(6,1.73),(9,1.32),(11,.82),(13,.99),(15,1.76),(18,2.17),(21,1.43),(23,1.56),(26,2.14),(28,1.84),(30,2.65),(32,2.79),(35,1.56),(38,2.34),(41,3.25),(45,3.81),(47,3.32),(49,2.42),(51,1.75),(53,1.83),(55,1.80),(57,1.74),(59,1.36),(60,1.48),(61,1.04),(62,1.32),(63,1.21)])
wl=profile([(0,1.63),(1,1.45),(3,1.92),(6,1.41),(8,1.73),(10,1.06),(12,.84),(13,.89),(16,1.84),(19,1.62),(22,2.07),(25,1.51),(28,2.60),(31,3.02),(33,3.04),(36,1.96),(38,1.54),(40,2.1),(43,2.28),(45,2.56),(47,2.35),(49,1.97),(51,2.04),(53,1.74),(56,1.12),(58,1.53),(60,1.62),(61,1.22),(62,1.07),(63,1.36)])
height=profile([(0,2.86),(2,3.09),(4,3.42),(6,2.72),(8,3.05),(11,2.37),(13,2.49),(16,3.89),(19,4.41),(21,3.94),(24,3.15),(27,3.71),(30,4.81),(33,4.32),(36,3.28),(38,3.01),(41,4.06),(45,4.91),(48,4.03),(50,3.58),(53,3.06),(55,2.74),(57,3.49),(59,3.05),(61,2.62),(62,3.27),(63,3.41)])
# Displace lips off the original floor margins where necessary; they tuck
# behind a solid rock skirting. No gap, even where the ledge rises high.
rings=old.copy();q=np.zeros((64,16,2)); side=np.zeros((64,2))
for i in range(64):
    R=wr[i];T=wl[i];h=height[i];w=width[i]
    # Local toe, shoulder, slab, overhang, crown, haunch. Coherent spatial
    # variations across several stations keep long strata, not tiled arches.
    P=[[ -w,0],[-w/3,0],[w/3,0],[w,0],
       [R*.96,.36],[R,1.16],[R*1.03,h*.67],[R*.80,h*.87],[R*.45,h*.95],
       [(R-T)*.18,h],[-T*.59,h*.965],[-T*.87,h*.86],[-T*1.02,h*.68],
       [-T,1.34],[-T*.93,.66],[-T*.96,.27]]
    for j in range(4,16):
        u,v=P[j]
        u+=(.132*sin(i*.72+j*1.92)+.070*cos(i*2.03-j*1.6)+r.uniform(-.068,.068))*min(R,T,1.7)/1.7
        v+=(.135*cos(i*.77+j*1.34)+.079*sin(i*2.20-j*.74)+r.uniform(-.08,.08))*(.42 if j in (4,15) else 1)
        if j==6:v=max(1.62,v)
        if j in (7,8,9,10,11):v=max(2.20,v)
        if j==12:v=max(1.68,v)
        P[j]=[u,v]
    if i==0:
        P[4:]=[[1.68,.39],[1.58,1.22],[1.48,2.07],[1.35,2.75],[.78,2.82],[.02,2.80],[-.72,2.88],[-1.21,2.82],[-1.39,2.23],[-1.52,1.38],[-1.56,.69],[-1.66,.33]]
    if i==63:
        P[4:]=[[1.21,.28],[1.12,1.02],[.99,1.95],[.78,2.62],[.50,2.99],[.11,3.31],[-.32,3.22],[-.79,2.91],[-1.,2.15],[-1.15,1.54],[-1.19,.64],[-1.33,.32]]
    q[i]=P
    for j in range(4,16):
        rings[i,j]=locate(i,*P[j])
    side[i]=[min(w,-max(q[i,12:,0])),min(w,min(q[i,4:7,0]))]
# Do not stretch an exposed floor plate under the final narrow slit.
# Anchor the foot of the rock wall to its true width. Extend it below the old
# floor, which remains hidden by the new inner rock surface.
for i in range(64):
    for j,sg,k in [(0,-1,0),(3,1,1)]:
        if side[i,k]<width[i]-.08:
            rings[i,j]=locate(i,sg*(side[i,k]+.05),0)
    if A<=i<=B:
        # One level pool, real side-wall recess. No vertical cascade invented.
        rings[i,3]=locate(i,wr[i]-.035,sea-x[i,1])
# Triangles meet edge-to-edge. Each coarse facet has an offset interior ridge;
# neighbouring facets always share the original edge to avoid silhouette cracks.
def fractured(a,b0,c,d,col,amp,ao=(1,1,1,1)):
    u=r.uniform(.31,.69); v=r.uniform(.26,.74)
    p=blend(blend(a,b0,u),blend(d,c,u),v)
    nn=np.cross(b0-a,d-a);mag=np.linalg.norm(nn)
    if mag>1.e-6:p+=nn/mag*r.uniform(-amp,amp)
    outer=[a,b0,c,d];c0=shade(col,r.uniform(.86,1.16))
    for j in range(4):
        k=(j+1)%4
        tint=r.uniform(.91,1.09)
        tri(col,[outer[j],outer[k],p],[shade(col,ao[j]*tint),shade(col,ao[k]*tint),shade(c0,tint)])
def rockcolor(i):
    if i<6:return mix_rgb('887458','685342',i/6)
    if i<28:return mix_rgb('6a5540','55473c',(i-6)/22)
    if i<37:return mix_rgb('55473c','514836',(i-28)/9)
    if i<49:return mix_rgb('635140','544838',(i-37)/12)
    if i<59:return mix_rgb('504437','695b4d',(i-49)/10)
    return mix_rgb('695b4d','9d8970',(i-59)/4)
for i in range(63):
    for j in range(16):
        j1=(j+1)%16
        a,bb,c,d=rings[i,j],rings[i,j1],rings[i+1,j1],rings[i+1,j]
        if j<=2:
            if j==2 and A<=i<B:continue
            if j==2 and i in (A-1,B):
                # These are the dry tips on either side of the side pool.
                if i==A-1:c=old[i+1,3]
                else:bb=old[i,3]
            fc=shade('80694e' if i<17 else '6b5946',r.uniform(.94,1.06))
            if i<2:fc=mix_rgb(fc,'bbab83',.4-.18*i)
            if i>59:fc=mix_rgb(fc,'ab9477',(i-59)*.17)
            ao=(.59,1.,1.,.59) if j==0 else ((1.,.59,.59,1.) if j==2 else (1.,1.,1.,1.))
            tri(fc,[a,bb,c,d],[shade(fc,u*r.uniform(.91,1.08)) for u in ao])
            continue
        col=shade(rockcolor(i),r.uniform(.85,1.16)*(.81 if 7<=j<=10 else 1))
        ao=(.43,.88,.85,.51) if j==3 else ((.82,.48,.54,.88) if j==15 else (1.,.94,1.,.88))
        fractured(a,bb,c,d,col,.085 if j in (3,4,14,15) else .145,ao)
    for k,s in ((0,-1),(1,1)):
        u,v=side[i,k],side[i+1,k]
        if k==1:
            if A<=i<=B:u=width[i]/3+.015
            if A<=i+1<=B:v=width[i+1]/3+.015
        a=locate(i,s*(u-.035));d=locate(i+1,s*(v-.035))
        if s==1:wall(a,d)
        else:wall(d,a)
# Weathered aprons on both actual portal edges. Mouth is a wind-eroded
# trapezoid, while the far end is a small, offset, high cleft.
for end,i,sg in ((0,0,-1),(1,63,1)):
    inn=rings[i];outer=caps[end];mid=blend(inn,outer,.38);top=blend(inn,outer,.71)
    for j in range(16):
        a=(.14 if j<=3 else r.uniform(.18,.58))
        if not end and j in (3,4,5):a*=.32
        mid[j]+=f[i]*sg*a+Y*r.uniform(-.075,.075)
        top[j]+=f[i]*sg*a*.79+Y*r.uniform(-.135,.125)
    for tier,(aa,bb) in enumerate(((inn,mid),(mid,top),(top,outer))):
        for j in range(16):
            k=(j+1)%16
            quad=[aa[j],bb[j],bb[k],aa[k]]
            if end:quad=quad[::-1]
            color=('998b71','c6bb9c','b2ad88')[tier] if not end else ('796a5e','a49178','aaa284')[tier]
            if j<=2:color='6d6551'
            if not end and tier==2 and j in (3,4,5,12,13,14,15):color='7e8055'
            fractured(*quad,shade(color,r.uniform(.83,1.15)),.065 if j<3 else .135)
    # No movement along the concealed old broad rim; collide the visible
    # front rock face, not the ground or the empty central opening.
    for sgn,k in ((-1,0),(1,1)):
        a=locate(i,sgn*side[i,k]);d=locate(i,sgn*(width[i]+1.4))
        if sgn*sg<0:wall(d,a)
        else:wall(a,d)
# A rock socket for the existing pushed-aside sign, not additional rails.
crag('857d5d',locate(0,-2.57,-.33,-1.00),1.30,.42,1.20,yaw(0))
for u,s,z,w,h,d,color in [
    (-3.68,-.31,1.40,1.15,2.07,1.41,'a09c7b'),
    (-2.24,-.08,1.58,.67,1.68,.62,'bcb190'),
    (-3.81,-1.09,.40,1.11,.83,1.28,'737952'),
    (-1.99,-1.53,-.085,.47,.16,.43,'8c8464'),
    (3.62,.30,1.82,.92,2.52,1.38,'929064'),
    (2.58,.17,1.62,.52,1.84,.81,'b8af8b'),
    (2.98,-.44,.17,.78,.46,.53,'8d8a65'),
    (-1.53,.23,3.45,.69,.57,1.33,'bbae88'),
    (.83,.19,3.68,.68,.74,1.49,'c2ba98')]:
    crag(color,locate(0,u,z,s),w,h,d,yaw(0))
# Close the upper seam against the existing headland. All below-ridge faces
# overlap rock, leaving the accustomed outside silhouette and tent side clear.
crag('7c8157',locate(0,-.87,5.09,1.58),2.29,1.31,4.68,yaw(0))
# Natural fractured sitting ledge, on the wall side of the original rest chamber.
# Large slab seated in a talus skirt; intentionally no furniture or new props.
for t,u,s,h,rx,ry,rz,cc in [
    (30.0,-2.55,-.18,.22,1.16,.35,.67,'584838'),
    (31.1,-2.36,.12,.14,1.29,.36,.86,'746046'),
    (32.05,-2.35,-.27,.20,1.06,.35,.84,'776146'),
    (32.86,-2.48,-.01,.24,.76,.45,.61,'61523e'),
    (31.7,-2.93,.14,.62,1.05,.74,.43,'544639')]:
    crag(cc,locate(t,u,h,s),rx,ry,rz,yaw(t))
for i in range(29,34):
    offset=(-2.,-1.72,-1.51,-1.5,-1.70,-2.)
    wall(locate(i+1,offset[i-28]),locate(i,offset[i-29]))
# Solid coping, still water and near-black undercut opposite the switch side.
# Y stays level across the pool, with no invented creek outside the portal.
def surface(i,a):
    p=blend(rings[i,2],rings[i,3],a);p[1]=sea;return p
def glint(i,a):
    k=int(i);return blend(surface(k,a),surface(k+1,a),i-k)
for i in range(A,B):
    a=rings[i,2];d=rings[i+1,2]
    bb=surface(i,0);c=surface(i+1,0)
    for j in range(3):
        sc=j/3;se=(j+1)/3
        v=blend(a,d,sc);u=blend(a,d,se)
        w=blend(bb,c,sc);z=blend(bb,c,se)
        color=r.choice(['514637','443b31','5b4938','695643'])
        fractured(v,w-Y*.055,z-Y*.055,u,color,.042,(.88,.43,.41,.89))
    for j in range(6):
        s=j/6;t=(j+1)/6;col=shade('344245',(.54,.81,.93,1.,.88,.61)[j])
        tri(col,[surface(i,s),surface(i,t),surface(i+1,t),surface(i+1,s)])
    # Submerged dark toes / mineral bands de-emphasize the water's straight edge.
    for j in range(2):
        t=i+r.uniform(.1,.85);a=r.uniform(.87,.98)
        crag('39403a',glint(t,a)-.074*Y,r.uniform(.29,.74),r.uniform(.08,.41),r.uniform(.16,.45),yaw(t))
for i in (A,B):
    # The far wall rises to seal both ends of the recess; submerged rock piles
    # cover transitions from the dry floor band just outside.
    a=rings[i,2]; c=surface(i,0);d=rings[i,3];z=old[i,3];above=rings[i,4]
    tri('463d32',[a,c,d,z]);tri('493e34',[z,d,above])
    crag('4c4235',surface(i,.70)+Y*(x[i,1]-sea)*.41,.69,max(.39,(x[i,1]-sea)*.76),.83,yaw(i))
for t,u,a,h,d in [(40.4,.58,.42,.20,.24),(42.9,.79,.56,.22,.37),(44.6,.61,.38,.21,.29),(44.84,.46,.22,.11,.14)]:
    crag('4e483b',glint(t,u)-.044*Y,a,h,d,yaw(t))
# EP06 return, after power is on. Utility lamps anchored on the rock; neither
# repeated wooden portal frames nor ornamental lightballs are left in the cave.
def anchor(i,h):
    sideq=q[i,11:16][::-1]
    u=np.interp(h,sideq[:,1],sideq[:,0])
    return locate(i,u,h)
def box(key,color,p,whd,t):
    b.box(key,color,tuple(p),whd,yaw=yaw(t),bot_ao=.77)
for i in (38,40,42,44,46):
    h=2.46+.035*sin(i);a=anchor(i,h);z=a+n[i]*.215
    b.beam(M,'4a453e',tuple(a-n[i]*.16),tuple(z),.092,.13)
    box(M,'51473b',z,(.48,.324,.11),i)
    box(L,'ffe0a3',z+n[i]*.071,(.382,.225,.039),i)
    box(M,'463d35',z+Y*.165,(.53,.044,.165),i)
    if i==42:
        a0=anchor(i,1.03)+n[i]*.098
        b.beam(M,'474541',tuple(a0-n[i]*.22),tuple(a0),.20,.16)
        box(M,'6e6c64',a0,(.345,.385,.16),i)
        box(M,'2a2d29',a0+n[i]*.092,(.133,.202,.05),i)
        box(M,'867560',a0+n[i]*.135+Y*.044,(.08,.08,.089),i)
        prev=a0+Y*.16
        for hh in [1.43,1.78,2.13,2.48]:
            nxt=anchor(i,hh)+n[i]*.041
            b.tube(M,'544f41',tuple(prev),tuple(nxt),.022,sides=6);prev=nxt
    if i>B or i<A:continue
    for j in range(37):
        u=r.uniform(.08,.87); t=max(A+.015,min(B-.015,i+r.uniform(-.10,.10)*(1.+u)))
        p=glint(t,u)+Y*r.uniform(.006,.011)
        ra=r.uniform(.028,.183);rb=r.uniform(.007,.022)
        hue=mix_rgb('324243','af9267',r.uniform(.23,.67)*(1.-u*.49))
        tri(hue,[p-ra*n[i],p-rb*f[i],p+ra*n[i],p+rb*f[i]])
for i in range(37,47):
    for h in [2.36]:
        a=anchor(i,h)+n[i]*.055;d=anchor(i+1,h)+n[i+1]*.055
        mid=(a+d)*.5-Y*.042
        for p,t in [(a,mid),(mid,d)]:b.tube(M,'544a3d',tuple(p),tuple(t),.018,sides=6)
# Patchy, partly buried slabs pick up light along the toe of rising walls.
# Keep them away from the centre (and the outside approach).
for i in range(1,63):
    for k,sg in [(0,-1),(1,1)]:
        if (sg>0 and A-1<=i<=B+1) or (sg<0 and 29<i<34):continue
        if side[i,k]<1.12 or r.random()>.53:continue
        u=side[i,k]-.065;z=r.uniform(.055,.245);l=r.uniform(.21,.63);w=r.uniform(.095,.27)
        crag(shade(rockcolor(i),r.uniform(.84,1.05)),locate(i,sg*u,z*.18,r.uniform(-.36,.36)),l,z,w,yaw(i))
        for j in range(r.randrange(1,5)):
            t=r.uniform(.027,.101)
            crag(shade(rockcolor(i),r.uniform(.77,1.28)),locate(i,sg*(u-r.uniform(.06,.33)),0,r.uniform(-.63,.63)),t,t*.53,t*.69,yaw(i))
# Save only after re-reading; never compact existing vertices (the other worker
# addresses K0–K37 using indices into the ORIGINAL attribute streams).
dest=OUT/'KamomeCove.glb';temp=OUT/'working.glb'
b.export(temp);g2=GLB(temp)
assert list(g.meshes)==list(g2.meshes)
for name in g.meshes:
    for att in ['POSITION','NORMAL','COLOR_0']:
        a=g.read(name,att);v=g2.read(name,att)
        assert np.array_equal(v[:len(a)],a) and np.isfinite(v).all(),(name,att)
    ix=g2.read(name,'indices');orig=len(keep[name]);assert np.array_equal(ix[:orig],keep[name])
    assert not len(ix[orig:]) or ix[orig:].min()>=len(g.read(name)),name
    stats[name].update(added_triangles=len(ix)-orig,added_vertices=len(v)-len(a))
    assert np.max(ix)<len(v)
temp.replace(dest)
view=[]
for label,ti,tf,off,pitch in [('portal',0,2,0,1.54),('pinch',8,12,0,1.42),('unfold',13,17,0,1.65),('ledge',29,31,-2.05,1.),('lights',39,44,-.9,1.17),('bank',42,44,1.86,.24),('late-bend',56,59,0,1.33),('exit',60,63,0,1.7),('cleft',62,63,0,1.42)]:
    view.append(dict(key=label,feet=np.round(x[ti]+.02*Y,4).tolist(),aim=np.round(locate(tf,off,pitch),4).tolist()))
report=dict(source=H(src),sha256=H(dest),unchanged_vertex_prefix=True,groups=stats,stations=64,basin=[A,B,sea],views=view)
(OUT/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(dest,report['sha256']);print(stats)
