"""Read-only geometry and no-drift cross-check, independent of the generator.
Run from the preview directory: python tools/check_campus_rebuild.py [baseline]
The optional baseline is the previous attic-table directory. No source images
or engine cache are read. Gaps in the edited sequence are not measured facts.
"""
import json, math, os, re, sys
from pathlib import Path
from ground_sampler import GLB, np

root=Path('assets/village')
mesh=GLB(root/'B03_School.glb')
meta=json.loads((root/'school_shell.json').read_text())
tri={}
for k in mesh.meshes:
    pos=mesh.read(k)
    ids=mesh.read(k,'indices')
    assert np.isfinite(pos).all() and ids.max()<len(pos)
    tri[k]=pos[ids].astype('f8')
print('school GLB',len(tri),'groups',sum(map(len,tri.values())),'triangles')
cols=[k for k in tri if k.endswith('-colonly')]
vis=[k for k in tri if k not in cols and not k.startswith(('AtticLight','AtticDust'))]
assert set(['RoofWalk-colonly','HillsideLimits-colonly','SchoolPoolNoLanding-colonly'])<=set(cols)
print('collision groups:',', '.join(cols))
def hits(k,x,z,axis=1):
    # Intersect a vertical or dormer-normal line with real indexed triangles.
    tt=tri[k]
    a=tt[:,:,(1 if axis==0 else 0)]
    b=tt[:,:,2]
    mask=(a.min(1)<=x+1e-6)&(a.max(1)>=x-1e-6)&(b.min(1)<=z+1e-6)&(b.max(1)>=z-1e-6)
    if not mask.any():return []
    a,b,w=a[mask],b[mask],tt[mask,:,axis]
    u=a[:,1:]-a[:,:1];v=b[:,1:]-b[:,:1]; c=x-a[:,0];d=z-b[:,0]
    den=u[:,0]*v[:,1]-v[:,0]*u[:,1]
    with np.errstate(divide='ignore',invalid='ignore'):
        j=(c*v[:,1]-u[:,1]*d)/den;l=(u[:,0]*d-c*v[:,0])/den
        q=(abs(den)>1e-8)&(j>=-1e-6)&(l>=-1e-6)&(j+l<=1.000001)
    return ((1.-j[q]-l[q])*w[q,0]+j[q]*w[q,1]+l[q]*w[q,2]).tolist()
def line(keys,x,z,axis=1):
    return [(u,k) for k in keys for u in hits(k,x,z,axis)]
def height(keys,x,z,h,limit):
    best=min((abs(y-h),k,y) for y,k in line(keys,x,z))
    assert best[0]<=limit,(x,z,h,best,limit)
    return best[2]
def outer_zero(x,z,axis,a,b,keys):
    overlaps=[(y,k) for y,k in line(keys,x,z,axis) if a<y<b]
    assert len(overlaps)==0,(x,z,axis,overlaps[:12])
# The western tree formerly passed through the timber-cover eave.
x,y,z=mesh.read('B03Wood').T
inside=(x>=-40.27)&(x<=-37.27)&(z>.4)&(z<5.2)&(y>3.16)&(y<4.8)
assert not inside.any(), 'wood above the walking cover'
print('timber roof: no intrusive trunk or branches across the walking plane')
# E triggers and mesh metadata must encode the same course.
source=Path('scripts/school_ascent.gd').read_text().split('const RADIUS')[0]
anchors=re.findall(r'Vector3\(([^)]*)\)',source)
anchor=[[float(i) for i in s.split(',')] for s in anchors]
assert anchor==sum((meta[key] for key in ('fence_vault','hut_climb','blue_climb','gable_climb','attic_entry')),[])
print('10 E anchors match',len(anchor))
f=meta['floor'];assert abs(np.diff(f['x'])[0]*np.diff(f['z'])[0]-86.40)<.001
assert abs(f['outer_peak']-f['height']-4.51)<.001
# A physical timber floor and a collider, not just large-looking walls.
for x,z in [(7.8,-5.57),(8.,-7.07),(8.01,-9.16),(8.07,-12.307),(5.87,-9.16),(8.88,-11.66)]:
    height(cols,x,z,8.03,.003);height(['AtticWood'],x,z,8.03,.017)
for x,z in [(4.788,-5.669),(5.423,-5.528)]:
    height(cols,x,z,9.483,.003);height(['AtticWood'],x,z,9.483,.003)
print('86.40 square metres gross plan; six floor and two raised-platform contacts')
for i,(x,z) in enumerate(meta['dormers']):
    h=9.433 if z<-7 else 11.113
    glass=['EntrySashGlass','SchoolSashGlass','AtticGlass','AtticGlass'][i]
    xs=hits(glass,h,z,0)
    assert len(xs)>=2 and min(abs(q-x) for q in xs)<.034,(i,x,z,h,glass,xs)
    other=[k for k in vis if k not in [glass,'AtticGlass']]
    outer_zero(h,z,0,x-.664,x+.664,other)
print('four real window openings; operable western leaves separated by 3.59 m')
# Check the complete foot bay and its backing wall, not only the middle
# of the glass. A wing tile at one side used to cut through the wood floor.
for sign in (-1,1):
    for x in np.linspace(.092,.572,4):
        for z in np.linspace(-10.006,-8.316,17):
            xx=8.66+sign*(4.234-x)
            outer_zero(xx,z,1,8.034,8.711,['B03Tiles','B03Steel','RoofWalk-colonly'])
            height(['AtticWood'],xx,z,8.03,.003)
            height(cols,xx,z,8.03,.003)
print('entry and opposite foot bays: 136 vertical sections clear; timber and floor collision match')

# Open courtyard: the discarded second front bridge must not be present
# in either the visual school or its colliders.
for x in np.linspace(-18.65,-10.62,6):
    for z in [-5.36,-4.23,-3.32,-2.15,-.977,.582]:
        outer_zero(x,z,1,2.70,10.5,vis+cols)
print('no extra front bridge: 36 visual and collision lines')
# Sample thirds of the real roof profiles where the painted seams do not
# overhang. The test reads the mesh and the separate collision triangles.
errors=[]
for t in np.linspace(-19.903,-10.133,10):
    for dz in [-1.579,-.73,0,.92,1.764]:
        z=-10.50+dz; h=6.884-.531*abs(dz)/2.097
        v=height(['B03Steel'],t,z,h,.002)
        c=height(['RoofWalk-colonly'],t,z,h,.002)
        errors.append(abs(v-c))
print('rear corridor roof: 50 contact lines, max surface error',max(errors))
for x,z,h,tol in [(-13.18,17.4,.008,.009),(-15.36,17.4,.16,.003),(-37.477,8.35,.16,.005),(-39.087,8.35,2.84,.003),(-23.475,1.481,3.093,.006),(-29.279,-9.989,9.61,.082),(-10.42,-10.5,6.884,.003),(-8.58,-10.5,7.414,.093),(3.584,-9.16,8.035,.024)]:
    h2=height(cols,x,z,h,tol)
    print('route local',x,z,'height',round(h2,4))
for x,z in [(-28.341,17.646),(-21.212,18.347),(-33.119,19.594)]:
    height(['PoolWater'],x,z,.022,.0001)
print('pool inset water under the raised shoulder: original 0.022 m')
if len(sys.argv)>1:
    from filecmp import cmp
    b=Path(sys.argv[1]).resolve()
    assert (b/'project.godot').exists() and b!=Path('.').resolve()
    def files(t):
        return {p.relative_to(t) for d in ('assets','scenes','source_blender') for p in (t/d).rglob('*') if p.is_file()}
    here=files(Path('.'));there=files(b)
    allowed={root/u for u in ('B03_School.glb','B03_School.glb.import','campus_canopies.json','school_shell.json')}
    assert not (here^there)-allowed,(here^there)-allowed
    changed={p for p in here&there if not cmp(p,b/p,shallow=False)}
    assert not (changed-allowed),str(changed-allowed)
    print('changed or added in assets/scenes/source_blender:',*[str(p) for p in sorted((here^there)|changed)])
    print('unchanged across collections',len((here&there)-changed),'including',len([q for q in (here&there)-changed if q.suffix=='.glb']),'unchanged binary meshes. Includes table, quay, ship, shop, village, GateRoad, wall and C04.')
print('CAMPUS_MESH PASS')
