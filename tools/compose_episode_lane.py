"""E | Same-XZ, same-heading, standing-height comparison, all original renders."""
from pathlib import Path
import os,json,re,sys,math
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetrics,QPainterPath
app=QApplication([])
D=Path(__file__).resolve().parents[1]
b=D/'proof/episode-lane'
prior=D.parent/'Summer-Pockets-3D-P1-HarborTerrace-Preview'
q=QPdfWriter(str(b/'港后坡巷与加藤家_E版实机对照.pdf'))
q.setCreator('Godot 4.4.1 | Bird White Island | E')
q.setTitle('鸟白岛 E ｜ 港后坡巷与加藤家')
q.setResolution(72)
q.setPageSize(QPageSize(QSizeF(900.,1310.),QPageSize.Unit.Point,'island',QPageSize.SizeMatchPolicy.ExactMatch))
q.setPageMargins(QMarginsF())
p=QPainter(q)
p.setRenderHint(QPainter.RenderHint.Antialiasing);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
paper='#f7f6f0';ink='#15373a';aqua='#007762';dim='#446664';slate='#546c72';umber='#8f563f';sand='#e5e9dc';pale='#dce9df'
def rect(x,y,w,h,c):p.fillRect(QRectF(x,y,w,h),QColor(c))
def tx(x,y,message,size=20,c=ink,bold=False,width=810):
 f=QFont('Source Han Sans CN');f.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Normal)
 f.setPixelSize(size)
 while QFontMetrics(f).horizontalAdvance(message)>width and size>14:
  size-=1;f.setPixelSize(size)
 if QFontMetrics(f).horizontalAdvance(message)>width:raise ValueError(message)
 p.setFont(f);p.setPen(QColor(c));p.drawText(QPointF(x,y),message)
def pic(n,x,y,w,src='after'):
 im=QImage(str(b/src/(n+'.png')))
 assert not im.isNull() and 9*im.width()==16*im.height(),n
 p.drawImage(QRectF(x,y,w,w*9/16),im)
def header(n,title,sub,tag='港后坡巷   /   同机位实景'):
 if n>1:q.newPage()
 rect(0,0,900,1310,paper);rect(0,0,900,8,aqua)
 tx(40,45,'鸟白岛    /    E      '+tag,17,aqua,True);tx(783,45,'%02d  /  06'%n,17,slate,True)
 tx(40,101,title,37,ink,True);tx(40,141,sub,20,dim)
def footer(t):
 rect(40,1241,820,1,'#b8c8bd')
 tx(40,1276,t,17,dim)
def pair(n,title,sub,name,old,new,ft):
 header(n,title,sub)
 pic(name,40,166,820,'before');tx(40,660,'D   /   '+old,20,umber,True)
 pic(name,40,685,820);tx(40,1181,'E   /   '+new,20,aqua,True)
 footer(ft)
pair(1,'从白栏杆回望港湾','相同站位、朝向和视角。镜头按脚下实测地面抬高 1.65 米，不是飞行视角。','inlet',
 '旧巷比前排屋脊还低，朝港口看只能看见一整片瓦。',
 '调高这段路和后排宅基，降低前排两户的屋檐，露出屋顶间的海湾。','第一集约 03:32。海面已可见，视野仍窄于动画，部分屋脊和电线仍在。')
pair(2,'鸟居在侧巷，不在回家主路上','站在主巷侧身看进去。右侧为沿街仓房的侧面，与原有东门是同一栋。','toriiview',
 '白墙与玻璃窗正对鸟居，土路一直延伸到树下。',
 '换为高木板墙、浅石脚与瓦檐；铺面在鸟居后方收窄。','第一集约 03:38。镜头没有交代尽头是否连到岬角神社，本版不作这个推断。')
pair(3,'沿民居上坡','同一段约 14.4 米的巷道，平均坡度由约 17.4% 调至 21.6%。这是模型数值。','rise',
 '草沿和黄色土路贯穿住宅区，坡势不明显。',
 '坡面顺着门前高差抬起。浅灰路面两旁有排水槽，住户出入口留出过沟位置。','第一集约 04:01。改的是居民巷，林间山路仍是自然土路；港后主坡最高处约 20.76 米。')
pair(4,'院门在主巷旁，路还可以继续走','到这里，沿主巷右转可走上林地，往左才到加藤家院门。两条路都实走过。','junction',
 '院墙与土坡之间是一块草地，向前走像只剩这户人家。',
 '主巷转过门前，走到林缘才过渡为土路。岔口距院门直线约 6 米。','林地连接是本地设计。没有穿过院子，没有给加藤家后院指定一条下山路。')
pair(5,'右厢：木格窗、檐影与灰泥','正片仍见局部浅灰泥，不是全木屋。这里保留浅色墙面，减少朝院内的整片亮白。','wing',
 '门内右侧为近乎整面的空白墙，下方只留木裙。',
 '立柱、侧板、格窗、窗沿和雨檐分开了墙面。室内格窗是设计补充。','本轮修外观，不代表右厢已经能进。主屋尺度、右厢内部与家具不是本轮重做内容。')
header(6,'从码头怎么走','试走顺序：下船后上石阶，沿村巷找白栏杆，穿过宅间小巷，经过鸟居岔口再上坡。','港后坡巷   /   试玩指引')
pic('rail',40,173,400);pic('street',460,173,400)
tx(40,430,'01   白栏杆段',20,aqua,True);tx(460,430,'02   经过侧巷后继续上坡',20,aqua,True)
pic('turn',40,461,400);pic('homeplot',460,461,400)
tx(40,716,'03   巷口转弯',20,aqua,True);tx(460,716,'04   左转进院，主路沿屋侧走',20,aqua,True)
rect(40,759,820,166,pale)
tx(61,803,'可选起点',23,ink,True)
tx(61,849,'hillridge    白栏杆望海      ·      sidealley    鸟居巷口      ·      risinglane    民居坡巷',19,ink,False,774)
tx(61,891,'katofork    门前分叉          ·      kato    加藤家外          ·      gateinside    从门内看街',19,ink,False,774)
tx(40,989,'验收看什么',23,ink,True)
tx(40,1035,'从码头到院门、客厅和土藏，再原路返回；另走一趟侧巷和门前分叉，向前进入林地。',20,ink)
tx(40,1078,'实走与拍照分开：走路用角色控制器，截图固定平面位置、朝向和视角，只随地面升降。',20,ink)
tx(40,1121,'动画通过剪辑连接各镜头，无法据此确定户数、路长、屋后去向或真实地理坐标。',20,ink)
tx(40,1164,'本册只展示试玩工程画面，不含动画截图。后续校区和林地的调整另行验收。',20,ink)
footer('日间实机    /    Godot 4.4.1    /    画面原始尺寸 1280 × 720    /    独立桌面试玩')
p.end()
