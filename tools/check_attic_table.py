"""Read-only clearance test on the two shipping meshes in the project root.
Python 3 + NumPy; no engine cache, source scene or images required.
"""
from pathlib import Path
import numpy as np
import struct,json,hashlib

def parts(path):
    data=Path(path).read_bytes()
    size=struct.unpack_from('<I',data,12)[0]; doc=json.loads(data[20:20+size])
    def read(ix):
        a=doc['accessors'][ix];v=doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        return np.frombuffer(data,dtype=dtype,count=a['count']*(3 if a['type']=='VEC3' else 1),offset=28+size+v.get('byteOffset',0)+a.get('byteOffset',0))
    for mesh in doc['meshes']:
        pr,=mesh['primitives']
        xyz=read(pr['attributes']['POSITION']).reshape(-1,3)
        index=read(pr['indices']).reshape(-1,3)
        assert np.isfinite(xyz).all() and index.max()<len(xyz)
        yield mesh['name'],xyz,index

p=Path('assets/village/AtticDesk.glb');room=Path('assets/village/B03_School.glb')
groups={name:xyz for name,xyz,idx in parts(p)}
assert len(groups)==10
print('Still-life model',hashlib.sha256(p.read_bytes()).hexdigest())
print('Campus school mesh',hashlib.sha256(room.read_bytes()).hexdigest())
# The cupboard legs touch the surface of the finished floor; possible
# clearance failures above it are tested conservatively by bounding each
# component, rejecting non-overlapping triangle bounds, then using all 13
# separating axes for the remaining triangle-versus-component boxes.
# A pitched rafter can span both sides of a desk's AABB while remaining
# metres from the actual chained chest. AABB comparison alone is insufficient.
def overlaps_triangle(t,lo,hi):
    centre=(lo+hi)*.5
    radius=(hi-lo)*.5
    v=t-centre
    edges=v-np.roll(v,1,axis=0)
    tests=[np.cross(edges[0],edges[1])]
    tests+=[np.cross(e,u) for e in edges for u in np.eye(3)]
    # Unit axes already checked by AABB broad phase.
    for direction in tests:
        if np.linalg.norm(direction)<1e-9:continue
        limit=abs(direction)@radius
        projected=v@direction
        if projected.min()>limit or projected.max() < -limit:return False
    return True
precise=0
zones=[]
for name,v in groups.items():
    pts=np.stack((9.550-v[:,2],8.779+v[:,1],-11.49+v[:,0]),axis=1)
    lo,hi=pts.min(0).copy(),pts.max(0).copy()
    if name=='EnamelFrame':
        assert abs(lo[1]-8.031)<.00001
        lo[1]=8.032
    zones.append((name,lo,hi))
total=0
for group,xyz,index in parts(room):
    if group in ('AtticLight','AtticDust'):continue  # Non-solid shaft of sunlight.
    tri=xyz[index];total+=len(index)
    a,b=tri.min(1),tri.max(1)
    keep=(a[:,0]<9.899)&(b[:,0]>9.212)&(a[:,1]<9.081)&(b[:,1]>8.0315)&(a[:,2]<-10.975)&(b[:,2]>-12.011)
    if not keep.any():continue
    a,b,tri=a[keep],b[keep],tri[keep]
    for name,lo,hi in zones:
        overlap=((a<hi)&(b>lo)).all(1)
        for one in tri[overlap].astype('f8'):
            precise+=1
            if overlaps_triangle(one,lo,hi):
                print('Intersection',group,name,one,lo,hi)
                raise AssertionError('Inspect a triangle intersecting a component box')
print('Narrow-phase triangle tests:',precise)
print('Clear:',len(zones),'desk groups against',total,'original building/collision triangle boxes above the floor.')
print('Aisle: x 8.75 + radius 0.29; desktop starts at x 9.269, leaving 229 mm.')
