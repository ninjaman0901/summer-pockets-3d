"""Gate road patches, Godot XYZ world metres. Build using unmodified
ShopReference-Preview as argv[1], out overlay argv[2]. NumPy required.
The assigned hinge between the lower lane and the school is original
design, not a claim that a continuous ascent was shown in any reference.
"""
import sys,os,json,math
from pathlib import Path
from math import cos,sin,pi,hypot
import numpy as np
B=Path(sys.argv[1]).resolve()
A=B/'assets/village'
D=Path(sys.argv[2]).resolve()
(D/"scripts").mkdir(parents=True,exist_ok=True)
O=D/'assets/village'; O.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(B/'tools')); os.chdir(B)
from ground_sampler import GLB,XS,ZS,grid,sample_field
from lane_ground import project,smooth,mix,sample as lane_sample
from build_lane_grade import Meshes,grid_faces,profile
from build_shop_route import field
from lane_profile import EAST
from shop_profile import LOWER
import build_lane_upper as art
import build_lane_hamlet as ham
from build_lane_upper import tube,box,beam,face,lerp,shade
art.ORIGIN=np.zeros(3);art.ROT=np.eye(3)
R=np.random.default_rng(38111)
geo=json.loads((A/'terrain_contract.json').read_text())
ring=np.array(geo['ring_centerline_xyz']); cape=np.array(geo['trails']['CapeRoad'])[::-1]
def near(line,x,z):return np.argmin((line[:,0]-x)**2+(line[:,2]-z)**2)
def rounded(knots):
    p=np.asarray(knots)
    for _ in range(2):
        q=np.stack((.76*p[:-1]+.24*p[1:],.24*p[:-1]+.76*p[1:]),axis=1)
        p=np.vstack((p[0],q.reshape(-1,3),p[-1]))
    return p
joining=np.array(EAST[-5:]); mid=joining[0]*.18+joining[1]*.82
print('join',mid)
SIDE=rounded([(-467.65,3.246,-290.13),(-466.76,3.246,-289.25),(-464.94,3.34,-288.86),(-461.70,3.74,-288.90),(-452.08,5.43,-288.86),(-444.7,6.92,-287.27),(-439.1,8.32,-284.31),(-434.9,9.67,-279.64),(-433.22,10.23,-274.1),(-433.38,9.11,-268.84),(-433.95,7.95,-264.05),mid])
at=near(ring,-318.8,-206.0)
CLIMB=rounded([ring[at],(-317.2,4.38,-202.29),(-315.17,4.64,-199.56),(-310.6,5.54,-198.46),(-303.78,6.88,-199.48),(-292.8,8.74,-201.62),(-281.7,10.42,-202.12),(-273.2,11.68,-200.93),(-268.53,12.42,-198.07),(-268.34,13.1,-194.4),(-271.57,13.86,-191.25),(-279,15.09,-189.98),(-294.48,17.46,-190.45),(-307.19,19.44,-188.74),(-315.,20.48,-186.69),(-318.5,21.12,-183.55),(-317.9,21.83,-180.74),(-313.3,22.40,-179.31),(-303.7,23.94,-179.51),(-293.5,25.36,-180.31),(-288.43,26.05,-179.71),(-286.2,26.40,-177.33),(-286.2,26.40,-174.6)])
full=np.vstack([np.array(LOWER)[14:-1],SIDE,joining[1:],cape[near(cape,-424.76,-241.36)+1:-1],ring[near(ring,-335,-196):at],CLIMB,(-286.2,26.4,-171.9)])
full=full[np.r_[True,np.linalg.norm(np.diff(full[:,::2],axis=0),axis=1)>.025]]
s,p,n=profile(full,1.32)
print('length',s[-1],'steepest',max(np.abs(np.diff(p[:,1])/np.diff(s))),'end',p[-1])
print('connect',SIDE[-1],joining[1])
routes={'route':p.round(4).tolist(),'climb':CLIMB.round(4).tolist(),'branch':SIDE.round(4).tolist(),'summit':[ -286.2,26.4,-171.9],'gate_look':[[-286.2,26.4,-174.65],[-288.,15.,-248.],33.0],'interpretation':'Route, stops, elevations and school site are authored interpolation; reference frames are not survey data.'}
(O/'school_grade.json').write_text(json.dumps(routes,indent=1))
legacy=GLB(A/'ground.glb')
base=grid(legacy.read('IslandGround-col'))
def old(x,z):return np.nan_to_num(sample_field(base,XS,ZS,x,z),nan=-4.)
# Each grade is an included submesh; only original terrain vertices in its
# interior are tucked below the patch. Existing road paint/colliders not edited.
m=Meshes()
def tile(name,xs,zs,fn):
    x,z=np.meshgrid(xs,zs,indexing='ij')
    y,t=fn(x,z)
    slope=np.hypot(*np.gradient(y,xs,zs))
    stone=np.minimum(.88,smooth(.54,1.40,slope))
    col=mix(np.array([.182,.312,.098]),np.array([.329,.313,.282]),stone[:,:,None])
    col*=(1+.11*np.sin(.351*x)*np.cos(.609*z)+.07*np.sin(.48*x+.21*z))[:,:,None]
    f=grid_faces(x.shape)
    valid=(t.ravel()[f].max(axis=1)>.00001)
    m.add(name+'-col',np.stack([x,y-.053*(1-smooth(0,.7,t)),z],axis=2),f[valid],col)
    return (y,xs,zs)
def bank(x,z):
    d,yy=project(x,z,SIDE)
    before=field(x,z)[0]
    # Cross the lower saddle and meet the E ridge only after its hairpin.
    dr,yr=project(x,z,EAST)
    t=(1.-smooth(2.04,7.45,d))*smooth(.76,2.41,dr)
    h=mix(before,yy-.072,t)
    return h,t
side_tile=tile('SchoolLaneCut',np.arange(-476,-419,.32),np.arange(-298,-250,.32),bank)
def cut(g,name,fn,region):
    v=g.read(name)
    a=(v[:,0]>=region[0])&(v[:,0]<=region[1])&(v[:,2]>=region[2])&(v[:,2]<=region[3])
    x,z=v[a][:,::2].T
    h,t=fn(x,z)
    low=np.minimum(v[a,1], h-.72*t)
    delta=np.where(t>.005,low,v[a,1])
    print(name,'undercut',np.sum(delta<v[a,1]),'max',max(v[a,1]-delta))
    v[a,1]=delta
for file,mesh in [('ShopGround','ShopBank-col'),('LaneGrade','LaneSoil-col'),('ground','IslandGround-col')]:
    g=legacy if file=='ground' else GLB(A/(file+'.glb'))
    cut(g,mesh,bank,(-476,-419,-298,-250))
    if file!='ground':g.save(O/(file+'.glb'))
ringfront=ring[(ring[:,0]>-355)&(ring[:,0]<-221)&(ring[:,2]<-173)]
def campus(x,z):
    floor=old(x,z)
    rd,rh=project(x,z,ringfront)
    edge=np.interp(x,ringfront[:,0],ringfront[:,2])
    # Preserve the existing ring and old coastal approach, including pavements.
    mask=smooth(-346.,-334.,x)*smooth(-235.,-248.,x)*smooth(-104.,-122.,z)*smooth(4.7,8.7,z-edge)
    u=x+297; v=z+146
    chord=np.clip((z-edge-4.5)/np.maximum(-174.-edge-4.5,8.),0.,1.)
    main=4.17+22.21*chord+(.9*np.sin(.24*x-.31*z)+.6*np.sin(.41*z+.13*x))*np.sin(chord*pi)
    shoulder=26.4+.48*np.cos(x*.48)+.59*np.sin(.16*x+.54*z)+.17*np.sin(.9*x+.59*z)
    goal=mix(main,shoulder,smooth(-178.,-164.,z))
    # The shallow flattened bench is bordered by irregular native shoulders.
    ledge=np.maximum.reduce([-333.48-x,x+252.42,z+123.38,-173.50-z])
    goal=mix(goal,26.34,1.-smooth(.0,3.7,ledge))
    # Pool apron is a distinct four-metre retaining wall. Drop hidden soil
    # just inside its face; no terrain sticking out between its concrete blocks.
    pocket=smooth(-283.42,-282.97,x)*smooth(-246.,-252.4,x)
    cutline=smooth(-174.52,-174.19,z)
    step=mix(22.25,26.34,cutline)
    goal=mix(goal,step,pocket*smooth(-184.42,-177.35,z)*smooth(-142.,-151.5,z))
    gate=np.maximum(np.abs(x+286.2)-3.05,-176.4-z)
    goal=mix(goal,26.34,smooth(.41,.0,gate)*smooth(-167.0,-170.,z))
    d,hy=project(x,z,CLIMB)
    # Separate flat walking strip from outer bank shoulder. Mask tip at ring.
    t=(1.-smooth(2.08,4.17,d))*smooth(3.65,5.5,rd)
    return mix(mix(floor,goal,mask),hy-.067,t),np.maximum(mask,t)
school=tile('SchoolBank',np.unique(np.r_[np.arange(-347,-233,.5),-283.42,-282.97]),np.unique(np.r_[np.arange(-222,-103,.5),-174.19,-174.52]),campus)
cut(legacy,'IslandGround-col',campus,(-347,-233,-222,-103));legacy.save(O/'ground.glb')
def paving(name,path,half,join):
    st,pos,side=profile(path,.28)
    bands=np.linspace(-half,half,11)
    x,z=(pos[:,None,::2]+side[:,None,:]*bands[None,:,None]).transpose(2,0,1)
    y=pos[:,1,None]-.018*(np.abs(bands[None,:])/half)**1.75
    if join:
        dr,height=project(x,z,EAST)
        y=mix(lane_sample(x,z)+.029,y,smooth(.0,3.2,dr))
        y-=.005*smooth(1.5,0.,st)[:,None]
    else:
        rd,rh=project(x,z,ringfront)
        y=mix(old(x,z)+.025,y,smooth(3.55,5.7,rd))
    v=np.stack((x,y,z),axis=2)
    f=grid_faces(x.shape)
    tri=v.reshape(-1,3)[f]
    cp=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1]
    f[cp<0]=f[cp<0][:,::-1]
    uv=np.stack(np.broadcast_arrays(st[:,None],bands[None,:]/half),2)
    c=np.ones_like(v)*np.array([.365,.354,.332])
    m.add(name+'-col',v,f,c,uv)
    print(name,'max step',np.max(abs(np.diff(y[:,5]))),'folds',np.sum(cp<0))
paving('SchoolShortcut',SIDE,1.39,True)
paving('SchoolClimb',CLIMB,1.58,False)
# A single connected spur below the school. It only ADDS on high dry ground
# beyond the existing fishing walk; coast, original road and native terrain
# triangles are not edited by this secondary cap.
def terrace(x,z):
    grade=old(x,z)
    zv=[-287.,-277.,-267.,-257.,-247.,-237.,-227.,-214.]
    west=np.interp(z,zv,[-247.4,-250.4,-251.1,-249.2,-246.,-241.3,-238.9,-235.6])
    east=np.interp(z,zv,[-224.5,-224.55,-224.64,-219.,-213.,-209.2,-204.,-206.])
    curb_w=smooth(west,west+4.62,x)
    curb_e=smooth(east,east-3.12,x)
    fade=smooth(-287.,-276.6,z)*smooth(-215.0,-228.24,z)
    t=fade*curb_w*curb_e*smooth(1.72,3.,grade)
    plateau=np.interp(z,[-287.,-277.,-269.,-266.,-259.,-256.,-248.,-246.,-239.,-235.,-228.,-215.],
                          [9.,12.95,13.27,13.8,13.28,11.64,11.10,9.24,8.81,7.42,6.49,5.26])
    pitch=.16*np.sin(z*.276+x*.131)+.72*np.sin(.18*(x+237.))
    # The alley stays broad and continuous while the east/west rows stagger.
    return mix(grade,np.maximum(grade+.016,plateau+pitch),t),t
east_tile=tile('SchoolEastBank',np.arange(-252.,-202.,.43),np.arange(-288.,-213.,.43),terrace)
m.save(O/'SchoolBanks.glb')
# Houses are sampled from the real lower village, not added on the school pad.
def sample(x,z):
    y,xs,zs=east_tile if x>=-251.9 and z<=-215. else school
    f=sample_field(y,xs,zs,x,z)
    if np.isfinite(f):return float(f)
    return float(old(x,z))
ham.sample=sample
homes=[
 (-315.9,-224.6,6.3,4.73,-11,1,.0,3),(-306.05,-224.57,5.86,5.14,82,2,.0,0),
 (-294.45,-224.55,5.23,4.24,-7,1,.31,6),(-279.18,-225.65,6.42,4.43,2,2,.0,4),
 (-269.62,-225.82,5.46,4.25,-11,1,.0,2),
 (-315.81,-236.02,5.27,3.47,90,2,.0,6),(-305.28,-235.71,6.35,4.69,-4,2,.37,1),
 (-293.19,-235.22,4.31,5.26,84,1,.0,4),(-284.94,-234.65,5.42,4.96,-6,1,.0,0),
 (-274.38,-235.81,5.13,4.73,88,2,0,0),
 (-313.4,-245.71,4.76,4.21,-12,1,.0,6),(-300.27,-246.58,6.07,4.64,9,2,.46,3),
 (-290.12,-245.44,5.74,4.74,-11,1,.0,4),(-279.77,-244.64,5.48,4.23,87,1,.0,1),
 (-268.76,-247.64,5.64,4.41,-4,2,.23,0),(-322.2,-253.33,5.54,4.21,74,1,0,1),
 (-310.5,-256.18,5.77,4.19,10,1,.0,0),(-301.22,-258.69,5.19,4.15,-9,2,0,5),
 (-290.8,-255.3,5.14,4.83,83,1,.19,3),(-283.1,-257.97,5.46,4.11,5,1,.0,4),
 (-273.1,-257.1,5.0,4.1,-14,2,.36,6)]
# An east-facing group below the dormer view. Do not put buildings
# on the fishing track: maintain an open windbreak on both its margins.
homes += [
 (-226.41,-231.92,5.96,4.29,-8,1,.21,1),(-216.97,-232.31,5.51,4.7,-12,2,.0,3),
 (-231.58,-242.39,6.1,4.81,7,2,.0,2),(-219.24,-242.25,6.13,4.72,85,2,.31,6),
 (-241.06,-251.47,5.61,4.62,6,2,.0,4),(-231.62,-252.84,5.54,4.53,-4,1,.17,0),(-224.11,-252.46,5.02,4.78,75,2,.25,3),
 (-241.92,-262.57,6.06,4.88,8,2,.26,5),(-231.33,-262.6,6.45,5.12,-11,2,.0,1),
 (-241.02,-273.44,5.7,4.62,4,2,.0,2),(-231.18,-272.39,5.47,4.35,-9,2,.28,4)]
for home in homes:ham.cottage(*home)
for a,b,w in [((-236.39,-219.55),(-236.81,-268.25),2.17),((-236.51,-237.25),(-214.76,-236.98),1.55),((-241.71,-247.52),(-216.49,-247.22),1.48),((-245.,-257.32),(-222.13,-257.89),1.19),((-245.36,-267.79),(-227.72,-268.42),1.46)]:
    ham.path(a,b,w,.071)
for obj,factor in [('HamRidges',(.325,.364,.449)),('HamHomes',(.74,.74,.79)),('HamStones',(.68,.68,.72))]:
    art.groups[obj][2]=[(r*factor[0],g*factor[1],b*factor[2]) for r,g,b in art.groups[obj][2]]
for corner in ham.lots:
    for peer in ham.lots:
        if corner is peer:continue
        if abs(peer[0]-corner[0])<peer[2]+corner[2] and abs(peer[1]-corner[1])<peer[3]+corner[3]:print('check footprints',corner,peer)
# A spine, two courts and a back alley within the roof village.
for a,b,w in [((-287.25,-216.),(-287.37,-229.9),2.2),((-287.37,-229.9),(-289.1,-240),1.26),((-319.4,-230.15),(-265.2,-230.07),1.91),((-320.4,-240.53),(-267.82,-240.58),1.55),((-296.1,-240.53),(-295.37,-260.),1.48),((-320.28,-250.97),(-266.51,-251.96),1.32)]:
    ham.path(a,b,w,.077)
# Three receding concrete utility poles, along the outer school descent.
def pole(x,z,base,h,r=.124,bands=False):
    g='SchoolSteel';c='c2beba'
    tube(g,c,(x,base-.53,z),(x,base+h,z),r,10,r*.72)
    tube('HillsideLimits-colonly','727d79',(x,base-.5,z),(x,base+2.6,z),r,8,r*.92)
    if bands:
        base+=3.64
        h-=3.64
        tube(g,'403e3d',(x,base+.1,z),(x,base+1.32,z),r+.012,12,r+.011)
        for k in range(6):
            a=k*pi/3
            dx,dz=(r+.012)*cos(a),(r+.012)*sin(a)
            beam(g,'e5b643',(x+dx,base+.16,z+dz),(x+dx,base+1.27,z+dz),.056,.036)
    for dy in ((.31,) if bands else (.31,1.71)):
        spread=.74 if dy<.5 else .43
        box(g,'a7a5a5',(x,base+h-dy,z),(spread*2,.066,.053))
        for dx in (-.91*spread,.91*spread):
            tube(g,'eeeeeb',(x+dx,base+h-dy,z),(x+dx,base+h-dy+.165,z),.034,7,.037)
    return np.array([x,base+h-.14,z])
poles=[pole(-287.94,-184.56,sample(-287.94,-184.56),10.97,.117,True),
       pole(-284.62,-187.483,sample(-284.62,-187.483),11.8,.089),
       pole(-286.69,-195.63,sample(-286.69,-195.63),10.76),
       pole(-290.41,-219.72,sample(-290.41,-219.72),7.38),
       pole(-289.61,-228.46,sample(-289.61,-228.46),6.88)]
for a,b in zip(poles[1:],poles[2:]):
    for dx in [-.647,.647]:
        q=np.linspace(a,b,12);q[:,0]+=dx;q[:,1]-=.39*np.sin(np.linspace(0,pi,12))
        for p0,p1 in zip(q,q[1:]):beam('SchoolSteel','6b6870',tuple(p0),tuple(p1),.013)
# Cast diagonals and angle steel with an open diamond mesh on the upper lip.
# Short, independent return of the platform. No gate turned into a climbing trigger.
def gate_wall():
    # Small textured pool-side return at the old lookout. The long upper
    # wing was removed so the new canted swimming pool wall reads behind it.
    g='SchoolBlock';f='SchoolSteel';l=4.65;x0=-283.355;z0=-175.26
    def pt(s,h=0.,t=0.):return (x0+.135*h-t,26.73-.119*s+h,z0-s)
    for j in range(9):
        a=j*l/9.;b=(j+1)*l/9.
        face(g,'aca29a',[pt(a,-4.74),pt(a,0.),pt(b,0.),pt(b,-4.74)])
        face(g,'dbd1c4',[pt(a),pt(a,0.,-.36),pt(b,0.,-.36),pt(b)])
        face('HillsideLimits-colonly','888888',[pt(a,-4.74),pt(a,1.77),pt(b,1.77),pt(b,-4.74)])
    for i in range(15):
        for j in range(17):
            if (i+j)%2:continue
            a=.29*(i+1);b=-.258*(j+1)-.04
            uv=[(a-.285,b),(a,b-.251),(a+.285,b),(a,b+.251)]
            for k,ink in enumerate(('b5a99a','bbaf9d','e1d3bf','d6c8b5')):
                u,v=uv[k];p,q=uv[(k+1)%4]
                v0=pt(u,v,.053);v1=pt(p,q,.053)
                v2=pt(.835*p+.165*a,.835*q+.165*b,.007)
                v3=pt(.835*u+.165*a,.835*v+.165*b,.007)
                face(g,ink,[v0,v1,v2,v3]);face(g,'c8b9a5',[v3,v2,pt(a,b,.007)])
    def fp(a,h):return(x0+.095,26.73-.119*a+h,z0-a)
    for a in np.linspace(0,l,4):beam(f,'cfcdc7',fp(a,.014),fp(a,1.96),.065,.068)
    for h in (.142,1.91):beam(f,'d1cdc0',fp(-.03,h),fp(l+.03,h),.052,.069)
    for side in [1.,-1.]:
        for i in range(-17,38):
            a=.13*i;lo=max(0.,a);hi=min(l,a+1.768)
            if hi<lo+.002:continue
            def p(t):return fp(t,.142+(t-a if side>0 else 1.768-(t-a)))
            beam(f,'a3a49e',p(lo),p(hi),.0075)

gate_wall()
# Paired gutters on windy stretches; open at junctions and safe crossing points.
for path,width in [(SIDE,1.39),(CLIMB,1.58)]:
    st,pts,norm=profile(path,.75)
    for j,(p0,p1) in enumerate(zip(pts,pts[1:])):
        if st[j]<4.1 or st[j]>st[-1]-3.8:continue
        for side in [-1,1]:
            def pose(i,w,dh):
                x,y,z=pts[i];a,b=norm[i]
                return (x+w*a*side,y+dh,z+w*b*side)
            beam('SchoolBlock','b3ac9e',pose(j,width-.065,-.023),pose(j+1,width-.065,-.023),.038,.119)
            if j%8==4:
                for k in range(5):
                    beam('SchoolSteel','595b54',lerp(pose(j,width-.116,.002),pose(j+1,width-.116,.002),.13+k*.105),lerp(pose(j,width-.01,.002),pose(j+1,width-.01,.002),.13+k*.105),.013)
            # White rail on the unbuilt shoulder at the two exposed bends.
            if (path is CLIMB and ((st[j]>43 and st[j]<68 and side==-1) or (st[j]>97 and st[j]<116 and side==-1))) or (path is SIDE and 16<st[j]<34 and side==-1):
                if j%3==0:beam('SchoolSteel','b6b7b9',pose(j,width+.053,-.47),pose(j,width+.053,.72),.096)
                for h in [.43,.65]:beam('SchoolSteel','dddbd5',pose(j,width+.03,h),pose(j+1,width+.03,h),.057,.087)
                if j%3==0:box('SchoolSteel','b38c52',pose(j,width+.03,.739),(.1,.059,.094))
# Root the trees in the patch, with just one draw-call batched canopy pass.
crowns=[]
def tree(x,y,z,h,shrub=False):
    # Low verge below the pool makes both the retaining wall and the
    # seaward dormer sightline legible. Full-height grove remains behind gym.
    if -281.<x<-248. and -192.<z<-174.:
        h=min(h,1.72+.47*math.cos(z*1.3+x))
        shrub=True
    if -252.<x<-241. and -197.<z<-149.:
        h=min(h,1.61+.68*math.cos(z*.94+x))
        shrub=True
    trunk=(x+R.uniform(-.12,.12),y+.61*h,z+R.uniform(-.12,.12))
    culled=(-55.5< -297.-x<44.5 and 20.5< -146.-z<53.5 and (-297.-x> -6.35 or (-9.3< -297.-x< -6.35 and 26.3< -146.-z<31.65) or -146.-z>37. or -297.-x< -43.8 or (-14.3< -297.-x< -10.2 and -146.-z>32.5)))

    if not shrub and not culled:tube('SchoolBark','685645',(x,y-.74,z),trunk,h*.035,7,h*.015)
    for i in range(5):
        a=2.4*i+x;r=.26*h if i<4 else 0
        tip=(trunk[0]+r*cos(a),y+h*(R.uniform(.57,.81) if i<4 else 1.),trunk[2]+r*sin(a))
        if not shrub and not culled:tube('SchoolBark','735744',lerp((x,y,z),trunk,.65),tip,h*.014,5,h*.004)
        crowns.append([*tip,h*R.uniform(.27,.40),h*R.uniform(.26,.39),h*R.uniform(.34,.47)])
    if shrub:crowns.append([x,y+.2*h,z,.73*h,.49*h,.72*h])
for x,z,h in [(-295.22,-184.40,8.98),(-297.53,-184.75,8.44),(-292.33,-193.83,5.96),(-282.77,-184.08,3.74),(-281.92,-185.55,4.2),(-277.4,-182.79,7.56),(-280.54,-196.6,6.1),(-287.89,-206.81,5.14)]:
    tree(x,sample(x,z),z,h)
for low in [False,True]:
    count=440 if not low else 84
    x,z=R.uniform(-342.,-241.,count),R.uniform(-262.,-112.,count)
    if low:x,z=R.uniform(-465.,-426.,count),R.uniform(-295.,-256.,count)
    dpath,_=project(x,z,SIDE if low else CLIMB);dr,_=project(x,z,EAST if low else ringfront)
    hgrid=side_tile if low else school
    y=sample_field(*hgrid,x,z)
    if not low:y=np.where(z<-221.,old(x,z),y)
    for a,b,c,d,e in zip(x,y,z,dpath,dr):
        if not np.isfinite(b) or b<.72 or e<5.45:continue
        if not low and -334.55<a<-251.50 and -176.7<c<-121.65: continue
        if low and (d>6.7 or a<-461.65): continue
        if not low and (a>-261 and c< -217.):continue
        if any(abs(a-hx)<w+.85 and abs(c-hz)<l+.85 for hx,hz,w,l,_ in ham.lots):continue
        shrub=R.random()<.40
        h=R.uniform(.74,1.72) if shrub else R.uniform(3.35,6.6)
        if d<2.05+.37*h:continue
        if not low and c< -221. and h>3.25:h*=.67
        if not low and c> -189. and abs(a+286.2)<5.5:continue
        if not low and -300<a<-271 and -211<c<-191:h*=.59
        if not low and (a<-334 or a>-251 or c>-122):h*=1.36
        tree(a,b,c,h,shrub)
# Groups sit in pockets off the shoulders; the foot of each crown is clear
# of the passing lane, while arching branches hide the line of the terrace.
for x,z,h in [(-281.39,-179.37,.71),(-281.88,-176.97,1.53)]:
    tree(x,26.42-.109*(-174.98-z),z,h,True)
for x,z,h in [(-291.15,-175.46,6.42),(-293.98,-175.53,7.53),(-298.31,-175.16,6.49),(-302.98,-175.23,7.34),(-307.85,-175.84,6.28),(-310.36,-175.28,8.29),(-314.92,-175.15,7.92),(-318.58,-175.1,7.81),
              (-320.46,-178.29,6.97),(-322.67,-183.6,8.89),(-316.27,-190.93,8.95),(-309.57,-193.92,8.52),(-302.33,-194.57,6.83),(-302.06,-184.57,9.82),(-308.98,-183.45,7.7),(-313.48,-183.,6.85),
              (-272.84,-179.32,7.45),(-269.43,-179.72,5.8),(-265.82,-177.78,6.1),(-262.61,-181.28,8.11),(-258.75,-179.43,7.23),(-253.54,-180.66,10.76),(-248.55,-177.9,7.65)]:
    tree(x,sample(x,z),z,h)
for p0,p1,num in [((-334.99,-120.68),(-249.14,-120.68),24),((-336.45,-118.07),(-246.66,-118.03),19),((-335.4,-122.06),(-335.1,-192.89),22),((-339.66,-175.),(-339.38,-129.6),12),((-250.1,-121.6),(-249.22,-192.88),19),((-247.51,-132.77),(-245.4,-167.83),9)]:
    for a in np.linspace(0,1,num):
        x,z=lerp(p0,p1,a)+R.uniform(-1.22,1.22,2)
        y=sample(x,z)
        tree(x,y,z,R.uniform(5.98,10.05)+(26.-y)*.21)
for x in np.linspace(-323.,-263.,23):
    z=R.uniform(-270.,-266.)
    h=sample(x,z)
    if h>.99:tree(x,h,z,R.uniform(2.35,4.84))
for x,z,h in [(-290.58,-185.07,7.82),(-290.35,-188.17,6.44),(-287.72,-184.39,4.18),(-286.56,-184.59,3.81),(-285.05,-185.76,4.03),(-293.42,-176.34,3.46),(-298.56,-176.06,2.84),(-302.72,-176.15,3.81),(-307.92,-176.17,3.29),(-312.4,-176.27,2.99)]:
    tree(x,sample(x,z),z,h,h<4.0)
for x,z,h in [(-234.91,-232.11,4.12),(-223.85,-244.07,3.23),(-226.34,-241.04,3.04),
 (-239.45,-239.53,4.21),(-234.81,-245.16,3.33),(-226.74,-260.6,4.06),(-227.10,-266.81,3.56),(-244.66,-274.46,3.08),(-238.45,-279.26,4.16),(-229.91,-279.45,5.35),(-213.86,-228.6,4.7)]:
    tree(x,sample(x,z),z,h)
(O/'school_green.json').write_text(json.dumps(np.asarray(crowns).round(3).tolist(),separators=(',',':'))+'\n')
routes['homes']=ham.detail
(O/'school_grade.json').write_text(json.dumps(routes,indent=1))
art.export(O/'SchoolApproach.glb')
# Keep existing random placement consumption intact by rejecting only output.
for name in ['lane_bowers','roadside_dressing']:
    source=(B/'scripts'/(name+'.gd')).read_text()
    if name=='lane_bowers':
        source=source.replace('"Hamlet","Shop"]:','"Hamlet","Shop","School"]:').replace('if group == "Shop":','if group == "School":\n\t\t\trows = preload("res://assets/village/school_green.json").data\n\t\telif group == "Shop":')
        source=source.replace('var diam:=2.*Vector3(clump[3]', 'if group != "School" and preload("res://scripts/school_approach.gd").covers(p): continue\n\t\t\tvar diam:=2.*Vector3(clump[3]')
    else:
        source=source.replace('var p := transform_value.origin','var p := transform_value.origin\n\tif preload("res://scripts/school_approach.gd").covers(p): return')
    (D/'scripts'/(name+'.gd')).write_text(source)
