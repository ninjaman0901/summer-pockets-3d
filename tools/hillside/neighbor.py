"""Two small occupied edges on the *same* house street. No invented through-road beyond them.
Local geometry and materials from our residential vocabulary; no animation images are used."""
from common import *
import build_lane_upper as art
from build_lane_upper import box,beam,face,tube,shade
import build_lane_hamlet as home
art.ORIGIN=np.zeros(3);art.ROT=np.eye(3)
g=gl('HarborRidgeStudy',False);p=g.read('RidgeMantle-col');tri=g.read('RidgeMantle-col','indices')
f=Field(A,'ground'); f.add('ridge',p[tri])
def h(x,z):return float(f(np.array([x,z])))
home.sample=h
# Narrow store annex with plaster ridge, and a deeper two-story forecourt on the opposite verge.
sites=[(-99.822,-11.013,3.00,3.502,-90,1,.02,0),(-89.442,-25.54,4.55,3.22,90,2,0.,2)]
for x,z,w,d,a,t,n,v in sites:
 home.cottage(x,z,w,d,a,t,n,v)
 print('plinth',home.lots[-1])
 y=home.lots[-1][-1]
 # Porch lattice and little zinc awning over the visible door.
 def near(u,k,b):
  co=cos(radians(a));si=sin(radians(a));return (x+co*u-b*si,y+k,z+si*u+b*co)
 def stick(g,c,u,k,b,size):box(g,c,near(u,k,b),size,radians(a))
 mid=-w*.25;dx=.196*w
 d0=d/2
 g0='HamHomes'; c0='514137'
 for sign in [-1,1]:
  x1=mid+sign*dx
  beam(g0,c0,near(x1,2.34,d0+.087),near(x1,2.535,d0+.61),.066,.066)
  beam(g0,c0,near(x1,2.65,d0+.03),near(x1,2.535,d0+.68),.076,.080)
 for i in range(8):
  x1=mid+dx*2.33*(i/8-.5);x2=x1+dx*2.33/8
  face('HamRidges',shade('637379',.9+.07*(i%3)),[near(x1,2.7,d0+.052),near(x1,2.57,d0+.69),near(x2,2.57,d0+.69),near(x2,2.7,d0+.052)])
  beam('HamRidges','7f807b',near(x1,2.714,d0+.052),near(x1,2.587,d0+.69),.021)
 stick(g0,c0,mid,2.532,d0+.678,(dx*2.36,.081,.066))
 for ht,wd in [(1.,.042),(2.05,.039)]:stick(g0,c0,mid,ht,d0+.188,(dx*1.83,wd,.043))
 for j in range(7):
  stick(g0,'5b4235',-mid+dx*1.57*(j/6-.5),1.674,d0+.189,(.03,1.065,.039))
 stick(g0,c0,-mid,1.43,d0+.211,(dx*1.72,.049,.047))
 # Guider under the sill, not a projecting fence in the lane.
 stick('HamStones','78776d',0,.240,0,(w+.154,.052,d+.145))
 if t==2:
  for u in [-.47,.47]:
   a0=near(u*w,3.114,d0-.049);b=near(u*w,3.252,d0+.47)
   beam('SchoolSteel','555050',a0,b,.042)
  beam('SchoolSteel','7c7572',near(-.48*w,3.252,d0+.47),near(.48*w,3.252,d0+.47),.035)
 # Facing the gate street, not a long dirt trace.
print('new home fronts',home.lots)
# Remove repeating blank meter on both: the current builder always draws the isolated component last.
m=art.groups['HamHomes']
for i in range(2):
 ix=np.where(np.linalg.norm(np.round(np.array(m[2]),6)-np.array(art.rgb('aba69c')),axis=1)<.00001)[0][24*i:24*(i+1)]
 if len(ix)==24:
  x,z,w,d,a,t,n,v=sites[i]
  for j in ix:
   vx,vy,vz=m[0][j]
   m[0][j]=(vx+sin(radians(a))*(d*.775-.46),vy,vz)
# Rain lid where the real gate crosses the near gutter. The alley is continuous on each side.
for iz in range(24):
 z=-20.20+iz*.061
 x=-96.588+.041*(z+19.5)
 box('SchoolSteel','8e8882',(x,18.794,z),(.218,.019,.024))
# Low corner garden wall with sloped top and longitudinal cap outside.
for i,(a,b) in enumerate([(-31.7,-31.03),(-31.,-30.4),(-30.38,-29.91),(-29.88,-29.24)]):
 x=-97.47+(a+31.56)*.05
 hh=h(x,a)
 box("HamStones",'767160',(x,hh+.21,(a+b)*.5),(.294,.709,b-a),hit=True)
 box("HamStones",'9a978a',(x,hh+.608,(a+b)*.5),(.32,.089,b-a+.008))
# Slim street-service pole on the outside of the left bend. All wires terminate in hardware.
pole=(-92.55,-29.43)
px,pz=pole; py=h(px,pz)
tube('SchoolSteel','8d8a83',(px,py-.25,pz),(px,py+6.80,pz),.108,10,.073)
for i in range(7):tube('SchoolSteel','b79a58' if i%2==1 else '534b45',(px,py+.3+i*.122,pz),(px,py+.424+i*.122,pz),.111-i*.0004,10)
beam('SchoolSteel','817c76',(px-.43,py+6.17,pz),(px+.43,py+6.17,pz),.057)
for f in [-1,1]:
 tube('SchoolSteel','595857',(px+.317*f,py+6.19,pz),(px+.317*f,py+6.35,pz),.042,6)
 start=np.array([px+.317*f,py+6.36,pz])
 end=np.array([-91.0,23.6,-26.86]) if f>0 else np.array([-99.09,21.45,-22.04])
 def line(t):return tuple((1.-t)*start+t*end-[0.,.79*t*(1.-t),0.])
 for i in range(9):beam('SchoolSteel','36383b',line(i/9),line((i+1)/9),.011)
 box('SchoolSteel','6a6a62',tuple(end),(.125,.133,.145))
 if f<0:
  beam('SchoolSteel','595857',tuple(end),(-99.15,20.98,-22.04),.042)
  beam('SchoolSteel','595857',(-99.15,20.98,-22.04),(-101.52,20.98,-22.04),.048)
  beam('SchoolSteel','595857',(-99.15,20.98,-22.04),(-99.65,20.67,-22.04),.042)
 else:
  beam('SchoolSteel','595857',tuple(end),(-90.69,23.6,-26.86),.056)

# Omit anything nonphysical until linked to the original contact mesh.
art.groups['NeighborWalls-colonly']=art.groups.pop('HillsideLimits-colonly')
art.export(A/'GateNeighbors.glb')
pp=P/'scripts/main_island.gd'
s=pp.read_text()
if 'GateNeighbors.glb' not in s:
 s=s.replace('\t["HillsideJoinery",','\t["GateNeighbors", "res://assets/village/GateNeighbors.glb",Vector3.ZERO],\n\t["HillsideJoinery",').replace('["SchoolApproach","SchoolBanks","HillsideJoinery"]','["SchoolApproach","SchoolBanks","HillsideJoinery","GateNeighbors"]')
 pp.write_text(s)
