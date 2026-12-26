"""Two small hillside neighbourhoods in world metres. Run after lane_ground.py.
Stone socles follow existing terrain. No changes to the public descent or sea.
The group of buildings below the ridge is invented; it is not a cadastral map.
"""
import random,json
from math import pi,sin,cos,radians,ceil,dist
import numpy as np
import build_lane_upper as m
from lane_ground import sample
from build_lane_upper import face,box,beam,tube,shade,assets
R=random.Random(197408)
H,V,T,S,G='HamHomes','HamGlass','HamRidges','HamStones','HamGardens'
# x z width depth yaw storeys ridge-inset design. Walls pull back from
# the parapets. Separate widths and pitch, not uniformly scaled instances.
layouts=[
 (-602.0,-307.28,6.32,4.73,-4,1,.0,4),
 (-594.35,-307.29,5.12,5.14,89,2,.0,2),
 (-588.17,-307.86,3.36,3.41,-7,1,.36,5),
 (-581.60,-306.83,6.42,4.43,3,2,.18,3),
 (-569.69,-306.82,5.46,4.25,-6,1,.0,0),
 (-563.53,-307.18,5.27,3.47,90,2,.0,6),
 (-555.68,-307.13,7.30,4.69,-1,2,.37,1),
 (-550.03,-298.83,5.63,4.31,83,1,.0,4),
 (-601.82,-316.10,6.07,4.96,-84,2,.23,1),
 (-593.42,-315.61,6.20,4.23,-7,2,0,0),
 (-585.91,-315.89,4.49,3.91,79,1,0,5),
 (-579.72,-315.98,4.27,5.25,-4,2,.0,4),
 (-568.70,-315.39,6.49,5.35,5,2,0,2),
 (-560.43,-316.03,5.26,4.72,97,1,0,3),
 (-553.01,-315.59,5.62,4.11,-7,2,.31,6),
 # Tucked into the steep side hollow behind the solitary original eave.
 (-508.61,-295.65,5.65,4.47,-7,1,0,0),
 (-500.54,-296.41,4.89,4.77,83,1,.0,6),
 (-492.09,-296.88,6.32,4.51,1,2,.33,1),
 (-517.82,-306.12,5.40,4.64,-6,1,.0,3),
 (-505.37,-304.51,5.59,4.62,87,2,.24,3),
 (-496.68,-304.59,6.18,4.53,-5,2,0,5),
 (-488.12,-304.83,5.05,4.27,8,1,.0,4),
]
lots=[]; crowns=[]; detail=[]
def cottage(x,z,w,d,deg,levels,hip,v):
    angle=radians(deg)
    C,K=cos(angle),sin(angle)
    A,B=w*.5,d*.5
    def loc(u,b):return x+C*u-K*b,z+K*u+C*b
    heights=[sample(*loc(u,b)) for u in (-A-.36,0,A+.36) for b in (-B-.36,0,B+.36)]
    y=max(heights)+.067
    def p(u,h,b):
        xx,zz=loc(u,b)
        return xx,y+h,zz
    def cub(g,c,u,h,b,a,t,d,hit=False):
        box(g,c,p(u,h,b),(a,t,d),angle,hit)
    def bar(c,a,b,th,wd=None,g=H):
        beam(g,c,p(*a),p(*b),th,wd)
    def panel(g,c,pts,flip=False):
        face(g,c,[p(*q) for q in (pts[::-1] if flip else pts)])
    # Irregular settling heights. Upper retaining band and a deeper base.
    dz=y-min(heights)+.35
    cub(S,'847e75',0,-dz*.5,0,w+.92,dz,d+.88,True)
    cub(S,'bcb3a1',0,-.073,0,w+1.02,.16,d+1.01)
    cub(S,'9c978f',0,.119,0,w+.13,.236,d+.13,True)
    if dz>1:
        for i in range(1,int(dz/.36)):
            cub(S,'74726c',0,-i*.36,0,w+.933,.023,d+.895)
    wood=('786050','906f5b','765c52','987156','73625d','835e47','695854')[v]
    plaster=('ede6d5','e0d9c1','d8d6d1','f1e7d2','cbb8a3','ddcfb4','ebdec5')[v]
    tile=('9d9fa5','818793','a9a8aa','8b919b','aaa09b','939297','8d9096')[v]
    dark=shade(wood,.52)
    h=.24
    for level in range(levels):
        rise=2.44 if level else (2.76 if w>4 else 2.38)
        a=A-.22*level;b=B-.23*level
        cub(H,plaster if level or v==0 else wood,0,h+rise/2,0,a*2,rise,b*2,True)
        for t in (h+.07,h+rise-.08):
            cub(H,dark,0,t,0,a*2+.085,.134,b*2+.084)
        for side in range(4):
            # Face +z, then +x, -z, -x. Each wall has a distinct cadence.
            u,r=((1,0),(0,1),(-1,0),(0,-1))[side]
            width=a if u else b;depth=b if u else a
            def wall(c,offset,height,lip,ww,hh,dd,g=H):
                cub(g,c,u*offset+r*(depth+lip),h+height,u*(depth+lip)-r*offset,
                    ww if u else dd,hh,dd if u else ww)
            for s in (-1,1):wall(dark,s*(width-.04),rise*.5,.021,.111,rise,.088)
            count=max(2,round(2*width/2.27))
            if not level:
                for j in range(1,int(width*6)):
                    wall(shade(wood,R.uniform(.55,1.02)),2*width*j/int(width*6)-width,rise*.5,.009,.031,rise-.23,.027)
            step=width*2/count
            for j in range(count):
                if j>0: wall(wood,j*step-width,rise*.5,.033,.093,rise,.11)
                door=level==0 and side==0 and j==v%count
                center=(j+.5)*step-width
                if side==2 and (j+v)%2 or (side%2 and j==v%count and level==0):continue
                hh=2.0 if door else (1.26 if level else 1.15)
                base=.035 if door else (.63 if level else .87)
                span=step*(.72 if door else .695)
                mid=base+hh/2
                wall(dark,center,mid,.063,span+.135,hh+.154,.071)
                wall(('98a6b0','828e99','9da8a6','8da0ae')[(j+v+side)%4],center,mid,.101,span,hh,.026,V)
                wall(wood,center,mid,.132,.05,hh,.06)
                wall('b1a596',center,base,.14,span+.18,.058,.147)
                wall('645b57',center,base+hh+.075,.13,span+.17,.085,.169)
                if door:
                    wall(wood,center,.36,.138,span,.66,.058)
                    for k in range(1,7):
                        wall(dark,center+span*(k/7-.5),mid,.156,.031,hh,.039)
                    wall('adaca6',center,-.135,.365,span+.37,.193,.532,S)
                    # Short stone thresholds descend where the side walk slopes.
                    n=0
                    while n<(3 if x==-496.68 else 6):
                        n+=1
                        zoff=B+.493+.248*n
                        diff=y-sample(*loc(center,zoff))
                        if diff<.165*n-.09: break
                        height=-.165*n+.137
                        toe=diff+height+.275
                        cub(S,'a19f96',center,height-toe*.5,zoff,span+.244,toe,.258,True)
                elif level:
                    wall('d8d4c5',center,mid+.32,.126,span,.035,.051)
                    if side==0 and v%2:
                        for k in (-1,1):wall('706d67',center+k*span*.5,.722,.321,.048,.505,.048)
                        wall('827e73',center,.956,.321,span+.08,.052,.051)
        h+=rise
        if levels>1 and not level:
            cub(H,dark,0,h-.114,0,2*a+.64,.142,2*b+.64)
            cub(T,shade(tile,.76),0,h-.032,0,2*a+.77,.075,2*b+.77)
            cub(H,shade(tile,1.17),0,h+.008,0,2*a+.79,.026,2*b+.79)
    # Tiled roofs: sloping ribbons, weathered laps, ceramic ridge, rake & soffit.
    U=a+.57; D=b+.61; E=U*(1-hip)
    rise=D*(.36+.025*(v%4))
    for s in (-1,1):
        def e(pt,dh=0):
            return (pt[0],h+dh+pt[1],pt[2]*s)
        def strip(x1,x2,f):
            return [e((x1,0,D),f),e((x2,0,D),f),e((x2*E/U,rise,0),f),e((x1*E/U,rise,0),f)]
        panel(T,dark,strip(-U,U,-.098),s>0)
        n=round(U*2/.278)
        for j in range(n):
            x1=(2*j/n-1)*U;x2=(2*(j+1)/n-1)*U
            panel(T,shade(tile,R.uniform(.89,1.063)),strip(x1,x2,0),s<0)
            if j>0:
                bar(shade(tile,R.uniform(1.14,1.41)),e((x1,0,D),.017),e((x1*E/U,rise,0),.017),.056,.061,T)
        rows=round(D/.344)
        for j in range(1,rows):
            t=j/rows;f=U*(1-t)+E*t
            bar(shade(tile,.75),e((-f,rise*t,D*(1-t)),.004),e((f,rise*t,D*(1-t)),.004),.015,.025,T)
        bar(dark,e((-U,0,D),-.122),e((U,0,D),-.122),.16,.155)
        bar(shade(tile,.76),e((-U,0,D)),e((U,0,D)),.109,.205,T)
        bar('c8c3bf',e((-U,0,D),-.04),e((U,0,D),-.04),.032,.224,T)
        if hip:
            panel(T,tile,[(U*s,h,-D),(E*s,h+rise,0),(U*s,h,D)],s<0)
        else:
            panel(H,plaster,[(s*a,h,-b),(s*a,h+rise,0),(s*a,h,b)],s<0)
            bar(wood,(s*a,h,0),(s*a,h+rise,0),.116)
            bar(dark,(s*a,h-.02,-b),(s*a,h-.02,b),.117)
        for t in (-1,1):
            bar(wood,e((U*t,0,D),-.1),e((E*t,rise,0),-.1),.175,.172)
            bar(shade(tile,1.12),e((U*t,0,D),.018),e((E*t,rise,0),.018),.115,.215,T)
    bar(shade(tile,.72),(-E-.074,h+rise+.048,0),(E+.074,h+rise+.048,0),.178,.217,T)
    tube(T,shade(tile,1.25),p(-E-.115,h+rise+.144,0),p(E+.115,h+rise+.144,0),.093,8)
    if v in (1,3,6):
        # Household aerials and telephone-wire attachments.
        j=-.54*E
        bar('716d6e',(j,h+rise,0),(j,h+rise+1.48,0),.053)
        bar('605e5c',(j-.5,h+rise+1.43,0),(j+.5,h+rise+1.43,0),.031)
        for i in range(4):
            r=.33-.048*i
            bar('7e7d7e',(j-.4+i*.245,h+rise+1.44,-r),(j-.4+i*.245,h+rise+1.44,r),.026)
    # Gutters, a service box, stone post stubs on the two porch corners.
    for t in (-1,1):
        bar('858487',(t*(A-.13),.24,t*(B+.155)),(t*(A-.13),h-.075,t*(B+.155)),.085)
        cub(S,'938e84',t*(A+.29),.276,B+.266,.199,.57,.219,True)
    cub(H,'aba69c',-A-.14,1.28,B-.46,.324,.48,.34)
    hx=abs(C)*(A+.62)+abs(K)*(B+.62)
    hz=abs(K)*(A+.62)+abs(C)*(B+.62)
    lots.append([x,z,round(hx,3),round(hz,3),round(y,3)])
    detail.append(dict(pad=lots[-1],yaw=deg,storeys=levels,ridge=round(y+h+rise+.236,3)))

def path(a,b,width=1.38,dh=.038):
    # Ground-hugging pavement with warm curb cap and a thin gutter.
    x,z=a; dx=b[0]-x; dz=b[1]-z; n=ceil(dist(a,b)/.49)
    ux,uz=-dz/dist(a,b),dx/dist(a,b)
    def p(j,r):
        u=x+dx*j/n+ux*r; v=z+dz*j/n+uz*r
        return (u,sample(u,v)+dh,v)
    d=width*.5
    for j in range(n):
        for l,r,c in [(-d,-d+.106,'bbb6ae'),(-d+.106,-d+.17,'7d7b73'),(-d+.17,d-.13,'dbd1be'),(d-.13,d,'c7c1b5')]:
            face(S,shade(c,R.uniform(.98,1.01)),[p(j,l),p(j,r),p(j+1,r),p(j+1,l)])
def azalea(x,z,r):
    y=sample(x,z)
    for i in range(3):
        a=x+(i-1)*r*.51;b=z+R.uniform(-.21,.21)
        t=r*(1-i*.1)*R.uniform(.81,1.04);u=t*R.uniform(.89,1.34)
        Y=y+u*.67
        crowns.append([round(f,3) for f in (a,Y,b,t,u,t)])
        def ring(j,phi):
            rad=t*cos(phi)
            return (a+rad*cos(j*pi/4),Y+u*sin(phi),b+rad*sin(j*pi/4))
        for j in range(8):
            for phi0,phi1,c in [(-1.31,-.24,'547145'),(-.24,.49,'668940'),(.49,1.13,'82a448'),(1.13,pi/2,'a5ba52')]:
                face(G,shade(c,R.uniform(.86,1.21)),[ring(j,phi0),ring(j,phi1),ring(j+1,phi1),ring(j+1,phi0)])

def build():
    m.ORIGIN=np.zeros(3);m.ROT=np.eye(3);m.groups.clear()
    for values in layouts:cottage(*values)
    for i,(x,z,hx,hz,y) in enumerate(lots):
        for j,(a,b,hu,hv,h) in enumerate(lots[:i]):
            assert abs(x-a)>=hx+hu or abs(z-b)>=hz+hv,('roof overlap',i,j)
    # Gardens and lanes are grouped by contour. Leave a crossing for the
    # public path heading towards the waterside at (-575, 3.87, -320).
    path((-605.02,-302.92),(-550.29,-302.92),1.38)
    path((-605.1,-311.32),(-573.3,-311.32),1.43)
    path((-573.3,-311.32),(-550.23,-311.32),1.38)
    path((-575.59,-302.71),(-575.,-320.),1.83,.040)
    path((-550.34,-302.72),(-550.34,-311.39),1.21,.046)
    path((-517.81,-301.27),(-511.06,-300.32),1.12)
    path((-511.06,-300.32),(-487.9,-300.66),1.33)
    R.seed(923)
    for p in [(-604.52,-304.1,.62),(-588.38,-304.13,.84),(-577.97,-310.16,.67),(-573.34,-305.89,.71),(-572.86,-315.41,.76),(-560.62,-307.93,.56),(-550.88,-316.72,.58),(-598.26,-317.76,.71),(-576.53,-313.2,.53),(-512.41,-297.05,.81),(-503.91,-295.06,.65),(-496.21,-296.54,.81),(-501.68,-305.81,.78),(-516.04,-302.33,.59),(-493.35,-301.37,.59)]:
        azalea(*p)
    m.groups['HamBounds-colonly']=m.groups.pop('HillsideLimits-colonly')
    m.export(assets/'LaneHamlet.glb')
    (assets/'lane_hamlet.json').write_text(json.dumps(dict(lots=lots,crowns=crowns,buildings=detail),indent=1)+'\n')
if __name__=='__main__':build()
