"""K – Three connected school streets. All authoring values in true world metres.
D is -Z in the design schedule so elevations descend as the northing increases.
The houses and the lanes are fitted together; no runtime displacement."""
from mapdata import *
from PIL import Image,ImageDraw,ImageFont
facades=read('facades',D)
jground=Field(I,'ground SchoolBanks CampusEntryGround')
bare=Field(I,'ground CampusEntryGround')
wedge=gl('ground')
def smoothline(points,unit=.42):
 c=np.array(points,float)
 if len(c)<=2:return resamp(c,unit)
 s=arc(c);m=np.gradient(c,s,axis=0)
 if c.shape[-1]==3:
  slopes=np.diff(c[:,1])/np.diff(s)
  m[1:-1,1]=np.where(slopes[1:]*slopes[:-1]>0,.5*(slopes[:-1]+slopes[1:]),0)
 pieces=[]
 for j,(b,a) in enumerate(zip(c[1:],c[:-1])):
  h=s[j+1]-s[j]; u=(np.arange(ceil(h/unit))/ceil(h/unit))[:,None]
  p=a+(b-a)*(3-2*u)*u*u
  p+=h*u*((1-u)**2*m[j]+u*(u-1)*m[j+1]);pieces.append(p)
 return np.vstack([*pieces,c[-1]])
def design(controls,delta=.45):
 return smoothline([[x,y,-d] for x,d,y in controls],delta)
def project(q,path):
 v=xz(path);q=xz(q)
 u=v[1:]-v[:-1];l2=np.maximum((u*u).sum(1),1e-10)
 t=np.clip(((q-v[:-1])*u).sum(1)/l2,0,1)
 p=path[:-1]+(path[1:]-path[:-1])*t[:,None]
 dist0=lens(xz(p)-q);i=dist0.argmin()
 return p[i],dist0[i],u[i]/sqrt(l2[i]),i,t[i]
def capture(line):
 path=wedge.read(line).reshape(-1,33,3)[:,16].astype(float)
 return path[subrange(path)]
def sound_x(path,x):
 return float(np.interp(x,path[:,0],-path[:,2]))
def sound_d(path,d):
 return float(np.interp(d,-path[:,2],path[:,0]))
ring=capture('IslandRingRoad');jetty=capture('JettyLane');beach=capture('BeachRoad')[::-1];ring=ring[(ring[:,2]<-179.) & (ring[:,0]>=-330.)]
# traverse from the west end of the harbor-facing contour: a saddle not an open trench
jx=-239.;jd=202.;jx0=-262.25;jd0=sound_x(ring,jx0)
def gliss(key,t,anchors):
 p=np.asarray(anchors,float);k=p[:,0]
 assert np.min(np.diff(k))>0
 c=smoothline(p,.2)
 return np.interp(t,c[:,0],c[:,1])
ring[:,1]=gliss('r',ring[:,0],[[-330,4.275],[-325,4.68],[-309,7.50],[-298,9.40],[-291,10.65],[-280,12.42],[-271,13.67],[jx0,14.36],[-254,13.90],[-246,12.84],[jx,11.63],[-226,8.23],[-218,5.76],[-212,4.045],[-211,4.042]])
jetty[:,1]=gliss('j',-jetty[:,2],[[202,11.63],[208,11.58],[217,11.14],[226.65,10.38],[239.6,8.37],[250,6.03],[261,3.55],[263,3.16],[270,2.96],[279,2.68]])
beach[:,1]=gliss('b',beach[:,0],[[-239,11.63],[-231,9.58],[-218,6.23],[-207,3.59],[-205,3.47],[-197,3.32],[-190,3.22]])
ll=read('lower_lane');ld=[local(np.array(p)) for p in ll['paths'][:4]];external=np.array(read('school_grade')['climb']);external=external[(external[:,0]>-328)]
def upper_line():
 y=local(np.array(ll['middle_lane']))
 y=y[-y[:,2]<197.25]
 return np.vstack([y,design([(-259.28,197.49,16.80),(-259.36,200.7,16.22),(-259.88,204.9,15.44),(-261.44,208.42,14.78),(jx0,jd0,14.36),(-264.65,214.64,13.77)])])
fork=(-264.65,214.64,13.77)
westentry=(-278.75,226.9,10.80);wjunc=(-292.6,241.6,8.28)
ejet=(sound_d(jetty,226.65),226.65,10.38);lejet=(sound_d(jetty,239.6),239.6,8.37)
eastend=(-236.45,251.5,6.31);spring=(-294.92,230.5,9.14)
subroad=(-291.,sound_x(ring,-291),10.65)
streets={
 'trunk':upper_line(),
 'west':design([fork,(-268.48,217.34,13.06),(-274.45,221.55,11.92),westentry,(-281.25,232.35,9.95),(-287.8,236.58,9.11),wjunc,(-294.68,247.6,7.43),(-296.71,252.28,6.71)]),
 'east':design([fork,(-260.33,217.26,12.95),(-256.7,220.27,12.16),(-251.8,224.16,11.23),ejet,(-241.38,228.15,9.74),(-238.6,230.83,9.19),(-236.88,234.68,8.67),(-235.41,241.8,7.67),(-235.46,246.,7.07),eastend]),
 'willow':design([westentry,(-272.28,230.46,10.15),(-264.62,232.4,9.53),(-257.5,235.37,8.96),lejet]),
 'stone':design([subroad,(-291.22,219.91,10.03),(-293.27,224.9,9.62),spring,(-294.32,234.92,8.78),wjunc]),
 'pond':design([spring,(-302.25,232.72,8.82),(-309.35,234.48,8.15)]),
 'ring':ring,'jetty':jetty,'beach':beach,'brow':ld[0],'first':ld[3],'middle':ld[1],'third':ld[2],'side':external,
}
radii=dict(trunk=.885, west=1.12,east=1.07,willow=.865,pond=.84,stone=.966,ring=1.74,jetty=1.04,beach=1.68,brow=1.0,first=.82,middle=.83,third=.78,side=1.06)
controls0=[
 # Upper row. Hall #00 and pool bend retain their J position and look.
 (-272.27,201.53,-6,'third'),(-264.21,202.62,-80,'trunk'),(-254.48,201.35,83,'trunk'),
 # Ten doors face the shared sloping street in alternation.
 (-302.55,205.77,168,'ring'),(-293.48,207.95,174,'ring'),(-284.68,208.21,181,'ring'),(-275.64,208.11,187,'ring'),
 (-310.52,215.25,-15,'ring'),(-302.02,218.1,-10,'ring'),(-295.53,219.62,-84,'stone'),
 (-286.01,219.33,90,'stone'),(-277.48,218.22,7,'ring'),
 # Lower families wrap around the former west loop and the pond foot.
 (-286.52,227.26,78,'stone'),(-301.2,227.8,163,'pond'),(-309.5,229.1,166,'pond'),
 (-304.31,238.57,-15,'pond'),(-299.65,245.34,-72,'west'),(-286.88,243.43,52,'west'),
 (-278.24,237.35,52,'west'),(-271.65,235.69,17,'willow'),(-264.13,238.03,22,'willow'),
 (-265,226.58,-159,'willow'),(-256.53,229.36,-154,'willow'),(-254.08,213.71,19,'ring'),
 # East of the market street, open the shoulder to the sea path; no cliff by the harbor.
 (-246.47,210.79,23,'ring'),(-233.72,208.26,11,'beach'),(-225.34,209.73,7,'beach'),
 (-236.94,217.36,76,'jetty'),(-235.84,225.14,144,'east'),
 (-231.65,232.72,74,'east'),(-241.53,236.19,-100,'east'),(-230.23,241.59,85,'east'),
 (-240.63,244.63,-82,'east'),(-231.06,250.67,93,'east'),(-241.57,253.63,-59,'east'),
]
def profile(controls):
 out={}; info={}
 for j,(key,h) in enumerate(facades.items()):
  if j<11:
   x,height,z=h['anchorXYZ'];a=h['yaw_world_deg'];d=-z;x+={0:-.193,1:.386}.get(j,0.);road='brow' if j<3 else 'first' if j<5 else 'middle'
  else:x,d,a,road=controls[j-11]
  u=np.array([cos(radians(a)),sin(radians(a))]);n=u[::-1]*[-1,1];s=h['door']['s'];o=np.array([x,-d])
  r=h['width']*.5;v=h['depth']*.5
  q=o+u*s+n*v
  hit,dist0,tan,idx,dt=project(q,streets[road])
  # Parallel to facing line first, then an optional turn to lane, no skewed stoops.
  padheight=hit[1]+.053
  if j<11:padheight=h['anchorXYZ'][1]
  out[key]=[x,padheight,-d,a]
  b=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])*(r+.46,v+.44)@np.array([u,n])+o
  info[key]=dict(road=road,o=o,hit=hit,door=q,dist=dist0,n=n,u=u,w=r,h=v,ang=a,id=key,pad=b,pady=padheight)
 return out,info
def boxdist(x,home,gap=.0):
 p=xz(x)-home['o']
 q=np.abs(p@np.array([home['u'],home['n']]).T)-[home['w']+.46+gap,home['h']+.44+gap]
 return np.minimum(q.max(-1),0.)+lens(np.maximum(q,0.))
def contacts(home,another):
 # SAT separating distance, two orientations
 def sep(a,b):
  q=np.abs((b['pad']-a['o'])@np.array([a['u'],a['n']]).T).min(0)-[a['w']+.46,a['h']+.44]
  return q.max()
 return max(sep(home,another),sep(another,home))
def review(data):
 k=list(data)
 for t,h in data.items():
  d0=99;xtra=[]
  for a,v in data.items():
   if a<=t or lens(h['o']-v['o'])>12:continue
   p=contacts(h,v)
   if p<.6:xtra+=['NEAR %s %.2f'%(a,p)]
  for a,route in streets.items():
   p=boxdist(route,h).min()-radii[a];d0=min(d0,p)
   if p<.32:xtra+=['ROUTE %s %.2f'%(a,p)]
  dot=(xz(h['hit'])-h['door'])@h['n']
  if dot<1.79 or h['dist']>4.2 or dot/h['dist']<.7:xtra+=['DOOR %.2f/%.2f'%(dot,h['dist'])]
  if xtra:print(t,' '.join(xtra))
def paint(data,file='/tmp/hamletsK/layout.png'):
 D0=Image.new('RGB',(1536,1140),'#334b3d');d=ImageDraw.Draw(D0)
 def xy(p):
  x,z=xz(p);return int((x+329.)*12.),int((267.+z)*12.)
 def polyline(a,col,w):d.line([xy(h) for h in a],fill=col,width=round(w*12),joint='curve')
 for x in range(-320,-205,10):
  polyline([(x,-270),(x,-168)],'#485f4a',.1);d.text(xy((x,-265)),str(x))
 for z in range(-260,-169,10):
  polyline([(-330,z),(-200,z)],'#485f4a',.1);d.text(xy((-328,z)),str(z))
 for n,r in streets.items():polyline(r,'#b3a493' if n in ('ring','jetty','beach') else '#e4d5c5',2*radii[n])
 for t,h in data.items():
  d.polygon([xy(q) for q in h['pad']],fill='#995244' if t.startswith('Lo') else '#3c8299' if int(t[2:])>20 else '#bc894d')
  d.text(xy(h['o']),t,anchor='mm');polyline([h['door'],h['hit']],'#e7b63d',.23);polyline([h['door'],h['door']+1.25*h['n']],'#cbebe2',.31)
 D0.save(file)
candidates=D.parent/'hamlets/poses.json'
controls=get(candidates.parent,'poses') if candidates.exists() else controls0
poses,homes=profile(controls)
if __name__=='__main__':
 print('n',len(controls),len(homes))
 review(homes);paint(homes)
