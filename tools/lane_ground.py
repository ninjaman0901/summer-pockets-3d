"""High-resolution survey patch for the north village. NumPy, no Blender required.

The stand-alone sampler reads the same lattice as the terrain exported to Godot.
Distant seeded plants and cliff rocks are excluded where they occlude the tiles.
"""
import json
from pathlib import Path
import numpy as np
from ground_sampler import GLB,XS,ZS,grid,sample_field
from lane_profile import WEST,EAST,XD,YD,ROOF_PAD,points,down,run
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/village'
SOURCE=ROOT/'source_blender'/'lane'
DUMP=SOURCE/'field.npz'
def smooth(a,b,value):
    t=np.clip((value-a)/(b-a),0,1)
    return t*t*(3.-2*t)
def mix(a,b,t):return a+(b-a)*t
def lin(v,knots):
    k=np.asarray(knots)
    return np.interp(v,k[:,0],k[:,1])
def project(x,z,route):
    d2=np.full_like(x,1e9,dtype=float)
    y=np.zeros_like(d2)
    for (a,b,c),(u,v,w) in zip(route,route[1:]):
        dx,dz=u-a,w-c
        t=np.clip(((x-a)*dx+(z-c)*dz)/(dx*dx+dz*dz),0,1)
        dq=(x-a-dx*t)**2+(z-c-dz*t)**2
        y=np.where(dq<d2,b+(v-b)*t,y)
        d2=np.minimum(dq,d2)
    return np.sqrt(d2),y
def crest(x,z):
    s=x+604.
    d=-274.-z
    pad=lin(s,[(-12.,3.),(0.,5.15),(12.,5.15),(20.,8.),(27.,11.),(110.,11.)])
    extent=np.minimum(s+6,114-s)
    base=lin(d,[(-64.,9.),(-12.,21.6),(2.35,21.6),(4.,13.1),(17.,13.1),(21.,5.4),(28.,5.4),(36.,4.7),(49.,3.6),(58.,2.4),(64.8,1.45)])
    return base, smooth(-10,6,extent), pad
def build():
    # Baseline local ground is still the unaltered pre-cape geometry for X < -415.
    old=grid(GLB(ROOT/'source_blender/cape/ground.glb').read('IslandGround-col'))
    oldline=np.array(json.loads((OUT/'terrain_contract.json').read_text())['trails']['CapeRoad'])[::-1]
    xs=np.unique(np.r_[np.arange(-708,-614,1.),np.arange(-614,-484,.5),np.arange(-484,-399,1.)])
    zs=np.unique(np.r_[np.arange(-352,-334,.5),np.arange(-334,-234,.5),-340.81,-340.78,-336.8,-276.35,-275.9,-272.1,-259.0,-257.5])
    x,z=np.meshgrid(xs,zs,indexing='ij')
    s=x+604.;d=-274-z
    raw=sample_field(old,XS,ZS,x,z)
    ground=np.where(np.isfinite(raw),raw,-4.)
    rim=np.interp(x,oldline[:,0],oldline[:,2])-z
    near=np.minimum(x+708,-400-x)
    density=smooth(2,13,near)*smooth(0.55,3.1,rim)
    blend=smooth(0,10,near)*smooth(2.65,4.85,rim)
    # Main slope: terraced village on the west flank and lower cedar knoll to the east.
    bench,land,limit=crest(x,z)
    terrain=ground.copy()
    noise=.35*np.sin(x*.26+z*.057)+.29*np.cos(z*.29+x*.076)+.15*np.sin(x*.47-z*.21)
    body=lin(d,[(0,21.6),(3,21.56),(8,18.5),(13,16.4),(18,10.8),(25,7.7),(36,5.5),(45,4.4),(57,3.3),(62,1.45)])
    body+=noise*smooth(3,13,d)
    strips=smooth(-548,-540,x)
    shape=mix(bench,body,strips)
    # Low east coast behind the feature house allows a roof AND sea in one view.
    shape=mix(shape,2.7+1.2*np.sin(.11*x)+noise,smooth(-514,-490,x)*smooth(9,27,d))
    shape+=smooth(-543,-526,x)*smooth(37,44,d)*smooth(63,51,d)*(5.4+np.sin(x*.43))
    # Preserve an open valley view, provide blended backs to both upper rows.
    fill_weight=smooth(-634,-604,x)*smooth(-465,-495,x)
    inland=smooth(-limit-5.55,-limit-.1,d)
    terrain=mix(terrain,shape,fill_weight*inland)
    # Expanded, continuous seaward apron. Rubble fingers mark the end returns.
    quay_weight=smooth(-619,-587.8,x)*smooth(-465,-494.2,x)
    shelf=1.45+.28*np.sin(.43*x)+.11*np.sin(.35*z)
    apron=smooth(20.,60.,d)*smooth(-635.,-588.,x)*smooth(-461.,-494.,x)
    terrain=mix(terrain,np.maximum(terrain,shelf),apron)
    terrain=mix(terrain,1.45+np.clip((d-67.0)*-2.5,-5,0),quay_weight*smooth(58,62.5,d))
    # Ramp into the top street from the pre-existing outer loop.
    dl,hl=project(x,z,WEST);dr,hr=project(x,z,EAST)
    for dist,hy in [(dl,hl),(dr,hr)]:
        terrain=mix(terrain,hy,1-smooth(2.15,11.,dist))
    # Alley reaches the white stone gate and a sheltered wooded platform.
    alley=lin(-d,[(0,21.6),(5,21.6),(14,23.6),(16.5,23.6)])
    gate=np.maximum(abs(x+562)-3.15,np.maximum(-d-17.9,d+1.6))
    terrain=mix(terrain,alley,1-smooth(.05,3.85,gate))
    # Right hand side drops beneath a gray tile roof before the last bend.
    ax,ay,az,aw,ah=ROOF_PAD
    pad=np.maximum(abs(x-ax)-aw,abs(z-az)-ah)
    terrain=mix(terrain,ay,1-smooth(.25,4.3,pad))
    # Native route projection keeps deck and soil in agreement on curves.
    xd=lin(d,XD);yd=lin(d,YD)
    sector=(abs(x+528)<33)&(d>-3.5)
    rd=np.full(x.shape,999.);rh=np.zeros_like(x)
    rd[sector],rh[sector]=project(x[sector],z[sector],[down(t) for t in run(0,64.8,.8)])
    extent=np.where((x>xd)&(d<31),5.7,7.8)
    terrain=mix(terrain,rh,1-smooth(2.45,extent,rd))
    terrain=mix(terrain,21.6,smooth(-609,-604,x)*smooth(-491,-496,x)*smooth(-limit-2.,-limit,d)*smooth(2.76,2.35,d))
    # Restore smooth, continuous alley transition after the broad top-road mask.
    terrain=mix(terrain,alley,(1-smooth(.05,3.85,gate))*smooth(0.,3.,-d))
    # Keep the lower lawn truly flat at the ramp's landing.
    terrain=mix(terrain,1.45,(1-smooth(-588.0,-592.,x))*(1-smooth(-494.,-490.,x))*smooth(61.9,62.8,d)*smooth(66.81,66.78,d))
    # Harbor face is a vertical poured edge. Do not reveal earth in front.
    terrain=mix(terrain,-2.60,quay_weight*smooth(66.78,66.81,d))
    # A small terrain ledge below the road mesh where terrain and visual surface differ.
    grade=mix(ground,terrain,blend)
    # At endpoints use the original slope until clear of the road itself.
    grade=mix(grade,ground,1-smooth(1.15,3.,rim))
    # Blend the high-res edge slightly below the low-res soil before contact.
    out=grade-.014-.089*(1-smooth(.2,.99,density))
    # Legacy road's first few steps are not buried and remain in the original mesh.
    m=np.maximum(np.maximum(np.clip(-2.0-rim,0,1),1-smooth(2.25,3.25,rim)),1-smooth(2,7,near))
    out-=m*.24
    indices=np.nonzero((np.isfinite(raw)) & (abs(grade-ground)>.10))
    print('patch',x.shape,'max grade delta',np.max(abs(grade-ground)),len(indices[0]),'nodes regraded')
    SOURCE.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(DUMP,xs=xs,zs=zs,y=out.astype(np.float32),weight=density.astype(np.float32),blend=blend.astype(np.float32))
    return xs,zs,out,density,blend
_CACHE=None
def sample(x,z):
    global _CACHE
    if _CACHE is None:
        with np.load(DUMP) as a:_CACHE=tuple(a[k] for k in ('xs','zs','y'))
    xs,zs,y=_CACHE
    v=sample_field(y,xs,zs,x,z)
    return float(v) if v.ndim==0 else v
lane_grade=sample
if __name__=='__main__':build()
