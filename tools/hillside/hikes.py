"""Hard test trajectories only. Outside main footpaths, none are rendered or used at runtime."""
from common import *
f=Field(A,'ground MountainTrail')
kc=gl('KamomeCove');t=kc.read('KamomeSolids-colonly','indices');f.add('cove',kc.read('KamomeSolids-colonly')[t])
full=read('terrain_contract');st=np.array(full['trails']['ShrineDescent']);M=np.array(read('mountain_route')['centerline']);F=np.array(read('woodlane',A)['forest']);street=np.asarray(read('woodlane',A)['lane']);k=np.array(read('kamome_route_waypoints')['walk_waypoints'])
Bq=np.array(read('hillside_paths',A)['branch'])
tr=np.array(read('midfork',W)['axes'])
def fine(pts):return drape(resamp(np.asarray(pts),.42),f)
def section(n,q):return [n,put(q)]
def back(q):return [[n+" return",p[::-1]]for n,p in q[::-1]]
def circle(job,legs):
 result=legs+back(legs)
 wr("hillside_"+job,result,P/'tests')
 print(job,round(sum(arc(q)[-1] for k,q in result),3),'m horizontally',legs[0][1][0])
def path(n,q):return section(n,fine(q))
P0=[[-148.875,54.90],[-148.86,56.80],[-148.31,59.90],[-148.55,63.50],[-149.40,66.30],[-150,69]]
climb=[path("old paddy trace",P0),section("forest rising",F[:97]),section("uphill among trees",M[:107])]
via=[section("mid-slope opening",Bq),section("dirt track",k[6:15]),section("rail glade",k[14:26]),section("camp",k[25:42]),section("tunnel",k[41:64]),section("gangway",k[63:67]),section("captain's door",k[66:71])]
circle("cove",climb+via)
circle("link",via[:2])
circle("uphill",climb+via[:1])
a=np.array([tr[3],[-204.1,121.91],[-204.9,118.4],[-207.4,115.15],[-210.28,116.12],[-212.8,118.75],[-215.5,121.5],tr[6]])
b=np.array([tr[2],[-200.2,129.05],[-202.55,129.24],[-205,129.42],[-208.1,129.83],[-211.6,128.46],[-214.51,128.88],[-216.44,128.1],[-217.25,126.73],tr[6]])
circle("shoulders",[path("mid",tr[:4]),path("north shoulder",a),path("back on south shoulder",b[::-1]),path("mid through",tr[2:])])
west=[st[16,::2],[-106.5,221],[-114,226],[-121,235],[-120.5,244],[-114.5,252],[-117.5,261],[-111,270],[-110,278]]
east=[st[21,::2],[-91,223],[-82,224],[-75,229],[-78,236],[-84,241],st[69,::2]]
circle("cape",[path("west glade",west)])
circle("east",[path("east glade",east)])
main=[F[184,::2],[-251,104],[-243,101],[-235,101],[-226,97],[-218,94],[-211,91],[-207,92],[-197,89],[-187,89],[-178,87],[-168,83],[-164.5,78.5],F[12,::2]]
short=[F[130,::2],[-226,111],[-232,100],[-222,94],[-211,88],[-207,82],street[115,::2]]
circle("soil",[path("inland through former overlap",main)])
circle("ridge",[path("soil to rural strip",short)])
tar=P/'scripts/main_island.gd'
p=tar.read_text().splitlines()
dct=dict(slopepath=('cove',1.),midfork=('link',.25),firgrove=('cape',-4.6),eastfern=('east',-3.9),inlandfan=('soil',1.3),fieldmargin=('ridge',.62))
p=[line for line in p if line.strip().split(':')[0].strip('"') not in dct]
for i,(key,(job,pitch)) in enumerate(dct.items()):
 sample=np.array(read('hillside_'+job,P/'tests')[0][1]);x,y,z=sample[0];d=sample[min(len(sample)-1,16)]-sample[0]
 p.insert(10+i,'\t"%s":[Vector3(%.5f,%.5f,%.5f),Vector3(%.5f,%.5f,%.5f),65.0],'%(key,x,y+.044,z,x+d[0],y+1.64+pitch,z+d[-1]))
tar.write_text('\n'.join(p)+'\n')
