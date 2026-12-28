"""Mend the actual port-side gunwale and terminate the sloping bridge *before*
the main deck's end face. The track and woodlots were already spliced; the
fixture is post-forest, pre-boarding repair. Touch no coastal path underneath.
"""
from island_floors import *
from anime_mesh_lib import MeshBuilder
m=GLB(DST.parent/'forest/KamomeCove.glb')
C='KamomeSolids-colonly'; W='TimberWood'; M='MetalTrim';CL='PaintedCloth'
b=MeshBuilder(seed=20261228,col_name=C)
# North timber rail and gunwale. Crop just the two segments around X=-281.2.
# Deck, lower strakes and structural line remain in place.
def retract(group,start,end,center,required,guard):
    p=m.read(group)[start:end]
    assert np.min(np.abs(p[:,0]-center))<.02
    frac=(required-center)/(guard-center)
    selected=np.abs(p[:,0]-center)<.2
    p[selected,0]+=required-center
    rest=p[~selected,2].mean()
    p[selected,2]+=frac*(rest-p[selected,2].mean())
for k,a,b0,j,n in [(W,17170,17202,17250,17282),(M,5136,5160,5184,5208)]:
    retract(k,a,b0,-280.,-282.70,-284.50)
    retract(k,j,n,-280.,-279.61,-276.)
# Footway weld. Original planks are clipped under the guard board; attach
# the side rail anchors to the nearest actual landing instead of hovering.
v=m.read(W)
assert abs(v[16152,1]-3.88)<.002
for p in [v[16150:16154],v[16486:16822],m.read(CL)[188:236]]:
    t=np.clip((p[:,2]-183.)/5.35,0.,1.)
    p[:,2]-=.69*t
    p[:,1]-=.012*t
# Reconstruct the ramp as a single walkable surface, joined at the exact previous
# segment's end and overlaid by a five-board threshold flush with the deck.
def quad(arr,k=C,col='808080'):
    pts=np.array(arr)
    a,p,q=pts[:3];assert np.cross(p-a,q-a)[1]>.0
    b.face(k,col,list(pts))
q=m.read(C)[11532:11556]
r=q[np.isclose(q[:,1],2.415)]
start=np.array([r[np.argmax(r[:,0])],r[np.argmin(r[:,0])]])
end=np.array([[-279.82,3.859,187.76],[-282.58,3.859,187.56]])
flat=np.array([[-279.82,3.85,188.62],[-282.58,3.85,188.62]])
quad([*start,*end[::-1]])
quad([*end,*flat[::-1]])
for i in range(5):
    t=(i+.5)/5
    z=187.565+t
    b.box(W,['8b6643','8d6a4d','75563c'][i%3],(-281.2,3.807,z),(2.77,.144,.196))
for x in [-279.82,-282.58]:
    b.box(W,'5f402c',(x,4.286,187.68),(.102,.946,.10),hit=True)
    b.box(M,'b69147',(x,4.778,187.68),(.14,.056,.14))
# Floor seen from the cliff is a single triangulated curve, while the inherited
# walk mesh used a new rotated cuboid under every segment. Retain each guide
# wall. Replace only the 63 independent wedge caps, with the very same visual
# floor triangles and tangent frames on either side of each station.
import build_kamome_cove as orig
floor=[]
ramps=[]
make=orig.build_ramp_seg
facer=orig.M.face
def remember(*args,**kw):
    if kw.get('add_vis',True)==False:ramps.append(len(orig.M.groups[C][0]))
    return make(*args,**kw)
def catch(k,col,data,*args,**kw):
    if k==orig.ER and col==orig.CAVE_FLOOR and len(data)==4:floor.append(data)
    return facer(k,col,data,*args,**kw)
orig.M.face=catch;orig.build_ramp_seg=remember
orig.build_watertight_sea_cave_and_cove((-310.5,17.8,140.5),orig.load_ground_sampler(),[])
assert len(floor)==3*len(ramps),(len(floor),len(ramps))
base=m.read(C); block=np.array(orig.M.groups[C][0],np.float32)
j=int(np.argmin(np.linalg.norm(base-block[ramps[0]],axis=1)))-ramps[0]
cuts=[]
for q in ramps:
    assert np.allclose(base[q+j:q+j+24],block[q:q+24],rtol=0,atol=.0001)
    cuts.append((q+j,q+j+24))
rev=0
for q in floor:
    vv=np.array(q);vv[:,1]+=.015
    for idx in ((0,1,2),(0,2,3)):
        p,r,t=vv[list(idx)]
        if np.cross(r-p,t-p)[1]<0:
            rev+=1
            r,t=t,r
        b.face(C,'808080',[p,r,t])
print('chamber welded',len(ramps),'gap-free strips; flipped',rev)
# Cabin bulkhead and floor lip inside the furnished aft chamber.
b.colbox((-297.40,5.05,191.5),(.22,2.40,6.22))
b.box(W,'654330',(-297.06,3.718,191.5),(.59,.265,5.81),hit=True)
stitch(m,b,{C:cuts+[(11556,11580)]},'KamomeCove.glb',[W,M,CL])
print('boarding aperture 3.09 m | surface to deck 3.85 m')
if '--install' in sys.argv:
    install(['KamomeCove.glb'])
    for name in ('kamome_route_waypoints.json','kamome_cove_sprays.json'):
        shutil.copyfile(DST.parent/'forest'/name,A/name)
