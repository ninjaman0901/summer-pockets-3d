"""Small additions for the installed houses on the far side of the gate.
All pieces attach to measured clearances of the two existing H_* instances.
No models, coordinates, doors or colliders are removed from the island.
"""
import json
import numpy as np
from kato_grade import DEST
from kato_houses import W,T,S,M,G,A,B,solid,boards,masonry,local,stamp,lean

def paving(D,L):
    # The original lanes are walked on the original ground. Ground-conforming
    # compacted sand and gravel join the timber walls to the edge of the gutter.
    def patch(x0,x1,z0,z1,clr,offset):
        # Preserve the existing seam's vertex count when seating the wider
        # verge behind the drain on the last two flat strips.
        start=-317.13 if x0==-318.47 and x1==-312.71 else -318.34 if x0==-318.47 else x0
        xx=np.linspace(x0,x1,round((x1-start)/.32)+1)
        zz=np.linspace(z0,z1,round((z1-z0)/.33)+1)
        xx,zz=np.meshgrid(xx,zz,indexing='ij')
        ys=L(xx,zz)+offset
        rows=np.stack((xx,ys,zz),axis=2).tolist()
        for i in range(len(rows)-1):
            for j in range(len(rows[0])-1):
                a,b,c,d=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
                D.face(A,clr,[a,b,c,d])
    # Two different slabs, one tight between the flank walls, the other
    # following the last few metres out to the original coast path.
    patch(-313.16,-307.02,42.52,45.52,'b7aea0',.042)
    patch(-318.47,-313.16,42.13,46.32,'c3b7a6',.042)
    patch(-318.47,-312.71,46.32,49.82,'a69885',.042)
    patch(-316.45,-312.82,39.7,42.13,'b3a690',.042)

def flanks(D):
    info=json.loads((DEST/'hamlets.json').read_text())
    for side,id in [(1,3),(-1,4)]:
        lot=info[id]
        assert lot['p']==[-310,4.2,44-side*4] and lot['yaw']==-90
        m=local(2045+side)
        c='765544' if side==1 else '62483b'
        t='46332b' if side==1 else '4e392d'
        # Only a slim lattice and raised sill over the actual window pane;
        # keep 2.20 m of clear space between the original house fronts.
        stone='837c71' if side==1 else '748083'
        solid(m,S,stone,-.01,.111,-.025,4.32,.40,.11)
        boards(m,-.01,.68,.005,4.30,.72,c,.145 if side==1 else .196)
        solid(m,W,t,-.01,1.077,.03,4.32,.068,.102)
        for x in [-1.135,1.135,-2.077,2.064]:
            solid(m,W,t,x,1.485,.027,.083,2.402,.056)
        for h in [1.114,2.506]:
            solid(m,W,t,0,h,.043,2.305,.073,.082)
        if side==1:
            for u in range(-7,8):
                solid(m,W,c,u*.142,1.798,.069,.032,1.329,.035)
            for y in [1.32,1.97,2.274]:
                solid(m,W,t,0,y,.069,2.223,.033,.056)
            boards(m,-1.555,1.807,.027,.58,1.328,'6d5545',.098)
            solid(m,M,'605951',.987,1.009,.081,.224,.13,.058)
        else:
            # Pulled-aside shutter, a zinc sill and an understated drying rail.
            boards(m,1.528,1.805,.035,.636,1.35,'736150',.118)
            for y in [1.128,1.482,1.785]:
                solid(m,M,'5e5b57',0,y,.084,2.23,.034,.032)
            for u in range(-5,6):
                solid(m,M,'676560',u*.214,1.452,.09,.026,.656,.029)
            for h in [1.091,2.565]:
                solid(m,M,'685c51',0,h,.06,3.41,.038,.079)
            boards(m,0,3.,-.021,4.07,.54,'73614e',.151)
        lean(m,0,2.66,.029,3.40,.36,'515b63')
        for h in [.32,1.04,2.41]:
            m.tube(M,'8f8c84',(-1.91,h,.049),(-1.91,h+.03,.049),.057,9)
        m.tube(M,'615e58',(-1.91,-.014,.049),(-1.91,2.686,.049),.04,9)
        stamp(D,m,-309.77,44-side*1.22,4.2,0.,float(side))

def lattice(m,mid,y,width,h,t):
    col='d9dad2'
    for s in (-1,1):
        m.tube(M,col,(mid+s*width*.5,y-.117,t),(mid+s*width*.5,y+h,t),.028,9,hit=True)
    for v in [y,y+h]:
        m.tube(M,col,(mid-width*.5,v,t),(mid+width*.5,v,t),.026,9)
    for slope in (-1,1):
        # Clip every fine wire to the panel, not to a billboard.
        for k in range(-8,9):
            b=h*.5+k*.164
            p=(0.-b)/slope;q=(h-b)/slope
            x1=max(-width/2,min(p,q));x2=min(width/2,max(p,q))
            if x1+.01>x2:continue
            m.tube(M,'c1c9c7',(mid+x1,y+b+slope*x1,t),(mid+x2,y+b+slope*x2,t),.006,4,caps=False)

def enclosure(D,L,spray):
    # Offset the two privacy walls to the sides. The walker's route remains
    # open. The sightline past the sliding grille hits the nearer cedar wall.
    for j,(x,z0,z1,top) in enumerate([(-315.36,38.6,42.51,1.66),(-315.92,46.14,50.97,2.28)]):
        w=z1-z0;zc=(z0+z1)*.5;base=float(L(x,zc));m=local(7240+j)
        a,b=-w/2,w/2
        low=.562 if j else .473
        solid(m,B,'6e6961',0,(low-.39)/2,0,w,low+.39,.232,hit=True)
        masonry(m,a,b,-.119,low-.041,.115,'817f79',.259)
        solid(m,S,'918d85',0,low-.021,0,w+.066,.064,.298)
        tint='62483d' if j else '7a6856'
        timber='493934'
        body=(top+low)/2
        solid(m,W,'574437',0,body,0,w,top-low,.117,hit=True)
        boards(m,0,body,.069,w-.01,top-low,tint,.159)
        for h in [low+.039,top-.014]:
            solid(m,W,timber,0,h,.087,w+.025,.084,.094)
        for i in range(4):
            u=a+.045+(w-.09)*i/3
            solid(m,W,'4f3b33',u,body,.108,.078,top-low+.064,.086)
            if j and i<3:
                v=u+(w-.09)/6
                solid(m,W,'422e24',v,1.956,.119,.862,.296,.075)
                solid(m,G,'53595c',v,1.956,.163,.785,.221,.033)
                for k in range(5):solid(m,W,timber,v+(k-2)*.139,1.956,.187,.038,.255,.034)
        # Capping tiles and dark drip on the endgrain.
        solid(m,W,'372e2c',0,top+.035,0,w+.168,.115,.377)
        solid(m,T,'5d6263',0,top+.108,0,w+.225,.067,.493)
        for i in range(round(w/.157)+1):
            u=a+w*i/round(w/.157)
            m.tube(T,m.tint('666b6e',.12),(u,top+.128,-.242),(u,top+.128,.241),.047,7)
        if j:
            # A very short return on the planted corner only. Clear of ring,
            # gate, 2.2m through lane and the home's access passage.
            solid(m,B,'8f8c84',a+.618,.118,.444,1.276,.419,.704,hit=True)
            masonry(m,a-.003,a+1.26,-.105,.323,.791,'767574',.227)
            solid(m,S,'a9a398',a+.613,.334,.446,1.339,.069,.741)
            for i in range(2):
                solid(m,S,'bab2a3',a+1.41+i*.315,.134-i*.065,.45,.333,.245-i*.109,.702,hit=True)
            lattice(m,a+.641,.372,1.154,.845,.753)
            m.tube(M,'77736e',(b-.11,.01,.186),(b-.11,2.26,.186),.048,8)
        stamp(D,m,x,zc,base,-1.,0.)
        for k in range(4 if j else 6):
            u=min(z1-.31,z0+.29+k*.705)
            spray(x+.52,base+top-.048+(k%2)*.12,u,1.03,.90,1.19)
        for k in range(3):
            u=z1-.29-k*.315
            spray(x-.24,base+.16,u,.425,.388,.425)
        # Keep the return a real footing with a stone face toward the walker.
        from kato_houses import wall
        wall(D,L,(x+.04,z0 if j else z1),(-313.11,z0-.14 if j else z1+.079),.54 if j else .47,'stone',face=-1 if j else 1)

def shutter_set(D):
    # The rear walls face this street; thin rain shutters and upper-paper
    # panes attach to the existing window tops. They do not replace the hull.
    for j,z in enumerate([24.,32.,40.,48.]):
        m=local(321+j)
        c=['765740','675041','544032','614338'][j]
        t=['553a30','422e26','3a2b25','412f2a'][j]
        if j%2:
            boards(m,0,3.088,.053,5.33,.690,c,.157)
            for side in [-1,1]:
                x=side*1.30
                solid(m,W,t,x,3.556,.079,2.125,.098,.107)
                if side==(1 if j==1 else -1):
                    # One shaded open bay, one closed woven storm blind.
                    solid(m,W,'967a54',x,4.47,.123,1.89,1.044,.026)
                    for k in range(23):
                        solid(m,W,m.tint('ae996c',.15),x,4.974-k*.045,.149,1.91,.038,.027)
                    for sx in [-.634,.634]:solid(m,W,t,x+sx,4.44,.18,.024,1.11,.017)
                else:
                    for k in [-2,-1,0,1,2]:
                        solid(m,W,t,x+k*.383,4.290,.107,.023,1.34,.047)
                    solid(m,W,t,x,4.126,.105,1.94,.037,.054)
            for h in [2.748,3.466,5.216]:
                solid(m,W,t,0,h,.097,5.37,.085,.091)
        if j==2:
            boards(m,1.68,1.776,.173,1.07,1.39,c,.113)
            for h in [1.145,2.412]:
                solid(m,W,t,1.68,h,.218,1.11,.076,.052)
        for x in [-2.489,2.509]:
            solid(m,W,t,x,1.532,.054,.072,2.614,.067)
        stamp(D,m,-307.56,z,4.2,1.,0.)

def shoulder(D):
    # Centre of the original waterfront utility pole: X -37, Z +6.
    # Route the walking line round it, keep existing wires and original pole.
    # Provide a short load-bearing sleeve and unobtrusive worn safety bands.
    u=-37.;w=6.;lo=21.394
    D.tube(S,'89867a',(u,lo-.28,w),(u,lo+.29,w),.164,10,.151,hit=True)
    D.tube(M,'63645f',(u,lo+.293,w),(u,lo+.344,w),.155,10,.138)
    D.tube(M,'585756',(u,lo+.338,w),(u,lo+1.238,w),.116,10,.108,hit=True)
    for k in range(3):
        y=lo+.407+k*.269
        D.tube(M,'ccaa66',(u,y,w),(u,y+.096,w),.12,10,.118)
    for h in [.386,1.244,1.557]:
        D.tube(M,'99928b',(u,lo+h,w),(u,lo+h+.039,w),.123,10)
    # Porcelain house marker on the house-facing side, not in the road.
    solid(D,M,'45616c',u+.056,lo+1.422,w+.098,.125,.205,.018)
    for h in [-.061,-.025,.011,.047]:
        solid(D,M,'dec9a8',u+.056,lo+1.422+h,w+.117,.077,.011,.014)

def detail(D,L,spray):
    paving(D,L)
    flanks(D)
    enclosure(D,L,spray)
    shutter_set(D)
    shoulder(D)

