"""Original west-shore walk. Run in project root with Blender in background:
blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/build_outer_shelf.py
No textures, animation, extracted data or images. One metre per unit.
Coordinates below are west, north and altitude, from JettyLane's last row.
Blender maps (u,v,h) to (-u,v,h); the glTF baked origin is (-252,0,-292) with -90° yaw.
"""
import bpy, math, json, struct
from mathutils import Vector as V
from math import sin,cos,pi,tau,sqrt,hypot,floor,ceil
from pathlib import Path
from random import Random

name='OuterShelf'
asset=Path('assets/village')
source=Path('source_blender/village')
rng=Random(346104)
r=rng.uniform
pick=rng.choice

def resume_coast(word,seed=346104):
    # Anchor the established random streams for the two rooms, boulders and
    # shore growth. Editing the span must not reshuffle the rest of the cape.
    rng.seed(seed)
    rng.getrandbits(32*word)
up=V((0,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0

def rgb(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def tone(c,k=1):
    return tuple(min(1.,max(.001,x*k)) for x in (rgb(c) if type(c)==str else c))
def mix(a,b,q):
    return tuple(x+(y-x)*q for x,y in zip(tone(a),tone(b)))
def mat(label, vegetation):
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    m.use_backface_culling=not vegetation
    vs=m.node_tree.nodes.new('ShaderNodeVertexColor')
    vs.layer_name='Pigment'
    p=m.node_tree.nodes.get('Principled BSDF')
    m.node_tree.links.new(vs.outputs['Color'],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.95
    return m

solid=mat('Tongue of rock / opaque',False)
leaf=mat('Salt leaves / double-sided',True)

class Batch:
    batches=[]
    def __init__(self,label,smooth=False,two=False):
        self.label,self.smooth,self.two=label,smooth,two
        self.v,self.c,self.f=[],[],[]
        self.collider=label.endswith('-colonly')
        Batch.batches.append(self)
    def put(self,p,c):
        self.v.append(tuple(p))
        self.c.append((*tone(c),1.))
        return len(self.v)-1
    def face(self,q,c='908580',scale=None):
        if scale is None:
            self.f.append([self.put(a,c) for a in q])
        else:
            self.f.append([self.put(a,tone(c,b)) for a,b in zip(q,scale)])
    def close(self):
        # Reflect u once for Blender, including each face winding.
        m=bpy.data.meshes.new(self.label)
        m.from_pydata([(-u,v,h) for u,v,h in self.v],[],[q[::-1] for q in self.f])
        m.update()
        assert not m.validate(verbose=True),self.label
        if not self.collider:
            colors=m.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
            m.color_attributes.active_color=colors
            colors.data.foreach_set('color',[v for c in self.c for v in c])
        if self.smooth:
            m.polygons.foreach_set('use_smooth',[True]*len(self.f))
        ob=bpy.data.objects.new(self.label,m)
        bpy.context.collection.objects.link(ob)
        if self.collider:
            ob.display_type='WIRE'
            ob.hide_render=True
        else:
            ob.data.materials.append(leaf if self.two else solid)
        print(self.label,len(self.v),'vertices',sum(len(f)-2 for f in self.f),'tris')
        assert all(-1.2<u<38 and -10<v<19 for u,v,h in self.v),self.label

deck=Batch('SeaApron')
rocks=Batch('SaltGranite')
mortar=Batch('DykeAndMortar')
concrete=Batch('WeatheredCement')
leaves=Batch('ShoreLaurel',True)
sprigs=Batch('RootGrass',False,True)
joinery=Batch('SmallShapes')
contact=Batch('SandPaint')
floor_c=Batch('ShelfFloor-colonly')
block=Batch('CapeRock-colonly')
arch=Batch('ShelterWall-colonly')

def box(g,u0,u1,v0,v1,h0,h1,c,collider=None,dark=.80):
    a=[(u0,v0,h0),(u1,v0,h0),(u1,v1,h0),(u0,v1,h0)]
    b=[(u,v,h1) for u,v,h in a]
    g.face(a[::-1],tone(c,dark))
    g.face(b,c)
    if collider:
        collider.face(a[::-1]);collider.face(b)
    for i in range(4):
        f=[a[i-1],a[i],b[i],b[i-1]]
        g.face(f,c,[dark,dark,1,1])
        if collider: collider.face(f)

def limb(g,a,b,w,w2,c,n=7):
    a=V(a);b=V(b);d=(b-a).normalized()
    tangent=d.cross(up if abs(d.z)<.92 else V((0,1,0))).normalized()
    bitangent=d.cross(tangent)
    rings=[]
    for pos,rad in ((a,w),(b,w2)):
        rings.append([g.put(pos+rad*(tangent*cos(t*tau/n)+bitangent*sin(t*tau/n)),tone(c,.93+.13*cos(t*tau/n))) for t in range(n)])
    l,h=rings
    g.f.extend([l[::-1],h])
    for i in range(n):g.f.append([l[i-1],l[i],h[i],h[i-1]])

def boulder(u,v,z,rx,ry,height,c,solid=False,lean=.16,flat=0.,g=rocks,rot=None,n=7):
    # Hand-chipped strata: swept bases and narrow split crowns, never round spheres.
    z0=z
    o=rot if rot is not None else r(-1.0,.6)
    q=r(0,1.4)
    cx,cy=cos(o),sin(o)
    shift=r(-.12,.12)
    angles=[q+i*tau/n+r(-.12,.12) for i in range(n)]
    rings=[]
    scales=[r(.82,1.16) for _ in angles]
    profiles=[(.03,.79),(.29,1.),(.82,.84),(.98,.54)] if g!=leaves else [(.04,.54),(.41,1),(.75,.83),(.945,.48)]
    for j,(h,f) in enumerate(profiles):
        ring=[]
        for i,t in enumerate(angles):
            a=scales[i]*f*r(.92,1.1)
            x=rx*(a*cos(t)+(h-.28)*lean)
            y=ry*(a*sin(t)+h*shift)
            hh=(h+r(-.105,.082)*(1.-flat if j>1 else 1.)+(.06*cos(t)+.085*sin(t))*(1.-flat) if j else 0.)
            p=(u+x*cx-y*cy,v+y*cx+x*cy,z0+height*hh)
            tone_k=[.42,.72,.92,1.06][j]*r(.89,1.12)
            ring.append(g.put(p,tone(c,tone_k)))
        if rings:
            old=rings[-1]
            for i in range(n):
                for face in ([old[i-1],old[i],ring[i]],[old[i-1],ring[i],ring[i-1]]):
                    g.f.append(face)
                    if solid:block.face([g.v[k] for k in face])
        rings.append(ring)
    g.f.extend([rings[0][::-1],rings[-1]])
    if solid: block.face([g.v[k] for k in rings[-1]])
    return V((u+rx*lean*.71*cx-ry*shift*cy,v+rx*lean*.71*cy+ry*shift*cx,z0+height*.95))

warm=['b8af9c','a29685','bdb9af','b1a78e','928b82','9e978c']
tide=['897c6c','837a75','726d6c','988674','968a7a','77797b']
green=['416437','587230','688338','518339','478034','617b2f']
def grass(p,s=1):
    a=V(p)
    for i in range(13):
        f=i*2.4
        w=V((cos(f),sin(f),0))
        across=V((-sin(f),cos(f),0))*r(.018,.041)*s
        b=a+w*r(0,.18)*s
        h=r(.12,.40)*s
        tip=b+up*h+w*r(.08,.32)*s
        mid=b+up*h*.7+w*.046*s
        c=pick(['7c9438','6b8731','8da33d','9aaf4a','b0ae52'])
        sprigs.face([b-across,b+across,mid+across*.73,mid-across*.73],c,[.44,.44,.96,.96])
        sprigs.face([mid-across*.73,mid+across*.73,tip],c,[.96,.96,1.34])

def laurel(p,rad):
    c=pick(green)
    a=V(p)
    for j in range(6):
        t=j*2.4
        d=rad*r(.30,.58) if j else 0
        b=a+V((d*cos(t),d*sin(t),rad*(r(-.35,-.18) if j else -.12)))
        w=rad*r(.45,.84)
        top=boulder(*b,w,w*r(.61,1.16),w*r(.94,1.61),tone(c,r(.76,1.28)),g=leaves,n=7)
        if j==0: grass(a-up*.16,rad*.84)
        # Irregular sprig silhouettes break the low poly edges from road level.
        for i in range(7):
            f=i*2.4
            d=V((cos(f),sin(f),0))
            right=V((-d.y,d.x,0))
            head=top+d*w*r(.12,.53)-up*w*.141
            for k in [-1,0,1]:
                tip=head+w*(d*r(.12,.25)+up*r(.10,.245)+right*k*.13)
                mid=head.lerp(tip,.52)
                sprigs.face([head,mid+right*w*.064,tip,mid-right*w*.064],tone(c,r(1.09,1.50)),[.66,.95,1.10,1.1])

def tree(a,h,lean):
    a=V(a);b=a+V((lean*.2,.12,h*.51));d=a+V((lean,.38,h*.91))
    limb(joinery,a,b,.115*h,.056*h,'6d583d')
    limb(joinery,b,d,.067*h,.028*h,'756248')
    for i in range(5):
        t=i*2.399
        root=b.lerp(d,r(0,.78))
        end=root+V((cos(t)*.29,sin(t)*.23,r(.09,.29)))*h
        limb(joinery,root,end,.033*h,.008*h,'725e47')
        laurel(end,.28*h)
    laurel(d,.37*h)
    
# U/V cross sections of the walking surface. First row reads all lateral samples,
# so the built-in lane ends without a vertical riser or daylight pinholes.
def lane_end():
    glb=(asset/'ground.glb').read_bytes()
    n,=struct.unpack_from('<I',glb,12)
    data=json.loads(glb[20:20+n])
    m=next(m for m in data['meshes'] if m['name']=='JettyLane')['primitives'][0]
    acc=data['accessors'][m['attributes']['POSITION']]
    view=data['bufferViews'][acc['bufferView']]
    offset=n+28+view.get('byteOffset',0)+acc.get('byteOffset',0)
    pts=[]
    for k in range(acc['count']-1,acc['count']-34,-1):
        x,y,z=struct.unpack_from('<3f',glb,offset+k*view.get('byteStride',12))
        pts.append(V((-292.-z,252.+x,y)))
    assert len(pts)==33 and pts[16].xy.length<.01 and abs(pts[0].y+1.57855)<.001
    return pts
start=lane_end()
# JettyLane was originally a 57 mm visual overlay above the ground collider.
# Bring its last 0.55 m gently up to the walkable surface. A vertical lip
# instead of this taper rejects valid free-flight landings before the seam.
for i in range(1,len(start)):
    a,b=start[i-1:i+1]
    back=V((-.51069,-.20414,-.079))
    floor_c.face([a+back,a,b])
    floor_c.face([a+back,b,b+back])
H=1.45
rows=[(start[0],start[-1])]
for u,v,x,y,h in [
    (2.60,-.45,1.28,2.16,2.36),(5,1.82,3.2,3.90,2.45),
    (7.94,4.10,6.36,6.13,2.74),(10.68,6.80,9.12,8.90,2.96)]:
    rows.append((V((u,v,h)),V((x,y,h))))
# A little abandoned concrete crossing; in contrast to the dyke at the
# two rooms, both long sides and four openings underneath are exposed.
# Width and grade are fitted to our own sea level and the existing trail.
landing=V((13.215,9.25,2.63))
shelf=V((20.35,10.48,H))
span=shelf-landing
across=V((-span.y,span.x,0)).normalized()
width=.81  # half-width; no fence, posts, or ropes
def bridge(t,offset=0,rise=0):
    return landing+span*t+across*offset+up*rise
for t in (0.,.62,1.):
    rows.append((bridge(t,-width),bridge(t,width)))
rims=[V((u,v,H)) for u,v in [(22.6,11.77),(24.75,11.52),(26.8,10.50),(28.4,9.40),
      (29.40,7.9),(30.85,5.46),(30.7,3.0),(29.90,.20),(28.74,-1.40),(27.58,-2.92),(20.5,-3)]]
left=[row[0] for row in rows]
right=[row[1] for row in rows]
outer=right+rims
center=V((25.6,4.2,H))
road_colors=['b6b5aa','bebaae','c6c0b0','cdc7b8','d4cbb9','d6cebc','d6cbbb','d4c7b4']
def paving(a,b,c,ca,cb,cc):
    if (b-a).cross(c-a).z<0: b,c,cb,cc=c,b,cc,cb
    deck.f.append([deck.put(a,ca),deck.put(b,cb),deck.put(c,cc)])
    floor_c.face([a,b,c])
for j in range(1,len(rows)):
    if j in (6,7):continue
    pp=([start[k] for k in range(len(start))] if j==1 else [rows[j-1][0],rows[j-1][1]])
    a,b=rows[j]
    c=road_colors[j];old=road_colors[j-1]
    for k in range(1,len(pp)):paving(pp[k-1],a,pp[k],old,c,old)
    paving(pp[-1],a,b,old,c,c)
# Continuous slab skin. Expansion joints are rows in this same walkable mesh,
# not z-fighting decals. No geometry or collision through the water underneath.
haunch=.23
edge_h=.265
edge_w=.073
panel=[(0,'d6cebc'),(.048,'d2ccbf'),(.249,'cccac0'),(.250,'8f8d85'),(.251,'c6c5be'),
       (.499,'d0ccc3'),(.500,'918e86'),(.501,'d1cfc6'),(.749,'cac9bf'),
       (.750,'8b8981'),(.751,'c8c7bf'),(.953,'cec8bb'),(1,'d4c7b4')]
for (t0,c0),(t1,c1) in zip(panel,panel[1:]):
    a,b=bridge(t0,-width),bridge(t0,width)
    p,q=bridge(t1,-width),bridge(t1,width)
    paving(a,p,b,c0,c1,c0)
    paving(b,p,q,c0,c1,c1)
# A raised casting edge only 26.5 cm high, tied to the physical capsule.
# The collision stops exactly at the visible lip, never at a fake rail.
for k in (-1,1):
    t0,t1=(0,1) if k>0 else (1,0)
    a,b=bridge(t0,k*width),bridge(t1,k*width)
    i,j=bridge(t0,k*(width-edge_w)),bridge(t1,k*(width-edge_w))
    h=up*edge_h
    for face,colour in [([i,j,j+h,i+h],'bcbab0'),([i+h,j+h,b+h,a+h],'d2d1cb'),
                        ([a+h,b+h,b,a],'bab9b2'),([a,i,i+h,a+h],'a9a69a'),
                        ([j,b,b+h,j+h],'a9a69a')]:
        concrete.face(face,colour)
        block.face(face)
    for top,bottom,colour in [(0,.164,'c4c3b9'),(.164,.188,'8f8c83'),(.188,haunch,'a5a299')]:
        concrete.face([a-up*top,b-up*top,b-up*bottom,a-up*bottom],colour,[1.,1.,.9,.9])
a,b=rows[5]
p,q=rows[7]
concrete.face([v-up*haunch for v in [a,b,q,p]],'706b63')

# The three supports are narrow cross-walls with buried feet, not piles projecting
# through the walking surface. Capped downward-facing faces shade the openings.
def crosswall(t,depth,w,y0,y1,colour):
    d=depth*.5/span.xy.length
    base=[];crow=[]
    for e,side in ((-1,-1),(1,-1),(1,1),(-1,1)):
        v=bridge(t+e*d,w*side)
        base.append(V((v.x,v.y,y0)) if y0 < 0 else v-up*y0)
        crow.append(v-up*y1)
    for i in range(4):
        face=[base[i-1],base[i],crow[i],crow[i-1]]
        mortar.face(face,colour,[.71,.71,.94,.94])
        block.face(face)
    mortar.face(crow,colour)
    mortar.face(base[::-1],tone(colour,.65))
for t in (.25,.50,.75):
    crosswall(t,.285,width-.128,-.42,haunch+.112,'a59f91')
    crosswall(t,.404,width-.056,haunch+.129,haunch-.009,'aca798')
apron=[left[-1],right[-1]]+rims
for i,a in enumerate(apron):paving(apron[i-1],a,center,'d4c7b4','d4c7b4','d9d0bf')

# Stacked stone seaward wall. Each stone is the convex cell of an offset
# 2D point lattice, chipped at the perimeter and battered towards the water.
def clip(cell,x,y,u,v):
    if not cell:return cell
    w,t=u-x,v-y
    c=(w*(x+u)+t*(y+v))*.5
    out=[]
    for j,p in enumerate(cell):
        q=cell[j-1]
        s=q[0]*w+q[1]*t-c
        d=p[0]*w+p[1]*t-c
        if (s<0)!=(d<0):
            f=s/(s-d)
            out.append((q[0]+(p[0]-q[0])*f,q[1]+(p[1]-q[1])*f))
        if d<0:out.append(p)
    return out

def wall(a,b,batter,draw_stone=True,rail=.0):
    d=b-a
    length=hypot(d.x,d.y)
    x=V((d.x,d.y,0)).normalized()
    n=V((-x.y,x.x,0))
    p=a-up*.10;q=b-up*.10
    z=-.54
    pa=V((a.x,a.y,z));pb=V((b.x,b.y,z))
    mortar.face([a,b,q,p],'b8af9e')
    mortar.face([p,q,pb,pa],'67625b')
    # pitched edge at water. A chipped lip, not a guard rail.
    if rail:
        i0=a-n*.14;i1=b-n*.14
        h=up*rail

        mortar.face([i0+h,i1+h,b+h,a+h],'c6bba7')
        mortar.face([i0,i1,i1+h,i0+h],'a39e93')
        mortar.face([b,a,a+h,b+h],'a59a87')
        for e in ([i0,i1,i1+h,i0+h],[b,a,a+h,b+h],[i0+h,i1+h,b+h,a+h]):
            block.face(e)
    if not draw_stone:return
    def at(s,t,offset):
        point=a+d*(s/length)
        return point-up*t+n*(batter*max(t-.11,0)+offset)
    hh=max(a.z,b.z)+.24
    # Dark continuous backing prevents pinpricks where facets meet.
    for quad in [[at(0,.115,0),at(length,.115,0),at(length,hh,0),at(0,hh,0)],
                 [at(0,hh,0),at(0,.115,0),pa],[at(length,.115,0),at(length,hh,0),pb]]:
        mortar.face(quad,'5b5a56')
    nx=max(2,int(length/.39));ny=max(3,int((hh-.1)/.38))
    dx,dy=length/nx,(hh-.115)/ny
    seeds=[((i+r(.08,.92))*dx,.115+(j+r(.06,.94))*dy) for i in range(nx) for j in range(ny)]
    for s,t in seeds:
        cell=[(0,.115),(length,.115),(length,hh),(0,hh)]
        for u,v in seeds:
            if abs(s-u)+abs(t-v)>1.95 or (u==s and v==t):continue
            cell=clip(cell,s,t,u,v)
        col=pick(warm if t<hh-.62 else tide)
        inset=r(.88,.93); offset=r(.023,.069)
        lower=[at(u,v,-.027) for u,v in cell]
        upper=[at(s+(u-s)*inset,t+(v-t)*inset,offset+r(-.012,.012)) for u,v in cell]
        mortar.face(upper,tone(col,r(.86,1.10)))
        for i in range(len(lower)):
            mortar.face([lower[i-1],lower[i],upper[i],upper[i-1]],col,[.54,.54,.87,.87])
# End abutments face each other. Leave the middle clear all the way across.
wall(right[5],left[5],.075)
wall(left[7],right[7],.09)
resume_coast(0)
for j in range(1,6):wall(left[j],left[j-1],.18,False,.165 if j==5 else 0)
for j in range(1,len(outer)):
    if j in (6,7):continue
    if j==8:resume_coast(6087)
    # On land the walkway just meets existing turf. On the exposed section,
    # a shallow hewn lip is the actual collider. The landing is rimmed by rocks.
    wall(outer[j-1],outer[j],.17,j>=4,.205 if 5<=j<=11 else 0)
wall(rims[-1],left[-1],.1,False)

# Watertight rough stone band at the seaward ends. The broad landing is not
# a dock. A broken ring of visible stones, rather than a perimeter rail.
resume_coast(12291)
for i in range(5,len(outer)):
    if i in (6,7):continue
    if i==8:resume_coast(24250)
    a,b=outer[i-1],outer[i]
    n=V((a.y-b.y,b.x-a.x,0)).normalized()
    run=(a-b).length
    count=ceil(run/.52)
    for j in range(count):
        p=a.lerp(b,(j+r(.04,.96))/count)
        for k in range(3):
            size=r(.48,1.20)*(1. if k<2 else .71)
            q=p+(r(.11,.68)+k*.86)*n
            h= r(.56,1.13) if i<11 else r(1.03,1.88)
            if k: h*=r(.42,.66)/k
            boulder(q.x,q.y,-.54,size,size*r(.62,.95),h+.51,pick(tide),n=6)
        if i>=12:
            c=p+n*.24
            boulder(c.x,c.y,.7,r(.46,.81),r(.44,.73),r(1.06,1.46),pick(warm),True,lean=.04,flat=.5)
    if i>=12:
        # Continuous low sill between the larger rocks closes narrow deep-water gaps.
        h=.285
        p=a-n*.15
        q=b-n*.15
        mortar.face([p,q,q+up*h,p+up*h],'a69b86')
        mortar.face([p+up*h,q+up*h,b+up*h,a+up*h],'b9af97')
        mortar.face([b,a,a+up*h,b+up*h],'99907f')
        block.face([p-up*.1,q-up*.1,q+up*h,p+up*h])
        block.face([p+up*h,q+up*h,b+up*h,a+up*h])

resume_coast(64862)
# A rough striated spur descending towards the outer edge, lighter at its
# wind-scoured top. Interlock groups, not an ornamental row of identical stones.
for u,v,z,rx,ry,h in [
    (8.80,1.25,1.7,2.30,1.50,1.65),(10.1,2.75,1.75,2.22,1.50,1.94),
    (12.40,3.85,.0,3.2,2.4,4.68),(12.70,1.6,.0,3.2,3.15,3.62),
    (14.1,-.94,-.47,2.52,2.15,5.74),(15.2,1.31,-.39,3.04,3.38,6.94),
    (15.6,4.49,-.51,3.2,2.62,6.23),(16.84,2.9,-.45,2.98,3.01,7.54),
    (17.83,-.54,-.45,2.7,3.32,5.7),(17.8,5.17,-.6,2.55,2.47,6.41),
    (18.42,3.62,-.68,2.21,2.39,5.23),(18.2,6.47,-.43,1.80,1.44,4.33),
    (19.16,1.55,-.6,1.65,1.77,4.64),(19.7,5.46,-.6,1.48,1.99,4.03),
    (19.51,-1.02,-.6,1.59,1.99,3.84),(19.36,7.67,-.6,1.35,1.28,2.98),
    (20.06,8.12,-.6,.92,.85,2.45),(18.9,-3.0,-.6,2.9,1.35,2.85),
    (21.6,-2.73,-.6,2.05,1.1,2.75),(23.9,-2.76,-.7,1.8,1.05,2.86)]:
    # Pull the inner cliff back to reveal a channel even from eye height.
    if 14.7<u<19.9 and v>=4.4:v-=1.42
    top=boulder(u,v,z,rx,ry,h,pick(warm),True,lean=.06,rot=-.14,n=8)
    if h>3.15 and rng.random()<.68:laurel(top-up*.38,r(.75,1.61))
# Shingles just below the outcrop, including the submerged toe.
for k in range(30):
    u=r(14,23);v=r(-5.4,-3.21)
    x=r(.36,1.22)
    boulder(u,v,-.52,x,x*r(.59,.94),r(.55,1.61),pick(tide),n=6)
for j in range(3,6):
    p0,p1=left[j-1],left[j]
    d=p1-p0;tangent=V((d.x,d.y,0)).normalized()
    n=V((tangent.y,-tangent.x,0))
    # Detailed fissures and saplings bordering the winding spur.
    for i in range(ceil(d.length/.44)):
        p=p0.lerp(p1,(i+.39)/ceil(d.length/.44))
        q=p+n*r(.56,.82)
        h=r(.4,1.13)
        boulder(q.x,q.y,p.z-1.2,r(.43,.79),r(.38,.72),1.17+h,pick(warm),True,lean=.07)
        if rng.random()<.35:grass(p+n*.13-up*.06,r(.73,1.55))
        if rng.random()<.32:laurel(p+n*1.10+up*(h*.78),r(.5,.97))
resume_coast(134901)
# Deeply cut facets, small protective bushes; avoid obstructing the side window.
for u,v,z,rad in [(9.3,3.7,3.0,.77),(11.35,5.6,3.1,.84),(12.28,4.77,4.05,.82),
                  (13.28,6.86,3.31,.74),(15.31,6.47,4.51,1.39),(16.43,3.3,5.98,1.14),
                  (17.60,6.85,3.92,.85),(18.85,5.99,4.78,1.20),(19.4,4.10,3.37,.84),
                  (19.5,7.70,3.03,.73),(18.1,.0,4.,1.26),(19.8,.75,3.67,.86)]:
    if 14.7<u<19.9 and v>=4.4:v-=1.42
    laurel((u,v,z-.24),rad)
for a,h,d in [((16.4,2.64,5.50),2.72,-.76),((18.18,4.1,4.33),3.36,.68),((19.40,5.62,2.13),3.27,.65)]:
    tree(a,h,d)

# Concrete pair. The openings and the back light in the north room are
# actual negative space with separate jamb collisions, not painted rectangles.
def cement(x1,x2,y1,y2,z1,z2,color='b5b0a5',solid=True):
    box(concrete,x1,x2,y1,y2,H+z1,H+z2,color,arch if solid else None,dark=.985)
def front(x,y1,y2,z,left,right,h,c):
    cement(x-.31,x,y1,left,0,h,c)
    cement(x-.31,x,right,y2,0,h,c)
    cement(x-.31,x,y1,y2,h,z,c)
def window(x1,x2,y1,y2,axis,l,r,low,high,top,c):
    if axis=='u':
        for a,b in [(x1,l),(r,x2)]: cement(a,b,y1,y2,low,high,c)
    else:
        for a,b in [(y1,l),(r,y2)]: cement(x1,x2,a,b,low,high,c)
    cement(x1,x2,y1,y2,0,low,c)
    cement(x1,x2,y1,y2,high,top,c)
# Tall shelter. One small square opening to the road, one broad rear opening.
front(25.1,4.70,8.46,3.14,5.59,7.52,2.31,'bdb8ab')
window(21.42,24.79,8.15,8.46,'u',22.78,23.84,1.14,2.165,3.14,'beb9ad')
window(21.10,21.42,4.70,8.46,'v',5.19,7.87,.88,2.59,3.14,'a09e93')
cement(21.42,24.79,4.7,5.02,0,3.14,'afa99e')
cement(20.96,25.24,4.59,8.57,3.14,3.35,'c1bbaa')
cement(21.04,25.15,4.65,8.52,3.35,3.405,'a9a492')
cement(25.07,25.50,5.17,7.93,2.49,2.625,'b7b2a7')
cement(25.08,25.36,5.20,7.89,2.432,2.487,'817d73',False)
cement(22.74,23.88,8.459,8.518,1.07,1.14,'aba89e',False)
# Low gap between sheds. Rounded roof, square low opening, protected shadow.
cement(22.97,23.23,2.54,4.7,0,1.69,'918e82')
cement(22.89,23.32,2.53,4.704,1.69,1.81,'b5ae9e')
front(24.87,-1.44,2.54,2.48,-.40,1.39,2.175,'aba694')
cement(21.30,24.56,-1.44,-1.11,0,2.48,'a7a390')
cement(21.30,24.56,2.23,2.54,0,2.48,'aea897')
cement(20.99,21.30,-1.44,2.54,0,2.48,'8d897b')
# The curved top is an extruded segment, not an arched door.
crown=[]
for i in range(15):
    s=i/14.
    crown.append((-.0-1.49+s*4.08,H+2.49+.565*sin(pi*s)**.82))
for i in range(1,len(crown)):
    y,z=crown[i-1]; yy,zz=crown[i]
    f=[(20.94,y,z),(24.91,y,z),(24.91,yy,zz),(20.94,yy,zz)]
    concrete.face(f,'aea996')
    arch.face(f)
    for x,rev in [(24.91,False),(20.94,True)]:
        f=[(x,y,H+2.48),(x,yy,H+2.48),(x,yy,zz),(x,y,z)]
        concrete.face(f[::-1] if rev else f,'afaa9c')
cement(20.94,24.91,-1.49,2.59,2.474,2.480,'938f80',False)
# Narrow sills, old nails and drainage spouts. Include a recessed niche
# seen only from inside, and patches of pale quartz in the masonry.
for x,y,flip in [(25.1,4.93,-1),(25.1,8.21,1),(24.87,-1.12,-1),(24.87,2.28,1)]:
    for j in range(3):
        limb(joinery,(x-.005,y,H+.48+j*.78),(x+.014,y,H+.48+j*.78),.021,.017,'776f60',6)
    limb(joinery,(x-.14,y,H+2.81),(x+.12,y,H+2.81),.05,.046,'696456') if flip>0 and x>25 else None
for x,y,h in [(21.35,.52,1.22),(21.35,1.13,1.22)]:
    box(joinery,x-.05,x+.12,y-.05,y+.05,H+h-.22,H+h,'655d51')
box(joinery,21.30,21.54,.27,1.41,H+1.21,H+1.28,'847966')

# An eroded wayside stone in the lee of the higher end. The two slabs are
# low enough not to read as stairs to a route that doesn't exist.
for j,(w,d,h) in enumerate([(.46,.48,.18),(.36,.39,.32),(.265,.25,.52)]):
    box(mortar,21.91-w,21.91+w,8.99-d,8.99+d,H+[0,.18,.32][j],H+h,'918d81',block)
boulder(21.91,8.99,H+.48,.181,.16,.44,'9c9e94',flat=.1,n=10)
boulder(21.91,8.99,H+.83,.135,.134,.23,'aead9c',flat=.2,n=10)
# Single sitting stone and pocket cooler; blue focal note on warm neutral rock.
boulder(28.86,2.34,H-.265,.84,.59,.56,'b6ab93',True,lean=.02,flat=.975,n=10)
u=27.62;v=1.35
# Open chiller with blue shell, pale insulated tub, raised green lid, and a
# molded handle. The resting position of the rod is interpretive, not an action.
box(joinery,u-.205,u+.205,v-.291,v+.291,H,H+.123,'236894',block)
box(joinery,u-.172,u+.172,v-.262,v+.262,H+.121,H+.153,'c5d0c9')
for side in [-1,1]:
    x=u+side*.189
    y=v+side*.274
    box(joinery,x-.016,x+.016,v-.291,v+.291,H+.123,H+.324,'247798',block)
    box(joinery,u-.173,u+.173,y-.017,y+.017,H+.123,H+.324,'276f9a',block)
    box(joinery,x-.024,x+.024,v-.302,v+.302,H+.324,H+.379,'e4e7e0',block)
    box(joinery,u-.169,u+.169,y-.028,y+.028,H+.324,H+.379,'e4e7e0',block)
    box(joinery,x-.018,x+.018,v-.262,v+.262,H+.151,H+.325,'c7d7db')
    box(joinery,u-.172,u+.172,y-.021,y+.021,H+.151,H+.325,'c7d7db')
    box(joinery,u+.212,u+.235,v+side*.174-.042,v+side*.174+.042,H+.28,H+.36,'354c56')
    box(joinery,u+.234,u+.239,v+side*.174-.034,v+side*.174+.034,H+.30,H+.346,'bec7bb')
    limb(joinery,(u-.215,v+side*.20-.042,H+.375),(u-.215,v+side*.20+.042,H+.375),.028,.028,'283e46')
def lid(x1,x2,y1,y2,z1,z2,c):
    start=len(joinery.v)
    box(joinery,x1,x2,y1,y2,z1,z2,c,dark=.93)
    for i in range(start,len(joinery.v)):
        a,b,t=joinery.v[i]
        joinery.v[i]=(u-.216+a*.945-t*.327,v+b,H+.375+t*.945+a*.327)
lid(-.041,.0,-.305,.305,0,.42,'277262')
lid(.0,.017,-.277,.277,.027,.394,'459678')
for side in [-1,1]:
    lid(.017,.031,side*.110-.021,side*.110+.021,.18,.27,'306451')
lid(.019,.039,-.12,.12,.258,.279,'264e4a')
lid(.018,.021,-.086,.086,.19,.249,'215950')
# Tapered pole and small line guides.
butt=V((27.43,.33,H+.018));tip=V((28.83,3.08,H+1.48))
d=(tip-butt).normalized()
cross=d.cross(up).normalized()
top=cross.cross(d).normalized()
pole=butt.lerp(tip,.158)
limb(joinery,butt,pole,.022,.017,'57452c',9)
limb(joinery,pole,tip,.014,.0038,'2c353b',7)
for f in [.012,.10,.157,.197,.466,.741,.95]:
    root=butt.lerp(tip,f)
    w=.024 if f<.16 else (.015 if f<.5 else .01)
    limb(joinery,root,root+d*.023,w,w,'c09c59',7)
reel=butt.lerp(tip,.102)+top*.082
limb(joinery,reel-top*.09,reel,.014,.012,'374046')
limb(joinery,reel-cross*.043,reel+cross*.043,.043,.043,'444e4e',10)
for side in [-1,1]:
    limb(joinery,reel+cross*side*.041,reel+cross*side*.052,.047,.047,'c09a52',10)
last=reel
for f in [.22,.43,.66,.86,.986]:
    p=butt.lerp(tip,f); w=.019-.014*f
    for i in range(7):
        a=p+top*(w*(1.+sin(i*tau/7)))+cross*w*cos(i*tau/7)
        b=p+top*(w*(1.+sin((i+1)*tau/7)))+cross*w*cos((i+1)*tau/7)
        limb(joinery,a,b,.0021,.0019,'455653',4)
    limb(joinery,last,p+top*w,.00125,.0012,'b1ba6d',4)
    last=p+top*w
for j in range(4):
    boulder(25.49+.025*sin(j),2.1+.022*cos(j),H-.033+j*.103,.208-j*.032,.164-j*.024,.153-j*.01,pick(tide),solid=j==0,flat=.84)
for v0,v1,u0,u1 in [(-2.43,-1.47,22,26.33),(8.49,8.89,21.2,25.0),(2.63,4.63,23.23,23.60)]:
    for i in range(27):
        u=r(u0,u1);v=r(v0,v1);sz=r(.079,.206)
        boulder(u,v,H-.076,sz,sz*r(.61,.94),sz*1.3,pick(warm),n=5)
        if i%5==0:grass((u,v,H-.02),r(.53,.95))
# Irregular hairline strata, never floating decals above sloping ground.
for i in range(32):
    p=V((r(25.24,28.42),r(.13,8.0),H+.0031))
    t=r(0,tau);w=r(.004,.011)
    if i%2: w*=.43
    for j in range(rng.randint(3,7)):
        t+=r(-.8,.8);a=V((cos(t),sin(t),0))
        y=V((-a.y,a.x,0))*w
        q=p+a*r(.06,.25)
        contact.face([p-y,q-y*.64,q+y*.64,p+y],pick(['a69d88','afa996','b3a891']))
        p=q;w*=.85
for i in range(153):
    u=r(25.15,28.21);v=r(-.80,8.03);sz=r(.009,.039)
    if rng.random()<.73 and 25.62<u<27.90:continue
    boulder(u,v,H-.011,sz,sz*r(.61,.94),.013+sz*.51,pick(warm+tide),n=4)

# Brine-tolerant seed grass in irregular clusters. Keep all foliage clear of
# the camera, the 33-point join and both doors. Bed the joins in low shale.
rng.seed(18096)
for j in [1,2,3,4,5,9,10]:
    if j==9:resume_coast(6494,18096)
    a,b=outer[j-1],outer[j]
    n=V((a.y-b.y,b.x-a.x,0)).normalized()
    t=(b-a).normalized()
    f=pick([.23,.51,.79])
    mid=a.lerp(b,f)
    for i in range(rng.randint(3,7)):
        p=mid+t*r(-.35,.35)+n*(r(.18,.52) if j<5 else -.175)
        if j<5:
            sz=r(.18,.44)
            boulder(p.x,p.y,p.z-.53,sz,sz*.87,.51+sz*r(.31,.93),pick(warm),n=5)
            p+=n*.05
        grass(p-up*r(.02,.17),r(.37,.87) if j>4 else r(.76,1.39))
for i in range(21):
    u=r(7.21,12.0)
    v=(u-6.36)*.887+6.46+r(.35,1.11) if u<9.12 else (u-9.12)*.45+8.90+r(.24,1.38)
    z=2.74+(u-6.36)*.08 if u<9.12 else 2.96-(u-9.12)*.09
    rad=r(.36,.66)
    boulder(u,v,z-.74,rad,rad*r(.62,1.1),r(.58,.98),pick(warm),n=7)
    if i%4==0:laurel((u,v,z-.19),r(.34,.67))
# Break up the homogeneous rock ramp and bridge the grass-to-stone transition.
for i in range(23):
    u=r(10.85,19.52)
    v=6.6+(u-10.85)*.269-r(.35,1.63)
    if u>14.5:v-=1.42
    z=r(2.04,3.15) if u<17.5 else r(1.93,2.8)
    boulder(u,v,z-.71,r(.58,1.12),r(.39,.78),r(.68,1.62),pick(warm),lean=-.15,rot=.11,n=6)
for i in range(3):
    p0,p1=left[i],left[i+1]
    n=V((p1.y-p0.y,p0.x-p1.x,0)).normalized()
    for j in range(rng.randint(3,7)):
        a=p0.lerp(p1,r(.26,.67))+n*r(.08,.41)
        boulder(a.x,a.y,a.z-.32,r(.13,.36),r(.18,.39),r(.32,.47),pick(warm),n=5)
        grass(a-up*.07,r(.63,1.04))
# Smaller weather-beaten stones wound into the broad waterside piles.
for j in range(12,18):
    a,b=outer[j-1],outer[j]
    n=V((a.y-b.y,b.x-a.x,0)).normalized()
    for k in range(rng.randint(6,12)):
        p=a.lerp(b,r(.1,.86))-n*r(.1,.52)
        w=r(.082,.214)
        boulder(p.x,p.y,H-w*.6,w,w*.72,w*1.41,pick(warm+tide),n=5)
        if k==2:grass(p-up*.048,r(.36,.68))
# A line of block damage and small rusty tie sockets, not painted UI detail.
for x,y,h,sg in [(25.10,5.59,2.31,-1),(25.10,7.52,2.31,1),(24.87,-.4,2.175,-1),(24.87,1.39,2.175,1)]:
    p=V((x+.0022,y,H+h))
    for k in range(7):
        q=p+V((0.,r(.007,.071)*sg,r(.008,.074)))
        w=up*(.013-.0012*k)
        contact.face([p-w,q-w*.65,q+w*.65,p+w][::sg],'726b5e')
        p=q
# Low silvery blades behind the shelters. A second crown adds depth at equal eye height.
for p in [(18.92,2.36,4.68),(17.83,.22,4.34),(17.61,4.55,5.48),(18.89,4.92,4.2)]:
    laurel(p,r(.89,1.31))

# Return view: a spray-washed break in the turf at the high-tide line.
# A few split granite outcrops continue under existing trees, not out over
# the span. The foot track to the lookout along the right elbow stays clear.
rng.seed(24681)
for u,v,base,ru,rv,h in [
    (12.93,11.07,-.39,.69,.86,2.19),(13.27,11.89,-.38,.86,1.05,1.73),
    (13.01,13.11,-.39,.91,.94,1.36),(12.92,13.88,-.42,.61,.82,1.15),
    (12.43,14.75,-.48,.71,.75,1.03),(12.42,15.32,-.44,.40,.47,.73),
    (13.71,10.95,-.42,.41,.54,1.13),(13.69,12.69,-.41,.50,.74,.94),
    (13.13,14.21,-.41,.31,.51,.78),(12.53,17.22,-.38,.60,.52,.93),
    (11.75,17.63,-.34,.67,.68,1.18),(11.38,17.88,-.43,.72,.61,1.44),
    (10.87,17.09,.13,.52,.48,1.02),(9.77,17.48,.42,.87,.73,1.59),
    (8.95,17.42,1.03,.84,.87,1.82),(8.52,16.59,1.16,.63,.79,1.27),
    (8.36,15.35,1.83,.82,.83,1.31),(7.97,14.26,2.14,.91,.92,1.47),
    (7.29,13.24,2.84,1.08,.66,1.76),(7.1,12.69,3.34,.85,.83,1.31),
    (7.89,12.27,3.00,.80,.87,1.12),(8.17,11.53,3.17,.64,.87,.88),
    (11.31,11.61,1.32,.81,.87,1.44),(11.80,12.44,.96,.78,.91,1.08),
    (12.08,13.51,.50,.62,.67,.84),(13.56,7.64,-.36,.55,.64,1.87),
    (13.99,7.59,-.40,.57,.75,1.32),(13.21,6.87,.61,.68,.62,1.72)]:
    cap=boulder(u,v,base,ru,rv,h,pick(tide if base<0 else warm),True,lean=-.24,flat=.32,rot=.19)
    if h>1.32 and cap.z>1.22:
        grass(cap-up*.14,r(.83,1.13))
        if v<17.5:laurel(cap-up*.24,r(.63,.93))
for u,v,z,w in [(7.39,13.83,3.17,.86),(6.68,14.34,3.31,.81),
                (8.38,16.14,2.19,.77),(8.66,17.53,2.47,.83),
                (9.34,17.39,2.22,.64),(11.42,17.33,.81,.58),
                (11.18,11.58,2.26,.84),(11.89,12.11,1.52,.63),
                (12.19,10.87,1.61,.81),(12.22,13.35,1.03,.56),
                (12.93,11.68,1.23,.59),(13.45,7.32,1.49,.59)]:
    laurel((u,v,z-.15),w)
# Grass rooted to the existing sloping terrain, sampled from the two-metre
# survey grid of the original ground at the rim. No new terrain or blockers.
for u,v,z,n in [(8,11,3.65,7),(9.09,11.3,3.13,7),(9.52,12.39,2.86,8),
                (9.51,13.47,2.58,7),(9.33,14.65,2.29,6),(9.49,16.0,1.94,6),
                (10.43,16.57,1.18,6),(11.58,16.90,.61,5),
                (11.71,11.01,1.81,7),(12.41,11.42,1.29,5),
                (12.15,12.76,1.14,6),(12.30,13.63,.72,7),
                (12.14,14.63,.57,5),(12.18,15.41,.32,4),
                (12.23,16.24,.13,3),(12.36,16.79,.04,3)]:
    for i in range(n):
        a,b=r(-.29,.29),r(-.31,.31)
        grass((u+a,v+b,z-.13-a*.57-b*.31),r(.63,1.49))
for i in range(32):
    v=r(10.85,17.90)
    u=14.11-(v-10.85)*.248+r(-.22,.27)
    size=r(.11,.37)
    boulder(u,v,-.26,size,size*r(.74,1.32),r(.32,.69),pick(tide),flat=.23,n=6)
for batch in Batch.batches:batch.close()
bpy.context.scene.name=name
bpy.context.scene['origin']='West is positive U in author space; set (-252,0,-292), Y rotation -90 degrees in Godot.'
bpy.ops.wm.save_as_mainfile(filepath=str((source/(name+'.blend')).resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((asset/(name+'.glb')).resolve()),export_format='GLB',
                          export_yup=True,export_vertex_color='MATERIAL',export_animations=False,export_extras=False)

