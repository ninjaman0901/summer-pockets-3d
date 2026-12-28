"""G | Same-XZ, same-heading, standing-height comparison, all original renders."""
from pathlib import Path
import os,json,re,sys,math
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetrics,QPainterPath
app=QApplication([])
D=Path(__file__).resolve().parents[1]
b=D/'proof/woodland'
prior=D.parent/'Summer-Pockets-3D-P1-Continuity-Preview'
q=QPdfWriter(str(b/'鸣濑外院与旧轨林道_G版实机对照.pdf'))
q.setCreator('Godot 4.4.1 | Bird White Island | G')
q.setTitle('鸟白岛 G ｜ 鸣濑外院与旧轨林道')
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
def header(n,title,sub,tag='村巷与林地   /   同机位实景'):
 if n>1:q.newPage()
 rect(0,0,900,1310,paper);rect(0,0,900,8,aqua)
 tx(40,45,'鸟白岛    /    G      '+tag,17,aqua,True);tx(783,45,'%02d  /  08'%n,17,slate,True)
 tx(40,101,title,37,ink,True);tx(40,141,sub,20,dim)
def footer(t):
 rect(40,1241,820,1,'#b8c8bd')
 tx(40,1276,t,17,dim)
def pair(n,title,sub,name,old,new,ft):
 header(n,title,sub)
 pic(name,40,166,820,'before');tx(40,660,'F   /   '+old,20,umber,True)
 pic(name,40,685,820);tx(40,1181,'G   /   '+new,20,aqua,True)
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

pair(1,'从巷口上石阶，先见院墙和树','同一站位、角度与视野，镜头距地 1.65 米。G 版重做鸣濑家的外院，位置先不搬。','westrise',
 '正面一整排窗，坡顶右侧的玻璃与山墙格外显眼。',
 '木门和松树围出较浅的院子。右侧山墙改成木架和浅灰壁，主屋屋面仍在后方。','鸣濑家不等于加藤家。房子朝向和坡脚位置沿用本地方案，动画没有给出全岛坐标。')
pair(2,'门后的小院','从门内看主屋、庭松和右边的屋檐。在屋前可以连续走动，不能开门进屋。','narusegate',
 '地面由大块白石铺满，正面木框上装满浅色玻璃。',
 '院里改成浅土和几片踏石，门边留盆栽。木格滑门和浅色墙体互相错开。','入口参数：narusewest。道路上行、院门、前廊、庭园、回到路上，往返实走约 41 米。')
pair(3,'房门外不再是一条等宽直线','保留原来的 25 户和办事处。只调整沿街的磨痕、开口和行走线，房子暂未重新分组。','oldright',
 '两排民宅之间一条笔直的平路，草和路面边界生硬。',
 '路宽随门前空隙变化，屋前支路与街面相接。旧房的重复感仍然明显。','入口参数：foresthomes。逐户至门外再回原街，步行约 857 米；不是进了 25 间室内。')
pair(4,'林下的路要和坡面接上','地面直接按所在坡度和树荫显色，保留林间两侧通行和原有各路口。','eastfeet',
 '林缘和主路分属两种颜色，交界像切开的一条灰带。',
 '主路渐窄，林间被踩实的土和草沿从同一个坡面过渡。','入口参数：railentry。G 版沿用原来地形，并未在此扩大整座岛。')
pair(5,'路旁的凸面镜与小库','这版按镜头加入两个路标。轨道起点仍沿用旧布局；更晚才出现的铁轨另在 H 版处理。','mirror',
 '走到林荫下的时候，左手边就能看见旧铁路。',
 '凸面镜选在分岔旁边，左边仍可见铁轨。不能凭此推断小卖铺就在铁路边。','第五集约 03:21、03:39：凸面镜和双扇库门；剪辑不等于连续测量。')
pair(6,'旧轨的分岔，眼前能看见两路','镜头沿轨道望过去。近处留出转辙杆的位置，石墙在右，另一段旧轨偏向左边。','fork',
 '两股钢轨向前，前方分线辨识度很低，缺少路侧结构。',
 '左手有转辙杆，右侧保留石砌边坡。短支线只是本版的合理补接。','第五集约 05:15 有明显的旧轨分岔。没有直接画面证明此处应另立鸟居。')
pair(7,'轨道左拐，洞口在正前方','右手两顶帐篷、洞前小块空地与左拐的旧轨在同一个视野里。','campboth',
 '钢轨朝洞口正面消失。灌木遮住另一侧空地。',
 '轨道在洞前拐开，脚下改为土石空地。洞本身还是旧式圆拱，留至 H 版重做。','第五集约 07:43 至 07:56。后面另有林溪镜头，不把它当成帐篷前精确的水岸位置。')
grid(8,'G 版能走到哪里？','同一游戏的过渡版。下面四格都是本机实际渲染，未嵌入动画原图。',
 [('narugarden','前廊和庭松','after'),('shed','双扇小库门','after'),('sailing','从海湾上船','after'),('cabin','船长室','after')],
 ['已经实走','沿街 25 户、办事处、鸣濑家门内外、旧轨两个分岔和洞口营地。','四条林中小径、洞湾、跳板和船长室往返也已测试。未使用飞行或中途传送。',
 '看图时要分清','G 是中间版本：铁轨仍然太早出现，海堤也仍从洞下穿过。','模型的路线和长度都是本地设计；不能倒推出原作中的里程或房屋方位。','H 另改隐蔽入口、石土步道、山洞和海岸相接处，再复查学校下方的三组住户。','使用原启动脚本，窗口标题的版本以 G 为准。较早的试玩版没有被覆盖。'],
 '实测数据和对应的启动参数见 WOODLAND.md、proof/woodland/tests.log。','村巷与林地   /   测试界限')
p.end()
