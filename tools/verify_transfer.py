"""Check every cave, new coast, wall light, and seal survived an independent front edit."""
from pathlib import Path
import sys,numpy as np, json,hashlib
from collections import Counter
root=Path(sys.argv[1]);sys.path.insert(0,str(root/'tools'));from ground_sampler import GLB
baseline=Path(sys.argv[2]);dest=Path(sys.argv[3]);g=GLB(baseline/'KamomeCove.glb');h=GLB(dest);a=json.load(open(baseline/'audit.json'))['groups']
def attrs(g,k,start=0):
 ix=g.read(k,'indices')[start:]
 vals=[np.ascontiguousarray(g.read(k,field)[ix]).reshape(len(ix),-1).view('uint8') for field in ['POSITION','NORMAL','COLOR_0']]
 arr=np.hstack(vals);return Counter(row.tobytes() for row in arr)
total=0
for k in a:
 if not a[k]['added_triangles']:continue
 need=attrs(g,k,a[k]['kept']);now=attrs(h,k);lost=need-now
 print(k,'total',sum(need.values()),'missing/repainted',sum(lost.values()));total+=sum(lost.values())
print('destination',hashlib.sha256(dest.read_bytes()).hexdigest(),'mismatches',total)
