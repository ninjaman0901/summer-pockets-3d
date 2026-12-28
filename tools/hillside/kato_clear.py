#!/usr/bin/env python3
"""Optional inner masonry correction that leaves all collision, the outer envelope, and all house paths unchanged."""
from mesh_audit import *
from berm_fix import save,checksum
D=Path('/tmp/j_validation_draft');S=D/'KatoResidence.glb';T=D/'KatoResidence_wall.glb'
assert checksum(S)=='09ba7d28d420f1b415c74b794b943363adc9ad62c62e48524197ca5a9b52cccf'
m=GLB(S);k='Stonework';p=m.read(k);n=m.read(k,'NORMAL');i=m.read(k,'indices')
inside=np.unique(i[4072:5098]);core=np.unique(i[2901:2913]);core=core[p[core,2]<7.5]
assert inside.tolist()==list(range(7956,9918)) and len(core)==12
assert np.array_equal(np.flatnonzero(np.isin(i,inside).any(1)),np.arange(4072,5098))
# Align the outward-most keystones on the *inside* of the wall to the true collision envelope at z=7.425.
# Normalized nonuniform transformation keeps the visibly irregular contours and recesses of the 4 courses.
minimum=float(p[inside,2].min());depth=.56
p[inside,2]=7.425+(p[inside,2].astype(float)-minimum)*depth
p[core,2]=7.425+(7.425-minimum)*depth
n0=n[inside].astype(float);n0[:,2]/=depth;n[inside]=(n0/ln(n0)[:,None]).astype(n.dtype)
# The retaining wall and basin pinch the point below one existing lantern brim.
# Its upper cap and pedestal stay untouched; only the projecting lower lip changes.
center=np.array([3.65,5.65])
lip=(abs(ln(p[:,::2]-center)-.42)<.001)&(abs(p[:,1]-1.42)<.0001)
assert int(lip.sum())==18
p[lip,0]=3.65+(p[lip,0].astype(float)-3.65)*(.298/.42);p[lip,2]=5.65+(p[lip,2].astype(float)-5.65)*(.298/.42)
for face in range(6106,6118,2):
    ids=np.unique(i[face:face+2]);a,b,c=p[i[face]].astype(float);nx=np.cross(b-a,c-a);assert len(ids)==4
    n[ids]=nx/ln(nx)
save(m,{},T)
g=GLB(T);h=GLB(S)
for name in g.meshes:
    for attr in ['POSITION','NORMAL','COLOR_0','indices']:
        if name==k and attr in ('POSITION','NORMAL'):continue
        assert np.array_equal(g.read(name,attr),h.read(name,attr))
assert np.array_equal(g.read(k)[np.unique(i[6274:6307])],h.read(k)[np.unique(i[6274:6307])])
assert np.array_equal(g.read(k)[np.unique(i[2913:4072])],h.read(k)[np.unique(i[2913:4072])])
def gap(q,t):
    """Pairwise exact point-segment-to-triangle distance (vertical player axis) minus radius."""
    a,b,c=t.transpose(1,0,2);u=b-a;v=c-a;d=q-a;ab=u[:,0]*v[:,2]-v[:,0]*u[:,2]
    al=(d[:,0]*v[:,2]-d[:,2]*v[:,0])/np.where(abs(ab)>1.e-12,ab,1.);be=(d[:,2]*u[:,0]-d[:,0]*u[:,2])/np.where(abs(ab)>1.e-12,ab,1.)
    h=a[:,1]+al*u[:,1]+be*v[:,1]-q[:,1]
    inside=(al>=0.)&(be>=0.)&(al+be<=1.)&(h>=.29)&(h<=1.51)&(abs(ab)>1.e-12)
    dsq=np.minimum(tri_distance(q+[0,.29,0],t),tri_distance(q+[0,1.51,0],t))
    for e,w in [(a,u),(a,v),(b,c-b)]:
        x=(q-e)[:,::2];z=w[:,::2];t0=np.clip(dot(x,z)/dot(z,z).clip(1.e-22),0.,1.)
        off=e+w*t0[:,None]-q;off[:,1]-=np.clip(off[:,1],.29,1.51)
        dsq=np.minimum(dsq,dot(off,off))
    return np.sqrt(np.where(inside,0.,dsq))-.29
def sample(q,m,full=True):
    result={}
    for name in (list(m.meshes) if full else ['Stonework']):
        t=m.read(name)[m.read(name,'indices')].astype(float);low=t.min(1);high=t.max(1)
        # Floor/sole contacts are intentional, use all including above .095 m in the yard.
        mar=.5
        known=np.full(len(q),np.inf);nearest=np.full(len(q),-1,int)
        for start in range(0,len(q),32):
            points=q[start:start+32];west=points.min(0)-[mar,-.095,mar];east=points.max(0)+[mar,1.95,mar]
            kk=np.flatnonzero(((west<high)&(east>low)).all(1))
            if not len(kk):continue
            u,v=np.where(((high[kk,None,:]>points-[mar,-.095,mar])&(low[kk,None,:]<points+[mar,1.95,mar])).all(2))
            if not len(u):continue
            ids=kk[u];gs=gap(points[v],t[ids]);order=np.argsort(-gs)
            for j in order:
                pos=start+v[j]
                if gs[j]<known[pos]:known[pos]=gs[j];nearest[pos]=ids[j]
        if not np.isfinite(known).any():continue
        hits=np.flatnonzero(known<-.002);j=int(known.argmin())
        result[name]={'min_m':f(known[j]),'hits':len(hits),'worst_local':point(q[j]),'face':int(nearest[j]),'hit_sets':[]}
        if len(hits):
            for seg in np.split(hits,np.flatnonzero(np.diff(hits)>3)+1):
                result[name]['hit_sets'].append([len(seg),point(q[seg[0]]),point(q[seg[-1]]),int(nearest[seg].min()),int(nearest[seg].max())])
    return result
if __name__=='__main__':
    out={'candidate':T.name,'sha256':checksum(T),'source':checksum(S),'collision_unchanged':True,'outer_stone_faces_unchanged':True,'inner_lantern_lip_radius_from_to_m':[.42,.298],'front_face_min_z_before_m':f(minimum),'front_face_min_z_m':f(p[inside,2].min()),'checks':[]}
    for key in ['completeGate','completeGate--sprint']:
        _,q=get_trace(key);q=q-np.array(read('harbor_ridge_study')['site']);mid=ln(q-[-4.,.44,-6.6]).argmin()
        for label,line in [('out',q[:mid+1]),('back',q[mid:])]:
            mask=((line[:,0]<3.49)&(line[:,2]>4.3)&(line[:,1]<.12))|((line[:,0]<-5.81)&(line[:,2]>-3.55)&(line[:,1]<.12))
            x=line[mask];old=sample(x,h,False);new=sample(x,g)
            rec=dict(name=key,direction=label,samples=len(x),prior=old,candidate=new)
            print(key,label,len(x),{k0:row['hits']for k0,row in old.items()},new,flush=True)
            out['checks'].append(rec)
    (D/'KatoResidence_wall_qc.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(checksum(T))
