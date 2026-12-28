"""J. Read measured coordinates + actual Godot stills. PDF layout only; no excerpts of the series."""
import os,sys,json,math,csv
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetricsF,QPainterPath,QPolygonF
app=QApplication([])
P=Path(__file__).resolve().parents[2]
V=P/'assets/village';Q=P/'proof/hillside';F=Q/'measure'
def js(n,d=V):return json.loads((d/(n+'.json')).read_text())
def records(n):return js('hillside_'+n,P/'tests')
draft='--draft' in sys.argv
doc=Path('/tmp/bwhillJ/layout.pdf') if draft else Q/'鸟白岛_J版_校前中巷与山腰林径.pdf'
W,H=900,1280
q=QPdfWriter(str(doc));q.setCreator('Godot 4.4.1 / Bird White Island'); q.setTitle('鸟白岛 J  ·  校前中巷与山腰林径  /  桌面试玩')
q.setResolution(72);q.setPageSize(QPageSize(QSizeF(W,H),QPageSize.Unit.Point,'shore',QPageSize.SizeMatchPolicy.ExactMatch));q.setPageMargins(QMarginsF())
p=QPainter(q)
p.setRenderHint(QPainter.RenderHint.Antialiasing);p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
ink='#152f35';sea='#0c7165';dark='#274a4b';dim='#456461';loam='#984f2f';water='#dde7dc';mat='#edf1e7';bg='#faf9f2';twig='#cf6843';leaf='#80ad90';dust='#d8dcce';milk='#ffffff';need=[]
def block(x,y,w,h,color):p.fillRect(QRectF(x,y,w,h),QColor(color))
def pen(c,w=1.0):p.setPen(QPen(QColor(c),w,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
def label(x,y,t,size=21,c=ink,bold=False,w=810,center=False,family='Source Han Sans CN'):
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
  path=next((j for j in [Q/d/(n+'.png') for d in ('pilot7','pilot5','pilot','attic-before','before')] if j.exists()),Q/'after'/'branch.png')
 im=QImage(str(path))
 if im.isNull() or im.height()*16!=im.width()*9:need.append(('missing',str(path),im.width(),im.height()));return
 p.drawImage(QRectF(x,y,w,w*9/16),im)
def header(n,area,name,note):
 if n!=1:q.newPage()
 block(0,0,W,H,bg);block(44,38,11,11,sea)
 label(71,50,'鸟白岛   /   J     '+area,18,sea,True)
 label(766,50,str(n).zfill(2)+'    /    13',18,dim,True,w=101)
 label(42,104,name,36,ink,True,w=820)
 label(44,144,note,20,dim,w=815)
def foot(s):
 block(44,1215,812,1,'#bdcfc2');label(44,1251,s,17,dim,w=811)
def pair(n,area,title,sub,key,cap0,cap1,entry,src='before',src2='after',key2=None,pre0='I',pre1='J'):
 header(n,area,title,sub)
 for k,im,caption,tag,d in [(0,key,cap0,pre0,src),(1,key2 or key,cap1,pre1,src2)]:
  y=171+k*522
  image(im,44,y,812,d);label(44,y+491,tag,20,loam if k==0 else sea,True,w=98)
  label(91 if len(tag)<3 else 142,y+491,caption,19,ink,True,w=761 if len(tag)<3 else 714)
 foot(entry)
def ribbon(n,area,title,sub,items,notes,footline):
 header(n,area,title,sub)
 for j,(k,tag,name,note) in enumerate(items):
  y=178+j*278;image(k,44,y,463)
  block(532,y+6,26,3,leaf);label(532,y+46,tag,18,sea,True,w=319);label(532,y+96,name,25,ink,True,w=319)
  for i,t in enumerate(note):label(532,y+143+i*32,t,19,dim,w=322)
 block(44,1026,812,161,mat)
 for i,t in enumerate(notes):label(62,1065+i*42,t,19,ink if i==0 else dim,i==0,w=776)
 foot(footline)
def letters(n,title,sub,entries,tail):
 header(n,'证据摘记',title,sub)
 for i,(badge,head,t1,t2) in enumerate(entries):
  y=182+i*165
  block(44,y,5,104,leaf if i%2==0 else '#9bbcb4')
  label(63,y+18,badge,17,sea,True,w=780);label(63,y+55,head,23,ink,True,w=793)
  label(63,y+90,t1,18,dark,w=787);label(63,y+121,t2,18,dim,w=787)
 foot(tail)

header(1,'试玩指引   /   2026.12.28','沿校前的中巷往下走','这版先看两处断点：学校对面能不能顺坡下村，久岛鸥的支径能不能从林子里找到。')
image('high',44,174,812)
label(44,669,'校前上排  /  middlelane',22,sea,True)
label(44,706,'从两侧木屋间下行。走到短白栏处，顺坡转弯，低处再分往两组住宅。',20,ink)
block(44,741,812,126,ink)
label(64,783,'先打开下载目录中的文件夹，再在该文件夹里打开终端：',19,'#ddf0e8')
label(64,827,'Summer-Pockets-3D-P1-HillsideVillage-Preview',21,'#ffffff',True,w=730)
label(44,911,'bash visit-hillside.sh middlelane',23,sea,True)
label(44,952,'把最后一个词换成下面的起点即可。WASD 移动，鼠标转头，Shift 跑步，M 打开步行图。',18,dim)
for i,(loc,w) in enumerate([('bankfoot','巷底往回走，核对上坡和屋基'),('eastrow','新聚拢的林缘街屋与门前'),('slopepath','从田边开始爬坡找隐径'),('midfork','直接到半山岔口'),('capewood','从灯塔林入口往海边走'),('gateinside','从加藤家门内回望横巷')]):
 x=44+(i%2)*416;y=1003+(i//2)*72;label(x,y,loc,20,sea,True,w=395);label(x,y+30,w,18,dark,w=394)
foot('本地桌面独立试玩。原来的 run-summer-pockets.sh 仍从码头开场。图中画面均来自工程实机。')

pair(2,'校前住区   /   同角度','两栋木屋之间，原本只有一小块草坡','站在上排木屋之间，朝下方住区看。相机的水平位置和方向不变，高度跟着各自的地面。','stile',
 '旧屋角挡在前面，门前的小路走到草坡便失去方向。','屋角退让，巷道顺着地面往下，转角能看到村屋、护栏和海。','起点 middlelane   /   前行约 21 米到图中位置。旧侧路保留，不是这次复测的必经路。')
header(3,'校前住区   /   走法','一条中巷，接上三组民居','图按工程坐标绘制。深色是新下坡，橙色是继续进村的实走路线。小方块表示住宅中心。')
block(44,176,812,650,mat)
# Correct the diagram to equal X and Z scales; the long axis is village-facing.
def plot(pt):return 142+(pt[0]+324)*5.19,201+(-pt[-1]-163)*5.19
lots=js('settled')
for r in lots:
 if r['id'][:2] in ('Lo','Sc'):
  x,y=plot(r['anchor']); block(x-8,y-7,16,14,'#95aca1' if r['id'][:2]=='Lo' else '#b0b3a5')
for points in [r['points'] for r in js('school_alleys')]:
 pp=[plot(a) for a in points]
 if min(x for x,y in pp)>45 and max(x for x,y in pp)<846 and min(y for x,y in pp)>178 and max(y for x,y in pp)<816:line(pp,'#c6d3c8',3.1)
routes=records('school');start=records('pierschool')[3:5]
for rs in start:line(list(map(plot,rs[1])),'#689e94',5.)
for ix in (2,4):line(list(map(plot,routes[ix][1])),twig,5.6)
for ix in (0,1):line(list(map(plot,routes[ix][1])),sea,7.4)
for point,tag,off in [(start[0][1][0],'校门',(-80,5)),(routes[0][1][0],'上排 · 入口',(16,-10)),(routes[0][1][-1],'短白栏',(18,1)),(routes[1][1][-1],'巷底',(18,3)),(routes[2][1][-1],'西巷',(-73,3)),(routes[4][1][-1],'东巷',(18,6))]:
 a,b=plot(point);dot(a,b,10,milk);dot(a,b,6,ink);x,y=a+off[0],b+off[1]
 l=22*len(tag)+8;block(x-4,y-20,l,27,mat);label(x,y,tag,17,ink,True,w=l)
label(64,804,'14 户上排    /    21 户西侧    /    11 户东侧',17,dim,True,w=480)
line([(703,795),(806.8,795)],dark,2.6)
for x in (703,806.8):line([(x,790),(x,800)],dark,2.6)
label(732,778,'20 米',16,dark,True,w=92)
label(44,877,'从上排到巷底，水平路长约 79 米，下降约 16 米。',24,ink,True)
spine=js('hillside_paths')['middle'];station=[0.]
for a,b in zip(spine,spine[1:]):station.append(station[-1]+math.hypot(a[0]-b[0],a[2]-b[2]))
profile=[(79+s*739/station[-1],938+(20.40-v[1])*9.383) for s,v in zip(station,spine)]
line([(78,1091),(821,1091)],'#cfdbd2',2);line(profile,sea,4)
for i,s in [(0,'20.4 米'),(-1,'4.4 米')]:
 x,y=profile[i];dot(x,y,5.2,sea);label(x-23 if i==0 else x-49,y-14,s,17,ink,True,w=90)
label(44,1140,'落差主要在临空弯，墙边短段仍有坡度。低处接入两边住宅后，地面随原有宅地再起伏。',19,dark)
label(44,1176,'上图只画出本次重点走法。46 户门前另作逐门复走，不代表每一栋都有可进的室内。',18,dim)
foot('来源：J 版地形和住宅中心、角色连续走跑轨迹。线路和实际米数用于试玩，不是动画测量。')
ribbon(4,'校前住区   /   眼高检查','在屋基、转弯和岔口各停一次','从落点到坡脚都用同一名角色连走；下图为在这些位置另拍的定机位画面。',[
('cross','01    进巷','看屋基和巷宽',['左边是贴坡砌石，右边是木板屋。','门和电箱分开，排水口在路边。','保留真实勒脚，不把石层拉成整山。']),
('house59','02    过弯','看山坡怎样接上路',['中段取一个弯消化落差。','临空侧只有短白栏，内侧岩层','接回土坡，不把砖纹铺满外山。']),
('house113','03    下排','看下一段能不能走',['到脚下横巷后可以直接进住宅间。','屋前小台阶只上到各自门口。','另一侧偏东的住区也可沿巷走入。'])],
['反向走法  /  从 bankfoot 出发，沿上方短白栏的方向爬回上排。','上排出发，下到两边住宅再返回，步行约 467 米。下排反走一圈约 156 米。','校门通往泳池和村子的旧路仍在。护栏边能看见落差，不是把所有坡都抹平。'],
'走路和跑步均已测试。个别屋脚仍能看到斜截面，按现场高度复核过底部埋入土内。')

pair(5,'校前住区   /   窗口和地面','阁楼里能看见村子，走到坡下才能看清接缝','上图从原有阁楼窗口看向后排屋顶；下图站在坡脚仰看，检查护栏、岩面和下方斜巷。','endhouses',
 '泳池、屋顶和下方村屋仍有遮挡，单靠窗口不能确认路是否贯通。','从坡下能看见弯口的岩层和草坡。泳池菱纹挡墙仍在校道一侧。','校门出发可用 pooldescent。阁楼纵深仍有差别：泳池在游戏镜头里占比偏大。','attic-after','after','below','阁楼','坡下')

pair(6,'村界   /   同角度','把林边散户收进原有住区','搬的是林缘 7 栋普通住宅，不动西村先前那 8 栋，也不挪动学校、小卖部等地标。','eastentry',
 '巷子只在一侧有连续住户，另一侧空到下个路口。','这里补进 3 户。另 4 户成对靠近原聚落，空出来的外围还给土坡和树林。','起点 eastrow、twolots  /  连同街对面和邻近房子，19 户分开配了板墙、窗框、侧檐和瓦色。')

pair(7,'久岛鸥   /   同角度','从上山的路边，找到岔进去的土径','站在 midfork。先看树下那抹棕色，不必沿着一条孤立的铁路从头走。','branch',
 '低矮草团和断坡挡住视线，前方不容易找到可走的路。','林间支径贴坡走约 38 米，再并入旧的石土路。原来的村边入口没有封掉。','从 slopepath 出发，先过田边、进林上坡，再到这个岔口。这处接法是为试玩设计的。')
ribbon(8,'久岛鸥   /   顺序','先经过凸面镜，再走到铁路','两条来路汇合之后才见凸面镜。没有把鸟居、灯塔和矿道接成一条假想的直路。',[
('sharedmirror','01    共用的弯口','还看不见轨道',['把原来只在村口出现的镜杆移到','两条走法都会经过的位置，','再往山林深处走。']),
('shedyard','02    到小库','旧轨从这里开始',['先是土路和碎石。过坡顶以后，','双门小库在左，旧轨从树下出现。','前方另有真正的岔轨。']),
('w_camp','03    洞外营地','转弯才看见洞口',['两顶帐篷在右，入口有岩层、','树根和碎石。洞内还有转折，','主岛环行路不从洞湾下面穿过。'])],
['从田边、半山支径、旧轨、洞口、跳板到船长室，往返实走约 880 米。','从码头出发串到同一条线，往返约 1.41 公里。旧村路和小卖部两向另测。','第 5 集能限制地标出现顺序，不能把剪辑时长当成公里数。洞湾物理位置仍是设计。'],
'起点 slopepath、midfork、railmirror   /   近路为游览动线，不代表动画角色走过同一条支路。')

pair(9,'紬线林地   /   同角度','从原路侧面走进森林','这是岬角林地，不是久岛鸥旧轨附近。地面仍可横穿，视野不靠把路越铺越宽。','westglade',
 '走到这处草坡时，低处的树叶挡住了整个视野。','避开近眼的叶片，把树冠留在上层。能在林下横向走动，看到林坡的起伏。','起点 firgrove、eastfern   /   另可从 inlandfan 在内陆坡面自由横越，不必踩着土路走。')

ribbon(10,'紬线林地   /   转弯','白色灯室从树冠上方出现','沿岬角树林走到边缘。旧转角不强制看见灯塔，继续向前几步，视野才打开。',[
('c_forestheart','01    林子里','先有树影',['树干之间留出走路的位置。','海会从边缘露出一些，','这里还看不到整座塔。']),
('tipstep4','02    旧弯再走约 3 米','从林梢找塔尖',['不用砍一排树。转过旧弯，','越过浅草的开口，朝海的方向','略微抬头看。']),
('c_forestbeyond','03    出林','看清灯室和塔身',['灯塔仍在原来岬角上。','较低的树冠遮住塔脚，','进塔走原来的小路。'])],
['从 capewood 起步看这一段。中间是可走的草地，不是新铺出一条观光道。','额外检查了内陆和岬角 4 条横穿路线，另从新隐径两侧走回旧路。','人工对照第 7、9 集的层次，塔第一次露出的精确位置仍取决于转头方向。'],
'这里展示三个现场观察角，取景方向会改变，不是无剪辑录像。不能据此认定神社直接连旧轨。')

pair(11,'加藤家   /   反向看','门前仍是巷子，主路没有止于院门','院落连同土藏向林坡内侧移 6 米，石垣和邻屋一起收拢。朝向沿用现有门面。','e_gatewalk',
 '从横巷看过去，右侧是格门，路面继续往前，路边仍有排水沟。','反向从门里看，近处是邻屋、木板面和短网。门外留了通行和转弯的空间。','起点 gateinside、lastbend  /  6 米是工程落位，动画没有给出这栋房子的地图坐标。','after','after','e_inside','沿街','门内')
pair(12,'加藤家   /   宅后','从门外的横巷走进后方林坡','原来一条约 95 米的长带把后方地形切开。这次只保留贴近住户的约 12 米硬面。','e_through',
 '邻宅边的路口过渡到土色。既没有强制往下走，也没有封死林间去路。','站在原来的长带中段回看，脚下已是连续草坡。仍能离开街巷往树林里走。','起点 ridgewest   /   本次改了落位、门外和屋后，未把原房间的完整平面或侧翼当作已重建。','after','after','retired','巷尾','林脊')
letters(13,'哪几段有画面依据，哪几段是试玩补接','原片用来核对方向、遮挡和出现顺序。以下只列空间信息，时间按本机片源。',[
('学校    /    03 · 16:21     18 · 06:50     24 · 14:00–14:16','校门与泳池从两边看会换侧','从门外看，池网和小白屋在左侧高台；从校内往外看，池网在右。','第 3 集 14:49 是另一段带白栏的路，不能据此推断它直接通到校门。中巷为试玩补接。'),
('聚落    /    03 · 07:37     19 · 09:52     24 · 21:40','有的坡巷接横路，有的住户隔着水沟','可复认的线索是菱形挡墙、铁网、阶差、沟上的短板桥，不是隔几个镜头就算相邻。','本版聚拢的是普通住宅；不把每栋屋子的朝向、数量或门牌说成动画设定。'),
('山林    /    05 · 03:19–05:36、07:53     06 · 01:32–02:20','进山、见轨、到营地，再进洞','弯口镜杆、双门小库、林中岔轨、露岩洞口和贴岩窄道是可对照的局部线索。','林坡上哪儿分岔、石路确切长度、洞内各段距离未连续交代。没有从湾下补环岛路。'),
('岬角    /    07 · 05:34     09 · 09:09     17 · 12:52','从树梢看灯塔，不等于一条路通到旧轨','鸟居、树冠和远塔能限定视线；林间坡路能看到泥土、草和露根。','不同集的转场不能证明这两处树林一定相通，试走时把两边分别检查。'),
('宅门    /    01 · 04:05     18 · 12:45     24 · 13:55     25 · 04:23     26 · 21:14','横向看见门、木墙、石垣和灯，屋后只见树影','第 1 集 05:42 的客间开口下有木围挡；第 8 集 14:25 可复核房间，不足以补全宅后。','第 26 集可复核土藏外观，未见一镜从院墙跨到长脊。没有拍到，不等于山里没有小路。'),
('依据和边界    /    本机静音抽样与 Godot 桌面复走','26 集都建立了画面索引，不是逐帧审片','8,142 张关键帧索引，另抽样 727 张；简繁字幕只用来找段落。图册没有收录正片。','步行、跑步是端到端的物理测试。照片另按站位拍摄，不用截图替代路线记录。')],
'逐条依据见同目录 index.md、relations.csv 与 measure/kato_*.json；实走明细见 measure/routes.json。')
p.end()
if need: print(need);sys.exit(1)
print(doc,round(doc.stat().st_size/1024/1024,2),'MiB')
