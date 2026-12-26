"""Inspect exported GLB plinths and doorstep geometry against actual grade triangles."""
from pathlib import Path
import numpy as np, sys
from ground_sampler import GLB
D=Path(sys.argv[1]);A=D/'assets/village'
h=GLB(A/'LowerPoolLane.glb')
g=GLB(A/'CampusEntryGround.glb')
house=h.read('HamStones').reshape(-1,24,3)
col=h.read('HamStones','COLOR_0').reshape(-1,24,3)[:,0]
solid=h.read('HillsideLimits-colonly')
v=g.read('GateRoad-col').astype(float);idx=g.read('GateRoad-col','indices')
x=np.unique(v[:,0]);z=np.unique(v[:,2]);nz=len(z)
iv=np.searchsorted(x,v[:,0]);jv=np.searchsorted(z,v[:,2]);cell=iv[idx].min(1)*nz+jv[idx].min(1)
order=cell.argsort();cells=cell[order]
def sample(pt):
    target=(np.searchsorted(x,pt[:,0],'right')-1)*nz+np.searchsorted(z,pt[:,1],'right')-1
    first=cells.searchsorted(target)
    assert np.array_equal(cells[first+1],target)
    y=np.full(len(target),np.nan)
    def det(u,v):return u[:,0]*v[:,1]-u[:,1]*v[:,0]
    for t in (0,1):
        a,b,c=v[idx[order[first+t]]].transpose(1,0,2)
        u=(b-a)[:,::2];w=(c-a)[:,::2];d=pt-a[:,::2]
        k=det(u,w)
        s1=det(d,w)/k;s2=det(u,d)/k
        y=np.where((s1>=-1.e-5)&(s2>=-1.e-5)&(s1+s2<=1.00001),
                   a[:,1]+s1*(b[:,1]-a[:,1])+s2*(c[:,1]-a[:,1]),y)
    assert np.isfinite(y).all()
    return y
def rgb(c):return np.asarray([((int(c[i:i+2],16)/255.+.055)/1.055)**2.4 for i in (0,2,4)])
def key(v):return np.ascontiguousarray(v).view(np.dtype((np.void,v.dtype.itemsize*3))).ravel()
total=0
for c,who in [('847e75','house footings'),('adaca6','top porch'),('a19f96','lower steps')]:
    b=house[np.linalg.norm(col-rgb(c),axis=1)<1.e-5][:,16:20]
    assert len(b)==14 if c!='a19f96' else len(b)>0
    if c!='adaca6':assert np.isin(key(b),key(solid)).all()
    q=b[:,:,::2];r=np.roll(q,1,axis=1)
    count=0;embed=[]
    for a,other in zip(b,r):
        t=np.linspace(0,1,601)
        p=(a[:,::2,None]+(other-a[:,::2])[:,:,None]*t).transpose(0,2,1).reshape(-1,2)
        y=sample(p);count+=len(y);embed.append((y-a[0,1]).min())
    print(who,len(b),'contacts',count,'min burial',round(min(embed),5),'m')
    assert min(embed)>.115
    total+=count
print('FOUNDATION TRUE CONTACT',total,'samples; pass')

