"""Pool-side link, clock wing and four dormers. Dimensions are design choices.
Rebuild from the protected Pool Grade mesh with build_island_detail.py.
"""
import math,random
import numpy as np
from detail_io import groups,Mesh,face,cuboid,box,beam,tube,shade
import build_school_shell as old
import build_lane_upper as kit
P,M,W,T,V,A,S,L = 'B03Plaster','B03Steel','B03Glass','B03Tiles','B03Wood','AtticWood','B03Stone','AtticBeam'
WH='RoofWalk-colonly'
VC='HillsideLimits-colonly'
DC='DormerSides-colonly'
R=random.Random(36459)


# Use the actual gym as the metal foreground in the neighbouring dormer.
# Grow toward the open strip behind the pool, leaving its wall and all four
# corners on the original platform (x>=-40.6, z<=5.19). There is no dummy
# roof or fake background in front of the camera.
SK=1-1.055/19.08
ZGYM=4.735
def gym_line(z):
    return -22.475-math.tan(math.radians(10.1))*SK*(z+4.34-ZGYM)
def refit_gym(m):
    old.gym()
    assembly=m.generated_vertices(lambda g,t:np.ones(len(t),bool))
    for g,ids in assembly.items():
        a=m.edit(g);p=a[ids]
        p[:,0]=-40.5+(p[:,0]+40.5)*SK
        p[:,2]+=ZGYM
        assert p[:,0].min()>-40.6 and p[:,2].max()<4.
        a[ids]=p
        n=m.edit(g,'NORMAL');d=n[ids]
        d[:,0]/=SK
        n[ids]=d/np.linalg.norm(d,axis=1)[:,None].clip(min=1e-8)
    # Move just the two original ornamental saplings off the new plinth:
    # green and brown batches have independent, contiguous tree ranges.
    for g,count in (('B03Green',7*185*6),(V,6*(9+7*7))):
        a=m.edit(g)
        assert len(a)>=10*count
        trees=a[-10*count:].reshape(10,count,3)
        for i,x,z,dx,dz in [(0,-40.35,1.95,.259,1.152),(1,-37.75,.59,.532,2.641)]:
            t=trees[i]
            assert abs(t[:,0].mean()-x)<.876 and abs(t[:,2].mean()-z)<.645
            t[:,0]+=dx;t[:,2]+=dz
    old.courtyard()
    # Move the same bench and little arch bars out onto the open apron.
    def furniture(g,t):
        x,y,z=t.transpose(2,0,1)
        return (x.min(1)>-30.)&(x.max(1)<-23.3)&(z.min(1)>-1.0)&(z.max(1)<1.6)
    for g,idx in m.generated_vertices(furniture).items():
        a=m.edit(g)
        shift=np.where(a[idx,0]<-26,3.314,4.141)
        a[idx,2]+=shift
    # The previous square end of the rear bridge met a sloping wall,
    # leaving daylight at one pier and burying the opposite pier in the gym.
    old.hall()
    assembly=m.generated_vertices(lambda g,t:t[:,:,2].max(1)<-5.40)
    for g,ids in assembly.items():
        a=m.edit(g);p=a[ids]
        x,y,z=p.T
        feet=(np.abs(y-.084)<.0002)|(np.abs(y-.085)<.0002)
        p[feet,1]=-.034
        # shear only the end bay so the remainder matches the original.
        p[:,0]+=np.maximum((-x-18.656)/2.193,0)*(gym_line(z)+20.792)
        a[ids]=p
def return_west():
    # Fit the end of the new link to the same true inclined wall. The
    # ladder and landings remain in the same place as the legacy route.
    for g,(v,n,c,i) in groups.items():
        for j,(x,y,z) in enumerate(v):
            if x < -18.844:
                x+=min(1.,(-18.844-x)/1.882)*(gym_line(z)+20.608)
                v[j]=(x,y,z)

def room_details():
    # A physical mitred valley, pitched soffit and caps on the four
    # dormer openings. Neither roof has any straight-through glass slot.
    for side,xp in [(-1,6.855),(1,10.465)]:
        def pt(d,h,b):return (xp-d*side,h,b)
        def Y(d):return 8.806+(d+.432)*(10.14-8.806)/(8.66-6.423)
        for z in (-6.54,-4.34):
            for q in (-1,1):
                # Nested front/rear folds. Original roof and ceiling were
                # two faces in the exact same place, flashing blue indoors.
                def roof(d,u):return pt(d,9.981-.544*abs(u)-.023*d,z+u*q)
                roof_margin=-.176
                def lip(u):return (9.981-.544*u-Y(0.))/(Y(1.)-Y(0.)+.023)
                top=[roof(roof_margin,.763),roof(roof_margin,0.),roof(lip(0.)+.009,0.),roof(lip(.763)+.009,.763)]
                p0,p1=top[2],top[3]
                beam(M,'727886',p0,p1,.033,.077)
                beam(T,'a3aab1',(p0[0],p0[1]+.014,p0[2]),(p1[0],p1[1]+.014,p1[2]),.022,.051)
                low=[(x,y-.105,v) for x,y,v in top]
                face(T,'848e9c',top if q*side<0 else top[::-1])
                face(A,'544031',low if q*side>0 else low[::-1])
                for i in (0,3):
                    face(V,'5d4939',[top[i],top[(i+1)%4],low[(i+1)%4],low[i]])
                beam(V,'70503b',top[0],top[1],.145,.125)
                for d in (-.132,.106,.347,.621,.879,1.138):
                    u,v=roof(d,min(.755,max(.03,(9.981-.023*d-Y(d))/.544))),roof(d,.0)
                    beam(T,'929aa5',u,v,.042,.068)
                for d in (.19,.60):
                    u,v=roof(d,.699),roof(d,0.)
                    beam(L,'513824',(u[0],u[1]-.128,u[2]),(v[0],v[1]-.128,v[2]),.063,.068)
                for g,col,dh in [(V,'534035',-.079),(A,'49382b',-.119)]:
                    face(g,col,[pt(d,Y(d)+dh,z+s*q) for d,s in [
                        (.688,0.),(1.531,0.),(.887,.741),(.688,.741)]])
                # Roof return at the line where the main slate crosses the
                # side of a dormer. Cover the trim all the way to the top.
                face(A,'4d3c2e',[pt(d,h,z+q*.639) for d,h in [
                    (-.022,9.509),(1.245,9.422),(1.245,9.772),(-.022,9.70)]])
                # Closing cap at the outer corner under both fascia boards.
                end=-.163
                beam(V,'634832',pt(end,9.955,z),pt(end,9.883,z),.093,.079)
                tube(T,'89919f',pt(end-.092,9.953,z),pt(.20,9.953,z),.058,10)
                beam(L,'47362a',pt(.768,Y(.768)-.148,z),pt(.768,Y(.768)-.144,z+.676*q),.069,.083)
                # Fill behind the original outer board, above the header.
                face(A,'57412e',[pt(-.001,9.532,z+q*.631),pt(-.001,9.583,z+q*.775),
                    pt(-.001,9.964,z),pt(-.001,9.748,z)])
    # B07: dusty school scoreboard, loose file boxes and upturned stools.
    # On the existing eastern rack, not dropped along the walkable route.
    J='AtticClutter'; K='AtticSteel'
    cuboid(J,'4f4230',9.738,9.784,8.033,8.594,-4.942,-3.608)
    for h in (8.058,8.378,8.573):
        cuboid(K,'b0ab99',9.701,9.761,h-.018,h+.018,-4.932,-3.609)
    for u in (-4.935,-3.632):
        cuboid(K,'89846f',9.699,9.763,8.065,8.588,u-.022,u+.022)
    for k in range(5):
        v=-4.80+k*.26
        cuboid(J,'c3c0ae' if k==2 else 'b79834',9.719,9.741,8.097,8.335,v-.118,v+.118)
        if k!=2:
            # Painted scorewheel segments, no decal, no source bitmap.
            for i in [(0,1,2),(1,2,3,5),(),(0,1,2,4,5,6),(0,1,2,3,5)][k]:
                if i in (0,3,6):
                    h=[8.306,8.217,8.132][i//3]
                    cuboid(J,'44372a',9.709,9.721,h-.008,h+.008,v-.059,v+.059)
                else:
                    u=v+(.055 if i in (1,2) else -.055)
                    h=8.262 if i in (1,5) else 8.174
                    cuboid(J,'44372a',9.708,9.721,h-.044,h+.044,u-.009,u+.009)
    for i in range(5):
        cuboid(J,'a4a18c',9.709,9.743,8.410+i*.029,8.425+i*.029,-4.872,-3.701)
    for i in range(9):
        v=-7.531+i*.041
        h=R.uniform(.162,.282)
        cuboid(J,R.choice(('98734f','a5946e','937c5d','c4b69b','816652')),9.838,10.078,8.663,8.663+h,v,v+.037)
        cuboid(J,'d4c9a6',9.834,9.853,8.708,8.753,v+.005,v+.036)
    # Store the inverted stool at the aisle end of the existing desk.
    cuboid(J,'927050',9.569,9.802,8.17,8.209,-4.908,-4.567)
    for a in (-1,1):
        for b in (-1,1):
            tube(K,'868578',(9.684+.097*a,8.198,-4.737+.141*b),(9.68+.116*a,8.529,-4.737+.148*b),.014,7)
            tube(K,'574f43',(9.68+.116*a,8.529,-4.737+.148*b),(9.68+.116*a,8.548,-4.737+.148*b),.016,7)
    for y in [7.573,7.787,8.0,8.208]:
        for j in range(3):
            x=9.401+.211*j
            cuboid(K,'758974',x-.091,x+.091,y-.091,y+.091,-8.587,-8.557)
            cuboid(K,'a7a589',x-.064,x+.064,y+.017,y+.049,-8.558,-8.548)
            cuboid(K,'4f5344',x-.043,x+.043,y-.021,y-.008,-8.550,-8.527)

def housekeep(m):
    refit_gym(m)
    # Millimetre-accurate contacts, without changing a single vertex on the
    # existing outer slope, entry ground, pool wall, fence, or school grade.
    for g in (P,VC):
        pos=m.edit(g);x,y,z=pos.T
        steps=(abs(abs(x-8.66)-1.821)<.154)&(abs(z+1.94)<.144)&((abs(y-.414)<1e-4)|(abs(y-.43)<1e-4))
        assert steps.any()
        pos[steps,1]=.196
    # Original flat roof extended through the timber canopy. Pull only its
    # rear wall and associated rain pipes back; keep the apron, front and ladder.
    groups.clear()
    old.hut(-19.6,-15.6,5.8,10.8)
    m.retire_generated(lambda g,t:np.ones(len(t),bool))
    old.hall()
    m.retire_generated(lambda g,t:t[:,:,2].max(1)>-5.40)
    # Remove only the old cheeks which protruded down through the attic
    # and their matching collision planes; do not alter the two working sashes.
    for side,xp in [(-1,6.855),(1,10.465)]:
        def pt(d,h,z):return (xp-d*side,h,z)
        for z in (-6.54,-4.34):
            for q in (-1,1):
                end=[pt(1.183,9.29,z+q*.75),pt(1.183,9.305,z),pt(1.19,9.934,z),pt(1.19,9.535,z+q*.757)]
                face(A,'534535',end)
                face(V,'6b5947',end[::-1])
                width=.775 if not (side==-1 and z==-4.34 and q>0) else .679
                lip=-.151 if not (side==-1 and z==-4.34 and q>0) else .008
                p=[pt(lip,9.565,z+q*width),pt(lip,9.967,z),pt(1.19,9.934,z),pt(1.19,9.535,z+q*.757)]
                face(T,'858c9c',p if q*side<0 else p[::-1])
                face(A,'4f4032',p if q*side>0 else p[::-1])
                beam(V,'6e503a',p[0],p[1],.165,.129)
                for d in (-.150,.095,.336,.589,.852):
                    beam(T,'8d929f',pt(d,9.58,z+q*.771),pt(d,9.984,z),.041,.065)
                face(A,'584635',[pt(.016,9.341,z+q*.637),pt(1.176,9.34,z+q*.637),pt(1.176,9.547,z+q*.76),pt(.016,9.57,z+q*width)])
                zz=z+q*.638
                quad=[pt(0.,7.712,zz),pt(1.126,8.373,zz),pt(1.171,9.548,zz),pt(0.,9.622,zz)]
                face(V,'665445',[(x,y,z0+q*.008) for x,y,z0 in quad])
                face(A,'5d4835',[(x,y,z0-q*.015) for x,y,z0 in quad[::-1]])
                face(DC,'000000',quad)
                face(DC,'000000',quad[::-1])
                for j in range(9):
                    yy=7.838-.115+j*.181
                    end=min(1.165,max(.0,(yy-7.838+.12)/.57)*1.17)
                    z0=zz-q*.022
                    beam(L,'48382b',pt(0.,yy,z0),pt(end,yy,z0),.008,.008)
                    beam(A,'715942',pt(0.,yy+.012,z0),pt(end,yy+.012,z0),.006,.007)
                for d in (0.,.33,.66,1.):
                    beam(L,'584332',pt(d,7.838-.127+.59*d,zz),pt(d,9.608-(9.608-9.551)*d,zz),.042,.057)
    m.retire_generated(lambda g,t:np.ones(len(t),bool))
    # Dull down the bright flash of exposed plank ends in the attic and
    # trim protruding upper wall caps back below the roof inclines.
    for g in (A,VC):
        a=m.edit(g);x,y,z=a.T
        top=(np.minimum(abs(x-6.89),abs(x-10.43))<.043)&(abs(y-9.158)<.0002)
        a[top,1]=9.018

def folded_lintel(x0,x1,z):
    # Each bay has four separate lights. The small lower transom is BELOW
    # the main blue glazing, not a repeated generic schoolhouse sash.
    r=R.uniform(.87,1.1)
    cuboid(P,'54545a',x0,x1,2.276,3.574,z-.035,z+.001)
    us=np.linspace(x0+.052,x1-.052,5)
    for j,(a,b) in enumerate(zip(us,us[1:])):
        for y0,y1,c in [(2.335,2.621,'527c99'),(2.659,3.506,'507ca1')]:
            col=shade(c,r*R.uniform(.86,1.09))
            cuboid(W,col,a,b,y0,y1,z+.006,z+.032)
        # staggered sash lips and upper shadow rail
        cuboid(M,'8f999f',a-.014,a+.016,2.303,3.526,z+.031,z+.070)
    for u in [x0+.029,*us[::2],x1-.029]:
        cuboid(M,'777e86',u-.022,u+.022,2.290,3.571,z+.052,z+.098)
    for y in [2.305,2.635,3.532]:
        cuboid(M,'adb3b5',x0-.01,x1+.01,y-.018,y+.019,z+.054,z+.102)
        cuboid(M,'616a73',x0,x1,y-.036,y-.019,z+.043,z+.088)
    cuboid(P,'aaadb1',x0-.053,x1+.053,2.235,2.287,z-.043,z+.17)
    cuboid(P,'787f81',x0-.045,x1+.045,3.549,3.648,z-.054,z+.114)

def gallery():
    # In the gap between the school and gym, not across the wooden school
    # front. The older high bridge behind is separate and open underneath.
    x0,x1=-20.96,-9.525
    xl,xr=-20.65,-9.767
    z0,zr,z1=-5.408,-2.88,-.918
    y0,yr,y1=4.365,4.661,4.215
    shellfront=-1.324
    cuboid(P,'c4c4bf',xl,xr,2.108,4.066,-5.107,shellfront,VC)
    cuboid(P,'a3a7a7',xl-.055,xr+.055,2.031,2.119,-5.169,-1.217,VC)
    cuboid(P,'e1ded6',xl-.087,xr+.092,2.145,2.239,-5.141,-1.182)
    cuboid(P,'cccbc8',xl-.104,xr+.107,3.649,4.086,-5.125,-1.147)
    cuboid(P,'e5e3dd',xl-.122,xr+.123,3.557,3.66,-5.142,-1.118)
    cuboid(P,'979b9e',xl-.178,xr+.167,4.002,4.098,-5.228,-1.058)
    pillars=np.linspace(xl+.075,xr-.085,4)
    for i,xx in enumerate(pillars):
        for z in (-1.238,-4.994):
            cuboid(P,'aba9a5',xx-.119,xx+.119,-.13,3.685,z-.123,z+.139,VC)
            cuboid(P,'d4d1c9',xx-.156,xx+.156,-.104,.147,z-.166,z+.169)
            cuboid(S,'949591',xx-.133,xx+.133,.137,.193,z-.132,z+.145)
            cuboid(P,'c6c6c4',xx-.124,xx+.124,2.21,3.60,z+.133,z+.192)
        cuboid(P,'a0a4a7',xx-.103,xx+.101,1.971,2.078,-5.153,-1.131,VC)
        if i:folded_lintel(pillars[i-1]+.148,xx-.148,shellfront)
    for x in (xl,xr):
        # Gable closure on each short return.
        face(P,'b9bcbf',[(x,4.015,-5.109),(x,4.249,-5.109),(x,4.556,zr),(x,4.09,shellfront),(x,4.015,shellfront)])
    # Solid, supported, walkable standing seam skin. A separate low landing
    # terminates the rear slope at the old access ladder, without a buried ramp.
    def roof_y(z):
        if z>=zr:return yr+(y1-yr)*(z-zr)/(z1-zr)
        if z>=-4.197:return yr+(4.461-yr)*(z-zr)/(-4.197-zr)
        return 4.461+(y0-4.461)*(z+4.197)/(z0+4.197)
    nx=18
    edges=sorted(set([*np.linspace(x0,x1,nx+1),-10.84]))
    for j,(a,b) in enumerate(zip(edges,edges[1:])):
        shade_=R.uniform(.9,1.067)
        for lo,hi in ((z0,-4.197),(-4.197,zr),(zr,z1)):
            if lo==z0 and a>=-10.84:continue
            p=[(a,roof_y(lo),lo),(a,roof_y(hi),hi),(b,roof_y(hi),hi),(b,roof_y(lo),lo)]
            face(M,shade('8cabc4',shade_),p)
            face(M,'6b7479',[(x,y-.075,z) for x,y,z in p[::-1]])
            if a!=-10.84: # avoid an extra converging ridge at the cut
                u,v=p[:2]
                beam(M,'5f809d',(a,u[1]+.012,u[2]),(a,v[1]+.012,v[2]),.032,.048)
                beam(M,'adc6d6',(a,u[1]+.033,u[2]),(a,v[1]+.033,v[2]),.012,.031)
            for x,cond in ((a,a==x0),(b,b==x1 or (lo==z0 and b==-10.84))):
                if cond:beam(M,'8a9ead',(x,roof_y(lo)-.047,lo),(x,roof_y(hi)-.047,hi),.102,.062)
    for stop,lo,hi in [(-10.84,z0,-4.197),(x1,-4.197,zr),(x1,zr,z1)]:
        face(WH,'000000',[(x0,roof_y(lo),lo),(x0,roof_y(hi),hi),(stop,roof_y(hi),hi),(stop,roof_y(lo),lo)])
    for xend,z in [(-10.84,z0),(x1,z1)]:
        h=roof_y(z)
        beam(M,'abbbc7',(x0,h-.047,z),(xend,h-.047,z),.105,.078)
        tube(M,'bccad1',(x0,h-.09,z+.026),(xend,h-.09,z+.026),.058,10)
    # Rolled ridge cover, shallow folded lip, rain heads, saddles and
    # small upstands for the actual ladder. No raised invisible walkway.
    beam(M,'688499',(x0-.044,yr+.023,zr),(x1+.022,yr+.023,zr),.067,.139)
    tube(M,'a4bbce',(x0-.044,yr+.051,zr),(x1+.023,yr+.051,zr),.043,10)
    for x in [xl+.12,xr-.09]:
        for p,q in [((x,4.143,-.904),(x,3.872,-1.04)),((x,3.872,-1.04),(x,.132,-1.04)),((x,.132,-1.04),(x,.081,-.876))]:
            tube(M,'848d95',p,q,.038,9)
        for h in [.22,1.72,3.18,3.78]:
            tube(M,'adadad',(x,h,-1.04),(x,h+.038,-1.04),.048,10)
    for x in np.linspace(x0+.167,x1-.178,14):
        beam(M,'798994',(x,4.064,-1.166),(x,4.118,-.903),.022,.046)
    old.catwalk(-10.84,-9.335,-5.408,-4.197,4.461,4.461,'x')
    cuboid(M,'52728c',-10.838,-9.542,4.281,4.45,-5.399,-4.205)
    old.ladder(-9.533,4.461,6.863,-4.623,'x')

def dormers():
    # Raised cheeks ride on the actual roof plane, not through the room.
    # Wind-driven rain closures beneath both returns and at all four peaks.
    for side,xp in [(-1,6.855),(1,10.465)]:
        def pt(d,h,z):return (xp-d*side,h,z)
        for z in (-6.54,-4.34):
            for q in [-1,1]:
                zz=z+q*.638
                pts=[pt(0.,9.035,zz),pt(1.12,9.515,zz),pt(1.171,9.572,zz),pt(.0,9.648,zz)]
                face(A,'5e4736',[(x,y,s-q*.011) for x,y,s in pts])
                # Only the outer 67 cm of the cheek is exposed to weather.
                # Carry the internal beam finish around the rest of the joint;
                # exterior wall planks must never protrude into the attic.
                edge0=pt(.67,9.035+.67*(9.515-9.035)/1.12,zz)
                edge1=pt(.67,9.648+.67*(9.572-9.648)/1.171,zz)
                tip=[pts[0],edge0,edge1,pts[3]]
                end=[edge0,pts[1],pts[2],edge1]
                face(V,'755947',[(x,y,s+q*.010) for x,y,s in tip[::-1]])
                face(A,'5c4533',[(x,y,s+q*.010) for x,y,s in end[::-1]])
                face(DC,'000000',pts);face(DC,'000000',pts[::-1])
                for d in [.064,.294,.572,.847]:
                    beam(L,'503b30',pt(d,9.045+.424*d,zz),pt(d,9.625-d*.060,zz),.034,.039)
                # Long triangular apron below cheek, aligned with actual pitched
                # roof here. The outer lip is sloped, no exposed endgrain slot.
                for zz0,zz1,col,g,dy in [(.664,.717,'555b64',M,.022),(.595,.709,'594338',A,-.116)]:
                    def Y(d):return 8.806+(d+.432)*(10.14-8.806)/(8.66-6.423)
                    # Do not put the exterior steel skin inside the timber.
                    # Trim the return before its edges can cross in the valley.
                    face(g,col,[pt(d,Y(d)+dy,z+q*w) for d,w in [
                        (-.432,zz0),(.938,zz0),(.938,zz1),(-.432,zz1)]])
                    face(g,col,[pt(d,h,z+q*zz0) for d,h in [
                        (0.,Y(0.)+dy-.044),(.887,Y(.887)+dy-.055),(.887,9.601),(.0,9.648)]])
                beam(L,'523f2e',pt(.022,8.955,z+q*.596),pt(.919,9.486,z+q*.596),.066,.064)
                # Inward-facing timber at the rear of each mortise.
                face(A,'513d2f',[pt(d,h,z+q*.691) for d,h in [
                    (.021,8.958),(.91,9.488),(.898,9.599),(.022,9.55)]])
                beam(V,'5b4432',pt(-.078,7.751,zz),pt(-.078,9.631,zz),.081,.091)
                beam(A,'7c654f',pt(.014,7.757,zz),pt(.014,9.572,zz),.065,.068)
                # Small lead return where each dormer roof meets the ridge tiles.
                beam(T,'788493',pt(.014,9.583,z+q*.739),pt(.838,9.559,z+q*.739),.057,.052)
            for d,c,g in [(-.047,'876449',V),(.048,'514030',A)]:
                face(g,c,[pt(d,9.592,z-.69),pt(d,9.975,z),pt(d,9.592,z+.69)])
            for i in range(-6,7):
                u=i*.092
                beam(V,shade('815f49',R.uniform(.80,1.14)),pt(-.064,9.605,z+u),pt(-.064,9.961-abs(u)*.532,z+u),.088,.029)
            beam(V,'594533',pt(-.074,9.604,z-.685),pt(-.074,9.604,z+.685),.079,.107)
            beam(V,'73543e',pt(-.071,7.806,z-.696),pt(-.071,7.806,z+.696),.077,.164)
            tube(T,'798393',pt(-.192,9.985,z),pt(1.217,9.963,z),.052,9)
            # sill drip bead, raised edge and mortise pegs
            beam(V,'937357',pt(-.126,7.831,z-.686),pt(-.126,7.831,z+.686),.026,.07)
            for u in [-.638,.638]:
                for h in [7.89,9.182,9.55]:
                    tube(L,'413328',pt(-.13,h,z+u),pt(-.109,h,z+u),.013,7)
    # Original upper roof battens ended above the tiles: tuck beneath the
    # ridge, closing the two visible slots at the back and clock gable.
    for side,x in [(-1,6.423),(1,10.897)]:
        def y_at(a):return 8.806+(a-x)*(10.14-8.806)/(8.66-x)
        for z0,z1 in [(-9.742,-9.475),(-3.19,-3.034)]:
            face(A,'574234',[(x,y_at(x)-.08,z0),(8.66,10.059,z0),(8.66,10.059,z1),(x,y_at(x)-.08,z1)])
        for z0,z1 in [(-9.741,-7.229),(-5.851,-5.029),(-3.651,-3.032)]:
            beam(V,'6e533e',(x,8.743,z0),(x,8.743,z1),.108,.064)
            beam(T,'8d98a4',(x,8.821,z0),(x,8.821,z1),.047,.083)
        # Close exposed roof end below the ridge on both short faces
        for z in (-9.517,-3.149):
            face(A,'685341',[(8.66,10.139,z),(8.66,9.924,z),(8.66+side*1.765,8.669,z),(8.66+side*1.765,8.973,z)])

def pool_details():
    # A06/A10: reserved ladder gap, two separate roofs, white parapet &
    # recessed utility shutters. Do not occlude the approach to either ladder.
    old.hut(-19.6,-15.6,6.708,10.8)
    for x0,x1 in [(-19.604,-19.02),(-18.872,-15.59)]:
        cuboid(P,'c6cbd1',x0,x1,2.634,2.696,10.726,10.843)
    cuboid(P,'c7ced1',-19.638,-15.541,2.63,2.695,10.739,10.858)
    cuboid(P,'b5c1cb',-15.653,-15.566,2.635,2.693,6.702,10.746)
    for a,b in [(6.69,7.91),(8.78,10.84)]:
        cuboid(P,'bcc4cc',-19.644,-19.548,2.635,2.691,a,b)
    for a,b in [(-19.27,-18.34),(-17.505,-16.83)]:
        for j in range(6):
            cuboid(M,'778d98',a+.061,b-.052,1.728+j*.042,1.743+j*.042,10.727,10.739)
    for x in (-22.27,-20.31,-18.29):
        for z,sgn in [(2.95,1),(6.29,-1)]:
            beam(V,'68503c',(x,1.912,z),(x,2.537,z+.642*sgn),.078,.103)
            beam(V,'826448',(x-.108,2.471,z),(x+.112,2.471,z),.08,.166)
            cuboid(S,'918b7e',x-.103,x+.103,.130,.269,z-.103,z+.103)
    for z in (2.72,6.48):
        # high rolled edge and small rain gutter brackets
        tube(M,'c6d0d4',(-22.546,2.612,z),(-17.953,2.612,z),.071,12)
        for x in np.linspace(-22.35,-18.11,8):
            tube(M,'848f9b',(x,2.612,z),(x+.032,2.612,z),.077,11)

def timber_details():
    # Fill the gap behind the porch steps right up to the entrance.
    cuboid(S,'a8a298',6.247,11.074,-.022,.478,-3.152,-2.547,VC)
    for s in [-1,1]:
        x=8.66+2.035*s
        for h in [3.267,3.873]:
            beam(P,'d4d3ca',(x,h,-3.06),(x,h,-1.55),.062,.072)
        for z in np.linspace(-3.08,-1.561,13):
            cuboid(P,'c9c8c1',x-.022,x+.022,3.17,3.875,z-.016,z+.016)
    for j in range(6):
        x=7.759+.36*j
        cuboid(M,'796c5b',x-.018,x+.017,.485,2.567,-2.976,-2.945)
    for x in [6.83,10.484]:
        cuboid(P,'dedcd1',x-.122,x+.123,2.82,3.009,-2.085,-1.833)
    # low sunlit lip under grouped windows and a deep dark reveal;
    # timber front remains clear of any gallery.
    for x in [-8.571,-4.603,-.522,3.566,10.793,14.88,18.97,23.06,27.14,31.233]:
        for y,h in [(1.252,1.193),(4.774,.983)]:
            cuboid(V,'584b43',x-.055,x+2.837,y+h+.013,y+h+.112,-3.792,-3.693)
            cuboid(V,'826a54',x-.082,x+2.877,y-.116,y-.073,-3.801,-3.641)
            for u in np.linspace(x+.023,x+2.766,4):
                cuboid(M,'9b947f',u-.014,u+.014,y-.026,y+h+.014,-3.731,-3.704)

def build(src,dst):
    m=Mesh(src,True)
    kit.groups.clear()
    R.seed(36459);old.R.seed(9013)
    housekeep(m)
    gallery()
    return_west()
    pool_details()
    timber_details()
    dormers()
    room_details()
    m.save(dst)
