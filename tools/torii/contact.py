from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
d=Path('proof/torii')
which=sys.argv[1];poses=json.loads((d/(sys.argv[2]+'.json' if len(sys.argv)>2 else 'poses.json')).read_text())
for a in range(0,len(poses),6):
 r=Image.new('RGB',(1344,3*400),'#faf9f5')
 ctx=ImageDraw.Draw(r); font=ImageFont.truetype('/usr/share/fonts/noto/NotoSans-Regular.ttf',16)
 for i,(name,*_) in enumerate(poses[a:a+6]):
  f=d/which/(name+'.png')
  if not f.exists():continue
  x=i%2*672;y=i//2*400
  with Image.open(f) as im:r.paste(im.resize((672,378)),(x,y))
  ctx.text((x+5,y+378),name,fill='#333333',font=font)
 r.save('/tmp/Lmaster/'+which+str(a//6)+'.jpg',quality=92)
