"""Static pressure/grade/dry-foot QA on the actual H triangle field.
Compile tools/seawall_surface.cc first and set SEAWALL_FIELD_MODULE to its
.so location. Requires NumPy. Pass a writable output directory as argv[1].
Optional argv[2] identifies a separate candidate GLB folder during design.
This is not a gameplay test; run verify_home_wear.gd separately.
"""
from pathlib import Path
import csv,json,math,sys
import numpy as np
from seawall_surface import Field,local
from ground_sampler import GLB
P=Path(__file__).resolve().parents[1]
A=P/'assets/village'
OUT=Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
B=Path(sys.argv[2]) if len(sys.argv)>2 else A
def read(name):return json.loads((P/name).read_text())
routes=read('tools/home_approaches_xz.json')
checks=read('tests/home_wear.json')
assert len(routes)==30 and len(checks)==50
mask=np.fromfile(P/'lighting/home_approaches.dat',dtype=np.uint8).reshape(528,928)
assert np.count_nonzero(mask) and mask[0].max()==mask[-1].max()==mask[:,0].max()==mask[:,-1].max()==0
F=Field(A,'ground');water=Field(A,'');floor=GLB(A/'ground.glb')
for name in floor.meshes:
    if name.startswith('Pond'):water.add(name,floor.read(name)[floor.read(name,'indices')])
for filename in ('SchoolBanks','CampusEntryGround'):
    m=GLB(B/(filename+'.glb'))
    for name in m.meshes:
        if not name.endswith('-col'):continue
        q=m.read(name)
        F.add(name,(local(q) if name=='GateRoad-col' else q)[m.read(name,'indices')])
def sample(q):
    pts=np.array(q)
    return np.vstack([np.linspace(a,b,math.ceil(math.dist(a,b)/.04),endpoint=False)
                       for a,b in zip(pts,pts[1:])]+[pts[-1:]])
def pressure(p):
    ix,iz=np.floor((p+[330,274])*8).astype(int).T
    return mask[iz,ix]/255.
angle=np.arange(0,2*np.pi,.25*np.pi)
shift=np.vstack([np.zeros(2),.29*np.stack((np.cos(angle),np.sin(angle)),axis=1)])
report=[]
for k,q in routes.items():
    line=np.array(checks[k])[:,::2]
    assert np.min(np.linalg.norm(line[None,:,:]-np.array(q)[:,None,:],axis=2),axis=1).max()<.0001
    p=sample(q);h,layer=F(p,True);wide=p[:,None,:]+shift
    assert h.min()>1. and layer.min()>0 and np.isfinite(h).all()
    wet=water(wide);level=F(wide)
    assert np.all(level>0.) and np.all(level>wet+.075),k
    ds=np.linalg.norm(np.diff(p,axis=0),axis=1)
    dh=np.abs(np.diff(h))/ds
    compact=pressure(p)
    assert compact.min()>.70 and dh.max()<1.,(k,compact.min(),dh.max())
    report.append(dict(route=k,points=len(p),m=round(float(ds.sum()),3),
        rise_m=round(float(h[-1]-h[0]),3),steepest_4cm_deg=round(float(np.degrees(np.arctan(dh.max()))),3),
        min_mask=round(float(compact.min()),3),soil_names=' '.join(F.n[j] for j in np.unique(layer)),
        min_ground_m=round(float(level.min()),3),min_above_pond_m=round(float((level-wet).min()),3) if (wet>0).any() else 'outside'))
with (OUT/'home-approaches.csv').open('w') as z:
    w=csv.DictWriter(z,list(report[0]));w.writeheader();w.writerows(report)
pathpoints=sum(row['points'] for row in report)
print('APPROACH_ASSERT strokes=%d toe_links=27 interchanges=3 footprint_checks=%d samples=%d m=%.3f wet=0 peak=%.2fdeg min_mask=%.3f'%(
    len(report),pathpoints*len(shift),pathpoints,sum(row['m'] for row in report),
    max(row['steepest_4cm_deg'] for row in report),min(row['min_mask'] for row in report)))
