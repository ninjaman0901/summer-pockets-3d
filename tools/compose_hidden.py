"""H | Same-XZ, same-heading, standing-height comparison, all original renders."""
from pathlib import Path
import os,json,re,sys,math
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetrics,QPainterPath
app=QApplication([])
D=Path(__file__).resolve().parents[1]
b=D/'proof/hidden'
prior=D.parent/'Summer-Pockets-3D-P1-Woodland-Preview'
q=QPdfWriter(str(b/'山脚民居与隐径_H版实机对照.pdf'))
q.setCreator('Godot 4.4.1 | Bird White Island | H')
q.setTitle('鸟白岛 H ｜ 山脚民居与隐径')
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
def header(n,title,sub,tag='住宅与支巷   /   同机位实景'):
 if n>1:q.newPage()
 rect(0,0,900,1310,paper);rect(0,0,900,8,aqua)
 tx(40,45,'鸟白岛    /    H      '+tag,17,aqua,True);tx(783,45,'%02d  /  10'%n,17,slate,True)
 tx(40,101,title,37,ink,True);tx(40,141,sub,20,dim)
def footer(t):
 rect(40,1241,820,1,'#b8c8bd')
 tx(40,1276,t,17,dim)
def pair(n,title,sub,name,old,new,ft):
 header(n,title,sub)
 pic(name,40,166,820,'before');tx(40,660,'G   /   '+old,20,umber,True)
 pic(name,40,685,820);tx(40,1181,'H   /   '+new,20,aqua,True)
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

def double(n,title,subtitle,id,old,new,foot,oldsrc='frontold',newsrc='frontfinal'):
 header(n,title,subtitle,'山脚与海边   /   同向比较')
 pic(id,40,166,820,oldsrc); tx(40,660,'G   /   '+old,20,umber,True)
 pic(id,40,685,820,newsrc);tx(40,1181,'H   /   '+new,20,aqua,True);footer(foot)
grid(1,'阁楼下的三组民居','先看阁楼窗口，再到坡脚看屋基。四张均为 H 版原始游戏渲染。',[
 ('endhouses','阁楼向下看，泳池和下方村子','atticfinal'),('streetSc07','沿校下巷道走到木屋旁','frontfinal'),
 ('eastrow','田地回望高处，部分边坡仍太直','frontfinal'),('seafirst','海湾另一侧，三户门前新增短径','frontfinal')],
 ['三组住宅与对岸','校下 14 户、街巷西侧 21 户、东侧 11 户；湾对面另有 3 户。','连续实走 46 户宅前路程约 1,637 米，对岸三户往返约 699 米。不是室内测试。',
 '先处理穿插和落地，再看地块本身','这次削去探出山坡的厚石条、按原高程补泥土，移开屋墙上的树枝。','原有台地很挤，村巷东面形成的土坎看上去仍很陡；第二格能看到小段石脚。','岸边聚落的村道不是按动画量出来的，三组房子的位置也不等于原作坐标。','下一阶段先排房前共享小巷，再扩出连续的主岛陆地。'],
 'H 是独立本机版。所有数字来自模型、碰撞或测试，不代表虚构岛屿的真实尺寸。','住区   /   实机复核')
double(2,'坡面包住屋基','从坡脚看 Sc01。房子和窗户没有缩小；改变的是屋下承托和树木的落点。','footSc01',
 '屋前树冠压到窗上，水泥色基座从草地探出一大块。','让土坡包住基脚，树移出屋墙。下方不是新加的一圈贴砖。',
 '55,384 个屋缘采样：露出量中位约 49 → 20 厘米；95 分位约 192 → 50 厘米。')
double(3,'靠巷的一侧留薄石脚','Sc07 的窗前侧。拉远看宅地间的缝，走近看脚下有没有通向房门的土路。','streetSc07',
 '树遮到木窗，墙下石脚厚重。','墙面前留出空间，石脚露出一小截，门边是可走的土面。','极端位置尚有较高短坎，尤其是 Sc00 台阶附近。露脚减少并不等于所有土坡已经自然。')
double(4,'水对面这三家也有落脚处','面朝海湾一侧的 Hm64–66，房子没有挪动。','seafirst',
 '面向海边，门前只是一片平草。','从海边旧步道接出三段合计约 19 米的短径，各自够到门前。',
 '校下其余住户增补 27 条入户痕和 3 段短接，合计约 166 米。没有凭空多铺一条主路。')
pair(5,'先发现山路，再找到铁轨','这里是林间公用步道旁的支口，不是小卖铺门口。','visit0',
 '一转身就看见铁道与小屋，入口几乎没有遮掩。','先沿林间岩土路走约 61 米才遇到第一对钢轨。地面仍能走出主线。','第 5 集的寻找过程是参考；具体支口、里程和通往商店的两条路线是地图设计。')
grid(6,'在林子里找对入口','小卖铺先通普通村路，走到林间才分出隐径。没有把它画成一条通到轨道的捷径。',[
 ('hiddenside','公用步道侧看岔路','after'),('sidingH','石土路后出现库门和轨道','after'),
 ('tentbehind','从营地看开口，轨道在前方偏左','after'),('rill','一旁的小水面','after')],
 ['小卖铺往返 / 一路去、另一路回','模型线路：东侧到首段钢轨约 847 米、到洞口约 961 米；西侧到洞口约 759 米。','步行和跑步分别走约 1.72 公里，未通过传送或切换场景来接合。',
 '参考与补接','第 5 集约 07:43 至 07:56 可见轨道弯出画面，洞口和右侧帐篷分开。','约 09:35 的水边画面只作为环境依据。小水面放在当前位置是设计推断。','没有把鸟居、哪条沟或小卖铺认作唯一的原作入口。','可沿普通林间步道继续走；需要进旧轨区时，再从植被间转进去。'],
 'H 未加入新的挖掘或剧情机制。铁轨分支和洞湾、登船通路均保留。','隐径   /   空间关系')
pair(7,'进洞后不再沿铁轨直行','旧轨入口之后，洞内从规则隧道改为不等宽的暗色石隙。','visit41',
 '可见方形支架和直接伸向深处的钢轨。','收紧岩壁，步行线在石面之间通过；洞内比旧版更暗。','参考第 5、6 集的洞内窄处、灯光和出海方向。断面、照明和行走距离仍是模型安排。')
grid(8,'从洞里看见海湾','这里保留暗处的实机亮度，图册没有额外提亮。',[
 ('newlights','水边微光与石径','after'),('newbank','靠干侧继续走','after'),
 ('newexit','从石缝看向船','after'),('visit62','到跳板前','after')],
 ['林口、四条林间支路、洞口、船长室再回来','步行约 759 米，跑步约 755 米。两趟均无离地，也没有在中途换场景。','侧水和湿石只改变局部边缘，干侧保留行走宽度。',
 '这里不作为沿岸村路的第二个入口','原来沿海的堤路恰好从洞湾旁穿过，绕开了发现隐径的过程。','现在主岛路线在较早的位置转上坡，海湾必须从独立的洞内通路进入。','普通坡度下未找到从新坡脚直接上岸的路，不作穷尽所有玩法的保证。','试走时可对比洞口、干侧石阶和出口，看看是否仍有过分人工的地方。'],
 '旧的仓库和船长室室内沿用；本次没有重做船身。','岩洞   /   水边和海湾')
double(9,'这段环岛路已经撤下','保留 G 版的观察点以比较海岸。H 相同坐标已经不再有可供站立的堤路。','westbreaker',
 '沿崖一整段硬路和电杆，紧贴旧轨、洞口下方。','收回约 270 米旧堤路，移走六根电杆，陆地边缘回到崖、草和水。',
 '两图是固定比较机位。H 图不是在海上增加了可站立平台，也不代表可以下海。','before','fixed2')
grid(10,'环岛不用穿过洞湾','主岛绕行先沿土坡回到现有山路，再从果园侧接回保留的海岸。',[
 ('banktoe','从旧堤路端离开岸线','after'),('mossup','走上约 76 米的自然土坡','after'),
 ('forestpublic','接原有公用步道，不必进旧轨','after'),('coastresume','从果园边回到海岸','after')],
 ['主岛绕行，不是紧贴水线一整圈','替代段合计约 364 米，大部分复用原有步道。整圈实走正向约 3.262、反向约 3.261 公里。','新接段往返步行和跑步均约 802 米。林地、寺社和灯塔仍是各自的地点。',
 '启动后从哪里看','默认从码头进入。也可在启动脚本后加 -- --harbor=coastturn 看沿岸转弯。','校下坡用 pooldescent，旧轨营地用 railportal。按 M 看全岛步行线。','本版保留了原有房子、海湾和灯塔的体量，未统一放大。','建议先走一圈看村巷和岸线关系，再看下一阶段扩出的居民区和主岛西岬。'],
 '启动方法和逐项日志索引见 HIDDEN.md。上一版和线上版未改。','沿岸   /   返回主岛')
p.end()
