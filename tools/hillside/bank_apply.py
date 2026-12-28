"""J: only Y of existing GateRoad-col soil vertices plus their one-ring normals.
Import into the structural build, before vegetation, colors and relief are derived:
    import bank_apply
    changed = bank_apply.apply(m)
This function does NOT save a file. m is a loaded ground_sampler.GLB.
Run standalone only here to export a sibling preview for QA.
"""
from pathlib import Path
import hashlib,numpy as np
HERE=Path(__file__).resolve().parent
K='GateRoad-col'
EXPECTED='98182ea02f922e9fc50a80abf59a6604d8a35fdb2fa3910f425d729c6e09bcdd'
INDEX='7fbbd85a5c7c38d4a3efafe18fe69f2803a7ef17d6299cbfcdf78d1d4c692fd9'
def sha(v):return hashlib.sha256(v.tobytes()).hexdigest()
def normals(m,changed):
 p=m.read(K);n=m.read(K,'NORMAL');ix=m.read(K,'indices')
 one=np.zeros(len(p),bool);one[ix[changed[ix].any(1)]]=True
 t=ix[one[ix].any(1)]
 a,b,c=p[t].astype(float).transpose(1,0,2);f=np.cross(b-a,c-a);f[f[:,1]<0]*=-1.
 accum=np.zeros(p.shape,float)
 for j in range(3):np.add.at(accum,t[:,j],f)
 l=np.linalg.norm(accum,axis=1);sel=one&(l>1.e-8);n[sel]=accum[sel]/l[sel,None]
def apply(m,patch=None):
 p=m.read(K);ix=m.read(K,'indices');uv=m.read(K,'TEXCOORD_0')
 assert sha(p)==EXPECTED and sha(ix)==INDEX, 'Apply only to the exact pre-bank J structural mesh and only once'
 with np.load(HERE/'bank_delta.npz' if patch is None else patch,allow_pickle=False) as r:
  i=r['idx'];local_y=r['local_y'];old_y=r['old_local_y']
 assert np.array_equal(old_y,p[i,1]) and np.isfinite(local_y).all()
 ok=np.zeros(len(p),bool);ok[i]=True
 assert not ok[ix[(uv[ix,0]>=0.).any(1)]].any(),'Painted surface is protected'
 lo,hi=p.min(0),p.max(0)
 p[i,1]=local_y
 assert np.array_equal(p.min(0),lo) and np.array_equal(p.max(0),hi),'GLB global bounds changed'
 normals(m,ok)
 return ok
