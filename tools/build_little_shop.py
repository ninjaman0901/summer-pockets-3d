"""Built from scene observations of a small island shop. Local survey x/z metres.
Use Y-up, origin at finished corner; street runs X~=0, approach is from +Z.
Original geometry and pigments only. No show imagery, names, logos, or imports.
"""
import struct,json,math,random
import numpy as np
from math import sin,cos,pi,radians
from pathlib import Path
from build_lane_upper import face,box,beam,tube,shade,rgb,groups
import build_lane_upper as m
from shop_orientation import (STORE_YAW,IVY_YAW,IVY_PIVOT,IVY_TARGET,PALE_YAW,PALE_PIVOT,
    BALC_ORIGIN,BALC_YAW,RAIL,RAIL_SWIVEL,RAIL_START,transform,store,ivy,rail)
R=random.Random(620391)
W="ShopWood";P="ShopPlaster";M="ShopMetal"; C="ShopStone"; T="ShopTiles"; G="ShopWindows"; B="ShopSigns"; I="ShopIvy"; F="ShopFence"; K="Capsules"; V="CapsuleClear"; L="YardGreen"; E="ShopProps"
def cursor():return {k:len(v[0]) for k,v in groups.items()}
def move_group(first,yaw=0.,src=(0.,0.),dst=(0.,0.)):
    for name,(vs,ns,cs,ids) in groups.items():
        for j in range(first.get(name,0),len(vs)):
            x,y,z=vs[j]
            nx,ny,nz=ns[j]
            x,z=transform((x,z),yaw,src,dst)
            nx,nz=transform((nx,nz),yaw)
            vs[j]=(x,y,z);ns[j]=(nx,ny,nz)
def b(g,c,x,y,z,w,h,d,hit=False):
    box(g,c,(x,y,z),(w,h,d),hit=hit)
def join(g,c,p,q,w=.08,d=None):
    beam(g,c,p,q,w,d)
def cyl(g,c,p,q,r=.07,sides=8,r2=None):
    tube(g,c,p,q,r,sides,r2)
def xz_plate(g,c,ps):
    face(g,c,ps)
def tint(c,fuzz=.11):
    return shade(c,R.uniform(1-fuzz,1+fuzz))
def planar(g,c,p,w,h,yaw=0.):
    x,y,z=p;u,v=cos(yaw)*w*.5,sin(yaw)*w*.5;k=h*.5
    face(g,c,[(x-u,y-k,z-v),(x+u,y-k,z+v),(x+u,y+k,z+v),(x-u,y+k,z-v)])
def painted_rect(g,c,l,r,lo,hi,z):
    planar(g,c,((l+r)/2,(lo+hi)/2,z),r-l,hi-lo)
def seat(x,z,w,depth=.32):
    b(W,'89634b',x,.433,z,w,.095,depth,True)
    b(W,'6d5240',x,.214,z,w-.08,.098,.232)
    for s in (-1,1):
        b(W,'80583e',x+(w/2-.11)*s,.208,z,.092,.416,.253)
def stone_base(xlo,xhi,zlo,zhi,step=.15):
    b(C,'9d9587',(xlo+xhi)/2,step*.5-.114,(zlo+zhi)/2,xhi-xlo,step+.23,zhi-zlo,True)

def roof(x,z,y,w,d,tile,turn=False,pitch=.40,hip=0.):
    U=w*.5+.45;D=d*.5+.49;U1=U*(1-hip)
    rise=D*pitch
    def p(u,v,k):return (x-k,y+v,z+u) if turn else (x+u,y+v,z+k)
    for sign in (-1,1):
        def sp(u,v,k):return p(u,v,k*sign)
        n=round(U*2/.206)
        for i in range(n):
            l=(-1+2*i/n); r=(-1+2*(i+1)/n)
            ps=[sp(l*U,0,D),sp(r*U,0,D),sp(r*U1,rise,0),sp(l*U1,rise,0)]
            face(T,tint(tile,.065),ps if sign>0 else ps[::-1])
            if i:
                cyl(T,tint(tile,.08),sp(l*U,.018,D),sp(l*U1,rise+.018,0),.032,6)
        ds=round(D/.287)
        for j in range(1,ds):
            t=j/ds;width=U*(1-t)+U1*t
            join(T,shade(tile,.75),sp(-width,rise*t+.008,D*(1-t)),sp(width,rise*t+.008,D*(1-t)),.016,.027)
        join(W,'634b40',sp(-U,-.121,D),sp(U,-.121,D),.176,.159)
        join(T,shade(tile,1.21),sp(-U,0,D),sp(U,0,D),.101,.167)
        for i in (-1,1):
            join(W,'674b40',sp(i*U,-.078,D),sp(i*U1,rise-.058,0),.133,.147)
            join(T,shade(tile,1.18),sp(i*U,.028,D),sp(i*U1,rise+.028,0),.081,.174)
        if hip:
            t=sign
            poly=[p(U*t,0,-D),p(U1*t,rise,0),p(U*t,0,D)]
            face(T,tile,poly if t>0 else poly[::-1])
    join(T,shade(tile,.83),p(-U1-.09,rise+.059,0),p(U1+.09,rise+.059,0),.138,.205)
    cyl(T,shade(tile,1.37),p(-U1-.12,rise+.127,0),p(U1+.12,rise+.127,0),.082,9)
    return rise

def gable(x,z,y,d,rise,col,uplus=True,turned=False,trim=True):
    if turned:
        a,b1,c=(x-d*.5,y,z),(x,y+rise,z),(x+d*.5,y,z)
    else:
        a,b1,c=(x,y,z-d*.5),(x,y+rise,z),(x,y,z+d*.5)
    face(P,col,[a,b1,c] if uplus!=turned else [c,b1,a])
    if trim:
        for i,j in ((a,b1),(b1,c)):
            join(W,'674e42',i,j,.079,.095)

def window(x,y,z,w,h,rot=0.,acc='746153',glass='688693',slats=0,shade_top=True):
    u,wz=cos(rot),sin(rot);nx,nz=-wz,u
    def put(g,c,o,v,pro,wide,h,dep):
        box(g,c,(x+o*u+nx*pro,y+v,z+o*wz+nz*pro),(wide,h,dep),rot)
    put(W,'4a4038',0,0,.018,w+.15,h+.145,.104)
    put(G,glass,0,0,.073,w,h,.035)
    put(G,'96a1ae',0,h*.259,.098,w*.97,h*.44,.008)
    put(W,acc,0,-h*.5,.101,w+.15,.072,.147)
    put(W,acc,0,h*.5,.102,w+.14,.085,.102)
    for i in (-1,0,1):
        put(W,acc,w*i*.5,0,.104,.054,h+.035,.066)
    if slats:
        for j in range(slats):
            put(W,'634e40',(j/(slats-1)-.5)*w,0,.155,.031,h-.02,.033)
    if shade_top:
        put(W,'734f3c',0,h*.5+.103,.119,w+.23,.08,.298)
        put(M,'8a8c8e',0,h*.5+.15,.12,w+.31,.025,.337)

def clap(g,c,x0,x1,y0,y1,z,vertical=True):
    if vertical:
        n=round((x1-x0)/.155)
        for i in range(n):
            dx=(x1-x0)/n
            b(g,tint(c),(i+.5)*dx+x0,(y0+y1)*.5,z,dx*.965,y1-y0,.053)
    else:
        n=round((y1-y0)/.105)
        for i in range(n):
            dh=(y1-y0)/n
            b(g,tint(c),(x1+x0)*.5,(i+.5)*dh+y0,z,x1-x0,dh*.815,.066)


def shopshell():
    # The shop is not a cottage with a central ridge. It has a low weathered
    # red storage lean-to on the lane edge and a taller timber core behind.
    stone_base(3.16,9.31,-5.8,.128,.063)
    # Hollow outer walls leaving wide walk-in doorway x = 5.42..7.16, y = 0.06..2.28 into LittleShopInterior.glb!
    b(P,'b8a696',3.30,1.611,-2.9,0.16,3.22,5.80,True)   # West wall
    b(P,'b8a696',9.20,1.611,-2.9,0.16,3.22,5.80,True)   # East wall
    b(P,'b8a696',6.25,1.611,-5.72,6.02,3.22,0.16,True)  # Back wall
    b(P,'b8a696',4.33,1.611,-0.08,2.18,3.22,0.16,True)  # Front left wall (x=3.24..5.42)
    b(P,'b8a696',8.21,1.611,-0.08,2.10,3.22,0.16,True)  # Front right wall (x=7.16..9.26)
    b(P,'b8a696',6.29,2.75,-0.08,1.76,0.94,0.16,True)   # Front transom above open doorway
    for xx in (3.207,9.274):
        for j in range(42):
            z=-5.786+.138*(j+.5)
            b(W,tint('994540' if xx<4 else '715145',.16),xx,1.66,z,.049,2.962,.134)
        for y in (.219,2.121,3.139):b(W,'55382f',xx,y,-2.89,.117,.105,5.888)
    for z in (-5.7,-3.23,-1.72,-.08):
        for xx in (3.217,9.272):b(W,'54392f',xx,1.657,z,.107,3.15,.114)
    # A thin timber gable set further back, with real bargeboards and battens.
    h=roof(6.28,-3.10,3.193,5.48,6.08,'665b5a',True,.417)
    for z,sign in ((-5.83,-1),(-.271,1)):
        gable(6.28,z,3.183,6.08,h,'593d36',sign>0,True,True)
        for i in range(45):
            dx=(i-22)*.132
            top=h*(1-abs(dx)/3.384)-.09
            b(W,tint('724b40',.115),6.28+dx,3.151+top*.5,z+.02*sign,.13,top+.038,.027)
        b(W,'52352f',6.28,3.178,z+.05*sign,6.12,.118,.133)
        for dx in (-1.596,-.54,.54,1.596):
            t=h*(1-abs(dx)/3.362)-.22
            b(W,'58382e',6.28+dx,3.25+t*.5,z+.05*sign,.086,t,.11)
    for xx in (3.15,9.36):
        cyl(M,'908f85',(xx,.147,-5.811),(xx,3.292,-5.811),.041)
    # Shadows between the narrow wooden louvers are actual recesses.
    b(W,'38292a',8.746,1.067,.045,1.078,2.023,.076)
    for j in range(31):
        y=.111+.061*j
        col=tint('855348' if j>12 else '6b453e',.19)
        b(W,col,8.723,y,.098,.978,.048,.042)
        join(W,shade(col,1.24),(8.238,y+.021,.118),(9.21,y+.021,.118),.006,.008)
    for xx in (8.245,8.763,9.262):
        b(W,'624136',xx,1.062,.123,.059 if xx!=9.262 else .083,2.04,.067)
    b(W,'694638',8.748,2.041,.102,1.043,.066,.076)
    b(P,'d9c7b5',8.74,2.23,.049,1.062,.311,.071)
    # Layered fascia, top beam, steel sliding sash and glass display.
    b(W,'614136',6.275,2.53,.027,6.091,.164,.167)
    for j in range(10):b(W,tint('794f40'),6.274,2.542+.063*j,.08,6.025,.06,.063)
    for j in range(5):
        if j in (2, 3):
            continue  # Leave central storefront sliding doors WIDE OPEN for walk-in Dagashiya interior!
        xx=4.196+j*.843
        b(W,'77513d',xx,1.183,.051,.837,2.273,.066)
        b(G,'3b4253' if j>1 else '536171',xx,1.348,.091,.747,1.39,.025)
        b(G,'63717b',xx,2.199,.092,.746,.202,.025)
        if j<3:
            for k in range(3):
                y=.703+k*.291
                b(W,'716156',xx,y,.117,.732,.028,.018)
                for m1 in range(6):
                    hue=R.choice(['7a7674','737574','88695c','756867','7b816d','707879'])
                    ht=R.uniform(.104,.194)
                    b(G,hue,xx+.109*(m1-2.5),y+ht*.5,.113,.079,ht,.012)
                    b(G,'9b998e',xx+.109*(m1-2.5),y+ht*.6,.124,.069,.024,.006)
        b(W,'8a7870',xx,.343,.093,.747,.503,.029)
        b(W,'c3aea0',xx,.341,.11,.747,.046,.031)
        for xxx in (xx-.4,xx+.4):b(W,'b0a295',xxx,1.193,.134,.053,2.272,.057)
        for yy in (.594,2.069,2.309):b(W,'c1b4a1',xx,yy,.131,.859,.044,.049)
        if j not in (3,4):b(M,'a99d8f',xx,1.302,.127,.029,1.418,.036)
    for xx in (3.237,3.789,8.166):
        b(W,'55372d',xx,1.328,.06,.131,2.561,.165)
    b(W,'80392f',3.485,1.25,.032,.479,2.256,.053)
    for j in range(20):b(W,tint('9e4e3f',.15),3.491,.123+.111*j,.067,.437,.104,.052)
    b(M,'c7bdaf',5.986,.113,.147,4.361,.043,.113)
    b(M,'5e5850',5.89,1.127,.188,.035,.272,.061)
    # Front overhang slopes toward the road. A separate length running along
    # the right side produces the deep gutter in the gap, not a front post.
    def aw(x,z):
        return x,2.544-.164*z,z
    def side(x,z):
        return x,2.533-.31*(x-8.895),z
    def sheet(f,a,b1,p,q,n,sideways=False):
        def pt(t,v,dy=0):
            x,y,z=f(v,t) if sideways else f(t,v)
            return x,y+dy,z
        # Real flutes on top AND the soffit (do not use one flat gray quad).
        for j in range(n):
            u=a+(b1-a)*j/n
            v=a+(b1-a)*(j+1)/n
            for k in range(3):
                d=(v-u)/3
                du,dv=(0.,.015,.015,0.)[k:k+2]
                cs=('747679','a0a1a5','949396')
                face(M,tint(cs[k],.058),[pt(u+d*k,p,du),pt(u+d*k,q,du),pt(u+d*k+d,q,dv),pt(u+d*k+d,p,dv)])
        for i in range(4):
            v=p+(q-p)*i/3
            join(W,'573e36',pt(a,v,-.047),pt(b1,v,-.047),.083,.106)
        for u in (a,b1):
            join(W,'8a6852',pt(u,p,-.06),pt(u,q,-.06),.125,.104)
    # Shared ledger, two overhangs. The machine bay ends at a real board
    # and leaves an open window when looking out from the left-hand flag.
    sheet(aw,3.121,9.306,-.115,.807,105)
    sheet(aw,3.121,5.375,.807,1.744,39)
    sheet(aw,7.575,9.306,.807,1.963,30)
    for x0,x1,z in [(3.027,5.419,1.744),(5.375,7.575,.815),(7.554,9.385,1.963)]:
        _,y0,_=aw(0,z)
        join(W,'513931',(x0,y0-.041,z),(x1,y0-.041,z),.128,.143)
        join(W,'b18e70',(x0,y0+.046,z+.018),(x1,y0+.046,z+.018),.044,.159)
    for x,z0,z1 in ((5.375,.813,1.744),(7.552,.807,1.963)):
        a=aw(x,z0);q=aw(x,z1)
        join(W,'ad8e72',(a[0],a[1]-.029,a[2]),(q[0],q[1]-.029,q[2]),.123,.147)

    sheet(side,-5.88,-.026,9.092,9.708,93,True)
    for x,z1 in ((3.158,1.74),(4.54,1.74),(5.39,.81),(6.61,.81),(7.60,1.95),(8.32,1.95),(9.25,1.95)):
        join(W,'5d4235',(x,2.439,-.025),(x,aw(x,z1)[1]-.089,z1),.095,.124)
    # A narrow side gutter in the gap, and one angled drain at the far end.
    cyl(M,'787874',(9.746,2.224,-5.9),(9.746,2.224,.005),.047,12)
    for z in (-5.76,-4.02,-2.36,-.27):
        join(W,'563b31',(9.216,2.332,z),(9.755,2.164,z),.073,.065)
        cyl(M,'656667',(9.744,2.228,z),(9.744,2.228,z+.032),.056,12)
    for p,q in [((9.744,2.211,-5.819),(9.428,2.136,-5.819)),((9.428,2.136,-5.819),(9.428,.037,-5.819))]:
        cyl(M,'706d6b',p,q,.028,9)
    for x,z1 in ((3.202,1.69),(5.27,1.69),(9.274,1.89)):
        b(W,'5d4135',x,1.092,z1,.088,2.112,.108,x!=5.27)
        b(M,'a9a090',x,.144,z1,.126,.201,.148)
    for x in (9.186,8.108):
        join(W,'684737',(x,2.37,.33),(x,2.126,1.94),.062,.08)
        join(W,'5b4135',(x,2.044,.118),(x,2.299,.685),.066,.086)
    # short notched roof projecting over the side shutters along the street
    for j in range(52):
        z=-5.87+j*.114
        face(M,tint('81544a',.113),[(2.738,2.387,z),(2.738,2.387,z+.114),(3.242,2.646,z+.114),(3.242,2.646,z)])
    join(W,'694535',(2.734,2.34,-5.863),(2.734,2.34,.071),.09,.094)
    window(3.129,1.68,-1.198,1.41,.778,pi/2,'ac9a85','698483',8)
    stone_base(3.0,9.699,-.014,2.461,.045)
    b(C,'b2a899',3.039,.044,1.195,.081,.092,2.444)
    b(C,'b6aa9e',6.38,.031,2.436,6.611,.064,.072)



def lettering(word,x,y,z,unit=.11,c='b04e45'):
    strokes={'I':[[(-.35,1),(.35,1)],[(0,0),(0,1)],[(-.35,0),(.35,0)]],
             'C':[[(.36,.94),(-.19,1),(-.37,.81),(-.37,.18),(-.18,0),(.37,.06)]],
             'E':[[(-.38,0),(-.38,1),(.38,1)],[(-.38,.51),(.30,.51)],[(-.38,0),(.36,0)]],
             '氷':[[(-.035,1),(.023,.30),(-.036,.112),(-.145,.13)],[(-.41,.579),(-.206,.57),(-.39,.28)],[(-.18,.79),(-.095,.695)],[(.087,.452),(.383,.687)],[(.113,.516),(.223,.348),(.408,.237)]]}
    offset=(len(word)-1)*.46
    for i,char in enumerate(word):
        for stroke in strokes[char]:
            for a,q in zip(stroke,stroke[1:]):
                p1=(x+unit*(i*.92-offset+a[0]),y+unit*a[1],z)
                p2=(x+unit*(i*.92-offset+q[0]),y+unit*q[1],z)
                join(B,c,p1,p2,unit*.09,.007)

def freezer():
    start=cursor()
    x,z=4.116,1.49
    b(E,'d9d4c7',x,.475,z,1.29,.854,.652,True)
    for i in (-1,1):
        b(M,'8d8b83',x+i*.573,.498,z,.081,.786,.701)
        for j in (-1,1):cyl(M,'5e5b53',(x+i*.486,.017,z+j*.263),(x+i*.486,.095,z+j*.263),.094)
    b(M,'a3a093',x,.925,z,1.254,.091,.705)
    b(E,'e6dfc9',x,.701,z+.328,1.158,.118,.031)
    b(E,'457ca4',x,.793,z+.33,1.166,.051,.025)
    b(E,'397cae',x,.513,z+.334,.323,.322,.027)
    b(E,'517b98',x,.215,z+.336,1.142,.045,.024)
    b(E,'efe9d8',x,.386,z+.35,1.132,.159,.023)
    freeze_lettering(x,z)
    lettering('氷',x,.785,z+.343,.13,'396783')
    for i in (-1,1):
        b(G,'92aebc',x+i*.301,.979,z,.575,.032,.627)
        b(M,'d1c5aa',x+i*.301,.994,z-.226,.58,.021,.043)
        b(M,'5f6268',x+i*.102,.996,z+.061,.083,.051,.331)
        b(E,'52758e',x+i*.603,.808,z,.028,.07,.606)
    for j in range(8):
        b(M,'6c6866',x+.627,.137+j*.026,z-.106,.009,.009,.194)

    # Keep the labeled side more visible to players entering from the quay.
    move_group(start,-25.,(x,z),(x,z))

def freeze_lettering(x,z):
    # Original kana lettering, a generic ice-cream chest with painted band.
    strokes=(
        [[(0,.9),(.92,.91),(.69,.56)],[(.42,.7),(.38,.35),(.15,.08)]],
        [[(.92,.96),(.63,.67),(.07,.39)],[(.55,.59),(.55,.06)]],
        [[(.10,.87),(.82,.87),(.58,.44),(.12,.11)],[(.52,.44),(.94,.09)]],
        [[(.43,.96),(.13,.57)],[(.35,.8),(.91,.8),(.75,.42),(.48,.17),(.26,.09)]],
        [[(.28,.93),(.28,.45)],[(.74,.96),(.74,.48),(.63,.2),(.34,.04)]],
        [[(.06,.5),(.97,.51)]],
        [[(.45,.96),(.13,.14),(.88,.23)],[(.65,.56),(.94,.073)]]
    )
    for i,paths in enumerate(strokes):
        for seq in paths:
            pts=[(x+.092*(i-3.49+.9*a),.324+.09*h,z+.365) for a,h in seq]
            for a,b1 in zip(pts,pts[1:]):join(B,'c04b4d',a,b1,.014,.005)
    for y in (.895,.385):
        b(E,'3067b8',x,y,z+.338,.335,.121 if y>.8 else .014,.013)

def sweet(x,y,z):
    # A true two-piece capsule with a pale shell, colored dome and a
    # turquoise/amber trade token visible through the toy bin.
    r=R.uniform(.024,.032)
    c=R.choice(['f56551','e5b536','98cf57','e38796','c6678d','87c8c1','5f91bd','ddd463'])
    t=R.uniform(-1.,1.)
    def rot(u,v):return x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t),z
    def point(a,k):return rot(r*k*cos(a*pi/5),r*k*sin(a*pi/5))
    for j in range(10):
        co=c if j<6 else shade(c,1.219)
        face(K,shade(co,1.19 if j<5 else .62),[(x,y,z+r*.73),point(j,.75),point(j+1,.75)])
        face(K,shade(co,.978 if j<5 else .58),[point(j,.75),point(j,1),point(j+1,1),point(j+1,.75)])
    cyl(K,'fffce7',(x-.007,y+.011,z+.023),(x-.007,y+.011,z+.029),.0065,8)
    cyl(K,'fffce7',(x+.009,y+.016,z+.021),(x+.009,y+.016,z+.028),.004,6)
def toy(x,y,z):
    # Rounded clear case resting on an enamel plinth with a stamped tray.
    body=R.choice(['e14b41','db4644','de453a','de4543'])
    for yy,h,w,d,c in ((.016,.032,.272,.299,'a92f26'),(.087,.143,.248,.26,body),(.162,.019,.269,.285,'bc3b30'),(.46,.024,.263,.269,body)):
        b(E,c,x,y+yy,z,w,h,d)
    b(E,'81342e',x,y+.317,z-.126,.248,.294,.023)
    for j in range(5):
        for i in range(4):
            sweet(x+.056*(i-1.5)+R.uniform(-.009,.009),y+.194+j*.055+R.uniform(-.009,.009),z+.097+R.uniform(-.017,.013))
    for d in (-1,1):
        for s in (-1,1):
            cyl(E,'de5349',(x+.119*d,y+.167,z+s*.123),(x+.119*d,y+.463,z+s*.123),.009,8)
        b(V,'9db3ac',x+.13*d,y+.312,z,.012,.266,.268)
        b(M,'eacbb6',x+.122*d,y+.454,z,.008,.006,.254)
    b(V,'c5ced3',x,y+.313,z+.134,.25,.274,.005)
    b(E,'ffab78',x,y+.018,z+.155,.229,.023,.017)
    b(E,'973c2b',x+.08,y+.051,z+.14,.057,.046,.021)
    b(E,'ffc5a7',x+.08,y+.056,z+.15,.039,.033,.013)
    b(M,'ebe1d1',x-.014,y+.107,z+.142,.092,.102,.024)
    b(M,'634e3b',x-.014,y+.135,z+.153,.059,.008,.008)
    cyl(M,'b0a285',(x-.014,y+.106,z+.151),(x-.014,y+.106,z+.167),.021,10)
    b(M,'f1e5d6',x-.014,y+.106,z+.172,.051,.01,.012)
    for j in range(3):
        b(M,'e0ddcb',x-.019,y+.218+.105*j,z+.139,.003,.067,.001)
def vending():
    x,z=8.43,.431
    for u in (-1,1):
        for v in (-1,1):
            xx,zz=x+u*.317,z+.171*v
            cyl(E,'35a591',(xx,.103,zz),(xx,.79,zz),.012,10)
            cyl(E,'6fcab8',(xx,.106,zz),(xx,.179,zz),.013,10)
            cyl(M,'463f3a',(xx-.01,.069,zz),(xx+.01,.069,zz),.027,10)
        for y in (.145,.765):join(E,'3ea08f',(x+u*.317,y,z-.169),(x+u*.317,y,z+.169),.019)
    for y in (.241,.773):
        b(E,'348f7e',x,y,z,.654,.019,.335)
        for u in (-1,1):
            toy(x+u*.15,y+.011,z)
            b(E,'24b89d',x+u*.151,y-.012,z+.167,.091,.046,.016)
    b(None,'8c3742',x,.680,z,.659,1.161,.335,True)
    b(W,'97603a',7.317,.461,.338,.991,.041,.307,True)
    for v in (-1,1):
        b(W,'88512e',7.323+.443*v,.249,.34,.053,.402,.259)
        b(W,'c69360',7.323+.443*v,.428,.342,.075,.073,.289)
    b(W,'87552f',7.323,.16,.318,.912,.047,.038)

def banner():
    def flag(x,z,lo,w,h,yaw):
        # Hand-drawn profiled strokes and breakers on a slightly bowed cloth.
        def pp(u,v,k=0):
            u-=.5
            du=w*u;dz=.012*sin((u+.42)*pi*2.03)*(.93-v*.68)+k
            return (x+du*cos(yaw)-dz*sin(yaw),lo+v*h,z+du*sin(yaw)+dz*cos(yaw))
        for j in range(42):
            a=j/42;q=(j+1)/42
            face(B,tint('2f85cf',.042),[pp(a,0),pp(q,0),pp(q,1),pp(a,1)])
        def brush(c,ps,r,k):
            for s in (-1,1):
                for l,t in zip(ps,ps[1:]):
                    dx,dy=(t[0]-l[0])*w,(t[1]-l[1])*h
                    length=math.hypot(dx,dy)
                    if length<1e-6:continue
                    def p(o,sign):
                        return pp(o[0]+.5*sign*dy*r*o[2]/(w*length),o[1]-.5*sign*dx*r*o[2]/(h*length),s*k)
                    face(B,c,[p(l,1),p(t,1),p(t,-1),p(l,-1)])
                for u,v,t in ps[1:-1]:
                    face(B,c,[pp(u+.5*r*t*cos(k1*pi/6)/w,v+.5*r*t*sin(k1*pi/6)/h,s*k) for k1 in range(12)])
        for ps in [
            [(.457,.921,.81),(.53,.813,1.34),(.513,.362,1.19),(.444,.329,.96),(.329,.378,.02)],
            [(.175,.708,.55),(.373,.657,1.11),(.249,.523,.94),(.065,.427,.23)],
            [(.19,.878,.45),(.323,.812,1.01),(.388,.739,.41)],
            [(.804,.823,.93),(.717,.716,1.21),(.551,.631,.58)],
            [(.53,.723,.54),(.635,.588,1.04),(.817,.468,1.19),(.951,.441,.23)]]:
            brush('fffeee',ps,.137*w,.0042)
            brush('ed464d',ps,.107*w,.0081)
        for center,sg in ((.18,1),(.518,-1),(.862,1)):
            for i in range(4):
                ps=[]
                for j in range(32):
                    angle=-1.838-j*6.29/31
                    rad=(.249-.027*i)*(1-j/39)
                    u=center+sg*rad*cos(angle);v= .1+.788*rad*sin(angle)
                    if 0<=u<=1 and 0<=v<.285:ps.append((u,v,1.07-j/61))
                    else:
                        if len(ps)>1:brush('fffbee',ps,.032*w,.004)
                        ps=[]
                if len(ps)>1:brush('fffbee',ps,.032*w,.004)
        for h0 in (.0,.041):
            ps=[(u/45,h0+.042+.043*sin(u*.186+.412),.93) for u in range(46)]
            brush('f7fdff',ps,.021*w,.0053)
        for j in range(46):
            u=R.uniform(.012,.988);v=R.uniform(.14,.291);r=R.uniform(.003,.011)
            for s in (-1,1):face(B,'fffdf5',[pp(u+r*cos(a*pi/5),v+.8*r*sin(a*pi/5),s*.005) for a in range(10)])
        for y in (0,1):
            cyl(B,'d9ad62',pp(-.063,y),pp(1.063,y),.022*w,12)
            for u in (-.043,1.043):cyl(B,'b59053',pp(u-.013,y),pp(u+.013,y),.025*w,10)
        for u in (.163,.837):
            pt=pp(u,1)
            cyl(M,'4c4848',pt,(pt[0],2.44-.166*pt[2],pt[2]),.005,6)
    flag(8.805,1.735,1.539,.488,.554,radians(-35))



def leaf(center,r,c,angle,axis='mix'):
    x,y,z=center
    # Broad asymmetric heart shapes; rounded shoulders, not hard knives.
    def at(a,b1,d=0):
        u,w=(cos(angle)*a-sin(angle)*b1)*r,(sin(angle)*a+cos(angle)*b1)*r
        if axis=='x':return x-d*r,y+w,z+u
        if axis=='z':return x+u,y+w,z-d*r
        return x+u,y+r*d+w*.51,z+w
    rim=[(0,.53),(-.46,.78),(-.79,.545),(-.72,.05),(-.45,-.45),(.03,-1.),(.57,-.36),(.79,.15),(.66,.62),(.35,.783)]
    face(I,c,[at(*p) for p in rim[0:6]])
    face(I,shade(c,1.089),[at(*p) for p in (rim[5:]+rim[:1])])

def ivy_rectangle(x,z,lo,hi,A,B,axis='x',density=84,thin=False):
    def pt(a,y,d):
        return (x-d,y,a) if axis=='x' else (a,y,z-d)
    def gap(a,y):
        if axis=='x':return False
        if 6.66<a<8.61 and .052<y<2.271:return True
        return a>8.67+.25*y+.29*sin(y*4.17) and y<3.491
    for k in range(round((B-A)*(hi-lo)*density*.224)):
        a=R.uniform(A,B);y=R.uniform(lo,hi)
        if gap(a,y):continue
        cloud=.49+.26*sin(a*3.45+.3*sin(4.3*y))*cos(y*3.32)+.22*sin(a*5.096+y*3.068)
        d=.051+cloud*.142
        hot=(1.62 if axis=='x' and a<8.17 else .769 if axis=='x' else .814 if a<7.29 else .428)
        co=shade('4e7436',hot*(.19+cloud*1.77))
        leaf(pt(a,y,d*.63),R.uniform(.144,.228),shade(co,.69),R.uniform(-2,2),axis)
        for i in range(6):
            u=a+R.uniform(-.12,.12);v=y+R.uniform(-.13,.13)
            if gap(u,v):continue
            color=shade(co,R.uniform(.68,1.68))
            leaf(pt(u,v,d+R.uniform(-.046,.047)),R.uniform(.051,.113),color,R.uniform(-1.2,1.2),axis)
    for i in range(round(B-A)*4):
        a=R.uniform(A,B)
        pts=[pt(a+.103*sin(i+j*1.35),lo+(hi-lo)*j/9,.094) for j in range(10)]
        for j,(p,q) in enumerate(zip(pts,pts[1:])):
            if not gap(a,lo+(hi-lo)*(j+.5)/9):cyl(W,'455525',p,q,.006,5)

def ivyhouse():
    stone_base(5.52,11.02,6.96,12.49,.073)
    b(P,'d1c0b0',8.297,1.978,9.716,5.397,3.959,5.398,True)
    b(P,'374c34',5.59,2.01,9.723,.059,3.961,5.411)
    b(P,'4c633b',6.117,2.01,7.012,1.136,3.978,.091)
    h=roof(8.284,9.716,4.02,5.178,5.242,'747576',False,.355)
    for xx,d in ((5.599,False),(10.969,True)):gable(xx,9.716,4.018,5.391,h,'895c4c',d)
    b(W,'352626',7.605,1.186,6.949,2.212,2.296,.132)
    for j in range(44):
        x=6.57+.047*j
        b(W,tint('5b3c37',.153),x,1.188,6.867,.041,2.216,.056)
    for x in (6.565,7.565,8.62):
        b(W,'52352d',x,1.191,6.806,.071,2.294,.073)
    for y in (.132,2.209,2.323):
        b(W,'56382e',7.601,y,6.836,2.19,.128,.117)
    for x in (7.441,7.716):
        b(M,'967151',x,1.043,6.828,.039,.163,.036)
    ivy_rectangle(5.566,0,.126,4.44,7.01,12.63,'x',151)
    ivy_rectangle(0,6.949,.095,4.47,5.542,11.1,'z',152)
    ivy_rectangle(0,6.54,3.746,4.398,5.223,10.811,'z',142)
    ivy_rectangle(5.19,0,3.993,4.379,6.512,12.866,'x',117)
    b(C,'a69f8e',7.566,.056,6.71,2.342,.114,.401)
    # When looking out from the counter the pale wall to the left runs
    # straight past the shuttered bay. The diagonal feeder crosses both.
    b(P,'bba898',11.981,2.094,8.003,4.76,4.184,2.461,True)
    cyl(M,'7d8184',(12.91,1.301,6.71),(8.218,3.687,6.719),.055,12)
    for p in (8.27,9.86,11.34,12.45):
        y=1.301+(12.91-p)*.504
        cyl(M,'56585a',(p,y,6.71),(p-.042,y+.021,6.71),.076,10)
    for u in (8.227,9.018,9.755):
        y=1.301+(12.91-u)*.504
        cyl(M,'787879',(u,y,6.71),(u,y,7.4),.021,8)
    b(W,'4a392d',11.958,4.14,6.719,4.917,.141,.211)
def pale():
    # Narrow secondary side wing, with white front gable, charcoal bargeboard
    # and a blue-gray reveal down the lane. Main block steps forward at right.
    stone_base(10.46,15.419,-7.31,-.764,.038)
    b(P,'fff2de',10.999,1.026,-4.00,1.066,2.042,6.424,True)
    b(P,'aaa6aa',10.466,1.024,-4.0,.016,2.02,6.419)
    b(C,'b5bdbb',10.997,.129,-3.998,1.085,.263,6.447)
    b(C,'848580',10.446,.132,-3.998,.027,.267,6.447)
    for z,sg in ((-.785,1),(-7.20,-1)):
        gable(10.998,z,2.02,1.071,.28,'fff2de',sg>0,True,False)
    for s in (-1,1):
        a=10.998+.613*s
        face(T,'898a8e',[(a,2.01,-.659),(10.998,2.305,-.659),(10.998,2.305,-7.34),(a,2.01,-7.34)])
        join(W,'5f4338',(a,1.987,-.688),(10.998,2.28,-.688),.069,.097)
        join(W,'604438',(a,1.991,-.679),(a,1.991,-7.32),.079,.098)
        for j in range(31):
            z=-.788-.211*j
            cyl(T,tint('85858a'),(a,2.013,z),(10.998,2.337,z),.023,7)
    cyl(T,'888891',(10.998,2.33,-7.411),(10.998,2.33,-.566),.071,14)
    for j in range(1):
        y=1.141
        z=-2.18-j*1.48
        b(W,'3b3834',10.437,y,z,.029,.621,.743)
        b(G,'87c5c9',10.412,y,z,.022,.565,.687)
        for zz in (-.355,0,.355):b(M,'899393',10.388,y,z+zz,.028,.607,.022)
        for yy in (-.301,.301):b(M,'919392',10.39,y+yy,z,.028,.02,.783)
    b(P,'d7c7b1',14.033,1.601,-3.429,4.038,3.224,7.188,True)
    b(C,'a59d95',14.033,.13,-3.429,4.058,.271,7.207)
    h=roof(14.033,-3.429,3.242,7.188,3.59,'7e7875',True,.413)
    for zz,sg in ((.168,True),(-7.03,False)):gable(14.032,zz,3.216,4.038,h,'e6d5c1',sg,True)
    stone_base(10.29,14.46,-.61,.95,.036)
    b(P,'e8d6c3',11.667,1.244,-3.672,.714,2.489,6.798,True)
    b(T,'898b90',11.667,2.49,-3.672,.845,.069,6.968)
    b(C,'a8a09e',11.667,.124,-3.672,.748,.248,6.834)
    for p,q in [((11.343,.034,-.228),(11.343,1.91,-.228)),((11.343,1.91,-.228),(11.479,2.51,-.228))]:
        cyl(M,'a0a2a3',p,q,.033,11)
    stone_base(9.164,11.35,-5.53,1.475,.033)
    stone_base(9.153,11.123,1.425,6.919,.039)


def old_balc(x=BALC_ORIGIN[0],z=BALC_ORIGIN[1],w=8.0,d=4.74,floors=2):
    # A veranda in oblique section, not a parallel row of facades. The
    # same cornice and balcony remain visible from the shop and lane.
    start={k:len(v[0]) for k,v in groups.items()}
    def roll(g,c,l,r,y,z,rr):
        cyl(g,c,(l,y,z),(r,y,z),rr,10)
    def deck(c,x0,x1,y,zz,h=.085,dep=.105):
        b(W,c,(x0+x1)/2,y,zz,x1-x0,h,dep)
    def screen(x0,x1,y0,y1,zz,count,glass=True):
        span=x1-x0
        for j in range(count):
            xx=x0+(j+.5)*span/count
            ww=span/count
            # Blue upper glass catches the eaves, cream sky reflection below.
            tone=R.choice(['829eb4','a6b1b9','abb2b5','c0b7a8']) if glass else '675048'
            b(G if glass else W,tone,xx,(y1+y0)/2,zz,ww,y1-y0,.056)
            if glass:
                b(W,'404257',xx,.5*(y1+y0)+(y1-y0)*.242,zz+.042,ww,.513*(y1-y0),.026)
            else:
                for t in range(3):b(W,'483932',xx+(t-1)*ww*.286,(y1+y0)*.5,zz+.052,.028,y1-y0,.033)
            b(W,'604536',xx-ww*.5,(y1+y0)/2,zz+.07,.043,y1-y0,.063)
        for h in [y0,(y1+y0)/2,y1]:
            deck('765440',x0,x1,h,zz+.085,.041,.079)
    stone_base(-4.06,4.06,-4.81,.105,.144)
    b(W,'563b34',0,2.305,-2.37,w,4.36,d,True)
    for sy in (-1,1):
        for j in range(29):
            b(W,tint('6f5143'),sy*4.021,2.185,-4.74+(j+.5)*4.74/29,.044,4.08,.154)
        gable(sy*4.018,-2.37,4.414,4.78,1.407,'594132',sy>0)
        for j in range(13):
            zz=-2.37+(j-6)*.339
            h=1.337-abs(j-6)*.191
            b(W,tint('654638'),sy*4.061,4.42+h*.5,zz,.04,h,.303)
        for k in range(4):
            b(W,'543938',sy*4.069,2.24,-4.633+1.514*k,.08,4.39,.12)
    # Overlapping roof courses with a rolled ceramic nose and tile endcaps.
    for side in (-1,1):
        def pt(u,t,h=.0):return (u,4.421+1.535*t+h,-2.37+side*3.173*(1.-t))
        for j in range(11):
            lo=j/11;hi=(j+1)/11
            face(T,tint('b1b5c0',.07),[pt(-4.41,lo),pt(4.41,lo),pt(4.41,hi),pt(-4.41,hi)][::side])
            join(T,'757482',pt(-4.41,lo,-.015),pt(4.41,lo,-.015),.035,.035)
            join(T,'bfc4ce',pt(-4.41,lo,.01),pt(4.41,lo,.01),.018,.031)
        for j in range(36):
            xx=(j-17.5)*.248
            cyl(T,tint('9ca3b1',.087),pt(xx,0,.019),pt(xx,1,.019),.046,6)
            cyl(T,'b4b8c6',pt(xx,-.011,.011),pt(xx,.014,.011),.063,8)
        for j in range(25):
            xx=(j-12)*.353
            join(W,'825d48',pt(xx,.23,-.2),pt(xx,.005,-.182),.068,.097)
        for u in (-4.445,4.445):
            join(W,'674636',pt(u,0,-.106),pt(u,1,-.106),.226,.165)
            cyl(T,'9899aa',pt(u,0,.04),pt(u,1,.04),.092,9)
        join(W,'594034',pt(-4.46,0,-.112),pt(4.46,0,-.112),.166,.218)
        join(W,'a07b60',pt(-4.50,0,-.161),pt(4.50,0,-.161),.037,.228)
    for h,dep,col in [(5.99,.267,'777986'),(6.064,.301,'9496a6')]:
        b(T,col,0,h,-2.37,9.081,.083,dep)
    roll(T,'aeb4bd',-4.659,4.659,6.167,-2.37,.103)
    for s in (-1,1):
        for i in range(2):
            roll(T,['7d8190','b3bac5'][i],s*(4.44+i*.095),s*(4.545+i*.095),6.12,-2.37,.188-.045*i)
    screen(-3.93,3.94,2.506,4.146,.028,16,True)
    screen(-3.93,3.94,.25,2.129,.026,17,False)
    for u in [-3.96,-2,0,2,3.96]:
        b(W,'593d32',u,2.29,.126,.132,4.328,.116)
        join(W,'684436',(u,1.71,.136),(u,2.215,.707),.093,.109)
    for h in [.218,2.164,4.147]:deck('694739',-4.095,4.085,h,.175,.132,.184)
    deck('845640',-4.114,4.075,2.273,.478,.155,.93)
    deck('59372d',-4.118,4.079,2.185,.946,.079,.11)
    for u in np.linspace(-4.,4.,51):
        b(W,tint('956949'),u,2.751,.845,.048,.77,.052)
    for u in np.linspace(-4.,4.,6):
        b(W,'7b5037',u,2.735,.861,.104,.918,.099)
        b(W,'b79063',u,3.193,.861,.13,.053,.123)
    for h in [2.417,3.117]:deck('ab8055',-4.138,4.138,h,.874,.067,.111)
    for u in [-4.,4.]:
        for j in range(6):b(W,'966847',u,2.752,.145+j*.134,.054,.777,.051)
        b(W,'a47551',u,3.117,.502,.089,.073,.792)
    # Glazed low lean-to and a separate projecting white plaster gable.
    b(P,'e3dac9',5.03,1.491,-.244,2.05,2.945,3.56,True)
    b(C,'a49c91',5.027,.165,-.24,2.088,.336,3.624)
    for u in [4.03,6.025]:
        b(W,'624639',u,1.476,1.566,.104,2.87,.116)
    window(4.684,1.49,1.56,.981,1.192,0,'80614c','8b9dab',5,False)
    b(W,'5b4236',5.655,1.116,1.563,.633,2.197,.1)
    for i in range(6):b(W,'7d5f43',5.407+.1*i,1.134,1.65,.054,2.16,.092)
    hr=roof(5.029,-.232,2.96,3.63,2.22,'a9acb7',True,.469)
    gable(5.03,1.558,2.942,2.092,hr*.694,'716563',True,True,False)
    for j in range(22):
        xx=2.61+.171*j
        join(T,tint('8e95a2'),(xx,2.92,1.486),(xx,2.629,2.045),.077,.179)
    deck('74513f',2.47,6.339,2.559,2.038,.116,.129)
    roll(M,'9b9285',-4.525,4.554,4.301,.943,.054)
    # One tall street pole and wires pierce the sky, not the roof silhouette.
    u,v=1.04,1.51
    cyl(P,'d4cdc1',(u,-.13,v),(u,5.643,v),.101,12,.066)
    cyl(M,'a29e92',(u,.008,v),(u,.129,v),.113,9)
    b(None,'8a826f',u,1.29,v,.182,2.624,.182,True)
    deck('989182',u-.69,u+.69,5.541,v,.078,.084)
    join(M,'726d65',(u,5.138,v),(u-.62,5.513,v),.038)
    for i in [-1,1]:
        cyl(M,'d6d5c3',(u+i*.512,5.561,v),(u+i*.512,5.686,v),.044,7)
        wire((u+i*.512,5.686,v),(6.2+i*.512,7.561,-.67),.245)
    # Rotate only newly emitted vertices and normals; local origins for
    # all the neighbouring buildings, collisions and poles remain intact.
    move_group(start,BALC_YAW,dst=(x,z))
    return 1.535

def lane_end():
    # A short lateral road glimpsed past a pitched low house. The upper
    # white volume sits BEHIND the tiled roof, rather than blocking it.
    x,z=.40,-17.36
    stone_base(x-3.04,x+3.04,z-2.54,z+2.54)
    b(P,'d9cebd',x,1.62,z,5.998,3.195,4.928,True)
    b(W,'876259',x,.248,z+2.476,6.051,.438,.065)
    window(x-.89,1.51,z+2.513,1.111,1.288,0,'866858','757a85',6)
    window(x+1.95,1.292,z+2.512,.969,2.124,0,'6f5549','605669',4)
    window(x-2.55,1.65,z+2.489,.518,.561,0,'72554b','666575',3,False)
    roof(x,z,3.211,6.0,4.95,'7d7e91',False,.38,.28)
    for s in (-1,1):
        cyl(M,'897f77',(x+s*2.976,3.155,z+2.564),(x+s*2.976,.11,z+2.564),.044)
    xx,zz=.88,-22.13
    stone_base(xx-3.31,xx+3.31,zz-2.119,zz+2.119)
    b(P,'e4dece',xx,3.44,zz,6.59,6.88,4.19,True)
    b(P,'d3c6b9',xx,6.853,zz,6.69,.264,4.289)
    b(M,'a59a99',xx,7.011,zz,6.797,.116,4.37)
    for y in (2.043,5.285):
        for j in range(3):
            window(xx+3.306,y,zz+.99*(j-1),.732,1.485,-pi/2,'76665e','665e5c',0,False)
        window(xx+2.417,y,zz+2.114,1.07,1.552,0,'81716d','696073',0,False)
    for j in range(7):
        b(M,'817972',xx+3.09,7.215,zz+.6*(j-3),.034,.416,.034)
    b(M,'6c6563',xx+3.09,7.411,zz,.047,.037,3.681)
    # The lane-end residences retain their original street edge. Ramp and
    # front apron for the store live in the active orientation geometry.


def wire(p,q,slack=.16):
    for i in range(18):
        def f(j):
            t=j/18
            return tuple(a+(b-a)*t-(4*slack*t*(1-t) if k==1 else 0) for k,(a,b) in enumerate(zip(p,q)))
        join(M,'6c6a69',f(i),f(i+1),.024)

def pole(x,z,sign=False):
    cyl(M,'9c9c90',(x,0,z),(x,7.06,z),.138,10,.109)
    b(None,'9c9c90',x,3.012,z,.246,6.022,.237,True)
    cyl(M,'888779',(x,.03,z),(x,.221,z),.163,9)
    for y in (3.41,6.689,6.922):
        join(M,'676a60',(x-.38,y,z),(x+.48,y,z),.072)
        if y>6:
            for o in (-.29,.03,.386):
                cyl(M,'b7aca0',(x+o,y-.012,z),(x+o,y+.127,z),.048,7,.036)
    if sign:
        board_x=x-.09
        b(M,'82695b',board_x,4.679,z+.192,.75,1.01,.114)
        b(B,'e3d7bc',board_x,4.677,z+.263,.697,.946,.062)
        b(B,'ad6359',board_x,4.857,z+.302,.635,.526,.034)
        b(B,'d78879',board_x,4.863,z+.323,.586,.488,.008)
        lettering('ICE',board_x,4.423,z+.301,.139,'837061')
        b(B,'80796a',board_x,4.388,z+.303,.508,.019,.025)
        for y in (4.327,5.007):
            join(M,'7b7166',(x,y,z),(board_x,y,z+.175),.081)
    else:
        for s in (-1,1):
            cyl(M,'7a847e',(x+s*.27,6.179,z+.03),(x+s*.27,6.671,z+.03),.136,9)
            cyl(M,'a6a29a',(x+s*.27,6.664,z+.03),(x+s*.27,6.735,z+.03),.138,9)
    return x,6.96,z

def wall_fence():
    # Reversed shot: plain low blockwork wall, thin vertical garden
    # pickets with only two spars. The tops don't overtake the ivy wall.
    x,a,b1=RAIL; z=(a+b1)*.5
    b(C,'a6a2ac',x,.352,z,.208,.704,b1-a,True)
    b(C,'b0aab4',x,.708,z,.265,.083,b1-a+.04)
    b(F,'363d36',x,.824,z,.044,.032,b1-a+.039)
    b(F,'363d36',x,1.334,z,.044,.034,b1-a+.039)
    for j in range(33):
        zz=a+(b1-a)*j/32
        b(F,'363d36',x,1.040,zz,.021,.622,.021)
    for zz in (a,z,b1):
        b(F,'434640',x,1.033,zz,.066,.683,.066,True)
        b(F,'5a5a54',x,1.386,zz,.079,.031,.079)
    b(None,'968779',x,1.036,z,.108,.621,b1-a,True)
    for j in range(8):
        z0=a+.102+j*.327
        for k in range(3):
            y=.36+.474*k
            bush(x-.264,y,z0+R.uniform(-.10,.10),.245+R.uniform(-.034,.049))
    k=cursor()
    seat(x+.53,b1-.37,.89,.341)
    move_group(k,90.,(x+.53,b1-.37),(x+.53,b1-.37))

def forecourt():
    # Keep a flush, real space between the shallow awning and farther ivy
    # wing. Paving follows its own irregular border; no wall fills the gap.
    y=.0295
    rim=[(1.95,-6.38),(11.02,-6.35),(11.65,6.18),(9.37,7.60),(6.40,7.89),(3.63,6.22),(2.30,2.96)]
    fl=[(x,y,z) for x,z in rim]
    for j in range(1,len(fl)-1):
        tri=[fl[0],fl[j+1],fl[j]]
        face(C,'b2aba7',tri)
        face('HillsideLimits-colonly','858585',tri)
    for a,q in (((3.26,.77),(8.88,.74)),((3.61,3.58),(9.93,3.22)),((6.63,6.84),(11.06,6.40))):
        join(C,'9a928c',(a[0],.031,a[1]),(q[0],.031,q[1]),.008,.008)

    # Joining the opposite property: no direct doorway-to-doorway bay.
    for i in range(3):
        b(C,'aba098',-4.94+i*.76,.018,3.05+i*.06,1.92,.071,2.83-i*.227,True)


def azalea(x,z,u,v):
    n=round(699*v*u+.3)
    for i in range(6):
        a=2*pi*i/6
        for j in range(2):
            theta=.43+j*.37+radians(R.uniform(-6,8))
            x0=x+cos(a)*u*cos(theta);z0=z+sin(a)*u*cos(theta);y0=.142+v*sin(theta)*.76
            cyl(W,'796753',(x,.02,z),(x0,y0,z0),.010,5)
    for i in range(n):
        a=R.uniform(0,2*pi);t=R.uniform(0,pi/2)
        u0=u*cos(t)*R.uniform(.72,1.10)
        c=R.choice(['4a6840','5e8243','728f48','8ba74e','a4ba61','718b49'])
        leaf((x+u0*cos(a),.098+v*sin(t)*R.uniform(.76,1.16),z+u0*sin(a)),R.uniform(.042,.104),c,a)

def bush(x,y,z,r):
    # Independently arched, overlapping sprays, small on the shadow side.
    for i in range(97):
        a=R.uniform(0,2*pi);t=R.uniform(-pi/2,pi/2)
        u=cos(t)*r*R.uniform(.36,1.23)
        c=R.choice(['3b652d','5a8746','638b41','83a74c','88bd45','608b3b'])
        leaf((x+u*cos(a),y+r*sin(t),z+u*sin(a)),R.uniform(.075,.169),shade(c,.91+.54*sin(t)),a,'x' if i%3 else 'z')
def terrain_offsets():
    for p in ((5.553,6.668,.458,.351),(10.534,6.811,.726,.535),(11.94,2.27,.697,.565),(9.29,-5.27,.557,.79),
              
              (3.033,.752,.284,.309),(-5.36,-1.5,.635,.689),(-9.25,-.42,.791,.678),(-8.18,-.91,.741,.812),(2.6,-10.229,.442,.53)):
        azalea(*p)
def build():
    m.ORIGIN=np.zeros(3); m.ROT=np.eye(3); groups.clear()
    shopshell();freezer();vending();banner()
    start=cursor();pale();move_group(start,PALE_YAW,PALE_PIVOT,PALE_PIVOT)
    start=cursor();ivyhouse();move_group(start,IVY_YAW,IVY_PIVOT,IVY_TARGET)
    old_balc();lane_end()
    start=cursor();wall_fence();move_group(start,RAIL_SWIVEL,RAIL[:2],RAIL_START)
    terrain_offsets();forecourt()
    # Leaf masses at the foot of the existing branch, not a graphics matte
    # or a new building. Break up the bright slope behind the real railing.
    # The trees and ferns are on real shoulders, never in the traffic
    # spline or the clear approach to the ivy door. A second layer rooted
    # behind the forecourt breaks the view down to the sea at the quay.
    for x,z,h,r in [(-3.49,8.97,2.83,.91),(3.43,7.91,2.75,.89),(4.23,6.97,2.51,.80),
                     (3.44,10.74,2.31,.85),(4.62,10.44,2.32,.93),(4.82,11.41,2.74,1.04)]:
        for j in range(7):
            a=j*2.4
            u=x+cos(a)*r*.51;v=z+sin(a)*r*.45
            yea=h+R.uniform(-.72,.34)
            cyl(W,'5e5041',(x,h*.51,z),(u,yea-.08,v),.023,7,.012)
            bush(u,yea,v,r*R.uniform(.47,.65))
        cyl(W,'61513e',(x,.012,z),(x,h-.31,z),.064,9,.028)
    for x,z,h,r in [(3.18,9.88,.64,.53),(3.54,9.28,.80,.54),(4.39,10.05,.82,.63)]:
        bush(x,h,z,r)
        azalea(x,z,.38,.43)
    for x,z,w,h in [(6.52,6.43,.32,.57),(8.68,6.52,.35,.59)]:
        azalea(x,z,w,h)
    pts=[pole(-1.45,-14.2),pole(2.64,.55,True),pole(-5.59,-13.79),pole(-9.96,-19.40)]
    for a,q in zip(pts,pts[1:]):
        for d in (-.29,.03,.386):
            wire((a[0]+d,a[1],a[2]),(q[0]+d,q[1],q[2]),.183)
    groups['ShopStructure-colonly']=groups.pop('HillsideLimits-colonly')
    # Prune any ShopIvy / YardGreen triangles that poke inside the hollowed dagashiya interior (3.20..9.25, -5.80..0.0)!
    for gname in ('ShopIvy', 'YardGreen'):
        if gname in groups:
            vs, ns, cs, ids = groups[gname]
            kept = []
            for k in range(0, len(ids), 3):
                a, b_i, c_i = ids[k], ids[k+1], ids[k+2]
                cx_t = (vs[a][0] + vs[b_i][0] + vs[c_i][0]) / 3.0
                cz_t = (vs[a][2] + vs[b_i][2] + vs[c_i][2]) / 3.0
                if 3.22 <= cx_t <= 9.28 and -5.82 <= cz_t <= 0.05:
                    continue
                kept.extend((a, b_i, c_i))
            groups[gname] = (vs, ns, cs, kept)
    out=m.assets/'LittleShop.glb'
    m.export(out)
    raw=out.read_bytes();lenjson=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+lenjson]);data=raw[20+lenjson:]
    doc['asset']['generator']='Island Roads: LittleShop atelier'
    for mat in doc['materials']:
        name=mat['name']
        if name in ['ShopIvyFinish','YardGreenFinish','ShopSignsFinish','CapsulesFinish']:
            mat['doubleSided']=True
        if name=='CapsuleClearFinish':
            mat.update(alphaMode='BLEND',doubleSided=True)
            mat['pbrMetallicRoughness'].update(baseColorFactor=[0.89,.95,1.,.245],roughnessFactor=.23,metallicFactor=.05)
    info=json.dumps(doc,separators=(',',':')).encode()
    info+=b' '*(-len(info)%4)
    out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(info)+len(data),len(info),b'JSON')+info+data)
    (m.assets/'little_shop.json').write_text(json.dumps({
        'origin':[-471.,3.20,-303.],'yaw_degrees':180.,
        'photo_layout':{'store_degrees':STORE_YAW,'ivy_degrees':IVY_YAW,'ivy_door':IVY_TARGET,
            'white_degrees':PALE_YAW,'balcony_degrees':BALC_YAW,'balcony_origin':BALC_ORIGIN,
            'low_rail_ends':[rail((RAIL[0],RAIL[1])),rail((RAIL[0],RAIL[2]))],
            'local_glass_entry':(5.986,.188),
            'local_two_wall_lane':(9.91,-2.85),
            'approximate':True},
        'footprints_xz':{
            'shop':[(3.16,-5.8),(9.31,-5.8),(9.31,.128),(3.16,.128)],
            'ivy_wing':[ivy(p) for p in [(5.598,7.017),(10.996,7.017),(10.996,12.415),(5.598,12.415)]],
            'veranda':[transform(p,BALC_YAW,dst=BALC_ORIGIN) for p in [(-4.,-4.74),(4.,-4.74),(4.,0),(-4.,0)]],
        },
        'runtime_cameras':'res://scripts/main_island.gd QUAY_STARTS'
    },indent=2)+'\n')
if __name__=='__main__':build()
