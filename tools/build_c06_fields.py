"""C06 | A quiet opening off CountryRoad, on P1's original walkable parcel.
Rebuild: blender -b --factory-startup -P tools/build_c06_fields.py
All geometry is generated locally, with no source images, plug-ins or fonts.
One unit = one metre. The existing footprint, track and entry are retained.
"""
from pathlib import Path
import json
import math
import random
import sys
import struct

import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_landmarks as kit
import build_island_p0 as base
from build_landmarks import box, pts

cos, sin, tau = math.cos, math.sin, math.tau
rng = random.Random(73106)
jitter = rng.uniform
ROOT = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
kit.PALETTE.update(
    Dust="a4a474", LightDust="cfc0a1", Clay="b09b74", WarmSilt="a08f67",
    Green="55823c", GreenSun="81a84a", Rock="999584", ShortGrass="809844",
)
palette = base.create_material("C06 | lane and leaf colour", 0.98)
palette.use_backface_culling = False
earth = "Lane"


def oval(g, color, c, size, n=6):
    """Rounded lane pebble with a broad belly and tucked ends."""
    x, y, z = c
    w, depth, h = size
    ring = [(cos(i*tau/n), sin(i*tau/n)) for i in range(n)]
    v = [(x, y-depth, z)]
    v.extend((x+w*u, y, z+h*r) for u, r in ring)
    v.extend((x+0.66*w*u, y+0.73*depth, z+0.66*h*r) for u, r in ring)
    v.append((x, y+depth, z))
    faces = []
    for i in range(n):
        a, b = 1+i, 1+(i+1)%n
        faces.extend([(0,a,b), (a,a+n,b+n,b), (a+n,2*n+1,b+n)])
    pts(g, color, v, faces)


def tracks():
    def ribbon(turn, start, stop, y, width):
        pts0, faces = [], []
        for i in range(19):
            t = i/18
            center = .12*sin(t*8) + .06*sin(t*22)
            w = width*(1+.08*cos(t*15)) + jitter(-.08,.08)
            along = start*(1-t)+stop*t
            for sign in [-1,1]:
                cross = center+sign*w
                pts0.append((along,y,cross) if turn else (cross,y,along))
            if i:
                k=2*i
                f=(k-2,k-1,k+1,k)
                faces.append(f if turn else f[::-1])
        pts(earth,"Dust",pts0,faces)
    ribbon(False,-11.9,11.9,.024,1.39)
    ribbon(True,-18.9,18.9,.018,1.34)
    for j in range(110):
        x,z = jitter(-1.15,1.15),jitter(-11.6,11.6)
        if j%2:
            x,z = z*1.56,x
        box(earth,rng.choice(["LightDust","Clay","LightDust"]),(x,.026,z),
            (jitter(.026,.103),.009,jitter(.044,.178)),jitter(-.48,.48))


def approach():
    # Elevations (local y) sampled at the existing CountryRoad approach.
    # The northern end passes just under the concrete gutter, not above it.
    # Match the first winding path edge exactly at the plot boundary.
    first = kit.buckets[earth][0]
    vertices = [(x,y,-z) for (x,z,y) in first[:2]]
    profile = [(-12,.0), (-13,.0263), (-14,.1266), (-15,.2676), (-16,.4126),
               (-17,.5299), (-18,.5712), (-18.4,.5710)]
    faces=[]
    for i,(z,level) in enumerate(profile):
        for s in [-1,1]:
            x=(1.39+.05*math.sin(i*1.6)+.12*(i/7)**2)*s-.08*math.sin(i*.61)
            vertices.append((x,level+.021-.006*x*i/7,z))
        a=i*2
        faces.append((a,a+1,a+3,a+2))
    pts(earth,"Dust",vertices,faces)
    # A scattering of pebbles and grass on both sides of the crossing.
    for s in [-1,1]:
        for i in range(88):
            z = jitter(-11.86,11.86)
            x = (1.76+jitter(-.21,.195))*s
            if i%2:
                x,z=z*1.55,x
            if abs(x)<1.62 or abs(z)<1.62:
                continue
            for k in range(6):
                a=k*tau/6+jitter(-.3,.3)
                pts(earth,rng.choice(["ShortGrass","GreenSun","Green","GreenSun"]),
                    [(x-.041*cos(a),.005,z-.051*sin(a)), (x+.041*cos(a),.005,z+.051*sin(a)),
                     (x-.133*sin(a),jitter(.045,.188),z+.133*cos(a))],[(0,2,1)])
        for j in range(14):
            x,z=s*jitter(1.31,1.57),jitter(-11.33,11.33)
            if j%2:
                x,z=z*1.59,x
            oval(earth,rng.choice(["Rock","WalkSand","WarmSilt"]),(x,.017,z),(.104,.044,.069),6)
    for x,z in [(0,11.86),(-18.85,0),(18.85,0)]:
        for j in range(23):
            cross=jitter(-1.35,1.35)
            along=jitter(-.32,.23)
            oval(earth,rng.choice(["WarmSilt","Dust","LightDust"]),
                 (x+(along if x else cross),.015,z+(cross if x else along)),
                 (jitter(.081,.192),.018,jitter(.078,.183)),6)



# Read-only support for the short strip where the existing path climbs to the
# road. Sample triangles, not the nominal street height or the neighbouring pad.
def footing():
    origin = next(q for q in json.loads((ROOT/"assets/village/places.json").read_text())
                  if q["id"]=="C06_Fields")
    assert origin["yaw"] == 0 and origin["p"] == [-149,4.8,43]
    with (ROOT/"assets/village/ground.glb").open("rb") as f:
        f.seek(12)
        n, _ = struct.unpack("<II",f.read(8))
        doc = json.loads(f.read(n))
        f.read(8)
        binary = f.read()
    def read(idx):
        desc = doc["accessors"][idx]
        view = doc["bufferViews"][desc["bufferView"]]
        dtype = {5126:"<f4",5123:"<u2",5125:"<u4"}[desc["componentType"]]
        size = {"VEC3":3,"SCALAR":1}[desc["type"]]
        assert "byteStride" not in view
        return np.frombuffer(binary,dtype,desc["count"]*size,
            view.get("byteOffset",0)+desc.get("byteOffset",0)).reshape(-1,3)
    face = next(m for m in doc["meshes"] if m["name"]=="IslandGround-col")["primitives"][0]
    points = read(face["attributes"]["POSITION"]) - origin["p"]
    query = (np.abs(points[:,0])<=22)&(points[:,2]>=-21)&(points[:,2]<=16)
    tris = read(face["indices"])
    tris = points[tris[query[tris].all(axis=1)]]
    assert len(tris)>100 and tris[:,:,1].min()>-1
    grid = {}
    for t in tris:
        (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=t.tolist()
        ax,az,bx,bz=x1-x0,z1-z0,x2-x0,z2-z0
        den=ax*bz-az*bx
        assert abs(den)>1e-8
        q=(x0,y0,z0,ax,az,bx,bz,den,y1-y0,y2-y0)
        for i in range(math.floor(min(x0,x1,x2)),math.floor(max(x0,x1,x2))+1):
            for j in range(math.floor(min(z0,z1,z2)),math.floor(max(z0,z1,z2))+1):
                grid.setdefault((i,j),[]).append(q)
    def on_ground(x,z):
        for x0,y0,z0,ax,az,bx,bz,den,da,db in grid[math.floor(x),math.floor(z)]:
            u=((x-x0)*bz-(z-z0)*bx)/den
            v=(ax*(z-z0)-az*(x-x0))/den
            if min(u,v,1-u-v)>=-1e-6:
                h=y0+da*u+db*v
                assert h+4.8>4.5
                return h
        raise ValueError((x,z))
    return on_ground


ground = footing()
UP = V((0,1,0))


def direction(a):
    return V((cos(a),0,sin(a)))


def tint(a,b,t):
    t=min(1,max(0,t))
    return tuple((1-t)*q+t*r for q,r in zip(a,b))


def c(hex):
    return kit.col(hex)


class Batch:
    """Opaque colour-gradient leaves: no cutouts or alpha order dependency."""
    def __init__(self,name):
        self.name = name
        self.p=[]; self.f=[]; self.k=[]
    def emit(self,points,colors,faces):
        offset=len(self.p)
        self.p.extend((x,-z,y) for x,y,z in points)
        self.k.extend(colors)
        self.f.extend(tuple(offset+k for k in f) for f in faces)
    def finish(self):
        base.mesh(self.name,self.p,self.f,self.k,palette,smooth_normals=True)
        print(self.name,len(self.p),"verts",sum(len(f)-2 for f in self.f),"triangles")


bushes=Batch("Brush | scalloped banks")
leaves=Batch("Leaves | summer canopy")
grasses=Batch("Verge | grass and seed")
low=c("294b32")
middle=c("548539")
tips=c("9fbb58")
mint=c("7cad5d")
straw=c("ccd98b")
leaf_shadow=c("365f39")
moss=c("6c9a43")
lime=c("b5ca65")


def foliage(p,angle,length,width,dy,shade,sun):
    f=direction(angle)
    side=UP.cross(f)*width
    m=p+f*length*.48+UP*(dy*.67+width*.46)
    ridge=m+UP*(width*.24)
    end=p+f*length+UP*dy
    leaves.emit([p,m+side,ridge,m-side,end],
                [shade,tint(shade,sun,.52),tint(shade,sun,.84),tint(shade,sun,.71),sun],
                [(0,2,1),(1,2,4),(4,2,3),(3,2,0)])


def hummock(x,z,w,d,h):
    # Scalloped, multi-lobe undergrowth. Each lobe is a solid, curved core
    # with angled leaflets at a range of heights, not a hedge or a sphere row.
    point=V((x,ground(x,z)-.045,z))
    turn=jitter(0,tau)
    peak=point+V((w*jitter(-.2,.2),h,d*jitter(-.2,.2)))
    top_color=tint(moss,tips,jitter(.15,.92))
    mid_color=tint(leaf_shadow,middle,jitter(.1,.95))
    v=[]; k=[]; f=[]
    n=9
    for i in range(n):
        a=turn+i*tau/n+jitter(-.09,.09)
        b=V((cos(a)*w,0,sin(a)*d))*jitter(.79,1.06)
        for level,rad in ((0,.64),(.38,1),(.74,.74),(.93,.38)):
            e=level*jitter(.88,1.04)
            q=point.lerp(peak,e)+b*rad
            v.append(q)
            t=tint(low,mid_color,e*2.1) if e<.48 else tint(mid_color,top_color,(e-.48)*1.68)
            k.append(tint(t,tips,jitter(.01,.13)))
            if level:
                for _ in range(2 if level>.5 else 1):
                    shade=tint(t,low,.26)
                    sun=tint(top_color,lime,jitter(.05,.52) if level>.6 else .05)
                    size=jitter(.13,.29)
                    foliage(q-b*.12,a+jitter(-.95,.95),size,size*jitter(.23,.41),
                            size*jitter(-.4,.65),shade,sun)
        a0=i*4; b0=((i+1)%n)*4
        for j in range(3):
            f.append((a0+j,a0+j+1,b0+j+1,b0+j))
        f.append((a0+3,n*4,b0+3))
    bushes.emit(v+[peak],k+[top_color],f)
    for j in range(5):
        a=turn+j*tau/5
        foliage(peak-UP*.04,a,jitter(.16,.33),jitter(.045,.092),jitter(.009,.113),
                mid_color,tint(top_color,lime,jitter(.2,.6)))


def grass(x,z,h,seed=False):
    origin=V((x,ground(x,z)-.019,z))
    angle=jitter(0,tau)
    blade_tint=tint(mint,lime,jitter(.1,1))
    floor_tint=tint(leaf_shadow,moss,jitter(.05,.65))
    for k in range(rng.randint(4,7)):
        a=angle+k*2.4
        f=direction(a)
        foot=origin+f*jitter(.008,.07)
        side=UP.cross(f)*jitter(.013,.031)
        peak=foot+UP*h*jitter(.65,1.22)+f*h*jitter(.2,1.0)
        grasses.emit([foot-side,foot+side,peak],
                     [floor_tint,tint(floor_tint,moss,.5),tint(blade_tint,straw,jitter(0,.32))],
                     [(0,1,2)])
    if seed:
        main=direction(angle)
        side=UP.cross(main)*.008
        high=origin+UP*h*1.64+main*h*.43
        ear=high+main*.105+UP*.123
        grasses.emit([origin-side,origin+side,high,high-side*2,high+side*2,ear],
                     [middle,middle,tips,lime,lime,straw],[(0,1,2),(3,4,5)])


def meadow():
    rng.seed(16028)
    # Asymmetric banks, broken by two open lawns. Along the approach the
    # low bushes lead the eye into the existing footpath, not a new landmark.
    groups=[
       (-13.5,-7.2,3.4,1.75,.79),(-8.5,-8.2,2.9,1.65,1.10),
       (-5.3,-6.2,1.85,1.80,.64),(-4.5,-10.0,1.67,.80,.55),
       (7.7,-5.1,2.35,1.6,.75),(13.3,-6.4,4.03,1.6,1.00),
       (11.6,-8.7,2.67,1.38,.76),(4.25,-10.2,1.62,.7,.68),
       (-15.1,5.4,2.15,2.05,.68),(-12.3,7.6,2.0,2.28,.92),
       (-6.1,8.6,2.8,1.25,.73),(4.4,6.4,1.3,1.65,.78),
       (8.8,7.9,3.0,1.85,1.12),(15.4,8.8,1.6,1.3,.7),
    ]
    for x,z,rx,rz,h in groups:
        hummock(x,z,1.07,.96,h)
        for k in range(round(rx*rz*2.12)+3):
            a=k*2.39+jitter(-.27,.27)
            r=jitter(.17,1.0)**.5
            xx=x+rx*cos(a)*r; zz=z+rz*sin(a)*r
            w=jitter(.46,1.03)
            d=jitter(.46,.89)
            if abs(xx)>18.8-w or abs(zz)>11.83-d or min(abs(xx)-w,abs(zz)-d)<1.89:
                continue
            hummock(xx,zz,w,d,h*jitter(.61,1.18)*(1-.26*r))
    # Dry approach. Use the actual sampled surface only alongside the current
    # ramp. Tiny shoots soften the seam; preserve sight lines on CountryRoad.
    for x,z,w,d,h in [(-2.83,-14.1,.67,.69,.54),(-3.52,-13.6,.65,.61,.46),
                      (-2.57,-13.4,.48,.54,.4),(3.18,-15.28,.63,.56,.48),
                      (2.64,-14.85,.56,.53,.36),(2.68,-12.94,.53,.48,.32)]:
        hummock(x,z,w,d,h)
    for i in range(290):
        x=jitter(1.68,4.13)*rng.choice([-1,1])
        z=jitter(-17.64,-11.72)
        grass(x,z,jitter(.08,.33),i%11==0)
    for i in range(1700):
        x=jitter(-18.65,18.65); z=jitter(-11.67,11.67)
        if min(abs(x),abs(z))<1.62: continue
        # Soft-edged islands of meadow and short, open summer lawns.
        field=sin(.63*x+.38*z)+.77*cos(.73*z-.36*x)+.47*sin(x*1.21-z*.85)
        if field<-.30 and rng.random()<.78: continue
        h=jitter(.11,.26)+max(.0,field)*.08
        grass(x,z,h,i%9==0)
        if i%4==0:
            p=V((x,ground(x,z)-.007,z))
            for j in range(5):
                foliage(p,j*2.37+x,jitter(.16,.36),jitter(.041,.093),h*jitter(.36,.98),
                        leaf_shadow,tint(moss,mint,jitter(0,1)))
    for i in range(695):
        cross=rng.choice([-1,1])*jitter(1.27,2.38)
        x,z=(cross,jitter(-11.6,11.6)) if i%3==0 else (jitter(-18.65,18.65),cross)
        if min(abs(x),abs(z))>=1.27:
            grass(x,z,jitter(.055,.12) if abs(cross)<1.60 else jitter(.07,.25),i%13==0)
    for part in (bushes,leaves,grasses):
        part.finish()




def worn_trail(name, vertices, faces, colours):
    """Subdivide the existing ribbons in place only for a feathered paint edge.
    A lightly scuffed centre peels into moss on the shoulders and at the three
    lawn exits. No extra overlay, replacement ground or collision surfaces.
    """
    paint = Batch("Lane | earth")
    margins = Batch("Lane | worn verges")
    rng2 = random.Random(816)
    sand, chalk, green = c("b5a486"),c("d0bf9e"),c("92985c")
    keep=[]; keep_k=[]
    ribbons=0
    for face, ink in zip(faces,colours):
        if ink != "Dust" or len(face)!=4 or ribbons>=44:
            keep.append(face)
            keep_k.append(ink)
            continue
        # First two strips each have 18 quads. The ramp was authored last,
        # after pebble sides; distinguish it by location, not by material.
        pp=[V((vertices[k][0],vertices[k][2],-vertices[k][1])) for k in face]
        if ribbons>=36 and max(q.z for q in pp)>-11.85:
            keep.append(face)
            keep_k.append(ink)
            continue
        horizontal = 18<=ribbons<36
        along = 0 if horizontal else 2
        cross = 2 if horizontal else 0
        pp.sort(key=lambda q:q[along])
        a,b=sorted(pp[:2],key=lambda q:q[cross])
        d,e=sorted(pp[2:],key=lambda q:q[cross])
        steps=max(1,round(abs(a[along]-d[along])/.22))
        samples=8
        points=[]; fs=[]; ks=[]
        for i in range(steps+1):
            pl=a.lerp(d,i/steps)
            pr=b.lerp(e,i/steps)
            for j in range(samples+1):
                p=pl.lerp(pr,j/samples)
                u=j/samples
                x,y,z=p
                end_dist=min(18.9-abs(x),11.9-z)
                crossroad=max(0,min(1, (2.12-abs(p[along]))/.91))
                noise=.12*sin(x*4.21+cos(z*3.55))+.07*sin(z*4.10+x*1.26)+.045*cos(z*7.3)
                edge=(1-abs(2*u-1))
                # Quads share edge colours, even where the daylight catches the ramp.
                tone=0 if i==0 or i==steps else rng2.uniform(-.10,.10)
                clearance=max(edge, .81*crossroad)
                worn=min(1,max(0,min(clearance*2.55,end_dist*.42)+
                                       (noise+tone)*min(1,clearance*4,max(0,end_dist)*2)))
                soil=tint(sand,chalk,.35+tone*1.2+noise*.86+.21*cos(x*3.22-z*1.57))
                ks.append(tint(green,soil,worn))
                points.append(p)
                if i*j:
                    k=i*(samples+1)+j
                    face0=(k-samples-2,k-1,k,k-samples-1)
                    fs.append(face0[::-1] if horizontal else face0)
        # Keep both the coloured shoulders and the walking surface legible in
        # Godot when mesh decimation simplifies the coplanar path at a distance.
        # Shared positions preserve the original flush joints.
        for batch,lo,hi in ((margins,0,2),(paint,2,6),(margins,6,8)):
            band=[p for p in range(len(points)) if lo<=p%(samples+1)<=hi]
            remap={q:i for i,q in enumerate(band)}
            faces1=[tuple(remap[q] for q in face1) for face1 in fs if all(q in remap for q in face1)]
            batch.emit([points[i] for i in band],[ks[i] for i in band],faces1)
        ribbons+=1
    assert ribbons==44, ribbons
    paint.finish()
    margins.finish()
    return keep,keep_k


def export():
    for name,(vertices,faces,colors) in kit.buckets.items():
        faces,colors=worn_trail(name,vertices,faces,colors)
        # Bake a single palette surface per logical group instead of creating
        # one render submission per soil or pebble colour.
        lut={}
        pos,idx,rgba=[],[],[]
        for face,color in zip(faces,colors):
            polygon=[]
            for src in face:
                key=(src,color)
                if key not in lut:
                    lut[key]=len(pos)
                    pos.append(vertices[src])
                    rgba.append(kit.col(kit.PALETTE[color]))
                polygon.append(lut[key])
            idx.append(tuple(polygon))
        base.mesh(name,pos,idx,rgba,palette,smooth_normals=False)
    bpy.context.scene.unit_settings.system="METRIC"
    out=ROOT/"assets/village/C06_Fields.glb"
    src=ROOT/"source_blender/village/C06_Fields.blend"
    src.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format="GLB",export_yup=True,
                              export_vertex_color="MATERIAL",export_animations=False)


tracks()
approach()
meadow()
export()
