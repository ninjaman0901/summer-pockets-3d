"""Village J. Shape the actual GateRoad mesh: no separate painted deck, buried stairs or player correction.
A middle axis runs through all three tiers and takes a single bank turn to the opposite residential cross."""
from common import *
os.chdir(B)
import spine_math as design
os.chdir(P)
delta=design.lo13_shift
local_shift=delta*[-1.,1.,-1.]
route=design.axis
idx0=lens(xz(route)-design.rv2[0,::2]).argmin()
high=route[:idx0+1];low=route[idx0:]
s0=arc(high)[-1];end=arc(route)[-1]
m=gl('CampusEntryGround');key='GateRoad-col';v=m.read(key);uv=m.read(key,'TEXCOORD_0');col=m.read(key,'COLOR_0')
s=gl('LowerPoolLane');ss=gl('SettlementSupport');ll=read('lower_lane');setdata=read('settled')
ref=Field(I,'CampusEntryGround');ref2=Field(I,'ground')
# Move the last home east by one and a half metres, including the step collider and every clip rail.
for k in ['HamWood','HamRoof','HamGlass','HamStones','HillsideLimits-colonly']:
 p=s.read(k);ids=s.read(k,'indices');x,y,z=local(p).T
 selected=(x>-260)&(x<-251.6)&(z< -197.92)
 assert selected.sum()==dict(HamWood=2616,HamRoof=1910,HamGlass=120,HamStones=4040,**{'HillsideLimits-colonly':3168})[k]
 assert (selected[ids].all(1)==selected[ids].any(1)).all()
 p[selected] += delta*[-1.,1.,-1.]
for k in ss.meshes:
 p=ss.read(k);x,y,z=p.T
 sel=(x>=-260)&(z<=-197.4)&(x<-251.6)&(z>-205.5)
 if k=='SupportSolids-colonly':
  assert sel.sum()==24;p[sel]+=delta
 else:assert not sel.any()
ed={}
for k in ['StoneSkirts','SupportSolids-colonly']:
 f=ss.read(k,'indices')
 assert f[468:480].min()==936 and f[468:480].max()==959
 assert np.all((f[468:480]>=936)&(f[468:480]<960))
 trim(ss,k,(np.arange(len(f))<468)|(np.arange(len(f))>=480),ed)
save(ss,ed)
lot=ll['plot_details'][13]
lot['pad'][4]+=delta[1]; lot['ridge']+=delta[1]
lot['pad'][:2]=put(np.array(lot['pad'][:2])-delta[::2])
ll['homes'][13]=put(ll['homes'][13]+local_shift)
ll['paths'][17]=put(ll['paths'][17]+local_shift)
ll['paths'][2][0]=put(ll['paths'][2][0]+local_shift)
for r in setdata:
 if r['id']=='Lo13':r['anchor']=put(r['anchor']+delta)
wr('settled',setdata)
sp=read('threshold_spines')
for r in sp:
 if r['id']=='Lo13':
  for k in ('foot','up','axis'):r[k]=put(r[k]+delta)
wr('threshold_spines',sp)
for ef in ['home_tour','home_wear']:
 wear=read(ef,B/'tests');leg=wear['Lo13']
 if ef=='home_tour':
  leg[-6:]=put(leg[-6:]+delta)
  wear['Sc03'][0]=leg[-6]
 else:leg[:]=put(leg+delta)
 wr(ef,wear,P/'tests')
# Signed distances and height envelope of the rotated stone plinth of every household.
def base(q,ids=range(14),plus=0.):
 d=np.full(len(q),999.);roof=d.copy();who=np.zeros(len(q),int)
 for i in ids:
  item=ll['plot_details'][i]
  cx,cz,w,b,y=item['pad'];a=radians(item['yaw']);c=cos(a);u=sin(a)
  wh=np.array([w,b]);q0=xz(q)-[-297-cx,-146-cz]
  r=abs(q0@np.array([[c,-u],[u,c]]))-wh-plus
  t=lens(r.clip(0))+np.minimum(0.,r.max(1))
  change=t<d;d[change]=t[change];roof[change]=26.4+y;who[change]=i
 return d,roof,who
# Base reorientation and 2D shoulder treatment at every vertex. Do not move the pool, upper gate, west return or ring.
p=local(v);x,y,z=p.T
cand=np.flatnonzero((x>-303)&(x<-246)&(z< -175)&(z>-213));q=p[cand];x,y,z=q.T;old=y.copy()
d,u,h,lat=foot(q,route,9.)
# Use signed stair envelopes, and preserve the topological outline of this terrain patch.
_,newbank=design.calc()
y[:]=newbank[cand,1]
width=np.interp(u,[0,4,8,10,12.2,16,19,21,27,30,38,53,65,70,74,77.2,79],[1.0,.84,.82,.79,.675,.664,.702,.72,.685,.695,.796,.88,.814,.717,.82,.95,.95])
rd=z-design.edgez(x)
# Lighting continuity: contour material on the bank but never on the actual walking band.
p[cand,1]=y;v[cand]=inverse(p[cand])
cut=width-d;use=(cut>-1.35)&(rd>1.44)
uv[cand[use],0]=np.maximum(uv[cand[use],0],cut[use])
# Short entry from the old low row to the adjusted final door.
porch=local(np.asarray(ll['paths'][17]));porch=np.vstack([[-254.85,16.403,-197.63],porch]);dd,uu,hh,_=foot(q,porch,3.2)
uv[cand,0]=np.maximum(uv[cand,0],.545-dd)
col[cand,2]*=1.-sm(1.85,.7,d)
moved=np.zeros(len(p),bool);moved[cand]=abs(y-old)>.000002;normals(m,key,moved);save(m)
print('campus changed',moved.sum(),'Y envelope',detail(y-old),'final centreline',s0,end, 'm')
F=Field(A,'ground CampusEntryGround')
def check(q,name):
 line=resamp(q,.04);dl=np.maximum(1e-5,lens(np.diff(xz(line),axis=0)))
 tang=np.gradient(xz(line),axis=0);ortho=tang[:,::-1]*[-1.,1.]/np.maximum(1e-6,lens(tang)[:,None])
 rpt=[]
 for off in [0,-.32,.32,-.52,.52,-.7,.7]:
  row=xz(line)+ortho*off;h=F(row)
  s=np.diff(h)/dl;ix=np.argmax(abs(s))
  rpt.append(dict(offset=off,grade=detail(s),worst_xz=put(row[ix]),steps_over_4cm=int(sum(abs(np.diff(h))>.04)),max_step=round(float(abs(np.diff(h)).max()),5),elevation=detail(h-line[:,1])))
  print('grade',name,off,detail(s),'worst',put(row[ix]),'errs',detail(h-line[:,1]))
 return rpt
audit=check(route,'centre')
mark=read('branches',D)
# Exact player route, no flight. The western side path and its established exits remain.
line=resamp(route,.57);leg=drape(line,F)
ll['middle_lane']=put(inverse(leg));ll['design']+=' J: central shared passage and descending bend to the opposite homes are original authored paths.'
wr('lower_lane',ll)
# Replant displaced trees as a whole. Branch endpoints own their sprays, not merely nearby foliage.
src=read('campus_crowns');cp=np.array(src,float)
tl=s.read('ForestBark');pl=local(tl);assert len(pl)==214*300
sprays=np.ones(len(cp),bool);survive=np.ones(214,bool)
auditroot=[];newpos=[];protected=read('school_grade')['climb']
for i,b in enumerate(pl.reshape(-1,300,3)):
 tip=b[54+np.arange(7)[:,None]*36+np.arange(6)].mean(1)
 dd=lens(tip[:,None]-cp[None,:,:3]);t=dd.argmin(1); assert dd.min(1).max()<.001 and np.all(np.diff(t)==[2,1,2,1,2,1])
 inds=np.arange(t[0],t[0]+12);sprays[inds]=False
 srcpts=b[:8].copy();pt=srcpts.mean(0);x,y,z=pt
 if not(-304<x<-245 and -213<z<-175):continue
 used=foot(pt[None],route,7)[0][0]
 mx=base(pt[None],[13])[0][0]
 root=pt.copy()
 needs=(used<1.82) or (mx<1.55) or (i in [165,166,167,171,172,173,174,197,198,200,202,205,208,209] and (used<2.35 or mx<1.78))
 base0=F(srcpts); base1=np.maximum(ref(srcpts),ref2(srcpts))
 if needs:
  # Relocated to natural gaps below old track, not a row on the upper edge.
  survive[i]=False
  cp[inds,3:]=0
  auditroot.append([i,'retired by new passage',put(pt)])
  continue
 if np.any(abs(base0-base1)>.0005):
  # Rigid placement on average, then seat the eight root corners individually.
  dy=float(F(pt)-max(ref(pt),ref2(pt)))
  b[:,1]+=dy;cp[inds,1]+=dy
  b[:8,1]=np.minimum(b[:8,1],base0-.125)
  auditroot.append([i,'reseated',round(dy,4)])
  tl[300*i:300*i+300]=inverse(b)
new={}
if not survive.all():
 ix=s.read('ForestBark','indices')
 assert ((ix.min(1)//300)==(ix.max(1)//300)).all()
 trim(s,'ForestBark',survive[ix[:,0]//300],new)
# Free low leaves are rooted on the changed ground. Clear clutter in the actual passage.
sel=sprays&(cp[:,0]>-304)&(cp[:,0]<-245)&(cp[:,2]>-213)&(cp[:,2]<-175)
zz=cp[sel];below=np.maximum(ref(zz[:,:3]),ref2(zz[:,:3]));after=F(zz[:,:3])
near=foot(zz[:,:3],route,7)[0]
clear=((near<.91+zz[:,3]*.9)|(base(zz[:,:3],[13])[0]<.22+zz[:,3]))&(zz[:,1]<below+3.7)
zz[:,1]+=after-below;zz[clear,3:]=0
cp[sel]=zz
wr('campus_crowns',put(cp[cp[:,3]>0]))
save(s,new)
spine=dict(upper=put(drape(resamp(high,.6),F)),bank=put(drape(resamp(low,.56),F)),west=mark['WestBranch'],east=mark['EastBranch'],middle=put(leg))
wr('spine',spine,W)
wr('school_fit',dict(axes_m=round(end,3),changed=int(moved.sum()),corners=put(delta),measure=audit,tree_moves=auditroot,open_sprays=int(clear.sum())),W)
print('trees affected',auditroot)

import build_home_approaches as home
home.routes['EastLink']=np.array(mark['EastShortcut'])[:,::2].tolist()
home.bake()
