"""Geometry records retained by the independent Natural Walk placement audit."""
from merge_natural import *
from math import ceil, cos,sin,radians,hypot,atan2,pi,dist
import ast,sys,os,shutil
os.environ.setdefault("SEAWALL_FIELD_MODULE",str(C.parent/"tmp/terrain.so"))
from seawall_surface import Field,local,inverse,get
from cape_ribbons import save
from ground_sampler import GLB,grid,XS,ZS,sample_field
SRC=S/'site'
DST=C.parent/'tmp'/'sites'
DST.mkdir(exist_ok=True,parents=True)
MOUNT=P/'source_blender/village'
TERRAIN='ground LaneGrade ShopGround SchoolBanks CampusEntryGround MountainTrail HarborRidgeStudy'
def model(k):return GLB(SRC/(k+'.glb.b'))
def getsrc(name):return read(SRC/(name+'.json.b'))
def field_for_stage():
    f=Field(A,'')
    for key in TERRAIN.split():
        terrain=key+'.glb'
        m=GLB((DST if (DST/terrain).exists() else A)/terrain)
        for name in m.meshes:
            if not name.endswith('-col'):continue
            p=m.read(name)
            if key=='CampusEntryGround':p=local(p)
            if key=='MountainTrail':p=p+[-150,0,130]
            f.add(name,p[m.read(name,'indices')])
    return f
def remesh(m,name,changed=None):
    p=m.read(name)
    if changed is None:changed=np.ones(len(p),bool)
    poly=m.read(name,'indices')
    poly=poly[np.any(changed[poly],axis=1)]
    if not len(poly) or 'NORMAL' not in m.meshes[name]['attributes']:return
    n=m.read(name,'NORMAL')
    a,b,c=p[poly].transpose(1,0,2)
    face=np.cross(b-a,c-a)
    rev=(face*n[poly].sum(1)).sum(1)<0
    face[rev]*=-1
    accum=np.zeros_like(n)
    for i in range(3):np.add.at(accum,poly[:,i],face)
    mag=np.linalg.norm(accum,axis=1)
    good=(mag>1.e-7)&changed
    n[good]=accum[good]/mag[good,None]
def finish(m,ks,dest=None):
    if not dest:dest=DST/m.file.name.removesuffix('.b')
    edits={}
    for k in ks:
        v=m.read(k)
        remesh(m,k)
        edits[m.meshes[k]['attributes']['POSITION']]=v
    save(m,edits,dest)
def transform(deg):
    c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg))
    return np.array([[c,-s],[s,c]])
def sat(a,b):
    ax=np.vstack((a.ax,b.ax))
    return np.max(abs(ax@(a.cent-b.cent))-abs(ax@a.ax.T)@a.hw-abs(ax@b.ax.T)@b.hw)
def distance(p,h):
    q=abs((p-h.cent)@h.ax.T)-h.hw
    return np.linalg.norm(q.clip(0,None),axis=-1)+np.minimum(0,q.max(axis=-1))
# Use geometry-only definitions from the supplied authoring source; never import
# the build script itself (its original CLI writes all three settlements).
src=ast.parse((P/'tools/build_house_settlement.py').read_text())
nodes=[n for n in src.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('House','positions')]
exec(compile(ast.Module(nodes,type_ignores=[]),'survey','exec'),globals())
def rows(field_current,stage=False):
    global field
    field=field_current
    ss={r['id']:r for r in read(A/'settled.json')}
    for project,file,k,rec,lid,g in ast.literal_eval(next(t.value for t in src.body if isinstance(t,ast.Assign) and isinstance(t.targets[0],ast.Name) and t.targets[0].id=='CASES')):
        parent=DST if stage and (DST/f'{project}.glb').exists() else A
        m=GLB(parent/f'{project}.glb')
        for j,(o,a) in enumerate(zip(read(A/f'{rec}.json')[lid],positions(file,k),strict=True)):
            h=House(j,o,a,project);h.cent=h.world(0,0)[::2];h.ax=np.array([h.world(1,0)[::2]-h.cent,h.world(0,1)[::2]-h.cent]);h.hw=np.array([h.A+.46,h.B+.44]);h.yawdeg=(a[4]+180*(project=='LowerPoolLane'))%360
            row=ss[h.id];h.stairs=np.asarray(row['walk'] or [h.world(h.delta,h.B+.365,.2015),h.world(h.delta,h.B+.622+.248*row['old_treads'],.137-.165*row['old_treads'])]);h.embeds=[];fe=h.bounds(h.w+.92,h.d+.88,0,0);h.dirt=fe.min(),fe.max();h.fcount=len(fe)
            for nm in ['HamStones',g]:
                q=(m.read(nm)-h.o)@h.rot.T;idx=m.read(nm,'indices')
                around=(np.isclose(abs(q[:,0]),h.hw[0],atol=.0004)&np.isclose(abs(q[:,2]),h.hw[1],atol=.0004))
                f=q[idx[around[idx].all(1)]]
                assert len(f)==12,(h.id,nm,len(f))
                h.embeds.append([h.dirt[0]-f[...,1].min(),f[...,1].max()-h.dirt[1],f[...,1].max(),f[...,1].min()])
            yield h
def install(names):
    for name in names:
        src=DST/name
        dest=MOUNT if name.endswith('.npz') else (P/'assets/landmarks' if name=='berth.glb' else A)
        if not (dest/name).exists() or src.read_bytes()!=(dest/name).read_bytes():
            shutil.copyfile(src,dest/name)
            print('installed',name)
def stitch(m,builder,omit,name,alter=()):
    """Joining mesh sections without re-exporting later hand-edited components."""
    patch={}
    for k in sorted(set(builder.groups.keys())|set(omit)|set(alter)):
        old=m.meshes[k]
        if k in alter:remesh(m,k)
        v=m.read(k)
        raw=m.read(k,'indices')
        mark=np.zeros(len(raw),bool)
        for a,b in omit.get(k,[]):
            test=(raw>=a)&(raw<b)
            assert np.all(test.any(1)==test.all(1)),(k,a,b)
            mark|=test.all(1)
        new=builder.groups[k] if k in builder.groups else None
        if new:
            pv,pn,pc,pi=new
            base=len(v)
            ix=np.concatenate([raw[~mark].ravel(),np.asarray(pi,dtype=int)+base])
            assert ix.max()<np.iinfo(raw.dtype).max,(k,ix.max(),raw.dtype)
            patch[old['indices']]=ix.astype(raw.dtype).reshape(-1,1)
            for att,key in old['attributes'].items():
                buff=m.access(key)
                arr=np.asarray({'POSITION':pv,'NORMAL':pn,'COLOR_0':pc}[att],float)
                if arr.shape[1]==3 and buff.shape[1]==4:arr=np.column_stack([arr,np.ones(len(arr))])
                if buff.dtype==np.uint8:arr=np.clip(np.round(arr*255.),0,255)
                patch[key]=np.vstack([buff,arr[:,:buff.shape[1]]]).astype(buff.dtype)
        else:
            patch[old['indices']]=raw[~mark].reshape(-1,1)
            patch[old['attributes']['POSITION']]=v
    save(m,patch,DST/name)
