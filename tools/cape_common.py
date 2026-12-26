"""Pair two independent snapshots by path and same sample position.
Do not confuse a removed lighthouse route or a changed harbourside alignment
with actual clearance at a fixed location. Output is scratch geometry, never
an exported game asset. Inspect both outputs with tools/forest_scan.cc.
"""
from pathlib import Path
import struct,sys,shutil
import numpy as np
if len(sys.argv)!=4:raise SystemExit('Usage: cape_common.py OLD.mesh NEW.mesh SCRATCH_PREFIX')
def read_int(f):return struct.unpack('<I',f.read(4))[0]
def write_int(f,i):f.write(struct.pack('<I',i))
def read(name):
    f=Path(name).open('rb')
    legs={}
    while size:=read_int(f):
        key=f.read(size)
        n=read_int(f)
        pts=np.frombuffer(f.read(n*16),dtype='<f4').reshape(n,4)
        assert key not in legs
        legs[key]=pts
    return f,legs
a,b=sys.argv[1:3]
f,u=read(a);g,v=read(b)
n=0
paths=[]
dropped=[]
with open(sys.argv[3]+'-before.mesh','xb') as o,open(sys.argv[3]+'-after.mesh','xb') as q:
    for k,p in u.items():
        # Compare the same whole run, not just the easiest cells. Use the
        # current fitted floor separately in each build; the planar position,
        # sample order and lateral lane must agree to one millimetre.
        if (k not in v or p.shape!=v[k].shape or
            np.max(np.abs(p[:,[0,2,3]]-v[k][:,[0,2,3]]))>.001):
            dropped.append(k.decode())
            continue
        n+=len(p)
        paths.append(k.decode())
        for target,s in ((o,p),(q,v[k])):
            write_int(target,len(k));target.write(k)
            write_int(target,len(s));target.write(s.tobytes())
    for source,target in ((f,o),(g,q)):
        write_int(target,0)
        shutil.copyfileobj(source,target)
    f.close();g.close()
print('Same horizontal trajectories: ',len(paths),'three-lane points:',n)
print('Excluded obsolete or changed routes:',', '.join(dropped))
print('Included:',', '.join(paths))
