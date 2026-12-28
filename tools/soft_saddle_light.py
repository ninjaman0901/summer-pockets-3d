"""Smooth shading field of the joined walkable surface in world metres.
No height changes. The high-density layer and the island use this same
filter support, even across unequal vertex spacings and mesh normals.
"""
import numpy as np
from pathlib import Path
from ground_sampler import GLB,XS,ZS,grid,sample_field
root=Path(__file__).resolve().parents[1]
grade=np.load(root/'proof/continuity/grass-saddle/grade.npz')
X,Z=grade['X'],grade['Z']
x=np.arange(-144.,28.25,.25)
z=np.arange(-100.,-27.75,.25)
a,b=np.meshgrid(x,z)
bed=grid(GLB(root/'assets/village/ground.glb').read('IslandGround-col'))
h=sample_field(bed,XS,ZS,a,b)
mask=(a>=X[0])&(a<=X[-1])&(b>=Z[0])&(b<=Z[-1])
inner=np.stack([np.interp(x,X,col) for col in grade['skin'].T])
s=np.stack([np.interp(z,Z,col) for col in inner.T]).T
height=np.where(mask,np.maximum(s,h),h)
for i in range(4):
    for k in (0,1):
        sep=[slice(None)]*2
        pad=np.pad(height,[(1,1) if j==k else (0,0) for j in (0,1)],mode='edge')
        height=(np.roll(pad,1,k)+2.*pad+np.roll(pad,-1,k))*.25
        sep[k]=slice(1,-1)
        height=height[tuple(sep)]
dz,dx=np.gradient(height,.25)
directions=-np.stack([dx,dz],axis=2)/np.sqrt(1.+dx*dx+dz*dz)[:,:,None]
assert directions.shape==(289,689,2) and np.isfinite(directions).all()
data=np.rint(directions*127.+128.).astype('uint8')
(root/'lighting/saddle_axis.dat').write_bytes(data.tobytes())
print('saddle support',data.shape,'quantized normal max error',np.max(np.abs(directions-(data*1.-128.)/127.)))
