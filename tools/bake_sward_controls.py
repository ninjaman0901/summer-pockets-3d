"""Generate four original seamless numeric material controls. No source imagery.
R: sun washes/large fern patches. G: shadow and upturned clustered leaf strokes.
B: loose seed heads / tiny dry breakups. A: grass/strata domain displacement.
The file stores uncompressed scalar fields, no palettes, diffuse maps or light.
"""
from pathlib import Path
import numpy as np
SIZE=768
rng=np.random.default_rng(49117)
Z,X=np.indices((SIZE,SIZE),dtype=np.float32)
smooth=lambda u:u*u*(3.-2.*u)
def wash(n,m=None):
    m=m or n
    data=rng.uniform(-1.,1.,(m,n)).astype('f4')
    a=X*(n/SIZE);b=Z*(m/SIZE)
    i=a.astype('i');j=b.astype('i')
    fx=smooth(a-i);fz=smooth(b-j)
    return (data[j,i]*(1.-fx)+data[j,(i+1)%n]*fx)*(1.-fz)+(data[(j+1)%m,i]*(1.-fx)+data[(j+1)%m,(i+1)%n]*fx)*fz
# Broad pooled washes; the second field breaks up their boundary.
d=(wash(6)*.42+wash(13,15)*.30+wash(24,29)*.19+wash(53)*.09)
t=(wash(4,6)*.34+wash(15,13)*.31+wash(33,40)*.20+wash(61,75)*.15)
v=(wash(13)*.15+wash(36)*.16+wash(58,78)*.23+wash(93,111)*.17+wash(181)*.12)
a=wash(39,49)*.12+wash(102)*.11+wash(250)*.09
# A few loose, slanted waxy leaves per spray. Work on a torus so strokes
# continue through tile boundaries; directional taper makes them hand-like.
def spray(data,n,h,w,gain):
    box=int(2*h+3)
    dz,dx=np.mgrid[-box:box+1,-box:box+1]
    for k in range(n):
        x,y=rng.integers(0,SIZE,2)
        bias=rng.uniform(-.74,.74)
        pale=rng.choice([-1.,1.])
        amount=rng.uniform(.4,1.2)*gain*(.83+.45*t[y,x])
        for _ in range(rng.integers(2,6)):
            angle=bias+rng.uniform(-.72,.72)
            ox=x+round(rng.uniform(-1.2,1.2)*h);oy=y+round(rng.uniform(-.75,.7)*h)
            damp=pale*amount*rng.uniform(.52,1.)
            c,s=np.cos(angle),np.sin(angle)
            ny=(dx*s+dz*c)/(h*rng.uniform(.5,1.4))
            nx=(dx*c-dz*s)/(w*rng.uniform(.67,1.4)) + ny*ny*.39
            cell=np.maximum(0.,1.-ny**2-nx**2*np.maximum(.56,1.-ny*.55))
            data[(oy+dz)%SIZE,(ox+dx)%SIZE]+=damp*smooth(np.minimum(1.,cell*1.48))
spray(v,1280,8.2,2.5,.38)
spray(a,2170,4.6,1.18,.47)
out=np.stack([d*1.35,v*1.1,a*1.16,t*1.35],axis=-1)
out=np.clip((out*.5+.5)*255+.5,0,255).astype('u1')
dest=Path(__file__).resolve().parents[1]/'lighting/sward_controls.dat'
dest.write_bytes(out.tobytes())
print(dest.name, out.shape,np.round(out.mean(axis=(0,1)),2),np.round(out.std(axis=(0,1)),2))
