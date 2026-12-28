from layout import *
rng=np.random.default_rng(28122026)
keys=list(facades)
seeds=copy.deepcopy(controls0)
def setat(k,x,y,yaw,road=None):
 i=keys.index(k)-11
 seeds[i]=(x,y,yaw,road or seeds[i][-1])
setat('Lo11',-272.12,201.95,-3,'third')
setat('Sc03',-310.75,202.94,164.36,'ring')
setat('Lo13',-254.36,202.0,88)
setat('Sc05',-303.0,216.95,-13)
setat('Sc06',-296.75,220.87,-72)
setat('Sc08',-278.38,218.36,-139,'west')
setat('Sc07',-286.82,219.27,8,'ring')
setat('Sc09',-287.2,227.45,74,'stone')
setat('Sc10',-301.45,227.28,173)
setat('Sc12',-304.64,238.91,-7)
setat('Sc13',-300.02,246.25,-66)
setat('Sc14',-287.05,245.6,56)
setat('Sc15',-279.01,237.96,55)
setat('Sc16',-270.87,236.08,12)
setat('Sc17',-262.45,238.89,32)
setat('Sc18',-264.29,221.28,-26,'east')
setat('Sc19',-256.5,227.46,-38,'east')
setat('Sc21',-246.98,211.27,24)
setat('Sc22',-234.21,209.25,8)
setat('Sc23',-225.88,210.39,11)
setat('Sc24',-236.91,216.92,78)
setat('Sc25',-235.9,225.49,134)
setat('Sc27',-242.01,235.47,-103)
setat('Sc31',-240.63,253.09,-71)
def compact():
 # solve each row together: opposing roofs must remain separate even at staggered bends.
 full=np.asarray([[*x[:3]] for x in seeds],float)
 wh=np.array([[h['width']*.5+.46,h['depth']*.5+.44] for h in facades.values()])
 S=np.array([h['door']['s'] for h in facades.values()])
 old=profile(seeds)[1]
 def unpack(q):
  a=np.deg2rad(q[:,2]);c=np.cos(a);s=np.sin(a)
  axes=np.stack([np.stack([c,s],1),np.stack([-s,c],1)],1)
  return q[:,:2]*[1,-1],axes
 anchors=np.array([[h['o'][0],-h['o'][1],h['ang']] for h in old.values()])
 mid,axes=unpack(anchors)
 def qroad(r):
  q=r[:,::2]
  return np.vstack([q,(q[1:]+q[:-1])*.5])
 roads=np.concatenate([qroad(r) for r in streets.values()])
 clear=np.concatenate([np.full((len(qroad(r)),),radii[n]) for n,r in streets.items()])
 def one(ii,raw):
  i=ii+11;w=wh[i];p=mid[i]
  O,U=unpack(raw)
  selected=lens(roads-p)<10.5
  local=(roads[selected][None]-O[:,None])@U.transpose(0,2,1)
  delta=abs(local)-w
  sep=lens(delta.clip(0))+np.minimum(0.,delta.max(2))
  mrd=np.min(sep-clear[selected],1)
  selected=(lens(mid-p)<13);selected[i]=False
  r=mid[selected][None]-O[:,None]
  T=axes[selected];R=U[:,None]@T.transpose(0,2,1)[None]
  dp0=abs(r@U.transpose(0,2,1))-w-(abs(R)*wh[selected][None,:,None,:]).sum(3)
  dp1=abs((r[:,:,None,:]*T[None]).sum(3))-wh[selected][None]-(abs(R)*w[None,None,:,None]).sum(2)
  mhs=np.max(np.concatenate([dp0,dp1],2),2).min(1)
  h=seeds[ii];road=xz(streets[h[3]])
  door=O+U[:,0]*S[i]+U[:,1]*(wh[i,1]-.44)
  rel=road[None]-door[:,None]
  nearest=lens(rel).argmin(1);a=rel[np.arange(len(raw)),nearest]
  dy=(a*U[:,1]).sum(1);dx=(a*U[:,0]).sum(1)
  dmin=max(2.27,radii[h[3]]+1.37)
  rise=(raw-full[ii])/[1.55,1.55,9.5]
  loss=(rise**2).sum(1)+.39*(dy-dmin-.52)**2+.37*dx**2
  for val,threshold in [(mrd,.38),(mhs,.78),(dy,dmin)]:
   loss+=np.square((threshold-val).clip(0))*46.+np.square((threshold*.68-val).clip(0))*320.
  return loss
 for scale in [1,.88,.8,.53,.38,.28,.2,.125,.095,.07,.03]:
  for j in rng.permutation(len(full)):
   cand=anchors[j+11]+np.r_[np.zeros((1,3)),rng.standard_normal((85,3))*[1.55,1.55,9.0]*scale]
   cost=one(j,cand);y=cand[int(cost.argmin())]
   if cost.min()>12 and scale<.05:print(keys[j+11],round(cost.min(),2))
   anchors[j+11]=y
   mid,axes=unpack(anchors)
 return [[*np.round(q,3),s[-1]] for s,q in zip(seeds,anchors[11:])]
if __name__=='__main__':
 homes2=compact()
 wr('poses',homes2,D.parent/'hamlets')
 q,r=profile(homes2);review(r);paint(r)
 for k,v in r.items():print(k,'%.2f'%v['pady'], '%.2f'%v['dist'],v['road'])
