"""Batch 10. Small harbor hillside houses. All authored geometry in metres.
Run from the project root, or place this in tools/weave. build(path, homes)
takes dictionaries {x,y,z,yaw,w,d,style}, optional floors and stem.
Local origin is the grade at centre of the closed front door. +z faces out.
This generator makes only the houses. The terrain, plot levels, gap between
houses and public walking approaches are owned by the street generator.
"""
import math, sys
from pathlib import Path
import numpy as np
for p in (Path.cwd()/'tools',Path(__file__).resolve().parent.parent):
    if (p/'anime_mesh_lib.py').exists():
        sys.path.insert(0,str(p)); break
from anime_mesh_lib import MeshBuilder, shade, cross, dif

W,T,S,P,M,G,L,A=('TimberWood','KawaraRoof','Stonework','PlasterWall',
                 'MetalTrim','WindowGlass','LampGlow','PaintedCloth')
HULL='HarborPorches-colonly'
# Family, floors, ridge direction (x runs along front), hip fraction,
# pitch, upper setback, lower finish, upper finish, porch, accessories.
# Domestic details do not indicate an official address or a particular scene.
TYPES=[
 ('ridge_house' ,2,'x',0.0,.416,.42, 1,0,'gallery','redbox'),
 ('fisher'      ,1,'z',0.0,.483,0., 2,0,'narrow','urn'),
 ('lime_hip'    ,1,'x',.55,.388,0., 0,0,'sheet','blind'),
 ('upper_lodge' ,2,'z',0.0,.452,.04, 3,0,'narrow','basket'),
 ('side_lean'   ,2,'x',.46,.78/2,.70, 0,1,'long','bluebox'),
 ('black_slats' ,1,'x',0.0,.472,0., 3,0,'narrow','redbox'),
 ('shutter'     ,2,'x',0.0,.438,.05, 2,1,'gallery','blind'),
 ('warm_tile'   ,1,'z',.59,.385,0., 1,0,'full','basket'),
 ('loft_hip'    ,2,'x',.62,.421,.16, 1,0,'sheet','urn'),
 ('pale_bay'    ,1,'x',0.0,.365,0., 0,0,'full','bluebox'),
 ('salt_house'  ,2,'z',.39,.439,.66, 0,2,'long','blind'),
 ('wood_gable'  ,1,'z',0.0,.495,0., 3,0,'sheet','urn'),
 ('inset_front' ,2,'x',0.0,.46,.81, 1,0,'gallery','basket'),
 ('twin_sash'   ,1,'x',.47,.45,0., 1,0,'narrow','redbox'),
]
# Lime, plank, framing, ceramic. A few warmer roofs only. Keep most cool gray.
PAL=[
 ('efe7d4','785749','4f3931','4c555d'), ('dec9ae','694e3b','443328','535763'),
 ('e7e4d9','8c7461','60524b','6e7882'), ('e9e2d7','593e33','413130','4d5b69'),
 ('eddcc0','78564b','593d31','626a72'), ('dfcfb9','503b34','382d2b','414754'),
 ('dfd5c7','6b5142','4b342c','565968'), ('efe4d3','8d6854','554337','97583e'),
 ('efe8dc','886352','584234','58616a'), ('e4dfcf','907a65','655049','70808d'),
 ('f2e9d6','775748','4d3c33','4f5966'), ('d8d3c6','503b33','382f2d','675a54'),
 ('e5dec7','735948','4b4038','595767'), ('e8d9ca','84583e','533830','814f46'),
]
def _sheet(m,g,c,pts,normal):
    n=cross(dif(pts[1],pts[0]),dif(pts[2],pts[0]))
    if sum(x*y for x,y in zip(n,normal))<0:pts=pts[::-1]
    m.face(g,c,pts)

def _span(a,b,n,ends=False):
    if ends:return [a+(b-a)*i/n for i in range(n+1)]
    return [a+(b-a)*(i+.5)/n for i in range(n)]

class Cottage:
    def __init__(self,h):
        self.id=int(h['style'])%len(TYPES)
        self.m=m=MeshBuilder(10381+self.id*87,HULL)
        self.w,self.d=float(h['w']),float(h['d'])
        self.stem=max(.48,float(h.get('stem',.58)))
        self.pl,self.clad,self.frame,self.tile=PAL[self.id]
        k,f,axis,hip,rise,step,lo,hi,awning,prop=TYPES[self.id]
        self.kind,self.awning,self.prop=k,awning,prop
        self.floors=int(h.get('floors',f))
        self.step=step if self.floors==2 else 0.
        self.y1=2.925+(.00,.12,.07,.16,.015,.105)[self.id%6]
        self.y2=self.y1+(2.45+.07*(self.id%4) if self.floors==2 else 0.)
        self.axis,self.hip,self.pitch=axis,hip,rise
        self.low,self.high=lo,hi
        self.sg=-1 if self.id%3==0 or self.id in (5,8,11) else 1
        self.tile_hi=shade(self.tile,1.32)
        self.shadow=shade(self.frame,.69)
        self.glass=('637786','798f96','667b8b','596e7a')[self.id%4]
        # Some upper volumes are one bay narrower, exposing lower tiled sheds.
        self.cut=(.78 if self.id in (4,10,12) else .14 if self.id in (0,6,8) else 0.) if self.floors==2 else 0.
    def box(self,g,c,x,y,z,w,h,d,lo=.92,hi=1.):
        self.m.box(g,c,(x,y,z),(w,h,d),bot_ao=lo,top_ao=hi)
    def base(self):
        w,d,m=self.w,self.d,self.m
        self.box(S,'928f83',0,(.21-self.stem)/2,-d/2,w+.078,self.stem+.21,d+.08,.62)
        self.box(S,'c2bda9',0,.174,-d/2,w+.114,.068,d+.116,.87)
        # Single low split facing; no raised walkway under the row.
        count=round(w/.48)
        if self.id not in (2,6,9,10):
            for j,x in enumerate(_span(-w/2,w/2,count)):
                a=x-w/count/2+.008
                b=x+w/count/2-.008
                r=m.rng.uniform(.018,.055)
                p=[(a+r,-.10,.041),(b-r,-.10,.041),(b,-.026,.043),
                   (b,.12-r*.6,.043),(b-r,.137,.041),(a+r,.135,.041),
                   (a,.098,.043),(a,-.061,.043)]
                q=[(x+(u-x)*.951,v*.83+.009,.061)for u,v,z in p]
                col=m.tint('8a8379',.27)
                m.face(S,col,q)
                for i in range(2,7):
                    m.face(S,shade(col,.79 if i in (2,6) else 1.15),[p[i],p[i+1],q[i+1],q[i]])
        self.box(W,self.frame,0,.233,-d/2,w+.095,.094,d+.08,.77)
        # Blocking envelope follows the actual occupied volume. Nothing spans
        # the common street or projects a collision step onto the soil.
        m.colbox((0,(self.y1-self.stem)/2,-d/2),(w+.072,self.y1+self.stem,d+.10))
        if self.floors==2:
            m.colbox((self.sg*self.cut/2,(self.y2+self.y1)/2,-(d+self.step)/2),
                     (w-self.cut,self.y2-self.y1,d-self.step))
    def strip(self,g,c,cx,y,z,span,h=.046,dep=.054):
        self.box(g,c,cx,y,z,span,h,dep,.87)
    def body(self,cx,w,depth,front,base,top,finish):
        m=self.m; h=top-base; z=front-depth/2; c=shade(self.clad,.80) if finish in (2,3) else self.pl
        self.box(W if finish in (2,3) else P,c,cx,base+h/2,z,w,h,depth,.80,.77)
        # Corner posts, starters and exposed tie beams with painted lower lip.
        for sg in (-1,1):
            for plane in (front,front-depth):
                self.box(W,self.frame,cx+sg*(w/2-.025),base+h/2,plane,.113,h,.112,.76,.80)
            self.box(W,self.frame,cx+sg*(w/2+.004),top-.154,z,.074,.135,depth,.77)
        for q in (front+.018,front-depth-.018):
            self.strip(W,self.frame,cx,top-.143,q,w+.105,.152,.089)
        if finish:
            high=top-.209 if finish>=2 else base+(.63 if base<1 else .43)
            low=base+.015
            # Dense, independently tinted recessed tongue-and-groove siding.
            # Wall plane under the strips remains visible as narrow joints.
            for plane,sg in ((front,1),(front-depth,-1)):
                pitch=.163 if finish==3 else .21
                n=round((w-.126)/pitch)
                for x in _span(cx-w/2+.063,cx+w/2-.063,n):
                    r=(w-.126)/(2*n)-.006
                    zz=plane+sg*.021
                    col=m.tint(self.clad,.19)
                    a=[(x-r,low,zz),(x+r,low,zz),(x+r,high,zz),(x-r,high,zz)]
                    vc=[shade(col,.75),shade(col,.75),shade(col,.94),shade(col,.94)]
                    m.face(W,col,a if sg>0 else a[::-1],vcols=vc if sg>0 else vc[::-1])
                self.strip(W,shade(self.clad,1.12),cx,high,plane+sg*.028,w-.04,.068,.070)
            for sg in (-1,1):
                n=round(depth/.215)
                for zz in _span(front-depth,front,n):
                    r=depth/(2*n)-.007; x=cx+sg*(w/2+.011)
                    _sheet(m,W,m.tint(self.clad,.13),[(x,low,zz-r),(x,low,zz+r),
                        (x,high,zz+r),(x,high,zz-r)],(sg,0,0))
                self.box(W,self.frame,cx+sg*w/2,high,z,.067,.061,depth)
        if finish==3:
            self.strip(W,self.frame,cx,base+1.,front+.036,w-.05,.07,.045)
        if finish==0 and self.id in (0,2,3,8,12):
            self.strip(W,self.frame,cx,base+.43,front+.017,w-.04,.067,.058)
    def roof(self,cx,w,d,front,y):
        # Roof surfaces and tiles share the same ruled geometry. On hipped
        # planes, both the cover ribs and the lap seams stop on the diagonal.
        m=self.m; along=self.axis=='x'
        a=(w if along else d)/2; b=(d if along else w)/2
        au=a+.30; bv=b+.344; top=au*(1.-self.hip)
        peak=bv*self.pitch; cz=front-d/2; tc=self.tile; ft=self.frame
        def p(u,v,k):return (cx+u,y+v,cz+k) if along else (cx-k,y+v,cz+u)
        # Clad gables. With a hip the continuous closed horizontal soffit
        # replaces the triangular wall infill, no hole under the two slopes.
        self.box(W,shade(ft,.94),cx,y-.042,cz,2*(au if along else bv),.082,2*(bv if along else au))
        if not self.hip:
            for s in (-1,1):
                # Extend the end closure through the little overhang cheeks,
                # so the gable cannot leak sky when approached from below.
                _sheet(m,W,self.shadow,[p(s*(a-.026),-.028,-bv),
                     p(s*(a-.026),peak-.005,0),p(s*(a-.026),-.028,bv)],
                     (s,0,0) if along else (0,0,s))
                # Fill the small triangular cheeks right up to the tile bed.
                wall=[p(s*a,-.04,-b),p(s*a,peak*(1-b/bv),-b),p(s*a,peak-.005,0),
                      p(s*a,peak*(1-b/bv),b),p(s*a,-.04,b)]
                _sheet(m,P,self.pl,wall,(s,0,0) if along else (0,0,s))
                for t in (-1,1):
                    m.beam(W,ft,p(s*(a+.022),.018,t*b),p(s*(a+.022),peak-.049,0.),.086,.091)
                m.beam(W,ft,p(s*(a+.022),-.023,-b),p(s*(a+.022),-.023,b),.127,.094)
                for j in (-.48,0.,.48):
                    m.beam(W,ft,p(s*(a+.034),0,j*b),p(s*(a+.034),(1.-abs(j))*peak-.032,j*b),.087,.071)
                # A little vent, set parallel to the gable below the tie beam.
                if peak>.78:
                    for k in range(4):
                        m.beam(W,shade(ft,1.12),p(s*(a+.055),.31+.074*k,-.23),p(s*(a+.055),.31+.074*k,.23),.041,.043)
        def panel(s,end):
            # local r tangent to gutter, t from gutter to ridge (0..1).
            span=bv if end else au; to=0 if end else top
            def q(r,t,dy=0):
                a1=au-(au-top)*t
                return p(s*a1,peak*t+dy,r) if end else p(r,peak*t+dy,s*bv*(1-t))
            pts=[q(-span,0),q(span,0),q(to,1)]
            if not end:pts.append(q(-to,1))
            _sheet(m,T,tc,pts,(0,1,0))
            m.beam(W,ft,q(-span,0,-.077),q(span,0,-.077),.105,.095)
            # Stamped pan tiles. Individual triangular shoulders catch light;
            # the belly and end cap are cut off at the thrown hip eave.
            n=round(2.*span/.271)
            for j,u in enumerate(_span(-span,span,n)):
                smax=min(1.,(span-abs(u)-.042)/max(1e-6,span-to))
                if smax<=.018:continue
                t1=smax*.998
                col=m.tint(tc,.15)
                for k in (-1,1):
                    _sheet(m,T,shade(col,1.22 if k>0 else .82),
                        [q(u+k*.041,0,.003),q(u,0,.047),q(u,t1,.047),q(u+k*.041,t1,.003)],(0,1,0))
                pts=[q(u-.048,-.004,.006),q(u,-.004,.051),q(u+.048,-.004,.006),q(u,-.004,-.031)]
                _sheet(m,T,self.tile_hi,pts,dif(q(u,0),q(u,.15)))
            for j in range(1,round((au-top if end else bv)/.307)):
                f=j/round((au-top if end else bv)/.307)
                x=span-(span-to)*f-.021
                if x>.013:
                    _sheet(m,T,shade(tc,.77),[q(-x,f,.011),q(x,f,.011),q(x,f-.008,.011),q(-x,f-.008,.011)],(0,1,0))
            for u in _span(-span+.12,span-.12,max(4,round(2*span/.56))):
                m.beam(W,self.clad,q(u,0,-.135),q(u,.093,-.112),.066,.068)
        for s in (-1,1):
            panel(s,False)
            if self.hip:panel(s,True)
            for t in (-1,1):
                m.beam(T,shade(tc,1.16),p(t*au,.016,s*bv),p(t*top,peak+.035,0.),.088,.112)
                m.beam(W,ft,p(t*au,-.039,s*bv),p(t*top,peak-.029,0.),.102,.132)
                if self.hip:
                    m.tube(T,shade(tc,1.32),p(t*au,.066,s*bv),p(t*top,peak+.079,0.),.057,6)
        # Ridge block and the weather-tile roll sit above the two slopes.
        m.beam(T,shade(tc,.78),p(-top-.05,peak+.04,0),p(top+.05,peak+.04,0),.106,.22)
        m.tube(T,self.tile_hi,p(-top-.085,peak+.139,0),p(top+.085,peak+.139,0),.072,7)
        for s in (-1,1):
            m.beam(T,tc,p(s*(top+.046),peak+.096,-.145),p(s*(top+.046),peak+.096,.145),.146,.123)
            m.tube(T,shade(tc,1.16),p(s*(top+.063),peak+.120,0),p(s*(top+.117),peak+.120,0),.110,7)
    def sash(self,x,y,z,span,height,face='F',n=2,railing=False,screen=False):
        # Corner/rear windows are a real return, not a painted black end wall.
        # Frame, opaque blue glazing, horizontal glazing rail, and lintel.
        m=self.m
        def point(q,v,t):
            if face=='F':return (x+q,y+v,z+t)
            if face=='B':return (x-q,y+v,z-t)
            if face=='L':return (x-t,y+v,z+q)
            return (x+t,y+v,z-q)
        def bar(g,c,u,v,t,w,h,d):
            m.box(g,c,point(u,v,t),(w,h,d) if face in 'FB' else (d,h,w),bot_ao=.82)
        a,b=span/2,height/2
        light='c9c5ba' if self.id in (2,8,9) else shade(self.clad,1.28)
        bar(W,self.frame,0,0,.056,span+.093,height+.09,.076)
        for j,u in enumerate(_span(-a,a,n)):
            z0=.097+.005*(j%2)
            q=span/n/2-.029
            m.face(G,m.tint(self.glass,.12),[point(u-q,-b+.023,z0),point(u+q,-b+.023,z0),
                    point(u+q,b-.023,z0),point(u-q,b-.023,z0)],
                   vcols=[shade(self.glass,.76),shade(self.glass,.76),shade(self.glass,1.39),shade(self.glass,1.39)])
        for u in _span(-a,a,n,True):
            bar(W,light,u,0,.112,.047 if abs(u)>.95*a else .034,height+.026,.046)
        for h in (-b,.21*b,b):
            bar(W,light,0,h,.113,span+.066,.041,.045)
        bar(W,self.frame,0,-b-.064,.100,span+.134,.08,.195)
        # On the falling side, the high lane sees these domestic rear
        # elevations before it sees their corresponding doors. A shallow
        # rain hood, reed blind and alternating guard bars read from above.
        if face!='F':
            is_back=face=='B'
            if not is_back and not (face in ('L','R') and self.id in (8,2,9)):return
            if is_back and self.id in (0,2,5,7,8,9,10,11,12):
                bar(M,'625c54',0,b+.183,.165,span+.347,.074,.341)
                bar(W,self.frame,0,b+.154,.346,span+.35,.100,.044)
                for s in (-1.,1.):
                    u=s*(a-.083)
                    m.beam(W,self.frame,point(u,b-.021,.044),point(u,b+.159,.304),.065,.062)
            elif not is_back:
                bar(W,self.frame,0,b+.116,.118,span+.282,.079,.238)
            railing=y>2.3 and self.id in (3,6,8,10,12)
            screen=(is_back and y<2.3 and self.id in (1,4,7,8,11)) or (face=='L' and self.id==9 and y<2.3)

        if railing:
            r=round(span/.185)
            for u in _span(-a,a,r,True):
                bar(M,'69696a',u,-.59*b,.212,.024,.79*b,.025)
            for h in (-b,-.18*b):
                bar(M,'62584e',0,h,.212,span+.071,.044,.054)
                for u in (-a,a):bar(M,'6b6960',u,h,.136,.041,.048,.166)
        if screen:
            # Partly lowered reed blind, with two cords to the bamboo roller.
            s=self.sg; c=.117*span*s
            bar(W,'a8885d',c,.12*b,.16,span*.70,1.57*b,.032)
            for j in range(12):
                bar(W,'c6ab78',c,(.855-j*.131)*b,.183,.70*span,.022,.019)
            for u in (-.29*span,.29*span):
                bar(W,'775741',c+u,.125*b,.196,.014,1.61*b,.016)
            m.tube(W,'8a6745',point(c-.36*span,-.675*b,.184),
                   point(c+.36*span,-.675*b,.184),.032,6)
    def doorway(self):
        # Fixed exterior threshold. The stop is on native terrain, 70 cm out
        # from the wall, not on the little stone sill. No opening or teleport.
        k=self.id; m=self.m; f=self.frame; cc=self.clad
        dw=(1.46,1.26,1.38,1.31,1.52,1.36,1.38)[k%7]
        a=dw/2
        self.box(S,'bab5aa',0,-.042,.159,dw+.265,.236,.405)
        self.box(S,'d1cbbd',0,.076,.16,dw+.234,.043,.394)
        for s in (-1,1):
            self.box(W,f,s*(a+.043),1.16,.061,.097,2.14,.121,.76)
        self.box(W,self.shadow,0,1.155,.057,dw,2.11,.069)
        self.box(W,cc,0,2.23,.075,dw+.26,.125,.145)
        if k in (1,5,6,10,13):
            # Two deep, alternating sliding panels with solid waist boards.
            for s in (-1,1):
                self.box(G,self.glass,s*a/2,1.36,.105,a-.038,1.544,.021,.65)
                self.box(W,cc,s*a/2,.375,.123,a-.031,.504,.034)
            for j,x in enumerate(_span(-a,a,10 if k!=1 else 8,True)):
                self.box(W,cc if j%2==0 else shade(cc,.85),x,1.151,.14,.036,2.064,.040)
            for y in (.174,.627,1.955,2.132):
                self.strip(W,f,0,y,.153,dw+.037,.065,.052)
            self.box(M,'bc9b60',.086,1.115,.196,.028,.245,.034)
        elif k in (2,8,9):
            # Aluminium sash doors with a broad transom and a lower kick panel.
            self.box(G,'5f7581',0,1.27,.12,dw-.048,1.635,.03,.60)
            for x in (-a,0.,a):self.box(M,'b3aea4',x,1.14,.142,.048,2.078,.056)
            for y in (.134,.538,1.737,2.128):self.strip(M,'b7b6ad',0,y,.154,dw+.058,.051,.054)
            self.box(M,'a49e91',0,.319,.128,dw-.026,.361,.04)
            self.box(M,'dad4ba',-.084,1.11,.20,.033,.36,.049)
        else:
            for x in _span(-a,a,round(dw/.124)):
                r=dw/round(dw/.124)*.47
                m.face(W,m.tint(cc,.13),[(x-r,.125,.107),(x+r,.125,.107),(x+r,2.139,.107),(x-r,2.139,.107)])
            for y in (.177,.973,1.881,2.155):self.strip(W,f,0,y,.132,dw+.051,.056,.062)
            for x in (-a,0.,a):self.box(W,f,x,1.126,.129,.06,2.079,.066)
            for x in (-a*.5,a*.5):
                self.box(G,self.glass,x,1.417,.119,a-.108,.819,.023,.76)
                for dx in (-.15,0.,.15): self.box(W,cc,x+dx,1.42,.151,.023,.89,.039)
            self.box(M,'c9ab6e',-.058,1.128,.179,.028,.213,.036)
        # Entry fixture on a free post; the utility plate is kept off glass.
        sg=self.sg
        self.box(M,'4a4a43',-sg*(a+.047),1.938,.171,.113,.191,.116)
        self.box(L,'efe7ce',-sg*(a+.047),1.926,.246,.094,.123,.062)
        self.box(W,'e1d3b4',sg*(a+.044),1.819,.13,.093,.258,.038)
        # Side and door signs remain physical blank plaques; no made-up names.
        if self.prop in ('bluebox','redbox'):
            x=sg*(a+.107); col='9f4137' if self.prop=='redbox' else '416975'
            self.box(M,col,x,1.074,.201,.268,.313,.19)
            self.box(M,shade(col,1.28),x,1.236,.212,.304,.055,.234)
            self.box(M,'2c2f2d',x,1.169,.3,.191,.032,.02)
            self.box(A,'ddd7bc',x,1.037,.302,.131,.050,.017)
    def shed(self):
        # A short ceramic lean-to, or a zinc rain hood. The first-floor
        # overflow on inset upper volumes wraps the side as a separate bay.
        d=self.d; w=self.w; m=self.m; form=self.awning
        f=self.frame; tc=self.tile
        long=form in ('long','full')
        shade_z=.568 if form!='narrow' else .49
        aw=.53*w if form=='sheet' else .93 if form=='narrow' else w/2+.126 if long else 1.098
        aw=min(w/2+.14,aw)
        h=self.y1-.10 if self.step>.17 else 2.697
        zz=-self.step if self.step>.17 else -.011
        lip=h-.234*(shade_z-zz)
        end=shade_z
        clay=form!='sheet'
        roof=T if clay else M
        tcol=tc if clay else ('77888e' if self.id==2 else '7a7972')
        for y,g,c in [(0.,roof,tcol),(-.069,W,self.shadow)]:
            pts=[(-aw,h+y,zz),(-aw,lip+y,end),(aw,lip+y,end),(aw,h+y,zz)]
            m.face(g,c,pts if y==0 else pts[::-1])
        for sg in (-1,1):
            m.beam(W,f,(sg*aw,h-.036,zz),(sg*aw,lip-.036,end),.087,.067)
            q=sg*(aw-.12)
            m.beam(W,f,(q,lip-.216,.062),(q,lip-.08,end-.07),.064,.066)
        self.strip(W,f,0,lip-.056,end-.013,2*aw+.076,.096,.082)
        self.strip(M,'797367',0,lip-.035,end+.039,2*aw+.075,.077,.064)
        for x in _span(-aw+.04,aw-.04,round(2*aw/(.24 if clay else .144)),True):
            m.beam(roof,shade(tcol,1.32),(x,h+.011,zz),(x,lip+.011,end),.036,.048 if clay else .024)
        if self.step>.17:
            # Underlay fills the roof shoulder outside the canopy; private
            # timber screen or planted rail stands on this break, not mid-air.
            self.box(W,'736250',0,self.y1-.061,-d/2,w+.138,.124,d+.147,.72)
            if self.cut>.23:
                x=-self.sg*(w/2-self.cut*.47); a=self.cut/2+.197
                def p(xo,zo):return (x-self.sg*xo,self.y1+.159-.214*(xo+a),zo)
                _sheet(m,T,tc,[p(-a,-d-.19),p(-a,.07),p(a,.07),p(a,-d-.19)],(0,1,0))
                for u in _span(-d-.181,.065,round(d/.233),True):
                    m.beam(T,self.tile_hi,p(-a,u),p(a,u),.054,.042)
                m.beam(W,f,p(a,-d-.20),p(a,.115),.119,.115)
        if form=='gallery' and self.floors==2:
            x=self.sg*.25; span=w*.735; ypos=self.y1+.055
            self.box(W,self.clad,x,ypos-.063,.207-self.step/2,span,.14,.57+self.step,.66)
            for yy in (ypos+.103,ypos+.784):
                self.strip(W,f,x,yy,.487,span,.069,.06)
            for u in _span(x-span*.5,x+span*.5,round(span/.176),True):
                self.box(W,shade(self.clad,.89),u,ypos+.398,.476,.035,.81,.048)
            for s in (-1,1):
                self.box(W,f,x+s*span/2,ypos+.403,.222-self.step/2,.053,.765,.056)
                self.box(W,f,x+s*span/2,ypos+.777,.222-self.step/2,.053,.063,.553+self.step)
    def plant(self,x,y,box=False):
        # Low, messy flowering geraniums or sword-shaped potted leaves set
        # beside the sash. Plant sprigs start at the soil surface.
        m=self.m; r=m.rng; z=.34; c='9b5c47'if self.id%3 else '756450'
        if box:
            z=.24
            self.box(W,'83593b',x,y-.111,z,.654,.185,.238,.73)
            self.box(W,'3b3a2b',x,y-.013,z,.61,.036,.201)
            for s in (-1,1):
                self.box(M,'615d58',x+s*.22,y-.209,z-.06,.055,.063,.26)
        else:
            y=.273
            m.tube(S,c,(x,-.094,z),(x,y-.028,z),.128,9,.177)
            m.tube(S,shade(c,1.20),(x,y-.048,z),(x,y+.019,z),.197,9)
            m.tube(S,'594637',(x,y+.014,z),(x,y+.033,z),.160,8)
        for k in range(22):
            a=k*2.396; a0=r.uniform(-.234,.234) if box else r.uniform(-.057,.057)
            l=r.uniform(.05,.128) if box else r.uniform(.066,.194)
            h=r.uniform(.091,.24) if box else r.uniform(.142,.331)
            x0=x+a0; z0=z+r.uniform(-.027,.027); ca,sa=math.cos(a),math.sin(a)
            x1=x0+ca*l; z1=z0+sa*l; q=(x0,y,z0)
            p=(x1,y+h*.97,z1); u=(x0+ca*l*.53,y+h*.72,z0+sa*l*.53)
            for sg in (-1,1):
                e=(u[0]+sa*sg*.046,u[1]-.046,u[2]-ca*sg*.046)
                col=r.choice(('62804b','6a8744','516c3b','748e48'))
                _sheet(m,A,col,[q,e,u],(0,1,0))
                _sheet(m,A,shade(col,1.25),[u,e,p],(0,1,0))
            if box and k%5==1:
                m.sphere(A,'c44c40' if k%2 else 'f2d9b4',p,.047,.04,.045,5,3)
    def detail(self):
        m=self.m; w,d=self.w,self.d; sg=self.sg
        # Roof discharge return and its straps. The pipe is on the end of
        # the eave, not suspended at the height of a former terrain variant.
        x=sg*(w/2-.137); z=.145
        col=('82786b','756c64','60686c','81888a')[self.id%4]
        runoff=(.344 if self.axis=='x' else .30)-self.step
        e=self.y2-.060
        end=x
        if self.step>.17 and self.awning=='gallery':
            e=self.y1-.075; runoff=.467
            end=sg*(.25+w*.735*.5-.048)
        elif self.step>.17:
            e=self.y1-.135-.234*(.568+self.step); runoff=.607
        m.tube(M,col,(x,.166,z),(x,e-.284,z),.043,7,caps=True)
        m.tube(M,col,(x,e-.284,z),(end,e,runoff),.043,7)
        m.tube(M,col,(x,.166,z),(x,.066,z+.093),.044,7)
        for y in (.48,1.816,e-.48):
            self.box(M,shade(col,.79),x,y,.107,.096,.038,.201)
        if self.id in (2,4,7,8,9,10,13):
            # A rain return on the actual high side, strapped to the
            # cladding. Align to the roof width when the upper floor recedes.
            xx=sg*(w/2-.176)
            zz=-d-.136
            eave=self.y2-.081
            m.tube(M,col,(xx,.119,zz),(xx,eave-.292,zz),.041,7)
            m.tube(M,col,(xx,eave-.292,zz),(xx,eave,-d-.308),.041,7)
            m.tube(M,col,(xx,.119,zz),(xx,.056,zz-.13),.042,7)
            for level in (.42,1.69,eave-.47):
                self.box(M,shade(col,.77),xx,level,zz+.054,.114,.044,.205)
    def windows(self):
        m=self.m; w,d=self.w,self.d; sg=self.sg; st=self.id
        a=w*.5
        for s in (-1,1):
            # Some entries have a tall shutter, others a broad sash. A pair
            # of half windows and one narrow utility light break repetition.
            side=(s==sg)
            available=a-1.122
            sx=s*(a*.5+.387)
            span=available*(.855 if side and self.prop in ('bluebox','redbox') else .96)
            if self.prop in ('bluebox','redbox') and side:sx+=s*.074
            if side and st in (3,4,7,9,12):
                self.sash(sx,1.696,.006,span*.78,.735,n=2)
                self.strip(W,self.frame,sx,2.134,.138,span*.80+.18,.063,.243)
            elif st in (5,11,13) and not side:
                self.sash(sx,1.442,.0,span*.77,1.55,n=2)
                # Small slatted rain shutter tucked to one side of the sash.
                x=sx+s*(span*.398+.084)
                self.box(W,self.frame,x,1.421,.093,.128,1.617,.058)
                for j in range(8):self.strip(W,self.clad,x,.78+j*.18,.126,.126,.055,.034)
            else:
                self.sash(sx,1.508,.0,span,1.137,n=3 if span>1.48 else 2,
                          screen=(self.prop=='blind' and not side),
                          railing=(side and st in (0,5,6)))
            if not side:
                if self.prop=='urn':self.plant(sx,.28)
                if self.prop=='basket':self.plant(sx,.868,True)
        for s in (-1,1):
            face='R' if s==1 else 'L'
            self.sash(s*a,1.649 if s==sg else 1.428,-d*(.43 if s==1 else .54),
                     min(1.83,d*.396),.83 if s==sg else 1.119,face,n=2)
            if st in (0,3,4,6,11):
                self.box(W,self.clad,s*(a+.064),2.279,-d/2,.163,.075,d*.71)
        self.sash(.286*sg,1.524,-d,w*.457,1.03,'B',n=3)
        if self.floors!=2:return
        width=w-self.cut; x=self.cut*sg*.5
        h=self.y1+1.294
        if st in (3,6,10):
            self.sash(x,h,-self.step,width*.69,1.37,n=4,railing=st!=6)
            self.strip(W,self.clad,x,h+.797,-self.step+.097,width*.772,.069,.143)
        else:
            for s in (-1,1):
                self.sash(x+s*width*.227,h+(.021*s),-self.step,
                          width*(.317 if s==sg else .365),1.183,n=2,railing=st==8 and s==sg)
            self.box(W,self.frame,x,h-.051,-self.step+.044,.079,2.343,.088,.77)
        self.sash(x,h,-d,width*.63,1.113,'B',n=3)
        for s in (-1,1):self.sash(x+s*width/2,h,-(d+self.step)/2,(d-self.step)*.455,1.021,'R' if s==1 else 'L')
    def create(self):
        self.base()
        self.body(0.,self.w,self.d,0.,.249,self.y1,self.low)
        cx=self.sg*self.cut/2; width=self.w-self.cut
        if self.floors==2:
            self.body(cx,width,self.d-self.step,-self.step,self.y1-.014,self.y2,self.high)
            self.strip(W,self.frame,0,self.y1-.01,.022,self.w+.124,.128,.118)
        self.roof(cx,width,self.d-self.step,-self.step,self.y2)
        self.doorway()
        self.windows()
        self.shed()
        self.detail()
        return self.m

def build(path, homes, details=None):
    """Export a single world-space scene and native static -colonly proxy."""
    dst=MeshBuilder(10200,HULL); info=[]
    for j,h in enumerate(homes):
        h=dict(h); h.setdefault('style',j)
        obj=Cottage(h); memo=obj.create()
        yaw=float(h['yaw']); s,c=math.sin(yaw),math.cos(yaw)
        origin=np.array([h['x'],h['y'],h['z']],dtype=float)
        mat=np.array([[c,0.,-s],[0.,1.,0.],[s,0.,c]],dtype=float)
        acc=0; ext=[]
        for g,(v,n,co,ix) in memo.groups.items():
            if not ix:continue
            a,b,colors,tri=dst.groups[g]
            offset=len(a); xyz=np.asarray(v)
            ext.append(xyz); acc+=len(ix)//3
            a.extend((xyz@mat+origin).tolist())
            b.extend((np.asarray(n)@mat).tolist())
            colors.extend(co); tri.extend((np.asarray(ix)+offset).tolist())
        ext=np.vstack(ext)
        assert np.isfinite(ext).all()
        lower,upper=ext.min(axis=0),ext.max(axis=0)
        assert lower[0]>=-obj.w/2-.46 and upper[0]<=obj.w/2+.46,(lower,upper)
        assert lower[2]>=-obj.d-.55 and upper[2]<=.66,(lower,upper)
        info.append(dict(style=obj.id,kind=obj.kind,floors=obj.floors,
                     threshold=origin.tolist(),stop=(origin+.70*mat[2]).tolist(),
                     envelope=[lower.round(5).tolist(),upper.round(5).tolist()],
                     triangles=acc))
    if details: details(dst)
    dst.export(path)
    return info
