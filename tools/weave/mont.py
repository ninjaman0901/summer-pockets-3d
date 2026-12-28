from PIL import Image,ImageDraw
from pathlib import Path
import json,sys
q=Path(__file__).resolve().parents[2]/'proof/weave'
stage=sys.argv[1]; tags=sys.argv[3:] or [a[0] for a in json.load(open(q/(sys.argv[2]+'.json')))]
w=316;h=178;im=Image.new('RGB',(w*3,(h+16)*((len(tags)+2)//3)),(242,244,239));d=ImageDraw.Draw(im)
for i,k in enumerate(tags):
 p=q/stage/(k+'.png')
 if not p.exists():continue
 x=i%3*w;y=(i//3)*(h+16)
 im.paste(Image.open(p).resize((w,h)),(x,y));d.text((x+3,y+h),k,fill='#152f35')
im.save('/tmp/aoM/'+stage+'-proof.jpg',quality=89)
