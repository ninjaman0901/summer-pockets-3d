"""Small static mesh and GLB writer for the western headland. No editor dependency."""
from orchard_support import *
from math import cos,sin,pi,tau,sqrt,hypot
from functools import lru_cache
from collections import defaultdict
import random
rng=random.Random(197771)
rr=rng.uniform
up=np.array([0.,1.,0.]);east=np.array([1.,0.,0.]);south=np.array([0.,0.,1.])
def axis(a):return np.array([cos(a),0.,sin(a)])
def mag(v):return math.sqrt(float(v@v))
def unit(v):
 l=mag(v);return v/l if l>1e-10 else up
def cross(a,b):return np.array((a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]))
def blend(a,b,t):return a+(b-a)*t
@lru_cache(None)
def col(s):return ((np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])+.055)/1.055)**2.4
def clamp(q):return min(1.,max(0.,q))
class Mesh:
 def __init__(self,name,mat):
  self.name=name;self.mat=mat
  self.v=[];self.c=[];self.n=[];self.uv=[];self.f=[]
 def pt(self,p,n,c,uv=(0.,0.)):
  i=len(self.v);self.v.append(p);self.n.append(n);self.c.append(c);self.uv.append(uv);return i
 def tri(self,i,j,k):self.f.append((i,j,k))
 def quad(self,a,b,c,d):self.f.extend(((a,b,c),(a,c,d)))
 def flat(self,arr,c):
  f=len(self.v);a,b,h=arr[:3];n=unit(cross(b-a,h-a))
  for j,v in enumerate(arr):self.pt(v,n,c[j] if isinstance(c,list) else c)
  for j in range(2,len(arr)):self.tri(f,f+j-1,f+j)
def tube(m,points,radii,n,color,rough=.0,seal=False):
 """Parallel-transported fluted taper, brushed flank and ambient contact."""
 roll=rr(-pi,pi);prev=axis(roll)
 base=len(m.v);modes=cos(roll*2.8)
 for j,p in enumerate(points):
  tangent=unit(points[min(j+1,len(points)-1)]-points[max(j-1,0)])
  if abs(tangent@prev)>.955:prev=up if abs(tangent[1])<.89 else south
  w=unit(cross(tangent,prev));v=cross(w,tangent);prev=v
  c=color[j] if isinstance(color,list) else color
  for k in range(n):
   a=k*tau/n;normal=v*cos(a)+w*sin(a)
   fluting=1.+rough*(.086*sin(3.*a+roll)+.038*cos(4*a+j*.52))
   amount=.91+.085*normal[1]+rough*(.123*cos(3*a+roll)+.064*sin(a*4.-j*.54))
   m.pt(p+normal*(radii[j]*fluting),normal,c*amount)
  if j:
   i=base+(j-1)*n
   for k in range(n):
    a=i+k;b=i+(k+1)%n
    m.quad(a,b,b+n,a+n)
 if seal:
  i=base+(len(points)-1)*n
  for k in range(1,n-1):m.tri(i,i+k,i+k+1)
def shoot(m,p,heading,width,height,bow,hue,tile,twist=0.,level=2,rolled=.06):
 """An arched anchored shoot (not a billboard). UV(128,245) is actual branch tip."""
 v=unit(heading);w=unit(cross(v,up if abs(v[1])<.999 else east));n=cross(w,v)
 w=w*cos(twist)+n*sin(twist);n=cross(w,v)
 seed=len(m.v);sx=tile%4;sy=tile//4
 # The UV anchor is exactly the middle of the first edge. Physical origin p
 # is in the wood, with the green base under the bark and the distal shoot out.
 for j in range(level+1):
  t=j/level;mid=p+heading*t+up*(4.*t*(1.-t)*bow)
  foil=unit(up*.79+axis(.45)*.066+v*.34+n*.072)
  tone=hue*(.62+.61*t)
  for k in (-1,0,1):
   local=mid+w*(k*width*.5)+n*(k*k*rolled*height)
   normal=unit(foil+w*(.28*k)+v*((t-.5)*.42))
   uv=((sx+(128.+k*127.)/256.)*.25,(sy+(245.-244.*t)/256.)*.25)
   m.pt(local,normal,tone*(1.-.052*k),uv)
  if j:
   a=seed+3*(j-1);m.quad(a,a+1,a+4,a+3);m.quad(a+1,a+2,a+5,a+4)
class Grove:
 def __init__(self):
  self.meshes={};self.spans=[];self.counts=defaultdict(int)
 def mesh(self,key,mat='timber'):
  if key not in self.meshes:self.meshes[key]=Mesh(key,mat)
  return self.meshes[key]
 def mark(self):self.before={k:len(m.v) for k,m in self.meshes.items()}
 def end(self,title,x,z):
  spans={k:(self.before.get(k,0),len(m.v)) for k,m in self.meshes.items() if self.before.get(k,0)<len(m.v)}
  self.spans.append((title,x,z,spans))
  v=np.vstack([np.array(self.meshes[k].v[i:j])for k,(i,j) in spans.items()])
  return v,float(np.hypot(v[:,0]-x,v[:,2]-z).max())
 def save(self,path,atlas):
  doc=dict(asset=dict(version='2.0',generator='West Headland | Mikan and Kuromatsu / private island study I'),
    scene=0,scenes=[{'nodes':[]}],nodes=[],meshes=[],bufferViews=[],accessors=[],materials=[],
    textures=[{'sampler':0,'source':0}],samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}])
  blob=bytearray()
  def view(data,target=None):
   item=dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
   if target:item['target']=target
   doc['bufferViews'].append(item);blob.extend(data);blob.extend(bytes(-len(blob)%4))
   return len(doc['bufferViews'])-1
  def attr(data,typ,c='f4',norm=False,bound=False):
   dtype={'f4':'<f4','u4':'<u4','u2':'<u2','u1':'u1'}[c]
   a=np.array(data,dtype=dtype)
   v=view(a.tobytes(),34963 if typ=='SCALAR' else 34962)
   val=dict(bufferView=v,componentType={'f4':5126,'u1':5121,'u2':5123,'u4':5125}[c],type=typ,count=len(a))
   if norm:val['normalized']=True
   if bound:val.update(min=a.min(0).tolist(),max=a.max(0).tolist())
   doc['accessors'].append(val);return len(doc['accessors'])-1
  doc['images']=[dict(name='WestBotanyInk',mimeType='image/png',bufferView=view(atlas))]
  mats={}
  for mat,rough in [('timber',.94),('shoots',.93),('rind',.56),('stone',.95),('herb',.95)]:
   mats[mat]=len(mats)
   pbr=dict(metallicFactor=0.,roughnessFactor=rough)
   val=dict(name='WestI_'+mat,pbrMetallicRoughness=pbr,doubleSided=True)
   if mat in ('shoots','herb'):
    pbr['baseColorTexture']={'index':0}
    val.update(alphaMode='MASK',alphaCutoff=.405)
   doc['materials'].append(val)
  for key,m in self.meshes.items():
   if not len(m.f):continue
   rgb=np.array(m.c);rgba=np.column_stack([rgb,np.ones(len(m.v))])
   attrs={'POSITION':attr(m.v,'VEC3',bound=True),'NORMAL':attr(m.n,'VEC3'),'COLOR_0':attr(np.clip(np.rint(rgba*255),0,255),'VEC4','u1',True)}
   if m.mat in ('shoots','herb'):attrs['TEXCOORD_0']=attr(m.uv,'VEC2')
   ind=attr(np.array(m.f).ravel(),'SCALAR','u2' if len(m.v)<65535 else 'u4')
   mesh=dict(name=key,primitives=[dict(mode=4,attributes=attrs,material=mats[m.mat],indices=ind)])
   doc['scenes'][0]['nodes'].append(len(doc['nodes']));doc['nodes'].append(dict(name=key,mesh=len(doc['meshes'])));doc['meshes'].append(mesh)
  doc['buffers']=[dict(byteLength=len(blob))]
  js=json.dumps(doc,separators=(',',':'),allow_nan=False).encode();js+=b' '*(-len(js)%4)
  raw=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\x00')+blob
  Path(path).write_bytes(raw)
