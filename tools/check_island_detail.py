"""Explicit scope and geometry assertions for a protected parent preview.
In the child only: python3 -B tools/check_island_detail.py /path/to/SchoolPoolGrade-Preview
Run separately from the in-engine walking checks; none of these rays move the player.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from detail_io import Mesh

def top_at(tris,pts):
    x,y,z=tris.transpose(2,0,1)
    det=(x[:,0]-x[:,2])*(z[:,1]-z[:,2])-(x[:,1]-x[:,2])*(z[:,0]-z[:,2])
    good=np.nonzero(abs(det)>1e-6)[0]
    x,y,z,det=x[good],y[good],z[good],det[good]
    def height(pt):
        a=((pt[0]-x[:,2])*(z[:,1]-z[:,2])-(pt[1]-z[:,2])*(x[:,1]-x[:,2]))/det
        b=((pt[1]-z[:,2])*(x[:,0]-x[:,2])-(pt[0]-x[:,2])*(z[:,0]-z[:,2]))/det
        use=(a>=-1e-5)&(b>=-1e-5)&(a+b<=1.00001)
        if not np.any(use):return np.nan
        return (a*y[:,0]+b*y[:,1]+(1.-a-b)*y[:,2])[use].max()
    return np.asarray([height(p) for p in pts])
def same(A,B,g):
    for f in ('POSITION','NORMAL','COLOR_0','indices'):
        assert np.array_equal(A.get(g,f),B.get(g,f)),(g,f)
def test(src,dst):
    a=src/'assets'/'village';b=dst/'assets'/'village'
    assert src.resolve()!=dst.resolve()
    all_assets=[p for p in (src/'assets').rglob('*') if p.is_file() and not p.name.endswith('.import')]
    diff=[]
    for p in all_assets:
        q=dst/p.relative_to(src)
        assert q.is_file()
        if p.read_bytes()!=q.read_bytes():diff.append(q.name)
    assert sorted(diff)==['B03_School.glb','LaneUpper.glb','LittleShop.glb'],diff
    print('AUTHORED ASSETS unchanged:',len(all_assets)-len(diff),'changed:',sorted(diff))
    bl='B03_School.glb'
    orig=Mesh(a/bl,True);m=Mesh(b/bl)
    for g in ('B03Fencing','SchoolSashGlass','SchoolSashTimber','OutlookSill-colonly','B03Paving'):
        same(orig,m,g)
    print('PRESERVED pool paving, mesh fence, both sash batches and safety sill')
    xz=[(x,z) for x in np.arange(-20.678,-9.79,.157) for z in np.arange(-5.312,-.963,.113)]
    def roof(g):
        t=m.triangles(g)
        return t[(t[:,:,1].min(1)>4.015)&(t[:,:,1].max(1)<4.72)&(t[:,:,2].min(1)>-5.44)]
    top=top_at(roof('RoofWalk-colonly'),xz)
    assert np.isfinite(top).all() and top.min()>4.188 and top.max()<4.706,(np.isfinite(top).sum(),len(xz))
    assert np.max(abs(np.diff(top.reshape(len(np.unique(np.asarray(xz)[:,0])),-1),axis=1)))<.05
    print('LINK',len(top),'supported walk-sheet samples, Y %.4f..%.4f m'%(top.min(),top.max()))
    for g in ('B03Plaster','HillsideLimits-colonly'):
        x,y,z=m.get(g).T
        feet=(x<-9.4)&(x>-22.43)&(z>-10.66)&(z<-.93)&(abs(y+.034)<.00003)
        assert feet.sum()>=144,(g,feet.sum())
        print('REAR LINK',g,'low corners',int(feet.sum()),'Y',float(y[feet].max()))
    bl='LittleShop.glb'
    orig=Mesh(a/bl,True);m=Mesh(b/bl)
    g='ShopStructure-colonly'
    for attr in ('indices','NORMAL','COLOR_0'):
        assert np.array_equal(orig.get(g,attr),m.get(g,attr))
    delta=m.get(g)-orig.get(g)
    sel=(abs(delta)>.00001).any(1)
    assert sel.sum()==24 and np.allclose(delta[sel],[-.302,0.,-.473],atol=1e-6)
    assert np.allclose(m.get(g)[sel].mean(0),[4.968,1.092,1.217],atol=1e-5)
    for g in ('Capsules','CapsuleClear','ShopSigns'):
        same(orig,m,g)
    print('PRESERVED footprint, signs, machines and all collisions except one refitted post (24 vertices)')
    import shop_orientation as so
    current=m.get('ShopMetal').astype('f8')
    prior=orig.get('ShopMetal').astype('f8')
    approach=Mesh(b/'ShopRoute.glb').get('ShopUtilities').astype('f8')
    def nearest(v,p):return np.linalg.norm(v-p,axis=1).min()
    for i in (-1,1):
        x,z=so.transform((6.2+i*.512,-.67),so.BALC_YAW,dst=so.BALC_ORIGIN)
        p=(x,7.561,z)
        assert nearest(prior,p)<.02 and nearest(current,p)>.25
        x,z=so.transform((1.04+i*.512,1.51),so.BALC_YAW,dst=so.BALC_ORIGIN)
        assert nearest(current,(x,5.686,z))<.021
        assert nearest(current,(2.64,6.244,.55-i*.512))<.021
    for dx in (-.29,.03,.386):
        p=(-1.45+dx,6.96,-14.62);q=(-1.45+dx,6.96,-14.2)
        assert nearest(current,p)<.014 and nearest(current,q)<.014
        assert nearest(approach,so.world(p))<.014 and nearest(prior,p)>.3
    print("LINES both broken ends gone, two true veranda returns and three roadway connections meet")
    bl='LaneUpper.glb'
    orig=Mesh(a/bl,True);m=Mesh(b/bl)
    for g in [n for n in m.m if n.endswith('colonly')]:
        if g!='HillsideLimits-colonly':same(orig,m,g);continue
        a0,b0=orig.get(g),m.get(g)
        assert np.array_equal(a0[:,[0,2]],b0[:,[0,2]])
        change=np.abs(a0[:,1]-b0[:,1])>.0001
        assert change.sum()==12 and np.allclose(a0[change,1]-b0[change,1],.462,atol=.00004)
        assert (abs(b0[change,0]+604-43.487)<.097).all()
        print('PRESERVED alley collision footprint; lowered only the one left wall by 0.462 m')
    sprays=json.loads((b/'island_sprays.json').read_text())
    assert len(sprays)>75 and all(-602<p[0]<-559 and -281<p[2]<-257 for p in sprays)
    print('BOWERS',len(sprays),'actual individual plant transforms confined to upper alley and village rail')
    print('DETAIL_GEOMETRY_OK')

if __name__=='__main__':
    test(Path(sys.argv[1]),Path(__file__).resolve().parents[1])
