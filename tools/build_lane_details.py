"""Western hamlet, a small side drain and summer verge. Purely local scenery.

Run Blender 4.3 from the project root:
    blender -b -t 2 --python-exit-code 1 -P tools/build_lane_details.py
The road mesh, terrain and collision are input only. Dimensions in metres.
This is an original composition for nine plots, not an official map.
"""
import struct
import json
from bisect import bisect_right
from pathlib import Path
from math import cos, sin, floor, tau, sqrt, ceil
from random import Random

import bpy
from mathutils import Vector as V

ASSET = Path("assets/village")
ROAD = json.loads((ASSET/"terrain_contract.json").read_text())
LOTS = json.loads((ASSET/"hamlets.json").read_text())[14:23]
assert [it["p"][0] for it in LOTS] == [-343,-351,-359,-367,-345,-353,-361,-369,-377]
assert ROAD["road_widths_m"]["MarketStreet"] == 6.4
ORIGIN = V((-357,4,-12))
Y = V((0,1,0))
rng = Random(664240)
r = rng.uniform

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0


def terrain():
    # Retain only the 50x16m slice of the *existing* terrain under the gardens.
    # Its cells are 2x1m with alternating triangulation, as in island_grid.py.
    raw = (ASSET/"ground.glb").read_bytes()
    n = struct.unpack_from("<I",raw,12)[0]
    data = json.loads(raw[20:20+n])
    ground = next(m for m in data["meshes"] if m["name"] == "IslandGround-col")
    acc = data["accessors"][ground["primitives"][0]["attributes"]["POSITION"]]
    view = data["bufferViews"][acc["bufferView"]]
    assert acc["componentType"] == 5126 and view.get("byteStride",12) == 12
    start = n+28+view.get("byteOffset",0)+acc.get("byteOffset",0)
    values = struct.iter_unpack("<3f",raw[start:start+acc["count"]*12])
    return {(round(x),round(z)):y for x,y,z in values if -388<x<-326 and -21<z<1}


heights = terrain()
def h(x,z):
    a,b = 2*floor(x*.5),floor(z)
    u,v = (x-a)*.5,z-b
    if ((a+790)//2+(b+20)+162) % 2:
        if u+v>1:
            a,b,u,v = a+2,b+1,u-1,v-1
    elif u>v:
        a,u = a+2,u-1
    else:
        b,v = b+1,v-1
    return ((1-abs(u)-abs(v))*heights[a,b]+abs(u)*heights[a+(2 if u>=0 else -2),b]
            +abs(v)*heights[a,b+(1 if v>=0 else -1)])


road = list(reversed(ROAD["trails"]["MarketStreet"]))
road_x = [p[0] for p in road]
def centre(x):
    i=bisect_right(road_x,x)
    a,b=road[i-1],road[i]
    return a[2]+(b[2]-a[2])*(x-a[0])/(b[0]-a[0])


def z_at(x,side,d):
    # Orthogonal distance to gently curving asphalt edge, interpolated in X.
    slope=(centre(x+.43)-centre(x-.43))/.86
    return centre(x)+side*d*sqrt(1+slope*slope)


def point(x,z,dy):
    return V((x,h(x,z)+dy,z))


def verge(x,s,d,dy):
    return point(x,z_at(x,s,d),dy)


def tint(col,fac):
    return tuple(max(.0001,min(.998,v*fac)) for v in col)


def blend(a,b,t):
    t = max(0,min(1,t))
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling=False
    n = m.node_tree.nodes.new("ShaderNodeVertexColor")
    n.layer_name = "Paint"
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    m.node_tree.links.new(n.outputs[0],bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value=.96
    return m


class Brush:
    def __init__(self,name):
        self.name=name
        self.v,self.c,self.f=[],[],[]

    def dot(self,v,c):
        self.v.append(v-ORIGIN)
        self.c.append((*c,1))
        return len(self.v)-1

    def face(self,points,c,top=False):
        if top and (points[1]-points[0]).cross(points[2]-points[0]).y<0:
            points=points[::-1]
        self.f.append([self.dot(p,c) for p in points])

    def band(self,aa,bb):
        for n in range(1,len(aa)):
            self.f.append((aa[n-1],aa[n],bb[n],bb[n-1]))

    def write(self,smooth=False):
        if not self.v: return
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata([(x,-z,y) for x,y,z in self.v],[],self.f)
        mesh.update()
        assert not mesh.validate(verbose=True), self.name
        attr=mesh.color_attributes.new(name="Paint",type="FLOAT_COLOR",domain="POINT")
        mesh.color_attributes.active_color=attr
        attr.data.foreach_set("color",[v for c in self.c for v in c])
        if smooth:
            mesh.polygons.foreach_set("use_smooth",[True]*len(self.f))
        obj=bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat(self.name))
        print("LANE",self.name,len(self.v),"vertices",sum(len(f)-2 for f in self.f),"triangles")


stone=Brush("LaneRunoff")
walk=Brush("EntryStones")
metal=Brush("GrateIron")
leaf=Brush("GateFoliage")
bloom=Brush("SummerPetals")
tree=Brush("GardenBoughs")
wire=Brush("HillWires")
concrete=(.51,.51,.44)
mortar=(.127,.156,.142)
water=(.035,.094,.097)
iron=(.166,.205,.235)


def block(batch,top,c,drop=.09,bevel=.012):
    # Explicit side faces close the sloping paving profile at both ends.
    mid=sum(top,V())/len(top)
    aa=[v+(mid-v).normalized()*bevel for v in top]
    bb=[v-Y*bevel*.6 for v in top]
    cc=[v-Y*drop for v in top]
    batch.face(aa,c,True)
    for i,v in enumerate(aa):
        k=i-1
        batch.face([aa[k],v,bb[i],bb[k]],tint(c,1.08))
        batch.face([bb[k],bb[i],cc[i],cc[k]],tint(c,.48))


def plank(batch,s,x0,x1,a,b,y,c,depth=.07,lip=.01):
    block(batch,[verge(x0,s,a,y),verge(x1,s,a,y),verge(x1,s,b,y),verge(x0,s,b,y)],c,depth,lip)


def channel(s,x0,x1):
    # Only the verge changes: first lip touches the existing gutter at 3.18m,
    # the street centreline and both painted edges remain original.
    x=x0
    while x<x1-.001:
        end = min(x+r(.66,1.12),x1)
        if x1-end<.25: end=x1
        c=tint(concrete,r(.78,1.03))
        section=[
          (3.175,-.025,mortar),(3.175,.061,tint(c,.88)),(3.204,.074,tint(c,1.12)),
          (3.264,.074,c),(3.28,.065,tint(c,.83)),(3.28,.022,mortar),
          (3.318,.022,water),(3.478,.022,tint(water,1.58)),(3.51,.022,mortar),
          (3.51,.087,tint(c,.66)),(3.531,.097,tint(c,1.18)),(3.605,.097,c),
          (3.624,.079,tint(c,.79)),(3.624,-.045,mortar)
        ]
        # Split at half-length to follow the ground on the bend.
        last=None
        for station,tone in [(x,.59),(x+.012,1.),((x+end)*.5,1.),(end-.014,1.),(end,.59)]:
            band=[stone.dot(verge(station,s,d,y),tint(col,tone)) for d,y,col in section]
            if last:
                if s>0: stone.band(last,band)
                else: stone.band(band,last)
            last=band
        x=end
    for end in [x0,x1]:
        plank(stone,s,end-.024,end+.024,3.185,3.617,.086,concrete,.117,.008)


channel(1,-369.6,-337.8)
channel(-1,-380.6,-339.5)


def grate(s,x):
    # Slightly recessed across the culvert, behind the existing white stripe.
    for d in (3.25,3.398,3.503):
        plank(metal,s,x-.294,x+.294,d,d+.025,.091,tint(iron,.52),.045,.002)
    for i in range(9):
        a=x-.285+i*.067
        plank(metal,s,a,a+.035,3.244,3.541,.105,tint(iron,r(.93,1.26)),.028,.003)


def apron(idx,x,s,z,span):
    road_z=z_at(x,s,3.63)
    length=abs(z-road_z)
    n=max(1,round(length/.62))
    tint0=[(.55,.525,.439),(.39,.405,.376),(.49,.442,.356),(.392,.43,.425)][idx%4]
    # A small offset creates a desire line to the door without pointing through
    # the nearest garden wall. The step stones never define a new collider.
    phase=r(-.115,.115)
    def toe(u,f):
        xx=x+u+phase*sin(f*3.14159)
        return point(xx,z_at(xx,s,3.655)*(1-f)+z*f,.041+.014*sin(f*2.67))
    for k in range(n):
        f0=(k+.031)/n;f1=(k+.972)/n
        lo=-span*.5+r(-.06,.06); hi=span*.5+r(-.055,.055)
        split=(hi+lo)/2+r(-.11,.11)
        for a,b in ([(lo,hi)] if (k+idx)%3 else [(lo,split-.016),(split+.016,hi)]):
            block(walk,[toe(a,f0),toe(b,f0),toe(b,f1),toe(a,f1)],tint(tint0,r(.81,1.11)),.105,.025)
    # Set the crossing cap only a few cm above the road surface.
    lo=x-span*.5; hi=x+span*.5
    if idx in (0,2,5,7):
        grate(s,x-.3)
        lo=x+.006
    if hi-lo>.84:
        plank(walk,s,lo,x-.009,3.186,3.632,.105,tint(tint0,.92),.091,.012)
        lo=x+.008
    plank(walk,s,lo,hi,3.186,3.632,.105,tint0,.091,.012)


centres=[]
for idx,lot in enumerate(LOTS):
    side=1 if lot["yaw"]==180 else -1
    x=lot["p"][0]+1.39*side
    centres.append((x,side))
    apron(idx,x,side,lot["p"][2]-2.30*side,[1.23,1.36,1.2,1.58,1.39,1.23,1.38,1.35,1.46][idx])


def stem(batch,p,q,rad,c,n=5):
    axis=(q-p).normalized()
    across=axis.cross(V((0,0,1)) if abs(axis.z)<.92 else Y).normalized()
    side=axis.cross(across)
    a=[]; b=[]
    for j in range(n):
        u=tau*j/n
        v=(across*cos(u)+side*sin(u))*rad
        a.append(batch.dot(p+v,tint(c,.8)))
        b.append(batch.dot(q+v,c))
    batch.band(a+a[:1],b+b[:1])
    batch.f.extend((a[::-1],b))


def rosette(root,size,dark,gold,fan=11):
    # A folded lanceolate with a centre rib; the tips interrupt the silhouette.
    start=r(0,tau)
    for i in range(fan):
        a=start+i*2.4
        axis=V((cos(a),0,sin(a)))
        cross=V((-sin(a),0,cos(a)))
        d=size*r(.63,1.18)
        height=d*(.47+.56*i/fan)
        twig=root+axis*d*.07
        hump=twig+axis*d*.51+Y*(height*.82)
        end=twig+axis*d*.88+Y*(height*r(.47,1.06))
        wing=cross*d*r(.135,.255)
        top=tint(gold,r(.68,1.08))
        middle=blend(dark,top,.51)
        a=leaf.dot(twig,dark)
        b=leaf.dot(hump-wing,middle)
        c=leaf.dot(hump+Y*d*.109,top)
        d=leaf.dot(hump+wing,tint(middle,.84))
        e=leaf.dot(end,blend(middle,top,.54))
        leaf.f.extend([(a,b,c),(a,c,d),(b,e,c),(c,e,d)])


def flowers(p,size,tone):
    # Five florets suggest a larger head, with blue-violet and palest green
    # kept in irregular groups rather than repeated on each plot.
    offset=r(0,tau)
    for i in range(6):
        a=offset+i*tau/5
        axis=V((cos(a),0,sin(a)))
        centre=p if i==5 else p+size*(axis*.61-Y*.26)
        back=(Y if i==5 else (Y*.52+axis)).normalized()
        u=back.cross(V((0,0,-1))).normalized()
        v=back.cross(u)
        c=tint(tone,r(.68,1.12))
        for j in range(4):
            phi=a+j*tau/4
            ray=(u*cos(phi)+v*sin(phi))*size*r(.33,.49)
            wing=back.cross(ray)*.52
            e=centre+ray+back*(.144*size)
            bloom.face([centre,e*.65+centre*.35-wing,e,e*.68+centre*.32+wing],c)
        bloom.face([centre+back*size*.055+size*.119*(u*cos(j*tau/4)+v*sin(j*tau/4)) for j in range(4)],(.979,.934,.673))


def hydrangea(x,z,hue,size):
    root=point(x,z,-.046)
    for i in range(8):
        a=i*2.4
        axis=V((cos(a),0,sin(a)))
        end=root+size*(Y*r(.4,.89)+axis*r(.04,.42))
        stem(tree,root,end,.014,(.113,.19,.066),4)
        rosette(root.lerp(end,.49),size*r(.3,.51),(.016,.058,.044),(.111,.302,.081),8)
        rosette(end-Y*size*.128,size*r(.19,.38),(.024,.111,.085),(.221,.398,.085),6)
        if hue and i%3!=1:
            flowers(end+Y*size*.158,r(.1,.175)*size,hue)


blue=(.236,.48,.926)
lilac=(.528,.408,.735)
cream=(.857,.918,.708)
# Three different groups: street entry, the pair facing the bend, west return.
for x,z,tone,size in [
    (-344.62,-6.99,blue,.79),(-345.25,-6.86,None,.6),(-345.96,-6.91,cream,.51),
    (-354.85,-6.97,None,.91),(-355.55,-7.13,None,.59),
    (-366.96,-6.75,lilac,.63),(-367.52,-6.81,blue,.69),
    (-342.54,-17.29,None,.79),(-343.13,-17.21,None,.64),
    (-350.44,-16.84,cream,.64),(-351.18,-16.97,blue,.88),(-351.88,-17.04,lilac,.71),
    (-358.14,-17.01,None,.77),(-358.85,-17.12,None,.98),(-359.61,-17.22,None,.62),
    (-372.43,-16.99,lilac,.74),(-373.06,-16.8,blue,.77),(-373.81,-16.93,None,.54),
    (-375.95,-17.11,None,.91),(-376.17,-16.51,None,.6)]:
    hydrangea(x,z,tone,size)

# Small rosettes and mixed clumps of verge grass; always leave approach gaps.
for side,x0,x1 in [(1,-369.55,-337.83),(-1,-380.49,-339.54)]:
    for _ in range(114):
        centre_x=r(x0,x1)
        distance=r(3.84,4.68)
        hue=rng.choice([(.231,.389,.084),(.372,.507,.154),(.15,.28,.069),(.156,.385,.121)])
        for j in range(rng.randint(2,6)):
            x=centre_x+r(-.41,.41)
            z=z_at(x,side,distance+r(-.12,.19))
            if side*(z-(-6.44 if side>0 else -17.52))>.0: continue
            if any(s==side and abs(x-u)<1.14 for u,s in centres):continue
            sz=r(.086,.254)
            rosette(point(x,z,-.026),sz,tint(hue,.31),tint(hue,r(.85,1.38)),5)

def eaves_service():
    # Keep the feet of the brackets on the existing porch posts. No free-
    # standing furniture, poles or other obstacles in the shade of the eaves.
    pole=(.29,.31,.285)
    galvanic=(.138,.183,.214)
    ceramic=(.819,.851,.761)
    cable=(.065,.058,.049)
    taps=[]
    for n,(x,height) in enumerate([(-340.44,10.53),(-356.44,10.87),(-369.56,10.14)]):
        a=V((x,6.51,-5.74))
        b=V((x,6.51,-6.494))
        top=V((x,height,-6.494))
        stem(wire,a,b,.052,galvanic,7)
        stem(wire,a-Y*.244,b+Y*.406,.032,galvanic,6)
        stem(wire,b,top,.048,pole,8)
        stem(wire,b+Y*.012,b+Y*.266,.064,galvanic,6)
        stem(wire,b+Y*.62,V((x,6.83,-5.66)),.045,galvanic,6)
        arm=V((0,0,.415))
        stem(wire,top-arm,top+arm,.036,galvanic,6)
        row=[]
        for off in (-.304,.285):
            tap=top+V((0,0,off))
            stem(wire,tap,tap+Y*.153,.026,galvanic,6)
            for i in range(3):
                d=.062+i*.038
                stem(wire,tap+Y*d,tap+Y*(d+.019),.057,ceramic,7)
            row.append(tap+Y*.154)
        row.append(top-Y*.58)
        taps.append(row)
        if n==1:
            # A small white hood over a single lane light, no live light pass.
            q=top-Y*1.2
            front=q+V((0,.17,-.69))
            stem(wire,q,front,.037,galvanic)
            stem(wire,front-Y*.095,front,.041,pole)
            stem(wire,front-Y*.131,front-Y*.082,.203,galvanic,12)
            stem(wire,front-Y*.169,front-Y*.129,.158,ceramic,12)
    for j in range(len(taps)-1):
        for k,(p,q) in enumerate(zip(taps[j],taps[j+1])):
            a=p
            for seg in range(1,15):
                t=seg/14
                b=p.lerp(q,t)-Y*(4*t*(1-t)*(.31+j*.04+k*.041))
                stem(wire,a,b,.012 if k<2 else .019,cable,4)
                a=b

eaves_service()

# Long gutters end back in summer grass, not on a perfect rectangle.
for s,x0 in [(1,-369.6),(1,-337.8),(-1,-380.6),(-1,-339.5)]:
    for _ in range(12):
        x=x0+r(-.25,.27)
        rosette(verge(x,s,r(3.67,4.11),-.025),r(.135,.347),(.051,.154,.052),(.294,.473,.091),6)

for batch in (walk,stone,metal,tree,leaf,bloom,wire):
    batch.write(batch in (tree,leaf))
bpy.ops.wm.save_as_mainfile(filepath=str(Path("source_blender/village/LaneDetails.blend").resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((ASSET/"LaneDetails.glb").resolve()),export_format="GLB",export_yup=True,
                        export_vertex_color="MATERIAL",export_animations=False,export_extras=False)
