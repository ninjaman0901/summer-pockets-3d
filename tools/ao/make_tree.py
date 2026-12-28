#!/usr/bin/env python3
"""Original hillside citrus and stone shelter. Standalone, metres, Y up, front +Z.
Run: python make_tree.py MeadowCitron.glb    (requires numpy and opencv-python)
No input files, no third-party artwork, no runtime scripts or billboards.
Coordinates are design choices, not claimed measurements of the reference.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['OPENCV_FOR_THREADS_NUM']='1'
import argparse, struct, json, random, hashlib
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,hypot
import cv2
import numpy as np
cv2.setNumThreads(1)

def textures():
    """Tileable mineral, bark & clustered foliar pigments made from scratch.
    Opaque RGB throughout; actual silhouette is modelled, not alpha-tested."""
    s=512
    nr=np.random.default_rng(4192136)
    y,x=np.mgrid[0:s,0:s].astype('f')/s
    def noise(w,h=None,u=x,v=y):
        if h is None: h=w
        field=nr.standard_normal((h,w),dtype='f')
        return cv2.remap(field,u*w,v*h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def smooth(x): return np.clip(x,0.,1.)
    def pal(x,c): return x[...,None]*np.array(c,dtype='f')
    def png(v):
        data=np.rint(v).clip(0,255).astype('u1')
        ok,im=cv2.imencode('.png',data[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,6])
        assert ok
        return im.tobytes()
    # Soft age stains run through both faces of the dressed stone. Light quartz
    # flecks, shadowed pits and occasional pale gold patches break the surface.
    clouds=.48*noise(4)+.37*noise(11)+.25*noise(25)+.18*noise(56)
    pores=noise(121)*.33+noise(230)*.21+nr.standard_normal((s,s),dtype='f')*.15
    tint=smooth((clouds+pores*.36-.39)*3.11)
    iron=smooth((.45*noise(13)+.2*noise(67)+.35*pores-.58)*4.5)
    pits=smooth((pores+noise(66)*.19+noise(28)*.12-.62)*8.)
    grit=smooth((-pores-.42)*7.)
    quarried=(213.-clouds*16.+pores*13.-noise(79)*4.)[...,None]*np.array([1.,.995,.978],dtype='f')
    quarried-=pal(tint,(10,12,19))+pal(iron,(30,34,50))+pal(pits,(95,91,87))
    quarried+=pal(grit,(17,17,19))+pal(np.roll(pits,2,axis=0),(25,25,22))
    mineral=png(quarried)
    # Axial bark, disturbed by broad twists, thin peeling edges, lichen islands.
    warp=x+.014*noise(6,3)+.006*noise(16,9)+.003*noise(48,29)+.0016*noise(129,99)
    streak=noise(31,5,warp,y)
    small=noise(74,15,warp,y)
    split=smooth((streak*.58+small*.42+.19*noise(171,45,warp,y)-.52)*4.2)
    grain=.27*noise(152,44,warp,y)+.12*noise(103)+.16*noise(58,23)+.18*noise(236,163)
    age=.47*noise(8,5,warp,y)+.30*noise(23,21)+.16*noise(62)+grain*.35
    lichen=smooth((age-.55)*7.2)
    ridge=np.roll(split,2,axis=1)-split
    walnut=pal(1.+.18*grain-.093*streak-.075*small-.248*split+.098*ridge,(182,164,134))
    walnut+=pal(lichen,(14,34,20))+pal(smooth((-age-.47)*6.),(-25,-20,-9))
    bark=png(walnut)
    # An interwoven underlayer of painted folded leaves. Both large and small
    # leaves wrap across tile boundaries, preserving a canopy close to the eye.
    pr=random.Random(3858);r=pr.uniform
    painted=np.zeros((s,s,3),dtype='u1');painted[:]=(119,149,173)
    def halves(lx,ly,a,length,width,f):
        dx,dy=cos(a)*length,sin(a)*length
        sx,sy=-sin(a)*width,cos(a)*width
        p=(lx,ly);q=(lx+dx,ly+dy)
        points=[p,(lx+.36*dx-sx,ly+.36*dy-sy),(lx+.67*dx-.8*sx,ly+.67*dy-.8*sy),
            q,(lx+.65*dx+.78*sx,ly+.65*dy+.78*sy),(lx+.32*dx+sx,ly+.32*dy+sy)]
        p0=np.rint(points).astype('i4')
        stride=[(0,0)]
        if min(p0[:,0])<0: stride.append((s,0))
        if max(p0[:,0])>=s: stride.append((-s,0))
        if min(p0[:,1])<0: stride+=[(a,s) for a,b in stride]
        if max(p0[:,1])>=s: stride+=[(a,-s) for a,b in stride]
        warm=r(-.15,.16)
        hi=(min(255,round(224*f*(1.+warm))),min(255,round(238*f)),min(255,round(210*f*(1.-warm))))
        lo=tuple(int(c*r(.77,.9)) for c in hi)
        for a,b in stride:
            p1=p0+np.array([a,b],dtype='i4')
            cv2.fillConvexPoly(painted,p1,lo,cv2.LINE_AA)
            cv2.fillConvexPoly(painted,p1[:4],hi,cv2.LINE_AA)
    for j in range(690):
        a=r(0,tau);lx=r(0,s);ly=r(0,s);dz=r(.81,1.27)
        for k in range(6):
            angle=a+(-1 if k%2 else 1)*r(.3,1.25)
            length=r(17,36)*dz
            halves(lx+cos(a)*k*5,ly+sin(a)*k*5,angle,length,length*r(.17,.255),r(.74,1.095))
    wash=.092*noise(7)+.068*noise(14)+.032*noise(66)
    leaves=png(painted*(1.+wash[...,None]))
    return [bark,leaves,mineral]

P=lambda *x:np.array(x,dtype=float)
X,Y,Z=P(1,0,0),P(0,1,0),P(0,0,1)
def unit(v):
    m=sqrt(float(v@v))
    return v/m if m>1.e-9 else Y.copy()
def cross(a,b): return P(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dir2(a):return P(cos(a),0,sin(a))
def clamp(a):return max(0.,min(1.,a))
def mix(a,b,t):return a+(b-a)*clamp(t)
def arc4(path,steps):
    res=[path[0]]
    for j in range(len(path)-1):
        a,b,c,d=path[max(0,j-1)],path[j],path[j+1],path[min(len(path)-1,j+2)]
        for i in range(1,steps+1):
            t=i/steps
            res.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))))
    return res

class Part:
    def __init__(self,label,mat):
        self.name,self.mat=label,mat
        self.points=[];self.n=[];self.rgb=[];self.uv=[];self.i=[]
    def put(self,p,n,c,uv=(0,0)):
        k=len(self.points)
        self.points.append(tuple(p));self.n.append(tuple(n));self.rgb.append(tuple(c))
        if self.mat<3:self.uv.append(tuple(uv))
        return k
    def tri(self,a,b,c): self.i.append((a,b,c))
    def quad(self,a,b,c,d):self.i.extend(((a,b,c),(a,c,d)))
    def join(self,lower,upper,close=True):
        n=len(lower)
        for i in range(n if close else n-1):
            j=(i+1)%n;self.quad(lower[i],lower[j],upper[j],upper[i])

class Tree:
    def __init__(self):
        self.parts=[]
        def new(name,mat):
            a=Part(name,mat);self.parts.append(a);return a
        self.wood=new('OldFork',0);self.crown=new('CitronCrown',1)
        self.sprays=new('CitronSprays',3);self.bush=new('RootGarden',1)
        self.herb=new('RootShoots',3);self.shelter=new('StoneAlcove',2)
        self.stones=new('ThreeStones',2);self.col=new('CitronSolids-colonly',4)
        self.blobs=[];self.souls=[];self.tipcount=0
        self.rng=random.Random(490373);self.r=self.rng.uniform
        self.arms()
        # Draw spent twigs back into their supporting crown before budding.
        def train(v):
            x,y,z=v
            k=max(0.,y-5.23)
            return x*(1.-.035*k),y-.352*k,z*(1.-.042*k)
        # Inverse-transpose the normals through this nonuniform growth field.
        for i,((x,y,z),(nx,ny,nz)) in enumerate(zip(self.wood.points,self.wood.n)):
            if y<=5.23:continue
            nx/=1.-.035*(y-5.23)
            nz/=1.-.042*(y-5.23)
            self.wood.n[i]=tuple(unit(P(nx,(ny+.035*x*nx+.042*z*nz)/.648,nz)))
        self.wood.points=[train(p) for p in self.wood.points]
        self.forest()
        self.altar()
    def stem(self,path,segments=10,steps=1,rough=1.,collision=False):
        """Tapered flutes follow a transported branch frame. UV grain follows the wood."""
        m=self.col if collision else self.wood
        p=arc4([P(*q) for q in path],steps)
        roll=self.r(-pi,pi);prev=dir2(roll)
        phase=self.r(.0,tau);u0,v0=self.r(0.,1.),self.r(0.,1.)
        start=p[0][3];tiles=max(1,round(4*start));length=0
        for j,q in enumerate(p):
            mid=q[:3];rad=q[3];assert rad>0
            delta=p[min(j+1,len(p)-1)]-p[max(0,j-1)]
            aim=unit(delta[:3])
            if abs(aim@prev)>.984:prev=Y if abs(aim[1])<.9 else Z
            v=unit(cross(aim,prev));u=cross(v,aim);prev=u
            if j:
                dif=mid-p[j-1][:3];length+=sqrt(dif@dif)
            taper=-delta[3]/sqrt(delta[:3]@delta[:3])
            ring=[]
            for k in range(segments+1):
                angle=tau*k/segments
                tone=(angle+phase)*5+.55*length
                ripple=rough*(.056*cos(tone)+.045*sin(angle*3-.32*length)+.036*sin(8*angle+length+phase))
                ray=u*cos(angle)+v*sin(angle);n=unit(ray+aim*taper)
                pos=mid+ray*rad*(1.+ripple)
                shade=(.631+.17*ray[1]+.88*ripple+.092*sin(angle*3.0+phase))*(.55+.45*clamp((pos[1]+.15)/1.55))
                c=P(.78,.77,.76)*shade
                uv=(u0+tiles*k/segments,v0+length/(.94+min(.92,start*1.7)))
                ring.append(m.put(pos,n,c,uv))
            if j:m.join(old,ring,False)
            elif collision:
                root=m.put(mid,-aim,P(.1,.1,.1))
                for k in range(segments):m.tri(root,ring[k+1],ring[k])
            old=ring
        # Separate twig end-grain from the longitudinal bark so each capped
        # shoot retains its own flat normal and a noncollapsed UV chart.
        cap=[]
        for k in range(segments):
            a=tau*k/segments
            cap.append(m.put(m.points[ring[k]],aim,c,(u0+.14*cos(a),v0+.14*sin(a))))
        center=m.put(mid,aim,c,(u0,v0))
        for k in range(segments):m.tri(center,cap[k],cap[(k+1)%segments])
    def arms(self):
        # Two diverging leaders, a smaller rear leader and staggered crooked
        # branches. The two main forks stay readable from the +Z approach.
        left=[(0,-.35,0,.58),(-.02,.19,.01,.486),(.011,.92,-.004,.348),(.04,1.48,.0,.306),
              (.017,1.96,.04,.297),(-.14,2.35,.093,.239),(-.342,2.69,.107,.20),
              (-.53,3.24,.06,.165),(-.63,3.63,.044,.15),(-1.07,4.44,-.13,.122),
              (-1.59,5.06,-.33,.089),(-1.93,5.71,-.12,.047),(-2.24,6.46,.02,.022)]
        self.stem(left,26,4)
        self.stem([(0,-.35,0,.58),(-.01,.27,.01,.464),(.04,1.46,.0,.309),(.017,1.945,.039,.299),(-.06,2.24,.08,.224)],14,1,0,True)
        right=[(.035,1.76,-.04,.231),(.176,2.19,-.07,.225),(.412,2.65,-.17,.182),(.516,2.94,-.195,.162),
               (.87,3.57,-.215,.145),(1.2,4.07,.03,.112),(1.62,4.77,.03,.092),(1.84,5.41,.35,.069),
               (1.89,5.92,.64,.045),(2.14,6.59,.94,.021)]
        self.stem(right,21,4)
        back=[(-.185,2.545,.06,.125),(-.212,2.92,-.26,.12),(-.24,3.32,-.43,.105),
              (-.171,3.75,-.76,.10),(-.32,4.54,-1.12,.081),(-.137,5.08,-1.61,.06),
              (-.287,5.82,-1.79,.031),(-.27,6.44,-2.01,.014)]
        self.stem(back,15,3)
        # A forked limb's sweep and final bearing are specified independently.
        limbs=[
          (left[7],(-1.12,3.76,.43),(-2.04,4.14,.88),(-3.69,5.02,1.26)),
          (left[8],(-1.12,4.26,-.59),(-1.67,4.57,-1.26),(-2.53,5.09,-2.57)),
          (left[9],(-1.06,5.14,.35),(-1.38,5.69,1.22),(-1.52,6.95,2.15)),
          (left[9],(-.79,5.37,-.06),(-.9,6.36,-.37),(-.73,7.69,-.53)),
          (left[10],(-2.25,5.44,-.33),(-2.83,5.73,-.58),(-3.42,6.45,-.96)),
          (left[7],(-.557,3.93,.67),(-.76,4.23,1.75),(-1.1,4.9,3.23)),
          (right[3],(.71,3.46,-.89),(1.55,3.95,-1.68),(2.55,5.15,-2.3)),
          (right[4],(1.612,3.88,-.39),(2.39,4.08,-.54),(3.64,4.77,-.65)),
          (right[5],(1.06,4.68,.93),(1.27,4.92,1.94),(1.69,5.5,3.17)),
          (right[5],(1.18,4.98,-.32),(1.32,5.99,-1.02),(1.71,7.2,-1.92)),
          (right[6],(2.57,5.15,.71),(2.72,5.53,.78),(3.43,6.06,1.34)),
          (right[7],(1.58,6.08,.42),(1.01,6.83,.49),(.8,7.66,.76)),
          (back[3],(-.51,4.23,-1.63),(-1.05,4.55,-2.17),(-1.12,5.3,-3.25)),
          (back[4],(.18,4.84,-1.83),(.79,5.43,-2.51),(1.19,6.13,-3.27)),
          (left[9],(-1.77,4.7,.41),(-2.48,4.85,1.31),(-2.52,5.33,2.27)),
        ]
        r=self.r
        for a,b,c,d in limbs:
            p,q,t,w=[P(*v[:3]) for v in (a,b,c,d)]
            def crooked(h,j):return (h+j)*.5+dir2(r(0,tau))*r(.08,.16)+Y*r(-.12,.091)
            path=[p,crooked(p,q),q,crooked(q,t),t,crooked(t,w),w]
            self.stem([(*m,h) for m,h in zip(path,(.094,.084,.074,.06,.043,.027,.009))],10,2)
            for i in range(2,6):
                o=path[i]
                delta=unit(path[i+1]-path[i]);side=unit(cross(delta,Y))*(1 if i%2 else -1)
                outer=o+side*r(.55,.99)+delta*r(.3,.68)+Y*r(.22,.69)
                link=crooked(o,outer)
                self.stem([(*o,.037),(*link,.023),(*outer,.007)],6,2)
                for j in (-1,1):
                    end=outer+side*r(.1,.36)+delta*j*r(.17,.53)+Y*r(.19,.52)
                    self.stem([(*link,.014),(*crooked(link,end),.011),(*end,.004)],5,1)
        # Ten spreading root flares are revealed where the herbs thin out.
        for j in range(10):
            v=dir2(.632*j+r(-.11,.12));s=cross(v,Y)
            self.stem([(*(v*.235+Y*r(.4,.72)),.166),(*(v*.49+Y*.13),.137),
                       (*(v*.79+s*r(-.07,.15)+Y*.062),.097),(*(v*r(1.05,1.48)+s*r(-.16,.2)-Y*.056),.029)],10,3)

    def forest(self):
        # Low, middle, shoulder and crown layers interleave; not a sphere with
        # branches glued to its underside. Independent lobes leave glimpses of sky.
        self.rng.seed(81517);r=self.r
        def add(center,scale,bright,herb=False,level=1):
            size=scale if herb else scale*P(.827,.784,.831)
            self.blobs.append((center,size,bright,herb,level))
        layers=[
            (5,1.17,4.48,.77,.75,.1),
            (15,2.72,4.54,1.02,.783,1.82),
            (17,3.20,5.45,1.02,.87,.33),
            (14,2.69,6.48,1.08,.911,.15),
            (9,1.63,7.46,1.02,.83,1.52),
            (3,.48,7.82,.84,.74,1.18)]
        for j,(count,rad,height,w,h,phase) in enumerate(layers):
            for i in range(count):
                a=tau*(i+r(-.163,.163))/count+phase
                v=dir2(a);d=cross(v,Y)
                reach=rad+.15*cos(3*a+.4)+.14*cos(4*a+j)+r(-.137,.137)
                p=v*reach+Y*(height+.178*sin(3*a+.5)+r(-.174,.192))
                p[2]*=.884
                p[0]-=.21*cos(j*.7)
                p[1]+=.075*sin(5*a-.28*j)
                size=P(w*r(.87,1.08),h*r(.88,1.19),w*r(.84,1.09))
                contrast=r(.79,1.09)
                add(p,size,contrast,False,2)
                for k in range(2+(i+j)%3):
                    angle=r(-1.17,1.17);lift=r(-.81,.66)
                    ray=unit(v*cos(angle)+d*sin(angle)+Y*lift)
                    q=p+size*ray*r(.67,1.156)
                    scale=size*P(r(.41,.75),r(.45,.79),r(.41,.78))
                    add(q,scale,contrast*r(.84,1.13))
        # A bank of new, yellow-green growth rises behind the stone. Four
        # separate skirts are staggered so the foot reads as a soft low mound.
        add(P(-.03,.84,.34),P(.76,.978,.92),1.09,True,2)
        for count,rx,rz,cy,sx,sy in [(8,.66,.64,.76,.7,.824),(13,1.19,1.08,.53,.655,.735),
                                       (19,1.74,1.48,.29,.486,.474),(21,2.24,1.89,.055,.374,.265)]:
            for j in range(count):
                a=tau*(j+r(-.22,.22))/count
                base=P(rx*cos(a),cy,.29+rz*sin(a))
                base+=P(r(-.108,.108),r(-.071,.078),r(-.106,.106))
                if abs(base[0])<.93 and base[2]>1.38:continue
                size=P(sx*r(.89,1.28),sy*r(.85,1.2),sx*r(.85,1.13))
                if abs(base[0])<.92:size[2]=min(size[2],1.98-base[2]-.09)
                add(base,size,r(.8,1.16),True,1+(cy>.6))
        for sign in [-1,1]:
            for k in range(6):
                side=r(.99,1.21)
                p=P(sign*side,.13+.103*k,1.93-.102*k)
                add(p,P(r(.235,.413),.326,r(.276,.43)),r(.93,1.15),True)
        # Test neighboring lobes in one batch; buried shoots are omitted and
        # near-overlaps shaded. This keeps the actual geometry budget compact.
        centers=np.array([b[0] for b in self.blobs]);sizes=np.array([b[1] for b in self.blobs])
        for i,(center,size,bright,herb,level) in enumerate(self.blobs):
            mesh=self.bush if herb else self.crown
            n=10 if level==2 else 8
            loops=5 if level==2 else 3
            count=37 if level==2 else (31 if herb else 22)
            phase=r(0,tau)
            turns=r(-.29,.29);lean=r(-.128,.103)
            def place(a,t):
                # Dented eaves with a shallow flutter, compressed underneath.
                h=sin(t);w=cos(t)
                a+=h*turns+phase
                ripple=1.+(.104*cos(a*3-1.4*h)+.099*cos(a*5+.7*h+phase)+.062*cos(a*7+h*3))*w
                x=cos(a)*w*ripple+h*lean
                z=-sin(a)*w*ripple
                y=h+.14*sin(4*a+h+phase)*w+.092*sin(3*a-2*h)*w
                return center+P(x,y,z)*size,unit(P(x,h,z)/size)
            # Keep ambient occlusion local to immediate neighbors.
            skip=(np.abs(centers-center)>(size*1.26+sizes*1.22)).any(axis=1);skip[i]=True
            c=centers[~skip];s=sizes[~skip]
            def exposed(pos):
                dist=(((np.array(pos)[:,None,:]-c)/s)**2).sum(axis=2)
                return np.sqrt(dist.min(axis=1,initial=10.))
            def pigmentation(p,face,edge):
                if herb:
                    tint=mix(P(.022,.162,.038),P(.335,.783,.123),.488*p[1]+.293*face[1])
                else:
                    strength=.094+(p[1]-3.51)*.156+.179*face[1]+.061*cos(2.4*p[0]+.41*p[2])
                    tint=mix(P(.018,.120,.058),P(.407,.873,.148),strength)
                return tint*bright*(.42+.56*clamp((edge-.64)/.66))
            pos=[];normal=[];tex=[];rows=[]
            u0=r(0,1);v0=r(0,1)
            # Separate hemispheres meet along an equatorial ring. Azimuthal
            # mapping has finite area at the poles, even close up underneath.
            tx=(.9 if herb else .66)*size[0];ty=(.9 if herb else .66)*size[2]
            for j in range(loops+2):
                t=pi*(j/(loops+1)-.5)
                idx=[]
                for k in range(1 if j==0 or j==loops+1 else n+1):
                    a=k*tau/n
                    pt,n0=place(a,t)
                    idx.append(len(mesh.points)+len(pos))
                    pos.append(pt);normal.append(n0)
                    span=pi*.5-abs(t)
                    tex.append((u0+tx*span*cos(a+phase),v0+ty*span*sin(a+phase)))
                rows.append(idx)
            for pt,n0,uv,edge in zip(pos,normal,tex,exposed(pos)):
                shade=pigmentation(pt,n0,edge)*r(.89,1.13)
                # Canopy normals lean out and up to avoid plastic ball shading.
                normal0=unit(n0*.71+unit(pt-P(0,.3 if herb else 5.27,0))*.23+Y*.28)
                mesh.put(pt,normal0,shade,uv)
            for j in range(1,loops):
                mesh.join(rows[j],rows[j+1],False)
            for k in range(n):
                mesh.tri(rows[0][0],rows[1][k+1],rows[1][k])
                mesh.tri(rows[-2][k],rows[-2][k+1],rows[-1][0])
            sprays=[]
            # Recover the polygon point below each requested growth direction,
            # so shoots begin inside a real face, not a smooth proxy ellipsoid.
            def seat(a,t):
                col=(a%tau)*n/tau
                left=int(col);u=col-left
                band=(t/pi+.5)*(loops+1)
                j=min(loops,int(band));h=band-j
                A=rows[j];B=rows[j+1]
                def at(r,k):return pos[r[k if len(r)>1 else 0]-rows[0][0]]
                p,q,r0,s=at(A,left),at(A,left+1),at(B,left+1),at(B,left)
                if j==0:return p*(1.-h)+(s*(1.-u)+r0*u)*h
                if j==loops:return (p*(1.-u)+q*u)*(1.-h)+r0*h
                return (p*(1.-u)+q*(u-h)+r0*h) if u>h else (p*(1.-h)+r0*u+s*(h-u))
            for j in range(count):
                h=2*(j+r(.1,.9))/count-1
                t=np.arcsin(h)
                a=j*2.39996+r(-.33,.33)
                _,f=place(a,t);p=seat(a,t)
                sprays.append((p,f))
            for (p,f),edge in zip(sprays,exposed([p for p,n in sprays])):
                if edge<.78 or p[1]<.002:continue
                if herb and (abs(p[0])<.76 and p[2]>1.83):continue
                shade=pigmentation(p,f,edge)
                anchor=mix(p,center,.023)
                # Seat the sprig below the polygon and grow through the outline.
                self.shoot(self.herb if herb else self.sprays,anchor,
                           f+Y*(.72 if herb else .36)+dir2(r(0,tau))*.42,
                           r(.108,.186) if herb else r(.169,.258),shade*(1.21 if herb else 1.08),f,
                           7 if herb else 8)
    def shoot(self,m,p,forward,size,hue,external,n=7):
        r=self.r;f=unit(forward)
        d=unit(cross(f,Y if abs(f[1])<.977 else X))
        g=cross(d,f);spin=r(-pi,pi)
        plane=unit(Y*.76+external*.57+f*.37)
        old=p
        # A fine connecting rachis, followed by alternately folded blades.
        tip=p+f*(size*.967)
        start=len(m.points)
        lateral=d*size*.021
        for q in [old-lateral,old+lateral,tip+lateral*.42,tip-lateral*.42]:
            m.put(q,plane,hue*.63)
        m.quad(start,start+1,start+2,start+3)
        for j in range(n):
            self.tipcount+=1
            t=(j+.5)/n
            a=spin+2.4*j
            side=d*cos(a)+g*sin(a)
            theta=r(.59,1.13)*(1.14-.53*t) if j<n-1 else .08
            stem=p+f*(size*(.03+.974*t))
            length=size*r(.73,1.088)*(1.-.19*t)
            v=unit(f*cos(theta)+side*sin(theta)+Y*r(-.23,.206))
            w=unit(cross(v,plane));s=cross(w,v)
            turn=r(-.63,.63)
            w=unit(w*cos(turn)+s*sin(turn))
            normal=unit(cross(w,v)*.41+plane*.83)
            W=w*(length*r(.178,.267))
            finish=stem+v*length-Y*length*(.083+.09*t)
            mid=stem+v*(length*.415)
            c=hue*(.43+.66*t)*r(.64,1.47)
            base=len(m.points)
            m.put(stem,normal,c*.56)
            m.put(mid+W+v*(length*.078),unit(normal+w*.49),c*.82)
            m.put(finish,normal,c*1.38)
            m.put(mid-W,unit(normal-w*.44),c*1.082)
            if (m is self.herb and j%2) or (m is self.sprays and j==n-1):
                m.put(mid+normal*length*.079,normal,c*1.19)
                m.tri(base,base+1,base+4);m.tri(base+1,base+2,base+4)
                m.tri(base+2,base+3,base+4);m.tri(base+3,base,base+4)
            else:m.quad(base,base+1,base+2,base+3)
    def herbs(self,front):
        # At arm's length the two small plants deserve individually modelled
        # blades: bent midribs, five transverse folds and an arched stem.
        m=self.herb;r=self.r
        def plant(x,z,lean,reach,phase):
            base=P(x,.133,front+z)
            def on(t):return base+reach*(t*Y+lean*t*t*X+Z*(.095*t+.28*t*(1.-t)))
            color=P(.071,.232,.029)
            for k in range(5):
                t=k/4;v=on(t);start=len(m.points)
                for i in range(5):
                    ray=dir2(-i*tau/5)
                    m.put(v+ray*(.0038-.0018*t),ray,color*(1.+.64*t))
                if k:
                    for j in range(5):
                        i=start+j;ii=start+(j+1)%5
                        m.quad(i-5,ii-5,ii,i)
            for j in range(8):
                self.tipcount+=1
                t=.22+.78*j/7
                o=on(t);a=phase+j*2.398+r(-.21,.21)
                f=dir2(a);side=cross(f,Y)
                length=r(.068,.106)*(.69+.27*(reach/.167))
                width=length*r(.18,.30)
                lift=r(-.06,.21)+.28*t
                arc=r(.201,.324)
                shade=mix(P(.026,.172,.032),P(.279,.648,.065),t)*r(.67,1.13)
                root=m.put(o,Y,shade*.46)
                for k in range(1,6):
                    u=k/6
                    axis=o+length*(f*u+Y*(u*lift+4*arc*u*(1.-u)))
                    fw=unit(f+Y*(lift+4*arc*(1.-2*u)))
                    normal=unit(cross(side,fw))
                    half=width*sin(u*pi)**.76
                    ids=[]
                    for q in (-1,0,1):
                        pt=axis+side*(q*half)-Y*(.197*half*abs(q))
                        pigment=shade*(1.29 if q==0 else (.69 if q<0 else .955))*(.69+.35*u)
                        ids.append(m.put(pt,unit(normal+side*(q*.36)),pigment))
                    if k==1:
                        m.tri(root,ids[1],ids[0]);m.tri(root,ids[2],ids[1])
                    else:m.join(old,ids,False)
                    old=ids
                tip=m.put(o+(f+Y*lift)*length,unit(Y+f),shade*.92)
                m.tri(old[0],old[1],tip);m.tri(old[1],old[2],tip)
        for p in [(-.355,.391,-.14,.136,.5),(-.316,.418,.34,.08,.05),
                  (.326,.413,-.28,.192,1.121),(.377,.445,.23,.133,.13),
                  (.289,.452,-.36,.082,2.4),(.437,.423,.43,.093,4.81)]:
            plant(*p)
    def altar(self):
        """One low sunken plinth, two squat uprights, broad weathered lintel.
        Three single-piece, unevenly dressed standing stones. No extrapolated
        faces, clothing, markings, lanterns or flower vases."""
        self.rng.seed(183191)
        r=self.r; front=2.15
        def rock(label,mid,span,fillet,level,tint):
            m=self.shelter
            o=P(*mid)+Z*front
            dims=P(*span);half=dims*.5
            steps=np.maximum(4,np.ceil(dims/(level*1.29)).astype(int))
            seed=r(0,tau)
            # Round a hewn six-sided block before sculpting off-centre chips.
            # Neighboring patches sample exactly the same surface at their seam.
            def sculpt(p):
                bound=half-fillet
                inside=np.clip(p,-bound,bound)
                rim=p-inside
                n=rim/np.linalg.norm(rim,axis=-1,keepdims=True)
                rim=inside+n*fillet
                x,y,z=rim.transpose(2,0,1)
                q=np.sin(x*9.11+y*5.18-z*7.6+seed)*np.cos(3.25*x-7.4*y+z*4.42-seed)
                t=np.sin(23*x+14*y+17.2*z+seed)*np.sin(25*z-34.2*y+3.1*x-seed)
                b=np.cos(-44*x+57*y+31.3*z+seed)
                chip=np.sin(63*x+18*y+39*z+seed)*np.sin(19*x-51*y+17*z)
                amount=(q*.212+t*.139+chip*.086-.196*np.clip(.5-b,0,1)*np.clip(t+.2,0,1))*fillet
                qx,qy,qz=rim.transpose(2,0,1)
                if label=='cap':
                    # The underside droops over the open recess; the end arrises
                    # are broken, rather than an architectural ornamental arch.
                    qy-=.079*np.clip(1.-(qx/.604)**2,0.,1.)**1.35*np.clip(.54-y/dims[1],0,1)
                    qy+=.008*np.sin(x*6+z*2)+.019*(x+.2)
                    qx+=.009*np.sin(6.4*z+4*y)
                    qz+=.015*np.sin(7.82*x+8*y)-.007*np.clip(.7-b,0,1)
                if label in ('east','west'):
                    sign=1 if label=='east' else -1
                    qx-=sign*(y*.034+.014*np.sin(11*y+seed))
                    qz+=.014*np.sin(9*y+3*x+seed)
                if label=='foot':
                    qz-=.1*np.clip(abs(qx)-.435,0,1)**2/.2
                    qx+=.01*np.cos(12*z+4*y)
                return o+rim+n*amount[...,None]
            for axis in range(3):
                u,v=(axis+1)%3,(axis+2)%3
                for sign in [-1,1]:
                    a,b=steps[u],steps[v]
                    w,h=np.meshgrid(np.linspace(-1.,1.,a+1)*sign,np.linspace(-1.,1.,b+1))
                    pts=np.zeros((*w.shape,3))
                    pts[:,:,axis]=sign*half[axis];pts[:,:,u]=w*half[u];pts[:,:,v]=h*half[v]
                    pos=sculpt(pts)
                    dv,du=np.gradient(pos,axis=(0,1))
                    norms=np.cross(du,dv)
                    norms/=np.linalg.norm(norms,axis=-1,keepdims=True)
                    # Keep the dark recess readable in daylight. Interior
                    # scatter and edge wear are model-space, not a light source.
                    first=len(m.points)
                    for pp,nn in zip(pos.reshape(-1,3),norms.reshape(-1,3)):
                        x,y,z=pp;dz=z-front
                        g=.5+.24*sin(11*x+4*y+seed)+.15*cos(19*z+7*y)+.1*cos(82*x-50*z+39*y)
                        shadow=.82+.155*nn[1]+.12*g
                        if label in ('east','west'):
                            shadow*=.26+.74*clamp((dz-.089)*4.2+(abs(x)-.47)*4.8+.23)
                            shadow*=.4+.6*clamp(1.1-abs(nn[0])*.95+abs(x)*.3)
                            shadow*=.36+.64*clamp(min(.982-y,y-.107)*8.9)
                        elif label=='inside':shadow*=.51+.31*clamp(1.13-abs(y-.51)*2.66-abs(x)*.87)
                        elif label=='step':
                            shadow*=.43+.59*clamp((dz-.011)*3.61)
                            for sx in [-.212,0,.208]:
                                shadow*=.29+.71*clamp((hypot(x-sx,dz-.167)-.019)*8.24)
                        elif label=='foot':
                            shadow*=.29+.84*clamp((y+.022)*7.1)
                            shadow*=.33+.67*clamp(max(abs(x)-.612,dz-.308)*6.15+.11)
                            for sx in [-.338,.346]:
                                shadow*=.35+.65*clamp((hypot(x-sx,dz-.41)-.019)*8.63)
                        elif label=='cap':
                            shadow*=.42+.63*clamp((y-.868)*6.4)
                            shadow*=.36+.64*clamp(.98+nn[1])
                        elif label=='ledge':shadow*=.96+.13*nn[1]
                        c=P(*tint)*shadow*P(1.157,1.005,.887)
                        moss=clamp(4.5*(g-.66))*(.06+.19*clamp(1.25-y*1.22))
                        c*=P(1.-.69*moss,1.-.11*moss,1.-.93*moss)
                        uv=(pp[u]*1.23+.317*seed,pp[v]*1.23+.617*seed)
                        m.put(pp,nn,c,uv)
                    for j in range(b):
                        for k in range(a):
                            i=first+j*(a+1)+k
                            m.quad(i,i+1,i+a+2,i+a+1)
        rock('foot',(0,-.049,.124),(1.838,.396,1.052),.052,.044,(.91,.933,.925))
        rock('inside',(0,.595,-.218),(.956,.918,.178),.028,.061,(.19,.199,.178))
        rock('step',(0,.212,.107),(.967,.170,.536),.022,.034,(.777,.815,.816))
        rock('ledge',(.022,.181,.432),(.304,.079,.151),.018,.024,(.95,.972,.952))
        rock('east',(.520,.549,.044),(.277,.862,.602),.037,.037,(.941,.94,.906))
        rock('west',(-.521,.544,.041),(.258,.847,.588),.036,.036,(.899,.924,.919))
        rock('cap',(-.009,1.076,.022),(1.374,.268,.779),.044,.034,(.973,.967,.965))
        # Three irregular standing stones with different contours. Their worn
        # tops, tapers and lean are deliberately not three scaled duplicates.
        def upright(x,z,profile,seed):
            m=self.stones
            n=13;lift=.294
            mid=P(x,lift,z+front)
            old=[];start=len(m.points);offset=r(0,tau)
            for j,(y,dx,w) in enumerate(profile):
                idx=[]
                for i in range(n+1):
                    a=tau*i/n+offset
                    crag=.98+.083*cos(3*a+.21*y+seed)+.114*cos(5*a+6*y+seed*.2)+.059*sin(6*a-9*y+seed)
                    edge=P(cos(a)*crag,0,-sin(a)*crag)
                    py=y+.0057*sin(3*a+2*y+seed)*(.0 if j==0 else 1.)
                    p=mid+P(dx,py,.008*sin(seed+y*11))+edge*P(w,0,w*.838)
                    k0=max(0,j-1);k1=min(len(profile)-1,j+1)
                    oldw=profile[k0][2];neww=profile[k1][2]
                    slope=(oldw-neww)/(profile[k1][0]-profile[k0][0])
                    nrm=unit(edge+Y*slope+dir2(a*4+seed)*.21)
                    light=(.164+.534*clamp(y*17.2)+.168*nrm[1]+.143*cos(7*a+seed))*r(.615,1.167)
                    color=P(.849,.851,.855)*light
                    idx.append(m.put(p,nrm,color,(i/n+.1*seed,py*2.042+.2*seed)))
                if j:m.join(old,idx,False)
                old=idx
            sole=m.put(mid-Y*.008,-Y,P(.119,.117,.115),(.5+.1*seed,.2*seed-.025))
            y,dx,w=profile[-1]
            top=m.put(mid+P(dx,y+.004,.008*sin(seed+y*11)),Y,P(.577,.568,.545),(.5+.1*seed,.2*seed+y*2.042))
            for j in range(n):
                m.tri(sole,start+j+1,start+j)
                m.tri(top,old[j],old[j+1])
            self.souls.append([start,len(m.points)])
        upright(-.212,.160,[(-.008,0,.053),(.018,-.003,.061),(.078,0,.052),(.132,.004,.058),
                     (.191,-.008,.054),(.225,-.011,.049),(.272,-.005,.033),(.293,.004,.023),(.299,.015,.008)],.71)
        upright(-.003,.174,[(-.009,.004,.054),(.027,.003,.057),(.074,-.012,.071),(.113,-.022,.076),
                    (.164,-.009,.069),(.222,.011,.064),(.275,.024,.052),(.295,.027,.03),(.304,.016,.013)],2.832)
        upright(.208,.165,[(-.008,.003,.067),(.033,.007,.065),(.087,.005,.059),(.118,.004,.058),
                    (.191,-.006,.05),(.231,-.007,.056),(.259,-.001,.043),(.277,-.011,.023),(.282,-.014,.012)],4.351)
        self.herbs(front)
        # A single low-cost collision group. Only trunk, plinth and low shelter
        # block the player. The interior of the niche is too low to enter.
        def box(mid,dims):
            m=self.col;start=len(m.points)
            for i in range(8):
                s=P(1 if i&1 else -1,1 if i&2 else -1,1 if i&4 else -1)
                p=P(*mid)+Z*front+s*P(*dims)*.5
                m.put(p,unit(s),P(.1,.1,.1))
            for face in ((0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3)):
                m.quad(*(start+i for i in face))
        box((0,-.041,.113),(1.799,.37,1.011))
        box((0,.537,.028),(1.302,.818,.626))
        box((-.006,1.071,.025),(1.33,.252,.751))

    def write(self,path):
        doc=dict(asset=dict(version='2.0',generator='Meadow citrus / original summer hillside study M'),
                 scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],
                 textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
        blob=bytearray()
        def buf(data,target=None):
            v=dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
            if target:v['target']=target
            blob.extend(data);blob.extend(bytes(-len(blob)%4))
            doc['bufferViews'].append(v)
            return len(doc['bufferViews'])-1
        def acc(ar,typ,dtype='<f4',bounds=False,norm=False):
            a=np.ascontiguousarray(ar,dtype=dtype)
            assert np.isfinite(a).all()
            d=dict(bufferView=buf(a.tobytes(),34963 if typ=='SCALAR' else 34962),type=typ,
                   componentType={'<f4':5126,'u1':5121,'<u2':5123,'<u4':5125}[dtype],count=len(a))
            if norm:d.update(normalized=True)
            if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            doc['accessors'].append(d)
            return len(doc['accessors'])-1
        names=['WeatheredBark','SummerLeafwork','FineGranite','FreshGrowth','Collision']
        for i,im in enumerate(textures()):
            doc['images'].append(dict(name='Citron'+names[i],mimeType='image/png',bufferView=buf(im)))
            doc['textures'].append(dict(source=i,sampler=0))
        for i,name in enumerate(names):
            props=dict(metallicFactor=0.,roughnessFactor=[.949,.885,.966,.81,1.][i])
            if i<3:props['baseColorTexture']=dict(index=i)
            doc['materials'].append(dict(name='Citron'+name,pbrMetallicRoughness=props,doubleSided=(i==3),alphaMode='OPAQUE'))
        for m in self.parts:
            p=np.asarray(m.points,dtype='<f4');n=np.asarray(m.n,dtype='<f4')
            rgba=np.column_stack([np.asarray(m.rgb),np.ones(len(p))])
            tri=np.asarray(m.i)
            assert tri.min()==0 and tri.max()<len(p) and (abs(np.linalg.norm(n,axis=1)-1)<1.e-4).all()
            a,b,c=[p[tri[:,j]] for j in range(3)]
            fn=np.cross(b-a,c-a)
            area=np.linalg.norm(fn,axis=1)
            # Shoots are thin two-sided geometry. Face their outer winding
            # consistently with the prescribed soft lighting normal.
            if m.mat==3:
                reverse=(fn*n[tri].mean(1)).sum(1)<0
                tri[reverse]=tri[reverse,::-1]
            assert area.min()>1.e-10,(m.name,area.min())
            attr={'POSITION':acc(p,'VEC3',bounds=True),'NORMAL':acc(n,'VEC3'),
                  'COLOR_0':acc((rgba*255.).round().clip(0,255),'VEC4','u1',norm=True)}
            if m.uv:attr['TEXCOORD_0']=acc(m.uv,'VEC2')
            ids=acc(tri.ravel(),'SCALAR','<u2' if len(p)<65535 else '<u4')
            pr=dict(mode=4,attributes=attr,material=m.mat,indices=ids)
            doc['scenes'][0]['nodes'].append(len(doc['nodes']))
            doc['nodes'].append(dict(name=m.name,mesh=len(doc['meshes'])))
            doc['meshes'].append(dict(name=m.name,primitives=[pr]))
            print('%-24s %6d triangles'%(m.name,len(tri)),p.min(0).round(3),p.max(0).round(3))
        doc['buffers']=[dict(byteLength=len(blob))]
        meta=json.dumps(doc,separators=(',',':'),allow_nan=False).encode('utf8');meta+=b' '*(-len(meta)%4)
        raw=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(blob),len(meta),b'JSON')+meta+struct.pack('<I4s',len(blob),b'BIN\0')+blob
        assert len(self.souls)==3
        print('Total triangles:',sum(len(m.i) for m in self.parts),'Individual leaves:',self.tipcount)
        path.write_bytes(raw)
        print(path,len(raw),hashlib.sha256(raw).hexdigest())

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    out=cli.parse_args().output
    if out.suffix.lower()!='.glb':cli.error('Expected output path ending in .glb')
    Tree().write(out)
