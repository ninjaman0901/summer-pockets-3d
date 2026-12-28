"""Substrate-bound wind hollows. No rows or terrain ribbons; no new level surfaces."""
from orchard_mesh import *
# Breaks in the local exposure, mostly west, and the tips of the north-east cove.
# Neither continuation of the walking axes nor another ring.
CROPS=[(-398.4,150.2,.71,4),(-407.61,155.23,.80,5),(-410.40,161.58,.96,5),
 (-415.12,169.78,1.21,8),(-410.4,175.21,.57,4),(-407.7,188.4,.91,6),
 (-403.03,198.05,.69,4),(-401.96,206.55,.72,4),
 (-360.25,204.42,.81,5),(-351.12,191.79,1.03,7),(-352.71,175.98,.68,4),(-354.83,165.72,.72,4)]
def granite(g,v,p,r,scale,phase):
 # Lopsided fractured granite. The buried skirt follows the actual GLB underneath
 # every vertex. The top stays lumped; not a level step or flat path section.
 x,y,z=p;u=axis(phase);w=axis(phase+pi*.5)
 m=v.mesh('TidalGranite','stone')
 base=col(rng.choice(['88877d','7e8784','929184','82847a','878883','7b8581','8e8b7e']))
 n=rng.randint(6,9);slabs=[rr(.87,1.08) for _ in range(n)]
 shoulder=rr(.26,.45)*r;d=rr(.34,.67)
 rings=[];colors=[]
 for layer,(width,h,exposure) in enumerate([(1.02,-.32,.47),(1.,.047,.67),(.84,.32,1.),(.59,.51,1.14)]):
  loop=[];tones=[]
  for j in range(n):
   a=j*tau/n+rr(-.041,.043)
   arm=u*cos(a)+w*sin(a)*scale
   q=p+arm*r*width*slabs[j]*rr(.91,1.09)+u*layer*.051*r
   floor=g.y(q[0],q[2])
   q[1]=floor-.17-r*.23 if layer==0 else (floor+.03 if layer==1 else y*.67+floor*.33+(h+rr(-.071,.071))*r+shoulder*.17)
   # Keep face tops monotone on steep banks.
   if layer>=2:q[1]=max(q[1],floor+.043)
   loop.append(q)
   tone=blend(base,col('829258'),rr(.25,.74)) if layer<3 and rng.random()>.63 else base
   tones.append(tone*exposure*rr(.86,1.13))
  rings.append(loop);colors.append(tones)
 for l in range(3):
  for j in range(n):
   k=(j+1)%n
   ix=[(l,j),(l+1,j),(l+1,k),(l,k)]
   m.flat([rings[a][b] for a,b in ix],[colors[a][b] for a,b in ix])
 center=sum(rings[-1])/n+up*r*.068
 for j in range(n):
  k=(j+1)%n;m.flat([center,rings[-1][k],rings[-1][j]],[base*1.25,colors[-1][k],colors[-1][j]])
def herb(g,v,p,r,ferns,under=False):
 # Actual curved fronds with cuts in their pinnules; all stem centres enter the ground.
 m=v.mesh('Fronds' if ferns else 'SaltGrass','herb')
 seed=rr(0,tau);color=col(rng.choice(['5a943e','789b42','76a34b','8fb747']) if ferns else rng.choice(['92ab49','afba62','98b64d','769743','b6b86b']))
 if under:color=color*.79
 for j in range(rng.randint(6,10) if ferns else rng.randint(3,5)):
  yaw=seed+j*2.399963+rr(-.18,.26);d=axis(yaw)
  origin=p+d*rr(.0,.051)*r
  origin[1]=g.y(origin[0],origin[2])-.036
  if ferns:
   head=d*r*rr(.55,1.17)+up*r*rr(.35,.99)
   span=r*rr(.27,.56);twist=rr(-.53,.53);bow=.29*r;tile=rng.randint(12,13)
  else:
   head=d*r*rr(.14,.66)+up*r*rr(.69,1.31)+east*.19*r
   span=r*rr(.81,1.45);twist=rr(-.62,.65);bow=.093*r;tile=rng.randint(14,15)
  tip=origin+head;head[1]=max(head[1],g.y(tip[0],tip[2])+.043-origin[1])
  shoot(m,origin,head,span,r,bow,color*rr(.82,1.13),tile,twist,3 if ferns else 2,.044)
def place(g,w,v,roots):
 stones=[];herbs=[];groups=0
 def safe(x,z,r):
  y,dx,dz,fi=g.sample(x,z)
  if y<.435 or abs(dx)+abs(dz)>2.38 or x-r<-418.9 or x+r> -348.25 or z-r<138.4 or z+r>209.82:return False
  if w.near(x,z)<r+1.18:return False
  if any(hypot(x-X,z-Z)<.59*r+.71*R for X,Y,Z,R,*_ in stones):return False
  return True
 def bush(x,z,r,ferns,under=False):
  if not safe(x,z,r):return
  if any(hypot(x-X,z-Z)<.27*(R+r) for X,Y,Z,R,*_ in herbs):return
  if min(hypot(x-q['xyz'][0],z-q['xyz'][2])for q in roots)<.204:return
  p=g.p(x,z);name='bracken' if ferns else 'salt_grass';v.mark();herb(g,v,p,r,ferns,under)
  pts,real=v.end(name,x,z)
  herbs.append([*p,real,name])
 for x,z,r,count in CROPS:
  y,dx,dz,_=g.sample(x,z);phase=math.atan2(dz,dx)+pi*.5
  groups+=1;t=axis(phase);s=axis(phase+pi*.5)
  for j in range(count):
   for try_i in range(18):
    rad=r if j==0 else r*rr(.184,.69)
    arm=np.zeros(3) if j==0 else t*rr(-2.21,2.21)*r+s*rr(-1.4,1.4)*r
    xx=x+arm[0];zz=z+arm[2]
    if not safe(xx,zz,rad):continue
    if min(hypot(xx-q['xyz'][0],zz-q['xyz'][2])for q in roots)<rad+.35:continue
    p=g.p(xx,zz)
    v.mark();granite(g,v,p,rad,rr(.51,.87),phase+rr(-.28,.28))
    pts,real=v.end('granite',xx,zz)
    stones.append([*p,real,groups]);break
  for j in range(rng.randint(8,12)):
   arm=t*rr(-2.4,2.4)*r+s*rr(.28,1.76)*r
   bush(x+arm[0],z+arm[2],rr(.168,.479),rng.random()<.43)
 for i,q in enumerate(roots):
  x,y,z=q['xyz'];is_forest=q['species']=='pine'
  starts=2 if is_forest else 1
  for _ in range(starts):
   _,dx,dz,_=g.sample(x,z);angle=math.atan2(dz,dx)+rr(-1.81,1.77)
   p=g.p(x,z)+axis(angle)*rr(.68 if is_forest else .39,1.58 if is_forest else .85)
   for j in range(rng.randint(5,9) if is_forest else rng.randint(2,5)):
    s=p+axis(2.39996*j+angle)*rr(.07,.83 if is_forest else .37)
    bush(s[0],s[2],rr(.19,.49) if is_forest else rr(.098,.246),is_forest and rng.random()<.73,True)
 # Small grass pockets on one shoulder. Keep the overlook and meadow bare.
 for x,z in [(-404.1,161.2),(-398.6,153.3),(-399.88,162.72),(-378.57,150.38),(-371.41,153.26),(-367.,166.8),(-357.30,179.88),(-397.45,187.52)]:
  for j in range(6):
   d=axis(j*2.39996)*rr(.06,.69)
   bush(x+d[0],z+d[2],rr(.113,.288),False)
 v.counts['bracken']=sum(k[-1]=='bracken'for k in herbs)
 v.counts['grass']=len(herbs)-v.counts['bracken'];v.counts['granite']=len(stones);v.counts['outcrops']=groups
 return stones,herbs
