"""I | Same-XZ, same-heading, standing-height comparison, all original renders."""
from pathlib import Path
import os,json,re,sys,math
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetrics,QPainterPath
app=QApplication([])
D=Path(__file__).resolve().parents[1]
b=D/'proof/breathing'
prior=D.parent/'Summer-Pockets-3D-P1-HiddenPass-Preview'
q=QPdfWriter(str(b/'西村八户与果园岬_I版实机对照.pdf'))
q.setCreator('Godot 4.4.1 | Bird White Island | I')
q.setTitle('鸟白岛 I ｜ 西村八户与果园岬')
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
def header(n,title,sub,tag='西村与海岸   /   同机位实景'):
 if n>1:q.newPage()
 rect(0,0,900,1310,paper);rect(0,0,900,8,aqua)
 tx(40,45,'鸟白岛    /    I      '+tag,17,aqua,True);tx(783,45,'%02d  /  12'%n,17,slate,True)
 tx(40,101,title,37,ink,True);tx(40,141,sub,20,dim)
def footer(t):
 rect(40,1241,820,1,'#b8c8bd')
 tx(40,1276,t,17,dim)
def pair(n,title,sub,name,old,new,ft):
 header(n,title,sub)
 pic(name,40,166,820,'before');tx(40,660,'H   /   '+old,20,umber,True)
 pic(name,40,685,820);tx(40,1181,'I   /   '+new,20,aqua,True)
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

def large(n,title,subtitle,name,body,foot,tag):
 header(n,title,subtitle,tag)
 im=QImage(str(b/name));assert not im.isNull()
 w=min(820.,537.*im.width()/im.height());h=w*im.height()/im.width()
 p.drawImage(QRectF((900-w)*.5,166+(537-h)*.5,w,h),im)
 rect(40,728,820,162,pale)
 tx(60,771,body[0],23,ink,True,773)
 tx(60,816,body[1],19,dim,False,773);tx(60,858,body[2],19,dim,False,773)
 tx(40,953,body[3],24,ink,True)
 for i in range(4,9):tx(40,1002+44*(i-4),body[i],19,dim)
 footer(foot)
def compare(n,title,sub,key,old,new,ft,oldsrc='before',newsrc='tuning'):
 header(n,title,sub,'同机位   /   H 至 I')
 pic(key,40,166,820,oldsrc);tx(40,660,'H   /   '+old,20,umber,True)
 pic(key,40,685,820,newsrc);tx(40,1181,'I    /   '+new,20,aqua,True)
 footer(ft)
large(1,'先在巷口站一会儿，再去岬角','西村一段先排住户，再从村边走到新增长的海岸。这次没有放大人物和房屋。','map.png',
 ['M 键步行图  /  在木屋巷附近多一张八户入口图','黄线为主岛绕行。缩略图里，暖色支巷通到门前，蓝绿色两户共用一条巷口。','地图沿用项目方向：右边通果园，左边往林间。红点是当前站位，并非任务提示。',
 '建议这样试玩','01    从 hamletlook 进村。先沿街看瓦檐和户间退让，再转进两户共用的窄巷。','02    靠近门前按 M，顺着小图找其余住户。出巷沿原路往西，经过林口与果园。','03    到旧白堤转弯处，不沿堤走，进土路。穿过果树，走到草岬看海。','04    离开浅浅的步痕，在海松旁回望村子；从沿海一侧绕回原来的堤路。','05    想直接看地形可从 capefield 或 capecrest 启动。两处不需要靠传送才能抵达。'],
 '独立版本 · H 继续保留。实机帧与几何测量来自 Godot 工程，不是动画坐标。','主岛西部   /   步行图')
large(2,'八户不是八个散点','同一组宅地，缩小的是它们沿主街分布的跨度，不是屋子。','settlement/estate_plan.png',
 ['住宅中心沿 X 方向跨度：65.00 → 31.19 米','同尺度上图是调整前后，下图放大新布局。两户转身相对，巷口共用，门仍错开。','八栋房子没有统一缩小。既有主街中心线保持，其他 17 户和办事处未挪动。',
 '借鉴了什么','男木岛的参考是把家门和坡巷聚在一起、让山地退到村后，不是复制当地坐标。','一层、两层和侧向住宅保留各自门轴，巷道由房前空地决定，没在房后另劈近路。','原来分散到了村外的住宅移入同组，外缘保留可进入的草地，不用栅栏封住。','地坪只校正 15 个高度，最大改动约 9.8 厘米。位置来自本地规划，不是原作逐户定位。','细平面和逐户净距见同目录 settlement/estate_plan.png 与 eight.csv。'],
 '加藤家、鸣濑家、海堤小卖铺不在这次八户重排中。','村落   /   同尺度平面')
compare(3,'原先这边只看见草坡','同一横向视角，站在原有居民路中间，望向两户之间。','shared',
 '前方是松散草坡和远处零星屋子，门与日常经过的路没有明确关系。',
 '两家相向，沿共巷走几米后左右各有入口；尽头是山坡，不再硬接一条穿山路。',
 '相同 XZ、朝向和视角，镜头距玩家实际脚下 1.65 米。')
compare(4,'主街宽度没变，街景变了','从村东回头。坡地上的屋群由主巷串起来，后面仍能看见树林和天空。','village',
 '左边几户排成一列，右侧屋子还很远。',
 '高低檐口交错，木板、灰瓦和灰白抹墙有各自颜色和分缝。原有通路没有封死。',
 '八户只重排位置、微调朝向和表面细节；没有增设碰撞墙，也不代表能进每间屋。')
grid(5,'站在门前看材质','四个视角均为改动后的实机画面，未加入动画画面或角色。',[
 ('yardL','同一条巷的左侧：窄檐、深色板墙','tuning'),('yardR','右侧：浅色墙面、深窗框和石脚','tuning'),
 ('row','村口回望，较高一侧不遮住街道','tuning'),('last','住区结束，街道继续通往林边','tuning')],
 ['门前空间按实际角色重验','八户原房体和碰撞尺寸不变；为不同外墙、板门、窗托和侧帘分别配色。','按角色半径 29 厘米检查入口。摆件不挡路，不能拿房檐窄缝算作有效支路。',
 '从公共主巷走到每一户','普通步速和跑步均从西村原岔口出发，逐户走到门前，再回到巷中。','完整街区另走 25 户与办事处，未用任何中途传送。','通行测试验证的是接近入口，不代表室内有内容或门能开启。','想从共巷直接看这组立面，可用 eightdoors 起点。'],
 '图上站位固定；是否能走由独立玩家移动记录验证。','村落   /   立面与进出')
large(6,'扩的是主岛边界，不是把路画长','三栏同一比例。左为 H 原岸，中央为 I 新海岸，右为坡度与连通性。','west_headland_comparison.png',
 ['净增干陆 4,018 平方米；约 3,248 平方米连通原果园','面积按真实三角面在水平面的投影计量，不把陡坡表面积、重叠面或水下网格算作可走地。','连通面积要求坡度低于 32°，且共享可通行的干边，不把仅顶点相碰算作相通。',
 '旧海堤仍能下到海边','新肩坡从原果园向海展开，原有海堤、环路和旧滩底保留。','上图曲线是试走轨迹，不代表四条路都在地面上铺设。实际只在果园侧留下较浅磨痕。','实地取六条横断面，草岬连续缓坡宽约 34 至 56 米。最高点约 13.48 米。','岬地与洞湾之间仍有海水，没有搭桥、堤路或从新地形直通海盗船。','这是原创扩岛试验。不把男木岛、直岛和女木岛的取景点套进一个虚构坐标系。'],
 '地形图原尺寸见 west_headland_comparison.png。说明与逐截面宽度见 west_sections.csv。','主岛   /   边界和面积')
compare(7,'在旧海堤上，看见新的海岸','同一位置朝原来的水面看。原路和沿岸白色护栏均保留。','coastwide',
 '环路外只有水面，沿岸很快进入下一处景点。',
 '白堤外多出一片能走进去的果坡和草岬，外侧仍有连续的海面。',
 '这是沿原主岛新生的岬地，不是另加一座岛。','before','after')
compare(8,'原来的海边入口仍在','从原果园附近往南看。靠近水的留白是旧滩口，不在这里建墙或添楼。','oldbeach',
 '岸外是海，远处可见旧洞湾侧边。',
 '近处仍可到砂岸；水对面的坡经右侧陆地接回，须走原来的草坡入口。',
 '本地模型的地形、朝向和行走距离属于设计选择。','before','after')
grid(9,'离开土路之后，草地仍然能走','没有用路旁碰撞把玩家锁在几米宽的走廊里。',[
 ('orchard_climb','果树成组，不在路上排长队','after'),('orchard_near','低矮柑树和撑枝木脚','after'),
 ('pine_windows','西侧海松之间看水面','after'),('open_south','转过最高处，草坡向海下降','after')],
 ['新增长的地面留给探索，不用道路填满','果坡上有 15 株青柑、7 株海松以及局部低草和岩石。草岬最高处和南端刻意留空。','树干按地面位置安置，小径的磨痕渐淡，另外两面是能直接走过去的草地。',
 '实际自由走了多远','沿草岬分别从两侧回到果园，再横穿高处，最后刻意偏离四条测试线。','约 105 米的实走同时离开全部四线 3 米以上，最远约 11.65 米。','这些是专门的离径试走路线，不是把它们再做成四条新路。','果树和海松为自行建模的环境设计；未把果园物种或具体分布称作原作内容。'],
 '旧堤去海边走缓侧，沿实际地面下降约 18 米后再上来；不是 18 米垂直高差。','主岛   /   横穿与回游')
compare(10,'从田地回望泳池下方的房子','没有用树遮住原本的长直坡面。靠田地的两翼铺开，临路一侧保留真实高差。','eastrow',
 '厚石基和穿墙叶子已移除，剩下一面整齐陡直、近似平板的土坡。',
 '把坡面拆成自然的岩肩、凹面和坡脚。在门前、原环路和屋基之间逐段过渡。',
 '418 个有效剖面的平均水平展开约 3.21 → 4.16 米；最窄处仍非常陡。','Hschool','tuning')
grid(11,'有的高差不能靠贴图消掉','下方两张暂时隐藏房子与树，只看真地形；不是实际游玩的常见景象。',[
 ('footLo11','从环路边抬头看屋脚','tuning'),('eastBankFan','侧身经过向外展开的坡脚','tuning'),
 ('eastrow','裸坡诊断：田边回看','bare'),('footLo13','裸坡诊断：最窄处下方','bare')],
 ['为什么这面坡不能全改成缓坡','最窄一户的屋角到原路边只余约 1.9 米，模型高差约 12.4 米。','本次保留房基和道路标高。因此正中依然会有一小段陡岩，而非开阔草坡。',
 '这里还有明确的取舍','本轮没有挪走临边住户，没有用砖面包坡，也没有在前面种树挡镜头。','校下 46 户门口连续往返约 1,637 米，31,713 帧无离地；落在陡壁上的位置不算路。','若还嫌压迫，应退让最靠边的宅地或调整成组坡地，不能只修一层表皮。','坡面显示与碰撞共用同一地形。缝合边缘、树根与旧门阶也另有模拟检查。'],
 '东侧岩坡静态测量见 eastbank/verified.log。这里不是对所有地形都没有陡坡的承诺。','检查   /   正常和去遮挡')
grid(12,'从村里走出去，也能走回来','这是一个可以完整往返的主岛局部扩建版，不是全岛同比例扩张。',[
 ('cross','从共巷回看主街','tuning'),('orchard','旧海堤和果园入口分开','after'),
 ('orchardback','从草岬往回看村林和海岸','after'),('pine_inlet','东侧水道与洞湾外崖保持分离','after')],
 ['一次进场，把八户和新陆地连起来','从村口走 8 户，折返公巷、穿过田间，回游东西两侧、离径横穿，下旧滩再回村。','实走累计步行约 1,406 米、跑步约 1,411 米。包含多次回游，不是村口到海边的距离。',
 '本轮没有做的事','没有等比放大全岛，没有把学校和水库、紬的森林和旧轨认作动画中确定的相邻地点。','没有改动正式工程、较早的试玩版，也没有更新 GitHub 或线上网站。','双击项目文件夹中的“试玩-I-西村木屋巷”或执行 bash visit-west.sh。','需要回到码头时，仍用 bash run-summer-pockets.sh。按 M 可随时核对位置。'],
 '模型实走指标与触发命令见 BREATHING.md 及 proof/breathing/tests.log。','交付   /   试玩边界')
p.end()
