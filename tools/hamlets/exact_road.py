"""Independent offline contact check for baked K terrain, no Godot.
Use after redrape, on the final GLBs:
    from exact_road import inspect_bake
    print(inspect_bake(src_project, out_assets))
By default verifies the standard ground, school and gate collision layers.
If the integrator uses other layers, supply additional={label: world_tris}.
The minimum is exact over overlapping projected piecewise planar triangles.
A positive result proves the ribbon never passes under any covered triangle.
The high-side result is reported separately by redrape's actual-ground tests:
an overlapping secondary ground layer cannot overstate the actual separation.
"""
import sys
from pathlib import Path
import numpy as np
import redrape

def _bins(v,unit=.5):
    f=v[:,:,::2]
    lo=np.floor(f.min(axis=1)/unit).astype('i8')
    hi=np.floor(f.max(axis=1)/unit).astype('i8')
    n=hi-lo+1
    m=n[:,0]*n[:,1]
    idx=np.repeat(np.arange(len(n)),m)
    local=np.arange(len(idx))-np.repeat(np.cumsum(m)-m,m)
    x=lo[idx,0]+local%n[idx,0];z=lo[idx,1]+local//n[idx,0]
    key=x*100000+z
    order=np.argsort(key)
    return key[order],idx[order],lo[:,0]*100000+lo[:,1],lo

def _bary(v,p):
    x=v[:,0,0,None];z=v[:,0,2,None]
    dx=v[:,1,0,None]-x; dz=v[:,1,2,None]-z
    ex=v[:,2,0,None]-x; ez=v[:,2,2,None]-z
    det=dx*ez-dz*ex
    qx=p[:,:,0]-x;qz=p[:,:,2]-z
    u=(ez*qx-ex*qz)/det
    w=(dx*qz-dz*qx)/det
    return np.stack((1.-u-w,u,w),axis=2)
def _min_pair(v,p):
    # Minimum p.y - v.y. The extremum over each overlap is on a polygon
    # corner: p vertex, v vertex, or either endpoint of a clipped p edge.
    u=_bary(v,p)
    offset=p[:,:,1]-np.einsum('ijk,ik->ij',u,v[:,:,1])
    v1=np.roll(u,-1,axis=1)
    df=v1-u
    q=np.divide(-u,df,out=np.zeros_like(u),where=abs(df)>1e-13)
    lo=np.max(np.where(df>1.e-13,q,0.),axis=2)
    hi=np.min(np.where(df< -1.e-13,q,1.),axis=2)
    ok=np.logical_and(lo<=hi+1.e-11,~np.any((abs(df)<=1.e-13)&(u< -1.e-11),axis=2))
    diff=np.roll(offset,-1,axis=1)-offset
    s=np.where(diff>0.,lo,hi)
    on_a=np.where(ok,offset+diff*s,np.inf)
    uv=_bary(p,v)
    on_b=np.where(uv.min(axis=2)>=-1.e-11,np.einsum('ijk,ik->ij',uv,p[:,:,1])-v[:,:,1],np.inf)
    return np.minimum(np.min(on_a,axis=1),np.min(on_b,axis=1))

def checked_gap(soil,road):
    # XZ coarse culling. Each pair is visited only in the first common
    # AABB grid cell, then solved analytically with no raster step.
    soil=np.asarray(soil,float)
    road=np.asarray(road,float)
    x0,z0=road[:,:,::2].min(axis=(0,1));x1,z1=road[:,:,::2].max(axis=(0,1))
    u=soil[:,:,0];v=soil[:,:,2]
    area=(u[:,1]-u[:,0])*(v[:,2]-v[:,0])-(u[:,2]-u[:,0])*(v[:,1]-v[:,0])
    keep=(u.min(1)<=x1)&(u.max(1)>=x0)&(v.min(1)<=z1)&(v.max(1)>=z0)&(abs(area)>1.e-11)
    soil=soil[keep]
    gap=np.full(len(road),np.inf)
    if not len(soil):return gap
    sk,si,_,sl=_bins(soil)
    rk,ri,_,rl=_bins(road)
    st=np.searchsorted(sk,rk);ct=np.searchsorted(sk,rk,side='right')-st
    a0=soil[:,:,::2].min(1);a1=soil[:,:,::2].max(1)
    b0=road[:,:,::2].min(1);b1=road[:,:,::2].max(1)
    for pos in range(0,len(rk),2048):
        ids=np.arange(pos,min(pos+2048,len(rk)))
        n=ct[ids]
        rr=np.repeat(ids,n)
        if not len(rr):continue
        road_idx=ri[rr]
        soil_idx=si[st[rr]+np.arange(len(rr))-np.repeat(np.cumsum(n)-n,n)]
        low=np.maximum(sl[soil_idx],rl[road_idx])
        eligible=(low[:,0]*100000+low[:,1]==rk[rr])&np.all(np.maximum(a0[soil_idx],b0[road_idx])<=np.minimum(a1[soil_idx],b1[road_idx]),axis=1)
        a=soil_idx[eligible];b=road_idx[eligible]
        for j in range(0,len(a),18000):
            k=slice(j,j+18000)
            err=_min_pair(soil[a[k]],road[b[k]])
            np.minimum.at(gap,b[k],err)
    return gap

def inspect_bake(src_project,out_assets,*,additional=None,bounds=(-330.,-184.,-251.5,-169.)):
    source=Path(src_project).resolve();out=Path(out_assets).resolve()
    S=redrape._sampler(source)
    src=source/'assets/village'
    def load(k):
        path=out/(k+'.glb')
        return S.GLB(path if path.is_file() else src/path.name)
    layers={}
    for k in ('ground','CampusEntryGround','SchoolBanks'):
        g=load(k)
        for m in g.meshes:
            if not m.endswith('-col'):continue
            p=g.read(m).astype(float)
            if k=='CampusEntryGround':p=p*[-1.,1.,-1.]+[-297.,26.4,-146.]
            layers[m]=p[g.read(m,'indices')]
    if additional:layers.update(additional)
    a,b,c,d=bounds
    report={}
    for name in redrape.STAMP+['ShellTrack']:
        shell=name=='ShellTrack'
        g=load('FishingTrack' if shell else 'ground')
        p=g.read(name).astype(float)+(redrape.ORIGIN if shell else 0.)
        allfaces=p[g.read(name,'indices')]
        x,_,z=allfaces.mean(1).T
        selected=(x>a)&(x<b)&(z>c)&(z<d)
        road=allfaces[selected]
        output={};allgap=np.full(len(road),np.inf)
        for layer,soil in layers.items():
            gap=checked_gap(soil,road)
            allgap=np.minimum(gap,allgap)
            if not np.isfinite(gap).any():continue
            q=int(np.argmin(gap));bad=gap<0.
            output[layer]=dict(touched=int(np.isfinite(gap).sum()),min_mm=round(float(gap[q]*1000.),3),below=int(bad.sum()),worst_face_center=road[q].mean(0).round(5).tolist())
        report[name]=dict(total=len(road),under=int((allgap<0.).sum()),missing=int((~np.isfinite(allgap)).sum()),layers=output)
    return report
