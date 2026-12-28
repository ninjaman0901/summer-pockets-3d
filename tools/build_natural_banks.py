"""Rehome the existing reservoir behind one real forested fold. No false facades.

Inputs after build_natural_lanes.py. Preserve the school, old service road,
shoreline, school entrance and the dam itself. Modify the *native* walkable
triangle sheet and flood only its new closed basin. No extra invisible wall.
"""
import os,sys
from merge_natural import *
from ground_sampler import GLB,grid,XS,ZS,sample_field
from reservoir_surface import fitted_reservoir
os.environ.setdefault('SEAWALL_FIELD_MODULE',str(C.parent/'tmp/terrain.so'))
from cape_ribbons import Field,check,save,conform
D=C.parent/'tmp'
dst=D/'banks';dst.mkdir(exist_ok=True)
m=GLB(D/'ground.lanes')
t=read(D/'terrain_contract.lanes')
v=m.read('IslandGround-col');full=grid(v)
def sample(h,x,z):return sample_field(h,XS,ZS,x,z)
def lower(a,b,width=3.1):
    return np.minimum(a,b)-np.maximum(width-abs(a-b),0)**2/(4*width)
def order(x,z):
    return np.asarray([x,z],float)
def rd(x,p):
    a=np.asarray(p)
    if a[0,0]>a[-1,0]:a=a[::-1]
    return np.interp(x,a[:,0],a[:,2])
p=t['trails']['ReservoirWalk']
q=t['ring_centerline_xyz'][840:980]
zr=lambda x:rd(x,p)
zn=lambda x,ref=q:rd(x,ref)
# Moved centre is on the same walk facing north: 46 m east, 8 m north.
delta=np.array([46.,0.,-8.])
dam=np.array([-247.,6.65,-98.])+delta
xc,yc,zc=dam
pool=[-190.4,-136.4,32.9,26.6,-.055,5.5]
sel=(v[:,0]>=-334)&(v[:,0]<=-148)&(v[:,2]>=-176)&(v[:,2]<=-76)
x,y,z=v[sel].T.astype(float)
def radius(x,z):
    u=(x-pool[0])-.049*(z-pool[1])
    w=(z-pool[1])+.047*(x-pool[0])
    # Alternating concave headwaters and small promontories, not a circle.
    u+=1.39*np.sin(z*.275+x*.106)+.49*np.cos(z*.47-x*.037)
    w+=1.07*np.sin(x*.23-z*.048)+.46*np.cos(.45*x+.18*z)
    p=3.14
    return ((abs(u)/pool[2])**p+(abs(w)/pool[3])**p)**(1./p)
def boundary(x,z):
    # Water never overruns the old northern ring or the two quiet exits.
    r=zn(x)
    r=np.where(x< -213.,-183.,r)
    return np.minimum.reduce([x+333.,-x-149.5,z+176.,z-r-4.16,zr(x)-z-2.84])
margin=boundary(x,z)
r=radius(x,z)
depth=(r-1.)*26.
irregular=.46*np.sin(x*.236+z*.23)+.29*np.cos(.41*x+.066*z)-.23*np.cos(.47*z+.05*x)
soil=6.21+.11*np.sin(x*.17-z*.11)+.19*np.cos(.16*x+z*.23)+.15*irregular
# Behind the school: a shallow saddle, then a new long-backed ridge east
# and south, with a lower west arm and a scalloped amphitheatre toward water.
e=np.maximum(0.,x+251.8)
s=np.maximum(0.,z+121.1)
r0=np.hypot(e,s)
seat=25.03-.65*np.cos(r0*.38)+.32*irregular
mass=seat+6.14*np.exp(-((r0-11.2)/6.8)**2)*sm(-323.,-258.,x)+.85*np.sin(x*.119+z*.07)
cross=6.1+np.maximum(0.,-x-220.1)*1.63
south=soil+np.maximum(0.,zr(x)-z-3.9)*1.26
west=soil+np.maximum(0.,x+330.)*1.0
north=soil+np.maximum(0.,z+171.)*1.08
load=lower(lower(south,cross,6.6),lower(west,north,8.),6.)
hill=np.maximum(soil,lower(load,mass,4.86)+irregular*sm(6.,12.,load))
# Keep the lower pockets back from shoulders that must meet the existing
# campus. The actual faces and upper platform of the school do not move.
keep=sm(-160.,-151.,z)*sm(-334.,-329.,x)
beyond=sm(-255.,-234.,x)
hill=np.minimum(hill,np.where(r0<.25,24.22,np.where(r0<3.,24.2+1.8*r0,45.)))
hill=np.maximum(hill,sm(-321.,-308.,x)*sm(-152.,-143.,z)*(26.22-.225*np.minimum(29.,r0))*sm(8.,2.,r0))
hill=np.where((x<-244.) & (z<-161.),np.minimum(20.,hill),hill)
land=hill+(np.maximum(soil,np.minimum(y,14.6))-hill)*sm(-227.,-212.,x)
floor=5.5+np.maximum(-3.7,np.minimum(3.7,depth*.365))
land=land+(floor-land)*(1.-sm(1.0,7.2,depth))
# Do not blend straight from a full-height forest to the water in four
# metres. Follow the fitted shore for the entire eastern escarpment.
run=np.maximum(0.,-x-222.65+.46*irregular)
rake=6.14+1.56*run
caprock=lower(land,rake,sm(1.6,5.,depth)*3.34+.24)
land+=sm(-214.,-228.,x)*sm(-99.,-119.,z)*(caprock-land)
selfmask=np.maximum(keep,beyond)
cover=sm(0.,4.4,margin)*np.maximum(selfmask,sm(-332.,-314.,x)*sm(-123.,-118.,z))
# Leave room for a fully buried skirt even where the north ring runs near
# the far inlet. Outside the service paths not a single vertex is changed.
cover=np.maximum(cover,sm(.15,1.50,margin)*sm(4.8,1.2,depth))
cover*=sm(-323.,-316.,x)
ny=y+cover*(land-y)
# Preserve the exact survey of the old wall cap, approach, waystones and
# chamber footprint on a 2m lattice: translation is an even number of cells.
u=x-xc;w=z-zc
cap=sm(20.5,17.0,abs(u))*sm(-10.,-6.,w)*sm(7.3,3.6,w)
neck=sm(5.8,3.,abs(u+1.36))*sm(-3.3,.4,w)*sm(17.45,16.,w)
old=sample(full,x-delta[0],z-delta[2])
plug=np.maximum(cap,neck)
ny+=plug*(old-ny)
# Back the narrow north and east inlet at least two alternating grid rows from the old walking grade.
berm=sm(-171.,-164.,z)*sm(-149.,-153.,x)*sm(1.64,.995,r)*sm(-219.,-206.,x)
ny=np.maximum(ny,ny+np.maximum(0.,5.874-ny)*berm*sm(2.8,1.5,margin)*sm(.13,1.34,margin))
ny=np.where((x>-220.)&(x< -151.)&(z==-164.)&(r<1.41),np.maximum(ny,5.9),ny)
ny=np.where((x>=-154.)&(z<=-143.),y,ny)
# The original spillway is 11m wide on the right of the dam. Preserve
# a wetted spill channel and its bank exit, not suspended valves.
drain=sm(-186.,-182.4,x)*sm(-170.,-173.1,x)*sm(-117.,-113.6,z)*sm(-107.6,-110.,z)
ny+=drain*(np.minimum(4.77,ny)-ny)
dry_gate=sm(-175.,-173.25,x)*sm(-169.,-171.7,x)*sm(-114.,-112.,z)*sm(-106.,-109.,z)
ny+=dry_gate*(6.6-ny)
# Carry both exposed ends of the spillway into solid, walkable earth.
ny=np.where((x==-184.)&(z>=-112.)&(z<=-108.),6.65,ny)
ny=np.where((x==-174.)&(z>=-112.)&(z<=-110.),6.69,ny)
assert np.isfinite(ny).all()
v[sel,1]=ny.astype('f4')
now=grid(v)
# Recompute exact normal contributions in a 1-ring guard. Ground shape,
# walking collision and waterfront wetness still refer to the same sheet.
n=m.read('IslandGround-col','NORMAL')
c=m.read('IslandGround-col','COLOR_0')
height=(ny-5.9)/18
blend=sm(5.0,19.,ny)
grass=(1-blend[:,None])*np.array([.213,.345,.10])+blend[:,None]*np.array([.112,.232,.076])
diff=sm(.002,.35,abs(ny-y))[:,None]
c[sel,:]+=diff*(grass*(1.+.083*irregular[:,None])-c[sel,:])
ix=m.read('IslandGround-col','indices')
f=ix[sel[ix].any(axis=1)]
ok=sel & (v[:,0]>-332)&(v[:,0]<-150)&(v[:,2]>-176)&(v[:,2]<-76)
a,b,c1=v[f].transpose(1,0,2)
norm=np.cross(b-a,c1-a)
assert np.median(norm[:,1])>0.
normals=np.zeros_like(v)
for i in range(3):np.add.at(normals,f[:,i],norm)
n[ok]=normals[ok]/np.maximum(1.e-5,np.linalg.norm(normals[ok],axis=1,keepdims=True))
# Weld rendered water to the same alternating plan triangles, preserving
# a buried dry skirt around every edge; verify after reimport with physics.
heights={(a,c):b for a,b,c in v[sel]}
verts,faces,colors=fitted_reservoir(heights,XS,ZS,pool)
water=m.meshes['Pond0'];wa=water['attributes']
wp=np.asarray(verts,'<f4')[:,[0,2,1]];wp[:,2]*=-1
patch={wa['POSITION']:wp,wa['NORMAL']:np.tile(np.array([0.,1.,0.],'<f4'),(len(wp),1)),
       wa['COLOR_0']:np.array(colors,'<f4')[:,:3],water['indices']:np.array(faces,m.access(water['indices']).dtype).reshape(-1,1)}
# Re-seat the existing approach: same plan, old elevation delta copied
# without the old parallel water soak, tapers exactly to retained wicket.
rname='ReservoirWalk'
p0=m.read(rname)
rise=p0[:,1]-sample(full,p0[:,0],p0[:,2])
p0[:,1]=sample(now,p0[:,0],p0[:,2])+rise
f=Field(A,'');f.add('ground',v[ix])
if check(f,p0,m.read(rname,'indices'))[:,0].max()>-.0017:patch.update(conform(f,rname,m))
for row in p:row[1]=round(float(sample(now,row[0],row[2])),4)
for name in ['IslandRingRoad','ValleyRoad','SchoolRoad','ForestPass','SchoolLane','BeachRoad']:
    pp=m.read(name);d=sample(full,pp[:,0],pp[:,2])-sample(now,pp[:,0],pp[:,2])
    assert np.nanmax(abs(d))<.0001,(name,np.nanmax(abs(d)))
g=m.meshes['IslandGround-col']
att=m.doc['accessors'][g['attributes']['POSITION']]
att.update(min=v.min(0).tolist(),max=v.max(0).tolist())
save(m,patch,dst/'ground.glb')
# World data retains the shape's true contour on the map.
groves=read(S/'groves.json.b');groves['pools'][0]=pool
places=read(S/'places.json.b')
for row in places:
    if row['id']=='C02_Dam':row['p']=dam.tolist()
spur=p[np.argmin(abs(np.array(p)[:,0]-xc+1.6))]
print('dam',dam,'spur',spur,'elevation',ny.max())
ang=np.linspace(0,2*np.pi,156,endpoint=False)
def shore(ang):
    d=np.asarray([np.cos(ang),np.sin(ang)]).T
    lo=np.full(len(d),.4);hi=np.full(len(d),62.)
    # Avoid another depression beyond the bank. Locate the first crossing.
    pts=pool[:2]+np.arange(2,60,.4)[:,None,None]*d[None,:,:]
    wet=sample(now,pts[...,0],pts[...,1])>=5.5
    i=np.argmax(wet,axis=0)
    assert np.all(i>0)
    hi=2.+.4*i;lo=hi-.4
    for _ in range(12):
        r=(lo+hi)/2;p=pool[:2]+r[:,None]*d
        dry=sample(now,p[:,0],p[:,1])>5.5
        hi=np.where(dry,r,hi);lo=np.where(dry,lo,r)
    return pool[:2]+hi[:,None]*d
waterline=shore(ang)
# Visual bank geometry in C02 extends many metres beyond the model pad.
# Resettle it about the REAL inlet rather than allowing old granite/reeds
# to hang over roads after the move. Dam solids/collision remain unscaled.
d=GLB(S/'C02_Dam.glb.b')
for name in ('Reed_Clusters','Iris_Clumps','Bank_Granite'):
    q=d.read(name)
    # IDs are imported in non-interleaved runs. Preserve every rock, blade
    # and blossom as a rigid body, without stretching the side of the dam.
    faces=d.read(name,'indices').astype(int)
    ext=np.maximum.accumulate(faces.max(1))
    rem=np.minimum.accumulate(faces.min(1)[::-1])[::-1]
    cuts=ext[:-1][ext[:-1]<rem[1:]]+1
    if name=='Reed_Clusters':
        assert len(q)%14==0
        blades=q.reshape(-1,14,3)
        roots=blades[:,:2,:].mean(1)
        cuts=(np.where((abs(np.diff(roots[:,1]))>.00001)|(np.linalg.norm(np.diff(roots,axis=0),axis=1)>.26))[0]+1)*14
    if name=='Iris_Clumps':
        assert len(q)%432==0
        cuts=np.arange(432,len(q),432)
    owner=np.searchsorted(cuts,np.arange(len(q)),side='right')
    assert np.all(np.ptp(owner[faces],axis=1)==0)
    bounds=np.r_[0,cuts,len(q)]
    centre=np.add.reduceat(q.astype(float),bounds[:-1],axis=0)/np.diff(bounds)[:,None]
    floor_level=np.minimum.reduceat(q[:,1].astype(float),bounds[:-1])
    xx,yy,zz=centre.T
    if name=='Iris_Clumps':xx,yy,zz=q[bounds[:-1]].T
    X=xx+xc;Z=zz+zc
    original=np.stack([xx/66.,(zz+24.+.182*xx)/18.],axis=1)
    phi=np.arctan2(original[:,1],original[:,0])
    xq=np.interp(phi,ang,waterline[:,0],period=np.pi*2)
    zq=np.interp(phi,ang,waterline[:,1],period=np.pi*2)
    keep_dam=(abs(xx)<19.25)&(zz> -8.1)
    # Shift groups wholly; leave the civil parts on the translated dam.
    shift=np.clip((np.linalg.norm(original,axis=1)-1)*15.,-.41,.69)
    xq+=shift*np.cos(phi);zq+=shift*np.sin(phi)
    forbidden=(zq>zc-13.7)&(zq<zc-3.25)&(abs(xq-xc)<17.4)&(~keep_dam)
    # Replant groups landing behind the intake along the unoccupied inlet.
    p0=np.where(xq<xc,2.03+np.mod(xx,1.38)*.61,-.08+np.mod(xx,1.64)*.68)
    xq=np.where(forbidden,np.interp(p0,ang,waterline[:,0],period=np.pi*2),xq)
    zq=np.where(forbidden,np.interp(p0,ang,waterline[:,1],period=np.pi*2),zq)
    move_x=np.where(keep_dam,X,xq)
    move_z=np.where(keep_dam,Z,zq)
    new_floor=sample(now,move_x,move_z)
    delta_y=new_floor-(yc+floor_level)-(.095 if name!='Bank_Granite' else .105+.42*(yy-floor_level))
    delta_y=np.where(keep_dam,0.,delta_y)
    old_xyz=q.copy()
    q+=np.stack([move_x-X,delta_y,move_z-Z],axis=1)[owner]
    def edge(points):return np.linalg.norm(points[faces[:,0]]-points[faces[:,1]],axis=1)
    assert np.max(abs(edge(q)-edge(old_xyz)))<.0001
    p0=d.doc['accessors'][d.meshes[name]['attributes']['POSITION']]
    p0.update(min=q.min(0).tolist(),max=q.max(0).tolist())
    print(name,'max edge',np.max(np.linalg.norm(q[d.read(name,'indices')[:,0]]-q[d.read(name,'indices')[:,1]],axis=1)))
for name,start in [('Waystones',360),('Waystones-colonly',168)]:
    d.read(name)[start:,1]-=.076
grounded={}
for name in d.meshes:
    if name.startswith('Dirt_Approach_'):
        q=d.read(name)
        q[:,1]=sample(now,xc+q[:,0],zc+q[:,2])-yc+.024
    if name in ['Waystones','Waystones-colonly'] or name.startswith('Dirt_Approach_'):
        grounded[d.meshes[name]['attributes']['POSITION']]=d.read(name)
save(d,grounded,dst/'C02_Dam.glb')
# The open spillway lives in a second model, including its valve railings
# and 240 collision vertices. Translate these in lockstep with the dam.
deco=GLB(S/'AnimeTerrainDressing.glb.b')
parts={'Stonework':408,'TerrainDressingSolids-colonly':240,'MetalTrim':1776}
patch={}
def obsolete(x,z):
    return (x>-321)&(x< -151.)&(z>-163.95)&(z<zr(x)-1.9)&((x> -251.6)|(z> -122.))
for key in ['Stonework','MetalTrim','TerrainDressingSolids-colonly','GrassTerrain','TimberWood']:
    pos=deco.read(key);ids=deco.read(key,'indices')
    n=parts.get(key,0)
    at=(pos[:,0]>-230.01)&(pos[:,0]<-218.9)&(pos[:,2]>-106.1)&(pos[:,2]<-101.5)
    if n:assert np.array_equal(np.where(at)[0],np.arange(n))
    pos[:n]+=delta
    # Group true welded islands. Retire obsolete shoreline scatter and its
    # complete triangles rather than stretching old willows across the pond.
    if key in ('GrassTerrain','TimberWood','Stonework'):
        _,renumber=np.unique(np.round(pos,4),axis=0,return_inverse=True)
        renumber=renumber.reshape(-1)
        labels=renumber[ids]
        nodes=np.arange(int(renumber.max())+1)
        for it in range(160):
            curr=nodes[labels]
            low=curr.min(axis=1)
            if np.all(curr==low[:,None]):break
            for atom in labels.T:np.minimum.at(nodes,atom,low)
            nodes=nodes[nodes]
        target=obsolete(pos[:,0],pos[:,2]);target[:n]=False
        move=np.where(target)[0]
        bad=nodes[renumber[move]]
        gone=np.isin(nodes[renumber[ids[:,0]]],bad)
        assert not np.any(gone & (ids<n).any(1))
        kept=ids[~gone]
        print(key,'obsolete planted triangles',gone.sum(),'remain',len(kept))
        if gone.any():
            live,remap=np.unique(kept,return_inverse=True)
            part=deco.meshes[key]
            patch[part['indices']]=remap.reshape(-1,1).astype(ids.dtype)
            for attr,ident in part['attributes'].items():patch[ident]=deco.read(key,attr)[live]
    a0=deco.doc['accessors'][deco.meshes[key]['attributes']['POSITION']]
    a0.update(min=pos.min(0).tolist(),max=pos.max(0).tolist())
save(deco,patch,dst/'AnimeTerrainDressing.glb')
sprays=read(S/'anime_terrain_sprays.json.b')
filtered=[r for r in sprays if not obsolete(r[0],r[2])]
dump(dst/'anime_terrain_sprays.json',filtered)
print('moved spillway and collision',parts,'superseded foliage',len(sprays)-len(filtered))
# Independent, fully grounded broadleaf woodland and thickets with no old
# plantings left floating in the moved reservoir footprint.
rng=np.random.default_rng(420021)
xt=rng.uniform(-323,-152,22000);zt=rng.uniform(-162,-80,22000)
h=sample(now,xt,zt)
dx=(sample(now,xt+.7,zt)-sample(now,xt-.7,zt))/1.4
dz=(sample(now,xt,zt+.7)-sample(now,xt,zt-.7))/1.4
slope=np.hypot(dx,dz)
lakeside=(xt>-226.)&(radius(xt,zt)>1.05)&(radius(xt,zt)<1.32)
valid=((xt> -314.)| (zt<-98.))& ((xt>-248.9)|(zt>-118.75)) & (xt< -151.6)& (zt>-159.5) & (h>5.82)
valid&=(zt<zr(xt)-3.7)&(zt>zn(xt)+4.75)&((abs(xt-xc)>20)|(zt<zc-15))
valid&=((xt< -222.7) | lakeside) & (slope<1.88)
valid&=((xt< -273.6)|(xt>-268.4)|(zt> -113.2))
trees=[];shrubs=[]
for a,b,c,g0 in zip(xt[valid],h[valid],zt[valid],slope[valid]):
    h0=rng.uniform(5.65,11.75) if b>9. else rng.uniform(3.8,7.18)
    if any((i-a)**2+(k-c)**2<(.211*(t0+h0)+.35)**2 for i,j,k,t0 in trees):continue
    trees.append([a,b,c,h0])
for a,b,c,g0 in zip(xt[valid][:1935],h[valid][:1935],zt[valid][:1935],slope[valid][:1935]):
    shrubs.append([a,b,c,rng.uniform(.35,1.7 if g0<1.2 else 1.15)])
rec={'trees':np.round(trees,4).tolist(),'bracken':np.round(shrubs,4).tolist(),'rim':waterline.round(3).tolist(),'dam':dam.tolist(),'spur':spur,'delta_xyz':delta.tolist(),'pool':pool,'designer_inference':True}
dump(dst/'school_forest.json',rec)
dump(dst/'groves.json',groves);dump(dst/'places.json',places)
dump(dst/'terrain_contract.json',t)
print('root sites',len(trees),'tangle',len(shrubs),'waterline',waterline.min(0).round(2),waterline.max(0).round(2))
print('highest native point',np.round(v[sel][ny.argmax()],2))
for pos in [[-274,-120.6],[-258,-120.6],[-252.85,-139.8],[-252.85,-152.]]:
    print('gap from',pos,np.min(np.linalg.norm(waterline-pos,axis=1)))
if '--install' in sys.argv:
    import shutil
    for name in ['AnimeTerrainDressing.glb','anime_terrain_sprays.json','school_forest.json','groves.json','places.json','terrain_contract.json','ground.glb','C02_Dam.glb']:
        shutil.copy2(dst/name,A/name)
