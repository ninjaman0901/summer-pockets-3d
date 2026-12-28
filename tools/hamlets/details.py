"""Lived-in edges for the continuous school village.
All geometry authored here. No external model, logo, frame or audio used.
This is a deterministic site-specific pass, run after native road and tree fitting.
"""
from layout import *
import build_lane_upper as art
from green import _Clear
from collections import Counter
F=Field(A,'ground SchoolBanks CampusEntryGround');land=read('landings',root)
doors=read('doors',root);clear=_Clear(facades,poses,{**streets,**doors})
rng=np.random.default_rng(834721)
art.groups.clear();art.ORIGIN=np.zeros(3);art.ROT=np.eye(3)
raw=read('leafage',root)
occ=[(np.array(p),.76,'tree') for p in raw['tree_positions'].values()]
count=Counter();crowns=[];record={}
def fy(q):
 return float(F(np.array([q]))[0])
def pt(q,y):
 return float(q[0]),float(y),float(q[-1])
def m(q):
 return min([hypot(q[0]-o[0],q[1]-o[1])-d for o,d,info in occ]+[7.])
def poi(q,d,t):
 occ.append((q,d,t));count[t]+=1
def putleaf(q,y,r,h,b):
 crowns.append([q[0],y,q[1],r,h,b])
def garden(q,y,r,h,low=False):
 # Closed clusters. Low perimeter foliage grows from the sloped soil, not from a flat nominal plot.
 n=4 if low else 6
 for i in range(n):
  a=tau*i/n+rng.normal(0,.32);l=r*rng.uniform(.29,.54)
  p=q+l*np.array([cos(a),sin(a)])
  scale=rng.uniform(.36,.64);t=h*rng.uniform(.56,.73)
  bottom=min(fy(p)-.077,y) if low else y-.032
  putleaf(p,bottom+t*.46,r*scale,t*.61,r*scale*.87)
 putleaf(q,y+h*.6,r*.71,h*.47,r*.57)
def site():
 # These two legacy tree clumps used the old deep cut, now below the actual lane.
 for name,mesh,centers,radii0 in [
  ('AnimeTerrainDressing','TimberWood',[(-322.23,-212.9),(-265.1,-217.9)],[3.3,3.5]),
  ('SeawallFinish','Leaf_slope_00',[(-294.4,-219.0)],[6.4])]:
  g=gl(name); p=g.read(mesh);ix=g.read(mesh,'indices')
  retire=np.logical_or.reduce([lens(xz(p)-c)<w for c,w in zip(centers,radii0)])
  assert (retire[ix].any(1)==retire[ix].all(1)).all()
  keep=~retire[ix].any(1)
  ed={};trim(g,mesh,keep,ed);save(g,ed)
  count['retired '+mesh]=int(retire.sum())
  file='anime_terrain_sprays' if name.startswith('Anime') else 'shoreside'
  a=read(file);h=a if isinstance(a,list) else a['sprays']
  removed=[i for i,p in enumerate(h) if any(dist([p[0],p[2]],c)<w for c,w in zip(centers,radii0))]
  h[:]=[p for i,p in enumerate(h) if i not in removed]
  wr(file,a);count['retired '+file]=len(removed)
def course(name,edge,offset,lo=.55):
 # Only skin the steep sides where an actual retaining edge is warranted.
 # Blocks follow the soil. Top coping is tied into the stone sill; bottom buried.
 h=homes[name];o=h['o'];poly=h['pad'];a=poly[edge];b=poly[(edge+1)%4]
 n=(a+b)*.5-o;n/=lens(n)
 u=b-a;W=lens(u);u=u/W
 y=h['pady']-.035
 # Diagonal stepped returns around the cut ends. No masonry on the surrounding mountain.
 t=np.linspace(0,1,36)
 qs=a+(b-a)*t[:,None]+n*offset
 eyes=clear.street(qs)
 if eyes.min()<-.62:
  return
 bottom=F(qs)
 if y-min(bottom)<lo or np.quantile(y-bottom,.6)<.34:return
 base=np.array([y-max(.20,y-v+.16) for v in bottom])
 def pos(s,ht,shift=0):
  o=a+s*u+n*(offset*(.76+.24*sm(0.,.95,y-ht))+shift)
  return pt(o,ht)
 # A dry-laid cap with muted olive in the joints, not a road or an all-over brick shader.
 col='605c50';hue=rng.choice(['8d8779','837f71','77796e','696e68','727268','83806e','727267'])
 for i in range(35):
  l=W*i/35;w=W/35
  art.face('HamStones',col,[pos(l,base[i]),pos(l+w,base[i+1]),pos(l+w,y),pos(l,y)])
  art.face('HamStones','898574',[pos(l,y),pos(l+w,y),pos(l+w,y,-offset),pos(l,y,-offset)])
 for end,s in [(0,0),(-1,W)]:
  art.face('HamStones',hue,[pos(s,y),pos(s,base[end]),pos(s,base[end],-offset),pos(s,y,-offset)])
 for j in range(ceil((y-base.min())/.309)):
  top=y-j*.309-.011;bottom=top-.292
  edges=np.r_[0.,np.arange(.51 if j%2==0 else .3,W-.15,.63+(j%3)*.09),W]
  for i,(l,r) in enumerate(zip(edges,edges[1:])):
   if top<np.interp((l+r)*.5,np.linspace(0,W,36),base)+.01:continue
   color=art.shade(str(hue),rng.uniform(.79,1.186))
   if j==0:color=art.shade('aba296',rng.uniform(.81,1.02))
   t0=.014+.023*rng.random();t1=.014+.022*rng.random()
   front=[pos(l+.01+t0,bottom,.01),pos(r-.01,bottom+.013,.01),pos(r-.01-t1,top,.01),pos(l+.008,top-.008,.01)]
   art.face('HamStones',color,front)
 count['keyed retaining faces']+=1
def screen(k,id):
 h=homes[k];U,N=h['u'],h['n'];yaw=radians(h['ang']);n=h['o']
 ax=(h['door']-h['o'])@U
 sign=1 if ax<0 else -1
 W=h['w'];d=h['h']
 s0=sign*W*.97;s1=ax+sign*1.025
 if abs(s1-s0)<1.2:return
 line=np.linspace(s0,s1,15)
 # A short piece only, never extend the fence across a resident or the public stem.
 seq=n+line[:,None]*U+(d+.81)*N
 keep=(clear.street(seq)>-.12)&(abs(F(seq)-h['pady'])<.46)
 if keep.sum()<6:return
 ids=np.flatnonzero(keep);runs=np.split(ids,np.flatnonzero(np.diff(ids)>1)+1)
 run=max(runs,key=len)
 q=seq[run];r=q[len(q)//2]
 L=lens(q[0]-q[-1]);angle=radians(h['ang'])
 if L<1.1:return
 # Loose groups of hand-tended shrubs and pots, piers with a letter plate, dark timber, slate coping.
 y=h['pady']
 style=(id*5+1)%8
 if style in (1,4,5):
  Nn=max(3,int(L/.16));centers=np.linspace(q[0],q[-1],Nn)
  highest=max(F(q));level=highest+.643
  for t in (level-.12,level-.48):
   art.box('VillageTimber','503e31',pt(np.mean(q[[0,-1]],axis=0)+N*.02,t),(L+.11,.075,.056),yaw)
  for p in np.linspace(q[0],q[-1],max(2,ceil(L/1.2))):
   lower=fy(p)-.12
   art.box('VillageTimber','5d4c38',pt(p,(lower+level+.07)/2),(.092,level+.07-lower,.094),yaw,True)
  for p in centers:
   lower=fy(p)-.05
   art.box('VillageTimber',art.shade('8a6847',rng.uniform(.73,.99)),pt(p+N*.065,(lower+level)/2),(.137,level-lower,.051),yaw)
  art.box('VillageTimber','554436',pt((q[0]+q[-1])/2+N*.05,level+.024),(L+.182,.05,.175),yaw)
  body0=min(F(q))-.16
  art.box(None,None,pt((q[0]+q[-1])/2,(body0+level)/2),(L+.105,level-body0,.115),yaw,True)
  poi((q[0]+q[-1])/2,.4,'timber screens')
 elif style in (3,7):
  for p in np.linspace(q[0],q[-1],int(L/.47)+1):
   if m(p)<.18 or clear.street([p])[0]<.27:continue
   garden(p,fy(p)-.026,.378,.56+.19*rng.random(),True);poi(p,.18,'privet mounds')
 elif style in (0,6):
  p=q[0];H=fy(p);r=H+.33
  if m(p)<.25:return
  art.tube('HamStones','99604a',pt(p,H-.058),pt(p,H+.302),.125,10,.18)
  art.tube('HamStones','c58f66',pt(p,H+.288),pt(p,H+.325),.189,10)
  art.tube('HamStones','493f35',pt(p,H+.323),pt(p,H+.336),.165,10)
  garden(p,r,.222,.334);poi(p,.2,'planters')
 if k in ['Sc18','Sc19','Sc08','Lo11','Sc25','Sc02','Sc26','Sc13','Lo12','Lo07','Sc04','Sc30','Sc16','Sc21','Sc01','Sc27']:
  p=q[-1]+N*.216
  if clear.street([p])[0]<-.08 or m(p)<.25:return
  y=fy(p)
  def b(c,s,t,u,a):art.box('SchoolSteel',c,pt(p+U*s+N*t,y+u),a,yaw)
  b('675846',0.,0.,.437,(.079,1.031,.08))
  b('ece1cf',0.,0.,.971,(.382,.27,.16))
  b('953f33' if id%3 else '365263',0.,.079,.962,(.361,.234,.052))
  b('5b4738',0.,.112,1.033,(.254,.022,.015))
  b('eee0bf',0.,.107,.945,(.135,.036,.016))
  b('515454',0.,.016,1.12,(.421,.04,.235))
  art.box(None,None,pt(p,y+.55),(.15,1.12,.13),yaw,True)
  poi(p,.178,'postboxes')
def poles():
 # T-junction and public terrace. Keep all pole bodies out of the actual walked width.
 paths=[('ring',[17,36,51,74,93,107]),('east',[9,24,39]),('west',[13,29,42])]
 positions=[]
 for name,stations in paths:
  r=streets[name];s=arc(r);tail=[];previous=None
  for station in stations:
   idx=np.argmin(abs(s-station));p=xz(r[idx]);a=xz(r[max(0,idx-1)]);b=xz(r[min(len(r)-1,idx+1)])
   u=(b-a)/lens(b-a);n=u[::-1]*[-1.,1.]
   trial=np.array([p+n*width+u*i for width in (2.01,1.73,2.22,-1.94,-1.62,-2.22) for i in (0.,.4,-.5,1.2,-1.2,2.,-2.)])
   hh=clear.house(trial);ss=clear.street(trial);ys=F(trial)
   ok=(hh>.68)&(ss>-.059)&(abs(ys-r[idx,1])<.92)&(np.array([m(p) for p in trial])>.7)
   if not ok.any():continue
   idx=int(np.argmax(np.where(ok,hh*.27+ss*.29-lens(trial-p)*.22-abs(ys-r[idx,1]),-1000.)))
   q=trial[idx];y=ys[idx];h=8.384+.28*rng.random()
   art.tube('HamStones','837f74',pt(q,y-.34),pt(q,y+h),.136,11,.093)
   art.box(None,None,pt(q,y+h/2),(.212,h,.21),0.,True)
   w=radians(degrees(atan2(n[1],n[0])))
   for t in (.58,.65,.72,.79,.86,1.78,1.835,5.54,h-.32,h-.98):
    art.tube('SchoolSteel','65717a' if t>1. else 'c1a757',pt(q,y+t),pt(q,y+t+.042),.141 if t<1.8 else .126,10)
   for dz,width in ((.48,1.74),(1.284,1.13)):
    art.box('SchoolSteel','485455',pt(q,h+y-dz),(width,.076,.082),w)
    art.beam('SchoolSteel','5c6362',pt(q,h+y-dz-.354),pt(q-n*width*.36,h+y-dz),.031)
    art.beam('SchoolSteel','5c6362',pt(q,h+y-dz-.354),pt(q+n*width*.36,h+y-dz),.031)
   for v,t in ((.667,.48),(-.667,.48),(.385,1.284)):
    for c0,c1,rad,col in ((0.,.146,.021,'403f38'),(.087,.15,.054,'e1d9c1'),(.156,.186,.067,'aba593')):
     art.tube('SchoolSteel',col,pt(q+n*v,h+y-t+c0),pt(q+n*v,h+y-t+c1),rad,8)
   tip=y+h;here=(q,n,tip)
   if previous is None and positions:
    old=min(positions[:len_ring],key=lambda x:lens(x[0]-q))
    if lens(old[0]-q)<24:previous=old
   if previous is not None:
    a,b,t0=previous
    for offset,t in ((.667,.294),(-.667,.294),(.385,1.098)):
     # Eaves clearance checked against each retained roof volume before stringing a span.
     chain=np.linspace(a+b*offset,q+n*offset,24)
     sag=min(.636,lens(q-a)*.0315)
     ht=np.linspace(t0,tip,24)-t-4*sag*np.linspace(0,1,24)*np.linspace(1,0,24)
     overlaps=False
     for k,home in homes.items():
      mask=boxdist(chain,home)<.46
      if mask.any() and ht[mask].min() < home['pady']+facades[k]['storeys']*2.63+1.934:
       overlaps=True;break
     if overlaps or max(ht-F(chain))>15 or min(ht-F(chain))<4.:continue
     for lo,hi,yl,yh in zip(chain,chain[1:],ht,ht[1:]):
      art.tube('SchoolSteel','39403d',pt(lo,yl),pt(hi,yh),.013,5)
     count['wire spans']+=1
   positions.append(here);previous=here;poi(q,.4,'lane poles')
  if name=='ring':len_ring=len(positions)
def little_tree(q,R,height):
 # The crown lobes begin at the branch endpoints. Enforce lateral clearance.
 y=fy(q)-.18;anchor=pt(q,y+height*.45)
 art.tube('VillageTimber','64523e',pt(q,y-.22),anchor,.079+.018*R,8,.068)
 art.box(None,None,pt(q,y+height*.245),(.172,height*.5,.172),0.,True)
 for i in range(6):
  a=tau*i/6+rng.uniform(-.23,.21);r=R*rng.uniform(.29,.55)
  v=q+np.array([cos(a),sin(a)])*r
  h=y+height*(.65+.045*(i%3)+rng.uniform(-.015,.07))
  art.tube('VillageTimber','685742',anchor,pt(v,h),.053,7,.026)
  putleaf(v,h,R*rng.uniform(.47,.62),height*.18,R*.485)
 art.tube('VillageTimber','73634e',anchor,pt(q,y+.87*height),.063,7,.025)
 putleaf(q,y+.87*height,R*.65,height*.162,R*.71)
 poi(q,R*.68,'garden trees')
def pockets():
 # Follow natural lot corners and gaps between the roof groups, not avenue rows.
 points=[];extra=[[-273.,-212.1],[-299.,-240.11],[-250.,-223.7],[-250.,-231.75],[-271.,-224.91],[-265.,-219.5],[-258.5,-220.1],[-245.19,-220.96],[-250.,-239.],[ -270.,-246.],[-285.,-239.],[-221.,-226.],[-226.,-250.]]
 for c in extra:
  pts=np.asarray(c)+rng.normal(size=(70,2))*2.1
  points.extend(pts)
 for i,h in enumerate(homes.values()):
  for p in h['pad']:
   v=p-h['o'];v/=lens(v)
   points.extend(p+v*rng.uniform(.55,3.30,(5,1))+rng.normal(size=(5,2))*.69)
 q=np.array(points);q=q[(q[:,1]<-183.)&(q[:,1]>-262.)]
 mask=clear.house(q);gu=clear.street(q)
 # Site dimensions are in world metres, not decorative screen pixels.
 ig=np.flatnonzero((mask>1.57)&(gu>1.18))
 for i in ig:
  p=q[i]
  if count['garden trees']>=35:break
  r0=min(1.79,mask[i]/1.31,gu[i]/1.17)
  if r0<1.04 or m(p)<2.34:continue
  upper=fy(p)
  if min(abs(p[0]+262.)+.29*abs(p[1]+211.),abs(p[0]+264.)+.32*abs(p[1]+215.))<3.1:continue
  if np.ptp(F(p+np.array([[0.,-.5],[0,.5],[-.5,0],[.5,0]])))>.57:continue
  little_tree(p,r0*.994,rng.uniform(3.49,5.31))
 ig=np.flatnonzero((mask>.69)&(gu>.398))
 for i in rng.permutation(ig):
  p=q[i]
  if count['edge shrubs']>=143:break
  radius=min(.814,.90*mask[i],gu[i],.7*m(p))
  if radius<.395:continue
  edge=F(p+radius*np.array([[0.,-1.],[0,1.],[-1.,0],[1.,0]]))
  if np.ptp(edge)>.447: continue
  garden(p,fy(p)-.033,radius,rng.uniform(.61,1.06)*radius+.136,True)
  poi(p,radius*.86,'edge shrubs')
def lips():
 # Timber bridges sit over the little curb channel at real approaches. Keep the walkable plane flush.
 for k in ['Sc18','Sc19','Sc04','Sc20','Sc07','Sc25','Sc27','Sc29','Sc14','Sc12','Sc13','Sc17','Lo13','Lo11']:
  h=homes[k];r=streets[h['road']]
  _,_,t,idx,_=project(h['door'],r)
  a=xz(h['hit'])
  n=t[::-1]*[-1.,1.]
  if (h['door']-a)@n<0:n=-n
  edge={'ring':1.18,'west':1.06,'east':1.04,'stone':.881,'trunk':.812,'willow':.83,'pond':.77,'third':.719}.get(h['road'],1.)
  if lens(h['door']-a)<edge+1.69:continue
  # Avoid the installed threshold ramp. The board is a shim seated either end,
  # with true physical earth and footing beneath it, not an artificial step.
  center=a+n*(edge+.014)
  q=center+np.linspace(-.522,.522,9)[:,None]*t
  if abs(F(q)-fy(center)).max()>.164:continue
  if min(lens(q-xz(land[k]['foot'])))<.41:continue
  pitch=atan2(t[1],t[0])
  ys=[]
  for b in q:
   left=b-n*.264;right=b+n*.264
   y0,y1=fy(left),fy(right);ys.append((pt(left,y0+.016),pt(right,y1+.016)))
  if max(abs((o[1]+e[1])*.5-fy(b)) for (o,e),b in zip(ys,q))>.046:continue
  for j,(l,v) in enumerate(ys):
   art.beam('VillageTimber',art.shade('9b8c79',rng.uniform(.7,.99)),l,v,.024,.121)
  count['door bridges']+=1
def run():
 site()
 for i,k in enumerate(homes):
  for w in (1,2,3):
   course(k,w,.367 if k in ('Lo05','Lo06','Lo12') else .597,.68)
  screen(k,i)
 poles();pockets();lips()
 art.export(A/'VillageFinishes.glb')
 wr('hamlet_gardens',put(crowns))
 wr('gardens',dict(anchors={k:[put(q) for q,d,t in occ if t==k] for k in set(t for q,d,t in occ)},counts=dict(count),clumps=len(crowns)),root)
 nh='scripts/lane_bowers.gd';s=(J/nh).read_text().replace('for row in preload("res://assets/village/campus_crowns.json").data:', 'var planted:Array=preload("res://assets/village/campus_crowns.json").data.duplicate()\n\tplanted.append_array(preload("res://assets/village/hamlet_gardens.json").data)\n\tfor row in planted:')
 (P/nh).write_text(s)
 print(count,len(crowns))
if __name__=='__main__':run()
