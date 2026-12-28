"""Roadside set for the through lane and a wooded trail mouth. No route, sign,
terrain, actor or scene edits. Godot world metres, Y up, glTF around (0,0,0).
Assembly: add /tmp/aoM-bend (or the copied tools directory) to sys.path;
from make_bend import build
stems_xzr = build(glb_path, grey_line_xyz, junction_index, trail_xyz, ground_y)
Keep the built-in materials, including the twig mask; only stems/poles need
collision cylinders. Both polylines run forwards, trail starts at the fork.
"""
import json, struct, random, zlib
from math import pi, tau, sin, cos, sqrt, ceil
from pathlib import Path
from functools import lru_cache
import numpy as np
Y = np.array([0.,1.,0.])

def unit(v):
    return v/max(1.e-9,float(np.linalg.norm(v)))
def right(v):
    return unit(np.array([-v[2],0.,v[0]]))
def xz(p):
    return p[...,::2]
def axis(a):
    return np.array([cos(a),0.,sin(a)])
@lru_cache(None)
def rgb(h):
    return ((np.array(list(bytes.fromhex(h)))/255.+.055)/1.055)**2.4
def ink(p):
    return rgb(p) if isinstance(p,str) else np.asarray(p)

# Numerical material functions. Embedded, no reference pixels or dependencies.
def png(data):
    n,m,k=data.shape
    def chunk(c,s):
        return struct.pack('>I',len(s))+c+s+struct.pack('>I',zlib.crc32(c+s))
    scan=b''.join(b'\0'+a.tobytes() for a in data.astype('u1'))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',m,n,8,6 if k==4 else 2,0,0,0))+chunk(b'IDAT',zlib.compress(scan,8))+chunk(b'IEND',b'')

def grain(wood):
    rng=np.random.default_rng(1963+wood)
    y,x=np.mgrid[:256,:256]/256.
    def component(w,h,X=x,T=y):
        v=rng.uniform(-1.,1.,(h,w))
        xx,yy=X*w,T*h
        i,j=np.floor(xx).astype(int)%w,np.floor(yy).astype(int)%h
        u,b=xx%1.,yy%1.
        u,b=u*u*(3.-2.*u),b*b*(3.-2.*b)
        return (1-b)*((1-u)*v[j,i]+u*v[j,(i+1)%w])+b*((1-u)*v[(j+1)%h,i]+u*v[(j+1)%h,(i+1)%w])
    if wood:
        s=x+.026*component(9,4)+.007*component(20,13)
        band=component(48,6,s)+.51*component(95,17,s)
        t=208.+27.*band+18.*component(21,7,s)-44.*np.maximum(0.,.37-band)**1.3+13.*component(108,62,s)
        moss=component(10,6)+.38*component(40,27)+.4*component(70,80)
    else:
        s=x+.085*component(6,5)+.021*component(31,29)+.182*np.sin(tau*y)
        u=component(8,7,s)+.62*component(19,19,s)+.43*component(44,51,s)+.25*component(98,98,s)
        t=202.+43.*u+14.*component(96,112)-43.*np.maximum(.0,-.87-u)
        moss=component(11,13)+.54*component(53,52)+.48*component(95,92)
    g=np.clip((moss-.72)*3.7,0.,1.)
    return png(np.clip(t[:,:,None]+g[:,:,None]*np.array([-19.,17.,-37.]),55,255))

def leaf_mask():
    # Two alternating pinnate shoots and a fan of smaller leaflets. Dark
    # interiors grade into fresh folded blades. Empty texels carry colour too.
    rand=random.Random(130814); u=rand.uniform
    a=np.empty((256,256,4),'u1'); a[:]=[183,205,158,0]
    def blade(o,d,w,light,stem=False):
        l=np.linalg.norm(d); e=d/l
        x0,y0=np.maximum(3,np.floor(np.minimum(o,o+d)-w-1).astype(int))
        x1,y1=np.minimum(253,np.ceil(np.maximum(o,o+d)+w+1).astype(int))
        if x0>=x1 or y0>=y1:return
        y,x=np.mgrid[y0:y1,x0:x1];x=x-o[0];y=y-o[1]
        p=(x*e[0]+y*e[1])/l; q=(y*e[0]-x*e[1])/w
        ok=(p>=0.)&(p<=1.)&(abs(q)<(1.-p*.66 if stem else 4*p*(1-p)))
        base=np.array([135,117,82]) if stem else np.array([227,241,204])
        b=a[y0:y1,x0:x1]
        c=light*(1.+.16*p+.065*np.sign(q)+.13*(abs(q)<.09))
        b[ok,:3]=np.minimum(255,base*c[ok,None]);b[ok,3]=255
    def angle(r):
        return np.array([sin(r),-cos(r)])
    for k in range(11):
        theta=k*2.39996+u(-.23,.23)
        start=np.array([127.,141.])
        arm=angle(theta)*u(66,101)*(1.-.18*max(0,-cos(theta)))
        blade(start,arm,1.65,.76,True)
        for j in range(6):
            sign=(-1)**j
            a0=start+arm*(.16+.139*j); a1=angle(theta+sign*u(.55,1.23))*u(22,40)
            blade(a0,a1,1.2,.67,True)
            for m in range(7):
                vec=angle(theta+sign*.81+(-1)**m*u(.35,1.24))*u(12,26)
                blade(a0+a1*(.13+.129*m),vec,u(3.65,7.41),u(.49,.89)+.016*j)
        blade(start+arm,angle(theta)*24,5.8,.98)
    return png(a)

class Mesh:
    def __init__(self):
        self.v=[]; self.i=[]
    def pt(self,p,n,c,uv=(0.,0.)):
        self.v.append((*p,*n,*ink(c),*uv))
        return len(self.v)-1
    def quad(self,a,b,c,d):
        self.i.extend([a,b,c,a,c,d])
    def rail(self,points,rr,c,N=7,flute=0.,caps=False):
        P=np.asarray(points); e=unit(P[1]-P[0]); u=axis(0) if abs(e[0])<.82 else axis(pi/2)
        s=0.; prev=None; pal=ink(c)
        for k,p in enumerate(P):
            e=unit(P[min(len(P)-1,k+1)]-P[max(0,k-1)])
            if k:s+=np.linalg.norm(P[k]-P[k-1])
            u=unit(u-e*np.dot(u,e)); v=np.cross(e,u)
            ring=[]
            for j in range(N+1):
                th=tau*j/N; n=cos(th)*u+sin(th)*v
                rib=.086*cos(4*th+.87*s)+.051*sin(9*th-.45*s)+.043*cos(3*th)
                r=rr[k]*(1.+flute*rib)
                color=(pal if pal.ndim==1 else pal[k])*(1.+flute*(1.24*rib+.04*sin(th*3.)))
                ring.append(self.pt(p+n*r,n,color,(j/N,s/1.62)))
            if prev:
                for j in range(N): self.quad(prev[j],prev[j+1],ring[j+1],ring[j])
            if caps and k in (0,len(P)-1):
                disk=[]
                for j in range(N):
                    a=self.v[ring[j]]
                    disk.append(self.pt(a[:3],e if k else -e,a[6:9],(.5+.48*cos(tau*j/N),.5+.48*sin(tau*j/N))))
                for j in range(1,N-1):
                    self.i.extend([disk[0],disk[j+1],disk[j]] if not k else [disk[0],disk[j],disk[j+1]])
            prev=ring
    def bar(self,a,b,r,c,N=7,r2=None):
        self.rail([a,b],[r,r if r2 is None else r2],c,N,caps=True)

def export(path,groups):
    data=bytearray()
    d=dict(asset=dict(version="2.0",generator="Bend / wooded shoulder"),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],buffers=[{}],bufferViews=[],accessors=[],images=[],textures=[])
    def buf(b):
        data.extend(b'\0'*(-len(data)%4))
        d['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
        data.extend(b)
        return len(d['bufferViews'])-1
    def attr(ar,ty,component=5126,**extra):
        d['accessors'].append(dict(bufferView=buf(ar.tobytes()),componentType=component,count=len(ar),type=ty,**extra))
        return len(d['accessors'])-1
    for name,m,tex in groups:
        if not m.i:continue
        v=np.array(m.v,dtype='<f4'); p=v[:,:3]
        assert np.isfinite(v).all() and np.min(np.linalg.norm(v[:,3:6],axis=1))>.985
        a=dict(POSITION=attr(p,"VEC3",min=p.min(0).tolist(),max=p.max(0).tolist()),NORMAL=attr(v[:,3:6],"VEC3"))
        color=np.c_[np.rint(v[:,6:9]*255).clip(0,255),np.full(len(v),255)].astype('u1')
        a['COLOR_0']=attr(color,"VEC4",5121,normalized=True)
        finish=dict(metallicFactor=0.,roughnessFactor=.93)
        mat=dict(name=name+'Pigment',pbrMetallicRoughness=finish,doubleSided=True)
        if tex:
            t=len(d['images']); d['images'].append(dict(bufferView=buf(tex),mimeType='image/png',name=name+'Ink'))
            d['textures'].append(dict(source=t));finish['baseColorTexture']=dict(index=t)
            a['TEXCOORD_0']=attr(v[:,9:11],"VEC2")
            if name=='AoBendLeaf':mat.update(alphaMode='MASK',alphaCutoff=.385)
        idx=attr(np.array(m.i,'<u2' if len(v)<65535 else '<u4'),"SCALAR",5123 if len(v)<65535 else 5125)
        g=len(d['meshes']);d['materials'].append(mat)
        d['meshes'].append(dict(name=name,primitives=[dict(attributes=a,indices=idx,material=g,mode=4)]))
        d['nodes'].append(dict(name=name,mesh=g));d['scenes'][0]['nodes'].append(g)
    data.extend(b'\0'*(-len(data)%4)); d['buffers'][0]['byteLength']=len(data)
    text=json.dumps(d,separators=(',',':')).encode('utf8');text+=b' '*(-len(text)%4)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(text)+len(data),len(text),b'JSON')+text+struct.pack('<I4s',len(data),b'BIN\0')+data)

class Line:
    def __init__(self,P):
        p=np.asarray(P,float)
        self.s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xz(p),axis=0),axis=1))]
        self.L=float(self.s[-1]); self.p=p
        self.q=xz(p[:-1]);self.e=np.diff(xz(p),axis=0)
        self.d2=np.maximum(1.e-10,(self.e**2).sum(1))
    def at(self,t):
        return np.array([np.interp(t,self.s,x) for x in self.p.T])
    def frame(self,t):
        a=self.at(t+.43)-self.at(t-.43);a[1]=0.
        return unit(a),right(a)
    def dist(self,p):
        q=xz(p)-self.q
        w=((q*self.e).sum(1)/self.d2).clip(0,1)
        return float(np.sqrt(((q-self.e*w[:,None])**2).sum(1).min()))

class Set:
    def __init__(self,gray_xyz,fork_index,branch_xyz,H):
        self.H=H;self.g=Line(gray_xyz);self.j=float(self.g.s[fork_index]);self.b=Line(branch_xyz)
        self.r=random.Random(17012516);self.U=self.r.uniform;self.pick=self.r.choice
        self.wood=Mesh();self.leaf=Mesh();self.stone=Mesh();self.hard=Mesh();self.green=Mesh()
        self.hits=[];self.bank_hit=Mesh()
    def ground(self,p):
        a=p.copy(); a[1]=float(self.H(float(p[0]),float(p[2])))
        return a
    def add_stem(self,o,r):
        self.hits.append((float(o[0]),float(o[2]),float(r)))
    def spray(self,o,R,H,light,n=6):
        U=self.U; phase=U(0,tau); m=self.leaf
        for j in range(n):
            angle=phase+j*2.39996
            u=axis(angle); v=right(u)
            if j<3:
                center=o+v*R*.06+Y*H*U(-.11,.11)
                width=R*U(.91,1.14); rise=H*U(.94,1.12); lean=U(-.52,.52) if j<2 else 1.93
                lightness=light*.89
            else:
                lift=U(-.57,.74)
                center=o+v*R*U(.38,.69)+Y*H*lift
                width=R*U(.52,.79); rise=H*U(.53,.81); lean=U(-1.24,.7)
                lightness=light*(1.12+.29*lift)
            h=unit(Y+v*lean)*rise
            nrm=unit(np.cross(u,h))
            tone=rgb(self.pick(['98c563','97c85a','a8ce51','92be60','81b764']))*lightness
            a=m.pt(center-u*width-h,nrm,tone*.52,(0,1))
            b=m.pt(center+u*width-h,nrm,tone*.61,(1,1))
            c=m.pt(center+u*width+h,nrm,tone*1.18,(1,0))
            d=m.pt(center-u*width+h,nrm,tone*1.25,(0,0))
            m.quad(a,b,c,d)
    def frond(self,p,size,count=7):
        # Individual arching, folded lanceolate leaves at ground level.
        m=self.green;U=self.U;ph=U(0,tau)
        base=rgb(self.pick(['78aa49','7da344','67923c','91b646','5c973f']))
        for i in range(count):
            e=axis(ph+i*2.4); v=right(e);L=size*U(.62,1.18)
            reach=U(.23,.83);w=U(.059,.114)*L
            mid=p+Y*L*(1.-reach*.44)*.72+e*L*reach*.36
            tip=p+Y*L*(1.08-reach*.85)+e*L*reach
            n=unit(-e*.7+Y*.72)
            a=m.pt(p,n,base*.26)
            b=m.pt(mid+v*w,n,base*.79)
            c=m.pt(mid-Y*w*.48,n,base*.62)
            d=m.pt(mid-v*w,n,base*.97)
            f=m.pt(tip,Y,base*1.41)
            m.i.extend([a,b,c,b,f,c,c,f,d,c,d,a])
    def roots(self,p,run,side,scale):
        U=self.U
        for j,(theta,span) in enumerate([(-1.15,1.19),(-.55,.94),(-.15,1.31),(.49,1.07),(1.57,1.17),(2.62,.83),(3.22,.98),(4.,.84)]):
            d=(cos(theta)*run+sin(theta)*side)*span*scale
            v=right(d)
            points=[];radii=[]
            bend=U(-.183,.166);band=U(.81,1.2)
            for k,(a,h,r) in enumerate([(0,.49,.15),(.21,.19,.132),(.34,.074,.121),(.55,.051,.087),(.7,.019,.059),(.88,.012,.042),(1.,-.074,.015)]):
                q=p+d*a+v*((sin(a*pi)*bend+sin(a*pi*3)*.039)*scale)
                if self.g.dist(q)<1.24 or self.b.dist(q)<.53:
                    if len(points)>1:points[-1][1]-=.069
                    break
                q=self.ground(q)+Y*h*scale
                points.append(q);radii.append(r*band*scale)
            if len(points)<2: continue
            color=rgb(self.pick(['988673','9b8c72','9e9b75','958475']))*U(.81,1.08)
            self.wood.rail(points,radii,color,8,1.,True)
            if j%2==0 and len(points)>4:
                q=points[3]+(d*.32+v*.21*scale)
                q=self.ground(q)
                if self.b.dist(q)>.45 and self.g.dist(q)>1.24:
                    self.wood.rail([points[2],points[3]+v*.09*scale,q-Y*.048],[.06*scale,.053*scale,.017*scale],color*.81,6,.71,True)
    def tree(self):
        # View facing into the unmarked trail: the trunk is at left. Its
        # growing axis crosses the view only well above the player's head.
        U=self.U;B=self.b
        start=min(3.93,B.L*.54); root=None
        for s in np.arange(start,min(B.L-.1,start+4.67)+.01,.19):
            f,v=B.frame(s)
            q=B.at(s)-v*1.49
            if self.g.dist(q)>1.95 and B.dist(q)>1.32:
                root=self.ground(q);break
        if root is None:raise ValueError("No clear shoulder for leaning stem within the entrance.")
        p=root
        self.add_stem(p,.34)
        self.roots(p,-f,v,1.04)
        xyz=[(-.06,-.38,.01),(-.02,.02,0.),(.016,.22,.036),(.07,.63,.12),(.16,1.18,.18),(.213,1.79,.31),(.32,2.19,.38),(.56,2.65,.47),(.94,3.09,.52),(1.37,3.58,.69),(1.7,4.15,.74),(1.89,4.68,.94),(2.,5.25,1.08),(1.9,5.79,1.25),(2.24,6.43,1.44),(2.29,7.09,1.55)]
        trunk=[p+v*x+f*z+Y*y for x,y,z in xyz]
        radii=[.446,.441,.352,.265,.228,.204,.183,.172,.153,.136,.116,.098,.083,.068,.045,.019]
        col=rgb('988b75')
        self.wood.rail(trunk,radii,np.array([col*k for k in [.44,.61,.72,.89,.95,1.06,1.11,1.04,1.,.98,.91,.85,.82,.91,.99,.98]]),20,1.,True)
        # One receding fork, one low elbow and a few asymmetric leaders.
        for j,(idx,dx,h,dz,r) in enumerate([(6,-.96,5.61,1.41,.129),(7,-.16,5.16,-1.54,.095),(8,1.5,4.77,-1.84,.084),(9,3.4,5.78,.48,.102),(10,.75,5.72,2.47,.094),(11,3.23,5.64,2.82,.075),(12,3.83,6.64,1.74,.064),(12,1.52,6.56,-.74,.067),(13,.57,6.74,1.34,.063),(14,2.96,7.23,2.16,.045)]):
            tip=p+v*dx+Y*h+f*dz; knot=trunk[idx]
            e=right(tip-knot)
            elbow=knot*.55+tip*.45+e*U(-.35,.37)-Y*.11
            hand=elbow*.47+tip*.53+e*U(-.23,.16)
            self.wood.rail([knot,elbow,hand,tip],[r,r*.71,r*.5,r*.17],col*U(.68,.96),9,.73,True)
            size=U(.84,1.28)
            self.spray(tip,size,size*.69,.74+.124*(h-5.),9)
            for side in [-1,1]:
                anchor=hand if side<0 else elbow
                finger=(tip*.7+anchor*.3)+e*U(.72,1.15)*side+Y*U(-.31,.72)
                halfway=anchor*.42+finger*.58-Y*.19
                self.wood.rail([anchor,halfway,finger],[r*.46,r*.32,r*.091],col*.82,6,.54)
                self.spray(finger,size*.83,size*.52,.8+.1*(h-5.),7)
                end=halfway*.55+finger*.45+axis(U(0,tau))*.67+Y*.31
                self.wood.rail([halfway,end],[r*.2,.004],col*.68,5)
                self.spray(end,size*.53,size*.4,.89,4)
        self.spray(trunk[-1],1.45,.97,1.19,10)
        # Irregular narrow vine stems follow the shaded side of the basal
        # flare rather than crossing the lane or hiding the exposed roots.
        for j in range(3):
            last=None
            for i in range(1,8):
                a=1.57+j*1.67+sin(i*1.18+j)*.35
                d=cos(a)*v+sin(a)*f
                z=trunk[i]+d*radii[i]
                if last is not None:self.wood.bar(last,z,.012,'70743d',5,.009)
                if self.r.random()<.67:self.spray(z,.205,.154,.91,2)
                last=z
        # The exposed, eroded root knot on the opposite bank does not
        # invent a second hero tree. Crown of the knot is embedded in soil.
        for t in np.arange(2.65,min(5.67,B.L),.16):
            f,v=B.frame(t); q=B.at(t)+v*1.235
            if self.g.dist(q)>1.78 and B.dist(q)>1.12:
                p=self.ground(q)
                self.roots(p,-f,-v,.78)
                self.wood.rail([p-Y*.29,p+Y*.095,p+Y*.271+v*.096,p+Y*.213+v*.26],[.28,.25,.19,.16],rgb('8a795f'),13,1.,True)
                self.spray(p+v*.17+Y*.28,.41,.34,.8,5)
                break
        for j in range(18):
            t=U(2.2,min(7.7,B.L)); f,v=B.frame(t); q=B.at(t)+v*U(1.13,1.76)*(-1 if j%2 else 1)
            if self.g.dist(q)<1.49 or B.dist(q)<.97:continue
            p=self.ground(q)
            self.frond(p-Y*.029,U(.22,.55),self.r.randrange(5,10))
            if j%2:self.spray(p+Y*.17,U(.22,.51),.285,U(.77,1.07),4)
    def poles(self):
        G=self.g; j=self.j; m=self.hard
        # Keep the nearest concrete pole just beyond the fork, so the
        # decision reads correctly in forward AND reverse shots.
        # The original hideout turn around t=j-15.1 remains completely
        # clear. Do not run a cable across the opposite side of the hairpin.
        L=G.L
        slots=[j+off for off in (-9.80,5.41,19.12) if 1.37<j+off<L-1.37]
        if len(slots)<2:slots=[L*.11,L*.88]
        connects=[]
        for i,t in enumerate(slots):
            f,v=G.frame(t)
            o=self.ground(G.at(t)-v*(1.635+.06*(i%2)))
            if G.dist(o)<1.32 or self.b.dist(o)<1.16:continue
            self.add_stem(o,.146)
            def p(x,h,z=0.):return o+v*x+Y*h+f*z
            h=8.42-.117*(i%2)
            c=rgb('b8b9b9')
            m.rail([p(0,k) for k in [-.47,.067,.46,1.09,2.51,4.67,h]],[.15,.144,.143,.14,.134,.119,.091],np.array([c*q for q in [.29,.48,.69,.83,.95,.93,1.]]),16,.12,True)
            # Lower footing and straps. No road sign, labels or traffic paint.
            m.bar(p(0,-.17),p(0,.085),.191,'878881',12,.175)
            for level in [1.91,2.31,h-1.78,h-1.55,h-.84,h-.53]:
                R=.159-.006*level
                m.bar(p(0,level-.018),p(0,level+.018),R,'646868',14)
            for k in range(8):
                x=(-1)**k; ht=h-4.93+.378*k
                m.bar(p(0,ht),p(.244*x,ht),.013,'606766',6)
                m.bar(p(.237*x,ht),p(.237*x,ht+.034),.014,'727874',6)
            # Galvanized side bracket, cross arm and two small spool insulators.
            for side in [-1,1]:
                m.bar(p(0,h-.86),p(.7*side,h-.46),.026,'687474',6)
            m.bar(p(-.91,h-.451),p(.91,h-.451),.067,'798183',4)
            m.bar(p(-.48,h-1.54),p(.1,h-1.54),.043,'676d6e',5)
            anchors=[]
            for x,ht in [(-.74,h-.45),(.74,h-.45),(-.37,h-1.54)]:
                m.bar(p(x,ht),p(x,ht+.197),.032,'616567',7)
                for dz in [.08,.133]:
                    m.bar(p(x,ht+dz),p(x,ht+dz+.042),.072,'c0c6c2',9,.051)
                m.bar(p(x,ht+.174),p(x,ht+.209),.047,'555c5d',8)
                anchors.append(p(x,ht+.196))
            connects.append(anchors)
        for A,B in zip(connects,connects[1:]):
            for k,(a,b) in enumerate(zip(A,B)):
                span=np.linalg.norm(xz(a-b)); sag=span*(.018 if k<2 else .031)
                t=np.linspace(0.,1.,max(11,ceil(span/.82)))
                curve=[a*(1.-w)+b*w-Y*(4.*sag*w*(1-w)) for w in t]
                if min(q[1]-self.ground(q)[1] for q in curve)<3.8:continue
                m.rail(curve,np.full(len(t),.01 if k<2 else .016),'383c42',5)
    def drain(self):
        # A narrow concrete lip and a darker channel at its outside edge.
        # Never bridge the mouth of the dirt trail or lay a stripe on the lane.
        G=self.g; m=self.hard
        a=max(.77,self.j-10.84); b=min(G.L-.54,self.j+21.74)
        rows=[];U=self.U
        profile=[(1.115,-.115),(1.115,.052),(1.134,.071),(1.201,.071),(1.216,.051),(1.216,.019),(1.336,.018),(1.349,.057),(1.376,.059),(1.376,-.091)]
        shades=['777871','b6b4a6','c0bcae','96988e','5c615c','54594f','777970','a4a295','76786c','716e66']
        for t in np.linspace(a,b,max(2,ceil((b-a)/.328)+1)):
            f,v=G.frame(t);q=G.at(t)
            if min(self.b.dist(q+v*d) for d in (1.1,1.34))<1.17 or abs(t-self.j)<1.08:
                if rows:self.join_drain(rows,shades)
                rows=[];continue
            inner=self.ground(q+v*1.182)[1]; outer=self.ground(q+v*1.343)[1]
            if abs(inner-q[1])>.32 or abs(outer-inner)>.23:
                if rows:self.join_drain(rows,shades)
                rows=[];continue
            y=max(inner,q[1]-.045,outer-.032)
            positions=[q+v*r+Y*(y-q[1]+h) for r,h in profile]
            rows.append((positions,t,f,v))
        if rows:self.join_drain(rows,shades)
    def join_drain(self,rows,shades):
        if len(rows)<4:return
        m=self.hard; prev=None;N=len(shades)
        for j,(P,t,f,v) in enumerate(rows):
            h=min(j,len(rows)-1-j)
            sink=(0.14 if h==0 else .026 if h==1 else .0)
            ring=[]
            for i in range(N):
                k=(i+1)%N
                normal=unit(np.cross(P[k]-P[i],f))
                c=rgb(shades[i])*(.95+.068*sin(1.4*t)+self.U(-.04,.043))
                ring.append((m.pt(P[i]-Y*sink,normal,c),m.pt(P[k]-Y*sink,normal,c)))
                if prev:
                    x,y=prev[i];u,w=ring[i]
                    m.quad(x,y,w,u)
            prev=ring
    def rock(self,p,e,v,r,h,w,pebble=False):
        # Embedded, worn outcrops. A small upper facet catches moss, while
        # their lower faces darken toward damp soil rather than appearing cut.
        m=self.stone; U=self.U; N=5 if pebble else 8
        c=rgb(self.pick(['bab099','bfb198','9e988a','9e9c8b','a8a48c','998f82']))
        moss=rgb(self.pick(['839455','718144','809451','87954e']))
        phase=U(0,tau)
        rim=[(cos(phase+tau*i/N)*U(.73,1.12),sin(phase+tau*i/N)*U(.8,1.04)) for i in range(N)]
        prev=[];lean=U(-.29,.23)
        sequence=[(-.61,.91),(.3,1),(.89,.61)] if pebble else [(-1.13,.82),(.16,1),(.56,.85),(.84,.58)]
        for k,(lift,sz) in enumerate(sequence):
            ring=[]
            for i,(x,z) in enumerate(rim):
                b=lift+U(-.095,.088)
                pos=p+e*(x*sz+lean*b)*r+v*(z*sz+b*.17)*w+Y*b*h
                n=unit(e*x+v*z+Y*max(.12,b))
                shade=c
                if b>.5 and not pebble:
                    factor=U(.08,.89);shade=c*(1-factor)+moss*factor
                ring.append(m.pt(pos,n,shade*U(.8,1.11)*(.39+.63*max(.04,b)),(x*r+.21*z*w,z*w+b*h)))
            if prev:
                for k in range(N):m.quad(prev[k-1],ring[k-1],ring[k],prev[k])
            prev=ring
        tip=m.pt(p+Y*h+v*.17*w+e*lean*r,Y,c if pebble else moss,(0.,h))
        for k in range(N):m.i.extend([ring[k],ring[k-1],tip])
    def stones(self):
        G=self.g;B=self.b;U=self.U
        # Find the first uninterrupted rock shoulder after the branch.
        start=max(1.1,self.j+1.58); end=min(G.L-1.,start+15.58)
        parts=[];r=[]
        for t in np.arange(start,end,.255):
            f,v=G.frame(t); q=G.at(t)
            pts=[q+v*d for d in [1.51,2.15,2.87]]
            if min(B.dist(a) for a in pts)<1.47 or min(G.dist(a) for a in pts)<1.32:
                if r:parts.append(r)
                r=[];continue
            r.append((t,f,v,q))
        if r:parts.append(r)
        if parts:
            rows=max(parts,key=len)
            if len(rows)>6:self.bank(rows)
        # Small worn stones set into the soil at the fork, not a second path
        # on top of the ground. Leave the center of the walking line alone.
        for j in range(82):
            t=U(1.63,min(B.L-.19,9.51));f,v=B.frame(t);d=U(.46,1.44)*(-1)**j
            p=B.at(t)+v*d
            if G.dist(p)<1.345:continue
            r=U(.033,.133) if abs(d)<.83 else U(.045,.2)
            p=self.ground(p)-Y*(r*.095)
            self.rock(p,f,v,r,r*U(.32,.61),r*U(.68,1.2),True)
    def bank(self,rows):
        U=self.U;m=self.stone
        prev=None;profile=[]
        for j,(t,f,v,q) in enumerate(rows):
            fade=min(1.,min(j,len(rows)-1-j)*.139)
            h=(.84+.177*sin(.81*t)+.083*sin(2.13*t)+.126*sin(.42*t))*fade
            inner=self.ground(q+v*1.5)
            ridge=self.ground(q+v*2.22)
            rear=self.ground(q+v*2.83)
            # The lower rock toe tucks behind the gutter, front half of
            # the cross section tilts inland, back end is buried.
            base=inner[1]
            peak=max(base+h,ridge[1]+fade*.116)
            knots=[]; phase=.061*sin(t*2.1)+.048*sin(3.7*t)
            for i,(x,z) in enumerate([(1.46,-.28),(1.482,.061),(1.579,.34),(1.765,.68),(1.947,.91),(2.184,1.),(2.49,.74),(2.81,.41),(2.99,-.16)]):
                dx=x+phase+U(-.041,.041); p=q+v*dx
                g=self.ground(p)[1]
                y=base+z*(peak-base)+U(-.067,.046)*fade
                if i==0:y=min(y,g)-.24
                if i==8:y=g-.27
                if i in (6,7):y=(1.-(i-5)*.29)*y+((i-5)*.29)*g
                if i in (1,2,3,4,5):y=max(g-.033,y)
                p[1]=y-(1.-min(1.,fade*3.))*.29
                knots.append(p)
            profile.append(knots)
            ring=[]
            for i,p in enumerate(knots):
                n=unit(np.cross(knots[min(i+1,8)]-knots[max(i-1,0)],f))
                c=rgb(self.pick(['bcae9c','b8a992','b8b098','aba698','a8a398']))
                moss=rgb(self.pick(['6f8445','87964b','788d49','8e9c5e']))
                a=min(1.,max(0.,[.3,.16,.15,.2,.74,.99,1.,1.,1.][i]+U(-.31,.32)))
                light=[.34,.54,.82,1.,1.,.91,.8,.65,.37][i]*U(.89,1.11)
                ring.append(m.pt(p,n,(c*(1.-a)+a*moss)*light,(t*.65+.07*i,.672*(p[1]-base)+i*.061)))
            if prev:
                for k in range(len(knots)-1):m.quad(prev[k],prev[k+1],ring[k+1],ring[k])
            prev=ring
        # Only the connected exposed bank is solid. Its 9-vertex rows
        # share the visual geometry exactly; no curb, fern, gravel, canopy,
        # branch, pole, terrain or walking line is made into a second floor.
        self.bank_hit.v=list(m.v)
        self.bank_hit.i=list(m.i)
        for j,(t,f,v,q) in enumerate(rows):
            if j<3 or j>len(rows)-4:continue
            if j%2==0:
                k=self.pick([4,4,5,5,6]);p=profile[j][k]
                r=U(.28,.64)
                self.spray(p+Y*r*.21,r,r*U(.51,.86),U(.61,1.06),5)
            if self.r.random()<.46:
                p=profile[j][self.pick([4,5])]
                self.frond(p-Y*.052,U(.21,.52),6)
            if j%3==1:
                p=profile[j][3]
                self.rock(p-v*.005-Y*.081,f,v,U(.34,.66),U(.24,.45),U(.16,.26))
            if j%5==0:
                p=profile[j][1]
                self.frond(self.ground(p)-Y*.023,U(.17,.27),5)

def build(output, gray_xyz, fork_index, branch_xyz, H):
    """Write one world-space GLB; return (x,z,r) for tree and pole colliders."""
    s=Set(gray_xyz,fork_index,branch_xyz,H)
    s.tree();s.poles();s.drain();s.stones()
    export(output,[('AoBendWood',s.wood,grain(True)),('AoBendLeaf',s.leaf,leaf_mask()),('AoBendHard',s.hard,None),('AoBendStone',s.stone,grain(False)),('AoBendHerb',s.green,None),('AoBendBank-colonly',s.bank_hit,None)])
    return s.hits
