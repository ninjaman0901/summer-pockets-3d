"""Original P0 port revision. Godot origin world (18,2,67). See docs/port2_architecture.md."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_landmarks as m
import bpy
import math
import os
from mathutils import Vector
from random import Random

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"assets"/"landmarks"
SOURCE=ROOT/"source_blender"
PROOF=ROOT/"proof"
R=Random(2671476)
PALE="HarborPortland"
CAP="HarborCap"
EDGE="HarborJoint"
WET="HarborMoss"
METAL="BerthSilver"
RED="FerryCoral"
REDS="FerryDeepRed"
WHITE="MaritimeCream"
GLASS="BridgeSlate"
GATE=(18.36,21.34)
# West arrival-square placement; Blender uses +Y for Godot -Z.
WAITING_SHELTER_LAND_SHIFT=(1.10,2.56,0.0)
WAITING_SHELTER_GROUPS=frozenset({
    "PaleCorrugatedFerryWaitingCanopy", "ShadedIslandWaitingBench",
    "ShadedWaitingBenchBody-colonly", "FerryServiceTimetable", "PortTimetablePole-colonly",
})
PIER=[(-4.35,4.80),(4.35,4.80),(4.35,25.07),(3.42,27.38),(2.92,28.0),
      (-2.92,28.0),(-3.42,27.38),(-4.35,25.07)]
STATIONS=[(14.70,.79,-.70),(15.10,1.56,-.62),(16.20,2.04,-.40),(17.63,2.33,-.10),
          (19.24,2.40,0),(21.17,2.40,0),(23.15,2.30,.10),(24.90,2.11,.31),
          (26.57,1.71,.60),(27.58,1.02,.86),(28.15,.14,1.02)]
XSHIP=7.50
DECK=-.37

m.PALETTE.update({
    PALE:"b2a78e", CAP:"c0b59d", EDGE:"938a76", WET:"797e6e",
    METAL:"babbbc", WHITE:"f3eee2", RED:"bf4a42", REDS:"943a39",
    GLASS:"507181", "BridgeDepth":"345666", "SeaGray":"748f94", "CreamLine":"eee5ce",
    "PierShadow":"b0a993", "QueueYellow":"d6a857", "DeckSlate":"677b81",
    "CementSand0":"aea38a","CementSand1":"b1a68b","CementSand2":"b6aa90",
    "CementSand3":"b9ae94","CementSand4":"b7ab92","CementSalt0":"c5b99f",
    "CementSalt1":"b9ad93","CementSalt2":"afa58c","CementSalt3":"d3c8ad",
    "FerryDeckTeal":"7f9596", "EnamelBand":"977a6b", "SkyBleachedSteel":"d4d9d5",
    "CorrugationShade":"9c9884","CanopyBiscuit":"b7ae98","PierAsphalt":"8b8b7b",
    "PaintWarmWhite":"eee0bf","WetLip":"6e756c","Keel":"655c5a","DeckCream":"ddd8c5",
    "DoorMustard":"c08b50","LifeBuoyCoral":"d35140","CanopySignBlue":"597e8b"})
B=m.box
T=m.tube
P=m.pts
F=m.poly_floor
C=m.colbox
CY=m.colcyl
BM=m.beam

def surface(name,mat,coords):
    P(name,mat,coords,[(0,1,2,3)])

def railing(label,a,b,base=.0,c=METAL,height=.96,pitch=1.60):
    m.rail(label,(a[0],base,a[1]),(b[0],base,b[1]),height=height,board=c,
           post="SeaGray",rails=(height*.48,height),pitch=pitch)

def barrier(name,a,b,y=.0,height=1.00,width=.11):
    ax,az=a; bx,bz=b
    theta=math.atan2(bz-az,bx-ax)
    C(name,((ax+bx)/2,y+height/2,(az+bz)/2),
      (math.hypot(bx-ax,bz-az)+.03,height,width),theta)

def tapered_wall(label,a,b):
    ax,az=a; bx,bz=b
    h=.37
    vv=(ax,az,bx,bz)
    dx,dz=bx-ax,bz-az; L=math.hypot(dx,dz)
    px,pz=-dz/L,dx/L
    for width,py in ((.19,0),(.13,h)):
        pass
    base=[(xx+sg*px*.19,0,zz+sg*pz*.19) for xx,zz,sg in
          ((ax,az,-1),(bx,bz,-1),(bx,bz,1),(ax,az,1))]
    cap=[(xx+sg*px*.13,h,zz+sg*pz*.13) for xx,zz,sg in
         ((ax,az,-1),(bx,bz,-1),(bx,bz,1),(ax,az,1))]
    P("ShoreLowWeatheredWalls",PALE,base+cap,[(7,6,5,4),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    BM("ShoreLowWeatheredWalls",CAP,(ax,h,az),(bx,h,bz),.26,.055)
    barrier(label,a,b,.0,.48,.33)

def weather_along_segment(ax,az,bx,bz):
    # Geometry at the exposed outside of the wall, not image texture. Variation follows run-off/gravity.
    dx,dz=bx-ax,bz-az
    size=math.hypot(dx,dz)
    ux,uz=dx/size,dz/size
    ox,oz=uz,-ux
    g="QuaySaltAndTide"
    def v(u,y,off=.013):
        return ax+u*ux+off*ox,y,az+u*uz+off*oz
    for i in range(1,max(2,int(size/.62))):
        z=i*.62
        if z+.33>size:
            continue
        w=R.uniform(.09,.27); h=R.uniform(.32,1.31); down=R.uniform(.03,.38)
        vtx=[v(z-w,-down-.03),v(z+w,-down),v(z+w*.6,-down-h*.58),v(z+.02,-down-h),v(z-w*.53,-down-h*.79)]
        P(g,R.choice(("CementSalt0","CementSalt1","CementSalt2","CementSalt3")),vtx,[(0,1,2,3,4),(4,3,2,1,0)])
    vs=[v(.02,-1.39),v(size-.02,-1.39),v(size-.02,-2.16),v(.02,-2.10)]
    P(g,WET,vs,[(0,1,2,3),(3,2,1,0)])
    vs=[v(.02,-2.10,.02),v(size-.02,-2.17,.02),v(size-.02,-2.33,.02),v(.02,-2.38,.02)]
    P(g,"WetLip",vs,[(0,1,2,3),(3,2,1,0)])

def dock():
    F("ProtrudingBerthBody",PALE,PIER,0,3.8)
    F("MainBerthSupport-colonly","CollisionProxy",PIER,0,.46)
    # Real, wide quay: subtle strip changes and expansion lines, all above continuous collision.
    for i in range(12):
        zz=5.85+i*1.77
        wd=8.52 if zz<24.7 else 6.64
        B("BerthExpansionJoints",EDGE,(0,.006,zz),(wd,.008,.021))
        for s in (-1,1):
            xx=s*2.13
            if zz<23.9:
                B("BerthDeckFinish",R.choice(("CementSand0","CementSand1","CementSand2","CementSand3","CementSand4")),
                  (xx,.003,zz+.58),(4.19,.005,1.69))
    for i in range(6):
        z=5.68+i*.61
        B("AccessGuidance","QueueYellow",(3.67,.022,z),(1.02,.012,.068))
        B("AccessGuidance","QueueYellow",(2.43,.016,z+11.05),(.106,.009,.33))
    joints=[(PIER[i],PIER[(i+1)%len(PIER)]) for i in range(1,len(PIER))]
    for a,b in joints:
        weather_along_segment(*a,*b)
    wall_runs=[((-4.35,6.15),(-4.35,25.07)),
               ((-4.35,25.07),(-3.42,27.38)),((-3.42,27.38),(-2.92,28.0)),
               ((-2.92,28.0),(2.92,28.0)),((2.92,28.0),(3.42,27.38)),
               ((3.42,27.38),(4.35,25.07)),((4.35,25.07),(4.35,GATE[1])),
               ((4.35,GATE[0]),(4.35,6.15))]
    for i,(a,b) in enumerate(wall_runs):
        # Foot of non-boardable edges: low curb, slimmer pale intermittent guard.
        ax,az=a; bx,bz=b; yaw=math.atan2(bz-az,bx-ax)
        B("ProtectiveQuayCurb",CAP,((ax+bx)/2,.07,(az+bz)/2),(math.dist(a,b),.14,.20),yaw)
        railing("SelectiveShoreProtection",a,b,.14,height=.84,pitch=1.43)
        barrier("SeaEdge"+str(i),a,b,.03,1.08,.14)
    tapered_wall("WideShelfWestWall",(-8.57,5.97),(-4.45,5.97))
    tapered_wall("WideShelfEastWall",(4.45,5.97),(8.61,5.97))
    for zz in (9.81,13.10,16.88,22.92,24.43):
        # Roll rubber fenders hang below edge; yellow accents are small and illustrative.
        xx=4.42; g="RubberFendersAndMooringSteel"
        B(g,"Rubber",(xx,-.62,zz),(.30,1.19,.37))
        B(g,"FenderAmber",(xx+.158,-.38,zz),(.034,.22,.35))
        for yy in (-.89,-.57):
            B(g,"SteelShade",(xx+.188,yy,zz),(.041,.045,.44))
        T(g,"Gunmetal",(3.84,.009,zz),(3.84,.43,zz),.14,.119,14)
        T(g,"Gunmetal",(3.84,.37,zz),(3.84,.51,zz),.184,.167,14)
        CY("EastBollard"+str(zz),3.84,zz,0,.51,.16)
    for xx in (-3.70,3.70):
        for zz in (8.39,25.21):
            T("RubberFendersAndMooringSteel","Gunmetal",(xx,0,zz),(xx,.35,zz),.11,.094,12)
            T("RubberFendersAndMooringSteel","Rubber",(xx,.33,zz),(xx,.40,zz),.16,.15,12)
    # Stripe is broken at actual crossing; unrelated shore guards remain visible.
    for z in (17.85,21.77):
        B("AccessGuidance","QueueYellow",(3.85,.019,z),(.24,.013,.62))
    for j in range(6):
        B("AccessGuidance","PaintWarmWhite",(4.15,.018,18.07+.62*j),(.18,.010,.32))

def deck_wedge(name,mat,x0,x1,z0,z1,y0,y1,t):
    vs=[(x0,y0-t,z0),(x1,y1-t,z0),(x1,y1-t,z1),(x0,y0-t,z1),
        (x0,y0,z0),(x1,y1,z0),(x1,y1,z1),(x0,y0,z1)]
    P(name,mat,vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])

def gangway():
    x0,x1=4.28,6.10
    z0,z1=GATE
    deck_wedge("PaleFerryGangway","DeckSlate",x0,x1,z0,z1,.015,DECK,.122)
    deck_wedge("PassableGangway-colonly","CollisionProxy",x0,x1,z0,z1,.015,DECK,.125)
    for i in range(11):
        xx=x0+(x1-x0)*i/10
        yy=.015+(DECK-.015)*i/10
        B("NonSkidGangway","SeaGray",(xx,yy+.013,(z0+z1)/2),(.035,.026,z1-z0-.13))
    for s,zz in enumerate((z0+.027,z1-.027)):
        BM("GangwayGuard",WHITE,(x0,.15,zz),(x1,DECK+.15,zz),.078)
        BM("GangwayGuard",METAL,(x0,1.02,zz),(x1,DECK+1.02,zz),.039)
        for i in (0,.55,1):
            xx=x0+(x1-x0)*i; yy=.015+(DECK-.015)*i
            B("GangwayGuard","SeaGray",(xx,yy+.49,zz),(.049,.98,.049))
        deck_wedge("GangwaySide"+str(s)+"-colonly","CollisionProxy",x0,x1,zz-.045,zz+.045,1.05,DECK+1.05,1.05)
    # Twin pale winch columns straddle and clearly do not cross the ground-level aperture.
    gx=3.13; zs=(z0-.63,z1+.64)
    for i,z in enumerate(zs):
        g="TwinPaleFerryGantry"
        B(g,PALE,(gx,.195,z),(.98,.39,1.00))
        T(g,CAP,(gx,.39,z),(gx,.48,z),.35,.326,12)
        T(g,"SkyBleachedSteel",(gx,.48,z),(gx,4.23,z),.239,.228,16)
        T(g,METAL,(gx,.48,z),(gx,.64,z),.289,.241,16)
        T(g,WHITE,(gx,4.15,z),(gx,4.42,z),.301,.301,16)
        B(g,"SeaGray",(gx+.39,1.94,z),(.19,.15,.17))
        T(g,"Gunmetal",(gx+.34,.49,z),(gx+.34,2.51,z),.065,seg=10)
        T(g,"SkyBleachedSteel",(gx+.34,2.42,z),(gx+.34,3.66,z),.11,seg=10)
        CY("LandingGantryLeg"+str(i),gx,z,0,4.39,.47)
    mid=sum(zs)/2; span=zs[1]-zs[0]
    B("TwinPaleFerryGantry","SkyBleachedSteel",(gx,4.325,mid),(1.02,.36,span+.64))
    B("TwinPaleFerryGantry",CAP,(gx,4.52,mid),(1.10,.092,span+.79))
    for off in (-.47,.47):
        railing("GantryCatwalkGuard",(gx+off,zs[0]-.22),(gx+off,zs[1]+.22),4.56,WHITE,.68,1.3)
    for zz in (zs[0]-.21,zs[1]+.21):
        railing("GantryCatwalkGuard",(gx-.46,zz),(gx+.46,zz),4.56,WHITE,.68)
    for z in (mid-1.34,mid-.46,mid+.43,mid+1.32):
        B("GantryCatwalkLamps","SeaGray",(gx-.53,4.23,z),(.15,.142,.15))
        B("GantryCatwalkLamps","OldWhite",(gx-.62,4.18,z),(.081,.116,.145))
    for z in zs:
        BM("GantryServiceLadder","SeaGray",(gx-.47,.51,z-.27),(gx-.47,4.50,z-.27),.043)
        BM("GantryServiceLadder","SeaGray",(gx-.47,.51,z+.27),(gx-.47,4.50,z+.27),.043)
        for i in range(14):
            yy=.60+.29*i
            BM("GantryServiceLadder","Galvanized",(gx-.47,yy,z-.26),(gx-.47,yy,z+.26),.034)

def ferry_outline(scale=1):
    return [(XSHIP+w*scale,z) for z,w,_ in STATIONS]+[(XSHIP-w*scale,z) for z,w,_ in reversed(STATIONS)]

def hull():
    g="PassengerFerryCrimsonHull"
    layers=[(-2.70,.51,"Keel",.08),(-2.04,.82,"Keel",.10),(-1.76,.97,REDS,.18),
            (-.83,1,RED,.23),(-.47,1,RED,.11),(DECK,1,WHITE,0)]
    xyz=[]
    for yy,scale,mat,follow in layers:
        xyz.append([(XSHIP+s*w*scale,yy+follow*rise,z) for z,w,rise in STATIONS for s in (-1,1)])
    for k,(aa,bb) in enumerate(zip(xyz,xyz[1:])):
        for j in range(len(STATIONS)-1):
            for s in (0,1):
                i=j*2+s
                face=(aa[i],bb[i],bb[i+2],aa[i+2])
                if s==0: face=tuple(reversed(face))
                P(g,layers[k+1][2],face,[(0,1,2,3)])
        for j,ss in ((0,1),(len(STATIONS)-1,-1)):
            i=j*2
            P(g,layers[k+1][2],(aa[i],aa[i+1],bb[i+1],bb[i]),[(0,1,2,3) if ss==1 else (3,2,1,0)])
    F("PassengerFerryOpenCarDeck","FerryDeckTeal",ferry_outline(),DECK,.100)
    F("FerryOpenCarDeck-colonly","CollisionProxy",ferry_outline(),DECK,.14)
    for sgn in (-1,1):
        for i in range(len(STATIONS)-1):
            a,b=STATIONS[i],STATIONS[i+1]
            a=(XSHIP+sgn*a[1],a[0]); b=(XSHIP+sgn*b[1],b[0])
            if sgn==-1 and a[1]<GATE[1] and b[1]>GATE[0]:
                splits=[]
                if a[1]<GATE[0]:
                    t=(GATE[0]-a[1])/(b[1]-a[1])
                    splits.append((a,(a[0]+t*(b[0]-a[0]),GATE[0])))
                if b[1]>GATE[1]:
                    t=(GATE[1]-a[1])/(b[1]-a[1])
                    splits.append(((a[0]+t*(b[0]-a[0]),GATE[1]),b))
            else:
                splits=[(a,b)]
            for p,q in splits:
                railing("FerryLowerWeatherGuard",p,q,DECK,WHITE,.94,1.05)
                barrier("FerrySide"+str(sgn)+"_"+str(i)+"_"+str(p[1]),p,q,DECK,.96,.105)
    for z,half in ((STATIONS[0][0],STATIONS[0][1]),(STATIONS[-1][0],STATIONS[-1][1])):
        a,b=(XSHIP-half,z),(XSHIP+half,z)
        railing("FerryLowerWeatherGuard",a,b,DECK,WHITE,.94,1.05)
        barrier("FerryTip"+str(z),a,b,DECK,.96,.105)
    # Air-gap in low wheel-height trim aligns with boarding corridor.
    for xx in (5.64,9.29):
        for z in (16.44,23.39):
            B("CarDeckLane","PaintWarmWhite",(xx,DECK+.007,z),(.059,.015,2.21))
    # Red fore/stern fender panels suggest ship profile, no fake shortcut across water.
    for z,w in ((15.40,1.63),(25.98,1.75)):
        for s in (-1,1):
            pts=[(XSHIP+s*w,DECK,z-.51),(XSHIP+s*(w+.08),.76,z-.36),
                 (XSHIP+s*(w-.08),.91,z+.32),(XSHIP+s*(w+.06),DECK,z+.62)]
            P("LowerFlaredBulwarks",RED,pts,[(0,1,2,3),(3,2,1,0)])
    # Passenger superstructure and deck gaps with real openings at hand height.
    g="PassengerFerryCreamSuperstructure"; ux=XSHIP
    curve=[(ux-1.91,16.41),(ux+1.91,16.41),(ux+2.05,17.21),(ux+2.05,23.43),
           (ux+1.82,24.86),(ux+1.51,25.42),(ux-1.51,25.42),(ux-1.82,24.86),
           (ux-2.05,23.43),(ux-2.05,17.21)]
    F(g,WHITE,curve,1.98,.175)
    for side in (-1,1):
        xx=ux+side*1.858
        for z in (16.80,18.10,21.64,23.70,24.68):
            # No side stanchion in z18.36–21.34.
            B(g,WHITE,(xx,.74,z),(.16,2.19,.174))
            if z not in (18.10,21.64):
                C("OpenCarDeckColumn"+str(side)+"_"+str(z),(xx,.735,z),(.15,2.21,.17))
        for az,bz in ((16.81,18.09),(21.65,24.69)):
            B(g,"DeckCream",(xx,1.76,(az+bz)/2),(.18,.28,bz-az))
        for side_z in (16.51,24.98):
            B(g,"CreamLine",(ux,1.83,side_z),(3.07,.258,.18))
    # Central upper passenger lounge has continuous tinted windows and tapered roof lip.
    B(g,WHITE,(ux,2.43,20.36),(3.15,.91,5.79))
    B(g,"OldWhite",(ux,2.94,20.43),(3.48,.145,5.99))
    for s in (-1,1):
        xx=ux+s*1.587
        for j in range(7):
            zz=17.88+j*.799
            B("WindowStripeOnPassengerLounge","SeaGray",(xx,2.53,zz),(.070,.45,.692))
            B("WindowStripeOnPassengerLounge",R.choice((GLASS,GLASS,"BridgeDepth")),
              (xx+s*.043,2.536,zz),(.033,.362,.620))
        railing("UpperIslandFerryRailing",(ux+s*1.95,16.56),(ux+s*1.95,24.75),1.98,WHITE,.75,1.15)
    for zz,ww in ((16.52,1.91),(24.80,1.79)):
        railing("UpperIslandFerryRailing",(ux-ww,zz),(ux+ww,zz),1.98,WHITE,.75,1.15)
    # Slanted dark wheelhouse set forward; face polygons are room wall, not copied decals.
    base=[(ux-1.55,2.95,21.12),(ux+1.55,2.95,21.12),(ux+1.57,2.95,23.70),(ux-1.57,2.95,23.70)]
    top=[(ux-1.66,3.87,21.20),(ux+1.66,3.87,21.20),(ux+1.64,3.87,23.49),(ux-1.64,3.87,23.49)]
    P(g,WHITE,base+top,[(0,1,5,4),(1,2,6,5),(3,7,6,2),(0,4,7,3),(4,5,6,7)])
    for i in range(5):
        x=ux-1.206+.603*i
        vs=[(x-.255,3.21,23.673),(x-.258,3.747,23.552),(x+.258,3.747,23.552),(x+.255,3.21,23.673)]
        P("WheelhouseForwardTrapezoids",GLASS if i%3 else "BridgeDepth",vs,[(0,1,2,3),(3,2,1,0)])
    for s in (-1,1):
        xx=ux+s*1.646
        for z in (21.65,22.39,23.10):
            vs=[(xx,3.19,z-.285),(xx+s*.032,3.738,z-.252),(xx+s*.032,3.738,z+.280),(xx,3.19,z+.307)]
            P("WheelhouseSideTrapezoids",GLASS,vs,[(0,1,2,3),(3,2,1,0)])
    B(g,WHITE,(ux,3.932,22.31),(3.56,.12,2.59))
    # Stays, radar beam, ventilator and rounded enamel funnel are geometry and original placement.
    T("RadarMastAndAntenna",WHITE,(ux,4.0,22.43),(ux,5.03,22.43),.092,.058,10)
    BM("RadarMastAndAntenna",WHITE,(ux-.62,4.86,22.43),(ux+.62,4.86,22.43),.079)
    BM("RadarMastAndAntenna","SteelShade",(ux-.81,4.96,22.43),(ux+.81,4.96,22.43),.038)
    T("RadarMastAndAntenna",METAL,(ux+.51,3.99,21.91),(ux+.51,5.43,21.91),.017,seg=6)
    for dx in (-.88,.88):
        T("RadarMastAndAntenna","Galvanized",(ux+dx,3.98,22.98),(ux,4.74,22.43),.012,seg=5)
    T("ExhaustCowl",WHITE,(ux-.47,2.05,16.96),(ux-.49,3.39,16.94),.213,.170,12)
    T("ExhaustCowl",REDS,(ux-.49,3.37,16.94),(ux-.50,3.48,16.93),.223,.211,12)
    T("ExhaustCowl","SteelShade",(ux-.50,3.47,16.93),(ux-.54,3.66,16.84),.086,.061,10)
    # Two readable orange lifesaving rings and working-looking fenders.
    for s in (-1,1):
        for z in (18.57,22.73):
            xx=ux+s*1.965
            for j in range(16):
                a,b=j*2*math.pi/16,(j+1)*2*math.pi/16
                T("LifesavingRings",WHITE if j%4==0 else "LifeBuoyCoral",
                  (xx,2.48+math.cos(a)*.19,z+math.sin(a)*.19),(xx,2.48+math.cos(b)*.19,z+math.sin(b)*.19),.043,seg=6)
    for zz in (17.37,23.66):
        xx=5.20
        a=(3.84,.425,zz-.49); b=(xx,-.295,zz); mp=(4.52,-.36,zz-.2)
        T("FerryMooringLines","Straw",a,mp,.027,seg=8)
        T("FerryMooringLines","Straw",mp,b,.027,seg=8)
    # Internal waiting bench stays clear of the 2.98-m gangway corridor at local Z~20.
    B("FerryInsetBench","FloorOak",(7.68,DECK+.46,17.34),(1.84,.08,.39))
    for ss in (-1,1):
        B("FerryInsetBench","SteelShade",(7.68+ss*.59,DECK+.21,17.34),(.08,.43,.36))
    C("FerryInsetSeat",(7.68,DECK+.246,17.34),(1.84,.49,.40))

def shelter():
    # Broad shade and open footprint, visibly scaled relative to the pier and stair.
    g="PaleCorrugatedFerryWaitingCanopy"
    xyz=[(-8.77,-4.84),(-4.76,-4.84),(-4.76,4.65),(-8.77,4.65)]
    for dx in (-8.66,-4.86):
        for zz in (-4.46,-.01,4.25):
            T(g,"SeaGray",(dx,.011,zz),(dx,2.73,zz),.077,.077,12)
            B(g,CAP,(dx,.058,zz),(.27,.116,.27))
            CY("WaitingCanopyPost_"+str(dx)+"_"+str(zz),dx,zz,0,2.73,.085)
        BM(g,"CanopyBiscuit",(dx,2.70,-4.94),(dx,2.72,4.74),.121)
    for i in range(38):
        z=-4.76+i*.25
        BM(g,"CanopyBiscuit",(-8.98,2.75,z),(-4.59,2.99,z),.248,.062)
        BM(g,"CorrugationShade",(-8.98,2.792,z+.114),(-4.59,3.025,z+.114),.025)
    for xx in (-8.99,-4.58):
        y=2.77 if xx<-7 else 3.0
        B(g,METAL,(xx,y,.00),(.091,.127,9.77))
    B("ShadedIslandWaitingBench","FloorOak",(-7.78,.47,1.13),(.51,.094,2.8))
    B("ShadedIslandWaitingBench","FloorOak",(-8.01,.78,1.13),(.112,.151,2.8))
    for zz in (.01,2.27):
        B("ShadedIslandWaitingBench","SeaGray",(-7.78,.33,zz),(.47,.652,.111))
    C("ShadedWaitingBenchBody",(-7.81,.395,1.13),(.55,.79,2.82))
    # Freestanding timetable as a genuine fixture: hand modeled color blocks, no branding or franchise text.
    x,z=-5.51,2.62
    B("FerryServiceTimetable","SeaGray",(x,.94,z),(.08,1.88,.09))
    B("FerryServiceTimetable","CanopySignBlue",(x,1.72,z),(1.06,.97,.09))
    B("FerryServiceTimetable","PaperIvory",(x,1.69,z+.056),(.91,.76,.038))
    for j in range(5):
        B("FerryServiceTimetable","SeaGray",(x,1.906-j*.120,z+.078),(.758,.019,.017))
        B("FerryServiceTimetable","SeaGray",(x-.32,1.965-j*.121,z+.078),(.08,.044,.018))
    C("PortTimetablePole",(x,.58,z),(.068,1.16,.081))
    # Functional delineators behind shore meter, not across the straight player axis.
    for i,z in enumerate((3.24,4.31,5.32)):
        x=6.97+i*.49
        B("WaitingTrafficCones","Rubber",(x,.017,z),(.45,.035,.45))
        T("WaitingTrafficCones","FenderAmber",(x,.033,z),(x,.48,z),.193,.046,8)
        T("WaitingTrafficCones","White",(x,.26,z),(x,.32,z),.120,.101,8) if "White" in m.PALETTE else T("WaitingTrafficCones",WHITE,(x,.26,z),(x,.32,z),.120,.101,8)
    for i in range(6):
        x=5.05+(i//3)*.13; z=-3.8+i*1.4
        B("HarborApronDirectionalStriping","PaintWarmWhite",(x,.011,z),(.059,.013,.61))

def preview():
    scene=bpy.context.scene
    scene.render.engine="BLENDER_WORKBENCH"
    scene.render.resolution_x=1220; scene.render.resolution_y=905; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    setup=scene.display.shading
    setup.light="STUDIO";setup.studio_light="paint.sl";setup.color_type="MATERIAL"
    setup.show_shadows=True;setup.show_cavity=True;setup.cavity_type="BOTH"
    setup.curvature_ridge_factor=1.08;setup.curvature_valley_factor=.82
    setup.cavity_ridge_factor=1.05;setup.cavity_valley_factor=.92
    setup.show_specular_highlight=True
    setup.background_type="WORLD"
    scene.world=bpy.data.worlds.new("Beryl bay")
    scene.world.color=(.23,.38,.44)
    B("ProofOnlySea","PoolGlass",(5,-2.231,10),(130,.43,130))
    B("ProofOnlyShore",PALE,(0,-.71,-2.62),(18.05,1.42,17.10))
    for g in ("ProofOnlySea","ProofOnlyShore"):
        m.build_mesh(g)
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    scene.camera=cam
    cam.data.type="ORTHO"
    for label,eye,aim,lens in (
        ("orthographic",(-30,-38,31),(2,-11,1.15),39.65),
        ("arrival",(1,3.3,2.29),(5,-19.5,1.63),53),
        ("boarding",(-.08,-18.9,2.06),(6.15,-19.87,.35),42)):
        cam.location=eye
        cam.data.type="ORTHO" if label=="orthographic" else "PERSP"
        cam.data.ortho_scale=lens if label=="orthographic" else 30
        cam.data.lens=45 if label=="orthographic" else lens
        m.look_at(cam,aim)
        scene.render.filepath=str(PROOF/f"port2_{label}.png")
        bpy.ops.render.render(write_still=True)

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.name="A01 Ferry Landing – Original Port 2"
    bpy.context.scene.unit_settings.system="METRIC"
    bpy.context.scene["godot_origin"]="18,2,67"
    bpy.context.scene["boarding"]="pier X 13.65..22.35; gangway X22.28..24.1, Z85.36..88.34; deck Y1.63"
    bpy.context.scene["provenance"]="Original solids and materials; no imported assets"
    OUT.mkdir(parents=True,exist_ok=True)
    SOURCE.mkdir(parents=True,exist_ok=True)
    PROOF.mkdir(parents=True,exist_ok=True)
    dock(); gangway(); hull(); shelter()
    bpy.context.scene["waiting_shelter_world_bounds"]="on dry west apron: X10.11–14.52, Z59.50–69.18, grade Y2"
    for group in list(m.buckets):
        obj=m.build_mesh(group)
        if group in WAITING_SHELTER_GROUPS or group.startswith("WaitingCanopyPost_"):
            obj.location=WAITING_SHELTER_LAND_SHIFT
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if "--preview-only" not in args:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/"port.blend"))
        bpy.ops.export_scene.gltf(filepath=str(OUT/"port.glb"),export_format="GLB",export_yup=True,export_animations=False)
    if "--preview" in args or "--preview-only" in args:
        preview()
if __name__=="__main__":
    main()
