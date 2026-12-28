"""Material-only K pass, after rig.fit. Run e.g. palettes.apply(J, A, poses, report).
Source colours and face ownership come from J. Output positions, normals, indices,
collision, tree geometry, and all materials outside the 46 house envelopes are retained.
The optional report is the return value of rig.fit; a missing one is reconstructed in RAM.
"""
from pathlib import Path
import importlib.util
import numpy as np
def _rig():
    s=importlib.util.spec_from_file_location('_k_house_rig',Path(__file__).resolve().with_name('rig.py'))
    mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod)
    return mod
rig=_rig()

# Swatches in display sRGB. The actual GLBs have two distinct linear colour formats.
# Blue graphite, old clay and muted celadon. Never a hue cycle or UV replacement.
ROOFS={'indigo':'373f53','ink':'303746','rain':'404b60','graphite':'474d59','slate':'525a6a',
       'mouse':'4c505d','navy':'394457','pewter':'555d67','night':'343c49',
       'celadon':'47595a','reed':'515c59','clay':'704f49','brick':'654640'}
PLASTER=('dbd2b7','d6cfbc','c9c8bd','e1d7bf','d8d5c7','c9c2b2','d3c5aa','c9c9bc','c8beb0','d8cbaa')
TIMBER=('82614b','684e45','7a604e','6c594d','85614c','705245','875b49','6f524d','795844','655248')
def rgb(v):return np.array(list(bytes.fromhex(v)),float)
def luma(v):return np.asarray(v)@np.array([.262,.658,.080])
def label(v):return ''.join('%02x'%a for a in np.rint(v).clip(0,255).astype('u1'))
def decode(c):
    v=c[:,:3].astype(float)
    if c.dtype==np.uint8:v/=255.
    return np.where(v<.0031308,v*12.92,1.055*v.clip(0.)**(1/2.4)-.055)*255.
def encode(v,c):
    x=(v/255.).clip(0,1)
    z=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
    if c.dtype==np.uint8:z=np.rint(z*255.)
    c[:,:3]=z.astype(c.dtype)

def assign(poses,fac):
    """Choose neighbourhoods in actual placement space, not old source rows.
    Separate rare pigments; use neighbouring depths of grey between accents.
    """
    ids=sorted(fac);N=len(ids)
    q=np.array([poses[k][:3] for k in ids],float)[:,::2]
    d=np.linalg.norm(q[:,None]-q[None,:],axis=2)
    rng=np.random.default_rng(21019)
    kind={};clay=[];olive=[]
    for group,first,num in [(clay,'Lo00',4),(olive,'Lo04',5)]:
        for j in range(num):
            if j==0 and first in ids and ids.index(first) not in kind:
                ii=ids.index(first)
            else:
                available=[i for i in range(N) if i not in kind]
                def score(i):
                    same=min([d[i,a] for a in group]+[75.])
                    any0=min([d[i,a] for a in kind]+[35.])
                    near_ocean=np.sum(d[i]<19.)*.46
                    return same*.63+any0*.42+near_ocean+rng.uniform(0.,2.6)
                ii=max(available,key=score)
            group.append(ii)
            kind[ii]=(('clay','brick') if group is clay else ('celadon','reed'))[j%2]
    if 1 not in kind:kind[1]='indigo'
    options=tuple(ROOFS)[:9];lum={k:luma(rgb(v)) for k,v in ROOFS.items()}
    while len(kind)<N:
        i=max([i for i in range(N) if i not in kind],key=lambda i:sum(1./(d[i,j]+2.)**2 for j in kind))
        def penalty(k):
            x=sum(val==k for val in kind.values())*.18+rng.uniform(0,.39)
            for j,v in kind.items():
                if d[i,j]>=22.:continue
                weight=max(0.,(22.-d[i,j])/13.)**2
                x+=weight*(6.*(k==v)+1.55*max(0.,1.-abs(lum[k]-lum[v])/16.)**2)
            return x
        kind[i]=min(options,key=penalty)
    # A mix of painted first floors, naturally darker boarding, and plaster gables.
    lime={i for i,id in enumerate(ids) if fac[id]['style']==0}|{0,2,4,8}
    while len(lime)<18:
        choices=[i for i in range(N) if i not in lime and i not in (1,5,7)]
        def bonus(i):
            near=min(d[i,j] for j in lime)
            return min(near,15.)+rng.uniform(-2,2)+1.8*(fac[ids[i]]['storeys']==1)
        lime.add(max(choices,key=bonus))
    out={}
    for i,id in enumerate(ids):
        def pick(field,swatches):
            seen=[out[ids[j]][field] for j in range(i) if d[i,j]<17.5]
            values=[s for s in swatches if s not in seen] or list(swatches)
            return str(rng.choice(values))
        wall=pick('lime',PLASTER);wood=pick('cedar',TIMBER)
        if id=='Lo00':wall='e0d5b5'
        out[id]={'family':kind[i],'tile':ROOFS[kind[i]],'lime':wall,'cedar':wood,
                 'lower':'plaster' if i in lime else 'wood',
                 'age':float(np.round(rng.uniform(.977,1.024),5))}
    return out

def roof(src,Q,n,tri,pal):
    # Use the actual inclined fields, not the far more numerous vertices on tile rolls,
    # to normalise J's unequal base pigments across the two original batches.
    a,b,c=Q[tri].transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    cos=n[tri[:,0],1]
    field=(cos>.80)&(cos<.99)&(area>.12)
    assert field.sum()>30
    mids=tri[field,0]
    y=luma(src);ref=float(np.median(y[mids]))
    target=rgb(pal['tile'])*pal['age']
    # Retain the original lap/rake/rolled-ridge contrast instead of flattening the tile.
    gain=np.clip((y/ref)**.93,.64,1.42)
    roof=target[None,:]*gain[:,None]
    # The dark soffit faces are separately modelled under the sloping ribbons.
    # Darken the occluded underside; do not darken the outward glass with it.
    roof*=np.where(n[:,1]<-.62,.754,np.where(n[:,1]<.14,.926,1.))[:,None]
    roof+=.065*(src-y[:,None])
    pal.update(before=label(np.median(src[mids],0)),surface=label(np.median(roof[mids],0)),
               roof_fields=int(field.sum()),old_tile_y=round(ref,3),new_tile_y=round(float(np.median(luma(roof[mids]))),3))
    return roof

def walls(src,Q,n,tri,pal,h):
    a=h['width']*.5;b=h['depth']*.5;levels=h['storeys']
    y=Q[:,1];x=abs(Q[:,0]);z=abs(Q[:,2])
    timber=rgb(pal['cedar']);lime=rgb(pal['lime'])
    body=lime if pal['lower']=='plaster' else timber
    out=src.copy()
    first=np.zeros(len(Q),bool);first[:24]=True
    assert np.max(abs(src[first]-rgb(h['GLB_wall_srgb'][0])))<2.1,h['id']
    # Whitewash only the slats of the main broad boards, not doors/windows/rails.
    slat=np.minimum(abs(y-.355),abs(y-2.885))<.00009
    assert slat.sum()==48*(int(a*6)+int(b*6)-2),(h['id'],slat.sum())
    wood_y=luma(src[slat]);base=float(np.median(wood_y))
    # Keep warm posts visible against lime; timber houses retain their joint cadence.
    iswood=(src[:,0]>src[:,1]+8)&(src[:,1]>src[:,2]+1)&(luma(src)<148)
    iswood[-24:]=False   # utility cabinet
    out[iswood]=.64*src[iswood]+.36*timber[None,:]*np.clip(luma(src[iswood])[:,None]/(base+.1),.52,1.24)
    out[first]=body
    if pal['lower']=='wood':
        out[slat]=body*(.88*np.clip((wood_y/base)**.915,.79,1.12))[:,None]
    else:
        out[slat]=body*(.942*np.clip((wood_y/base)**.28,.94,1.06))[:,None]
    # Upper wall cuboid precedes the gable triangles in all two-floor source homes.
    if levels==2:
        match=(abs(x-a+.22)<.0001)&(abs(z-b+.23)<.0001)&(np.minimum(abs(y-3.),abs(y-5.44))<.0001)
        over=np.flatnonzero(match)[:24]
        assert len(over)==24 and np.all(np.diff(over)==1),h['id']
        out[over]=lime
        # Three low drip courses at the shoulder. The outer line follows the roof tile,
        # not the brighter neighbouring plaster or a generic white metal.
        flash=(abs(y-3.008)<.0131)&(abs(x-a-.395)<.0001)&(abs(z-b-.395)<.0001)
        if flash.any():out[flash]=rgb(pal['tile'])*1.08
    # Freestanding triangular panels over the side walls: only 2 isolated triangles,
    # with exactly those corners and a matching ridge vertex, never an entire wall.
    H=5.44 if levels==2 else 3.
    if h['hip']==0:
        ax=a-(.22 if levels==2 else 0)
        mask=(abs(x-ax)<.0001)[tri].all(1)&(y[tri].min(1)>H-.0001)&(y[tri].max(1)>H+.55)
        ii=np.unique(tri[mask]);assert len(ii)==6,(h['id'],len(ii))
        out[ii]=lime*.976
    # Subtle built-in depth at the eaves and basement, not a world-space light.
    # Each metre-scale board keeps a broad bright middle and slightly cool upper end.
    near=np.minimum(abs(y-3.),abs(y-H))
    fascia=np.clip(1-near/.49,0,1)
    rim=1.-.098*fascia-.052*(n[:,1]<-.66)-.015*np.clip(1.-(y-.24)/.24,0,1)
    out*=rim[:,None];out[-24:]=src[-24:]
    return out

def glass(src,Q,n,tri,pal,h):
    # Same pane sequence as J. A shallow top-to-bottom reflected-sky gradient,
    # plus varied original glass values and a mild shadow below the small hoods.
    out=src.copy()
    vv=Q[:,1].reshape(-1,24)
    u=(vv-vv.min(1,keepdims=True))/np.maximum(.01,np.ptp(vv,axis=1,keepdims=True))
    u=u.ravel()[:,None]
    out=.91*src+.09*np.array([70.,90.,101.])
    out*=(.858+.157*u)
    out+=u*np.array([1.9,3.2,6.])
    out*=np.where(n[:,1]<-.5,.93,1.)[:,None]
    assert len(vv)==sum(len(face['openings']) for face in h['faces'])
    return out

def trim(k,src,Q,n,tri,pal):
    y=Q[:,1]
    if k=='Lattice':
        out=src.copy()
        wood=(src[:,0]>src[:,1]+5)&(src[:,0]>src[:,2]+10)
        out[wood]=src[wood]*.725+rgb(pal['cedar'])*.275*np.clip(luma(src[wood])[:,None]/99.,.56,1.21)
        out*=np.where((y>2.34)&(y<2.82),.877,.963)[:,None]
        out*=np.where(n[:,1]<-.58,.81,1.)[:,None]
    elif k=='TinEaves':
        out=.635*src+.365*rgb(pal['tile'])
        out*=np.where(n[:,1]<-.15,.741,np.where(n[:,1]>.4,1.,.908))[:,None]
    else:
        out=src.copy()
        shade=(y>2.32)
        out[shade]=.84*src[shade]+.16*rgb(pal['tile'])
        out*=np.where(n[:,1]<-.57,.859,1.)[:,None]
    return out

def apply(src_project,out_assets,poses,report=None):
    """Repaint rigid groups only. Safe to repeat or run after tree relocation.
    Returns {id: {family, tile, lime, cedar, lower, before, surface, ...}}.
    """
    project=Path(src_project).resolve(strict=True);src=project/'assets/village';out=Path(out_assets).resolve(strict=True)
    assert out!=src and project not in out.parents
    fac=rig.read(project/'tools/hillside/facades.json');poses=rig.pose_map(poses,fac)
    GLB=rig.load_local(project,'ground_sampler').GLB
    tones=assign(poses,fac);prepared=[]
    for fn,prefix,keys in [('LowerPoolLane','Lo',('HamWood','HamGlass','HamRoof')),
                           ('SchoolApproach','Sc',('HamHomes','HamGlass','HamRidges')),
                           ('HillsideJoinery','',('Lattice','MetalDrips','TinEaves'))]:
        old=GLB(src/(fn+'.glb'));dest=out/(fn+'.glb');cur=GLB(dest);lo=prefix=='Lo'
        homes=[h for k,h in fac.items() if k.startswith(prefix)]
        for k in keys:
            index=old.read(k,'indices');assert np.array_equal(cur.read(k,'indices'),index),(fn,k)
            color=cur.read(k,'COLOR_0');before=old.read(k,'COLOR_0')
            assert color.shape==before.shape and color.dtype==before.dtype,(fn,k)
            p=old.read(k).astype(float);n=old.read(k,'NORMAL').astype(float)
            if lo:p=rig.world(p);n*=rig.FLIP
            # Prove that K has the intended house transforms, not another model or pose.
            spans=rig.rigid(old,k,homes,poses,lo)
            assert np.max(np.abs(cur.read(k)-old.read(k)))<.0001,(fn,k,'output pose does not match rig')
            assert np.max(np.abs(cur.read(k,'NORMAL')-old.read(k,'NORMAL')))<.00005,(fn,k,'normals differ')
            for h in homes:
                id=h['id'];s,e=spans[id]
                if report is not None:assert list(report[id]['spans'][k])==[s,e],(id,k)
                Q=p[s:e]-h['anchorXYZ'];Q[:,::2]=Q[:,::2]@rig.basis(h['yaw_world_deg']).T
                ix=index[(index[:,0]>=s)&(index[:,0]<e)].astype(int)-s
                nn=n[s:e];src_color=decode(before[s:e]);pal=tones[id]
                if k in ('HamRoof','HamRidges'):v=roof(src_color,Q,nn,ix,pal)
                elif k in ('HamWood','HamHomes'):v=walls(src_color,Q,nn,ix,pal,h)
                elif k=='HamGlass':v=glass(src_color,Q,nn,ix,pal,h)
                else:v=trim(k,src_color,Q,nn,ix,pal)
                assert np.isfinite(v).all() and np.min(v)>3. and np.max(v)<255.,(id,k,v.min(),v.max())
                encode(v,color[s:e])
        prepared.append((cur,dest))
    # Commit only after all three sets have passed validation.
    for cur,dest in prepared:
        rig.pack(cur,dest,{})
    return tones
