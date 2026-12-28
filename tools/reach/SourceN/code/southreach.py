#!/usr/bin/env python3
"""N south reach. Offline data-only patch in a private output tree.
Call through the parent rebuild.py with the M source and an empty target.
Never import via hillside/common (that module writes to the input project).
Outputs the modified files only. Do not overlay a live directory.
"""
import argparse,sys,math,json,hashlib,copy,os,re,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
sys.dont_write_bytecode=True
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument("project",type=Path);ap.add_argument("output",type=Path)
args=ap.parse_args();P=args.project.resolve(strict=True);O=args.output.resolve()
assert not O.is_relative_to(P) and not P.is_relative_to(O)
A=P/'assets/village';B=O/'assets/village'
assert not O.exists(), "Choose an empty directory"
for f in ('assets/village','scripts','lighting','tests','measure'): (O/f).mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(P/'tools'),str(P/'tools/westcape'),str(P/'lighting')]
import ground_sampler as gs
from ground_sampler import GLB
import west_headland_i as wt
from anime_mesh_lib import MeshBuilder,shade
import build_maps as bm
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_bytes())
def write(path,obj):path.write_text(json.dumps(obj,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
def arc(p):return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(p)[:,[0,-1]],axis=0),axis=1))]
def sf(a,b,u):
    t=np.clip((u-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def mix(a,b,w):return a+(b-a)*w
def npvis(p):return np.round(p,5).tolist()
def normalize(p):return p/np.maximum(1e-10,np.linalg.norm(p,axis=-1,keepdims=True))
report={}
G='IslandGround-col';C='KamomeSolids-colonly'
V=np.array([-212.,0.,146.]);V2=V[::2]
def shift(a):
    p=np.array(a,float); assert p.shape[-1] in (2,3,4)
    p[...,:min(3,p.shape[-1])]+=V2 if p.shape[-1]==2 else V
    return npvis(p)
meta=read(A/'kamome_route_waypoints.json')
k0=np.array(meta["walk_waypoints"])
fixed=GLB(A/'KamomeCove.glb')
assert sha(A/'KamomeCove.glb')=='c4eb881329ec9cdafb86d4ed1794ba80cf61daceb0b44fc3a9d256b9d4265f16','K6 segment ranges require the supplied J/K/L original cove'
import shutil
import reach_api as api
here=Path(__file__).resolve().parent
camp_source=here.parent/'aoN-camp';pool_source=here.parent/'aoN-pond'
sys.path.insert(0,str(pool_source))
import pond
os.environ['SEAWALL_FIELD_MODULE']=str(here/'probe.so')
from seawall_surface import Field
seam=fixed.read('EarthRock')[fixed.read('EarthRock','indices')[207,:2]].astype(float)
a0=seam.mean(0)
assert np.linalg.norm(a0-k0[6])<.036 and abs(np.linalg.norm(np.diff(seam,axis=0))-3.32)<.0001
# A traversable forest, not a narrow track extruded over open sea. Main neck
# departs on the old facing. Cross the breast, turn past a high saddle and
# descend into a flatter bowl, tucked well before any iron or railway.
controls=np.array([a0,[-225.74,18.77,130.83],[-223.5,19.49,133.73],[-224.02,21.2,139.22],
 [-229,23.68,147],[-237.5,23.7,151],[-247.04,22.9,152],
 [-257.85,22.84,155.12],[-260.9,24.11,164.94],[-260.51,25.50,173.26],
 [-258.03,26.4,182.89],[-260.51,27.09,195.8],[-267.2,27.11,204.93],
 [-281.57,26.24,214.19],[-290.96,25.4,225.1],[-294.23,24.32,236.73],
 [-299.68,24.06,245.06],[-314.72,24.86,251.56],[-327.52,26.71,252.02],
 [-341.63,28.25,249.36],[-351.43,28.35,251.32],[-360.93,27.75,258.39],
 [-373.32,26.8,260.62],[-388.44,25.94,258.41],[-401,23.1,252],[-412,20.,247],
 [-426,17.3,249],[-440,15.34,247],[-452,14.2,245],[-463,12.96,248],
 [-468,12.42,254],[-467.12,12.84,259.46],[-464.15,13.63,263.8],k0[0]+V])
def spline(q,step):
    # Chord-length cubic Hermite, then resampled at uniform horizontal chainage.
    q=np.array(q,float);s=arc(q);m=np.gradient(q,s,axis=0)
    parts=[]
    for i,(a,b) in enumerate(zip(q,q[1:])):
        h=s[i+1]-s[i];t=np.arange(0,h,.11)[:,None]/h
        parts.append((1.-3*t*t+2*t**3)*a+(3*t*t-2*t**3)*b+h*(t-2*t*t+t**3)*m[i]+h*(t**3-t*t)*m[i+1])
    raw=np.vstack(parts+[q[-1:]]);s=arc(raw)
    steps=np.linspace(0,s[-1],int(np.ceil(s[-1]/step))+1)
    return np.column_stack([np.interp(steps,s,raw[:,j]) for j in range(raw.shape[1])])
W=spline(controls,1.18);S=arc(W)
side=normalize(np.gradient(W[:,::2],axis=0)[:,::-1]*[-1.,1.])
side[[0,-1]]=(seam[1]-seam[0])[::2]/3.32
def nearest(x,z,line=W,radius=34):
    """Chainage, elevation and signed offset. Bounded windows, no KD-tree dependency."""
    shape=x.shape;d=np.full(shape,1e6);along=np.zeros(shape);h=np.zeros(shape);off=np.zeros(shape)
    cum=arc(line)
    for i,(a,b) in enumerate(zip(line,line[1:])):
        u,y,v=b-a;L=math.hypot(u,v)
        keep=(abs(x-a[0])<radius+L)&(abs(z-a[2])<radius+L)
        if not keep.any():continue
        dx=x[keep]-a[0];dz=z[keep]-a[2]
        t=np.clip((dx*u+dz*v)/(L*L),0,1)
        gap=np.hypot(dx-u*t,dz-v*t);ok=gap<d[keep]
        d[keep]=np.minimum(d[keep],gap)
        along[keep]=np.where(ok,cum[i]+L*t,along[keep])
        h[keep]=np.where(ok,a[1]+y*t,h[keep])
        off[keep]=np.where(ok,(u*dz-v*dx)/L,off[keep])
    return d,along,h,off
report['inserted_length']=float(S[-1]);print('K6 reach',round(S[-1],3),'slope',np.max(abs(np.diff(W[:,1])/np.diff(S))),flush=True)
# Move one intact assembly. Keep the first 38 faces of ground
# collision and the matching grass/earth at the old landing. No iron,
# posts, shed, fork, lights, secret entrance or ship in the old forest.
for path in ('KamomeCove.glb','CampGrounded.glb'):
    shutil.copyfile(camp_source/path,B/path)
for path in ('RainPool.glb','pond_bed.gdshaderinc','pond_mirror.gdshader','pond_detail.gdshader','pond_setup.gd'):
    shutil.copyfile(pool_source/path,(B if path.endswith('.glb') else O/('scripts' if path.endswith('.gd') else 'lighting'))/path)
boar_source=here.parent/'aoN-boar'
shutil.copyfile(boar_source/'YoungBoar.glb',B/'YoungBoar.glb')
import move_bark
report['bark']=move_bark.move(A,B,V)
camp=read(camp_source/'placement.json')
assert np.linalg.norm(api.CAMP+V-camp['world_origin'])<.0001
for label,path in [('no_tents','KamomeCove'),('camp','CampGrounded'),('pool','RainPool'),('boar','YoungBoar')]:
    report[label]=sha(B/(path+'.glb'))
bed=MeshBuilder(848260)
for label,ranges in [('EarthRock',[(0,209),(267,269),(5040,5120)]),('GrassTerrain',[(0,328),(6042,6074)]),(C,[(0,40),(4394,4506)])]:
    idx=np.concatenate([fixed.read(label,'indices')[start:stop].ravel() for start,stop in ranges])
    v,n,c= [fixed.read(label,k)[idx,:3] for k in ['POSITION','NORMAL','COLOR_0']]
    bed.groups[label if label!=C else 'Landing-colonly']=[v.tolist(),n.tolist(),(c/255.).tolist(),list(range(len(idx)))]
write(O/'measure/track.json',npvis(np.vstack([k0[:6],W,k0[1:42]+V])))
# Main island only. The original outer walk, western orchard and cape remain on
# their original banks. The new coast wraps south of the finger that carries
# the public orchard walk; the water gap must not become dry causeway.
outline=np.asarray([
 (-205.,153.),(-207.,167.),(-210.,181.),(-209.,194.),(-214.,204.),
 (-222.,209.),(-223.,218.),(-231.,228.),(-237.,230.),(-244.,233.),
 (-247.,242.),(-245.,251.),(-248.,261.),(-256.,268.),(-263.,273.),
 (-267.,283.),(-278.,291.),(-286.,290.),(-294.,287.),(-305.,288.),
 (-314.,294.),(-324.,296.),(-334.,291.),(-345.,290.),(-351.,292.),
 (-357.,302.),(-367.,309.),(-383.,312.),(-397.,318.),(-405.,325.),
 (-415.,336.),(-423.,338.),(-431.,334.),(-439.,328.),(-444.,320.),
 (-450.,313.),(-453.,310.),(-460.,307.),(-476.,303.),(-504.,301.),
 (-524.,305.),(-541.,311.),(-552.,304.),(-560.,304.),(-568.,298.),
 (-571.,290.),(-577.,284.),(-575.,274.),(-578.,263.),(-578.,254.),
 (-583.,245.),(-579.,237.),(-572.,233.),(-569.,228.),(-560.,223.),(-551.,222.),(-539.,222.),
 (-532.,214.),(-523.,211.),(-513.,211.),(-501.,216.),(-491.,216.),
 (-477.,209.),(-466.,211.),(-453.,220.),(-448.,226.),(-437.,229.),
 (-423.,228.),(-413.,232.),(-402.,231.),(-394.,235.),(-377.,231.),
 (-363.,226.),(-359.,219.),(-354.,215.),(-345.,216.),(-337.,219.),
 (-329.,213.),(-327.,203.),(-329.,193.),(-325.,186.),(-313.,180.),
 (-307.,171.),(-308.,164.),(-314.,156.),(-319.,144.),(-322.,133.),
 (-302.,129.),(-266.,136.),(-242.,137.),(-226.,144.),(-205.,153.)
])
wt.OUTLINE=outline
ground=GLB(A/'ground.glb');oldgrid=gs.grid(ground.read(G))
def old_y(x,z):return gs.sample_field(oldgrid,gs.XS,gs.ZS,x,z)
def elevation(x,z,old):
    sin=np.sin;cos=np.cos
    def hill(a,b,wx,wz,t=.0):
        return np.exp(-((x-a+t*(z-b))/wx)**2-((z-b)/wz)**2)
    sd=wt.sdf(x,z)
    q=(.42*sin(.61*x+.37*z)+.28*sin(.36*x-.7*z)+.16*cos(1.12*x+.84*z))
    sd=sd+q
    rough=.84*sin(x*.157+z*.084)+.76*cos(z*.209-x*.057)+.24*cos(x*.29+z*.22)+.122*sin(z*.67-x*.424)+.034*cos(1.07*x-.66*z)
    # Pine shoulder above the old estuary, two water-parted knuckles, then
    # a backlit woodland bowl that drops to the final crossing.
    spine=(21.1+8.2*hill(-275,174,27,49,.26)+6.75*hill(-241,202,30,24)
          +18.91*hill(-295,194,26,37,.42)+9.76*hill(-321,240,54,33,-.47)
          +10.34*hill(-363,278,58,31,.48)+10.85*hill(-434,258,46,29,.16)
          +8.82*hill(-516,248,47,35,.2)+5.68*hill(-536,286,25,24,.28)
          -7.6*hill(-278,253,18,31,-.33)-9.4*hill(-396,289,27,25,-.19)
          +1.37*rough+.8*sin(x*.116-z*.067))
    shore=sd*(.93+.15*sin(.077*x+.16*z)+.16*cos(.10*x-.16*z)+.26*sf(227.,242.,z))
    bulk=wt.smin(spine,shore,5.42)
    bulk=np.where(sd>0,bulk,np.maximum(-5.3,sd*.635))
    dist,s,rh,side0=nearest(x,z)
    # Height is gently graded over a 12–31m apron on BOTH sides; the
    # physically walkable side terrain is not just a projecting plank.
    breadth=11.+7.9*(.5+.5*sin(.036*s+.58))+.62*rough+6.44*hill(-329,256,42,27)
    cross=(.139*sin(.031*s-.68)+.071*cos(.061*s+.2))*side0
    floor=rh+cross*.8+rough*(.027+.365*sf(3.,14.,dist))
    floor-=.68*sf(8.,24.,dist)*sin(side0*.175+.39)
    broad=mix(bulk,floor,sf(breadth+11.,3.,dist)*sf(2.1,8.,sd))
    # Copy natural terrain through the assembled grotto, rill, store
    # yard and railway. The final triangle diagonals also match their source.
    x0=x-V[0];z0=z-V[2]
    old2=old_y(x0,z0);li=np.nan_to_num(old2,nan=-4.5)
    stamp=sf(-361.,-331.,x0)*sf(-191.,-206.,x0)*sf(73.,101.,z0)*sf(174.,161.,z0)
    protected=(x0>=-313.)&(x0<=-202.)&(z0>=101.)&(z0<=160.)
    stamp=np.where(protected,1.,stamp)
    broad=mix(broad,li,stamp)
    # Shoreline outside the mouth stays submerged, as on L. The cove GLB
    # provides its own shingle, sea arch, rock walls, deck and passage.
    taper=sf(142.,153.,z0)*sf(-191.,-220.,x0)*sf(-366.,-338.,x0)
    broad=mix(broad,np.minimum(broad,li),taper)
    broad=mix(broad,api.prep_ground(x0,z0,broad),sf(.5,9.,sd))
    # Descending reach joins the original apron at K0. Blend the last
    # 24 m into its slope without making a fork between the two banks.
    end=S[-1]-s
    terminal=sf(1.,5.,s)*sf(12.,3.,dist)*sf(280.,248.,s)*(1.-sf(3.,5.,dist)) + sf(33.,3.,end)*sf(10.,3.,dist)
    broad=mix(broad,floor-.044,terminal)
    broad=mix(broad,floor-.011,sf(19.,6.,end)*sf(8.,3.,dist))
    broad=mix(broad,floor,sf(3.,11.,s)*sf(8.,3.,dist)*sf(7.,15.,end))
    broad=np.where((end<3.0)&(dist<3.3),np.minimum(broad,li),broad)
    # J's hidden lower approach and H's old landing stay unchanged. Morph
    # only the empty side of the hillside into the incoming headland.
    cut=sf(131.,156.,z)*sf(-329.,-303.,x)*sf(-200.,-232.,x)
    weight=sf(0.,7.,sd)*cut
    oldfilled=np.nan_to_num(old,nan=-5.)
    neck=sf(185.,171.,z)*sf(-354.,-340.,x)
    broad=mix(broad,oldfilled,neck*(1.-weight))
    hnear=sf(175.,154.,z)*sf(-247.,-235.,x)
    shape=sf(10.,2.8,dist)*sf(1.,4.,s)*sf(127.5,132.,z)
    broad=mix(broad,floor,shape*sf(192.,167.,z))
    keep=(z<189.)&(x>-350.)&(sd<0.)&np.isfinite(old)
    broad=np.where(keep&~((dist<7.)&(z>=130.)),np.maximum(oldfilled,broad),broad)
    # Never affect the south settlement, western orchard or F162 access.
    active=(sd>-9.5)&(z>=134.)
    active|=(dist<9.5)&(z>=130.)&(x>=-230.)&(x<=-214.)
    join=(x>=-230.)&(x<=-226.)&(z>=130.)&(z<=132.)
    broad=np.where(join,17.887+.239*(.9962*(x+229.48)+.0865*(z-129.69)),broad)
    active &= ~((z<175)&(x>=-205))
    active &= ~((z<235)&(x<-350)&np.isfinite(old))
    active &= ~((x<=-228.)&(z<=130.))
    adj=np.where(active,broad,old)
    # Retain gullies and coves but avoid a literal extrusion along the
    # previous cliff. Erode the exposed seam, respecting the foot grade.
    smooth=active&~protected&(sd>1.)&(dist>2.25)
    alpha=sf(2.25,6.,dist)*sf(.4,7.0,sd)*sf(.5,12.,np.abs(x0+311))
    alpha*=.28+.63*sf(200.,156.,z)
    alpha*=1.-sf(29.,16.,np.hypot(x0+334.,z0-107.))
    alpha*=1.-sf(14.,6.,np.hypot(x0+323.5,z0-127.6))
    for _ in range(12):
        base=np.nan_to_num(adj,nan=-4.5)
        av=sum(np.roll(base,i,axis=j) for i in (-1,1) for j in (0,1))*.25
        adj=np.where(smooth,mix(adj,av,alpha),adj)
    return adj,sd,np.zeros_like(sd),rough
# Use the supplied untouched GLB repack routine. Replace only the numerical
# extent and geology callbacks. Rebuild original IslandGround-col normals
# for changed cells and their complete neighbours, not unrelated surfaces.
import inspect
code=inspect.getsource(wt.make_ground)
code=code.replace('np.arange(-434.,-336.,2)','np.arange(-596.,-182.,2)').replace('np.arange(122.,240.,2)','np.arange(112.,348.,2)')
code=code.replace('assert not np.isfinite(old[(z>186)&(x<-352)]).any()', 'assert not np.isfinite(old[(z>235)&(x<-352)]).any()')
code=code.replace('sf(.002,.73,Y-np.nan_to_num(old[change]))','sf(.002,.73,np.abs(Y-np.nan_to_num(old[change])))')
code=code.replace('u=q[qadd]','odd^=(x[:-1,:-1][qadd] < -407.)&(z[:-1,:-1][qadd]>234.);u=q[qadd]')
wt.relief=elevation
exec(code,vars(wt))
report['ground']=wt.make_ground(A/'ground.glb',B/'ground.glb',gs)
soil=GLB(B/'ground.glb')
newgrid=gs.grid(soil.read(G))
def terrain(x,z):return gs.sample_field(newgrid,gs.XS,gs.ZS,x,z)
print('ground',report['ground'],'max bed delta',np.nanmax(terrain(W[:,0],W[:,2])-W[:,1]),flush=True)


# Fold the last 1.9m under the earth. This is the first half of L's
# untracked soil bed, not relocated iron. J's existing foot grade is exact.
coarse=Field(B,'ground')
for tag,first in [('EarthRock',209),('Landing-colonly',38)]:
    points=bed.groups[tag][0]
    for j in range(first*3,(first+2)*3):
        if points[j][0]>-226.2:
            points[j][1]=min(points[j][1],coarse(np.asarray(points[j]))-.045)
assert np.max(np.abs(np.array(bed.groups['EarthRock'][0][207*3:211*3])-np.array(bed.groups['Landing-colonly'][0][36*3:40*3])))<1e-6
# Quarter-metre native pool and meadow. The perimeter shares exact original
# coarse vertices only (there is no T-junction). A strip of triangles transitions
# from the 2m outer edge to the fine interior; there is NO overlapping base.
def basin():
    lo=np.array([-352.,90.])+V2;hi=np.array([-314.,136.])+V2
    base=Field(B,'ground')
    P0=soil.read(G);F0=soil.read(G,'indices');C0=soil.read(G,'COLOR_0')
    ctr=P0[F0][:,:,::2].mean(1)
    cut=((ctr>lo)&(ctr<hi)).all(1)
    assert int(cut.sum())==int(np.prod((hi-lo)/2)*2)
    vt=P0[:,::2]
    on=((vt>=lo)&(vt<=hi)).all(-1)&(((vt==lo)|(vt==hi)).any(-1))
    border=np.where(on)[0]
    ncoarse=len(border)
    assert ncoarse==int(np.sum(hi-lo))
    # All outer points are identically rounded from the original GLB.
    pts=vt[border].tolist()
    xx,zz=np.meshgrid(np.arange(lo[0]+.25,hi[0],.25),np.arange(lo[1]+.25,hi[1],.25),indexing='ij')
    ix=np.arange(xx.size).reshape(xx.shape)+ncoarse
    pts=np.vstack([pts,np.column_stack([xx.ravel(),zz.ravel()])])
    f=np.stack([ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]],axis=-1).reshape(-1,4)
    odd=np.sum(np.indices((xx.shape[0]-1,xx.shape[1]-1)),axis=0).ravel()%2==1
    tri=np.where(odd[:,None,None],f[:,[[0,1,3],[1,2,3]]],f[:,[[0,1,2],[0,2,3]]]).reshape(-1,3).tolist()
    for axis,end,inside in [(0,lo[0],ix[0,:]),(0,hi[0],ix[-1,:]),(1,lo[1],ix[:,0]),(1,hi[1],ix[:,-1])]:
        edge=np.flatnonzero(pts[:ncoarse,axis]==end);other=1-axis
        edge=edge[np.argsort(pts[edge,other])]
        j=0
        for i in range(len(edge)-1):
            mid=.5*(pts[edge[i],other]+pts[edge[i+1],other])
            while j+1<len(inside) and pts[inside[j+1],other]<=mid:
                tri.append([edge[i],inside[j],inside[j+1]]);j+=1
            tri.append([edge[i],edge[i+1],inside[j]])
        while j+1<len(inside):
            tri.append([edge[-1],inside[j],inside[j+1]]);j+=1
    tri=np.array(tri)
    x,z=(pts-V2).T
    y=base(pts)
    assert min(y)>-5.5
    # Corridor by the old glade. The tents' horizontal datum is ADDED
    # only once. The pond edge uses the exact geometry function of the kit.
    a=api.POND;b=api.CAMP
    bridge=np.clip((z-115.5)/14.1,0,1)
    wx=sf(6.7,1.3,abs(x-(-332.85+4.*bridge)))
    goal=16.82+1.52*bridge+.084*np.sin(x*.95+z*.87)
    y=mix(y,goal,wx*sf(114.,119.,z)*sf(134.,128.,z))
    dx=np.maximum(np.abs(x-b[0])-5.18,0)
    dz=np.maximum(np.abs(z-b[2])-3.35,0)
    tent=sf(3.,.0,np.hypot(dx,dz))*sf(-314.5,-318.,x)*sf(134.5,131.35,z)
    y=mix(y,api.camp_ground(x,z),tent)
    y=mix(y,18.54+.1*(x+318.4)+.035*(130.5-z),sf(.1,.41,x+318.72)*sf(-316.2,-318.,x)*sf(2.9,.45,abs(z-130.16)))
    y=pond.stamp(y,x-a[0],z-a[2],a[1])
    # Preserve the original terminal edges at their exact heights.
    assert np.max(abs(y[:ncoarse]-P0[border,1]))<2e-5
    pos=np.c_[pts[:,0],y,pts[:,1]].astype('f4')
    p=pos[tri].astype(float);u=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    rev=u[:,1]<0
    tri[rev]=tri[rev,::-1];u[rev]*=-1
    assert np.min(u[:,1])>0. and abs(np.sum(u[:,1])*.5-np.prod(hi-lo))<.001
    edges=np.sort(np.vstack([tri[:,[j,(j+1)%3]] for j in range(3)]),axis=1)
    E,counts=np.unique(edges,axis=0,return_counts=True)
    assert np.max(counts)==2 and (counts==1).sum()==ncoarse and np.max(E[counts==1])<ncoarse
    n=np.zeros_like(pos,float)
    for j in range(3):np.add.at(n,tri[:,j],u)
    n=normalize(n);n[:ncoarse]=soil.read(G,'NORMAL')[border]
    vals=np.empty((len(gs.XS),len(gs.ZS),3),float);vals[:]=.25
    vals[np.searchsorted(gs.XS,vt[:,0]),np.searchsorted(gs.ZS,vt[:,1])]=C0
    c=np.column_stack([gs.sample_field(vals[:,:,j],gs.XS,gs.ZS,pts[:,0],pts[:,1]) for j in range(3)])
    c=mix(c,np.array([.247,.211,.111]),(.49*tent)[:,None])
    c[:ncoarse]=C0[border]
    bed.groups['BasinEarth-col']=[pos.tolist(),n.tolist(),c.tolist(),tri.ravel().tolist()]
    assert np.isfinite(pos).all()
    wt.repack(soil,{soil.meshes[G]['indices']:F0[~cut].reshape(-1,1)},B/'ground.glb')
    report['basin']=dict(cut=int(cut.sum()),faces=len(tri),boundary_edges=ncoarse,
      patch_area_m2=float(np.prod(hi-lo)),step=.25,horizontal_seam_max=0.,overlap_triangles=0)
    print('basin',report['basin'],flush=True)
basin()
# Fire, stakes and seats have low independent contacts; the route passes
# between tents instead of being sealed by an invisible full-width box.
for i,(u,v,r) in enumerate(camp['blockers']):
    x,y,z=np.asarray(camp['world_origin'])+[u,api.H(u,v),v]
    h=(1.27,1.21,.41,.55,.56,.29)[i]
    bed.tube('CampBlockers-colonly','666666',(x,y-.17,z),(x,y+h,z),r,12,r*.94,True)
for x0,z0,rx,rz,h in camp['rocks']:
    if h<.5:continue
    x,y,z=np.asarray(camp['world_origin'])+[x0,api.H(x0,z0),z0]
    bed.tube('CampBlockers-colonly','666666',(x,y-.15,z),(x,y+h*.84,z),min(rx,rz)*.91,9,min(rx,rz)*.78,True)
bed.export(B/'SouthReach.glb')
base=Field(B,'ground SouthReach')
def layer(field,file,keys=None,offset=0.):
    g=GLB(B/(file+'.glb'))
    for name in g.meshes:
        if (keys is None and name.endswith('-colonly')) or (keys and name in keys):
            field.add(name,g.read(name)[g.read(name,'indices')]+offset)
solid=Field(B,'ground SouthReach')
layer(solid,'SouthReach')
layer(solid,'SettlementSupport')
layer(solid,'KamomeCove',offset=V)
layer(solid,'RainPool',offset=api.POND+V)
def grade(q,field=solid):
    p=np.asarray(q,float)
    return np.column_stack([p[:,0],field(p),p[:,-1]])
def profile(name,curve,widths=(0.,-.45,.45),field=solid):
    q=np.asarray(curve,float)
    s=arc(q)
    ranges=np.linspace(0,float(s[-1]),max(2,int(np.ceil(s[-1]/.075))+1))
    path=np.column_stack([np.interp(ranges,s,q[:,j]) for j in (0,-1)])
    normals=normalize(np.gradient(path,axis=0)[:,::-1]*[-1.,1.])
    slopes=[];heights=[];jumps=[]
    for d in widths:
        sidepath=path+normals*d
        y,ids=field(sidepath,True)
        h=np.abs(np.diff(y));ds=np.linalg.norm(np.diff(sidepath,axis=0),axis=1)
        slope=h/np.maximum(.04,ds)
        j=int(np.argmax(slope))
        if slope[j]>.6:print(name,d,'edge',round(slope[j],2),at:=npvis(sidepath[j]),field.n[ids[j]],field.n[ids[j+1]],round(y[j],3),round(y[j+1],3))
        slopes.append(float(slope[j]));heights.append((float(y.min()),float(y.max())));jumps.append(float(h.max()))
    report.setdefault('surface',{})[name]=dict(horizontal_m=float(s[-1]),sample_stride=.075,widths=widths,max_grade=slopes,max_jump=jumps,limits=heights)
    print(name,'length',round(s[-1],3),'max% @ widths',np.round(np.array(slopes)*100,2),'minmax',np.round(heights[0],2))
W=grade(W)
profile('reach',W,(0.,-.48,.48,-.83,.83))
profile('landing',k0[:7])
profile('hidden_approach',read(P/'tests/hillside_cove.json')[3][1],(0.,-.25,.25))
camp_entry=spline(np.array([k0[38],[-313.32,19.,130.56],[-316.68,18.71,130.16],[-319.5,18.5,130.5],[-321.7,18.43,130.95],[-323.38,18.4,130.95]])+V,.72)
camp_entry=grade(camp_entry)
camp_walk=grade(np.array(camp['approach'])+np.array(camp['world_origin'])[::2])
to_pool=np.array([[-323.38,130.95],[-325.16,131.11],[-327.68,130.34],[-329.24,128.2],[-329.46,125.84],[-330.22,122.7],[-332.37,119.08],[-332.85,115.08]])+V2
pool_path=grade(spline(to_pool,.62))
pool_pts=read(pool_source/'pond_points.json')['points_xyz']
pool_walk=grade([pool_pts[k] for k in ('near','near_lip','centre','far_lip','far','far_west','far_back')])
profile('camp_approach',camp_entry);profile('between_tents',camp_walk,(0.,-.28,.28))
profile('pond_path',pool_path);profile('wading',pool_walk)
for k,v in meta["glades"].items(): profile("glade_"+k,np.array(v)+V,(0.,))
report['world']={'offset':V.tolist(),'cave':shift(meta['portal']),'camp':camp['world_origin'],'pool':(api.POND+V).tolist()}
write(O/'measure/surface.json',report)


# The side woods are terrestrial as well. These witness lines protect four
# independent walks in both directions. No route ribbon or sign is drawn.
explore={}
def loop(label,i,j,*way):
    route=grade(spline([W[i,::2],*way,W[j,::2]],.95))
    profile(label,route)
    explore[label]=(i,j,route)
loop('old_wood',25,65,[-233.4,154.1],[-234.37,161.27],[-241.6,166.7],[-247.8,169.7],[-251.1,174.1],[-255.22,178.42])
loop('pine_ridge',71,105,[-261.4,186.3],[-265.3,188.2],[-268.14,192.96],[-272.15,194.84],[-277.9,198.71],[-284.08,202.47],[-285.18,207.64])
loop('basalt_bowl',121,164,[-290.94,232.95],[-287.45,237.94],[-286.36,245.51],[-291.26,253.49],[-300.32,258.13],[-311.02,262.64],[-317.96,265.15],[-325.44,264.27],[-329.49,260.52])
loop('cedar_fan',165,204,[-336.86,246.67],[-342.01,242.45],[-349.91,242.1],[-359.25,244.77],[-365.01,249.58],[-371.97,253.65],[-374.15,257.21])
# Give each controller leg a descriptive, stable name. Trace attribution to
# the first and last real house is deliberately separate from the dock walk.
W0=npvis(W)
W0[-1]=shift(k0[0])
contract=read(A/'terrain_contract.json')
wood=read(A/'woodlane.json')
approach=[wood['forest'][162]]+k0[:6].tolist()+W0
K=shift(k0)
world=copy.deepcopy(meta)
for key,val in world.items():
    if key in ('glean_area','ep05_study'):continue
    world[key]={k:shift(v) for k,v in val.items()} if isinstance(val,dict) else shift(val)
world.update(approach=approach,reach=W0,camp_entry=npvis(camp_entry),camp_walk=npvis(camp_walk),pool_path=npvis(pool_path),pool_walk=npvis(pool_walk),woodland_loops={k:npvis(v[2]) for k,v in explore.items()},camp_center=camp['world_origin'],pond_origin=npvis(api.POND+V))
study=world['ep05_study']
for key in ('store_door','mirror'):study[key]=shift(study[key])
study['tents']=[]
for x,z,yaw,r,r2,h in camp['tents']:
    def point(a,b,delta=0):
        u=x+a*math.cos(yaw)+b*math.sin(yaw);v=z+b*math.cos(yaw)-a*math.sin(yaw)
        return npvis(np.array(camp['world_origin'])+[u,api.H(u,v)+delta,v])
    study['tents'].append(dict(center=point(0,0),front=point(0,r2),width=r*2,length=r2*2,ridge=point(0,0,h),
      bearings=[point(i,j) for i in (-r,r) for j in (-r2,r2)]))
study.update(walk_to_first_rail='N: F162 or the hidden middle opening to the old soil landing. Walk the south woodland first, then K0..14 and only then any steel. K14 shed, K25 Y. The new peninsula and side trails are original playable design, not measured episode geography.',mirror_approach_note='At K9, after the full new headland; never a teleport or a direct F162-to-rail link.',old_rail_transform=V.tolist())
world['qa_anchors'].update(camp_eye=npvis(camp_entry[-4]),camp_tgt=point(0,0,.73),mirror_eye=shift([-224.0715,19.19,130.2831]),mirror_tgt=shift([-217.12888,22.95724,131.2083]))
write(B/'kamome_route_waypoints.json',world)
# All lamps, residual leaf sprays and signs are still mounted as COVE
# children in local coordinates. The atlas and clearance use world only.
local={k:meta[k] for k in ['trail_sign','portal_sign','cave_lights','cabin_center','cabin_stern']}
write(B/'kamome_cove_local.json',local)
def rev(items):
    return [[name+' return',list(reversed(row))] for name,row in reversed(items)]
def legs(name,items,roundtrip=False):
    if roundtrip:items=items+rev(items)
    for i,(key,pts) in enumerate(items):
        assert len(pts)>=2 and np.isfinite(pts).all()
        gap=np.linalg.norm(np.array(pts[0])-items[i-1][1][-1])
        assert gap<.6, (name,key,gap)
    write(O/'tests'/('hillside_'+name+'.json'),items)
    report.setdefault('itineraries',{})[name]=dict(legs=len(items),polyline_xz_m=round(sum(arc(p)[-1] for _,p in items),4))
for label in ['cove','ringcove','piercove','link']:
    route=[]
    for name,pts in read(P/'tests'/('hillside_'+label+'.json')):
        if name=='dirt track':
            route.extend([['headland earth',W0],[name,K[:15]]])
        elif name=='dirt track return':
            route.extend([[name,K[14::-1]],['headland earth return',W0[::-1]]])
        elif name.split(' return')[0] in ('rail glade','camp','tunnel','gangway',"captain's door"):
            route.append([name,shift(pts)])
        else:route.append([name,pts])
    legs(label,route)
    if label=='ringcove':ringtrip=route[:len(route)//2]
door=dict(wood['door_legs'])['Hm41 street']
ring=np.array(ringtrip[1][1])
nearest_lot=int(np.argmin(np.linalg.norm(ring-np.asarray(door[-1]),axis=1)))
street=[door[-1]]+ring[nearest_lot+1:].tolist()
last=[['last inhabited threshold',door],['last street turn',street]]+ringtrip[2:]
legs('lasthouse',last,True)
legs('lastportal',last[:-3],True)
legs('southern',[['headland earth',W0]],True)
camp_steps=[['turn into camp',npvis(camp_entry)],['between two tents',npvis(camp_walk)]]
pond_steps=[['through brush to water',npvis(pool_path)],['cross the shallow pool',npvis(pool_walk)]]
legs('tents',camp_steps,True)
legs('pool',pond_steps,True)
excursion=camp_steps+rev(camp_steps[-1:])+pond_steps+rev(pond_steps)+rev(camp_steps[:1])
legs('campwater',excursion)
combo=last[:-4]+[['deep Y to camp',K[25:39]]]+excursion+[['leave camp to portal',K[38:42]]]+last[-3:]
legs('longcamp',combo+rev(last))
pick=[];i=0
for name,(a,b,path) in explore.items():
    pick += [['under trees to '+name,W0[i:a+1]],[name,npvis(path)]];i=b
pick += [['descent to lower bowl',W0[i:]],['walk home by main path',W0[::-1]]]
legs('woodloops',pick)
# Reassert every newly authored corridor is above land and survives
# the project field's actual triangle projection with no flying shortcut.
report['nominal_to_portal']=float(sum(arc(line)[-1] for _,line in last[:-3]))
report['nominal_to_captain']=float(sum(arc(line)[-1] for _,line in last))
write(O/'measure/surface.json',report)


# Wet silhouette. Extract the exact coast of the replaced grid by TRE indices
# and merge the overlying grotto's connected rocky cape at the sea, not the
# ship, dock or stand-alone rocks. All unrelated chart/coast pixels survive.
def chart():
    import cv2
    from PIL import Image
    cv2.setNumThreads(1)
    cooked=GLB(B/'ground.glb')
    f=cooked.read(G,'indices');p=cooked.read(G);s=p[f,1]>=0.
    cut=f[s.any(1)&(~s).any(1)]
    links=defaultdict(list);co={}
    for row in cut:
        keys=[]
        for i,j in ((0,1),(1,2),(2,0)):
            a,b=sorted(map(int,[row[i],row[j]]));u,w=p[a].astype(float),p[b].astype(float)
            if (u[1]>=0.)==(w[1]>=0.):continue
            co[a,b]=(u-u[1]*(w-u)/(w[1]-u[1]))[::2]
            keys.append((a,b))
        i,j=keys;links[i].append(j);links[j].append(i)
    old=np.array(contract[wt.CURVE],float)
    def anchored(target):
        j=int(np.argmin(np.linalg.norm(old-target,axis=1)))
        k=min(co,key=lambda ij:np.linalg.norm(co[ij]-old[j]))
        assert np.linalg.norm(co[k]-old[j])<.003,(co[k],old[j])
        return j,k
    a,start=anchored([-193.,173.2]);b,end=anchored([-340.,158.13])
    prev=start;cur=min(links[start],key=lambda ij:np.linalg.norm(co[ij]-old[a+1]));path=[]
    while cur!=end:
        path.append(co[cur])
        cand=[n for n in links[cur] if n!=prev]
        assert len(cand)==1 and len(path)<1600,('coast not simple',co[cur],cand)
        prev,cur=cur,cand[0]
    trace=np.array(path)
    assert trace[:,0].min()<-575. and trace[:,1].max()>315. and np.max(np.linalg.norm(np.diff(trace,axis=0),axis=1))<3.
    # The shell divides the entrance from the sea. Sample its exterior
    # silhouette at 12.5cm; the top-down atlas must not fill in the bay.
    anchor=np.array([-570.,284.]);step=.125
    xs=np.arange(-570.,-429.+.01,step);zs=np.arange(284.,376.+.01,step)
    q=np.stack(np.meshgrid(xs,zs),axis=-1)
    rock=Field(B,'')
    gallery=GLB(B/'KamomeCove.glb')
    cliff=gallery.read('EarthRock')[gallery.read('EarthRock','indices')]
    # The south arch is up to 24m over the sea and has open water below.
    # Its *roof* must not seal the bay in the surface/pigment atlas.
    above=(cliff[:,:,2].min(1)>200.)&(cliff[:,:,1].min(1)>5.)
    rock.add('waterline',cliff[~above]+V)
    land=(base(q)>0.)|(rock(q)>0.)
    # Close through the known inland boundary only.
    coast=land.astype(np.uint8)
    # Projected seam gaps below 0.5m across are smaller than a map texel.
    # Close/open those only, then verify the full polygon after truncation.
    # Keep the contour itself. Three raster cusps are disambiguated below.
    # Do not erode the thin cusp of the rock spur.
    contours,_=cv2.findContours(coast,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    curve=max(contours,key=cv2.contourArea)
    outer=cv2.approxPolyDP(curve,1.42,True)[:,0,:]*step+anchor
    each=lambda v,pos:int(np.argmin(np.linalg.norm(v-pos,axis=1)))
    c=each(trace,[-446.,317.0]);d=each(trace,[-557.,304.])
    j=each(outer,trace[c]);k=each(outer,trace[d])
    assert c<d
    def section(e):
        p=np.roll(outer,-j,axis=0)
        if e<0:p=np.vstack([p[:1],p[:0:-1]])
        return p[:each(p,outer[k])+1]
    inner=max((section(1),section(-1)),key=lambda p:p[:,1].max())
    print('wet outline limits',inner.min(0),inner.max(0),flush=True)
    assert inner[:,1].max()>365. and inner[:,1].min()>286.
    assert max(np.linalg.norm(trace[c]-inner[0]),np.linalg.norm(trace[d]-inner[-1]))<3.
    contour=np.vstack([trace[:c],inner,trace[d+1:]])
    # Streamline duplicate, tiny collinear vertices at the old joins.
    regular=cv2.approxPolyDP(contour.astype(np.float32)[:,None,:],.063,False)[:,0,:].astype(float)
    if np.linalg.norm(regular[0]-old[a])<.005:regular=regular[1:]
    if np.linalg.norm(regular[-1]-old[b])<.005:regular=regular[:-1]
    # Avoid self-crossings at three shoreline ribs where the external
    # projection traces both sides of a subpixel overhang. Changes affect
    # only the map's chart stroke; neither terrain nor water is displaced.
    for u,v in [((-464.,355.25),(-463.75,355.25)),((-472.625,367.75),(-472.625,368.25)),((-526.25,361.),(-526.125,361.))]:
        regular[np.all(regular==u,axis=1)]=v
    points=np.vstack([old[:a+1],regular,old[b:]])
    assert cv2.pointPolygonTest(points.astype(np.float32),(-497.,340.),False)<0.,'Water under the ship accidentally became dry land'
    assert cv2.pointPolygonTest(points.astype(np.float32),(-494.,363.),False)<0.,'Sea arch exit incorrectly covered by land'
    contract[wt.CURVE]=npvis(points)
    import contour_check
    assert not list(contour_check.crossings(contract[wt.CURVE]))
    assert not list(contour_check.repeats(contract[wt.CURVE]))
    assert contract.get('full_coast') and contract.get('shoreline_reference_y')==0.
    write(B/'terrain_contract.json',contract)
    bm.OUT=O/'lighting'
    oldpng=np.asarray(Image.open(P/'lighting/coastal_distance.png').convert('L'))
    bm.build_coast(B/'terrain_contract.json')
    path=bm.OUT/'coastal_distance.png'
    png=np.array(Image.open(path).convert('L'))
    y,x=np.indices(png.shape);xx=-830.+(x+.5)*1040./1024.;zz=-390.+(y+.5)*820./832.
    keep=(xx<-634.)|(zz<94.)|(xx> -147.)|(zz>423.)
    png[keep]=oldpng[keep]
    Image.fromarray(png).save(path,optimize=True)
    # Retired wall mask: this is reflection under actual artificial concrete
    # sea walls, NOT a general shoreline. No new concrete on this headland.
    t=np.fromfile(A/'tide_distance.dat',dtype=np.uint8).reshape(820,1040)
    y,x=np.indices(t.shape);x=x-829.5;y=y-389.5
    clear=(x>=-340.)&(x<=-186.)&(y>=136.)&(y<196.)
    n=int(np.count_nonzero(t[clear]));t[clear]=0;t.tofile(B/'tide_distance.dat')
    report['chart']=dict(matched_starts=npvis(old[[a,b]]),original_discarded=int(b-a-1),new_contour=len(regular),south_extent=float(regular[:,1].max()),wall_reflection_removed=n,coast_texels=int(np.count_nonzero(png!=oldpng)))
    print('chart',report['chart'],flush=True)
    write(O/'measure/shore.json',npvis(regular))
chart()


# Standalone input/output patcher. Every existing source is read from the
# supplied, unmodified latest M tree so that unrelated M changes are retained.
def source(file):
    report.setdefault('input_sha256',{})[file]=sha(P/file)
    return (P/file).read_text()
def publish(file,data):
    (O/file).write_text(data)
    if file.endswith('.sh'):os.chmod(O/file,(P/file).stat().st_mode&0o777)
def swap(file,pairs):
    data=source(file)
    for a,b in pairs:
        assert a in data,(file,a)
        data=data.replace(a,b)
    publish(file,data)
def vec(p):return 'Vector3('+','.join(f'{v:.5f}' for v in p)+')'
def relocated(match):
    p=[float(v) for v in match.group(1).split(',')]
    return vec(np.asarray(p)+V)
patt=r'Vector3\(([-\d.,\s]+)\)'
def spawn(p,focus,fov=65):
    return (np.array(p)+[0.,.059,0.],np.array(focus),fov)
fresh={
  'lasthouse':spawn(door[0],np.array(door[-1])+[0.,1.85,0.]),
  'southreach':spawn(W[0],W[5]+[0.,1.41,0.]),
  'pinewood':spawn(W[54],W[61]+[0.,1.71,0.]),
  'basalt':spawn(W[139],W[146]+[0.,1.68,0.]),
  'cedarfan':spawn(W[174],W[182]+[0.,1.63,0.]),
  'woodbowl':spawn(W[255],W[264]+[0.,1.43,0.]),
  'tentturn':spawn(camp_entry[0],camp_entry[8]+[0.,1.35,0.],61),
  'railcamp':spawn(camp_entry[-5],np.array(camp['world_origin'])+[.26,.73,-.14],67),
  'tents':spawn(camp_entry[-1],np.array(camp['world_origin'])+[.15,.69,-.09],76),
  'underbrush':spawn(pool_path[8],pool_path[19]+[0.,1.45,0.],60),
  'forestpool':spawn(pool_walk[0],[-546.2,16.79,246.32],58),
  'boar':spawn(pool_walk[2],[-545.135,16.62,246.225],48),
  'poolcross':spawn(pool_pts['west'],pool_pts['east'],63),
  'poolreturn':spawn(pool_walk[-1],[-544.77,16.56,259.46],59)}
legs('pondcross',[['west to eastern stones',[pool_pts[k] for k in ('west','centre','east')]]],True)
old_starts=['piratecove','piratecabin','railmirror','railyard','railfork','rill','rillup','railportal','railmeadow','raillee','railrest','kamometrail','kamomecave']
filename='scripts/main_island.gd';txt=source(filename);lines=[]
for line in txt.splitlines(keepends=True):
    if line.strip().startswith('"railcamp":'):continue
    if any(line.strip().startswith('"'+k+'":') for k in old_starts):
        assert len(re.findall(patt,line))==2,line
        line=re.sub(patt,relocated,line)
    if '["KamomeCove",' in line:
        assert 'Vector3.ZERO' in line
        line=line.replace('Vector3.ZERO',vec(V))+'\t["SouthReach", "res://assets/village/SouthReach.glb", Vector3.ZERO],\n'
    if 'entry_wash.gd' in line:
        line+='\t\tif item[0]=="SouthReach":preload("res://scripts/south_reach.gd").mount(node)\n'
    if line.strip()=='const QUAY_STARTS := {':
        for name,(eye,focus,fov) in fresh.items():
            line+=f'\t"{name}":[{vec(eye)},{vec(focus)},{fov}.],\n'
    lines.append(line)
assert all(any(line.strip().startswith('"'+k+'":') for line in lines) for k in old_starts)
publish(filename,''.join(lines))
write(O/'measure/starts.json',{k:[npvis(a),npvis(b),c] for k,(a,b,c) in fresh.items()})
shutil.copyfile(here/'south_reach.gd',O/'scripts/south_reach.gd')
shutil.copyfile(here/'south_reach.gdshaderinc',O/'lighting/south_reach.gdshaderinc')
swap('scripts/anime_landmarks.gd',[('kamome_route_waypoints.json','kamome_cove_local.json')])
swap('scripts/island_atlas.gd',[('route([data.trails.ForestPass[162],rail[0]],1.6,Color("e7d5ac"))',
    'route(preload("res://assets/village/kamome_route_waypoints.json").data.approach,1.26,Color("e7d5ac"))'),
    ('# Ochre is the old railway,','route(terrain_rail.camp_entry,1.06,Color("d1c69a"))\n\t\t# Ochre is the old railway,')])
swap('scripts/walk_exclusion.gd',[
    ('add([[-311.26,19.176,130.14],[-313.,18.87,130.79],[-317.42,18.45,131.38]],1.12)',
     'add(forest.approach,1.14)\n\tadd(forest.camp_entry,1.24)\n\tadd(forest.camp_walk,1.04)\n\tadd(forest.pool_path,.86)\n\tfor curve in forest.woodland_loops.values():add(curve,.78)'),
    ('add([[-314.88,18.4,133.3],[-316.88,18.4,133.1]],1.50)','add([[-540.,18.4,273.6],[-531.,18.4,273.6]],2.88)'),
    ('add([[-226.35,25.4,151.74],[-229.96,25.2,151.74]],1.98)','add([[-438.35,25.4,297.74],[-441.96,25.2,297.74]],1.98)')])
# The local pigment fields use world fragment coordinates. Transform them
# once only in the relevant branch. Other PAINT layers retain their space.
swap('lighting/rail_glade.gdshaderinc',[('vec4 rail_earth(vec3 pos,vec3 axis,float d){',
 'vec4 rail_earth(vec3 island_pt,vec3 axis,float d){\n    vec3 pos=island_pt-vec3(-212.,0.,146.);')])
swap('lighting/cove_patina.gdshaderinc',[('vec4 cove_pigment(vec3 pos,vec3 axis,vec3 pigment){',
 'vec4 cove_pigment(vec3 island_pt,vec3 axis,vec3 pigment){\n    vec3 pos=island_pt-vec3(-212.,0.,146.);')])
for script in ['lighting/rill_water.gdshader','lighting/rill_earth.gdshader']:
    swap(script,[('patch_pos.xz + vec2(302.,-113.)','patch_pos.xz + vec2(514.,-259.)')])
filename='lighting/anime_building.gdshader';txt=source(filename)
a=txt.index('// Only the outward skin');b=txt.index('float fade = 0.16',a)
publish(filename,txt[:a]+'vec3 rock_pt=p-vec3(-212.,0.,146.);\n\t\t\t'+re.sub(r'\bp\b','rock_pt',txt[a:b])+txt[b:])
for filename,pt,axis in [('lighting/summer_sward.gdshader','ground','axis'),('lighting/civic_bank.gdshader','soil','real_up')]:
    txt=source(filename)
    inc='#include "res://lighting/rail_glade.gdshaderinc"'
    assert inc in txt
    txt=txt.replace(inc,inc+'\n#include "res://lighting/south_reach.gdshaderinc"')
    if pt=='ground':
        a=txt.index('if(ground.x> -222.45');b=txt.index('ALBEDO=mix(ALBEDO,ledge',a)
        txt=txt[:a]+'vec3 bed_local=ground-vec3(-212.,0.,146.);\n        '+re.sub(r'\bground\b','bed_local',txt[a:b])+txt[b:]
    j=txt.rfind('}')
    gate='domain==2 && ' if pt=='ground' else ''
    assert txt.index('void fragment()')<j
    txt=txt[:j]+f'''    if({gate}{pt}.x< -210. && {pt}.x> -576. && {pt}.z>108. && {pt}.z<308.){{
        vec4 reach_ink=southern_bed({pt},{axis},length(VERTEX),ALBEDO);
        ALBEDO=mix(ALBEDO,reach_ink.rgb,reach_ink.a);
        EMISSION=mix(EMISSION,reach_ink.rgb*.054,reach_ink.a);
        SPECULAR*=1.-reach_ink.a;
        vec3 pool_local={pt}-vec3(-546.,16.4,253.);
        if(dot(pool_local.xz,pool_local.xz)<240.) ALBEDO=pond_bed(pool_local,ALBEDO);
    }}
'''+txt[j:]
    publish(filename,txt)
# M already owns the stand batching method. Reuse it without perturbing M's
# dataset, ordering, seed or collision list, and use the SAME native soil
# shader across the 84 exact boundary edges of the finer patch.
filename='scripts/roadside_dressing.gd';txt=source(filename)
if 'func _upper_orange_wood()' in txt:
    a=txt.index('func _upper_orange_wood()');b=txt.index('_batches[key].append(_pose(p,Vector3(row[4],row[3],row[4]*.87),row[5]))',a)
    duplicate=txt[a:txt.index('\n',b)].replace('_upper_orange_wood','_south_reach_wood').replace('ao_woods.json','reach_woods.json')
    txt=txt.replace('\t_upper_orange_wood()\n','\t_upper_orange_wood()\n\t_south_reach_wood()\n')
    txt+='\n\n# Separate world-coordinate forest; no added controller or RNG.\n'+duplicate+'\n'
else:raise ValueError('Use the M-AoUpland preview base')
txt=txt.replace('\tsoil.material_override = finish','''	finish.set_shader_parameter("south_earth",preload("res://scripts/south_reach.gd").brush())
	soil.material_override = finish
	var finer:=get_node_or_null("../../Landmarks/SouthReach/BasinEarth") as MeshInstance3D
	if finer!=null:finer.material_override=finish''')
# Retain legacy RNG but retire old shrub/rock roots on the changed incline.
txt=txt.replace('\t# Suppress old random scatter', '''	if p.x< -206. and p.x> -330. and p.z>133. and p.z<205. and kind in ["leaves","trunk","grass","rock"]:
		return true
	# Suppress old random scatter''')
publish(filename,txt)
swap('run-summer-pockets.sh',[('required_files=(\n','''required_files=(
  assets/village/{SouthReach.glb,RainPool.glb,CampGrounded.glb,YoungBoar.glb,kamome_cove_local.json,reach_woods.json}
  scripts/{south_reach.gd,pond_setup.gd}
  lighting/{south_reach.dat,south_reach.gdshaderinc,pond_bed.gdshaderinc,pond_mirror.gdshader,pond_detail.gdshader}
''')])
for label,key in [('natural_forest','obj'),('rail_fork','o')]:
    filename='tests/verify_'+label+'.gd';txt=source(filename)
    prefix='\t' if label=='natural_forest' else '    '
    needle='var k:=_positions('+key+'.walk_waypoints)'
    txt=txt.replace(needle,needle+'\n'+prefix+'var way:=_positions('+key+'.approach)')
    txt=txt.replace('[f[162],k[0]]','way').replace('[k[0],f[162]]','_track(way,way[-1],way[0])')
    if label=='rail_fork':
        txt=re.sub('var tents:Array.*','var tents:=_positions(o.camp_entry)\n    tents.append_array(_positions(o.camp_walk).slice(1))',txt)
        txt=txt.replace('Vector3(-225.45,25.34651,151.7175)',vec(shift([-225.45,25.34651,151.7175])))
    publish(filename,txt)
swap('tests/verify_shop_fork.gd',[
  ('var k := _positions(old_rail.walk_waypoints)','var k := _positions(old_rail.walk_waypoints)\n\tvar linked := _positions(old_rail.approach)'),
  ('f[i_hint].distance_to(k[0])<3.05','f[i_hint].distance_to(linked[0])<.06 and linked[-1].distance_to(k[0])<.06 and linked.size()>240'),
  ('[f[i_hint],k[0]]','linked'),('Vector3(-225.45,25.34651,151.7175)',vec(shift([-225.45,25.34651,151.7175])))])
filename='tests/verify_rill_bank.gd'
publish(filename,re.sub(patt,relocated,source(filename)))
write(O/'measure/surface.json',report)


# Field atlas, world metres measured through the true elbow, not an
# ornamental road strip. Dust, roots, shoulders and gaps vary independently.
def woodland():
    import cv2
    cv2.setNumThreads(1)
    rng=np.random.default_rng(2058413)
    U=rng.uniform
    def ridge_guide(lines,x0=-590.,z0=100.,w=1601,h=1001,r=4.):
        mask=np.ones((h,w),np.uint8)
        for line in lines:
            q=np.asarray(line,float)[:,[0,-1]]
            line2=np.rint((q-[x0,z0])*r).astype('i4')
            cv2.polylines(mask,[line2],False,0,1,cv2.LINE_8)
        d=cv2.distanceTransform(mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)/r
        def query(x,z):
            i=np.rint((x-x0)*r).astype(int).clip(0,w-1)
            j=np.rint((z-z0)*r).astype(int).clip(0,h-1)
            return d[j,i]
        return query
    d_main=ridge_guide([approach])
    d_branch=ridge_guide([v[2] for v in explore.values()])
    d_rill=ridge_guide([world['walk_waypoints'][:42],*world['glades'].values(),world['siding'],world['store_siding'],world['forest_curve'],
                        shift([[-301.36,22.51564,117.82],[-301.81,22.03857,114.11],[-301.28,22.124,109.63]])])
    d_small=ridge_guide([camp_entry,camp_walk,pool_path,pool_walk])
    d_j=ridge_guide([read(A/'woodland_branch.json'),wood['forest']])
    # Low grass at the former site is adjusted independently of town.
    # Stale grass under an old raised bank must not float above the new one.
    brush=read(A/'hillside_groves.json');count=0
    for name in ('upper','sprays'):
        keep=[]
        for row in brush[name]:
            x,y,z=row[:3]
            if -330.<x<-205. and 127.8<z<205.:
                if (z>133.) or d_main(np.array([x]),np.array([z]))[0]<(1.65 if name=='upper' else .69):
                    count+=1;continue
                off=float(old_y(x,z))
                if np.isfinite(off) and abs(off-y)<.54:
                    row[1]=round(base(np.array([x,z]))+y-off,5)
            keep.append(row)
        brush[name]=keep
    write(B/'hillside_groves.json',brush)
    # One metre-scale underpainting map with quarter-metre sampling. Cover
    # the previous loose end but not H/J paths north of their shared landing.
    zi,xi=np.indices((800,1400),dtype=np.float32)
    x=-560.+(xi+.5)*.25;z=108.+(zi+.5)*.25
    def wear(line,rmin,rmax):
        line=np.asarray(line,float)
        h=np.zeros_like(x);s=arc(line)
        for j,(a,b) in enumerate(zip(line,line[1:])):
            dx,_,dz=b-a;L=s[j+1]-s[j]
            if L<.00001:continue
            u,v=((min(a[0],b[0])+557.)*4,(max(a[0],b[0])+563.)*4)
            o,p=((min(a[2],b[2])-111.)*4,(max(a[2],b[2])-105.)*4)
            sl=np.s_[max(0,int(o)):min(800,int(p)+1),max(0,int(u)):min(1400,int(v)+1)]
            xx=x[sl]-a[0];zz=z[sl]-a[2]
            t=np.clip((dx*xx+dz*zz)/(L*L),0.,1.)
            d=np.hypot(xx-dx*t,zz-dz*t)
            stat=s[j]+t*L
            dev=.48+.24*np.sin(.187*stat+.15)+.15*np.cos(.773*stat)+.13*np.cos(1.47*stat+.8)
            radius=rmin+(rmax-rmin)*dev
            frac=(.84+.12*np.sin(.081*stat+.5)+.065*np.cos(.44*stat))
            h[sl]=np.maximum(h[sl],sf(radius+.48,radius-.39,d)*frac)
        return h
    core=wear(approach,.59,.97)
    core=np.maximum(core,wear(camp_entry,.60,.87)*.74)
    core=np.maximum(core,wear(pool_path,.27,.54)*.38)
    core=np.maximum(core,sf(1.42,.48,np.hypot(np.maximum(abs(x+535.5)-4.38,0.),np.maximum(abs(z-273.6)-2.,0.)))*.783)
    core*=sf(.015,.54,core)*.24+.76
    edge=np.maximum(sf(10.7,1.2,d_main(x,z)),sf(8.,1.9,d_small(x,z)))
    edge*=.74+.11*np.sin(.29*x+.25*z)+.13*np.cos(.7*x-.11*z)
    edge=np.maximum(edge,.62*sf(6.4,.2,d_branch(x,z)))
    mask=np.clip(np.stack([core,edge],-1)*255+.5,0.,255.).astype('u1')
    assert mask.shape==(800,1400,2)
    mask.tofile(O/'lighting/south_reach.dat')
    # Different forest forms either side of an unmarked tread. Candidate
    # generation is deterministic and independent of the old world RNG.
    def sample(seeds):
        x,z=seeds.T
        xx,zz=x-V[0],z-V[2]
        y=base(seeds)
        dy=solid(seeds)-y
        native=old_y(x,z)
        newbank=((x>-330.)&(x<-206.)&(z>=133.5)&(z<211.)) | ((z>184.)&(x<-207.)&((native<-.7)|~np.isfinite(native)))
        dry=newbank & (y>3.84) & (dy<.041) & ~((x<-345.)&(x>-435.)&(z<228.))
        # Keep the assembled rail glades, shed yard and rock ceiling distinct.
        dry&=~((xx>-337.)&(xx<-194.)&(zz>132.42))
        dry&=~((xx>-311.)&(xx<-293.)&(zz>103.)&(zz<122.1))
        dry&=~((xx>-231.)&(xx<-214.)&(zz>128.)&(zz<156.1))
        dry&=~((xx>-255.)&(xx<-238.)&(zz>118.1)&(zz<132.5))
        dry&=~((xx>-318.)&(xx<-310.)&(zz>120.6)&(zz<137.6))
        pond_d=np.hypot(xx+334.,zz-107.)
        camp_d=np.hypot(np.maximum(abs(xx+323.5)-4.97,0.),np.maximum(abs(zz-127.6)-3.07,0.))
        dm=d_main(x,z);db=d_branch(x,z);ds=d_small(x,z);dl=d_rill(x,z);dj=d_j(x,z)
        grade_sq=((base(seeds+[.25,0])-base(seeds-[.25,0]))*2.)**2+((base(seeds+[0,.25])-base(seeds-[0,.25]))*2.)**2
        sun=.5+.21*np.sin(x*.12+z*.153)+.19*np.cos(x*.25-z*.161)+.103*np.sin(x*.42-z*.374)
        return y,dry,dm,db,ds,dl,dj,pond_d,camp_d,grade_sq,sun
    def cloud(size):
        return np.column_stack([U(-582.,-206.,size),U(132.,326.,size)])
    # Dense but porous glades: short oak, high fan, pointed crown and pine
    # shapes alternate. Keep deck/cabin, rail switches, pond and camp clear.
    q=cloud(19100)
    y,dry,dm,db,ds,dl,dj,dp,dc,grade_sq,sun=sample(q)
    danger=(dm<2.08)|(db<1.88)|(ds<1.84)|(dl<3.81)|(dj<3.12)|(dp<11.1)|(dc<1.94)
    cand=dry&~danger&(grade_sq<1.05)
    busy=sf(13.,3.,dm)+sf(9.,2.,ds)+.35*sf(7.,2.,db)
    spacing=3.61+1.68*sun-.58*np.minimum(busy,1.)+U(-.42,.52,len(q))
    fill=U(0.,1.,len(q))<np.clip(1.-.53*sun+.21*busy,.23,1.)
    cells=defaultdict(list);upper=[];stems=[]
    def key(x,z):return int(math.floor(x/6.)),int(math.floor(z/6.))
    def rooted(x,z,r):
        i,j=key(x,z)
        for k in (i-1,i,i+1):
            for m in (j-1,j,j+1):
                for u,v,d in cells.get((k,m),()):
                    if (x-u)**2+(z-v)**2<((r+d)*.5)**2:return True
        return False
    for row in brush['upper']:
        x,z=row[0],row[2];cells[key(x,z)].append((x,z,3.7))
    for x,z in world['woodland_trunks']:cells[key(x,z)].append((x,z,3.42))
    for i in np.where(cand&fill)[0]:
        x,z=q[i];rad=spacing[i]
        if rooted(x,z,rad):continue
        cells[key(x,z)].append((x,z,rad))
        health=sf(4.1,13.,y[i])*sf(1.15,.28,grade_sq[i])
        height=U(8.8,14.21)*(.75+.33*health)
        roll=U(0.,1.)
        type_=int(rng.choice([0,1,2,3,4],p=[.12,.25,.18,.24,.21]))
        span=height*U(.48,.745)
        if dm[i]<3.12 or ds[i]<2.9 or db[i]<2.8:
            height=max(height,10.78);span=min(span,6.81)
        if dp[i]<14.2:height*=.89;span*=.78
        upper.append([x,y[i],z,height,span,type_,U(0.,6.28318)])
        r=np.clip(span*.0234,.117,.245)
        stems.append([x,y[i],z,r])
        # Trunk proxies use the same ground, scale and root as their actual
        # rendered tree. One imported concave shape, no per-tree scene nodes.
        bed.tube('RootWood-colonly','433426',(x,y[i]-.32,z),(x,y[i]+3.16,z),r,7,.87*r,True)
    # Richer shaded brush in the rear of the tents; a narrow passage opens
    # only at the final uphill turn. Sparse clear dirt along each side walk.
    q=cloud(17000)
    anchors=spline(pool_path,.33)[:,::2]
    points=np.repeat(anchors,16,axis=0)+rng.normal(0.,2.82,(len(anchors)*16,2))
    scatter=np.column_stack([U(-560.,-528.,280),U(238.,282.,280)])
    q=np.vstack([q,points,scatter])
    y,dry,dm,db,ds,dl,dj,dp,dc,grade_sq,sun=sample(q)
    bushes=[];accepted=defaultdict(list)
    height=U(.5,2.1,len(q));width=height*U(1.43,2.28,len(q))
    allow=dry&(dm>.96+.51*width)&(ds>.82+.68*width)&(db>.71+.49*width)&(dl>2.6+.47*width)&(dj>1.84+.62*width)&(dp>10.1+.47*width)&(dc>.73+.46*width)&(grade_sq<1.24)
    rate=.21+.25*(1.-sun)+.46*sf(10.,1.8,ds)+.21*sf(8.,1.62,dm)
    for i in np.where(allow&(U(0.,1.,len(q))<rate))[0]:
        x,z=q[i];h=height[i];w=width[i]
        if ds[i]<6. and dc[i]<8. and ds[i]>2.:h*=1.19
        # Poisson test on cluster centres, no visible grid.
        a,b=key(x,z)
        if any((x-u)**2+(z-v)**2<(.83+.19*w)**2 for j in (a-1,a,a+1) for k in (b-1,b,b+1) for u,v in accepted.get((j,k),())):continue
        accepted[a,b].append((x,z))
        bushes.append([x,y[i]+.19*h,z,h,w,U(0.,6.28318)])
    # Low sprays in scattered clusters, small pebbles on eroded edges.
    cluster=cloud(6100)
    mids=spline(W,.48)[:,::2]
    q=np.vstack([np.repeat(cluster,4,axis=0)+rng.normal(0.,.75,(4*len(cluster),2)),
         np.repeat(mids,8,axis=0)+rng.normal(0.,2.46,(8*len(mids),2)),points,scatter])
    y,dry,dm,db,ds,dl,dj,dp,dc,grade_sq,sun=sample(q)
    h=U(.11,.74,len(q))*(1.-.62*sf(2.,.5,dm))
    ok=dry&(grade_sq<1.31)&(dm>.85+.47*h)&(db>.59+.46*h)&(ds>.8+.45*h)&(dl>1.36+.51*h)&(dj>1.22+.41*h)&(dp>10.25)&(dc>.32)
    role=rng.choice([0,1,2],size=len(q),p=[.61,.23,.16]);v=U(0.,6.28318,len(q))
    sprays=np.column_stack([q[:,0],y-.021,q[:,1],h,v,role,U(.85,1.69,len(q))])[ok]
    dataset=dict(upper=npvis(np.asarray(upper)),sprays=npvis(sprays),bushes=npvis(np.asarray(bushes)),stems=npvis(np.asarray(stems)))
    write(B/'reach_woods.json',dataset)
    stats={key:len(data) for key,data in dataset.items()}
    stats['old_mantle_retired']=count
    report['planting']=stats
    print('planting',stats,flush=True)
    # Scan every new root against both the actual terrain and the new route.
    foot=np.asarray(stems)
    limit=base(foot[:,:3]);assert np.max(np.abs(limit-foot[:,1]))<.00002
    gaps=[]
    for path in (W,camp_entry,pool_path,*[trail[2] for trail in explore.values()]):
        g=nearest(foot[:,0],foot[:,2],path,radius=13.)[0]
        gaps.append(round(float(np.min(g-foot[:,3])),4))
    assert min(gaps)>1.25,gaps
    report['stems_clearance_m']=gaps
    import shale
    def clearance(x,z):
        x=np.array([x]);z=np.array([z])
        return min(float(g(x,z)[0]) for g in (d_main,d_branch,d_small,d_rill,d_j))
    shale.generate(bed,base,solid,W,upper,clearance,report)
    bed.export(B/'SouthReach.glb')
woodland()
write(O/'measure/surface.json',report)

