"""Walk order for the two hill approaches: share the orange mirror,
then turn into the shed clearing. Its precise position is authored.
One mesh moves with its support: never double the mirror or fake its sign."""
from common import *
from hashlib import sha256
base=Path(os.getenv('J_BERM','/tmp/j_validation_draft/KamomeCove_2sides.glb'))
assert sha256(base.read_bytes()).hexdigest()=='f06352ad3788d03c9ce6bcb459c71e6302cea0e9e1d968f66a9648c346fdad51'
g=GLB(base)
f=Field(A,'ground MountainTrail')
f.add('cove',g.read('KamomeSolids-colonly')[g.read('KamomeSolids-colonly','indices')])
data=read('kamome_route_waypoints',A)
k=np.array(data['walk_waypoints'])
old=np.array([-244.85,14.99513,118.35])
i=9
p=k[i,::2]*.86+k[i-1,::2]*.14
along=k[i+1,::2]*.58+k[i,::2]*.42-k[i-1,::2]
t=along/lens(along);normal=t[::-1]*[-1,1]
q=p+normal*1.758
new=np.array([q[0],float(f(q))-.012,q[1]])
eye=k[7,::2];forward=eye-q
ang=atan2(forward[1],forward[0])-atan2(.4146,.91)
rot=np.array([[cos(ang),0,sin(ang)],[0.,1.,0.],[-sin(ang),0,cos(ang)]])
for name,start,end in [('KamomeSolids-colonly',15032,15074),('MetalTrim',7754,8198),('PaintedCloth',4884,5820)]:
 pts=g.read(name);n=g.read(name,'NORMAL');ix=g.read(name,'indices');sel=(ix>=start)&(ix<end)
 assert np.all(sel.all(1)==sel.any(1))
 v=pts[start:end]
 assert lens(xz(v)-old[::2]).max()<.67
 v[:]=(v-old)@rot+new;n[start:end]=n[start:end]@rot
target=np.array(read('kamome_route_waypoints')['ep05_study']['mirror'])
target=(target-old)@rot+new
save(g,name='KamomeCove.glb')
data['ep05_study']['mirror']=put(target)
data['ep05_study']['approach_from_forestpass']=read('kamome_route_waypoints')['ep05_study']['approach_from_forestpass']
data['ep05_study']['mirror_approach_note']='J: at K9 bend after H and the hillside footpath meet. EP05 time-order only; not an independent location claim.'
wr('kamome_route_waypoints',data)
print('mirror pole and lens',put(new),put(target),'foot offset',foot(new[None],k[:15],8)[0])
# View from both shoulder entries, both directions and the reverse before the rail.
v=read('final_views',Q)
bonus=[]
def shot(name,xz0,pitch,eye,fov):
 h=f(xz0)
 v0=np.array([xz0[0],h+1.65,xz0[-1]])
 d=eye-v0;d[1]+=pitch
 bonus.append([name,xz0[0],round(float(h+.96),5),xz0[-1],*put(d),fov])
origin=(k[7,::2]*.73+k[8,::2]*.27)
front=target+np.array([1.054,-.678,-2.043])
shot('sharedmirror',origin,.12,front,56)
shot('mirrorturn',k[8,::2],.20,k[10]+[-1.,1.,.73],62)
shot('oldbend',k[10,::2],-.66,k[7]+[1.92,2.6,1.7],59)
shot('afterpole',k[11,::2],-.32,k[13]+[-1.14,1.33,-.46],58)
shot('shedyard',k[13,::2]*.41+k[14,::2]*.59,.065,k[17]+[.14,1.54,-.54],52)
shot('viewfromY',k[23,::2],.14,k[26]+[-.58,1.64,.06],58)
shot('getmirror',k[6,::2],-.29,k[10]+[0.98,1.64,-1.75],56)
for t in [1,3,4,5,6,7,8]:
 q=np.array(read('hillside_paths',A)['branch'])
 j=round(t*(len(q)-1)/9);i1=min(len(q)-1,j+14)
 shot('forkturn'+str(t),q[j,::2],-.29,q[i1]+[0,1.65,0],62)
v=[r for r in v if r[0] not in [q[0] for q in bonus]]
wr('final_views',v+bonus,Q)
wr('mirrorcheck',bonus+[r for r in v if r[0] in 'step9 step13 step15 step19 step24 step32 step38 w_fork w_camp eentro branch hidden mount1 mount4 shoreward westglade c_forestheart c_foresttip'.split()],Q)
wr('mirrorchange',dict(anchor=put(new),front=put(target),shoulder=float(foot(new[None],k[:15],8)[0][0]),record='EP05 03:19–03:43 visual order only. Both paths use one roadside service mirror in J.'),W)
pp=P/'scripts/main_island.gd';lines=pp.read_text().splitlines();jline=next(r for r in lines if r.strip().startswith('"railmirror":'))
yaw=bonus[0][4:7];f0=put(np.array([origin[0],f(origin)+.035,origin[1]]));aim=put(np.array(f0)+[0,1.65,0]+yaw)
newstr='\t"railmirror": [Vector3('+','.join(map(str,f0))+'), Vector3('+','.join(map(str,aim))+'), 56.0],'
pp.write_text(('\n'.join(lines)+'\n').replace(jline,newstr))
# Cut only the narrow streaks on the old entrance bank; the micro stone
# face uses the same triplanar map as the portal, not an oversized planar UV.
pp=P/'lighting/cove_patina.gdshaderinc'
s=pp.read_text()
if 'curve_bed' not in s:s=s.replace('    if(cove_layer==5) return vec4(pigment,1.);','''    if(cove_layer==5) return vec4(pigment,1.);
    if(cove_layer==1 && pos.x> -239. && pos.x< -201. && pos.y>13. && pos.z>119. && pos.z<151.){
        float curve_bed=(1.-smoothstep(.56,.88,abs(axis.y)))*smoothstep(13.,17.,pos.y);
        if(curve_bed>.005){
            vec4 s=cove_litho(pos,normalize(axis));
            vec4 t=cove_litho(pos*3.13+vec3(.23,.63,.13),normalize(axis));
            float d=(s.r-.56)*.84+.30*(t.r-.54);
            vec3 stone=mix(vec3(.128,.14,.114),vec3(.576,.563,.395),clamp(.46+d,0.,1.));
            vec3 weed=mix(vec3(.049,.135,.047),vec3(.255,.348,.135),t.r);
            return vec4(mix(stone,weed,smoothstep(.2,.6,s.g+.33*(t.g-.4))),curve_bed*.91);
        }
    }''')
pp.write_text(s)
