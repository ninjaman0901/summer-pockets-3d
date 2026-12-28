"""GLB v2 indexed floor reader + 2-D route & buffer tests. No project imports."""
from pathlib import Path
import struct,json,math,hashlib
import numpy as np
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n')
class Glb:
 def __init__(self,path):
  self.path=Path(path)
  self.raw=self.path.read_bytes()
  tag,version,size,l,what=struct.unpack_from('<4sIII4s',self.raw)
  assert (tag,version,size,what)==(b'glTF',2,len(self.raw),b'JSON')
  self.doc=json.loads(self.raw[20:20+l]);self.off=28+l
  self.nodes={n['name']:n for n in self.doc['nodes'] if 'mesh' in n}
 def buf(self,i):
  b=self.doc['bufferViews'][i];o=self.off+b.get('byteOffset',0)
  return memoryview(self.raw)[o:o+b['byteLength']]
 def accessor(self,i):
  a=self.doc['accessors'][i];b=self.doc['bufferViews'][a['bufferView']]
  t={5121:'u1',5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
  n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  s=np.dtype(t).itemsize
  v=np.ndarray((a['count'],n),dtype=t,buffer=self.buf(a['bufferView']),offset=a.get('byteOffset',0),strides=(b.get('byteStride',s*n),s))
  if a.get('normalized',False):v=v.astype('f4')/np.iinfo(t).max
  return v
 def mesh(self,key):
  node=self.nodes[key];assert not {'matrix','translation','scale','rotation'}.intersection(node)
  g=self.doc['meshes'][node['mesh']]['primitives'];assert len(g)==1
  g=g[0];assert g.get('mode',4)==4
  return self.accessor(g['attributes']['POSITION']).astype(float),self.accessor(g['indices']).reshape(-1,3),g
class Ground:
 """Use actual indexed faces. The hand-edited seaward mesh has missing cells."""
 def __init__(self,p):
  self.glb=Glb(p);v,t,g=self.glb.mesh('IslandGround-col');pts=v[t]
  local=((pts[:,:,0].min(1)<-317)&(pts[:,:,0].max(1)>-445)&(pts[:,:,2].min(1)<244)&(pts[:,:,2].max(1)>85))
  self.nos=np.nonzero(local)[0];self.pts=pts[local]
  self.lut={}
  for f,tri in enumerate(self.pts):
   (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=tri
   det=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0)
   if abs(det)<1e-10:continue
   a=(z2-z0)/det;b=(x0-x2)/det;c=(z0-z1)/det;d=(x1-x0)/det
   gx=a*(y1-y0)+c*(y2-y0);gz=b*(y1-y0)+d*(y2-y0)
   row=(x0,y0,z0,a,b,c,d,gx,gz,int(self.nos[f]))
   for i in range(math.floor(min(x0,x1,x2)/2),math.floor(max(x0,x1,x2)/2)+1):
    for j in range(math.floor(min(z0,z1,z2)/2),math.floor(max(z0,z1,z2)/2)+1):self.lut.setdefault((i,j),[]).append(row)
 def sample(self,x,z):
  for x0,y0,z0,a,b,c,d,gx,gz,fi in self.lut.get((math.floor(x/2),math.floor(z/2)),()):
   u=x-x0;v=z-z0;t=a*u+b*v;s=c*u+d*v
   if min(t,s,1-t-s)>=-1e-7:return float(y0+u*gx+v*gz),float(gx),float(gz),fi
  return -1000.,0.,0.,-1
 def y(self,x,z):return self.sample(x,z)[0]
 def p(self,x,z,dy=0.):return np.array([x,self.y(x,z)+dy,z],float)
class Walks:
 def __init__(self,path):
  self.data=Path(path)
  base=read(self.data/'west_headland_routes.json')['routes']
  self.routes={k:np.array(v['points']) for k,v in base.items()}
  self.qa={k:np.array(v) for k,v in read(self.data/'west_headland_qa.json').items()}
  self.all={**self.routes,**self.qa}
  seg=np.unique(np.concatenate([np.stack([v[:-1,::2],v[1:,::2]],axis=1) for v in self.all.values()]),axis=0)
  self.seg=seg
  self.rows=self.parts(seg)
 @staticmethod
 def parts(seg):
  a,b=seg.transpose(1,2,0);u,v=b-a
  return a[0],a[1],u,v,1./np.maximum(u*u+v*v,1e-16)
 def near(self,x,z):
  a,b,u,v,w=self.rows;dx=x-a;dz=z-b;t=np.clip((dx*u+dz*v)*w,0.,1.)
  return math.sqrt(np.min((dx-t*u)**2+(dz-t*v)**2))
 def dist(self,v):
  q=np.asarray(v);return np.array([self.near(*p) for p in q])
def nearby(project):
 a=Path(project)/'assets/village'
 d=read(a/'groves.json')
 filt=lambda rows:[v for v in rows if -445<v[0]<-317 and 104<v[2]<250]
 return filt(d['trees']),filt(d['rocks'])
