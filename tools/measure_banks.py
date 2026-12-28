"""Survey the outer platform, ground and first exposed freshwater, in metres."""
from merge_natural import *
import os
os.environ.setdefault('SEAWALL_FIELD_MODULE',str(C.parent/'tmp/terrain.so'))
from seawall_surface import Field,GLB,local
def lookup(overlay=None):
    f=Field(A,'ground SchoolBanks CampusEntryGround')
    water=Field(A,'')
    g=GLB(A/'ground.glb');water.add('waterface',g.read('Pond0')[g.read('Pond0','indices')])
    if overlay:
        q=GLB(A/overlay)
        for name in q.meshes:
            if name.endswith('-col'):f.add(name,q.read(name)[q.read(name,'indices')])
    return f,water
def measure(overlay=None):
    f,water=lookup(overlay)
    g=GLB(A/'B03_School.glb')
    rear=local(g.read('HillsideLimits-colonly'))
    edge=rear[(rear[:,2]>-120.68)&(rear[:,1]>25.3)]
    print('School back wall edges',edge.min(0),edge.max(0))
    x,z=np.meshgrid(np.arange(-315,-177,.15),np.arange(-149,-97,.15))
    pts=np.stack([x,z],axis=-1);m=f(pts);w=water(pts)
    wet=(w>5.49)&(m<5.49)
    print('EXPOSED surface m²',wet.sum()*.15*.15)
    hit=pts[wet]
    def sampled_dist(e):
        d=np.full(len(hit),np.inf);dst=None
        for a,b in zip(e[::2],e[1::2]):
            v0=a[[0,2]];v1=b[[0,2]]
            dv=v1-v0;t=np.clip(((hit-v0)*dv).sum(-1)/max(.0001,(dv*dv).sum()),0,1)
            dist=np.linalg.norm(hit-v0-t[:,None]*dv,axis=1)
            if dist.min()<d.min():dst=v0+t[dist.argmin()]*dv
            d=np.minimum(d,dist)
        print('NEAREST',dst,hit[d.argmin()],d.min())
    sampled_dist(np.array([[edge[:,0].min(),26.4,edge[:,2].max()],[edge[:,0].max(),26.4,edge[:,2].max()]]))
    sampled_dist(np.array([[edge[:,0].max(),26.4,edge[:,2].max()],[edge[:,0].max(),26.4,-152.2]]))
    for x0 in range(-316,-250,4):
        sel=(np.abs(hit[:,0]-x0)<.2)&(hit[:,1]>-120.61)
        zs=np.arange(-124,-94,2)
        q=f(np.stack([np.full_like(zs,x0),zs],1))
        print(x0,'water z',hit[sel][:,1].round(1).min() if sel.any() else '-', 'profile',q.round(1))
if __name__=='__main__':
    import sys
    measure(*sys.argv[1:])
