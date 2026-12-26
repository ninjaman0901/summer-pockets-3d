"""Isolated edits for original Island mesh batches. No outside images or binaries.
Input is an unmodified local SchoolPoolGrade preview, not the output folder.
Each edit keeps all other material and collision groups in the same coordinates.
"""
from pathlib import Path
import math, os, json, struct, hashlib
import numpy as np
import build_lane_upper as k
from build_lane_upper import box,tube,beam,face,shade,rgb,groups
ORIGINAL={
'B03_School':'60d4c9deea06690d04a6ae0c3b23f431979aac17f44941f25a2ab20a16c9d81e',
'LittleShop':'59620f887ee4a57dbd6a996a2fdb21f8c7a5a6f2bf7d006212f88e96c917412b',
'LaneUpper':'d55ebd5b47926dde785926bde46fca1d182beb7152c476f0c7b0686e8a97ab93'}
def cuboid(g,c,x0,x1,y0,y1,z0,z1,collision=None):
    assert x1>x0 and y1>y0 and z1>z0,(x0,x1,y0,y1,z0,z1)
    o=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    size=(x1-x0,y1-y0,z1-z0)
    if g:box(g,c,o,size)
    if collision:box(collision,'78787a',o,size)
def triangle_bytes(points):
    return np.ascontiguousarray(points,dtype='<f4').reshape(-1,9).view('V36').ravel()
class Mesh:
    def __init__(self,path,verify=False):
        self.file=Path(path)
        self.raw=self.file.read_bytes()
        if verify:assert hashlib.sha256(self.raw).hexdigest()==ORIGINAL[self.file.stem], str(path)+' is not the protected Pool Grade source'
        n=struct.unpack_from('<I',self.raw,12)[0]
        self.b=n+28
        self.doc=json.loads(self.raw[20:20+n])
        self.m={i['name']:i['primitives'][0] for i in self.doc['meshes']}
        self.keep={};self.edits={}
    def get(self,g,t='POSITION'):
        if (g,t) in self.edits:return self.edits[(g,t)]
        i=self.m[g]['indices'] if t=='indices' else self.m[g]['attributes'][t]
        a=self.doc['accessors'][i]
        v=self.doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        return np.frombuffer(self.raw,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]*a['count'],offset=self.b+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4 if a['type']=='VEC4' else 3)
    def edit(self,g,t='POSITION'):
        self.edits.setdefault((g,t),self.get(g,t).copy())
        return self.edits[g,t]
    def triangles(self,g):return self.get(g)[self.get(g,'indices')]
    def drop(self,g,bits):
        self.keep.setdefault(g,np.ones(len(bits),bool))
        self.keep[g]&=~bits
        print('Retired',g,int(bits.sum()),'triangles')
    def generated_vertices(self,select):
        # Fit and move already-authored assemblies (including matching collision).
        f={}
        for g,(v,n,col,ind) in groups.items():
            if not ind:continue
            tri=np.asarray(v,dtype='<f4')[np.asarray(ind).reshape(-1,3)]
            tri=tri[select(g,tri)]
            if not len(tri):continue
            old=triangle_bytes(self.triangles(g));test=triangle_bytes(tri)
            found=np.isin(old,test)
            assert np.isin(test,old).all(),(g,'baseline assembly mismatch',np.isin(test,old).sum(),len(test))
            f[g]=np.unique(self.get(g,'indices')[found])
            assert not np.isin(self.get(g,'indices')[~found],f[g]).any(),(g,'shared edge needs a split')
        groups.clear()
        return f
    def retire_generated(self,select):
        # Match ordered XYZ triples of existing design fragments exactly. This
        # cannot touch similarly colored courtyard, gate or hillside triangles.
        for g,(v,n,col,ind) in groups.items():
            if not ind:continue
            tri=np.asarray(v,dtype='<f4')[np.asarray(ind).reshape(-1,3)]
            mask=select(g,tri)
            tri=tri[mask]
            if not len(tri):continue
            old=triangle_bytes(self.triangles(g));gone=triangle_bytes(tri)
            found=np.isin(old,gone)
            assert np.isin(gone,old).all(),(g,'baseline dimensions mismatch')
            self.drop(g,found)
        groups.clear()
    def save(self,path,offset=(0,0,0)):
        out=Path(path)
        assert out.resolve()!=self.file.resolve()
        doc=self.doc
        assert all(k0 in self.m for k0 in groups),set(groups)-self.m.keys()
        arrays={}
        for g,pr in self.m.items():
            assert len(pr['attributes'])==3,pr
            v,normal,color,indices=[self.get(g,name) for name in ('POSITION','NORMAL','COLOR_0','indices')]
            if g in self.keep:
                indices=indices[self.keep[g]]
                used,number=np.unique(indices.ravel(),return_inverse=True)
                indices=number.astype(indices.dtype).reshape(-1,3)
                v=v[used];normal=normal[used];color=color[used]
            if g in groups:
                nv,nn,nc,ni=groups[g]
                if ni:
                    nind=np.asarray(ni,dtype='<u4').reshape(-1,3)+len(v)
                    indices=np.vstack([indices,nind])
                    v=np.vstack([v,(np.asarray(nv)+offset).astype('<f4')])
                    normal=np.vstack([normal,np.asarray(nn,dtype='<f4')])
                    new_col=np.rint(np.c_[np.asarray(nc)*255,np.full(len(nc),255)]).clip(0,255).astype('u1')
                    if color.shape[1]==3 and color.dtype.kind=='f':
                        new_col=np.asarray(nc,dtype=color.dtype)
                    color=np.vstack([color,new_col])
                    print('Added',g,len(nind),'triangles')
            assert np.isfinite(v).all() and len(v)==len(normal)==len(color) and indices.max()<len(v)
            for a,q in zip(('POSITION','NORMAL','COLOR_0'),(v,normal,color)):
                arrays[pr['attributes'][a]]=q
            arrays[pr['indices']]=indices.reshape(-1,1)
        blob=bytearray()
        for idx,acc in enumerate(doc['accessors']):
            ar=arrays[idx]
            bv=doc['bufferViews'][acc['bufferView']]
            while len(blob)%4:blob.append(0)
            assert not acc.get('byteOffset',0)
            bv.update(byteOffset=len(blob),byteLength=ar.nbytes)
            acc.update(count=len(ar))
            if 'min' in acc:acc.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
            blob.extend(ar.tobytes())
        while len(blob)%4:blob.append(0)
        doc['asset']['generator']='Bird White Island | detail pass / local authored geometry'
        doc['buffers'][0]['byteLength']=len(blob)
        info=json.dumps(doc,separators=(',',':')).encode()
        info+=b' '*(-len(info)%4)
        assert len(blob)<64*1024*1024
        data=struct.pack('<4sIII4s',b'glTF',2,28+len(info)+len(blob),len(info),b'JSON')+info+struct.pack('<I4s',len(blob),b'BIN\0')+blob
        out.write_bytes(data)
        groups.clear()
        print(out.name,len(data),'bytes',hashlib.sha256(data).hexdigest())

