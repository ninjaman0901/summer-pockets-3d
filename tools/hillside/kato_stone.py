#!/usr/bin/env python3
"""Checksum-locked translation of only one existing garden rock. No J project writes."""
from mesh_audit import *
from berm_check import capsule_gap,min_eye
from berm_fix import checksum,save
D=Path('/tmp/j_validation_draft')
S=I/'KatoResidence.glb';T=D/S.name
assert checksum(S)=='071a7827393532a3a82f00b6bfc6a987fa5c28d22a2190f7e4ab7a0f30cc0581'
G='Stonework';sample=GLB(S);rock=np.arange(6274,6307);indices=sample.read(G,'indices')
indices_used=np.unique(indices[rock])
assert indices_used.tolist()==list(range(12534,12597)) and np.array_equal(np.flatnonzero(np.isin(indices,indices_used).any(1)),rock)
verts=sample.read(G);src=verts[indices[rock]].astype(float)
centre=[1.55,.24,6.65];dest=[4.135,.135,4.59]
delta=np.subtract(dest,centre);verts[indices_used]=verts[indices_used].astype(float)+delta
# Recompute the bounding box because shifting the heel lowers the minimum y.
acc=sample.doc['accessors'][sample.meshes[G]['attributes']['POSITION']]
save(sample,{},T)
z=GLB(T);old=GLB(S);new=z.read(G)[indices[rock]].astype(float)
for j in range(len(z.doc['accessors'])):
    if j!=sample.meshes[G]['attributes']['POSITION']:assert np.array_equal(old.access(j),z.access(j))
assert np.max(abs(new-src-delta))<1.e-6
assert np.array_equal(np.flatnonzero((old.read(G)!=z.read(G)).any(1)),indices_used)
P3=new.reshape(-1,3);low=P3.min(0);high=P3.max(0)
all_vertices=np.unique(P3,axis=0);base=all_vertices[all_vertices[:,1]<.02]
assert len(base)>=7 and base[:,1].max()<0.
site=np.asarray(read('harbor_ridge_study')['site'])
native=Field(V,'ground HarborRidgeStudy')
soil=native(base+site)
floor=Field(V,'');floor.add('courtyard',verts[indices[[5656,5657,5680,5681]]])
assert np.allclose(floor(base),.024,atol=1.e-5)
feet=base[:,1]+site[1]-soil
assert feet.max()<0.
# Conservative separation from all other above-ground static geometry: axis-aligned bounding boxes.
separation={};ignore=0
for k in z.meshes:
    tr=z.read(k)[z.read(k,'indices')].astype(float)
    exclusion=(tr[:,:,1].max(1)<.049)
    if k==G:exclusion[rock]=True
    x=tr[~exclusion]
    lo=x.min(1);hi=x.max(1)
    d=ln(np.maximum(np.maximum(low-hi,lo-high),0.))
    j=int(np.argmin(d));separation[k]={'distance_at_least_m':f(d[j]),'nearest_triangle':int(np.flatnonzero(~exclusion)[j])}
    assert d.min()>.04,(k,d.min(),x[j])
report=dict(candidate=T.name,source_sha256=checksum(S),sha256=checksum(T),position_only=True,translation_m=point(delta),from_center=centre,to_center=dest,raw_triangle_range=[6274,6306],vertices=len(indices_used),unchanged_scale=1.,vertex_translation_worst_error_m=float(np.max(abs(new-src-delta))),bottom_vertex_count=len(base),bottom_burial_under_native_m=point([-feet.max(),-feet.min()]),highest_above_garden_m=f(high[1]-.024),world_minimum=point(low+site),world_maximum=point(high+site),separation_bound_other_props=separation,routes=[])
for key in ['completeGate','completeGate--sprint','new-gate','new-gate--sprint','gate-walk','gate-fast']:
    if not (L/(key+'.csv')).is_file():continue
    name,q=get_trace(key)
    log=(L/(name+'.log')).read_text()
    assert 'out A02 living room round garden to storehouse' in log and 'return A02 living room round garden to storehouse' in log
    assert 'actual centered ferry spawn' in log and 'walked back to the original ferry' in log
    fields=re.search(r'^HARBOR_TERRACE (\d+)/(\d+) legs=(\d+) frames=(\d+) metres=([.\d]+).*longest_air=(\d+)',log,re.M)
    assert fields and fields[1]==fields[2] and len(q)==int(fields[4])+11*int(fields[3]) and fields[6]=='0'
    q=q-site
    store=np.array([-4.,.44,-6.6]);mid=int(np.argmin(ln(q-store)))
    assert ln(q[mid]-store)<.2
    legs=[]
    for direction,r in [('out',q[:mid+1]),('back',q[mid:])]:
        u=capsule_gap(r,src);w=capsule_gap(r,new)
        assert w.min()>.29
        z0=ln(r-[-1.10,.46,4.35]);assert z0.min()<.23
        legs.append(dict(direction=direction,frames=len(r),previous_penetrations=int((u<0.).sum()),previous_min_net_gap_m=f(min(u)),new_penetrations=int((w<0.).sum()),new_min_net_gap_m=f(w.min()),closest_foot=point(r[w.argmin()]+site),new_min_eye_m=f(min_eye(r,new).min()),distance_to_living_room_m=f(z0.min())))
    report['routes'].append(dict(name=key,travel=raw(q),closest_storehouse_m=f(ln(q[mid]-store)),legs=legs))
print(json.dumps(report,indent=1,ensure_ascii=False));(D/'KatoResidence_qc.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
