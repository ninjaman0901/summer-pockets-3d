"""L. Read measured coordinates + actual Godot stills. PDF layout only; no excerpts of the series."""
import os,sys,json,math,csv
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetricsF,QPainterPath,QPolygonF
app=QApplication([])
P=Path(__file__).resolve().parents[2]
V=P/'assets/village';Q=P/'proof/torii';F=Q/'measure'
def js(n,d=V):return json.loads((d/(n+'.json')).read_text())
def records(n):return js('hillside_'+n,P/'tests')
draft=False
ao='--ao' in sys.argv
count=5 if ao else 9
doc=Q/('空门苍_山路跨集核对.pdf' if ao else 'L版_推箱长街与两端坡地.pdf')
W,H=900,1280
q=QPdfWriter(str(doc));q.setCreator('Godot 4.4.1 / Bird White Island'); q.setTitle(doc.stem)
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
 if not ao:im=im.scaledToWidth(1216 if w>700 else 720,Qt.TransformationMode.SmoothTransformation)
 p.drawImage(QRectF(x,y,w,w*9/16),im)
def header(n,area,name,note):
 if n!=1:q.newPage()
 block(0,0,W,H,bg);block(44,38,11,11,sea)
 label(71,50,('鸟白岛   /   空门苍     ' if ao else '鸟白岛   /   L     ')+area,18,sea,True)
 label(766,50,str(n).zfill(2)+'    /    '+str(count).zfill(2),18,dim,True,w=101)
 label(42,104,name,36,ink,True,w=820)
 label(44,144,note,20,dim,w=815)
def foot(s):
 block(44,1215,812,1,'#bdcfc2');label(44,1251,s,17,dim,w=811)
def pair(n,area,title,sub,key,cap0,cap1,entry,src='before',src2='after',key2=None,pre0='K',pre1='L'):
 header(n,area,title,sub)
 for k,im,caption,tag,d in [(0,key,cap0,pre0,src),(1,key2 or key,cap1,pre1,src2)]:
  y=171+k*522
  image(im,44,y,812,d);label(44,y+491,tag,20,loam if k==0 else sea,True,w=98)
  label(91 if len(tag)<3 else 142,y+491,caption,19,ink,True,w=761 if len(tag)<3 else 714)
 foot(entry)
def finish():
 p.end()
 if need:raise RuntimeError(need)
 print(doc,doc.stat().st_size)
def grid(n,area,title,sub,items,notes,footer,src='ao'):
 header(n,area,title,sub)
 for j,(name,cap) in enumerate(items):
  x=44+(j%2)*414;y=174+(j//2)*287
  if isinstance(name,tuple):d,name=name
  else:d=src
  image(name,x,y,398,d)
  label(x,y+254,cap,18,ink,True,w=396)
 for j,(a,b,c) in enumerate(notes):
  y=754+j*146
  block(44,y,812,129,mat if j!=2 else water)
  label(62,y+33,a,20,sea,True,w=776)
  label(62,y+70,b,20,ink,w=771)
  label(62,y+103,c,20,ink,w=771)
 foot(footer)
def stop(x,y,t,n,branch=False):
 col=loam if branch else sea
 dot(x,y,18,bg);dot(x,y,12,col)
 label(x,y+5,str(n),15,milk,True,w=35,center=True)
 label(x,y+43,t,18,ink,True,w=220,center=True)
if ao:
 header(1,'跨集核对     /     01–26 集线索','不是沿山脊一直走到树下','同一个路口，能直走，也能跟着蝴蝶钻进树林。这是两次镜头最有用的差别。')
 image('ao188',44,176,812,'ao')
 label(44,666,'现有试玩画面',19,loam,True,w=162)
 label(198,666,'沿着裸露山脊走，远处已见树和海。当前模型没做出这次转折。',19,ink,w=655)
 block(44,690,812,314,mat)
 label(64,730,'按镜头先后画的路线关系，非平面坐标',19,dim,True)
 line([(120,801),(344,801),(505,801),(610,779),(701,779)],'#98ada4',8)
 line([(344,801),(389,821),(439,889),(507,922),(710,922)],'#b4855e',7)
 for x,y,t,k,br in [(120,801,'村上灰路',1,False),(344,801,'裸根与草丛',2,False),(701,779,'继续沿山弯行',3,False),(507,922,'穿林上土坡',4,True),(710,922,'草地、石龛与树',5,True)]:stop(x,y,t,k,br)
 label(545,744,'第 20 集  ·  直走',17,sea,True,w=260)
 label(84,939,'第 17 集  ·  转入林中',18,loam,True)
 label(44,1054,'本册只核画面，不算苍线已经改好',23,sea,True)
 label(44,1097,'连续回看第 11–14 集相关段落，另核第 17、20、25、26 集等回访镜头。',20,ink)
 label(44,1131,'剧中多次剪接，不能用时长推算实际路长，也不能认定土径通往灯塔或旧轨。',20,ink)
 label(44,1165,'下文实景为现有 3D 试玩版；时码从挂载的动画正片起算。',20,dim)
 foot('研究记录    /    图中为游戏实机与关系示意，不含动画帧。房屋、人物与大树的尺寸不能由镜头反推。')
 grid(2,'入山     /     两次走法','同一路口，先看谁没有拐弯','入口旁有根、碎石和斜树干；灰路绕行，不应该把每个人都送去神木。',[
 ('ao000','现状  ·  登山口一开始就是土路'),('ao025','约 25 米  ·  右侧现为鸥线分支'),('ao035','约 35 米  ·  主径顺坡上行'),('ao060','约 60 米  ·  地标集中在路边')],[
 ('第 12 集  09:39–09:43、12:42、13:15','夜谈附近的灰色窄路是沿山走的。一个方向是高起的林子，另一侧能看见电杆、','下方瓦屋和蓝色水面。不是从第一步就钻进森林。'),
 ('第 17 集  12:39–13:18  ／  第 20 集  19:41–20:07','电杆、低路缘、裸根土径和转头的机位对应。第 17 集跟进林中，爬坡后才见天光；','第 20 集转身继续走，身旁是覆绿石坎和窄边沟，前方灰路右弯。'),
 ('修改时要保留的选择','先让普通灰路有自己的去向，再做能错过的土径。两个方向都需亲自走一遍。','这不是现有鸥线岔口的定位依据；侧拍也不足以定出准确角度。')], '实机距离沿现有 MountainTrail 的水平投影计算，不代表原作的米数。')
 grid(3,'林下     /     留出纵深','路可以窄，森林不能只有一条路','重点不是把路面铺宽，而是让玩家能在树干之间斜着走一小段，再回到弯径。',[
 ('ao095','约 95 米  ·  很早就看到屋角和整片天'),('ao113','约 113 米  ·  内弯旁仍有山肩'),('ao145','约 145 米  ·  一侧已完全敞开'),('ao153','约 153 米  ·  边缘树列跟着路走')],[
 ('第 11 集  20:30–22:04  ／  第 13 集  14:26–14:42','从和室隔树望见半山一点灯光，画面才切入林中。手电先扫过草蕨，再隔灌木见灯。','它能确定视线和遮挡，不能证明加藤家门前有一条直路通到这里。'),
 ('第 12 集  18:20–18:36  ／  第 13 集  04:49–04:58、18:26–19:14','同一镜头里人物能斜穿灌丛间隙；转到另一段，树干之间短暂漏出亮海。','林间要有不规则空地和后排树干，不是一整侧都做成敞开的观景平台。'),
 ('第 14 集  14:34–15:36、16:51–17:08','高草与弯径后，羽依里认出是第一次遇见苍执行使命的附近，之后又走过密林。','这一段把初见区和前往神木的方向串起来，但最后仍有叠化，不能定距离。')], '边缘遇险的岩台另看第 12 集 08:15–09:09 与第 13 集 20:14–20:28，不把它设成必经路。')
 grid(4,'终点     /     神木草场','应该先走出树林，再看见整片草地','目前窄山脊延续到树脚。原片里，围住草地的是远处连续的林缘。',[
 ('ao168','现状  ·  直路夹在两列树之间'),('ao188','现状  ·  朝前早早看到树和海'),('ao195','现状  ·  路几乎伸到树脚'),('ao201','现状  ·  龛内现为五尊，背后是海')],[
 ('第 25 集  09:32–10:08  ／  第 17 集  13:00–13:21','村落海湾的全景先切走，随后是树缝透亮、踏出灌木、横越草场、看到独树。','俯拍中入口、石龛正面、树近乎对齐；草场横向远宽于树冠，不机械换算成米。'),
 ('第 12 集  15:31–16:10  ／  第 14 集  17:03–17:08、21:37–21:46','低分杈、圆树冠、微隆起的绿丘和树脚小龛日夜都能对上。第 14 集末日景以绿叶为主。','第 25 集 10:46 和第 26 集 00:55 的特写可核：两根石柱、一块厚盖、三尊小石像。'),
 ('适合的改动顺序','先做不规则的大草地，调整入口和林缘，再让土径在草地前自然淡掉；最后修龛和树。','后段白花场景另有转白过渡，不把常态草地做成蒲公英田。')], '待验收：从入口看不到整棵树；出林可横穿草场；转身能认出回去的窄缺口。')
 header(5,'地形     /     怎样避免误接','先把重要的树分开','这张俯视图只读现有模型：神木在狭长突起上。它不是剧中地点坐标。')
 image('aerialGrove',44,174,812,'ao')
 label(44,667,'现有模型    林道从田缘以上进入，水平长约 206 米，累计起终点高差约 32 米。',19,ink,True)
 for i,(title,t1,t2) in enumerate([
 ('靠海打盹的树，不是神木','第 1 集 16:07–17:45、18 集 07:54–07:58：灰路、海和路边树彼此相邻。','第 14 集 13:33 后绕行经过这里，不等于从这棵树能直接到石龛。'),
 ('铁皮屋、山泉和旧铁轨各有自己的证据','第 2 集 07:56–08:19 通向球房；第 23 集 13:26–13:35 只见岩石间出水。','这些镜头都没拍到神木入口。小库、凸面镜和旧轨也不是苍线岔口的路标。'),
 ('目前只评估，不挪动地标','试玩版只用原有登山口和山顶大树做实景回读，没有把鸥线或灯塔林当作苍线成果。','后续若施工，建议先测灰路直行、隐径进入与原两条支路，再复查林内遮挡。')]):
  y=704+i*163;block(44,y,812,149,mat if i<2 else water)
  label(64,y+40,title,21,sea,True,w=772)
  label(64,y+81,t1,20,ink,w=772)
  label(64,y+116,t2,20,ink,w=772)
 foot('复看  /  M 地图选「林道登山口」与「山顶大树」。取证时码详见同目录两份苍线笔记。')
 finish();sys.exit(0)

pair(1,'推箱长街   /   出发','先看右手的屋顶，再沿栏杆走',
'第 3 集 08:25–31。面朝前进方向，左侧临海；右侧先是木楼，再是浅色二层屋。',
'approach','右侧首户低屋檐压住主屋，几幢屋顶挤成一排。','棕木楼有独立山墙、上窗和低翼。第二户退后，雨户下带窄栏。',
'试玩  /  visit-lane.sh 默认起点 lane  ·  各页均为游戏内画面。K、L 对照保持同一机位。')
grid(2,'推箱长街   /   沿街屋型','一条巷子里有高有低',
'第 3 集 09:14–25、09:45–49 回望来路，沿街木屋换到画面左边，双圆镜在右。',
[(('sidesL','timber'),'竖板山墙，门前伸出单坡檐'),(('sidesL','white'),'浅墙收角，雨户配细栏'),(('sidesL','terrace'),'低瓦廊前伸，后面叠一座木楼'),(('sidesL','rest'),'白色平顶露台，前接木披屋')],
[('主屋、门廊和屋顶分开建','改了屋身的宽窄、进深、退距、屋顶坡向和外廊。','门边留出走道和短院墙，立面高低不只靠换颜色区分。'),
 ('哪些房子不应抬高','镜头能确认首两户有二层轮廓，往后却有好几段低檐。','不是所有房子都加一层；有些只是主屋前伸出来的檐。'),
 ('沿街墙内的界线','朝向和前后层次取自画面。门牌、各户尺寸和遮住的背面是试玩设计。','本次只重排这一段外观和院界，不新增可进入的室内。')],
'试玩  /  mirror 在双圆镜边。转身看一遍来路，再顺着路继续走到滑坡口。')
pair(3,'巷口   /   右侧小岔路','鸟居只跨右支',
'第 3 集 09:37–44。左边浅色砌墙和绿铁皮小屋，右边深色墙、木檐，夹着一条上坡窄巷。',
'alleyclose','两墙之间看得到白色鸟居，远处却是一截空亮的断口。','深处有树和院界。右转进鸟居，左支不穿门，也能往前走。',
'试玩  /  alley  ·  此处不是把第 1 集参道搬过来。动画没有确认两个路口相通。','sidesK','sidesL')
pair(4,'岔路   /   没有穿门的那一支','沿屋背绕回街上',
'同一站位朝屋背看。动画只拍到两条路分开，没拍到后面通向哪里。',
'archright','尽头横着围墙，树叶成团悬在墙边，视线和通道都被堵住。','沿原有高差留一条土巷。贴着右边的低墙走，经过屋后再转回街上。',
'试玩  /  lanerear  ·  这段短回巷是为住户和步行补的连接，不是动画确认的去向。')
grid(5,'岔路   /   院界与树根','门后有落脚处，旁边的路有出口',
'穿门和不穿门是两个选择。前者到树下小院，后者沿着屋后走，回到后面一户的门边。',
[(('localL','forkchoice'),'右支穿白门，左支贴墙走'),(('localL','bencheye'),'门内低墙和木凳，脚下为泥地'),(('localL','returncourtyard'),'外侧有土坡和树干承接'),(('localL','inward'),'从长街回看另一头的出口')],
[('哪些是补的','小院、木凳和回巷是试玩安排。镜头没有拍到一座完整神社，','这里就不凭空加正殿，也不把后面的树林拉成第二条长街。'),
 ('叶团和树根分开查','清理旧的 83 组遮挡用叶片，其中 33 组原来整团离地。','坡面按真实地高重种；栏下垂枝改从挡墙处生出，屋后留出树干。'),
 ('从两边都走一遍','穿过白门走到院边再退回；不穿门沿土路回长街，反方向再走一次。','站在矮墙前能看到屋侧和外坡，不再有贴脸的叶团挡住去向。')],
'试玩  /  alley 看两条支巷，lanerear 看后侧。门里小院止于低墙，没有开往林地的通路。')
pair(6,'滑坡   /   从下面回看','站到坡下，抬头看坡口',
'第 3 集 09:55–10:00、10:12–16。棕木二层的窗栏一窄一宽，右侧是有网的斜纹挡墙。',
'slopeback','先前整栋木屋横在坡口，低翼和上窗连成同一层。','上层分成两组栏窗，左侧低屋往前伸，右后方另起白色露台。',
'试玩  /  uphill  ·  保留挡墙上的斜纹。真实挡墙和长街两端的自然土坡要分别处理。','sidesK','sidesL')
pair(7,'长街东端   /   小卖铺后巷岔路','把山坡上的砖纹去掉',
'右侧近山原来有竖向硬缝，坡面上出现砌块纹。转角处泥土还盖住了几段水泥路。',
'eastup','朝坡上看，山头像两片拼起的硬壳。右手岔口有一条斜凸起的路唇。','山坡接成连续的草地、土和裸岩。低处两条通路重新收边，路口保持畅通。',
'试玩  /  eastbank  ·  右支通小卖铺背巷，不是店门。保留现有通路的接法，并非正片测绘。')
grid(8,'两端和临海弯道   /   地形','走出最后一户，硬路慢慢收掉',
'西、东两端都能下到主岛海边。真正的滑坡在中间另行向海，不把三处路口混作一处。',
[(('before','westup'),'K   西端的整段浅色硬路'),(('after','westup'),'L   住区外过渡为坡地土径'),(('before','curved'),'K   右侧岩块有生硬的折面'),(('after','curved'),'L   内弯接岩坡，外弯保留护栏')],
[('为什么保留两头','西端约 87 米，东端约 88 米，都是原来的临海出入口。东端还接店后。','保留实际去向，把没有住户的路段退成土径，不另开一条后山硬路。'),
 ('右边山脚和地面','原东侧岔口有约 16 厘米的土层露在路上。这次同时修改地面和路缘，','不靠一层新贴图遮住。上页三处抽测点的泥土都已低于路面。'),
 ('滑向海边的那一段','第 3 集 10:21–30、10:48–58 能看见浅灰路、银色外栏和内弯裸岩。','这里继续用硬路，到岸边再接钢索护栏。角色滑行不是本次新增玩法。')],
'试玩  /  westbank、eastbank 分别看两端，bend 到下坡弯道，quay 在海边。')

header(9,'试玩   /   行走记录','先认清长街，再选一条岔路',
 '下图是本次实走轨迹，方向按长街摊开。深绿是长街和两端，橙色是分支和滑坡。')
block(44,170,812,423,mat)
def readtracks(name):
 out={}
 with (Q/'logs'/(name+'.csv')).open() as f:
  for row in csv.DictReader(f):
   out.setdefault(row['name'],[]).append((58+(float(row['x'])+676)*3.07,554-(float(row['z'])+340)*3.0))
 return out
main=readtracks('full_walk')
for col,sw in [(bg,11),(sea,5)]:
 for name,points in main.items():
  alt=any(a in name for a in ('tide','waterfront','shop','garden','torii','arch'))
  line(points,twig if alt and sw==5 else col,sw)
for x,y,s,dx,dy,c in [(62,263,'西端下口',55,-43,sea),(298,356,'长街起点',0,37,sea),(392,316,'鸟居小院',-26,-38,loam),(460,353,'回巷',28,-83,loam),(500,356,'滑坡口',59,38,loam),(560,550,'海边钢索护栏',93,8,loam),(610,356,'东侧坡顶',11,-79,sea),(829,260,'东端下口',-51,-42,sea),(700,402,'小卖铺后巷',12,40,loam)]:
  dot(x,y,9,bg);dot(x,y,6,c)
  label(x+dx,y+dy,s,19,c,True,w=174,center=True)
line([(360,286),(391,310)],loam,1.8);line([(480,281),(459,318)],loam,1.8);line([(622,286),(609,345)],sea,1.8)
label(67,495,'实走 / 含折返',19,dim,True)
label(67,532,'步行  1,005.69 米      跑步  1,012.48 米',21,ink,True,w=381)
label(67,569,'两趟共 31,187 帧在地面上，没有中途换落点。',17,dim,w=370)
image('houses',44,610,399)
image('hilltop',457,610,399)
label(44,867,'长街回看：右手一对橙色圆镜',19,ink,True,w=399)
label(457,867,'直达滑坡口：海面在两道栏杆之间',19,ink,True,w=399)
for i,(a,b) in enumerate([('沿街看屋型','默认起点往前走，铁皮小棚过后，留意右侧夹巷。'),('先探支巷','右支到小院，退回后沿左支绕屋背。约 42 米可绕回长街。'),('再去海边','回长街后往东，到护栏开口左转下坡。直行则走到东端。')]):
 y=906+i*96;block(44,y,812,80,water if i==0 else mat)
 label(63,y+48,a,20,sea,True,w=151);label(228,y+48,b,19,ink,w=601)
foot('入口  /  visit-lane.sh [lane | alley | lanerear | mirror | slope | uphill | bend | quay | eastbank | westbank]')
finish()
