"""Local EP01 embankments. Input is an independent, read-only Phase 3 tree.
All controls are (x,z,y); exported samples are (x,y,z), in Godot metres.
There are no animated-source assets here. Link positions and grades are designs.
"""
import json, struct, hashlib
from math import hypot, atan2, cos, sin, pi, ceil
from pathlib import Path
import numpy as np
from kato_lots import lots
from ground_sampler import GLB, grid, sample_field, XS, ZS

BASE = Path(__file__).resolve().parents[1]
DEST = BASE/'assets/village'
CHECK = {
 'ground.glb':'b8838e6629aa4ccaa6c0254c4dbe672946a4ca1d548ef291a0a82482b192cbe4',
 'terrain_contract.json':'75b9f58e6fc0fd4151f37c7f6f52e0a236a00ddd457ab8b7ae9b0d8be6590918',
 'AnimeTerrainDressing.glb':'f55e5663c458111a5b7316130c7e294214feb5f91dc0127dcf60ff24a53c195f',
 'anime_terrain_sprays.json':'82da87bbd90a6702c62fdc1b582cc39f34bd5a7304223f050295a97c4cac5e60',
}
def blend(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def rnd(t):
    return round(float(t),4)
def xyz(p):
    return [[rnd(x),rnd(y),rnd(z)] for x,z,y in p]
def lerp(a,b,t):
    return tuple(i+(j-i)*t for i,j in zip(a,b))
def length(a,b):
    return hypot(b[0]-a[0],b[1]-a[1])
def arc(points,r=.75):
    """Conservative corner fillets. Keep passive risers out of walking line."""
    out=[points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        d=min(length(a,b)*.37,length(b,c)*.37,r)
        u,v=lerp(b,a,d/length(a,b)),lerp(b,c,d/length(b,c))
        for k in range(5):
            t=k/4
            out.append(lerp(lerp(u,b,t),lerp(b,v,t),t))
    return out+[points[-1]]
def split(points,step=.75):
    out=[points[0]]
    for a,b in zip(points,points[1:]):
        n=max(1,ceil(length(a,b)/step))
        out.extend(lerp(a,b,j/n) for j in range(1,n+1))
    return out
def rails(pts):
    # True miter: outgoing and incoming cross sections share the same outer vertices.
    units=[((b[1]-a[1])/length(a,b),(a[0]-b[0])/length(a,b)) for a,b in zip(pts,pts[1:])]
    normals=[units[0]]
    for p,q in zip(units,units[1:]):
        w=max(.65,1+p[0]*q[0]+p[1]*q[1])
        normals.append(((p[0]+q[0])/w,(p[1]+q[1])/w))
    return normals+[units[-1]]
def offset(p,n,w,dy=0.):
    return (p[0]+n[0]*w,p[2]+dy,p[1]+n[1]*w)

# House fronts in the arrival panorama are real 3-D terraces, not painted backdrops.
# The west leg stays NORTH of CountryRoad until both have the same grade.
RISE = [
 (-10.38,21.92,7.565),(-13.4,21.76,7.52),(-17.95,21.76,6.89),
 (-20.40,21.89,7.05),(-23.4,22.34,7.95),(-28.86,22.53,9.88),
 (-28.97,18.36,11.39),(-33.46,18.53,12.64),(-36.63,19.02,13.68),
 (-36.76,15.64,15.12),(-36.74,13.44,15.97),(-40.2,13.05,17.34),
 (-43.12,13.42,18.48),(-45.6,12.50,19.43)
]
WEST = [
 RISE[-1],(-50.1,12.19,18.00),(-54.9,12.58,16.19),(-60.6,13.1,14.25),
 (-66.9,13.6,11.89),(-71.4,12.74,10.28),(-77.48,11.97,8.58),
 (-81.72,12.13,7.49),(-87.6,12.71,6.28),(-92.3,11.60,5.64),
 (-97.6,11.66,5.16),(-101.85,12.25,4.849)
]
MAIN_CTL=RISE+WEST[1:]
MAIN=arc(MAIN_CTL,1.55)
# Steeper pedestrian side passages, kept independent of the primary walk:
# climb on the long axis of each terrace, not directly up a house footing.
TIERS=[
 [(-20.4,21.89,7.025),(-20.33,20.25,6.93),(-20.30,17.32,5.10),(-20.33,13,5.41),(-20.3,7,5.78),
  (-20.42,1.2,5.76),(-20.26,-10.85,5.89),(-20.27,-14.52,5.92),
  (-20.49,-19.08,6.15),(-20.48,-23.05,7.13),(-20.44,-28.1,8.82),
  (-20.45,-32.04,7.74),(-20.42,-37.3,6.42),(-20.55,-42.5,5.79)],
 [(-28.97,18.37,11.32),(-28.90,14.0,12.14),(-28.83,9.15,13.12),
  (-28.67,4.87,13.92),(-28.76,-3.65,13.78),(-28.72,-12.67,14.00),
  (-28.84,-17.13,13.77),(-28.9,-21.85,12.74),(-28.97,-30.54,11.15),
  (-28.92,-40.5,7.15),(-28.9,-45.09,6.05)],
 [(-36.74,13.46,15.89),(-36.51,8.0,20.35),(-36.30,6.09,21.358),
  (-36.40,4.76,22.058),(-36.54,3.07,22.95),
  (-36.64,-1.1,23.78),(-36.51,-10.15,24.45),(-36.55,-18.90,21.18),
  (-36.55,-23.45,18.45),(-36.54,-28.26,15.09),(-36.55,-36.69,9.58),
  (-36.54,-42.79,7.06)],
 [(-45.6,12.50,19.39),(-45.57,5.77,23.55),(-45.59,3.05,25.60),(-45.65,-2.66,29.82),
  (-45.58,-5.8,30.94),(-45.65,-11.6,29.09),(-45.59,-21.08,22.45),
  (-45.63,-30.12,15.14),(-45.58,-38.56,9.47),(-45.60,-43.5,7.17)],
 [(-54.03,12.43,16.51),(-54.08,9.9,17.68),(-54.1,5.30,21.13),
  (-54.10,-1.28,26.16),(-54.08,-6.47,30.29),(-54.02,-11.16,31.43),
  (-54.07,-20.26,25.14),(-54.19,-29.03,18.22),(-54.17,-37.60,12.26),
  (-54.15,-43.5,8.87)]
]
BACK=[t[-1] for t in TIERS]
# Two lateral gaps where the connecting ramp has enough physical run.
CROSS=[
 [( -36.54,3.07,22.95),(-39.29,3.10,24.07),(-43.03,3.09,24.87),(-45.59,3.05,25.60)],
 [(-20.44,-32.66,7.56),(-23.06,-32.65,8.29),(-27.53,-32.83,9.80),(-28.97,-33.17,10.05)],
 [(-28.93,-35.04,9.33),(-32.3,-35.09,9.57),(-35.03,-34.78,10.36),(-36.55,-34.65,10.86)],
 [(-36.55,-32.40,12.34),(-40.77,-32.42,12.42),(-43.56,-33.26,12.85),(-45.63,-33.4,12.91)]
]
# A short spur uses the vacant strip between two rows of existing houses. It
# does NOT move the ring, those houses, or the gate/interior of the residence.
FINAL_CTL=[
 (-290.197,14.773,1.20),(-292.72,16.52,1.32),(-295.34,18.70,1.56),
 (-298.43,21.21,1.92),(-300.45,23.21,2.19),(-302.25,26.13,2.49),
 (-303.76,29.04,2.80),(-304.43,32.45,3.13),(-304.94,36.69,3.53),
 (-305.07,40.33,3.88),(-305.57,42.6,4.08),(-307.47,44,4.215),
 (-313.65,44,4.21),(-316.0,44.40,4.21),(-318.25,45.61,4.208)
]
FINAL=arc(FINAL_CTL,1.68)
def xyz_grade(p):
    """A true tangent plane through each 90 degree bend. Keeping a constant
    section Y creates a near-vertical triangle across the inside walking line."""
    x,y,z=p
    for a,b,c in zip(MAIN_CTL,MAIN_CTL[1:],MAIN_CTL[2:]):
        d=hypot(x-b[0],z-b[1])
        if d>3.29:continue
        u=(a[0]-b[0],a[1]-b[1]);v=(c[0]-b[0],c[1]-b[1])
        if (u[0]*v[0]+u[1]*v[1])/(hypot(*u)*hypot(*v))<-.49:continue
        det=u[0]*v[1]-u[1]*v[0]
        if abs(det)<.001:continue
        dx=((a[2]-b[2])*v[1]-u[1]*(c[2]-b[2]))/det
        dz=((c[2]-b[2])*u[0]-v[0]*(a[2]-b[2]))/det
        f=min(1.,(3.29-d)/1.80)
        y+=(b[2]+(x-b[0])*dx+(z-b[1])*dz-y)*f
    return (x,y,z)
def near_line(x,z,path):
    dist=np.zeros_like(x)+10000.
    grade=np.zeros_like(x)
    for (a,c,y),(b,d,h) in zip(path,path[1:]):
        t=np.clip(((x-a)*(b-a)+(z-c)*(d-c))/((a-b)**2+(c-d)**2),0,1)
        sq=(x-a-t*(b-a))**2+(z-c-t*(d-c))**2
        grade=np.where(sq<dist,y+(h-y)*t,grade)
        dist=np.minimum(sq,dist)
    return np.sqrt(dist),grade
def encode(g,name):
    # Update only changed POSITION bounds. Keep every other accessor intact.
    for k in g.meshes:
        if k not in ['IslandGround-col','CountryRoad','SchoolLane','TimberWood']:continue
        pos=g.read(k)
        a=g.doc['accessors'][g.meshes[k]['attributes']['POSITION']]
        if 'min' in a:
            a['min'],a['max']=pos.min(axis=0).tolist(),pos.max(axis=0).tolist()
    j=json.dumps(g.doc,separators=(',',':')).encode('ascii')
    j+=b' '*(-len(j)%4)
    block=g.raw[g.bin-8:]
    out=struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(block),len(j),b'JSON')+j+block
    if (DEST/name).read_bytes()!=out:(DEST/name).write_bytes(out)
def update_normals(g,k,changed):
    # Outside the actual cut/fill keep Phase 3 normals, including color-baked shoulders.
    v=g.read(k); idx=g.read(k,'indices').astype(int);n=g.read(k,'NORMAL')
    affected=np.unique(idx[np.any(changed[idx],axis=1)])
    tri=v[idx].astype(float)
    nor=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    total=np.zeros(v.shape,dtype=float)
    for j in range(3):np.add.at(total,idx[:,j],nor)
    temp=total[affected];temp/=np.maximum(.00001,np.linalg.norm(temp,axis=1,keepdims=True))
    temp[temp[:,1]<0]*=-1
    valid=temp[:,1]>.01
    n[affected[valid]]=temp[valid]
def write_data(name,obj):
    (DEST/name).write_text(json.dumps(obj,separators=(',',':'),ensure_ascii=False)+'\n')
class Land:
    def __init__(self,src):
        self.src=Path(src).resolve()/'assets/village'
        if self.src==DEST:raise SystemExit('Source must be a different checkout')
        for name,sha in CHECK.items():
            if hashlib.sha256((self.src/name).read_bytes()).hexdigest()!=sha:
                raise SystemExit(f'Unexpected base: {name}. Use 902a8fc, never a modified working tree.')
        g=GLB(self.src/'ground.glb')
        db=json.loads((self.src/'terrain_contract.json').read_text())
        self.db=db
        road=np.array(db['trails']['CountryRoad'])
        v=g.read('IslandGround-col')
        self.old=grid(v)
        raw=v[:,1].copy()
        sel=(v[:,0]>-311)&(v[:,0]<-235)&(v[:,2]>-18)&(v[:,2]<50)
        x,y,z=v[sel].T.astype(float)
        c=np.interp(x,road[:,0],road[:,2])
        # The sunken courtyards are cut into existing ground, not thrown over
        # it. Feather away from the road *before* reaching school and farm lots.
        depth=3.005*blend((x+309)/19)*blend((-237-x)/44)
        w=blend((z-c+15.2)/10)*blend((c+14.0-z)/9.3)
        y-=w*depth
        d,h=near_line(x,z,FINAL)
        falloff=blend((7.2-d)/4.6)*blend((x+308.1)/1.9)*blend((46-z)/2.6)
        # Always leave the native foundations of the two houses at the gap intact.
        falloff*=np.where(z>=20,blend((x+308.)/2.15),1.)
        # The incoming fork was already terraced above. Cross-fade rather
        # than imposing a second dip on the through lane.
        falloff*=blend((z-14.7)/3.40)
        y=y+(h-y)*falloff
        # Flatten under new building footprints only. Their own stone collars sit
        # on the cut, preserving the gradient at each facade and street.
        for a,b,base,nx,nz,wide,deep,_,_ in lots(db):
            u=np.abs((x-a)*nz-(z-b)*nx)-wide*.5
            back=-((x-a)*nx+(z-b)*nz)
            depth=np.maximum(u,np.maximum(-back,back-deep))
            y-=blend((2.8-depth)/1.85)*np.maximum(0,y-(base-.28))
        v[sel,1]=y
        # Land below and beside the port tiers. Do not reshape the ring, main
        # cross-island road or any original port steps; only bare soil.
        sel=(v[:,0]<-11)&(v[:,0]>-104)&(v[:,2]>-49)&(v[:,2]<30)
        x,y,z=v[sel].T.astype(float)
        c=np.interp(x,road[:,0],road[:,2])
        guard=blend((c-z-2.45)/2.0)*blend((-x-11)/2.25)*blend((x+104)/2.1)
        dist,deck=near_line(x,z,MAIN)
        fill=deck-.56-np.maximum(0,dist-.90)*.94
        y+=np.maximum(0,fill-y)*blend((9.0-dist)/2.5)*blend((-x-25)/4)*blend((z-8.)/3.)
        for line in TIERS[1:]:
            dd,yy=near_line(x,z,line)
            curb=yy-1.25-np.maximum(0,dd-.15)*1.60
            y+=np.maximum(0,curb-y)*blend((4.5-dd)/2.3)
        y=np.minimum(y,deck-.19+np.maximum(0,dist-1.95)*1.12)
        for k,line in enumerate(TIERS+[BACK]+CROSS):
            dd,yy=near_line(x,z,line)
            margin=.62 if k in [3,4] else .26
            y=np.minimum(y,yy-margin+np.maximum(0,dd-2.04)*1.42)
        v[sel,1]+=guard*(y-v[sel,1])
        # Do not bury existing thresholds or alter the port asset itself.
        allhomes=json.loads((self.src/'dock_homes.json').read_text())
        for hx,hy,hz,wid,dep,_ in allhomes[:30]:
            dist=np.maximum(abs(v[:,0]-hx)-dep/2,abs(v[:,2]-hz)-wid/2)
            mask=(dist<.47)&(v[:,1]>hy-.13)
            v[mask,1]-=blend((.47-dist[mask])/.5)*np.maximum(0,v[mask,1]-hy+.13)
        self.arr=grid(v)
        print('Changed soil vertices:',sum(v[:,1]!=raw),'/',len(v),'heights:',v[sel,1].min(),v[sel,1].max())
        update_normals(g,'IslandGround-col',v[:,1]!=raw)
        # Native triangulated substrate and painted ribbons stay exactly paired.
        for k in ('CountryRoad','SchoolLane'):
            road_pos=g.read(k)
            x,z=road_pos[:,0],road_pos[:,2]
            delta=self.delta(x,z)
            changed=abs(delta)>1e-6
            road_pos[changed,1]+=delta[changed]
            update_normals(g,k,changed)
            pts=db['trails'][k]
            xi,zi=np.array(pts)[:,[0,2]].T
            for j,d in enumerate(self.delta(xi,zi)):
                if abs(d)>1e-5:pts[j][1]=rnd(pts[j][1]+d)
        for k in g.meshes:
            if k in ['IslandGround-col','CountryRoad','SchoolLane']:continue
            p=g.read(k)
            delta=self.delta(p[:,0],p[:,2])
            if np.any(abs(delta)>1e-5):raise RuntimeError(f'unrelated land shift below {k}: {np.nanmax(abs(delta))}')
        encode(g,'ground.glb')
        write_data('terrain_contract.json',db)
        self.retuck()
    def __call__(self,x,z):
        return sample_field(self.arr,XS,ZS,x,z)
    def delta(self,x,z):
        return self(x,z)-sample_field(self.old,XS,ZS,x,z)
    def retuck(self):
        # Move six complete road trees (trunk+branch+associated sprays as a unit)
        # to adjacent bare knolls. Never remove or move other terrain geometry.
        g=GLB(self.src/'AnimeTerrainDressing.glb')
        p=g.read('TimberWood')
        sprays=json.loads((self.src/'anime_terrain_sprays.json').read_text())
        new=[row[:] for row in sprays]
        moves=[(7902,-299.1,4.5),(7968,-290.5,29.6),(8034,-286.3,.42),
               (8100,-281.6,24.4),(8166,-249.5,-9.8),(12192,-273.55,20.1)]
        for start,tx,tz in moves:
            piece=p[start:start+66]
            a=piece[:6].mean(axis=0).astype(float)
            target=np.array([tx,self(tx,tz)-1.35,tz])
            shift=target-a
            # First 36 vertices: capped 6-sided bole. Next 30: 5-sided branch.
            top=piece[6:12].mean(axis=0).astype(float)
            ranges=[np.linalg.norm(top[[0,2]]-np.array([s[0],s[2]])) for s in sprays]
            i=int(np.argmin(ranges))
            assert ranges[i]<.03
            for j in range(i,i+(3 if sprays[i+2][3]<3.36 else 2)):
                new[j][:3]=[rnd(q) for q in np.array(sprays[j][:3])+shift]
            piece+=shift
        encode(g,'AnimeTerrainDressing.glb')
        write_data('anime_terrain_sprays.json',new)

if __name__=='__main__':
    import sys
    l=Land(sys.argv[1])
    for tag,line in [('hill',MAIN),('home',FINAL)]+[(str(i),p) for i,p in enumerate(TIERS)]:
        p=split(line,.2)
        n=rails(p)
        for w in [-1,0,1]:
            a=np.array([offset(u,v,w) for u,v in zip(p,n)])
            val=l(a[:,0],a[:,2])-a[:,1]
            print(tag,w,'max soil offset',round(max(val),3),'at',a[np.argmax(val)].round(2),'min',round(min(val),3))
