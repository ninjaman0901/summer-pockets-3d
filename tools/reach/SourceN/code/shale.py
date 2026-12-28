"""Small eroded shale and buried outcrops. No world paths; called by N bake."""
import numpy as np
from math import pi
def generate(bed,base,solid,W,upper,route_gap,report):
    rng=np.random.default_rng(537116)
    U=rng.uniform
    count=[0,0,0]
    # Produce loose angular plates with rooted surfaces. The lower profile
    # follows EACH actual ground sample, not a horizontal ellipsoid. Avoid
    # clipping colourful, repeated stones across the camera's footprint.
    def chip(where,a,r,thick,shape,greening):
        x,z=where
        y=base(np.array([x,z]))
        count[shape]+=1
        side=U(.48,.92)
        n=int(rng.integers(5,8)) if shape==2 else int(rng.integers(4,7))
        phi=np.arange(n)*2*pi/n+U(-.18,.18,n)
        xz=np.c_[np.cos(phi),np.sin(phi)*side]*(U(.78,1.13,n)*r)[:,None]
        turn=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
        xz0=xz@turn+where
        lower=base(xz0)
        if shape==2 and np.ptp(lower)>thick*2.41:
            count[shape]-=1;return
        rock0=np.c_[xz0[:,0],lower-(.012 if shape<2 else .31),xz0[:,1]]
        frac=U(.58,.84) if shape==2 else U(.43,.76)
        xz1=xz@turn*frac+where+U(-.09,.09,2)*r
        if shape==2:
            height=y+thick*(.81+.14*xz[:,0]/r+.12*xz[:,1]/r+U(-.09,.09,n))
            height=np.maximum(height,base(xz1)+.075*thick)
        else:
            height=base(xz1)+thick*(.58+U(-.22,.18,n)+np.sin(phi)*.19)
        rock1=np.c_[xz1[:,0],height,xz1[:,1]]
        top=np.array([x+.036*r,max(y+thick,height.mean()+.11*thick),z-.05*r])
        mid=(top+np.array([x,y,z]))*.5
        # Warm-grey laminations alternate with sunlit olive lichens.
        palette=np.array([[.306,.246,.158],[.211,.207,.171],[.231,.218,.173],[.287,.284,.221],[.189,.182,.153]]) if shape<2 else np.array([[.183,.178,.139],[.223,.198,.157],[.143,.151,.119],[.275,.258,.212]])
        colour=palette[int(rng.integers(len(palette)))]*U(.84,1.17)
        lichen=U(.12,.63)*greening
        sun=colour*(1.-lichen)+np.array([.149,.225,.082])*lichen
        g=('Outcrop' if shape==2 else 'Shale')+str(int(-x/56.))+'s'+str(int(z/56.))
        def put(p,c,k):
            nd=np.cross(np.asarray(p[1])-p[0],np.asarray(p[2])-p[0])
            if k and nd[1]<0:p=p[::-1]
            if not k and np.dot(nd,np.mean(p,axis=0)-mid)<0:p=p[::-1]
            pts=[tuple(v) for v in p]
            bed.face(g,tuple(np.clip(c,.018,.795)),pts)
            if shape==2:bed.face('Schist-colonly','666666',pts)
        for j in range(n):
            shade=U(.76,1.01)
            p=[rock0[j-1],rock0[j],rock1[j],rock1[j-1]]
            put(p,colour*shade*(.79 if shape==2 else .9),False)
            put([rock1[j-1],top,rock1[j]],sun*U(.9,1.18),True)
    # Expose subtle clusters of shale inside the soil, not a tiled edge.
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W[:,::2],axis=0),axis=1))]
    def along(d):return np.array([np.interp(d,s,W[:,j]) for j in (0,2)])
    for _ in range(195):
        d=U(4,s[-1]-6.)
        if 171.<d<208. and U(0,1)<.55:continue
        a=along(d);dir_=along(d+.3)-along(d-.3);dir_/=np.linalg.norm(dir_)
        side=np.array([-dir_[1],dir_[0]])
        v=U(.45,1.87)*rng.choice([-1.,1.])
        if U(0.,1.)<.18:v*=.42
        for _ in range(int(rng.integers(2,7))):
            u=U(-.82,.82);o=v+U(-.34,.34)
            point=a+u*dir_+o*side
            if abs(solid(point)-base(point))>.056:continue
            r=U(.031,.103) if abs(o)<.74 else U(.053,.176)
            chip(point,np.arctan2(dir_[1],dir_[0])+U(-1.5,1.5),r,U(.16,.39)*r,0,.12)
    # The broad exploratory shoulders have actual, non-repeating stone
    # groups. Reject every candidate with a close approach, branch or stem.
    site=[];stems=np.asarray(upper)[:,[0,2]]
    for _ in range(170):
        d=U(18.,s[-1]-31.)
        point=along(d);axis=along(d+.8)-along(d-.8)
        axis/=np.linalg.norm(axis)
        point=point+np.array([-axis[1],axis[0]])*U(4.5,21.)*rng.choice([-1.,1.])
        x,z=point
        if z<137. or x<-463. or x>-212.:continue
        if x<-405. and z>262.:continue
        r=U(.64,1.71);h=r*U(.44,1.01)
        y=base(point)
        if y<4.5 or abs(solid(point)-y)>.02:continue
        if np.min(np.linalg.norm(stems-point,axis=1))<r+.39:continue
        if route_gap(x,z)<r+2.4:continue
        if site and np.min(np.linalg.norm(np.array(site)-point,axis=1))<5.1:continue
        site.append(point);a=U(0,2*pi)
        chip(point,a,r,h,2,.77)
        for i in range(int(rng.integers(2,6))):
            da=U(0.,2*pi);p=point+np.array([np.cos(da),np.sin(da)])*U(.6,1.56)*r
            radius=U(.19,.48)*r
            if route_gap(*p)<radius+1.85:continue
            chip(p,a+U(-.55,.55),radius,U(.33,.78)*radius,2 if radius>.46 else 1,.74)
    report['shale']=dict(loose=count[0],chips=count[1],walkable_rocks=count[2],groups=len(site))
    print('shale',report['shale'],flush=True)

