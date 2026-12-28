from pathlib import Path
import numpy as np,json,os
R=Path(__file__).resolve().parents[2]
dest=R/'proof/weave'
def read(n,dir='assets/village',r=R):return json.loads((r/dir/(n+'.json')).read_text())
def shoot(name,a,b,lit=.3,fov=65):
 v=np.array(b)-a
 if not name.startswith('aerial'):
  a=a+[0,1.08,0];v[1]-=lit
 poses.append([name,*np.round(a,4),*np.round(v,4),fov])
def pt(name,L,s,d=7,lat=0.,lit=.31):
 p=np.asarray(L);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,[0,2]],axis=0),axis=1))]
 def point(u):return np.array([np.interp(u,t,y) for y in p.T])
 a=point(s);b=point(s+d);vec=np.array([b[2]-a[2],0,-b[0]+a[0]]);vec/=max(np.linalg.norm(vec),1.e-6)
 shoot(name,a,b+lat*vec,lit)
def home(name,a,b):
 a=np.array(a,float);b=np.array(b,float);shoot(name,a,b,.24)
def write(k): (dest/(k+'.json')).write_text(json.dumps(poses,indent=1))
j=read('o_lanes');o=read('woven');L=read('lane_walk')['routes'];school=read('hillside_oshort','tests')
shop=np.array(j['porch']);main=np.array(j['shortcut']);street=np.array(o['street'])[::-1];hill=np.array(o['hill']);toe=np.array(j['toe_to_shop']);bank=np.array(L['west']);ridge=np.array(L['ridge']);down=np.array(L['down'])
def sky():
 for name,a,b in [('aerialBlock',[74,244,400],[4,6,177]),('aerialAbove',[-19,236,182],[-18,0,177]),('aerialHouse',[-74,71,265],[-25,4,214]),('aerialHarbor',[-38,228,138],[-86,8,-115]),('aerialShore',[-46,87,-320],[-95,0,-200]),('aerialK',[-263,96,-285],[-257,14,-176]),('aerialBoth',[-176,723,95],[-243,5,-30]),('aerialShop',[54,98,342],[19,10,228]),('aerialOld',[-517,158,-445],[-524,6,-286]),('aerialGate',[117,92,262],[56,6,180]),('aerialRise',[-16,65,157],[-75,7,163])]:home(name,a,b)
def resident():
 home('porch',shop[0],shop[3])
 for i,s in enumerate([4,13,18.8,23,29,35,40,46,52,57,62,66,70]):pt('q'+str(i),main,s,6.75,0.,.61)
 for i,s in enumerate([0,4,11,18,25,34,41,48,54,61,67,72]):pt('g'+str(i),street,s,7.32,-.23,.67)
 for i,s in enumerate([72,62,52,39,30,20,7]):pt('l'+str(i),street,s,-6.7,.41,.36)
 for i,s in enumerate([0,5,14,25,36,48,63,73,87,101,115]):pt('h'+str(i),hill,s,7.4,0,.59)
 for i,s in enumerate([122,99,72,38,28,12]):pt('b'+str(i),hill,s,-7.2,0,.35)
 home('hut',hill[-1],[-107.,36.36,135.3]);home('gate',[-31.,4.65,181.42],[-23,4.35,182])
 q=[p for p in poses if p[0] in ['porch','q1','q2','q3','q4','q6','q8','q11','q12','g0','g2','g4','g5','g7','g8','g9','g11','l1','l3','h0','h2','h3','h6','h8','h9','h10','b1','b5','hut']]
 (dest/'inspect.json').write_text(json.dumps(q))
def moved():
 for i,s in enumerate([0,24,50,60,69.3,80,95]):pt('w'+str(i),np.vstack([bank,ridge[1:]]),s)
 for i,s in enumerate([1,18,31,42,57,70,83]):pt('u'+str(i),ridge,s)
 for i,s in enumerate([0,21,38,51,64]):pt('d'+str(i),down,s)
 for i,s in enumerate([3,19,36,46,56,65]):pt('t'+str(i),toe,s)
 for i,s in enumerate([0,11,26]):pt('backshop'+str(i),toe[::-1],s)
 home('shophouse',toe[-5],[23.58,4.9,245.74])
 home('torii',L['alley'][0],L['alley'][-1])
def beach(site,prefix):
 d=read('terrain_contract',r=site);j=np.array(d['trails']['BeachRoad']);w=np.array(d['trails']['BeachWalk']);i=np.argmin(np.linalg.norm(j-w[0],axis=1));arm=np.array(school[1][1])
 if prefix=='n':
  s=np.array(d['ring_centerline_xyz']);k=np.argmin(np.linalg.norm(s-[-45,4.3,-135],axis=1));j0=np.argmin(np.linalg.norm(s-[-8,6.5,5],axis=1));print('old',j0,k,len(s))
  arm=s[j0:k-1:-1] if j0>k else np.vstack([s[j0::-1],s[:k-1:-1]])
 for h,s in enumerate([0,28,46,62,75,85,99,115,132,148,166]):pt('inland'+str(h),arm,s)
 for h,s in enumerate([1,23,39,55,74,84,100]):pt('shore'+str(h),j,s)
 path=np.vstack([j[:i],w])
 pt('sand',path[::-1],14,-6)
 home('salon',w[-1],w[-1]+np.array([-21.,1.9,-9.]));home('mole',w[-1],w[-1]+np.array([4.,.7,-28.]))
 for h,s in enumerate([5,12,30,44,66,95,111]):pt('school'+str(h),school[2][1],s)
poses=[];sky();resident();write('village')
poses=[];moved();beach(R,'o');write('arrival')
poses=[];sky();beach(Path(os.getenv('N',R.parent/'Summer-Pockets-3D-P1-SouthReach-Preview')),'n')
poses=[v for v in poses if not v[0].startswith('school')];write('old')
