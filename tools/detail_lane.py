"""Re-cut masonry courses, folded side roofs, weathered granite torii and
the existing roofs below the rail. Global positions are the original lane grid.
"""
import math,random,json
from math import pi,cos,sin,radians
import numpy as np
from detail_io import Mesh,box,tube,cuboid,face,beam,groups,shade
import build_lane_upper as kit
from build_lane_upper import H,road
R=random.Random(29163)
O=(-604,0,-274)
SPRAYS=[]
def tuft(x,y,z,r,h=None,bright=1,detail=1):
    # The runtime hides the old Canopy coarse mesh. Supply live transforms
    # for the same project's world-space brush instead, not invisible shells.
    SPRAYS.append([round(v,4) for v in (x+O[0],y,z+O[2],r,h or .89*r,r*.91)])
W,U,G,F,S,Q,K='VillageWalls','Homesteads','StoneGate','TileBays','SheetZinc','BelowTheRail','CrashBarrier'
COL='HillsideLimits-colonly'

def world():
    for name,data in groups.items():
        if data[0]:data[0]=np.asarray(data[0],dtype='<f4')+np.asarray(O)
def trim_old(m):
    # Retire the flat painted side courses only. Upper street corners and
    # the narrow approach are another assembly and are left intact.
    for x,end,h in [(40.588,6.996,2.112),(43.487,5.842,2.055)]:
        kit.block((x,2.25),(x,end),h)
        if x>42.:
            box(W,'cbc7bd',(x,H+h+.133,(2.23+end)/2),(.348,.117,end-2.161))
            box(W,'e0d7c3',(x,H+h+.195,(2.23+end)/2),(.379,.047,end-2.134))
            tube(S,'d3ccbd',(43.257,H+2.239,2.352),(43.257,H+2.239,5.849),.053,9)
    world()
    m.retire_generated(lambda g,t:np.zeros(len(t),bool) if g==COL else np.ones(len(t),bool))
    # Lower the top of the left wall with its actual hit shape. Its length,
    # width and buried foot stay fixed. Retain all other collision triangles.
    x,y,z=m.get(COL).T
    ids=(abs(x+604-43.487)<.096)&(abs(y-(H+2.055))<.0002)&(np.minimum(abs(z+274-2.25),abs(z+274-5.842))<.0002)
    assert ids.sum()==12,ids.sum()
    m.edit(COL)[ids,1]=H+1.593
    m.drop(G,np.ones(len(m.triangles(G)),bool))

def masonry():
    # Staggered faces with an actual recess: a visible mortar bed, block
    # thickness, thin coping, a capped sheet-metal return and sloped gutter.
    for x,sign,end,ht,tone in [(40.588,1,6.996,2.112,'a29a94'),(43.487,-1,5.842,1.593,'d2cbbe')]:
        n=int(round(ht/.229));h=ht/n
        cuboid(W,'7d766b',x-.09,x+.09,H-.36,H+ht,2.25,end)
        cuboid(W,'989689',x-.109,x+.109,H-.023,H+.118,2.25,end)
        for j in range(n):
            y=H+j*h
            cuts=[2.25]+list(np.arange(2.25+(.259 if j%2 else .514),end-.13,.512))+[end]
            for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
                col=shade(tone,R.uniform(.84,1.091)*(.795 if j==0 else 1.))
                dep=R.uniform(.111,.124)
                for s in (1,-1):
                    box(W,col,(x+s*(dep-.026),y+.5*h,(a+b)/2),(.052,h-.011,b-a-.012))
                beam(W,shade(col,.802),(x+sign*dep,y+h-.006,a+.006),(x+sign*dep,y+h-.006,b-.006),.008,.009)
        cuboid(W,'c0bbaf',x-.143,x+.143,H+ht-.021,H+ht+.049,2.233,end+.022)
        for a in np.arange(2.235,end,.59):
            b=min(a+.578,end+.02)
            if b>a+.025:cuboid(W,shade('cfcbbc',R.uniform(.81,1.084)),x-.151,x+.151,H+ht+.038,H+ht+.079,a,b)
        # little drain below the wall, stopping at the road bend
        xw=x+sign*.156
        for z in np.arange(2.305,end-.062,.392):
            a=z-.035;b=min(end,z+.35)
            beam(W,'a29e8e',(xw,road(a)+.037,a),(xw,road(b)+.037,b),.061,.09)
    # A shallow sloping metal cover returns into the green building at the
    # left. Its opposite eave is deeper and timber-lined.
    for sign,x0,x1,h0,h1,z0,z1,tone,fascia in [
      (1,39.159,40.798,2.738,2.362,2.563,6.546,'765848','664738'),
      (-1,43.848,43.217,1.985,1.708,2.204,5.919,'a6a49c','cdc4ae')]:
        def p(t,z,k=0.):return x0+(x1-x0)*t,H+h0+(h1-h0)*t+k,z
        for a,b in zip(np.linspace(z0,z1,20),np.linspace(z0,z1,20)[1:]):
            face(F,shade(tone,R.uniform(.85,1.12)),[p(0,a),p(1,a),p(1,b),p(0,b)])
            face(U,'654d3a' if sign>0 else 'ada69a',[p(0,b,-.062),p(1,b,-.062),p(1,a,-.062),p(0,a,-.062)])
            beam(F,'927568' if sign>0 else 'cbc4b1',p(0,a,.011),p(1,a,.011),.025,.023)
        for z in [z0,z1]:
            beam(U,fascia,p(0,z,-.037),p(1,z,-.037),.105,.073)
        beam(U,fascia,p(1,z0,-.044),p(1,z1,-.044),.137,.081)
        beam(U,'98735a' if sign>0 else 'e0d8c9',p(1,z0,.036),p(1,z1,.036),.021,.109)
        tube(S,'80756c' if sign>0 else 'b4b2a4',p(1,z0,-.129),p(1,z1,-.129),.048,11)
        for z in np.linspace(z0+.083,z1-.04,9):
            beam(U,'735542' if sign>0 else 'a69980',p(.095,z,-.097),p(.966,z,-.097),.085,.089)
            tube(S,'706b63',p(1,z,-.129),p(1,z+.031,-.129),.054,10)
    # Sealed returns under the inclined roofs. The right gutter connects to
    # the previous downpipe; the narrow left gutter turns behind its wall.
    tube(S,'7c756a',(40.798,H+2.232,6.538),(40.566,H+2.137,6.852),.041,9)
    tube(S,'a8a697',(43.22,H+1.574,5.817),(43.629,H+1.461,5.992),.044,9)
    tube(S,'9e9d93',(43.629,H+1.461,5.992),(43.629,H+.159,5.992),.042,9)
    cuboid(U,'5b4034',39.104,40.514,H+1.626,H+2.261,5.735,6.511)
    for z in (2.711,4.282,5.774,6.329):
        cuboid(U,'573d31',40.414,40.496,H+1.983,H+2.438,z-.058,z+.058)
    for z in (2.36,4.17,5.735):
        cuboid(U,'948772',43.625,43.708,H+1.382,H+1.873,z-.052,z+.052)
    # The tall, corrugated green upper return above the left lean-to.
    cuboid(S,'777d6a',43.658,43.822,H+1.911,H+2.851,4.508,7.213)
    for j in range(31):
        z=4.529+.088*j
        c=shade('788773',R.uniform(.737,1.056))
        for x0,x1,a,b in [(43.669,43.611,0.,.019),(43.611,43.611,.019,.052),(43.611,43.669,.052,.079)]:
            face(S,c,[(x0,H+1.938,z+a),(x1,H+1.938,z+b),(x1,H+4.928,z+b),(x0,H+4.928,z+a)])
        if j%3==1:
            tube(S,'6a7162',(43.611,H+2.881,z+.025),(43.596,H+2.881,z+.025),.014,6)
    cuboid(S,'656c5f',43.572,43.773,H+2.713,H+2.786,4.464,7.304)
    cuboid(S,'7e8678',43.547,43.769,H+1.883,H+1.963,4.466,7.297)
    for x,z in [(43.443,5.878),(43.492,6.608),(43.627,7.131)]:
        for size in (.144,.18,.14):
            tuft(x,R.uniform(.09,.235)+road(z),z+R.uniform(-.16,.16),size,size*1.18,.91)
def stone_gate():
    # The existing pillars retain their spacing and battered granite bases.
    # The crown is split into a lower head, a shadow line and a rolled cap.
    x=39.35;z=9.65;y=road(z)
    for side in (-1,1):
        a=x+side*1.068;b=x+side*.97
        for h,w,c,depth in [(-.11,.498,'8e8c83',.292),(.161,.46,'a4a093',.051),(.205,.379,'bdb5a6',.053)]:
            cuboid(G,c,a-w/2,a+w/2,y+h,y+h+depth,z-w/2,z+w/2)
        tube(G,'b3aa9b',(a,y+.232,z),(a,y+.302,z),.198,16,.177)
        tube(G,'d1cfc4',(a,y+.269,z),(b,y+3.813,z),.172,20,.139)
        for h,r,w,c in [(.269,.183,.042,'a79d8f'),(.316,.177,.028,'b6b4ab'),(3.579,.154,.039,'a5a398'),(3.63,.174,.064,'c7c3b5')]:
            u=a+(b-a)*(h-.27)/3.544
            tube(G,c,(u,y+h,z),(u,y+h+w,z),r,16)
        cuboid(G,'c1bfb2',b-.184,b+.184,y+3.691,y+3.749,z-.176,z+.176)
        cuboid(G,'b4b1ac',b-.226,b+.226,y+3.746,y+3.804,z-.205,z+.205)
        for h,d,w,c,up in [(3.788,.232,.163,'c8c4ba',.097),
                         (3.959,.327,.061,'96948b',.129),(4.023,.414,.079,'c7c4b9',.147),
                         (4.109,.493,.047,'a5a498',.171)]:
            def p(k):
                f=(k/9)**3.4
                return x+side*(k/9)*(1.661+.061*h-0.116),y+h+.5*w+f*up,z
            for k in range(9):beam(G,c,p(k),p(k+1),w,d)
    cuboid(G,'c5c4b8',x-1.517,x+1.517,y+3.188,y+3.389,z-.123,z+.123)
    cuboid(G,'aaa8a1',x-1.514,x+1.514,y+3.174,y+3.209,z-.117,z+.117)
    cuboid(G,'c6c1b2',x-.211,x+.211,y+3.366,y+4.072,z-.226,z+.221)
    cuboid(G,'898176',x-.25,x+.25,y+3.401,y+4.093,z-.273,z-.219)
    cuboid(G,'ddd7c6',x-.197,x+.197,y+3.436,y+4.065,z-.287,z-.263)
    for s in (-1,1):
        u=x+s*.231
        cuboid(G,'aa9f8c',u-.025,u+.025,y+3.427,y+4.098,z-.295,z-.264)
    for h in (3.407,4.101):
        cuboid(G,'b8b4a8',x-.274,x+.274,y+h-.023,y+h+.024,z-.303,z-.206)
    # The existing splitter gets a mass of vines visible from the entry,
    # rather than a row of isolated green balls behind the foot of a pillar.
    for i,(u,v,h,r) in enumerate([(40.827,8.71,.348,.262),(40.911,9.095,.47,.292),
                                 (40.874,9.723,.637,.415),(40.855,10.52,.918,.456),
                                 (40.834,11.168,1.55,.534),(40.83,11.729,1.86,.615)]):
        a=(u,road(v)+.174,v)
        for j in range(5):
            ang=2.32*j+i*.42
            dest=(u+.51*r*cos(ang),a[1]+h*(.92-.103*j),v+r*.74*sin(ang))
            tube('Gardens','736742',a,dest,.026,5,.01)
            tuft(*dest,r*.64,r*.727,R.uniform(.92,1.27),0)
    for u,v,r in [(43.923,8.15,.492),(43.826,9.811,.686),(43.881,11.031,.65),(43.7,12.41,.69),
                  (43.82,13.52,.906),(38.076,11.15,.684),(38.11,12.88,.85),(38.313,14.573,.84)]:
        tuft(u,road(v)+.82,v,r,.91*r,R.uniform(.954,1.297))
    for u,v,q in [(43.835,11.34,.78),(41.185,15.95,.684),(38.006,12.67,.649)]:
        x0=u+.243
        tube('Gardens','725442',(x0,road(v)-.36,v),(x0,road(v)+2.26,v+.4),.075,7,.035)
        for i in range(7):
            ang=i*2.244
            p=(x0+cos(ang)*q,road(v)+2.16+sin(i)*.753,v+.24+sin(ang)*q)
            tube('Gardens','624931',(x0,road(v)+1.241,v+.159),p,.043,6,.019)
            tuft(*p,q*.838,q,.953)

def rooftops(m):
    # Original ten houses, with no extra door, footprint or change to a route.
    # Each has an individual ridge and timber return. Only the original upper
    # slopes receive the ceramic round caps, not the plaster gable.
    a=m.get(Q)-np.array(O);col=m.edit(Q,'COLOR_0')
    for i,(x,y,z,w,d,v,f) in enumerate([
      (5.165,13.451,-12.367,5.567,5.956,0,0),(13.319,13.1,-11.538,7.264,6.777,1,1),
      (22.162,13.44,-12.031,7.926,6.667,3,0),(31.43,13.1,-9.133,7.839,6.372,1,1),
      (40.672,13.1,-11.29,7.344,6.178,2,1),(5.318,5.4,-24.071,7.082,5.239,4,1),
      (15.106,5.4,-24.651,7.316,5.35,3,0),(26.756,5.4,-24.481,8.023,5.366,1,0),
      (36.124,5.4,-24.77,7.613,5.381,2,1),(45.353,5.4,-24.561,7.973,5.792,0,0)]):
        twin=i>=2; h=y+3.02+2.50*twin
        wt,dt=w-.61*twin,d-.78*twin
        def p(u,t,k):return (x-k,h+t,z+u) if f else (x+u,h+t,z+k)
        if f:wt,dt=dt,wt
        U=wt/2+.61;D=dt/2+.61;B=min(D*.375,1.67);hip=v in (2,4)
        E=U-(min(.57*D,U*.47) if hip else 0.)
        tint=[(.596,.603,.622),(.839,.826,.778),(.708,.733,.741),(.613,.579,.549),
              (.812,.807,.785),(.945,.965,1.025),(.72,.737,.712),(.684,.629,.635),
              (.867,.884,.823),(.693,.717,.756)][i]
        xx,yy,zz=a.T
        test=(np.abs(xx-x)<w*.5+.77)&(np.abs(zz-z)<d*.5+.77)&(yy>=h-.12)
        test&=np.ptp(col[:,:3].astype(int),axis=1)<20
        col[test,:3]=np.clip(col[test,:3]*np.array(tint),0,255).astype('u1')
        for s in [-1,1]:
            face(Q,'594639',[p(-U,-.078,D*s),p(U,-.078,D*s),p(E,B-.078,0),p(-E,B-.078,0)])
            beam(Q,'675040',p(-U,-.167,D*s*.963),p(U,-.167,D*s*.963),.159,.113)
            tube(Q,'706d68',p(-U,-.109,(D+.119)*s),p(U,-.109,(D+.119)*s),.056,8)
            for u in np.linspace(-U,U,round(U*2/.39)+1):
                tube(Q,'777a7e',p(u,.018,(D+.074)*s),p(u,.017,(D+.143)*s),.051,7,.046)
                if i<5:
                    beam(Q,'77543e',p(u,-.145,s*(D-.165)),p(u,-.13,s*(D-.72)),.069,.082)
            # Rounded ridge ends and stepped shadow under the ridge tile.
            for j in range(2):
                l=E+.142+j*.039
                tube(Q,'6c6b6b' if j==0 else '949189',p(s*(l-.035),B+.158,0),p(s*l,B+.158,0),.144-.035*j,10)
            for k in (-1,1):
                tube(Q,'777779',p(s*U,.086,D*k),p(s*E,B+.066,0),.065,7)
                beam(Q,'635044',p(s*U,-.152,D*k),p(s*E,B-.152,0),.063,.141)
            if not hip:
                u=s*(U-.602)
                beam(Q,'5e4433',p(u,.076,-D+.677),p(u,.076,D-.677),.073,.181)
                for k in [-1,1]:
                    beam(Q,'684635',p(u,0.,k*.963),p(u,B-.619,k*.963),.087,.093)
                if i%3!=1:
                    for k in (-1,1):beam(Q,'715347',p(u,.119,k*.989),p(u,B-.201,0.),.085,.085)
                else:
                    for j in range(5):beam(Q,'584538',p(u,.297+j*.095,-.896),p(u,.297+j*.095,.896),.06,.112)
        # The rain chain continues down the plank side to its stone plinth.
        side=1 if i%2 else -1
        p0=p(.6-U,-.138,(D+.136)*side);p1=p(.6-U,-.356,(D-.49)*side)
        tube(Q,'717372',p0,p1,.045,7)
        tube(Q,'827d74',p1,(p1[0],y+.192,p1[2]),.041,8)
    for u,v,t,r in [(6.317,-3.646,21.15,1.24),(7.391,-4.41,20.65,.919),
                    (13.874,-3.75,21.723,.91),(14.62,-3.633,21.984,.85),
                    (15.197,-3.537,22.215,.927),(16.117,-3.227,21.913,.759),
                    (16.617,-3.259,21.245,.73),(26.131,-3.444,21.418,1.062),
                    (28.95,-3.265,21.753,.973),(35.173,-3.538,21.15,.857)]:
        # These growths sit behind the rail and return down the existing bank.
        for j in range(4):
            a=j*2.341+.19*u
            q=(u+cos(a)*r*.429,t+sin(2.46*j)*r*.236,v+sin(a)*r*.288)
            tube('Gardens','5f503d',(u-.196,19.107,v),q,.031,6,.012)
            tuft(*q,.68*r,.725*r,1.158,1 if j<2 else 0)
    for a,b in [(0.,17.122),(20.82,68.8),(75.2,108.)]:
        # Actual folded ends formerly had a 12 mm unclosed edge.
        profile=[(-.076,.81),(.066,.778),(.074,.708),(-.042,.637),(.074,.581),(.065,.505),(-.072,.475)]
        for x in (a,b):
            for (u,y),(v,h) in zip(profile,profile[1:]):
                face(K,'acada7',[(x,H+y,-2.03+u),(x,H+h,-2.03+v),
                                   (x,H+h,-2.042+v),(x,H+y,-2.042+u)])
        for u,y in [(-.076,.81),(-.072,.475)]:
            face(K,'cecec5',[(a,H+y,-2.03+u),(b,H+y,-2.03+u),
                             (b,H+y,-2.042+u),(a,H+y,-2.042+u)])

def build(src,dst):
    R.seed(29163);kit.R.seed(52512)
    groups.clear();SPRAYS.clear()
    m=Mesh(src,True)
    trim_old(m)
    masonry()
    stone_gate()
    rooftops(m)
    m.save(dst,O)
    (dst.parent/"island_sprays.json").write_text(json.dumps(SPRAYS,separators=(",",":"))+"\n")

