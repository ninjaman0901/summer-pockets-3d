"""N. Read measured coordinates + actual Godot stills. PDF layout only; no excerpts of the series."""
import os,sys,json,math,csv
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetricsF,QPainterPath,QPolygonF
app=QApplication([])
P=Path(__file__).resolve().parents[2]
V=P/'assets/village';Q=P/'proof/reach';F=Q/'measure'
def js(n,d=V):return json.loads((d/(n+'.json')).read_text())
def records(n):return js('hillside_'+n,P/'tests')
draft=False
ao=False
count=9
doc=Q/'N版_南岬林地与洞湾.pdf'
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
 label(71,50,('鸟白岛   /   空门苍     ' if ao else '鸟白岛   /   N     ')+area,18,sea,True)
 label(766,50,str(n).zfill(2)+'    /    '+str(count).zfill(2),18,dim,True,w=101)
 label(42,104,name,36,ink,True,w=820)
 label(44,144,note,20,dim,w=815)
def foot(s):
 block(44,1215,812,1,'#bdcfc2');label(44,1251,s,17,dim,w=811)
def pair(n,area,title,sub,key,cap0,cap1,entry,src='before',src2='after',key2=None,pre0='M',pre1='N'):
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
def grid(n,area,title,sub,items,notes,footer,src='after'):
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
pair(1,'久岛鸥    /    南岬','走出村子，还要再过一整片山林','同一个空中机位。看左下角新长出来的岬地，还有它接回主岛的宽度。','aerialHead',
 '洞湾离旧村近，半山拐进去没多久就到旧轨。','村子不动。林地沿主岛往外延伸，营地和洞湾一起移到新岬地。','这里是连通的陆地，不是另一座小岛。岬地下方没有另铺环岛公路或架设电杆。')
header(2,'实走轨迹    /    同一起点','多出来的 378 米，走在见到铁轨之前','把两趟跑步的去程叠在同一张图上。细线是旧路，粗线是新路；灰绿色是新岸。')
import numpy as np
def traced(k,end):
 arr=np.loadtxt(Q/'logs'/(k+'.csv'),delimiter=',',skiprows=1,usecols=[1,3])
 t=np.cumsum(np.linalg.norm(np.diff(arr,axis=0),axis=1))
 m=np.searchsorted(t,end);return arr[:m:5]
def xy(a,b):return (46+(a+620)*1.385,188+(b-10)*1.385)
p.save();p.setClipRect(QRectF(44,172,812,562));block(44,172,812,562,'#cce4e3')
for nm,col in [('shoreN','#a2c4ae'),('shoreM','#e1e6ce')]:
 arr=js(nm,F)
 p.setBrush(QColor(col));pen('#75a9a1',1.0);p.drawPolygon(QPolygonF([QPointF(*xy(*pt)) for pt in arr]))
for f,total,col,w in [('baseline',497,loam,3.5),('evening',875,sea,5.0)]:
 pts=[xy(*pt) for pt in traced(f,total)]
 line(pts,milk,w+3.2);line(pts,col,w)
for x,z,txt,off,dy,cc in [(-84,64,'村缘末户',-66,-21,ink),(-194.6,126,'半山分岔',13,8,ink),(-311,139,'原洞口',-39,-20,loam),(-523,284,'新洞口',-84,9,sea),(-499,338,'船长室',15,14,ink),(-546,253,'林塘',-48,-17,ink)]:
 u,v=xy(x,z);dot(u,v,7,bg);dot(u,v,4.7,cc);label(u+off,v+dy,txt,18,cc,True,w=115)
line([(648,672),(786.5,672)],ink,2.5);line([(648,667),(648,677)],ink,2.5);line([(786.5,667),(786.5,677)],ink,2.5);label(717,704,'100 米',17,ink,True,120,True)
p.restore()
for j,(s,c) in enumerate([('M  旧洞湾',loam),('N  新岬地',sea)]):
 x=49+202*j;line([(x,761),(x+28,761)],c,4);label(x+38,768,s,17,c,True,150)
label(851,768,'上方为模型 −Z 方向，图中未画其他支路。',17,dim,w=470,center=False) if False else label(471,768,'上方为模型 −Z 方向，图中未画其他支路。',17,dim,w=383)
for i,(nm,a,b) in enumerate([('从同一户门前出发','M  旧版','N  新版'),('到半山分岔','176 米','176 米'),('到第一段旧轨','248 米','626 米'),('到营地旁洞口','361 米','739 米'),('到船长室入口','497 米','875 米'),('到船长室再原路返回','994 米','1,751 米')]):
 y=806+62*i;block(44,y,812,58,water if i in [0,3] else mat)
 label(62,y+37,nm,20,ink,i in [0,3]);label(486,y+37,a,21,loam,True,w=158);label(677,y+37,b,21,sea,True,w=157)
foot('实测来自角色水平位移累加，不是直线或动画里程。洞内线从山下穿过，图上叠合不表示可以抄近路。')
grid(3,'进山    /    普通视角','从最后一户，走进半山的岔口','先沿村外公用山路走。到半山才分开，入口看不到仓库、铁轨和海盗船。',[
 ('lasthouse','01   以末户门槛为两版共同起点'),('mid','02   主路还可以走，另有入林口'),
 ('southreach','03   脚下只剩土路，近处是树和灌木'),('pinewood','04   上坡穿过第一片林冠')],[
 ('完整走一遍','在目录里运行 bash visit-reach.sh lasthouse，从住户附近开始。','没另开关卡，也不需要点地图转场。'),
 ('直接看新内容','运行 bash visit-reach.sh 即到半山。别沿着公用山路走到底，','从林子一侧拐进较窄的土路，再过林坡。'),
 ('为什么先不见铁轨','住宅、日常赶路的山路和林内的旧轨分开。','这一段的接法是试玩设计；动画没有交代它在岛上的精确位置。')],'本册地面图为试玩实景，空中图只用于核对范围。没有把动画截图做成游戏贴图。')
grid(4,'岬地    /    走出小路','在林子里，路只是其中一条走法','穿过山肩、树间低地和较亮的外坡，可以离开土路侧行，再回到原路。',[
 ('ridge97','前一段树冠较低，坡脚多草丛'),('ridge161','外坡变亮，树隙间露出海色'),
 ('ridge277','山势转回内侧，地面不贴海堤'),('woodbowl','下行到树木较密的林间低地')],[
 ('林地不是沿轨道拉长的走廊','新林地段单程约 354 米，前后还各有一小段衔接。','山肩、石坡和树林分布不同。离开小路以后，要绕开真实树干和石头。'),
 ('不铺第二排假路','另测了四段离开主路的穿林走法。它们沿现有起伏穿过去，','不是再给林子画四条硬路。'),
 ('玩法边界','能走进去不等于每块岩壁都能爬。山林和海岸之间有高差，','新岬地不作为主岛环岸的通勤捷径。')],'想从林地中间起步，可选 bash visit-reach.sh basalt 或 bash visit-reach.sh woodbowl。')
grid(5,'旧轨    /    入场顺序','先见林间的凸面镜，再见小库与旧轨','铁轨和洞湾一起换了位置。露出铁轨之后到洞口，仍是约 113 米。',[
 ('mirror','01   沿最后一段土径走向林口'),('yard','02   树下立着橙色凸面镜'),
 ('line','03   双门小库与分岔的旧轨'),('toCamp','04   过树林，帐篷出现在洞口旁边')],[
 ('先离开日常住区','从半山到洞口，原先约 185 米，现在约 563 米。','新增的距离用来展开树林，并没有把铁轨拉长几百米。'),
 ('证据与设计','第 5 集能分辨出林径、废轨、洞前的多个段落。','精确位置、路程和岬地形状由本版设计，不能从剪接量出来。'),
 ('直达这个林口','运行 bash visit-reach.sh railmirror。想从更远处走近，','改用 bash visit-reach.sh woodbowl。')],'这里的林口不是灯塔旁的紬线，也不是苍线岩坡旁的树根。')
grid(6,'营地    /    洞口侧面','帐篷在洞外，林塘藏在灌木后','同一个营地从四面看。抵达后可以先在洞外停下，不会被迫沿轨道进洞。',[
 ('railcamp','从旧轨回看洞前的空地'),('tents','浅色双帐，前面是火塘和吊锅'),
 ('underbrush','先绕到帐侧，从灌丛之间往里看'),('aerialCamp','空中看，营地与林塘隔着一带树冠')],[
 ('正片能确认的事','第 5 集约 07:55 进入洞前段；09:06–09:11 对话提到小池塘，','09:24–09:32 能看到双帐、火堆与做饭的吊锅。'),
 ('正片没有把距离画出来','镜头从营地切到水边，中间没有一镜到底的测距。','因此把塘留作穿过灌丛的小支线，不说成洞口紧挨河流。'),
 ('试走办法','运行 bash visit-reach.sh tentturn。先看两顶帐篷，再往侧后方走。','回到两帐之间，可以继续进洞，或原路回到旧轨。')],'双帐和林塘往返一轮约 108 米。营地是非剧情漫游区，没有加入剧情角色或强制事件。')
grid(7,'林塘    /    岸边','安静的浅水里，有一头来饮水的野猪','从树隙往里走，水面和树影渐渐连成一片。绕到对岸，再回头看营地方向。',[
 ('forestpool','从林子里看，塘边铺着碎石和矮草'),('boar','对岸有一头深色野猪，低头靠近水面'),
 ('poolcross','沿浅滩横过，两岸都能回林地'),('poolreturn','回望树根和水岸，水面仍保持可见')],[
 ('看见什么，就做什么','第 5 集约 09:38–10:04 有灌丛后的浅水和一头饮水的野猪。','没有据此扩成连续河道，也没有添一群动物。'),
 ('水是浅塘，不是额外的路','水底有实体岸坡和碎石。贴近水面能看到细小的波纹与树影，','但倒影是美术近似，不是实时镜面。野猪是静态环境模型。'),
 ('从水岸进去','运行 bash visit-reach.sh forestpool。想检查对面回望，可用 poolreturn。','这两处都做过正常高度的往返走查。')],'浅塘的形状和营地之间的具体走法为试玩设计；没有制作沐浴人物。')
grid(8,'洞湾    /    连续通行','过暗洞，再从亮处上船','从营地回到岩壁下，沿洞道进入海湾。由跳板进船长室后可以原路回到村边。',[
 ('cave','入口在岩石之间，洞前有提示牌'),('inside','洞内变窄，眼前只有石壁和弯道'),
 ('boat','上船前经过跳板，身后能见海拱'),('captain','穿过甲板，进入船长室')],[
 ('整体迁移','凸面镜、小库、废轨、营地、洞道、海拱和船作为一个分区移动。','从洞口到船长室仍约 136 米，不靠拉长洞管拖时间。'),
 ('没有另开出口','原主岛环路继续走内侧，不穿过洞底，也没有新设电杆海堤。','从洞湾回来，需要经过原来的洞和山林。'),
 ('想直接看后半段','运行 bash visit-reach.sh kamomecave；想从船上看，用 piratecabin。','靠近船长室的路径仍有门框和舱壁，需要从正门进入。')],'为辨认暗处，可在屏幕上放大本页。洞道依然采用原有造型，这次没有把它改成全新的迷宫。')
header(9,'复验    /    怎么试','先自己从半山走，再看洞前的空地','三种起点都能在同一个世界里连续走通，换起点只为方便查看。')
for n,(a,b,c) in enumerate([('半山分岔','bash visit-reach.sh','重点看从林坡到旧轨之间，是否终于像另一个区域。'),('村边末户','bash visit-reach.sh lasthouse','从两版相同的起点走，去程约 875 米到船长室入口。'),('洞口营地','bash visit-reach.sh tentturn','先走到帐侧的林塘，再回洞口。不要沿着水边找海堤。')]):
 y=175+136*n;block(44,y,812,122,water if n==0 else mat);label(64,y+43,a,22,sea,True,175);label(246,y+43,b,21,ink,True,w=590);label(64,y+91,c,20,ink,w=775)
label(44,641,'实际跑过的路线',24,ink,True)
for i,(a,b) in enumerate([('末户至船长室，步行往返','1,750.83 米   /   33,509 帧'),('末户至船长室，跑步往返','1,750.71 米   /   20,039 帧'),('末户出发，经过双帐与林塘，再到船长室返回','1,858.20 米'),('从下船点走到船长室再回下船点','2,169.68 米'),('主岛环线，正反向各一圈','约 3.26 公里 / 圈'),('苍线草地、灯塔、校前坡村、行李箱长巷','分别复验通过')]):
 y=669+i*62;block(44,y,812,58,mat if i%2==0 else water);label(60,y+39,a,19,ink,False,455);label(519,y+39,b,19,sea,True,317)
label(44,1101,'以上是角色碰撞与移动实测。房屋和林地间距为试玩设计，不等于原作地理。',19,dim,w=805)
label(44,1155,'启动时进入 SouthReach-Preview 文件夹。原有启动脚本和地图仍保留。',19,dim,w=805)
foot('本地 N 版独立试玩。M、之前的试玩、GitHub 仓库和线上站点均未替换。')
finish()
