"""A measured, north-at-top plan of K, using the finished contact surfaces."""
from layout import *
from PIL import ImageDraw,ImageFont
from functools import lru_cache
import cv2
cv2.setNumThreads(1)
F=Field(A,'ground SchoolBanks CampusEntryGround')
@lru_cache(None)
def font(s,b=False):
 return ImageFont.truetype('/usr/share/fonts/noto-cjk/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',s,index=2)
def mapwork():
 im=Image.new('RGB',(1900,1870),'#f9f7ef');d=ImageDraw.Draw(im)
 ink='#15383b';teal='#006d63';terra='#b95331';dust='#c6ccbb';ink2='#54716e'
 def txt(p,s,size,fill=ink,b=False,a='lt'):
  d.text(p,s,font=font(size,b),fill=fill,anchor=a)
 txt((72,57),'鸟白岛  /  校前坡村',35,teal,True);txt((1826,59),'K     01     街巷实测图',32,ink2,True,'rt')
 txt((72,125),'穿过高村，沿两条斜巷下行',60,ink,True)
 txt((72,230),'下方是学校。出校门后往右，沿泳池外侧走进高村；下坡到红瓦屋前，左右都能继续。',32,ink2)
 x0=-325.;z0=-263.;scale=14;q0=np.array([74,307])
 box=(74,307,1824,1735)
 def xy(q):return tuple(np.rint(q0+(xz(np.array(q))-[x0,z0])*scale).astype(int).tolist())
 def poly(v,c,st=''):
  d.polygon([xy(t) for t in v],fill=c,outline=st or None,width=2)
 def line(v,c,w):
  d.line([xy(t) for t in v],fill=c,width=w,joint='curve')
 def badge(pt,text,c,dy=0):
  x,y=xy(pt);w=d.textlength(text,font=font(29,True))
  d.rounded_rectangle((x-w/2-16,y+dy-26,x+w/2+16,y+dy+23),radius=8,fill=c)
  txt((x,y+dy-3),text,29,'#ffffff',True,'mm')
 d.rectangle(box,'#e6eada')
 # Contour lines follow actual triangles. Tint intervals never imply cadastral district edges.
 X,Z=np.meshgrid(np.linspace(x0,-200.,501),np.linspace(z0,-161.,409))
 q=np.stack([X,Z],axis=2).reshape(-1,2)
 y=F(q).reshape(X.shape);tints=np.array([[187,212,195],[197,217,196],[202,221,198],[207,224,198],[217,228,203],[225,228,202],[232,229,205],[233,230,211],[233,231,214],[231,231,213],[233,230,211],[234,229,209],[237,232,215],[236,229,205],[235,229,214]],np.uint8)
 field=Image.fromarray(tints[(y/2).astype(int).clip(0,len(tints)-1)]).resize((1750,1428),Image.Resampling.BILINEAR)
 im.paste(field,tuple(q0))
 for cont in np.arange(2.,29.,2.):
  parts,_=cv2.findContours((y>cont).astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
  for p in parts:
   pts=(p[:,0,:]*3.5).round().astype(int)+q0
   if len(p)>3:d.line([tuple(a) for a in pts],fill='#bfc7b2',width=1)
 # Native skirts and pond water are outside the district; unlabelled background is for orientation.
 roads=read('streets',root);doors=read('doors',root)
 for k,v in roads.items():
  pts=np.array(v);sel=pts[(pts[:,0]>-324.5)&(pts[:,0]<-200.55)&(pts[:,2]<-161.2)&(pts[:,2]>-262.6)]
  if len(sel)>1:line(sel,'#a8aa98',int(21+radii[k]*9))
 for k,v in roads.items():
  pts=np.array(v);sel=pts[(pts[:,0]>-324.5)&(pts[:,0]<-200.55)&(pts[:,2]<-161.2)&(pts[:,2]>-262.6)]
  if len(sel)>1:line(sel,'#fffcf3',int(17+radii[k]*9))
 for k,v in doors.items():line(v,'#fffcf3',16)
 for k,h in homes.items():
  c='#825946' if k[:2]=='Lo' else '#486c72' if int(k[2:])<21 else '#3e596c'
  bg='#ba8a67' if k[:2]=='Lo' else '#6f9697' if int(k[2:])<21 else '#678499'
  pad=h['pad'];poly(pad,bg,c)
  ridge=(pad+np.roll(pad,-1,axis=0))*.5;line([ridge[1],ridge[3]],c,2)
  poly([pad[0],pad[1],ridge[1],ridge[3]],c)
  v=np.array(doors[k])
  line(v[1:],'#95704d',3)
  x0_,y0_=xy(v[-1]);d.ellipse((x0_-5,y0_-5,x0_+5,y0_+5),fill='#fff1c0',outline='#6f5731',width=2)
 # Draw the actual two branches, cross lane and gate approach over the surveyed centre lines.
 a=np.array(roads['brow']);a=a[:int(lens(xz(a)-xz(np.array(roads['trunk'][0]))).argmin())+1]
 for k,v,c in [('brow',a,teal),('trunk',roads['trunk'],teal),('east',roads['east'],terra),('west',roads['west'],terra),('willow',roads['willow'],'#b57e25'),('stone',roads['stone'],'#b57e25'),('pond',roads['pond'],'#b57e25')]:
  line(v,c,10)
  for i in ([len(v)//3,2*len(v)//3] if k in ('trunk','east','west') else []):
   b,c0=xz(np.array(v[i])),xz(np.array(v[i+1]))
   u=(c0-b)/lens(c0-b);n=u[::-1]*[-1,1]
   poly([b+u*1.17,b-u*.75+n*.76,b-u*.75-n*.76],c)
 for p in [roads['east'][0],roads['willow'][0],roads['willow'][-1],roads['stone'][0]]:
  x,y_=xy(p);d.ellipse((x-14,y_-14,x+14,y_+14),fill='#fff9eb',outline=terra,width=7)
 # A few signposts outside roofs, with leaders ending at actual points.
 def sign(a,b,t,c):
  line([a,b],c,3);x,y0=xy(a);d.ellipse((x-6,y0-6,x+6,y0+6),fill=c);badge(b,t,c)
 sign([-288.65,-166],[-302.,-164.8],'校门',teal)
 sign([-252.95,-177.6],[-242.,-171.7],'高村入口',teal)
 sign([-264.65,-214.64],[-273.6,-208.8],'分岔',terra)
 sign([-294.8,-248.1],[-308.8,-252.9],'西巷',terra)
 sign([-235.55,-246.2],[-220.75,-246.4],'东巷',terra)
 sign([-267.36,-231.5],[-262.,-248.2],'横巷','#a06a24')
 sign([-315.,-193.3],[-316.,-184.2],'原侧路',ink2)
 x,y0=xy([-206.1,-255.4]);txt((x,y0-16),'北',31,ink,True,'mb');d.polygon([(x,y0-5),(x-13,y0+52),(x,y0+42),(x+13,y0+52)],fill=ink)
 x,y0=xy([-321,-258.]);d.rectangle((x,y0,x+140,y0+7),ink);txt((x+70,y0-12),'10 米',26,ink,True,'mb')
 txt((72,1783),'校门至高村',29,teal,True);txt((302,1783),'东西两支',29,terra,True)
 txt((509,1783),'横巷与支巷',29,'#a06a24',True);txt((752,1783),'细线与圆点是各户门前入口。底图来自试玩版，非动画官方地图。',28,ink2)
 path=W/'maps/校前三村实测图.png';im.save(path)
 thumb=im.resize((800,787),Image.Resampling.LANCZOS);thumb.save('/tmp/hamletsK/map-thumb.png')
 print(path)
if __name__=='__main__':mapwork()
