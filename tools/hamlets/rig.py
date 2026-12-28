"""K / school village. Source: unchanged J prototype; output: a different assets/village directory.
The house shells, shutters, glass, eaves, rain pipes and service meters stay the same size.
All old house-foundation, porch, lane surface and collider groups are fully replaced, not hidden.
fit(J, K/'assets/village', {lot:(world_x, pad_y, world_z, yaw_deg)}, ground)
ground is callable with (N,2) world X,Z, returns (N,). Use -B and rerun from J not from K.
Call before independent tree fitting. Unmount the previous BankRail + HillsideStone in K.
"""
from pathlib import Path
import copy, json, struct, importlib.util, tempfile, os
from math import cos,sin,radians,ceil
import numpy as np

A0=np.array([-297.,26.4,-146.])
FLIP=np.array([-1.,1.,-1.])
def world(a):return np.asarray(a)*FLIP+A0
def inverse(a):return (np.asarray(a)-A0)*FLIP
def put(a):return np.round(np.asarray(a,float),6).tolist()
def read(file):return json.loads(Path(file).read_text())
def write_output(p,data):
    # Replacing a directory entry avoids truncating an inherited symlink or hard link.
    p=Path(p)
    with tempfile.NamedTemporaryFile(dir=p.parent,prefix='.'+p.name+'.',delete=False) as f:
        f.write(data);f.flush();os.fchmod(f.fileno(),0o644)
    os.replace(f.name,p)
def dump(file,a):
    write_output(file,(json.dumps(a,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode())
def load_local(src,mod):
    spec=importlib.util.spec_from_file_location('_k_assembly_'+mod,src/'tools'/(mod+'.py'))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m
def basis(deg):
    a=radians(deg); c,s=cos(a),sin(a)
    return np.array([[c,s],[-s,c]])
def pose_map(poses,facades):
    if not hasattr(poses,'keys'):
        array=np.asarray(poses,float)
        assert array.shape==(46,4),'poses must be an ID dict or 46x4 in facades order'
        poses=dict(zip(facades,array))
    assert len(facades)==46 and set(poses)==set(facades),('pose keys',set(poses)^set(facades))
    fixed={id:np.asarray(poses[id],dtype=float) for id in facades}
    assert all(q.shape==(4,) and np.isfinite(q).all() for q in fixed.values())
    return fixed
def door_data(h):
    openings=[o for f in h['faces'] for o in f['openings'] if o['type']=='D']
    assert len(openings)==1,h['id']
    return openings[0]
def door_xz(h,pose,beyond=0.):
    x,y,z,deg=pose
    return np.array([x,z])+np.array([door_data(h)['s'],h['depth']*.5+beyond])@basis(deg)

def rigid(g,k,homes,poses,lo):
    """In J each of these submeshes has exactly ONE contiguous span per lot.
    Check this property, verify all 3 indices, meter ends and pane offsets, then
    rotate ALL vertices and their unit normals in that proven interval together.
    """
    p=g.read(k);n=g.read(k,'NORMAL'); f=g.read(k,'indices')
    src=world(p) if lo else p.astype(float)
    owners=np.full(len(p),-1);best=np.full(len(p),np.inf)
    for j,h in enumerate(homes):
        x,y,z=h['anchorXYZ']; old=basis(h['yaw_world_deg'])
        u,v=old@(src[:,::2]-[x,z]).T
        d=np.maximum(abs(u)-h['width']*.5,abs(v)-h['depth']*.5)
        get=d<best;owners[get]=j;best[get]=d[get]
    assert best.max()<.786 and np.array_equal(np.unique(owners),np.arange(len(homes))),(k,best.max())
    assert (np.diff(owners)>=0).all() and (owners[f].min(1)==owners[f].max(1)).all(),k
    bounds=np.searchsorted(owners,np.arange(len(homes)+1))
    audit={}
    for j,h in enumerate(homes):
        id=h['id'];a,b=map(int,bounds[j:j+2]);sl=slice(a,b); count=b-a
        if k in ('HamWood','HamHomes'):
            assert h['meter_vertex_ids']==[b-24,b-1],(id,k)
        if k=='HamGlass':
            openings=[o for face in h['faces'] for o in face['openings']]
            assert [o['vertexStart'] for o in openings]==list(range(a,b,24)),(id,k)
            for o in openings:
                t=o['vertexStart']
                assert np.linalg.norm(src[t:t+24].mean(0)-o['xyz'])<.00012,(id,o)
        x,y,z,deg=poses[id]; r=basis(deg-h['yaw_world_deg'])
        moved=src[sl]-h['anchorXYZ']; moved[:,::2]=moved[:,::2]@r
        moved+=[x,y,z]
        p[sl]=inverse(moved) if lo else moved
        n[sl,::2]=n[sl,::2].astype(float)@r
        audit[id]=[a,b]
        if k=='HamGlass':
            # Door glass face is 101 mm proud of the timber frame, one per house.
            t=door_data(h)['vertexStart']; q=p[t:t+24].astype(float)
            center=(world(q) if lo else q).mean(0)
            expected=door_xz(h,poses[id],.101)
            assert np.linalg.norm(center[::2]-expected)<.0001 and abs(center[1]-y-1.275)<.0001,id
    return audit

def compact_old_support(g,source,facades):
    """Index spans verified individually against all old first and last toe contacts.
    Only retire the old 33 unturned Lo/Sc stoops. The other houses, cave and field
    supports, path overlay and bark colliders keep their existing coordinates.
    """
    k='SupportSolids-colonly'; p=g.read(k).astype(float); f=g.read(k,'indices')
    erase=np.zeros(len(p),bool); start={'Lo':3910,'Sc':3078}; count=0
    for row in read(source/'threshold_spines.json'):
        id=row['id']
        if id not in facades:continue
        a=start[id[:2]];axis=np.asarray(row['axis'])
        b=a+(len(axis)-1)*8; vv=p[a:b];start[id[:2]]=b
        # first point in legacy JSON was shifted 28.7 cm out along the doorstep.
        assert np.linalg.norm(vv[:,None,:]-axis[None,1:,:],axis=2).min(0).max()<.00007,id
        assert not erase[a:b].any()
        erase[a:b]=True; count+=1
    assert count==33 and start=={'Lo':4254,'Sc':3630}
    assert erase.sum()==896 and np.all(erase[f].any(1)==erase[f].all(1))
    clean=f[~erase[f].any(1)]
    assert len(clean)==len(f)-448
    ids=np.unique(clean); assert len(ids)==len(p)-896
    return {k:({att:g.access(j)[ids] for att,j in g.meshes[k]['attributes'].items()},
               np.searchsorted(ids,clean).astype(f.dtype))}

def pack(g,dest,replace,drop=()):
    """One primitive per object in these J source GLBs. Strip retired nodes and
    their arrays. Repack unchanged arrays verbatim; regenerate accessor bounds.
    """
    doc=copy.deepcopy(g.doc)
    assert len(doc['scenes'])==1 and len(doc['buffers'])==1 and not doc.get('skins')
    assert set(drop)<=set(g.meshes) and set(replace)<=set(g.meshes)
    nodes=doc['nodes'];meshes=doc['meshes'];materials=doc['materials']
    for key in ('nodes','meshes','materials','bufferViews','accessors'):doc[key]=[]
    raw=bytearray()
    def add(ref,v):
        ac=copy.deepcopy(g.doc['accessors'][ref]); view=copy.deepcopy(g.doc['bufferViews'][ac['bufferView']])
        assert not ac.get('byteOffset',0) and not view.get('byteStride',0)
        a=g.access(ref); v=np.asarray(v)
        if a.dtype.kind=='u' and v.dtype.kind!='u':assert v.max()<=np.iinfo(a.dtype).max and v.min()>=0
        v=np.ascontiguousarray(v,dtype=a.dtype).reshape(-1,a.shape[1])
        assert len(v)>0 and np.isfinite(v).all()
        raw.extend(b'\0'*(-len(raw)%4));view.update(byteOffset=len(raw),byteLength=v.nbytes)
        ac.update(bufferView=len(doc['bufferViews']),count=len(v))
        if 'min' in ac:ac['min']=v.min(axis=0).tolist()
        if 'max' in ac:ac['max']=v.max(axis=0).tolist()
        raw.extend(v.tobytes());doc['bufferViews'].append(view);doc['accessors'].append(ac)
        return len(doc['accessors'])-1
    for node in nodes:
        k=node['name']
        if k in drop:continue
        mesh=meshes[node['mesh']];assert len(mesh['primitives'])==1 and 'children' not in node
        prim=mesh['primitives'][0]
        if k in replace:attrs,ii=replace[k]
        else:attrs,ii={att:g.access(j) for att,j in prim['attributes'].items()},g.read(k,'indices')
        assert len(set(map(len,attrs.values())))==1 and ii.min()>=0 and ii.max()<len(attrs['POSITION']),(k,ii.min(),ii.max())
        for att,ref in prim['attributes'].items():prim['attributes'][att]=add(ref,attrs[att])
        prim['indices']=add(prim['indices'],ii)
        doc['materials'].append(materials[prim['material']]);prim['material']=len(doc['materials'])-1
        node['mesh']=len(doc['meshes']);doc['meshes'].append(mesh);doc['nodes'].append(node)
    doc['scenes'][0]['nodes']=list(range(len(doc['nodes'])))
    raw.extend(b'\0'*(-len(raw)%4));doc['buffers'][0]['byteLength']=len(raw)
    head=json.dumps(doc,allow_nan=False,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
    write_output(dest,struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(raw),len(head),b'JSON')+head+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
    again=type(g)(dest)
    assert set(again.meshes)==set(g.meshes)-set(drop)
    for k in again.meshes:
        ix=again.read(k,'indices');vv=again.read(k)
        assert ix.max()<len(vv) and np.isfinite(vv).all()
        if k not in replace:
            for att in list(g.meshes[k]['attributes'])+['indices']:assert np.array_equal(again.read(k,att),g.read(k,att)),k

def builder_data(g,art,lo):
    out={}
    for k,(v,n,c,i) in art.groups.items():
        v=np.asarray(v,float);n=np.asarray(n,float);c=np.asarray(c,float)
        if lo:v=inverse(v);n*=FLIP
        ix=np.asarray(i).reshape(-1,3)
        if g.read(k,'COLOR_0').shape[-1]==4:c=np.c_[c,np.ones(len(c))]
        if g.read(k,'COLOR_0').dtype==np.uint8:c=np.rint(np.clip(c*255.,0.,255.)).astype(np.uint8)
        out[k]=({'POSITION':v,'NORMAL':n,'COLOR_0':c},ix)
    assert set(out)=={'HamStones','HillsideLimits-colonly'}
    return out

def height(fn,p):
    p=np.asarray(p,float);v=np.asarray(fn(p.reshape(-1,2)),float)
    v=np.broadcast_to(v.reshape(-1), (p.size//2,))
    assert np.isfinite(v).all(),('No ground',p.reshape(-1,2)[~np.isfinite(v)][:3])
    return v.reshape(p.shape[:-1])

def shape_entry(h,pose,ground):
    """A short hand-laid ramp from each actual door. A horizontal landing clears
    the cap, and seven cross-stations meet the measured ground at the toe.
    Short lengths are preferred; never silently manufacture a long staircase.
    """
    x,y,z,deg=pose; U,B=basis(deg)
    o=door_xz(h,pose); sill=y+.2015; top=.616
    width=min(.756,max(.634,.42*door_data(h)['span']))
    us=np.linspace(-width,width,7); lens=np.array([1.22,1.30,1.38,1.46,1.54,1.62,1.72,1.84,1.96,2.10,2.24])
    q=o+lens[:,None,None]*B+us[None,:,None]*U
    hs=height(ground,q)+.002
    slopes=(sill-hs)/(lens[:,None]-top)
    cross=np.diff(hs,axis=1)/np.diff(us)
    grade=np.hypot(np.maximum(abs(slopes[:,1:]),abs(slopes[:,:-1])),cross)
    inner=grade[:,1:-1].max(1);outer=grade.max(1)
    # Favor a comfortable pitch and a narrow toe before taking extra street room.
    score=lens+np.maximum(inner-.555,0)*5.7+np.maximum(outer-.68,0)*3.9+np.maximum(outer-.82,0)*5.4
    i=int(np.argmin(score))
    length=lens[i];toe=hs[i]
    n=max(2,int(ceil((length-top)/.38)))
    stations=np.r_[.105,top,np.linspace(top,length,n+1)[1:]]
    if length>1.9:stations=np.r_[.105,top,np.linspace(top,length,5)[1:]]
    factor=np.maximum(0.,(stations-top)/(length-top))
    pos=o+stations[:,None,None]*B+us[None,:,None]*U
    pavement=sill+factor[:,None]*(toe[None,:]-sill)
    vertices=np.stack([pos[...,0],pavement,pos[...,1]],-1)
    axis=vertices[:,3,:].copy(); axis[0,[0,2]]=o+.402*B
    soil=height(ground,pos)
    report=dict(axis=put(axis),up=put(axis[0]),foot=put(axis[-1]),front=put(B),along=put(U),
                wall=put([o[0],y+.24,o[1]]),length=put(length),width=put(2*width),
                max_grade=put(outer[i]),center_grade=put(abs(slopes[i,3])),inner_grade=put(inner[i]),
                rise=put(sill-toe[3]),toe=put(np.abs(soil[-1]-pavement[-1]).max()),
                crosses=put(np.max(soil-pavement)),panels=len(stations)-2)
    return vertices,soil,report

def build_pad(art,h,pose,ground):
    """Use a keyed foundation, visible cap, threshold, and shell collider.
    All new masonry uses the house's original width, depth and storey count.
    """
    S,C='HamStones','HillsideLimits-colonly'
    x,y,z,deg=pose; rot=radians(deg); U,B=basis(deg); origin=np.array([x,z])
    w,d=h['width'],h['depth']; a,b=w*.5,d*.5; A,D=a+.46,b+.44
    rid=int(h['id'][2:])+(0 if h['id'].startswith('Lo') else 14)
    style=h['style'];rng=np.random.default_rng(733+rid)
    def p(u,H,v):
        ox,oz=origin+u*U+v*B
        return (float(ox),float(y+H),float(oz))
    def box(c,u,b,lo,hi,W,L,coll=False):
        assert hi>lo and W>0 and L>0
        art.box(S if c else None,c,p(u,(lo+hi)*.5,b),(W,hi-lo,L),rot,coll)
    # True full perimeter, incl. between corners: min. 21 cm buried in actual terrain.
    n=181; t=np.linspace(-1,1,n); r=np.ones(n)
    q=np.concatenate([np.stack([t*A,r*D],1),np.stack([r*A,-t*D],1),
                      np.stack([-t*A,-r*D],1),np.stack([-r*A,t*D],1)])
    rim=height(ground,q@basis(deg)+origin).reshape(4,n)
    low=float(min(-.38,rim.min()-y-.215))
    core=['706e67','777168','75756e','77736e','7c7770','797267','74726b'][style]
    cap=['989488','89857b','939087','988e82','969083','9e978d','8d8980'][style]
    box(core,0,0,low,0,2*A,2*D,True)
    box(cap,0,0,-.137,.007,w+1.02,d+1.01)
    box('918a80',0,0,.001,.246,w+.13,d+.13,True)
    # Match the surviving envelope, not the larger roof projection.
    box(None,0,0,.24,3.,w,d,True)
    if h['storeys']==2:box(None,0,0,3.,5.44,w-.44,d-.46,True)
    for sign in (-1.,1.):
        box('8f887d',sign*(a+.29),b+.266,-.009,.535,.199,.219,True)
        box('a8a297',sign*(a+.29),b+.266,.534,.561,.213,.231)
    # Restrained staggered stone courses only on the exposed plinth, no free-floating fences.
    for side,width in enumerate((A,D,A,D)):
        limit=float(y-rim[side].min())
        if limit<.275:continue
        def pt(u,H):
            return (p(u,H,D+.006),p(A+.006,H,-u),p(-u,H,-D-.006),p(-A-.006,H,u))[side]
        for i in range(min(48,int(ceil((limit-.12)/.327)))):
            hi=-.144-i*.327; bottom=hi-.309
            pitch=.72+.087*((style+side)%3)
            grid=np.r_[-width,np.arange(-width+pitch*(1 if i%2==0 else .55),width-.192,pitch),width]
            for l,r1 in zip(grid[:-1],grid[1:]):
                ii=max(0,int((l/width+1)*(n-1)*.5))
                jj=min(n,int((r1/width+1)*(n-1)*.5)+2)
                if rim[side,ii:jj].min()>y+hi+.01:continue
                l+=.011;r1-=.011
                slab=[pt(l,bottom),pt(r1,bottom),pt(r1,hi),pt(l,hi)]
                art.face(S,art.shade(core,float(rng.uniform(1.036,1.239))),slab)
    v,soil,report=shape_entry(h,pose,ground)
    # All top panels and sides share exactly the same vertices in render & collision.
    # Smooth contact at the toe; no legacy riser hidden in the slope.
    under=min(float(soil.min()),float(v[...,1].min()))-.19
    def both(c,arr):
        pts=[tuple(q) for q in arr];art.face(S,c,pts);art.face(C,'838383',pts)
    def sink(q):
        return (q[0],under,q[2])
    shade=['aba69a','a49f93','a39e91','a9a296','aca99d','a6a096','a59d92'][style]
    for i in range(1,len(v)):
        for j in range(6):
            tint=(.84 if j in (0,5) else 1.)*(1.026 if i==1 else .986+.028*((i+rid)%2))
            top=[v[i-1,j],v[i,j],v[i,j+1],v[i-1,j+1]]
            both(art.shade(shade,tint),top)
        for j in (0,-1):
            front,back=v[i,j],v[i-1,j]
            edge=[back,front,sink(front),sink(back)]
            if j==0:edge=edge[::-1]
            both('858177',edge)
    # Toe extends only 2 mm above terrain and is sealed below it.
    for j in range(6):
        left,right=v[-1,j],v[-1,j+1]
        both('888375',[right,left,sink(left),sink(right)])
    report.update(anchor=put([x,y,z]),yaw=put(deg),embed=put(rim.min()-y-low),
                  exposed=put(y-rim.min()),intrude=put(rim.max()-y),base=put([A,D]),
                  roof=put([a+.69,b+.79]),edge_heights=put([y-rim.min(1),y-rim.max(1)]))
    return report

def update_records(src,out,facades,poses,report):
    """Preserve unrelated plots, and let the integrator supply onward route geometry."""
    ll=read(src/'lower_lane.json'); sg=read(src/'school_grade.json')
    settled=read(src/'settled.json'); threshold=read(src/'threshold_spines.json')
    old={r['id']:r for r in settled}
    sp={r['id']:r for r in threshold}
    for id,h in facades.items():
        x,y,z,deg=poses[id];j=int(id[2:]);lo=id.startswith('Lo')
        row=(ll['plot_details'] if lo else sg['homes'])[j]
        r=report[id];axis=np.array(r['axis']);xyz=inverse([x,y,z]) if lo else np.array([x,y,z])
        local_deg=(deg+180 if lo else deg)%360.
        hw,hd=abs(basis(deg)).T@np.array([h['width']*.5+.62,h['depth']*.5+.62])
        dy=y-h['anchorXYZ'][1]
        row.update(pad=put([xyz[0],xyz[2],hw,hd,xyz[1]]),yaw=put(local_deg),ridge=put(row['ridge']+dy))
        if lo:
            ll['homes'][j]=put(inverse(axis[-1]))
            ll['paths'][4+j]=put(inverse(axis[::-1]))
        # 'replaced' historically denotes a long/turned approach with its dedicated walk.
        # Keep the same split (13 stored in settled.walk; 33 in threshold_spines).
        s=old[id];long=s['replaced']
        s.clear();s.update(id=id,anchor=r['anchor'],before=0.,old_treads=0,embed=r['embed'],replaced=long,
                            runs=[],walk=r['axis'] if long else [],min_toe=-r['toe'],toe=r['toe'],
                            ramp_m=r['length'],exit=r['foot'])
        if not long:sp[id].update(up=r['up'],foot=r['foot'],axis=r['axis'])
    for k,data in [('school_grade',sg),('lower_lane',ll),('settled',settled),('threshold_spines',threshold)]:
        dump(out/(k+'.json'),data)

def fit(src_project, out_assets, poses, ground):
    """Build four fitted GLBs + four metadata files. The caller owns the route links,
    old BankRail/HillsideStone unmount, terrain, tree fit, and launch/testing.
    """
    src_project=Path(src_project).resolve(strict=True)
    src=src_project/'assets/village';out=Path(out_assets).resolve()
    assert out!=src and src_project not in out.parents, 'use a different project/materialization target'
    out.mkdir(parents=True,exist_ok=True)
    GLB=load_local(src_project,'ground_sampler').GLB;art=load_local(src_project,'build_lane_upper')
    facades=read(src_project/'tools/hillside/facades.json')
    poses=pose_map(poses,facades)
    report={}
    for f,prefix,keys in [('LowerPoolLane','Lo',('HamWood','HamGlass','HamRoof')),
                          ('SchoolApproach','Sc',('HamHomes','HamGlass','HamRidges')),
                          ('HillsideJoinery','',('Lattice','MetalDrips','TinEaves'))]:
        g=GLB(src/(f+'.glb'));lo=prefix=='Lo'
        homes=[h for id,h in facades.items() if id.startswith(prefix)]
        parts={k:rigid(g,k,homes,poses,lo) for k in keys}
        drop=();rep={}
        if prefix:
            art.groups.clear()
            if lo:drop=('LaneGardenStone','LaneSteel','LaneStones','LaneWood')
            for h in homes:
                id=h['id'];report[id]=build_pad(art,h,poses[id],ground)
                report[id]['spans']={}
            rep=builder_data(g,art,lo)
        for k,d in parts.items():
            for id,val in d.items():report[id]['spans'][k]=val
        pack(g,out/(f+'.glb'),rep,drop)
    g=GLB(src/'SettlementSupport.glb')
    pack(g,out/'SettlementSupport.glb',compact_old_support(g,src,facades))
    update_records(src,out,facades,poses,report)
    return report
