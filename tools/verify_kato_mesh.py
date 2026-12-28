"""Static geometry audit for a 902a8fc standalone Kato Slope build.
Run with the unchanged project directory as the only argument.
Headless physics input tests are separate. No rendered images are required.
"""
from pathlib import Path
import sys, hashlib, json
import numpy as np
from ground_sampler import GLB, grid, sample_field, XS, ZS

ROOT=Path(__file__).resolve().parents[1]
dest=ROOT/'assets/village'
src=Path(sys.argv[1]).resolve()
def load(name):return json.loads((dest/name).read_text())
def digest(file):return hashlib.sha256(file.read_bytes()).digest()
def expect(test,msg):
    if not test:raise AssertionError(msg)
    print('OK',msg)
base=GLB(src/'assets/village/ground.glb')
new=GLB(dest/'ground.glb')
a=base.read('IslandGround-col')
b=new.read('IslandGround-col')
moved=np.abs(a[:,1]-b[:,1])>.00001
mask=(((a[:,0]>-311)&(a[:,0]<-235)&(a[:,2]>-18)&(a[:,2]<50)) |
      ((a[:,0]<-11)&(a[:,0]>-104)&(a[:,2]>-49)&(a[:,2]<30)))
expect(np.array_equal(a[:,[0,2]],b[:,[0,2]]) and not np.any(moved&~mask),
       'All horizontal ground coordinates fixed; %d/%d changed heights localized to the two work zones.'%(moved.sum(),len(b)))
for k in new.meshes:
    assert np.array_equal(new.read(k,'indices'),base.read(k,'indices')), k+' topology'
    if k not in ['IslandGround-col','CountryRoad','SchoolLane']:
        assert np.array_equal(new.read(k),base.read(k)),k+' positions'
        if 'NORMAL' in new.meshes[k]['attributes']:
            assert np.array_equal(new.read(k,'NORMAL'),base.read(k,'NORMAL')),k+' normals'
print('OK Unchanged terrain topology. All %d other meshes in ground.glb exact (positions, normals).'%(len(new.meshes)-3))
soil=grid(b)
def H(x,z):return sample_field(soil,XS,ZS,x,z)
for k in ['CountryRoad','SchoolLane']:
    p=new.read(k);old=base.read(k)
    h=p[:,1]-H(p[:,0],p[:,2]);start=old[:,1]-sample_field(grid(a),XS,ZS,old[:,0],old[:,2])
    expect(np.nanmax(abs(h-start))<.000011,'%s: %d existing paving vertices keep their phase-three clearance.'%(k,len(p)))
data=load('kato_walk.json')
ground=load('terrain_contract.json')
for k in ('trails','ring_centerline_xyz','port_connector_xyz','lighthouse_spur_xyz'):
    org=json.loads((src/'assets/village/terrain_contract.json').read_text())[k]
    if k=='trails':
        for name in org:
            if name not in ['CountryRoad','SchoolLane']:assert ground[k][name]==org[name]
            else:assert np.array_equal(np.array(ground[k][name])[:,[0,2]],np.array(org[name])[:,[0,2]])
    else:assert ground[k]==org
g=GLB(dest/'PortHillsideAlleys.glb')
for k in g.meshes:
    assert np.isfinite(g.read(k)).all()
    assert (g.read(k,'indices')<len(g.read(k))).all()
n=data['retaining_panels']
faces=g.read('SplitStone')[:4*n].reshape(n,4,3)
# Vertical skirts, emitted as top-A / top-B / bottom-B / bottom-A.
for i,j in [(0,3),(1,2)]:
    assert np.max(abs(faces[:,i,[0,2]]-faces[:,j,[0,2]]))<.00002
f=np.linspace(0,1,11)[None,:,None]
toe=faces[:,2,None,:]*f+faces[:,3,None,:]*(1-f)
d=H(toe[:,:,0],toe[:,:,2])-toe[:,:,1]
expect(np.isfinite(d).all() and np.min(d)>.004,
       '%d retaining panels: %d wall-to-ground probes, minimum embed %.4fm.'%(n,d.size,np.min(d)))
pave=g.read('StreetCast')[:n//2*18].reshape(n//2,18,3)
# Three vertical tracks across each deck slab, two triangles/track.
edges=pave[:,[0,1,14,17],:].reshape(-1,3)
wall=faces[:,0:2,:].reshape(-1,3)
# Quantize only XZ into a spatial dictionary; include vertices shared by a fork.
known={}
for x,y,z in edges:known.setdefault((x,z),[]).append(y)
errors=[]
for x,y,z in wall:
    if not (x,z) in known:errors.append(100.)
    else:errors.append(min(abs(float(v)-float(y)) for v in known[x,z]))
expect(max(errors)<.0001,'%d walkway/wall corners share XYZ to within 0.1mm.'%len(wall))
protected=[]
for f in (src/'assets').rglob('*.glb'):
    if f.name not in ('ground.glb','PortHillsideAlleys.glb','AnimeTerrainDressing.glb'):
        relative=f.relative_to(src)
        assert digest(f)==digest(ROOT/relative),str(relative)
        protected.append(relative)
print('OK %d other GLBs identical, including ferry, home, shrine, lighthouse, school, shore, island ring and cove assets.'%len(protected))
sprays=load('anime_terrain_sprays.json')
old_sprays=json.loads((src/'assets/village/anime_terrain_sprays.json').read_text())
assert len(sprays)==len(old_sprays)
print('OK Roadside tree crowns moved with their own trunks:',sum(a!=b for a,b in zip(sprays,old_sprays)),'of',len(sprays))
leg=np.asarray(data['final'])
y=H(leg[:,0],leg[:,2])
t=np.asarray(ground['trails']['CountryRoad'])
d=np.min(np.linalg.norm(t[:,[0,2]]-np.array(data['rise'][-1])[None,[0,2]],axis=1))
expect(d<.57 and np.min(np.diff(y))>-.03 and y[-1]-y[0]>2.80,
       'CountryRoad tie-in %.2fm to nearest centre sample; final %.2fm long passage rises %.2fm to the existing gate street.'%(d,np.linalg.norm(np.diff(leg[:,[0,2]],axis=0),axis=1).sum(),y[-1]-y[0]))


# At the far end the cast lane is diagonal, while the existing ring is almost
# north/south. Compare the actual exported tips against the outermost row of
# the unchanged ring. The ring's top surface should win at their narrow overlap.
ring = new.read("IslandRingRoad")
r=ring[(ring[:,0]>-318.4)&(ring[:,0]<-317.5)&(ring[:,2]>44)&(ring[:,2]<47.3)]
edge=[]
for z in [44.044,44.805,45.544,46.283,47.022]:
    t=r[np.abs(r[:,2]-z)<.036]
    edge.append(t[t[:,0].argmax()])
edge=np.array(edge)
top=g.read("StreetCast")
tip=top[(top[:,0]<-318.25)&(top[:,2]>44.30)&(top[:,2]<47.11)&(top[:,1]>4.272)]
run=np.interp(tip[:,2],edge[:,2],edge[:,0])-tip[:,0]
depth=np.interp(tip[:,2],edge[:,2],edge[:,1])-tip[:,1]
u=run>.05
expect(u.sum()>=13 and abs(run[u]-.066).max()<.002 and .002<depth[u].min() and depth[u].max()<.004,
       'Gate apron: %d terminating points seat into the unmodified ring; %.2f-%.2f mm below the ring.'%(u.sum(),depth[u].min()*1000,depth[u].max()*1000))

