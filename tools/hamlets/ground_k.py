"""Replace the two artificial house mesas and school cut with one triangulated apron.
Terrain and collider share topology. Kept upper shoulder blends with the same GateRoad.
Use the original J checked out read-only as HILL_SOURCE, never a previous K build.
"""
from layout import *
from rig import pack
from build_lane_grade import grid_faces
import cv2
cv2.setNumThreads(1)
def ramp(q):
 x,z=xz(q).T;d=-z
 return np.minimum.reduce([x+330.,-204.-x,d-176.6,265.2-d,(-x-205.)-.62*(d-238.)])
def initial(q):
 x,d=xz(q).T;d=-d
 # Protected pool and side climb are pinned separately, not a steep road bed carved through a plain.
 cols=[-330,-320,-310,-300,-290,-280,-270,-260,-250,-240,-230,-220,-210,-204]
 rows=[177,186,196,203,212,222,232,242,252,262,268]
 h=np.array([
 [21,22,26,26,25,23,22,21,20,19,13,6.7,4.5,4.2],
 [6,11,17,20,22,21,21,20,19,18,13.5,7.6,4.6,4.1],
 [5,6,9.7,13,15.6,18,17.65,17.2,16.1,14.6,10.3,6.9,4.8,4.1],
 [4.9,6.1,7.5,10,12.6,15.1,15.8,15.7,14.9,12.2,9.3,7.4,5.3,4.9],
 [5.2,6,7.6,9.2,11,12.7,13.7,14,13.3,11.6,10,8,6.1,5.3],
 [8.8,7.8,7.6,9,10,11,12.3,12.3,11.3,10.6,9.9,8.2,5.6,4.9],
 [9,7.4,8.1,8.9,9.3,10,10,9.6,9.2,9,8.7,7.4,4.8,3.4],
 [6.8,6,7.9,8,8.1,8.4,8.8,8.4,8.1,7.8,7.6,6,3.5,2.8],
 [6.5,6,6.7,6.85,6.7,6.4,6,6.3,6.5,6.4,6.2,4,2.6,1.3],
 [5.6,5.8,5.1,5,5,4.9,4.8,4.3,4.4,4.8,4.61,3.5,2.1,1.4],
 [5,5,5,5,5,5,4.5,3.5,4,4.2,4,3,2,1]])
 out=np.zeros(len(q))
 for i,row in enumerate(rows):
  w=np.minimum(np.ones_like(d) if i==0 else (d-rows[i-1])/(row-rows[i-1]),np.ones_like(d) if i==len(rows)-1 else (rows[i+1]-d)/(rows[i+1]-row))
  out+=np.interp(x,cols,h[i])*np.clip(w,0,1)
 return out+.12*np.sin(x*.63+d*.21)+.13*np.sin(d*.39+x*.33)
def earthen(q,shape):
 x,z=q.T;d=-z
 orig=bare(q)
 fade=ramp(q);live=fade>0.
 # Preserve school gate and pool apron. In the east, return from a cliff to a gradated, wooded slope.
 blend=sm(1.,9.6,fade)*np.maximum(sm(193.6,201.9,d),sm(-235.6,-224,x)*sm(177.2,185,d))
 blend*=sm(312.,305.,-x)+sm(305.,312.,-x)*sm(241.,235.,d)
 # Left-side pool, buffer and pond retained.
 blend*=sm(10.81,21.8,np.hypot(x+325.,(d-246.2)*1.3))
 y=initial(q); y=y*blend+orig*(1.-blend)
 edge=np.maximum(1.-sm(.17,1.7,fade),sm(.1,0.,blend))
 lane=np.full(len(q),-6.);wt=np.zeros(len(q));value=np.zeros(len(q));distlane=np.full(len(q),999.)
 nearest=np.full(len(q),999.);drain=np.full(len(q),3.4)
 def road(k,r,half,draw=True,stroke=1.0):
  r=np.asarray(r,float);smin=xz(r).min(0)-4.8;smax=xz(r).max(0)+4.8
  js=np.flatnonzero(((q>smin)&(q<smax)).all(1))
  dist,s,g,lat=foot(q[js],r,4.65)
  hwidth=np.broadcast_to(half,dist.shape)
  if k=='trunk':
   hwidth=np.interp(s,[0,6,9,12,18,21,24,29,34,40],[.95,.83,.72,.70,.715,.79,.858,1.0,1.12,1.12])
  if k in ('east','west','willow','stone','pond','trunk'):
   hwidth=hwidth+.035*np.sin(s*.84)+.026*np.sin(s*.57+1.7)
  if k=='brow':hwidth=np.interp(s,[0,9,16,25,37,44,51],[2.1,1.65,1.28,1.05,1.01,.92,.81])
  if k=='side':hwidth=np.interp(s,[0,49,59,65,69,76],[1.16,1.06,.91,.79,.62,.73])
  if k=='third':hwidth=np.where(s<.65,.65,.76)
  rel=dist-hwidth;raw=rel.clip(-1,3)
  if k in ('east','west','stone','trunk','willow','jetty','ring','beach'):
   side=(-1 if k in ('east','jetty','trunk','willow') else 1)
   rr=hwidth if draw else dict(ring=1.235,beach=1.097,jetty=.979)[k]+.042*np.sin(.55*s)
   tx=rr-side*lat
   # Taper the drain away at each junction; turn with the same bend as the front doors.
   cut=np.minimum(s,arc(r)[-1]-s)
   stripe=(cut>.85)&(dist<rr+.45)&(side*lat>0)
   jj=js[stripe];drain[jj]=np.minimum(drain[jj],tx[stripe])
  if draw:lane[js]=np.maximum(lane[js],-rel)
  else:
   # Put the cross street and fishing side lane on the same soil as the fork.
   r0=dict(ring=1.235,beach=1.097,jetty=.979)[k]
   lane[js]=np.maximum(lane[js],r0+.042*np.sin(.55*s)-dist)
  # Near a crest/branch pivot let neighbouring axes agree by distance. Same earth under roof and lane.
  if k in ('side','brow','first','middle','third'):
   # Protect J's court, gate and far western return.
   g=np.where((q[js,1]>-194.65)|(k=='side'),orig[js],g)
  if k in ('trunk',):
   g=np.where(q[js,1]>-195.1,orig[js],g)
  first=sm(.515,.036,rel)*stroke
  cp=first*np.exp(-2.2*(dist/hwidth)**2)
  wt[js]+=cp; value[js]+=g*cp
  nearest[js]=np.minimum(nearest[js],dist)
  distlane[js]=np.minimum(distlane[js],rel)
 for k,r in streets.items():
  road(k,r,radii[k],k not in ('jetty','ring','beach'))
 # Soil under private pads. Fold a shallow gravel strip into a true level pad; no stilted skirts.
 ph=np.zeros(len(q));pw=np.zeros(len(q));pad_edge=np.full(len(q),999.)
 for k,h in homes.items():
  js=np.flatnonzero((abs(q-h['o'])<7).all(1))
  gap=boxdist(q[js],h)
  pad_edge[js]=np.minimum(pad_edge[js],gap)
  weight=sm(.59,.13,gap)
  n=h['n'];u=h['u']
  # Keep the earth under the outer stone lip, slightly higher behind the door.
  target=h['pady']-.072-.003*((q[js]-h['o'])@n)
  ph[js]+=weight*target;pw[js]+=weight
  door=h['door']; p=h['hit'][::2]
  walk=np.array([p,door+n*min(1.37,h['dist']*.62),door])
  rc=np.c_[walk[:,0],np.linspace(h['hit'][1],h['pady']-.061,3),walk[:,1]]
  dd,ss,hh,_=foot(q[js],rc,1.3)
  lane[js]=np.maximum(lane[js],.688-dd)
  own=sm(1.10,.64,dd)*sm(.0,.31,distlane[js])
  ph[js]+=own*hh;pw[js]+=own
 # Impose hard mutual constraints across all houses AND all roads. Fused apron includes the campus and the green banks beyond.
 is_street=sm(.45,-.02,distlane)
 is_street*=sm(.124,.325,pad_edge)
 is_pad=np.clip(pw,0.,1.)
 target=value/np.maximum(wt,1e-10);tw=is_street.copy()
 hp=ph/np.maximum(pw,1e-10)
 hpw=is_pad*(1.-tw);tw+=hpw
 ht=(target*is_street+hp*hpw)/np.maximum(tw,1.e-10)
 fix=sm(.6,2.25,fade)
 joined=y*(1.-tw)+ht*tw
 fixed=np.maximum.reduce([edge,tw,1.-blend])
 lock=np.maximum(tw,edge)
 # Heat solve with anchors on both sides. Every boundary is a real soil surface;
 # uneven bands are retained beyond the compacted walking edges.
 joined=joined*fix+orig*(1.-fix);current=joined.copy().reshape(shape)
 kappa=(.027+.26*edge+.81*lock).clip(0.,1.).reshape(shape)
 for scale,times in [(1.80,5),(.86,7),(.46,9),(.247,10)]:
  for i in range(times):
   smooth=cv2.GaussianBlur(current,(0,0),scale*5)
   current+=(smooth-current)*(1.-kappa)
   current+=(joined.reshape(shape)-current)*kappa
 # Smooth the real earth in the residual spaces between fixed landings.
 # Keep walking centres and stone plinths keyed; the last 30 cm is a soil lip,
 # not a vertical wall disguised as a slope.
 fixpad=sm(.66,.18,pad_edge)
 fixlane=sm(.95,.54,nearest)
 locklast=np.maximum.reduce([fixpad,fixlane,1.-sm(.27,1.6,fade),1.-sm(174.,179.,d)]).reshape(shape)
 source=current.copy()
 for i in range(12):
  delta=cv2.GaussianBlur(current,(0,0),1.80)
  rate=(1.-locklast)*.89
  current=delta*rate+source*(1.-rate)
 y=current.ravel()
 # Protect inherited upper climb inch-for-inch. Short in-ground lap, not a floating path surface.
 y=y*fix+orig*(1.-fix)
 seal=.013*sm(.1,1.5,fade)*(1-sm(1.8,2.75,fade))-.095*(1.-sm(0.,.64,fade))
 y+=seal
 drain=np.where((lane<.46)&(lane<drain+.13),drain,3.4)
 return y,lane,drain
def replate():
 # 20 cm native lattice, no additional visual road or collision ribbon over the new lanes.
 x0=np.arange(-330.,-203.99,.2);z0=-np.arange(176.6,265.21,.2)
 X,Z=np.meshgrid(x0,z0,indexing='ij');q=np.stack([X,Z],axis=2).reshape(-1,2)
 height,lane,drain=earthen(q,X.shape)
 old=bare(q)
 use=(ramp(q)>.0)
 print('Grid:',len(q),use.sum(),'Y rise',detail((height-old)[use]),' low',height[use].min(),flush=True)
 assert np.isfinite(height).all() and min(height[use])>-.2,(q[np.argmin(height[use])],height[use].min())
 v=np.c_[q[:,0],height,q[:,1]]
 tri=grid_faces(X.shape)
 # Coordinates X grow, Z falls: reorder all faces to true up.
 if np.cross(v[tri[0,1]]-v[tri[0,0]],v[tri[0,2]]-v[tri[0,0]])[1]<0:tri=tri[:,::-1]
 tri=tri[(ramp(q)[tri]>=-.002).all(1)]
 active=np.unique(tri);tri=np.searchsorted(active,tri)
 v=v[active];lane=lane[active]
 # Shared normals rebuilt along streets, not separate ribbons.
 pts=v[tri]; areas=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
 assert np.all(areas[:,1]>.0001)
 acc=np.zeros(v.shape)
 for j in range(3):np.add.at(acc,tri[:,j],areas)
 acc/=lens(acc)[:,None]
 bc=np.broadcast_to([.146,.273,.06],v.shape)
 # UV v=4 retains curb distance convention, vary by a few cm for hand-worn edges.
 new=dict(POSITION=inverse(v),NORMAL=acc*[-1,1,-1],COLOR_0=bc,TEXCOORD_0=np.c_[lane.clip(-5.,5.),drain[active]])
 # Remove all superseded GateRoad faces; custom edge remains just under the school apron outside the first metre.
 gg=gl('CampusEntryGround');m='GateRoad-col';ix=gg.read(m,'indices');p=local(gg.read(m))
 gap=ramp(p); keep=~(gap[ix]>.95).all(1)
 prev=ix[keep];ids=np.unique(prev);prev=np.searchsorted(ids,prev)
 oldp=p[ids];sd=ramp(oldp)
 oldp[:,1]-=.12*sm(.14,.97,sd)
 arrays={k:np.concatenate([gg.read(m,k)[ids] if k!='POSITION' else inverse(oldp),a]) for k,a in new.items()}
 indices=np.concatenate([prev,tri+len(ids)])
 pack(gg,A/'CampusEntryGround.glb',{m:(arrays,indices)})
 # Native IslandGround under the replacement, preserving historical vertex lattice for survey tools.
 g=gl('ground');m='IslandGround-col';p=g.read(m);ix=g.read(m,'indices');gap=ramp(p)
 keep=~(gap[ix]>1.20).all(1)
 cut=gap>0.
 # Where the overlay ends, pull remaining reference soil under it; eliminate competing faces at the same height.
 p[cut,1]-=sm(.11,2.6,gap[cut])*.62
 p[gap>3.5,1]=np.minimum(p[gap>3.5,1],-1.6)
 # Remaining base cells flanking the edge must not deviate beyond the authoring footprint.
 msk=gap<2.8
 newix=ix[keep]
 save(g,{g.meshes[m]['indices']:newix.reshape(-1,1).copy()})
 # Old box-like East and West banks are physically gone; retain the separate west approach to the shore, unchanged.
 t=gl('SchoolBanks');pack(t,A/'SchoolBanks.glb',{},('SchoolEastBank-col','SchoolWestBank-col'))
 print('Native remesh', len(prev),'retained gate cells;',len(tri),'new;',sum(~keep),'retired base cells',flush=True)
 return v
def test():
 fn=Field(A,'ground SchoolBanks CampusEntryGround')
 plots={}
 for k,r in streets.items():
  row=resamp(r,.064);y=fn(row);dz=np.diff(y)/lens(np.diff(xz(row),axis=0))
  idx=abs(dz).argmax();error=y-row[:,1];w=resamp(r,.50); h=fn(w)
  plots[k]=put(np.c_[w[:,0],h,w[:,2]])
  print(k,'dy',detail(error),'grad',detail(dz),'worst',put(row[idx]),'h',round(y[idx],3),'max tick',round(float(max(abs(np.diff(y)))),4),flush=True)
 wr('streets',plots,root);wr('homes',poses,root)
 for k,h in homes.items():
  p=np.concatenate([np.linspace(a,b,45) for a,b in zip(h['pad'],np.roll(h['pad'],1,axis=0))])
  y=fn(p)-h['pady']
  if y.max()>.003 or y.min()<-.24:print('pad',k,detail(y))
 return fn
if __name__=='__main__':
 replate();test()
