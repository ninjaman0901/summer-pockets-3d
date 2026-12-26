"""Loose furniture, records, metalwork, linens and timber storage. The actual
three-item table is still AtticDesk.glb, positioned in scripts/attic_table.gd.
Coordinates in this module are local to the attic, above its wooden floor.
"""
from build_school_rebuild import (AW,AB,AS,AK,AC,FLOOR as F,block,box,tub,beam,face,shade,rgb,R,turn,pi,cos,sin,sqrt)
from math import atan2
def obj(g,c,x,y,z,w,h,d,hit=False):
    box(g,c,(x,F+y+h*.5,z),(w,h,d),hit=hit)
def iron(c,a,b,r=.012,n=7,r2=None,g=AS):
    x,y,z=a;i,j,k=b
    tub(g,c,(x,F+y,z),(i,F+j,k),r,n,r2)
def plank(c,a,b,w=.067,d=.043,g=AK):
    x,y,z=a;i,j,k=b
    beam(g,c,(x,F+y,z),(i,F+j,k),w,d)
def chest(x,y,z,w,h,d,c='8b6145',hit=True):
    # One inset carcass and ONE wearing surface. The previous visible core
    # extended through the lid. Never use a render offset to hide the overlap.
    obj(None,'47352b',x,y,z,w-.046,h,d-.046,hit)
    obj(AK,'47352b',x,y+.005,z,w-.046,h-.030,d-.046)
    n=max(5,round(w/.131))
    for j in range(n):
        a=x-w/2+(j+.5)*w/n
        tone=rgb(c,.143)
        for s in (-1,1):
            obj(AK,tone,a,y+.019,z+s*(d/2-.013),w/n-.003,h-.047,.02)
        obj(AK,rgb(c,.213),a,y+h-.025,z,w/n-.003,.025,d-.011)
    for s in (-1,1):
        for j in range(6):
            zz=z-d/2+(j+.5)*d/6
            obj(AK,rgb(c,.118),x+s*(w/2-.011),y+.012,zz,.018,h-.041,d/6-.003)
        for j in (-1,1):
            obj(AK,shade(c,1.151),x+s*(w/2-.041),y,z+j*(d/2-.021),.082,h-.024,.054)
        for h0 in (y+.009,y+h-.106):
            obj(AK,shade(c,1.253),x+s*(w/2+.011),h0,z,.033,.081,d)
            obj(AK,shade(c,1.238),x,h0,z+s*(d/2+.009),w-.089,.082,.033)
        plank(shade(c,1.137),(x+s*(w/2+.011),y+.098,z-d/2+.062),(x+s*(w/2+.011),y+h-.111,z+d/2-.062),.082,.027)
        for h0 in (y+.052,y+h-.064):
            for j in (-1,1):
                iron('514539',(x+s*(w/2-.063),h0,z+j*(d/2+.007)),(x+s*(w/2-.063),h0,z+j*(d/2+.03)),.011)
        plank(shade(c,1.124),(x-w/2+.082,y+h-.117,z+s*(d/2+.01)),(x+w/2-.079,y+.084,z+s*(d/2+.01)),.092,.03)
def boxfile(x,y,z,w,h,d,c=None):
    c=c or R.choice(('83705a','887663','ad9372','897c67','b6a489','66574f','6c5a4b'))
    obj(AK,c,x,y,z,w,h,d)
    obj(AK,shade(c,1.201),x,y+h*.882,z,w+.013,h*.131,d+.014)
    obj(AK,shade(c,.537),x,y+h*.861,z,w+.005,.009,d+.009)
    q=R.random()
    if q<.32:obj(AK,shade(c,.684),x-.046,y,z,w*.149,h+.011,d+.019)
    if q>.22:
        obj(AC,'cec3a2',x,y+h*.38,z+d/2+.004,w*.361,h*.263,.008)
        for i in range(2):
            obj(AS,'6c6257',x,y+h*(.44+.087*i),z+d/2+.011,w*(.23 if i else .159),.006,.003)
    if q>.751:
        obj(AK,'372d2b',x+w*.25,y+h*.58,z+d/2+.004,.06,.022,.012)
def shelf(x,z,w,h,d,divs,wood='735643'):
    # Open-sided rack with pinned cross-members and independently stocked levels.
    obj(None,'000000',x,.008,z,w-.013,h-.05,d-.009,True)
    for s in (-1,1):
        for side in (-1,1):
            a=x+s*(w/2-.026)
            obj(AB,wood,a,0,z+side*(d/2-.024),.058,h+.086,.056)
            for level in divs:
                iron('433834',(a,level-.016,z+side*d/2),(a,level-.016,z+side*(d/2+.008)),.009)
    for level in divs:
        obj(AK,rgb(wood,.114),x,level-.042,z,w,.042,d-.042)
        obj(AK,shade(wood,1.368),x,level-.041,z+d/2-.029,w,.037,.025)
        for s in (-1,1):obj(AB,shade(wood,.777),x+s*(w/2-.021),level-.088,z,.036,.049,d-.092)
    for a in (-1,1):
        plank(shade(wood,.691),(x+a*(w/2-.059),.143,z-d/2+.019),(x-a*(w/2-.059),h-.068,z-d/2+.019),.043,.024)
def pitcher(x,y,z,r=.139,col='8b6550',scale=1.):
    profile=[(0,.57),(.018,.61),(.037,.61),(.129,1.),(.213,.881),(.266,.596),(.296,.624),(.306,.684),(.316,.648)]
    for i,((a,u),(b,v)) in enumerate(zip(profile,profile[1:])):
        iron(shade(col,(.708,.905,1.,1.173,1.256,.768,1.328,1.139)[i]),(x,y+a*scale,z),(x,y+b*scale,z),u*r,17,v*r,AK)
    iron('493934',(x,y+.3162*scale,z),(x,y+.3185*scale,z),.549*r,16)
def round_bin(x,z):
    iron('ae8839',(x,.016,z),(x,.747,z),.286,24,.368,AK)
    for y,r,h,c in [(.014,.291,.036,'8d7430'),(.693,.379,.045,'98732e'),(.739,.399,.051,'d2a336'),(.79,.357,.018,'d6ac42'),(.808,.31,.01,'b98b32')]:
        iron(c,(x,y,z),(x,y+h,z),r,28,r-.004,AK)
    obj(AK,'b39342',x,.815,z,.135,.035,.047)
    for s in (-1,1):
        obj(AK,'826c3d',x+s*.38,.61,z,.04,.102,.19)
        obj(AS,'665b49',x+s*.41,.685,z,.058,.036,.164)
    obj(None,'000000',x,0,z,.55,.812,.53,True)
def satchel(x,z,w=.694):
    # A two-piece leather case with corner guards, brass catches and strap.
    obj(AK,'8f4c35',x,.019,z,w,.256,.365,True)
    obj(AK,'603d2f',x,.271,z,w+.006,.023,.371)
    obj(AK,'ad6849',x,.29,z,w+.009,.083,.373)
    for y in (.016,.357):obj(AK,'663926',x,y,z,w+.017,.024,.381)
    for s in (-1,1):
        xx=x+s*w*.341
        obj(AS,'ad905a',xx,.221,z+.196,.052,.099,.023)
        obj(AS,'654936',xx,.262,z+.209,.034,.033,.009)
        for side in (-1,1):
            for yy in (.009,.316):
                obj(AS,'8f774a',x+s*(w*.5-.027),yy,z+side*.164,.087,.068,.069)
        iron('705240',(x+s*.117,.26,z+.207),(x+s*.117,.201,z+.261),.014)
    iron('684536',(x-.116,.201,z+.261),(x+.116,.201,z+.261),.023)
def wicker(x,y,z,w,d,h):
    obj(AK,'937050',x,y,z,w,h,d)
    for j in range(14):
        y0=y+h*j/14
        obj(AK,shade('a5835f',.862+R.random()*.343),x,y0,z+d/2+.006,w,.012,.009)
    for i in range(21):
        obj(AK,'b79771',x-w/2+w*i/20,y,z+d/2+.006,.009,h,.012)
    obj(AK,'83603e',x,y+h-.03,z,w+.026,.049,d+.024)
def wardrobe():
    x=8.151;z=-14.309
    obj(AK,'553d32',x,0,z,1.965,2.33,.728,True)
    for j in (-1,1):
        a=x+j*.47
        obj(AK,'705040',a,.129,z+.379,.913,2.083,.039)
        for s in (-1,1):obj(AK,'614436',a+s*.416,.14,z+.404,.064,2.039,.021)
        for y in (.142,1.452,2.132):obj(AK,'835b46',a,y,z+.408,.792,.05,.026)
        iron('aa9067',(x+j*.055,1.201,z+.434),(x+j*.055,1.315,z+.434),.017)
    obj(AB,'6e4b38',x,2.306,z,2.08,.067,.806)
    for i in range(3):
        boxfile(x-.68+i*.631,2.375,z,.493,R.uniform(.248,.441),.576)
    for x0,z0,h in [(6.796,-13.894,5),(11.232,-14.143,3),(7.032,-13.398,3),(9.249,-13.40,4)]:
        y=.005
        for j in range(h):
            w=R.uniform(.468,.65);a=R.uniform(.328,.497)
            boxfile(x0+R.uniform(-.041,.041),y,z0,w,a,.542)
            y+=a*1.018
        obj(None,'000000',x0,.016,z0,.533,y-.03,.51,True)
    # Five by two olive-painted school lockers, recessed card and cup pulls.
    x,z=8.352,-12.934
    obj(AS,'515950',x,.022,z,1.995,1.184,.542,True)
    obj(AS,'909479',x,1.203,z,2.036,.033,.596)
    obj(AS,'596251',x,.019,z,2.008,.083,.586)
    for j in range(2):
        for i in range(5):
            xx=x+(i-2)*.393;y=.108+j*.544
            obj(AS,rgb('7e846d',.116),xx,y,z+.279,.384,.533,.021)
            obj(AS,'454f46',xx-.103,y+.331,z+.297,.085,.124,.018)
            obj(AS,'b8b49b',xx-.102,y+.346,z+.311,.047,.094,.014)
            obj(AS,'59564b',xx-.101,y+.364,z+.323,.008,.047,.012)
            for k in range(4):
                obj(AS,'545f50',xx+.055,y+.091+.019*k,z+.292,.129,.009,.009)
            obj(AS,'93917b',xx+.055,y+.421,z+.299,.106,.043,.013)
            for yy in (y+.046,y+.387):
                iron('686e62',(xx+.172,yy,z+.296),(xx+.172,yy+.064,z+.296),.008)
def score_frame():
    # Small wheeled scorer's rack: aluminium frame, inset white legend tray
    # and four hinged yellow plates. Digits have thickness, not a texture.
    x,z=10.588,-12.495
    for s in (-1,1):
        xx=x+s*.654
        iron('999687',(xx,.073,z),(xx,1.427,z),.021)
        iron('98978a',(xx,.076,z-.251),(xx,.076,z+.244),.022)
        for d in (-.212,.212):
            iron('454642',(xx-.028,.05,z+d),(xx+.028,.05,z+d),.049,9)
            iron('aaa397',(xx-.035,.052,z+d),(xx+.036,.052,z+d),.017,8)
    for y in (.149,.448,1.142,1.454):
        iron('9b9d91',(x-.66,y,z),(x+.66,y,z),.019)
    obj(AS,'6f6d61',x,1.154,z,1.257,.287,.071)
    obj(AC,'cdc7ae',x,1.187,z+.04,1.181,.232,.013)
    for j in range(3):
        obj(AS,'948f83',x-.256,1.24+j*.061,z+.049,.56,.008,.007)
    obj(AK,'904537',x+.32,1.31,z+.057,.064,.041,.005)
    for i,mask in enumerate(('abc','bcfg','abcdef','abcdfg')):
        xx=x+(i-1.5)*.278+(-.026 if i<2 else .026)
        obj(AK,'c3a143',xx,.553,z+.013,.249,.432,.031)
        obj(AK,'99803e',xx,.553,z-.017,.251,.036,.064)
        for s in (-1,1):iron('4c493d',(xx+s*.078,.936,z+.032),(xx+s*.078,1.006,z-.02),.007)
        for name,dx,dy,w,h in [('a',0,.92,.147,.016),('b',.064,.797,.018,.125),('c',.064,.65,.018,.124),('d',0,.639,.138,.018),('e',-.064,.65,.018,.135),('f',-.064,.785,.018,.131),('g',0,.78,.142,.018)]:
            if name in mask:obj(AS,'4f4434',xx+dx,dy,z+.031,w,h,.007)
    obj(None,'000000',x,.01,z,1.345,1.418,.29,True)
def desk(x,z,chair=False):
    # The frame of the upturned stool nests on the desk.
    obj(AK,'a47d54',x,.697,z,.812,.044,.533)
    obj(AK,'6d4d38',x,.585,z,.731,.107,.443)
    obj(None,'000000',x,.006,z,.797,1.147 if chair else .726,.523,True)
    for d in (-.322,.322):
        for q in (-.177,.177):
            iron('77776a',(x+d,.026,z+q),(x+d*.901,.693,z+q*.804),.019)
            iron('494337',(x+d,.002,z+q),(x+d,.041,z+q),.025)
        iron('8b8677',(x+d,.153,z-.174),(x+d,.153,z+.174),.015)
    iron('7d7e70',(x-.323,.122,z-.127),(x+.323,.122,z-.127),.015)
    if not chair:return
    obj(AK,'8c6146',x,.746,z,.39,.032,.394)
    for a in (-1,1):
        for b in (-1,1):
            iron('71766b',(x+a*.153,.781,z+b*.148),(x+a*.181,1.187,z+b*.183),.014)
            iron('43483f',(x+a*.181,1.176,z+b*.183),(x+a*.181,1.209,z+b*.183),.017)
        iron('777668',(x+a*.172,1.076,z-.17),(x+a*.172,1.076,z+.17),.012)
        iron('656859',(x+a*.154,.778,z+.193),(x+a*.157,.38,z+.314),.014)
    obj(AK,'996742',x,.386,z+.314,.418,.122,.023)
def rug(x,z):
    with turn(x,z,-.20):
        # Canvas roll, tied twice; the inner winding is visible from the aisle.
        iron('78664f',(-.834,.155,0),(.832,.155,0),.148,16,.153,AC)
        for d in (-.55,.562):
            iron('c1ad89',(d-.019,.155,0),(d+.019,.155,0),.157,18,.157,AC)
            iron('b6a07b',(d,.266,.116),(d+.091,.203,.181),.007,7,None,AC)
            iron('ccba93',(d,.278,.103),(d-.047,.241,.168),.008,7,None,AC)
        for j in range(5):
            r=.14-j*.025
            iron('605649' if j%2==0 else '998365',(-.841-.003*j,.155,0),(-.833-.003*j,.155,0),r,20,None,AC)
        obj(None,'000000',0,.004,0,1.661,.273,.261,True)
def drape(x,z,w,d,h,seed):
    # A heavy dustsheet over an angular mound. Narrow unpinned folds ripple
    # on each face and collect in a wrinkled hem; no cube cloth decals.
    obj(None,'000000',x,.009,z,w*.93,h*.891,d*.912,True)
    def spot(i,j):
        u=i*2*pi/46
        c,s=cos(u),sin(u)
        a=(1 if c>=0 else -1)*abs(c)**.48
        b=(1 if s>=0 else -1)*abs(s)**.48
        scale=(1.12,1.04,1.014,.989,.965,.92,.825,.623,.357,.019)[j]
        offset=(.036*cos(11*u+seed)+.047*sin(6*u+.3*j+seed)+.028*sin(19*u))*max(0,1.-.098*j)
        y=(.009,.072,.181,.431,.723,.914,.988,1.,1.04,1.065)[j]
        y+=sin(3*u+seed)*.077*min(y,.63)+.034*cos(7*u+seed)*min(y,.63)
        y*=1-.33*max(a,0)*max(y-.242,0)
        return x+(a*w*.5*(scale+offset)-.13*j/9),F+y*h,z+b*d*.5*(scale+offset)
    for j in range(9):
        for i in range(46):
            p=[spot(i,j),spot(i,j+1),spot(i+1,j+1),spot(i+1,j)]
            c=shade('a29987',.896+.052*sin(i*.814+seed)+.034*min(j,6))
            face(AC,c,p)
    for i in range(46):
        face(AC,'a89f8f',[spot(i,9),spot(i+1,9),(x-.13,F+h*1.066,z)])
def archive():
    # Far shelves, archive boxes, drawers and a mid-century scoreboard.
    wardrobe()
    shelf(9.989,-14.054,1.45,2.149,.594,[.063,.601,1.147,1.656,2.131],'725847')
    for j,y in enumerate((.063,.601,1.147,1.656,2.131)):
        for i in range(2 if j<4 else 1):
            boxfile(9.668+i*.649,y,-14.051,.519,R.uniform(.232,.391),.448)
    with turn(6.313,-12.282,-pi/2):
        shelf(0,0,1.822,1.664,.54,[.051,.54,1.009,1.565])
        for j,y in enumerate((.051,.54,1.009)):
            for k in range(3):boxfile((k-1)*.555,y,0,.470,.326,.418)
        wicker(.336,1.565,0,.474,.368,.154)
    with turn(5.924,-7.401,-pi/2):
        shelf(0,0,1.409,1.203,.485,[.052,.428,.811,1.188])
        for i in range(2):
            boxfile(-.291+i*.579,.052,0,.478,.279,.407)
        wicker(-.301,.428,.02,.539,.391,.292)
        pitcher(.303,.428,.02,.137,'4e4740')
        pitcher(.319,.811,-.041,.144,'87725e')
        for i in range(3):
            obj(AK,'654432',-.344,.822+i*.11,-.015,.411,.098,.405)
            iron('baa578',(-.344,.869+i*.11,.181),(-.344,.869+i*.11,.21),.017)
        iron('7b7160',(.124,1.19,.03),(.124,1.312,.03),.109,14,None,AK)
    chest(6.649,.0,-7.573,.791,.898,.836,'805e43')
    chest(6.657,.902,-7.579,.771,.826,.809,'815e46')
    chest(6.267,0,-10.753,.902,.865,.852)
    chest(6.278,.87,-10.753,.849,.688,.795)
    round_bin(6.493,-9.982)
    pitcher(6.917,0,-10.232,.151,'a36f42',1.334)
    satchel(7.16,-9.882,.658)
    with turn(6.803,-11.929,-pi/2):
        obj(AK,'715849',0,.322,.215,.702,.055,.434)
        for sx in (-.335,.335):
            for sz in (.039,.389):obj(AK,'674b39',sx,0,sz,.048,.329,.051)
        boxfile(0,.378,.175,.489,.115,.262,'d2cdc0')
    score_frame()
    desk(10.825,-11.376,True)
    desk(10.837,-10.703,False)
    with turn(11.09,-8.837,pi/2):
        shelf(0,0,1.923,1.621,.555,[.031,.612,1.088,1.591],'604538')
        for j,y in enumerate((.031,.612,1.088)):
            for i in range(3):boxfile(-.569+i*.572,y,0,.461,.358,.368)
    rug(10.702,-9.865)
    drape(10.021,-4.096,2.707,.906,1.628,.574)
    drape(7.133,-4.087,2.021,.726,1.155,1.521)
    chest(10.726,.012,-6.929,1.175,.828,.846,'805739')
    boxfile(10.531,.840,-6.883,.659,.402,.59)
def contents():
    archive()
    daylight()
def daylight():
    # Volume slices across the two pairs of genuine openings. Fade is evaluated
    # from the world-space distance to the aperture, not screen coordinates.
    from build_school_rebuild import XWIN,LOOK,ENTRY
    for z in (ENTRY,LOOK):
        for j in range(10):
            u=(j-4.5)/4.7
            d=6.241
            def edge(a,b):
                return (XWIN+.098+a,F+max(.004,2.838-.579*a+b*(1.44+.052*a)),z+u*(.926+.123*a)-.185*a)
            for a,b in [(0,1.25),(1.25,2.341),(2.341,4.751),(4.751,6.323)]:
                face('AtticLight','ecc485',[edge(a,-1),edge(b,-1),edge(b,1),edge(a,1)])
        for j in range(89):
            a=R.uniform(.476,5.85);u=R.uniform(-.88,.88)
            x=XWIN+a
            y=F+max(.173,R.uniform(1.202,3.125)-.452*a)
            v=z+u-.185*a
            t=R.uniform(.0016,.005)
            face('AtticDust','ffe3ab',[(x-t,y-t*.493,v),(x+t,y-t*.41,v+t*.638),(x+t*.231,y+t*1.33,v-t*.261)])
            face('AtticDust','fff6bd',[(x,y-t,v-t),(x+t*.614,y+t,v-t*.253),(x-t*.521,y+t*.127,v+t)])
