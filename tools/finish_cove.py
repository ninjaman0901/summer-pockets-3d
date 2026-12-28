"""Seal the chamber side-recess and return a short protruding natural ledge to the hillside.
Works before or after K0–K37 merging: use coordinates, not any absolute indices.
Usage: python -B finish_cove.py G_folder in.glb /tmp/new.glb
"""
import sys,numpy as np,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
G=Path(sys.argv[1]);source=Path(sys.argv[2]).resolve();dest=Path(sys.argv[3]).resolve()
assert dest.is_relative_to('/tmp') and dest!=source
sys.path.insert(0,str(G/'tools'))
from ground_sampler import GLB
from anime_mesh_lib import MeshBuilder
g=GLB(source);E='EarthRock';b=MeshBuilder(seed=55,col_name='KamomeSolids-colonly')
for k in g.meshes:
 v=g.read(k);c=g.read(k,'COLOR_0');assert c.dtype==np.uint8 and np.all(c[:,3]==255)
 b.groups[k]=[v.tolist(),g.read(k,'NORMAL').tolist(),(c[:,:3]/255.).tolist(),g.read(k,'indices').ravel().tolist()]
p=g.read(E);ts=g.read(E,'indices');records=[]
for i,vertices in enumerate([
[[-281.77017,8.74065,165.45897],[-281.73166,7.,165.85722],[-283.19604,8.93912,165.58]],
[[-269.0159,6.7299714,168.12054],[-270.49826,6.9978027,167.69122],[-270.56293,7.,167.88054]]]):
 pts=[]
 for target in vertices:
    n=np.argmin(np.linalg.norm(p-target,axis=1));assert np.linalg.norm(p[n]-target)<.0001
    pts.append(tuple(p[n].astype(float)))
 pts=np.array(pts);no=np.cross(pts[1]-pts[0],pts[2]-pts[0])
 ix=np.all(np.any(np.all(p[ts][:,:,None,:]==pts[None,None,:,:],axis=-1),axis=2),axis=1)
 if ix.any():continue
 if no[2]>.0:pts=pts[::-1]
 b.face(E,'514635' if i==0 else '454438',list(map(tuple,pts)))
 records.append(float(np.linalg.norm(no)/2))
# West face near the very top of the bay: the existing cloak turns back
# into a hillside, which has a local 1.1 m notch. Stitch the last edge.
a=np.array([-306.,16.58,181.4829]);z=np.array([-298.73056,16.58,176.62123])
def snap(t):
 i=int(np.argmin(np.linalg.norm(p-t,axis=1)))
 assert np.linalg.norm(p[i]-t)<.0002
 return p[i].astype(float)
a=snap(a);z=snap(z)
aa=a-[.08,.52,1.58];zz=z-[.06,.31,2.13]
if np.min(np.linalg.norm(p-zz,axis=1))>.0002:
 middle=.5*(a+z)-[.09,.51,.87]
 for j,(v,w) in enumerate([(z,a),(a,aa),(aa,zz),(zz,z)]):
    b.face(E,['877c63','9b9277','877e6a','92856f'][j],list(map(tuple,[v,w,middle])))
    records.append(float(np.linalg.norm(np.cross(w-v,middle-v))*.5))
dest.parent.mkdir(exist_ok=True,parents=True)
temp=dest.with_name('seam_pending.glb');b.export(temp);h=GLB(temp)
for k in g.meshes:
 for field in ['POSITION','NORMAL','COLOR_0','indices']:
    old=g.read(k,field);new=h.read(k,field)
    assert np.array_equal(old,new[:len(old)]),(k,field)
    assert len(new)-len(old)==(0 if k!=E else len(records) if field=='indices' else len(records)*3)
temp.replace(dest)
print('End triangles added, in square metres:',records,'sha',hashlib.sha256(dest.read_bytes()).hexdigest())
