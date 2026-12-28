"""Report embedded anchors for the delivered N layout. No gameplay claims."""
from pathlib import Path
import struct,json,sys,numpy as np
if len(sys.argv)>1:sys.path.insert(0,sys.argv[1])
from reach_api import H
from make_camp import TENTS, BLOCKERS, HEARTH, SEAT, BOULDERS
b=Path('CampGrounded.glb').read_bytes()
n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);bb=b[28+n:]
def positions(i):
    p=d['meshes'][0]['primitives'][i]
    a=d['accessors'][p['attributes']['POSITION']]
    vi=d['bufferViews'][a['bufferView']]
    return np.ndarray((a['count'],3),dtype='<f4',buffer=bb,offset=vi.get('byteOffset',0),strides=(vi['byteStride'],4)).astype(float)
def level(p):
    return p[:,1]-H(p[:,0],p[:,2])
def metrics(i):
    p=positions(i)
    off=level(p)
    return dict(verts=len(p),depth_m=round(float(off.min()),5),height_m=round(float(off.max()),5),buried=int((off<0).sum()))
mat={d['materials'][i]['name']:metrics(i) for i in range(8)}
def count(p,x,z,r):
    return int(np.sum((np.hypot(p[:,0]-x,p[:,2]-z)<r)&(np.abs(level(p)+.1)<.00001)))
foot=positions(2);roc=positions(4);rack=positions(5)
# The fork posts taper and lean. Their terminal disc straddles its
# center's anchor height by ~3 mm; inspect every vertex and the center.
def foot_depth(s):
    x=HEARTH[0]+s*.774;z=HEARTH[1]
    q=np.unique(rack[(np.hypot(rack[:,0]-x,rack[:,2]-z)<.085)&(level(rack)<0.)],axis=0)
    a=level(q)
    assert len(q)==11 and a.min()>-.104 and a.max()<-.096 and abs(a.mean()+.10)<.0001
    return dict(n=len(a),mean=float(a.mean()),low=float(a.min()),high=float(a.max()))
stats=dict(material_depths=mat,
  embedded_tent_skirt_vertices=[count(foot,x,z,1.8) for x,z,*v in TENTS],
  embedded_upright_depths=[foot_depth(s) for s in (-1,1)],
  seated_stone_vertices=count(roc,*SEAT,.66),
  back_stone_groups=[count(roc,x,z,max(rx,rz)*1.26) for x,z,rx,rz,h in BOULDERS])
assert min(stats['embedded_tent_skirt_vertices'])>=40

assert stats['seated_stone_vertices']>=12
assert min(stats['back_stone_groups'])>=12
route=np.array(json.loads(Path('placement.json').read_text())['approach'])
samples=np.vstack([np.linspace(a,b,100) for a,b in zip(route,route[1:])])
d=np.array(BLOCKERS)
clearance=(np.linalg.norm(samples[:,None,:]-d[None,:,:2],axis=2)-d[None,:,2]).min()
assert clearance>.5
stats.update(approach_min_margin_to_estimated_blockers_m=round(float(clearance),4))
print(json.dumps(stats,indent=2))
