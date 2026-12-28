"""Original local architectural details for the player-height harbor study.
All distances are scene-design choices; do not import source paintings here.
"""
import numpy as np
from kato_houses import W,T,M,P,G,S,A,B,local,solid,boards,lean,roof,window,stamp,masonry,wall
from anime_mesh_lib import shade
def courtyard_material(home):
    # Preserve every interior corner, plate, ground body and collision.
    # Only exterior plaster segments L/R receive a warm grey earth wash.
    dye=home.read('PlasterWall','COLOR_0')
    assert len(dye)==846
    for si in (slice(570,594),slice(594,618)):
        dye[si,:3]=np.rint(dye[si,:3]*[.554,.476,.461]).astype('uint8')
    # Two level rectangular mesh tops occupied the same strip, with the
    # decorative gutter BELOW them. Butt exterior pavement and inner paving
    # at their shared coordinate, rather than creating parallel surfaces.
    stone=home.read('Stonework')
    for i,x,next_x in [(11286,6.50,4.675),(11334,7.425,7.10)]:
        q=stone[i:i+24,0]
        assert np.count_nonzero(np.isclose(q,x))==12
        q[np.isclose(q,x)]=next_x
def install(D,kit,L,homes,upper,street,turn,branch,alley,gated):
    sidewall(D,homes[29])
    gate(D,kit)
    channel(D,L,street,gated)
    dressed_banks(D,kit,L,upper)
    orchard(D,kit,L)
    courtyard(D,kit,L)
def sidewall(D,row):
    """Return of the tall, weathered warehouse at the right of the white arch."""
    x,y,z,w,d,h=row
    # Fix to the two uninterrupted faces. The east entry remains functional.
    for n,(length,cx,cz,nx,nz) in enumerate(((d,x,z+w*.5,0.,1.),(w,x-d*.5,z,-1.,0.))):
        m=local(3884+n)
        base=1.16 if n==0 else .95
        crest=h-.045
        timber='4d3930'
        solid(m,B,'a29686',0,base*.5,.047,length+.26,base+.25,.234)
        masonry(m,-length*.5-.085,length*.5+.085,.03,base+.096,.164,'bbb6a6',.278)
        solid(m,S,'b8b29f',0,base+.149,.164,length+.221,.126,.221)
        solid(m,W,'422e27',0,(base+crest)*.5,.072,length+.21,crest-base,.183)
        for j,(low,high) in enumerate(((base+.19,3.313),(3.322,crest))):
            boards(m,0,(high+low)/2,.177,length+.231,high-low,'705648' if j else '614438',.146 if j else .159)
            for i in range(1,round(length/.16)):
                u=(i/round(length/.16)-.5)*length
                if i%4==0:
                    solid(m,W,'795f52',u,low+.076,.216,.026,.143,.021)
        for sx in (-1,1):
            solid(m,W,timber,sx*(length*.5+.066),.5*(base+crest),.186,.129,crest-base,.093)
        for elev in [base+.177,3.318,crest-.13]:
            solid(m,W,timber,0,elev,.218,length+.281,.08,.081)
        # Curved brown tile edges, repeated supporting rafters and outer drip.
        lean(m,0.,h+.045,.13,length+.35,.50,'756d6b')
        m.tube(M,'746c66',(-length/2-.215,h-.16,.666),(length/2+.215,h-.16,.666),.05,8)
        if n==0:
            m.tube(M,'756661',(length*.5-.13,-.044,.273),(length*.5-.13,h-.17,.273),.048,9)
        stamp(D,m,cx,cz,y,nx,nz)
def gate(D,kit):
    """Compact gate court and the lit interior-facing wall of the west wing."""
    a=local(4082);lintel='51352b';cedar='775142'
    for x in [.32,.96,2.46,4.114,4.78]:
        solid(a,W,lintel,x,1.93,-.465,.111,3.01,.127,bot_ao=.62)
    for h in [.478,1.038,2.517,3.048,3.365]:
        solid(a,W,lintel,2.525,h,-.436,4.66,.114,.128)
    # Glass bands have a real sill and side pockets. Not an entrance or
    # replacement for a passable wall: all changes sit above the wood skirt.
    for x,k in [(1.71,3),(3.321,4)]:
        window(a,x,1.793,-.437,1.354,1.279,lintel,cedar,k,False)
        for j in (-1,1):
            solid(a,W,'543c33',x+j*.337,1.79,-.288,.028,1.289,.033)
        solid(a,W,'593c32',x,1.69,-.281,1.39,.033,.036)
        solid(a,G,'46505a',x,2.781,-.472,1.432,.359,.040)
        for j in range(-3,4):
            solid(a,W,lintel,x+j*.19,2.787,-.395,.041,.394,.049)
    for x in [.64,4.45]:
        boards(a,x,1.793,-.433,.529,1.35,cedar,.11)
        for k in range(6):
            solid(a,W,'563b2f',x,1.166+.242*k,-.381,.531,.028,.021)
    lean(a,2.49,3.017,-.461,4.38,.40,'675f5d')
    # Mail slot and original +X wooden door remain unobstructed.
    # The window inserts have a local +Z orientation; rotate a dedicated
    # side insert instead of moving the storehouse surfaces at negative X.
    stamp(D,a,-105.,-16.,18.75,0.,1.)
    side=local(4226)
    for z in [-4.85]:
        boards(side,-z,1.751,.072,1.097,1.236,'735444',.136)
    for z in [-5.44,-4.18,-2.182,-.65]:
        solid(side,W,lintel,-z,1.871,.085,.12,2.978,.126)
    for h in [.53,1.121,2.389,3.169]:
        solid(side,W,lintel,3.025,h,.107,5.017,.098,.108)
    for k in range(10):
        solid(side,W,'57392c',3.84-.155*k,2.767,.136,.034,.536,.033)
    lean(side,3.225,2.49,.094,2.207,.386,'645b5a')
    stamp(D,side,-100.15,-16.,18.75,1.,0.)
    # A narrow comb over the previously buried channel, not a new road.
    for oz in [-21.33,-19.,-16.48,-13.48,-11.03,-9.36]:
        for j in range(13):
            solid(D,M,'727775',-97.72,18.789,oz+(j-6)*.069,.337,.021,.026)
    # Different foliage masses on the existing stone garden wall. The
    # gate itself and its sightline at 1.65 m remain open.
    for i in range(7):
        x=-100.42-.32*np.sin(1.61*i)
        z=-12.25+.558*i
        kit.spray(x,19.604+.18*np.cos(1.86*i),z,1.15,1.52+.083*(i%4),1.10)
        kit.spray(x+.34,19.251+.14*np.sin(1.11*i),z+.07,.865,.73+.09*(i%3),.949)
def channel(D,L,street,gated):
    """Flush scored stone rims, grates at real thresholds and intermittent
    moisture in the dark beds. All points sample the finished ground.
    These are visual details; there is no rigid secondary deck or curb hull.
    """
    pts=street[:,:2]
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    # Equal distance samples, radiused curb returns, not offset wedges.
    s=np.linspace(.26,dist[-1],round(dist[-1]/.124)+1)
    curve=np.column_stack([np.interp(s,dist,q) for q in pts.T])
    blur=np.exp(-.5*(np.arange(-24,25)/9.5)**2);blur/=blur.sum()
    arc=np.column_stack([np.convolve(np.pad(q,(24,24),mode='edge'),blur,'valid') for q in curve.T])
    theta=np.gradient(arc,axis=0)
    unit=np.column_stack([-theta[:,1],theta[:,0]])/np.maximum(np.linalg.norm(theta,axis=1)[:,None],.00001)
    x,z=curve.T
    # In the narrowest section start with a tiny granite drain; widen
    # only where the two frontages separate. Fit the screens on the left.
    distx=np.interp(-x,[45.,51.,53.5,55.65,61.,66.,72.,78.,85.,88.,92.,95.],
       [.62,.64,.664,1.029,1.243,1.357,1.287,1.341,1.294,1.088,1.118,1.213])
    slot=np.interp(-x,[46.,53.,58.,88.,96.],[.097,.112,.195,.202,.184])
    for side in [1.,-1.]:
        # Draw connectors through gates instead of clipping doorways.
        control=arc*(np.clip((-x-52.)/5.,0.,1.)*.54)[:,None]+curve*(1.-np.clip((-x-52.)/5.,0.,1.)*.54)[:,None]
        off=distx.copy()
        if side==-1:
            off-=.337*np.exp(-((x+88.64)/1.58)**2)
        control+=unit*side*off[:,None]
        distance_to_gate=np.min([np.linalg.norm(control-q[-1,:2],axis=1) for q in gated],axis=0)
        threshold=distance_to_gate<1.71
        threshold|=(side==1)&(np.abs(x+65.08)<1.46)
        threshold|=(side==-1)&(x<-93.55)&(z>-18.25)
        # Bevel the strip edges; alternating flush, inset, grating.
        def row(k,v):
            p=control+unit*side*(slot*k)[:,None]
            return np.column_stack([p[:,0],L(p[:,0],p[:,1])+v,p[:,1]])
        bands=[row(-.73,.015),row(-.53,.030),row(-.345,.033),row(-.30,.011),row(+.32,.011),row(+.36,.033),row(+.56,.03),row(+.73,.013)]
        for j in range(len(s)-1):
            if z[j]<-25.95 or x[j]>-46.54:continue
            if side==-1 and x[j]<-93.36 and -18.53<z[j]:continue
            covered=threshold[j] or (s[j]//.75)%7==2
            tint=D.rng.uniform(.965,1.025)
            for b,col in enumerate(['807e7a','b6b1a5','57575a','404445','66655f','b4b0a8','7c7974']):
                a0,a1=bands[b],bands[b+1]
                ps=[a0[j],a1[j],a1[j+1],a0[j+1]]
                if side<0:ps=ps[::-1]
                D.face(A,shade(col,tint),[tuple(t) for t in ps],n=(0.,1.,0.))
            if covered:
                l,rr=bands[2],bands[5]
                for k in [0.07,.56]:
                    a=l[j]+(l[j+1]-l[j])*k
                    b=rr[j]+(rr[j+1]-rr[j])*k
                    D.beam(A,'868986',tuple(a),tuple(b),.016,.026)
            # Sunken joints restricted to the narrow edge slab, never
            # repeated tile marks on the main path.
            elif j%6==0:
                a,b=bands[1][j],bands[2][j]
                D.beam(A,'706d69',tuple(a),tuple(b),.013,.019)
def dressed_banks(D,kit,L,upper):
    # The white side entrance looks onto a narrow course of pale stone,
    # a capped low wall on the left and dark vertical cedar on the right.
    for i in range(11):
        z=-9.20-.928*i
        for x in (-65.82,-64.44):
            h=float(L(x,z))
            solid(D,A,'afaca0',x,h+.016,z,.065,.026,.905)
    # A pair of slender facing blades, both outside the mouth of the gate.
    # The unpainted surfaces avoid signed text that the shot cannot resolve.
    for x in (-66.83,-63.42):
        z=-11.48
        y=float(L(x,z))
        solid(D,S,'8f9189',x,y+.645,z,.239,1.385,.275,bot_ao=.54)
        solid(D,S,'b8baaf',x,y+1.332,z,.26,.076,.284)
        solid(D,B,'6b706b',x,y+.122,z,.35,.236,.384)
    # Stop the stone coursing before each doorway. Above it a pair of
    # thin timber storm screens articulate the long concrete boundary.
    for a,b,h,facing in [((-66.17,-9.52),(-67.83,-9.66),1.11,1),((-71.63,-10.48),(-73.04,-11.31),.60,1),
                        ((-71.17,-5.06),(-72.39,-5.54),.57,-1),
                        ((-79.4,-7.3),(-81.50,-8.21),.73,-1)]:
        wall(D,L,a,b,h,'clay' if h>1 else 'stone',face=facing)
    for i in (0,4,5):
        hx,hz,hy,nx,nz,w,dep,lev,kind=upper[i]
        m=local(3680+i)
        tone=['6e5549','886450','745243'][{0:0,4:1,5:2}[i]]
        for sign in (-1,1):
            u=sign*(w*.5-.33)
            for k in range(16):
                solid(m,W,shade(tone,1.04-.084*(k%2)),u,1.09+k*.078,.155,.378,.064,.068)
            for dx in (-.201,.201):solid(m,W,'513d31',u+dx,1.697,.174,.044,1.32,.087)
        if lev==2:
            lean(m,0.,5.027,.093,w*.87,.378,'605f65')
            for j in range(16):
                solid(m,W,'76665d',-.12+(j-7.5)*.211,3.51,1.023,.047,.924,.039)
        stamp(D,m,hx,hz,hy,nx,nz)
    # Irregular green drifts grow from above the walls; their lower
    # clusters spill down the joints rather than forming a row of balls.
    for i in range(19):
        t=i/18
        x=-72.9-.79*t+np.sin(4.5*t)*.255
        z=-10.88-.31*t
        y=float(L(x,z))
        if (x+75.9)**2+(z+10.)**2<1.83:continue
        kit.spray(x,y+.68+.68*t,z,.487+.354*t,.628+.607*t,.52+.71*t)
def courtyard(D,kit,L):
    # A closed cedar return behind the step at the inner-gate reverse shot.
    m=local(3347);h=3.33;d=2.27;w=4.45
    solid(m,B,'736c62',0.,.05,-d/2,w,.66,d,hit=True)
    solid(m,W,'4a3830',0.,1.771,-d/2,w,3.029,d,hit=True)
    boards(m,0.,1.796,.041,w,2.95,'775844',.141)
    for side in [-1,1]:
        flank=local(3431+side)
        boards(flank,0.,1.80,.012,d,2.925,'64483d',.159)
        stamp(m,flank,w*side*.5,-d/2,0.,side,0.)
    for y in (.47,2.198,3.23):
        solid(m,W,'553e36',0,y,.105,w+.088,.068,.067)
    roof(m,w,d,h,.71,'5b626a','593831','64483a')
    stamp(D,m,-91.027,-11.494,18.67,-1.,0.)
def orchard(D,kit,L):
    # The near side of the through turn has a small raised verge and
    # siding; the actual uphill trail fades to earth not far past A02.
    for x,z,w in [(-93.15,-22.5,.78),(-92.79,-23.33,.84),(-92.40,-24.11,.87),(-92.28,-25.01,.93)]:
        y=float(L(x,z))
        kit.spray(x,y+.53,z,1.184*w,1.2*w,1.022*w)
        kit.spray(x+.2,y+.84,z+.37,1.33*w,1.49*w,1.42*w)
    wall(D,L,(-93.17,-22.1),(-92.41,-25.42),.61,'stone',face=-1)
