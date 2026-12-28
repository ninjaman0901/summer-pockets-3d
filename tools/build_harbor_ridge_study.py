"""Rebuild the optional harbor-ridge clay study from the local KatoLane data.

No authored asset is moved.  Height is in local metres, +Y up; X increases
toward the ferry, Z toward the canteen.  Elevations and reserve plots are
design alternatives, not measurements from either reference work.
"""
from pathlib import Path
import json, math
import numpy as np
from ground_sampler import GLB, grid, sample_field, XS, ZS
from anime_mesh_lib import MeshBuilder, rgb, shade

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets/village"
P = ROOT / "proof/harbor-ridge"
C = P / "checks"
C.mkdir(parents=True, exist_ok=True)
def read(key): return json.loads((A/(key+'.json')).read_text())
ep = read('kato_walk')
contract = read('terrain_contract')
old = grid(GLB(A/'ground.glb').read('IslandGround-col'))
def floor(x,z): return sample_field(old, XS, ZS, x, z)
def ramp(a,b,val):
    t = np.clip((val-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def interp(path,ab,x,dim):
    q = np.asarray(path)
    q = q[np.argsort(q[:,ab])]
    return np.interp(x,q[:,ab],q[:,dim])
def color(a,b,t):
    return np.array(rgb(a))+(np.array(rgb(b))-rgb(a))*np.expand_dims(t,-1)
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

# x,z,y for the new design. The +X axis of the original garden gate still
# faces the sea. The two proposed masses are simple boxes with pitched tops.
HOUSE = (-79.,-15.,43.60)
PAD = (-88.2,-70.6,-25.85,-5.85)
GATE = (HOUSE[0]+5.15,HOUSE[1]+2.52,HOUSE[2])
# Enter a 3m opening between existing houses 24/25, cross the next tier,
# then follow the natural brow clear of the 30th house's southern footing.
p1 = [
 (-45.63,-7.08,30.530),(-46.51,-7.08,30.531),(-48.65,-7.13,31.293),
 (-50.12,-7.16,31.64),(-51.29,-7.14,31.399),(-52.51,-7.07,30.798),
 (-53.23,-7.04,30.425),(-54.08,-7.04,30.425)]
p2 = [
 (-54.08,-7.04,30.425),
 (-55.574,-6.901,30.508),
 (-56.589,-5.562,31.124),
 (-57.114,-3.772,32.22),
 (-58.37,-2.93,33.03),
 (-60.02,-2.94,33.6),
 (-62.75,-3.59,34.41),
 (-65.16,-2.57,35.23),
 (-67.15,-1.1,36.45),
 (-69.2,-1.25,37.45),
 (-70.03,-2.72,38.3),
 (-69.28,-4.73,39.4),
 (-68,-6.78,40.65),
 (-67.66,-9.26,41.83),
 (-68.71,-11.68,42.91),
 (-70.9,-12.48,43.628),
 (-72.88,-12.48,43.627),
 (-73.85,-12.48,43.6)]
def shoulder(points):
    q=np.array(points,float)
    for k in range(4):
        v=(q[1:]-q[:-1])*.25
        q=np.vstack([q[0],np.stack([q[:-1]+v,q[1:]-v],axis=1).reshape(-1,3),q[-1]])
    a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]
    b=np.linspace(0,a[-1],math.ceil(a[-1]/.31)+1)
    return np.stack([np.interp(b,a,p) for p in q.T],axis=-1)
slit, turn = smoothpath(p1), shoulder(p2)
# Dimensions come from the extant project's house shell and are used ONLY
# for the footprint check, never for instancing or duplicating the real home.
home = GLB(A/"KatoResidence.glb")
bounds = np.vstack([home.read(k) for k in home.meshes])
lo,hi = bounds.min(axis=0),bounds.max(axis=0)
assert PAD[0]<HOUSE[0]+lo[0]<HOUSE[0]+hi[0]<PAD[1]
assert PAD[2]<HOUSE[1]+lo[2]<HOUSE[1]+hi[2]<PAD[3]

# B broadens the two genuine shoulders of the same coastal rise, while the
# low trail between them remains open to the sky. No bridge over ValleyRoad.
# Nonuniform spacing keeps A's 25 cm traveller-side detail and a 50 cm pitch
# for the survey area out behind the reveal and beside the western fields.
step=.25
X=np.r_[np.arange(-218.,-108.,.50),np.arange(-108.,-60.+.01,step)]
Z=np.r_[np.arange(-60.,-28.,.50),np.arange(-28.,10.,step),np.arange(10.,22.01,.50)]
x,z=np.meshgrid(X,Z,indexing='ij')
u=-x
area=np.outer(np.gradient(X),np.gradient(Z))
base=floor(x,z)
assert np.isfinite(base).all()
old_h=base.max()
old_i=np.unravel_index(base.argmax(),base.shape)
tr=contract['trails']
valley=interp(tr["ValleyRoad"],2,z,0)
north=interp(tr["SchoolRoad"],0,x,2)
south=interp(tr["CountryRoad"],0,x,2)
south_front=np.minimum(interp(ep["rise"][-48:],0,x,2)-3.89,south-5.05)
west=-valley-5.35
east=61.77+.84*ramp(-8.,-20.,z)
rim=np.minimum.reduce([x-X[0],X[-1]-x,z-Z[0],Z[-1]-z])
inside=np.minimum.reduce([west-u,u-east,south_front-z,z-north-5.45,rim])
def sline(a,b,val,corner=.155):
    """Linear fall between rounded C1 slope changes; no stepped clipping."""
    t=np.clip((val-a)/(b-a),0.,1.)
    return (t*t-np.maximum(0.,t-corner)**2-np.maximum(0.,t+corner-1.)**2)/(2.*corner*(1.-corner))
def curve(t,at,values):
    at=np.array(at);q=np.array(values)
    d=np.diff(q)/np.diff(at)
    m=np.r_[d[0],np.where(d[1:]*d[:-1]>0,2*d[1:]*d[:-1]/np.where(abs(d[1:]+d[:-1])>.000001,d[1:]+d[:-1],1.),0.),d[-1]]
    i=np.clip(np.searchsorted(at,t,'right')-1,0,len(q)-2)
    w=at[i+1]-at[i]
    f=np.clip((t-at[i])/w,0,1)
    return q[i]*(1-f)**2*(1+2*f)+q[i+1]*f*f*(3-2*f)+w*f*(1-f)*(m[i]*(1-f)-m[i+1]*f)
def rounded_min(a,b,h):
    return np.minimum(a,b)-np.maximum(0.,h-abs(a-b))**2/(4.*h)
def soften(layer):
    a=np.copy(layer)
    a[1:-1,1:-1]=(4*layer[1:-1,1:-1]+layer[:-2,1:-1]+layer[2:,1:-1]+layer[1:-1,:-2]+layer[1:-1,2:])*.125
    return a
def distance_box(x0,x1,z0,z1):
    return np.hypot(np.maximum(0.,np.maximum(x0-x,x-x1)),np.maximum(0.,np.maximum(z0-z,z-z1)))
# In the real opening, -Z goes to the screen right. A long oblique crest
# here adds breadth instead of lifting the tip. These are ABSOLUTE elevations,
# not additions to the A vertex heights and not inferred canonical heights.
zc=[-59,-51,-47,-44,-41,-38,-35,-32,-29,-26,-23,-20,-16,-13,-10,-7,-4,-2,0,2,4,6,9]
locus=curve(z,zc,[74,72,72,72.5,74.2,79.0,84.7,91,95.4,96.5,96.8,96.9,97.1,97.1,96.8,96.7,96.25,96.6,96.9,97.5,98.0,98.7,99.])
absolute=curve(z,zc,[0.,9.,29.,42.,51.2,57.8,63.0,67.8,71.1,73.6,74.4,75.3,76.15,75.86,74.6,72.9,69.2,65.1,59.8,50.1,37.6,20.,0.])
crest=locus+.43*np.sin(.41*z+.45)+.24*np.sin(.71*z)
mic=.49*np.sin(.45*u+.11*z)+.29*np.cos(.48*z-.17*u)+.29*np.sin(.82*z-.29*u)+.12*np.sin(1.15*z+.58*u)
stone=1.18*np.sin(u*.22-z*.18+1.)+.58*np.sin(.50*u+.27*z)+.41*np.cos(.21*u-.71*z)
relief_tint=1.+.018*mic+.008*stone
west_ratio=np.clip((west-u)/np.maximum(2.8,west-crest),0.,1.)
east_ratio=np.clip((u-east)/np.maximum(4.,crest-east),0.,1.)
shoulder=np.where(u>crest,sline(0.,1.,west_ratio,.115),sline(0.,1.,east_ratio,.26)**.91)
ridge=np.maximum(0.,absolute+mic*.79+stone*.64-base)*shoulder
# Make the crest walk down the hill diagonally. Keep the low outer return
# continuous with the ring. A single screen-facing cone cannot do this.
raw=base+np.maximum(0.,ridge)*sline(0.,4.4,inside)
# Preserve the proposed footprint but carve the two shoulder turns at
# different depths so the eastern bank isn't a row of vertical ribs.
def bench(h,x0,x1,z0,z1,y,run):
    scale=.62 if y>40 else 1.
    dx=np.maximum(0.,np.maximum(x0-x,x-x1))
    dz=np.maximum(0.,np.maximum(z0-z,z-z1))
    d=np.hypot(dx,dz/np.where(z<z0,scale,1.))
    t=(1.-sline(.04,run,d,.14))*ramp(0.,1.7,inside)
    return h+(y-h)*t
terrain=bench(raw,*PAD,HOUSE[2],8.05)
reserves=[[-82.27,-75.15,-3.02,2.22,34.25],[-91.77,-85.09,-3.50,1.74,34.25]]
for lot in reserves:terrain=bench(terrain,*lot,2.25)
# Western shoulder. Reserve the sunflower plot (which is real geometry but
# absent from the small house list), the valley, school footpath and fields.
# The sheltered saddle is a geographic envelope only; no moved buildings.
back_keys=[-218,-209,-203,-198,-195,-191,-183,-172,-163,-156,-151,-149,-145,-140,-133,-126,-119]
def wx(values):return curve(x,back_keys,values)
shelf_n=wx([-9.,-10.,-11.,-12.,-13.,-16.,-17.,-17.,-18.,-20.,-20.5,-19.,-19.5,-20.,-21.,-22.,-24.])
shelf_s=wx([-8.,-8.,-9.,-10.,-10.,-7.5,-5.5,-4.5,-5.5,-8.,-12.,-15.,-16.,-17.,-18.,-20.,-21.])
shelf_y=wx([4.,14.,25.,39.,45.,48.9,49.8,50.4,49.7,49.16,46.45,42.,36.,29.,19.,8.,0.])
shelf_c=(shelf_n+shelf_s)*.5
shelf_gy=shelf_y-.036*(z-shelf_c)
sun_guard=distance_box(-143.,-121.,-10.,7.)
rear_area=np.minimum.reduce([valley-x-5.45,z-north-5.65-3.*ramp(-195.,-218.,x),south-z-5.25,sun_guard-0.50,-x-145.0+19.*sline(-10.,-28.,z),rim,z+40.,17.7-z])
rear_only=(rear_area>0.)
# Ridgelet backs the gentle saddle and fades before the school path; all
# dimensions and slope caps are measured from the actual unmodified valley.
back_fold=np.exp(-((x+165.)/28.)**2)
highline=shelf_n-5.6
brow=8.75*back_fold*ramp(0.,1.,(shelf_n-z)/5.6)
texture=(.85*mic+1.61*stone)*ramp(0.,4.,np.maximum(shelf_n-z,z-shelf_s))
fall_s=sline(0.,1.,(np.minimum(17.7,south-5.25)-z)/np.maximum(5.,np.minimum(17.7,south-5.25)-shelf_s),.21)
fall_n=sline(0.,1.,(z-north-5.65)/np.maximum(5.,highline-north-5.65),.15)
back_add=np.maximum(0.,shelf_gy+brow+texture-base)*fall_s*fall_n
back_add=rounded_min(back_add,np.maximum(0.,2.83*rear_area),3.7)
back_add=soften(soften(np.maximum(0.,back_add))) * sline(0.,2.45,rear_area)
terrain=np.where(rear_only,np.maximum(terrain,base+back_add),terrain)
# Settle the core of the west shoulder using its own sloping grade, keeping
# the natural end-tapers well clear of the constrained sunflower plot.
fade_west=distance_box(-189.45,-157.20,-15.85,-8.25)
terrain+=(1.-sline(.48,3.85,fade_west))*(shelf_gy-terrain)
# Smooth the exposed faces while retaining the seated lips of the three
# platforms. A visible & walkable extension, not a billboard over the valley.
reserved=np.minimum.reduce([distance_box(*PAD),fade_west]+[distance_box(*r[:4]) for r in reserves])
potential=terrain>base+.003
graded=terrain.copy()
for i in range(8):graded=soften(graded)
terrain+=ramp(.06,.84,reserved)*(graded-terrain)
terrain=np.where((np.maximum(inside,rear_area)>.25)&potential,terrain,base)
def nearest(path,X,Z):
    shortest=np.full_like(X,1e8)
    height=np.zeros_like(X)
    for (x1,z1,y1),(x2,z2,y2) in zip(path,path[1:]):
        dx=x2-x1;dz=z2-z1
        t=np.clip(((X-x1)*dx+(Z-z1)*dz)/(dx*dx+dz*dz),0.,1.)
        ds=(X-x1-t*dx)**2+(Z-z1-t*dz)**2
        height=np.where(ds<shortest,y1+(y2-y1)*t,height)
        shortest=np.minimum(ds,shortest)
    return np.sqrt(shortest),height
# Smoothly grade the contour path, but never reseed or move existing roads.
mask=(x>-76.)&(z>-17.)&(z<6.)
d,y=nearest(turn,x[mask],z[mask])
heel=np.hypot(np.maximum(0.,x[mask]-PAD[1]), np.maximum(0.,z[mask]-PAD[3]))
weight=(1.-ramp(1.13,3.67,d))*ramp(0.,1.75,inside[mask])*ramp(.1,.78,heel)
terrain[mask]+=weight*(y-.11-terrain[mask])
# Across a hairpin the closest station can jump between two elevations
# several metres apart. Relax the intervening bank across both axes while
# the grounded lane core and the candidate gate remain Dirichlet boundaries.
relax=np.zeros_like(terrain)
relax[mask]=ramp(.95,1.42,d)
relax*=ramp(.12,.72,reserved)*ramp(.25,1.08,inside)*ramp(-71.35,-69.4,x)*ramp(-61.3,-62.1,x)*ramp(-9.25,-7.65,z)*ramp(1.4,.15,z)
a=(X>-72.) & (X<-60.72)
b=(Z>-10.) & (Z<2.)
ix=np.ix_(a,b)
pocket=terrain[ix]
for iteration in range(46):
    pocket+=relax[ix]*(soften(pocket)-pocket)
terrain[ix]=pocket
# The fourth and fifth-house-row slot and old descent retain their old levels.
terrain=np.maximum(base-.14,terrain-.14*(1-ramp(.05,.58,terrain-base)))
bed=np.maximum(base,terrain)
active=(terrain-base)>0.0
assert not np.any(active & (np.maximum(inside,rear_area)<.01))
assert np.max(terrain) < 79.78
imax=np.unravel_index(terrain.argmax(),terrain.shape)
def surface(Xq,Zq):
    return np.fmax(floor(Xq,Zq),sample_field(terrain,X,Z,Xq,Zq))

m=MeshBuilder(39311,col_name='StudyHull-colonly')
def facet(part,tint,p,q,r,hit=False):
    p,q,r=tuple(p),tuple(q),tuple(r)
    m.face(part,tint,[p,q,r])
    if hit:m.face(m.col_name,'888888',[p,q,r])
def quad(g,c,a,b,d,e,hit=False):
    facet(g,c,a,b,d,hit);facet(g,c,a,d,e,hit)
def box(g,c,xyz,size,hit=False,ao=.80):
    m.box(g,c,xyz,size,bot_ao=ao,hit=hit)
def crest_mesh():
    # Same checkerboard diagonal convention as the earth sampler. Keep the
    # collar one ring below the old skin, with no collision above protected lots.
    ix=np.arange(terrain.size,dtype=np.int32).reshape(terrain.shape)
    a,b,c,d=ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]
    even=(np.indices(a.shape).sum(axis=0)&1)==0
    tri=np.stack([a,b,np.where(even,c,d),np.where(even,a,b),c,d],axis=-1).reshape(-1,3)
    use=active.ravel()[tri].any(axis=1)
    tri=tri[use]
    vertices,nid=np.unique(tri.ravel(),return_inverse=True)
    normX,normZ=np.gradient(terrain,X,Z)
    norm=np.stack([-normX,np.ones_like(x),-normZ],axis=-1)
    norm/=np.linalg.norm(norm,axis=-1)[...,None]
    # Slightly desaturated terrain maquette, with a dark, fractured side wall
    # and a pale top. No copied textures; the material carries fine height ticks.
    face=color("7b8b78","b5c4a4",ramp(14.,70.,terrain))
    rock=color("777f76","9b9e8c",ramp(15.,57.,terrain))
    soft=ramp(.21,.66,norm[:,:,1])[...,None]
    tint=(rock*(1-soft)+face*soft)*relief_tint[...,None]
    x0,x1,z0,z1=PAD
    f=(x>=x0)&(x<=x1)&(z>=z0)&(z<=z1)
    tint[f]=rgb('d0b984')
    for x0,x1,z0,z1,_ in reserves:
        f=(x>=x0)&(x<=x1)&(z>=z0)&(z<=z1)
        tint[f]=rgb('b5bfab')
    pos=np.stack([x,terrain,z],axis=-1)
    v,n,k=[q.reshape(-1,3)[vertices] for q in (pos,norm,tint)]
    m.groups["RidgeMantle-col"]=[v,n,k,nid.tolist()]
    print("Ridge mesh",len(v),"shared vertices",len(tri),"faces")
    return tri
tri=crest_mesh()
def pathcheck(path,half,key):
    t=np.diff(path[:,:2],axis=0)
    length=np.linalg.norm(t,axis=1)
    t=t/length[:,None]
    normal=np.column_stack([-t[:,1],t[:,0]])
    mitre=np.vstack([normal[0],(normal[:-1]+normal[1:])/(1+np.sum(normal[:-1]*normal[1:],axis=1))[:,None],normal[-1]])
    # Align to the uphill gradient of the original Y-varying crossing paths.
    x,z,y=path.T
    bad=False
    x,z,y=path.T
    station=np.r_[0,np.cumsum(length)]
    width=(.640+.116*ramp(2.9,6.5,station)) if key=='turn' else np.zeros(len(path))+half
    # Lateral samples are graded in their OWN arclength, so the shorter,
    # inner edge of a turn can't become a steep wall beside a valid centreline.
    def offsets(ratio):
        return path[:,:2]+mitre*(width*ratio)[:,None]
    def grades(ratio):
        XX,ZZ=offsets(ratio).T
        target=y.copy()
        if key=='turn':
            target+=ratio*.160*(1-ramp(2.9,6.2,station))
            target[-12:-1]=HOUSE[2]+.026
            target[-1]=HOUSE[2]-.012
        for pos,side in [(-45.63,3),(-54.08,4)]:
            old_deck=interp(ep["alleys"][side],2,ZZ,1)
            t=1-ramp(.82,1.58,abs(XX-pos))
            target+=(old_deck-.011-target)*t
        min_height=surface(XX,ZZ)+.055
        if key=='turn':
            min_height[-12:]=np.minimum(min_height[-12:],target[-12:])
        return np.maximum(target,min_height)
    U,V=grades(-1),grades(1)
    for r in np.linspace(-1,1,17):
        xc,zc=offsets(r).T
        w=.5*(r+1)
        diff=surface(xc,zc)+.046-(U*(1-w)+V*w)
        diff*=ramp(.855,1.23,np.minimum(abs(xc+45.63),abs(xc+54.08)))
        if key=='turn':diff[-12:]=0.
        U+=np.maximum(0.,diff)
        V+=np.maximum(0.,diff)
    for n in range(3):
        for side,vec in ((-1,U),(1,V)):
            edge=offsets(side)
            t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(edge,axis=0),axis=1))]
            vec[:]=np.max(vec[:,None]-.750*np.abs(t[:,None]-t),axis=0)
        U[:]=np.maximum(U,V-.68*width)
        V[:]=np.maximum(V,U-.68*width)
    def edge(r):
        X,Z=offsets(r).T
        w=.5*(r+1)
        height=U*(1.-w)+V*w
        return np.column_stack([X,height,Z])
    rails=[edge(k) for k in [-1.,-.858,.858,1.]]
    path[:,2]=.5*(U+V)
    # End of the left branch and start of the right branch lie inside the
    # old crossing. Stop short of touching each other across its centre.
    s=1 if key=='turn' else 1
    e=len(path)-2 if key=='slit' else len(path)-1
    limit=0.
    for j in range(s,e):
        for k,(a,b) in enumerate(zip(rails,rails[1:])):
            p,q,r,u=a[j],b[j],b[j+1],a[j+1]
            for p0,p1,p2 in [(p,q,r),(p,r,u)]:
                norm=np.cross(p1-p0,p2-p0)
                norm=norm/np.linalg.norm(norm)
                if norm[1]<.619:
                    print('GRADE',key,j,k,'floor normal',norm.round(3),p0.round(2),p1.round(2),p2.round(2))
                    bad=True
                limit=max(limit, math.degrees(math.acos(norm[1])))
            quad('IntentLane','c9b694' if k==1 else 'ad7d4f',p,q,r,u,True)
        for k in [0,3]:
            ar=rails[k]
            p,q=ar[j],ar[j+1]
            if k==3:p,q=q,p
            tail=[]
            for v in [p,q]:
                g=float(surface(v[0],v[2]))
                tail.append((v[0],min(v[1]-.14,g-.45),v[2]))
            # Seat both flanks below the graded soil. The underlying shoulder
            # is still continuous where a visitor steps off the 1.5m path.
            quad('IntentCheek','907f68',p,q,tail[1],tail[0],True)
    print(key, 'run', round(station[-1],2),'m, peak centreline',round(np.max(abs(np.diff(y))/length),3),'steepest face',round(limit,2),'degrees')
    return np.stack(rails),bad
slit_edges,bad1=pathcheck(slit,.636,"slit")
turn_edges,bad2=pathcheck(turn,.756,"turn")
def proxy():
    origin_x,origin_z,y0=HOUSE
    def brick(c,x,y,z,w,h,d,hit=True):
        box('IntentClay',c,(origin_x+x,y0+y,origin_z+z),(w,h,d),hit)
    def volume(cx,cz,w,d,h,rise,along_x=False):
        brick('d6bc93',cx,h*.5-.035,cz,w,h+.07,d)
        # Six planes imply a footprint and ridge only. No interior, copied
        # building, decorative details, animation frames, signs or audio.
        a=.5*(d if along_x else w)
        e=.5*(w if along_x else d)
        def at(u,t,v):return (origin_x+cx+(v if along_x else u),y0+t,origin_z+cz+(-u if along_x else v))
        for side in [-1,1]:
            z1=side*e
            facet('IntentClay','e4be82',at(-side*a,h,z1),at(side*a,h,z1),at(0,h+rise,z1))
            u=side*(a+.32)
            p,q,r,s=[at(l,ht,t) for l,ht,t in [(0,h+rise+.12,-side*(e+.4)),(0,h+rise+.12,side*(e+.4)),(u,h-.09,side*(e+.4)),(u,h-.09,-side*(e+.4))]]
            quad('IntentClay','b66532',p,q,r,s,True)
        if along_x:brick('ac582f',cx,h+rise+.14,cz,w+.91,.13,.21,False)
        else:brick('ac582f',cx,h+rise+.14,cz,.21,.13,d+.91,False)
    volume(-2.40,1.40,5.6,9.8,3.6,2.25)
    volume(-4.20,-6.95,5.,4.4,4.05,1.65,True)
    # An open frame indicates the proposed arrival, with the actual +X facing.
    for edge in (1.32,3.72):brick('b26532',5.15,1.17,edge,.24,2.42,.24)
    brick('b26532',5.15,2.51,2.52,.38,.29,3.26)
    brick('b26532',5.15,2.75,2.52,1.16,.22,3.75)
    brick('cfb589',5.15,.43,-2.28,.2,1.0,6.88)
    brick('cfb589',5.15,.43,5.35,.2,1.0,2.97)
    # A low rim reads as a clay survey model. No change to the actual house.
    for x,z,w,d in [(0.55,7.13,12.9,.11),(-1.15,-9.93,12.9,.11),(-7.81,-1.3,.11,17.16)]:
        brick('d59650',x,.095,z,w,.24,d,False)
    # Amber stakes register the two tested spare building envelopes.
    for x0,x1,z0,z1,h in reserves:
        for Xp in [x0+.23,x1-.23]:
            for Zp in [z0+.23,z1-.23]:
                box('IntentClay','cc9551',(Xp,h+.23,Zp),(.11,.65,.11))
    # Quiet waymarks show where the proposal splits from the existing route.
    for x0,z0,h in [(-45.03,.10,27.78),(-45.03,-6.0,30.80),(-53.50,-6.,29.88)]:
        box('IntentClay','ae642e',(x0,h+.38,z0),(.078,.85,.078))
        box('IntentClay','efae57',(x0,h+.83,z0),(.149,.22,.148))
proxy()
def as_xyz(q):
    a=np.array(q)
    return a[..., [0,2,1]].round(4).tolist()
def pts(q): return [round(float(i),4) for i in q]
def estimate(y): return round(float(y),3)
def record():
    profile=ep['scenic'][:56]
    assert np.linalg.norm(np.array(profile[-1])-[-45.59,25.60,3.05])<.05,profile[-1]
    # Include the original houses in the denominator only when the original
    # ground is the common denominator. Don't count an overlaid second hill.
    extents = {'old_site':[-329.,4.2,44.],'old_gate':[-323.85,4.2,46.52],
        'site':as_xyz(HOUSE),'gate':as_xyz(GATE),'house_aabb':[pts(lo),pts(hi)],'plate_xz':PAD,
        'peak_old':[float(x[old_i]),estimate(old_h),float(z[old_i])],
        'peak_new':[float(x[imax]),estimate(terrain[imax]),float(z[imax])],
        'empty_reserves':reserves,
        'climb':profile,'higher':[ep['alleys'][3][2],ep['alleys'][3][3],ep['alleys'][3][4],as_xyz(slit[0])],
        'slit':as_xyz(slit),'turn':as_xyz(turn),
        'sample_m':[.25,.50], 'study':'B', 'rear_shelf':[-189.,-158.,-15.5,-8.6],
        'locked_sunflower':[-143.,-121.,-10.,7.], 'locked_paddies':[-95.,-59.,29.,51.],
        'back_y_range':[estimate(terrain[(x>=-189.)&(x<=-158.)&(z>=-15.5)&(z<=-8.6)].min()), estimate(terrain[(x>=-189.)&(x<=-158.)&(z>=-15.5)&(z<=-8.6)].max())],
        'earth_raised_m2':estimate(np.sum(active*area)),
        'earth_added_m3':estimate(np.sum((bed-base)*area)),
        'new_bench_area_m2':estimate((PAD[1]-PAD[0])*(PAD[3]-PAD[2])),
        'old_high_ground':{str(i):estimate(np.sum(area*(base>=i))) for i in (15,25,35,45)},
        'new_high_ground':{str(i):estimate(np.sum(area*(bed>=i))) for i in (15,25,35,45)}}
    print('MAX old / new',extents['peak_old'],extents['peak_new'],'raised m²',extents['earth_raised_m2'])
    print('Area above elevations in local test window',extents['old_high_ground'],extents['new_high_ground'])
    (A/'harbor_ridge_study.json').write_text(json.dumps(extents,ensure_ascii=False,indent=1)+'\n')
    np.savez(C/'grade.npz',xs=X,zs=Z,base=base,earth=terrain,bed=bed,area=area,wing=rear_only,slit_edges=slit_edges,turn_edges=turn_edges)
if __name__=='__main__':
    record()
    assert abs(turn[0,2]-30.43)<.1,('crossing lip',turn[0])
    assert active.any() and not (bad1 or bad2),'Fix steep lane faces before exporting'
    m.export(A/'HarborRidgeStudy.glb')

