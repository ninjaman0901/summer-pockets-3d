from common import *
F=Field(A,'ground CampusEntryGround');circ=read('spine',W)['middle']
s=gl('LowerPoolLane',False)
p=local(s.read('HamStones'));ix=s.read('HamStones','indices')
# union top of wall and footing outline
import ast
lots=[]
for j in ast.parse((P/'tools/build_campus_singlegrade.py').read_text()).body:
 if isinstance(j,ast.Assign) and getattr(j.targets[0],'id',None)=='lots':lots+=ast.literal_eval(j.value)
 if isinstance(j,ast.AugAssign) and getattr(j.target,'id',None)=='lots':lots+=ast.literal_eval(j.value)
data=read('lower_lane',A)['plot_details']
def rect(cx,cz,w,b,yaw,n=118):
 v=np.linspace(-1,1,n);f=np.ones(n)
 pts=np.stack([np.r_[v,v,f,-f]*w,np.r_[f,-f,v,v]*b],1)
 a=radians(yaw);c=cos(a);s=sin(a)
 return [cx,cz]+pts@np.array([[c,s],[-s,c]])
qsum=[]
for j,(o,t) in enumerate(zip(data,lots)):
 x,z,w,b,top=o['pad'];w=t[2]/2+.46;b=t[3]/2+.44;x,z=-297-x,-146-z;top=26.4+top
 q=rect(x,z,w,b,o['yaw']);h=F(q)
 c=cos(radians(o['yaw']));u=sin(radians(o['yaw']))
 v=(p[:,::2]-[x,z])@np.array([[c,-u],[u,c]])
 inside=(np.abs(np.abs(v)-[w,b]).max(1)<.001)
 a,b=p[inside,1].min(),p[inside,1].max();i=h.argmin()
 print('Lo%02d'%j,'plinth',np.round([a,b],3),'dirt',np.round([h.min(),h.max()],3),'embed',round(h.min()-a,3),'soil too high',round(h.max()-b,3),'at',put(q[i]))
 qsum.append(dict(id=j,height=detail(h),top=b,embed=h.min()-a,emerging=b-h.min(),dirt=h.max()-b))
wr('pads',qsum,W)
line=resamp(circ,.077);tang=np.gradient(line[:,::2],axis=0);normal=tang[:,::-1]*[-1,1]/lens(tang)[:,None]
for offset in np.arange(-.6,.61,.15):
 a=line[:,::2]+normal*offset
 b=F(a);c=F(a+[.02,0]);d=F(a+[0,.02])
 grade=np.degrees(np.arctan(np.hypot(c-b,d-b)/.02)); i=grade.argmax()
 print('offset %.2f'%offset,'deg',detail(grade),'at',put(a[i]),'over35°',sum(grade>35))
