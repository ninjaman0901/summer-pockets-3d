"""Cape forest F. Extend only cleared understory and brush cover, not the
lighthouse spur or shrine grade. World-space masking follows native triangles.
The traverses below are QA trajectories, not roads to put on an atlas.
"""
from pathlib import Path
import json,math
import numpy as np
from ground_sampler import GLB,XS,ZS,grid,sample_field
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets/village'
native=grid(GLB(A/'ground.glb').read('IslandGround-col'))
def height(x,z):return sample_field(native,XS,ZS,x,z)
def load(name):return json.loads((A/(name+'.json')).read_text())
spur=np.array(load('terrain_contract')['lighthouse_spur_xyz'])
S=spur[:,::2]
def lift(q):
    x,z=q.T
    return np.c_[x,height(x,z),z]
def fair(knots):
    # Corner-cut away artificial points while keeping both ends fixed.
    p=np.asarray(knots,float)
    for i in range(2):
        a,b=p[:-1],p[1:];p=np.vstack([p[0],np.stack((.77*a+.23*b,.23*a+.77*b),1).reshape(-1,2),p[-1]])
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    aq=np.arange(0.,d[-1]-.01,.86)
    return np.stack([np.interp(np.r_[aq,d[-1]],d,c) for c in p.T],1)
def clamp(v):return np.clip(v,0,1)
def ramp(a,b,v):
    u=clamp((v-a)/(b-a));return u*u*(3.-2*u)
patterns={
 'woodland':[S[344],(-78.,262.),(-76.,266.),(-76.5,271.),(-74.,275.),(-70.,277.),(-67.,279.),(-64.,283.),(-62.,289.),S[432]],
 'grove':[S[346],(-82.,265.),(-83.,271.),(-85.,276.),(-81.,282.),(-75.,283.),(-69.,281.),(-67.,277.),(-70.,271.),(-66.,265.),S[333]],
 'west':[S[365],(-101.,271.),(-104.,275.),(-110.,278.),(-112.,282.),(-111.,288.),(-106.,290.),(-101.,287.),S[383]],
}
glades=[[-81.1,276.9,3.6,3.8],[-70.5,282.3,3.3,4.7],[-107.1,281.15,3.2,4.8]]
# Same paths are available for a real off-axis, short return with no camera warp.
patterns['orchard']=[S[359],(-87.,269.),(-82.4,273.2),(-81.1,276.9),(-76.,276.),(-71.9,278.),(-70.5,282.3),(-71.,288.1),S[420]]
patterns['hollow']=[S[368],(-103.,274.6),(-107.,278.),(-106.97,282.85),(-101.,284.),S[385]]
radii=dict(woodland=1.34,grove=.82,west=1.15,orchard=.78,hollow=.80)
paths={n:fair(q) for n,q in patterns.items()}
traverses={}
for key,line in paths.items():
    q=lift(line)
    dy=np.diff(q[:,1]);dx=np.linalg.norm(np.diff(line,axis=0),axis=1)
    grade=np.max(abs(dy)/np.maximum(.0001,dx))
    print('%-10s %6.2fm  steepest %.2f deg'%(key,np.sum(dx),math.degrees(math.atan(grade))))
    assert np.isfinite(q).all() and grade<.57
    traverses[key]={'radius':radii[key],'xyz':q.round(5).tolist()}
for key,value in dict(woodland=(344,432),grove=(346,333),west=(365,383),orchard=(359,420),hollow=(368,385)).items():
    traverses[key]['ends']=value
tree=np.asarray(load('groves')['trees'])
print('historical roots inside central 25m x 25m',np.sum((tree[:,0]>=-86)&(tree[:,0]<=-61)&(tree[:,2]>=267)&(tree[:,2]<=292)))
# 8 pixels per metre, texel centres in world metres. R=dry foot wear,
# G=canopy opening / fern transition. No black square under the trees.
x,z=np.meshgrid(-120.+(np.arange(512)+.5)/8.,252.+(np.arange(384)+.5)/8.)
tread=np.zeros_like(x);space=tread.copy()
def distance(X,Z,p):
    d=np.full_like(X,1e4)
    for a,b in zip(p,p[1:]):
        u,v=b-a;r=clamp(((X-a[0])*u+(Z-a[1])*v)/(u*u+v*v+1e-14))
        d=np.minimum(d,(X-a[0]-u*r)**2+(Z-a[1]-v*r)**2)
    return np.sqrt(d)
for key,p in paths.items():
    lev={'woodland':1.,'grove':.24,'west':.28,'orchard':.09,'hollow':.08}[key]
    # Overlapping, subtly displaced worn channels, not rectangular path strips.
    delta=.142*np.sin(z*1.861+x*.754)+.108*np.cos(z*1.126-x*1.516)
    d=distance(x+.09*np.cos(z*1.215),z+.08*np.sin(x*.893),p)
    w=radii[key]+.169*np.cos(z*.94-x*.29)
    tread=np.maximum(tread,(1-ramp(.21,w+.30,d+delta))*lev)
    space=np.maximum(space,1.-ramp(w+.7,w+3.65,d))
for gx,gz,a,b in glades:
    d=np.hypot((x-gx)/a,(z-gz)/b)
    space=np.maximum(space,1.-ramp(.81,1.48,d))
mask=ramp(0,1.7,np.minimum.reduce([x+120.,-56.-x,z-252.,300.-z]))
tread*=mask;space*=mask
m=np.stack((tread,space),axis=2)
(ROOT/'lighting/cape_clearing.dat').write_bytes(np.rint(clamp(m)*255).astype(np.uint8).tobytes())
# Woody edges and separate gentle grass tufts off the actual foot placements.
# Independent deterministic seeds; the global island RNG never changes.
rg=np.random.default_rng(662004)
q=rg.uniform([-115.,257.],[-58.3,295.6],(14500,2))
x,z=q.T; idx=np.floor((q-[-120.,252.])*8).astype(int)
d_all=np.full_like(x,999.)
for key,p in paths.items():d_all=np.minimum(d_all,distance(x,z,p)-radii[key])
d_spur=distance(x,z,S[330:456]); clr=space[idx[:,1],idx[:,0]]
edge=(d_spur>1.96)&(d_all>.29)&(clr>.19)&(clr<.94)
patch=.5+.28*np.sin(x*1.261+z*.315)+.22*np.cos(z*1.35)-.15*np.cos(x*3.54+z*1.61)
points=q[edge&(rg.random(len(x))<.55*patch)]
ferns=[]
for site in lift(points):
    x,y,z=site
    if y<2.1 or not np.isfinite(y):continue
    if rg.random()<.115:h=rg.uniform(.55,1.11)
    else:h=rg.uniform(.25,.72)
    ferns.append([round(float(v),4) for v in [x,y,z,h,rg.uniform(0,6.283),rg.random()]])
print('planted grass clumps at native xz',len(ferns))
# Retain high canopy between traverses with actual stems outside all five
# routes. Elevated, staggered crowns frame a tower-tip glimpse only later.
upper=[]
sites=[(-79.1,266.6),(-74.1,266.1),(-78.2,271.8),(-72.5,270.6),(-73.1,267.),(-69.7,265.85),
       (-82.9,266.4),(-75.7,279.0),(-75.4,282.5),(-77.8,278.5),(-85.6,275.3),(-68.5,283.1),
       (-64.,270.),(-64.4,275.7),(-62.75,280.9),(-83.,284.8),(-74.16,285.),(-69.,282.4),
       (-80.,262.4),(-80.,264.4),(-75.,262.),(-73.33,261.),(-80.6,270.2),(-70.3,270.7),
       (-68.36,276.38),(-91.1,269.1),(-91.86,281.22),(-91.45,275.5),(-86.63,282.6),(-90.53,285.8),
       (-101.54,279.9),(-106.11,274.48),(-109.52,284.34),(-111.18,276.02),(-108.93,287.18),
       (-115.25,281.58),(-102.25,289.43),(-87.52,272.29),(-88.95,281.4),(-87.24,267.32)]
for x,z in sites:
    avg=min(float(distance(np.array([x]),np.array([z]),c)[0]) for c in paths.values())
    ds=float(distance(np.array([x]),np.array([z]),S[328:457])[0])
    if min(avg,ds)<1.57 or ds<2.36:continue
    if any(math.hypot(x-r[0],z-r[2])<1.91 for r in upper):continue
    if any(((x-a)/(r-.86))**2+((z-b)/(w-.86))**2<1. for a,b,r,w in glades):continue
    y=float(height(x,z)); h=float(rg.uniform(8.2,10.53));span=min(.96*h,avg*3.68)
    if z>276. or x<-97.:
        h-=1.72;span=min(span,h*.87)
    # Do not break the shrine-to-tower sightline through the torii.
    if abs((x+102.)*.960979-(z-210.)*.27662)<5.5:
        h=min(h,(34.12-.267*((x+102.)*.27662+(z-210.)*.960979)-y)/1.25)
    if h<5.28:continue
    upper.append([x,round(y,4),z,round(h,4),round(min(span,h),4),int(rg.choice([0,1,2])),round(float(rg.random()*6.28),4)])
print('upper storey candidates',len(upper))
(A/'cape_woods.json').write_text(json.dumps(dict(qa_walks=traverses,glades=glades,ferns=ferns,upper=upper),separators=(',',':'),allow_nan=False)+'\n')

