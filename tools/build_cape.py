"""Author coastal works and hill shrine. Run after cape_grade.py with Blender."""
from pathlib import Path
import math,random,sys,json,bpy
import numpy as np
from math import sin,cos,atan2,pi,tau,hypot
sys.path.insert(0,str(Path(__file__).parent))
import build_landmarks as m
from build_landmarks import box as B,tube as T,beam as L,colbox as C,pts
from ground_sampler import GroundSampler
base=Path.cwd()
assets=base/'assets/village'
g=GroundSampler(base)
cfg=json.loads((assets/'terrain_contract.json').read_text())
cape=json.loads((assets/'cape.json').read_text())
rng=random.Random(910)
m.PALETTE.update(CopperRoof='658b75',Verdigris='4f705f',Seawall='777772',Wash='c4bdac',OldIron='434954',
 Ash='a29f96',Jade='568257',Incense='86533e',Cinnabar='aa4b31',Bronze='635441',Rope='c8ac76',
 ShrinePaper='f5edce',Pewter='adbec4',Graphite='414846',Ivory='e7e2ce',WetMoss='727768',DryAji='aaa693',SandWear='787d7b',Seal='807c72',BlueAsh='9c9b95')
def begin():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    m.buckets.clear();m.mats.clear()
def save(name):
    for k in m.buckets:m.build_mesh(k)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.ops.wm.save_as_mainfile(filepath=str(base/f'source_blender/cape/{name}.blend'))
    bpy.ops.export_scene.gltf(filepath=str(assets/f'{name}.glb'),export_format='GLB',export_animations=False)
def plank(tag,mat,a,b,h,w,solid=False):
    x,y,z=a;u,v,t=b
    mid=((x+u)*.5,(y+v)*.5,(z+t)*.5)
    size=(hypot(x-u,z-t)+.012,h,w)
    B(tag,mat,mid,size,atan2(t-z,u-x))
    if solid:C(tag+'Solid',mid,size,atan2(t-z,u-x))
def roof(tag,x,y,z,w,d,rise,mat):
    a=w/2;b=d/2;q=max(.08,a-b*.85)
    vs=[(x+i,y,z+j) for i,j in [(-a,-b),(-a,b),(a,b),(a,-b)]]+[(x-q,y+rise,z),(x+q,y+rise,z)]
    pts(tag,mat,vs,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)])
    B(tag,'Verdigris',(x,y-.073,z),(w,.15,d))
    for i,j in [(0,4),(1,4),(2,5),(3,5),(4,5)]:L(tag,mat,vs[i],vs[j],.105)
    for s in [-1,1]:
        for i in range(-10,11):
            t=i/11
            L(tag,mat,(x+t*a,y+.01,z+b*s),(x+t*q,y+rise+.012,z),.029)
def stone_lamp(x,y,z):
    for h,w,t in [(.14,.81,.28),(.34,.61,.13),(1.23,.52,.15),(1.36,.72,.11),(1.95,.73,.105)]:
        B('Toro','GraniteWarm',(x,y+h,z),(w,t,w))
    T('Toro','LocalGraniteAji',(x,y+.38,z),(x,y+1.19,z),.192,.139,8)
    B('Toro','ShrinePaper',(x,y+1.66,z),(.42,.5,.42))
    for i in [-.24,.24]:
        for j in [-.24,.24]:B('Toro','StoneShadow',(x+i,y+1.66,z+j),(.083,.49,.083))
    T('Toro','GraniteCool',(x,y+1.99,z),(x,y+2.33,z),.68,.11,4,phase=pi/4)
    T('Toro','GraniteEdge',(x,y+2.32,z),(x,y+2.53,z),.135,.018,10)
    C('Lamp',(x,y+.89,z),(.62,1.78,.62))
def shrine():
    # +Z faces the lighthouse, and the entrance is at (0,0,0).
    for s in [-1,1]:
        x=s*2.4
        for y,w,h in [(.13,1.08,.26),(.30,.9,.1)]:B('StoneBase','GraniteWarm',(x,y,0),(w,h,w))
        T('Torii','WalkStone',(x,.3,0),(x*.951,5.32,0),.365,.272,18)
        T('Torii','StoneShadow',(x,.27,0),(x,.6,0),.437,.392,18)
        T('Torii','GranitePale',(x*.951,5.04,0),(x*.951,5.33,0),.4,.465,18)
        C('GatePillar',(x,2.6,0),(.79,5.2,.79))
        for z in [-5.0,-7.6]:stone_lamp(2.7*s,0,z)
        for y,thick in [(5.43,.36),(5.68,.15)]:
            for i in range(10):
                def p(k):return (s*.373*k,y+.26*(k/10)**3,0)
                plank('Kasagi','GranitePale' if y<5.5 else 'StoneShadow',p(i),p(i+1),thick,.77)
    B('Nuki','GraniteWarm',(0,4.35,0),(6.76,.31,.31))
    B('Plaque','Bronze',(0,4.81,.18),(.79,1.23,.19))
    for x in [-.34,.34]:B('Plaque','Brass',(x,4.8,.29),(.038,1.19,.025))
    for i in range(28):
        def rope(j):
            a=j/14-1
            return (a*2.13,3.76+.4*a*a,.13)
        T('Shimenawa','Rope',rope(i),rope(i+1),.052+.048*sin(pi*i/28),seg=8)
        if i%5==4:
            x,y,z=rope(i)
            for j in range(4):
                B('Shide','Ivory',(x+.076*(j%2),y-.13-.105*j,z),(.122,.137,.02))
    for i in range(13):
        for j in range(3):
            B('StoneApproach',rng.choice(['StoneShadow','Seal','WetMoss']),((j-1)*.81,.025,-.15-.81*i),(.798,.048,.794))
    # Rise of each stone follows the continuous walking ramp.
    for step in range(28):
        z=1.1+step*.383
        y=g.new(-102+cape['axis'][0]*z,210+cape['axis'][1]*z)-34
        B("FrontStairs",rng.choice(["GraniteCool","GraniteWarm","WalkStone"]),(0,y-.012,z),(2.42,.252,.39))
    B('Haiden','GraniteWarm',(0,.235,-11.58),(10,.49,5.84))
    B('Haiden','WarmPlaster',(0,2.35,-12.15),(8.8,3.85,4.36))
    C('Haiden',(0,2.11,-11.58),(10,4.22,5.84))
    for x in [-4.25,-2.52,-.91,.91,2.52,4.25]:
        B('Pillars','Incense',(x,2.38,-9.24),(.28,4.1,.28))
        B('Cap','Cinnabar',(x,4.11,-9.24),(.71,.3,.53))
    for j in range(45):
        B('Lattice','CedarEnd',((j-22)*.186,1.91,-9.93),(.077,2.8,.09))
    for y in [.81,2.94,3.44,4.16]:B('Sill','CedarEnd',(0,y,-9.80),(9.24,.17,.19))
    roof('ShrineRoof',0,4.36,-11.66,11.88,8.46,2.62,'CopperRoof')
    B('Saisen','FloorOak',(0,.65,-8.41),(1.87,1.02,1.03))
    for j in range(9):B('Saisen','CedarEnd',(0,1.2,-8.88+j*.116),(1.91,.1,.051))
    C('Saisen',(0,.6,-8.4),(1.9,1.2,1.08))
    T('Bell','Brass',(0,3.38,-8.38),(0,3.83,-8.38),.24,.16,12)
    T('BellRope','Rope',(0,1.23,-8.23),(0,3.39,-8.38),.05,seg=7)
    for i in range(4):B('Step','WalkStone',(0,.04,-7.85+.36*i),(3,.076,.34))
    # Return the view platform to the world frame.
    dx,dz=cape['axis']
    for vv,_,_ in m.buckets.values():
        for j,(x,by,y) in enumerate(vv):
            vv[j]=(-102+dz*x-dx*by,-210+dx*x+dz*by,34+y)

def path_surface(key,w,stone):
    line=np.array(cfg['trails'][key])
    normals=np.gradient(line[:,::2],axis=0)[:,::-1]*[1,-1]
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    for i in range(len(line)-1):
        if key=='ShrineSteps' and line[i,1]>33.95 and i>len(line)-17:break
        mat=rng.choice(['WalkStone','GraniteWarm','GranitePale']) if stone else 'SandWear'
        for r in [-1,-.5,0,.5]:
            v=[]
            for k,u in [(i,r),(i,r+.5),(i+1,r+.5),(i+1,r)]:
                a,c=line[k,::2]+normals[k]*u*w
                v.append((a,g.new(a,c)+.043,c))
            pts(key,mat,v,[(0,3,2),(0,2,1)])

def coast_wall():
    seg=np.array(cape['cliff'])
    seg=seg[(seg[:,2]>190)&(seg[:,2]<239)]
    dirs=np.gradient(seg[:,::2],axis=0)
    normals=np.stack((dirs[:,1],np.zeros(len(dirs)),-dirs[:,0]),axis=1)
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    for i in range(len(seg)-1):
        a,b=seg[i],seg[i+1]
        along=b-a
        out=np.array([along[2],0,-along[0]])
        out/=np.linalg.norm(out)
        def point(p,u,v):
            t=np.clip((p-a)@along/(along@along),0,1)
            return tuple(p+u*(normals[i]*(1-t)+normals[i+1]*t)+[0,v,0])
        def sidewall(tag,mat,u,h,v,k):
            pts(tag,mat,[point(a,u,h),point(b,u,h),point(b,v,k),point(a,v,k)],[(0,2,1),(0,3,2)])
        opening=201.9<a[2]<210.2
        if not opening:
            sidewall('Revetment','Seawall',-1.75,-.54,-3.35,4.54)
            # The retaining face has depth: its cap returns to the bank
            # instead of ending in an open white strip above the turf.
            sidewall('WallBacking','WetMoss',-3.34,4.50,-6.2,4.11)
            sidewall('WallBacking','StoneShadow',-6.2,4.11,-6.2,-.44)
            for p in [a,b]:
                if p is a and i>0 and not (201.9<seg[i-1][2]<210.2):continue
                if p is b and i<len(seg)-2 and not (201.9<b[2]<210.2):continue
                face=[point(p,u,h) for u,h in [(-1.75,-.54),(-3.35,4.54),(-6.2,4.11),(-6.2,-.54)]]
                pts('Revetment','Seawall',face,[(0,1,2,3)])
            # Top ragstone courses dressed over the poured concrete.
            for row in range(2):
                for j in range(2):
                    t=(j+.01)/2
                    d=-3.07-row*.086
                    h=3.70+row*.335
                    plank('WallRubble',rng.choice(['StoneShadow','WetMoss','GraniteJoint','BlueAsh']),point(a+along*t,d,h),point(a+along*(t+.486),d,h),.327,.165)
            plank('DrainCover','StoneShadow',point(a,-1.59,.069),point(b,-1.59,.069),.042,.41)
            plank('RoadStripe','GranitePale',point(a,-1.31,.067),point(b,-1.31,.067),.023,.056)
        sidewall('SeawallFace','StoneShadow',1.93,-5.28,1.93,.045)
        for u,y,h,w,mat in [(-1.63,.026,.069,.52,'GraniteCool'),(-1.84,.09,.21,.14,'Ash'),(1.61,0,.16,.63,'WalkStone'),(-3.39,4.49,.24,.6,'GraniteEdge')]:
            if opening and u< -1.75:continue
            plank('Kerb',mat,point(a,u,y),point(b,u,y),h,w)
        for y in [.57,.78]:
            plank('Armco','Pewter',point(a,1.61,y),point(b,1.61,y),.205,.095)
        for y in [.48,.68,.86]:
            plank('RolledRail','FreshLime',point(a,1.59,y),point(b,1.59,y),.033,.108)
        for u in [-2.02,1.78]:
            if opening and u<0:continue
            start,end=point(a,u,.46),point(b,u,.46)
            C('EdgeBarrier',tuple((np.array(start)+end)*.5),(math.dist(start,end)+.14,1,.13),atan2(end[2]-start[2],end[0]-start[0]))
        if i%3==0:
            T('GuardPost','Galvanized',point(a,1.7,-.24),point(a,1.7,.82),.076,seg=9)
            if not opening:T('NetPost','Gunmetal',point(a,-3.42,4.3),point(a,-3.42,6.1),.046,seg=6)
        if i%7==2:
            for j in range(7):
                t=a+along*(.1+j*.092)
                L('Grate','OldIron',point(t,-1.79,.071),point(t,-1.45,.071),.034)
        if opening:continue
        for j in range(9):
            L('MeshFence','SteelShade',point(a,-3.43,4.7+j*.16),point(b,-3.43,4.7+j*.16),.013)
        for j in range(3):
            t=a+.333*j*along
            L('MeshFence','SteelShade',point(t,-3.43,4.56),point(t,-3.43,6),.013)
    # Shield the seaward curve above the sandy strand.
    path=np.array(cfg['lighthouse_spur_xyz'])
    near=path[(path[:,2]>=298)&(path[:,2]<315)]
    tangent=np.gradient(near[:,::2],axis=0)
    outward=np.stack((tangent[:,1],np.zeros(len(tangent)),-tangent[:,0]),axis=1)
    outward/=np.linalg.norm(outward,axis=1)[:,None]
    rim=near+outward*1.55
    def pitched(tag,mat,a,b,h,w,solid=False):
        # sloped curb, with every cross-section shared at the joint
        v=[]
        for pt,u in [(a,outward[i]),(b,outward[i+1])]:
            for d,t in [(-w,-h),(w,-h),(w,h),(-w,h)]:
                v.append(pt+d*.5*u+[0,.5*t,0])
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        pts(tag,mat,v,faces)
        if solid:pts(tag+'-colonly','CollisionProxy',v,faces)
    for i,(a,b) in enumerate(zip(rim,rim[1:])):
        center_z=near[i,2]
        if 305.4<center_z<308.9:continue
        if center_z<305.4:
            if i%3==0:T('RailPosts','Galvanized',a-[0,.31,0],a+[0,.85,0],.075)
            for h in [.58,.76]:
                pitched('UpperRail','Pewter',a+[0,h,0],b+[0,h,0],.20,.106)
            for h in [.48,.67,.86]:
                pitched('RolledEdge','FreshLime',a+[0,h,0],b+[0,h,0],.034,.14)
            C('EdgeBarrier',tuple((a+b)*.5+[0,.41,0]),(math.dist(a,b)+.1,1,.13),atan2(b[2]-a[2],b[0]-a[0]))
        else:
            pitched('WhiteReturn','GranitePale',a,b,.68,.32,True)
        pitched('SeaRetainer','GraniteJoint',a-[0,1.55,0],b-[0,1.55,0],3.24,.25,True)
    # Last pole stands on the keeper's side of the ramp, clear of rail.
    a=np.array([-59.94,4.5,317.7])
    T('Telephone','StoneShadow',a-[0,.54,0],a+[0,6.1,0],.094,.071)
    L('Crossarm','SteelShade',a+[-.7,5.81,0],a+[.7,5.81,0],.083)
    m.colcyl('Telephone',a[0],a[2],4.3,10.6,.088)
    for off in [-.55,.55]:
        T('Cap','GranitePale',a+[off,5.82,0],a+[off,6.,0],.046,.034,8)
        T('Drop','OldIron',a+[off,6.,0],(-61.1,7.35,319.43),.018,seg=6)
    # Rough paving joins the end of the grey path to both doors, preserving
    # the original curved footpath and its colliders.
    for k in range(10):
        for j in range(3 if k<7 else 4):
            x=-63.08-k*.638
            z=316.52+j*.642+.2*k
            y=g.new(x,z)
            B('ApproachSlabs',rng.choice(['StoneShadow','Ash','DryAji']),(x,y+.01,z),(.637,.055,.632),-.037)
    for j in range(4):
        B('ApproachSlabs','StoneShadow',(-69.3,4.536,319.0+j*.45),(1.23,.046,.436))
    # Ramp reveal and its short white tip where the access reaches sand.
    foot=np.array(cfg['trails']['LanternBeach'])
    for i,(a,b) in enumerate(zip(foot[6:-5],foot[7:-4])):
        n=b-a
        side=np.array((n[2],0.,-n[0]))
        side/=np.linalg.norm(side)
        for side_sign in [-1,1]:
            offset=side*side_sign*.97
            x,z=(a+offset)[::2]
            px,pz=(b+offset)[::2]
            L('RampToe','DryAji',(x,g.new(x,z)+.08,z),(px,g.new(px,pz)+.08,pz),.112)
    # Seaward stone apron and low rubble boundary of the keeper's lawn.
    for a,b in [((-58,4.5,317),(-58,4.5,329)),((-58,4.5,329),(-73,4.5,329))]:
        v=np.subtract(b,a);n=round(np.linalg.norm(v))
        for j in range(n):
            for row in range(6):
                low=np.array(a)+[0,.5-row*.44,0]+v*((j+.025)/n)
                plank('AjiCorner',rng.choice(['GraniteJoint','StoneShadow','LocalGraniteAji']),low,low+v*.96/n,.42,.47)
        plank('AjiCoping','GraniteEdge',np.array(a)+[0,.78,0],np.array(b)+[0,.78,0],.145,.58)
        plank('Foundation','GraniteJoint',np.array(a)-[0,1,0],np.array(b)-[0,1,0],3.35,.36,True)
def seaside_gardens():
    """Wind-swept evergreen at the bend and the keeper's trimmed courtyard.
    These silhouettes are drawn as connected branches, a shadow core and
    small folded leaf clusters. They never obstruct the usable path."""
    m.PALETTE.update(BayDeep='2e562f',BayMid='49713c',BayFresh='688b37',
        BayGold='83954d',BayOlive='708740',BayPine='315b47',Sunlit='93ab54')
    rand=random.Random(8302)
    def puff(c,r):
        # Three uneven rings, diffuse green highlights on the upward facets.
        rings=[]; phase=rand.random()
        for row,(y,h) in enumerate([(-.56,.54),(-.18,1.),(.32,.81)]):
            for k in range(9):
                theta=k*tau/9+phase+row*.23
                a=r*rand.uniform(.83,1.14)
                rings.append(c+[a*h*cos(theta),a*(y+rand.uniform(-.09,.09)),a*h*sin(theta)])
        for row in range(2):
            for k in range(9):
                a=k+9*row;b=(k+1)%9+9*row
                shade=rand.choice(['BayDeep','BayPine'] if row==0 else ['BayMid','BayFresh','BayMid'])
                pts('BayThicket',shade,[rings[j] for j in [a,a+9,b+9,b]],[(0,1,2),(0,2,3)])
        for k in range(9):
            a=18+k;b=18+(k+1)%9
            pts('BayThicket','BayFresh',[rings[a],c+[0,r*.63,0],rings[b]],[(0,1,2)])
            pts('BayThicket','BayDeep',[rings[k],rings[(k+1)%9],c-[0,r*.68,0]],[(0,1,2)])
        # Arc-shaped tips break up the hard silhouette, two-sided for the
        # player looking into the canopy from the shaded lower path.
        for _ in range(63):
            theta=rand.random()*tau;phi=rand.uniform(-.79,1.2)
            n=np.array([cos(theta),0,sin(theta)])
            tangent=np.array([sin(theta),0,-cos(theta)])
            base=c+r*(n*(.79*cos(phi))+[0,.59*sin(phi),0])
            tone=rand.choice(['BayMid','BayDeep','BayFresh'] if phi<0 else ['BayFresh','BayOlive','BayGold','Sunlit'])
            for sign in (-1,1):
                l=rand.uniform(.18,.36)*r
                d=l*(n+tangent*sign*.42+[0,rand.uniform(-.63,.21),0])
                k=base+d*.5+[0,l*.17,0]
                v=[base,k-l*tangent*.25,k+[0,.06*l,0],k+l*tangent*.25,base+d]
                pts('BayLeaves',tone,v,[(0,1,2),(2,1,4),(0,2,3),(2,4,3),(0,3,4),(0,4,1)])
    def tree(x,z,y,crowns):
        root=np.array([x,g.new(x,z)-.20,z])
        fork=np.array([x+.27,y,z+.20])
        T('BayBark','Bark',root,fork,.17,.091,9)
        m.colcyl('BayTrunks',x,z,root[1],y,.16)
        for a,b,c,r in crowns:
            end=np.array((a,b,c))
            mid=(end+fork)*.5+[rand.uniform(-.2,.21),.18,rand.uniform(-.16,.22)]
            T('BayBark','Bark',fork,mid,.087,.049,7)
            T('BayBark','Bark',mid,end,.051,.016,6)
            puff(end,r)
    tree(-58.52,306.26,5.39,[
        (-57.2,7.89,307.4,1.43),(-56.1,8.34,308.03,1.31),(-58.3,6.82,307.84,1.66),
        (-59,8.51,306.33,1.66),(-60.2,6.96,306.11,1.58),(-59.39,6.36,305.46,1.25),
        (-57.15,6.27,305.4,1.22),(-56.27,6.69,305.2,.92),(-58.31,9.17,305.54,1.42),
        (-60.3,6.45,308.5,1.24),(-58.33,5.59,306.43,1.1)])
    tree(-59.40,326.61,6.63,[
        (-59.6,7.57,327.54,1.41),(-59.9,8.95,326.4,1.45),(-58.4,9.34,327.3,1.07),
        (-59.2,8.27,325,1.32),(-58.1,7.47,326.3,1.4),(-60.3,7.93,326.4,1.06)])
    tree(-59.21,319.94,6.38,[
        (-59.72,8.16,320.1,1.21),(-60,7.3,319.1,1.15),(-58.42,7.78,320.5,1.31),
        (-59.4,8.7,319.6,.92),(-58.7,7.1,318.8,.98)])
    for a,c,h,r in [(-55.76,304.9,.91,.84),(-55.6,305.4,1.29,.89),(-56.1,306.2,1.68,1.18),
        (-56,306.64,1.27,.86),(-56.19,307.45,1.42,1.1),(-57.15,305,1.65,1.4),
        (-57.88,306.66,2.4,1.2),(-56.8,306.07,2.3,.91),(-56.46,304.79,2.38,1.01),
        (-57.65,308.49,1.6,1.16),(-59.07,309.19,.86,.74)]:
        puff(np.array([a,g.new(a,c)+h,c]),r)
    # Windswept sedges interleave the road's edge with the green bank.
    path=np.array(cfg['lighthouse_spur_xyz'])
    loop=path[(path[:,2]>298)&(path[:,2]<316)]
    for i,(a,b) in enumerate(zip(loop,loop[1:])):
        d=(b-a)[::2];d/=np.linalg.norm(d)
        for j in range(5):
            x,z=(a+(b-a)*rand.random())[::2]+np.array([-d[1],d[0]])*rand.uniform(1.87,2.88)
            foot=np.array([x,g.new(x,z)-.026,z])
            for k in range(6):
                phi=rand.random()*tau
                dx,dz=cos(phi),sin(phi)
                h=rand.uniform(.14,.42);w=rand.uniform(.013,.04)
                edge=np.array([dz*w,0,-dx*w])
                tip=foot+[dx*h*.86,h*.86,dz*h*.86]
                elbow=foot+[dx*h*.33,h*.77,dz*h*.33]
                verts=[foot-edge,foot+edge,elbow+edge*.8,elbow-edge*.8,tip]
                pts('Sedge',rand.choice(['BayFresh','BayOlive','BayGold']),verts,[(0,1,2,3),(2,4,3),(3,2,1,0),(3,4,2)])

begin()
shrine()
seaside_gardens()
path_surface('ShrineSteps',1.04,True)
path_surface('LanternBeach',.95,False)
path_surface('ShrineDescent',1.13,True)
coast_wall()
save('CapeWorks')
begin()
# Keep the tower's masonry warmer and quieter than the shoreline blocks.
for name,value in dict(GraniteJoint='979692',GraniteCool='a9aaa6',GraniteWarm='b3afa3',GranitePale='b3b2a8',LocalGraniteAji='a4a49c').items():
    m.PALETTE[name]=value
m.tower()
# The gallery stands below a short masonry drum, not level with the lamp.
del m.buckets['LanternPlinth']
for tag in ['OctantGlazing','LanternMullions','DomeSeam','DomedLanternRoof','DomeFinial']:
    verts=m.buckets[tag][0]
    for i,(x,y,z) in enumerate(verts):verts[i]=(x,y,z+1.02)
T('LanternDrum','GraniteJoint',(3.32,10.94,-1.53),(3.32,12.06,-1.53),1.28,1.22,32)
for row in range(4):
    h=10.97+row*.258
    T('LanternDrum','GraniteWarm' if row%2 else 'GranitePale',(3.32,h,-1.53),(3.32,h+.23,-1.53),1.294-.012*row,1.283-.012*row,32)
T('LanternCornice','FreshLime',(3.32,12.19,-1.53),(3.32,12.34,-1.53),1.31,1.41,32)
T('LanternCornice','GranitePale',(3.32,12.34,-1.53),(3.32,12.41,-1.53),1.41,1.38,32)
for tag in list(m.buckets):
    if tag.startswith('KeeperAnnexSlateRoof') or 'Flue' in tag:del m.buckets[tag]
roof('CopperCap',-2.05,3.04,-.49,7.52,5.92,1.06,'CopperRoof')
for s in [-1,1]:
    x=3.32
    T('WindVane','Bronze',(x,13.82,-1.53),(x,15.12,-1.53),.039)
    L('WindVane','Bronze',(x,14.68,-1.53),(x+s*.97,14.68,-1.53),.053)
    if s==1:B('Tail','Brass',(x+.81,14.78,-1.53),(.39,.32,.04))
    else:T('Arrow','Brass',(x-.81,14.68,-1.53),(x-1.14,14.68,-1.53),.143,.008,8)
# Present the vane diagonally to the coast, visible in profile from the ridge.
for tag in ['Tail','Arrow','WindVane']:
    verts=m.buckets[tag][0]
    for i,(x,y,z) in enumerate(verts):
        a,b=x-3.32,y-1.53
        verts[i]=(3.32+a*cos(1.13)-b*sin(1.13),1.53+a*sin(1.13)+b*cos(1.13),z+1.02)
save('CapeLight')
