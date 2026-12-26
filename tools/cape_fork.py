"""One precise plant bed and trunk correction in the torii fork.
Use the unmodified Seawall baseline. Gate, houses, side walls and roads are
verbatim. Body coordinates refer to the measured planter, NOT gate pillars.
"""
import sys
from pathlib import Path
import numpy as np
from ground_sampler import GLB
here=Path('assets/village/LaneUpper.glb')
old=Path(sys.argv[1])/here
assert old.resolve()!=here.resolve()
g=GLB(old)
def select(mesh):
    p=g.read(mesh)
    x,y,z=p.T
    if mesh=='HillsideLimits-colonly':
        return (np.abs(np.abs(x+563.267)-.322)<.0003)&(np.abs(np.abs(y-23.4)-1.6)<.0003)&(np.abs(np.abs(z+262.427)-1.99)<.0003)
    return (x>=-564.1)&(x<=-562.12)&(z>=-265.82)&(z<=-260.21)&(y<26.32)
for key,n in (('VillageWalls',576),('Gardens',1254),('HillsideLimits-colonly',24)):
    p=g.read(key)
    mask=select(key)
    assert mask.sum()==n,(key,mask.sum(),n)
    # Reject any selection crossing a face.
    joints=mask[g.read(key,'indices')].sum(1)
    assert not np.any((joints!=0)&(joints!=3)),key
    x,y,z=p.T
    ids=np.flatnonzero(mask)
    scale=np.ones(len(ids))
    scale[:]=.53
    if key=='Gardens':
        # The first 96 points are topsoil. Its tree is 42 + 6*36 pts.
        # Last 900 points are the 30 grouped vine stems added in detail_lane.
        assert np.array_equal(ids,np.r_[4224:4578,9738:10638])
        rise=np.clip((y[ids]-21.6-np.clip((z[ids]+269.)*2./9.,0.,2.)-.35)/1.09,0.,1.)
        y[ids[96:354]]+=rise[96:354]*1.42
        scale[354:]=.31
    elif key=='HillsideLimits-colonly':
        # Match body to the reduced bed. A thin trunk would let the
        # visitor walk through the stones. A full box occupied the lane.
        scale[:]=.871
    x[ids]=-563.491+scale*(x[ids]+563.26)
    if 'NORMAL' in g.meshes[key]['attributes']:
        norm=g.read(key,'NORMAL')
        normal=norm[ids].copy();normal[:,0]/=scale
        normal/=np.maximum(.00001,np.linalg.norm(normal,axis=-1))[:,None]
        norm[ids]=normal
    print(key,'touched',n,'vertices; x min/max=',x[ids].min(),x[ids].max())
g.save(here)
# A hanging creeper brushed the outer eye lane from the old fork down to
# the shop. Lift only that tip towards its support; keep the building,
# slope, signs, awning, passage and collision data byte-for-byte intact.
here=Path('assets/village/LittleShop.glb')
old=Path(sys.argv[1])/here
assert old.resolve()!=here.resolve()
g=GLB(old)
p=g.read('ShopIvy')
x,y,z=p.T
r=np.hypot(x+2.902,z-9.837)
def smooth(a,b,t):
    f=np.clip((t-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)
lift=.326*(1.-smooth(.355,.862,r))*(1.-smooth(2.07,2.97,y))*smooth(1.04,1.61,y)
active=(lift>.00001)
assert 0<active.sum()<4000
y[active]+=lift[active]
print('ShopIvy only: raised',active.sum(),'tip vertices; maximum metres',float(lift.max()))
g.save(here)
