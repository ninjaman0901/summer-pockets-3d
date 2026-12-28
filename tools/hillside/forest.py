"""Unify the two inland hill surfaces with native collisions. Replant only after this step.
No change to tower/gate/rail/sea level. Midway link is a gameplay design, not film geography."""
from common import *
from contextlib import redirect_stdout
os.chdir(B)
import quantify as fit
plate=fit.combined()
os.chdir(P)
for zs,row in read("bank",D).items():
 for xs,high in row.items():
  x,z=int(xs),int(zs); ix=XS.searchsorted(x); iz=ZS.searchsorted(z)
  assert XS[ix]==x and ZS[iz]==z and np.isfinite(plate[ix,iz])
  plate[ix,iz]=high
g=gl('ground');k='IslandGround-col';v=g.read(k)
i=XS.searchsorted(v[:,0]);j=ZS.searchsorted(v[:,2]);y=plate[i,j]
assert np.isfinite(y).all()
changed=abs(v[:,1]-y)>.000001
print('native terrain vertices changed:',sum(changed),'height difference',detail((y-v[:,1])[changed]))
v[changed,1]=y[changed]
normals(g,k,changed)
save(g)
def h(p):
 x,z=p[:,0],p[:,2]
 return np.nan_to_num(fit.h(plate,x,z)-fit.h(fit.ori,x,z))
for key,fields in [('groves',['trees','rocks']),('foothills',['copses','banks']),('cape_woods',['upper','ferns'])]:
 d=read(key)
 for f in fields:
  p=np.array(d[f],float); dy=h(p)
  for row,delta in zip(d[f],dy):
   if abs(delta)>1e-5:row[1]=round(row[1]+delta,5)
  print(key,f,'root shifts',sum(abs(dy)>1e-5),detail(dy))
 wr(key,d)
# Excise six disconnected canopy supports. Their grass skins (not physical terrain) could cover the camera.
g=gl('AnimeTerrainDressing');ed={}
for key,lo,hi,f0,f1 in [('GrassTerrain',0,630,0,1000),('TimberWood',1260,2304,720,1300)]:
 v=g.read(key);t=g.read(key,'indices')
 inside=(t>=lo)&(t<hi)
 assert inside[f0:f1].all() and inside.sum()==3*(f1-f0)
 trim(g,key,~inside.any(1),ed)
save(g,ed)
sprays=read('anime_terrain_sprays')
wr('anime_terrain_sprays',sprays[:86]+sprays[144:])
# Stony shoulder in the same RG soil field as H, extended to the left and north.
branch=np.array([[-194.1852,127.0695],[-197.1,127.24],[-200.3,127.04],[-205.1,124.65],[-209.15,123.17],[-212.8,122.75],[-217.1,124.45],[-221.38,125.50],[-223.95,126.30],[-226.05,127.37],[-227.87,127.62],[-228.82,128.10],[-229.5,128.63],[-229.70,129.18],[-229.48,129.69]])
field=Field(A,'ground MountainTrail');kc=gl('KamomeCove');t=kc.read('KamomeSolids-colonly','indices');field.add('cove',kc.read('KamomeSolids-colonly')[t])
trail=drape(resamp(branch,.44),field)
print('mid slope length',arc(trail)[-1],trail[0],trail[-1],detail(np.diff(trail[:,1])/np.diff(arc(trail))))
x=-234.+np.arange(821)/10
z=118.+np.arange(861)/10
X,Z=np.meshgrid(x,z)
legacy=np.fromfile(B/'lighting/headland_wear.dat',np.uint8).reshape(821,501,2)
ink=np.zeros((861,821,2),np.uint8);ink[40:,320:]=legacy
d,s,_,lat=foot(np.stack([X,Z],-1),branch,3.8)
grain=.035*np.sin(Z*7.65+np.sin(X*16))+.068*np.cos(X*4.2+Z*3.2)
w=.46+.057*np.sin(.97*s)+.13*np.sin(.347*s+1.)**2+.21*sm(4.1,.6,s)
veil=sm(2.35,.65,d+grain)*sm(-1.,.18,s)*sm(39.45,37.,s)
paint=sm(w+.39,w-.23,d+grain)*(.855+.105*np.cos(.675*s+.5))
ink[:,:,0]=np.maximum(ink[:,:,0],np.rint(paint*255).astype('u1'))
ink[:,:,1]=np.maximum(ink[:,:,1],np.rint(veil*255).astype('u1'))
(P/'lighting/headland_wear.dat').write_bytes(ink.tobytes())
w=P/'lighting/headland_wear.gdshaderinc'
w.write_text((B/'lighting/headland_wear.gdshaderinc').read_text().replace('here.x< -201.5','here.x< -233.5').replace('here.z<122.5','here.z<118.5').replace('vec2(202.,-122.)','vec2(234.,-118.)').replace('vec2(501.,821.)','vec2(821.,861.)'))
t=P/'scripts/woodland_street.gd';t.write_text(t.read_text().replace('501*821*2','821*861*2').replace('501,821,false','821,861,false'))
# The same central and eastern routes are used for the atlas; the subtler slope branch stays unmarked.
wr('hillside_paths',dict(middle=read('spine',W)['middle'],branch=put(trail),east=read('branches',D)['EastShortcut']))
wr('midfork',dict(axes=put(branch),profile=put(trail)),W)
guard=P/'scripts/walk_exclusion.gd'
q=guard.read_text();line='\tadd(preload("res://assets/village/mountain_route.json").data.centerline,1.78)'
if 'hillside_paths.json' not in q:
 q=q.replace(line,line+'\n\tvar new_walks:Dictionary=preload("res://assets/village/hillside_paths.json").data\n\tadd(new_walks.middle,.92)\n\tadd(new_walks.east,.83)\n\tadd(new_walks.branch,.91)')
 guard.write_text(q)
