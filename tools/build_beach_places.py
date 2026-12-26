"""Original open beach house and walking breakwater for P1.
From project root: blender -b --factory-startup -t 3 -P tools/build_beach_places.py
Authored, offline mesh primitives. Local coordinates X,Y(up),Z, +Z toward the water
for C03 (rotated 180deg by places.json); C04 extends from the sand toward -Z.
"""
from pathlib import Path
import bpy, sys, random
from math import pi, sin, cos
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import build_landmarks as kit
from build_landmarks import box, beam, tube, colbox, colcyl, pts
kit.PALETTE.update({
    'CollisionProxy':'bf6177','SeaWash':'599da3','SeaTrim':'376876','Plaster':'ebead9',
    'Strawberry':'d95248','WaxOrange':'e88039','LemonSun':'f7d669','LimeFruit':'86ae62',
    'GlassBright':'83bbca','WindowLight':'b5dfdc','SummerSky':'5b96b8','PineDark':'40736c',
    'StoneSand':'beb7a4','StoneBlue':'7f9094','SandDark':'837668','AmberWood':'b77547',
    'RoofBlue':'42596e','SteelBlue':'4e7586','CreamWood':'dbc190','WallShadow':'cacdbd',
    'CedarDeep':'614944','SlateStone':'747a77','WetStone':'596967','Thread':'f4eccb'
})
R=random.Random(3264)
# Bright bands and halyard keep a readable silhouette from the seaward walk.
def lifering(g,x,y,z,r=.34):
    for i in range(24):
        a=2*pi*i/24;b=2*pi*(i+1)/24
        p=(x+r*cos(a),y+r*sin(a),z)
        q=(x+r*cos(b),y+r*sin(b),z)
        m='FreshLime' if i%6 in (1,2) else 'Strawberry'
        tube(g,m,p,q,r*.235,seg=9)
    for s in (-1,1):
        for a,b in [((x+s*.11,y+r,z),(x+s*.4,y+r*.72,z)),((x+s*.4,y+r*.72,z),(x+s*.4,y-r*.72,z)),((x+s*.4,y-r*.72,z),(x+s*.11,y-r,z))]:
            tube(g,'Thread',a,b,.013,seg=6)

def chair(g,x,z,w=1.55):
    for s in (-.5,-.167,.167,.5):
        box(g,'FloorOakPale',(x,.458,z+s*.37),(w,.068,.116))
    for s in (-1,1):
        box(g,'CedarEnd',(x+s*w*.34,.206,z),(.13,.435,.392))
        box(g,'FloorOak',(x+s*w*.34,.386,z),(.18,.09,.448))
    box(g,'SlatShade',(x,.22,z),(w*.69,.095,.09))
    colbox(g+'Seat',(x,.24,z),(w,.49,.465))

def umbrella(g,x,z,col='Strawberry'):
    tube(g,'SlatShade',(x,-.19,z),(x,2.79,z),.037)
    tube(g,'Straw',(x,2.79,z),(x,2.92,z),.094,.045)
    for i in range(10):
        a=2*pi*i/10;b=2*pi*(i+1)/10
        m=col if i%2==1 else 'FreshLime'
        def point(rad,t,y):return (x+rad*cos(t),y,z+rad*sin(t))
        for r,y,w,h in [(.048,2.8,.73,2.642),(.73,2.642,1.6,2.266),(1.6,2.266,1.61,2.135)]:
            vs=[point(r,a,y),point(r,b,y),point(w,b,h),point(w,a,h)]
            if w==1.61:
                vs.append(point(1.58,(a+b)*.5,h-.085))
                vs[2],vs[4]=vs[4],vs[2]
                vs[3],vs[4]=vs[4],vs[3]
            # Close each fabric panel with a slight thickness: both sides visible.
            n=len(vs);vs.extend([(u,v-.018,t) for u,v,t in vs])
            faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
            faces.extend((j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n))
            pts(g,m,vs,faces)
        beam(g,'CreamWood',point(.03,a,2.61),point(1.53,a,2.24),.019)
    colcyl(g+'Spindle',x,z,-.08,2.72,.052)

def board(g,x,z,y,bend,m):
    # Rounded vertical surfboard with cream stringer and painted bands.
    profile=[(0,.075),(.12,.175),(.42,.26),(1.05,.303),(1.54,.26),(1.88,.18),(2.03,.08),(2.06,.024)]
    for (a,wa),(b,wb) in zip(profile,profile[1:]):
        points=[]
        for h,w in [(a,wa),(b,wb)]:
            for d,e in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                points.append((x+w*d+bend*h,y+h,z+.04*e-h*.075))
        pts(g,m,points,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(7,4,5,6),(0,3,2,1)])
    for i,(a,b,w) in enumerate(((.54,.711,.521),(.749,.826,.555))):
        beam(g,'OldWhite',(x+bend*a,y+a,z+.047-a*.075),(x+bend*b,y+b,z+.047-b*.075),w,.01)
    beam(g,'OldWhite',(x,y,z+.046),(x+bend*2.04,y+2.04,z+.046-2.04*.075),.018,.012)

def beach_house():
    g='01BeachHouse'; shade='02Sunshade'; cafe='03ShavedIce'; detail='04Porch'
    # Weathered plaster lodging, some attic windows half open.
    box(g,'Plaster',(0,1.44,-2.43),(9.3,3.16,4.50))
    box(g,'StoneShadow',(0,.172,-2.43),(9.48,.52,4.68))
    box(g,'SeaWash',(0,.59,-2.40),(9.39,.42,4.53))
    box(g,'Plaster',(0,4.138,-2.37),(9.45,2.40,4.86))
    box(g,'OldWhite',(0,3.006,-2.37),(9.76,.23,5.12))
    colbox('LodgingWall',(0,2.61,-2.415),(9.40,5.42,4.61))
    # Open thatch and timber balcony under eaves, not a second playable storey.
    for i in range(5):
        x=-3.64+1.82*i
        box(g,'CedarDeep',(x,4.30,.097),(1.59,1.44,.114))
        box(g,'FreshLime',(x,3.561,.19),(1.72,.083,.23))
        for s in (-1,1):
            box(g,'GlassBright' if (i+s)%3 else 'DeepGlass',(x+s*.379,4.31,.162),(.693,1.286,.055))
            box(g,'WindowLight',(x+s*.379,4.791,.195),(.691,.266,.025))
        box(g,'CreamWood',(x,4.666,.205),(1.52,.032,.042))
        box(g,'PaperIvory',(x,5.08,.232),(1.67,.074,.39))
        if i in (1,4):
            for k in range(13):
                box(g,'WallShadow',(x+.42,3.8+.09*k,.235),(.688,.07,.049))
    for side in (-1,1):
        for k in range(4):
            z=-4.05+1.09*k
            for y in (1.724,4.32):
                box(g,'SeaTrim',(side*4.74,y,z),(.08,1.205,.942))
                box(g,'GlassBright',(side*4.785,y,z),(.025,1.08,.85))
                box(g,'OldWhite',(side*4.806,y+.203,z),(.03,.06,.85))
                box(g,'OldWhite',(side*4.802,y-.592,z),(.13,.065,1.009))
        box(g,'FreshLime',(side*4.46,2.52,-.076),(.113,5.38,.15))
        tube(g,'SteelShade',(side*4.99,-.146,-4.42),(side*4.99,5.36,-4.42),.057)
        for y in (.36,2.66,4.99):
            box(g,'SteelBlue',(side*4.865,y,-4.42),(.29,.074,.162))
    # Shallow pitched, marine blue sheet roof with raised seams and rain gutter.
    for s in (-1,1):
        for i in range(35):
            x=-4.897+i*.288
            beam(g,'RoofBlue' if i%4 else 'KawaraMid',(x,5.96,-2.36),(x,5.29,-2.36+s*2.876),.288,.12)
            beam(g,'SteelBlue',(x+.134,6.022,-2.36),(x+.134,5.35,-2.36+s*2.876),.016,.055)
        box(g,'SeaTrim',(0,5.249,-2.36+s*2.88),(10.18,.18,.134))
        box(g,'FreshLime',(0,5.20,-2.36+s*2.938),(10.18,.056,.104))
        for x in (-4.721,4.721):
            xx=x*.993
            # triangular plaster gable, extruded
            q=[(x,5.256,-2.36),(x,5.92,-2.36),(x,5.256,-2.36+s*2.55)]
            pts(g,'Plaster',q+[(xx,v,t) for u,v,t in q],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)])
    box(g,'SteelBlue',(0,5.992,-2.36),(10.20,.129,.171))
    # Airy ground-floor counter, slatted window shutters and hand-operated ice machine.
    box(cafe,'CedarDeep',(-.53,1.574,-.084),(5.13,1.571,.216))
    box(cafe,'DeepGlass',(-.51,1.578,.026),(4.98,1.449,.031))
    for x in (-2.951,-1.12,.063,1.91):
        box(cafe,'FloorOakPale',(x,1.578,.087),(.091,1.499,.12))
    box(cafe,'OldWhite',(-.5,1.991,.098),(4.926,.052,.107))
    box(cafe,'CedarEnd',(-.45,.512,.392),(5.578,1.049,.748))
    for i in range(32):
        box(cafe,'FloorOakPale' if i%4==1 else 'FloorOak',(-3.14+i*.174,.48,.772),(.161,.972,.05))
    box(cafe,'SeaTrim',(-.46,.258,.824),(5.55,.103,.064))
    box(cafe,'OldWhite',(-.46,1.038,.434),(5.85,.104,1.079))
    colbox('ServingBar',(-.46,.52,.435),(5.85,1.108,1.079))
    for i in range(6):
        x=-2.626+i*.212
        tube(cafe,'Strawberry' if i%2 else 'LemonSun',(x,1.09,.63),(x,1.311,.63),.066,.081)
        tube(cafe,'SeafoamPaper',(x,1.305,.63),(x,1.341,.63),.088,.083)
        tube(cafe,'Straw',(x,1.33,.63),(x+.036,1.435,.63),.008)
    box(cafe,'SeaWash',(1.39,1.148,.529),(.406,.11,.452))
    box(cafe,'OldWhite',(1.39,1.354,.56),(.334,.306,.331))
    tube(cafe,'SeaWash',(1.39,1.501,.56),(1.39,1.704,.56),.229,.195)
    tube(cafe,'Brass',(1.39,1.69,.56),(1.39,1.822,.56),.035)
    beam(cafe,'Brass',(1.39,1.81,.56),(1.663,1.81,.56),.041)
    tube(cafe,'InkTimber',(1.663,1.781,.56),(1.663,1.901,.56),.029)
    for i in range(6):
        x=.9-i*.222
        tube(cafe,'SeafoamPaper',(x,1.096,.762),(x,1.188,.762),.057,.097)
        tube(cafe,['Strawberry','LemonSun','LimeFruit'][i%3],(x,1.188,.762),(x,1.275,.762),.093,.023)
    # Double sliders, small front stoop.
    box(cafe,'SeaTrim',(3.387,1.246,-.035),(1.727,2.411,.317))
    for s in (-1,1):
        x=3.387+s*.40
        box(cafe,'GlassBright',(x,1.32,.139),(.73,1.984,.049))
        for y in (.319,1.19,2.021):
            box(cafe,'CreamWood',(x,y,.175),(.733,.042,.05))
    box(cafe,'WalkStone',(3.39,.086,.419),(1.83,.188,.665))
    colbox('StoopingStone',(3.39,.063,.42),(1.835,.23,.662))
    # Five bays of painted posts with diagonal braces; wide uncovered central aisle.
    for x in (-5.046,-2.482,2.482,5.046):
        box(shade,'SeaTrim',(x,1.234,3.52),(.118,2.692,.118))
        box(shade,'FreshLime',(x,1.582,3.52),(.123,1.238,.128))
        box(shade,'WalkStone',(x,.077,3.52),(.265,.333,.266))
        beam(shade,'SeaTrim',(x,1.967,3.51),(x,2.627,2.778),.081)
        colbox('Post',(x,1.214,3.52),(.168,2.699,.168))
    for i in range(21):
        x=-5.10+i*.510
        fab='SeaWash' if i%2==0 else 'PaperIvory'
        beam(shade,fab,(x,2.926,.025),(x,2.558,3.936),.510,.046)
        box(shade,fab,(x,2.456,3.937),(.509,.204,.041))
        beam(shade,'CreamWood',(x+.252,2.889,.018),(x+.252,2.495,3.93),.03)
    box(shade,'AmberWood',(0,2.451,3.502),(10.545,.135,.121))
    # Ice pennant; bespoke hand-laid stroke glyph and wave trim, no imported logos.
    box(detail,'FreshLime',(-3.87,1.927,3.75),(1.023,1.034,.028))
    box(detail,'SeaTrim',(-3.87,2.431,3.743),(1.22,.056,.069))
    for m in [.0,.091]:
        for j in range(10):
            def wave(i):return (-4.367+.099*i,1.472+m+.034*cos(1.23*i),3.776)
            beam(detail,'SeaWash',wave(j),wave(j+1),.04,.016)
    for line in [[(-.03,.28),(-.03,-.25),(-.096,-.20)],[(-.232,.263),(-.15,.196)],[(-.33,.05),(-.144,.073),(-.192,-.062),(-.319,-.188)],[(.219,.206),(.01,.036),(.228,-.172),(.316,-.19)]]:
        for (x,y),(u,v) in zip(line,line[1:]):
            beam(detail,'Strawberry',(-3.842+x,1.95+y,3.781),(-3.842+u,1.95+v,3.781),.048,.017)
    # Coloured board rack, shaded benches, stools and two broad parasols.
    for i,m in enumerate(['LemonSun','Strawberry','SeaWash']):
        board(detail,-4.44+i*.48,.772+.058*i,-.015,.105,m)
    colbox('Lifeboards',(-3.91,.971,.745),(1.63,2.109,.325))
    lifering(detail,3.813,1.458,.427)
    box(detail,'CedarEnd',(3.813,1.961,.233),(.08,.094,.348))
    for side in (-1,1):
        x=side*4.004
        chair(detail,x,2.43,1.495)
        umbrella(detail,side*7.32,2.722,'Strawberry' if side<0 else 'LemonSun')
        chair(detail,side*7.32,3.336)
        for z in (-1.64,-3.657):
            kit.rounded_bush(detail,side*5.167,0,z,.988)
        for i in range(3):
            tube(detail,'GlassBright',(side*5.094,1.024+i*.058,1.049),(side*5.094,1.126+i*.058,1.049),.107,.138)
        box(detail,'CedarEnd',(side*5.094,.51,1.049),(.392,1.031,.427))
        colbox('JarStand',(side*5.094,.51,1.049),(.394,1.034,.429))

def breakwater():
    g='01SkiffLanding'; edge='02BlueTide'; path='03WhiteRails'; sign='04RedMark'
    # 22 m domestic fishing mole with a continuous shallow step onto its walk cap.
    # Pier extends past the sand/water contour. All stone skirts disappear below
    # chart datum; the top is a separate single uninterrupted collision surface.
    box(g,'StoneShadow',(0,-5.072,-10.5),(3.4,9.712,22))
    for i in range(11):
        z=-.50-2*i
        box(g,R.choice(['StoneSand','GraniteWarm','GranitePale']),(0,-.108,z),(3.6,.27,1.992))
        for side in (-1,1):
            x=side*1.63
            box(g,'GraniteEdge',(x,.092,z),(.327,.168,1.983))
            if i in (1,4,7,9):
                box(g,'FadedSafety',(x,.18,z+.42),(.308,.02,.14))
            if i>=3:
                for j in range(4):
                    box(g,R.choice(['StoneBlue','SlateStone','GraniteCool']),(1.694*side,-.408-.365*j,z),(.154,.354,1.972))
                box(g,'WetStone',(1.691*side,-1.673,z),(.158,.363,1.983))
        box(g,'GraniteJoint',(0,-.067,z+.99),(3.478,.169,.038))
    colbox('QuayDeck',(0,-.732,-10.50),(3.60,1.518,22.0))
    for side in (-1,1):
        x=1.61*side
        colbox('CableRail',(x,.49,-11.125),(.218,1.147,20.66))
        for i in range(11):
            z=-1.21-i*2
            tube(path,'SeaTrim',(x,.142,z),(x,1.061,z),.053,seg=10)
            tube(path,'SteelShade',(x,.173,z),(x,.265,z),.084,seg=10)
            tube(path,'OldWhite',(x,.89,z),(x,1.033,z),.059,seg=10)
            tube(path,'Brass',(x,1.032,z),(x,1.07,z),.067,.056,seg=10)
        for y in (.48,.733,.985):
            tube(path,'Galvanized',(x,y,-1.207),(x,y,-21.22),.012,seg=6)
    for y in (.48,.733,.985):
        tube(path,'Galvanized',(-1.61,y,-21.22),(1.61,y,-21.22),.012,seg=6)
    colbox('EndCable',(0,.49,-21.22),(3.29,1.14,.17))
    # Rounded irregular granite riprap on the windward side. Face away from lane.
    for i in range(19):
        z=-8.05-i*.731
        x=-2.24-.478*(i%2)
        for dx in (0,.82):
            h=R.uniform(.41,.781);radius=R.uniform(.61,.851)
            p=(x-dx,-1.43-dx*.59,z+R.uniform(-.2,.2))
            u=(p[0]-.081,p[1]+h*.73,p[2]+.09);v=(p[0]+.21,p[1]+h,p[2]-.028)
            tube(edge,'WetStone',(p[0],p[1]-1.857,p[2]),u,radius*.737,radius,7,.1*i)
            tube(edge,R.choice(['SlateStone','StoneBlue','GraniteJoint']),u,v,radius,radius*.45,7,.1*i)
    # Daymark, white enamel band, upper louvres and an amber glass cap.
    a=1.008;c=-19.714
    tube(sign,'ChannelConcrete',(a,-.131,c),(a,.447,c),.465,.41,16)
    tube(sign,'Strawberry',(a,.440,c),(a,2.623,c),.29,.181,16)
    tube(sign,'FreshLime',(a,1.31,c),(a,1.91,c),.254,.224,16)
    tube(sign,'CedarDeep',(a,2.582,c),(a,2.677,c),.312,.308,16)
    tube(sign,'FenderAmber',(a,2.677,c),(a,2.989,c),.203,seg=16)
    tube(sign,'Strawberry',(a,2.985,c),(a,3.136,c),.297,.074,16)
    for i in range(6):
        xp=a+.209*cos(i*pi/3);zp=c+.209*sin(i*pi/3)
        tube(sign,'Gunmetal',(xp,2.651,zp),(xp,3.01,zp),.013,seg=6)
    colcyl('Daymark',a,c,-.081,3.13,.413)
    # Tied lifering and a small, fixed weather pennant.
    box(sign,'SeaTrim',(-1.04,.76,-6.58),(.083,1.51,.083))
    box(sign,'OldWhite',(-1.04,1.213,-6.563),(.818,.78,.049))
    lifering(sign,-1.04,1.22,-6.472,.287)
    colbox('RingRack',(-1.04,.801,-6.511),(.818,1.611,.288))

def export(place,make):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    kit.buckets.clear();kit.mats.clear()
    kit.PALETTE['CollisionProxy']='b19582'
    make()
    for key in kit.buckets:
        kit.build_mesh(key)
    unknown=set(kit.mats)-set(kit.PALETTE)
    assert not unknown,unknown
    bpy.context.scene.name=place
    bpy.context.scene['origin']='Metric local origin at dry grade; transforms in assets/village/places.json'
    bpy.context.scene['source']='Original geometry and paint. No downloaded art, fonts or proprietary meshes.'
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'source_blender'/'village'/(place+'.blend')))
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'assets'/'village'/(place+'.glb')),export_format='GLB',export_yup=True,export_animations=False)

if __name__=='__main__':
    export('C03_Seahouse',beach_house)
    export('C04_Breakwater',breakwater)

