"""Sections through existing trail, using the direction of two-metre chords.
Ground only, no collisions with other objects. 0.1m cross-section samples. Slope
is the gradient over one metre, not the game's physics threshold."""
from explore import *
import json
r=json.load(open(A/'mountain_route.json'))
v=np.asarray(r['centerline']);s=np.asarray(r['stations_m'])
def cut(p,dir):
 u=np.arange(-800,801)*.1;q=p+u[:,None]*dir
 y=f(q)
 grad=np.hypot(f(q+[.5,0])-f(q-[.5,0]),f(q+[0,.5])-f(q-[0,.5]))
 good=(grad<=.25)&(np.abs(y-y[800])<=5)
 left=np.cumprod(good[:800][::-1]).sum()*.1
 right=np.cumprod(good[801:]).sum()*.1
 v=np.round(y[np.arange(400,1201,100)]-y[800],1)
 print(f'{p[0]:7.2f} {y[800]:6.2f} {p[1]:7.2f} | {left:5.1f}+{right:5.1f} = {left+right:5.1f} |',v)
print('s / x y z     | L + R width (grade <=25%) | dY relative center every 10m from -40m to +40m')
for d in [135,145,153,165,170,175,180,185,190,195,201,206]:
 i=abs(s-d).argmin();p=v[i,[0,2]]
 delta=(v[min(len(v)-1,i+4)]-v[max(0,i-4)])[[0,2]]
 dir=np.asarray([-delta[1],delta[0]])/np.linalg.norm(delta)
 print(d,end=' ');cut(p,dir)
trees=json.loads((A/'mountain_grove.json').read_text())['trees']
old=next((t['p'] for t in trees if t['id']=='OldCrown'),[-103,46,118.3])
ax,ay,az=(map(float,sys.argv[1:4]) if len(sys.argv)>1 else old)
for a in [(ax,az),(-80,-116)]:
 for b in [[0,1],[1,0]]:
  print(b,end=' ');cut(np.asarray(a),np.asarray(b))
