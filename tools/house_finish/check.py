from bake import *
import itertools,collections,subprocess
G=(D/'hamlet_finish.gd').read_text()
layout={'Timber':6,'Kawara':6,'Eave':1,'Base':2,'Plinth':1,'Posts':1,'Windows':6,'Letterbox':2,'Slats':1,'Planters':5}
A=P/'assets/village'
H=json.loads((A/'hamlets.json').read_text())
L=json.loads((A/'woodlane.json').read_text())
legs=dict(L['door_legs'])
forbidden='StaticBody3D CollisionShape3D Shape3D hull replace_by set_position set_scale surface_set_material .hide() .free( .queue_free .remove_child .create_trimesh_collision'.split()
assert all(a not in G for a in forbidden)
assert 'part.set_surface_override_material' in G
def corners(r):
 x,y,z,w,h,d,tone,pitch=r
 R=np.array([[1.,0.,0.],[0.,np.cos(pitch),-np.sin(pitch)],[0.,np.sin(pitch),np.cos(pitch)]])
 offsets=np.array(list(itertools.product([-.5,.5],repeat=3)))
 return [x,y,z]+(offsets*[w,h,d])@R.T
def jaw(pts):
 return np.stack([pts.min(0),pts.max(0)])
def paths(street):
 segs=[]
 for a,b in zip(street[:-1],street[1:]):
  segs.append(np.linspace(a,b,math.ceil(np.linalg.norm(b-a)/.035)+1))
 return np.concatenate(segs)
watched=[paths(np.array(L['lane']))]
for k,v in legs.items():
 if k.endswith(' door'): watched.append(paths(np.array(v)))
watched=np.concatenate(watched)
checks=0
POT_SIDE={31:0,32:2,33:1,34:-1,37:0,38:-1,39:1,40:2}
for i in PALETTE:
 h=H[i]
 old=read_glb('H_'+h['id'])
 for node in ['Plinth','Planters']:
  for p,t,c in old[node].values():
   x=p[t][:,:,0]
   assert np.all((x>0).all(axis=1) | (x<0).all(axis=1))
   assert (x[:,0]>0).sum()==(x[:,0]<0).sum()
 assert h['id']==('Blue' if i in [31,33,34,38,40] else 'Tile')
 assert 'Veranda' not in old or len(old['Veranda'])==2
 assert all(len(old[k])==n for k,n in layout.items())
 full=np.concatenate([p for node in old.values() for p,t,c in node.values()])
 old_bounds=jaw(full)
 wall=jaw(np.concatenate([p for p,t,c in old['Timber'].values()]))
 assert np.max(abs(wall[1]-wall[0]-[5.855, (5.86 if h['id']=='Blue' else 3.56)+.03,4.506]))<.001
 details,groups=design(i)
 assert all(json.dumps(row,separators=(',',':')) in G for row in details)
 a=np.deg2rad(h['yaw'])
 x,y,z=(watched-h['p']).T
 local=np.column_stack([x*np.cos(a)-z*np.sin(a),y,z*np.cos(a)+x*np.sin(a)])
 local=local[np.hypot(local[:,0],local[:,2])<6.]
 allcorners=np.array([corners(row) for row in details])
 bbs=np.array([jaw(v) for v in allcorners])
 bounds=jaw(allcorners.reshape(-1,3))
 assert (old_bounds[0]<=bounds[0]).all() and (bounds[1]<=old_bounds[1]).all()
 assert (np.array([r[3:6] for r in details])>.005).all()
 for bb,group in zip(bbs,groups):
  if group in ('porch','reed','veranda','hood'):
   # Blank door opening including the actual 1.69m + reveal, 2.52m high.
   assert bb[0,1] >2.35 or bb[0,0]>-.535 or bb[1,0]<-2.245
   # No new barrier in the approach strip to a height of 2.20m.
   if bb[0,1]<2.20: assert bb[0,0]>-.535
  if group in ('trim','storm','visor','gable'):assert max(bb[0,0],-bb[1,0])>2.67
  if group=='gable':
   # Framed vent sits between, not over, original five upright battens.
   for batten in -.23+np.arange(-2,3)*.8928:
    assert batten+.050<bb[0,2] or batten-.050>bb[1,2]
  if group=='porch':assert bb[1,2]<2.935 and bb[0,1]>2.43
  if group=='visor' or group=='storm':assert abs(bb[:,0]).max()<2.945
 # Full door and street footprints, Minkowski expansion of all NEW
 # bounds below a conservative 2.1m head along every trace.
 low=bbs[bbs[:,0,1]<2.215]
 if len(low):
  mask=[0,2]
  q=local[:,None,mask]
  rem=np.linalg.norm(np.maximum(0.,np.maximum(low[None,:,0,:][:,:,mask]-q,q-low[None,:,1,:][:,:,mask])),axis=2)-.29
  assert rem.min()>.30,(i,rem.min())
  worst=rem.min()
 else:worst=100.
 # Detect possible axis-aligned coplanar faces, both new-to-new and
 # new-to-old. Ignore roof slopes and cylindrical bodies in the old kit.
 fixed=[]
 for node in old:
  if 'colonly' in node or node in ['Planters','Eave']:continue
  for k,(p,t,col) in old[node].items():
   if len(p)%24:continue
   for j,b in enumerate(p.reshape(-1,24,3)):
    if any(len(np.unique(np.round(c,5)))!=2 for c in b.T):continue
    fixed.append((node+'/'+k+str(j),jaw(b)))
 same=[]
 for j,(r,bb) in enumerate(zip(details,bbs)):
  if r[-1]:continue
  for s,b in fixed:
   inter=np.minimum(bb[1],b[1])-np.maximum(bb[0],b[0])
   for axis in range(3):
    if min(np.delete(inter,axis))<.001:continue
    if min(abs(bb[:,axis]-b[:,axis]))<.0008:
     same.append((j,groups[j],s,axis))
  fixed.append((groups[j]+str(j),bb))
 for side in (-1,1):
  caps=[bb for bb in bbs if bb[1,0]*side>0 and bb[0,0]*side>0 and bb[1,2]-bb[0,2]>4.28]
  ht=5.86 if h['id']=='Blue' else 3.56
  for y0,y1,x in [(ht-.13,ht,2.72),(.25,.35,2.81)]:
   assert any(bb[0,1]<=y0 and bb[1,1]>=y1 and max(abs(bb[:,0]))>x+.01 for bb in caps)
 checks+=len(local)*len(low)
 print('Hm%d %s, %d pieces; min walk surplus %.3fm; coplanar:'%(i,h['id'],len(details),worst),len(same),same[:20])
print('Static low-trim probes: %d'%checks)
shader=(D/'hamlet_finish.gdshader').read_text()
for stage in ['vert','frag']:
 text=shader[shader.index('uniform vec3'):].replace('varying ',('out ' if stage=='vert' else 'in '))
 if stage=='vert':
  text=text[:text.index('void fragment()')].replace('void vertex()','void main()')
  text='in vec3 VERTEX; in vec3 NORMAL; in vec4 COLOR;\n'+text
 else:
  text=text[:text.index('void vertex()')]+text[text.index('void fragment()'):].replace('void fragment()','void main()')
  text='in vec3 VERTEX; out vec3 ALBEDO; float ROUGHNESS; const bool OUTPUT_IS_SRGB=true;\n'+text
 out=D/('verify.'+stage)
 out.write_text('#version 330 core\n'+text)
 subprocess.run(['glslangValidator',str(out)],check=True,cwd=D)
print('GLSL vertex and fragment bodies compiled after compatibility stub substitution; not a Godot runtime test.')
