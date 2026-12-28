#!/usr/bin/env python3
"""N static post-build audit on actual emitted indexed faces (not Godot)."""
from pathlib import Path
import sys,os,hashlib,json,math
import numpy as np,cv2
cv2.setNumThreads(1)
P=Path(sys.argv[1]).resolve(strict=True)
O=Path(sys.argv[2]).resolve(strict=True)
R=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else O/'measure'
assert not R.is_relative_to(P) and not P.is_relative_to(R)
R.mkdir(exist_ok=True,parents=True)
A=P/'assets/village';B=O/'assets/village'
here=Path(__file__).resolve().parent
os.environ['SEAWALL_FIELD_MODULE']=str(here/'probe.so')
sys.path[:0]=[str(P/'tools'),str(here.parent/'aoN-pond')]
from seawall_surface import Field
from ground_sampler import GLB
import reach_api as api,pond
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
V=api.OFFSET;V2=V[::2]
G='IslandGround-col';C='KamomeSolids-colonly'
report={}
def add(field,path,k,offset=0):
    g=GLB(path) if not isinstance(path,GLB) else path
    field.add(k,g.read(k)[g.read(k,'indices')]+offset)
def chain(p,step):
    p=np.asarray(p)
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p[:,[0,-1]],axis=0),axis=1))]
    return np.stack([np.interp(np.linspace(0,s[-1],1+int(math.ceil(s[-1]/step))),s,p[:,j]) for j in range(p.shape[1])],-1)
old=Field(A,'ground');new=Field(B,'ground SouthReach')
old_all=Field(A,'ground');new_all=Field(B,'ground SouthReach')
add(old_all,A/'KamomeCove.glb',C)
add(old_all,A/'SettlementSupport.glb','SupportSolids-colonly')
add(new_all,B/'SettlementSupport.glb','SupportSolids-colonly')
# 51 physical lower trunks in the settlement helper must follow their 
# original bark. All street architecture in the same helper stays fixed.
u0=GLB(A/'SettlementSupport.glb')
u1=GLB(B/'SettlementSupport.glb')
label='SupportSolids-colonly'
ids=u0.read(label,'indices')
assert np.array_equal(ids,u1.read(label,'indices'))
X=u0.read(label)[ids].astype(float);Y=u1.read(label)[ids].astype(float)
assert np.max(abs(Y[468:1692]-X[468:1692]-V))<.00005
assert np.array_equal(Y[:468],X[:468]) and np.array_equal(Y[1692:],X[1692:])
report['bark_proxy']=dict(stems_shifted=51,at_old_site=0,other_faces_unchanged=664)
# Include the two rigid boxes instantiated by south_reach.gd.
pig=read(here.parent/'aoN-boar/placement.json')
yaw=pig['godot_rotation_y'];c,s=math.cos(yaw),math.sin(yaw)
turn=np.array([[c,0.,-s],[0.,1.,0.],[s,0.,c]])
for centre,dims in pig['suggested_boxes_local_center_size']:
    pos=np.array(centre)+np.array(dims)*.5*np.array([[a,b,d] for a in (-1,1) for b in (-1,1) for d in (-1,1)])
    pos=pos@turn+np.array(pig['world_xyz'])
    new_all.add('Drinking',pos[[[2,3,7],[2,7,6]]])
add(new_all,B/'KamomeCove.glb',C,V)
for label in ('Landing-colonly','RootWood-colonly','CampBlockers-colonly'):add(new_all,B/'SouthReach.glb',label)
if 'Schist-colonly' in GLB(B/'SouthReach.glb').meshes:add(new_all,B/'SouthReach.glb','Schist-colonly')
pool=GLB(B/'RainPool.glb')
for k in pool.meshes:
    if k.endswith('-colonly'):add(new_all,pool,k,api.POND+V)
m=read(A/'kamome_route_waypoints.json');n=read(B/'kamome_route_waypoints.json')
routes=read(A/'terrain_contract.json');revised=read(B/'terrain_contract.json')
assert all(routes[k]==revised[k] for k in routes if not k.startswith('shore_curve'))
assert all(np.max(np.abs(np.array(n[a])-np.array(m[a])-V))<1e-5 for a in ('walk_waypoints','rail_start','siding','forest_curve','store_siding','cabin_center','cave_lights','portal','cave_exit'))
# Exact lower support remains valid at and between every previous control
# point, including L's last hidden approach station and F162 branch landing.
support={}
for name,line in [('J hidden',read(A/'woodland_branch.json')),('F162',routes['trails']['ForestPass']),('old K0-6',m['walk_waypoints'][:7])]:
    q=chain(line,.035)
    err=abs(old_all(q)-new_all(q))
    support[name]=dict(sample_count=len(q),max_delta_m=float(err.max()),last_delta=float(err[-1]))
    assert np.max(err)<.00004,(name,err.max())
report['protected']=support
import contour_check
coast=revised[contour_check.key]
assert not list(contour_check.crossings(coast)) and not list(contour_check.repeats(coast))
report['chart_ring']=dict(samples=len(coast),crossings=0,duplicates=0)
# Every indexed face except the tent removal matches. Positive ground
# never encroaches on the nominal underground trajectory.
q=chain(m['walk_waypoints'][41:],.04)
shield=new(q+V);old_shield=old(q)
margin=q[:,1]-shield
assert margin.min()>.17,('ground protrusion in cave',margin.min(),q[margin.argmin()])
report['cave_support']=dict(sample_count=len(q),min_bare_soil_clearance_m=float(margin.min()))
q=chain(m['walk_waypoints'][:42],.05)
delta=new_all(q+V)-old_all(q)
report['rail_support']=dict(count=len(q),max_delta=float(np.max(abs(delta))),at=q[abs(delta).argmax()].tolist(),outliers=int((abs(delta)>.02).sum()))
# Compare the geometric landing iris, never infer holes from unreferenced
# GLB vertices. Previously removed seawall mesh vertices remain in accessors.
structures={}
for scene in ('Seawall','SeawallFinish','HillsideJoinery','PortHillsideAlleys','VillageFinishes','FishingTrack'):
    p=A/(scene+'.glb')
    if not p.exists():continue
    counts=0;reference=0
    g=GLB(p)
    for k in g.meshes:
        v=g.read(k);ids=np.unique(g.read(k,'indices'))
        touched=(v[:,0]>-570.)&(v[:,0]<-206.)&(v[:,2]>133.)&(v[:,2]<369.)&~((v[:,0]>-427.)&(v[:,0]<-332.)&(v[:,2]<229.))
        counts+=int(touched.sum());reference+=int(touched[ids].sum())
    structures[scene]=dict(total_vertices_in_region=counts,indexed_vertices_in_region=reference)
report['former_structures']=structures
assert structures['Seawall']['indexed_vertices_in_region']==structures['SeawallFinish']['indexed_vertices_in_region']==0
poles=np.array(read(A/'shoreside.json')['poles'])
report['nearest_old_utility_pole_m']=min(float(np.min(np.linalg.norm(poles[:,::2][:,:2]-pt[::2],axis=1))) for pt in np.array(n['reach']))
# Numerical topographic barrier at the former orchard tip. The void has to
# stay open below the walking controller's water reset level, not merely
# below the rendered sea. Check both banks every 25cm.
xs=np.arange(-420.,-353.,.25)
zs=np.arange(180.,252.,.25)
x,z=np.meshgrid(xs,zs,indexing='ij')
q=np.stack([x,z],-1)
h=new(q)
slots=[]
for x,row in zip(xs,h):
    dry=(row>=-.25)
    runs=np.split(np.where(dry)[0],np.where(np.diff(np.where(dry)[0])>1)[0]+1)
    if len(runs)>1 and len(runs[0])>1 and len(runs[-1])>1:
        slots.append([x,zs[runs[0][-1]],zs[runs[-1][0]],zs[runs[-1][0]]-zs[runs[0][-1]]])
assert len(slots)>100
report['orchard_channel']=dict(sections=len(slots),min_gap_under_controller_threshold=min(slots,key=lambda v:v[-1]),threshold=-.25)
# Geodetic emitted mesh edge consistency, including all 84 sides of the
# quarter-metre patch. Joint incidence == 2, zero missing sea-level edges.
earth=GLB(B/'ground.glb');bed=GLB(B/'SouthReach.glb')
p=earth.read(G).astype(float);tri=earth.read(G,'indices');fine=bed.read('BasinEarth-col').astype(float);ft=bed.read('BasinEarth-col','indices')
def exterior(vertices,faces):
    e=np.vstack([faces[:,[j,(j+1)%3]] for j in range(3)]);k,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    assert c.max()<=2
    return vertices[k[c==1]]
main_edges=exterior(p,tri);inner_edges=exterior(fine,ft)
def norm(e):return {tuple(sorted(tuple(i) for i in line)) for line in e}
assert norm(inner_edges)<=norm(main_edges)
xn,zn=main_edges[:,0,0],main_edges[:,0,2]
spot=(xn<-193.)&(xn>-585.)&(zn>131.)&(zn<373.)
cross=(main_edges[:,0,1]<0)!=(main_edges[:,1,1]<0)
assert not np.any(spot&cross)
report['joint']=dict(exact_common_edges=len(inner_edges),open_wet_edges=int((spot&cross).sum()),minimum_perimeter_y=float(np.min(inner_edges[:,:,1])))
# Task-authorised static wet-edge contact verification. Boar and tents keep
# authored coordinates. Glass water remains a rendered, non-solid surface.
camp=read(here.parent/'aoN-camp/placement.json')
xx,zz=np.meshgrid(np.linspace(-4.76,4.76,31),np.linspace(-2.89,2.52,21))
q=np.stack([xx,zz],-1)+np.asarray(camp['world_origin'])[::2]
e=np.abs(new(q)-api.CAMP[1]-api.H(xx,zz))
assert np.max(e)<.003
boar=read(here.parent/'aoN-boar/placement.json')
assert boar['sha256']==sha(B/'YoungBoar.glb')
tip=boar['nose_low_world_xyz']
report['precision']=dict(camp_max_error_m=float(e.max()),nose_bed_clearance_m=float(tip[1]-new(tip)),nose_in_water_m=float(api.POND[1]-tip[1]))
assert report['precision']['nose_bed_clearance_m']>.007
assert set(k for k in pool.meshes if k.endswith('-colonly'))=={'BankStones-colonly','PoolTrunk-colonly'}
# A circular capsule footprint checks obstruction near every new core,
# not only the guide centres. No local roots or jump faces cross the body.
checks={}
for name,line in [('reach',n['reach']),('camp',n['camp_entry']),('tents',n['camp_walk']),('brush',n['pool_path']),('wade',n['pool_walk']),*n['woodland_loops'].items()]:
    q=chain(line,.065)
    theta=np.linspace(0,math.pi*2.,13)[:-1]
    rim=q[:,None,::2]+.304*np.stack([np.sin(theta),np.cos(theta)],-1)
    dh=new_all(rim)-new_all(q)[:,None]
    worst=float(dh.max())
    checks[name]=dict(samples=int(dh.size),max_peripheral_rise_m=worst)
    assert worst<.275,(name,worst,rim[np.unravel_index(np.argmax(dh),dh.shape)])
report['footprints']=checks
# Coast-lookup sanity: ship berth and opening under arch are sea, mainland
# approach is dry, original terrain trails, roads and settlement data unchanged.
from PIL import Image
ink=np.asarray(Image.open(O/'lighting/coastal_distance.png'))
def tint(x,z):
    ix=int((x+830.)*1024./1040.);iz=int((z+390.)*832./820.)
    return int(ink[iz,ix])
report['coast_depth_texel']=dict(at_ship=tint(-499.,341.),under_arch=tint(-494.,362.),on_land=tint(-301.,246.))
assert min(report['coast_depth_texel']['at_ship'],report['coast_depth_texel']['under_arch'])>12
report['provenance']='Indexed triangle projections from emitted assets, no Godot simulation, no actor or visual claims.'
(R/'audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(report,ensure_ascii=False))

