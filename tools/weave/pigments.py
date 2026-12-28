"""Inspect native COLOR_0 accessors for non-normalised byte gamma. 
Relocated OShortcut was re-emitted with cast-literal 0..255 linear vertex
pigments as floats. Only fix that new asset, never the source SchoolApproach.
"""
import struct,numpy as np,json,sys,os
from pathlib import Path
for path in Path('assets/village').glob('*.glb'):
 with open(path,'rb')as fh:
  b=fh.read(20);n=struct.unpack_from('<I',b,12)[0];d=json.loads(fh.read(n));i=28+n;raw=fh.read()[8:]
 for m in d['meshes']:
  for p in m['primitives']:
   c=p['attributes'].get('COLOR_0')
   if c is None:continue
   a=d['accessors'][c];v=d['bufferViews'][a['bufferView']]
   if a['componentType']!=5126:continue
   o=a.get('byteOffset',0)+v.get('byteOffset',0)
   c=np.ndarray((a['count'],int(a['type'][-1])),np.float32,raw,offset=o,strides=(v.get('byteStride',4*int(a['type'][-1])),4))
   if c.max()>1.05:
    print(path.name,m.get('name','?'),c.min(0),c.max(0))
    if '--fix' in sys.argv and path.name=='OShortcut.glb':
     assert c.shape[1]==4 and np.all(c[:,3]==255.) and c.min()>=0 and c.max()<=255 and c.flags.c_contiguous and np.all(c==c.round())
     with open(path,'r+b')as f:f.seek(i+o);f.write((c/255.).astype('<f4').tobytes())
