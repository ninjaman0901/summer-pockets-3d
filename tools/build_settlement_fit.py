"""Geometric repair pass from the post-reservoir, pre-site snapshots.
Author-controlled offsets are model-space only. No direct anime dimensions.
Neither legacy edit scripts nor glTF exporters are called.
"""
from island_floors import *
def school():
    m=model('B03_School')
    for key in ['B03Paving','HillsideLimits-colonly']:
        v=m.read(key)
        mask=(abs(v[:,1]+.147)<.0001)&np.isin(np.round(v[:,0].astype(float),3),[-40.6,-14.19])&np.isin(np.round(v[:,2].astype(float),3),[-25.4,5.204])
        assert mask.sum()==12,(key,mask.sum());v[mask,1]=-.517
    for key in ['B03Wood','HillsideLimits-colonly']:
        v=m.read(key)
        mask=((abs(v[:,1]-.029)<1e-5)|(abs(v[:,1]-.036)<1e-5))&(v[:,0]>5.05)&(v[:,0]<12.27)
        assert mask.sum()==120,(key,mask.sum());v[mask,1]=-.012
    finish(m,['B03Paving','B03Wood','HillsideLimits-colonly'])
    hill=model('SchoolBanks')
    key='SchoolEastBank-col';v=hill.read(key)
    h=next(h for h in rows(Field(A)) if h.id=='Sc25')
    d=sm(1.65,.30,distance(v[:,::2],h))*(v[:,1]-(h.o[1]-.042)).clip(0,.43)
    print('SC25 pinch',sum(d>.00001),round(d.max(),3))
    v[:,1]-=d
    x,y,z=v.T
    current=Field(A)
    fac=sm(2.61,.87,abs(x+243.4))*((z>-259.18)&(z<-257.48))
    t=np.clip((z+259.19)/1.72,0,1)
    left=current(np.stack([x,np.full_like(x,-259.19)],1))
    right=current(np.stack([x,np.full_like(x,-257.47)],1))
    y+=fac*(left+(right-left)*t-y)
    finish(hill,[key])
    field=field_for_stage()
    ham=model('SchoolApproach')
    key='HamStones';v=ham.read(key);ix=ham.read(key,'indices')
    tri=v[ix][:,:,::2].copy()
    sections=ast.parse((P/'tools/build_school_approach.py').read_text())
    cross=sum([ast.literal_eval(t.iter) for t in sections.body if isinstance(t,ast.For) and 'ham.path(' in ast.unparse(t) and isinstance(t.iter,ast.List)],[])
    assert len(cross)==11
    metrics=[]
    pond=Field(A,'');ground=model('ground')
    pond.add('Pond1',ground.read('Pond1')[ground.read('Pond1','indices')])
    homes=list(rows(field))
    for i,(a,b,w) in enumerate(cross):
        n=int(ceil(dist(a,b)/.49))
        u,z=np.subtract(b,a)
        norm=np.array([-z,u])/dist(a,b)
        gaps=np.array([-w/2,-w/2+.106,-w/2+.17,w/2-.13,w/2])
        mark=(np.linspace(a,b,n+1)[:,None,:]+gaps[None,:,None]*norm).reshape(-1,2)
        d=np.abs(tri[:,0]-mark[0]).max(1)
        first=int(np.argmin(d));assert d[first]<.0001
        section=ix[first:first+n*8];ids=np.unique(section.ravel())
        assert len(ids)==n*16 and np.linalg.norm(v[section[-1,-1],::2]-mark[-1])<.25
        p=v[ids].copy();x,z=p[:,0],p[:,2]
        if i==0:x+=.38*sm(-248,-250.6,z)*sm(-257,-254.5,z)
        if i==3:x-=1.35*sm(-227,-222.13,x)
        if i==6:x-=1.02*sm(-229.9,-231.38,z)*sm(-240,-236,z)
        if i==8:
            z+=.16*sm(-286,-282.2,x)*sm(-277,-280,x)
            x+=6.71*sm(-306.,-320.4,x)
        if i==9:x+=.32*sm(-243,-246.6,z)*sm(-252,-249.2,z)
        if i==10:
            z+=.35*sm(-297,-294,x)*sm(-287,-290,x)
            x+=4.91*sm(-309.,-320.28,x)
        p[:,1]=field(p)+(.049 if i<5 else .077)
        v[ids]=p
        dry=(field(p)-pond(p)).min()
        sep=min(distance(p[:,::2],h).min() for h in homes)
        print('school lane',i,'dry',round(dry,3),'clearance',round(sep,3))
        assert sep>.049 and dry>.06
        pi=p.reshape(-1,16,3)
        u=np.array(a)
        c=p[:,::2]
        seg=np.subtract(b,a)/dist(a,b)
        f=np.round((mark[0]-a)@seg,3)
        # Each section has four strips. Average its outer pairs, not the
        # bevel-heavy interior, for optional native sample waypoints.
        edge=v[section].reshape(n,-1,3)
        course=[]
        for cell in edge:
            proj=cell[:,::2]@seg
            sel=(abs(proj-proj.min())<.015)
            along=cell[sel][:,::2]@norm
            pt=np.mean(cell[sel][[along.argmin(),along.argmax()]],0)
            pt[1]=field(pt)
            course.append(pt)
        cell=edge[-1];proj=cell[:,::2]@seg;sel=(abs(proj-proj.max())<.015)
        along=cell[sel][:,::2]@norm
        pt=np.mean(cell[sel][[along.argmin(),along.argmax()]],0)
        pt[1]=field(pt)
        course.append(pt)
        metrics.append({'i':i,'gap':round(float(sep),4),'dry':round(float(dry),4),'points':np.round(np.array(course).astype(float),4).tolist()})
    dump(DST/'school_alleys.json',metrics)
    finish(ham,[key])
def shop():
    m=model('LittleShop')
    footprints=getsrc('little_shop')
    refs=footprints['footprints_xz']
    def pale(q):
        org=np.array([10.998,-.785])
        u=(q-org)@transform(9)+org
        u[:,0]-=.54*np.maximum(u[:,0]-11.9,0)
        return (u-org)@transform(-9)+org
    def ivy(q):
        old=np.array([7.65,7.48]);pivot=np.array([7.6,6.836])
        u=(q-old)@transform(-28)+pivot
        u[:,1]-=.54*np.maximum(u[:,1]-9.32,0)
        return (u-pivot)@transform(28)+old
    for k,i,j in [('ShopStone',96,288),('ShopStructure-colonly',312,480),('ShopPlaster',174,282),('ShopWood',9888,10248),('ShopTiles',3158,9484),('ShopMetal',6040,6292),('ShopWindows',1968,1992)]:
        v=m.read(k)[i:j];v[:,::2]=pale(v[:,::2])
    for k,i,j in [('ShopStone',288,336),('ShopStructure-colonly',480,552),('ShopPlaster',282,384),('ShopWood',10248,34386),('ShopTiles',9484,12514),('ShopMetal',6292,6796),('ShopIvy',0,122616)]:
        v=m.read(k)[i:j];v[:,::2]=ivy(v[:,::2])
    refs['ivy_wing']=ivy(np.array(refs['ivy_wing'])).tolist()
    for k,i,j in [('ShopStone',384,408),('ShopStructure-colonly',648,672)]:
        v=m.read(k)[i:j];v[np.isclose(v[:,1],-.229,atol=.001),1]=-.86
    for k,i,j in [('ShopWood',43986,44946),('ShopTiles',22948,26176)]:
        v=m.read(k)[i:j];v[:,2]-=.16*np.minimum(v[:,2]+17.36,0.)
    finish(m,['ShopStone','ShopStructure-colonly','ShopPlaster','ShopWood','ShopTiles','ShopMetal','ShopIvy','ShopWindows'])
    dump(DST/'little_shop.json',footprints)
    m=model('LaneWharf')
    lane=getsrc('lane_settlement');wing=lane['lots'][16];assert abs(wing['x']+554.794)<.001
    wing.update(x=-554.714,z=-323.056)
    dump(DST/'lane_settlement.json',lane)
    patch={}
    for k,i,j in [('WharfStone',72,96),('WharfBounds-colonly',2088,2136),('WharfHomes',90,120),('WharfWood',4056,5064),('WharfGlass',288,360),('WharfTiles',960,1104)]:
        v=m.read(k);v[i:j]+=[.08,.28,2.52]
        patch[m.meshes[k]['attributes']['POSITION']]=v
    plants=getsrc('lane_plants')
    plants['shrubs']=[row for row in plants['shrubs'] if min(hypot(x-row[0],-320.74-row[2]) for x in (-610.4082,-609.3587))>.014]
    assert len(getsrc('lane_plants')['shrubs'])-len(plants['shrubs'])==2
    dump(DST/'lane_plants.json',plants)
    for k,i,j in [('WharfStone',2016,2304),('WharfBounds-colonly',2640,2712)]:
        ix=m.read(k,'indices')
        test=(ix>=i)&(ix<j)
        assert np.all(test.any(1)==test.all(1))
        patch[m.meshes[k]['indices']]=ix[~test.all(1)].reshape(-1,1)
    save(m,patch,DST/'LaneWharf.glb')
    m=model('LaneHamlet')
    for k in ('HamStones','HamBounds-colonly'):
        v=m.read(k)[792:864];assert abs(v[:,0].max()+565.877)<.001
        v[:,0]=-565.877+.815*(v[:,0]+565.877)
    finish(m,['HamStones','HamBounds-colonly'])
    print('shop wing and eaves, seafront entry #0 and wing #16, La05')
def headland():
    m=model('CapeShrineHall')
    for k in ['Stonework','CapeShrineSolids-colonly']:
        p=m.read(k)
        mask=(np.abs(np.abs(p[:,0]+6.15)-.16)<.0001)&(np.abs(np.abs(p[:,2]+6.5)-2.)<.0001)&(np.abs(p[:,1]+.15)<.0001)
        print('west rear shrine sill',k,mask.sum())
        assert mask.sum()==12,(k,mask.sum())
        p[mask,1]=-.4
    for k in ['Stonework','TimberWood','CapeShrineSolids-colonly']:
        v=m.read(k)
        def sink(x,z,y,rx,rz,drop):
            q=(abs(abs(v[:,0]-x)-rx)<1e-4)&(abs(abs(v[:,2]-z)-rz)<1e-4)&(abs(v[:,1]-y)<1e-4)
            assert q.sum()==12,(k,q.sum(),x,z)
            v[q,1]-=drop
        if k!='TimberWood':
            for x in (-2.35,2.35):
                for z,y,drop in [(2.8,-.75,.40),(6.2,-2.35,.63),(9.6,-4.05,.76)]:sink(x,z,y,.43,.43,drop)
        if k!='Stonework':
            for z in [-8.2,-6.70]:sink(-4.85,z,0.,.045,.045,.2)
    finish(m,['Stonework','TimberWood','CapeShrineSolids-colonly'])
    m=model('B04_Homes')
    for k in ['Porch','PorchHull-colonly']:
        p=m.read(k)
        mask=(np.minimum(abs(p[:,0]+12.22),abs(p[:,0]+5.78))<.09)&(abs(p[:,2]-3.16)<.08)&(abs(p[:,1]-.48)<.001)
        assert mask.sum()==24,(k,mask.sum())
        p[mask,1]=-.024
    finish(m,['Porch','PorchHull-colonly'])
    source=np.load(SRC/'mountain_heights.npz.b')
    def settle(x,y,z):
        distance=np.hypot(np.maximum(np.maximum(-110.85-x,x+102.55),0),np.maximum(np.maximum(131.75-z,z-139.85),0))
        return y+sm(4.85,.62,distance)*(np.clip(y,34.9,35.91)-y)
    m=model('MountainTrail');k='MountainEarth-col';v=m.read(k)
    y0=v[:,1].copy();v[:,1]=settle(v[:,0]-150,v[:,1],v[:,2]+130)
    print('base h',min(v[:,1]-y0),max(v[:,1]-y0))
    finish(m,[k])
    new=dict(source)
    x,z,r=new['extent'];a=new['raised']
    ii,jj=np.indices(a.shape)
    new['raised']=settle(x+ii*r,a,z+jj*r).astype(a.dtype)
    np.savez_compressed(DST/'mountain_heights.npz',**new)
if __name__=='__main__':
    shop();school();headland()
