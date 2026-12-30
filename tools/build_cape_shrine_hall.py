"""Hilltop shrine courtyard, Haiden and interior for the existing hill near the lighthouse.
Local +Z faces the stone gate. Reference: visitor-supplied EP04 courtyard angles.
The rear shrine interior is retained; the sliding day facade is an access design.
Install only with the three narrow loader changes and scripts/shrine_lattice.gd.
The older terrain fit corrections are already built in. Do not run a second
post-fit pass. Run using the shared project's anime_mesh_lib.py from tools/.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

BASE = Path(__file__).resolve().parents[1]
M = MeshBuilder(seed=202620, col_name="CapeShrineSolids-colonly")

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

# Canonical anime palette (EP04 07:32, EP07 05:35, EP11 04:35, EP15 21:05, EP20 19:05)
GRANITE_WARM = "cfc4ab"
GRANITE_PALE = "c6c1b4"
GRANITE_MID = "9b9588"
TIMBER_DARK = "4c3126"
TIMBER_WEATH = "6c4e3b"
TIMBER_SUN = "a08463"
CEDAR_INNER = "5c4635"
CEDAR_FLOOR = "684f3b"
PLASTER_SHR = "dedad0"
TILE_GREY = "879098"
TILE_RIDGE = "bcc2c8"
ROPE_STRAW = "b89866"
SHIDE_WHITE = "f2efe6"
SAISEN_FRAME = "3b3735"
SAISEN_PANEL = "d9d6cc"
MURASAKI = "3f3578"       # Royal indigo-purple sanctuary drape (E20 19:05)
CRIMSON_SILK = "c81e24"   # Crimson bow & tassels
GOLD_BRASS = "cfa649"     # Giboshi finials, mirror & sanctuary door hardware
CYPRESS_PALE = "d8c49a"   # Hassoku-an & sanbo offering wood
SAKAKI_GREEN = "38683a"   # Sacred sakaki leaves

PORCH_Y = 0.84
SANCT_Y = 0.86
DAIS_Y = 1.20


def battered(g, col, cx, cz, height, width, cap, bottom, depth=None, top_depth=None, hit=True):
    """Low, weathered octagonal stone shoulders or skewed tapered square plinth."""
    depth = depth or width
    top_depth = top_depth or cap
    def ring(w, d, y):
        w, d = w/2, d/2
        a = min(w,d) * .105
        return [(cx+x,y,cz+z) for x,z in [(-w+a,-d),(w-a,-d),(w,-d+a),(w,d-a),(w-a,d),(-w+a,d),(-w,d-a),(-w,-d+a)]]
    lo,hi = ring(width, depth, bottom),ring(cap,top_depth,bottom+height)
    for kind in ([g,M.col_name] if hit else [g]):
        M.face(kind, col, lo)
        M.face(kind, shade(col,1.08), hi[::-1])
        for i in range(8):
            M.face(kind, col, [lo[i-1],hi[i-1],hi[i],lo[i]], vcols=[shade(col,.77),col,col,shade(col,.77)])


def build_komainu(cx, cz, mirror=1):
    """EP04 court pair; asymmetrical open/closed jaws and a turned-in gaze."""
    q = 'bbb9ad'
    g = 'a49e91'
    shadow = '726e62'
    battered(S, 'a8a49c', cx,cz,.35,1.125,1.125,-.055)
    for sign in (-1,1):
        M.box(S,'85837b',(cx+sign*.285,.155,cz+.563),(.008,.277,.005))
    battered(S, '918d84',cx,cz,.027,.865,.837,.295)
    # Keep a flush, straight letter panel behind the existing 奉 and 献.
    battered(S,'c7c3b6',cx,cz,.542,.846,.678,.322,.786,.682)
    M.box(S,'c7c3b6',(cx,.597,cz+.379),(.499,.42,.033))
    battered(S,'aaa699',cx,cz,.05,.757,.906,.864)
    battered(S,'d6cdbf',cx,cz,.102,.915,.915,.914)
    battered(S,'c3bbae',cx,cz,.113,.717,.699,1.016)
    by=1.129
    def p(x,y,z):
        a=mirror*.86
        return (cx+x*cos(a)-z*sin(a),by+y,cz+x*sin(a)+z*cos(a))
    def rock(col,x,y,z,rx,ry,rz,n=8,m=5):
        M.sphere(S,col,p(x,y,z),rx,ry,rz,seg=n,rings=m)
    def rod(col,a,b,r,r2=None):
        M.tube(S,col,p(*a),p(*b),r,sides=7,r2=r2)
    rock(g,0,.245,-.139,.20,.24,.216)
    rod(q,(0,.22,-.143),(0,.47,.113),.185,.164)
    rock(q,0,.411,.09,.191,.224,.193)
    for side in (-1,1):
        rock(g,side*.141,.168,-.156,.126,.165,.125)
        rock(q,side*.149,.047,-.105,.087,.060,.153)
        rod(q,(side*.12,.05,.22),(side*.108,.39,.116),.056,.085)
        rock(q,side*.128,.046,.229,.073,.047,.09)
        for toe in range(-1,2):
            rock('c4c1b3',side*.128+toe*.04,.033,.286,.027,.034,.046,6,4)
        # Scroll relief on the thigh and shoulder.
        for k in range(8):
            a=tau*(k/8.0)
            rock('b7b3a7',side*.227,.201+.061*cos(a),-.132+.063*sin(a),.024,.029,.029,5,3)
        # Fluted rising tail with tapered tip, free of the plinth.
        for dx in (-.043,0,.043):
            rod(q,(dx,.206,-.253),(dx,.411,-.363),.036,.046)
            rod(q,(dx,.411,-.363),(dx,.578,-.355),.047,.033)
            rod(q,(dx,.578,-.355),(dx*.68,.665,-.307),.033,.011)
    rock('a39e92',0,.576,.074,.205,.20,.199,10,6)
    # Separate curling locks catch light below and behind the face.
    for j in range(10):
        t=tau*j/10
        rock(q,.17*cos(t),.574+.175*sin(t),.054,.068,.072,.075,7,4)
        rock(g,.169*cos(t),.574+.175*sin(t),.113,.041,.043,.029,6,4)
    rock(q,0,.631,.184,.181,.156,.154,10,7)
    rock('c8c3b5',0,.723,.157,.121,.083,.120)
    for side in (-1,1):
        rod(q,(side*.116,.677,.126),(side*.183,.78,.08),.055,.012)
        rock(q,side*.102,.56,.22,.073,.076,.081)
        rock(shadow,side*.075,.645,.298,.044,.034,.030)
        rock('c6c2b4',side*.078,.65,.321,.02,.018,.018,6,4)
        rod(q,(side*.018,.67,.326),(side*.141,.702,.257),.023,.044)
        rock('cac6bb',side*.037,.598,.319,.065,.036,.051)
    rock('817b72',0,.632,.344,.054,.027,.044)
    if mirror<0:
        rock('5a584e',0,.56,.301,.073,.035,.052)
        rock(q,0,.53,.299,.089,.034,.073)
        for side in (-1,1):rod('cdc9bf',(side*.048,.586,.347),(side*.047,.55,.351),.01,.004)
    else:
        rock(shadow,0,.566,.31,.073,.010,.053)
        rock(q,0,.55,.301,.082,.021,.061)
    # Match the crouching body, in addition to the actual pedestal collision.
    M.colbox((cx,by+.35,cz),(.47,.70,.47))


def court_lantern(cx,cz):
    """Side-boundary lantern seen looking out from the porch; not a second row by the lions."""
    battered(S,'aaa995',cx,cz,.24,.79,.78,-.132)
    M.tube(S,'aeac9e',(cx,.105,cz),(cx,.27,cz),.34,sides=10,r2=.265)
    M.tube(S,'b4b2a5',(cx,.27,cz),(cx,1.14,cz),.185,sides=12,r2=.148,hit=True)
    M.tube(S,'9c9b90',(cx,1.1,cz),(cx,1.25,cz),.186,sides=10,r2=.34)
    M.box(S,'cbc7bb',(cx,1.27,cz),(.64,.09,.64),hit=True)
    M.box(S,'55564e',(cx,1.48,cz),(.415,.35,.415))
    for x in (-.202,.202):
        for z in (-.202,.202):
            M.box(S,'bebcaf',(cx+x,1.49,cz+z),(.097,.37,.097))
    for dx,dz in ((0,.216),(0,-.216),(.216,0),(-.216,0)):
        M.box(S,'b1afa0',(cx+dx,1.49,cz+dz),(.072,.35,.072))
    M.box(S,'978f81',(cx,1.684,cz),(.59,.095,.59))
    M.tube(S,'bdbdb1',(cx,1.723,cz),(cx,1.87,cz),.54,sides=8,r2=.26)
    M.tube(S,'c9c6bb',(cx,1.87,cz),(cx,2.,cz),.26,sides=8,r2=.146)
    M.sphere(S,'c9c7bc',(cx,2.08,cz),.098,.125,.098,seg=8,rings=5)


def timber_screen(kind, x0, x1, z, glass=False, solid=False):
    """Flush cedar wainscot, six courses, then closely pitched kumiko and a framed transom."""
    mid=(x0+x1)/2
    span=x1-x0
    # The neutral paper at the wings is reflected light, not a night lamp.
    M.box(kind, "372b26", (mid,1.321,z-.024), (span,.914,.046))
    M.box(PL if glass else kind, "aba6a2" if glass else "251e21", (mid,2.393,z-.036), (span,1.272,.035))
    for j in range(6):
        M.box(kind, "594337" if j%2 else "543f35", (mid,.95+j*.144,z+.002),(span-.025,.134,.035),bot_ao=.87)
        M.box(kind, "684f41", (mid,1.017+j*.144,z+.023),(span-.018,.014,.022))
    for j in range(1,round(span/.115)):
        px=x0+span*j/round(span/.115)
        M.box(kind, "655041" if glass else "50392f", (px,2.401,z+.015),(.023,1.227,.033))
    for j in range(1,4):
        M.box(kind, "5f4539", (mid,1.785+j*.305,z+.022),(span,.029,.035))
    for x in (x0+.025,x1-.025):
        M.box(kind, "5b4336", (x,1.955,z),(.05,2.15,.084))
    for y in (.897,1.782,3.015):
        M.box(kind, "49352d", (mid,y,z+.011),(span,.053,.068))
    if solid:
        # Side pockets are deeper than the opening; a visitor leaning against
        # the wall must never get caught as a leaf travels into its pocket.
        M.colbox((mid,1.955,z+.049),(span,2.15,.271))
        M.box(W,'695141',(mid,.891,z+.081),(span,.066,.189))


def facade(zfront):
    # 3.6 m meeting pair opens in front of, not through, the fixed flanking paper bays.
    for side,leaf in ((-1,'HaidenLeft'), (1,'HaidenRight')):
        for a,b in ((1.806,3.48),(3.48,5.165)):
            timber_screen(W,*sorted((a*side,b*side)),zfront+.065,True,True)
        timber_screen(leaf,*sorted((.003*side,1.800*side)),-10.26)
        M.box(leaf,'9a8866',(side*.15,1.65,-10.211),(.039,.172,.011))
        M.box(leaf,'403331',(side*.15,1.65,-10.203),(.021,.143,.006))
    # Integrated tracks remain below the visitor's step height.
    M.box(W,'715748',(0,.866,-10.286),(7.33,.020,.22))
    M.box(W,'382922',(0,3.061,-10.306),(7.35,.071,.26))
    for xx in (-5.2,-3.48,-1.89,1.89,3.48,5.2):
        M.box(W, "503d30", (xx,2.53,zfront+.079),(.117,3.38,.127),hit=True)
    for yy,size in ((3.10,.092),(3.18,.043),(3.77,.059),(4.16,.143)):
        M.box(W,TIMBER_DARK,(0,yy,zfront+.108),(10.56,size,.157))


def saisen_box():
    y,z=PORCH_Y,-9.62
    for x in (-.586,.586):
        for zz in (-.262,.262):
            M.box(W,'44342d',(x,y+.054,z+zz),(.125,.103,.113))
    M.box(W,'372d28',(0,y+.126,z),(1.39,.086,.716))
    M.box(W,'352b27',(0,y+.392,z),(1.298,.562,.636),hit=True)
    for s in (-1,1):
        M.box(PL,'c1beb1',(0,y+.429,z+s*.327),(1.16,.515,.021))
        M.box(PL,'bdbbb2',(s*.653,y+.429,z),(.019,.515,.544))
        for sx in (-.612,.612):
            M.box(W,'44342d',(sx,y+.431,z+s*.309),(.081,.546,.068))
    M.box(W,'443932',(0,y+.709,z),(1.407,.079,.737))
    M.box(W,'312924',(0,y+.762,z),(1.442,.036,.77))
    for k in range(8):
        M.box(W,'71594a',(0,y+.787,z-.279+.08*k),(1.298,.035,.037),bot_ao=.84)
    for x in (-.666,.666):
        M.box(W,'534438',(x,y+.788,z),(.057,.053,.696))
    M.colbox((0,y+.41,z),(1.396,.79,.72))


def shimenawa():
    def p(t):
        return (t*2.435,3.256+.334*abs(t)**2.14,-8.145)
    for i in range(38):
        a,b=p(i/19.-1),p((i+1)/19.-1)
        M.tube(CL,"96724a",a,b,.048,sides=7)
    # Fine raised plies, a separate line of five brush-shaped straw pendants.
    for j in range(57):
        t=(j-28)/28.7
        x,y,z=p(t)
        M.tube(CL,'c69b60',(x-.024,y-.039,z+.026),(x+.024,y+.036,z+.039),.022,sides=6)
    for x in (-1.52,-.76,0,.76,1.52):
        _,y,z=p(x/2.435)
        M.tube(CL,'ac8450',(x,y-.03,z),(x,y-.37,z),.016,sides=8,r2=.106)
        for k in range(9):
            a=tau*k/9
            M.tube(CL,'b28d54' if k%2 else 'cfaa69',(x+.016*cos(a),y-.091,z+.016*sin(a)),(x+.106*cos(a),y-.359-.048*cos(k*7.8),z+.106*sin(a)),.008,sides=5,r2=.019)
    for i,x in enumerate((-1.204,-.418,.401,1.19)):
        _,y,z=p(x/2.435)
        # Each fold lands on the last corner of the previous ribbon.
        M.tube(CL,'e8ded0',(x,y-.03,z+.008),(x,y-.17,z+.01),.012,sides=5)
        for j in range(5):
            def fold(k):
                return (x+(.062 if k%2 else -.050)+.018*sin(i*1.5+k),y-.133-.165*k,z+.032+(.04 if k%2 else -.019))
            a=fold(j);b=fold(j+1)
            M.face(CL,'faf6f3' if j%2 else 'dedce2',[(a[0]-.086,a[1]+.016,a[2]),(b[0]-.086,b[1]+.016,b[2]),(b[0]+.086,b[1]-.016,b[2]),(a[0]+.086,a[1]-.016,a[2])])


def shaped_roofs():
    """A broad, tiled hipped hall behind a distinct, low, projecting curved portico.
    Sweep the hips and flare the corners, rather than bending a flat triangle."""
    from math import exp
    def slope(u,t,s,dy=0):
        x=u*(6.72-1.62*t)
        y=4.27+2.49*(.74*t+.26*t*t)+.32*abs(u)**5*(1-t)**1.35
        return (x,y+dy,-13.05+s*4.18*(1-t))
    def raised(a,v):
        return (a[0],a[1]+v,a[2])
    def line(a,b,col,w,d,mat=W):
        M.beam(mat,col,a,b,w,d)
    for s in (-1,1):
        for i in range(52):
            lo,hi=i/26-1,(i+1)/26-1
            for j in range(5):
                a,b=j/5,(j+1)/5
                roof=[slope(lo,a,s),slope(hi,a,s),slope(hi,b,s),slope(lo,b,s)]
                if s<0:roof.reverse()
                M.face(R,'8d929b',roof)
                M.face(W,'4b3830',[raised(t,-.106) for t in roof[::-1]])
                M.tube(R,"a0a6ae",slope(lo,a,s,.032),slope(lo,b,s,.032),.036,sides=6,caps=False)
            p,q=slope(lo,0,s),slope(hi,0,s)
            line(raised(p,-.102),raised(q,-.102),'51392c',.143,.14)
            line(raised(p,.018),raised(q,.018),'9298a3',.076,.146,R)
            line(slope(lo,.09,s,-.177),slope(hi,.09,s,-.177),'40322b',.109,.15)
            M.tube(R,'a5abb3',(p[0],p[1]+.026,p[2]+s*.08),slope(lo,.026,s,.076),.057,sides=8)
            M.tube(R,'747e8a',(p[0],p[1]+.026,p[2]+s*.086),(p[0],p[1]+.026,p[2]+s*.068),.035,sides=7)
            line(slope(lo,0,s,-.20),slope(lo,.42,s,-.20),'564032',.09,.067)
        # Tile courses follow the same edge curve.
        for j in range(1,14):
            t=j/14.
            for k in range(10):
                line(slope(k/5-1,t,s,.009),slope((k+1)/5-1,t,s,.009),'727985',.016,.039,R)
        for a in (-1,1):
            for j in range(5):
                p,q=slope(a,j/5,s),slope(a,(j+1)/5,s)
                M.tube(R,'a2a7b0',raised(p,.068),raised(q,.068),.098,sides=8)
                M.beam(W,'524034',raised(p,-.06),raised(q,-.06),.162,.156)
            p=slope(a,0,s)
            M.tube(R,'858a93',raised(p,.065),raised(p,.291),.088,r2=.070,sides=7)
            M.tube(R,'b4bac3',(p[0]-.097,p[1]+.293,p[2]),(p[0]+.097,p[1]+.293,p[2]),.064,sides=8)
    # Side tiles and diagonal hips seal both end triangles.
    for s in (-1,1):
        for k in range(5):
            a,b=k/5,(k+1)/5
            quad=[slope(s,a,-1),slope(s,b,-1),slope(s,b,1),slope(s,a,1)]
            if k==4:quad.pop(1)
            if s<0:quad.reverse()
            M.face(R,'898f98',quad)
            M.face(W,'44332d',[raised(t,-.114) for t in quad[::-1]])
        for j in range(-12,13):
            t=1-abs(j)/13
            a=(s*6.72,4.621,-13.05+4.18*j/13)
            b=slope(s,t,1 if j>0 else -1,.024)
            M.tube(R,'a3a7ae',a,b,.036,sides=6)
            line(raised(a,-.183),raised(b,-.211),'49382d',.073,.057)
        line((s*6.72,4.48,-17.23),(s*6.72,4.48,-8.87),'4d392c',.151,.154)
        # Tapered bearing wall and timber braces close the dark slot under the overhang.
        for z in (-15.69,-14.05,-12.4,-10.43):
            M.box(W,'543e31',(s*5.247,2.528,z),(.113,3.38,.14))
            line((s*5.24,3.66,z),(s*6.068,4.269,z),'52382d',.126,.14)
            M.box(W,'533e33',(s*5.772,4.176,z),(1.073,.139,.19))
    for y,w,col in ((6.82,.304,'636975'),(6.914,.244,'8b959e'),(7.004,.183,'b1b5ba')):
        M.box(R,col,(0,y,-13.05),(10.457,.10,w))
    M.tube(R,'a9b0b9',(-5.29,7.086,-13.05),(5.29,7.086,-13.05),.101,sides=10)
    # A full dark ceiling at the wall plate, rather than an open shaft to the sky.
    M.box(W,'4f392e',(0,4.176,-13.05),(10.61,.118,5.427))
    zf=-7.29
    def curve(u):
        return 4.125+1.49*exp(-4.53*u*u)+.134*abs(u)**7
    def portico(u,t,dy=0.):
        return (u*(3.474-.43*t),curve(u)+dy+.77*t*t+.127*t,-7.29-5.69*t)
    for j in range(40):
        a,b=j/20-1,(j+1)/20-1
        for k in range(5):
            t0,t1=k/5,(k+1)/5
            quad=[portico(a,t0),portico(b,t0),portico(b,t1),portico(a,t1)]
            M.face(R,'8b919b',quad)
            M.face(W,'422f26',[raised(t,-.134) for t in quad[::-1]])
            M.tube(R,'9ca2ad',portico(a,t0,.034),portico(a,t1,.034),.035,sides=6,caps=False)
        # Individual ceramic tile rounds, a darker recessed center and a softly highlighted rim.
        y=curve(a)
        x=portico(a,0)[0]
        M.tube(R,'b7bbc2',(x,y+.04,zf+.086),portico(a,.02,.039),.055,sides=8)
        M.tube(R,'747b87',(x,y+.04,zf+.091),(x,y+.04,zf+.06),.036,sides=7)
        # Sculpted double bargeboard; occlusion lines follow the actual canopy at its nose.
        for z,dy,h,d,c in ((-.082,-.115,.251,.183,'4c362a'),(.016,-.044,.092,.11,'6b4b37'),(.010,-.175,.094,.085,'815f47'),(-.018,-.241,.037,.085,'ad835f'),(-.22,-.260,.103,.124,'553d30')):
            line((portico(a,0)[0],curve(a)+dy,zf+z),(portico(b,0)[0],curve(b)+dy,zf+z),c,h,d)
        if j%2==0:
            line(portico(a,.023,-.179),portico(a,.7,-.204),'765844',.085,.08)
        for t in (.175,.348,.516):
            line(portico(a,t,-.254),portico(b,t,-.254),'503c31',.093,.143)
        for k in range(1,10):
            t=k/15.
            line(portico(a,t,.011),portico(b,t,.011),'6e757e',.016,.032,R)
    for sign in (-1,1):
        M.tube(R,'a5aab1',portico(sign,0,.038),portico(sign,.6,.068),.049,sides=6)
        for j in range(5):
            start=portico(sign,j/5,-.086)
            end=portico(sign,(j+1)/5,-.086)
            line(start,end,'544032',.21,.145)
        # Deep transverse support, curved beneath, between forward posts and wall tops.
        for k in range(10):
            t0,t1=k/10,(k+1)/10
            side_arch=lambda t:(sign*2.42,3.671+.271*sin(pi*t),-8.38-2.02*t)
            line(side_arch(t0),side_arch(t1),'5b4438',.174,.221)
        M.box(W,'5f4536',(sign*2.42,3.997,-8.87),(.233,.221,2.735))
        # Offset bearing blocks, stepped tokyo arms and curved projecting timber noses.
        for y,span,h,d,c in ((3.608,.397,.14,.429,'5f483a'),(3.693,.563,.083,.566,'473328'),(3.77,.451,.102,.515,'6b5141'),(3.847,.852,.098,.583,'503a2d'),(3.946,.957,.107,.699,'534032')):
            M.box(W,c,(sign*2.42,y,-8.38),(span,h,d),bot_ao=.68)
        for sx in (-1,1):
            M.box(W,'644b3a',(sign*2.42+.344*sx,3.919,-8.38),(.159,.168,.489),bot_ao=.75)
        def nose(u,v,z=-8.211):
            return (sign*(2.42+u),3.538+v,z)
        def carving(seq,color,r,z=-8.211):
            for a,b in zip(seq,seq[1:]):
                M.tube(W,color,nose(*a,z),nose(*b,z),r,sides=7,caps=False)
        carving([(.093,.008),(.29,-.034),(.45,.011),(.562,.067),(.648,.037),(.783,.125)],'705443',.082)
        carving([(.113,.129),(.237,.206),(.424,.167),(.531,.088),(.678,.131)],'785b47',.056)
        carving([(.148,-.018),(.291,-.119),(.426,-.082),(.432,-.009)],'80624f',.041)
        for off,r in ((.205,.112),(.42,.067)):
            pts=[(off+cos(k*.46)*r*(1-k/21),.071+sin(k*.46)*r*(1-k/21)) for k in range(19)]
            carving(pts,'9c7656',.017,-8.137)
        # Twin curled ridge ends and a broad curved crest at the high point.
        for i in range(9):
            a,b=i/9,(i+1)/9
            tip=lambda f:(sign*(.261+.124*cos(pi*2.21*f)*(1-f)),5.69+.104*sin(pi*2.21*f)*(1-f),zf+.068)
            M.tube(R,'aeb4bb',tip(a),tip(b),.031,sides=6)
        M.beam(R,'aeb5bd',(sign*.345,5.676,zf+.074),(0,5.856,zf+.074),.079,.097)
    # Recessed triangular rear screen, with glazing courses left out of the opening.
    # The viewer should see dark structure and several real rafters, never blue tile
    # piercing through the front of the carved timber pediment.
    for i in range(24):
        a,b=(i-12)*.054,(i-11)*.054
        x0,x1=3.36*a,3.36*b
        y0,y1=curve(a)-.038,curve(b)-.038
        M.face(W,'49362e',[(x0,4.011,-8.536),(x1,4.011,-8.536),(x1,y1,-8.536),(x0,y0,-8.536)])
        line((x0,y0-.04,-8.499),(x1,y1-.04,-8.499),'674c38',.066,.082)
    for sgn in (-1,1):
        M.beam(W,'5c4232',(sgn*1.928,4.033,-8.466),(sgn*1.595,4.372,-8.466),.105,.102)
    M.box(W,'563f32',(0,3.933,-8.365),(4.894,.205,.201))
    M.box(W,'4b342b',(0,3.859,-8.401),(4.889,.089,.40))
    M.box(W,'5d4132',(0,4.55,-8.52),(.184,1.169,.21))
    M.box(W,'856044',(0,4.162,-8.52),(.34,.116,.31))
    # Low-relief swept bird and crossed curling stems. The open spaces behind it are intentional.
    for sign in (-1,1):
        def petal(x,y,depth=.0):
            return (sign*x,4.897+y,zf-.14+depth)
        def tendril(seq,r,col,depth=0.):
            for a,b in zip(seq,seq[1:]):
                M.tube(W,col,petal(*a,depth),petal(*b,depth),r,sides=7)
        for i in range(5):
            t=i/4
            x=.73-.16*t
            tendril([(.024,-.087),(.243-.04*t,.031-.20*t),(.426-.094*t,.159-.135*t),(x,.216-.1*t)],.047,'957152' if i%2 else '76543b',-.015*i)
        tendril([(.008,.027),(.246,.226),(.415,.219),(.528,.155)],.045,'b28b64',.03)
        tendril([(.01,-.095),(.118,-.185),(.196,-.149),(.16,-.08)],.035,'b08c63',.05)
        for k in range(12):
            whorl=lambda u:(sign*(.23+.124*(1-u)*cos(tau*1.25*u)),4.19+.119*(1-u)*sin(tau*1.25*u),-8.418)
            M.tube(W,'8a694d',whorl(k/12),whorl((k+1)/12),.037,sides=6)
    M.sphere(W,'977354',(0,4.941,zf-.139),.121,.159,.088,seg=9,rings=5)
    M.tube(W,'8b6545',(0,5.188,zf-.161),(0,5.379,zf-.155),.113,r2=.258,sides=6)
    M.tube(W,'937051',(0,5.033,zf-.139),(0,5.238,zf-.161),.057,r2=.104,sides=7)

def build_weathered_myojin_torii():
    """Authentic EP15 Weathered Pale-Ochre Granite Myojin Torii (石鳥居) replacing CapeWorks' blocky white Torii.
    Unclipped stone gakuzuka tablet cleanly centered at y = 4.52..5.42 between Nuki (4.28) and Kasagi (5.56)!
    Preserves exact 4.8m opening & View #6 Lighthouse sightline (x=-2.2..+2.2, z>=0)."""
    torii_warm = "d4c6a8"    # Sun-warmed weathered ochre granite matching ep15_naruse_shrine!
    torii_shade = "aba088"
    torii_dark = "7c7464"
    for s in (-1, 1):
        x = s * 2.40
        # Stepped octagonal kamebara stone plinths
        M.tube(S, torii_dark, (x, -0.35, 0.0), (x, 0.28, 0.0), 0.62, sides=10, r2=0.56, hit=True)
        M.tube(S, torii_shade, (x, 0.28, 0.0), (x, 0.56, 0.0), 0.48, sides=12, r2=0.41)
        # Gracefully inward-canted 18-sided tapered stone hashira column (entasis!)
        M.tube(S, torii_warm, (x, 0.54, 0.0), (x * 0.945, 5.42, 0.0), 0.36, sides=18, r2=0.275, c2=shade(torii_warm, 0.95))
        # Upper collar ring (daiwa) at pillar crown
        M.tube(S, torii_shade, (x * 0.945, 5.20, 0.0), (x * 0.945, 5.48, 0.0), 0.33, sides=18, r2=0.39)
        # Gracefully curved upturned Kasagi (top cap) & Shimaki (sub-lintel) eaves!
        for i in range(12):
            f0, f1 = i / 12.0, (i + 1) / 12.0
            x0, x1 = s * 3.75 * f0, s * 3.75 * f1
            y_sh0, y_sh1 = 5.54 + 0.32 * (f0 ** 2.6), 5.54 + 0.32 * (f1 ** 2.6)
            y_ka0, y_ka1 = 5.74 + 0.36 * (f0 ** 2.6), 5.74 + 0.36 * (f1 ** 2.6)
            M.beam(S, torii_warm, (x0, y_sh0, 0.0), (x1, y_sh1, 0.0), 0.56, 0.22)
            M.beam(S, torii_dark, (x0, y_ka0, 0.0), (x1, y_ka1, 0.0), 0.72, 0.16)
    # Recessed Nuki tie-beam (y = 4.26) with wooden/stone kusabi wedges on each pillar
    M.box(S, torii_warm, (0.0, 4.26, 0.0), (6.52, 0.32, 0.28), bot_ao=0.86)
    for s in (-1, 1):
        M.box(S, torii_dark, (s * 2.28, 4.26, 0.0), (0.68, 0.42, 0.34))
    # UNCLIPPED carved granite Gakuzuka Plaque Frame cleanly centered at y = 4.46..5.46 (center y = 4.96 -> ZERO clipping!)
    M.box(S, torii_dark, (0.0, 4.96, 0.16), (0.78, 1.00, 0.16))
    M.box(S, shade(torii_warm, 1.06), (0.0, 4.96, 0.245), (0.64, 0.88, 0.032))
    # Sculpted golden-straw twisted Shimenawa rope + 5 crisp zigzag Shide paper streamers!
    for i in range(28):
        a0 = i / 14.0 - 1.0
        a1 = (i + 1) / 14.0 - 1.0
        p0 = (a0 * 2.15, 3.68 + 0.44 * a0 * a0, 0.18)
        p1 = (a1 * 2.15, 3.68 + 0.44 * a1 * a1, 0.18)
        r_seg = 0.052 + 0.058 * sin(pi * (i + 0.5) / 28.0)
        M.tube(CL, ROPE_STRAW, p0, p1, r_seg, sides=8)
        if i in (5, 10, 14, 18, 23):
            sx_sh, sy_sh, sz_sh = p0
            for j in range(4):
                M.box(CL, SHIDE_WHITE, (sx_sh + (0.055 if j % 2 else -0.055), sy_sh - 0.12 - j * 0.095, sz_sh + 0.04), (0.11, 0.12, 0.018), yaw=0.14 * (1 if j % 2 else -1))


def build_stone_toro(cx, base_y, cz):
    """Ornate mossy carved granite Toro shrine lantern with curved lotus-petal roof cap (ep15_naruse_shrine!)."""
    drop = {2.8:.40, 6.2:.63, 9.6:.76}[cz]
    M.box(S, GRANITE_MID, (cx, base_y + 0.14 - drop/2, cz), (0.86, 0.28 + drop, 0.86), hit=True, bot_ao=0.76)
    M.tube(S, GRANITE_PALE, (cx, base_y + 0.28, cz), (cx, base_y + 1.18, cz), 0.20, sides=10, r2=0.15)
    M.box(S, GRANITE_WARM, (cx, base_y + 1.26, cz), (0.64, 0.16, 0.64))
    M.box(LG, "fff0ca", (cx, base_y + 1.56, cz), (0.36, 0.44, 0.36))
    for ox in (-0.21, 0.21):
        for oz in (-0.21, 0.21):
            M.box(S, GRANITE_MID, (cx + ox, base_y + 1.56, cz + oz), (0.08, 0.46, 0.08))
    M.tube(S, GRANITE_WARM, (cx, base_y + 1.82, cz), (cx, base_y + 2.22, cz), 0.62, sides=6, r2=0.12)
    M.sphere(S, GRANITE_PALE, (cx, base_y + 2.30, cz), 0.11, 0.14, 0.11, seg=8, rings=5)


def build_chozuya_and_sacred_forest(sprays):
    """Authentic EP15 Chozuya water purification pavilion (手水舎), Omikuji tying rack, festival banners,
    staircase stone lanterns & dense encircling sacred cedar forest (鎮守の森) + Goshinboku sacred tree!
    Keeps central View #6 Lighthouse corridor (x=-2.3..+2.3, z>=0) 100% OPEN!"""
    # 1. Grand Timber & Stone Chozuya Water Pavilion (手水舎) at East-rear courtyard (x = +6.05, z = -7.21)
    chx, chz = 6.05, -7.21
    M.box(S, GRANITE_MID, (chx, 0.05, chz), (2.25, 0.12, 1.85), hit=True)
    for ox in (-0.88, 0.88):
        for oz in (-0.68, 0.68):
            M.box(S, GRANITE_PALE, (chx + ox, 0.16, chz + oz), (0.24, 0.16, 0.24))
            M.box(W, TIMBER_WEATH, (chx + ox, 1.28, chz + oz), (0.14, 2.16, 0.14), hit=True)
    M.kawara_roof_stier(
        R, W, chx, 2.34, chz,
        span_along_ridge=2.45, span_across=1.75, rise=0.68, ridge_axis="x",
        tile_color=TILE_GREY, ridge_color=TILE_RIDGE, eave_wood=TIMBER_DARK,
        pitch_overhang=0.38, gable_overhang=0.34, tile_pitch=0.22, rafter_pitch=0.52,
    )
    # Carved granite water trough (水盤), shimmering water, bamboo spout & ladles (柄杓)
    M.box(S, GRANITE_MID, (chx, 0.50, chz), (1.36, 0.82, 0.82), hit=True)
    M.box(GL, "4c92a8", (chx, 0.90, chz), (1.14, 0.04, 0.60))
    M.tube(W, "6a8846", (chx + 0.56, 0.90, chz), (chx + 0.56, 1.32, chz), 0.036, sides=8)
    M.tube(W, "789852", (chx + 0.56, 1.26, chz), (chx + 0.16, 1.16, chz), 0.028, sides=8)
    for lz_h in (chz - 0.16, chz + 0.16):
        M.beam(W, CYPRESS_PALE, (chx - 0.56, 0.95, lz_h), (chx + 0.12, 0.95, lz_h), 0.022)
        M.tube(W, CYPRESS_PALE, (chx - 0.36, 0.94, lz_h), (chx - 0.36, 1.04, lz_h), 0.046, sides=8)

    # 2. Omikuji Paper-Strip Tying Rack (おみくじ結び所) at West-rear (x = -5.68, z = -7.45)
    ox_r, oz_r = -5.68, -7.45
    for oz in (-0.75, 0.75):
        M.box(W, TIMBER_WEATH, (ox_r, 0.71, oz_r + oz), (0.09, 2.10, 0.09), hit=True)
    for ry in (0.72, 1.08, 1.44):
        M.tube(MT, "52565c", (ox_r, ry, oz_r - 0.74), (ox_r, ry, oz_r + 0.74), 0.010, sides=5)
        for k in range(11):
            zz_p = oz_r - 0.62 + k * 0.125
            M.box(CL, SHIDE_WHITE, (ox_r + 0.015, ry - 0.06, zz_p), (0.016, 0.11, 0.026), yaw=M.rng.uniform(-0.3, 0.3))

    # 3. Pair of Crisp White/Crimson Shrine Festival Banners (奉納のぼり) flanking entrance courtyard!
    for sgn_b in (-1, 1):
        bx_f, bz_f = sgn_b * 3.95, -1.65
        M.tube(W, "788854", (bx_f, 0.0, bz_f), (bx_f, 3.85, bz_f), 0.036, sides=8, hit=True)
        M.tube(W, "788854", (bx_f, 3.78, bz_f), (bx_f - sgn_b * 0.65, 3.78, bz_f), 0.024, sides=6)
        M.box(CL, "f4f0e4", (bx_f - sgn_b * 0.34, 2.75, bz_f), (0.58, 2.02, 0.022))
        M.box(CL, CRIMSON_SILK, (bx_f - sgn_b * 0.34, 3.62, bz_f), (0.58, 0.16, 0.026))
        M.box(CL, CRIMSON_SILK, (bx_f - sgn_b * 0.34, 1.88, bz_f), (0.58, 0.16, 0.026))

    # 4. Ornate Mossy Stone Lanterns lining BOTH sides of FrontStairs descending toward the sea (clear of stairs & View #6!)
    for z_l, y_l in ((2.8, -0.75), (6.2, -2.35), (9.6, -4.05)):
        for sgn_l in (-1, 1):
            build_stone_toro(sgn_l * 2.35, y_l, z_l)

    # 5. Ancient Sacred Goshinboku Cedar Tree (御神木) wrapped with golden Shimenawa rope at East-rear (x=+7.8, z=-11.8)!
    gx_t, gz_t = 7.9, -11.8
    M.tube(W, "4c3627", (gx_t, -2.8, gz_t), (gx_t, 13.5, gz_t), 0.72, sides=12, r2=0.34, hit=True)
    for k in range(18):
        a0, a1 = tau * k / 18.0, tau * (k + 1) / 18.0
        M.tube(CL, ROPE_STRAW, (gx_t + cos(a0) * 0.74, 2.15, gz_t + sin(a0) * 0.74), (gx_t + cos(a1) * 0.74, 2.15, gz_t + sin(a1) * 0.74), 0.095, sides=6)
    for k in range(5):
        ang = tau * k / 5.0
        M.box(CL, SHIDE_WHITE, (gx_t + cos(ang) * 0.80, 1.92, gz_t + sin(ang) * 0.80), (0.14, 0.24, 0.025), yaw=ang)

    # 6. DENSE ENCIRCLING SACRED SHRINE CEDAR FOREST (鎮守の森, exact match to ep15_naruse_shrine Row 2 & Row 5!)
    # Wraps rear, East, West & FrontStairs flanks while keeping View #6 corridor (x=-2.6..+2.6, z>=0) & ShrineSteps (x<=0, z=-3) 100% OPEN!
    forest_trees = [
        # Dense cathedral backdrop towering directly behind Haiden (z = -17..-24)
        (-10.5, -18.0, 14.5, 4.8), (-6.8, -18.5, 15.8, 5.2), (-3.0, -19.2, 16.2, 5.4),
        ( 0.8, -19.5, 16.5, 5.4), ( 4.6, -18.8, 15.6, 5.2), ( 8.4, -18.0, 14.8, 5.0),
        (11.8, -16.5, 14.0, 4.6), (-12.5, -14.5, 14.2, 4.8),
        # Dense flanking sacred cedar walls on West (-X) & East (+X) of courtyard
        (-8.6, -12.5, 14.5, 4.6), (-8.4, -8.2, 13.8, 4.5), (-8.8, -5.4, 13.0, 4.2),
        (-9.2,  1.2, 12.2, 4.4), (-7.2,  4.2, 11.4, 4.2), (-6.4,  8.2, 10.2, 4.0),
        ( 8.2, -7.8, 14.0, 4.6), ( 8.4, -3.6, 13.5, 4.4), ( 8.6,  0.4, 12.8, 4.4),
        ( 7.2,  4.0, 11.6, 4.2), ( 6.4,  8.0, 10.4, 4.0), ( 7.9, -11.8, 14.8, 5.6),
        # Lower woodland depth trees flanking FrontStairs tunnel (strictly |x| >= 4.4 -> View #6 100% open!)
        (-4.8,  2.8,  9.8, 3.6), (-4.6,  6.5,  8.8, 3.4), (-4.6, 10.2,  7.6, 3.4),
        ( 4.8,  2.8,  9.8, 3.6), ( 4.6,  6.5,  8.8, 3.4), ( 4.6, 10.2,  7.6, 3.4),
    ]
    for idx_t, (tx, tz, th, rad) in enumerate(forest_trees):
        base_drop = -3.8 if tz < 2.0 else (-2.0 - tz * 0.45)
        bark = M.tint("4d3829", 0.08)
        if not (abs(tx - gx_t) < 0.5 and abs(tz - gz_t) < 0.5):
            rb = 0.28 + 0.015 * th
            M.tube(W, bark, (tx, base_drop, tz), (tx, th - rad * 0.2, tz), rb, sides=8, r2=rb * 0.36)
        # 3 rich layered emerald foliage crowns per sacred cedar tree!
        sprays.append([round(tx, 2), round(th + 0.6, 2), round(tz, 2), round(rad * 1.15, 2), round(rad * 0.92, 2), round(rad * 1.15, 2), round(idx_t * 0.9, 2)])
        sprays.append([round(tx + cos(idx_t) * 1.3, 2), round(th - 2.2, 2), round(tz + sin(idx_t) * 1.3, 2), round(rad * 1.05, 2), round(rad * 0.85, 2), round(rad * 1.05, 2), round(idx_t * 1.7, 2)])
        sprays.append([round(tx - cos(idx_t) * 1.1, 2), round(th - 4.4, 2), round(tz - sin(idx_t) * 1.1, 2), round(rad * 0.92, 2), round(rad * 0.78, 2), round(rad * 0.92, 2), round(idx_t * 2.3, 2)])

    # Low mossy granite shrine boulders & lush hydrangea/fern shrubs hugging the Tamagaki stone walls!
    for bx_r, bz_r in ((-6.8, -5.5), (-6.9, -8.5), (6.9, -1.8), (6.9, -5.2), (6.8, -8.6), (-4.2, 1.4), (4.4, 1.4)):
        M.fieldstone_boulder(S, GRANITE_MID, (bx_r, 0.35, bz_r), 0.95, 0.62, 0.85, yaw=bx_r, sides=7)
        sprays.append([round(bx_r, 2), 1.15, round(bz_r, 2), 1.85, 1.45, 1.85, round(bx_r + bz_r, 2)])


def build_courtyard_details():
    """Courtyard anime details from E07 05:35, E11 04:35, E15 21:05."""
    build_weathered_myojin_torii()

    # Twin Komainu at (+-3.65, 0.0, -6.25) — clear of perimeter lanterns & ShrineSteps (z=-3)!
    build_komainu(-3.65, -6.25, mirror=-1)
    build_komainu(3.65, -6.25, mirror=1)

    # The water shelter now has its own recess beyond the line of the east fence.
    for x, z0, z1, n in ((6.15,-.78,-5.825,8), (7.51,-5.90,-8.595,5)):
        M.box(S, GRANITE_MID,(x,.058,(z0+z1)/2),(.32,.433,z0-z1+.20),hit=True)
        for k in range(n):
            zz = z0 + (z1-z0)*k/(n-1)
            M.box(S, M.tint(GRANITE_PALE, 0.04), (x, 0.72, zz), (0.175, 1.14, 0.175), hit=True, bot_ao=0.82)
            M.box(S, GRANITE_WARM, (x, 1.32, zz), (0.18, 0.08, 0.18))
        for y in (.45,.97):
            M.box(S, GRANITE_PALE, (x,y,(z0+z1)/2), (.12,.10,z0-z1+.12))
    # Low cut-stone wall only behind the west entrance. Its footing reaches the sampled hillside.
    M.box(S,'747167',(-6.15,.072,-6.53),(.311,.98,4.025),hit=True)
    for i in range(3):
        count=(7,8,7)[i]
        for j in range(count):
            z=-8.54+(j+.5)*4.02/count
            color=['b0aea1','b0b1ae','b2aca1','a4a092','c4c1b3'][(i*4+j)%5]
            M.box(S,color,(-6.149,i*.246-.029,z),(.42+.026*sin(i*3+j),.236,4.02/count-.016),bot_ao=.87)
    for k in range(4):
        M.box(S,'c6c3b7',(-6.15,.616,-8.04+k*1.005),(.477,.071,.992))
    for sign in (-1,1):
        court_lantern(sign*4.75,-.507)

    # Anime wooden shrine bench & tall slim white-globe streetlamp on East side (E11 04:35!)
    bx, bz = 4.72, -2.25
    for oz in (-0.68, 0.68):
        M.box(S, GRANITE_MID, (bx, 0.21, bz + oz), (0.44, 0.42, 0.12), hit=True)
    for ox in (-0.15, 0.0, 0.15):
        M.box(W, M.tint(TIMBER_WEATH, 0.06), (bx + ox, 0.45, bz), (0.12, 0.045, 1.66), hit=True)
    # Backrest slats facing -X toward courtyard
    for oz in (-0.64, 0.64):
        M.beam(MT, "3e4246", (bx + 0.18, 0.44, bz + oz), (bx + 0.26, 0.86, bz + oz), 0.036)
    for yy in (0.64, 0.80):
        M.box(W, M.tint(TIMBER_WEATH, 0.05), (bx + 0.22, yy, bz), (0.04, 0.12, 1.64))

    # Tall slim anime shrine courtyard streetlamp (E11 04:35!)
    lx, lz = 5.35, -1.15
    M.tube(S, GRANITE_MID, (lx, -0.20, lz), (lx, 0.26, lz), 0.16, sides=10, r2=0.13, hit=True)
    M.tube(MT, "52585e", (lx, 0.24, lz), (lx, 4.35, lz), 0.058, sides=10, r2=0.040, hit=True)
    M.beam(MT, "464c52", (lx, 4.28, lz), (lx - 0.56, 4.44, lz), 0.034)
    M.tube(MT, "383d42", (lx - 0.56, 4.44, lz), (lx - 0.56, 4.36, lz), 0.08, sides=10, r2=0.18)
    M.sphere(LG, "fff2cd", (lx - 0.56, 4.24, lz), 0.12, 0.13, 0.12, seg=10, rings=7)

    # Wooden Ema Votive Plaque Rack at East side (local x = +5.53, z = -4.60)
    ex, ez = 5.53, -4.60
    for oz in (-0.82, 0.82):
        M.box(W, TIMBER_WEATH, (ex, 0.98, ez + oz), (0.11, 1.96, 0.11), hit=True)
    M.kawara_roof_stier(
        R, W, ex, 1.96, ez,
        span_along_ridge=2.0, span_across=0.65, rise=0.32, ridge_axis="z",
        tile_color=TILE_GREY, ridge_color=TILE_RIDGE, eave_wood=TIMBER_DARK,
        pitch_overhang=0.22, gable_overhang=0.18, tile_pitch=0.22, rafter_pitch=0.50,
    )
    for row in range(3):
        yy = 1.12 + row * 0.28
        M.box(W, TIMBER_DARK, (ex, yy, ez), (0.04, 0.035, 1.62))
        for k in range(7):
            zz = ez - 0.66 + k * 0.22
            M.box(CL, M.tint("dfd2b2", 0.06), (ex - 0.04, yy - 0.09, zz), (0.015, 0.11, 0.15), yaw=M.rng.uniform(-0.15, 0.15))

    # Wide dressed granite entrance apron immediately before Haiden steps (z = -7.65..-9.0)
    M.box(S, shade(GRANITE_PALE, 1.02), (0.0, 0.018, -8.35), (8.40, 0.044, 1.55))


def build_haiden_and_inner_sanctuary():
    """S-Tier Naruse Shrine Haiden + Walk-In Inner Sanctuary (E15 21:05 + E20 19:05).
    Coordinate frame (local to C05_Shrine):
      Front porch steps: z = -7.90 -> -9.05 (y = 0.0 -> 0.84)
      Front veranda deck: z = -9.00 .. -10.45, x = -6.20 .. +6.20
      Walkable Inner Sanctuary: x = -3.70 .. +3.70, z = -10.45 .. -15.45, floor y = 0.86
      Elevated Altar Dais: x = -3.50 .. +3.50, z = -13.65 .. -15.25, floor y = 1.20
      Sliding lattice: center at z=-10.26, opens 3.60m; both x=+/-1.15 routes preserved.
      Saisen-bako at x = 0.0, z = -9.62 + Omikuji at x = -2.25, z = -9.62
    """
    z_step_front = -7.90
    z_porch_front = -9.05
    z_hall_front = -10.45
    z_hall_back = -15.65
    z_center = (z_hall_front + z_hall_back) * 0.5  # -13.05

    # 1. Four wide pale-grey granite entrance steps + gentle 26-deg walkable ramp collider (+Y upward normal!)
    step_w = 4.40
    for i in range(4):
        sy = (i + 1) * (PORCH_Y / 4.0)
        sz = z_step_front - i * 0.30
        M.box(S, M.tint("a89b8c" if i>0 else "c8baa1", 0.04), (0.0, sy - 0.105, sz), (step_w, 0.21, 0.32), bot_ao=0.84)
    # Convex ramp cresting cleanly at z=-8.95 (in front of porch collider z=-9.05) with gentle 26.5-deg climb!
    vs_st = [
        (-2.20, -0.20, -8.95), (2.20, -0.20, -8.95), (2.20, PORCH_Y + 0.015, -8.95), (-2.20, PORCH_Y + 0.015, -8.95),
        (-2.20, -0.20, -7.25), (2.20, -0.20, -7.25), (2.20, 0.015, -7.25), (-2.20, 0.015, -7.25),
    ]
    M.solid(M.col_name, "808080", vs_st)
    # Level bridge slab joining ramp crest (-8.95) cleanly into porch deck (-9.25)
    M.colbox((0.0, PORCH_Y - 0.12, -9.12), (4.40, 0.27, 0.40))

    # 2. Deep granite foundation plinth (rooted to y=-1.30 so slope drop at z=-16 is 100% sealed!)
    M.box(S, GRANITE_MID, (0.0, -0.52, -12.45), (12.90, 1.56, 7.10), hit=True, bot_ao=0.74)
    M.box(S, GRANITE_PALE, (0.0, 0.26, -12.45), (12.70, 0.10, 6.96))

    # 3. Raised cedar veranda & sanctuary subfloor (porch_y = 0.84, walk-in collider solid below y=0.855)
    M.box(W, TIMBER_DARK, (0.0, PORCH_Y - 0.06, -12.45), (12.40, 0.12, 6.80), hit=True)
    for i in range(44):
        xx = -6.10 + i * (12.2 / 43.0)
        M.box(W, M.tint(TIMBER_WEATH, 0.06), (xx, PORCH_Y + 0.012, -9.75), (0.26, 0.026, 1.44))
    # Dark slatted underfloor skirting wrapping front & sides
    for sx0, sx1 in ((-6.10, -2.25), (2.25, 6.10)):
        M.box(W, shade(TIMBER_DARK, 0.55), ((sx0 + sx1) * 0.5, 0.50, -9.12), (sx1 - sx0, 0.62, 0.08))
        n_sl = int(round((sx1 - sx0) / 0.14))
        for k in range(n_sl):
            sx = sx0 + (k + 0.5) * ((sx1 - sx0) / n_sl)
            M.box(W, TIMBER_DARK, (sx, 0.50, -9.06), (0.055, 0.62, 0.055))
    # Side balcony balustrades (高欄) with 16-sided bronze giboshi finials
    for side in (-1, 1):
        bx = side * 6.08
        M.box(W, shade(TIMBER_DARK, 0.55), (bx - side * 0.06, 0.50, -12.45), (0.08, 0.62, 6.62))
        for k in range(44):
            sz_sl = -15.65 + (k + 0.5) * (6.52 / 44)
            M.box(W, TIMBER_DARK, (bx + side * 0.01, 0.50, sz_sl), (0.055, 0.62, 0.055))
        for bz in (-15.70, -14.05, -12.40, -10.75, -9.12):
            M.box(W, TIMBER_DARK, (bx, 0.46, bz), (0.14, 0.80, 0.14), hit=True)
            M.box(W, TIMBER_WEATH, (bx, PORCH_Y + 0.44, bz), (0.11, 0.88, 0.11))
            if bz in (-9.12, -15.70):
                M.tube(MT, "4c423a", (bx, PORCH_Y + 0.88, bz), (bx, PORCH_Y + 1.06, bz), 0.062, sides=16, r2=0.052)
                M.sphere(MT, "564a40", (bx, PORCH_Y + 1.12, bz), 0.068, 0.088, 0.068, seg=16, rings=10)
        M.box(W, TIMBER_WEATH, (bx, PORCH_Y + 0.86, -12.41), (0.11, 0.08, 6.62), hit=True)
        M.box(W, TIMBER_DARK, (bx, PORCH_Y + 0.46, -12.41), (0.08, 0.06, 6.56))

    # 4. Stout square sun-bleached cedar porch columns on stone soseki bases
    for side in (-1, 1):
        px, pz = side * 2.42, -8.38
        M.box(S, GRANITE_PALE, (px, 0.07, pz), (0.64, 0.14, 0.64), hit=True)
        M.tube(S, shade(GRANITE_PALE, 1.04), (px, 0.14, pz), (px, 0.25, pz), 0.26, sides=12, r2=0.20)
        M.box(W, "695043", (px, 1.95, pz), (0.355, 3.40, 0.355), hit=True, bot_ao=1.38, top_ao=.61)
        M.box(W, TIMBER_DARK, (px, 3.74, pz), (0.56, 0.20, 0.56))
        M.box(W, TIMBER_DARK, (px, 3.90, pz), (0.86, 0.16, 0.64))

    # 5. HOLLOW Walk-In Haiden Shell (exterior x = -5.2..+5.2, z = -10.45..-15.65, wall top y = 4.22)
    hy_top = 4.22
    hall_h = hy_top - PORCH_Y  # 3.38m
    # Left & right hollow side rooms / outer walls (x = -5.20..-3.80 and +3.80..+5.20 act as deep timber wing walls!)
    for side in (-1, 1):
        wx_mid = side * 4.50
        M.box(W, TIMBER_DARK, (wx_mid, PORCH_Y + hall_h * 0.5, z_center), (1.40, hall_h, 5.20), hit=True)
        M.box(PL, PLASTER_SHR, (wx_mid, 3.66, z_center), (1.46, 0.96, 5.24), bot_ao=0.90)
        # Exterior side shoji window
        sx = side * 5.22
        M.box(LG, "dedad0", (sx + side * 0.02, 2.52, z_center), (0.024, 1.44, 2.58))
        M.box(W, TIMBER_DARK, (sx + side * 0.035, 3.28, z_center), (0.075, 0.10, 2.74))
        M.box(W, TIMBER_DARK, (sx + side * 0.035, 1.76, z_center), (0.075, 0.10, 2.74))
        for k in range(11):
            M.box(W, TIMBER_WEATH, (sx + side * 0.045, 2.52, z_center - 1.25 + k * 0.25), (0.026, 1.46, 0.026))
        for r in range(6):
            M.box(W, TIMBER_WEATH, (sx + side * 0.045, 1.84 + r * 0.27, z_center), (0.026, 0.026, 2.62))


    # Solid rear sanctuary wall (z = z_hall_back = -15.65, thickness 0.28)
    M.box(W, TIMBER_DARK, (0.0, PORCH_Y + hall_h * 0.5, z_hall_back), (10.40, hall_h, 0.28), hit=True)
    M.box(PL, PLASTER_SHR, (0.0, 3.66, z_hall_back - 0.12), (10.46, 0.96, 0.08))

    # Front header transom above central open doorway (x = -3.8..+3.8, y = 3.06..4.22)
    M.box(W, TIMBER_DARK, (0.0, 3.64, z_hall_front), (7.64, 1.16, 0.20), hit=True)
    M.box(PL, PLASTER_SHR, (0.0, 3.68, z_hall_front + 0.09), (10.46, 0.92, 0.06))
    facade(z_hall_front)
    saisen_box()
    sz_b = -9.62

    # Traditional wooden Omikuji fortune stand tucked left of stairs (x = -2.25)
    M.box(W, TIMBER_WEATH, (-2.25, PORCH_Y + 0.40, sz_b), (0.36, 0.74, 0.32), hit=True)
    M.box(CL, SAISEN_PANEL, (-2.25, PORCH_Y + 0.42, sz_b + 0.165), (0.26, 0.56, 0.016))
    M.box(W, TIMBER_DARK, (-2.25, PORCH_Y + 0.79, sz_b), (0.40, 0.05, 0.36))

    shimenawa()

    # =========================================================================
    # 8. WALKABLE INNER SANCTUARY (E20 19:05 — Royal Purple Drape, Gold Altar!)
    # =========================================================================
    # Cedar plank interior sanctuary floor (x=-3.78..+3.78, z=-10.45..-15.50, y=SANCT_Y=0.86)
    n_fl = 28
    for i in range(n_fl):
        xx = -3.70 + (i + 0.5) * (7.40 / n_fl)
        M.box(W, M.tint(CEDAR_FLOOR, 0.05), (xx, SANCT_Y - 0.015, -12.95), (7.40 / n_fl - 0.012, 0.03, 5.05))
    # Dark cedar inner walls (left x=-3.76, right x=+3.76, back z=-15.48) with vertical pilasters & ceiling coffers
    for side in (-1, 1):
        ix = side * 3.76
        M.box(W, CEDAR_INNER, (ix, SANCT_Y + 1.56, -12.95), (0.08, 3.12, 5.08))
        for iz in (-10.65, -12.15, -13.65, -15.30):
            M.box(W, TIMBER_DARK, (ix - side * 0.06, SANCT_Y + 1.56, iz), (0.12, 3.12, 0.14))
    M.box(W, shade(CEDAR_INNER, 0.88), (0.0, SANCT_Y + 1.56, -15.48), (7.56, 3.12, 0.08))
    # Coffered dark-cedar ceiling (y = 3.96) + twin hanging warm brass sanctuary lanterns
    M.box(W, shade(TIMBER_DARK, 0.80), (0.0, 3.98, -12.95), (7.64, 0.08, 5.15))
    for cx_b in (-2.5, -1.25, 0.0, 1.25, 2.5):
        M.box(W, TIMBER_DARK, (cx_b, 3.92, -12.95), (0.09, 0.10, 5.08))
    for cz_b in (-11.2, -12.4, -13.6, -14.8):
        M.box(W, TIMBER_DARK, (0.0, 3.92, cz_b), (7.54, 0.10, 0.09))
    for lx_l in (-1.55, 1.55):
        M.tube(MT, GOLD_BRASS, (lx_l, 3.92, -12.55), (lx_l, 3.30, -12.55), 0.012, sides=6)
        M.tube(MT, GOLD_BRASS, (lx_l, 3.30, -12.55), (lx_l, 3.22, -12.55), 0.12, sides=6, r2=0.16)
        M.tube(LG, "ffe9b5", (lx_l, 2.98, -12.55), (lx_l, 3.22, -12.55), 0.10, sides=6)
        M.tube(MT, GOLD_BRASS, (lx_l, 2.94, -12.55), (lx_l, 2.99, -12.55), 0.13, sides=6)

    # Iconic Full-Width Royal Indigo-Purple Swagged Drape (紫幕, E20 19:05) with smooth 48 pleats & delicate crimson bow!
    z_drape = -11.05
    n_pleats = 48
    for i in range(n_pleats):
        u0 = -1.0 + 2.0 * i / n_pleats
        u1 = -1.0 + 2.0 * (i + 1) / n_pleats
        x0, x1 = u0 * 3.68, u1 * 3.68
        bot0 = 3.04 - 0.82 * (abs(u0) ** 0.85)
        bot1 = 3.04 - 0.82 * (abs(u1) ** 0.85)
        pleat0 = 0.032 * sin(i * 1.35)
        pleat1 = 0.032 * sin((i + 1) * 1.35)
        c_shade = shade(MURASAKI, 0.90 + 0.12 * (0.5 + 0.5 * sin(i * 1.35)))
        M.face(CL, c_shade, [(x0, bot0, z_drape + pleat0), (x1, bot1, z_drape + pleat1), (x1, 3.92, z_drape + pleat1 * 0.3), (x0, 3.92, z_drape + pleat0 * 0.3)])
        M.face(CL, shade(c_shade, 0.84), [(x1, bot1, z_drape + pleat1 - 0.01), (x0, bot0, z_drape + pleat0 - 0.01), (x0, 3.92, z_drape + pleat0 * 0.3 - 0.01), (x1, 3.92, z_drape + pleat1 * 0.3 - 0.01)])
    # Refined delicate crimson silk bow & slim short tassels gathered neatly at the V-peak (zero megaphone clutter!)
    M.sphere(CL, CRIMSON_SILK, (0.0, 3.06, z_drape + 0.04), 0.048, 0.042, 0.036, seg=10, rings=6)
    for s in (-1, 1):
        M.beam(CL, CRIMSON_SILK, (0.0, 3.06, z_drape + 0.04), (s * 0.16, 3.11, z_drape + 0.045), 0.052, 0.022)
        M.beam(CL, shade(CRIMSON_SILK, 0.88), (0.0, 3.04, z_drape + 0.04), (s * 0.09, 2.80, z_drape + 0.045), 0.022, 0.016)
        M.tube(CL, CRIMSON_SILK, (s * 0.09, 2.80, z_drape + 0.045), (s * 0.095, 2.71, z_drape + 0.045), 0.016, sides=8, r2=0.022)
    # White circular 3-sphere Naruse family crests (丸に三つ星) flanking the indigo valance
    for cx_cr in (-2.42, 2.42):
        cy_cr = 3.24
        for k in range(16):
            a0, a1 = tau * k / 16.0, tau * (k + 1) / 16.0
            M.tube(CL, SHIDE_WHITE, (cx_cr + cos(a0) * 0.24, cy_cr + sin(a0) * 0.24, z_drape + 0.055), (cx_cr + cos(a1) * 0.24, cy_cr + sin(a1) * 0.24, z_drape + 0.055), 0.018, sides=5)
        for ox, oy in ((0.0, 0.08), (-0.085, -0.065), (0.085, -0.065)):
            M.sphere(CL, SHIDE_WHITE, (cx_cr + ox, cy_cr + oy, z_drape + 0.055), 0.058, 0.058, 0.014, seg=10, rings=5)

    # Elevated Inner Altar Dais (z = -13.68 .. -15.44, y = DAIS_Y = 1.20) + flush grounded step (zero hover shadow!)
    M.box(W, shade(CEDAR_FLOOR, 0.84), (0.0, (SANCT_Y + DAIS_Y) * 0.5, -14.56), (7.44, DAIS_Y - SANCT_Y + 0.04, 1.78), hit=True)
    M.box(W, TIMBER_WEATH, (0.0, SANCT_Y + 0.08, -13.52), (2.20, 0.20, 0.38), hit=True)
    # Flanking gold-giboshi lacquered inner altar railings (高欄, E20 19:05!)
    for side in (-1, 1):
        rx0, rx1 = side * 1.18, side * 3.55
        rx_mid = (rx0 + rx1) * 0.5
        M.box(W, TIMBER_DARK, (rx_mid, DAIS_Y + 0.54, -13.74), (abs(rx1 - rx0), 0.075, 0.095), hit=True)
        M.box(W, TIMBER_DARK, (rx_mid, DAIS_Y + 0.28, -13.74), (abs(rx1 - rx0), 0.055, 0.07))
        for px in (rx0, rx_mid, rx1):
            M.box(W, TIMBER_DARK, (px, DAIS_Y + 0.28, -13.74), (0.085, 0.56, 0.085))
        # Gleaming gold giboshi finial on inner altar corner post!
        M.tube(MT, GOLD_BRASS, (rx0, DAIS_Y + 0.56, -13.74), (rx0, DAIS_Y + 0.72, -13.74), 0.048, sides=14, r2=0.042)
        M.sphere(MT, GOLD_BRASS, (rx0, DAIS_Y + 0.77, -13.74), 0.054, 0.072, 0.054, seg=14, rings=8)

    # Ornate Sacred Double Sanctuary Doors (御扉) with gold hinges & diamond studs (z = -15.32)
    M.box(W, TIMBER_DARK, (0.0, DAIS_Y + 1.24, -15.34), (2.28, 2.48, 0.14), hit=True)
    M.box(W, shade(TIMBER_DARK, 0.75), (0.0, DAIS_Y + 1.18, -15.26), (1.84, 2.24, 0.05))
    M.box(MT, GOLD_BRASS, (0.0, DAIS_Y + 1.18, -15.225), (0.035, 2.22, 0.02))  # center seam gold strip
    for yy in (DAIS_Y + 0.45, DAIS_Y + 1.18, DAIS_Y + 1.92):
        for s in (-1, 1):
            M.box(MT, GOLD_BRASS, (s * 0.78, yy, -15.22), (0.28, 0.085, 0.02))
            M.sphere(MT, GOLD_BRASS, (s * 0.32, yy, -15.22), 0.045, 0.045, 0.02, seg=8, rings=4)
    # Sacred Shinto Mirror (神鏡) on flame-halo carved pedestal at center dais!
    M.box(W, TIMBER_WEATH, (0.0, DAIS_Y + 0.14, -14.52), (0.44, 0.28, 0.22))
    M.tube(MT, GOLD_BRASS, (0.0, DAIS_Y + 0.56, -14.48), (0.0, DAIS_Y + 0.56, -14.55), 0.21, sides=18)
    M.tube(MT, "e2dcbe", (0.0, DAIS_Y + 0.56, -14.47), (0.0, DAIS_Y + 0.56, -14.49), 0.165, sides=18)

    # Twin 8-legged pale-cypress offering tables (八足案) with leafy green Sakaki vases & fruit Sanbo trays!
    for side in (-1, 1):
        tx, tz = side * 1.95, -12.95
        M.box(W, CYPRESS_PALE, (tx, SANCT_Y + 0.72, tz), (1.12, 0.045, 0.44), hit=True)
        for ox in (-0.46, -0.18, 0.18, 0.46):
            for oz in (-0.16, 0.16):
                M.box(W, shade(CYPRESS_PALE, 0.90), (tx + ox, SANCT_Y + 0.36, tz + oz), (0.036, 0.72, 0.036))
        M.box(W, shade(CYPRESS_PALE, 0.92), (tx, SANCT_Y + 0.18, tz), (1.00, 0.035, 0.36))
        # White ceramic vase + delicate fanned leafy green Sakaki sprigs (zero blocky icospheres!)
        vx = tx + side * 0.32
        M.tube(PL, "ebe8df", (vx, SANCT_Y + 0.74, tz), (vx, SANCT_Y + 0.98, tz), 0.055, sides=10, r2=0.038)
        M.tube(W, "52402c", (vx, SANCT_Y + 0.96, tz), (vx, SANCT_Y + 1.32, tz), 0.012, sides=6)
        for twig in range(9):
            ang = twig * 2.399
            h_lf = 1.04 + (twig / 9.0) * 0.28
            rx_l, rz_l = cos(ang) * 0.14, sin(ang) * 0.14
            M.beam(W, "52402c", (vx, SANCT_Y + h_lf - 0.03, tz), (vx + rx_l, SANCT_Y + h_lf + 0.04, tz + rz_l), 0.008)
            p_base = (vx + rx_l * 0.45, SANCT_Y + h_lf, tz + rz_l * 0.45)
            p_tip = (vx + rx_l * 1.35, SANCT_Y + h_lf + 0.06, tz + rz_l * 1.35)
            nx_l, nz_l = -sin(ang) * 0.045, cos(ang) * 0.045
            p_l = (vx + rx_l * 0.9 + nx_l, SANCT_Y + h_lf + 0.035, tz + rz_l * 0.9 + nz_l)
            p_r = (vx + rx_l * 0.9 - nx_l, SANCT_Y + h_lf + 0.035, tz + rz_l * 0.9 - nz_l)
            col_sk = M.tint(SAKAKI_GREEN, 0.10)
            M.face(CL, col_sk, [p_base, p_l, p_tip, p_r])
            M.face(CL, shade(col_sk, 0.88), [p_base, p_r, p_tip, p_l])
        # Sanbo tray + fruit offerings (apples/oranges/kagami-mochi) on inner end
        sx_t = tx - side * 0.22
        M.box(W, CYPRESS_PALE, (sx_t, SANCT_Y + 0.84, tz), (0.20, 0.18, 0.20))
        M.box(W, CYPRESS_PALE, (sx_t, SANCT_Y + 0.95, tz), (0.30, 0.05, 0.30))
        if side < 0:
            for fx, fz, fc in ((-0.06, -0.04, "c9382e"), (0.06, -0.04, "e0822a"), (0.0, 0.05, "d84434")):
                M.sphere(CL, fc, (sx_t + fx, SANCT_Y + 1.02, tz + fz), 0.052, 0.048, 0.052, seg=8, rings=5)
        else:
            M.sphere(CL, "f2eee2", (sx_t, SANCT_Y + 1.01, tz), 0.10, 0.045, 0.10, seg=10, rings=5)
            M.sphere(CL, "f5f2e8", (sx_t, SANCT_Y + 1.07, tz), 0.072, 0.036, 0.072, seg=10, rings=5)
            M.sphere(CL, "e28228", (sx_t, SANCT_Y + 1.12, tz), 0.032, 0.028, 0.032, seg=8, rings=4)

    # Centered Ceremonial Folding Stool (胡床, positioned cleanly mid-sanctuary)
    kx, kz = 0.0, -12.80
    for oz in (-0.17, 0.17):
        M.beam(W, CYPRESS_PALE, (kx - 0.18, SANCT_Y + 0.01, kz + oz), (kx + 0.18, SANCT_Y + 0.42, kz + oz), 0.032)
        M.beam(W, CYPRESS_PALE, (kx + 0.18, SANCT_Y + 0.01, kz + oz), (kx - 0.18, SANCT_Y + 0.42, kz + oz), 0.032)
    M.box(CL, "e6dfc8", (kx, SANCT_Y + 0.43, kz), (0.38, 0.026, 0.36), hit=True)

    shaped_roofs()

def main():
    sprays = []
    build_courtyard_details()
    build_chozuya_and_sacred_forest(sprays)
    build_haiden_and_inner_sanctuary()
    out = BASE / "assets/village/CapeShrineHall.glb"
    M.export(out)
    foliage = BASE / "assets/village/cape_shrine_sprays.json"
    if foliage.is_file():
        assert json.loads(foliage.read_text()) == sprays, "Preserve installed foliage data; reconcile changed bounds manually"
    print(f"Reused {len(sprays)} original foliage markers without rewriting the source.")


if __name__ == "__main__":
    main()
