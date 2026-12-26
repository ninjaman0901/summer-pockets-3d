"""FishingTrack: an original outer-coast walking approach for Bird White Island.
Run from project root: blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/build_fishing_track.py
Uses the existing measured grade and the original 33-point boundary at the
outer shelf. This connective path is a design choice, not source geography.
The project-provided shore-edge Blender mesh utilities are adapted below.
"""
from bisect import bisect_right
from math import exp, sqrt, atan2
from pathlib import Path
import json
from math import cos, sin, pi, tau, hypot, floor
from random import Random
import struct
import bpy
from mathutils import Vector as V

asset = Path("assets/village")
editable = Path("source_blender/village")
name = "FishingTrack"
origin = V((-251., 0., -248.))
rng = Random(138177)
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
        if not (-285 < a[0] < -213 and -313 < a[2] < -185):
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

    def rows_of(label):
        m = next(m for m in j["meshes"] if m["name"]==label)["primitives"][0]
        xyz=read(m["attributes"]["POSITION"],"<3f")
        assert len(xyz)%33==0
        return [xyz[i:i+33] for i in range(0,len(xyz),33)]
    return h,rows_of("IslandRingRoad"),rows_of("JettyLane")

H,road_rows,old = height_sampler()
assert abs(old[-1][16][0]+252)<.001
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


solid, leaf = mat("Village footpath / stone, iron, wood",False), mat("Village footpath / sedges",True)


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




stone = Batch("SplitStone",False,False)
scrub = Batch("Windbreak")
grass = Batch("Sedges",True)
joint = Batch("RainGrille",False,False)
slab = Batch("ShellTrack")
sign = Batch("EnamelTrellis",True,False)
twig = Batch("WillowWood")
collision = Batch("Fieldwalls-colonly",False,False)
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



# Find the nearest painted asphalt edge for any lateral coordinate.
def shoulder(x):
    for a,b in zip(road_rows,road_rows[1:]):
        i,y,z = a[-1]
        k,l,m = b[-1]
        if min(i,k)<=x<=max(i,k) and -220 < z < -195:
            t=(x-i)/(k-i)
            return V((x,y+(l-y)*t,z+(m-z)*t))
    raise ValueError('missing island road edge at %.6f' % x)


stations = [0.]
def flat(p): return V((p[0],0,p[2]))
for a,b in zip(old,old[1:]):
    stations.append(stations[-1]+(flat(a[16])-flat(b[16])).length)
end = stations[-1]

def smooth(x,a,b):
    v=max(0.,min(1.,(x-a)/(b-a)))
    return v*v*(3.-2.*v)


def center(s):
    n=min(len(stations)-2,max(0,bisect_right(stations,s)-1))
    return flat(old[n][16]).lerp(flat(old[n+1][16]),(s-stations[n])/(stations[n+1]-stations[n]))


def course(s):
    f=(center(s+.27)-center(s-.27)).normalized()
    return f,V((f.z,0,-f.x))


def shift(s):
    return (.305*sin(s*.304-.6)+.167*sin(s*.553+.07)+.071*sin(.92*s))*smooth(s,4.3,10.)*smooth(s,end-3.,end-9.3)


def half(s,side=1):
    # Wind breaks, plus irregular grass and stone shoulders, not a golf stripe.
    return (1.01+.109*cos(.551*s-.85*side)+.056*sin(s*1.3+side)+.064*sin(3.58*s-side)
            +.045*cos(6.41*s+side*2.1)+.46*exp(-((s-4.5)/2.52)**2)
            +.13*exp(-((s-25.15)/1.34)**2)-.19*exp(-((s-36.)/2.02)**2))


def at(s,t,loft=0.):
    f,n=course(s)
    p=center(s)+(t+shift(s))*n
    return V((p.x,H(p.x,p.z)+loft,p.z))


def join(x,step,loft):
    p=shoulder(x)
    p.z-=step
    p.y=H(p.x,p.z)+loft
    return p


# Keep all 33 old positions exactly at the end. Everywhere else, embed the
# edges vertically into the grass, and wrap the opening around the road.
lip = old[-1]
dims=[(flat(q)-flat(lip[16])).length/1.7*(-1 if i<16 else 1) for i,q in enumerate(lip)]
edge = [shoulder(-240.39-2.49*t) for t in dims]
rows=[]
steps=486
for j in range(steps+1):
    s=4.94+(end-4.94)*j/steps
    row=[]
    for i,frac in enumerate(dims):
        side=1 if frac>=0 else -1
        rim=abs(frac)
        width=half(s,side)
        unit=frac*(width+.38)
        p=at(s,unit)
        head=smooth(s,12.36,4.94)
        close=smooth(s,end-4.5,end-.9)
        start=edge[i]+V((-.046*j,0.,-.029-j*.178))
        if head:
            p=p.lerp(start,head)
        # Cement sill at the shore end, tapering to fit the actual apron.
        p=p.lerp(V(lip[i])+course(end)[0]*(s-end),close)
        rough=.036+.006*cos(unit*2.)+.003*sin(.49*s)
        p.y=H(p.x,p.z)+rough-(1.-close)*(1.-head)*smooth(rim,.78,1.0)*.057
        p.y=p.y*(1.-.74*head)+.74*head*(H(p.x,p.z)+.046)
        p.y=p.y*(1.-close)+close*(H(p.x,p.z)+.069)
        if j==steps:
            p=V(lip[i])
        assert p.y>H(p.x,p.z)-.04
        fade=smooth(abs(unit)+r(-.11,.115),width-.29,width+.32)
        c=blend((.628,.532,.371),(.513,.422,.276),smooth(rim,.12,.78)+.12*sin(1.72*s+unit*4))
        c=blend(tint(c,r(.934,1.05)),(.211,.379,.099),fade)
        c=blend(c,(.411,.422,.333),smooth(s,7.9,5.17))
        c=blend(c,tint((.56,.554,.495),r(.947,1.045)),smooth(s+.34*cos(frac*7.),end-4.7,end-2.1))
        row.append(slab.put(p,c))
    if rows:
        for k in range(1,len(row)):
            a,b,c,d = rows[-1][k-1],row[k-1],row[k],rows[-1][k]
            for tri in ((a,b,c),(a,c,d)):
                x,y,z = [slab.v[x] for x in tri]
                assert (y-x).cross(z-x).y>0.,(j,k,x,y,z)
                slab.f.append(tri)
    rows.append(row)


def cap_segment(x1,x2,z1,z2,loft,c):
    p = [join(z,s,loft) for s,z in ((x1,z1),(x2,z1),(x2,z2),(x1,z2))]
    joint.quad(p[::-1],c)


# A little storm drain lets the earth path land in the asphalt shoulder.
for i in range(12):
    z0=-242.883+i*.4148
    z1=z0+.4148
    cap_segment(-.024,.545,z0,z1,.066,(.147,.147,.117))
    for m,n in [(-.023,.111),(.438,.544)]:
        cap_segment(m,n,z0+.005,z1-.005,.071,tint((.52,.52,.482),r(.96,1.03)))
    cap_segment(.114,.435,z0+.005,z1-.005,.072,(.057,.07,.068))
    for j in range(5):
        z=z0+.009+j*.0819
        cap_segment(.11,.44,z,z+.039,.079,(.222,.256,.251))
    for m in (.112,.254,.416):
        cap_segment(m,m+.015,z0+.004,z1-.003,.086,(.178,.206,.199))

# A pair of small end cuts, never crossing the 33-point join.
for x0 in (end-1.81,end-.73):
    for i in range(16):
        u=(i-8)*.181
        joint.quad([at(s,t,.083) for s,t in ((x0,u),(x0+.012,u),(x0+.012,u+.181),(x0,u+.181))],(.234,.245,.215))


def oval(batch,p,ax,ay,c,n=12):
    batch.f.append([batch.put(p+ax*cos(i*tau/n)+ay*sin(i*tau/n),c) for i in range(n)])


def sprig(p,size,tone,flower=False):
    v=V((r(-.23,.52),.97,r(-.37,.37)))
    for k in range(rng.randint(5,8)):
        a=r(0,tau)
        tilt=V((cos(a),0,sin(a)))
        across=V((-sin(a),0,cos(a)))*size*r(.042,.102)
        stem=tilt*size*r(.11,.49)
        mid=p+stem+v*size*r(.37,.71)
        tip=mid+stem*.86+up*size*r(.04,.52)
        pigment=tint(tone,r(.83,1.25))
        a,b,c,d,e=[grass.put(a,b) for a,b in [(p-across*.45,tint(pigment,.43)),(p+across*.45,tint(pigment,.48)),(mid+across,pigment),(mid-across,pigment),(tip,tint(pigment,1.22))]]
        grass.f.extend([(a,b,c,d),(d,c,e)])
    if flower:
        spot=p+size*v*1.17
        pipe(grass,[p,spot],[.006,.003],tone,4)
        axis=V((.0,.43,.89))
        rad=min(.048,size*.18)
        x=V((1,0,0))*rad
        z=axis*rad
        for k in range(5):
            a=k*tau/5
            vec=x*cos(a)+z*sin(a)
            oval(grass,spot+vec*.62,vec*.65,(-x*sin(a)+z*cos(a))*.39,flower,5)
        oval(grass,spot+V((0.,.003,-.002)),x*.38,z*.38,(.984,.685,.129),8)

# A few patches, not uniformly sprinkled saturated flowers.
def station(t):
    # Stations are measured along the spline. Group close details beneath
    # the windbreaks but give the sea view a longer, less cluttered cadence.
    return 9.33+(t-6.4)*1.957


for side,patches in [
    (-1,[(6.32,.58),(7.1,.62),(11.01,.51),(15.,1.1),(17.,.7),(18.,.77),(20.6,.65),(22.,.73),(25.,.87),(25.7,.82),(26.7,.78),(32.,.81),(35.,.81),(37.,.69),(38.,.5),(40.,.58),(41.9,.79),(43.2,.5)]),
    (1,[(6.82,.61),(8.,.71),(8.7,.83),(9.7,.72),(12.,.83),(14.,.72),(14.7,.88),(16.3,.76),(18.5,.88),(23.,.72),(27.,.72),(28.,.9),(30.,.7),(31.,.89),(33.,.69),(36.6,.92),(39.8,.84),(40.,.69),(44.,.56)])]:
    for s,rad in patches:
        s=station(s)
        rad*=1.42
        d=side*(half(s,side)+r(.32,.94))
        color=rng.choice([(.161,.411,.072),(.246,.398,.08),(.099,.33,.085),(.278,.41,.067),(.276,.51,.112)])
        flower=rng.choice([(.91,.921,.812),(.733,.626,.959),(.799,.601,.928),(.957,.799,.821)]) if (s<18 or 41<s<51 or s>=74) else False
        for i in range(rng.randint(10,24)):
            t=s+r(-rad,rad)
            w=d+side*r(-rad,rad*1.4)
            if abs(w) < half(t,side)-.06:
                continue
            size=r(.115,.394)*(.75 if abs(w)<1.34 else 1.2)
            sprig(at(t,w,-.03),size,color,flower if i%4==0 else False)


# Shallow surface stones are below shoe height; no collision lips.
for i in range(385):
    s=r(7.15,end-3.5)
    side=rng.choice([-1,1])
    w=(half(s,side)+r(-.24,.31))*side if i%4 else r(-.81,.81)
    rad=r(.017,.083) if i%4 else r(.009,.031)
    p=at(s,w,.034 if abs(w)<half(s,side)-.088 else .008)
    c=tint(rng.choice([(.69,.61,.481),(.51,.432,.281),(.89,.86,.701),(.34,.337,.284)]),r(.91,1.05))
    mass(stone,p,rad,rad*.47,rad*r(.45,1.03),tint(c,.58),c,5,r(0,tau),False)


# Head-height views alternate among an open mouth, a cool lane under the
# trees, a low retaining garden, and an open leap to the sea. Dry stone
# joints are staggered. Each wall has an inset, anchored collision core.
def fieldwall(start,stop,width,side,rise):
    start,stop=station(start),station(stop)
    def offset(s): return side*(width+.125*sin(.65*s)+.14*cos(.84*s))
    layers=3 if rise>.54 else 2
    for k in range(layers):
        s=start+(.223 if k%2 else 0.)
        while s < stop:
            size=min(stop-s,r(.374,.815))
            if size<.052: break
            mid=s+size*.5
            p=at(mid,offset(mid)+r(-.034,.031))
            f,n=course(mid)
            c=tint(rng.choice([(.62,.615,.53),(.507,.535,.475),(.47,.455,.417),(.543,.51,.419),(.61,.567,.483)]),r(.86,1.12))
            h=rise/layers
            mass(stone,p+up*((k+.28)*h),size*.74,h*.843,.227,tint(c,.51),c,7,atan2(f.z,f.x),True)
            if k+1==layers and r(0,1)<.57:
                mass(scrub,p+up*rise*.925,size*.63,r(.055,.127),.246,(.076,.174,.061),(.245,.46,.072),7,atan2(f.z,f.x))
            s+=size
    s=start
    while s<stop:
        t=min(stop,s+1.42)
        f=at(t,offset(t))-at(s,offset(s))
        p=(at(t,offset(t))+at(s,offset(s)))*.5+up*(rise*.39)
        box(collision,p,f.length+.09,rise*1.11,.37,dark,atan2(f.z,f.x))
        s=t


fieldwall(7.3,17.81,2.624,-1,.696)
fieldwall(17.81,19.54,2.624,-1,.418)
fieldwall(24.48,28.73,2.26,1,.49)
fieldwall(31.73,35.55,2.45,1,.54)


def grassbank(s,t,length,spread,high):
    # Reach over, not through, retaining stones. Several silhouettes per bank.
    p=at(s,t)
    f,n=course(s)
    z=atan2(f.z,f.x)
    low=rng.choice([(.041,.17,.094),(.072,.187,.091),(.102,.207,.091)])
    upper=rng.choice([(.225,.439,.103),(.138,.452,.144),(.294,.474,.069),(.269,.471,.096)])
    for i in range(14):
        q=p+f*length*r(-1,1)+n*spread*r(-.9,.9)
        h=high*r(.39,.95)
        q.y=H(q.x,q.z)+h*.30
        mass(scrub,q,r(.39,.79)*length,h,r(.38,.69)*spread,low,tint(upper,r(.85,1.24)),7,z+r(-.25,.16))


for s,t,w,d,h in [(6.83,-3.2,1.15,.799,.48),(9.14,-3.43,1.317,.92,.91),(11.63,-3.78,1.48,.91,.83),
                   (13.32,-3.43,1.35,1.02,.886),(17.05,-3.48,1.37,.92,.654),(17.56,-3.47,.97,.84,.93),
                   (8.34,3.92,1.39,1.145,.69),(9.78,3.18,.93,.973,.31),(12.19,3.66,.752,1.02,.56),
                   (14.34,3.19,1.235,.92,.98),(14.3,4.72,1.134,.76,1.182),(19.61,3.56,.897,.962,.83),
                   (21.36,2.68,.72,1.097,.58),(24.93,3.17,.848,.94,.812),(27.22,3.984,1.728,1.035,.995),
                   (32.82,3.568,1.22,1.08,.787),(34.55,3.41,1.049,.992,.586),(40.51,3.27,.91,1.02,.448),
                   (34.57,-3.12,1.116,.879,.321),(37.49,-2.39,.782,.58,.569),(38.81,-3.346,.89,.91,.477),
                   (41.74,-3.471,.693,1.05,.42),(25.13,-3.18,1.77,1.13,.36)]:
    grassbank(station(s),t,w*1.53,d,h)


def bank_tree(s,t,h,lean,bend):
    f,n=course(s)
    p=at(s,t)
    bark=(.16,.115,.074)
    girth=h*.0404
    nodes=[p-.217*up,p+up*(.079*h)+n*.078,p+up*(.247*h)+n*lean*.22+f*.11,p+up*(.465*h)+n*lean*.86+f*bend*.35,
           p+up*(.662*h)+n*lean+f*bend*.83,p+up*(.817*h)+n*lean*1.24+f*bend]
    pipe(twig,nodes,[girth*1.62,girth*1.23,girth*.911,girth*.723,girth*.435,.058],bark,11,.094)
    pipe(collision,nodes[:4],[girth*1.25,girth*1.11,girth*.849,girth*.65],dark,7)
    for i in range(7):
        a=i*.917
        tip=p+(n*cos(a)+f*sin(a))*r(.42,.88)
        tip.y=H(tip.x,tip.z)
        pipe(twig,[nodes[1],p.lerp(tip,.47)+.111*up,tip-.10*up],[girth*.72,girth*.37,.021],bark,5,.057)
    for i in range(12):
        a=i*tau*.364
        k=(2 if abs(t)>3.15 else 3) if i==0 else 3 if i<6 else (4 if i<10 else 5)
        root=nodes[k]
        rad=h*r(.283,.391)*(1.-(k-3)*.151)
        v=n*cos(a)+f*sin(a)
        cross=f*cos(a)-n*sin(a)
        tip=root+rad*v+n*lean*.37+up*h*r(.127,.207)
        if abs((tip-p).dot(n)+t)<1.715: tip.y=max(tip.y,p.y+3.1)
        mid=root.lerp(tip,.42)+up*r(-.12,.124)+f*r(-.29,.29)
        pipe(twig,[root,mid,mid.lerp(tip,.6)+.15*up,tip],[girth*.47,.064,.046,.022],tint(bark,r(.88,1.3)),6,.11)
        tufts=[tip]
        for sign_ in (-1,1):
            leaf=mid.lerp(tip,.85)+cross*sign_*r(.542,.891)+up*r(-.121,.47)
            pipe(twig,[mid,mid.lerp(leaf,.56)+v*.18,leaf],[.055,.037,.023],bark,5)
            tufts.append(leaf)
        for leaf in tufts:
            size=h*r(.102,.21)
            if abs((leaf-p).dot(n)+t)<1.715: leaf.y=max(leaf.y,p.y+3.30)
            mass(scrub,leaf+up*.167,size*1.47,size*r(.48,.81),size*1.16,
                 (.034,.144,.108),tint((.224,.463,.111),r(.75,1.28)),9,a+r(-.13,.17))
            for j in range(3):
                edge=leaf+(v*r(.48,1.21)+cross*r(-.88,.88))*size+up*r(-.082,.521)
                mass(scrub,edge,size*.647,size*r(.235,.45),size*.533,(.052,.207,.114),tint((.28,.525,.128),r(.75,1.168)),6,a)
            for j in range(18):
                spot=leaf+(v*r(.26,.78)+cross*r(-.57,.57))*size+up*r(.055,.288)
                oval(grass,spot,cross*r(.042,.135),(v+up*r(-1,1))*r(.034,.108),tint((.204,.42,.062),r(.66,1.63)),4)


bank_tree(station(12.64),-3.24,6.41,1.59,.69)
bank_tree(station(18.64),3.27,5.88,-1.922,.69)
bank_tree(station(31.67),3.14,4.77,-1.231,.91)
bank_tree(station(36.54),-3.71,4.96,.64,1.089)

# Hand-painted, sea-green sardine trail marker at the turnoff. This visual
# cue belongs to this walk design; it is not a discovered landmark.
s=station(6.493)
p=at(s,2.41)
f,n=course(s)
f=(f+n*.352).normalized()
n=V((f.z,0,-f.x))
a=atan2(f.z,f.x)
walnut=(.231,.157,.093)
teal=(.056,.293,.307)
cream=(.923,.839,.597)
gold=(1.,.632,.077)
box(collision,p+up*.784,.17,1.78,.17,dark,a)
box(sign,p+up*.762,.142,1.788,.134,walnut,a)
box(sign,p+up*.034,.24,.293,.227,(.32,.31,.265),a)
box(sign,p+up*1.641,.174,.062,.169,(.344,.214,.105),a)
box(sign,p+up*1.249,.15,.48,.984,walnut,a)
box(collision,p+up*1.249,.15,.463,.966,dark,a)
box(sign,p+up*1.51,.205,.066,1.058,(.34,.213,.145),a)
for orientation in [-1,1]:
    mid=p+up*1.252+f*orientation*.087
    box(sign,mid,.018,.419,.932,cream,a)
    mid+=f*orientation*.0137
    box(sign,mid,.01,.396,.909,teal,a)
    mid+=f*orientation*.0123
    front=n*orientation
    for side in [-1,1]:
        for y in [-1,1]:
            oval(sign,mid+front*side*.426+up*y*.172,front*.014,up*.014,(.468,.426,.361),8)
    oval(sign,mid+front*.077+up*.01,front*.186,up*.096,cream,14)
    sign.f.append([sign.put(mid+front*x+up*y,cream) for x,y in [(-.071,.01),(-.187,.106),(-.163,.003),(-.187,-.095)]])
    oval(sign,mid+front*.187+up*.039+f*orientation*.004,front*.024,up*.024,(.103,.203,.241),9)
    oval(sign,mid+front*.191+up*.044+f*orientation*.006,front*.008,up*.008,gold,8)
    oval(sign,mid-front*.3+up*.086,front*.034,up*.034,gold)
    for x,y,r0 in [(.32,.057,.018),(.35,.101,.013),(.379,.07,.011)]:
        oval(sign,mid+front*x+up*y,front*r0,up*r0,cream,9)
    # Small rolling waves.
    for k in range(29):
        def wave(i,y):
            return mid+front*(i*.022-.33)+up*(-.127+.009*sin(i*.551)+y)
        sign.quad([wave(k,.006),wave(k,.014),wave(k+1,.014),wave(k+1,.006)],(.404,.776,.71))


# Bamboo rails trail off into the open grass; the sea view is never fenced.
for start,stop,t in [(21.27,25.16,-2.34),(26.11,29.91,-2.35),(39.7,43.64,2.32)]:
    start,stop=station(start),station(stop)
    prev=None
    bamboo=(.443,.298,.132)
    for j in range(7):
        s=start+(stop-start)*j/6
        root=at(s,t+r(-.055,.055))
        head=root+up*r(.661,.829)+V((r(-.041,.043),0,r(-.039,.057)))
        pipe(twig,[root-up*.136,head],[.053,.052],bamboo,8)
        for u in (.27,.66,.903):
            m=root.lerp(head,u)
            pipe(twig,[m-.011*up,m+.011*up],[.056,.057],tint(bamboo,1.209),8)
        q=root.lerp(head,.817)
        if prev is not None:
            mid=prev.lerp(q,.5)
            pipe(twig,[prev,mid-.071*up,q],[.014,.015,.014],(.621,.535,.347),5)
            for offset in [0.,-.044]:
                a=prev+up*offset
                pipe(twig,[a-.017*up,a+.017*up],[.065,.065],(.222,.205,.129),7)
            box(collision,mid-up*.209,(prev-q).length+.074,.746,.116,dark,atan2(q.z-prev.z,q.x-prev.x))
        prev=q


# The final unfenced segment has no abrupt, bare break. Echo the rock and
# scrub colours while keeping the 3.4 m hardscape approach and view open.
for s,t,w,d,h in [(81.9,3.83,1.047,.751,.477),(86.33,3.158,1.027,.827,.462),
                   (88.,3.5,.814,.684,.589),(91.4,3.41,1.19,.89,.644),
                   (92.41,4.96,1.62,.816,.738),(93.16,3.92,.842,.76,.571),
                   (80.24,-2.974,.851,.81,.289),(85.13,-4.468,1.591,1.487,.405),
                   (90.16,-2.932,1.11,.641,.278),(91.51,-3.656,1.51,.851,.544)]:
    grassbank(s,t,w,d,h)

for s,w in [(78.11,-2.5),(82.87,-3.412),(81.68,2.01),(84.56,2.96),
            (85.3,-1.91),(87.11,-2.33),(89.62,1.923),(91.56,2.152),
            (91.49,-2.471),(92.56,-2.614),(93.604,2.116),(93.866,-2.272)]:
    for j in range(27):
        t=s+r(-.65,.65)
        u=w+r(-.388,.388)
        if t>end-3 and abs(u)<1.77: continue
        sprig(at(t,u,-.027),r(.125,.475),rng.choice([(.136,.331,.051),(.18,.407,.132),(.172,.377,.091)]),
              (.944,.936,.789) if j%6==0 else None)
    for j in range(6):
        t=s+r(-.45,.45)
        u=w+r(-.268,.268)
        foot=at(t,u,-.032)
        tip=foot+V((r(-.17,.09),r(.357,.682),r(-.063,.046)))
        pipe(grass,[foot,tip],[.006,.004],(.359,.463,.162),4)
        pipe(grass,[tip,tip+V((.024,.104,.024)),tip+V((.056,.171,.034))],[.004,.017,.003],(.791,.672,.342),5)
for s,w in [(89.88,2.784),(92.58,2.873),(91.54,-2.357),(93.32,-2.468),(88.467,-3.55)]:
    for j in range(7):
        p=at(s+r(-.532,.532),w+r(-.291,.291))
        q=r(.102,.392)
        mass(stone,p,q,q*.658,q*1.16,(.144,.151,.134),(.621,.614,.501),7,r(0,tau),True)

# Shaded wild hydrangeas at the back of the stone shoulder. Small florets
# grow as clusters from woody stems; no floating petal particles.
def hydrangea(s,w,clumps):
    base=at(s,w,-.03)
    f,n=course(s)
    levels=[(.494,.481,.824),(.467,.527,.883),(.359,.543,.862),
            (.527,.621,.933),(.619,.671,.812),(.752,.606,.867)]
    for j in range(clumps):
        k=j*.389
        q=base+f*r(-.77,.77)+n*r(-.24,.24)
        q.y=H(q.x,q.z)-.036
        tip=q+V((r(-.18,.18),r(.62,.964),r(-.111,.111)))
        pipe(twig,[q,tip],[.012,.005],(.183,.251,.054),5)
        mass(scrub,q.lerp(tip,.48),.338,.37,.339,(.027,.171,.114),(.092,.355,.214),7,k)
        for j_ in range(5):
            v=f*cos(j_*1.9)+n*sin(j_*1.9)
            a=tip-up*r(.075,.342)
            side=v.cross(up)
            b=a+v*r(.181,.316)+up*r(.043,.119)
            pigment=tint((.074,.341,.111),r(.717,1.264))
            grass.quad([a,a.lerp(b,.48)+side*.077,b,a.lerp(b,.53)-side*.084],pigment)
        tint0=rng.choice(levels)
        size=r(.091,.192)
        mass(grass,tip,size*.97,size*.88,size,tint(tint0,.521),tint0,7,k)
        for j_ in range(16):
            c=(j_+.6)/16.
            d=sqrt(1.-c*c)
            a=(j_+.3)*tau*.618
            axis=f*cos(a)+n*sin(a)
            v=axis*d+up*c
            across=v.cross(up).normalized()
            y=across.cross(v)
            dot=tip+v*size*.91
            pigment=tint(tint0,r(.842,1.28))
            for off in range(4):
                x=(across*cos(off*tau/4)+y*sin(off*tau/4))
                oval(grass,dot+x*size*.156,x*size*.187,(x.cross(v))*size*.151,pigment,5)
            oval(grass,dot+v*.002,y*.009,across*.009,(.963,.934,.639),5)


for s,w,num in [(11.83,-2.9,6),(16.771,-3.236,9),(18.32,-3.16,8),(29.12,-2.908,6),
                (30.33,2.575,8),(37.41,2.847,6),(48.94,2.718,5),(51.26,2.803,7)]:
    hydrangea(s,w,num)

# A restrained hue shift keeps the shrubs in the same family as the island.
scrub.c=[(rr*.78,gg*.842,min(1.,bb*1.054),aa) for rr,gg,bb,aa in scrub.c]


for batch in (stone,scrub,grass,joint,slab,sign,twig,collision):
    batch.finish()
    assert all(-274<x<-227 and -296<z<-204 for x,y,z in batch.v),batch.label
bpy.context.scene.name=name
bpy.context.scene["origin"]="Original fishing approach, vertex paint; add (-251,0,-248) in Godot"
bpy.ops.wm.save_as_mainfile(filepath=str((editable/(name+".blend")).resolve()), compress=True)
bpy.ops.export_scene.gltf(filepath=str((asset/(name+".glb")).resolve()),export_format="GLB",export_yup=True,
                          export_vertex_color="MATERIAL",export_animations=False,export_extras=False)
