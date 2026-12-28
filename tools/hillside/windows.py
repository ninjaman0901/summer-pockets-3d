"""Separate luminous panes from slatted boarding and serving enclosures. All dimensions are world metres."""
from common import *
import build_lane_upper as art
from build_lane_upper import box,beam,tube,face,rgb,shade
from random import Random
art.ORIGIN=np.zeros(3)
art.ROT=np.eye(3)
RAW=Path(os.environ.get('HILL_STRUCTURAL',str(A)))
houses=read('facades',D)
rng=Random(804)
# Put service housings on blank wall instead of the glass. 3 mm daylight at sill closed in the show mesh only.
focus={'Lo02':'R','Lo03':'L','Lo07':'R','Lo08':'L','Lo12':'R','Lo13':'L'}
woods=['4c3731','664637','71503c','533b35','4d3f37','584034','4f3935']
def move(lo):
 file='LowerPoolLane' if lo else 'SchoolApproach'
 m=GLB(RAW/(file+'.glb'));w='HamWood' if lo else 'HamHomes'
 pts=m.read(w); color=m.read(w,'COLOR_0'); cap=m.read('HamStones');ac=m.read('HamStones','COLOR_0'); glass=m.read('HamGlass','COLOR_0')
 roof=m.read('HamRoof' if lo else 'HamRidges','COLOR_0')
 p=local(cap) if lo else cap.copy()
 wld=local(pts) if lo else pts.copy()
 delta=0
 if not lo:
  cap_rgb=ac[12008:18712,:3]
  cap_rgb[:]=np.rint(cap_rgb.astype(float)*[.53,.57,.61])
 else:
  big=np.all(np.abs(ac[:,:3]-rgb('bcb3a1'))<.0001,1)
  ac[big,:3]=rgb('91897f')
  print('paving',sum(big))
 def pigment(c,clr):
  c[:,:3]=rgb(clr) if c.dtype.kind=='f' else np.rint(np.array(rgb(clr))*255)
 if lo:roof[:,:3]*=np.array([.72,.78,.87])
 else:roof[:,:3]=np.round(roof[:,:3].astype(float)*[.83,.9,.95])
 for key,h in houses.items():
  if key.startswith('Lo')!=lo:continue
  o=np.array(h['anchorXYZ']); O=o[::2];a=radians(h['yaw_world_deg']);U=np.array([cos(a),sin(a)]);B=np.array([-sin(a),cos(a)]);A0=h['width']/2;B0=h['depth']/2
  s,e=h['meter_vertex_ids'];e+=1
  assert lens(wld[s:e].mean(0)-h['meter_xyz'])<.0005
  if h['meter_intersects_glass']:
   v=(-.55*B0)-(B0-.46)
   pts[s:e,0]+=(-1 if lo else 1)*v*B[0];pts[s:e,2]+=(-1 if lo else 1)*v*B[1]
   delta+=1
  pigment(color[s:e],rng.choice(['89857e','867d6f','8c8b84','7a8084']))
  diff=p[:,::2]-O; sel=(abs(abs(diff@U)-(A0+.065))<.001)&(abs(abs(diff@B)-(B0+.065))<.001)&(abs(p[:,1]-o[1]-.237)<.001)
  assert sel.sum()==12,(key,sel.sum())
  cap[sel,1]+=.009
  for f in h['faces']:
   for win in f['openings']:
    i=win['vertexStart']
    pigment(glass[i:i+24],rng.choice(['52656a','334955','506377','384a52','506068','5a5a55','7c837e','6b716d','3a4856','576875']))
 save(m)
 print(file,'meters moved',delta)
def joinery(h):
 key=h['id']; x0,y0,z0=h['anchorXYZ'];w=h['width']/2;d=h['depth']/2
 style=h['style'];dark=woods[style];frame=shade(dark,1.34);warm=shade(dark,1.82)
 angle=radians(h['yaw_world_deg'])
 def home(u,y,v):return(x0+u*cos(angle)-v*sin(angle),y0+y,z0+v*cos(angle)+u*sin(angle))
 # utility feed in conduit, tiny rain shield, dark read-out
 b=-.55*d if h['meter_intersects_glass'] else d-.46
 if key in focus or int(key[-2:])%3==2:
  box('Lattice','3e4443',home(-w-.311,1.318,b),(.025,.121,.213),angle)
  box('MetalDrips','5e615c',home(-w-.214,1.54,b),(.247,.046,.396),angle)
  tube('MetalDrips','736f63',home(-w-.133,1.038,b-.05),home(-w-.133,.145,b-.05),.016,5)
  tube('MetalDrips','70655b',home(-w-.145,1.554,b+.025),home(-w-.145,2.759,b+.025),.021,5)
 # distinct sill flashing and three lengths of backing lintel, shadows on south-facing walls
 for j,f in enumerate(h['faces']):
  cx,cz=f['centerXZ'];tx,tz=f['tangentXZ'];nx,nz=f['normalXZ'];yaw=atan2(tz,tx)
  forward=f['key']=='F'; hero=focus.get(key)==f['key']; upstairs=f['level']>1;side=f['key'] in ('R','L')
  def at(t,h,depth):return(cx+tx*t+nx*depth,y0+h,cz+tz*t+nz*depth)
  def stick(t,h,depth,a,b,c,g='Lattice',col=dark):box(g,col,at(t,h,depth),(a,b,c),yaw)
  if not upstairs and (hero or forward or key in focus):
   stick(0,.264,.061,f['halfwidth']*2+.10,.065,.076,'Lattice',dark)
   if hero or (forward and style in [1,4,6]):
    stick(0,2.742,.052,f['halfwidth']*2+.015,.069,.081,'Lattice',frame)
  for n,o in enumerate(f['openings']):
   s=o['s']; span=o['span']; lo,hi=o['dy']; center=(hi+lo)*.5
   door=o['type']=='D'
   if door:
    stick(s,2.063,.188,span+.02,.057,.044)
    stick(s,.98,.188,span+.02,.044,.039)
    stick(s-.117,1.235,.215,.032,.254,.041,'MetalDrips','af9d78')
   else:
    # thinner horizontal glazing bars, asymmetric privacy screens
    if hero or rng.random()>.28:
     stick(s,lo+(hi-lo)*(.705 if upstairs else .655),.133,span-.035,.032,.035,'Lattice',warm)
    mode=(style+j+n+int(key[-2:]))%5
    if not upstairs and (hero or (mode in (0,2) and forward)):
     if key in ('Lo03','Lo07') or mode==2: xstart=-.471; xend=-.028
     elif mode==0 or key=='Lo08':xstart=-.458;xend=.458
     else:xstart=.035;xend=.47
     height=hi-lo-.086
     for a in np.linspace(xstart,xend,max(4,int(span*(xend-xstart)/.108))):
      stick(s+span*a,center,.185,.029,height,.033,'Lattice',frame)
     for b0 in [lo+.127,hi-.132]:
      stick(s+.5*span*(xstart+xend),b0,.211,span*(xend-xstart)+.075,.037,.034,'Lattice',frame)
    if hero and upstairs:
     for a in [-.445,.445]:stick(s+span*a,lo+.174,.26,.034,.39,.034,'MetalDrips','544840')
     stick(s,lo+.355,.26,span-.065,.038,.04,'MetalDrips','544840')
   if upstairs or not (door or hero or (forward and style in (1,5))):continue
   scale=.738 if door else (.588 if key in ('Lo03','Lo08') else .442)
   length=span+.324
   # one sheet with turned edges, exposed rafter, shadow gap & drip; braced at two points above head height
   back=2.626+(rng.random()-.5)*.08;drop=.162*scale
   a=s-length*.5;b1=s+length*.5
   seg=[at(a,back,.018),at(b1,back,.018),at(b1,back-drop,scale),at(a,back-drop,scale)]
   if np.cross(np.subtract(seg[1],seg[0]),np.subtract(seg[2],seg[0]))[1]<0:seg=seg[::-1]
   face('TinEaves',rng.choice(['61656c','5f625f','4a5760','747470','756657','5f6662']),seg)
   face('Lattice',dark,[(x,y-.036,z) for x,y,z in seg[::-1]])
   stick(s,back-drop-.031,scale,length+.052,.087,.059,'Lattice',dark)
   stick(s,back-drop+.016,scale+.022,length+.07,.018,.044,'MetalDrips','a29d92')
   for u in np.linspace(a,b1,5 if hero else 3):
    beam('TinEaves','72726d',at(u,back+.004,.032),at(u,back-drop+.007,scale+.011),.023,.028)
   for t in (a+.076,b1-.076):
    beam('Lattice',frame,at(t,back-.045,.026),at(t,back-drop-.062,scale-.025),.079,.066)
    beam('Lattice',frame,at(t,back-.287,.072),at(t,back-drop-.068,.74*scale),.058,.046)
  if hero and not upstairs and key=='Lo02':
   stick(.90,1.83,.065,.756,.417,.089,'Lattice','352c27')
   for hh in np.arange(1.669,2.025,.064): stick(.9,hh,.118,.725,.028,.059,'Lattice',warm)
 if key in focus:
  for b0 in [-d,d]:
   pipe=d+.617 if abs(h['storeys']-1)<.1 else d+.394
   h0=2.839 if h['storeys']==1 else 5.278
   x=w+.481 if h['storeys']==1 else w+.25
   tube('MetalDrips','4d4c50',home(-x,h0-.04,copysign(pipe,b0)),home(x,h0-.024,copysign(pipe,b0)),.051,7)
   t=copysign(1,b0)
   tube('MetalDrips','7d7669',home(t*(w-.13),h0-.045,t*pipe),home(t*(w-.13),h0-.193,t*(d+.155)),.047,6)
def write():
 for lo in [True,False]:move(lo)
 for h in houses.values():joinery(h)
 art.export(A/'HillsideJoinery.glb')
if __name__=='__main__':write()
