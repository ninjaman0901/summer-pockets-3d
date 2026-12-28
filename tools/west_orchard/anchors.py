# x z size initial angle
mikan=[
 (-381.93,140.62,0.93),
 (-386.63,143.47,1.01),
 (-391.32,147.57,.95),
 (-398.30,153.53,.83),
 (-394.49,153.24,1.12),
 (-377.61,157.19,.72),
 (-379.52,153.82,1.04),
 (-395.23,159.78,.97),
 (-386.86,161.32,.89),
 (-382.34,162.14,.97),
 (-386.15,165.57,.83),
 (-390.23,164.48,.78),
 (-370.98,151.97,.94),
 (-371.52,156.92,1.07),
 (-370.28,162.25,.92),
]
pines=[
 (-405.44,157.42,.93),
 (-409.04,163.93,1.19),
 (-413.4,168.63,.83),
 (-408.42,174.26,1.05),
 (-405.89,187.15,.96),
 (-354.16,178.61,1.04),
 (-352.49,187.39,.78),
]
def report():
 from orchard_support import Ground,Walks,nearby
 import os,pathlib,math
 d=pathlib.Path(os.getenv('D'));g=Ground(d/'ground.glb');w=Walks(d);trees,rocks=nearby(os.getenv('H'))
 for i,(x,z,s) in enumerate(mikan+pines):
  y,a,b,f=g.sample(x,z);d=w.near(x,z);v=math.degrees(math.atan(math.hypot(a,b)))
  brush=min(math.hypot(x-p[0],z-p[2])-.39*p[3] for p in trees)
  close=min(math.hypot(x-X,z-Z) for j,(X,Z,q) in enumerate(mikan+pines) if i!=j)
  print('%2d (%7.2f,%6.2f) y%5.2f slope %4.1f path%5.2f near%5.2f legacy%5.2f'%(i,x,z,y,v,d,close,brush))
if __name__=='__main__':report()
