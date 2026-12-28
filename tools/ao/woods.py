"""Refresh the whole canopy along the edge of the upland at actual contact elevation.
No scenery cards. Grassland is an irregular hole in a forest, not a solid wall of trees.
Three distinct elevations: young shore buffer, high rear stand, open meadow margins.
"""
from earth import *
import hashlib,re
f=Field(A,'ground MountainTrail')
def in_zone(x,z):
 return (x>-148)&(x<-40)&(z>87)&(z<128.5)
g=GLB(I/'AnimeTerrainDressing.glb')
ed={}
for k in ['Stonework','TimberWood']:
 p=g.read(k);t=g.read(k,'indices');m=p[t].mean(1);xx,yy,zz=m.T
 keep=~in_zone(xx,zz)
 # Expand whole props crossing cleanup boundary by welded physical vertices.
 if k=='Stonework':
  _,wi=np.unique(p.round(4),axis=0,return_inverse=True)
  wi=wi.reshape(-1)[t]
  while True:
   grow=~np.isin(wi,np.unique(wi[~keep])).any(1)
   if np.array_equal(grow,keep):break
   keep=grow
 print(k,'old faces cleared',(~keep).sum())
 print('cross border',np.unique(in_zone(p[t][:,:,0],p[t][:,:,2]).sum(1),return_counts=True))
 trim(g,k,keep,ed)
save(g,ed,A/'AnimeTerrainDressing.glb')
r=read('anime_terrain_sprays');new=[row for row in r if not in_zone(row[0],row[2])]
write('anime_terrain_sprays',new)
for nm in ['AoBend','AoCitron']:
 dest='res://assets/village/'+nm+'.glb'
 tmp=(I/'AnimeTerrainDressing.glb.import').read_text()
 tmp=re.sub('uid=".*"\n','',tmp).replace('AnimeTerrainDressing',nm).replace('613fbfef87a2660efb705216f2980876',hashlib.md5(dest.encode()).hexdigest())
 tmp=tmp.replace('embedded_image_handling=1','embedded_image_handling=3').replace('generate_lods=true','generate_lods=false').replace('force_disable_compression=false','force_disable_compression=true')
 out=A/(nm+'.glb.import')
 if not out.exists():out.write_text(tmp)
rng=np.random.default_rng(15368288)
poles=np.asarray(read('ao_poles',A))
hold=np.vstack([poles[:,[0,2]],xz([o['p'] for o in read('mountain_grove',A)['trees']])])
# Deliberately offset mature stems near the interior bends; a gap either side of each.
anchors=np.asarray([[-130.65,127.1],[-139.6,127.3],[-135.95,123.6],[-129.4,120.5],[-138.5,119.35],[-132.7,114.35],[-134.5,108.3],[-139.1,112.4],[-138.7,108.2],[-127.5,105.35],[-127.9,117.6],[-122.3,103.3],[-123.5,119.5],[-112.35,97.9],[-99.,124.75],[-107.1,123.55]])
uniform=rng.uniform
q=np.vstack([anchors,uniform([-151.8,89.2],[-43.,129.13],(3800,2))]);x,z=q.T
d=foot(x,z,gray,5)[0];b=foot(x,z,branch,4.2)[0];m=meadow(x,z)
y=f(q);hs=norm(np.stack([f(q+[dx,dz])-f(q-[dx,dz]) for dx,dz in [(.27,0),(0,.27)]],1))/.54
ok=(d>2.67)&(b>1.82)&(hs<1.5)&(y>31.)&(m>.8)&(z<128.2)
ok[:len(anchors)]=(d[:len(anchors)]>2)&(b[:len(anchors)]>1.68)
# Leave the old C07 roof and the spring as they are, and keep a diagonal stepping gap.
ok &= ~((x< -86.)&(x> -119.)&(z>126.35))
ok &= ~((x< -144.2)&(z>114.))
sel=[];stands=[];stems=[]
for i in np.flatnonzero(ok):
 p=q[i]
 hard=i<len(anchors)
 span=uniform(1.8,3.85) if not hard else 2.15
 rise=.86*math.sin(x[i]*.37+z[i]*.43)
 amp=2.0 if x[i]< -131 or z[i]>119 else 3.2
 if np.min(norm(hold-p))<1.87:continue
 if len(sel) and np.min(norm(np.asarray(sel)-p)) < span+amp*.065+rise*.44:continue
 sel.append(p)
 h=uniform(7.31,11.92)+1.23*rise+.44*min(8.,43.-y[i])
 if m[i]<2 and not hard:h*=.81
 if z[i]<101 and -117<x[i]<-84:h+=1.2
 if z[i]>121.0 and -111.<x[i]<-101.0:h*=.84
 ht=h+hs[i]*.22
 width=h*uniform(.59,.81)
 stands.append([x[i],y[i]-.05-hs[i]*.185,z[i],ht,width,rng.integers(0,5),uniform(0,math.tau)])
 stems.append([x[i],y[i],z[i],np.clip(h*.017,.105,.32)])
print('trees',len(stems),'x',np.median(np.asarray(stems)[:,[0,2]],0),np.round(np.asarray(stems)[:,[0,2]][:len(anchors)],2))
# Perimeter fern clumps and intermittent strips of field grasses.
sprays=[]
q=uniform([-146.,92.5],[-48.,128.65],(13700,2))
x,z=q.T;y=f(q);b,s,_,_=foot(x,z,branch,5.)
d=foot(x,z,gray,5)[0];m=meadow(x,z)
hs=norm(np.stack([f(q+[dx,dz])-f(q-[dx,dz]) for dx,dz in [(.25,0),(0,.25)]],1))/.5
crowd=(.32+.15*np.sin(x*.85+z*.76)+.15*np.cos(x*.31-z*.68)+.22*np.cos(z*.95))
mead=sm(1.4,-3.3,m)
allowed=(y>34.)&(hs<1)&(d>1.65)&(b>1.02)&(norm(q-xz(shrine))>1.12)&(z<126.25)
allowed&=uniform(0.,1.,len(x))<(.72+crowd*.8)*mix(1.,.52,mead)
for i in np.flatnonzero(allowed):
 h=uniform(.22,.88)*(.73+crowd[i]*.4)*(1.-mead[i]*.68)
 if b[i]<1.65:h*=.74
 if -133.<x[i]<-127. and 114.<z[i]<122.:h*=1.24
 sprays.append([x[i],y[i]-.017,z[i],h,uniform(0,math.tau),int(rng.choice(3,p=[.42,.27,.31] if h>.3 else [.74,.20,.06])),uniform(.8,1.53)])
print(len(sprays),'sprays')
write('ao_woods',dict(upper=np.round(stands,4),stems=np.round(stems,4),sprays=np.round(sprays,4)))
