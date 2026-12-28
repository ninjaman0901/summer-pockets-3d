"""Transfer exactly the 51 indexed bark joints owned by the shifted trees.
The unrelated stair/house/riser arrays and ALL indices stay byte-identical.
"""
from pathlib import Path
import json,numpy as np
def move(a,b,V):
    from ground_sampler import GLB
    from west_headland_i import repack
    file='SettlementSupport.glb'
    g=GLB(a/file)
    name='SupportSolids-colonly'
    t=json.loads((a/'kamome_route_waypoints.json').read_bytes())['woodland_trunks']
    assert len(t)==51
    f=g.read(name,'indices')
    x=g.read(name)
    j=468;k=j+24*len(t)
    active=np.unique(f[j:k]);kept=np.unique(np.vstack((f[:j],f[k:])))
    assert not np.intersect1d(active,kept).size
    for i,p in enumerate(t):
        cap=x[np.unique(f[j+24*i:j+24*i+5]),::2]
        assert len(cap)==7 and np.linalg.norm(cap.mean(0)-p)<.002,(i,p,cap.mean(0))
    new=x.copy();new[active]+=V
    repack(g,{g.meshes[name]['attributes']['POSITION']:new},b/file)
    fg=GLB(b/file)
    assert np.array_equal(f,fg.read(name,'indices'))
    assert np.array_equal(x[kept],fg.read(name)[kept])
    assert np.max(abs(fg.read(name)[active]-x[active].astype(float)-V))<.00005
    for label in ('StoneSkirts','YardTreads'):
        for attr in ('POSITION','NORMAL','COLOR_0','indices'):assert np.array_equal(g.read(label,attr),fg.read(label,attr))
    return dict(stems=len(t),moved_faces=k-j,fixed_faces=len(f)-k+j,kept_verts=len(kept))
if __name__=='__main__':
    import sys
    p=Path(sys.argv[1]).resolve(strict=True);o=Path(sys.argv[2]).resolve()
    assert not o.is_relative_to(p) and not o.exists()
    o.mkdir(parents=True)
    sys.path[:0]=[str(p/'tools'),str(p/'tools/westcape')]
    print(move(p/'assets/village',o,np.array([-212.,0.,146.])))

