"""Bake an original C03/C04 promenade; runs only in Blender, not per launch.
From the project root: blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/build_shore_edge.py
XZ is the island plane, Y is height in metres. Paving clips at the very same
triangle boundaries as the untouched ground collision, not a sampled spline
floating over it. The thin ropes have two short and separate collision runs.
The mesh, colour and branch helpers use this project's C01 authoring conventions.
"""
from pathlib import Path
import json
from math import cos, sin, pi, tau, hypot, floor
from random import Random
import struct
import bpy
from mathutils import Vector as V

asset = Path("assets/village")
editable = Path("source_blender/village")
name = "C034_ShoreEdge"
origin = V((-130.0, 0.0, -225.0))
pads = {row["id"]: row for row in json.loads((asset/"places.json").read_text())}
assert pads["C03_Seahouse"]["p"] == [-144, 2.35, -220] and pads["C04_Breakwater"]["p"] == [-111, 1.45, -232]
rng = Random(351721)
r = rng.uniform
up = V((0,1,0))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0


def height_sampler():
    glb = (asset / "ground.glb").read_bytes()
    n, = struct.unpack_from("<I", glb, 12)
    j = json.loads(glb[20:20+n])
    p = next(m for m in j["meshes"] if m["name"] == "IslandGround-col")["primitives"][0]

    def read(idx, packing):
        a = j["accessors"][idx]
        b = j["bufferViews"][a["bufferView"]]
        start = n + 28 + b.get("byteOffset",0) + a.get("byteOffset",0)
        stride = b.get("byteStride", struct.calcsize(packing))
        return [struct.unpack_from(packing, glb, start + i*stride) for i in range(a["count"])]

    xyz = read(p["attributes"]["POSITION"], "<3f")
    indexes = read(p["indices"], {5125:"<I",5123:"<H"}[j["accessors"][p["indices"]]["componentType"]])
    area = {}
    for i in range(0, len(indexes), 3):
        a,b,c = (xyz[indexes[i+t][0]] for t in range(3))
        if not (-164 < a[0] < -97 and -247 < a[2] < -196):
            continue
        ax,ay,az = a
        bx,by,bz = (t-s for t,s in zip(b,a))
        cx,cy,cz = (t-s for t,s in zip(c,a))
        det = bx*cz - bz*cx
        if abs(det) < .0001:
            continue
        for x in range(floor(min(a[0],b[0],c[0])),floor(max(a[0],b[0],c[0]))+1):
            for z in range(floor(min(a[2],b[2],c[2])),floor(max(a[2],b[2],c[2]))+1):
                area.setdefault((x,z),[]).append((ax,ay,az,bx,by,bz,cx,cy,cz,det))

    def h(x,z):
        for ax,ay,az,bx,by,bz,cx,cy,cz,d in area[floor(x),floor(z)]:
            u = ((x-ax)*cz-(z-az)*cx)/d
            v = ((z-az)*bx-(x-ax)*bz)/d
            if min(u,v,1-u-v) >= -1e-5:
                return ay+by*u+cy*v
        raise ValueError(f"No ground at {(x,z)}")

    # Preserve the Bezier road mesh. Use its real 33-band profile here,
    # rather than fitting another guess to the shoulder of the bend.
    road=next(m for m in j["meshes"] if m["name"]=="BeachRoad")["primitives"][0]
    pos=read(road["attributes"]["POSITION"],"<3f")
    assert len(pos)%33==0 and abs(pos[200*33+16][0]+115)<.05
    return h,[pos[i:i+33] for i in range(0,len(pos),33)]


H,road_rows = height_sampler()


def tint(c, s):
    return tuple(min(1.,max(.001,f*s)) for f in c)


def blend(a,b,t):
    t = min(1.,max(0.,t))
    return tuple(c+(d-c)*t for c,d in zip(a,b))


def mat(label, double_sided):
    m = bpy.data.materials.new(label)
    m.use_nodes = True
    m.use_backface_culling = not double_sided
    v = m.node_tree.nodes.new("ShaderNodeVertexColor")
    v.layer_name = "Pigment"
    p = m.node_tree.nodes.get("Principled BSDF")
    m.node_tree.links.new(v.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = .97
    return m


solid, leaf = mat("South shore / mineral, timber and hemp",False), mat("South shore / bindweed",True)


class Batch:
    def __init__(self, label, double=False, smooth=True):
        self.label,self.smooth,self.material = label,smooth,leaf if double else solid
        self.v,self.c,self.f = [],[],[]

    def put(self, p, color):
        self.v.append(p)
        self.c.append((*color,1.))
        return len(self.v)-1

    def ring(self, first, second):
        for i,a in enumerate(first):
            self.f.append([first[i-1],a,second[i],second[i-1]])

    def quad(self, verts, color):
        self.f.append([self.put(p,color) for p in verts])

    def finish(self):
        me = bpy.data.meshes.new(self.label)
        me.from_pydata([(x-origin.x,origin.z-z,y-origin.y) for x,y,z in self.v],[],self.f)
        me.update()
        assert not me.validate(verbose=True), self.label
        attr = me.color_attributes.new(name="Pigment",type="FLOAT_COLOR",domain="POINT")
        me.color_attributes.active_color = attr
        attr.data.foreach_set("color",[v for c in self.c for v in c])
        if self.smooth:
            me.polygons.foreach_set("use_smooth",[True]*len(self.f))
        ob = bpy.data.objects.new(self.label,me)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(self.material)
        if self is collision:
            ob.display_type = "WIRE"
            ob.hide_render = True
        print(self.label,len(self.v),"vertices,", sum(len(f)-2 for f in self.f),"triangles")



stone = Batch("ShingleStone",False,False)
scrub = Batch("SaltMyrtle")
grass = Batch("SeaBindweed",True)
joint = Batch("EdgesAndSills",False,False)
slab = Batch("CastConcrete",False,False)
rail = Batch("PostAndRope")
collision = Batch("ShorelineRopes-colonly",False,False)
dark = (.03,.03,.03)
def pipe(batch, pts, widths, pigment, n=7, flute=0):
    # Transport the ring basis along a branch; no twists at bends.
    prev = None
    taper = [r(1-flute,1+flute) for _ in range(n)]
    colors = [tint(pigment,r(.78,1.16)) for _ in range(n)]
    points = [V(p) for p in pts]
    for i,(p,w) in enumerate(zip(points,widths)):
        direction = (points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        if i==0:
            axis = V((0,0,1)) if abs(direction.z)<.90 else V((1,0,0))
        axis = (axis - direction*axis.dot(direction)).normalized()
        side = direction.cross(axis)
        ring = [batch.put(p + (axis*cos(k*tau/n)+side*sin(k*tau/n))*w*taper[k],colors[k]) for k in range(n)]
        if prev is None:
            batch.f.append(ring[::-1])
        else:
            batch.ring(prev,ring)
        prev = ring
    batch.f.append(prev)


def box(batch,p,w,h,d,tone,a=0):
    dx,dz = V((cos(a),0,sin(a)))*(.5*w), V((-sin(a),0,cos(a)))*(.5*d)
    dy = up*(.5*h)
    v = [V(p)+u*dx+v*dy+y*dz for y in (-1,1) for v in (-1,1) for u in (-1,1)]
    for f in [(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3)]:
        batch.quad([v[i] for i in f],tone)


def mass(batch,p,w,h,d,low,light,n=9,angle=0,stone=False,solid=False):
    # Irregular lobed caps: narrow undercuts below coastal boulders, flattened shelves in the pine.
    p = V(p)
    rings = [(-.85,.52),(-.23,.96),(.46,1),(.80,.81),(.94,.59)] if stone else [(-.65,.55),(-.27,.94),(.33,1),(.73,.65)]
    lean = V((r(-.18,.18)*w,0,r(-.14,.14)*d))
    edge = []
    for k in range(n):
        a = tau*(k+r(-.19,.19))/n
        x,z = w*cos(a),-d*sin(a)
        edge.append(V((cos(angle)*x-sin(angle)*z,0,sin(angle)*x+cos(angle)*z))*r(.81,1.07))
    pts = [p - h*up]
    faces = []
    col = [low]
    for j,(y,s) in enumerate(rings):
        start = len(pts)
        for k,e in enumerate(edge):
            lift = y+r(-.09,.09)
            pts.append(p+e*s*r(.95,1.05)+up*(h*lift)+lean*lift)
            c = blend(low,light, (.6+lift*.62) if stone else (.33+lift*.85))
            col.append(tint(c,r(.84,1.07) if stone else r(.69,1.18)))
            a,b = start+k,start+(k+1)%n
            if j:
                faces.extend([(a-n,b-n,b),(a-n,b,a)])
            else:
                faces.append((0,b,a))
    top = len(pts)
    pts.append(p+h*up+lean)
    col.append(light)
    for k in range(n):
        faces.append((start+k,start+(k+1)%n,top))
    for target in [batch,collision] if solid else [batch]:
        first = len(target.v)
        for i,v in enumerate(pts):
            target.put(v,col[i])
        target.f.extend(tuple(first+a for a in f) for f in faces)


# At this location the existing vertices are 2 m apart. Clip every paving
# polygon to both directions of each terrain crease before lifting to height;
# even the steep bends on the way down from the road cannot cut the concrete.
def clip(poly,a,b,c):
    out = []
    for p,q in zip(poly[-1:]+poly[:-1],poly):
        d,e = a*p[0]+b*p[1]+c, a*q[0]+b*q[1]+c
        if (d < 0) != (e < 0):
            mix = d/(d-e)
            out.append((p[0]+(q[0]-p[0])*mix,p[1]+(q[1]-p[1])*mix))
        if e >= 0:
            out.append(q)
    return out

def pave(poly,col,lift=.025,batch=slab):
    for x in range(2*floor(min(p[0] for p in poly)/2),2*floor(max(p[0] for p in poly)/2)+1,2):
        for z in range(2*floor(min(p[1] for p in poly)/2),2*floor(max(p[1] for p in poly)/2)+1,2):
            area=poly
            for edge in [(1,0,-x),(-1,0,x+2),(0,1,-z),(0,-1,z+2)]:
                area=clip(area,*edge)
            if len(area)<3:
                continue
            # Test both possible diagonals against exact GLB triangle heights.
            h=H(x+1,z+1)
            l=abs(2*h-H(x,z)-H(x+2,z+2)) < abs(2*h-H(x+2,z)-H(x,z+2))
            diag=(1,-1,z-x) if l else (1,1,-z-x-2)
            for side in (-1,1):
                p=clip(area,*(k*side for k in diag))
                if len(p)<3: continue
                for i in range(2,len(p)):
                    tri=[p[0],p[i-1],p[i]]
                    a,b,c=tri
                    area2=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
                    if abs(area2)<1e-7: continue
                    if area2>0: tri.reverse()
                    batch.f.append(tuple(batch.put((x,H(x,z)+(lift(x,z) if callable(lift) else lift),z),col) for x,z in tri))

def skirt(p,q,top=.025,col=(.288,.295,.260),flip=False):
    # Split the vertical edge at grid lines and both possible terrain
    # creases. This closes grazing views through the thin paving.
    x,z=p
    dx,dz=q[0]-x,q[1]-z
    ts={0.,1.}
    for a,b in [(x,dx),(z,dz),(x+z,dx+dz),(x-z,dx-dz)]:
        if abs(b)<1e-6: continue
        for n in range(floor(min(a,a+b)/2)+1,floor(max(a,a+b)/2)+1):
            t=(2*n-a)/b
            if .00001<t<.99999: ts.add(round(t,6))
    ts=sorted(ts)
    for a,b in zip(ts,ts[1:]):
        if b-a<.00001: continue
        u,v=linear(p,q,a),linear(p,q,b)
        verts=[G(u,-.018),G(v,-.018),G(v,top),G(u,top)]
        joint.quad(verts[::-1] if flip else verts,col)


def bezier(a,b,c,d,t):
    u=1-t
    return tuple(i*u**3+3*j*u*u*t+3*k*u*t*t+l*t**3 for i,j,k,l in zip(a,b,c,d))

def line(s):
    if s<0:
        return -115,-215-s
    if s<12:
        return bezier((-115,-215),(-115,-219.65),(-118.5,-222.8),(-122,-224),s/12)
    if s<24:
        return bezier((-122,-224),(-125.5,-225.2),(-129,-226.3),(-134,-226.6),(s-12)/12)
    return bezier((-134,-226.6),(-136.32,-226.74),(-139.36,-227.2),(-139.36,-224.43),(s-24)/6)

def P(s,w=0):
    # Positive offset goes to the water. The flared mouth stops at, not across,
    # the existing south-side asphalt shoulder.
    x,z=line(s)
    x0,z0=line(s-.001);x1,z1=line(s+.001)
    n=hypot(x1-x0,z1-z0)
    dx,dz=(z0-z1)/n,(x1-x0)/n
    if s<-4: dz=-.069*min(1,(-4-s)/1.5)
    return (x+dx*w,z+dz*w)

def width(s): return 1.47+.29*min(1,max(0,(s+5.5)/9))+.32*max(0,(-s-3.85)/1.65)-.53*min(1,max(0,(s-23)/4))
def G(p,y=0): return V((p[0],H(*p)+y,p[1]))

def linear(p,q,t): return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
def slab_col(s):
    return tint((.478,.479,.440),.99+.039*sin(.86*s)+.016*cos(.4*s))

# Main approach, shoulder seams, a narrow stone drainage run and intermittent
# short cast-iron grates on the inland side.
jointcol=(.121,.146,.144)
def strip(a,b,offsets,c,lift=.025,batch=slab):
    l,r=offsets
    pave([P(a,l(a)),P(b,l(b)),P(b,r(b)),P(a,r(a))],c,lift,batch)

def band(f,w=0):
    return lambda s: f*width(s)+w

# Natural junction with beach access to C04: fill the apron FROM the common
# edge to the breakwater rather than crossing one ribbon over the other.
def pier(t,v):
    j=2+floor(6*v)*.5
    edge=linear(P(j,width(j)),P(j+.5,width(j+.5)),6*v-floor(6*v))
    return bezier(edge,(edge[0]+2.4,edge[1]-1.35),(-109.6-2.8*v,-226.5),(-109.6-2.8*v,-231.48),t)

for i in range(25):
    a,b=i/25,(i+1)/25
    for v,u,c in [(0,.055,(.369,.383,.358)),(.055,.945,slab_col(i//5)),(.945,1,(.369,.383,.358))]:
        cuts=[v]+[j/6 for j in range(1,6) if v<j/6<u]+[u]
        for d,e in zip(cuts,cuts[1:]):
            pave([pier(a,d),pier(b,d),pier(b,e),pier(a,e)],c)
    # Start the first expansion joint one bay after the concrete fork.
    if i%5==0 and i>0:
        pave([pier(a,0),pier(a,1),pier(a+.002,1),pier(a+.002,0)],jointcol,.032,joint)
    skirt(pier(a,0),pier(b,0))
    skirt(pier(a,1),pier(b,1),flip=True)

# The legacy 4.85 m gap on each side of the junction was designed for an
# automotive intersection. Continue the original shoulder, leaving a 4.3 m
# break towards the beach and none on the opposite side. Paint atop the
# original road triangles or the ground, whichever is higher at each cut.
def road_mark(p,q,t,col):
    ax,ay,az=p
    dx,dy,dz=[x-y for x,y in zip(q,p)]
    ex,ey,ez=[x-y for x,y in zip(t,p)]
    det=dx*ez-ex*dz
    def lift(x,z):
        u,v=((x-ax)*ez-(z-az)*ex)/det, ((z-az)*dx-(x-ax)*dz)/det
        return max(.024,ay+dy*u+ey*v-H(x,z))+.006
    pave([(ax,az),q[::2],t[::2]],col,lift,joint)

for i in range(191,211):
    a,b=road_rows[i],road_rows[i+1]
    # Seal any grass colour peeking through from below this precise area.
    pave([a[0][::2],b[0][::2],b[16][::2],a[16][::2]],(.217,.232,.236),.012)
    if not 193<=i<207: continue
    # White lane dash continues at the same eight-metre phase.
    for l,h,tint0 in [(0,1,(.353,.368,.351)),(2,3,(.081,.100,.112)),(6,7,(.776,.761,.664))]:
        for j,k in [(32-h,32-l)]+([(l,h)] if i<197 or i>=203 else []):
            road_mark(a[j],b[j],a[k],tint0)
            road_mark(a[k],b[j],b[k],tint0)
    if 199<=i<203:
        for j in (15,16):
            road_mark(a[j],b[j],a[j+1],(.776,.761,.664))
            road_mark(a[j+1],b[j],b[j+1],(.776,.761,.664))

for i in range(-11,60):
    a,b=i*.5,(i+1)*.5
    c=slab_col(i//5)
    strip(a,b,(band(-1,.31),band(1,-.14)),c)
    strip(a,b,(band(1,-.14),band(1)),(.419,.427,.399))
    strip(a,b,(band(-1),band(-1,.074)),(.414,.400,.366))
    strip(a,b,(band(-1,.074),band(-1,.282)),(.303,.326,.311))
    strip(a,b,(band(-1,.282),band(-1,.31)),jointcol)
    if i%5==0 or i==-11:
        strip(a,a+.022,(band(-1),band(1)),jointcol,.032,joint)
    if i%10==4 and i<50:
        strip(a,b,(band(-1,.074),band(-1,.282)),(.038,.069,.071),.031,joint)
        for j in range(7):
            t=a+.015+j*.073
            strip(t,t+.029,(band(-1,.077),band(-1,.278)),(.19,.195,.18),.037,joint)
    skirt(P(a,-width(a)),P(b,-width(b)),flip=True)
    if b<=2 or a>=5:
        skirt(P(a,width(a)),P(b,width(b)))
    # End the curb before the fork and both sides of the sand exit.
    if (a>=6.5 and b<=13.0) or (a>=16 and b<=23.5):
        strip(a,b,(band(1,-.09),band(1,.26)),(.427,.437,.410),.068,joint)
        for off in [-.09,.26]:
            p,q=P(a,width(a)+off),P(b,width(b)+off)
            skirt(p,q,.068,(.263,.277,.261),off<0)
        if a in [6.5,16.0]:
            skirt(P(a,width(a)-.09),P(a,width(a)+.26),.068)
        if b in [13.0,23.5]:
            skirt(P(b,width(b)-.09),P(b,width(b)+.26),.068,flip=True)

# Two short rail stretches before the ice shop. Both a central beach opening
# and the entire shop frontage remain walkable. A paired post marks each end.
def rope(a,b,sag,bore,col):
    pts=[a.lerp(b,i/9)-up*(sag*(4*i*(9-i)/81)) for i in range(10)]
    pipe(rail,pts,[bore]*10,col,6)

def guard(a,b):
    direction=(b-a);direction.y=0
    side=direction.normalized().cross(up)*.093
    a=a-direction.normalized()*.092;b=b+direction.normalized()*.092
    low=[a-side,a+side,b+side,b-side]
    high=[p+up*.947 for p in low]
    # Top and bottom faces plus four vertical faces, outward on both sides.
    ids=[collision.put(p,dark) for p in low+high]
    for face in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        collision.f.append(tuple(ids[t] for t in face[::-1]))

def woodpost(pos,paired):
    wood=(.063,.055,.049)
    for y,h,radius,colour in [(-.217,.357,.127,(.108,.121,.112)),(.112,.86,.084,wood),
            (.149,.084,.101,(.065,.064,.060)),(.927,.040,.088,(.145,.122,.087)),(.965,.023,.083,(.173,.142,.105))]:
        pipe(rail,[pos+y*up,pos+(y+h)*up],[radius,radius*.99],colour,10,.035)
    for y in (.335,.593,.844):
        pipe(rail,[pos+up*(y-.024),pos+up*(y+.023)],[.092,.091],(.053,.062,.055),11)
    if paired:
        for y in [.27,.758,.786]:
            pipe(rail,[pos+up*y,pos+up*(y+.027)],[.098,.098],(.303,.261,.165),12)

for stations in [[6.75,8.32,10.47,12.88],[16.12,18.58,21.03,23.38]]:
    posts=[]
    for i,s in enumerate(stations):
        p=G(P(s,width(s)+.069),.025)
        woodpost(p,i in (0,3))
        if i in (0,3):
            end=s+(.22 if i==0 else -.22)
            q=G(P(end,width(end)+.069),.025)
            woodpost(q,True)
            for y in (.308,.788):
                pipe(rail,[p+y*up,q+y*up],[.028,.027],(.37,.319,.184),6)
        if posts:
            prev=posts[-1]
            for j,y in enumerate([.335,.593,.844]):
                rope(prev+up*y,p+up*y,.102+.009*j,.0215,(.119,.116,.094))
            guard(prev,p)
        posts.append(p)
    print('ROPE_XYZ', [tuple(round(t,3) for t in p) for p in posts])

# Sand gate, four broad sandy granite lips on the original beach grade.
# Walkable as one short ramp, not four invisible changes in collision.
for i in range(4):
    for j in range(26,32):
        a,b=j*.5,(j+1)*.5
        def sgate(s,r): return P(s,width(s)+r)
        p,q,r0,t=sgate(a,.32*i),sgate(b,.32*i),sgate(b,.32*(i+1)),sgate(a,.32*(i+1))
        pave([p,q,r0,t],tint((.428,.399,.326),1-i*.022),.035)
        pave([linear(p,t,.89),linear(q,r0,.89),r0,t],(.231,.221,.19),.039,joint)
        if j==26: skirt(p,t,.035)
        if j==31: skirt(q,r0,.035,flip=True)
        if i==3: skirt(t,r0,.035)

# Sun bleached joists bridge the parasol stands. All furniture is either within
# the old canopy/bench footprints or at the actual pole with matching collision.
deck=Batch("SeaCedar",False,False)
wood=(.362,.236,.144)
for i in range(22):
    z=-224.319+i*.198
    for j in range(4):
        left=-152.47 if j==0 else -152.47+j*4.235+.41*((i%3)-1)
        right=-135.53 if j==3 else -152.47+(j+1)*4.235+.41*((i%3)-1)
        c=tint(wood,r(.91,1.19))
        box(deck,((left+right)*.5,2.343,z),right-left-.009,.098,.191,c)
        for x in (left+.064,right-.064):
            pipe(deck,[(x,2.391,z),(x,2.395,z)],[.013,.013],(.091,.091,.076),6)
for x in (-152.469,-135.53):
    box(deck,(x,2.28,-222.237),.086,.182,4.395,tint(wood,.74))
box(deck,(-144,2.271,-224.411),16.974,.212,.071,tint(wood,.75))
for x in (-136.68,-151.32):
    z=-222.722
    p=V((x,2.35,z))
    for start,end,rad,c in [(.07,.715,.087,(.108,.078,.052)),(.064,.123,.307,(.123,.118,.089)),(.67,.715,.428,(.224,.117,.062)),(.711,.778,.438,(.421,.259,.142))]:
        pipe(deck,[p+up*start,p+up*end],[rad]*2,c,18)
    pipe(collision,[p-up*.09,p+up*.779],[.438,.438],dark,14)
    for i in (-1,1):
        # Translucency is not needed for a cold melon soda and a coral straw:
        # painted highlights, a porcelain rim, a lip of foam and chipped ice.
        q=p+V((.239*i,.778,.075*i))
        pipe(deck,[q,q+.166*up],[.051,.065],(.083,.344,.218) if i>0 else (.575,.166,.085),11)
        pipe(deck,[q+.143*up,q+.175*up],[.065,.066],(.791,.683,.46),11)
        pipe(deck,[q+.162*up,q+.26*up+V((.052*i,0,0))],[.006,.006],(.657,.073,.032),6)
        for n in range(3):
            box(deck,q+up*.174+V((.027*sin(2*n),0,.026*cos(2*n))),.048,.026,.042,(.59,.727,.74),float(n))
# A salt-tolerant planted bank and a run of water-worn granite on the existing
# interior slope. These are small shoulders, never a synthetic new hill/obstacle.
def plant(x,z,w,h,d):
    p=G((x,z),-.069)
    k=r(.66,1.02)
    mass(scrub,p,w,h,d,(.019,.065,.04),tint((.19,.312,.058),k),9,r(-.42,.42))
    for i in range(6):
        a=i*1.047
        q=p+V((.68*w*cos(a),h*r(.18,.47),.60*d*sin(a)))
        mass(scrub,q,w*r(.29,.54),h*r(.36,.62),d*r(.31,.58),(.018,.069,.043),tint((.175,.351,.065),k*r(.84,1.27)),6,r(0,pi))

def pebble(x,z,radius,height):
    p=G((x,z),-.042)
    mass(stone,p,radius,height,radius*r(.45,.88),(.052,.076,.083),tint((.338,.331,.286),r(.72,1.08)),7,r(-.48,.48),True)
for x,z,w,h,d in [(-123.71,-214.73,1.07,.80,.87),(-124.76,-215.56,1.19,.97,.96),
                   (-125.98,-215.19,1.34,1.15,.99),(-127.65,-214.80,1.58,1.20,1.37),
                   (-129.17,-215.01,1.11,1.11,.95),(-132.20,-216.83,1.48,1.07,1.21),
                   (-134.39,-217.11,.998,.94,.71),(-135.88,-216.83,1.02,.86,1.23),
                   (-137.62,-217.97,.927,.675,.848),(-139.03,-218.58,1.06,.82,.76),
                   (-110.37,-214.56,.83,.73,.84),(-108.87,-213.96,1.10,.93,.87),
                   (-109.40,-212.45,.77,.65,.72),(-118.71,-211.22,.98,.59,.701),
                   (-119.53,-212.26,.889,.87,.84),(-121.23,-212.75,1.16,.812,.96),
                   (-153.73,-221.92,.862,.64,1.46),(-152.42,-219.33,1.32,.92,1.02),
                   (-151.08,-217.96,1.51,1.29,1.12),(-149.95,-216.56,1.21,.81,.84)]:
    plant(x,z,w,h,d)
for x,z in [(-121.65,-214.45),(-122.40,-214.91),(-123.42,-215.52),(-125.07,-216.52),
            (-126.21,-216.71),(-127.01,-216.36),(-131.72,-218.08),(-132.42,-217.93),
            (-133.54,-217.87),(-109.23,-215.0),(-110.3,-215.55),(-118.65,-212.05),
            (-152.05,-220.75),(-152.87,-221.11),(-153.77,-222.81)]:
    pebble(x,z,r(.43,.68),r(.21,.53))
# Narrow leeward patches and drifting bindweed: no row of identical spheres.
def clump(x,z,h,flower=False):
    root=G((x,z),-.02)
    tone=tint(rng.choice([(.221,.325,.088),(.277,.422,.118),(.312,.396,.096),(.214,.352,.108)]),r(.70,1.21))
    for i in range(7):
        a=i*2.41+r(-.26,.26)
        direction=V((cos(a),0,sin(a)))
        c=root+direction*r(.008,.092)
        v=direction.cross(up)*min(.04,h*.107)
        tip=c+direction*h*r(.37,.95)+up*h*r(.38,.97)
        mid=c.lerp(tip,.57)+up*h*.153
        ids=[grass.put(c-v,tint(tone,.40)),grass.put(c+v,tint(tone,.47)),
             grass.put(mid+v,tone),grass.put(mid-v,tone),grass.put(tip,tint(tone,1.26))]
        grass.f.extend([tuple(ids[:4]),(ids[3],ids[2],ids[4])])
    if flower:
        c=root+up*h*.82
        grass.quad((root-V((.006,0,.004)),root+V((.006,0,.004)),c+V((.006,0,.004)),c-V((.006,0,.004))),tone)
        axis=V((r(-.55,.65),1,r(-.8,.08))).normalized()
        side=axis.cross(V((0,0,1))).normalized()
        other=axis.cross(side)
        colour=rng.choice([(.775,.271,.338),(.681,.285,.35),(.843,.664,.518)])
        ring=[]
        for i in range(10):
            a=tau*i/10
            ring.append(grass.put(c+axis*(.047+.008*(i%2))+(side*cos(a)+other*sin(a))*.054,tint(colour,r(.9,1.01))))
        core=grass.put(c,(.77,.65,.32))
        for i in range(10): grass.f.append((core,ring[i-1],ring[i]))

for j in range(74):
    s=r(-4.81,24.22)
    side=-1 if j<50 else 1
    if side>0 and (s<6.4 or 12.63<s<16.40): continue
    scale=r(.10,.31)
    for i in range(rng.randint(5,14)):
        t=s+r(-.74,.74)
        w=side*(width(t)+r(.12 if side<0 else .36,.87))
        x,z=P(t,w)
        clump(x,z,scale*r(.47,1.21),r(0,1)<.13)
for x,z in [(-126,-219.3),(-131,-219.38),(-133.4,-218.16),(-134.43,-221.41),
            (-119.88,-214.78),(-153.37,-223.75),(-119.35,-212.8),(-109.02,-215.76),
            (-125.90,-217.3),(-121.67,-215.92),(-136.94,-218.4),(-151.93,-219.81)]:
    for i in range(24): clump(x+r(-.89,.89),z+r(-.49,.49),r(.129,.362),i%7==0)
for a in [1,6,11,16,21]:
    for i in range(3):
        x,z=P(a+r(-.12,.12),-width(a)+r(.02,.15))
        clump(x,z,r(.12,.21))
# A few shells and low shingle pockets at the tide line only, not on the walk.
for x,z in [(-138.3,-235.4),(-127.1,-232.7),(-149.5,-234.4),(-114.66,-234.33),(-118.55,-231.52)]:
    for i in range(15):
        xx,zz=x+r(-1.33,1.33),z+r(-.67,.67)
        radius=r(.061,.257)
        pebble(xx,zz,radius,radius*r(.446,.787))

for batch in (stone,scrub,grass,joint,slab,rail,deck,collision):
    batch.finish()
    assert all(-156<x<-105 and -239<z<-202 for x,y,z in batch.v),batch.label
bpy.context.scene.name=name
bpy.context.scene["origin"]="Original south promenade, vertex paint; add (-130, 0, -225) in Godot"
bpy.ops.wm.save_as_mainfile(filepath=str((editable/(name+".blend")).resolve()), compress=True)
bpy.ops.export_scene.gltf(filepath=str((asset/(name+".glb")).resolve()),export_format="GLB",export_yup=True,
                          export_vertex_color="MATERIAL",export_animations=False,export_extras=False)
