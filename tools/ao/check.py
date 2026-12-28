"""Independent GLB read-back: count disconnected standing stones, test the
closed blocker surfaces and check normals, texture provenance and budget."""
from pathlib import Path
import json,struct,sys,hashlib
from collections import Counter
import numpy as np
import cv2
cv2.setNumThreads(1)
data=Path(sys.argv[1]).read_bytes()
magic,ver,len0,jn,tag=struct.unpack_from('<4sIII4s',data,0)
assert (magic,ver,len0,tag)==(b'glTF',2,len(data),b'JSON') and jn%4==0
doc=json.loads(data[20:20+jn])
blen,btag=struct.unpack_from('<I4s',data,20+jn);blob=memoryview(data)[28+jn:]
assert blen==len(blob)==doc['buffers'][0]['byteLength'] and btag==b'BIN\0'
def view(vi):
 d=doc['bufferViews'][vi];offset=d['byteOffset'];end=offset+d['byteLength']
 assert offset%4==0 and end<=blen
 return blob[offset:end]
for tex in doc['images']:
 assert tex['mimeType']=='image/png' and 'uri' not in tex
 png=cv2.imdecode(np.frombuffer(view(tex['bufferView']),dtype='u1'),cv2.IMREAD_UNCHANGED)
 assert png.shape==(512,512,3)
assert len(doc['images'])==3 and all(a['alphaMode']=='OPAQUE' for a in doc['materials'])
def fetch(id):
 a=doc['accessors'][id]
 arr=np.frombuffer(view(a['bufferView']),dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']])
 arr=arr.reshape(a['count'],{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']])
 if 'min' in a:assert np.allclose(arr.min(0),a['min']) and np.allclose(arr.max(0),a['max'])
 assert np.isfinite(arr).all()
 return arr
def components(verts,tris,closed=False):
 v,c=np.unique(np.round(verts.astype(float),5),return_inverse=True,axis=0)
 p=list(range(len(v)))
 def find(a):
  while p[a]!=a:a=p[a]
  return a
 edges=Counter()
 for i,j,k in c.ravel()[tris]:
  assert len(set([i,j,k]))==3
  for a,b in [(i,j),(j,k),(k,i)]:
   p[find(a)]=find(b);edges[(a,b)]+=1
 if closed:assert all(x==1 and edges[b,a]==1 for (a,b),x in edges.items()),'open or nonmanifold'
 groups=np.array([find(i) for i in range(len(p))])
 return [v[groups==g] for g in np.unique(groups)]
count=0
for node in doc['nodes']:
 name=node['name'];pr=doc['meshes'][node['mesh']]['primitives'][0]
 attr={k:fetch(i) for k,i in pr['attributes'].items()}
 p=attr['POSITION'];n=attr['NORMAL']
 assert np.all(attr['COLOR_0'][:,3]==255)
 assert all(len(a)==len(p) for a in attr.values()) and np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-5)
 t=fetch(pr['indices']).reshape(-1,3)
 assert len(np.unique(t))==len(p)
 face=p[t]
 normal=np.cross(face[:,1]-face[:,0],face[:,2]-face[:,0])
 assert np.min(np.linalg.norm(normal,axis=1))>1e-10
 sign=(normal*n[t].mean(1)).sum(1)
 count+=len(t)
 print(name,len(t),'faces',int(sum(sign<0)),'negative smooth normal dot products')
 if name=='ThreeStones':
  bodies=components(p,t,True);assert len(bodies)==3
  xsorted=sorted(bodies,key=lambda q:q[:,0].mean())
  assert all(xsorted[i][:,0].max()<xsorted[i+1][:,0].min() for i in (0,1))
  print('Three separated heights:',[round(float(np.ptp(q[:,1])),4) for q in bodies])
 if name=='StoneAlcove':
  bodies=components(p,t,True)
  print('Alcove components',len(bodies));assert len(bodies)==7
 if name=='CitronSolids-colonly':
  bodies=components(p,t,True)
  print('Collision closed components',len(bodies));assert len(bodies)==4
  assert p[:,1].max()<2.31 and p[:,1].min()<-.2
 if name=='CitronSprays':
  assert 9<=np.ptp(p[:,0])<=10 and 7.5<=p[:,1].max()<=9.
assert 50000<=count<=150000,count
print('OK:',count,'triangles',hashlib.sha256(data).hexdigest())
