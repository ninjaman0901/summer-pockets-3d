"""Nonadjacent segment self-crossings and repeated vertices on the chart ring."""
import numpy as np,json,sys
from pathlib import Path
key='shore_curve_xz_y_near_minus_0p82'
def cross(v,w):return v[...,0]*w[...,1]-v[...,1]*w[...,0]
def crossings(points):
    p=np.asarray(points,float)
    if np.linalg.norm(p[0]-p[-1])<1.e-6:p=p[:-1]
    a=p;b=np.roll(p,-1,axis=0)
    lo=np.minimum(a,b);hi=np.maximum(a,b)
    for i in range(len(a)-2):
        k=np.arange(i+2,len(a)-(i==0))
        sel=(lo[k,0]<=hi[i,0])&(lo[k,1]<=hi[i,1])&(hi[k,0]>=lo[i,0])&(hi[k,1]>=lo[i,1])
        for j in k[sel]:
            u=b[i]-a[i];v=b[j]-a[j]
            denom=cross(u,v)
            if abs(denom)<1.e-10:continue
            t=cross(a[j]-a[i],v)/denom
            z=cross(a[j]-a[i],u)/denom
            if 0<t<1 and 0<z<1:yield i,int(j),a[i]+t*u
def repeats(points):
    p=np.asarray(points,float)
    if np.linalg.norm(p[0]-p[-1])<1.e-6:p=p[:-1]
    d={}
    for i,row in enumerate(p):
        k=tuple(row.round(5))
        if k in d:yield d[k],i,row
        d[k]=i
def show(points):
 a=list(crossings(points));b=list(repeats(points))
 print(len(points),'points',len(a),'crossings',len(b),'repeated vertices')
 for i,j,x in a+b: print(i,j,x.round(5),'from',points[i],points[j])
if __name__=='__main__':
 for v in sys.argv[1:]:
  f=Path(v);f=f/'assets/village/terrain_contract.json' if f.is_dir() else f
  print(f)
  show(json.loads(f.read_text())[key])
