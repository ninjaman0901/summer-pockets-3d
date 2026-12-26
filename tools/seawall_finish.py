"""Quay furniture, wires, granite and the original 3D plant masses.
All features are built in this project; no reference images in textures.
Run after build_seawall.py. A wet quay is a pedestrian edge, not a highway.
"""
import numpy as np, random, json, sys
from seawall_route import *
from build_seawall import road,verge,rail_markers
from build_lane_grade import Meshes
from math import sin,cos,pi,ceil,floor
from functools import lru_cache
rng=random.Random(310726)
U=rng.uniform
@lru_cache(None)
def rgb(c):
    return tuple((int(c[j:j+2],16)/255.)**2.2 for j in (0,2,4))
def pigment(c,m=1):return np.array(rgb(c))*m
class Tile:
    def __init__(self):
        self.v=[];self.c=[];self.f=[]
    def add(self,v,idx,tone):
        n=len(self.v)
        self.v.extend(v)
        if isinstance(tone,str):tone=rgb(tone)
        self.c.extend([tone]*len(v))
        self.f.extend([(i+n,j+n,k+n) for i,j,k in idx])
    def rod(self,a,b,r,c,steps=6,r2=None,caps=False):
        ax,ay,az=a;bx,by,bz=b
        ex,ey,ez=bx-ax,by-ay,bz-az
        h=(ex*ex+ey*ey+ez*ez)**.5
        if h<.001:return
        ex/=h;ey/=h;ez/=h
        if abs(ey)>.99:ux,uy,uz=ey,-ex,0
        else:ux,uy,uz=-ez,0,ex
        norm=(ux*ux+uy*uy+uz*uz)**.5
        ux/=norm;uy/=norm;uz/=norm
        vx,vy,vz=ey*uz-ez*uy,ez*ux-ex*uz,ex*uy-ey*ux
        q=[]
        for x,y,z,t in [(ax,ay,az,r),(bx,by,bz,r if r2 is None else r2)]:
            for j in range(steps):
                ang=j*2*pi/steps;u=t*cos(ang);v=t*sin(ang)
                q.append((x+ux*u+vx*v,y+uy*u+vy*v,z+uz*u+vz*v))
        f=[]
        for j in range(steps):
            k=(j+1)%steps;f.extend([(j,k,k+steps),(j,k+steps,j+steps)])
        if caps:
            for i in range(1,steps-1):
                f.extend([(0,i+1,i),(steps,steps+i,steps+i+1)])
        self.add(q,f,c)
    def rect(self,o,sz,n,c):
        x,y,z=o;dz,dx=n[0],n[1]
        a,b,d=[i*.5 for i in sz]
        q=[(x+i*dx+k*dz,y+j,z-i*dz+k*dx) for i,j,k in
          ((-a,-b,-d),(a,-b,-d),(a,b,-d),(-a,b,-d),(-a,-b,d),(a,-b,d),(a,b,d),(-a,b,d))]
        # Separate face normals: no smooth-lit knobs on poured abutments.
        for f in [(3,2,1,0),(4,5,6,7),(0,4,7,3),(5,1,2,6),(0,1,5,4),(3,7,6,2)]:
            self.add([q[j] for j in f],[(0,1,2),(0,2,3)],c)
    def save(self,m,tag):
        if self.v:m.add(tag,self.v,self.f,self.c)
    def boulder(self,p,r,h,wide,z,light=.964):
        # Broken planes, chipped, tilted crowns and a broad, buried foot.
        x,y,v=p
        azimuth=U(.0,2*pi)
        steep=U(.12,.43)
        steps=rng.randint(5,8)
        phase=[j*2*pi/steps+U(-.18,.18) for j in range(steps)]
        a,b=U(-.31,.31)*r,U(-.29,.29)*r
        base=pigment(rng.choice(('928d79','998f82','8f8e81','a09481','817e74','989387')),light)
        q=[]
        for k,(ratio,rise) in enumerate([(1.,-.62),(.93,.346),(.62,.75)]):
            layer=[]
            for j,angle in enumerate(phase):
                l=ratio*r*U(.86,1.16)
                u=cos(angle)*l;t=sin(angle)*l
                layer.append((x+u*wide+k*a*.44,y+(rise+steep*cos(angle+azimuth)+U(-.223,.133))*h,v+t*z+k*b*.44))
            q.append(layer)
        cap=(x+a,y+h*.89,v+b)
        for j in range(steps):
            k=(j+1)%steps
            for i in (0,1):
                col=base*U(.803,1.08)
                pts=[q[i][j],q[i+1][j],q[i+1][k],q[i][k]]
                self.add(pts,[(0,1,2),(0,2,3)],col)
            self.add([q[2][j],cap,q[2][k]],[(0,1,2)],base*U(1.02,1.2))
class Dressing:
    def __init__(self,main,links):
        self.main=main;self.links=links;self.tiles={};self.sprays=[];self.stats={'stays':0,' poles':0,'trees':0,'granite':0,'brackets':0}
        self.poles=[]
    def batch(self,a,t,label):
        key='%s_%s_%02d'%(label,a.key,int(t//118.))
        if key not in self.tiles:self.tiles[key]=Tile()
        return self.tiles[key]
    def handrail(self,a):
        edge=-a.half+.181
        t0=rail_markers(a)
        def point(t,y):return a.point(t,edge,y)
        ts=[]
        def span(t,e):
            mid=.5*(t+e)
            bend=np.linalg.norm(np.subtract(point(mid,.45),(np.array(point(t,.45))+point(e,.45))*.5))
            if bend>.166 and e-t>1.55:
                span(t,mid);span(mid,e)
            else:ts.append(t)
        for start,end in zip(t0,t0[1:]):span(start,end)
        ts.append(t0[-1])
        if a.key=='shopcut':
            mesh=self.batch(a,0,'Pipes')
            for h,new_h in [(.365,.454),(.668,.694),(.974,.933)]:
                mesh.rod((-474.755,1.49+h,-340.633),point(ts[0],new_h),.0172,'c6c5bb',6)
        prev=None
        for i,x in enumerate(ts):
            mesh=self.batch(a,x,'Pipes')
            o,n,y=a.section(x)
            def pp(u,h):return (o[0]+u*n[0],y+h,o[1]+u*n[1])
            def p(h):return pp(edge,h)
            joint=i%9==0 or i==len(ts)-1
            iron=rng.choice(('50413d','524642','493c39','54443e','4f413d'))
            basin=a.key=='culvert' and o[1]>-41. and 44.<o[0]<98.
            if not basin:
                mesh.rect(pp(-a.half-.076,-.324),(.432,.716,.188),n,'bca993')
                mesh.rect(pp(-a.half-.042,-.008),(.451,.054,.272),n,'c1af98')
            mesh.rect(p(.024),(.226,.071,.213),n,'706157')
            mesh.rod(p(.037),p(1.016),.075,iron,8,.060)
            mesh.rod(p(1.006),p(1.042),.067,'68544c',8,.053,True)
            mesh.rod(p(.068),p(.168),.08,'58463e',8,.080)
            for h in (() if basin else (-.17,-.594)):
                mesh.rod(pp(-a.half-.16,h),pp(-a.half-.205,h),.020,'806e56',5,caps=True)
            self.stats['brackets']+=1
            if prev is not None:
                mid=(x+prev)*.5
                for j,h in enumerate((.454,.694,.933)):
                    start=point(prev,h);end=point(x,h)
                    mesh.rod(start,end,.0175 if j==2 else .0159,'c6c5bb',5)
                if x-prev>3.0:
                    s=.5*(np.array(point(prev,0.))+point(x,0.))
                    mesh.rod(s+[0,.29,0],s+[0,.964,0],.0202,'b4b1a9',6,caps=True)
                    self.stats['stays']+=1
            if i in (0,len(ts)-1):
                off=.68 if i==0 else -.68
                mesh.rod(p(.726),a.point(x+off,edge,.061),.031,'665749',6)
            prev=x
    def ground(self,a,t,u):
        # Interpolate both the new shoulder and native sloping surface.
        # Chunked, single-pass. There is no per-frame projection callback.
        q,n,level=a.section(t)
        pos=q+n*u
        old=field(pos)
        i=min(len(a.s)-2,max(0,np.searchsorted(a.s,t)-1))
        t0=(t-a.s[i])/(a.s[i+1]-a.s[i])
        w=(1.-t0)*a.rest[i]+t0*a.rest[i+1]
        if u<=w:
            yy=np.interp((u-a.half)/(w-a.half),a.bs,a.ys[i]*(1.-t0)+a.ys[i+1]*t0)
            old=max(yy,old)
        return np.array([pos[0],old,pos[1]])
    def tuft(self,p,scale):self.sprays.append(np.round(np.r_[p,scale],3).tolist())
    def grove(self,a):
        if a.branch:return
        def clear(t,r=0):
            if t<a.trim[0]+5.+r or t>a.s[-1]-a.trim[1]-5.-r:return False
            if a.key=='pierout' or (a.key=='culvert' and a.s[-1]-t<104):return False
            if a.key=='wharfwest' and (a.s[-1]-t<45 or min(abs(t-link.saddle) for link in self.links)<5.26+r):return False
            if a.key=='shopcut' and (t<25 or a.s[-1]-t<20):return False
            if a.key=='northbay' and t<32:return False
            if a.key=='outlook' and t<18:return False
            if np.interp(t,a.s,a.k)>.11:return False
            return True
        def deep(t):
            if a.key=='wharfwest':t+=94.7
            if a.key=='wharfwest' and (1056<t<1224 or 972<t<1018 or 240<t<281 or 344<t<428):return True
            if a.key=='northbay' and 36.<t<83.:return True
            if a.key=='culvert' and (270<t<320 or 90<t<136 or 402<t<452):return True
            return False
        # Geology first. Avoid fence posts and all actual joins. Sun-bleached
        # rocks and evergreen pockets come and go rather than a hedge corridor.
        t=8.
        while t<a.s[-1]-7.:
            dense=deep(t)
            t+=U(1.18,2.31) if dense else U(2.17,5.18)
            if not clear(t,2.5):continue
            if not dense and U(0,1)>.45+.27*sin(t*.096):continue
            for j in range(2 if dense and rng.random()>.66 else 1):
                u=a.half+U(1.8,3.97)
                R=min((u-a.half-.5)*.674,U(.878,2.34))
                pos=self.ground(a,t,u)
                if pos[1]<.23:continue
                top=a.point(t)[1]
                h=min(4.37,max(.93,R*U(1.05,1.94)+max(0.,top-pos[1])*.644))
                mesh=self.batch(a,t,'Stone')
                mesh.boulder(pos-[0,.145,0],R,h,U(.88,1.11),U(.79,1.14),U(.75,1.23))
                self.stats['granite']+=1
                if rng.random()<.6:
                    for _ in range(rng.randint(1,3)):
                        w=U(.38,.694)*R
                        self.tuft(pos+[U(-.13,.159)*R,.512*h,U(-.13,.137)*R],[w,w*.69,w*.82])
        t=4.
        while t<a.s[-1]-4.:
            dense=deep(t)
            t+=U(.593,1.15) if dense else U(.96,2.46)
            if not clear(t,1.):continue
            if not dense and rng.random()>.68+.21*sin(.198*t):continue
            pos=self.ground(a,t,a.half+U(.83,2.15))
            if pos[1]<.39:continue
            w=U(.441,1.051) if dense else U(.34,.879)
            n=rng.randint(2,4) if dense else rng.randint(1,3)
            for j in range(n):
                height=w*U(.522,1.097)
                self.tuft(pos+[U(-.29,.29)*w,height*U(.114,.59),U(-.32,.32)*w],[w,height,w*.87])
        t=8.
        while t<a.s[-1]-6.:
            dense=deep(t)
            t+=U(2.44,5.84) if dense else U(5.48,11.86)
            if not clear(t,3.):continue
            if not dense and rng.random()>.60+.28*sin(t*.133):continue
            u=a.half+U(2.95,6.16)
            root=self.ground(a,t,u)
            if root[1]<.39:continue
            h=U(3.86,7.52)
            trunk=self.batch(a,t,'Pine')
            crown=root+[U(-.44,.44),h*.712,U(-.49,.43)]
            fork=.388*root+.612*crown
            trunk.rod(root-[0,.926,0],fork,.201,'655443',7,.132)
            trunk.rod(fork,crown,.14,'665545',6,.063)
            for j in range(7):
                v=j*2.3999+t*.72
                r=h*U(.154,.336) if j>0 else 0.
                tip=crown+[cos(v)*r,h*(.166 if j==0 else U(-.126,.11)),sin(v)*r]
                trunk.rod(fork if j%2 else fork*.515+crown*.485,tip,.086,'695447',5,.037)
                w=h*U(.232,.354)
                self.tuft(tip,[w,w*U(.64,.812),w*.914])
                if dense:self.tuft(tip+[.308*w,.354*w,.071*w],[w*.77,w*.56,w*.83])
            self.stats['trees']+=1
        # Local pole stretches only; leave driftwood beaches and public paths clear.
        lines={'wharfwest':[[258,294,331,366,402,440],[1000,1034,1063,1093,1127,1161,1197,1228],[1369,1405,1441,1465]],'northbay':[[39,62,88,122]],'culvert':[[115,145,178,210],[267,297,327]],'shopcut':[[101,137,174,207,241]]}
        for course in lines.get(a.key,[]):
            prev=None
            for t in course:
                if a.key=='wharfwest':t-=94.7
                if not clear(t,1.):prev=None;continue
                o,n,y=a.section(t)
                base=self.ground(a,t,a.half+.982)
                if base[1]<1.:prev=None;continue
                mesh=self.batch(a,t,'Lines')
                tip=base+np.array([0.,U(7.78,8.678),0])
                mesh.rod(base-[0.,.693,0],tip,.143,'aaa69c',9,.098,True)
                for y1,col in ((.317,'49433d'),(.639,'c7a75e'),(.765,'4f4c41'),(1.031,'8a8171'),(3.53,'6f6964')):
                    mesh.rod(base+[0,y1,0],base+[0,y1+.129,0],.146 if y1<2 else .127,col,8)
                mesh.rect(tip-[0,.45,0],(.121,.098,1.578),n,'82796b')
                self.stats[' poles']+=1
                self.poles.append(np.round(base,4).tolist())
                endpoints=[]
                for side in (-1.,1.):
                    end=tip+[n[0]*.632*side,-.207,n[1]*.632*side]
                    mesh.rod(end-[0,.242,0],end,.044,'c4bda8',7,caps=True)
                    endpoints.append(end)
                if prev is not None:
                    for start,end in zip(prev,endpoints):
                        old=start
                        for j in range(1,11):
                            now=start*(1-j*.1)+end*j*.1-[0,.72*sin(j*pi*.1),0]
                            mesh.rod(old,now,.0126,'474340',4)
                            old=now
                prev=endpoints
    def salt_margin(self):
        # A physical row of grounded scrub, original grass and mossy boulders.
        # The short drier intervals between coves and paths are deliberate.
        rng.seed(744251)
        def fronds(mesh,foot,r,tint='778438'):
            nonlocal stems
            stems+=1
            for j in range(11):
                angle=j*2.4+U(-.29,.29)
                axis=np.array([cos(angle),0,sin(angle)])
                side=np.array([-axis[2],0,axis[0]])*r*U(.045,.11)
                span=r*U(.57,1.17)
                length=r*U(.37,1.16)
                base=foot-[0.,.116,0.]
                tip=foot+axis*span+[0.,length*.94,0.]
                knee=foot+axis*(span*.426)+[0.,length*.733,0.]
                tone=pigment(tint,U(.58,1.24))
                mesh.add([base,knee-side,tip,knee+[0.,r*.077,0.]],[(0,1,3),(3,1,2)],tone)
                mesh.add([base,knee+[0.,r*.077,0.],tip,knee+side],[(0,1,3),(3,1,2)],tone*.827)
        stems=0
        zones={'wharfwest':[(244,275),(353,417),(989,1011),(1067,1122),(1128,1154),(1178,1207)],
            'culvert':[(277,319),(404,438)],'northbay':[(44,74)],'shopcut':[(5.6,21.)]}
        for a in self.main:
            for start,stop in zones.get(a.key,[]):
                if a.key=='wharfwest':start-=94.7;stop-=94.7
                t=start
                while t<stop:
                    t+=U(.31,.84)
                    u=a.half+U(.52,1.63)
                    root=self.ground(a,t,u)
                    if root[1]<.3:continue
                    width=min((u-a.half)*.774,U(.427,.917))
                    # Two rooted lobes with contrasting depth; no floating
                    # balls, thin flat vertical billboards or tree trunks.
                    for _ in range(2):
                        self.tuft(root+[U(-.086,.086),.128*width,U(-.094,.094)],[width,width*U(.79,1.27),width*.93])
                    if rng.random()<.71:
                        pt=self.ground(a,t,a.half+U(.53,.87))
                        fronds(self.batch(a,t,'Leaf'),pt,U(.273,.492),rng.choice(('67873c','7b9836','959d3d','487433')))
                t=start
                while t<stop:
                    t+=U(.69,1.44)
                    u=a.half+U(1.67,3.87)
                    root=self.ground(a,t,u)
                    if root[1]<.14:continue
                    width=min(u-a.half-.31,U(.88,1.82))
                    self.tuft(root+[0.,.556*width,0.],[width,width*U(.94,1.311),width*.799])
                    if rng.random()<.47:
                        r=min((u-a.half)*.48,U(.695,1.327))
                        self.batch(a,t,'Stone').boulder(root,r,r*U(1.29,1.83),1.39,.98,.84)
                        self.stats['granite']+=1
                for t in np.arange(start,stop,2.36):
                    t+=U(-.3,.6)
                    root=self.ground(a,t,a.half+U(3.41,5.6))
                    if root[1]<.36:continue
                    w=U(1.36,2.248)
                    self.tuft(root+[0.,w*.81,0.],[w,w*1.23,w*.83])
                    self.tuft(root+[.155*w,w*1.64,.12*w],[w*.813,w*1.166,w*.81])
            # Visual cheek on two very exposed corners of the school village.
        domestic=Tile()
        self.tiles['Leaf_slope_00']=domestic
        def nest(x,z,r,scale):
            y=field([x,z])
            if y<.25:return
            pt=np.array([x,y,z])
            for j in range(4):
                sc=r*U(.54,.949)
                self.tuft(pt+[r*U(-.19,.19),sc*scale*U(.166,.423),r*U(-.26,.26)],[sc,sc*scale,sc*.91])
            fronds(domestic,pt,min(r*.71,.456))
        for x,z,r,scale in [(-292.05,-219.87,.626,1.16),(-292.991,-219.97,.819,.82),(-291.12,-220.19,.456,1.14),
                 (-294.063,-220.24,.297,1.19),(-296.48,-218.37,.548,.787),(-296.71,-219.5,.877,1.16),
                 (-297.38,-220.26,1.014,1.03),(-297.99,-218.48,.757,.84),(-293.87,-216.79,.52,.67),
                 (-290.29,-219.21,.263,.95),(-290.076,-220.56,.571,.842),(-290.147,-221.77,.311,1.01),
                 (-289.91,-216.87,.35,.667),(-291.11,-217.166,.258,.59),(-292.837,-216.67,.676,1.03)]:
            nest(x,z,r,scale)
        # Use real route/ground intersections for the ravine. Leave the sign,
        # legs of the Y junction and retained masonry face uncovered.
        routes=Field(BASE,'')
        for obj,part in [('ground','CapeRoad'),('LaneGrade','LaneConcrete')]:
            src=GLB(BASE/(obj+'.glb'))
            routes.add(part,src.read(part)[src.read(part,'indices')])
        ring=np.c_[np.cos(np.arange(8)*pi*.25),np.sin(np.arange(8)*pi*.25)]
        for j in range(258):
            x=U(-675.24,-647.3);z=U(-260.13,-241.14)
            if x< -671.4 and z> -250.:continue
            q=np.array([x,z]);r=U(.29,.86)
            g=field(q+ring*.255)
            if max(g)-min(g)>.422 or min(g)<2.97:continue
            if max(routes(q),np.max(routes(q+ring*(r+.373))))>0.:continue
            if rng.random()<.48:nest(x,z,r,U(.47,.959))
            else:fronds(domestic,np.array([x,field(q),z]),r*.48)
        self.stats['grass_rosettes']=stems
    def reflection_mask(self):
        # Eight-bit scalar distance from the wet edge of new walls. Not a
        # picture or a camera-space overlay; follows the game world by metre.
        mask=np.zeros((820,1040),np.uint8)
        for a in self.main:
            if a.native:continue
            margin=12.
            for t,p,n in zip(a.s,a.q,a.n):
                if t<a.trim[0] or t>a.s[-1]-a.trim[1]:continue
                x,y=p-n*a.half+[830.,390.]
                u,v=int(x),int(y)
                j,i=np.ogrid[v-12:v+13,u-12:u+13]
                data=np.hypot(i-x+.5,j-y+.5)
                win=mask[v-12:v+13,u-12:u+13]
                val=np.clip((1.-data/margin)*255.,0.,255.).astype(np.uint8)
                np.maximum(win,val,out=win)
        (BASE/'tide_distance.dat').write_bytes(mask.tobytes())
    def build(self):
        scratch=Meshes()
        for a in self.main:
            if not a.native:
                road(scratch,a)
                verge(scratch,a,self.links)
                self.handrail(a)
                self.grove(a)
        self.salt_margin()
        self.reflection_mask()
        mesh=Meshes()
        for label,part in self.tiles.items():part.save(mesh,label)
        mesh.save(BASE/'SeawallFinish.glb')
        (BASE/'shoreside.json').write_text(json.dumps(dict(sprays=self.sprays,poles=self.poles),separators=(',',':'))+'\n')
        print(self.stats,'leaf clumps',len(self.sprays))
if __name__=='__main__':
    main=plan()
    links=connection_plan(main)
    Dressing(main,links).build()
