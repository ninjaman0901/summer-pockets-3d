"""O. Read measured coordinates + actual Godot stills. PDF layout only; no excerpts of the series."""
import os,sys,json,math,csv
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QPointF,QRectF
from PySide6.QtGui import QPdfWriter,QPageSize,QFont,QImage,QPainter,QColor,QPen,QFontMetricsF,QPainterPath,QPolygonF
app=QApplication([])
P=Path(__file__).resolve().parents[2]
V=P/'assets/village';Q=P/'proof/weave';F=Q/'measure'
def js(n,d=V):return json.loads((d/(n+'.json')).read_text())
def records(n):return js('hillside_'+n,P/'tests')
draft=False
ao=False
count=10
doc=Q/'O版_港后住区与少年团山路.pdf'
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
 label(71,50,('鸟白岛   /   空门苍     ' if ao else '鸟白岛   /   O     ')+area,18,sea,True)
 label(766,50,str(n).zfill(2)+'    /    '+str(count).zfill(2),18,dim,True,w=101)
 label(42,104,name,36,ink,True,w=820)
 label(44,144,note,20,dim,w=815)
def foot(s):
 block(44,1215,812,1,'#bdcfc2');label(44,1251,s,17,dim,w=811)
def pair(n,area,title,sub,key,cap0,cap1,entry,src='before',src2='after',key2=None,pre0='N',pre1='O'):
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
pair(1,'住区调整    /    同一机位','把推箱街和小卖部，放回有人生活的山脚','上图与下图站在同一个空中位置。先看靠海的弯坡，再向山脚找有住户的分岔。','aerialGate',
'原本这里主要是林地。推箱街、小卖部还在岛的另一头。','靠海的是旧街和店铺。往山脚走，先经过一段有人住的巷子。','本册只放实际试玩版画面和实走数据。新街区在岛上的位置属于试排，不是原作定论。')
header(2,'走法    /    物理帧记录','从码头出发，有两条不同的体验','把实际走过的去程画在一起。下方进村上山，上方由登岛后的第一个岔口右转。')
import numpy as np
def read_trace(n):
 return np.loadtxt(Q/'logs'/(n+'.csv'),delimiter=',',skiprows=1,usecols=[1,3])
def trace(n):
 data=read_trace(n);return data[:len(data)//2:6]
def xy(a,b):return(44+(a+360)*1.46,171+(b+241)*1.46)
p.save();p.setClipRect(QRectF(44,174,812,800));block(44,174,812,800,'#cae6e7')
def closed(poly,col,rim):
 p.setBrush(QColor(col));pen(rim,1.3);p.drawPolygon(QPolygonF([QPointF(*xy(*pt)) for pt in poly]))
closed(js('terrain_contract')['shore_curve_xz_y_near_minus_0p82'],'#e3e9d6','#86b4a6')
for tag in ('oshort','swim','ferrywalk','oreach'):
 color={'oshort':loam,'swim':'#31759d','ferrywalk':sea,'oreach':'#abbfaa'}[tag]
 a=trace(tag)
 if tag=='oreach':continue
 line([xy(*r)for r in a],milk,8)
 line([xy(*r)for r in a],color,4.5)
def tag(a,b,txt,dx,dy,col=sea):
 x,y=xy(a,b);u=x+dx;v=y+dy;line([(x,y),(u,v)],col,1.8)
 dot(x,y,7.5,milk);dot(x,y,5.,col)
 w=20+17.7*max(len(txt),2);block(u-w/2,v-15,w,30,bg);label(u,v+6,txt,17,col,True,w=w-5,center=True)
tag(-79,-215,'沙滩',84,12,'#246588')
tag(-288,-168,'校门',-29,53,loam);tag(-155,-172,'坡村入口',-18,-47,loam)
tag(-45,-135,'分路',53,14,loam);tag(40,5,'下船点',86,-33)
tag(-8,5,'第一岔口',-75,6,loam)
tag(105.7,58.4,'街区入口',56,35)
tag(50.47,156.02,'白鸟居',86,-12)
tag(36.58,187.10,'坡顶',-48,-36)
tag(72.49,244.8,'坡脚',66,13);tag(23.86,248.27,'小卖部',7,48)
tag(-41.13,254.86,'住户巷口',-67,17)
tag(-27.03,182.6,'山脚',-66,-28)
tag(-106.2,135.3,'户外小屋',-72,-12)
block(63,788,217,165,bg)
for i,(t,c)in enumerate([('上学近路',loam),('海之家前沙滩','#246588'),('经弯坡去少年团',sea)]):
 line([(79,814+i*34),(105,814+i*34)],c,5);label(119,820+i*34,t,17,ink,True,w=153)
line([(79,929),(152,929)],dim,2)
for x0 in [79,152]:line([(x0,925),(x0,933)],dim,2)
label(165,934,'50 米',16,dim,True,w=82)
p.restore()
block(44,995,812,189,mat)
label(61,1031,'图上是角色留下的脚印，不是导航直线。',23,sea,True)
label(61,1077,'绿色经过街口、白鸟居侧巷、滑坡和小卖部，再走过七户人家的村巷。',19,ink)
label(61,1117,'棕色与蓝色在前段共用路面。到分路后，蓝色去沙滩，棕色去学校。',19,ink)
label(61,1157,'这里只画动过的片区。图外的旧轨、矿洞和海湾仍沿用上一版的远端位置。',19,ink)
foot('地图按试玩版 X / Z 平面绘制，未指定原作方位。图上重合的线可能有坡度和高差。')
