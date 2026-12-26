"""Re-clothe existing hedge and willow tips in the original shelter bed.
Use connected shells, not a new row of trees. Keep both the beach crossing
and the almost 100 m stretch of the native path clear of the old undergrowth.
"""
from pathlib import Path
import json
import numpy as np
from ground_sampler import GLB
V=Path('assets/village')
base=GLB(V/'FishingTrack.glb')
k='Windbreak'
v=base.read(k).astype(float)+[-251.,0.,-248.]
ids=base.read(k,'indices')
groups=list(range(len(v)))
def root(k):
    while groups[k]!=k:
        groups[k]=groups[groups[k]]
        k=groups[k]
    return k
for a,b,c in ids.tolist():
    i=root(a)
    groups[root(b)]=i
    groups[root(c)]=i
blocks={}
for k in range(len(v)):blocks.setdefault(root(k),[]).append(k)
coast=json.loads((V/'coast_walk.json').read_text())
old=json.loads((V/'terrain_contract.json').read_text())['trails']['JettyLane']
def measure(path,half):
    p=np.array(path)
    a,b=p[:-1,::2],p[1:,::2]
    e=b-a
    return a,e,p[:-1,1],np.diff(p[:,1]),np.sum(e*e,axis=1),half
routes=[measure(old,1.32)]
for leg in coast['loop']:
    if leg['key'] in ('shopcut','jetty','northbay'):
        pts=[x for x in leg['points'] if -277.0<x[0]<-229.0]
        if len(pts)>=2:routes.append(measure(pts,.5*leg['width']))
def trim(p,r):
    h=p[1]-1.1*r[1];q=p[::2]
    m=1.
    for i,(a,e,y,dy,length,half) in enumerate(routes):
        t=np.clip(((q-a)*e).sum(-1)/length,0.,1.)
        diff=q-a-e*t[:,None]
        d=np.sqrt((diff**2).sum(-1))
        j=np.argmin(d)
        if h>y[j]+dy[j]*t[j]+2.12:continue
        # Full new road width. Narrow old bare foot strip need not clear
        # the entire planted shoulder for waist-height sprays.
        rim=half+.084 if i else 1.242
        m=min(m,(d[j]-rim)/(1.297*max(r[0],r[2])))
    return m
items=[];tiny=0;pruned=0
for keys in blocks.values():
    a=v[keys]
    assert len(a)>=20,len(a)
    p=(a.max(0)+a.min(0))*.5
    r=(a.max(0)-a.min(0))*.5
    r*=np.array([1.016,1.021,1.016])
    f=trim(p,r)
    if f<.391:
        tiny+=1
        continue
    if f<1.:
        r[[0,2]]*=f
        pruned+=1
    items.append([*p,*r])
out=(V/'estuary_brush.json')
out.write_text(json.dumps(np.round(items,4).tolist(),separators=(',',':'))+'\n')
print('Estuary clumps:',len(blocks),'restored',len(items),'incl. side trims',pruned,'retired inside walk',tiny)
