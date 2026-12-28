"""Final corner dress. Do not rebuild SchoolBanks/shore unless starting after
the settlement stage. Only the independent preview receives these exports."""
from audit_natural_sites import *
import sys
OUT=DST.parent/'terrace'
OUT.mkdir(exist_ok=True)
def regrade():
    current=Field(A,TERRAIN)
    routes();households(current)
    readings={b.key:b for b in all_lots}
    for name,mk,targets in [('ground','IslandGround-col',['Hm48']),('SchoolBanks','SchoolEastBank-col',['Sc23','Sc24']),('CampusEntryGround','GateRoad-col',['Lo12']),('LaneGrade','LaneSoil-col',['La15'])]:
        if name=='CampusEntryGround':
            path=SRC/(name+'.glb.b')
            if not path.exists():shutil.copyfile(A/(name+'.glb'),path)
        else:path=DST/(name+'.glb')
        m=GLB(path)
        v=m.read(mk)
        p=local(v) if name=='CampusEntryGround' else v
        for tag in targets:
            h=readings[tag]
            old=p[:,1].copy()
            if tag=='La15':
                q=(p[:,::2]-xz(h.door))@h.ax.T
                s=sm(1.54,.41,abs(q[:,0]))*sm(1.105,.409,abs(q[:,1]-1.15))
                rise=h.door[1]-.139+.12*q[:,0]+.21*(q[:,1]-1.15)
                fill=s*np.clip(rise-p[:,1],-.318,.237)*sm(.42,.87,q[:,1])
                p[:,1]+=fill
            else:
                near=distance(p[:,::2],h)
                reach,border,sink=(1.78,.90,.036) if tag!='Hm48' else (2.,1.38,.014)
                if tag=='Lo12':reach=1.34;border=.43
                p[:,1]-=sm(reach,border,near)*np.clip(p[:,1]-(h.vertical[1]-sink),0.,.48)
            changes=(p[:,1]-old)
            print(tag,mk, np.count_nonzero(abs(changes)>.0001),changes.min(),changes.max())
        if name=='ground':
            # Old red-shutter shed: the hillside entered the roof and
            # dropped 1.6 m right at its face. Grade the earth between the
            # lower field path and a new load-in apron; leave Kato rise alone.
            x,y,z=v.T
            mask=(x>=-36)&(x<=-29)&(z>=20)&(z<=30)
            az=[20.,21.,22.,23.,24.,25.,26.,27.,28.,29.,30.]
            ax=[-32.8,-32.7,-32.56,-32.41,-32.26,-32.19,-32.41,-32.73,-33.23,-33.54,-33.4]
            grade=[9.42,8.234,8.21,8.203,7.894,7.31,6.71,6.056,5.434,4.98,4.688]
            distance0=abs(x-np.interp(z,az,ax))
            reach=np.interp(z,az,[2.87,2.84,2.81,2.72,2.10,1.78,1.75,1.75,1.71,1.71,1.35])
            y+=mask*sm(reach+1.36,reach,distance0)*(np.interp(z,az,grade)-y)
        if name=='CampusEntryGround':
            adj=abs(p[:,1]-old)>.00001
            v[adj,1]=p[adj,1]-26.4
        remesh(m,mk)
        save(m,{m.meshes[mk]['attributes']['POSITION']:v},OUT/(name+'.glb'))
def ridge_width():
    obj=GLB(DST/'MountainTrail.glb');k='MountainEarth-col'
    pos=obj.read(k)+[-150,0,130]
    mdata=get(A,'mountain_route')
    path=np.array(mdata['centerline']);s=np.asarray(mdata['stations_m'])
    v=pos[:,::2];d=np.full(len(v),np.inf);u=np.zeros(len(v))
    # Bins select nearby segments; use projection to their true interiors,
    # not just the nearest sampled station. Keep existing grade and routes.
    for j in range(0,len(path)-1,15):
        segment=path[j:j+16,::2]
        a=segment.min(0)-2.98;b=segment.max(0)+2.98
        ids=np.where(((v>=a)&(v<=b)).all(1))[0];w=v[ids,None,:]-segment[None,:-1,:]
        c=np.diff(segment,axis=0)
        alpha=np.clip(np.sum(w*c,2)/np.maximum(np.sum(c*c,1),1.e-9),0,1)
        metric=np.linalg.norm(w-alpha[:,:,None]*c,axis=-1)
        idx=metric.argmin(1);f=np.arange(len(ids))
        best=metric[f,idx];change=best<d[ids]
        d[ids[change]]=best[change]
        u[ids[change]]=(s[j+idx]+np.diff(s)[j+idx]*alpha[f,idx])[change]
    w=.667+.054*np.cos(.37*u)+.041*np.sin(.83*u)+.022*np.cos(1.13*u)
    w+=.171*np.exp(-((u-61)/3.5)**2)+.174*np.exp(-((u-112)/4.)**2)
    edge=.071*np.sin(v[:,0]*2.13+v[:,1]*1.37)+.034*np.cos(v[:,0]*4.8-v[:,1]*3.1)
    grass=.5+.27*np.sin(.73*v[:,0]+.57*v[:,1])+.23*np.cos(.32*v[:,0]-.77*v[:,1])
    tint=obj.read(k,'COLOR_0')
    mood=sm(2.95,1.79,d)*sm(0.,4.,u)*sm(203.,193.,u)
    region=sm(w-.193,w+.205,d+edge)
    floor=np.array([.084,.169,.063])+grass[:,None]*[.064,.109,.035]
    earth=np.array([.334,.251,.145])+grass[:,None]*[.114,.129,.078]
    new=(1.-region[:,None])*(.58*tint+.42*earth)+region[:,None]*floor
    tint[:]=tint*(1.-mood[:,None])+new*mood[:,None]
    g='WornStone';points=obj.read(g)+[-150.,0,130.]
    close=abs(points[:,0]+106.7)<9.
    assert not (close&(abs(points[:,2]-135.8)<9.)).any()
    # Existing flat fieldstone steps are 8- and 7-sided with 17 or 15
    # distinct vertices respectively. Blender split normals on these assets.
    ix=obj.read(g,'indices')
    verts,codes=np.unique(points.round(5),axis=0,return_inverse=True)
    tri=codes[ix]
    root=np.arange(len(verts))
    for _ in range(30):
        low=root[tri].min(1)
        if (root[tri]==low[:,None]).all():break
        for col in range(3):np.minimum.at(root,tri[:,col],low)
        root=root[root]
    root=root[root]
    assert (root[tri].min(1)==root[tri].max(1)).all()
    cnts=np.bincount(root)
    # Preserve larger creek rocks around the lower woodland entrance.
    clusters=np.flatnonzero(cnts>=15)
    pts=np.stack([verts[root==j].mean(0) for j in clusters])
    close=(np.linalg.norm(pts[:,None,::2]-path[None,:,::2],axis=2).min(1)<=1.65)
    gate=np.isin(root[tri[:,0]],clusters[close])
    print('field stones removed',len(np.unique(root[tri[gate,0]])),'faces',gate.sum(),'natural travel',int((mood>.01).sum()),'profile range',w.min()*2,w.max()*2)
    assert 27<=len(np.unique(root[tri[gate,0]]))<=61
    save(obj,{obj.meshes[g]['indices']:ix[~gate].reshape(-1,1),obj.meshes[k]['attributes']['COLOR_0']:tint},OUT/'MountainTrail.glb')
    mdata['walk_wash']={'width_nominal':1.334,'narrowing':'bare earth in vertex colours; unchanged terrain, general clearance and old station domain','radius_noise_m':[.054,.041,.022]}
    dump(OUT/'mountain_route.json',mdata)
def publish_local():
    for x in OUT.iterdir():
        assert x.name in ['MountainTrail.glb','mountain_route.json','CampusEntryGround.glb','SchoolBanks.glb','LaneGrade.glb','ground.glb']
        if x.read_bytes()!=(A/x.name).read_bytes():shutil.copyfile(x,A/x.name)
if __name__=='__main__':
    if '--apply' in sys.argv:publish_local()
    else: regrade();ridge_width()
