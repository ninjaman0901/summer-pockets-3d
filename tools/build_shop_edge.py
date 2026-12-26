"""Root small coastal thickets in ShopGround's native elevation function.
Three actual landscape bands: fern skirt by the water, side slopes at the
lane, and a wooded retaining bank between this bend and the original ridge.
Output in world metres for the existing instanced island leaf renderer.
"""
import json, math, random
import numpy as np
from build_shop_route import field, OUT, project, LOWER, RAMP

def grow():
    R=random.Random(84714)
    curls=[]
    def rosette(x,y,z,r,v,breaks=4):
        for k in range(breaks):
            phi=k*math.tau/breaks+R.uniform(-.81,.81)
            dx=math.cos(phi)*r*.39;dz=math.sin(phi)*r*.38
            mul=R.uniform(.61,1.)
            curls.append([x+dx,y+v*(.62+R.uniform(-.13,.25)),z+dz,r*mul,v*mul,r*mul*R.uniform(.75,1.18)])
    def kindle(x,z,r,v):
        curls.append([x,z,r,v])
    # The volumes cling to the bank rather than spanning the upper road.
    for i in range(5):
        for j in range(22):
            x=-492.+2.06*j + R.uniform(-.88,.88)
            z=-281.35+.92*i+R.uniform(-.25,.25)
            r=R.uniform(1.29,2.12)
            v=R.uniform(1.94,3.52)
            if -472.<x<-461. and z< -279.6:continue
            if i==4:v*=.58
            kindle(x,z,r,v)
    for i in range(33):
        x=R.uniform(-457.5,-449.8);z=R.uniform(-315.,-284.)
        kindle(x,z,R.uniform(1.67,3.1),R.uniform(1.97,4.15))
    for i in range(14):
        x=R.uniform(-461.5,-458.25);z=R.uniform(-310.,-302.)
        kindle(x,z,R.uniform(.93,1.79),R.uniform(1.04,2.79))
    # Afternoon light between shop gable and the pale house.
    for j in range(14):
        x=R.uniform(-488.,-476.15);z=R.uniform(-294.0,-291.)
        kindle(x,z,R.uniform(1.16,2.31),R.uniform(1.71,3.99))
    for j in range(13):
        x=R.uniform(-478.7,-474.94);z=R.uniform(-318.9,-316.6)
        kindle(x,z,R.uniform(.86,1.27),R.uniform(.77,2.2))
    # Water edge, leaving both roadside poles clear.
    for j in range(45):
        x=-500+j*.59+R.uniform(-.21,.21)
        z=-336.04+R.uniform(.0,.88)+max(0.,x+484.)*.25
        kindle(x,z,R.uniform(.39,.95),R.uniform(.51,1.24))
        kindle(x,z+R.uniform(.68,2.90),R.uniform(.79,1.68),R.uniform(1.11,2.89))
    for j in range(16):
        x=R.uniform(-464.9,-459.8);z=R.uniform(-338.84,-335.39)
        kindle(x,z,R.uniform(.67,1.36),R.uniform(.53,1.56))
    for j in range(15):
        x=R.uniform(-474.84,-474.22);z=R.uniform(-332.9,-327.38)
        kindle(x,z,R.uniform(.44,.92),R.uniform(.43,1.52))
    # A few irregular interlocking shadow clumps between terraces.
    cells=np.array(curls)
    curls=[]
    x,z,r,v=cells.T
    yy=field(x,z)[0]
    dd=project(x,z,LOWER)[0]
    rr=project(x,z,RAMP)[0]
    for x0,z0,r0,v0,y,d,e in zip(x,z,r,v,yy,dd,rr):
        if d <2.2+.91*r0 or e<1.82+r0 or y<.55:continue
        if -475.51<x0<-468.33 and -286.<z0<-278.75:continue
        if -468.<x0<-451.51 and -307.41<z0<-292.88:continue
        if -478.65<x0<-473.6 and -319.<z0<-308.22:continue
        rosette(x0,y-.08,z0,r0,v0)
    return [[round(float(t),3) for t in item] for item in curls]
if __name__=='__main__':
    out=grow()
    print(len(out),'anchored clumps')
    (OUT/'shop_edge.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
