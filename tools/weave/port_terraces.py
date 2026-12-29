"""10 · Occupied port terraces. Rebuild into empty staging, never into the live tree.
python -B tools/weave/port_terraces.py --before <extracted batch-10 delta> --out <empty folder>
Use project root as cwd, saved 09 originals and unchanged tools. All distances and
siting are for this island preview, not measurements of animated background art.
"""
from pathlib import Path
import sys,hashlib,copy,json,struct,argparse
import numpy as np
# Run from the project root, including when testing a staged recipe.
sys.path.insert(0,str(Path.cwd()/'tools'))
from ground_sampler import GLB,grid,sample_field,XS,ZS
arg=argparse.ArgumentParser()
arg.add_argument('--before',type=Path,required=True)
arg.add_argument('--out',type=Path,required=True)
opt=arg.parse_args()
V=Path('assets/village')
A=opt.out/V
assert opt.out.resolve() not in (Path.cwd().resolve(),opt.before.resolve())
A.mkdir(exist_ok=True,parents=True)
(opt.out/'lighting').mkdir(exist_ok=True,parents=True)
def old(f):
 p=opt.before/f
 if not p.is_file():p=Path(f)
 return p
checks={
 'assets/village/HarborRidgeStudy.glb': 'fc5fd7ca97284adda8b06955e4ec79418bdc2bc74883d99bb4d33ea4b96b1884',
 'assets/village/harbor_ridge_study.json': '01fae9fca600c0dcf1039560123bf3f05a49637d8c4fd6e9c62e7eb161f9aa48',
 'assets/village/ground.glb': '6029d439c152c7d87090638b620a940b182428795d0258ac37810c4b8d6c0617',
 'assets/village/dock_homes.json': '65b677b588ef6aa169dfe59546f7cead123a3158167216adda74e2accc0ce45c',
 'assets/village/kato_walk.json': '5de2498e75beb3f53bb23c168a0007bf285d975e66012d05e939a4554a0ebac1',
 'lighting/saddle_axis.dat': 'e6251ea1ec9570cdbc9c747ae83073a4245e75646a61668f73a6b225132ed6a7',
 'tools/ground_sampler.py': '8e9d9917c82a70d77e285175a368a3e7b8a26d99e7af60094933105b4855c420',
 'tools/anime_mesh_lib.py': '94f9f1730915315fe556b3e22a23f03ab168f5119f4a97b694cf89bbc99849cc',
}
for k,h in checks.items():
 if hashlib.sha256(old(k).read_bytes()).hexdigest()!=h:raise ValueError('Unexpected source: '+k)
def rec(k):return json.loads(old(V/(k+'.json')).read_text())
def wr(k,doc):(A/(k+'.json')).write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n')
def xz(p):return np.asarray(p)[...,[0,-1]]
def sm(a,b,x):
 q=np.clip((x-a)/(b-a),0.,1.);return q*q*(3.-2*q)
def lens(v):return np.linalg.norm(v,axis=-1)
def dist(a,b):return float(lens(np.subtract(a,b)))
def arc(p):return np.r_[0.,np.cumsum(lens(np.diff(xz(p),axis=0)))]
def resamp(line,step=.36):
 p=np.asarray(line,float)
 t=arc(p);s=np.linspace(0,t[-1],int(np.ceil(t[-1]/step))+1)
 return np.stack([np.interp(s,t,x) for x in p.T],1)
def soften(p,it=1,sl=.22):
 v=np.asarray(p,float)
 for _ in range(it):v=np.vstack([v[0],np.stack([(1-sl)*v[:-1]+sl*v[1:],sl*v[:-1]+(1-sl)*v[1:]],1).reshape(-1,v.shape[1]),v[-1]])
 return v
def foot(p,line,limit=50.):
 """Distance, station, interpolated height, signed lateral (positive left by x,z axis)."""
 a=xz(p);shape=a.shape[:-1];q=a.reshape(-1,2);path=np.asarray(line,float);k=xz(path)
 d=np.full(len(q),limit*limit+1.);u=np.zeros((3,len(q)));s=arc(path)
 minq=q.min(0)-limit;maxq=q.max(0)+limit
 for j,(v,w) in enumerate(zip(k,k[1:])):
  if (np.minimum(v,w)>maxq).any() or (np.maximum(v,w)<minq).any():continue
  l=w-v;ll=s[j+1]-s[j]
  if ll<1.e-7:continue
  cut=(abs(q[:,0]-v[0])<limit+ll)&(abs(q[:,1]-v[1])<limit+ll)
  jj=np.flatnonzero(cut)
  dx,dz=(q[jj]-v).T;t=np.clip((dx*l[0]+dz*l[1])/(ll**2),0,1)
  n=(dx-t*l[0])**2+(dz-t*l[1])**2
  mask=n<d[jj];ii=jj[mask];d[ii]=n[mask]
  u[0,ii]=s[j]+ll*t[mask]
  u[1,ii]=path[j,1]+(path[j+1,1]-path[j,1])*t[mask]
  u[2,ii]=(l[0]*dz[mask]-l[1]*dx[mask])/ll
 return [v.reshape(shape) for v in (np.sqrt(d),*u)]
def save(g,edits=None,name=None):
 """Rewrite packed arrays including bounds and optional index truncation; no topology split at a contact."""
 edits={} if edits is None else edits
 doc=copy.deepcopy(g.doc);out=bytearray()
 assert len(doc['buffers'])==1 and not doc.get('images') and not doc.get('skins')
 assert len(set(a['bufferView'] for a in doc['accessors']))==len(doc['bufferViews'])==len(doc['accessors'])
 for i,a in enumerate(doc['accessors']):
  v=edits[i] if i in edits else g.access(i)
  assert v.ndim==2 and len(v) and np.isfinite(v).all()
  b=doc['bufferViews'][a['bufferView']];assert not a.get('byteOffset',0) and not b.get('byteStride',0)
  out.extend(b'\0'*(-len(out)%4));b.update(byteOffset=len(out),byteLength=v.nbytes)
  a.update(count=len(v))
  if 'min' in a:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  out.extend(v.tobytes())
 out.extend(b'\0'*(-len(out)%4));doc['buffers'][0]['byteLength']=len(out)
 h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
 path=A/(name or g.file.name)
 path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(out),len(h),b'JSON')+h+struct.pack('<I4s',len(out),b'BIN\0')+out)
 t=GLB(path)
 for k in t.meshes:
  assert t.read(k,'indices').max()<len(t.read(k)),k
def put(q):return np.round(np.asarray(q,float),5).tolist()
def unpack(g,k):
 return g.read(k)[g.read(k,'indices')]
def blend(a,b,f):return a+f*(b-a)
def blur(a,steps):
 for _ in range(steps):
  for c in [0,1]:
   b=np.roll(a,1,axis=c)+np.roll(a,-1,axis=c)
   a=.25*(b+2.*a)
 return a
def rect(x,z,x0,x1,z0,z1):
 return np.hypot(np.maximum(x0-x,np.maximum(0,x-x1)),np.maximum(z0-z,np.maximum(0,z-z1)))
# Port shoulder. Local X follows facade, +Z points out of the doorway.
r=rec('harbor_ridge_study');ep=rec('kato_walk')
split=r['back_lane'][20]
passage=soften([split,[-94.95,18.57,-32.85],[-95.24,18.04,-34.45],
 [-97.1,17.245,-36.9],[-98.70,16.59,-38.58],[-99.38,16.36,-39.95],[-99.4,16.28,-40.72]],3)
promenade=soften([[-106.72,16.43,-40.64],[-103.57,16.37,-40.88],[-99.4,16.28,-40.72],
 [-94.25,16.15,-40.91],[-91.42,16.03,-40.76],[-85.9,15.78,-39.94],
 [-82.08,15.55,-40.18],[-79.95,15.393,-40.46],[-78.64,15.212,-40.53],[-75.86,14.20,-40.76],
 [-72.28,13.06,-41.65],[-69.58,12.10,-42.52],[-67.0,11.14,-42.60],
 [-64.,10.08,-42.53],[-62.,9.37,-43.38],[-59.5,8.44,-44.26],
 [-57.18,7.62,-44.22],[-55.17,7.13,-43.85],ep['alleys'][4][-1]],3,.23)
# Conserve the two existing endpoints. A single gently varied vertical alignment
# avoids a 37% pinch halfway down the descent. Ease at both existing junctions;
# lots are then fitted to this actual profile, not pasted onto a separate slab.
s=arc(promenade)
c=np.argmin(lens(xz(promenade)-[-80.,-40.46]))
s-=s[c]
g=.341+.002*np.sin(.44*s+.8)
g=blend(.086,g,sm(-.2,2.2,s))
g=blend(g,.072,sm(s[-1]-3.06,s[-1],s))
drop=np.diff(s)*.5*(g[1:]+g[:-1])
y=promenade[-1,1]+np.r_[drop[::-1].cumsum()[::-1],0.]
ramp=blend(promenade[:,1],y[c]-.078*s,sm(-9.5,0.,s))
promenade[:,1]=np.where(s<0.,ramp,y)
# The unchanged street requires its original, essentially horizontal shoulder.
# Lead into the turn there instead of abruptly dropping 30% over one triangle.
s=arc(passage)
g=sm(1.08,2.88,s)*(1.-.63*sm(s[-1]-2.9,s[-1]-.23,s))
d=np.r_[0.,np.cumsum(np.diff(s)*.5*(g[1:]+g[:-1]))]
passage[:,1]=blend(18.628,passage[-1,1],d/d[-1])
# Each point is front centre, not lot centre. Width,depth,clockwise heading in degrees,
# followed by the roof/plan study. Lots 12,13 address the old inhabited return.
settings=[
 (-108.02,-40.45,5.10,4.60,92.,12),
 (-102.72,-43.51,5.69,4.61,2.8,13),
 (-95.68,-43.42,6.05,4.90,-4.,5),
 (-87.56,-43.42,5.78,5.15,-1.2,3),
 (-80.11,-43.14,5.03,4.59,4.0,4),
 (-73.21,-44.49,5.43,4.15,10.5,6),
 (-65.74,-45.63,5.61,4.23,1.,0),
 (-57.54,-46.94,5.13,3.95,-6.4,7),
 (-90.40,-37.91,5.15,3.9,177.,8),
 (-82.70,-37.08,6.05,4.13,183.7,9),
 (-74.77,-38.53,5.15,4.12,191.8,10),
 (-66.74,-39.48,5.4,5.22,178.1,2),
 (-75.07,-27.82,5.48,3.98,-10.2,11),
 (-67.32,-26.82,5.08,4.67,-0.6,1),
]
plots=[]
for i,(hx,hz,w,dep,deg,style) in enumerate(settings):
 yaw=np.deg2rad(deg);o=np.array([hx,hz])
 side=np.array([np.cos(yaw),-np.sin(yaw)]);out=np.array([np.sin(yaw),np.cos(yaw)])
 path=promenade if i<12 else np.array(r['back_lane'])
 nearest,at,hy,lr=[float(v[0]) for v in foot(o[None,:],path,6.)]
 if i==0: hy=16.43
 # base thresholds and asymmetric approach offset toward the nearest crossfall
 y=round(hy+.052,4)
 plots.append(dict(x=hx,y=y,z=hz,w=w,d=dep,yaw=round(yaw,8),style=style))
 q=np.array([o+side*u*w*.5+out*t*dep for u,t in [(-1,0),(1,0),(1,-1),(-1,-1)]])

# Recover the ACTUAL indexed 09 mesh, including mixed 50/12.5 cm cells.
# Where that layer is absent, begin 10 cm below the actual island, and only
# fill gaps which meet graded ground. No floating mesh or invisible walk plate.
R=GLB(old(V/'HarborRidgeStudy.glb'));K='RidgeMantle-col'
vp=R.read(K);vi=R.read(K,'indices');vc=R.read(K,'COLOR_0')
rawgrid=grid(GLB(old(V/'ground.glb')).read('IslandGround-col'))
u=np.arange(-118.,-50.+.01,.125);v=np.arange(-58.,-21.+.01,.125)
x,z=np.meshgrid(u,v,indexing='ij');coords=np.stack((x,z),-1)
base=sample_field(rawgrid,XS,ZS,x,z)
skin=base-.108;red=np.zeros_like(skin);blue=np.full_like(skin,145.)
patch=(vp[:,0]>=u[0])&(vp[:,0]<=u[-1])&(vp[:,2]>=v[0])&(vp[:,2]<=v[-1])
cuts=np.flatnonzero(patch[vi].all(1))
tri=vi[cuts];ix=(xz(vp[tri])-[u[0],v[0]])*8.
assert (np.abs(ix-np.rint(ix))<.00001).all()
ix=np.rint(ix).astype(int);ij=ix.min(1);size=ix.max(1)-ij
assert np.isin(size,[1,4]).all()
oldcell=np.zeros_like(x,bool)
for su,sv in np.unique(size,axis=0):
 pick=(size==[su,sv]).all(1)
 m=tri[pick];origin=ij[pick]
 p0,p1,p2=(ix[pick]-origin[:,None,:]).transpose(1,0,2)
 e=p1-p0;f=p2-p0
 cross=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
 det=cross(e,f)
 assert (det==-su*sv).all()
 for aa in range(su+1):
  for bb in range(sv+1):
   ii,jj=origin.T+[ [aa],[bb] ]
   if aa<su and bb<sv:oldcell[ii,jj]=True
   ab=np.array([aa,bb])-p0
   t=cross(ab,f)/det;w=cross(e,ab)/det;s=1-t-w
   ok=(s>=0)&(t>=0)&(w>=0)
   if not ok.any():continue
   for target,src in ((skin,vp[:,1]),(red,vc[:,0]),(blue,vc[:,2])):
    val=(s*src[m[:,0]]+t*src[m[:,1]]+w*src[m[:,2]])
    target[ii[ok],jj[ok]]=val[ok]
# Blend the descending connector into the transversely level street. Keep
# shoulders wide enough for normal sprinting while letting stoops determine
# the varying built width. The upper court is not another route through wood.
def near(p,limit=6.):return foot(coords,p,limit)
da,sa,ha,ca=near(passage);db,sb,hb,cb=near(promenade)
wa=1.033+.125*sm(4.,1.1,sa)+.102*sm(6.,10.,sa)
wb=np.interp(sb,[0,2,5,12,18,25,30,35,40,44,49,54],[.816,.943,1.07,1.13,1.05,1.17,1.0,.989,1.04,.97,.94,1.02])
edge=np.minimum(da-wa,db-wb)
road=np.minimum(da,db)
mix=sm(.76,-.76,db-da)
rh=blend(ha,hb,mix)
junction=np.hypot(x+99.4,z+40.72)
rh=blend(rh,16.28-.021*(x+99.40)+.113*(z+40.72),sm(2.28,.77,junction))
# Clear only the ground belonging to each new lot, including short approaches.
# The old return, wooded probe and unmarked green saddle stay passable.
dc,sc,hc,cc=near(r['back_lane'],5.)
dw=near(r['wood_probe'][:55])[0]
dg=near(np.array(r['grass_saddle'])[::3],6.)[0]
lotgap=np.full_like(x,30.)
loth=np.zeros_like(x);entrygap=np.full_like(x,30.);approaches=[];boxes=[];polygons=[]
for i,plot in enumerate(plots):
 hx,hz,hy,w,dep,yaw=[plot[k] for k in ['x','z','y','w','d','yaw']]
 cent=np.array([hx,hz])
 side=np.array([np.cos(yaw),-np.sin(yaw)])
 out=np.array([np.sin(yaw),np.cos(yaw)])
 dx=(x-hx)*side[0]+(z-hz)*side[1];dz=(x-hx)*out[0]+(z-hz)*out[1]
 dlot=rect(dx,dz,-w*.5,w*.5,-dep,.041)
 pick=dlot<lotgap
 loth[pick]=hy-.006;lotgap[pick]=dlot[pick]
 dentry=rect(dx,dz,-.49,.49,0.,.49)
 corners=np.array([cent+side*a*w*.5+out*b*dep for a,b in [(-1,0),(1,0),(1,-1),(-1,-1)]])
 polygons.append(put(corners));boxes.append(put([corners[:,0].min(),corners[:,0].max(),corners[:,1].min(),corners[:,1].max(),hy]))
 path=promenade if i<12 else np.array(r['back_lane'])
 st=foot(cent[None,:],path,6)[1][0];s=arc(path)
 footpoint=np.array([np.interp(st,s,a) for a in path.T])
 stop=cent+out*.70
 door=np.array([footpoint,[stop[0],hy-.006,stop[1]]])
 approaches.append(door)
 ddoor,sd,hd,cd=near(door,3.0)
 entrygap=np.minimum(entrygap,np.minimum(ddoor-.64,dentry))
# Existing household sites, 09 curve and fifth row cap the useful shoulder.
oldlots=np.full_like(x,50.)
for hx,hy,hz,w,dep,_ in rec('dock_homes')[:30]:
 oldlots=np.minimum(oldlots,rect(x,z,hx-dep/2,hx+dep/2,hz-w/2,hz+w/2))
for lo,hi,n,s,_ in r['occupied_frontages']:
 oldlots=np.minimum(oldlots,rect(x,z,lo,hi,n,s))
ext=sm(-118.,-114.,x)*sm(-51.15,-53.75,x)*sm(-56.72,-52.,z)*sm(-23.4,-25.72,z)
ext*=sm(.21,1.71,oldlots)*sm(1.02,2.45,dg)
ext*=sm(.75,1.57,dw)
ext*=sm(.88,1.65,dc)
ext*=sm(.14,.89,rect(x,z,-114.60,-88.94,-32.45,-7.05))
ext*=sm(.29,1.51,abs(x+54.15)+np.maximum(0.,-z-43.52))
# Native contour: smooth the land between lots, never average the entrances
# against the steep banks behind them. The wider, softer tail is on the outside.
lotw=sm(blend(3.3,5.42,sm(-39.,-47.,z)),.13,lotgap)
cw=sm(4.2,.02,edge)
land=blend(skin,loth,lotw)
land=blend(land,rh,cw*sm(.06,1.26,lotgap))
roadlock=sm(.99,.75,road)
lotlock=sm(.45,.20,lotgap)
grade=blend(land,loth,lotlock)
grade=blend(grade,rh,roadlock)
target=grade.copy();doorlock=np.zeros_like(x)
for i,line in enumerate(approaches):
 d,st,h,c=near(line,2.4)
 # Gentle forecourt as apron, most level right at the threshold. Keep the
 # terrain along the existing lane and along both travel corridors unchanged.
 lock=sm(.935,.21,d)*sm(.55,1.27,road)*sm(.55,1.27,dc)
 target=blend(target,h,lock)
 doorlock=np.maximum(doorlock,sm(.72,.29,d))
weight=ext*np.maximum(lotw,cw)
lock=np.maximum.reduce([roadlock,lotlock,doorlock])
# Constrained heat solve distributes each change across real, adjoining soil.
# The neighboring fixed road, gate, forest and unedited terrain are boundaries.
free=(weight>.0001)
earth=blend(skin,np.fmax(target,base+.049),weight)
for sweep in range(66):
 avg=.25*(np.roll(earth,1,0)+np.roll(earth,-1,0)+np.roll(earth,1,1)+np.roll(earth,-1,1))
 relax=blend(avg,target,lock+.0023*(1.-lock))
 earth=blend(skin,np.fmax(relax,base+.049),1.-(1.-weight)**3)
# The south side of this turn overlaps the old property buffer. Hold all
# soil at the old level to Z=-32.45; blend to the actual turn profile outside.
blend_in=sm(1.46,.64,da)*sm(-32.45,-32.79,z)*sm(-36.25,-34.36,z)
earth=blend(earth,ha,blend_in)
# Support the last 40cm at the fifth-row seam; leave the old centerline
# and threshold height unchanged. Existing ground there rose 4cm in 5cm.
tongue=sm(-55.29,-54.73,x)*sm(-54.05,-54.24,x)*sm(.87,.38,abs(z+43.50))
bed=7.007+.087*(z+43.50)+.147*np.maximum(0.,-54.245-x)
earth=np.maximum(earth,blend(earth,bed,tongue))
# Ensure that no edited lots stop outside their bearing area.
for i,(row,box) in enumerate(zip(plots,boxes)):
 a,b,c1,d1,h=box
 q=np.array(polygons[i])
 q=np.vstack([q+(np.array([row['x'],row['z']])-q)*.003,approaches[i][1:,[0,2]]])
 yy=sample_field(earth,u,v,*q.T)
 print('LOT',i,'x,z',row['x'],row['z'],'datum',h,'contact error',np.round(yy-h,3))
# Natural light concrete: same uninterrupted mesh as the hillside. Narrow
# drainage covers are separate *visual* metal strips only, not walking planes.
edge+=.021*np.sin(2.75*x-.89*z)+.018*np.sin(.63*x+2.*z)
rim=np.minimum(edge,entrygap+.015*np.sin(4.*x-1.35*z))
paint=7.+22.*sm(-.28,-.07,rim)+126.*sm(-.08,.204,rim)
paintw=sm(.305,.086,rim)*sm(.12,.60,oldlots)*sm(.6,1.1,dw)
soil=np.minimum(blue,blend(211.,paint,paintw))
red2=np.maximum(red,sm(.46,.13,rim)*42.)
clip=sm(.09,.48,road)*sm(.31,.95,lotgap)
# Small brush of dry soil between adjacent doorways. Avoid an unplanned
# second pavement beside the old rear lane or on the high woodland.
disturbed=lotgap+.11*np.cos(.99*z+1.56*x)+.071*np.sin(2.1*z-.54*x)
red2=np.maximum(red2,153.*sm(1.16,.32,disturbed)*sm(.1,.23,lotgap)*sm(.97,1.33,np.minimum(road,dc)))
red2=np.maximum(red2,sm(.42,.16,entrygap)*48.)
u8=np.rint(soil.clip(0,255)).astype('uint8')
rr=np.rint(red2.clip(0,255)).astype('uint8')
changed=(abs(earth-skin)>1e-6)|(np.abs(rr-red)>.501)|(np.abs(u8-blue)>.501)
changed&=(earth>base+.0001)|(skin>base+.0001)
print('BOX',changed.sum(),x[changed].min(),x[changed].max(),z[changed].min(),z[changed].max())
assert not changed[:4].any() and not changed[-4:].any() and not changed[:,:4].any() and not changed[:,-4:].any()
print('EDIT',changed.sum(),x[changed].min(),x[changed].max(),z[changed].min(),z[changed].max())
# Split just the old cells containing a change. Cells of all resolutions share
# existing indices; original triangle interpolation on an external edge avoids
# a T-gap even where extra collinear points meet a coarser unaltered neighbour.
watch=changed.copy()
for ax in (0,1):watch|=np.roll(watch,-1,axis=ax)
repl=watch.copy();take=np.zeros(len(vi),bool)
for su,sv in np.unique(size,axis=0):
 pick=(size==[su,sv]).all(1);ii,jj=ij[pick].T
 hit=np.logical_or.reduce([watch[ii+a,jj+b] for a in range(su) for b in range(sv)])
 take[cuts[pick]]=hit;ii=ii[hit];jj=jj[hit]
 for a in range(su):
  for b in range(sv):repl[ii+a,jj+b]=True
active=earth>base+.0001
live=repl[:-1,:-1]&(oldcell[:-1,:-1]|active[:-1,:-1]|active[1:,:-1]|active[:-1,1:]|active[1:,1:])
ii,jj=np.where(live)
a=(ii*len(v)+jj);b=a+1;c=b+len(v);d=a+len(v)
even=(ii+jj)%2==0
tris=np.stack([a,b,np.where(even,c,d),np.where(even,a,b),c,d],axis=-1).reshape(-1,3)
local=np.unique(tris.ravel());mapping=np.full(x.shape,-1,int)
mapping[u.searchsorted(vp[patch,0]),v.searchsorted(vp[patch,2])]=np.flatnonzero(patch)
fresh=local[mapping.flat[local]<0]
mapping.flat[fresh]=len(vp)+np.arange(len(fresh))
intended=mapping.flat[local]
way=np.vstack((vi[~take],mapping.ravel()[tris])).astype(vi.dtype)
points=np.vstack((vp,np.zeros((len(fresh),3),'f4')))
points[intended]=np.stack((x.flat[local],earth.flat[local],z.flat[local]),1)
col=np.vstack((vc,np.full((len(fresh),4),255,'u1')))
col[intended,0]=rr.flat[local];col[intended,2]=u8.flat[local]
norm=np.vstack((R.read(K,'NORMAL'),np.zeros((len(fresh),3),'f4')))
n0=np.zeros_like(norm);a,b,c=points[way].transpose(1,0,2)
f=np.cross(b-a,c-a)
assert f[:,1].min()>1e-8
for j in range(3):np.add.at(n0,way[:,j],f)
size=lens(n0);use=intended[size[intended]>1.e-9]
norm[use]=n0[use]/size[use,None]
col[use,1]=np.rint(255.*sm(.843,.31,norm[use,1]))
assert np.isfinite(points).all()
print('TERRAIN',len(vp),len(points),'faces',len(vi),len(way),'old retained',len(vi)-take.sum(),'unused',int((size<1.e-9).sum()))
if (size<1.e-9).any():
 valid=np.unique(way);way=np.searchsorted(valid,way).astype(way.dtype)
 points,norm,col=points[valid],norm[valid],col[valid]
save(R,{0:points,1:norm,2:col,3:way.reshape(-1,1)})
# Paint horizon normals across only the edited region.
xx,zz=np.meshgrid(np.arange(-144.,28.25,.25),np.arange(-100.,-27.75,.25))
axis=np.fromfile(old(Path('lighting/saddle_axis.dat')),'uint8').reshape(289,689,2)
actual=np.fmax(sample_field(rawgrid,XS,ZS,xx,zz),sample_field(earth,u,v,xx,zz))
prior_at=np.fmax(sample_field(rawgrid,XS,ZS,xx,zz),sample_field(skin,u,v,xx,zz))
mask=blur((abs(actual-prior_at)>.0001).astype(float),4)>.000001
dz,dx=np.gradient(blur(actual,4),.25)
tilt=-np.stack([dx,dz],axis=-1)/np.sqrt(1.+dx*dx+dz*dz)[...,None]
axis[mask]=np.rint(tilt[mask]*127.+128.).astype('uint8')
axis.tofile(opt.out/'lighting/saddle_axis.dat')
def read_f(p):
 a,b=xz(p).T
 return np.fmax(sample_field(earth,u,v,a,b),sample_field(rawgrid,XS,ZS,a,b))
def poly(path,label):
 p=resamp(path,.168);p[:,1]=read_f(p)
 grade=np.abs(np.diff(p[:,1])/np.diff(arc(p)))
 print(label,'length',round(arc(p)[-1],3),'height',p[[0,-1],1].round(3),'max grade',round(grade.max(),3),'at',p[grade.argmax()].round(2))
 return put(p)
for path,name in [(passage,'arc'),(promenade,'street'),(r['back_lane'],'old'),(r['wood_probe'][:37],'wood')]:poly(path,name)

# Botanical roots are moved as whole trees, rather than decapitating a crown.
# Stands outside the patch retain their old positions, heights and variants.
def local(a,g):
 px,pz=xz(a).T
 return sample_field(g,u,v,px,pz)
moved=[];pruned=[];refit=0
for kind in ('trees','bracken'):
 rows=np.asarray(r[kind],float)
 pts=rows[:,:3]
 dlot=local(pts,lotgap);dr=local(pts,road);dent=local(pts,entrygap)
 hground=read_f(pts)
 inlots=dlot<np.maximum(1.,rows[:,3]*.40) if kind=='trees' else dlot<.58+rows[:,3]*.87
 out=(dr<(2.34 if kind=='trees' else 1.70)) | (dent<(.98 if kind=='trees' else .55)) | inlots
 patchy=(local(pts,np.abs(earth-skin))>.002)&(~out)&(abs(hground-rows[:,1])>.012)
 refit+=patchy.sum()
 rows[patchy,1]=np.round(hground[patchy],5)
 if kind=='trees':moved=rows[out].tolist()
 else:pruned=rows[out].tolist()
 r[kind]=rows[~out].tolist()
print('VEGETATION in new yard/path : trees, bracken, reseated',len(moved),len(pruned),refit)
# Low plants break the clay shoulders without filling the sea sightlines.
rng=np.random.default_rng(10171)
candidates=rng.uniform([-114.,-54.75],[-56.,-27.0],(15000,2))
a1=local(candidates,lotgap);a2=local(candidates,road);a3=local(candidates,dc)
a4=local(candidates,dg);a5=local(candidates,dw);a6=local(candidates,entrygap)
a7=local(candidates,oldlots)
gx,gz=np.gradient(earth,.125)
a8=local(candidates,np.hypot(gx,gz))
a9=read_f(candidates)
reserved=np.array(r['trees'])[:,[0,2]].tolist()
for kind in ['trees','bracken']:
 is_tree=kind=='trees';n=0
 ok=(a1>(1.69 if is_tree else .576))&(a2>(2.54 if is_tree else 1.73))&(a3>(2.1 if is_tree else 1.71))&(a4>1.85)&(a5>1.69)&(a6>.67)&(a7>1.60)&(a8<(1.17 if is_tree else 1.5))
 if is_tree:ok&=(candidates[:,0]<-100.)|(candidates[:,1]<-48.)|((candidates[:,0]<-69.)&(candidates[:,1]>-38.7))
 for k in np.flatnonzero(ok):
  tx,tz=candidates[k]
  if lens(np.array(reserved)-[tx,tz]).min()<(3.45 if is_tree else 1.21):continue
  if is_tree:th=rng.uniform(3.28,5.83) if tz<-49. else rng.uniform(3.40,4.32)
  else:th=min(rng.uniform(.37,.94),a1[k]*.62)
  r[kind].append(put([tx,a9[k],tz,th]))
  reserved.append([tx,tz]);n+=1
  if n>=(12 if is_tree else 63):break
 print('new rooted sites',kind,n)
# Houses stand on one graded parcel each. Frame walls / gate opening broken
# at the active threshold; exposed stones retain the steepest outer corners.
foliage=[];roots=[]
def trim(mb):
 from math import hypot,sin,cos,atan2
 def pt(h,dx,dz):
  return np.array([h['x']+dx*cos(h['yaw'])+dz*sin(h['yaw']),h['z']+dz*cos(h['yaw'])-dx*sin(h['yaw'])])
 def block(a,b,y0,y1,band,col,depth=.17,hit=False):
  dx,dz=b-a
  mb.box(band,col,((a[0]+b[0])*.5,(y0+y1)*.5,(a[1]+b[1])*.5),(hypot(dx,dz),y1-y0,depth),atan2(dz,dx),hit=hit,bot_ao=.70,top_ao=.99)
 def stones(a,b,low,high,w):
  # Small, split rubble against a recessed core. The cap and two faces
  # finish close to the true collision envelope even on a narrow garden wall.
  from math import ceil
  dx,dz=b-a
  ll=hypot(dx,dz);yaw=atan2(dz,dx)
  block(a,b,low,high,'Stonework','72695a',w,True)
  segments=max(2,int(round((high-low)/.25)))
  hh=(high-low)/segments
  palette=['a09988','b9b0a3','938e82','beb7a6','868476','bbb8ac']
  for side in (1,-1):
   off=np.array([-sin(yaw),cos(yaw)])*side*w*.44
   for j in range(segments):
    count=max(2,int(round(ll/.463))+int(j%2==0))
    lines=np.linspace(0.,1.,count+1)
    for ii in range(1,count):lines[ii]+=mb.rng.uniform(-.21,.21)/count
    for b0,b1 in zip(lines,lines[1:]):
     xc,zc=a+(b-a)*(b0+b1)*.5+off
     cy=low+(j+.5)*hh
     mb.fieldstone_boulder('Stonework',mb.rng.choice(palette),(xc,cy,zc),
        (b1-b0)*ll*.471,hh*.462,.043,yaw+(np.pi if side<0 else 0.),6)
 def curb(a,b,h,stone=True,fence=False):
  gs=read_f(np.linspace(a,b,13));low=float(gs.min()-.15)
  if stone:
   stones(a,b,low,h,.215)
  else:block(a,b,low,h,'Stonework','88847c',.179,True)
  block(a,b,h-.032,h+.038,'Stonework','b8b4a7',.238)
  if fence:
   n=max(2,int(hypot(*(b-a))/.27))
   for j in range(n):
    foot=a+(b-a)*((j+.5)/n)
    mb.box('TimberWood','77533f',(foot[0],h+.226,foot[1]),(.066,.46,.066),hit=False)
   for dh in (.16,.372):block(a,b,h+dh,h+dh+.063,'TimberWood','583f32',.059)
   dx,dz=b-a
   mb.colbox(((a[0]+b[0])*.5,h+.233,(a[1]+b[1])*.5),(hypot(dx,dz),.464,.072),atan2(dz,dx))
 # Deliberately keep the front of some homes open. Others have one enclosed
 # side or a short dry-stone edge; no continuous planter or concrete kerb.
 for i,h in enumerate(plots):
  for sg in {0:[1],1:[-1],2:[1],3:[-1,1],5:[1],6:[1],7:[-1],8:[1],9:[1],10:[-1],11:[-1,1],12:[1],13:[1]}.get(i,[]):
   gap=.945+.17*((i+2*sg)%3)
   front=.85 if i in (5,6,8,10) else .97
   a=pt(h,sg*gap,front);b=pt(h,sg*(h['w']*.5+.023),front)
   q=np.linspace(a,b,9)
   span=min(local(q,road).min(),local(q,dc).min())
   if span<1.34:continue
   h0=h['y']+.266+(.11 if i in (0,1,3,8) else 0.)
   curb(a,b,h0,i in (1,3,5,6,10,11,13),i in (0,3,7,9))
  # Earth faces on the fall-line side are reinforced halfway down the eave.
  if i in (4,5,6,10,11,12,13):
   sign=1 if cos(h['yaw'])>0. else -1
   d=(.5*h['w']+.36)*sign
   a=pt(h,d,.31);b=pt(h,d,-h['d']+.21)
   x0=pt(h,d+.16*sign,-.1);x1=pt(h,d+.16*sign,-h['d']+.1)
   low=read_f(np.linspace(x0,x1,21)).min()-.08
   high=h['y']+.086
   if high-low>.22:stones(a,b,low,high,.195)
 # The public 09 path is two metres above the rear wall of the eighth
 # frontage. Terminate its earth with short masonry benches rather than
 # letting the green bank meet the middle of the downhill window.
 def wall(x0,z0,x1,z1,base,h,covered=True):
  a=np.array([x0,z0]);b=np.array([x1,z1])
  if min(local(np.linspace(a,b,37),road).min(),local(np.linspace(a,b,37),dc).min(),local(np.linspace(a,b,37),dw).min())<1.29:
   raise AssertionError(('public clearance',a,b))
  stones(a,b,base,h,.235)
  if covered:block(a,b,h-.05,h+.055,'Stonework','aea999',.309)
 wall(-93.38,-33.46,-88.60,-33.25,15.83,18.54)
 wall(-88.60,-33.25,-87.27,-32.71,15.98,18.27)
 wall(-93.38,-33.46,-93.61,-35.96,15.86,18.05)
 wall(-93.61,-35.96,-93.70,-37.92,15.69,17.51)
 wall(-93.70,-37.92,-94.88,-38.35,15.75,17.36)
 wall(-85.76,-32.17,-83.31,-32.10,15.46,17.90)
 wall(-83.31,-32.10,-80.16,-31.71,15.46,17.72)
 wall(-77.38,-33.68,-72.84,-33.08,13.72,16.62)
 wall(-69.12,-33.01,-64.14,-32.27,10.86,13.87)
 # A few saplings and small green courtyards break the silhouette. Every
 # branch is built from a footpoint on the actual final ground. No billboards.
 def ground(x,z):
  return float(read_f(np.array([[x,z]]))[0])
 def keep(x,z):
  a=np.array([[x,z]])
  return min(float(local(a,g)[0]) for g in (road,dc,dg,dw))
 def tuft(px,py,pz,w,h,d,theta):
  foliage.append(put([px,py,pz,w,h,d,theta]))
 def shrub(x0,z0,w,h,theta):
  a=np.array([[x0,z0]])
  if min(keep(x0,z0)-.64*w-1.10,local(a,entrygap)[0]-.62*w-.28,local(a,lotgap)[0]-.60*w-.064)<0:return
  bottom=ground(x0,z0)
  for j in range(3):
   dx=.31*w*(j-1);dy=.18*h if j==1 else 0
   xs=x0+dx*cos(theta);zs=z0+dx*sin(theta)
   yy=ground(xs,zs)
   tuft(xs,yy+.25*h+dy,zs,w*(.76+.05*j),h*(.74+.06*j),w*.71,theta+1.85*j)
 for xx0,zz0,h0,rad in [(-104.37,-38.48,3.58,1.57),(-96.08,-38.54,3.07,1.34),
  (-91.23,-43.91,3.72,1.21),(-83.81,-42.77,3.23,1.12),(-86.67,-36.83,2.97,1.0),
  (-78.74,-37.32,3.55,1.14),(-70.53,-39.65,3.31,1.12),(-69.66,-45.29,2.59,1.18),
  (-61.41,-45.82,3.05,1.33),(-79.61,-28.31,3.21,1.22),(-71.15,-27.17,3.66,1.25)]:
  rect=np.array([[xx0,zz0]])
  if keep(xx0,zz0)<1.70 or local(rect,entrygap)[0]<.79 or local(rect,lotgap)[0]<rad*.69:continue
  hh=ground(xx0,zz0);a=np.array([xx0,hh-.19,zz0]);b=a+[.055,h0*.44,.05]
  c=b+[-.12,h0*.35,.09];d=c+[.14,h0*.21,-.12]
  for start,end,r0,r1 in [(a,b,.065,.045),(b,c,.048,.032),(c,d,.036,.018)]:
   mb.tube('TimberWood','66533c',tuple(start),tuple(end),r0,sides=7,r2=r1)
  tuft(*d,1.04*rad,.78*rad,.96*rad,xx0)
  for j in range(5):
   phi=xx0+1.684*j
   start=b+(c-b)*(.18+.16*j)
   tip=start+np.array([cos(phi)*rad*.346,h0*.231,sin(phi)*rad*.362])
   mb.tube('TimberWood','6b5338',tuple(start),tuple(tip),.035,sides=6,r2=.016)
   tuft(*tip,.847*rad,.685*rad,.816*rad,phi)
  roots.append(put([xx0,hh,zz0,h0,rad]))
  shrub(xx0,zz0,.80,.67,xx0)
 # Irregular pockets of lower greenery at bank ends, not a hedge along every
 # metre of pavement. Keep sightlines on the axis and between the eaves.
 for a,b in [((-105.5,-38.35),(-101.65,-38.19)),((-95.63,-38.5),(-94.28,-36.31)),
 ((-98.6,-42.65),(-97.1,-42.49)),((-93.65,-42.56),(-89.27,-42.60)),
 ((-87.55,-38.27),(-85.20,-37.93)),((-85.75,-42.56),(-81.57,-42.38)),
 ((-81.1,-38.18),(-79.17,-38.07)),((-78.5,-42.53),(-75.36,-43.82)),
 ((-73.29,-39.38),(-70.38,-39.85)),((-70.95,-45.73),(-67.7,-44.77)),
 ((-65.34,-40.26),(-63.73,-40.70)),((-63.53,-45.61),(-60.1,-47.08)),
 ((-68.41,-26.14),(-71.32,-26.08)),((-77.08,-27.96),(-79.46,-29.15)),
 ((-85.22,-31.97),(-82.82,-31.72)),((-92.94,-33.26),(-87.52,-32.67))]:
  for xa,za in np.linspace(a,b,int(hypot(b[0]-a[0],b[1]-a[1])/.60)+1):
   shrub(xa+rng.uniform(-.121,.121),za+rng.uniform(-.159,.159),rng.uniform(.70,1.08),rng.uniform(.59,1.31),rng.uniform(-.32,.60))
 print('GARDEN trees',len(roots),'root positions',[(q[0],q[2]) for q in roots],'total sprays',len(foliage))
 # Grated drain covers lie flush on the surface (not used for collision);
 # a gap at each turn allows a glimpse of the dark edge of the drain.
 for sta,en,side_ in [(1.28,5.3,-1.),(9.94,15.2,-1.),(18.9,22.21,1.),(26.0,28.54,-1.),(33.1,38.14,-1.),(40.0,44.7,1.),(46.0,50.1,-1.)]:
  s=arc(promenade)
  def trench(k,dist):
   p=np.array([np.interp(k,s,b) for b in xz(promenade).T])
   a=np.array([np.interp(k+.19,s,b)-np.interp(k-.19,s,b) for b in xz(promenade).T])
   p+=np.array([-a[1],a[0]])*((dist+1.004)*side_/lens(a))
   return p
  def strip(s1,s2,w,m,c,offset):
   pp=np.array([trench(t,d) for t,d in [(s1,-w),(s1,w),(s2,w),(s2,-w)]])
   ys=read_f(pp)+offset
   q=list(zip(pp[:,0],ys,pp[:,1]))
   if side_<0:q.reverse()
   mb.face(m,c,q)
   if w>.10:
    for qa,qb in zip(q,q[1:]+q[:1]):
     mb.face(m,c,[qa,(qa[0],qa[1]-.167,qa[2]),(qb[0],qb[1]-.167,qb[2]),qb])
  bins=np.linspace(sta,en,int((en-sta)/.54)+1)
  for j,(i0,i1) in enumerate(zip(bins,bins[1:])):
   for t0,t1 in zip(np.linspace(i0,i1,5),np.linspace(i0,i1,5)[1:]):strip(t0,t1,.112,'MetalTrim','696961',.011)
   for t0,t1 in zip(np.linspace(i0+.012,i1-.012,5),np.linspace(i0+.012,i1-.012,5)[1:]):strip(t0,t1,.092,'Stonework','a8a593' if j%2 else 'b5b3a9',.019)
   if j%4==0:
    for a0 in np.linspace(i0+.05,i1-.05,8):strip(a0-.012,a0+.012,.077,'MetalTrim','4f534e',.026)
from port_cottage import build
meta=build(A/'PortTerrace.glb',plots,trim)
t=dict(version=10,axis=poly(promenade,'upper cross'),bend=poly(passage,'upper turn'),aprons=[poly(s,'door%02d'%i) for i,s in enumerate(approaches)],plots=plots,boxes=boxes,homes=polygons,types=meta,sprays=foliage,roots=roots)
r['terraces']=t
r['note10']='Occupied shoulder: 14 authored exterior houses; the public arm reconnects to the fifth lane and the two lower stoops face the 09 return. Relative spacing, elevations and house count are design decisions.'
wr('harbor_ridge_study',r)
P=GLB(A/'PortTerrace.glb')
for k in P.meshes:
 tri=P.read(k)[P.read(k,'indices')]
 assert np.isfinite(tri).all()
 assert (lens(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))>1.e-8).all(),k
print('STREET_MESH', len(P.meshes), 'batches', sum(len(P.read(k,'indices')) for k in P.meshes),'triangles, including',len(P.read('HarborPorches-colonly','indices')),'solid faces')
