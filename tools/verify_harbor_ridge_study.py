"""Offline invariants for the local Harbor Ridge landform option.
Use from the project root. These are not a substitute for the input walk.
"""
from pathlib import Path
import numpy as np
import hashlib,json,math
from ground_sampler import GLB,grid,sample_field,XS,ZS
R=Path(__file__).resolve().parents[1]
P=R/'proof/harbor-ridge'
A=R/'assets/village'
def expect(ok,msg):
    if not ok: raise AssertionError(msg)
    print('OK',msg)
def read(name): return json.loads((A/(name+'.json')).read_text())
m=read('harbor_ridge_study')
t=read('terrain_contract')
houses=read('dock_homes')
orig=read('kato_walk')
indices=[]
glbs=[]
permitted={'scripts/roadside_dressing.gd','scripts/main_island.gd','scripts/west_inlet.gd','project.godot','run-summer-pockets.sh','README.md'}
for row in (P.parent/'kato-slope/SOURCE-KATO.sha256').read_text().splitlines():
    h,f=row.split('  ',1)
    if f in permitted:continue
    if f.endswith('.glb'):glbs.append(f)
    node=R/f
    if hashlib.sha256(node.read_bytes()).hexdigest()!=h:raise AssertionError('Unexpected change to '+str(f))
    indices.append(f)
expect(len(glbs)>55 and len(indices)>620,'All %d existing GLBs intact; %d unchanged KatoLane checksums including dock, ferry, house, school, mountain shrine and lighthouse.'%(len(glbs),len(indices)))
src=grid(GLB(A/'ground.glb').read('IslandGround-col'))
g=GLB(A/'HarborRidgeStudy.glb')
d=np.load(P/'checks/grade.npz')
X=d["xs"];Z=d["zs"];bed=d["bed"];base=d["base"];earth=d['earth']
def H(x,z):return sample_field(src,XS,ZS,x,z)
def new(x,z):return np.fmax(H(x,z),sample_field(earth,X,Z,x,z))
def pts(array):
    a=np.asarray(array)
    return a[:,0],a[:,2]
p=g.read("RidgeMantle-col");j=g.read('RidgeMantle-col','indices')
expect(abs(p[:,1]-sample_field(earth,X,Z,p[:,0],p[:,2])).max()<.00004,
       "In-file terrain vertices match the movement study to <0.04 mm.")
expect((p[j[:,1],2]-p[j[:,0],2]).min()>=-1.-1e-6,'Regular terrain neighbourhood.')
edges=np.concatenate([j[:,[0,1]],j[:,[1,2]],j[:,[2,0]]])
edges=np.sort(edges,axis=1)
pairs,count=np.unique(edges,axis=0,return_counts=True)
coast=p[np.unique(pairs[count==1])]
gap=H(coast[:,0],coast[:,2])-coast[:,1]
expect(count.max()==2 and gap.min()>=-.00001,'All %s boundary vertices meet or underlap the unedited soil. Worst separation %.4f m.'%(len(coast),max(0,-gap.min())))
# Count connected components, not just proximity between unrelated skins.
groups=np.arange(len(p))
def root(i):
    while i!=groups[i]: groups[i]=groups[groups[i]]; i=groups[i]
    return i
for i,k in pairs:
    if groups[i]!=groups[k]:groups[root(k)]=root(i)
ng=len(set(root(q) for q in range(len(groups))))
# The real valley stays low and open, so two actual front/back divides are
# expected, not an artificial buried triangle bridge masquerading as a saddle.
pieces={}
for q in range(len(groups)):
    i=int(root(q))
    pieces.setdefault(i,[]).append(q)
for i,lst in pieces.items():
    h=p[lst]
    print("FOLD",len(lst),"extents x,y,z",h.min(axis=0).round(2),h.max(axis=0).round(2))
expect(ng==2 and min(map(len,pieces.values()))>6400,
       'Two coherent exposed slopes, separated by the retained low ValleyRoad. %d vertices, %d terrain triangles.'%(len(p),len(j)))
expect(np.max(p[:,1])<79.78,'Tip lower than A, not a taller isolated cone.')
checkA=np.load(P.parent/'harbor-ridge-a/checks/grade.npz')
front=~d['wing']
for key in [25,35,45]:
    old_area=np.sum((checkA['bed']>=key)*.0625)
    a=np.sum((bed>=key)*d['area'])
    estimated=np.sum((bed>=key)*d['area']*front)
    print('Area ≥%d A=%.2f B=%.2f B-front=%.2f B-west=%.2f'%(key,old_area,a,estimated,a-estimated))
    assert a>old_area*1.8

x,z=np.meshgrid(X,Z,indexing='ij')
expect(np.max(abs(H(x,z)-base))<1e-5,'Base measurements use the real KatoLane earth grid.')
pad=m['plate_xz'];sx,y,sz=m['site']
def plateau(q,y,margin=.18):
    x0,x1,z0,z1=q
    x,z=np.meshgrid(np.arange(x0+margin,x1-margin,.159),np.arange(z0+margin,z1-margin,.159))
    diff=np.max(np.abs(new(x,z)-y))
    print('BENCH',q,'height',y,'max discrepancy',round(diff,4))
    return diff
expect(plateau(pad,y)<.022,'The proposed pad is coplanar away from its 18cm feather line.')
for i,r in enumerate(m['empty_reserves']):
    expect(plateau(r[:4],r[4])<.025,'Empty reserve %d has been height-checked only, not assigned to any building.'%(i+1))
x0,y0,z0=m['house_aabb'][0];x1,y1,z1=m['house_aabb'][1]
expect(pad[0]<sx+x0<sx+x1<pad[1] and pad[2]<sz+z0<sz+z1<pad[3],
       'Real residence extents %.2f x %.2f fit the proposed %.2f x %.2f bench; existing gate at %s, study gate at %s.'%(x1-x0,z1-z0,pad[1]-pad[0],pad[3]-pad[2],m['old_gate'],m['gate']))
# Terrain must not intersect even buffered plots. Ribbon has an additional
# independent footprint test, including the existing +X-facing door steps.
closest={}
for n,(x0,y0,z0,w,dx,h) in enumerate(houses[:30],1):
    margin=.45
    xx,zz=np.meshgrid(np.arange(x0-.5*dx-margin,x0+.5*dx+margin,.15),np.arange(z0-.5*w-margin,z0+.5*w+margin,.15))
    assert np.max(new(xx,zz)-H(xx,zz))<.001,('lot',n)
    gap=1000.
    for leg in ('slit_edges','turn_edges'):
        e=d[leg]
        xx=e[0,:,0,None]+np.linspace(0,1,13)*(e[-1,:,0]-e[0,:,0])[:,None]
        zz=e[0,:,2,None]+np.linspace(0,1,13)*(e[-1,:,2]-e[0,:,2])[:,None]
        dist=np.hypot(np.maximum(abs(xx-x0)-.5*dx,0),np.maximum(abs(zz-z0)-.5*w,0))
        gap=min(gap,np.min(dist))
    closest[n]=gap
    if gap<3.5:print("NEIGHBOR",n,"x",x0,"z",z0,"footing",y0,"ribbon clearance",round(gap,3))
expect(min(closest.values())>.14,'All 30 dock terrace footprints held; sampled design edge clears the occupied box by at least %.2f m.'%min(closest.values()))
trails={'port_old_steps':t['port_connector_xyz'],'ring':t['ring_centerline_xyz'],'scenic':orig['scenic'],'low':orig['rise'],**t['trails']}
for i,r in enumerate(orig['alleys']):trails['old_alley'+str(i)]=r
count=0
for name,path in trails.items():
    xx,zz=pts(path)
    keep=(xx>min(X)-8)&(zz>min(Z)-8)&(xx<max(X)+12)&(zz<max(Z)+8)
    if not np.any(keep): continue
    width=2.45 if name in ['CountryRoad','ValleyRoad','SchoolRoad'] else 1.15
    xx=xx[keep,None]+np.cos(np.arange(0,6.28,.30))*width
    zz=zz[keep,None]+np.sin(np.arange(0,6.28,.30))*width
    worst=np.nanmax(new(xx,zz)-H(xx,zz))
    expect(worst<=.0002,name+' buffered, original terrain rise %.5f m'%worst)
    count+=xx.size
print('Buffered route probes:',count)
# Check complete wet/land strips, not just a sparse row of sample circles.
def check_path(name,path,r):
    q=np.array(path,float)[:,[0,2]]
    a=q[:-1];b=q[1:]
    keep=(np.maximum(a[:,0],b[:,0])>=X[0]-9.)&(np.minimum(a[:,0],b[:,0])<=X[-1]+9.)&(np.maximum(a[:,1],b[:,1])>=Z[0]-9.)&(np.minimum(a[:,1],b[:,1])<=Z[-1]+9.)
    count=0; worst=0.;which=None
    for u,v in zip(a[keep],b[keep]):
        vec=v-u;norm=np.linalg.norm(vec)
        if norm<.0001:continue
        perp=np.array([-vec[1],vec[0]])/norm
        edge=u+np.linspace(0.,1.,math.ceil(norm/.34)+1)[:,None]*vec
        edge=edge[:,None]+np.linspace(-r,r,23)[None,:,None]*perp
        xx,zz=edge[:,:,0],edge[:,:,1]
        test=new(xx,zz)-H(xx,zz)
        if np.nanmax(test)>worst:
            worst=float(np.nanmax(test));which=edge[np.unravel_index(np.nanargmax(test),xx.shape)]
        count+=test.size
    print('Corridor',name,'±%.2f m'%r,'probes',count,'max ground rise',worst,'at',which)
    assert count and worst<.0002
    return count
total=0
for name,path,margin in [('CountryRoad',t['trails']['CountryRoad'],3.75),('SchoolRoad',t['trails']['SchoolRoad'],3.75),('ValleyRoad',t['trails']['ValleyRoad'],3.75),('rise',orig['rise'],3.0),('old village',orig['village'],3.75),('C06 axis',[[-149.,5.37,22.595],[-149.,4.8,55.],[-146.5,4.68,57]],2.5)]:
    total+=check_path(name,path,margin)
print('Continuous old road buffers tested:',total)
for name,r in [('sunflowers',m['locked_sunflower']),('rice paddies',m['locked_paddies']),('C06 fields',[-171,-127,22.,58.]),('farm walls and fence',[-220.,-198.,23.,30.])]:
    xx,zz=np.meshgrid(np.arange(r[0],r[1]+.02,.25),np.arange(r[2],r[3]+.02,.25))
    expect(np.max(new(xx,zz)-H(xx,zz))<.0002,name+' and buffered edges retained')
for row in read('hamlets'):
    a,b,c=row['p']
    if X[0]-7.<=a<=X[-1]+7. and Z[0]-7.<=c<=Z[-1]+7.:
        xx,zz=np.meshgrid(np.arange(a-5.6,a+5.61,.28),np.arange(c-5.6,c+5.61,.28))
        expect(np.max(new(xx,zz)-H(xx,zz))<.0002,'resident '+row['id']+' preserved at '+str(row['p']))
padw=m['rear_shelf']
xx,zz=np.meshgrid(np.arange(padw[0],padw[1]+.01,.1),np.arange(padw[2],padw[3]+.01,.1))
crown=new(xx,zz);cn,ce=np.gradient(crown,.1,.1)
slopes=np.degrees(np.arctan(np.hypot(cn,ce)))
print('WEST CORE samples',xx.size,'height',crown.min(),crown.max(),'max/median slope',slopes.max(),np.median(slopes))
expect(np.max(slopes)<11., 'Western core is one gentle physical bench, not a flat photographic backdrop.')

# Assert connected crossing and upper shoulder including both edges.
for key in ['turn_edges','slit_edges']:
    path=d[key]
    along=np.linspace(0,1,9)[None,:,None]
    across=np.linspace(0,1,5)[None,:,None]
    total=0;max_intr=-1e4
    for ia,ib in [(0,1),(1,2),(2,3)]:
        a,b=path[ia],path[ib]
        # Match the two triangles used by the lane instead of bilinear interpolation.
        for tri in [(a[:-1],b[:-1],b[1:]),(a[:-1],b[1:],a[1:])]:
            v,w,s=tri
            for r in np.linspace(0,1,7):
                q=v[:,None]*(1-r)+(w[:,None]*across+s[:,None]*(1-across))*r
                xs,ys,zs=q[:, :,0],q[:,:,1],q[:,:,2]
                delta=new(xs,zs)-ys
                # Aisle contacts and the final flat terrace deliberately fade below level.
                core=(abs(xs+45.63)>1.04)&(abs(xs+54.08)>1.04)&(xs>-71.)
                if core.any():max_intr=max(max_intr,float(np.max(delta[core])))
                total+=core.sum()
    expect(max_intr<.007,"%s %d lane-interior probes, maximum uphill soil incursion %.4fm."%(key,total,max(0.,max_intr)))
for k in g.meshes:
    p=g.read(k)
    assert np.isfinite(p).all()
    assert g.read(k,'indices').max()<len(p)
print('Local terrain window:',X[[0,-1]],Z[[0,-1]],'sampled every',m['sample_m'],'m')
print('Original peak',m['peak_old'],'study peak',m['peak_new'],'raised m²',m['earth_raised_m2'])

# Check the integrations through a virtual inverse patch, not just a list of
# filenames. The optional layer may not take over any existing route or map.
unpatched={q.split('  ',1)[1]:q.split('  ',1)[0] for q in (P.parent/'kato-slope/SOURCE-KATO.sha256').read_text().splitlines()}
def integration(path,surgical):
    txt=(R/path).read_text()
    for before,after in surgical:
        assert txt.count(before)==1,(path,before)
        txt=txt.replace(before,after)
    expect(hashlib.sha256(txt.encode()).hexdigest()==unpatched[path],path+' unchanged outside study-only hooks')
integration('scripts/roadside_dressing.gd',[('\tif has_node("../../Landmarks/HarborRidgeStudy"):\n\t\tpreload("res://scripts/harbor_ridge.gd").protect_study(_walks)\n','')])
integration('scripts/west_inlet.gd',[('"FishingTrack", "HarborRidgeStudy"]','"FishingTrack"]')])
integration('project.godot',[('Harbor Massif · Relief Study','Kato Lane · Island Walk'),('SummerPocketsIslandHarborMassifStudy','SummerPocketsIslandKatoLane')])
integration('run-summer-pockets.sh',[('  scripts/harbor_ridge.gd lighting/harbor_ridge_study.gdshader assets/village/{HarborRidgeStudy.glb,harbor_ridge_study.json}\n','')])
menu=(R/'scripts/main_island.gd').read_text()
first=menu.index('\t# Local test-only arrivals.')
stop=menu.index('\n',menu.index('\t"ridgewest":',first))+1
assert stop>first and menu[first:stop].count('\n')==7
integration('scripts/main_island.gd',[(menu[first:stop],''),('\t\t\t\t\tif "--old-hill" in args and key in ["ridgepass","ridgeslot","ridgegate","ridgebench","ridgewest"]:\n\t\t\t\t\t\tkey = "ridgeview"\n',''),('\tpreload("res://scripts/harbor_ridge.gd").install(landmark_root)\n','')])

