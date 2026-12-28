"""Read-only geometry audit of any integrated preview. Never imports game or writes assets."""
from pathlib import Path
import os,sys,json
D=Path(__file__).resolve().parent
assert Path(os.environ['SEAWALL_FIELD_MODULE']).is_file()
os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']='1'
B0=Path(sys.argv[2]).resolve(strict=True)
p=Path(sys.argv[1]).resolve(strict=True); sys.path.insert(0,str(p/'tools'));os.chdir(p)
from pathlib import Path
from ground_sampler import GLB,grid,XS,ZS,sample_field
from seawall_surface import Field,local,inverse,get
import numpy as np
import json
A=Path('assets/village')
def obj(k):return GLB(A/(k+'.glb'))
def data(k):return json.loads((A/(k+'.json')).read_text())
g=obj('CampusEntryGround'); b=obj('SchoolBanks'); gate='GateRoad-col'; bank='SchoolBank-col'
vg=local(g.read(gate)); vb=b.read(bank)
def force(f,v,body,mesh):f.add(mesh,v[body.read(mesh,'indices')]);return f
F=Field(A,'ground SchoolBanks CampusEntryGround')
G=force(Field(A,''),vg,g,gate)
B=force(Field(A,''),vb,b,bank)
Y=Field(A,'ground')
R=lambda x,z:np.stack(np.broadcast_arrays(x,z),axis=-1)
def boundary(v,mm,k,other):
 t=mm.read(k,'indices');e=np.column_stack((t.ravel(),np.roll(t,-1,1).ravel()))
 e=np.sort(e,axis=1)
 e,c=np.unique(e,axis=0,return_counts=True)
 q=e[c==1];a,b=v[q[:,0]],v[q[:,1]];h=(a+b)*.5
 return h,h[:,1]-other(h),q
Grest=Field(A,'ground SchoolBanks')
Brest=Field(A,'ground CampusEntryGround')

A0=B0/'assets/village'
old=Field(A0,'ground SchoolBanks CampusEntryGround')
plugin=False
def candidate(name):
 return GLB(D/'soft'/(name+'.glb')) if plugin else obj(name)
gr=obj('ground');k='IslandGround-col';pp=gr.read(k).copy()
if plugin:
 for row in json.loads((D/'soft/ground-local-delta.json').read_text())['edits']:
  j=row['index']
  assert np.linalg.norm(pp[j]-[row['x'],row['old_y'],row['z']])<1e-4
  pp[j,1]=row['new_y']
cg=candidate('CampusEntryGround');cb=candidate('SchoolBanks');ca=candidate('SchoolApproach');cl=candidate('LowerPoolLane')
cv=local(cg.read(gate))
def sampler(skip=None):
 f=Field(A,'')
 if skip!=k:force(f,pp,gr,k)
 if skip!=gate:force(f,cv,cg,gate)
 for tag in cb.meshes:
  if tag!=skip and tag.endswith('-col'):force(f,cb.read(tag),cb,tag)
 return f
f=sampler()
failed=[]
def ok(label,v):
 if not v:failed.append(label)
for m,key,p0 in [(cg,gate,cv),(cb,bank,cb.read(bank)),(gr,k,pp)]:
 h,d,t=boundary(p0,m,key,sampler(key))
 ix=(h[:,0]>-350)&(h[:,0]<-214)&(h[:,2]>-210)&(h[:,2]<-115)
 print(f'{key} {ix.sum()} local outer edges; airborne over 1mm={sum(d[ix]>.001)} worst gap={max(0,d[ix].max()):.7f}m')
 ok(key,d[ix].max()<.001)
probes=[]
for a,off in [(R(-229.25,np.arange(-177.,-166.,.02)),[.0001,0]),(R(-235.,np.arange(-166.,-156.,.02)),[.0001,0]),(R(np.arange(-235.,-229.24,.02),-166.),[0,.0001]),(R(np.arange(-253.,-250.,.02),-166.),[0,.0001]),(R(-347.,np.arange(-172.,-166.,.02)),[.0001,0])]:
 probes.append(np.abs(f(a+off)-f(a-off)))
print(f'cross seam probes={sum(map(len,probes))} worst={max(np.max(v) for v in probes):.7f}m')
ok('cross-seams',max(np.max(v) for v in probes)<.001)
zz=np.arange(-171.4,-153.,.1)
scale=lambda field0:abs(field0(R(-251.,zz))-field0(R(-250.5,zz))).max()
print(f'Half-metre transverse rise before={scale(old):.4f}m after={scale(f):.4f}m')
ok('unintended ridge',scale(f)<.60)
w=data('campus_pool_wall');chain=np.array(w['chain']);base=np.array(w['bedrock'])
depths=[]
for j,(a,b0) in enumerate(zip(chain[:-1],chain[1:])):
 vec=b0-a;L=np.linalg.norm(vec);tan=vec/L;normal=np.array([-tan[1],tan[0]]);s=np.arange(.02,L,.04)
 pos=a+tan*s[:,None]; y=np.full(len(s),-3.)
 for i in range(8):
  query=pos+normal*(.115*(.157-y)+.034)[:,None]
  y=f(-query+[-297,-146])-26.4
 depths.extend(y-(base[j]+s/L*(base[j+1]-base[j])))
print(f'wall toe profiles={len(depths)} minimum measured exterior burial={min(depths):.4f}m')
ok('toe',min(depths)>.24)
md=obj('AnimeTerrainDressing'); kd='TimberWood'; pd=md.read(kd).copy()
if plugin:
 for r in json.loads((D/'soft/anime-school-delta.json').read_text())['edits']:
  a=r['start'];assert np.linalg.norm(pd[a:a+7].mean(0)-r['root_mean'])<1e-3
  pd[a:a+r['count'],1]+=r['delta_y']
for mm,key,typ in [(ca,'SchoolBark',0),(cl,'ForestBark',1),(md,kd,2)]:
 v=mm.read(key);t=mm.read(key,'indices')
 if typ==0:
  ix=np.flatnonzero((t[:-5,0]==t[4:-1,0])&(t[:-5,0]!=t[5:,0])); starts=t[ix[::2],0];n=7
 elif typ==1:v=local(v);starts=np.arange(0,len(v),300);n=8
 else:v=pd;starts=np.arange(30)*42;n=7
 root=v[starts[:,None]+np.arange(n)];mid=root.mean(1)
 assert len(root)==[189,214,30][typ]
 if typ==2:assert np.all((mid[:,0]>-355)&(mid[:,0]<-320)&(mid[:,2]>=-161)&(mid[:,2]<-104))
 edge=root[:,:,None,:]+(np.roll(root,-1,axis=1)-root)[:,:,None,:]*np.arange(0.,1.,1/16.)[None,None,:,None]
 air=mid[:,1]-f(mid); rim=(edge[:,:,:,1]-f(edge)).max((1,2))
 print(f'{key} groups={len(starts)} centers above floor={sum(air>0)} exposed root rims={sum(rim>0)} max rim gap m={rim.max():.4f}')
 ok(key,np.maximum(air,rim).max()<.0005)
roads=[]
for key in gr.meshes:
 if 'ground' in key.lower() or 'Pond' in key:continue
 roads.append(gr.read(key))
for key in ['route','climb','branch']:roads.append(np.array(data('school_grade')[key]))
for path in data('lower_lane')['paths']:roads.append(local(np.array(path)))
for path in data('school_alleys'):roads.append(np.array(path['points']))
for key in ['ring_centerline_xyz','route_centerline_xyz']:roads.append(np.array(data('terrain_contract')[key]))
q=np.vstack(roads);q=q[(q[:,0]>-361)&(q[:,0]<-212)&(q[:,2]>-212)&(q[:,2]<-100)]
delta=abs(f(q)-old(q))
print(f'local road/edge vertex and waypoint samples={len(q)} heights changed > 1mm={sum(delta>.001)} max m={delta.max():.6f}')
ok('preserve road surface',delta.max()<.001)
print('STATIC ONLY',('FAIL: '+str(failed)) if failed else 'PASS')
sys.exit(1 if failed else 0)
