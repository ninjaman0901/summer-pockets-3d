"""Build the original C02 dry dam crest and reservoir shore. Use AFTER build_village_ground.py.

    blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/build_c02_dam.py

No source artwork, textures or scripts from any external game are used. C02 is authored
around this project's local place anchor. Y is height; +Z walks back to ReservoirWalk.
"""
import sys, json, struct, random
import math
from pathlib import Path
from math import pi, sin, cos
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build_landmarks as k
from build_landmarks import box, beam, tube, pts, colbox
import build_island_p0 as base

DATA = ROOT / "assets" / "village"
SRC = ROOT / "source_blender" / "village"
SRC.mkdir(parents=True, exist_ok=True)
site = next(p for p in json.loads((DATA/"places.json").read_text()) if p["id"] == "C02_Dam")
X, Y, Z = site["p"]
assert (X, Y, Z, site["yaw"]) == (-247, 6.65, -98, 0)
rng = random.Random(16902)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
k.buckets.clear()
k.PALETTE.update(
    Linen="e4debd", Chalk="f6f1e0", Zinc="b0bfbe", Fir="436866", LightFir="618885",
    DeepFir="314a4c", Moss="7f9845", Juniper="446139", Spring="a2bc59", Lichen="bec66a",
    Rust="b1714d", Cinnabar="dc5634", Sunset="ee8150", Tar="38474c",
    Silty="828375", BaseRock="68746d", BeachRock="a4a38d", Flax="ded1a2",
    Slope="9d9b87", SlopeDark="737f79", SlopeLight="b3b49d", Pave="c9c6af",
    Grain="99866b", Fescue="a5b15d", Iris="9c97cf", IrisCool="6f87bf",
    PaleWalk="bdbba9", PaleWalkWarm="cec6b5",
    Pine="835d3f", PineSun="b88858", PineDark="503d32", Khaki="cdc390",
    RoseOrange="de6546", ElectricBlue="568399", Cobalt="3c606d", Bronze="c69b4b",
)

def ground_table():
    """Read the actual exported ground, not a new analytic approximation."""
    raw=(DATA/"ground.glb").read_bytes()
    assert raw[:4] == b"glTF"
    n = struct.unpack_from("<I",raw,12)[0]
    doc = json.loads(raw[20:20+n])
    base_offset = 28+n
    def acc(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        off = base_offset+v.get("byteOffset",0)+a.get("byteOffset",0)
        assert a["componentType"] == 5126 and a["type"] == "VEC3"
        stride = v.get("byteStride",12)
        return (struct.unpack_from("<fff",raw, off+i*stride) for i in range(a["count"]))
    g = next(m for m in doc["meshes"] if m["name"] == "IslandGround-col")
    assert len(g["primitives"]) == 1
    coords = acc(g["primitives"][0]["attributes"]["POSITION"])
    return {(round(x), round(z)):y for x,y,z in coords if abs(x-X)<90 and abs(z-Z)<60}

height_map = ground_table()
def bed(x,z):
    """Exact 2 m alternating diagonal at this site's coordinates."""
    i=math.floor((x+X)/2)*2
    j=math.floor((z+Z)/2)*2
    u=(x+X-i)*.5; v=(z+Z-j)*.5
    if ((i+790)//2 + (j+344)//2)&1:
        if u+v>1:i,j,u,v=i+2,j+2,u-1,v-1
    elif u>v:i,u=i+2,u-1
    else:j,v=j+2,v-1
    return ((1-abs(u)-abs(v))*height_map[i,j]+abs(u)*height_map[i+(2 if u>=0 else -2),j]
            +abs(v)*height_map[i,j+(2 if v>=0 else -2)]-Y)

def block(g, material, x,y,z, w,h,d, yaw=0):
    box(g, material, (x,y,z),(w,h,d),yaw)

def post(g,m,x,z,y,h,r):
    tube(g,m,(x,y,z),(x,y+h,z),r,seg=8)

def upright_ring(g, center, r, radius, count, color, phase=0):
    x,y,z=center
    def p(i):
        a=i*2*pi/count+phase
        return (x+r*cos(a),y+r*sin(a),z)
    for j in range(count):
        tube(g,color(j),p(j),p(j+1),radius,seg=8)

def rock(x,z,size):
    """Angular granite shoulders with a buried course; no suspended shoreline stones."""
    y=bed(x,z)-.09
    n=rng.choice([5,6,7]); theta=rng.uniform(0,pi)
    w,h,d=size*rng.uniform(.8,1.2),size*rng.uniform(.42,.93),size*rng.uniform(.55,1.0)
    pile=[]
    angles=[theta+j*2*pi/n+rng.uniform(-.13,.13) for j in range(n)]
    for t,scale in [(-.9,1.),(.37, .94),(1.,.57)]:
        for a in angles:
            r=scale*rng.uniform(.88,1.12)
            pile.append((x+w*cos(a)*r, y+h*(t+rng.uniform(-.11,.11)), z+d*sin(a)*r))
    faces=[tuple(range(3*n-1,2*n-1,-1)),tuple(range(n))]
    for m in (0,n):
        for i in range(n):
            k=(i+1)%n
            faces.append((m+i,m+i+n,m+k+n,m+k))
    pts("Bank_Granite",rng.choice(["BaseRock","Silty","SlopeDark","BeachRock","GraniteWarm"]),pile,faces)

def reed(x,z,scale,flower=False):
    y=bed(x,z)-.065
    col=rng.choice(["Moss","Spring","Juniper","Fescue","Lichen"])
    leaves=[]
    for j in range(rng.randrange(6,11)):
        theta=2.4*j+x
        r=scale*rng.uniform(.11,.46)
        w=scale*rng.uniform(.022,.057); h=scale*rng.uniform(.51,1.31)
        dx,dz=cos(theta)*r,sin(theta)*r
        sx,sz=-sin(theta)*w,cos(theta)*w
        a=(x+dx*.12+sx,y,z+dz*.12+sz); b=(x+dx*.12-sx,y,z+dz*.12-sz)
        c=(x+dx*.55-sx*.75+.06*scale, y+h*.67, z+dz*.55-sz*.75)
        d=(x+dx*.55+sx*.75+.06*scale, y+h*.67, z+dz*.55+sz*.75)
        tip=(x+dx+.17*scale,y+h,z+dz)
        # Each blade has a front and reverse side rather than making stone/glass two-sided.
        leaves.extend([a,b,c,d,tip, a,b,c,d,tip])
    faces=[]
    for i in range(0,len(leaves),10):
        faces += [(i,i+1,i+2,i+3),(i+3,i+2,i+4),(i+8,i+7,i+6,i+5),(i+9,i+7,i+8)]
    pts("Reed_Clusters",col,leaves,faces)
    if flower:
        for j in range(3):
            w=scale*.08; h=scale*(1.1+j*.09)
            dx=x+.13*scale+cos(j*2.1)*scale*.13; dz=z+sin(j*2.1)*scale*.13
            tube("Iris_Clumps","Juniper",(x,y,z),(dx,y+h,dz),.008,seg=4)
            for i in range(3):
                t=i*2*pi/3+j*.64
                tube("Iris_Clumps", "Iris" if j%2==0 else "IrisCool",
                     (dx,y+h,dz),(dx+w*cos(t),y+h+w*.42,dz+w*sin(t)),w*.35,w*.64,seg=4)
            post("Iris_Clumps","FadedSafety",dx,dz,y+h,w*.86,w*.24)

def clustered_shore():
    """Sample real water/terrain crossings outside the sloped dam and place broken banks."""
    level=5.5-Y
    # Along the near edge, find the last dry-to-wet crossing by working out from inside,
    # not a fictitious elliptic silhouette. Avoid planting on the crest footprint.
    for side in [-1,1]:
        x=16.8
        while x<54:
            x+=rng.uniform(.78,2.08)
            u=x*side
            center=-24-.182*u
            if bed(u,center)>=level:continue
            lo,hi=center,min(center+31,12)
            if bed(u,hi)<level:continue
            for _ in range(11):
                m=(lo+hi)*.5
                if bed(u,m)<level:lo=m
                else:hi=m
            z=hi
            if z>1. or (u>0 and z<-16):continue
            if rng.random()<.79:rock(u,z,rng.uniform(.36,1.04))
            for _ in range(rng.randint(2,4)):
                xx=u+rng.uniform(-.58,.58); zz=z+rng.uniform(-.47,.94)
                if abs(xx)<16.6:continue
                reed(xx,zz,rng.uniform(.38,.97),rng.random()<.06)
    for s in [-1,1]:
        for j in range(19):
            x=s*rng.uniform(15.3,18.65); z=rng.uniform(-7.7,-5.1)
            if abs(x)<16.5 and z>-6.01:continue
            rock(x,z,rng.uniform(.31,.74))
        for _ in range(29):
            reed(s*rng.uniform(16.6,18.7),rng.uniform(-6.1,-3.6),rng.uniform(.35,1.13))
    for x in [-15.0,-12.1,-6.8,-4.7,5.6,13.3,15.6]:
        for _ in range(6):
            reed(x+rng.uniform(-.63,.63),rng.uniform(-1.54,-.48),rng.uniform(.32,.74),rng.random()<.14)

    # Far coves get groups placed against real wet/dry crossings, not one
    # ring at constant spacing. The west trail lies beyond the grassy saddle.
    for anchor,sign in [(-63,1),(-59,1),(-53,1),(-49,1),(-61,-1),(-44,-1),
              (-34,-1),(-17,-1),(-7,-1),(0,-1),(14,-1),(28,-1),(36,-1),
              (41,-1),(57,-1),(61,1),(54,1),(33,1)]:
        for j in range(rng.randrange(3,7)):
            x=anchor+rng.uniform(-2.5,2.5)
            start=int(-23-.19*x)
            wet=next((z for z in (start, start-2, start-4, start-6) if bed(x,z)<level),None)
            if wet is None: continue
            dry=next((wet+k*sign for k in range(1,34) if bed(x,wet+k*sign)>level),None)
            if dry is None: continue
            for _ in range(12):
                c=(dry+wet)*.5
                if bed(x,c)>level:dry=c
                else:wet=c
            if rng.random()<.78:rock(x,dry,rng.uniform(.44,1.43))
            for _ in range(rng.randrange(1,4)):
                xx=x+rng.uniform(-.7,.7)
                zz=dry+sign*rng.uniform(-.49,.92)
                if abs(bed(xx,zz)-level) < .54:
                    reed(xx,zz,rng.uniform(.49,1.29))

def access_walk():
    """Sandy track with broken verge links the actual ReservoirWalk to a level crest."""
    def cross(z,t):
        l=max(0.,min(1.,(z+2)/18))
        x=-1.65*math.sin(pi*l)**2+t*(1.12+.38*math.cos(l*pi)**2+.07*math.sin(z*1.2))
        return (x,bed(x,z)+.024,z)
    for j in range(48):
        z=-2.055+j*.378
        nz=z+.378
        for u,v,m in [(-1.13,-1.,"Grain"),(-1.,-.88,"SandClay"),(-.88,.89,"WalkSand"),(.89,1.,"SandClay"),(1.,1.12,"Grain")]:
            pts("Dirt_Approach_"+m,m,[cross(z,u),cross(nz,u),cross(nz,v),cross(z,v)],[(0,1,2),(0,2,3)])
        if j>16 and j<42 and rng.random()<.66:
            p=cross(z,rng.choice([-1.,1.])*rng.uniform(1.27,1.5))
            reed(p[0],z,rng.uniform(.14,.33))
    for s in [-1,1]:
        for j in (2,6,10,14):
            u,h,z=cross(j,1.44*s)
            block("Waystones","SlopeDark",u,h+.16,z,.21,.46,.21)
            block("Waystones","SlopeLight",u,h+.363,z,.25,.09,.245)
            if j==14:
                block("Waystones","Chalk",u,h+.285,z,.213,.047,.215)
            colbox("Waystones",(u,h+.17,z),(.21,.47,.21))

def apron():
    # Thirty-three metres of walks. Ground underneath is the level collision,
    # with a 2.7 cm top finish. Clear access is > 3 m on the entire crest.
    for j in range(22):
        x=-15.75+j*1.5
        tone=rng.choice(["Pave","PaleWalk","Pave","PaleWalkWarm"])
        block("Dam_Walk",tone,x,-.048,-3.94,1.486,.15,3.84)
        block("Dam_Walk","GraniteJoint",x+.743,-.012,-3.94,.015,.065,3.79)
        block("Dam_Walk","SlopeLight",x,-.045,-2.075,1.485,.11,.09)
        block("Crest_Curb","GranitePale",x,.042,-5.82,1.49,.22,.34)
        block("Crest_Curb","GraniteJoint",x,.0,-5.995,1.485,.12,.055)
    # Continuous concrete apron with sloping riprap cells, each casting its own small bevel.
    # The east pad approaches the water more gently. Taper the revetment
    # there to meet the terrain, instead of clipping the last rows into grass.
    def emb(x,d,lift=0):
        span = 3.44+.455*min(10,max(0,x-1))
        return (x,.06-d*1.68+lift,-5.98-d*span)
    dx = 32.96/33
    for j in range(6):
        for i in range(33):
            p,q=-16.48+i*dx,-16.48+(i+1)*dx
            a,b=p+.014,q-.014
            c,d=j/6+.004,(j+1)/6-.004
            t,u=j/6,(j+1)/6
            pts("Embankment","BaseRock",[emb(p,t),emb(q,t),emb(q,u),emb(p,u)],[(0,1,2),(0,2,3)])
            h=rng.uniform(.021,.034)
            vertices=[emb(a,c,h),emb(b,c,h),emb(b,d,h),emb(a,d,h)]
            borders=[emb(a-.012,c-.003),emb(b+.012,c-.003),emb(b+.012,d+.003),emb(a-.012,d+.003)]
            m=rng.choice(["SlopeDark","BaseRock","Silty"]) if j>=4 else rng.choice(["SlopeLight","Slope","StoneShadow","GraniteWarm"])
            pts("Riprap",m,vertices+borders,[(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    for kx in (-16.48,16.48):
        foot=emb(kx,1)
        vs=[emb(kx,0),foot,(kx,-2.35,foot[2]),(kx,-2.35,-5.98)]
        pts("Embankment","SlopeDark",vs,[(3,2,1,0) if kx>0 else (0,1,2,3)])
    # Guard follows the concrete curb, interrupted only by the gated intake.
    for u,v,n in [(-16.4,-11.7,2),(-8.5,16.4,12)]:
        for i in range(n+1):
            x=u+(v-u)*i/n
            block("Guard","SteelShade",x,.165,-5.826,.19,.072,.19)
            post("Guard","LightFir",x,-5.826,.155,.832,.042)
            post("Guard","Linen",x,-5.826,.838,.086,.048)
        for y,r in [(.57,.022),(.987,.042)]:
            tube("Guard","LightFir",(u,y,-5.826),(v,y,-5.826),r,seg=8)
        colbox("CrestGuard",((u+v)*.5,.48,-5.826),(v-u,1.20,.34))
    for j in (-15,-6,6,15):
        block("Drainage","Tar",j,.031,-2.38,.88,.014,.32)
        for i in range(9):
            block("Drainage","SteelShade",j-.385+i*.096,.043,-2.38,.032,.02,.31)

def waterworks():
    x=-10.10
    for s in (-1,1):
        xx=x+1.55*s
        block("Sluice","SlopeDark",xx,-.86,-7.17,.32,2.35,3.75)
        block("Sluice","ConcreteEdge",xx,.273,-7.23,.395,.18,3.85)
        block("Sluice","Gunmetal",xx,.905,-5.75,.16,1.59,.17)
        for t in (.55,1.15):
            block("Sluice","FadedSafety",xx,t,-5.75,.166,.12,.174)
        block("Sluice","Tar",xx,1.712,-5.75,.23,.08,.24)
    block("Sluice","LightFir",x,-.26,-6.025,2.92,2.0,.14)
    for j in range(7):
        block("Sluice","DeepFir",x-1.2+j*.4,-.26,-5.945,.051,1.98,.058)
    for v in [-.12,.58]:
        block("Sluice","Fir",x,v,-5.862,2.94,.097,.1)
    block("Sluice","LightFir",x,1.40,-5.78,3.22,.20,.29)
    block("Sluice","SteelShade",x,1.52,-5.78,3.40,.066,.38)
    block("Sluice","Cobalt",x,1.10,-5.78,.36,.52,.34)
    post("Sluice","Gunmetal",x,-5.78,.63,1.49,.042)
    post("Sluice","Cinnabar",x,-5.78,2.06,.10,.055)
    wheel=(x,1.06,-5.43)
    upright_ring("Sluice",wheel,.306,.034,22,lambda j:"Cinnabar")
    tube("Sluice","Tar",(x,1.06,-5.78),(x,1.06,-5.39),.078)
    for i in range(5):
        a=i*2*pi/5
        tube("Sluice","RoseOrange",wheel,(x+.303*cos(a),1.06+.303*sin(a),-5.43),.019,seg=6)
    tube("Sluice","Bronze",(x,1.06,-5.391),(x,1.06,-5.353),.048,seg=6)
    colbox("SluiceStop",(x,.75,-5.74),(3.32,1.98,.5))
    colbox("IntakeChamber",(x,-.70,-7.78),(3.33,1.88,3.6))
    # Real water staff has a visible zero graduation at the 5.5m pond level.
    u=x+1.56
    block("Gauge","Chalk",u,-.37,-9.198,.22,2.78,.066)
    block("Gauge","DarkSteel",u,-.395,-9.13,.122,2.78,.084)
    for i in range(-4,20):
        w=.152 if i%5==0 else .081
        block("Gauge","Cinnabar" if i%5==0 else "Tar",u+.10-w*.5,-1.15+i*.10,-9.24,w,.021,.028)
    # The public-facing lifebuoy and two-tone bands sit below the horizon line.
    center=(6.06,.935,-5.535)
    post("LifeRing","Cobalt",6.06,-5.72,.16,1.33,.042)
    block("LifeRing","Cobalt",6.06,1.19,-5.663,.35,.09,.21)
    upright_ring("LifeRing",center,.339,.080,32,lambda j:"Chalk" if (j+1)%8<2 else "Cinnabar",pi/32)
    upright_ring("LifeRing",center,.437,.012,28,lambda j:"Flax")
    for i in range(4):
        a=pi*.5*i
        beam("LifeRing","Chalk",(6.06+.33*cos(a),.935+.33*sin(a),-5.53),
             (6.06+.442*cos(a),.935+.442*sin(a),-5.53),.029)

def bench(x,z):
    for i in (-1,1):
        u=x+.86*i
        block("Bench","Gunmetal",u,.25,z,.10,.48,.48)
        block("Bench","Gunmetal",u,.615,z+.231,.08,.94,.076)
        block("Bench","SteelShade",u,.09,z,.16,.09,.61)
    for i in range(4):
        v=z-.22+.147*i
        block("Bench","PineSun" if i%2 else "FloorOak",x,.475,v,2.25,.095,.132)
        for s in (-1,1):
            tube("Bench","Brass",(x+s*.86,.516,v),(x+s*.86,.532,v),.017,seg=6)
    for i in range(2):
        block("Bench","PineSun",x,.761+i*.191,z+.175,2.24,.174,.084)
    colbox("BenchSeat",(x,.455,z),(2.23,.92,.56))

def shelter():
    # Low Japanese timber rest stop, landward of the crest's uninterrupted walk.
    X0,Z0=10.23,.14
    block("Pavilion","GraniteWarm",X0,-.081,Z0,5.43,.23,3.74)
    for u in [-1,1]:
        for v in [-1,1]:
            x,z=X0+u*2.12,Z0+v*1.22
            block("Pavilion","SlopeDark",x,.169,z,.316,.28,.316)
            block("Pavilion","GranitePale",x,.324,z,.341,.074,.341)
            block("Pavilion","Pine",x,1.435,z,.176,2.32,.176)
            block("Pavilion","PineDark",x,2.194,z,.225,.176,.225)
            beam("Pavilion","PineSun",(x,1.872,z),(x-u*.62,2.47,z),.116)
            beam("Pavilion","Pine",(x,1.96,z),(x,2.52,z-v*.62),.112)
            colbox("PavilionPiers",(x,1.29,z),(.24,2.57,.24))
        block("Pavilion","Pine",X0,2.394,Z0+u*1.22,5.12,.20,.185)
        block("Pavilion","Pine",X0+u*2.12,2.535,Z0,.185,.173,3.47)
        block("Pavilion","PineDark",X0+u*2.12,2.81,Z0,.136,.69,.156)
        block("Pavilion","PineDark",X0,2.44,Z0+u*2.12,5.94,.164,.127)
        # Standing-seam gabled roof.
        for j in range(17):
            x=X0-2.87+j*5.74/16
            beam("Pavilion","PineSun",(x,3.09,Z0),(x,2.39,Z0+u*2.10),.075,.092)
        a=(X0,3.201,Z0); b=(X0,2.484,Z0+u*2.16)
        beam("Pavilion","LightFir",a,b,5.96,.129)
        for j in range(17):
            x=X0-2.933+j*5.866/16
            tube("Pavilion","Fir",(x,3.26,Z0),(x,2.55,Z0+u*2.16),.028,seg=6)
        block("Pavilion","DeepFir",X0,2.485,Z0+u*2.175,6.01,.152,.11)
        for v in [-1,1]:
            x=X0+v*2.96
            beam("Pavilion","DeepFir",(x,3.20,Z0),(x,2.47,Z0+u*2.19),.115,.18)
    tube("Pavilion","DeepFir",(X0-3.04,3.241,Z0),(X0+3.04,3.241,Z0),.136,seg=9)
    bench(X0,Z0+.415)
    # Back rail; open on three sides.
    block("Pavilion","Pine",X0,.823,Z0+1.22,4.26,.12,.136)
    block("Pavilion","PineSun",X0,.894,Z0+1.22,4.26,.032,.155)
    block("Pavilion","Pine",X0,.27,Z0+1.22,4.26,.11,.1)
    for i in range(13):
        block("Pavilion","Pine",X0-1.942+i*.323,.56,Z0+1.22,.057,.51,.068)
    colbox("PavilionBack",(X0,.47,Z0+1.22),(4.3,.99,.125))
    for j in range(14):
        reed(X0+rng.uniform(-2.68,2.67),Z0+rng.uniform(2.02,2.66),rng.uniform(.25,.59),j%6==3)

def entry_sign():
    # Lettering converted to geometry; the font file is not packed or distributed.
    x,z=2.28,4.63
    for s in (-1,1):
        block("Marker","PineDark",x+s*.72,.759,z,.145,1.735,.15)
        block("Marker","GranitePale",x+s*.72,.136,z,.238,.315,.234)
    block("Marker","Pine",x,1.137,z+.048,2.05,.723,.12)
    block("Marker","DeepFir",x,1.14,z+.111,1.81,.546,.036)
    block("Marker","LightFir",x,1.589,z+.052,2.26,.105,.429)
    colbox("ApproachSign",(x,.784,z),(2.03,1.664,.256))
    for dx in (-.82,.82):
        for u in (-.193,.193):
            tube("Marker","Brass",(x+dx,1.14+u,z+.121),(x+dx,1.14+u,z+.147),.022,seg=6)
    # Vertical arrow head along +Y identifies the way forward.
    beam("Marker","Linen",(x-.602,1.018,z+.148),(x-.602,1.254,z+.148),.042)
    for s in [-1,1]:
        beam("Marker","Linen",(x-.602+s*.088,1.162,z+.148),(x-.602,1.254,z+.148),.042)
    font = next((p for p in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
             "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Bold.otf",
             "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"] if Path(p).is_file()),None)
    if font:
        bpy.ops.object.text_add(location=(x+.142,-z-.142,1.155),rotation=(pi/2,0,0))
        o=bpy.context.object; o.name="ReservoirMarker"
        curve=o.data; curve.body="ため池"; curve.size=.72
        curve.font=bpy.data.fonts.load(font)
        curve.align_x="CENTER"; curve.align_y="CENTER"; curve.extrude=.004; curve.resolution_u=3
        curve.materials.append(k.mat("Chalk"))
        bpy.ops.object.convert(target="MESH")
        # CJK font metrics vary between OSes; size to a fixed face.
        bpy.context.view_layer.update()
        scale=min(1.04/max(o.dimensions.x,.001),.326/max(o.dimensions.z,.001))
        o.scale=(scale,scale,scale)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    else:
        # Original reed-and-ripple symbol fallback.
        for i in range(2):
            for j in range(8):
                def wave(t):return (x-.36+t*.127,1.064+.072*i+.033*sin(t*1.9),z+.144)
                beam("Marker","Chalk",wave(j),wave(j+1),.024)
    for j in range(14):
        reed(x+rng.uniform(-.81,1.11),z+rng.uniform(-.22,.58),rng.uniform(.23,.47),j%5==0)

def assemble():
    # One vertex-colour shader per mesh rather than a draw for every reed colour.
    common=base.create_material("Reservoir palette",roughness=.86)
    for group in k.buckets:
        if group.endswith("-colonly"):
            k.build_mesh(group)
            continue
        vv,ff,mm=k.buckets[group]
        colors=[None]*len(vv)
        for face,m in zip(ff,mm):
            assert m in k.PALETTE,m
            c=k.col(k.PALETTE[m])
            for i in face:
                colors[i]=c
        assert None not in colors
        base.mesh(group,vv,ff,colors,common,smooth_normals=False)
    bpy.context.scene.unit_settings.system="METRIC"
    bpy.ops.wm.save_as_mainfile(filepath=str(SRC/'C02_Dam.blend'),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(DATA/'C02_Dam.glb'), export_animations=False,
                              export_vertex_color="MATERIAL",export_yup=True)

k.PALETTE["DarkSteel"]="49595d"
access_walk()
apron()
waterworks()
shelter()
entry_sign()
clustered_shore()
assemble()

