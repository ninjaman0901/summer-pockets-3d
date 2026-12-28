"""Static validation of the embedded geometry and route buffers. Does not invoke the engine."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import cv2,math,sys
from orchard_support import *
from math import hypot
cv2.setNumThreads(1)
def height_residual(g,points):
 return np.fromiter((float(y)-g.y(float(x),float(z)) for x,y,z in points),float)
def stats_ink(mod):
 im=cv2.imdecode(np.frombuffer(mod.buf(mod.doc['images'][0]['bufferView']),'u1'),-1)
 assert im.shape==(1024,1024,4)
 tiles=[]
 for i in range(16):
  a=im[256*(i//4):256*(i//4+1),256*(i%4):256*(i%4+1),3]
  # The stem and all substantial branches are part of the same image component.
  threshold=105
  _,lab,counts,c=cv2.connectedComponentsWithStats((a>=threshold).astype('u1'))
  assert lab[245,128]!=0 and not a[:2,:].any() and not a[-2:,:].any() and not a[:,:2].any() and not a[:,-2:].any()
  other=[int(v) for j,v in enumerate(counts[:,4]) if j not in (0,lab[245,128])]
  assert max(other,default=0)<=3,(i,other)
  tiles.append([int(a[245,128]),int((a>104).sum()),sum(other)])
 return tiles
def support(groups,seq,cap,margin=0.):
 """Distance lower bound. For each obstacle and route segment derive the
 separating axis from the segment's closest point to that obstacle's seed.
 Bounding-circle rejection, then project its *entire* XZ convex hull onto that
 axis, counting the transparent areas of every card, with no height allowance.
 This lower bound need not be the exact closest pair; it never overstates it."""
 q=np.asarray(seq)[:,[0,-1]];a=q[:-1];u=np.diff(q,axis=0);w=1./np.maximum((u*u).sum(1),1e-14)
 e=1.e7;root_min=1.e7;near='';solid=1.e7
 for title,p,hull,r in groups:
  delta=p-a;t=np.clip((delta*u).sum(1)*w,0.,1.)
  n=u*t[:,None]-delta
  d=np.hypot(n[:,0],n[:,1])
  if title in cap:
   rad=cap[title];solid=min(solid,float(d.min()-rad))
   root_min=min(root_min,float(d.min()))
  # Continue with very few support values on the narrow overlap only.
  sel=d-r<e
  if not sel.any():continue
  axes=n[sel]/d[sel,None].clip(1e-10)
  diff=d[sel]-(hull@axes.T).max(0)
  if diff.min()<e:
   e=float(diff.min());near=title
 return dict(min_visual_lower_bound_m=round(e-margin,5),limiting_group=near,nearest_root_m=round(root_min-margin,5),
    body_lower_bound_m=round(solid-margin,5),player_gap_lower_bound_m=round(solid-margin-.29,5))
def verify(project,g,w,out):
 out=Path(out);a=Path(project)/'assets/village'
 mod=Glb(out/'assets/village/WestOrchard.glb');qa=read(out/'west_orchard_geometry.json')
 assert sha(g.glb.path)==qa['ground_sha256']
 roots=qa['roots'];caps={};parts={};by_mesh={};face_count=0;vertex_count=0;tiles=stats_ink(mod)
 for key in mod.nodes:
  assert 'col' not in key.lower()
  pts,fi,prim=mod.mesh(key);parts[key]=pts
  normal=mod.accessor(prim['attributes']['NORMAL'])
  assert np.isfinite(pts).all() and fi.max()<len(pts) and np.isfinite(normal).all()
  assert np.abs(np.linalg.norm(normal,axis=1)-1.).max()<1e-5
  aa,bb,cc=pts[fi].transpose(1,0,2);sq=np.linalg.norm(np.cross(bb-aa,cc-aa),axis=1)
  assert sq.min()>1e-9
  by_mesh[key]=dict(vertices=len(pts),triangles=len(fi))
  face_count+=len(fi);vertex_count+=len(pts)
  if 'TEXCOORD_0' in prim['attributes']:
   uv=mod.accessor(prim['attributes']['TEXCOORD_0'])
   assert uv.min()>=0 and uv.max()<=1
   step=12 if key=='Fronds' else 9
   texture_anchor=np.mod(uv[1::step,:]*1024,256)
   assert np.abs(texture_anchor-[128,245]).max()<1.e-7
   assert mod.doc['materials'][prim['material']]['alphaMode']=='MASK'
  if key in ('MikanShoots','MikanFruit') or key.endswith('Needles'):
   res=height_residual(g,pts);by_mesh[key]['min_vertex_above_native_floor_m']=round(float(res.min()),6)
   assert res.min()>.015,(key,res.min())
  if key in ('Fronds','SaltGrass'):
   res=height_residual(g,pts[1::step,:])
   assert abs(res+.036).max()<.0001
   by_mesh[key]['buried_stems']=len(res)
  if key=='TidalGranite':
   res=height_residual(g,pts);by_mesh[key]['highest_above_native_floor_m']=round(float(res.max()),6)
 allpts=np.vstack(list(parts.values()));lo=allpts.min(0);hi=allpts.max(0)
 assert lo[2]>=138. and lo[0]>=-419. and hi[0]<=-348. and hi[2]<=209.5
 groups=[];proof=[];pair_needed=[];basal=[];root_dy=[]
 for j,(what,x,z,spans) in enumerate(qa['spans']):
  point=np.array([x,z]);name=what+'_'+str(j).zfill(3)
  sets={k:parts[k][i:l] for k,(i,l) in spans.items()}
  loc=np.vstack(list(sets.values()))
  hull=cv2.convexHull(loc[:,::2].astype('f4')).reshape(-1,2).astype(float)-point
  r=float(np.linalg.norm(hull,axis=1).max());groups.append((name,point,hull,r))
  if j<len(roots):
   tree=roots[j];p=np.array(tree['xyz']);start,end,rad=tree['capsule']
   root_dy.append(float(abs(p[1]-g.y(x,z))))
   assert tree['species']==what and np.allclose(point,p[::2]) and abs(r-tree['radius_m'])<.0001
   assert g.sample(x,z)[3]==tree['source_face'] and p[1]>1.0
   cap_extent=rad+max(float(np.linalg.norm(np.array(endpoint)[::2]-point))for endpoint in (start,end))
   caps[name]=cap_extent
   for k,v in sets.items():
    if k.endswith('Shoots') or k.endswith('Needles'):
     anchor=v[1::9]
     wood=next(vv for kk,vv in sets.items() if kk.endswith('Wood'))
     # Wood rings for shoot attachments are five points each (trunk = 11 or 12).
     # Test the actual exported ring centroid, not a reconstructed branch path.
     span=np.cumsum(np.vstack([np.zeros((1,3)),wood]),axis=0)
     centers=(span[5:]-span[:-5])/5.
     # Reserve only nearest centimetre cells to reduce the pair-count.
     buckets={}
     for row in centers:
      cell=tuple(np.floor(row*100).astype(int));buckets.setdefault(cell,[]).append(row)
     residuals=[]
     for node in np.unique(anchor,axis=0):
      cell=np.floor(node*100).astype(int);distance=1.e6
      for offset in [(0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,1,0),(-1,1,0),(1,-1,0),(-1,-1,0)]:
       rows=buckets.get(tuple(cell+offset),[])
       if rows:distance=min(distance,float(np.linalg.norm(np.asarray(rows)-node,axis=1).min()))
       if distance<.001:break
      if distance>.001:distance=float(np.linalg.norm(centers-node,axis=1).min())
      residuals.append(distance)
     proof.append([name,len(anchor),len(residuals),round(max(residuals),7)])
   wood=next(val for key,val in sets.items() if key.endswith('Wood'))
   n=11 if what=='mikan' else 12
   seat=height_residual(g,wood[:n])
   assert seat.max()<-.025
   basal.append(float(-seat.max()))
  elif what=='granite':
   res=height_residual(g,loc);assert res.min()<-.10 and res.max()>.025
 assert max(root_dy)<.00001
 assert max(row[-1] for row in proof)<.0025,proof
 # Per-route and closed QA checks. The QA-only free route is included in full.
 checks={name:support(groups,line,caps) for name,line in w.all.items()}
 old=read(w.data/'west_headland_routes.json')
 for name,p in old.get('c452_beach',{}).items():checks['C452_'+name]=support(groups,p,caps)
 if 'west_road_return' in old:checks['W108_return']=support(groups,old['west_road_return'],caps)
 coast=read(a/'coast_walk.json')
 coast_checks={x['key']:support(groups,x['points'],caps,x['width']*.5) for x in coast['loop']+coast['spurs'] if len(x['points'])>1}
 coast_check=min(coast_checks.items(),key=lambda item:item[1]['min_visual_lower_bound_m'])
 min_visual=min(t['min_visual_lower_bound_m'] for t in checks.values())
 min_player=min(t['player_gap_lower_bound_m'] for t in checks.values())
 assert min_visual>.64 and min_player>1.72 and coast_check[1]['min_visual_lower_bound_m']>3.,(checks,coast_check)
 trees,rocks=nearby(project)
 old_tree=min(hypot(p[0]-x,p[1]-z)-r-.40*h for _,p,hull,r in groups for x,y,z,h in trees)
 buildings=read(a/'hamlets.json')+read(a/'sites.json')+read(a/'places.json')
 nearest_lot=min(hypot(p[0]-lot['p'][0],p[1]-lot['p'][2])-r for _,p,hull,r in groups for lot in buildings if 'p' in lot)
 assert old_tree>1.5 and nearest_lot>12.,(old_tree,nearest_lot)
 views={}
 for k,x,z,u,v,yaw,angle in [
   ('orchard_near',-384.34,153.87,-379.52,153.82,1.27,48.),
   ('orchard_climb',-381.85,151.29,-385.3,162.52,1.19,56.),
   ('orchard_branch',-381.73,153.89,-379.7,153.92,1.14,47.),
   ('pine_windows',-401.9,166.7,-409.04,163.93,4.03,64.),
   ('pine_inlet',-357.5,185.6,-352.49,187.39,2.83,62.),
   ('open_south',-387.6,176.35,-389.4,214.15,1.65,58.)]:
  views[k]=[np.round(g.p(x,z,.11),5).tolist(),np.round(g.p(u,v,yaw),5).tolist(),angle]
 report=dict(status='Static exported geometry only, not player, lighting, physics, engine or visual approval. Original conjectural vegetation; no layout or measurements claimed as canon.',
   counts=qa['counts'],vertices=vertex_count,faces=face_count,bounds_xyz=[np.round(lo,5).tolist(),np.round(hi,5).tolist()],
   by_mesh=by_mesh,box_note='A conservative lower bound uses the full exported XZ convex hull for each planted group and every line segment. Transparent card portions are counted as solid, even high above the player. Player width radius 0.29 m, stem bounds include the tilted centreline.',
   minima=dict(visual_clearance_m=min_visual,player_collision_gap_m=min_player,coast_width_adjusted=coast_check,
   H_legacy_root_gap_using_40pct_height_m=round(old_tree,5),H_nearest_lot_center_lower_bound_m=round(nearest_lot,4),root_level_error_m=max(root_dy),
   buried_root_ring_min_m=round(min(basal),5),max_shoot_stem_to_ring_center_m=max(row[-1] for row in proof)),
   route_buffers=checks,
   clipped_ink_tiles=['anchor_alpha','pixels_at_105','outside_linked_ink_pixels'],atlas=tiles,
   anchor_test_labels=['group','shoots','unique_anchor_centres','max_residual_m'],anchors=proof,views_floor_plus_11cm=views,
   hashes={str(p.name):sha(p) for p in [g.glb.path,w.data/'west_headland_routes.json',w.data/'west_headland_qa.json',mod.path,out/'scripts/west_orchard.gd',out/'lighting/west_orchard.gdshader']})
 write(out/'west_orchard_qa.json',report);return report
if __name__=='__main__':
 project,d,steps,out=map(Path,sys.argv[1:])
 result=verify(project,Ground(d),Walks(steps),out)
 print('QA',result['minima'],'triangles',result['faces'])
