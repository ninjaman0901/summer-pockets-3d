"""Recreate on a detached N copy. Solely the same underlying ferry route."""
import numpy as np,json
from pathlib import Path
t=json.load(open('assets/village/terrain_contract.json'));r=np.array(t['ring_centerline_xyz'])
k=np.argmin(np.linalg.norm(r-[-45,4.3,-135],axis=1)); r=np.vstack([r[0],r[:k-1:-1]])
s=json.load(open('tests/hillside_kpier.json'))[0];v=np.array(t['trails']['BeachRoad']);b=np.array(t['trails']['BeachWalk'])
i=np.argmin(np.linalg.norm(v-b[0],axis=1))
routes=[s,['normal ring',r.tolist()],['before beach',v[:i+1].tolist()],['entrance to beach',b.tolist()]]
for a,p in routes: print(a,len(p),p[0],p[-1])
print('old_axis',sum(np.linalg.norm(np.diff(p,axis=0),axis=1).sum() for a,p in routes))
if '-Preview' in Path.cwd().name:raise Exception('Use an independent N scratch copy')
json.dump(routes+[['back '+a,p[::-1]]for a,p in routes[::-1]],open('tests/hillside_nsand.json','w'))
