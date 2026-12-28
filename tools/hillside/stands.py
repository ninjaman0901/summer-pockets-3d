"""J · A permeable wood, not two hedge-walls around the itinerary.

No new floors. Sample collision, keep the clustered overstorey separate from
doors and track edges, use tiny seasonal clearings on the leeward shoulders.
All density choices are authored. They do not assert distances in the film.
"""
from common import *
rng=np.random.default_rng(20261228)
q0=np.vstack([rng.uniform([-272,75],[-149,141],(6100,2)),
              rng.uniform([-244,111],[-184,146],(3800,2)),
              rng.uniform([-242,139],[-195,159],(1900,2)),
              rng.uniform([-274,109],[-242,128],(600,2)),
              rng.uniform([-196,117],[-153,141],(1850,2))])
# Region winds around the mountainside, away from orchards, priory, camp and coast.
x,z=q0.T
inside=((z<121)&(x>-263)&(z>78.-.037*(x+192)))|((z>94)&(z<140)&(x>-245)&(x<-153))|((z>114)&(z<158)&(x>-239)&(x<-197))|((x<-245)&(z>98)&(z<128)&(x>-268))
q=q0[inside];x,z=q.T
f=Field(A,'ground MountainTrail')
cv=gl('KamomeCove',False)
f.add('cove',cv.read('KamomeSolids-colonly')[cv.read('KamomeSolids-colonly','indices')])
h=f(q)
kc=read('kamome_route_waypoints',A)
M=read('mountain_route',A)['centerline']; H=read('hillside_paths',A)['branch']
T=read('terrain_contract',A)['trails']
U=read('woodlane',A)
K=np.array(kc['walk_waypoints'])[:41]
major=[T['ForestPass'],T['ShrineSteps'],U['forest'],U['lane'],M,kc['siding'],kc['store_siding'],K]
minor=[H]+list(kc['glades'].values())
for k in 'soil ridge shoulders'.split():
 legs=read('hillside_'+k,P/'tests')
 minor.extend(l for _,l in legs[:len(legs)//2])
exclude=[]
for r in read('hamlets',A):
 px,py,pz=r['p']
 if -272<px<-132 and 50<pz<160:exclude.append([px,pz])
for site in [[-222.2,152.9],[-222.84,151.66],[-221.25,151.46]]:exclude.append(site)
def nearest(q,c):
 result=np.full(len(q),100000.)
 for pt in c:result=np.minimum(result,(q[:,0]-pt[0])**2+(q[:,1]-pt[1])**2)
 return np.sqrt(result)
def dilate(paths,lim):return np.minimum.reduce([foot(q,np.array(r),lim)[0]for r in paths])
dist=nearest(q,exclude)
main=dilate(major,8.);walk=dilate(minor,6.)
actual=np.array(read('known_roots',D))[:,[0,2]]
from seven_patch import patch
wr('groves',patch(read('groves',A)))
for moved in read('seven',D):
 old=np.array(moved['old'])[::2];new=np.array(moved['new'])[::2]
 actual[lens(actual-old)<.005]=new
existing=np.array(kc['woodland_trunks'])
legacy=np.vstack([actual,existing])
slope=np.maximum.reduce([abs(f(q+np.array([cos(t),sin(t)])*.42)-h) for t in np.arange(0,2*pi,.25*pi)])/.42
band=(abs(h-f(q+[.0,.29]))<.33)&(abs(h-f(q+[.29,.0]))<.33)
hollow=np.sin(.46*x+.17*z+.8*np.cos(.1*x))+.78*np.cos(.29*z-.078*x)+.28*np.sin(.83*z+.14*x)
near=nearest(q,legacy)
# Avoid actual railway buildings and avoid suspended planting on stone berm skirts.
sample=band&(h>4.5)&(h<38)&(slope<.88)&(main>2.55)&(walk>1.995)&(dist>6.5)&(near>3.30)
# No competition from invisible undersoil above the tunnel.
sample&=(x>-245)|(z<116)
sample&=(z<136.)|(x<-191.)
under=np.where(x<-245,4.38,3.84)
pitch=5.03-.54*hollow+.4*np.cos(.91*z)
indices=np.flatnonzero(sample);rng.shuffle(indices)
chosen=np.zeros(len(q),bool)
room=np.minimum(near+1.25,1e3)
for i in indices:
 if room[i]<pitch[i]:continue
 chosen[i]=True
 room=np.minimum(room,np.hypot(x-x[i],z-z[i]))
valid=np.flatnonzero(chosen)
trees=[]
for i in valid:
 u=float(rng.uniform(.0,1.));v=float(rng.uniform(0,1))
 # Daylight at eye height, with high vegetal ceilings above the lower
 # saddle and a second broken rim behind the first exposed sleepers.
 high=8.46+u*4.96+max(0.,min(1.,(19.-h[i])/11.))*1.4
 if abs(x[i]+209)<9.9 and z[i]>133:high+=2.4
 span=high*(.57+.19*v)
 trees.append([x[i],h[i],z[i],high,span,int(rng.integers(0,5)),rng.uniform(0,2*pi)])
print('potential sites',sum(sample),'dappled canopies',len(trees),'root heights',detail(h[valid]))
# A distinct stroke layer at ankle/knee height, grouped by aspect rather
# than identical solitary grass cards dotting the centre of the paths.
d2=np.minimum(room,near)
sample=band&(h>4.9)&(h<38)&(slope<.92)&(main>1.86)&(walk>1.08)&(dist>4.56)&(d2>.28)
sample&=(x>-247)|(z<115)
sample&=(z<136.)|(x<-191.)
sample&=(hollow>-.82)|(rng.random(len(x))>.77)
patch=(np.abs(main-2.85)<1.0)|(np.abs(walk-1.83)<.97)|(d2<2.22)|(hollow>.5)
sample=sample&(patch | (rng.random(len(q))>.80))
ids=np.flatnonzero(sample);rng.shuffle(ids)
room=np.full(len(q),1000.)
fronds=[]
for i in ids:
 if room[i]<1.57-.49*min(1.,max(0.,hollow[i])):continue
 room=np.minimum(room,np.hypot(x-x[i],z-z[i]))
 u=float(rng.random());v=float(rng.random());ht=.29+.52*u
 if main[i]>2.56 and walk[i]>2.16 and v<.16:
  mode=2;ht=ht*1.11+.146
 elif v<.535:mode=0
 else:mode=1
 fronds.append([x[i],h[i]-.045,z[i],ht,float(rng.uniform(0,2*pi)),mode,v])
# Bring the same family of slender sedge and star fern to the lighthouse
# forest. Small swathes only; preserve the window onto the sea and the tower.
cape_grnd=Field(A,'ground')
f_rows=[]
for i,row in enumerate(read('cape_glens',A)['brush']):
 if i%3==0:continue
 x0,y0,z0,ht,ang,mode=row
 tx,tz=x0+.24*cos(ang),z0+.27*sin(ang);ty=cape_grnd(np.array([tx,tz]))
 if abs(ty-y0)>.22:continue
 f_rows.append([tx,ty-.049,tz,min(.61,.29+ht*.31),ang+.96,i%2,rng.random()])
print('herbs',len(fronds),np.bincount(np.array(fronds)[:,5].astype(int)),len(f_rows))
for a0 in trees:
 if abs(a0[0]+219.41785)<.001 and abs(a0[2]-127.14584)<.001:a0[-1]=1.91986
wr('hillside_groves',dict(upper=put(trees),sprays=put(fronds+f_rows)))
wr('plantbeds',dict(accepted_lots=len(trees),ankle=len(fronds),secondary=len(f_rows),min_to_existing=round(float(near[valid].min()),5),min_to_paths=round(float(main[valid].min()),5),min_to_cuts=round(float(walk[valid].min()),5),radius_gradient=detail(slope[valid])),W)
