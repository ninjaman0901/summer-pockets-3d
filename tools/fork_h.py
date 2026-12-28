#!/usr/bin/env python3
"""Out-of-tree G → H local approach and shed edit. No engine or project writes.
python3 -B fork_h.py /abs/path/to/G /tmp/empty [--input /tmp/cave_h/KamomeCove.glb] [--meta /tmp/cave_h/kamome_route_waypoints.json] [--retire-sign]
The first positional path is the UNCHANGED G, used for validation, tooling and terrain.
Only use --retire-sign if disabling the corresponding scripted _add_sign label.
"""
import os,sys,json,argparse,hashlib,math,struct,copy
from pathlib import Path
sys.dont_write_bytecode=True
for env in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[env]='1'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('reference',type=Path);p.add_argument('out',type=Path)
p.add_argument('--input',type=Path,help='G-derived GLB, identical pre-existing approach and shed vertex indices')
p.add_argument('--meta',type=Path,help='Companion route json to merge, if not next to --input')
p.add_argument('--retire-sign',action='store_true',help='Also remove both old K0 sign meshes and post collider. Remove scripted sign text separately.')
args=p.parse_args()
root=args.reference.resolve(strict=True);out=args.out.resolve()
if (not out.is_relative_to('/tmp') or out.is_relative_to(root) or not out.parent.is_dir() or args.out.is_symlink()
    or out.exists() and (not out.is_dir() or any(out.iterdir()))):sys.exit('Choose a new or empty /tmp folder only')
assets=root/'assets/village'
ref=assets/'KamomeCove.glb'
src=(args.input or ref).resolve(strict=True)
mf=args.meta or src.with_name('kamome_route_waypoints.json')
if args.meta is None and not mf.is_file():mf=assets/mf.name
mf=mf.resolve(strict=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ref)=='0d568551887b56ab569c315b7e6b4203f7497a19c94a5fc91cded627a7882b7f','reference must be original Woodland G'
before={str(f):sha(f) for f in (ref,src,mf)}
sys.path.insert(0,str(root/'tools'))
from ground_sampler import GLB,GroundSampler
from anime_mesh_lib import MeshBuilder
import numpy as np
g=GLB(src);base=GLB(ref)
def get(path):return json.loads(path.read_text(encoding='utf-8'))
orig=get(mf);meta=copy.deepcopy(orig)
K=np.array(meta['walk_waypoints'],float);F=np.array(get(assets/'woodlane.json')['forest'],float)
refmeta=get(assets/'kamome_route_waypoints.json')
assert np.array_equal(K[:25],np.array(refmeta['walk_waypoints'][:25]))
assert np.array_equal(meta['store_siding'],refmeta['store_siding'])
M='MetalTrim';W='TimberWood';C='KamomeSolids-colonly';S='Stonework';E='EarthRock';G='GrassTerrain'
tags=('POSITION','NORMAL','COLOR_0')
pos={name:g.read(name).copy() for name in g.meshes}
nr={name:g.read(name,'NORMAL').copy() for name in g.meshes}
col={name:g.read(name,'COLOR_0').copy() for name in g.meshes}
idx={name:g.read(name,'indices').copy() for name in g.meshes}
def unit(q):return q/np.linalg.norm(q)
def dist(a,b):return np.linalg.norm(np.asarray(a)-np.asarray(b))
def rnd(q,d=5):return np.round(np.array(q,float),d).tolist()
def xz(a):return np.asarray(a)[...,[0,-1]]
def diffs(q):return np.linalg.norm(np.diff(np.array(q,float),axis=0),axis=1)
def cl(a,b,t):return a+(b-a)*t
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def poly_dist(points,axis):
 a=np.array(axis,float)[:-1];d=np.diff(axis,axis=0)
 rel=np.asarray(points)[:,None,:]-a
 t=np.clip((rel*d).sum(2)/(d*d).sum(1),0,1)
 return np.linalg.norm(rel-t[...,None]*d,axis=2).min(1)
def fresh(name,a,b):
 for tag in tags:assert np.array_equal(base.read(name,tag)[a:b],g.read(name,tag)[a:b]),(name,a,b,tag,'not G approach')
for key,a,b in [(M,0,1584),(M,9542,16474),(W,0,3390),(W,21419,22067),(S,1260,1284),(C,15098,15146),(E,15294,15534)]:
 fresh(key,a,b)
# Non-contiguous original positions: do not cut the tree tubes between sleeper groups.
ties=[(0,216),(258,426),(510,654),(696,864),(948,1092),(1134,1278),(1362,1554),(1596,1764),(1890,2034),(2118,2262),(2346,2490),(2532,2700),(2784,2976),(3018,3090)]
assert all((b-a)%24==0 for a,b in ties)
retired={M:[(0,28*48),(9542,10342)],W:ties+[(21419,21683)]}
if args.retire_sign:
 fresh(W,7056,7104); fresh(C,6396,6420)
 retired[W].append((7056,7104));retired[C]=[(6396,6420)]
changed={M:[(1344,1392),(10342,15814),(15814,15982),(15982,16474)],
         W:[(21683,21803),(21803,21923),(21923,22067)],S:[(1260,1284)],
         C:[(15098,15122),(15122,15146)],E:[(15294,15534)]}
# Exact G supporting skin. Ignore only the boxes being transferred and the retired marker.
class TriY:
 def __init__(self,tris):
  t=np.array(tris,dtype=float)
  keep=(t[:,:,0].max(1)>-256)&(t[:,:,0].min(1)<-207)&(t[:,:,2].max(1)>114)&(t[:,:,2].min(1)<161)
  t=t[keep];a=t[:,0];b=t[:,1]-a;c=t[:,2]-a
  den=b[:,0]*c[:,2]-c[:,0]*b[:,2];nz=den< -1e-8
  self.a,self.b,self.c,self.den=[o[nz] for o in (a,b,c,den)]
 def __call__(self,x,z):
  a,b,c,den=self.a,self.b,self.c,self.den
  dx=x-a[:,0];dz=z-a[:,2]
  u=(dx*c[:,2]-dz*c[:,0])/den;v=(b[:,0]*dz-b[:,2]*dx)/den
  good=(u>=-2e-6)&(v>=-2e-6)&(u+v<=1.000002)
  if not good.any():return -1.e4
  return float(np.max(a[good,1]+b[good,1]*u[good]+c[good,1]*v[good]))
collision_retained=(idx[C]<15098).all(1)|(idx[C]>=15146).all(1)
if args.retire_sign:collision_retained&=(idx[C]<6396).all(1)|(idx[C]>=6420).all(1)
terrain=GroundSampler(root)
soil=TriY(pos[C][idx[C][collision_retained]])
def Y(x,z):
 y=soil(x,z)
 return max(y,terrain.new(x,z))
def at(p,offset=0):return np.array([p[0],Y(*p)+offset,p[1]])
def lift(a):return np.array([at(v) for v in a])
# Recover the exact steel axes, not rounded gameplay waypoints.
station=[]
for i in range(34):
 block=pos[M][i*48:i*48+48].astype(float)
 m0=block[:4].mean(0);m1=block[24:28].mean(0)
 assert abs(dist(m0,m1)-.96)<.00004
 station.append([(m0+m1)*.5-[0,.055,0],unit(m0-m1)])
st=np.array(station);P=xz(st[:,0]);L=xz(st[:,1])
assert dist(P[28],xz(K[14]))<.006
for a,b in ties:
 for j in range(a,b,24):
  v=pos[W][j:j+24];assert abs(np.ptp(v[:,1])-.052)<.00001
  assert poly_dist([xz(v.mean(0))],P[:29])[0]<.003
# Shop on left (positive Z). Level the shed, preserve the old sloping roof, corrugations,
# hardware & all details exactly. Equipment is individually bedded on the existing slope.
turn=np.diag([-1.,1.,-1.]);old=np.array([-236.20,16.951,125.91]);door=np.array([-226.20,25.437,151.74])
def rigid(key,a,b,p,q,R=turn):
 assert np.linalg.det(R)>.9998
 pos[key][a:b]=(pos[key][a:b].astype(float)-p)@R.T+q
 nr[key][a:b]=nr[key][a:b].astype(float)@R.T
for key,a,b in [(M,10342,15814),(W,21683,21803),(S,1260,1284),(C,15098,15122)]:
 rigid(key,a,b,old,door)
# Fit rotated crate and wheel axle to the glade's actual tangent. Aux geometry receives no new solids.
def localT(x,z,r=.3):
 u=unit(np.array([1.,(Y(x+r,z)-Y(x-r,z))/(2*r),0.]))
 w=np.array([0.,(Y(x,z+r)-Y(x,z-r))/(2*r),1.])
 up=unit(np.cross(w,u));return np.column_stack((-u,up,-unit(np.cross(u,up))))
cx,cz=-224.60,153.21
R=localT(cx,cz,.35);chest=at((cx,cz),-.018);origin=[-239.52,float(pos[W][21803:21827,1].min()),124.63]
for key,a,b in [(W,21803,21923),(C,15122,15146),(M,15814,15982)]:rigid(key,a,b,origin,chest,R)
# Keep bottom of the original crate collision below grade, not suspended by its inset.
v=pos[C][15122:15146]; v[v[:,1]<chest[1]+.23,1]-=.055
ax,az=-223.66,152.81
R=localT(ax,az,.271);axle=at((ax,az),.128)
rigid(M,15982,16474,[-239.933,16.6596,125.50],axle,R)
for j in range(6):
 a=21923+j*24;b=a+24;v=pos[W][a:b].astype(float)
 center=v.mean(0);x=-225.43-(center[0]+236.948);z=150.19-(center[2]-127.555)
 level=[0,0,0,1,1,2][j]
 rigid(W,a,b,center,at((x,z),.042+.126*level),localT(x,z,.35))
# Old skin remains physically walkable; return the old tan off-axis shoulder to moss.
e=pos[E][15294:15534]
assert np.all((e[:,0]>-248)&(e[:,0]<-228)&(e[:,2]>122.)&(e[:,2]<132.))
shift=smooth(.1,1.4,poly_dist(xz(e),P[:15])-1.66)
moss=np.array([45,70,20.])+np.sin(e[:,0]*2+e[:,2])[:,None]*np.array([5.,4.,2.])
c=col[E][15294:15534,:3]
c[:]=np.rint(cl(c.astype(float),moss,shift[:,None])).astype('u1')
# Smooth short turnout: clamped Hermite tangents. Exact gauge at the common start;
# last pair disappears under the lip of the actual double doors. No second soil plane.
knots=np.array([P[28],[-218.45,147.848],[-219.23,148.263],[-220.13,148.862],[-221.,149.577],
 [-221.92,150.278],[-222.867,150.896],[-223.912,151.38],[-224.918,151.659],[-226.153,151.74]])
tg=np.gradient(knots,axis=0);tg[0]=np.array([-L[28,1],L[28,0]])*dist(*knots[:2]);tg[-1]=[-1.25,0.]
path=[];sides=[]
for j,(a,b) in enumerate(zip(knots,knots[1:])):
 n=math.ceil(dist(a,b)/.145)
 for k in range(n):
  t=k/n;r=t*t*(3-2*t)
  path.append(cl(a,b,r)+t*(1-t)*((1-t)*tg[j]-t*tg[j+1]))
  d=(b-a)*6*t*(1-t)+(1-4*t+3*t*t)*tg[j]+(3*t*t-2*t)*tg[j+1]
  sides.append(unit(np.array([d[1],-d[0]])))
path=np.array(path+[knots[-1]]);sides=np.array(sides+[[0.,1.]])
arc=np.r_[0.,np.cumsum(diffs(path))]
assert dist(sides[0],L[28])<.0001 and np.all(np.diff(path[:,0])<0.)
def interp(q,s):return np.array([np.interp(s,arc,r) for r in q.T])
def ramp(s):return -.086*max(0.,1.-s/dist(*P[28:30]))
# Recess the paired K14 leading faces. This leaves only the last 1.9 m rising into full light.
def recalc(key,a,b):
 tri=idx[key];tr=tri[(tri>=a).all(1)&(tri<b).all(1)]
 p=pos[key][tr].astype(float);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
 nr[key][tr]=n[:,None,:]
for a in [1344,1368]:
 v=pos[M][a:a+24];start=v[:4].mean(0)
 k=np.linalg.norm(xz(v)-xz(start),axis=1)<.12
 assert k.sum()==12
 v[k,1]+=ramp(0);recalc(M,a,a+24)
builder=MeshBuilder(seed=132817,col_name=C)
metal_checks=[]
for sign in (-1,1):
 steel=path+.48*sign*sides
 rings=[];guide=[]
 for i,(p,n) in enumerate(zip(steel,sides)):
  # At the nose a lower spur shares the stock beam. Avoid coplanar faces at the split and frog.
  near=poly_dist([p],P[28:34]+.48*sign*L[28:34])[0]
  opposite=poly_dist([p],P[28:34]-.48*sign*L[28:34])[0]
  y=.055+ramp(arc[i])-.013*(1-smooth(.017,.111,min(near,opposite)))
  y-=.009*(1-smooth(0.,.37,arc[-1]-arc[i]))
  center=at(p,y);guide.append(center)
  rings.append([center+[n[0]*w,h,n[1]*w] for w,h in
    [(-.032,-.027),(-.032,.014),(-.022,.024),(.022,.024),(.032,.014),(.032,-.027)]])
 for i,(a,b) in enumerate(zip(rings,rings[1:])):
  for k,cc in enumerate(['69412d','895736','9f7554','855738','5c3b29','4b3021']):
   j=(k+1)%6;builder.face(M,cc,[a[k],a[j],b[j],b[k]])
  m=(guide[i]+guide[i+1])*.5
  metal_checks.append(m[1]-.027-Y(*xz(m)))
 builder.face(M,'62402a',rings[0][::-1]);builder.face(M,'62402a',rings[-1])
# Switch bearers: extend only the original left ends where rails still overlap.
# The two tracks share a single row of timbers, rather than two coplanar rows.
shared=[]
for a in list(range(3090,3162,24))+list(range(3246,3390,24)):
 b=a+24;v=pos[W][a:b];vc=v.astype(float).mean(0)
 dx=xz(v)-xz(vc);axis=unit((dx[dx[:,1]>0].mean(0)))
 u=np.array([-axis[1],axis[0]])
 f=(path-xz(vc))@u
 assert np.all(np.diff(f)>0)
 s=np.interp(0.,f,arc);z=interp(path,s)
 length=float(np.dot(z-xz(vc),axis))
 if length>1.58:break
 side=(dx@axis)>0;assert side.sum()==12
 v[side,0]+=axis[0]*length;v[side,2]+=axis[1]*length
 q=xz(vc)+axis*(.77+length)
 v[side,1]+=Y(*q)+.012+ramp(s)-vc[1]
 v[~side,1]+=ramp(s)
 recalc(W,a,b);changed[W].append((a,b));shared.append((a,s,length))
add_tie=[]
s=shared[-1][1]+.74
while s<arc[-1]-.21:
 p=interp(path,s);n=unit(interp(sides,s))
 if poly_dist([p],P[28:34])[0]>1.54:
  v=[at(p+t*n,.011) for t in [-.749,.749]]
  builder.beam(W,builder.tint('583f2b',.11),tuple(v[0]),tuple(v[1]),.056,.148)
  add_tie.append(s)
 s+=.632+.021*math.sin(s*12.)
assert max(metal_checks)<.044 and len(add_tie)>3
# Keep live glade polygons and matching physics exactly coincident. Set their fallback
# vertex pigments and supply the renderer's actual apron profile separately.
aa=pos[G];region=(aa[:,0]>-228.9)&(aa[:,0]<-218.)&(aa[:,2]>149.1)&(aa[:,2]<154.5)&(aa[:,1]>24.)&(aa[:,1]<25.8)
# Repaint only real supporting triangles, not unrelated ferns, grass blades or trunks.
footverts={tuple(a) for a in pos[C][(pos[C][:,0]>-230)&(pos[C][:,0]<-217)&(pos[C][:,2]>148.)&(pos[C][:,2]<155.)]}
sel=np.array([int(i) for i in np.flatnonzero(region) if tuple(aa[i]) in footverts])
apron=[[-222.95,150.95],[-224.01,151.42],[-225.24,151.69],[-226.08,151.74]]
radii=[.84,1.13,1.49,1.60]
def imprint_width(pts):
 val=np.zeros(len(pts))
 for a,b,r0,r1 in zip(apron,apron[1:],radii,radii[1:]):
  d=np.subtract(b,a);u=np.clip((pts-a)@d/(d@d),0.,1.)
  w=cl(r0,r1,u);val=np.maximum(val,1.-smooth(-.79,.79,np.linalg.norm(pts-a-u[:,None]*d,axis=1)-w))
 return val
paint=np.maximum(imprint_width(xz(aa[sel])),1.-smooth(.61,1.53,poly_dist(xz(aa[sel]),path)))
sel=sel[paint>.01];paint=paint[paint>.01]
fresh(G,int(sel.min()),int(sel.max())+1)
patch=np.array([79.,63.,34.])+np.cos(aa[sel,0]*2.17+aa[sel,2]*1.51)[:,None]*np.array([7.,6.,5.])
col[G][sel,:3]=np.rint(cl(col[G][sel,:3].astype(float),patch,paint[:,None])).astype('u1')
def intervals(vals):return [(int(v[0]),int(v[-1]+1)) for v in np.split(vals,np.flatnonzero(np.diff(vals)>1)+1) if len(v)]
changed[G]=intervals(sel)
# Compact only retired draw geometry; preserve all other attributes and remap all source
# triangles, including any pre-applied interior edits. Preserve scene and material metadata.
doc=copy.deepcopy(g.doc);binbuf=bytearray();replacements={};ledger={};remapinfo={}
for name,prim in g.meshes.items():
 keep=np.ones(len(pos[name]),bool);ch=np.zeros_like(keep)
 for a,b in retired.get(name,[]):
  assert keep[a:b].all();keep[a:b]=False
 for a,b in changed.get(name,[]):ch[a:b]=True
 assert np.all(keep[ch])
 tri=idx[name]
 assert np.array_equal(keep[tri].all(1),keep[tri].any(1)),(name,'cut bisects a triangle')
 use=keep[tri].all(1);moved=(np.cumsum(keep)-1)[tri[use]]
 v,n,c,i=builder.groups[name]
 tail=np.array(i).reshape(-1,3)+keep.sum()
 rep=[pos[name][keep],nr[name][keep],col[name][keep]]
 if len(v):
  rep[0]=np.vstack((rep[0],v));rep[1]=np.vstack((rep[1],n))
  rep[2]=np.vstack((rep[2],np.c_[np.rint(np.array(c)*255),np.full(len(c),255)]))
 for tt,ar in zip(tags,rep):replacements[prim['attributes'][tt]]=ar.astype(g.read(name,tt).dtype)
 replacements[prim['indices']]=np.vstack((moved,tail)).astype(tri.dtype).reshape(-1,1)
 remapinfo[name]=(keep,ch,use,moved)
 ledger[name]={'removed_vertex_spans':sorted(retired.get(name,[])),'transformed_or_tinted_spans':sorted(changed.get(name,[])),
   'removed_triangles':int((~use).sum()),'added_triangles':int(len(tail)),'new_vertices':len(v),
   'verified_existing_triangles':int(use.sum()),'exact_untouched_vertices':int((keep&~ch).sum())}
assert len(g.doc['buffers'])==1 and len(doc['accessors'])==len(doc['bufferViews'])
assert len(set(v['bufferView'] for v in doc['accessors']))==len(doc['bufferViews'])
for j,ac in enumerate(doc['accessors']):
 data=replacements.get(j,g.access(j))
 while len(binbuf)%4:binbuf.append(0)
 bv=doc['bufferViews'][ac['bufferView']]
 assert bv['buffer']==0 and not ac.get('byteOffset') and not bv.get('byteStride')
 bv.update(byteOffset=len(binbuf),byteLength=data.nbytes)
 ac.update(count=len(data))
 if 'min' in ac:ac['min']=data.min(0).tolist()
 if 'max' in ac:ac['max']=data.max(0).tolist()
 binbuf.extend(data.tobytes())
doc['buffers'][0]['byteLength']=len(binbuf)
js=json.dumps(doc,separators=(',',':'),allow_nan=False).encode('utf-8');js+=b' '*(-len(js)%4)
raw=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binbuf),len(js),b'JSON')+js+struct.pack('<I4s',len(binbuf),b'BIN\x00')+binbuf
out.mkdir(mode=0o700,exist_ok=True)
with (out/ref.name).open('xb') as f:f.write(raw)
after=GLB(out/ref.name)
for name,(keep,ch,use,moved) in remapinfo.items():
 assert np.array_equal(after.read(name,'indices')[:len(moved)],moved)
 assert after.read(name,'indices').max()<len(after.read(name))
 for attr in tags:
  new=after.read(name,attr)
  assert np.isfinite(new).all()
  assert np.array_equal(new[:keep.sum()][~ch[keep]],g.read(name,attr)[keep&~ch]),(name,attr)
assert all(sha(Path(f))==h for f,h in before.items())
# On-disk sweeps using reloaded output, only in the actual outside glade. Nothing samples
# through the overlapping cave/sea. No controller or runtime claims.
T=after.read(C)[after.read(C,'indices')];support=TriY(T)
def floor(x,z):return max(support(x,z),terrain.new(x,z))
def flat(p):return np.array(p,float)[...,[0,-1]]
def dense(route,pitch=.093):
 q=flat(route)
 v=[a+(b-a)*t for a,b in zip(q,q[1:]) for t in np.arange(0.,1.,1./max(1,int(math.ceil(dist(a,b)/pitch))))]
 return np.array(v+[q[-1]])
def sweep(route):
 d=dense(route);n=np.gradient(d,axis=0);n=n[:,::-1]*[1.,-1.];n/=np.linalg.norm(n,axis=1)[:,None]
 q=np.array([d+n*w for w in (-.345,0.,.345)]);f=np.array([[floor(*v) for v in line] for line in q])
 err=np.array([[Y(*v) for v in line] for line in q]);meters=diffs(d)
 dy=np.abs(np.diff(f[1]));a=dict(n=int(f.size),m=round(float(meters.sum()),3),
  new_intrusion_m=round(float(np.maximum(f-err,0).max()),5),step_m=round(float(dy.max()),4),
  grade=round(float(np.max(dy/meters)),4),cross_m=round(float(np.abs(f-f[1]).max()),4))
 return a
# Exact sampling for input tools, with separate full track and walk-up-to-door endpoints.
side=lift(knots)
stop=at(np.array([-225.45,float(np.interp(225.45,-path[:,0],path[:,1]))]))
walk=np.vstack([side[:-1],stop])
prev=np.array(refmeta['store_siding']);prev=lift(xz(prev))
route={'entry_through':F[148:179],'F162_K0':np.array([F[162],K[0]]),'K0_K18':K[:19],
 'old_shed_apron':prev,'shed_walk':walk,'glade_a':np.array(meta['glades']['a'])}
checks={label:sweep(v) for label,v in route.items()}
for label,v in checks.items():
 print(label,v)
 assert v['step_m']<.10 and v['cross_m']<.205,(label,v)
 assert v['new_intrusion_m']<.022,(label,v)
def gap(v):return float(v[1]-Y(*xz(v)))
foot=after.read(S)[1260:1284]
bottom=foot[foot[:,1]<25.0]
foundation=np.array([Y(x,z) for x in np.linspace(-230.103,-226.167,55) for z in np.linspace(150.099,153.381,41)])
assert foundation.max()<door[1]+.005 and foundation.min()>foot[:,1].min()+.1
assert gap(stop)<1e-5 and .70<stop[0]-door[0]<.80
for j in (21803,):
 v=pos[W][j:j+24];base_offsets=[gap(a) for a in v if a[1]<chest[1]+.15]
assert max(base_offsets)<.018
extent=np.array([[-230.07,150.12],[-226.20,153.36]])
def coll_clear(route):
 x=dense(route,.032);return np.linalg.norm(np.maximum(np.maximum(extent[0]-x,x-extent[1]),0.),axis=1).min()
# No unexpected beam/crown overlap with the new building.
def overlaps(verts,faces,lo,hi):
 t=verts[faces];return int(((t.min(1)<=hi).all(1)&(t.max(1)>=lo).all(1)).sum())
for lo,hi in [([-230.15,25.505,150.074],[-226.1,29.12,153.42]),([-230.15,28.31,153.41],[-226.4,28.88,153.94])]:
 assert not overlaps(g.read(W),idx[W],lo,hi),'G trunk near moved roof'
# G waypoints and other scene info are preserved. Patch does not replace the deep Y, cave or tents.
yard=at(xz(K[13]))
view=[rnd(yard+[0,.11,0],4),[-224.92,26.71,150.89],55.]
patch={'store_siding':rnd(side),'rail_start':rnd(st[28,0]-[0.,.02,0.]),
 'qa_anchors':{'store_eye':rnd(yard),'store_tgt':view[1]},
 'ep05_study':{'store_door':rnd(door),'first_rail_station':14,'approach_from_forestpass':162,
  'walk_to_first_rail':'K0..14 on foot; K14 shed, K25 independent Y. Authored transitions, not measured episode geography.'}}
for k,v in patch.items():
 if isinstance(v,dict):meta[k].update(v)
 else:meta[k]=v
assert meta['walk_waypoints']==orig['walk_waypoints'] and meta['glades']==orig['glades']
assert meta['portal']==orig['portal'] and meta['cave_lights']==orig['cave_lights']
def emit(name,data):
 with (out/name).open('x',encoding='utf8') as f:json.dump(data,f,separators=(',',':'),ensure_ascii=False,allow_nan=False)
emit('kamome_route_waypoints.json',meta);emit('fork_h_patch.json',patch)
emit('shed_walk.json',rnd(walk));emit('old_apron_walk.json',rnd(prev))
emit('apron_h.json',dict(green_apron=[apron,radii,1,.79],turnout_xz=rnd(path),turnout_width=1.095,
 forest_exclusion=[[[-226.35,25.4,151.74],[-229.96,25.2,151.74]],1.98]))
stats={'input_sha256':before,'out_sha256':sha(out/ref.name),'source_vertex_spans_half_open':ledger,
 'retired_marker':args.retire_sign,'removed_main_ties':sum((b-a)//24 for a,b in ties),'shared_bearers':rnd(shared),
 'separate_ties':rnd(add_tie),'siding_length_m':round(float(arc[-1]),4),'max_steel_underside_above_grade_m':round(float(max(metal_checks)),5),
 'foundation_limits':rnd([foundation.min(),foundation.max()]),'chest_bottom_grade_offsets':rnd([min(base_offsets),max(base_offsets)]),
 'shed_clearance_to_centerline_m':{k:round(float(coll_clear(route[k])),3) for k in ['K0_K18','glade_a','shed_walk']},
 'door_foot':rnd(door),'hand_stop':rnd(stop),'views':{'railyard':view},'static_checks':checks,
 'limits':'Static sweeps only, not Godot. New shader wear must follow store_siding and apron_h.json. No edits to G or camera scripts. No claim of anime scale or exact adjacency.'}
emit('fork_h_qa.json',stats)
print('PROPOSAL',out,stats['out_sha256'],'old main ties',stats['removed_main_ties'],'shared',len(shared),'shed-only',len(add_tie),'paint',len(sel),'door stop',stats['hand_stop'],'view',view)
