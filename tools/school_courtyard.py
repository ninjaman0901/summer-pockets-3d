"""B03 exterior. Project-original geometry; local Godot +Z faces the approach.
Sizes refer to this walkable design, not the dimensions of any real-world school.
Generated via build_village.py -- --school (uses the same landmarks kit).
"""
import math
from math import sin, cos, pi, ceil
from random import Random

import build_landmarks as kit
from build_landmarks import box, beam, tube, pts, colbox, colcyl

DECK = .136
WATER = .076
CENTRE = 9.2
LANE = 2.05
LEN = 25
LEFT = CENTRE - LANE*2
RIGHT = CENTRE + LANE*2
SIDE_L = 3.35
SIDE_R = 15.48
BACK = -17.85
GATE = 18.5
R = Random(322)
palette = dict(
    FoamTile='b0b7ad', Coping='bdb8a2', UnderTile='438fb0', MarineTile='287597',
    CourtWash='a7a292', CourtAsh='838781', SandPaving='a7a08a', WetStone='918e84',
    CourtOxide='9b896a', PoolRim='76a5a5', LaneBlue='217dba', LaneTangerine='f79937',
    DeepInk='275875', SunlitSteel='8da6ac', StaffGreen='4c927d', BeamWhite='ecead8',
    PoolBlue='52cbd5', PoolFoam='abf1e7', PoolShadow='3eb9cb', LeafDeep='264931',
    LeafMid='316135', LeafYoung='518142', LeafLime='749944', PeakLeaf='89a943',
    Flower='a1afe7', FlowerLight='c5c7f1', Iris='848bd1', Limb='73614a', Bronze='93644d',
    Lawn='87a353', Dust='b89e75', BlueCanvas='398cbe', AquaCanvas='67b7c5',
    UmbraBlue='367492', Whistle='dc7749', BrassRing='e9a04f', Net='6a9c88',
    ArtWall='beb9a1', FenceShade='b6bba9', Chalk='e6e4d9', LawnStone='969a87',
    PoolLadder='8fa5aa', PoolLane='287a98', DarkTimber='635042', CoolTrim='5e837d',
    CoverShadow='9daaa1', ScreenShadow='9dbdc0', WindowShade='587383', Breeze='dbd5bd',
)


def box_xz(group, mat, xl, xr, back, front, lo, hi, collide=False):
    assert xr > xl and front > back and hi > lo, (group, xl, xr, back, front, lo, hi)
    centre=((xl+xr)*.5,(lo+hi)*.5,(back+front)*.5)
    dims=(xr-xl,hi-lo,front-back)
    box(group,mat,centre,dims)
    if collide:
        colbox(group+'Hull',centre,dims)


def ellipsoid(group, c, radius, tint, steps=7, angle=0):
    """Small irregular clumps; face colour is bent upward for cool under-canopy greens."""
    x,y,z=c
    rx,ry,rz=radius
    rings=[(.73,-.56), (1.,.05), (.69,.67)]
    vertices=[(x,y-ry,z)]
    for j,(scale,dy) in enumerate(rings):
        for i in range(steps):
            t=(i+j*.45)*2*pi/steps+angle
            d=scale*R.uniform(.91,1.09)
            vertices.append((x+cos(t)*rx*d, y+(dy+R.uniform(-.11,.11))*ry, z+sin(t)*rz*d))
    vertices.append((x,y+ry,z))
    groups=[[],[],[],[]]
    for i in range(steps):
        a,b=i+1,1+(i+1)%steps
        groups[0].append((0,a,b))
        for j in range(2):
            groups[j+1].append((a,a+steps,b+steps,b))
            a+=steps; b+=steps
        groups[3].append((len(vertices)-1,b,a))
    for j,faces in enumerate(groups):
        pts(group,tint[min(len(tint)-1,j)],vertices,faces)


def tree(x,z,size):
    g='SchoolCamphors'
    ty=3.35*size
    tube(g,'Limb',(x,-.22,z),(x+.13*size,ty,z),.21*size,.104*size,9)
    colcyl('SchoolTree',x,z,-.1,ty*.87,.18*size)
    for i in range(8):
        turn=2.4*i+.61*x
        dx,dz=cos(turn),sin(turn)
        length=(.48+.85*(1-i/8))*size
        ox,oz=x+length*dx,z+length*dz
        h=ty+i*.258*size
        rad=size*R.uniform(1.1,1.5)
        tube(g,'Limb',(x+.085,ty*.57+i*.112*size,z),(ox,h-.37*size,oz),.103*size,.058*size,7)
        shade=['LeafDeep','LeafMid','LeafYoung',('LeafLime' if i<6 else 'PeakLeaf')]
        ellipsoid(g,(ox,h,oz),(rad,rad*.81,rad*.91),shade,9,turn)
        for j in range(3):
            a=turn+j*.97-.87
            px=ox+rad*.77*cos(a)
            pz=oz+rad*.77*sin(a)
            py=h+rad*(.19 if j else -.12)
            ellipsoid(g,(px,py,pz),(rad*.48,rad*.39,rad*.48),shade,7,a)


def bed(x,z,dx,dz,flowers=True):
    """Stone planters sized for the approaches rather than over the marked walking path."""
    centre=(x,.20,z)
    box('PlanterStone','LawnStone',centre,(dx,.47,dz))
    colbox('PlanterStone',centre,(dx,.47,dz))
    box('PlanterStone','CourtAsh',(x,.437,z),(dx+.065,.081,dz+.065))
    box('PlanterStone','Earth',(x,.48,z),(dx-.14,.036,dz-.14))
    steps=max(1,round(max(dx,dz)/.59))
    for n in range(steps):
        t=(n+.5)/steps-.5
        px=x+(t*dx if dx>dz else 0)
        pz=z+(t*dz if dx<=dz else 0)
        ellipsoid('Hydrangea',(px,.69,pz),(.54,.398,.51),['LeafDeep','LeafMid','LeafYoung','LeafLime'],7,t)
        if not flowers:
            continue
        for j in range(3):
            a=R.random()*6.28
            u=px+cos(a)*.29
            v=pz+sin(a)*.28
            y=.92+.167*R.random()
            ellipsoid('Hydrangea',(u,y,v),(.139,.124,.146),['Iris','Flower','FlowerLight'],5,a)


def bench(x,z,width,floor):
    g='SchoolBench'
    for s in [-1,1]:
        u=x+s*(width*.5-.28)
        box(g,'CoolTrim',(u,floor+.203,z),(.105,.462,.435))
        beam(g,'CoolTrim',(u,floor+.19,z-.145),(u,floor+.864,z-.293),.065)
    for i in range(4):
        box(g,'CedarMellow',(x,floor+.443,z-.186+.124*i),(width,.068,.106))
    for i in range(2):
        box(g,'CedarMellow',(x,floor+.595+.162*i,z-.217-.04*i),(width,.142,.062))
    colbox('SchoolBench',(x,floor+.268,z),(width,.536,.466))
    colbox('SchoolBench',(x,floor+.65,z-.226),(width,.41,.071))


def court(sign):
    # Court plates are thinner than the old disconnected apron. The underlying
    # grade equals zero near both accessible paths; approaches remain continuous.
    box_xz('CampusPaths','CourtWash',-14.83,3.38,-5.54,5.61,-.17,.036)
    box_xz('CampusPaths','SandPaving',-7.11,-3.69,5.46,23.91,-.165,.048)
    box_xz('CampusPaths','SandPaving',-4.02,7.28,19.48,22.03,-.17,.039)
    box_xz('CampusPaths','CourtWash',3.42,7.25,18.41,20.69,-.1,.054)
    box_xz('CampusPaths','CourtOxide',-14.63,-7.14,5.6,20.86,-.15,.026)
    for x in (-7.18,-3.61):
        for i in range(12):
            z=6.315+1.481*i
            if x>-4 and 19.12<z<22.55:
                continue
            box('CampusPaths','CourtAsh',(x,.037,z),(.123,.074,1.456))
    for i in range(12):
        box('CampusPaths','CourtAsh',(-5.4,.049,6.001+1.49*i),(3.408,.005,.017))
    for i in range(4):
        x=-11.26+i*.704
        for s in (-1,1):
            tube('SchoolCycleRack','SteelShade',(x,.019,6.54+s*.41),(x,.659,6.54+s*.41),.027,seg=8)
        tube('SchoolCycleRack','SteelShade',(x,.656,6.13),(x,.656,6.95),.027,seg=8)
    colbox('SchoolCycleRack',(-10.203,.34,6.54),(2.3,.66,.85))
    # Pale gravel under field stripes; intentionally no props on the doorway axis.
    for i in [-1,1]:
        box('FieldLines','Chalk',(-10.84+2.48*i,.031,13.91),(.043,.006,10.6))
        box('FieldLines','Chalk',(-10.84,.031,13.91+5.28*i),(4.92,.006,.043))
    box('FieldLines','Chalk',(-10.84,.031,13.91),(4.94,.006,.047))
    bed(-12.0,21.59,5.07,1.023)
    bed(-1.92,13.9,1.19,4.8)
    bed(-.94,22.58,4.23,1.24)
    bed(-14.61,7.04,1.04,3.01,False)
    for (x,z,s) in [(-13.65,-10.9,1.49),(-6.76,-11.59,1.25),(-1.9,-8.64,1.27),
                     (-10.46,-19.57,1.42),(-2.7,-19,1.41), (2.83,-21.4,1.6),
                     (8.31,-21.5,1.72),(13.27,-21.1,1.49),(1.12,10.14,1.11),
                     (.81,17.04,1.04),(-14.59,17.91,.94)]:
        tree(x,z,s)
    bench(.72,7.18,2.05,0)
    bench(-5.52,-8.85,2.34,0)
    for x in (-7.58,-3.2):
        box_xz('GatePillar','ArtWall',x-.35,x+.35,22.47,23.17,-.07,1.53,True)
        box('GatePillar','LawnStone',(x,1.57,22.82),(.81,.12,.83))
        for i in (1,2,3):
            box('GatePillar','FenceShade',(x,i*.392,22.82),(.71,.023,.716))
    box('GatePillar','Bronze',(-7.58,.87,23.18),(.591,1.035,.046))
    for idx,c in enumerate('鳥白島'):
        sign(c,-7.58,1.16-.296*idx,23.209,.227,'Coping')
    for a,b in [(-14.7,-7.93),(-2.78,2.98)]:
        box_xz('GatePillar','ArtWall',a,b,22.94,23.18,-.12,.58,True)
        box_xz('GatePillar','LawnStone',a,b,22.909,23.22,.576,.675)
    # A school flag with the original, abstract two-wave emblem, not an official logo.
    x,z=-1.32,6.02
    tube('CampusFlag','GraniteCool',(x,-.04,z),(x,.44,z),.28,.228,12)
    colcyl('CampusFlag',x,z,-.05,.49,.28)
    tube('CampusFlag','PoolLadder',(x,.43,z),(x,7.1,z),.054,.038,9)
    colcyl('CampusFlag',x,z,.44,7,.055)
    for i in range(11):
        def uv(i,j):
            u=i/11
            return (x+1.6*u,6.91-.94*j-.12*u+.075*sin(u*6.2),z+.139*sin(u*9.7+j*.73))
        for j,(aa,bb,col) in enumerate([(0,.69,'Breeze'),(.69,.82,'AquaCanvas'),(.82,.91,'Breeze'),(.91,1,'BlueCanvas')]):
            pts('CampusFlag',col,[uv(i,aa),uv(i+1,aa),uv(i+1,bb),uv(i,bb)],[(0,1,2,3)])


def shade(x,z,w,d):
    """Pale, salt-bleached striped canvas with real slope and a folded front edge."""
    g='SummerCanvas'
    for sx in (-1,1):
        for sz in (-1,1):
            u=x+sx*(w*.5-.14)
            v=z+sz*(d*.5-.18)
            tube(g,'BeamWhite',(u,DECK,v),(u,2.69,v),.049,seg=8)
            tube(g,'StaffGreen',(u,DECK,v),(u,.41,v),.074,seg=8)
            colcyl('SummerCanvas',u,v,DECK,2.66,.071)
            beam(g,'SunlitSteel',(u,2.03,v),(u-.47*sx,2.63,v),.036)
        beam(g,'SunlitSteel',(u,2.64,z-d*.5),(u,2.64,z+d*.5),.068)
    for vz in (z-.5*d,z+.5*d):
        box(g,'CoolTrim',(x,2.65,vz),(w+.09,.072,.075))
    n=round(w/.39)
    for i in range(n):
        x0=x-w*.5+w*i/n
        x1=x-w*.5+w*(i+1)/n
        color='AquaCanvas' if i%2 else 'Breeze'
        for sign in (-1,1):
            f=z+d*.5*sign
            pts(g,color,[(x0,2.66,f),(x1,2.66,f),(x1,3.20,z),(x0,3.20,z)],
                [(0,1,2,3)])
            pts(g,color,[(x0,2.66,f),(x1,2.66,f),(x1,2.47,f),((x1+x0)/2,2.41,f),(x0,2.47,f)],
                [(0,1,2,3,4)])
    box(g,'PoolLadder',(x,3.20,z),(w+.08,.057,.058))
    for sx in (-1,1):
        u=x+sx*(w*.5-.13)
        for sz in (-1,1):
            beam(g,'BeamWhite',(u,2.622,z+sz*d*.5),(u,3.17,z),.081)
            beam(g,'CoolTrim',(u,2.651,z),(u,3.17,z),.042)

def fence(a,b,wall=.88,ht=2.17):
    x0,z0=a; x1,z1=b
    span=math.hypot(x1-x0,z1-z0)
    n=max(1,ceil(span/2.23))
    def at(t,y=DECK):
        return x0+(x1-x0)*t,y,z0+(z1-z0)*t
    def bar(y,w,h,mat):
        box('PoolPerimeter',mat,at(.5,y),(span if z0==z1 else w,h,w if z0==z1 else span))
    # Lower plaster block, shallow inset bed-joints, dark capstone, light mesh above.
    bar((wall-.12)*.5,.173,wall+.12,'ArtWall')
    bar(wall-.015,.20,.061,'FenceShade')
    bar(wall+.027,.217,.046,'Coping')
    if wall>.68:
        for j in range(1,round((wall-DECK)/.212)):
            bar(wall-.218*j,.18,.01,'CourtAsh')
    for i in range(n+1):
        x,_,z=at(i/n)
        box('PoolPerimeter','StaffGreen',(x,(ht+wall)*.5,z),(.063,ht-wall,.063))
        box('PoolPerimeter','SunlitSteel',(x,ht,z),(.079,.041,.079))
        if i%2==0:
            box('PoolPerimeter','FenceShade',(x,(wall-.06)*.5,z),(.219,wall+.06,.219))
    # Retain a clear view through the fence; no transparent texture or overlay.
    for y in [wall+.088,ht-.037]:
        bar(y,.041,.052,'StaffGreen')
    rows=round((ht-wall-.125)/.192)
    for j in range(1,rows):
        bar(wall+.088+(ht-wall-.125)*j/rows,.015,.014,'Net')
    for i in range(n):
        for j in range(1,8):
            x,_,z=at((i+j/8)/n)
            box('PoolPerimeter','Net',(x,(ht+wall)*.5,z),(.014,ht-wall-.08,.014))
    colbox('PoolPerimeter',at(.5,ht*.5),(span if z0==z1 else .205,ht,.205 if z0==z1 else span))


def curb_and_water():
    # Long side decks, capstones, drainage grate and visible splash lip.
    for s in (-1,1):
        x=LEFT if s<0 else RIGHT
        fx=SIDE_L if s<0 else SIDE_R
        box_xz('PoolApron','CourtWash',min(fx,x),max(fx,x),-12.5,12.5,-.215,DECK,True)
        for i in range(25):
            z=-12+i
            box('PoolCoping','Coping' if i%4 else 'FoamTile',(x+s*.118,.144,z),(.24,.157,.996))
            box('PoolCoping','UnderTile',(x+s*.01,.124,z),(.019,.110,.993))
            box('PoolGrate','CourtAsh',((fx+x)*.5,DECK+.001,z-.5),(abs(x-fx)-.14,.004,.015))
        box('PoolGrate','StaffGreen',(x+s*.365,.14,0),(.127,.011,25.34))
        for i in range(127):
            box('PoolGrate','PoolRim',(x+s*.365,.15,-12.60+.20*i),(.133,.015,.137))
        z=12.5*s
        outer=BACK if s<0 else GATE
        box_xz('PoolApron','CourtWash',SIDE_L,SIDE_R,min(outer,z),max(outer,z),-.17,DECK,True)
        for i in range(18):
            xx=CENTRE+(i-8.5)*8.68/18
            box('PoolCoping','Coping' if i%4 else 'FoamTile',(xx,.144,z+s*.12),(8.68/18-.006,.157,.24))
            box('PoolCoping','UnderTile',(xx,.124,z+s*.008),(8.68/18-.006,.107,.02))
        box('PoolGrate','StaffGreen',(CENTRE,.141,z+s*.365),(8.99,.012,.129))
        for i in range(45):
            box('PoolGrate','PoolRim',(CENTRE-4.4+.20*i,.15,z+s*.365),(.138,.015,.136))
        for i in range(6):
            z0=z+s*(i+.5)*.89
            box('PoolGrate','CourtAsh',(9.416,DECK+.001,z0),(12.03,.004,.015))
        for i in range(12):
            box('PoolGrate','CourtAsh',(3.48+i,DECK+.0018,(z+outer)*.5),(.015,.004,abs(z-outer)-.09))
    # Ramp to the pool's open gate. Ground extends below the entire deck.
    verts=[(x,y,z) for x in [4.34,7.06] for z,y in [(18.48,DECK),(19.89,.038),(19.89,-.073),(18.48,-.073)]]
    faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    # Outward faces: +X side, -X side, +Y rising tread, then front / bottom / closure.
    faces=[tuple(reversed(face)) for face in faces]
    pts('ViewingRamp','WetStone',verts,faces)
    pts('ViewingRamp-colonly','CollisionProxy',verts,faces)
    # Shallow static GLB colours, overridden in Godot by a single untextured surface.
    # Use physical mesh coordinates as the water shader domain (no time dependency in collisions).
    for i in range(16):
        x=LEFT+i*8.2/16
        for j in range(25):
            z=-12.5+j
            m=('PoolShadow' if (i in (0,15) or j in (0,24)) else 'PoolBlue')
            pts('PoolWater',m,[(x,WATER,z),(x,WATER,z+1),(x+.5125,WATER,z+1),(x+.5125,WATER,z)],[(0,1,2,3)])
    # A water no-walk proxy up to the genuine edge of the tiled coping. The game
    # also tags this particular collider as unsuitable for landing from flight.
    colbox('SchoolPoolNoLanding',(CENTRE,.13,0),(8.64,.46,25.44))
    for i in range(4):
        xx=LEFT+LANE*(i+.5)
        box('PoolTrainingMarks','PoolLane',(xx,WATER+.002,0),(.104,.002,21.80))
        for s in [-1,1]:
            box('PoolTrainingMarks','PoolLane',(xx,WATER+.002,10.9*s),(.78,.002,.117))
    # Lobed buoys: one continuous submerged cord and individual float segments.
    for i in range(1,4):
        x=LEFT+LANE*i
        tube('LapDividers','UnderTile',(x,WATER+.038,-12.53),(x,WATER+.038,12.53),.022,seg=6)
        for j in range(100):
            z=-12.5+j*.25
            near=j<18 or j>=82
            color='LaneTangerine' if near else 'LaneBlue'
            if j%5 in (0,1):
                color='Coping' if near else 'PoolFoam'
            if j in [17,18,81,82,48,49,50,51]:
                color='Whistle' if near else 'LaneTangerine'
            tube('LapDividers',color,(x,WATER+.033,z+.008),(x,WATER+.033,z+.239),.066,.061,8)
    # Two U-shaped stainless ladders. Their feet meet the coping; the long dry routes
    # remain clear outside the rails.
    for side,z in [(-1,8.6),(1,-8.21)]:
        x=LEFT if side<0 else RIGHT
        for offset in [-.28,.28]:
            profile=[(-.15,.059),(-.15,.594),(-.122,.748),(-.075,.827),(.03,.878),
                     (.174,.878),(.3,.82),(.37,.69),(.394,.434),(.394,.14)]
            for a,b in zip(profile,profile[1:]):
                tube('PoolRails','PoolLadder',(x+side*a[0],a[1],z+offset),
                     (x+side*b[0],b[1],z+offset),.037,seg=8)
            colbox('LadderRail',(x+side*.126,.457,z+offset),(.554,.745,.08))


def details(sign):
    # Low starting blocks on one short end. Numbers are real mesh lettering.
    for i in range(4):
        x=LEFT+(i+.5)*LANE
        box('DiveBlocks','FoamTile',(x,.354,-12.982),(.507,.46,.547))
        box('DiveBlocks','PoolRim',(x,.194,-12.982),(.636,.12,.68))
        box('DiveBlocks','DeepInk',(x,.56,-12.982),(.69,.084,.716))
        box('DiveBlocks','Chalk',(x,.619,-12.982),(.69,.043,.72))
        colbox('DiveBlock',(x,.36,-12.982),(.684,.582,.706))
        sign(str(i+1),x,.37,-12.699,.218,'DeepInk')
    shade(9.37,-16.19,9.68,2.53)
    for x in (6.17,9.36,12.49):
        bench(x,-16.66,2.18,DECK)
    # Poolside timing face under the canopy on a white enamel leg.
    x,z=13.32,-15.39
    tube('PaceClock','BeamWhite',(x,.13,z),(x,2.26,z),.06,seg=8)
    colcyl('PaceClock',x,z,.13,2.36,.11)
    tube('PaceClock','CoolTrim',(x,1.73,z),(x,1.73,z+.088),.452,seg=24)
    tube('PaceClock','Chalk',(x,1.73,z+.08),(x,1.73,z+.11),.40,seg=24)
    for i in range(12):
        a=i*pi/6
        beam('PaceClock','DeepInk',(x+.297*sin(a),1.73+.297*cos(a),z+.126),
                                   (x+.37*sin(a),1.73+.37*cos(a),z+.126),.022)
    beam('PaceClock','Whistle',(x-.064,1.58,z+.137),(x+.129,2.05,z+.137),.033)
    # One lifering & two-tone under-eave rack.
    x,y,z=8.42,1.22,17.9
    tube('RescuePost','SunlitSteel',(x,.13,z),(x,1.73,z),.056,seg=9)
    colcyl('RescuePost',x,z,.13,1.78,.104)
    for i in range(24):
        t=i*pi/12
        tube('RescuePost','Whistle' if i%6 < 4 else 'Chalk',(x+.34*cos(t),y+.34*sin(t),z-.128),
                    (x+.34*cos(t+pi/12),y+.34*sin(t+pi/12),z-.128),.088,seg=7)
    beam('RescuePost','CoolTrim',(x,1.49,z),(x,1.57,z-.139),.076)
    for x in [4.372,7.028]:
        box('PoolGate','StaffGreen',(x,1.35,18.5),(.138,2.72,.14))
        colbox('PoolGate',(x,1.35,18.5),(.138,2.72,.14))
    box('PoolGate','DeepInk',(5.7,2.591,18.5),(3.04,.499,.123))
    box('PoolGate','FoamTile',(5.7,2.864,18.5),(3.19,.077,.33))
    sign('プール',5.7,2.593,18.574,.29,'Chalk')
    # Two wind-bowed signal lines retain clear camera space above the ends.
    for z in [-7.35,7.35]:
        for x in [3.51,15.33]:
            tube('Pennants','PoolLadder',(x,.11,z),(x,3.53,z),.041,seg=8)
            colcyl('Pennants',x,z,.13,3.45,.045)
        def line(i):
            t=i/24
            return (3.51+t*11.82,3.428-1.44*t*(1.-t),z)
        for i in range(24):
            a,b=line(i),line(i+1)
            tube('Pennants','SunlitSteel',a,b,.014,seg=5)
            color=('BlueCanvas','Breeze','LaneTangerine','Breeze')[i%4]
            pts('Pennants',color,[a,b,((a[0]+b[0])*.5-.039,a[1]-.375,z+.065+.061*sin(i))],[(0,1,2)])


def make(sign):
    kit.PALETTE.update(palette)
    R.seed(322)
    court(sign)
    curb_and_water()
    fence((SIDE_L,BACK),(SIDE_R,BACK),wall=1.31,ht=2.47)
    fence((SIDE_L,BACK),(SIDE_L,GATE),wall=.64,ht=1.98)
    fence((SIDE_R,BACK),(SIDE_R,GATE),wall=1.08,ht=2.24)
    fence((SIDE_L,GATE),(4.37,GATE),wall=.73,ht=1.98)
    fence((7.03,GATE),(SIDE_R,GATE),wall=.73,ht=1.98)
    details(sign)

