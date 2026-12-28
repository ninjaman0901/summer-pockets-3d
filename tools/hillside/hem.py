"""Low mixed understory against the actual upper rail cut; no covering the path."""
from common import *
pp=P/'scripts/main_island.gd';s=pp.read_text()
if 'HillsideStone.glb' not in s:s=s.replace('\t["BankRail",','\t["HillsideStone","res://assets/village/HillsideStone.glb",Vector3.ZERO],\n\t["BankRail",').replace('"GateNeighbors","BankRail"]','"GateNeighbors","BankRail","HillsideStone"]')
pp.write_text(s)
pp=P/'scripts/roadside_dressing.gd';s=pp.read_text()
guard='''		if _mountain.contains(here) and (contact.is_empty() or absf(contact.position.y-here.y)>.09):
			contact=get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(here+Vector3.UP*.13,here-Vector3.UP*.13,1<<17))'''
if guard not in s:s=s.replace('		var contact:=_ground(here)\n		if contact.is_empty()', '		var contact:=_ground(here)\n'+guard+'\n		if contact.is_empty()')
pp.write_text(s)
d=read('hillside_groves',A)
d['upper']=[a for a in d['upper'] if not(-231.2<a[0]<-225.1 and 150.84<a[2]<155.44)]
d['sprays']=[a for a in d['sprays'] if not(-231.2<a[0]<-225.1 and 150.84<a[2]<155.44)]
wr('hillside_groves',d)
# No coincidence between an existing utility cabin and new roots.
g=gl('KamomeCove',False)
f=Field(A,'ground MountainTrail')
f.add('cove',g.read('KamomeSolids-colonly')[g.read('KamomeSolids-colonly','indices')])
s=Field(A,'ground MountainTrail')
for k in ['EarthRock','GrassTerrain']:
 s.add(k,g.read(k)[g.read(k,'indices')])
r=read('kamome_route_waypoints',A);K=np.array(r['walk_waypoints'])
traces=[K[:41],np.asarray(r['store_siding']),np.asarray(r['siding']),np.array(read('hillside_paths',A)['branch'])]
traces.extend([np.asarray(v)for v in r['glades'].values()])
for num in ['shoulders','link']:
 traces.extend([np.array(leg[1]) for leg in read('hillside_'+num,P/'tests')])
# Scallop the low verge with visibly separate plant groups rather than two parallel rows.
rng=np.random.default_rng(24139)
rngpts=rng.uniform([-235.,127.0],[-207.,159.49],(2800,2))
t=foot(rngpts,K[:24],11.);h=f(rngpts);h2=s(rngpts)
dists=np.minimum.reduce([foot(rngpts,j,7.)[0] for j in traces])
x,z=rngpts.T
valid=(dists>2.03)&(abs(h-h2)<.216)&(h>16.)&(t[0]<6.67)&(np.cos(t[1]*.63+np.sign(t[-1]))+.74*np.sin(t[1]*.27)>-.81)
valid&=~((x>-232.)&(x<-224.6)&(z>150.)&(z<155.6))
valid&=(lens(rngpts-[-217.972,133.14])>1.2)
eligible=np.flatnonzero(valid);rng.shuffle(eligible)
room=np.full(len(x),1e4);shrubs=read('kamome_cove_sprays')
before=len(shrubs);count=0
for j in eligible:
 if room[j]<1.22:continue
 room=np.minimum(room,lens(rngpts-rngpts[j]))
 r0=min(2.21+(z[j]>145.)*.544,(dists[j]-1.10)*1.28)*rng.uniform(.66,1.075)
 if z[j]>146. and dists[j]>3.28:r0*=1.27
 count+=1
 plant=rngpts[j];tone=rng.uniform(.695,1.065)
 for t0 in range(3):
  head=rng.uniform(0.,tau);unit=np.array([cos(head),sin(head)]);a=plant+unit*.29*r0*(t0!=0);b=float(f(a))
  if abs(b-h[j])>.47 or abs(b-float(s(a)))>.25:continue
  height=r0*[1.17,.721,.56][t0]*tone
  point=[a[0],b+.247*height,a[1],r0*(.89 if t0==0 else .80),height,r0*.73,head]
  shrubs.append(point)
wr('kamome_cove_sprays',put(shrubs))
print('geranium banks',count,len(shrubs)-before,len(d['upper']))
