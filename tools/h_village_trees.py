"""Offline G -> village vegetation revision. Read-only project, staged output only.
Ground source override: folder with the revised SchoolBanks / CampusEntryGround GLBs.
All foliage edits are local. Keep all other vertices/materials/physics and utility props.
Requires the project terrain sampler compiled per CONTINUITY.md. No editor plugin.
"""
import os,sys,json,ast,argparse,hashlib
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
cli=argparse.ArgumentParser()
cli.add_argument('project',type=Path)
cli.add_argument('output',type=Path)
cli.add_argument('routes',type=Path)
cli.add_argument('--soil',type=Path)
args=cli.parse_args()
P=args.project.resolve(strict=True);O=args.output.resolve();A=P/'assets/village'
assert Path('/tmp') in O.parents and P not in O.parents
O.mkdir(parents=True,exist_ok=True)
route_file=args.routes.resolve(strict=True)
Soil=args.soil.resolve(strict=True) if args.soil else A
os.chdir(P);sys.path.insert(0,str(P/'tools'))
from seawall_surface import GLB,Field,local,inverse,get
import struct
def obj(k):return GLB(A/(k+'.glb'))
def data(k):return get(A,k)
def write(n,v): (O/n).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
def sig(fname): return hashlib.sha256(fname.read_bytes()).hexdigest()
from math import sin,cos,pi,radians,hypot,ceil,atan2
def read(k):return json.loads(Path(k).read_text())
src=ast.parse(Path('tools/build_house_settlement.py').read_text())
nodes=[n for n in src.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('House','positions')]
exec(compile(ast.Module(nodes,type_ignores=[]),'survey','exec'),globals())
hs=[]
for project,file,k,rec,lid,g in ast.literal_eval(next(t.value for t in src.body if isinstance(t,ast.Assign) and isinstance(t.targets[0],ast.Name) and t.targets[0].id=='CASES')):
 if project=='LaneHamlet':continue
 for j,(o,a) in enumerate(zip(read(A/f'{rec}.json')[lid],positions(file,k),strict=True)):
  h=House(j,o,a,project);h.cent=h.world(0,0)[::2];h.ax=np.array([h.world(1,0)[::2]-h.cent,h.world(0,1)[::2]-h.cent]);h.hw=np.array([h.A+.46,h.B+.44]);h.y=h.world(0,0)[1]
  h.H=float(o['ridge'])-o['pad'][4]; h.roof=h.H+h.y; h.levels=a[5];hs.append(h)
# The inherited JettyLane transplant is now in the new eastern home path.
# Move that same single 192-vertex stand and its five sprays, not just its top.
SHIFT=np.array([8.95916,.14336,-2.05087])
def transform(v):
 q=np.asarray(v).copy()
 mask=np.all((q[:,:3]>[-243.51,3.11,-215.96])&(q[:,:3]<[-240.12,9.52,-212.94]),1)
 q[mask,:3]+=SHIFT
 return q
def take(v,keep):
 q=v.copy();x,y,z=q[:,:3].T
 def smooth(a,b,r):
  u=np.clip((r-a)/(b-a),0,1);return u*u*(3-2*u)
 bank=x+240;distance=z+173.46+.526*bank
 amount=smooth(-253.,-248.,x)*(1.-smooth(-233.,-229.,x))*(1-smooth(5.17,8.7,abs(distance)))
 amount*=np.maximum(.0,y-(22.995-.187*bank))*.715
 amount[(z< -184)|(z> -159)]=0
 q[keep,1]-=amount[keep]
 if q.shape[1]>=6:q[keep,4]*=1.-.218*smooth(.12,2.1,amount[keep])
 return q
# Roof and wall envelope. Include rakes, gutter, projecting eaves, mast shafts,
# and a small air clearance; full height XZ exclusion even below overhangs.
assert len(hs)==46
cent=np.array([h.cent for h in hs]);axis=np.array([h.ax for h in hs]);half=np.array([[h.A+.875,h.B+.898] for h in hs])
def houselims(coords):
 ps=np.atleast_2d(coords); near=np.where((np.abs(cent-(ps.min(0)+ps.max(0))*.5)<.5*np.ptp(ps,axis=0)+13).all(axis=1))[0]
 if not len(near):near=np.arange(len(hs))
 d=np.abs(np.einsum('nhi,hji->nhj',ps[:,None]-cent[near],axis[near]))-half[near]
 return (np.linalg.norm(d.clip(0,None),axis=-1)+np.minimum(d.max(-1),0)).min(1)
def limits(q,rx=0.):
 return houselims(q[...,::2])-rx
def bounds(v):
 x,z=np.asarray(v)[...,[0,-1]].T
 return (x>=-333.) & (x<=-207.) & (z>=-284.5) & (z<=-176.2)
def terrain():
 f=Field(A,'')
 for base in ('ground','SchoolBanks','CampusEntryGround','Seawall'):
  fn=(Soil if (Soil/(base+'.glb')).exists() else A)/(base+'.glb')
  m=GLB(fn)
  for n in m.meshes:
   if not n.endswith('-col'):continue
   p=m.read(n)
   if base=='CampusEntryGround':p=local(p)
   f.add(n,p[m.read(n,'indices')])
 return f
F=terrain()
# Only authored passages near the village. Radius from route axis.
segments=[]
def route(path,r=1.12):
 p=np.asarray(path);p=p[:,[0,-1]]
 for a,b in zip(p,p[1:]):
  if not (-342<a[0]<-197 and -295<a[1]<-165):continue
  n=max(1,int(np.ceil(np.linalg.norm(a-b)/.15)))
  if n<2:segments.append([*a,r]);segments.append([*b,r]);continue
  for q in np.linspace(a,b,n+1):segments.append([*q,r])
for p in read(route_file).values():route(p)
for p in data('school_alleys'):route(p['points'])
for p in data('lower_lane')['paths']:route(local(np.asarray(p)))
for p in data('settled'):
 if p['walk'] and p['id'][:2] in ('Lo','Sc'):route(p['walk'])
for p in data('threshold_spines'):
 if p['id'][:2] in ('Lo','Sc'):route([p['up'],p['foot']])
for p in data('coast_walk')['loop']:route(p['points'],max(1.15,float(p['width'])*.56))
for k in ('JettyLane','SchoolLane'):route(data('terrain_contract')['trails'][k],1.52)
route(data('terrain_contract')['ring_centerline_xyz'],1.75)
S=np.unique(np.asarray(segments).round(4),axis=0)
def street(q):
 if len(q)==0:return np.empty((0,))
 p=np.atleast_2d(q)
 localS=S[(np.abs(S[:,:2]-(p.max(0)+p.min(0))*.5)<np.ptp(p,axis=0)*.5+8.).all(1)]
 if len(localS)==0:return np.full(len(p),999.)
 def sample(z):
  a,b=z.T;x,y,r=localS.T
  return (np.hypot(a[:,None]-x,b[:,None]-y)-r).min(1)
 return np.concatenate([sample(p[i:i+256])for i in range(0,len(p),256)])
def unit_radius():
 # Actual lane_bowers.gd fan offsets and semiaxes. All far and near rotations,
 # including the larger campus shader radial mask, not just center distance.
 sizes=[]
 for i in range(19):
  a=np.pi*i/4+.11 if i<4 else i*2.399963
  w,h,y,r=.424,.428,0,0
  lr=.59*sin(a*2.06+.53)
  xx=abs(lr)/np.hypot(1,lr);vv=1/np.hypot(1,lr)
  if i==4:w,h,y,r,xx,vv=.387,.377,.072,0,1.,0.
  if i>4:
   y=sin(3.92*i)*.285+.04;r=np.sqrt(.45**2-y*y)*(.744+.07*cos(1.83*i))
   w=.275+.037*cos(a*2.61);h=.233+.048*sin(a*1.77)
   lr=.28+.58*sin(a*.57);xx=abs(lr)/np.hypot(1,lr);vv=1/np.hypot(1,lr)
  t=np.linspace(0,np.pi/2,1025);q=2*np.sqrt(.251)
  sizes.append([np.max(np.hypot(r+np.sin(t)*h*xx*q,w*np.cos(t)*q)),abs(y)+h*vv*q])
 return np.ceil(np.max(sizes,axis=0)*2000.+1.)/1000.
RX,RY=unit_radius()
print('shader cap bounds on authored radii',RX,RY)
def radii(s):return np.maximum(s[:,3],s[:,5])*RX
def perimeter(r):
 return (r[:,None]+(np.roll(r,-1,axis=0)-r)[:,None]*np.arange(16)[None,:,None]/16).reshape(-1,3)
def rimair(r):
 g=perimeter(r);return float((g[:,1]-F(g)).max())
def curve(t):return np.c_[np.cos(t),np.sin(t)]
alltrees=[]; resources={}; planted=[]; edits={}; checks={}; shrubids={}; drops={}; original={}
def res(k):
 if k not in resources:
  r=data(k)
  if k=='shoreside':r=r['sprays']
  resources[k]=np.array(r,dtype=float);original[k]=resources[k].copy();drops[k]=set();shrubids[k]=set(range(len(r)))
 return resources[k]
def bark(k,name,mode='global'):
 if k not in edits:edits[k]=(obj(k),{})
 m,d=edits[k]
 pts=m.read(name).astype(float)
 if mode=='local':pts=local(pts)
 d[name]=(pts,mode,pts.copy())
 return pts,m.read(name,'indices')
def add(asset,part,j,kind,points,ringno,sp,sec,indices,embed):
 keep=np.asarray(indices,dtype=int)
 assert len(keep)>0 and set(keep)<=shrubids[sec]
 shrubids[sec]-=set(keep)
 r=points[:ringno];center=r.mean(0)
 site=center.copy();site[1]+=embed
 alltrees.append(dict(asset=asset,part=part,id=j,kind=kind,v=points,ring=r,src=sp,sec=sec,ix=keep,foot=site,base=embed))
pa,ta=bark('SchoolApproach','SchoolBark')
starts=ta[np.flatnonzero((ta[:-5,0]==ta[4:-1,0])&(ta[:-5,0]!=ta[5:,0]))[::2],0].astype(int)
assert len(starts)==189
sg=res('school_green')
for i,(s,e) in enumerate(zip(starts,np.r_[starts[1:],len(pa)])):
 if e-s!=192:
  assert i==133 and e-s==187 and pa[s,2]>-169
  shrubids['school_green']-=set(range(881,887))
  continue
 tips=pa[s+47+np.arange(5)[:,None]*30+np.arange(5)].mean(1)
 dd=np.linalg.norm(tips[:,None]-sg[None,:,:3],axis=2);t=dd.argmin(1)
 assert dd.min(1).max()<.0015
 add('SchoolApproach','SchoolBark',i,'Sc',pa[s:e],7,sg,'school_green',t,.74)
pl,tl=bark('LowerPoolLane','ForestBark','local');cp=res('campus_crowns')
for i in range(214):
 s=i*300
 tips=pl[s+54+np.arange(7)[:,None]*36+np.arange(6)].mean(1)
 dd=np.linalg.norm(tips[:,None]-cp[None,:,:3],axis=2);t=dd.argmin(1)
 assert dd.min(1).max()<.001 and np.all(np.diff(t)==[2,1,2,1,2,1])
 add('LowerPoolLane','ForestBark',i,'Lo',pl[s:s+300],8,cp,'campus_crowns',np.arange(t[0],t[0]+12),.44)
ss=res('shoreside')
for part in ('Pine_northbay_00','Pine_shopcut_01','Pine_shopcut_02'):
 pv,pt=bark('SeawallFinish',part)
 assert len(pv)%96==0
 for i,points in enumerate(pv.reshape(-1,96,3)):
  tips=points[31+np.arange(7)[:,None]*10+np.arange(5)].mean(1)
  dd=np.linalg.norm(tips[:,None]-ss[None,:,:3],axis=2);t=dd.argmin(1)
  assert dd.min(1).max()<.002 and np.ptp(np.diff(t))==0
  add('SeawallFinish',part,i,'Co',points,7,ss,'shoreside',np.arange(t[0],t[-1]+int(t[1]-t[0])),.926)
# A planted school tree at the old jetty anchor is already moved at runtime.
jetty=[tr for tr in alltrees if tr['kind']=='Sc' and tr['id']==48][0]
assert np.all(transform(jetty['v'])!=jetty['v'])
for tr in alltrees:
 p=tr['foot'].copy()
 if tr is jetty:p+=SHIFT
 planted.append(p[::2])
planted=np.array(planted)
def swath(spr,foot):
 # Disks around all rendered sprays. Tall crown projections preserve the
 # head-height path beneath them; protect the entire house cross-section.
 r=radii(spr)
 band=np.linalg.norm(spr[:,[0,2]]-foot[::2],axis=1)+r
 low=spr[:,1]-RY*spr[:,4]<foot[1]+2.38
 return band.max(),max(.18,band[low].max(initial=0))
def layout(i):
 tr=alltrees[i];p=tr['foot'];r=tr['ring'];v=tr['v'];ind=tr['ix'];q=tr['src'][ind]
 if not bounds(p):return
 if tr is jetty:return
 name=tr['kind']+str(tr['id'])+('_'+tr['part'] if tr['kind']=='Co' else '')
 # No changes to school notches or the planted collar belt.
 if p[2]>-176.2:return
 near=p[::2]
 clearance=limits(q[:,:3],radii(q)).min()
 reach,low=swath(q,p)
 soil=F(near)
 gap=soil-p[1];rim=rimair(r)
 rootstreet=street(near)[0];hstreet=houselims(near)[0]
 lowpoints=q[:,1]-q[:,4]*RY<soil+2.38
 streetgap=(street(q[lowpoints][:,[0,2]])-radii(q[lowpoints])).min(initial=999)
 need_space=clearance<.052 or rootstreet<.20 or hstreet<.36 or streetgap<-.08
 # Steep forest fringe. H's street photographs resolve three trunks
 # against near-vertical grade and five others on the west return.
 # Centre-only burial isn't a sufficient test for that kind of root.
 cliff=tr['kind']=='Lo' and tr['id'] in (196,198,200,202,171,172,173,174)
 if cliff:need_space=True
 need_height=abs(gap)>.28 or rim>-.024
 if not (need_space or need_height):
  return
 # Search the same pocket first, then neighbouring soil. Only existing
 # trees are fitted. Don't bring the trunk into the sea, the path, the
 # next tree or the base of a new wall; never substitute a floating crown.
 #
 # Prefer a light prune of an arm over moving its trunk far from its site.
 t=np.arange(42)*np.pi*2/42
 steps=np.arange(.24,13.8 if cliff else 10.86,.24)
 vv=(np.stack((np.cos(t+steps[:,None]*.75),np.sin(t+steps[:,None]*.75)),axis=2)*steps[:,None,None]).reshape(-1,2)
 options=np.vstack([near,near+vv])
 if not need_space:options=options[:1]
 o=options;dd=np.linalg.norm(o-near,axis=1)
 ew=houselims(o)
 soil,gid=F(o,True);ok=(soil>1.65)&(ew>.38)&(o[:,1]<-176.2)&(o[:,0]<-205)&(o[:,0]>-336)
 if tr['kind']=='Sc':ok&=o[:,1]<-211.0
 if tr['kind']=='Lo':ok&=o[:,1]>-210.33 if cliff else o[:,1]>-209.7
 if tr['kind']=='Co':ok&=o[:,1]<-219
 # ForestBark notch must not be displaced into the runtime cut.
 if tr['kind']=='Lo':ok&=~((o[:,1]>-180.)&(o[:,0]>-255.0))
 ok&=~np.array([F.n[k].startswith(('Surf_', 'Masonry_','Shoulder_','Fill_'))for k in gid])
 if not need_space:ok[0]=True
 shortlist=np.flatnonzero(ok)
 o=o[ok];dd=dd[ok];soil=soil[ok];ew=ew[ok]
 # Local soil variation at the root, allowed to rise above a fully buried
 # stem heel, but not allowed to rest on a badly broken wall face.
 soilrim=F(o[:,None,:]+curve(np.arange(8)*np.pi/4)*.254)
 variation=np.ptp(soilrim,axis=1)
 other=np.delete(planted,i,axis=0); other=other[np.max(abs(other-near),axis=1)<14.]
 treegap=np.linalg.norm(o[:,None]-other[None],axis=-1).min(1,initial=999.)
 path=street(o)
 fw=np.minimum((ew-.09)/reach,(path+.025)/low)
 good=(fw>=.554)&(treegap>1.37)&(variation<.53)&(path>.23)
 if not need_space:good[0]=True;fw[0]=1
 # Actual asymmetric fans can be narrower on the constrained side. Tight
 # existing sites in particular should keep their root when that is safe.
 old=np.flatnonzero(shortlist==0)
 if cliff:
  outer=F(o[:,None,:]+curve(np.arange(16)*np.pi/8)*.63)
  grade=np.ptp(outer,axis=1)/1.26
  good&=(grade<.68)&(variation<.33)&(np.max(np.abs(outer-soil[:,None]),axis=1)<.56)&(treegap>1.7)
  variation=grade*1.86
 if len(old)>0 and need_space and rootstreet>.22 and not cliff:
  for scale in (1.,.91,.83,.74,.66):
   samples=near+(q[:,[0,2]]-near)*scale
   c=limits(np.c_[samples[:,0],q[:,1],samples[:,1]],radii(q)*scale).min()
   d=(street(samples[lowpoints])-radii(q)[lowpoints]*scale).min(initial=999)
   if c>.068 and d>-.02 and variation[old[0]]<.65:
    fw[old[0]]=scale;good[old[0]]=True;break
 if not good.any():
  print('NO SPACE',name,p,reach,low,clearance,rootstreet,streetgap, flush=True)
  raise AssertionError(name)
 scale=np.clip(fw*.996,.5,1.)
 scale[fw>=1]=1
 cost=dd+np.abs(soil-p[1])*.41+np.minimum(variation,2.)*.44+3.17*(1-scale)+np.maximum(0.,2.16-treegap)*.66
 if cliff:cost=dd+np.abs(soil-p[1])*.16+variation*1.14+4.*(1-scale)+np.maximum(0.,2.16-treegap)*.89
 cost[~good]=np.inf
 b=int(np.argmin(cost));xz=o[b];height=soil[b]
 alpha=scale[b]
 new=np.r_[xz[0],height,xz[1]]
 if dd[b]<.001 and abs(gap)<.13 and rim<-.052:new[1]=p[1]
 coeff=np.array([alpha,1.,alpha])
 v[:]=(v-p)*coeff+new
 q[:,:3]=(q[:,:3]-p)*coeff+new
 q[:,3:6]*=coeff
 # In steep places keep the entire foot rim inside the bank. Move only
 # the basal ring down, including duplicate side vertices at cap seams.
 edge=rimair(r)
 if edge>-.046:
  basal=np.where(np.min(np.linalg.norm(v[:,None]-r[None,:],axis=-1),axis=1)<.0001)[0]
  v[basal,1]-=edge+.08
 tr['src'][ind]=np.round(q,5)
 planted[i]=xz
 assert rimair(r)<-.02 and limits(q[:,:3],radii(q)).min()>.018
 rec=dict(before=p.round(4).tolist(),after=new.round(4).tolist(),clumps=len(q),scale_xz=round(float(alpha),4),old_rim=round(rim,4),new_rim=round(rimair(r),4),old_facade=round(float(clearance),4),old_path=round(float(rootstreet),4))
 checks[name]=rec
 print('Fitted',name,np.round(p,2),'to',new.round(2),'horiz',round(float(alpha),2),'old',{k:v for k,v in rec.items() if k.startswith('old')})
for i in range(len(alltrees)):layout(i)
print('tree changes',len(checks))
# Ground sprays: keep six-lobe bushes coherent. Prune any footprint crossing
# a porch or alley as a single unit. No new flowers, beds or background cover.
regrounded={}; affected={}; retired={}
def note(src,j,action):
 regrounded.setdefault(src,{}).setdefault(action,[]).append(int(j))
def shrink_q(q,xz,pct):
 q[:,[0,2]]=xz+(q[:,[0,2]]-xz)*pct
 q[:,[3,5]]*=pct
def fit_bush(q,garden=True):
 center=q[-1,[0,2]]
 scales=[1.,.8,.63,.44]
 for pct in scales:
  v=q.copy();shrink_q(v,center,pct)
  if np.min(limits(v[:,:3],radii(v)))<.05:continue
  if garden and np.min(street(v[:,[0,2]])-radii(v))<-.48:continue
  return v
 return None
scaled=np.flatnonzero((abs(.73*sg[:,4]-.49*sg[:,3])<.001)&(abs(.73*sg[:,5]-.72*sg[:,3])<.001))
assert set(np.concatenate([i-np.arange(6) for i in scaled]))==shrubids['school_green']
for j in scaled:
 if not bounds(sg[j,:3]):continue
 sid=np.arange(j-5,j+1)
 q=fit_bush(sg[sid])
 if q is None:
  drops['school_green'].update(sid);note('school_green',j,'retired_in_footprint');continue
 # Match all upper lobes to their own basal clump instead of floating
 # above it. Pull only the top, leaving a broad, uneven shrub silhouette.
 h=q[-1,3]/.73; soil=F(q[-1,:3]); base=q[-1,1]
 h0=sg[j,3]/.73
 rel=(q[:,1]-base)/h0
 q[:,1]=soil+(.2+rel*.791)*h0
 if not np.allclose(q,sg[sid],atol=.003):note('school_green',j,'anchored')
 sg[sid]=q.round(5)
# The old pool-margin bushes had a single Y assigned to four lobes on a
# slope. Root the actual lobe where it touches the present grade.
# Four-lobe ground bushes on the near-vertical portion of the cut look
# like stray crowns even when a corner is touching soil. Retire only
# whole groups whose current ledge rises >1.35 m per horizontal metre.
for group in np.asarray(sorted(shrubids['campus_crowns'])).reshape(-1,4):
 q=cp[group]
 assert np.ptp(q[:,0])<2.1 and np.ptp(q[:,2])<2.1,(group,q)
 site=q[:,:3].mean(0)
 if not (-299.<site[0]<-230. and -211.<site[2]<-191.):continue
 ring=q[:,None,[0,2]]+.36*curve(np.arange(16)*np.pi/8)
 grade=np.ptp(F(ring),axis=1)/.72
 if np.max(grade)>1.35:
  drops['campus_crowns'].update(group)
  note('campus_crowns',group[0],'retired_vertical_bed')
for i in sorted(shrubids['campus_crowns']-drops['campus_crowns']):
 p=cp[i].copy()
 if not bounds(p[:3]):continue
 if p[0]<-303. and p[2]>-211.:continue
 if p[0]<-292. and houselims(p[[0,2]])[0]>10.: continue
 q=fit_bush(p[None,:],False)
 if q is None:
  drops['campus_crowns'].add(i);note('campus_crowns',i,'retired_in_footprint');continue
 q=q[0];soil=F(q[:3])
 if q[1]-soil>.51*q[4]:
  if (q[1]-soil)>1.04*q[4] and np.ptp(F(q[[0,2]]+curve(np.arange(8)*np.pi/4)*q[3]*.42))>1.3:
   drops['campus_crowns'].add(i);note('campus_crowns',i,'retired_off_cliff');continue
  q[1]=soil+.39*q[4]
 if q[1]-soil<-.12*q[4]:q[1]=soil+.27*q[4]
 if not np.allclose(q,p,atol=.001):note('campus_crowns',i,'anchored')
 cp[i]=q.round(5)
# A two-level brush bed on the north slope. Its upper and lower clumps
# stay together; adjust both to the measured site, not the house floor.
paired=set()
for j in range(6445,6461,2):
 lo,hi=ss[j:j+2];wi=lo[3]
 assert np.allclose(hi[:3]-lo[:3],np.array([.155,.83,.12])*wi,atol=.003)
 q=ss[j:j+2].copy();site=q[0,[0,2]];soil=F(site)
 q[:,1]=soil+np.array([.38,1.065])*wi
 ok=False
 for offset in np.arange(.0,1.2,.2):
  z=site+np.array([offset,0.])
  for scale in ((.68,.53,.42) if j==6455 else (1.,.82,.68,.53,.42)):
   v=q.copy(); shrink_q(v,site,scale);v[:,0]+=offset
   if np.min(limits(v[:,:3],radii(v)))<.06:continue
   v[:,1]=F(z)+np.array([.38,1.065])*wi*scale
   v[:,4]*=scale
   ss[j:j+2]=v.round(5);note('shoreside',j,'paired_bed');paired.update((j,j+1));ok=True;break
  if ok:break
 assert ok
for j in sorted(shrubids['shoreside']-paired):
 p=ss[j]
 if not bounds(p[:3]):continue
 # Shrubs embedded in old granite faces were never free-hanging. Preserve
 # their anchor if the supporting stone is still there.
 if abs(p[5]/p[3]-.82)<.003:continue
 if j<335 and p[2]<-270.:continue
 if p[2]>-220 and p[0]<-318.:continue
 soil=F(p[:3])
 if p[1]-soil>.60*p[4] or p[1]-soil<-.12*p[4]:
  p[1]=round(soil+.32*p[4],5)
  note('shoreside',j,'anchored')
# One existing low leading tuft meets the Sc02 doorway trim.
ss[8107,3:6]=np.round(ss[8107,3:6]*.57,5)
ss[8107,1]=round(F(ss[8107,:3])+.27*ss[8107,4],5)
note("shoreside",8107,"narrowed")
# Two low beds in the Sc01/Sc02 street frames. A group planted halfway
# up the bank looked like a detached crown. Move all four original lobes
# together to the adjoining shallow toe; don't reindex the coastal data.
for start,dx,dz in [(8124,-.65,2.12),(8104,-1.22,1.48)]:
 bed=ss[start:start+4]
 bed[:,0]+=dx;bed[:,2]+=dz
 bed[:,1]=F(bed[:,:3])+.29*bed[:,4]
 bed[:]=np.round(bed,5)
 note("shoreside",start,"bank_to_toe")

# Each rosette has eleven closed fans. Re-seat as a unit. No clipping edits
# to the ornamental rocks, built-in shore rail or wharfwest parts.
for part in ('Leaf_northbay_00','Leaf_slope_00'):
 v,t=bark('SeawallFinish',part)
 assert len(v)%88==0
 for i,leaf in enumerate(v.reshape(-1,88,3)):
  p=leaf[0]
  assert np.max(abs(leaf[::4]-p))<.0001
  if not bounds(p):continue
  delta=F(p)-(p[1]+.116)
  if abs(delta)>.012:
   leaf[:,1]+=delta;note(part,i,'reseated')
# The old north bluff and west court paint daubs have no bark or ground
# anchors. There are 10 x 3 on the former cliff and 6 above the west doors.
at=res('anime_terrain_sprays')
assert len(at)==1091 and np.all((at[-36:-6,2]>-208)&(at[-36:-6,2]<-204)) and np.allclose(at[-6:,2],-220.2)
drops['anime_terrain_sprays'].update(range(1055,1091))
# Clear waist-high undergrowth on the old fishing strip only at the two
# newly used entrances. Keep overhanging willow tips; no new plant cover.
est=res('estuary_brush')
links=read(route_file)
start=[np.asarray(links[t],dtype=float) for t in ('EastMouth','WestJetty')]
lane=np.vstack([np.linspace(a,b,90) for link in start for a,b in zip(link,link[1:])])
for i,row in enumerate(est):
 if i<39 or i>=350:continue
 dist=np.min(np.linalg.norm(row[[0,2]]-lane,axis=1))
 if dist>=2.95 or row[1]-F(row[:3])>.68:continue
 width=np.max(row[[3,5]])*RX
 if dist>=width+.70:continue
 ratio=(dist-.74)/width
 if ratio<.47:
  drops['estuary_brush'].add(i);note('estuary_brush',i,'retired_in_two_mouths')
 else:
  row[3:6]=np.round(row[3:6]*ratio,5);row[1]=round(F(row[:3])+.26*row[4],5)
  note('estuary_brush',i,'thinned')
# Four older hillside brush pairs fan out about their original seven-sided
# wooden poles. In the compact texture core their centres were too far apart.
# Re-attach those existing lobes; preserve diameter, yaw and two-tier shape.
timber=obj('AnimeTerrainDressing').read('TimberWood').astype(float)
for j,b in [(702,15397),(704,15439),(706,15481),(708,15523)]:
 top=timber[b:b+7].mean(0)
 assert np.ptp(timber[b:b+7,1])<.002
 q=at[j:j+2,:3]
 assert np.linalg.norm(q-top,axis=1).max()<2.45
 q[:]=np.round(top+(q-top)*.53,5)
 assert np.max(np.linalg.norm((q-top)/(.5*at[j:j+2,3:6]),axis=1))<.51
 note('anime_terrain_sprays',j,'reattached_pair')
# The willows have 36 main branch-tip clumps each plus three smaller
# satellites per tip. Match by the actual clump records, not a screen-space
# crop. Fold back only outlying satellites; all lower sprigs are retained.
ids=np.where(est[:,1]-F(est[:,:3])>1.25)[0]
if len(ids):
 ctr=est[ids,:3];radii0=est[ids,3:6]
 tw=obj('FishingTrack').read('WillowWood').astype(float)+[-251.,0.,-248.]
 direct=[]
 for i in range(0,len(ctr),32):
  d=(((ctr[i:i+32,None]-tw)/radii0[i:i+32,None])**2).sum(-1)
  direct.extend(d.min(1)<.675**2)
 has=np.array(direct)
 def gap(a,b):
  return np.sqrt((((ctr[a,None]-ctr[b])/(radii0[a,None]+radii0[b]))**2).sum(-1))
 for _ in range(20):
  off=np.flatnonzero(~has);on=np.flatnonzero(has)
  if not len(off):break
  hit=gap(off,on).min(1)<.675
  if not hit.any():break
  has[off[hit]]=True
 for j in np.flatnonzero(~has):
  on=np.flatnonzero(has);d=gap(np.array([j]),on)[0];k=on[d.argmin()]
  dist=d.min()
  assert dist<1.75
  ctr[j]=ctr[k]+(ctr[j]-ctr[k])*(.557/dist)
  est[ids[j],:3]=np.round(ctr[j],5)
  note('estuary_brush',ids[j],'rejoined_willow')
# Verify all resident-source sprays, not only the ones intentionally edited.
audit={}
for k in ('school_green','campus_crowns','shoreside','anime_terrain_sprays','campus_canopies','estuary_brush'):
 v=res(k);u=original[k]
 if k in ('school_green','campus_canopies'):
  v=take(transform(v),slice(None));u=take(transform(u),slice(None))
 if k=='campus_crowns':v=take(v,slice(None));u=take(u,slice(None))
 mult=.5 if k=='anime_terrain_sprays' else 1.
 def check_caps(m,dead):
  ids=np.flatnonzero((m[:,0]>-345)&(m[:,0]<-195)&(m[:,2]<-163)&(m[:,2]>-293))
  ids=np.array([i for i in ids if i not in dead],int)
  if len(ids)==0:return 0,0,999.,[]
  dists=[]
  for split in np.array_split(ids,len(ids)//512+1):
   dists.extend(limits(m[split,:3],radii(m[split])*mult))
  dists=np.array(dists);crit=ids[dists<.0]
  return len(ids),len(crit),float(dists.min()),crit.tolist()
 n0,b0,d0,j0=check_caps(u,set())
 n1,b1,d1,j1=check_caps(v,drops[k])
 audit[k]=dict(candidates_before=n0,before_guard=b0,after_guard=b1,min_clearance_after=round(d1,5),modified=int(np.sum(np.max(abs(original[k]-resources[k]),axis=1)>.00001)),retired=len(drops[k]))
 print('Caps',k,audit[k],j1[:25])
 if b1:print('Remain',v[j1[:8],:].round(3).tolist())
 # Remove only actual retired records. All other IDs including the distal
 # coastal wharf cells must remain in original order for later integrations.
 rows=resources[k]
 if np.array_equal(original[k],rows) and not drops[k]:continue
 old=data(k); raw=old['sprays'] if k=='shoreside' else old
 for n in np.where(np.max(abs(rows-original[k]),axis=1)>1.e-7)[0]:raw[n]=rows[n].round(5).tolist()
 valid=[r for n,r in enumerate(raw) if n not in drops[k]]
 if k=='shoreside':
  assert len(valid)==len(raw)==8404;old['sprays']=valid
 else:old=valid
 write(k+'.json',old)
print('Bushes', {k:{a:len(x) for a,x in r.items()} for k,r in regrounded.items()})
print('roots',len(alltrees),'max rim',max(rimair(t['ring']) for t in alltrees if bounds(t['foot']) and t is not jetty))
assert not any(r['after_guard'] for r in audit.values())
# No changes to any index buffers, accessor counts, order or offsets. All
# non-bark/non-rosette accessors are checked again byte-for-byte on disk.
patchlog={}
for k,(m,parts) in edits.items():
 touched=[];stats={}
 for n,(new,mode,old) in parts.items():
  ch=np.max(abs(new-old),axis=1)>.000006
  if not ch.any():continue
  orig=m.read(n)
  src=orig.copy().astype(float);v=(inverse(new) if mode=='local' else new)
  assert np.isfinite(v).all()
  orig[ch]=v[ch].astype('f')
  # Correct normals using the actual linear transform from unchanged
  # topology. Retain original smoothing and seam-specific split normals.
  norm=m.read(n,'NORMAL');tri=m.read(n,'indices')
  active=tri[ch[tri].any(1)]
  def unit(x):return x/np.maximum(1e-15,np.linalg.norm(x,axis=1,keepdims=True))
  def basis(x):
   a,b,c=x[active].transpose(1,0,2)
   e=b-a;f=c-a
   return np.stack((e,f,unit(np.cross(e,f))),axis=1)
  B0=basis(src);B1=basis(orig.astype(float))
  def dual(x):
   a,b,c=x.transpose(1,0,2)
   return np.stack((np.cross(b,c),np.cross(c,a),np.cross(a,b)),axis=1)
  # Preserve the sign of the original winding.
  weights=np.zeros_like(src)
  for f in active.T:
   side=norm[f];offset=(side*B0[:,2]).sum(1)
   z=(side*B1[:,2]).sum(1)
   # Correct lighting only where the face changed orientation.
   aug=side+offset[:,None]*(B1[:,2]-B0[:,2])
   np.add.at(weights,f,unit(aug))
  select=ch & (np.linalg.norm(weights,axis=1)>.02)
  norm[select]=unit(weights[select]).astype('f')
  assert np.isfinite(norm).all()
  for key in ('POSITION','NORMAL'):
   aid=m.meshes[n]['attributes'][key];a=m.doc['accessors'][aid];touched.append(aid)
   if 'min' in a or key=='POSITION':
    a['min']=m.access(aid).min(0).tolist();a['max']=m.access(aid).max(0).tolist()
  stats[n]=int(ch.sum())
  print('Changed',k,n,int(ch.sum()),'of',len(ch))
 if not touched:continue
 d=json.dumps(m.doc,separators=(',',':')).encode();d+=b' '*(-len(d)%4)
 suffix=m.raw[m.bin-8:]
 dst=O/(k+'.glb');dst.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(d)+20+len(suffix),len(d),b'JSON')+d+suffix)
 orig=obj(k);final=GLB(dst)
 assert len(orig.doc['accessors'])==len(final.doc['accessors']) and orig.doc['bufferViews']==final.doc['bufferViews']
 assert orig.doc['nodes']==final.doc['nodes'] and orig.doc['meshes']==final.doc['meshes']
 for n in range(len(m.doc['accessors'])):
  assert orig.access(n).shape==final.access(n).shape
  if n not in touched:assert np.array_equal(orig.access(n),final.access(n))
 for n in m.meshes:
  assert np.array_equal(orig.read(n,'indices'),final.read(n,'indices'))
 patchlog[k]=stats
# Only synchronise draw distance for the old willow & its fixed estuary
# sprays, and for the two north-bay coastal groups; never hide a gap.
(O/'scripts').mkdir(exist_ok=True)
def rewrite(n,pattern,repl):
 raw=(P/'scripts'/n).read_text()
 assert raw.count(pattern)==1
 (O/'scripts'/n).write_text(raw.replace(pattern,repl))
rewrite('school_trees.gd','const JETTY_SHIFT:=Vector3(4.351,.119,-1.246)', '# H: the former transplant was in the new eastern court entrance.\nconst JETTY_SHIFT:=Vector3('+','.join(str(float(q)) for q in SHIFT)+')')
rewrite('roadside_dressing.gd','\tvar fit:=_walks.headroom(p,h)','''\t# Two stale terrace roots fell exactly on the x=-210 exclusion seam.
\t# Retire the complete stands before matching their shadow or geometry.
\t# The calling loop still consumes the same historical RNG values.
\tif p.x == -210. and (p.z == -238. or p.z == -234.):return
\tvar fit:=_walks.headroom(p,h)''')
rewrite('fishing_track.gd','\t\t\t"EnamelTrellis":','''\t\t\t"WillowWood":
\t\t\t\t# The estuary's existing clumps have no distance cutoff.
\t\t\t\t# Keep their own slender forks at exactly the same distances.
\t\t\t\tpart.visibility_range_end = 0
\t\t\t\tpart.visibility_range_end_margin = 0
\t\t\t\tpart.lod_bias = 128.0
\t\t\t"EnamelTrellis":''')
# Use the existing whole-blade cutter in FishingTrack. Never cut the high
# willow leaves, field walls, pebbles or path material.
fp=O/'scripts'/'fishing_track.gd'
text=fp.read_text()
def gdline(pts):
 return 'PackedVector2Array(['+','.join('Vector2(%.4f,%.4f)'%tuple(q) for q in pts)+'])'
needle='\tvar p:=Vector2(-252.,-292.)'
assert text.count(needle)==1
text=text.replace(needle,'\tvar east_access:='+gdline(start[0])+'\n\tvar west_access:='+gdline(start[1])+'\n'+needle)
needle='\t\tif not pebbles and not bank and v.z> -27.:'
assert text.count(needle)==1
text=text.replace(needle,"""\t\t# Whole low blades in the two new court entrances. High willow
\t\t# highlights and untouched stone courses remain as authored.
\t\tif not pebbles and not bank and v.y<5.52 and q.x> -257. and q.x< -235. and q.y> -230. and q.y< -210.:
\t\t\tvar trail:PackedVector2Array=east_access if q.y> -221. else west_access
\t\t\tfor edge_index in range(1,trail.size()):
\t\t\t\tif q.distance_squared_to(Geometry2D.get_closest_point_to_segment(q,trail[edge_index-1],trail[edge_index]))<.5184:
\t\t\t\t\tbank=true
\t\t\t\t\tbreak
"""+needle)
fp.write_text(text)
rewrite('shore_finish.gd','\tif node.name!="SeawallFinish":return','''\t\t\tif part.name in [&"Pine_northbay_00",&"Pine_northbay_01",&"Pine_shopcut_00",&"Pine_shopcut_01",&"Pine_shopcut_02"]:
\t\t\t\t# Match the village crown batches; separate AABB-centre tests
\t\t\t\t# used to leave one side of the model behind.
\t\t\t\tpart.visibility_range_end=0.
\t\t\t\tpart.visibility_range_end_margin=0.
\t\t\t\tpart.lod_bias=128.
\t\t\telif part.name in [&"Stone_northbay_00",&"Stone_northbay_01",&"Stone_shopcut_00",&"Stone_shopcut_01"]:
\t\t\t\t# Where the roots are attached to a stone face, keep it
\t\t\t\t# visible with its original small alpine brush.
\t\t\t\tpart.visibility_range_end=0.
\t\t\t\tpart.visibility_range_end_margin=0.
\tif node.name!="SeawallFinish":return''')
rewrite('lane_bowers.gd','\t\t\tb.visibility_range_end=218.\n\t\t\tb.visibility_range_end_margin=19.','''\t\t\t# Only these north-bay and school-fringe pine cells use the same
\t\t\t# persistent range as their matching mesh trunks.
\t\t\tvar bay_cell:bool=(key.x>=-10 and key.x<=-8 and key.y>=-13 and key.y<=-10)
\t\t\tvar fringe_cell:bool=(key.x>=-17 and key.x<=-12 and key.y>=-13 and key.y<=-12)
\t\t\t# Two trees at the west edge share one of these cells with
\t\t\t# Pine_shopcut_00. Include just its other three crown cells.
\t\t\tvar shared_cell:bool=(key.x==-19 and (key.y==-14 or key.y==-13)) or (key.x==-18 and key.y==-13)
\t\t\tif not (bay_cell or fringe_cell or shared_cell):
\t\t\t\tb.visibility_range_end=218.
\t\t\t\tb.visibility_range_end_margin=19.''')
rewrite('lower_pool_lane.gd','\t\tpart.lod_bias=12.','\t\tpart.lod_bias=128. if key=="ForestBark" else 12.')
rewrite('school_approach.gd','\t\tm.lod_bias=12.','\t\tm.lod_bias=128. if key=="SchoolBark" else 12.')
# Final contacts -- count tips and validate position after matching
# the runtime transplant and school windbreak notch for both layers.
tree_report={}
for tr in alltrees:
 p=tr['v'];ix=tr['ix'];kind=tr['kind'];s=tr['src'][ix]
 if not bounds(tr['foot']):continue
 tipids=[]
 if kind=='Lo':
  ts=54+np.arange(7)[:,None]*36+np.arange(6)
  tips=p[ts].mean(1);tipids=[0,2,3,5,6,8,9]
  tips=take(tips,slice(None));s=take(s,slice(None))
 elif kind=='Sc':
  tips=transform(p[47+np.arange(5)[:,None]*30+np.arange(5)].mean(1));s=take(transform(s),slice(None));tipids=np.arange(5)
 else:
  tips=p[31+np.arange(7)[:,None]*10+np.arange(5)].mean(1);tipids=np.arange(7)*(len(ix)//7)
 assert not set(ix).intersection(drops[tr['sec']])
 delta=np.max(np.linalg.norm(s[tipids,:3]-tips,axis=1));assert delta<.0017,(kind,tr['id'],delta)
 words=tree_report.setdefault(kind,dict(stands=0,terminal_tips=0,paired_lobes=0,maximum_tip_error=0.,highest_rim=-99.,minimum_bark_clearance=99.))
 words['stands']+=1;words['terminal_tips']+=len(tips);words['paired_lobes']+=len(s)
 trem=transform(tr['ring']) if kind=='Sc' else tr['ring']
 vv=transform(p) if kind=='Sc' else p
 words['maximum_tip_error']=max(words['maximum_tip_error'],float(delta))
 words['highest_rim']=max(words['highest_rim'],rimair(trem))
 words['minimum_bark_clearance']=min(words['minimum_bark_clearance'],float(limits(vv).min()))
for row in tree_report.values():
 print(row)
 assert row['highest_rim']<0 and row['minimum_bark_clearance']>.15
write('village_tree_audit.json',dict(ground={k:sig(Soil/k) for k in ('CampusEntryGround.glb','SchoolBanks.glb')},routes=sig(route_file),bounds_audit=audit,bark_audit=tree_report,fitted=checks,groundbrush=regrounded,edited_vertices=patchlog,retired={k:sorted(map(int,v)) for k,v in drops.items() if v}))
print('PASS: only listed vegetation accessors changed; physics/indices intact.')
