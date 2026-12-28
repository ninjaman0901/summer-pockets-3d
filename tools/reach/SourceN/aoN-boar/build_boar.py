"""A small wild boar drinking. Geometry, fur, pose and materials authored here.
Coordinates: Y up, +Z along sagittal axis toward nose, metres. The origin is
on the pond's water datum. No external assets, hidden reference, script or audio.
"""
from pathlib import Path
from math import pi,sin,cos,tau,sqrt
import numpy as np, json, sys, struct, hashlib, zlib, random
from functools import lru_cache
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'aoN-pond'))
import pond
ORIGIN=np.array([.865,0.,-6.775])
YAW=-46.
def xz(x,z):
 c=cos(np.deg2rad(YAW));s=sin(np.deg2rad(YAW))
 return ORIGIN[0]+c*x+s*z, ORIGIN[2]-s*x+c*z
def bed(x,z):
 return pond.height(*xz(x,z))
rand=random.Random(1542123)
u=rand.uniform
def v(a,b,c):return np.array([a,b,c],float)
X=v(1,0,0);Y=v(0,1,0);Z=v(0,0,1)
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-14)
def mix(a,b,x):return a+(b-a)*x
def ramp(a,b,x):
 x=np.clip((x-a)/(b-a),0.,1.)
 return x*x*(3-2*x)
@lru_cache(None)
def col(h):
 c=np.array(list(bytes.fromhex(h)),float)/255.
 return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def paint(c):return col(c) if isinstance(c,str) else np.asarray(c)
def blend(a,b,x):
 return mix(paint(a),paint(b),np.asarray(x)[...,None])
def png(a):
 def ch(k,b):return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
 raw=b''.join(b'\0'+r.tobytes() for r in a)
 return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',a.shape[1],a.shape[0],8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b'')
# Fine guard hairs follow the top line, down the hocks, and toward the snout.
def fiber():
 rng=np.random.default_rng(11451)
 w=768;h=512
 V,U=np.mgrid[:h,:w]
 buff=np.zeros((h,w))
 for count,length,strength in [(16000,27,.52),(42000,14,.8),(23000,7,.64)]:
  a=rng.uniform(-.02,1.02,count);b=rng.uniform(-.02,1.02,count)
  z=a*1.1-.46;y=.65-.72*b
  slope=.24+1.43*ramp(.57,.14,y)+.33*np.sin(z*16+y*7.2)+.12*np.sin(z*34-y*21)
  slope=mix(slope,1.5,ramp(.25,.12,y))
  neck=ramp(.20,.39,z+.25*(y-.3))
  slope=mix(slope,2.23+.12*np.sin(y*20-z*16),neck)
  slope+=rng.normal(0,.118,count)
  s=length*rng.uniform(.45,1.32,count)
  tone=(rng.normal(0,12,count)+rng.exponential(5,count)-5)*strength
  for i in range(length):
   f=i/length
   d=s*f
   dx=np.floor(w*a-d*np.cos(slope-.067*f)).astype(int)
   dy=np.floor(h*b+d*np.sin(slope-.067*f)).astype(int)
   np.add.at(buff,(dy%h,dx%w),tone*(1.-f*.72))
 buff=207+.80*buff+.05*(np.roll(buff,1,axis=0)+np.roll(buff,1,axis=1)+np.roll(buff,-1,axis=0)+np.roll(buff,-1,axis=1))
 return png(np.repeat(np.clip(buff,142,255).astype('u1')[:,:,None],3,axis=2))
class Batch:
 def __init__(self,name,rough,ds=False):
  self.name=name;self.rough=rough;self.ds=ds;self.tags={};self.p=[];self.c=[];self.i=[];self.uv=[];self.count=0
 def add(self,p,i,c,uv=None,tag=None):
  p=np.asarray(p).reshape(-1,3)
  if tag:self.tags[tag]=[self.count,self.count+len(p)]
  self.p.append(p);self.i.append(np.asarray(i,int).reshape(-1,3)+self.count)
  self.c.append(np.broadcast_to(paint(c).reshape(-1,3),p.shape))
  self.count+=len(p)
  if uv is not None:self.uv.append(uv)
 def finish(self):
  p=np.vstack(self.p);c=np.vstack(self.c);i=np.vstack(self.i)
  n=np.zeros_like(p)
  a,b,d=p[i].transpose(1,0,2)
  normal=np.cross(b-a,d-a)
  area=np.linalg.norm(normal,axis=-1)
  assert area.min()>1.e-11,(self.name,area.min())
  for j in i.T:np.add.at(n,j,normal/np.sqrt(area[:,None]))
  n=unit(n); assert np.isfinite(n).all() and np.linalg.norm(n,axis=-1).min()>.999
  return p,n,np.clip(c,0.,1.),i,(np.vstack(self.uv) if self.uv else None)
BODY=Batch('Acorn coat',.95)
DRY=Batch('Sable points',.87,True)
WET=Batch('Wet leather',.33)
def write():
 d={'asset':{'version':'2.0','generator':'Mossbank / young boar, original sculpture'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'YoungBoar','mesh':0}],'meshes':[{'name':'YoungBoar','primitives':[]}],'buffers':[{}],'bufferViews':[],'accessors':[],'materials':[],'textures':[{'source':0}],'images':[]}
 buf=bytearray()
 def block(data,target=None):
  while len(buf)%4:buf.extend(b'\0')
  space={'buffer':0,'byteOffset':len(buf),'byteLength':len(data)}
  if target:space['target']=target
  d['bufferViews'].append(space);buf.extend(data);return len(d['bufferViews'])-1
 def attr(arr,kind,comp=5126,pos=False):
  b=block(arr.tobytes(),34963 if kind=='SCALAR' else 34962)
  a={'bufferView':b,'type':kind,'count':len(arr),'componentType':comp}
  if pos:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
  if comp==5121:a['normalized']=True
  d['accessors'].append(a);return len(d['accessors'])-1
 d['images'].append({'name':'Bristle grain','mimeType':'image/png','bufferView':block(fiber())})
 info={}
 for batch in (BODY,DRY,WET):
  p,n,c,i,uv=batch.finish()
  attrib={'POSITION':attr(p.astype('<f4'),'VEC3',pos=True),'NORMAL':attr(n.astype('<f4'),'VEC3'),'COLOR_0':attr(np.rint(np.c_[c,np.ones(len(c))]*255).astype('u1'),'VEC4',5121)}
  assert len(p)<65535
  mat={'roughnessFactor':batch.rough,'metallicFactor':0.}
  if uv is not None:
   attrib['TEXCOORD_0']=attr(uv.astype('<f4'),'VEC2')
   mat['baseColorTexture']={'index':0}
  d['meshes'][0]['primitives'].append({'attributes':attrib,'indices':attr(i.ravel().astype('<u2'),'SCALAR',5123),'material':len(d['materials'])})
  d['materials'].append({'name':batch.name,'pbrMetallicRoughness':mat,'doubleSided':batch.ds})
  info[batch.name]={'vertices':len(p),'triangles':len(i),'tags':batch.tags}
  print(batch.name,len(p),len(i))
 while len(buf)%4:buf.extend(b'\0')
 d['buffers'][0]['byteLength']=len(buf)
 jb=json.dumps(d,separators=(',',':')).encode()
 jb+=b' '*(-len(jb)%4)
 data=struct.pack('<4sIII4s',b'glTF',2,28+len(jb)+len(buf),len(jb),b'JSON')+jb+struct.pack('<I4s',len(buf),b'BIN\0')+buf
 (ROOT/'YoungBoar.glb').write_bytes(data)
 (ROOT/'geometry.json').write_text(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'mesh':info,'pond_local':ORIGIN.tolist(),'godot_yaw_degrees':YAW},indent=2))
def spline(profile,s):
 # Bounded, slope-limited piecewise cubic Hermite.
 a=np.array(profile)
 h=a[:,0];v=a[:,1:]
 sec=np.diff(v,axis=0)/np.diff(h)[:,None]
 m=.5*(sec[:-1]+sec[1:]);m=np.where(sec[:-1]*sec[1:]<=0.,0.,np.sign(m)*np.minimum(abs(m),2*np.minimum(abs(sec[:-1]),abs(sec[1:]))))
 m=np.vstack([sec[0],m,sec[-1]])
 j=np.clip(np.searchsorted(h,s)-1,0,len(h)-2)
 w=h[j+1]-h[j];t=np.clip((s-h[j])/w,0,1)
 return tuple(mix(v[j,k],v[j+1,k],t*t*(3-2*t))+w*t*(1-t)*((1-t)*m[j,k]-t*m[j+1,k]) for k in range(v.shape[1]))
# Z, breadth, top and underside. High shoulder saddle, falling croup.
saddle=[
 (-.363,.004,.376,.359),(-.356,.046,.407,.315),(-.338,.080,.445,.284),
 (-.303,.106,.474,.26),(-.255,.123,.494,.245),(-.180,.137,.516,.237),
 (-.103,.145,.538,.222),(-.035,.149,.554,.211),(.054,.146,.567,.209),
 (.128,.135,.559,.218),(.179,.125,.54,.225),(.223,.112,.507,.231),
 (.266,.088,.461,.247),(.29,.05,.413,.266),(.318,.005,.338,.31)]
H=v(0,.274,.335);D=v(0,-.792,.61052436);B=v(0,.61052436,.792)
# From poll to nose bridge. u dorsal, t nasal, x transverse.
skull=[
 (-.175,.065,.06,-.066),(-.123,.099,.092,-.089),(-.072,.109,.112,-.102),
 (-.03,.111,.116,-.109),(.026,.104,.111,-.115),(.064,.096,.097,-.109),
 (.113,.082,.073,-.095),(.155,.069,.054,-.08),(.207,.054,.044,-.063),
 (.255,.045,.041,-.049),(.283,.043,.04,-.038),(.301,.039,.033,-.031)]
def face(t,u,x=0.):return H+t*D+u*B+x*X
def tx(t,u):
 r,top,bot=spline(skull,t)
 return r*np.sqrt(np.maximum(0,1.-((u-(top+bot)*.5)/((top-bot)*.5))**2))
# Each foot has a different stance. z indicates the centre of the cleft.
feet=[('fore_near',.087,.222),('fore_far',-.086,.123),('hind_near',.088,-.259),('hind_far',-.091,-.185)]
def leg(name,x,z):
 y=float(bed(x,z));f=1 if x>0 else -1
 a=[(y+.012,x,z-.002,.013,.017),(y+.036,x,z-.008,.019,.023),(y+.063,x,z-.016,.020,.021)]
 if name.startswith('fore'):
  a+=[(y+.114,x-.002*f,z-.022,.022,.024),(y+.150,x-.002*f,z-.028,.027,.03),
      (.21,x-.002*f,mix(.146,z,.42)-.016,.031,.036),(.267,.083*f,.129,.043,.055),
      (.339,.073*f,.129,.063,.087),(.418,.061*f,.127,.060,.085),(.481,.054*f,.114,.03,.044)]
 else:
  a+=[(y+.109,x,z-.037,.021,.024),(y+.135,x,z-.047,.025,.029),
      (y+.171,x-.004*f,z-.031,.029,.036),(.28,x-.006*f,mix(-.22,z,.68)+.022,.045,.063),
      (.315,.074*f,-.222+.42*(z+.23),.059,.084),(.368,.065*f,-.244+.22*(z+.23),.066,.088),(.45,.045*f,-.252,.039,.052)]
 return a
def union(a,b,d):
 return np.minimum(a,b)-.25/d*np.maximum(0.,d-np.abs(a-b))**2
def field(x,y,z):
 r,top,bot=spline(saddle,z)
 mid=(top+bot)/2.;rad=(top-bot)/2.
 side=np.sqrt((x/r)**2+((y-mid)/rad)**2)
 body=np.maximum((side-1.)*r,np.maximum(saddle[0][0]-z,z-saddle[-1][0]))
 t=(y-H[1])*D[1]+(z-H[2])*D[2];b=(y-H[1])*B[1]+(z-H[2])*B[2]
 r,top,bot=spline(skull,t)
 face=np.sqrt((x/r)**2+((b-(top+bot)*.5)/((top-bot)*.5))**2)
 head=np.maximum((face-1)*r,np.maximum(skull[0][0]-t,t-skull[-1][0]))
 brow=np.sqrt(((t-.026)/.043)**2+((b-.074)/.025)**2+((abs(x)-.061)/.035)**2)
 head=union(head,(brow-1)*.03,.016)
 # shallow eye sockets, naso-frontal stop
 head+=.006*np.exp(-((t-.048)/.023)**2-((b-.048)/.021)**2)
 f=union(body,head,.042)
 for foot,a,c in feet:
  seq=leg(foot,a,c)
  cx,cz,rx,rz=spline(seq,y)
  k=np.sqrt(((x-cx)/rx)**2+((z-cz)/rz)**2)
  k=np.maximum((k-1)*rx,np.maximum(seq[0][0]-y,y-seq[-1][0]))
  f=union(f,k,.013+.023*ramp(.19,.28,y))
 return f
def surface(step=.0125):
 # Centroidal surface nets on a regular signed-distance lattice.
 axes=[np.arange(a,b,step) for a,b in ((-.19,.198),(-.05,.606),(-.404,.595))]
 x,y,z=np.meshgrid(*axes,indexing='ij',sparse=True)
 f=field(x,y,z)
 s=f<0.;assert not any(np.any(np.take(s,[0,-1],axis=i)) for i in range(3))
 ids=np.full(np.array(f.shape)-1,-1,dtype=int)
 nodes=np.zeros(ids.shape+(3,),float);mass=np.zeros(ids.shape)
 loops=[]
 for j in range(3):
  q=np.array(np.nonzero(np.diff(s,axis=j))).T
  a=f[tuple(q.T)];b=f[tuple((q+np.eye(3,dtype=int)[j]).T)]
  vtx=q.astype(float);vtx[:,j]+=a/(a-b)
  quad=[]
  for i,l in [(-1,-1),(0,-1),(0,0),(-1,0)]:
   loc=q.copy();loc[:,(j+1)%3]+=i;loc[:,(j+2)%3]+=l
   nodes[tuple(loc.T)]+=vtx;mass[tuple(loc.T)]+=1;quad.append(loc)
  loops.append((a,np.stack(quad,axis=1)))
 k=mass>0
 ids[k]=np.arange(k.sum())
 p=np.array([a[0] for a in axes])+step*nodes[k]/mass[k,None]
 ff=[]
 for a,q in loops:
  m=ids[tuple(np.moveaxis(q,-1,0))]
  m[a>0]=m[a>0,::-1]
  flip=np.sum((p[m[:,0]]-p[m[:,2]])**2,axis=1)>np.sum((p[m[:,1]]-p[m[:,3]])**2,axis=1)
  m[flip]=np.roll(m[flip],1,axis=1)
  ff.extend([m[:,[0,1,2]],m[:,[0,2,3]]])
 tri=np.vstack(ff)
 edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
 edges=edges[np.lexsort((edges[:,0],edges[:,1]))]
 assert np.all(edges[np.lexsort((edges[:,1],edges[:,0]))]==edges[:,::-1])
 for smooth in (.45,.32):
  avg=np.zeros_like(p);np.add.at(avg,edges[:,0],p[edges[:,1]])
  p=mix(p,avg/np.bincount(edges[:,0])[:,None],smooth)
 return p,tri
def coat(p,tex=True):
 x,y,z=np.moveaxis(p,-1,0);x=abs(x)
 t=(y-H[1])*D[1]+(z-H[2])*D[2];b=(y-H[1])*B[1]+(z-H[2])*B[2]
 r,top,bot=spline(saddle,z)
 base=blend('533824','795031',ramp(.26,.49,y)*.78)
 # High, warm, broken grizzle lines, ghosted by the new darker second coat.
 wave=.009*np.sin(15*z+.6)+.008*np.sin(38*z+21*y)
 stripe=.5+.5*np.sin(85*(y-wave)-13*z)
 gold=ramp(.095,.14,x)*ramp(.32,.39,y)*ramp(.54,.45,y)*ramp(.143,-.038,z)*(.5+.5*np.cos(y*17+z*28))
 base=blend(base,'af7850',stripe**2*.325*gold)
 base=blend(base,'36251c',ramp(.086,.004,top-y)*ramp(.284,.204,z)*.86)
 base=blend(base,'3c2c25',ramp(.31,.123,y)*ramp(.30,.212,z)*.94)
 base=blend(base,'ad8361',ramp(.265,.20,y)*ramp(.11,.055,x)*ramp(.127,.039,z)*ramp(-.22,-.108,z)*.46)
 h=blend('583a2c','795137',ramp(.077,-.066,b))
 h=blend(h,'392823',np.exp(-((t-.05)/.056)**2-((b-.037)/.029)**2)*.92)
 h=blend(h,'b58a62',np.exp(-((t-.064)/.080)**2-((b-.079)/.018)**2)*.62)
 h=blend(h,'aa8865',np.exp(-((t-.142)/.117)**2-((b+.045)/.029)**2)*.68)
 h=blend(h,'42312b',ramp(.215,.298,t)*.89)
 base=blend(base,h,ramp(.221,.36,z+.56*(y-.19)))
 noise=np.sin(y*33+z*24+x*43)*.055+np.sin(y*77-z*31+x*9)*.04+np.sin(z*95+y*38)*.045+np.sin(143*z+y*124)*.034
 return base*(1+noise[...,None])*(1.45 if tex else .87)
def body():
 p,i=surface()
 x,y,z=p.T
 uv=np.stack([(z+.46+.013*np.sin(y*20+x*3))/1.1,(.65-y+.5*abs(x)*ramp(.388,.558,y))/.72],axis=-1)
 BODY.add(p,i,coat(p),uv)
 return p,i
def loop(rows,flip=False,cap=True):
 m,n=np.asarray(rows).shape[:2]
 a=np.arange((m-1)*n).reshape(m-1,n);b=np.roll(a,-1,axis=1)
 f=np.stack([a,b,b+n,a,b+n,a+n],axis=2).reshape(-1,3)
 if cap:
  x=np.arange(n);y=np.roll(x,-1)
  f=np.concatenate([f,np.stack([x*0+n*m,y,x],1),np.stack([x*0+n*m+1,x+n*(m-1),y+n*(m-1)],1)])
 return f[:,::-1] if flip else f
def loft(batch,p,c,flip=False,tag=None):
 p=np.asarray(p);c=np.asarray(c)
 batch.add(np.vstack([p.reshape(-1,3),p[0].mean(0),p[-1].mean(0)]),loop(p,flip),np.vstack([c.reshape(-1,3),c[0].mean(0),c[-1].mean(0)]),tag=tag)
def tube(batch,path,radii,colors,n=7,tag=None):
 path=np.stack(path);axis=unit(np.gradient(path,axis=0))
 theta=np.arange(n)*tau/n
 R=Y if abs(axis[0,1])<.79 else X
 p=[];c=[]
 for pt,F,r,color in zip(path,axis,radii,colors):
  T=unit(np.cross(F,R));R=unit(np.cross(T,F))
  p.append(pt+r*(np.cos(theta[:,None])*R+np.sin(theta[:,None])*T))
  c.append(np.tile(paint(color),(n,1)))
 loft(batch,p,c,tag=tag)
def roundel(batch,pt,R,T,N,r,t,d,colors,n=12):
 p=[];c=[]
 for a,b,color in zip([-.77,-.09,.47,.83,.986],[.64,1.,.89,.56,.15],colors):
  p.append([pt+N*(d*a)+b*(R*(r*cos(i*tau/n))+T*(t*sin(i*tau/n))) for i in range(n)])
  c.append([paint(color)]*n)
 loft(batch,p,c,np.dot(np.cross(R,T),N)<0)
def lock(start,target,side,width,color,bulge=None):
 if bulge is None:bulge=v(0,0,0)
 a=unit(side)*width
 mid=mix(start,target,.54)+bulge
 DRY.add([start-a,start+a,mid-.52*a,mid+.48*a,target],[(0,1,2),(1,3,2),(2,3,4)],paint(color)*np.array([[.72],[.79],[1.08],[1.04],[1.23]]))
def toes():
 for name,x,z in feet:
  for s in [-1,1]:
   p=[];c=[]
   for h,r,t,d,colr in [(-.0075,.0095,.021,.006,'291f1c'),(.006,.0115,.024,.007,'3a2b24'),(.017,.012,.021,.002,'4b372e'),(.034,.009,.0135,-.008,'302120')]:
    a=[];colors=[]
    for j in range(10):
     theta=tau*j/10
     xx=x+.010*s+r*cos(theta)+.003*s*(-sin(theta))
     zz=z-t*sin(theta)+d
     a.append(v(xx,float(bed(xx,zz))+h,zz));colors.append(col(colr))
    p.append(a);c.append(colors)
   loft(DRY,p,c,tag=name+('_right' if s>0 else '_left'))
   pt=v(x+s*.014,float(bed(x,z))+.051,z-.030)
   tube(DRY,[pt+Y*.006,pt-Z*.003,pt-Y*.011-Z*.005],[.006,.007,.001],['44302a','3e2e26','5a4741'],6)
def muzzle():
 # Broad flattened nasal disc with a rolled edge, twin slant nostrils,
 # minute creases where the upper lip joins the narrower lower jaw.
 p=[];c=[]
 for t,r,k,b,h in [(.281,.040,.034,-.003,'3c2a25'),(.292,.045,.037,-.003,'4a3128'),(.301,.048,.037,-.003,'684238'),(.314,.048,.038,-.004,'744b40'),(.319,.044,.034,-.004,'815649'),(.320,.032,.024,-.004,'755044'),(.321,.009,.009,-.004,'684235')]:
  ring=[];rgb=[]
  for j in range(20):
   a=tau*j/20
   ring.append(face(t,b+k*sin(a),r*cos(a)*(1.-.09*sin(a))))
   rgb.append(col(h)*(.82+.18*sin(a)))
  p.append(ring);c.append(rgb)
 loft(WET,p,c,tag='nose')
 for s in [-1,1]:
  center=face(.321,.003,.022*s)
  T=unit(X+.29*s*B);U=unit(np.cross(D,T))
  roundel(WET,center,T,U,D,.011,.016,.002,['4e312a','54352b','281714','211412','150e0d'])
  # Jaw/chin is deliberately narrower and stops behind the snout.
  points=[]
  for t,b in [(.138,-.053),(.16,-.05),(.19,-.041),(.226,-.034),(.25,-.031),(.276,-.028),(.292,-.022)]:
   points.append(face(t,b,s*(tx(t,b)+.0005)))
  tube(DRY,points,[.001,.002,.0021,.0021,.002,.0018,.0009],['36221c']*7,5)
  for j in range(5):
   t=.192+.019*j;b=-.013+u(-.005,.01)
   a=face(t,b,(tx(t,b)-.003)*s)
   reach=u(.019,.034)
   end=a+v(s*reach,-reach*.47,reach*.44)
   lock(a,end,D,.00078,'a48365',Y*.002)
 p=[];c=[]
 for t,r,k,b,h in [(.193,.037,.012,-.042,'5b4335'),(.238,.034,.014,-.042,'705342'),(.272,.031,.015,-.043,'634335'),(.284,.025,.014,-.042,'4d352b'),(.294,.011,.009,-.041,'3f2c26')]:
  p.append([face(t,b+k*sin(j*tau/12),r*cos(j*tau/12)) for j in range(12)]);c.append([col(h)]*12)
 loft(DRY,p,c,tag='jaw')
def eyes():
 for s in [-1,1]:
  t=.046;b=.05;off=.0005
  a=(tx(t+off,b)-tx(t-off,b))/(2*off)
  e=(tx(t,b+off)-tx(t,b-off))/(2*off)
  T=unit(D+X*(s*a));N=unit(X*s-D*a-B*e);U=unit(np.cross(T,N))*s
  P=face(t,b,s*tx(t,b))-.003*N
  # Small, almond-shaped and deep-set. Amber lower iris, shaded upper lid.
  roundel(DRY,P-N*.002,T,U,N,.020,.013,.006,['37221d','3f2b22','402921','241715','211817'])
  roundel(WET,P,T,U,N,.014,.0098,.006,['2c2019','221611','39261b','160f0d','110c0b'])
  for sign in [-1,1]:
   path=[P+.017*T*k+.010*sign*U*(1-k*k)**.73+N*(.0007+.002*(1-k*k)) for k in np.linspace(-1,1,9)]
   tube(DRY,path,[.001,.0018,.002,.0023,.0024,.0019,.0018,.0016,.001],['493020' if sign<0 else '291c17']*9,5)
  roundel(WET,P+N*.0058+T*.003+U*.002,T,U,N,.0017,.00115,.0006,['493729','8f7962','c8ad8e','d8cdb6','e3d5bb'],7)
def ears():
 for s in [-1,1]:
  # A narrow base rising into a scooped, outward-flaring triangular pinna.
  C=v(s*.083,.353,.302)
  V=v(s*(.084 if s>0 else .066),.117 if s>0 else .137,.054 if s>0 else .037)
  R=unit(v(s*.72,-.15,-.65));R=unit(R-V*np.dot(R,V)/np.dot(V,V))
  A=unit(np.cross(R,V))*s
  width=[(0.,.031),(.20,.049),(.44,.045),(.68,.034),(.88,.018),(.96,.0095),(1.,.0026)]
  def pt(t,w,back=0.):
   r=float(spline(width,t)[0])
   q=C+V*t+R*((w+.12*t)*r)+A*(r*(.43*w*w-.19)+.012*sin(3.8*t)-back)
   q[1]+=.004*w*sin(t*pi)
   return q
  rows=[];c=[]
  for t,_ in width:
   line=[];colors=[]
   for w in np.linspace(-1,1,11):
    line.append(pt(t,w))
    skin=blend('5c3b32','8f6050',ramp(.18,.76,t))
    skin=blend(skin,'bf976e',.52*ramp(.53,.9,abs(w)))
    skin=blend(skin,'3d2b21',max(ramp(.81,1.,abs(w)),ramp(.77,1.,t)))
    colors.append(skin)
   for w in np.linspace(.95,-.95,9):
    line.append(pt(t,w,.006+.014*sin(t*pi)*(1-w*w)))
    colors.append(blend('65432d','34241d',t))
   rows.append(line);c.append(colors)
  loft(DRY,rows,c,flip=s<0)
  for edge in [-1,1]:
   for j in range(39):
    t=u(.07,.89);end=min(.992,t+u(.059,.18))
    a=pt(t,edge*u(.72,1.))
    b=pt(end,edge*u(.12,.64))-R*(edge*u(.001,.002))+A*u(.004,.010)
    lock(a-A*.002,b,R,.00145,rand.choice(['946e4e','bf9b72','aa835e','785235']),A*.003)
   for j in range(25):
    t=u(.07,.88);end=min(.99,t+u(.03,.084))
    a=pt(t,edge*.96)
    b=pt(end,edge)+R*edge*u(.002,.008)-A*.001
    lock(a-A*.001,b,V,.00115,rand.choice(['5a402a','755437','8e6849']),A*.0015)
def tail():
 path=[v(-.003,.410,-.321),v(-.003,.410,-.35),v(.004,.4,-.371),v(.012,.382,-.382),v(.018,.35,-.389),v(.022,.323,-.400),v(.026,.298,-.413),v(.031,.282,-.413)]
 tube(DRY,path,[.014,.013,.009,.007,.007,.007,.009,.005],['5b402e','634430','4e3525','5f412b','664531','4f3929','36251e','2b201c'],9,tag='tail')
 for _ in range(42):
  a=path[-3]+v(u(-.006,.006),u(-.021,.001),u(-.004,.004))
  b=path[-1]+v(u(-.002,.022),u(-.034,-.005),u(-.017,.005))
  lock(a,b,v(u(-.5,.5),0,u(-.5,.5)),u(.0013,.0034),rand.choice(['281f19','4a3126','674634']),-Z*.005)
def tufts(p,i):
 # Distinctive shoulder crest, ragged cheek and a few broken edge hairs.
 n=np.zeros_like(p);a,b,c=p[i].transpose(1,0,2)
 for j in i.T:np.add.at(n,j,np.cross(b-a,c-a))
 n=unit(n)
 x,y,z=p.T
 pigment=coat(p,False)
 for which,mask,k in [('ridge',(n[:,1]>.76)&(y>.466)&(z>-.25)&(z<.241),530),('beard',(n[:,1]<-.45)&(z>.205)&(z<.38)&(y>.105)&(y<.286),161),('belly',(n[:,1]<-.54)&(z<.071)&(z>-.207)&(y<.264)&(y>.2),145),('face',(abs(n[:,0])>.68)&(z>.244)&(z<.378)&(y>.204)&(y<.37),181)]:
  choices=np.flatnonzero(mask).tolist()
  for j in rand.choices(choices,k=k):
   N=n[j];pt=p[j]; dark=pigment[j]
   if which=='ridge':
    f=ramp(-.25,.075,pt[2])*ramp(.245,.132,pt[2])
    d=N*(.008+.021*f)-Z*(.016+.024*f)+X*u(-.009,.009)
    color=mix(dark,col('30211b'),.44*f)
    d*=u(.46,.99);width=u(.0013,.0038)
   elif which=='beard':
    d=N*.011+v(u(-.006,.006),u(-.026,-.014),u(-.021,-.008));color=dark;width=u(.0014,.0042)
   elif which=='belly':
    d=N*.008+v(u(-.006,.006),u(-.017,-.004),u(-.023,-.009));color=dark;width=u(.002,.0056)
   else:
    d=N*.009+v(0,u(-.017,-.006),u(-.028,-.010));color=dark;width=u(.0016,.004)
   if which!='ridge':
    d*=.66 if which=='beard' else .78; width*=.52
   a=pt-.0035*N+v(u(-.002,.002),0,u(-.002,.002));b=a+d
   lock(a,b,np.cross(d,N)+N*u(-.009,.009),width,color*u(.67,1.34),N*.0016)
if __name__=='__main__':
 p,i=body()
 toes();muzzle();eyes();ears();tail();tufts(p,i)
 write()
