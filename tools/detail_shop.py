"""Small local repairs for the existing shop, respecting its four plan axes.
Only the post beside the freezer moves, together with its matching collider.
"""
from detail_io import box,tube,beam,face,cuboid,shade,rgb,Mesh,groups
from shop_orientation import ivy,rail,transform,IVY_TARGET,IVY_PIVOT,IVY_YAW,PALE_YAW,PALE_PIVOT
import build_little_shop as art
import numpy as np
import math,random
from math import sin,cos,radians,pi
W,I,G,C,M,P,T,F='ShopWood','ShopIvy','ShopIvy','ShopStone','ShopMetal','ShopPlaster','ShopTiles','ShopFence'
R=random.Random(16214)

def leaf(g,pos,r,theta,c,fall=.0):
    x,y,z=pos
    ct,st=cos(theta),sin(theta)
    def p(u,v,d):
        return (x+r*(ct*u-st*v),y+r*(ct*v+st*u),z+r*(d+u*fall))
    def rib(side,k):
        face(g,shade(c,k),[p(.0,-.88,-.13),p(.0,.486,-.20),p(.39*side,.748,.02),
            p(.753*side,.466,.18),p(.656*side,-.048,.137),p(.511*side,-.312,.08)])
    rib(1.,.83);rib(-1.,1.18)

def shrub(g,x,y,z,rx,ry,rz,count):
    for j in range(count):
        a=j*2.3984;b=R.uniform(-1.,1.)
        u=math.sqrt(1-b*b)*cos(a); v=math.sqrt(1-b*b)*sin(a)
        d=R.uniform(.63,1.)
        col='689445' if b>.22 else '466735' if b>-.43 else '30492c'
        leaf(g,(x+rx*u*d,y+ry*b*d,z+rz*v*d),R.uniform(.064,.144),R.uniform(-2.,2.),
            shade(col,R.uniform(.59,1.25)),R.uniform(-.89,.89))
def vine(path,n,alpha=1.,dense=True):
    prev=None
    for j in range(n):
        t=j/(n-1)
        x,y,z=path(t)
        if prev is not None:tube(W,'534e30',prev,(x,y,z),.011-.006*t,5,.009-.005*t)
        prev=x,y,z
        for k in range(4 if dense else 2):
            a=R.uniform(-.55,.55)+.88*(-1 if k%2 else 1)
            r=R.uniform(.043,.098)*(1.-.46*t*t)
            p=x+sin(a)*r*.83,y+R.uniform(-.071,.071),z+R.uniform(-.071,.025)
            col=shade('66833c' if k%3 else '426435',R.uniform(.46,1.48)*alpha)
            leaf(I,p,r,a*.82,col,R.uniform(-.64,.62))
def court_door():
    # The deeper front rail makes the shaded recess between the leaves
    # visible when looking diagonally under the existing store's awning.
    head=art.cursor()
    for x in (6.52,7.581,8.676):
        cuboid(W,'442e29',x-.045,x+.045,.105,2.308,6.719,6.871)
        cuboid(W,'6c4b39',x-.041,x-.033,.144,2.266,6.704,6.741)
        cuboid(M,'645746',x-.052,x+.053,.114,.163,6.711,6.801)
    for h,w,d,col in [(2.196,.033,.102,'513527'),(2.245,.065,.174,'372827'),(2.319,.091,.205,'604336'),(2.382,.044,.208,'37292a')]:
        cuboid(W,col,6.463,8.747,h-w*.5,h+w*.5,6.825-d,6.83)
    for x in [6.68,8.49]:
        beam(W,'674638',(x,2.077,6.785),(x,2.285,6.564),.067,.061)
    for k in range(44):
        x=6.57+.047*k
        if min(abs(x-q) for q in (6.516,7.574,8.685))<.052:continue
        ht=R.uniform(1.983,2.097)
        cuboid(W,shade('815c46',R.uniform(.76,1.19)),x+.009,x+.017,.193,ht+.083,6.829,6.842)
        cuboid(W,'392421',x-.020,x-.014,.193,2.169,6.825,6.847)
    for x in (7.435,7.719):
        cuboid(M,'5a4f3f',x-.032,x+.033,.928,1.143,6.791,6.827)
        for h in (.963,1.106):
            tube(M,'ba945e',(x,h,6.794),(x,h,6.736),.010,8)
        tube(M,'977851',(x,.96,6.735),(x,1.11,6.735),.013,9)
    for y in [.109,.133]:
        cuboid(M,'927b62',6.485,8.761,y-.005,y+.008,6.688,6.841)
    # Keep the climbing plant attached to the masonry, bend its individual
    # leaf halves in depth and break the repeated horizontal line of the old
    # painted-looking clipped hedge. The two sliding door panels remain clear.
    for j in range(14):
        x=5.54+j*.292
        y=2.53+.155*sin(x*2.54)
        shrub(I,x,y,6.641,.323,.329,.213,85)
        top=R.uniform(3.53,4.30)
        first=x+.11*sin(j)
        lower=R.uniform(.144,1.446) if x<6.47 or x>8.63 else R.uniform(2.217,2.51)
        vine(lambda t:(first+.113*sin(t*8.8+j),top-(top-lower)*t,6.49+.111*sin(3.7*t+j)),23,1.05,False)
    for j in range(14):
        y=.167+.176*j
        for sign in (-1,1):
            x=(6.357 if sign<0 else 8.83)+.067*sin(j*1.13+sign*1.5)
            shrub(I,x,y+.088,6.71,.207+.042*cos(j),.22,.221,52)
    # Two tapered fingers emerge from the left seam of the plaster facade.
    # Branches run behind and in front of the rain pipe at different heights.
    for j in range(17):
        x0=8.846+.102*(j%4);y0=.12+3.74*(j/16)
        a=(1.813 if j<=6 else 1.054 if j<10 else 1.667)*R.uniform(.52,1.1)
        b=R.uniform(.19,1.056)
        vine(lambda t:(x0+t*a,y0+b*t+.085*sin(j+t*9.03),6.678-.133*sin(t*3.1+j*.38)),15,.88)
    for j in range(4):
        x0=8.78+.202*j
        vine(lambda t:(x0+.27*sin(t*6.29+j),.11+3.78*t,6.694-.113*cos(t*9.8+j*1.53)),41,.893)
    for j in range(6):
        shrub(I,9.216+.096*j,.239+.151*j,6.523,.366,.307,.219,83)
    for j in range(7):
        x=5.735+.366*j
        shrub(I,x,3.766+.24*sin(x*3),6.406,.398,.44,.29,76)
    for j in range(6):
        shrub(I,5.546+.036*j,3.916-.641*j,6.861,.232,.597,.34,91)
    # Vary the foot of the plaster. Short skirts die into the existing curb,
    # leaving an open path past the old corner instead of closing the court.
    cuboid(C,'a0907b',9.606,14.354,.022,.173,6.743,6.822)
    for h in (.155,.169):
        cuboid(C,'897c6a',9.592,14.32,h,h+.012,6.735,6.774)
    for x in (9.62,10.123,11.389,12.47):
        y=1.301+(12.91-x)*.508
        tube(M,'675f55',(x,y,6.71),(x,y,6.814),.024,9)
        tube(M,'8d8d82',(x,y,6.701),(x+.049,y-.026,6.701),.062,9)
    art.move_group(head,IVY_YAW,IVY_PIVOT,IVY_TARGET)

def lines(m):
    # The balcony turned but the far ends of its two service lines had
    # turned into the sky with it. Retire those exact two broken spans.
    start=art.cursor()
    for i in [-1,1]:
        art.wire((1.04+i*.512,5.686,1.51),(6.2+i*.512,7.561,-.67),.245)
    art.move_group(start,art.BALC_YAW,dst=art.BALC_ORIGIN)
    m.retire_generated(lambda g,t:np.ones(len(t),bool))
    # Pick up the same two insulators on the veranda, and a new lower
    # transverse arm at the store's existing pole. Neither pole moves.
    beam(M,'686962',(2.64,6.105,-.103),(2.64,6.105,1.203),.067,.082)
    for i in [-1,1]:
        x,z=transform((1.04+i*.512,1.51),art.BALC_YAW,dst=art.BALC_ORIGIN)
        s=.55-i*.512
        tube(M,'b1b3aa',(2.64,6.127,s),(2.64,6.274,s),.047,8,.036)
        beam(M,'706f6a',(2.64,5.82,.55),(2.64,6.102,.55-i*.443),.036,.04)
        art.wire((x,5.686,z),(2.64,6.244,s),.268)
    # The three ends of ShopRoute were 42 cm short of LittleShop.
    # Cover exactly that physical gap; never move the signed junction.
    for dx in (-.29,.03,.386):
        x=-1.45+dx
        beam(M,'686965',(x,6.96,-14.62),(x,6.96,-14.2),.016,.016)
        tube(M,'7d796f',(x,6.96,-14.643),(x,6.96,-14.567),.017,6)

def brace_post(m):
    # The old diagonal W-walk from the sea struck the timber at (5.27,1.69)
    # before reaching the store, not the freezer. Slide the entire post onto
    # the dry side of the freezer without touching the storefront's axes.
    for g,w,d,h,y in [(W,.088,.108,2.112,1.092),(M,.126,.148,.201,.144),
                       ('ShopStructure-colonly',.088,.108,2.112,1.092)]:
        a=m.edit(g);x,v,z=a.T
        sel=(abs(abs(x-5.27)-w*.5)<.00005)&(abs(abs(z-1.69)-d*.5)<.00005)&(abs(abs(v-y)-h*.5)<.00005)
        assert sel.sum()==24,(g,sel.sum())
        a[sel,0]-=.302
        a[sel,2]-=.473
    # A timber bracket returns to the original end of the canopy.
    beam(W,'73513d',(4.966,2.275,1.213),(5.339,2.166,1.716),.089,.081)
    beam(W,'5b4132',(4.968,1.983,1.217),(5.236,2.185,1.584),.069,.065)
    cuboid(M,'9f947c',4.902,5.036,2.081,2.119,1.145,1.286)

def eaves(m):
    # Thin overbuilt wooden headers, NOT the supporting posts. Keep all
    # corrugations and close every mortise at the two raised corners.
    a=m.edit(W);x,y,z=a.T
    aw=2.544-.164*z
    sel=(x>3.001)&(x<9.44)&(z>.725)&(z<2.054)&(y>aw-.206)&(y<aw+.106)
    assert sel.sum()>100
    # Shared coordinates must all move together. At braces and posts the
    # upper tenon follows the beam; their lower endpoints stay put.
    a[sel,1]=aw[sel]+(y[sel]-aw[sel])*.785
    def under(x,z,offset=.0):return x,2.544-.164*z-offset,z
    for x,z in ((3.202,1.69),(4.968,1.217),(9.274,1.89)):
        cuboid(W,'6d4e3d',x-.068,x+.068,2.085,2.544-.164*z-.046,z-.07,z+.067)
        beam(W,'69493b',(x,1.968,z),(x,2.251,z-.302),.032,.057)
    for x0,x1,z in ((3.037,5.393,1.744),(5.405,7.539,.815),(7.563,9.376,1.963)):
        beam(W,'ac8867',under(x0,z+.103,.026),under(x1,z+.103,.026),.116,.037)
        beam(W,'785947',under(x0,z+.108,.086),under(x1,z+.108,.086),.016,.027)
        tube(M,'a6a79d',under(x0,z+.081,-.047),under(x1,z+.081,-.047),.014,8)
        for k in np.linspace(x0+.073,x1-.065,6):
            tube(M,'72685b',under(k,z+.121,.021),under(k,z+.129,.021),.007,6)
    for x,z0,z1,sign in ((5.377,.806,1.75,1),(7.552,.807,1.963,-1)):
        u=x+sign*.079
        for k in range(4):
            beam(W,shade('ba9779',R.uniform(.87,1.09)),under(u,z0,.023*k),under(u,z1,.023*k),.0224,.021)
        beam(W,'937557',under(u,z0,.089),under(u,z1,.089),.013,.037)
        for z in np.linspace(z0+.052,z1-.062,4):
            a=under(u+sign*.01,z,.026)
            tube(M,'756f62',a,under(u+sign*.015,z,.026),.006,6)
    # Folded, recessed returns of the zinc soffit, with real joist spacing.
    for x0,x1,z,n in ((3.121,5.375,1.744,39),(7.575,9.306,1.963,30)):
        for x in np.linspace(x0,x1,n+1):
            beam(M,'71747a',under(x,.823,.001),under(x,z,.001),.012,.009)
    # Slender cream plaster gable on the tilted neighbour. Avoid the thin
    # line of sky between the old wall cap and the roof on its street end.
    first=art.cursor()
    for z in (-.788,-7.197):
        end=z+.037 if z>-.8 else z-.032
        face(P,'f5e6cd',[(10.47,.261,end),(11.531,.261,end),(11.531,2.016,end),
                         (10.998,2.268,end),(10.47,2.016,end)])
        tube(T,'707275',(10.998,2.33,end+.155),(10.998,2.33,end+.196),.057,12,.044)
        tube(T,'aaa39a',(10.998,2.33,end+.195),(10.998,2.33,end+.2),.021,10)
        for sign in (-1,1):
            beam(W,'705244',(10.998,2.274,z+.103),(10.998+.6*sign,1.989,z+.103),.051,.059)
    for x in [10.44,11.555]:
        tube(M,'81796c',(x,2.021,-7.23),(x,2.021,-.812),.027,9)
    # Old main cream block ended at 3.213; the stucco gable started at
    # 3.216. Close that daylight line from both sides, including the returns.
    for z in (.166,-7.027):
        cuboid(P,'d7c7b1',12.011,16.056,3.189,3.248,z-.037,z+.032)
        cuboid(W,'856e58',12.001,16.067,3.187,3.226,z-.041,z+.042)
    for x in (12.031,16.033):
        cuboid(P,'cdbcac',x-.036,x+.037,.113,3.203,.142,.187)
    art.move_group(first,PALE_YAW,PALE_PIVOT,PALE_PIVOT)

def garden():
    # Existing trees at the actual fence grow rounded secondary branches;
    # none crosses the driveway or fills the space between the buildings.
    for x,z,y in [(3.43,7.91,2.13),(3.44,10.74,2.04),(4.62,10.44,2.53),(4.83,11.4,2.45),(4.25,6.96,1.59)]:
        for k in range(6):
            t=2.37*k
            a=x+cos(t)*.597;b=z+sin(t)*.663
            h=y+R.uniform(-.72,.60)
            tube(W,'655743',(x,y*.548,z),(a,h,b),.026,6,.008)
            shrub(G,a,h,b,.529,.53,.552,101)
    # The low azalea beside the pale neighbour used sparse, edge-on leaves
    # and showed through to a bare spoke of branches from a normal eye.
    for i in range(7):
        t=2.401*i
        shrub(G,11.94+.269*cos(t),.211+.091*sin(i),2.27+.215*sin(t),.253,.223,.227,96)
    # Spread from existing trunks above the carriageway; this is not a
    # line of hedge across the road or a screen attached to the camera.
    for x0,z0,x,y,z,r in [(3.44,10.74,2.07,2.805,10.31,.715),
                          (3.44,10.74,1.45,2.984,10.612,.811),
                          (-3.49,8.97,-2.16,2.593,9.044,.607),
                          (4.23,6.97,4.87,1.73,7.72,.485),
                          (4.62,10.44,5.22,1.229,9.833,.678),
                          (4.23,6.97,5.209,.879,7.724,.575)]:
        tube(W,'5e523e',(x0,1.482,z0),(x,y,z),.036,7,.015)
        for i in range(5):
            t=2.346*i
            shrub(G,x+cos(t)*r*.43,y+.118*sin(i),z+sin(t)*r*.57,.53*r,.63*r,.57*r,83)
    # Bind the lower metal rails to the original curved fence; small plinth
    # faces and differentiated joints make the wall read as cut stone.
    c=art.cursor()
    for z in (1.28,2.55,3.82):
        cuboid(M,'77756e',2.738,2.889,.728,.798,z-.072,z+.072)
        for y in (.824,1.334):
            tube(M,'777973',(2.846,y,z),(2.855,y,z),.014,6)
    for y in (.229,.459,.677):
        cuboid(C,'918e91',2.909,2.919,y,y+.007,1.28,3.82)
    for k in range(3):
        for z in np.arange(1.486+k%2*.226,3.811,.48):
            cuboid(C,'938e92',2.909,2.919,k*.227+.01,k*.227+.224,z,z+.008)
    art.move_group(c,art.RAIL_SWIVEL,art.RAIL[:2],art.RAIL_START)

def build(src,dst):
    R.seed(16214)
    groups.clear()
    m=Mesh(src,True)
    # Tame the overexposed apron and the lit red face of the cedar wall.
    a=m.get(C); sel=abs(a[:,1]-.0295)<.00001
    colour=m.edit(C,'COLOR_0');colour[sel,:3]=(colour[sel,:3]*.765).astype('u1')
    x,y,z=m.get(W).T
    c,s=cos(radians(-IVY_YAW)),sin(radians(-IVY_YAW))
    X=(x-IVY_TARGET[0])*c-(z-IVY_TARGET[1])*s+IVY_PIVOT[0]
    Z=(x-IVY_TARGET[0])*s+(z-IVY_TARGET[1])*c+IVY_PIVOT[1]
    sel=(X>6.438)&(X<8.785)&(y>.062)&(y<2.385)&(Z>6.677)&(Z<7.069)
    col=m.edit(W,'COLOR_0')
    col[sel,:3]=(col[sel,:3]*[.784,.806,.79]).astype('u1')
    lines(m)
    brace_post(m)
    eaves(m)
    court_door()
    garden()
    m.save(dst)
