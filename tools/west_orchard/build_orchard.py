"""Mikan and wind-pruned coastal pines. Offline static geometry, never imports game code.
Usage: python build_orchard.py /path/to/base /path/to/ground.glb /path/to/west_route_folder /tmp/fresh-output
The QA JSON is external to res://, not loaded during play. Dependencies: NumPy, OpenCV.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1';os.environ['OPENCV_FOR_THREADS_NUM']='1'
import argparse,shutil,sys,cv2
cv2.setNumThreads(1)
from orchard_mesh import *
from anchors import mikan,pines
from tree_forms import mikan as citrus,pine
import herbarium,littoral
def main():
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('project',type=Path)
 cli.add_argument('ground_glb',type=Path)
 cli.add_argument('routes',type=Path)
 cli.add_argument('output',type=Path)
 a=cli.parse_args()
 root=Path(__file__).resolve().parent
 dst=a.output.resolve()
 assert Path('/tmp') in dst.parents and a.project.resolve() not in (dst,*dst.parents) and not dst.exists()
 before=sha(a.ground_glb);g=Ground(a.ground_glb);w=Walks(a.routes);v=Grove();roots=[]
 for kind,group,func in [('mikan',mikan,citrus),('pine',pines,pine)]:
  for x,z,s in group:
   p=g.p(x,z);i=len(roots);v.mark();props=func(g,v,i,p,s);vs,r=v.end(kind,x,z)
   h,gx,gz,fi=g.sample(x,z)
   assert h>1.25
   roots.append(dict(species=kind,xyz=p.tolist(),radius_m=round(r,5),shadow_radius_m=round(s*(1.64 if kind=='mikan' else 2.70),5),
    height_m=round(float(vs[:,1].max()-p[1]),5),source_face=fi,grade_deg=round(math.degrees(math.atan(hypot(gx,gz))),4),route_axis_m=round(w.near(x,z),5),**props))
 stones,herbs=littoral.place(g,w,v,roots)
 path=dst/'assets/village/WestOrchard.glb'
 for sub in ('assets/village','scripts','lighting'):(dst/sub).mkdir(parents=True,exist_ok=True)
 v.save(path,herbarium.png())
 caps=[[*start,*end,r] for start,end,r in [p['capsule'] for p in roots]]
 lines=',\n'.join('\t'+json.dumps(np.round(row,6).tolist(),separators=(',',':')) for row in caps)
 script=(root/'west_orchard.gd.in').read_text().replace('%STEMS%','[\n'+lines+'\n]')
 (dst/'scripts/west_orchard.gd').write_text(script)
 shutil.copyfile(root/'west_orchard.gdshader.in',dst/'lighting/west_orchard.gdshader')
 write(dst/'west_orchard_roots.json',dict(roots=roots,units='Godot XYZ metres. radius_m encloses every vertex. shadow_radius_m is the recommended base wash, not a collision or a stamped road.'))
 stats=dict(trees=len(roots),mikan=len(mikan),pine=len(pines),**v.counts)
 write(dst/'west_orchard_geometry.json',dict(counts=stats,roots=roots,stones=stones,herbs=herbs,spans=v.spans,ground_sha256=before))
 assert sha(a.ground_glb)==before
 print('Built',path,stats,flush=True)
 from orchard_qa import verify
 report=verify(a.project,g,w,dst)
 print('QA',report['minima'],'faces',report['faces'])
if __name__=='__main__':main()
