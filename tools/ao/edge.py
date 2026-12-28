"""Scatter rooted layers in the whole perimeter, including lower tiers beyond the lip.
Collisions are only the stems. Keep a continuous clearing around the citron tree."""
from layout import *
f=Field(A,'ground MountainTrail')
def plant():
 data=read('ao_woods',A)
 route=read('mountain_route',A)
 # Explicitly preserve free passage of the two off-tread checks, not by a second route,
 # but with an ordinary separation from standing wood and thorny brush.
 clear=np.vstack([np.asarray(s[1])[::3] for s in read('hillside_ao',P/'tests') if 'without a path' in s[0]])
 xprev=np.asarray(data['stems'])[:,[0,2]].tolist()
 rng=np.random.default_rng(175387);u=rng.uniform
 # Planting boundary follows contours projected from the margin, not walking line.
 def seed(n,band=0.):
  t=u(-148.85,-46.72,n)
  z=97.23+1.18*np.sin(t*.16)+.94*np.cos(t*.45)+1.8*sm(-83.,-69.,t)
  zz=123.52+.81*np.sin(.157*t+1.3)+1.01*np.cos(.29*t)
  x,z=np.vstack([np.c_[t,z+u(-3.9,2.35,n)],np.c_[t,zz+u(-2.36,2.9,n)],
   np.c_[u(-58.,-50.,n//4),u(101,122,n//4)],np.c_[u(-143.,-127.6,n//3),u(105.,128.,n//3)],
   np.c_[u(-151.,-129.,n//3),u(134.1,139.55,n//3)],np.c_[u(-135.,-125.,n//5),u(129.8,139.6,n//5)]]).T
  q=np.c_[x,z]; y=f(q)
  hs=norm(np.stack([f(q+[dx,dz])-f(q-[dx,dz]) for dx,dz in [(.27,0),(0,.27)]],1))/.54
  gr=foot(x,z,gray,8.4)[0];bb=foot(x,z,branch,4.9)[0]
  cf=foot(x,z,clear[:170],4.)[0];cg=foot(x,z,clear[170:],4.)[0]
  cf=np.minimum(cf,cg)
  # Skip close quarters contact with the old stone-spring, entries and the pole crossing.
  ok=(y>23.)&(gr>2.0+band)&(bb>1.41+band)&(cf>.9+band)&(hs<2.2)&~((x> -121.)&(x< -88.)&(z>126.2))
  ok &= ~((x<-144.4)&(z>118)&(z<133))
  k=rng.permutation(np.flatnonzero(ok))
  return np.stack([x,y,z,hs,gr,bb,cf],1)[k]
 for x,y,z,s,g,b,c in seed(760,.24):
  p=np.array([x,z])
  if np.min(norm(np.asarray(xprev)-p))<u(2.12,3.45):continue
  if norm(p-np.array([-136.13,128.70]))<2.8:continue
  xprev.append(p.tolist())
  h=u(6.15,10.21);h+=.61*min(max(41.8-y,0),9.)
  if g<4.7:h*=.79
  span=h*u(.69,.97)
  data['upper'].append([x,y-.04-s*.144,z,h,span,int(rng.integers(5)),u(0,math.tau)])
  data['stems'].append([x,y,z,min(.22,h*.017)])
 # Growth and contact based on both small clusters and larger occluding bodies.
 brush=[];ac=[]
 for x,y,z,s,g,b,c in seed(2600,0.):
  p=np.array([x,z]);r=u(.8,2.86) 
  if len(ac)>0 and np.min(norm(np.asarray(ac)-p))<r*.54:continue
  if z<102. and y<40.:r+=min(1.85,(40.-y)*.53)
  r=min((g-1.48)*1.11,(b-.95)*1.03,(c-.55)*1.49,r)
  if r<.60:continue
  if norm(p-np.array([-136.13,128.70]))<1.85:continue
  ac.append(p.tolist())
  for j in range(1 if r<1.04 else 2):
   mul=(1. if j==0 else .77)
   brush.append([x,y+.19*r*mul,z,r*mul*.965,r*mul*u(1.32,1.77),u(0,math.tau)])
 # Patchier and taller sprigs, not painted flecks all the way to the horizon.
 sprays=np.array(data['sprays'])
 x,y,z=sprays[:,:3].T
 v=sm(2.1,-4.,meadow(x,z));t=.63+.31*np.sin(.77*x-.6*z)+.29*np.sin(.26*x+.341*z)
 sprays[:,3]*=1.+v*(.28+t*.73)
 fromg=norm(np.c_[x,z]-xz(shrine))
 sprays[:,3]*=mix(.24,1.,sm(.9,2.7,fromg))
 data['sprays']=sprays.round(4)
 for k in ['upper','stems']:data[k]=np.asarray(data[k]).round(4)
 data['bushes']=np.asarray(brush).round(4)
 print('Trees',len(data['upper']),'brush',len(brush))
 write('ao_woods',data)
 # Baked weight of overhead cover with local contact and crisp fern penumbrae.
 x,z=np.meshgrid(np.linspace(-160.,-32.,1024),np.linspace(84.,148.,512))
 dark=np.zeros_like(x);shade=dark.copy();root=dark.copy()
 for a,d,rad,r in [*[(r[0],r[2],r[4]*.49,.82) for r in data['upper']],(-96.5,110.85,4.,.96),(-136.13,128.7,3.6,.88)]:
  cut=np.s_[int(np.clip((d-rad*2-84.)*8,0,512)):int(np.clip((d+rad*2-84.)*8,0,512)),int(max(0,(a-rad*2+160.)*8)):int(min(1024,(a+rad*2+160.)*8))]
  dx=x[cut]-a;dz=z[cut]-d
  weight=np.exp(-((dx+rad*.11)**2+(dz-rad*.17)**2)*1.18/rad**2)*r
  shade[cut]+=weight
  root[cut]=np.maximum(root[cut],np.exp(-(dx*dx+dz*dz)*1.85))
 noise=sum(cv2.resize(u(0.,1.,(h,h*2)),(1024,512),interpolation=cv2.INTER_CUBIC)*w for h,w in [(21,.43),(64,.31),(152,.21),(391,.05)])
 dark=np.clip(.145*shade+.31*sm(0.,1.52,shade)*sm(.23,.53,noise),0,1)
 light=u(0.,1.,dark.shape)
 shade=np.dstack([dark,root,noise,light])
 (P/'lighting/ao_ceiling.dat').write_bytes(np.clip(shade*255,0,255).astype('u1').tobytes())
if __name__=='__main__':plant()
