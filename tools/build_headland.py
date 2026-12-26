"""Build a little windswept turnout on the original HarborRoad, not a second road.
Run from the project root:
    blender -b --python-exit-code 1 -P tools/build_headland.py
Coordinates in this script are Godot metres (X, elevation, Z). Heights are taken
from the shipped GLB triangles, not a copy of a continuous relief function.
"""
from pathlib import Path
import json
from math import cos, sin, pi, tau, exp, hypot, floor, sqrt, atan2
from random import Random
import struct
import bpy
from mathutils import Vector as V

asset = Path("assets/village")
editable = Path("source_blender/village")
name = "C01_Headland"
pad = next(it for it in json.loads((asset / "places.json").read_text()) if it["id"] == name)
origin = V(pad["p"])
assert (origin - V((118, 2.6, 53))).length < .01 and pad["yaw"] == 0, "Re-site the headland first."
rng = Random(719103)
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
        if not (94 < a[0] < 142 and 30 < a[2] < 76):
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

    return h


H = height_sampler()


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


solid, leaf = mat("Cape / mineral, timber and hemp",False), mat("Cape / salt meadow",True)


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


trunk = Batch("Windpine_Limbs")
crown = Batch("Windpine_Sprays")
hedge = Batch("LittoralScrub")
stones = Batch("SaltGranite")
seat = Batch("OceanBench",False,False)
rail = Batch("WeatheredRope")
grass = Batch("BentSedges",True)
bloom = Batch("ShoreDaisies",True)
sand = Batch("WornShellTrack")
collision = Batch("CapeSolids-colonly")
dark = (.04,.04,.04)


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


def granite(x,z,w,h,d,angle,obstacle=True):
    y = H(x,z)
    c = r(.86,1.01)
    mass(stones, (x,y-.06,z), w,h,d,tint((.118,.139,.161),c),tint((.61,.584,.475),c),10,angle,True,obstacle)


# Several shoulders, never a perimeter wall. Leave the southern notch open.
outcrops = [
    (109.3,49.2,.93,.73,.89,.04),(110.5,48.5,.61,.45,.48,.4),
    (112.7,58.7,1.16,.64,.62,1.3),(113.8,59.8,.71,.56,.51,.3),
    (117.6,47.2,1.11,.75,.92,1.1),(116.3,48.2,.72,.48,.48,.8),
    (122.1,43.9,1.27,.97,.87,.7),(124.1,44.5,.83,.6,.91,.8),
    (125.8,61.9,1.45,.77,.79,.45),(123.9,62.6,1.21,.61,.64,-.53),
    (128.2,61.7,1.09,.68,.61,-.61),(129.7,61.45,.84,.7,.57,.3),
    (129.3,55.6,1.01,.7,.61,1.1),(130.5,55.9,.88,.59,.63,-.9),
    (131.3,55.5,1.25,.98,.83,.34),(131.3,60.55,.97,.84,.77,.4),
    (132.6,60.7,1.31,.85,.96,.52),(133.1,60.1,.82,.59,.59,.53),
    (133.3,55.9,1.01,.93,.78,.45),(134,53.5,1.41,.97,.69,1.3),
    (132.8,49.5,1.44,1.35,.96,1.25),(134.2,49.8,.95,.65,.76,.5),
    (128.9,45.8,1.39,.68,.65,.4),(127.5,44.6,.87,.47,.73,.6),
    (126.2,65.8,1.4,.96,1.15,-.16),(125.1,67.8,1.11,1.09,.81,-1.15),
    (127.5,65.5,1.11,.8,.65,-1.02),(128.65,64.7,1.04,.89,.73,-.5)
]
for x,z,w,h,d,a in outcrops:
    granite(x,z,w,h,d,a)
    for _ in range(3):
        u = r(0,tau)
        xx = x+cos(u)*w*r(.9,1.46)
        zz = z+sin(u)*d*r(.9,1.46)
        if xx>126 and 56.6<zz<60: continue
        rad = r(.15,.47)
        granite(xx,zz,rad,rad*r(.35,.65),rad*r(.53,.98),u,rad>.35)


# A maritime pine. Seven sculpted, broken horizontal sprays point inland in the lee.
bark = (.28,.156,.106)
bole = [(118.1,2.48,47.43),(118,2.94,47.52),(117.88,3.74,47.73),(118.06,4.34,47.99),
        (117.52,5.05,48.26),(116.7,5.68,48.37),(116.58,6.52,48.68),(115.65,7.25,48.88),
        (115.25,7.82,49.3),(114.41,8.43,49.64)]
radii = [.65,.4,.34,.32,.29,.235,.19,.144,.088,.026]
pipe(trunk,bole,radii,bark,16,.17)
pipe(collision,bole[:5],radii[:5],dark,9)
for k in range(9):
    a = (k+r(-.28,.28))*tau/9
    v = V((cos(a),0,sin(a)))
    pipe(trunk,[V(bole[1])+v*.18,V(bole[0])+v*.7+up*.21,V(bole[0])+v*r(1,1.78)],[.21,.125,.045],bark,7,.1)
# Parent joint, intermediate elbow, tier centre, breadth, depth.
tier = [
 (3,(119.1,4.94,48.3),(121.24,5.91,49.29),2.05,1.48),
 (4,(117.48,5.38,49.6),(116.86,6.10,51.34),2.26,1.3),
 (4,(117.08,5.44,46.48),(116.3,6.13,45.49),1.92,1.37),
 (5,(115.82,6.03,47.53),(113.91,6.34,47.82),2.34,1.7),
 (6,(117.7,6.94,48.21),(118.59,7.69,46.96),1.89,1.48),
 (6,(116.44,6.86,49.73),(117.41,7.49,50.32),2.14,1.49),
 (7,(114.36,7.12,48.17),(113.02,7.74,48.23),1.97,1.4),
 (8,(114.67,8.04,49.45),(114.12,8.78,49.65),2.09,1.64)
]
for j,q,p,w,d in tier:
    c = V(p)
    t = c-up*.56
    tip = V(q).lerp(t,.71)-up*.15
    pipe(trunk,[bole[j],q,tip,c],[.152,.115,.068,.023],tint(bark,r(.78,1.11)),8,.12)
    base = (.061,.172,.102)
    light = (.183,.402,.107)
    mass(crown,c,w*.9,.68,d*.89,base,light,11)
    for k in range(9):
        a = (k+r(-.23,.23))*tau/9
        q1 = c+V((cos(a)*w*.81,r(-.48,.18),sin(a)*d*.78))
        v = q1.lerp(t,.35) - up*.27
        pipe(trunk,[tip,v,q1],[.065,.043,.017],bark,5)
        tone = tint(light,r(.77,1.27))
        mass(crown,q1,w*r(.35,.62),r(.39,.71),d*r(.46,.73),base,tone,8)
        for i in range(3):
            q2 = q1+V((r(-.48,.48),r(.09,.4),r(-.58,.58)))
            mass(crown,q2,r(.37,.64),r(.25,.5),r(.32,.52),(.069,.177,.109),tint(tone,r(.94,1.33)),6)


# Timber bench turned obliquely to sea. Morticed crosspieces, bolted back,
# ivory endgrain and a weathered blue enamel foot lazily bleaching in the sun.
anchor = V((120.69,2.6,49.52))
rotation = .29
facing = V((cos(rotation),0,sin(rotation)))
across = facing.cross(up)

def at(front,lift,side):
    return anchor+facing*front+up*lift+across*side

oldwood = (.39,.211,.104)
enamel = (.053,.164,.184)
for side in [-.84,.84]:
    box(seat,at(0,.041,side),.74,.14,.25,(.38,.382,.34),rotation)
    for e in [-.194,.194]:
        box(seat,at(e,.25,side),.081,.34,.104,enamel,rotation)
        box(seat,at(e,.117,side),.132,.045,.153,(.091,.15,.154),rotation)
    box(seat,at(0,.393,side),.574,.095,.116,tint(enamel,.81),rotation)
    pipe(seat,[at(-.22,.39,side),at(-.32,.80,side),at(-.345,.919,side)],[.042,.044,.044],enamel,7)
for j in range(4):
    box(seat,at(.073*(2*j-3),.467,0),.133,.064,2.12,tint(oldwood,r(.88,1.17)),rotation)
    for k in [-.84,.84]:
        v=at(.073*(2*j-3),.497,k)
        pipe(seat,[v,v+up*.006],[.013,.013],(.16,.181,.192),7)
    for i in range(3):
        box(seat,at(.073*(2*j-3)+r(-.04,.04),.4997,r(-.61,.61)),.0023,.0014,r(.25,.7),tint(oldwood,r(1.14,1.55)),rotation)
for j in range(2):
    x,h = -.223-.035*j,.735+.143*j
    box(seat,at(x,h,0),.067,.127,2.096,tint(oldwood,1.16-.18*j),rotation)
    for k in [-.84,.84]:
        pipe(seat,[at(x-.043,h,k),at(x+.043,h,k)],[.016,.016],(.142,.145,.145),7)
box(collision,at(0,.231,0),.575,.532,2.115,dark,rotation)
box(collision,at(-.269,.708,0),.14,.455,2.104,dark,rotation)


# Low weathered wooden protection follows the abrupt lip, not the full coast.
# The south opening is deliberately unfenced so a visitor can reach the stones.
posts = [(124.82,44.42),(126.52,46.91),(127.25,49.66),(127.46,52.45),(127.06,55.14)]
feet = [V((x,H(x,z),z)) for x,z in posts]
for i,p in enumerate(feet):
    wood = (.185,.128,.09)
    pipe(rail,[p-up*.11,p+up*.14,p+up*.884,p+up*.927],[.106,.088,.081,.073],wood,10,.055)
    pipe(rail,[p-up*.08,p+up*.115],[.16,.139],(.398,.376,.31),9)
    pipe(rail,[p+up*.735,p+up*.81],[.09,.09],(.148,.168,.154),9)
    pipe(rail,[p+up*.926,p+up*.935],[.068,.064],(.464,.306,.161),10)
    if i>0:
        a = feet[i-1]
        for height,sway in [(.76,.143),(.466,.151)]:
            pts = [a.lerp(p,k/12)+up*(height - sway*sin(k*pi/12)) for k in range(13)]
            pipe(rail,pts,[.022]*13,(.336,.249,.145),6)
        unit = (p-a).normalized()
        center = (p+a)*.5+up*.369
        box(collision,center,.138,.893,(p-a).length+.21,dark,-atan2(unit.x,unit.z))


# A wind-worn arc of shell and dust, with a lighter branch fading to the bench.
def pathz(x):
    t=max(0,min(1,(x-117)/10.3))
    return 52.77 - .35*sin((x-108.1)*.49) + 5.97*(t*t*(3-2*t)) - .63*max(0,min(1,(x-128)/3.4))


def width(x):
    return (.75+.33*exp(-((x-117.6)/2)**2)+.12*sin(x*2.16)+.06*sin(x*3.1))


def trail():
    prev = None
    n = 218
    # Give the path a slight crown at centre, colour it toward the turf at
    # the tips. The last metre dissolves before the natural rock ramp.
    for i in range(n+1):
        x=108.01+i/n*23.91
        fade=min(1,i/8,(n-i)/16)
        width_at_x=width(x)*(.24+.76*fade)
        row=[]
        for u in (-1,-.72,-.50,-.15,.21,.50,.7,1):
            z=pathz(x)+u*width_at_x*r(.91,1.11)
            light = (.517,.465,.292)
            base = blend((.326,.468,.142),(.251,.343,.139),min(1,abs(x-117.)/12.))
            shade = fade*max(0,min(1,(1-abs(u))*1.92))
            row.append(sand.put((x,H(x,z)+.013+.004*shade+.007*max(0,min(1,x-127)),z),tint(blend(base,light,shade),r(.94,1.04))))
        if prev is not None:
            for k in range(1,len(row)):
                sand.f.append((prev[k-1],prev[k],row[k],row[k-1]))
        prev=row
    for i in range(328):
        x=r(108.95,131.0)
        z=pathz(x)+rng.choice([-1,1])*r(.13,1.19)*width(x)
        s=r(.013,.049)
        col=tint((.52,.411,.257),r(.64,1.38))
        idx=[sand.put((x+a*s,H(x+a*s,z+b*s)+.03,z+b*s),col) for a,b in ((-1,0),(.4,.61),(1,-.27),(-.45,-.58))]
        sand.f.append(idx)
trail()


# Layered evergreen salt scrub. Keep one long, open sightline from the bend.
patches = [
 (109.91,49.01,1.3,1.1,.46),(112.43,46.89,2.55,1.8,.99),
 (114.9,44.84,2.15,2.05,1.26),(118.01,44.31,1.87,1.68,.86),
 (116.74,47.27,1.51,1.21,.52),(121.22,44.16,1.6,1.38,.62),
 (126.83,44.3,1.87,1.29,.79),(129.5,49.3,1.27,3.13,.47),
 (130.19,54.6,1.07,1.39,.49),(127.03,62.04,1.57,1.02,.48),
 (120.17,63.49,2.22,1.56,.93),(115.46,61.41,1.88,1.45,.88),
 (113.67,58.94,1.39,1.46,.61),(112.2,57.75,.93,1.08,.37)
]
for a,b,wx,wz,h in patches:
    tone = rng.choice([(.232,.408,.078),(.173,.398,.114),(.101,.265,.087)])
    for k in range(13):
        t = r(0,tau)
        s = sqrt(r(0,1))
        x,z = a+cos(t)*s*wx,b+sin(t)*s*wz
        rad = h*(1.26-.62*s)*r(.7,1.12)
        mass(hedge,(x,H(x,z)+rad*.20,z),rad*r(.91,1.25),rad*.89,rad*r(.81,1.15),(.056,.153,.066),tint(tone,r(.77,1.19)),6)
# Tall curved seed spikes have two bands rather than alpha planes.
def blade(x,z,y,h,yaw,tone,seed):
    v = V((x,y,z))
    dx = V((cos(yaw),0,sin(yaw)))
    dz = V((-sin(yaw),0,cos(yaw)))
    lean = dz*r(.09,.51)+V((-.20,0,.067))
    w = min(.034,h*.105)
    middle = v+(up*.55+lean*.28)*h
    tip = v+(up+lean)*h
    root = tint(tone,.63)
    p = [grass.put(v-dx*w,root),grass.put(v+dx*w,root),
         grass.put(middle+dx*w*.56,tone),grass.put(middle-dx*w*.56,tone),
         grass.put(tip,tint(tone,1.39))]
    grass.f.extend([(p[0],p[1],p[2],p[3]),(p[3],p[2],p[4])])
    if seed:
        tip2=tip+(up+lean)*.142
        strip=V((.007,.002,.023))
        bloom.quad([tip,tip+(tip2-tip)*.51-strip,tip2,tip+(tip2-tip)*.42+strip],(.83,.685,.298))


def daisy(x,z,h,coral):
    root = V((x,H(x,z)-.018,z))
    top = root+V((r(-.064,.048),h,r(-.043,.047)))
    offset = V((0,0,.007))
    bloom.quad([root-offset,root+offset,top+offset,top-offset],(.126,.27,.083))
    face = V((r(-.84,.1),1,r(-.61,.61))).normalized()
    tan=face.cross(V((0,0,1))).normalized()
    side=face.cross(tan)
    radius=r(.038,.076) if not coral else r(.051,.081)
    petals=5 if coral else 7
    tone=(.92,.362,.213) if coral else (.986,.943,.782)
    centre=top+face*.008
    ring=[]
    for i in range(petals):
        a=i*tau/petals
        v = (tan*cos(a)+side*sin(a))*radius
        u = (tan*sin(a)-side*cos(a))*(radius*.36)
        bloom.quad([top,top+v*.70-u,top+v+face*.007,top+v*.70+u],tint(tone,r(.83,1.08)))
        ring.append(bloom.put(centre+v*.34,(.948,.593,.077)))
    bloom.f.append(ring)


# The meadow has a scalloped boundary, never a square cutout or a uniform scatter.
tints = [(.234,.435,.079),(.26,.469,.082),(.383,.546,.11),(.436,.519,.13),(.186,.373,.09)]
for k in range(1690):
    if k<620:
        x = r(109.1,127.95)
        z = pathz(x)+rng.choice([-1,1])*r(.83,2.67)
    else:
        x,z=r(108.1,132.2),r(41.6,65.48)
    if x<110.3 and z>51: continue
    if x<110.2 and z<43.8:continue
    if x>127.7 and 56.1<z<60.36:continue
    if x>129.3 and H(x,z)<.56:continue
    if abs(z-pathz(x))<width(x)*.90:continue
    # No grass through the bench or between front feet.
    if 120.02<x<121.89 and 48.12<z<50.97:continue
    if any(((x-a)/w)**2+((z-b)/d)**2<.79 for a,b,w,d,_ in patches):continue
    if any(((x-a)/w)**2+((z-b)/d)**2<.68 for a,b,w,h,d,_ in outcrops):continue
    zone = .5+.25*(sin(.91*x+.73*z)+cos(1.48*z-.18*x))
    if zone<.33 and r(0,1)<.78:continue
    h=r(.109,.31)*(.66+zone)
    if abs(z-pathz(x))<1.24:h*=.55
    tone=tint(rng.choice(tints),r(1.,1.20))
    for n in range(5):
        xx,zz=x+r(-.084,.084),z+r(-.084,.084)
        blade(xx,zz,H(xx,zz)-.019,h*r(.71,1.27),n*1.25+r(-.4,.4),tone,n==4 and h>.27 and r(0,1)<.52)
    if h>.12 and (r(0,1)<.043 or (1.18<abs(z-pathz(x))<1.91 and r(0,1)<.12)):
        for n in range(1,rng.randint(3,5)):
            daisy(x+r(-.156,.156),z+r(-.15,.15),h+r(.027,.15),k%7==0)


for b in (trunk,crown,hedge,stones,seat,rail,grass,bloom,sand,collision):
    b.finish()

bpy.ops.wm.save_as_mainfile(filepath=str((editable/(name+".blend")).resolve()), compress=True)
bpy.ops.export_scene.gltf(filepath=str((asset/(name+".glb")).resolve()),export_format="GLB",export_yup=True,
                          export_vertex_color="MATERIAL",export_animations=False,export_extras=False)

