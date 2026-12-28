"""Validate this project's actual GLBs and saved surfaces against its immutable C input.
Run: python3 -B tools/check_episode_lane.py ../Summer-Pockets-3D-P1-NaturalWalk-Preview
Renders and in-engine play traces are separate checks in proof/episode-lane.
"""
from pathlib import Path
import sys, hashlib, json
import numpy as np
from ground_sampler import GLB, grid, sample_field, XS, ZS
root=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]).resolve()
evidence=root/'proof/episode-lane'
A=root/'assets/village'
S=src/'assets/village'
def data(p):return json.loads(p.read_text())
def digest(f):
    with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def read(p):return data(A/(p+'.json'))
r=read('harbor_ridge_study')
c=data(S/'harbor_ridge_study.json')
assert r['study']=='E' and c['study']=='C' and src!=root
glbs=sorted(p.relative_to(src) for p in (src/'assets').rglob('*.glb'))
assert glbs==sorted(p.relative_to(root) for p in (root/'assets').rglob('*.glb'))
allowed={'berth.glb','AnimeTerrainDressing.glb','HarborRidgeStudy.glb','KatoResidence.glb','PortHillsideAlleys.glb','SettlementSupport.glb','ground.glb'}
diff=[p.name for p in glbs if digest(src/p)!=digest(root/p)]
assert set(diff)<=allowed,diff
print('ASSET CHANGES',len(diff),'/',len(glbs),'GLBs',diff)
for name in ['school_grade.json','school_forest.json','kamome_route_waypoints.json','MountainTrail.glb','KamomeCove.glb','B03_School.glb']:
    assert digest(S/name)==digest(A/name),name
for name in ['scripts/player_controller.gd','scenes/player/player.tscn','lighting/home_paths.gdshader','scripts/summer_sward.gd','run-summer-pockets.sh']:
    assert digest(src/name)==digest(root/name),name
contract=read('terrain_contract'); old=data(S/'terrain_contract.json')
assert all(contract[k]==old[k] for k in old if k!='build_pads')
assert all(contract['build_pads'][k]==v for k,v in old['build_pads'].items() if k!='A02')
a=GLB(S/'ground.glb').read('IslandGround-col')
b=GLB(A/'ground.glb').read('IslandGround-col')
assert a.shape==b.shape and np.array_equal(a[:,[0,2]],b[:,[0,2]])
x,y,z=b.T
changed=a[:,1]!=y; m=(x<-10.3)&(x>-118.)&(z>-53.)&(z<28.)
assert not np.any(changed&~m)
print('NATIVE BED changed',int(changed.sum()),'unchanged outside work extent',int((~m).sum()))
q=dict(np.load(evidence/'grade.npz'));X,Z,Y=q['X'],q['Z'],q['bed']
G=GLB(A/'HarborRidgeStudy.glb'); key='RidgeMantle-col'
assert list(G.meshes)==[key]
p=G.read(key);j=G.read(key,'indices');n=G.read(key,'NORMAL')
assert np.isfinite(p).all() and np.isfinite(n).all() and np.max(abs(np.linalg.norm(n,axis=1)-1))<1e-4
assert np.max(abs(sample_field(q['skin'],X,Z,p[:,0],p[:,2])-p[:,1]))<.00001
assert np.max(abs(np.max(p[:,1])-r['peak_new'][1]))<1e-4
assert np.max(abs(np.max(GLB(S/'HarborRidgeStudy.glb').read(key)[:,1])-r['peak_old'][1]))<.001
assert np.max(p[:,1])<22. and r['peak_old'][1]>50.
d=p[j[:,1]]-p[j[:,0]];f=p[j[:,2]]-p[j[:,0]]
area2=d[:,2]*f[:,0]-d[:,0]*f[:,2]
assert np.all(area2>0.) and n[:,1].min()>0.
print('SINGLE WALK MESH',len(j),'triangles / zero reverse or collapsed; height',r['peak_old'][1],'->',r['peak_new'][1],'m')
xx,zz=np.meshgrid(X,Z,indexing='ij')
ty=(xx>-143.)&(xx<-121.)&(zz>-10.)&(zz<7.)
assert np.max(abs(q['base'][ty]-Y[ty]))<1.e-5
plate=(xx>=-112.42)&(xx<=-97.475)&(zz>=-25.676)&(zz<=-8.111)
assert np.all(abs(Y[plate]-18.75)<.00001)
print('YARD',int(plate.sum()),'grid nodes under existing A02 envelope; delta',float(np.ptp(Y[plate])),'m; no change at flower plot')
native=grid(b)
f0=read('dock_homes');f1=data(S/'dock_homes.json')
footing=GLB(A.parent/'landmarks/berth.glb').read('TerraceFooting-colonly').reshape(36,24,3)
c0=GLB(S.parent/'landmarks/berth.glb').read('TerraceFooting-colonly').reshape(36,24,3)
assert np.array_equal(footing[30:],c0[30:])
assert f0[30:]==f1[30:]
for i in range(30):
    g=footing[i]; ax=29.+g[:,2];az=5.-g[:,0]
    assert np.array_equal(g[:,[0,2]],c0[i][:,[0,2]])
    assert np.max(abs((c0[i,:,1].max()+f0[i][1]-f1[i][1])-g[:,1].max()))<.0001
    assert float((sample_field(native,XS,ZS,ax,az)-g[:,1].min()-2).min())>.20
print('LOWER HOMES 30/30 same plans, roofs with unchanged clearance to datum, physical footing embedded at all corners')
rows=read('kato_walk')['upper']
worst=[]
for x0,z0,h,nx,nz,w,d,lv,col in rows:
    u,v=np.meshgrid(np.linspace(-w*.5-.11,w*.5+.11,33),np.linspace(-d-.125,.125,23))
    heights=sample_field(Y,X,Z,x0+nz*u+nx*v,z0-nx*u+nz*v)-h
    assert heights.min()>-.135 and heights.max()<.001,(col,heights.min(),heights.max())
    worst.extend(heights.ravel())
print('UPPER HOMES',len(rows),'lots /',len(worst),'samples. Soil below plinth min-max',round(float(-max(worst)),4),round(float(-min(worst)),4),'m')
h0=GLB(S/'KatoResidence.glb');h1=GLB(A/'KatoResidence.glb')
count={}
for key in h0.meshes:
    assert np.array_equal(h0.read(key,'indices'),h1.read(key,'indices'))
    d=h1.read(key)-h0.read(key)
    if key=='Stonework':
        for group,old,new in [(slice(11286,11310),6.5,4.675),(slice(11334,11358),7.425,7.10)]:
            mask=np.isclose(h0.read(key)[group,0],old)
            assert abs(h1.read(key)[group,0][mask]-new).max()<1e-5
            d[group,0][mask]=0.
    if key=='PlasterWall':
        c0=h0.read(key,'COLOR_0');c1=h1.read(key,'COLOR_0');assert np.array_equal(c0[:570],c1[:570])
        assert np.array_equal(c0[618:],c1[618:]) and (c1[570:618,:3]<c0[570:618,:3]).all()
    if abs(d).max()<1.e-6:continue
    q=d[np.any(abs(d)>1.e-6,axis=1)]
    assert abs(q-[-.41,0.,0.]).max()<1e-5
    count[key]=len(q)
assert count=={'Stonework':240,'KatoSolids-colonly':120},count
print('A02 all original hulls, 41cm jar correction from C. Outside right-wing wash / interlocked gutter, no shared paving strip.')
for key in ['climb','higher','slit','turn','court','saddle']:
    t=np.array(r[key]);dx=np.linalg.norm(np.diff(t[:,[0,2]],axis=0),axis=1)
    dy=np.diff(t[:,1]);slope=dy/dx
    print(key,'horizontal %.2f m, endpoint %.2f m, peak grade %.2f%%' %(dx.sum(),t[-1,1],np.max(abs(slope))*100))
    assert max(abs(slope))<.251
assert min(np.linalg.norm(np.array(r['saddle'])[0]-np.array(r['turn']),axis=1))<.26
assert min(np.linalg.norm(np.array(r['turn'])[:,[0,2]]-np.array(read('kato_walk')['torii'])[[0,2]],axis=1))>4.8
# Treat the last side slip and the public continuation as separate lines.
t=np.array(r['turn']);s=np.array(r['saddle']);j=np.argmin(np.linalg.norm(t-s[0],axis=1))
assert np.linalg.norm(t[-1]-r['gate'])<.03
assert np.linalg.norm(t[-1]-s[0])>5.25 and np.linalg.norm(s[-1]-s[0])>70.
assert np.min(np.linalg.norm(s[:,[0,2]]-np.array(r['gate'])[[0,2]],axis=1))>5.
assert np.max(abs(s[:22,1]-18.75))<.012
dye=G.read(key if key=='RidgeMantle-col' else 'RidgeMantle-col','COLOR_0')
assert (dye[:,2]<40).sum()>6000
print('Turn-off center',t[j],'; clearance until gate (m)',round(np.linalg.norm(t[-1]-s[0]),2),'continuation ends outside rear garden',s[-1])
print('GEOMETRY PASS structural checks separate from scene interpretation')
