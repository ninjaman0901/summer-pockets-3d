"""Short gate-right descent; Godot local +Z out toward bay, -X player right.
Build against frozen SchoolOverview-Preview, never that tree as output.
"""
import json,os,sys,struct,math,random
from pathlib import Path
import numpy as np
B=Path(sys.argv[1]).resolve();D=Path(sys.argv[2]).resolve()
assert B!=D,'output must be separate'
sys.path[:0]=[str(B/'tools')];os.chdir(B);A=B/'assets/village';O=D/'assets/village';O.mkdir(parents=True,exist_ok=True)
from ground_sampler import GLB,XS,ZS,grid,sample_field
from lane_ground import project,smooth,mix
from build_lane_grade import Meshes,grid_faces,profile
import build_lane_upper as art
import build_lane_hamlet as homes
from build_lane_upper import box,tube,beam,face,shade,lerp
R=np.random.default_rng(8861831)
origin=np.array([-297.,26.4,-146.]); axes=np.array([-1.,1.,-1.])
def local(p):return (np.asarray(p)-origin)*axes
def world(p):return np.asarray(p)*axes+origin
def bevel(p,rounds=2):
 p=np.array(p,float)
 for _ in range(rounds):
    p=np.vstack((p[0],np.stack((.74*p[:-1]+.26*p[1:],.26*p[:-1]+.74*p[1:]),axis=1).reshape(-1,3),p[-1]))
 return p
slope=bevel([(-8.35,.016,23.8),(-9.32,.032,26.4),(-10.53,.027,28.71),(-12.44,-.109,30.68),(-14.87,-.428,31.61),(-18.75,-1.005,32.02),(-22.7,-1.61,32.10),(-29.0,-2.59,32.06),(-35.6,-3.57,32.0),(-40.7,-4.33,32.39),(-44.5,-4.875,33.12),(-47.37,-5.22,35.67),(-47.02,-5.56,38.39),(-44.16,-6.12,41.25),(-41.50,-6.13,42.24)])
middle=bevel([(-60.52,-8.42,40.82),(-55.,-7.48,41.12),(-49.38,-6.35,41.42),(-46.79,-5.91,41.35),(-44.16,-5.97,41.25),(-41.50,-6.13,42.24),(-37.3,-5.52,42.2),(-31.85,-4.91,42.38),(-26.12,-4.46,42.64),(-21.74,-4.00,42.9),(-16.18,-3.62,43.29)])
rear=bevel([(-43.13,-7.8,51.76),(-39.88,-7.49,51.42),(-35.13,-7.14,51.44),(-28.85,-6.54,51.17),(-24.14,-6.32,51.09),(-21.98,-6.01,50.55),(-21.51,-5.62,48.42),(-21.45,-5.12,46.4),(-21.57,-4.00,44.15),(-21.74,-4.00,42.9)])
# Short actual inclines do not run down to the old ring. The town's narrow
# lower alley is independent; its outer woodland shoulder blends back into
# original native grade before the ring road or fisherman's lane.
outer=bevel([(-43.81,-4.754,32.93),(-46.58,-5.01,32.36),(-50.77,-5.56,31.75),(-54.7,-6.21,31.65),(-58.88,-6.94,31.48),(-61.68,-7.46,31.57)])
paths=[(slope,1.45),(middle,1.07),(rear,.76),(outer,1.05)]
grade=json.loads((A/'school_grade.json').read_text())
oldclimb=local(grade['climb'])
original=GLB(A/'SchoolBanks.glb'); oldp=local(original.read('SchoolBank-col'))
xx=np.unique(oldp[:,0]); zz=np.unique(oldp[:,2])
height=np.full((len(xx),len(zz)),np.nan)
height[np.searchsorted(xx,oldp[:,0]),np.searchsorted(zz,oldp[:,2])]=oldp[:,1]
native=grid(GLB(A/'ground.glb').read('IslandGround-col'))
def old(x,z):
 return np.fmax(sample_field(height,xx,zz,x,z),sample_field(native,XS,ZS,origin[0]-x,origin[2]-z)-origin[1])
def region(x,z):
 base=np.nan_to_num(old(x,z),nan=-21.)
 village=smooth(-66.,-61.5,x)*smooth(-14.,-18.0,x)*smooth(30.0,35.3,z)*smooth(59.4,52.4,z)
 # Retain a margin from ring centerline (by x), especially at riverward end.
 rz=np.interp(x,[-72.,-63.,-58.,-50.,-39.,-20.,-12.],[46.1,52.0,55.23,59.5,64.0,67.5,68.0])
 village*=smooth(3.25,7.87,rz-z)
 py=np.interp(x,[-66.,-60.,-52.,-44.,-38.,-29.,-20.,-14.],[-7.44,-6.76,-5.96,-4.86,-3.88,-2.65,-1.42,-.62])
 relief=.22*np.sin(.36*x+.50*z)+.22*np.sin(x*.52-z*.27)+.27*np.cos(z*.354)
 terr=py-.17*(z-32.1)+relief
 # Ordinary landings rather than dramatic embankments between every pair.
 goal=mix(base,terr,village)
 t0=np.zeros_like(goal)
 for i,(route,w) in enumerate(paths):
    d,y=project(x,z,route)
    t=1.-smooth(w*.94,w+(3.70 if i==0 else 2.14),d)
    if i==0:
        # Original pad at the gate stays undisturbed, as does the first few
        # feet toward the school. New gray surface feathers in at the junction.
        t*=smooth(25.83,28.86,z)
        t*=smooth(28.87,30.03,z)*smooth(-7.45,-10.05,x)
    goal=mix(goal,y-.019,t)
    t0=np.maximum(t0,t)
 return goal,np.maximum(t0,village)
# Hold the contact patch clear below replacement triangles. Source courtyard,
# pool, and approach ribbon triangles keep their coordinates outside patch.
p=original.read('SchoolBank-col');h,w=region(*oldp[:,::2].T)
change=(w>.02)&(oldp[:,0]<-7.45)&(oldp[:,2]>29.14)
p[change,1]=np.minimum(p[change,1],h[change]+origin[1]-.13*w[change])
original.save(O/'SchoolBanks.glb')
# Feather the approach's existing apron under the real turn. Only vertices
# at the turn shoulder are lowered; the entrance across x=-8.35 is intact.
inlet=GLB(A/'CampusEntryGround.glb')
p0=inlet.read('GateRoad-col');xxx,yyy,zzz=np.array(p0).T
d0,y0=project(xxx,zzz,slope)
turn=smooth(.10,2.26,-xxx-10.57)*(1.-smooth(1.72,2.22,d0))*smooth(28.81,30.76,zzz)
p0[:,1]=yyy-np.maximum(0.,yyy-y0+.035)*turn
inlet.save(O/'CampusEntryGround.glb')

m=Meshes()
gx=np.unique(np.r_[np.arange(-67.,-7.3,.29),-14.18,-17.2,-44.15])
gz=np.unique(np.r_[np.arange(28.8,59.7,.255),29.09,30.2,32.1])
X,Z=np.meshgrid(gx,gz,indexing='ij')
Y,weight=region(X,Z)
f=grid_faces(X.shape)
f=f[(weight.ravel()[f].max(axis=1)>.001)]
steep=np.hypot(*np.gradient(Y,gx,gz))
dist,_=project(X,Z,slope)
shade0=.09*np.sin(X*.66+Z*.61)+.055*np.cos(Z*1.4-X*.54)
gray=smooth(.52,1.31,steep)
col=mix(np.array([.207,.321,.127]),np.array([.417,.389,.32]),gray[:,:,None])*(1.+shade0[:,:,None])
# Exposed soil under much of the limestone wall on the up side of the road.
col=mix(col,np.array([.337,.33,.287]),((1.-smooth(1.4,3.3,dist))*smooth(28.8,30.7,Z)*smooth(34.,32.,Z))[:,:,None])
m.add('LowerBank-col',np.stack([X,Y,Z],2),f,col)
def under(x,z):
    y,w=region(np.array(x,float),np.array(z,float));return float(y)
# Side streets are joined geometrically at a shared profile. Main ribbon has
# no raised collider lip or special controller. Heights never fake a slope.
def paving(name,r,w,blend=False):
    s,p,n=profile(r,.225)
    b=np.linspace(-w,w,11)
    x,z=(p[:,None,::2]+n[:,None,:]*b[None,:,None]).transpose(2,0,1)
    bank,mask=region(x,z)
    flat=p[:,1,None]-.012*(abs(b[None,:])/w)**1.27
    if blend:
        # Old city gate bound from both directions, preserve old entry join.
        y=mix(np.maximum(bank-.018,flat-.033),flat+.022,smooth(4.3,8.3,s)[:,None])
        y-=.04*smooth(8.0,0.,s)[:,None]
    else:y=np.maximum(bank+.017,flat+.010)
    shade0=.019*np.sin(x*.45+z*.79)+.019*np.sin(z*1.26-x*.56)
    c=(np.array([.395,.386,.354]) if name=='LowerWallRoad' else np.array([.375,.361,.326]))*(1.+shade0[:,:,None])
    v=np.stack((x,y,z),axis=2); face_ix=grid_faces(x.shape)
    tri=v.reshape(-1,3)[face_ix]
    ca=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1]
    face_ix[ca<0]=face_ix[ca<0][:,::-1]
    uv=np.stack(np.broadcast_arrays(s[:,None],b[None,:]/w),axis=2)
    m.add(name+'-col',v,face_ix,c,uv)
paving('LowerWallRoad',slope,1.45,True)
paving('LowerHamletRoad',middle,1.07)
paving('RearFootRoad',rear,.76)
paving('LowerNorthRoad',outer,1.05)
# Eaves alternate broad tiled ends and pitched sides. These are actual
# separate ground-level houses sharing a lane, not decorative roof stand-ins.
art.ORIGIN=np.zeros(3);art.ROT=np.eye(3)
homes.sample=under
lots=[
 (-20.47,36.83,4.54,3.52,179.,1,.17,0),(-27.90,37.98,5.61,3.64,182.,1,.08,6),(-35.77,37.91,5.72,3.82,173.,1,.24,3),
 (-51.32,36.22,5.6,4.32,176.,1,.15,4),(-58.68,35.55,4.74,3.89,176.,2,.27,1),
 (-17.06,47.30,4.91,4.19,179.,1,.50,3),(-26.28,47.18,5.52,4.08,179.,2,.0,2),
 (-34.11,46.42,5.81,3.50,188.,2,.21,5),(-43.35,46.67,6.05,3.92,176.,1,.0,6),(-51.44,46.48,5.80,4.22,182.,2,.31,4),
 (-59.36,44.89,5.20,3.75,169.,1,.26,1),
 (-24.73,55.53,5.36,3.62,174.,1,.29,0),(-33.03,55.68,5.72,4.2,172.,2,.03,2),(-40.87,55.65,5.44,4.15,185.,1,.28,3)]
def center_door(l):
    x,z,w,d,t,storey,hip,v=l
    rot=math.radians(t);C,K=math.cos(rot),math.sin(rot);N=max(2,round(w/2.27));dloc=((v%N+.5)*w/N-w*.5)
    q=np.array([x+C*dloc-K*(d*.5+1.23),z+K*dloc+C*(d*.5+1.23)])
    return q
home_feet=[];spurs=[]
for i,lot in enumerate(lots):
    homes.cottage(*lot)
    h=homes.detail[-1]
    q=center_door(lot)
    far=(slope if i<3 else outer if i<5 else middle if i<11 else rear)
    _,poses,_=profile(far,.14)
    j=np.argmin(np.linalg.norm(poses[:,::2]-q,axis=1))
    a=poses[j]; ry=under(*q)+.018
    spur=np.array([a,[q[0],ry,q[1]]])
    # Separate letterbox garden tracks are short and slightly flared.
    if np.linalg.norm(a[::2]-q)>.34:
        paving('FrontStepRoad%d'%i,spur,.47)
    home_feet.append([q[0],ry,q[1]])
    spurs.append(spur.tolist())
# Irregular local detail: mossed wall footing, house-yard taps, stone
# channels, fixed timber utility poles and narrow woods at far ends only.
for lo,hi in [(11.,34.),(36.,43.8)]:
    s,p,n=profile(slope,.41)
    for j,(a,b) in enumerate(zip(p,p[1:])):
        if not lo<s[j]<hi:continue
        vv=np.r_[n[j,0],0,n[j,1]]
        wn=np.r_[n[j+1,0],0,n[j+1,1]]
        o=a-1.47*vv; q=b-1.47*wn
        o[1]-=.018;q[1]-=.018
        beam('DrainStone','c8bfb1',tuple(o),tuple(q),.056,.121)
        if j%10==7:box('LaneSteel','514f46',o,(.23,.023,.139))
for x,z,yaw in [(-18.3,35.27,.1),(-24.1,35.06,.14),(-34.2,35.15,.17),(-37.73,35.0,.14),(-49.35,38.97,.21),(-55.63,38.76,.03),(-54.5,49.26,.08),(-27.1,47.65,.02)]:
    y=under(x,z)
    # Low garden curb below waist, clearly off all doors.
    box('LaneGardenStone','acaa9d',(x,y+.23,z),(1.16,.52,.57),yaw,True)
    box('LaneGardenStone','c7bbac',(x,y+.5,z),(1.23,.081,.65),yaw,False)
for x,z,h,c in [(-23.6,34.44,5.27,'a7a099'),(-39.08,34.35,5.52,'b3ada4'),(-48.92,40.35,5.52,'aba398')]:
   y=under(x,z)
   tube('LaneSteel',c,(x,y-.21,z),(x,y+h,z),.104,9,.071)
   beam('LaneSteel','aca59c',(x-.53,y+h-.23,z),(x+.53,y+h-.23,z),.09,.08)
   for dx in (-.38,.38):tube('LaneSteel','ede9dd',(x+dx,y+h-.23,z),(x+dx,y+h-.045,z),.035,7)
for x,z,t in [(-20.1,34.45,.22),(-21.36,40.61,.13),(-28.65,39.98,.28),(-39.5,39.9,.37),(-49.5,32.4,.45),(-52.57,34.3,.21),(-55.59,37.79,.37),(-55.05,48.8,.42),(-58.3,48.8,.45),(-47.99,51.6,.51)]:
 y=under(x,z)
 box('LaneStones','857963',(x,y+.203,z),(.204,.466,.229),t)
 box('LaneWood','8d694f',(x,y+.46,z),(.309,.092,.326),t)
for key,(v,n,c,i) in art.groups.items():
    if not i:continue
    group={'HamRidges':'HamRoof','HamHomes':'HamWood','HamGlass':'HamGlass'}.get(key,key)
    if key=='HamRidges':c=np.array(c)*np.array([.65,.72,.82])
    m.add(group,np.asarray(v),np.asarray(i).reshape(-1,3),np.asarray(c))
m.save(O/'LowerPoolLane.glb')
# Narrower old gate-lookout guard cleared only at the pedestrian turn;
# structure of pool retaining wall is imported separately by the lead.
def glb_write(src,out):
    j=json.dumps(src.doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    binchunk=src.raw[src.bin-8:]
    out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(binchunk),len(j),b'JSON')+j+binchunk)
def remove(src,key,test,convert):
    if key not in src.meshes:return
    v=convert(src.read(key));ix=src.read(key,'indices')
    bad=test(v[ix].mean(1)); good=ix[~bad].copy()
    if bad.any():
        ix[:len(good)]=good
        i=src.meshes[key]['indices']
        src.doc['accessors'][i]['count']=int(good.size)
        src.doc['accessors'][i]['min']=[int(good.min())]
        src.doc['accessors'][i]['max']=[int(good.max())]
    print('cut',key,int(bad.sum()))
approach=GLB(A/'SchoolApproach.glb')
def aux(p):
    x,y,z=p.T
    return (x>-14.45)&(x<-12.64)&(z>29.08)&(z<34.005)
for key in ['SchoolSteel','SchoolBlock','HillsideLimits-colonly']:remove(approach,key,aux,local)
def homearea(p):
    x,y,z=p.T
    return ((x < -16.1)&(x>-63.2)&(z>31.21)&(z<53.67)) | ((x>-15.3)&(x<-10.2)&(z>28.75)&(z<33.8))
remove(approach,'SchoolBark',homearea,local)
glb_write(approach,O/'SchoolApproach.glb')
camp=GLB(A/'CampusVerge.glb')
for scene in camp.doc['scenes']:
    scene['nodes']=[i for i in scene['nodes'] if camp.doc['nodes'][i]['name'] not in ['RetainingStone','PoolOuterSupport-colonly']]
remove(camp,'ForestBark',homearea,lambda x:x)
glb_write(camp,O/'CampusVerge.glb')
for textfile in ['school_green','campus_crowns']:
    rows=np.array(json.loads((A/(textfile+'.json')).read_text()))
    rows=rows[~homearea(local(rows[:,:3]))]
    (O/(textfile+'.json')).write_text(json.dumps(rows.round(3).tolist(),separators=(',',':'))+'\n')
# The walking leg to the first doorstep is deliberately direct, before the
# village's through junction. Document that position and the separate foot.
ss,main,_=profile(slope,.65)
anchor=np.array(spurs[0][0]);j=np.argmin(np.linalg.norm(main[:,::2]-anchor[::2],axis=1))
walk=np.vstack([[-8.35,.012,20.],[-8.35,.02,22.0],main[:j+1],home_feet[0]])
walk=walk[np.r_[True,np.linalg.norm(np.diff(walk[:,::2],axis=0),axis=1)>1.e-3]]
_,walk,_=profile(walk,.72)
_,footwalk,_=profile(slope,.72)
foot=main[np.argmin(np.linalg.norm(main[:,::2]-[-44.5,33.1],axis=1))].tolist()
fork=main[np.argmin(np.linalg.norm(main[:,::2]-[-11.1,29.5],axis=1))].tolist()
data=dict(route=walk.round(4).tolist(),side=footwalk.round(4).tolist(),fork=fork,foot=foot,homes=np.array(home_feet).round(4).tolist(),paths=[p.round(4).tolist() for p,w in paths]+spurs,village=[-43.15,-6.13,41.60],plot_details=homes.detail,design='Pool outer side and direction supported. Earthwork, modeled roofs, exact house count, road profiles and axes are not original survey data.')
(O/'lower_lane.json').write_text(json.dumps(data,indent=1)+'\n')
print('first doorstep distance',np.linalg.norm(np.diff(walk,axis=0),axis=1).sum(),'first doorstep',home_feet[0],'lots',len(lots))
