"""Trace the outermost connected DRY shoreline in assembled world space.
The generated line is construction data. Harbour, beaches, and cliffs are
fitted by named control sections in seawall_route.py, not a circular road."""
from seawall_surface import *
import cv2 as cv,sys
cv.setNumThreads(1)
f=Field(Path(sys.argv[1])/'assets/village')
z,x=np.mgrid[0:1520,0:1920]
h=f(np.dstack((x*.5-790,z*.5-360)))
line=max(cv.findContours((h>=.12).astype('uint8'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)[0],key=cv.contourArea)
q=line[:,0,:]*.5+[-790,-360]
i=np.argmin(np.linalg.norm(q-[-586,-340],axis=1));q=np.roll(q,-i,axis=0)
if q[50,0]<q[0,0]:q=np.vstack([q[0],q[:0:-1]])
ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
r=np.stack([np.interp(np.arange(0,ds[-1],1.),ds,v) for v in q.T],axis=1)
print('surveyed wet edge:',len(r))
Path('source_blender/seawall/inner_dripline.json').write_text(json.dumps(r.round(5).tolist(),separators=(',',':'))+'\n')
