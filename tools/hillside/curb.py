"""An open handrail at the downhill edge of the steepest bend only.
The curb follows the upper ground; no alternate stair, path plane or floating road."""
from common import *
import build_lane_upper as art
from build_lane_upper import tube,box,beam,face,shade
art.ORIGIN=np.zeros(3);art.ROT=np.eye(3)
f=Field(A,'ground CampusEntryGround')
a0=np.array(read('spine',W)['middle'])
arc0=arc(a0)
def at(st):
 return np.array([np.interp(st,arc0,c) for c in xz(a0).T]).T
def pt(st,off):
 d=at(st+.46)-at(st-.46)
 p=at(st)+off*np.array([-d[1],d[0]])/lens(d)
 return np.array([p[0],float(f(at(st))),p[1]])
up=np.array([0,1,0])
def toe(v,upward):return tuple(v+up*upward)
posts=[28.37,29.04,29.78,30.53,31.48,32.99,34.65,36.26,37.85,39.47,41.1,42.77,44.51,46.24,47.96,49.69,51.3,52.95,54.52,56.02,57.57]
def pos(st):return pt(st,float(np.interp(st,[28.,29.7,32.,36.,58.],[.876,.855,.889,.918,.949])))
# Smooth corner rail. Dark lower sockets and brackets only where needed.
for j,st in enumerate(posts):
 p=pos(st)
 delta=f(p)-p[1]
 tube('SchoolSteel','ebe8d5',toe(p,min(-.22,delta-.15)),toe(p,.918),.035,10)
 tube('SchoolSteel','a9a695',toe(p,.887),toe(p,.934),.041,10,.037)
 tube('SchoolSteel','7a7d79',toe(p,.119),toe(p,.204),.055,8,.043)
 tube('SchoolSteel','535958',toe(p,.109),toe(p,.136),.071,8,.062)
 if j==0:continue
 s=posts[j-1]
 segs=max(2,ceil((st-s)/.43))
 for i in range(segs):
  a=s+(st-s)*i/segs; b=s+(st-s)*(i+1)/segs
  v,w=pos(a),pos(b)
  for y,r,c in [(.874,.032,'e3dfcb'),(.52,.021,'d9d8ca'),(.291,.016,'adad9d')]:
   tube('SchoolSteel',c,toe(v,y),toe(w,y),r)
  # Bearing web under the weathered cap is deliberately keyed into the soil.
  corners=[pt(a,.793),pt(b,.793),pt(b,1.003),pt(a,1.003)]
  foot=[min(f(x)-x[1]-.18,-.20) for x in corners]
  top=[toe(v,.114) for v in corners]
  tone=shade('9f9d91',.93+.057*((i+j)%3))
  face('HamStones',tone,top)
  for ii,jj in ((0,1),(2,3)):
   lowa=toe(corners[ii],foot[ii]); lowb=toe(corners[jj],foot[jj])
   face('HamStones','77796b',[top[jj],top[ii],lowa,lowb])
   if j==1 and i==0 and ii==0:face('HamStones','858174',[top[0],top[3],toe(corners[3],foot[3]),lowa])
   if j==len(posts)-1 and i==segs-1 and ii==0:face('HamStones','858174',[top[2],top[1],lowb,toe(corners[2],foot[2])])
  # Discrete guard colliders below top tube follow the real guard, not the adjacent lane.
  beam("BankGuard-colonly",'888888',toe(v,.407),toe(w,.407),1.003,.055)
  if i==0:
   for q in [v]:
    a0p=pt(a,.763);a1p=pt(a,1.006)
    beam('HamStones','696b61',toe(a0p,.113),toe(a1p,.113),.008,.023)
# Metal cap and grating by the three existing entrances, along the uphill line.
for st in [4.15,9.125,12.61,18.0,22.07]:
 q=pt(st,-.497)
 tangent=xz(at(st+.46)-at(st-.46))
 tangent/=lens(tangent)
 normal=tangent[::-1]*[-1,1]
 def corner(a,b):
  k=q[::2]+tangent*a+normal*b
  return (k[0],float(f(k))+.009,k[1])
 for j in range(3):
  u=-.331+j*.219;w=u+.2184;v=-.086;b=.086
  face('SchoolSteel','555651',[corner(u,v),corner(u,b),corner(w,b),corner(w,v)])
  for i in range(8):
   a=u+.011+i*.0273
   p0=np.array(corner(a,v));p1=np.array(corner(a,b))
   beam('SchoolSteel','95978a',toe(p0,.009),toe(p1,.009),.008,.011)
  for n in [-.099,.099]:beam('SchoolSteel','a2a499',corner(u,n),corner(w,n),.011,.016)
art.export(A/'BankRail.glb')
pp=P/'scripts/main_island.gd';s=pp.read_text()
if 'BankRail.glb' not in s:s=s.replace('\t["GateNeighbors",','\t["BankRail","res://assets/village/BankRail.glb",Vector3.ZERO],\n\t["GateNeighbors",').replace('"HillsideJoinery","GateNeighbors"]','"HillsideJoinery","GateNeighbors","BankRail"]')
pp.write_text(s)
t=P/'lighting/campus_entry.gdshader'
s=t.read_text()
if 'bank_face' not in s:s=s.replace('    vec3 stone=vec3(.512','''    // J. Work in world space on the exposed residential cuts: moss on the
    // shoulders, warm seams in the actual earth, never a blanket brick mask.
    vec2 dp=abs(land_world.xz-vec2(-270.,-195.));
    float bank_face=(1.-smoothstep(23.,30.,dp.x))*(1.-smoothstep(13.,17.5,dp.y));
    float steep_wall=bank_face*(1.-smoothstep(.36,.803,slope.y));
    if(steep_wall>.002){
        vec3 nn=normalize(slope);
        vec2 axis0=land_world.xy+vec2(1.17,.5)*land_world.z;
        vec2 axis1=land_world.zy+vec2(.43,.31)*land_world.x;
        float h=land_world.y;
        float meander=wash(axis0*.79)+.8*wash(axis1*.67);
        float ridge=wash(vec2((land_world.x+land_world.z*.48)*.83,2.8*h+.74*meander));
        float mottling=wash(axis0*2.78+axis1*.95+.24*ridge);
        float sharp=wash(axis1*16.-axis0*8.03)+.54*wash(axis0*39.);
        float loam=clamp(.38+ridge*.32+.13*mottling+.12*sharp,0.,1.);
        vec3 stone_mix=mix(vec3(.125,.103,.078),vec3(.467,.429,.344),loam);
        float moss=smoothstep(.73,1.22,meander*.6+(.41*mottling+.15*sharp)+.47*(nn.y-.37));
        vec3 leaf=mix(vec3(.032,.079,.031),vec3(.265,.354,.092),mottling+.09*sharp);
        vec3 raw=mix(stone_mix,leaf,moss*.84);
        raw*=.835+.23*smoothstep(.05,.27,ridge+.10*sharp)+.051*sharp;
        grassy=mix(grassy,raw,.86*steep_wall);
    }
    vec3 stone=vec3(.512''')
s=s.replace('vec2 dp=abs(land_world', 'vec2 dp=abs(land_world')
t.write_text(s)
