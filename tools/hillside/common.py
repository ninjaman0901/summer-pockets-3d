"""J / all measurements in world metres. The previous I directory stays read-only."""
from pathlib import Path
from math import *
import os,sys,ast,struct,json,copy
import numpy as np
D=Path(__file__).resolve().parent
P=D.parent.parent
A=P/'assets/village'
B=Path(os.environ.get('HILL_SOURCE',str(P.parent/'Summer-Pockets-3D-P1-BreathingIsland-Preview'))).resolve()
I=B/'assets/village'
assert I!=A and I.exists()
Q=P/'proof/hillside'; W=Q/'measure'; W.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(P/'tools'))
from ground_sampler import GLB,grid,sample_field,XS,ZS
from seawall_surface import get,local,inverse,Field,horizontal as xz
def read(k,a=I):return get(a,k)
def dump(path,data):
 path=Path(path)
 path.write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False,default=lambda v:v.tolist())+'\n')
def wr(k,data,a=A):dump(a/(k+'.json'),data)
def gl(k,orig=True):return GLB((I if orig else A)/(k+'.glb'))
def sm(a,b,x):
 q=np.clip((x-a)/(b-a),0.,1.);return q*q*(3.-2*q)
def lens(v):return np.linalg.norm(v,axis=-1)
def dist(a,b):return float(lens(np.subtract(a,b)))
def arc(p):return np.r_[0.,np.cumsum(lens(np.diff(xz(p),axis=0)))]
def resamp(line,step=.36):
 p=np.asarray(line,float)
 t=arc(p);s=np.linspace(0,t[-1],int(np.ceil(t[-1]/step))+1)
 return np.stack([np.interp(s,t,x) for x in p.T],1)
def soften(p,it=1,sl=.22):
 v=np.asarray(p,float)
 for _ in range(it):v=np.vstack([v[0],np.stack([(1-sl)*v[:-1]+sl*v[1:],sl*v[:-1]+(1-sl)*v[1:]],1).reshape(-1,v.shape[1]),v[-1]])
 return v
def foot(p,line,limit=50.):
 """Distance, station, interpolated height, signed lateral (positive left by x,z axis)."""
 a=xz(p);shape=a.shape[:-1];q=a.reshape(-1,2);path=np.asarray(line,float);k=xz(path)
 d=np.full(len(q),limit*limit+1.);u=np.zeros((3,len(q)));s=arc(path)
 minq=q.min(0)-limit;maxq=q.max(0)+limit
 for j,(v,w) in enumerate(zip(k,k[1:])):
  if (np.minimum(v,w)>maxq).any() or (np.maximum(v,w)<minq).any():continue
  l=w-v;ll=s[j+1]-s[j]
  if ll<1.e-7:continue
  cut=(abs(q[:,0]-v[0])<limit+ll)&(abs(q[:,1]-v[1])<limit+ll)
  jj=np.flatnonzero(cut)
  dx,dz=(q[jj]-v).T;t=np.clip((dx*l[0]+dz*l[1])/(ll**2),0,1)
  n=(dx-t*l[0])**2+(dz-t*l[1])**2
  mask=n<d[jj];ii=jj[mask];d[ii]=n[mask]
  u[0,ii]=s[j]+ll*t[mask]
  u[1,ii]=path[j,1]+(path[j+1,1]-path[j,1])*t[mask]
  u[2,ii]=(l[0]*dz[mask]-l[1]*dx[mask])/ll
 return [v.reshape(shape) for v in (np.sqrt(d),*u)]
def normals(g,k,changed):
 p=g.read(k);n=g.read(k,'NORMAL');ix=g.read(k,'indices')
 one=np.zeros(len(p),bool);one[ix[changed[ix].any(1)]]=True
 t=ix[one[ix].any(1)]
 a,b,c=p[t].astype(float).transpose(1,0,2);f=np.cross(b-a,c-a);f[f[:,1]<0]*=-1.
 accum=np.zeros(p.shape,float)
 for j in range(3):np.add.at(accum,t[:,j],f)
 m=lens(accum);sel=one&(m>1e-8);n[sel]=accum[sel]/m[sel,None]
def save(g,edits=None,name=None):
 """Rewrite packed arrays including bounds and optional index truncation; no topology split at a contact."""
 edits={} if edits is None else edits
 doc=copy.deepcopy(g.doc);out=bytearray()
 assert len(doc['buffers'])==1 and not doc.get('images') and not doc.get('skins')
 assert len(set(a['bufferView'] for a in doc['accessors']))==len(doc['bufferViews'])==len(doc['accessors'])
 for i,a in enumerate(doc['accessors']):
  v=edits[i] if i in edits else g.access(i)
  assert v.ndim==2 and len(v) and np.isfinite(v).all()
  b=doc['bufferViews'][a['bufferView']];assert not a.get('byteOffset',0) and not b.get('byteStride',0)
  out.extend(b'\0'*(-len(out)%4));b.update(byteOffset=len(out),byteLength=v.nbytes)
  a.update(count=len(v))
  if 'min' in a:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  out.extend(v.tobytes())
 out.extend(b'\0'*(-len(out)%4));doc['buffers'][0]['byteLength']=len(out)
 h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
 path=A/(name or g.file.name)
 path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(out),len(h),b'JSON')+h+struct.pack('<I4s',len(out),b'BIN\0')+out)
 t=GLB(path)
 for k in t.meshes:
  assert t.read(k,'indices').max()<len(t.read(k)),k
def trim(g,k,keep,ed):
 m=g.meshes[k];ix=g.read(k,'indices')[keep];ids=np.unique(ix)
 for key,j in m['attributes'].items():ed[j]=np.ascontiguousarray(g.access(j)[ids])
 ed[m['indices']]=np.searchsorted(ids,ix).astype(ix.dtype).reshape(-1,1)
def put(q):return np.round(np.asarray(q,float),5).tolist()
def drape(x,f):return np.c_[np.asarray(x)[:,0],f(x),np.asarray(x)[:,-1]]
def detail(arr):
 return [round(float(s),5) for s in [np.min(arr),np.mean(arr),np.percentile(arr,95),np.max(arr)]]
