"""Independent source-mesh acceptance checks (before Godot physics).
Usage: python tools/verify_campus_singlegrade.py path/to/RightDown path/to/candidate
"""
from pathlib import Path
from collections import Counter
import hashlib,json,numpy as np,sys
from ground_sampler import GLB
B=Path(sys.argv[1]);D=Path(sys.argv[2])
A=B/'assets/village';C=D/'assets/village'
def file(p):return GLB(C/(p+'.glb'))
def plain(p):return json.loads((C/(p+'.json')).read_text())
def xyz(g,n):return g.read(n)[g.read(n,'indices')].astype(float)
def local(p):return (np.asarray(p)-[-297.,26.4,-146])*[-1.,1.,-1.]
def match(p):
    a=(B/p).read_bytes(); b=(D/p).read_bytes()
    assert a==b,p
    print('PROTECTED',p,hashlib.sha256(a).hexdigest()[:16])
for p in ['assets/landmarks/berth.glb','assets/landmarks/port.glb','assets/village/LittleShop.glb',
          'assets/village/ShopGround.glb','assets/village/ShopRoute.glb','assets/village/LaneGrade.glb',
          'scripts/player_controller.gd','scripts/school_gate.gd','scripts/cape_view.gd']:
    match(p)
# Verify the actual retired primitives and colliders, not a visibility flag.
bank=file('SchoolBanks');lane=file('LowerPoolLane')
assert 'SchoolClimb-col' not in bank.meshes
assert not any(i for i in lane.meshes if 'Road' in i or 'Bank' in i)
assert set(file('CampusEntryGround').meshes)=={'GateRoad-col'}
assert not any(i for i in file('CampusVerge').meshes if 'RetainingStone' in i or 'Support' in i)
assert local(xyz(bank,'SchoolBank-col'))[:,:,2].max()<=20.001
old=GLB(A/'SchoolBanks.glb')
count=len(old.read('SchoolClimb-col','indices'))
oldRoad=local(old.read('SchoolClimb-col'))
print('OLD ROUTE removed',count,'triangles and corresponding Godot -col; old extent',oldRoad.min(0).round(2),oldRoad.max(0).round(2))
for path in ('scripts/school_approach.gd','scripts/island_atlas.gd','scripts/school_ascent.gd'):
    text=(D/path).read_text()
    assert 'SchoolClimb' not in text and '-170.5' not in text
for item in ['climb','route']:
    p=local(plain('school_grade')[item])
    assert not ((p[:,0]>-6.0)&(p[:,0]<24.4)&(p[:,2]>27.)&(p[:,2]<39.)).any(),item
    print('GUIDE',item,len(p),'stations',np.linalg.norm(np.diff(p[:,::2],axis=0),axis=1).sum())
a=GLB(A/'ground.glb');b=file('ground')
assert set(a.meshes)==set(b.meshes)
for k in a.meshes:
    for k2 in a.meshes[k]['attributes']:
        assert a.read(k,k2).tobytes()==b.read(k,k2).tobytes(),(k,k2)
    if k!='IslandGround-col':
        assert a.read(k,'indices').tobytes()==b.read(k,'indices').tobytes(),k
# Verify every native removed triangle lies *inside* the replacement field.
k='IslandGround-col'
i=a.read(k,'indices');j=b.read(k,'indices')
def indices(m):return np.ascontiguousarray(m).view(np.dtype((np.void,m.dtype.itemsize*3))).ravel()
removed=~np.isin(indices(i),indices(j))
assert len(j)==len(i)-int(removed.sum()) and np.array_equal(i[~removed],j)
p=local(a.read(k)[i[removed]])
print('NATIVE GROUND',int(removed.sum()),'locally cut, original bounds',p.min((0,1)).round(3),p.max((0,1)).round(3))
assert p[:,:,2].min()>=19.999
r=file('CampusEntryGround')
k='GateRoad-col'; v=r.read(k).astype(float); f=r.read(k,'indices'); uv=r.read(k,'TEXCOORD_0')
assert len(v)==len(np.unique(v[:,::2],axis=0)) and np.isfinite(v).all()
t=v[f]
cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); assert (cross[:,1]>1.e-7).all()
print('SURFACE',len(v),'unique xz',len(t),'up-facing triangles')
def edges(f):
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    return np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
e,n=edges(f)
assert n.max()==2
rim=v[e[n==1]].mean(1)
assert not ((rim[:,0]>-62.)&(rim[:,0]<24.)&(rim[:,2]>20.01)&(rim[:,2]<42.)).any()
# Test every covered cell corner, mid-edge and centroid of a trimmed face.
q=np.concatenate([p.reshape(-1,3),p.mean(1),.5*(p[:,0]+p[:,1]),.5*(p[:,1]+p[:,2]),.5*(p[:,0]+p[:,2])])
u=np.unique(v[:,0]);w=np.unique(v[:,2])
present=np.zeros((len(u),len(w)),bool)
present[np.searchsorted(u,v[:,0]),np.searchsorted(w,v[:,2])]=True
x=np.clip(np.searchsorted(u,q[:,0],'right')-1,0,len(u)-2);z=np.clip(np.searchsorted(w,q[:,2],'right')-1,0,len(w)-2)
assert np.all(present[x,z]&present[x+1,z]&present[x,z+1]&present[x+1,z+1])
assert np.all(uv[(v[:,0]>-4.0)&(v[:,0]<23.)&(v[:,2]>31.)&(v[:,2]<37.8),0]<0)
# Weld by coordinate solely for topology inspection, as glTF duplicates sharp normals.
wall=file('CampusPoolWall')
wt=xyz(wall,'PoolWallFace')
assert np.array_equal(wt,xyz(wall,'PoolWallStructure-colonly'))
wp,wi=np.unique(wt.reshape(-1,3),axis=0,return_inverse=True)
we,wn=edges(wi.reshape(-1,3))
assert (wn==2).all() and len(wp)-len(we)+len(wt)==2
print('WALL watertight shell',len(wp),'logical vertices,',len(we),'paired edges;',len(wt),'identical visual and physics faces')
shell=file('B03_School')
old=GLB(A/'B03_School.glb')
for key in shell.meshes:
    if key not in ('B03Paving','B03Stone','HillsideLimits-colonly','B03Wood','B03Green','B03Plaster','B03Steel'):
        assert np.array_equal(xyz(old,key),xyz(shell,key)),key
for key in ['B03Stone','HillsideLimits-colonly']:
    assert len(xyz(shell,key))==len(xyz(old,key))-12
    assert not np.any(np.isclose(shell.read(key)[:,2],29.81))
for key in ['B03Paving','HillsideLimits-colonly']:
    x,y,z=shell.read(key).T
    assert not np.any(np.isclose(z,25.81)&(x> -14.2))
print('ALL STATIC CHECKS PASSED')

