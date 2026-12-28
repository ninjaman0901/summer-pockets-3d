#!/usr/bin/env python3
"""Load G-based cave candidate, append a bedrock headland around existing cave.
Use python -B coast_h.py /path/to/G /tmp/cave_output /tmp/combined_output
Positions, normal/color and face indices of the input remain an exact prefix.
"""
from pathlib import Path
import sys,numpy as np,random,hashlib,json
from math import sin,cos,pi,exp,sqrt,atan2
sys.dont_write_bytecode=True
G=Path(sys.argv[1]).resolve();D=Path(sys.argv[2]).resolve();O=Path(sys.argv[3]).resolve()
assert O.is_relative_to('/tmp') and O!=D and not O.is_relative_to(G)
O.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(G/'tools'))
from ground_sampler import GLB,GroundSampler
from anime_mesh_lib import MeshBuilder,mix_rgb,shade,rgb
Y=np.array([0.,1.,0.]);E='EarthRock';C='KamomeSolids-colonly';V='GrassTerrain'
M=MeshBuilder(seed=8158,col_name=C);r=random.Random(5714)
src=D/'KamomeCove.glb';g=GLB(src);S=GroundSampler(G)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
audit=json.load(open(D/'audit.json'));assert audit['sha256']==sha(src)
for name in g.meshes:
    M.groups[name]=[g.read(name).tolist(),g.read(name,'NORMAL').tolist(),(g.read(name,'COLOR_0')[:,:3]/255.).tolist(),g.read(name,'indices').ravel().tolist()]
p=g.read(E).astype(float)
near=p[9146:9210].reshape(16,4,3)[:,1]
far=p[9210:9274].reshape(16,4,3)[:,3]
assert np.linalg.norm(near[0]-[-307.35,16.45,142.59])<.025 and np.linalg.norm(far[0]-[-276.16,1,181.6])<.025
# Explicit stations around both apertures are pinned to the unaltered outer
# collars. Irregular seaward coves keep the bay, hull, gangplank and arch open.
XS=np.array([-337.,-334.8,-332.25,-329.1,-326.9,-324.3,-321.6,-319.8,-317.1,
             -315.35,-313.14,-310.5,-307.95,-305.63,
             -302.87,-300.4,-298.15,-295.53,-293.41,-290.58,-288.39,
             -286.6,-283.62,-280.2,-277.1,-273.84,
             -271.51,-269.82,-267.21,-264.9,-262.34,-260.20,-257.4,-255.3,-253.5,-251.1,-249.])
near_indices=(9,13);far_indices=(21,25)
def blend(a,b,t):return a+(b-a)*t
def sf(x):
    x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def ramp(x,a,b):return sf((x-a)/(b-a))
def key(x,P):
    q=np.array(P);return float(np.interp(x,q[:,0],q[:,1]))
def north(x):
    a=key(x,[(-337,146),(-332,142),(-326.9,139.6),(-322,138.8),(-318,138.6),(-315.35,137.28),(-305.63,143.74),(-301,141.16),(-297,138.8),(-288,138.35),(-282,138.4),(-274,138.15),(-269,138.9),(-264,140.6),(-257,142.3),(-252,146.3),(-249,151.2)])
    return a+.47*sin((x+279)*.67)*ramp(abs(x+310.5),4.65,8.)+ramp(x,-281.,-269.)*key(x,[(-281,0),(-269,6.87),(-263,6.46),(-260,5.95),(-255,7.52),(-252,6.35),(-249,1.72)])
def south(x):
    a=key(x,[(-337,165.1),(-334,170.6),(-331,174.9),(-325,177.2),(-320,180.7),(-316,183.),(-312,184.6),(-307,184.1),(-303,182.3),(-299,179.5),(-295,179.3),(-290,176.0),(-286.6,174.35),(-273.84,183.2),(-271,182.6),(-266,181.1),(-263,182.25),(-258,181.31),(-254,178.1),(-249,171.3)])
    return a+.57*cos(x*.68)*ramp(abs(x+280.2),6.24,9.)
def ridge(x,t):
    return (26.7+1.16*sin(x*.18+1.21*t)+.84*cos(x*.42-1.45*t)+.62*sin(x*.73+t)
            +1.45*exp(-((x+317)/10)**2)-2.1*ramp(x,-264,-252))
# A single north-to-south rock section with the middle left as a free cave
# void. The north seam is embedded in measured IslandGround, not a guessed
# sea-parallel wall. South toes end below sea; no support geometry on the pier.
def strip(i):
    x=XS[i];zn=north(x);zs=south(x);span=zs-zn
    # Real terrain contact; the first point is below current local grade.
    h=float(S.old(x,zn-2.1));h=max(.35,h if np.isfinite(h) else .35)
    dn=ramp(abs(x+310.5),4.65,9.1);ds=ramp(abs(x+280.2),6.2,9.3)
    dz=1.15*sin(.38*x-.72)+.55*cos(.89*x+.47)
    crest=ridge(x,0)
    # y0..8 north, #4..8 portal; #9..16 rolling green shoulder;
    # #17..24 sea face, #19..23 far cleft, #24 submerged foot.
    rows=[
        (-1.92,zn-2.1), (3.30,zn-1.91), (7.38,zn-1.72),(11.24,zn-1.29),
        (15.07,zn-.53),(17.73,zn-.42),(20.51,zn-.27),(22.94,zn-.18),(24.86,zn+.53),
        (max(25.2,crest-.50),zn+.118*span),(crest+.37,zn+.217*span),
        (ridge(x,.25)+.63,zn+.329*span),(ridge(x,.5)+.79,zn+.47*span),
        (ridge(x,.78)+.72,zn+.602*span),(ridge(x,1.)+.13,zn+.708*span),
        (ridge(x,1.17)-.84,zn+.794*span),(ridge(x,1.32)-2.52,zn+.873*span),
        (19.57,zs-2.95),(15.66,zs-1.63),
        (11.76,zs-.23),(8.79,zs+.08),(6.44,zs+.20),(3.41,zs+.39),
        (.15,zs+.68),(-2.35,zs+1.55)]
    out=[]
    for j,(y,z) in enumerate(rows):
        top=sf((j-6)/4)*sf((19-j)/4);sea=sf((j-14)/5)
        # Column-to-column fractures and overhangs, correlated through strata.
        k=dn if j<10 else (ds if j>=17 else 1.)
        sgn=(-1 if x<-300 else 1);outer=max(ramp(-x,322,337),ramp(x,-263,-249))
        shift=(sin(x*.31+j*.42)*.47+cos(.92*x-j*.19)*.24+r.uniform(-.16,.16))*k
        shift-=sgn*outer*(1.85*top+1.2*sf(y/15))
        z+=k*(dz*(.39+.33*sea)+.36*sin(j*.92+x*.42)+r.uniform(-.26,.26))
        if 9<=j<=16:z+=r.uniform(-.44,.44)
        if j<7 and dn>.01:
            # A sloping foot emerging through the island, not a vertical plane
            # or a deck floating over its former seawall.
            z+=dn*(1.86*sf((y-4.)/11.)-.42)
        if 17<=j<=23:
            z+=ds*(.71*cos((x+2.14)*.84+j*.21)+.38*sin(x*.61-j*1.13))
        y+=k*(r.uniform(-.27,.27)+.39*sin(x*.45+j*.64)+.23*cos(x*.80-j*.13))
        if j==0:y=min(y,h-1.38)
        if j==24:y=min(y,-2.1)
        if j>=7 and j<=17:
            # Irregular tapered ends where the headland rejoins the old island.
            y-=(4.6*outer*outer)*min(1.,(j-6)/2.,(18-j)/2.)
        if j>=9 and j<=16:y+=.42*sin(j*1.2+x*.22)*dn
        out.append(np.array([x+shift,y,z]))
    return np.array(out)
Q=np.array([strip(i) for i in range(len(XS))])
# At the inland edge use the measured grade to taper the new shoulder into
# the hillside. The portal reaches the ground exactly through its own apron.
for i,x in enumerate(XS):
    dn=ramp(abs(x+310.5),4.65,9.)
    for j in range(1,8):
        u=sf((j-1)/7); q=Q[i,j]
        q[2]-=dn*(1.55*sin(pi*u)+1.35*(1.-u))
        if j in (6,7):q[2]+=dn*(.68 if j==6 else .73)
def face(k,col,v,vc=None):
    M.face(k,col,list(map(tuple,v)),vcols=vc)
def tint(c,a=1.):return shade(c,a*r.uniform(.94,1.06))
def stone(x,j):
    if j<8:
        color=mix_rgb('6f7652','9e9671',.48+.36*cos(.37*x+j*.93))
        if j<=3:color=mix_rgb(color,'5c6646',.68)
    elif j<16:
        color=mix_rgb('627340','808351',.52+.32*sin(.52*x+j))
    elif j==16: color='92905e'
    elif j<20:
        color=mix_rgb('b1aa7f','c6b99b',.5+.43*sin(x*.37+j*.79))
    elif j<22:
        color=mix_rgb('b6a88c','8c8878',.6+.32*cos(x*.72-j*.39))
    elif j<=22:color='858071'
    elif j<=23:color='5c6154'
    else: color='485551'
    return tint(color)
def patch(Q0,cols,mat=E,rel=.23,hit=True):
    a,b,c,d=Q0
    # Offset internal ridge; neighbouring cells share their full outer edges.
    u=r.uniform(.25,.72);v=r.uniform(.29,.68)
    p=blend(blend(a,b,u),blend(d,c,u),v)
    no=np.cross(b-a,d-a);mm=np.linalg.norm(no)
    if mm>1.e-8:p+=no/mm*r.uniform(-rel,rel)
    for j in range(4):
        k=(j+1)%4;s=r.uniform(.94,1.065)
        avg=mix_rgb(cols[j],cols[k],.5)
        vtx=[Q0[j],Q0[k],p]
        face(mat,avg,vtx,[shade(cols[j],s),shade(cols[k],s),tint(avg,s)])
        if hit:face(C,'808080',vtx)
num=len(XS);colors=[[stone(XS[i],j) for j in range(25)] for i in range(num)]
for i in range(num-1):
    for j in range(24):
        if 9<=i<13 and 4<=j<8:continue
        if 21<=i<25 and 19<=j<23:continue
        # For increasing world x: (up the north wall or down the sea wall)
        # cross east yields negative Z / positive Z; top normals stay upward.
        ids=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
        pts=[Q[u,k] for u,k in ids]
        cols=[colors[u][k] for u,k in ids]
        patch(pts,cols,V if 9<=j<=14 else E,.26 if j<15 else .38)
# Loops are sewn to the original caps, not drawn over the cave opening.
for portal,inner,i0,j0,step in [(True,near,9,4,1),(False,far,21,23,-1)]:
    uv=[(3,0),(2,0),(1,0),(0,0),(0,1),(0,2),(0,3),(0,4),(1,4),(2,4),(3,4),(4,4),(4,3),(4,2),(4,1),(4,0)]
    ids=[(i0+i,j0+j*step) for i,j in uv]
    for i in range(16):
        k=(i+1)%16;cu,cv=ids[i];du,dv=ids[k]
        quad=[inner[i],Q[cu,cv],Q[du,dv],inner[k]]
        cc=shade('a59a76' if portal else 'ad9e7f',r.uniform(.81,1.075))
        cols=[cc,colors[cu][cv],colors[du][dv],cc]
        if not portal:quad=quad[::-1];cols=cols[::-1]
        patch(quad,cols,E,.14)
# The east/west returns turn into sloped flanks, never a flat end cap.
# They run below water then sink into the old island at both lateral ends.
for i,sg in ((0,-1),(num-1,1)):
    q=Q[i];middle=q.copy();toe=q.copy()
    for j,p0 in enumerate(q):
        t=j/24
        xx,yy,zz=p0
        run=sf(yy/15.)*(4.2+1.35*cos(t*8.31))
        middle[j]=[xx+sg*(run*.52+.14*sin(j*.85)),yy*.59-.85+.37*cos(j*1.16),zz+.55*sin(j*.76)]
        toe[j]=[xx+sg*(run+1.9+.64*cos(j*1.53)),-2.15+.21*sin(j*.8),zz+1.15*sin(j*.63)]
    for j in range(24):
        for a,z,band in [(q,middle,0),(middle,toe,1)]:
            quad=[a[j],a[j+1],z[j+1],z[j]]
            if sg<0:quad=quad[::-1]
            hue=tint('8a886b' if j<13 else 'aaa186',1.-.16*band)
            patch(quad,[hue]*4,E,.34)
# Root protruding remnants of the twelve preserved caps. These are not
# independent scenery rocks. Exact bottom edges now turn down and back into
# the connected shoulder, giving the old high facets real lower strata.
for i in range(12):
    base=p[9406+i*192:9406+(i+1)*192].reshape(4,12,4,3)[0,:,1]
    if i<4:
        spans=range(12)
        lower=base.copy()
        for j,v in enumerate(base):
            h=S.old(v[0],v[2])
            lower[j,1]=min(h-1.35,v[1]-1.7)
            lower[j,2]+=.32
    elif i in (4,8,9,11):
        spans={4:range(7,12),7:range(6,12),8:range(0,5),9:range(1,4),10:range(6,12),11:range(1,6)}[i]
        lower=base.copy()
        for j,v in enumerate(base):
            if i in (4,7,10):
                lower[j,2]=max(north(v[0])+2.6,v[2]+1.)
                lower[j,1]=v[1]-(.63 if i==4 else 1.53)
            else:
                lower[j,2]=min(south(v[0])-2.59,v[2]-.91)
                lower[j,1]=v[1]-(1.74 if i!=8 else 2.22)
    else:continue
    for j in spans:
        k=(j+1)%12
        # Reverse of the original open cliff's bottom edge. Its upper neighbour
        # points outward. These skirts are inside the solid shoulder, not paths.
        upper=tint('697949' if i<=7 else 'ab9e7e');bottom=tint('676e4c' if i<=7 else '8d826d')
        patch([base[j],base[k],lower[k],lower[j]],[upper,upper,bottom,bottom],E,.17,False)
# Break up the uniform halo around the former annulus with angular, continuous
# weathered banks. Stone follows the cleft; no new props or hanging pieces.
CEN=np.array([-280.2,2.35,178.8]); side=np.array([-.8223,0.,-.5691]);fwd=np.array([-.5691,0.,.8223])
def atout(u,h,s):return CEN+side*u+Y*h+fwd*s
def bed(paths,pigment):
    # Rows: height, left/right limits along the tilted face, seaward projection.
    sheet=[]
    for h,u,v,s in paths:
        sheet.append([atout(u,h,.105),atout(blend(u,v,.14),h-.08,s*.91),
                      atout(blend(u,v,.65),h+.08,s),atout(v,h+.049,.089)])
    for j in range(len(sheet)-1):
        for k in range(3):
            a=sheet[j];b=sheet[j+1];co=tint(pigment,.83+.19*j/(len(sheet)-1))
            quad=[a[k],b[k],b[k+1],a[k+1]]
            patch(quad,[co,co,tint(co),tint(co)],E,.057,False)
    for row in [sheet[0],sheet[-1]]:
        face(E,shade(pigment,.74),row)
bed([(-.34,1.57,4.76,.70),(.63,1.45,4.59,1.03),(1.36,1.34,4.44,.93),
     (2.54,1.19,4.45,.72),(3.36,1.55,4.29,.91),(5.29,2.61,5.16,.64),
     (6.75,3.11,5.63,-.03)],'b7a387')
bed([(-.41,-5.03,-2.38,.69),(.87,-5.31,-2.09,.82),(2.08,-4.45,-1.28,.68),
     (2.65,-4.04,-1.14,.77),(3.54,-4.24,-1.35,.67),(4.67,-4.63,-1.95,.94),
     (6.35,-5.1,-3.37,.01)],'af9e83')
bed([(3.22,-1.71,-.39,.42),(3.93,-2.63,1.84,.83),(5.32,-3.57,3.09,.62),
     (6.78,-3.17,3.57,.48),(8.06,-1.36,3.28,.11)],'b19e7f')
# Save as a verified, reusable append-only stage before the exterior fork edit.
dest=O/'KamomeCove.glb';tmp=O/'pending.glb';M.export(tmp);g2=GLB(tmp)
for k in g.meshes:
    for field in ['POSITION','NORMAL','COLOR_0','indices']:
        v=g.read(k,field);v2=g2.read(k,field)
        assert np.isfinite(v2).all() and np.array_equal(v,v2[:len(v)]),(k,field)
    n=len(g.read(k));last=len(g.read(k,'indices'))
    ix=g2.read(k,'indices')[last:]
    if len(ix):assert ix.min()>=n
    a=audit['groups'][k];a['precoast_triangles']=last;a['coast_triangles']=len(ix)
    a['added_triangles']+=len(ix);a['added_vertices']+=len(g2.read(k))-n
tmp.replace(dest)
audit['cave_input_sha256']=sha(src);audit['sha256']=sha(dest);audit['coast_bounds']=[np.round(Q.min((0,1)),3).tolist(),np.round(Q.max((0,1)),3).tolist()]
(O/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print(dest,audit['sha256'],audit['coast_bounds'])
