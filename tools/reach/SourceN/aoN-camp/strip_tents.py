"""Strip only the two legacy A-frame tents near the cave (L -> N).
Read original KamomeCove.glb and write a DIFFERENT file. No node offset.
The first 36 collider faces and all non-tent vertices remain unchanged.
Usage: python -B strip_tents.py original.glb scratch/KamomeCove.glb
"""
import json,struct,hashlib,sys
from pathlib import Path
import numpy as np
SRC='c4eb881329ec9cdafb86d4ed1794ba80cf61daceb0b44fc3a9d256b9d4265f16'
# Vertex and triangle ranges are half-open, from woodland_rail.py tents only.
CUTS={'KamomeSolids-colonly':(15122,15218,4892,4940),
      'TimberWood':(20027,20879,10455,10919),
      'PaintedCloth':(5820,8268,2788,4004)}
def read(raw):
    assert struct.unpack_from('<4sII',raw)==(b'glTF',2,len(raw))
    n=struct.unpack_from('<I',raw,12)[0]
    meta=json.loads(raw[20:20+n]);binary=memoryview(raw)[28+n:]
    assert len(binary)==meta['buffers'][0]['byteLength']
    items={}
    for i,a in enumerate(meta['accessors']):
        k=a['bufferView'];vr=meta['bufferViews'][k]
        assert 'byteStride' not in vr and k==i and not a.get('byteOffset',0)
        w={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        dtype={5126:'<f4',5121:'u1',5125:'<u4',5123:'<u2'}[a['componentType']]
        arr=np.frombuffer(binary,dtype=dtype,offset=vr.get('byteOffset',0),count=a['count']*w).reshape(-1,w)
        assert arr.nbytes==vr['byteLength']
        items[i]=arr
    return meta,items
def strip(source,output):
    source=Path(source).resolve(strict=True);output=Path(output).resolve()
    assert source!=output and not (output.exists() and source.samefile(output))
    original=source.read_bytes()
    assert hashlib.sha256(original).hexdigest()==SRC,'Unrecognized source. Refusing an unsafe cut.'
    doc,old=read(original);new=dict(old);report={}
    for m in doc['meshes']:
        name=m['name'];p=m['primitives'][0]
        if name not in CUTS:continue
        lo,hi,first,last=CUTS[name]
        pos=old[p['attributes']['POSITION']];f=old[p['indices']].reshape(-1,3)
        a=pos[lo:hi]
        assert np.all((a>[-318.1,18.,131.55])&(a<[-313.57,20.12,134.8]))
        in_range=(f>=lo)&(f<hi)
        selection=(np.arange(len(f))>=first)&(np.arange(len(f))<last)
        assert np.array_equal(selection,in_range.all(1)) and np.array_equal(selection,in_range.any(1))
        assert np.array_equal(np.unique(f[selection]),np.arange(lo,hi))
        keep=np.ones(len(pos),bool);keep[lo:hi]=False
        for idx in p['attributes'].values():
            new[idx]=old[idx][keep]
        remap=np.cumsum(keep)-1
        new[p['indices']]=remap[f[~selection]].reshape(-1,1).astype(f.dtype)
        report[name]=dict(vertex_cut=[lo,hi],face_cut=[first,last],removed_faces=int(selection.sum()),
            removed_vertices=hi-lo,vertices_before=len(pos),vertices_after=len(pos)-hi+lo,
            triangles_before=len(f),triangles_after=len(f)-last+first)
    assert set(report)==set(CUTS)
    payload=bytearray()
    for i,a in enumerate(doc['accessors']):
        arr=new[i];vr=doc['bufferViews'][a['bufferView']]
        vr['byteOffset']=len(payload)
        vr['byteLength']=arr.nbytes
        a['count']=len(arr)
        if 'min' in a:a['min']=arr.min(0).tolist()
        if 'max' in a:a['max']=arr.max(0).tolist()
        payload.extend(arr.tobytes())
        payload.extend(b'\0'*(-len(payload)%4))
    doc['buffers'][0]['byteLength']=len(payload)
    js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    data=(struct.pack('<4sII',b'glTF',2,28+len(js)+len(payload))+
          struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(payload),b'BIN\0')+payload)
    final,items=read(data)
    for m in final['meshes']:
        name=m['name'];p=m['primitives'][0]
        i=p['indices'];orig=old[i].reshape(-1,3);ix=items[i].reshape(-1,3)
        if name in CUTS:
            lo,hi,first,last=CUTS[name];orig=np.concatenate((orig[:first],orig[last:]))
        else:assert np.array_equal(orig,ix)
        for j in p['attributes'].values():
            assert np.array_equal(old[j][orig],items[j][ix]),(name,j)
        if name=='KamomeSolids-colonly':
            assert np.array_equal(ix[:36],old[i].reshape(-1,3)[:36])
    assert source.read_bytes()==original
    output.write_bytes(data)
    assert output.read_bytes()==data
    return dict(original_sha256=SRC,result_sha256=hashlib.sha256(data).hexdigest(),
        removed_triangles=sum(a['removed_faces'] for a in report.values()),
        retained_triangle_attributes_byte_identical=True,collider_first_36_indices_preserved=True,cuts=report)
if __name__=='__main__':
    print(json.dumps(strip(*sys.argv[1:3]),indent=2))
