"""Check the ten original harbour lots against the native triangulated ground.
No gravity assumptions. Each straight footprint edge is tested at every
crossing of an X/Z grid line and either diagonal; a linear segment reaches
its extreme at one of these endpoints. Corner support is checked separately.
"""
import json,math,numpy as np
from pathlib import Path
from ground_sampler import GLB,grid,sample_field,XS,ZS


def edges(mid,half,lo,hi):
    x,z,yaw=mid
    co,si=round(math.cos(math.radians(yaw))),round(math.sin(math.radians(yaw)))
    loop=np.array([[x+a*co+b*si,z+b*co-a*si] for a,b in [(-half,lo),(-half,hi),(half,hi),(half,lo)]])
    out=[]
    for a,b in zip(loop,np.roll(loop,1,axis=0)):
        for line in ([1,0],[0,1],[1,1],[1,-1]):
            c,d=a@line,b@line
            if abs(d-c)<1e-10:continue
            out.extend(a+(b-a)*((k-c)/(d-c)) for k in range(math.ceil(min(c,d)),math.floor(max(c,d))+1))
        out.append(a)
    return np.array(out)


def check(base,compare=None):
    base=Path(base)
    g=GLB(base/'ground.glb')
    h=grid(g.read('IslandGround-col'))
    oldg=GLB(Path(compare)/'ground.glb') if compare else None
    lots=json.loads((base/'harbor.json').read_text())['lots']
    def cuts(m,log):
        caps=[]
        for site in lots:
            x,y,z=site['p']
            foot=x,z,site['yaw']
            lip=edges(foot,2.75,-2.39,2.01)
            sill=edges(foot,2.783,-2.432,2.062)
            q=sample_field(m,XS,ZS,*lip.T)-y
            w=sample_field(m,XS,ZS,*sill.T)-y
            if log:print('PAD',site['id'],(x,z),'low=%.5f high=%.5f sill=%.5f'%(q.min(),q.max(),w.max()))
            caps.append([q.min(),q.max(),w.max()])
        return np.array(caps)
    caps=cuts(h,True)
    print('PAD EXTREMES foundation %.5f...%.5f; window envelope %.5f'%(caps[:,0].min(),caps[:,1].max(),caps[:,2].max()))
    assert caps[:,0].min()>-1 and caps[:,1].max()<.14 and caps[:,2].max()<.16
    niche=GLB(base/'Seawall.glb').read('Masonry_Niche-col')
    assert np.max(niche[:,0]+niche[:,2]) < -.4869
    if oldg:
        old_h=grid(oldg.read('IslandGround-col'))
        old_caps=cuts(old_h,False)
        print('PAD PRIOR foundation max=%.5f; window envelope %.5f'%(old_caps[:,1].max(),old_caps[:,2].max()))
        for k in g.meshes:
            if k=='IslandGround-col':continue
            if k in ('HarborLane0','HarborLane1','HeadlandFootpath','ForestPass'):
                # Only these four visible ribbons may be refined at a
                # terrain crease. Original samples remain exact, and the
                # signed as well as absolute projected area is preserved.
                for attr in ('POSITION','NORMAL','COLOR_0'):
                    src=oldg.read(k,attr)
                    assert np.array_equal(g.read(k,attr)[:len(src)],src),k
                def area(obj):
                    a,b,c=obj.read(k)[obj.read(k,'indices')].astype(float).transpose(1,0,2)
                    value=.5*np.cross(b-a,c-a)[:,1]
                    return np.array([value.sum(),abs(value).sum()])
                assert np.max(np.abs(area(g)-area(oldg)))<.00025,k
            else:
                for attr in ('POSITION','indices'):
                    assert np.array_equal(g.read(k,attr),oldg.read(k,attr)),k
        # Among ring triangles touching the niche, none may protrude over
        # the straight cut toward the house. Clipped support is the old
        # triangulation itself wherever the ribbon passes through this tile.
        road=g.read('IslandRingRoad')
        cells=road[g.read('IslandRingRoad','indices')]
        u=cells[:,:,0]
        v=cells[:,:,2]
        box=(u.max(1)>=5.)&(u.min(1)<=7.)&(v.max(1)>=-7.)&(v.min(1)<=-5.)
        reach=(u[box]+v[box]).max()
        assert reach<-.488
        print('PAD all original vertices retained; ring vertices and indices unchanged; nearest road half-plane %.5f, uphill of fitted corner cut -0.487'%reach)
    print('PAD OK: ten lots kept; the entire timber base top and sill envelopes clear the native terrain')


if __name__=='__main__':
    import sys
    check('assets/village',Path(sys.argv[1])/'assets/village' if len(sys.argv)>1 else None)
