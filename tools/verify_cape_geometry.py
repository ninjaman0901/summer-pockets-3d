"""Audit real GLB geometry, not a screenshot or a map line.
Run: python tools/verify_cape_geometry.py [/path/to/Seawall-Preview]
Requires NumPy. Baseline, if supplied, is never written.
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from ground_sampler import GLB
P=Path(__file__).resolve().parents[1]
V=P/'assets'/'village'
def require(ok, msg):
    if not ok:raise ValueError(msg)
    print('PASS',msg)
def seam(a,b):
    assert a.shape==b.shape
    return np.linalg.norm(a.astype(float)-b,axis=-1).max()
d=json.loads((V/'coast_walk.json').read_text())
legs={a['key']:a for a in d['loop']+d['spurs']}
require(all(v in legs and legs[v]['old'] for v in ('grove','cape_wood')) and not {'sand','lowlight'}.intersection(legs),'two native cape links; no old seawall legs in live itinerary')
for leg in ['grove','cape_wood']:
    print(leg,'horizontal_m=%.3f'%np.linalg.norm(np.diff(np.array(legs[leg]['points'])[:,::2],axis=0),axis=1).sum())
f=GLB(V/'Seawall.glb')
g=GLB(V/'SeawallFinish.glb')
cape=GLB(V/'CapeForest.glb')
require(not any('-col' in k or any(x in k.lower() for x in ('rail','road','wall','surf')) for k in cape.meshes),'cape nature creates no colliders, rails, wall or road')
n=0
for field in (f,g):
    q=0
    for k in field.meshes:
        assert all('_'+s not in k for s in ('sand','lowlight','cape_wood','grove')),(k,'unwanted segment')
        v=field.read(k)
        assert np.isfinite(v).all()
        n+=len(v)
        s=(v[:,0]>-111.4)&(v[:,2]>249.)
        q+=s.sum()
        if s.any():print('CHECK',k,s.sum(),np.max(v[s,0]),np.min(v[s,2]))
    require(q==0,field.file.name+' zero seawall or barrier vertices in cape exclusion (incl. hidden collision)')
joins=[]
for name in f.meshes:
    if not name.startswith('Surf_'):continue
    k=name[5:-4]
    v=f.read(name).reshape(-1,14,3)
    banks=f.read('Fill_'+k+'-col').reshape(-1,8,3)
    wall='Form_'+k in f.meshes
    outer=f.read('Form_'+k if wall else 'Shoulder_'+k+'-col').reshape(-1,7 if wall else 8,3)
    gap=max(seam(v[:,0],outer[:,0]),seam(v[:,-1],banks[:,0]))
    require(gap<.00001,f'{k} stations={len(v)} lip/edge/inside max_gap_m={gap:.8f}')
    joins.append(len(v))
print('CONTINUITY',sum(joins),'sections /',sum(joins)*2,'seams /',n,'source vertices incl. collision faces')
require(len(joins)>=9 and 'Masonry_Berth-col' in f.meshes,'berth apron uses the same physical and visual surfaces')
if len(sys.argv)>1:
    old=Path(sys.argv[1]).resolve()
    assert old!=P
    x=GLB(old/'assets/village/ground.glb').read('IslandGround-col')
    y=GLB(V/'ground.glb').read('IslandGround-col')
    mask=(x!=y).any(axis=1)
    pts=y[mask]
    xz=pts[:,::2]
    basin=(pts[:,0]>=34)&(pts[:,0]<=106)&(pts[:,2]<=-15.)&(pts[:,2]>-40)&(np.abs(pts[:,1]+.578)<.00001)
    corners=(xz[:,0]==6)&(xz[:,1]==-6)
    yards=(xz[:,0]>=-19)&(xz[:,0]<=1)&(xz[:,1]>=-13)&(xz[:,1]<=-7)
    rear=(xz[:,0]>=-1)&(xz[:,0]<=12)&(xz[:,1]==16)
    require(basin.sum()==159 and corners.sum()==1 and np.array_equal(x[:,::2],y[:,::2]) and np.all(y[:,1]<=x[:,1]) and np.all(basin|corners|yards|rear),f'native ground: {basin.sum()} vertical adjustments within small-boat inlet and {len(pts)-basin.sum()} within port courtyards; no cape changes')
    import verify_port_yards
    verify_port_yards.check(V,old/'assets/village')
    def digest(path):
        with path.open('rb') as f:
            return hashlib.file_digest(f,'sha256').digest()
    old_models={p.relative_to(old) for p in (old/'assets').rglob('*.glb')}
    new_models={p.relative_to(P) for p in (P/'assets').rglob('*.glb')}
    delta=sorted(p.name for p in old_models if p not in new_models or digest(P/p)!=digest(old/p))
    extra=sorted(p.name for p in new_models-old_models)
    require(delta==['LaneUpper.glb','LittleShop.glb','Seawall.glb','SeawallFinish.glb','ground.glb'] and extra==['CapeForest.glb'],f'{len(old_models)-len(delta)} unchanged GLBs, edited={delta}, extra={extra}')
    n=GLB(V/'LaneUpper.glb')
    q=GLB(old/'assets/village/LaneUpper.glb')
    touched={k:np.any(n.read(k)!=q.read(k),axis=1).sum().item() for k in q.meshes}
    touched={k:num for k,num in touched.items() if num}
    require(touched=={'Gardens':1254,'VillageWalls':576,'HillsideLimits-colonly':24},'torii planter only (stone gate, homes and all other sets unchanged): '+str(touched))
    require(all(np.array_equal(q.read(k,'indices'),n.read(k,'indices')) for k in n.meshes),'torii geometry: no face removal, same index buffers')
    n=GLB(V/'LittleShop.glb')
    q=GLB(old/'assets/village/LittleShop.glb')
    protected=[k for k in n.meshes if k!='ShopIvy']
    require(all(np.array_equal(q.read(k),n.read(k)) and np.array_equal(q.read(k,'indices'),n.read(k,'indices')) for k in protected),'shop: every non-ivy mesh and collider unchanged, including orientation and footprint')
    delta=n.read('ShopIvy')-q.read('ShopIvy')
    require(not np.any(delta[:,::2]) and np.min(delta[:,1])>=0. and np.max(delta[:,1])<.327 and np.count_nonzero(delta[:,1])<4000,'raised ivy tip only, no lateral displacement')
print('CAPE_MESH_OK')
