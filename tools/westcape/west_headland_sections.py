#!/usr/bin/env python3
"""Actual cross-sections of the native dry ground and neighbouring cave hull.
python -B west_headland_sections.py H_PROJECT /tmp/NEW
"""
from pathlib import Path
import csv,sys,json,numpy as np
sys.dont_write_bytecode=True
from west_headland_i import load_json,write_json,digest,GROUND
H=Path(sys.argv[1]).resolve(strict=True)
T=Path(sys.argv[2]).resolve(strict=True)
assert T.is_relative_to('/tmp') and not T.is_relative_to(H)
sys.path.insert(0,str(H/'tools'));from ground_sampler import GLB
safe=load_json(T/'west_headland_audit.json')
assert safe['ground_sha256']==digest(T/'ground.glb')
dem=np.load(T/'west_dem.npz')
tri=dem['tri_xyz']
connected=dem['full_dry_connected_32']
cave=GLB(H/'assets/village/KamomeCove.glb');mesh='KamomeSolids-colonly'
crag=cave.read(mesh)[cave.read(mesh,'indices')].astype(float)
crag=crag[(crag[:,:,0].min(1)<-275)&(crag[:,:,2].max(1)>158)]
def spans(t,z):
    a=t[(t[:,:,2].max(1)>z)&(t[:,:,2].min(1)<=z)]
    if not len(a):return []
    b=np.roll(a,-1,axis=1)
    kk=(a[:,:,2]<=z)!=(b[:,:,2]<=z)
    u,v=a[kk],b[kk]
    xy=u+(v-u)*((z-u[:,2])/(v[:,2]-u[:,2]))[:,None]
    l,r=xy.reshape(-1,2,3).transpose(1,0,2)
    keep=(l[:,1]>0)|(r[:,1]>0)
    l,r=l[keep],r[keep]
    wet=(l[:,1]<0)|(r[:,1]<0)
    f=(0-l[wet,1])/(r[wet,1]-l[wet,1])
    inter=(l[wet,0]+(r[wet,0]-l[wet,0])*f)
    l[wet,0]=np.where(l[wet,1]<0,inter,l[wet,0])
    r[wet,0]=np.where(r[wet,1]<0,inter,r[wet,0])
    runs=sorted(zip(np.minimum(l[:,0],r[:,0]),np.maximum(l[:,0],r[:,0])))
    out=[]
    for start,end in runs:
        if out and start<=out[-1][1]+.00001:out[-1][1]=max(out[-1][1],float(end))
        else:out.append([float(start),float(end)])
    return out
report=[]
for z in np.arange(159.125,224.25,.25):
    shelf=spans(tri,z);walk=spans(tri[connected],z);hull=spans(crag,z)
    if not shelf:continue
    a,b=max(shelf,key=lambda s:s[1]-s[0])
    c,d=max(walk,key=lambda s:s[1]-s[0]) if walk else [None,None]
    dmax=hull[0][0] if hull else None
    report.append([round(z,3),a,b,b-a,c,d,d-c if walk else 0,dmax,dmax-b if hull else None])
def format1(row):return [None if u is None else round(float(u),4) for u in row]
with (T/'west_sections.csv').open('w',newline='') as out:
    w=csv.writer(out);w.writerow('z_m,dry_west_x,dry_east_x,dry_width_m,walk_west_x,walk_east_x,walk_unbroken_width_m,cave_west_x,water_gap_m'.split(','))
    w.writerows(map(format1,report))
nearest=min((s for s in report if s[-1] is not None),key=lambda a:a[-1])
assert nearest[-1]>safe['channel']['conservative_open_water_m']
for row in report[4::40]:print(format1(row))
print('Narrowest z sampled, not an exact polygon distance:',format1(nearest))
