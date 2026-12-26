"""Bird White Island school, project-original meshes, local metres (+Z to gate).
Rebuild at repo root: python tools/build_school_shell.py ; requires NumPy.
Reference frames are not source geometry, are never distributed/reprojected.
"""
import struct,json,math,random
from pathlib import Path
import numpy as np
import build_lane_upper as kit
from build_lane_upper import groups,box,face,beam,tube,shade
from math import sin,cos,pi
R=random.Random(427140)
A='B03Paving'; P='B03Plaster'; S='B03Stone'; V='B03Wood'; M='B03Steel'; T='B03Tiles'; W='B03Glass'; G='B03Green'; E='B03Props'; H='B03Fencing'
def B(g,c,a,b,hit=False):
    box(g,c,tuple((x+y)/2 for x,y in zip(a,b)),tuple(y-x for x,y in zip(a,b)),hit=hit)
def beam2(g,c,a,b,t=.12,w=None):beam(g,c,a,b,t,w)
def tub(g,c,p,q,r=.028,n=8,r2=None):tube(g,c,p,q,r,n,r2)
def Q(g,c,x0,x1,y,z0,z1):face(g,c,[(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)])
def rgb(h,f=.12):return shade(h,1+R.uniform(-f,f))
def proxy(name,c,func):
    v,n,k,i0=groups[name]; start=len(v)
    func()
    v,n,k,i0=groups[name]
    sel=i0[next((i for i,q in enumerate(i0) if q>=start),len(i0)):]
    cv,cn,ck,ci=groups[c+'-colonly']; off=len(cv)-start
    cv.extend(v[start:]);cn.extend(n[start:]);ck.extend(k[start:]);ci.extend(i+off for i in sel)
def split_hit(n, fn):
    fn()
    v,norm,c,i=groups.pop('HillsideLimits-colonly')
    k=groups[n+'-colonly']; off=len(k[0])
    for a,b in zip(k[:3],(v,norm,c)): a.extend(b)
    k[3].extend(idx+off for idx in i)
def slab(x0,x1,z0,z1,y,c,h=.18,hit=True,g=A):
    B(g,c,(x0,y-h,z0),(x1,y,z1),hit)
def window(x1,x2,y1,y2,z,n=3,out=1,c='707e83',body=W,frame='aaa598'):
    # Rounded depth of reveals, recessed blue-reflecting glazing and a separate sill.
    def v(g,c,a,b,y,Y,d,h):
        p,q=sorted((z+out*d,z+out*(d+h)));B(g,c,(a,y,p),(b,Y,q))
    v(P,'474747',x1-.048,x2+.048,y1-.069,y2+.06,.006,.062)
    for i in range(n):
        a=x1+(x2-x1)*i/n;b=x1+(x2-x1)*(i+1)/n
        v(body,rgb(c,.136),a,b,y1,y2,.07,.011)
        v(W,'7296b0',a,b,y1+(y2-y1)*.63,y2,.082,.004)
        v(M,frame,a-.021,a+.021,y1-.02,y2+.031,.09,.037)
    v(M,frame,x2-.022,x2+.022,y1-.021,y2+.02,.09,.038)
    for y in (y1,y2):v(M,frame,x1-.045,x2+.046,y-.028,y+.022,.091,.05)
    v(M,'827568',x1-.076,x2+.08,y1-.087,y1-.049,.045,.147)
def roof(x0,x1,z0,z1,r,y,yr,c,style='tiles',hit=True,sides=(-1,1)):
    # Open soffit with continuous slab, separate surface profiles.
    def at(x,t,side,dy=0):
        return (x,y+(yr-y)*t+dy,(z0 if side<0 else z1)*(1-t)+r*t)
    for side in sides:
        if style=='tiles':
            cols=math.ceil((x1-x0)/.34); rows=math.ceil(abs((z0 if side<0 else z1)-r)/.32)
            def grid(i,j):return x0+(x1-x0)*i/cols,j/rows
            for jj in range(rows):
                j0=jj/rows;j1=(jj+1)/rows
                for i in range(cols):
                    X0,X1=grid(i,jj)[0],grid(i+1,jj)[0]
                    cp=(at(X0,j0,side,.0),at(X1,j0,side,.032),at(X1,j1,side,-.013),at(X0,j1,side,-.02))
                    face(T,rgb(c,.14),cp[::side])
                beam2(T,rgb(c,.29),at(x0,j0,side,.002),at(x1,j0,side,.002),.023,.018)
            for i in range(cols+1):
                X=grid(i,0)[0]
                tub(T,rgb(c,.078),at(X,0,side,.026),at(X,1,side,.026),.042,6)
                tub(T,rgb('858f9d'),at(X,-.001,side,.022),at(X,.014,side,.022),.054,8)
        else:
            n=max(4,round((x1-x0)/.62))
            for i in range(n):
                X=x0+i*(x1-x0)/n;Y=x0+(i+1)*(x1-x0)/n
                face(M,rgb(c,.14),[at(X,0,side),at(Y,0,side),at(Y,1,side),at(X,1,side)][::side])
                tub(M,rgb('879dad',.103),at(X,0,side,.02),at(X,1,side,.02),.032,7)
        # Thin plate closes fascia; collision follows the actual slope.
        for d in (.001,-.116):
            p=[at(x0,0,side,d),at(x1,0,side,d),at(x1,1,side,d),at(x0,1,side,d)]
            if d<0:face(V,'695747',p[::(-side)])
            elif hit:face('RoofWalk-colonly','000000',p[::side])
        for x in (x0,x1):
            beam2(V if style=='tiles' else M,'6b5142' if style=='tiles' else 'b8c3ca',at(x,0,side,-.086),at(x,1,side,-.086),.16,.24)
        for j in range(math.ceil((x1-x0)/.61)):
            x=x0+j*.61+.23
            beam2(V,'6f6051',at(x,0,side,-.142),at(x,.159,side,-.127),.089,.099)
        beam2(V,'5e493e',at(x0,0,side,-.102),at(x1,0,side,-.102),.15,.19)
        tub(M,'9ba8b1',at(x0,0,side,-.052),at(x1,0,side,-.052),.066,9)
    tub(M if style=='seam' else T,c,(x0-.106,yr+.044,r),(x1+.106,yr+.044,r),.087 if style=='seam' else .113,11)
def gable(x0,x1,y,yp,z,z0,z1,c,g=P):
    p=[(x0,y,z),(x1,y,z),((x1+x0)*.5,yp,z)]
    face(g,c,p if z==z1 else p[::-1])
def boxpillar(x,y,z,w,h,col='dfdbd7',g=P,hit=False):
    B(g,col,(x-w/2,y,z-w/2),(x+w/2,y+h,z+w/2),hit)
def steps(x0,x1,front,run=.91,rise=.49,n=3,zdir=1):
    for j in range(n):
        z0,z1=sorted([front,front+run*(1-j/n)*zdir])
        slab(x0,x1,z0,z1,rise*(j+1)/n,'b4b4ac',rise/n,True,S)
def fill_under(x0,x1,z,y0,y1,c):
    B(S,c,(x0,y0,z-.151),(x1,y1,z+.078),True)
def ladder(x,y0,y1,z,dir='x',w=.43):
    def p(u,y,d):return (x+d,y,z+u) if dir=='x' else (x+u,y,z+d)
    for s in (-1,1):
        tub(M,'747a77',p(s*w*.5,y0,0),p(s*w*.5,y1+.225,0),.029)
        for y in (y0+.177,y1-.257):
            beam2(M,'656f70',p(s*w*.5,y,0),p(s*w*.5,y,-.208),.059,.041)
    for i in range(max(1,int((y1-y0)/.246))):
        y=y0+.18+i*.246
        tub(M,'8d9a98',p(-w*.49,y,0),p(w*.49,y,0),.017)
def catwalk(x0,x1,z0,z1,ylo,yhi,axis='z'):
    # Short documented maintenance transition: true sloped support, not handrail travel.
    def at(x,z,d=0):return x,ylo+(yhi-ylo)*((z-z0)/(z1-z0) if axis=='z' else (x-x0)/(x1-x0))+d,z
    pts=[at(x0,z0),at(x0,z1),at(x1,z1),at(x1,z0)]
    face(M,'929a97',pts);face('RoofWalk-colonly','000000',pts)
    for a,q in zip(pts,pts[1:]+pts[:1]):
        beam2(M,'6c7979',a,q,.05,.072)
    for x in (x0,x1):
        if axis=='x':break
        for y,d in [(z0,0),(z1,0)]:
            tub(M,'7d8481',at(x,y,.018),at(x,y,.728),.022)
        beam2(M,'88908b',at(x,z0,.719),at(x,z1,.719),.033,.037)
    for i in range(math.ceil((z1-z0)/.11)):
        z=z0+.05+i*.11
        if z<z1:beam2(M,'a4a59a',at(x0,z,.001),at(x1,z,.001),.012,.014)
def chain(x0,z0,x1,z1,b,t,open_at=None):
    # True diamonds with thin steel wires in shared segments. Head/walk collision
    # is a hidden continuous plane distinct from the one operable gate.
    L=math.hypot(x1-x0,z1-z0)
    def at(u,v):
        return x0+(x1-x0)*u/L,v,z0+(z1-z0)*u/L
    segments=[(0,L)] if open_at is None else [(0,open_at[0]),(open_at[1],L)]
    for a,d in segments:
        n=max(1,math.ceil((d-a)/2.18))
        for j in range(n+1):
            u=a+j*(d-a)/n
            x,_,z=at(u,b)
            B(H,'7c8990',(x-.034,b-.025,z-.034),(x+.034,t+.054,z+.034))
            B(M,'c1c4ba',(x-.092,b-.036,z-.092),(x+.092,b+.041,z+.092))
        for y in (b+.039,t):beam2(H,'8d9697',at(a,y),at(d,y),.054,.052)
        pitch=.206
        for sign in (-1,1):
            for k in range(-math.ceil((t-b)/pitch)-1,math.ceil((d-a+t-b)/pitch)+1):
                u=a+k*pitch
                l=max(0,(a-u) if sign>0 else (u-d))
                q=min(t-b,(d-u) if sign>0 else (u-a))
                if q-l>.005:
                    p1=at(u+sign*l,b+l)
                    p2=at(u+sign*q,b+q)
                    w=.0062
                    face(H,'736f70' if sign==1 else '8b9191',[(p1[0],p1[1]-w,p1[2]),(p2[0],p2[1]-w,p2[2]),(p2[0],p2[1]+w,p2[2]),(p1[0],p1[1]+w,p1[2])])
        # Gate openings have no proxy. Canvas is visibly porous; plane just keeps a player from walking through.
        a0=at(a,b);a1=at(d,b);a2=at(d,t);a3=at(a,t)
        for sign in (-1,1):face('PoolFence-colonly','000000',[a0,a1,a2,a3][::sign])
def retaining(x0,z0,x1,z1,lo=-4.05,hi=.151):
    # Battered retaining face with a repeating raised waffle (not a flat decal).
    L=math.hypot(x1-x0,z1-z0);tx,tz=(x1-x0)/L,(z1-z0)/L
    nx,nz=tz,-tx
    def at(u,y,off=0.):
        k=.45*(hi-y)/(hi-lo)+off
        return x0+tx*u+nx*k,y,z0+tz*u+nz*k
    face(S,'aca395',[at(0,lo),at(L,lo),at(L,hi),at(0,hi)])
    face('PoolHold-colonly','000000',[at(0,hi),at(L,hi),at(L,lo),at(0,lo)])
    d=.635;dy=.526
    for j in range(math.ceil((hi-lo)/dy)):
        y=lo+j*dy+.285
        if y+.243>=hi:break
        for i in range(math.ceil(L/d)):
            u=(i+(j%2)*.5)*d
            if u-.315<=0 or u+.315>=L:continue
            a=at(u-d*.47,y,.012);b=at(u,y-dy*.5,.012);c=at(u+d*.47,y,.012);d1=at(u,y+dy*.5,.012)
            q=at(u,y-.037,-.028)
            for side,t in enumerate([(a,b),(b,c),(c,d1),(d1,a)]):
                face(S,rgb(['c4b8ab','a1988f','a59b92','b9aa9a'][side],.136),[t[0],t[1],q])
            for p,s in ((a,d1),(d1,c)):
                beam2(S,'d7cec0',p,s,.036,.049)
    beam2(S,'c3bcb0',at(0,hi+.01),at(L,hi+.01),.095,.212)
def pooldecks():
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
    for i in range(16):
        a0=-42.55+i*.964
        B(H,'b8856d',(a0,.17,10.63),(a0+.948,.716,10.651),True)
        B(M,'96857a',(a0,.166,10.606),(a0+.032,.766,10.672))
    for i in range(3):
        xx=-29.7+3.2*i
        B(E,'e5dbc1',(xx,.163,11.228),(xx+1.811,.375,11.74),True)
        B(E,'548aa1',(xx,.358,11.215),(xx+1.811,.414,11.76))
    for j in range(6):
        xx=-36.9+j*2.259
        B(E,'8dcbdf',(xx,.206,13.089),(xx+.55,.269,13.496))
        B(E,'5d94a7',(xx+.052,.26,13.171),(xx+.495,.305,13.503))
def hut(x0,x1,z0,z1,y=2.64,secondary=False):
    # Box parapet with two genuinely recessed service openings, pale wall
    # in sunlight and gray blue-gray reveals on the patio side.
    c='ded1b1' if secondary else 'd1d7dc'
    slab(x0-.063,x1+.056,z0-.066,z1+.055,y,'b9c5cc',.116,True,P)
    B(P,c,(x0,.16,z0),(x1,y-.118,z1-.171),True)
    B(P,c,(x0,.164,z1-.20),(x1,2.397,z1-.11))
    S0=(x1-x0-.91)/2
    panels=[(x0,x0+.33),(x0+1.26,x0+S0+.55),(x1-1.23,x1-.0)]
    for X,Y in panels:B(P,c,(X,.17,z1-.13),(Y,2.06,z1))
    B(P,c,(x0,2.05,z1-.14),(x1,y-.103,z1))
    for X,Y in [(x0+.33,x0+1.26),(x0+S0+.55,x1-1.23)]:
        B(W,'476071' if not secondary else '5b6470',(X,.173,z1-.103),(Y,2.057,z1-.088))
        B(M,'6e8189',(X+.061,.174,z1-.08),(Y-.061,1.619,z1-.065))
        B(M,'b0b3af',(Y-.13,.96,z1-.061),(Y-.1,1.067,z1-.022))
    B(P,'b2bdc5',(x0,2.075,z1),(x1,2.089,z1+.011))
    B(P,'a9b5bc',(x0-.015,2.075,z0+.016),(x0+.015,2.086,z1))
    for s in (x0-.04,x1+.05):
        tub(M,'939ca5',(s,.165,z0+.047),(s,y-.035,z0+.047),.038,9)
def canopy():
    roof(-22.52,-17.98,2.72,6.48,4.6,2.64,3.08,'8ea7bb','seam')
    for xx in (-22.27,-20.31,-18.29):
        for z in (2.95,6.29):
            boxpillar(xx,.165,z,.129,2.38,'6e5749',V,True)
            beam2(V,'705849',(xx,1.948,z),(xx+.55*(1 if xx<-20 else -1),2.515,z),.079,.085)
        beam2(V,'59493e',(xx,2.54,2.883),(xx,2.54,6.346),.12,.102)
    for zz in (2.95,6.28):
        for x in (-21.76,-19.95,-18.74):
            B(V,'795d48',(x-.66,.194,zz-.239),(x+.66,.248,zz+.111),True)
            for s in (-1,1):boxpillar(x+s*.494,.165,zz-.07,.079,.083,'6a533e',V)
    catwalk(-19.52,-18.43,6.41,6.832,2.64,2.64)
    catwalk(-18.58,-17.46,1.57,2.817,2.64,2.64)
    catwalk(-18.08,-17.15,-.23,1.57,2.80,2.64)
    ladder(-17.45,2.8,4.151,-.46,'z')
    ladder(-19.83,.16,2.64,8.35,'x')
def pool():
    pooldecks()
    hut(-19.6,-15.6,5.8,10.8)
    hut(-33.4,-26.94,6.18,10.1,2.38,True)
    canopy()
def plasterwall(g,c,x0,x1,z,y0,y1,d):
    B(g,c,(x0,y0,z-d),(x1,y1,z),True)
def gym():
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
    B(P,'f0eee9',(ax-.047,2.991,zf-.32),(bx+.06,3.093,zz+.028))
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
    ladder(xr+.179,3.031,6.862,zf+.06,'x')
    # The gym's strong orthogonal wall is read 10° obliquely from the
    # gate. The hinge is its right-front pier; the raised passage follows
    # that wall at its back, while the field remains aligned to the school.
    a=math.radians(10.1);ca,si=cos(a),sin(a)
    for g,(vs,ns,cs,ix) in groups.items():
        for j in range(before.get(g,0),len(vs)):
            x,yy,z=vs[j];u,v,w=ns[j]
            dx,dz=x-xr,z-zf
            vs[j]=(xr+dx*ca-dz*si,yy,zf+dx*si+dz*ca)
            ns[j]=(u*ca-w*si,v,u*si+w*ca)
def hall():
    # Narrow, suspended rear passage documented by the overview. The
    # open floor underneath is not a second school frontage.
    x0,x1,z0,z1=-20.76,-9.38,-10.52,-5.864
    slab(x0-.10,x1+.05,z0,z1,3.491,'d8d8d5',.344,True,P)
    for j in range(6):
        x=x0+.11+j*(x1-x0-.22)/5
        for zz in (z0+.12,z1-.081):
            B(P,'d8d9de',(x-.085,.084,zz-.093),(x+.085,5.624,zz+.103),True)
            B(P,'eeeae6',(x-.117,.085,zz-.128),(x+.117,.205,zz+.13))
    # Pale suspended parapet and clear opening above. Roof and bridge
    # stop at the buildings instead of extending along their façades.
    for z,sg in ((z1,1),(z0,-1)):
        B(P,'e5e3e0',(x0+.012,3.51,z-.096),(x1-.017,4.574,z+.09),True)
        B(P,'c1c8ce',(x0+.01,3.302,z-.132),(x1-.013,3.517,z+.11))
        B(P,'e8e8e8',(x0+.003,4.532,z-.114),(x1-.003,4.606,z+.115))
        B(P,'c5c8ca',(x0+.005,5.52,z-.098),(x1-.007,5.608,z+.099))
        for k in range(5):
            xx=x0+.164+k*2.376
            B(M,'919fa6',(xx,5.12,z+.1*sg-.015),(xx+2.164,5.187,z+.1*sg+.012))
            for i in (0,1,2,3):
                xxx=xx+.091+i*.644
                B(M,'b6bfc3',(xxx,4.592,z+.1*sg-.01),(xxx+.024,5.513,z+.1*sg+.022))
    roof(x0-.201,x1+.065,z0-.268,z1+.249,-8.37,5.598,6.111,'9eafbb','seam')
    # Authored low maintenance strip for the existing episode-inspired
    # foothold, behind the pool; it is not the tall crossing above.
    # Rooftop E/step anchors are kept at exact legacy surface heights.
    xx0,xx1=-18.971,-9.529
    roof(xx0,xx1,-3.758,-2.218,-2.88,4.537,4.661,'969e9e','seam')
    for x in (xx0+.247,-14.54,xx1-.203):
        for zz in (-3.602,-2.354):
            boxpillar(x,.041,zz,.089,4.455,'a1a7aa',M,True)
        beam2(M,'889297',(x,4.416,-3.602),(x,4.416,-2.354),.069,.098)
    beam2(M,'969d9d',(xx0,4.436,-2.354),(xx1,4.436,-2.354),.058,.089)
    def slat(x0,x1,z0,z1,y0,y1):
        u=[(x0,y0,z0),(x0,y1,z1),(x1,y1,z1),(x1,y0,z0)]
        if z0>z1:u=u[::-1]
        face(M,'9daab1',u)
        face('RoofWalk-colonly','000000',u)
        for x in (x0,x1):
            beam2(M,'8a9a9f',(x,y0,z0),(x,y1,z1),.053,.063)
        for j in range(8):
            t=j/8; z=z0+(z1-z0)*t; h=y0+(y1-y0)*t
            beam2(M,'8b9ca3',(x0,h+.005,z),(x1,h+.005,z),.018,.022)
    slat(-18.148,-16.787,-.918,-2.225,4.215,4.537)
    slat(-11.009,-9.58,-3.70,-4.36,4.545,4.461)
    # Same height/platform connects to west-school side ladder.
    catwalk(-10.84,-9.335,-5.24,-4.197,4.461,4.461,'x')
    ladder(-9.533,4.461,6.863,-4.623,'x')

def dormer(x,z):
    # Reserve the obvious twin protruding silhouettes on the central roof.
    # They are sealed at this phase; no attics/interaction implied by these panes.
    yl,yr=8.35,9.91
    B(V,'7e6251',(x-.557,yl,z-1.08),(x+.557,yr-.47,z+.051),True)
    gable(x-.56,x+.56,yr-.471,yr-.045,z,z-.94,z,'96755c',V)
    window(x-.354,x+.354,8.769,9.251,z+.054,2,1,'6d8eac',W,'d6c0a2')
    h=yr-.021; a=.762
    for sg in (-1,1):
        for j in range(5):
            zz=z+.12-j*.271
            p=[(x+sg*a,h-.537,zz),(x,h,zz),(x,h,zz-.33),(x+sg*a,h-.537,zz-.33)]
            face(T,rgb('7d7d8a'),p[::(-sg)])
            beam2(T,'9d9ba2',p[0],p[1],.064,.076)
        beam2(V,'704b3e',(x+sg*a,h-.514,z+.12),(x,h+.013,z+.12),.144,.163)
        beam2(T,'969aa4',(x+sg*a,h-.431,z+.16),(x,h+.079,z+.16),.072,.093)
    tub(T,'85919f',(x,h+.064,z-1.26),(x,h+.064,z+.205),.087,10)
def school():
    a,b,z0,z1=-9.4,35.07,-12.3,-3.9
    st=6.401
    slab(a-.21,b+.17,z0-.239,z1+.258,.14,'a39a8f',.267,True,S)
    B(V,'8b7564',(a,.14,z0),(b,st,z1),True)
    for side,z in ((1,z1),(-1,z0)):
        # Narrow lapboards, a readable inset reveal on each grouped set,
        # and posts exactly between classroom bays, not at arbitrary gaps.
        for j in range(44):
            h=.179+(j+.5)*.141
            for lo,hi in [(a,-4.979),(-4.979,-.935),(-.935,3.113),(3.113,6.977),
                          (10.377,14.57),(14.57,18.64),(18.64,22.73),(22.73,26.82),(26.82,30.91),(30.91,b)]:
                col=rgb('ad9175',.114) if j<24 else rgb('b79f84',.094)
                B(V,col,(lo+.006,h-.068,z-.023),(hi-.007,h+.067,z+.03))
                B(V,shade(col,.68),(lo+.009,h-.076,z+side*.031-.015),(hi-.011,h-.065,z+side*.031+.016))
        for y in (.233,3.103,6.283):
            B(V,'796657',(a-.077,y-.032,z-.088),(b+.074,y+.067,z+.078))
        for j,x in enumerate([-8.571,-4.603,-.522,3.566,10.793,14.88,18.97,23.06,27.14,31.233]):
            if x+2.791>b:continue
            for k,y in enumerate((1.252,4.774)):
                ht=1.193 if k==0 else .983
                window(x,x+2.793,y,y+ht,z+side*.038,3,side,'658195' if k else '577683',W,'afa592')
                B(V,'857264',(x-.029,y+ht+.029,z-.045),(x+2.836,y+ht+.107,z+.092))
        for x in (a+.071,-4.997,-.916,3.107,6.985,10.386,14.568,18.65,22.731,26.821,30.902,b-.071):
            boxpillar(x,.177,z+.034*side,.098,6.195,'927a65',V)
    for x in (a+.262,-1.01,6.922,10.411,22.773,b-.189):
        tub(M,'7b777d',(x,6.357,z1+.251),(x,6.113,z1+.09),.037,10)
        tub(M,'8c8887',(x,6.113,z1+.09),(x,.171,z1+.091),.033,9)
    for x,sg in ((a,-1),(b,1)):
        for j in range(37):
            y=.178+j*.168
            B(V,rgb('977f69',.12),(x-.03,y,z0),(x+.03,y+.151,z1))
        face(V,'8a7160',[(x,6.41,z0),(x,6.41,z1),(x,8.512,-8.1)][::(-sg)])
        for j in range(20):
            z=z0+.13+j*.42;hh=(1-abs(z+8.1)/4.3)*2.065
            B(V,rgb('957961',.123),(x-.042,6.385,z-.025),(x+.042,6.399+hh,z+.29))
    # Main-wing slate stops at the enclosed clock-wing loft. Solid copper
    # roof seams are outboard of the room instead of cutting through it.
    roof(a-.32,6.89,-12.66,-3.54,-8.1,6.42,8.52,'898993','tiles')
    roof(10.43,b+.36,-12.66,-3.54,-8.1,6.42,8.52,'898993','tiles')
    roof(6.89,10.43,-12.66,-9.50,-9.50,6.42,7.875,'898993','tiles',sides=(-1,))
    # Narrow face at the junction rises as a coherent clock gable behind entrance porch.
    cx=8.66;ctz=-3.16
    B(V,'8c705b',(cx-1.716,.141,-9.51),(cx+1.715,7.402,ctz),True)
    for y in np.arange(.21,8.85,.144):
        B(V,rgb('ae9176',.104),(cx-1.719,y-.058,ctz-.021),(cx+1.719,y+.062,ctz+.035))
    gable(cx-1.717,cx+1.717,8.84,9.961,ctz,-7.48,ctz,'9f8266',V)
    window(cx-1.052,cx+1.052,.5,2.578,ctz+.039,2,1,'597581')
    window(cx-.897,cx+.896,4.118,5.371,ctz+.039,2,1,'608199')
    window(cx-.641,cx+.64,6.827,7.76,ctz+.039,2,1,'6e91a4')
    for s in (-1,1):
        x=cx+s*1.821
        boxpillar(x,.414,-1.94,.132,2.632,'dfdcd0',P,True)
        B(P,'c1b7a8',(x-.142,.43,-2.074),(x+.142,.538,-1.813))
    steps(cx-2.421,cx+2.421,-2.547,1.01,.478,4)
    slab(cx-2.114,cx+2.111,-3.356,-1.55,3.174,'d3cfc2',.232,True,P)
    for h in (3.254,3.879): B(P,'d2cec2',(cx-2.065,h-.035,-1.586),(cx+2.065,h+.033,-1.529))
    for j in range(36):
        x=cx-2.04+j*.116
        B(P,'cdcbc0',(x-.017,3.173,-1.567),(x+.017,3.872,-1.536))
    tub(M,'69635a',(cx,8.827,ctz+.04),(cx,8.827,ctz+.156),.515,32)
    tub(P,'e9e8df',(cx,8.827,ctz+.15),(cx,8.827,ctz+.19),.46,32)
    for j in range(12):
        ang=2*pi*j/12
        tub(M,'5e5b58',(cx+.399*sin(ang),8.827+.399*cos(ang),ctz+.198),(cx+.399*sin(ang),8.827+.399*cos(ang),ctz+.205),.0165,7)
    beam2(M,'545354',(cx,8.827,ctz+.215),(cx-.109,9.062,ctz+.215),.024,.016)
    beam2(M,'545354',(cx,8.827,ctz+.217),(cx+.236,8.969,ctz+.217),.016,.014)
    from school_attic_shell import fill_attic
    fill_attic(globals())
def courtyard():
    slab(-14.19,35.49,-18.92,20.00,.008,'c7baa0',.16,True)
    slab(-40.6,-14.19,-25.40,5.19,.013,'cec1a7',.16,True)
    # Off-site apron and drainage are a continuous ground mesh (build_campus_singlegrade).
    # CampusVerge owns the forecourt gate, posts and outer rails.
    for z in (-1.927,2.23,16.445):
        for x in (-5.814,0.614,15.188,24.688,30.655):
            if z>8 and x<15:continue
            if z<0 and abs(x-9)<5:continue
            if z>0 and z<10:continue
            slab(x-1.387,x+1.388,z-.35,z+.352,.072,'b8b4a7',.082,True,S)
            slab(x-1.314,x+1.313,z-.278,z+.279,.082,'d6cbbb',.025,True,A)
    for x,z in [(6.031,3.499),(-24.59,-.315),(18.712,-1.47)]:
        B(V,'8d7052',(x-.821,.376,z-.178),(x+.822,.446,z+.181),True)
        for sg in (-1,1):
            boxpillar(x+sg*.63,.022,z,.083,.367,'736657',V)
    for xx,zz in [(-13.84,24.81),(-36.86,6.109),(30.72,24.2)]:
        tub(M,'84888a',(xx,.016,zz),(xx,3.18,zz),.055,8,.034)
        tub(P,'e8e7d7',(xx,3.1,zz),(xx,3.31,zz),.12,12,.095)
    # One low original-style climbing frame near the detached hut.
    for i in range(9):
        z=-.548+i*.245
        pts=[(-28.25+1.17*math.cos(j*pi/14),.051+1.29*math.sin(j*pi/14),z) for j in range(15)]
        for p,q in zip(pts,pts[1:]):tub(M,'8b9a9b',p,q,.026,6)
    for j in (2,5,8,11,13):
        q=j*pi/14;x=-28.25+1.17*cos(q);y=.051+1.29*sin(q)
        tub(M,'92a0a1',(x,y,-.548),(x,y,1.411),.024,8)
def plants():
    def crown(x,y,z,r,k):
        for j in range(k):
            a=2*pi*R.random();v=R.uniform(-1.,1.)
            m=r*math.sqrt(1-v*v)*R.uniform(.5,1.165);u=r*R.uniform(.104,.242)
            c=R.choice(['304e2e','547441','71974a','83a354','9cbd67'])
            x0=x+cos(a)*m;z0=z+sin(a)*m;y0=y+v*r*.86
            ps=[]
            for idx in range(6):
                h=idx*pi/3
                ps.append((x0+u*cos(h),y0+u*.82*sin(h),z0+u*.33*cos(h+a)))
            face(G,rgb(c,.27),ps)
    for x,z,h in [(-40.35,1.95,5.53),(-37.75,.59,4.83),(-38.93,3.58,5.84),(-42.19,8.87,4.82),
                  (-40.19,-8.86,6.34),(32.58,19.17,4.39),(28.31,23.01,4.98),(32.7,23.99,5.22),
                  (-6.80,28.68,3.58),(35.18,-14.98,6.14)]:
        tub(V,'796750',(x,-.006,z),(x+.23,h*.798,z),.122,9,.069)
        for j in range(7):
            a=j*2.39;u=.865+.211*sin(j*5.83)
            x0=x+u*cos(a);z0=z+u*sin(a)
            y=h*R.uniform(.646,.968)
            tub(V,'796750',(x,h*.52,z),(x0,y,z0),.036,7,.018)
            crown(x0,y,z0,1.01 if j<3 else .81,185)
def build():
    kit.ORIGIN=np.zeros(3); kit.ROT=np.eye(3);groups.clear()
    pool();courtyard();gym();school();hall();plants()
    raw=Path('assets/village/B03_School.glb')
    kit.export(raw)
    b=raw.read_bytes(); n=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+n]);end=b[20+n:]
    doc['asset']['generator']='Bird White Island: hillside school shell atelier'
    for mat in doc['materials']:
        if mat['name'] in [G+'Finish',H+'Finish',M+'Finish',A+'Finish']:mat['doubleSided']=True
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    raw.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(end),len(j),b'JSON')+j+end)
    a={'gate':[-8.35,0,20.0], 'footprint':[-44.15,36.,-19.,29.81],
    'pool_water':[[-41.75,.022,13.],[-16.75,.022,23.08]],
    'fence_vault':[[-12.98,0.,17.4],[-15.55,.16,17.4]],
    'pool_gate':[-14.18,.16,8.635],
    'hut_climb':[[-20.22,.16,8.35],[-18.91,2.64,8.35]],
    'hut_span':[-18.95,2.64,6.6],
    'blue_climb':[[-17.45,2.8,.12],[-17.45,4.26,-1.1]],
    'gable_climb':[[-10.2,4.461,-4.63],[-8.75,6.981,-4.72]],
    'gate_width':4.102,
    'attic_entry':[[6.44,7.801,-6.54],[7.955,7.42,-6.54]],'attic_crawl_y':7.895,
    'attic_outlook':[7.225,7.56,-4.59],'attic_eye':[7.225,8.889,-4.59],
    'attic_sash_nodes':['SchoolSashTimber','SchoolSashGlass'],'attic_sash_throw_y':1.28,
    'attic_sash_hi':9.135}
    Path('assets/village/school_shell.json').write_text(json.dumps(a,indent=2)+'\n')
if __name__=='__main__':build()
