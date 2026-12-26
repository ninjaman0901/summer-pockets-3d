"""Barycentric sampling for hand-placed hill props; Blender-safe, no SciPy.
Heights are saved before the old buried surface is discarded. Max of both
skins exactly follows the top of their two collision layers in Godot.
"""
from pathlib import Path
import numpy as np
path=Path(__file__).resolve().parents[1]/'source_blender/village/mountain_heights.npz'
if not path.exists():
    path=Path(__file__).resolve().parent/'mountain_heights.npz'
with np.load(path) as data:
    old,raised,extent=data['old'],data['raised'],data['extent']
x0,z0,step=extent

def ground(x,z):
    a=(x+238)*.5; b=(z-82)*.5
    i,j=int(a),int(b)
    if i<0 or j<0 or i>=old.shape[0]-1 or j>=old.shape[1]-1:
        raise ValueError('Outside mountain authoring area')
    u,v=a-i,b-j
    if (i+j+515)&1:
        right=down=u+v>1.
    else:
        right=u>v; down=not right
    i+=int(right);j+=int(down)
    u,v=abs(u-right),abs(v-down)
    h0=((1-u-v)*old[i,j]+u*old[i+1-2*right,j]+v*old[i,j+1-2*down])
    a=(x-x0)/step; b=(z-z0)/step
    if a<0 or b<0 or a>=raised.shape[0]-1 or b>=raised.shape[1]-1:
        return float(h0)
    i,j=int(a),int(b);u,v=a-i,b-j
    if (i+j)&1:
        right=down=u+v>1.
    else:
        right=u>v; down=not right
    i+=int(right);j+=int(down)
    u,v=abs(u-right),abs(v-down)
    h1=((1-u-v)*raised[i,j]+u*raised[i+1-2*right,j]+v*raised[i,j+1-2*down])
    return float(max(h0,h1))
