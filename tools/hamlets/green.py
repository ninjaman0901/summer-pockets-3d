"""K / re-seat the two existing school-village groves on a revised land mesh.

seat(J,A,F,poses,roads): J pristine project root, A staged assets/village,
F(N,2) XZ -> ground Y[N], poses[key]=(x,y,z,world_angle_degrees),
roads[key]=world XYZ points for the new protected paths and approaches.
Returns a JSON-serializable audit. No scene edits, new trees, or colliders.
"""
import json,struct,os
from pathlib import Path
from math import sin,cos,radians,ceil
import numpy as np

_ORG=np.array([-297.,26.4,-146.])
_AX=np.array([-1.,1.,-1.])
_SHIFT=np.array([8.95916,.14336,-2.05087])
_REGION=np.array([[-330.,-284.],[-205.,-175.]])
# Upward bounds on the active disks in the two leaf shaders (lane_bowers.gd).
_RX,_RY=.945,1.198
def _xz(q):return np.asarray(q)[...,[0,-1]]
def _norm(q):return np.sqrt(np.einsum('...i,...i->...',q,q))
def _unit(v):return v/np.maximum(_norm(v)[...,None],1.e-15)
def _circle(n):return np.stack((np.cos(np.arange(n)*2*np.pi/n),np.sin(np.arange(n)*2*np.pi/n)),1)
def _inside(p):
 q=_xz(p)
 return ((q>=_REGION[0])&(q<=_REGION[1])).all(-1)
def _json(path):return json.loads(path.read_text())
def _dump(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def _rnd(v):return np.round(np.asarray(v,dtype=float),5).tolist()
def _jetty(p):
 q=p[:,:3]
 return np.all((q>[-243.51,3.11,-215.96])&(q<[-240.12,9.52,-212.94]),1)
def _shift(q):
 v=q.copy();v[_jetty(q),:3]+=_SHIFT
 return v
def _sm(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def _notch(q):
 # Runtime windbreak notch. The SchoolBark trunk does not receive this cut.
 v=q.copy();x,y,z=q[:,:3].T;bank=x+240.
 f=_sm(-253.,-248.,x)*(1.-_sm(-233.,-229.,x))*(1.-_sm(5.17,8.7,np.abs(z+173.46+.526*bank)))
 f*=np.maximum(0.,y-(22.995-.187*bank))*.715
 f[(z<-184.)|(z>-159.)]=0.
 v[:,1]-=f
 if v.shape[1]>=6:v[:,4]*=1.-.218*_sm(.12,2.1,f)
 return v
def _r(q):return np.maximum(q[:,3],q[:,5])*_RX
def _rim(q,n=16):
 return (q[:,None,:]+(np.roll(q,-1,axis=0)-q)[:,None,:]*(np.arange(n)/n)[None,:,None]).reshape(-1,3)
def _floor(fn,q):
 q=np.asarray(q,dtype=float)
 if q.shape[-1]!=2:raise ValueError('XZ only')
 return np.asarray(fn(np.ascontiguousarray(q.reshape(-1,2))),dtype=float).reshape(q.shape[:-1])

class _GLB:
 """Edit a named primitive by accessor, not offsets or node numbers."""
 def __init__(self,raw,part):
  self.raw=bytearray(raw);size=struct.unpack_from('<I',raw,12)[0]
  self.doc=json.loads(raw[20:20+size]);self.start=28+size
  ids=[n['mesh'] for n in self.doc['nodes'] if n.get('name')==part]
  assert len(ids)==1,(part,ids)
  m=self.doc['meshes'][ids[0]]['primitives'];assert len(m)==1
  self.keys=dict(m[0]['attributes'],indices=m[0]['indices'])
 def read(self,k):
  a=self.doc['accessors'][self.keys[k]];v=self.doc['bufferViews'][a['bufferView']]
  dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
  count=a['count']*(1 if k=='indices' else 3)
  assert not v.get('byteStride')
  return np.frombuffer(self.raw,dt,count,self.start+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
 def finish(self):
  for k in ('POSITION','NORMAL'):
   a=self.doc['accessors'][self.keys[k]]
   if 'min' in a or k=='POSITION':
    v=self.read(k);a['min']=v.min(0).tolist();a['max']=v.max(0).tolist()
  s=json.dumps(self.doc,separators=(',',':'),allow_nan=False).encode();s+=b' '*(-len(s)%4)
  rest=self.raw[self.start-8:]
  return struct.pack('<4sIII4s',b'glTF',2,20+len(s)+len(rest),len(s),b'JSON')+s+rest
 def patch(self,source,v):
  p=source.read('POSITION');n=source.read('NORMAL')
  assert p.shape==self.read('POSITION').shape and np.array_equal(source.read('indices'),self.read('indices'))
  t=self.read('indices');changed=np.any(v!=p,axis=1);sel=t[changed[t].any(1)]
  target=self.read('POSITION');target[:]=v
  norm=self.read('NORMAL');norm[:]=n
  # Keep original split normals and transform with the changed facet.
  if len(sel):
   def face(x):
    a,b,c=x[sel].astype(float).transpose(1,0,2)
    return _unit(np.cross(b-a,c-a))
   old,new=face(p),face(target)
   delta=new-old;drift=(_norm(delta)>1.e-5)&(_norm(old)>.99)&(_norm(new)>.99)
   if drift.any():
    accum=np.zeros(p.shape,float)
    for j in sel.T:
     side=n[j];dot=np.einsum('ij,ij->i',side,old)
     np.add.at(accum,j,_unit(side+dot[:,None]*delta))
    ix=np.unique(sel[drift]);ix=ix[_norm(accum[ix])>.01];norm[ix]=_unit(accum[ix])
  assert np.isfinite(norm).all() and np.isfinite(target).all()
  return int(changed.sum())

class _Clear:
 """Signed wall/eave and path distances. One spatial cache per generation."""
 def __init__(self,fac,poses,roads):
  ctr=[];u=[];half=[]
  for key,h in fac.items():
   x,y,z,yaw=poses.get(key,(*h['anchorXYZ'],h['yaw_world_deg']))
   a=radians(float(yaw));ctr.append([x,z]);u.append([cos(a),sin(a)])
   half.append([.5*h['width']+.875,.5*h['depth']+.898])
  self.c=np.array(ctr);self.u=np.array(u);self.hw=np.array(half);self.buckets={}
  # Capsule and margin from centreline. Work with the caller's routes, not
  # the former upper roads now under homes. Add no historical house tracks.
  segments=[]
  for key,path in roads.items():
   p=np.asarray(path,dtype=float)
   if not p.size or len(p)<2:continue
   assert p.ndim==2 and p.shape[1]==3 and np.isfinite(p).all(),key
   k=str(key).lower()
   width=1.76 if 'ring' in k else 1.54 if any(s in k for s in ('beachroad','jetty','coast','schoolclimb','school_climb')) else 1.08
   a,b=p[:-1],p[1:];d=_norm(_xz(a-b))
   use=(d>.00001)&(np.maximum(_xz(a),_xz(b))>_REGION[0]-8).all(1)&(np.minimum(_xz(a),_xz(b))<_REGION[1]+8).all(1)
   if use.any():segments.append(np.c_[a[use],b[use],np.full(use.sum(),width)])
  self.lines=np.unique(np.vstack(segments).round(5),axis=0) if segments else np.empty((0,7))
  self.lo=np.minimum(self.lines[:,[0,2]],self.lines[:,[3,5]])
  self.hi=np.maximum(self.lines[:,[0,2]],self.lines[:,[3,5]])
 def house(self,p):
  p=np.asarray(p).reshape(-1,2)
  if len(p)==0:return np.empty(0)
  ix=((self.c+12.>p.min(0))&(self.c-12.<p.max(0))).all(1)
  if not ix.any():return np.full(len(p),8.)
  cx,cz=self.c[ix].T;ca,sa=self.u[ix].T;w,b=self.hw[ix].T
  x=p[:,0,None]-cx;z=p[:,1,None]-cz
  dx=np.abs(x*ca+z*sa)-w;dz=np.abs(z*ca-x*sa)-b
  return (np.sqrt(dx.clip(0.)**2+dz.clip(0.)**2)+np.minimum(0.,np.maximum(dx,dz))).min(1)
 def nearby(self,p,pad):
  mn=p.min(0)-pad;mx=p.max(0)+pad
  key=tuple(np.r_[np.floor(mn/6),np.ceil(mx/6)].astype(int))
  if key not in self.buckets:
   a,b,c,d=key
   ids=((self.lo[:,0]<c*6)&(self.lo[:,1]<d*6)&(self.hi[:,0]>a*6)&(self.hi[:,1]>b*6))
   self.buckets[key]=self.lines[ids].copy()
  return self.buckets[key]
 def street(self,p,pad=5.,miny=None,maxy=None):
  """Exact horizontal line segment distance minus the chosen route margin.
  With miny,maxy, only guard a low crown against overlapping path heights."""
  p=np.asarray(p).reshape(-1,2)
  if not len(p):return np.empty(0)
  lines=self.nearby(p,pad)
  if not len(lines):return np.full(len(p),pad)
  x,h,z,u,g,v,w=lines.T;dx=u-x;dz=v-z;den=(dx*dx+dz*dz).clip(1.e-10)
  out=np.empty(len(p))
  step=max(12,int(140000/len(lines)))
  for j in range(0,len(p),step):
   sl=slice(j,j+step);a=p[sl,0,None]-x;b=p[sl,1,None]-z
   t=np.clip((a*dx+b*dz)/den,0,1)
   d=np.sqrt((a-t*dx)**2+(b-t*dz)**2)-w
   if miny is not None:
    # Entire altitude interval along the segment. Long links need a
    # directional bound, not only their average elevation.
    low=np.minimum(g,h);hi=np.maximum(g,h)
    d[(hi+2.49<miny[sl,None])|(low-.06>maxy[sl,None])]=999.
   out[sl]=d.min(1)
  return out
 def leaf(self,q):
  radius=_r(q);x=_xz(q[:,:3]);y=q[:,1];ry=q[:,4]*_RY
  guard=self.house(x)-radius
  street=self.street(x,max(6.,radius.max()+2),y-ry,y+ry)-radius
  return float(guard.min()),float(street.min())

_SPECS=(('SchoolApproach','SchoolBark','school_green',7,192,.74),('LowerPoolLane','ForestBark','campus_crowns',8,300,.44))
def _decode(src,dst):
 """Match terminal rings before shifting the satellite jetty tree. J removed
 eleven trees from the earlier 214; its remaining grass no longer forms a
 fixed multiple of the original four-lobe batches."""
 bundles=[];trees=[]
 for asset,name,leaf,m,n,embed in _SPECS:
  path=asset+'.glb';file=leaf+'.json'
  sc=m==7;source=_GLB((src/path).read_bytes(),name)
  mesh=_GLB((dst/path if (dst/path).exists() else src/path).read_bytes(),name)
  rows=_json(src/file);q=np.asarray(rows,float)
  used=np.zeros(len(q),bool)
  v=source.read('POSITION').astype(float);f=source.read('indices')
  if sc:
   starts=f[np.flatnonzero((f[:-5,0]==f[4:-1,0])&(f[:-5,0]!=f[5:,0]))[::2],0].astype(int)
   t=47+np.arange(5)[:,None]*30+np.arange(5)
   orig=_shift(v);output=v.copy();sprays=_shift(q)
  else:
   assert len(v)%300==0
   starts=np.arange(0,len(v),300);t=54+np.arange(7)[:,None]*36+np.arange(6)
   orig=v*_AX+_ORG;output=orig.copy();sprays=q.copy()
  data=dict(asset=asset,path=path,file=file,leaf=leaf,src=source,mesh=mesh,raw=rows,
    orig=orig,output=output,sprays=sprays,rawsprays=q.copy(),sprayout=q.copy(),
    sc=sc,used=used,drop=np.zeros(len(q),bool),part=name,tips=t)
  bundles.append(data)
  for i,(a,b) in enumerate(zip(starts,np.r_[starts[1:],len(v)])):
   if b-a!=n:
    # The one legacy cut trunk is behind the school, outside the worksite.
    assert sc and not _inside(orig[a]),(name,i,b-a)
    continue
   initial=v[a:b] if sc else orig[a:b]
   center=initial[t[0]].mean(0);j=int(np.argmin(np.square(q[:,:3]-center).sum(1)))
   ix=np.arange(j,j+(5 if sc else 12));tips=ix if sc else ix[[0,2,3,5,6,8,9]]
   assert not used[ix].any()
   assert _norm(initial[t].mean(1)-q[tips,:3]).max()<.0016,(name,i,j)
   used[ix]=True;world=orig[a:b];root=world[:m].mean(0)
   jet=sc and bool(_jetty(initial).any())
   if jet:assert _jetty(initial).all() and _jetty(q[ix]).all()
   trees.append(dict(bundle=data,sc=sc,key=('Sc' if sc else 'Lo')+('%03d'%i),i=i,sl=slice(a,b),v=world,
     m=m,embed=embed,root=root,foot=root+np.array([0.,embed,0.]),ix=ix,tip=tips,jet=jet,
     active=bool(_inside(root))))
 return bundles,trees

def _point_limits(tr,v,q,clear,F,checkroot=True):
 """All guards on rendered coordinates, including the school notch."""
 sc=tr['sc'];m=tr['m']
 cp=_notch(q);bark=v if sc else _notch(v)
 root=bark[:m].mean(0);treefoot=_xz(root)
 bguard=clear.house(_xz(bark)).min()
 cguard,road=clear.leaf(cp)
 rguard=clear.street(treefoot)[0]
 # The entire woody stand protects the house guard. Low branches only
 # have to protect walking height, excluding branches above the street.
 side=clear.street(_xz(bark),4.5,bark[:,1]-.07,bark[:,1]+.07)
 sguard=side.min()
 tip_ids=tr['tip']-tr['ix'][0];tips=bark[tr['bundle']['tips']].mean(1)
 delta=_norm(tips-cp[tip_ids,:3]).max()
 rim=-1.
 if checkroot:
  edge=_rim(bark[:m]);rim=(edge[:,1]-_floor(F,_xz(edge))).max()
 return dict(wood=float(bguard),leaf=float(cguard),route_leaf=float(road),route_bark=float(sguard),
             route_root=float(rguard),tip=float(delta),rim=float(rim))

def _ok(test):
 return (test['wood']>.155 and test['leaf']>.045 and test['route_leaf']>-.20 and
         test['route_bark']>-.07 and test['route_root']>.135 and test['tip']<.0018 and test['rim']<-.039)

def _set_root(v,old,center,scale,m,F):
 """Lower all duplicate side vertices at the foot together, not just the
 isolated cap. The rim is then sampled along every edge of the polygon."""
 u=(v-old)*[scale,1.,scale]+center
 rim=_rim(u[:m]);gap=float(np.max(rim[:,1]-_floor(F,_xz(rim))))
 if gap>-.079:
  base=u[:6*m];ring=u[:m].copy()
  ids=(_norm(base[:,None,:]-ring[None,:,:]).min(1)<.00013)
  # Some earlier releases altered only cap Y. Match XZ copies to the
  # original lower half as a fallback, never to a terminal ring.
  if ids.sum()!=m*3:
   ids=(_norm(_xz(base)[:,None]-_xz(ring)[None]).min(1)<.00013)&(base[:,1]<center[1]+.39)
  assert ids.sum()==m*3,(m,ids.sum())
  base[ids,1]-=gap+.105
 return u

def _packtree(tr,v,q):
 """Preserve the historical transplant encoding when it fits in its
 original trigger. A moved tree is instead baked wholly outside that box."""
 if not tr['sc']:return v,q
 if tr['jet']:
  v0=v-_SHIFT;q0=q.copy();q0[:,:3]-=_SHIFT
  if _jetty(v0).all() and _jetty(q0).all():return v0,q0
 if _jetty(v).any() or _jetty(q).any():return None
 return v,q

def _fit(i,trees,planted,clear,F):
 tr=trees[i]
 if not tr['active']:return
 k=tr['key'];v=tr['v'];m=tr['m'];b=tr['bundle'];q=b['sprays'][tr['ix']].copy()
 old=tr['foot'];base=old[[0,2]];soil=float(_floor(F,base));gap=soil-old[1]
 bef=_point_limits(tr,v,q,clear,F)
 def put(o,scale,site):
  target=np.array([o[0],site,o[1]])
  v1=_set_root(v,old,target,scale,m,F)
  q1=q.copy();q1[:,:3]=(q1[:,:3]-old)*[scale,1.,scale]+target
  q1[:,[3,5]]*=scale
  # Exact anchoring to each branch end. Packs remain a single semantic unit.
  q1[tr['tip']-tr['ix'][0],:3]=v1[b['tips']].mean(1)
  # No SchoolBark vertex should accidentally enter a runtime-cut notch.
  encoded=_packtree(tr,v1,q1)
  if encoded is None:return False
  ev,eq=encoded;eq=np.round(eq,6)
  snap=ev.astype('f4').astype(float) if tr['sc'] else (((ev-_ORG)*_AX).astype('f4').astype(float)*_AX+_ORG)
  if tr['sc']:snap=_shift(snap);eqout=_shift(eq)
  else:eqout=eq
  after=_point_limits(tr,snap,eqout,clear,F)
  if not _ok(after):return False
  b['output'][tr['sl']]=ev;b['sprayout'][tr['ix']]=eq
  planted[i]=o;tr['audit']=after
  tr['change']=dict(start=_rnd(old),end=_rnd(target),scale=round(float(scale),5),
    move=round(float(_norm(o-base)),4),delta=round(float(site-old[1]),4),
    old_rim=round(bef['rim'],5),old_wood=round(bef['wood'],4),old_leaf=round(bef['leaf'],4))
  return True
 if _ok(bef) and abs(gap)<.055 and np.isfinite(soil):
  tr['audit']=bef;return
 # If the terrain alone changed, carry every terminal and canopy with it.
 if np.isfinite(soil) and soil>1.1 and bef['route_root']>.136:
  for scale in (1.,.9,.8,.71):
   if put(base,scale,soil):return
 # Polar candidates within the original neighbourhood. Prefer preserving the
 # broad crown to packing the stem into a crack. Reserve the entire footprint
 # of the other planted trees while a displaced group is reassigned.
 rel=_xz(q[:,:3])-base;span=_norm(rel)+_r(q);reach=span.max()
 low=q[:,1]-q[:,4]*_RY<old[1]+2.59
 lowreach=max(.24,float(span[low].max(initial=0.)))
 other=np.delete(planted,i,axis=0)
 for stage,(start,stop,count,step) in enumerate(((.33,4.75,22,.34),(4.75,10.5,28,.47),(10.5,18.9,42,.64),(18.9,30.2,56,.80))):
  rad=np.arange(start,stop,step)
  phi=np.arange(count)*2*np.pi/count+rad[:,None]*1.247+i*.91
  off=(np.stack((np.cos(phi),np.sin(phi)),2)*rad[:,None,None]).reshape(-1,2)
  opt=base+off
  keep=_inside(opt)&(opt[:,1]<-175.55)&(opt[:,1]>-283.65)
  if tr['sc']:
   keep&=opt[:,1]<-210.0
   keep&=~((opt[:,0]>-244.)&(opt[:,0]<-239.55)&(opt[:,1]>-216.5)&(opt[:,1]<-212.4))
  else:
   keep&=opt[:,1]>-209.65
   keep&=~((opt[:,0]>-254.)&(opt[:,1]>-182.))
  opt=opt[keep]
  if not len(opt):continue
  near=other[(np.abs(other-base)<stop+3.8).all(1)]
  separation=_norm(opt[:,None,:]-near[None,:,:]).min(1,initial=99.)
  hg=clear.house(opt);rg=clear.street(opt)
  scale=np.minimum(1.,np.minimum((hg-.11)/reach,(rg+.07)/lowreach))
  scale=np.clip(scale,.57,1.)
  keep=(separation>(1.50 if stage<2 else 1.31))&(hg>.66)&(rg>.255)
  opt=opt[keep];scale=scale[keep];hg=hg[keep];rg=rg[keep];separation=separation[keep]
  if not len(opt):continue
  y=_floor(F,opt)
  wet=(((opt-[ -327.,-247.])/[15.5,9.5])**2).sum(1)<1.
  dry=(~wet)|(y>5.55)
  nearfoot=_floor(F,opt[:,None,:]+.265*_circle(8))
  variation=np.ptp(nearfoot,axis=1)
  midrim=_floor(F,opt[:,None,:]+.68*_circle(8))
  grade=np.ptp(midrim,axis=1)/1.36
  keep=(dry&np.isfinite(y)&(y>1.65)&(variation<(.48 if stage<2 else .66))&
    (grade<(.89 if stage<2 else 1.16))&(np.max(np.abs(midrim-y[:,None]),axis=1)<1.03))
  if not keep.any():continue
  # Radial bounds are for ranking only; final tests use individual fans.
  d=_norm(opt-base)
  score=(d+.25*np.abs(y-old[1])+.68*grade+.78*variation+3.35*(1-scale)+
         .7*np.maximum(0,2.2-separation)+1.8*np.maximum(0,.64*reach-hg)+.9*np.maximum(0,.71*lowreach-rg))
  ranked=np.where(keep)[0];ranked=ranked[np.argsort(score[ranked])]
  for j in ranked[:24]:
   for alpha in np.unique(np.round(np.clip([scale[j],scale[j]+.12,scale[j]-.10],.565,1.),4))[::-1]:
    if put(opt[j],alpha,y[j]):return
 raise RuntimeError('No dry, unobstructed seat for '+k+': '+str(_rnd(old)))

def _shrubs(b,clear,F):
 """Re-seat the basal lobe of each six-part garden shrub and the individual
 low tufts surviving J's partial bank pruning. No terminal spray can drop."""
 used=b['used'];ids=np.flatnonzero(~used);src=b['sprays'];dst=b['sprayout'];drop=b['drop']
 sc=b['sc'];groups=ids.reshape(-1,6 if sc else 1)
 n=0;moved=0;shrunk=0;removed=0;gap=99.;lg=99.;pg=99.;changes=[]
 roots=src[groups[:,-1],:3]
 include=_inside(roots)
 for ix in groups[include]:
  q=src[ix].copy();base=q[-1];xz=base[[0,2]];n+=len(ix)
  if sc:
   assert np.max(np.abs(_xz(q[:,:3])-xz))<2.0,('unknown shrub',ix)
  soil=float(_floor(F,xz));offset=(base[1]-soil)/base[4]
  ring=_floor(F,xz+.35*_circle(8));grade=np.ptp(ring)/.7
  placed=False
  if np.isfinite(soil) and soil>1.3 and grade<1.45:
   for scale in (1.,.83,.65,.48):
    v=q.copy();v[:,[0,2]]=xz+(v[:,[0,2]]-xz)*scale
    v[:,3:6]*=scale
    newy=soil+(.36 if sc else .31)*v[-1,4]
    if scale==1. and .12<=offset<=.46:newy=base[1]
    v[:,1]=newy+scale*(q[:,1]-base[1])
    if sc and _jetty(v).any():continue
    v=np.round(v,6);out=_notch(v)
    h,r=clear.leaf(out)
    if h<.046 or r<-.31:continue
    # The basal fan is grounded even if the terrain rose by several metres.
    depth=soil+out[-1,4]*.72-out[-1,1]
    if depth<0.:continue
    placed=True;gap=min(gap,depth);lg=min(lg,h);pg=min(pg,r)
    if np.max(np.abs(v-q))>1.e-6:
     moved+=len(ix);changes.append(int(ix[-1]))
     dst[ix]=v
    if scale<1.:shrunk+=len(ix)
    break
  if not placed:
   drop[ix]=True;removed+=len(ix)
 assert not np.any(used&drop)
 return dict(checked=n,fitted=moved,narrowed=shrunk,retired=removed,minimum_ground_overlap=round(float(gap),5),
  min_leaf_guard=round(float(lg),5),min_route_margin=round(float(pg),5),retired_indices=np.flatnonzero(drop).tolist())

def _build(b,trees,clear,F):
 """Pack only the two permitted accessors. Verify against decoded output
 before the staged destination is touched. Unrelated rigs stay byte-identical."""
 source,mesh=b['src'],b['mesh'];sp=b['sprayout'];orig=source.read('POSITION')
 v=b['output'];raw=(v if b['sc'] else (v-_ORG)*_AX).astype('f4')
 reference=bytes(mesh.raw[mesh.start:]);changed=mesh.patch(source,raw)
 blob=mesh.finish()
 reread=_GLB(blob,b['part']);verify=bytearray(reread.raw[reread.start:])
 assert len(verify)==len(reference) and np.array_equal(reread.read('POSITION'),raw)
 for k in ('POSITION','NORMAL'):
  a=mesh.doc['accessors'][mesh.keys[k]];view=mesh.doc['bufferViews'][a['bufferView']]
  off=view.get('byteOffset',0)+a.get('byteOffset',0);end=off+mesh.read(k).nbytes
  verify[off:end]=reference[off:end]
 assert verify==reference,'non-bark data changed: '+b['asset']
 rows=b['raw'];newrows=[];changed_rows=0
 for i,row in enumerate(rows):
  if b['drop'][i]:continue
  if np.array_equal(b['rawsprays'][i],sp[i]):newrows.append(row)
  else:newrows.append(sp[i].tolist());changed_rows+=1
 fol=_dump(newrows)+b'\n'
 forest=np.array(json.loads(fol));mapping=np.cumsum(~b['drop'])-1
 rv=reread.read('POSITION').astype(float)
 if b['sc']:rv=_shift(rv);forest=_shift(forest)
 else:rv=rv*_AX+_ORG
 active=[];skip=[]
 for t in trees:
  if t['bundle'] is not b:continue
  if t['active']:
   v=rv[t['sl']];caps=forest[mapping[t['ix']]]
   audit=_point_limits(t,v,caps,clear,F)
   assert _ok(audit),(t['key'],audit)
   active.append(audit)
  else:
   assert np.array_equal(orig[t['sl']],raw[t['sl']])
   assert np.array_equal(b['rawsprays'][t['ix']],sp[t['ix']])
   h=clear.house(_xz(t['v'])).min()
   g=clear.house(_xz(b['sprays'][t['ix'],:3]))-_r(b['sprays'][t['ix']])
   if h<0. or g.min()<0.:skip.append(t['key'])
 outs=np.flatnonzero((~b['used'])&(~_inside(b['sprays'][:,:3]))&(~b['drop']))
 outside=[]
 if len(outs):
  z=forest[mapping[outs]]
  guard=clear.house(_xz(z[:,:3]))-_r(z)
  outside=outs[guard<0].tolist()
 stats=dict(stems=len(active),tip_count=len(active)*len(b['tips']),wood_vertices_changed=changed,
   crown_record_edits=changed_rows,old_records=len(rows),new_records=len(newrows),outside_trees_overlapping=skip,
   outside_shrub_indices_overlapping=outside,other_accessors_unchanged=True)
 if active:
  for k in ('wood','leaf','route_bark','route_root','route_leaf','rim','tip'):
   vals=[row[k] for row in active];hi=k in ('rim','tip')
   stats[('max_' if hi else 'min_')+k]=round(float(max(vals) if hi else min(vals)),7)
 return stats,blob,fol

def seat(J,A,F,poses,roads):
 """Re-fit existing vegetation only. Run after rig.fit and final terrain.
 J is the unmodified source project; A must be a different staging path.
 F takes a contiguous (n,2) numpy array, returns n ground heights in metres.
 No paths are inferred from obsolete J house positions. Include all desired
 approach/step axes and public streets in roads when calling."""
 J=Path(J).resolve(strict=True);A=Path(A).resolve();src=J/'assets/village'
 if J==A or J in A.parents:raise ValueError('green.seat: choose a separate staging directory, not the source')
 if not A.is_dir():raise ValueError('green.seat: target assets directory does not exist')
 fac=_json(J/'tools/hillside/facades.json')
 if not set(poses)&set(fac):raise ValueError('green.seat: no matching Lo/Sc house IDs')
 clear=_Clear(fac,poses,roads);bundles,trees=_decode(src,A)
 planted=np.array([_xz(t['foot']) for t in trees])
 for i in range(len(trees)):_fit(i,trees,planted,clear,F)
 report=dict(bounds_xz=_REGION.tolist(),units='world metres; signed route margins are distances less reserved width',
   active_trees=sum(t['active'] for t in trees),trees_reseated=sum('change' in t for t in trees),
   trees_transplanted=sum(t.get('change',{}).get('move',0)>.01 for t in trees),
   trees_removed=0,segments=len(clear.lines),streams={},fitted={t['key']:t['change'] for t in trees if 'change' in t},
   tree_positions={t['key']:_rnd(planted[j]) for j,t in enumerate(trees) if t['active']})
 output={}
 for bundle in bundles:
  shrubs=_shrubs(bundle,clear,F)
  audit,blob,fol=_build(bundle,trees,clear,F)
  audit['shrubs']=shrubs;report['streams'][bundle['part']]=audit
  output[bundle['path']]=blob;output[bundle['file']]=fol
 _dump(report)
 # Write after all checks. Atomic replacement also protects a hard-linked
 # staging copy; no writes to extra project files, logs or Godot imports.
 for name,payload in output.items():
  target=A/name;tmp=A/('.'+name+'.seat-'+str(os.getpid()))
  if target.exists() and target.read_bytes()==payload:continue
  with tmp.open('xb') as fd:fd.write(payload)
  tmp.replace(target)
 return report
