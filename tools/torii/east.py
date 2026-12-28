"""Seat the existing eastern SchoolShortcut on the LaneConcrete branch.
Run from the preview root with the project's PYTHONPATH and native field module:
    python -B tools/torii/east.py ../...K/assets/village assets/village
Only SchoolBanks.glb and SchoolApproach.glb are written. The lane and lot meshes,
paths, original projected areas, terrain topology and all other districts stay in K.
"""
from pathlib import Path
import json, struct, sys
import numpy as np
from ground_sampler import GLB
from seawall_surface import Field
from lane_ground import project, smooth
from lane_profile import EAST

LP='LaneConcrete'; LG='LaneSoil-col'; SP='SchoolShortcut-col'; SG='SchoolLaneCut-col'


def repack(m, arrays, dest):
    """Preserve unmodified accessor buffers byte for byte, including collisions."""
    doc=m.doc
    buf=bytearray()
    changed={}
    for k,arr in arrays.items():
        acc=doc['accessors'][k]
        assert not acc.get('byteOffset',0) and acc['bufferView'] not in changed
        assert np.isfinite(arr).all() and arr.dtype==m.access(k).dtype
        changed[acc['bufferView']]=arr.tobytes()
        acc['count']=len(arr)
        if 'min' in acc:
            acc['min']=arr.min(0).tolist();acc['max']=arr.max(0).tolist()
    for i,bv in enumerate(doc['bufferViews']):
        assert not bv.get('byteStride',0)
        lo=m.bin+bv.get('byteOffset',0)
        piece=changed[i] if i in changed else m.raw[lo:lo+bv['byteLength']]
        buf+=b'\0'*(-len(buf)%4)
        bv.update(byteOffset=len(buf),byteLength=len(piece))
        buf+=piece
    buf+=b'\0'*(-len(buf)%4)
    doc['buffers'][0]['byteLength']=len(buf)
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    new=GLB(dest); original=GLB(m.file)
    for k in range(len(doc['accessors'])):
        assert np.array_equal(new.access(k),arrays[k] if k in arrays else original.access(k)),(dest,k)


# On each projected triangle overlap, height differences are linear. Its extrema
# are among the six contained corners and the nine possible edge crossings.
# Store their weights on the source triangle; no vertex-only approximation.
def area(u,v):
 return u[...,0]*v[...,1]-u[...,1]*v[...,0]
def bary(p,t):
 a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];c=p-t[:,0];den=area(a,b)
 with np.errstate(divide='ignore',invalid='ignore'):
  r=area(c,b)/den;s=area(a,c)/den
 return np.stack((1.-r-s,r,s),axis=1)
def constraints(a,ia,b,ib):
 def local(v,idx):
  t=v[idx][:,:,[0,2]].astype(float)
  lo=t.min(1);hi=t.max(1)
  k=(hi[:,0]>-438.5)&(hi[:,1]>-267.5)&(lo[:,0]<-425.0)&(lo[:,1]<-251.0)
  return idx[k],t[k],lo[k],hi[k]
 ai,t,lo,hi=local(a,ia)
 bi,s,mn,mx=local(b,ib)
 i,j=np.where((lo[:,0,None]<=mx[:,0])&(lo[:,1,None]<=mx[:,1])&(hi[:,0,None]>=mn[:,0])&(hi[:,1,None]>=mn[:,1]))
 t=t[i];s=s[j]
 corners=[]
 for k in range(3):
  corners.extend((t[:,k],s[:,k]))
  for l in range(3):
   p=t[:,k];u=t[:,(k+1)%3]-p;z=s[:,l];v=s[:,(l+1)%3]-z
   den=area(u,v)
   f=np.divide(area(z-p,v),den,out=np.full(len(den),-1.),where=np.abs(den)>1e-12)
   corners.append(p+f[:,None]*u)
 ids=[];weights=[];ys=[]
 for p in corners:
  w=bary(p,t);c=bary(p,s)
  sel=(w.min(1)>-1.e-7)&(c.min(1)>-1.e-7)
  ids.append(ai[i[sel]])
  weights.append(w[sel].clip(0,1))
  ys.append(np.sum(c[sel]*b[bi[j[sel]],1],1))
 return np.concatenate(ids),np.concatenate(weights),np.concatenate(ys)
def err(y,cons):
 ids,w,h=cons
 return np.sum(y[ids]*w,1)-h
def lower(y,cons,margin):
 ids,w,h=cons
 e=err(y,cons)+margin
 sel=e>0
 update=np.zeros(len(y),float)
 d=e[sel]/np.sum(w[sel]**2,axis=1)
 np.maximum.at(update,ids[sel].ravel(),(d[:,None]*w[sel]).ravel())
 return update

def local_field(*pairs):
    f=Field(Path('.'),'')
    for k,(v,ix) in enumerate(pairs):
        f.add(str(k),v[ix])
    return f


def normals(m,key,v,ix):
    n=m.read(key,'NORMAL').copy()
    changed=v[:,1]!=m.read(key)[:,1]
    ring=np.unique(ix[changed[ix].any(1)])
    a,b,c=v[ix].astype(float).transpose(1,0,2)
    raw=np.cross(b-a,c-a)
    assert np.min(raw[:,1])>0
    area=np.zeros_like(v,dtype=float)
    for j in ix.T: np.add.at(area,j,raw)
    n[ring]=area[ring]/np.linalg.norm(area[ring],axis=1)[:,None]
    return n


def blend_soil(u,isg,p,ip,q,ix,cp,cs):
    # Constrain the two crossed triangle grids directly. Settle upper soil
    # smoothly, also re-supporting the old hollow at the lower east shoulder.
    base=u[:,1].astype(float)
    y=base.copy()
    guide=local_field((p,ip),(q,ix))(u)
    mask=(u[:,0]>-438.5)&(u[:,0]<-425)&(u[:,2]>-267.5)&(u[:,2]<-251)&(guide>0.)
    y[mask]=guide[mask]-.031
    a=isg.ravel(); b=np.roll(isg,-1,axis=1).ravel()
    counts=np.maximum(1,np.bincount(a,minlength=len(y)))
    for _ in range(9):
        step=np.zeros_like(y);wgt=np.zeros_like(y)
        for con,gap in [(cp,.035),(cs,.031)]:
            ids,wf,_=con
            e=err(y,con)+gap
            step+=np.bincount(ids.ravel(),weights=(-e[:,None]*wf).ravel(),minlength=len(y))
            wgt+=np.bincount(ids.ravel(),weights=wf.ravel(),minlength=len(y))
        y+=step/np.maximum(.75,wgt)
        delta=y-base
        y=base+.67*delta+.33*np.bincount(a,weights=delta[b],minlength=len(y))/counts
        # Each height only moves downward in this projection. All violated
        # shared-edge and interior constraints are satisfied simultaneously.
        y-=np.maximum(lower(y,cp,.014),lower(y,cs,.014))
    # Do not disturb sub-millimetre tails on unrelated outer banks.
    y[np.abs(y-base)<.001]=base[np.abs(y-base)<.001]
    y-=np.maximum(lower(y,cp,.014),lower(y,cs,.014))
    w=u.copy()
    w[:,1]=y
    return w


def lip_edges(v,ix,uv):
    # Only the side boundary, never the two cross joints. The native 1.39m
    # branch and 1.51m approach keep exactly the same edges in plan.
    edge=np.vstack((ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]))
    a=v[edge].mean(1)
    live=(a[:,0]>-439.)&(a[:,0]<-425.)&(a[:,2]>-267.5)&(a[:,2]<-251.)
    side=(np.abs(uv[edge,1]).min(1)>.999)&(uv[edge,1].prod(1)>0)
    return v[edge[live&side]]


def trim_drain(m,edges,ground,dest):
    # The original last four gutter pairs were straight beams following the
    # survey line, not the actual graded concrete. Remove the complete boxes,
    # with their grates. Previous segment ends are already capped all round.
    patch={}
    for key,cut,n in [('SchoolBlock',3024,3216),('SchoolSteel',3456,3696)]:
        part=m.meshes[key]; v=m.read(key);ix=m.read(key,'indices')
        assert len(v)==n and (v[cut:,0]>-436.).all() and (v[cut:,2]>-266.1).all()
        retire=(ix>=cut).all(1)
        assert np.all(retire==(ix>=cut).any(1)) and retire.sum()==(n-cut)//2
        keep=ix[~retire]
        a={k:m.access(i)[:cut] for k,i in part['attributes'].items()}
        if key=='SchoolBlock':
            # Concrete thickness under the old paper-thin road silhouette.
            # Top edge shares exact XYZ with paving. All new faces descend,
            # have no collision or raised rim, and terminate below the soil.
            j,k=edges.transpose(1,0,2)
            t=np.linspace(0.,1.,15)[None,:,None]
            samples=j[:,None]*(1.-t)+k[:,None]*t
            gaps=samples[:,:,1]-ground(samples)
            assert gaps.max()<.20 and np.min(ground(samples))>4.
            down=np.array([0.,-.235,0.])
            pos=np.stack((j,j+down,k+down,k),axis=1).reshape(-1,3)
            normal=np.cross(down,k-j)
            normal/=np.linalg.norm(normal,axis=1)[:,None]
            new={'POSITION':pos,'NORMAL':np.repeat(normal,4,axis=0),
                 'COLOR_0':np.tile([[84,80,70,255],[51,49,42,255],[51,49,42,255],[84,80,70,255]],(len(j),1))}
            for k0,t0 in a.items(): a[k0]=np.vstack((t0,new[k0].astype(t0.dtype)))
            add=cut+4*np.arange(len(j))[:,None]+np.array([0,1,2,0,2,3])[None,:]
            keep=np.vstack([keep,add.reshape(-1,3).astype(keep.dtype)])
            print('EAST_EDGE segments=%d deepest_exposure=%.4f min_embed=%.4f'%
                  (len(j),gaps.max(),.235-gaps.max()))
        patch[part['indices']]=keep.reshape(-1,1)
        for k0,attr in part['attributes'].items(): patch[attr]=a[k0]
    repack(m,patch,dest)


def run(Kassets:Path,Outassets:Path):
    src=Path(Kassets).resolve();dst=Path(Outassets).resolve()
    assert src!=dst
    dst.mkdir(parents=True,exist_ok=True)
    l=GLB(src/'LaneGrade.glb');s=GLB(src/'SchoolBanks.glb')
    p=l.read(LP); ip=l.read(LP,'indices')
    r=s.read(SP); ix=s.read(SP,'indices')
    u=s.read(SG); isg=s.read(SG,'indices')
    assert len(r)==2222 and len(u)==10264
    # Local plane matching the original east grade. A rounded positive
    # part avoids a raised lip across the lane and avoids a hard kink.
    d,h=project(*r[:,::2].astype(float).T,EAST)
    near=(r[:,0]>-436.)&(r[:,2]>-269.)
    def pos(x,w):
        return np.maximum(x-w,0.)+np.where(x>=w,w,np.maximum(x+w,0.)**2/(4.*w))
    q=r.copy()
    cap=h+.002+.392*pos(d-1.657,.09)
    q[near,1]-=pos(r[:,1]-cap,.015)[near]
    cp=constraints(u,isg,p,ip);cs=constraints(u,isg,q,ix)
    cr=constraints(q,ix,p,ip)
    w=blend_soil(u,isg,p,ip,q,ix,cp,cs)
    before=[err(u[:,1],cp).max(),err(u[:,1],constraints(u,isg,r,ix)).max(),err(r[:,1],cr).max()]
    after=[err(w[:,1],cp).max(),err(w[:,1],cs).max(),err(q[:,1],cr).max()]
    print('EAST_CONTACT grass/lane, grass/spur, spur/lane; positive=protruding, m',np.round(before,5),'->',np.round(after,5))
    assert max(after[:2])<-.0139 and after[2]<-.005
    assert np.max(abs(w-u))<.24 and np.max(abs(q-r))<.21
    for key,v,old,tri in [(SP,q,r,ix),(SG,w,u,isg)]:
        assert np.array_equal(v[:,::2],old[:,::2])
        changed=v[:,1]!=old[:,1]
        a,b,c=v[tri[changed[tri].any(1)]].astype(float).transpose(1,0,2)
        n=np.cross(b-a,c-a)
        slope=(np.linalg.norm(n[:,::2],axis=1)/n[:,1]).max()
        print('EAST_FIT',key,'Y-only vertices',int(changed.sum()),'max_delta=%.4f max_grade=%.4f'%
              (np.max(abs(v-old)),slope))
        if key==SP: assert slope<.46
    # Fade the warmer secondary pour and the side joint where the two
    # slab colours meet; do not change any other material or global shader.
    mix=((1.-smooth(1.58,3.03,d))*near)[:,None]
    uv=s.read(SP,'TEXCOORD_0').copy();uv[:,1:]*=1.-mix
    col=s.read(SP,'COLOR_0').copy()
    col+=mix*(np.array([.367,.376,.358])-col)
    attrs={}
    for key,v,tri in [(SP,q,ix),(SG,w,isg)]:
        part=s.meshes[key]['attributes']
        attrs[part['POSITION']]=v
        attrs[part['NORMAL']]=normals(s,key,v,tri)
        if key==SP:
            attrs[part['COLOR_0']]=col;attrs[part['TEXCOORD_0']]=uv
    soil=local_field((l.read(LG),l.read(LG,'indices')),(w,isg))
    curb=np.vstack([lip_edges(p,ip,l.read(LP,'TEXCOORD_0')),lip_edges(q,ix,s.read(SP,'TEXCOORD_0'))])
    trim_drain(GLB(src/'SchoolApproach.glb'),curb,soil,dst/'SchoolApproach.glb')
    repack(s,attrs,dst/'SchoolBanks.glb')
    return {'before_m':np.round(before,6).tolist(),'after_m':np.round(after,6).tolist(),
            'max_spur_adjustment_m':round(float(np.max(abs(q-r))),6),
            'max_soil_adjustment_m':round(float(np.max(abs(w-u))),6)}

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('Usage: east.py Kassets Outassets')
    print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2]))))
