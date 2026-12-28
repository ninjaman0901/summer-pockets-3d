"""Original modular Japanese seaside street kit for the standalone walk.
Dimensions in metres. Each house is constructed in its own local facade frame."""
from math import pi,sin,cos,atan2,hypot,ceil,tau
import random
import numpy as np
from anime_mesh_lib import MeshBuilder, shade, rgb
from kato_lots import lots

W,T,S,P,M,G,A,B = ('TimberWood','KawaraRoof','Stonework','PlasterWall',
                  'MetalTrim','WindowGlass','StreetCast','SplitStone')
PILE='PortAlleysSolids-colonly'
PAL={
# lime, cedar planks, framing, ceramic tile
'tea':('dfd3bd','684a38','433329','4c555e'),
'chalk':('e7e1ce','857166','58423c','63666a'),
'umber':('c9b69e','523c34','392826','4c4f57'),
'white':('f0ebe2','746259','4e423e','505c6b'),
'store':('bfb29d','4b3b36','392c28','575a61'),
'cedar':('d2c1ab','674a3e','3b2c28','5b5d64')}
def local(seed=1):
    return MeshBuilder(seed=seed,col_name=PILE)
def world(x,z,y,nx,nz,u,v,t):
    return (x+nz*u+nx*t,y+v,z-nx*u+nz*t)
def stamp(dst,src,x,z,y,nx,nz):
    # Sign convention: +Z is OUT. Do not yaw a building after generating its collider.
    mat=np.array([[nz,0.,-nx],[0.,1.,0.],[nx,0.,nz]])
    for key,(p,n,c,ind) in src.groups.items():
        if not len(ind):continue
        v,nor,col,ix=dst.groups[key];o=len(v)
        v.extend((np.asarray(p)@mat+[x,y,z]).tolist())
        nor.extend((np.asarray(n)@mat).tolist())
        col.extend(c)
        ix.extend((np.asarray(ind)+o).tolist())
def solid(m,g,c,x,y,z,w,h,d,**kw):
    m.box(g,c,(x,y,z),(w,h,d),**kw)
def fascia(m,x0,x1,y,z,c='41342a'):
    solid(m,W,c,.5*(x0+x1),y,z,x1-x0,.13,.10,bot_ao=.56)
def masonry(m,a,b,y0,y1,z,c='88877d',scale=.36):
    """Hand-sized, skewed split granite coursing with sun and occlusion bevels."""
    if y1-y0<.12 or b-a<.22:return
    nr=max(1,round((y1-y0)/scale));h=(y1-y0)/nr
    size=scale*m.rng.uniform(1.43,1.92)
    for j in range(nr):
        x=a
        while x<b-.08:
            w=min(b-x,size*m.rng.uniform(.72,1.35)*(.55 if x==a and j%2 else 1))
            if b-x-w<.21:w=b-x
            u=x+w/2;v=y0+(j+.5)*h
            r=m.rng.uniform; lo=-w*.5;hi=w*.5;bot=-h*.5;top=h*.5
            # Unequal chamfers: exposed, weathered stones, not uniform brickwork.
            pts=[(lo+r(.03,.11),bot+.012),(hi-r(.05,.12),bot+r(.008,.03)),
                 (hi-.009,bot+r(.05,.13)),(hi-.014,top-r(.03,.12)),
                 (hi-r(.07,.13),top-.012),(lo+r(.05,.17),top-r(.009,.03)),
                 (lo+.009,top-r(.04,.13)),(lo+.01,bot+r(.025,.12))]
            f=[(u+t,v+k,z) for t,k in pts]
            dep=r(.038,.082)
            q=[(u+t*.89,v+k*.83,z+dep) for t,k in pts]
            col=m.tint(c,.29)
            m.face(S,col,q)
            for n in range(8):
                m.face(S,shade(col,1.18 if n in (3,4) else .87 if n in (2,5) else .65),[f[n],f[(n+1)%8],q[(n+1)%8],q[n]])
            x+=w
def boards(m,x,y,z,w,h,c,step=.17):
    count=max(2,round(w/step));space=w/count
    solid(m,W,shade(c,.48),x,y,z-.013,w,h,.046)
    for i in range(count):
        u=x+(i-(count-1)/2)*space
        solid(m,W,m.tint(c,.16),u,y,z+.017,space-.007,h,.03,bot_ao=.72,top_ao=.86)
        if i%5==2:
            solid(m,W,shade(c,.67),u+space*.41,y,z+.035,.018,h,.026)
def window(m,x,y,z,w,h,timber,wood,seed,door=False):
    solid(m,W,timber,x,y,z,w+.13,h+.13,.13,bot_ao=.76)
    glass=['536a76','6e8389','8798a3','405463'][seed%4]
    panes=3 if w>2.1 else 2
    for i in range(panes):
        cx=x+(i-(panes-1)/2)*w/panes
        solid(m,G,m.tint(glass,.13),cx,y,z+.071,w/panes-.066,h-.04,.035,bot_ao=.47,top_ao=1.15)
        if seed%3!=2:
            solid(m,G,'a2aaa7',cx,y+h*.34,z+.093,w/panes-.09,.135,.018)
        if i:
            solid(m,W,timber,cx-w/panes*.5,y,z+.094,.041,h,.054)
    for k in (-1,1):
        solid(m,W,wood,x+k*(w/2+.02),y,z+.082,.064,h+.13,.093)
        solid(m,W,wood,x,y+k*(h/2+.023),z+.09,w+.156,.066,.13)
    solid(m,W,timber,x,y+h*.265,z+.108,w,.041,.046)
    if door:
        solid(m,W,wood,x,y-h*.41,z+.13,w+.048,h*.185,.052)
        for k in range(13):
            solid(m,W,timber,x+(k-6)*w/13,y,z+.145,.022,h,.037)
        solid(m,M,'b9a585',x+.133,y+.07,z+.185,.03,.27,.037)
    else:
        solid(m,W,timber,x,y-h*.5-.09,z+.112,w+.262,.083,.213)
        if seed%3==1:
            for i in range(9):
                solid(m,M,'615f5d',x+(i-4)*(w*.118),y-h*.245,z+.216,.014,h*.415,.014)
            solid(m,M,'727075',x,y-h*.033,z+.214,w+.16,.037,.047)
def lean(m,x,y,z,w,depth,tile,red=False):
    # Uneven eave, rolled tiles, brackets, gutter and flashing.
    fall=depth*.21
    for a,b in [(y-.06,'443330'),(y,tile)]:
        m.face(T,b,[(x-w/2,a,z),(x-w/2,a-fall,z+depth),(x+w/2,a-fall,z+depth),(x+w/2,a,z)])
    fascia(m,x-w/2,x+w/2,y-fall-.077,z+depth-.03,'57382e')
    solid(m,M if red else T,tile,x,y-fall-.02,z+depth,w+.04,.066,.065)
    n=max(4,round(w/(.37 if red else .248)))
    for k in range(n):
        xx=x+w*((k+.5)/n-.5)
        m.beam(M if red else T,shade(tile,1.22),(xx,y+.02,z),(xx,y+.02-fall,z+depth+.043),.036 if red else .061,.043 if red else .081)
        if k%3==0:
            m.beam(W,'594134',(xx,y-.125,z),(xx,y-fall-.11,z+depth-.04),.068,.063)
    for k in [-1,1]:
        xx=x+k*(w/2-.24)
        m.beam(W,'48332a',(xx,y-.52,z),(xx,y-fall-.095,z+depth*.75),.069,.061)
def roof(m,w,d,y,rise,tile,timber,plaster,axis=0):
    # Distinct short and long gables. Positive local Z is the front.
    aw=(d if axis else w)*.5
    span=(w if axis else d)*.5
    awn=aw+.39;over=span+.59
    def pt(u,h,k):return (k if axis else u,y+h,(u if axis else k)-d*.5)
    for side in [-1,1]:
        m.face(P,plaster,[pt(side*aw,-.04,-span),pt(side*aw,-.04,span),pt(side*aw,rise,0)])
        for s in [-1,1]:
            m.beam(W,timber,pt(side*(aw+.05),rise-.047,0),pt(side*(aw+.05),-.08,s*span),.096,.075)
        m.beam(W,timber,pt(side*(aw+.057),-.02,0),pt(side*(aw+.057),rise-.134,0),.088,.096)
        z=side*over
        for lev,kind,col in [(0,T,tile),(-.098,W,shade(timber,.61))]:
            m.face(kind,col,[pt(-awn,rise+lev,0),pt(-awn,lev,z),pt(awn,lev,z),pt(awn,rise+lev,0)],n=(0,1,0) if lev==0 else (0,-1,0))
        m.beam(W,timber,pt(-awn,-.104,z),pt(awn,-.104,z),.15,.115)
        m.beam(M,'625d59',pt(-awn,-.03,1.012*z),pt(awn,-.03,1.012*z),.071,.081)
        n=round(2*awn/.254)
        for i in range(n+1):
            u=awn*(2*i/n-1.)
            color=m.tint(tile,.16)
            m.tube(T,color,pt(u,rise+.016,0.),pt(u,.012,z*1.008),.055,6)
            m.tube(T,shade(color,1.23),pt(u,.012,z*1.008),pt(u,.012,z*1.024),.061,7)
            if i%2==0:
                m.beam(W,shade(timber,1.25),pt(u,-.154,z*.995),pt(u,.12,z*.79),.077,.072)
        for i in range(1,round(over/.27)):
            t=i/round(over/.27)
            m.beam(T,shade(tile,.83),pt(-awn,rise*(1-t)+.009,z*t),pt(awn,rise*(1-t)+.009,z*t),.026,.021)
        for s in [-1,1]:
            u=s*awn
            m.beam(W,shade(timber,.7),pt(u,rise-.031,0),pt(u,-.07,z),.156,.144)
            m.beam(T,shade(tile,1.32),pt(u,rise+.066,0),pt(u,.049,z),.096,.171)
    m.beam(T,shade(tile,1.19),pt(-awn-.085,rise+.068,0),pt(awn+.085,rise+.068,0),.164,.267)
    m.tube(T,tile,pt(-awn-.13,rise+.19,0),pt(awn+.13,rise+.19,0),.095,9)
    for s in [-1,1]:
        m.tube(T,shade(tile,1.14),pt(s*(awn+.042),rise+.144,0),pt(s*(awn+.14),rise+.144,0),.164,8)
def house(dst,L,row,id):
    x,z,y,nx,nz,w,d,levels,kind=row
    m=local(15200+id); r=m.rng
    plaster,cedar,timber,tile=PAL[kind]
    store=kind=='store';h=4.48 if store else 5.64 if levels==2 else 3.45
    axis=kind in ['chalk','cedar']
    # Bond the base to the LOWEST of the four corners, not the house centre.
    feet=[world(x,z,y,nx,nz,u,0,t) for u in (-w/2,0,w/2) for t in (0,-d*.5,-d)]
    below=max(.54,y-float(min(L(a,c) for a,b,c in feet))+.34)
    solid(m,B,'8c877b',0,-below*.5,-d*.5,w+.14,below,d+.18,bot_ao=.61)
    solid(m,S,'bdbaa9',0,.013,-d*.5,w+.22,.14,d+.25)
    m.colbox((0,(h-below)*.5,-d*.5),(w+.09,h+below,d+.07))
    solid(m,P,plaster,0,h*.5,-d*.5,w,h,d,bot_ao=.73,top_ao=.78)
    masonry(m,-w/2-.04,w/2+.04,-min(1.46,below),-.046,.081,'94938a',.319)
    for side in [-1,1]:
        for k in [0.,-d]:
            solid(m,W,timber,side*(w/2-.02),h*.5,k,.132,h,.125)
        # Side walls are visible in the approach and the gaps. Never leave a blank slab.
        a=local(id+213)
        if store:
            boards(a,0,h*.5,0,d,h-.07,cedar,.146)
            for h0 in (.29,1.1,2.48,3.91):
                solid(a,W,timber,0,h0,.07,d+.06,.066,.052)
        else:
            for j in range(levels):
                window(a,-d*.1,1.75+j*2.51,.018,min(d*.44,2.15),1.04,timber,cedar,id+j)
            boards(a,0,.375,0,d,.58,cedar,.163)
        stamp(m,a,side*w/2,-d/2,0.,side,0)
    if store:
        boards(m,0,h*.5,.01,w,h-.11,cedar,.132)
        for v in [.23,1.06,2.12,3.84,4.24]:
            solid(m,W,timber,0,v,.073,w+.115,.075,.055)
        for i in (-2,-1,0,1,2):
            solid(m,W,shade(cedar,.84),i*w*.18,h*.5,.062,.081,h-.08,.061)
        for k in range(3):
            solid(m,S,['b6b09e','cec6b5','bbb6a2'][k],0,.049+k*.148,.115,w+.20,.139,.093)
    else:
        boards(m,0,.495,.012,w-.13,.86,cedar,.181)
        front_step=-1 if id%2==0 else 1
        entry=w*.241*front_step
        if kind in ['cedar','umber','tea']:
            boards(m,0,1.39,.014,w-.12,2.67,cedar,.154)
        for u in (-w*.033,entry-1.01,entry+1.01):
            solid(m,W,timber,u,1.41,.068,.107,2.78,.114)
        window(m,entry,1.17,.11,1.70,2.09,timber,cedar,id,True)
        window(m,-entry,1.61,.092,w*.366,1.25,timber,cedar,id+1)
        # Not every dwelling has the same threshold, balcony or roof axis.
        lean(m,entry*.31,2.83,.063,w*.847,.78,'974f43' if kind=='tea' else tile,kind=='tea')
        if levels==2:
            if kind=='tea':boards(m,0,4.21,.02,w-.12,2.6,cedar,.17)
            for s in [-1,1]:
                window(m,w*.24*s,4.14,.067,w*(.288 if s>0 else .387),1.45,timber,cedar,id+s)
            fascia(m,-w/2,w/2,2.91,.069,timber)
            if kind!='chalk':
                solid(m,W,timber,-.16,3.08,.5,w*.825,.149,1.,bot_ao=.64)
                for i in range(19):
                    solid(m,M,'554d49',-.16+w*.801*(i/18-.5),3.57,1.,.031,.91,.032)
                for v in (3.21,4.):
                    solid(m,M,'615850',-.16,v,1.,w*.825,.054,.062)
        # Stepped landing from measured ground to threshold, backed by continuous fill.
        u=entry; t=.96
        sx,_,sz=world(x,z,y,nx,nz,u,0.,t)
        dh=y-float(L(sx,sz))
        n=max(1,min(6,ceil((dh+.08)/.18)))
        for j in range(n):
            k=(n-j)/n
            h0=.086-max(.013,dh+.086)*(1-k)
            solid(m,S,m.tint('b5ae9e'),u,(h0-below)*.5,.38+j*.237,1.89,below+h0,.28)
        solid(m,W,cedar,entry+front_step*1.14,1.46,.164,.38,.35,.179)
        solid(m,M,'393631',entry+front_step*1.14,1.53,.261,.28,.038,.016)
        solid(m,M,'ded7ca',entry+front_step*1.14,1.41,.261,.209,.074,.015)
    # Fall pipe, brass clips, service junction.
    a=w*.456*(-1 if id%2 else 1)
    m.tube(M,'6a645d',(a,-.137,.218),(a,h-.298,.218),.051,8)
    m.tube(M,'706960',(a,h-.298,.218),(a,h-.05,.596),.051,8)
    for v in [.28,1.85,h-.71]:
        m.tube(M,'a29d90',(a,v,.218),(a,v+.040,.218),.067,8)
    if not store:
        solid(m,M,'b5b5aa',a-.24,1.12,.212,.267,.41,.17)
        solid(m,G,'5a6463',a-.24,1.17,.31,.166,.102,.035)
    roof(m,w,d,h-.036,1.37 if w>5.98 else 1.24,tile,timber,plaster,axis)
    stamp(dst,m,x,z,y,nx,nz)

def wall(dst,L,a,b,height,mode='clay',base=None,face=1):
    # Sloping plaster walls are built as separate flat capped bays on continuous
    # stone footings. Short overlaps at the heel hide all in-between soil.
    x,z=a; xx,zz=b; d=hypot(xx-x,zz-z)
    nx,nz=-(zz-z)/d*face,(xx-x)/d*face
    m=local(round(abs(x*10+z)))
    h0=float(L(x,z));h1=float(L(xx,zz))
    low=min(h0,h1)-.48;high=max(h0,h1)+height if base is None else base
    size=high-low
    if size<.12:return
    solid(m,B,'766f68',0,size/2,0,d+.05,size,.264,hit=True,bot_ao=.66)
    if mode=='stone':
        masonry(m,-d/2,d/2,0.,size-.05,.126,'95948a',.344)
        solid(m,S,'a5a293',0,size-.032,0,d+.097,.109,.35)
    elif mode=='block':
        for j in range(ceil(size/.218)):
            n=max(1,round(d/.487))
            for i in range(n):
                solid(m,S,m.tint('a4a19c'),(i+.5-n*.5)*d/n,size-(j+.5)*.218,.112,d/n-.015,.202,.091,bot_ao=.85)
        for u in (-d/2,d/2):solid(m,S,'a09b94',u,size/2,0,.31,size,.35)
        solid(m,S,'8e897f',0,size,0,d+.26,.091,.393)
    else:
        solid(m,P,'e8e3d4',0,size-.545,0,d+.071,1.09,.311,bot_ao=.77)
        solid(m,W,'503a30',0,size-.043,0,d+.128,.09,.37)
        solid(m,T,'5b5b5d',0,size+.051,0,d+.17,.096,.50)
        m.tube(T,'50535d',(-d/2-.09,size+.127,0),(d/2+.09,size+.127,0),.075,8)
        for j in range(round(d/.212)+1):
            u=d*(j/round(d/.212)-.5)
            m.tube(T,m.tint('646467'),(u,size+.074,-.241),(u,size+.074,.255),.046,7)
    stamp(dst,m,(x+xx)*.5,(z+zz)*.5,low,nx,nz)
