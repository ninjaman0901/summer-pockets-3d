import numpy as np,struct
def readcap(path):
 def u32():return struct.unpack('<I',fh.read(4))[0]
 def label():return fh.read(u32()).decode()
 def arr(n,dt='<f4'):return np.frombuffer(fh.read(n*4),dtype=dt)
 with open(path,'rb') as fh:
  while (key:=label()):
   n=u32();track=arr(4*n).reshape(-1,4)
   yield (key,track)
  while (key:=label()):
   n,nt,m=u32(),u32(),u32()
   v=arr(3*n).reshape(-1,3);idx=arr(nt,'<i4').reshape(-1,3);tr=arr(12*m).reshape(-1,4,3)
   yield key,v,idx,tr
