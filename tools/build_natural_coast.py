"""Retire L09 only after the existing dry route is walked before removal.
Fully repack native scene/model/accessors; retain the enclosing 14-part loop.
"""
import os
from merge_natural import *
os.environ.setdefault('SEAWALL_FIELD_MODULE',str(C.parent/'tmp/terrain.so'))
from cape_ribbons import save,GLB
assert 'TIDE_APPROACH 6/6' in (C/'tide-probe.log').read_text()
T=read(S/'terrain_contract.json')
d=read(S/'coast_walk.json')
old=d['loop'][9]
assert old['key']=='outlook'
p=T['trails']['HarborRoad'][162:293]+T['lighthouse_spur_xyz'][60:171]
dist=float(cumsum(p)[-1])
for a,b in [(old['points'][0],p[0]),(old['points'][-1],p[-1])]:
    assert np.linalg.norm((np.array(a)-b)[[0,2]])<.005 and abs(a[1]-b[1])<.1,(a,b)
    b[1]=a[1]
d['loop'][9]={'key':'harbor_link','name':'港后旧径 · 借道灯塔岔口','old':True,'width':2.68,'length':round(dist,3),'points':p}
print('existing path',len(p),dist,'old',old['length'])
print('Outer loop raw',sum(cumsum(e['points'])[-1] for e in d['loop']))
print('check',[(e['key'],np.linalg.norm(np.asarray(e['points'][0])-d['loop'][i-1]['points'][-1])) for i,e in enumerate(d['loop'])])
to_replace=[]
for name in ('Seawall','SeawallFinish'):
    g=GLB(S/(name+'.glb.b'))
    doc=g.doc
    assert not any(n.get('children') for n in doc['nodes']) and len(doc['scenes'])==1
    print('retiring',name,[n['name'] for n in doc['nodes'] if '_outlook' in n['name']])
    nodes=[n for n in doc['nodes'] if '_outlook' not in n['name']]
    mesh_ids={};acc_ids={};view_ids={}
    for n in nodes: n['mesh']=mesh_ids.setdefault(n['mesh'],len(mesh_ids))
    meshes=[doc['meshes'][m] for m in mesh_ids]
    for mesh in meshes:
        for s in mesh['primitives']:
            s['indices']=acc_ids.setdefault(s['indices'],len(acc_ids))
            for key,idx in s['attributes'].items():s['attributes'][key]=acc_ids.setdefault(idx,len(acc_ids))
    accessors=[doc['accessors'][i] for i in acc_ids]
    for a in accessors:a['bufferView']=view_ids.setdefault(a['bufferView'],len(view_ids))
    views=[doc['bufferViews'][i] for i in view_ids]
    doc.update(nodes=nodes,meshes=meshes,accessors=accessors,bufferViews=views)
    doc['scenes'][0]['nodes']=list(range(len(nodes)))
    tmp=C.parent/'tmp'/(name+'.new')
    save(g,{},tmp)
    q=GLB(tmp)
    for key in q.meshes:
        assert '_outlook' not in key
        assert q.read(key,'indices').max()<len(q.read(key))
    print('STATIC',name,len(q.meshes),'kept',len(g.raw)-len(q.raw),'bytes retired')
    to_replace.append((tmp,A/(name+'.glb')))
side=read(S/'shoreside.json')
sprays=side['sprays'];m=np.array(sprays)
sel=(m[:,0]>-8)&(m[:,2]>52)
print(sel.sum(), 'of',len(m),'last distance',max(np.min(np.linalg.norm(np.array(old['points'])[:,[0,2]]-q[[0,2]],axis=1)) for q in m[sel]))
assert sel.sum()==255
side['sprays']=[s for i,s in enumerate(sprays) if not sel[i]]
for src,dest in to_replace:src.replace(dest)
dump(A/'coast_walk.json',d);dump(A/'shoreside.json',side)
