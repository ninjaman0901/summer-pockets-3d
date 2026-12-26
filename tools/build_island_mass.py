"""Sculpt the ridge envelopes in existing ground.glb without touching any other mesh.
Run: python3 -B tools/build_island_mass.py /path/to/original-project OUTPUT_ROOT
Afterward reanchor matching vegetation; do not install the terrain in isolation.
The original GLB is read only. Requires NumPy, SciPy and ground_sampler.py.
"""
from pathlib import Path
import sys, json, struct, hashlib
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from ground_sampler import GLB, XS, ZS, grid

if len(sys.argv)!=3:
    sys.exit("Usage: build_island_mass.py MOUNTAINWALK_SOURCE EMPTY_OVERLAY_DIR")
root=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
if dest==root or (dest/'assets/village/ground.glb').resolve()==(root/'assets/village/ground.glb').resolve():
    sys.exit("Select a separate output directory. The source is immutable.")
v=root/'assets'/'village'
for filename,digest in {
    'ground.glb':'03cd510bdd997bf118088c72bb55ac041fbc7aa6a7e913e91f4970c261b79816',
    'MountainTrail.glb':'384517958861cb89eaaa5db9c71479df5ee1f1f91cf338d78f572601bc67c828'
}.items():
    if hashlib.sha256((v/filename).read_bytes()).hexdigest()!=digest:
        sys.exit("Expected the original MountainWalk " + filename + ", not an updated terrain.")
read=lambda name:json.loads((v/(name+'.json')).read_text())
g=GLB(v/'ground.glb')
ground='IslandGround-col'
verts=g.read(ground)
orig=verts.copy()
tri=g.read(ground,'indices')
x,y,z=verts.astype(float).T
xz=np.c_[x,z]
ix,iz=XS.searchsorted(x),ZS.searchsorted(z)
assert np.array_equal(x,XS[ix]) and np.array_equal(z,ZS[iz])
assert len(xz)==np.unique(xz,axis=0).shape[0]
gridshape=len(XS),len(ZS)
def raster(a,fill=0.):
    field=np.full(gridshape,fill,dtype=np.asarray(a).dtype);field[ix,iz]=a;return field
def clip01(a):return np.maximum(0.,np.minimum(a,1.))
def ease(a,b,d):
    f=clip01((d-a)/(b-a))
    return f*f*(3.-2.*f)
def rect(cx,cz,wx,wz):
    return (np.abs(x-cx)<=wx)&(np.abs(z-cz)<=wz)
def dist(points):
    return cKDTree(points).query(xz)[0]
def around(points,extent):
    return cKDTree(points).query(xz,distance_upper_bound=extent+.001)[0]<=extent
# The authored terrain spans 2m cells, with 1m cells through the harbour.
# Freeze every triangle crossing a shore or building, not just a centre point.
coastal=around(xz[y<=.40],5.8)|(y<.8)
protect=coastal.copy()
for entry in read('places')+read('sites'):
    if entry['id'] in ('C05_Shrine','C07_Hideout'):continue
    w,d=entry['half'];a,_,b=entry['p']
    if abs(entry['yaw'])==90:w,d=d,w
    protect |=rect(a,b,w+3.,d+3.)
for site in read('hamlets')+read('harbor')['lots']:
    a,_,b=site['p']
    protect|=rect(a,b,5.6,5.6)
for gate in [
    (13,4,39,23), # harbour footprint
    (23,-32,24,13), # established beach-road terraces
    (-329,44,10,10), (-66,321,14,14),(-389,-44,17,13),
    (-357,-12,29,10),(-251,-250,17,57),(-270,-298,20,19),
    (-130,-220,33,21),(-143,-220,48,16), # seafront
    (-248,-92,6,15),(-254,39,21,28), # dam connection, school
    (-149,43,23,16),(-145,-201,23,9)
]:
    protect |=rect(*gate)

def pond_guard(name):
    vertices=g.read(name)
    # Protect submerged fringes and seam to dry land via the conservative
    # convex hull of the real water, not an idealized ellipse.
    from scipy.spatial import ConvexHull
    xzpond=vertices[:,[0,2]].astype(float)
    h=ConvexHull(xzpond)
    subset=rect(*((xzpond.min(0)+xzpond.max(0))/2.),*(np.ptp(xzpond,axis=0)/2+7))
    keep=np.ones(subset.sum(),bool)
    for a,b,c in h.equations:
        keep&=(a*x[subset]+b*z[subset]+c<4.0)
    subset[subset]=keep
    if name=='Pond2':
        # On the upper tarn the old 4m safety hull crossed the *back face*
        # of a granite ledge. Pin just flooded triangles and exact rim. The
        # regraded dry bank must be above the water for all other triangles.
        low=subset & (y<=vertices[0,1]+.12)
        wet=np.zeros_like(subset)
        wet[tri[low[tri].any(1)].ravel()]=True
        # Identify every vertex with a nonzero interpolation weight at
        # the true rim. Broad circular dilation on this rough slope picks
        # up isolated cliff-top vertices which do not support the pond.
        rim=xzpond[1:]
        ij=np.linspace(0,1,26)[:,None,None]
        q=((1.-ij)*rim[None,:,:]+ij*np.roll(rim,1,axis=0)[None,:,:]).reshape(-1,2)
        a,b=XS.searchsorted(q[:,0],'right')-1,ZS.searchsorted(q[:,1],'right')-1
        u=(q[:,0]-XS[a])/(XS[a+1]-XS[a]);w=(q[:,1]-ZS[b])/(ZS[b+1]-ZS[b])
        odd=(a+b)&1
        right=np.where(odd,u+w>1,u>w);down=np.where(odd,u+w>1,u<=w)
        a,b=a+right,b+down
        fixbed=np.zeros(gridshape,bool)
        for m,n in [(a,b),(a+1-2*right,b),(a,b+1-2*down)]:fixbed[m,n]=True
        subset=wet | (fixbed[ix,iz] & (y<vertices[0,1]+.65))
        # All triangles that touch visible water remain pointwise fixed.
        # High, dry rim supports may only rise (checked below).
    return subset
for q in range(3):protect|=pond_guard('Pond%d'%q)
# Full road search: no 10m candidate buckets on a 24-27m feather. Exact visible
# road geometry expanded by a complete terrain triangle plus a shoulder. A
# second low-frequency blend uses the main / minor road centre distances.
tc=read('terrain_contract')
main=['IslandRingRoad','PortRingConnector','HeadlandFootpath']
side=list(tc['trails'].keys())+['HarborLane0','HarborLane1','HarborLane2','ArrivalStoneTreads']
for key in main+side:
    protect |= around(g.read(key)[:,[0,2]],3.95)
maind=dist(np.concatenate([np.asarray(tc[k])[:,[0,2]] for k in ['ring_centerline_xyz','lighthouse_spur_xyz','port_connector_xyz']]))
sided=dist(np.concatenate([np.asarray(pts)[:,[0,2]] for pts in tc['trails'].values()]))
protect|=(maind<=7.6)|(sided<=6.85)
# Load-bearing old grid under the MountainTrail overlay. Never detach its
# buried toe. Keep old MountainGrove, approach and summit props in place.
top=GLB(v/'MountainTrail.glb')
m=top.read('MountainEarth-col')[:,[0,2]].astype(float)+[-150.,130.]
mountain=around(m,2.825)
# Keep every vertex that carries the walk or a prop. Permit only *additional*
# support under the outer edge of the old overhanging scree in two narrow
# outward bends, farther than 14m from the trail. Bedrock and props stay put.
walk=dist(np.asarray(read('mountain_route')['centerline'])[:,[0,2]])
edge=((rect(-171,118,10,5))|(rect(-142,96,8,5))) & (walk>=14.)
pin=mountain & edge
protect |= mountain & ~edge
for entry in read('mountain_grove')['trees']:
    a,_,b=entry['p'];protect|=rect(a,b,2.8,2.8)
protect|=rect(-201.,114.,6.5,11.)
pin&=~protect
# Control strings: [X,Z,crest Y,soft horizontal run]. The spine continuing
# east and west from the trail is kept wider than the coastal headlands. Deliberate
# saddles and subordinate fingers along the reservoir prevent a row of bubbles.
spines = {
    'upper':[
    (-386,100,10,19),(-354,92,15,21),(-313,111,20,32),
    (-284,124,27,29),(-249,135,23,34),(-223,145,27,32),
    (-197,149,25,29),(-169,146,29,31),(-145,128,40,36),
    (-117,114,42.4,41),(-90,112,42.2,39),(-61,118,38,37),(-42,131,28,33),
    (-27,151,23,29),(-3,164,11,19)],
    'neck':[
    (-133,126,32,37),(-116,148,30,35),(-124,166,26,31),
    (-118,186,24,37),(-98,205,29,39),(-99,220,34,35),
    (-115,241,29,27),(-115,260,21,19),(-91,291,13,22),(-83,305,12,17)],
    'harbour_side':[
    (-64,105,27,28),(-46,125,26,33),(-8,142,16,24),(9,136,11,18),
    (16,118,7,18),(24,94,15,21),(46,80,19,23),(64,74,13,16),(99,67,8,12)],
    'inland':[
    (-397,-70,12,19),(-358,-53,17,26),(-318,-39,13,34),(-282,-20,16,23),
    (-255,-48,19,28),(-222,-66,21,25),(-192,-60,20,29),(-158,-45,17,31),
    (-143,-27,19,27),(-128,-15,18,27),(-102,-12,24,33),(-82,-7,29,34),
    (-70,-2,33,32),(-60,0,35,31),(-49,-1,31,29),(-39,2,26,28),(-29,17,15,23),(-19,24,9,17)],
    'valley_north':[
    (-279,-9,10,21),(-231,-18,17,25),(-194,-17,20,29),
    (-169,-12,18,23),(-150,0,15,20),(-120,-3,13,22)],
    'school':[
    (-310,30,10,15),(-290,47,13,18),(-257,49,11,21),(-203,44,15,21),
    (-184,49,14,21),(-126,44,9,20),(-95,42,10,20),(-75,41,12,18),(-45,44,9,12)],
    'basin':[
    (-377,-192,13,27),(-361,-155,17,24),(-351,-123,19,23),
    (-329,-109,16,21),(-313,-143,23,25),(-293,-163,28,28),
    (-265,-172,27,24),(-224,-163,23,21),(-186,-151,19,25),(-159,-124,16,28),
    (-128,-111,19,27),(-106,-106,27,28),(-87,-115,32,33),(-69,-110,30,32),
    (-40,-99,23,25),(-20,-89,17,26),(0,-77,10,17)],
    'basin_spur':[
    (-290,-181,16,26),(-254,-166,24,21),(-225,-158,22,24),
    (-194,-141,15,21),(-174,-115,10,23)],
    'bay':[
    (14,-166,8,25),(-15,-173,9,18),(-38,-165,12,17),(-60,-147,20,25),
    (-74,-117,28,29),(-96,-78,18,24),(-77,-41,10,18),(-66,-16,15,21)],
    'bay_east':[
    (62,-120,13,19),(46,-108,15,21),(35,-93,13,20),(36,-72,9,15),(61,-56,7,18)],
    'cape_head':[
    (-371,-113,14,21),(-391,-133,22,26),(-402,-151,23,23),
    (-408,-183,20,21),(-432,-209,17,25),(-462,-222,13,21),
    (-500,-234,11,22),(-555,-227,15,18),(-607,-220,21,23),(-639,-215,17,21),(-691,-209,8,16)],
    'cape_back':[
    (-296,-224,10,21),(-333,-235,15,24),(-369,-261,19,26),
    (-409,-277,25,27),(-438,-278,24,24),(-481,-274,18,23),
    (-528,-284,24,31),(-561,-287,28,26),(-592,-280,21,19),
    (-636,-274,22,21),(-658,-265,23,22),(-688,-264,18,19),(-729,-243,9,13)]}
# A continuous nearest profile at each string and gradual overlaps between
# catchments, not an additive sum of radially symmetric peaks.
def crest(rows):
    rows=np.asarray(rows)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(rows[:,:2],axis=0).T))]
    a,b,c,w=PchipInterpolator(s,rows,axis=0)(np.linspace(0,s[-1],int(s[-1]*2)+1)).T
    d,k=cKDTree(np.c_[a,b]).query(xz)
    return np.maximum(0,c[k]-4.2)*np.exp(-((d/w[k])**2))
relief=np.stack([crest(strand) for strand in spines.values()])
# Soft maximum with little bulging at forks.
land=4.2+np.sum(relief**7,axis=0)**(1/7.)
# Multi-scale gullies; low-amplitude soil, never HDR geometry noise or random
# spikes. Thinner tips have a distinct shoulder before the sea.
valley=np.sin(.069*x+.049*z+.46*np.sin(.119*z))+.68*np.sin(.105*z-.042*x)
foot=np.sin(.218*x+.105*z)+.75*np.sin(.225*z-.116*x)+.5*np.cos(.3*x-.11*z)
land+=(.84*valley+.34*foot)*ease(3,15,land)
roadfade=np.minimum(ease(4,27,maind),ease(4,24,sided))
# Overshoot tamed at constrained shoulders; the smooth solver below resolves
# narrow saddles under protected roads rather than masking them with vegetation.
estimate=4.4+(land-4.4)*(.47+.53*roadfade)
# In existing protected basins untouched by the ridge envelopes retain original
# irregularities. Extend only the terrain falloff beyond the design silhouettes.
weight=ease(.15,3.6,np.maximum(land-4.2,y-5.4))
weight*=ease(.0,5.,dist(xz[protect]))
weight*=ease(0,4.5,dist(xz[coastal]))
weight[protect]=0
prior=y+(estimate-y)*weight
# 2-D screened diffusion with exact metre spacing on each side of the variable
# grid. Dirichlet constraints carve soft drainages through the ridge design.
# No approach, pond, route, house or existing trail vertex participates.
G=raster(prior)
fix=raster(protect,True)
strength=raster(.083+.085*ease(8.,23.,land))

dx=np.diff(XS);dz=np.diff(ZS)
wE=2./(dx[1:]+dx[:-1])/dx[1:];wW=2./(dx[1:]+dx[:-1])/dx[:-1]
wN=2./(dz[1:]+dz[:-1])/dz[1:];wS=2./(dz[1:]+dz[:-1])/dz[:-1]
wE=wE[:,None];wW=wW[:,None];wN=wN[None,:];wS=wS[None,:]
denom=wE+wW+wN+wS
mid=np.s_[1:-1,1:-1]
Q=G.copy()
for _ in range(68):
    around=(Q[2:,1:-1]*wE+Q[:-2,1:-1]*wW+Q[1:-1,2:]*wN+Q[1:-1,:-2]*wS)/denom
    Q[mid]=np.where(fix[mid],G[mid],around+(G[mid]-around)*strength[mid])
# Rake away the artefactual cliff near the valley road; detailed folds are
# introduced just inside the bank after diffusion, never on paved triangles.
# Metric slope envelopes propagated from every immovable seam in parallel.
# Use both diagonals of each cell so steepness is not dependent on winding.
# This also lets the old road fade begin smoothly instead of shifting the
# former 88/90 discontinuity to the first editable row behind a house.
ids=raster(np.arange(len(x)),fill=-1)
edge=[]
for a,b in ((ids[1:],ids[:-1]),(ids[:,1:],ids[:,:-1]),
            (ids[1:,1:],ids[:-1,:-1]),(ids[1:,:-1],ids[:-1,1:])):
    ok=(a!=-1)&(b!=-1)
    edge.append(np.column_stack((a[ok],b[ok])))
a,b=np.concatenate(edge).T
length=np.hypot(x[a]-x[b],z[a]-z[b])
support=dist(xz[protect])
limit=.91+.10*ease(5,24,land)+.46*ease(12,35,land)
limit-=.21*(1.-ease(0.,5.,support))
segment=length*(limit[a]+limit[b])/2.
fixed=np.flatnonzero(protect|pin)
src=len(x)
rows=np.r_[a,b,np.full_like(fixed,src)]
cols=np.r_[b,a,fixed]
def expand(cost):
    net=coo_matrix((np.r_[segment,segment,cost[fixed]],(rows,cols)),shape=(src+1,src+1)).tocsr()
    return dijkstra(net,indices=src)[:-1]
upper=expand(np.where(pin,100.,y+10.))-10.
lower=60.-expand(60.-y)
# Where adjacent historic fixed vertices already exceed the slope target,
# interpolate their unavoidable difference instead of cutting a new shelf.
lo=np.minimum(upper,lower)
hi=np.maximum(upper,lower)
conflict=lower>upper

prior=np.clip(Q[ix,iz],lo,hi)
prior[conflict]=(upper[conflict]+lower[conflict])*.5
prior[pin]=np.maximum(prior[pin],y[pin])
prior[protect]=y[protect]
G=raster(prior)
Q=G.copy()
for _ in range(12):
    around=(Q[2:,1:-1]*wE+Q[:-2,1:-1]*wW+Q[1:-1,2:]*wN+Q[1:-1,:-2]*wS)/denom
    Q[mid]=np.where(fix[mid],G[mid],around+(G[mid]-around)*.20)
new=Q[ix,iz]
# Use a harmonic blend on the steep upper tarn, where the protected uphill
# toe is closer than a normal slope budget can bridge. Pin rim and toe.
tarn=rect(-83.,134.,22.,15.)
for _ in range(24):
    G=raster(new)
    middle=(G[2:,1:-1]+G[:-2,1:-1]+G[1:-1,2:]+G[1:-1,:-2])*.25
    mask=raster(tarn&~protect)[mid]
    G[mid][mask]=middle[mask]
    new=G[ix,iz]
new+=.085*foot*weight
# The upper tarn's northwest lip is a tight transition: eight metres to
# rise 28m from the dry lip to the established mountain. Match the old rim
# at the bottom and the authored shoulder at the top with even rock pitches;
# no movement of flooded triangles and no impact on walkable terraces.
for xx,za,zb in [(-92,132,140),(-90,130,140),(-94,134,140),(-88,128,138)]:
    mask=(x==xx)&(z>za)&(z<zb)&(~protect)
    low=y[(x==xx)&(z==zb)][0]
    high=y[(x==xx)&(z==za)][0]
    new[mask]=high+(low-high)*(z[mask]-za)/(zb-za)
new[pin]=np.maximum(new[pin],y[pin])
new[protect]=y[protect]
new=np.minimum(new,43.15)
new[protect]=y[protect]
new[np.abs(new-y)<.035]=y[np.abs(new-y)<.035]
changed=new!=y
verts[:,1]=new
assert (verts[protect]==orig[protect]).all() and np.isfinite(verts).all()
assert verts[:,1].max()<=43.383282
# Recompute only affected normals. Use area-weighted sums on the unchanged
# triangle set. GLB triangle winding has +Y upward, as in the original.
v3=verts.astype(float)[tri]; normals=np.cross(v3[:,1]-v3[:,0],v3[:,2]-v3[:,0])
assert np.min(normals[:,1])>0
normal=g.read(ground,'NORMAL')
sums=np.zeros(normal.shape,dtype=float)
for i in range(3):np.add.at(sums,tri[:,i],normals)
unit=sums/np.maximum(1.e-8,np.linalg.norm(sums,axis=1)[:,None])
dirty=np.unique(tri[np.any(changed[tri],axis=1)])
normal[dirty]=unit[dirty]
# The raised ridges have layered forest floor, fluvial ochre granitic cuts
# and silver-green scrub. Match original vertex colours over exact boundaries.
rgb=g.read(ground,'COLOR_0')
def mix(a,b,t):
    return np.array(a)+(np.array(b)-a)*t[:,None]
light=.5+.5*np.sin(.121*z-.08*x+.49*np.sin(.201*x))
pigment=.5+.5*np.sin(.263*x+.132*z)*np.cos(.202*z-.14*x)
turf=mix([.155,.308,.093],[.093,.218,.071],ease(4,17,new))
turf=mix(turf,[.067,.163,.071],ease(14.,35.,new)*(.52+.38*light))
turf=mix(turf,[.25,.384,.138],.18*pigment)
# Keep locally scattered stone faces, not a uniform exposed ribbon.
cliff=mix([.115,.156,.110],[.329,.305,.226],.21+.52*light+.22*pigment)
cut=ease(.84,.44,unit[:,1]+.092*valley+.083*foot)
wash=mix(turf,cliff,.77*cut)*(.923+.104*pigment+.03*foot)[:,None]
blend=ease(.00,1.9,np.abs(new-y))
rgb[changed]=mix(rgb,wash,blend)[changed]
# Preserve original Y bounds if extrema are kept; otherwise tighten bounds.
accessor=g.doc['accessors'][g.meshes[ground]['attributes']['POSITION']]
accessor['max']=verts.max(0).tolist()
accessor['min']=verts.min(0).tolist()
def save():
    out=dest/'assets/village/ground.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.parent/'ground.glb.tmp'
    header=json.dumps(g.doc,separators=(',',':')).encode()
    header+=b' '*(4-len(header)%4 if len(header)%4 else 0)
    stream=g.raw[g.bin-8:]
    tmp.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(header)+len(stream),len(header),0x4e4f534a)+header+stream)
    tmp.replace(out)
save()
print('Changed:',changed.sum(),'vertices out of',len(x),'vertical range',np.round([(new-y).min(),(new-y).max()],3))
field=raster(new)
def traverse(xx):
    return field[XS.searchsorted(xx),ZS.searchsorted(np.arange(76,108,2))]
for xx in [-140,-130,-106,-90,-70,-58,-50]:print(xx,np.round(traverse(xx),1))
rows=field[XS.searchsorted(np.arange(-140,-49,2)),:]
print('88-90 jumps',abs(rows[:,ZS.searchsorted(88)]-rows[:,ZS.searchsorted(90)]).max())
print('78-100 jumps',abs(np.diff(rows[:,ZS.searchsorted(78):ZS.searchsorted(100)+1],axis=1)).max())
print('steepest changed faces',np.quantile(np.hypot(normals[:,0],normals[:,2])[np.any(changed[tri],axis=1)]/normals[:,1][np.any(changed[tri],axis=1)],[.5,.90,.95,.99,1.]))
