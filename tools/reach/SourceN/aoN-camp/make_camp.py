"""Camp clearing props in Godot local metres, Y up; front +Z, stones at -Z.
build(output_glb, H) writes a self-contained glTF 2.0 mesh. Supply scalar
H(x,z) = terrain height relative to the site's origin. Assumes a mild clearing,
NOT the raw cliff itself. Fit in a 10m x 6m plot. No terrain or route override.
Optional collisions below are conservative gameplay suggestions in local x,z.
Only numpy and the Python standard library. No external assets or audio.
"""
from pathlib import Path
from functools import lru_cache
import math, struct, json, random, zlib
import numpy as np
from math import sin,cos,pi,tau,sqrt

# x,z, heading of +Z towards +X in radians, halfwidth, halfdepth, height
TENTS=((-2.03,-.62,.10,1.29,1.135,1.52),(1.83,-.32,-.32,1.22,1.17,1.42))
HEARTH=(-1.44,1.98)
SEAT=(-1.055,1.014)
# x,z,horizontal radius; does not include intentionally open floor/trail area.
BLOCKERS=((-2.03,-.62,1.16),(1.83,-.32,1.15),(-1.055,1.014,.35),
          (-2.215,1.98,.09),(-.66,1.98,.09),(-1.44,1.98,.37))
# (x,z,rx,rz,exposed height); back edge overlaps existing cliff.
BOULDERS=((-4.05,-2.28,.77,.52,.82),(-3.,-2.44,.81,.37,.46),
          (-1.35,-2.46,.78,.37,.36),(-.42,-2.32,.70,.51,.81),
          (.52,-2.41,.66,.39,.54),(1.52,-2.44,.64,.32,.34),
          (2.74,-2.40,.89,.37,.49),(3.93,-2.22,.81,.53,.99),
          (4.35,-1.46,.45,.48,.48))
def v(x,y,z):return np.array((x,y,z),float)
Y=v(0,1,0)
def unit(a):return a/max(1e-12,float(np.linalg.norm(a)))
@lru_cache(None)
def rgb(h):
    x=np.array(list(bytes.fromhex(h)),float)/255.
    return np.where(x>.04045, ((x+.055)/1.055)**2.4,x/12.92)
def ink(c):return rgb(c) if isinstance(c,str) else np.asarray(c)
def png(a):
    def ck(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    raw=b''.join(b'\0'+ln.tobytes() for ln in a)
    return b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',a.shape[1],a.shape[0],8,2,0,0,0))+ck(b'IDAT',zlib.compress(raw,9))+ck(b'IEND',b'')
def texture(kind):
    # Periodic ripstop, lichen and cambium. Completely synthetic.
    d=192
    z,x=np.mgrid[0:d,0:d]/d
    r=np.random.default_rng(39+kind)
    def field(w,h,X=x,Z=z):
        R=r.uniform(-1.,1.,(h,w))
        i,j=np.floor(X*w).astype(int),np.floor(Z*h).astype(int)
        a,b=X*w-i,Z*h-j
        a,b=a*a*(3-2*a),b*b*(3-2*b)
        return ((1-b)*((1-a)*R[j%h,i%w]+a*R[j%h,(i+1)%w])+
            b*((1-a)*R[(j+1)%h,i%w]+a*R[(j+1)%h,(i+1)%w]))
    if kind==0:
        t=249+2.8*field(5,8)+1.2*field(51,34)-4.5*((np.arange(d)%16)==0)-3.8*((np.arange(d)%16)==0)[:,None]
        t=t+2.1*cos(pi)*np.cos(x*pi*96)*np.cos(z*pi*96)+r.normal(0,1.15,x.shape)
        a=t[:,:,None]*np.ones((1,1,3))
    elif kind==1:
        f=field(7,8)+.63*field(16,15)+.4*field(37,33)+.3*field(80,83)
        t=221+21*f-18*np.maximum(-f-.45,0.)+r.normal(0,5,x.shape)
        moss=np.clip((field(6,7)+.4*field(27,33)+.22*field(78,76)-.56)*2.5,0,1)
        a=t[:,:,None]+moss[:,:,None]*np.array([-48,-25,-72])
    else:
        X=x+.06*field(5,3)+.013*field(13,13)
        f=field(17,4,X)+.50*field(60,22,X)+.35*field(90,45,X)
        t=215+32*f-29*np.maximum(-f-.77,0)+r.normal(0,6,x.shape)
        a=t[:,:,None]*np.array([1.01,.994,.965])
    return png(np.clip(a,0,255).astype('u1'))

# Indexed batches, one primitive per material. POS/NORMAL/COLOR_0/TEXCOORD_0.
class Surface:
    def __init__(self):self.positions=[];self.faces=[];self.count=0
    def piece(self,p,faces,c,uv=None,flip=False):
        p=np.asarray(p,float).reshape(-1,3)
        f=np.asarray(faces,int).reshape(-1,3)
        if flip:f=f[:,::-1]
        if uv is None: uv=np.zeros((len(p),2))
        col=np.broadcast_to(ink(c).reshape(-1,3),p.shape)
        self.positions.append(np.column_stack((p,col,np.asarray(uv).reshape(-1,2))))
        self.faces.append(f+self.count); self.count+=len(p)
    def grid(self,p,c,uv=None,flip=False,wrap=False):
        p=np.asarray(p,float)
        m,n=p.shape[:2]
        ii=np.arange((m-1)*n).reshape(m-1,n)
        jj=np.roll(ii,-1,axis=1)
        if not wrap:ii,jj=ii[:,:-1],jj[:,:-1]
        self.piece(p,np.stack((ii,jj,jj+n,ii,jj+n,ii+n),axis=2),c,uv,flip)
    def finish(self):
        a=np.vstack(self.positions)
        f=np.vstack(self.faces)
        p=a[:,:3]
        perp=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
        ok=np.linalg.norm(perp,axis=1)>1.e-10
        f,perp=f[ok],perp[ok]
        n=np.zeros(p.shape)
        for i in range(3):np.add.at(n,f[:,i],perp)
        n/=np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
        used,remap=np.unique(f.reshape(-1),return_inverse=True)
        mesh=np.column_stack((p,n,np.clip(a[:,3:6],0,1),a[:,6:8]))[used].astype('<f4')
        assert np.all(np.isfinite(mesh)) and np.all(np.linalg.norm(mesh[:,3:6],axis=1)>.98)
        return mesh,remap.astype('<u2' if len(mesh)<65536 else '<u4')

SPEC=[('waxed_linen',.93,0,0,False),('shade_inside',.98,0,None,False),
      ('stitched_webbing',.94,0,None,True),('graphite_and_steel',.38,.49,None,False),
      ('weathered_stone',.91,0,1,True),('branch_bark',.93,0,2,True),
      ('forest_edge',.87,0,None,True),('banked_coals',.88,0,None,True)]
def save(output,surfaces):
    binary=bytearray()
    mesh={'name':'Summer clearing','primitives':[]}
    doc={'asset':{'version':'2.0','generator':'Woodland camp / numerical geometry'},
        'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Clearing'}],
        'meshes':[mesh],'buffers':[{}],'bufferViews':[],'accessors':[],
        'materials':[],'textures':[],'images':[]}
    def view(data,**kw):
        i=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(data),**kw))
        binary.extend(data);binary.extend(b'\0'*(-len(binary)%4));return i
    def ac(vi,offset,arr,T,ctype=5126,limit=False):
        i=len(doc['accessors'])
        entry=dict(bufferView=vi,byteOffset=offset,componentType=ctype,count=len(arr),type=T)
        if limit:entry.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        doc['accessors'].append(entry)
        return i
    for i,name in enumerate(('woven','mineral','timber')):
        doc['images'].append(dict(name='camp_'+name,bufferView=view(texture(i)),mimeType='image/png'))
        doc['textures'].append({'source':i})
    positions=[];nf=0
    for (name,rough,metal,tex,dbl),s in zip(SPEC,surfaces):
        if not s.count:continue
        vs,ix=s.finish()
        nf+=len(ix)//3
        positions.append(vs[:,:3])
        pbr=dict(baseColorFactor=[1.,1.,1.,1.],roughnessFactor=rough,metallicFactor=metal)
        if tex is not None:pbr['baseColorTexture']={'index':tex}
        mat=dict(name='camp_'+name,doubleSided=dbl,pbrMetallicRoughness=pbr)
        if name=='banked_coals':mat['emissiveFactor']=[.78,.084,.008]
        mi=len(doc['materials']);doc['materials'].append(mat)
        vi=view(vs.tobytes(),target=34962,byteStride=44)
        att=dict(POSITION=ac(vi,0,vs[:,:3],'VEC3',limit=True),NORMAL=ac(vi,12,vs[:,3:6],'VEC3'),
                 COLOR_0=ac(vi,24,vs[:,6:9],'VEC3'),TEXCOORD_0=ac(vi,36,vs[:,9:],'VEC2'))
        idx=ac(view(ix.tobytes(),target=34963),0,ix,'SCALAR',5123 if ix.itemsize==2 else 5125)
        mesh['primitives'].append(dict(attributes=att,indices=idx,material=mi,mode=4))
    p=np.vstack(positions);low=p.min(axis=0);high=p.max(axis=0)
    assert max(-low[0],high[0])<5 and max(-low[2],high[2])<3,(low,high)
    doc['buffers'][0]['byteLength']=len(binary)
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    data=struct.pack('<4sII',b'glTF',2,28+len(js)+len(binary))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary
    Path(output).write_bytes(data)
    return dict(triangles=nf,vertices=len(p),bounds=[low.tolist(),high.tolist()],primitives=len(mesh['primitives']),bytes=len(data))

def tube(s,points,R,c,n=7,rough=0.,caps=True,cap_color=None):
    a=np.asarray(points,float);m=len(a)
    radius=np.broadcast_to(R,(m,))
    t=np.arange(n)*tau/n
    ct,st=np.cos(t),np.sin(t)
    rows=[];uv=[];ax=None;length=0.
    for i,p in enumerate(a):
        d=unit(a[min(m-1,i+1)]-a[max(i-1,0)])
        if ax is None:ax=unit(np.cross(d,Y if abs(d[1])<.875 else v(1,0,0)))
        else:ax=unit(ax-np.dot(ax,d)*d)
        ay=np.cross(d,ax)
        if i:length+=np.linalg.norm(p-a[i-1])
        rr=radius[i]*(1+rough*(np.sin(t*3+i*.64)+.65*np.cos(t*5-i*.45)))
        rows.append(p+rr[:,None]*(ct[:,None]*ax+st[:,None]*ay))
        uv.append(np.stack((t/tau,np.full(n,length*1.35)),axis=-1))
    s.grid(rows,c,uv,wrap=True)
    if caps:
        for i in (0,-1):
            s.piece(rows[i],[(0,j,j+1) for j in range(1,n-1)],cap_color if cap_color is not None else c,flip=(i==0))
def line(s,a,b,r,c,n=6):tube(s,[a,b],r,c,n)
def lathe(s,base,profile,c,n=24):
    t=np.arange(n)*tau/n
    a=[base+np.column_stack((r*np.sin(t),np.full(n,h),r*np.cos(t))) for r,h in profile]
    s.grid(a,c,wrap=True)

def build(output_glb,H=lambda x,z:0.):
    surfaces=[Surface() for _ in SPEC]
    canvas,inside,fabric,metal,stone,bark,plants,coals=surfaces
    rng=random.Random(72811);u=rng.uniform
    @lru_cache(None)
    def ground(x,z):
        assert abs(x)<5.001 and abs(z)<3.001,(x,z)
        return float(H(float(x),float(z)))
    def at(x,z,offset=0.):return v(x,ground(x,z)+offset,z)
    def tent(idx,data):
        cx,cz,yaw,X,Z,h=data
        O=v(cx,0.,cz);R=v(cos(yaw),0.,-sin(yaw));F=v(sin(yaw),0.,cos(yaw))
        y0=ground(cx,cz)
        def xy(x,z):return O+R*x+F*z
        def g(x,z,o=0.):
            q=xy(x,z);return q+Y*(ground(q[0],q[2])+o)
        def L(q):return math.copysign(abs(q)**.765,q)
        # Profiles: four stretched cloth bays under two crossed pole systems.
        def shell(a,b,extra=0.,lift=0.):
            b=max(0.,min(b,1.))
            phi=b*pi*.5; r=0 if b>=1 else cos(phi)**.86
            t=sin(phi)
            wav=(.009*sin(10*a+b*4+idx)+.004*sin(23*a-4*b))*r*(1.-b)
            dent=-.030*sin(2*a+pi/2)**2*sin(pi*b)
            ext=(extra+wav+dent)*r
            x=L(sin(a))*(X*r+ext)
            z=L(cos(a))*(Z*r+ext)
            pt=xy(x,z)
            iy=ground(pt[0],pt[2]) if b<.53 else y0
            balance=max(0.,1-b/.53)**2
            sy=(iy-y0)*balance+y0+.074+(h-.074)*t
            return pt+Y*(sy+.013*sin(8*a+b*5)*r*(1-b)+lift)
        # Half-open elliptical doorway. All ridgeline sections meet shared
        # angular boundaries, and the fly is an independent lipped surface.
        stop=.54 if idx==0 else .51
        def door(b):return .538*sqrt(max(0.,1-(b/stop)**2.45))
        levels=[.0,.024,.065,.112,.166,.218,.276,.331,.382,.427,.463,.483,
                stop-.012,stop-.003,stop,.571,.61,.658,.704,.761,.815,.87,.918,.96,1.]
        for k in range(5):
            rows=[];colors=[];uv=[]
            for j,b in enumerate(levels):
                if k==0:start,end=-pi/4,-door(b)
                elif k==4:start,end=door(b),pi/4
                else:start,end=(k-.5)*pi/2,(k+.5)*pi/2
                arr=[];clr=[];coord=[]
                for a in np.linspace(start,end,8 if k in (0,4) else 14):
                    pt=shell(a,b)
                    shade=(.71+.29*min(b*4,1.))*(.985-.028*cos(a*11+3*b+idx)*max(0.,1.-b))
                    shade*=1.-.12*math.exp(-((b-.633)/.024)**2)
                    pcol=('e9e2cb','dfd9c1','e6dfc9','dfd9c1','ebe3ce')[k]
                    if idx:pcol=('e5dfcd','d8d1bd','e5deca','ddd7c3','e5dfcd')[k]
                    arr.append(pt);clr.append(rgb(pcol)*shade)
                    coord.append([a*1.4,b*2.])
                rows.append(arr);colors.append(clr);uv.append(coord)
            canvas.grid(rows,colors,uv)
            # Shade on the inside is authored separately to avoid a glowing cavity.
            pivot=v(cx,y0+.06,cz)
            inner=(np.asarray(rows)-pivot)*.993+pivot
            inside.grid(inner,np.asarray(colors)*np.array([.275,.254,.223]),flip=True)
        # Bath-tub rim, edge turned under the terrain, waterproof floor.
        angles=np.linspace(0,tau,41)[:-1]
        skirt=[];floor=[]
        for a in angles:
            q=shell(a,0.,.033)
            skirt.append([at(q[0],q[2],-.10),q,q+.026*Y,shell(a,.022,-.01)])
        fabric.grid(np.asarray(skirt).transpose(1,0,2),'564f41',wrap=True)
        for sc in [.001,.29,.58,.83,1.]:
            floor.append([g(L(sin(a))*X*sc,L(cos(a))*Z*sc,.067+.009*sc) for a in angles])
        fabric.grid(floor,'605948',flip=True,wrap=True)
        # Reinforcement piping, facing strip, narrow zipper and hanging pulls.
        for side in (-1,1):
            pts=[shell(side*door(b),b,.006) for b in levels if b<=stop]
            tube(fabric,pts,.019,'c7bca4',7)
            tube(fabric,[p+.015*F for p in pts],.0052,'736957',5)
            t=side*(.538+.025)
            base=shell(t,.054,.033)
            line(metal,base+.014*Y,base-.042*Y,.007,'a39c81')
            line(fabric,base-.032*Y,base-.106*Y+.021*F,.0095,'745742')
        # Independent overlapping fly with turned piping and dark underside.
        rows=[];coord=[]
        for b,off,lift in [(.635,.101,.020),(.652,.086,.044),(.719,.066,.048),(.8,.056,.050),(.89,.048,.055),(.96,.024,.050),(1.,0.,.048)]:
            rows.append([shell(a,b,off,lift-.012*cos(4*a)*(1.-b)) for a in angles])
            coord.append([[sin(a)*(1.-b)*2.3,cos(a)*(1.-b)*2.3] for a in angles])
        canvas.grid(rows,'f0e9d5' if idx==0 else 'ece8da',coord,wrap=True)
        inside.grid(np.asarray(rows)-Y*.007,'958e7b',flip=True,wrap=True)
        tube(fabric,[*rows[0],rows[0][0]],.012,'b7af97',6,caps=False)
        # Crossing poles, slide-on webbing and pegged feet. Keep taut guys to
        # the sides; no wire running across the door or central access.
        for k in range(4):
            a=(k+.5)*pi/2
            def pole(b):return shell(a,b,.039,.005)
            pts=[pole(b) for b in np.linspace(0,.674,16)]
            tube(metal,pts,.014,'35363b',7)
            for b in [.097,.324,.533]:
                tube(metal,[pole(b-.012),pole(b+.012)],.0175,'777975',7)
            for aa,bb in [(.146,.229),(.398,.486),(.581,.63)]:
                bands=np.linspace(aa,bb,5)
                tube(fabric,[pole(b) for b in bands],.0215,'d8cfb5',8)
                fabric.grid([[shell(a-.031,b),pole(b),shell(a+.031,b)] for b in bands],'c3b99d')
            for b in [.29,.552]:
                tube(fabric,[pole(b-.008),pole(b+.008)],.022,'4d4c44',8)
            foot=pts[0];peg=foot+unit(foot-v(cx,foot[1],cz))*.14
            peg=at(peg[0],peg[2],.048)
            line(fabric,foot,peg,.016,'4f493b',6)
            line(metal,peg+.027*Y,peg-.15*Y,.011,'777667')
            if k in (1,2):
                post=peg+unit(foot-v(cx,foot[1],cz))*.28
                post=at(post[0],post[2],.041)
                line(metal,post+.015*Y,post-.142*Y,.01,'8a8b83')
                line(fabric,pole(.42),post,.004,'b8ad92',5)
                line(fabric,.18*pole(.42)+.82*post,.22*pole(.42)+.78*post,.011,'8d6f49')
        # Muted quilt on a narrow roll-mat, both behind the sill. Raised
        # channels and folded-over upper band are physical, not decals.
        bx=-.315 if idx else .314
        for i,(width,depth,rise,c) in enumerate(((.423,.87,.034,'534b40'),(.369,.795,.127,'576357' if idx else '676d79'))):
            rows=[];cl=[]
            for j in range(31 if i else 4):
                f=j/(30 if i else 3)
                z=depth*(1-2*f)-.045
                w=width*(1-.11*abs(2*f-1)**5)
                r=[];colors=[]
                for x in np.linspace(-1,1,9):
                    ch=(1-abs(x)**3.6)**.55
                    y=rise*(.21+.79*ch)*(1-.2*(.5+.5*cos(f*14*pi))**5)*(.72+.28*min(1.,f*10,(1.-f)*10))
                    r.append(g(bx+x*w,z,.084+.027*i+y))
                    colors.append(rgb('968f7c' if f>.86 and i else c)*(.74+.22*ch))
                rows.append(r);cl.append(colors)
            fabric.grid(rows,cl)
            # Turned hems come down to the sleeping mat; no floating sheets.
            for edge in (rows[0],rows[-1],[a[0] for a in rows],[a[-1] for a in rows]):
                def fold(pt):
                    low=at(pt[0],pt[2],.067+.019*i)
                    inward=v(cx+bx-pt[0],0.,cz-pt[2])*.024
                    return ((low+pt)*.5-inward,low)
                mid,low=zip(*(fold(pt) for pt in edge))
                fabric.grid((edge,mid,low),rgb(c)*.7)
    for i,t in enumerate(TENTS):tent(i,t)

    def rock(x,z,rx,rz,h,kind=0,c=None):
        # Low root, broad body, broken shoulders and a slightly sloping cap.
        n=13 if kind in (0,1) else 8
        cx=ground(x,z)
        angle=np.linspace(0,tau,n,endpoint=False)+u(0.,.36)
        dx,dz=u(-.09,.09),u(-.09,.09)
        shape=[u(.85,1.095) for _ in angle]
        yoff=[u(-.18,.05)*(1 if kind!=1 else .38) for _ in angle]
        palette=['c6c1a8','cfc9b6','c2c3ab','c0b89e','aeae9e']
        c=rgb(c or rng.choice(palette))
        rings=[(-.25,.83),(.26,1.),(.63,.94),(.88,.83),(1.,.74),(1.015,.003)]
        if kind>1:rings=[(-.32,.85),(.36,1.),(.84,.73),(1.,.002)]
        rows=[];clr=[];coord=[]
        for j,(b,r) in enumerate(rings):
            pts=[];line_colors=[];uv=[]
            for a,k,t in zip(angle,shape,yoff):
                xx=x+rx*(r*sin(a)*k+dx*b)
                zz=z+rz*(r*cos(a)*k+dz*b)
                yy=ground(xx,zz)-.1 if not j else cx+h*(b+t*r+.025*sin(a*4+.34*j)*r)
                if j:yy=max(yy,ground(xx,zz)+.004)
                sh=.47+.54*max(0,b)**.65+u(-.05,.05)
                pts.append(v(xx,yy,zz));line_colors.append(c*sh)
                uv.append([xx*.74+zz*.28,zz*.69+.37*xx-yy*.93])
            rows.append(pts);clr.append(line_colors);coord.append(uv)
        if kind<2:
            # A subtle break across the weathered upper ledge.
            stone.grid(rows[:4],clr[:4],coord[:4],wrap=True)
            stone.grid(rows[3:],clr[3:],coord[3:],wrap=True)
        else:stone.grid(rows,clr,coord,wrap=True)
        stone.piece(rows[-1],[(0,j,j+1) for j in range(1,n-1)],c,coord[-1])
    for b in BOULDERS:rock(*b)
    rock(*SEAT,.445,.302,.411,1,'b4b29b')
    # Ground-hugging chips confined to the verge; no continuous paved strip.
    for i in range(27):
        if i%3==0:
            x=rng.choice((-1.,1.))*u(3.80,4.42);z=u(-1.78,.64)
        else:x=u(-4.41,4.42);z=u(-2.14,-1.86)
        d=u(.052,.20);rock(x,z,d,d*u(.58,.87),d*u(.36,.94),2)
    for i in range(31):
        side=rng.choice((-1.,1.))
        if i%3==0:x=side*u(3.85,4.35);z=u(-1.39,1.08)
        else:x=u(-4.07,4.15);z=u(-2.09,-1.95)
        root=at(x,z,-.022)
        scale=u(.76,1.18)
        for j in range(7):
            a=j*2.4+u(-.3,.3)
            R=v(sin(a),0,cos(a));T=v(cos(a),0,-sin(a))
            length=u(.18,.44)*scale;h=u(.10,.34)*scale
            width=u(.016,.035)*scale
            rows=[];cl=[]
            col=rgb(rng.choice(['718944','769848','627e38','87a84e','90ab58']))
            for f in (0.,.29,.61,.85,1.):
                middle=root+R*(length*f**1.48)+Y*(h*(1.43*sin(f*1.8)-.48*f**2))
                r=width*(.006+sin(pi*f)**.77)
                rows.append([middle-r*T,middle+Y*r*.43,middle+r*T])
                cl.append([col*(.45+.51*f),col*(.63+.59*f),col*(.48+.52*f)])
            plants.grid(rows,cl)
    hx,hz=HEARTH
    hy=ground(hx,hz)
    def fire(x,y,z):return v(hx+x,hy+y,hz+z)
    # Ash traces follow the previously generated terrain, not a new level pad.
    for i,(rad,col) in enumerate(((.465,'564b3c'),(.337,'635b52'))):
        rows=[];cl=[]
        a0=[(i*.21+j*tau/25,u(.87,1.10)) for j in range(25)]
        for k in (.003,.46,.8,1.):
            pts=[];cs=[]
            for a,r in a0:
                pts.append(at(hx+rad*r*k*sin(a),hz+rad*r*k*cos(a),.011+i*.008))
                cs.append(rgb(col)*u(.65,1.20))
            rows.append(pts);cl.append(cs)
        fabric.grid(rows,cl,flip=True,wrap=True)
    for i in range(9):
        a=i*tau/9+u(-.13,.13)
        if i==4:continue
        r=u(.405,.453);s=u(.068,.129)
        rock(hx+sin(a)*r,hz+cos(a)*r,s,.86*s,u(.060,.131),2,
             rng.choice(['91816a','877b6e','9c9076','898477']))
    # Uneven pair of forked uprights holding a cross branch, with worn bark.
    def branch(pts,r,color='877355',end='d0b48a'):
        tube(bark,pts,r,color,11,.069,cap_color=end)
    for side in [-1,1]:
        x=.774*side
        bottom=at(hx+x,hz,-.10)
        neck=fire(x+.009*side,.787,.007)
        branch([bottom,fire(x-.017,.19,.011*side),fire(x+.012*side,.43,-.006),
                fire(x+.006,.687,.001),neck],
               [.046,.040,.036,.039,.043],'846e4e')
        for arm in [-1,1]:
            dx=side*.012+arm*.018
            branch([neck-Y*.025,neck+v(dx,.049,arm*.062),
                    neck+v(dx*1.24,.105,arm*.084),neck+v(dx*1.37,.163+u(-.027,.024),arm*.094)],
                   [.032,.027,.022,.016],'97835e')
        p=fire(x,.415,.0);branch([p,p+v(.034*side,.05,.017),p+v(.055*side,.078,.029)],[.025,.018,.012])
    branch([fire(-.952,.832,.007),fire(-.738,.837,-.004),fire(-.373,.844,.006),
            fire(-.009,.839,.002),fire(.482,.841,-.008),fire(.773,.833,-.001),fire(.929,.835,.006)],
           [.031,.039,.044,.038,.033,.036,.026],'99835f')
    # Dark enamel billy can, rolled lip and lid. The lid ridge and two pivots
    # remain readable from normal walking eye height, including from behind.
    lathe(metal,fire(0,0,0),[(0.,.404),(.121,.405),(.135,.416),(.137,.457),(.136,.606),
            (.141,.609),(.141,.621),(.127,.627),(.126,.611),(.126,.428),(0.,.428)],'484445',32)
    lathe(metal,fire(0,0,0),[(.131,.595),(.144,.601),(.144,.646),(.142,.655),(.121,.662),(.071,.667),(0.,.667)],'666166',32)
    lathe(metal,fire(0,0,0),[(.143,.598),(.146,.6),(.146,.606),(.142,.607)],'989397',32)
    tube(metal,[fire(-.043,.662,0),fire(-.043,.694,0),fire(.043,.694,0),fire(.043,.662,0)],.0065,'282625')
    for side in [-1,1]:
        line(metal,fire(0,.568,.13*side),fire(0,.568,.157*side),.015,'9c9188',10)
    tube(metal,[fire(0,.568,-.149),fire(0,.766,-.149),fire(0,.862,-.121),
                fire(0,.889,-.089),fire(0,.89,-.023),fire(0,.906,0),fire(0,.89,.025),
                fire(0,.889,.088),fire(0,.864,.125),fire(0,.763,.149),fire(0,.568,.149)],
               .0085,'9d999d',8)
    # Interlocked charred timber and low banked embers. No static flame cards.
    for k in range(4):
        a=.157+k*1.54
        d=v(cos(a),0,sin(a));q=v(-sin(a),0,cos(a))
        center=fire(0,.080+.029*k,0)+q*(.148 if k<2 else .095)
        A=center-d*u(.305,.378);B=center+d*u(.30,.373)
        A[1]=ground(A[0],A[2])+.06+.033*k
        B[1]=ground(B[0],B[2])+.056+.029*k
        branch([A,.72*A+.28*B,center,.26*A+.74*B,B],[.054,.061,.068,.058,.059],
               rng.choice(['432f28','463b32','3e3732']),'927155')
        tube(bark,[center-d*.142,center,center+d*.143],[.064,.073,.065],'241f1a',9,.084)
        for j in range(3):
            t=u(-.85,.64);o=center+Y*(.069*cos(t))+q*.069*sin(t)
            off=u(-.082,.056);length=u(.045,.087)
            tube(coals,[o+d*(off+s*length)+q*(.005*sin(11*s+j))+Y*(.004*cos(5*s))
                        for s in [0,.31,.53,.68,1.]], [.0002,.0029,.0021,.0018,.0002],'e88742',4)
    for i in range(17):
        a=i*2.4;r=u(.045,.258);x=hx+r*sin(a);z=hz+r*cos(a)
        p=at(x,z,.046+u(.0,.022));d=v(cos(a),0,sin(a))*u(.022,.037)
        tube(coals,[p-d,p,p+d],[.009,.022,.012],'fa8135',6,.15)
    return save(output_glb,surfaces)

if __name__=='__main__':
    import sys
    print(json.dumps(build(sys.argv[1] if len(sys.argv)>1 else 'Camp.glb'),indent=2))
