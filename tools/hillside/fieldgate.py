"""A pedestrian breach with closed masonry end stones in the dry wall of JettyLane.
The old street/garden entrance 7m away stays open. No stairs, no curb collision."""
from common import *
g=gl('FishingTrack')
co=np.array([-251.,0.,-248.])
mark=read('branches',D);east=np.asarray(mark['EastBranch'])
new=[[-245.68,-226.64],[-244.18,-223.8],[-243.05,-220.92],[-242.49,-219.12],[-241.81,-217.98],[-241.08,-217.66],[-240.25,-217.47],[-239.25,-217.45],[-238.4,-217.52],[-237.42,-217.71],[-236.73,-217.9]]
f=Field(A,'ground')
trail=drape(resamp(soften(new,1),.47),f)
i0=lens(east[:,::2]-new[0]).argmin();i1=lens(east[:,::2]-new[-1]).argmin()
assert i1>i0 and lens(east[i1,::2]-new[-1])<.001
mark['EastShortcut']=put(trail)
mark['EastBranch']=put(np.vstack([east[:i0],trail,east[i1+1:]]))
wr('branches',mark,D)
ed={}
k='Fieldwalls-colonly';v=g.read(k)+co;ix=g.read(k,'indices')
lo=2*24;hi=4*24;sel=(ix>=lo)&(ix<hi)
assert sel.all(1).sum()==24 and (sel.all(1)==sel.any(1)).all()
trim(g,k,~sel.all(1),ed)
# Extract connected closed elements, not triangle-by-triangle clipping.
def parts(k):
 v=g.read(k).astype(float)+co;ix=g.read(k,'indices')
 alltri=v[ix];r=np.flatnonzero(((abs(alltri[:,:,0]+240)<5.)&(abs(alltri[:,:,2]+217.5)<6.4)).any(1))
 owner={};nextid={}
 for i in r:
  for q in alltri[i]:
   key=tuple(np.round(q,4));j=owner.setdefault(key,i)
   if i!=j:
    nextid.setdefault(i,[]).append(j);nextid.setdefault(j,[]).append(i)
 visited=set()
 for i in r:
  if i in visited:continue
  s=[i];t=[]
  while s:
   j=s.pop()
   if j in visited:continue
   visited.add(j);t.append(j);s+=nextid.get(j,[])
  yield np.array(t),alltri[t].reshape(-1,3)
for k in ['SplitStone','Windbreak','Sedges','WillowWood']:
 ix=g.read(k,'indices'); keep=np.ones(len(ix),bool)
 for tris,pts in parts(k):
  ctr=pts.mean(0);x,y,z=ctr
  if abs(z+217.5)>4 or abs(x+240.3)>3.7 or y>5.3:continue
  d=foot(ctr[None],trail,4)[0][0]
  if k=='SplitStone':
   # Midpoint in the removed dry wall and all three courses.
   clear=len(tris)==70 and -219.03<z< -216.03 and -241.2<x< -239.6
  elif k=='WillowWood':
   clear=d<1.26 and len(tris)<90 and pts[:,1].max()<5.4
  else:clear=d<.96+(.38 if k=='Windbreak' else .0)
  if clear: keep[tris]=False
 print(k,'retired',(~keep).sum(),'faces')
 if (~keep).any():trim(g,k,keep,ed)
save(g,ed)
p=np.array(read('estuary_brush'));x,y,z=p[:,:3].T
clear=(foot(p[:,:3],trail,3)[0]<1.05+.79*np.maximum(p[:,3],p[:,5]))&(y<5.6)
clear|=(x<-239.41)&(x>-241.04)&(z<-216.)&(z>-219.08)&(y<4.79)
wr('estuary_brush',put(p[~clear]))
print("retired adjacent wall moss and under-story",sum(clear))
