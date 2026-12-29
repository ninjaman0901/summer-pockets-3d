"""Bake a low-traffic reservoir in the forested northern saddle.

Run only from the VillageWeave project root, using a verified pre-basin
snapshot directory and a separate, non-project output directory as arguments.
Produces changed assets/tests, not a copy of the game.  It does not install.
"""
from pathlib import Path
import json, math, sys, struct
import numpy as np
sys.path.insert(0, str(Path.cwd() / 'tools'))
from ground_sampler import GLB, XS, ZS, sample_field, grid
from merge_natural import sm
base, stage = [Path(v).resolve() for v in sys.argv[1:3]]
assert base != stage and stage != Path.cwd()
source, target = base/'assets/village', stage/'assets/village'
target.mkdir(parents=True,exist_ok=True)
def read(n):
    return json.loads((source/(n+'.json')).read_text())
def dump(n,o,folder=target):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/(n+'.json')).write_text(json.dumps(o,separators=(',',':'),ensure_ascii=False)+'\n')
def save(m,groups,dest):
    # Keep every unrelated accessor byte-identical. Only position min/max can change.
    for g in groups:
        a=m.doc['accessors'][m.meshes[g]['attributes']['POSITION']]
        v=m.read(g)
        assert np.isfinite(v).all()
        a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    info=json.dumps(m.doc,separators=(',',':')).encode()
    info+=b' '*(-len(info)%4)
    data=m.raw[m.bin-8:]
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(data)+20+len(info),len(info),b'JSON')+info+data)
def normals(m,g,mask):
    v,ix=m.read(g),m.read(g,'indices')
    tri=ix[mask[ix].any(axis=1)]
    keep=np.zeros(len(v),bool)
    keep[tri]=True
    tri=ix[keep[ix].any(axis=1)]
    a,b,c=v[tri].transpose(1,0,2)
    nn=np.cross(b-a,c-a)
    if np.median(nn[:,1])<0.:nn=-nn
    n=np.zeros_like(v)
    for i in range(3):np.add.at(n,tri[:,i],nn)
    L=np.linalg.norm(n,axis=1)
    ok=(L>1.e-6)&keep
    m.read(g,'NORMAL')[ok]=n[ok]/L[ok,None]
def line_distance(x,z,pts):
    d2=np.full_like(x,float('inf'),dtype=float)
    for a,b in zip(pts,pts[1:]):
        dx,dz=b[0]-a[0],b[-1]-a[-1]
        if dx*dx+dz*dz<1.e-10:continue
        t=np.clip(((x-a[0])*dx+(z-a[-1])*dz)/(dx*dx+dz*dz),0.,1.)
        d2=np.minimum(d2,(x-a[0]-t*dx)**2+(z-a[-1]-t*dz)**2)
    return np.sqrt(d2)
def local(v,x1,x2,z1,z2):
    x,y,z=v.T[:3]
    return (x>=x1)&(x<=x2)&(z>=z1)&(z<=z2)
def fade(x,z,dx,dz,half_x,half_z,a):
    return sm(half_x+a,half_x,abs(x-dx))*sm(half_z+a,half_z,abs(z-dz))
def ridge(x,z):
    return .53*np.cos(.172*x+.111*z)+.30*np.sin(.239*z-.041*x)+.17*np.sin(.49*x+.18*z)
def hilltop(x,z):
    return .60*np.cos(.095*x+.088*z)+.26*np.sin(.12*z-.09*x)+.14*np.sin(.26*x+.082*z)
def rel(a):
    return np.asarray(a,dtype=float)
def terrain(m):
    v=m.read('IslandGround-col')
    return grid(v[np.isin(v[:,0],XS)&np.isin(v[:,2],ZS)])
def sample(f,x,z):return sample_field(f,XS,ZS,x,z)
ground=GLB(source/'ground.glb')
north=GLB(source/'NorthRevival.glb')
civil=GLB(source/'AnimeTerrainDressing.glb')
bank=read('school_forest')
groves=read('groves')
sites=read('places')
contract=read('terrain_contract')
assert bank['dam']==[-201.,6.65,-106.] and bank['pool']==groves['pools'][0]
delta=rel([-350.,0.,-156.])
dam=rel(bank['dam'])+delta
dx,_,dz=delta
pool=rel(bank['pool'])
pool[:2]+=delta[[0,2]]
rim=rel(bank['rim'])+delta[[0,2]]
assert np.allclose(dam,[-551.,6.65,-262.])
g_name='IslandGround-col'
n_name='OReturnHill-col'
G=ground.read(g_name)
N=north.read(n_name)
B=terrain(ground)
before=G[:,1].copy()
before_n=N[:,1].copy()
def shore_distance(x,z):
    u=x-pool[0]
    v=z-pool[1]
    th=np.arctan2(v,u)
    return np.hypot(u,v)-np.interp(th,np.arange(len(rim))*2*np.pi/len(rim),np.linalg.norm(rim-pool[:2],axis=1),period=2*np.pi)
# Retain all painted paths and the school side of the old ridge. Replace
# the old underwater floor and rectilinear dam pad with two overlapping
# spurs and a low meadow between them, not a second walkable water pit.
adj=local(G,-232,-151,-167,-85)
x,y,z=G[adj].T.astype(float)
a=np.ones(len(x))*99.
for name in ['ReservoirWalk','IslandRingRoad','ValleyRoad','SchoolRoad','BeachRoad','ForestPass']:
    p=ground.read(name)
    p=p[local(p,-242,-140,-177,-75)]
    for i in range(0,len(p),200):
        line=p[i:i+200]
        a=np.minimum(a,((line[None,:,0]-x[:,None])**2+(line[None,:,2]-z[:,None])**2).min(1))
a=a**.5
edge=sm(3.02,9.0,a)*sm(-232,-221,x)*sm(-151,-158,x)*sm(-167,-161,z)*sm(-85,-95,z)
low=5.86+.33*ridge(x,z)+.34*hilltop(x,z)
high=9.7*np.exp(-((x+218+.22*(z+135))/17.4)**2-((z+136.)/21.7)**2)
fen=4.45*np.exp(-((x+179-.17*(z+131))/15.7)**2-((z+123.)/18.)**2)
brow=1.9*np.exp(-((x+195)/21.)**2-((z+155.)/9.2)**2)
old_top=low+high+fen+brow
new_y=y+edge*(old_top-y)
G[adj,1]=new_y
old_colors=ground.read(g_name,'COLOR_0')
oldcolor=np.array([.17,.30,.095])*(1.+.17*ridge(x,z)[:,None])
old_colors[adj,:3]+=sm(0.,.6,abs(new_y-y))[:,None]*(oldcolor-old_colors[adj,:3])
print('retired cut: changed vertices',int((abs(y-new_y)>.001).sum()),'dry centre height',sample(terrain(ground),-190.4,-136.4))
# Re-use the old engineered cross section in its entirety. Every old 2m
# diagonal is an edge in the dense, alternating half-metre mesh here.
sel=local(N,-608,-484,-335,-241)
x,y,z=N[sel].T.astype(float)
D=shore_distance(x,z)
old=sample(B,x-dx,z-dz)
assert np.isfinite(old).all()
xp=rel(contract['trails']['CapeRoad'])
road=xp[::-1]
def roadgap(x,z):
    return np.interp(x,road[:,0],road[:,2])-z
def road_y(x):
    return np.interp(x,road[:,0],road[:,1])
r=roadgap(x,z)
bump=hilltop(x,z)
rough=ridge(x,z)
# Asymmetrical lower shore and a crescent outer rim; the north shore
# runs out towards the unchanged public jetty, well beyond the water.
left=np.exp(-((x+575.)/19.)**2-((z+293.)/25.)**2)
right=np.exp(-((x+507.)/17.)**2-((z+282.)/21.)**2)
far=np.exp(-((z+323.5+.047*(x+542.))/9.)**2)*np.exp(-((x+541.)/49.)**4)
skirt=6.09+.24*rough+.39*bump
rim_grade=np.maximum(D-.67,0.)*(.475+.091*bump+.065*rough)
near=skirt+rim_grade
span=7.2+8.3*left+6.7*right+5.7*far+.88*rough+.63*bump
height=np.minimum(near,span)-np.maximum(1.69-abs(near-span),0.)**2/6.76
height=np.maximum(5.915,height)
# Settle the outer apron back into the existing hillside and leave the sea
# footway, old cape path, OTrack and their shoulders untouched.
m=sm(-608.,-585.,x)*sm(-484.,-500.,x)*sm(-335.,-325.2,z)*sm(1.87,12.,r)
m*=sm(27.4,11.,D)
height=y+(height-y)*m
guard=sm(5.9,1.15,D)
cap=fade(x,z,-545.,-265.15,23.7,6.5,5.5)
neck=fade(x,z,-551.8,-254.4,3.37,7.99,4.1)
# Preserve full-width footings and millimetric contact under the dam.
# Blend its last few metres to the grade of the original CapeRoad.
old=np.where(D>1.1,np.maximum(old,5.91),old)
old=np.where((x>=-535.)&(x<=-521.)&(z>=-270.)&(z<=-264.),sample(B,x-dx,z-dz),old)
old-=.65*sm(-254.5,-245.,z)*neck
weight=np.maximum(guard,np.maximum(cap,neck))
height=height+weight*(old-height)
# An oblique soil transition from the cape path. Blend only beyond its
# actual shoulder: no steps or raised invisible connector above the road.
ramp_pts=[[-544.415,-239.90],[-547.1,-242.24],[-549.4,-243.92],[-550.8,-245.88],[-551.6,-250.],[-552.45,-253.]]
ap=line_distance(x,z,ramp_pts)
t=sm(1.95,6.80,r)
apron=road_y(x)-.022+np.maximum(0.,r-1.65)*.266
slope=sm(6.9,1.56,ap)*sm(1.65,3.2,r)*sm(-249.8,-245.6,z)
height+=(apron-height)*slope
# Existing overlay ends at the retained road paint. Fade to its original
# weld where the upper sheet has a cutout for the actual road surface.
height=y+(height-y)*sm(2.28,4.79,r)
# Relax only the natural backslope, not the water skirt, dam footprint,
# shore crossing probes or existing roads. This removes the rectangular
# seam between the original survey and the overlying hill.
ia=((x+706.)*2).round().astype(int)
ib=((z+348.)*2).round().astype(int)
hgrid=np.full((608,218),np.nan)
hgrid[((N[:,0]+706.)*2).round().astype(int),((N[:,2]+348.)*2).round().astype(int)]=N[:,1]
ka=sm(.29,3.94,D)*sm(.02,.82,m)*sm(1.,.36,cap)*sm(1.,.25,neck)*sm(3.0,9.,r)
ka*=sm(1.5,5.,ap)*sm(-333.,-330.,z)
for passes in range(24):
    hgrid[ia,ib]=height
    avg=.25*(hgrid[ia+1,ib]+hgrid[ia-1,ib]+hgrid[ia,ib+1]+hgrid[ia,ib-1])
    height+=ka*.90*np.nan_to_num(avg-height)
N[sel,1]=height
color=north.read(n_name,'COLOR_0')
sward=rel([.165,.292,.091])*(1.+.144*rough[:,None]+.103*bump[:,None])
wet=sm(7.47,5.65,height)*sm(8.,2.91,D)
sward+=(rel([.262,.232,.142])-sward)*wet[:,None]
wear=sm(1.78,.63,ap+.18*rough)*sm(-254.0,-250.,z)
sward+=(rel([.44,.323,.213])-sward)*wear[:,None]
color[sel,:3]+=sm(.01,.51,abs(height-y))[:,None]*(sward-color[sel,:3])
normals(north,n_name,N[:,1]!=before_n)
# Exact bilinear-cell triangle interpolation on the high-density sheet.
ax=np.arange(-706.,-402.25,.5)
az=np.arange(-348.,-239.25,.5)
def upper_grid(Y):
    u=np.full((len(ax),len(az)),np.nan)
    u[np.searchsorted(ax,N[:,0]),np.searchsorted(az,N[:,2])]=Y
    return u
highsoil=upper_grid(N[:,1])
def upper(x,z):return sample_field(highsoil,ax,az,x,z)
# Clear only the buried substrate under the new basin. A two-metre
# footprint test prevents an old coarse triangle clipping a fine corner.
sub=local(G,-605.,-484.,-333.,-242.)
gx,gy,gz=G[sub].T.astype(float)
floor=np.full_like(gx,100.)
for u in np.arange(-2.,2.25,.5):
    for w in np.arange(-2.,2.25,.5):
        floor=np.fmin(floor,upper(gx+u,gz+w))
distance=shore_distance(gx,gz)
crop=sm(4.15,6.3,roadgap(gx,gz))*sm(-606.,-586.,gx)*sm(-484.,-499.,gx)*sm(-334.,-325.,gz)*sm(26.,12.,distance)
crop=np.where((abs(gx+551)<8)&(gz< -246)&(gz>=-263),np.maximum(crop,sm(4.15,6.3,roadgap(gx,gz))),crop)
G[sub,1]=np.minimum(gy,gy+crop*(floor-.83-gy))
normals(ground,g_name,G[:,1]!=before)
new=terrain(ground)
def live(x,z):
    return np.fmax(upper(x,z),sample(new,x,z))
for key in ['CapeRoad','IslandRingRoad','ReservoirWalk','BeachRoad','CountryRoad','ValleyRoad']:
    q=ground.read(key)
    hh=sample(B,q[:,0],q[:,2])-sample(new,q[:,0],q[:,2])
    assert np.nanmax(abs(hh))<.0001,(key,np.nanmax(abs(hh)),q[np.nanargmax(abs(hh))])
# Existing shore rocks, reeds and marker are local to C02_Dam; the intake
# grating and its blocking body live in the separate global fittings batch.
for k,n in [('Stonework',408),('MetalTrim',1776),('TerrainDressingSolids-colonly',240)]:
    p=civil.read(k)
    f=civil.read(k,'indices')
    orig=local(p,-184.01,-172.89,-114.1,-109.5)
    assert np.array_equal(np.nonzero(orig)[0],np.arange(n))
    assert not np.any((f.min(1)<n)&(f.max(1)>=n))
    p[:n]+=delta
save(civil,['Stonework','MetalTrim','TerrainDressingSolids-colonly'],target/'AnimeTerrainDressing.glb')
# The existing triangulated water and the .5 m grid have identical contours.
p=ground.read('Pond0')
p+=delta
assert np.isfinite(upper(p[:,0],p[:,2])).all()
print('min edge clearance O vs P (target > 0.035m)')
idx=ground.read('Pond0','indices')
edges=np.sort(np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[0,2]]]),axis=1)
edges,Nb=np.unique(edges,return_counts=True,axis=0)
edges=p[edges[Nb==1],:]
f=np.linspace(0.,1.,20)
pp=(edges[:,0,None,:]+(edges[:,1,None,:]-edges[:,0,None,:])*f[None,:,None]).reshape(-1,3)
clearance=live(pp[:,0],pp[:,2])-pp[:,1]
print('rim',len(edges),'min',np.nanmin(clearance),'at',pp[clearance.argmin()],'weak',np.sum(clearance<.035))
assert np.isfinite(clearance).all() and clearance.min()>.035
save(north,[n_name],target/'NorthRevival.glb')
save(ground,[g_name,'Pond0'],target/'ground.glb')
# Follow the real hillside to each verge post. Stonework and its collision
# translate as matching rigid units, never stretched cubes or floating curbs.
unit=GLB(source/'C02_Dam.glb')
edits=[]
for name in unit.meshes:
    if not name.startswith('Dirt_Approach_'):continue
    p=unit.read(name)
    p[:,1]=live(p[:,0]+dam[0],p[:,2]+dam[2])-dam[1]+.030
    normals(unit,name,np.ones(len(p),bool))
    edits.append(name)
for name in ['Waystones','Waystones-colonly']:
    q=unit.read(name)
    origin=q.copy()
    for local_z in [2.,6.,10.,14.]:
        for side in [-1.,1.]:
            pts=(abs(q[:,2]-local_z)<.25)&((q[:,0]+1.15)*side>0.)
            cx,_,cz=origin[pts].mean(0)
            a=live(cx+dam[0],cz+dam[2])
            old_h=sample(B,cx+bank['dam'][0],cz+bank['dam'][2])
            q[pts,1]+=float(a-old_h)-.025
    edits.append(name)
# Some reeds occupy the short ground collar above the masonry. Move each
# blade including all of its faces together, preserving the existing shapes.
for name,rows in [('Reed_Clusters',14),('Iris_Clumps',432)]:
    q=unit.read(name)
    blades=q.reshape(-1,rows,3)
    cx,_,cz=(blades[:,:2,:].mean(1) if rows==14 else blades[:,0,:]).T
    actual=live(cx+dam[0],cz+dam[2])
    start=sample(B,cx+bank['dam'][0],cz+bank['dam'][2])
    assert np.isfinite(actual).all()
    blades[:,:,1]+=(actual-start)[:,None]
    edits.append(name)
save(unit,edits,target/'C02_Dam.glb')
# Indexed granite is deposited at the original shoreline. Check the
# delta under low points rather than using the top of a boulder as a root.
q=unit.read('Bank_Granite')
a=live(q[:,0]+dam[0],q[:,2]+dam[2])
b=sample(B,q[:,0]+bank['dam'][0],q[:,2]+bank['dam'][2])
print('existing stone contacts: soil deltas',np.quantile(a-b,[0,.05,.5,.95,1.]))
# C02 mapping, navigable grass fork & weir (access all belongs to the
# footpath, not the coast road). Keep the school pool and camp pond separate.
walk=[xp[249].tolist()]
for xx,zz in [(-546.98,-242.17),(-549.28,-243.84),(-550.85,-245.99),(-551.16,-247.95),(-551.53,-249.70),(-552.53,-252.85),(-552.63,-255.89),(-552.15,-258.92),(-551.,-262.),(-551.,-266.)]:
    walk.append([xx,round(float(live(xx,zz)),5),zz])
walk=rel(walk)
crest=rel([[-565.,6.65,-266.],[-551.,6.65,-266.],[-537.,6.65,-266.]])
out=rel([[-537.,6.65,-266.],[-537.,6.65,-266.9],[-533.1,6.725,-266.9],[-523.6,6.725,-266.9],[-522.,6.6,-266.9]])
for site in sites:
    if site['id']=='C02_Dam':
        site['seed_xz']=[site['p'][0],site['p'][2]]
        site['p']=dam.tolist()
groves['seed_pools']=groves['pools'][:]
groves['pools'][0]=pool.tolist()
dump('groves',groves)
dump('places',sites)
walk_label='CapeRoad 249 to the dam'
trip=[(walk_label,walk),('west intake',crest[1::-1]),('full crest',crest),('over spillway to opposite abutment',out)]
trip+=[('return '+label,arr[::-1]) for label,arr in trip[::-1]]
dump('hillside_pbasin',[(label,arr.round(5).tolist()) for label,arr in trip],stage/'tests')
print('access',walk.round(3).tolist())
# Keep legacy regional RNG consumption identical. Suppress stale plants
# inside the resurvey extent, and ground a new seeded woodland separately.
rng=np.random.default_rng(184705)
bank.update(dam=dam.tolist(),pool=pool.tolist(),rim=rim.round(3).tolist(),delta_xyz=delta.tolist(),
            spur=walk[0].tolist(),approach=walk.tolist(),crest=crest.tolist(),spillway=out.tolist(),
            status='P · north forest basin. Placement and trail are a gameplay inference; school pool and camp pond unchanged.')
def spot(source,is_herb=False):
    p=rel(source)
    x,y,z,h=p.T
    # Keep every existing tree outside the earthwork exactly as it was.
    moved=local(p,-231.,-150.,-166.,-85.)
    fresh=sample(new,x[moved],z[moved])
    old=sample(B,x[moved],z[moved])
    y[moved]+=fresh-old
    return p.round(4).tolist()
bank['trees']=spot(bank['trees'])
bank['bracken']=spot(bank['bracken'],True)
def pathdist(x,z):
    d=line_distance(x,z,walk)
    e=line_distance(x,z,crest)
    f=line_distance(x,z,out)
    # East shoulder is a way to approach the actual wet/dry edge.
    t=line_distance(x,z,[[-518.,-257.],[-518.,-270.]])
    return np.minimum.reduce([d,e,f,t])
def clipped(x,z):
    return (x>-611.)&(x<-482.)&(z>-335.5)&(z<-241.)&(roadgap(x,z)>1.3)
def plant_shapes(x,z,oldsite=False):
    if oldsite:
        nearest=np.full_like(x,1.e5)
        for route in ('ReservoirWalk','ValleyNorth'):
            line=rel(contract['trails'][route])
            nearest=np.minimum(nearest,line_distance(x,z,line[::3]))
        ring=rel(contract['ring_centerline_xyz'])
        near=ring[(ring[:,0]>-237)&(ring[:,0]<-130)&(ring[:,2]<-154)]
        nearest=np.minimum(nearest,line_distance(x,z,near))
        dist=nearest
        valid=(x>-221.3)&(x<-154.)&(z>-161)&(z<-94.)&(dist>4.)
        # Leave an uneven grass saddle and access through the old site.
        meadow=(x+193-.18*(z+132.)+1.9*np.sin(z*.185))
        gap=abs(meadow)
        valid&=(gap>4.8+.31*np.cos(z*.47))&(np.hypot(x+201,z+109.6)>4.3)
        valid&=(z<np.interp(x,rel(contract['trails']['ReservoirWalk'])[:,0],rel(contract['trails']['ReservoirWalk'])[:,2])-3.42)
    else:
        dist=np.minimum.reduce([roadgap(x,z)-1.18,z+335.,pathdist(x,z)])
        valid=clipped(x,z)&(shore_distance(x,z)>1.31)&(dist>1.95)
        valid&=~((x>-571.)&(x<-520.)&(z>-270.)&(z<-255.))
    return dist,valid
def gradients(x,z,fn):
    a=fn(x,z)
    dx=(fn(x+.36,z)-fn(x-.36,z))/.72
    dz=(fn(x,z+.36)-fn(x,z-.36))/.72
    return a,np.hypot(dx,dz)
def add_wood(oldsite=False):
    box=[-222.,-153.,-163.,-92.] if oldsite else [-610.,-482.5,-334.9,-242.]
    count=3800 if oldsite else 10000
    x=rng.uniform(box[0],box[1],count)
    z=rng.uniform(box[2],box[3],count)
    d,ok=plant_shapes(x,z,oldsite)
    h,gr=gradients(x,z,lambda u,v:sample(new,u,v)) if oldsite else gradients(x,z,live)
    ok&=(h>4.85 if oldsite else h>1.4)&(gr<1.34)&np.isfinite(gr)
    # Sparse understory inside, taller stands on the reverse slopes.
    size=rng.uniform(5.35,10.74,count)
    if oldsite:
        size*=np.where(h<7.2,.73,1.)
    else:
        size*=np.where(shore_distance(x,z)<5.7,.62,1.)
    canopy=ok&(d>2.25+.19*size)
    trees=bank['trees']
    n0=len(trees)
    for j in np.flatnonzero(canopy):
        t=(x[j],h[j],z[j],size[j])
        if any((a-t[0])**2+(b-t[2])**2<(.217*(t[3]+s)+.65)**2 for a,y,b,s in trees):continue
        trees.append([round(float(v),4) for v in t])
    sizes=rng.uniform(.38,1.33,count)*np.maximum(.50,1.-.35*gr)
    layer=ok&(d>1.52+sizes)&(gr<1.22)
    if not oldsite:
        # Soil and reed lips at the near shore; leave a glimpse of the
        # pale bank at water level rather than a solid belt of green.
        layer&=rng.random(count)<(.33+.19*hilltop(x,z))
    else:
        layer&=rng.random(count)<.236
    herbs=bank['bracken']
    n1=len(herbs)
    for j in np.flatnonzero(layer):
        herbs.append([round(float(v),4) for v in (x[j],h[j]-.04,z[j],sizes[j])])
    print('old slope' if oldsite else 'inlet','new trees',len(trees)-n0,'bracken',len(herbs)-n1)
add_wood(True)
add_wood()
dump('school_forest',bank)
# Refit authored north scatter independently of school_forest. Change
# only plants that no longer touch the original soil. Keep the ordering,
# and independent seeds used by other blocks, including the new village.
plants=read('lane_plants')
for key,drop in [('trees',.014),('shrubs',.071),('grass',.014),('rocks',.13)]:
    p=rel(plants[key])
    x,y,z,h=p.T[:4]
    chosen=np.where((x>-611.)&(x<-482.)&(z>-336.)&(z<-240.))[0]
    y0,g0=gradients(x[chosen],z[chosen],live)
    distance=shore_distance(x[chosen],z[chosen])
    path=pathdist(x[chosen],z[chosen])
    safe=(distance>1.01)&(path>1.7+.50*h[chosen])&(g0<1.35)&(y0>1.2)
    safe&=~((x[chosen]>-571.)&(x[chosen]<-520.)&(z[chosen]>-270.)&(z[chosen]<-255.))
    if key=='trees':
        for tx,ty,tz,th in bank['trees']:
            if tx<-478. and tz<-225.:
                safe&=((x[chosen]-tx)**2+(z[chosen]-tz)**2>(.224*(th+h[chosen])+.7)**2)
    # O recording used root offsets of 14/71/130 mm. Keep the exact
    # original entries outside this patch, including preexisting metadata.
    for i,no in enumerate(chosen):
        if not safe[i]:
            # Consume exactly the original RNG stream but skip the whole
            # draw item via a zero site weight at emission (no buried mesh).
            plants[key][no][3]=0.
        else:
            plants[key][no][1]=round(float(y0[i]-drop),5)
    print(key,'in survey',len(chosen),'kept and seated',int(safe.sum()))
dump('lane_plants',plants)
print('dam',dam,'basin',pool,'distance to school center',np.linalg.norm(pool[:2]-[-297.,-146.]))
