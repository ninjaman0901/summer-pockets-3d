"""K village street refit (J is read-only).
redrape(src_project, out_assets, ground)
  src_project = J project directory; out_assets = independent K assets/village.
  ground(XZ) -> heights, for an (N,2) NumPy array, in Godot world metres.
  Run after regrading. Read source strips from J, and patch only the four
  ribbons, the old jetty dressing, its brush and the six Y columns of the
  contract. Existing out_assets/ground.glb and terrain_contract.json are
  kept as the basis, including any terrain changes. Re-running is supported.
  No Godot or Blender needed. Requires NumPy and J tools/ground_sampler.py.
"""
from pathlib import Path
import copy, importlib.util, json, struct
import numpy as np

ORIGIN=np.array([-251.,0.,-248.])
STAMP=['IslandRingRoad','JettyLane','BeachRoad']
def _sm(a,b,x):
    v=np.clip((x-a)/(b-a),0,1)
    return v*v*(3.-2.*v)
def _sampler(project):
    s=importlib.util.spec_from_file_location('_civic_ground_sampler',project/'tools/ground_sampler.py')
    module=importlib.util.module_from_spec(s);s.loader.exec_module(module)
    return module

def _pack(gl,patch,remove=()):
    # Authoring geometry only; no replacement of the collision under the path.
    doc=copy.deepcopy(gl.doc)
    assert len(doc['buffers'])==1 and not doc.get('animations') and not doc.get('skins') and not doc.get('images')
    if remove:
        # FishingTrack.glb has one independent node per mesh. The entire
        # EnamelTrellis was on the uphill side and must not leave a zero-mesh
        # stub, invalid zero-length view or dangling hidden collision.
        assert not any(n.get('children') for n in doc['nodes'])
        keep=[j for j,n in enumerate(doc['nodes']) if n['name'] not in remove]
        remap={ix:j for j,ix in enumerate(keep)}
        doc['nodes']=[doc['nodes'][j] for j in keep]
        doc['meshes']=[doc['meshes'][n['mesh']] for n in doc['nodes']]
        for i,n in enumerate(doc['nodes']):n['mesh']=i
        for scene in doc['scenes']:scene['nodes']=[remap[i] for i in scene['nodes'] if i in remap]
    used=set()
    for m in doc['meshes']:
        for pr in m['primitives']:
            used.update(pr['attributes'].values());used.add(pr['indices'])
    ids={v:i for i,v in enumerate(sorted(used))}
    for m in doc['meshes']:
        for pr in m['primitives']:
            pr['indices']=ids[pr['indices']]
            pr['attributes']={k:ids[j] for k,j in pr['attributes'].items()}
    acc=[];views=[];slots=bytearray()
    for i in sorted(used):
        a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
        assert not a.get('byteOffset',0) and not b.get('byteStride',0)
        b=copy.deepcopy(b)
        buf=patch[i] if i in patch else gl.access(i)
        assert len(buf)>0 and buf.ndim==2 and np.isfinite(buf).all()
        a['bufferView']=len(views)
        if i in patch:
            a['count']=len(buf)
            if a['type']=='SCALAR':
                assert buf.min()>=0
                a['componentType']=5125 if buf.max()>65534 else 5123
                buf=np.ascontiguousarray(buf,'<u4' if a['componentType']==5125 else '<u2')
            else:
                assert a['componentType']==5126
                buf=np.ascontiguousarray(buf,'<f4')
            if 'min' in a or 'max' in a:
                a.update(min=buf.min(0).tolist(),max=buf.max(0).tolist())
        slots+=b'\0'*(-len(slots)%4);b.update(byteOffset=len(slots),byteLength=buf.nbytes)
        slots+=buf.tobytes();acc.append(a);views.append(b)
    doc.update(accessors=acc,bufferViews=views)
    slots+=b'\0'*(-len(slots)%4);doc['buffers'][0]['byteLength']=len(slots)
    header=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    header+=b' '*(-len(header)%4)
    return struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(slots),len(header),b'JSON')+header+struct.pack('<I4s',len(slots),b'BIN\0')+slots

def _read(p):return json.loads(Path(p).read_text())
def _json(q):return (json.dumps(q,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()

def _drape_field(src,ground,sampler):
    baseline=sampler.grid(src.read('IslandGround-col'))
    def old(q):
        q=np.asarray(q,float)
        return sampler.sample_field(baseline,sampler.XS,sampler.ZS,q[...,0],q[...,-1])
    def height(q,delta=False):
        a=np.asarray(q,float);size=a.shape[:-1];w=a.reshape(-1,a.shape[-1])[:,[0,-1]]
        # Independent shore, pier and remote routes stay byte-for-byte in place.
        x,z=w.T;use=(x>-337)&(x<-170)&(z>-283)&(z<-165)
        y=old(w)
        if delta: y0=y.copy()
        use=np.flatnonzero(use)
        for j in range(0,len(use),32768):
            jj=use[j:j+32768]
            hh=np.asarray(ground(np.ascontiguousarray(w[jj])),dtype=float).reshape(-1)
            if len(hh)!=len(jj) or not np.isfinite(hh).all() or hh.min() < -10:
                raise ValueError('ground() must sample the highest real soil, including the underlying native mesh')
            y[jj]=hh
        if delta:y-=y0
        return y.reshape(size)
    return old,height

def _start(p,col,no,old):
    # J had a 5.47 m inland drain at the asphalt verge. After its removal
    # carry the actual shell ribbon through the short gap into the fork,
    # preserving the offshore half and all 33 outer-shelf end positions.
    n=16
    w=_sm(33.,3.,np.arange(len(p)))[:,None,None]
    d=p[:,:,::2]-p[:,16:17,::2]
    r=np.linalg.norm(d,axis=2).max(1)
    p[:,:,::2]=p[:,16:17,::2]+d*(1.+w*(1.26/r[:,None,None]-1.))
    a=np.linspace(0,1,n,endpoint=False)[:,None,None]
    # Both rows are parallel to the shared street locally; no folded fan.
    ext=np.repeat(p[:1],n,axis=0)
    ext[:,:,::2]+=(np.array([-239.,-202.])-p[0,16,::2])*(1.-a)
    p=np.concatenate([ext,p],axis=0)
    p[:n+34,:,1]=old(p[:n+34])+.016
    col=np.concatenate([np.repeat(col[:1],n,axis=0),col],axis=0)
    normal=np.concatenate([np.repeat(no[:1],n,axis=0),no],axis=0)
    return p,col,normal

def _frames(k,n):
    j=(np.arange(33*(n-1+int(k=='IslandRingRoad'))).reshape(-1,33)[:,:-1]).ravel()
    f=(j+33)%(n*33)
    if k=='ShellTrack':t=np.c_[j,f,f+1,j,f+1,j+1]
    else:t=np.c_[j,f,j+1,j+1,f,f+1]
    return t.reshape(-1,3)

def _retint(k,p,c,weight):
    dz=np.linalg.norm(p[:,:,::2]-p[:,16:17,::2],axis=2)
    core=p[:,16];x=core[:,0];z=core[:,2]
    # Linear COLOR_0 feeds the existing concrete_walk / rural_island_lane
    # earth branches. Keep the collider untouched and feather both edges.
    fork=_sm(5.9,1.8,np.hypot(x+239,z+202))
    side=_sm(7.,1.,np.hypot(x+287,z+214))
    half=1.03+.069*np.sin(.48*x+.18*z)+.051*np.sin(.337*z-.12*x)+.276*fork+.09*side
    if k=='BeachRoad':half*=.871
    if k=='JettyLane':half*=.836
    half=np.minimum(half,dz.max(1)*.89)
    body=_sm(half[:,None]+.171,half[:,None]-.18,dz)
    dye=np.stack([.149+.291*body,.27+.094*body,.085+.131*body],-1)
    if k=='ShellTrack':
        # Same grass-to-soil pigment, on the head where it meets the
        # other two treads. Keep the salt-bleached seaward surface.
        hum=.48+.28*np.sin(5.32*p[:,:,0]+1.57*p[:,:,2])+.165*np.cos(9.97*p[:,:,0]-7.62*p[:,:,2])
        earth=np.stack([.381+.087*hum,.307+.09*hum,.193+.091*hum],axis=-1)
        dye=body[...,None]*earth+(1-body[...,None])*np.array([.201,.337,.107])
        weight=weight*_sm(-257.,-246.,z)
    return c+(dye-c)*weight[:,None,None]

def _unit_normals(p,t,n,where):
    v=p.reshape(-1,3);old=n.reshape(-1,3).copy()
    a,b,c=v[t].transpose(1,0,2)
    cr=np.cross(b-a,c-a)
    changed=np.repeat(where,33)
    yes=changed[t].any(1)
    assert (cr[yes,1]>0).all(),('folded road section',v[t[yes][cr[yes,1]<=0][0]])
    touch=np.unique(t[yes])
    buf=np.zeros_like(v)
    for a in t.T:np.add.at(buf,a,cr)
    old[touch]=buf[touch]/np.maximum(1.e-15,np.linalg.norm(buf[touch],axis=1)[:,None])
    return old

def _band(name,before,gl,ed,old,height):
    sh=name=='ShellTrack'; shift=ORIGIN if sh else np.zeros(3)
    pos=before.read(name).reshape(-1,33,3).astype(float)+shift
    col=before.read(name,'COLOR_0').reshape(-1,33,3).astype(float)
    nor=before.read(name,'NORMAL').reshape(-1,33,3).astype(float)
    assert np.array_equal(before.read(name,'indices'),_frames(name,len(pos)))
    if sh:pos,col,nor=_start(pos,col,nor,old)
    base=old(pos)
    h=height(pos)
    changed=np.flatnonzero(np.max(abs(h-base),axis=1)>.00065)
    if sh:changed=np.union1d(changed,np.flatnonzero(pos[:,16,2]>-254.3))
    if not len(changed):
        # Back to J in this area after a previous iteration.
        restore=gl.meshes[name]
        for k,aid in restore['attributes'].items():ed[aid]=before.read(name,k)
        ed[restore['indices']]=before.read(name,'indices').reshape(-1,1)
        return dict(rows=len(pos),modified=0)

    start=max(0,changed.min()-12);end=min(len(pos),changed.max()+13)
    index=np.arange(len(pos))
    w=np.ones(len(pos))
    if start>0:w*=_sm(start+1,start+9,index)
    if end<len(pos):w*=_sm(end-2,end-10,index)
    if name in ('ShellTrack','JettyLane'):w*=_sm(-283,-275,pos[:,16,2])
    col=_retint(name,pos,col,w)
    # The material itself is the edge, not an opaque elevated strip.
    # Tier spacing prevents coplanar shimmer at the common intersection.
    rim=np.abs(np.arange(33)-16)/16.
    bed={'IslandRingRoad':.021,'BeachRoad':.0095,'JettyLane':.012,'ShellTrack':.015}[name]
    lift=(1.-w[:,None])*(pos[:,:,1]-base)+w[:,None]*(bed-.0035*_sm(.71,1.,rim))[None,:]
    if not np.isfinite(lift).all():
        raise ValueError(('missing native ground',name))
    active=w>0
    pos[active,:,1]=h[active]+lift[active]
    initial=len(pos)
    # A ribbon bends longitudinally across *different* terrain triangles.
    # Refine whole 33-point stations where cross-edge/diagonal midpoint
    # ground differs by over 3 mm. Never split just one side of a join.
    last=np.arange(len(pos)-1)
    scan=last[active[1:]|active[:-1]]
    for iteration in range(5):
        if not len(scan):break
        a=pos[scan];b=pos[scan+1]
        l=lift[scan];r=lift[scan+1]
        mid=.5*(a+b)
        diag=.5*(a[:,:-1]+b[:,1:]) if sh else .5*(a[:,1:]+b[:,:-1])
        dl=.5*(l[:,:-1]+r[:,1:]) if sh else .5*(l[:,1:]+r[:,:-1])
        test=np.concatenate((mid,diag),axis=1)
        theo=np.c_[.5*(l+r),dl]
        soil=height(test)
        err=np.max(abs(test[:,:,1]-soil-theo),axis=1)
        length=np.max(np.linalg.norm(b[:,:,::2]-a[:,:,::2],axis=2),axis=1)
        want=(err>.0038)&(length>.091)
        if not want.any(): break
        cut=scan[want];mid=mid[want]
        mid[:,:,1]=soil[want,:33]+.5*(lift[cut]+lift[cut+1])
        def double(arr,v=None):
            if v is None:v=.5*(arr[cut]+arr[cut+1])
            return np.insert(arr,cut+1,v,axis=0)
        pos=double(pos,mid);col=double(col);nor=double(nor)
        lift=double(lift);w=double(w)
        ii=cut+np.arange(len(cut))
        scan=np.sort(np.r_[ii,ii+1])
    # Check the four distinct offsets of every changed pair of faces.
    # Keep original UV-free pigment interpolation; contact is a Y change.
    t=_frames(name,len(pos))
    pos=(pos-shift).astype('<f4').astype(float)+shift
    v=pos.reshape(-1,3)
    cl=lift.ravel()
    touched=np.repeat(w>0,33)
    # Within the continuous apron the material is painted *directly* on
    # GateRoad-col. End the four old ribbons at its seam, with no painted
    # overpass dividing the high roofs from the new descending fork.
    from ground_k import ramp
    edge=ramp(v)
    retired=(edge[t] > 1.25).all(1)
    valid=t[~retired]
    subset=valid[touched[valid].any(1)]
    fn=np.array([[.3333333333333333]*3,[.5,.5,0.],[.5,0.,.5],[0.,.5,.5]])
    def inspect(tris):
        q=fn@v[tris];offset=cl[tris]@fn.T
        ex=q[:,:,1]-height(q)
        # A few millimetres of seating only. The preserved J seaward
        # lips may be tucked into the bank outboard of the new terrain.
        need=np.minimum(.0038,offset-.0035)-ex
        return ex,need,offset
    ex,need,offset=inspect(subset)
    minseat=np.max(need,axis=1)
    bad=minseat>0
    corrected=int(bad.sum())
    if corrected:
        nudges=np.zeros(len(v))
        np.maximum.at(nudges,subset[bad].ravel(),np.repeat(minseat[bad]+.001,3))
        if nudges.max()>.033:
            i=np.argmax(nudges)
            raise ValueError('Inconsistent terrain height at %s %s: %.3f m residual after five subdivisions; supply final collider heights.'%(name,v[i,::2].tolist(),nudges[i]))
        v[:,1]+=nudges
        ex+=(nudges[subset]@fn.T)
    inner=(np.repeat(w>.99999,33)[subset]).all(1)
    core=ex[inner]; diff=ex[inner]-offset[inner]
    if core.size and (core.min()<.002 or core.max()>.046):
        j=int(np.argmax(abs(core-.013)))//len(fn)
        raise ValueError('road contact out of range at %s %s [%f,%f]'%(name,v[subset[inner][j]].mean(0).tolist(),core.min(),core.max()))
    final_normals=_unit_normals(pos,t,nor,w>0)
    m=gl.meshes[name]
    for key,data in [('POSITION',v-shift),('NORMAL',final_normals),('COLOR_0',col.reshape(-1,3))]:
        ed[m['attributes'][key]]=np.ascontiguousarray(data,dtype='<f4')
    ed[m['indices']]=valid.reshape(-1,1)
    safe=np.where(w>0)[0]
    return dict(replaced_by_native_uv=int(retired.sum()),source_rows=initial-int(sh)*16,rows=len(pos),refined=len(pos)-initial,
                modified=len(safe),corrected_faces=corrected,
                core_physical_mm=(np.round([1000*core.min(),1000*core.max()],3).tolist() if core.size else []),
                core_max_interp_err_mm=round(float(abs(diff).max())*1000,3) if diff.size else 0.,
                surface_probes=int(ex.size),core_probes=int(core.size))

def _component_keep(p,t,name):
    # Vertices are duplicated at hard edges. Weld by coordinates only for
    # the connectivity query; retain the original shading and index order.
    keys,lab=np.unique(p,axis=0,return_inverse=True);lab=lab.ravel()
    ids=lab[t]
    parent=np.arange(len(keys))
    for _ in range(100):
        ref=parent[ids]
        minimum=ref.min(1)
        if np.all(ref==minimum[:,None]):break
        np.minimum.at(parent,ref.ravel(),np.repeat(minimum,3))
        for i in range(4):parent=parent[parent]
    else:raise RuntimeError('component convergence: '+name)
    zmax=np.full(len(keys),-1.e5)
    np.maximum.at(zmax,parent,keys[:,2])
    keep=zmax[parent[ids[:,0]]]<=-254.
    if name in ('WillowWood','Fieldwalls-colonly'):
        # The last 1.6 m straight bamboo span straddles the cut. Remove
        # its dangling fence end rather than keeping a solitary post.
        bamboo=(keys[:,0]>-255.)&(keys[:,2]>-256.0)
        split=np.zeros(len(keys),bool);split[parent[bamboo]]=True
        keep&=~split[parent[ids[:,0]]]
    return keep

def _offshore_raise(p,height):
    # If the new field runs below the cut as well, retain each original
    # offshore part's embedding. Translate willow crowns by the same
    # relief as the corresponding roots rather than shearing tall trunks.
    d=height(p,delta=True)
    if not np.any(np.abs(d)>.0001):return np.zeros(len(p))
    x,y,z=p.T
    roots=np.array([[-260.27243,-256.4968],[-256.60309,-267.21595]])
    r=np.linalg.norm(p[:,None,::2]-roots,axis=2)
    j=r.argmin(1)
    s=_sm(4.0,5.4,y)*_sm(5.9,4.1,r.min(1))
    return d+(height(roots,delta=True)[j]-d)*s

def _trim_fishing(g,ed,height):
    removed=[];audit={}
    for name,m in g.meshes.items():
        if name=='ShellTrack':continue
        t=g.read(name,'indices')
        p=g.read(name).astype(float)+ORIGIN
        keep=_component_keep(p,t,name)
        audit[name]=dict(before=len(t),retired=int((~keep).sum()),after=int(keep.sum()))
        if not keep.any():
            removed.append(name);continue
        t=t[keep];ids=np.unique(t)
        pos=p[ids];assert pos[:,2].max()<=-254.
        pos[:,1]+=_offshore_raise(pos,height)
        for k,idx in m['attributes'].items():
            ed[idx]=pos-ORIGIN if k=='POSITION' else g.access(idx)[ids].copy()
        ed[m['indices']]=np.searchsorted(ids,t).reshape(-1,1)
    return audit,removed

def _contract(doc,height,src):
    touched={}
    pairs={k:doc[k] for k in ('ring_centerline_xyz','route_centerline_xyz','ring_waypoints_xyz','route_spots')}
    pairs.update({k:doc['trails'][k] for k in ('JettyLane','BeachRoad')})
    for key,seq in pairs.items():
        p=np.asarray(seq,float)
        delta=height(p,delta=True);hf=height(p)
        # A repeated bake may shrink the grading footprint. Reset formerly
        # elevated stations only if their original XZ has not been rerouted.
        original=src[key] if key in src else src['trails'][key]
        if len(original)==len(seq):
            xyz=np.asarray(original,float);x,z=p[:,::2].T
            zone=(x>-337)&(x<-170)&(z>-283)&(z<-165)
            same=np.all(p[:,::2]==xyz[:,::2],axis=1)&zone
            for i in np.flatnonzero(same):seq[i][1]=original[i][1]
        sel=np.flatnonzero(abs(delta)>.00065)
        for i in sel:seq[i][1]=round(float(hf[i]),6)
        after=np.asarray(seq,float)
        assert np.array_equal(p[:,::2],after[:,::2])
        touched[key]=len(sel)
    return touched

def _stage(path,raw):
    # Atomic replace also avoids corrupting J if K happened to be made
    # using hardlinks. Never follow a symlink to an output file.
    if path.is_symlink():raise ValueError('write to real K assets only')
    stage=path.with_name('.'+path.name+'.drape-pending')
    if stage.is_symlink():raise ValueError(stage)
    stage.write_bytes(raw)
    return stage

def redrape(src_project,out_assets,ground,*,audit_file=None):
    """Fit J's three ground ribbons, actually visible ShellTrack, and contract.
    Does not touch residential buildings, school, poles, other roads or scripts.
    Returns diagnostics. The caller owns Godot import and physics testing.
    """
    root=Path(src_project).expanduser().resolve(strict=True)
    a=(root/'assets/village').resolve(strict=True)
    out=Path(out_assets).expanduser().resolve()
    if out==root or root in out.parents:raise ValueError('J is read-only')
    out.mkdir(parents=True,exist_ok=True)
    S=_sampler(root)
    source=S.GLB(a/'ground.glb')
    target=S.GLB(out/'ground.glb') if (out/'ground.glb').exists() else source
    before=S.GLB(a/'FishingTrack.glb')
    original=before.read('ShellTrack')[-33:].copy()
    old,height=_drape_field(source,ground,S)
    gp={};fp={};report=dict(roads={})
    for name in STAMP:report['roads'][name]=_band(name,source,target,gp,old,height)
    report['roads']['ShellTrack']=_band('ShellTrack',before,before,fp,old,height)
    report['retired'],remove=_trim_fishing(before,fp,height)
    assert 'EnamelTrellis' in remove
    path=out/'terrain_contract.json';doc=_read(path if path.exists() else a/path.name)
    report['contract_updated']=_contract(doc,height,_read(a/path.name))
    brush=_read(a/'estuary_brush.json')
    arr=np.asarray(brush,float)
    keep=(arr[:,2]+arr[:,5]<=-254.)
    arr=arr[keep]
    arr[:,1]+=_offshore_raise(arr[:,:3],height)
    report['brush']=dict(before=len(brush),after=len(arr),removed=len(brush)-len(arr))
    blobs={'ground.glb':_pack(target,gp),'FishingTrack.glb':_pack(before,fp,remove),
           'estuary_brush.json':_json(arr.round(6).tolist()),'terrain_contract.json':_json(doc)}
    stages={out/key:_stage(out/key,buf) for key,buf in blobs.items()}
    judge=S.GLB(stages[out/'ground.glb']);track=S.GLB(stages[out/'FishingTrack.glb'])
    for model in (judge,track):
        for k in model.meshes:
            part=model.read(k);ix=model.read(k,'indices')
            assert len(ix)>0 and int(ix.max())<len(part) and np.isfinite(part).all(),k
    for k in target.meshes:
        if k in STAMP:continue
        for attr in [*target.meshes[k]['attributes'],'indices']:
            assert np.array_equal(target.read(k,attr),judge.read(k,attr)),(k,attr)
    for k in track.meshes:
        if k!='ShellTrack':assert (track.read(k)[:,2]+ORIGIN[2]).max()<=-254.
    assert np.array_equal(original,track.read('ShellTrack')[-33:])
    assert np.array_equal(source.read('JettyLane')[-33:],judge.read('JettyLane')[-33:])
    report['shelf_end_vertices_preserved']=33
    for dest,temp in stages.items():temp.replace(dest)
    if audit_file is not None:
        path=Path(audit_file).expanduser().resolve()
        if path==root or root in path.parents:raise ValueError('J is read-only')
        _stage(path,_json(report)).replace(path)
    return report
