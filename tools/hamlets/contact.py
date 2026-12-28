"""Compact same-lens layout for the four J/K camera pairs. No recolouring or cropping."""
import os,sys
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QPointF,QRectF
from PySide6.QtGui import QPainter,QImage,QColor,QFont,QFontMetrics
a=QApplication([])
F=Path(__file__).resolve().parents[2]/'proof/hamlets'
W,H=2052,2828;page=QImage(W,H,QImage.Format.Format_RGB32);page.fill(QColor('#faf9f2'))
q=QPainter(page);q.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
def label(x,y,s,pix=34,hex='#16393b',bold=True,maxw=1940):
 f=QFont('Noto Sans CJK SC');f.setBold(bold);f.setPixelSize(pix)
 assert QFontMetrics(f).horizontalAdvance(s)<maxw
 q.setFont(f);q.setPen(QColor(hex));q.drawText(QPointF(x,y),s)
label(52,78,'校前三村    /    顺着门前巷，从高村走到两片低处住宅',49)
label(52,150,'J   ·   原来的校前中巷',35,'#a95838')
label(1040,150,'K   ·   连成一片的坡村',35,'#006d63')
for i,(tag,sub) in enumerate([('aerial','01   俯看三片住宅。左右两片不再各占一块平台，房屋跟着两支斜巷转向。'),('outside','02   出校门先右转。保留原来泳池右侧的挡墙、铁网和校外弯道。'),('stile','03   穿过高村两栋木屋。原来临坡的栏杆下方，现在是红瓦房和两条通往邻居的岔路。'),('eastarm','04   右侧旧坡脚。两版都在同一平面坐标看向东面，眼高离地 1.65 米；脚下地面提高了约 6.9 米。')]):
 y=185+i*645
 for j,d in enumerate(['before','after']):
  im=QImage(str(F/d/(tag+'.png')));assert im.width()==1440 and im.height()==810
  q.drawImage(QRectF(52+j*988,y,960,540),im)
 label(52,y+604,sub,33,'#244e4c',False)
label(52,2802,'鸟白岛    /    本机试玩实景    ·    可从校门 gateexit 或红瓦房分岔 schoolfork 开始。',26,'#4e7570',False)
q.end()
assert page.save(str(F/'maps/校前三村_J与K四处对照.jpg'),'JPG',93)
