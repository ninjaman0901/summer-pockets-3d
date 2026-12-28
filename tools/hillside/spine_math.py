"""I preview only: in-memory grade study at world coordinates. No assets saved.
Run in the original I directory with tools on PYTHONPATH and SEAWALL_FIELD_MODULE
set to an external build of tools/seawall_surface.cc. This is not a gameplay test.
calc() returns simulated native+gate height sampler and trial GateRoad XYZ points.
Only values in pp[:,1] change; GateRoad transforms world to local via inverse().
Lo13 offset is world(+1.50,-.14,+.35); all other homes fixed.
"""
from pathlib import Path
import numpy as np,ast,json,math
from seawall_surface import GLB,Field,local,inverse
A=Path('assets/village')
r=json.loads((A/'lower_lane.json').read_text())
g=GLB(A/'CampusEntryGround.glb')
p=local(g.read('GateRoad-col'));t=g.read('GateRoad-col','indices');uv=g.read('GateRoad-col','TEXCOORD_0')
F=Field(A,''); F.add('world',p[t])
def coords(i):
 x,z,w,d,a,*_=lots[i]
 v=math.radians(a-180);u=np.array([math.cos(v),math.sin(v)]); n=np.array([-u[1],u[0]])
 return np.array([-297-x,-146-z]),u,n,w*.5+.46,d*.5+.44
def poly(i):
 o,u,n,a,b=coords(i)
 return np.array([o+u*a*j+n*b*k for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]])
lots=ast.literal_eval(next(h.value for h in ast.parse(Path('tools/build_campus_singlegrade.py').read_text()).body if isinstance(h,ast.Assign) and getattr(h.targets[0],'id','')=='lots'))
def dist(i,xx):
 o,u,n,a,b=coords(i);d=np.asarray(xx)-o
 return np.linalg.norm(np.maximum(0,np.stack([np.abs(d@u)-a,np.abs(d@n)-b],axis=-1)),axis=-1)
ground=GLB(A/'ground.glb')
street=ground.read('IslandRingRoad').reshape(-1,33,3)[:,0].astype(float)
edge=street[(street[:,0]>-327)&(street[:,0]<-218)&(street[:,2]<-176)]
def edgez(x):return np.interp(x,edge[:,0],edge[:,2])
def interp(q,d=.03):
 q=np.array(q,dtype=float)
 lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q[:,[0,-1]],axis=0),axis=1))]
 l=np.linspace(0,lengths[-1],int(lengths[-1]/d)+1)
 return l,np.stack([np.interp(l,lengths,v) for v in q.T],axis=1)
def profile(q,vv):
 v2=vv[:,[0,-1]]
 v0=q[:-1:,[0,-1]]
 a=v2[:,None,:]-v0[None,:,:]
 d=np.diff(q[:,[0,-1]],axis=0)
 w=np.clip((a*d[None,:,:]).sum(2)/(d*d).sum(1),0,1)
 pp=q[:-1]+w[:,:,None]*np.diff(q,axis=0)
 delta=np.linalg.norm(v2[:,None,:]-pp[:,:,[0,-1]],axis=2)
 ii=delta.argmin(1);ji=np.arange(len(vv))
 return delta[ji,ii],pp[ji,ii,1],ii
anchors=json.loads(Path(__file__).with_name('final.json').read_text())
upper2=np.array(anchors['upper_XYZ'])
rv2=np.array(anchors['ramp_XYZ'])
def sm(a,b,x):
 z=np.clip((x-a)/(b-a),0,1);return z*z*(3.-2*z)
def herm(c,step=.15):
 lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c[:,::2],axis=0),axis=1))]
 slope=np.gradient(c,lengths,axis=0)
 xz=slope[:,::2];slope[:,::2]=xz/np.linalg.norm(xz,axis=1)[:,None]
 s=np.linspace(0,lengths[-1],int(lengths[-1]/step)+1)
 j=np.clip(np.searchsorted(lengths,s,side='right')-1,0,len(c)-2)
 h=lengths[j+1]-lengths[j];u=((s-lengths[j])/h)[:,None];h=h[:,None]
 q=(1.-3*u**2+2*u**3)*c[j]+(u-2*u**2+u**3)*h*slope[j]+(3*u**2-2*u**3)*c[j+1]+(u**3-u**2)*h*slope[j+1]
 return q
axis=herm(np.vstack((upper2,rv2[1:])),.085)
def near(q,v):
 sparse=np.vstack((upper2,rv2[1:]))
 rows=[profile(sparse,v[i:i+2048]) for i in range(0,len(v),2048)]
 d,y,b=[np.concatenate(ws) for ws in zip(*rows)]
 low=np.where(d<4.)[0]
 d1=d.copy();y1=y.copy();s1=np.zeros(len(v))
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,::2],axis=0),axis=1))]
 mids=(q[1:,::2]+q[:-1,::2])*.5
 dXZ=np.diff(q[:,::2],axis=0);dY=np.diff(q[:,1],axis=0)
 for idx in range(0,len(low),256):
  ix=low[idx:idx+256]
  w=v[ix,::2]
  segs=np.flatnonzero(((mids>=w.min(0)-4.4)&(mids<=w.max(0)+4.4)).all(1))
  dd=(w[:,None,0]-mids[None,segs,0])**2+(w[:,None,1]-mids[None,segs,1])**2
  j=segs[dd.argmin(1)]
  rel=w-q[j,::2]
  t=np.clip((rel*dXZ[j]).sum(1)/(dXZ[j]**2).sum(1),0,1)
  d1[ix]=np.linalg.norm(rel-t[:,None]*dXZ[j],axis=1)
  y1[ix]=q[j,1]+t*dY[j]
  s1[ix]=s[j]+t*(s[j+1]-s[j])
 return d1,y1,s1
def support(a,move=1.5):
 points=a[:,::2]
 return np.minimum.reduce([dist(i,points-np.array([move,.35] if i==13 else [0,0])) for i in [2,3,7,8,11,12,13]])
lo13_shift=np.array([1.50,-.14,.35])
def calc():
 active0=np.where((p[:,0]>-301)&(p[:,0]<-248)&(p[:,2]<-175)&(p[:,2]>-214))[0]
 a=p[active0].copy()
 x,y,z=a.T
 bone=support(a);d,yy,s=near(axis,a)
 ring=edgez(x)
 core=.783+.225*sm(29.,35.,s)
 width=1.65+1.40*sm(28.,35.,s)
 # Preserve the original side routes at their intersections, preferably only within the camber.
 w=sm(width,core,d)*sm(.045,.22+.1*sm(22.,27.,s),bone)
 # Preserve the visible ring.
 w*=sm(.38,1.3,z-ring)
 w*=1.-sm(-284.,-285.9,x)*sm(-210.12,-210.99,z)
 mid=-188.34+.041*(x+258.05)
 low=-197.49-.036*(x+259.28)
 edge_road=np.minimum.reduce([np.abs(z-mid),np.abs(z-low),np.abs(z+177.5)])
 w*=sm(.0,1.44,edge_road)+(1-sm(.0,1.44,edge_road))*(1.-sm(.025,1.20,d))
 # House grade and old pad shoulder at Lo13.
 dis=dist(13,a[:,::2]-lo13_shift[::2]);roof=16.6377+lo13_shift[1]
 flat=roof-.20+.025*(x+254.6)
 w2=sm(1.25,.24,dis)
 y[:]=y*(1.-w2)+flat*w2
 y[:]=y*(1.-w)+yy*w
 pp=p.copy();pp[active0,1]=y
 es=np.sort(np.c_[t.ravel(),np.roll(t,-1,axis=1).ravel()],axis=1)
 N=1000000
 code=es[:,0].astype('i8')*N+es[:,1]
 u,nc=np.unique(code,return_counts=True);b=u[nc==1]
 rim=np.unique(np.r_[b//N,b%N]);pp[rim,1]=p[rim,1]
 field=Field(A,'ground');field.add('trial',pp[t])
 return field,pp
def report(field,pp,q=axis):
 m,b=interp(q,.05)
 yaw=np.gradient(b[:,::2],axis=0)
 yaw/=np.linalg.norm(yaw,axis=1)[:,None]
 orth=yaw[:,::-1]*[1,-1]
 for f in [0,.27,-.27,.40,-.40,.56,-.56]:
  w=b[:,::2]+orth*f
  h=field(w)
  gg=np.diff(h)/np.linalg.norm(np.diff(w,axis=0),axis=1)
  k=np.argmax(abs(gg))
  print('lateral',f,'dy',round(h[0]-h[-1],3),'hDelta',np.abs(h-b[:,1]).max().round(3),'slope',np.percentile(gg,[0,5,50,95,100]).round(3),'peak',w[k].round(3))
 for k in [2,7,8,11,12,13]:
  pts=poly(k)+(lo13_shift[::2] if k==13 else np.zeros(2))
  w=np.concatenate([np.linspace(a,b,160) for a,b in zip(pts,np.roll(pts,1,axis=0))])
  target=26.4+r['plot_details'][k]['pad'][4]+(lo13_shift[1] if k==13 else 0)
  h=field(w); print('pad',k,'buried~exposure',np.round([target-h.max(),target-h.min()],3))
 for i in range(4):
  w=local(np.array(r['paths'][i]));m,ps=interp(w,.03);h=field(ps);d=h-F(ps);sl=np.diff(h)/np.diff(m)
  print('cross',i,'Ychange',round(np.abs(d).max(),3),'slope',np.min(sl).round(3),np.max(sl).round(3))
def check(pp):
 v=pp[t]
 mn=v.mean(1)
 idx=np.where((mn[:,0]>-300)&(mn[:,0]<-249)&(mn[:,2]<-175)&(mn[:,2]>-214))[0]
 m=mn[idx];d,y,s=near(axis,m)
 use=idx[d<1.55];a=v[use];size=1./3.
 grad=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
 ang=np.degrees(np.arctan2(np.linalg.norm(grad[:,::2],axis=1),grad[:,1]))
 for radius in [.29,.42,.56,.65,.72]:
  ix=np.where(d[d<1.55]<=radius)[0]
  j=ix[np.argmax(ang[ix])]
  print('triangle midpoint',radius,len(ix),np.round(np.percentile(ang[ix],[0,50,95,99,100]),2),mn[use[j]].round(2))
 tri=np.unique(t[use]);dtri=near(axis,pp[tri])[0];glob=np.full(len(pp),100.);glob[tri]=dtri;lo=glob[t[use]].min(1)
 for radius in [.29,.42,.56,.65,.72]:
  ix=np.where(lo<=radius)[0]
  j=ix[np.argmax(ang[ix])]
  print('touch',radius,len(ix),np.round(np.percentile(ang[ix],[0,50,95,99,100]),2),mn[use[j]].round(2))
if __name__=='__main__':
 fld,pp=calc()
 print('native mesh',len(p),'moved Y',np.sum(np.abs(pp[:,1]-p[:,1])>1.e-5))
 print('horizontal travel',np.linalg.norm(np.diff(axis[:,::2],axis=0),axis=1).sum())
 report(fld,pp)
 check(pp)
 for i in (2,7,8,11,12,13):
  d=dist(i,axis[:,::2]-(lo13_shift[::2] if i==13 else np.zeros(2)))
  print('Lo',i,'axis clearance',round(float(d.min()),3))
 v=local(GLB(A/'LowerPoolLane.glb').read('ForestBark')).reshape(-1,300,3)[:,:8,:].mean(1)
 dr=near(axis,v)[0]
 print('roots under radius 1.35',np.where(dr<1.35)[0])
 print('roots under radius 2.50',np.where(dr<2.50)[0])
