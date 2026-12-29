"""VillageWeave 08. Regenerate the local foot-wear masks, path survey and
grass anchors from the original triangle grid. Does not rewrite ground.glb.
Usage from project root: python3 -B tools/weave/byway_wear.py --out /tmp/wear
Compare the two saved outputs with the bases before installing. NumPy only.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

root=Path.cwd()
sys.path.insert(0,str(root/'tools'))
from ground_sampler import GLB,grid,sample_field,XS,ZS

F=root/'assets/village'
def read(key):
    return json.loads((F/(key+'.json')).read_text())
tc=read('terrain_contract')
wood=read('woodlane')
tread={'IslandRingRoad':tc['ring_centerline_xyz'],'HeadlandFootpath':tc['lighthouse_spur_xyz'],
       'HarborRoad':tc['trails']['HarborRoad'],'woodlane':wood['lane']}
bed=grid(GLB(F/'ground.glb').read('IslandGround-col'))
def lift(q):
    return sample_field(bed,XS,ZS,q[...,0],q[...,1])
def raised(q):
    return np.c_[q[:,0],lift(q),q[:,1]]
def smooth(a,b,v):
    f=np.clip((v-a)/(b-a),0,1)
    return f*f*(3.-2.*f)
def spline(keys,values,queries):
    i=np.clip(np.searchsorted(keys,queries)-1,0,len(keys)-2)
    t=(queries-keys[i])/(keys[i+1]-keys[i]);t=np.clip(t,0,1)
    slope=np.gradient(values,keys)
    slope[[0,-1]]=0.
    g=t*(1.-t)
    return (values[i]*(1.-t*t*(3-2*t))+values[i+1]*t*t*(3-2*t)
            +g*((1.-t)*slope[i]-t*slope[i+1])*(keys[i+1]-keys[i]))
# Each specification uses the CURRENT JSON row number, not arbitrary GLB
# vertex counts. Column order: row, local drift toward n=(-dz,dx), radius
# toward -n, radius toward +n. Ridge-side grass reclaims more shoulder.
# Adjacent spans do NOT cross the west T or either orchard/field junction.
sections=[
 ('west_market','IslandRingRoad',7.65,[
     (529,0,1.76,1.76),(534,-.25,1.07,.87),(538,-.85,.85,.62),
     (543,-.94,.74,.75),(548,-.13,.92,1.14),(553,0,1.76,1.76)]),
 ('west_fork','IslandRingRoad',7.8,[
     (567,0,1.76,1.76),(572,.22,.96,1.24),(576,1.09,.67,.89),
     (581,1.34,.64,.70),(586,.41,.85,1.05),(591,0,1.76,1.76)]),
 ('office_turn','HeadlandFootpath',7.85,[
     (25,0,1.355,1.355),(30,-.38,1.02,.8),(35,-1.17,.86,.66),
     (39,-1.01,.75,.59),(45,-.18,1.08,.85),(50,0,1.355,1.355)]),
 # The current perimeter remains at its exact original centre for every
 # sample. Vary only the two shoulders; -n is the lower face.
 ('port_relay','HarborRoad',10.75,[
     (195,0,1.62,1.62),(201,0,1.30,1.05),(209,0,1.12,.83),
     (217,0,.88,.70),(225,0,1.02,.71),(231,0,1.21,.77),
     (239,0,1.09,.88),(249,0,.81,.74),(254,0,.90,.66),
     (264,0,1.07,.81),(271,0,1.21,.98),(279,0,1.62,1.62)]),
 # 115 side turn, 182 ForestPass, 231 rice-bank turn, and the inhabited
 # side lanes remain on their original surface. Drift within the sampled
 # flat valley toe toward the low rice shoulder on the eastern half.
 ('south_meadow','woodlane',5.5,[
     (119,0,1.32,1.32),(125,.24,.9,.85),(133,1.33,.78,.69),
     (138,1.52,.75,.85),(145,.44,.81,.68),(151,-.45,.74,.63),
     (159,-1.59,.93,.80),(165,-1.34,.84,.71),
     (171,-.35,.93,.84),(175,0,1.38,1.38)]),
 ('south_paddy','woodlane',5.5,[
     (190,0,1.32,1.32),(195,-.41,1.06,.92),(201,-1.38,.85,.65),
     (207,-1.64,.72,.62),(214,-.94,.85,.66),(219,-.25,1.0,.72),
     (224,0,1.28,1.28)])]
# Packed 25 cm RGBA field; SDF and composition, not an albedo. At 1 MiB
# this avoids a texture across the complete island and dynamic per-fragment
# route loops. Match the three tile windows in lighting/byway_wear.gdshaderinc.
tiles={
 'west':((-346.,-83.),(30.,68.),(8.,8.),True),
 'south':((-216.,59.),(112.,24.),(8.,144.),False),
 'harbor':((-34.,69.),(116.,48.),(8.,257.),False)}
sheet=np.zeros((512,512,4),np.uint8)
rng=np.random.default_rng(806831)
records=[]
pads=[]
def paint(section,trail,blend,key):
    j,x,ln,rn=np.array(key,float).T
    a,b=int(j[0]),int(j[-1]); idx=np.arange(a,b+1)
    src=np.array(tread[trail])[a:b+1,::2]
    d=np.diff(src,axis=0)
    length=np.r_[0.,np.cumsum(np.linalg.norm(d,axis=1))]
    t=np.gradient(src,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    n=t[:,::-1]*[-1,1]
    drift=spline(j,x,idx)
    np.testing.assert_allclose(drift[[0,-1]],0.,atol=1.e-6)
    if trail=='HarborRoad': assert not np.any(drift)
    # Probe a full 1.5m envelope beyond both edges of the worn centre.
    cross=np.array([lift(src+v*n) for v in np.arange(-4.,4.01,.2)])
    assert np.isfinite(cross).all()
    pts=src+n*drift[:,None]
    alt=lift(pts)
    grade=np.max(np.abs(np.diff(alt))/np.linalg.norm(np.diff(pts,axis=0),axis=1))
    assert grade<.13
    left=spline(j,ln,idx);right=spline(j,rn,idx)
    assert min(left.min(),right.min())>.52
    side_rise=[round(float(np.median(lift(src+n*v)-lift(src))),3) for v in (-20,20)]
    name='west' if trail=='IslandRingRoad' else 'south' if trail=='woodlane' else 'harbor'
    (ox,oz),(w,h),(i0,j0),flip=tiles[name]
    x0,z0=np.floor((src.min(0)-5.8-[ox,oz])*4).astype(int)
    x1,z1=np.ceil((src.max(0)+5.8-[ox,oz])*4).astype(int)
    q,r=np.meshgrid(np.arange(max(x0,0),min(x1,w*4)+1,dtype=int),
                    np.arange(max(z0,0),min(z1,h*4)+1,dtype=int))
    site=np.stack((ox+q*.25,oz+r*.25),axis=-1)
    # A closest-projection interpolation, not point stamps: no beads at
    # segments or hard corners. Feather in original arc length to stop
    # exactly at the marked mouths, even as the tread shifts.
    nearest=np.full(q.shape,np.inf)
    u=np.zeros(q.shape)
    v=np.zeros(q.shape)
    side=np.zeros(q.shape)
    for k,step in enumerate(d):
        vec=site-src[k]
        s=(vec*step).sum(2)/(step@step)
        s1=np.clip(s,0.,1.)
        dis2=((vec-s1[:,:,None]*step)**2).sum(2)
        update=dis2<nearest
        nearest=np.where(update,dis2,nearest)
        u=np.where(update,s1+k,u)
        v=np.where(update,length[k]+(length[k+1]-length[k])*s1,v)
        side=np.where(update,(step[0]*vec[:,:,1]-step[1]*vec[:,:,0])/np.linalg.norm(step),side)
    dist=np.sqrt(nearest)
    s=v.clip(0,length[-1])
    # Border pixels are flat zero. First and last .40 m are protected as
    # well, allowing the shader's bilinear footprint to remain local.
    end=np.minimum(s,length[-1]-s)
    alpha=smooth(.4,blend,end)
    off=np.interp(u,np.arange(len(src)),drift)
    across=side-off
    rad=np.where(across>0,np.interp(u,np.arange(len(src)),right),np.interp(u,np.arange(len(src)),left))
    room=np.minimum(dist,np.abs(across))
    edge=rad-np.abs(across)
    weight=alpha*(1-smooth(2.26,4.55,room))
    # Channel A differentiates how much of the road shoulder should go back
    # to wild grass. No lost frontages: 0.8m protected projection at ends.
    mask=np.stack([weight,.5+.36*edge,.5+across*.16,smooth(.35,1.05,end)*(1.-smooth(3.4,4.9,room))],axis=-1)
    mask=np.rint(np.clip(mask,0.,1.)*255).astype(np.uint8)
    ix,iz=(r,q) if flip else (q,r)
    ix,iz=(i0+ix).astype(int),(j0+iz).astype(int)
    valid=(mask[:,:,3]>0)
    assert not np.any(sheet[iz[valid],ix[valid],3]),section
    sheet[iz[valid],ix[valid]]=mask[valid]
    # Uneven washes of summer grasses rather than uniform edge bollards.
    # Clumps get each root from *the same triangle* as player collision.
    # No decoration at the endpoints, junctions or down the walking axis.
    before=len(pads)
    for _ in range(round(length[-1]*1.65)):
        pos=rng.uniform(.49*blend,length[-1]-.49*blend)
        sign=rng.choice([-1,1])
        base=np.interp(pos,length,right if sign==1 else left)
        radius=rng.uniform(.33,.77)
        flank=rng.uniform(.28,2.88)+base
        size=rng.uniform(.07,.255)
        for __ in range(rng.integers(2,8)):
            zpos=pos+rng.uniform(-1,1)*radius*1.4
            align=sign*(flank+rng.uniform(-1.,1.)*radius)
            if abs(align)<np.interp(zpos,length,right if sign==1 else left)+.16:continue
            delta=align+np.interp(zpos,length,drift)
            if abs(delta)>4.25: continue
            if min(zpos,length[-1]-zpos)<.81*blend and abs(delta)<1.95:continue
            xy=np.array([np.interp(zpos,length,src[:,i])+delta*np.interp(zpos,length,n[:,i]) for i in (0,1)])
            foot=lift(xy)
            if not np.isfinite(foot) or abs(foot-np.interp(zpos,length,alt))>.4:continue
            pads.append([*np.round([xy[0],foot,xy[1],size*rng.uniform(.6,1.25)],4).tolist(),
                         int(rng.integers(0,65535))])
    c=(length>blend)&(length<length[-1]-blend)
    width=(left+right)[c]
    print('%s %.2f m; max drift %.3f m; full core width %.2f..%.2f; median %.2f; grade %.4f; rises %s; roots %d'%(
        section,length[-1],np.abs(drift).max(),width.min(),width.max(),np.median(width),grade,side_rise,len(pads)-before))
    records.append({'id':section,'source':trail,'first':a,'last':b,'blend':blend,
        'original_m':round(float(length[-1]),3),'rise_20m':side_rise,'offset_minmax':np.round([drift.min(),drift.max()],3).tolist(),
        'full_width_minmax':np.round([width.min(),width.max()],3).tolist(),'points':raised(pts).round(5).tolist()})
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True,help='scratch output root, NOT the working game')
    args=cli.parse_args()
    base=args.out.resolve()
    if base==root or root in base.parents:cli.error('use a scratch directory outside the project')
    for block in sections:paint(*block)
    (base/'lighting').mkdir(parents=True,exist_ok=True)
    (base/'assets/village').mkdir(parents=True,exist_ok=True)
    (base/'lighting/byway_wear.dat').write_bytes(sheet.tobytes())
    (base/'assets/village/byway_wear.json').write_text(json.dumps(
        {'parts':records,'plants':pads},separators=(',',':'))+'\n')
    print('Overlay',len(records),'sections;',np.count_nonzero(sheet[:,:,0]),'active cells;',len(pads),'roots')
