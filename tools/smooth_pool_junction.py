"""Raise just the concave edge of the pool fork to feather over the old ribbon.
Takes a R2 terrain overlay and an output patch (not running project)."""
import sys
from pathlib import Path
import numpy as np
B=Path.home()/'Downloads/Summer-Pockets-3D-P1-SchoolOverview-Preview'
sys.path.insert(0,str(B/'tools'))
from ground_sampler import GLB
from lane_ground import smooth
A=Path(sys.argv[1])/'assets/village'; O=Path(sys.argv[2])/'assets/village'
g=GLB(A/'LowerPoolLane.glb'); v=g.read('LowerWallRoad-col')
x,y,z=v.T
# Translate the roadway to curve around, rather than overlay a hard edge
# of the old ribbon. Along outbound local -X, fall roughly 20cm per metre.
ramp=.035+.177*np.minimum(x+12.52,0.)
w=smooth(28.65,29.95,z)*smooth(-10.25,-11.82,x)*smooth(-15.15,-14.12,x)
delta=np.maximum(ramp-y,0.)*w
y+=delta
# Retain the surface's actual geometric normals in the generated mesh.
ix=g.read('LowerWallRoad-col','indices')
n=g.read('LowerWallRoad-col','NORMAL')
a,b,c=v[ix].transpose(1,0,2); fn=np.cross(b-a,c-a)
nn=np.zeros_like(n)
for k in ix.T:np.add.at(nn,k,fn)
n[:]=nn / np.maximum(np.linalg.norm(nn,axis=1),1.e-8)[:,None]
g.save(O/'LowerPoolLane.glb')
print('corrected vertices',np.count_nonzero(delta), 'raised max',float(delta.max()))
