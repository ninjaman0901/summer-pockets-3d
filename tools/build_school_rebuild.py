"""One continuous, hand-authored school. Local metres; x goes along the front
of the school, +z towards the gate. Nothing from the reference files is loaded.
Run python tools/build_school_rebuild.py, then Godot --import.
Preserves prior pool deck, retaining interface, chamfer and gate openings.
"""
from build_school_shell import *
from math import radians,tan,sqrt,atan2
from contextlib import contextmanager
COL="HillsideLimits-colonly"
WALK="RoofWalk-colonly"
XG,ZG,SK=-22.475,.395,1-1.055/19.08
ANG=radians(10.1)
def gxy(dx,dz):
    return XG+(dx*cos(ANG)-dz*sin(ANG))*SK,ZG+dx*sin(ANG)+dz*cos(ANG)
def gx(z):
    return XG-(z-ZG)*SK*tan(ANG)
def group_starts():
    return {g:len(v[0]) for g,v in groups.items()}
@contextmanager
def turn(x,z,a):
    starts=group_starts()
    ca,sa=cos(a),sin(a)
    yield
    for g,(vs,ns,cs,ix) in groups.items():
        for j in range(starts.get(g,0),len(vs)):
            dx,y,dz=vs[j];u,v,w=ns[j]
            vs[j]=(x+dx*ca-dz*sa,y,z+dx*sa+dz*ca)
            ns[j]=(u*ca-w*sa,v,u*sa+w*ca)
def deck():
    xmin,xmax,zb,zf=-44.15,-14.18,5.2,28.55
    a,b,c,d=-41.75,-16.75,13.,23.08
    # Deck is rectangular around the water; north-east exterior corner
    # trimmed separately, matching the neighbouring buttressed verge.
    open_side=-14.18
    corner_z,corner_x=25.72,-17.20
    def clip(poly):
        def d(p): return open_side-p[0]-(p[1]-corner_z)*(open_side-corner_x)/(zf-corner_z)
        ring=[]
        for a,b0 in zip(poly,poly[1:]+poly[:1]):
            da,db=d(a),d(b0)
            if da>=-1e-8:ring.append(a)
            if da*db<0:
                h=da/(da-db)
                ring.append((a[0]+h*(b0[0]-a[0]),a[1]+h*(b0[1]-a[1])))
        return ring
    def tile(X,x,Z,z,h,c,piece=False):
        r=[(X,Z),(X,z),(x,z),(x,Z)]
        if piece:r=clip(r)
        if len(r)>=3:
            face(A,c,[(u,h,v) for u,v in r])
    for X,x,Z,z in [(xmin,a,zb,zf),(b,xmax,zb,corner_z),(a,b,zb,c),(a,b,d,corner_z)]:
        slab(X,x,Z,z,.16,'c1b295',.24,True)
        for i in range(math.ceil((x-X)/.912)):
            lo=X+i*.912;hi=min(x,lo+.895)
            if hi<=lo:continue
            for j in range(math.ceil((z-Z)/.912)):
                ta=Z+j*.912;tb=min(z,ta+.899)
                if tb>ta:tile(lo,hi,ta,tb,.162,rgb('cebda2',.079))
    r=[(a,corner_z),(a,zf),(corner_x,zf),(open_side,corner_z)]
    face(A,'c1b397',[(x,.159,z) for x,z in r])
    face('RoofWalk-colonly','000000',[(x,.159,z) for x,z in r])
    for i in range(math.ceil((open_side-a)/.912)):
        X=a+i*.912
        for j in range(4):
            z=corner_z+j*.912
            if z>=zf:break
            tile(X,min(X+.893,open_side),z,min(z+.897,zf),.162,rgb('cebea0',.071),True)
    solids=groups.pop('HillsideLimits-colonly')
    Q('PoolWater','2697ce',a+.07,b-.07,.022,c+.065,d-.065)
    box(None,'000000',((a+b)*.5,.005,(c+d)*.5),(b-a-.14,.034,d-c-.14),hit=True)
    # Collision strip is high enough to catch an ordinary stride; unlike a
    # solid lid it does not fill the visible water and cannot be landed on.
    for lo,upper in [((a-.036,.136,c),(a+.038,.951,d)),((b-.038,.136,c),(b+.036,.951,d)),
                     ((a,.136,c-.036),(b,.951,c+.039)),((a,.136,d-.039),(b,.951,d+.036))]:
        B(None,'000000',lo,upper,True)
    groups['SchoolPoolNoLanding-colonly']=groups.pop('HillsideLimits-colonly')
    groups['HillsideLimits-colonly']=solids
    for xx in (a,b):
        B(P,'6babc7',(xx-.081,-1.21,c-.065),(xx+.081,.125,d+.065),True)
        slab(xx-.085,xx+.085,c-.08,d+.08,.207,'62a6c2',.098,True,E)
    for zz in (c,d):
        B(P,'5697be',(a,-1.22,zz-.09),(b,.128,zz+.09),True)
        slab(a,b,zz-.089,zz+.089,.207,'75bbc8',.075,True,E)
    slab(a,b,c,d,-1.22,'328eb4',.152,True,P)
    for j in (1,2,3,4):
        z=c+(d-c)*j/5
        Q(E,'256e9b',a+.32,b-.32,-1.215,z-.037,z+.037)
    solids=groups.pop('HillsideLimits-colonly')
    for xx,zz,sg in [(b-.43,c+.82,1),(a+.46,d-1.45,-1)]:
        for a0 in (-1,1):
            z=zz+a0*.275
            p=[(xx-sg*.384,-.639,z),(xx-sg*.371,.461,z),(xx-sg*.264,.564,z),(xx-sg*.053,.584,z),(xx+sg*.166,.497,z),(xx+sg*.246,.145,z)]
            for i in range(len(p)-1):tub(M,'c5d2d5',p[i],p[i+1],.027,8)
            box(None,'000000',(xx-sg*.233,.378,z),(.923,.078,.091),hit=True)
        for j in range(4):tub(M,'b9cbd0',(xx-sg*.375,.133-j*.221,zz-.275),(xx-sg*.375,.133-j*.221,zz+.275),.018)
    groups['LadderRail-colonly']=groups.pop('HillsideLimits-colonly')
    groups['HillsideLimits-colonly']=solids
    # Outer cut-stone riser is supplied in CampusVerge.
    # Flush sill at the pool utility gate: the stock capsule controller
    # has no stair-step solver, so make a continuous trolley ramp.
    pts=[(-14.183,.162,7.64),(-14.183,.162,9.66),(-13.23,.013,9.66),(-13.23,.013,7.64)]
    face(A,'cbbca6',pts)
    face('RoofWalk-colonly','000000',pts)
    for z in (7.643,9.658):
        beam2(S,'c7b9a2',(-14.177,.151,z),(-13.235,.007,z),.023,.05)
    chain(xmin,zf,corner_x,zf,.176,1.796)
    chain(corner_x,zf,xmax,corner_z,.176,1.796)
    chain(xmin,zb,xmin,zf,.176,1.804)
    chain(xmax,zb,xmax,corner_z,.176,1.748,open_at=(2.35,4.52))
    chain(xmin,zb,xmax,zb,.176,1.748,open_at=(25.8,28.0))
def fieldhouse():
    before={k:len(v[0]) for k,v in groups.items()}
    xl,xr,zb,zf=-39.38,-21.42,-22.02,-4.34
    y,yr=6.92,9.56
    front='f1f0ee'; side='d7d9df'; rail='9b9eaa'
    slab(xl-.17,xr+.15,zb-.09,zf+3.15,.097,'b1aa9d',.34,True,S)
    B(P,front,(xl,.09,zb),(xr,y,zf),True)
    B('SchoolGymside',side,(xr-.010,.096,zb),(xr+.009,y,zf))
    gm=(xl+xr)/2
    for zz,sg in [(zf,1),(zb,-1)]:
        gable(xl,xr,y,yr,zz,zb,zf,front,P)
        # Each bay is bounded by two real narrow stucco ribs; the
        # broken upper rail follows the principal triangle and wings.
        for x in [xl+1.12,gm-3.831,gm+3.829,xr-.82]:
            hi=y+(yr-y)*(1-abs(x-gm)/((xr-xl)*.5))-.37
            pp=(x,3.08,zz+.066*sg);q=(x,hi,zz+.066*sg)
            beam2(P,rail,pp,q,.177,.139)
        for p,q in [
            ((xl+1.12,6.801,zz+.076*sg),(gm-4.487,8.018,zz+.076*sg)),
            ((gm-3.831,8.195,zz+.076*sg),(gm,9.268,zz+.076*sg)),
            ((gm,9.268,zz+.076*sg),(gm+3.829,8.204,zz+.076*sg)),
            ((gm+4.45,8.054,zz+.076*sg),(xr-.82,6.983,zz+.076*sg))]:
            beam2(P,rail,p,q,.171,.124)
    B(M,'54535a',(gm-.611,7.204,zf+.018),(gm+.624,7.422,zf+.111))
    B(M,'656270',(gm+.474,7.351,zf+.031),(gm+.645,8.167,zf+.101))
    # White base projects in front of the main tall gable; well below
    # the giant blank plaster and narrow pin-stripe ribs.
    ax,bx=xl-.131,xr+.194; zz=zf+2.946
    B(P,'e7e6e0',(ax,.094,zf-.235),(bx,2.824,zz),True)
    B(P,'eeede7',(ax-.24,2.747,zf-.327),(bx+.211,2.986,zz+.109))
    B(P,'f0eee9',(ax-.047,2.981,zf-.32),(bx+.06,3.093,zz+.028),True)
    for j in range(5):
        X=xl+1.34+j*3.19
        window(X,X+1.55,1.325,2.039,zz,2,1,'7495ae',W,'a8b2ba')
    B(P,'f0efed',(bx-.06,.1,zf+.156),(bx+.109,2.698,zf+.246))
    B(P,'ebebea',(bx-.06,.1,zz-.237),(bx+.129,2.702,zz-.12))
    B(P,'edeeee',(bx-.08,2.401,zf+.14),(bx+.121,2.592,zz-.097))
    B('SchoolGymside','7d8392',(bx+.006,.272,zf+.303),(bx+.035,2.405,zz-.265))
    for k in range(5):
        z=zf+.312+k*.473
        for j in range(3):
            B(W,'58697d',(bx+.039,.459+j*.612,z),(bx+.063,.459+j*.612+.545,z+.41))
            B(P,'a6b3bd',(bx+.052,.438+j*.612,z-.013),(bx+.079,.472+j*.612,z+.431))
        B(P,'bdc3ca',(bx+.047,.436,z-.025),(bx+.114,2.393,z+.028))
    B(P,'bfc4c9',(bx+.031,.344,zf+.282),(bx+.142,.451,zz-.267))
    # Gym roof axes correctly follow the long wall: ridge runs along Z.
    starts={k:len(v[0]) for k,v in groups.items()}
    roof(zb-.39,zf+.373,xl-.41,xr+.44,gm,6.871,9.61,'829baa','seam')
    for g,(vs,ns,cs,ix) in groups.items():
        f=starts.get(g,0)
        for j in range(f,len(vs)):
            x,yy,z=vs[j];nx,ny,nz=ns[j]
            vs[j]=(z,yy,x);ns[j]=(nz,ny,nx)
        for j in range(0,len(ix),3):
            if ix[j]>=f:ix[j+1],ix[j+2]=ix[j+2],ix[j+1]
    # Right long side is an unmistakable rhythm of raised concrete
    # buttresses, grille lights high under the eave, and dark low openings.
    for j in range(7):
        z=zf-.159-j*2.429
        B(P,'d3d3d9',(xr-.055,.09,z-.145),(xr+.179,6.913,z+.147),True)
        B(P,'b1b4bf',(xr+.124,6.54,z-.174),(xr+.226,6.868,z+.173))
        if j<6:
            for k in range(4):
                for h in range(2):
                    zp=z-2.193+k*.491;yp=5.613+h*.39
                    B(W,'6887a1',(xr+.019,yp,zp),(xr+.044,yp+.343,zp+.436))
                    if k%2==0:B(P,'a6b0b9',(xr+.038,yp-.008,zp-.018),(xr+.055,yp+.353,zp+.008))
            if j in (1,4,5):
                B(P,'a9afbb',(xr+.004,.2,z-1.385),(xr+.044,2.063,z-.428))
                B(W,'72889f',(xr+.046,.222,z-1.316),(xr+.072,1.86,z-.487))
    for zz in (zf+.241,zb+.043):
        tub(M,'a3acb5',(xr+.37,y-.053,zz),(xr+.098,.38,zz),.049,11)
    # The wall ladder is accessed from the flat, full-width lower annex.
    ladder(xr-.852,3.098,7.246,zf+.241,'z',.531)
    for dx in (-.269,.269):
        tub(M,'73828d',(xr-.852+dx,7.471,zf+.241),(xr-.852+dx,7.456,zf-.32),.029)
    # Extra outturned sill and deep transom frames over the sidewall.
    for j in range(7):
        z=zf-.159-j*2.429
        if j==6: continue
        B(P,'bdc4d1',(xr+.035,5.425,z-2.25),(xr+.214,5.59,z-.166))
        for q in range(4):
            for k in range(2):
                zp=z-2.193+q*.491;yp=5.59+k*.418
                B(W,rgb('688caa',.13),(xr+.056,yp,zp),(xr+.083,yp+.371,zp+.456))
                B(M,'a1acbc',(xr+.084,yp-.013,zp-.016),(xr+.10,yp+.396,zp+.011))
        B(M,'b0bbca',(xr+.071,5.988,z-2.23),(xr+.096,6.014,z-.217))
    # The gym's strong orthogonal wall is read 10° obliquely from the
    # gate. The hinge is its right-front pier; the raised passage follows
    # that wall at its back, while the field remains aligned to the school.
    a=math.radians(10.1);ca,si=cos(a),sin(a)
    for g,(vs,ns,cs,ix) in groups.items():
        for j in range(before.get(g,0),len(vs)):
            x,yy,z=vs[j];u,v,w=ns[j]
            dx,dz=x-xr,z-zf
            xx,zz=gxy(dx,dz);vs[j]=(xx,yy,zz)
            ns[j]=kit.unit(((u*ca-w*si)/SK,v,u*si+w*ca))
def approaches():
    # These two buildings, not a bridging wing, sit on the retained pool deck.
    hut(-43.27,-38.30,5.56,10.18,2.84)
    ladder(-38.076,.17,2.88,8.35,'x',.524)
    for z in (8.08,8.62):
        tub(M,'889498',(-38.076,3.105,z),(-38.61,3.105,z),.029)
    x0,x1,z0,z1=-35.62,-27.56,5.92,10.14
    B(P,'ecd6ae',(x0,.155,z0),(x1,2.574,z1),True)
    B(P,'ccb89e',(x0-.042,2.486,z0-.02),(x1+.04,2.606,z1+.038))
    slab(x0-.095,x1+.09,z0-.089,z1+.096,2.669,'acbccc',.094,True,M)
    for a,b in [(x0+.67,x0+2.64),(x0+4.16,x0+5.08),(x0+5.96,x0+6.87)]:
        window(a,b,.72,2.039,z1,2 if b-a>1 else 1,1,'49445c',W,'766859')
        B(V,'7e6151',(a-.128,2.06,z1+.01),(b+.134,2.179,z1+.32))
        B(P,'d4b98f',(a-.097,.586,z1+.012),(b+.095,.697,z1+.16))
    for j in range(7):
        x=x0+.33+j*.18
        B(M,'8c7869',(x,2.226,z1+.017),(x+.065,2.297,z1+.042))
    for x in (x0+.15,x1-.13):tub(M,'847d7b',(x,.167,z0-.113),(x,2.594,z0-.113),.045)
    # Low coral screen and pool-side foot rinsing trough with two tap handles.
    for i in range(9):
        a=-36.688+i*1.079
        B(P,'d48e71',(a,.17,10.646),(a+1.063,.823,10.694),True)
        B(M,'897467',(a,.163,10.611),(a+.045,.88,10.722))
    for x,w,z in [(-25.61,2.86,10.165),(-23.06,6.04,6.34)]:
        B(P,'e4d3ac',(x,.162,z),(x+w,.9,z+.47),True)
        B(P,'e5dcc4',(x-.04,.87,z-.03),(x+w+.04,.953,z+.56))
        B(M,'6791a8',(x-.043,.713,z+.474),(x+w+.043,.858,z+.488))
        for d in (.22,.72):
            a=x+w*d
            tub(M,'8d8d88',(a,.746,z+.473),(a,.746,z+.636),.029)
            tub(M,'8d8d88',(a,.745,z+.633),(a,.669,z+.637),.027)
    # Filled-in transition only where the source cuts: a low, timber-supported
    # cover goes over the rear mesh, from the flat white roof to the gym annex.
    x0,x1=-40.27,-37.27
    z0,z1=-.058,5.61
    h=lambda z:3.093-(2.53e-1)*min(1,max(0,(z-.574)/(5.55-.574)))
    for x in (x0+.16,x1-.16):
        for z in (.675,2.7,5.01):
            boxpillar(x,-.009,z,.143,h(z)-.071,'786452',V,True)
            for side in (-1,1):
                beam(V,'755f4c',(x,h(z)-.78,z),(x,h(z)-.14,z+side*.43),.093)
        beam(V,'776550',(x,h(z0)-.153,z0),(x,h(z1)-.148,z1),.171)
    for j in range(9):
        z=.633+j*.608
        beam(V,'6d5748',(x0-.055,h(z)-.134,z),(x1+.055,h(z)-.134,z),.139,.126)
    for za,zb in ((z0,.574),(.574,5.55),(5.55,z1)):
        pts=[(a,h(b)-.003,b) for a,b in ((x0,za),(x0,zb),(x1,zb),(x1,za))]
        face(WALK,'000000',pts)
        for j in range(14):
            a=x0+(x1-x0)*j/14
            p=[(x,h(z)+.001,z) for x,z in ((a,za),(a,zb),(a+.213,zb),(a+.213,za))]
            face(V,rgb('a48566',.116),p)
            face(V,'6c5041',[(x,y-.084,z) for x,y,z in p[::-1]])
        for x in (x0,x1):
            beam(V,'805e48',(x,h(za)-.056,za),(x,h(zb)-.056,zb),.119,.129)

def crossing():
    # A single rear roof over a two-level open link. It has a mitred joint
    # with the diagonal gym wall rather than a straight, hanging end cap.
    zmid=-10.50; a,b=zmid-1.846,zmid+1.846
    x1=-9.39
    def at(t,y,z):return (gx(z)-.016+(x1-gx(z)+.016)*t,y,z)
    def web(mat,c,y0,y1,za,zb,hit=False):
        p=[at(t,y,z) for t,y,z in [(0,y0,za),(1,y0,za),(1,y1,za),(0,y1,za),(0,y0,zb),(1,y0,zb),(1,y1,zb),(0,y1,zb)]]
        kit.solid(mat,c,p)
        if hit:kit.solid(COL,c,p)
    web(P,'ded9cf',-.022,.054,a,b,True)
    web(P,'e5e4df',2.947,3.193,a,b,True)
    for z in (a,b-.107):
        web(P,'efedf2',3.146,4.324,z,z+.107,True)
        web(M,'b0b4bf',4.306,4.401,z-.048,z+.154)
        web(P,'d7d6e0',5.926,6.251,z-.019,z+.126)
        for i in range(5):
            x,_,_=at(.029+.238*i,0,z)
            boxpillar(x,-.021,z+.059,.158,6.29,'b9bcc7',P,True)
            B(P,'b7b9c8',(x-.147,-.023,z-.08),(x+.147,.127,z+.212))
            for s in (-1,1):
                if i==0 and s<0 or i==4 and s>0:continue
                beam(M,'acaebb',(x,2.31,z+.051),(x+s*.579,2.939,z+.051),.06,.081)
    for z in (a+.26,zmid,b-.25):
        for i in range(5):
            x,y,_=at(i*.205+.078,0,z)
            beam(M,'bfc1c9',(x,5.973,a+.106),(x,5.973,b-.108),.17,.147)
        break
    for s in (-1,1):
        zedge=zmid+s*2.097
        def roofpoint(t,q):return at(t,6.884-q*.531,zmid+(zedge-zmid)*q)
        pts=[roofpoint(t,j) for t,j in ((0,0),(0,1),(1,1),(1,0))][::s]
        face(WALK,'000000',pts)
        face(M,'abbfcf',pts)
        face(M,'8894a7',[(x,y-.086,z) for x,y,z in pts[::-1]])
        for j in range(23):
            p,q=roofpoint(j/22,0),roofpoint(j/22,1)
            beam(M,'c4cdd4',p,q,.031,.052)
        beam(M,'8c9bad',roofpoint(0,1),roofpoint(1,1),.096,.172)
    # Main eave sits ~0.5 m higher here. Two low metal footholds.
    for i in range(2):
        x=-9.972+.157*i
        B(M,'8593a0',(x,6.975+.226*i,zmid-.395),(x+.241,7.037+.226*i,zmid+.401))
        for side in (-.324,.324):
            beam(M,'616b78',(x+.03,6.98+.226*i,zmid+side),(x+.03,6.767,zmid+side),.044)
            tub(M,'4e5b69',(x+.034,7.031+.226*i,zmid+side),(x+.034,7.05+.226*i,zmid+side),.016,6)
    for side in (-.324,.324):
        beam(M,'626a76',(-10.021,6.773,zmid+side),(-9.613,7.233,zmid+side),.047)

def yard():
    slab(-14.194,35.49,-18.92,20.,.008,'d5c7ab',.16,True)
    slab(-40.6,-14.19,-25.40,5.204,.013,'d4c7ac',.16,True)
    for x in (-8.177,-3.145,1.957,14.547,19.618,24.758,29.914):
        slab(x-1.86,x+1.862,-1.847,-1.091,.086,'a49e9b',.102,True,S)
        slab(x-1.762,x+1.762,-1.755,-1.175,.093,'e5dbcc',.029,True,A)
    for x,z in [(3.419,.427),(-25.15,4.02),(18.712,-1.47)]:
        B(V,'926c51',(x-.689,.403,z-.229),(x+.689,.483,z+.226),True)
        for sg in (-1,1):
            for dz in (-.14,.14):boxpillar(x+sg*.519,.006,z+dz,.078,.415,'73584a',V)
        B(V,'83684d',(x-.608,.167,z-.035),(x+.608,.238,z+.035))
    for xx,zz in [(-13.84,24.81),(-14.1,5.117),(30.72,24.2)]:
        tub(M,'84888a',(xx,-.037,zz),(xx,3.18,zz),.055,8,.034)
        tub(P,'e8e7d7',(xx,3.1,zz),(xx,3.358,zz),.12,12,.095)
    # Half-circle low school climbing frame beside the equipment rooms.
    for i in range(7):
        z=3.578+i*.209
        pts=[(-25.768+1.184*cos(j*pi/14),.009+1.294*sin(j*pi/14),z) for j in range(15)]
        for p,q in zip(pts,pts[1:]):tub(M,'8b9a9b',p,q,.026,6)
    for j in (2,5,8,11,13):
        q=j*pi/14;x=-25.768+1.184*cos(q);y=.009+1.294*sin(q)
        tub(M,'92a0a1',(x,y,3.578),(x,y,4.832),.024,8)
# ---- west and east school wings; clock tower in between ----
CX=8.66
HW=3.60
XA,XB=CX-HW,CX+HW
FLOOR=8.03
BACK,FRONT=-15.34,-3.34
ENTRY,LOOK=-9.16,-5.57
DORM=(ENTRY,LOOK)
DW=.965
FAC=4.234 # distance from ridge to the recessed front of a dormer
XWIN=CX-FAC
SILL=8.758
BAR=10.16
TOP=11.241
PEAK=12.54
RATIO=.940
AW='AtticWood';AB='AtticBeam';AK='AtticClutter';AC='AtticCloth';AS='AtticSteel'
def block(g,c,x0,x1,y0,y1,z0,z1,hit=False):
    if x0>x1 or y0>y1 or z0>z1:raise ValueError((g,c,x0,x1,y0,y1,z0,z1))
    B(g,c,(x0,y0,z0),(x1,y1,z1),hit)
def shingle_front(x0,x1,lo,hi,z,sg,tone='af9279'):
    n=round((hi-lo)/.159);h=(hi-lo)/n
    for j in range(n):
        y=lo+(j+.5)*h; c=rgb(tone,.107)
        block(V,c,x0,x1,y-h*.500,y+h*.500,z-.027,z+.027)
        block(V,shade(c,.79),x0,x1,y-h*.53,y-h*.424,z+.031*sg-.006,z+.031*sg+.006)
def notch_wing(starts,sign):
    # The cross-gable projects 0.634 m beyond the clock wall. Trim the wing
    # under the entry, including the underside boards, ridge and collision.
    # No scene-dependent clipping, duplicate slates or objects over floor.
    planes=[(0,CX+sign*(FAC+.062),-sign),(2,ENTRY-DW-.004,1),(2,ENTRY+DW+.004,-1)]
    def split(poly,k,d,sg):
        inside=[];outside=[];a=poly[-1];da=(a[k]-d)*sg
        for b in poly:
            db=(b[k]-d)*sg
            if da*db<0:
                v=kit.lerp(a,b,da/(da-db))
                inside.append(v);outside.append(v)
            (inside if db>=0. else outside).append(b)
            a=b;da=db
        return inside,outside
    def cut(q):
        if any(all((point[k]-d)*sg<0 for point in q) for k,d,sg in planes):
            yield q
            return
        for k,d,sg in planes:
            q,remain=split(q,k,d,sg)
            if len(remain)>2:yield remain
            if len(q)<3:break
    for group in list(groups):
        v,n,c,ids=groups[group]
        start=starts.get(group,0)
        if len(v)==start:continue
        # Keep original faces away from the local notch and share their
        # indices. Only new planar intersections need freshly made normals.
        f=next((i for i,idx in enumerate(ids) if idx>=start),len(ids))
        old=ids[f:];del ids[f:]
        for a,b,d in zip(old[::3],old[1::3],old[2::3]):
            q=[v[a],v[b],v[d]]
            for clipped in cut(q):
                if clipped is q:ids.extend([a,b,d])
                else:face(group,c[a],clipped)
        used=sorted(set(ids[f:]))
        remap={j:start+i for i,j in enumerate(used)}
        for array in (v,n,c):
            array[start:]=[array[j] for j in used]
        ids[f:]=[remap[j] for j in ids[f:]]

def classrooms():
    lo,hi=-9.4,35.07
    z0,z1=-12.3,-3.90
    wt=.24
    SWG='SchoolWinGlass'
    slab(lo-.189,hi+.17,z0-.199,z1+.217,.14,'a39a8f',.267,True,S)

    def wall_z_holed(g,c,x0,x1,y0,y1,za,zb,holes,hit=True):
        ys=sorted({y0,y1}|set(y for _,_,ha,hb in holes for y in (ha,hb) if y0<y<y1))
        for ya,yb in zip(ys,ys[1:]):
            if yb-ya<1e-4:continue
            cuts=[]
            for hx0,hx1,hy0,hy1 in holes:
                if hy0<yb-1e-4 and hy1>ya+1e-4:
                    ca,cb=max(x0,hx0),min(x1,hx1)
                    if cb>ca+1e-4:cuts.append((ca,cb))
            cuts.sort()
            merged=[]
            for ca,cb in cuts:
                if merged and ca<=merged[-1][1]+1e-4:merged[-1]=(merged[-1][0],max(merged[-1][1],cb))
                else:merged.append((ca,cb))
            cur=x0
            for ca,cb in merged:
                if ca>cur+1e-4:block(g,c,cur,ca,ya,yb,za,zb,hit)
                cur=max(cur,cb)
            if x1>cur+1e-4:block(g,c,cur,x1,ya,yb,za,zb,hit)

    def shingle_holed(x0,x1,lo_y,hi_y,z,sg,holes,tone='af9279'):
        n=round((hi_y-lo_y)/.159);h=(hi_y-lo_y)/n
        for j in range(n):
            y=lo_y+(j+.5)*h; ya,yb=y-h*.5,y+h*.5; c=rgb(tone,.107)
            cuts=[]
            for hx0,hx1,hy0,hy1 in holes:
                if hy0<yb-1e-4 and hy1>ya+1e-4:
                    ca,cb=max(x0,hx0),min(x1,hx1)
                    if cb>ca+1e-4:cuts.append((ca,cb))
            cuts.sort()
            merged=[]
            for ca,cb in cuts:
                if merged and ca<=merged[-1][1]+1e-4:merged[-1]=(merged[-1][0],max(merged[-1][1],cb))
                else:merged.append((ca,cb))
            cur=x0
            for ca,cb in merged:
                if ca>cur+1e-4:
                    block(V,c,cur,ca,ya,yb,z-.027,z+.027)
                    block(V,shade(c,.79),cur,ca,y-h*.53,y-h*.424,z+.031*sg-.006,z+.031*sg+.006)
                cur=max(cur,cb)
            if x1>cur+1e-4:
                block(V,c,cur,x1,ya,yb,z-.027,z+.027)
                block(V,shade(c,.79),cur,x1,y-h*.53,y-h*.424,z+.031*sg-.006,z+.031*sg+.006)

    def open_window(x1,x2,y1,y2,z,n=4,out=1,frame='b0a38e'):
        def v(g,c,a,b,ya,yb,d,h,hit=False):
            p,q=sorted((z+out*d,z+out*(d+h)));B(g,c,(a,ya,p),(b,yb,q),hit=hit)
        # Perimeter timber reveal framing the real open aperture (NO dark opaque backing!)
        v(V,'6c5545',x1-.048,x2+.048,y1-.069,y1+.005,-.24,.30)
        v(V,'6c5545',x1-.048,x2+.048,y2-.005,y2+.06,-.24,.30)
        v(V,'6c5545',x1-.048,x1+.005,y1,y2,-.24,.30)
        v(V,'6c5545',x2-.005,x2+.048,y1,y2,-.24,.30)
        # Translucent SchoolWinGlass sheet + thin collision barrier so players look out safely
        zp=z+out*.045
        pts=[(x1,y1,zp),(x2,y1,zp),(x2,y2,zp),(x1,y2,zp)]
        face(SWG,'6c94b4',pts if out>0 else pts[::-1])
        v(None,'000000',x1,x2,y1,y2,.025,.04,hit=True)
        # Crisp multi-pane wooden/painted mullions + transom rail + sill
        for i in range(n):
            a=x1+(x2-x1)*i/n
            v(M,frame,a-.021,a+.021,y1-.02,y2+.031,.045,.055)
        v(M,frame,x2-.022,x2+.022,y1-.021,y2+.02,.045,.055)
        ym=y1+(y2-y1)*.63
        v(M,frame,x1,x2,ym-.018,ym+.018,.045,.048)
        for y in (y1,y2):v(M,frame,x1-.045,x2+.046,y-.028,y+.022,.045,.065)
        v(M,'827568',x1-.076,x2+.08,y1-.087,y1-.049,.015,.165)

    # Collect clear exterior window openings for South (z1) and North (z0) walls (clipped away from XA..XB tower)
    wing_holes=[]
    wing_windows=[]
    for x0,x1,n in [(lo,6.23,4),(11.09,hi,6)]:
        k=(x1-x0)/n
        for i in range(n):
            xx=x0+i*k
            a,b=xx+k*.148,xx+k*.852
            if x0<0:
                b=min(b,XA-.12)
            else:
                a=max(a,XB+.12)
            if b-a<.45:continue
            n_panes=3 if (b-a)<2.3 else 4
            for j,y in enumerate((1.191,4.642)):
                ht=1.263 if j==0 else 1.106
                wing_holes.append((a,b,y,y+ht))
                wing_windows.append((a,b,y,y+ht,n_panes))

    # Hollow structural classroom wing walls (1F & 2F open interior + solid ceiling diaphragm under roof)
    block(V,'8b7564',lo,lo+wt,.12,6.403,z0,z1,True)
    block(V,'8b7564',hi-wt,hi,.12,6.403,z0,z1,True)
    block(V,'8b7564',lo,hi,6.18,6.403,z0,z1,True)
    wall_holes_all=wing_holes+[(XA+wt,XB-wt,.12,6.20)]
    wall_z_holed(V,'8b7564',lo+wt,hi-wt,.12,6.20,z1-wt,z1,wall_holes_all,True)
    wall_z_holed(V,'8b7564',lo+wt,hi-wt,.12,6.20,z0,z0+wt,wall_holes_all,True)

    for z,out in [(z1,1),(z0,-1)]:
        # Exterior wood shingles clipped cleanly to wing outside XA..XB and around every window hole
        shingle_holed(lo,XA-.002,.147,6.396,z,out,wing_holes,'b39377' if z==z1 else '95816e')
        shingle_holed(XB+.002,hi,.147,6.396,z,out,wing_holes,'b39377' if z==z1 else '95816e')
        for a,b,y,y2,npn in wing_windows:
            open_window(a,b,y,y2,z+.012*out,npn,out,'b0a38e')
            block(V,'866d5b',a-.07,b+.07,y2+.026,y2+.113,z-.099,z+.114)
            block(M,'b4a28c',a,b,y+(y2-y)*.756,y+(y2-y)*.756+.032,z+.154*out-.014,z+.154*out+.014)
        for x0,x1,n in [(lo,6.23,4),(11.09,hi,6)]:
            k=(x1-x0)/n
            for i in range(n):
                xx=x0+i*k
                if XA+.02<xx<XB-.02:continue
                boxpillar(xx+.009,.139,z+.049*out,.085,6.228,'8f7765',V)
            sx0,sx1=(x0,XA) if x0<0 else (XB,x1)
            for y in (.235,3.079,6.274):
                block(V,'826858',sx0-.06,sx1+.05,y-.024,y+.058,z-.097,z+.092)
            for x in (x0+.081,x0+2*k,x1-.09):
                if XA-.05<x<XB+.05:continue
                tub(M,'7f7576',(x,6.353,z+.258*out),(x,6.125,z+.103*out),.039,9)
                tub(M,'8c7f77',(x,6.125,z+.103*out),(x,.103,z+.103*out),.036,9)
    for x,s in ((lo,-1),(hi,1)):
        for j in range(39):
            y=.163+j*.159
            block(V,rgb('a98a70',.118),x-.033,x+.033,y,y+.147,z0,z1)
        face(V,'8b7060',[(x,6.39,z0),(x,6.39,z1),(x,8.52,-8.1)][::(-s)])
        for j in range(20):
            z=z0+.074+j*.412;hh=max(.01,(1-abs(z+8.1)/4.3)*2.06)
            block(V,rgb('a0876f',.112),x-.047,x+.047,6.373,6.393+hh,z,z+.311)
    for a,b in [(lo-.388,XA+.027),(XB-.027,hi+.343)]:
        before=group_starts()
        roof(a,b,-12.66,-3.54,-8.1,6.42,8.52,'8796ab','tiles')
        # Unbroken solid sheathing behind each field of slate so the dark lap
        # never exposes sky when viewed through gaps at the tile edges.
        for sg,z in [(-1,-12.66),(1,-3.54)]:
            p=[(a,6.377,z),(b,6.377,z),(b,8.48,-8.1),(a,8.48,-8.1)]
            face(T,'566277',p[::sg])
        notch_wing(before,-1 if a<0 else 1)
    # Tower returns and cross-gable sit over the clock hall, not beside it.
    # Solid upper diaphragm above 2F ceiling (y=6.18..FLOOR) protects attic 100%; hollow 1F/2F below!
    block(V,'95796a',XA,XB,6.18,FLOOR-.139,BACK,FRONT,True)
    block(V,'9a7f69',6.23,11.09,6.18,FLOOR-.094,FRONT-.09,-2.846,True)
    # Hollow 1F/2F clock tower perimeter walls (rear stairwell window + open corridor pass-throughs)
    stair_win=[(7.26,10.06,2.35,4.95)]
    wall_z_holed(V,'95796a',XA,XB,.029,6.20,BACK,BACK+wt,stair_win,True)
    shingle_holed(XA,XB,.093,FLOOR+.01,BACK,-1,stair_win,'94806b')
    open_window(7.26,10.06,2.35,4.95,BACK-.012,3,-1,'b0a38e')
    block(V,'866d5b',7.19,10.13,4.976,5.063,BACK-.114,BACK+.099)
    # Tower side returns ONLY outside the classroom wing (z<z0 and z>z1) below y=6.20
    for xa_w,xb_w in ((XA,XA+wt),(XB-wt,XB)):
        block(V,'95796a',xa_w,xb_w,.029,6.20,BACK,z0+wt,True)
        block(V,'95796a',xa_w,xb_w,.029,6.20,z1-wt,FRONT,True)
    # Front tower shoulders flanking the portico vestibule
    block(V,'95796a',XA,6.47,.029,6.20,FRONT-wt,FRONT,True)
    block(V,'95796a',10.85,XB,.029,6.20,FRONT-wt,FRONT,True)
    shingle_front(XA,6.23,.147,6.396,FRONT,1,'a18570')
    shingle_front(11.09,XB,.147,6.396,FRONT,1,'a18570')
    for x in (XA,XB):
        for j in range(49):
            y=.16+j*.159
            if y<6.36:
                block(V,rgb('a4856e'),x-.029,x+.029,y,y+.151,BACK,z0)
                block(V,rgb('a4856e'),x-.029,x+.029,y,y+.151,z1,FRONT)
            else:
                block(V,rgb('a4856e'),x-.029,x+.029,y,y+.151,BACK,FRONT)
    shingle_front(XA,XB,6.393,9.042,FRONT,1,'a18570')
    zc=-2.846
    # Front portico walls (hollow 1F/2F with walk-in 1F entrance doorway + sunlit 2F balcony window!)
    portico_holes=[(CX-1.142,CX+1.142,.443,2.564),(CX-1.171,CX+1.171,4.027,5.453)]
    block(V,'9a7f69',6.23,6.47,.036,6.20,FRONT-.09,zc,True)
    block(V,'9a7f69',10.85,11.09,.036,6.20,FRONT-.09,zc,True)
    wall_z_holed(V,'9a7f69',6.23,11.09,.036,6.20,zc-wt,zc,portico_holes,True)
    shingle_holed(6.201,11.119,.163,9.561,zc,1,portico_holes,'ac8c71')
    for s in (-1,1):
        x=CX+s*2.439
        boxpillar(x,.05,zc+.024,.135,9.492,'60493e',V)
        block(V,'6b5145',x-.064,x+.064,7.75,9.579,FRONT,zc+.038)
    for y in (.153,3.264,6.037,8.971):
        block(V,'70584c',6.145,11.184,y,y+.136,zc-.035,zc+.098)
    # 1F Open Walk-In Entrance Doorway Frame (x=7.518..9.802, y=0.443..2.564 — slid-open doors inside SchoolInterior.glb!)
    block(V,'6b5145',CX-1.142-.08,CX-1.142+.02,.443,2.564,zc-.24,zc+.08)
    block(V,'6b5145',CX+1.142-.02,CX+1.142+.08,.443,2.564,zc-.24,zc+.08)
    block(V,'755e50',CX-1.142-.112,CX+1.142+.112,2.564+.02,2.564+.182,zc-.24,zc+.19)
    # 2F Open Balcony Window (translucent SchoolWinGlass!) + 3F Original Clock Tower Window
    open_window(CX-1.171,CX+1.171,4.027,5.453,zc+.015,2,1,'af9c83')
    block(V,'755e50',CX-1.171-.112,CX+1.171+.112,5.453+.05,5.453+.182,zc-.041,zc+.19)
    window(CX-.839,CX+.839,6.739,6.739+1.103,zc+.057,2,1,'68849c',W,'af9c83')
    block(V,'755e50',CX-.839-.112,CX+.839+.112,6.739+1.103+.05,6.739+1.103+.182,zc-.041,zc+.19)
    # White tiled balcony with turned stanchions and side balustrades.
    slab(CX-2.244,CX+2.244,zc-.034,-1.211,.457,'d1ccc2',.469,True,P)
    steps(CX-2.61,CX+2.61,-1.208,.913,.449,4)
    for s in (-1,1):
        x=CX+s*2.144
        boxpillar(x,.447,-1.42,.172,2.681,'ece8dc',P,True)
        for y in (.451,2.893,3.31):block(P,'cec7be',x-.152,x+.152,y,y+.134,-1.566,-1.278)
        for i in range(3):
            boxpillar(x,3.267,-1.382-i*.692,.107,.95,'eee7da',P)
        for y in (3.338,4.134):block(P,'dedad3',x-.048,x+.048,y,y+.068,zc,-1.325)
        for j in range(10):boxpillar(x,3.39,-1.43-j*.132,.039,.726,'ded9cc',P)
    slab(CX-2.376,CX+2.376,zc-.062,-1.16,3.279,'d6d4d0',.268,True,P)
    for h in (3.406,4.118):block(P,'e1dfd2',CX-2.194,CX+2.194,h-.039,h+.042,-1.423,-1.33)
    for i in range(37):
        x=CX-2.105+i*.117
        boxpillar(x,3.344,-1.384,.039,.773,'d8d5ce',P)
        if i%9==0:boxpillar(x,3.334,-1.384,.084,.94,'eee9e0',P)
    # The clock sits flush in the main gable. Integrate the front fascia
    # into its continuous top instead of putting a roof over another roof.
    for j in range(19):
        y=9.543+.155*j;w=min(2.441,(12.39-y)/.947)
        if w>.03:block(V,rgb('ad9178'),CX-w,CX+w,y,y+.158,FRONT-.026,zc+.009)
    for sg in (-1,1):
        # A timber-clad, full-height return to the leading arch.
        x=CX+sg*2.44
        block(V,'93725a',x-.049,x+.049,8.937,10.155,FRONT-.02,zc+.045)
        for z in (zc+.112,zc+.021):
            beam(V,'60483c',(CX,12.459,z),(CX+sg*2.592,10.013,z),.186,.159)
        p=[(CX,12.547,FRONT-.056),(CX,12.547,zc+.194),(CX+sg*2.611,10.093,zc+.194),(CX+sg*2.611,10.093,FRONT-.056)]
        face(T,'8b98aa',p[::sg])
        for j in range(5):
            z=FRONT-.043+j*.175
            tub(T,'a4afbb',(CX,12.565,z),(CX+sg*2.608,10.114,z),.039,8)
    yc=9.913
    block(M,'493e3c',CX-.061,CX+.061,9.073,yc,zc+.031,zc+.195)
    for r,d,c in [(.676,.221,'403c45'),(.619,.257,'938d8a'),(.576,.285,'f7f4df')]:
        tub(P if r<.6 else M,c,(CX,yc,zc+.037),(CX,yc,zc+d),r,44)
    for j in range(60):
        t=j*pi/30;d=.423 if j%5==0 else .489
        beam(M,'51484a',(CX+d*sin(t),yc+d*cos(t),zc+.295),(CX+.531*sin(t),yc+.531*cos(t),zc+.295),.024 if j%5==0 else .013,.01)
    for x,y,w in [(.194,.321,.043),(-.129,.438,.024)]:beam(M,'463e40',(CX,yc,zc+.305),(CX+x,yc+y,zc+.306),w,.015)
    tub(M,'886d5e',(CX,yc,zc+.307),(CX,yc,zc+.333),.041,8)
# ---- four physical dormers. Two roof fields stop at the four valleys;
# there is no unbroken scene shell hiding or intersecting the playable room.
def chamber():
    # Proper room floor with staggered oak boards, held on a solid diaphragm.
    block(AW,'442e28',XA,XB,FLOOR-.171,FLOOR-.011,BACK,FRONT)
    block(None,'000000',XA,XB,FLOOR-.172,FLOOR,BACK,FRONT,True)
    step=(XB-XA)/38
    for j in range(38):
        x=XA+j*step
        q=BACK;d=R.uniform(.902,3.911)
        while q<FRONT-.018:
            z=min(q+d,FRONT)
            c=rgb('815e45',.279)
            block(AW,c,x+.001,x+step-.002,FLOOR-.021,FLOOR-.0006,q+.002,z-.002)
            if z-q>.234:
                for dx in (.023,step-.023):
                    Q(AS,'49362e',x+dx-.003,x+dx+.003,FLOOR,q+.031,q+.042)
            q=z;d=R.uniform(3.349,4.17)
    # Both long walls become boarded triangular gables, with a hidden
    # collision plane behind the timber and a true interior face in shadow.
    for z,sg in ((BACK,-1),(FRONT,1)):
        block(None,'000000',XA,XB,FLOOR,PEAK-.31,z-.046,z+.046,True)
        for zz in (z,z-sg*.044):
            face(AW,'634734',[(XA,FLOOR-.03,zz),(XB,FLOOR-.03,zz),(XB,9.149,zz),(CX,12.482,zz),(XA,9.149,zz)])
        for i in range(27):
            y=FLOOR+.166*i
            w=min(HW,(PEAK-y-.042)/RATIO)
            if w<=0:continue
            w=max(.06,w)
            block(V,rgb('97755e'),CX-w,CX+w,y,y+.164,z-.034,z+.034)
            zz=z-sg*.056
            block(AW,rgb('5e4132'),CX-w,CX+w,y,y+.1664,zz-.019,zz+.019)
        for x in (CX-2.49,CX-1.273,CX,CX+1.273,CX+2.49):
            boxpillar(x,FLOOR,z-sg*.113,.129,PEAK-.173-RATIO*abs(x-CX)-FLOOR,'473129',AB)
        block(AB,'51362b',XA,XB,FLOOR+.011,FLOOR+.206,z-.103,z+.105)
        block(AB,'4f362b',CX-2.31,CX+2.31,10.092,10.29,z-.14,z+.14)
    # Main roof is laid in genuine paired, trimmed slopes. Surfaces meet
    # along the valley lines of a smaller gable on either slope.
    def inside_h(d):return PEAK-d*RATIO
    def small_h(u):return (12.358 if z==LOOK else 11.992)-(.512 if z==LOOK else .642)*abs(u)
    def valley(u):return (PEAK-small_h(u))/RATIO
    intervals=[(BACK-.27,ENTRY-DW),(ENTRY+DW,LOOK-DW),(LOOK+DW,FRONT+.139)]
    for sg in (-1,1):
        x=CX+HW*sg
        def pt(d,y,z):return (CX+d*sg,y,z)
        def at(d,z):return pt(d,inside_h(d),z)
        def pair(q,c,thin=.106,under=AW,tone='694c39',hit=True):
            a,b,c0=q[:3]
            if kit.cross(kit.dif(b,a),kit.dif(c0,a))[1]<0:q=q[::-1]
            face(T,c,q)
            if hit:face(WALK,'000000',q)
            face(under,rgb(tone,.127),[(x,y-thin,z) for x,y,z in q[::-1]])
        for lo,hi in intervals:
            a=max(lo,BACK);b=min(hi,FRONT)
            # Low eave storage zone; full height is available in the aisle.
            block(None,'000000',x-.057,x+.057,FLOOR-.3,9.366,a,b,True)
            for i in range(16):
                y=6.64+i*.156
                block(V,rgb('9b7962'),x-.031,x+.031,y,y+.154,a,b)
                if y>7.94:
                    xx=x-.049*sg
                    block(AW,rgb('604334'),xx-.021,xx+.022,y,y+.151,a,b)
            for d,y,h in [(3.51,8.186,.186),(3.48,9.044,.143)]:
                beam(AB,'493127',pt(d,y,a),pt(d,y,b),h,.184)
            n=round((hi-lo)/.332)
            for j in range(n):
                az=lo+j*(hi-lo)/n;bz=lo+(j+1)*(hi-lo)/n
                pair([at(0,az),at(0,bz),at(3.943,bz),at(3.943,az)],rgb('8896a8',.104))
                tub(T,rgb('9ca9be',.14),at(.02,az),at(3.966,az),.038,7)
                if j%2==0:
                    beam(AB,rgb('53382d'),pt(.018,PEAK-.158,az),pt(3.67,inside_h(3.67)-.158,az),.132,.101)
            for j in range(1,15):
                d=j*.274
                beam(T,'69778b',at(d,lo),at(d,hi),.017,.022)
            beam(V,'614d42',pt(3.915,inside_h(3.915)-.093,lo),pt(3.915,inside_h(3.915)-.093,hi),.165,.175)
            tub(M,'939eaf',at(3.971,lo),at(3.971,hi),.068,10)
            for z in (lo,hi):
                beam(V,'57443c',at(.003,z),at(3.973,z),.165,.141)
        for z in DORM:
            # Both gabled hoods intersect the slope along two diagonal valleys.
            for v in (-1,1):
                def q(d,u):return pt(d,small_h(u),z+u*v)
                def atval(u):return q(valley(u),u)
                pair([at(0,z),at(0,z+DW*v),atval(DW),atval(0)],'8494ab')
                pair([atval(0),atval(DW),q(FAC+.189,DW),q(FAC+.189,0)],'909fb2',.106,AW,'7b5942')
                beam(M,'758096',atval(0),atval(DW),.05,.074)
                a0,u0,b0=atval(0);a1,u1,b1=atval(DW)
                beam(AB,'473328',(a0,u0-.115,b0),(a1,u1-.115,b1),.103,.105)
                for j in range(10):
                    d=1.363+j*.338
                    tub(T,rgb('a6b3c2'),q(d,0),q(d,DW),.038,7)
                beam(V,'614135',q(FAC+.127,0),q(FAC+.127,DW),.157,.171)
                beam(AB,'573b2e',q(valley(0),0),q(FAC+.081,0),.133,.116)
                beam(V,'65473a',q(FAC+.153,DW),q(valley(DW),DW),.119,.158)
                for d in (FAC-.143,FAC-.84,FAC-1.556,FAC-2.29):
                    beam(AB,'5e4130',pt(d,small_h(0)-.112,z),pt(d,small_h(DW)-.114,z+DW*v),.121,.096)
                zz=z+v*DW
                # The inner lining of the valley follows the same pitched
                # section as the outer slate field, covering the entire cut.
                hd=small_h(DW)
                axis=zz-.047*v
                beam(AB,'513329',pt(valley(DW),hd-.102,axis),pt(3.695,inside_h(3.695)-.186,axis),.197,.169)
                beam(AB,'4d342a',pt(.009,PEAK-.137,axis),pt(valley(DW)+.077,hd-.169,axis),.155,.14)
                # A continuous tapered valley closes the underside at actual
                # slopes. Separate darkened timber joints follow both cuts.
                hd=small_h(DW)
                for dz,g,c in [(.024*v,V,'8e694f'),(-.037*v,AW,'795540')]:
                    edge=[(FAC,FLOOR-.122),(FAC,hd),(valley(DW)-.062,hd),(HW-.11,inside_h(HW)-.178),(HW-.11,FLOOR-.122)]
                    face(g,c,[pt(d,y,zz+dz) for d,y in edge])
                for j in range(24):
                    y=FLOOR-.084+j*.154
                    if y>=hd-.087:break
                    a=max(valley(DW),min(HW-.047,(PEAK-y-.111)/RATIO))
                    beam(AW,'644430',pt(a,y,zz-.042*v),pt(FAC,y,zz-.042*v),.009,.011)
                beam(AB,'513327',pt(valley(DW),hd-.082,zz-.048*v),pt(HW-.06,inside_h(HW)-.063,zz-.048*v),.148,.129)
                beam(AB,'644330',pt(valley(DW),hd-.089,zz),pt(FAC,hd-.089,zz),.163,.146)
                # Capsule can reach the window, cannot drift sideways out of it.
                a,b=sorted((pt(HW-.581,0,0)[0],pt(FAC,0,0)[0]))
                block('DormerSides-colonly','000000',a,b,FLOOR-.025,11.301,zz-.051,zz+.051)
                a,b=sorted((pt(FAC-.102,0,0)[0],pt(FAC+.068,0,0)[0]))
                block(AB,'56382b',a,b,FLOOR,small_h(DW)-.023,zz-.095,zz+.095)
            tub(M,'a0acb7',pt(valley(0),small_h(0)+.015,z),pt(FAC+.197,small_h(0)+.015,z),.069,9)
            dormer_frame(sg,z)
    tub(T,'777f8f',(CX,PEAK+.026,BACK-.385),(CX,PEAK+.026,FRONT+.247),.109,12)
    # Rafters and continuous purlins enclose, but never cut across the light wells.
    beam(AB,'473027',(CX,12.323,BACK),(CX,12.323,FRONT),.234,.23)
    for lo,hi in intervals:
        for j in range(2):
            d=(1.264,2.531)[j]
            for s in (-1,1):
                x=CX+s*d
                beam(AB,'51342a',(x,inside_h(d)-.235,lo),(x,inside_h(d)-.235,hi),.146,.131)
    for z in (-14.94,-12.174,-10.322,-7.344,-4.12):
        for s in (-1,1):
            a,b=(CX,PEAK-.246,z),(CX+s*3.474,inside_h(3.474)-.25,z)
            beam(AB,'493125',a,b,.194,.169)
            boxpillar(CX+s*3.39,FLOOR,z,.158,.967,'51362a',AB)
    for z in (-13.94,-10.66,-7.32,-4.372):
        tub(AS,'3a3431',(CX,11.301,z),(CX,12.293,z),.012)
        tub(AS,'50473d',(CX,11.243,z),(CX,11.394,z),.069,10,.041)
        tub(AS,'645f53',(CX,11.135,z),(CX,11.263,z),.228,17,.057)
        tub(AS,'bbb397',(CX,11.128,z),(CX,11.139,z),.218,16)
        tub(AS,'d4cbb4',(CX,11.034,z),(CX,11.143,z),.041,10,.069)
        tub(AS,'cbc4b0',(CX,11.002,z),(CX,11.034,z),.019,10,.041)
def dormer_frame(sg,z):
    x=CX+sg*FAC
    entry=(sg==-1 and z==ENTRY); outlook=(sg==-1 and z==LOOK)
    a,b=sorted([CX+sg*(HW-.055),x])
    block(AW,'735039',a,b,FLOOR-.144,FLOOR,z-DW,z+DW,True)
    if sg==1:
        # A solid, low wooden return separates the hillside eave and box row.
        block(AW,'634635',a-.088,b-.033,FLOOR-.046,FLOOR+.576,z-DW,z+DW,True)
        block(AB,'624331',a-.117,b+.023,FLOOR+.536,FLOOR+.584,z-DW,z+DW)
    # The adjacent room-side observation bench is higher, supported by
    # stacked crates. Ref. B09 gives the principle, not specific dimensions.
    high=(z==LOOK)
    sill=10.228 if high else SILL
    bar=11.382 if high else BAR
    top=11.824 if high else TOP
    peak=12.358 if high else 11.992
    for j in range(18):
        y=FLOOR-.043+j*.145
        if y>=sill:break
        block(AW,rgb('78563d') if j<14 else '79543b',x-.069,x+.069,y,min(y+.145,sill),z-DW,z+DW)
    block(AB,'774e34',x-.125,x+.125,sill-.103,sill,z-DW-.033,z+DW+.033)
    for side in (-1,1):
        zz=z+.876*side
        block(AB,'57382d',x-.073,x+.073,sill,top+.082,zz-.061,zz+.061)
        block(AW,'a17b53',x-.092,x+.092,sill,top+.036,zz-.032,zz+.033)
    face(AW,'6f4c37',[(x,top-.047,z-DW),(x,top-.047,z+DW),(x,peak,z)])
    for j in range(6):
        y=top+j*.136;w=min((peak-y-.019)/(.512 if high else .642),DW)
        if w>.03:block(AW,rgb('72513b'),x-.065,x+.065,y,y+.139,z-w,z+w)
    for side in (-1,1):
        beam(AB,'503728',(x-sg*.081,top+.028,z+side*.781),(x-sg*.081,peak-.139,z),.085,.081)
    block(AB,'513427',x-.082,x+.082,top-.052,top+.091,z-DW,z+DW)
    block(AB,'704f38',x-.068,x+.069,bar-.041,bar+.052,z-.841,z+.841)
    block('AtticGlass','b7d3e2',x-.006,x+.006,bar+.029,top-.039,z-.821,z+.821)
    if entry or outlook or sg==1:
        tim='EntrySashTimber' if entry else ('SchoolSashTimber' if outlook else AB)
        gl='EntrySashGlass' if entry else ('SchoolSashGlass' if outlook else 'AtticGlass')
        for y in (sill+.048,bar-.087):block(tim,'80583a',x-.026,x+.072,y-.041,y+.042,z-.821,z+.821)
        for v in (-.783,.783):block(tim,'754d32',x-.026,x+.073,sill+.071,bar-.064,z+v-.034,z+v+.034)
        block(gl,'bfd7eb',x+.018,x+.029,sill+.079,bar-.083,z-.768,z+.768)
    block('OutlookSill-colonly' if outlook else COL,'000000',x-.026,x+.022,FLOOR-.109,sill-.004 if entry else top,z-DW,z+DW)
    block('DormerSides-colonly','000000',x-.097,x+.102,bar-.033,top+.252,z-DW,z+DW)
    # Weathered sill aprons close the join against the slates below.
    if z==LOOK:
        # Dressed slate cheek just beneath the raised sash. Its top tucks
        # behind the sill; the lower drip and side flashing turn back against
        # the dormer. It does not extend across the entry or lookout.
        def skirt(u,d):return (x+sg*(.049+.489*d),sill-.117-1.186*d,z+u)
        for j in range(7):
            a0=-1.036+j*.296
            face(T,'8592a5',[skirt(a0,0),skirt(a0,1),skirt(a0+.296,1),skirt(a0+.296,0)][::sg])
            tub(T,'a8b1ba',skirt(a0,0),skirt(a0,1),.035,8)
        tub(T,'a8b1ba',skirt(1.036,0),skirt(1.036,1),.035,8)
        for side in (-1,1):
            u=1.036*side
            corner=(x,sill-1.303,z+u)
            face(V,'70523e',[skirt(u,0),skirt(u,1),corner,(x,sill-.117,z+u)])
            beam(V,'694732',skirt(u,1),corner,.088)
            beam(V,'58382e',skirt(u,1),(x,sill-1.831,z+u*.921),.075)
        beam(V,'654331',skirt(-1.036,1),skirt(1.036,1),.089,.105)
        cap=[skirt(-1.036,0),skirt(-1.036,1),skirt(1.036,1),skirt(1.036,0)][::sg]
        face(COL,'000000',cap)
        face(V,'553932',[(a,b-.064,c) for a,b,c in cap[::-1]])
        for j in range(9):
            y=6.74+j*.153
            block(V,rgb('967354'),x-.052,x+.052,y,y+.154,z-DW,z+DW)
        for v in (-1,1):
            zz=z+DW*v
            a,b=sorted([x,CX+sg*HW])
            block(V,'87674f',a,b,6.743,8.034,zz-.034,zz+.034)
        block(AB,'624639',x-.093,x+.093,7.972,8.041,z-DW,z+DW)
    for v in (-1,1):
        beam(AB,'593c2a',(x-sg*.093,sill,z+v*.818),(x-sg*.093,top+.024,z+v*.818),.096,.095)
    # Extend the two cheek boards beyond the cut line and put a cap on the
    # projecting sill, as seen from the grey roof and the exterior window.
    for edge0 in (-1,1):
        zz=z+.868*edge0
        beam(AB,'624536',(x+sg*.085,sill-.101,zz),(x+sg*.085,top+.047,zz),.09,.111)
        beam(AB,'5b4032',(x+sg*.201,top+.015,zz),(x+sg*.201,peak-.085,z),.082,.068)
    block(AB,'754f38',x-.143,x+.139,sill-.084,sill+.012,z-.986,z+.986)
    if outlook: outlook_stand()

def outlook_stand():
    # A real, grounded stair and landing inside the window. Player eye height
    # is unchanged. A continuous sloping proxy avoids requiring a jump key.
    z=LOOK;lo=z-.54;hi=z+.554
    top=9.483;end=5.514;run=2.003
    block(AB,'735038',XWIN+.026,end,FLOOR,top-.039,lo-.17,hi+.177,True)
    block(AW,'8c6947',XWIN+.019,end+.008,top-.049,top,lo-.181,hi+.186,True)
    for zz in (lo-.188,hi+.18):
        beam(AB,'825c39',(XWIN+.072,FLOOR+.063,zz),(end-.046,top-.06,zz),.088,.052)
        for x in (XWIN+.082,end-.051):
            block(AB,'846045',x-.055,x+.055,FLOOR,top-.011,zz-.033,zz+.034)
    n=9
    # Step faces are inset half a tread with respect to the smooth foot path.
    for i in range(n):
        a=end+i*run/n;b=end+(i+1)*run/n
        y=top-(i+.5)*(top-FLOOR)/n
        block(AK,rgb('79533c'),a,b,FLOOR,y-.036,lo,hi)
        block(AW,rgb('987350'),a,b+.018,y-.043,y,lo-.021,hi+.022)
    pts=[(end,top,lo),(end,top,hi),(end+run,FLOOR,hi),(end+run,FLOOR,lo)]
    face(WALK,'000000',pts)
    for zz in (lo,hi):
        p=[(end,FLOOR,zz),(end,top,zz),(end+run,FLOOR,zz)]
        face(COL,'000000',p if zz<z else p[::-1])
        beam(AB,'75533e',(end,top-.042,zz),(end+run,FLOOR-.042,zz),.087,.064)
    # A short guard on the wall side. Leave both door and outside view open.
    for x in (end,end+.847,end+1.809):
        y=top-(x-end)*(top-FLOOR)/run
        boxpillar(x,y-.081,hi+.011,.068,.721,'745039',AB)
    beam(AB,'916a49',(end,top+.642,hi+.014),(end+1.836,FLOOR+.775,hi+.014),.077)

def greenery():
    # Conifer skirts at the back, lighter midsized broadleaves by the gym.
    # The timber shelter remains a visible, unobstructed part of the walk.
    crowns=[]
    for x,z,h,r in [(-36.02,3.59,5.696,1.393),(-33.788,4.327,4.915,1.241),(-31.49,4.694,5.109,1.285),(-29.811,4.25,4.278,1.167),(-41.39,3.593,5.78,.922),(32.56,19.113,4.051,1.68),(33.78,-15.593,6.31,2.339),(-2.274,18.317,3.862,1.413),(1.044,18.188,5.83,2.10),(5.56,18.2,4.863,2.553),(10.86,18.4,5.423,2.463),(15.9,18.683,5.537,2.623),(19.713,18.748,4.186,2.15)]:
        tub(V,'716352',(x,-1.04 if x< -40. else -.053,z),(x+.145,h*.771,z),.117,9,.063)
        for j in range(8):
            t=j*2.41;m=(.49+.14*sin(j*5.83))*r
            x0=x+m*cos(t);z0=z+m*sin(t);y0=h*R.uniform(.687,.959)
            tub(V,'6c594d',(x,h*.517,z),(x0,y0,z0),.051,7,.012)
            c=R.choice(('558c4b','79a344','7eaf48','56924f','639841','649245'))
            size=R.uniform(.424,.671)*r
            # Smaller dark core; painterly twig clusters use the authored
            # leaf-ink atlas on multiple static fans, not billboarded cards.
            for u in range(6):
                theta=u*2.40131
                dx=.548*size*cos(theta);dz=.548*size*sin(theta)
                dy=.43*size*sin(theta*1.94)
                rr=.875*size
                crowns.append([round(-297-x0-dx,4),round(26.4+y0+dy,4),round(-146-z0-dz,4),round(rr,4),round(rr*.827,4),round(rr*.926,4)])
            size*=.677
            for k in range(51):
                a=2*pi*R.random();v=R.uniform(-1.,1.)
                rad=size*sqrt(1-v*v)*R.uniform(.35,1.039)
                u=size*R.uniform(.15,.317)
                col=shade(c,(1.04+.342*v+.238*cos(a))*R.uniform(.765,1.193))
                pts=[]
                for idx in range(6):
                    q=idx*pi/3
                    pts.append((x0+rad*cos(a)+u*cos(q),y0+v*size*.85+u*.714*sin(q),z0+rad*sin(a)+u*.54*cos(q+a)))
                face(G,col,pts)
    Path('assets/village/campus_canopies.json').write_text(json.dumps(crowns,separators=(',',':'))+'\n')
def check_clearance(start):
    # Insist that every furnished vertex remains within the loft. The smoke
    # and motes use their own feathered shading, hence are not furniture.
    for key,(v,n,c,i) in groups.items():
        if key.startswith(('AtticLight','AtticDust')):continue
        f=start.get(key,0)
        if f>=len(v):continue
        x,y,z=np.asarray(v[f:]).T
        cap=PEAK-.205-RATIO*abs(x-CX)
        for d in DORM:
            peak=12.358 if d==LOOK else 11.992
            cap=np.where(abs(z-d)<DW-.125,np.maximum(cap,peak-(.512 if d==LOOK else .642)*abs(z-d)-.241),cap)
        assert (y<cap+.002).all(),(key,'stored object through roof',max(y-cap))
        assert (z>BACK-.025).all() and (z<FRONT+.027).all(),(key,'storage through end wall',min(z),max(z))
def write_metadata():
    config=dict(
        axes='school local metres, +Z goes to gate, west half X < 0. Dimensions are authored.',
        origin=[-297.,26.4,-146.], yaw=180.,
        gate=[-8.35,0.,20.],gate_handle_radius_x=3.18,gate_hinge_span=5.676,gate_leaf_length=2.799,
        pool_water=[[-41.75,.022,13.],[-16.75,.022,23.08]],pool_gate=[-14.18,.16,8.635],
        fence_vault=[[-13.18,0.,17.4],[-15.36,.16,17.4]],
        hut_climb=[[-37.477,.16,8.35],[-39.087,2.84,8.35]],hut_span=[-39.087,2.84,6.6],
        blue_climb=[[-23.475,3.09,1.481],[-23.12,7.247,-.63]],
        bridge_spine=[[round(gx(-10.5),4),6.884,-10.5],[-9.39,6.884,-10.50]],
        gable_climb=[[-10.42,6.884,-10.5],[-8.58,7.414,-10.5]],
        attic_entry=[[3.584,8.035,-9.16],[5.427,8.03,-9.16]],
        attic_crawl_y=8.877,
        floor={'x':[round(XA,3),round(XB,3)],'z':[BACK,FRONT],'height':FLOOR,'outer_peak':PEAK},
        dormers=[[round(CX+sg*FAC,3),z] for sg in (-1,1) for z in DORM],
        attic_outlook=[4.82,9.483,-5.67],attic_eye=[4.533,11.133,-5.657],
        entry_sash_nodes=['EntrySashTimber','EntrySashGlass'],entry_sash_hi=10.121,
        attic_sash_nodes=['SchoolSashTimber','SchoolSashGlass'],attic_sash_throw_y=1.394,attic_sash_hi=11.342)
    Path('assets/village/school_shell.json').write_text(json.dumps(config,indent=2)+'\n')

def main():
    from campus_interior import contents
    kit.ORIGIN=np.zeros(3);kit.ROT=np.eye(3)
    groups.clear()
    deck();approaches();yard();fieldhouse();crossing();classrooms();chamber();greenery()
    R.seed(310026)
    start=group_starts();contents()
    check_clearance(start)
    out=Path('assets/village/B03_School.glb')
    for g in list(groups):
        if not groups[g][0]:del groups[g]
    kit.export(out)
    write_metadata()
    print('gym start',gxy(-.852,1.255),'gym end',gxy(-.852,-.889),'crossing',gx(-10.5))
if __name__=='__main__':main()
