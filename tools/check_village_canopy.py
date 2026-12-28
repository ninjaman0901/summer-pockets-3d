"""H school housing. Read-only regression over actual assets & walk data.

Run from H root: SEAWALL_FIELD_MODULE=/.../terrain.so python3 -B tools/check_village_canopy.py
Build the temporary sampler as shown in tools/seawall_surface.py.
This is NOT a character/controller test. It checks authored vegetation and
scripted school transforms against the mesh, paths and static load-bearing soil.
Optional --roots is a current H array of [x,y,z,span,height] runtime roots.
"""
from pathlib import Path
import numpy as np
import sys, ast, re, json, argparse
P=Path.cwd(); A=P/'assets/village'
sys.path.insert(0,str(P/'tools'))
from seawall_surface import GLB, Field, local, get
args=argparse.ArgumentParser()
args.add_argument('--roots',type=Path)
args=args.parse_args()
F=Field(A,'ground SchoolBanks CampusEntryGround Seawall')
def obj(name):return GLB(A/(name+'.glb'))
def data(k):return get(A,k)
def read(k):return json.loads(Path(k).read_text())
result={}
# Use the actual town plan. Static house builder is not imported or executed.
def layout(module,key):
 for t in ast.parse((P/'tools'/(module+'.py')).read_text()).body:
  if isinstance(t,(ast.Assign,ast.AugAssign)):
   target=t.target if isinstance(t,ast.AugAssign) else t.targets[0]
   if isinstance(target,ast.Name) and target.id==key:yield from ast.literal_eval(t.value)
def houses():
 for module,key,prefix in [('build_school_approach','homes','Sc'),('build_campus_singlegrade','lots','Lo')]:
  for j,(x,z,w,d,a,*_) in enumerate(layout(module,key)):
   rad=np.deg2rad(a)
   s,c=np.sin(rad),np.cos(rad)
   transform=np.array([[c,s],[-s,c]])
   center=np.array([x,z]) if prefix=='Sc' else local(np.array([x,0,z]))[::2]
   yield prefix+str(j).zfill(2),center,transform,[w/2+.875,d/2+.898]
names,ctr,rot,hf=zip(*houses())
ctr=np.array(ctr);rot=np.array(rot);hf=np.array(hf)
assert len(ctr)==46
result['residences']=len(names)
def guard(xyz):
 p=np.asarray(xyz)[:,::2]
 d=np.abs(np.einsum('nhi,hji->nhj',p[:,None,:]-ctr,rot))-hf
 return (np.linalg.norm(d.clip(0,None),axis=-1)+np.minimum(d.max(-1),0)).min(1)
def sector(p):
 x,z=p[:,0],p[:,2]
 return (x>=-333.) & (x<=-207.) & (z>=-284.5) & (z<=-176.2)
# Prove the chosen horizontal guard includes the real roofs, trim & walls.
ma=obj('SchoolApproach');ml=obj('LowerPoolLane');mc=obj('SeawallFinish')
nwall=0;edge=-999
for m,subnames in ((ma,['HamHomes','HamGlass','HamRidges']),(ml,['HamWood','HamRoof','HamGlass'])):
 for sub in subnames:
  pts=m.read(sub).astype(float)
  if m is ml:pts=local(pts)
  nwall+=len(pts)
  for block in np.array_split(pts,len(pts)//3200+1):
   edge=max(edge,float(guard(block).max()))
assert edge<-.12
result['wall_roof_glass_vertices']=nwall
result['eave_buffer_min_m']=round(-edge,6)
# Runtime school corrections. Position and size of each authored fan are
# in world coordinates, never billboarded. Apply the script's own delta.
code=(P/'scripts/school_trees.gd').read_text()
shift=np.array([float(v) for v in re.search(r'JETTY_SHIFT\s*:?=\s*Vector3\((.*?)\)',code).group(1).split(',')])
def transplant(v):
 q=v.copy()
 mask=np.all((q[:,:3]>[-243.51,3.11,-215.96])&(q[:,:3]<[-240.12,9.52,-212.94]),1)
 q[mask,:3]+=shift
 return q
def cut(v):
 p=v.copy();x,y,z=p[:,:3].T
 def smooth(lo,hi,t):
  t=np.clip((t-lo)/(hi-lo),0,1);return t*t*(3-2*t)
 bank=x+240
 amt=smooth(-253,-248,x)*(1-smooth(-233,-229,x))*(1-smooth(5.17,8.7,abs(z+173.46+.526*bank)))
 amt*=np.maximum(0,y-(22.995-.187*bank))*.715
 amt[(z< -184)|(z> -159)]=0
 p[:,1]-=amt
 if p.shape[1]>=6:p[:,4]*=1.-.218*smooth(.12,2.1,amt)
 return p
caps={}
for k in ['school_green','campus_canopies','campus_crowns','shoreside','anime_terrain_sprays','estuary_brush']:
 a=data(k)
 q=np.asarray(a['sprays'] if k=='shoreside' else a,dtype=float)
 if k in ('school_green','campus_canopies'):q=cut(transplant(q))
 if k=='campus_crowns':q=cut(q)
 if k=='anime_terrain_sprays':q[:,3:6]*=.5
 caps[k]=q
RX,RY=.945,1.198  # upward-rounded fan maxima at radius^2=.251, any yaw.
def radius(q):return np.maximum(q[:,3],q[:,5])*RX
envelopes={}
for k,q in caps.items():
 x,z=q[:,0],q[:,2]
 v=q[(x>-345)&(x<-195)&(z<-163)&(z>-293)]
 d=guard(v[:,:3])-radius(v)
 envelopes[k]={'candidates':len(v),'encroachments':int(sum(d<0)),'min_clearance_m':round(float(d.min()),5)}
 assert (d>=0).all(),(k,v[d<0])
result['foliage_by_stream']=envelopes
# Terminal rings are read back from the actual GLB. Rims sample 16 points
# per edge including corners; the topmost supporting soil must cover them.
def sample(r):
 return (r[:,None]+(np.roll(r,-1,axis=0)-r)[:,None]*np.arange(16)[None,:,None]/16).reshape(-1,3)
def stands():
 name='SchoolBark'; mesh=ma.read(name).astype(float); v=transplant(mesh)
 assert np.sum(v[:,0]!=mesh[:,0])==192
 faces=ma.read(name,'indices')
 starts=faces[np.flatnonzero((faces[:-5,0]==faces[4:-1,0])&(faces[:-5,0]!=faces[5:,0]))[::2],0].astype(int)
 assert len(starts)==189
 for s,e in zip(starts,np.r_[starts[1:],len(v)]):
  if e-s!=192:assert v[s,2]>-169;continue
  yield 'school_green',v[s:e],7,47+np.arange(5)[:,None]*30+np.arange(5)
 a=ml.read('ForestBark').astype(float); v=local(a)
 keep=(a[:,0]>=-68.1)&(a[:,0]<=-43.9)&(a[:,2]>=12.9)&(a[:,2]<=38.1)
 v[keep]=cut(v[keep])
 for group in v.reshape(-1,300,3):
  yield 'campus_crowns',group,8,54+np.arange(7)[:,None]*36+np.arange(6)
 for name in ('Pine_northbay_00','Pine_shopcut_01','Pine_shopcut_02'):
  for group in mc.read(name).astype(float).reshape(-1,96,3):
   yield 'shoreside',group,7,31+np.arange(7)[:,None]*10+np.arange(5)
n=nt=nr=0
maxerr=0.; maxrim=-999.; mingap=999.;seen=set();roots=[]
for src,p,m,t in stands():
 r=p[:m]
 if not sector(r.mean(0)[None])[0]:continue
 roots.append(r.mean(0))
 w=sample(r); gap=w[:,1]-F(w);maxrim=max(maxrim,float(gap.max()))
 b=guard(p);mingap=min(mingap,float(b.min()))
 tips=p[t].mean(1)
 q=caps[src]
 ds=np.linalg.norm(tips[:,None]-q[None,:,:3],axis=2)
 maxerr=max(maxerr,float(ds.min(1).max()))
 seen.update((src,i) for i in ds.argmin(1))
 n+=1;nt+=len(tips);nr+=len(w)
assert 212==n and nt==1350 and nt==len(seen)
assert maxerr<.002 and maxrim<-.02 and mingap>.15,(maxerr,maxrim,mingap)
result['bark']={'stands':n,'tips':nt,'rim_samples':nr,'least_burial_m':round(-maxrim,6),'max_tip_gap_m':round(maxerr,7),'min_wood_guard_m':round(mingap,6)}
# Independently check walkable centerlines. Include actual test tour (not
# separate spawns), the authored alleys and the new XZ wear connectors.
routes=read('tests/home_tour.json')
assert set(names).issubset(routes)
for row in data('school_alleys'):routes['Alley'+str(row['i'])]=row['points']
for i,row in enumerate(data('lower_lane')['paths']):routes['Lower'+str(i)]=local(np.array(row))
for n,link in read('tools/home_approaches_xz.json').items():
 xz=np.asarray(link);routes['Approach'+n]=np.c_[xz[:,0],F(xz),xz[:,1]]
tracks=[];keys=[]
for name,path in routes.items():
 p=np.asarray(path)
 for a,b in zip(p,p[1:]):
  ns=max(2,int(np.ceil(np.linalg.norm(a-b)/.075))+1)
  tracks.append(np.linspace(a,b,ns));keys.extend([name]*ns)
xyz=np.concatenate(tracks);xyz[:,1]=np.maximum(xyz[:,1],F(xyz))
# Conservative vertical cylinder per clump: any disc at 0.05..2.15 m
# must clear 29 cm. This includes the eye at 1.65 m. Broad phase bins by
# route cell for speed, then uses all clumps with overlapping fan radii.
cells=np.floor(xyz[:,::2]/10).astype(int)
nearest=999.;near='';hit=0
batches=np.unique(cells,axis=0)
for cell in batches:
 ix=np.flatnonzero((cells==cell).all(1));s=xyz[ix];x,y,z=s.T
 for k,v in caps.items():
  r=radius(v);mask=(abs(v[:,0]-10*cell[0]-5)<r+7)&(abs(v[:,2]-10*cell[1]-5)<r+7)
  p=v[mask];rr=r[mask]
  if not len(p):continue
  d=np.hypot(p[:,0,None]-x,p[:,2,None]-z)-rr[:,None]
  dy=p[:,1,None]-y
  d[(dy-RY*p[:,4,None]>2.15)|(dy+RY*p[:,4,None]<.05)]=999.
  hit+=int((d<.29).sum())
  if d.min()<nearest:
   i,j=np.unravel_index(d.argmin(),d.shape)
   nearest=float(d[i,j]);near=(keys[ix[j]],k)
assert hit==0,(near,hit,nearest)
result['paths']={'samples':len(xyz),'max_sample_spacing_m':.075,'max_character_height_m':2.15,'character_radius_m':.29,'foliage_hits':hit,'closest_edge_to_axis_m':round(nearest,5),'closest':near}
if args.roots:
 roots=np.asarray(read(args.roots),float)
 assert roots.ndim==2 and roots.shape[1]==5
 x,y,z,w,h=roots.T
 assert not np.any((x==-210.)&((z==-238.)|(z==-234.)))
 area=(x>-345)&(x<-195)&(z<-163)&(z>-293)
 sp=roots[area]; d=guard(sp[:,:3])
 result['runtime']={'roots':len(roots),'regional':len(sp),'root_in_building':int((d<=0).sum()),'excluded_seam_roots_present':0}
 assert all(d>0)
print(json.dumps(result,ensure_ascii=False,indent=2))
