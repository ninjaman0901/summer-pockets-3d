# Read-only exploratory terrain study. Only floating-point arrays and standard output.
from pathlib import Path
import numpy as np,json,sys
sys.path.insert(0,str(Path.cwd()/'tools'))
from ground_sampler import GLB,grid,sample_field,XS,ZS
p=Path('assets/village')
g=GLB(p/'ground.glb')
def load(f):return json.loads((p/(f+'.json')).read_text())
ori=grid(g.read('IslandGround-col'))
terrain=load('terrain_contract'); spur=np.array(terrain['lighthouse_spur_xyz']);stair=np.array(terrain['trails']['ShrineDescent']); passway=np.array(terrain['trails']['ForestPass']);ring=np.array(terrain['ring_centerline_xyz']);mount=np.array(load('mountain_route')['centerline'])
wood=load('cape_woods');coast=load('coast_walk')['loop']; wharf=np.array(next(t for t in coast if t['key']=='wharfwest')['points'])
def ramp(a,b,t):
 r=np.clip((t-a)/(b-a),0.,1.)
 return r*r*(3.-2.*r)
def h(s,x,z):return sample_field(s,XS,ZS,x,z)
def dline(x,z,p,rad=50):
 x,z=np.broadcast_arrays(x,z); d=np.ones_like(x,dtype=float)*rad**2
 if p.shape[-1]==3:p=p[:,::2]
 for a,b in zip(p,p[1:]):
  if min(a[0],b[0])>x.max()+rad or max(a[0],b[0])<x.min()-rad or min(a[1],b[1])>z.max()+rad or max(a[1],b[1])<z.min()-rad:continue
  u,v=b-a; t=np.clip(((x-a[0])*u+(z-a[1])*v)/(u*u+v*v+1e-8),0,1)
  d=np.minimum(d,(x-a[0]-u*t)**2+(z-a[1]-v*t)**2)
 return d**.5
def setup(xmin,xmax,zmin,zmax):
 global X,Z,O,ox,oz,xi,zi,tri,tX,tZ,leg,base
 xi=np.where((XS>=xmin)&(XS<=xmax))[0]; zi=np.where((ZS>=zmin)&(ZS<=zmax))[0];ox,oz=xi[0],zi[0]; X,Z=np.meshgrid(XS[xi],ZS[zi],indexing='ij'); O=ori[np.ix_(xi,zi)].copy()
 ids=np.arange(O.size).reshape(O.shape); a,b,c,d=ids[:-1,:-1],ids[1:,:-1],ids[1:,1:],ids[:-1,1:]; odd=((xi[:-1,None]+zi[None,:-1])%2).astype(bool)
 tri=np.stack([np.where(odd,a,b),np.where(odd,b,a),np.where(odd,d,c),np.where(odd,c,d),np.where(odd,d,c),np.where(odd,b,a)],-1).reshape(-1,3)
 tX=X.ravel()[tri].mean(1);tZ=Z.ravel()[tri].mean(1)
 base,leg=tri[:,0],tri[:,1:]
def grades(A):
 B=A.ravel()[tri]
 return np.linalg.norm(B[:,1:]-B[:,:1],axis=1)*.5
def slopes(A):
 return np.degrees(np.arctan(grades(A)))
def optimize(target,allowed,special,maxg=.57,niter=180):
 # Minimize high slope energy, preserve locked native vertices.
 B=target.copy();B[~allowed]=O[~allowed]; T=B.copy()
 op=np.clip(special,.008,1.)
 idx=np.r_[base,leg[:,0],leg[:,1]]
 for it in range(niter):
  q=B.ravel()[tri]
  dx=q[:,1]-q[:,0]; dz=q[:,2]-q[:,0]; r=.5*np.hypot(dx,dz)
  t=op*(np.clip(1.-maxg/np.maximum(r,.01),0,1)+.0037)
  inc=np.bincount(idx,weights=np.r_[-t*(dx+dz),t*dx,t*dz],minlength=O.size).reshape(O.shape)
  grad=inc+.00185*(B-T)
  B[allowed]-=.073*grad[allowed]
 return B
def shape(soil):
 A=ori.copy();A[np.ix_(xi,zi)]=soil
 return A
def stat(H,mask):
 a=np.r_[25.,30.,32.,35.,38.,42.,45.]; print('area (%d) deg'%(sum(mask)*2),a)
 for M in [O,H]:
  s=slopes(M)[mask];print('<°',np.array([sum(s<d)*2 for d in a]),'p50/80/95max',np.percentile(s,[50,80,95,100]).round(2))
 diff=H-O;print('delta [min,max,rms,nodes]',np.round([diff.min(),diff.max(),np.sqrt((diff**2).mean()),np.sum(abs(diff)>.01)],3))
def gradepoint(A,x,z):
 i,j=(np.searchsorted(XS,x,'right')-1),(np.searchsorted(ZS,z,'right')-1)
 u,v=(x-XS[i])/2,(z-ZS[j])/2; odd=(i+j)&1
 right,down=np.where(odd,u+v>1,u>v),np.where(odd,u+v>1,u<=v)
 i,j=i+right,j+down; yy=A[i,j];dx=A[i+1-2*right,j]-yy;dz=A[i,j+1-2*down]-yy
 return np.degrees(np.arctan(.5*np.hypot(dx,dz)))
def line(K,ds=.135):
 t=np.array(K); l=np.r_[0.,np.cumsum(np.hypot(*(np.diff(t,axis=0).T)))];ss=np.linspace(0,l[-1],int(np.ceil(l[-1]/ds))+1); ux,uz=[np.interp(ss,l,a) for a in t.T]
 return (ux,uz,l[-1])
def audit(K,A,full=False,rad=.5,name='pass'):
 x,z,L=line(K); p=np.linspace(0,np.pi*2,9);X=x[:,None]+np.r_[0,rad*np.cos(p)];Z=z[:,None]+np.r_[0,rad*np.sin(p)]
 for m in [ori,A]:
  g=gradepoint(m,X,Z);i=np.argmax(g.max(1));ad=np.max(abs(np.diff(h(m,x,z))))/(L/(len(x)-1))
  print('%s %.2fm p50/95/max %.1f %.1f %.1f° @%.1f %.1f, max centered %.1f°, along %.1f°'%(name,L,*np.percentile(g,[50,95,100]),x[i],z[i],max(g[:,0]),np.degrees(np.arctan(ad))))
 if full:
  s=gradepoint(A,X,Z); print('>39° points',np.c_[x,z,s.max(1)][s.max(1)>39][::5].round(1).tolist())
def cape():
 global H,A,allowed,du,dv
 setup(-150,-48,204,282)
 ds=dline(X,Z,stair);dp=dline(X,Z,spur);dc=dline(X,Z,wharf)
 du=(X+102)*.960979-(Z-210)*.276621;dv=(X+102)*.276621+(Z-210)*.960979
 edge=np.interp(Z,[212,228,245,254,260,268,275],[-141,-139,-135,-130,-125,-119,-114])
 bound=(Z>212)&(Z<270)&(X>edge)&(X< -61)&(ds>4.1)&(dp>5.0)&(dc>10.8)&(O>3.6)&~((Z<216)&(abs(du)<12))
 # Preserve F's traverses where they brush the end of the scope.
 D=np.minimum.reduce([dline(X,Z,np.array(q['xyz'])) for q in wood['qa_walks'].values()])
 bound&=D>3.3
 leftx=np.interp(Z,[208,216,230,244,252,261,270,278],[-115,-117,-125,-124,-122,-119,-115,-111]);rightx=np.interp(Z,[208,215,226,236,248,259,270],[-80,-78,-73,-70,-70,-72,-74])
 targetW=31.81-.467*(Z-216)+.088*(X+110)+.61*np.cos(.132*(Z-231))-.06*np.maximum(-111-X,0)+.33*np.sin(.184*(X+Z))
 targetE=31.03-.535*(Z-216)-.176*(X+91)+.48*np.cos(.192*(X+Z))
 T=np.where(du<0,targetW,targetE)
 w=ramp(edge,edge+9.,X)*ramp(-61,-72,X)*ramp(212,222,Z)*ramp(270,263,Z)*ramp(4.1,9.3,ds)*ramp(5.,10.,dp)
 # Relax grade across priority use zones while retaining the old ridge faces.
 target=O+w*(T-O)
 special=ramp(leftx-4,leftx+1,X)*ramp(rightx+4,rightx-1,X)*ramp(210,217,Z)*ramp(271,265,Z)
 H=optimize(target,bound,special.ravel()[tri].mean(1),maxg=.539,niter=390)
 A=shape(H);allowed=bound
 area=(special.ravel()[tri].mean(1)>.5)&(bound.ravel()[tri].mean(1)>.33)
 stat(H,area);stat(H,area & (du.ravel()[tri].mean(1)<0))
 for n0,q in [('stair',stair),('spur',spur),('coast',wharf)]+[(k,np.array(r['xyz'])) for k,r in wood['qa_walks'].items()]:
  x,y,z=q.T;print(n0,np.nanmax(abs(h(ori,x,z)-h(A,x,z))))
def display(H,x1=-130,x2=-67,z1=214,z2=271,vmax=42):
 grade=slopes(H).reshape(len(xi)-1,len(zi)-1,2).max(-1)
 idx=(XS[xi][:-1]>=x1)&(XS[xi][:-1]<=x2)
 print(' ' * 7+''.join('%3d'%(k+100)for k in XS[xi][:-1][idx]))
 for j in np.where((ZS[zi][:-1]>=z1)&(ZS[zi][:-1]<=z2))[0]:
  print('%4d   '%ZS[zi[j]],end='')
  for k in grade[idx,j]:print(('%3d'%round(k) if k>30 else '  .') if k<=vmax else ' ##', end='')
  print()
if __name__=='__main__':
 cape();display(H)
