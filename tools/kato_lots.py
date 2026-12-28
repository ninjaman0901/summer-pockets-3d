"""Facade centres are measured in world XZ. Normal points out of the front."""
from math import hypot
import numpy as np
def lots(db):
    # x,z,occupied floor,outward east/south,width,depth,storeys,kit.
    # The two existing houses at the end of the rising lane are never replaced.
    data=[
      (-256.95, .10,3.60, .04,.999, 6.82,5.69,1,'store'),
      (-269.80,1.83,2.63, .27,.963,6.25,4.80,1,'white'),
      (-292.66,20.77,2.17,-.63,-.776,6.5,4.35,2,'cedar'),
      (-299.64,26.67,3.48,-.90,-.436,6.07,4.20,1,'chalk'),
      (-301.70,34.14,4.02,-.993,-.119,6.29,4.84,2,'tea'),
      (-301.88,41.44,4.60,-.998,.059,5.48,4.43,1,'umber'),
    ]
    road=np.array(db['trails']['CountryRoad'])
    sy=lambda x:float(np.interp(x,road[:,0],road[:,2]))
    for x,side,gap,w,d,y,layers,kind in [
         (-246.4,1,3.38,6.18,4.11,4.80,1,'tea'),
         (-248.1,-1,3.20,5.15,4.41,4.70,2,'white'),
         (-255.85,1,3.06,6.38,4.28,3.90,2,'umber'),
         (-272.76,1,3.19,5.07,3.73,2.32,1,'chalk'),
         (-277.55,-1,3.62,6.30,5.05,2.05,2,'tea'),
         (-280.94,1,3.02,6.47,4.67,1.86,2,'white'),
         (-285.72,-1,3.38,6.24,4.75,1.78,1,'cedar'),
         (-295.02,-1,3.01,5.84,4.96,2.17,2,'chalk'),
         (-303.39,-1,3.23,5.38,4.55,4.02,1,'umber')]:
        slope=(sy(x+1.8)-sy(x-1.8))/3.6
        k=side/hypot(1,slope)
        nx,nz=slope*k,-k
        data.append((x-nx*gap,sy(x)-nz*gap,y,nx,nz,w,d,layers,kind))
    return data
