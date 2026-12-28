import numeric as m, inland as n
from numeric import *
from contextlib import redirect_stdout
from io import StringIO
original=m.optimize
def capture(target,allowed,special,maxg=.57,niter=180):
 global T,S,W
 T,S,W=target.copy(),allowed.copy(),special.copy()
 return original(target,allowed,special,maxg,niter)
m.optimize=capture
with redirect_stdout(StringIO()):m.cape()
m.optimize=original
orig=m.O;v=m.tri; b=m.base;l=m.leg; old=m.slopes(orig)
CROSS=[[stair[17,::2],[-109,221],[-118,225],[-122,232],[-118,239],[-110,244],[-101,248],stair[76,::2]],
 [stair[16,::2],[-106.5,221],[-114,226],[-121,235],[-120.5,244],[-114.5,252],[-117.5,261],[-111,270],[-110,278]],
 [stair[36,::2],[-105,231],[-116,236],[-123,241],[-117,247],[-106,251],[-101,261],spur[365,::2]],
 [stair[21,::2],[-91,223],[-82,224],[-75,229],[-78,236],[-84,241],stair[69,::2]]]
def samplepoints(K):
 x,z,L=line(K);p=np.linspace(0,np.pi*2,9);return x[:,None]+np.r_[0,.72*np.cos(p)],z[:,None]+np.r_[0,.72*np.sin(p)]
P=[samplepoints(K)for K in CROSS]
def step(target,allowed,wt,lo=.56,hi=.88,margin=.7,limiter=.75,stiff=.0035,iterations=430):
 B=target.copy();B[~allowed]=orig[~allowed];T=B.copy()
 idx=np.r_[b,l[:,0],l[:,1]]
 op=margin+(1.-margin)*wt
 thresh=hi-(hi-lo)*wt
 # Weak curvature correction. The boundary is pinned to the reference, including the original grade of all public paths.
 for it in range(iterations):
  q=B.ravel()[v]
  dx=q[:,1]-q[:,0];dz=q[:,2]-q[:,0];r=.5*np.hypot(dx,dz)
  t=op*(np.maximum(1.-thresh/np.maximum(r,.01),0)+.0045)+limiter*np.clip(1.-.975/np.maximum(r,.01),0,1.)
  inc=np.bincount(idx,weights=np.r_[-t*(dx+dz),t*dx,t*dz],minlength=orig.size).reshape(orig.shape)
  grad=inc+stiff*(B-T)
  B[allowed]-=.049*grad[allowed]
 return B
def quality(H,tag):
 low=S.ravel()[v].any(1);area=(W>.5)&(S.ravel()[v].mean(1)>.33); west=area&(m.du.ravel()[v].mean(1)<0)
 theta=m.slopes(H);A=m.shape(H)
 routes=[np.max(gradepoint(A,x,z)) for x,z in P]
 print(tag,'d',np.round([np.nanmin(H-orig),np.nanmax(H-orig)],1),'west<32',sum(west&(theta<32))*2,'all<35',sum(area&(theta<35))*2,'all<30',sum(area&(theta<30))*2,'fringe>45,50,55,60',str([int(sum(low&(theta>x))*2)for x in [45,50,55,60]]),'routes',np.round(routes,1),'p90',round(np.percentile(theta[low],90),1))
def plan():
 return step(T,S,W,lo=.536,hi=.81,margin=.85,limiter=1.,stiff=.0035,iterations=820)
if __name__=='__main__':
 quality(orig,'orig');quality(m.H,'old')
 for ii,(hi,margin,lim) in enumerate([(.98,.1,.6),(.88,.5,.85),(.81,.85,1.),(.76,.88,1.),(.75,.9,1.4),(.67,.95,1.2),(.60,.95,1.4)]):
  H=step(T,S,W,lo=.536,hi=hi,margin=margin,limiter=lim,stiff=.0035,iterations=820)
  quality(H,f'{ii}   ')
