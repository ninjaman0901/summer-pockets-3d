"""Episode Lane E, a desktop-only local alternative.
Run from this copy: python3 -B tools/build_episode_lane.py /absolute/path/to/immutable/NaturalWalk
Use C as a read-only input, never as the destination. Distances and upper lots are
design, not anime measurements. No source film/games are needed by this build.
"""
from pathlib import Path
import json, math, struct, sys
import numpy as np
from ground_sampler import GLB, grid, sample_field, XS, ZS
from anime_mesh_lib import MeshBuilder
import kato_grade as KG
import build_port_hillside_alleys as B
from kato_houses import local, house, stamp, solid, wall, W, S, P, M, T, B as Stone, G
import kato_corner, episode_frontages as E
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets/village'
S0=Path(sys.argv[1]).resolve()/'assets/village'
CHECK=ROOT/'proof/episode-lane'
def read(name):return json.loads((S0/(name+'.json')).read_text())
def write(name,obj): (A/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
def f(v):return round(float(v),5)
old_rec=read('harbor_ridge_study')
assert S0!=A and old_rec['study']=='C' and (CHECK/'.gdignore').exists()
def store(g,target):
    for n in g.doc['nodes']:
        if 'mesh' not in n:continue
        for p in g.doc['meshes'][n['mesh']]['primitives']:
            k=p['attributes']['POSITION']; v=g.access(k);a=g.doc['accessors'][k]
            if 'min' in a:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    j=json.dumps(g.doc,separators=(',',':')).encode('ascii')
    j+=b' '*(-len(j)%4);block=g.raw[g.bin-8:]
    out=struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(block),len(j),b'JSON')+j+block
    if not target.exists() or target.read_bytes()!=out:target.write_bytes(out)
def ramp(a,b,val):
    t=np.clip((val-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def interp(points,i,val,j):
    p=np.asarray(points);p=p[np.argsort(p[:,i])];return np.interp(val,p[:,i],p[:,j])
def grade(x,z,y):
    # The narrow concrete entry under the first lookout and both existing
    # paved links to the farms stay in place. Back rows lose 3/4 of rise,
    # without deforming the shape, door height, or pitched roof of any home.
    a=ramp(-17.65,-21.25,x)*ramp(-118.,-100.,x)*ramp(-53.,-45.,z)*ramp(27.25,23.8,z)
    shoulder=.87*ramp(-10.33,-19.68,x)*ramp(-29.11,-21.2,x)*ramp(18.1,21.56,z)*ramp(25.5,22.64,z)
    
    # Tilt only the third tier, starting during the first residential bend.
    # Keep the near eaves stationary and carry the lift to the fourth row.
    # Inked rise controls are shared by mesh, deck, signs, poles and homes.
    ax=np.interp(-x,[29.,33.86,35.57,38.0,43.1,45.59,49.8,53.75,55.9],[0.,0.,1.,1.,.74,.57,.30,.15,0.])
    a0=np.interp(z,[-22.,-11.,-4.,3.07,6.09,8.,13.46,16.,17.8,18.4,19.5,20.5,21.5,22.5,23.6],
                [0.,.63,1.57,2.12,2.01,1.91,1.69,1.40,1.218,1.18,1.17,1.16,1.13,1.10,0.])
    # Blend the start of the roll into the open corner, not into the lower houses.
    shelf=np.interp(-x,[24.75,28.93,30.5,35.99,39.,44.6,50.4],[0.,.232,.382,.995,1.,.63,0.])
    a0*=ax+(shelf-ax)*ramp(14.1,17.82,z)
    a0*=1.-.91*ramp(-36.9,-45.59,x)*ramp(2.95,-5.67,z)
    return y-.75*a*np.maximum(0.,y-6.35)+shoulder+a0
def graded(rows):return [(x,z,f(grade(x,z,y))) for x,z,y in rows]
def remap(rows):return [[x,f(grade(x,z,y)),z] for x,y,z in rows]
def xyz(rows):return np.asarray(rows)[:,[0,2,1]].round(4).tolist()
def emit_selection(m,g,key,keep):
    v,n,col,ix=m.groups[key]
    t=g.read(key,'indices')[keep].ravel()
    if not len(t):return
    sel,ids=np.unique(t,return_inverse=True);ix.extend((ids+len(v)).tolist())
    v.extend(g.read(key)[sel].tolist());n.extend(g.read(key,'NORMAL')[sel].tolist())
    col.extend((g.read(key,'COLOR_0')[sel,:3].astype(float)/255.).tolist())
def soften(h):
    n=.34*h+.165*(np.roll(h,1,axis=0)+np.roll(h,-1,axis=0)+np.roll(h,1,axis=1)+np.roll(h,-1,axis=1))
    n[[0,-1],:]=h[[0,-1],:];n[:,[0,-1]]=h[:,[0,-1]]
    return n
def smoothpath(path, radius=.64, step=.44):
    pts=np.asarray(path,float)
    d=np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1)
    short=np.minimum(np.minimum(d[:-1],d[1:])*.29,radius)
    smooth=[pts[0]]
    for i,(a,b,c,r) in enumerate(zip(pts,pts[1:],pts[2:],short)):
        p=b+(a-b)*r/d[i];q=b+(c-b)*r/d[i+1]
        # Small changes need no extra rounded corner. Shortest sweep stays
        # further from the centre of curvature than the path half width.
        if np.dot(b[:2]-a[:2],c[:2]-b[:2])/(d[i]*d[i+1])>.984:
            smooth.append(b);continue
        for u in np.linspace(0,1,max(4,math.ceil(2*r/step))):
            smooth.append(p*(1-u)**2+2*b*u*(1-u)+q*u**2)
    smooth.append(pts[-1])
    out=[]
    for a,b in zip(smooth,smooth[1:]):
        n=math.ceil(np.linalg.norm(b[:2]-a[:2])/step)
        for t in np.arange(n)/n:out.append(a+(b-a)*t)
    return np.array(out+[pts[-1]])
def sweep(path, radius):
    # Walk in point-local windows to keep the height completion inexpensive.
    closest=np.full_like(x,1e6);values=np.zeros_like(x)
    for (x0,z0,y0),(x1,z1,y1) in zip(path,path[1:]):
        r=np.s_[np.searchsorted(X,min(x0,x1)-radius):np.searchsorted(X,max(x0,x1)+radius),
                np.searchsorted(Z,min(z0,z1)-radius):np.searchsorted(Z,max(z0,z1)+radius)]
        dx=x1-x0; dz=z1-z0
        a=x[r]-x0;b=z[r]-z0
        t=np.clip((a*dx+b*dz)/max(1.e-12,dx*dx+dz*dz),0,1)
        ds=(a-dx*t)**2+(b-dz*t)**2
        ok=ds<closest[r]
        closest[r][ok]=ds[ok]
        values[r][ok]=y0+(y1-y0)*t[ok]
    return np.sqrt(closest),values
# Bake the 30 dock homes with their individual yaw / footprint intact.
dock=np.array(read('dock_homes')); homes=dock.copy()
homes[:30,1]=grade(dock[:30,0],dock[:30,2],dock[:30,1])
# Settle every sill against the gentler tier. Re-anchor each house as a
# unit, even if the paving now meets a different opening along the facade.
door_data=[]
for i,(a,b,c,w,d,h) in enumerate(homes[:30]):
    j=next(j for j,n in enumerate((7,14,20,26,30)) if i<n)
    line=np.array(graded(KG.TIERS[j][::-1]))
    options=[]
    for off in [-1.34,1.34]:
        zz=c+off;level=np.interp(zz,line[:,1],line[:,2]);lane=np.interp(zz,line[:,1],line[:,0])
        options.append((abs(b+.115-level-.14),zz,level,lane))
    _,zz,level,lane=min(options)
    homes[i,1]=np.clip(b,level-.005,level+.085)
    door_data.append((zz,level,lane))
write('dock_homes',homes.round(5).tolist())
delta=homes[:,1]-dock[:,1]
ep=read('kato_walk')
ct=read('terrain_contract')
for tag in ('rise','scenic'):ep[tag]=remap(ep[tag])
ep['alleys']=[remap(a) for a in ep['alleys']]
KG.MAIN_CTL=graded(KG.MAIN_CTL)
B.MAIN=graded(KG.MAIN); B.TIERS=[graded(r) for r in KG.TIERS]; B.BACK=graded(KG.BACK); B.CROSS=[graded(r) for r in KG.CROSS]
A02=(-105.,-16.,18.75)
PAD=(-114.5,-88.98,-27.1,-6.72)
GATE=(-99.85,-13.48,18.75)
UPPER=[
 (-59.56455,-3.34803,13.24,-.07156,-.99744,5.48,4.14,1,'white'),
 (-68.53123,-3.72779,14.504,.12834,-.99173,5.67,4.37,1,'umber'),
 (-76.29964,-5.98738,15.204,.44242,-.89681,5.75,4.10,2,'tea'),
 (-84.12902,-9.47850,17.749,.30995,-.95075,5.26,4.02,1,'cedar'),
 (-74.80943,-12.81236,16.127,-.43957,.89821,5.60,4.20,1,'chalk'),
 (-83.40342,-16.32224,17.487,-.33035,.94386,5.93,4.76,2,'white')]
YARD=(-68.34,-61.98,-21.35,-10.15)
ct['build_pads']['A02']=dict(center=[-105,18.75,-16],xmin=-112.42,xmax=-97.475,zmin=-25.676,zmax=-8.111)
ct['harbor_terrace']={'revision':'E','outlook':'A02 moved as one built compound; back of garden inferred, no declared descending road','original_west_village':old_rec['old_site']}
write('terrain_contract',ct)
# The fourth existing household spur ends at the re-set shuttered shed.
oldpaths=read('household_lanes');oldpaths[-1]=remap(oldpaths[-1]);write('household_lanes',oldpaths)
g=GLB(S0/'ground.glb'); p=g.read('IslandGround-col'); old_base=grid(p)
px,py,pz=p.T;original_y=py.copy(); py[:]=grade(px,pz,py)
# A shallow, buried lens under the in-situ upper track, so never two coplanar
# slopes inside the slit. Outside the footprint the two surfaces never meet.
slit=np.array(remap(old_rec['slit']))[:,[0,2,1]]
slit[:,2]=np.interp(-slit[:,0],[45.63,46.65,49.87,52.8,54.08],[12.427,12.515,12.61,12.697,12.735])
for i,(xx,zz,yy) in enumerate(homes[:30,:3][:,[0,2,1]]):
    # Keep soil below every wall top, matching the existing deep foundations.
    wz,dx=homes[i,3:5]
    rr=np.hypot(np.maximum(abs(px-xx)-dx*.5,0.),np.maximum(abs(pz-zz)-wz*.5,0.))
    py[:]=np.where(rr<1.72,np.minimum(py,yy-.035+rr*1.78),py)
yr=np.interp(-px,[45.63,46.65,49.87,52.8,54.08,55.85,61,63,68],[12.427,12.515,12.61,12.697,12.735,12.96,13.44,13.66,14.21])
center=np.interp(-px,[45,50,54,56,61,65],[-7.08,-7.16,-7.04,-6.20,-6.31,-6.6])
mask=ramp(-45.8,-47.45,px)*ramp(-72.,-68.,px)*ramp(2.9,1.05,abs(pz-center))
py[:]=np.where(mask>0.,np.minimum(py,yr-.12+(1.-mask)*10.),py)
footprint=(px<-10.3)&(px>-118.)&(pz>-53.)&(pz<28.)
assert np.array_equal(py[~footprint],original_y[~footprint]),"no out-of-region edit"
print("Native surface changed vertices:",int((py!=original_y).sum()),"unrelated:",int(((py!=original_y)&~footprint).sum()))
KG.update_normals(g,'IslandGround-col',abs(py-original_y)>1e-6)
store(g,A/'ground.glb')
base_grid=grid(p)
def floor(x,z):return sample_field(base_grid,XS,ZS,x,z)
def berth():
    g=GLB(S0.parent/'landmarks/berth.glb')
    sizes={'HipTiles':14,'RoofCap':240,'Terraces':24,'Antennas':24,'TerraceFooting-colonly':24}
    footing=[]
    for node in g.doc['nodes']:
        k=node['name']
        if k not in [*sizes,'Pole','Cross','Wires']:continue
        for b in g.doc['meshes'][node['mesh']]['primitives']:
            v=g.access(b['attributes']['POSITION'])
            a,y,bz=v.T
            x,z=bz+29.,5.-a
            if k in sizes:
                N=sizes[k]; assert len(v)%N==0
                xx=x.reshape(-1,N).mean(1); zz=z.reshape(-1,N).mean(1)
                score=np.hypot((xx[:,None]-dock[:,0])/dock[:,4],(zz[:,None]-dock[:,2])/dock[:,3])
                j=score.argmin(1).repeat(N)
                if k=='TerraceFooting-colonly':
                    assert np.array_equal(j[::24],np.arange(36))
                # The old cap intentionally reaches into ground. Retain that
                # embed, but do not detach the skirts from their host walls.
                y+=delta[j]
                if k=='TerraceFooting-colonly' or (k=='Terraces' and len(v)==864 and np.min(y+2-homes[j,1])< -3.):
                    for h in range(30):
                        hit=j==h
                        if not hit.any():continue
                        lo=y[hit].min()
                        bottom=min(lo,np.min(floor(x[hit],z[hit]))-2.25)
                        y[hit&(abs(y-lo)<1.e-4)]=bottom
                        if k=='TerraceFooting-colonly':footing.append([h,round(float(np.min(floor(x[hit],z[hit]))-bottom-2),4)])
            else:
                # Wires share a sag with both pole endpoints. Use the same
                # rigid offset at each support, interpolated between them.
                for pole,ax in [(-21.3,np.arange(-36.,13.,12.)),(-37.,np.arange(-30.,7.,12.))]:
                    used=(abs(x-pole)<2.)
                    if not used.any():continue
                    h=floor(pole,ax);source=sample_field(old_base,XS,ZS,pole,ax)
                    y[used]+=np.interp(z[used] if k=='Wires' else ax[np.argmin(np.abs(z[used,None]-ax),axis=1)],ax,h-source)
    print('Dock foundations count/min embed m:',len(footing),min(t[1] for t in footing))
    (CHECK/'dock-embeds.json').write_text(json.dumps(footing))
    store(g,A.parent/'landmarks/berth.glb')
berth()
# Keep the two wet-clay jars on the outside of the storehouse,
# shifted 41 cm towards its west corner, leaving the turn into the
# garden clear. Move both mesh and collision, and nothing else in A02.
def move_jars():
    home=GLB(S0/'KatoResidence.glb')
    for key,n in [('Stonework',240),('KatoSolids-colonly',120)]:
        q=home.read(key)
        a,b,c=q.T
        sel=(a>=-6.53)&(a<=-5.60)&(c>=-4.60)&(c<=-4.08)&(b<=.53)&(b>-.01)
        faces=sel[home.read(key,'indices')]
        assert sel.sum()==n and np.all(faces.any(1)==faces.all(1))
        q[sel,0]-=.41
        assert q[sel,0].min()>-6.94
    E.courtyard_material(home)
    store(home,A/'KatoResidence.glb')
move_jars()
# A small remnant of the old physical support layer here is render-only.
s=GLB(S0/'SettlementSupport.glb')
q=s.read('YardTreads'); unit=(q[:,0]>-45)&(q[:,0]<-18)&(q[:,2]>16)&(q[:,2]<25)
q[unit,1]=grade(q[unit,0],q[unit,2],q[unit,1])
store(s,A/'SettlementSupport.glb')
# Single connected body of earth. Wear is painted directly into its vertices;
# there is no floating path, independent ribbon, stair, collider or proxy home.
X=np.r_[np.arange(-218.,-116.,.5),np.arange(-116.,-44.+.01,.125)]
Z=np.r_[np.arange(-60.,-32.,.5),np.arange(-32.,6.,.125),np.arange(6.,24.01,.25)]
x,z=np.meshgrid(X,Z,indexing='ij'); u=-x
area=np.outer(np.gradient(X),np.gradient(Z))
def distance_box(x0,x1,z0,z1):
    return np.hypot(np.maximum(np.maximum(x0-x,x-x1),0),np.maximum(np.maximum(z0-z,z-z1),0))
def mix(a,b,t):return a+(b-a)*t
base=floor(x,z);assert np.isfinite(base).all()
north=interp(ct['trails']['SchoolRoad'],0,x,2)+4.45
south=interp(ct['trails']['CountryRoad'],0,x,2)-4.45
# A collar at old west lane and both valley mouths protects the existing paths.
rise=interp(ep['rise'][-48:],0,x,2)
south=np.minimum(south,mix(rise-2.28,south,ramp(102.,114.,u)))
sun=distance_box(-143.,-121.,-10.,7.)
cover=np.minimum.reduce([z-north,south-z,x+216.,u-60.7,z+59.,23.-z,sun-.77])
# The original B/C spire has been taken out at BOTH shoulders. The highest
# ground is behind the village, off-centre, and still below the forest summit.
mic=.53*np.sin(.61*x+.21*z)+.29*np.sin(.94*z+.23*x)+.23*np.cos(.57*z-.79*x)
stone=.59*np.sin(.23*x+.15*z)+.23*np.cos(.399*z-.168*x)+.22*np.sin(.52*z+.24*x)
wave=.55*np.sin(x*.065+z*.041)+.29*np.cos(z*.21+.083*x)+.41*stone+.11*mic
level=np.interp(u,[55,61,72,85,96,119,138,159,177,188,198,212,218],[12.3,13.55,15.53,17.64,18.97,19.38,19.99,20.56,19.92,18.33,14.7,5.5,4.4])
level+=wave*1.12+1.25*np.exp(-((z+25.+4*np.cos(x/16.))/10.)**2-((x+134.)/51.)**2)
# Fill onto the decompressed low slope, not down to a narrow road trench.
# The collar limits meet every original terrace before crossing any of its roads.
risegate=ramp(60.65,75.,u-1.1*stone)
shoulder_n=ramp(0.,20.5,z-north+.50*stone)
shoulder_s=ramp(0.,18.,south-z+.38*mic)
protect=ramp(.6,12.0,sun)
envelope=risegate*shoulder_n*shoulder_s*protect*ramp(216.,193.,u)*ramp(0.,2.,cover)
terrain=base+envelope*np.maximum(level-base,0.)
# The long rear landform gently unifies the two old peaks. A small height
# drift reads as woodland rather than an artificial perfectly level mesa.
PRESERVE=distance_box(-189.15,-157.65,-15.7,-8.35)
terrain=mix(terrain,19.51+.45*np.sin((x+169.)*.084)+.105*np.cos(.32*z+.18*x)+.008*(z+12.),
            (1.-ramp(0.,7.8,PRESERVE))*ramp(0.,4.,cover))
# New local destination, not a switchback or a prescribed road behind A02.
# The street passes across the gate (local side slip on the left).
# Its other end retains the existing forest walk of D without taking the
# house, the gate gap or the unspecified back garden as a public thoroughfare.
fork=(-94.45,-16.11,18.75)
turn=smoothpath([(-54.08,-7.04,12.735),(-55.85,-6.20,12.96),(-61.,-6.31,13.44),
    (-63.,-6.4,13.66),(-65.03,-6.66,13.862),(-71.5,-7.5,14.60),(-79.,-11.2,16.42),(-84.6,-13.51,17.75),
    (-88.,-14.7,18.26),(-90.48,-15.57,18.54),(-92.65,-15.8,18.75),fork,
    (-95.58,-15.38,18.75),(-96.6,-14.23,18.75),(-97.62,-13.69,18.75),GATE],1.25,.325)
branch=smoothpath([fork,(-95.1,-16.94,18.75),(-95.41,-18.49,18.75),(-95.31,-21.4,18.75),
    (-95.09,-25.83,18.75),(-95.34,-28.56,18.88),(-96.,-30.53,19.07),(-103.87,-30.45,19.37),(-113.15,-29.51,19.29),
    (-119.1,-27.75,19.22),(-124.21,-25.43,19.13),(-131.38,-24.12,19.13),(-139.,-23.18,19.56),
    (-146.22,-21.45,19.31),(-152.33,-18.55,19.26),(-161.55,-15.24,19.84),
    (-167.77,-13.27,19.65),(-174.,-12.,19.35)],2.6,.39)
alley=smoothpath([(-65.03,-6.66,13.862),(-65.13,-9.31,14.),(-65.14,-11.87,14.12),
                  (-65.02,-14.24,14.17),(-65.15,-17.14,14.36),(-65.10,-20.18,14.69)],.69,.36)
trunk=np.vstack([slit[:-1],turn])
dpath,ypath=sweep(trunk,10.5); dbranch,ybranch=sweep(branch,9.)
dalley,yalley=sweep(alley,6.);dp=distance_box(*PAD)
join=ramp(45.69,46.29,u)
# Respect all old eastern building platforms, including the 29th foundation.
# The house opposite the slot ends at -7.994 Z; the bend clears it by 1.60m.
front_width=np.interp(u,[45,50,53.86,56.7,61,66,78,95],[.75,.76,.84,1.24,1.38,1.56,1.50,1.38])
outer_width=np.interp(u,[45,50,54,56.7,61,69,95],[1.54,1.54,1.49,2.14,2.76,6.06,8.19])
close=join*(1.-ramp(front_width,outer_width,dpath))
side=(1.-ramp(.91,8.72,dbranch))*ramp(.32,2.73,dpath)
slip=(1.-ramp(1.02,3.65,dalley))*ramp(.28,1.78,dpath)
ground=mix(terrain,ybranch+.06*mic,side)
ground=mix(ground,yalley,slip)
ground=mix(ground,ypath+np.minimum(dpath,1.2)*.009*stone,close)
# A compact garden terrace holds the whole extant gate, engawa, living, kura
# and outer sill, with a naturally planted transition, not a cut-off rear cliff.
deckdist=distance_box(-113.30,-92.50,-26.53,-7.35)
benchweight=(1.-ramp(0.,6.25,deckdist)) * (1-ramp(-91.9,-87.,x))
benchweight*=1.-ramp(.15,1.,-x-115.)*ramp(0.,6.15,6.15-sun)
benchweight*=1.-(1.-ramp(.18,3.11,dbranch))*ramp(-27.20,-29.12,z)
ground=mix(ground,18.75,benchweight)
# Doorstep reference lines belong to actual rooms; no blind streets behind.
guard=distance_box(-114.5,-89.2,-27.35,-6.12)
preview=[];gated=[];subdist=np.full_like(x,1e5);yard_distance=guard.copy()
for i,row in enumerate(UPPER):
    hx,hz,hy,nx,nz,w,d,lv,kind=row
    us=(x-hx)*nz-(z-hz)*nx; depth=(x-hx)*nx+(z-hz)*nz
    apron=np.hypot(np.maximum(0.,abs(us)-w*.5-.14),np.maximum.reduce([-depth-d-.12,depth-.16,np.zeros_like(x)]))
    yard_distance=np.minimum(yard_distance,apron)
    fade=(1.-ramp(.05,1.57,apron))*ramp(1.40,2.28,dpath)
    ground=mix(ground,hy-.063+.012*stone,fade)
    udoor=w*.241*(-1 if i%2==0 else 1)
    Xd=hx+nz*udoor;Zd=hz-nx*udoor
    start=turn[np.argmin((turn[:,0]-Xd)**2+(turn[:,1]-Zd)**2)]
    door=np.array([(Xd+nx*.64),(Zd+nz*.64),hy-.034])
    q=smoothpath([start,door],.3,.25);dsub,hsub=sweep(q,2.6)
    subdist=np.minimum(subdist,dsub)
    ground=mix(ground,hsub,(1.-ramp(.65,1.3,dsub))*ramp(1.,1.97,dpath))
    gated.append(q)
    rr=np.array([[hx+nz*a+nx*b,hz-nx*a+nz*b] for a in (-w*.5,w*.5) for b in (-d,0.)])
    preview.append([f(rr[:,0].min()),f(rr[:,0].max()),f(rr[:,1].min()),f(rr[:,1].max()),hy])
# Feather outside the eastern lots into a bank. Prevent a narrow trough from
# cutting back into each lot where the low-resolution dock and hillside meet.
wupper=np.minimum.reduce([dpath,dalley,dbranch,guard,yard_distance])
graft=(1.-ramp(0.,3.48,wupper))*ramp(59.14,61.50,u)
for i in range(16):
    ground=mix(ground,soften(ground),.68*ramp(.40,1.49,wupper)*ramp(.87,2.02,sun))
# Hold the final net heights at the two gates, even if road shoulder masks
# overlap the future planting strip.
ground=mix(ground,ybranch,(1.-ramp(.44,1.47,dbranch))*ramp(.41,1.94,dpath))
ground=mix(ground,ypath,join*(1.-ramp(.36,front_width+.1,dpath)))
ground=mix(ground,18.75,1.-ramp(0.,1.66,deckdist))
# Diffuse the cut on the lee side using a non-uniform metre-based kernel.
# This broadens the gradient without changing protected footway endpoints,
# foundations, flower plot or the east door apron.
from functools import lru_cache
def blur_m(h,r):
    for axis,gridv in enumerate([X,Z]):
        k=np.exp(-.5*((gridv[:,None]-gridv[None,:])/r)**2)*np.gradient(gridv)[None,:]
        k/=k.sum(axis=1)[:,None]
        h=(k@h if axis==0 else h@k.T)
    return h
free=ramp(.95,3.2,dbranch)*ramp(0.,3.24,deckdist)*ramp(.6,2.58,sun)*ramp(0.,2.93,cover)*ramp(77.,93.,u)*ramp(1.5,5.5,dpath)
for _ in range(5):
    ground=mix(ground,blur_m(ground,1.76),free*.85)
ground=mix(ground,18.75,1.-ramp(.0,1.65,deckdist))
# Fillet the natural lee bank between the outside of the house fence
# and the old cultivated strip. Two constrained Hermite joins leave every
# point of the flower bed untouched, including its lowest corner.
def tangent(t,delta=.15):
    t=np.clip(t,0.,1.)
    return (t*t-np.maximum(0.,t-delta)**2-np.maximum(0.,t+delta-1.)**2)/(2.*delta*(1.-delta))
def column(xx):
    return sample_field(ground,X,Z,xx,Z)[None,:]
def row(zz):
    return sample_field(ground,X,Z,X,zz)[:,None]
def join_rows(a,b,start,stop):
    t=tangent((z-a)/(b-a),.175)
    return mix(row(a),row(b),t)
smoothed=join_rows(-22.,-10.65,-144.,-117.)
blend=(z>=-22.)*(z<=-10.65)*ramp(-143.,-131.,x)*ramp(-116.,-121.,x)
ground=mix(ground,smoothed,blend)
a,b=-120.875,-112.75
strip=mix(column(a),column(b),tangent((x-a)/(b-a),.113))
weight=((x>=a)&(x<=b))*ramp(-20.,-13.,z)*ramp(9.,-3.,z)
ground=mix(ground,strip,weight)
# Continue the front bench out over the six new foundations, rather than
# stopping exactly against the back walls. Vary the bank width with grade.
for hx,hz,hy,nx,nz,w,d,lv,kind in UPPER:
    u0=(x-hx)*nz-(z-hz)*nx; t0=(x-hx)*nx+(z-hz)*nz
    dist=np.hypot(np.maximum(0.,abs(u0)-w*.5-.10),np.maximum(0.,-t0-d-.15))
    inner=hy-.134-.57*dist+.17*mic*ramp(.05,1.7,dist)
    f0=ramp(-d+.10,-d-.17,t0)*ramp(2.5,4.1,dpath)*ramp(1.,2.5,dbranch)*ramp(7.75,4.,dist)
    f0*=ramp(0.,1.15,south-z)*ramp(1.43,2.78,dalley)
    ground=mix(ground,np.maximum(inner,ground),f0)
# Cross-grade transition into undisturbed earth, with control points every
# 25 cm at corners where roof setbacks would otherwise leave a sharp fold.
free=ramp(.22,1.31,guard)*ramp(.47,1.45,subdist)*ramp(.07,.61,yard_distance)*ramp(.60,1.68,dbranch)*ramp(.88,1.66,dalley)*ramp(1.14,2.44,dpath)*ramp(.155,1.1,sun)*ramp(.90,2.64,south-z)*ramp(54.84,56.26,u)*ramp(119.8,112.,u)*ramp(15.5,4.,z)
for _ in range(4):
    ground=mix(ground,blur_m(ground,.59),free*.79)
# The first upper cottage sits beside, not on top of, the fifth
# harbor cross-lane. Ease out its rear bank before the lane shoulder,
# particularly at the southern return where two grades diverge.
edge=(1.-ramp(.92,2.37,abs(x+54.1)))*ramp(-3.65,-1.55,z)
ground=mix(ground,base,edge)
# Last construction pass. Each old stone plinth has to stay readable
# after the neighbouring gardens' independent berms have been smeared.
# Fit the earth right up to each sill without changing its direct path.
for hx,hz,hy,nx,nz,w,d,lv,kind in UPPER:
    us=(x-hx)*nz-(z-hz)*nx;depth=(x-hx)*nx+(z-hz)*nz
    apron=np.hypot(np.maximum(0.,abs(us)-w*.5-.17),np.maximum.reduce([-depth-d-.185,depth-.17,np.zeros_like(x)]))
    shoulder=(1.-ramp(.02,1.29,apron))*ramp(1.20,1.95,dpath)*ramp(.70,1.85,dbranch)
    ground=mix(ground,hy-.065+.008*stone,shoulder)
# Ease the fifth cross-lane into the new higher central path on both sides.
# The first E candidate rose too abruptly over this 35 cm crossfall, even
# though its W-E traverse was fine. Lock its E-W profile, extend falloff in Z.
slot4=ramp(52.72,53.47,u)*ramp(55.59,54.78,u)*ramp(3.34,4.67,-z)*ramp(10.23,8.49,-z)
slot_target=np.interp(u,[52.,54.08,55.85],[12.676,12.735,12.96])+np.interp(-z,
    [3.1,4.35,5.4,6.38,7.05,7.69,9.2,10.2],[-1.25,-.84,-.422,-.089,0.,-.038,-.522,-.77])
ground=mix(ground,slot_target,slot4)
# Keep the upper underlay below feet where the old base is higher. Its
# original surface is left exposed outside any designed rise.
sink=.11
terrain=ground-sink*(1.-ramp(.015,.135,ground-base))
bed=np.maximum(terrain,base)
active=terrain>base+.0008
def surface(xq,zq):return np.maximum(floor(xq,zq),sample_field(terrain,X,Z,xq,zq))
def track(row):
    row=row.copy();row[:,2]=surface(row[:,0],row[:,1]);return row
slit,turn,branch,alley=[track(r) for r in [slit,turn,branch,alley]]
# The first 0.8m is on the overlying cross-lane, not its buried earth.
slit[0,2]=np.interp(-slit[0,1],-np.array(B.TIERS[3])[:,1],np.array(B.TIERS[3])[:,2])
for label,row in zip(['slit','turn','branch','alley'],[slit,turn,branch,alley]):
    grade_v=np.diff(row[:,2])/np.linalg.norm(np.diff(row[:,:2],axis=0),axis=1)
    print(label,'grade max',np.round([np.min(grade_v),np.max(grade_v)],3),'extreme at',np.round(row[np.argmax(np.abs(grade_v))],3))
assert np.isfinite(terrain).all()
np.savez_compressed(CHECK/'grade.npz',X=X,Z=Z,base=base,bed=bed,skin=terrain)
# The same checkerboard convention as ground_sampler.sample_field.
ix=np.arange(terrain.size,dtype=np.int32).reshape(terrain.shape)
a,b,c,d=ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]
even=(np.indices(a.shape).sum(axis=0)&1)==0
tri=np.stack([a,b,np.where(even,c,d),np.where(even,a,b),c,d],axis=-1).reshape(-1,3)
tri=tri[active.ravel()[tri].any(axis=1)]
vertices,nid=np.unique(tri.ravel(),return_inverse=True)
gx,gz=np.gradient(terrain,X,Z)
norm=np.stack([-gx,np.ones_like(x),-gz],axis=-1);norm/=np.linalg.norm(norm,axis=-1)[...,None]
# Keep the existing hand-painted ground material. Irregular mottled wear
# follows ground vertices all the way from the last house row to the gate.
wear=1.-ramp(.36*front_width,front_width+.14,dpath+.09*mic+.037*stone)
wear=np.maximum(wear,.85*(1.-ramp(.27,1.04,dalley+.1*mic)))
wear=np.maximum(wear,(1.-ramp(.24,.97,dbranch+.092*mic))*.76*ramp(-174.,-168.,x))
wear=np.maximum(wear,(1.-ramp(.21,.84,subdist+.09*mic))*.94)
wear=np.maximum(wear,.19*(1.-ramp(.0,1.42,deckdist)))
# Encode a sharp, continuous residential mineral finish and integral side
# channels on the actual terrain. No second coplanar ground surface.
# The narrow approach peels left here; the main street bends right with
# uncapped public drainage. Behind the side of A02 it gives way to soil.
junc=np.argmin(np.linalg.norm(turn[:,:2]-branch[0,:2],axis=1))
street=np.vstack([slit[:-1],turn[:junc],branch[:50]])
ds,ys=sweep(street,6.)
sd=np.interp(u,[45.,50.,53.76,55.74,62.,66.,71.,78.,85.,88.,91.,93.,96.],
    [.79,.82,.83,1.20,1.44,1.57,1.52,1.61,1.56,1.36,1.32,1.40,1.41])
sd*=1.-.30*ramp(-25.4,-31.2,z)
main=(1.-ramp(sd-.011,sd+.215,ds))*ramp(-31.12,-26.51,z)
# Flush stone continuation of the existing cross-lane, not a grass-topped lump.
main=np.maximum(main,(1.-ramp(.745,.881,abs(x+54.08)))*ramp(3.42,4.04,-z)*ramp(9.69,8.53,-z))
spur=(1.-ramp(.74,.93,dpath))*ramp(93.32,95.00,u)
arch=(1.-ramp(1.22,1.33,dalley))*ramp(-20.32,-18.7,z)
cross=(1.-ramp(.66,.775,subdist))
trowel=np.maximum.reduce([main,spur,arch,cross])
# Darken toward gutter rims; separate pearl path narrowing under the torii.
margins=ramp(.06,.28,sd-ds)
whiteway=(1.-ramp(.69,.80,dalley))*ramp(-8.08,-8.56,z)
mineral=trowel*(.755+.121*margins+.114*whiteway)
# Keep the outer street naturally shaded up to the start of every wall.
courtyard=(1.-ramp(0.,.84,distance_box(-100.6,-95.,-21.9,-8.43)))
mineral=np.maximum(mineral,courtyard*.808)
wear=np.where((ds<sd+.35)&(z>-27.0),np.minimum(wear,.22),wear)
exposure=1.-ramp(.30,.83,norm[:,:,1]+.046*stone+.08*mic)
# Domain 1 only, B in [0,.16] is lime pavement; original flora is >=.24.
tint=np.stack([wear,exposure,np.where(mineral>0.,np.minimum(.313,.885-mineral),np.maximum(.246,.54+.106*stone+.077*mic))],axis=-1).clip(0.,1.)
pos=np.stack([x,terrain,z],axis=-1)
v,n,k=[q.reshape(-1,3)[vertices] for q in (pos,norm,tint)]
m=MeshBuilder(seed=230817)
m.groups["RidgeMantle-col"]=[v,n,k,nid.tolist()]
print("Ridge mesh",len(v),"shared vertices",len(tri),"faces; max Y",v[:,1].max())
m.export(A/'HarborRidgeStudy.glb')
# Diet for the former isolated summit. The retired wood groups are generated
# in matching trunk/crown runs; never crop one end of a branch or part of a tree.
def dress():
    orig=GLB(S0/'AnimeTerrainDressing.glb')
    target=MeshBuilder()
    kills={'TimberWood':[(1380,1460),(2420,2520),(3556,3592)],
           'GrassTerrain':[(1168,1302),(3664,3900)]}
    for k in orig.meshes:
        p=orig.read(k);tri=orig.read(k,'indices')
        keep=np.ones(len(tri),bool)
        for start,end in kills.get(k,[]):
            q=p[tri[start:end]].reshape(-1,3)
            assert np.max(q[:,0])<-17 and np.min(q[:,0])>-120
            keep[start:end]=False
        emit_selection(target,orig,k,keep)
    target.export(A/'AnimeTerrainDressing.glb')
    write('anime_terrain_sprays',[p for i,p in enumerate(read('anime_terrain_sprays')) if not(152<=i<160 or 256<=i<266 or 343<=i<346)])
dress()
# Distinct individual parcels on the arrival route. Baked villa normals and
# terrain distance are passed to the existing kits in metres, not scaled.
D=B.D
B.L=floor
def port_floor(x,z):
    return np.where((np.asarray(x)<-44.0)&(np.asarray(x)>-218.)&(np.asarray(z)<24)&(np.asarray(z)>-60),surface(x,z),floor(x,z))
B.L=port_floor
B.deck(B.MAIN,1.021,True)
for path in B.TIERS:B.deck(path,.816)
B.deck(B.BACK,.797)
for path in B.CROSS:B.deck(path,.732)
B.lane([B.MAIN[-1],(-103.69,13.45,4.82),(-105.67,15.14,4.82)],1.04,.078,False,False)
for k,v,w in [(18,22,1),(25,28,1),(34,39,1),(44,48,1),(54,61,1)]:B.viewrail(B.MAIN,1.021,w,k,v)
B.viewrail(B.TIERS[2],.816,-1,1,6)
def tag(x,z,h,yaw,s):B.sign(x,z,float(grade(x,z,h)),yaw,s)
tag(-37.52,1.37,23.34,.22,'← 加藤家')
tag(-46.57,2.28,26.16,1.55,'↑ 加藤家')
B.sign(-11.48,20.58,float(floor(-11.48,20.58)),1.435,'坂道・加藤家')
B.sign(-35.34,12.04,float(floor(-35.34,12.04)),.0,'↑ 海見坂')
B.sign(-105.13,17.10,float(floor(-105.13,17.10)),2.04,'坂下 ↗')
B.sign(-110.92,12.9,float(floor(-110.92,12.9)),.916,'← 西村')
D.box(M,'40607d',(-35.658,float(grade(-35.658,4.46,22.10))+.64,4.46),(.028,.29,.239))
# Continuous facings and low returning thresholds. No giant flights across
# the slope or directly up the sides of the foundations.
stoops=json.loads((S0.parent.parent/'proof/natural-walk/checks/stoops.json').read_text())
for i,(x0,y0,z0,w,d,h) in enumerate(homes[:30]):
    zz,level,lane=door_data[i]
    front=x0+.5*d
    small=local(921+i);color=['58483b','655143','5c4942'][i%3]
    B.window(small,0,1.20,.254,1.248,2.03,'40332c',color,i,True)
    B.lean(small,0,2.57,.16,1.78,.73,'51585f')
    solid(small,M,'a39787',.799,1.02,.32,.227,.33,.145)
    stamp(D,small,front,zz,y0,1.,0.)
    cut=i in (1,12,25,29)
    ledge=front+(.34 if cut else .91)
    stop=max(ledge+.21,lane-.65); top=y0+.115
    clear_stop=min(stop,lane-.275)
    # Even narrow gaps get a single walkable bevel with tucked-in corners.
    topx=min(ledge,clear_stop-.23)
    toe=min(lane-.137,max(clear_stop,topx+.46))
    t=np.array([[front+.01,top-.003],[topx,top-.003],[toe,level-.033]])
    for (x1,y1),(x2,y2) in zip(t,t[1:]):
        D.face(B.PILE,'808080',[(x1,y1,zz-.53),(x1,y1,zz+.53),(x2,y2,zz+.53),(x2,y2,zz-.53)])
    if cut or stop>front+1.02:
        p0=front+(.22 if cut else .94)
        if stop>p0+.018:
            solid(D,S,D.tint('a6a59d'),(p0+stop)*.5,(top+level-.597)*.5,zz,stop-p0,top-level+.53,1.12,bot_ao=.77)
    entry=max(front+.36,topx-.03)
    stoops['Dk%02d'%i]=[[f(lane),f(level),f(zz)],[f(entry),f(top),f(zz)]]
    if lane-front>2.19:
        qz=z0-(zz-z0)*1.21
        sy=max(y0,float(port_floor(front+.85,qz)))
        B.spray(front+.86,sy+.458,qz,.54,.76,.57)
        D.tube(S,'ac785d',(front+.86,sy-.16,qz),(front+.86,sy+.27,qz),.144,8,.195)
# Return the cedar treatment around the exposed ends of the old downhill
# homes. Their geometry and doorway coordinates are unaltered: the trim
# sits against the existing plaster, not out on the walk line.
def return_facing(i,side):
    x0,y0,z0,w,d,height=homes[i]
    m=local(4520+i)
    if side==0: # blank back at the upper bend
        ax,az,nx,nz,L=x0-.5*d,z0,-1.,0.,w
    else:
        ax,az,nx,nz,L=x0,z0+.5*w*side,0.,float(side),d
    cedar=['735039','654638','6c5040','87624d'][i%4]; dark='463126'
    solid(m,S,'888478',0.,.078,.028,L+.03,.405,.11)
    B.boards(m,0.,.608,.045,L-.039,.69,cedar,.153)
    for a in [-L*.5+.085,L*.5-.085]:
        solid(m,W,dark,a,height*.5,.058,.119,height+.034,.118)
    for c in (.304,.982,2.764):
        solid(m,W,cedar,-.014,c,.096,L-.14,.074,.071)
    B.lean(m,.014,2.64,.083,L*.738,.316,'4d565e')
    if i%2==0 and side!=0:
        # Waist-high slats sit in front of the original windows.
        t=L*.554
        for j in range(13):solid(m,W,dark,(j-6)*t/12.,1.37,.125,.031,.62,.047)
        for h in [1.065,1.675]:solid(m,W,cedar,0.,h,.135,t+.17,.054,.058)
    else:
        for sgn in (-1,1):
            B.boards(m,sgn*L*.322,1.73,.043,L*.145,1.453,cedar,.122)
    if height>5.:
        for y0a in [3.048,5.41]:solid(m,W,dark,0.,y0a,.074,L-.085,.083,.105)
    if side==0:
        B.window(m,-.61,1.716,.088,2.36,1.41,dark,cedar,i,False)
        B.window(m,.42,4.441,.085,2.27,1.25,dark,cedar,i+1,False)
        B.lean(m,.37,5.32,.095,3.02,.43,'555862')
    u=L*.425*(-1 if i%2 else 1)
    m.tube(M,'685e55',(u,-.08,.162),(u,height-.16,.162),.041,9)
    for c in (.39,1.26,2.48):
        m.tube(M,'9f9084',(u,c,.162),(u,c+.037,.162),.057,8)
    stamp(D,m,ax,az,y0,nx,nz)
for i,side in [(18,1),(19,-1),(23,1),(24,-1)]:return_facing(i,side)
# The old-in-place terraces combine a two-metre grid and rigid dwellings.
# At the high side of a plot, use a measured stepped masonry skirt instead
# of chopping more earth out from underneath a neighbour's paved lane.
# Bond to the same load-bearing footprint; no secondary walkable plane.
returns=[]
for i,(ax,ay,az,w,d,hh) in enumerate(homes[:30]):
    for j,(nx,nz) in enumerate([(-1.,0.),(0.,1.),(0.,-1.),(1.,0.)]):
        cx=ax+.5*d*nx;cz=az+.5*w*nz;length=w if nx else d
        edges=np.linspace(-.5*length,.5*length,1+math.ceil(length/1.16))
        blocks=local(3704+5*i+j)
        for l,r in zip(edges,edges[1:]):
            u=np.linspace(l,r,19)
            hx=cx+nz*u;hz=cz-nx*u
            high=max(float(np.max(port_floor(hx+t*nx,hz+t*nz))) for t in (0.,.048)) - ay
            low=float(np.min(port_floor(hx,hz)))-ay
            if high<=.087:continue
            h=math.ceil((high+.065)/.129)*.129
            if nx==1.:
                # The existing doorstep is open: never run a rock course
                # across the front sill, only the exterior corner.
                door=-(door_data[i][0]-az)
                if r>=door-.96 and l<=door+.96:
                    if r>door+.96:l=door+.96
                    elif l<door-.96:r=door-.96
                    else:continue
            if r-l<.135:continue
            assert h<1.08
            bottom=min(-.06,low-.161)
            solid(blocks,Stone,'79746d',(r+l)*.5,(bottom+h)*.5,.015,r-l+.003,h-bottom,.113,bot_ao=.67)
            B.masonry(blocks,l,r,max(bottom,-.32),h-.04,.069,'928f88',.258)
            solid(blocks,S,'aaa79b',(l+r)*.5,h-.028,.081,r-l-.006,.072,.146)
            returns.append([i,j,f(l),f(r),f(high),f(h)])
        stamp(D,blocks,cx,cz,ay,nx,nz)
(CHECK/'uphill-stone.json').write_text(json.dumps(returns))
print('High-side stone returns',len(returns),'max stone course height',max(t[-1] for t in returns))
# Blend the low-side approach continuously into the first residential
# intersection, not up a cross-edge between two sloping triangle fans.
for (az,ay),(bz,by) in zip([(19.97,6.925),(20.39,7.304),(20.88,7.535)],[(20.39,7.304),(20.88,7.535),(21.38,7.492)]):
    D.face(B.PILE,'808080',[(-20.97,ay-.047,az),(-20.97,by-.047,bz),(-19.80,by+.049,bz),(-19.80,ay+.049,az)])
B.shutter_shed(float(grade(-32.55,22.06,8.24)))
B.garden();B.tiled(D)
# Transfer the existing white torii to the side opening instead of creating a
# second token gate in a different village. Preserve all distant C lane repairs.
old=GLB(S0/'PortHillsideAlleys.glb')
gate_old=local()
B.D=gate_old;B.L=lambda a,b:float(read('kato_walk')['torii'][1])
B.torii(gate_only=True)
B.D=D;B.L=port_floor
def tri_key(tri):
    return [tuple(t) for t in np.round(tri.reshape(-1,9)*500.).astype('int32')]
for k in old.meshes:
    p=old.read(k);tri=old.read(k,'indices')
    keep=p[tri,0].mean(1)<-121.
    if k in gate_old.groups:
        q,n,c,t=gate_old.groups[k]
        if len(t):
            st=np.asarray(q,dtype=np.float32)[np.asarray(t).reshape(-1,3)]
            cent=p[tri].mean(1); ids=np.where((abs(cent[:,0]+262.65)<3.4)&(abs(cent[:,2]+.72)<.74))[0]
            # Exact indexed runs are shared between both versions of the kit;
            # the old stored Y may have lost at most .00005 m precision.
            keys=np.array([r for r in st[:1]],np.float32).reshape(-1,9)
            err=np.abs(p[tri[ids]].reshape(-1,9)-keys[0]).max(1)
            start=int(ids[np.argmin(err)]);end=start+len(st)
            assert np.max(abs(p[tri[start:end]]-st))<.00019,(k,start,len(st),err.min())
            keep[start:end]=False
    emit_selection(D,old,k,keep)
B.sprays.extend([r for r in read('port_alleys_sprays') if r[0]<-121])
B.signs.append(['↖ 西村',*read('kato_walk')['signs'][-1][1:]])
# A narrow side precinct to the north; the path to the house passes it,
# rather than going under the gate. No shrine building is inferred beyond.
B.torii(-65.11,-11.79,True)
for a0,a1,mode,high in [((-67.83,-9.66),(-67.93,-15.48),'clay',1.31),((-67.93,-15.48),(-67.81,-20.57),'block',1.04),((-62.32,-10.19),(-62.35,-17.27),'stone',.53),((-62.35,-17.27),(-62.56,-20.91),'clay',1.52)]:
    wall(D,port_floor,a0,a1,high,mode,face=1 if a0[0]<-65 else -1)
# Six cottage infills (two on the uphill side), varied setback, frontage,
# timber species and roof pitch. Avoid overlapping a garden wall or the trail.
for i,row in enumerate(UPPER):
    house(D,port_floor,row,100+i)
    run=track(gated[i]); stoops['Up%02d'%i]=xyz(run[[0,-1]])
    hx,hz,hy,nx,nz,w,d,lv,kind=row
    # Vary the small gardens rather than mirror a planter at every corner.
    front=-1 if i%2==0 else 1
    signs=[front] if i!=3 else [-front]
    for sign in signs:
        side=w*sign*.414
        tx,tz=hx+nz*side+nx*.51,hz-nx*side+nz*.51
        fy=float(surface(tx,tz));r=.146+.027*(i%3);h=.202+.026*(i%2)
        D.tube(S,'967350' if i%2 else '87766c',(tx,fy-.064,tz),(tx,fy+h,tz),r*.66,9,r)
        D.tube(S,'b78a66' if i%2 else 'aaa091',(tx,fy+h-.055,tz),(tx,fy+h+.009,tz),r+.011,9,r+.011)
        B.spray(tx,fy+h+.17,tz,.451+.093*(i%3),.54+.082*(i%2),.52)
    if i in (0,1,2,4,5):
        off=.867 if i in (0,5) else 1.021
        def at(u,q=off):
            return (hx+nz*u+nx*q,hz-nx*u+nz*q)
        l,r=sorted([-.102*front,-.467*w*front])
        h=[.414,.57,.49,.48,.76,.464][i]
        a=at(l);b=at(r)
        top=hy+h
        wall(D,port_floor,a,b,h,'block' if i in (1,5) else 'stone',base=top,face=1)
        if i in (0,2,4,5):
            for j,u in enumerate(np.linspace(l+.24,r-.24,5)):
                tx,tz=at(u,off-.243)
                B.spray(tx,top+.14+.054*math.sin(j*1.5+i),tz,.785,.645+.067*(j%3),.724)
            if i==4:
                for j,u in enumerate(np.linspace(l+.44,r-.49,3)):
                    tx,tz=at(u,off-.36)
                    B.spray(tx,top+.49+.115*math.cos(j),tz,.748,.68,.756)
def added_shrub(a,b,c,w,h,d):B.spray(a+224,b+18.75,c-60,w,h,d)
def at_screen(a,c):return float(port_floor(a+224,c-60))-18.75
screen=local();kato_corner.enclosure(screen,at_screen,added_shrub)
stamp(D,screen,224.,-60.,18.75,0.,1.)
# Short, asymmetric garden returns lead into the existing side facade, not
# a continuous hard retaining wall around the hill. Leave door gaps clear.
for a,b,h,mode,face in [
    ((-62.88,-2.65),(-62.39,.78),.42,'stone',1),
    ((-71.85,-3.29),(-71.55,.52),.81,'block',-1),
    ((-79.83,-6.53),(-79.40,-3.21),.51,'stone',1),
    ((-73.0,-11.31),(-69.75,-10.38),.59,'stone',1),
    ((-90.47,-10.96),(-88.64,-10.45),.77,'stone',1)]:
    wall(D,port_floor,a,b,h,mode,face=face)
# A modest former garden in west village: no second residence remains.
E.install(D,B,port_floor,homes,UPPER,street,turn,branch,alley,gated)
for j in range(7):
    ax=-330.5+2.9*math.sin(j*.72);az=36.95+1.95*j
    val=float(floor(ax,az))
    D.tube(W,'685143',(ax,val-.26,az),(ax-.2,val+1.8,az+.15),.099,8,.058)
    for side in (-1,1):
        D.tube(W,'685143',(ax-.12,val+1.14,az),(ax+.54*side,val+2.26,az+.34*side),.048,6,.019)
        B.spray(ax+.59*side,val+2.46,az+.34*side,2.25,2.03,2.38)
    B.spray(ax-.04,val+2.98,az+.11,2.08,1.88,2.37)
ep.update(signs=B.signs,retaining_panels=len(B.supports),
    torii=[-65.11,f(surface(-65.11,-11.79)),-11.79],upper=[list(r) for r in UPPER])
write('kato_walk',ep);write('port_alleys_sprays',B.sprays)
(CHECK/'stoops.json').write_text(json.dumps(stoops,ensure_ascii=False))
D.export(A/'PortHillsideAlleys.glb')
# Regenerate only the canopy on the new earth. Do not seed a hedge in lieu
# of an actual hill; every standing tree retains a measured soil point.
gardens=[]
for r in read('dock_trees'):
    ax,ay,az,dh=r
    if -119.<ax<-54.9 and -49<az<24.:continue
    if -54.9<=ax<-17 and -48.<az<25:
        ay=f(float(floor(ax,az)))
        if not math.isfinite(ay):continue
        dh=min(dh,5.85)
    gardens.append([ax,ay,az,dh])
# Staggered yard trees within pre-existing gaps. The entry square is
# still at original grade: these bring the canopy ABOVE isolated tiled eaves
# without raising a second mountain to compensate for foreground parallax.
for ax,az,dh in [(-25.38,-14.4,10.98),(-25.41,-5.44,6.67),(-25.06,3.55,5.35),
                 (-25.13,12.61,11.20),(-32.8,-17.32,13.07),(-33.11,-8.31,14.21),
                 (-33.2,.56,4.55),(-32.28,9.09,5.15),(-41.4,-14.62,13.19),
                 (-41.60,-5.8,13.4),(-50.22,-16.3,14.25),(-50.53,1.50,14.34),
                 (-50.56,9.81,12.75),(-57.96,-15.9,13.52)]:
    h=floor(ax,az)
    if all(abs(ax-x)>(d/2+.45) or abs(az-z)>(w/2+.45) for x,y,z,w,d,ht in homes):
        gardens.append([ax,f(h),az,dh])
write('dock_trees',gardens)
rng=np.random.default_rng(2292)
n=10000
rx=rng.uniform(-212.,-54.90,n);rz=rng.uniform(-52.,13.57,n)
ixq=X.searchsorted(rx);izq=Z.searchsorted(rz)
heights=surface(rx,rz);native=floor(rx,rz)
dist=np.minimum.reduce([dpath,dbranch,dalley,subdist,guard,yard_distance,distance_box(*YARD),
    sun,distance_box(-61.32,-53.29,-42.5,-7.86)])
slope=np.hypot(*np.gradient(bed,X,Z))
height_gap=dist[ixq,izq];sl=slope[ixq,izq]
trees=[];brush=[]
for j,(a,c,h,b,g,d) in enumerate(zip(rx,rz,heights,native,sl,height_gap)):
    if d<1.45 or h<5.50 or h-b<.07 or not np.isfinite(h):continue
    if cover[ixq[j],izq[j]]<1.45:continue
    biota=.49+.27*np.sin(.224*a+.171*c)+.24*np.cos(.29*c-.125*a)
    k=rng.random()
    if g<1.38 and d>2.25 and k<.29+.54*biota:
        height=rng.uniform(3.55,7.39) if g<.86 else rng.uniform(2.75,5.18)
        if -113.<a<-58. and c>-18:height*=.81
        if d<height*.29+.72:continue
        if any((a-jx)**2+(c-jz)**2 < (.234*(jt+height)+.27)**2 for jx,jy,jz,jt in trees):continue
        trees.append([a,h,c,height])
    elif d>1.64 and g<1.68 and k<.23+.30*biota and (x[ixq[j],izq[j]]< -102 or j%2==1):
        brush.append([a,h,c,rng.uniform(.36,1.59 if g>.53 else 1.04)])
# Use a few rooted shade trees outside the narrow windows; no foliage in sight
# of door-to-path approaches or at the unobstructed bend by the white arch.
for ax,az,ht in [(-65.45,-22.43,5.3),(-63.24,-22.94,4.9),(-70.17,-18.09,4.3),(-78.48,-.04,3.9),(-95.2,-4.16,4.1),(-113.7,-5.6,4.6),(-116.35,-14.45,5.75)]:
    if all((ax-xx)**2+(az-zz)**2>5.95 for xx,yy,zz,tt in trees):
        trees.append([ax,float(surface(ax,az)),az,ht])
print('Canopy:',len(trees),'young plants',len(brush),'retained gardens',len(gardens))
def metrics():
    k=np.unravel_index(np.argmax(terrain),terrain.shape)
    higher=remap(old_rec['higher']);higher[-1]=xyz(slit)[0]
    rec=dict(old_rec)
    rec.update(site=[-105.,18.75,-16.],gate=[-99.85,18.75,-13.48],plate_xz=list(PAD),
        peak_old=old_rec['peak_new'],peak_new=[f(x[k]),f(terrain[k]),f(z[k])],
        occupied_frontages=preview,empty_reserves=[],climb=ep['scenic'][:56],higher=higher,slit=xyz(slit),turn=xyz(turn),
        study='E',street=xyz(street),junction=xyz([turn[junc]])[0],saddle=xyz(branch),court=xyz(alley),trees=np.round(trees,4).tolist(),bracken=np.round(brush,4).tolist(),
        back_y_range=[f(np.min(bed[PRESERVE<.001])),f(np.max(bed[PRESERVE<.001]))],
        earth_raised_m2=f(np.sum(area*active)),earth_added_m3=f(np.sum(area*(bed-base))),
        new_bench_area_m2=f((PAD[1]-PAD[0])*(PAD[3]-PAD[2])),
        old_high_ground=old_rec['new_high_ground'],
        new_high_ground={str(h):f(np.sum(area*(bed>=h))) for h in [10,15,18,20,25,35,45]},
        note='A02 in place; no roof proxy. Access turns left at the through lane to the wooded reserve; the gate is not the road end. Geometry beyond the fence is game-inferred, not sourced geography.')
    write('harbor_ridge_study',rec)
    print('Tablet',rec['peak_new'],'rear',rec['back_y_range'],'areas',rec['new_high_ground'])
    print('first steps',rec['slit'][:2],rec['turn'][:2])
metrics()
