"""F | Same-XZ, same-heading, standing-height comparison, all original renders."""
from pathlib import Path
import os,json,re,sys,math
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetrics,QPainterPath
app=QApplication([])
D=Path(__file__).resolve().parents[1]
b=D/'proof/continuity'
prior=D.parent/'Summer-Pockets-3D-P1-EpisodeLane-Preview'
q=QPdfWriter(str(b/'校坡、草鞍与灯塔林_F版实机对照.pdf'))
q.setCreator('Godot 4.4.1 | Bird White Island | F')
q.setTitle('鸟白岛 F ｜ 校坡、草鞍与灯塔林')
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
def header(n,title,sub,tag='校坡与山林   /   同机位实景'):
 if n>1:q.newPage()
 rect(0,0,900,1310,paper);rect(0,0,900,8,aqua)
 tx(40,45,'鸟白岛    /    F      '+tag,17,aqua,True);tx(783,45,'%02d  /  08'%n,17,slate,True)
 tx(40,101,title,37,ink,True);tx(40,141,sub,20,dim)
def footer(t):
 rect(40,1241,820,1,'#b8c8bd')
 tx(40,1276,t,17,dim)
def pair(n,title,sub,name,old,new,ft):
 header(n,title,sub)
 pic(name,40,166,820,'before');tx(40,660,'E   /   '+old,20,umber,True)
 pic(name,40,685,820);tx(40,1181,'F   /   '+new,20,aqua,True)
 footer(ft)

def grid(n,title,sub,cells,body,ft,tag):
 header(n,title,sub,tag)
 for j,(id,label,layer) in enumerate(cells):
  x=40+416*(j%2);y=170+290*(j//2)
  pic(id,x,y,404,layer);tx(x+2,y+259,label,18,(aqua if layer.startswith('after') else umber),True,400)
 rect(40,770,820,166,pale)
 tx(60,812,body[0],23,ink,True,773)
 tx(60,858,body[1],19,dim,False,773)
 tx(60,899,body[2],19,dim,False,773)
 tx(40,1009,body[3],23,ink,True)
 tx(40,1057,body[4],19,dim)
 tx(40,1100,body[5],19,dim)
 tx(40,1143,body[6],19,dim)
 tx(40,1186,body[7],19,dim)
 footer(ft)

pair(1,'从泳池下方回看学校','按同一位置、朝向与视角重拍。镜头距当地实测地面 1.65 米，能看出地面本身的变化。','poolcut',
 '坡底露出校园的背面，白墙下可以直接看见另一侧的屋顶。',
 '补齐地表和支撑它的碰撞面。从同一位置抬头，视线沿草坡自然收住。','学校东侧    /    对应画面：poolcut    /    图册只使用本机游戏画面，不含动画截图。')
grid(2,'撤掉遮挡，再查一次','以下只显示地形和墙体，暂时隐藏树木、建筑等物体。用于检查接合，不是正常游戏画面。',
 [('poolcut','E   /   从坡底看穿校坡','before-bare'),('poolcut','F   /   补合后高地闭合','after-bare'),
 ('poolout','E   /   从断口下看背面','before-bare'),('poolout','F   /   同一朝向只见草坡','after-bare')],
 ['原来断开的两块地面','在接边上取 1,788 个点。修后，两侧标高的最大差约 0.21 毫米。','另核对 1,945 条局部边线；没有一条离开另一侧地面超过 1 毫米。',
 '哪些东西没有削平？','保留泳池挡墙、校门通村路、屋前高差和校舍标高。','另取 1,504 条挡墙横截面，检查墙脚是否埋进坡里。','学校附近 13,082 个道路、边缘与路线点，实测地面标高没有发生可测变化。','校坡与校园斜面仍有高差；不是在它们中间叠一块平板。'],
 '模型测量，不是动画数据。具体测点与复验见 proof/continuity/logs/pool-numeric.log。','校坡    /    去遮挡核查')
pair(3,'砖留在挡墙上，草坡接到墙脚','沿泳池下方道路上行。右侧真实的菱纹墙保留，坡面的砖纹和突出的薄片另行处理。','poolright',
 '人造墙面往林下延伸，路边看起来像又立起一截墙。',
 '草地和石土从树下接过去。树根重新对地，近处的树干由下向上收细。','从 poolbank 开始检查。433 组树根按中心及外缘核过，近处部分枝杈仍较直。')
pair(4,'两座山之间，撤掉直切的土带','旧路名叫 SchoolRoad，但这段并不经过校门。保留它的两端，把中间恢复成能横穿的坡地。','saddleheel',
 '直线穿过两侧的陡坡。脚下是土色，形状仍像一条突然挖出的槽。',
 '撤下约 148 米旧路面，山体向中间过渡。现在能斜穿，也能往旁边走。','这是本轮新撤的路段，不是早先已撤的约 62 米 ValleyRoad 捷径。')
pair(5,'从另一头回看民居和山脚','保留民居、宅基和山脚道路的原来位置。两种地面使用连续的草色、受光和根部阴影。','saddleeast',
 '站在东口，看得出直路硬贴在两边坡地之间。',
 '草坡自然抬升，左侧仍能看见沿街民居，右边的林地可以走进去。','从 saddlewest 或 saddlehigh 检查。横穿线约 161 米；不穿草地也可以从北侧绕行。')
pair(6,'沿着林下的光走','紬线的灯塔林保留原来上塔的支路。这里只打开林下空间，没有新铺环形路或加长护栏。','forestentry',
 '前方树冠压低，路旁的地面被树丛遮住。',
 '头顶仍有树荫，脚下从草地过渡到踩过的浅土，可以顺着空隙往两侧走。','从 capewood 出发。五条穿林轨迹仅用于测试，不是五条新铺路，也不是动画确认的分岔。')
pair(7,'走近林缘，先看见塔顶','在林中以正常眼高看向海岸。海平面出现在树干之间，塔身仍有一部分被前景挡着。','forestheart',
 '视线先撞到贴近镜头的枝叶，很难辨认出口。',
 '林下能看到远处塔顶。走向较亮的一侧，才逐步看见海岸和整座灯塔。','这是按镜头关系设计的游览顺序，不表示林中每个位置、每个角度都能看见灯塔。')
grid(8,'最后一段，沿海到灯室','下面四张均为 F 版实机。用塔顶确认方向，再沿现有短路到塔前。没有把环岛步道硬套上去。',
 [('forestbefore','01   /   穿过林下缓坡','after'),('forestturn','02   /   看到海面和灯塔','after'),
 ('forestclearing','03   /   走到林地边缘','after'),('lantern','04   /   沿塔前短路上去','after')],
 ['怎么试玩','打开 Continuity-Preview 文件夹，运行 bash run-summer-pockets.sh。','想直接看林地：bash run-summer-pockets.sh -- --harbor=capewood',
 '可以自己检查的地方','泳池下方用 poolbank；两山之间用 saddlewest 或 saddlehigh。','林中用 capegrove；林缘用 capelightedge；登塔从 towerfoot 开始。','林地往返约 450 米，另测塔前到灯室再下来。实走不用传送，截图则独立设置机位。','F 只处理校坡、草鞍与灯塔林；鸣濑家和久岛鸥旧轨线在下一份副本里。'],
 '独立桌面试玩    /    Godot 4.4.1    /    原始截图 1280 × 720    /    未更新线上版本','灯塔林    /    实走提示')
p.end()
