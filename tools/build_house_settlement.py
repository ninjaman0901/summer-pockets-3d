"""Replace exposed threshold end-caps with slope-fitted entrance flights.
Keeps roofs, frontage, public roads, wall and school route independent.
Run from a fresh CampusRebuild copy: python tools/build_house_settlement.py /path/to/CampusRebuild
"""
import sys,ast,json
from math import sin,cos,pi,radians,hypot,ceil,atan2
from pathlib import Path
import numpy as np
from seawall_surface import Field,local,inverse,get
from detail_io import Mesh
import build_lane_upper as k
from build_lane_upper import box,face,beam,tube,shade
BASE=Path(sys.argv[1])/'assets/village'
OUT=Path('assets/village')
S='HamStones'
CASES=[
 ('SchoolApproach','build_school_approach','homes','school_grade','homes','HillsideLimits-colonly'),
 ('LaneHamlet','build_lane_hamlet','layouts','lane_hamlet','buildings','HamBounds-colonly'),
 ('LowerPoolLane','build_campus_singlegrade','lots','lower_lane','plot_details','HillsideLimits-colonly')]
def positions(src,key):
    for t in ast.parse(Path('tools/'+src+'.py').read_text()).body:
        if not isinstance(t,(ast.Assign,ast.AugAssign)):continue
        v=t.target if isinstance(t,ast.AugAssign) else t.targets[0]
        if isinstance(v,ast.Name) and v.id==key:yield from ast.literal_eval(t.value)
class House:
    def __init__(self,j,info,lot,project):
        x,z,w,d,deg,levels,hip,v=lot; px,pz,_,_,y=info['pad']
        assert abs(x-px)<.001 and abs(z-pz)<.001
        self.name=project
        self.j=j;self.id=project[:2]+str(j).zfill(2)
        self.o=np.array([x,y,z])
        self.w=w;self.d=d;self.yaw=radians(deg);self.A=w/2;self.B=d/2
        ca,sa=cos(self.yaw),sin(self.yaw)
        self.rot=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]])
        nc=max(2,round(w/2.27))
        self.delta=(v%nc+.5)*w/nc-self.A
        self.width=w/nc*.72
        self.H=0
    def position(self,u,b,h=0):
        return np.stack(np.broadcast_arrays(u,h,b),axis=-1)@self.rot+self.o
    def absolute(self,p):
        return local(p) if self.name=='LowerPoolLane' else p
    def world(self,u,b,h=0):
        return self.absolute(self.position(u,b,h))
    def foot(self,u,b):
        return field(self.world(u,b))-self.absolute(self.o)[1]
    def door(self,u=0,b=0,h=0):
        return self.position(u+self.delta,b+self.B,h)
    def profile(self,u=0,b=0):
        return self.foot(u+self.delta,b+self.B)
    def bounds(self,w,d,u,b):
        w=w*.5;d=d*.5
        s=np.linspace(-1,1,max(21,ceil(max(w,d)*40))); a=np.ones_like(s)
        return self.foot(np.concatenate([s,s,a,-a])*w+u,np.concatenate([a,-a,s,s])*d+b)
    def select(self,mesh,g):
        tri=(mesh.triangles(g)-self.o)@self.rot.T
        x,y,z=tri.transpose(2,0,1)
        tx=x-self.delta; tz=z-self.B
        def cub(u0,u1,v0,v1):
            a=(np.minimum(abs(tx-u0),abs(tx-u1))<.0002)
            b=(np.minimum(abs(tz-v0),abs(tz-v1))<.0002)
            return (a&b).all(1)
        def centered(u,b,w,d):
            return cub(u-w*.5,u+w*.5,b-d*.5,b+d*.5)
        mask=centered(0,.365,self.width+.37,.532)
        assert mask.sum()==(12 if g==S else 0),(self.id,g,'apron',mask.sum())
        self.n_old=0
        self.old_last=.2015
        for i in range(1,7):
            h=.137-.165*i
            bits=centered(0,.493+.248*i,self.width+.244,.258)
            assert bits.sum() in (0,12), (self.id,g,i,bits.sum())
            if bits.any():
                mask=mask|bits
                self.n_old=i;self.old_last=h
        trunk=centered(-self.delta,-self.B,self.w+.92,self.d+.88)
        assert trunk.sum()==12,(self.id,g,'foundation',trunk.sum())
        self.o[1]+=float(y[trunk].max())
        self.old_bottom=float(y[trunk].min()-y[trunk].max())
        self.old_gap=self.old_last-float(self.profile(0,.622+.248*self.n_old))
        return mask,trunk
    def survey(self,mesh):
        mask,trunk=self.select(mesh,S)
        y0=self.bounds(self.w+.92,self.d+.88,0,0)
        profile=self.profile(0,np.array([.52,1.05,1.55,2.05,2.55,3.05,3.65,4.15]))
        print(self.id,'%8.2f %8.2f %6.2f'%(self.o[0],self.o[2],self.o[1]),'base %5.2f reserve %5.2f'%(-y0.min(),y0.min()-self.old_bottom),'steps %d final %5.2f'%(self.n_old,self.old_gap),' '.join('%5.2f'%v for v in -profile))
def assemblies():
    for project,src,key,record,lotid,g in CASES:
        orig=get(BASE,record)[lotid];lots=list(positions(src,key));assert len(lots)==len(orig)
        mesh=Mesh(BASE/(project+'.glb'))
        yield project,g,mesh,[House(j,q,p,project) for j,(q,p) in enumerate(zip(orig,lots))]
field=Field(BASE)
if '--survey' in sys.argv:
    for project,g,mesh,houses in assemblies():
        for h in houses:h.survey(mesh)
    sys.exit(0)

# The long flights turn WITH the contour instead of walking a wall uphill.
# Sign: ascend/descend to the right or left looking out of the door.
SIDE={'Sc00':1,'Sc02':1,'Sc15':-1,'Sc22':-1,'Sc23':-1,'Sc25':1,'Sc26':1,'Sc28':-1,'Sc29':1,
      'La16':1,'La17':-1,'La20':-1}
T=.2045
report=[]
def keyed(p):return np.round(p,4).tolist()
def masonry(h):
    # Laid cross-joints on existing blank piers. End the blocks *inside* soil.
    # Back walls at entrances to the lower terrace can have strong relief.
    for axis in (0,1):
        for side in (-1,1):
            half=(h.A+.46,h.B+.44)[axis]
            fixed=(h.B+.44,h.A+.46)[axis]*side
            def uv(d,f=0):
                return (d,fixed+side*f) if axis==0 else (fixed+side*f,d)
            d=np.linspace(-half,half,30)
            a=h.foot(*uv(d))
            exposed=-np.min(a)
            if exposed<1.08:continue
            count=ceil(half*2/.897)
            w=(half*2)/count
            for j in range(ceil(exposed/.36)):
                hi=-.155 if not j else -j*.36-.013
                lo=-(j+1)*.36+.013
                rng=np.arange(1,count+1)*w-half-(j%2)*.433*w
                for i,u in enumerate(rng):
                    if u>half-.052:continue
                    if np.interp(u,d,a)>hi:continue
                    center=h.position(*uv(u,.004),(hi+lo)*.5)
                    size=(.013,hi-lo,.0085) if not axis else (.0085,hi-lo,.013)
                    box(S,'686462',center,size,h.yaw)
            # Drainage apertures and intermittent vents. Stay out of the apron.
            for i,t in enumerate((-half+.29,half-.29)):
                g=np.interp(t,d,a)
                if g>-.83:continue
                if not axis and side>0 and abs(t-h.delta)<1.45:continue
                u,b=uv(t,.011)
                for h0 in (-.556,-1.267,-2.393,-3.443,-4.57,-6.04,-7.56):
                    if g+.154>h0:break
                    tube(S,'595552',h.position(u,b,h0),h.position(*uv(t,.029),h0),.0605,9)
                    tube(S,'353330',h.position(*uv(t,.029),h0),h.position(*uv(t,.034),h0),.0395,9)

class Porch:
    def __init__(self,h,collision):
        self.h=h;self.col=collision
        self.note=dict(id=h.id,anchor=keyed(h.absolute(h.o)),before=round(h.old_gap,4),
            old_treads=h.n_old,embed=round(-h.old_bottom+np.min(h.bounds(h.w+.92,h.d+.88,0,0)),4),
            replaced=False,runs=[],walk=[],min_toe=10.)
        report.append(self.note)
    def rect(self,u0,u1,b0,b1,lo,hi,c,vis=True,coll=False):
        h=self.h
        p=h.door((u0+u1)*.5,(b0+b1)*.5,(hi+lo)*.5)
        size=u1-u0,hi-lo,b1-b0
        assert min(size)>0
        if vis:box(S,c,p,size,h.yaw)
        if coll:box(self.col,'585858',p,size,h.yaw)
    def pad(self,u0,u1,b0,b1,y):
        h=self.h
        low=min(y-.21,h.bounds(u1-u0,b1-b0,h.delta+(u1+u0)*.5,h.B+(b1+b0)*.5).min()-.24)
        self.rect(u0+.022,u1-.022,b0+.021,b1-.021,low,y-.064,'888379',True,False)
        self.rect(u0,u1,b0,b1,y-.065,y,'aaa59a')
        self.rect(u0,u1,b0,b1,low,y,None,False,True)
        for i in range(1,ceil((y-low)/.39)):
            v=y-.29-(i-1)*.39
            self.rect(u0+.0155,u1-.0155,b0+.014,b1-.014,v-.011,v,'74706a')
    def fence(self,a,b,stop=True):
        # Real posts with a pipe handrail; the solid proxy is inset.
        h=self.h
        a=np.array(a,float);b=np.array(b,float)
        d=np.linalg.norm((b-a)[:2])
        if d<.16:return
        n=max(1,ceil(d/1.26))
        def pt(p,dh):return tuple(h.door(p[0],p[1],p[2]+dh))
        for t in np.linspace(0,1,n+1):
            p=a+(b-a)*t
            tube(S,'494a48',pt(p,-.135),pt(p,.852),.028,7)
            tube(S,'70695f',pt(p,.025),pt(p,.095),.052,8)
            tube(S,'b0a696',pt(p,.845),pt(p,.889),.032,7)
        tube(S,'6f6b61',pt(a,.860),pt(b,.860),.033,8)
        tube(S,'817e73',pt(a,.475),pt(b,.475),.016,7)
        if stop:
            pts=[pt(a,-.05),pt(b,-.05),pt(b,.83),pt(a,.83)]
            face(self.col,'585858',pts);face(self.col,'585858',pts[::-1])
    def sample(self,u,b,y):
        self.note['walk'].append(keyed(self.h.absolute(self.h.door(u,b,y))))
    def flight(self,U,B,du,db,w,top,length,n,end,last=True,rails=True):
        h=self.h
        tu=-db;tb=du
        run=length/n
        def pt(d,v,y):
            return tuple(h.door(U+du*d+tu*v,B+db*d+tb*v,y))
        def surf(d,v):return h.profile(U+du*d+tu*v,B+db*d+tb*v)
        def h_at(d,v):
            # At contour entrances, cant the run by up to 1:5 as it settles.
            # The last stone is custom-cut to the soil and backed, not paper thin.
            a=d/length
            base=top*(1-a)+end*a
            if last and a>.38:
                base+=np.clip((surf(length,v)-end)*((a-.38)/.62)**2,-.316*a,.316*a)
            return float(base)
        self.note['runs'].append([n,round(top-end,4),round(run,4)])
        for j in range(n):
            d0=j*run;d1=(j+1)*run;dd=.5*(d0+d1)
            u,z=U+du*dd,B+db*dd
            w0,d=(w,run) if db else (run,w)
            low=min(h.bounds(w0,d,h.delta+u,h.B+z).min()-.205, min(h_at(d1,jj) for jj in (-w*.5,0,w*.5))-.19)
            v=[-w*.5,0,w*.5]
            def slab(p,q,a,b,dh=0,alt=None):
                def point(s,t):return pt(s,t,h_at(dd if alt is None else s,t)+dh)
                return [point(p,a),point(p,b),point(q,b),point(q,a)]
            def skin(color,pts):
                # Above: reverse the usual clockwise XZ quad for right-handed GLB.
                e=np.array(pts)
                if np.cross(e[1]-e[0],e[2]-e[0])[1]<0:pts=pts[::-1]
                face(S,color,pts)
            for a,b in zip(v,v[1:]):
                cap=slab(d0,d1,a,b)
                skin(shade('aca79c',1.+.037*sin(2*j)),cap)
                proxy=slab(d0,d1,a,b,0,True)
                face(self.col,'585858',proxy)
                for n0,n1 in ((0,1),(2,3),(1,2),(3,0)):
                    if n0==1 and b==0 or n0==3 and a==0:continue
                    # Only draw the exposed riser; no coincident back on
                    # the next step and no buried platform face fighting it.
                    if n0==0:
                        if j:continue
                        else:continue
                    x,z=cap[n0],cap[n1]
                    def lower(p):return p[0],float(low),p[2]
                    def trim(p):return p[0],p[1]-.054,p[2]
                    face(S,'aaa499',[x,trim(x),trim(z),z])
                    face(S,'87837b' if n0!=2 else '999488',[trim(x),lower(x),lower(z),trim(z)])
                    if n0!=2:
                        x,z=proxy[n0],proxy[n1]
                        face(self.col,'585858',[x,lower(x),lower(z),z])
        # Sample the canted last tread along the entire width including corners.
        if last:
            toe=max(abs(h_at(length,t)-surf(length,t)) for t in np.linspace(-w/2,w/2,13))
            self.note['toe']=round(toe,4)
            self.note['min_toe']=round(float(surf(length,0)-end),4)
        if rails and length>.66:
            for s in (-1,1):
                t=s*(w*.5-.069)
                pad=.06
                def rail(d):
                    return (U+du*d+tu*t,B+db*d+tb*t,h_at(d,t))
                self.fence(rail(pad),rail(length-pad))
        self.sample(U+du*length,B+db*length,end)
    def build(self):
        h=self.h
        # Preserve the already graded, grounded lower school laneways and
        # all original shallow thresholds when they meet their actual grade.
        if h.id not in SIDE and h.old_gap<.226 and h.n_old<5:
            return False
        self.note['replaced']=True
        side=SIDE.get(h.id,0)
        self.note['side']=side
        compact=h.id.startswith('La')
        if side and h.id!='Sc02':
            w=1.13 if compact else 1.266
            center=1.182 if compact else 1.245
            if h.id=='La17':center=1.136;w=.96
            if h.id in ('Sc25','Sc26','Sc28','Sc29'):center=1.041;w=.955
            half_width=.696 if compact else .772
            self.pad(-half_width,half_width,.136,center+w/2,T)
            self.fence((-half_width+.052,center+w*.5-.052,T),(half_width-.052,center+w*.5-.052,T))
            self.fence((-side*(half_width-.052),.26,T),(-side*(half_width-.052),center+w*.5-.123,T))
            self.sample(0,.605,T);self.sample(0,center,T)
            top=T;u=side*half_width;b=center;du=side;db=0
        elif side:
            w=1.39
            self.pad(-.798,.798,.135,.895,T)
            self.sample(0,.62,T)
            # Nine steps to the turning stone, then down the contour to the lane.
            self.flight(0,.895,0,1,w,T,2.68,9,-1.377,False)
            mid=4.328
            self.pad(-.77,.77,3.575,5.081,-1.377)
            self.fence((-.714,3.643,-1.377),(-.714,5.025,-1.377))
            self.fence((-.647,5.025,-1.377),(.693,5.025,-1.377))
            self.sample(0,mid,-1.377)
            top=-1.377;u=.77;b=mid;du=1;db=0
        else:
            w=1.34 if not compact else 1.21
            L=.63 if compact else .815
            self.pad(-w*.5-.076,w*.5+.076,.129,L,T)
            self.sample(0,L-.074,T)
            top=T;u=0;b=L;du=0;db=1
        if h.id=='Sc15':
            # The old six-step end was *inside* the village pond. Keep the
            # waterline intact and descend to a supported quay above the water.
            tip=-4.94
            end=h.profile(tip,b)
            self.flight(u,b,-1,0,w,top,1.476,5,end,False)
            stop=u-1.476
            self.pad(tip,stop,b-w*.5,b+w*.5,end)
            self.fence((stop-.064,b+w*.5-.065,end),(tip+.099,b+w*.5-.065,end))
            self.fence((stop-.064,b-w*.5+.065,end),(tip+.099,b-w*.5+.065,end))
            self.sample(tip,b,end)
            self.note['exit']=keyed(h.absolute(h.door(tip,b,end)))
            self.note['toe']=round(float(np.max(np.abs(h.profile(tip,b+np.linspace(-w*.5,w*.5,17))-end))),4)
            self.note['min_toe']=0.
            return True
        best=[]
        for pitch in (.286,.304,.272,.263,.324):
            for n in range(1,24):
                l=pitch*n
                end=h.profile(u+du*l,b+db*l)
                dh=top-end
                if dh<.012 or dh>.208*n:continue
                if h.id=='La17' and l>.858:continue
                if h.id=='Sc28' and l>2.80:continue
                score=abs(dh/n-.176)+.065*abs(pitch-.291)
                best.append((score,l,n,end))
        assert best,h.id
        _,l,n,end=min(best)
        self.flight(u,b,du,db,w,top,l,n,end,True,rails=n>=5)
        self.note['exit']=keyed(h.absolute(h.door(u+du*l,b+db*l,end)))
        print(h.id,'new',self.note['runs'],'approach',self.note['exit'],'crossfall residual',self.note['toe'])
        return True
# The five neighbourhood paths are older painted meshes. At the lip of two
# terraces they used to follow terrain steeper than a standing player can climb.
CROSS=[((-236.39,-219.55),(-236.81,-268.25),2.17),((-236.51,-237.25),(-214.76,-236.98),1.55),((-241.71,-247.52),(-216.49,-247.22),1.48),((-245.,-257.32),(-222.13,-257.89),1.19),((-245.36,-267.79),(-227.72,-268.42),1.46)]
def edge_distance(q,a,b):
    p=np.array(a)
    v=np.subtract(b,a)
    t=np.clip((q-p)@v/(v@v),0,1.)
    return np.linalg.norm(q-p-t[...,None]*v,axis=-1),t
def ease(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)
def east_grade():
    global field
    from seawall_surface import GLB
    def grade(v):
        x,y,z=v.T
        for j,(a,b,w) in enumerate(CROSS):
            s,t=edge_distance(v[:,::2],a,b)
            leg=np.linspace(a,b,130)
            yy=field(leg)
            # Genuine cross fall and a level outlet for each threshold.
            if j==0:
                g=np.interp(-z,[219.5,222,229,233,237.25,242,247.5,251.8,257.6,261.,268.25],[4.11,4.25,5.9,7.08,8.22,9.23,10.85,11.38,12.36,13.34,13.67])
                power=ease((w*.5+1.84-s)/1.83)
                y+=power*(g-y)
            else:
                p=.01 if j in (2,3) else .042
                g=np.interp(t,np.linspace(0.,1.,130),yy)
                # At the west terrace lip, avoid hanging the street off its
                # bank. Support the full ribbon plus the shutoff at the end.
                g+=np.clip(x-a[0],-1.02,0.)*.22
                power=ease((w*.5+1.43-s)/1.30)*ease((abs(x+236.66)-.81)/2.1)
                y+=power*(g-y)
    bank=GLB(BASE/'SchoolBanks.glb')
    g='SchoolEastBank-col'
    v=bank.read(g)
    prev=v.copy()
    grade(v)
    # Keep all previously excavated public borders byte-exact.
    mask=np.linalg.norm(prev-v,axis=1)>.001
    print('Eastern cross lanes',mask.sum(),'vertices; span',np.round((v-prev)[:,1].min(),3),np.round((v-prev)[:,1].max(),3))
    f=bank.read(g,'indices')
    a,b,c=v[f].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    nn=np.zeros_like(v)
    for i in f.T:np.add.at(nn,i,n)
    nrm=nn/np.maximum(np.linalg.norm(nn,axis=1),1.e-12)[:,None]
    bank.read(g,'NORMAL')[:]=nrm
    bank.save(OUT/'SchoolBanks.glb')
    field=Field(OUT)
def public_surface(mesh):
    # Match the baked blocks of four strips for each real line. Match all 8
    # triangles per section by their XZ data, never by approximate bounding box.
    from math import dist
    v=mesh.edit(S)
    ix=mesh.get(S,'indices')
    tri=v[ix]
    for a,b,w in CROSS:
        n=int(ceil(dist(a,b)/.49))
        u,z=np.subtract(b,a)
        norm=np.array([-z,u])/dist(a,b)
        gaps=np.array([-w/2,-w/2+.106,-w/2+.17,w/2-.13,w/2])
        mark=(np.linspace(a,b,n+1)[:,None,:]+gaps[None,:,None]*norm).reshape(-1,2)
        q=tri[:,:,::2]
        d=np.abs(q[:,0]-mark[0]).max(1)
        first=int(np.argmin(d))
        # Validate expected start and end of the complete strip.
        assert d[first]<.0001
        section=ix[first:first+n*8]
        ids=np.unique(section.ravel())
        assert len(ids)==n*16
        assert np.linalg.norm(v[section[-1,-1],::2]-mark[-1])<.25
        v[ids,1]=field(v[ids])+.049
def clear_posts(mesh,collider):
    # Three little wooden pegs and two white garden caps were rooted into the
    # vertical side of the old cut. Remove complete assemblies and matching hit
    # boxes (not the gate piers, overhead lines or trees).
    targets=[[-55.05,48.8],[-58.3,48.8],[-47.99,51.6]]
    beds=[[-54.5,49.26],[-27.1,49.9]]
    for g in ('LaneWood','LaneStones','LaneGardenStone',collider):
        tri=mesh.triangles(g)
        for x,z in (beds if g in ('LaneGardenStone',collider) else targets):
            r=.78 if g in ('LaneGardenStone',collider) else .266
            b=(np.linalg.norm(tri[:,:,::2]-[x,z],axis=2)<r).all(1)
            assert b.sum()==(24 if g=='LaneGardenStone' else 12),(g,x,z,b.sum())
            mesh.drop(g,b)
def trim_azaleas(mesh):
    # Retire the two planted bushes now in the stair chute, along with
    # their render-only leaf replacements. Each original bush has 3 crowns.
    q=get(BASE,'lane_hamlet')
    tri=mesh.triangles('HamGardens')
    q0=[]
    delete=np.zeros(len(tri),bool)
    for j,(x,y,z,r,ry,rz) in enumerate(q['crowns']):
        if j//3 in (10,14):
            delete|=(np.linalg.norm((tri-[x,y,z])/[r,ry,rz],axis=2)<1.01).all(1)
        else:q0.append([x,y,z,r,ry,rz])
    mesh.drop('HamGardens',delete)
    q['crowns']=q0
    (OUT/'lane_hamlet.json').write_text(json.dumps(q,indent=1)+'\n')
def entrance(h):
    # Grass-facing kerb, patterned drainage strip and garden walk to the
    # existing sloping school-side lane. Ground is the actual walk collider.
    start=h.door(3.63,4.328)
    last=np.array([start[0]+.037,0,start[2]])
    next=np.array([-288.35,0,-218.03])
    total=np.linalg.norm((next-last)[::2])
    delta=(next-last)[::2]/total
    normal=np.array([-delta[1],delta[0]])
    def p(t,w):
        x,z=last[::2]+delta*t+normal*w
        return (x,field([x,z])+.031,z)
    n=ceil(total/.593)
    for i in range(n):
        l=total*i/n+.002;r=total*(i+1)/n-.003
        for a,b,c in [(-.62,-.565,'928d80'),(-.565,-.535,'595951'),(-.535,.56,'afa796'),(.56,.611,'8c8679')]:
            face(S,shade(c,1.+.04*sin(i*2)),[p(l,a),p(l,b),p(r,b),p(r,a)])
    # A pair of low inset masonry shoulders visually breaks up the broad cheek.
    for u in (-.769,.769):
        for j in range(3):
            vv=.988+j*.79
            y=h.profile(u,vv)
            hi=-.093-.46*j
            lo=min(y-.194,hi-.324)
            t=hi-lo
            box(S,'807e72',h.door(u,vv,(hi+lo)*.5),(.171,t,.353),h.yaw)
            box(S,'9d988d',h.door(u,vv,hi+.043),(.193,.087,.393),h.yaw)
def block_skin(h,g):
    # A battered, stepped stone footing connects the steep corners of the
    # two outer homes to the same bank as the road, with a physical shoulder.
    c='HamStones'
    coll=g
    w,d=h.A+.46,h.B+.44
    def grade(u,b):return h.foot(u,b)
    def span(s,t):return np.linspace(s,t,ceil((t-s)/.233)+1)
    def inset(v):return .069+min(1.28,.115*max(0.,v-.65))
    deep=max(3.,-h.old_bottom+3.21)
    for idx,path in enumerate([np.stack((span(-w,w)/w,np.full_like(span(-w,w),-1.)),1),
                                np.stack((np.full_like(span(-d,d),1.),span(-d,d)/d),1)]):
        for layer in range(ceil(deep/.53)):
            y1=-.174-.53*layer;y2=y1-.53
            def locate(u,b,y):
                spread=inset(-y)
                return h.position(u*(w+spread),b*(d+spread),y)
            for i,((a,b),(e,f)) in enumerate(zip(path,path[1:])):
                pts=[locate(a,b,y1),locate(e,f,y1),locate(e,f,y2),locate(a,b,y2)]
                soil=field(h.absolute(np.array(pts)))-h.absolute(h.o)[1]
                if soil.min()>y1+.146:continue
                color=shade('60685e',.934+.136*sin(.74*layer+1.72*((i+2*(layer%2))//4)))
                face(c,color,pts)
                face(coll,'858585',pts)
            # A continuous cap, not a flying sheet protruding at the road.
            if layer==0:
                for (a,b),(e,f) in zip(path,path[1:]):
                    pts=[locate(e,f,y1),locate(a,b,y1),h.position(a*(w-.02),b*(d-.02),y1),h.position(e*(w-.02),f*(d-.02),y1)]
                    face(c,'807f76',pts)

def install():
    east_grade()
    for project,g,mesh,houses in assemblies():
        k.groups.clear();k.ORIGIN=np.zeros(3);k.ROT=np.eye(3)
        if project=='SchoolApproach':public_surface(mesh)
        if project=='LowerPoolLane':clear_posts(mesh,g)
        if project=='LaneHamlet':trim_azaleas(mesh)
        vis=np.zeros(len(mesh.get(S,'indices')),bool)
        hid=np.zeros(len(mesh.get(g,'indices')),bool)
        for h in houses:
            mv,basev=h.select(mesh,S)
            mh,baseh=h.select(mesh,g)
            mk=Porch(h,g)
            if mk.build():
                vis|=mv;hid|=mh
            if mk.note['embed']<.155:
                # Extend only the old base vertices: both proxies and visual.
                for group,bits in ((S,basev),(g,baseh)):
                    idx=np.unique(mesh.get(group,'indices')[bits].ravel())
                    v=mesh.edit(group)
                    v[idx[v[idx,1]<h.o[1]-.1],1]-=.25
                mk.note['embed']+=.25
            if project!='LowerPoolLane':masonry(h)
            if h.id=='Sc02':entrance(h)
            if h.id in ('Lo10','Lo13'):block_skin(h,g)
        if project=='LowerPoolLane':
            assert not vis.any() and not hid.any()
        if vis.any():mesh.drop(S,vis)
        if hid.any():mesh.drop(g,hid)
        mesh.save(OUT/(project+'.glb'))
    (OUT/'settled.json').write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':install()
