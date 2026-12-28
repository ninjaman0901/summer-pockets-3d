"""Adapt native path strips without replacing village ground.
Open the central slope by retiring the old V shortcut; narrow the public
foot tread in phase 2. Use the actual survey row interpolation and preserve
underlying grades/crown, all doors and the original safety shoulders.
"""
import os, sys
from merge_natural import *
from ground_sampler import GLB, grid, sample_field, XS, ZS
os.environ.setdefault('SEAWALL_FIELD_MODULE',str(C.parent/'tmp/terrain.so'))
from cape_ribbons import save,check,conform,Field
phase=1 if '--phase1' in sys.argv else 2
g=GLB(S/'ground.glb.b')
field=grid(g.read('IslandGround-col'))
F=Field(A,'')
F.add('ground',g.read('IslandGround-col')[g.read('IslandGround-col','indices')])
t=read(S/'terrain_contract.json')
w=read(S/'footways.json')
T=t['trails'];hist={}
# Contract n : walkway extents. Locally flare to protect service doors or
# shared forks. 1.5 metres is the worn tread, not a collision wall.
bands={
'ValleyRoad':[(0,67,1.2,1.7),(138,229,1.13,1.5),(229,289,1.2,1.7)],
'SchoolRoad':[(0,80,1.21,1.69),(80,222,1.2,1.68),(222,390,1.2,1.6)],
'CountryRoad':[(104,253,1.4,1.9),(253,367,1.3,1.7)],
'SchoolLane':[(0,54,.98,1.32)],
'IslandRingRoad':[(596,732,1.4,1.9),(863,974,1.3,1.7),(974,1122,1.12,1.58),(1122,1268,1.22,1.69)],
'CapeRoad':[(117,403,1.35,1.8),(403,450,1.0,1.5)],
'BeachRoad':[(0,310,1.23,1.98)],
'WestRoad':[(0,396,1.44,2.09)],
'ReservoirWalk':[(0,240,1.2,1.7)],
'JettyLane':[(0,112,1.3,1.8)],
'ForestPass':[(0,231,1.25,1.8)]}
hubs={'IslandRingRoad':[596,642,737,748,863,974,1122,1268],
    'SchoolRoad':[0,80,222,390],'CountryRoad':[104,202,250,253,367],
    'SchoolLane':[0,54,80],'CapeRoad':[114,403,450],'ValleyRoad':[0,67,138,229,289],
    'ForestPass':[0,96,162,231],'ReservoirWalk':[0,240],'JettyLane':[0,112]}
patch={}
for key,targets in bands.items():
    if phase==1 and key not in ['SchoolRoad','CountryRoad','ValleyRoad']:continue
    line=np.array(T[key] if key in T else t['ring_centerline_xyz'])
    raw=g.read(key);col=g.read(key,'COLOR_0')
    n=len(raw)//33
    assert n*33==len(raw) or (key=='ForestPass' and n*33+1==len(raw))
    p=raw[:n*33].reshape(n,33,3); pigments=col[:n*33].reshape(n,33,3)
    before=p.copy().astype(float)
    center=before[:,16,:];xz=center[:,[0,2]]
    # Never assume the proposal station equals a mesh strip index.
    chain=cumsum(line);dist=cumsum(center)
    station=np.interp(dist,chain,np.arange(len(line)))
    w0=np.linalg.norm((before[:,0]-before[:,-1])[:,[0,2]],axis=-1)
    strength=np.zeros_like(dist);width=w0.copy()
    sideload=np.zeros_like(dist)
    for lo,hi,small,big in targets:
        k=sm(chain[lo]-1,chain[lo]+4.7,dist)*sm(chain[hi]+1,chain[hi]-4.7,dist)
        tap=.5+.245*np.sin(dist*.236+.1*len(key))+.172*np.sin(dist*.523)+.066*np.cos(dist*1.316)
        wanted=small+(big-small)*tap
        # Compressed ribbon includes a very short feather strip on either side.
        width=np.minimum(width,w0+(wanted+.224-w0)*k)
        strength=np.maximum(strength,k)
    extent=np.ones_like(dist)
    for anchor in hubs.get(key,[0,len(line)-1]):
        extent=np.minimum(extent,sm(1.42,5.45,abs(dist-chain[anchor])))
    for pt in [[-248.6,-80.50],[-149,22.6],[-400.,-34.1],[-342.35,-188.894],[-45.,-135.]]:
        extent=np.minimum(extent,sm(1.6,5.5,np.linalg.norm(xz-pt,axis=1)))
    if key=='WestRoad':
        # Little aprons on doorways. Stay out of finished house footings.
        for row in read(A/'settled.json'):
            if row.get('replaced') and row.get('walk'):
                for p0 in [row['walk'][0],row['walk'][-1]]:
                    extent=np.minimum(extent,sm(1.65,4.5,np.linalg.norm(xz-np.array(p0)[[0,-1]],axis=1)))
    width=w0+(width-w0)*extent
    strength*=extent
    # A little lateral wear, varying through space; keep each survey centre
    # solidly on the tread, and leave existing stairs, gates and junctions still.
    drift=strength*(.132*np.sin(.122*dist+.42)+.077*np.sin(.33*dist)+.039*np.cos(.426*dist))
    normal=(before[:,-1]-before[:,0])[:,[0,2]]/w0[:,None]
    previous=sample_field(field,XS,ZS,before[:,:,0],before[:,:,2])
    lift=before[:,:,1]-previous
    scale=width/w0
    next_xz=xz[:,None,:]+normal[:,None,:]*drift[:,None,None]+(before[:,:,[0,2]]-xz[:,None,:])*scale[:,None,None]
    p[:,:,0]=next_xz[:,:,0];p[:,:,2]=next_xz[:,:,1]
    yb=sample_field(field,XS,ZS,p[:,:,0],p[:,:,2])
    assert np.isfinite(yb).all(), key
    p[:,:,1]=np.where(strength[:,None]>.00001,yb+lift,before[:,:,1])
    # COLOR is the same linear-space data used by the native road material.
    # .17 red is a soft outer lip; .44 the worn core; gaps are actual grass.
    radial=2*np.linalg.norm(before[:,:,[0,2]]-xz[:,None,:],axis=-1)/w0[:,None]
    body=sm(1.05,.68,radial)
    dye=np.stack([.158+.292*body,.283+.086*body,.092+.124*body],axis=-1)
    pigments+=((dye-pigments)*strength[:,None,None]).astype('f4')
    if len(raw)>n*33:
        # One previous exact-contact split on ForestPass.
        e=raw[-1].copy()
        j=np.argmin(np.linalg.norm(xz-e[[0,2]],axis=1))
        off=(e[[0,2]]-xz[j])*scale[j]+normal[j]*drift[j]
        raw[-1,[0,2]]=xz[j]+off
        raw[-1,1]=sample_field(field,XS,ZS,*raw[-1,[0,2]])+.012
        col[-1]=.5*(col[2927]+col[2961])
    part=g.meshes[key]
    if key=='ValleyRoad':
        # Accessor indices are triangle counts; split by spatial station, not
        # concatenating termini. No invisible walkway collision is left here.
        a,b=[int(np.argmin(np.linalg.norm(xz-q[[0,2]],axis=1))) for q in line[[67,138]]]
        assert (a,b)==(80,165)
        faces=g.read(key,'indices')
        assert len(faces)==(n-1)*64
        keep=np.concatenate([faces[:a*64],faces[b*64:]])
        assert not np.any((keep//33>a)&(keep//33<b))
        patch[part['indices']]=keep.reshape(-1,1)
        print('RETIRE',a,b,'removed',len(faces)-len(keep),'faces')
    else:
        faces=g.read(key,'indices')
        problems=check(F,raw,faces)
        if np.max(problems[:,0])>-.0017:
            patch.update(conform(F,key,g))
    worn=width[strength>.99]-.224
    hist[key]=[round(float(v),3) for v in np.percentile(worn,[0,50,100])]
    print(key,len(line),n,'worn width meters',hist[key], 'junctions kept')
    if key in w or key in ('ReservoirWalk','JettyLane','ForestPass'):
        w[key]=round(float(np.percentile(worn,85)),3)
# Retain the historical civil engineering grade table; overlay actual widths
# for the foot traffic and the matching two-terminus plant exclusion.
v=T['ValleyRoad'];T['ValleyRoad']=v[:68];T['ValleyNorth']=v[138:]
t['road_widths_m']['ValleyNorth']=t['road_widths_m']['ValleyRoad']
w['ValleyNorth']=1.54
t['natural_walk']={'south_end':T['ValleyRoad'][-1],'north_start':T['ValleyNorth'][0],
    'retired_m':round(cumsum(v[67:139])[-1],3),'west_detour_m':round(cumsum(T['CountryRoad'][104:251])[-1]+cumsum(T['SchoolRoad'][80:223])[-1],3),
    'tread_m_min_median_max':hist}
tmp=C.parent/'tmp/ground.generated'
save(g,patch,tmp)
q=GLB(tmp)
for key in hist:
    f=q.read(key,'indices')
    d=check(F,q.read(key),f)
    print('underlap',key,np.round(np.max(d[:,0]),6))
    assert np.max(d[:,0])<.001
assert np.array_equal(q.read('IslandGround-col'),g.read('IslandGround-col'))
tmp.replace(A/'ground.glb')
dump(A/'terrain_contract.json',t);dump(A/'footways.json',w)
if phase==2:
    import shutil
    shutil.copyfile(A/'ground.glb',C.parent/'tmp/ground.lanes')
    shutil.copyfile(A/'terrain_contract.json',C.parent/'tmp/terrain_contract.lanes')
print(t['natural_walk'])
