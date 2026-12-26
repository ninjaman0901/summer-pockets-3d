"""Native sampled terrain in world coordinates. Build sampler outside project:
export SEAWALL_FIELD_MODULE="$(mktemp -d)/seawall_field.so"
g++ -std=c++17 -fPIC -O3 -shared tools/seawall_surface.cc -o "$SEAWALL_FIELD_MODULE"
Pass CampusRebuild-Preview path as source to all Seawall build steps.
"""
import numpy as np,os,json,ctypes as ct
from ground_sampler import GLB
from pathlib import Path
library=os.environ.get("SEAWALL_FIELD_MODULE")
if not library or not Path(library).is_absolute():
    raise RuntimeError("First build the terrain sampler in a private directory; see docs/SEAWALL.md")
core=ct.CDLL(str(Path(library).resolve(strict=True)))
ptr=ct.c_void_p
core.make_grid.restype=ptr
core.layer.argtypes=(ptr,ct.c_int,ct.c_int,ptr)
core.gather.argtypes=(ptr,ct.c_int,ptr,ptr,ptr)
core.dispose.argtypes=(ptr,)
def get(a,k):return json.loads((a/(k+'.json')).read_text())
def local(p):return p*[-1.,1.,-1.]+[-297.,26.4,-146.]
def inverse(p):return (p-[-297.,26.4,-146.])*[-1.,1.,-1.]
def horizontal(p):return np.asarray(p)[...,[0,-1]]
class Field:
    def __init__(self,a,names='ground LaneGrade ShopGround SchoolBanks CampusEntryGround MountainTrail'):
        self.f=core.make_grid();self.n=['water']
        for obj in names.split():
            mesh=GLB(a/(obj+'.glb'))
            for name in mesh.meshes:
                if not name.endswith('-col'):continue
                p=mesh.read(name)
                if obj=='CampusEntryGround':p=local(p)
                if obj=='MountainTrail':p=p+[-150,0,130]
                self.add(name,p[mesh.read(name,'indices')])
    def add(self,name,p):
        p=np.ascontiguousarray(p,np.float32)
        core.layer(self.f,len(self.n),len(p),p.ctypes.data)
        self.n.append(name)
    def __del__(self):
        core.dispose(self.f)
    def __call__(self,q,also=False):
        q=np.ascontiguousarray(horizontal(q),np.float64)
        h=np.empty(q.shape[:-1],np.float64);ids=np.empty(h.shape,np.int32)
        core.gather(self.f,h.size,q.ctypes.data,h.ctypes.data,ids.ctypes.data)
        return (h,ids) if also else (float(h) if h.ndim==0 else h)
