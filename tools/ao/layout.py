"""Ao M: distances are an authored playable interpretation, not story coordinates.
Keep every low connection; the western ledge continues to the old spring while
a quieter forest crossing leaves that ledge in the root bend."""
import os,json,sys,struct,math
import numpy as np
import cv2
from pathlib import Path
cv2.setNumThreads(1)
from ground_sampler import GLB,sample_field,grid,XS,ZS
from seawall_surface import Field
P=Path(__file__).resolve().parents[2]
A=P/'assets/village';L=Path(os.environ['AO_SOURCE']).resolve();I=L/'assets/village'
assert L!=P and (L/'proof/torii/ao.json').exists()
Q=P/'proof/ao'
def read(k,a=I):return json.loads((a/(k+'.json')).read_text())
def write(k,d,a=A):(a/(k+'.json')).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False,default=lambda p:np.array(p).tolist())+'\n')
def sm(a,b,x):
 f=np.clip((x-a)/(b-a),0.,1.);return f*f*(3.-2.*f)
def mix(a,b,f):return a+(b-a)*f
def norm(q):return np.linalg.norm(q,axis=-1)
def xz(q):return np.asarray(q)[...,[0,-1]]
def length(q):return np.r_[0.,np.cumsum(norm(np.diff(xz(q),axis=0)))]
def resample(q,step=.31):
 s=length(q);f=np.linspace(0.,s[-1],int(np.ceil(s[-1]/step))+1);return np.column_stack([np.interp(f,s,r) for r in np.asarray(q).T])
def curve(p,it=3):
 v=np.array(p,float)
 for j in range(it):
  v=np.vstack((v[0],np.stack((v[1:]*.22+v[:-1]*.78,v[1:]*.78+v[:-1]*.22),1).reshape(-1,v.shape[1]),v[-1]))
 return v
def foot(X,Z,line,limit=9.):
 r=np.asarray(line);s=length(r)
 X,Z=np.broadcast_arrays(X,Z);shape=X.shape;X=X.ravel();Z=Z.ravel()
 out=np.zeros((4,len(X)));d,u,h,t=out;d[:]=(limit+1)**2
 for i,(a,b) in enumerate(zip(r,r[1:])):
  v=b-a;ll=s[i+1]-s[i]
  if ll<1e-7:continue
  dx=X-a[0];dz=Z-a[-1];js=np.flatnonzero((abs(dx)<abs(v[0])+limit)&(abs(dz)<abs(v[-1])+limit))
  dx=dx[js];dz=dz[js];f=np.clip((v[0]*dx+v[-1]*dz)/ll**2,0.,1.)
  err=(dx-f*v[0])**2+(dz-f*v[-1])**2
  keep=err<d[js];k=js[keep];d[k]=err[keep];u[k]=s[i]+f[keep]*ll;h[k]=a[1]+f[keep]*v[1]
  t[k]=(v[0]*dz[keep]-v[-1]*dx[keep])/ll
 out[0]=np.sqrt(d)
 return out.reshape((4,*shape))
old=read('mountain_route');allwalk=np.array(old['centerline'])
FORK=510; END=671; BENDSTART=420
lane=allwalk[:END+1];fork=lane[FORK];gray=lane[BENDSTART:]
# The shrine side faces west, toward the last opening in the understorey.
tree=np.array([-96.5,43.68,110.85]);shrine=tree+[-2.15,0.,0.]
branch_ctrl=[fork,[-134.52,38.41,131.06],[-134.77,38.75,129.23],[-134.2,39.46,126.64],
 [-132.25,40.18,124.15],[-132.1,40.79,122.30],[-133.65,41.56,119.78],[-135.48,42.04,117.46],
 [-136.3,42.56,114.27],[-135.77,42.90,112.16],[-133.58,43.00,110.66],[-131.61,42.71,110.55],
 [-128.65,42.58,111.34],[-126.,42.47,111.80],[-122.,42.33,111.8]]
branch=resample(curve(branch_ctrl),.24)
# A broken clearing outline, intentionally narrower near the recess by C07.
def meadow(x,z):
 x=np.asarray(x);z=np.asarray(z)
 mid=110.55+.95*np.sin(.103*(x+87))+.48*np.sin(.247*(x+89))+.028*(x+96)
 w=(12.35+.85*np.sin(.16*x)+.75*np.sin(.41*x+.03*z)+.3*np.sin(.39*z-.24*x))
 w+=1.3*sm(-88,-76,x)+1.1*sm(106,99,z)
 dx=(x+95.6)/37.15;dz=(z-mid)/w
 return 12.5*(np.power(abs(dx)**2.67+abs(dz)**2.67,1/2.67)-1)+.32*np.sin(.54*x+.36*z)+.34*np.cos(.32*x-.47*z)
def pitch(x,z):
 return .26*np.sin(.125*x+.062*z)+.19*np.cos(.134*z-.060*x)+.065*np.cos(.29*x-.15*z)+.047*np.sin(.16*x+.34*z)
if __name__=='__main__':
 np.savez('/tmp/aoM/plan.npz',gray=gray,fork_index=FORK-BENDSTART,branch=branch)
 print('root',fork,'gray',gray[0],gray[-1],'branch',length(branch)[-1])
