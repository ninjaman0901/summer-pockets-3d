#!/usr/bin/env python3
"""Standalone shallow forest spring study for G/H. Never edits the project.
python3 -B rill.py PROJECT /tmp/empty [--input /tmp/stage/KamomeCove.glb]
Same raised woodland survey required. Preserves any intact project shaders or emits the embedded defaults.
"""
import os,sys,math,json,argparse,random,struct,hashlib
from pathlib import Path
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
sys.dont_write_bytecode=True
pa=argparse.ArgumentParser(description=__doc__);pa.add_argument('project',type=Path);pa.add_argument('out',type=Path);pa.add_argument('--input',type=Path)
A=pa.parse_args();root=A.project.resolve(strict=True);output=A.out.resolve();here=Path(__file__).resolve().parent
if not output.is_relative_to('/tmp') or output.is_relative_to(root) or A.out.is_symlink() or not output.parent.is_dir() or output.exists() and (not output.is_dir() or any(output.iterdir())):sys.exit('Only a fresh /tmp output folder is allowed.')
assets=root/'assets/village';src=(A.input or assets/'KamomeCove.glb').resolve(strict=True)
sys.path.insert(0,str(root/'tools'))
import numpy as np
from anime_mesh_lib import MeshBuilder,rgb,mix_rgb,shade
from ground_sampler import GLB,GroundSampler
from math import sin,cos,pi,tau,hypot
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(key):return json.loads((assets/(key+'.json')).read_text(encoding='utf8'))
def rd(v,n=5):return np.round(np.asarray(v,float),n).tolist()
def length(v):return float(np.linalg.norm(v))
def smooth(a,b,x):
 u=max(0.,min(1.,(x-a)/(b-a)));return u*u*(3.-2.*u)
def footprint(q):return np.asarray(q)[...,[0,-1]]
def dists(q,poly):
 p=footprint(np.asarray(poly,float));d=p[1:]-p[:-1];q=footprint(np.atleast_2d(q))
 if len(d)==0:return np.linalg.norm(q-p[0],axis=1)
 u=q[:,None]-p[:-1];t=np.clip(np.sum(u*d,axis=2)/np.maximum(1e-9,np.sum(d*d,axis=1)),0,1)
 return np.min(np.linalg.norm(u-t[...,None]*d,axis=2),axis=1)
def unit(p):return np.array(p)/np.linalg.norm(p)
o=load('kamome_route_waypoints');c=np.asarray(o['glades']['c'],float);K=np.array(o['walk_waypoints'],float)
coast=[q for r in load('coast_walk')['loop'] if r['key'] in ('wharfwest','forestpass_walk','naruse_orchard','courtyard_west') for q in r['points'] if -336.<q[0]<-252.]
spr=load('kamome_cove_sprays')
source_hash=sha(src)
g=GLB(src);C='KamomeSolids-colonly'
def local(key):
 t=g.read(key)[g.read(key,'indices')].astype(float)
 s=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 x,y,z=t.transpose(2,0,1)
 return t[(s[:,1]>1.e-7)&(x.min(1)<-296.)&(x.max(1)>-308.4)&(z.max(1)>108.9)&(z.min(1)<119.3)&(y.min(1)>16.)]
T=local(C);vis=local('GrassTerrain')
signatures=lambda t:set(tuple(sorted(map(tuple,f))) for f in t)
assert signatures(T)<=signatures(vis),'collision and rendered glade must use identical faces'
# In this patch G/H share an actual dipped woodland shelf, not the old ground underneath it.
a0=T[:,0];b0=T[:,1]-a0;c0=T[:,2]-a0;den=b0[:,0]*c0[:,2]-b0[:,2]*c0[:,0]
def ground(x,z):
 dx=x-a0[:,0];dz=z-a0[:,2]
 u=(dx*c0[:,2]-dz*c0[:,0])/den;v=(b0[:,0]*dz-b0[:,2]*dx)/den
 good=(u>=-1e-5)&(v>=-1e-5)&(u+v<1.00001)
 assert good.any(),(x,z,'outside supported glade')
 return float(np.max((a0[:,1]+b0[:,1]*u+c0[:,1]*v)[good]))
def P(x,z,h=0):return np.array([x,ground(x,z)+h,z])
# Series of riffles and small pools descending west. First and last planes end below the soil.
knots=np.array([[-298.17,22.355],[-298.68,22.352],[-299.45,22.332],[-300.02,22.291],[-300.67,22.18],
 [-301.10,22.112],[-301.64,22.019],[-302.12,21.940],[-302.82,21.808],[-303.37,21.704],
 [-304.04,21.544],[-304.65,21.425],[-305.17,21.319],[-305.72,21.217],[-306.22,21.071]])
assert np.all(np.diff(knots[:,1])<0)
def stage(x):return float(np.interp(-x,-knots[:,0],knots[:,1]))
def clip(q,fun):
 out=[]
 for a,b in zip(q,q[1:]+q[:1]):
  r0=fun(a);r1=fun(b)
  if r0>=0:out.append(a)
  if (r1>0 and r0<0) or (r1<0 and r0>0):out.append(a+(b-a)*(r0/(r0-r1)))
 return out
def strips(bias=0.):
 out=[]
 for (p,y),(q,h) in zip(knots,knots[1:]):
  for f in T:
   if f[:,0].max()<q or f[:,0].min()>p:continue
   pts=list(f)
   for fn in (lambda v:p-v[0],lambda v:v[0]-q,lambda v:v[2]-110.19,lambda v:115.86-v[2],lambda v:stage(v[0])-v[1]+bias):
    pts=clip(pts,fn)
    if len(pts)<3:break
   if len(pts)<3:continue
   for j in range(1,len(pts)-1):
    a,b,c=pts[0],pts[j],pts[j+1]
    if np.cross(b-a,c-a)[1]>1.e-8:out.append([a,b,c])
 # The retaining skirt beyond the north rim also dips below the nominal
 # profile. Never let it enter the brook. Select the connected basin only.
 tab={}; adj=[set() for t in out]
 for j,f in enumerate(out):
  for e in f:
   key=tuple(np.rint(e*1.e5).astype(int))
   if key in tab:
    adj[j].add(tab[key]);adj[tab[key]].add(j)
   else:tab[key]=j
 unused=set(range(len(out)));runs=[]
 while unused:
  seed=unused.pop();visit=[seed];run={seed}
  while visit:
   k=visit.pop()
   for h in adj[k]&unused:
    unused.remove(h);visit.append(h);run.add(h)
  runs.append(run)
 best=max(runs,key=len)
 return np.array([out[k] for k in sorted(best)])
q=intersections=strips()
assert len(q)>10
def onwater(p):return np.array([p[0],stage(p[0]),p[2]])
water=np.array([[onwater(p) for p in f] for f in q])
depth=(water-q)[:,:,1]
sq=np.cross(water[:,1]-water[:,0],water[:,2]-water[:,0])[:,1]*.5
flat=q.reshape(-1,3)

assert np.min(depth)>-1e-6 and np.max(depth)<.15
def contour(x):
 # Exact plane/mesh cut, not a forced width. Find the connected wet interval.
 hits=[]
 for tri in q:
  if tri[:,0].max()<x or tri[:,0].min()>x:continue
  for a,b in zip(tri,np.roll(tri,1,axis=0)):
   if abs(a[0]-b[0])<1.e-9:continue
   t=(x-a[0])/(b[0]-a[0])
   if -.000001<=t<=1.000001:hits.append(a[2]+(b[2]-a[2])*t)
 return (float(min(hits)),float(max(hits))) if hits else (None,None)
if os.environ.get('RILL_PROFILE')=='1':
 print('triangles',len(T),len(q),'water',rd(flat.min(0)),rd(flat.max(0)),'maxdepth',round(float(depth.max()),4),'area',round(float(sq.sum()),3))
 for x in np.arange(-298.20,-306.28,-.25):
  a,b=contour(x)
  if a is None:continue
  errs=[stage(x)-ground(x,z) for z in np.linspace(a,b,33)]
  print('%7.2f  wet z%8.3f..%8.3f width%5.2f Y%6.3f depth[%6.3f,%6.3f] edge%6.3f'%(x,a,b,b-a,stage(x),min(errs),max(errs),max(abs(errs[0]),abs(errs[-1]))))
# Four materials, no collision nodes, no changes to existing soil vertices.
WATER='RillWater';STONE='RillStone';SEDGE='RillSedge';GRAVEL='RillGravel'
r=random.Random(41003);m=MeshBuilder(seed=41003)
def triangle(key,pts,colors):
 a,b,c=pts
 if np.linalg.norm(np.cross(b-a,c-a))>1.e-9:m.face(key,colors[0],pts,vcols=colors)
for t,q0,depths in zip(water,q,depth):
 # The shader decodes depth from the low-red green-blue fallback vertex pigment.
 watercolors=[(.037+.124*min(1.,max(0.,d/.11)),.388,.354) for d in depths]
 triangle(WATER,list(t),watercolors)
def under(f):
 points=[];colors=[]
 for v in f:
  x,y,z=v;d=stage(x)-y
  # The optical veil is seated on the actual triangle, feathered just under dry ground.
  off=.008+min(0.,d)*.61
  points.append(v+[0,off,0])
  w=smooth(-.017,.077,d)
  c=mix_rgb('b8ab89','527565',w)
  colors.append(shade(c,.91+.10*sin(x*6.17+z*3.71)+.09*cos(z*7.61)))
 triangle(GRAVEL,points,colors)
for f0 in q:under(f0)
for f0 in strips(.028):
 pts=clip(list(f0),lambda v:v[1]-stage(v[0]))
 for j in range(1,len(pts)-1):
  tri=[pts[0],pts[j],pts[j+1]]
  if np.cross(tri[1]-tri[0],tri[2]-tri[0])[1]>1.e-8:under(tri)
# Rounded, weathered granite with embedded toes. Bank groups leave two open hand-sized
# crossing gaps, rather than a pair of evenly spaced rows or a manufactured retaining wall.
rocks=[];rr=r.uniform
def stone(x,z,ax,az,h,pigment=None,kind='bank'):
 detail=kind!='chip'
 if min(dists([[x,z]],c))<.92+max(ax,az):return False
 pigment=pigment or r.choice(['c9c3a0','ddd3b8','b7b19b','b4aa87','c8c4ae','d5ceb0'])
 origin=P(x,z);phase=rr(0,6.28);yaw=rr(-1.1,1.1);co,si=cos(yaw),sin(yaw)
 bands=[(-.43,.66),(.05,1.),(.58,.94),(.87,.677)] if detail else [(-.50,.83),(.24,1.),(.83,.58)]
 sides=(12 if ax>.29 else 9) if detail else 6
 tilt=rr(-.08,.08)
 points=[];normals=[];colors=[]
 def push(pt,n,b):
  u=stage(pt[0])-pt[1]
  wet=smooth(-.034,.023,u)
  edge=.5+.5*sin(pt[0]*9.1+pt[2]*11.7+sin(phase+pt[1]*12.))
  moss=smooth(.69,1.,edge)*(1.-smooth(.29,.94,b))*.58
  color=mix_rgb(pigment,'717c45',moss)
  color=mix_rgb(color,'365849',wet*.67)
  c=shade(color,min(1.17,(.76+.28*b+rr(-.04,.073))))
  points.append(pt);normals.append(unit(n));colors.append(c)
 for j,(b,w) in enumerate(bands):
  for i in range(sides):
   ang=tau*i/sides+phase+.085*j
   radius=w*(1.+.077*cos(3.1*ang+phase)+.053*sin(5.*ang-.6*phase)+rr(-.027,.027))
   px=ax*radius*cos(ang);pz=az*radius*sin(ang);dx=px*co-pz*si;dz=px*si+pz*co
   value=h*(b+tilt*cos(ang)+rr(-.036,.046))
   y=ground(x+dx,z+dz)
   pt=np.array([x+dx,y+value,z+dz])
   nx=cos(ang)*co/ax-sin(ang)*si/az;nz=cos(ang)*si/ax+sin(ang)*co/az
   push(pt,np.array([nx,(b-.17)*1.43/h,nz]),b)
 top=len(points);push(origin+[ax*.027,h,-az*.058],np.array([-.12,1.,.053]),1.)
 bottom=len(points);push(origin-[0,h*.52,0],[0,-1,0],-.5)
 # Shared, properly oriented normals reduce faceting. No geometry hovers above the existing soil.
 vv,nn,cc,ii=m.groups[STONE];ofs=len(vv);vv.extend(points);nn.extend(normals);cc.extend(colors)
 def face(a,b,c):
  p0=points[a];norm=np.cross(points[b]-p0,points[c]-p0)
  if norm@(normals[a]+normals[b]+normals[c])<0:b,c=c,b
  ii.extend([ofs+a,ofs+b,ofs+c])
 for i in range(sides):
  k=(i+1)%sides;face(bottom,i,k)
  for j in range(len(bands)-1):
   a=j*sides+i;b=j*sides+k;face(a,a+sides,b+sides);face(a,b+sides,b)
  off=(len(bands)-1)*sides;face(top,off+i,off+k)
 rocks.append([x,z,ax,az,h,kind])
 return True
groups=[
 (-298.47,113.68,.34,.35,.209),(-298.89,113.03,.23,.28,.147),(-299.30,112.55,.28,.32,.19),
 (-299.88,111.82,.51,.345,.224),(-300.37,111.62,.35,.30,.173),(-300.84,111.89,.26,.26,.14),
 (-301.17,111.76,.195,.26,.114),(-301.72,111.36,.30,.26,.159),(-302.20,110.89,.28,.23,.173),
 (-303.16,111.34,.36,.263,.151),(-303.66,111.56,.55,.39,.227),(-304.105,111.805,.26,.25,.159),
 (-304.68,112.27,.38,.41,.201),(-305.12,112.40,.292,.384,.197),(-305.73,112.87,.328,.22,.169),
 (-305.97,113.57,.37,.36,.204),(-306.22,113.99,.51,.387,.23),(-305.82,114.52,.25,.36,.135),
 (-305.53,114.99,.42,.247,.162),(-304.82,115.23,.40,.293,.207),(-304.23,115.09,.25,.272,.139),
 (-303.57,114.82,.288,.277,.156),(-302.969,114.60,.22,.282,.133),(-302.53,114.08,.17,.20,.096),
 (-300.67,114.35,.238,.217,.113),(-300.04,114.63,.224,.176,.147),(-299.66,114.54,.22,.175,.099),
 (-299.03,114.172,.19,.13,.125)]
for spec in groups:stone(*spec)
for v in [(-300.10,113.07,.184,.156,.186),(-300.44,113.41,.13,.161,.152),(-301.04,112.32,.108,.16,.105),
 (-302.36,112.69,.153,.145,.130),(-303.77,113.22,.217,.177,.183),(-304.19,113.80,.158,.132,.097),(-304.49,114.033,.104,.118,.117)]:
 stone(*v,kind='shoal')
for i in range(118):
 x,z,ax,az,h,kind=r.choice(rocks[:len(groups)+3]);a=r.random()*tau
 x+=cos(a)*ax*rr(.79,1.79);z+=sin(a)*az*rr(.79,1.74)
 if x> -297.91 or x< -306.96 or z<110.25 or z>115.87:continue
 if any(((x-p)/u)**2+((z-q)/v)**2<.72 for p,q,u,v,h,k in rocks):continue
 s=rr(.049,.142);stone(x,z,s,s*rr(.60,1.36),s*rr(.36,.72),kind='chip')
# Low, scattered pebbles are genuinely visible through transparent water; no white foam sheet.
for i in range(224):
 x=rr(-305.93,-298.76);z=rr(111.20,115.06)
 y=ground(x,z)
 if stage(x)-y<.026:continue
 if any(((x-p)/u)**2+((z-q)/v)**2<.94 for p,q,u,v,h,k in rocks):continue
 s=rr(.027,.088)
 stone(x,z,s,s*rr(.6,1.4),s*rr(.28,.66),r.choice(['9f9f7e','b5b299','838671','919477','858e76','b1b49b','d2c2a3']),kind='chip')
# Curved narrow grass blades, folded along the midrib; rooted independently on each bank.
sedges=[]
def sedge(x,z,w):
 if min(dists([[x,z]],c))<1.+w:return
 if stage(x)>ground(x,z)-.019:return
 sedges.append([x,z,w])
 for i in range(r.randint(6,11)):
  a=2.39996*i+rr(-.24,.24);u=np.array([cos(a),0.,sin(a)]);v=np.array([-sin(a),0.,cos(a)])
  base=P(x+rr(-.035,.035),z+rr(-.035,.035),-.031)
  h=w*rr(.73,1.34);reach=w*rr(.47,1.02);width=w*rr(.047,.117)
  tone=r.choice(['94ad53','a3b65c','779748','93ac44','829f4a'])
  left=base-v*width*.39;right=base+v*width*.39
  mid=base+u*reach*.26+[0,h*.73,0];l=mid-v*width;rgt=mid+v*width
  tip=base+u*reach+[0,h*rr(.73,1.18),0];rib=mid-u*.012+[0,.011,0]
  dark=shade(tone,.38);lit=shade(tone,1.19);midh=shade(tone,.87)
  for pts,colors in [([left,right,rib],[dark,dark,midh]),([left,rib,l],[dark,midh,midh]),([rib,right,rgt],[lit,dark,midh]),([l,rib,tip],[midh,lit,lit]),([rib,rgt,tip],[lit,midh,lit])]:
   triangle(SEDGE,pts,colors)
for x,z,w in [(-298.12,113.21,.31),(-299.38,111.79,.21),(-300.31,111.34,.28),(-301.16,111.40,.18),(-302.62,110.62,.196),
 (-303.46,110.86,.292),(-304.51,111.68,.245),(-305.45,112.05,.26),(-305.82,112.36,.33),(-306.55,113.49,.264),
 (-306.15,114.86,.20),(-305.11,115.45,.224),(-303.89,115.249,.188),(-303.59,115.25,.19),(-302.99,115.08,.14),
 (-300.41,114.91,.18),(-299.16,114.78,.145)]:
 for i in range(3):sedge(x+rr(-.116,.116),z+rr(-.096,.096),w*rr(.66,1.06))
# Re-seat only the two overlapping low bushes at run time; no change to any source spray file.
def move(idx,x,z):
 v=spr[idx];h=ground(v[0],v[2]);return [idx,rd(v[:3]),rd(P(x,z,float(v[1])-h))]
shrubs=[move(508,-300.17,110.91),move(509,-304.56,111.30)]
assert np.allclose(np.array([a[1] for a in shrubs])[:,::2],[[-302.68,114.14],[-303.46,113.59]],atol=.07)
# Precise margins and sample traversal from the existing dry arm. Optional, no changes to glades.c.
bankwalk=np.vstack([c[9],P(-301.36,117.82),P(-301.56,116.84),P(-301.69,115.71),P(-301.76,114.80),P(-301.81,114.11)])
def inspect():
 vals=[];offset=[]
 for a,b in zip(bankwalk,bankwalk[1:]):
  line=footprint(b-a);dist=length(line);n=.32*unit([-line[1],line[0]])
  for t in np.linspace(0,1,int(math.ceil(dist/.073))+1):
   x,z=footprint(a+(b-a)*t)
   y=ground(x,z);vals.append([x,y,z])
   for side in (-1,1):offset.append(abs(ground(*(np.array([x,z])+n*side))-y))
 v=np.array(vals);df=np.diff(v,axis=0);gr=np.abs(df[:,1])/np.maximum(np.linalg.norm(footprint(df),axis=1),1.e-6)
 return {'samples':int(len(v)*3),'max_grade':round(float(gr.max()),4),'max_crossfall_m':round(float(max(offset)),4)}
bcheck=inspect()
def emit(name,data):
 with (output/name).open('x',encoding='utf8') as f:json.dump(data,f,separators=(',',':'),ensure_ascii=False,allow_nan=False)
output.mkdir(mode=0o700,exist_ok=True)
for sub in ['assets/village','scripts','lighting']:(output/sub).mkdir(parents=True)
# Native glTF fallback remains translucent even without the optional Godot effect.
fp=output/'assets/village/ForestRill.glb'
m.export(fp);blob=GLB(fp);doc=blob.doc
for material in doc['materials']:
 if material['name']==WATER+'Mat':
  material['alphaMode']='BLEND';material['pbrMetallicRoughness'].update(baseColorFactor=[1.,1.,1.,.51],roughnessFactor=.42)
js=json.dumps(doc,separators=(',',':'),allow_nan=False).encode('utf8');js+=b' '*(-len(js)%4)
binbuf=blob.raw[blob.bin:]
raw=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binbuf),len(js),b'JSON')+js+struct.pack('<I4s',len(binbuf),b'BIN\x00')+binbuf
fp.write_bytes(raw)
done=GLB(fp)
counts={};near={}
for key in done.meshes:
 assert 'col' not in key.lower() and not key.startswith('Pond')
 pts=done.read(key);tri=done.read(key,'indices')
 assert tri.max()<len(pts) and np.isfinite(pts).all()
 counts[key]=int(len(tri));near[key]=round(float(dists(pts,c).min()),4)
 assert near[key]>.80,(key,near[key])
assert set(counts)=={WATER,GRAVEL,STONE,SEDGE}
# Verify all pieces against the reloaded scene, including water boundaries, not just the center.
wat=done.read(WATER)[done.read(WATER,'indices')].astype(float)
opening={};wrong=0
for face in wat:
 for a,b in zip(face,np.roll(face,1,axis=0)):
  v=tuple(sorted((tuple(a),tuple(b))));opening[v]=opening.get(v,0)+1
edges=[np.array(p) for p,mul in opening.items() if mul==1]
shore=np.array([a+(b-a)*t for a,b in edges for t in (0.,.25,.5,.75)])
edge_gap=max(abs(y-ground(x,z)) for x,y,z in shore)
assert edge_gap<.0002,('unseated perimeter',edge_gap)
tripoints=np.vstack((wat.reshape(-1,3),wat.mean(1)))
actual=np.array([y-ground(x,z) for x,y,z in tripoints])
assert min(actual)>-.0001 and max(actual)<.12
basefloor=GroundSampler(root).new(tripoints[:,0],tripoints[:,2])
assert np.max(basefloor-tripoints[:,1])<-.30
assert np.max(np.array([b[1]-ground(b[0],b[2]) for b in done.read(STONE)]))<.26
widths=[];rows=[]
for x in np.linspace(flat[:,0].max()-.013,flat[:,0].min()+.013,37):
 a,b=contour(x);assert a is not None
 y=stage(x);samp=np.array([[x,ground(x,z),z] for z in np.linspace(a,b,17)])
 assert np.min(y-samp[:,1])>-.0001
 widths.append(b-a);rows.append([x,y,a,b,y-samp[:,1].min()])
markers={'main_rail':K[:39],'old_glade_c':c,'portal':K[41:42],'cave':K[41:63],'coastal_walk':coast,'new_tents':[v['center'] for v in o['ep05_study']['tents']]}
clear={key:round(float(dists(shore,points).min()),4) for key,points in markers.items()}
assert clear['old_glade_c']>1.2 and clear['main_rail']>7. and clear['portal']>25.
assert sha(src)==source_hash
views={'rill': [rd(P(-301.56,116.84,.11)),[-302.17,21.97,112.62],59.],
       'rillup':[rd(P(-304.12,116.34,.11)),[-300.93,22.19,112.90],60.]}
qa={'purpose':'EP05 09:45–10:10 shows clear shallow water, pale rounded stones and a wooded bank. This location, distance and dimensions are a playable interpolation; no proof of proximity to track, tents or portal.',
'origin_glb_sha256':source_hash,'output_sha256':sha(fp),'water_area_xz_m2':round(float(sq.sum()),4),
'water_xz_extent':rd([footprint(flat.min(0)),footprint(flat.max(0))]),'max_depth_m':round(float(max(actual)),5),'max_sample_width_m':round(float(max(widths)),4),
'joined_collider_triangles':len(T),'shore_probes':len(shore),'max_shore_gap_m':round(float(edge_gap),8),
'minimum_clearance_xz_m':clear,'dry_glade_c_clearance_by_mesh_m':near,'counts':counts,'stone_clusters':len(rocks),'sedge_tufts':len(sedges),
'water_cross_section_names':['x','stage','north_z','south_z','max_depth'],'water_cross_sections':rd(rows),
'brush_moves_at_runtime_only':shrubs,'bank_walk_from_c9':rd(bankwalk),'bank_static':bcheck,'views':views,
'limits':'No collision, no player or water guard changes. Two low sprays relocated only when loaded. Ground-based offline checks only, not engine or visual validation.'}
emit('rill_qa.json',qa)
# Preserve project-side shader refinements, but self-host the originals if staging from G.
embedded={'forest_rill.gd': 'extends RefCounted\n## Independent H study. Call once AFTER anime_landmarks.dress(cove).\n## The off-axis spring is an authored placement. Its parent and all walking\n## geometry are unchanged. --no-rill leaves the original two brushes in place.\nconst PATCH = preload("res://assets/village/ForestRill.glb")\nconst WATER = preload("res://lighting/rill_water.gdshader")\nconst EARTH = preload("res://lighting/rill_earth.gdshader")\nconst BRUSHES = %SHRUBS%\n\nstatic func mount(cove:Node3D) -> void:\n\tif "--no-rill" in OS.get_cmdline_user_args() or cove.has_node("ForestRill"):\n\t\treturn\n\tvar stream := PATCH.instantiate() as Node3D\n\tstream.name = "ForestRill"\n\tfor child in stream.find_children("*","MeshInstance3D",true,false):\n\t\tvar mesh := child as MeshInstance3D\n\t\tvar tag := String(mesh.name)\n\t\tvar mat := ShaderMaterial.new()\n\t\tif tag=="RillWater":\n\t\t\tmat.shader = WATER\n\t\t\tmesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n\t\telse:\n\t\t\tmat.shader = EARTH\n\t\t\tmat.set_shader_parameter("surface_type",1 if tag=="RillStone" else (2 if tag=="RillSedge" else 0))\n\t\t\tif tag=="RillGravel":\n\t\t\t\tmesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF\n\t\tmesh.material_override = mat\n\t\tmesh.lod_bias = 64.0\n\t\tmesh.add_to_group("NorthPaint")\n\tcove.add_child(stream)\n\t# Move two low brush instances from the flooded bed to the opposite bank.\n\t# Check identities by position as well as index. No changes to global scatter data.\n\tvar old := cove.get_node_or_null("AnimeFoliageSprays") as MultiMeshInstance3D\n\tif old==null or old.multimesh==null:\n\t\treturn\n\tfor item in BRUSHES:\n\t\tvar id := int(item[0])\n\t\tif id<0 or id>=old.multimesh.instance_count:\n\t\t\tcontinue\n\t\tvar transform := old.multimesh.get_instance_transform(id)\n\t\tvar p := Vector3(item[1][0],item[1][1],item[1][2])\n\t\tif transform.origin.distance_to(p)<.065:\n\t\t\ttransform.origin = Vector3(item[2][0],item[2][1],item[2][2])\n\t\t\told.multimesh.set_instance_transform(id,transform)\n', 'rill_water.gdshader': 'shader_type spatial;\nrender_mode blend_mix, unshaded, cull_disabled, depth_draw_never;\nuniform int cape_time = 0;\nvarying vec3 patch_pos;\nvarying float fill;\nvoid vertex(){\n\tpatch_pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;\n\tfill = clamp((COLOR.r-.037)/.124,0.,1.);\n}\nvoid fragment(){\n\tvec2 p = patch_pos.xz + vec2(302.,-113.);\n\tfloat t = TIME;\n\tfloat reach = 1.-smoothstep(11.,31.,length(VERTEX));\n\tfloat bow = sin(p.y*3.83 + p.x*1.37 + .64*t);\n\tfloat pulse = sin(p.x*6.91 + .63*bow + 1.73*t);\n\tfloat r1 = sin(17.21*p.x + 3.84*p.y + 1.17*bow + .37*pulse + 2.97*t);\n\tfloat r2 = sin(12.63*p.x - 11.74*p.y + .86*bow + 2.31*t);\n\tfloat fleck = smoothstep(1.44,1.96,r1 + .91*r2 + .19*pulse)*reach;\n\tfloat sky = clamp(.47 + .26*bow + .15*pulse + .081*r2 + .071*r1,0.,1.);\n\tfloat eye = 1.-clamp(abs(dot(NORMAL,VIEW)),0.,1.);\n\tfloat reflectance = .16 + .55*eye*eye;\n\tvec3 water = mix(vec3(.099,.371,.291),vec3(.014,.186,.183),fill);\n\tvec3 canopy = mix(vec3(.054,.192,.094),vec3(.404,.712,.746),smoothstep(.22,.86,sky));\n\tvec3 ink = mix(water,canopy,reflectance)+vec3(.46,.53,.48)*fleck;\n\t// No screen grab, depth texture, or animated displacement at the bank.\n\tif(cape_time==1)ink = ink*vec3(1.07,.725,.583) + vec3(.07,.026,.013);\n\tif(cape_time==2)ink = ink*vec3(.12,.18,.27);\n\tALBEDO = ink;\n\tALPHA = smoothstep(.046,.274,fill)*(.28+.14*fill+.22*eye+.24*fleck);\n}\n', 'rill_earth.gdshader': 'shader_type spatial;\nrender_mode cull_disabled, diffuse_burley, specular_disabled;\nuniform int cape_time = 0;\nuniform int surface_type = 0;\nvarying vec3 patch_pos;\nvarying vec3 brush;\nfloat rill_hash(vec2 p){\n\tvec3 q = fract(vec3(p.x,p.y,p.x+.23)*vec3(.149,.134,.175));\n\tq += dot(q.yzx,q.zxy+31.71);\n\treturn fract((q.x+q.z)*q.y);\n}\nfloat brush_noise(vec2 p){\n\tvec2 k=floor(p);\n\tvec2 s=fract(p);\n\ts=s*s*(3.-2.*s);\n\treturn mix(mix(rill_hash(k),rill_hash(k+vec2(1.,0.)),s.x),mix(rill_hash(k+vec2(0.,1.)),rill_hash(k+vec2(1.)),s.x),s.y);\n}\nvoid vertex(){\n\tpatch_pos = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;\n\tbrush = COLOR.rgb;\n}\nvoid fragment(){\n\tif(!FRONT_FACING)NORMAL = -NORMAL;\n\tvec2 p = patch_pos.xz + vec2(302.,-113.);\n\tvec2 w = p + vec2(.292,.632)*(patch_pos.y-22.);\n\tfloat detail = 1.-smoothstep(8.,22.,length(VERTEX));\n\tfloat leaf = brush_noise(p*1.73+.22*brush_noise(p*4.19));\n\tvec3 c=brush;\n\tfloat glow=.17;\n\tif(surface_type==0){\n\t\tfloat chip=brush_noise(w*12.63+.384*leaf);\n\t\tfloat grain=(brush_noise(35.67*w)-.47)*detail;\n\t\tfloat fleck=smoothstep(.58,.90,chip+grain*.37);\n\t\tfloat drift=sin(p.y*16.17+1.44*sin(p.x*7.3+TIME*1.13)+TIME*.87);\n\t\tfloat crest=sin(p.x*18.21+p.y*8.07+1.55*drift+2.24*TIME);\n\t\tfloat glare=smoothstep(1.26,1.9,drift+crest)*detail;\n\t\tc = mix(c*vec3(.66,.86,.88),vec3(.498,.533,.375),fleck*.64);\n\t\tc += .115*(chip-.5)+.096*grain+vec3(.121,.174,.139)*glare;\n\t\tglow=.36;\n\t}else if(surface_type==1){\n\t\tfloat mineral=brush_noise(w*7.76+.61*leaf);\n\t\tfloat frost=brush_noise(w*30.16)*detail;\n\t\tc *= .854+.238*mineral+.162*frost;\n\t\tc += vec3(.078,.077,.061)*smoothstep(.84,1.32,mineral+.56*frost);\n\t\tglow=.21;\n\t}else{\n\t\tc *= .9+.217*leaf;\n\t\tglow=.129;\n\t}\n\tc=clamp(c*(.866+.205*leaf),vec3(.012),vec3(.844));\n\tif(cape_time==1)glow*=.62;\n\tif(cape_time==2)glow*=.13;\n\tALBEDO=c;\n\tEMISSION=c*glow;\n\tSPECULAR=0.;\n\tROUGHNESS=.981;\n}\n'}
for name,template in embedded.items():
 folder='lighting' if 'gdshader' in name else 'scripts'
 project_source=root/folder/name
 if project_source.is_file():template=project_source.read_text(encoding='utf8')
 (output/folder/name).write_text(template.replace('%SHRUBS%',json.dumps(shrubs,separators=(',',':'))),encoding='utf8')
print('GLADE C margin',near,'water distances',clear,'shore gap',edge_gap,'WALK',bcheck,'VIEWS',views,'low shrubs',shrubs)
