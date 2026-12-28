"""Use constrained elevations and reset low bracken to the final hill.
Preserve crowns as coherent wholes; never estimate using a scale as Z."""
from common import *
import bank_apply
from hashlib import sha256
raw=Path(os.environ.get('HILL_STRUCTURAL',A))
m=GLB(raw/'CampusEntryGround.glb')
assert bank_apply.apply(m).sum()>1000
save(m)
ref=Field(I,'ground CampusEntryGround');f=Field(A,'ground CampusEntryGround')
orig=read('campus_crowns');leaves=np.array(orig)
s=gl('LowerPoolLane')
st=gl('LowerPoolLane',False)
def readtrees(g):
 return local(g.read('ForestBark')).reshape(-1,300,3)
def tips(g,cp):
 ok=np.ones(len(cp),bool)
 for b in readtrees(g):
  tip=b[54:60].mean(0)
  d=lens(tip-cp[:,:3]);i=d.argmin()
  assert d[i]<.001 and ok[i]
  ok[i:i+12]=False
 return ok
spr=tips(s,leaves)
cur=np.asarray(read('campus_crowns',raw))
backup=cur[~tips(st,cur)]
keep=(leaves[:,0]>-304)&(leaves[:,0]<-245)&(leaves[:,2]>-213)&(leaves[:,2]<-175)
zz=leaves[keep & spr].copy()
axis=np.array(read('spine',W)['middle'])
lowrow=np.array(read('threshold_spines',A)[0]['anchor']) if False else read('lower_lane',A)['plot_details']
old=ref(zz[:,:3]);new=f(zz[:,:3]);change=new-old;zz[:,1]+=change
clr=foot(zz[:,:3],axis,7.)[0]
rad=np.maximum(zz[:,3],zz[:,5])
too_close=clr<1.09+1.04*rad
for i in range(14):
 lot=lowrow[i];cx,cz,w,t,y=lot['pad'];u=radians(lot['yaw']);si,co=sin(u),cos(u)
 uv=np.abs((zz[:,[0,2]]-[-297-cx,-146-cz])@np.array([[co,-si],[si,co]]))
 near=lens(np.maximum(0,uv-[w,t]))<.127+.9*rad
 too_close|=near&(abs(new-(26.4+y))<2.5)
above=zz[:,1]-new
cut=too_close&(above<3.9)
cut|=(abs(change)>.15)&(above>zz[:,4]*1.45)&(above>1.)
print('low shrubs',len(zz),'moved',sum(abs(change)>.01),'retired',sum(cut),'tree sprays',len(backup))
joined=np.vstack([backup,leaves[spr & ~keep],zz[~cut]])
wr('campus_crowns',put(joined))
# Recheck eye-profile and exposed rim centres after settling.
a=arc(axis);n=np.gradient(xz(axis),axis=0);n=n[:,::-1]*[-1,1]/lens(n)[:,None]
def strand(s,w):
 q=np.array([np.interp(s,a,c) for c in xz(axis).T]).T
 l=np.array([np.interp(s,a,c) for c in n.T]).T
 road=f(q);toe=f(q+w*l)
 return q,road,toe
v=np.arange(25.,63.,2.)
s,road,pos=strand(v,1.04)
neg=strand(v,-1.04)[2]
print('s, x,z, h, left, right, left drop2, right drop2')
print(np.round(np.c_[v,s,road,pos-road,neg-road,strand(v,2.4)[2]-road,strand(v,-2.4)[2]-road],2))
