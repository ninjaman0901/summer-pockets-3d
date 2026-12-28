import os,sys,numpy as np
from pathlib import Path
root=Path(os.getcwd())
sys.path.insert(0,str(root/'tools'))
os.environ.setdefault('SEAWALL_FIELD_MODULE','/tmp/aoM/query.so')
from seawall_surface import Field
from ground_sampler import GLB
A=root/'assets/village'
f=Field(A,os.environ.get('HILL_SURFACES','ground HarborRidgeStudy MountainTrail'))
def grid(x0,x1,z0,z1,s):
 x,z=np.meshgrid(np.arange(x0,x1+1e-8,s),np.arange(z0,z1+1e-8,s))
 y,ids=f(np.stack([x,z],-1),True)
 return x,z,y,ids
if __name__=='__main__':
 for coords in [(-215,-5,-160,-15,10),(-175,-35,75,180,5)]:
  x,z,y,ids=grid(*coords)
  print('z→x',' '.join('%3d'%v for v in x[0]));print('\n'.join('%3d: '%zz[0]+' '.join('%3d'%round(v) if v>=1 else '  .' for v in yy) for yy,zz in zip(y,z)))
 for coords in [(-180,-35,-130,-30,.5),(-140,-40,85,160,.5)]:
  x,z,y,ids=grid(*coords)
  q=np.unravel_index(np.argmax(y),y.shape)
  print(x[q],z[q],y[q],f.n[ids[q]])
