from layout import *
import rig,itertools,cv2
from collections import defaultdict
cv2.setNumThreads(1)
def measure():
 F=Field(A,'ground SchoolBanks CampusEntryGround');cloud=defaultdict(list)
 for lo,asset,names in [(False,'SchoolApproach',['HamRidges','HamHomes','HamGlass']),(True,'LowerPoolLane',['HamRoof','HamWood','HamGlass'])]:
  old=gl(asset);new=gl(asset,False)
  for name in names:
   bounds=rig.rigid(old,name,[v for k,v in facades.items() if k.startswith('Lo' if lo else 'Sc')],poses,lo)
   assert np.max(abs(old.read(name)-new.read(name)))<.0001
   for k,(a,b) in bounds.items():
    v=new.read(name)[a:b];cloud[k].append(local(v) if lo else v)
 envelope={k:cv2.convexHull(np.ascontiguousarray(np.vstack(vs)[:,::2],np.float32)).reshape(-1,2) for k,vs in cloud.items()}
 def cast(old):
  out={}
  for k,h in facades.items():
   x,y,z,a=[*h['anchorXYZ'],h['yaw_world_deg']] if old else poses[k]
   u=np.array([cos(radians(a)),sin(radians(a))]);n=u[::-1]*[-1,1]
   o=np.array([x,z]);p=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])*(h['width']*.5+.46,h['depth']*.5+.44)@np.array([u,n])+o
   out[k]=dict(o=o,ang=a,u=u,n=n,w=h['width']*.5,h=h['depth']*.5,pad=p)
  return out
 groups=[list(homes)[:14],list(homes)[14:35],list(homes)[35:]];metrics={}
 for old in [True,False]:
  d=cast(old);ids=list(d);gap=[]
  for a,b in itertools.combinations(groups,2):
   gap.append(min((float(min(boxdist(d[k]['pad'],d[l]).min(),boxdist(d[l]['pad'],d[k]).min())),k,l) for k in a for l in b))
  metrics['J' if old else 'K']={'pads':{k:put(h['pad']) for k,h in d.items()},'gaps':gap}
 overlap=[];mindist=999;closest=None
 for i,j in itertools.combinations(homes,2):
  if lens(homes[i]['o']-homes[j]['o'])>13:continue
  a,b=envelope[i],envelope[j]
  area,u=cv2.intersectConvexConvex(a,b)
  if area>.0001:overlap.append([i,j,area])
  reach=min(min(-cv2.pointPolygonTest(p,tuple(map(float,t)),True) for t in q) for p,q in ((a,b),(b,a)))
  if reach<mindist:mindist=reach;closest=(i,j)
 metrics['model']={'footprints':len(envelope),'projections_intersect':overlap,'min_outline_distance':mindist,'closest':closest}
 print(metrics['model'])
 metrics['clear']=dict()
 for k in ['trunk','east','west','willow']:
  p=resamp(streets[k],.05);d=np.min([boxdist(p,h) for h in homes.values()],0)
  metrics['clear'][k]=dict(max_m=float(d.max()),mean_m=float(d.mean()),farthest=put(p[d.argmax()]))
 delta=np.array([np.linalg.norm(np.array(poses[k])[::2]-np.array(h['anchorXYZ'])[::2]) for k,h in facades.items()])
 metrics['motion']={'major':int((delta>.50).sum()),'minor':int(((delta>.007)&(delta<=.50)).sum()),'fixed':int((delta<.007).sum()),'peak':float(delta.max())}
 r=read('landings',root);metrics['sills']=dict(min_embed=min(v['embed'] for v in r.values()),max_exposed=max(v['exposed'] for v in r.values()),max_intrusion=max(v['intrude'] for v in r.values()),max_up=max(v['crosses'] for v in r.values()))
 print(metrics['motion'],metrics['sills'])
 print(metrics['clear']);wr('site-review',metrics,root)
 return metrics
if __name__=='__main__':measure()
