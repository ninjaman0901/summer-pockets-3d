"""School residential footing earthwork. Work only from original F. No assets are written outside H_OUT.
Usage: from the source project, set SEAWALL_FIELD_MODULE to the compiled tools/seawall_surface.cc,
export W to the directory containing this file and paths.json, H_OUT to a fresh /tmp directory.
Use python3 -B grade.py. See notes for the single material-binding change needed at integration."""
from base import *
import copy,struct
sd=Path(__file__).resolve().parent
paths=read(sd/'paths.json')
rg=obj('ground').read('IslandRingRoad').reshape(-1,33,3)
ss=get(A,'school_alleys')
T=get(A,'terrain_contract')
def sm(l,r,q):
    a=np.clip((q-l)/(r-l),0,1);return a*a*(3-2*a)
def sat(a,b,t):return a+(b-a)*t
def ramp(t):return .69*np.clip(t,0,1)+.31*sm(0.,1.,t)
def blur(x,n=1):
    x=x.copy()
    for _ in range(n):
        x[1:-1]=.25*(x[:-2]+x[2:])+.5*x[1:-1]
        x[:,1:-1]=.25*(x[:,:-2]+x[:,2:])+.5*x[:,1:-1]
    return x
def combine(h,a,b):
    return np.maximum(h,np.minimum(a,b))
def norm(p,t):
    a,b,c=p[t].astype('d').transpose(1,0,2)
    face=np.cross(b-a,c-a)
    assert face[:,1].min()>0,face[:,1].min()
    n=np.zeros(p.shape)
    for j in range(3):np.add.at(n,t[:,j],face)
    return n/np.maximum(1e-12,np.linalg.norm(n,axis=1,keepdims=True))
def save(m,ed):
    d=copy.deepcopy(m.doc); out=bytearray()
    for name,attrs in ed.items():
        if name in m.meshes: continue
        ii=len(d['nodes']);mi=len(d['meshes'])
        d['nodes'].append({'name':name,'mesh':mi});d['scenes'][0]['nodes'].append(ii)
        sub={'attributes':{},'material':3};d['meshes'].append(dict(name=name,primitives=[sub]))
        for k,v in attrs.items():
            i=len(d['accessors']);j=len(d['bufferViews']);ind=k=='indices'
            d['accessors'].append(dict(bufferView=j,componentType=5125 if ind else 5126,count=0,type='SCALAR' if ind else 'VEC3',byteOffset=0))
            d['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=0,target=34963 if ind else 34962))
            if ind:sub['indices']=i
            else:sub['attributes'][k]=i
    edits={}
    for node in d['nodes']:
        name=node['name'];sub=d['meshes'][node['mesh']]['primitives'][0]
        if name not in ed: continue
        for k,v in ed[name].items():
            i=sub['indices'] if k=='indices' else sub['attributes'][k]
            edits[i]=np.ascontiguousarray(v,dtype='<u4' if k=='indices' else '<f4').reshape(-1,1 if k=='indices' else v.shape[-1])
    for i,a in enumerate(d['accessors']):
        v=edits[i] if i in edits else m.access(i)
        b=d['bufferViews'][a['bufferView']]
        assert np.isfinite(v).all() and a.get('byteOffset',0)==0
        a.update(count=len(v),min=v.min(0).tolist(),max=v.max(0).tolist())
        out.extend(b'\0'*(-len(out)%4));b.update(byteOffset=len(out),byteLength=v.nbytes);out.extend(v.tobytes())
    out.extend(b'\0'*(-len(out)%4));d['buffers'][0]['byteLength']=len(out)
    j=json.dumps(d,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    dest=O/m.file.name;assert dest.resolve().parent==O
    dest.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(out),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(out),b'BIN\0')+out)
    y=GLB(dest)
    for i in range(len(d['accessors'])):assert np.array_equal(y.access(i),edits[i] if i in edits else m.access(i))
    return y

def tri(ids,even=True):
    cells=np.stack((ids[:-1,:-1],ids[:-1,1:],ids[1:,:-1],ids[1:,1:]),axis=-1)
    same=(np.indices(cells.shape[:2]).sum(0)%2==(0 if even else 1));valid=(cells>=0).all(2)
    a=cells[same&valid];b=cells[(~same)&valid]
    return np.vstack([a[:,[0,1,3]],a[:,[0,3,2]],b[:,[0,1,2]],b[:,[1,3,2]]]).astype('u4')

def line_map(x,z,points,limit=6.,rise=None):
    """Project into each actual (not idealized straight) street/approach."""
    dd=np.full(x.shape,1e4);hh=np.zeros_like(dd)
    p=np.array(points)[:,[0,-1]]
    for i,(a,b) in enumerate(zip(p[:-1],p[1:])):
        lo=np.minimum(a,b)-limit;hi=np.maximum(a,b)+limit
        s=np.s_[x[:,0].searchsorted(lo[0]):x[:,0].searchsorted(hi[0]),z[0].searchsorted(lo[1]):z[0].searchsorted(hi[1])]
        dx,dz=b-a;xx=x[s]-a[0];zz=z[s]-a[1]
        t=np.clip((dx*xx+dz*zz)/max(dx*dx+dz*dz,1e-8),0,1)
        d=np.hypot(xx-dx*t,zz-dz*t)
        if rise is not None:hh[s]=np.where(d<dd[s],rise[i]+t*(rise[i+1]-rise[i]),hh[s])
        dd[s]=np.minimum(dd[s],d)
    return dd,hh

def streets(x,z,which):
    dist=np.full(x.shape,1e3)
    if which!='gate':
        for st,w in zip(ss,[2.17,1.55,1.48,1.19,1.46,2.2,1.26,1.91,1.55,1.48,1.32]):
            if (st['i']<5)!=(which=='east'):continue
            dist=np.minimum(dist,line_map(x,z,st['points'],4)[0]-w/2)
    if which=='east':dist=np.minimum(dist,line_map(x,z,T['trails']['JettyLane'],6)[0]-1.72)
    end=rg[(rg[:,0,0]>-344)&(rg[:,0,0]<-217)&(rg[:,0,2]<-175)]
    edge=np.interp(x,end[:,0,0],end[:,0,2]) if which=='gate' else np.interp(x,end[:,-1,0],end[:,-1,2])
    dist=np.minimum(dist,(z-edge if which=='gate' else edge-z)*.79)
    return dist
def constrain_stairs(h,u,b,base,upper):
    """Protect actual stair flights and *both* sides of the stone apron. On
    switchbacks grade against each flight separately, not the chord to its foot."""
    q=h.steps
    u=u-h.delta;b=b-h.B
    def rect(x0,x1,z0,z1,ceiling,margin=.17):
        du=np.maximum(x0-u,u-x1);dv=np.maximum(z0-b,b-z1)
        d=np.hypot(du.clip(0),dv.clip(0))
        lim=np.maximum(base,ceiling)+np.maximum(0,d-margin)*(1.86 if h.id=='Sc25' else 1.23)+np.maximum(d-.79,0)*2.6
        np.minimum(upper,lim,out=upper)
    y=h.y
    if not q['replaced']:
        n=q['old_treads'];width=(h.width+.244)/2.
        rect(-width-.06,width+.06,.11,.63,y+.015)
        for j in range(1,n+1):
            rect(-width,width,.364+.248*j,.622+.248*j,y+.137-.165*j-.073)
        rect(-.61,.61,.622+.248*n,.622+.248*n+.39,base)
        return
    side=q.get('side',0);traj=q['walk']
    w=.955 if h.id in ('Sc25','Sc26','Sc28','Sc29') else 1.266 if side else 1.34
    ctr=1.041 if w==.955 else 1.245
    def flight(U,B,du,db,ww,L,a,yy,offset=.145):
        run=np.clip(((u-U)*du+(b-B)*db)/L,0,1)
        ht=sat(a,yy,run)
        if h.id=='Sc00':ht-=.21
        pad=.5*ww
        rect(U+min(0,du*L)-pad*abs(db),U+max(0,du*L)+pad*abs(db),
             B+min(0,db*L)-pad*abs(du),B+max(0,db*L)+pad*abs(du),ht-offset)
        if h.id=='Sc02' and db:return
        if h.id=='Sc15':return
        x=U+du*L;z=B+db*L
        t=(u-x)*du+(b-z)*db;cross=abs((u-x)*db-(b-z)*du)
        d=np.hypot(np.maximum(-t-.46,t-.19).clip(0),np.maximum(cross-pad,0))
        np.minimum(upper,base+np.maximum(0,d-.135)*1.15+np.maximum(d-.72,0)*2.72,out=upper)
    if h.id=='Sc02':
        rect(-.798,.798,.135,.895,y+.036)
        flight(0,.895,0,1,1.39,2.68,y+.2045,y-1.377)
        rect(-.77,.77,3.575,5.081,y-1.54)
        flight(.77,4.328,1,0,1.39,2.86,y-1.377,traj[-1][1])
    elif side:
        rect(-.772,.772,.136,ctr+w/2,y+.036)
        L=q['runs'][0][0]*q['runs'][0][2]
        flight(side*.772,ctr,side,0,w,L,y+.2045,traj[2][1])
        if h.id=='Sc15':
            rect(-4.94,-2.248,ctr-w/2,ctr+w/2,traj[-1][1]-.102)
            rect(-5.16,-4.81,ctr-w/2,ctr+w/2,base)
    else:
        rect(-.746,.746,.129,.815,y+.036)
        L=q['runs'][0][0]*q['runs'][0][2]
        flight(0,.815,0,1,w,L,y+.2045,traj[-1][1])

def flank(X,Z):
        edge=rg[(rg[:,0,0]>-300)&(rg[:,0,0]<-224)&(rg[:,0,2]<-176),0]
        toe=np.interp(X,edge[:,0],edge[:,2])+.196
        crest=np.interp(X,[-288,-280,-275,-269,-263,-260,-257,-255,-252.5,-251,-249,-245,-241,-237,-235,-234,-232,-230],[-200.,-202.2,-203.95,-204.65,-204.68,-204.76,-204.58,-204.34,-204.09,-203.3,-201.8,-198.7,-196.08,-194.59,-194.12,-193.4,-191.2,-186.7])
        top=np.interp(X,[-287,-277,-271,-267,-264,-260,-256,-252,-249,-246,-243,-240,-237,-234,-231,-229],[16.74,17.44,17.88,17.54,17.01,16.54,16.45,16.29,15.86,15.62,15.84,16.12,16.39,16.52,14.31,10.65])
        top+=.106*np.sin(.54*X+.8*Z)+.089*np.cos(.37*X-.9*Z)
        f=np.clip((Z-toe)/(crest-toe),0,1)
        h=sat(4.03+0*X,top,sat(ramp(f),f,sm(3.5,1.55,crest-toe)))+.125*np.sin(X*.9+Z*.5)*np.sin(f*np.pi)
        return toe,crest,h

def design(X,Z,base,which,uv=None):
    # Shared, softly undulating shoulder for each neighbourhood. Lower and
    # upper constraints survive smoothing; frontages are not levelled to roads.
    houses=[h for h in H if (h.id[:2]=='Lo' if which=='gate' else h.id[:2]=='Sc' and (h.j>=21)==(which=='east'))]
    upper=np.full(X.shape,1e4,dtype='d');lower=base.copy();target=base.copy()
    road=streets(X,Z,which)
    hint=np.zeros(X.shape,dtype='d')
    if which=='gate':
        # Existing cut ends halfway through the two end houses. Continue the
        # natural slope as one varying ridge, feathering towards the old road.
        toe,crest,h=flank(X,Z)
        mask=sm(-285,-272,X)*sm(-229.8,-233.7,X)*sm(crest+4,crest+1,Z)
        target=np.maximum(target,sat(base,h,mask))
        ridge=target.copy()
    for h in houses:
        co=h.cent
        q=np.s_[X[:,0].searchsorted(co[0]-13):X[:,0].searchsorted(co[0]+13),Z[0].searchsorted(co[1]-13):Z[0].searchsorted(co[1]+13)]
        u,b=(((X[q]-co[0])*a+(Z[q]-co[1])*c) for a,c in h.ax)
        a1=abs(u)-h.hw[0];a2=abs(b)-h.hw[1]
        ds=np.hypot(a1.clip(0),a2.clip(0))+np.maximum(a1,a2).clip(max=0)
        d=ds.clip(0)
        # 12-19 cm below top of foundation; a small actual plinth above remains.
        y=h.y-.145+.035*np.sin(.59*u+.41*b+1.22*h.j)+.016*np.sin(.92*b-.48*u)
        # Soil grading radius correlates with the cut height, not the building size.
        drop=d*d/(d+.46)
        slope=.54 if which=='west' else .62 if which=='east' else .82
        pitch=slope+.061*np.sin(.52*u+.318*b+1.03*h.j)
        hh=y-pitch*drop
        if which=='gate':
            hh=sat(hh,base[q],sm(.06,1.68,d)*sm(-190,-195,Z[q]))
            hh=sat(hh,base[q],sm(.02,.43,d)*sm(-202,-203.5,Z[q])*sm(-256,-253,X[q]))
        if h.id=='Sc25':hh=y-1.18*drop
        if h.id in ['Sc15','Sc05','Sc10']:hh=sat(y-1.62*drop,base[q],sm(.43,1.84,d))
        hh=sat(hh,base[q],sm(1.2,4.85,d))
        if which!='gate':
            # Drive each outlying shoulder from the actual exposed height
            # at its nearest point on the wall. A steep but already seated
            # seaward bluff is NOT an invitation to add another land mass.
            ua=u.clip(-h.hw[0],h.hw[0]);ba=b.clip(-h.hw[1],h.hw[1])
            closest=np.stack([ua,ba],axis=-1)@h.ax+h.cent
            gap=np.maximum(0,y-F(closest))
            width=.71+1.12*gap
            if h.id=='Sc25':width+=.30
            hh=np.minimum(hh,base[q]+gap*sm(width,.06,d))
        target[q]=np.maximum(target[q],hh)
        # Hard collar at the stone line only. Other edges smoothly relax.
        clamp=sat(y-.045-1.04*np.maximum(0,d-.035),base[q],sm(.08,.53,d))
        lower[q]=np.maximum(lower[q],clamp)
        lim=h.y-.061+np.maximum(0,d-.16)*.94
        upper[q]=np.minimum(upper[q],lim)
        constrain_stairs(h,u,b,base[q],upper[q])
    # Narrow front paths are eased on the ground, not carried as decks.
    for k,pp in paths.items():
        if not k.startswith('Sc') or which=='gate' or (int(k[2:])>=21)!=(which=='east'):continue
        pp=np.array(pp);rise=F(pp)
        if k=='Sc05':
            t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))]
            t2=np.arange(0,t[-1],.2);t2=np.r_[t2,t[-1]]
            pp=np.stack([np.interp(t2,t,x) for x in pp.T],1);rise=F(pp)
            # Strict < 35 percent route except unaltered first/last edge.
            rise=np.max(rise[None,:]-.286*abs(t2[None,:]-t2[:,None]),1) + .137*sm(1.15,3.4,t2)*sm(11.82,10.1,t2)
            # Blur the piecewise turn so the descent at the two switch points
            # has no one-cell high lip at a corner.
            for _ in range(3):rise[1:-1]=.22*rise[2:]+.56*rise[1:-1]+.22*rise[:-2]

        v,hh=line_map(X,Z,pp,4.,rise)
        if k=='Sc05':
            low=hh-.74*np.maximum(0,v-.34)
            target=np.maximum(target,hh-.55*np.maximum(0,v-.39))
            lower=np.maximum(lower,low)
        lim=np.maximum(base,hh+.005)+np.maximum(v-.355,0)*1.41
        if k!='Sc05':lim=np.minimum(lim,base+np.maximum(v-.29,0)*1.73)
        if k=='Sc00':
            # Player width includes its shoulders; a narrow protected centerline misses them.
            walkable=.225+.268*sm(-228.65,-226.,Z)*sm(-221.68,-222.50,Z)
            lim=base+np.maximum(v-walkable,0)*1.95
        upper=np.minimum(upper,lim)
    # Pin actual paved surfaces and feather into the far bank; leave the
    # original concrete path and its collision exactly as they were.
    guard=.198 if which=='east' else .18
    if which=='gate':
        upper=np.minimum(upper,base+np.maximum(0,-uv-.041)*(2.68+sm(.67,2.45,-uv)*5.15))
        # Close stone footings onto the broad crest, NOT a separate mound.
        w=sm(-227,-232,X)*sm(-282,-273,X)*sm(-193.,-193.7,Z)
        alpha=sm(.41,.90,road)
        hi=np.minimum(upper,np.maximum(ridge,base)+.16+.43*np.maximum(0,Z-crest))
        hi=np.minimum(hi,base+np.maximum(0,road-.39)*14.)
        w*=sm(crest+2.4,crest+.55,Z)
        upper=sat(upper,hi,w)
        upper=np.where(road<.47,base,upper)
    else:
        upper=np.minimum(upper,base+np.maximum(0,road-guard)*1.89)
    upper=np.maximum(base,upper);lower=np.minimum(lower,upper)
    influences=blur((target>base+.038).astype(float),5)
    if which!='gate':upper=np.minimum(upper,base+sm(.001,.7,influences)*np.maximum(.25,target-base+.22))
    upper=np.where(base<1.,base,upper);lower=np.minimum(lower,upper)
    h=np.clip(target,lower,upper)
    # Screened membrane. A broad region can carry the adjacent rows together;
    # no rings, cut faces or decorative skirts at the contact.
    initial=h.copy()
    for _ in range(12 if which=='gate' else 40):
        h=np.clip(.989*blur(h)+.011*initial,lower,upper)
    if which=='gate':
        blend=sm(-281,-273,X)*sm(-229.8,-233.7,X)*sm(crest+.68,crest-.20,Z)
        h=sat(h,np.minimum(ridge,upper),blend)
        # Remove artificial dips where the ridge lip merges back into the
        # native shelf. Keep the drop monotone until fully inside the plinth.
        zone=(X>-275)&(X<-234)&(Z>toe-.1)&(Z<crest+2.7)
        zmax=np.maximum.accumulate(np.where(zone,h,-1e4),axis=1)
        h=np.where(zone,np.minimum(upper,zmax),h)
    return h,upper,lower,road
def midgrid(p,sub):
    return np.interp(np.arange((len(p)-1)*sub+1)/sub,np.arange(len(p)),p).astype('f').astype(float)
def refine_rim(p,t,uv,c):
    # Refine only the pinch, not the whole campus. Split a shared edge once
    # and conform BOTH adjacent faces, including the 1- and 2-edge cases.
    for step in (0,1):
        x,y,z=p.T
        toe,crest,h=flank(x,z)
        a=(x>-262.)&(x<-246.)&(z>toe-.98)&(z<crest+.56)
        chosen=a[t].all(1)
        ed=np.stack((t,np.roll(t,-1,axis=1)),axis=2)
        code=1000000*ed.min(2).astype('int64')+ed.max(2)
        plan=np.unique(code[chosen]);i=plan//1000000;j=plan%1000000
        def extra(q):return np.vstack([q,.5*(q[i]+q[j])])
        new=np.searchsorted(plan,code)+len(p)
        yes=np.isin(code,plan);count=yes.sum(1)
        blocks=[t[count==0]]
        u=t[count==3];v=new[count==3]
        for k in range(3):blocks.append(np.c_[u[:,k],v[:,k],v[:,k-1]])
        blocks.append(v)
        for k in range(3):
            take=(count==1)&yes[:,k]
            a,b,c0=np.roll(t[take],-k,1).T
            m=new[take,k]
            blocks.extend((np.c_[a,m,c0],np.c_[m,b,c0]))
            take=(count==2)&(~yes[:,k])
            a,b,c0=np.roll(t[take],-k,1).T
            m,n=new[take,(k+1)%3],new[take,(k+2)%3]
            blocks.extend((np.c_[a,b,m],np.c_[a,m,n],np.c_[n,m,c0]))
        p=extra(p);uv=extra(uv);c=extra(c);t=np.vstack(blocks).astype('u4')
    x,y,z=p.T;toe,crest,h=flank(x,z)
    w=sm(-261.35,-259.35,x)*sm(-246.67,-248.62,x)*sm(crest+.45,crest-.07,z)*sm(toe-.15,toe+.05,z)
    apply=w>0
    y[apply]=sat(y[apply],np.maximum(h[apply],F(p[apply])-.056),w[apply])
    return p,t,uv,c

def gate():
    m=obj('CampusEntryGround');k='GateRoad-col';p=local(m.read(k));t=m.read(k,'indices');uv=m.read(k,'TEXCOORD_0')
    xv,zv=np.unique(p[:,0]),np.unique(p[:,2]);ix,iz=xv.searchsorted(p[:,0]),zv.searchsorted(p[:,2])
    X,Z=np.meshgrid(xv,zv,indexing='ij');uv0=np.full(X.shape,-5.);uv0[ix,iz]=uv[:,0]
    P=np.dstack((X,Z))
    ids=np.full(X.shape,-1);ids[ix,iz]=np.arange(len(p))
    floor=F(P)
    v,ce,lo,d=design(X,Z,floor,'gate',uv0)
    # The original gate shell stops 0.8–2 m before the mountain actually
    # reaches the inner path. Add only the narrow underlapping skirt needed
    # for a continuous profile on this side. Same diagonal convention.
    zone=(X>=-281.5)&(X<=-230.25)&(Z<=-181.)&(Z>=-210.)
    active=(ids<0)&zone&(d>-.75)
    ids[active]=np.arange(len(p),len(p)+active.sum())
    val=p[:,1].copy()
    growth=(v-floor)[ix,iz];change=growth>1e-4
    edge=np.sort(np.c_[t.ravel(),np.roll(t,-1,axis=1).ravel()],axis=1)
    ee,n=np.unique(edge,axis=0,return_counts=True)
    ring0=np.unique(ee[n==1])
    change &= (p[:,2]<-177.0)&(p[:,0]>-286.)&(p[:,0]<-230.18)
    change[ring0]=change[ring0]&zone[ix[ring0],iz[ring0]]
    val[change]=v[ix,iz][change]
    pos=np.c_[p[:,0],val,p[:,2]]
    # Match pre-existing central triangles and add outside triangles only.
    ext=tri(ids,False);ext=ext[np.any(ext>=len(p),axis=1)]
    extra=tri(ids,False)
    extra=extra[np.all(extra<len(p),axis=1)]
    extra=extra[(p[extra,2].max(1)<-190.)&(p[extra,0].min(1)>-281.2)&(p[extra,0].max(1)<-230.20)]
    def key(q):
        u=np.sort(q.astype('int64'),axis=1)
        return u[:,0]*10**10+u[:,1]*10**5+u[:,2]
    extra=extra[~np.isin(key(extra),key(t))]
    tnew=np.vstack((t,ext,extra)).astype('u4')
    pos=np.vstack((pos,np.c_[X[active],v[active]-.122*sm(.19,-.02,d[active]),Z[active]]))
    # The first available row has to be below the true native terrain.
    e2=np.sort(np.c_[tnew.ravel(),np.roll(tnew,-1,axis=1).ravel()],axis=1)
    ee,n=np.unique(e2,axis=0,return_counts=True)
    assert n.max()<=2,'overlap'
    edge1=np.unique(ee[n==1]);guard=edge1[edge1<len(p)]
    pos[guard]=p[guard]
    e=edge1[edge1>=len(p)]
    pos[e,1]=F(pos[e])-.18
    newcol=np.tile([.17,.29,.085],(active.sum(),1))
    colors=np.vstack([m.read(k,'COLOR_0'),newcol]);tex=np.vstack((uv,np.tile([-5.,5.],(active.sum(),1))))
    pos,tnew,tex,colors=refine_rim(pos,tnew,tex,colors)
    changed=np.r_[np.abs(pos[:len(p),1]-p[:,1])>1e-7,np.ones(len(pos)-len(p),bool)]
    nv=np.vstack([m.read(k,'NORMAL'),np.zeros((len(pos)-len(p),3))])
    touch=np.unique(tnew[np.any(changed[tnew],axis=1)])
    nv[touch]=norm(pos,tnew)[touch]*[-1,1,-1]
    attr=dict(POSITION=inverse(pos),NORMAL=nv,COLOR_0=colors,TEXCOORD_0=tex,indices=tnew)
    print('Gate change',change.sum(),'added',active.sum(),len(ext),'max raised',growth.max(),flush=True)
    return save(m,{k:attr})
def east():
    m=obj('SchoolBanks');k='SchoolEastBank-col'
    source=m.read(k);t=m.read(k,'indices')
    x,z=np.unique(source[:,0]),np.unique(source[:,2])
    # Each original cell splits into 3x3 retaining all original diagonals;
    # outside the banks, clip precisely INSIDE the existing ground.
    a,b=midgrid(x,3),midgrid(z,3);X,Z=np.meshgrid(a,b,indexing='ij');q=np.dstack((X,Z))
    bf=Field(A,'');bf.add(k,source[t]);old=bf(q);floor=F(q)
    v,ce,lo,d=design(X,Z,floor,'east')
    # Every original triangle splits into exactly nine coplanar faces
    # before displacement. Rebuild the true bank *in place*; add just a
    # narrow falloff into native ground to close previously visible edges.
    orig=np.full(X.shape,np.nan)
    ox=(np.searchsorted(x,source[:,0])*3)[t];oz=(np.searchsorted(z,source[:,2])*3)[t]
    for i in range(4):
        for j in range(4-i):
            w=np.array([i,j,3-i-j])
            ac=(ox@w)//3;bc=(oz@w)//3
            orig[ac,bc]=(source[t,1]@w)/3
    existing=np.isfinite(orig)
    real=Field(A,'ground');under=real(q)
    lift=(v-floor)*sm(-219.,-224.,Z)*sm(1.5,2.5,floor)
    lift*=sm(-251.0,-249.3,X)*sm(-204.,-208.,X)
    lift*=sm(-286.,-281.,Z)
    # Paved paths hold the original bank including the irregular outer curb.
    ref=np.where(existing,orig,under-.13)
    yy=np.where(lift>.001,np.maximum(v-(v-floor-lift),ref),ref)
    ids=np.arange(X.size).reshape(X.shape);ti=tri(ids,True)
    core=existing.ravel()[ti].all(1)
    over=(lift>.001)
    # Outside the old bank add only faces touching an intentionally lifted
    # point, or one row to stitch its previously exposed peripheral edge.
    extra=(existing|over).ravel()[ti].any(1) & np.all((under.ravel()[ti]>-50),axis=1)
    ti=ti[core|extra]
    used=np.zeros(X.size,bool);used[ti]=True;used=used.reshape(X.shape)
    idx=np.cumsum(used)-1
    ti=idx[ti].astype('u4')
    pos=np.c_[X[used],yy[used],Z[used]]
    edge=np.sort(np.c_[ti.ravel(),np.roll(ti,-1,axis=1).ravel()],1)
    ee,n=np.unique(edge,axis=0,return_counts=True)
    sel=np.unique(ee[n==1]);pos[sel,1]=np.minimum(pos[sel,1],under[used][sel]-.13)
    # Original A0's western curb had a 15cm terrain discontinuity beneath
    # it. Sew the *underside* to the true paved lip, not above the gutter.
    xx,yy,zz=pos.T
    lip=(xx>-237.88)&(xx<-237.21)&(zz>-221.93)&(zz<-220.45)
    line=-236.39+(zz[lip]+219.55)*.42/48.70-1.085
    v0=xx[lip]-line
    cap=4.054-.037*(zz[lip]+221.)+.147*sm(.01,.238,v0)
    blend=sm(-221.93,-221.42,zz[lip])*sm(-220.45,-220.81,zz[lip])
    yy[lip]=sat(yy[lip],np.minimum(yy[lip],cap),blend)
    clr=np.tile([.174,.268,.083],(len(pos),1))
    print('East n',len(pos),len(ti),'lift',lift.max(),'area',(lift>.055).sum()*(.43/3)**2,flush=True)
    return dict(POSITION=pos,NORMAL=norm(pos,ti),COLOR_0=clr,indices=ti)
def west():
    step=.125
    X,Z=np.meshgrid(np.arange(-334.,-256.99,step),np.arange(-269.,-209.99,step),indexing='ij')
    floor=F(np.dstack((X,Z)))
    v,ce,lo,d=design(X,Z,floor,'west')
    over=v-floor
    # The 2 m native terrain remains indexed and connected, including all
    # historic walk and pond boundaries. A narrow underlap carries the crest
    # below the original triangles; omit every non-supporting interior cell.
    hh=over-.037
    hh=over*sm(-334.,-331.,X)*sm(-257.,-261.,X)*sm(-269.,-265.,Z)-.037
    y=floor+hh
    ids=np.arange(X.size).reshape(X.shape);ti=tri(ids,True)
    ti=ti[(hh.ravel()[ti]>.0).any(1)]
    used=np.zeros(X.size,bool);used[ti]=True;used=used.reshape(X.shape)
    idx=np.cumsum(used)-1
    ti=idx[ti].astype('u4')
    pos=np.c_[X[used],y[used],Z[used]]
    edge=np.sort(np.c_[ti.ravel(),np.roll(ti,-1,axis=1).ravel()],1)
    ee,n=np.unique(edge,axis=0,return_counts=True);sel=np.unique(ee[n==1]);pos[sel,1]=floor[used][sel]-.075
    clr=np.tile([.171,.285,.088],(len(pos),1))
    print('West n',len(pos),len(ti),'lift',over.max(),'area',(over>.047).sum()*step**2,flush=True)
    return dict(POSITION=pos,NORMAL=norm(pos,ti),COLOR_0=clr,indices=ti)
if __name__=='__main__':
    gate()
    save(obj('SchoolBanks'),{'SchoolEastBank-col':east(),'SchoolWestBank-col':west()})
