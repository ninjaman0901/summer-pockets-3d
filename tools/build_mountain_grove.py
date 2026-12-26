"""MountainGrove | original shaded woodland, spring and summit tree.
Run from the project root, after the mountain terrain:
  blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/build_mountain_grove.py

All branch and rock positions are in metres in the walkable island's XYZ.
Transported branch and mesh utilities adapted from this project's FishingTrack.
This short connecting walk is an interpretation, not a claim of canonical geography.
No captured textures, film frames or game files are used.
"""
from bisect import bisect_right
from math import atan2, cos, sin, pi, tau, sqrt, hypot
import json
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector as V
sys.path.insert(0, str(Path("tools").resolve()))
from mountain_sampler import ground as H

asset = Path("assets/village")
editable = Path("source_blender/village")
name = "MountainGrove"
origin = V((-146., 0., 130.))
rng = Random(242073)
r = rng.uniform
up = V((0,1,0))
X = V((1,0,0))
Z = V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
grade=json.loads((asset/"mountain_route.json").read_text())
road=[V(p) for p in grade["centerline"]]
stations=grade["stations_m"]
features={"trees":[], "eyes":{}}

def flat(v):
    return V((v.x,0,v.z))

def numbers(v):
    return [round(f,5) for f in v]

def floor_at(v, dy=0):
    return V((v.x,H(v.x,v.z)+dy,v.z))

def lane(s):
    j=max(1,min(bisect_right(stations,s),len(road)-1))
    alpha=(s-stations[j-1])/(stations[j]-stations[j-1])
    p=road[j-1].lerp(road[j],min(1,max(0,alpha)))
    tangent=flat(road[min(j+1,len(road)-1)]-road[max(j-2,0)]).normalized()
    return p,tangent,tangent.cross(up)

def at(s,side=0,dy=0):
    v,_,d=lane(s)
    return floor_at(v+d*side,dy)

def distance(p):
    return sqrt(min((float(p.x)-x)**2+(float(p.z)-z)**2 for x,_,z in road))

def eye(label,feet,target):
    features["eyes"][label]=[*numbers(feet),*numbers(target)]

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


solid, leaf = mat("Mountain grove / summer growth and grey stone",False), mat("Mountain grove / leaf sprays",True)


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
    # Irregular lobed caps for stone, shrubs and the core of the canopy.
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




# Keep the smaller, short-range brushes independent from the skyline.
body=Batch("OldFork")
crown=Batch("CitronCrown")
bloom=Batch("CitronSprays",True)
shrine=Batch("StoneAlcove",False,False)
offerings=Batch("PebbleOffering")
wood=Batch("TrailWood")
canopy=Batch("ForestCover")
fringe=Batch("HedgeSprays",True)
bush=Batch("LayeredHedge")
stone=Batch("MossStone",False,False)
boxwood=Batch("NestHouse",False,False)
fronds=Batch("SwordGrass",True)
water=Batch("Runnel",True)
collision=Batch("GroveSolids-colonly",False,False)
bark=(.165,.134,.109)
dark=(.056,.055,.061)

def compass(a):
    return X*cos(a)+Z*sin(a)

def leaf(batch,a,v,side,pigment):
    # A tapered two-triangle leaf silhouette. Both sides are visible.
    tip=a+v
    q=a.lerp(tip,.47)
    start=batch.put(a,tint(pigment,.53))
    left=batch.put(q-side,tint(pigment,.9))
    end=batch.put(tip,tint(pigment,1.12))
    right=batch.put(q+side,tint(pigment,.78))
    batch.f.extend(((start,left,end),(start,end,right)))

def spray(batch,p,direction,pigment,size):
    # Set a handful of scissor-cut brush ends into the outline of a darker mass.
    d=direction.normalized()
    n=d.cross(up).normalized()
    k=n.cross(d).normalized()
    u=r(-1.03,1.03)
    b=n*cos(u)+k*sin(u)
    for j in (-1.13,-.65,0,.7,1.1):
        tilt=d*cos(j)+b*sin(j)
        base=p+d*size*(.24-.23*abs(j))
        side=(b*cos(j)-d*sin(j))*.27*size
        leaf(batch,base,(tilt+k*r(-.61,.37))*size*r(.68,1.15),side,tint(pigment,r(.77,1.25)))

def bough(batch,p,w,h,d,tone,detail=1):
    # Ceiling of connected, asymmetrical cloud forms. Edge shoots break up
    # silhouettes without an alpha-sort or a billboard-tracking camera.
    low=blend((.011,.061,.053),tint(tone,.32),.47)
    mass(batch,p,w,h,d,low,tone,n=7 if detail<2 else 10)
    k=r(0,6.28)
    if detail:
        spray_batch=bloom if batch is crown else fringe
        for i in range((3,6,10)[detail-1]):
            a=k+i*2.40
            lift=r(-.62,.51)
            offset=V((w*cos(a),0,d*sin(a)))*(.748-.322*abs(lift))+up*h*lift*.807
            size=max(.084,min(.41,min(w,d)*.265))
            spray(spray_batch,p+offset,compass(a)+up*lift,
                  tint(blend(low,tone,.49+.5*lift),r(.93,1.21)),size)

def tuft(p,scale,bright=False):
    # Sword-shaped ground leaves, spreading, not billboards.
    start=r(0,tau)
    tone=(.29,.483,.048) if bright else (.05,.254,.088)
    for j in range(8):
        angle=start+j*2.401
        n=compass(angle)
        height=r(.42,1.21)
        a=p+n*scale*r(.011,.137)
        v=up*height+n*(1.2-.6*height)*r(.47,1.12)
        mid=a+(v*.49+up*.187)*scale
        side=n.cross(up)*scale*r(.039,.105)
        pigment=tint(tone,r(.7,1.28))
        j0=fronds.put(a,tint(pigment,.3))
        j1=fronds.put(mid+side,tint(pigment,.78))
        j2=fronds.put(a+v*scale,pigment)
        j3=fronds.put(mid-side,tint(pigment,.96))
        fronds.f.extend(((j0,j1,j3),(j3,j1,j2)))

def wildflowers(p):
    # Tiny sprays of white, five-petal blossom in the outlying crown only.
    a=r(0,6)
    for j in range(6):
        n=(compass(a+j*2.4)+up*r(-.51,.69)).normalized()
        u=n.cross(up).normalized()
        v=n.cross(u)
        q=p+n*r(.064,.161)
        size=r(.045,.080)
        col=tint((.87,.95,.96),r(.81,1.12))
        for k in range(5):
            c,s=cos(k*tau/5+a),sin(k*tau/5+a)
            direction=u*c + v*s
            side=(-u*s + v*c)*size*.388
            petal=q+direction*size+n*size*.3
            bloom.quad([q,petal.lerp(q,.28)-side,petal,petal.lerp(q,.28)+side],col)
        bloom.quad([q+v*.02,q+u*.02,q-v*.02,q-u*.02],(.94,.68,.17))

def roots(batch,p,w,count):
    for i in range(count):
        v=compass(tau*(i+r(-.34,.34))/count)
        n=v.cross(up)
        b=floor_at(p+v*w*r(1.28,1.71),w*.068)
        c=floor_at(p+v*w*r(2.02,2.76)+n*r(-.22,.32)*w,-.021)
        d=floor_at(c+v*r(.52,1.19)*w,-w*.087)
        pipe(batch,[p+v*w*.52+up*w*1.6,b,c,d],[w*.31,w*.236,w*.092,.012],tint(bark,r(.68,.96)),7,.17)

def register(label,p,w,h):
    features["trees"].append({"id":label,"p":numbers(p),"radius":round(w,4),"h":round(h,4)})

def old_crown(p):
    # The stem divides relatively low. Two arms carry the wide, flattened
    # roof; keep an intentionally lower, longer branch on camera right.
    register("OldCrown",p,.524,9.7)
    def T(right,high,depth=0):
        return p+Z*right+up*high+X*depth
    stem=[T(0,-.61),T(0,.02),T(.013,.71),T(.086,1.72,-.034),
          T(.021,2.51,-.039),T(-.03,3.19,.042),T(-.116,3.61,.09)]
    widths=[.74,.696,.482,.409,.415,.458,.32]
    pipe(body,stem,widths,bark,18,.146)
    pipe(collision,stem[0:6:2]+[stem[-1]],[.74,.523,.432,.34],dark,12)
    roots(body,p,.582,8)
    # Structural forks are drawn deliberately rather than made by rotating
    # one complete tree. Coordinates are right, up, back from the spectator.
    arms=[
        ([(-.06,3.08,0),(-.82,4.27,-.07),(-1.58,5.03,-.22),(-2.66,5.64,-.43),(-3.15,6.55,-.38),(-3.63,6.81,-.29)],[.37,.313,.224,.187,.1,.048]),
        ([(.0,3.03,.021),(.55,3.88,.13),(1.34,4.87,.39),(1.71,5.7,.7),(1.78,6.57,1.18),(2.22,7.26,1.53)],[.33,.31,.266,.195,.139,.048]),
        ([(.76,4.21,.22),(1.48,4.51,-.02),(2.49,4.54,-.28),(3.51,4.88,-.7),(4.94,5.1,-.64),(6.23,5.54,-.85)],[.191,.198,.171,.126,.082,.039]),
        ([(-.16,3.53,.11),(-.31,4.46,.7),(-.68,5.31,1.24),(-1.01,5.78,2.38),(-.95,6.55,3.18)],[.252,.203,.167,.121,.051]),
        ([(-.68,4.10,-.09),(-.76,4.88,-.94),(-.58,5.73,-1.81),(-.84,6.05,-2.84),(-1.42,6.51,-3.68)],[.23,.179,.143,.073,.041]),
        ([(1.1,4.43,.29),(1.92,4.78,1.7),(2.45,5.46,2.24),(3.58,5.88,3.38)],[.173,.152,.103,.046]),
        ([(-1.58,5.03,-.22),(-2.67,5.11,.79),(-3.73,5.62,1.19),(-4.76,5.59,1.61),(-5.74,6.02,1.92)],[.163,.14,.114,.068,.031]),
        ([(1.34,4.87,.39),(1.6,5.48,-.58),(2.61,6.07,-1.79),(3.14,6.26,-3.13)],[.144,.12,.078,.032]),
        ([(-.82,4.27,-.07),(-.63,5.52,.14),(-.81,6.84,.18),(-.43,7.99,.3)],[.173,.152,.103,.046]),
    ]
    for arm,ww in arms:
        points=[T(*q) for q in arm]
        pipe(body,points,ww,tint(bark,r(.743,1.12)),11,.12)
        for k in (2,3,len(arm)-1):
            base=points[k].lerp(points[k-1],r(.04,.43))
            v=compass(r(0,tau))
            tip=points[k]+v*r(.62,1.721)+up*r(.921,1.758)
            bend=base.lerp(tip,.5)+v*.28-up*.236
            pipe(body,[base,bend,tip],[.087,.056,.014],tint(bark,.78),7)
            end=bend+(v.cross(up)+v*.43)*r(.54,1.163)+up*.821
            pipe(body,[bend,bend.lerp(end,.6)+up*.151,end],[.044,.027,.011],tint(bark,.87),6)
            bough(crown,tip+up*.34,r(.92,1.55),r(.52,1.03),r(.85,1.47),tint((.117,.381,.081),r(.77,1.13)),3)
            bough(crown,end+up*.212,.79,.46,.871,(.112,.311,.058),2)
    # Upper skylit layer followed by broken, gently dipping margins.
    for i in range(13):
        a=i*2.4
        p0=T(cos(a)*2.72,8.21+r(-.46,.348),sin(a)*2.27)
        if i==0:p0=T(-.67,8.593,-.21)
        bough(crown,p0,r(1.642,2.55),r(.873,1.46),r(1.53,2.45),tint((.226,.462,.073),r(.743,1.2)),2)
    for i in range(25):
        a=i*2.4
        d=compass(a)
        p0=T(sin(a)*5.47,6.55+r(-.49,.5)-sin(a)*.42,cos(a)*4.62)
        bough(crown,p0,r(1.52,2.14),r(.81,1.24),r(1.69,2.32),tint((.138,.403,.068),r(.79,1.27)),3)
        for j in range(3):
            h=r(-.651,.36)
            pos=p0+d*r(1.033,1.847)+d.cross(up)*r(-.87,.87)+up*h
            bough(crown,pos,r(.54,1.38),r(.4,.87),r(.53,1.2),tint((.099,.317,.066),r(.76,1.16)),2)
            if (i+j)%4==0:
                wildflowers(pos+d*.583-up*.128)
    # Tuck these into the lower branches. Dedicated seed here keeps
    # trail planting invariant under summit-only blossom edits.
    state=rng.getstate()
    for right,high,back in [(-3.06,5.79,-.66),(-1.64,5.79,-1.31),(-.61,5.73,-1.87),
                            (1.92,5.23,-1.08),(3.71,5.04,-1.18),(5.06,5.46,-.93)]:
        q=T(right,high,back)
        bough(crown,q,.79,.48,.81,(.133,.311,.076),2)
        wildflowers(q-X*.61-up*.247)
    rng.setstate(state)

def altar(p):
    # Low stone shelter: a hollow dark recess, a shallow step, irregularly
    # worn supports, and a line of pale pebbles under an overhanging lid.
    lichen=(.314,.371,.331)
    darkstone=(.172,.223,.211)
    def slab(pos,w,h,d,color,solid=True):
        for batch in [shrine,collision] if solid else [shrine]:
            # Hand-cut clipped corners; slight bevel on cap and plinth.
            prev=None
            for dh,ds in ((-.5,.017),(-.5+.018/h,0),(.5-.018/h,0),(.5,.02)):
                x,z=w*.5-ds,d*.5-ds
                b=min(w*.21,d*.21,.052)
                ring=[batch.put(pos+V((u,dh*h,v)),tint(color,.78+.47*dh)) for u,v in 
                      ((-x,-z+b),(-x,z-b),(-x+b,z),(x-b,z),(x,z-b),(x,-z+b),(x-b,-z),(-x+b,-z))]
                if prev is not None:batch.ring(prev,ring)
                else:batch.f.append(ring[::-1])
                prev=ring
            batch.f.append(prev)
    slab(p-X*.285+up*.053,.912,.171,1.77,lichen)
    slab(p+up*.207,.622,.159,1.596,darkstone)
    slab(p+up*.304,.68,.082,1.62,lichen,False)
    slab(p+X*.206+up*.582,.143,.588,1.336,(.045,.066,.071),False)
    for sign in (-1,1):
        q=p+Z*.66*sign
        slab(q+up*.586,.49,.647,.227,tint(lichen,.871))
        slab(q+up*.892,.554,.085,.282,lichen,False)
    slab(p+up*.982,.819,.152,1.836,tint(lichen,1.21))
    slab(p+up*.858,.688,.09,1.702,darkstone,False)
    # Rear collision only as far as the back wall; niche stays hollow.
    box(collision,p+X*.206+up*.582,.143,.588,1.336,darkstone)
    for j in range(-2,3):
        q=p-X*r(.049,.112)+Z*(j*.211+r(-.024,.024))+up*.353
        pale=tint((.582,.611,.492),r(.81,1.09))
        size=r(.105,.143)
        mass(offerings,q+up*(size*.83),.09,size,.092,tint(pale,.564),pale,9)
        mass(offerings,q+up*(size*1.83),.07,.077,.073,tint(pale,.68),pale,9)
        mass(offerings,q-X*.09+up*.018,.028,.022,.032,tint(darkstone,.67),lichen,7)
    features["alcove"]=numbers(p)


def nest(base,forward,w):
    # Local front faces both the road and the approaching observer. Two
    # actual straps round the stem hold the backboard. Boards meet below a
    # pair of pitched eaves, with an open entrance, inner wall and perch.
    center=base+up*2.405
    side=up.cross(forward).normalized()
    angle=atan2(side.z,side.x)
    center+=forward*(w+.188)
    def local(x,y,z):
        return center+side*x+up*y+forward*z
    def panel(x,y,z,b,h,t,c):
        box(boxwood,local(x,y,z),b,h,t,c,angle)
    outline=(.078,.049,.033)
    teak=(.258,.142,.088)
    rail=(.083,.076,.066)
    board=(.193,.117,.063)
    # Backboard, inlaid seams, blackened bands, and a visible, bevelled lip.
    panel(0,.078,-.203,.246,.89,.041,outline)
    panel(0,.064,-.226,.18,.92,.033,board)
    for y in (-.251,.386):
        foot=base+up*(2.405+y)
        pipe(boxwood,[foot-up*.021,foot+up*.021],[w+.018]*2,(.032,.032,.027),36)
        panel(0,y,-.219,.286,.036,.076,rail)
    panel(0,-.241,.005,.523,.036,.453,teak)
    panel(0,-.011,-.17,.473,.45,.023,(.026,.016,.013))
    for i in (-1,1):
        for j in range(4):
            panel(.229*i,-.006,-.131+.087*j,.022,.436,.084,tint(board,r(.79,1.22)))
    # Lower planking and pilasters, upper central panel with a real round hole.
    for j in range(-2,3):
        panel(.096*j,-.124,.172,.093,.208,.032,tint(teak,r(.87,1.06)))
    for j in (-2,-1,1,2):
        panel(.069*j+(.065 if j>0 else -.065),.113,.172,.068,.258,.032,tint(board,r(.84,1.14)))
    # Radial annulus outer boundary mapped to a square. The dark panel .04m
    # behind is visible through the opening, not a disk painted on the wood.
    panel(0,.091,.092,.28,.229,.018,(.008,.009,.011))
    for i in range(32):
        pts=[]
        for k in (i,i+1):
            a=(k-.5)*tau/32
            ux,uy=cos(a),sin(a)
            d=min(.101/max(.000001,abs(ux)), .102/max(.000001,abs(uy)))
            pts.append([local(ux*.059,.092+uy*.059,.189),
                        local(ux*d,.092+uy*d,.189),local(ux*.059,.092+uy*.059,.156)])
        a,b=pts
        boxwood.quad([a[0],a[1],b[1],b[0]],teak)
        boxwood.quad([a[0],b[0],b[2],a[2]],outline)
    panel(0,.219,.172,.207,.056,.032,teak)
    panel(0,-.016,.172,.208,.023,.032,teak)
    # Lap-board gables, ridge cap, eave trim. A few brass nails.
    for z in (-.158,.166):
        a=local(-.246,.236,z)
        b=local(.246,.236,z)
        e=local(0,.424,z)
        boxwood.f.append([boxwood.put(t,tint(board,1.06)) for t in ((a,b,e) if z>0 else (a,e,b))])
    panel(0,.217,.202,.512,.046,.028,outline)
    for sign in (-1,1):
        def roof(z,length,height,tone):
            a=local(.001*sign,.431+height,z)
            b=local(.343*sign,.171+height,z)
            u=(b-a).normalized()
            v=forward*length*.5
            n=V((-u.y*side.x*sign,.805,-u.y*side.z*sign)).normalized()*.031
            q=[a-v,b-v,b+v,a+v]
            if sign<0:q=q[::-1]
            boxwood.quad([t+n for t in reversed(q)],tone)
            boxwood.quad(q,tint(tone,.55))
            for i in range(4):
                boxwood.quad([q[i-1],q[i-1]+n,q[i]+n,q[i]],tint(tone,.79))
        roof(.015,.537,0.,(.59,.515,.341))
        roof(.289,.039,-.006,(.499,.387,.254))
        for y in (-.196,.093,.21):
            pipe(boxwood,[local(.207*sign,y,.18),local(.207*sign,y,.223)],[.008,.007],rail,7)
    pipe(boxwood,[local(0,.446,-.273),local(0,.446,.318)],[.024,.024],(.465,.361,.201),8)
    pipe(boxwood,[local(0,-.061,.165),local(0,-.061,.329)],[.015,.013],(.51,.341,.151),10)
    # Box itself is above head level and integrated into the tree profile.
    box(collision,center+up*.026,.47,.53,.371,outline,angle)
    features["nest"]=numbers(local(0,.092,.189))
    return local(0,.092,.189)

def trail_tree(s,d,h,w,label):
    p=at(s,d)
    a,f,n=lane(s)
    forward=-n if d>0 else n
    assert distance(p)>2.21+w, (label,p,distance(p))
    register(label,p,w,h)
    # Lean away from the path near the roots, turn back into it high above.
    v=compass(r(0,tau))
    split=p+up*(h*r(.37,.48))+v*r(.071,.38)
    if label=="Fork":
        split=p+up*1.76+v*.079
    if label=="NestBox":
        split=p+up*3.21
    stem=[p-up*.67,p,p+up*.516,p.lerp(split,.64),split]
    span=[1.59*w,1.45*w,w,w*.89,w*.88]
    if label=="NestBox":
        span=[1.49*w,1.4*w,w,w,w]
    tint0=tint(bark,r(.7,1.25))
    pipe(wood,stem,span,tint0,14 if label in ["Fork","NestBox"] else 9,.094 if label!="NestBox" else .025)
    pipe(collision,stem,span,dark,9)
    roots(wood,p,w*1.38,6 if label in ["Fork","NestBox"] else 3)
    if label=="NestBox":
        aperture=nest(p,(forward-f*.676).normalized(),w)
        eye("nest",at(s-1.86,.72),aperture)
        eye("fork",at(s-5.89,-.41),p-forward*.22+up*2.46)
    # Bias crowns to lean back above the path, leaving alternate glimpses of sky.
    hue=r(0,1)
    leaf_tone=blend((.063,.258,.08),(.207,.39,.044),hue)
    tip=split+flat(v)*r(.15,.92)+forward*r(.18,.54)+up*(h+p.y-split.y)*.817
    size=r(.86,1.23)*h*.163
    pipe(wood,[split,split.lerp(tip,.56)+v*.21,tip],[w*.73,w*.43,.053],tint0,8,.117)
    bough(canopy,tip,size*1.29,size,size*1.33,leaf_tone,1)
    for j in range(5 if h>6 else 3):
        v=compass(2.4*j+.18*s)
        if label=="Fork" and j<2:
            v=f if j==0 else -f
        offset=r(.09,.71)
        if label=="Fork" and j<2:
            offset=0
        b=split.lerp(tip,offset*.49)
        tip0=tip+v*r(.191,.324)*h+forward*.48+up*r(-.278,.124)*h
        tip0.y=max(tip0.y,p.y+3.91,b.y+1.32)
        bend=v.cross(up)*sin(s*2.1+j*.58)
        middle=b.lerp(tip0,.51)+v*r(.07,.21)-up*r(.064,.24)+bend*.263
        # Bend the thick primary arm, and keep it distinctly separate from
        # a slender lateral. Avoid a straight triangulated brace silhouette.
        rise=b.lerp(middle,.56)+up*.107-bend*.127
        curve=middle.lerp(tip0,.57)+bend*.147-up*.062
        # An accent V stands next to the straight stem. Keep branches high
        # enough to look up from the track without blocking a walking camera.
        pipe(wood,[b,rise,middle,curve,tip0],[w*.56,w*.447,w*.326,w*.221,.032],tint(tint0,.92),7,.086)
        if label=="Fork" and j<2:
            pipe(collision,[b,middle,tip0],[w*.58,w*.342,.031],dark,7)
        midtone=tint(leaf_tone,r(.697,1.21))
        bough(canopy,tip0,size*1.32,size*.792,size*1.38,midtone,2)
        secondary=tip0+v.cross(up)*size*r(-.97,1.12)+up*r(-.24,.7)*size
        pipe(wood,[middle,middle.lerp(secondary,.59)-bend*.219+up*.176,secondary],[.058,.037,.016],tint0,5)
        bough(canopy,secondary,size*.96,size*.62,size*.82,midtone,1)

def understory(p,w,h,bright=False):
    base=floor_at(p,-.073)
    tone=tint((.182,.372,.052) if bright else (.046,.254,.095),r(.76,1.15))
    mass(bush,base+up*h*.251,w,h*.577,w*.918,(.012,.057,.041),tone,8)
    for j in range(3):
        v=compass(j*2.4+p.x)
        q=floor_at(p+v*w*.61)
        bough(bush,q+up*h*r(.18,.35),w*r(.36,.69),h*r(.347,.603),w*.57,tint(tone,r(.68,1.23)),1)
        tuft(q-up*.048,h*r(.294,.619),j%3==0)
    # High-contrast leaves grown along short stems just at the sunlit edge.
    if w>.69:
        for j in range(3):
            q=base+up*h*r(.526,.744)
            v=compass(j*2.38)
            spray(fringe,q+v*w*.543,v+up*.62,tint(tone,1.38),.196)

def stone_cluster(p,size):
    grey=(.409,.425,.357)
    mass(stone,p-up*.094,size,.66*size,size*.813,(.106,.135,.13),grey,8,r(0,tau),True,size>.475)
    for j in range(4):
        q=floor_at(p+compass(j*2.44)*size*.9)
        w=size*r(.181,.436)
        mass(stone,q-up*.036,w,.699*w,w*1.28,(.125,.166,.162),tint(grey,r(.74,1.16)),6,r(0,tau),True)
        tuft(q-up*.07,r(.156,.351))


def spring(s,side):
    p=at(s,side)
    _,across,toward=lane(s)
    toward=-toward
    # Small crevice, not a waterfall or pool. The flanking stones lean into
    # one another over a dark seam. The trickle disappears into the gravel.
    def P(x,h,z):
        return p+across*x+up*h+toward*z
    pearl=(.601,.625,.55)
    ink=(.063,.108,.096)
    for x,y,z,w,h,d,tilt in [
        (.0,.374,-.37,1.07,.991,.573,.023),
        (-.662,.325,.02,.692,.78,.592,-.22),
        (.589,.29,-.05,.527,.827,.654,.37),
        (-1.21,.071,-.453,.702,.821,.56,.08),
        (1.23,.102,-.331,.5,.632,.421,-.162),
        (.04,.945,.078,.511,.176,.442,.22),
        (.166,1.283,-.331,.694,.321,.461,-.34),
        (-.362,.042,.433,.314,.332,.382,-.21),
        (.401,.026,.431,.296,.352,.378,.087)]:
        mass(stone,P(x,y,z),w,h,d,ink,tint(pearl,r(.76,1.12)),9,tilt,True,True)
    # Thin whitewater, concentrated at the crest and foot of the run.
    lip=P(.02,.959,.421)
    floor=floor_at(P(-.04,.0,.714))
    end=floor+up*.04
    ribbon=[
            lip-toward*.156,lip,lip+toward*.123-up*.041,
            end+up*(lip.y-end.y)*.68-toward*.084,end+up*.161-toward*.012,end-up*.012]
    pipe(water,ribbon,[.052,.047,.049,.035,.032,.044],(.445,.823,.867),9,.091)
    for j in (-1,1):
        narrow=[v+across*.029*j+toward*.017+up*r(-.014,.026) for v in ribbon]
        pipe(water,narrow,[.013,.015,.014,.011,.008,.017],(.841,.961,.93),6)
    mass(water,floor+up*.035,.27,.038,.17,(.068,.218,.261),(.475,.803,.846),11)
    for i in range(23):
        angle=i*2.4
        a=compass(angle)
        v=floor_at(end+a*r(.214,.366))
        mass(stone,v,r(.029,.118),r(.027,.133),r(.042,.119),ink,(.227,.371,.364),6,r(0,tau),True)
    for i in range(19):
        q=end+compass(i*2.37)*r(.032,.113)+up*r(.022,.081)
        size=r(.009,.025)
        mass(water,q,size,size*.81,size,tint(pearl,1.2),(.94,.972,.893),6)
    for j in (-1,1):
        for i in range(3):
            understory(floor_at(p+across*j*(1.35+.46*i)-toward*r(.1,.39)),r(.451,.69),r(.451,.971),i==0)
        for i in range(11):
            q=floor_at(p+across*j*r(.46,1.63)+toward*r(.51,.914),-.067)
            tuft(q,r(.38,.79),i%3==1)
    features["spring"]=numbers(end)
    features["spring_bank"]=numbers(P(.0,.374,-.37))
    eye("spring",at(s-1.04,1.19),lip-up*.267)
    eye("spring_walk",at(s-4.85,-.32),lip-up*.164)

def cairn(p):
    features["cairn"]=numbers(p)
    for i,(y,w,h,d) in enumerate([(.045,.385,.213,.366),(.312,.29,.119,.268),(.472,.176,.089,.265),(.602,.118,.073,.109)]):
        mass(stone,p+up*y+V((r(-.027,.027),0,r(-.016,.016))),w,h,d,
             (.187,.182,.136),(.619,.61,.517),9,r(-.79,.79),True,True)
    for j in range(7):
        tuft(floor_at(p+compass(j*2.42)*.366,-.061),r(.21,.41),j==2)

def opening():
    p=V((-103.,46.,118.30))
    assert abs(H(p.x,p.z)-p.y)<.02
    old_crown(p)
    altar(p-X*1.23)
    # Two banks of deeply shaded herbs touch the stem, not a ring of props.
    for x,z,w,h in [(-.56,-1.13,.847,.684),(.36,-1.68,.811,.927),(.97,-.43,.754,.628),
                    (.48,1.16,.873,1.091),(-.7,1.71,.947,.622),(-1.26,1.85,.46,.54)]:
        understory(p+X*x+Z*z,w,h,z>1.5)
    for x,z in [(-1.3,-1.32),(-.32,2.51),(-1.52,1.11),(-1.36,-1.03),(-1.66,2.52)]:
        tuft(p+X*x+Z*z-up*.044,r(.211,.534))
    # Grasses: open meadow between the low outer tree line and stone ledge.
    for j in range(207):
        a=r(0,tau)
        t=V((-105,46,115))+compass(a)*r(4.1,10.92)
        if distance(t)<1.71 or (t-p).length<2.7:
            continue
        for k in range(2):
            q=floor_at(t+compass(r(0,tau))*r(.08,.33),-.052)
            tuft(q,r(.147,.323),j%3==0)
    eye("canopy",at(196.36),p+up*4.05)
    eye("alcove",at(203.2,1.38),p-X*.83+up*.956)
    eye("old_fork",V((-109.,46.,118.21)),p+up*2.726)
    eye("clearing_return",V((-101.34,46.,114.83)),V((-118.,46.51,115.32)))

def grove():
    cairn(at(8.3,2.84))
    # Space the shadowed passages apart. The stretches between 79–112m and
    # 129–151m are open on the outside of the switchback for longer views.
    layout=[
      (10.4,-3.39,8.1,.221),(15.48,3.21,8.4,.207),(19.34,4.44,5.1,.148),
      (21.81,-3.98,7.8,.207),(25.21,-3.31,9.3,.302),(28.61,3.43,9.9,.283),
      (35.32,-3.74,7.81,.254),(43.22,-4.03,5.7,.186),(48.61,-3.52,8.23,.277),
      (51.13,3.31,7.96,.19),(54.62,-3.06,9.26,.237),(56.88,-4.28,6.91,.194),
      (59.41,3.29,8.24,.309),(62.1,3.22,9.54,.246),(63.55,-3.49,8.48,.296),
      (66.65,3.14,6.27,.23),(69.2,-3.46,9.31,.244),(72.48,-3.19,6.21,.161),
      (77.14,3.36,6.53,.231),(84.67,-3.39,7.24,.258),(92.71,-3.24,5.86,.189),
      (101.19,-3.78,7.52,.21),(106.2,-3.92,6.5,.198),(114.4,3.47,7.91,.22),
      (118.18,3.09,8.58,.282),(121.62,-3.29,7.23,.213),(126.2,3.43,6.19,.187),
      (132.15,3.25,5.63,.151),(139.32,3.55,7.08,.233),(146.24,3.64,7.82,.211),
      (150.01,3.49,8.66,.214),(153.11,-3.01,6.63,.2),(156.44,3.41,7.24,.205),
      (160.87,-3.01,8.23,.219),(164.32,3.17,7.06,.229),(167.98,-3.51,9.22,.31),
      (173.73,3.53,8.32,.211),(176.46,-3.55,8.16,.192),(179.04,3.24,6.61,.214),
      (184.32,-3.42,6.74,.17),(186.97,3.74,6.16,.198),(190.89,-3.19,5.98,.166)]
    for i,(s,d,h,w) in enumerate(layout):
        label="Fork" if s==59.41 else "NestBox" if s==62.1 else "Trail%02d"%i
        trail_tree(s,d,h,w,label)
    for s,d in [(10,3.22),(19,-2.98),(27,3.13),(36,2.95),(42,-3.1),(53,-3.2),
                (55.5,-3.1),(57.3,3.056),(60.8,3.06),(66,-3.07),(71,3.164),
                (75.4,-3.42),(85.3,-3.481),(87.66,-3.63),(90.04,-3.381),(97.21,3.071),
                (105.3,-3.292),(108.8,-3.114),(124.81,-3.07),(136.31,3.34),
                (141.18,3.37),(144.91,3.34),(149.21,-3.34),(164.83,3.06),
                (176.45,3.14),(182.15,3.14),(191.21,2.97)]:
        stone_cluster(at(s,d),r(.473,.757))
    for sign in (-1,1):
        s=7.6
        while s<193.5:
            s+=r(1.06,2.057)
            if sign>0 and (166.91<s<173.26 or s<9.6):continue
            open_face=(sign==1 and 78<s<112) or (sign==-1 and 129<s<149)
            if open_face and r(0,1)<.58: continue
            d=r(2.694,3.16)
            w=r(.426,.967)
            h=r(.461,1.178) if not open_face else r(.38,.714)
            understory(at(s,sign*d),w,h,r(0,1)>.47)
    spring(170,3.58)
    eye("approach",at(5.35),at(18,0,1.45))
    eye("sunpatch",at(51.),at(63,0,2.35))
    eye("lookback",at(67.4),at(59.1,0,2.1))
    eye("outward",at(97.34),at(109.,0,1.341))
    eye("upper",at(160.5),at(172,0,1.79))

opening()
grove()
print("Computing contact and clearance")
for batch in (body,crown,bloom,shrine,offerings,wood,canopy,fringe,bush,stone,boxwood,fronds,water,collision):
    batch.finish()
    assert all(-216<x<-86 and 90<z<170 for x,y,z in batch.v),batch.label
assert all(distance(V(row["p"]))>2.2+row["radius"] for row in features["trees"])
(asset/"mountain_grove.json").write_text(json.dumps(features,indent=2)+"\n")
bpy.context.scene.name=name
bpy.context.scene["origin"]="Hand-composed summit and forest; add (-146,0,130) in Godot."
bpy.ops.wm.save_as_mainfile(filepath=str((editable/(name+".blend")).resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((asset/(name+".glb")).resolve()),export_format='GLB',export_yup=True,
                          export_vertex_color='MATERIAL',export_animations=False,export_extras=False)

