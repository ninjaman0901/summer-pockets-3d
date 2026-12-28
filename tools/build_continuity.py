"""Build F geometry from a READ-ONLY EpisodeLane input + staged pure-data runs.
Run using the procedure in CONTINUITY.md; this program never writes to E.
"""
from pathlib import Path
import os,sys,json,struct,shutil
import numpy as np
from ground_sampler import GLB
P=Path(__file__).resolve().parents[1]
EP=Path(sys.argv[1]).resolve()
School=Path(sys.argv[2]).resolve(strict=True)
Saddle=Path(sys.argv[3]).resolve(strict=True) if len(sys.argv)>3 else EP
A=P/'assets/village';E=EP/'assets/village'; S=Saddle/'assets/village';Q=P/'proof/continuity'
assert P!=EP and P!=Saddle and 'IslandContinuityF' in (P/'project.godot').read_text() and (Q/'.gdignore').is_file()
def get(p):return json.loads(p.read_text())
def put(p,d):p.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
def save(m,target):
    for prim in m.meshes.values():
        k=prim['attributes']['POSITION'];v=m.access(k);a=m.doc['accessors'][k]
        if 'min' in a:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    j=json.dumps(m.doc,separators=(',',':')).encode('ascii')
    j+=b' '*(-len(j)%4);block=m.raw[m.bin-8:]
    out=struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(block),len(j),b'JSON')+j+block
    if not target.exists() or target.read_bytes()!=out:target.write_bytes(out)
def redo_ground():
    d=get(School/'ground-local-delta.json')
    m=GLB(S/'ground.glb'); k=d['mesh'];v=m.read(k);T=m.read(k,'indices'); N=m.read(k,'NORMAL')
    ids=[]
    for e in d['edits']:
        i=e['index']
        if not np.allclose(v[i],[e['x'],e['old_y'],e['z']],rtol=0,atol=.0001):
            i=np.flatnonzero((v[:,0]==e['x'])&(v[:,2]==e['z'])).item()
            assert abs(v[i,1]-e['old_y'])<.0001
        ids.append(i);v[i,1]=e['new_y']
    ring=np.unique(T[np.isin(T,ids).any(1)])
    F=T[np.isin(T,ring).any(1)]; W=np.zeros_like(N,dtype=np.float64)
    w=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]])
    for j in range(3):np.add.at(W,F[:,j],w)
    W=W[ring]/np.maximum(np.linalg.norm(W[ring],axis=1,keepdims=True),.000001)
    assert W[:,1].min()>.01 and np.isfinite(W).all()
    N[ring]=W
    save(m,A/'ground.glb')
    print('six school grade vertices checked, adjacent normals refreshed',len(ids),len(ring))
def redo_woods():
    d=get(School/'anime-school-delta.json')
    m=GLB(S/'AnimeTerrainDressing.glb');k=d['mesh'];v=m.read(k)
    src=get(S/'anime_terrain_sprays.json')
    for e in d['edits']:
        i=e['start'];stop=i+e['count'];p=np.array(e['root_mean'])
        assert np.max(abs(v[i:i+7].mean(0)-p))<.0005,(i,v[i:i+7].mean(0),p)
        v[i:stop,1]+=e['delta_y']
    for e in d['sprays']:
        n=e['index']
        assert src[n]==e['old'],(n,e['old'],src[n])
        src[n]=e['new']
    assert len(d['edits'])==17
    save(m,A/'AnimeTerrainDressing.glb');put(A/'anime_terrain_sprays.json',src)
    print('school timber edits',len(d['edits']),'caps realigned',len(d['sprays']))
def copy(src,dst):
    if not dst.exists() or not src.read_bytes()==dst.read_bytes():shutil.copyfile(src,dst)
if Saddle!=EP:
    assert len(get(S/'terrain_contract.json')['trails']['SchoolRoad'])==223
    assert 'grass_saddle' in get(S/'harbor_ridge_study.json')
    for item in ['HarborRidgeStudy.glb','terrain_contract.json','harbor_ridge_study.json','groves.json']:
        copy(S/item,A/item)
    cross=get(Saddle/'proof/grass-saddle/walks.json')
    put(A/'saddle_traverses.json',cross)
    if (Saddle/'proof/grass-saddle').is_dir():
        shutil.copytree(Saddle/'proof/grass-saddle',Q/'grass-saddle',dirs_exist_ok=True)
for name in ['SchoolApproach.glb','LowerPoolLane.glb','SchoolBanks.glb','CampusEntryGround.glb','school_forest.json','school_green.json']:
    copy(School/name,A/name)
for name in ['anime-school-delta.json','ground-local-delta.json','trial.json']:copy(School/name,Q/name)
redo_ground();redo_woods()

