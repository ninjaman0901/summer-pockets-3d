"""Pure read-only height survey, baseline I. No asset writes."""
from pathlib import Path
from ground_sampler import GLB, sample_field
import numpy as np,json
def ramp(a,b,k):
 t=np.clip((k-a)/(b-a),0,1);return t*t*(3-2*t)
def rect(x,z,a,b,c,d):
 return np.hypot(np.maximum.reduce((a-x,x-b,x*0)),np.maximum.reduce((c-z,z-d,z*0)))
def kernel(a,b):
 M=np.exp(-.5*((a[:,None]-a[None,:])/b)**2)*np.gradient(a)[None,:]
 return M/M.sum(1)[:,None]
def sample(X,Z,h,s,t):
 return sample_field(h,X,Z,s,t)
def base(I):
 I=Path(I);a=I/'assets/village'
 r=json.loads((a/'harbor_ridge_study.json').read_text())
 q=dict(np.load(I/'proof/continuity/grass-saddle/grade.npz'))
 X,Z=q['X'],q['Z']; x,z=np.meshgrid(X,Z,indexing='ij')
 h=q['bed']; skin=q['skin']; native=q['base']
 g=GLB(a/'HarborRidgeStudy.glb');p=g.read('RidgeMantle-col')
 i,j=X.searchsorted(p[:,0]),Z.searchsorted(p[:,2])
 assert np.max(abs(p[:,1]-skin[i,j]))<.00001
 return X,Z,x,z,h,skin,native,r,i,j

import cv2
def survey3(X,Z,x,z,h,skin,native,r,i,j,rx=1.05,rz=1.25,steps=36,raise_max=.26,step=.25):
 u=np.arange(-185.,-66.000001,step);v=np.arange(-64.,13.999999,step);a,b=np.meshgrid(u,v,indexing='ij')
 def grad(u,v,skin0,n0):
  s=ramp(-174.,-146.,u)*ramp(-87.,-102.,u)*ramp(-53.,-34.,v)*ramp(4.,-12.,v)
  box=rect(u,v,-112.48,-88.98,-25.84,-7.76)
  s*=ramp(.43,3.28,box)
  s*=ramp(.45,4.75,rect(u,v,-97.25,-93.,-28.25,-21.))
  s*=ramp(.65,6.,rect(u,v,-143.,-121.,-10.,7.))
  s*=ramp(.19,1.68,skin0-n0)
  return s
 h0=sample(X,Z,h,a,b);n0=sample(X,Z,native,a,b);g=h0.copy()
 s=grad(a,b,sample(X,Z,skin,a,b),n0)
 for _ in range(steps):
  target=cv2.GaussianBlur(g,(0,0),sigmaX=rz/step,sigmaY=rx/step)
  g=np.minimum(np.maximum(n0,g+s*(target-g)),h0+s*raise_max)
 D=np.nan_to_num(sample(u,v,g-h0,x,z))
 # never touch steep flower/yard corners or the E plate
 d=rect(x,z,-112.48,-88.98,-25.84,-7.76)
 keep=ramp(.31,1.82,d)
 keep*=ramp(-13.,-22.5,z)+ramp(-120.,-140.,x)*(1-ramp(-13.,-22.5,z))
 keep*=ramp(.125,.4,skin-native)*ramp(.46,2.6,rect(x,z,-97.25,-93.,-28.25,-21.))*ramp(.64,2.2,rect(x,z,-143.,-121.,-10.,7.))
 keep*=ramp(-48.,-38.,z)*ramp(-89.8,-98.5,x)*ramp(0.,5.,rect(x,z,-134.,-124.,-52.,-43.))
 return skin+D*keep*(1.-.65*np.exp(-((x+95.2)/7.3)**2-((z+31.)/4.7)**2))
def north_support(B,G,north=6,sg=.375):
 X,Z,x,z,h,skin,native,r,i,j=B
 d=rect(x,z,-112.82,-97.2,-26.01-north,-8.-north)
 u=rect(x,z,-112.82,-97.2,-26.01-north,-8.-north)
 # soft sloping shoulder with a gradually steeper foot at the valley edge
 a=np.maximum(0.,-33.0-z);b=np.maximum(0.,-116.-x)
 c=np.maximum(0.,z+25.)
 top=18.75-sg*(np.sqrt(u**2+.78**2)-.78)-.032*a*a-.014*b*b-.032*c*c
 top=top+np.minimum(.032*c*c,.032*c*c*(1.-ramp(-112.8,-117.2,x)))
 m=.4
 lift=np.maximum(top-G,0.)+np.maximum(m-np.abs(G-top),0.)**2/(4.*m)
 # blend the rare northeast corner into the old lane and flower slope only
 balance=np.maximum(-31.75-z,0.)*.10+np.maximum(-114.0-x,0.)*.038
 cap=2.4*np.exp(-balance**2)+.10
 # soft cap via two-sided parabolic pocket
 m=.35
 lift=np.minimum(lift,cap)-np.maximum(m-np.abs(lift-cap),0.)**2/(4.*m)
 c1=G+lift*ramp(-48.,-39.,z)*ramp(-18.,-25.,z)*ramp(-90.,-96.,x)*ramp(-129.,-121.,x)*ramp(0.,.6,skin-native)
 g=c1+(18.75-c1)*(1.-ramp(0.,1.8,d))
 t=ramp(-96.72,-97.2,x)
 w=(t+(1.-t)*ramp(-28.22,-30.5,z))*ramp(-19.85,-25.55,z)*ramp(1.45,5.80,rect(x,z,-132.,-126.,-47.,-41.))
 return G+(g-G)*w*(1.-(1.-ramp(-26.3,-28.5,z))*ramp(-97.35,-97.1,x))

def solve(I,north=6.0):
    """No writes. Returns X/Z grid data, Y, normal and RGBA aligned to I's RidgeMantle vertices."""
    X,Z,x,z,h,skin,native,r,i,j=B=base(I)
    G=survey3(*B)
    if north>0.:
        # Support the shifted house, all old front-lane drains and new gate.
        assert 4.5<=north<=8.0
        G=north_support(B,G,north=north,sg=.32)
        G=np.where((x>=-112.5)&(x<=-93.)&(z>=-26.3)&(z< -7.9)&(skin==18.75),skin,G)
        assert np.max(np.abs(G[rect(x,z,-112.42,-97.475,-25.676-north,-8.111-north)==0]-18.75))<1.e-6
    # Freeze all 24 radial seats of the four legacy F collars, including their bracketing cells.
    collar=np.ones_like(x)
    for a,b in ((-123.143671,-47.012173),(-118.410919,-44.089792),(-107.37359,-43.066615),(-93.295253,-47.915436)):
        collar*=ramp(1.60,3.85,np.hypot(x-a,z-b))
    G=skin+(G-skin)*collar
    # round back to installed float32 before the triangle queries
    G=np.where(np.abs(G-skin)>.000003,G.astype('f4').astype('f8'),skin)
    H=np.maximum(native,G)
    g=GLB(Path(I)/'assets/village/HarborRidgeStudy.glb')
    name='RidgeMantle-col'
    p=g.read(name);oldc=g.read(name,'COLOR_0')
    c=oldc.copy();n=g.read(name,'NORMAL').copy()
    dx,dz=np.gradient(G,X,Z); N=np.stack((-dx,np.ones_like(x),-dz),-1)
    N/=np.linalg.norm(N,axis=-1,keepdims=True)
    changed=np.abs(G-skin)>.000002
    ring=changed.copy()
    for a in [0,1]:
        for b in [-1,1]:ring|=np.roll(changed,b,a)
    n[ring[i,j]]=N[i[ring[i,j]],j[ring[i,j]]]
    y=G[i,j].astype('f4')
    assert np.all(y[~changed[i,j]]==p[~changed[i,j],1])
    # Remove only this old wood trace. Keep the residential mineral (blue),
    # the 12 m live front street and all material outside the obsolete tail.
    old=np.array(r['saddle'])[:,[0,2]]
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(old,axis=0),axis=1))]
    cx,cz=p[:,0],p[:,2]
    sel=np.flatnonzero((cx<-92.)&(cx>-176.)&(cz>-33.)&(cz<-8.9)&(oldc[:,0]>0))
    t=p[sel][:,[0,2]].astype(float)
    d2=np.full(len(t),1e6);at=np.zeros(len(t))
    for k,(a,b) in enumerate(zip(old,old[1:])):
        v=b-a; diff=t-a
        f=np.clip((diff[:,0]*v[0]+diff[:,1]*v[1])/(v@v),0,1)
        e=diff-f[:,None]*v
        sq=e[:,0]**2+e[:,1]**2;take=sq<d2
        d2[take]=sq[take];at[take]=dist[k]+f[take]*(dist[k+1]-dist[k])
    erase=ramp(12.05,15.4,at)*(1.-ramp(1.29,1.53,np.sqrt(d2)))
    c[sel,0]=np.rint(c[sel,0]*(1.-erase))
    assert (c[sel[at<12.0]]==oldc[sel[at<12.0]]).all()
    def height(x0,z0):
        return np.fmax(sample(X,Z,G,x0,z0),sample(X,Z,native,x0,z0))
    def delta(x0,z0):
        return height(x0,z0)-np.fmax(sample(X,Z,skin,x0,z0),sample(X,Z,native,x0,z0))
    def route(rows):
        out=np.array(rows,dtype=float)
        out[:,1]=height(out[:,0],out[:,2])
        return out
    fix=np.asarray(r['saddle'])[dist<=12.15]
    masks=[(-112.42,-97.475,-25.676,-8.111),(-143.,-121.,-10.,7.),(-97.1,-89.3,-26.25,-7.9)]
    assert max(float(np.max(np.abs(H-h)[rect(x,z,*a)==0])) for a in masks)<1.e-7
    for q in [fix,*[np.array(r[k]) for k in ['turn','slit','court','grass_saddle']]]:
        assert np.nanmax(np.abs(delta(q[:,0],q[:,2])))<1.e-7
    loop=np.array([[-95.285,-27.96],[-96.25,-30.45],[-96.63,-32.5],[-98.45,-34.15],[-104.,-34.48],[-109.7,-34.68],[-114.2,-32.92],[-121,-27.3],[-128,-23.85],[-134,-21.6],[-144,-19.5],[-154,-16],[-174,-12]])
    stations=np.r_[0,np.cumsum(np.linalg.norm(np.diff(loop,axis=0),axis=1))]
    ts=np.linspace(0.,stations[-1],int(np.ceil(stations[-1]/.39))+1)
    xx,zz=[np.interp(ts,stations,k) for k in loop.T]
    probe=np.column_stack((xx,height(xx,zz),zz))
    return dict(probe=probe,y=y,normal=n,rgba=c,X=X,Z=Z,skin=G,base=native,bed=H,old=h,old_skin=skin,ix=i,iz=j,
                height=height,delta=delta,route=route,station_m=dist,old_trace=route(r['saddle']),cut_head=fix.copy(),
                erased_vertices=int(np.count_nonzero(oldc[:,0]!=c[:,0])))
if __name__=='__main__':
    import sys
    q=solve(sys.argv[1] if len(sys.argv)>1 else '.')
    print('reads only. heights',len(q['y']),'erased R',q['erased_vertices'],'new min',q['old_trace'][:,1].min(),'last short station',q['cut_head'][-1])
