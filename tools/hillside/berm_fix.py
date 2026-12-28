#!/usr/bin/env python3
"""Build a private KamomeCove candidate from a checksum-locked source.
Run at game root with PYTHONDONTWRITEBYTECODE=1. No Godot or project changes.
"""
from pathlib import Path
import os,sys,hashlib,struct,json,copy
import numpy as np
P=Path.cwd();sys.path.insert(0,str(P/'tools'));from ground_sampler import GLB
D=Path('/tmp/j_validation_draft')
SRC=Path(os.environ.get('HILL_SOURCE',str(P.parent/'Summer-Pockets-3D-P1-BreathingIsland-Preview')))/'assets/village/KamomeCove.glb'
G='GrassTerrain';C='KamomeSolids-colonly'
CORE=[438,439,474,475,510,511,526,527,560,561]
WEST=[366,367,402,403]
TOES=[([1238,1341],1237,.75),([1340,1443],1339,.47),([1442,1487],1441,.27),([1486,1585],1485,.45)]
def checksum(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def index(g,key,attr):
    return g.meshes[key]['indices'] if attr=='indices' else g.meshes[key]['attributes'][attr]
def save(g,edits,path):
    assert path.parent.resolve()==D.resolve()
    doc=copy.deepcopy(g.doc)
    assert len(doc['buffers'])==1 and len(doc['accessors'])==len(doc['bufferViews'])==len(set(a['bufferView']for a in doc['accessors']))
    raw=bytearray()
    for j,a in enumerate(doc['accessors']):
        x=np.ascontiguousarray(edits.get(j,g.access(j)))
        assert x.shape[1]==g.access(j).shape[1] and x.dtype==g.access(j).dtype and np.isfinite(x).all()
        v=doc['bufferViews'][a['bufferView']]
        assert not a.get('byteOffset',0) and not v.get('byteStride')
        raw.extend(b'\0'*(-len(raw)%4))
        v.update(byteOffset=len(raw),byteLength=x.nbytes);a.update(count=len(x))
        if 'min' in a:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        raw.extend(x.tobytes())
    raw.extend(b'\0'*(-len(raw)%4));doc['buffers'][0]['byteLength']=len(raw)
    h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(raw),len(h),b'JSON')+h+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
def fn(t):
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); lengths=np.linalg.norm(n,axis=1)
    assert lengths.min()>.01
    return n/lengths[:,None]
def build(other=None):
    other=[] if other is None else other
    assert checksum(SRC)=='5ca9db02bf2ae8e37ef89df58973a732b6cb04de39d5e56f0efba556107d1399'
    g=GLB(SRC)
    p=g.read(G).copy();n=g.read(G,'NORMAL').copy();ix=g.read(G,'indices')
    for doublet,crest,factor in TOES:
        seed=p[doublet[0]].astype(float);top=p[crest].astype(float)
        assert (p==seed).all(1).nonzero()[0].tolist()==doublet
        o=top+factor*(seed-top);o[1]=seed[1];p[doublet]=o
    changed=np.flatnonzero(np.any(p!=g.read(G),axis=1))
    assert len(changed)==8 and np.flatnonzero(np.isin(ix,changed).any(1)).tolist()==[k for k in CORE if k!=560]
    # Weighted smooth normals on the continuous bank; retain the hard edge against the track bed.
    q=ix[CORE];t=p[q].astype(float);face=fn(t);assert min(face[:,1])>.14 and max(face[:,2])<-.6
    by_xyz={}
    for k,tri in enumerate(q):
        for j,vid in enumerate(tri):
            a=t[k,(j+1)%3]-t[k,j];b=t[k,(j+2)%3]-t[k,j]
            angle=np.arctan2(np.linalg.norm(np.cross(a,b)),np.dot(a,b))
            key=tuple(p[vid]);by_xyz[key]=by_xyz.get(key,0.)+angle*face[k]
    for vid in np.unique(q):
        nv=by_xyz[tuple(p[vid])];n[vid]=nv/np.linalg.norm(nv)
    # Append collision from exactly the same vertices and winding; do not replace or move any old collision.
    keys=CORE+WEST+other
    assert len(set(keys))==len(keys)
    add=p[ix[keys]];norm=fn(add.astype(float));assert norm[:,1].min()>0.
    attr={'POSITION':add.reshape(-1,3),'NORMAL':np.repeat(norm,3,axis=0),'COLOR_0':np.repeat(g.read(C,'COLOR_0')[84:85],len(keys)*3,axis=0)}
    edits={index(g,G,'POSITION'):p,index(g,G,'NORMAL'):n}
    for key,y in attr.items():
        old=g.read(C,key);edits[index(g,C,key)]=np.vstack([old,y.astype(old.dtype)])
    old=g.read(C,'indices');j=len(g.read(C));edits[index(g,C,'indices')]=np.r_[old.ravel(),np.arange(j,j+3*len(keys),dtype=old.dtype)][:,None]
    path=D/('KamomeCove.glb' if not other else 'KamomeCove_2sides.glb');save(g,edits,path)
    z=GLB(path);np.testing.assert_array_equal(z.read(C)[z.read(C,'indices')[-len(keys):]],z.read(G)[ix[keys]])
    for k in range(len(g.doc['accessors'])):
        old=g.access(k);after=z.access(k)
        if k not in edits:assert np.array_equal(old,after)
        elif k in {index(g,C,s)for s in ('POSITION','NORMAL','COLOR_0','indices')}:assert np.array_equal(old,after[:len(old)])
    for key in z.meshes:assert z.read(key,'indices').max()<len(z.read(key))
    print(path,checksum(path),len(keys),'faces; source',checksum(SRC))
    return path
if __name__=='__main__':build()
# The opposite shoulder is below the bed by up to 2.89 m. If left uncovered, a player
# approaching from the rear can walk beneath the bed. End both seams below ankle/shin level.
REAR=[k for i in [273,309,333,369,405,441,477,513,529,563,619,687,737,805,873,941,1009,1077,1133]for k in (i-1,i) if k!=736]
if __name__=='__main__':build(REAR)
