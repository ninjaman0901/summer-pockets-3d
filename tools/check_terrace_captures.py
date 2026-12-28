from pathlib import Path
import json,re,math,csv
root=Path('proof/harbor-terrace')
def events(kind):
 rows={}
 for t in (root/'logs'/(kind+'.log')).read_text().splitlines():
  mo=re.match(r'CAPTURE (\S+) eye=\((.*?)\) forward=\((.*?)\) FOV=([0-9.]+) viewport=\((.*?)\)',t)
  if mo:
   name,eye,angle,fov,size=mo.groups()
   p=root/kind/(name+'.png')
   assert p.is_file() and p.stat().st_size>100_000
   rows[name]=([float(v) for v in eye.split(',')],angle,fov,size)
 return rows
for rp,dp,num in [('before','after',8),('survey-C','survey-D',8)]:
 a,b=events(rp),events(dp)
 assert a.keys()==b.keys() and len(a)==num
 delta=0.
 for name in a:
  assert a[name][1:]==b[name][1:]
  x,y,z=a[name][0];xx,yy,zz=b[name][0]
  assert (x,z)==(xx,zz)
  delta=max(delta,abs(y-yy))
 print(rp,dp,len(a),'fixed XZ/aim/FOV/viewport; maximum change in eye ground:',round(delta,6),'m')
 assert delta<.005
print('D detailed poses',len(events('views')))
assert len(events('views'))==30
tally=0
for path in ['walk','run','side','west']:
 with (root/'logs'/(path+'.csv')).open() as f:
  events_=list(csv.DictReader(f))
 assert all(r['grounded']=='true' for r in events_)
 assert all(int(a['tick'])+1==int(b['tick']) for a,b in zip(events_,events_[1:]))
 coords=[[float(r[k]) for k in ('x','y','z')] for r in events_]
 peak=max(math.dist(a,b)for a,b in zip(coords,coords[1:]))
 assert peak<.11
 print(path,len(events_),'consecutive samples. No unsupported braking or movement tick; max step %.4f'%peak)
 tally+=len(events_)
print('TOTAL',tally,'grounded player positions, including turns and braking')
