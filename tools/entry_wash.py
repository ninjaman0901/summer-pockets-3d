#!/usr/bin/env python3
"""Author a removable H woodland floor layer. No engine or project writes.
python3 -B entry_wash.py /absolute/H /tmp/new-folder
The unmodified H mesh is sampled, never edited. Coordinates in metres (XZ, +Y up).
The glade and K14 are authored geometry; no claim of an exact episode layout.
"""
import os,sys,math,hashlib,random,struct,json,argparse
from pathlib import Path
from collections import defaultdict,Counter
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[var]='1'
sys.dont_write_bytecode=True
arg=argparse.ArgumentParser(description=__doc__)
arg.add_argument('project',type=Path);arg.add_argument('out',type=Path)
A=arg.parse_args()
root=A.project.resolve(strict=True);out=A.out.resolve()
if (A.out.is_symlink() or out.is_relative_to(root) or not out.is_relative_to('/tmp') or not out.parent.is_dir()
    or out.exists() and (not out.is_dir() or any(out.iterdir()))):sys.exit('Use a fresh /tmp output folder.')
assets=root/'assets/village';src=assets/'KamomeCove.glb'
sys.path.insert(0,str(root/'tools'))
import numpy as np
from ground_sampler import GroundSampler,GLB
from anime_mesh_lib import MeshBuilder,rgb,shade,mix_rgb
from math import sin,cos,tau,pi,hypot
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
immutable=(src,assets/'ground.glb',assets/'kamome_route_waypoints.json',root/'lighting/rail_glade.dat',assets/'woodlane.json')
before={p:sha(p) for p in immutable}
def data(file):return json.loads((assets/file).read_text(encoding='utf8'))
o=data('kamome_route_waypoints.json')
K=np.array(o['walk_waypoints'],float);S=np.array(o['store_siding']);F=np.array(data('woodlane.json')['forest'])
A1=np.array(o['glades']['a'])
door=np.array(o['ep05_study']['store_door'])
assert o['ep05_study']['first_rail_station']==14 and np.allclose(door,[-226.2,25.437,151.74])
def xz(q):return np.asarray(q)[...,[0,-1]]
def length(q):return np.linalg.norm(q,axis=-1)
def unit(q):return q/np.linalg.norm(q)
def rnd(q,n=5):return np.round(np.asarray(q,float),n).tolist()
def H2(p,h):return np.array([p[0],h,p[1]])
U=np.array([0.,1.,0.])
def dist(v,p):
 v=xz(np.atleast_2d(v));p=xz(p);a=p[:-1];b=np.diff(p,axis=0)
 t=v[:,None,:]-a;u=np.clip((t*b).sum(2)/np.maximum(1e-9,(b*b).sum(1)),0,1)
 return length(t-u[:,:,None]*b).min(1)
def smooth(a,b,s):
 t=min(1,max(0,(s-a)/(b-a)));return t*t*(3.-2.*t)
g=GLB(src);terrain=GroundSampler(root)
C='KamomeSolids-colonly';E='EarthRock';G='GrassTerrain';T='TimberWood';M='MetalTrim'
def soup(k):return g.read(k)[g.read(k,'indices')].astype(float)
def local(t):
 x,y,z=t.transpose(2,0,1)
 return t[(x.min(1)<-206)&(x.max(1)>-255)&(z.max(1)>115)&(z.min(1)<154)&(y.max(1)>11.)]
# Recover the welded track section, including the small offsets between K markers.
# Every sampled quad must be both an actual visible face and a physical face.
quads=g.read(C)[24:5000].reshape(-1,4,3).astype(float)
q=quads[(abs(length(quads[:,0]-quads[:,1])-3.32)<.00005)&(quads[:,0,1]==quads[:,1,1])][:33]
assert len(q)==33 and np.array_equal(q[:-1,2:4],q[1:,1::-1]),'unsupported H route'
bed=q[:,:2].mean(1);P=xz(bed);N=xz(q[:,1]-q[:,0])/3.32
assert length(P[::2]-xz(K[:17])).max()<.008
assert length(P[28]-xz(S[0]))<.00003
L=np.r_[0.,np.cumsum(length(np.diff(P,axis=0)))];nose=L[28]
def section(s):
 i=min(len(L)-2,max(0,int(np.searchsorted(L,s,side='right'))-1));t=(s-L[i])/(L[i+1]-L[i])
 n=unit((1.-t)*N[i]+t*N[i+1]);return (1.-t)*P[i]+t*P[i+1],n,np.array([n[1],-n[0]])
def pos(s,d=0):
 p,n,u=section(s);return p+d*n
def triangles(t):return set(tuple(sorted(map(tuple,f))) for f in t)
weld=triangles(np.vstack([q[:30,[0,1,2]],q[:30,[0,2,3]]]))
assert weld<=triangles(local(soup(C))) and weld<=triangles(local(soup(E)))
# Remove no source triangles. Record only the legacy paired vertical V-blades
# inside the covered stations. Optional GDScript uses a private display copy.
def legacy(t):
 z=t[np.arange(len(t))[:,None],np.argsort(t[:,:,1],axis=1)]
 h=z[:,2,1]-z[:,0,1];base=length(z[:,1]-z[:,0])
 lean=length(xz(z[:,2]-z[:,:2].mean(1)))
 sel=(abs(z[:,1,1]-z[:,0,1])<.0001)&(h>.101)&(h<.356)&(base>.064)&(base<.142)&(lean>.032)&(lean<.167)
 return sel,z[:,:2].mean(1)
grass=local(soup(G));blades,bases=legacy(grass)
old=bases[blades];old=old[dist(old,P[:30])<1.58]
terminal=unit(P[29]-P[28])
old=old[(((xz(old)-P[28])@terminal<1.72)|(dist(old,P[:26])<1.58))]
# Cluster to within 1 mm; all members are six-face crossed tufts.
centers=[]
for v in old:
 if centers and max(abs(v-centers[-1][0]))<.001:centers[-1].append(v)
 else:centers.append([v])
assert all(len(c)==6 for c in centers),Counter(map(len,centers))
V=np.array([np.mean(c,axis=0) for c in centers])
assert len(V)==120 and (length(V[:,None]-V[None,:])+1000*np.eye(len(V))).min()>.15
# Project actual upwards-facing triangles, not piles of V-grass or elevated props.
# Native terrain is an independent candidate. The wall and steep outer skirt
# are retained for collision/visibility QA, never extrapolated as flat floor.
class Skin:
 def __init__(self,t):
  a=t[:,0];b=t[:,1]-a;c=t[:,2]-a
  den=b[:,0]*c[:,2]-b[:,2]*c[:,0];good=den< -1.e-8
  self.t=t[good];self.a=a[good];self.b=b[good];self.c=c[good];self.d=den[good]
  grid=defaultdict(list)
  for i,f in enumerate(self.t):
   low=np.floor(xz(f).min(0)-.0001).astype(int);high=np.floor(xz(f).max(0)+.0001).astype(int)
   for x in range(low[0],high[0]+1):
    for z in range(low[1],high[1]+1):grid[x*512+z].append(i)
  self.grid={k:np.array(q,int) for k,q in grid.items()}
 def sample(self,pp,native=True):
  p=np.atleast_2d(pp);v=(terrain.new(p[:,0],p[:,1]) if native else np.full(len(p),-1.e4))
  keys=np.floor(p).astype(int)@[512,1];order=np.argsort(keys);keys=keys[order]
  for ix in np.split(order,np.flatnonzero(np.diff(keys))+1):
   if len(ix)==0:continue
   key=int(np.floor(p[ix[0],0])*512+np.floor(p[ix[0],1]));j=self.grid.get(key)
   if j is None:continue
   a,b,c,d=self.a[j],self.b[j],self.c[j],self.d[j];x,z=p[ix].T
   dx=x[:,None]-a[:,0];dz=z[:,None]-a[:,2]
   s=(dx*c[:,2]-dz*c[:,0])/d;r=(dz*b[:,0]-dx*b[:,2])/d
   on=(s>=-1.e-6)&(r>=-1.e-6)&(s+r<=1.000001)
   h=np.where(on,a[:,1]+s*b[:,1]+r*c[:,1],-1.e4).max(1)
   v[ix]=np.fmax(v[ix],h)
  return v
visible=Skin(np.vstack([grass[~blades],local(soup(E))]));floor=Skin(local(soup(C)))
# Estimate actual footprint intensity in the terrain shader. The generated
# geometry uses the same green (worn path) and red (steel apron) channels.
wear=np.fromfile(root/'lighting/rail_glade.dat','u1').reshape(301,601,4)/255.
def cue(p):
 x,z=(p+[324.,-104.])*5;i,j=int(x),int(z);x-=i;z-=j
 return (1-z)*((1-x)*wear[j,i]+x*wear[j,i+1])+z*((1-x)*wear[j+1,i]+x*wear[j+1,i+1])
def profile():
 for s in np.arange(.5,nose+1.8,1.):
  a,b,u=section(s);d=np.array([-2.,-1.7,-1.43,-.68,0,.68,1.43,1.7,2.])
  r=a+b*d[:,None];y=visible.sample(r);f=floor.sample(r);z=y[4]
  print('%4.1f'%s,' '.join('%5.2f'%v for v in y-z),' diff',' '.join('%5.2f'%v for v in y-f))
 print('old roots',len(V),'end',nose)
if os.environ.get('ENTRY_PROFILE'):profile();sys.exit()
R=random.Random(271824);u=R.uniform;pick=R.choice
B=MeshBuilder(seed=271824)
STONE='EntryShale';LEAF='EntryGreens'
# A local component is committed only after the entire anchor group agrees
# between the existing visible soil, the walk mesh, and neighbouring props.
anchors=[];numbers=Counter();occupied=[];rejected=Counter();log=[]
def blocked(origin,targets,tri):
 # Parametric segment/triangle intersections. Discard distant AABBs first.
 allq=np.vstack([origin,targets])
 t=tri[np.all(tri.min(1)<=allq.max(0)+.01,axis=1)&np.all(tri.max(1)>=allq.min(0)-.01,axis=1)]
 if not len(t):return np.zeros(len(targets),bool)
 e=t[:,1]-t[:,0];f=t[:,2]-t[:,0];o=origin-t[:,0]
 cross=np.cross(o,e);numer=(f*cross).sum(1);result=[]
 for d in targets-origin:
  k=np.cross(d,f);den=(e*k).sum(1);keep=abs(den)>1.e-10
  w=np.where(keep,den,1.);s=(o*k).sum(1)/w;r=(d*cross).sum(1)/w;tt=numer/w
  result.append(bool(np.any(keep&(s>=0)&(r>=0)&(s+r<=1.)&(tt>0)&(tt<.9999))))
 return np.array(result)
eyes=[K[j]+U*(1.65+floor.sample([xz(K[j])])[0]-K[j,1]) for j in (12,13,14)]
doortarget=np.array([door+[.05,h,z] for z in np.linspace(-1.43,1.43,17) for h in np.linspace(.06,2.28,15)])

class Part:
 def __init__(self,key):
  self.key=key;self.pos=[];self.nr=[];self.col=[];self.ind=[];self.roots=[]
 def pt(self,p,n,c,base=False):
  i=len(self.pos);self.pos.append(p);self.nr.append(unit(n));self.col.append(rgb(c))
  if base:self.roots.append(i)
  return i
 def tri(self,i,j,k):
  self.ind.extend([i,j,k])
 def quad(self,i,j,k,l):
  self.ind.extend([i,j,k,i,k,l])
 def emit(self,kind,s,d):
  if s>49.:
   tri=np.array(self.pos)[np.array(self.ind).reshape(-1,3)]
   if any(np.any(blocked(eye,doortarget,tri)) for eye in eyes):
    rejected['door_low_sill_line']+=1;return
  v,n,c,f=B.groups[self.key];start=len(v);v.extend(self.pos);n.extend(self.nr);c.extend(self.col)
  f.extend(start+i for i in self.ind)
  anchors.extend((self.key,start+i,kind) for i in self.roots)
  numbers[kind]+=1;log.append((kind,s,d,start,len(self.pos)))
def surface(pp):
 h=visible.sample(pp);z=floor.sample(pp)
 if np.max(abs(h-z))>.0018:
  rejected['nonmatching_support']+=1;return None
 return h
def avoid(p,r):
 if not occupied:return False
 q=np.asarray(occupied)
 return np.any(np.sum((p-q[:,:2])**2,axis=1)<(.78*(q[:,2]+r))**2)
def occ(p,r):occupied.append([*p,r])
def mark(p):return max(cue(p)[:2])
# Thin leaf-shaped fragments turn into rougher, lichen-mottled, split clasts
# at the inside of the bends. All outer rims intentionally intersect the soil.
gray=['a8a591','918e81','b8b29d','aaa58d','a39d88','958f7c','adad9f','868679','a79c86','b4ac96','bbb49f']
bank=['909280','838570','998f78','908977','8a897d','a6a28f','898578','92947d']
def shard(s,d,a,b,high,gamma,kind):
 center,n,u0=section(s);p=center+d*n
 if abs(d)>1.60 or avoid(p,a*.85):return
 if kind=='wash' and (mark(p)<.28 or abs(d)>.89):return
 if kind=='cluster' and abs(d)<.73:return
 if s>nose-.21 and abs(d)<1.06:return
 if s>52 and dist(p,A1)[0]<.56+a and high>.023:return
 # Broken polygon vertices share a single mineral axis within each outcrop.
 # Lower rims and summit follow the actual sloping face independently.
 axis=u0*cos(gamma)+n*sin(gamma);other=np.array([-axis[1],axis[0]])
 size=R.randint(5,7) if a<.10 else R.randint(7,9);t=u(-.48,.48)
 contour=[];angle=[]
 for j in range(size):
  ang=t+tau*j/size+u(-.14,.14);angle.append(ang)
  x=cos(ang);y=sin(ang);damp=u(.81,1.12)
  contour.append((axis*(a*(x+.13*y))+other*b*y)*damp)
 contour=np.array(contour);detail=a>.116 and kind=='cluster'
 bevel=u(.62,.82);shift=(axis*(u(-.14,.14)*a)+other*u(-.13,.13)*b)
 rings=[p+contour]
 if detail:rings.append(p+contour*.967+.35*shift)
 rings.append(p+contour*bevel+shift)
 peaks=p+shift+axis*a*u(-.12,.14)
 pp=np.vstack([*rings,peaks])
 if dist(pp,P[:31]).max()>1.61:return
 if high>.022 and dist(pp,K[:17]).min()<.69:return
 y=surface(pp)
 if y is None:return
 # Reject a clast straddling a vertical edge or exposed ledge, not merely its centre.
 if np.ptp(y)>a*.77+.017:return
 out=Part(STONE);pig=pick(gray if kind=='wash' else bank);tint=u(.88,1.16);tilt=u(-.16,.16)
 span=max(.009,min(.028,high*.59))
 for j,line in enumerate(rings):
  base=j==0;top=j==len(rings)-1
  for i,xy in enumerate(line):
   ang=angle[i]
   rad=unit(axis*cos(ang)*b+other*sin(ang)*a)
   rise=-span if base else high*((.816 if top else .361)+tilt*cos(ang)+u(-.082,.078))
   k=0 if kind=='wash' else (.41+.39*sin(8.42*xy[0]-4.32*xy[1]))*(.28 if top else .63)
   color=mix_rgb(pig,'758149',k)
   col=shade(color,tint*((.44 if base else .74) if not top else u(.85,1.10)))
   normal=H2(rad*(.36 if top else 1.),.89 if top else .42)
   out.pt(H2(xy,y[j*size+i]+rise),normal,col,base)
 top=out.pt(H2(peaks,y[-1]+high),H2(-.13*u0,1.),shade(pig,tint*1.052))
 for j in range(size):
  k=(j+1)%size
  for m in range(len(rings)-1):
   h=m*size;out.quad(h+j,h+j+size,h+k+size,h+k)
  h=(len(rings)-1)*size;out.tri(h+j,top,h+k)
 out.emit(kind,s,d);occ(p,a*.86)
# Material pulses, not mirrored shoulders. The larger hand-placed pieces
# are below ankle height. Leave the view into the western glade open.
outcrops=[
 (2.09,1.27,.225,.144,.095,-.29),(2.48,1.19,.103,.070,.055,.21),
 (6.73,-1.20,.165,.115,.069,.48),(7.26,-1.16,.212,.119,.058,-.64),
 (12.66,1.24,.24,.126,.092,.26),(13.14,1.13,.192,.147,.078,.41),
 (14.23,1.35,.149,.121,.06,.27),(16.89,1.33,.232,.135,.074,-.49),
 (17.26,1.14,.149,.095,.059,-.39),(18.15,1.23,.26,.165,.11,-.43),
 (24.42,1.32,.227,.145,.084,.17),(24.97,1.18,.16,.143,.07,.23),
 (25.38,1.22,.217,.18,.114,.35),(25.83,1.06,.129,.092,.046,.29),
 (29.45,-1.30,.25,.133,.078,-.22),(29.91,-1.25,.16,.12,.094,.02),
 (32.38,1.25,.30,.169,.132,-.47),(32.88,1.33,.20,.141,.077,-.31),
 (33.63,1.21,.204,.116,.057,-.65),(38.94,-1.32,.148,.089,.062,.19),
 (41.7,1.28,.254,.125,.121,-.48),(42.13,1.21,.17,.113,.074,-.65),
 (46.16,1.31,.174,.113,.069,.03),(50.27,-1.35,.218,.143,.067,.51),
 (55.19,1.26,.19,.101,.078,.41),(55.72,1.08,.106,.071,.043,.73),
 (57.54,-.94,.128,.082,.056,.71),(58.63,1.27,.105,.078,.06,-.5)]
for params in outcrops:shard(*params,'cluster')
for s,d,a,b,h,yaw in outcrops:
 for _ in range(R.randint(2,5)):
  size=u(.034,.10);shard(s+u(-.75,.75),d+u(-.30,.30),size,u(.44,.84)*size,u(.23,.48)*size,yaw+u(-.58,.58),'cluster')
# Lenses at lightly worn channels and inside turns. Some metres rest bare.
fans=[
 (1.22,.42,.65,-.39,12),(3.65,-.21,1.,.52,8),(6.89,-.62,.89,.32,15),
 (10.23,.11,.74,-.77,6),(12.85,.61,.82,-.49,13),(14.04,.24,.47,-.33,7),
 (17.83,-.17,1.37,.37,6),(18.29,.59,1.03,-.29,12),(21.18,-.41,.57,.23,5),
 (24.94,.46,1.39,-.49,19),(26.19,.13,.44,-.67,7),(29.62,-.51,.91,.65,14),
 (31.31,-.09,.41,.41,7),(32.77,.58,.89,-.47,16),(33.6,.39,.55,-.23,6),
 (37.35,-.32,1.12,.23,8),(40.75,.49,.78,-.41,9),(42.09,.49,1.02,.53,12),
 (46.64,-.22,.82,-.83,10),(47.14,.14,.42,-.21,4),(49.91,-.53,1.32,.78,13),
 (52.13,.32,.601,-.31,8),(54.96,.51,.97,-.76,15),(56.74,-.29,.82,.46,7),
 (57.84,-.51,.49,.52,9),(57.91,.57,.51,-.68,5)]
for s,d,size,yaw,count in fans:
 for i in range(count):
  ds=u(-1,1)*size;dd=u(-.23,.23)+ds*sin(yaw)*.34
  a=(u(.07,.139) if i<2 else u(.027,.078))*(1.-.29*abs(ds/size))
  shard(s+ds,d+dd,a,a*u(.39,.84),min(.018,a*u(.137,.303)),yaw+u(-.73,.73),'wash')
# Fine tapering willow-shaped leaf litter with a slightly rolled centre vein.
# Half embedded at both ends; no floating decals or duplicate painted path.
def litter(s,d,spread):
 center,n,axis=section(s);p=center+n*d
 if avoid(p,.02) or abs(d)>1.53:return
 a=u(-1.,1.)+spread;vx=axis*cos(a)+n*sin(a);vz=np.array([-vx[1],vx[0]])
 width=u(.009,.024);vx*=u(.045,.092)
 pp=np.array([p-vx,p-vx*.19+vz*width,p+vx+.45*width*vz,p-.78*vz*width,p+.14*vx])
 y=surface(pp)
 if y is None:return
 m=Part(LEAF);ink=pick(['a77337','977740','b29858','b58446','9d8a4c','877548','b8ad6e','896649','887440'])
 for i,(xy,h) in enumerate(zip(pp,y)):
  m.pt(H2(xy,h+[-.004,.004,-.002,.003,.012][i]),U,shade(ink,[.61,.76,.83,.98,1.17][i]),i in (0,2))
 for i in range(4):m.tri(i,(i+1)%4,4)
 m.emit('litter',s,d);occ(p,.027)
for s,d,r in [(2.4,1.,.83),(5.8,-.77,.65),(8.1,-.33,.72),(13.4,.73,.98),(16.7,.95,.86),(20.57,-.81,1.1),(22.32,-.33,.56),(25.6,.83,.93),(26.31,.26,1.1),(28.72,-.87,.58),(32.48,.83,.75),(35.04,.57,.67),(38.66,-.62,1.2),(44.09,.65,.79),(47.66,.21,.84),(50.46,-.72,1.33),(54.01,.86,.74),(56.98,-.71,1.06),(57.64,.62,.46)]:
 a=u(-pi,pi)
 for _ in range(R.randint(4,10)):litter(s+u(-r,r),d+u(-.39,.34),a)
# A few fans of young ferns lean away from the cut. Each frond has a curled
# central rib and paired tapering pinnae that shorten towards the tip.
def plant(s,d,r,kind):
 p0,n,axis=section(s);p=p0+d*n
 if avoid(p,.046) or abs(d)>1.58:return
 if dist(p,A1)[0]<.59+r*.86:return
 if s>nose-.19 and abs(d)<1.02:return
 if kind=='fern' and (abs(d)<1.04 or mark(p)>.57):return
 if kind=='grass' and mark(p)>.8 and abs(d)<.65:return
 if s>nose and min(dist(p,S)[0],dist(p,P[28:])[0])<.89:return
 slender=kind in ('grass','nose');hue=u(.89,1.08)
 f=Part(LEAF)
 cnt=R.randint(5,9) if slender else R.randint(4,6)
 phase=u(0,tau)
 origins=np.array([p+np.array([u(-.031,.031),u(-.027,.027)]) for i in range(cnt)])
 gy=surface(origins)
 if gy is None:return
 for i,at in enumerate(origins):
  a=phase+i*2.39996+u(-.20,.24)
  direction=cos(a)*axis+sin(a)*n;away=H2(direction,0.)
  lateral=H2(np.array([-direction[1],direction[0]]),0.)
  org=H2(at,gy[i]-.014);lit=u(.86,1.21)*hue
  height=r*u(.68,1.07);reach=r*u(.42,.92)
  if i==0:height*=1.1;reach*=.62
  if slender:
   # Two-segment bent blades and a folded light edge. No vertical cards.
   pigment=pick(['718f39','839d43','7b913a','7b9b45','799640','9fac53','729348','a0ac4c','94a543'])
   width=max(.006,r*u(.033,.087))
   bend=u(.63,1.1)
   mid=org+away*(reach*.31)+U*(height*.72)
   tip=org+away*reach+U*height*bend+lateral*width*u(-1.7,1.7)
   inside=unit(U*.68-away*.75);normal=unit(U-away*.21)
   shade1=shade(pigment,.31*lit);shade2=shade(pigment,.79*lit)
   j=f.pt(org,inside,shade1,True)
   f.pt(mid-lateral*width,unit(inside-lateral*.37),shade2)
   f.pt(mid+U*(width*.44)-away*(width*.27),inside,shade(pigment,lit*1.2))
   f.pt(mid+lateral*width,unit(inside+lateral*.38),shade(pigment,lit*.83))
   f.pt(tip,normal,shade(mix_rgb(pigment,'c2c364',.42),lit*1.04))
   f.tri(j,j+1,j+2);f.tri(j,j+2,j+3);f.tri(j+1,j+4,j+2);f.tri(j+2,j+4,j+3)
   continue
  pigment=pick(['42783a','437d37','527f3e','4d8343','698d3b','50813a','467744','507f39'])
  topgreen=pick(['94b648','9fbb56','91ab43','a1b84f','85ad51','99b657'])
  curls=u(-.22,.23);height*=.84;reach*=1.13
  arch=u(.36,.62);twist=u(-.50,.50)
  # Smooth central stalk. Pin leaves meet the ribbon at a shared sample,
  # not a straight interpolation between two unsupported pads.
  count=5 if r<.33 else 6
  midpoints=[]
  for j in range(count+2):
   t=j/(count+1)
   off=reach*(t**1.41);y=height*(t*(1.-arch)+.75*t*(2.0-1.17*t))
   q=org+away*off+U*y+lateral*(reach*t*t*curls)
   midpoints.append(q)
  margin=u(.0042,.0083)
  for j,q in enumerate(midpoints):
   t=j/(count+1);edge=margin*(1.-.82*t)
   l=unit(lateral+U*twist*t);nn=unit(U-away*(1.35-1.72*t)-lateral*(twist*t))
   color=mix_rgb(pigment,topgreen,.14+.63*t)
   off=f.pt(q-l*edge,nn,shade(color,(.41+t*.63)*lit),j==0)
   f.pt(q+l*edge,nn,shade(color,(.52+t*.65)*lit),j==0)
   if j:f.quad(prev,prev+1,off+1,off)
   prev=off
   if j==0 or j==count+1:continue
   scale=(.75+.37*sin(pi*t))*(1.-t**1.38);basis=unit(midpoints[j+1]-midpoints[j-1])
   for side in (-1,1):
    wid=margin*2.07*scale
    span=r*(.288 if j>1 else .176)*scale*u(.88,1.13);tw=side*l
    vein=unit(tw+basis*(.26+.57*t))
    base=q+tw*edge*.4
    tip=base+vein*span+U*(span*u(-.22,.13))
    m=base+vein*(span*.44)+U*wid*.46
    norm=unit(nn+tw*.24)
    exposed=mix_rgb(color,topgreen,.18+.35*t)
    k=f.pt(base,nn,shade(color,lit*(.57+.14*t)))
    f.pt(m-basis*wid*.91,norm,shade(color,lit*.72))
    f.pt(tip,norm,shade(exposed,lit*(.95+.17*t)))
    f.pt(m+basis*wid*1.22,nn,shade(color,lit*1.15))
    if side==1:f.quad(k,k+1,k+2,k+3)
    else:f.quad(k,k+3,k+2,k+1)
 v=np.array(f.pos)
 if kind!='nose' and (dist(v,K[:17]).min()<.56 or dist(v,S).min()<.56):return
 elif kind=='nose' and (dist(v,K[:17]).min()<.36 or dist(v,S).min()<.36):return
 if dist(v,A1).min()<.53:return
 if s>nose-.42 and len(v):
  # Beyond the abrupt buried noses protect the two steel axes and sleepers.
  if min(dist(v,S)[(xz(v)-P[28])@terminal>-.11],default=99)<.835:return
  if min(dist(v,P[28:])[(xz(v)-P[28])@terminal>-.11],default=99)<.835:return
 f.emit(kind,s,d);occ(p,.047)
# Irregular pockets with changing heights on the rising cut, small low tufts in the lee.
fernsets=[(1.72,1.44,.36),(2.93,1.28,.30),(3.16,1.49,.39),(5.66,-1.30,.27),
 (7.39,-1.38,.34),(10.35,1.40,.36),(11.6,1.29,.27),(12.17,1.50,.43),
 (14.77,1.39,.38),(15.17,1.25,.26),(18.5,1.47,.43),(18.96,1.28,.33),
 (22.42,-1.34,.27),(23.69,1.37,.41),(24.03,1.28,.33),(26.1,1.4,.39),
 (27.66,1.39,.31),(29.2,-1.39,.26),(30.26,-1.39,.29),(31.74,1.32,.34),
 (33.21,1.47,.38),(34.13,1.16,.29),(37.91,-1.31,.26),(41.31,1.36,.41),
 (42.49,1.15,.31),(43.48,1.49,.40),(46.7,1.29,.29),(49.83,-1.29,.30),
 (50.93,-1.41,.33),(52.31,1.38,.30),(54.75,1.47,.33),(55.51,1.38,.36),
 (56.81,-1.21,.27),(57.22,-1.17,.36),(58.35,.98,.29),(59.74,1.20,.24)]
for spec in fernsets:plant(*spec,'fern')
# Short, wind-combed grass tufts interrupt the ribbon rather than tracing it.
for s,d,r in fernsets+[(.69,-.93,.17),(6.67,.93,.15),(7.67,-.78,.19),(12.37,.79,.21),(13.21,.71,.16),
 (15.24,-1.27,.19),(17.05,.84,.16),(20.76,-.89,.18),(24.24,.78,.16),(25.74,.84,.15),(26.94,1.02,.23),
 (31.56,-.85,.21),(33.78,.78,.18),(35.44,1.17,.22),(37.15,1.36,.19),(40.26,-.89,.18),(45.32,-.84,.17),
 (46.37,1.14,.23),(49.21,-.98,.16),(52.94,.89,.20),(55.49,.97,.22),(56.11,-.88,.22),(57.15,-.73,.24),(58.55,1.10,.24),(59.29,-1.40,.22)]:
 for _ in range(R.randint(2,5)):
  plant(s+u(-.62,.58),d+u(-.28,.28),min(.27,r*u(.42,.97)),'grass')
# The shallow buried ends are glimpsed through two irregular seed heads;
# no steel is moved and no runner is planted at a real sleeper.
for spec in [(-.97,-.70,.16),(-.77,-.647,.21),(-.60,-.61,.18),(-.53,-.471,.104),
 (-.46,-.58,.14),(-.40,-.64,.156),(-.34,-.51,.129),(-.265,-.54,.136),(-.212,-.687,.157),
 (-1.16,.74,.177),(-1.03,.63,.12),(-.89,.70,.22),(-.48,.67,.21),(-.36,.52,.134),
 (-.271,.48,.129),(-.224,.63,.185),(-.13,.76,.14)]:
 ds,d,r=spec;plant(nose+ds,d,r,'nose')
# A few stems just outside the iron. Grow in the four small islands bounded
# by the physical centres of the two leading heads and the first bearers.
# The central 70 cm are clear. Crossing rail/spur surfaces is not allowed.
side=np.array([-terminal[1],terminal[0]])
def runner(ds,d,high,radius,fan):
 t=H2(terminal,0);n=H2(side,0);stems=Part(LEAF)
 origins=np.array([P[28]+terminal*(ds+u(-.013,.013))+side*(d+u(-radius,radius)) for i in range(fan)])
 h0=surface(origins);assert h0 is not None
 for i,(base,h) in enumerate(zip(origins,h0)):
  root=H2(base,h-.013)
  tone=pick(['818b39','868e44','a7a947','78913d','69813c','a0a54b'])
  a=u(-.65,.65);tall=high*u(.69,1.12)
  width=u(.006,.011);d1=unit(n*cos(a)+t*sin(a));lean=t*u(-.047,.055)+n*u(-.019,.019)
  mid=root+lean*.36+U*(tall*.74)
  tip=root+lean+U*tall
  normal=unit(U*.58-t*.93+n*.27)
  j=stems.pt(root,normal,shade(tone,.31),True)
  stems.pt(mid-d1*width,normal,shade(tone,.79))
  stems.pt(mid+U*.005-t*.004,normal,shade(tone,1.15))
  stems.pt(mid+d1*width,normal,shade(tone,.90))
  stems.pt(tip,normal,shade(mix_rgb(tone,'bcc96a',.37),1.11))
  stems.tri(j,j+1,j+2);stems.tri(j,j+2,j+3);stems.tri(j+1,j+4,j+2);stems.tri(j+2,j+4,j+3)
 xx=np.array(stems.pos)
 assert min(dist(xx,K[:17]).min(),dist(xx,P[:31]).min(),dist(xx,S).min())>.352
 stems.emit('runner',nose+ds,d)
for params in [(-.112,.58,.183,.016,10),(-.059,.55,.146,.012,8),(.068,.595,.175,.014,9),(.124,.611,.187,.019,10),
               (.061,-.396,.089,.006,7),(.144,-.394,.111,.005,7)]:runner(*params)
# Older broad leaves between the finely divided fronds. Lip and rib are
# shaped independently to avoid a row of symmetric Y-shaped tufts.
def rosette(s,d,scale):
 p,n,axis=section(s);base=p+n*d
 if avoid(base,.063) or mark(base)>.48 or dist(base,A1)[0]<.67+scale:return
 cnt=R.randint(5,8);f=Part(LEAF)
 bases=np.array([base+np.array([u(-.019,.019),u(-.019,.019)]) for i in range(cnt)])
 heights=surface(bases)
 if heights is None:return
 phase=u(0,tau)
 for i,(a,h) in enumerate(zip(bases,heights)):
  angle=phase+i*2.4+u(-.35,.35);vx=H2(axis*cos(angle)+n*sin(angle),0.)
  vz=H2(n*cos(angle)-axis*sin(angle),0.)
  yaw=u(-.46,.42);lateral=unit(vz+yaw*U)
  ink=pick(['376c39','488143','4d7a3d','557a37','508238','58803a','44733e','447047'])
  tip=pick(['8db15c','7fae58','93ac51','91b154','87993a']);albedo=u(.92,1.17)
  z=scale*u(.55,1.27);reach=scale*u(.57,1.27);w=scale*u(.112,.219)
  b=H2(a,h-.018)
  r=f.pt(b,unit(U-vx),shade(ink,.4),True)
  for j,(t,width,rise) in enumerate([(.24,.30,.55),(.53,1.,.84),(.81,.74,.93)]):
   center=b+vx*(reach*t)+U*z*rise+lateral*(yaw*w*t)
   normal=unit(U-vx*(1.39-1.59*t)-vz*yaw)
   color=mix_rgb(ink,tip,t*.61)
   k=f.pt(center-lateral*width*w+U*w*.093,unit(normal+lateral*.32),shade(color,.79*albedo))
   f.pt(center,normal,shade(color,1.17*albedo))
   f.pt(center+lateral*width*w+U*w*.17,unit(normal-lateral*.32),shade(color,.91*albedo))
   if j==0:f.tri(r,k,k+1);f.tri(r,k+1,k+2)
   else:f.quad(k-3,k,k+1,k-2);f.quad(k-2,k+1,k+2,k-1)
  end=f.pt(b+vx*reach+U*z*u(.69,.98)+lateral*w*yaw,unit(U+vx*.18),shade(tip,albedo))
  f.tri(k,end,k+1);f.tri(k+1,end,k+2)
 pts=np.array(f.pos)
 if dist(pts,K[:17]).min()<.72 or dist(pts,S).min()<.72:return
 f.emit('rosette',s,d);occ(base,.05)
for s,d,scale in [(1.5,1.38,.23),(2.8,1.51,.17),(4.8,-1.24,.19),(6.15,-1.44,.18),
 (8.7,-1.25,.17),(12.92,1.44,.29),(13.87,1.19,.19),(17.8,1.54,.22),(19.33,1.26,.25),
 (21.75,-1.36,.16),(23.39,1.35,.21),(25.92,1.42,.26),(27.06,1.37,.18),(28.59,-1.24,.16),
 (30.17,-1.32,.27),(31.4,1.5,.28),(33.04,1.29,.22),(35.02,1.32,.23),(38.34,-1.23,.16),
 (40.62,1.53,.20),(42.88,1.19,.27),(43.92,1.45,.19),(48.96,-1.08,.17),
 (50.17,-1.42,.26),(52.45,1.4,.18),(54.58,1.31,.21),(56.66,-1.22,.16),
 (56.89,-1.46,.28),(57.98,-1.09,.15)]:rosette(s,d,scale)
# Wind leaves consistently with smoothed lighting normals on either face.
for key,(v,n,col,ii) in list(B.groups.items()):
 v=np.asarray(v);n=np.asarray(n);f=np.array(ii).reshape(-1,3)
 normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 assert length(normals).min()>1.e-8
 swap=(normals*n[f].mean(1)).sum(1)<0;f[swap]=f[swap,::-1]
 B.groups[key][3]=f.reshape(-1).tolist()
out.mkdir(mode=0o700,exist_ok=True)
(out/'assets/village').mkdir(parents=True);(out/'scripts').mkdir()
fp=out/'assets/village/EntryWash.glb';B.export(fp)
# Independent disk validation and visual-clearance probes.
bundle=GLB(fp);assert set(bundle.meshes)=={STONE,LEAF}
counts={};allpos=[];alltri=[];allmin={};root_stats={}
for name in bundle.meshes:
 p=bundle.read(name).astype(float);i=bundle.read(name,'indices');n=bundle.read(name,'NORMAL')
 assert len(i)>0 and i.max()<len(p) and np.isfinite(p).all() and np.isfinite(n).all()
 assert abs(length(n)-1.).max()<.00005
 assert not ('col' in name.lower() or 'solid' in name.lower())
 f=p[i];areas=length(np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]))
 assert areas.min()>1.e-8
 counts[name]={'triangles':len(i),'vertices':len(p)}
 allpos.append(p);alltri.append(f)
 roots=p[[j for k,j,kind in anchors if k==name]]
 dr=roots[:,1]-visible.sample(xz(roots));dh=roots[:,1]-floor.sample(xz(roots))
 root_stats[name]={'points':len(roots),'rendered_rim_offset_m':rnd([dr.min(),dr.max()]),'physical_rim_offset_m':rnd([dh.min(),dh.max()])}
 assert max(dr.max(),dh.max())<-.001,'unseated!'
 # Dense path band: vertices and triangle centres, including the low embedded toes.
 v=np.vstack([p,f.mean(1)]);h=v[:,1]-visible.sample(xz(v))
 old=dist(v,K[:17]);new=dist(v,P[:33]);shop=dist(v,S);glade=dist(v,A1);dd=length(xz(v)-xz(door))
 axis=np.minimum.reduce([old,new,shop,glade])
 def top_at(width):
  a=h[axis<width]
  return round(float(max(a,default=0)),5)
 result={'min_xz_K_m':float(old.min()),'min_xz_axis_m':float(new.min()),'min_xz_siding_m':float(shop.min()),'min_xz_glade_m':float(glade.min()),'min_xz_door_m':float(dd.min()),
 'top_above_soil_m':float(h.max()),'top_in_0.35m_m':top_at(.35),'top_in_0.53m_m':top_at(.53),'top_in_0.68m_m':top_at(.68)}
 allmin[name]={k:round(z,5) for k,z in result.items()}
 print(name,root_stats[name],allmin[name])
 assert top_at(.35)<.023 and dd.min()>5.4
 assert (h.max()<.155 if name==STONE else h.max()<.64)
 assert top_at(.68)<.025 if name==STONE else top_at(.53)<.248
# Check on-foot routes and the sightline to the buried rail ends. Rays are
# tested against the re-opened asset, not a fitted terrain estimate.
v=np.vstack(allpos);faces=np.vstack(alltri)
def dense(q,step=.047):
 q=xz(q);v=[]
 for a,b in zip(q,q[1:]):
  v.extend(a+(b-a)*t for t in np.arange(0.,1.,1./max(1,int(math.ceil(length(b-a)/step)))))
 return np.array(v+[q[-1]])
def swept(q):
 p=dense(q);n=np.gradient(p,axis=0)[:,::-1]*[1,-1];n/=length(n)[:,None]
 points=np.vstack([p+d*n for d in [-.35,-.175,0,.175,.35]])
 y=floor.sample(points);old=visible.sample(points)
 layer=Skin(faces).sample(points,native=False)
 hh=layer-y
 return {'probes':len(points),'added_max_visible_height_m':max(0.,round(float(hh.max()),5)),
  'original_visual_vs_support_max_m':round(float(abs(old-y).max()),5),'center_length_xz_m':round(float(length(np.diff(p,axis=0)).sum()),2)}
walk={'F162_K0_K16':np.vstack([F[162],K[:17]]),'glade_a':A1,
      'shed':np.vstack([S[:-1],[-225.45,25.35,151.70]]),'native_steel':bed[28:33],'F153_170':F[153:171]}
walk_qa={k:swept(vv) for k,vv in walk.items()};print(walk_qa)
assert all(r['added_max_visible_height_m']<.023 for r in walk_qa.values())
steel=g.read(M).astype(float)
rail=[];nose_check=[]
for off in (0,24):
 start=steel[off+2:off+4].mean(0);end=steel[off+4:off+6].mean(0)
 samples=start+(end-start)*np.linspace(0.,1.,153)[:,None];t=samples[:,1]-visible.sample(xz(samples))
 above=samples[t>.001]
 rail.append(np.vstack([start,end]))
 mask=blocked(eyes[1],above,faces)
 nose_check.append({'visible_surface_samples':len(above),'hidden_by_added_foliage':int(mask.sum()),
 'visible_late_samples':int((~mask[len(mask)//2:]).sum()),'last_half_count':int(len(mask[len(mask)//2:]))})
print(nose_check)
# The sampled face remains fully clear from all three relevant upper stations.
doors=[int(blocked(e,doortarget,faces).sum()) for e in eyes]
print('door',doors)
assert not any(doors)
# No crossing into the running steel or sleepers. Exclude hardware well
# outside the patch. Expanded AABB filter, then exact triangle/triangle SAT.
def possible_contact(t1,t2,margin=.005):
 low=t2.min(1)-margin;high=t2.max(1)+margin
 final=[];screened=0
 for k,f in enumerate(t1):
  j=np.flatnonzero(((f.min(0)<=high)&(f.max(0)>=low)).all(1))
  if not len(j):continue
  b=t2[j];a=np.repeat(f[None],len(j),axis=0)
  ea=np.roll(a,1,axis=1)-a;eb=np.roll(b,1,axis=1)-b
  na=np.cross(ea[:,0],ea[:,1]);nb=np.cross(eb[:,0],eb[:,1])
  axes=np.stack([na,nb]+[np.cross(ea[:,x],eb[:,y]) for x in range(3) for y in range(3)]+[np.cross(na,ea[:,x]) for x in range(3)]+[np.cross(nb,eb[:,x]) for x in range(3)],1)
  axes/=np.maximum(length(axes),1e-12)[:,:,None]
  A=axes@a.transpose(0,2,1);B=axes@b.transpose(0,2,1)
  apart=((A.max(2)+margin<B.min(2))|(B.max(2)+margin<A.min(2))).any(1);screened+=len(j)
  final.extend([(k,int(y)) for y in j[~apart]])
 return screened,final
contact={}
for key in (M,T):
 t=local(soup(key))
 t=t[(t[:,:,0].max(1)>-222)&(t[:,:,2].max(1)>146.2)&(t[:,:,1].min(1)<26.2)&(t[:,:,1].max(1)>25.1)]
 target=faces[(faces[:,:,0].min(1)<-216.)&(faces[:,:,2].max(1)>145.8)]
 screened,hit=possible_contact(t,target)
 print('intersections',key,len(t),len(target),screened,len(hit))
 if hit:print('hit',np.round(target[hit[0][1]],3),np.round(t[hit[0][0]],3))
 contact[key]={'source_triangles':len(t),'patch_triangles':len(target),'candidate_pairs':screened,'contacts_within_5mm':len(hit)}
 assert not hit
# Fail closed on an unfamiliar GrassTerrain. Godot may reorder triangles while
# importing. Identify each V by its paired low edge, not by raw index offsets.
# A fresh private display mesh means the source resource is never edited.
mount='''extends RefCounted
## H: a removable visual overlay only. Mount AFTER anime_landmarks.dress.
## With --no-entry-wash, no instance or render-mesh change is made.
## --keep-entry-v preserves the original angular V-tufts for comparison.
const PART = preload("res://assets/village/EntryWash.glb")
const PAINT = preload("res://lighting/rill_earth.gdshader")
const OLD_ROOTS = [
%ROOTS%
]

static func _trim(v:MeshInstance3D) -> int:
    if v==null or v.mesh==null or v.mesh.get_surface_count()!=1:
        return 0
    var arr:Array=v.mesh.surface_get_arrays(0)
    var p:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
    var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
    if idx.size()==0 or idx.size()%3!=0:
        return 0
    var keep:=PackedInt32Array()
    keep.resize(idx.size())
    var count:=PackedInt32Array()
    count.resize(OLD_ROOTS.size())
    var n:=0
    for j in range(0,idx.size(),3):
        var a:=p[idx[j]]
        var b:=p[idx[j+1]]
        var c:=p[idx[j+2]]
        var drop:=false
        if a.x> -254. and a.x< -207. and a.z>117. and a.z<151. and a.y>12.:
            # Cyclic reorder, preserving both windings.
            if a.y>b.y and a.y>c.y:
                var x:=a
                a=b
                b=c
                c=x
            elif b.y>a.y and b.y>c.y:
                var y:=b
                b=a
                a=c
                c=y
            var h:=c.y-a.y
            var w:=a.distance_squared_to(b)
            if absf(a.y-b.y)<.006 and h>.094 and h<.365 and w>.0034 and w<.023:
                var q:=(a+b)*.5
                var lean:=Vector2(q.x-c.x,q.z-c.z).length_squared()
                if lean>.00073 and lean<.031:
                    for i in OLD_ROOTS.size():
                        var r:Vector3=OLD_ROOTS[i]
                        if q.distance_squared_to(r)<.000196:
                            drop=true
                            count[i]+=1
                            break
        if drop:
            continue
        keep[n]=idx[j]
        keep[n+1]=idx[j+1]
        keep[n+2]=idx[j+2]
        n+=3
    if n==0 or idx.size()-n!=OLD_ROOTS.size()*18:
        return 0
    for hits in count:
        if hits!=6:
            return 0
    keep.resize(n)
    arr[Mesh.ARRAY_INDEX]=keep
    var display:=ArrayMesh.new()
    display.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
    display.surface_set_material(0,v.mesh.surface_get_material(0))
    v.mesh=display
    return OLD_ROOTS.size()

static func mount(cove:Node3D) -> void:
    var args:=OS.get_cmdline_user_args()
    if "--no-entry-wash" in args or cove.has_node("EntryWash"):
        return
    var patch:=PART.instantiate() as Node3D
    patch.name="EntryWash"
    for item in patch.find_children("*","MeshInstance3D",true,false):
        var m:=item as MeshInstance3D
        var mat:=ShaderMaterial.new()
        mat.shader=PAINT
        mat.set_shader_parameter("surface_type",1 if m.name=="EntryShale" else 2)
        m.material_override=mat
        m.lod_bias=16.
        m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        m.add_to_group("NorthPaint")
    var trimmed:=0
    if "--keep-entry-v" not in args:
        trimmed=_trim(cove.find_child("GrassTerrain",true,false) as MeshInstance3D)
    cove.add_child(patch)
    print("ENTRY_WASH K0..K14 private visual tuft swap=",trimmed,"/120; collision unchanged")
'''
mount=mount.replace('%ROOTS%','\n'.join('    Vector3(%.4f,%.4f,%.4f),'%tuple(c) for c in V))
gd=out/'scripts/entry_wash.gd'
gd.write_text(mount,encoding='utf8')
# Reproduce the trimmed roots on both H coordinates and a conservative
# 16-bit AABB grid with rotated indexing. No old wall or bank enters the set.
def trim_probe(t):
 p=t[np.arange(len(t))[:,None],np.argsort(t[:,:,1],axis=1)]
 a,b,c=p.transpose(1,0,2);mid=(a+b)/2
 sel=(abs(a[:,1]-b[:,1])<.006)&(c[:,1]-a[:,1]>.094)&(c[:,1]-a[:,1]<.365)
 sel&=(length(a-b)**2>.0034)&(length(a-b)**2<.023)&(length(xz(mid-c))**2>.00073)&(length(xz(mid-c))**2<.031)
 roots=length(mid[sel,None]-V.round(4)[None,:])**2<.000196
 assert np.all(roots.sum(0)==6)
 return int(roots.sum())
gt=soup(G);a=gt.min((0,1));b=gt.max((0,1));quant=np.rint((gt-a)/(b-a)*65535.)*(b-a)/65535.+a
trim={'source_faces':trim_probe(gt),'approx_grid_faces':trim_probe(quant[:,[2,0,1]]),'original_tufts':len(V)}
assert all(3<n['hidden_by_added_foliage']<60 and n['last_half_count']==n['visible_late_samples'] for n in nose_check)
assert all(sha(p)==h for p,h in before.items())
report={'origin':{p.name:h for p,h in before.items()},'sha256':{p.name:sha(p) for p in (fp,gd)},
 'bytes':fp.stat().st_size,'asset_counts':counts,'groups':dict(numbers),'grounded':root_stats,'visible_clearance':allmin,'walk_envelopes':walk_qa,
 'visibility_ray_checks':{'K13_steel_top':nose_check,'K12_K13_K14_door':{'per_station':len(doortarget),'blocked_by_candidate':doors}},
 'rail_hardware_SAT':contact,'optional_legacy_swap':trim,'extent_xyz_m':rnd([v.min(0),v.max(0)]),
 'K0_to_K14_XZ_m':round(float(nose),4),'dropped_low_sill_components':rejected['door_low_sill_line'],
 'limits':'Static geometry readback only. No engine import, controller, shadow or camera render claims. Probes bound only the added non-colliding layer. No adaptation of protected assets; placement authored for this H mesh, not surveyed episode geography.'}
(out/'entry_wash_qa.json').write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf8')
print('FINAL',fp,report['sha256'],dict(numbers),trim,report['extent_xyz_m'])
