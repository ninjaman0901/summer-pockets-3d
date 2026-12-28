#!/usr/bin/env python3
"""Retire only the S222 to S390 cut in an independent /tmp cache.
Usage: python3 -B tools/continuity_saddle.py /path/to/E /tmp/saddle-test
Pure GLB/JSON, with no engine, no import, and no edits to the supplied project.
x,y,z are Godot (north negative z); design knots below use x,z,elevation.
"""
from pathlib import Path
import os,sys,json,hashlib,struct
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
sys.dont_write_bytecode=True
if len(sys.argv)!=3:raise SystemExit(__doc__)
P=Path(sys.argv[1]).resolve(strict=True);OUT=Path(sys.argv[2]).resolve()
assert Path('/tmp') in OUT.parents and P not in OUT.parents and OUT not in P.parents
A=P/'assets/village'; U=OUT/'assets/village'; proof=OUT/'proof/grass-saddle'
for d in (U,proof):
    d.mkdir(parents=True,exist_ok=True)
    assert OUT in d.resolve().parents
def write(path,data):
    assert OUT in path.resolve().parents and not path.is_symlink()
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
def read(k):return json.loads((A/(k+'.json')).read_text())
sys.path.insert(0,str(P/'tools'))
from ground_sampler import GLB,grid,sample_field,XS,ZS
import numpy as np
ct=read('terrain_contract');r=read('harbor_ridge_study')
gr=GLB(A/'ground.glb'); rid=GLB(A/'HarborRidgeStudy.glb')
G=P/'proof/episode-lane/grade.npz'
with np.load(G) as g:
    ox,oz,base,skin,bed=[g[q] for q in ['X','Z','base','skin','bed']]
assert tuple(ox[[0,-1]])==(-218.,-44.) and tuple(oz[[0,-1]])==(-60.,24.)
native=grid(gr.read('IslandGround-col'))
def floor(x,z):return sample_field(native,XS,ZS,x,z)
def e(x,z):return np.fmax(floor(x,z),sample_field(skin,ox,oz,x,z))
def mix(a,b,t):return a+(b-a)*t
def ramp(a,b,x):
    u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def tangent(t,d=.19):
    t=np.clip(t,0,1);return (t*t-np.maximum(0,t-d)**2-np.maximum(0,t+d-1)**2)/(2*d*(1-d))
def pchip(x,px,py):
    # Monotonic spline: no overshoots at the broadest point of the col.
    h=np.diff(px); sec=np.diff(py)/h
    dy=np.zeros(len(px));dy[0]=sec[0];dy[-1]=sec[-1]
    a=2*h[1:]+h[:-1];b=h[1:]+2*h[:-1]
    ok=sec[:-1]*sec[1:]>0
    dy[1:-1][ok]=((a[ok]+b[ok])*sec[:-1][ok]*sec[1:][ok])/(a[ok]*sec[1:][ok]+b[ok]*sec[:-1][ok])
    i=np.clip(px.searchsorted(x)-1,0,len(px)-2);t=np.clip((x-px[i])/h[i],0.,1.)
    return mix(py[i],py[i+1],t*t*(3-2*t))+h[i]*t*(1-t)*((1-t)*dy[i]-t*dy[i+1])
def distance(x,z,path):
    d=np.full(np.broadcast_shapes(np.shape(x),np.shape(z)),1.e8)
    p=np.asarray(path,float)
    for a,b in zip(p,p[1:]):
        dx,dz=(b-a)[[0,-1]]
        t=np.clip(((x-a[0])*dx+(z-a[-1])*dz)/max(.000001,dx*dx+dz*dz),0.,1.)
        d=np.minimum(d, ((x-a[0])-t*dx)**2+((z-a[-1])-t*dz)**2)
    return np.sqrt(d)
def length(path):
    return float(np.linalg.norm(np.diff(np.asarray(path)[:,[0,-1]],axis=0),axis=1).sum())
def repack(mesh,patch,dest):
    # Repack affected views only. Attribute formats and unchanged bytes survive.
    binary=bytearray();doc=mesh.doc;data={}
    for key,arr in patch.items():
        acc=doc['accessors'][key]
        assert not acc.get('byteOffset',0) and acc['bufferView'] not in data
        src=mesh.access(key)
        assert src.dtype==arr.dtype and src.shape[1]==arr.shape[1] and np.isfinite(arr).all()
        data[acc['bufferView']]=arr.tobytes()
        acc['count']=len(arr)
        if 'min' in acc:acc['min']=arr.min(0).tolist()
        if 'max' in acc:acc['max']=arr.max(0).tolist()
    for i,view in enumerate(doc['bufferViews']):
        lo=mesh.bin+view.get('byteOffset',0)
        piece=data[i] if i in data else mesh.raw[lo:lo+view['byteLength']]
        binary+=b'\0'*(-len(binary)%4)
        view.update(byteOffset=len(binary),byteLength=len(piece));binary+=piece
    binary+=b'\0'*(-len(binary)%4)
    doc['buffers'][0]['byteLength']=len(binary)
    s=json.dumps(doc,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    assert OUT in dest.resolve().parents and not dest.is_symlink()
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(s)+len(binary)+28,len(s),b'JSON')+s+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
def meshsave(g,key,attrs,faces):
    part=g.meshes[key]
    assert set(attrs)==set(part['attributes'])
    assert int(faces.max())<len(attrs['POSITION'])
    repack(g,{**{j:attrs[k] for k,j in part['attributes'].items()},part['indices']:faces.reshape(-1,1)},U/g.file.name)
def summary(t):
    v=np.asarray(t).ravel()
    return [round(float(s),4) for s in np.quantile(v,[0,.05,.5,.95,1])]
def arr(a,n=5):return np.round(np.asarray(a,float),n).tolist()
def stamp(name):return hashlib.sha256(name.read_bytes()).hexdigest()
# Verify that the authoritative live terrain and survey grid match, not just
# their dates. Never splice from a pre-E or already-trimmed SchoolRoad.
name='RidgeMantle-col';oldpos=rid.read(name)
oi,oj=ox.searchsorted(oldpos[:,0]),oz.searchsorted(oldpos[:,2])
assert np.array_equal(ox[oi],oldpos[:,0]) and np.array_equal(oz[oj],oldpos[:,2])
assert np.max(abs(skin[oi,oj]-oldpos[:,1]))<3.e-6
S=np.array(ct['trails']['SchoolRoad']); VN=np.array(ct['trails']['ValleyNorth']); ring=np.array(ct['ring_centerline_xyz'])
assert len(S)==391 and np.allclose(S[222],VN[0]) and np.allclose(S[-1],ring[1268])
W=gr.read('SchoolRoad'); I=gr.read('SchoolRoad','indices')
assert W.shape==(460*33,3) and len(I)==459*64 and abs(W[259*33+16,[0,2]]-S[222,[0,2]]).max()<.01
assert I[:259*64].max()==260*33-1
assert 'decorative_seed_S' not in ct['natural_walk']
stats={'old_section_m':round(length(S[222:]),4),'through_west_to_ring_m':round(length(VN)+length(ring[np.argmin(np.linalg.norm(ring-VN[-1],axis=1)):1269]),4),'retired_triangles':len(I)-259*64}
# One mantle, one vertex at every shared point, and the same diagonal convention as E.
X=np.r_[ox,np.arange(-43.5,13.1,.5)]
Z=np.r_[np.arange(-88,-60,.5),oz]
j0=Z.searchsorted(oz[0]);assert j0%2==0
x,z=np.meshgrid(X,Z,indexing='ij')
nat=floor(x,z);assert np.isfinite(nat).all()
reg=(slice(None,len(ox)),slice(j0,None));assert np.max(abs(base-nat[reg]))<.00002
prev=nat-.11;prev[reg]=skin
old=np.maximum(prev,nat)
K=np.array([(-131,-42,4.9),(-126,-52,5.4),(-118,-58,6.9),(-107,-62,9.3),(-98,-60,10.7),(-89,-58,11.5),(-82,-55,11.7),(-70,-53,10.4),(-57,-54,8.4),(-48,-59,7.4),(-36,-64,6.8),(-23,-64,5.8),(-15,-60,5.25),(-8,-55,4.8),(3,-53,4.2),(14,-53,4)],float)
def zcol(q):return pchip(q,K[:,0],K[:,1])
def hcol(q):return pchip(q,K[:,0],K[:,2])
x1=X[:,None];zc=zcol(x1);yc=hcol(x1)
# East of the turning point, taper the southern shoulder out before the village.
# The west shoulder comes up to (not over) the existing reserve walk.
north=-86.+.65*np.sin((x1+106)*.137)
slope=np.array(r['saddle'])[48:][::-1]
assert np.min(np.diff(slope[:,0]))>0
lip=np.interp(x1,slope[:,0],slope[:,2])-.26
south=mix(lip,-32.,ramp(-101.,-91.,x1))
south=mix(south,-46.,ramp(-91.,-58.,x1))
near=(z>zc)
side=np.where(near,south,north)
edge=np.where(near,e(x1,south),e(x1,north))
u=np.clip((z-zc)/(side-zc),0,1)
# Tie into the upper gardens in a calm shoulder. On all other sides the
# naturally rolling crossfall opens up gradually, merging into E at the lip.
knuckle=near*ramp(-138.,-130.,x1)*ramp(-90.,-100.,x1)
ease=mix(u*u*(1.14-.14*u),tangent(u),knuckle)
texture=.18*np.sin(x*.211+z*.095)+.09*np.sin(z*.281-x*.13)+.058*np.cos(.39*z+.251*x)
ideal=mix(yc,edge,ease)+texture*ramp(0,.36,u)*(1.-ramp(.59,.89,u))
tile=mix(1.-ramp(.68,1.,u),1.-ramp(.92,1.,u),knuckle)
west_gate=mix(ramp(-130.,-118.,x),tangent((x+130.)/15.,.16),ramp(0.,.41,u)*near)
edgeguard=west_gate*ramp(12.,-4.,x)*tile
# Avoid a mathematical crease where a higher existing flank overtakes the
# proposed meadow. Round its maximum, above existing surface only.
def smoothmax(a,b,r):return np.maximum(a,b)+np.maximum(r-np.abs(a-b),0.)**2/(4.*r)
shape=mix(old,smoothmax(old,ideal,.91),edgeguard)
# Blur in physical metres on E's uneven grid. Regrade inside the bank only;
# footprints outside, and the original terrain triangles, stay untouched.
def smooth(f,w):
    for axis,coord in enumerate([X,Z]):
        ds=coord[:,None]-coord[None,:]
        m=np.exp(-.5*(ds/w)**2)*np.gradient(coord)[None,:];m/=np.sum(m,axis=1)[:,None]
        f=(m@f if axis==0 else f@m.T)
    return f
for sm in [1.96,1.55,1.07]:
    rounded=smooth(shape,sm)
    shape=mix(shape,np.maximum(old,rounded),ramp(0,.37,edgeguard)*.92*(1.-near*ramp(-95.,-68.,x1)*ramp(.36,.77,u)*.49))
# Ease the old sharply cut western slope on real cross-sections.
a=shape[X.searchsorted(-130.),:][None,:];b=shape[X.searchsorted(-112.),:][None,:]
tie=mix(a,b,tangent((x+130.)/18.,.18))
tie=mix(shape,np.maximum(tie,old),ramp(-52.,-42.,z)*ramp(-110.,-116.,x)*ramp(-130.,-128.,x)*ramp(0.,.75,south-z))
# Soften the inherited 65-degree upper cut without moving the track it bears.
bank_y=e(x1,lip)
vrel=lip-z
sg=mix(1.21,.45,tangent((x1+130.)/20.,.19))
toe=np.maximum(vrel-.45,0.)
toe=np.where(toe<2.,toe*toe/4.,toe-1.)
cap=bank_y-sg*toe
crest=smoothmax(tie,cap,.75)
softened=mix(tie,crest,ramp(-130.,-125.,x1)*ramp(-96.,-106.,x1)*ramp(0.,1.25,vrel)*ramp(-50.,-42.,z))
shape=softened
lift=np.maximum(shape-old,0.)
# Keep mantle burial continuous and monotone: old skin goes no lower, and
# native ground remains intact. No separate path mesh or horizontal cap.
terrain=prev+lift+(old-prev)*ramp(0,.188,lift)
active=terrain>nat+.0008
# Preserve a native underlap on each inactive frontier. Even the most
# distant frame now meets earth, never the naked edge of another triangle.
bite=(~active)&(x>=-130.)&(x<=12.)&(z>=-87.)&(z<=-24.5)&(lift>0.)
terrain[bite]=np.minimum(terrain[bite],nat[bite]-.025)
# Enclose E's pre-existing submillimetre edge by one more strip of
# submerged triangles. Their heights are unchanged.
active|=((terrain>nat-.014)&(x> -130.)&(x<12.)&(z>-87.)&(z<-25.))
newbed=np.maximum(terrain,nat)
delta=newbed-old
def after(xx,zz):return np.fmax(floor(xx,zz),sample_field(terrain,X,Z,xx,zz))
def changes(q):
    p=np.array(q)
    return after(p[:,0],p[:,-1])-e(p[:,0],p[:,-1])
def xyz(xx,zz):
    return np.c_[xx,after(xx,zz),zz]
def grade(p):return np.diff(p[:,1])/np.linalg.norm(np.diff(p[:,[0,2]],axis=0),axis=1)
def normgrad(xx,zz,d=.18):
    return np.hypot((after(xx+d,zz)-after(xx-d,zz))/(2*d),(after(xx,zz+d)-after(xx,zz-d))/(2*d))
def route(interval):
    s=np.linspace(-131.,14.,1451);l=np.r_[0,np.cumsum(np.hypot(np.diff(s),np.diff(zcol(s))))]
    px=np.interp(np.linspace(0,l[-1],1+int(np.ceil(l[-1]/interval))),l,s)
    return xyz(px,zcol(px))
grass=route(.83);chain=route(.10)
frontage=np.array([*r['occupied_frontages'],[*r['plate_xz'],0]])
checks={}
for label,rows in {'VNorth':VN,'SchoolRoad':S[:223],'Ring':ring,'WestCountry':ct['trails']['CountryRoad'],'Rise':read('kato_walk')['rise'],**{name:r[name] for name in ['saddle','turn','slit','court']}}.items():
    q=np.asarray(rows);d=changes(q)
    checks[label]=round(float(np.max(np.abs(d[np.isfinite(d)]))) if np.any(np.isfinite(d)) else 0.,6)
for j,(l,b,m,n,_) in enumerate(frontage):
    v=delta[(x>=l-.35)&(x<=b+.35)&(z>=m-.35)&(z<=n+.35)]
    checks['lot%d'%j]=round(float(np.max(v,initial=0)),6)
print('preserved',checks)
assert max(checks.values())<.0001 and np.max(delta[(x< -130.)|(x>12.)])<1.e-6
assert np.min(delta)>-1.e-6
area=np.outer(np.gradient(X),np.gradient(Z))
stats.update(footprints_changed_m=checks,
    added_area_gt_5cm=round(float(area[delta>.05].sum()),3),fill_volume_m3=round(float((delta*area).sum()),3),
    high_delta_m=round(float(delta.max()),4),grass_crossing_m=round(length(grass),4),
    crossing_height=summary(chain[:,1]),crossing_grade=summary(grade(chain)),crossing_absmax=round(float(np.max(abs(grade(chain)))),4),
    updated_x=summary(x[delta>.005]),updated_z=summary(z[delta>.005]))
print('surface',stats)
# Sample accessible lateral terrain per north-south station independently
# of the short ordinary wayfinding trace. Trees are not collision walls.
xx=np.arange(-123,7.001,.25);dz=np.arange(-23.,23.001,.25)
skirt=normgrad(xx[:,None],zcol(xx)[:,None]+dz[None,:],.18)
st=np.searchsorted(dz,0.)
def breadth(limit):
    walk=skirt<=limit
    left=np.cumprod(walk[:,:st][:,::-1],axis=1).sum(1)
    right=np.cumprod(walk[:,st+1:],axis=1).sum(1)
    return np.where(walk[:,st],(left+right)*.25,0.)
stats['north_south_width_at_25_deg']=summary(breadth(np.tan(np.deg2rad(25))))
stats['north_south_width_at_30_deg']=summary(breadth(np.tan(np.deg2rad(30))))
stats['north_south_width_at_20_deg']=summary(breadth(np.tan(np.deg2rad(20))))
print('width',stats['north_south_width_at_25_deg'],stats['north_south_width_at_30_deg'],stats['north_south_width_at_20_deg'])
gf,gz=np.gradient(newbed,X,Z)
gradezone=np.hypot(gf,gz); mark=(delta>.08)
print('steepest',summary(gradezone[mark]),np.c_[x[mark],z[mark],newbed[mark],gradezone[mark]][np.argsort(-gradezone[mark])[:6]])
print('walk steep',np.round(chain[:-1][np.argsort(-abs(grade(chain)))[:5]],2))
print('outside steep',[(o,summary(normgrad(xx,zcol(xx)+o))) for o in (-7,-5,-3,0,3,5,7)])
if os.environ.get('STATS_ONLY'):sys.exit(0)
# The last kept section coincides with ValleyNorth; there is no cap in space.
# Never replace the two ends by one overland segment. Keep the prior path
# samples only for deterministic non-geographic botanical RNG bookkeeping.
ct['natural_walk']['decorative_seed_S']=ct['trails']['SchoolRoad']
ct['trails']['SchoolRoad']=ct['trails']['SchoolRoad'][:223]
ct['natural_walk']['retired_quarry_cut']={'former':'SchoolRoad[222..390]', 'from':S[222].tolist(),'to':S[-1].tolist(),'span_m':stats['old_section_m'],'public_bypass_m':stats['through_west_to_ring_m'],'status':'No path marking. Terrain only. The footpath via ValleyNorth and IslandRingRoad remains intact.'}
cut='SchoolRoad'
meshsave(gr,cut,{k:gr.read(cut,k)[:260*33] for k in gr.meshes[cut]['attributes']},I[:259*64])
write(U/'terrain_contract.json',ct)
# One index buffer for the entire old+new mantle. Every former row shared
# with E retains its coordinate and old odd/even parity. No dither decals.
def triangles(mask):
    ix=np.arange(mask.size,dtype=np.int32).reshape(mask.shape)
    a,b,c,d=ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]
    even=(np.indices(a.shape).sum(axis=0)&1)==0
    tri=np.stack([a,b,np.where(even,c,d),np.where(even,a,b),c,d],axis=-1).reshape(-1,3)
    return tri[mask.ravel()[tri].any(axis=1)]
oldtri=triangles(skin>base+.0008)
assert np.array_equal(oldtri, (oi*len(oz)+oj)[rid.read(name,'indices')])
tri=triangles(active)
vertices,nid=np.unique(tri.ravel(),return_inverse=True)
nid=nid.reshape(-1,3).astype('<u4')
gx,gz=np.gradient(terrain,X,Z)
norm=np.stack([-gx,np.ones_like(x),-gz],axis=-1)
norm/=np.linalg.norm(norm,axis=-1)[...,None]
mic=.53*np.sin(.61*x+.21*z)+.29*np.sin(.94*z+.23*x)+.23*np.cos(.57*z-.79*x)
stone=.59*np.sin(.23*x+.15*z)+.23*np.cos(.399*z-.168*x)+.22*np.sin(.52*z+.24*x)
# B below .245 means lime paving; here the lowest B is 63/255. A never
# changes. Red is zero throughout the new grass, with no painted shortcut.
exposure=1.-ramp(.30,.83,norm[:,:,1]+.046*stone+.08*mic)
tint=np.stack([np.zeros_like(x),exposure,np.maximum(.246,.54+.106*stone+.077*mic),np.ones_like(x)],axis=-1)
colors=np.rint(np.clip(tint,0,1)*255).astype(np.uint8)
oldC=rid.read(name,'COLOR_0');oldN=rid.read(name,'NORMAL')
# Keep the old branch's gently worn upper rim. Its red channel is not a road
# continuing down into the meadow. Nothing changes on occupied terraces.
same=(lift[oi,oj+j0]<.001)
colors[oi[same],oj[same]+j0]=oldC[same]
colors[oi,oj+j0,0]=oldC[:,0]
rim=oldC[:,2]<63
colors[oi[rim],oj[rim]+j0]=oldC[rim]
dn=np.linalg.norm(norm[oi,oj+j0]-oldN,axis=1)
lock=same&((dn<.0001)|(edgeguard[oi,oj+j0]<.00001))
norm[oi[lock],oj[lock]+j0]=oldN[lock]
pos=np.stack([x,terrain,z],axis=-1)
vp=pos.reshape(-1,3)[vertices].astype('<f4')
vn=norm.reshape(-1,3)[vertices].astype('<f4')
vc=colors.reshape(-1,4)[vertices]
meshsave(rid,name,{'POSITION':vp,'NORMAL':vn,'COLOR_0':vc},nid)
np.savez_compressed(proof/'grade.npz',X=X,Z=Z,base=nat,bed=newbed,skin=terrain)
stats['mantle_triangles']=len(tri);stats['mantle_vertices']=len(vp)
# Inspect open edges of the merged patch. All open borders of the new
# local sector must be buried in the native earth (not merely out of view).
border=np.sort(np.concatenate((nid[:,[0,1]],nid[:,[1,2]],nid[:,[2,0]]),axis=0),axis=1)
pair=border[:,0].astype('int64')*len(vp)+border[:,1]
keys,count=np.unique(pair,return_counts=True);assert int(count.max())==2
tags=keys[count==1];ends=vp[np.stack([tags//len(vp),tags%len(vp)],axis=1)]
p=ends.mean(axis=1)
mask=(p[:,0]>-130.51)&(p[:,0]<12.51)&(p[:,2]>-87.)&(p[:,2]<-24.6)
edge_xyz=ends[mask,0,None,:]+np.linspace(0.,1.,11)[None,:,None]*(ends[mask,1,:]-ends[mask,0,:])[:,None,:]
seam=edge_xyz.reshape(-1,3);leak=seam[:,1]-floor(seam[:,0],seam[:,2])
stats['new_boundary_probes']=len(seam)
stats['max_lip_above_native']=round(float(np.max(leak)),5)
print('boundary',len(seam),summary(leak),'worst',seam[np.argmax(leak)])
stats['submerged_edge_upper_mm']=round(float(np.max(leak)*1000.),2)
# Preserve dressing in one coherent actor. Retire the old false foreground
# skirt, which had no collisions. Do not pull down the actual high ridge.
f=GLB(A/'AnimeTerrainDressing.glb');tree='TimberWood';grasslayer='GrassTerrain'
sprays=read('anime_terrain_sprays')
vg=f.read(grasslayer).copy();ogn=f.read(grasslayer,'NORMAL').copy();gi=f.read(grasslayer,'indices')
near_front=(vg[:,0]>-130.)&(vg[:,0]<12.)&(vg[:,2]>=-83.)&(vg[:,2]<=-49.)
gg=vg[near_front].astype(float)
fl=after(gg[:,0],gg[:,2]);assert np.isfinite(fl).all()
# Keep the old far skyline. At the near edge, sink all coarse visual-only
# triangles below the 0.125–0.5m shared mantle, including their long spans.
relax=ramp(-83.1,-76.0,gg[:,2])
limit=fl-.91
vg[near_front,1]=mix(gg[:,1],np.minimum(gg[:,1],limit),relax)
dirty=(np.abs(vg[:,1]-f.read(grasslayer)[:,1])>1.e-5)
assert dirty.any() and not np.any(dirty&(vg[:,2]<-83.))
recalc=np.unique(gi[np.any(dirty[gi],axis=1)])
norms=np.zeros(vg.shape,np.float64)
gn=np.cross(vg[gi[:,1]]-vg[gi[:,0]],vg[gi[:,2]]-vg[gi[:,0]])
for ii in range(3):np.add.at(norms,gi[:,ii],gn)
norms/=np.maximum(np.linalg.norm(norms,axis=1,keepdims=True),1.e-8)
valid=recalc[np.linalg.norm(norms[recalc],axis=1)>.7]
ogn[valid]=norms[valid]*np.where((ogn[valid]*norms[valid]).sum(axis=1)<0,-1.,1.)[:,None]
stats['old_visual_skirt_sunk_vertices']=int(np.sum(dirty))
# Test all near visual triangle interiors against floor, not just vertices.
def foreground(v):
    q=v[gi];q=q[(q[:,:,0].max(1)>-130.)&(q[:,:,0].min(1)<12.)&(q[:,:,2].max(1)>=-76.0)&(q[:,:,2].min(1)<=-40.)]
    weights=np.array([(i/20,j/20,1.-(i+j)/20) for i in range(21) for j in range(21-i)])
    p=(weights@q).reshape(-1,3);p=p[(p[:,2]>=-75.)&(p[:,0]>-130.)&(p[:,0]<12.)]
    val=p[:,1]-after(p[:,0],p[:,2]);return len(p),float(val.max()),arr(p[np.argmax(val)],3)
stats['old_visual_above_fill']=foreground(f.read(grasslayer))
stats['new_visual_above_fill']=foreground(vg)
print('old new false skirt top dz',stats['old_visual_above_fill'],stats['new_visual_above_fill'])
# Rigid translation of each named trunk (36 faces as in E) and its own
# 2-3 associated crown ellipsoids, matched by their asset-generation order.
vt=f.read(tree).copy();it=f.read(tree,'indices');spr=np.asarray(sprays,float)
canopy=[2,2,3,2,2,3,2,2,3,2,2,3,2,2]
assert sum(canopy)==32
outliers={0:(-123.2,-47.20),1:(-118.36,-43.92),5:(-77.9,-47.6),7:(-56.2,-64.10),9:(-51.0,-50.3),13:(3.15,-47.06)}
shift_log=[];roots=[];base_spray=385
def shift_tree(first,n,i,w,where=None,floor_y=None,depth=1.77):
    sel=np.unique(it[first:first+n]);assert len(sel)==(66 if n==36 else 36)
    assert it[first:first+n].min()==sel.min() and sel.max()-sel.min()+1==len(sel)
    was=vt[sel[:6]].mean(0,dtype=np.float64)
    assert np.linalg.norm(spr[i,[0,2]]-was[[0,2]])<2.
    tx,tz=where if where else (float(was[0]),float(was[2]))
    ty=float(after(tx,tz)) if floor_y is None else float(floor_y)
    dest=np.array([tx,ty-depth,tz]);trans=dest-was
    vt[sel]+=trans
    for k in range(i,i+w):sprays[k][:3]=arr(spr[k,:3]+trans)
    ringfoot=vt[sel[:6]];h=after(ringfoot[:,0],ringfoot[:,2])
    bury=float(np.min(h-ringfoot[:,1])) if floor_y is None else float(floor_y-np.max(ringfoot[:,1]))
    d=float(distance(tx,tz,grass))
    shift_log.append(dict(face=first,crown_start=i,crown_count=w,delta=arr(trans),root=arr(dest),min_buried_m=round(bury,4),grass_clear_m=round(d,3)))
    assert bury>.62 and d>3.18,(first,bury,d)
    roots.append([tx,tz])
for j,w in enumerate(canopy):
    shift_tree(4276+36*j,36,base_spray,w,outliers.get(j))
    base_spray+=w
assert base_spray==417
# A pair of stems on the old noncolliding toe moves with that toe.
# Above Z -81 the silhouettes and their upper clusters must be preserved.
for j,start in ((2020,216),(2060,220)):
    shift_tree(j,20,start,2,depth=.93)
# The two tall stands at Z=-81.68 remain seated when the coarse shoulder
# changes by a small amount; rely on true mesh sample at their anchor.
for j,start in ((1980,212),(2000,214),(2040,218)):
    pt=vt[np.unique(it[j:j+20])[:6]].mean(0)
    idx=int(np.argmin(np.hypot(vg[:,0]-pt[0],vg[:,2]-pt[2])))
    assert np.linalg.norm(pt[[0,2]]-vg[idx,[0,2]])<.02
    old_h=f.read(grasslayer)[idx,1];depth=max(.74,float(old_h-pt[1]))
    shift_tree(j,20,start,2,floor_y=vg[idx,1],depth=depth)
stats['rigid_trees']=len(roots);stats['paired_canopies']=sum(item['crown_count'] for item in shift_log)
stats['nearest_baked_trunk_to_path']=round(min(q['grass_clear_m'] for q in shift_log),4)
stats['minimum_burial']=round(min(q['min_buried_m'] for q in shift_log),4)
print('trunk',stats['rigid_trees'],stats['nearest_baked_trunk_to_path'],stats['minimum_burial'])
write(proof/'tree-shifts.json',shift_log)
repack(f,{f.meshes[tree]['attributes']['POSITION']:vt,
          f.meshes[grasslayer]['attributes']['POSITION']:vg,
          f.meshes[grasslayer]['attributes']['NORMAL']:ogn},U/'AnimeTerrainDressing.glb')
write(U/'anime_terrain_sprays.json',sprays)
# Preserve all original procedural RNG calls. Adjust only root height, never
# the number or order of roots; no low trunk may stick through a new slope.
def plant_rows(rows,limit,change_min=.001):
    q=np.array(rows,dtype=float);dx=q[:,0];dz=q[:,2]
    valid=(dx>-130.)&(dx<12.)&(dz>-86.)&(dz<-24.5)
    ry=after(dx,dz);delta=ry-e(dx,dz)
    ids=np.where(valid&(delta>change_min))[0]
    updated=[]
    for i in ids:
        if limit and abs(rows[i][1]-ry[i])<.006:continue
        rows[i][1]=round(float(ry[i]),5);updated.append(int(i))
    return updated
groves=read('groves')
for k,rows in [('trees',r['trees']),('bracken',r['bracken']),('groves',groves['trees'])]:
    moved=plant_rows(rows,k=='groves')
    stats['regrade_'+k]=len(moved)
    print('regrade',k,len(moved))
# Three stems in the same small inherited stand collide with a north/south
# crossing. Distribute them into adjacent open ground; no new row of trees.
q=np.array(r['trees'])
at=grass[np.argmin(abs(grass[:,0]+84.))]
qnear=distance(q[:,0],q[:,2],[[at[0],at[2]],[at[0],at[2]+14.8]])
relocate=np.where(qnear<2.0)[0]
spares=[(-95.5,-66.),(-90.2,-64.6),(-88.8,-68.2),(-71.,-60.9),(-100.,-69.)]
assert len(relocate)<=len(spares)
for i,(a,b) in zip(relocate,spares):
    r['trees'][i][:3]=[a,round(float(after(a,b)),5),b]
stats['redistributed_existing_roots']=len(relocate)
write(U/'groves.json',groves)
r['grass_saddle']=arr(grass)
r['saddle_crossing']={'nature':'Free grass traverse, not a built road or a sourced route. Only an unmarked crossing and headroom trace.', 'west':S[222].tolist(),'east':S[-1].tolist(),'horizontal_m':stats['grass_crossing_m'],'replaces_cut_m':stats['old_section_m'],'max_surveyed_grade':stats['crossing_absmax'],'raised_extra_m2_over_5cm':stats['added_area_gt_5cm'],'additional_fill_m3':stats['fill_volume_m3']}
write(U/'harbor_ridge_study.json',r)
# Paths for physical validation by the integrator. First and last are
# exactly shared with the original S222/VN and R1268 junctions in XZ.
def spur(xp,offset):
    zz=zcol(xp)+np.linspace(0.,offset,int(np.ceil(abs(offset)/.55))+1)
    return xyz(np.full_like(zz,xp),zz)
def loop(legs):return np.vstack([legs[0]]+[p[1:] for p in legs[1:]])
crosswalks={}; parts=[];last=0
for xp,n,s in [(-84.,-14.4,14.8),(-44.,-12.6,11.2)]:
    row=int(np.argmin(abs(grass[:,0]-xp)))
    g=grass[row,0]
    north_path=spur(g,n);south_path=spur(g,s)
    for title,path in [('north',north_path),('south',south_path)]:
        crosswalks[str(int(xp))+'_'+title]=arr(path)
        stats['branch_'+str(int(xp))+title]=[round(length(path),2),round(float(np.max(abs(grade(path)))),4)]
    parts.extend([grass[last:row+1],north_path,north_path[::-1],south_path,south_path[::-1]])
    last=row
parts.append(grass[last:]);walk=loop(parts)
stats['continuous_with_side_tests_m']=round(length(walk),3)
write(proof/'walks.json',{'grass_saddle':arr(grass),'side':crosswalks,'combined':arr(walk),'west_detour_nav':{'start':'S222=ValleyNorth[0]','join':'ValleyNorth[-1]=ring[974]','end':'ring[1268]'}})
print('legs',[(k,v[0],v[-1]) for k,v in crosswalks.items()])
print('continuous',stats['continuous_with_side_tests_m'],'max offaxis grade',max(v[1] for k,v in stats.items() if k.startswith('branch_')))
# Re-open files and compare all protected arrays and indices to source.
for obj,key in [('ground.glb',{'SchoolRoad'}),('HarborRidgeStudy.glb',{name}),('AnimeTerrainDressing.glb',{tree,grasslayer})]:
    a=GLB(A/obj);b=GLB(U/obj)
    for k in a.meshes:
        if k in key:continue
        for att in ['indices',*a.meshes[k]['attributes']]:
            assert np.array_equal(a.read(k,att),b.read(k,att)),(obj,k,att)
    if obj=='ground.glb':
        assert np.array_equal(b.read(cut,'indices'),a.read(cut,'indices')[:259*64])
        assert np.array_equal(b.read(cut),a.read(cut)[:260*33])
    if obj=='HarborRidgeStudy.glb':
        assert np.array_equal(b.read(name),vp) and np.array_equal(b.read(name,'indices'),nid)
        assert np.all(np.cross(vp[nid[:,1]]-vp[nid[:,0]],vp[nid[:,2]]-vp[nid[:,0]])[:,1]>0)
stats['source_sha256']={str(f.relative_to(P)):stamp(f) for f in [G,*[A/p.name for p in sorted(U.iterdir()) if (A/p.name).is_file()]]}
stats['trial_sha256']={p.name:stamp(p) for p in sorted(U.iterdir())}
assert stats['max_lip_above_native']<=.00001 and stats['new_visual_above_fill'][1]<-.1
assert stats['crossing_absmax']<=.25 and stats['north_south_width_at_25_deg'][0]>=8.
assert stats['nearest_baked_trunk_to_path']>4.5 and stats['minimum_burial']>.58
write(proof/'survey.json',stats)
print('Done',OUT)
