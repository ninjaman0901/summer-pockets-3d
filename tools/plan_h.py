#!/usr/bin/env python3
"""平面图：鸟白岛 · H 版。只读源项目；所有中间件写入输出目录。
依赖：Python 3 + numpy, Pillow, opencv, contourpy, Noto Sans/Serif CJK, g++.
python3 -B plan_h.py /path/to/Summer-Pockets-3D-P1-HiddenPass-Preview [输出目录]
"""
import sys,os,math,re,subprocess,functools,json,hashlib
from pathlib import Path
sys.dont_write_bytecode = True
P=Path(sys.argv[1] if len(sys.argv)>1 else '~/Downloads/Summer-Pockets-3D-P1-HiddenPass-Preview').expanduser().resolve()
A=P/'assets/village'
W=Path(sys.argv[2] if len(sys.argv)>2 else Path(__file__).parent).resolve()
assert P not in W.parents and P!=W,'Do not write into the game.'
W.mkdir(exist_ok=True,parents=True)
os.environ.update(TMPDIR=str(W),XDG_CACHE_HOME=str(W/'cache'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',OPENCV_OPENCL_RUNTIME='disabled')
import numpy as np,cv2,contourpy
from PIL import Image,ImageDraw,ImageFont,ImageColor,ImageFilter
cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
sys.path.insert(0,str(P/'tools'))
from ground_sampler import GLB
lib=W/'field_map.so'
src=P/'tools/seawall_surface.cc'
if not lib.exists() or lib.stat().st_mtime<src.stat().st_mtime:
 subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',str(src),'-o',str(lib)],check=True)
os.environ['SEAWALL_FIELD_MODULE']=str(lib)
import seawall_surface as surf
def read(name):return json.loads((P/name).read_text())
@functools.cache
def J(name):return read('assets/village/'+name+'.json')
def color(a):return ImageColor.getrgb(a) if isinstance(a,str) else tuple(a)
def blend(a,b,q=.5):return tuple(round(x*(1-q)+y*q) for x,y in zip(color(a),color(b)))
def local(q):return surf.local(np.array(q))
def xz(v):return np.asarray(v)[...,[0,-1]]
def line(d,qa,c,w=1):
 d.line([tuple(p) for p in qa],fill=c,width=w,joint='curve')
def circle(d,x,y,r,c,bc=None,bw=1):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=bc,width=bw)
@functools.cache
def face(sz,f):
 names={'r':'SansCJK-Regular','m':'SansCJK-Medium','b':'SansCJK-Bold','s':'SerifCJK-Bold','h':'SerifCJK-Black','t':'SerifCJK-Medium'}
 if f=='n':
  fn='/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'
  if Path(fn).exists():return ImageFont.truetype(fn,sz)
  f='b'
 return ImageFont.truetype('/usr/share/fonts/noto-cjk/Noto'+names[f]+'.ttc',sz,index=2)
def text(d,x,y,st,sz,c,f='r',a='lm',sw=0,sc='#fffdf1'):
 ft=face(sz,f);d.text((x,y),st,font=ft,fill=c,anchor=a,stroke_width=sw,stroke_fill=sc)
def box(d,xy,c,oc=None,wd=1):d.rectangle(xy,fill=c,outline=oc,width=wd)
PAPER='#F8F6ED';INK='#163739';MUTE='#536866';HAIR='#BEC9BD';RUST='#B35433'
DISTRICT=['#214E67','#A94E34','#176651','#63476A']
NAMES=['西坡民居','东坡民居','泳池下方民居','对岸三户']
TR=J('terrain_contract');GS=J('school_grade');LL=J('lower_lane');SS=J('school_shell')
WEAR=read('tests/home_wear.json')
MASK=read('tools/home_approaches_xz.json')
SEA=read('tests/seahouse_doors.json')
SEAMARK=read('tools/seahouse_doors_xz.json')
LOG=(P/'proof/hidden/logs/tour.log').read_text()
LOGS=(P/'proof/hidden/logs/opposite.log').read_text()
assert 'doors=46' in LOG and 'air_ticks=0' in LOG and 'visits=3' in LOGS and 'air=0' in LOGS
assert len([k for k in MASK if k.startswith('Sc')])==27
T_LENGTH=float(re.search(r'HOME_TOUR .*?length=([\d.]+)',LOG)[1])
S_LENGTH=float(re.search(r'SEAHOUSE_DOORS .*?length=([\d.]+)',LOGS)[1])
# Use the recorded "arrived" coordinates if the player stopped short of a test target.
def arrival(k):
 if k.startswith('Hm'):m=re.search(fr'PASS {k} goal=.*? actual=\(([^)]+)\)',LOGS)
 else:m=re.search(fr'PASS {k} visited=.+?arrived=\(([^)]+)\)',LOG)
 assert m,k
 return np.array(list(map(float,m[1].split(','))))
HOMES={}
for i,item in enumerate(GS['homes']):
 k='Sc%02d'%i;HOMES[k]=(np.array(item['pad'][:2]),int(i>=21),item['storeys'],arrival(k))
for i,item in enumerate(LL['plot_details']):
 k='Lo%02d'%i;HOMES[k]=(-np.array(item['pad'][:2])+[-297,-146],2,item['storeys'],arrival(k))
for i in range(64,67):
 k='Hm%02d'%i;HOMES[k]=(xz(J('hamlets')[i]['p']),3,None,arrival(k))
assert len(HOMES)==49
class Sheet:
 def __init__(self,origin,size,scale):
  self.o=np.array(origin);self.k=scale;self.w,self.h=size
 def trans(self,q):
  return (xz(q)-self.o)*self.k
 def pos(self,x,z):return tuple(self.trans((x,z)).round().astype(int))
 def arr(self,p):return np.rint(self.trans(p)).astype('int32')
 def ground(self):
  # Sample collision surfaces and the actual wet extent of both modeled ponds, at 12.5 cm.
  raw=['ground','SchoolBanks','CampusEntryGround']
  stamp=';'.join(str((A/(n+'.glb')).stat().st_mtime_ns) for n in raw)
  cache=W/('base_'+hashlib.md5((str(self.o)+str((self.w,self.h,self.k))+stamp).encode()).hexdigest()[:8]+'.npz')
  if not cache.exists():
   f=surf.Field(A,' '.join(raw));pond=surf.Field(A,'');g=GLB(A/'ground.glb')
   for name in g.meshes:
    if name.startswith('Pond'):pond.add(name,g.read(name)[g.read(name,'indices')])
   step=1/8
   x=self.o[0]+np.arange(math.ceil(self.w/self.k/step)+1)*step;z=self.o[1]+np.arange(math.ceil(self.h/self.k/step)+1)*step
   q=np.stack(np.meshgrid(x,z),-1);h=f(q).astype('f'); p=pond(q).astype('f')
   np.savez_compressed(cache,h=h,p=p)
   del f,pond,g,q
  D=np.load(cache);h,p=D['h'],D['p']
  water=np.maximum(0,p)>h
  # Shoreline on the very edge of the collision grid: the exterior sentinel is not a real depth.
  h=np.where(h<-2,-2,h).astype('f')
  hh=cv2.GaussianBlur(np.maximum(0,h),(0,0),1.4)
  gz,gx=np.gradient(hh,.125)
  relief=(.235*gz+.182*gx)/np.sqrt(1.0+gx**2+gz**2)
  relief+=.043*(hh-cv2.GaussianBlur(hh,(0,0),12))
  # Soft coastal ground, saturated sea; high surfaces are cooler and slightly darker.
  levels=[0,3,6,10,15,20,26,34]
  hues=np.array([color(v) for v in ['#F3E8C8','#EFE9CE','#DEDFBD','#CDD6AC','#B7CAA1','#A1BE98','#87AE8D','#78A584']])
  pix=np.empty(h.shape+(3,),np.uint8)
  for i in range(3):pix[:,:,i]=np.clip(np.interp(hh,levels,hues[:,i])*(1+np.clip(relief,-.245,.18)),0,255).astype('uint8')
  co=cv2.distanceTransform(water.astype('uint8'),cv2.DIST_L2,5)
  for i,(lo,hi) in enumerate(zip(color('#AFD9CE'),color('#69AAB5'))):
   pix[...,i]=np.where(water,lo+(hi-lo)*(1.0-np.exp(-co/59)),pix[...,i])
  pix[water&(co<1.7)]=color('#F7F7DD')
  # Uniform 2 m intervals in projected XZ. Only major contours are emphasized.
  def full(c):return cv2.resize(c,((c.shape[1]-1)*self.k//8+1,(c.shape[0]-1)*self.k//8+1),interpolation=cv2.INTER_CUBIC)[:self.h,:self.w].copy()
  pix=full(pix)
  noise=np.random.default_rng(882).normal(0,1.35,(self.h,self.w)).astype('int16')
  for i in range(3):pix[...,i]=np.clip(pix[...,i]+noise,0,255).astype('uint8')
  del noise
  cg=contourpy.contour_generator(z=np.ma.masked_where(water,hh))
  for major in [0,1]:
   lines=[]
   for value in range(2,36,2):
    if (value%10==0)!=major:continue
    for l in cg.lines(value):
     if len(l)<4:continue
     pts=np.rint(l*(self.k/8.)*8.).astype('int32')
     lines.append(pts)
   if not lines:continue
   cover=np.zeros((self.h,self.w),np.uint8)
   cv2.polylines(cover,lines,False,255,2 if major else 1,cv2.LINE_AA,shift=3)
   self.fill(pix,cover,'#496F57',.52 if major else .35)
  # Fine graticule ticks never imply a surveyed parcel grid.
  self.im=Image.fromarray(pix)
 def fill(self,pix,mask,c,amt=1.):
  weight=mask.astype('f')*(amt/255)
  for i,v in enumerate(color(c)):pix[...,i]=np.rint(pix[...,i]*(1-weight)+v*weight).astype('uint8')
 def campus(self):
  # Campus paving and the swimming basin are projected from their indexed triangles.
  g=GLB(A/'B03_School.glb');p=np.asarray(self.im).copy()
  for name,c,outer in [('B03Paving','#E6DFC8','#9B967D'),('PoolWater','#56AEC0','#31869B')]:
   tri=local(g.read(name)[g.read(name,'indices')])
   m=np.zeros(p.shape[:2],np.uint8)
   for t in self.arr(tri):cv2.fillConvexPoly(m,t,255)
   self.fill(p,cv2.dilate(m,np.ones((5,5),np.uint8)),outer,.95)
   self.fill(p,m,c,1)
  self.im=Image.fromarray(p);d=ImageDraw.Draw(self.im)
  # Existing fence triangles are vertical: show the projected boundary.
  q=local(g.read('PoolFence-colonly')[g.read('PoolFence-colonly','indices')])
  for t in q:
   line(d,self.arr(t),'#7E8272',3)
  # Pool wall with the actual turns at the northern corner.
  wall=J('campus_pool_wall')['chain'];line(d,self.arr(-np.array(wall)+[-297,-146]),'#726B5D',7)
  self.schoolmesh=g
 def roads(self,small=False):
  # Paths are drawn as symbols; widths are not measurements of the playable corridor.
  if small:
   public=[(TR['trails']['BeachRoad'],1.75)]
  else:
   public=[(TR['ring_centerline_xyz'],1.97),(TR['trails']['JettyLane'],1.72),(TR['trails']['BeachRoad'],1.72),(TR['trails']['CapeRoad'],1.72),(GS['climb'],1.68)]
   public+=[(a['points'],1.3 if a['i'] in (0,5,7) else 1.15) for a in J('school_alleys')]
   public+=[(local(q),1.35) for q in LL['paths'][:4]]
  p=np.asarray(self.im).copy()
  def shape(ways,add=0):
   mask=np.zeros(p.shape[:2],np.uint8)
   for q,wd in ways:
    a=self.arr(q)
    cv2.polylines(mask,[a],False,255,max(1,round(wd*self.k)+add),cv2.LINE_AA)
   return mask
  primary=shape(public)
  self.fill(p,shape(public,5),'#636F64',.94)
  self.fill(p,primary,'#FFFDF5')
  if small:
   # Analytic center of shader strokes. The three road mouths use different radii and offsets.
   approach=[]
   for k,kd in SEAMARK.items():
    t=np.linspace(0,1,80);x=kd['door']+kd['offset']*(1-t*t*(3-2*t))+kd['bend']*np.sin(np.pi*t)**2;z=kd['edge']+t*(-199.215-kd['edge'])
    approach.append((np.stack((x,z),1),.63))
   wear=shape(approach)
  else:
   matrix=np.fromfile(P/'lighting/home_approaches.dat',np.uint8).reshape(528,928)
   wear=np.zeros(p.shape[:2],np.uint8);x,z=self.pos(-330,-274)
   data=cv2.resize(matrix,(116*self.k,66*self.k),interpolation=cv2.INTER_LINEAR);wear[z:z+data.shape[0],x:x+data.shape[1]]=data
   # Existing Lo access paths and the last few stoop treads are not treated as new worn soil.
   fronts=[(WEAR[k],.34) for k,(a,j,b,actual) in HOMES.items() if j!=3]
   self.fill(p,shape(fronts,3),'#6F593C',.95);self.fill(p,shape(fronts),'#FFDB96')
  wear=np.clip((wear.astype('int16')-60)*2,0,255).astype('uint8')
  self.fill(p,wear,'#BD661F',.97)
  self.im=Image.fromarray(p)
 def structures(self,small=False):
  # Individual roofs are rasterized from mesh vertices by CPU height sorting, no GL/Godot needed.
  groups=[]
  if small:
   for i in range(64,67):
    site=J('hamlets')[i];g=GLB(A/('H_'+site['id']+'.glb'));assert site['yaw']==180
    for m in ['Eave','Kawara']:
     v=g.read(m)[g.read(m,'indices')]*[-1,1,-1]+site['p']
     groups.append((v,3))
  else:
   for obj,mesh,idx in [('LowerPoolLane','HamRoof',2),('SchoolApproach','HamRidges',0)]:
    g=GLB(A/(obj+'.glb'));v=g.read(mesh)[g.read(mesh,'indices')]
    if idx==2:groups.append((local(v),2))
    else:
     east=v[:,:,0].mean(1)>-255
     groups+=[(v[~east],0),(v[east],1)]
   g=self.schoolmesh
   for m in ('B03Steel','B03Plaster','RoofWalk-colonly','B03Tiles'):
    v=g.read(m)[g.read(m,'indices')];v=v[v[:,:,1].min(1)>2.35]
    if m in ('B03Steel','B03Plaster','B03Wood'):
     v=v[(v[:,:,1].min(1)>2.35)&(v[:,:,1].min(1)<3.25)&(abs(np.linalg.det(v[:,1:,::2]-v[:,:1,::2]))>.72)]
    groups.append((local(v),4))
  p=np.asarray(self.im).copy()
  # Painter ordering of individual tiled roof facets. Elements smaller than 0.25 px² are culled.
  z=np.zeros((self.h,self.w),np.uint8)
  for tri,gid in groups:
   pts=self.trans(tri)
   u,v=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
   norms=np.cross(u,v)
   areas=np.abs(norms[:,1])
   mask=areas>0.5/(self.k*self.k)
   normals=norms[mask];normals*=np.sign(normals[:,1:2]);normals/=np.linalg.norm(normals,axis=1)[:,None]
   sunlight=np.clip(-.37*normals[:,0]-.39*normals[:,2]+.81*normals[:,1],.02,1.01)
   k=np.argsort(tri[mask,:,1].mean(1))
   zz=tri[mask,:,1].mean(1)
   screen=np.round(pts[mask]*8).astype('int32')
   # Show pitched roofs (northwest sun), using the actual row seams to break up the facets.
   value=np.rint(1+sunlight*182).astype('uint8')
   for j in k:cv2.fillConvexPoly(z,screen[j],int(value[j]),lineType=cv2.LINE_8,shift=3)
  silhouette=(z>0).astype('uint8')*255
  if small:
   idx=np.full_like(z,3)
  else:
   idx=np.zeros_like(z);idx[:,self.pos(-255,-222)[0]:]=1;idx[self.pos(-255,-214)[1]:,:]=2;idx[self.pos(-255,-175.5)[1]:,:]=4
  sh=cv2.GaussianBlur(cv2.warpAffine(silhouette,np.array([[1,0,11],[0,1,15]],np.float32),(self.w,self.h)),(0,0),5.5)
  self.fill(p,sh,'#183634',.28)
  border=cv2.dilate(silhouette,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
  self.fill(p,border,'#374844')
  palette=np.array([color(c) for c in DISTRICT+['#636969']],np.float32)
  act=(z>0);tones=palette[idx[act]]
  factor=z[act].astype('f')/182
  p[act]=np.clip(tones*(.59+.51*factor[:,None])+np.maximum(0,factor[:,None]-.68)*84,0,255).astype('uint8')
  self.im=Image.fromarray(p)
  self.silhouette=silhouette
 def doors(self,small=False):
  d=ImageDraw.Draw(self.im)
  for k,(center,g,floor,arrival_point) in HOMES.items():
   if (g==3)!=small:continue
   x,y=self.pos(*center)
   assert self.silhouette[y,x]>0,k
   text(d,x,y-1,k,24 if not small else 25,'#FFFFFB','n','mm',2,blend(DISTRICT[g],'#102127',.42))
   x,y=self.pos(*xz(arrival_point));circle(d,x,y,9,'#FEFCED','#503B20',2);circle(d,x,y,4,'#C86B1B')
 def build(self,small=False):
  self.ground()
  if not small:self.campus()
  self.roads(small);self.structures(small);self.doors(small)
def compass(d,x,y):
 c='#193D42';text(d,x,y-92,'北',32,c,'b','mm',2,PAPER)
 d.polygon([(x,y-55),(x-27,y+34),(x,y+17)],fill=c)
 d.polygon([(x,y-55),(x+27,y+34),(x,y+17)],fill='#FBF9ED',outline=c,width=3)
def scale(d,x,y,step,k,c=INK):
 w=step*k
 for j in range(2):
  box(d,(x+w*j,y,x+w*(j+1),y+12),c if not j else PAPER,c,2)
 for j in range(3):
  line(d,[(x+w*j,y-4),(x+w*j,y+18)],c,3)
  text(d,x+w*j,y+39,str(step*j)+(' m' if j==2 else ''),23,c,'m','mm',1,PAPER)
def label(d,xy,txt,col=INK,size=30,sw=5):
 text(d,*xy,txt,size,col,'b','mm',sw,'#F7F5E9')
def tag(d,x,y,group):
 c=DISTRICT[group];s=NAMES[group]
 text(d,x,y,s,43,c,'s','mm',6,'#FBFAED')
 tw=int(face(43,'s').getlength(s))
 line(d,[(x-tw//2-50,y+2),(x-tw//2-18,y+2)],c,4)
 line(d,[(x+tw//2+18,y+2),(x+tw//2+50,y+2)],c,4)
def leader(d,points,txt,alignment='lm',col=INK,size=29):
 line(d,points,'#FFFBED',7);line(d,points,col,3)
 x,y=points[0];circle(d,x,y,7,col,'#FFFBED',2)
 x,y=points[-1]
 text(d,x+(12 if alignment=='lm' else -12),y-2,txt,size,col,'b',alignment,4,'#F8F5E8')
def main_labels(main):
 d=ImageDraw.Draw(main.im);s=main.pos
 # Area titles occupy empty terrain, never the house labels, mouths, or road crossings.
 tag(d,*s(-296,-268),0)
 leader(d,[s(-226.4,-272.1),s(-222,-272.1),s(-217.15,-272.1)],'','lm',DISTRICT[1])
 text(d,*s(-216.0,-272.15),NAMES[1],43,DISTRICT[1],'s','lm',6,'#FBFAED')
 text(d,*s(-226.0,-173.3),NAMES[2],43,DISTRICT[2],'s','lm',6,'#FBFAED')
 leader(d,[s(-233.7,-179.9),s(-230,-173.3),s(-227.4,-173.3)],'','lm',DISTRICT[2])
 # Visible ponds are clipped where the ground overtops the mesh.
 label(d,s(-330.5,-247.5),'池塘','#235D67',29,3)
 label(d,s(-208,-133.8),'蓄水池','#235D67',30,3)
 label(d,s(-322,-214.8),'内环步道',INK,31)
 label(d,s(-252.4,-261.4),'堤岸小径',INK,26)
 label(d,s(-212.5,-212.0),'沿海步道  →',INK,31)
 label(d,s(-316,-189.4),'上学坡道',INK,29)
 # Only one trail is drawn to the gate. Label the real foot of the grade as a point.
 leader(d,[s(*xz(GS['climb'][0])),s(-343.7,-185.7),s(-341.7,-185.7)],'坡脚  4.1 m','lm',INK,26)
 leader(d,[s(*xz(local(SS['gate']))),s(-291.75,-169.8),s(-294.0,-169.8)],'校门  26.4 m','rm',INK,29)
 # Education buildings and pool are labeled over their own silhouettes.
 text(d,*s(-308,-154.75),'山 腰 学 校',47,INK,'s','mm')
 text(d,*s(-320.0,-137.9),'木造校舍',34,'#FFFEF4','b','mm',3,'#485554')
 text(d,*s(-267.4,-137.4),'体育馆',30,'#FFFEF4','b','mm',3,'#485554')
 text(d,*s(-267.4,-164.1),'泳  池',33,'#FFFDF4','b','mm',2,'#307A89')
 # Map orientation is native Godot -Z / north, not camera facing.
 compass(d,*s(-346.7,-271.7));scale(d,*s(-346.7,-264.7),10,main.k)
 # Short spot annotation anchors the southern direction of the reference route.
 leader(d,[s(*xz(SEA['school'][0])),s(-286.65,-179.7),s(-289.8,-179.7)],'实走起点','rm',INK,28)
def inset_labels(inset):
 d=ImageDraw.Draw(inset.im)
 text(d,340,56,'沿海步道',23,INK,'b','mm',2,PAPER)
 text(d,645,360,'北 ↑',24,INK,'m','rm')
 scale(d,42,338,5,20)
def sidebar(d,x,top,width):
 r=x+width
 def rule(y):line(d,[(x,y),(r,y)],HAIR,2)
 def heading(y,st):
  text(d,x,y,st,43,INK,'s')
  line(d,[(x,y+51),(r,y+51)],INK,3)
 heading(286,'主图住宅分区')
 text(d,r,287,'共 46 户',29,MUTE,'m','rm')
 for j,(prefix,y) in enumerate([('Sc00–Sc20',417),('Sc21–Sc31',590),('Lo00–Lo13',763)]):
  arr=[e for k,e in HOMES.items() if e[1]==j];h=[e[3][1] for e in arr];u=sum(e[2]==1 for e in arr)
  c=DISTRICT[j]
  # Two faces of a simple pitched roof correspond to the projected, color-coded masses.
  box(d,(x,y-27,x+75,y+27),blend(c,'#041E1B',.14))
  box(d,(x+2,y-25,x+73,y-1),blend(c,'#FFFFFF',.17))
  line(d,[(x-2,y),(x+77,y)],blend(c,'#101B19',.25),3)
  text(d,x+101,y,NAMES[j],34,c,'b')
  text(d,r,y,f'{len(arr)} 户',34,c,'b','rm')
  text(d,x,y+70,prefix,27,INK,'m')
  text(d,r,y+70,f'一层 {u} 户   /   二层 {len(arr)-u} 户',27,MUTE,'r','rm')
  if j!=2:rule(y+113)
 heading(951,'步道与地形')
 for j,st in enumerate(['公共步道和巷道','宅前磨痕及巷口衔接处','宅前支路与台阶','实走到达的门前位置','等高线，每 2 米一条']):
  y=1074+j*79;cx=x+50
  if j==0:
   line(d,[(x,y),(x+100,y)],'#5D675D',23);line(d,[(x,y),(x+100,y)],'#FFFFFE',17)
  elif j==1:line(d,[(x,y),(x+100,y)],'#BD661F',13)
  elif j==2:
   line(d,[(x,y),(x+100,y)],'#705837',10);line(d,[(x,y),(x+100,y)],'#FFDB96',6)
  elif j==3:
   circle(d,cx,y,13,'#FEFCED','#503B20',3);circle(d,cx,y,6,'#C86B1B')
  else:
   qa=[(x+u,y+7*math.sin(u*.066)) for u in range(101)];line(d,qa,'#709370',3)
  text(d,x+136,y,st,29,INK,'m')
 heading(1521,'从坡脚到校门')
 # Plot the true design-grade control polyline, plus the final approach to the school gate.
 q=np.vstack([np.array(GS['climb']),local(SS['gate'])]);d3=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 text(d,x,1628,f'沿坡约 {d3[-1]:.0f} 米，高差 {q[-1,1]-q[0,1]:.1f} 米。',30,INK,'m')
 u=x+24;v=r-24;bottom=1918;qt=list(zip(u+(v-u)*d3/d3[-1],bottom-q[:,1]*7.25))
 d.polygon([(u,bottom)]+qt+[(v,bottom)],fill='#D1DFC9')
 for ht in [10,20]:
  y=bottom-ht*7.25
  line(d,[(u,y),(v,y)],'#B3C3B4',2)
  text(d,u+3,y-16,f'{ht} m',20,MUTE,'m')
 line(d,qt,'#236B5C',6);line(d,[(u,bottom),(v,bottom)],'#82958B',2)
 for j,(name,align) in enumerate([('坡脚','lm'),('校门','rm')]):
  xx,yy=qt[0 if j==0 else -1];circle(d,xx,yy,9,INK,PAPER,2)
  text(d,xx,1962,f'{name}  {q[0 if j==0 else -1,1]:.1f} m',26,INK,'b',align)
 heading(2080,'对岸三户')
 text(d,r,2082,'另图  /  Hm64–Hm66',26,DISTRICT[3],'m','rm')
 text(d,x,2653,'顺着主图右侧的沿海步道往东走。',28,INK,'m')
 text(d,x,2713,f'从泳池旁单独走访三户，往返约 {S_LENGTH:.0f} 米。',28,INK,'m')
 text(d,x,2773,'小图比例尺独立，三户不计入主图 46 户。',25,MUTE)
def compose(main,inset):
 main_labels(main);inset_labels(inset)
 im=Image.new('RGB',(3520,2960),PAPER);d=ImageDraw.Draw(im);left=84;top=238;right=3436; sx=2756;end=2830
 line(d,[(left,64),(right,64)],INK,4)
 text(d,left,145,'鸟白岛',73,INK,'h')
 line(d,[(left+263,107),(left+263,185)],'#8B9A8A',3)
 text(d,left+308,145,'山腰学校与坡下民居',62,INK,'s')
 text(d,right,129,'H  /  住宅与步行路网平面图',35,INK,'m','rm')
 text(d,right,184,'按试玩版地形与屋檐投影绘制',26,MUTE,'r','rm')
 im.paste(main.im,(left,top));box(d,(left,top,left+2591,top+2591),None,'#758E80',2)
 line(d,[(2713,top),(2713,end)],HAIR,2)
 sidebar(d,sx,top,680)
 im.paste(inset.im,(sx,2179));box(d,(sx,2179,sx+679,2179+399),None,'#A3AF9D',2)
 line(d,[(left,2861),(right,2861)],INK,3)
 text(d,left,2904,f'主图实走  ｜  从泳池旁走到 46 户门前，再回到起点，全程约 {T_LENGTH:,.0f} 米。',28,INK,'m')
 text(d,right,2904,'只验证到门前，未验证入室。分区和配色用于读图，路网不代表原作布局。',26,MUTE,'r','rm')
 im.save(W/'鸟白岛-H版住宅与步行路网.png',dpi=(300,300),compress_level=6)
 im.resize((1584,1332),Image.Resampling.LANCZOS).save(W/'preview.png')
if __name__=='__main__':
 main=Sheet((-354,-284),(2592,2592),16);main.build()
 inset=Sheet((-152,-209.2),(680,400),20);inset.build(True)
 compose(main,inset)
