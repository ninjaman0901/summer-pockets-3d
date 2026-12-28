"""Seam normals numerical survey. Does not write files."""
from pathlib import Path
import numpy as np
from ground_sampler import GLB,grid,sample_field,XS,ZS
def tilt(I,q,old=False):
    X=q['X'];Z=q['Z'];g=q['old_skin' if old else 'skin']
    x=np.arange(-144.,28.25,.25);z=np.arange(-100.,-27.75,.25)
    xx,zz=np.meshgrid(x,z)
    h=sample_field(grid(GLB(Path(I)/'assets/village/ground.glb').read('IslandGround-col')),XS,ZS,xx,zz)
    t=np.stack([np.interp(x,X,col) for col in g.T])
    k=np.stack([np.interp(z,Z,col) for col in t.T]).T
    f=np.where((xx>=X[0])&(xx<=X[-1])&(zz>=Z[0])&(zz<=Z[-1]),np.maximum(k,h),h)
    for _ in range(4):
        for a in [0,1]:
            sl=[slice(None),slice(None)]
            pad=np.pad(f,[(1,1) if a==j else (0,0) for j in [0,1]],mode='edge')
            f=(np.roll(pad,1,a)+2*pad+np.roll(pad,-1,a))*.25
            sl[a]=slice(1,-1);f=f[tuple(sl)]
    dz,dx=np.gradient(f,.25)
    return -np.stack([dx,dz],axis=-1)/np.sqrt(1.+dx*dx+dz*dz)[:,:,None]
def values(I,q):
    return np.rint(tilt(I,q)*127.+128.).astype('uint8')
if __name__=='__main__':
    from ridge_safe import solve
    q=solve('.');out=values('.',q);a=tilt('.',q,True);b=tilt('.',q)
    old=np.fromfile('lighting/saddle_axis.dat','uint8').reshape(289,689,2)
    print('prior mismatch',np.count_nonzero(np.rint(a*127.+128.).astype('uint8')!=old),'changed texels',np.any(out!=old,axis=2).sum())
    c=(a*b).sum(-1)+np.sqrt((1.-(a*a).sum(-1))*(1.-(b*b).sum(-1)))
    err=np.degrees(np.arccos(np.clip(c,-1,1)))
    print('true max axis diff',err.max(),(np.array(np.unravel_index(err.argmax(),c.shape))[::-1]*.25-[144,100]))
