"""I | actual tread is worn only at the orchard neck, never on the cross-country QA circuits."""
from pathlib import Path
import numpy as np, json
r=Path(__file__).resolve().parents[1]
source=json.loads((r/'assets/village/west_headland_routes.json').read_text())
plants=json.loads((r/'assets/village/west_fruit_roots.json').read_text())
z,x=np.mgrid[108.:232.00001:.125,-428.:-337.99999:.125]
p=np.asarray(source['routes']['orchard_ridge']['points'])[:,[0,2]]
s=np.concatenate(([0.],np.cumsum(np.linalg.norm(p[1:]-p[:-1],axis=1))))
def sat(v):return np.clip(v,0.,1.)
def smooth(a,b,v):
    t=sat((v-a)/(b-a));return t*t*(3-2*t)
def boxes(a,b,k):
    sel=(slice(max(int((b-108-k)*8),0),int((b-108+k)*8)+2),slice(max(int((a+428-k)*8),0),int((a+428+k)*8)+2))
    return sel,x[sel]-a,z[sel]-b
tread=np.zeros_like(x);root=np.zeros_like(x); shade=np.zeros_like(x)
for i,((a,b),(c,d)) in enumerate(zip(p,p[1:])):
    if s[i]>79:break
    local,dx,dz=boxes(a,b,2.15)
    ux,uz=c-a,d-b
    t=sat((dx*ux+dz*uz)/max(.00001,ux**2+uz**2))
    length=s[i]+t*(s[i+1]-s[i])
    off=np.hypot(dx-t*ux,dz-t*uz)
    fade=(1-smooth(38.,77.6,length))*smooth(0.02,1.25,length)
    width=.42+.105*np.sin(length*.23)+.082*np.sin(length*.81-1.33)+.12*np.cos(length*.073)
    fade*=.862+.108*np.cos(length*.57)-.058*np.cos(length*.89)
    press=(1.-smooth(.08,width+.395,off))*fade
    tread[local]=np.maximum(tread[local],press)
for i,t in enumerate(plants['roots']):
    a,y,b=t['xyz']; k=t['shadow_radius_m']; isfruit=t['species']=='mikan'
    local,dx,dz=boxes(a,b,2.2*k+1.)
    h=np.hypot(dx*1.06,dz)
    root[local]=np.maximum(root[local],(1-smooth(.19*k,.76*k,h))*(.92 if isfruit else .65))
    sha=(1-smooth(.08*k,1.16*k,np.hypot(dx-.18*k,dz-.11*k)))*(.89 if isfruit else .76)
    shade[local]=1.-(1-shade[local])*(1-sha)
soil=sat(.5+.13*np.sin(x*.743+z*.243)+.18*np.cos(z*.618+x*.32)+.061*np.sin(x*1.88-z*.95))
a=np.clip(np.stack((tread,root,shade,soil),axis=-1)*255.+.5,0,255).astype('u1')
assert a.shape==(993,721,4)
(r/'lighting/west_harvest.dat').write_bytes(a.tobytes())
print(a.shape,'tread over .02 area:',(tread>.02).sum()/64,'m2; roots:',len(plants['roots']))
