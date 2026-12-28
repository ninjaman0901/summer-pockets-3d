"""Read the final binary independently. The pond and its QA API are read-only."""
from pathlib import Path
import sys,math,struct,json,io,hashlib
import numpy as np
from PIL import Image
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'aoN-pond'))
from check_pond import ground,Model
import pond
raw=(ROOT/'YoungBoar.glb').read_bytes()
meta=json.loads((ROOT/'geometry.json').read_text())
assert hashlib.sha256(raw).hexdigest()==meta['sha256']
magic,version,length,jlength,kind=struct.unpack_from('<4sIII4s',raw)
assert (magic,version,length,kind)==(b'glTF',2,len(raw),b'JSON')
d=json.loads(raw[20:20+jlength]);pos=28+jlength
assert len(raw)-pos==d['buffers'][0]['byteLength']
assert len(d['nodes'])==1 and d['nodes'][0]['mesh']==0
def block(k):
 b=d['bufferViews'][k]
 i=pos+b['byteOffset']
 return raw[i:i+b['byteLength']]
def attr(k):
 a=d['accessors'][k]
 t={5123:'<u2',5126:'<f4',5121:'u1'}[a['componentType']]
 return np.frombuffer(block(a['bufferView']),t).reshape(a['count'],-1)
for im in d['images']:
 image=Image.open(io.BytesIO(block(im['bufferView'])))
 image.verify()
print('embedded grain texture',image.size,image.mode)
data={}
allp=[];ntris=0
for i,prim in enumerate(d['meshes'][0]['primitives']):
 a={k:attr(t) for k,t in prim['attributes'].items()};indices=attr(prim['indices']).reshape(-1,3)
 p=a['POSITION'].astype(float);n=a['NORMAL'].astype(float)
 assert np.isfinite(p).all() and np.max(abs(np.linalg.norm(n,axis=1)-1))<.00001
 assert indices.min()==0 and indices.max()==len(p)-1
 f,g,h=p[indices].transpose((1,0,2))
 assert np.linalg.norm(np.cross(g-f,h-f),axis=1).min()>1e-12
 name=d['materials'][prim['material']]['name']
 print(name,len(p),len(indices))
 if i==0:
  edges=np.vstack([indices[:,[0,1]],indices[:,[1,2]],indices[:,[2,0]]])
  assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
  volume=np.einsum('ij,ij',f,np.cross(g,h)).sum()/6.
  assert .01<volume<.14
  print('watertight main body',round(volume,5),'m3')
 for tag,(a,b) in meta['mesh'][name]['tags'].items():
  data[tag]=p[a:b]
 allp.append(p);ntris+=len(indices)
P=np.vstack(allp)
local=np.array(meta['pond_local'])
origin=np.array([-546.,16.4,253.])
world=origin+local
yaw=np.deg2rad(meta['godot_yaw_degrees'])
c=math.cos(yaw);s=math.sin(yaw)
R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
def to_pond(arr):return arr@R.T+local
def groundset(p):
 x,y,z=p.T
 return np.stack([pond.height(x,z),ground(x,z,phase=0),ground(x,z,phase=1)])
hooves={}
for key in ['fore_near','fore_far','hind_near','hind_far']:
 foot=to_pond(np.vstack([data[key+'_left'][:10],data[key+'_right'][:10]]))
 offsets=foot[:,1]-groundset(foot)
 hooves[key]={'samples':len(foot),'pond_xyz':foot.mean(0).round(6).tolist(),'world_xyz':(foot.mean(0)+origin).round(6).tolist(),'embed_mm':[-round(float(offsets.max())*1000,3),-round(float(offsets.min())*1000,3)]}
 print(key,hooves[key])
 assert offsets.max()<-.002 and offsets.min()>-.016
nose=to_pond(data['nose'])
tip=nose[nose[:,1].argmin()]
wet=nose[nose[:,1]<0]
print('nose low point pond local',tip,'wet vertices',len(wet),'bed clearance',np.min(nose[:,1]-groundset(nose)))
assert len(wet)>=2 and -.008<tip[1]<0. and np.min(nose[:,1]-groundset(nose))>.002
X=to_pond(P)
print('extent local',np.ptp(P,axis=0))
print('occupied XZ',X[:,[0,2]].min(0),X[:,[0,2]].max(0))
print('pond root',local,'world root',world,'yaw',yaw)
rain=Model()
props={}
for part in rain.groups:
 if part=='RainMirror':continue
 tri=rain.triangles(part)
 keep=np.all((tri.min(1)<=X.max(0)) & (tri.max(1)>=X.min(0)),axis=1)
 props[part]=int(keep.sum())
print('conservative bounding-box overlaps with pond props (triangle count)',props)
report={'file':'YoungBoar.glb','sha256':meta['sha256'],'bytes':len(raw),'triangle_count':ntris,'world_xyz':world.tolist(),'pond_xyz':local.tolist(),'godot_rotation_degrees_y':meta['godot_yaw_degrees'],'godot_rotation_y':float(yaw),'local_dimensions_xyz_m':np.ptp(P,axis=0).round(6).tolist(),'forward_xyz':(R@np.array([0.,0.,1.])).round(6).tolist(),'hooves':hooves,'nose_low_pond_xyz':tip.round(6).tolist(),'nose_low_world_xyz':(origin+tip).round(6).tolist(),'nose_clearance_above_bed_mm':round(float(np.min(nose[:,1]-groundset(nose)))*1000,3),'nose_wet_vertices':len(wet),'props_aabb_overlap_triangles':props,'suggested_boxes_local_center_size':[[[0,.298,-.062],[.262,.47,.55]],[[0,.204,.31],[.167,.307,.266]]],'scope':'Offline binary verification with pond.height and two alternating 25 cm terrain triangulations. No Godot, no physics claim.'}
(ROOT/'placement.json').write_text(json.dumps(report,indent=2)+'\n')
