"""Read-only side-slope refinement on I. Call candidate() for the full floating point ground array.
No projects, maps, models or vegetation are written. Import before using inland.main().
"""
import numpy as np
import contour as c
import numeric as m
def candidate():
 # use local names so calls after a second region do not use its grid
 H=c.step(c.orig+.71*(c.T-c.orig),c.S,c.W,lo=.536,hi=.805,margin=.85,limiter=1.,stiff=.0035,iterations=850)
 A=m.ori.copy()
 ix=np.flatnonzero((m.XS>=-150)&(m.XS<=-48));iz=np.flatnonzero((m.ZS>=204)&(m.ZS<=282))
 A[np.ix_(ix,iz)]=H
 return A
if __name__=='__main__':
 A=candidate();H=A[np.ix_(m.xi,m.zi)];c.quality(H,'candidate ')
 for fn,key in [('groves','trees'),('foothills','copses'),('cape_woods','ferns'),('cape_woods','upper')]:
  B=np.array(m.load(fn)[key]);x,y,z,hv=B[:,:4].T
  d=m.h(A,x,z)-m.h(m.ori,x,z); valid=abs(d)>.01
  print(fn,key,'shift >.01',sum(valid), 'shift >1m',sum(abs(d)>1.))
 for n0,q in [('stair',m.stair),('spur',m.spur),('coast',m.wharf)]+[(k,np.array(r['xyz'])) for k,r in m.wood['qa_walks'].items()]:
  x,y,z=q.T;print(n0,np.nanmax(abs(m.h(m.ori,x,z)-m.h(A,x,z))))
 for fn in ['Seawall','SeawallFinish','CapeWorks','ground']:
  gl=m.GLB(m.p/(fn+'.glb'));mx=0.
  for key in gl.meshes:
   if key=='IslandGround-col':continue
   q=gl.read(key);q=q[(q[:,0]>-145)&(q[:,0]<-53)&(q[:,2]>211)&(q[:,2]<275)]
   if not len(q):continue
   x,y,z=q.T; delta=m.h(A,x,z)-m.h(m.ori,x,z); mx=max(mx,np.nanmax(abs(delta)))
  print(fn,mx)
