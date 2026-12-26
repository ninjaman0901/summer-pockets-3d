"""Clock-wing loft. Four dormers with a single crawl-through west sill.
All furnishings and dust shaft profiles are built geometrically from scratch.
"""
def fill_attic(core):
    from math import cos,sin,pi
    C=core
    B,Q,face,tub,beam2=(C[k] for k in ('B','Q','face','tub','beam2'))
    shade,R=(C[k] for k in ('shade','R'))
    V,T,W,M,P=(C[k] for k in ('V','T','W','M','P'))
    A='AtticWood'; J='AtticClutter'; S='AtticSteel'; L='AtticGlass'; U='AtticBeam'; F='AtticCloth'; D='AtticLight'
    xmin,xmax,zmin,zmax=6.89,10.43,-9.51,-3.16
    yfloor,yr,xr,ye=7.42,10.14,8.66,8.806
    door,look=-6.54,-4.34; bays=(door,look)
    reveal=.525; ylo,yopen,ysash=7.838,9.135,9.608
    def timber(x0,x1,y0,y1,z0,z1,c,g=A,hit=False):B(g,c,(x0,y0,z0),(x1,y1,z1),hit)
    def tube_s(g,c,p,q,r=0.017):tub(g,c,p,q,r,8)
    timber(xmin,xmax,7.31,yfloor,zmin,zmax,'947750',A,True)
    for row in range(24):
        x=xmin+.036+row*.145
        cuts=[zmin,zmin+R.uniform(.23,.91)]
        while cuts[-1]<zmax-1.12:cuts.append(cuts[-1]+R.uniform(.93,2.35))
        cuts.append(zmax)
        dark=R.uniform(.59,1.16)
        for l,r in zip(cuts,cuts[1:]):
            if l+.005>=r or x+.137>xmax:continue
            Q(A,shade('977958',dark*R.uniform(.88,1.14)),x,x+.14,yfloor+.001,l+.004,r-.002)
    # Front and rear end walls of the same room. Timber panels finish at the
    # collar line with triangular closures against the gable ridges.
    for z,s in [(zmin,1),(zmax,-1)]:
        for i in range(16):
            y=yfloor+i*.16; ymax=min(y+.153,yr)
            if y>ye: xl=xmin+(xr-xmin)*((y-ye)/(yr-ye)); xh=xmax-(xmax-xr)*((y-ye)/(yr-ye))
            else:xl,xh=xmin,xmax
            timber(xl,xh,y,ymax+.006,z-.054,z+.054,shade('68543d',R.uniform(.68,1.09)),A,True)
            if z==zmin:
                timber(xl,xh,y+.005,ymax,z-.085,z-.054,shade('967760',R.uniform(.73,1.07)),V)
        for x in (7.093,8.661,10.225):
            hi=yr-(yr-ye)*abs(x-xr)/(xr-xmin)
            beam2(U,'4c3b2e',(x,yfloor,z+.084*s),(x,hi,z+.084*s),.122,.174)
    # Western and eastern knee walls. Gaps correspond to real window cavities.
    for side in (-1,1):
        x=xmin if side<0 else xmax
        for z0,z1 in [(zmin,door-.659),(door+.659,look-.659),(look+.659,zmax)]:
            for j in range(9):
                y=yfloor+j*.155
                timber(x-.041,x+.041,y,y+.151,z0,z1,shade('736049',R.uniform(.70,1.04)),A,True)
            timber(x-.042,x+.042,8.79,9.158,z0,z1,'6b5541',A,True)
            for j in range(2):
                yy=8.81+j*.167
                beam2(U,'514030',(x-.038*side,yy,z0),(x-.038*side,yy,z1),.013,.028)
        for z in bays:
            timber(x-.047,x+.047,yfloor,ylo,z-.66,z+.66,'594633',A,True)
        out=x-.063 if side<0 else x+.063
        for z0,z1 in [(zmin,door-.683),(door+.683,look-.683),(look+.683,zmax)]:
            for j in range(15):
                y=7.47+j*.097
                timber(out-.023,out+.023,y,y+.088,z0+.01,z1-.01,shade('977a60',R.uniform(.85,1.17)),V)
    # Original slate. Dormer holes are removed from both triangle skins
    # and corresponding collision; no opaque surfaces remain behind sash.
    eaves=(6.423,10.897)
    for side,xe in [(-1,eaves[0]),(1,eaves[1])]:
        def yroof(x):return ye+(yr-ye)*(1-abs(x-xr)/abs(xe-xr))
        xbounds=sorted([xe,xr,*[xe+(xr-xe)*i/13 for i in range(1,13)],xr+side*.634])
        zbounds=sorted(set([-9.74,zmax+.118,*[-9.74+i*.30 for i in range(1,22) if -9.74+i*.30<zmax+.118],*[p+q for p in bays for q in (-.699,.699)]]))
        for x0,x1 in zip(xbounds,xbounds[1:]):
            for z0,z1 in zip(zbounds,zbounds[1:]):
                xx=(x0+x1)*.5; zz=(z0+z1)*.5
                hole=abs(xx-xr)>.634 and any(abs(zz-z)<.699 for z in bays)
                if hole:continue
                A0=(x0,yroof(x0),z0); B0=(x0,yroof(x0),z1); C0=(x1,yroof(x1),z1); D0=(x1,yroof(x1),z0)
                face(T,shade('8d929f',R.uniform(.72,1.29)),[A0,B0,C0,D0])
                face('RoofWalk-colonly','000000',[A0,B0,C0,D0])
                face(A,shade('554435',R.uniform(.61,1.19)),[(x,y-.105,z) for x,y,z in (D0,C0,B0,A0)])
                beam2(T,shade('777f90',R.uniform(.74,1.14)),A0,D0,.030,.039)
                if abs(x0-xr)>.628:
                    beam2(T,'919aa8',A0,B0,.023,.031)
        for z in [zmin+i*.686 for i in range(10)]:
            a=(xe,yroof(xe)-.128,z);b=(xr,yroof(xr)-.172,z)
            if any(abs(z-q)<.70 for q in bays):
                a=(xr+side*.58,yroof(xr+side*.58)-.128,z)
            beam2(U,'4c3b2e',a,b,.132,.131)
        for z in (zmin-.15,zmax+.118):
            beam2(V,'705746',(xe,yroof(xe)-.055,z),(xr,yr-.055,z),.144,.132)
            beam2(T,'9aa4b0',(xe,yroof(xe)+.019,z),(xr,yr+.022,z),.075,.117)
        for zlo,zhi in [(zmin-.12,door-.866),(door+.866,look-.869),(look+.869,zmax+.09)]:
            if zhi-zlo>.07:tube_s(M,'9ba4aa',(xe,ye-.047,zlo),(xe,ye-.047,zhi),.045)
    tube_s(T,'89919e',(xr,yr+.045,zmin-.299),(xr,yr+.045,zmax+.174),.101)
    for z in (zmin+.11,-7.501,-5.397,zmax-.10):
        beam2(U,'594733',(7.088,8.892,z),(10.220,8.892,z),.126,.163) if z==zmin+.11 else None
        for s in (-1,1):
            x=xr+s*1.663
            beam2(U,'403229',(x,8.812,z),(xr,10.024,z),.143,.124)
    for side in (-1,1):
        xp=xmin-.035 if side<0 else xmax+.035
        def at(d,y,z):return xp-d*side,y,z
        for z in bays:
            open_sash=(side==-1)
            for q in (-1,1):
                zz=z+q*.638
                # Real cheeks about 1m deep, rails and mortise frame face.
                pts=[at(0.,ylo-.126,zz),at(1.126,ylo+.535,zz),at(1.171,9.548,zz),at(0.,ysash+.014,zz)]
                face(V,'665445',[(x,y,z+q*.008) for x,y,z in pts])
                coat='5d4835'
                face(A,coat,[(x,y,z-q*.015) for x,y,z in pts[::-1]])
                for j in range(9):
                    yy=ylo-.115+j*.181
                    d0=min(1.165,max(.0,(yy-ylo+.12)/.57)*1.17)
                    lengths=(0.0,d0)
                    z0=zz-q*.022
                    beam2(U,shade('48382b',R.uniform(.86,1.26)),at(lengths[0],yy,z0),at(lengths[1],yy,z0),.008,.008)
                    beam2(A,shade('715942',R.uniform(.83,1.18)),at(lengths[0],yy+.012,z0),at(lengths[1],yy+.012,z0),.006,.007)
                face('DormerSides-colonly','000000',pts)
                face('DormerSides-colonly','000000',pts[::-1])
                for d in (0.,.33,.66,1.):
                    p=at(d,ylo-.127+.59*d,zz);qa=at(d,ysash-(ysash-9.551)*d,zz)
                    beam2(U,'584332',p,qa,.042,.057)
                timber(xp-.048,xp+.048,ylo-.075,ysash+.029,zz-.084,zz+.084,'69503b',A,True)
            def rectangle(y0,y1,z0,z1,col,g=A,hit=False,d=0):
                x0=at(d,y0,z0)[0]
                timber(x0-.039,x0+.039,y0,y1,z0,z1,col,g,hit)
            rectangle(ylo-.074,ylo,z-.653,z+.653,'836a4e',A,True)
            rectangle(yopen,yopen+.057,z-.653,z+.653,'81664b',A,True)
            rectangle(ysash-.027,ysash+.024,z-.653,z+.653,'614d3a',A,True)
            rectangle(yopen+.058,ysash-.030,z-.55,z+.55,'7e98a5',L,True,.047)
            if not open_sash:
                rectangle(ylo+.009,yopen-.012,z-.55,z+.55,'697a7d',L,True,.044)
            elif z==look:
                rectangle(ylo+.032,yopen-.031,z-.55,z+.55,"9ab1b8","SchoolSashGlass",False,.065)
                for h0 in (ylo+.041,yopen-.057):rectangle(h0,h0+.052,z-.593,z+.594,"726049","SchoolSashTimber",False,.064)
                for off in (-.571,.571):rectangle(ylo+.039,yopen-.004,z+off-.024,z+off+.024,"725a42","SchoolSashTimber",False,.064)
                # Visible lower safety rail at sill, no fake transparent wall.
                tube_s(U,'6e5842',at(.33,ylo+.147,z-.626),at(.33,ylo+.147,z+.626),.028)
                x0=at(.0,ylo,z)[0]
                bp=[(x0,7.61,z-.565),(x0,7.61,z+.565),(x0,8.659,z+.565),(x0,8.659,z-.565)]
                face('OutlookSill-colonly','000000',bp)
                face('OutlookSill-colonly','000000',bp[::-1])
            for q in (-1,1):
                for j in range(7):
                    z0=z+q*(.647-j*.067); height=(1-abs(z0-z)/.692)*.264
                    p=at(0.,ysash,z0)
                    beam2(V,shade('876b51',R.uniform(.75,1.14)),p,at(0.,ysash+height,z0),.057,.044)
                width=.775 if not (side==-1 and z==look and q>0) else .679
                lip=-.151 if not (side==-1 and z==look and q>0) else .008
                p=[at(lip,9.565,z+q*width),at(lip,9.967,z),at(1.19,9.934,z),at(1.19,9.535,z+q*.757)]
                face(T,'858c9c',p if q*side<0 else p[::-1])
                # Seam cover and dark cheek flashing, visible but not an
                # extra floating wall. Blocks beams/sky leaks at the junction.
                end=[at(1.183,9.29,z+q*.75),at(1.183,9.305,z),p[2],p[3]]
                face(A,'534535',end)
                face(V,'6b5947',end[::-1])
                rim=[at(.016,9.341,z+q*.637),at(1.176,9.34,z+q*.637),at(1.176,9.547,z+q*.76),at(.016,9.57,z+q*width)]
                face(A,'584635',rim)

                face(A,'4f4032',p if q*side>0 else p[::-1])
                beam2(V,'6e503a',p[0],p[1],.165,.129)
                for d in (-.150,.095,.336,.589,.852):
                    beam2(T,shade('8d929f',R.uniform(.87,1.19)),at(d,9.58,z+q*.771),at(d,9.984,z),.041,.065)
            # Entrance is physically supported by a tiny external sill lip
            # extending from the slate to the jamb. Other windows are viewpoints only.
            if side==-1 and z==door:
                x0,x1=6.647,7.05
                pp=[(x0,7.852,z-.579),(x0,7.852,z+.579),(x1,7.852,z+.579),(x1,7.852,z-.579)]
                face(A,'847055',pp)
                face('RoofWalk-colonly','000000',pp)
                beam2(V,'6d553f',(x0,7.817,z-.545),(x0,7.817,z+.547),.055,.078)
            if side==-1 and z==look:
                timber(7.11,7.988,7.42,7.56,z-.591,z+.591,'867158',A,True)
                pp=[(7.986,7.56,z-.591),(7.986,7.56,z+.591),(8.482,7.423,z+.591),(8.482,7.423,z-.591)]
                face(A,'88715a',pp)
                face('RoofWalk-colonly','000000',pp)
                for zz in (z-.578,z+.578):
                    beam2(U,'776049',(7.988,7.551,zz),(8.475,7.425,zz),.027,.042)
            else:
                beam2(U,'71583d',at(.11,ylo-.051,z-.66),at(.11,ylo-.051,z+.66),.087,.155)
    # Pegged ridge and a small supported lamp (no bright whole-room wash).
    beam2(U,'514137',(xr,10.011,zmin+.145),(xr,10.011,zmax-.085),.163,.143)
    tube_s(S,'625e54',(8.652,9.758,-7.349),(8.652,9.937,-7.349),.022)
    tub(S,'9d9691',(8.652,9.624,-7.349),(8.652,9.758,-7.349),.188,15,.109)
    fittings(locals())

def fittings(env):
    from math import pi,cos,sin
    B,Q,face,tub,beam2,R,shade=(env[k] for k in ('B','Q','face','tub','beam2','R','shade'))
    A,J,S,L,U,F,D=(env[k] for k in ('A','J','S','L','U','F','D'))
    def b(g,c,x,y,z,w,h,d,hit=False):B(g,c,(x-w*.5,y-h*.5,z-d*.5),(x+w*.5,y+h*.5,z+d*.5),hit)
    def crate(x,y,z,w,d,h,col='8e7050',marks=False):
        b(J,col,x,y+h*.5,z,w,h,d,True)
        for a in (-1,1):
            xx=x+a*(w*.5-.026);zs=z+a*(d*.5-.02)
            b(J,'6e5439',xx,y+h*.48,z,.056,h*.97,d+.043)
            b(J,'826548',x,y+h*.493,zs,w+.042,h*.987,.049)
        for j in range(6):
            yy=y+.03+j*(h-.032)/5
            b(J,shade(col,R.uniform(.71,1.0)),x,yy,z,w+.025,.013,d+.022)
        if marks:
            B(J,'c2b495',(x-.128,y+h*.51,z+d*.501),(x+.108,y+h*.82,z+d*.501+.004))
            for j in range(4):
                b(J,'928473',x-.013,y+h*(.54+j*.051),z+d*.502+.008,.122-R.uniform(.022,.057),.007,.006)
    def rack(x,z,w,d,h,axis=False):
        # East rack stays entirely out of the route from the sill to aperture.
        for a in (-1,1):
            for c in (-1,1):
                b(A,'725a42',x+d*a*.5,7.44+h*.5,z+w*c*.5,.054,h,.07,True)
        for i in range(4):
            y=7.46+i*(h-.072)/3
            b(A,'8b6e53',x,y,z,d+.088,.061,w+.085,True)
            b(A,'6c533c',x-d*.5-.052,y+.005,z,.041,.088,w+.07)
            if i<3:
                for j in range(2+int(i==0)):
                    z0=z+(-.166+.186*j)*w
                    h0=R.uniform(.14,.28)
                    b(J,R.choice(['615341','71634d','998367','7d6c54','827765','635442','aa9171']),x+.026,y+.033+h0*.5,z0,d*.618,h0,w*.146)
                    if i==1 and j==1:
                        b(J,'bdad8c',x-d*.294,y+.071,z0,.019,.054,w*.105)
    rack(10.08,-6.827,1.68,.53,1.82)
    rack(10.08,-4.274,1.58,.53,1.73)
    rack(8.87,-9.137,1.42,.64,1.817)
    crate(7.333,7.422,-8.91,.61,.65,.825,'8a6a4c')
    crate(7.402,8.247,-8.93,.356,.395,.333,'967653',True)
    crate(9.302,7.421,-8.078,.767,.423,.352,'8e6e51',True)
    crate(9.95,7.422,-5.702,.468,.372,.352,'ab7e40')
    # Authored storeroom objects: metal drawer cabinet with clipped labels,
    # sun-bleached stacked desks, ochre bucket and a collapsed paper box.
    x,z=9.638,-8.878
    b(S,'727f73',x,7.89,z,.753,.932,.609,True)
    b(S,'8b9285',x,8.362,z,.788,.049,.648)
    for i in range(4):
        for j in range(4):
            zz=z+(j-1.5)*.146; yy=7.555+i*.211
            b(S,'8c9d8e',x-.391,yy,zz,.039,.185,.133)
            b(S,'c2c2ac',x-.414,yy+.044,zz,.012,.037,.063)
            b(S,'5b6a60',x-.421,yy-.025,zz,.015,.018,.059)
    for zz in (-8.652,-8.103):
        b(S,'978b71',8.985,7.461,zz,.527,.079,.334)
    x,z=7.962,-8.25
    tub(J,'b19b36',(x,7.423,z),(x,7.744,z),.166,15,.224)
    tub(J,'d0ac43',(x,7.744,z),(x,7.764,z),.238,15,.230)
    tub(J,'53423a',(x,7.766,z),(x,7.767,z),.197,15)
    for i in range(12):
        def p(k):
            a=k*pi/12
            return (x+.19*cos(a),7.75+.198*sin(a),z+.034)
        tub(S,'66645b',p(i),p(i+1),.011,6)
    x,z=9.83,-4.613
    b(J,'8e755c',x,8.142,z,.55,.055,.682,True)
    for zsg in (-1,1):
        for s in (-1,1):
            tub(S,'79796a',(x+s*.208,7.425,z+zsg*.289),(x+s*.246,8.142,z+zsg*.289),.025,7)
    for j in range(2):
        zz=z+j*.321
        b(J,'755c47',10.03,7.886,zz,.275,.047,.302)
        for p in (-1,1):
            tub(S,'626557',(10.091,7.425,zz+.11*p),(10.091,8.118,zz+.11*p),.017)
            tub(S,'77796b',(9.896,7.425,zz+.11*p),(9.896,7.89,zz+.11*p),.016)
        b(J,'876b50',10.096,8.078,zz,.028,.101,.235)
    # Heavy drawer cabinets and a small documented-looking crate at the
    # far end, but not in the little window access path.
    x,z=8.998,-3.446
    b(S,'718171',x,7.755,z,1.28,.667,.432,True)
    b(S,'a3aa94',x,8.098,z,1.32,.052,.456)
    for j in range(6):
        xx=x+(j-2.5)*.209
        for k in range(3):
            y=7.565+k*.188
            b(S,shade('8e9f87',R.uniform(.77,1.11)),xx,y,z-.224,.190,.172,.021)
            b(S,'848b73',xx,y+.036,z-.241,.069,.021,.020)
            b(S,'bdbea3',xx,y+.015,z-.251,.058,.019,.012)
    b(J,'8e784c',9.324,8.241,z,.379,.238,.339)
    b(J,'b2a579',9.325,8.309,z-.169,.209,.07,.007)
    # Drop cloth with irregular folds along the back of the west wall.
    crate(7.366,7.425,-7.635,.472,.46,.435,'817360')
    x,z=7.366,-7.635
    for j in range(14):
        z0=z-.293+.587*j/14;z1=z-.293+.587*(j+1)/14
        def frame(z,hi,dep):
            rum=.031*cos(z*73)+.018*sin(z*109)
            return x+dep+rum,7.43+hi+rum*.311,z
        p=[frame(z0,0,.365),frame(z1,0,.353),frame(z1,.447,.236),frame(z0,.447,.236)]
        face(F,shade('9b9482',R.uniform(.67,1.04)),p)
        q=[frame(z0,.447,.236),frame(z1,.447,.236),frame(z1,.464,-.235),frame(z0,.464,-.235)]
        face(F,shade('b3aca0',R.uniform(.82,1.07)),q)
    # Fading sun volume follows the apparent projected aperture toward the
    # boards; it is a soft original effect, not copied footage.
    for z,weight in [(-6.54,.81),(-4.34,.43)]:
        for j in range(5):
            u=(j-2)*.089
            p=(7.03,8.99+u,z+u)
            q=(7.03,8.55+u,z+u+.091)
            r=(9.34-u*.6,7.44,z+.94+u)
            s=(9.45,7.436,z+1.105+u)
            face(D,shade('c5a16d',weight),[p,q,r,s])
            face(D,shade('c5a16d',weight),[p,q,r,s][::-1])
        for j in range(32):
            t=R.random()
            p=(7.10+2.12*t,8.817-1.23*t+R.uniform(-.104,.104),z+t*.92+R.uniform(-.23,.23))
            d=R.uniform(.003,.007)
            face(D,'ead0ab',[p,(p[0]+d,p[1]+d,p[2]),(p[0]+d*.7,p[1]-d,p[2])])
