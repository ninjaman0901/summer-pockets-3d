"""Deterministic regrade of the exposed outside face of the lower pool homes.

python -B bank.py --source /absolute/.../assets/village/ground.glb --output /tmp/stage
Reads ground and CampusEntryGround alongside it.  Emits only CampusEntryGround.glb
in the given external directory.  The unchanged inner ring edge is the lower
constraint, the previously seated house foundations, lane and existing tree
roots the upper constraints. Everything is in metre units, Godot XYZ.
"""
import argparse, sys, json, struct, copy
from pathlib import Path
import numpy as np
from numpy import sin,cos,exp,pi
K='GateRoad-col'
ORIGIN=np.array([-297.,26.4,-146.]);TURN=np.array([-1.,1.,-1.])
def local(p): return p*TURN+ORIGIN
def inv(p): return (p-ORIGIN)*TURN
def sm(a,b,x):
    f=np.clip((x-a)/(b-a),0,1);return f*f*(3.-2*f)
def mix(a,b,f):return a+f*(b-a)
def guide(x,t,y,s=.34):
    # Symmetric compact filter; no ripple or overshoot at a footprint corner.
    return sum(w*np.interp(x+s*u,t,y) for w,u in zip((1,4,6,4,1),(-1.,-.5,0.,.5,1.)))/16.
def controls(x,edge):
    # The upper line deliberately runs back beneath the two shoulders where
    # there are no buildings.  It bends forward to keep the two outer trees,
    # corners of Lo10, Lo13 and each intervening house footing supported.
    knots=[
     (-287.,-205.16,12.0),(-284.1,-204.56,14.39),(-282.36,-204.58,16.06),
     (-280.43,-205.71,17.94),(-278.4,-205.42,18.26),(-277.15,-204.96,18.16),
     (-275.70,-203.96,18.18),(-274.17,-204.02,18.14),(-271.61,-204.22,18.05),
     (-269.32,-204.48,17.76),(-268.20,-204.20,17.33),(-267.3,-204.16,17.11),
     (-265.2,-204.54,17.06),(-263.29,-204.69,17.05),(-261.13,-205.00,16.98),
     (-260.66,-205.00,16.94),(-259.6,-204.75,16.64),(-257.71,-204.56,16.52),
     (-255.79,-204.45,16.42),(-254.18,-204.29,16.35),(-252.61,-204.19,16.27),
     (-252.27,-204.14,16.00),(-251.88,-203.68,15.91),(-250.91,-202.76,15.44),
     (-250.21,-202.03,15.29),(-248.77,-200.74,15.16),(-247.07,-199.79,15.26),
     (-246.24,-198.98,15.53),(-245.40,-198.17,15.74),(-244.44,-197.18,16.34),
     (-243.02,-196.17,16.29),(-241.23,-194.78,16.48),(-239.20,-193.89,16.57),
     (-237.28,-193.81,16.92),(-235.20,-194.31,16.90),(-234.67,-194.22,16.64),
     (-233.78,-192.36,15.99),(-232.43,-190.78,14.52),(-230.19,-186.78,9.47)]
    xx,zz,yy=np.asarray(knots).T
    crest=guide(x,xx,zz)
    top=guide(x,xx,yy,.59)
    rz=np.interp(x,edge[:,0],edge[:,2])
    base=np.interp(x,edge[:,0],edge[:,1])-.117
    wide=sm(1.84,5.86,crest-rz)
    # Small runnels land at irregular widths. The paving itself is untouched.
    toe=rz+.078+(.16+.130*sin(.66*x+.91)+.065*cos(1.22*x)+.058*sin(.17*x))*wide
    return toe,crest,base,top,wide
def rough(x,y):
    i=np.floor(x);j=np.floor(y);u=sm(0,1,x-i);v=sm(0,1,y-j)
    def node(i,j):
        n=(i*42871+j*10757).astype(np.int64)
        n=(n^(n>>13))*2654435761
        n=n^(n>>16)
        return (n%12347)/6173.-1.
    return mix(mix(node(i,j),node(i+1,j),u),mix(node(i,j+1),node(i+1,j+1),u),v)
def shelf(x,z,edge):
    toe,crest,base,top,wide=controls(x,edge);w=crest-toe
    # Model shelves in (along bank, elevation), not as a stair pattern in
    # plan view. Widths, positions, exposures and dip change independently.
    # Broken lips disappear down the slope or run out on opposing spurs.
    s=x+253.
    n=rough(x*.78,2.71)
    n1=rough(x*1.43,.21)
    c1=.228+.082*sin(.204*s+.37)+.033*cos(.49*s)+.039*n
    c2=.491+.102*sin(-.322*s+.5)+.041*cos(.73*s+.1)+.043*n1
    c3=.780+.113*sin(.298*s+1.48)+.048*sin(.717*s-.81)-.030*n
    a1=.047+.225*sm(-.63,.56,cos(.474*s-.65)+.33*sin(1.2*s)-.28*n1)
    a2=.052+.262*sm(-.28,.70,sin(.404*s-.94)+.33*cos(.86*s)+.42*n)
    a3=.043+.193*sm(-.34,.83,cos(.506*s+2.1)+.34*cos(.893*s)-.26*n)
    span=np.minimum(1.,(.125+.421*sm(1.4,5.6,w))/(a1+a2+a3))
    a1*=span;a2*=span;a3*=span
    k1=.035+.021*(.5+.5*sin(.717*s+.405))+.011*wide
    k2=.021+.037*(.5+.5*sin(-.539*s+.28))+.010*wide
    k3=.03+.028*(.5+.5*sin(.314*s+.28))+.005*wide
    # Vary the remaining continuous face between positive/negative buttresses.
    amp=.066+.086*wide
    lean=amp*(.77*sin(.86*s-.1)+.48*sin(.294*s+2.03)+.25*n)
    lean=np.clip(lean,-.16,.16)
    toeweight=.028+.042*wide
    rest=1.-a1-a2-a3-toeweight
    def advance(t):
        def ledge(center,half):
            return sm(center-half,center+half,t)
        v=rest*t+a1*ledge(c1,k1)+a2*ledge(c2,k2)+a3*ledge(c3,k3)
        v+=toeweight*sm(.0,.097,t)+lean*rest*1.75*t*(1.-t)
        return v
    q=(z-toe)/w
    lo=np.zeros_like(x);hi=np.ones_like(x)
    for _ in range(19):
        t=(lo+hi)*.5
        lower=advance(t)<q
        lo=np.where(lower,t,lo);hi=np.where(lower,hi,t)
    t=np.clip((lo+hi)*.5,0.,1.)
    # Two compact relief scales; large ribs break into short runs of shale.
    y=mix(base,top,t)
    corr=.157*rough(.93*x+.22*y,.60*y-.23*x)+.052*rough(1.65*x,1.29*y+.51*x)
    y+=corr*sm(.0,.135,t)*sm(1.,.86,t)
    return np.where(q<=0.,base-.044,y)
def border(t):
    edges=np.sort(np.c_[t.ravel(),np.roll(t,-1,axis=1).ravel()],axis=1)
    ee,n=np.unique(edges,axis=0,return_counts=True)
    assert n.max()<=2
    return ee[n==1]
def split(arr,t,edge):
    """Refine by shared edge, never by splitting each triangle independently."""
    for j0 in range(3):
        p=local(arr['POSITION']);x,y,z=p.T
        toe,crest,_,_,wide=controls(x,edge)
        possible=(x>-286.)&(x<-230.)&(z>toe-.66)&(z<crest+.30)
        use=possible[t].any(1)
        ix=t[use]
        pairs=np.stack((ix,np.roll(ix,-1,1)),axis=-1).reshape(-1,2)
        # Finer vertical spacing at Lo13; the whole mesh is not resampled.
        i,j=pairs.T; xx=(x[i]+x[j])*.5
        dx=abs(x[j]-x[i]);dz=abs(z[j]-z[i])
        cut=(dz>.165)|((dz>.071)&(xx>-263.77)&(xx<-246.04))|(dx>.194)
        if not cut.any():break
        side=np.stack((t,np.roll(t,-1,axis=1)),axis=2)
        code=1000000*side.min(2).astype('int64')+side.max(2)
        plan=np.unique(code[use].ravel()[cut])
        # Never split a border: keep the entire seam unmodified.
        rim=border(t);rimcode=rim[:,0].astype('int64')*1000000+rim[:,1]
        plan=np.setdiff1d(plan,rimcode)
        if not len(plan):break
        i=plan//1000000;j=plan%1000000
        added=np.searchsorted(plan,code)+len(p)
        yes=np.isin(code,plan);count=yes.sum(1)
        blocks=[t[count==0]]
        u=t[count==3];v=added[count==3]
        for k in range(3):blocks.append(np.c_[u[:,k],v[:,k],v[:,k-1]])
        blocks.append(v)
        for k in range(3):
            take=(count==1)&yes[:,k]
            a,b,c=np.roll(t[take],-k,1).T
            m=added[take,k]
            blocks.extend((np.c_[a,m,c],np.c_[m,b,c]))
            take=(count==2)&(~yes[:,k])
            a,b,c=np.roll(t[take],-k,1).T
            m,n=added[take,(k+1)%3],added[take,(k+2)%3]
            blocks.extend((np.c_[a,b,m],np.c_[a,m,n],np.c_[n,m,c]))
        for key,a in arr.items():
            arr[key]=np.vstack([a,.5*(a[i]+a[j])])
        t=np.vstack(blocks).astype('u4')
    return t
def relax(p,t,weight):
    """Project steep outliers in the active strip onto local pitch bounds.
    Gradients are physical world dY/dX,dY/dZ; locked pads and paths stay put."""
    tri=t[(weight[t]>0).any(axis=1)]
    x,y,z=p.T
    X=x[tri];Z=z[tri]
    x0=X.mean(1)
    det=(X[:,1]-X[:,0])*(Z[:,2]-Z[:,0])-(X[:,2]-X[:,0])*(Z[:,1]-Z[:,0])
    assert (det<0.).all()
    cx=(np.roll(Z,-1,1)-np.roll(Z,1,1))/det[:,None]
    cz=(np.roll(X,1,1)-np.roll(X,-1,1))/det[:,None]
    cap=3.12+5.92*np.exp(-((x0+252.72)/3.86)**2)+1.27*np.exp(-((x0+260.4)/5.3)**2)+.58*np.exp(-((x0+234.6)/3.19)**2)+.28*np.exp(-((x0+280.5)/4.2)**2)
    learn=np.where(weight>1.e-6,weight**.115,0.)
    saved=(tri,cx,cz,cap)
    for i in range(254):
        if i in (24,52,90,122,147,165,188,210,234):
            tri,cx,cz,cap=saved
        if i==210:
            cap=np.maximum(cap,7.25)
        elif i==234:
            cap=np.maximum(cap,8.85)
        Y=y[tri]
        gx=(Y*cx).sum(axis=1);gz=(Y*cz).sum(axis=1)
        slope=np.hypot(gx,gz)
        mask=slope>cap+.005
        if not np.any(mask):
            if len(tri)==len(saved[0]):break
            tri,cx,cz,cap=saved
            continue
        ids=tri[mask]
        D=(cx[mask]*gx[mask,None]+cz[mask]*gz[mask,None])/slope[mask,None]
        a=learn[ids]
        zeta=np.maximum((D*D*a).sum(axis=1),1e-3)
        change=D*((cap[mask]-slope[mask])/zeta)[:,None]*a
        diff=np.bincount(ids.ravel(),change.ravel(),minlength=len(y))
        count=np.bincount(ids.ravel(),(a>0).ravel().astype(float),minlength=len(y))
        y+=np.clip(1.04*diff/np.maximum(count,1),-.14,.14)
        if i in (6,28,58,93,126,151,170,192,215):
            # Keep a margin around the converging constraints.
            keep=slope>.78*cap
            tri,cx,cz,cap=[q[keep] for q in [tri,cx,cz,cap]]
def relief(arr,p,tri,a,base,top):
    """Bank-only data, ignored by the original campus shader.  Depth in
    elevation is smoothed at two sizes; compare against the actual mesh,
    not a repeating texture.  Blue > .10 labels this bank and no other."""
    use=(a>.001)&(p[:,1]>4.10)&(p[:,1]<18.31)
    x,y,z=p[use].T
    # De-trend the oblique ring bearing before looking for convex spurs.
    d=-z-.345*x
    size=(640,178)
    ix=np.rint((x+287.)*10.).astype(int)
    iy=np.rint((y-3.)*10.).astype(int)
    ids=np.ravel_multi_index((ix,iy),size)
    va,vb,vc=p[tri].transpose(1,0,2)
    area=np.abs(np.cross(vb-va,vc-va)[:,2])
    wt=np.bincount(tri.ravel(),np.repeat(area,3),minlength=len(p))[use]
    wt=np.clip(wt,.0002,.28)
    def scatter(val):return np.bincount(ids,wt*val,minlength=np.prod(size)).reshape(size)
    # Gaussian window regression. A fit to a plane rather than a weighted
    # average avoids over-darkening the edge of the open terrain patch.
    def response(rad):
        def blur(q):
            for axis in (0,1):
                for _ in range(3):
                    ext=[(0,0),(0,0)]
                    ext[axis]=(rad+1,rad)
                    c=np.cumsum(np.pad(q,ext),axis=axis)
                    c=np.moveaxis(c,axis,0)
                    n=2*rad+1
                    q=np.moveaxis((c[n:]-c[:-n])/n,0,axis)
            return q[ix,iy]
        xx=x+254.; yy=y-11.
        def ave(val):return blur(scatter(val))/den
        den=np.maximum(1e-10,blur(scatter(1.)))
        xa,ya,da=[ave(v) for v in (xx,yy,d)]
        a0=ave(xx*xx)-xa*xa+.0001
        a1=ave(xx*yy)-xa*ya
        a2=ave(yy*yy)-ya*ya+.0001
        bx=ave(xx*d)-xa*da;by=ave(yy*d)-ya*da
        det=np.maximum(1e-10,a0*a2-a1*a1)
        sx=(a2*bx-a1*by)/det;sy=(a0*by-a1*bx)/det
        return d-da-sx*(xx-xa)-sy*(yy-ya)
    fine=response(6);broad=response(18)
    v0=np.clip(.50+fine*2.84,.015,.985)
    v1=np.clip(.50+broad*.86,.015,.985)
    strength=sm(.0,.64,a[use])*sm(.12,.91,y-base[use])*sm(.00,.62,top[use]-y)
    m=arr['COLOR_0'][use]
    cells=np.stack((v0,v1,.083+.90*strength),axis=1)
    m[:,0:2]=mix(m[:,0:2],cells[:,0:2],sm(.0,.018,strength[:,None]))
    m[:,2]=np.where(strength>.0,cells[:,2],m[:,2])
    arr['COLOR_0'][use]=m
    print('bank vertex inflection values',np.percentile(m,[1,25,50,75,99],axis=0).round(3))
def grade(m,g):
    street=g.read('IslandRingRoad').reshape(-1,33,3)[:,0].astype(float)
    edge=street[(street[:,0]>-300)&(street[:,0]<-218)&(street[:,2]<-176)]
    assert np.min(np.diff(edge[:,0]))>0
    arr={key:m.read(K,key).copy() for key in m.meshes[K]['attributes']}
    t=m.read(K,'indices').copy()
    old=len(arr['POSITION']);oldedges=border(t)
    t=split(arr,t,edge)
    assert np.array_equal(border(t),oldedges)
    p=local(arr['POSITION']);x,y,z=p.T
    orig=p.copy()
    toe,crest,base,top,wide=controls(x,edge)
    rim=np.unique(oldedges)
    # The western tongue stopped more than a metre short of available land.
    # Push the buried, grass-only seam out perpendicular to the road; do
    # not touch the road or extend the whole coarse island grid.
    w=sm(-285.75,-281.0,x)*sm(-269.25,-273.19,x)*sm(-206.26,-210.8,z)
    z-=.93*w
    # Pin all paving and paths and taper the natural relief into its flanks.
    a=sm(-285.78,-281.60,x)*sm(-230.1,-233.54,x)*sm(-.35,-1.25,arr['TEXCOORD_0'][:,0])
    a*=sm(crest-.042,crest-.26-.18*wide,z)*sm(toe-.075,toe+.038,z)
    # Back-cut the scalloped, vacant lip between the last house and
    # second row. Preserve two precisely seated tree root islands.
    cut=sm(-252.38,-251.96,x)*sm(-243.29,-245.04,x)
    cut*=sm(crest+.80,crest+.22,z)*sm(crest-.67,crest-.28,z)
    for tx,tz in [(-250.662,-201.017),(-247.089,-199.403)]:
        cut*=sm(.37,.79,np.hypot(x-tx,z-tz))
    a=np.maximum(a,cut)
    a[rim]=0.
    select=a>0
    target=shelf(x[select],z[select],edge)
    y[select]=mix(y[select],target,a[select])
    relax(p,t,a)
    # Share the crest smoothly between the last pin and eroded rock.
    # Keep the previously buried rim below IslandGround. No overlay geometry.
    y[rim]-=.061*w[rim]
    changed=np.any(p!=orig,axis=1)
    arr['POSITION'][changed]=inv(p[changed])
    af,bf,cf=arr['POSITION'][t].astype('d').transpose(1,0,2)
    nn=np.cross(bf-af,cf-af)
    assert nn[:,1].min()>0.,(nn[:,1].min(),p[t[np.argmin(nn[:,1])]])
    nv=np.zeros_like(p)
    for j in range(3):np.add.at(nv,t[:,j],nn)
    touched=np.unique(t[(changed[t]|(t>=old)).any(1)])
    # A physical area and dihedral weighted normal, to soften sub-cell
    # striping from the old checkerboard without softening the skyline.
    N=nv/np.maximum(1.e-10,np.linalg.norm(nv,axis=1)[:,None])
    face=t[(a[t]>0.).any(axis=1)]
    src=face.ravel();dst=np.roll(face,-1,1).ravel()
    d2=np.sum((p[src]-p[dst])**2,axis=1)
    for step in range(2):
        ww=np.exp(-d2/.13)*sm(.42,.96,np.sum(N[src]*N[dst],axis=1))
        buffer=np.stack([np.bincount(src,ww*h[dst],minlength=len(p)) for h in N.T],axis=1)
        smoothed=N*1.51+buffer
        N=smoothed/np.maximum(1.e-10,np.linalg.norm(smoothed,axis=1)[:,None])
    arr['NORMAL'][touched]=N[touched]
    print('vertices',old,'->',len(p),'changed',sum(changed),'range',np.round(orig[changed].min(0),3),np.round(orig[changed].max(0),3))
    print('delta y',np.round(np.percentile(y[changed]-orig[changed,1],[0,10,50,90,100]),3))
    relief(arr,p,t,a,base,top)
    arr['indices']=t
    return arr
def write(m,arr,dest):
    d=copy.deepcopy(m.doc);out=bytearray()
    assert len(d['meshes'])==1 and len(d['accessors'])==5
    for key,value in arr.items():
        idx=m.meshes[K]['indices'] if key=='indices' else m.meshes[K]['attributes'][key]
        a=d['accessors'][idx];b=d['bufferViews'][a['bufferView']]
        v=np.ascontiguousarray(value).reshape(-1,1 if key=='indices' else value.shape[1])
        assert np.isfinite(v).all() and a.get('byteOffset',0)==0
        a.update(count=len(v),min=v.min(0).tolist(),max=v.max(0).tolist())
        b.update(byteOffset=len(out),byteLength=v.nbytes);out.extend(v.tobytes())
    d['buffers'][0]['byteLength']=len(out)
    j=json.dumps(d,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    dest.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(out),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(out),b'BIN\0')+out)
    mm=type(m)(dest)
    for key,v in arr.items():assert np.array_equal(mm.read(K,key),v)
if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--source',required=True,type=Path)
    cmd.add_argument('--output',required=True,type=Path)
    arg=cmd.parse_args()
    s=arg.source.resolve(strict=True);o=arg.output.resolve()
    assert s.name=='ground.glb' and Path('/tmp') in o.parents and s.parent!=o
    sys.path.insert(0,str(s.parents[2]/'tools'))
    from ground_sampler import GLB
    m=GLB(s.with_name('CampusEntryGround.glb'))
    edited=grade(m,GLB(s))
    o.mkdir(parents=True,exist_ok=True)
    write(m,edited,o/m.file.name)
