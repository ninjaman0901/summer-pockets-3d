#!/usr/bin/env python3
"""Native west headland, an authored geographic addition, not a reference survey.

Run: python -B west_headland_i.py H_PROJECT /path/to/latest/ground.glb /tmp/NEW
Requires numpy, H's tools/ground_sampler.py and west_headland_check.py alongside.
Set --contract, --coast, --wall if these are not in the base GLB's directory.
Nothing in the input tree is written. The only modified mesh is IslandGround-col.
"""
from __future__ import annotations
from pathlib import Path
import argparse, hashlib, json, os, struct, sys
from collections import defaultdict
import numpy as np
sys.dont_write_bytecode=True
GROUND='IslandGround-col'
CURVE='shore_curve_xz_y_near_minus_0p82'
# The seaward boundary is authored as a section of an existing, *single* island.
# The last five points go inland and are never used as a physical boundary.
OUTLINE=np.array([
 (-389.0,136.4),(-388.4,138.6),(-390.7,141.6),(-394.9,143.3),
 (-397.7,147.0),(-403.2,149.7),(-407.4,150.2),(-412.2,155.1),
 (-411.2,159.7),(-414.0,163.5),(-418.6,166.4),(-418.3,170.9),
 (-414.7,173.2),(-414.1,177.4),(-410.9,179.1),(-409.2,184.5),
 (-412.2,189.9),(-410.3,195.8),(-406.6,198.0),(-406.5,204.5),
 (-403.7,211.4),(-398.0,213.6),(-394.9,220.4),(-390.2,224.5),
 (-385.4,223.6),(-381.4,219.4),(-376.6,219.2),(-372.0,215.7),
 (-366.7,216.8),(-361.4,213.5),(-357.1,210.1),(-356.5,204.3),
 (-353.4,201.9),(-354.4,196.9),(-350.0,193.3),(-347.6,187.7),
 (-348.8,183.3),(-351.8,180.3),(-350.4,174.3),(-353.3,170.5),
 (-352.5,164.6),(-355.6,161.0),(-354.9,157.7),(-351.8,155.9),
 (-350.6,149.7),(-347.,127.),(-377.,119.),(-385.,126.),(-389.,136.4)
],float)
def sf(a,b,w):
    t=np.clip((w-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def mix(a,b,t):return a+(b-a)*t
def smin(a,b,k):
    return np.minimum(a,b)-np.maximum(k-np.abs(a-b),0.)**2/(4*k)
def write_json(path,doc):
    path.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
def load_json(path):return json.loads(Path(path).read_bytes())
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def sdf(x,z):
    q=np.full_like(x,1.e6,dtype=float);inside=np.zeros_like(x,bool)
    for (a,b),(u,v) in zip(OUTLINE,OUTLINE[1:]):
        i=u-a;j=v-b
        if j!=0:inside^=((b>z)!=(v>z))&(x<a+(z-b)*(i/j))
        t=np.clip(((x-a)*i+(z-b)*j)/(i*i+j*j),0,1)
        q=np.minimum(q,(x-a-t*i)**2+(z-b-t*j)**2)
    return np.where(inside,1.,-1.)*np.sqrt(q)
def relief(x,z,old):
    """North cultivation shelves, west rock, an offset saddle and an east cove.
    The waterline is independent of height or mesh bounding-box normalisation.
    """
    sin=np.sin;cos=np.cos
    def hill(a,b,u,v,c=0):return np.exp(-(((x-a)+c*(z-b))/u)**2-((z-b)/v)**2)
    # Never move an existing vertex below its old footing, nor make a second
    # floor over it. South of the west cutoff there are no other buildings.
    k=sdf(x,z)
    d=k+(.32*sin(.63*x+.45*z)+.18*sin(.25*x-.89*z)+.12*cos(1.25*x+.80*z))*sf(137,147,z)
    reef=sf(143,166,z)*(1.-sf(-404,-385,x))
    granite=sf(176,191,z)*sf(-374,-351,x)+reef
    noise=(.62*sin(.174*x+.119*z)+.41*cos(.13*x-.174*z)+.27*cos(.31*x+.24*z)
          +.127*sin(.59*x-.422*z)+.071*cos(.64*x+.51*z))
    spine=(3.46+7.94*hill(-387,175.7,19.4,21,.19)+2.93*hill(-392,183,19,20,-.23)
          +3.29*hill(-376,196,17,15,-.15)+1.16*hill(-404,168,11,10,-.33)
          +1.72*hill(-364,175,8,11)-1.13*hill(-396,192,8,9)
          +.72*hill(-390,212,11,13,.14)+.85*hill(-361,202,8,9)
          -1.26*hill(-378,186,6,11,-.62)+.76*noise)
    # Soft shoulders: three curved, narrow, slightly crowned working shelves
    # run across the uphill grain. Never cut steps into a route or seed a wall.
    a=(z+.125*(x+379)-1.45*sin(.163*x+.35)-.36*cos(.29*x+.12))
    t=(3.68+.046*(a-142)+1.56*sf(145.8,151.1,a)+1.97*sf(153.7,159.3,a)
         +2.32*sf(162.2,168.3,a)+1.25*sf(171.,178.,a))
    t+=.27*noise+.66*hill(-387,161,13,20)-.36*hill(-367,164,8,17)
    terr=sf(-401,-389,x)*(1.-sf(-372,-363,x))*sf(135,144,z)*(1.-sf(157,173,a))
    spine=mix(spine,t,.909*terr)
    # A broken ledge beyond the saddle; its flanks and rock skirt fall through
    # the water surface, not down to a raised, level sea-facing fascia.
    shore=(.635+.47*granite+(.12*sin(.24*x+.28*z)+.085*cos(.51*x-.11*z))*(1.-sf(3.,10.,d)))
    skirt=d*shore+.19*noise*sf(.3,4.7,d)+.69*sf(2.,6.,d)
    skirt+=.79*granite*sf(.07,1.85,d)*(1.-sf(2.,5.8,d))
    # North side is a shallow beach on either side of the old wall. It does
    # not turn inland to pass through an existing house, rail or shoreline.
    cap=smin(spine,skirt,2.85)
    cap=np.where(d<0.,np.maximum(-5.42,d*(.478+.061*sin(.19*x-.22*z))),cap)
    # Along the original bank only: turn the receding shore into a gentle
    # saddle. Leave every pre-existing tree seat at its authored elevation.
    start=134.6+7.8*sf(-374,-361,x)+5.4*sf(-365,-357,x)+1.85*sf(-380,-391,x)
    w=sf(start,start+7.3,z)*(1.-sf(-358.4,-350.3,x)) 
    active=(z>=138)&(x<=-352)&(d>-9.12)
    fresh=(~np.isfinite(old))&(z>=138)&(x<=-346)&(d>=-8.75)
    # Deeper than 3 m below water the new grid can terminate; a scarf of
    # original submerged vertices is retained for the atlas and physics.
    adj=np.where(active,np.fmax(old,mix(old,cap,w)),old)
    adj=np.where(fresh,cap,adj)
    # Preserve the exact land/water interface, including the small natural
    # opening south of C452. Use triangle grades, not averaged vertex normals.
    # Gradually let the foot of the marine escarpment get steeper than the
    # orchard and forest. Do not turn any part into a rigid shelf or a deck.
    movable=((fresh|(adj>old))&(adj>.20)&(d>1.25))
    for a,b in [(-370,142),(-364,144),(-360,148)]:movable[(x==a)&(z==b)]=False
    keep=np.where(np.isfinite(old),old,.03)
    seed=np.where(np.isfinite(adj),adj,0.)
    near=(np.roll(seed,1,0)+np.roll(seed,-1,0)+np.roll(seed,1,1)+np.roll(seed,-1,1))*.25
    h=np.where(movable,np.maximum(keep,mix(seed,near,.31)),seed)
    ids=np.arange(x.size).reshape(x.shape)
    cells=np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],axis=-1)
    visible=np.isfinite(adj.ravel()[cells]).all(2)&(adj.ravel()[cells].min(2)>.0)
    q=cells[visible]
    # On this 2 m part of the island, parity is (X/2 + Z/2 + 1) mod 2.
    # Use the real source vertex order if the grid's origin ever changes.
    odd=(((x[:-1,:-1]+z[:-1,:-1])*.5+1).astype(int)%2)[visible].astype(bool)
    face=np.where(odd[:,None,None],q[:,[[0,1,3],[2,3,1]]],q[:,[[1,0,2],[3,0,2]]]).reshape(-1,3)
    face=face[movable.ravel()[face].any(axis=1)]
    di=d.ravel()[face].mean(axis=1)
    grit=granite.ravel()[face].mean(axis=1)
    edge=(1.-sf(1.25,6.4,di))
    grade=(.413+.056*np.sin(.14*x.ravel()[face].mean(1)-.083*z.ravel()[face].mean(1))+.026*noise.ravel()[face].mean(1)
      +(.248+.537*grit)*edge)
    # Cultivation width is measured normal to these bending contours, not Z.
    # The exposed rock at the outer bend is a natural lookout, not a pad.
    try_x=x.ravel()[face].mean(1)
    try_z=z.ravel()[face].mean(1)
    try_a=try_z+.125*(try_x+379)-1.45*np.sin(.163*try_x+.35)-.36*np.cos(.29*try_x+.12)
    farm=sf(-394,-383,try_x)*sf(-364,-373,try_x)
    cuts=np.maximum.reduce([sf(2.9,.83,abs(try_a-t)) for t in (143.4,151.7,160.7)])
    nape=np.exp(-((try_x+386.)/5.9)**2-((try_z-179.)/6.5)**2)
    ledge=np.exp(-((try_x+402.)/5.7)**2-((try_z-167.)/6.4)**2)
    south=np.exp(-((try_x+391.)/6.1)**2-((try_z-212.)/5.2)**2)
    aspen=np.exp(-((try_x+360.)/4.8)**2-((try_z-184.)/6.6)**2)
    grade=mix(grade,.114,np.maximum.reduce([cuts*farm,nape,ledge,south,aspen]))
    den=np.bincount(face.ravel(),minlength=x.size).clip(1)
    for _ in range(114):
        r=h.ravel()[face]
        du=r[:,1]-r[:,0];dv=r[:,2]-r[:,0]
        fac=np.maximum(0.,1.-grade*2./np.maximum(np.hypot(du,dv),1.e-7))
        corr=np.c_[(du+dv)/3,(dv-2.*du)/3,(du-2.*dv)/3]*fac[:,None]
        add=np.bincount(face.ravel(),weights=corr.ravel(),minlength=x.size)/den
        h=np.where(movable,np.maximum(keep,h+1.19*add.reshape(x.shape)),h)
    adj=np.where(movable,h,adj)
    return adj,d,terr,noise
def repack(g,arrays,out):
    # Keep all scene metadata, accessors and non-ground views verbatim,
    # except offsets tracking the resized native terrain. No second node.
    doc=g.doc;assert len(doc['buffers'])==1
    blobs={}
    for acc_id,a in arrays.items():
        acc=doc['accessors'][acc_id];view_id=acc['bufferView']
        assert not acc.get('byteOffset',0) and view_id not in blobs
        assert sum(t.get('bufferView')==view_id for t in doc['accessors'])==1
        assert a.dtype==g.access(acc_id).dtype and a.ndim==2
        blobs[view_id]=np.ascontiguousarray(a).tobytes()
        acc['count']=len(a)
        for k,fn in [('min',np.min),('max',np.max)]:
            if k in acc:acc[k]=fn(a,axis=0).tolist()
    block=bytearray()
    for i,v in enumerate(doc['bufferViews']):
        start=g.bin+v.get('byteOffset',0)
        data=blobs[i] if i in blobs else g.raw[start:start+v['byteLength']]
        block+=b'\0'*(-len(block)%4)
        v.update(byteOffset=len(block),byteLength=len(data))
        block+=data
    block+=b'\0'*(-len(block)%4)
    doc['buffers'][0]['byteLength']=len(block)
    js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(block),len(js),b'JSON')+js+struct.pack('<I4s',len(block),b'BIN\0')+block
    out.write_bytes(data)
def make_ground(src,out,gs):
    g=gs.GLB(src);m=g.meshes[GROUND]
    p=g.read(GROUND).copy(); n=g.read(GROUND,'NORMAL').copy(); c=g.read(GROUND,'COLOR_0').copy()
    f=g.read(GROUND,'indices')
    assert p.shape==c.shape==n.shape and p.dtype==n.dtype==c.dtype==np.float32 and f.dtype==np.uint32
    x,z=np.meshgrid(np.arange(-434.,-336.,2),np.arange(122.,240.,2),indexing='ij')
    ix=np.searchsorted(gs.XS,x);iz=np.searchsorted(gs.ZS,z)
    old=gs.grid(p)[ix,iz]
    assert not np.isfinite(old[(z>186)&(x<-352)]).any(),'Wrong input: another headland or an offshore island already exists here'
    topo,d,terr,noise=relief(x,z,old)
    topo=topo.astype(p.dtype)
    delta=(topo!=old)&np.isfinite(topo)&np.isfinite(old);new=np.isfinite(topo)&~np.isfinite(old)
    xp,zp=np.searchsorted(gs.XS,p[:,0]),np.searchsorted(gs.ZS,p[:,2])
    ids=np.full((len(gs.XS),len(gs.ZS)),-1,dtype=int); ids[xp,zp]=np.arange(len(p))
    ids=ids[ix,iz]; pos0=len(p)
    ids[new]=np.arange(pos0,pos0+new.sum())
    p[ids[delta],1]=topo[delta]
    p=np.vstack([p,np.c_[x[new],topo[new],z[new]].astype(p.dtype)])
    n=np.vstack([n,np.zeros((new.sum(),3),n.dtype)])
    c=np.vstack([c,np.zeros((new.sum(),3),c.dtype)])
    # Four corners, alternating diagonals exactly as in island_grid.py.
    # Cells touching a new vertex are the ONLY additions. The old
    # index array therefore survives as an identical prefix.
    q=np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],axis=-1)
    qadd=(q.min(-1)>=0)&(q.max(-1)>=pos0)
    odd=((ix+iz)[:-1,:-1][qadd]%2).astype(bool)
    u=q[qadd]
    fresh=np.where(odd[:,None,None],u[:,[[0,1,3],[1,2,3]]],u[:,[[0,1,2],[0,2,3]]])
    tri=np.vstack([f,fresh.reshape(-1,3).astype(f.dtype)])
    touched=np.zeros(len(p),bool);touched[ids[delta|new]]=True
    recalc=np.unique(tri[touched[tri].any(1)])
    flags=np.zeros(len(p),bool);flags[recalc]=True
    adj=tri[flags[tri].any(1)]
    v=p[adj].astype(float)
    up=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);assert np.all(up[:,1]>0.)
    normals=np.zeros_like(p,dtype=float)
    for i in range(3):np.add.at(normals,adj[:,i],up)
    assert (normals[recalc,1]>0).all()
    n[recalc]=normals[recalc]/np.linalg.norm(normals[recalc],axis=1)[:,None]
    # Use the grounded soil's existing linear RGB material, not an overlay.
    # Keep sand warm in the northern pocket; the more exposed south and west
    # edges have broken granite above a darker wet line.
    change=delta|new
    Y=topo[change];X=x[change];Z=z[change];D=d[change];w=noise[change];C=ids[change]
    t=terr[change];un=n[C,1]
    sun=(.5+.23*np.sin(.35*X+.17*Z)+.18*np.cos(.21*X-.25*Z)+.127*np.sin(1.73*X+.97*Z))
    varying=.95+.082*np.sin(1.5*X-.77*Z)+.067*np.cos(.4*X+.481*Z)
    def color(a,b,v):return mix(np.asarray(a),np.asarray(b),np.clip(v,0,1)[:,None])
    grass=color([.134,.233,.063],[.275,.371,.11],.17+.73*sun+.14*w)
    fields=color([.19,.292,.079],[.332,.385,.131],.09+.67*sun+.11*w)
    turf=color(grass,fields,t*.77)
    rock=color([.212,.207,.162],[.454,.398,.29],sun+.17*w)
    sand=color([.459,.398,.278],[.728,.618,.408],sun)
    shore=color(rock,sand,sf(175.,143.,Z)*sf(-410.,-399.,X))
    cover=sf(1.35,3.85,Y+.385*w)*sf(.707,.924,un)
    base=color(shore,turf,cover)
    base=color(base,[.102,.145,.131],.61*(1.-sf(-.4,1.05,Y)))
    base=np.clip(base*varying[:,None],.02,.95)
    blend=np.where(new[change],1.,sf(.002,.73,Y-np.nan_to_num(old[change])))
    c[C]=color(c[C],base,blend)
    arrays={m['attributes']['POSITION']:p,m['attributes']['NORMAL']:n,m['attributes']['COLOR_0']:c,m['indices']:tri.reshape(-1,1)}
    repack(g,arrays,out)
    return dict(input_vertices=pos0,input_triangles=len(f),added_vertices=int(new.sum()),
        added_triangles=int(len(tri)-len(f)),raised_vertices=int(delta.sum()),updated_normals=len(recalc))
def zero_trace(pts,tri):
    """True sea-level crossings, shared by reference indices not by rounding."""
    v=pts[tri];s=v[:,:,1]>=0.
    ids=(v[:,:,0].min(1)<-345)&(v[:,:,0].max(1)>-430)&(v[:,:,2].min(1)<235)&(v[:,:,2].max(1)>118)
    cut=tri[ids&s.any(1)&(~s).any(1)]
    links=defaultdict(list);nodes={}
    for row in cut:
        keys=[]
        for i,j in ((0,1),(1,2),(2,0)):
            a,b=sorted(map(int,[row[i],row[j]]));u,w=pts[a].astype(float),pts[b].astype(float)
            if (u[1]>=0.)==(w[1]>=0.):continue
            key=(a,b)
            nodes[key]=(u-u[1]*(w-u)/(w[1]-u[1]))[::2]
            keys.append(key)
        i,j=keys;links[i].append(j);links[j].append(i)
    heads=[key for key,l in links.items() if len(l)==1]
    assert len(heads)==2 and all(len(l)<=2 for l in links.values()),'Shore split or seam'
    a=max(heads,key=lambda t:nodes[t][0]);prev=None;pack=[]
    while a is not None:
        pack.append(nodes[a]);b=[h for h in links[a] if h!=prev]
        prev,a=a,(b[0] if b else None)
    assert len(pack)==len(nodes),'Secondary isolated land around headland'
    return np.array(pack)
def atlas(contract,glb,path):
    old=np.array(contract[CURVE],float)
    trace=zero_trace(glb.read(GROUND),glb.read(GROUND,'indices'))
    # Preserve all other upstream adjustments (including unmodified roads,
    # lots, settlements and globally baked paths). Only the changed shoreline
    # run is replaced; H had a small raised wall toe at the western join.
    def match(point):
        a=np.argmin(np.linalg.norm(old-point,axis=1))
        b=np.argmin(np.linalg.norm(trace-old[a],axis=1))
        assert np.linalg.norm(old[a]-trace[b])<.003,'Cannot match unchanged atlas endpoint'
        return a,b
    a,b=match([-348.,156.88]);c,e=match([-396.,122.55])
    assert c>a and e>b and 0.5<old[a,0]-old[c,0]
    assert not np.any(old[a:c+1,1]>175),'Input atlas already includes expanded land'
    rep=np.round(trace[b+1:e],5).tolist()
    contract[CURVE]=contract[CURVE][:a+1]+rep+contract[CURVE][c:]
    write_json(path,contract)
    return {'start_xz':old[a].tolist(),'end_xz':old[c].tolist(),'replace_items':int(c-a-1),'insert_items':len(rep)}
def resolve(args):
    h=Path(args.project).resolve(strict=True);src=Path(args.ground).resolve(strict=True)
    out=Path(args.output).resolve()
    assert out.is_relative_to('/tmp') and out!=Path('/tmp') and not any(out.is_relative_to(d) for d in [h,src.parent]),'Output must be a separate temporary directory'
    out.mkdir(parents=True,exist_ok=False)
    def source(flag,name):
        return (Path(flag) if flag else (src.parent/name if (src.parent/name).is_file() else h/'assets/village'/name)).resolve(strict=True)
    paths={'ground':src,'contract':source(args.contract,'terrain_contract.json'),'coast':source(args.coast,'coast_walk.json'),'wall':source(args.wall,'Seawall.glb')}
    return h,paths,out
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['project','ground','output']:p.add_argument(n)
    for n in ['contract','coast','wall']:p.add_argument('--'+n)
    args=p.parse_args()
    h,paths,out=resolve(args)
    sys.path.insert(0,str(h/'tools'))
    import ground_sampler as gs
    sha={k:digest(v) for k,v in paths.items()}
    s=make_ground(paths['ground'],out/'ground.glb',gs)
    candidate=gs.GLB(out/'ground.glb')
    s['shore_patch']=atlas(load_json(paths['contract']),candidate,out/'terrain_contract.json')
    print('Native grid',s)
    from west_headland_check import check
    report=check(gs,h,paths,out,s)
    assert sha=={k:digest(v) for k,v in paths.items()}
    report.update(source_sha256=sha,ground_sha256=digest(out/'ground.glb'),terrain_contract_sha256=digest(out/'terrain_contract.json'))
    write_json(out/'west_headland_audit.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
