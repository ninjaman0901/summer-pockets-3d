"""Fit only the hollow, uncollided berm under C07.
Preserve all existing GLB files, the actual C07 deck/entrance, school and public trails.
Outputs a compact visible-and-physical patch. No independent collision plane.
"""
from island_floors import *
def bake():
    f=Field(A,TERRAIN)
    source=GLB(A/'C07_Hideout.glb')
    geom='PaintedCloth'
    # Exactly the original 26 hand-placed double-sided turf panels.
    triangles=source.read(geom,'indices')[:104]
    bank=source.read(geom)[:208][:,[2,1,0]]*[1.,1.,-1.]+[-101.,35.2,135.8]
    assert len(triangles)==104 and len(bank)==208 and triangles.max()==207
    assert abs(bank[:,1].max()-34.86)<.0001
    old=Field(A,'')
    old.add('original visible skirt',bank[triangles])
    xs=np.arange(-117.7,-94.7+.0001,.20);zs=np.arange(124.35,147.25+.0001,.20)
    x,z=np.meshgrid(xs,zs)
    probe=np.stack([x,z],axis=-1)
    y0=f(probe);clad,tag=old(probe,True)
    delta=np.stack([np.abs(x+106.70)-4.15,np.abs(z-135.8)-4.05],axis=-1)
    depth=np.linalg.norm(np.maximum(delta,0.),axis=2)
    # The approach lies west. Its height and the original concrete deck
    # remain tied to the installed route; no collision raised across either.
    safe=sm(-111.25,-110.4,x)+sm(1.34,2.45,abs(z-135.8))
    safe=np.minimum(safe,1.)
    # Let the toe finish in the existing surface, and wrap continuously at
    # the four open corners. The skirt itself is underneath this surface.
    end=6.71+.34*np.sin(.72*x+.19*z)+.32*np.sin(.53*z-.26*x)
    cap=35.125-.026*depth+np.sin(.95*x+.43*z)*.04+np.cos(.83*z-.51*x)*.058
    low=y0-.45
    h=low+safe*(1.-sm(.14,end,depth))*(cap-low).clip(0,None)
    wanted=np.where((tag>0)&(clad>=y0-.51),clad+.16,low)
    # Use a screened relaxation to round the places where the old planted
    # skirt and the existing hillside disagree around corners.
    initial=np.maximum(h,wanted)
    h=initial.copy()
    for i in range(18):
        avg=(np.roll(h,1,0)+np.roll(h,-1,0)+np.roll(h,1,1)+np.roll(h,-1,1))*.25
        h=np.where((safe>.0001)&(depth<7.1),np.maximum(initial,avg*.978+initial*.022),initial)
    ynew=h
    # Restrict output to the actually missing earth and a buried one-cell skirt.
    mask=ynew-y0>-.255
    assert not (mask[:1].any() or mask[-1:].any() or mask[:,0].any() or mask[:,-1].any())
    use=mask[:-1,:-1]|mask[1:,:-1]|mask[:-1,1:]|mask[1:,1:]
    ids=np.arange(x.size).reshape(x.shape)[:-1,:-1][use]
    w=x.shape[1]
    # Clockwise winding, +Y in Godot. Same exact index list for both surfaces.
    quads=np.column_stack([ids,ids+1,ids+w+1,ids+w])
    tri=quads[:,[0,1,2,0,2,3]].reshape(-1,3)
    normals=np.stack([-np.gradient(h,.2,axis=1),np.ones_like(h),-np.gradient(h,.2,axis=0)],-1)
    normals/=np.linalg.norm(normals,axis=2,keepdims=True)
    slots,reindex=np.unique(tri.ravel(),return_inverse=True)
    pos=np.stack([x,ynew,z],axis=-1).reshape(-1,3)[slots].astype('<f4')
    norm=normals.reshape(-1,3)[slots].astype('<f4')
    idx=reindex.reshape(-1,3).astype('<i4')
    # Only emit slopes contributing to the visually accessed site.
    full=Field(A,TERRAIN);full.add('C07 earth',pos[idx])
    xx,zz=np.meshgrid(np.arange(-117.5,-95.,.065),np.arange(124.7,147.,.065))
    p=np.stack([xx,zz],axis=-1)
    before=f(p);new=full(p);cloth,valid=old(p,True)
    chk=(valid>0)&(cloth>before+.02)
    loss=cloth[chk]-new[chk]
    print('native slope',len(pos),'vertices',len(idx),'faces; old cloth',chk.sum(),'checks, max above ground',round(float(loss.max()),4),'m; bad',int((loss>.03).sum()))
    print('native pavement unchanged',np.max(new[(xx<-110.9)&(abs(zz-135.8)<1.38)]-before[(xx<-110.9)&(abs(zz-135.8)<1.38)]))
    assert loss.max()<.03
    room=(xx>-108.60)&(xx<-103.)&(zz>132.40)&(zz<139.20)
    print('inside room maximum soil',new[room].max(),'floor 36.05')
    assert new[room].max()<36.05
    for p0 in [[-101.67,140.41],[-100.72,137.87],[-102.55,139.85],[-113.96,135.48]]:
        print(p0, 'under',f(p0),'after',full(p0))
    tr=np.asarray(get(A,'mountain_route')['centerline'])[:,::2]
    assert np.max(abs(f(tr)-full(tr)))<.001
    print('changed trail samples',int((abs(f(tr)-full(tr))>.001).sum()))
    out=bytes(np.array([len(pos),len(idx)],dtype='<u4'))+pos.tobytes()+norm.tobytes()+idx.tobytes()
    (A/'c07_earth.dat').write_bytes(out)
    gridspots=[]
    for i in list(range(0,len(idx),7))+[len(idx)-1]:
        xy=pos[idx[i]].mean(0)
        if full(xy)-f(xy)>.24 and xy[1]>f(xy)+.235 and (xy[0]>-102.48 or xy[2]>139.95):gridspots.append(xy.round(5).astype('f8').tolist())
    dump(C/'site-berm-xyz.json',gridspots)
    print('physical probes',len(gridspots))
if __name__=='__main__':bake()
