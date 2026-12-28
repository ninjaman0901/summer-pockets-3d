from pathlib import Path
import json,struct,numpy as np,os
P=Path(os.environ.get("P",Path.cwd()))
def read_glb(name):
 f=open(P/'assets/village'/f'{name}.glb','rb')
 f.seek(12);d=json.loads(f.read(struct.unpack('<I4x',f.read(8))[0]));b=f.read(struct.unpack('<I4x',f.read(8))[0])
 def read(i):
  a=d["accessors"][i]
  v=d["bufferViews"][a["bufferView"]]
  o=a.get('byteOffset',0)+v.get('byteOffset',0)
  dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  assert not v.get('byteStride')
  k={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]
  return np.frombuffer(b,dtype,a['count']*k,o).reshape(-1,k)
 ret={}
 for node in d['nodes']:
  assert set(node.keys())=={'mesh','name'}
  ret[node['name']]={}
  for j,prim in enumerate(d["meshes"][node["mesh"]]["primitives"]):
   m=d["materials"][prim["material"]]
   rgb=np.array(m['pbrMetallicRoughness'].get('baseColorFactor',[1]*4)[:3])
   srgb=np.uint8(np.rint(255*np.where(rgb>.0031308,1.055*rgb**(1/2.4)-.055,12.92*rgb)))
   ret[node['name']][m["name"]]=read(prim["attributes"]["POSITION"]),read(prim["indices"]).reshape(-1,3),''.join('%02x'%v for v in srgb)
 return ret
if __name__=='__main__':
 for kind in ['H_Tile','H_Blue']:
  h=read_glb(kind)
  print(kind)
  for node,ms in h.items():
   for i,(m,(p,t,col)) in enumerate(ms.items()):
    print('%s:%d %s %s nv=%d tri=%d'%(node,i,m,col,len(p),len(t)),p.min(0).round(4),p.max(0).round(4))
