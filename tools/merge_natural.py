"""Authoring functions shared by the individual Natural Walk passes.
All units in metres, native X/Z islands, absolute elevations.
"""
from pathlib import Path
import numpy as np, json
P=Path(__file__).resolve().parents[1]
A=P/'assets/village'
S=P/'source_blender/natural_walk'
C=P/'proof/natural-walk/checks'
def read(file):
    return json.loads(Path(file).read_text())
def dump(file,d):
    Path(file).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
def sm(a,b,c):
    t=np.clip((c-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def cumsum(vals):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.array(vals)[:,[0,-1]],axis=0),axis=1))]
