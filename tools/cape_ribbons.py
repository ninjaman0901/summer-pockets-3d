"""Fit native, render-only footpath ribbons without changing the walks.

The low-resolution ground and the original decorative surfaces use different
triangulations. Where a grade crease pokes through, split that face (both
neighbours if a shared edge) at the offending point. Retain every original
vertex and attribute. Seam points sit 12 mm over the exact grade there.
No change to the walk collider, the route or the old surface's footprint.
"""
from seawall_surface import *
import struct,sys
core.inspect_contact.argtypes=(ptr,ct.c_int,ptr,ptr)
KEYS=('HarborLane0','HarborLane1','ForestPass','HeadlandFootpath')


def check(field,pts,faces):
    tri=np.ascontiguousarray(pts[faces],np.float64)
    out=np.zeros((len(tri),5),np.float64)
    core.inspect_contact(field.f,len(tri),tri.ctypes.data,out.ctypes.data)
    return out


def flat(pts,faces):
    a,b,c=pts[faces].astype(float).transpose(1,0,2)
    return .5*np.cross(b-a,c-a)[:,1]


def conform(field,name,mesh):
    part=mesh.meshes[name]
    attrs={k:mesh.access(i).copy() for k,i in part['attributes'].items()}
    faces=mesh.read(name,'indices').astype(np.int64)
    original=len(attrs['POSITION'])
    area=flat(attrs['POSITION'],faces)
    total=abs(area).sum()
    lineage=np.sign(area)
    for phase in range(12):
        p=attrs['POSITION']
        out=check(field,p,faces)
        need=np.where(out[:,0]>-.0017)[0]
        if not len(need):break
        # Disjoint splits per pass: never split a neighbour twice using its
        # stale indices. The next pass inspects the new triangulation.
        kill=set()
        fresh=[];parents=[]
        newattrs={key:[] for key in attrs}
        for j in need[np.argsort(-out[need,0])]:
            if j in kill:continue
            tri=faces[j]
            err,x,y,z=out[j,:4]
            uv=p[tri][:,[0,2]].astype(float)
            w=np.linalg.solve(np.vstack([uv.T,np.ones(3)]),[x,z,1.])
            assert w.min()>-1e-4 and w.max()<.99999,(name,phase,j,w)
            idx=len(p)+len(newattrs['POSITION'])
            if w.min()<1e-5:
                a,b=[v for i,v in enumerate(tri) if i!=w.argmin()]
                adjacent=np.where((faces==a).any(1)&(faces==b).any(1))[0]
                if any(i in kill for i in adjacent):continue
                w[w.argmin()]=0.
                w/=w.sum()
                for i in adjacent:
                    old=faces[i]
                    edge=next(k for k in range(3) if old[k] not in (a,b))
                    u,v,r=old[(edge+1)%3],old[(edge+2)%3],old[edge]
                    fresh.extend([[u,idx,r],[idx,v,r]])
                    parents.extend([lineage[i],lineage[i]])
                    kill.add(i)
            else:
                fresh.extend([[tri[i],tri[(i+1)%3],idx] for i in range(3)])
                parents.extend([lineage[j]]*3)
                kill.add(j)
            for key,arr in attrs.items():
                q=w@arr[tri].astype(float)
                if key=='POSITION':q[1]=y+err+.012
                if key=='NORMAL':q/=max(1.e-10,np.linalg.norm(q))
                newattrs[key].append(q)
        assert kill
        for k in attrs:attrs[k]=np.vstack([attrs[k],np.asarray(newattrs[k],np.float32)])
        faces=np.vstack([np.delete(faces,list(kill),0),fresh])
        lineage=np.r_[np.delete(lineage,list(kill)),parents]
    else:raise RuntimeError('unfinished underlay fit: '+name)
    live=flat(attrs['POSITION'],faces)
    assert np.all(np.sign(live)==lineage) and abs(abs(live).sum()-total)<.00025,(name,(live*lineage).min(),abs(live).sum()-total)
    assert len(attrs['POSITION'])<65535
    print('Refined',name,'new points',len(attrs['POSITION'])-original,'plan area delta %.9fm²'%(abs(live).sum()-total))
    return {**{i:attrs[k] for k,i in part['attributes'].items()},part['indices']:faces.astype('<u2').reshape(-1,1)}


def save(mesh,patch,dest):
    # Repack only the affected views. Preserve metadata and all unaffected
    # accessors byte-for-byte, including the native collider and its normals.
    binary=bytearray()
    doc=mesh.doc
    data={}
    for key,arr in patch.items():
        acc=doc['accessors'][key]
        assert not acc.get('byteOffset',0)
        assert acc['bufferView'] not in data
        data[acc['bufferView']]=arr.tobytes()
        acc.update(count=len(arr),min=arr.min(0).tolist(),max=arr.max(0).tolist())
    for i,view in enumerate(doc['bufferViews']):
        lo=mesh.bin+view.get('byteOffset',0)
        piece=data[i] if i in data else mesh.raw[lo:lo+view['byteLength']]
        binary+=b'\0'*(-len(binary)%4)
        view.update(byteOffset=len(binary),byteLength=len(piece))
        binary+=piece
    binary+=b'\0'*(-len(binary)%4)
    doc['buffers'][0]['byteLength']=len(binary)
    s=json.dumps(doc,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(s)+len(binary)+28,len(s),b'JSON')+s+struct.pack('<I4s',len(binary),b'BIN\0')+binary)


def main(file,bake=False):
    field=Field(file.parent,'')
    m=GLB(file)
    g='IslandGround-col'
    field.add(g,m.read(g)[m.read(g,'indices')])
    total=press=paths=0
    patch={}
    for name in m.meshes:
        if name==g or name.startswith(('Pond','Arrival')):continue
        faces=m.read(name,'indices')
        out=check(field,m.read(name),faces)
        count=np.count_nonzero(out[:,0]>.001)
        worst=out[out[:,0].argmax()]
        print('%s faces=%d through=%d peak=%.6f location=[%.3f,%.3f,%.3f]'%(name,len(faces),count,*worst[:4]))
        total+=len(faces);press+=count;paths+=1
        if bake and count:
            assert name in KEYS
            patch.update(conform(field,name,m))
    print('RIBBON_SURVEY strips=%d faces=%d through_1mm=%d'%(paths,total,press))
    if bake and patch:
        temp=file.with_suffix('.refit')
        assert not temp.exists()
        save(m,patch,temp)
        main(temp)
        temp.replace(file)
    elif press:raise SystemExit(1)


if __name__=='__main__':
    main(Path('assets/village/ground.glb'),'--fit' in sys.argv)
