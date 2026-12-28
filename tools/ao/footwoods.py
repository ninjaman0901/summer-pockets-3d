"""A stepped secondary-growth bank above the occupied village plots.
The dry walking surface in the opening itself and all roads stay unchanged.
No new paths down this steep natural edge."""
from layout import *
data=read('ao_woods',A)
f=Field(A,'ground MountainTrail')
rng=np.random.default_rng(205436);u=rng.uniform
# Retain identical post-thinning tree plan on the field. Seat plants again at the
# changed north rim, recomputing the actual height on the final triangles.
basefield=Field(Path(os.environ['AOBACK']),'ground MountainTrail') if 'AOBACK' in os.environ else None
for k in ['upper','stems','bushes','sprays']:
 a=np.array(data[k]);sel=a[:,2]<100.
 if basefield:
  q=a[sel][:,[0,2]]
  a[sel,1]+=f(q)-basefield(q)
 data[k]=a.tolist()
home=np.array([r['p'] for r in read('hamlets') if -154<r['p'][0]<-30. and 58<r['p'][2]<93.])
old=np.array(data['stems'])[:,[0,2]].tolist()
q=u([-148.5,82.6],[-43.7,97.8],(3500,2))
x,z=q.T; h=f(q)
grade=norm(np.stack([f(q+[dx,dz])-f(q-[dx,dz]) for dx,dz in [(.23,0),(0,.23)]],1))/.46
normal=1/np.sqrt(1+grade**2)
sites=np.min(norm(q[:,None,:]-xz(home)),1)
clusters=np.cos(x*.19+.34*z)+np.sin(x*.27-z*.41)
avoid=np.minimum(norm(q-[-141,95]),norm(q-[-89,96]))
ok=(h>11.5)&(h<40.7)&(sites>9.1)&(z>83.2)&(normal>.316)&(avoid>1.8)
cand=np.where(ok,normal+.25*clusters+u(-.21,.28,len(x)), -5.)
for i in np.argsort(-cand):
 if not ok[i]:break
 p=q[i];d=norm(np.array(old)-p).min()
 if d < 2.85-.21*clusters[i]+u(.05,.82):continue
 old.append(p.tolist())
 high=u(6.4,10.4)+1.16*clusters[i]
 span=high*u(.72,.96)
 plant=[x[i],h[i]-.045-.11*grade[i],z[i],high,span,int(rng.integers(5)),u(0,6.283)]
 data['upper'].append(plant)
 data['stems'].append([x[i],h[i],z[i],np.clip(high*.017,.105,.32)])
# Mixed climber and shrub masses at the shallow steps, from rock toe to woodland.
br=[]
for i in rng.permutation(np.flatnonzero((h>8.7)&(h<40.)&(sites>7.)&(normal>.25)&(clusters>-.9))):
 if br and norm(np.array(br)-q[i]).min()<u(.75,1.75):continue
 br.append(q[i])
 r=u(1.75,3.6)
 data['bushes'].append([x[i],h[i]-.18,z[i],r*.96,r*1.42,u(0,math.tau)])
print('standing trees',len(data['upper']),'bushes',len(br))
write('ao_woods',{k:np.asarray(v).round(4) for k,v in data.items()})
