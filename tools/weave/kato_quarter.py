"""09 · Fold the harbour terraces into the hillside, and continue the public lane past A02.
Use python -B tools/weave/kato_quarter.py --before <08 originals> --out <empty staging tree>.
The originals may be the extracted local rollback set. All coordinates are Godot metres;
new joins are design choices, not surveyed or animated distances. Does not edit a live game.
"""
from pathlib import Path
import sys,hashlib,copy,json,struct,argparse
import numpy as np
# Run from the project root, including when testing a staged recipe.
sys.path.insert(0,str(Path.cwd()/'tools'))
from ground_sampler import GLB,grid,sample_field,XS,ZS
arg=argparse.ArgumentParser()
arg.add_argument('--before',type=Path,required=True)
arg.add_argument('--out',type=Path,required=True)
opt=arg.parse_args()
V=Path('assets/village')
A=opt.out/V
assert opt.out.resolve() not in (Path.cwd().resolve(),opt.before.resolve())
A.mkdir(exist_ok=True,parents=True)
(opt.out/'lighting').mkdir(exist_ok=True,parents=True)
def old(f):
 p=opt.before/f
 if not p.is_file():p=Path(f)
 return p
checks={
 'assets/village/HarborRidgeStudy.glb': '8af31a16c199ba069a780e4acb4183ad79d700644cb143e67311f3c0962ef2c7',
 'assets/village/PortHillsideAlleys.glb': '98d8577ac47eb2344c0f040ba097acc10534f9a2be6549536c3e2f53f4a3e8d7',
 'assets/village/kato_walk.json': '9934dfc732a71940d7d41bf50fe08316ba71d0c3e78699f7b1043f0d4c0b4868',
 'assets/village/harbor_ridge_study.json': '5ecf3aa5b4c70d07d81a7f060657b294dd9750ffca53efbef6b2fbcfd5304ef7',
 'assets/village/ground.glb': '6029d439c152c7d87090638b620a940b182428795d0258ac37810c4b8d6c0617',
 'assets/village/terrain_contract.json': '3788e0c34c019b8d9d8a4fe42095bc182d1bf515432ce01c767fe816749a1ec6',
 'assets/village/dock_homes.json': '65b677b588ef6aa169dfe59546f7cead123a3158167216adda74e2accc0ce45c',
 'proof/continuity/grass-saddle/grade.npz': '73e54c6222a5f2af17305e9be47a9b9cb737e2e0d51732374bcf3ad4f8fcca30',
 'tools/ground_sampler.py': '8e9d9917c82a70d77e285175a368a3e7b8a26d99e7af60094933105b4855c420',
 'lighting/saddle_axis.dat': '6abc89cdf2505a39013e7d4f7007251a8822dcf48a9718683ef6a3191b6ea7e2',
}
for k,h in checks.items():
 if hashlib.sha256(old(k).read_bytes()).hexdigest()!=h:raise ValueError('Unexpected source: '+k)
def rec(k):return json.loads(old(V/(k+'.json')).read_text())
def wr(k,doc):(A/(k+'.json')).write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n')
def xz(p):return np.asarray(p)[...,[0,-1]]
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
def unpack(g,k):
 return g.read(k)[g.read(k,'indices')]
def blend(a,b,f):return a+f*(b-a)
def blur(a,steps):
 for _ in range(steps):
  for c in [0,1]:
   b=np.roll(a,1,axis=c)+np.roll(a,-1,axis=c)
   a=.25*(b+2.*a)
 return a
def rect(x,z,x0,x1,z0,z1):
 return np.hypot(np.maximum(x0-x,np.maximum(0,x-x1)),np.maximum(z0-z,np.maximum(0,z-z1)))
# The range boundaries are from recreating the actual B.deck calls in Episode Lane.
# They apply before any triangle changes. No inference from a face's colour or a
# bounding box, no deletion of signs/steps that happen to share the same material.
P=GLB(old(V/'PortHillsideAlleys.glb'))
R=GLB(old(V/'HarborRidgeStudy.glb'))
K='RidgeMantle-col'; H='PortAlleysSolids-colonly'
r=rec('harbor_ridge_study');ep=rec('kato_walk')
road=np.array(rec('terrain_contract')['trails']['CountryRoad'])
bridge=unpack(P,H)
edges=[0,1218,2880,4500,5946,7380,8802,9672,9906,10128,10332,10572]
treads=[]
for index,(a,b) in enumerate(zip(edges,edges[1:])):
 n=(b-a)//6
 tops=bridge[a+n*4:b]
 lo=np.vstack((tops[::2,0],tops[-2,1])).astype(float)
 hi=np.vstack((tops[1::2,2],tops[-1,1])).astype(float)
 if not index:
  lo,hi=lo[:101],hi[:101]
 # Keep the heights of the actual bearing deck, not the overlying visual texture.
 mid=(lo+hi)*.5
 treads.append((mid,lo,hi,[1.021,.816,.816,.816,.816,.816,.797,.732,.732,.732,.732][index]))
assert dist(xz(treads[0][0][-1]),xz(ep['rise'][73]))<.005
# The start post of a third-row safety rail and its collision used to stick
# through the tiled eave. Start it in the opening between the two roofs,
# shifting the matching ends of all three tubes, the post, and the solid.
for item,begin,end in [('MetalTrim',4556,5808),(H,10848,10908)]:
 source=P.read(item)
 verts=np.unique(P.read(item,'indices')[begin:end])
 anchor=verts[source[verts,2]<-10.0]
 assert len(anchor)>0 and source[anchor,2].min()>-10.25
 source[anchor]+=[-.172,.148,1.628]
 assert source[anchor,2].min()>-8.63
keep={}
for k,n in [('SplitStone',7048),(H,10572),('Stonework',7068),('StreetCast',10956),('MetalTrim',648),('TimberWood',0),('PlasterWall',0)]:
 mask=np.ones(len(P.read(k,'indices')),bool);mask[:n]=False
 mark={H:(10956,10968),'TimberWood':(96,120),'PlasterWall':(48,60)}.get(k)
 if mark:
  i,j=mark
  xyz=unpack(P,k)[i:j]
  assert (abs(xyz[...,0]+105.13)<.67).all() and (abs(xyz[...,2]-17.1)<.67).all()
  mask[i:j]=False
 trim(P,k,mask,keep)
 print('09 RETIRE',k,(~mask).sum(),'keep',mask.sum())
save(P,keep)
# The grid has three resolutions. Use the declared X/Z positions, never the
# obsolete heights in the early survey. Suppressed rows affect checker parity.
decl=np.load('proof/continuity/grass-saddle/grade.npz')
X=decl['X']; Z=np.r_[decl['Z'],24.5:29.:.5]
rawgrid=grid(GLB(V/'ground.glb').read('IslandGround-col'))
vp=R.read(K); vi=R.read(K,'indices');vt=R.read(K,'COLOR_0')
iu,iv=X.searchsorted(vp[:,0]),Z.searchsorted(vp[:,2])
ix=np.arange(len(X)*len(Z)).reshape(len(X),len(Z))
oldxyz=ix[iu,iv]
grid0=sample_field(rawgrid,XS,ZS,X[:,None],Z[None,:])
prior=grid0-.10;prior[iu,iv]=vp[:,1]
# Local refinement at 12.5 cm, including the former 50 cm cells at the five rows.
u=np.arange(-114.,-4.+.01,.125);v=np.arange(-51.,27.50+.01,.125)
x,z=np.meshgrid(u,v,indexing='ij')
base=sample_field(rawgrid,XS,ZS,x,z)
skin=sample_field(prior,X,Z,x,z)
def channel(i,fill):
 t=np.full_like(prior,fill);t[iu,iv]=vt[:,i]
 return sample_field(t,X,Z,x,z)
soil=channel(2,145.)
color=channel(0,0.)
slope=channel(1,0.)
earth=skin.copy()
# Use a native surface, not a slab. Each visited row keeps the measured
# crossfall, front-step datum and sightline; retaining earth fades between them.
crown=np.full_like(base,-100.)
away=np.full_like(base,100.)
roadedge=np.full_like(base,100.)
front=np.zeros_like(base)
def box(x0,x1,z0,z1):
 return np.s_[np.searchsorted(u,x0):np.searchsorted(u,x1,'right'),np.searchsorted(v,z0):np.searchsorted(v,z1,'right')]
def nearest(rectangle,p,b=6.):
 return foot(np.stack([x[rectangle],z[rectangle]],-1),p,b)
for j,(centre,low,high,w) in enumerate(treads):
 W=4.65
 sl=box(centre[:,0].min()-W,centre[:,0].max()+W,centre[:,2].min()-W,centre[:,2].max()+W)
 line=centre; station=arc(line)
 # Sparse decimation is unsafe near the ramps. Restrict each projection to
 # the local bounding box of its segment rather than traversing the island.
 d=np.full_like(x[sl],9.); level=np.zeros_like(d)
 for k,(a,b) in enumerate(zip(line,line[1:])):
  r0,r1=np.minimum(a,b)-W,np.maximum(a,b)+W
  cut=box(r0[0],r1[0],r0[2],r1[2]); aa=tuple(slice(c.start-s.start,c.stop-s.start) for c,s in zip(cut,sl))
  dx,dz=b[0]-a[0],b[2]-a[2];ll=np.hypot(dx,dz)
  if ll<.0001:continue
  xx,zz=x[cut]-a[0],z[cut]-a[2]
  t=np.clip((xx*dx+zz*dz)/ll**2,0,1)
  dist0=np.hypot(xx-t*dx,zz-t*dz)
  left=(zz*dx-xx*dz)/ll
  cross=((high[k,1]-low[k,1])*(1-t)+(high[k+1,1]-low[k+1,1])*t)
  side=1 if (high[k,2]-a[2])*dx-(high[k,0]-a[0])*dz>0 else -1
  h=blend(a[1],b[1],t)+np.clip(left*side/(2*w),-.5,.5)*cross
  up=(dist0<d[aa])
  level[aa][up]=h[up]; d[aa][up]=dist0[up]
 edge=d-w
 edge+=.017*np.sin(x[sl]*3-z[sl]*2.1)+.020*np.sin(x[sl]*1.8+z[sl]*2.7)
 near=edge<away[sl]
 level+=.008*np.cos(1.42*x[sl]-.72*z[sl])*sm(-.04,-.7,edge)
 front[sl][near]=level[near]
 away[sl]=np.minimum(away[sl],edge)
 roadedge[sl]=np.minimum(roadedge[sl],edge)
 crown[sl]=np.maximum(crown[sl],level-.05-np.maximum(edge,0.)*.77)
# Take a smooth envelope, holding the nearest tread level and shoulder for the
# first 20 cm. Never raise soil across a low neighbour's window, porch or sill.
hill=np.maximum(base-.115,skin)
fill=blend(hill,np.maximum(hill,crown),sm(3.18,1.64,away))
fill=blur(fill,11)
fill=blend(fill,front-.014-.11*np.maximum(0,away),sm(.60,.035,away))
for hx,hy,hz,w,d,h in rec('dock_homes')[:30]:
 da=rect(x,z,hx-d/2,hx+d/2,hz-w/2,hz+w/2)
 fill=np.minimum(fill,hy-.042+da*1.10+3.*sm(.67,.10,away))
# Avoid a dirt bulge at the existing ferry-side tie. The existing stone ramp
# is on native ground. Keep the join slightly under, not a vertical step.
cross=rect(x,z,-55.4,-44.91,-9.6,-4.31)
fill=blend(fill,np.maximum(skin,fill),sm(1.3,0.,cross))
lawn=np.minimum(1.,sm(3.,2.2,away))
earth=blend(earth,np.maximum(earth,fill),lawn)
earth=np.where(away<.43,np.maximum(earth,base+.027*sm(.26,-.16,away)-.11*sm(.05,.43,away)),earth)
# Avoid embossing a path over the high mineral-finish stretch already in soil.
tone=6.+26.*sm(-.24,-.03,roadedge)+138.*sm(-.065,.18,roadedge)
soil=blend(soil,tone,sm(.31,.098,roadedge))
color=blend(color,44.+10.*np.sin(.32*x+z),sm(.81,.10,roadedge))
# Hide the former lip under a naturally rising shoulder; do not draw a second
# parallel farm path over the grass. Leave the public lower path unmodified.
tail=np.array(ep['rise'][73:])
sl=box(-110,-52,3,22)
ds,sta,ty,sy=nearest(sl,tail,11.)
xx,zz=x[sl],z[sl]
edge=sm(-54.80,-61.,xx)*sm(-107.,-100.,xx)*sm(5.,9.4,zz)
# True distance to the existing CountryRoad, rather than a horizontal cutoff.
dr=nearest(sl,road[242:330],8.)[0]
edge*=sm(1.8,4.3,dr)
depth=(.34+.095*np.sin(xx*.37)+.11*np.sin(.18*xx-.58*zz))
depth+=1.10*np.exp(-((xx+79)/10.65)**2)+.56*np.exp(-((xx+65)/6.4)**2)
depth*=sm(1.45,8.,dr+.38*np.sin(.41*xx))
wear=sm(8.9,2.0,ds)
bank=base[sl]+edge*wear*(depth+.026*np.sin(1.29*xx+.86*zz))-.092
earth[sl]=np.where(bank>base[sl]-.08,np.maximum(earth[sl],bank),earth[sl])
# Reconnect to the dirt walk in a short sloping turn immediately after the last
# doors. The toe runs across the contour rather than dropping over a 1:1 bank.
farm=soften([ep['rise'][72],[-55.28,8.897,12.94],[-56.56,8.47,14.74],
 [-57.70,7.846,17.03],[-58.45,7.15,19.41],[-59.83,6.54,20.63],[-61.89,5.32,21.44],
 [-63.58,4.52,22.60],road[300]],3,.22)
sl=box(-69,-51,9,27.25)
d,s,h,c=nearest(sl,farm,5)
xx,zz=x[sl],z[sl]
slope_start=sm(.015,.75,s)
weight=sm(3.6,1.12,d)*slope_start
# Shape only the wooded side of the lower farm track, not the farm track.
dr=nearest(sl,road[280:325],6.)[0]
weight*=sm(.78,1.34,dr)
target=h+.068*np.clip(c,-1.,1.)
target=np.maximum(target,base[sl]+.027-.14*sm(.68,1.14,d))
# The inside shoulder crosses an older bench. A capsule 35 cm off centre
# touched that bench, lost its footing and landed below. Blend enough real
# material into a bounded-grade fan, not a second mesh or a player fix.
toe=(d<1.04)&(s>7.2)&(s<14.6)
support=np.where(toe, np.maximum(target,base[sl]+.043), -200.)
for lap in range(27):
 for ax in (0,1):
  support=np.maximum(support,np.maximum(np.roll(support,1,ax),np.roll(support,-1,ax))-.125*.549)
 diag=np.maximum(np.roll(support,1,0), np.roll(support,-1,0))
 support=np.maximum(support,np.maximum(np.roll(diag,1,1),np.roll(diag,-1,1))-.125*np.sqrt(2.)*.549)
support=blur(support,3)
target=np.maximum(target,blend(target,support,sm(6.8,8.45,s)*sm(15.7,13.90,s)*sm(1.79,.77,d)))
earth[sl]=blend(earth[sl],target,weight*sm(.06,1.55,s))
color[sl]=np.maximum(color[sl],np.clip(184+11*np.sin(1.6*xx)*np.cos(.97*zz),0,240)*sm(1.00,.29,d)*slope_start)
soil[sl]=blend(soil[sl],144.,slope_start*sm(.25,1.25,s)*sm(1.18,.67,d))
# The lane arcs past the existing pole and rear cottage into the mouths of two
# inhabited lanes. Do not cross the residence, mimic a road behind the compound
# or plant another branch in the untouched woodland to the west.
returning=soften([r['saddle'][-1],[-95.44,18.84,-29.62],[-94.87,18.67,-31.21],
 [-93.28,18.49,-31.85],[-90.64,18.30,-31.85],[-87.9,18.09,-31.34],
 [-85.20,17.97,-29.54],[-81.33,17.72,-26.60],[-77.20,16.95,-25.21],
 [-73.61,16.01,-24.34],[-69.78,14.89,-23.82],[-66.38,13.75,-23.68],
 [-64.93,13.25,-23.94],[-62.85,12.24,-24.47],[-60.24,11.10,-24.71],
 [-56.45,10.45,-24.70],[-54.125,10.18,-24.60]],3,.23)
spur=soften([r['court'][-1],[-65.08,14.50,-21.17],[-65.,13.86,-22.61],[-65.,13.26,-23.94]],2)
sl=box(-101,-52,-38.50,-16.4)
d,s,h,c=nearest(sl,returning,8)
d1,s1,h1,c1=nearest(sl,spur,4)
xx,zz=x[sl],z[sl]
# Blend the narrower return with the measured mouth of the side lane.

use=sm(.93,-.13,d1-d)*sm(1.49,.68,d1)
target=blend(h+.016*np.minimum(1.,abs(c)),h1,use)
# Fan one shared grade, instead of rounding the ends of two separate ribbons.
plane=13.26-.362*(xx+65.)+.376*(zz+23.94)
target=blend(target,plane,sm(2.47,1.11,np.hypot(xx+65.,zz+23.94)))

width=np.interp(s,[0.,3.,9.,19.,25.,34.,41.,50.],[1.245,1.18,1.091,1.058,.973,.935,.752,.755])
spur_d=nearest(sl,np.vstack((r['court'][-8:-1],spur)),3)[0]
front_d=nearest(sl,np.vstack((r['saddle'][-10:-1],returning[:17])),4)[0]
rim=np.minimum.reduce([d-width,spur_d-.997,front_d-1.238])
rim+=.021*np.sin(2.25*xx-.89*zz)+.015*np.sin(.65*xx+1.55*zz)
# Eave-to-eave clearance controls the earth lip beside the fifth-row houses.
outer=blend(5.08,1.80,sm(-66.,-59.,xx))
weight=sm(outer,.075,rim)*np.maximum(sm(.0,1.56,s),sm(.0,.56,s1)*sm(1.7,.9,d1))
weight*=sm(-54.12,-55.26,xx)*sm(-97.34,-96.18,xx)
for x0,x1,z0,z1,_ in r['occupied_frontages']:
 weight*=sm(.34,1.62,rect(xx,zz,x0,x1,z0,z1))
for hx,hy,hz,w,dep,_ in rec('dock_homes')[:30]:
 if hx>-54. or abs(hz+24.6)>6:continue
 ds=rect(xx,zz,hx-dep/2,hx+dep/2,hz-w/2,hz+w/2)
 weight*=sm(.105,.763,ds)
weight*=sm(-19.91,-20.40,zz)
# Keep the high toe and the rim of the small approach walls undisturbed.
weight*=1.-sm(.4,1.4,abs(xx+65.09))*sm(-22.21,-20.84,zz)
target=np.maximum(target,base[sl]+.044-.14*sm(.23,.9,rim))
earth[sl]=blend(earth[sl],target,weight)
# Same finish as actual gate ground; no separate deck or rigid curbs.
paint=(7.+22.*sm(-.30,-.068,rim)+132.*sm(-.08,.19,rim))
cover=sm(.29,.10,rim)
soil[sl]=np.minimum(soil[sl],blend(195.,paint,cover))
color[sl]=np.maximum(color[sl],sm(.60,.13,rim)*42.)
def read_f(centres):
 return np.fmax(sample_field(earth,u,v,centres[:,0],centres[:,-1]),sample_field(rawgrid,XS,ZS,centres[:,0],centres[:,-1]))
def pline(p):
 a=resamp(p,.18)
 h=read_f(a)
 grade=np.diff(h)/np.diff(arc(a))
 print('09 grade',np.round(a[0],2),round(arc(a)[-1],2),'max',round(abs(grade).max(),3),'peak at',a[abs(grade).argmax()].round(2),'nominal peak error',round(abs(h-a[:,1]).max(),2))
 return put(np.c_[a[:,0],h,a[:,2]])
for j,(centre,_,_,_) in enumerate(treads):pline(centre)
rn=pline(returning);join=pline(spur);down=pline(farm)
# Replace only cells touched by grading. Unchanged core/adjacent vertices keep
# their source index. A 0.50-m perimeter cell resolves to 4x4 subcells; all
# intermediate edge points are interpolated on the original adjacent segment.
u8=np.rint(np.clip(soil,0.,255.)).astype(np.uint8)
changed=(abs(earth-skin)>1.e-6)|(abs(color-channel(0,0.))>.5)|(abs(u8-channel(2,145.))>.51)
changed&=(earth>base-.0001)|(skin>base-.0001)
watch=np.zeros_like(prior,bool)
for xi in [np.searchsorted(X,u,'left'),np.searchsorted(X,u,'right')-1]:
 for zi in [np.searchsorted(Z,v,'left'),np.searchsorted(Z,v,'right')-1]:
  # Both neighbours of every active vertex, including exact grid lines.
  ii,jj=np.where(changed)
  for di in [-1,0]:
   for dj in [-1,0]:
    watch[xi[ii]+di,zi[jj]+dj]=True
print("affected", x[changed].min(),x[changed].max(),z[changed].min(),z[changed].max())
assert not watch[X<u[0],:].any() and not watch[:,Z<v[0]].any()
assert not watch[X>=u[-1],:].any() and not watch[:,Z>=v[-1]].any()
cut=watch[iu[vi].min(1),iv[vi].min(1)]
k0=X.searchsorted(u[:-1],'right')-1
k1=Z.searchsorted(v[:-1],'right')-1
repl=watch[k0[:,None],k1[None,:]]
active=earth>base+.0003
oldcell=np.zeros_like(prior,bool)
oldcell[iu[vi].min(1),iv[vi].min(1)]=True
live=repl & (oldcell[k0[:,None],k1[None,:]]|active[:-1,:-1]|active[1:,:-1]|active[:-1,1:]|active[1:,1:])
ii,jj=np.where(live)
a=(ii*len(v)+jj); b=a+1; c=b+len(v);d=a+len(v)
# Match old checkerboard where the step already is 0.125; preserve unedited
# old halves at every seam. New interior faces use even/odd diamond split.
even=(ii+jj)%2==0
even=np.where(~(changed[ii,jj]|changed[ii+1,jj]|changed[ii,jj+1]|changed[ii+1,jj+1]),(k0[ii]+k1[jj])%2==0,even)
tri=np.stack([a,b,np.where(even,c,d),np.where(even,a,b),c,d],axis=-1).reshape(-1,3)
local=np.unique(tri.ravel())
mapping=np.full(x.shape,-1,int)
ok=(vp[:,0]>=u[0])&(vp[:,0]<=u[-1])&(vp[:,2]>=v[0])&(vp[:,2]<=v[-1])
mapping[u.searchsorted(vp[ok,0]),v.searchsorted(vp[ok,2])]=np.flatnonzero(ok)
fresh=local[mapping.flat[local]<0]
mapping.flat[fresh]=len(vp)+np.arange(len(fresh))
intended=mapping.flat[local]
way=np.vstack((vi[~cut],mapping.ravel()[tri])).astype(vi.dtype)
points=np.vstack((vp,np.zeros((len(fresh),3),'f4')))
points[intended]=np.stack((x.flat[local],earth.flat[local],z.flat[local]),1)
col=np.vstack((vt,np.full((len(fresh),4),255,'u1')))
col[intended,0]=np.rint(color.flat[local])
col[intended,2]=u8.flat[local]
norm=np.vstack((R.read(K,'NORMAL'),np.zeros((len(fresh),3),'f4')))
n0=np.zeros_like(norm)
a,b,c=points[way].transpose(1,0,2)
f=np.cross(b-a,c-a)
assert f[:,1].min()>1e-8
for j in range(3):np.add.at(n0,way[:,j],f)
size=lens(n0)
use=intended[size[intended]>1.e-9]
norm[use]=n0[use]/size[use,None]
col[use,1]=np.rint(255.*sm(.843,.31,norm[use,1]))
assert np.isfinite(points).all()
print('09 TERRAIN previous/final vertices,triangles',len(vp),len(points),len(vi),len(way),'touched_cells',watch.sum(), 'edit_XZ',x[changed].min(),x[changed].max(),z[changed].min(),z[changed].max())
print('09 TOPOLOGY preserved faces',len(vi)-cut.sum(),'regraded faces',len(tri),'open or orphan vertices',int((size<1.e-9).sum()))
# Rare pruned unreferenced points in old terrain may be left out by local replacement.
if (size<1.e-9).any():
 valid=np.unique(way)
 way=np.searchsorted(valid,way).astype(way.dtype)
 points,norm,col=points[valid],norm[valid],col[valid]
save(R,{0:points,1:norm,2:col,3:way.reshape(-1,1)})
# Keep the native material's horizon-facing normal data in step with the north
# half of the affected streets only. Derive it from the regraded visible earth.
xx,zz=np.meshgrid(np.arange(-144.,28.25,.25),np.arange(-100.,-27.75,.25))
axis=np.fromfile(old(Path('lighting/saddle_axis.dat')),'uint8').reshape(289,689,2)
actual=np.fmax(sample_field(rawgrid,XS,ZS,xx,zz),sample_field(earth,u,v,xx,zz))
prior_at=np.fmax(sample_field(rawgrid,XS,ZS,xx,zz),sample_field(skin,u,v,xx,zz))
touch=abs(actual-prior_at)>.0001
mask=blur(touch.astype(float),4)>.000001
dz,dx=np.gradient(blur(actual,4),.25)
tilt=-np.stack([dx,dz],axis=-1)/np.sqrt(1.+dx*dx+dz*dz)[...,None]
axis[mask]=np.rint(tilt[mask]*127.+128.).astype('uint8')
axis.tofile(opt.out/'lighting/saddle_axis.dat')
# Preserve former travel station numbers for westward movement tests; only
# the *real* lane is drawn by the atlas. From its new mouth use CountryRoad.
ep['signs'].pop(4)
ep['retaining_panels']=0
ep['rise']=ep['rise'][:72]+down
ep['scenic']=ep['scenic'][:66]+down+put(road[299:252:-1])
r['back_lane']=rn
r['court_join']=join
r['street']=r['street']+rn[1:]
r['field_turn']=down
r['note']='09: the public street bends beyond the gate to the fifth front lane; a short link rejoins the side court. Designed gameplay links, not mapped canon. No paved lane across A02 or its western woods. Swan-neck farm turn uses CountryRoad, not the former parallel deck.'
# Re-seat complete trees. The runtime grower verifies actual root and eye-level
# clearance against the same paths. New stands irregularly fill the former bed.
rows=r['trees']; shrubs=r['bracken']
def height(p):
 x,z=p[0],p[2]
 if not (u[0]<x<u[-1] and v[0]<z<v[-1]):return p[1]
 return float(read_f(np.array([p[:3]]))[0])
def scoredistance(p,vec):
 return float(foot(np.asarray(p)[None,:],vec,5.)[0][0])
def blocked(p,spread):
 if p[0]<-102. or p[0]>-51. or p[2]<-37. or p[2]>27:return False
 return (min(scoredistance(p[:3],q) for q in (returning,spur,farm))<spread)
moved=[]; roots=0; thinned=0; pruned_shrubs=0
for row in rows+shrubs:
 if not (-111.<row[0]<-45. and -38.<row[2]<26.):continue
 h=height(row)
 former=np.fmax(sample_field(skin,u,v,row[0],row[2]),sample_field(rawgrid,XS,ZS,row[0],row[2]))
 if abs(h-former)>.012 and abs(h-row[1])>.045:row[1]=round(h,5);roots+=1
for row in rows:
 if blocked(row,2.22):
  moved.append(row)
for row in moved:rows.remove(row)
for row in list(shrubs):
 if blocked(row,1.48):
  shrubs.remove(row); pruned_shrubs+=1
rng=np.random.default_rng(9473)
def spread(west,south,east,north,gap,number):
 sites=[]
 # Keep a clear public edge and avoid masking either old road mouth.
 xy=np.asarray(rows)[:,[0,2]]
 for x0,z0 in rng.uniform([west,south],[east,north],(number*38,2)):
  if len(sites)>=number:break
  if not (x0< -57 and z0> -23.5):continue
  if z0<8.0+.61*np.sin(.31*x0) or z0>14.9+.33*np.sin(.71*x0):continue
  if np.min(np.linalg.norm(xy-[x0,z0],axis=-1))<gap:continue
  if sites and min(np.hypot(x0-a,z0-b) for a,b in sites)<gap:continue
  if np.linalg.norm(road[230:315,::2]-[x0,z0],axis=1).min()<3.1:continue
  if x0>-64. and scoredistance([x0,z0],farm)<2.63:continue
  sites.append([x0,z0])
 return sites
sites=spread(-102.,8.2,-57.98,15.3,2.63,len(moved)+19)
for i,(x0,z0) in enumerate(sites):
 p=[round(x0,4),0.,round(z0,4),moved[i][3] if i<len(moved) else round(float(rng.uniform(3.15,6.12)),4)]
 p[1]=round(height(p),5);rows.append(p)
for i,(x0,z0) in enumerate(sites):
 if i%2==0:continue
 p=[round(x0+.91,4),0.,round(z0-.76,4),round(float(rng.uniform(.67,1.45)),4)]
 p[1]=round(height(p),5);shrubs.append(p)
print('09 PLANTS contact adjustments',roots,'displaced trunks',len(moved),'removed shrubs',pruned_shrubs,'proposed trunk sites incl displaced',len(sites))
wr('kato_walk',ep);wr('harbor_ridge_study',r)
