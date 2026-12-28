"""K. Read measured coordinates + actual Godot stills. PDF layout only; no excerpts of the series."""
import os,sys,json,math,csv
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetricsF,QPainterPath,QPolygonF
app=QApplication([])
P=Path(__file__).resolve().parents[2]
V=P/'assets/village';Q=P/'proof/hamlets';F=Q/'measure'
def js(n,d=V):return json.loads((d/(n+'.json')).read_text())
def records(n):return js('hillside_'+n,P/'tests')
draft='--draft' in sys.argv
doc=Path('/tmp/hamletsK/layout.pdf') if draft else Q/'鸟白岛_K版_校前三村实走对照.pdf'
W,H=900,1280
q=QPdfWriter(str(doc));q.setCreator('Godot 4.4.1 / Bird White Island'); q.setTitle('鸟白岛 K  ·  校前三村实走对照  /  桌面试玩')
q.setResolution(72);q.setPageSize(QPageSize(QSizeF(W,H),QPageSize.Unit.Point,'shore',QPageSize.SizeMatchPolicy.ExactMatch));q.setPageMargins(QMarginsF())
p=QPainter(q)
p.setRenderHint(QPainter.RenderHint.Antialiasing);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
ink='#152f35';sea='#0c7165';dark='#274a4b';dim='#456461';loam='#984f2f';water='#dde7dc';mat='#edf1e7';bg='#faf9f2';twig='#cf6843';leaf='#80ad90';dust='#d8dcce';milk='#ffffff';need=[]
def block(x,y,w,h,color):p.fillRect(QRectF(x,y,w,h),QColor(color))
def pen(c,w=1.0):p.setPen(QPen(QColor(c),w,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
def label(x,y,t,size=21,c=ink,bold=False,w=810,center=False,family='Noto Sans CJK SC'):
 f=QFont(family);f.setPixelSize(size);f.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Normal)
 while QFontMetricsF(f).horizontalAdvance(t)>w and size>15:
  size-=1;f.setPixelSize(size)
 true=QFontMetricsF(f).horizontalAdvance(t)
 if true>w+2:need.append(('overflow',t,true,w))
 if size<17 and len(t)>35:need.append(('too_small',t,size))
 p.setFont(f);p.setPen(QColor(c));p.drawText(QPointF(x-true/2 if center else x,y),t)
def line(points,c,w):
 pen(c,w);p.setBrush(Qt.BrushStyle.NoBrush);p.drawPolyline(QPolygonF([QPointF(*pt) for pt in points]))
def dot(x,y,r,c):
 p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor(c));p.drawEllipse(QPointF(x,y),r,r)
def image(n,x,y,w,src='after'):
 path=Q/src/(n+'.png')
 if draft and not path.exists():
  path=next((j for j in [Q/d/(n+'.png') for d in ('finished','attic-before','before')] if j.exists()),Q/'live'/'fork.png')
 im=QImage(str(path))
 if im.isNull() or im.height()*16!=im.width()*9:need.append(('missing',str(path),im.width(),im.height()));return
 p.drawImage(QRectF(x,y,w,w*9/16),im)
def header(n,area,name,note):
 if n!=1:q.newPage()
 block(0,0,W,H,bg);block(44,38,11,11,sea)
 label(71,50,'鸟白岛   /   K     '+area,18,sea,True)
 label(766,50,str(n).zfill(2)+'    /    10',18,dim,True,w=101)
 label(42,104,name,36,ink,True,w=820)
 label(44,144,note,20,dim,w=815)
def foot(s):
 block(44,1215,812,1,'#bdcfc2');label(44,1251,s,17,dim,w=811)
def pair(n,area,title,sub,key,cap0,cap1,entry,src='before',src2='after',key2=None,pre0='J',pre1='K'):
 header(n,area,title,sub)
 for k,im,caption,tag,d in [(0,key,cap0,pre0,src),(1,key2 or key,cap1,pre1,src2)]:
  y=171+k*522
  image(im,44,y,812,d);label(44,y+491,tag,20,loam if k==0 else sea,True,w=98)
  label(91 if len(tag)<3 else 142,y+491,caption,19,ink,True,w=761 if len(tag)<3 else 714)
 foot(entry)
review=js('site-review',F); graph=js('network_report',F); tests=js('verified',F)
assert tests['failures']=={} and len(tests['passed']['front-run']['doors'])==46
assert not review['model']['projections_intersect'] and not graph['missing']
assert review['motion']['major']+review['motion']['minor']==37
metrics=graph['roads']
pair(1,'校前三村     /     俯看','让三片住宅沿坡接起来','下方是校门前的高村，后方左、右是两片低处住宅。先看右手边那道空隙。','aerial',
     '高村前面是两片分开的台地。右边住宅排成一列，路边留着大片空坡。',
     '房子沿两条斜巷错开。瓦顶从高村接到下方路口，不用贴着村边绕行。',
     '同一空中机位  /  两版均为游戏实景。房子保持原来尺寸，46 户中有 37 户调整了位置。')
q.newPage()
block(0,0,W,H,bg)
plan=QImage(str(Q/'maps/校前三村实测图.png'))
assert plan.width()==1900
p.drawImage(QRectF(12,10,876,876*plan.height()/plan.width()),plan)
block(44,893,812,1,'#bdcfc2')
label(44,944,'怎么走',26,ink,True)
for i,(a,b) in enumerate([('01  出校门','沿泳池挡墙右转，走过第一排门廊，再左拐向村里下坡。'),('02  红瓦房','往左是西巷，往右是东巷。先在红信箱旁选一边。'),('03  回到巷口','从低处往上走，或换到横巷，沿另一排民居折返。')]):
 y=1001+66*i
 label(44,y,a,20,sea,True,w=168);label(215,y,b,20,ink,w=636)
label(44,1251,'路线取自 K 版可走地面和门前入口。图中标色仅用来说明巷子走向。',17,dim)
label(785,1251,'02 / 10',17,sea,True,w=90)
pair(3,'出校门     /     玩家视角','先顺着泳池外墙走','在校门里按 E 开门，向右绕过菱格挡墙。路左边就是第一排住宅。','open_gate',
     '校门内向外看。校门、泳池、挡墙和转角留在原位。',
     '转弯后，左边一户接着一户。沿墙走到两栋房子的间隙，再转向村里。',
     '入口  /  bash visit-hamlets.sh gateexit     ·     全程按正常步行速度实走取景。','live','live','pool','出门','右转')
pair(4,'高村     /     同机位','过了屋檐，能不能看到下一户？','对齐原来两栋木屋间的下坡段，保持水平坐标、朝向和镜头视角不变。','stile',
     '出巷先看到护栏，后面的屋檐要隔着空坡才能看到。',
     '巷子顺着地面拐过门前。过了两栋木屋，能看到下一级红瓦房和两边的岔口。',
     '入口  /  bash visit-hamlets.sh     ·     固定机位只用于对照，走查另由实际角色完成。')
pair(5,'分岔     /     玩家视角','红瓦房是转弯处的路标','从高村顺坡走来，左边白墙旁的巷子向西，右边经过红信箱通往东侧。','fork',
     '站在上坡看左右两支。两条路边都接着住宅，旧旁路仍然能走。',
     '向右转，先经过木格窗、红信箱和入户小板，再看到下一户门前。',
     '入口  /  bash visit-hamlets.sh schoolfork     ·     下面两页专看原来最宽的东侧空隙。','live','live','between','分岔','右转')
east_j=review['J']['gaps'][1][0]; east_k=review['K']['gaps'][1][0]
pair(6,'东侧     /     同机位','把右边的住户接回村里','同一处地面从 3.94 米升到 10.87 米。两版都从脚下地面往上 1.65 米拍摄。','eastarm',
     '石缘旁是一整面草坡，屋子在另一片台地上，很难看出从哪条小巷接过去。',
     '同一位置已在巷子里。两层木屋随巷子转向，转角两边都能看到邻居。',
     f'原高村与原东侧两组宅基最近的水平间距  /  {east_j:.1f} 米 → {east_k:.1f} 米。这里比的是两组宅基边缘，不是步行距离。')
pair(7,'东巷     /     玩家视角','从右边下坡，再回头看','经过红瓦房后顺着弯走，先到右边门前，再折回巷子向上看。','east',
     '东巷分两段缓弯，门廊和庭树在内外弯交替出现，远处还有一层瓦顶。',
     '转身往回看，沿着有花盆和矮柱的木屋往上走，就会回到红瓦房的岔口。',
     '入口  /  bash visit-hamlets.sh schooleast     ·     反方向看可用 schoolreturn。','live','live','return_18','向下','回望')
pair(8,'西巷     /     玩家视角','左边也有一串门前巷','回到红瓦房，改走西边的白墙小屋。这里还有横巷，不必每次都原路折返。','west',
     '贴着白墙往下。左侧门廊就在路边，右侧可以转入横巷。',
     '低处回看上坡，能看见横巷接入的位置。继续往上就回到高村。',
     '入口  /  bash visit-hamlets.sh schoolwest     ·     向下走约 51 米，落差约 7 米。','live','live','uphill','向下','回望')
pair(9,'学校阁楼     /     同窗对照','从屋顶看回这片村子','窗框、泳池与海岸作为前后参照。屋顶互相遮挡，不能只靠窗景判断路通不通。','endhouses',
     '从阁楼看出去，学校和泳池后面是高村，其他屋顶集中在更远的海边。',
     '坡后的屋顶低了，部分被前排和树冠挡住。要看两条分巷，还得走到街面。',
     '两幅均为阁楼窗口固定视角。校舍、泳池和远岸没有跟着村子一起移动。','attic-before','attic-after')
header(10,'路线记录     /     设计依据','这一版怎么核对','所有数字均来自独立试玩副本，不能反推原作里每一户的坐标。')
def caption(y,name):
 block(44,y-20,7,23,sea);label(64,y,name,23,ink,True)
caption(213,'从高村经过分岔，两条路各降多少？')
for i,(k,desc) in enumerate([('trunk','高村至分岔'),('west','西巷'),('east','东巷')]):
 a=metrics[k]; y=254+70*i
 block(44,y,812,62,mat if i!=1 else '#e5ecdc')
 label(61,y+39,desc,20,dark,True,w=192)
 label(255,y+39,'水平约 %.1f 米'%a['xz_m'],20)
 label(470,y+39,'下降 %.1f 米'%(a['first'][1]-a['last'][1]),20)
 label(670,y+39,'平均约 %.1f°'%math.degrees(math.atan((a['first'][1]-a['last'][1])/a['xz_m'])),20,sea,True)
label(44,500,'坡度按全段高差和水平路长计算，弯道与入户处有局部变化。',17,dim)
caption(565,'从真正的校门开门出发')
tt=tests['passed'];v=tt['from-gate']; counts=tt['front-run']['doors_by_area']
assert len(v['legs'])==21 and not v['airborne'] and not v['body_hits']
for j,s in enumerate([
 f'角色从校内开门，走过两支，在三户门前折返后回到校内，水平实走约 {v["drive_xz_m"]:.0f} 米。',
 f'逐户另走一趟：高村 {counts["high"]} 户，西侧 {counts["west"]} 户，东侧 {counts["east"]} 户。只查门前，不代表每户都有室内。',
 '38 段村巷正向步行、反向跑步，均无离地、传送或穿越上方障碍。']):
 label(44,610+38*j,s,19,ink)
caption(761,'画面依据与设计选择')
for j,s in enumerate(['第 3 集 16:21、19:24 和第 24 集 14:00 附近：校门外转角、坡岸、泳池围网和屋顶。','第 24 集 21:40 附近参考门前过沟板与木格窗。第 26 集的远景用于比较沿坡屋顶层次。','红瓦房、东西岔口、宅地与每条巷子的具体位置，按这次试玩反馈重新设计。']):
 label(44,806+38*j,s,19,ink)
block(44,940,812,239,'#174c4a')
label(66,988,'本机试玩  /  进入新副本的目录',21,'#f0f8da',True)
label(66,1033,'cd ~/Downloads/Summer-Pockets-3D-P1-SchoolHamlets-Preview',18,'#f8fff6',False,766,False,'DejaVu Sans Mono')
label(66,1072,'bash visit-hamlets.sh gateexit',18,'#f8fff6',False,766,False,'DejaVu Sans Mono')
label(66,1138,'WASD 移动     ·     鼠标转向     ·     Shift 加速     ·     E 开门     ·     M 地图',19,'#e1efe1')
foot('K 版仅为本机试玩，旧版本和线上地图不变。图册只使用本工程的实机画面与测绘图。')
p.end()
if need:print(need);sys.exit(2)
print(doc)
