from common import *
J=Path(os.environ['HILL_SOURCE'])
W=P/'proof/hamlets'
root=W/'measure'
def maybe(a):return np.array(a)
def subrange(a):
 x,z=xz(a).T
 return (x>-342)&(x<-190)&(z<=-170)&(z>=-280)
def showline(c,name):
 p=maybe(c);sl=p[subrange(p)];print(name,len(sl),str(np.round(sl[::int(max(1,len(sl)/9))],2).tolist())[:420])
if __name__=='__main__':
 for k in ('route','branch','climb'):showline(read('school_grade')[k],k)
 for i,r in enumerate(read('lower_lane')['paths'][:4]):showline(local(np.array(r)),f'lo{i}')
 for i in ('IslandRingRoad','BeachRoad','JettyLane'):
  p=gl('ground').read(i).reshape(-1,33,3)
  print(p.shape);showline(p[:,16,:].astype(float),i)
 for i,r in read('facades',D).items():
  print(i,*(round(v,2) for v in [*r['anchorXYZ'],r['width'],r['depth'],r['yaw_world_deg']%360]),'door',*[o['s'] for f in r['faces'] for o in f['openings'] if o['type']=='D'])
 print('Gate line',np.round(local(np.array(read('lower_lane')['route']))[::12],2).tolist())
