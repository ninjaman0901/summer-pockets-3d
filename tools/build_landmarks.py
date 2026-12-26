"""Original landmark mesh generator. blender -b -t 4 -P tools/build_landmarks.py -- [port|kato_house|lighthouse] [--preview|--preview-only]"""
import bpy
import math
import os
import random
import sys
from mathutils import Vector
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "landmarks")
PROOF = os.path.join(ROOT, "proof")
rng = random.Random(48262)
buckets = defaultdict(lambda: ([], [], []))
mats = {}
pi = math.pi

PALETTE = {
    "PaperIvory": "ebdfbd", "WarmPlaster": "e0d5b3", "PlasterBand": "dcd2ba",
    "InkTimber": "473c39", "CedarEnd": "765849", "CedarMellow": "9d7960",
    "FloorOak": "b58d66", "FloorOakPale": "c49d71", "SlatShade": "85634f",
    "KawaraLight": "637384", "KawaraMid": "536575", "KawaraDark": "455666",
    "DeepGlass": "4c6575", "PoolGlass": "8ab0be", "GlazedTeal": "679398",
    "NorenIndigo": "45627f", "SeafoamPaper": "edf3d2", "SillStone": "9c9b92",
    "WalkStone": "b7b1a3", "WalkSand": "c3b8a2", "StoneShadow": "88867e",
    "LocalGraniteAji": "9b9b95", "GraniteWarm": "b4aca0", "GraniteCool": "a5adb0",
    "GranitePale": "bcb9af", "GraniteEdge": "c9c8bd", "GraniteJoint": "858a88",
    "FreshLime": "f1eee1", "SteelShade": "758b92", "Gunmetal": "4d6870",
    "Galvanized": "a8b7b5", "WeatheredCopper": "438583", "LampCoral": "d96f57",
    "FenderAmber": "deaa52", "Rubber": "3e454a", "Brass": "c5a370",
    "ChannelConcrete": "aaa9a0", "ApronPave": "b6b3a6", "BasaltWet": "626f72",
    "ConcreteEdge": "c6c3b3", "FadedSafety": "e5b64f", "OldWhite": "ede4d0",
    "PaintMarine": "619194", "PaintAqua": "86acab", "Bootstripe": "3b6474",
    "DeepBoat": "486573", "BoatTrim": "f6e6c5", "MeshCream":"dfd6b5",
    "SandClay": "a49274", "Earth": "85755f", "LeafDark": "657e52",
    "LeafMint": "88a365", "LeafSun": "a6b976", "Bark": "82705b",
    "GrassCourt": "a4a975", "GrassPale":"b9bc90", "RedEarthen": "a8715b",
    "Straw": "cbb38b", "DrainBlack":"444e51", "WaterBasin":"718e88",
}
def srgb(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def col(s):
    return tuple(srgb(int(s[i:i+2],16)/255) for i in (0,2,4)) + (1,)
def mat(n):
    if n in mats:
        return mats[n]
    m=bpy.data.materials.new(n)
    m.diffuse_color=col(PALETTE.get(n,"58edb6"))
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=m.diffuse_color
    p.inputs["Roughness"].default_value=.77
    if n in {"Galvanized","WeatheredCopper","Brass","SteelShade","Gunmetal"}:
        p.inputs["Metallic"].default_value=.24
        p.inputs["Roughness"].default_value=.42
    if n in {"PoolGlass","DeepGlass","GlazedTeal","WaterBasin"}:
        p.inputs["Roughness"].default_value=.24
        p.inputs["Metallic"].default_value=.13
    if n in {"SeafoamPaper","FreshLime"}:
        p.inputs["Roughness"].default_value=.80
    mats[n]=m
    return m

def pts(group, material, vs, faces):
    vv, ff, mm = buckets[group]
    k=len(vv)
    vv.extend((x,-z,y) for x,y,z in vs)
    ff.extend(tuple(k+i for i in face) for face in faces)
    mm.extend([material]*len(faces))

def box(g,n,c,d,a=0):
    x,y,z=c
    w,h,t=[v/2 for v in d]
    co,si=math.cos(a),math.sin(a)
    local=[(-w,-h,-t),(w,-h,-t),(w,h,-t),(-w,h,-t),
           (-w,-h,t),(w,-h,t),(w,h,t),(-w,h,t)]
    vs=[(x+i*co-k*si,y+j,z+i*si+k*co) for i,j,k in local]
    pts(g,n,vs,[(3,2,1,0),(4,5,6,7),(0,4,7,3),(5,1,2,6),(0,1,5,4),(3,7,6,2)])

def beam(g,n,a,b,width,depth=None):
    a,b=Vector(a),Vector(b)
    f=(b-a).normalized()
    cross=f.cross(Vector((0,0,1)))
    if cross.length<.01:
        cross=f.cross(Vector((0,1,0)))
    u=cross.normalized()*(width/2)
    v=f.cross(u).normalized()*((depth if depth else width)/2)
    vs=[a-u-v,a+u-v,a+u+v,a-u+v,b-u-v,b+u-v,b+u+v,b-u+v]
    pts(g,n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

def tube(g,n,a,b,r1,r2=None,seg=12,phase=0):
    a,b=Vector(a),Vector(b)
    f=(b-a).normalized()
    cross=f.cross(Vector((0,0,1)))
    if cross.length<.01:
        cross=f.cross(Vector((0,1,0)))
    u=cross.normalized()
    v=f.cross(u).normalized()
    r2=r1 if r2 is None else r2
    vs=[point+rad*(math.cos(phase+i*2*pi/seg)*u+math.sin(phase+i*2*pi/seg)*v)
        for point,rad in ((a,r1),(b,r2)) for i in range(seg)]
    faces=[tuple(range(seg-1,-1,-1)),tuple(range(seg,seg*2))]
    faces.extend((i,(i+1)%seg,(i+1)%seg+seg,i+seg) for i in range(seg))
    pts(g,n,vs,faces)

def poly_floor(g,n,xz,y,d):
    # Input polygon winds counterclockwise in plan X/Z; top normal is +Y.
    count=len(xz)
    vs=[(x,y+h,z) for h in (-d,0) for x,z in xz]
    faces=[tuple(range(count)),tuple(range(2*count-1,count-1,-1))]
    faces.extend((i,count+i,count+(i+1)%count,(i+1)%count) for i in range(count))
    pts(g,n,vs,faces)

def colbox(name,c,d,a=0):
    box(name+"-colonly","CollisionProxy",c,d,a)
def colcyl(name,x,z,y1,y2,r):
    tube(name+"-colonly","CollisionProxy",(x,y1,z),(x,y2,z),r,seg=20)

def rail(g,a,b,height=.9,board="Galvanized",post="Gunmetal",rails=(.48,.9),pitch=1.5):
    ax,ay,az=a; bx,by,bz=b
    steps=max(1,math.ceil(math.hypot(ax-bx,az-bz)/pitch))
    for i in range(steps+1):
        t=i/steps
        x,y,z=ax+(bx-ax)*t,ay+(by-ay)*t,az+(bz-az)*t
        box(g,"ConcreteEdge",(x,y+.025,z),(.17,.05,.17))
        box(g,post,(x,y+height/2,z),(.062,height,.062))
    for dy in rails:
        beam(g,board,(ax,ay+dy,az),(bx,by+dy,bz),.048)

def rounded_bush(g,x,y,z,scale=1):
    for dx,dz,height,rad in ((-.28,0,.32,.40),(.20,-.15,.34,.42),(.37,.2,.25,.30),(-.08,.29,.28,.37),(0,0,.48,.47)):
        px,pz=x+dx*scale,z+dz*scale
        lo,mid,hi=(px,y+.12*scale,pz),(px,y+height*scale,pz),(px,y+(height+.25)*scale,pz)
        tube(g,"LeafDark",lo,mid,rad*.80*scale,rad*scale,9)
        tube(g,rng.choice(("LeafMint","LeafMint","LeafSun")),mid,hi,rad*scale,rad*.42*scale,9)

def build_port():
    g="QuayConcrete"
    poly_floor(g,"ChannelConcrete",[(.55,4.8),(4.55,4.8),(4.55,14.95),(4.25,15.45),(.85,15.45),(.55,15)],0,2.5)
    colbox("QuayDeck", (2.55,-.24,10.10),(4,.48,10.60))
    # Deck saw cuts and an independent tide line down the actual seaward faces.
    for z in [5.5,7.1,8.7,10.3,11.9,13.5,15.1]:
        box(g,"BasaltWet",(2.55,.006,z),(3.9,.012,.025))
    for x in (.55,4.55):
        box(g,"BasaltWet",(x,-1.68,10.12),(.035,.40,10.35))
        box(g,"ConcreteEdge",(x,.085,10.06),(.17,.17,10.5))
    box(g,"ConcreteEdge",(2.55,.08,15.37),(3.43,.16,.16))
    # Concrete defenses taper into moving water, visually beneath pier.
    for i in range(11):
        z=5.5+i*.91
        for s in (-1,1):
            x=2.55+s*(2.15+rng.uniform(.02,.25))
            a=rng.uniform(-.5,.5)
            box("WaveArmor",rng.choice(("BasaltWet","ChannelConcrete","SlateWet")) if i%5==0 else rng.choice(("BasaltWet","ChannelConcrete")),(x,-1.62,z),(.80,.68,.64),a)
            beam("WaveArmor","ChannelConcrete",(x-.33,-2.01,z-.19),(x+.32,-1.18,z+.19),.31)
    # Concrete curb and rails on the landward apron.
    for label,x0,x1 in (("WestApron",-8.63,.18),("EastApron",4.94,8.66)):
        box(g,"ConcreteEdge",((x0+x1)/2,.13,4.63),(x1-x0,.26,.34))
        rail("GalvanizedQuayside",(x0,.24,4.63),(x1,.24,4.63),height=.83,pitch=1.47)
        colbox(label,((x0+x1)/2,.56,4.63),(x1-x0,1.12,.26))
    for name,x in (("QuayWest",.59),("QuayEast",4.51)):
        rail("GalvanizedQuayside",(x,.14,4.98),(x,.14,15.16),pitch=1.59)
        colbox(name,(x,.55,10.07),(.18,1.1,10.15))
    rail("GalvanizedQuayside",(.76,.15,15.25),(4.33,.15,15.25),pitch=1.25)
    colbox("QuayEnd",(2.55,.57,15.26),(3.73,1.14,.18))
    # Bollards, vertical fenders and worn deck-weathering accents.
    for z in (5.78,8.03,11.04,13.94):
        tube("MooringBollards","Gunmetal",(4.16,.018,z),(4.16,.20,z),.14,seg=10)
        tube("MooringBollards","Rubber",(4.16,.16,z),(4.16,.23,z),.185,.16,10)
        box("TideFenders","Rubber",(4.62,-.91,z),(.20,1.28,.37))
        box("TideFenders","FenderAmber",(4.737,-.61,z),(.035,.21,.39))
    for i in range(19):
        x=rng.uniform(-8,8); z=rng.uniform(-2.9,4.4)
        box("ApronFlatDetails",rng.choice(("WalkStone","ApronPave","ConcreteEdge")),(x,.008,z),(rng.uniform(.20,.78),.010,rng.uniform(.10,.28)),rng.uniform(-.3,.3))
    for j in range(6):
        box("ApronFlatDetails","FadedSafety",(.80+j*.62,.014,4.8),(.34,.012,.085),.04)
    # Navigation beacon: warm vermilion lower body, clear section, pointed cap.
    x,z=3.67,14.64
    for m,y1,y2,r1,r2 in (("SillStone",0,.19,.38,.38),("LampCoral",.19,.34,.29,.27),
                           ("OldWhite",.34,1.36,.17,.145),("LampCoral",1.36,1.54,.24,.24),
                           ("PoolGlass",1.54,1.79,.16,.16),("LampCoral",1.79,1.99,.24,.05)):
        tube("NavigationBeacon",m,(x,y1,z),(x,y2,z),r1,r2,12)
    colcyl("BeaconFoot",x,z,0,1.55,.28)
    # Fishers' shelter, functional work bench and a few real harbor objects.
    g="FisherShelter"; x,z=-5.61,2.22; w,t=4.56,3.36
    box(g,"SillStone",(x,.08,z),(w,.16,t))
    box(g,"CedarMellow",(x,1.18,z-1.54),(w-.26,2.1,.18))
    for k in range(18):
        box(g,rng.choice(("FloorOak","CedarMellow","SlatShade")),(x-w/2+.28+k*.236,1.16,z-1.42),(.218,1.99,.056))
    for i in (-1,1):
        for j in (-1,1):
            box(g,"InkTimber",(x+i*2.04,1.25,z+j*1.45),(.16,2.50,.16))
        pts(g,"InkTimber",[(x+i*2,.22,z-1.48),(x+i*2,2.36,z-1.48),(x+i*2,2.36,z-.35),(x+i*2,.22,z-.35)],[(0,1,2,3),(3,2,1,0)])
    def deckline(zoff): return 2.86-.158*(zoff+1.9)
    for k in range(28):
        xx=x-2.47+k*.183
        beam(g,("PaintMarine","PaintAqua","GlazedTeal")[k%3],(xx,deckline(-1.9),z-1.9),(xx,deckline(1.88),z+1.88),.188,.060)
        beam(g,"Gunmetal",(xx+.082,deckline(-1.9)+.04,z-1.90),(xx+.082,deckline(1.88)+.04,z+1.88),.035,.030)
    beam(g,"InkTimber",(x-2.65,deckline(1.88)-.03,z+1.88),(x+2.65,deckline(1.88)-.03,z+1.88),.14)
    box(g,"CedarEnd",(x-.23,.76,z+.88),(2.7,.123,.62))
    for j in (-1,1):
        box(g,"InkTimber",(x-.23+j*1.02,.42,z+.88),(.14,.70,.47))
    colbox("FisherShelterBack",(x,1.07,z-1.54),(4.44,2.15,.22))
    colbox("FisherWorkbench",(x-.23,.43,z+.88),(2.7,.85,.62))
    for i in (-1,1):
        for j in (-1,1):
            colbox(f"FisherPost_{i}_{j}",(x+i*2.04,1.15,z+j*1.45),(.2,2.3,.2))
    for i,(xx,zz) in enumerate(((-7.4,3.51),(-7.28,2.99),(-3.61,2.65),(-3.64,2.13))):
        for lift in range(2 if i==1 else 1):
            yy=.22+lift*.43
            box("HarborFishCrates","FloorOak",(xx,yy,zz),(.59,.44,.42),.04)
            for k in (-1,1):
                box("HarborFishCrates","CedarEnd",(xx+k*.19,yy,zz+.223),(.060,.43,.067),.04)
            for dy in (-.128,-.02,.091):
                box("HarborFishCrates","InkTimber",(xx,yy+dy,zz+.213),(.37,.023,.024),.04)
        colbox(f"FishCrate{i}",(xx,.22 if i!=1 else .44,zz),(.59,.44 if i!=1 else .88,.42))
    for i,(x,z) in enumerate(((-8.05,-1.63),(7.86,3.66))):
        tube("UtilityPoles","CedarEnd",(x,0,z),(x,6.15,z),.118,.075,12)
        box("UtilityPoles","OldWhite",(x,1.57,z),(.19,.18,.21))
        box("UtilityPoles","CedarMellow",(x,5.38,z),(1.2,.09,.12))
        for dx in (-.42,0,.42):
            tube("UtilityPoles","PaperIvory",(x+dx,5.42,z),(x+dx,5.60,z),.052,.041,8)
        colcyl(f"UtilityPole{i}",x,z,0,2.5,.125)
    for dx in (-.42,0,.42):
        points=[(-8.05+15.91*i/16+dx,5.6-.72*4*(i/16)*(1-i/16),-1.63+5.29*i/16) for i in range(17)]
        for a,b in zip(points,points[1:]):
            tube("DrapedPowerLines","Rubber",a,b,.0135,seg=5)
    # Fictional moored fishing skiff, rigid hull and trim, not a traversable path.
    # Center at local X 6.2, world sea surface height 0, outboard of port rails.
    x,y,z=6.32,-1.88,10.2
    stations=[(-3.28,.07,.95),(-2.64,.53,.56),(-1.49,.88,.41),(.4,.98,.31),
              (1.73,.86,.30),(2.56,.66,.34),(2.74,.48,.35)]
    def hull_path(scale,base):
        return [(x+sgn*w*scale,y+base+fl*.26,z+s) for s,w,fl in stations for sgn in (-1,1)]
    rings=[hull_path(.52,-.38),hull_path(.9,-.03),hull_path(1,.28),hull_path(.99,.35),hull_path(.905,.305),hull_path(.70,.10)]
    for k,(aa,bb) in enumerate(zip(rings,rings[1:])):
        for j in range(len(stations)-1):
            for s in (0,1):
                i=j*2+s
                f=(aa[i],aa[i+2],bb[i+2],bb[i])
                if s==0: f=tuple(reversed(f))
                pts("FishingSkiff",("Bootstripe","PaintMarine","BoatTrim","OldWhite","DeepBoat")[k],f,[(0,1,2,3)])
        for j in (0,len(stations)-1):
            i=j*2
            pts("FishingSkiff",("Bootstripe","PaintMarine","BoatTrim","OldWhite","DeepBoat")[k],(aa[i],bb[i],bb[i+1],aa[i+1]),[(0,1,2,3) if j==0 else (3,2,1,0)])
    for i in range(7):
        box("FishingSkiff","FloorOak",(x,y+.15,z-.9+i*.39),(1.13,.075,.36))
    for zz in (-1.13,1.61):
        box("FishingSkiff","BoatTrim",(x,y+.326,z+zz),(1.55,.09,.24))
    box("FishingSkiff","PaintMarine",(x,y+.31,z+2.31),(.55,.40,.38))
    for zz in (-1.95,1.38):
        a=(x-.58,y+.40,z+zz); b=(4.17,.22,z+zz+.57); mid=((a[0]+b[0])/2,(a[1]+b[1])/2-.23,(a[2]+b[2])/2)
        tube("MooringRopes","Straw",a,mid,.020,seg=7)
        tube("MooringRopes","Straw",mid,b,.020,seg=7)

def shoji(g,x,y,z,w,h,front=1,paper=True):
    # Architectural framing is original and camera-readable, no copied texture.
    box(g,"InkTimber",(x,y,z),(w+.14,h+.13,.127))
    for i in (-1,1):
        xx=x+i*w/4
        m="PaperIvory" if paper else "DeepGlass"
        box(g,m,(xx,y,z+front*.072),(w/2-.076,h-.07,.030))
        for j in (-1,0,1):
            box(g,"CedarMellow",(xx+j*w/8,y,z+front*.094),(.028,h-.061,.034))
        for j in (-2,-1,0,1,2):
            box(g,"CedarMellow",(xx,y+j*h/6,z+front*.094),(w/2-.02,.030,.036))

def pitched_roof(g,x,z,w,t,eave,ridge,variant=0):
    # Wooden cut ends and continuous curved coarse kawara profile with individual ribbed caps.
    def roof_height(s):
        return ridge-(ridge-eave)*abs(s)**.84
    for side in (-1,1):
        edges=[i/8 for i in range(9)]
        for a,b in zip(edges,edges[1:]):
            zz1,zz2=z+side*t/2*a,z+side*t/2*b
            yy1,yy2=roof_height(a),roof_height(b)
            vs=[(x-w/2,yy1,zz1),(x+w/2,yy1,zz1),(x+w/2,yy2,zz2),(x-w/2,yy2,zz2)]
            pts(g,"KawaraMid",vs,[(3,2,1,0) if side>0 else (0,1,2,3)])
            for end in (-1,1):
                xx=x+end*w/2
                beam(g,"KawaraDark",(xx,yy1,zz1),(xx,yy2,zz2),.09)
        columns=max(5,round(w/.27))
        for j in range(columns+1):
            xx=x-w/2+j*w/columns
            for i in range(8):
                a,b=edges[i],edges[i+1]
                za,zb=z+side*t/2*a,z+side*t/2*b
                ya,yb=roof_height(a),roof_height(b)
                m=rng.choices(("KawaraLight","KawaraMid","KawaraDark"),(3,8,1))[0]
                tube(g,m,(xx,ya+.036,za),(xx,yb+.036,zb),.052,.046,7)
                for pos in (.33,.66,1):
                    zz=za+(zb-za)*pos
                    yy=ya+(yb-ya)*pos+.042
                    if pos==1 and i==7:
                        tube(g,"KawaraLight",(xx,yy,zz-side*.018),(xx,yy,zz+side*.038),.064,.044,7)
                    elif j<columns:
                        beam(g,"KawaraDark",(xx+.04,yy-.032,zz),(xx+w/columns-.035,yy-.032,zz),.013)
        zz=z+side*t/2
        box(g,"CedarEnd",(x,eave-.083,zz),(w+.04,.14,.17))
        for i in range(round(w/.38)+1):
            xx=x-w/2+i*w/round(w/.38)
            beam(g,"InkTimber",(xx,eave-.16,zz+side*.068),(xx,eave-.012,zz-side*.53),.070)
    box(g,"KawaraDark",(x,ridge+.08,z),(w+.11,.19,.16))
    tube(g,"KawaraLight",(x-w/2-.16,ridge+.172,z),(x+w/2+.16,ridge+.172,z),.079,seg=10)
    for side in (-1,1):
        xx=x+side*(w/2+.11)
        tube(g,"KawaraDark",(xx,ridge+.14,z),(xx+side*.13,ridge+.17,z),.121,.075,10)

def kato_house():
    x,z=0,-2.17; w,d=9.66,6.58; wall=2.78; front=z+d/2; rear=z-d/2
    g="ResidenceAshlarPlinth"
    box(g,"SillStone",(x,.175,z),(w+.27,.35,d+.25))
    for side in (-1,1):
        for i in range(18):
            xx=x-w/2+.26+i*.55
            box(g,rng.choice(("WalkStone","StoneShadow","SillStone")),(xx,.13,z+side*(d+.28)/2),(.52,.247,.07))
        for i in range(12):
            zz=z-d/2+.25+i*.55
            box(g,rng.choice(("WalkStone","StoneShadow","SillStone")),(x+side*(w+.28)/2,.13,zz),(.07,.247,.52))
    g="KatoTimberAndPlaster"
    box(g,"WarmPlaster",(x,wall/2+.31,z),(w,wall,d))
    for j in (-1,1):
        zz=z+j*d/2
        for i in range(9):
            xx=x-w/2+i*w/8
            box(g,"InkTimber",(xx,1.66,zz),(.132,2.65,.17))
        for yy,h in ((.45,.15),(.91,.087),(2.78,.16),(3.04,.117)):
            box(g,"InkTimber",(x,yy,zz),(w+.17,h,.15))
        for i in range(38):
            xx=x-w/2+.13+i*.254
            box(g,rng.choice(("SlatShade","CedarEnd","CedarMellow")),(xx,.72,zz+j*.097),(.23,.46,.055))
    for j in (-1,1):
        xx=x+j*w/2
        for i in range(7):
            zz=z-d/2+i*d/6
            box(g,"InkTimber",(xx,1.68,zz),(.16,2.60,.13))
        for yy,h in ((.44,.14),(.94,.087),(2.80,.179),(3.047,.12)):
            box(g,"InkTimber",(xx,yy,z),(.15,h,d+.17))
        for k in range(26):
            zz=z-d/2+.125+k*.25
            box(g,rng.choice(("SlatShade","CedarEnd","CedarMellow")),(xx+j*.10,.72,zz),(.056,.45,.221))
        # Rear roof rafter covers and visible crossbeam geometry.
        pts(g,"WarmPlaster",[(xx,3.00,z-d/2),(xx,4.49,z),(xx,3.00,z+d/2)],[(0,1,2) if j>0 else (2,1,0)])
        beam(g,"CedarEnd",(xx+j*.04,3.00,z-d/2),(xx+j*.04,4.45,z),.11)
        beam(g,"CedarEnd",(xx+j*.04,4.45,z),(xx+j*.04,3.00,z+d/2),.11)
        box(g,"InkTimber",(xx+j*.049,3.46,z),(.114,.93,.100))
    for xx,ww in ((-3.44,1.74),(-1.73,1.40),(.08,1.17),(2.77,2.16)):
        shoji("KatoSlidingShoji",xx,1.86,front+.103,ww,1.22)
    for xx in (-2.63,2.05):
        shoji("KatoRearWindows",xx,1.86,rear-.103,1.52,1.12,-1,False)
    # Genkan sliding double door and subdued folded cloth at veranda.
    xx=1.12; zz=front+.107
    box("KatoGenkan","InkTimber",(xx,1.52,zz),(1.34,2.25,.16))
    box("KatoGenkan","CedarEnd",(xx,1.45,zz+.10),(1.20,2.11,.045))
    for i in range(11):
        box("KatoGenkan","CedarMellow",(xx-.53+i*.105,1.47,zz+.134),(.029,2.10,.040))
    for yy in (.55,1.31,2.39):
        box("KatoGenkan","InkTimber",(xx,yy,zz+.16),(1.22,.054,.041))
    tube("KatoGenkan","InkTimber",(xx-.79,2.765,zz+.37),(xx+.79,2.765,zz+.37),.039,seg=8)
    for j in range(6):
        u=xx-.645+j*.258
        for i in range(8):
            a,b=u-.122+i*.031,u-.122+(i+1)*.031
            va=zz+.37+math.sin(i*pi/4+j*.3)*.033
            vb=zz+.37+math.sin((i+1)*pi/4+j*.3)*.033
            vs=[(a,2.75,va),(b,2.75,vb),(b,2.32+.045*math.sin(i*.47+j),vb+.024),(a,2.32+.045*math.sin(i*.47+j),va+.024)]
            pts("KatoGenkan","NorenIndigo",vs,[(0,1,2,3),(3,2,1,0)])
    # Veranda boards, edge beam, access stair, and low porch canopy.
    for i in range(38):
        xx=-4.78+.257*i
        box("EngawaVeranda",rng.choice(("FloorOak","FloorOakPale","CedarMellow")),(xx,.309,front+.593),(.247,.102,1.16))
    box("EngawaVeranda","InkTimber",(0,.198,front+1.14),(9.87,.129,.16))
    for i in range(7):
        x1=-4.63+i*1.55
        box("EngawaVeranda","SillStone",(x1,.11,front+1.05),(.22,.22,.23))
        beam("EngawaVeranda","InkTimber",(x1,.34,front+1.08),(x1,2.73,front+1.08),.10)
        colbox(f"EngawaPillar{i}",(x1,1.37,front+1.08),(.115,2.74,.115))
    box("EngawaVeranda","WalkStone",(1.19,.09,front+1.38),(2.36,.18,.46))
    box("EngawaVeranda","WalkStone",(1.19,.047,front+1.75),(2.48,.094,.33))
    for j in range(39):
        xx=-4.98+j*.263
        beam("EngawaCanopy","KawaraMid",(xx,2.987,front-.1),(xx,2.64,front+1.41),.247,.061)
        tube("EngawaCanopy","KawaraLight",(xx+.121,3.016,front-.1),(xx+.121,2.67,front+1.44),.041,seg=7)
    box("EngawaCanopy","CedarEnd",(0,2.59,front+1.40),(10.16,.11,.12))
    pitched_roof("KawaraMainRoof",0,z,10.72,7.70,3.13,4.76)
    colbox("KatoExteriorSolid",(0,1.68,z),(w+.13,3.36,d+.13))
    colbox("EngawaDeck",(0,.176,front+.592),(9.87,.352,1.16))
    colbox("EngawaStairLow",(1.19,.047,front+1.75),(2.48,.094,.33))
    colbox("EngawaStairHigh",(1.19,.09,front+1.38),(2.36,.18,.46))
    # Authored southern court; broad diagonal route opens to east approach.
    for k in range(9):
        xx=6.38-k*.623
        zz=4.24-.16*k+.33*math.sin(k*.32)
        w1,d1=.64,.46
        xzs=[(xx-w1/2,zz-.10),(xx-.24,zz-.24),(xx+.23,zz-.22),(xx+.38,zz+.01),(xx+.18,zz+.24),(xx-.29,zz+.18)]
        poly_floor("GardenSteppingSlabs",rng.choice(("WalkStone","WalkSand","SillStone")),xzs,.034,.025)
    for k in range(3):
        xx=1.25+.23*k; zz=2.83+.52*k
        box("GardenSteppingSlabs",rng.choice(("WalkStone","WalkSand","SillStone")),(xx,.024,zz),(.56,.047,.39),.13*k)
    for i,(xx,zz) in enumerate(((-4.9,3.65),(-4.3,3.92),(-3.63,4.08),(-2.10,5.44),(-5.37,-.73),(-5.46,-1.66),(-5.37,-2.05),(5.87,1.0))):
        sc=rng.uniform(.69,1.12)
        rounded_bush("CourtyardHydrangea",xx,0,zz,sc)
        for j in range(5):
            dx,dz=rng.uniform(-.37,.37)*sc,rng.uniform(-.37,.37)*sc
            tube("CourtyardHydrangea",rng.choice(("PoolGlass","KawaraLight","SeafoamPaper")),(xx+dx,.52*sc,zz+dz),(xx+dx,.64*sc,zz+dz),.10*sc,.06*sc,7)
    for i in range(7):
        xx=-5.93+.64*i
        box("LowGardenBoundary","StoneShadow",(xx,.226,6.22),(.63,.466,.40))
        box("LowGardenBoundary","WalkStone",(xx,.459,6.22),(.65,.13,.49))
    colbox("LowGardenWall",(-4.0,.25,6.22),(4.46,.50,.44))
    # Low chozubachi basin, bamboo tube, and an original ceramic storage pot.
    xx,zz=-3.40,2.94
    for y1,y2,r1,r2 in ((0,.30,.34,.41),(.30,.38,.41,.34)):
        tube("GardenBasin","SillStone",(xx,y1,zz),(xx,y2,zz),r1,r2,10)
    tube("GardenBasin","WaterBasin",(xx,.377,zz),(xx,.389,zz),.278,seg=12)
    tube("GardenBasin","CedarMellow",(xx-.29,.13,zz-.37),(xx-.29,.74,zz-.37),.043,seg=8)
    tube("GardenBasin","Straw",(xx-.33,.69,zz-.37),(xx-.02,.66,zz+.07),.050,.035,8)
    colcyl("GardenBasinBase",xx,zz,0,.39,.38)
    xx,zz=4.45,2.17
    for y1,y2,r1,r2 in ((0,.12,.17,.23),(.12,.38,.23,.31),(.38,.57,.31,.26),(.57,.65,.26,.17),(.65,.69,.19,.19)):
        tube("ClayJar","RedEarthen",(xx,y1,zz),(xx,y2,zz),r1,r2,14)
    tube("ClayJar","DrainBlack",(xx,.686,zz),(xx,.693,zz),.145,seg=14)
    colcyl("ClayJarBase",xx,zz,0,.66,.28)
    # Architecturally integrated lattice planter by the rear elevation, not a play barrier.
    box("GardenRearPlanter","CedarEnd",(-2.72,.17,-6.10),(1.53,.338,.39))
    rounded_bush("GardenRearPlanter",-2.81,.25,-6.10,.64)

def ashlar_wall(g, x0,x1,z0,z1,h, pitch=.60):
    # Texture substitute with actual masonry seams and small tonal variations.
    n=math.ceil(h/.265)
    for idx in range(n):
        yy=.18+idx*(h-.18)/n+(h-.18)/n/2
        rh=(h-.18)/n-.019
        shift=.28*(idx%2)
        for wall in (0,1,2,3):
            lo,hi=(x0,x1) if wall<2 else (z0,z1)
            left=lo
            while left<hi-.0001:
                right=min(hi,left+(pitch-shift if left==lo else pitch)+rng.uniform(-.055,.08))
                span=right-left
                uu=(right+left)/2
                color=rng.choices(("GraniteWarm","GraniteCool","GranitePale","LocalGraniteAji"),(3,3,5,2))[0]
                if wall<2:
                    z=(z0 if wall==0 else z1)
                    box(g,color,(uu,yy,z),(max(.022,span-.015),rh,.060))
                else:
                    x=(x0 if wall==2 else x1)
                    box(g,color,(x,yy,uu),(.060,rh,max(.022,span-.015)))
                left=right

def tower():
    x,z=3.32,-1.53
    s=32
    # Ashlar tower body. Slate-gray, not white paint. Alternating masonry seams follow the taper.
    tube("LighthousePlinth","GraniteJoint",(x,0,z),(x,.25,z),2.32,2.30,s)
    tube("LighthousePlinth","GraniteEdge",(x,.25,z),(x,.37,z),2.28,2.19,s)
    def radius(y): return 2.11-.039*y
    tube("TowerMortarCore","GraniteJoint",(x,.32,z),(x,10.57,z),radius(0)-.055,radius(10.47)-.055,s)
    for j in range(26):
        ya=.366+j*.387; yb=ya+.369; shift=(j%2)*pi/s
        for i in range(s):
            a=2*pi*i/s+shift; b=a+2*pi/s
            m=rng.choices(("GraniteWarm","GraniteCool","GranitePale","LocalGraniteAji"),(3,4,7,2))[0]
            # Slightly rounded center faces and clean recessed mortar.
            bounds=[a+.004,a+.034,b-.034,b-.004]
            vs=[]
            for h in (ya+.011,ya+.041,yb-.038,yb-.010):
                for k,q in enumerate(bounds):
                    rr=radius(h)+(.022 if (k in (1,2) and h not in (ya+.011,yb-.010)) else -.008)+.025
                    vs.append((x+rr*math.cos(q),h,z+rr*math.sin(q)))
            f=[(i,i+4,i+5,i+1) for i in range(11) if i%4!=3]
            pts("TowerAjiMasonry",m,vs,f)
    tube("TowerCornice","GranitePale",(x,10.32,z),(x,10.60,z),1.76,1.94,s)
    tube("TowerCornice","FreshLime",(x,10.60,z),(x,10.77,z),1.94,2.20,s)
    tube("TowerCornice","FreshLime",(x,10.77,z),(x,10.92,z),2.20,2.24,s)
    tube("TowerCornice","SteelShade",(x,10.92,z),(x,10.991,z),2.162,2.15,s)
    for i in range(12):
        a=2*pi*i/12
        aa=(x+1.72*math.cos(a),10.27,z+1.72*math.sin(a))
        bb=(x+2.08*math.cos(a),10.72,z+2.08*math.sin(a))
        beam("TowerCornice","GraniteEdge",aa,bb,.15)
    for i in range(28):
        a,b=i*2*pi/28,(i+1)*2*pi/28
        p=(x+2.11*math.cos(a),10.98,z+2.11*math.sin(a)); q=(x+2.11*math.cos(b),10.98,z+2.11*math.sin(b))
        beam("BalconyRail","FreshLime",p,(p[0],11.86,p[2]),.050)
        for yy in (11.35,11.83):
            beam("BalconyRail","FreshLime",(p[0],yy,p[2]),(q[0],yy,q[2]),.046)
    tube("LanternPlinth","FreshLime",(x,10.96,z),(x,11.35,z),1.235,1.243,16)
    tube("LanternPlinth","SteelShade",(x,11.30,z),(x,11.43,z),1.255,1.255,16)
    for i in range(12):
        a,b=(i+.02)*2*pi/12,(i+.98)*2*pi/12
        ca,sa=math.cos(a),math.sin(a); cb,sb=math.cos(b),math.sin(b)
        vs=[(x+1.19*ca,11.40,z+1.19*sa),(x+1.19*ca,12.73,z+1.19*sa),(x+1.19*cb,12.73,z+1.19*sb),(x+1.19*cb,11.40,z+1.19*sb)]
        pts("OctantGlazing",("PoolGlass","DeepGlass","GlazedTeal","PoolGlass")[i%4],vs,[(0,1,2,3)])
        beam("LanternMullions","FreshLime",(vs[0][0],11.383,vs[0][2]),(vs[0][0],12.80,vs[0][2]),.058)
        beam("LanternMullions","Galvanized",(vs[0][0],12.05,vs[0][2]),(vs[3][0],12.05,vs[3][2]),.035)
    tube("DomeSeam","FreshLime",(x,12.79,z),(x,12.91,z),1.34,1.32,28)
    ring=[(12.89,1.30),(13.04,1.231),(13.31,1.095),(13.52,.85),(13.68,.525),(13.74,.22)]
    for (a,r),(b,rr) in zip(ring,ring[1:]):
        # Independent rings expose only the exterior above the lantern; threshold seams are small.
        tube("DomedLanternRoof","FreshLime",(x,a,z),(x,b,z),r,rr,28)
    tube("DomeFinial","SteelShade",(x,13.70,z),(x,13.90,z),.145,.073,12)
    tube("DomeFinial","Galvanized",(x,13.90,z),(x,14.45,z),.033,.010,8)
    # Near-side iron door and narrow ventilation slots, recessed by ring rather than image cutout.
    box("LighthouseDoor","GraniteEdge",(x,1.30,z+2.14),(1.04,2.12,.13))
    box("LighthouseDoor","WeatheredCopper",(x,1.26,z+2.218),(.82,1.87,.07))
    box("LighthouseDoor","SteelShade",(x,2.34,z+2.18),(1.23,.12,.24))
    box("LighthouseDoor","Brass",(x+.25,1.18,z+2.27),(.092,.092,.074))
    box("LighthouseDoor","GraniteEdge",(x,.12,z+2.32),(1.35,.24,.56))
    for i,(a,y) in enumerate(((1.14,5.61),(2.92,7.97),(5.03,4.40))):
        r=radius(y)+.044
        xx,zz=x+r*math.cos(a),z+r*math.sin(a)
        box("TowerSlotWindows","GraniteEdge",(xx,y,zz),(.57,.96,.16),a-pi/2)
        xx,zz=x+(r+.105)*math.cos(a),z+(r+.105)*math.sin(a)
        box("TowerSlotWindows","DeepGlass",(xx,y+.02,zz),(.33,.69,.085),a-pi/2)
    colcyl("LighthouseTower",x,z,0,10.9,2.17)
    colbox("LighthouseDoorStep",(x,.12,z+2.32),(1.35,.24,.56))
    # Rectangular keeper's annex and short dark metal shed roof. Freely reconstructed backside.
    x0,x1,z0,z1=-5.50,1.40,-3.10,2.12
    cx,cz=(x0+x1)/2,(z0+z1)/2
    box("KeeperAnnex","GraniteJoint",(cx,1.45,cz),(x1-x0,2.90,z1-z0))
    box("KeeperAnnex","GraniteEdge",(cx,.10,cz),(x1-x0+.18,.20,z1-z0+.18))
    ashlar_wall("KeeperAnnexAshlar",x0,x1,z0,z1,2.90)
    for dx in (-2.54,.24,1.59):
        shoji("KeeperAnnexWindows",cx+dx,1.75,z1+.04,.86,.95,paper=False)
        box("KeeperAnnexWindows","GraniteEdge",(cx+dx,1.21,z1+.149),(1.07,.099,.20))
    for zz in (z0+1.3,z1-.93):
        box("AnnexEndWindows","GraniteEdge",(x0-.065,1.73,zz),(.11,1.18,1.04))
        box("AnnexEndWindows","DeepGlass",(x0-.138,1.73,zz),(.07,.93,.75))
        for i in (-1,1):
            box("AnnexEndWindows","GranitePale",(x0-.185,1.73,zz+i*.15),(.052,.955,.047))
    door=-3.41
    box("KeeperAnnexDoor","GraniteEdge",(door,1.17,z1+.067),(1.26,2.3,.16))
    box("KeeperAnnexDoor","WeatheredCopper",(door,1.1,z1+.166),(1.01,2.09,.072))
    for k in (-1,0,1):
        box("KeeperAnnexDoor","Gunmetal",(door+k*.249,1.09,z1+.212),(.024,2.06,.026))
    box("KeeperAnnexDoor","Brass",(door-.31,1.21,z1+.234),(.09,.08,.055))
    box("KeeperAnnexDoor","GraniteEdge",(door,.085,z1+.44),(1.47,.17,.71))
    pitched_roof("KeeperAnnexSlateRoof",cx,cz,7.48,5.83,3.04,4.18)
    box("KeeperAnnexFlue","GraniteJoint",(-4.17,3.95,cz-.82),(.43,1.31,.51))
    box("KeeperAnnexFlue","GraniteEdge",(-4.17,4.68,cz-.82),(.54,.145,.63))
    box("KeeperAnnexFlue","Gunmetal",(-4.17,4.78,cz-.82),(.26,.16,.25))
    colbox("KeeperAnnexSolid",(cx,1.43,cz),(x1-x0+.04,2.86,z1-z0+.04))
    colbox("KeeperAnnexDoorStep",(door,.085,z1+.44),(1.47,.17,.71))
    for i in range(11):
        xx=-4.4+i*.59
        for j in range(3):
            zz=3.34+j*.41+.15*math.sin(i*.27)
            box("ApronFlagstones",rng.choice(("WalkStone","WalkSand","GranitePale")),(xx,.018,zz),(.58,.035,.37),rng.uniform(-.04,.04))
    rail("OverlookFence",(5.76,.05,3.85),(6.32,.05,-4.83),board="FreshLime",post="Galvanized",rails=(.45,.90),pitch=1.25)
    colbox("OverlookFenceBarrier",(6.04,.55,-.49),(.15,1.1,8.71),.0645)
    box("OverlookBench","CedarMellow",(4.86,.48,4.80),(1.59,.103,.41))
    box("OverlookBench","CedarMellow",(4.86,.72,4.96),(1.59,.143,.09))
    for ss in (-1,1):
        box("OverlookBench","Gunmetal",(4.86+ss*.57,.31,4.80),(.09,.60,.33))
    colbox("OverlookBenchBody",(4.86,.39,4.80),(1.59,.78,.46))
    for xx,zz in ((-5.4,-3.95),(1.3,-4.6),(4.2,-4.9),(-5.77,1.2)):
        rounded_bush("KeeperPlantings",xx,0,zz,.7)

BUILDERS={"port":build_port,"kato_house":kato_house,"lighthouse":tower}
TITLE={"port":"A01 Seaward Arrival Pier","kato_house":"A02 Kato Residence Court","lighthouse":"A04 Aji Granite Cape Lighthouse"}

def build_mesh(group):
    verts,faces,assign=buckets[group]
    mesh=bpy.data.meshes.new(group+" Mesh")
    mesh.from_pydata(verts,[],faces); mesh.update()
    obj=bpy.data.objects.new(group,mesh)
    bpy.context.collection.objects.link(obj)
    indices={}
    for n in dict.fromkeys(assign):
        indices[n]=len(indices)
        mesh.materials.append(mat(n))
    for p,n in zip(mesh.polygons,assign): p.material_index=indices[n]
    if group.endswith("-colonly"):
        obj.hide_render=True
        obj.display_type="WIRE"
    return obj

def look_at(obj,point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()

def preview(asset, objects):
    os.makedirs(PROOF,exist_ok=True)
    scene=bpy.context.scene
    scene.render.engine="BLENDER_WORKBENCH"
    scene.render.resolution_x=1050; scene.render.resolution_y=840; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    s=scene.display.shading
    s.light="STUDIO"; s.studiolight_rotate_z=.27
    s.studio_light="paint.sl"; s.color_type="MATERIAL"; s.show_shadows=True
    s.show_cavity=True; s.cavity_type="BOTH"; s.curvature_ridge_factor=1.22; s.curvature_valley_factor=.95
    s.cavity_ridge_factor=1.15; s.cavity_valley_factor=1.15; s.show_specular_highlight=True
    s.background_type="WORLD"
    scene.world=bpy.data.worlds.new("Proof Horizon")
    scene.world.color=(.22,.33,.39)
    if asset=="port":
        p=(2.3,-4.1,.85); cp=(21,-32,19.3); scale=28.2
    elif asset=="kato_house":
        p=(0,.35,1.95); cp=(14,-21,11.3); scale=16.5
    else:
        p=(.1,.35,5.88); cp=(16,-23,17.5); scale=22.2
    bpy.ops.object.camera_add(location=cp)
    cam=bpy.context.object; cam.data.type="ORTHO"; cam.data.ortho_scale=scale; cam.data.lens=50
    look_at(cam,p); scene.camera=cam
    group="ProofGround"
    if asset=="port":
        box(group,"PoolGlass",(0,-2.77,0),(90,1.55,90))
        box(group,"ApronPave",(0,-.49,-2.41),(17.8,.98,14.11))
    else:
        box(group,"GrassCourt",(0,-.12,0),(65,.24,65))
    build_mesh(group)
    scene.render.filepath=os.path.join(PROOF,"landmark_"+asset+".png")
    bpy.ops.render.render(write_still=True)

def main():
    os.makedirs(OUT,exist_ok=True)
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    wanted=[x for x in args if x in BUILDERS] or list(BUILDERS)
    for asset in wanted:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        buckets.clear(); mats.clear()
        rng.seed(48262+list(BUILDERS).index(asset)*181)
        # Material alias avoids accidental default colors on weathered seaward armor.
        PALETTE["SlateWet"]=PALETTE["BasaltWet"]
        BUILDERS[asset]()
        bpy.context.scene.unit_settings.system="METRIC"
        objs=[build_mesh(group) for group in buckets]
        bpy.context.scene.name=TITLE[asset]
        bpy.context.scene["origin"]="local grade, X east, Blender -Y south (Godot +Z)"
        bpy.context.scene["provenance"]="Original meshes and authored color palettes; no external files"
        bpy.context.preferences.filepaths.save_version=0
        if "--preview-only" not in args:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,asset+".blend"))
            bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,asset+".glb"),export_format="GLB",export_yup=True,export_animations=False)
        if "--preview" in args or "--preview-only" in args:
            preview(asset,objs)
if __name__=="__main__":
    main()
