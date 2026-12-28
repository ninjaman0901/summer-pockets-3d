"""Weld three woodland landings to the actual K0..41 bed.
The colliding and rendered strips share the same boundary, diagonal and grade.
A fourth accessible lee flank follows the siding opposite the camp. No flat
discs or separate 'floating' path on top. Offsets are design, not canon.
"""
import math
from math import sin,cos,hypot
import numpy as np

def mix(a,b,u):return a+u*(b-a)
def ramp(a,b,v):
    f=max(0.,min(1.,(v-a)/(b-a)))
    return f*f*(3-2*f)
class Glades:
    def __init__(self,rail,frames,sample_g,M,ci):
        self.rail=rail
        self.frames=frames
        self.lower=sample_g
        self.m=M
        self.half=1.66
        self.coords={}
        self.triangles=[]
        self.surface_area=0.
        self.bed_area=0.
        self.camp=self.pos(ci,4.8)
        cx,cy,cz=self.camp
        self.camp_height=max(cy-.14,max(sample_g(cx+i,cz+j) for i in (-1.5,-1.,0.,1.,1.5) for j in (-1.5,-1.,0.,1.,1.5))+.065)
        self.bounds={-1:(20,73),1:(45,76)}
        self.distance={}
        self.drops=[]
        for side,(a,b) in self.bounds.items():
            for i in range(a,b+1):
                self.coords[i,side]=self.section(i,side)
    def pos(self,i,offset):
        x,y,z=self.rail[i];nx,nz=self.frames[i][2:]
        return x+offset*nx,y+.02,z+offset*nz
    def section(self,i,side):
        a,b=self.bounds[side]
        k=ramp(a,a+5,i)*ramp(b,b-5,i)
        self.distance[i,side]=k
        hw=self.half
        if side==1:
            reach=10.2+1.67*ramp(53.,63.,i)+1.36*sin(i*.31)+.55*cos(i*.93)
            lapse=.092-.168*ramp(57.,63.,i)
            apron=4.5
        else:
            reach=10.2+1.76*sin(i*.31-.8)+.61*cos(i*.91)
            reach=mix(reach,6.1+.82*sin(i*.64),ramp(34.,43.,i))
            lapse=-.129-.054*ramp(33.,45.,i)
            apron=5.2+1.2*ramp(36.,49.,i)
            # A shallow connecting shelf below the siding; shorten it at
            # the cave elbow where successive inward normals converge.
            if i>63:apron=mix(apron,2.85,ramp(63.,70.,i))
        if side==1 and 45<=i<=52:
            reach=mix(6.3,reach,ramp(46.,52.,i))
        if side==1 and 61<=i<=70:
            reach=max(reach,11.95+sin(.6*i)*.47)
        out=[]
        x0,y0,z0=self.pos(i,side*hw)
        far=self.pos(i,side*(hw+4.5))
        h0=min(y0-.62,self.lower(far[0],far[2])-2.4)
        for j in range(19):
            t=j/18.
            near=hw+(reach-hw)*min(1.,j/13.)
            d=near+apron*max(0.,(j-13.)/5.)
            u=mix(hw+4.5*t,d,k)
            x,y,z=self.pos(i,side*u)
            if not j:
                out.append((x0,y0,z0));continue
            earth=self.lower(x,z)
            grain=.116*sin(.531*x+.316*z)+.095*cos(.251*x-.52*z)+.068*sin(1.167*z-.75*x)
            lift=lapse*(u-hw)+grain*ramp(hw,5.15,u)+.16*sin((u-hw)*.7)
            h=max(y+lift,earth+.096)
            # An actual packed earth clearing beneath the existing tent.
            cx,cy,cz=self.camp
            radius=hypot(x-cx,z-cz)
            h=mix(h,self.camp_height,ramp(4.42,2.15,radius)*ramp(1.66,2.48,u))
            if j>13:
                # First blend to the lower skin, then bury the return edge.
                fall=ramp(13.,18.,j)**.85
                h=mix(h,min(earth-.48,y-.91),fall)
            h=mix(y+(h0-y)*t,h,k)
            out.append((x,h,z))
        return out
    def add_tri(self,pts,body=False):
        for q in ([0,1,2],[0,2,3]):
            a,b,c=(pts[j] for j in q)
            area=(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2])
            if area<=0:self.drops.append([round(area,2),a,b,c])
            if body:self.bed_area+=.5*area
            self.triangles.append((a,b,c))
    def register_bed(self,pts):
        self.add_tri(pts,True)
    def emit(self,i,side):
        a,b=self.bounds[side]
        if not a<=i<b:return False
        l=self.coords[i,side];r=self.coords[i+1,side]
        c=["749552","82955b","738c46","729553","799658","648441"]
        for j in range(18):
            p=[l[j],l[j+1],r[j+1],r[j]]
            if side<0:p=[p[0],p[3],p[2],p[1]]
            self.add_tri(p)
            if j<13 and min(self.distance[i,side],self.distance[i+1,side])>.98:
                self.surface_area+=.5*sum((q[2]-p0[2])*(r0[0]-p0[0])-(q[0]-p0[0])*(r0[2]-p0[2]) for p0,q,r0 in [(p[0],p[1],p[2]),(p[0],p[2],p[3])])
            # Some leaf-litter, some moss; no second road hiding below it.
            col=[]
            for x,y,z in p:
                col.append('837452' if hypot(x-self.camp[0],z-self.camp[2])<2.64 else c[int(abs(x*.72+z*.34)+2.72*sin(z*.44))%len(c)])
            self.m.face('GrassTerrain',c[1],p,vcols=col)
            self.m.face(self.m.col_name,'808080',p)
        return True
    def prepare(self):
        self.tr=np.asarray(self.triangles,float)
        self.A=self.tr[:,0,:];self.B=self.tr[:,1,:]-self.A;self.C=self.tr[:,2,:]-self.A
        self.den=self.B[:,0]*self.C[:,2]-self.B[:,2]*self.C[:,0]
        print('off-axis walkable core',round(self.surface_area,2),'bed',round(self.bed_area,2),'flipped',len(self.drops))
        if self.drops:print('folds',self.drops[0],self.drops[-1])
        assert not self.drops, 'section turned inside out'
    def grade(self,x,z):
        vx=x-self.A[:,0];vz=z-self.A[:,2]
        u=(vx*self.C[:,2]-vz*self.C[:,0])/self.den
        v=(self.B[:,0]*vz-self.B[:,2]*vx)/self.den
        k=(u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)
        if not k.any():return self.lower(x,z)
        return max(float(np.max(self.A[k,1]+u[k]*self.B[k,1]+v[k]*self.C[k,1])),self.lower(x,z))
    def branch(self,first,seq):
        points=[]
        for k,offset in enumerate(seq):
            x,_,z=self.pos(first+k,offset)
            points.append([round(x,3),round(self.grade(x,z),3),round(z,3)])
        return points
    def routes(self,spur):
        reach=[[round(x,3),round(y+.02,3),round(z,3)] for x,y,z,a in spur]
        self.paths={
          'a':self.branch(26,[0,-3,-6.43,-8.7,-9.02,-8.16,-7.92,-7.62,-6.46,-3.38,0]),
          'b':reach[:10]+self.branch(56,[6.55,6.16,0]),
          'c':self.branch(60,[0,3.34,6.64,8.14,9.27,9.36,8.8,8.0,6.5,3.75,0]),
          'd':self.branch(52,[0,-2.65,-4.56,-4.93,-5.07,-4.85,-4.6,-4.25,-4.88,-3.24,0])
        }
        self.reach=reach
        self.guides=np.concatenate([np.linspace(np.array(p[:-1]),np.array(p[1:]),9).reshape(-1,3) for p in list(self.paths.values())+[reach]])
        for k,row in self.paths.items():
            diff=np.diff(row,axis=0)
            print('walk arm',k,'length',round(sum(np.hypot(diff[:,0],diff[:,2])),3),'grade',max(np.abs(diff[:,1])/np.hypot(diff[:,0],diff[:,2])).round(3))
    def near(self,x,z):
        return np.min((self.guides[:,0]-x)**2+(self.guides[:,2]-z)**2)**.5
    def greenery(self,sprays):
        from random import Random
        rng=Random(92735)
        trees=[]
        for side,(a,b) in self.bounds.items():
            for i in range(a+4,b-3):
                x0,y0,z0=self.pos(i,0.)
                l=self.coords[i,side];r=self.coords[i+1,side]
                for trial in range(10):
                    j=rng.choice([6,7,8,9,10,11,12,12,13,13,13,14])
                    p=mix(np.array(l[j]),np.array(r[j]),rng.random())
                    x,y,z=p
                    if self.near(x,z)<1.56 or hypot(x-self.camp[0],z-self.camp[2]) < 3.47:continue
                    if any(hypot(xx-x,zz-z)<3.44 for xx,zz in trees):continue
                    if min(hypot(x-u,z-v) for u,h,v in self.rail)<3.25:continue
                    y=self.grade(x,z)
                    trees.append((x,z))
                    h=rng.uniform(5.8,10.75)
                    angle=rng.uniform(0.,math.pi*2)
                    xx=x+.65*cos(angle);zz=z+.65*sin(angle)
                    self.m.tube('TimberWood','4c362a',(x,y-1.38,z),(xx,y+h-.95,zz),.28,7,r2=.095)
                    for k in range(3):
                        f0=angle+2.12*k
                        rad=rng.uniform(1.4,2.38)
                        a0=(x+.38*cos(angle),y+h*.58,z+.38*sin(angle))
                        b0=(xx+rad*cos(f0),y+h*rng.uniform(.72,.89),zz+rad*sin(f0))
                        self.m.tube('TimberWood','5c4232',a0,b0,.104,5,r2=.025)
                        sprays.append([*np.round(b0,3),3.84,3.12,3.84,round(f0,2)])
                    sprays.append([round(xx,3),round(y+h,3),round(zz,3),5.36,4.15,5.36,round(angle+.7,2)])
                    break
                for trial in range(4):
                    j=rng.randint(2,14)
                    x,y,z=mix(np.array(l[j]),np.array(r[j]),rng.random())
                    if self.near(x,z)<1.32 or hypot(x-self.camp[0],z-self.camp[2])<2.76:continue
                    y=self.grade(x,z)
                    r0=rng.uniform(.44,1.24)
                    sprays.append([round(x,2),round(y+.2*r0,2),round(z,2),1.33*r0,.94*r0,1.43*r0,round(.3*i,2)])
        print('glade trees',len(trees))
        return trees
