"""Fit new surface detail to the measured eaves; do not change the harbour file."""
import json
import numpy as np
from ground_sampler import GLB
from kato_grade import DEST,split,rails
from kato_houses import W,T,M,P,G,S,A,B,local,solid,boards,lean,window,stamp
from anime_mesh_lib import shade

def tiled(D):
    g=GLB(DEST.parent/'landmarks/berth.glb')
    group=g.doc['meshes'][next(m for m in g.doc['nodes'] if m['name']=='HipTiles')['mesh']]
    v=np.vstack([g.access(m['attributes']['POSITION']) for m in group['primitives']])
    v=np.column_stack((v[:,2]+29,v[:,1]+2,5-v[:,0]))
    homes=json.loads((DEST/'dock_homes.json').read_text())
    # Tile rows and crest follow the pitched faces below the outlook.
    for i,(x,y,z,w,d,h) in enumerate(homes[:20]):
        if not -24<z<22:continue
        a=v[(abs(v[:,0]-x)<(d/2+.60))&(abs(v[:,2]-z)<(w/2+.9))]
        eave=float(min(a[:,1]));top=float(max(a[:,1]))
        ridge=float(np.ptp(a[a[:,1]>top-.014,2]))/2
        wide=float(np.ptp(a[:,2]))/2
        deep=float(np.ptp(a[:,0]))/2
        tile=['646a70','697280','505760','595f66','505157'][i%5]
        for s in [-1,1]:
            def loc(k,f,dy=.028):
                return (x+s*deep*(1-f),eave+dy+(top-eave)*f,z+k)
            n=round(wide*2/.221)
            for j in range(n+1):
                u=wide*(2*j/n-1)
                f=min(1.,(wide-abs(u))/max(.001,wide-ridge))
                if f<.018:continue
                D.tube(T,D.tint(tile,.15),loc(u,-.009),loc(u,f),.047,6)
                D.tube(T,D.tint(tile,.2),loc(u,-.021),loc(u,-.008),.058,7)
            for j in range(1,11):
                t=j/11;hw=wide+(ridge-wide)*t
                D.beam(T,shade(tile,.95),loc(-hw,t),loc(hw,t),.021,.023)
            D.beam(W,'54443f',loc(-wide,.0,-.087),loc(wide,.0,-.087),.119,.1)
            D.tube(M,'717172',loc(-wide,-.018,-.06),loc(wide,-.018,-.06),.044,8)
        D.beam(T,shade(tile,1.29),(x,top+.021,z-ridge),(x,top+.021,z+ridge),.133,.244)
        D.tube(T,tile,(x,top+.141,z-ridge-.08),(x,top+.141,z+ridge+.08),.081,9)
        # Tall white bases beside the lane are articulated with stone and cedar.
        if i in [12,13,18,19]:
            face_x=x-d/2
            part=local(i)
            boards(part,0,.617,.021,w-.08,1.16,'6e5543',.156)
            window(part,.07,1.88,.052,2.16,1.13,'44352b','695449',i)
            lean(part,.07,2.66,.015,2.84,.47,'505c68')
            for u in [-w/2+.28,w/2-.28]:
                part.tube(M,'6d6965',(u,-.12,.154),(u,h-.1,.154),.046,8)
            solid(part,B,'8e877a',0,-.839,-.061,w+.53,1.48,.61,bot_ao=.67)
            stamp(D,part,face_x,z,y,-1.,0.)
        if i in [6,13,19]:
            part=local(906+i)
            solid(part,B,'a49d90',0,-1.71,.013,d+.82,3.31,.54)
            boards(part,0,.48,.021,d,.78,'725a49')
            a=-d*.31
            part.tube(M,'766d68',(a,-.26,.139),(a,h-.09,.139),.045,8)
            lean(part,0,2.70,.077,2.96,.523,'5d5d5c')
            stamp(D,part,x,z+w*.5,y,0.,1.)

def apron(D,L,path,start,end,inside,outside,side,lift=.041,finish='b8b09e'):
    """Narrow cement apron between gutter and the actual frontages."""
    pts=split(path,.27)
    n=np.array(rails(pts))
    a=np.array(pts)[:,:2]
    def row(w):
        p=a+n*side*w
        y=L(p[:,0],p[:,1])
        return np.column_stack((p[:,0],y+lift,p[:,1])).tolist()
    bands=[row(w) for w in np.linspace(inside,outside,7)]
    for i,q in enumerate(pts[:-1]):
        if not start(q) or end(q):continue
        for j in range(6):
            p=bands[j];r=bands[j+1]
            c=shade(finish,1.-.046*j)
            D.face(A,c,[p[i],p[i+1],r[i+1],r[i]])
def street_detail(D,L,FINAL,spray,wall):
    main=[(x,z,y) for x,y,z in L.db['trails']['CountryRoad'][24:94]][::-1]
    side=[(x,z,y) for x,y,z in L.db['trails']['SchoolLane'][75:100]]
    never=lambda p:False
    for s in [-1,1]:
        apron(D,L,main,lambda p:p[0]<-243.4,lambda p:(-267.0<p[0]<-259.6) or p[0]<-289.9,1.55,3.276,s,.047,'b3afa3')
        apron(D,L,side,lambda p:p[1]<1.71 and p[1]>-8.64,never,1.61,2.58,s,.046,'c5bfb0')
        apron(D,L,FINAL,lambda p:p[1]>19.,lambda p:p[1]>42.39,1.24,2.48 if s>0 else 2.765,s,.046,'bbb5a8')
    wall(D,L,(-299.73,18.71),(-302.71,20.53),.6,'stone',face=-1)
    wall(D,L,(-302.71,20.53),(-305.11,20.55),.89,'block',face=-1)
    wall(D,L,(-302.13,30.96),(-302.45,33.28),.785,'stone')
    wall(D,L,(-301.69,29.67),(-302.13,30.96),.92,'stone')
    wall(D,L,(-302.65,35.48),(-302.85,37.91),1.31,'clay')
    for x,z,w in [(-301.68,19.39,1.52),(-302.39,19.82,1.38),(-303.84,19.8,1.37),(-303.22,19.37,1.24),
                  (-301.46,30.31,.93),(-301.97,31.26,.92),(-301.98,32.38,.89),(-301.89,36.91,.92),
                  (-301.86,37.50,.85),(-307.17,36.16,.93),(-307.16,37.87,.87)]:
        spray(x,float(L(x,z))+.96,z,w,1.20,w)
    for x,z in [(-307.16,27.84),(-307.27,33.97),(-307.28,41.71)]:
        y=4.34
        solid(D,M,'aaa7a0',x,y+.68,z,.22,.84,.55)
        for j in range(5):solid(D,M,'706f69',x+.119,y+.48+j*.048,z,.023,.021,.417)
        for dz in [-.187,.16]:D.tube(M,'716f69',(x,y-.26,z+dz),(x,y+.47,z+dz),.031,7)

