from verify import *
m=obj('SchoolApproach');k='HamStones';v=m.read(k);ix=m.read(k,'indices')
sections=ast.parse((P/'tools/build_school_approach.py').read_text())
cross=sum([ast.literal_eval(t.iter) for t in sections.body if isinstance(t,ast.For) and 'ham.path(' in ast.unparse(t) and isinstance(t.iter,ast.List)],[])
from math import dist
for i,(a,b,w) in enumerate(cross):
 n=int(ceil(dist(a,b)/.49))
 u,z=np.subtract(b,a)
 normal=np.array([-z,u])/dist(a,b)
 left=v[ix[:,0],::2];mark=a-.5*w*normal
 # Prior passes shifted the street endpoints, identify starting at street 0 and scan consecutive ribbons.
 if i==0:
  dd=np.linalg.norm(left-mark,axis=1);first=dd.argmin();assert dd[first]<1e-4
 else:
  dd=np.linalg.norm(left-mark,axis=1)
  if dd.min()<1e-4:first=dd.argmin()
 q=v[ix[first:first+n*8]]
 print(i,first,n,'first',q[0,0].round(2),'last',q[-1,-1].round(2))
 first+=n*8
 assert np.linalg.norm(q[0,0,::2]-mark)<8
 r=np.vstack([q[:,0]+(q[:,1]-q[:,0])*(aa/6)+(q[:,2]-q[:,0])*(bb/6) for aa in range(7)for bb in range(7-aa)])
 y=F(r);h=G(r)
 j=(h-y).argmax()
 print('  samples',len(r),'peak delta',round(float((h-y).max()),5),'added contact',np.sum((y<=r[:,1]-.001)&(h>r[:,1]+.001)),'max new intercept',round(float(np.max(np.where(y<=r[:,1],h-r[:,1],0))),4),'at',r[j].round(3),round(y[j],3),round(h[j],3))
