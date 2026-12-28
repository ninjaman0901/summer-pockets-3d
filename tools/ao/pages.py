"""M. Read measured coordinates + actual Godot stills. PDF layout only; no excerpts of the series."""
import os,sys,json,math,csv
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetricsF,QPainterPath,QPolygonF
app=QApplication([])
P=Path(__file__).resolve().parents[2]
V=P/'assets/village';Q=P/'proof/ao';F=Q/'measure'
def js(n,d=V):return json.loads((d/(n+'.json')).read_text())
def records(n):return js('hillside_'+n,P/'tests')
draft=False
ao=False
count=8
doc=Q/'M版_空门苍山林与神木草地.pdf'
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
 label(71,50,('鸟白岛   /   空门苍     ' if ao else '鸟白岛   /   M     ')+area,18,sea,True)
 label(766,50,str(n).zfill(2)+'    /    '+str(count).zfill(2),18,dim,True,w=101)
 label(42,104,name,36,ink,True,w=820)
 label(44,144,note,20,dim,w=815)
def foot(s):
 block(44,1215,812,1,'#bdcfc2');label(44,1251,s,17,dim,w=811)
def pair(n,area,title,sub,key,cap0,cap1,entry,src='before',src2='after',key2=None,pre0='L',pre1='M'):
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
pair(1,'空门苍    /    鸟瞰','林子围着草地，不再围着一条路','先看树冠之间的空白。新草地有自己的边界，路并不穿过它。','aerialTop',
 '神木贴着旧山脊尽头，树后马上收成陡坡。','树落在缓丘中间，两侧和树后都有连续的起伏草地。','上下为同一空中机位。右手边林丘只借轮廓和体量，没有把苍线搬去加藤家。')
pair(2,'山腰    /    入口','灰路继续，树根旁另有一条路','从 visit-ao.sh 起步往前走，留意右边树根和灰路边沟之间的缺口。','fork',
 '原来只有一条明显的土路，左边很早就能看到大片海面。','窄灰路贴岩坡延伸。右边裸根旁露出一截土径，入口看不到神木。','第 17 集 12:39–13:18、第 20 集 19:41–20:07 可比对岩坡、电杆和树根。具体距离为试玩设计。')
grid(3,'岔口    /    两种走法','先别转弯，试着往前走','再掉头回来，从刚才经过的树根旁进入林子。',[
 ('follow','01   顺着电杆和边沟往前'),('turn','02   灰路过了岔口还往前弯'),
 ('root','03   回到分岔，再看树根旁'),('enterwood','04   顺着灌丛之间的窄土径进去')],[
 ('灰路不是神木的引路牌','从岔口沿原路还能走约 41 米到林内水源一带。','动画只确认路没有在土径入口截断，终点和里程是本版设计。'),
 ('支径不是另一条铺装路','地面从粗土变成有草覆盖的脚印。进到林深处，先被树干挡住视线，','接近草地才重新见到天光。树根旁的树不是神木。'),
 ('怎么复走','平常直接运行 visit-ao.sh 即可。想从低处开始，改用 visit-ao.sh aotrail。','这两处都能自己走到岔口，无需开地图换场景。')],'地面机位统一以脚下地面加 1.65 米取景。坡面改高或改低时，相机也跟随变化。')
pair(4,'山顶    /    旧路轴线','以前直接通树的直道，现在能横着走','这一页故意沿原先的路线看，并不是新入口。','oldstraight',
 '从这里顺着光秃的路面，一眼就望到尽头的树。','旧裸脊变成有厚度的林缘。可以从树间切进草地，也可以沿林缘绕行。','旧路线已撤去连续硬路痕。林下有树干和石头，地形宽度不代表可以穿过障碍物。')
pair(5,'上坡    /    新草地','原来的坡壁变成了林间空地','同一平面位置、朝向和视角。现在站在草地西侧，能越过起伏的地面望见石龛。','field',
 '这个位置在旧山脊侧面，面前是一堵陡坡。','先见草地，再见树下低龛。脚边没有一条特意画到树下的路。','第 25 集约 09:48–10:08 提供林缘与草地的整体关系，不能据此读出确切米数。')
grid(6,'神木    /    近看与绕行','一棵低处分枝的树，一座矮石龛','新树冠以绿叶为主，低处枝条向外展开；草地并非一整片平板。',[
 ('reveal','林子将尽，脚下土色逐渐淡掉'),('grass','穿过草地，树下有一处矮龛'),
 ('three','龛内并排三尊小石像'),('east','从树的另一侧回望草地')],[
 ('参考线索','第 14 集白天和夜间的同一棵树、第 25 集上空镜头共同定形。','石龛留在草面上，神木和路口那棵有外露树根的树分开处理。'),
 ('这不是观景台','正面由树冠和草坡围合。走到林缘，仍可能从间隙看见天空或远海。','没有利用挡板遮景，也没有让路面一直铺到石龛。'),
 ('看哪里最能判断宽度','到树前先向左右各走一段，再绕到树后。往下走可以沿着林边返回。','沿途没有设置隐形围栏，不必跟着一条路径折返。')],'模型由项目内的几何和材质生成。图册只用试玩画面与实测数据，不含动画截图。')
def terrain():
 import cv2,numpy as np
 from PySide6.QtGui import QBrush
 header(7,'测量    /    实际活动范围','脚下有多宽？','底图来自实际地形，橙色是角色走过的轨迹，不是新铺的路。右侧回环在草地上。')
 d=np.load(F/'plate.npz'); xx=d['X'];zz=d['Z'];h=d['H'].T
 scale=812/185.;hi=94*scale;y0=184
 def pt(x,z):return 44+(x+218)*scale,y0+(z-76)*scale
 p.save();p.setClipRect(QRectF(44,y0,812,hi));block(44,y0,812,hi,'#dde6df')
 for lev,c in zip([8,14,20,26,32,36,39,40,41,42,43,43.5],['#c8dcca','#accab7','#98bca6','#78a88f','#699e7e','#59936e','#579172','#66976d','#87ac74','#aac17e','#c5d385','#d9dc94']):
  polys,rels=cv2.findContours((h>=lev).astype('u1'),cv2.RETR_TREE,cv2.CHAIN_APPROX_SIMPLE)
  a=QPainterPath()
  for poly in polys:
   if len(poly)<3:continue
   a.addPolygon(QPolygonF([QPointF(*pt(xx[i],zz[j])) for i,j in poly[:,0,:]]));a.closeSubpath()
  p.fillPath(a,QBrush(QColor(c)));pen('#416e603f',.65);p.drawPath(a)
 walk=np.loadtxt(Q/'logs/hillside_explore.csv',delimiter=',',skiprows=1,usecols=[1,3]); trace=[pt(*v) for v in walk[::6]]
 line(trace,'#f9f6e3',5.6);line(trace,'#c85b2c',2.9)
 for i,(x,z) in enumerate([(-205.656,103.284),(-133.53,132.51),(-141.36,115.47),(-128.65,111.31),(-96.5,110.85)]):
  a,b=pt(x,z);dot(a,b,13,bg);dot(a,b,10.5,ink);label(a,b+5,str(i+1),15,milk,True,center=True)
 a,b=pt(-61,163);line([(a,b-6),(a,b),(a+20*scale,b),(a+20*scale,b-6)],ink,2); label(a+10*scale,b-12,'20 m',16,ink,True,center=True);p.restore()
 label(44,hi+y0+35,'1   林下入口      2   树根岔口      3   直行方向      4   草地西口      5   神木与石龛',19,ink,True)
 for j,(a,b,c) in enumerate([('旧版 L','617 m²','6.9   /   6.4   /   6.9 m'),('新版 M','2,031 m²','25.0  /  24.2  /  22.4 m')]):
  x=44+j*414;block(x,664,398,153,mat if not j else water)
  label(x+20,699,a+'   ·   连通缓地面积',18,sea,True)
  label(x+20,751,b,39,ink,True);label(x+20,790,c,21,dim,True)
 label(44,862,'上方小字为三处横断面的缓坡宽度，不是路面宽度。',20,sea,True)
 for j,s in enumerate(['两版都从各自的山路入口量到第 165、175、185 米，再朝路线两侧取截面。','路形已经变化，三处比较的是相同行程，并不代表完全相同的坐标。','面积按 0.25 米网格，取与神木相连、坡度不高于 25%、不低于树脚 5 米的地面。','不含独立的远处缓地；未扣除树干、灌木和石龛占地，不能当作角色净空。']):label(44,900+j*35,s,19,ink)
 block(44,1052,812,127,water);label(62,1091,'角色路线另测，不用面积代替通过结果',20,sea,True)
 label(62,1127,'从 1 出发先到 3，退回 2 后穿林，经 4 到 5，横绕两翼与树后，再返回 1。',19,ink)
 label(62,1160,'正走约 606 米，反向跑约 607 米；两趟都没有跳跃、换落点或离地帧。',19,ink)
 foot('图中朝右为项目 +X，朝下为 +Z。山地用色表示相对高度；轨迹仅显示复走过的部分。')
terrain()
grid(8,'复走    /    进入方式','先试岔路，再从码头完整走一次','上山不用开地图传送。单独起点是为方便复看，不代替连续走查。',[
 ('beforeFork','直达试玩起点附近 · 灰路'),('trailfoot','山脚入口 · 从低处完整上山'),('hiddenKamome','久岛鸥的半山支路另行保留'),('clubhouse','少年团的山中小屋仍在原处')],[
 ('第一次建议这样走','在本版目录运行 bash visit-ao.sh。进林前先沿灰路走过岔口，再回头找树根。','想直接看草地，运行 bash visit-ao.sh aofield。'),
 ('从码头走到石龛','运行 bash run-summer-pockets.sh，保持原版码头开场。','角色连续经过公共林道、上山路和支径到达石龛，再回码头，实测约 1.18 公里。'),
 ('交付边界','M 只重做苍线山林，旧版本保留。鸥线洞湾、学校坡村和灯塔没有搬家。','山体比例、灰路尽头与林内步程是本版空间设计，不是动画得出的精确地图。')],'画面全部来自本地桌面版 Godot 实测。完整路线与原始截图见 proof/ao/。')
finish()
