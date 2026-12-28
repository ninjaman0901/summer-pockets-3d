"""Non-destructive H compact row merge. Reads a preview, writes two files to an empty scratch location.
Usage: python3 -B merge.py /path/to/your/preview /tmp/new-staging-dir
Only 15 heights, neighbouring normals, and eight named lots change.
"""
import sys,os,json
from pathlib import Path
import numpy as np
src=Path(sys.argv[1]).expanduser().resolve()
dst=Path(sys.argv[2]).expanduser().resolve()
assert dst!=src and src not in dst.parents and Path('/tmp') in dst.parents
assert not dst.exists() or (dst.is_dir() and not any(dst.iterdir()))
base=Path(__file__).resolve().parent
sys.path.insert(0,str(src/'tools'));from ground_sampler import GLB
def load(p):return json.loads(p.read_text())
a=src/'assets/village';d=dst/'assets/village'
m=GLB(a/'ground.glb');name='IslandGround-col';p=m.read(name);n=m.read(name,'NORMAL')
orig=p.copy();delta=load(base/'ground_delta.json')
for r in delta:
    hit=np.flatnonzero((p[:,0]==r['x'])&(p[:,2]==r['z']))
    assert len(hit)==1,('missing or duplicated vertex',r['x'],r['z'])
    ix=hit[0]
    assert abs(p[ix,1]-r['old_y'])<1e-5 and abs(n[ix]-r['old_n']).max()<1e-5,('other patch touches this vertex',r)
    p[ix,1]=r['new_y'];n[ix]=r['new_n']
h=load(a/'hamlets.json')
for r in load(base/'hamlet_delta.json'):
    j=r['index']
    assert h[j]==r['before'],('already changed lot',j,h[j])
    h[j]=r['after']
d.mkdir(parents=True,exist_ok=True)
m.save(d/'ground.glb');(d/'hamlets.json').write_text(json.dumps(h,ensure_ascii=False,separators=(',',':'))+'\n')
print('Y modified:',np.count_nonzero(p[:,1]!=orig[:,1]),'max',float(abs(p[:,1]-orig[:,1]).max()),'; neighbourhood incl. normals',len(delta),'; separate staging only:',d)
