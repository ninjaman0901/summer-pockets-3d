"""Check actual triangle overlaps on the walking surfaces and beach apron.
Use the sampler with tools/cape_intersections.cc instead of seawall_surface.cc.
"""
from seawall_surface import *
core.inspect_contact.argtypes=(ptr,ct.c_int,ptr,ptr)
V=Path('assets/village')
f=Field(V)
total=hits=0
for part,names in [('Seawall',('Surf_','Masonry_Berth')),('CapeForest',('SandSlip',))]:
    m=GLB(V/(part+'.glb'))
    for name in m.meshes:
        if not name.startswith(names):continue
        verts=m.read(name)
        k=m.read(name,'indices')
        tri=np.ascontiguousarray(verts[k],np.float64)
        out=np.zeros((len(k),5),np.float64)
        core.inspect_contact(f.f,len(k),tri.ctypes.data,out.ctypes.data)
        valid=out[:,0]>-99.
        worst=out[np.argmax(out[:,0])]
        n=np.count_nonzero(out[:,0]>.0010)
        total+=len(k);hits+=n
        print('%s triangles=%d native_contact=%d over_1mm=%d peak=%.6fm at=(%.3f,%.3f,%.3f) base=%s'%(name,len(k),valid.sum(),n,*worst[:4],f.n[int(worst[4])]))
        if n:
            ids=np.flatnonzero(out[:,0]>.001)
            for base in np.unique(out[ids,4]).astype(int):
                sel=ids[out[ids,4].astype(int)==base]
                loc=out[sel][:,[1,3]]
                print('   ',f.n[base],len(sel),'peak',np.round(np.max(out[sel,0]),5),'box',np.round(loc.min(0),3),np.round(loc.max(0),3))
print('DEPTH total=%d triangles_with_native_overlap_over_1mm=%d'%(total,hits))
if hits:raise SystemExit(1)
