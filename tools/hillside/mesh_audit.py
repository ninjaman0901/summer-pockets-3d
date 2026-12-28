#!/usr/bin/env python3
"""No Godot and no writes to a project. Exact projected GLB triangles against observed frame paths.
Sampled eye clearance is evaluated against *specified static show meshes only*;
runtime-only MultiMeshes must still be checked separately by the integrator."""
from pathlib import Path
import numpy as np,re,json,os,sys,collections
P=Path.cwd();sys.path.insert(0,str(P/'tools'))
os.environ.setdefault('SEAWALL_FIELD_MODULE','/tmp/bwhillJ/sample.so')
from ground_sampler import GLB
from seawall_surface import Field,local
Q=Path(os.environ.get('J_ROOT',str(P/'proof/hillside'))); L=Q/'logs';V=P/'assets/village'; I=Path(os.environ.get('HILL_SOURCE',str(P.parent/'Summer-Pockets-3D-P1-BreathingIsland-Preview')))/'assets/village'
def read(k):return json.loads((V/(k+'.json')).read_text())
def f(a):return round(float(a),5)
def point(x):return np.asarray(x,float).round(5).tolist()
def ln(q):return np.linalg.norm(q,axis=-1)
def dot(a,b):return np.einsum('...i,...i->...',a,b)
def integral(p,mask):
    diff=ln(np.diff(p[:,::2],axis=0)); return f((diff*.5*(mask[1:].astype(int)+mask[:-1].astype(int))).sum())
def get_trace(*keys):
    for stem in keys:
        if not (L/(stem+'.csv')).is_file():continue
        t=(L/(stem+'.log')).read_text()
        if not re.search(r'^(?:J_HILL_\w+|HARBOR_TERRACE) [0-9]+/[0-9]+ ',t,re.M):continue
        assert not re.search('^(?:ERROR|FAIL|SCRIPT ERROR)',t,re.M),stem
        q=np.loadtxt(L/(stem+'.csv'),usecols=(0,1,2,3,4),converters={4:lambda token:int(token in ('true',b'true'))},delimiter=',',skiprows=1)
        assert len(q)>10 and np.diff(q[:,0]).min()==np.diff(q[:,0]).max()==1 and q[:,-1].min()==1.
        assert ln(np.diff(q[:,1:4],axis=0)).max()<.16
        return stem,q[:,1:4]
    raise ValueError('no completed trace: '+str(keys))
def positions(name,g,k):
    p=g.read(k)
    if name in ('CampusEntryGround','LowerPoolLane'):p=local(p)
    if name=='MountainTrail':p=p+[-150.,0,130.]
    if name=='FishingTrack':p=p+[-251.,0,-248.]
    if name=='KatoResidence':p=p+read('harbor_ridge_study')['site']
    return p
def tri_distance(p,tri):
    """Squared point-to-triangle distance: projection on face plus all edge tests."""
    a,b,c=tri.transpose(1,0,2)
    ab=b-a;ac=c-a;ap=p-a;n=np.cross(ab,ac);area2=dot(n,n).clip(1.e-22)
    u=dot(np.cross(ap,ac),n)/area2;v=dot(np.cross(ab,ap),n)/area2
    d=np.where((u>=0)&(v>=0)&(u+v<=1)&(area2>1.e-20),dot(ap,n)**2/area2,np.inf)
    for m,e in ((a,b-a),(b,c-b),(c,a-c)):
        z=p-m;w=np.clip(dot(z,e)/dot(e,e).clip(1.e-22),0.,1.);dd=z-w[:,None]*e;d=np.minimum(d,dot(dd,dd))
    return d
def static_test(q,parts,ticks=None):
    """The spheres lie inside the actual 0.29 m radius, 1.8 m high capsule."""
    # At eye height (1.65) the geometric cap radius is about .254m; use .075m for camera near plane.
    if ticks is None:ticks=np.arange(len(q))+44
    off=np.array([.59,.92,1.24,1.51,1.65]);rad=np.array([.235,.235,.235,.235,.075])
    pts=q[:,None,:]+np.stack([off*0,off,off*0],1)
    L=q.min(0)-[.36,-.31,.36];H=q.max(0)+[.36,2.,.36]
    # 3D voxels for coarse filtering; no culling by the visual normal.
    cube=np.floor(q/2.25).astype(int);sub={}
    for i,r in enumerate(cube):sub.setdefault(tuple(r),[]).append(i)
    sub={k:np.array(v)for k,v in sub.items()}
    batches={};labels=[];triangles=[]
    for name,permit in parts:
        path=(V/(name+'.glb'))
        g=GLB(path)
        for key in g.meshes:
            if name=='FishingTrack' and key=='Windbreak' and (V/'estuary_brush.json').exists():continue
            if key.endswith('-colonly') or permit is not None and key not in permit:continue
            v=positions(name,g,key)
            ix=g.read(key,'indices')
            t=v[ix].astype(float); mask=np.all((t.max(1)>L)&(t.min(1)<H),1);t=t[mask]
            if not len(t):continue
            triangles.append(t);labels.extend([name+'/'+key]*len(t))
    if not triangles:return {'tested_meshes':[]}
    t=np.vstack(triangles);lo=t.min(1);hi=t.max(1)
    lengths=np.full((len(q),len(rad)),np.inf);nearest=np.full(lengths.shape,-1,int)
    order=np.argsort(lo[:,0]); sortedlo=lo[order,0]
    for cell,ix in sub.items():
        b=pts[ix].reshape(-1,3);lb=b.min(0)-.302;ub=b.max(0)+.302
        cand=order[:np.searchsorted(sortedlo,ub[0],side='right')]
        cand=cand[(hi[cand,0]>=lb[0])&(hi[cand,2]>=lb[2])&(lo[cand,2]<=ub[2])&(hi[cand,1]>=lb[1])&(lo[cand,1]<=ub[1])]
        if not len(cand):continue
        # Exact distances only for AABBs intersecting a probe cube.
        ip,it=np.where(((hi[cand,None,:]+.30>=b)&(lo[cand,None,:]-.30<=b)).all(2))
        if not len(ip):continue
        tridx=cand[ip]; d=np.sqrt(tri_distance(b[it],t[tridx])); rank=np.argsort(-d)
        lengths[ix[it[rank]//len(rad)],it[rank]%len(rad)]=d[rank]
        nearest[ix[it[rank]//len(rad)],it[rank]%len(rad)]=tridx[rank]
    alerts=[]
    for tag,subset in [('body',np.arange(4)),('eye',np.array([4]))]:
        event=(lengths[:,subset]<rad[subset]).any(1)
        if not event.any():continue
        ii=np.where(event)[0];src=collections.Counter()
        for row in ii:
            for col in subset:
                if lengths[row,col]<rad[col]:src[labels[nearest[row,col]]]+=1
        for k,cnt in src.items():
            ix,col=np.where((lengths[:,subset]<rad[subset]))
            mask=np.array([labels[nearest[u,subset[v]]]==k for u,v in zip(ix,col)])
            h=ix[mask];v=subset[col[mask]];d=lengths[h,v];w=d.argmin()
            alerts.append(dict(kind=tag,mesh=k,frames=len(np.unique(h)),min_distance_m=f(d[w]),xyz=point(q[h[w]]),first_frame=int(ticks[h.min()]),last_frame=int(ticks[h.max()])))
    return dict(mesh_groups=len(set(labels)),nearby_triangles=len(t),samples=len(q),body_hits=int(np.any(lengths[:,:4]<rad[:4],axis=1).sum()),eye_hits=int((lengths[:,-1]<rad[-1]).sum()),details=alerts)
def addsurf(g,key,field):
    pts=g.read(key);tri=g.read(key,'indices')
    field.add(key,pts[tri])
def topcheck(field,q):
    y,ids=field(q,True);dy=q[:,1]-y;worst=np.argmax(abs(dy));return {'min_max_feet_minus_native_m':[f(dy.min()),f(dy.max())],'peak_at':point(q[worst]),'bad_over_12cm':int((abs(dy)>.12).sum()),'groups':{field.n[int(i)]:int((ids==i).sum()) for i in np.unique(ids)}}
def old_skin(q):
    rows={}
    for tag,base in [('I',I),('J',V)]:
        g=GLB(base/'AnimeTerrainDressing.glb'); field=Field(base,''); addsurf(g,'GrassTerrain',field)
        y,ids=field(q,True); ref=Field(base,'ground MountainTrail'); native=ref(q);diff=y-native
        rows[tag]={'projected_frames':int((ids!=0).sum()),'old_eye_buried_xz_m':integral(q,diff>1.65),'eye_buried_frames':int((diff>1.65).sum()),'worst_m':f(max(diff.max(),0.)),'worst_xyz':point(q[diff.argmax()]) if diff.max()>0 else None}
    return rows
def raw(q):return {'frames':len(q),'xyz_m':f(ln(np.diff(q,axis=0)).sum()),'xz_m':f(ln(np.diff(q[:,::2],axis=0)).sum()),'max_tick_m':f(ln(np.diff(q,axis=0)).max()),'first_last_gap_m':f(ln(q[0]-q[-1]))}
def metadata():
    r=read('harbor_ridge_study');g=GLB(V/'HarborRidgeStudy.glb');v=g.read('RidgeMantle-col');ids=np.unique(g.read('RidgeMantle-col','indices'));v=v[ids];p=Field(V,'ground'); highest=v[v[:,1].argmax()];p0=np.array(r['peak_new']);box=r['plate_xz']
    with np.load(P/'proof/continuity/grass-saddle/grade.npz') as old:
        X,Z=old['X'],old['Z']; area=np.outer(np.gradient(X),np.gradient(Z));x,z=np.meshgrid(X,Z,indexing='ij')
        skin=np.full_like(old['skin'],-999.);skin[X.searchsorted(v[:,0]),Z.searchsorted(v[:,2])]=v[:,1]
        base=old['base'];bed=np.maximum(base,skin);i,j=np.unravel_index(bed.argmax(),bed.shape)
        measured=dict(peak_new=point(highest),composite_peak_in_survey_grid=[f(X[i]),f(bed[i,j]),f(Z[j])],plate_aabb_area_m2=f((box[1]-box[0])*(box[3]-box[2])),earth_raised_m2=f(np.sum(area*(skin>base+.0008))),earth_added_m3=f(np.sum(area*(bed-base))),new_high_ground={str(k):f(np.sum(area*(bed>=k))) for k in (10,15,18,20,25,35,45)})
        return dict(metadata_peak=r['peak_new'],nearby_indexed_vertex_xz_m=f(ln(v[:,::2]-p0[::2]).min()),native_y_at_metadata_peak=f(p(p0)),measured=measured)
if __name__=='__main__':
    out={'ridge_meta':metadata(),'traces':[]}
    print('ridge',out['ridge_meta'])
    sh=Field(V,'ground CampusEntryGround SchoolBanks');inland=Field(V,'ground MountainTrail');addsurf(GLB(V/'KamomeCove.glb'),'KamomeSolids-colonly',inland)
    west=Field(V,'ground HarborRidgeStudy')
    # New terrain only on these traverses. Cave/ship are deliberately excluded from upward projection.
    for keys in [('new-school','street-walk'),('new-soil','trial-soil'),('new-ridge','trial-ridge'),('new-shoulders','trial-shoulders'),('new-link','trial-link'),('new-cape','rerun-cape'),('new-east','rerun-east'),('completeGate','gateOne'),('completeGate--branches','gateTwo')]:
        name,q=get_trace(*keys)
        r={'trace':name,'all':raw(q)};p=q;tick=np.loadtxt(L/(name+'.csv'),usecols=0,delimiter=',',skiprows=1).astype(int)
        if 'school' in keys[0]:
            r['native']=topcheck(sh,q)
            parts=[('HillsideJoinery',None),('HillsideStone',None),('BankRail',None),('LowerPoolLane',None),('SchoolApproach',None),('FishingTrack',None),('SettlementSupport',None)]
        elif 'Gate' in keys[0]:
            patio='branches' not in keys[0];mask=(q[:,0]<-88)&(q[:,2]<-9);p=q[mask];tick=tick[mask]
            r['gate_distance_m']=f(ln(q-np.array(read('harbor_ridge_study')['gate'])).min())
            if not patio:r['native']=topcheck(west,p)
            parts=[('GateNeighbors',None),('KatoResidence',None),('PortHillsideAlleys',None),('AnimeTerrainDressing',None)]
        elif 'cape' in keys[0] or 'east' in keys[0]:
            r['native']=topcheck(inland,q)
            parts=[('CapeWorks',None),('CapeForest',None)]
        else:
            r['native']=topcheck(inland,q)
            r['legacy_skin']=old_skin(q)
            parts=[('AnimeTerrainDressing',None),('KamomeCove',None),('MountainTrail',['WornStone','WoodlandFringe'])]
        r['static']=static_test(p,parts,tick)
        print(name,r,flush=True)
        out['traces'].append(r)
    Path('/tmp/j_validation_draft/mesh.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
