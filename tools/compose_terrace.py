"""Compose the local walk review from full, unaltered Godot viewport renders."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import numpy as np
from PySide6.QtCore import Qt,QSizeF,QMarginsF,QRectF,QPointF
from PySide6.QtGui import QPdfWriter,QPageSize,QImage,QGuiApplication,QPainter,QFont,QFontMetrics,QColor,QPen,QPainterPath
app=QGuiApplication([])
base=Path(__file__).resolve().parents[1]/'proof/harbor-terrace'
doc=QPdfWriter(str(base/'港后缓坡与加藤家实机对照.pdf'))
doc.setTitle('鸟白岛 D ｜ 港后缓坡与加藤家')
doc.setCreator('鸟白岛 · Godot 4.4.1 本地试玩')
doc.setResolution(72)
doc.setPageSize(QPageSize(QSizeF(960,1410),QPageSize.Unit.Point,'Torishirojima',QPageSize.SizeMatchPolicy.ExactMatch))
doc.setPageMargins(QMarginsF(0,0,0,0))
p=QPainter(doc)
p.setRenderHint(QPainter.RenderHint.Antialiasing)
p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
ink='#133c39'; tea='#17745e'; sky='#437a88'; old='#a45831'; haze='#536b68'; paper='#faf9f4'
def line(x,y,msg,size=20,col=ink,bold=False,w=862):
    font=QFont('Source Han Sans CN')
    font.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Normal)
    while size>12:
        font.setPixelSize(size)
        if QFontMetrics(font).horizontalAdvance(msg)<=w:break
        size-=1
    if QFontMetrics(font).horizontalAdvance(msg)>w:raise ValueError('overflow '+msg)
    if size<=14:print('small text',msg)
    p.setFont(font);p.setPen(QColor(col))
    p.drawText(QPointF(x,y),msg)
def rect(x,y,w,h,c):p.fillRect(QRectF(x,y,w,h),QColor(c))
def picture(name,x,y,w):
    im=QImage(str(base/(name+'.png')))
    assert not im.isNull() and im.width()*9==im.height()*16,name
    p.drawImage(QRectF(x,y,w,w*9/16.),im)
def header(i,tag,title,description):
    if i>1:doc.newPage()
    rect(0,0,960,1410,paper)
    rect(0,0,960,7,tea)
    line(48,53,'鸟白岛    /    港后缓坡   D     ·     '+tag,18,tea,True)
    line(826,53,f'{i:02}   /   05',18,haze,True)
    line(46,117,title,40,ink,True)
    line(48,159,description,20,haze)
def footer(message):
    rect(48,1333,864,1,'#b7cdbe')
    line(48,1374,message,17,haze)
def four(name,txt,i,prior=False):
    x=48+(i%2)*442;y=196+(i//2)*325
    picture(name,x,y,422)
    rect(x,y+255,4,19,old if prior else tea)
    line(x+14,y+271,txt,18,ink,True,401)
def mini(label,body,y):
    line(70,y,label,19,tea,True,130)
    line(215,y,body,19,ink,False,664)
def summary(a,b,c):
    rect(48,1173,864,133,'#e5f0e9')
    for j,(label,body) in enumerate([a,b,c]):mini(label,body,1207+38*j)
header(1,'港口正面','屋顶后面，不再顶着一座尖山','两张图使用同一个港外高机位、同一角度与视野，方便比较村落和树林的轮廓。')
for j,(name,caption) in enumerate([
 ('survey-C/berth','旧版 C   ·   山体集中在港后，尖顶高过两侧林地。'),
 ('survey-D/berth','新版 D   ·   民居顺坡上行，山肩向两边展开，后方的树林重新露出。')]):
    y=188+550*j
    picture(name,48,y,864)
    rect(48,y+504,5,19,old if j==0 else tea)
    line(62,y+521,caption,20,ink,True,847)
line(48,1304,'港后最高地面   59.9 → 20.8 米      /      加藤家庭院   18.75 米      /      另一条山林步道高点   46.0 米',18,tea,True)
footer('本地独立试玩   /   2026.12.28      ·      以上为游戏内测量，不是动画公布的地理数据。')
header(2,'新旧对看','从船埠走到民居脚下','每排左边是 C，右边是 D。前两排是正常眼高，第三排从上方看房子如何落在坡面。')
for i,(name,title) in enumerate([
 ('before/headup','C   ·   走出雨棚，抬头看坡顶'),('after/headup','D   ·   前排店屋挡住了更高处的宅地'),
 ('before/foot','C   ·   到巷口，民居像一层层叠起'),('after/foot','D   ·   屋顶错开，巷口不再陡升'),
 ('survey-C/profile','C   ·   从侧面看，后坡像突然立起的墙'),('survey-D/profile','D   ·   林地连到村落，白色院落落在缓台上')]):four(name,title,i,i%2==0)
summary(('保留','港口店屋和原有石阶不改；从正面看不到整座加藤家。'),
 ('调整','保留原有 30 栋民居的占地，再用 6 栋错开的民居接到院门。'),
 ('尺度','原屋不压扁。调整的是各排落脚高度，不是把房子连同屋顶一起缩小。'))
footer('入口   ·   默认从码头下船       /       ridgeview   抬头看坡       /       portalleys   住宅坡脚')
header(3,'上坡实走','白栏杆、侧巷鸟居，再往上到家','沿住宅巷上行，经过白色鸟居的巷口，不穿过鸟居。越过最后一排民居，路面渐渐放平。')
for i,(name,title) in enumerate([
 ('rail','01   白栏杆边，沿巷子走向路标'),('slot','02   从两栋民居的间隙进上坡土路'),
 ('forecourt','03   白鸟居出现在侧巷里'),('arch','04   从主路向侧巷看，去家里不走这里'),
 ('porches','05   继续上坡，经过木窗、石基和庭篱'),('wall','06   上方变缓，能看见院门')]):four('views/'+name,title,i)
summary(('参考','第 1 集约 03:29 至 04:05 可见栏杆、侧巷鸟居、住宅间上坡和门内反打。'),
 ('推定','实际转弯、巷宽与这些房屋的位置是场景设计，不是逐帧还原的岛图。'),
 ('差异','降低山坡后，白栏杆外主要是邻居家的瓦顶，看不到动画里开阔的海面。'))
footer('入口   ·   hillridge   白栏杆       /       ridgeslot   土路       /       sidealley   鸟居       /       homehill   上坡')
header(4,'加藤家','这次搬的是整座院落','门、主屋、庭院和土藏一起迁到平缓宅地。原西村地点保留小树园，地图不留第二座加藤家。')
for i,(name,title) in enumerate([
 ('entrygate','院门   ·   从外面的路走近'),('inside','回看   ·   从门内看木墙与短网栏'),
 ('engawa','缘侧   ·   小院和客厅相接'),('living','客厅   ·   保留目前的室内与家具'),
 ('kura','绕行   ·   沿庭院转入土藏门前'),('shed','土藏   ·   从同一条步行路线实际进入')]):four('views/'+name,title,i)
summary(('修正','平整土藏入口的转身踏步，将两只陶罐连同碰撞沿墙错开 41 厘米。'),
 ('没改','这不是新室内版。主屋尺度、陈设和实心侧翼仍沿用原模型。'),
 ('实测','从码头进院、进客厅、绕到土藏再回码头，全程步行约 457 米，跑步约 462 米。'))
footer('入口   ·   kato   院门       /       gateinside   门内       /       katoliving   客厅       /       katokura   土藏')
header(5,'距离和高差','走到家门前，地势是怎样放平的？','曲线来自一次连续步行的实际脚下高度，从码头到院门约 186 米。横轴是沿路累计水平距离。')
a=np.loadtxt(base/'logs/walk.csv',delimiter=',',skiprows=1,usecols=[1,2,3])
idx=np.linalg.norm(a[:4000,[0,2]]-[-99.85,-13.48],axis=1).argmin();a=a[:idx+1]
d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a[:,[0,2]],axis=0),axis=1))]
rect(48,193,864,370,'#eaf2ec')
def pt(m,h):return QPointF(118+742.*m/d[-1],500.-h*12.4)
path=QPainterPath(pt(0,a[0,1]))
for m,h in zip(d[1:],a[1:,1]):path.lineTo(pt(m,h))
fill=QPainterPath(path);fill.lineTo(pt(d[-1],0));fill.lineTo(pt(0,0));fill.closeSubpath()
p.fillPath(fill,QColor('#cce3d3'))
for h in (0,5,10,15,20):
    y=pt(0,h).y()
    rect(118,y,742,1.,'#adcab9')
    line(65,y+6,str(h)+' m',15,haze,False,50)
for m in [0,50,100,150,186]:
    x=pt(m,0).x()
    line(x-11,533,str(m)+' m',15,haze,False,57)
p.setPen(QPen(QColor(tea),3.2));p.drawPath(path)
for m,label,tx,ty in [(0,'码头',116,445),(66.48,'住宅坡脚',332,380),(149.15,'鸟居巷口',632,298),(d[-1],'院门 18.75 m',774,230)]:
    i=abs(d-m).argmin()
    tip=pt(d[i],a[i,1])
    p.setPen(QPen(QColor(tea),1.15));p.drawLine(tip,QPointF(tip.x(),ty+9))
    p.setBrush(QColor(tea));p.drawEllipse(tip,4,4)
    line(tx,ty,label,17,ink,True,136)
line(48,623,'西侧林地从宅前岔口接出，不从后院另开下山路。',25,ink,True)
picture('survey-D/westlook',48,651,864)
summary(('镜头依据','第 1 集约 05:30 能看到远处的山林和院墙，但不能据此确定屋后的路。'),
 ('游戏补接','图中沿院墙外经过的支路，在抵达家门前分出，通往原有林地。'),
 ('边界','没有强加后门、环线或陡降。后院以外的具体走向，保留以后再调整的空间。'))
footer('入口   ·   lastbend   宅前转弯       /       ridgewest   西侧林地       /       M   打开岛图')
p.end()
print('Review ready:',doc.title())
