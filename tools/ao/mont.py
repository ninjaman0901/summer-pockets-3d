from layout import *
from PIL import Image,ImageDraw
stage=sys.argv[1];names=[r[0] for r in read(sys.argv[2] if len(sys.argv)>2 else 'pilot',Q)]
if len(sys.argv)>3:names=sys.argv[3:]
w=444;h=w*9//16
pic=Image.new('RGB',(w*3,(h+16)*((len(names)+2)//3)));d=ImageDraw.Draw(pic)
for i,k in enumerate(names):
 p=Q/stage/(k+'.png')
 if not p.exists():continue
 x,y=i%3*w,i//3*(h+16);pic.paste(Image.open(p).resize((w,h)),(x,y));d.text((x,y+h),k)
pic.save('/tmp/aoM/'+stage+'-mont.jpg',quality=91)
