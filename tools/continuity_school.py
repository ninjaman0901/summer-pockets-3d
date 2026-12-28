"""Compute the school replacement mesh and non-overlapping patches in scratch.
Input: E desktop project, empty scratch directory. Set SEAWALL_FIELD_MODULE to
the shared library built from the checked-in tools/seawall_surface.cc first.
"""
from pathlib import Path
import os,sys,struct,copy,json
ME=Path(__file__).resolve().parent
P=Path(sys.argv[1]).resolve(strict=True)
O=Path(sys.argv[2]).resolve()
assert Path('/tmp') in O.parents and P not in O.parents and (P/'assets/village').is_dir()
O.mkdir(exist_ok=True,parents=True)
os.chdir(P)
assert Path(os.environ['SEAWALL_FIELD_MODULE']).is_file()
os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']='1'
sys.path.insert(0,str(P/'tools'))
from pathlib import Path
from ground_sampler import GLB,grid,XS,ZS,sample_field
from seawall_surface import Field,local,inverse,get
import numpy as np
import json
A=Path('assets/village')
def obj(k):return GLB(A/(k+'.glb'))
def data(k):return json.loads((A/(k+'.json')).read_text())
g=obj('CampusEntryGround'); b=obj('SchoolBanks'); gate='GateRoad-col'; bank='SchoolBank-col'
vg=local(g.read(gate)); vb=b.read(bank)
def force(f,v,body,mesh):f.add(mesh,v[body.read(mesh,'indices')]);return f
F=Field(A,'ground SchoolBanks CampusEntryGround')
G=force(Field(A,''),vg,g,gate)
B=force(Field(A,''),vb,b,bank)
Y=Field(A,'ground')
R=lambda x,z:np.stack(np.broadcast_arrays(x,z),axis=-1)
def boundary(v,mm,k,other):
 t=mm.read(k,'indices');e=np.column_stack((t.ravel(),np.roll(t,-1,1).ravel()))
 e=np.sort(e,axis=1)
 e,c=np.unique(e,axis=0,return_counts=True)
 q=e[c==1];a,b=v[q[:,0]],v[q[:,1]];h=(a+b)*.5
 return h,h[:,1]-other(h),q
Grest=Field(A,'ground SchoolBanks')
Brest=Field(A,'ground CampusEntryGround')

def dump(file,data):
    out=O/file
    assert out.resolve().parent==O
    out.write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n')
def save(m, edits):
    d=copy.deepcopy(m.doc)
    assert len(d['buffers'])==1 and len(d['bufferViews'])==len(d['accessors'])
    out=bytearray(); ref={}
    for ix,acc in enumerate(d['accessors']):
        vv=d['bufferViews'][acc['bufferView']]
        assert not acc.get('byteOffset',0) and acc['bufferView'] not in ref
        ref[acc['bufferView']]=ix
        v=m.access(ix)
        if ix in edits:
            v=np.ascontiguousarray(edits[ix],v.dtype).reshape(-1,v.shape[1])
            assert np.isfinite(v).all()
            acc.update(count=len(v))
            if 'min' in acc:acc.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        out.extend(b'\0'*(-len(out)%4));vv.update(byteOffset=len(out),byteLength=v.nbytes);out.extend(v.tobytes())
    out.extend(b'\0'*(-len(out)%4));d['buffers'][0]['byteLength']=len(out)
    j=json.dumps(d,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    dest=O/m.file.name
    assert dest.resolve().parent==O
    dest.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(out),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(out),b'BIN\0')+out)
    reread=GLB(dest)
    for ix,acc in enumerate(d['accessors']):
        rr=reread.access(ix)
        assert np.array_equal(rr,np.asarray(edits.get(ix,m.access(ix)),rr.dtype).reshape(rr.shape)),ix
    return reread
def norm(P,T):
    u=np.zeros_like(P,dtype=np.float64)
    v=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for i in range(3):np.add.at(u,T[:,i],v)
    return u/np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1.e-15)
def sm(a,b,q):
    u=np.clip((q-a)/(b-a),0,1)
    return u*u*(3.-2.*u)
def mix(l,r,a):return l+(r-l)*a
def fieldparts(m,exclude=()):
    ff=Field(A,'')
    for k in m.meshes:
        if k.endswith('-col') and k not in exclude:
            force(ff,m.read(k),m,k)
    return ff
gus=obj('ground'); gk='IslandGround-col'
# Native patch proposal ONLY; no ground file output. Preserve all XZ/indices.
ground_orig=gus.read(gk); gp=ground_orig.copy(); edits=[]
for zz in [-166.,-164.]:
    for xx in [-254.,-252.,-250.]:
        j=np.flatnonzero((gp[:,0]==xx)&(gp[:,2]==zz));assert len(j)==1
        j=int(j[0])
        old=float(gp[j,1]); new=min(old,float(B(R(-252.,zz)))-.20)
        if old-new>.001:
            edits.append(dict(index=j,x=int(xx),z=int(zz),old_y=old,new_y=new));gp[j,1]=new
dump('ground-local-delta.json',dict(mesh=gk,rule='Assert X/Z and old Y to 1e-4; preserve indices. Refresh AABB and normals on incident triangles plus their 1-ring neighbors, keeping custom normals elsewhere.',edits=edits))
YN=force(Field(A,''),gp,gus,gk)
# Western natural (unpaved) side: 3-45cm unsupported lip taper; preserve z=-166.
vc=vg.copy()
xx,yy,zz=vc.T
w=(xx< -344.5)&(zz>-172)&(zz< -166.)
edge=R(-347.,zz[w])
delta=np.minimum(0.,YN(edge)-G(edge)-.045*(1.-sm(-166.5,-166.,zz[w])))
vc[w,1]+=delta*(1-sm(-347.,-344.5,xx[w]))
assert (g.read(gate,'TEXCOORD_0')[w,0]<-4.9).all()
# Optional: erase only the unintended 83-degree soil fin, clear of the true
# pool retaining structure. Preserve the gate, wall foot and path UV exactly.
# Non-overlapping x/z patch, smooth grade with asymmetric crest and two ends.
def open_side(p):
    x,y,z=p.T
    take=(x> -251.5)&(x< -243.5)&(z> -171.55)&(z< -152.55)
    xx=x[take].astype('d');zz=z[take].astype('d');u=(xx+251.5)/8.
    # A shallow clay crown follows intact left and right terrain samples.
    low=np.where(zz<-166.,G(R(-251.5,zz)),B(R(-251.5,zz))); high=F(R(-243.5,zz))
    smooth_hi=sum(F(R(-243.5,zz+k*.55))*a for k,a in zip(range(-3,4),[1,2,3,4,3,2,1]))/16
    high=mix(high,smooth_hi,.94*(1.-sm(-246.,-243.5,xx)))
    hump=np.clip((high-low)*.44+.415,0.,1.78)
    design=mix(low,high,sm(0,1,u))+np.sin(np.pi*u)**2*(hump+.035*np.sin(.78*zz+.45*xx))
    offset=.62*sm(-250.58,-249.72,xx)
    blend=sm(-171.55+offset,-169.26+offset,zz)*(1-sm(-154.1,-152.55,zz))*(1-sm(-246.2,-243.5,xx))
    # The old buried grid is up to 13m below the real native island in this
    # overlap. Start the transition just below native Y, not at the hidden bed.
    base=np.maximum(y[take],YN(R(xx,zz))-.29)
    p[take,1]=mix(base,design,blend)
    return take
vb=vb.copy()
soft_b=open_side(vb);soft_c=open_side(vc)
assert g.read(gate,'TEXCOORD_0')[soft_c,0].max()<-2.4
# Game terrain has a .25m border and school bank has a .5m border. Match the
# finer edge to the coarser adjacent triangle, not just the continuous formula.
bh=vb[(vb[:,0]>=-251.5)&(vb[:,0]<=-243.5)&(vb[:,2]==-166.)]
bh=bh[np.argsort(bh[:,0])];cs=soft_c&(vc[:,2]==-166.)
vc[cs,1]=np.interp(vc[cs,0],bh[:,0],bh[:,1])
w=w|soft_c

cpos=inverse(vc).astype('f');cnrm=g.read(gate,'NORMAL').copy();cid=g.read(gate,'indices')
at=np.unique(cid[w[cid].any(1)])
cnrm[at]=norm(cpos,cid)[at]
gattr=g.meshes[gate]['attributes']
cg=save(g,{gattr['POSITION']:cpos,gattr['NORMAL']:cnrm})
C=force(Field(A,''),local(cg.read(gate)),cg,gate)
# Main collar: attach to the existing SchoolBank eastern row indices, and meet
# every GateRoad edge vertex at the exact world-space coordinate.
X,Z=np.meshgrid(np.arange(-235.,-215.99,.25),np.r_[np.unique(vc[(vc[:,0]==-229.25)&(vc[:,2]>=-177.)&(vc[:,2]<-166.),2]),np.arange(-166.,-155.99,.5)],indexing='ij')
mask=(X>=-229.25)|(Z>=-166.)
x=X[mask];z=Z[mask]
def east(x,z):
    d=np.maximum(x+229.25,0.);l=13.25;u=np.clip(d/l,0.,1.)
    edge=C(R(-229.25,z));last=YN(R(-216.,z))-.28
    leftgrad=np.clip((edge-C(R(-229.50,z)))*4.,-1.45,-.28)
    rightgrad=np.clip((YN(R(-215.5,z))-YN(R(-216.5,z))),-.75,.08)
    h=mix(edge,last,u*u*(3-2*u)) + l*(leftgrad*u*(1-u)**2 - rightgrad*u*u*(1-u))
    h+=.16*np.sin(x*.58+z*.4)*np.sin(np.pi*u)**2
    base=YN(R(x,z))-.25
    h=mix(h,base,sm(8.,l,d))
    h=mix(h,base,(1-sm(-177.,-173.7,z))*sm(0.,2.75,d))
    h=mix(h,np.minimum(h,base+.21),1-sm(-177.,-175.7,z))
    return np.where(d<1e-6,edge,h)
E=east(x,np.minimum(z,-166.))
lc=C(R(np.minimum(x,-229.25),-166.))
h0=np.where(x<=-229.25,lc,east(x,-166.))
bZ=B(R(-235.,np.maximum(z,-166.)));b0=B(R(-235.,-166.))
yi=YN(R(x,z))
assert np.all(yi>-50)
N=h0+(bZ-b0)*(1-sm(-235.,-221.,x))
N=mix(N,yi-.23,sm(-165.9,-156.,z)*sm(-235.,-230.,x))
N=mix(N,yi-.24,sm(-220.,-216.,x)*sm(-166.,-163.,z))
N=mix(N,np.minimum(N,yi-.13),sm(-218.,-216.,x))
N=mix(N,np.minimum(N,yi-.14),sm(-158.,-156.,z))
HH=np.where(z<-166.,E,N)
HH=np.where(x==-235.,bZ,HH)
V=np.c_[x,HH,z].astype('f')
stitch=(x==-235.)
ib=np.array([np.flatnonzero((vb[:,0]==-235.)&(vb[:,2]==q))[0] for q in z[stitch]])
assert np.max(np.abs(vb[ib]-V[stitch]))<2e-5
P2=np.vstack((vb,V[~stitch])); ids=np.full(X.shape,-1,dtype=int)
ids[mask&(X==-235.)]=ib;ids[mask&(X!=-235.)]=np.arange(len(vb),len(P2))
cells=np.stack((ids[:-1,:-1],ids[:-1,1:],ids[1:,:-1],ids[1:,1:]),axis=-1)
even=(np.indices(cells.shape[:2]).sum(0)%2==0);valid=(cells>=0).all(2)
aa=cells[even&valid];cc=cells[(~even)&valid]
T=np.vstack([aa[:,[0,1,3]],aa[:,[0,3,2]],cc[:,[0,1,2]],cc[:,[1,3,2]]]).astype('u4')
TT=np.vstack((b.read(bank,'indices'),T))
nn=norm(P2,TT);nbase=b.read(bank,'NORMAL')
normal=np.vstack((nbase,nn[len(vb):]));normal[ib]=nn[ib]
sbidx=b.read(bank,'indices');bchanged=np.unique(sbidx[soft_b[sbidx].any(1)]);normal[bchanged]=nn[bchanged]
# Match cross-mesh normals exactly. GateRoad is rotated 180 degrees about Y.
gid={(round(float(v[0]),4),round(float(v[2]),4)):i for i,v in enumerate(vc) if (v[0]==-229.25 and v[2]>=-177.) or (v[2]==-166. and v[0]>=-235.)}
seamids=ids[mask&(((X==-229.25)&(Z<=-166.))|((Z==-166.)&(X<=-229.25)))]
gj=np.array([gid[tuple(np.round(P2[i,[0,2]].astype('d'),4))] for i in seamids])
assert np.max(np.abs(P2[seamids]-vc[gj]))<9e-6
normal[seamids]=cnrm[gj]*[-1.,1.,-1.]
basecol=b.read(bank,'COLOR_0')
newcol=np.array([.179,.298,.084])[None,:]*(1.+.062*np.sin(x*.44+z*.15)[:,None])
newcol=mix(newcol,basecol[np.array([ib[np.argmin(abs(z[stitch]-v))] for v in z])],(1-sm(-235.,-231.,x))[:,None])
colors=np.vstack((basecol,newcol[~stitch]))
# One pre-existing 47cm SchoolBank border edge was straight while the gate's
# edge follows its detailed verge. Split only that hidden bank edge, following
# GateRoad exactly without moving any campus/wall/entrance vertices.
u0,u1=16000,16125
assert np.allclose(vb[[u0,u1]][:,[0,2]],[[-282.97,-166.],[-282.5,-166.]])
nn0=np.flatnonzero((vc[:,2]==-166.)&(vc[:,0]>-282.969)&(vc[:,0]<-282.501))
nn0=nn0[np.argsort(vc[nn0,0])]
assert len(nn0)==4
ns=np.r_[u0,np.arange(len(P2),len(P2)+len(nn0)),u1]
assert tuple(TT[43647])==(u0,16126,u1)
fan=np.array([[j,16126,k]for j,k in zip(ns[:-1],ns[1:])],dtype='u4')
TT[43647]=fan[0];TT=np.vstack((TT,fan[1:]))
P2=np.vstack((P2,vc[nn0].astype('f')))
normal=np.vstack((normal,cnrm[nn0]*[-1.,1.,-1.]))
f0=(vc[nn0,0]-vb[u0,0])/(vb[u1,0]-vb[u0,0])
colors=np.vstack((colors,mix(basecol[u0],basecol[u1],f0[:,None])))
ab=b.meshes[bank]['attributes']
nb=save(b,{ab['POSITION']:P2,ab['NORMAL']:normal,ab['COLOR_0']:colors,b.meshes[bank]['indices']:TT})
def combine(source,withbank=True,withgate=True):
    ff=force(Field(A,''),gp,gus,gk)
    for k in source.meshes:
        if k.endswith('-col') and (withbank or k!=bank):force(ff,source.read(k),source,k)
    if withgate:force(ff,local(cg.read(gate)),cg,gate)
    return ff
FS=combine(nb)
report={'patch':{'added_vertices':len(P2)-len(vb),'added_triangles':len(TT)-len(b.read(bank,'indices')),'shared_school_vertices':len(ib),'matched_gate_vertices':len(seamids),'max_join_3d_m':float(np.linalg.norm(P2[seamids]-vc[gj],axis=1).max())},'boundaries':{},'trees':{}}
for w0,mm,k,v,f in [('SchoolBank',nb,bank,P2,combine(nb,False)),('GateRoad',cg,gate,local(cg.read(gate)),combine(nb,True,False)),('IslandGround',gus,gk,gp,force(fieldparts(nb),local(cg.read(gate)),cg,gate))]:
    h,d,t=boundary(v,mm,k,f)
    ix=(h[:,0]>-350)&(h[:,0]<-214)&(h[:,2]>-210)&(h[:,2]<-115)
    bad=ix&(d>.001)
    print(w0,'exposed',bad.sum(),'max',round(float(np.max(d[ix])),5),h[bad][:4].round(3).tolist())
    report['boundaries'][w0]={'n':int(ix.sum()),'bad_1mm':int(bad.sum()),'max_gap_m':round(float(max(d[ix])),6)}
# Sub-millimetre probes across all three arms of the L.
probes=[]
for a,b0 in [(R(-229.25,np.arange(-177.,-166.,.02)),[.0001,0]),(R(-235.,np.arange(-166.,-156.,.02)),[.0001,0]),(R(np.arange(-235.,-229.24,.02),-166.),[0,.0001]),(R(np.arange(-253.,-250.,.02),-166.),[0,.0001]),(R(-347.,np.arange(-172.,-166.,.02)),[.0001,0])]:
    before=abs(F(a+b0)-F(a-b0));after=abs(FS(a+b0)-FS(a-b0))
    print('probe',a[np.argmax(after)],round(float(after.max()),6))
    probes.append([len(a),round(float(max(before)),5),round(float(max(after)),5)])
report['probes']=probes
print('seam probes',probes)
print('patch',report['patch'])
print('y,visible gradient',P2[T].min((0,1)),P2[T].max((0,1)),np.percentile(nn[len(vb):,1],[0,1,10,50]))
dump('trial.json',report)
# Survey root centers plus sixteen interpolations on every side of every cap.
def root_heights(root):
    mid=root.mean(1)
    edge=root[:,:,None,:]+(np.roll(root,-1,axis=1)-root)[:,:,None,:]*np.arange(0.,1.,1/16.)[None,None,:,None]
    return mid,mid[:,1]-FS(mid),(edge[:,:,:,1]-FS(edge)).max((1,2))
def root_report(k,old,new):
    a,ao,ar=root_heights(old);d,do,dr=root_heights(new)
    out=dict(groups=len(old),airborne_centres_before=int((ao>0).sum()),root_rings_exposed_before=int((ar>0).sum()),
         max_above_before_m=float(ao.max()),max_edge_above_before_m=float(ar.max()),
         airborne_centres_after=int((do>0).sum()),root_rings_exposed_after=int((dr>0).sum()),
         max_above_after_m=float(do.max()),max_edge_above_after_m=float(dr.max()))
    print(k,out)
    assert out['airborne_centres_after']==0 and out['root_rings_exposed_after']==0
    report['trees'][k]=out
# SchoolApproach: baked trunk plus five terminal branches and individual sprays.
ma=obj('SchoolApproach');ka='SchoolBark';pa=ma.read(ka).copy();ta=ma.read(ka,'indices')
ix=np.flatnonzero((ta[:-5,0]==ta[4:-1,0])&(ta[:-5,0]!=ta[5:,0]));starts=ta[ix[::2],0].astype(int)
end=np.r_[starts[1:],len(pa)];assert len(starts)==189
forest=data('school_green');spr=np.array(forest,dtype=float)
aix=starts[:,None]+np.arange(7)
old=pa[aix];rt,core,outer=root_heights(old)
ais=np.flatnonzero((core>0.)|(outer>0.))
modified=set()
for j in ais:
    s0=int(starts[j]);s1=int(end[j]);assert s1-s0==192
    off=min(-.64-core[j],-.13-outer[j])
    assert (-350<rt[j,0]<-227 and -170<rt[j,2]<-103)
    # Derive the matching crown records from the actual 5-point terminal rings,
    # never assume every group survived old partial culls or index remaps.
    ii=s0+47+np.arange(5)[:,None]*30+np.arange(5)
    tips=pa[ii].mean(1)
    dd=np.linalg.norm(tips[:,None]-spr[None,:,:3],axis=2);ti=dd.argmin(1)
    assert dd.min(1).max()<.0015 and len(set(ti))==5 and not (set(ti)&modified)
    assert np.min(ta[(ta>=s0).any(1)&(ta<s1).any(1)])>=s0 and np.max(ta[(ta>=s0).any(1)&(ta<s1).any(1)])<s1
    modified.update(ti)
    pa[s0:s1,1]+=off
    spr[ti,1]=np.round(spr[ti,1]+off,5)
    assert np.linalg.norm(pa[ii].mean(1)-spr[ti,:3],axis=1).max()<.0015
root_report(ka,old,pa[aix]);report['trees'][ka]['paired_crowns']=len(modified)
# Distinct 6-spray shrubs have a measurable basal puff: width=.73h, height=.49h.
# Only recognized groups hovering above the school bank are lowered in world Y.
shrub=np.flatnonzero((abs(.73*spr[:,4]-.49*spr[:,3])<.001)&(abs(.73*spr[:,5]-.72*spr[:,3])<.001))
shifts=[]
for j in shrub:
    if not (-355<spr[j,0]<-212 and -209<spr[j,2]<-102):continue
    h=spr[j,3]/.73
    assert abs(spr[j-1,1]-spr[j,1]-.8*h)<.003 and np.linalg.norm(spr[j-1,[0,2]]-spr[j,[0,2]])<.18
    dy=FS(spr[j,:3])-(spr[j,1]-.2*h)
    if dy>-.05 and not (dy>.05 and abs(FS(spr[j,:3])-F(spr[j,:3]))>.01):continue
    ids0=np.arange(j-5,j+1)
    assert not (set(ids0)&modified)
    spr[ids0,1]=np.round(spr[ids0,1]+dy,5)
    modified.update(ids0);shifts.append([int(j),round(float(dy),4)])
report['trees']['reattached_shrubs']=shifts
for j in modified:forest[j][1]=float(spr[j,1])
dump('school_green.json',forest)
ma2=save(ma,{ma.meshes[ka]['attributes']['POSITION']:pa})
# LowerPoolLane centers are already embedded. On steep banks five *rings* show
# a lower edge in the air. Extend only the bottom tube, preserving the top cap,
# forks and all leaf coordinates and leaving every other material untouched.
ml=obj('LowerPoolLane');kl='ForestBark';pl=ml.read(kl).copy();tl=ml.read(kl,'indices')
lis=np.arange(0,len(pl),300);assert len(lis)==214
lix=lis[:,None]+np.arange(8)
old=local(pl[lix]);rt,core,outer=root_heights(old)
affected=[]
for j in np.flatnonzero(outer>0):
    base=int(lis[j]); idx=base+np.arange(48)
    # Include both cap and duplicated low side-face vertices of the first tube.
    ring=pl[base:base+8]
    same=np.linalg.norm(pl[idx,None]-ring[None],axis=2).min(1)<.0001
    assert same.sum()==24
    pl[idx[same],1]-=outer[j]+.11
    affected.extend(idx.tolist())
nl=ml.read(kl,'NORMAL').copy();nl[affected]=norm(pl,tl)[affected]
assert np.all(np.linalg.norm(nl[affected],axis=1)>.95)
root_report(kl,old,local(pl[lix]))
al=ml.meshes[kl]['attributes']
ml2=save(ml,{al['POSITION']:pl,al['NORMAL']:nl})
# Separate old decorative 30-trunk strip, with canopy clumps planted as a mass,
# not 1:1. Quantize edits to the first 30 seven-sided tubes and their own
# 78-lobe western strip. No other AnimeTerrainDressing data should be touched.
md=obj('AnimeTerrainDressing');kd='TimberWood';pd=md.read(kd).copy();td=md.read(kd,'indices')
dis=np.arange(30)*42;dix=dis[:,None]+np.arange(7)
old=pd[dix];rt,core,outer=root_heights(old)
assert np.all((rt[:,0]>-355)&(rt[:,0]<-320)&(rt[:,2]>=-161)&(rt[:,2]<-104))
sft=[]
for j in np.flatnonzero(outer>0):
    i0=int(dis[j]);i1=i0+42
    ti=td[((td>=i0)&(td<i1)).any(1)]
    assert ti.min()>=i0 and ti.max()<i1 and len(ti)==24
    dy=min(-.50-core[j],-.13-outer[j])
    sft.append(dict(start=i0,count=42,delta_y=float(dy),root_mean=rt[j].tolist()))
    pd[i0:i1,1]+=dy
root_report('AnimeTerrainDressing_TimberWood_school_only',old,pd[dix])
# The old decorative forest is a painted canopy, *not* a set of individual
# tips. Re-use exactly its own first 78 brush clumps for the same 30 trees.
# Assign a top clump per tree, retaining original color/diameter/yaw.
sprites=data('anime_terrain_sprays')
puffs=np.array(sprites[:78],float);orig=puffs.copy()
assert np.all((puffs[:,0]>-356)&(puffs[:,0]<-318)&(puffs[:,2]>-163)&(puffs[:,2]<-103))
cylroot=pd[dix].mean(1);cyltop=pd[dix+7].mean(1)
distxz=np.linalg.norm(cyltop[:,None,[0,2]]-puffs[None,:,[0,2]],axis=2)
cost=distxz+.18*abs(cyltop[:,None,1]-puffs[None,:,1])
used=set();assign={}
for j in np.argsort(-cost.min(1)):
    c0=next(int(q) for q in np.argsort(cost[j]) if int(q) not in used)
    used.add(c0);assign[int(j)]=c0
    # Pull crown center to within a small, asymmetric brush offset of the trunk.
    off=puffs[c0,[0,2]]-cyltop[j,[0,2]]
    puffs[c0,[0,2]]=cyltop[j,[0,2]]+off*min(.51,.73/max(.01,np.linalg.norm(off)))
    puffs[c0,1]=cyltop[j,1]-.48+.15*np.sin(j*2.14)
# Other brush rows are either verge thickets or lower lobes attached to a tree.
# Prefer their own XZ if grounded; never drop an unsupported blob in mid-air.
for j in range(len(puffs)):
    if j in used:continue
    q=puffs[j];floor=FS(q[:3])
    if q[1]-.40*q[4] <= floor:continue
    d=distxz[:,j];m=int(np.argmin(d))
    if d[m]<=4.85 and (q[1]-floor)>.45*q[4]+.42:
        # Move toward the actual tilted trunk by the smallest necessary amount.
        p0=cylroot[m];p1=cyltop[m]; yy=np.clip(q[1],p0[1]+2.45,p1[1]-1.4)
        loc=mix(p0,p1,(yy-p0[1])/(p1[1]-p0[1]))
        rel=q[[0,2]]-loc[[0,2]]
        q[[0,2]]=loc[[0,2]]+rel*min(1.,.26*q[3]/max(.01,np.linalg.norm(rel)))
        q[1]=yy
    else:
        q[1]=floor+.282*q[4]
newrows=[]
for i in range(len(puffs)):
    if np.linalg.norm(puffs[i]-orig[i])<1.e-7:continue
    cur=sprites[i].copy()
    for j in range(3):cur[j]=round(float(puffs[i,j]),5)
    newrows.append(dict(index=i,old=sprites[i],new=cur))
    sprites[i]=cur
# Every top is inside its paired existing spray and valid. No billboards added.
gaps=[float(np.linalg.norm((puffs[c,:3]-cyltop[m])/puffs[c,3:6])) for m,c in assign.items()]
assert max(gaps)<.34
report['trees']['painted_caps_normalized_max']=round(max(gaps),4)
dump('anime-school-delta.json',dict(mesh=kd,rule='Validate 42-vertex cylinder ranges and first-7 mean positions, then change only Y by delta. Translation preserves normals. Update POSITION bounds. Replace only matching spray records by index and old tuple.',edits=sft,sprays=newrows))
print('shrubs',shifts,'art shifts',len(sft),'painted lobes',len(newrows),'top norm',max(gaps))
dump('trial.json',report)
# The new collar grows upward at two dynamic planting anchors and thirteen
# bracken sites. Re-pin only these rows; no rim, dam or path coordinates change.
woods=data('school_forest')
lift={}
for name in ('trees','bracken'):
    q=np.array(woods[name])[:,:3]
    ix=np.flatnonzero(abs(FS(q)-F(q))>.001)
    lift[name]=ix.tolist()
    for j in ix:
        assert FS(q[j])>5.51
        woods[name][j][1]=round(float(FS(q[j])),5)
dump('school_forest.json',woods)
report['trees']['dynamic_bank_pins']=lift
dump('trial.json',report)
